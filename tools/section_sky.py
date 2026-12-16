"""Paint the section skyboxes (Day 4, DAY4_ISSUES section 5; sections 7-9 added Day 16) as seamless cube faces.

  python tools/section_sky.py [out_dir] [Sky ...] [--size 1024]

Skies: BreezeValley RainbowCloudlands ThunderSpire StarlightOrbit LunarCrater ZodiacNebula MarsMagmaCore
SaturnianIceRings CyberMothership (default: all), out_dir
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

_HERE = pathlib.Path(__file__).resolve().parent
ROOT = pathlib.Path(os.environ.get("CONSTELLATION_ROOT") or
                    (_HERE.parent if _HERE.name == "tools" else "C:/Users/kgsat/Documents/Roblox/Games/Constellation"))
sys.path.insert(0, str(ROOT / "tools"))
from event_sky import FACES, face_dirs, fbm, lattice, smooth, tangent_shift  # noqa: E402

SKIES = ("BreezeValley", "RainbowCloudlands", "ThunderSpire", "StarlightOrbit", "LunarCrater", "ZodiacNebula",
         "MarsMagmaCore", "SaturnianIceRings", "CyberMothership")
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
    """direction snapped to a 3D grid: fields sampled on it get chunky stepped edges (seam-safe: a function of d)"""
    return (np.floor(d * k) + 0.5) / k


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

def breeze(d, elev, az):
    col = band_sky(elev, [(-90, (196, 228, 250)), (0, (200, 236, 255)), (8, (150, 216, 255)), (25, (96, 192, 252)),
                          (55, (52, 156, 246)), (90, (34, 124, 236))], 5)
    sun = dirv(0, 36)
    a = ang(d, sun)
    phi = np.arctan2(*local(d, sun)[:2][::-1])
    rays = ((np.cos(phi * 12) > 0.55) * (a < 40) * (a > 6) * smooth(40, 10, a) * 0.22)
    col = over(col, (255, 246, 210), rays)
    for r, al in ((26, 0.16), (17, 0.28), (11, 0.42), (7, 0.6)):
        col = over(col, (255, 238, 190), (a < r) * al)
    # far floating grass islands fading into haze (drawn before the near clouds)
    for n, (iaz, iel, s, haze) in enumerate(((-38, 14, 6, 0.45), (-70, 22, 4, 0.55), (30, 18, 5, 0.5), (62, 10, 7, 0.35),
                                              (100, 16, 4, 0.6), (-110, 12, 5, 0.5), (150, 20, 4, 0.6),
                                              (-160, 15, 6, 0.45), (14, 27, 3, 0.62))):
        g = dirv(iaz, iel)
        m = d @ g > math.cos(math.radians(s * 3))
        px, py, ok = local(d[m], g)
        px, py = np.degrees(px) / s, np.degrees(py) / s
        qx, qy = np.floor(px * 6) / 6, np.floor(py * 6) / 6
        wob = 0.12 * np.sin(qx * 9 + n)
        grass = (np.abs(qx) < 1.0) & (qy >= 0) & (qy < 0.2 + wob * 0.5)
        rock = (qy < 0) & (np.abs(qx) < 1.0 + qy * (0.9 + 0.15 * np.sin(qx * 13 + n)))
        fall = (np.abs(qx - 0.55) < 0.12) & (qy < 0) & (qy > -1.6)
        tree = (np.hypot(px + 0.4, (py - 0.45) * 1.3) < 0.3)
        c = col[m]
        sky = c.copy()
        c = over(c, (150, 104, 70), rock * ok)
        c = over(c, (124, 120, 140), (rock & (qy < -0.45)) * ok)
        c = over(c, (106, 202, 76), grass * ok)
        c = over(c, (70, 160, 70), tree * ok)
        c = over(c, (226, 244, 255), fall * ok * smooth(-1.6, -0.6, qy))
        c = c + (sky - c) * haze
        col[m] = c
    # cumulus banks: big low banks and scattered higher puffs
    f, fu = clouds(d, 3, 2.4, 60, (1, 1.7, 1))
    thr = 0.5 + 0.16 * smooth(4, 40, elev) - 0.1 * smooth(18, 0, np.abs(elev - 6))
    col = cloud_paint(col, f, fu, thr, [(150, 176, 224), (196, 214, 244), (234, 242, 255), (255, 255, 255)])
    f2, fu2 = clouds(d, 4, 3.4, 80)
    col = cloud_paint(col, f2, fu2, 0.66 + 0.04 * smooth(30, 70, elev), [(176, 200, 238), (226, 236, 255),
                                                                         (255, 255, 255)])
    col = over(col, (255, 252, 236), ang(d, sun) < 3.6)
    for n, (baz, bel, s) in enumerate(((-14, 30, 0.9), (-10, 33, 0.7), (-20, 32, 0.6), (24, 44, 0.8), (28, 47, 0.6),
                                       (-50, 40, 0.7))):
        g = dirv(baz, bel)
        m = d @ g > 0.99
        px, py, ok = local(d[m], g)
        px, py = np.degrees(px) / s, np.degrees(py) / s
        v = (np.abs(py - 0.55 * np.abs(px)) < 0.22) & (np.abs(px) < 1.0)
        col[m] = over(col[m], (40, 70, 120), v * ok)
    return col


def rainbow(d, elev, az):
    col = band_sky(elev, [(-90, (255, 214, 224)), (0, (255, 214, 200)), (8, (255, 196, 226)), (22, (226, 200, 255)),
                          (45, (160, 220, 255)), (90, (110, 214, 255))], 5)
    bands = [(255, 110, 130), (255, 174, 96), (255, 232, 120), (130, 226, 150), (110, 186, 255), (184, 140, 255)]
    for c_az, c_el, R, wdt, al in ((0, -12, 52, 1.6, 0.72), (78, -22, 44, 1.3, 0.6), (-110, -18, 40, 1.2, 0.55)):
        a = ang(d, dirv(c_az, c_el))
        t = (a - R) / wdt
        inb = (t >= 0) & (t < 6) & (elev > -2)
        idx = np.clip(t.astype(int), 0, 5)
        cc = np.asarray(bands, float)[idx]
        col[inb] = col[inb] + (cc[inb] - col[inb]) * al
    # towering cloud castles: a puffy low bank plus tall stepped towers
    f, fu = clouds(d, 11, 2.6, 60, (1, 1.5, 1))
    tower = np.zeros(elev.shape)
    for t_az, t_w, t_h in ((-42, 13, 40), (-18, 8, 26), (38, 15, 46), (66, 9, 30), (118, 14, 36), (-96, 12, 32),
                           (170, 16, 30), (-150, 10, 26)):
        dz = np.abs((az - t_az + 180) % 360 - 180)
        h = t_h * (1 - (dz / t_w) ** 2)
        h = np.floor(h / 4) * 4  # stepped castle profile
        tower = np.maximum(tower, smooth(4, -6, elev - h) * (dz < t_w))
    field = f + 0.42 * tower - 0.2 * smooth(6, 30, elev)
    col = cloud_paint(col, field, fu + 0.42 * tower, 0.5,
                      [(204, 170, 236), (250, 190, 226), (255, 222, 240), (255, 250, 255)])
    f2, fu2 = clouds(d, 12, 3.6, 80)
    col = cloud_paint(col, f2, fu2, 0.69 + 0.04 * smooth(30, 70, elev), [(236, 200, 246), (255, 236, 250)])
    col = col + stars(d, 5, 0.002, 200)[..., None] * 90 * smooth(10, 40, elev)[..., None]
    col = sparkles(col, d, rand_pts(7, 46, el=(8, 80), r=(0.5, 1.4)), (255, 246, 255))
    col = sparkles(col, d, rand_pts(8, 20, el=(8, 70), r=(0.4, 1.0)), (255, 190, 236))
    return col


def thunder(d, elev, az):
    col = band_sky(elev, [(-90, (62, 68, 112)), (0, (104, 114, 164)), (12, (86, 96, 148)), (35, (64, 70, 122)),
                          (90, (38, 40, 82))], 5)
    eye = dirv(0, 35)
    a = ang(d, eye)
    px, py, ok = local(d, eye)
    th = np.arctan2(py, px)
    sw = 0.5 + 0.5 * np.sin(th * 3 + np.log(a + 2) * 7)
    eye_col = ramp(post(sw * smooth(34, 6, a), 4), [(0, (64, 70, 122)), (0.34, (80, 100, 160)), (0.67, (90, 160, 210)),
                                                     (1, (150, 236, 255))])
    col = over(col, eye_col, (a < 34) * smooth(34, 22, a))
    for r, al in ((9, 0.5), (6, 0.7), (3.5, 1.0)):
        col = over(col, (196, 250, 255), (a < r) * al)
    # far jagged spires along the horizon
    rng = np.random.default_rng(3)
    h = np.zeros(elev.shape)
    for _ in range(26):
        c, w_, ht = rng.uniform(-180, 180), rng.uniform(1.5, 4), rng.uniform(4, 14)
        dz = np.abs((az - c + 180) % 360 - 180)
        h = np.maximum(h, ht * (1 - dz / w_))
    h = np.floor(h)
    col = over(col, (44, 50, 86), (elev < h) & (elev > -40))
    col = over(col, (70, 210, 230), (elev < h) & (elev > h - 0.7) & (h > 3))
    # layered storm shelves (stretched flat) lit from inside by cyan near the bolts
    glow = np.zeros(elev.shape)
    for gz, ge in ((-30, 22), (25, 28), (70, 18), (-75, 30), (150, 24), (-140, 20)):
        glow = np.maximum(glow, np.exp(-ang(d, dirv(gz, ge)) / 14))
    glow = np.maximum(glow, np.exp(-a / 20))
    for seed, thr, scale, stretch, tones in (
            (21, 0.48, 2.2, (1, 4.0, 1), [(46, 50, 92), (64, 70, 118), (86, 96, 146), (112, 126, 176)]),
            (22, 0.55, 3.2, (1, 3.0, 1), [(56, 60, 104), (78, 86, 138), (104, 116, 168), (136, 150, 200)])):
        f, fu = clouds(d, seed, scale, 70, stretch)
        lay = (smooth(-30, -12, elev) * smooth(30, 12, elev) if seed == 21 else
               smooth(40, 55, elev) * smooth(90, 70, elev) + smooth(12, 20, elev) * smooth(26, 18, elev) * 0.6)
        fl = f + 0.25 * lay - 0.2
        col = cloud_paint(col, fl, fu + 0.25 * lay - 0.2, thr, tones)
        rim = (fl > thr) & (fl < thr + 0.035) & (glow > 0.35)
        col = over(col, (90, 236, 255), rim * 0.9)
        inside = (fl > thr) * post(glow, 4) * 0.45
        col = over(col, (80, 200, 240), inside)
    # forked bolts: cyan, two yellow
    for seed, b_az, b_el, ln, c in ((1, -30, 40, 26, (140, 246, 255)), (2, 26, 46, 30, (140, 246, 255)),
                                    (3, 70, 32, 20, (255, 232, 90)), (4, -74, 34, 22, (140, 246, 255)),
                                    (5, 150, 36, 24, (255, 232, 90)), (6, -140, 30, 22, (140, 246, 255)),
                                    (7, 105, 52, 18, (140, 246, 255))):
        g = dirv(b_az, b_el - ln / 2)
        segs = [((x, y + ln / 2), (x2, y2 + ln / 2)) for (x, y), (x2, y2) in bolt(seed, 0, 0, ln)]
        col = lines(col, d, g, segs, 0.55, (255, 255, 255), glow=0.9, glow_col=c)
        col = lines(col, d, g, segs, 0.25, c)
    return col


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


PAINT = {"BreezeValley": breeze, "RainbowCloudlands": rainbow, "ThunderSpire": thunder, "StarlightOrbit": orbit,
         "LunarCrater": lunar, "ZodiacNebula": nebula, "MarsMagmaCore": mars, "SaturnianIceRings": saturn,
         "CyberMothership": cyber}


def paint(sky, d):
    elev = np.degrees(np.arcsin(np.clip(d[..., 1], -1, 1)))
    az = np.degrees(np.arctan2(d[..., 0], -d[..., 2]))
    col = PAINT[sky](d, elev, az)
    # below -40 degrees: elevation only (Dn face orientation unmeasured); blend in from -30
    floor_c = ramp(elev, [(-90, FLOOR[sky][1]), (-30, FLOOR[sky][0])])
    w = smooth(-30, -40, elev)
    col = col + (floor_c - col) * w[..., None]
    return np.clip(col, 0, 255).astype(np.uint8)


FLOOR = {"BreezeValley": ((198, 230, 252), (176, 214, 246)), "RainbowCloudlands": ((255, 212, 222), (236, 196, 236)),
         "ThunderSpire": ((64, 70, 114), (40, 44, 80)), "StarlightOrbit": ((44, 110, 210), (28, 70, 160)),
         "LunarCrater": ((38, 40, 88), (20, 20, 52)), "ZodiacNebula": ((56, 18, 86), (30, 10, 56)),
         "MarsMagmaCore": ((62, 22, 30), (34, 12, 20)), "SaturnianIceRings": ((64, 118, 200), (28, 58, 138)),
         "CyberMothership": ((40, 16, 80), (16, 6, 38))}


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
