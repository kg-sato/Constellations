"""CrystalWhale (Celestial): a leviathan of ice. A huge ram of a head with a tusked jaw, great panes of glacier ice with gold light in the few deep cracks, a low crystal peak on its shoulders and a ring of ice blocks round the root of its raised tail.

MOVE: sinks and gathers itself (0.0 to 0.6 s), breaches: the head rises 40 degrees, the fins sweep down (0.6 to 1.3 s), falls back slowly (1.3 to 2.3 s).
EFFECT: at 0.9 s a fountain of crystals from Blow: deep blue and white shards that open like a tree and rain down, gold light between them; frost mist along FinL and FinR; the ring (Ring) whirls faster."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, horn, hull, loft, mix, move
from beasts import _face as H
from beasts import _gear as G
from beasts import _ice as I

LIGHT = (255, 208, 84)
BELLY, SHADE, MOUTH = (246, 252, 255), (150, 196, 240), (30, 44, 118)


def ventral(c, n):
    return mix(SHADE, BELLY, .55 + .3 * n[:, 2] + .4 * np.abs(n[:, 0]))


def tooth(c, n):
    return mix((196, 226, 250), (255, 255, 255), .6 + .4 * n[:, 2])


def build():
    b = F.Beast("CrystalWhale", "Celestial", 8.0, 7.9)

    # ---- body: gold light inside, a few great panes of ice over it, a pale furrowed belly
    b.part("Body", None, "part", "swim", (0, 0, 3.2))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    spine = [(0, -2.4, 3.40), (0, -1.4, 3.35), (0, -.2, 3.25), (0, 1.0, 3.25), (0, 2.0, 3.50), (0, 2.9, 3.95)]
    core = F.skin([loft(spine, [(1.55, 1.35, 1.35), (1.92, 1.55, 1.66), (1.96, 1.52, 1.66), (1.62, 1.28, 1.34), (1.14, .98, .96), (.72, .66, .62)], 9, square=.88)], 190, .08, 2, True)
    seeds = [(0, -1.5, 4.9), (0, .2, 4.8), (0, 1.8, 4.5), (0, 3.0, 4.6)] + [(k * x, y, z) for k in (1, -1) for x, y, z in ((1.35, -1.75, 4.35), (1.45, -.25, 4.25), (1.15, 1.25, 4.10), (1.75, -1.15, 3.0), (1.75, .45, 2.95), (1.15, 1.95, 3.15), (.60, 2.8, 3.7))]
    b.put("Body", I.panes(core, seeds, .10, .16, .0, .95, .8, keep=lambda c, n: n[2] > -.30 or c[1] > 2.0, base=lambda p: .06 if p[2] > 4.6 else .22 if p[2] > 3.8 else .52), studs=False)
    b.put("BodyGlow", core)
    for i in range(-3, 4):
        a = math.radians(24 * i)
        c = [(math.sin(a) * w, y, z - math.cos(a) * d) for y, z, w, d in ((-2.6, 3.38, 1.40, 1.26), (-1.5, 3.35, 1.88, 1.62), (-.2, 3.25, 1.92, 1.62), (1.1, 3.27, 1.55, 1.30), (2.3, 3.62, .98, .86))]
        b.solid("Body", [loft(c, [(.24, .12), (.36, .20), (.39, .21), (.31, .18), (.08, .08)], 5, (math.sin(a), 0, -math.cos(a)), 0)], ventral)

    # ---- the crystal peak: low, on the shoulders right behind the head; the back behind it stays bare
    I.bed(b, "Body", (0, -.55, 4.70), (0, -.04, 1), 2.05, 7, LIGHT, spread=52, wide=.25, seed=2)

    # ---- fins: long and broad, cut from single panes
    for s, tag in ((1, "L"), (-1, "R")):
        k = np.array((s, 1, 1))
        b.part("Fin" + tag, "Body", "part", "flap", (1.60 * s, -.95, 2.65))
        b.part("Fin" + tag + "Glow", "Fin" + tag, "glow", glow=LIGHT)
        c = curve([(1.25, -1.0, 2.75), (2.55, -.95, 2.25), (3.95, -.20, 2.35), (5.10, 1.15, 3.05), (5.75, 2.85, 4.25)], 6) * k
        w = (.74, 1.20, 1.46, 1.36, 1.04, .62, .10)
        fin = F.skin([loft(c, [(q, .22 + .12 * (i < 2)) for i, q in enumerate(w)], 8, (0, 0, 1))], 96, .05, 1)
        spots = [c[0], c[1] - (0, .55, 0), c[1] + (0, .65, 0), c[3] - (0, .75, 0), c[3] + (0, .55, 0), c[5]]
        b.put("Fin" + tag, I.panes(fin, spots, .085, .10, .0, .95, .8, base=lambda p: .02 + .60 * (abs(p[0]) - 1.2) / 4.3), studs=False)
        b.put("Fin" + tag + "Glow", fin)
        b.spot("Fin" + tag, c[4], "Fin" + tag)

    # ---- tail: it rises steeply behind the bare back, two flukes like axes
    b.part("Tail", "Body", "part", "swish", (0, 2.65, 3.85))
    line = curve([(0, 2.5, 3.8), (0, 3.65, 4.10), (0, 4.70, 4.95), (0, 5.25, 6.45)], 6)
    stock = F.skin([blob(line[0], (.80, .70, .68)), loft(line, [(.80, .70), (.68, .60), (.55, .51), (.45, .43), (.38, .37), (.34, .32), (.31, .28)], 8)], 150, .05, 1, True)
    b.put("Tail", stock.paint(lambda c, n: I.step(.16 + .30 * n[:, 2] + .16 * (c[:, 2] - 3.8) + .35 * (I.chance(n) - .5))))
    for s in (1, -1):
        for path, r, low in (([(.05, 5.10, 6.15), (1.35, 5.30, 7.25), (2.90, 6.20, 7.65), (3.85, 7.45, 7.15)], .96, .0), ([(.05, 5.30, 6.25), (.85, 6.05, 6.85), (1.50, 7.10, 6.85)], .54, .3)):
            p = [np.array(q) * (s, 1, 1) for q in path]
            b.solid("Tail", [I.blade(p, r, (-.25 * s, -.55, .8), .24, 5)], I.tone(p[0], p[-1], .5, low))
    # the ring of Saturn: blocks of ice that circle the root of the tail
    mid = np.array((0, 4.62, 4.95))
    b.part("Ring", "Tail", "part", "spin", tuple(mid))
    b.part("RingGlow", "Ring", "glow", glow=LIGHT)
    for i in range(11):
        a = 2 * math.pi * i / 11
        d, t, q = np.array((math.sin(a), math.cos(a), 0)), np.array((math.cos(a), -math.sin(a), 0)), (.32, .20, .27, .17)[i % 4]
        p = mid + d * (1.34 + .06 * math.sin(4.1 * i))
        s = hull([p + d * x * q * 1.1 + t * y * q * 1.25 + (0, 0, z * q * .62) for x, y, z in ((-1, -.6, -.7), (-.8, .8, -.8), (.9, -.8, -.5), (.8, .7, -.8), (-.7, -.7, .8), (-.9, .5, .6), (.6, -.6, .9), (.9, .6, .5), (0, 1.1, .1))])
        if i % 4 == 1:
            b.solid("RingGlow", [s], LIGHT)
        else:
            b.solid("Ring", [s], lambda c, n: I.step(.45 + .35 * n[:, 2] + .5 * (I.chance(n) - .5)))

    # ---- head: a third of the whole animal, a ram of ice
    P = np.array((0, -2.15, 3.45))
    h = H.placed(P, 1.30, (-6, 0, 0))
    at = lambda *p: h((np.array([p], float), []))[0][0][0]                                                          # noqa: E731
    b.part("Head", "Body", "part", "nod", tuple(P + (0, .35, 0)))
    b.part("HeadCore", "Head", "glow", glow=LIGHT)
    upper = hull([(.95, .70, 1.05), (1.0, -.70, 1.22), (1.42, .55, .25), (1.46, -.85, .15), (1.32, .4, -.40), (1.30, -.9, -.32), (.80, -2.35, 1.02), (1.02, -2.50, .15), (.98, -2.45, -.22), (.40, -3.05, .70), (.54, -3.25, .12), (.50, -3.18, -.16)], True)
    head = F.skin(h(upper), 170, .06, 1, True).paint(lambda c, n: np.tile(np.array(I.WHITE, float), (len(c), 1)))
    keep = lambda c, n: n[2] > -.88 or c[1] > P[1] - .3                                                            # noqa: E731
    s2 = [at(*p) for p in ((0, -.35, 1.25), (.62, -2.85, .45), (-.62, -2.85, .45), (1.42, -1.05, .20), (-1.42, -1.05, .20), (1.30, .45, .45), (-1.30, .45, .45))]
    b.put("Head", I.panes(head, s2, .085, .13, .0, .95, .8, keep=keep, base=lambda p: .10 if p[2] > 4.4 else .40), studs=False)
    b.put("HeadCore", head)
    palate = hull([(1.22, -.2, -.30), (1.20, -.9, -.32), (.92, -2.35, -.22), (.44, -3.02, -.16), (1.15, -.2, -.46), (1.12, -.9, -.48), (.84, -2.3, -.34), (.40, -2.92, -.28)], True)
    b.solid("Head", h(palate), MOUTH)
    # the eye: a wide black hollow under a ledge of ice, in it one gold almond with a slit; it goes round the corner, so that one sees it from the front too
    b.solid("Head", h(*both(hull([(1.12, -.80, .58), (1.65, -.70, .52), (1.10, -2.02, .46), (1.55, -1.68, .46), (1.15, -.80, -.24), (1.61, -.74, -.24), (1.12, -2.02, -.20), (1.51, -1.62, -.20)]))), (6, 10, 40))
    b.solid("Head", h(*both(hull([(.72, -.35, 1.14), (1.30, -.10, 1.06), (1.88, -.65, .76), (1.82, -1.50, .56), (1.30, -2.28, .50), (.92, -2.05, .86), (1.76, -1.30, .46), (1.18, -2.10, .40)]))), lambda c, n: I.step(.12 + .20 * n[:, 2] + .3 * (I.chance(n) - .5)))
    b.part("HeadGlow", "Head", "glow", glow=LIGHT)
    burn = F.bare(h(*both(hull([(1.68, -.96, .10), (1.67, -1.18, .32), (1.62, -1.66, .32), (1.24, -2.02, .22), (1.22, -2.04, .08), (1.60, -1.66, -.06), (1.66, -1.18, -.06), (1.30, -1.40, .12)]))))
    b.put("HeadGlow", burn)
    b.part("HeadFace", "Head", "face")
    b.solid("HeadFace", h(*both(hull([(1.71, -1.34, .13), (1.69, -1.50, .13), (1.70, -1.42, .33), (1.70, -1.42, -.07), (1.45, -1.34, .13), (1.45, -1.50, .13), (1.45, -1.42, .33), (1.45, -1.42, -.07)]))), (6, 10, 40))
    for s in "LR":
        b.lid(s, burn, I.DEEP)
    b.solid("HeadFace", h(*H.teeth((.42, -2.94, -.20), (1.14, -.85, -.34), 7, .46, .14, .8)), tooth)

    # ---- jaw: it juts out below, two pairs of tusks curve up from it
    hinge = np.array((0, -.15, -.35))
    b.part("Jaw", "Head", "part", "snap", tuple(at(*hinge)))
    open_ = lambda *q: h(*[move(s, rot=(21, 0, 0), about=hinge) for s in q])                                        # noqa: E731
    jaw = F.skin(open_(hull([(1.30, .15, -.42), (1.10, .10, -1.05), (1.26, -1.0, -.42), (1.08, -2.5, -.40), (.90, -2.45, -.92), (.48, -3.32, -.36), (.42, -3.22, -.74), (.80, -1.0, -1.24)], True)), 130, .05, 1, True)
    a = math.radians(15)
    inside = np.array((0, -math.sin(a), math.cos(a)))
    b.put("Jaw", H.roof(jaw.paint(lambda c, n: np.where((n[:, 2] < -.35)[:, None], ventral(c, n), I.step(.42 + .5 * (I.chance(n) - .5)))), MOUTH, lambda c, n: n @ inside > .8))
    b.solid("Jaw", open_(loft([(0, -.4, -.34), (0, -1.3, -.20), (0, -2.1, -.22), (0, -2.65, -.32)], [(.52, .10), (.50, .13), (.38, .10), (.12, .04)], 6)), (104, 132, 224))
    for path, r in (([(1.06, -2.20, -.55), (1.56, -2.75, -.25), (1.62, -3.05, .60), (1.26, -3.05, 1.50)], .31), ([(1.24, -1.25, -.55), (1.74, -1.60, -.25), (1.86, -1.82, .32), (1.66, -1.88, .86)], .21)):
        for s in (1, -1):
            q = open_(horn([np.array(p) * (s, 1, 1) for p in path], r, 6, 7, up=(0, 1, 0), full=.55))[0]
            o, z = open_((np.array([path[0], path[-1]], float) * (s, 1, 1), []))[0][0]
            b.solid("Jaw", [q], I.tone(o, z, .35, .1, 1.05))
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", open_(*H.teeth((.24, -3.12, -.38), (1.04, -1.1, -.40), 6, -.40, .13, .8)), tooth)

    b.spot("Blow", (0, -.6, 6.0), "Body")
    b.spot("Mouth", at(0, -2.6, -.8), "Jaw")
    b.spot("TailTip", (0, 6.3, 7.4), "Tail")
    b.spot("Ring", mid, "Ring")
    # ---- a hundred years in the deep: coral of gold and snow grew on its brow, its flank
    reef = [(0, (196, 112, 36)), (.55, (255, 190, 66)), (1, (255, 236, 160))]
    b.put("Head", G.coral(at(.62, .20, 1.10), (.55, .10, 1), .95, reef, 5, 2, (255, 255, 246)), studs=False)
    b.put("Body", G.coral((-1.70, .75, 3.95), (-1, .2, .75), 1.0, reef, 5, 3, (255, 255, 246)), studs=False)
    return b
