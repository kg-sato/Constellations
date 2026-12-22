"""Paint the section skyboxes (Day 4, DAY4_ISSUES section 5; sections 7-9 added Day 16, 10-12 Day 17, 13-16 Day 18) as
seamless cube faces.

  python tools/section_sky.py [out_dir] [Sky ...] [--size 1024]

Skies: BreezeValley RainbowCloudlands ThunderSpire StarlightOrbit LunarCrater ZodiacNebula MarsMagmaCore
SaturnianIceRings CyberMothership EventHorizon MountOlympus AstralPantheon ChronoSanctum WorldTree StarseaLagoon
FirstLight (default: all), out_dir
default assets/sky_sections. Every pixel is coloured from its 3D view direction (event_sky.face_dirs, the face
orientations measured in Studio), so the faces meet without seams. Flight direction: azimuth -Z, 20 degrees up; each
sky's hero sits up the flight path at about 35 degrees elevation. Directions more than 40 degrees below the horizon get
an elevation-only floor gradient (the Dn face orientation was never measured). Style: flat tone bands, posterised
clouds with chunky stepped edges (the cloud fields are sampled on a quantised direction grid), crisp dots and four-point
sparkles. Writes <Sky>_<Bk|Dn|Ft|Lf|Rt|Up>.png + <Sky>_sheet.png (cross layout) to out_dir, and to qa/day4_sky
<Sky>_view_pc.png (16:9) and <Sky>_view_phone.png (20:9): perspective views sampled from the written cube faces, looking
along the flight direction, vertical FOV 70. Prints a seam test per sky: for every face-edge pixel, the colour step to
the neighbouring face's pixel across the edge, against the same one-pixel step inside the faces."""
import sys, math, os, pathlib
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

_HERE = pathlib.Path(__file__).resolve().parent
ROOT = pathlib.Path(os.environ.get("CONSTELLATION_ROOT") or
                    (_HERE.parent if _HERE.name == "tools" else "C:/Users/kgsat/Documents/Roblox/Games/Constellation"))
sys.path.insert(0, str(ROOT / "tools"))
from event_sky import FACES, face_dirs, fbm, lattice, screen, smooth, tangent_shift  # noqa: E402

SKIES = ("BreezeValley", "RainbowCloudlands", "ThunderSpire", "StarlightOrbit", "LunarCrater", "ZodiacNebula",
         "MarsMagmaCore", "SaturnianIceRings", "CyberMothership", "EventHorizon", "MountOlympus", "AstralPantheon",
         "ChronoSanctum", "WorldTree", "StarseaLagoon", "FirstLight")
UP = np.array([0.0, 1.0, 0.0])


# ------------------------------------------------------------------------------------------------ helpers

def dirv(az, el):
    """unit direction from azimuth (degrees from -Z toward +X) and elevation (degrees)"""
    a, e = math.radians(az), math.radians(el)
    return np.array([math.sin(a) * math.cos(e), math.sin(e), -math.cos(a) * math.cos(e)])


def ramp(x, stops):
    xs = np.array([s[0] for s in stops], float)
    cs = np.array([s[1] for s in stops], float)
    return np.stack([np.interp(x, xs, cs[:, k]) for k in range(3)], -1)


def over(col, c, a):
    """paint colour c (rgb or array) over col with alpha a (array)"""
    a = np.clip(a, 0, 1)[..., None]
    return col + (np.asarray(c, float) - col) * a


def post(x, n):
    """posterise 0..1 into n flat tones"""
    return np.floor(np.clip(x, 0, 0.9999) * n) / (n - 1)


def local(d, g):
    """gnomonic coordinates around direction g: (px right, py up, valid); right of -Z is +X"""
    g = g / np.linalg.norm(g)
    ref = UP if abs(g[1]) < 0.95 else np.array([0.0, 0.0, -1.0])
    e1 = np.cross(g, ref)
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(e1, g)
    t = d @ g
    ok = t > 0.25
    ts = np.where(ok, t, 1.0)
    return (d @ e1) / ts, (d @ e2) / ts, ok


def ang(d, g):
    return np.degrees(np.arccos(np.clip(d @ (g / np.linalg.norm(g)), -1, 1)))


def qdir(d, k):
    """direction snapped to a grid laid on the cube's faces, about k cells to half a face: fields sampled on it get chunky square
    steps (2026-12-22; the 3D grid before it, cut by the sphere, left triangles and torn holes wherever a sky looks off an
    axis). Seam-safe: two faces share the cells along their edge. A cell is a whole number of pixels of a 1024 face"""
    k = 512 / max(1, round(512 / k))
    m = np.abs(d).max(-1, keepdims=True)
    q = np.where(np.abs(d) == m, np.sign(d), (np.floor(d / m * k) + 0.5) / k)
    return q / np.linalg.norm(q, axis=-1, keepdims=True)


def stars(d, seed, density, k=340):
    q = np.floor(d * k).astype(np.int64)
    h = (q[..., 0] * 73856093) ^ (q[..., 1] * 19349663) ^ (q[..., 2] * 83492791) ^ seed
    h = (h & 0xFFFFFF) / float(0xFFFFFF)
    return (h < density).astype(float) * (0.5 + 0.5 * ((h * 7919) % 1.0))


def sparkles(col, d, pts, color):
    """four-point stars: pts = [(az, el, radius degrees)]; astroid outline plus a bright round core"""
    for az, el, r in pts:
        g = dirv(az, el)
        m = d @ g > math.cos(math.radians(r * 1.5))
        if not m.any():
            continue
        px, py, ok = local(d[m], g)
        rr = math.tan(math.radians(r))
        s = (np.abs(px) / rr) ** 0.5 + (np.abs(py) / rr) ** 0.5
        a = (s < 1).astype(float) * ok
        core = (np.hypot(px, py) < rr * 0.18) * ok
        c = col[m]
        c = over(c, color, a)
        c = over(c, (255, 255, 255), core)
        col[m] = c
    return col


def rand_pts(seed, n, az=(-180, 180), el=(5, 85), r=(0.6, 1.6)):
    rng = np.random.default_rng(seed)
    return [(rng.uniform(*az), math.degrees(math.asin(rng.uniform(math.sin(math.radians(el[0])),
                                                                     math.sin(math.radians(el[1]))))),
             rng.uniform(*r)) for _ in range(n)]


def seg_dist(px, py, a, b):
    ax, ay = a
    bx, by = b
    vx, vy = bx - ax, by - ay
    t = np.clip(((px - ax) * vx + (py - ay) * vy) / max(vx * vx + vy * vy, 1e-12), 0, 1)
    return np.hypot(px - ax - t * vx, py - ay - t * vy)


def lines(col, d, g, segs, w, color, glow=0.0, glow_col=None, node=None):
    """segments in degrees of the gnomonic plane around g; crisp core of width w degrees, optional soft glow"""
    m = d @ g > 0.55
    if not m.any():
        return col
    px, py, ok = local(d[m], g)
    px, py = np.degrees(np.arctan(px)), np.degrees(np.arctan(py))
    dist = np.full(px.shape, 1e9)
    for a, b in segs:
        dist = np.minimum(dist, seg_dist(px, py, a, b))
    c = col[m]
    if glow:
        c = c + (np.exp(-dist / glow) * 0.55 * ok)[..., None] * np.asarray(glow_col or color, float)
    c = over(c, color, (dist < w / 2) * ok)
    col[m] = np.minimum(c, 255)
    return col


def bolt(seed, x0, y0, length, n=7, amp=1.6, branch=2):
    """jagged bolt polyline going down in the plane (degrees) + short forks"""
    rng = np.random.default_rng(seed)
    pts = [(x0, y0)]
    for i in range(n):
        x, y = pts[-1]
        pts.append((x + rng.uniform(-amp, amp) + (amp * 0.6 if i % 2 else -amp * 0.6), y - length / n))
    segs = list(zip(pts, pts[1:]))
    for k in range(branch):
        x, y = pts[2 + 2 * k]
        s = 1 if k % 2 else -1
        q = [(x, y), (x + s * 2.2, y - 2.4), (x + s * 3.0, y - 4.8)]
        segs += list(zip(q, q[1:]))
    return segs


def clouds(d, seed, scale, k=70, stretch=(1, 1, 1)):
    """cloud field on the quantised direction grid, plus the field a little higher up (for top light)"""
    t = lattice(seed)
    s = np.array(stretch, float)
    q = qdir(d, k)
    f = fbm(q * s * scale + 7.0, t, 3)
    qu = qdir(tangent_shift(d, UP, 0.05), k)
    fu = fbm(qu * s * scale + 7.0, t, 3)
    return f, fu


def cloud_paint(col, f, fu, thr, tones, sky_mix=0.0, sky=None):
    """posterised cumulus: a > thr is cloud; lit = how clear it is just above -> one of the tones (dark .. light)"""
    a = f > thr
    lit = np.clip(0.5 + (f - fu) * 9.0 + (f - thr) * 2.0, 0, 1)
    idx = np.minimum((lit * len(tones)).astype(int), len(tones) - 1)
    tc = np.asarray(tones, float)[idx]
    if sky is not None and sky_mix:
        tc = tc + (sky - tc) * sky_mix
    col[a] = tc[a]
    return col


def band_sky(elev, stops, step):
    """sky gradient in flat bands `step` degrees tall"""
    return ramp(np.floor(elev / step) * step + step / 2, stops)


# ------------------------------------------------------------------------------------------------ the six skies

RAW = ROOT / "assets" / "sky_events" / "raw"


def round_painting(name, horizon, wide=210.0, glow=None, blue=None):
    """a painting laid twice round the horizon, the second time behind the player, each `wide` degrees across: where the two lie
    over each other the join follows the path on which they differ least, so no mirror figure and no ghost of a cloud shows.
    Up = Mercator: a cloud keeps its shape. glow = (x, y, rx, ry): the light of the painting's sun, replaced behind the player by
    the open sky blue(row) -> (canvas, pixels per degree)"""
    px = np.asarray(Image.open(RAW / f"{name}.png").convert("RGB"), float)
    h, w = px.shape[:2]
    per = w / wide
    total = int(round(360 * per))
    lap = (2 * w - total) // 2
    yy, xx = np.mgrid[0:h, 0:w]
    back = px.copy()
    if glow:
        gx, gy, rx, ry = glow
        m = smooth(1.15, 0.7, np.hypot((xx - gx) / rx, (yy - gy) / ry))[..., None]
        back = back + (blue(yy) - back) * m
    canvas = np.zeros((h, total, 3))
    x0 = total // 2 - w // 2  # the front painting, -Z in the canvas's middle
    canvas[:, x0:x0 + w] = px
    left = x0 + w - lap  # the back one begins under the front one's right edge and ends under its left edge
    for i in range(lap, w - lap):
        canvas[:, (left + i) % total] = back[:, i]
    for front, behind, start, flip in ((px[:, w - lap:], back[:, :lap], left, False), (px[:, :lap], back[:, w - lap:], x0, True)):
        cost = np.abs(front - behind).sum(-1)
        cost = cost + 60 * np.abs(np.linspace(-1, 1, lap)) ** 6
        acc = cost.copy()
        for y in range(1, h):
            p = np.pad(acc[y - 1], 1, constant_values=1e9)
            acc[y] += np.minimum(np.minimum(p[:-2], p[1:-1]), p[2:])
        cut = np.zeros(h, int)
        cut[-1] = int(acc[-1].argmin())
        for y in range(h - 2, -1, -1):
            c = cut[y + 1]
            lo = max(c - 1, 0)
            cut[y] = lo + int(acc[y, lo:min(c + 2, lap)].argmin())
        t = smooth(-7, 7, np.arange(lap)[None] - cut[:, None])[..., None]  # 0 left of the cut, 1 right of it
        one, two = (behind, front) if flip else (front, behind)
        idx = (start + np.arange(lap)) % total
        canvas[:, idx] = one * (1 - t) + two * t
    return canvas, per, horizon


def laid(d, elev, az, name, horizon, high, **kw):
    """the painting `name` (assets/sky_events/raw, 2026-12-22) along d, open sky of the colours `high` above it"""
    canvas, per, _ = round_painting(name, horizon, **kw)
    h, w = canvas.shape[:2]
    y = horizon - per * mercator(elev)
    x = (az * per + w / 2) % w
    wrap = np.concatenate([canvas, canvas[:, :2]], 1)
    at = [np.clip(y, 0, h - 1), x]
    col = np.stack([map_coordinates(wrap[..., k], at, order=1) for k in range(3)], -1)
    col = col + (np.array(FLOOR[name][0], float) - col) * smooth(-5.5, -9, elev)[..., None]
    return col + (ramp(elev, high) - col) * smooth(49, 60, elev)[..., None]


def mercator(elev):
    return 57.2958 * np.log(np.tan(np.pi / 4 + np.radians(np.clip(elev, -88, 88)) / 2))


def breeze(d, elev, az):
    """a painted morning sky, with its sun drawn over it"""
    blue = lambda y: ramp(y, [(0, (16, 98, 214)), (200, (18, 140, 236)), (420, (14, 200, 250)), (597, (0, 232, 244))])
    col = laid(d, elev, az, "BreezeValley", 597, [(45, (20, 112, 226)), (90, (24, 88, 206))], glow=(790, 40, 420, 430), blue=blue)
    g = dirv(0, 46)
    a = ang(d, g)
    col = screen(col, (255, 250, 236), 0.8 * np.exp(-(a / 19) ** 2) * smooth(49, 60, elev))
    phi = np.arctan2(*local(d, g)[:2][::-1])
    rays = (0.5 + 0.5 * np.cos(phi * 5 + 0.6)) ** 6 * np.exp(-a / 13) + 0.6 * (0.5 + 0.5 * np.cos(phi * 7 + 2.2)) ** 10 * np.exp(-a / 9)
    col = screen(col, (255, 236, 176), np.exp(-a / 6.0) * 0.9 + rays * smooth(48, 26, a) * 0.35)
    return over(col, (255, 254, 244), smooth(3.9, 3.1, a))


def rainbow(d, elev, az):
    """a painted kingdom of cloud castles under a rainbow"""
    col = laid(d, elev, az, "RainbowCloudlands", 594, [(45, (74, 128, 206)), (90, (52, 98, 190))])
    col = sparkles(col, d, rand_pts(7, 26, el=(24, 84), r=(0.5, 1.3)), (255, 246, 255))
    return sparkles(col, d, rand_pts(8, 14, el=(24, 80), r=(0.4, 1.0)), (255, 200, 236))


# the four painted storm clouds of assets/sky_events/raw/StormClouds.png: tower, bank, shelf, rolls
STORM_CUT = ((84, 57, 605, 529), (693, 111, 1501, 515), (25, 696, 760, 862), (801, 655, 1507, 918))
# (cloud, azimuth, its base's elevation, width in degrees, share of haze); light = the vortex at azimuth 0
STORM_FAR = [(1, -34, -1, 26, 0.6), (0, -14, -2, 13, 0.66), (1, 8, -2, 20, 0.7), (0, 27, -1, 15, 0.6), (1, 45, -2, 27, 0.58), (3, 0, -3, 30, 0.62),
             (1, 84, -1, 30, 0.6), (0, 108, -2, 18, 0.62), (1, 132, -2, 28, 0.6), (0, 158, -1, 17, 0.62), (1, 184, -2, 30, 0.6), (0, 212, -2, 17, 0.62),
             (1, 238, -1, 28, 0.6), (0, 262, -2, 18, 0.6), (1, 288, -1, 30, 0.6), (2, -52, 26, 34, 0.5), (2, 58, 30, 36, 0.5), (2, 122, 27, 34, 0.5),
             (2, 205, 31, 40, 0.5), (2, -110, 29, 36, 0.5)]
STORM_NEAR = [(1, -50, -5, 46, 0.22), (0, -66, -6, 34, 0.12), (1, 56, -5, 50, 0.2), (0, 74, -6, 36, 0.1), (3, -26, -6, 34, 0.3), (3, 28, -6, 36, 0.3),
              (1, 116, -5, 52, 0.18), (0, 146, -6, 34, 0.14), (1, 178, -5, 56, 0.18), (0, 214, -6, 35, 0.12), (1, 244, -5, 50, 0.2), (3, 96, -7, 40, 0.1),
              (3, 268, -7, 42, 0.1), (2, -38, 40, 44, 0.12), (2, 44, 44, 48, 0.12), (2, 160, 43, 50, 0.12), (2, 250, 42, 46, 0.12)]
_storm = {}


def storm_layer(rows, spires=()):
    """those clouds round the whole horizon -> (premultiplied RGBA canvas, pixels per degree, the horizon's row)"""
    per, horizon, h = 12, 940, 1080
    if id(rows) in _storm:
        return _storm[id(rows)], per, horizon
    from PIL import ImageDraw, ImageFilter
    art = Image.open(RAW / "StormClouds.png").convert("RGBA")
    w = 360 * per
    can = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    def lay(im, x, y):  # its middle at x, its foot at y; round the back as well
        for k in (-w, 0, w):
            box = (int(x - im.width / 2 + k), int(y - im.height))
            if box[0] < w and box[0] + im.width > 0:
                can.alpha_composite(im.crop((max(-box[0], 0), max(-box[1], 0), im.width, im.height)), (max(box[0], 0), max(box[1], 0)))

    for sp_az, tall, wide in spires:  # slender rock needles far off, a glowing crystal on each
        k = 3
        W, H = int(wide * per * 5) * k, int(mercator(np.array(float(tall))) * per + 40) * k
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(im)
        rng = np.random.default_rng(int(sp_az * 7 + 900))
        n, cx = 9, W / 2
        left = [(cx - wide * per * k * (0.06 + 0.5 * (i / n) ** 1.3 + rng.uniform(-0.05, 0.05)), H * (0.1 + 0.9 * i / n)) for i in range(n + 1)]
        right = [(cx + wide * per * k * (0.06 + 0.5 * (i / n) ** 1.3 + rng.uniform(-0.05, 0.05)), H * (0.1 + 0.9 * i / n)) for i in range(n + 1)]
        dr.polygon(left + right[::-1], fill=(40, 52, 118, 255))
        lit = right if sp_az < 0 else left  # the side the vortex shines on
        mid = [(cx + (x - cx) * 0.25, y) for x, y in lit]
        dr.polygon(lit + mid[::-1], fill=(84, 140, 206, 255))
        g = Image.new("RGBA", im.size, (0, 0, 0, 0))
        r = wide * per * k * 0.2
        tip = [(cx, H * 0.035), (cx + r * 0.62, H * 0.1), (cx, H * 0.1 + r * 1.5), (cx - r * 0.62, H * 0.1)]
        ImageDraw.Draw(g).polygon(tip, fill=(90, 230, 255, 255))
        im = Image.alpha_composite(im, g.filter(ImageFilter.GaussianBlur(r * 0.9)))
        ImageDraw.Draw(im).polygon(tip, fill=(206, 252, 255, 255))
        im = im.resize((W // k, H // k), Image.LANCZOS)
        lay(im, (sp_az % 360 + 180) % 360 * per, horizon + 30)
    for i, c_az, base, wide, haze in rows:
        im = art.crop(STORM_CUT[i])
        ww = int(wide * per)
        im = im.resize((ww, int(im.height * ww / im.width)), Image.LANCZOS)
        rel = (c_az + 180) % 360 - 180
        if rel > 0:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        px = np.asarray(im, float)
        # steel blue rather than the event's violet, and paler with the distance
        rgb = px[..., :3] * (0.9, 1.12, 1.06) + (6, 16, 14)
        rgb = rgb + (np.array((96, 130, 204.0)) - rgb) * haze
        im = Image.fromarray(np.concatenate([np.clip(rgb, 0, 255), px[..., 3:]], -1).astype(np.uint8), "RGBA")
        lay(im, (rel + 180) * per, horizon - mercator(np.array(float(base))) * per)
    px = np.asarray(can, float)
    px = np.concatenate([px[..., :3] * px[..., 3:] / 255, px[..., 3:] / 255], -1)
    _storm[id(rows)] = np.concatenate([px, px[:, :2]], 1)
    return _storm[id(rows)], per, horizon


SPIRES = ((-41, 25, 4.4), (-33, 17, 3.2), (-20, 12, 2.4), (22, 15, 2.8), (36, 28, 4.8), (46, 18, 3.4), (102, 24, 4.4), (150, 19, 3.6), (196, 26, 4.6), (252, 22, 4.0))


def thunder(d, elev, az):
    """the storm's eye over painted thunderheads, stone needles far off between them"""
    col = ramp(elev, [(-10, (70, 88, 164)), (0, (92, 120, 196)), (10, (70, 98, 182)), (26, (46, 66, 150)), (50, (34, 42, 114)), (90, (30, 32, 88))])
    eye = dirv(0, 37)
    a = ang(d, eye)
    px, py, _ = local(d, eye)
    wob = fbm(d * 5 + 3, lattice(77), 4) - 0.5  # the brush's hand
    a2 = a + 5 * wob
    th = np.arctan2(py, px) + 0.5 * wob
    arm = 0.5 + 0.5 * np.sin(th * 3 + np.log(a2.clip(0) + 2.5) * 6.2)
    lum = arm * smooth(40, 8, a2)
    t = lum * 5
    lum = (np.floor(t) + smooth(0.35, 0.65, t % 1)) / 5  # five tones with soft edges, like brush strokes
    col = screen(col, (70, 190, 255), 0.5 * np.exp(-(a / 26) ** 2))
    arms = ramp(lum, [(0, (40, 56, 140)), (0.3, (52, 98, 190)), (0.6, (72, 176, 232)), (0.85, (150, 236, 255)), (1, (226, 254, 255))])
    col = over(col, arms, smooth(41, 25, a2) * smooth(0.02, 0.3, lum + 0.22 * smooth(30, 10, a2)))
    col = screen(col, (214, 252, 255), np.exp(-(a / 6.5) ** 2) + 0.35 * np.exp(-a / 11))

    def put(col, layer):
        can, per, horizon = layer
        at = [np.clip(horizon - per * mercator(elev), 0, can.shape[0] - 1), (az + 180) % 360 * per]
        px4 = [map_coordinates(can[..., k], at, order=1) for k in range(4)]
        up = smooth(62, 54, elev)
        return col * (1 - px4[3] * up)[..., None] + np.stack(px4[:3], -1) * up[..., None]

    col = put(col, storm_layer(STORM_FAR, SPIRES))
    for seed, b_az, b_el, ln, c in ((1, -27, 27, 20, (140, 240, 255)), (2, 29, 33, 24, (140, 240, 255)), (3, 92, 30, 20, (190, 170, 255)),
                                    (4, -88, 31, 22, (140, 240, 255)), (5, 170, 32, 22, (190, 170, 255))):
        g = dirv(b_az, b_el - ln / 2)
        segs = [((x, y + ln / 2), (x2, y2 + ln / 2)) for (x, y), (x2, y2) in bolt(seed, 0, 0, ln)]
        col = lines(col, d, g, segs, 0.22, (244, 254, 255), glow=1.1, glow_col=c)
    col = put(col, storm_layer(STORM_NEAR))
    mist = ramp(elev, [(-12, FLOOR["ThunderSpire"][0]), (-3, (84, 106, 186)), (4, (104, 134, 208))])
    return col + (mist - col) * (smooth(5, -5, elev + 3 * wob) ** 1.2)[..., None]


def orbit(d, elev, az):
    col = band_sky(elev, [(-90, (24, 30, 86)), (0, (40, 46, 124)), (10, (30, 34, 100)), (30, (16, 20, 66)),
                          (90, (6, 8, 32))], 6)
    col = col + (stars(d, 41, 0.012) * 235)[..., None] + (stars(d, 42, 0.004, 160) * 200)[..., None]
    # aurora ribbons overhead
    for k, (base, amp, ph, cols) in enumerate(((58, 8, 0.0, [(40, 220, 190), (80, 250, 150), (150, 110, 255)]),
                                               (72, 6, 2.0, [(60, 200, 255), (110, 255, 180), (190, 120, 255)]))):
        cen = base + amp * np.sin(np.radians(az) * 2 + ph) + 3 * np.sin(np.radians(az) * 5 + ph)
        off = elev - cen
        streak = fbm(np.stack([np.radians(az) * 6, elev * 0.02, np.full(elev.shape, k * 3.0)], -1) * 4, lattice(44 + k), 3)
        inten = smooth(-7, 0, off) * smooth(9, 0, off) * smooth(0.35, 0.65, streak)
        lvl = post(inten, 4)
        cc = ramp(np.clip((off + 7) / 16, 0, 1), [(0, cols[0]), (0.5, cols[1]), (1, cols[2])])
        col = over(col, cc, lvl * 0.85)
    # huge blue planet limb below, atmosphere glow across the low sky
    pc = dirv(0, -72)
    pa = ang(d, pc)
    R = 76.0
    lim = pa - R
    col = over(col, (70, 190, 255), smooth(9, 0, lim) * 0.35 * (lim > 0))
    col = over(col, (130, 230, 255), (lim > 0) & (lim < 1.2))
    col = over(col, (190, 246, 255), (lim > -0.8) & (lim <= 0))
    f = fbm(qdir(d, 90) * 3.0 + 2.0, lattice(46), 4)
    surf = ramp(post(f, 5), [(0, (30, 80, 190)), (0.5, (44, 110, 220)), (0.75, (70, 170, 120)), (1, (236, 244, 255))])
    surf = surf + (np.array([90.0, 200, 255]) - surf) * smooth(-10, 0, lim)[..., None] * 0.5
    col = over(col, surf, lim <= -0.8)
    # ringed planet and moons up the flight path, a sun star
    g = dirv(10, 36)
    px, py, ok = local(d, g)
    px, py = np.degrees(px), np.degrees(py)
    r = np.hypot(px, py)
    Rp = 7.5
    tilt = math.radians(-18)
    rx, ry = px * math.cos(tilt) - py * math.sin(tilt), px * math.sin(tilt) + py * math.cos(tilt)
    re = np.hypot(rx, ry / 0.28)
    ring = (re > Rp * 1.35) & (re < Rp * 2.2) & ok
    ring_col = ramp(post((re - Rp * 1.35) / (Rp * 0.85), 4), [(0, (250, 214, 150)), (0.5, (220, 160, 230)),
                                                               (1, (250, 230, 190))])
    col = over(col, ring_col, ring & (ry > 0))  # back half behind the planet
    body = (r < Rp) & ok
    lat = post(0.5 + 0.5 * np.sin(ry / Rp * 7), 3)
    shade = post(np.clip(0.55 - 0.45 * (px + py * -0.6) / Rp, 0, 1), 4)
    pcol = ramp(lat, [(0, (255, 150, 90)), (0.5, (250, 200, 120)), (1, (230, 110, 140))]) * (0.55 + 0.45 * shade)[..., None]
    col = over(col, pcol, body)
    col = over(col, ring_col, ring & (ry <= 0))
    col = over(col, (255, 200, 140), ok & (r >= Rp) & (r < Rp + 0.6))
    for m_az, m_el, mr, mc in ((-14, 28, 2.4, (200, 196, 230)), (26, 48, 1.4, (170, 210, 255)),
                               (-30, 52, 1.0, (230, 200, 220))):
        gm = dirv(m_az, m_el)
        qx, qy, ok2 = local(d, gm)
        qq = np.degrees(np.hypot(qx, qy))
        dark = np.degrees(np.hypot(qx - math.radians(mr * 0.5), qy + math.radians(mr * 0.4))) < mr
        col = over(col, mc, (qq < mr) & ok2)
        col = over(col, np.array(mc) * 0.55, (qq < mr) & ok2 & dark)
    sun = dirv(-42, 24)
    sa = ang(d, sun)
    col = over(col, (200, 230, 255), smooth(12, 0, sa) * 0.5)
    col = sparkles(col, d, [(-42, 24, 6.0)], (240, 250, 255))
    col = over(col, (255, 255, 255), sa < 1.3)
    col = sparkles(col, d, rand_pts(48, 40, el=(5, 85), r=(0.4, 1.1)), (220, 240, 255))
    return col


def lunar(d, elev, az):
    col = band_sky(elev, [(-90, (36, 38, 84)), (0, (58, 64, 124)), (8, (40, 44, 100)), (30, (22, 22, 66)),
                          (90, (10, 10, 38))], 6)
    col = col + (stars(d, 51, 0.009) * 230)[..., None] + (stars(d, 52, 0.003, 150) * 200)[..., None]
    # silver moon-dust bands: two tilted great-circle streams
    for k, (nz, w_) in enumerate((((0.35, 0.8, 0.5), 6.0), ((-0.6, 0.7, -0.2), 4.0))):
        n = np.array(nz) / np.linalg.norm(nz)
        off = np.degrees(np.arcsin(np.clip(d @ n, -1, 1)))
        streak = fbm(qdir(d, 120) * 5 + k * 9.0, lattice(53 + k), 3)
        inten = smooth(w_, 0, np.abs(off)) * smooth(0.4, 0.7, streak) * smooth(2, 15, elev)
        col = over(col, (176, 196, 240), post(inten, 4) * 0.55)
    col = sparkles(col, d, rand_pts(54, 40, el=(8, 85), r=(0.4, 1.2)), (210, 226, 255))
    # the giant moon (hero): lit from the upper left, posterised shading, craters, glowing rim
    g = dirv(0, 35)
    px, py, ok = local(d, g)
    px, py = np.degrees(px), np.degrees(py)
    r = np.hypot(px, py)
    R = 12.5
    halo = smooth(R + 14, R, r) * ok
    col = over(col, (150, 180, 255), post(halo, 4) * 0.55)
    body = (r < R) & ok
    nz = np.sqrt(np.clip(1 - (r / R) ** 2, 0, 1))
    lam = np.clip((-0.5 * px / R + 0.55 * py / R + 0.68 * nz), 0, 1)
    shade = post(0.25 + 0.75 * lam, 5)
    base = ramp(shade, [(0, (96, 104, 150)), (0.5, (176, 184, 214)), (1, (240, 242, 252))])
    rng = np.random.default_rng(55)
    for _ in range(26):
        cr = rng.uniform(0.6, 2.6)
        ca = rng.uniform(0, math.tau)
        cd = math.sqrt(rng.uniform(0, 1)) * (R - cr)
        cx, cy = cd * math.cos(ca), cd * math.sin(ca)
        dd = np.hypot(px - cx, py - cy)
        base = np.where(((dd < cr) & body)[..., None], base * 0.78, base)
        base = np.where(((dd >= cr) & (dd < cr * 1.22) & body & ((px - cx) * -0.5 + (py - cy) * 0.55 > 0))[..., None],
                        np.minimum(base * 1.12, 255), base)
    col = over(col, base, body)
    col = over(col, (220, 236, 255), ok & (r >= R) & (r < R + 0.7))
    # a thin second crescent
    g2 = dirv(-58, 52)
    qx, qy, ok2 = local(d, g2)
    qx, qy = np.degrees(qx), np.degrees(qy)
    cres = (np.hypot(qx, qy) < 4.5) & (np.hypot(qx - 1.4, qy - 0.8) >= 4.2) & ok2
    col = over(col, (230, 236, 255), cres)
    # lunar mountains and crater rims along the horizon, a far hazy layer and a near silver-blue one
    for k, (seed, hmax, c, lit) in enumerate(((56, 13, (88, 98, 156), (150, 164, 214)),
                                              (57, 8, (118, 130, 186), (206, 216, 248)))):
        rng = np.random.default_rng(seed)
        h = np.zeros(elev.shape)
        for _ in range(18):
            cz, w_, ht = rng.uniform(-180, 180), rng.uniform(6, 22), rng.uniform(2, hmax)
            dz = np.abs((az - cz + 180) % 360 - 180) / w_
            rim = np.where(dz < 1, ht * (0.55 + 0.45 * dz ** 4), 0)  # bowl: raised lips at both ends
            h = np.maximum(h, rim)
        h = np.floor(h * 2) / 2 + 1.0
        ground = (elev < h) & (elev > -40)
        tex = post(fbm(qdir(d, 90) * (4.0 + 3 * k) + 5.0 * k, lattice(58 + k), 3), 3)
        gc = np.asarray(c, float) * (0.82 + 0.3 * tex)[..., None]
        col = over(col, gc, ground)
        col = over(col, lit, (elev < h) & (elev > h - 0.6))
        if k == 1:  # crater rings on the near ground
            rng = np.random.default_rng(59)
            for _ in range(22):
                cz, ce, cr = rng.uniform(-180, 180), rng.uniform(-24, -3), rng.uniform(2, 6)
                dz = ((az - cz + 180) % 360 - 180) * np.cos(np.radians(elev))
                q = np.hypot(dz, (elev - ce) * 2.2) / cr
                col = over(col, np.asarray(c, float) * 0.7, ground & (q < 0.8))
                col = over(col, lit, ground & (q >= 0.8) & (q < 1.0) & (elev > ce))
    return col


def nebula(d, elev, az):
    col = band_sky(elev, [(-90, (54, 18, 84)), (0, (76, 22, 110)), (15, (58, 16, 96)), (45, (40, 12, 78)),
                          (90, (26, 8, 56))], 6)
    core = dirv(0, 35)
    a = ang(d, core)
    n = np.cross(core, np.array([0.5, 0.0, 0.3]))
    n /= np.linalg.norm(n)
    off = np.degrees(np.arcsin(np.clip(d @ n, -1, 1)))  # galactic band through the core
    band = np.exp(-(off / 22) ** 2)
    f1 = fbm(qdir(d, 110) * 2.6 + 3.0, lattice(61), 5)
    f2 = fbm(qdir(d, 110) * 4.2 + 9.0, lattice(62), 4)
    dens = f1 + 0.32 * band + 0.25 * np.exp(-a / 25) - 0.25
    lvl = post(smooth(0.25, 0.75, dens), 5)
    neb = ramp(lvl, [(0, (40, 12, 78)), (0.25, (92, 30, 150)), (0.5, (150, 50, 200)), (0.75, (226, 70, 196)),
                     (1, (255, 150, 220))])
    neb = neb + (np.array([255.0, 196, 110]) - neb) * (post(np.exp(-a / 16), 4) * (lvl > 0.4))[..., None] * 0.7
    col = over(col, neb, lvl > 0)
    lane = (f2 > 0.56) & (band > 0.35) & (a > 5)
    col = over(col, (30, 8, 50), lane * 0.75)
    # stars: dense in the band and nebula, clusters
    dens_s = 0.004 + 0.02 * band + 0.012 * (lvl > 0.5)
    pick = (stars(d, 68, 1.0) - 0.5) * 2 < dens_s  # every cell gets a uniform hash; keep the densest share
    col = np.maximum(col, pick[..., None] * np.array([255.0, 246, 236]))
    col = col + (stars(d, 69, 0.003, 150) * 220)[..., None]
    for c_az, c_el in ((40, 58), (-48, 20), (110, 30)):
        cl = ang(d, dirv(c_az, c_el))
        col = np.maximum(col, (stars(d, 70, 0.08) * (cl < 6))[..., None] * 255)
    # the blazing white-gold galactic core with rays
    px, py, ok = local(d, core)
    phi = np.arctan2(py, px)
    rays = (np.cos(phi * 8) > 0.82) * smooth(28, 4, a) * (a > 2)
    col = over(col, (255, 230, 170), rays * 0.5)
    for r, al, c in ((18, 0.25, (255, 180, 200)), (11, 0.45, (255, 214, 150)), (6, 0.7, (255, 236, 190)),
                     (3.2, 1.0, (255, 252, 236))):
        col = over(col, c, (a < r) * al)
    col = sparkles(col, d, [(0, 35, 9.0)], (255, 250, 230))
    # zodiac-style constellations: gold lines with bright star nodes
    figs = (((-40, 52), [(-6, 4), (-2, 6), (3, 5), (6, 1), (4, -4), (-1, -5)]),
            ((36, 62), [(-8, -2), (-3, 2), (1, 0), (6, 3), (8, -3)]),
            ((-78, 34), [(-5, 6), (-4, 0), (0, -3), (5, -2), (6, 4), (0, 6)]),
            ((72, 28), [(-6, -4), (-2, 0), (-4, 5), (2, 6), (5, 1), (8, -2)]),
            ((-20, 18), [(-7, 2), (-2, 3), (2, 1), (6, 2)]),
            ((150, 40), [(-6, 0), (-2, 4), (3, 3), (6, -2), (1, -5)]),
            ((-140, 46), [(-5, -3), (-1, 3), (4, 5), (7, 0), (3, -4), (-1, -6)]),
            ((0, 72), [(-7, 0), (-3, 3), (2, 2), (6, -1)]))
    for (f_az, f_el), pts in figs:
        g = dirv(f_az, f_el)
        pts = [(x * 1.8, y * 1.8) for x, y in pts]
        segs = list(zip(pts, pts[1:]))
        col = lines(col, d, g, segs, 0.45, (255, 220, 120), glow=0.8, glow_col=(170, 120, 40))
        nodes = []
        for x, y in pts:
            e1 = np.cross(g, UP) / np.linalg.norm(np.cross(g, UP))
            e2 = np.cross(e1, g)
            v = g + math.tan(math.radians(x)) * e1 + math.tan(math.radians(y)) * e2
            v /= np.linalg.norm(v)
            nodes.append((math.degrees(math.atan2(v[0], -v[2])), math.degrees(math.asin(v[1])), 1.7))
        col = sparkles(col, d, nodes, (255, 236, 170))
    return col


# ------------------------------------------------------------------------------------------------ sections 7-9 (Day 16)

def boulders(col, d, pts, seed, light=(-0.35, 0.94)):
    """floating basalt boulders (REF-198): convex faceted outline, Voronoi facets in flat shades lit from `light`
    (2D, in each boulder's own plane), glowing lava cracks between the facets; pts = [(az, el, radius degrees)]"""
    rng = np.random.default_rng(seed)
    lx, ly = light
    for baz, bel, s in pts:
        g = dirv(baz, bel)
        m = d @ g > math.cos(math.radians(s * 1.5))
        k = int(rng.integers(7, 10))
        th = np.sort(rng.uniform(0, math.tau, k))
        rad = rng.uniform(0.8, 1.0, k)
        vx, vy = rad * np.cos(th), rad * np.sin(th)
        ns = int(rng.integers(5, 9)) if s > 1.6 else 4
        sa, sr = rng.uniform(0, math.tau, ns), np.sqrt(rng.uniform(0.05, 0.75, ns))
        sx, sy = sr * np.cos(sa), sr * np.sin(sa)
        jit = rng.uniform(-0.15, 0.15, ns)
        if not m.any():
            continue
        px, py, ok = local(d[m], g)
        px, py = np.degrees(px) / s, np.degrees(py) / s
        edge = np.full(px.shape, 9.0)  # distance inside the polygon (>0 inside); vertices are CCW
        for i in range(k):
            ax, ay, bx, by = vx[i], vy[i], vx[(i + 1) % k], vy[(i + 1) % k]
            ln = math.hypot(bx - ax, by - ay)
            edge = np.minimum(edge, ((bx - ax) * (py - ay) - (by - ay) * (px - ax)) / ln)
        body = (edge > 0) & ok
        dist = np.stack([np.hypot(px - x, py - y) for x, y in zip(sx, sy)], -1)
        cell = dist.argmin(-1)
        ds = np.sort(dist, -1)
        gap = ds[..., 1] - ds[..., 0]
        lit = np.clip(0.5 + 0.7 * (sx * lx + sy * ly) + jit, 0, 1)
        shade = ramp(post(lit[cell], 3), [(0, (84, 34, 40)), (0.5, (128, 50, 46)), (1, (176, 74, 56))])
        c = col[m]
        c = over(c, (255, 120, 40), ((edge > -0.06) & ok) * 0.35)  # thin hot halo just outside the rock
        c = over(c, shade, body)
        c = over(c, (60, 24, 30), body & (edge < 0.05))
        c = over(c, (255, 128, 36), body & (gap < 0.11) & (edge > 0.03))
        c = over(c, (255, 222, 96), body & (gap < 0.045) & (edge > 0.03))
        col[m] = c
    return col


def arc_pts(r0, a0, span, h, n=14):
    """loop polyline in a hero's plane (degrees): leaves the limb (radius r0) at angle a0 - span/2, rises h, lands"""
    out = []
    for i in range(n + 1):
        t = i / n
        a = math.radians(a0 + (t - 0.5) * span)
        r = r0 + h * math.sin(math.pi * t)
        out.append((r * math.cos(a), r * math.sin(a)))
    return out


def worley(x, y, seed):
    """2D Voronoi distances (nearest, second nearest) to one hashed jittered point per unit cell"""
    ix, iy = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    f1 = np.full(x.shape, 9.0)
    f2 = np.full(x.shape, 9.0)
    for ox in (-1, 0, 1):
        for oy in (-1, 0, 1):
            cx, cy = ix + ox, iy + oy
            h = (cx * 73856093) ^ (cy * 19349663) ^ seed
            jx, jy = (h & 0xFFFF) / 65535.0, ((h >> 16) & 0xFFFF) / 65535.0
            r = np.hypot(cx + 0.12 + 0.76 * jx - x, cy + 0.12 + 0.76 * jy - y)
            f2 = np.where(r < f1, f1, np.minimum(f2, r))
            f1 = np.minimum(f1, r)
    return f1, f2


def mars(d, elev, az):
    col = band_sky(elev, [(-90, (90, 26, 32)), (-6, (170, 60, 44)), (0, (255, 176, 96)), (5, (250, 132, 66)),
                          (14, (214, 78, 52)), (30, (160, 42, 44)), (55, (108, 24, 38)), (90, (66, 14, 34))], 4)
    # the sun up the flight path throwing a solar flare: stepped glow, corona spikes, prominence loops, hot disc
    sun = dirv(0, 36)
    a = ang(d, sun)
    px, py, ok = local(d, sun)
    phi = np.arctan2(py, px)
    for r, al in ((32, 0.12), (21, 0.22), (14, 0.36), (9.5, 0.55)):
        col = over(col, (255, 170, 84), (a < r) * al)
    spikes = (np.cos(phi * 11) > 0.62) * (a > 6) * smooth(26, 8, a) * 0.32
    col = over(col, (255, 214, 130), spikes)
    Rs = 6.5
    loops = [arc_pts(Rs, 118, 74, 4.6), arc_pts(Rs, -28, 40, 2.2)]
    flare = [(Rs * math.cos(math.radians(70)), Rs * math.sin(math.radians(70)))]
    for i in range(1, 15):  # one long flare tongue curling out to the upper right
        t = i / 14
        a_ = math.radians(70 - 95 * t)
        r_ = Rs + 17 * t
        flare.append((r_ * math.cos(a_), r_ * math.sin(a_) + 3 * math.sin(math.pi * t)))
    for pl, w in [(p, 0.8) for p in loops] + [(flare, 1.3)]:
        segs = list(zip(pl, pl[1:]))
        col = lines(col, d, sun, segs, w, (255, 150, 50), glow=1.1, glow_col=(255, 120, 40))
        col = lines(col, d, sun, segs, w * 0.4, (255, 236, 150))
    col = over(col, (255, 214, 120), a < Rs)
    col = over(col, (255, 240, 190), a < Rs * 0.72)
    col = over(col, (255, 252, 236), a < Rs * 0.42)
    # ash clouds: a stretched low shelf, dark crimson with sun-lit tops
    f, fu = clouds(d, 71, 2.4, 70, (1, 3.2, 1))
    lay = smooth(2, 9, elev) * smooth(30, 16, elev)
    col = cloud_paint(col, f + 0.22 * lay - 0.18, fu + 0.22 * lay - 0.18, 0.5,
                      [(110, 30, 42), (150, 44, 46), (206, 84, 56), (255, 150, 82)])
    # embers rising through the sky
    emb = stars(d, 72, 0.007) * smooth(60, 5, elev)
    col = np.maximum(col, emb[..., None] * np.array([255.0, 196, 96]))
    col = sparkles(col, d, rand_pts(73, 24, el=(10, 75), r=(0.4, 1.0)), (255, 220, 150))
    # volcano range on the horizon: basalt cones with glowing craters and lava runs
    rng = np.random.default_rng(74)
    h = np.zeros(elev.shape)
    lava = np.zeros(elev.shape, bool)
    for _ in range(13):
        c, w_, ht = rng.uniform(-180, 180), rng.uniform(7, 16), rng.uniform(3, 9)
        dz = (az - c + 180) % 360 - 180
        cone = np.minimum(ht * (1 - np.abs(dz) / w_), ht * 0.84)
        h = np.maximum(h, cone)
        crater = (np.abs(dz) < w_ * 0.16) & (elev < ht * 0.84) & (elev > ht * 0.84 - 0.6)
        run = np.zeros(elev.shape, bool)
        for xo in rng.uniform(-0.12, 0.12, 2) * w_:
            wig = xo + 0.6 * np.sin(elev * 1.3 + xo) + (ht * 0.84 - elev) * np.sign(xo) * 0.5
            run |= (np.abs(dz - wig) < 0.32) & (elev < ht * 0.84) & (elev > -2)
        lava |= (crater | run) & (cone > elev)
    h = np.floor(h * 2) / 2 + 0.5
    ground = (elev < h) & (elev > -40)
    col = over(col, (64, 24, 32), ground)
    col = over(col, (150, 52, 44), (elev < h) & (elev > h - 0.5) & (h > 1.2))
    col = over(col, (255, 140, 44), lava)
    # the basalt plain below, in perspective: plates (Voronoi cells on the ground plane) split by glowing lava cracks,
    # fading out toward the horizon where the plates get too small to draw, under a stepped lava haze
    gy = np.maximum(-d[..., 1], 1e-3)
    gx, gz = d[..., 0] / gy, d[..., 2] / gy
    f1, f2 = worley(gx * 0.9, gz * 0.9, 77)
    w = 0.05 + 0.004 * np.hypot(gx, gz)
    near = smooth(-2.5, -8, elev) * smooth(-30, -22, elev)
    col = over(col, (255, 110, 36), (f2 - f1 < w * 1.8) * near * 0.85)
    col = over(col, (255, 200, 90), (f2 - f1 < w * 0.7) * near)
    col = over(col, (236, 96, 52), post(smooth(-12, 0, elev), 3) * 0.5 * (elev < 0.5))
    # floating volcanic boulders, the big ones near the flight path
    rocks = [(-26, 24, 4.2), (24, 46, 3.4), (34, 18, 2.6), (-44, 44, 2.2), (-12, 54, 1.6), (14, 22, 1.4),
             (58, 30, 3.0), (-70, 20, 3.2), (96, 26, 2.4), (-104, 36, 2.8), (136, 22, 3.6), (-144, 28, 2.6),
             (176, 40, 2.0), (-8, 13, 1.2), (44, 62, 1.6), (-52, 66, 1.3), (80, 50, 1.1), (-86, 54, 1.4)]
    col = boulders(col, d, rocks, 76)
    return col


def saturn(d, elev, az):
    col = band_sky(elev, [(-90, (24, 52, 120)), (-8, (60, 132, 206)), (0, (156, 222, 250)), (5, (84, 160, 226)),
                          (15, (38, 88, 176)), (35, (18, 42, 118)), (90, (6, 14, 54))], 5)
    sky_up = 0.3 + 0.7 * smooth(-6, 0, elev)
    col = col + ((stars(d, 81, 0.010) * 225 + stars(d, 82, 0.003, 160) * 200) * sky_up)[..., None]
    # a deck of ice clouds below the horizon
    f, fu = clouds(d, 87, 2.6, 60, (1, 1.8, 1))
    lay = smooth(-30, -12, elev) * smooth(4, -1, elev)
    col = cloud_paint(col, f + 0.45 * lay - 0.4, fu + 0.45 * lay - 0.4, 0.5,
                      [(60, 112, 196), (104, 164, 228), (164, 216, 248), (226, 246, 255)])
    # the ring highway: a far band of ice dust arching over the flight path, edged with gold lines (REF-201)
    n = np.array([0.1, math.cos(math.radians(58)), math.sin(math.radians(58))])  # arc peaks 58 degrees up ahead
    n /= np.linalg.norm(n)
    off = np.degrees(np.arcsin(np.clip(d @ n, -1, 1)))
    dust = smooth(0.4, 0.7, fbm(qdir(d, 120) * 5 + 4.0, lattice(83), 3))
    col = over(col, (150, 220, 250), post(smooth(5, 0, np.abs(off)) * (0.4 + 0.6 * dust), 4) * 0.5 * smooth(-2, 6, elev))
    col = over(col, (255, 214, 110), (np.abs(np.abs(off) - 3.2) < 0.22) * smooth(-2, 6, elev) * 0.85)
    col = np.maximum(col, (stars(d, 84, 0.06) * (np.abs(off) < 4) * (elev > -1))[..., None] * np.array([235.0, 250, 255]))
    # the giant icy ringed planet up the flight path, translucent: the sky shows through body and rings
    g = dirv(4, 34)
    px, py, ok = local(d, g)
    px, py = np.degrees(px), np.degrees(py)
    r = np.hypot(px, py)
    Rp = 12.0
    halo = smooth(Rp + 9, Rp, r) * ok
    col = over(col, (120, 210, 255), post(halo, 3) * 0.4)
    tilt = math.radians(-20)
    rx, ry = px * math.cos(tilt) - py * math.sin(tilt), px * math.sin(tilt) + py * math.cos(tilt)
    re = np.hypot(rx, ry / 0.3) / Rp
    rings = ((1.24, 1.44, (150, 214, 245), 0.4), (1.5, 2.04, (160, 230, 255), 0.82), (1.6, 1.66, (255, 210, 90), 0.95),
             (1.86, 1.9, (230, 250, 255), 0.9), (2.13, 2.56, (196, 238, 255), 0.72), (2.3, 2.36, (255, 214, 100), 0.95))
    streak = post(0.5 + 0.5 * np.sin(re * 60), 3) * 0.16

    def ring_paint(c, front):
        half = (ry <= 0) if front else (ry > 0)
        for lo, hi, rc, al in rings:
            c = over(c, np.asarray(rc, float) * (1 - streak)[..., None], ((re > lo) & (re < hi) & ok & half) * al)
        return over(c, (236, 252, 255), ok & half & (((re > 2.56) & (re < 2.6)) | ((re > 1.5) & (re < 1.53))))

    col = ring_paint(col, False)
    body = (r < Rp) & ok
    nz = np.sqrt(np.clip(1 - (r / Rp) ** 2, 0, 1))
    lam = np.clip(0.45 * px / Rp + 0.5 * py / Rp + 0.75 * nz, 0, 1)
    lat = post(0.5 + 0.5 * np.sin(ry / Rp * 8 + 0.6), 4)
    pc = ramp(lat, [(0, (110, 200, 245)), (0.34, (186, 236, 255)), (0.67, (240, 226, 160)), (1, (150, 220, 250))])
    pc = pc * (0.72 + 0.28 * post(lam, 4))[..., None]
    col = over(col, pc, body * 0.9)
    col = over(col, (220, 248, 255), ok & (r < Rp) & (r > Rp - 0.6) & (px + py > -Rp * 0.4))
    col = ring_paint(col, True)
    # icy moons
    for m_az, m_el, mr, mc in ((-58, 22, 3.6, (214, 236, 255)), (52, 54, 1.8, (255, 226, 160)),
                               (-30, 58, 1.1, (180, 226, 255))):
        gm = dirv(m_az, m_el)
        qx, qy, ok2 = local(d, gm)
        qq = np.degrees(np.hypot(qx, qy))
        dark = np.degrees(np.hypot(qx + math.radians(mr * 0.5), qy + math.radians(mr * 0.45))) < mr
        col = over(col, mc, (qq < mr) & ok2)
        col = over(col, np.array(mc) * (0.5, 0.66, 0.86), (qq < mr) & ok2 & dark)
    # frozen comets: bright heads with tapered two-tone tails
    for c_az, c_el, L, ta in ((-34, 30, 14, 200), (38, 22, 11, -20), (-88, 44, 12, 210), (100, 30, 16, 190),
                              (150, 48, 10, -30), (-140, 24, 13, 200), (18, 62, 9, 230)):
        gc = dirv(c_az, c_el)
        m = d @ gc > math.cos(math.radians(L * 1.2))
        qx, qy, ok2 = local(d[m], gc)
        qx, qy = np.degrees(qx), np.degrees(qy)
        ux, uy = math.cos(math.radians(ta)), math.sin(math.radians(ta))
        al_, pp = qx * ux + qy * uy, np.abs(-qx * uy + qy * ux)
        wdt = 0.9 * (1 - al_ / L)
        c = col[m]
        c = over(c, (120, 210, 255), ((al_ > 0) & (al_ < L) & (pp < wdt)) * ok2 * 0.7)
        c = over(c, (220, 246, 255), ((al_ > 0) & (al_ < L * 0.7) & (pp < wdt * 0.4)) * ok2)
        hd = np.hypot(qx, qy)
        c = over(c, (170, 230, 255), (hd < 1.3) * ok2 * 0.5)
        c = over(c, (255, 255, 255), (hd < 0.7) * ok2)
        col[m] = c
    # floating ice crystal shards
    rng = np.random.default_rng(85)
    for _ in range(16):
        s_az, s_el, s = rng.uniform(-180, 180), rng.uniform(8, 70), rng.uniform(0.6, 1.5)
        rot = rng.uniform(-0.6, 0.6)
        gs = dirv(s_az, s_el)
        m = d @ gs > math.cos(math.radians(s * 3))
        qx, qy, ok2 = local(d[m], gs)
        qx, qy = np.degrees(qx) / s, np.degrees(qy) / s
        ax_, ay_ = qx * math.cos(rot) - qy * math.sin(rot), qx * math.sin(rot) + qy * math.cos(rot)
        gem = (np.abs(ax_) / 0.55 + np.abs(ay_) / 1.3 < 1) & ok2
        c = col[m]
        c = over(c, (120, 200, 250), gem)
        c = over(c, (214, 246, 255), gem & (ax_ < 0))
        col[m] = c
    col = sparkles(col, d, rand_pts(86, 30, el=(5, 85), r=(0.4, 1.1)), (210, 240, 255))
    return col


def cyber(d, elev, az):
    col = band_sky(elev, [(-90, (24, 8, 52)), (-10, (60, 22, 112)), (0, (214, 120, 246)), (4, (136, 60, 206)),
                          (14, (86, 34, 158)), (35, (48, 18, 102)), (90, (14, 5, 40))], 5)
    sky_up = 0.25 + 0.75 * smooth(-6, 0, elev)
    col = col + (stars(d, 91, 0.009) * 225 * sky_up)[..., None]
    col = np.maximum(col, (stars(d, 92, 0.003, 160) * sky_up)[..., None] * np.array([120.0, 255, 180]))
    # violet nebula wisps up high
    f, fu = clouds(d, 93, 2.2, 90, (1, 2.6, 1))
    lay = smooth(12, 22, elev) * smooth(70, 50, elev)
    col = cloud_paint(col, f + 0.3 * lay - 0.3, fu + 0.3 * lay - 0.3, 0.6, [(62, 24, 120), (84, 36, 150), (112, 52, 182)],
                      sky_mix=0.4, sky=col.copy())
    # neon grid floor below the horizon: a square grid on the ground plane y = -1, lines along Z violet (they run to
    # the vanishing point under the mothership), lines along X green; line width is the angle to each line's plane
    gy = np.maximum(-d[..., 1], 1e-3)
    sp = 0.5
    cx = np.round(d[..., 0] / gy / sp) * sp
    cz = np.round(d[..., 2] / gy / sp) * sp
    ax_d = np.degrees(np.abs(d[..., 0] + cx * d[..., 1]) / np.sqrt(1 + cx * cx))
    az_d = np.degrees(np.abs(d[..., 2] + cz * d[..., 1]) / np.sqrt(1 + cz * cz))
    fade = smooth(-3, -10, elev) * smooth(-30, -22, elev)
    col = over(col, (110, 50, 190), (elev < 0) * smooth(-14, 0, elev) * 0.5)
    col = over(col, (170, 96, 255), (ax_d < 0.13) * fade)
    col = over(col, (90, 255, 160), (az_d < 0.13) * fade)
    col = over(col, (130, 255, 190), (elev > -0.25) & (elev < 0.25))  # bright horizon line
    # the distant mothership up the flight path pouring a green tractor beam down toward the gate
    g = dirv(0, 31)
    px, py, ok = local(d, g)
    px, py = np.degrees(px), np.degrees(py)
    W, H = 19.0, 3.4
    e = np.hypot(px / W, py / H)
    beam_w = 5.5 + (-3.2 - py) * 0.5
    beam = (py < -3.2) & (np.abs(px) < beam_w) & ok & (elev > -8)
    stripes = post(0.5 + 0.5 * np.cos((py + 3.2) * 1.4), 3)
    col = over(col, (100, 255, 160), beam * (0.12 + 0.6 * post(smooth(-30, -3.2, py), 4)) * (0.8 + 0.2 * stripes))
    col = over(col, (210, 255, 225), beam * (np.abs(np.hypot(px / beam_w, ((py + 3.2) % 4.5 - 2.25) / 0.5) - 1) < 0.12)
               * smooth(-30, -6, py))
    col = over(col, (170, 255, 210), beam * (np.abs(px) > beam_w - 0.35) * 0.7)
    col = over(col, (160, 90, 255), smooth(1.5, 1.0, e) * ok * 0.35)
    hull = (e < 1) & ok
    top = post(np.clip(0.4 + py / H * 0.8 - px / W * 0.2, 0, 1), 3)
    hc = ramp(top, [(0, (52, 42, 96)), (0.5, (96, 86, 150)), (1, (150, 140, 200))])
    col = over(col, hc, hull)
    panel = hull & (py > -0.4) & (np.abs(((px + 1.6) % 3.2) - 1.6) < 0.1)
    col = over(col, (40, 32, 80), panel)
    dome = (np.hypot(px / 6.5, (py - 1.6) / 4.2) < 1) & (py > 1.6) & ok
    col = over(col, (126, 92, 220), dome)
    col = over(col, (196, 170, 255), dome & (np.hypot((px + 2.2) / 1.4, (py - 4.0) / 0.9) < 1))
    col = over(col, (170, 100, 255), hull & (np.abs(py + 0.3) < 0.35))  # violet rim band
    lights = hull & (np.abs(py + 1.3) < 0.35) & (np.abs(((px + 1.1) % 2.2) - 1.1) < 0.35)
    col = over(col, (110, 255, 170), lights)
    under = np.hypot(px / 8.0, (py + 3.0) / 1.2)
    col = over(col, (90, 255, 160), ok & (np.abs(under - 1) < 0.14))
    col = over(col, (220, 255, 230), ok & (np.abs(under - 1) < 0.05))
    # neon beam rings: green with a violet inner stripe and a soft glow (REF-204)
    for r_az, r_el, R, tlt, fl in ((-30, 18, 4.5, 10, 0.32), (28, 14, 3.6, -14, 0.3), (-64, 34, 3.2, 20, 0.4),
                                   (60, 38, 3.8, -8, 0.36), (110, 22, 4.2, 6, 0.3), (-112, 26, 4.0, -12, 0.34),
                                   (160, 34, 3.6, 16, 0.38), (-160, 18, 3.4, -6, 0.3), (14, 56, 2.6, 4, 0.45),
                                   (-18, 46, 2.2, -10, 0.4)):
        gr = dirv(r_az, r_el)
        m = d @ gr > math.cos(math.radians(R * 1.6))
        qx, qy, ok2 = local(d[m], gr)
        qx, qy = np.degrees(qx), np.degrees(qy)
        t_ = math.radians(tlt)
        ax_, ay_ = qx * math.cos(t_) - qy * math.sin(t_), qx * math.sin(t_) + qy * math.cos(t_)
        q = np.abs(np.hypot(ax_, ay_ / fl) - R)
        c = col[m]
        c = c + (np.exp(-q / 0.5) * 0.4 * ok2)[..., None] * np.array([60.0, 200, 120])
        c = over(c, (120, 255, 160), (q < 0.42) * ok2)
        c = over(c, (170, 90, 255), (q < 0.14) * ok2)
        col[m] = np.minimum(c, 255)
    # small UFOs with green beams
    for u_az, u_el, s in ((-48, 40, 2.4), (44, 28, 2.0), (-92, 16, 2.2), (86, 46, 1.8), (136, 16, 2.6),
                          (-136, 42, 2.0), (180, 26, 1.6)):
        gu = dirv(u_az, u_el)
        m = d @ gu > math.cos(math.radians(s * 4))
        qx, qy, ok2 = local(d[m], gu)
        qx, qy = np.degrees(qx) / s, np.degrees(qy) / s
        c = col[m]
        bw = 0.4 + (-0.2 - qy) * 0.3
        ub = ((qy < -0.2) & (qy > -2.6) & (np.abs(qx) < bw)) * ok2
        c = over(c, (110, 255, 160), ub * (0.1 + 0.6 * post(smooth(-2.6, -0.2, qy), 4)))
        disc = (np.hypot(qx, qy / 0.28) < 1) & ok2
        c = over(c, (160, 150, 210), disc)
        c = over(c, (100, 90, 160), disc & (qy < -0.05))
        c = over(c, (170, 110, 255), (np.hypot(qx / 0.42, (qy - 0.18) / 0.36) < 1) & (qy > 0.12) & ok2)
        c = over(c, (120, 255, 170), disc & (np.abs(qy + 0.12) < 0.07) & (np.abs(((qx + 0.2) % 0.4) - 0.2) < 0.08))
        col[m] = c
    col = sparkles(col, d, rand_pts(94, 26, el=(8, 85), r=(0.4, 1.1)), (220, 210, 255))
    return col


# ------------------------------------------------------------------------------------------------ sections 10-12 (Day 17)

def plane_deg(d, g):
    """local() in degrees per axis (atan), the frame lines() draws in; plus the valid mask"""
    px, py, ok = local(d, g)
    return np.degrees(np.arctan(px)), np.degrees(np.arctan(py)), ok


def plane_azel(g, x, y):
    """(az, el) of the point (x, y) degrees in the plane around g (inverse of plane_deg), for sparkles()"""
    e1 = np.cross(g, UP) / np.linalg.norm(np.cross(g, UP))
    e2 = np.cross(e1, g)
    v = g + math.tan(math.radians(x)) * e1 + math.tan(math.radians(y)) * e2
    v /= np.linalg.norm(v)
    return math.degrees(math.atan2(v[0], -v[2])), math.degrees(math.asin(v[1]))


def ground_ring(d, cx, cz, step, alpha):
    """circles (radius step, 2 step, ...) round (cx, cz) on the ground plane y = -1 as a line mask about `alpha`
    degrees wide at any depth; also the angle round the centre, the line width on the plane and the radius"""
    gy = np.maximum(-d[..., 1], 1e-3)
    gx, gz = d[..., 0] / gy - cx, d[..., 2] / gy - cz
    r = np.hypot(gx, gz)
    w = math.radians(alpha) * (1 / gy) ** 1.5  # between a radial (L) and a tangential (L^2) line's foreshortening
    return np.abs(r - np.round(r / step) * step) < w / 2, np.arctan2(gx, -gz), w, r


def horizon(d, elev, az):
    """section 10 Event Horizon: the darkest sky; the black hole and its gold ring up the flight path, stars bent into
    short arcs round it, ultraviolet inflow spirals, the accretion disc's dust lanes edge-on below the horizon"""
    col = band_sky(elev, [(-90, (12, 6, 24)), (-12, (30, 14, 50)), (-2, (50, 22, 82)), (0, (70, 30, 110)),
                          (3, (40, 18, 72)), (10, (22, 11, 44)), (25, (11, 7, 24)), (50, (6, 4, 14)), (90, (4, 3, 10))], 4)
    g = dirv(15, 35)
    a = ang(d, g)
    px, py, ok = plane_deg(d, g)
    r = np.hypot(px, py)
    phi = np.arctan2(py, px)
    # field stars thin out toward the hole (its own stars are the lensed arcs below)
    far = smooth(15, 30, a)
    col = col + (stars(d, 101, 0.008) * 215 * far)[..., None]
    col = np.maximum(col, (stars(d, 102, 0.003, 160) * far)[..., None] * np.array([190.0, 140, 255]))
    # ultraviolet inflow: two stepped spiral arms winding into the hole, and a stepped violet-to-amber glow
    sp = np.sin(2 * phi + 4.2 * np.log(np.maximum(r, 0.5)) - 1.0)
    arms = post(smooth(0.5, 1.0, sp) * smooth(62, 18, a) * smooth(7, 13, a), 3) * ok
    col = over(col, (96, 52, 190), arms * 0.26)
    for rr, al in ((40, 0.06), (28, 0.09), (19, 0.13)):
        col = over(col, (150, 90, 255), (a < rr) * al)
    # the accretion disc's dust lanes seen edge-on below the horizon: level bands of rubble and dust, amber seams
    wob = fbm(qdir(d, 90) * np.array([2.2, 9.0, 2.2]) + 3.0, lattice(103), 3)
    v = np.log(np.maximum(-elev, 0.0) + 2.0) * 4.2 + 2.2 * wob
    band = np.floor(v)
    tone = np.asarray([(26, 12, 44), (46, 22, 74), (34, 16, 58), (58, 28, 86)], float)[band.astype(int) % 4]
    below = elev < 0
    col = over(col, tone, below * smooth(-36, -24, elev))
    seam = (v - band < 0.07 + 0.02 * smooth(-2, -20, elev)) & below
    col = over(col, (255, 170, 70), seam * (0.25 + 0.6 * post(smooth(-28, -1, elev), 3)) * smooth(-34, -22, elev))
    col = over(col, (150, 90, 255), post(smooth(-6, 0, elev), 3) * 0.3 * below)
    # the thin amber rim on the horizon, a stepped amber haze just above it
    col = over(col, (255, 170, 70), post(smooth(5, 0, elev), 3) * 0.22 * (elev >= 0))
    col = over(col, (255, 184, 90), (np.abs(elev) < 0.35))
    # stars near the hole drawn as short arcs round it (lensing); longer the closer they sit
    Rh = 6.5
    rng = np.random.default_rng(104)
    near = (a < 32) & ok
    rn, pn = r[near], phi[near]
    cn = col[near]
    for _ in range(70):
        r0 = Rh * 2.6 + (28 - Rh * 2.6) * rng.uniform() ** 0.8
        p0 = rng.uniform(-math.pi, math.pi)
        span = (2.0 + 70 / r0) / r0
        tint = (255, 246, 255) if rng.uniform() < 0.6 else (200, 170, 255)
        dp = np.abs((pn - p0 + math.pi) % math.tau - math.pi)
        arc = (np.abs(rn - r0) < 0.16) & (dp < span / 2)
        cn = over(cn, tint, arc * (1 - 0.6 * dp / span))
    col[near] = cn
    # the hero: tilted accretion disc (back half, lensed arc over the top, shadow, photon ring, front half)
    t_ = math.radians(-14)
    rx, ry = px * math.cos(t_) - py * math.sin(t_), px * math.sin(t_) + py * math.cos(t_)
    re = np.hypot(rx, ry / 0.17)
    lo, hi = Rh * 1.45, Rh * 4.0
    tt = np.clip((re - lo) / (hi - lo), 0, 1)
    tex = 0.12 * post(0.5 + 0.5 * np.sin(re * 5.0), 3)
    dop = 0.78 + 0.22 * post(smooth(hi, -hi, rx), 3)  # the side turning toward us is brighter
    disc_c = ramp(post(tt, 6), [(0, (255, 248, 226)), (0.2, (255, 220, 130)), (0.42, (255, 176, 70)),
                                (0.66, (236, 104, 74)), (1, (130, 46, 150))]) * ((1 - tex) * dop)[..., None]
    disc = (re > lo) & (re < hi) & ok
    col = over(col, disc_c, disc & (ry > 0))
    pr = np.arctan2(ry, rx)
    top = smooth(-0.6, 0.9, np.sin(pr))
    thick = Rh * (0.16 + 0.42 * top)
    lens = (r > Rh * 1.06) & (r < Rh * 1.06 + thick) & ok
    lens_t = post(np.clip((r - Rh * 1.06) / np.maximum(thick, 1e-3), 0, 1), 3)
    col = over(col, ramp(lens_t, [(0, (255, 250, 232)), (0.5, (255, 214, 120)), (1, (255, 160, 64))]) *
               (0.7 + 0.3 * top)[..., None], lens)
    col = over(col, (2, 1, 6), (r < Rh) & ok)
    col = over(col, (255, 238, 196), (r >= Rh) & (r < Rh + 0.4) & ok)
    col = over(col, disc_c, disc & (ry <= 0))
    col = over(col, (255, 250, 236), ok & (np.abs(re - lo) < 0.12) & (ry <= 0))
    # rocks stretched into teardrops pointing at the hole, amber cracks along the stretch
    for b_az, b_el, s in ((-22, 26, 2.2), (-6, 50, 1.6), (44, 22, 2.0), (52, 50, 1.4), (-40, 44, 1.5), (30, 62, 1.1),
                          (-56, 18, 1.8), (76, 34, 1.6), (-12, 14, 1.2), (110, 20, 1.8), (-100, 30, 2.0),
                          (150, 40, 1.6), (-150, 22, 1.7)):
        gb = dirv(b_az, b_el)
        m = d @ gb > math.cos(math.radians(s * 4))
        hx, hy, hok = plane_deg(g[None], gb)
        th = math.atan2(hy[0], hx[0]) if hok[0] else 0.0
        qx, qy, ok2 = plane_deg(d[m], gb)
        qx, qy = np.floor(qx / s * 4) / 4, np.floor(qy / s * 4) / 4  # stepped voxel edges
        ta = qx * math.cos(th) + qy * math.sin(th)  # along the stretch, + toward the hole
        pp = -qx * math.sin(th) + qy * math.cos(th)
        tail = np.clip(ta / 2.6, 0, 1)
        body = np.where(ta < 0, np.hypot(ta, pp) < 0.9, np.abs(pp) < 0.9 * (1 - tail) ** 1.6) & (ta < 2.6) & ok2
        rim = np.where(ta < 0, np.hypot(ta, pp) < 1.05, np.abs(pp) < 1.05 * (1 - tail) ** 1.6) & (ta < 2.75) & ok2
        c = col[m]
        c = over(c, (255, 150, 60), rim & (ta > 0.4))
        c = over(c, ramp(post(np.clip(0.5 + 0.55 * pp, 0, 1), 3), [(0, (44, 28, 72)), (1, (104, 70, 150))]), body)
        c = over(c, (255, 184, 64), body & (np.abs(pp + 0.12 * np.sin(ta * 4)) < 0.1) & (ta > -0.5) & (ta < 2.0))
        col[m] = c
    col = sparkles(col, d, [p for p in rand_pts(105, 26, el=(8, 85), r=(0.4, 1.1)) if ang(dirv(p[0], p[1]), g) > 30],
                   (196, 160, 255))
    return col


def tower_puffs(towers, seed):
    """round puffs [(az, el, radius, lit side, squash)] stacked in rows narrowing to the top, one stack a tower
    [(az, half width, height)]; lit on the side toward the sun (az 0)"""
    rng = np.random.default_rng(seed)
    puffs = []
    for t_az, t_w, t_h in towers:
        rows = max(int(t_h / 5), 2)
        for k in range(rows + 1):
            y = k / rows
            w = t_w * (1 - 0.75 * y ** 1.4)
            for _ in range(int(3 + 3 * (1 - y))):
                puffs.append((t_az + rng.uniform(-w, w) * 0.75, t_h * y * 0.92 + rng.uniform(-1.5, 1.5),
                              max(w * 0.5, 2.8) * rng.uniform(0.8, 1.2), math.copysign(1, -t_az), 1.0))
    return puffs


def sea_puffs(seed):
    """the cloud sea: rows of flattened puffs all round, small near the horizon, big close below"""
    rng = np.random.default_rng(seed)
    puffs = []
    for el, r in ((-1.5, 2.6), (-3.5, 3.6), (-6.5, 5.0), (-10.5, 7.0), (-16, 9.5), (-23, 12.5), (-31, 16)):
        n = int(360 * math.cos(math.radians(el)) / (r * 1.3))
        off = rng.uniform(0, 360)
        for k in range(n):
            puffs.append((off + k * 360 / n + rng.uniform(-0.3, 0.3) * r, el + rng.uniform(-0.25, 0.25) * r,
                          r * rng.uniform(0.85, 1.2), 0.0, 0.62))
    return puffs


def gold_puffs(col, d, puffs, tones):
    """paint puffs [(az, el, radius, lit side, squash)] high ones first, low ones in front; each an ellipse shaded as
    a sphere lit from above and its lit side in four flat tones; the union outline is stepped on the quantised grid"""
    puffs = sorted(puffs, key=lambda t: -t[1])
    q = qdir(d, 90)
    qn = q / np.linalg.norm(q, axis=-1, keepdims=True)
    cover = np.zeros(d.shape[:-1], bool)
    masks = []
    for p_az, p_el, r, side, sq in puffs:
        g = dirv(p_az, p_el)
        m = d @ g > math.cos(math.radians(r * 1.15))
        masks.append(m)
        if m.any():
            qx, qy, ok = plane_deg(qn[m], g)
            cover[m] |= (np.hypot(qx / r, qy / (r * sq)) < 1) & ok
    for (p_az, p_el, r, side, sq), m in zip(puffs, masks):
        if not m.any():
            continue
        px, py, ok = plane_deg(d[m], g := dirv(p_az, p_el))
        px, py = px / r, py / (r * sq)
        inside = (np.hypot(px, py) < 1) & ok & cover[m]
        z = np.sqrt(np.clip(1 - px * px - py * py, 0, 1))
        lx, ly, lz = 0.3 * side, 0.85, 0.35  # light from above and a little behind: lit tops hug the upper edge
        lit = 0.22 + 0.85 * (px * lx + py * ly + z * lz) / math.sqrt(lx * lx + ly * ly + lz * lz)
        col[m] = over(col[m], np.asarray(tones, float)[np.clip((lit * 4).astype(int), 0, 3)], inside)
    return col


def olympus(d, elev, az):
    """section 11 Mount Olympus: the brightest sky so far; a low gold sun behind a distant terraced marble mountain with
    a round temple on its top, towers of gold cumulus either side, a golden cloud sea, far marble isles"""
    col = band_sky(elev, [(-90, (240, 200, 150)), (-4, (255, 226, 186)), (0, (255, 238, 204)), (3, (255, 222, 156)),
                          (12, (255, 208, 146)), (24, (252, 204, 158)), (38, (236, 200, 182)), (55, (190, 190, 222)),
                          (72, (144, 168, 232)), (90, (110, 150, 235))], 4)
    sun = dirv(0, 31)
    a = ang(d, sun)
    px, py, ok = plane_deg(d, sun)
    phi = np.arctan2(py, px)
    for rr, al in ((40, 0.12), (27, 0.2), (18, 0.3), (12, 0.45), (8.5, 0.6)):
        col = over(col, (255, 238, 180), (a < rr) * al)
    col = over(col, (255, 246, 214), (np.cos(phi * 14) > 0.6) * (a > 7) * smooth(42, 10, a) * 0.26 * ok)
    col = over(col, (255, 248, 226), a < 6.2)
    col = over(col, (255, 254, 246), a < 4.6)
    # far floating marble isles with tiny temples, hazed (drawn before the mountain and the clouds)
    for n, (iaz, iel, s, haze) in enumerate(((-44, 16, 4, 0.5), (-74, 24, 3, 0.58), (40, 20, 4, 0.5), (70, 12, 5, 0.42),
                                              (110, 18, 4, 0.55), (-112, 14, 4, 0.5), (156, 22, 3, 0.6),
                                              (-160, 17, 5, 0.48), (24, 40, 2.5, 0.6))):
        gi = dirv(iaz, iel)
        m = d @ gi > math.cos(math.radians(s * 3))
        qx, qy, ok2 = plane_deg(d[m], gi)
        qx, qy = qx / s, qy / s
        sx, sy = np.floor(qx * 6) / 6, np.floor(qy * 6) / 6
        rock = (sy < 0) & (np.abs(sx) < 1.0 + sy * (0.9 + 0.15 * np.sin(sx * 13 + n)))
        top = (np.abs(sx) < 1.0) & (sy >= 0) & (sy < 0.17)
        cols_ = (sy >= 0.17) & (sy < 0.62) & (np.abs(qx) < 0.5) & (np.abs((qx + 0.5) % 0.25 - 0.125) < 0.05)
        roof = (np.hypot(qx / 0.56, (qy - 0.62) / 0.36) < 1) & (qy >= 0.62)
        tree = np.hypot((qx + 0.78) / 0.12, (qy - 0.5) / 0.42) < 1
        c = col[m]
        sky = c.copy()
        c = over(c, (232, 210, 196), rock * ok2)
        c = over(c, (204, 178, 170), (rock & (sy < -0.5)) * ok2)
        c = over(c, (255, 250, 240), top * ok2)
        c = over(c, (255, 250, 240), cols_ * ok2)
        c = over(c, (255, 206, 70), roof * ok2)
        c = over(c, (96, 110, 70), tree * ok2)
        c = c + (sky - c) * haze
        col[m] = c
    # the temple mountain: terraced marble rising out of the cloud sea, backlit (gold rim on every step of the
    # skyline), two shoulders, ridges and gullies in three flat shades, colonnades and cypresses on some ledges
    dz = (az + 180) % 360 - 180
    ad = np.abs(dz)
    hm = np.maximum.reduce([26.0 * np.clip(1 - (ad - 4.5) / 32, 0, 1) ** 1.7,
                            16.0 * np.clip(1 - np.abs(dz + 16) / 17, 0, 1) ** 1.3,
                            13.0 * np.clip(1 - np.abs(dz - 18) / 15, 0, 1) ** 1.3,
                            6.0 * np.clip(1 - ad / 46, 0, 1)])
    hm = hm + 1.8 * np.sin(dz * 0.7 + 0.5) * np.sin(dz * 0.31) * (hm > 3)
    hm = np.where(ad < 4.5, 26.0, np.minimum(hm, 25.0))  # a flat summit for the temple
    hq = np.floor(hm / 2.4) * 2.4 + 0.6  # stepped terraces
    mtn = (elev < hq) & (elev > -12) & (ad < 46)
    rid = np.arctan2(dz, 27.0 - elev)  # direction down from the summit: ridges and gullies fan out from the top
    shade = post(np.clip(0.5 + 0.38 * np.sin(rid * 11 + 0.8 * np.sin(rid * 5)) - dz / 90, 0, 1), 3)
    mc = ramp(shade, [(0, (210, 180, 180)), (0.5, (230, 206, 198)), (1, (246, 230, 220))])
    mc = mc + (np.array([252.0, 248, 242]) - mc) * post(smooth(12, 22, elev), 3)[..., None] * 0.8  # bright top
    mc = mc + (col - mc) * (0.3 * smooth(14, 2, elev))[..., None]  # lower slopes fade into the haze
    col = over(col, mc, mtn)
    lv = np.floor((elev - 0.6) / 2.4)
    u = elev - 0.6 - lv * 2.4  # height above this terrace's ledge
    terr = mtn & (elev > 15) & (elev < hq - 0.5)  # temple terraces on the upper slopes
    col = over(col, (198, 166, 164), terr & (u < 0.3))
    colon = terr & (u > 0.3) & (u < 1.4) & (np.abs((dz % 1.0) - 0.5) < 0.16) & (np.sin(dz * 0.23 + lv * 1.9) > 0.2)
    col = over(col, (255, 248, 238), colon)
    col = over(col, (236, 212, 196), terr & (u > 1.4) & (u < 1.65) & (np.sin(dz * 0.23 + lv * 1.9) > 0.2))
    cyx = (dz + 3.7 * lv) % 4.3 - 2.15
    cyp = mtn & (elev < 15) & (np.abs(cyx) < 0.34 * (1 - u / 2.0)) & (u < 2.0) & (elev < hq - 0.3) & \
        (np.sin(dz * 0.5 + lv * 2.3) > 0.4)
    col = over(col, (84, 104, 70), cyp)
    col = over(col, (126, 146, 84), cyp & (cyx < -0.08))
    col = over(col, (255, 214, 120), (elev < hq) & (elev > hq - 0.5) & (ad < 46) & (hq > 1.5))
    # the round temple on the summit, dark against the sun: three steps, columns, a gold dome and a brazier flame
    tx, ty = dz, elev - 26.0
    steps = (ty >= 0) & (ty < 1.2) & (np.abs(tx) < 4.2 - np.floor(ty / 0.4) * 0.35)
    colm = (ty >= 1.2) & (ty < 4.4) & (np.abs(tx) < 3.1) & (np.abs((tx + 3.1) % 0.775 - 0.39) < 0.17)
    beam = (ty >= 4.4) & (ty < 5.1) & (np.abs(tx) < 3.4)
    dome = (np.hypot(tx / 2.9, (ty - 5.1) / 2.6) < 1) & (ty >= 5.1)
    col = over(col, (206, 172, 160), steps)
    col = over(col, (255, 214, 120), steps & ((ty % 0.4) > 0.3))
    col = over(col, (220, 188, 174), colm)
    col = over(col, (255, 226, 150), colm & ((tx + 3.1) % 0.775 < 0.3))
    col = over(col, (214, 180, 166), beam)
    col = over(col, (255, 206, 70), beam & (ty > 4.85))
    col = over(col, ramp(post(np.clip(0.4 - tx / 5 + (ty - 5.1) / 6, 0, 1), 3),
                         [(0, (214, 140, 40)), (0.5, (246, 190, 60)), (1, (255, 230, 140))]), dome)
    flame = (np.abs(tx) < 0.55 * (1 - (ty - 7.7) / 1.6)) & (ty >= 7.7) & (ty < 9.3)
    col = over(col, (255, 160, 50), flame)
    col = over(col, (255, 240, 170), flame & (np.abs(tx) < 0.22))
    # towers of gold cumulus framing the mountain and a golden cloud sea, puff by puff
    tones = [(236, 180, 146), (250, 206, 160), (255, 228, 188), (255, 246, 228)]
    col = gold_puffs(col, d, tower_puffs(((166, 15, 26), (-152, 11, 22), (118, 13, 30), (-110, 12, 28), (-70, 8, 24),
                                          (74, 8, 28), (-41, 10, 38), (43, 11, 44)), 115) + sea_puffs(116), tones)
    f2, fu2 = clouds(d, 112, 3.6, 80)
    thr2 = 0.72 + 0.04 * smooth(30, 70, elev) + 0.2 * smooth(26, 14, a) + 0.4 * smooth(18, 10, elev)
    col = cloud_paint(col, f2, fu2, thr2, [(250, 214, 176), (255, 244, 226)])  # high puffs only, none over the hero
    col = sparkles(col, d, [p for p in rand_pts(113, 22, el=(12, 80), r=(0.4, 1.0)) if ang(dirv(p[0], p[1]), sun) > 16],
                   (255, 236, 160))
    return col


ZODIAC = (  # stick drawings in a unit box, one per sign, Aries first
    [[(-1, 0.1), (-0.5, 0.6), (0.2, 0.5), (0.9, -0.2)]],
    [[(-1, 0.9), (-0.4, 0.1), (0, -0.3), (0.4, 0.1), (1, 0.9)], [(0, -0.3), (0, -0.9)]],
    [[(-0.5, 0.9), (-0.5, -0.9)], [(0.5, 0.9), (0.5, -0.9)], [(-0.5, 0.55), (0.5, 0.55)]],
    [[(-0.9, 0.5), (-0.2, 0), (0.6, 0.6)], [(-0.2, 0), (0.2, -0.8)]],
    [[(0.8, -0.6), (0.2, -0.6), (-0.4, -0.2), (-0.5, 0.4), (-0.1, 0.8), (0.3, 0.5)], [(-0.4, -0.2), (-0.9, -0.7)]],
    [[(-0.9, 0.8), (-0.3, 0.3), (0.1, -0.2), (0.8, -0.5)], [(0.1, -0.2), (-0.2, -0.9)], [(-0.3, 0.3), (0.4, 0.6)]],
    [[(-0.9, -0.4), (0, 0.6), (0.9, -0.4), (-0.9, -0.4)]],
    [[(-0.9, 0.7), (-0.5, 0.3), (-0.2, -0.2), (0.2, -0.6), (0.7, -0.5), (0.9, -0.1)], [(-0.9, 0.7), (-0.6, 1.0)]],
    [[(-0.8, -0.8), (0.8, 0.8)], [(0.8, 0.8), (0.25, 0.8)], [(0.8, 0.8), (0.8, 0.25)], [(-0.6, 0.2), (0.2, -0.6)]],
    [[(-0.9, 0.6), (0, -0.6), (0.9, 0.4), (-0.9, 0.6)]],
    [[(-0.9, 0.4), (-0.5, 0.7), (-0.1, 0.3), (0.3, 0.6), (0.8, 0.2)],
     [(-0.9, -0.4), (-0.5, -0.1), (-0.1, -0.5), (0.3, -0.2), (0.8, -0.6)]],
    [[(-0.9, 0.8), (-0.6, 0.2), (-0.2, -0.4), (0.4, -0.6), (0.9, -0.2)], [(-0.9, 0.8), (-0.5, 0.95)]],
)


def pantheon(d, elev, az):
    """section 12 Astral Pantheon: deep teal night; a rose-gold zodiac wheel of twelve constellation drawings round
    one rose-gold pole star up the flight path, a faint chart grid, a ring of glass columns on a teal mist shelf, a
    star-chart glass floor below"""
    col = band_sky(elev, [(-90, (6, 30, 46)), (-10, (14, 64, 84)), (-1, (22, 100, 114)), (0, (24, 120, 130)),
                          (4, (18, 92, 108)), (12, (12, 62, 82)), (28, (7, 38, 58)), (55, (4, 24, 42)), (90, (3, 18, 34))],
                   5)
    up = smooth(-1, 1, elev)
    col = col + ((stars(d, 121, 0.011) * 225 + stars(d, 122, 0.004, 160) * 200) * up)[..., None]
    col = np.maximum(col, (stars(d, 123, 0.002, 200) * up)[..., None] * np.array([255.0, 190, 170]))
    col = np.maximum(col, (stars(d, 124, 0.002, 200) * up)[..., None] * np.array([150.0, 240, 235]))
    pole = dirv(0, 35)
    a = ang(d, pole)
    px, py, ok = plane_deg(d, pole)
    r = np.hypot(px, py)
    # faint chart grid round the pole: a circle every 10 degrees, a meridian every 15
    grid_c = (np.abs(a - np.round(a / 10) * 10) < 0.09) & (a > 5)
    e1 = np.cross(pole, UP) / np.linalg.norm(np.cross(pole, UP))
    pa = np.arctan2(d @ np.cross(e1, pole), d @ e1)  # angle round the pole, valid over the whole sphere
    mer = np.degrees(np.abs((pa + math.pi / 24) % (math.pi / 12) - math.pi / 24) * np.sin(np.radians(a)))
    grid = (grid_c | ((mer < 0.08) & (a > 8))) & (elev > 0.5)
    col = over(col, (60, 170, 176), grid * 0.32 * smooth(0.5, 4, elev))
    # glass colonnade round the whole horizon under a rose-gold beam, feet in the mist shelf
    hcol = 10.0
    cx = (az + 180) % 6.0 - 3.0
    shaft = (np.abs(cx) < 0.75) & (elev > -2) & (elev < hcol)
    col = over(col, (120, 210, 214), shaft * 0.26)
    col = over(col, (210, 246, 244), (shaft & (cx < -0.5)) * 0.55)
    col = over(col, (255, 170, 140), (np.abs(cx) < 1.0) & (elev >= hcol - 0.55) & (elev < hcol))
    col = over(col, (255, 196, 160), (elev >= hcol) & (elev < hcol + 0.4))
    # the rose-gold zodiac wheel: inner and outer rims, twelve spokes, the twelve signs, the pole star
    wheel = (np.abs(r - 7.5) < 0.11) | (np.abs(r - 18.5) < 0.13) | (np.abs(r - 19.4) < 0.08)
    spk = np.degrees(np.arctan2(py, px)) % 30
    wheel |= (np.radians(np.minimum(spk, 30 - spk)) * r < 0.1) & (r > 7.5) & (r < 18.5)
    wheel &= ok
    glow = np.exp(-np.abs(r - 18.5) / 1.2) + np.exp(-np.abs(r - 7.5) / 1.0)
    col = np.minimum(col + (glow * 0.22 * ok)[..., None] * np.array([255.0, 150, 120]), 255)
    col = over(col, (255, 176, 146), wheel)
    segs, nodes = [], []
    for k, fig in enumerate(ZODIAC):
        th = math.radians(75 - 30 * k)
        fx, fy = 13 * math.cos(th), 13 * math.sin(th)
        for pl in fig:
            pts = [(fx + 2.7 * x, fy + 2.7 * y) for x, y in pl]
            segs += list(zip(pts, pts[1:]))
            nodes += [plane_azel(pole, x, y) + (1.0,) for x, y in pts]
    col = lines(col, d, pole, segs, 0.24, (240, 252, 255), glow=0.7, glow_col=(90, 200, 210))
    col = sparkles(col, d, nodes, (255, 250, 246))
    for rr, al in ((7, 0.14), (4.6, 0.24), (2.8, 0.4)):
        col = over(col, (255, 170, 140), (a < rr) * al)
    col = sparkles(col, d, [(0, 35, 4.2)], (255, 186, 150))
    col = over(col, (255, 246, 236), a < 0.55)
    # the mist shelf: stretched Neon teal wisps along the horizon
    f, fu = clouds(d, 125, 2.4, 70, (1, 3.4, 1))
    lay = smooth(-8, -1, elev) * smooth(8, 2, elev)
    col = cloud_paint(col, f + 0.45 * lay - 0.4, fu + 0.45 * lay - 0.4, 0.5,
                      [(26, 110, 120), (40, 150, 154), (60, 190, 186), (120, 226, 218)], sky_mix=0.35, sky=col.copy())
    # star-chart glass floor: dim reflected stars, rose-gold circles and white spokes round a point ahead
    below = elev < 0
    col = col + ((stars(d * np.array([1.0, -1.0, 1.0]), 121, 0.011) * 80) * below)[..., None]
    ring, ang_g, w, gr = ground_ring(d, 0.0, -5.0, 1.0, 0.16)
    spoke = (np.abs((ang_g + math.pi / 12) % (math.pi / 6) - math.pi / 12) * gr < w / 2) & (gr > 0.6)
    fade = smooth(-5, -11, elev) * smooth(-32, -22, elev)
    col = over(col, (255, 170, 140), ring * fade * 0.8 * below)
    col = over(col, (200, 240, 240), spoke * fade * 0.45 * below)
    col = over(col, (150, 240, 235), (elev > -0.25) & (elev < 0.25))
    # floating glass prisms with rose-gold caps
    rng = np.random.default_rng(126)
    for _ in range(14):
        s_az, s_el, s = rng.uniform(-180, 180), rng.uniform(12, 70), rng.uniform(0.7, 1.4)
        gs = dirv(s_az, s_el)
        if ang(gs, pole) < 27:
            continue
        m = d @ gs > math.cos(math.radians(s * 3))
        qx, qy, ok2 = plane_deg(d[m], gs)
        qx, qy = qx / s, qy / s
        gem = (np.abs(qx) / 0.42 + np.abs(qy) / 1.4 < 1) & ok2
        c = col[m]
        c = over(c, (90, 190, 196), gem * 0.6)
        c = over(c, (200, 244, 240), (gem & (qx < 0)) * 0.7)
        c = over(c, (255, 176, 146), gem & (np.abs(qy) > 1.0))
        col[m] = c
    return col


# ------------------------------------------------------------------------------------------------ sections 13-16 (Day 18)

def bezier(a, b, c, n=10):
    """quadratic Bezier a -> c pulled toward b, n + 1 points (plane degrees)"""
    return [((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * b[0] + t * t * c[0],
             (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * b[1] + t * t * c[1]) for t in np.linspace(0, 1, n + 1)]


def taper(px, py, pts, w0, w1):
    """signed distance (degrees) to a polyline whose width runs from w0 at its first point to w1 at its last"""
    n = len(pts) - 1
    best = np.full(px.shape, 1e9)
    for i, ((ax, ay), (bx, by)) in enumerate(zip(pts, pts[1:])):
        vx, vy = bx - ax, by - ay
        t = np.clip(((px - ax) * vx + (py - ay) * vy) / max(vx * vx + vy * vy, 1e-12), 0, 1)
        best = np.minimum(best, np.hypot(px - ax - t * vx, py - ay - t * vy) - (w0 + (w1 - w0) * (i + t) / n) / 2)
    return best


def calm(az, elev):
    """the route area: where rings, pickups and props are seen, widened by the skybox sway (SkyMotion, 18 degrees)"""
    return (np.abs(az) < 45) & (elev > 4) & (elev < 33)


def chrono(d, elev, az):
    """section 13 Chrono Sanctum: plum-to-amber dusk; a huge low sun up the flight path at 25 degrees that is also a
    clock face (hour marks, two dark hands at ten past ten, a brass hub with a turquoise jewel), its lower half deep red
    and crossed by level veils of blown sand, backlit dune ridges on the horizon over a rippled dune sea, far streams
    of sand falling upward and faint brass gears high in the plum sky. The route sees the dim red lower disc, darker
    than the sand, brass and ivory props"""
    col = band_sky(elev, [(-90, (150, 96, 70)), (-30, (226, 170, 110)), (-12, (206, 140, 100)), (-2, (236, 160, 104)),
                          (0, (255, 176, 96)), (4, (252, 156, 94)), (9, (236, 126, 98)), (15, (204, 100, 104)),
                          (22, (160, 78, 104)), (32, (114, 56, 94)), (48, (76, 44, 80)), (68, (58, 38, 72)),
                          (90, (50, 34, 66))], 4)
    sun = dirv(0, 25)
    up = smooth(28, 55, elev)
    col = col + (stars(d, 131, 0.006) * 210 * up)[..., None]
    col = np.maximum(col, (stars(d, 132, 0.002, 160) * up)[..., None] * np.array([120.0, 240, 220]))
    # faint brass gears turning high in the plum sky, away from the route
    for g_az, g_el, R, n_t, rot in ((-78, 46, 11, 14, 0.1), (96, 54, 14, 18, 0.3), (-142, 36, 9, 12, 0.0),
                                    (152, 60, 12, 16, 0.2), (72, 30, 6, 10, 0.4), (-108, 66, 7, 10, 0.1)):
        gg = dirv(g_az, g_el)
        m = d @ gg > math.cos(math.radians(R * 1.4))
        qx, qy, ok2 = plane_deg(d[m], gg)
        sx, sy, _ = plane_deg(sun[None], gg)  # lit on the side toward the sun
        lit = (qx * sx[0] + qy * sy[0]) / (math.hypot(sx[0], sy[0]) or 1.0) > R * 0.55
        r = np.hypot(qx, qy)
        th = np.arctan2(qy, qx) + rot
        fr = (th * 6 / math.tau) % 1  # six spokes
        gear = ((r > R * 0.74) & (r < R * 0.9)) | ((r >= R * 0.9) & (r < R * 1.06) & ((th * n_t / math.tau) % 1 < 0.5))
        gear |= (np.minimum(fr, 1 - fr) * math.tau / 6 * r < R * 0.05) & (r < R * 0.76) | (r < R * 0.15)
        c = col[m]
        c = over(c, (40, 24, 52), (gear & ok2) * 0.5)
        c = over(c, (214, 150, 90), (gear & ok2 & lit) * 0.3)
        c = over(c, (64, 224, 200), ((r < R * 0.06) & ok2) * 0.8)
        col[m] = c
    # the clock-sun: stepped amber glow, a disc deep red below and amber above, a bright upper limb
    px, py, ok = plane_deg(d, sun)
    r = np.hypot(px, py)
    R = 13.0
    for rr, al in ((24, 0.08), (19, 0.14), (15.5, 0.22)):
        col = over(col, (255, 170, 100), (r < rr) * ok * al)
    disc = (r < R) & ok
    tone = ramp(post(np.clip((py + R) / (2 * R), 0, 1), 5), [(0, (212, 72, 70)), (0.25, (230, 94, 74)),
                                                            (0.5, (246, 124, 80)), (0.75, (255, 158, 92)),
                                                            (1, (255, 196, 116))])
    col = over(col, tone, disc)
    col = over(col, (255, 222, 156), disc & (r > R - 0.5) & (py > -R * 0.2))
    # hour marks (the lower ones half hidden in the sand haze) and two hands at ten past ten
    th = np.degrees(np.arctan2(py, px))
    hr = (90 - th) % 30
    mark = disc & (r > R * 0.76) & (r < R * 0.92) & (np.radians(np.minimum(hr, 30 - hr)) * r < 0.3)
    col = over(col, (92, 36, 58), mark * np.clip(0.35 + py / R, 0.25, 0.9))
    big = disc & (r > R * 0.7) & (r < R * 0.92) & (np.radians(np.minimum((90 - th) % 90, 90 - (90 - th) % 90)) * r < 0.5)
    col = over(col, (64, 224, 200), big & (py > -R * 0.3))
    for ang_h, ln, w in ((150, 0.55, 1.0), (30, 0.84, 0.7)):
        tip = (ln * R * math.cos(math.radians(ang_h)), ln * R * math.sin(math.radians(ang_h)))
        hand = taper(px, py, [(0.0, 0.0), tip], w, w * 0.35) < 0
        col = over(col, (70, 30, 58), hand & ok)
        col = over(col, (236, 170, 96), (hand & ok) & (taper(px, py + 0.22, [(0.0, 0.0), tip], w, w * 0.35) >= 0))
    col = over(col, (214, 156, 80), (r < 1.3) & ok)
    col = over(col, (64, 224, 200), (r < 0.6) & ok)
    # veils of blown sand: long level bands across the lower sun and the dusk below it, each one flat dusty tone
    near = smooth(95, 25, np.abs(az))
    for k, (top, th_, amp, fq, ph, tone_, al) in enumerate(((16.0, 2.8, 1.0, 3, 0.3, (222, 116, 104), 0.82),
                                                            (11.5, 2.4, 0.9, 4, 1.7, (198, 100, 104), 0.85),
                                                            (7.5, 3.2, 0.8, 5, 2.9, (178, 88, 100), 0.85),
                                                            (3.8, 2.2, 0.6, 6, 4.1, (234, 138, 104), 0.7))):
        y = top + amp * np.sin(np.radians(az) * fq + ph) + 0.45 * np.sin(np.radians(az) * fq * 3 + 2 * ph)
        y = np.floor(y * 2) / 2
        low = y - th_ * (0.7 + 0.3 * np.sin(np.radians(az) * 2 + k))
        band = (elev < y) & (elev > low)
        col = over(col, tone_, band * al * (0.35 + 0.65 * near))
        col = over(col, (255, 190, 128), ((elev < y) & (elev > y - 0.35)) * near * 0.6)
    # far streams of sand falling upward out of the dunes
    for k, s_az in enumerate((58, 104, 146, -66, -118, -164, 180)):
        dz = np.abs((az - s_az + 180) % 360 - 180) * np.cos(np.radians(elev))
        top = 34 + 9 * math.sin(k * 1.7)
        run = (elev > 2) & (elev < top)
        col = over(col, (255, 190, 110), (dz < 0.9) * run * 0.18 * smooth(top, top - 12, elev))
        col = over(col, (255, 220, 150), (dz < 0.28) * run * ((elev * 0.9 + k * 0.37) % 1 < 0.55) * smooth(top, 4, elev))
    # backlit dunes: a far dusty ridge line and a near one that runs down into the rippled dune sea
    for k, (seed, n, hmax, wmin, wmax) in enumerate(((133, 16, 7.0, 10, 24), (134, 12, 3.6, 14, 30))):
        rng = np.random.default_rng(seed)
        h = np.zeros(elev.shape)
        for _ in range(n):
            c0, w_, ht = rng.uniform(-180, 180), rng.uniform(wmin, wmax), rng.uniform(hmax * 0.4, hmax)
            x = ((az - c0 + 180) % 360 - 180) / w_
            h = np.maximum(h, ht * np.where(x < 0, np.clip(1 + x, 0, 1) ** 1.6, np.clip(1 - x / 0.3, 0, 1)))
        h = np.floor(h * 2) / 2 + (0.8 if k == 0 else -0.6)
        if k == 0:
            col = over(col, (146, 74, 94), (elev < h) & (elev > -2))
            col = over(col, (255, 178, 112), (elev < h) & (elev > h - 0.45) & (h > 1.2))
        else:
            fill = ramp(np.floor(elev / 3) * 3 + 1.5, [(-30, (226, 170, 110)), (-12, (204, 138, 100)),
                                                       (-2, (160, 88, 92)), (6, (120, 60, 84))])
            col = over(col, fill, (elev < h) & (elev > -40))
            col = over(col, (255, 196, 124), (elev < h) & (elev > h - 0.4) & (h > 0.4))
    gy = np.maximum(-d[..., 1], 1e-3)
    gx, gz = d[..., 0] / gy, d[..., 2] / gy
    rip = (gz * 1.4 + 0.5 * np.sin(gx * 1.3) + 0.2 * np.sin(gx * 4.1)) % 1
    col = over(col, (150, 86, 80), (rip < 0.14) * smooth(-3, -9, elev) * smooth(-34, -24, elev) * 0.55)
    col = over(col, (246, 196, 132), ((rip > 0.14) & (rip < 0.2)) * smooth(-3, -9, elev) * smooth(-34, -24, elev) * 0.5)
    pts = [p for p in rand_pts(135, 30, el=(30, 85), r=(0.4, 1.0)) if ang(dirv(p[0], p[1]), sun) > 26]
    col = sparkles(col, d, pts[:18], (255, 226, 170))
    col = sparkles(col, d, pts[18:], (150, 255, 236))
    return col


def worldtree(d, elev, az):
    """section 14 World Tree: a night forest sky; the tree's crown up the flight path at 40 degrees, a dark canopy dome
    lit by hundreds of gold lantern dots, branch lines running in to it from both sides with gold-green sap veins and
    hanging lantern-fruits, green starlight shed by the leaves, a Neon canopy mist on the horizon and the forest canopy
    below dotted with lanterns; no trunk, so the route sees open dark green sky"""
    col = band_sky(elev, [(-90, (4, 24, 18)), (-30, (16, 70, 50)), (-8, (24, 104, 74)), (-1, (36, 150, 100)),
                          (0, (40, 170, 110)), (3, (34, 146, 98)), (8, (24, 110, 80)), (15, (16, 80, 62)),
                          (24, (11, 58, 46)), (38, (7, 40, 33)), (60, (5, 31, 26)), (90, (4, 26, 22))], 4)
    up = smooth(-1, 4, elev)
    col = np.maximum(col, (stars(d, 141, 0.009) * up)[..., None] * np.array([150.0, 255, 140]))
    col = np.maximum(col, (stars(d, 142, 0.0025, 160) * up)[..., None] * np.array([255.0, 236, 160]))
    g = dirv(0, 40)
    px, py, ok = plane_deg(d, g)
    # the crown: a wide stepped dome over a flatter underside, leaf clusters in three dark greens, a warm inner glow
    qx, qy = np.floor(px / 0.7) * 0.7, np.floor(py / 0.7) * 0.7
    a_ = np.arctan2(qy + 4, qx)
    e = np.where(qy >= -4, np.hypot(qx / 23, (qy + 4) / 15) - 0.05 * np.sin(a_ * 11),
                 np.hypot(qx / 23, (qy + 4) / 6.5) - 0.04 * np.sin(qx * 0.9))
    crown = (e < 1) & ok
    leaf = post(fbm(qdir(d, 120) * 7 + 3.0, lattice(143), 3), 3)
    cc = ramp(leaf, [(0, (6, 38, 30)), (0.5, (12, 56, 40)), (1, (22, 80, 52))])
    col = over(col, cc, crown)
    col = over(col, (255, 196, 96), crown * post(smooth(1.0, 0.1, e), 3) * 0.2)
    col = over(col, (70, 150, 80), crown & (e > 0.93) & (qy > -4))
    lan = stars(d, 144, 0.1 + 0.14 * np.clip(1 - e, 0, 1), 150) * crown
    col = np.maximum(col, lan[..., None] * np.array([255.0, 214, 110]))
    col = np.maximum(col, (stars(d, 145, 0.03, 150) * crown)[..., None] * np.array([255.0, 248, 210]))
    # branch lines running in to the crown from both sides: dark bark, a mossy lit top, a gold-green sap vein
    branches = ((bezier((-64, -14), (-44, -14), (-20, -7)), 3.4, 1.0), (bezier((-62, 20), (-42, 12), (-18, 3)), 2.6, 0.8),
                (bezier((-36, 44), (-24, 26), (-8, 11)), 1.8, 0.6), (bezier((65, -12), (46, -15), (21, -7)), 3.6, 1.0),
                (bezier((62, 16), (44, 15), (19, 4)), 2.4, 0.8), (bezier((40, 42), (26, 27), (9, 12)), 1.6, 0.6))
    for pts, w0, w1 in branches:
        body = (taper(px, py, pts, w0, w1) < 0) & ok
        col = over(col, (28, 22, 18), body)
        col = over(col, (64, 118, 62), body & (taper(px, py + 0.45, pts, w0, w1) >= 0))
        col = lines(col, d, g, list(zip(pts, pts[1:])), 0.16, (200, 255, 120), glow=0.45, glow_col=(60, 180, 90))
        for t_ in (0.3, 0.62):  # hanging lantern-fruits
            i = int(t_ * (len(pts) - 1))
            fx, fy = pts[i][0], pts[i][1] - (w0 + (w1 - w0) * t_) / 2
            stem = (np.abs(px - fx) < 0.08) & (py < fy) & (py > fy - 1.8) & ok
            col = over(col, (40, 30, 22), stem)
            fr = np.hypot(px - fx, py - (fy - 2.5))
            col = over(col, (255, 190, 80), (fr < 1.5) * ok * 0.25)
            col = over(col, (255, 214, 110), (fr < 0.8) & ok)
            col = over(col, (255, 248, 220), (fr < 0.3) & ok)
    # canopy mist: stretched Neon green wisps along the horizon
    f, fu = clouds(d, 146, 2.4, 70, (1, 3.4, 1))
    lay = smooth(-8, -1, elev) * smooth(9, 2, elev)
    col = cloud_paint(col, f + 0.45 * lay - 0.4, fu + 0.45 * lay - 0.4, 0.5,
                      [(24, 104, 74), (36, 140, 96), (60, 190, 120), (120, 236, 160)], sky_mix=0.35, sky=col.copy())
    # the forest canopy far below, dotted with lanterns
    col = gold_puffs(col, d, sea_puffs(147), [(8, 40, 30), (14, 60, 42), (22, 84, 56), (40, 120, 72)])
    low = stars(d, 148, 0.05, 200) * smooth(-1.5, -4, elev)
    col = np.maximum(col, low[..., None] * np.array([255.0, 214, 110]))
    pts = [p for p in rand_pts(149, 24, el=(10, 85), r=(0.4, 1.0))
           if not calm(np.array(p[0]), np.array(p[1])) and ang(dirv(p[0], p[1]), g) > 22]
    col = sparkles(col, d, pts, (210, 255, 150))
    return col


def lagoon(d, elev, az):
    """section 15 Starsea Lagoon: inside a glowing aqua lagoon; overhead the water's surface seen from below with a net
    of light on it, one bright pearl glow up the flight path at 40 degrees with soft shafts of light, waterfalls pouring
    upward into the surface far round the horizon off floating reefs, stars sinking like pearls, bubbles; the route
    sees a calm mid aqua, darker than the pearl and gold props"""
    col = band_sky(elev, [(-90, (30, 150, 170)), (-30, (90, 220, 210)), (-6, (140, 240, 226)), (0, (170, 255, 235)),
                          (5, (126, 236, 226)), (11, (84, 208, 214)), (18, (52, 172, 196)), (27, (34, 144, 180)),
                          (40, (24, 126, 166)), (62, (18, 114, 156)), (90, (16, 110, 150))], 4)
    # the surface seen from below: gentle ripple tones and a net of light (caustics), fading out above the route
    gyu = np.maximum(d[..., 1], 1e-3)
    ux, uz = d[..., 0] / gyu, d[..., 2] / gyu
    over_ = smooth(24, 44, elev)
    rip = post(fbm(np.stack([ux * 1.6, uz * 1.6, np.zeros_like(ux)], -1) + 5.0, lattice(151), 3), 3)
    col = col * (1 + (rip - 0.5) * 0.14 * over_)[..., None]
    f1, f2 = worley(ux * 5 + 0.4 * np.sin(uz * 4), uz * 5 + 0.4 * np.sin(ux * 4), 152)
    w = 0.07 * (1 + 0.5 * np.hypot(ux, uz))
    col = over(col, (150, 240, 240), (f2 - f1 < w * 2.4) * over_ * 0.35)
    col = over(col, (224, 255, 252), (f2 - f1 < w) * over_ * 0.85)
    # the pearl glow with its shafts of light fanning down (none toward the route)
    pearl = dirv(0, 40)
    a = ang(d, pearl)
    px, py, ok = plane_deg(d, pearl)
    for th_ in (200, 216, 232, 248, 292, 308, 324, 340):
        ux_, uy_ = math.cos(math.radians(th_)), math.sin(math.radians(th_))
        al_, pp = px * ux_ + py * uy_, np.abs(-px * uy_ + py * ux_)
        shaft = (al_ > 5) & (pp < 0.6 + al_ * 0.06) & ok
        col = over(col, (200, 255, 248), shaft * post(smooth(44, 8, al_), 3) * 0.16)
    for rr, al in ((16, 0.1), (11, 0.18), (7.5, 0.3), (5, 0.5)):
        col = over(col, (214, 255, 250), (a < rr) * al)
    body = (a < 3.0) & ok
    col = over(col, (236, 250, 246), body)
    col = over(col, (196, 232, 236), body & (px - py > 1.2))
    col = over(col, (255, 228, 240), body & (np.hypot(px + 0.9, py - 0.9) < 1.5))
    col = over(col, (255, 255, 255), (np.hypot(px + 1.0, py - 1.0) < 0.55) & ok)
    col = sparkles(col, d, [(0, 40, 6.0)], (236, 255, 252))
    # floating reefs far round the horizon, each pouring a waterfall up into the surface
    for k, (r_az, s, top) in enumerate(((-62, 3.4, 48), (-104, 4.0, 56), (-150, 3.2, 44), (58, 3.8, 52), (100, 3.0, 46),
                                        (144, 4.2, 58), (180, 3.4, 50))):
        dz = ((az - r_az + 180) % 360 - 180) * np.cos(np.radians(elev))
        wob = dz - 0.6 * np.sin(elev * 0.15 + k)
        fall = (np.abs(wob) < 0.55 + 0.004 * elev) & (elev > 4) & (elev < top)
        col = over(col, (176, 250, 246), fall * 0.75)
        col = over(col, (236, 255, 255), fall & (np.abs(wob) < 0.22) & ((elev * 0.35 + k * 0.3) % 1 < 0.4))
        col = over(col, (240, 255, 255), np.hypot(wob, (elev - top) * 1.3) < 1.5)
        gr = dirv(r_az, 3.5)
        m = d @ gr > math.cos(math.radians(s * 3))
        qx, qy, ok2 = plane_deg(d[m], gr)
        qx, qy = qx / s, qy / s
        sx, sy = np.floor(qx * 6) / 6, np.floor(qy * 6) / 6
        rock = (sy < 0.1) & (np.abs(sx) < 1.0 + np.minimum(sy, 0) * (0.85 + 0.15 * np.sin(sx * 11 + k))) & (sy > -1.2)
        c = col[m]
        sky = c.copy()
        c = over(c, (236, 222, 196), rock * ok2)
        c = over(c, (196, 182, 186), (rock & (sy < -0.5)) * ok2)
        for j, cc in enumerate(((255, 120, 110), (196, 150, 236), (255, 220, 100), (255, 140, 170), (190, 160, 240))):
            cx_ = -0.75 + j * 0.37
            c = over(c, cc, ((np.hypot(qx - cx_, qy - 0.22 - 0.08 * (j % 2)) < 0.2 + 0.05 * (j % 3)) | ((np.abs(qx - cx_) < 0.05) & (qy > 0.05) & (qy < 0.45 + 0.1 * (j % 2)))) * ok2)
        c = c + (sky - c) * 0.35
        col[m] = c
    # stars sinking like pearls (short trails above them) and bubbles rising, kept off the route
    for p_az, p_el, s in rand_pts(153, 30, el=(8, 78), r=(0.35, 0.6)):
        if calm(np.array(p_az), np.array(p_el)) or ang(dirv(p_az, p_el), pearl) < 9:
            continue
        gp = dirv(p_az, p_el)
        m = d @ gp > math.cos(math.radians(4))
        qx, qy, ok2 = plane_deg(d[m], gp)
        c = col[m]
        c = over(c, (236, 255, 250), ((np.abs(qx) < 0.12) & (qy > 0) & (qy < 2.8)) * ok2 * np.clip(0.6 - qy / 4.6, 0, 1))
        c = over(c, (255, 244, 248), (np.hypot(qx, qy) < s) & ok2)
        col[m] = c
    for b_az, b_el, s in rand_pts(154, 40, el=(5, 80), r=(0.25, 0.7)):
        if calm(np.array(b_az), np.array(b_el)):
            continue
        gb = dirv(b_az, b_el)
        m = d @ gb > math.cos(math.radians(2))
        qx, qy, ok2 = plane_deg(d[m], gb)
        q = np.hypot(qx, qy)
        c = col[m]
        c = over(c, (230, 255, 252), (np.abs(q - s) < 0.08) * ok2 * 0.6)
        c = over(c, (255, 255, 255), (np.hypot(qx + s * 0.4, qy - s * 0.4) < s * 0.22) * ok2)
        col[m] = c
    col = col + ((stars(d, 155, 0.004, 200) * 120) * smooth(-2, -14, elev))[..., None] * np.array([0.8, 1.0, 0.95])
    return col


def firstlight(d, elev, az):
    """section 16 First Light: a pearl-lavender dawn; the newborn sun up the flight path at 35 degrees inside one thin
    halo circle, sixteen thin spectrum rays (four RAINBOW lines each, long and short in turn) outside it, small pale
    stone islets circling the sun and a pearl cloud sea below. Inside the halo the sky is a deeper lavender (the darker
    inside of a real 22-degree halo): the route sees it, so pearl-white props, gold trims and white pickups still read
    (design risk 10)"""
    col = band_sky(elev, [(-90, (250, 224, 190)), (-30, (255, 246, 226)), (-4, (255, 244, 230)), (0, (255, 248, 225)),
                          (4, (255, 232, 222)), (9, (246, 216, 232)), (16, (228, 206, 244)), (26, (214, 198, 250)),
                          (45, (204, 192, 254)), (90, (200, 190, 255))], 4)
    sun = dirv(0, 35)
    a = ang(d, sun)
    px, py, ok = plane_deg(d, sun)
    # sixteen spectrum rays from just outside the halo, long and short in turn, none straight down at the route
    rainbow = ((255, 110, 200), (255, 215, 80), (110, 230, 160), (100, 190, 255))
    for k in range(16):
        th_ = math.radians(90 - 11.25 - 22.5 * k)
        ux_, uy_ = math.cos(th_), math.sin(th_)
        al_, pp = px * ux_ + py * uy_, -px * uy_ + py * ux_
        end = 24 + (34 if k % 2 == 0 else 20)
        fade = smooth(end, end - 10, al_) * smooth(23.4, 25.5, a) * ok
        for j, rc in enumerate(rainbow):
            col = over(col, rc, (np.abs(pp - (j - 1.5) * 0.3) < 0.12) * (al_ > 0) * fade * 0.9)
    # the halo: deeper lavender inside in flat rings, a red-gold inner edge, a white-gold line, a blue outer fringe
    inside = ramp(post(np.clip((a - 8) / 13, 0, 1), 4), [(0, (214, 196, 236)), (1 / 3, (190, 178, 242)),
                                                          (2 / 3, (176, 166, 242)), (1, (178, 168, 244))])
    col = over(col, inside, (a < 21.4) * 0.92)
    col = over(col, (255, 206, 170), (a >= 21.4) & (a < 22.0))
    col = over(col, (255, 248, 230), (a >= 22.0) & (a < 22.6))
    col = over(col, (200, 214, 255), (a >= 22.6) & (a < 23.2))
    # the newborn sun: stepped white-gold glow kept tight, a white-gold disc
    for rr, al in ((9.5, 0.3), (7, 0.5), (5, 0.75)):
        col = over(col, (255, 238, 200), (a < rr) * al)
    col = over(col, (255, 248, 226), a < 3.4)
    col = over(col, (255, 255, 252), a < 2.2)
    col = sparkles(col, d, [(0, 35, 6.5)], (255, 252, 240))
    # small pale stone islets circling the sun outside the halo (none below it), hazed into the dawn
    for n, (pa, pr, s, haze) in enumerate(((20, 31, 2.4, 0.3), (58, 34, 2.0, 0.38), (100, 30, 2.6, 0.3), (140, 33, 2.0, 0.4),
                                           (176, 30, 2.4, 0.32), (-158, 34, 1.8, 0.42), (-22, 33, 1.8, 0.42))):
        i_az, i_el = plane_azel(sun, pr * math.cos(math.radians(pa)), pr * math.sin(math.radians(pa)))
        gi = dirv(i_az, i_el)
        m = d @ gi > math.cos(math.radians(s * 3))
        qx, qy, ok2 = plane_deg(d[m], gi)
        qx, qy = qx / s, qy / s
        sx, sy = np.floor(qx * 6) / 6, np.floor(qy * 6) / 6
        rock = (sy < 0) & (np.abs(sx) < 1.0 + sy * (0.9 + 0.12 * np.sin(sx * 9 + n)))
        top = (sy >= 0) & (np.hypot(sx / 1.0, sy / 0.3) < 1)
        tree = np.hypot((qx + 0.35) / 0.3, (qy - 0.55) / 0.26) < 1
        c = col[m]
        sky = c.copy()
        c = over(c, (232, 222, 232), rock * ok2)
        c = over(c, (184, 168, 206), (rock & (sy < -0.45)) * ok2)
        c = over(c, (252, 248, 240), top * ok2)
        c = over(c, (255, 250, 226), (top & (np.hypot(qx - 0.3, (qy - 0.12) / 0.5) < 0.3)) * ok2)
        c = over(c, (150, 120, 90), ((np.abs(qx + 0.35) < 0.05) & (qy > 0.1) & (qy < 0.4)) * ok2)
        c = over(c, (255, 206, 90), tree * ok2)
        c = c + (sky - c) * haze
        col[m] = c
    # the pearl cloud sea below, shadows in lilac and peach
    col = gold_puffs(col, d, sea_puffs(161), [(222, 204, 224), (240, 224, 228), (252, 242, 236), (255, 252, 246)])
    pts = [p for p in rand_pts(162, 26, el=(8, 85), r=(0.4, 1.0))
           if not calm(np.array(p[0]), np.array(p[1])) and ang(dirv(p[0], p[1]), sun) > 24]
    col = sparkles(col, d, pts, (255, 236, 170))
    return col


PAINT = {"BreezeValley": breeze, "RainbowCloudlands": rainbow, "ThunderSpire": thunder, "StarlightOrbit": orbit,
         "LunarCrater": lunar, "ZodiacNebula": nebula, "MarsMagmaCore": mars, "SaturnianIceRings": saturn,
         "CyberMothership": cyber, "EventHorizon": horizon, "MountOlympus": olympus, "AstralPantheon": pantheon,
         "ChronoSanctum": chrono, "WorldTree": worldtree, "StarseaLagoon": lagoon, "FirstLight": firstlight}


def paint(sky, d):
    elev = np.degrees(np.arcsin(np.clip(d[..., 1], -1, 1)))
    az = np.degrees(np.arctan2(d[..., 0], -d[..., 2]))
    col = PAINT[sky](d, elev, az)
    # below -40 degrees: elevation only (Dn face orientation unmeasured); blend in from -30
    floor_c = ramp(elev, [(-90, FLOOR[sky][1]), (-30, FLOOR[sky][0])])
    w = smooth(-30, -40, elev)
    col = col + (floor_c - col) * w[..., None]
    return np.clip(col, 0, 255).astype(np.uint8)


FLOOR = {"BreezeValley": ((134, 230, 228), (96, 208, 222)), "RainbowCloudlands": ((237, 163, 190), (214, 140, 196)),
         "ThunderSpire": ((66, 82, 158), (36, 42, 98)), "StarlightOrbit": ((44, 110, 210), (28, 70, 160)),
         "LunarCrater": ((38, 40, 88), (20, 20, 52)), "ZodiacNebula": ((56, 18, 86), (30, 10, 56)),
         "MarsMagmaCore": ((62, 22, 30), (34, 12, 20)), "SaturnianIceRings": ((64, 118, 200), (28, 58, 138)),
         "CyberMothership": ((40, 16, 80), (16, 6, 38)), "EventHorizon": ((30, 14, 50), (8, 4, 16)),
         "MountOlympus": ((255, 232, 196), (240, 200, 150)), "AstralPantheon": ((14, 64, 84), (4, 24, 40)),
         "ChronoSanctum": ((226, 170, 110), (150, 96, 70)), "WorldTree": ((16, 70, 50), (4, 24, 18)),
         "StarseaLagoon": ((90, 220, 210), (30, 150, 170)), "FirstLight": ((255, 246, 226), (250, 224, 190))}


# ------------------------------------------------------------------------------------------------ cube sampling, checks

def face_vec(face, u, v):
    """event_sky.face_dirs' mapping for any (u, v) (unnormalised); checked against face_dirs in main()"""
    one = np.ones_like(u)
    return np.stack({"Ft": (u, -v, -one), "Bk": (-u, -v, one), "Rt": (-one, -v, -u), "Lf": (one, -v, u),
                     "Up": (-v, one, -u), "Dn": (u, -one, -v)}[face], -1)


def cube_lookup(d):
    """direction -> (face index, u, v) with the face_dirs conventions"""
    x, y, z = d[..., 0], d[..., 1], d[..., 2]
    ax, ay, az_ = np.abs(x), np.abs(y), np.abs(z)
    fi = np.zeros(x.shape, int)
    u = np.zeros(x.shape)
    v = np.zeros(x.shape)
    m = (az_ >= ax) & (az_ >= ay) & (z < 0)
    fi[m], u[m], v[m] = FACES.index("Ft"), x[m] / az_[m], -y[m] / az_[m]
    m2 = (az_ >= ax) & (az_ >= ay) & (z >= 0)
    fi[m2], u[m2], v[m2] = FACES.index("Bk"), -x[m2] / az_[m2], -y[m2] / az_[m2]
    m3 = (ax > az_) & (ax >= ay) & (x < 0)
    fi[m3], u[m3], v[m3] = FACES.index("Rt"), -z[m3] / ax[m3], -y[m3] / ax[m3]
    m4 = (ax > az_) & (ax >= ay) & (x >= 0)
    fi[m4], u[m4], v[m4] = FACES.index("Lf"), z[m4] / ax[m4], -y[m4] / ax[m4]
    m5 = (ay > az_) & (ay > ax) & (y >= 0)
    fi[m5], u[m5], v[m5] = FACES.index("Up"), -z[m5] / ay[m5], -x[m5] / ay[m5]
    m6 = (ay > az_) & (ay > ax) & (y < 0)
    fi[m6], u[m6], v[m6] = FACES.index("Dn"), x[m6] / ay[m6], -z[m6] / ay[m6]
    return fi, u, v


def sample(cube, d):
    """nearest-pixel cube lookup; cube = array (6, n, n, 3) in FACES order"""
    n = cube.shape[1]
    fi, u, v = cube_lookup(d)
    c = np.clip(((u + 1) / 2 * n).astype(int), 0, n - 1)
    r = np.clip(((v + 1) / 2 * n).astype(int), 0, n - 1)
    return cube[fi, r, c]


def preview(cube, w, h, vfov=70.0, pitch=20.0):
    f = dirv(0, pitch)
    right = np.array([1.0, 0, 0])
    up = np.cross(right, f)
    th = math.tan(math.radians(vfov / 2))
    xs = (np.arange(w) + 0.5) / w * 2 - 1
    ys = (np.arange(h) + 0.5) / h * 2 - 1
    X, Y = np.meshgrid(xs * th * w / h, -ys * th)
    d = f + X[..., None] * right + Y[..., None] * up
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    return sample(cube, d)


def seam_test(cube):
    """colour step across every face edge (edge pixel vs the pixel just over the edge on the neighbouring face) and
    the same one-pixel step inside the faces (border row vs the next row in); max and 99th percentile, 0..255"""
    n = cube.shape[1]
    c = (np.arange(n) + 0.5) / n * 2 - 1
    edge = 1 - 1 / n
    across, inside = [], []
    for fi, f in enumerate(FACES):
        for uu, vv, iu, iv, du, dv in ((c, -edge, c, -edge + 2 / n, 0, -1), (c, edge, c, edge - 2 / n, 0, 1),
                                       (-edge, c, -edge + 2 / n, c, -1, 0), (edge, c, edge - 2 / n, c, 1, 0)):
            u = np.broadcast_to(uu, (n,)).astype(float)
            v = np.broadcast_to(vv, (n,)).astype(float)
            here = sample(cube, face_vec(f, u, v) / np.linalg.norm(face_vec(f, u, v), axis=-1, keepdims=True))
            ov = face_vec(f, u + du * 2 / n, v + dv * 2 / n)
            there = sample(cube, ov / np.linalg.norm(ov, axis=-1, keepdims=True))
            iv_ = face_vec(f, np.broadcast_to(iu, (n,)).astype(float), np.broadcast_to(iv, (n,)).astype(float))
            nxt = sample(cube, iv_ / np.linalg.norm(iv_, axis=-1, keepdims=True))
            across.append(np.abs(here.astype(int) - there.astype(int)).max(-1))
            inside.append(np.abs(here.astype(int) - nxt.astype(int)).max(-1))
    a, i = np.concatenate(across), np.concatenate(inside)
    return dict(across_max=int(a.max()), across_p99=float(np.percentile(a, 99)), across_mean=round(float(a.mean()), 2),
                inside_max=int(i.max()), inside_p99=float(np.percentile(i, 99)), inside_mean=round(float(i.mean()), 2))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    size = 1024
    if "--size" in sys.argv:
        size = int(sys.argv[sys.argv.index("--size") + 1])
        args = [a for a in args if a != str(size)]
    out = ROOT / "assets" / "sky_sections"
    if args and args[0] not in SKIES:
        out = pathlib.Path(args.pop(0))
    out.mkdir(parents=True, exist_ok=True)
    qa = ROOT / "qa" / "day4_sky"
    qa.mkdir(parents=True, exist_ok=True)
    # self-check: face_vec reproduces event_sky.face_dirs and cube_lookup inverts it
    cc = (np.arange(8) + 0.5) / 8 * 2 - 1
    U, V = np.meshgrid(cc, cc)
    for f in FACES:
        fv = face_vec(f, U, V)
        assert np.allclose(fv / np.linalg.norm(fv, axis=-1, keepdims=True), face_dirs(f, 8)), f
        fi, u, v = cube_lookup(face_dirs(f, 8))
        assert (fi == FACES.index(f)).all() and np.allclose(u, U) and np.allclose(v, V), f
    for sky in (args or list(SKIES)):
        if sky not in SKIES:
            raise SystemExit("unknown sky %s; known %s" % (sky, SKIES))
        cube = np.stack([paint(sky, face_dirs(f, size)) for f in FACES])
        imgs = {f: Image.fromarray(cube[i]) for i, f in enumerate(FACES)}
        for f, im in imgs.items():
            im.save(out / f"{sky}_{f}.png", optimize=True)
        s = 256
        sheet = Image.new("RGB", (s * 4, s * 3), (0, 0, 0))
        for f, (x, y) in {"Up": (1, 0), "Rt": (0, 1), "Ft": (1, 1), "Lf": (2, 1), "Bk": (3, 1), "Dn": (1, 2)}.items():
            im = imgs[f].rotate(-90) if f == "Up" else imgs[f]
            sheet.paste(im.resize((s, s)), (x * s, y * s))
        sheet.save(out / f"{sky}_sheet.png")
        Image.fromarray(preview(cube, 1280, 720)).save(qa / f"{sky}_view_pc.png")
        Image.fromarray(preview(cube, 1400, 630)).save(qa / f"{sky}_view_phone.png")
        print(sky, "seams", seam_test(cube), flush=True)


if __name__ == "__main__":
    main()
