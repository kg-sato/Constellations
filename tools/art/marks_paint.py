"""The marks of rarity: the light that lies on the ground under a creature from Epic on, and the dawns that stand behind the two rarest
(src/client/Pets/TierAura.luau). Soft light with a deep rim, so that it is seen on the bright lawn too; the creature covers the middle.
    python tools/art/marks_paint.py <picture to look at> [name ...]      writes assets/textures/vfx/mark_<name>.png, 512 x 512, and lists them
                                                                          there for tools/vfx_upload.py"""
import json
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "textures" / "vfx"
LIST = OUT / "manifest.json"
N = 1024
y, x = np.mgrid[0:N, 0:N] / (N - 1) * 2 - 1
R, G = np.hypot(x, y), np.arctan2(x, -y)               # 0 .. 1 at the edge; the angle from the top, clockwise
TAU = 2 * np.pi
rnd = np.random.default_rng(27)


def step(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def ink(stops, t):
    """colours along t: [(place, (r, g, b)), ...]"""
    return np.stack([np.interp(t, [s[0] for s in stops], [s[1][i] for s in stops]) for i in range(3)], -1)


def lit(rgb, a):
    return np.dstack([np.clip(rgb, 0, 255), np.clip(a, 0, 1) * 255])


def over(low, top):
    a, b = top[..., 3:] / 255, low[..., 3:] / 255
    c = a + b * (1 - a)
    return np.dstack([(top[..., :3] * a + low[..., :3] * b * (1 - a)) / np.maximum(c, 1e-6), c * 255])


def edge(waves, soft=.0):
    """how far the light reaches in each direction: 1 with a slow, uneven swing"""
    return 1 - sum(w * (.5 + .5 * np.cos(k * G + p)) for k, w, p in waves) - soft


def flecks(count, r0, r1, size, colour, square=True):
    """small blocks of light"""
    im = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(im)
    for _ in range(count):
        r, g, s = rnd.uniform(r0, r1), rnd.uniform(0, TAU), rnd.uniform(.5, 1) * size * N
        cx, cy, t = N / 2 * (1 + r * np.sin(g)), N / 2 * (1 - r * np.cos(g)), rnd.uniform(0, TAU)
        n = 4 if square else 8
        pts = [(cx + s * (1 if square or k % 2 == 0 else .28) * np.cos(t * square + k * TAU / n), cy + s * (1 if square or k % 2 == 0 else .28) * np.sin(t * square + k * TAU / n)) for k in range(n)]
        d.polygon(pts, fill=int(rnd.uniform(170, 255)))
    a = np.asarray(im, float) / 255
    halo = np.asarray(im.filter(ImageFilter.GaussianBlur(size * N * .9)), float) / 255
    return lit(np.ones((N, N, 3)) * colour, np.maximum(a, halo * .8))


def pool(stops, reach, most=.9, core=.55):
    """light that lies on the ground: pale in the middle, deep and clear toward its rim, then gone"""
    t = R / np.maximum(reach, 1e-3)
    return lit(ink(stops, t), most * (core + (1 - core) * step(.2, .62, t)) * (1 - step(.66, 1, t)))


def rays(n, sharp, r0, r1, turn=0.0, uneven=0.0):
    k = np.abs(np.cos((G * n / 2 + turn)))
    long = r1 - uneven * (.5 + .5 * np.cos(G * n / 2 * 1.0 + turn * 2 + np.floor(G / TAU * n) * 2.4))
    return k ** sharp * step(r0 * .4, r0, R) * (1 - step(long * .55, long, R))


def epic():                 # violet light in two slow arms
    swirl = .5 + .5 * np.cos(2 * G - 7 * R)
    p = pool([(0, (170, 80, 255)), (.5, (136, 30, 250)), (1, (70, 0, 190))], edge([(2, .12, 1)]), 1, .85)
    p[..., 3] *= .45 + .55 * step(.1, .5, swirl)
    p = over(p, lit(np.ones((N, N, 3)) * (206, 140, 255), .9 * swirl ** 10 * step(.2, .4, R) * (1 - step(.6, .9, R))))
    return over(p, flecks(26, .35, .86, .010, (232, 206, 255)))


def legendary():            # a small sun: rays of gold, long and short
    p = pool([(0, (255, 246, 190)), (.5, (255, 206, 50)), (1, (226, 126, 10))], edge([(3, .05, 0)]) * .74, .85)
    a = np.maximum(rays(8, 14, .3, .98), .8 * rays(8, 22, .3, .76, np.pi / 2))
    return over(over(p, lit(ink([(.3, (255, 226, 96)), (1, (236, 140, 14))], R), a * .85)), flecks(18, .4, .9, .010, (255, 250, 214)))


def mythic():               # blades of rose light, long and short, like something that has struck the ground
    k = G / TAU * 11
    c = np.floor(k)
    long = .62 + .36 * np.abs(np.sin(c * 2.4 + 1))
    blade = np.clip(1 - np.abs(k - c - .5) * 2 / np.maximum(1.05 * (1 - R / long), 1e-3), 0, 1) ** .7 * (R < long)
    p = pool([(0, (255, 120, 180)), (.5, (246, 20, 116)), (1, (170, 0, 84))], np.full_like(R, .66), 1, .9)
    p = over(p, lit(ink([(.2, (255, 130, 186)), (.6, (246, 16, 112)), (1, (150, 0, 78))], R), np.clip(blade * 1.6, 0, 1)))
    return over(over(p, lit(np.ones((N, N, 3)) * (255, 190, 220), np.clip(blade * 2 - 1.5, 0, 1))), flecks(22, .45, .95, .011, (255, 220, 236)))


def sacred():               # a star with four long points, ivory in a frame of old gold
    k = (np.abs(np.cos(G)) ** 9 + np.abs(np.sin(G)) ** 9)
    d = (np.abs(np.cos(G + np.pi / 4)) ** 14 + np.abs(np.sin(G + np.pi / 4)) ** 14)
    p = pool([(0, (255, 252, 236)), (.45, (255, 236, 168)), (.75, (240, 186, 84)), (1, (176, 112, 26))], .46 + .52 * k + .16 * d, .97, .7)
    return over(p, flecks(16, .3, .7, .009, (255, 255, 246), False))


def divine():               # a great sun: a wreath of flames that all lean one way
    f = .5 + .5 * np.cos(14 * (G + .55 * R))
    p = pool([(0, (255, 244, 180)), (.45, (255, 190, 60)), (.8, (255, 118, 26)), (1, (190, 50, 6))], .60 + .38 * f ** 1.5, .92)
    inner = np.exp(-((R - .46) / .05) ** 2)
    return over(over(p, lit(np.ones((N, N, 3)) * (255, 246, 206), inner * .55)), flecks(26, .5, .95, .010, (255, 240, 180)))


def celestial():            # night on the ground: stars, and a moon that goes round as it turns
    p = pool([(0, (120, 130, 255)), (.6, (64, 62, 210)), (1, (26, 20, 110))], edge([(3, .08, 2), (5, .05, 0)]), .86, .75)
    p = over(p, flecks(46, .25, .84, .011, (232, 236, 255), False))
    a, b = np.hypot(x - .60, y + .10), np.hypot(x - .54, y + .14)
    moon = (1 - step(.125, .14, a)) * step(.105, .12, b)
    halo = np.exp(-(a / .2) ** 2) * .5
    return over(over(p, lit(np.ones((N, N, 3)) * (190, 200, 255), halo)), lit(np.ones((N, N, 3)) * (255, 252, 226), moon))


def eternal():              # a loop without an end: a pool of rose light, the loop burns white-hot in it (a thin red line alone read as a scribble on the lawn)
    q = (x ** 2 + (y * 1.12) ** 2) ** 2 - .62 * (x ** 2 - (y * 1.12) ** 2)
    line = np.abs(q) / np.maximum(np.hypot(4 * x * (x ** 2 + (y * 1.12) ** 2) - 1.24 * x, 1.12 * (4 * y * 1.12 * (x ** 2 + (y * 1.12) ** 2) + 1.24 * y * 1.12)), .25)
    r = np.hypot(x, y * 1.35)
    p = lit(ink([(0, (255, 150, 120)), (.45, (250, 60, 76)), (1, (170, 0, 60))], r), .62 * (1 - step(.25, .96, r)))
    glow = np.exp(-(line / .17) ** 2) * (1 - step(.42, .98, r))
    p = over(p, lit(ink([(0, (220, 0, 50)), (1, (255, 70, 60))], glow), glow * .95))
    p = over(p, lit(np.ones((N, N, 3)) * (255, 206, 120), np.exp(-(line / .085) ** 2) * (1 - step(.9, .99, R))))
    p = over(p, lit(np.ones((N, N, 3)) * (255, 252, 236), np.exp(-(line / .042) ** 2) * (1 - step(.9, .99, R))))
    return over(p, flecks(22, .25, .9, .011, (255, 236, 200)))

def supreme():              # white light broken into its seven colours, in twelve fans
    seven = [(255, 52, 78), (255, 140, 22), (255, 224, 36), (48, 216, 86), (24, 196, 255), (78, 92, 255), (204, 66, 255)]
    t = (G / TAU * 3) % 1
    c = ink([(i / 7, k) for i, k in enumerate(seven)] + [(1, seven[0])], t)
    fan = .55 + .45 * np.abs(np.cos(G * 6)) ** .6
    p = lit(c * (.55 + .45 * step(1, .4, R))[..., None] + 255 * (.75 * step(.5, .1, R))[..., None], .92 * fan * (1 - step(.62 + .3 * fan, 1, R)))
    a = np.abs(np.cos(G * 6)) ** 60 * step(.2, .4, R) * (1 - step(.5, .97, R))
    return over(over(p, lit(np.ones((N, N, 3)) * 255, a * .85)), flecks(26, .4, .93, .010, (255, 255, 255)))


# the signs of the sky as a handful of stars and their lines, each in a box from 0 to 1
SIGNS = [([(.1, .9), (.3, .55), (.6, .35), (.9, .1), (.75, .75)], [(0, 1), (1, 2), (2, 3), (2, 4)]), ([(.1, .2), (.35, .3), (.55, .55), (.9, .5), (.6, .9)], [(0, 1), (1, 2), (2, 3), (2, 4)]),
         ([(.15, .1), (.2, .8), (.75, .15), (.8, .85), (.5, .45)], [(0, 1), (2, 3), (0, 2), (1, 4), (4, 3)]), ([(.1, .5), (.4, .45), (.6, .15), (.7, .85), (.95, .4)], [(0, 1), (1, 2), (1, 3), (2, 4)]),
         ([(.1, .7), (.3, .4), (.5, .15), (.75, .25), (.7, .6), (.95, .85)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 1), (4, 5)]), ([(.05, .3), (.35, .2), (.5, .5), (.3, .85), (.85, .45), (.95, .8)], [(0, 1), (1, 2), (2, 3), (2, 4), (4, 5)])]


def heaven(line, star, ground, count, r0, size):
    """star signs in a ring round the creature"""
    im, dots = Image.new("L", (N, N), 0), Image.new("L", (N, N), 0)
    d, e = ImageDraw.Draw(im), ImageDraw.Draw(dots)
    for i in range(count):
        pts, ways = SIGNS[i % len(SIGNS)]
        g = TAU * i / count
        at = []
        for u, v in pts:
            a, r = g + (u - .5) * size / r0, r0 + (v - .5) * size * .9
            at.append((N / 2 * (1 + r * np.sin(a)), N / 2 * (1 - r * np.cos(a))))
        for a, b in ways:
            d.line([at[a], at[b]], fill=255, width=7)
        for k, (cx, cy) in enumerate(at):
            s = N * (.022 if k == i % len(at) else .014)
            e.polygon([(cx + s * (1 if j % 2 == 0 else .3) * np.cos(j * TAU / 8), cy + s * (1 if j % 2 == 0 else .3) * np.sin(j * TAU / 8)) for j in range(8)], fill=255)
    out = ground
    for m, c, blur, k in ((im, line, 9, .7), (im, line, 0, .9), (dots, star, 14, 1.4), (dots, star, 0, 1)):
        a = np.asarray(m.filter(ImageFilter.GaussianBlur(blur)) if blur else m, float) / 255
        out = over(out, lit(np.ones((N, N, 3)) * c, a * k))
    return out


def secret():               # a piece of a sky nobody else has seen lies on the ground, with its star signs; it turns
    p = pool([(0, (12, 84, 96)), (.6, (6, 44, 60)), (1, (2, 14, 26))], edge([(3, .05, 1), (7, .05, 0)]), .94, .88)
    p = over(p, lit(np.ones((N, N, 3)) * (40, 230, 214), .45 * np.exp(-((R - .70) / .10) ** 2) * (.4 + .6 * np.cos(G + 1.2 * R) ** 2)))
    p = over(p, flecks(60, .15, .88, .007, (190, 255, 248), False))
    return heaven((40, 255, 230), (236, 255, 252), p, 6, .67, .36)


def ascended():             # feathers of light in two crowns, white in a rim of blue
    f = np.abs(np.cos(G * 6)) ** 1.7
    h = np.abs(np.sin(G * 6)) ** 1.5
    p = pool([(0, (255, 255, 255)), (.6, (190, 218, 255)), (1, (70, 116, 214))], .54 + .44 * f, .90, .7)
    q = pool([(0, (255, 255, 255)), (.6, (240, 246, 255)), (1, (120, 160, 236))], .34 + .36 * h, .95, .8)
    quill = np.abs(np.cos(G * 6)) ** 90 * step(.3, .5, R) * (1 - step(.7, .96, R))
    return over(over(over(p, lit(np.ones((N, N, 3)) * 255, quill)), q), flecks(20, .5, .95, .010, (255, 255, 255)))


def primordial():           # the first ground: fire under glass, the first star signs burn in it (its rim was brown-black: on the lawn that read as a patch of dirt)
    f = .5 + .5 * np.cos(24 * G + 3 * np.sin(5 * G))
    p = pool([(0, (255, 252, 214)), (.30, (255, 214, 84)), (.55, (255, 128, 24)), (.78, (232, 38, 40)), (1, (150, 0, 70))], .84 + .15 * f, .96, .95)
    p = over(p, lit(np.ones((N, N, 3)) * (255, 246, 190), .75 * rays(24, 5, .1, .62)))
    rim = np.exp(-((R - (.80 + .13 * f)) / .022) ** 2)
    p = over(p, lit(np.ones((N, N, 3)) * (255, 222, 110), rim * .95))
    return heaven((255, 214, 110), (255, 255, 236), over(p, flecks(30, .3, .8, .009, (255, 240, 170))), 6, .62, .34)

def dawn(stops, ray, most):
    """a sun with long soft rays, its middle in the middle of the picture: on the grass the ground hides its lower half, and behind a creature that flies
    it is whole and soft on all sides (until 2026-12-30 the picture ended in a straight line at its foot, which hung in the air there)"""
    r, g = R * 1.03, np.arctan2(x, np.abs(y))
    fan = .5 + .5 * np.cos(g * 18 + 1.2 * np.sin(g * 5))
    a = most * (1 - step(.40, .99, r + .20 * (1 - fan)))
    p = lit(ink(stops, r), a)
    p = over(p, lit(np.ones((N, N, 3)) * ray, .6 * fan ** 4 * step(.2, .36, r) * (1 - step(.5, .95, r))))
    return over(p, lit(ink([(0, (255, 255, 250)), (.30, stops[0][1])], r), .95 * (1 - step(.10, .34, r))))

def dawn_ascended():
    return dawn([(.0, (255, 240, 200)), (.36, (255, 176, 170)), (.62, (150, 160, 255)), (1, (60, 96, 226))], (255, 255, 255), .92)


def dawn_primordial():
    return dawn([(.0, (255, 236, 150)), (.34, (255, 150, 30)), (.60, (240, 60, 20)), (1, (130, 8, 40))], (255, 226, 130), .95)


ALL = {f.__name__: f for f in (epic, legendary, mythic, sacred, divine, celestial, eternal, supreme, secret, ascended, primordial, dawn_ascended, dawn_primordial)}


def main():
    names = sys.argv[2:] or list(ALL)
    rows = json.loads(LIST.read_text(encoding="utf-8"))
    have = {r["name"] for r in rows}
    sheet = Image.new("RGB", (5 * 380, 3 * 380), (150, 222, 112))
    for n in ALL:
        f = OUT / ("mark_%s.png" % n)
        if n in names:
            Image.fromarray(ALL[n]().astype(np.uint8), "RGBA").resize((512, 512), Image.LANCZOS).save(f)
        if "mark_" + n not in have:
            rows.append({"file": "mark_%s.png" % n, "name": "mark_" + n, "use": "Pets/TierAura: " + ("the dawn behind" if n.startswith("dawn") else "the light on the ground under") + " a creature of this rarity."})
        i, im = list(ALL).index(n), Image.open(f).resize((370, 370))
        sheet.paste(im, (i % 5 * 380 + 5, i // 5 * 380 + 5), im)
    LIST.write_text(json.dumps(rows, indent=1), encoding="utf-8")
    sheet.save(sys.argv[1])


if __name__ == "__main__":
    main()
