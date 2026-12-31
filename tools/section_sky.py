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
         "ChronoSanctum", "WorldTree", "StarseaLagoon", "FirstLight", "Morning", "Candy", "Solar", "Storm", "SolarEvent", "StormEvent", "Eclipse", "Frost", "BossPolar", "BossHall")
HOME = {"Morning": "sky_reveal", "Candy": "sky_reveal", "Solar": "sky_events", "Storm": "sky_events", "SolarEvent": "sky_events", "StormEvent": "sky_events", "Eclipse": "sky_events", "Frost": "sky_events", "BossPolar": "sky_boss", "BossHall": "sky_boss"}  # the folder in assets/; the others: sky_sections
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


def _swirl(d, seed, wind, wide, along):
    """noise in long streaks that wind round the zenith: wind = how tightly, wide = how many streaks, along = how soon a streak changes"""
    a = np.degrees(np.arccos(np.clip(d[..., 1], -1, 1)))
    q = np.log(a + 9)
    way = np.arctan2(d[..., 0], -d[..., 2]) + wind * q + 0.9 * (fbm(d * 2.2 + seed, lattice(seed), 3) - 0.5)
    return fbm(np.stack([np.cos(way) * wide, np.sin(way) * wide, q * along + seed], -1), lattice(seed + 1), 5)


def boss_polar(d, elev, az):
    """the storm over the frozen sea (Cine/SetsBoss): a funnel of cloud, its eye at the ZENITH. The film tilts the sky until the eye stands where a shot wants it and
    turns it slowly round the eye. Slate and violet cloud in long torn streaks, northern light caught in some of the arms, the eye white with a breath of mint"""
    a = 90 - elev
    big, fine, thread = _swirl(d, 301, 3.3, 1.5, 1.5), _swirl(d, 311, 3.0, 3.6, 1.9), _swirl(d, 321, 3.1, 11, 2.6)
    n = 0.6 * big + 0.27 * fine + 0.13 * thread
    lit = np.exp(-(a / 17) ** 2) + 0.4 * np.exp(-(a / 40) ** 2)                                           # what the eye throws into the funnel
    body = smooth(0.35, 0.67, n)                                                                          # deep between the arms .. the arm's back
    base = ramp(a, [(0, (150, 176, 214)), (12, (84, 98, 156)), (26, (46, 52, 104)), (50, (26, 31, 74)), (84, (18, 23, 60)), (120, (13, 17, 48)), (180, (10, 13, 40))])
    top = ramp(a, [(0, (246, 255, 252)), (8, (206, 224, 246)), (18, (148, 164, 218)), (34, (96, 108, 170)), (58, (66, 76, 134)), (90, (46, 54, 106)), (120, (30, 36, 80)), (180, (18, 22, 56))])
    col = base * 0.8 + (top - base * 0.8) * body[..., None]
    rim = smooth(0.5, 0.6, n) * smooth(0.72, 0.6, n) * smooth(4, 14, a)                                   # a pale edge along every arm
    col = over(col, (206, 220, 255), rim * (0.07 + 0.4 * lit))
    col = over(col, (12, 14, 46), smooth(0.45, 0.33, n) * smooth(9, 26, a) * 0.6)
    col = col * (1 - 0.3 * smooth(7, 26, a))[..., None]
    hue = _swirl(d, 331, 3.3, 0.9, 0.8)                                                                    # northern light in the arms: mint in some, violet in others
    veil = smooth(0.38, 0.66, fine) * (0.6 + 0.8 * smooth(0.4, 0.65, thread))
    col = screen(col, (40, 240, 160), np.clip(smooth(0.48, 0.8, hue) * veil * smooth(8, 22, a) * smooth(116, 62, a), 0, 1) * 0.55)
    col = screen(col, (140, 70, 255), np.clip(smooth(0.52, 0.28, hue) * veil * smooth(10, 26, a) * smooth(120, 64, a), 0, 1) * 0.42)
    col = screen(col, (190, 255, 232), np.exp(-(a / 10) ** 2) * 0.6 + np.exp(-(a / 26) ** 2) * 0.2)
    col = np.array((22, 27, 70.0)) + col * (1 - np.array((22, 27, 70.0)) / 255)                            # nothing in it is black: its darkest places are deep blue
    return over(col, (250, 255, 253), np.exp(-(np.maximum(a - 1.8, 0) / 3.4) ** 2))


def boss_hall(d, elev, az):
    """under the ice (the wyrm's home, Cine/SetsBoss): a ceiling of floes seen from below, each a pane of its own tone with light in the joints, and the northern lights
    burn through it; brightest overhead and up the way one looks (-Z), deep blue where the hall goes on"""
    y = np.maximum(d[..., 1], 0.02)
    p = np.stack([d[..., 0], d[..., 2]], -1) / y[..., None] * 1.5
    p = p + 0.35 * (np.stack([fbm(np.stack([p[..., 0], p[..., 1], 0 * y + k], -1) * 0.8, lattice(341 + k), 3) for k in (0, 1)], -1) - 0.5)
    i = np.floor(p).astype(np.int64)
    near, next_, tone = np.full(y.shape, 9.0), np.full(y.shape, 9.0), np.zeros(y.shape)
    table = lattice(345)
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            a, b = (i[..., 0] + dx) % 64, (i[..., 1] + dz) % 64
            at = np.stack([i[..., 0] + dx + table[a, b, 0], i[..., 1] + dz + table[a, b, 1]], -1)
            r = np.hypot(*np.moveaxis(p - at, -1, 0))
            first = r < near
            next_ = np.where(first, near, np.minimum(next_, r))
            tone = np.where(first, table[a, b, 2], tone)
            near = np.minimum(near, r)
    joint = np.exp(-((next_ - near) / 0.05) ** 2) + 0.35 * np.exp(-((next_ - near) / 0.2) ** 2)
    far = smooth(9, 30, elev)                                                                             # the panes far off run into the haze
    hue = fbm(d * 1.7 + 5, lattice(347), 4)
    streak = fbm(np.stack([p[..., 0] * 1.4 + 0.5 * p[..., 1], p[..., 1] * 0.22, 0 * y], -1), lattice(348), 4)
    col = ramp(elev, [(-90, (6, 26, 58)), (-8, (10, 48, 92)), (0, (24, 96, 138)), (10, (26, 110, 156)), (26, (28, 112, 160)), (48, (48, 146, 182)), (90, (92, 190, 208))])
    light = np.stack([np.interp(hue, (0.36, 0.45, 0.54, 0.64), v) for v in ((168, 96, 70, 60), (92, 150, 240, 250), (255, 250, 206, 160))], -1)
    col = over(col, light, far * (0.22 + 0.5 * smooth(0.36, 0.66, streak)))
    col = col * (1 + far * 0.34 * (tone - 0.55))[..., None]
    col = screen(col, (214, 255, 246), np.clip(joint, 0, 1) * far * 0.62)
    glow = ang(d, dirv(0, 38))
    col = screen(col, (190, 255, 230), 0.5 * np.exp(-(glow / 26) ** 2))
    turn = np.degrees(np.arctan2(d[..., 0], d[..., 1] - 0.62))                                             # shafts that come down out of the brightest place
    ray = fbm(np.stack([np.cos(np.radians(turn)) * 7, np.sin(np.radians(turn)) * 7, 0 * y], -1), lattice(349), 3)
    return screen(col, (170, 250, 236), smooth(0.5, 0.75, ray) * smooth(60, 18, glow) * smooth(-6, 10, elev) * (d[..., 2] < 0) * 0.3)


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


def chrono(d, elev, az):
    """section 13 Chrono Sanctum: dusk in the desert of time, plum above amber sand, a huge sun going down up the flight path, dim enough that rings read
    before it, veils of blown sand across it; in blocks (sky_clouds.py) the great hourglass over it, dunes, banded tables of rock, brass wheels, bones"""
    col = ramp(elev, [(-90, (178, 108, 84)), (-4, (240, 176, 112)), (0, (255, 206, 132)), (5, (250, 176, 112)), (12, (222, 132, 106)), (21, (172, 90, 108)),
                      (32, (122, 62, 106)), (48, (80, 46, 96)), (68, (56, 38, 84)), (90, (46, 34, 76))])
    up = smooth(24, 52, elev)
    col = screen(col, (255, 236, 206), np.clip(round_stars(d, 131, 0.26) + round_stars(d, 133, 0.26, 110, (0.03, 0.09)), 0, 1) * up)
    col = np.maximum(col, (stars(d, 132, 0.002, 160) * up)[..., None] * np.array([120.0, 240, 220]))
    sun = dirv(0, 4)
    a = ang(d, sun)
    col = screen(col, (255, 140, 60), 0.5 * np.exp(-(a / 30) ** 2))
    disc = ramp(elev, [(-6, (226, 96, 70)), (3, (240, 116, 74)), (12, (255, 158, 84)), (18, (255, 196, 112))])
    col = over(col, disc, smooth(14.4, 13.9, a))
    col = screen(col, (255, 196, 120), 0.45 * np.exp(-np.maximum(a - 14, 0) / 2.2) * (a > 13.9))
    for k, (top, deep, amp, fq, ph) in enumerate(((13.2, 1.5, 0.7, 5, 0.3), (9.2, 1.9, 0.8, 4, 1.7), (5.2, 2.4, 0.6, 6, 2.9))):          # long veils of sand on the wind
        y = top + amp * np.sin(np.radians(az) * fq + ph) + 0.35 * np.sin(np.radians(az) * fq * 3 + 2 * ph)
        col = over(col, (206, 106, 96), 0.55 * smooth(y + 0.25, y - 0.25, elev) * smooth(y - deep - 1.2, y - deep, elev) * (0.5 + 0.5 * np.sin(np.radians(az) * 2 + 2 * k)))
    col = photo(col, d, "Chrono", *WHOLE)
    pts = [p for p in rand_pts(135, 30, el=(30, 85), r=(0.4, 1.0)) if ang(dirv(p[0], p[1]), dirv(0, 35)) > 24]
    return sparkles(sparkles(col, d, pts[:18], (255, 226, 170)), d, pts[18:], (150, 255, 236))


def worldtree(d, elev, az):
    """section 14 World Tree: a green night, mint mist on the horizon, a great pale moon up the flight path with its light in the air; in blocks
    (sky_clouds.py) the world tree before the moon with lights in its crown, trunks like towers, boughs, glowing fruit, treetops below"""
    col = ramp(elev, [(-90, (8, 44, 50)), (-4, (64, 172, 112)), (0, (126, 220, 140)), (4, (76, 180, 118)), (11, (36, 126, 92)), (22, (19, 88, 74)), (38, (12, 62, 60)), (60, (8, 42, 48)), (90, (6, 32, 42))])
    col = stardust(col, d, elev, 146, 1.7, ((10, 70, 84), (40, 140, 112), (180, 236, 160)), 0.45)
    up = smooth(4, 20, elev)
    col = screen(col, (226, 255, 214), np.clip(round_stars(d, 141, 0.3) + round_stars(d, 142, 0.3, 110, (0.03, 0.09)), 0, 1) * up)
    a = ang(d, dirv(8, 41))
    col = screen(col, (176, 246, 190), 0.6 * np.exp(-np.maximum(a - 11, 0) / 7) + 0.3 * np.exp(-(a / 40) ** 2))
    col = sparkles(col, d, [p for p in rand_pts(149, 26, el=(16, 85), r=(0.4, 1.1)) if ang(dirv(p[0], p[1]), dirv(8, 41)) > 16], (255, 240, 170))
    return photo(col, d, "Tree", *WHOLE)


def lagoon(d, elev, az):
    """section 15 Starsea Lagoon: a day sky of clear aqua with a soft net of water-light overhead, shafts of light, a few day stars, mid tones where the
    route runs; in blocks (sky_clouds.py) an open clam with its pearl, waves that curl over, foam clouds, corals, sandbars, pearls adrift"""
    col = ramp(elev, [(-90, (20, 130, 160)), (-4, (120, 232, 220)), (0, (176, 250, 230)), (5, (120, 230, 222)), (12, (70, 200, 212)), (22, (38, 168, 200)), (36, (22, 140, 186)), (56, (16, 118, 174)), (90, (14, 104, 164))])
    up = smooth(20, 46, elev)
    for seed, scale, wide, k in ((151, 2.6, 0.05, 0.55), (152, 4.4, 0.045, 0.35)):                # where two slow fields meet, light gathers in a bright line
        col = screen(col, (150, 240, 226), k * up * np.exp(-np.abs(wash(d, seed, scale, 0.35, 2) - 0.5) / wide))
    pearl = dirv(0, 33.5)
    a = ang(d, pearl)
    px, py, _ = local(d, pearl)
    turn = np.degrees(np.arctan2(px, py))
    col = screen(col, (200, 255, 240), 0.22 * smooth(0.45, 0.8, 0.5 + 0.5 * np.sin(np.radians(turn * 9 + 40))) * smooth(60, 16, a) * smooth(8, 18, elev))
    col = screen(col, (220, 255, 246), 0.5 * np.exp(-(a / 17) ** 2))
    col = screen(col, (255, 255, 244), round_stars(d, 155, 0.2) * smooth(26, 50, elev) * 0.8)
    col = photo(col, d, "Lagoon", *WHOLE)
    return sparkles(col, d, [(0 - 4.4, 37.6, 2.4)] + [p for p in rand_pts(156, 20, el=(34, 85), r=(0.5, 1.3)) if ang(dirv(p[0], p[1]), pearl) > 24], (255, 255, 236))


def firstlight(d, elev, az):
    """section 16 First Light: the first dawn, gold low ahead, peach and rose above it, the last of the night in lavender overhead and behind with the last
    stars, broad soft beams from the sun; darker than white where the route runs; in blocks (sky_clouds.py) the newborn sun with its sixteen
    rays of crystal, stands of crystal out of clouds, a sea of cloud with a golden road"""
    ahead = ramp(elev, [(-90, (196, 160, 214)), (-4, (255, 206, 150)), (0, (255, 218, 146)), (6, (255, 190, 140)), (14, (248, 164, 160)), (26, (222, 142, 194)), (42, (170, 122, 216)), (64, (122, 100, 206)), (90, (100, 88, 196))])
    back = ramp(elev, [(-90, (196, 160, 214)), (-4, (226, 164, 206)), (0, (236, 172, 206)), (8, (204, 144, 214)), (20, (156, 118, 214)), (40, (112, 94, 200)), (64, (88, 80, 186)), (90, (100, 88, 196))])
    col = back + (ahead - back) * smooth(-0.75, 0.8, d @ dirv(0, 0))[..., None]
    sun = dirv(0, 27)
    a = ang(d, sun)
    px, py, _ = local(d, sun)
    turn = np.degrees(np.arctan2(px, py))
    col = screen(col, (255, 206, 150), 0.26 * smooth(0.5, 0.95, 0.5 + 0.5 * np.cos(np.radians(turn * 16))) * smooth(70, 22, a) * smooth(-0.1, 0.3, d @ sun))
    col = screen(col, (255, 190, 100), 0.5 * np.exp(-(a / 15) ** 2))
    night = smooth(24, 56, elev) + smooth(0.1, -0.6, d @ dirv(0, 0)) * smooth(8, 26, elev)
    col = screen(col, (255, 244, 236), np.clip(round_stars(d, 161, 0.26) + round_stars(d, 163, 0.24, 110, (0.03, 0.09)), 0, 1) * np.clip(night, 0, 1))
    col = photo(col, d, "First", *WHOLE)
    return sparkles(col, d, [p for p in rand_pts(162, 26, el=(30, 85), r=(0.5, 1.2)) if ang(dirv(p[0], p[1]), sun) > 28], (255, 246, 214))


PAINT = {"BreezeValley": breeze, "RainbowCloudlands": rainbow, "ThunderSpire": thunder, "StarlightOrbit": orbit,
         "LunarCrater": lunar, "ZodiacNebula": nebula, "MarsMagmaCore": mars, "SaturnianIceRings": saturn,
         "CyberMothership": cyber, "EventHorizon": horizon, "MountOlympus": olympus, "AstralPantheon": pantheon,
         "ChronoSanctum": chrono, "WorldTree": worldtree, "StarseaLagoon": lagoon, "FirstLight": firstlight, "Morning": morning, "Candy": candy,
         "Solar": golden, "Storm": storm, "SolarEvent": solar_event, "StormEvent": storm_event, "Eclipse": eclipse, "Frost": frost, "BossPolar": boss_polar, "BossHall": boss_hall}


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
        "CyberMothership", "EventHorizon", "MountOlympus", "AstralPantheon", "ChronoSanctum", "WorldTree", "StarseaLagoon", "FirstLight", "SolarEvent", "StormEvent", "Eclipse", "Frost", "BossPolar", "BossHall"}  # the skies that have one; the others end in a floor of one colour
FLOOR = {"Morning": ((206, 228, 254), (170, 204, 246)),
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
