"""Paint the skies and the pictures of the nine rarest reveal worlds (src/client/Pets/RevealWorlds).

  python tools/reveal_worlds_art.py [Name ...] [--size 1024]          names = SKIES and PICTURES below (default: all)

Skies are seamless cube faces, coloured from each pixel's view direction with the helpers of tools/section_sky.py (azimuth 0 =
-Z, behind the set; +90 = +X). Pictures are single images: stained glass, a galaxy, aurora, glass cracks, the storm sky as an
azimuth x elevation panorama for Secret's falling panes, and Solar_Dn, one face for the sky that Divine borrows. Writes assets/reveal_worlds/*.png and views to qa/reveal_worlds.
tools/reveal_worlds_install.py uploads them and writes the ids into RareWorldArt.luau."""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import section_sky  # noqa: E402
from section_sky import (FACES, ROOT, ang, dirv, face_dirs, fbm, lattice, over, photo, post, preview, ramp,  # noqa: E402
                         rand_pts, round_stars, sample, screen, seam_test, smooth, sparkles, stars, tones)

OUT, QA = ROOT / "assets" / "reveal_worlds", ROOT / "qa" / "reveal_worlds"


TILT = np.linalg.qr(np.array([[1.0, .6, -.4], [-.5, 1.0, .7], [.6, -.5, 1.0]]))[0]


def wash(d, seed, scale, warp=0.6, octaves=5):
    """section_sky.wash with its grid of noise standing askew: along the axes it leaves straight edges in a smooth sky"""
    return section_sky.wash(d @ TILT, seed, scale, warp, octaves)


def polar(d, g):
    """angle from g in degrees and the angle round it in radians, for every direction"""
    g = g / np.linalg.norm(g)
    e1 = np.cross(g, [0.0, 1.0, 0.0])
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(e1, g)
    return ang(d, g), np.arctan2(d @ e2, d @ e1)


def hash01(i, seed):
    i = np.asarray(i).astype(np.int64)
    h = (i * 73856093) ^ (seed * 19349663)
    h = (h ^ (h >> 13)) * 1274126177
    return ((h ^ (h >> 16)) & 0xFFFFFF) / float(0xFFFFFF)


def rays(col, d, g, n, color, alpha, wide=0.55, near=6, far=70, seed=1):
    """n beams of light of uneven width out of g"""
    a, ph = polar(d, g)
    k = (ph / math.tau + 0.5) * n
    i = np.floor(k)
    w = wide * (0.45 + 0.9 * hash01(i, seed))
    on = smooth(w / 2 + .05, w / 2 - .05, np.abs(k - i - 0.5))
    return over(col, color, on * smooth(near, near + 6, a) * smooth(far, near + 8, a) * alpha * (0.5 + 0.5 * hash01(i, seed + 5)))


# ---------------------------------------------------------------------------------------------------------------- skies

def dawn(d, elev, az):
    """Sacred, after the wings open: morning above the clouds, all light coming from behind the stage; blue enough for white wings to stand out"""
    col = ramp(elev, [(-90, (140, 112, 150)), (-6, (232, 170, 148)), (0, (255, 214, 158)), (7, (252, 190, 146)), (16, (236, 162, 160)),
                      (28, (184, 146, 198)), (42, (122, 138, 220)), (60, (74, 108, 206)), (90, (44, 74, 176))])
    g = dirv(0, 17)
    a = ang(d, g)
    veil = tones(smooth(.44, .74, wash(d * (1, 2.6, 1), 45, 1.7, .8)), 5, .4) * smooth(8, 30, elev)  # high thin cloud, all round and overhead
    col = screen(col, ramp(veil, [(0, (0, 0, 0)), (.5, (120, 86, 130)), (1, (255, 196, 190))]), .5)
    col = screen(col, (255, 226, 170), .85 * np.exp(-(a / 9) ** 2) + .5 * np.exp(-a / 22))
    col = rays(col, d, g, 30, (255, 236, 196), 0.34, 0.62, 5, 86, 3)
    col = photo(col, d, "Dawn")
    return sparkles(col, d, [p for p in rand_pts(44, 40, el=(10, 80), r=(0.35, 1.1)) if ang(dirv(p[0], p[1]), g) > 14], (255, 246, 200))


def night_base(elev):
    return ramp(elev, [(-90, (8, 12, 40)), (-8, (22, 40, 92)), (0, (70, 132, 176)), (4, (52, 104, 168)), (14, (34, 62, 142)), (32, (24, 38, 112)), (58, (16, 22, 80)),
                       (90, (10, 12, 56))])


def trails(d, elev, az):
    """Celestial, while the hours race: every star has drawn its circle round the pole behind the stage"""
    g = dirv(0, 34)
    a, ph = polar(d, g)
    col = ramp(a, [(0, (64, 70, 170)), (20, (40, 46, 138)), (60, (22, 26, 98)), (110, (12, 14, 66)), (180, (8, 10, 48))])
    col = col + (tones(smooth(.3, .7, wash(d, 71, 1.9, .8)), 6)[..., None] - .4) * np.array([44., 30., 70.])
    tint = np.array([(255, 255, 255), (190, 220, 255), (255, 232, 180), (255, 200, 236), (170, 250, 240)], float)
    for lane, (w, dens, al) in enumerate(((0.34, 5, .95), (0.52, 4, .62), (0.8, 3, .34))):
        ring = np.floor(a / w)
        fr = a / w - ring
        n = 2 + np.floor(hash01(ring, 100 + lane) * dens)
        k = (ph / math.tau + 0.5) * n + hash01(ring, 200 + lane) * n
        i = np.floor(k) % n
        u = k - np.floor(k)                                                            # along the arc: bright head, thinning tail
        length = 0.30 + 0.55 * hash01(ring * 17 + i, 300 + lane)
        on = (u < length) & (np.abs(fr - .5) < .26) & (hash01(ring * 31 + i, 400 + lane) < .72)
        c = tint[(hash01(ring * 13 + i, 500 + lane) * 5).astype(int) % 5]
        col = col + (c - col) * (on * al * (1 - (u / length) ** 1.6) * smooth(1.0, 3.0, a))[..., None]
    col = over(col, (255, 255, 255), a < 0.9)
    return sparkles(col, d, [(0, 34, 2.6)], (225, 236, 255))


def night(d, elev, az):
    """Celestial, once the hours stop: the still night, its river of stars rising over the moon"""
    col = night_base(elev)
    n = np.array([0.80, 0.42, 0.43])
    n /= np.linalg.norm(n)
    band = np.degrees(np.arcsin(np.clip(d @ n, -1, 1)))                               # the milky way: a great circle
    f = wash(d, 81, 3.0, .5)
    f2 = wash(d + 3, 82, 4.4, .8)
    glow = np.exp(-(band / 17) ** 2) * (0.35 + 1.05 * f)
    col = screen(col, ramp(tones(smooth(.42, .78, wash(d, 87, 1.8, .9)), 5), [(0, (0, 0, 0)), (.6, (26, 52, 130)), (1, (60, 120, 200))]), .6 * smooth(4, 20, elev))
    lev = post(np.clip(glow, 0, 1), 7)
    col = col + (ramp(lev, [(0, (20, 26, 90)), (.35, (70, 60, 168)), (.6, (130, 104, 214)), (.8, (206, 170, 244)), (1, (255, 236, 250))]) - col) * (lev * .92)[..., None]
    dust = smooth(.5, .72, f2) * smooth(12, 4, np.abs(band + 5 * (f - .5)))
    col = over(col, (62, 40, 150), dust * .6)
    s = stars(d, 82, .010, 420) + round_stars(d, 83, .3) + round_stars(d, 84, .15 + .6 * np.exp(-(band / 12) ** 2), 110, (.03, .09))
    col = over(col, (255, 255, 255), np.clip(s, 0, 1) * (elev > -6))
    col = sparkles(col, d, rand_pts(85, 90, el=(4, 88), r=(0.3, 1.0)), (214, 228, 255))
    return photo(col, d, "Night")


def hours(d, elev, az):
    """Eternal: a dark red sky wound like a watch, wheel in wheel round a point behind the stage"""
    g = dirv(0, 27)
    a, ph = polar(d, g)
    col = ramp(a, [(0, (255, 176, 96)), (9, (246, 110, 66)), (20, (206, 52, 52)), (38, (142, 22, 46)), (64, (84, 10, 40)), (100, (46, 6, 32)), (180, (24, 4, 24))])
    t = lattice(91)
    turn = ph + np.log(np.maximum(a, 2)) * 1.5                                        # clouds drawn into a spiral
    p = np.stack([np.cos(turn) * a / 16, np.sin(turn) * a / 16, a / 26], -1)
    f = fbm(p + 11, t, 5)
    lit = tones(np.clip((f - .48) * 4.6, 0, 1) * smooth(8, 20, a), 5, .4)
    col = col + (ramp(lit, [(0, (104, 12, 38)), (.35, (176, 34, 46)), (.7, (232, 84, 54)), (1, (255, 170, 96))]) - col) * (smooth(.46, .54, f) * smooth(8, 18, a) * .74)[..., None]
    gold, dim = np.array([255., 214, 130]), np.array([214., 120, 70])
    for r, w, n, tick, al in ((13, .5, 12, 1.6, .9), (24.5, .7, 60, 1.6, .85), (27.5, .35, 12, 4.2, .85), (43, .8, 48, 2.4, .6), (47, .3, 12, 5, .6), (70, 1.0, 72, 3, .42), (76, .4, 24, 6, .42),
                              (108, 1.2, 60, 5, .3)):
        c = gold if al > .7 else dim
        k = ph / math.tau * n
        near = np.abs(k - np.round(k)) * math.tau / n * np.degrees(np.sin(np.radians(a)))
        col = over(col, c, ((np.abs(a - r) < w / 2) | ((a > r) & (a < r + tick) & (near < w * .9))) * al)
        if r in (43, 70):                                                              # the teeth of the two great wheels
            col = over(col, c, ((np.abs(k - np.round(k)) < .24) & (a > r - tick * 1.4) & (a < r)) * al)
    s = stars(d, 92, .006, 380) + round_stars(d, 93, .25)
    col = over(col, (255, 226, 170), np.clip(s, 0, 1) * (a > 30) * .9)
    return screen(col, (255, 236, 200), np.exp(-(a / 3) ** 2) + .4 * np.exp(-a / 7))


def deep(d, elev, az):
    """Cosmic: nothing but space on every side, also under the feet"""
    f, g = wash(d, 102, 2.2, .75), wash(d + 5, 101, 2.7, .8)
    col = ramp(np.clip(.5 + .5 * d[..., 1], 0, 1), [(0, (30, 8, 62)), (.5, (24, 10, 70)), (1, (10, 10, 48))])
    a = post(np.clip((f - .40) * 2.5, 0, .999), 9)
    b = post(np.clip((g - .455) * 3.0, 0, .999), 8)
    col = col + (ramp(a, [(0, (60, 14, 110)), (.3, (128, 20, 160)), (.55, (206, 40, 184)), (.8, (250, 96, 206)), (1, (255, 200, 240))]) - col) * (np.clip(a * 1.5, 0, .95))[..., None]
    col = col + (ramp(b, [(0, (20, 40, 130)), (.45, (24, 100, 214)), (.75, (50, 176, 244)), (1, (170, 244, 255))]) - col) * (np.clip(b * 1.1, 0, .82))[..., None]
    col = over(col, (58, 10, 112), smooth(.54, .70, wash(d + 9, 106, 4.0, .9)) * .66)  # violet dust: a black one turns grey on the bright clouds
    col = screen(col, (255, 150, 226), .4 * smooth(.66, .84, f))                      # the hearts of the clouds shine
    s = stars(d, 103, .013, 430) + round_stars(d, 104, .3 + .4 * a) + round_stars(d, 107, .15 + .5 * a, 110, (.03, .09))
    col = screen(col, (255, 250, 255), np.clip(s, 0, 1))
    pts = rand_pts(105, 150, el=(-85, 85), r=(0.3, 1.3))
    return sparkles(col, d, pts, (222, 236, 255))


def hsv(h, s, v):
    h = (h % 1.0) * 6
    i = np.floor(h).astype(int) % 6
    f = h - np.floor(h)
    p, q, t = v * (1 - s), v * (1 - s * f), v * (1 - s * (1 - f))
    r = np.choose(i, [v, q, p, p, t, v])
    g = np.choose(i, [t, v, v, q, p, p])
    b = np.choose(i, [p, p, t, v, v, q])
    return np.stack([r, g, b], -1) * 255


def prism(d, elev, az):
    """Supreme: the inside of a cut diamond, every facet its own colour, white where the light comes in"""
    rng = np.random.default_rng(111)
    n = 150
    k = np.arange(n) + .5
    th, z = math.pi * (1 + 5 ** .5) * k, 1 - 2 * k / n
    pts = np.stack([np.cos(th) * np.sqrt(1 - z * z), z, np.sin(th) * np.sqrt(1 - z * z)], -1) + rng.normal(0, .07, (n, 3))
    pts /= np.linalg.norm(pts, axis=-1, keepdims=True)
    flat = d.reshape(-1, 3)
    best = np.zeros(len(flat), int)
    gap = np.zeros(len(flat))
    for i in range(0, len(flat), 1 << 17):
        dots = flat[i:i + (1 << 17)] @ pts.T
        top = np.argpartition(-dots, 1, axis=1)[:, :2]
        v = np.take_along_axis(dots, top, 1)
        first = np.where(v[:, 0] >= v[:, 1], 0, 1)
        best[i:i + len(v)] = top[np.arange(len(v)), first]
        gap[i:i + len(v)] = np.degrees(np.abs(np.arccos(np.clip(v[:, 0], -1, 1)) - np.arccos(np.clip(v[:, 1], -1, 1))))
    best, gap = best.reshape(d.shape[:-1]), gap.reshape(d.shape[:-1])
    c = pts[best]
    g = dirv(0, 20)
    a = ang(c, g)
    hue = np.arctan2(c[..., 0], -c[..., 2]) / math.tau + .10 * hash01(best, 3) + c[..., 1] * .18
    tilt = np.einsum("...k,...k", d, np.cross(c, [0.3, 0.9, 0.1]))                    # a slight gradient inside each facet
    val = np.clip(.70 + .16 * hash01(best, 5) - .16 * smooth(30, 120, a) + .16 * smooth(34, 8, a) + tilt * .7, .34, 1)
    sat = np.clip(.26 + .44 * smooth(8, 60, a) + .16 * hash01(best, 8) - .08, .12, .78)
    col = hsv(hue, sat, val)
    col = over(col, (255, 255, 255), (gap < .5) * .62)
    col = over(col, (255, 255, 255), (gap < 1.3) * .16)
    a2 = ang(d, g)
    col = over(col, (255, 255, 255), .85 * np.exp(-(a2 / 7) ** 2) + .4 * np.exp(-a2 / 14))
    col = rays(col, d, g, 26, (255, 255, 255), .26, .5, 4, 80, 9)
    return sparkles(col, d, rand_pts(112, 70, el=(-50, 85), r=(0.4, 1.6)), (255, 255, 255))


def void(d, elev, az):
    """Secret: what is behind the painted sky: black depth, dust of stars, the faint wires the world hangs on, a cold light
    along the edge of the plain"""
    col = ramp(elev, [(-90, (0, 4, 8)), (-20, (0, 16, 22)), (-3, (0, 74, 80)), (0, (12, 128, 126)), (3, (4, 78, 88)), (12, (4, 34, 48)), (30, (4, 14, 28)), (90, (2, 5, 14))])
    f = wash(d, 121, 1.9, .9) - .5 + .34 * (wash(d + 4, 125, 5.0, .9) - .5)
    f *= 1 - .8 * np.exp(-(ang(d, dirv(8, 17)) / 21) ** 2)                            # dark round the place where the eye opens
    lev = post(np.clip(f * 3.0, 0, .999), 9) * (.45 * smooth(-4, -30, elev) + smooth(2, 16, elev))  # fainter under the feet: a depth, not a floor
    col = col + (ramp(lev, [(0, (2, 20, 34)), (.35, (0, 84, 100)), (.7, (14, 168, 168)), (.9, (90, 232, 218)), (1, (190, 255, 244))]) - col) * np.clip(lev * 1.4, 0, .9)[..., None]
    for step in (15.0,):                                                               # the wires: meridians and parallels
        m = np.abs(((az + step / 2) % step) - step / 2) * np.cos(np.radians(elev))
        p = np.abs(((elev + step / 2) % step) - step / 2)
        wire = np.minimum(m, p)
        col = over(col, (80, 255, 236), (wire < .10) * .34 * (elev > 1))
        col = over(col, (150, 255, 244), ((np.hypot(m, p) < .55)) * .7 * (elev > 1))
    s = stars(d, 122, .012, 430) + round_stars(d, 123, .3)
    col = over(col, (226, 255, 252), np.clip(s, 0, 1) * (elev > 0) + .6 * np.clip(s, 0, 1) * (elev < -8))
    return sparkles(col, d, rand_pts(124, 60, el=(5, 85), r=(0.3, 1.0)), (190, 255, 246))


def zenith(d, elev, az):
    """Ascended: higher than any weather. A deep blue noon with stars in it, darkest where the pale pet stands; far below, the clouds"""
    col = ramp(elev, [(-90, (18, 36, 110)), (-14, (54, 98, 190)), (-5, (122, 178, 236)), (-2, (150, 206, 246)), (1, (84, 146, 226)), (6, (40, 88, 194)), (16, (22, 54, 160)), (34, (14, 32, 122)),
                      (60, (9, 18, 86)), (90, (6, 10, 60))])
    veil = tones(smooth(.46, .78, wash(d * (1, 2.8, 1), 181, 1.6, .9)), 6, .4) * smooth(10, 28, elev)     # ice so high that it is only a sheen
    col = screen(col, ramp(veil, [(0, (0, 0, 0)), (.5, (12, 48, 112)), (1, (66, 122, 196))]), .55)
    s = stars(d, 182, .010, 420) + round_stars(d, 183, .3) + round_stars(d, 184, .2, 110, (.03, .09))
    col = over(col, (240, 246, 255), np.clip(s, 0, 1) * smooth(9, 34, elev))
    col = sparkles(col, d, rand_pts(185, 70, el=(20, 86), r=(0.35, 1.3)), (226, 240, 255))
    return photo(col, d, "Morning", tone=[(0, (24, 44, 122)), (110, (58, 98, 186)), (170, (112, 160, 226)), (215, (186, 214, 248)), (255, (248, 251, 255))])


EMBER = [(0, (4, 2, 5)), (60, (26, 7, 10)), (110, (92, 20, 12)), (160, (196, 56, 14)), (205, (255, 132, 36)), (255, (255, 216, 124))]


def unlit(d, elev, az):
    """Primordial before the fire: nothing has been lit yet. Black clouds over black ground, told apart only by a breath of blue"""
    col = ramp(elev, [(-90, (3, 3, 6)), (-3, (9, 9, 15)), (0, (24, 26, 40)), (5, (14, 15, 26)), (30, (6, 6, 12)), (90, (3, 3, 7))])
    return photo(col, d, "Storm", el1=90, tone=[(0, (3, 3, 6)), (100, (10, 10, 17)), (180, (22, 24, 37)), (255, (44, 48, 68))])


def first_fire(d, elev, az):
    """Primordial, once it burns: the same clouds with the first light under them, and the first sparks that stayed up as stars"""
    g = dirv(0, -4)
    a = ang(d, g)
    near = np.exp(-(a / 62) ** 2)
    col = ramp(elev, [(-90, (10, 3, 5)), (-6, (74, 14, 8)), (-1, (232, 84, 22)), (1, (255, 128, 36)), (5, (196, 48, 18)), (14, (96, 18, 18)), (32, (36, 8, 18)), (90, (12, 4, 14))])
    lit = photo(col, d, "Storm", el1=90, tone=EMBER)
    dark = photo(col * .35, d, "Storm", el1=90, tone=[(0, (3, 2, 5)), (110, (18, 8, 13)), (190, (66, 20, 17)), (255, (150, 48, 22))])
    k = np.clip(near * smooth(46, 6, elev) + .22 * smooth(24, 2, elev), 0, 1)[..., None]                    # the light falls off to the sides and upward
    col = dark + (lit - dark) * k
    s = round_stars(d, 193, .34) + round_stars(d, 194, .22, 110, (.03, .1))
    col = over(col, (255, 206, 120), np.clip(s, 0, 1) * smooth(14, 40, elev))
    return sparkles(col, d, rand_pts(195, 80, el=(20, 86), r=(0.4, 1.5)), (255, 190, 96))


SKIES = {"Dawn": dawn, "Trails": trails, "Night": night, "Hours": hours, "Deep": deep, "Prism": prism, "Void": void, "Zenith": zenith, "Unlit": unlit, "FirstFire": first_fire}


# ------------------------------------------------------------------------------------------------------------- pictures

def grid(w, h):
    x, y = np.meshgrid((np.arange(w) + .5) / w * 2 - 1, 1 - (np.arange(h) + .5) / h * 2)
    return x, y


def rgba(col, a):
    return Image.fromarray(np.dstack([np.clip(col, 0, 255), np.clip(a, 0, 1) * 255]).astype(np.uint8), "RGBA")


def rose_glass(n):
    """the glass of the rose window (tools/art/reveal_worlds.py Rose is its stone, 270 studs; this square is 270 too)"""
    x, y = grid(n, n)
    r, th = np.hypot(x, y) * 135, np.arctan2(y, x)
    k = th * 12 / math.tau
    petal = np.floor(k).astype(int) % 12
    u = k - np.floor(k)
    hue = np.array([.11, .08, .58, .55, .92, .97, .11, .08, .58, .55, .92, .97])[petal]
    sat, val = np.full(r.shape, .62), np.full(r.shape, 1.0)
    inner = (r < 34)
    hue = np.where(inner, np.where((np.floor((k + .5)) % 2) == 0, .13, .60), hue)
    k2 = k + .5
    lobe = np.hypot((k2 - np.round(k2)) * math.tau / 12 * 98, r - 98)
    round_ = lobe < 17
    hue = np.where(round_, np.where(np.round(k2).astype(int) % 2 == 0, .13, .50), hue)
    sat = np.where(round_, .50, sat)
    sat = np.where(r < 13, .25, sat)
    hue = np.where(r < 13, .13, hue)
    mid = (r > 34) & (r < 78)
    sat = np.where(mid, .48, sat)
    pane = np.floor(r / 9) + petal * 40 + np.floor(u * 3) * 7 + round_ * 1000                # little panes, each a shade apart
    val = val * (.80 + .20 * hash01(pane, 4))
    sat = np.clip(sat + (hash01(pane, 6) - .5) * .26, .1, .85)
    col = hsv(hue + (hash01(pane, 9) - .5) * .03, sat, val)
    lead = (np.abs((r / 9) - np.round(r / 9)) < .045) | (np.abs(u * 3 - np.round(u * 3)) < .10 * 34 / np.maximum(r, 12))
    col = np.where((lead & (r < 118))[..., None], col * .45, col)
    glow = np.exp(-(r / 70) ** 2)
    col = col + (255 - col) * (glow * .55)[..., None]
    return rgba(col, (r < 120).astype(float))


def galaxy(n):
    """a spiral galaxy seen from above, two great arms and their dust"""
    x, y = grid(n, n)
    r, th = np.hypot(x, y), np.arctan2(y, x)
    t = lattice(131)
    ph = th - np.log(np.maximum(r, .02)) * 2.35
    arm = .5 + .5 * np.cos(2 * ph)
    arm2 = .5 + .5 * np.cos(2 * ph + 2.1)
    q = np.stack([x * 7, y * 7, r * 3], -1)
    f = fbm(q + 5, t, 5)
    f2 = fbm(np.stack([np.cos(ph) * r * 11, np.sin(ph) * r * 11, r * 6], -1) + 21, t, 4)
    dens = (arm ** 3 * .95 + arm2 ** 5 * .35) * (.35 + 1.1 * f) * np.clip(1.06 - r, 0, 1) ** .9 + np.exp(-(r / .17) ** 2) * 1.3 + np.exp(-(r / .42) ** 2) * .22
    dens = dens * np.where((f2 > .56) & (r > .1), .45, 1.0)
    lev = np.clip(dens, 0, 1.4)
    col = ramp(np.clip(r + .12 * (f - .5), 0, 1), [(0, (255, 250, 226)), (.14, (255, 226, 190)), (.28, (255, 150, 210)), (.5, (206, 92, 246)), (.75, (92, 130, 255)), (1, (70, 210, 255))])
    col = col + (255 - col) * np.clip((lev - .62) * 1.1, 0, 1)[..., None]
    rng = np.random.default_rng(132)
    s = np.zeros((n, n))
    for _ in range(2600):
        rr = rng.random() ** .7 * .97
        a = rng.choice([0, math.pi]) + math.log(max(rr, .02)) * 2.35 + rng.normal(0, .42)
        px, py = int((rr * math.cos(a) + 1) / 2 * n), int((1 - rr * math.sin(a)) / 2 * n)
        w = 1 if rng.random() < .8 else 2
        s[max(0, py - w + 1):py + w, max(0, px - w + 1):px + w] = rng.uniform(.6, 1)
    col = col + (255 - col) * s[..., None]
    a = np.clip(np.maximum(lev * 1.05, s * .95), 0, 1) * np.clip((1 - r) / .08, 0, 1)
    return rgba(col, a)


def aurora(w, h):
    """a curtain of light: top of the picture = its upper hem. Fine upright rays, a bright lower edge, tiling left to right.
    It is saved lying on its side, the lower edge to the right: a Beam runs a picture's height along its own length"""
    x = (np.arange(w) + .5) / w
    y = (np.arange(h) + .5) / h                                                             # 0 top .. 1 bottom
    rng = np.random.default_rng(141)
    ray = np.zeros(w)
    for k in range(3, 46):
        ray += math.cos(rng.uniform(0, 7)) * np.cos(math.tau * k * x + rng.uniform(0, 7)) / k ** .62
    ray = (ray - ray.min()) / np.ptp(ray)
    ray = np.floor(ray * 7) / 7
    fold = .80 + .10 * np.sin(math.tau * x) + .05 * np.sin(math.tau * 3 * x + 1)            # where the lower hem runs
    Y, F, Rr = y[:, None], fold[None, :], ray[None, :]
    reach = .30 + .55 * Rr
    up = np.clip((F - Y) / reach, 0, 1)                                                     # 0 at the hem .. 1 where the ray dies
    a = np.where(Y < F, (1 - up) ** 1.5 * (.35 + .75 * Rr), np.clip(1 - (Y - F) / .06, 0, 1) * (.5 + .5 * Rr))
    col = ramp(up, [(0, (206, 255, 222)), (.10, (104, 255, 172)), (.38, (34, 226, 166)), (.66, (104, 104, 255)), (1, (214, 78, 255))])
    return rgba(col, a)


def cracks(n):
    """the first blow on the sky: a star of cracks in glass, from the middle out"""
    S = 2
    im = Image.new("L", (n * S, n * S), 0)
    dr = ImageDraw.Draw(im)
    rng = np.random.default_rng(151)
    c = n * S / 2
    arms = []
    for i in range(15):
        a = math.tau * (i + rng.uniform(-.25, .25)) / 15
        pts, r = [(c, c)], 0
        reach = c * rng.uniform(.62, .98)
        while r < reach:
            r += rng.uniform(.05, .13) * c
            a += rng.normal(0, .07)
            pts.append((c + r * math.cos(a), c + r * math.sin(a)))
        arms.append((a, pts))
        for j, (p, q) in enumerate(zip(pts, pts[1:])):
            dr.line([p, q], fill=255, width=max(2, int(9 * S * (1 - j / len(pts)) ** 1.3)))
        for j in range(2, len(pts) - 1):
            if rng.random() < .5:
                b = a + rng.choice([-1, 1]) * rng.uniform(.5, 1.0)
                L = rng.uniform(.05, .16) * c
                dr.line([pts[j], (pts[j][0] + L * math.cos(b), pts[j][1] + L * math.sin(b))], fill=210, width=2 * S)
    for ring in (.10, .19, .31, .46):                                                       # broken rings between the arms
        for i in range(15):
            if rng.random() < .72:
                p, q = arms[i][1], arms[(i + 1) % 15][1]
                k = ring * c
                f = lambda P: min(P, key=lambda v: abs(math.hypot(v[0] - c, v[1] - c) - k))
                dr.line([f(p), f(q)], fill=230, width=int(3 * S))
    dr.ellipse([c - 16 * S, c - 16 * S, c + 16 * S, c + 16 * S], fill=255)
    core = np.asarray(im.resize((n, n), Image.LANCZOS), float) / 255
    halo = np.asarray(im.filter(ImageFilter.GaussianBlur(9 * S)).resize((n, n), Image.LANCZOS), float) / 255
    a = np.clip(core + halo * .8, 0, 1)
    col = np.dstack([150 + 105 * core, 246 + 9 * core, 238 + 17 * core])
    return rgba(col, a)


SIGN = 500                                                                                   # studs across the sun sign (Divine.luau's SIGN)


def sun_sign(n):
    """the sun the chariot of Divine draws on the plain, top = where it starts, run clockwise: the ruts of its two wheels burn, flames
    whipped back from the way it runs, the shoes of the four horses are stamped in between, and rays stand round it"""
    c = n // 2                                                                              # one cell is two pixels, about a stud
    x, y = grid(c, c)
    x, y = x * SIGN / 2, y * SIGN / 2
    r, a = np.hypot(x, y), np.arctan2(x, y) % math.tau                                      # a: clockwise from the top
    col, al = np.zeros((c, c, 3)), np.zeros((c, c))

    def lay(where, color, alpha=1.0):
        col[where] = color
        al[where] = np.maximum(al[where], alpha)

    def tongues(r0, out, count, high, color, seed, lean):
        d = (r - r0) * out
        k = (a + lean * d / r0) * count / math.tau
        i = np.floor(k).astype(int) % count
        u = k - np.floor(k) - .5
        tall = high * (.45 + .55 * hash01(i, seed))
        t = np.clip(d / tall, 0, 1)
        bend = .16 * np.sin(t * 5 + hash01(i, seed + 1) * 6) * t
        lay((d >= -1) & (d < tall) & (np.abs(u - bend) < .56 * (1 - t) ** .75), color)

    reds = [(150, 20, 22), (214, 50, 20), (250, 112, 26), (255, 172, 50), (255, 222, 116)]
    for i in range(12):                                                                     # rays: a straight blade, then one that waves
        mid = math.tau * (i + .5) / 12
        off = (a - mid + math.pi) % math.tau - math.pi
        for grow, color in ((1.0, reds[1]), (.72, reds[2]), (.46, reds[3]), (.22, reds[4])):
            far = 184 + (60 if i % 2 else 50) * (.55 + .45 * grow)
            t = np.clip((r - 184) / (far - 184), 0, 1)
            sway = 0 if i % 2 else 5.5 * np.sin(t * 7.2) * t ** .5
            lay((r > 182) & (r < far) & (np.abs(off * r - sway) < 15 * grow * (1 - t) ** (.9 if i % 2 else .62)), color)
    for r0, out, high in ((184, 1, 24), (92, -1, 22)):
        for j, (color, count) in enumerate(zip(reds, (46, 54, 62, 74, 88))):
            tongues(r0, out, count if out > 0 else count // 2 + 6, high * (1 - .18 * j), color, 40 + j + r0, 1.5)
            tongues(r0, -out, count if out > 0 else count // 2 + 6, high * .36 * (1 - .18 * j), color, 60 + j + r0, 1.5)
    for r0 in (92, 184):                                                                    # the rut itself, with the marks of the tread
        lay(np.abs(r - r0) < 5, reds[3])
        lay(np.abs(r - r0) < 3, (255, 246, 208))
        tread = (a * r0 / 9) % 1 < .3
        lay((np.abs(r - r0) < 5) & (np.abs(r - r0) >= 2) & tread, reds[2])
    for j, lane in enumerate((113.6, 129.6, 146.4, 162.4)):                                 # four horses, a shoe every 15 studs
        count = int(math.tau * lane / 15)
        k = a * count / math.tau + (.5 if j % 2 else 0) + .25 * (j // 2)
        along, over = (k - np.floor(k) - .5) * 15, r - lane
        shoe = np.hypot(along, over)
        lay((np.abs(shoe - 3.6) < 1.5) & ~((along < -.5) & (np.abs(over) < 2.2)), reds[2])
        lay((np.abs(shoe - 3.6) < .8) & ~((along < -.5) & (np.abs(over) < 2.4)), reds[4])
    im = rgba(col, al).resize((n, n), Image.NEAREST)
    glow = np.asarray(im.filter(ImageFilter.GaussianBlur(9)), float)                        # a breath of light round every flame
    px = np.asarray(im, float)
    lit = px[..., 3:] / 255
    halo = np.clip(glow[..., 3] * .42, 0, 255)
    return rgba(px[..., :3] * lit + np.array([255, 96, 24]) * (1 - lit), np.maximum(px[..., 3], halo) / 255)


def fire_floor(n):
    """Divine: the floor of the borrowed sky "Solar", for the one shot that looks straight down: arms of burning cloud (blocks:
    tools/art/sky_clouds.py SolarFloor) wind round the plain. Painted the way the engine shows a Dn face (see main); its edges are
    that sky's own"""
    c = (np.arange(n) + .5) / n * 2 - 1
    u, v = np.meshgrid(c, c)
    x, z = v, -u                                                                       # studs on a plane one stud below the eye
    r, th = np.hypot(x, z), np.arctan2(z, x)
    col = ramp(r, [(0, (255, 214, 120)), (.4, (236, 128, 44)), (.75, (176, 62, 34)), (1.1, (140, 42, 34)), (1.5, (128, 38, 34))])
    k = (th - 1.9 * np.log(r + .02)) / math.tau * 5                                    # 5 arms; the same winding as the cloud above
    streak = fbm(np.stack([r * 9, (k - np.floor(k)) * 14, np.floor(k) % 5], -1), lattice(81), 3)
    col = over(col, (255, 150, 56), (streak > .56) * .5)
    arms = np.asarray(Image.open(section_sky.RAW / "CloudsSolarFloor.webp").convert("RGBA").resize((n, n), Image.LANCZOS), float)
    col = col + (arms[..., :3] - col) * arms[..., 3:] / 255
    own = section_sky.paint("Solar", np.stack([x, -np.ones(x.shape), z], -1) / np.sqrt(x * x + z * z + 1)[..., None])
    a = smooth(.8, 1, np.maximum(np.abs(x), np.abs(z)))[..., None]
    return Image.fromarray(np.clip(col * (1 - a) + own * a, 0, 255).astype(np.uint8))


def storm_pane(side, n):
    """one half of the sky that breaks: the storm in the films' own block clouds (tools/art/sky_clouds.py StormPane), side L azimuth
    -118..26, side R -26..118, elevation -9..78 up. The eye of the storm is full of stars, so that no pane is a plain colour. The lowest
    rows hold the colour of the panes' broken edge (v below 0.02) and eight colours for their backs (0.02 to 0.04), as reveal_worlds.py
    Secret expects"""
    lo, h = -118 if side == "L" else -26, round(n * .96)
    az, el = np.radians(lo + 144 * (np.arange(n) + .5) / n)[None, :], np.radians(78 - 87 * (np.arange(h) + .5) / h)[:, None]
    d = np.stack(np.broadcast_arrays(np.sin(az) * np.cos(el), np.sin(el), -np.cos(az) * np.cos(el)), -1)
    e = np.degrees(el) + 0 * az
    col = ramp(e, [(-9, (52, 170, 220)), (12, (30, 116, 200)), (28, (18, 62, 158)), (46, (12, 28, 108)), (78, (8, 10, 58))])
    col = screen(col, (120, 200, 255), .5 * np.exp(-(ang(d, dirv(14, 34)) / 30) ** 2))
    rng = np.random.default_rng(5)
    for a, up, r in zip(rng.uniform(-118, 118, 260), rng.uniform(4, 70, 260), .18 + .8 * rng.random(260) ** 6):
        if lo - 2 < a < lo + 146:
            col = over(col, (220, 246, 255), np.clip(1.2 - ang(d, dirv(a, up)) / r, 0, 1))
    clouds = Image.open(ROOT / "assets" / "sky_events" / "raw" / "CloudsStormPane.webp").convert("RGBA")
    x = (lo + 118) / 236 * clouds.width
    clouds = np.asarray(clouds.resize((n, h), Image.LANCZOS, box=(x, 0, x + 144 / 236 * clouds.width, clouds.height)), float)
    im = np.clip(over(col, clouds[..., :3], clouds[..., 3] / 255), 0, 255).astype(np.uint8)
    out = np.empty((n, n, 3), np.uint8)
    out[:h] = im
    v = 1 - (np.arange(n) + .5) / n
    out[v < .042] = im[-1]
    backs = np.array([(30, 62, 84), (44, 88, 108), (60, 112, 130), (36, 72, 96), (70, 176, 176), (112, 226, 220), (34, 96, 108), (214, 255, 250)], np.uint8)
    out[v < .04] = backs[np.arange(n) * 8 // n]
    out[v < .02] = (190, 255, 246)
    return Image.fromarray(out)


# the edges: a strip of each world that grows out of the film's own black bars (RareWorldKit's Set.Edge). 256 x 48 cells, tiling
# left to right, right side up for the lower bar; the lowest BASE rows lie on the bar itself, the others over the picture
EW, EH, BASE = 256, 48, 13


def strip(paint, soft=False, S=6):
    """paint(poly) with poly(points in cells, colour) on a wrapped canvas; hard cells unless soft"""
    im = Image.new("RGBA", (EW * S, EH * S), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)

    def poly(pts, col):
        for dx in (-EW, 0, EW):
            q = [((x + dx) * S, y * S) for x, y in pts]
            if max(x for x, _ in q) > 0 and min(x for x, _ in q) < EW * S:
                dr.polygon(q, fill=(*col, 255) if len(col) == 3 else col)
    paint(poly)
    im = im.resize((EW, EH), Image.BOX)
    if not soft:
        a = np.asarray(im).copy()
        on = a[..., 3] > 120
        a[..., :3] = np.where(on[..., None], np.clip(a[..., :3], 0, 255), 0)
        a[..., 3] = np.where(on, 255, 0)
        im = Image.fromarray(a)
    return im.resize((EW * 4, EH * 4), Image.NEAREST)


def blade(x, y, length, wide, lean, n=22):
    """a flight feather: its left and its right vane, from the root (x, y) up to its round tip, which leans by `lean` cells"""
    mid, left, right = [], [], []
    for i in range(n + 1):
        t = i / n
        w = wide / 2 * (math.sqrt(max(0, 1 - ((t - .76) / .24) ** 2)) if t > .76 else .72 + .28 * t / .76)
        cx, cy = x + lean * t ** 1.5, y - length * t
        mid.append((cx - wide * .08, cy)); left.append((cx - w, cy)); right.append((cx + w, cy))
    return left + mid[::-1], mid + right[::-1]


def edge_sacred():
    rng = np.random.default_rng(161)

    def paint(poly):
        for n, length, wide, lean, y, light, dark, line in ((9, 47, 27, 22, EH + 4, (255, 253, 255), (208, 200, 232), (150, 140, 190)), (16, 19, 18, 7, EH + 1, (255, 232, 172), (230, 178, 88), (178, 120, 50))):
            for i in range(n):                                                                  # each lies on the one to its left, only the tips stand free
                x, k = (i + .5) * EW / n, 1 + rng.uniform(-.09, .05)
                h = length * k
                a, b = blade(x, y, h + 1.3, wide + 2.4, lean)
                poly(a, line); poly(b, line)
                a, b = blade(x, y, h, wide, lean)
                poly(a, light); poly(b, dark)
                if n == 9:
                    at = lambda t: (x + lean * t ** 1.5, y - h * t)
                    for t in (.46, .56, .66, .76, .86):                                         # barbs, and one split in each vane
                        cx, cy = at(t)
                        w = 2.2 if t == .66 else .8
                        poly([(cx + wide * .02, cy + 1.6), (cx + wide * .52, cy - 3.4), (cx + wide * .52, cy - 3.4 + w), (cx + wide * .02, cy + 1.6 + w)], line if w > 1 else (182, 172, 214))
                        poly([(cx - wide * .14, cy + 1.6), (cx - wide * .52, cy - 1.8), (cx - wide * .52, cy - 1.8 + w * .6), (cx - wide * .14, cy + 1.6 + w * .6)], (222, 214, 240))
                    pts = [at(t / 10) for t in range(1, 10)]
                    poly([(px - 2.9, py) for px, py in pts] + [(px - 1.5, py) for px, py in pts[::-1]], (240, 186, 92))
    return strip(paint)


def edge_divine():
    rng = np.random.default_rng(162)

    def paint(poly):
        for n, high, wide, col in ((9, 47, 30, (142, 18, 24)), (11, 41, 25, (206, 44, 20)), (13, 33, 21, (248, 104, 24)), (15, 25, 18, (255, 168, 48)), (18, 17, 15, (255, 220, 112)), (21, 9, 13, (255, 248, 214))):
            poly([(-2, EH - high * .24), (EW + 2, EH - high * .24), (EW + 2, EH + 2), (-2, EH + 2)], col)
            for i in range(n):
                x, h, w = (i + rng.uniform(.25, .75)) * EW / n, high * rng.uniform(.5, 1), wide * rng.uniform(.85, 1.15)
                s, f = rng.uniform(3, 6.5), rng.uniform(-.5, .5)
                l, r = [], []
                for j in range(19):                                                              # a tongue: full at the hip, whipped over at the tip
                    t = j / 18
                    cx = x + s * (math.sin(t * 4.4 + f) * t + 1.1 * t ** 3)
                    hw = w / 2 * (1 - t) ** .8 * (.8 + .45 * math.sin(math.pi * min(1, t * 1.6)))
                    l.append((cx - hw, EH + 1 - h * t)); r.append((cx + hw, EH + 1 - h * t))
                poly(l + r[::-1], col)
        for i in range(14):
            x, y, q = rng.uniform(0, EW), rng.uniform(2, 22), rng.uniform(.7, 1.4)
            poly([(x - q, y), (x, y - q * 1.8), (x + q, y), (x, y + q * 1.8)], (255, 206, 96))
    return strip(paint)


def edge_celestial():
    rng = np.random.default_rng(163)
    x = (np.arange(EW) + .5) / EW
    y = (np.arange(EH) + .5)
    ray = sum(math.cos(rng.uniform(0, 7)) * np.cos(math.tau * k * x + rng.uniform(0, 7)) / k ** .55 for k in range(2, 30))
    ray = np.floor((ray - ray.min()) / np.ptp(ray) * 8) / 8
    top = EH - BASE - (6 + 29 * ray)                                                         # where each ray of light ends
    u = np.clip((EH - BASE - y[:, None]) / (EH - BASE - top[None, :]), 0, 1)
    a = np.where(y[:, None] < EH - BASE, (1 - u) ** 1.1 * (.45 + .55 * ray[None, :]), 0)
    col = ramp(u, [(0, (214, 255, 246)), (.16, (120, 250, 220)), (.5, (84, 176, 255)), (1, (190, 110, 255))])
    light = np.asarray(rgba(col, a)).copy()
    light[EH - BASE - 1, :] = (232, 255, 252, 255)                                             # the hem lies on the bar like a horizon

    def paint(poly):
        disc = lambda cx, cy, r, n=48: [(cx + r * math.cos(math.tau * i / n), cy + r * math.sin(math.tau * i / n)) for i in range(n)]
        n, r, cy = 6, 10.5, EH - BASE - 4.5
        for i in range(n):                                                                     # the moon through its month, half risen over the hem
            cx, f = (i + .5) * EW / n, (i + .5) / n
            poly(disc(cx, cy, r + 1.3), (150, 236, 255))
            poly(disc(cx, cy, r), (40, 52, 128))
            side, k = (1 if f < .5 else -1), math.cos(math.tau * f)                            # which half is lit and how far the shadow's edge has come
            limb = [(cx + side * r * math.sin(math.pi * j / 24), cy - r * math.cos(math.pi * j / 24)) for j in range(25)]
            edge = [(cx + side * k * r * math.sin(math.pi * j / 24), cy - r * math.cos(math.pi * j / 24)) for j in range(25)]
            poly(limb + edge[::-1], (244, 246, 255))
            lit = lambda dx, dy: dx * side > side * k * side * math.sqrt(max(0, r * r - dy * dy)) + 1
            for dx, dy, q in ((-4, -3.5, 2.3), (3.8, 2.4, 2.7), (5.4, -4.2, 1.6), (-2.6, 5, 1.7), (-7, 1.6, 1.3)):
                poly(disc(cx + dx, cy + dy, q, 16), (190, 200, 238) if lit(dx, dy) else (30, 40, 106))
        for i in range(34):
            cx, cy2, q = rng.uniform(0, EW), EH - rng.uniform(1.5, BASE - 2), rng.choice([.55, .75, 1.3])
            if min(abs((cx - (j + .5) * EW / n + EW / 2) % EW - EW / 2) for j in range(n)) > 12.5:
                poly([(cx, cy2 - q * 1.7), (cx + q * .4, cy2 - q * .4), (cx + q * 1.7, cy2), (cx + q * .4, cy2 + q * .4), (cx, cy2 + q * 1.7), (cx - q * .4, cy2 + q * .4), (cx - q * 1.7, cy2), (cx - q * .4, cy2 - q * .4)],
                     [(255, 255, 255), (255, 190, 226), (150, 246, 236)][i % 3])
    im = strip(paint)
    return Image.alpha_composite(Image.fromarray(light).resize(im.size, Image.NEAREST), im)


def edge_eternal():
    def paint(poly):
        y = EH - BASE - 2
        box = lambda x0, y0, x1, y1, c: poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], c)
        for i in range(8):
            x = i * 32
            poly([(x + 3, y + 1), (x + 8.5, 6), (x + 21.5, 6), (x + 27, y + 1)], (110, 52, 26))
            poly([(x + 4.4, y + 1), (x + 9.4, 7.4), (x + 20.6, 7.4), (x + 25.6, y + 1)], (206, 122, 48))
            poly([(x + 4.4, y + 1), (x + 9.4, 7.4), (x + 12, 7.4), (x + 8.4, y + 1)], (255, 208, 118))
            poly([(x + 20.8, y + 1), (x + 18.4, 7.4), (x + 20.6, 7.4), (x + 25.6, y + 1)], (150, 78, 34))
            box(x + 9.4, 7.4, x + 20.6, 9.6, (255, 226, 150))
            poly([(x + 13, y - 3), (x + 14, 14), (x + 16, 14), (x + 17, y - 3)], (128, 62, 28))   # a slot through the tooth
        box(-1, y, EW + 1, y + 1.4, (255, 214, 128))
        box(-1, y + 1.4, EW + 1, EH + 1, (168, 92, 40))
        box(-1, EH - 3.4, EW + 1, EH + 1, (104, 50, 26))
        for i in range(64):                                                                     # a minute scale, every eighth line long
            box(i * 4 + .4, y + 3.2, i * 4 + (2 if i % 8 == 0 else 1.5), y + (9.6 if i % 8 == 0 else 6.4), (255, 224, 150) if i % 8 == 0 else (84, 38, 22))
    return strip(paint)


def edge_cosmic():
    rng = np.random.default_rng(168)

    def paint(poly):
        def rock(cx, cy, r, turn):
            ks = [rng.uniform(.78, 1.12) for _ in range(9)]
            for k, d, c in ((1.1, 0, (30, 18, 66)), (1, 0, (74, 56, 128)), (.78, .17, (122, 100, 190)), (.44, .34, (190, 170, 240))):          # lit from the upper left, on four flat tones
                poly([(cx - r * d + r * k * ks[i] * math.cos(math.tau * i / 9 + turn), cy - r * d + r * k * ks[i] * math.sin(math.tau * i / 9 + turn)) for i in range(9)], c)
            for _ in range(int(r / 3.2)):                                                       # craters
                a, q = rng.uniform(0, math.tau), r * rng.uniform(.13, .2)
                x, y = cx + r * .5 * math.cos(a), cy + r * .5 * math.sin(a)
                poly([(x + q * math.cos(math.tau * i / 8), y + q * math.sin(math.tau * i / 8)) for i in range(8)], (58, 42, 106))
        star = lambda x, y, q, c: poly([(x, y - q * 1.8), (x + q * .4, y - q * .4), (x + q * 1.8, y), (x + q * .4, y + q * .4), (x, y + q * 1.8), (x - q * .4, y + q * .4), (x - q * 1.8, y), (x - q * .4, y - q * .4)], c)
        for i in range(30):
            star(rng.uniform(0, EW), rng.uniform(2, EH - 4), rng.choice([.6, .8, 1.6]), [(255, 244, 255), (255, 150, 236), (140, 210, 255)][i % 3])
        n = 9
        for i in range(n):                                                                      # big ones wedged in the bar, small ones that have let go above them
            x, big = (i + rng.uniform(.25, .75)) * EW / n, i % 3 != 1
            r = rng.uniform(9, 12.5) if big else rng.uniform(5.5, 7.5)
            rock(x, EH - BASE + (r * .12 if big else -r * .6), r, rng.uniform(0, 1))
            rock(x + rng.uniform(8, 15), EH - BASE - rng.uniform(17, 26), rng.uniform(1.8, 4.2), rng.uniform(0, 1))
            if big:
                rock(x - rng.uniform(5, 10), EH - BASE - rng.uniform(20, 28), rng.uniform(1.4, 2.6), 0)
    return strip(paint)


def edge_supreme():
    rng = np.random.default_rng(169)
    hue = [(255, 64, 96), (255, 150, 40), (255, 224, 40), (74, 226, 96), (40, 226, 236), (56, 136, 255), (150, 90, 255), (255, 84, 214)]
    mix = lambda c, d, u: tuple(int(a + (b - a) * u) for a, b in zip(c, d))

    def paint(poly):
        def crystal(x, h, w, lean, c, dim):
            """a cut stone: light, middle and dark side, the point off its middle, a bright cut round the shoulder"""
            top, tip = .66, rng.uniform(-.16, .16)
            p = lambda dx, u: (x + w * dx + lean * u, EH + 2 - h * u)
            tone = lambda q: mix(q, (24, 12, 70), dim)
            poly([p(-.56, 0), p(-.56, top + .02), p(tip, 1.05), p(.56, top + .1), p(.56, 0)], tone(mix(c, (20, 0, 60), .72)))
            poly([p(-.5, 0), p(-.5, top), p(-.1, top - .1), p(-.1, 0)], tone(mix(c, (255, 255, 255), .5)))
            poly([p(-.1, 0), p(-.1, top - .1), p(.26, top - .04), p(.26, 0)], tone(c))
            poly([p(.26, 0), p(.26, top - .04), p(.5, top + .08), p(.5, 0)], tone(mix(c, (40, 0, 90), .5)))
            poly([p(-.5, top), p(tip, 1), p(-.1, top - .1)], tone(mix(c, (255, 255, 255), .78)))
            poly([p(-.1, top - .1), p(tip, 1), p(.26, top - .04)], tone(mix(c, (255, 255, 255), .28)))
            poly([p(.26, top - .04), p(tip, 1), p(.5, top + .08)], tone(mix(c, (40, 0, 90), .25)))
            if not dim:
                poly([p(-.4, top * .3), p(-.4, top * .82), p(-.3, top * .78), p(-.3, top * .3)], (255, 255, 255))
        for k in range(8):                                                                      # one cluster a colour: a tall stone, two that lean away from it
            c, x = hue[k], (k + .5) * EW / 8
            crystal(x - 13 + rng.uniform(-2, 2), rng.uniform(26, 33), 13, -7, mix(c, hue[(k - 1) % 8], .45), .34)
            crystal(x + 13 + rng.uniform(-2, 2), rng.uniform(24, 32), 12, 7, mix(c, hue[(k + 1) % 8], .45), .34)
            crystal(x + rng.uniform(-3, 3), rng.uniform(38, 46) if k % 2 else rng.uniform(29, 36), rng.uniform(18, 22), rng.uniform(-4, 4), c, 0)
            crystal(x + rng.choice([-1, 1]) * 11, rng.uniform(17, 22), 11, rng.uniform(-5, 5), mix(c, (255, 255, 255), .2), 0)
    return strip(paint)


def edge_secret():
    rng = np.random.default_rng(172)

    def paint(poly):
        # what stays of a broken pane: wide splinters, one side steep and one side long, bare frame between some of them
        cuts = [(0, 30, .22, 34), (30, 18, .7, 11), (52, 44, .8, 27), (96, 16, .4, 7), (118, 34, .16, 36), (152, 22, .62, 14), (178, 26, .3, 22), (208, 40, .74, 31)]
        base = EH - BASE + 3
        poly([(-9, base - 1.4), (EW + 9, base - 1.4), (EW + 9, EH + 1), (-9, EH + 1)], (112, 226, 218))
        for x, w, k, h in cuts:
            poly([(x - 1.2, base), (x + w * k, base - h - 3), (x + w + 1.2, base)], (168, 255, 244))
        poly([(-9, base), (EW + 9, base), (EW + 9, EH + 1), (-9, EH + 1)], (6, 14, 20))
        for x, w, k, h in cuts:
            tip = (x + w * k, base - h)
            poly([(x, base + 1), tip, (x + w, base + 1)], (8, 26, 34))
            long = 1 if k < .5 else -1                                                          # light caught along the long side, in the thick of the glass
            foot = x + (w if long > 0 else 0)
            at = lambda u, v: (tip[0] + (foot - tip[0]) * u - long * w * v, tip[1] + (base - tip[1]) * u + 1)
            poly([tip, at(.95, 0), at(.95, .2), at(.3, .1)], (24, 104, 114))
            poly([at(.18, .1), at(.82, .3), at(.82, .36), at(.2, .14)], (92, 214, 212))
            if h > 20:
                poly([at(.4, .3), at(.9, .52), at(.9, .56), at(.42, .33)], (40, 146, 152))
        for x, w, k, h in cuts:                                                                 # cracks run on into the bar
            for dx, dy in ((rng.uniform(-9, 9), rng.uniform(5, 9)), (rng.uniform(-14, 14), rng.uniform(3, 6))):
                x0 = x + w * rng.uniform(.1, .9)
                poly([(x0 - .7, base), (x0 + .7, base), (x0 + dx, base + dy)], (70, 180, 178))
    return strip(paint)


def edge_ascended():
    rng = np.random.default_rng(181)
    tones4 = ((255, 255, 255), (222, 234, 254), (166, 192, 240), (98, 130, 208))

    def paint(poly):
        def block(x0, y0, x1, y1, c, cut=2.2):
            poly([(x0 + cut, y0), (x1 - cut, y0), (x1, y0 + cut), (x1, y1), (x0, y1), (x0, y0 + cut)], c)
        poly([(-2, EH - BASE + 1), (EW + 2, EH - BASE + 1), (EW + 2, EH + 1), (-2, EH + 1)], tones4[2])
        for i in range(4):                                                                      # a stair goes up behind the clouds, step by step, four times round
            for s in range(6):
                x, y = i * 64 + s * 8.6 + 4, EH - BASE - 3 - s * 5.2
                block(x - 1, y - 4, x + 13, y + 3, (52, 84, 176), .8)
                block(x, y - 3, x + 12, y + 2, (150, 182, 238), .6)
                block(x, y - 3, x + 12, y - .4, (255, 255, 255), .6)
                block(x + 1.5, y + 2, x + 10.5, y + 3, (120, 220, 255), .2)
        for lane, (n, r, y, k) in enumerate(((19, 8.6, EH - 14, 1), (15, 12, EH - 5, 0))):       # block clouds at its foot, lit from above
            for i in range(n):
                x, w = (i + rng.uniform(.3, .7)) * EW / n, r * rng.uniform(.8, 1.25)
                top = y - w * rng.uniform(.4, 1)
                block(x - w - 1, top - 1, x + w + 1, EH + 2, tones4[3], 3)
                block(x - w, top, x + w, EH + 2, tones4[1 + k], 2.6)
                block(x - w * .82, top, x + w * .5, top + w * .62, tones4[k], 2)
                block(x + w * .6, top + w * .45, x + w, top + w * 1.2, tones4[2 + k], 1)
    return strip(paint)


def edge_primordial():
    rng = np.random.default_rng(191)

    def paint(poly):
        poly([(-2, EH - BASE + 2), (EW + 2, EH - BASE + 2), (EW + 2, EH + 1), (-2, EH + 1)], (20, 12, 14))
        cols, x = [], 0
        while x < EW - 5:
            w = min(rng.uniform(9, 15), EW - x)
            cols.append((x, w))
            x += w
        high = [10 + 24 * abs(math.sin(i * 1.13 + .5)) * rng.uniform(.75, 1.1) for i in range(len(cols))]
        for (x, w), h in zip(cols, high):                                                       # six-sided columns of black stone: three faces and a cut top each
            y = EH - BASE - h
            poly([(x, y + 2), (x + w * .28, y), (x + w * .74, y), (x + w, y + 2), (x + w, EH + 1), (x, EH + 1)], (7, 5, 8))
            poly([(x + .7, y + 3.4), (x + w * .28, y + 4.6), (x + w * .28, EH + 1), (x + .7, EH + 1)], (66, 42, 42))
            poly([(x + w * .28, y + 4.6), (x + w * .72, y + 4.6), (x + w * .72, EH + 1), (x + w * .28, EH + 1)], (40, 27, 31))
            poly([(x + w * .72, y + 4.6), (x + w - .7, y + 3.4), (x + w - .7, EH + 1), (x + w * .72, EH + 1)], (21, 14, 18))
            poly([(x + .7, y + 3), (x + w * .3, y + 1), (x + w * .72, y + 1), (x + w - .7, y + 3), (x + w * .72, y + 4.6), (x + w * .28, y + 4.6)], (104, 66, 58))
        for (x, w), h in zip(cols, high):                                                       # the fire stands in the seams between them, brightest at the foot
            y = EH - BASE - h * .62
            for wide, up, c in ((2.6, 0, (190, 40, 12)), (1.7, .16, (255, 122, 28)), (.8, .4, (255, 226, 140))):
                top = y + (EH - y) * up
                poly([(x - wide * .3, top), (x + wide * .3, top + 3), (x + wide / 2, EH + 1), (x - wide / 2, EH + 1)], c)
        for i in range(26):
            cx, cy, q = rng.uniform(0, EW), rng.uniform(1, 26), rng.choice([.6, .8, 1.3])
            poly([(cx - q, cy), (cx, cy - q), (cx + q, cy), (cx, cy + q)], [(255, 150, 48), (255, 214, 120), (226, 70, 20)][i % 3])
    return strip(paint)


PICTURES = {"RoseGlass": lambda: rose_glass(1024), "Galaxy": lambda: galaxy(1024), "Aurora": lambda: aurora(1024, 512).transpose(Image.ROTATE_90), "Cracks": lambda: cracks(1024),
            "StormPaneL": lambda: storm_pane("L", 1024), "StormPaneR": lambda: storm_pane("R", 1024), "Solar_Dn": lambda: fire_floor(1024), "SunSign": lambda: sun_sign(1024), "EdgeSacred": edge_sacred, "EdgeDivine": edge_divine, "EdgeCelestial": edge_celestial, "EdgeEternal": edge_eternal,
            "EdgeCosmic": edge_cosmic, "EdgeSupreme": edge_supreme, "EdgeSecret": edge_secret,
            "EdgeAscended": edge_ascended, "EdgePrimordial": edge_primordial}


def main():
    size = int(sys.argv[sys.argv.index("--size") + 1]) if "--size" in sys.argv else 1024
    names = [a for a in sys.argv[1:] if a in SKIES or a in PICTURES] or [*SKIES, *PICTURES]
    OUT.mkdir(parents=True, exist_ok=True)
    QA.mkdir(parents=True, exist_ok=True)
    for name in names:
        if name in PICTURES:
            im = PICTURES[name]()
            im.save(OUT / f"{name}.png", optimize=True)
            if im.mode == "RGBA":
                im = Image.alpha_composite(Image.new("RGBA", im.size, (28, 30, 46, 255)), im)
            im.convert("RGB").resize((im.width * 512 // im.height, 512)).save(QA / f"pic_{name}.jpg", quality=88)
            print(name, im.size, flush=True)
            continue
        cube = []
        for f in FACES:
            d = face_dirs(f, size)
            elev, az = np.degrees(np.arcsin(np.clip(d[..., 1], -1, 1))), np.degrees(np.arctan2(d[..., 0], -d[..., 2]))
            col = SKIES[name](d, elev, az)
            cube.append(np.clip(col, 0, 255).astype(np.uint8))
        cube = np.stack(cube)
        for i, f in enumerate(FACES):
            # the engine shows a Dn image with its right edge to -Z and its top edge to -X (measured on the turning star
            # trails, 2026-12-22); face_dirs guessed it the other way round its diagonal
            Image.fromarray(cube[i].transpose(1, 0, 2) if f == "Dn" else cube[i]).save(OUT / f"{name}_{f}.png", optimize=True)
        wide = Image.new("RGB", (1500, 420))
        wide.paste(Image.fromarray(preview(cube, 746, 420, 62, 16)), (0, 0))
        wide.paste(Image.fromarray(preview(cube, 746, 420, 100, 62)), (754, 0))
        wide.save(QA / f"sky_{name}.jpg", quality=90)
        print(name, "seams", seam_test(cube), flush=True)


if __name__ == "__main__":
    main()
