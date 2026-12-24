"""Paint the section skyboxes (Day 4, DAY4_ISSUES section 5; sections 7-9 added Day 16, 10-12 Day 17, 13-16 Day 18) as
seamless cube faces.

  python tools/section_sky.py [out_dir] [Sky ...] [--size 1024]

Skies: BreezeValley RainbowCloudlands ThunderSpire StarlightOrbit LunarCrater ZodiacNebula MarsMagmaCore
SaturnianIceRings CyberMothership EventHorizon MountOlympus AstralPantheon ChronoSanctum WorldTree StarseaLagoon
FirstLight, and for the films Morning (the Common reveal, the sets' day), Candy (the
gift, the sets' pastel sky), Solar (the fall's golden hour, the Solar event), Storm (the
villain's weather: the fall, the reveals, the Zeus Storm event), Eclipse (that event) and Frost (Boreas' visit) (default: all), out_dir default assets/sky_sections or its HOME. Every pixel is coloured from its 3D view direction (event_sky.face_dirs, the face
orientations measured in Studio), so the faces meet without seams. Flight direction: azimuth -Z, 20 degrees up; each
sky's hero sits up the flight path at about 35 degrees elevation. Style (2026-12-22, the owner: "Make sure that the artstyle for
everything is the same, The blocky cartoon one of the clouds looks pretty good for now"): clouds, islands, ground, planets, rocks
and ships are heaps of blocks photographed all round (tools/art/sky_clouds.py), laid over the light each sky always had: its glow, stars,
nebulae, rays, aurora, bolts and lines ("take nothing away", owner the same night). The skies in DEEP have such ground right down to the
player's feet; the others end in a floor of one colour more than 40 degrees below the horizon. Writes <Sky>_<Bk|Dn|Ft|Lf|Rt|Up>.png + <Sky>_sheet.png (cross layout) to out_dir, and to qa/day4_sky
<Sky>_view_pc.png (16:9) and <Sky>_view_phone.png (20:9): perspective views sampled from the written cube faces, looking
along the flight direction, vertical FOV 70. Prints a seam test per sky: for every face-edge pixel, the colour step to
the neighbouring face's pixel across the edge, against the same one-pixel step inside the faces."""
import sys, math, os, pathlib
import numpy as np
from PIL import Image

_HERE = pathlib.Path(__file__).resolve().parent
ROOT = pathlib.Path(os.environ.get("CONSTELLATION_ROOT") or
                    (_HERE.parent if _HERE.name == "tools" else "C:/Users/kgsat/Documents/Roblox/Games/Constellation"))
sys.path.insert(0, str(ROOT / "tools"))
from event_sky import FACES, HERO, black_sun, face_dirs, fbm, lattice, screen, smooth, tangent_shift  # noqa: E402

SKIES = ("BreezeValley", "RainbowCloudlands", "ThunderSpire", "StarlightOrbit", "LunarCrater", "ZodiacNebula",
         "MarsMagmaCore", "SaturnianIceRings", "CyberMothership", "EventHorizon", "MountOlympus", "AstralPantheon",
         "ChronoSanctum", "WorldTree", "StarseaLagoon", "FirstLight", "Morning", "Candy", "Solar", "Storm", "SolarEvent", "StormEvent", "Eclipse", "Frost")
HOME = {"Morning": "sky_reveal", "Candy": "sky_reveal", "Solar": "sky_events", "Storm": "sky_events", "SolarEvent": "sky_events", "StormEvent": "sky_events", "Eclipse": "sky_events", "Frost": "sky_events"}  # the folder in assets/; the others: sky_sections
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
    """0..1 into n tones, each flowing into the next over a third of its width"""
    t = np.clip(x, 0, 1) * n - 0.5
    k = np.floor(t)
    return np.clip((k + smooth(0.33, 0.67, t - k)) / (n - 1), 0, 1)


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
    """cloud field, plus the field a little higher up (for top light)"""
    t = lattice(seed)
    s = np.array(stretch, float)
    q = d
    f = fbm(q * s * scale + 7.0, t, 3)
    qu = tangent_shift(d, UP, 0.05)
    fu = fbm(qu * s * scale + 7.0, t, 3)
    return f, fu


def cloud_paint(col, f, fu, thr, tones, sky_mix=0.0, sky=None):
    """cumulus with a soft edge: f > thr is cloud; lit = how clear it is just above -> a colour between the tones (dark .. light)"""
    a = smooth(thr - 0.004, thr + 0.03, f)[..., None]
    lit = np.clip(0.5 + (f - fu) * 9.0 + (f - thr) * 2.0, 0, 1)
    n = len(tones) * 2 - 1
    tc = ramp(post(lit, n), [(i / (len(tones) - 1), t) for i, t in enumerate(tones)])
    if sky is not None and sky_mix:
        tc = tc + (sky - tc) * sky_mix
    return col + (tc - col) * a


# ------------------------------------------------------------------------------------------------ the skies

RAW = ROOT / "assets" / "sky_events" / "raw"


def breeze(d, elev, az):
    """the hub and section 1: a bright morning, the sun with its rays up the flight path; in blocks (sky_clouds.py) mountains of cloud, islands
    with waterfalls, a turquoise sea"""
    col = ramp(elev, [(-90, (120, 236, 240)), (0, (132, 248, 246)), (6, (44, 230, 248)), (18, (14, 196, 250)), (36, (18, 142, 238)), (60, (18, 104, 226)), (90, (20, 84, 204))])
    sun = dirv(0, 46)
    a = ang(d, sun)
    px, py, _ = local(d, sun)
    phi = np.arctan2(py, px)
    rays = (0.5 + 0.5 * np.cos(phi * 5 + 0.6)) ** 6 * np.exp(-a / 13) + 0.6 * (0.5 + 0.5 * np.cos(phi * 7 + 2.2)) ** 10 * np.exp(-a / 9)
    col = over(col, (255, 246, 220), 0.7 * np.exp(-(a / 17) ** 2) + 0.36 * np.exp(-(a / 34) ** 2))
    col = screen(col, (255, 226, 160), np.exp(-a / 5.0) * 0.6 + rays * smooth(48, 26, a))
    col = over(col, (255, 254, 244), smooth(4.6, 3.6, a))
    return photo(col, d, "Breeze", *WHOLE)


def rainbow(d, elev, az):
    """section 2: a blue sky over a rose horizon, a great rainbow up the flight path with a small one under it, two more behind; in blocks
    (sky_clouds.py) castles of cloud either side, rose streaks across the top, a pink sea"""
    col = ramp(elev, [(-90, (244, 170, 200)), (0, (255, 214, 158)), (8, (255, 180, 162)), (17, (252, 148, 176)), (28, (214, 150, 230)), (40, (136, 162, 244)), (54, (88, 150, 232)), (90, (56, 106, 206))])
    bands = ((255, 134, 158), (255, 186, 146), (255, 243, 164), (164, 250, 172), (136, 232, 255), (146, 156, 252), (234, 156, 255))
    for side in (0, 180):
        for up, out, wide, much, light in ((-2, 48, 10.4, 1.0, 0.6), (1, 18, 4, 0.66, 0.36)):       # its middle, radius and width in degrees
            a = ang(d, dirv(side, up))
            u = (out - a) / wide * 7
            col = over(col, (196, 232, 255) if wide > 5 else (255, 226, 226), light * smooth(0, 22 if wide > 5 else 12, elev) * (np.exp(-(np.maximum(-u, 0) / 3) ** 2) * (u < 3.5) + np.exp(-(np.maximum(u - 7, 0) / 3) ** 2) * (u >= 3.5)))
            for i, c in enumerate(bands):
                col = over(col, c, much * smooth(-0.07, 0.07, u - i) * smooth(1.07, 0.93, u - i) if i < 6 else much * smooth(-0.07, 0.07, u - i) * smooth(1.12, 0.9, u - i))
    for s_az, s_el, r in rand_pts(9, 60, el=(12, 82), r=(0.16, 0.42)):                                     # round stars, each with its own light
        a = ang(d, dirv(s_az, s_el))
        col = over(col, (255, 246, 255), smooth(r, r * 0.6, a) + 0.45 * np.exp(-(a / (2.6 * r)) ** 2))
    col = sparkles(col, d, rand_pts(7, 26, el=(24, 84), r=(0.5, 1.3)), (255, 246, 255))
    col = sparkles(col, d, rand_pts(8, 14, el=(24, 80), r=(0.4, 1.0)), (255, 200, 236))
    return photo(col, d, "Rainbow", *WHOLE)


def thunder(d, elev, az):
    """the storm's eye over thunderheads, bolts between them; in blocks (sky_clouds.py) the eye's three arms, the thunderheads and pillars of
    rock with a crystal on them far off"""
    col = ramp(elev, [(-10, (70, 88, 164)), (0, (92, 120, 196)), (10, (70, 98, 182)), (26, (46, 66, 150)), (50, (34, 42, 114)), (90, (30, 32, 88))])
    eye = dirv(0, 37)
    a = ang(d, eye)
    px, py, _ = local(d, eye)
    wob = fbm(d * 5 + 3, lattice(77), 4) - 0.5
    a2 = a + 5 * wob
    lum = (0.5 + 0.5 * np.sin(3 * (np.arctan2(py, px) + 0.5 * wob) + np.log(a2.clip(0) + 2.5) * 6.2)) * smooth(40, 8, a2)
    col = screen(col, (70, 190, 255), 0.5 * np.exp(-(a / 26) ** 2))
    arms = ramp(lum, [(0, (40, 56, 140)), (0.3, (52, 98, 190)), (0.6, (72, 176, 232)), (0.85, (150, 236, 255)), (1, (226, 254, 255))])
    col = over(col, arms, smooth(41, 25, a2) * smooth(0.02, 0.3, lum + 0.22 * smooth(30, 10, a2)))
    col = photo(col, d, "ThunderEye", *WHOLE)
    col = screen(col, (214, 252, 255), np.exp(-(a / 6.5) ** 2) + 0.35 * np.exp(-a / 11))
    for seed, b_az, b_el, ln, c in ((1, -27, 27, 20, (140, 240, 255)), (2, 29, 33, 24, (140, 240, 255)), (3, 92, 30, 20, (190, 170, 255)),
                                    (4, -88, 31, 22, (140, 240, 255)), (5, 170, 32, 22, (190, 170, 255))):
        g = dirv(b_az, b_el - ln / 2)
        segs = [((x, y + ln / 2), (x2, y2 + ln / 2)) for (x, y), (x2, y2) in bolt(seed, 0, 0, ln)]
        col = lines(col, d, g, segs, 0.22, (244, 254, 255), glow=1.1, glow_col=c)
    col = photo(col, d, "Thunder", *WHOLE)
    for g_az, g_el in ((36, 30.6), (103, 26.6), (-164, 28.6)):
        col = screen(col, (90, 230, 255), 0.7 * np.exp(-ang(d, dirv(g_az, g_el)) / 2.6))
    return col


def tones(x, n, soft=0.18):
    """0..1 in n tones with soft edges, like brush strokes"""
    t = np.clip(x, 0, 1) * n
    return np.clip((np.floor(t) + smooth(0.5 - soft, 0.5 + soft, t % 1)) / n, 0, 1)


def wash(d, seed, scale, warp=0.6, octaves=5):
    """a noise field pulled about by another one: smoke, dust, nebula"""
    t = lattice(seed)
    w = np.stack([fbm(d * scale * 0.7 + k * 11.3, t, 3) for k in range(3)], -1) - 0.5
    return fbm(d * scale + w * warp * 4 + 5.7, t, octaves)


def round_stars(d, seed, density, k=60, size=(0.05, 0.2)):
    """round soft stars, one at most in a cell of 1/k; density may be an array. -> brightness 0..1"""
    q = np.floor(d * k).astype(np.int64)
    h = (q[..., 0] * 73856093) ^ (q[..., 1] * 19349663) ^ (q[..., 2] * 83492791) ^ (seed * 7919)
    r = [(((h * m) & 0xFFFFFF) / float(0xFFFFFF)) for m in (1, 48271, 69621, 40692, 16807)]
    c = (q + 0.5 + 0.3 * (np.stack(r[1:4], -1) - 0.5)) / k
    ln = np.linalg.norm(c, axis=-1)
    near = np.linalg.norm(d - c / ln[..., None], axis=-1)
    rad = np.radians(size[0] + (size[1] - size[0]) * r[4] ** 4)
    return np.where((r[0] < density) & (np.abs(ln - 1) * k < 0.3), smooth(rad, rad * 0.25, near) * (0.45 + 0.55 * r[4]), 0.0)


def orbit(d, elev, az):
    """high above the Earth: its bright edge with polar lights on it, the river of stars; in blocks (sky_clouds.py) the world, a ringed giant and
    its moons, the bright heart of the river"""
    col = ramp(elev, [(-20, (26, 40, 120)), (4, (30, 40, 124)), (22, (18, 22, 84)), (55, (12, 12, 56)), (90, (8, 8, 40))])
    n = np.cross(dirv(-64, 2), dirv(34, 58))
    n /= np.linalg.norm(n)
    off = np.degrees(np.arcsin(np.clip(d @ n, -1, 1)))
    smoke = wash(d, 43, 2.6, 0.7)
    band = np.exp(-((off + 16 * (smoke - 0.5)) / 14) ** 2)
    dens = smooth(0.18, 1.0, band * (0.2 + 0.75 * smoke + 0.75 * wash(d, 45, 6.0, 0.8)))
    col = screen(col, ramp(dens, [(0, (0, 0, 0)), (0.2, (20, 22, 92)), (0.42, (46, 40, 146)), (0.62, (96, 62, 186)), (0.8, (172, 100, 204)), (0.92, (244, 156, 200)), (1, (255, 220, 200))]), 0.85)
    st = round_stars(d, 41, 0.3 + 0.65 * band) + round_stars(d, 42, 0.12 + 0.85 * band, 110, (0.03, 0.09))
    col = screen(col, (236, 242, 255), np.clip(st, 0, 1))
    sa = ang(d, dirv(-42, 24))
    col = screen(col, (150, 200, 255), 0.75 * np.exp(-sa / 9) + 0.3 * np.exp(-sa / 26))
    lim = ang(d, dirv(0, -76)) - 83.2                                                          # above the edge of the world, which sky_clouds.py tips 14 degrees
    day = 0.35 + 0.65 * np.exp(-(sa / 62) ** 2)
    curtain = az + 7 * np.sin(np.radians(az * 3.1)) + 9 * (wash(d, 47, 2.0, 0.3, 3) - 0.5)
    for lo, hi, top, c0, c1 in ((-128, -56, 11, (70, 255, 190), (90, 120, 255)), (38, 124, 14, (80, 255, 170), (190, 90, 255))):
        ray = fbm(np.stack([curtain * 0.55, np.full(elev.shape, lo * 1.0), lim * 0.03], -1), lattice(48), 3)
        up = np.clip(lim / (top * (0.45 + 0.9 * ray)), 0, 1)
        k = smooth(lo, lo + 22, az) * smooth(hi, hi - 22, az) * smooth(0, 0.8, lim) * (1 - up) ** 1.3 * (0.35 + 0.9 * smooth(0.35, 0.7, ray))
        col = screen(col, np.array(c0, float) + (np.array(c1, float) - c0) * up[..., None], np.clip(k, 0, 1) * 0.85)
    col = screen(col, (60, 150, 255), 0.85 * np.exp(-np.clip(lim, 0, 99) / 3.4) * day)
    col = screen(col, (226, 250, 255), np.exp(-(lim / 0.9) ** 2) * day)
    g = ang(d, dirv(12, 37)) / 10
    col = screen(col, (255, 176, 120), 0.3 * np.exp(-np.clip(g - 1, 0, 9) * 3.2))
    col = sparkles(col, d, rand_pts(48, 26, el=(8, 85), r=(0.4, 1.2)), (226, 240, 255))
    col = photo(col, d, "Orbit", *WHOLE)
    col = screen(col, (255, 255, 255), np.exp(-(sa / 1.5) ** 2) + 0.6 * np.exp(-sa / 2.4))
    return sparkles(col, d, [(-42, 24, 7.5)], (240, 250, 255))


def lunar(d, elev, az):
    """on the moon: stars and a river of blue light; in blocks (sky_clouds.py) the great pale sister moon ahead, the Earth on the right, craters and
    ring walls, the bright heart of the river"""
    col = ramp(elev, [(-10, (62, 76, 156)), (0, (72, 86, 170)), (12, (44, 50, 130)), (34, (24, 26, 92)), (62, (14, 14, 60)), (90, (10, 10, 44))])
    n = np.array((0.42, 0.74, 0.52)) / np.linalg.norm((0.42, 0.74, 0.52))
    off = np.degrees(np.arcsin(np.clip(d @ n, -1, 1)))
    smoke = wash(d, 53, 2.4, 0.8)
    band = np.exp(-((off + 18 * (smoke - 0.5)) / 17) ** 2)
    dens = smooth(0.25, 1.0, band * (0.3 + 1.2 * smoke))
    col = screen(col, ramp(dens, [(0, (0, 0, 0)), (0.3, (20, 40, 110)), (0.6, (46, 110, 176)), (0.85, (120, 190, 226)), (1, (210, 240, 250))]), 0.72)
    st = round_stars(d, 51, 0.28 + 0.5 * band) + round_stars(d, 52, 0.1 + 0.7 * band, 110, (0.03, 0.09))
    col = screen(col, (232, 240, 255), np.clip(st, 0, 1))
    col = sparkles(col, d, rand_pts(54, 26, el=(10, 85), r=(0.4, 1.2)), (214, 230, 255))
    col = screen(photo(col, d, "Lunar", *WHOLE), (110, 140, 226), 0.3 * np.exp(-((elev - 3) / 5.5) ** 2))                       # dust light before the ring walls
    for g_az, g_el, r, c, k in ((0, 36, 14.5, (140, 180, 255), 1), (74, 19, 9, (90, 190, 255), 1)):
        a = ang(d, dirv(g_az, g_el)) / r
        col = screen(col, c, k * smooth(0.97, 1.02, a) * (0.62 * np.exp(-np.clip(a - 1, 0, 9) * 2.6) + 0.25 * np.exp(-np.clip(a - 1, 0, 9) * 0.9)))
    return col


def nebula(d, elev, az):
    """a nebula with a newborn star, figures of stars around it; in blocks (sky_clouds.py) the star's great pair of wings, the nebula's bright knots, a
    low canyon of rose cloud"""
    col = ramp(elev, [(-20, (90, 30, 140)), (0, (120, 40, 156)), (12, (84, 28, 136)), (25, (56, 16, 108)), (60, (28, 8, 72)), (90, (20, 6, 54))])
    core = dirv(0, 35)
    a = ang(d, core)
    dens = smooth(0.36, 0.78, wash(d, 61, 2.3, 0.9) + 0.1 * np.exp(-a / 40))
    col = screen(col, ramp(dens, [(0, (0, 0, 0)), (0.3, (52, 20, 120)), (0.6, (120, 36, 160)), (0.85, (206, 70, 170)), (1, (255, 150, 190))]), 0.62)
    col = screen(col, (30, 120, 190), 0.4 * smooth(0.52, 0.74, wash(d + 3, 63, 1.7, 0.8)))
    st = round_stars(d, 68, 0.3 + 0.45 * dens) + round_stars(d, 69, 0.15 + 0.6 * dens, 110, (0.03, 0.09))
    col = screen(col, (255, 240, 246), np.clip(st, 0, 1))
    col = screen(col, (255, 120, 190), 0.5 * np.exp(-(a / 24) ** 2))
    px, py, _ = local(d, core)
    th = np.arctan2(py, px)
    rays = (0.5 + 0.5 * np.cos(th * 9 + 0.7)) ** 8 * np.exp(-a / 11) + 0.7 * (0.5 + 0.5 * np.cos(th * 14 + 2)) ** 12 * np.exp(-a / 7)
    col = sparkles(col, d, rand_pts(71, 24, el=(6, 80), r=(0.4, 1.2)), (255, 236, 250))
    col = photo(col, d, "Zodiac", *WHOLE)
    # the newborn star
    col = screen(col, (255, 220, 170), np.clip(0.95 * np.exp(-(a / 7.5) ** 2) + 0.4 * np.exp(-a / 10) + 0.5 * rays, 0, 1))
    col = sparkles(screen(col, (255, 255, 250), np.exp(-(a / 2.6) ** 2)), d, [(0, 35, 10.0)], (255, 252, 236))
    # figures of stars
    figs = (((-78, 34), [(-5, 6), (-4, 0), (0, -3), (5, -2), (6, 4), (0, 6)]), ((78, 30), [(-6, -4), (-2, 0), (-4, 5), (2, 6), (5, 1), (8, -2)]),
            ((150, 40), [(-6, 0), (-2, 4), (3, 3), (6, -2), (1, -5)]), ((-140, 46), [(-5, -3), (-1, 3), (4, 5), (7, 0), (3, -4), (-1, -6)]),
            ((0, 78), [(-7, 0), (-3, 3), (2, 2), (6, -1)]), ((112, 58), [(-6, 4), (-2, 6), (3, 5), (6, 1), (4, -4), (-1, -5)]))
    for (f_az, f_el), pts in figs:
        g = dirv(f_az, f_el)
        pts = [(x * 1.8, y * 1.8) for x, y in pts]
        col = lines(col, d, g, list(zip(pts, pts[1:])), 0.2, (255, 226, 160), glow=0.7, glow_col=(150, 110, 90))
        e1 = np.cross(g, UP) / np.linalg.norm(np.cross(g, UP))
        e2 = np.cross(e1, g)
        nodes = []
        for x, y in pts:
            v = g + math.tan(math.radians(x)) * e1 + math.tan(math.radians(y)) * e2
            v /= np.linalg.norm(v)
            nodes.append((math.degrees(math.atan2(v[0], -v[2])), math.degrees(math.asin(v[1])), 1.6))
        col = sparkles(col, d, nodes, (255, 240, 200))
    return col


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


def stardust(col, d, elev, seed, scale, tints, amount):
    """glowing dust in three tints, dark to light, above the horizon: no sky is an empty gradient"""
    t = smooth(0.36, 0.8, wash(d, seed, scale, 0.85))
    return screen(col, ramp(t, [(0, (0, 0, 0)), (0.35, tints[0]), (0.7, tints[1]), (1, tints[2])]), amount * smooth(-2, 6, elev))


def arc_pts(r0, a0, span, h, n=14):
    """loop polyline in a hero's plane (degrees): leaves the limb (radius r0) at angle a0 - span/2, rises h, lands"""
    out = []
    for i in range(n + 1):
        t = i / n
        a = math.radians(a0 + (t - 0.5) * span)
        r = r0 + h * math.sin(math.pi * t)
        out.append((r * math.cos(a), r * math.sin(a)))
    return out


def mars(d, elev, az):
    """a red evening, the sun up the flight path throwing a flare, embers and dust in the air; in blocks (sky_clouds.py) a ring of volcanoes round
    a plain of slabs over lava, burning rocks adrift"""
    col = ramp(elev, [(-10, (255, 176, 96)), (0, (255, 176, 96)), (5, (250, 132, 66)), (14, (214, 78, 52)), (30, (160, 42, 44)), (55, (108, 24, 38)), (90, (66, 14, 34))])
    col = stardust(col, d, elev, 78, 2.0, ((70, 10, 24), (170, 52, 34), (255, 170, 90)), 0.55)
    sun = dirv(0, 36)
    a = ang(d, sun)
    px, py, ok = local(d, sun)
    phi = np.arctan2(py, px)
    for r, al in ((32, 0.12), (21, 0.22), (14, 0.36), (9.5, 0.55)):
        col = over(col, (255, 170, 84), smooth(r * 1.25, r * 0.45, a) * al)
    col = over(col, (255, 214, 130), smooth(0.2, 1.0, np.cos(phi * 11)) * (a > 6) * smooth(30, 8, a) * 0.36)
    emb = stars(d, 72, 0.007) * smooth(60, 5, elev)
    col = np.maximum(col, emb[..., None] * np.array([255.0, 196, 96]))
    col = photo(sparkles(col, d, rand_pts(73, 24, el=(10, 75), r=(0.4, 1.0)), (255, 220, 150)), d, "Mars", *WHOLE)
    Rs = 6.5
    flare = [(Rs * math.cos(math.radians(70)), Rs * math.sin(math.radians(70)))]
    for i in range(1, 15):  # one long flare tongue curling out to the upper right
        t = i / 14
        a_, r_ = math.radians(70 - 95 * t), Rs + 17 * t
        flare.append((r_ * math.cos(a_), r_ * math.sin(a_) + 3 * math.sin(math.pi * t)))
    for pl, w, thin in [(arc_pts(Rs, 118, 74, 4.6), 0.8, 0), (arc_pts(Rs, -28, 40, 2.2), 0.8, 0), (flare, 1.3, 0.9)]:
        segs = list(zip(pl, pl[1:]))
        col = lines(col, d, sun, segs, 0, (255, 150, 50), glow=1.1, glow_col=(255, 120, 40))
        for part, c in ((1, (255, 150, 50)), (0.4, (255, 236, 150))):
            for i, seg in enumerate(segs):  # the tongue thins out to its tip
                col = lines(col, d, sun, [seg], w * part * (1 - thin * i / len(segs)), c)
    for r, c in ((1, (255, 214, 120)), (0.72, (255, 240, 190)), (0.42, (255, 252, 236))):
        col = over(col, c, smooth(Rs * r + 0.12, Rs * r - 0.12, a))
    col = over(col, (240, 112, 58), 0.5 * smooth(-14, -1, elev) * smooth(1.5, 0, elev))
    return screen(col, (255, 130, 60), 0.34 * np.exp(-((elev - 1) / 4.5) ** 2))                                                  # the heat over the lava


def saturn(d, elev, az):
    """a clear polar night, dust and stars; in blocks (sky_clouds.py) an ice giant in its rings ahead, its moons, comets, crystals, a road of ice over
    the sky, a plain of broken ice"""
    col = ramp(elev, [(-10, (156, 222, 250)), (0, (156, 222, 250)), (5, (84, 160, 226)), (15, (38, 88, 176)), (35, (18, 42, 118)), (90, (6, 14, 54))])
    col = stardust(col, d, elev, 84, 1.9, ((12, 36, 110), (50, 130, 206), (170, 230, 250)), 0.6)
    st = round_stars(d, 81, 0.3) + round_stars(d, 82, 0.3, 110, (0.03, 0.09))
    col = screen(col, (232, 244, 255), np.clip(st, 0, 1) * (0.3 + 0.7 * smooth(0, 10, elev)))
    col = np.minimum(col + (stars(d, 81, 0.010) * 225 + stars(d, 82, 0.003, 160) * 200)[..., None], 255)
    n = np.array([0.1, math.cos(math.radians(58)), math.sin(math.radians(58))])
    off = np.degrees(np.arcsin(np.clip(d @ (n / np.linalg.norm(n)), -1, 1)))
    dust = smooth(0.4, 0.7, fbm(d * 5 + 4.0, lattice(83), 3))
    col = over(col, (150, 220, 250), smooth(5, 0, np.abs(off)) * (0.4 + 0.6 * dust) * 0.5 * smooth(-2, 6, elev))
    col = sparkles(col, d, rand_pts(86, 30, el=(5, 85), r=(0.4, 1.1)), (210, 240, 255))
    a = ang(d, dirv(4, 35)) / 11.5
    col = screen(col, (110, 200, 255), 0.6 * np.exp(-np.clip(a - 1, 0, 9) * 2.2))
    for c_az, c_el, L, ta in ((-34, 30, 14, 200), (38, 22, 11, -20), (-88, 44, 12, 210), (100, 30, 16, 190), (150, 48, 10, -30), (-140, 24, 13, 200), (18, 62, 9, 230)):   # the comets' light
        gc = dirv(c_az, c_el)
        m = d @ gc > math.cos(math.radians(L * 1.4))
        qx, qy, _ = local(d[m], gc)
        qx, qy = np.degrees(qx), np.degrees(qy)
        t, side = qx * math.cos(math.radians(ta)) + qy * math.sin(math.radians(ta)), -qx * math.sin(math.radians(ta)) + qy * math.cos(math.radians(ta))
        col[m] = screen(col[m], (140, 220, 255), 0.75 * np.exp(-(side / (0.5 + 1.3 * np.clip(1 - t / L, 0, 1))) ** 2) * smooth(L, 0, t) * smooth(-1.5, 0, t) + 0.8 * np.exp(-np.hypot(qx, qy) / 1.4))
    return photo(col, d, "Saturn", *WHOLE)


def cyber(d, elev, az):
    """a violet night, its dust and its bright horizon, green beams; in blocks (sky_clouds.py) the mothership ahead, small ones, rings of light, a floor
    of slabs with lines of light between them"""
    col = ramp(elev, [(-10, (214, 120, 246)), (0, (214, 120, 246)), (4, (136, 60, 206)), (14, (86, 34, 158)), (35, (48, 18, 102)), (90, (14, 5, 40))])
    col = stardust(col, d, elev, 94, 2.0, ((60, 14, 120), (160, 46, 190), (110, 210, 220)), 0.55)
    st = round_stars(d, 91, 0.3) + round_stars(d, 92, 0.3, 110, (0.03, 0.09))
    col = screen(col, (226, 236, 255), np.clip(st, 0, 1) * (0.25 + 0.75 * smooth(0, 8, elev)))
    col = np.minimum(col + stars(d, 91, 0.009)[..., None] * 225, 255)
    col = np.maximum(col, (stars(d, 92, 0.003, 160) * smooth(0, 4, elev))[..., None] * np.array([120.0, 255, 180]))
    col = sparkles(col, d, rand_pts(94, 26, el=(8, 85), r=(0.4, 1.1)), (220, 210, 255))
    g = ang(d * (1, 2.2, 1) / np.linalg.norm(d * (1, 2.2, 1), axis=-1, keepdims=True), dirv(0, 53))
    col = screen(col, (160, 90, 255), 0.4 * np.exp(-(g / 22) ** 2))
    for u_az, u_el, s in ((-48, 40, 2.6), (44, 28, 2.3), (-92, 16, 2.4), (86, 46, 2.1), (136, 16, 2.8), (-136, 42, 2.3), (180, 26, 2)):      # the small ships' beams
        gu = dirv(u_az, u_el)
        m = d @ gu > math.cos(math.radians(s * 4))
        qx, qy, ok = local(d[m], gu)
        qx, qy = np.degrees(qx) / s, -0.1 - np.degrees(qy) / s
        col[m] = over(col[m], (110, 255, 160), smooth(0.06, -0.06, np.abs(qx) - 0.42 - 0.3 * qy) * (qy > 0) * ok * (0.1 + 0.7 * smooth(2.6, 0, qy)) * (qy < 2.6))
    col = photo(col, d, "Cyber", *WHOLE)
    col = over(col, (168, 78, 226), 0.85 * smooth(-9, -1, elev) * smooth(0.4, 0, elev))
    col = screen(col, (190, 110, 255), 0.55 * np.exp(-np.abs(elev) / 3.2))
    col = screen(col, (130, 255, 190), np.exp(-(elev / 0.3) ** 2) + 0.5 * np.exp(-np.abs(elev) / 1.1))                          # the bright line of the horizon
    # the mothership's beam, down on to the floor
    px, py, ok = local(d, dirv(0, 31))
    px, py = np.degrees(px), np.degrees(py)
    top = 4.6
    wide = 5.5 + (-top - py) * 0.5
    beam = (py < -top) & ok * (elev > -9)
    edge = smooth(0.15, -0.15, np.abs(px) - wide)
    fade = smooth(-9, -5, elev)
    col = over(col, (100, 255, 160), beam * edge * fade * (0.14 + 0.62 * smooth(-32, -top, py)) * (0.85 + 0.15 * np.cos((py + top) * 1.4)))
    hoop = np.abs(np.hypot(px / wide, ((py + top) % 4.5 - 2.25) / 0.5) - 1) < 0.12
    col = screen(col, (210, 255, 225), beam * edge * fade * hoop * smooth(-34, -6, py) * 0.8)
    return screen(col, (170, 255, 210), beam * fade * np.exp(-(np.abs(np.abs(px) - wide) / 0.28) ** 2) * 0.8)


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


def horizon(d, elev, az):
    """the darkest sky, its dust of violet and amber, stars bent into arcs round the black hole; in blocks (sky_clouds.py) the hole in its burning wheel
    ahead, rocks drawn out towards it, a dark plain with light in its cracks"""
    col = ramp(elev, [(-10, (92, 38, 132)), (0, (92, 38, 132)), (4, (58, 26, 100)), (12, (32, 16, 66)), (28, (17, 10, 42)), (52, (10, 6, 26)), (90, (6, 4, 16))])
    col = stardust(col, d, elev, 104, 2.2, ((34, 14, 84), (120, 44, 130), (255, 160, 100)), 0.55)
    g = dirv(15, 35)
    a = ang(d, g)
    px, py, ok = plane_deg(d, g)
    r, phi = np.hypot(px, py), np.arctan2(py, px)
    far = smooth(15, 30, a)
    st = round_stars(d, 101, 0.3) + round_stars(d, 102, 0.3, 110, (0.03, 0.09))
    col = np.minimum(screen(col, (236, 226, 255), np.clip(st, 0, 1) * far) + (stars(d, 101, 0.008) * 215 * far)[..., None], 255)
    col = np.maximum(col, (stars(d, 102, 0.003, 160) * far)[..., None] * np.array([190.0, 140, 255]))
    arms = smooth(0.5, 1.0, np.sin(2 * phi + 4.2 * np.log(np.maximum(r, 0.5)) - 1.0)) * smooth(62, 18, a) * smooth(7, 13, a) * ok     # the light winding in
    col = over(col, (96, 52, 190), arms * 0.34)
    for rr, al in ((40, 0.08), (28, 0.12), (19, 0.16)):
        col = over(col, (150, 90, 255), smooth(rr * 1.25, rr * 0.45, a) * al)
    # stars near the hole drawn as short arcs round it (lensing); longer the closer they sit
    rng = np.random.default_rng(104)
    near = (a < 34) & ok
    rn, pn, cn = r[near], phi[near], col[near]
    for _ in range(90):
        r0 = 17 + 15 * rng.uniform() ** 0.8
        p0 = rng.uniform(-math.pi, math.pi)
        span = (2.0 + 70 / r0) / r0
        dp = np.abs((pn - p0 + math.pi) % math.tau - math.pi)
        cn = over(cn, (255, 246, 255) if rng.uniform() < 0.6 else (200, 170, 255), smooth(0.24, 0.1, np.abs(rn - r0)) * (dp < span / 2) * (1 - 0.6 * dp / span))
    col[near] = cn
    col = sparkles(col, d, [p for p in rand_pts(105, 26, el=(8, 85), r=(0.4, 1.1)) if ang(dirv(p[0], p[1]), g) > 30], (196, 160, 255))
    col = photo(screen(col, (190, 80, 150), 0.5 * np.exp(-a / 13)), d, "Horizon", *WHOLE)
    col = screen(col, (255, 150, 60), 0.4 * np.exp(-np.abs(elev) / 2.4))
    return screen(col, (255, 190, 100), np.exp(-(elev / 0.32) ** 2))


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


def photo(col, d, name, el0=-62, el1=48, tone=None):
    """the block clouds of tools/art/sky_clouds.py (assets/sky_events/raw/Clouds<name>.webp, all round, elevation el1 to el0) over col;
    tone: ramp stops by the photograph's green that repaint it"""
    im = np.asarray(Image.open(RAW / f"Clouds{name}.webp").convert("RGBA"), np.float32)
    if tone:
        im = np.concatenate([ramp(im[..., 1], tone), im[..., 3:]], -1).astype(np.float32)
    im = np.concatenate([im[..., :3] * im[..., 3:] / 255, im[..., 3:] / 255], -1)
    h, w = im.shape[:2]
    d = d / np.linalg.norm(d, axis=-1, keepdims=True)
    x = (np.degrees(np.arctan2(d[..., 0], -d[..., 2])) + 180) / 360 * w - .5
    y = (el1 - np.degrees(np.arcsin(np.clip(d[..., 1], -1, 1)))) / (el1 - el0) * h - .5
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = (x - x0)[..., None], (y - y0)[..., None]
    pick = lambda j, i: im[np.clip(j, 0, h - 1), i % w]  # noqa: E731
    q = (pick(y0, x0) * (1 - fx) + pick(y0, x0 + 1) * fx) * (1 - fy) + (pick(y0 + 1, x0) * (1 - fx) + pick(y0 + 1, x0 + 1) * fx) * fy
    return col * (1 - q[..., 3:]) + q[..., :3]


def gold_puffs(col, d, puffs, tones):
    """paint puffs [(az, el, radius, lit side, squash)] high ones first, low ones in front; each an ellipse shaded as
    a sphere lit from above and its lit side in four flat tones; the union outline is stepped on the quantised grid"""
    puffs = sorted(puffs, key=lambda t: -t[1])
    q = d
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


def morning(d, elev, az):
    """a blue day over the clouds, the sun high up the flight path"""
    col = ramp(elev, [(-90, (170, 214, 246)), (0, (178, 232, 255)), (6, (132, 214, 255)), (20, (74, 178, 252)), (45, (38, 136, 240)), (90, (22, 104, 220))])
    a = ang(d, dirv(0, 42))
    for rr, al in ((44, 0.16), (28, 0.24), (16, 0.4), (8, 0.7)):
        col = over(col, (255, 250, 226), smooth(rr, rr * 0.35, a) * al)
    col = over(col, (255, 254, 244), smooth(5.4, 4.2, a))
    return photo(col, d, "Morning")


def candy(d, elev, az):
    """pastel dusk with a rainbow ahead and one behind, over heaps of pink cloud"""
    col = ramp(elev, [(-90, (240, 170, 200)), (0, (255, 214, 176)), (7, (255, 184, 180)), (18, (248, 146, 196)), (36, (190, 134, 228)), (60, (116, 132, 236)), (90, (76, 110, 218))])
    for side in (0, 180):
        a = ang(d, dirv(side, -9))
        bow = ramp(a, [(33, (232, 150, 255)), (35, (150, 150, 252)), (37, (128, 210, 255)), (39, (160, 244, 176)), (41, (255, 242, 158)), (43, (255, 188, 130)), (45, (255, 128, 150))])
        col = over(col, (255, 240, 250), smooth(33, 27, a) * smooth(0, 14, elev) * 0.16)
        col = over(col, (255, 236, 250), smooth(29, 34, a) * smooth(51, 45, a) * 0.3)
        col = col + (bow - col) * (smooth(32.4, 33, a) * smooth(45.8, 45.2, a) * 0.8)[..., None]
    col = sparkles(col, d, rand_pts(7, 26, el=(24, 84), r=(0.5, 1.3)), (255, 246, 255))
    return photo(col, d, "Candy")


def golden(d, elev, az):
    """the golden hour: the sun of event_sky.HERO (25 degrees up; Flight/EventArrival has it there), rays, clouds lit from behind"""
    col = ramp(elev, [(-90, (214, 130, 76)), (0, (255, 222, 138)), (8, (255, 192, 98)), (20, (246, 148, 74)), (38, (204, 96, 70)), (62, (134, 58, 70)), (90, (92, 42, 66))])
    sun = dirv(0, 25)
    a = ang(d, sun)
    px, py, ok = plane_deg(d, sun)
    phi = np.arctan2(py, px)
    col = over(col, (255, 214, 120), (np.cos(phi * 12 + 0.4) > 0.55) * smooth(64, 10, a) * (a > 5) * 0.24 * ok)
    for rr, al in ((50, 0.2), (32, 0.3), (18, 0.5), (10, 0.7)):
        col = over(col, (255, 226, 146), smooth(rr, rr * 0.35, a) * al)
    col = over(col, (255, 252, 236), smooth(5.4, 4.2, a))
    return photo(col, d, "Gold", tone=[(50, (168, 84, 124)), (100, (222, 124, 122)), (145, (250, 172, 124)), (190, (255, 216, 158)), (232, (255, 246, 214))])


def solar_event(d, elev, az):
    """the Solar event: a burning golden hour, broad beams and thin ones round the sun of event_sky.HERO, in blocks (sky_clouds.py) heaps with gold edges"""
    col = ramp(elev, [(-90, (214, 146, 70)), (0, (255, 220, 118)), (7, (254, 190, 84)), (18, (234, 126, 54)), (34, (172, 72, 52)), (56, (104, 50, 64)), (90, (66, 42, 72))])
    a = ang(d, HERO)
    px, py, ok = plane_deg(d, HERO)
    phi = np.arctan2(py, px)
    fan = fbm(np.stack([np.cos(phi), np.sin(phi), 0 * phi], -1) * 3.1 + 5, lattice(171), 3)
    col = screen(col, (255, 170, 70), smooth(0.44, 0.7, fan) * smooth(66, 8, a) * 0.55 * ok)
    col = screen(col, (255, 226, 150), (0.5 + 0.5 * np.cos(phi * 14 + 6 * fan)) ** 24 * np.exp(-a / 20) * 0.9 * ok)
    for rr, al in ((50, 0.2), (32, 0.3), (18, 0.5), (10, 0.7)):
        col = over(col, (255, 222, 130), smooth(rr, rr * 0.35, a) * al)
    col = over(col, (255, 252, 236), smooth(5.4, 4.2, a))
    return photo(col, d, "SolarSky", *WHOLE)


def storm_event(d, elev, az):
    """Zeus Storm: cold light behind the thunderheads, the night in the ring overhead; the heads, the ring and the sea in blocks (sky_clouds.py)"""
    col = ramp(elev, [(-90, (30, 26, 92)), (-2, (60, 150, 222)), (8, (50, 116, 204)), (22, (40, 66, 160)), (40, (28, 34, 112)), (62, (12, 18, 66)), (90, (10, 12, 52))])
    for g, h, k in ((0, 14, 1.0), (50, 15, 0.8), (-50, 15, 0.8), (109, 14, 0.75), (-109, 14, 0.75), (180, 12, 0.75)):
        x = (az - g + 180) % 360 - 180
        a = np.hypot(x * np.cos(np.radians(elev)) / 1.5, elev - h) * (0.8 + 0.4 * fbm(d * 3 + g, lattice(174), 3))      # wide and uneven, as light behind cloud is
        col = over(col, (84, 226, 250), smooth(26, 4, a) * 0.75 * k)
        col = over(col, (206, 254, 255), smooth(12, 1, a) * 0.8 * k)
    s = round_stars(d, 172, 0.3, 60, (0.05, 0.16)) * smooth(30, 18, ang(d, dirv(0, 62)))
    return photo(over(col, (196, 226, 255), s), d, "StormSky", *WHOLE)


def eclipse(d, elev, az):
    """dusk gone violet and pink round the black sun, stars and two veils of light; the clouds and the sea in blocks (sky_clouds.py)"""
    col = ramp(elev, [(-90, (74, 44, 128)), (0, (255, 128, 186)), (5, (238, 84, 184)), (14, (156, 52, 196)), (30, (84, 36, 168)), (55, (40, 24, 116)), (90, (18, 12, 70))])
    col = over(col, (255, 176, 214), np.exp(-(elev / 2.2) ** 2) * 0.6)
    s = round_stars(d, 173, 0.16, 60, (0.05, 0.2)) * smooth(16, 40, elev)
    col = over(col, (255, 236, 255), s)
    for g, way in (((-22, 47), 0.5), ((23, 49), 2.3)):                                                      # two veils, bent like a comet's tail
        qx, qy, ok = plane_deg(d, dirv(*g))
        u, v = qx * math.cos(way) + qy * math.sin(way), qy * math.cos(way) - qx * math.sin(way)
        col = screen(col, (190, 150, 255), np.exp(-((v - 0.03 * u * u) / (0.5 + 0.12 * np.abs(u - 8))) ** 2) * smooth(-13, 6, u) * smooth(12, 8, u) * 0.5 * ok)
    col = black_sun(col, d, elev, ang(d, HERO))
    return photo(col, d, "EclipseSky", *WHOLE)


def frost(d, elev, az):
    """Boreas' visit: a bright icy day, deep blue behind his white head (azimuth 0, 21 up), and over all of it the northern lights by day, wide green
    curtains with violet heads; the clouds and the white sea in blocks (tools/art/boreas.py -- sky)"""
    col = ramp(elev, [(-90, (150, 192, 240)), (-2, (222, 242, 255)), (3, (190, 228, 255)), (10, (128, 194, 252)), (24, (70, 146, 242)), (44, (46, 108, 226)), (66, (36, 82, 204)), (90, (32, 72, 188))])
    a, r = np.radians(az), 3.4
    for seed, low, tall, sway, k, c0, c1 in ((211, 52, 30, (5, 3, 1.9, 4), 0.8, (90, 255, 206), (188, 110, 255)), (212, 21, 32, (3, 2, 0.4, 3), 1.0, (96, 255, 170), (180, 96, 255))):
        lim = elev - low - 15 * np.exp(-(az / 21) ** 2) - sway[0] * np.sin(sway[1] * a + sway[2]) - 2.2 * np.sin(sway[3] * 2 * a + seed)      # above the curtain's hem, which parts over his head
        fold = 0.5 * np.sin(3 * a + seed) + 0.25 * np.sin(8 * a + 1)
        ray = fbm(np.stack([np.cos(a) * r * 6 + fold, np.sin(a) * r * 6 + fold, lim * 0.02 + seed], -1), lattice(seed), 3)
        slow = fbm(np.stack([np.cos(a) * r, np.sin(a) * r, np.full(elev.shape, seed * 1.0)], -1), lattice(seed + 9), 2)
        up = np.clip(lim / (tall * (0.5 + 0.8 * ray)), 0, 1)
        glow = smooth(-1.5, 3, lim) * (1 - up) ** 1.15 * (0.3 + 0.9 * smooth(0.3, 0.68, ray)) * (0.35 + 0.85 * smooth(0.34, 0.6, slow)) * smooth(88, 70, elev)
        tone = np.array(c0, float) + (np.array(c1, float) - c0) * smooth(0.08, 0.6, up)[..., None]
        col = over(screen(col, tone, np.clip(glow, 0, 1) * 0.5 * k), tone, np.clip(glow, 0, 1) * 0.6 * k)       # half light, half paint: light alone would drown in a day sky
    return photo(col, d, "FrostSky", *WHOLE)


def storm(d, elev, az):
    """the villain's weather (owner, 2026-12-22: "too round and not blocky"): his own blocks for a roof, towers and a floor, and cold
    light in the three gaps between them, the widest up the flight path"""
    col = ramp(elev, [(-90, (26, 22, 84)), (-2, (58, 126, 206)), (6, (62, 140, 216)), (20, (46, 92, 184)), (38, (32, 50, 142)), (60, (20, 24, 92)), (90, (14, 14, 66))])
    for g, k in ((0, 1.0), (128, 0.8), (-118, 0.75)):
        a = ang(d, dirv(g, 9))
        for rr, al in ((46, 0.2), (32, 0.3), (21, 0.45), (12, 0.6)):
            col = over(col, (150, 232, 255), smooth(rr, rr * 0.35, a) * al * k)
    return photo(col, d, "Storm", el1=90)


def olympus(d, elev, az):
    """section 11 Mount Olympus: the brightest sky; a low gold sun with its rays, and before it in blocks (sky_clouds.py) a terraced marble mountain
    with a round temple on its top, towers of cream cumulus, small isles with shrines, a golden cloud sea"""
    col = ramp(elev, [(-90, (240, 200, 150)), (-4, (255, 226, 186)), (0, (255, 238, 204)), (3, (255, 222, 156)),
                          (12, (255, 208, 146)), (24, (252, 204, 158)), (38, (236, 200, 182)), (55, (190, 190, 222)),
                          (72, (144, 168, 232)), (90, (110, 150, 235))])
    sun = dirv(0, 31)
    a = ang(d, sun)
    px, py, ok = plane_deg(d, sun)
    phi = np.arctan2(py, px)
    for rr, al in ((40, 0.12), (27, 0.2), (18, 0.3), (12, 0.45), (8.5, 0.6)):
        col = over(col, (255, 238, 180), smooth(rr * 1.25, rr * 0.45, a) * al)
    col = over(col, (255, 246, 214), (np.cos(phi * 14) > 0.6) * (a > 7) * smooth(42, 10, a) * 0.26 * ok)
    col = over(col, (255, 248, 226), a < 7.4)
    col = over(col, (255, 254, 246), a < 5.8)
    col = photo(col, d, "Olympus", *WHOLE)
    return sparkles(col, d, [p for p in rand_pts(113, 22, el=(12, 80), r=(0.4, 1.0)) if ang(dirv(p[0], p[1]), sun) > 16], (255, 236, 160))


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
    """a teal night, its dust and a faint star chart; in blocks (sky_clouds.py) the zodiac wheel ahead over a ring of columns in mist, crystals adrift, circles of
    rose gold on the floor; the pole star and the twelve signs are drawn in stars"""
    col = ramp(elev, [(-10, (60, 176, 176)), (0, (60, 176, 176)), (4, (28, 118, 132)), (12, (14, 78, 100)), (28, (8, 46, 72)), (55, (5, 28, 52)), (90, (3, 18, 38))])
    col = stardust(col, d, elev, 124, 2.0, ((8, 60, 92), (34, 140, 150), (190, 230, 200)), 0.55)
    st = round_stars(d, 121, 0.3) + round_stars(d, 122, 0.3, 110, (0.03, 0.09))
    col = screen(col, (232, 252, 250), np.clip(st, 0, 1) * smooth(0, 10, elev))
    col = np.minimum(col + ((stars(d, 121, 0.011) * 225 + stars(d, 122, 0.004, 160) * 200) * smooth(-1, 1, elev))[..., None], 255)
    for seed, tint in ((123, (255.0, 190, 170)), (124, (150.0, 240, 235))):
        col = np.maximum(col, (stars(d, seed, 0.002, 200) * smooth(0, 6, elev))[..., None] * np.array(tint))
    col = sparkles(col, d, rand_pts(124, 26, el=(12, 85), r=(0.4, 1.2)), (255, 214, 196))
    pole = dirv(0, 35)
    a = ang(d, pole)
    e1 = np.cross(pole, UP) / np.linalg.norm(np.cross(pole, UP))
    pa = np.arctan2(d @ np.cross(e1, pole), d @ e1)                                                                             # the chart: a circle every 10 degrees, a line every 15
    mer = np.degrees(np.abs((pa + math.pi / 24) % (math.pi / 12) - math.pi / 24) * np.sin(np.radians(a)))
    chart = np.maximum(smooth(0.14, 0.05, np.abs(a - np.round(a / 10) * 10)) * (a > 5), smooth(0.13, 0.04, mer) * (a > 8))
    col = over(col, (60, 170, 176), chart * 0.4 * smooth(0.5, 4, elev))
    col = screen(col, (255, 150, 120), 0.5 * np.exp(-a / 5) + 0.2 * np.exp(-a / 22) + 0.22 * np.exp(-np.abs(a - 18.5) / 1.2))
    col = photo(col, d, "Pantheon", *WHOLE)
    segs, nodes = [], []
    for k, fig in enumerate(ZODIAC):
        th = math.radians(75 - 30 * k)
        for pl in fig:
            pts = [(13 * math.cos(th) + 2.7 * x, 13 * math.sin(th) + 2.7 * y) for x, y in pl]
            segs += list(zip(pts, pts[1:]))
            nodes += [plane_azel(pole, x, y) + (1.0,) for x, y in pts]
    col = lines(col, d, pole, segs, 0.24, (240, 252, 255), glow=0.7, glow_col=(90, 200, 210))
    col = screen(col, (150, 240, 235), 0.5 * np.exp(-(elev / 0.3) ** 2) + 0.25 * np.exp(-np.abs(elev) / 2.5))
    return sparkles(sparkles(col, d, nodes, (255, 250, 246)), d, [(0, 35, 6.5)], (255, 236, 214))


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
    col = ramp(elev, [(-90, (150, 96, 70)), (-30, (226, 170, 110)), (-12, (206, 140, 100)), (-2, (236, 160, 104)),
                          (0, (255, 176, 96)), (4, (252, 156, 94)), (9, (236, 126, 98)), (15, (204, 100, 104)),
                          (22, (160, 78, 104)), (32, (114, 56, 94)), (48, (76, 44, 80)), (68, (58, 38, 72)),
                          (90, (50, 34, 66))])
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
    col = ramp(elev, [(-90, (4, 24, 18)), (-30, (16, 70, 50)), (-8, (24, 104, 74)), (-1, (36, 150, 100)),
                          (0, (40, 170, 110)), (3, (34, 146, 98)), (8, (24, 110, 80)), (15, (16, 80, 62)),
                          (24, (11, 58, 46)), (38, (7, 40, 33)), (60, (5, 31, 26)), (90, (4, 26, 22))])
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
    leaf = post(fbm(d * 7 + 3.0, lattice(143), 3), 3)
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
    col = ramp(elev, [(-90, (30, 150, 170)), (-30, (90, 220, 210)), (-6, (140, 240, 226)), (0, (170, 255, 235)),
                          (5, (126, 236, 226)), (11, (84, 208, 214)), (18, (52, 172, 196)), (27, (34, 144, 180)),
                          (40, (24, 126, 166)), (62, (18, 114, 156)), (90, (16, 110, 150))])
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
        col = over(col, (214, 255, 250), smooth(rr * 1.25, rr * 0.45, a) * al)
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
    col = ramp(elev, [(-90, (250, 224, 190)), (-30, (255, 246, 226)), (-4, (255, 244, 230)), (0, (255, 248, 225)),
                          (4, (255, 232, 222)), (9, (246, 216, 232)), (16, (228, 206, 244)), (26, (214, 198, 250)),
                          (45, (204, 192, 254)), (90, (200, 190, 255))])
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
        col = over(col, (255, 238, 200), smooth(rr * 1.25, rr * 0.45, a) * al)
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
         "ChronoSanctum": chrono, "WorldTree": worldtree, "StarseaLagoon": lagoon, "FirstLight": firstlight, "Morning": morning, "Candy": candy,
         "Solar": golden, "Storm": storm, "SolarEvent": solar_event, "StormEvent": storm_event, "Eclipse": eclipse, "Frost": frost}


def paint(sky, d):
    elev = np.degrees(np.arcsin(np.clip(d[..., 1], -1, 1)))
    az = np.degrees(np.arctan2(d[..., 0], -d[..., 2]))
    col = PAINT[sky](d, elev, az)
    if sky in DEEP:
        return np.clip(col, 0, 255).astype(np.uint8)
    # below -40 degrees: elevation only; blend in from -30
    floor_c = ramp(elev, [(-90, FLOOR[sky][1]), (-30, FLOOR[sky][0])])
    w = smooth(-30, -40, elev)
    col = col + (floor_c - col) * w[..., None]
    return np.clip(col, 0, 255).astype(np.uint8)


WHOLE = (-90, 90)  # the elevations of a photograph that goes on under the player's feet
DEEP = {"BreezeValley", "RainbowCloudlands", "ThunderSpire", "StarlightOrbit", "LunarCrater", "ZodiacNebula", "MarsMagmaCore", "SaturnianIceRings",
        "CyberMothership", "EventHorizon", "MountOlympus", "AstralPantheon", "SolarEvent", "StormEvent", "Eclipse", "Frost"}  # the skies that have one; the others end in a floor of one colour
FLOOR = {"ChronoSanctum": ((226, 170, 110), (150, 96, 70)), "WorldTree": ((16, 70, 50), (4, 24, 18)), "StarseaLagoon": ((90, 220, 210), (30, 150, 170)),
         "FirstLight": ((255, 246, 226), (250, 224, 190)), "Morning": ((206, 228, 254), (170, 204, 246)),
         "Candy": ((244, 184, 212), (222, 148, 200)), "Solar": ((246, 176, 110), (206, 122, 78)),
         "Storm": ((44, 40, 122), (24, 20, 78))}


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
    given = pathlib.Path(args.pop(0)) if args and args[0] not in SKIES else None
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
        out = given or ROOT / "assets" / HOME.get(sky, "sky_sections")
        out.mkdir(parents=True, exist_ok=True)
        cube = np.stack([paint(sky, face_dirs(f, size)) for f in FACES])
        imgs = {f: Image.fromarray(cube[i]) for i, f in enumerate(FACES)}
        for f, im in imgs.items():
            # the engine shows a Dn image with its right edge to -Z and its top edge to -X (measured 2026-12-22, reveal_worlds_art.py)
            (im.transpose(Image.Transpose.TRANSPOSE) if f == "Dn" else im).save(out / f"{sky}_{f}.png", optimize=True)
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
