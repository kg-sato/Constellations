"""AuroraStag (Eternal): the king of the polar night. Antlers like a forest with the northern lights hanging between them, a heavy ruff of frost, a cloak of cracked ice with a fringe of icicles, hooves of violet crystal.

MOVE: lifts its head high (0.0 to 0.5 s), bows until the antlers point forward (0.5 to 1.2 s), holds while the light runs through them, raises them again (1.7 to 2.4 s).
EFFECT: from AntlerL to AntlerR curtains of light grow upwards at 1.0 s, mint below, blue, violet above, they wave slowly and fade by 2.4 s; small white frost stars fall from Aurora."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, gem, horn, hull, loft, mix, move, ramp, stroke, window
from beasts import _face as H
from beasts import _hair as W
from beasts import _gear as G
from beasts import _ice as I
from beasts import _s8_hoof as hoofs

COAT, SHADE, INDIGO, VIOLET = (232, 244, 255), (150, 168, 232), (44, 30, 128), (164, 86, 246)
MINT, LILAC = (84, 255, 214), (214, 150, 255)
LIGHT = (96, 255, 220)


def coat(c, n):
    return mix(COAT, SHADE, np.clip(.32 - .62 * n[:, 2], 0, 1) ** 1.1)


def crystal(c, n):
    return mix(INDIGO, VIOLET, np.clip(.45 + .55 * n[:, 2] + .5 * (I.chance(n) - .5), 0, 1))


def leg(b, tag, hip, knee, hock, foot, r):
    up, low, feet = hoofs.limb(hip, knee, hock, foot, r, (150, 160), w=.94, l=1.20, h=.56)
    s = 1 if hip[0] > 0 else -1
    up.paint(coat)
    low.paint(coat)
    z, look = hock[2] + .28, (-s, 0, 0)
    low.mark(F.below(z), INDIGO, **F.ROUND)                 # the violet of the night climbs up the leg in points
    for at in (look, (0, 1, 0)):
        low.mark([window((hock[0], hock[1], z), at, [(x - .15, -.05), (x + .15, -.05), (x, .55 - abs(x))], deep=1) for x in (-.22, .12)], INDIGO, **F.ROUND)
    mid = np.array(hip, float) * .55 + np.array(knee, float) * .45
    for col, d, w in ((MINT, 0, .10), (VIOLET, -.24, .11)):  # a ribbon of the aurora on shoulder and thigh
        up.mark(stroke(mid + (0, 0, d), look, [(-.60, .22), (-.32, .06), (0, 0), (.32, .06), (.58, .20)], (.02, w, w, w, .02)), col, False)
    b.leg(tag, hip, knee, up, low)
    b.solid("Shin" + tag, feet, crystal)
    w = r[2] * 1.32                                         # a ring of violet crystal over the hoof
    b.solid("Shin" + tag, [loft([(foot[0], foot[1] + .11, .72 + q) for q in (.0, .12, .24)], [w * .95, w * 1.14, w * .92], 8, (0, -1, 0))], crystal)


FROST = [(0, (84, 92, 206)), (.35, (142, 172, 244)), (.70, (214, 234, 255)), (1, (252, 254, 255))]


def curtain(wide, y0, z0, tall, off, m=17):
    """one closed wavy sheet of light -> [(shape, band), ...], the bands lie over each other: 0 the bright hem ... 3 the violet end"""
    x = np.linspace(-1, 1, m)
    foot = np.c_[x * wide, y0 + .30 * np.sin(x * 6.0 + off), z0 + .85 * x * x + .10 * np.sin(x * 8 + off)]
    top = tall * (.80 + .20 * np.sin(x * 9.5 + 2 * off)) * (1 - .30 * x ** 4)
    way = np.gradient(foot, axis=0) * (1, 1, 0)
    side = np.c_[-way[:, 1], way[:, 0], 0 * x] / np.linalg.norm(way, axis=1)[:, None]
    out = []
    for band, (lo, hi, t0, t1) in enumerate(((0, .13, .06, .055), (.13, .42, .05, .04), (.42, .72, .04, .028), (.72, 1.0, .028, .004))):
        r = [foot + (0, 0, 1) * (top * u)[:, None] + side * t * e for u, t in ((lo, t0), (hi, t1)) for e in (1, -1)]
        v, n = np.vstack(r), m                              # 0 = low front, 1 = low back, 2 = high front, 3 = high back
        f = [q for i in range(n - 1) for q in ((i, i + 1, 2 * n + i + 1, 2 * n + i), (n + i, 3 * n + i, 3 * n + i + 1, n + i + 1), (i, n + i, n + i + 1, i + 1), (2 * n + i, 2 * n + i + 1, 3 * n + i + 1, 3 * n + i))]
        f += [(0, 2 * n, 3 * n, n), (n - 1, 2 * n - 1, 4 * n - 1, 3 * n - 1)]
        out.append((F.closed(v, f), band))
    return out


def build():
    b = F.Beast("AuroraStag", "Eternal", 8.0, 12.5)

    # ---- body: a chest like a ship's bow, a drawn-in waist
    b.part("Body", None, "part", "breathe", (0, .2, 4.0))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    spine = [(0, -2.15, 4.45), (0, -1.50, 4.25), (0, -.55, 4.10), (0, .5, 4.10), (0, 1.35, 4.22), (0, 2.05, 4.28), (0, 2.65, 4.15)]
    wide = [(1.02, 1.0, 1.10), (1.58, 1.20, 1.62), (1.60, 1.14, 1.50), (1.30, .98, 1.12), (1.14, .92, .96), (1.24, .98, 1.02), (.66, .64, .64)]
    body = F.skin([loft(spine, wide, 8, square=.88),
                   *both(blob((.90, -1.35, 4.40), (.74, 1.02, 1.06)), blob((.78, 1.85, 4.25), (.68, 1.02, .90))),
                   loft([(0, -1.4, 4.5), (0, -1.95, 5.1), (0, -2.15, 5.7)], [1.36, 1.22, 1.04], 8)], 420, .06, 2, True).paint(coat)
    b.put("Body", body)
    # the cloak: great panes of ice over back and flanks. The seeds of the second list only cut the hem into points
    shell = F.skin([loft(spine[1:], [tuple(q * 1.09 + .03 for q in w) for w in wide[1:]], 9, square=.88)], 170, .07, 2, True)
    seeds = [(0, y, 5.5) for y in (-.95, .35, 1.65)] + [(k * 1.42, y, 4.85) for y in (-1.0, .15, 1.2, 2.2) for k in (1, -1)]
    void = [(k * 1.66, y, z) for y, z in ((-1.55, 3.55), (-.42, 3.75), (.68, 3.45), (1.70, 3.72), (2.75, 3.5)) for k in (1, -1)] + [(0, 3.1, 4.4), (0, -2.0, 5.2), (0, 0, 2.6), (0, 1.8, 3.2)]
    every = np.array(seeds + void, float)
    lie = lambda c, n: np.argmin(np.linalg.norm(every - c, axis=1)) < len(seeds)                                    # noqa: E731
    b.put("Body", I.panes(shell, every, .07, .13, .0, .95, .8, keep=lie, base=lambda p: .04 if p[2] > 5 else .42), studs=False)
    for y, z, l, r in ((-1.0, 3.98, .95, .17), (.15, 3.88, 1.10, .18), (1.2, 3.95, .85, .15), (2.15, 4.02, .65, .13)):     # icicles at the points of the hem
        x = 1.62 if y < .3 else 1.32
        I.grow(b, "Body", (x, y, z + .22), (x + .04, y + .06, z - l), r, True, low=.15, up=(0, 1, 0))
        I.grow(b, "Body", (x - .02, y + .24, z + .26), (x + .02, y + .28, z - l * .45), r * .7, True, low=.3, up=(0, 1, 0))
    b.solid("BodyGlow", [gem((0, -3.52, 3.62), (0, -1, -.2), 4, .56, .19, .18)], LIGHT)

    front, hind = ((.76, .98), .54, .38), ((.80, 1.14), .56, .38)
    leg(b, "FL", (1.06, -1.45, 4.0), (1.18, -1.75, 2.25), (1.18, -1.85, 1.20), (1.20, -2.12), front)
    leg(b, "FR", (-1.06, -1.45, 4.0), (-1.18, -1.28, 2.25), (-1.18, -1.20, 1.20), (-1.20, -1.34), front)
    leg(b, "HL", (.92, 1.90, 4.0), (1.12, 1.38, 2.75), (1.10, 2.66, 1.66), (1.12, 2.30), hind)
    leg(b, "HR", (-.92, 1.90, 4.0), (-1.12, 1.20, 2.75), (-1.10, 2.34, 1.62), (-1.12, 1.86), hind)

    # ---- neck: a proud arch in a heavy ruff of frost
    b.part("Neck", "Body", "part", "nod", (0, -1.95, 4.9))
    line = curve([(0, -1.65, 4.45), (0, -2.20, 5.25), (0, -2.38, 6.1), (0, -2.60, 6.85), (0, -3.0, 7.35)], 7)
    thick = np.linspace(1.22, .68, 8)
    b.put("Neck", F.skin([loft(line, [(t * .84, t * 1.02) for t in thick], 8, (0, 1, 0))], 170, .05).paint(coat))
    core = W.volume([(0, -3.0, 6.95), (0, -2.72, 6.35), (0, -2.52, 5.55), (0, -2.40, 4.70), (0, -2.35, 4.05)], [(.66, .74), (1.20, 1.16), (1.52, 1.44), (1.60, 1.40), (.86, .80)], FROST[0][1])
    ruff, _ = W.mane(core, [((0, -2.92, 6.75), 11, 1.65), ((0, -2.65, 6.05), 11, 1.95), ((0, -2.48, 5.20), 11, 2.10)], FROST, "lock", fall=1.0, seed=6)
    b.put("Neck", ruff, studs=False)

    # ---- head: long and stern
    P, K = np.array((0, -3.12, 7.55)), 1.72
    h, g = H.placed(P, K, (24, 0, 0)), H.placed(P + (0, .06, .20), 1.22)
    at = lambda *p: h((np.array([p], float), []))[0][0][0]                                                          # noqa: E731
    b.part("Head", "Neck", "part", "nod", tuple(P + (0, .2, -.1)))
    skull = hull([(.28, .48, .40), (.34, -.36, .50), (.48, .05, .16), (.46, -.48, .04), (.32, .42, -.30), (.32, -.55, -.24)], True)
    muzzle = hull([(.22, -.40, .42), (.14, -1.52, .16), (.21, -1.72, .06), (.24, -1.62, -.10), (.20, -1.66, -.20), (.32, -.5, -.22)], True)
    ridge = hull([(.10, -.36, .60), (.08, -1.36, .27), (.16, -1.3, .12), (.20, -.36, .40)], True)
    brow = hull([(.08, -.62, .42), (.12, -.92, .36), (.46, -.55, .52), (.62, -.05, .62), (.52, -.40, .34), (.12, -.84, .24), (.28, -.10, .54)])
    cheek = hull([(.30, -.72, -.02), (.52, -.24, .08), (.54, .10, -.16), (.44, -.28, -.34), (.26, -.4, -.12)])
    head = F.skin(h(skull, muzzle, ridge, *both(brow, cheek)), 420, .034, 1, True).paint(coat)
    H.roof(head, (70, 34, 120), lambda c, n: n @ np.array((0, -.36, -.93)) > .62 and c[1] < P[1] - .5 * K)
    head.mark([window(at(0, -1.62, .02), (0, .85, -.5), [(-.16, .12), (.16, .12), (.20, -.04), (.08, -.16), (-.08, -.16), (-.20, -.04)], deep=.5)], INDIGO, False)
    head.mark([window(at(0, -.8, .4), (0, .5, -.85), [(0, -.75), (.11, -.1), (0, .55), (-.11, -.1)], deep=.6)], VIOLET, False)
    head.mark(stroke(at(.4, -.7, -.05), (-.95, .3, 0), [(-.62, -.20), (-.10, -.02), (.28, .16)], (.02, .10, .02), deep=.7), MINT)
    H.eyes(b, head, at(.34, -.66, .20), (-.62, .76, -.02), LIGHT, INDIGO, dark=(24, 14, 70), size=.86, deep=.7)
    b.solid("HeadGlow", h(gem((0, -.62, .56), (0, -.6, .8), 4, .30, .11, .10)), LIGHT)
    hinge = np.array((0, -.30, -.20))
    b.part("Jaw", "Head", "part", "snap", tuple(at(*hinge)))
    jaw = F.skin(h(move(hull([(.28, -.18, -.18), (.25, -.28, -.44), (.17, -1.48, -.20), (.15, -1.55, -.32), (.10, -1.36, -.44), (.29, -.55, -.24)], True), rot=(10, 0, 0), about=hinge)), 110, .034, 1, True)
    b.put("Jaw", jaw.paint(lambda c, n: mix(COAT, SHADE, np.clip(.55 - .5 * n[:, 2], 0, 1))))
    for x, y, z, r in ((0, -1.70, -1.02, .13), (.10, -1.35, -.86, .10)):                                             # a beard of icicles
        I.grow(b, "Jaw", at(x, -1.30 + .2 * (x > 0), -.52), at(x, y, z), r, x > 0, low=.15, up=(0, 1, 0))
    for s, tag in ((1, "L"), (-1, "R")):
        e = hull([(.30, .20, .34), (.40, .38, .12), (.92, .40, .52), (.80, .62, .30), (1.42, .82, .62), (.70, .58, .52), (.84, .34, .28)])
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(at(.36 * s, .28, .26)))
        b.put("Ear" + tag, F.bare(h(e if s > 0 else flip(e))).paint(coat))

    # ---- the antlers: two trees of night-blue crystal, every twig ends in light
    grow_ = [(0, INDIGO), (.35, (84, 56, 196)), (.65, VIOLET), (1, LILAC)]
    root = P + np.array((0, .1, .45)) * K
    A_ = 1.22
    beams = [([(.24, .05, .42), (.58, .55, 1.15), (1.25, .85, 2.0), (1.95, .55, 2.95), (1.95, -.05, 3.95)], .20, 8), ([(.36, .25, .72), (.58, -.45, 1.02), (.62, -.92, 1.62)], .13, 4), ([(.78, .68, 1.42), (1.42, .15, 1.62), (1.80, -.30, 2.25)], .13, 4),
             ([(1.18, .82, 1.92), (2.05, 1.15, 2.05), (2.75, 1.10, 2.75)], .13, 4), ([(1.70, .70, 2.55), (2.45, .75, 2.95), (2.95, .45, 3.75)], .12, 4), ([(1.92, .50, 3.05), (1.50, .75, 3.75), (1.42, .60, 4.55)], .12, 4), ([(2.52, .74, 3.05), (2.95, 1.05, 3.25), (3.35, 1.05, 3.70)], .08, 3)]
    b.part("AntlerGlow", "Head", "glow", glow=LIGHT)
    for path, r, m in beams:
        shape = horn(path, r, 5, m, up=(0, 1, 0), full=.62)
        c = curve(path, 8)
        for k in (1, -1):
            b.solid("Head", g(shape if k > 0 else flip(shape)), lambda c_, n: ramp(grow_, np.linalg.norm(c_ - root, axis=1) / (4.6 * A_)) * (1 + .10 * n[:, 2:]))
            q = I.shard(c[6] if r < .2 else c[7], c[8] + (c[8] - c[7]) * (.9 if r < .2 else .5), r * .78 + .025, 4)
            b.solid("AntlerGlow", g(q if k > 0 else flip(q)), LIGHT)
    for s, tag in ((1, "L"), (-1, "R")):
        b.spot("Antler" + tag, g((np.array([(1.9 * s, .3, 3.2)]), []))[0][0][0], "Head")

    # ---- the northern lights between them: rays side by side, mint, blue, violet
    b.part("Aurora", "Head", "face", "float", tuple(g((np.array([(0, .6, 2.6)]), []))[0][0][0]))
    b.part("AuroraGlow", "Aurora", "glow", glow=LIGHT)
    for sheet in (curtain(1.62, .45, 1.55, 2.25, .4), curtain(1.30, 1.25, 2.35, 2.30, 2.2, 13)):
        for shape, band in sheet:
            if band:
                b.solid("Aurora", g(shape), ((74, 204, 246), (110, 116, 250), (186, 96, 250))[band - 1])
            else:
                b.solid("AuroraGlow", g(shape), LIGHT)
    b.spot("Aurora", g((np.array([(0, .7, 3.0)]), []))[0][0][0], "Aurora")

    b.part("Tail", "Body", "part", "wag", (0, 2.50, 4.45))
    b.put("Tail", W.tail([(0, 2.45, 4.45), (0, 2.95, 4.55), (0, 3.35, 4.25), (0, 3.60, 3.55)], .36, FROST, "brush")[0], studs=False)
    b.spot("Heart", (0, -3.1, 4.1), "Body")
    b.spot("Mouth", at(0, -1.6, -.3), "Jaw")
    # ---- the king's regalia: stars of light on chains in the antlers, standing stones with runes that circle it
    silver = [(0, (120, 124, 178)), (.5, (206, 212, 240)), (1, (255, 255, 255))]
    for x, y, z, l in ((2.05, 1.12, 2.02, .95), (1.50, .10, 1.62, .70)):
        for s in (1, -1):
            o = g((np.array([(x * s, y, z)]), []))[0][0][0]
            b.put("Head", G.chain([o + (0, 0, .05), o - (0, 0, l * .5), o - (0, 0, l)], .34, silver), studs=False)
            b.solid("AntlerGlow", [gem(o - (0, 0, l + .28), (0, -1, 0), 4, .34, .12, .11)], LIGHT)
    b.part("Runes", "Body", "part", "spin", (0, 0, 1.35))
    b.part("RunesGlow", "Runes", "glow", glow=LIGHT)
    rock, glow = G.split(G.runes((0, 0, 1.45), 3.35, 5, .74, [(0, INDIGO), (.5, (92, 84, 190)), (1, (190, 190, 250))], LIGHT, .35, seed=3), LIGHT)
    b.put("Runes", rock, studs=False)
    b.put("RunesGlow", glow)
    b.spot("Runes", (0, 0, 1.4), "Runes")
    return b
