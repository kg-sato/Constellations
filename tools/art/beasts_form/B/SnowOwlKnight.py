"""SnowOwlKnight, version B: the last knight of the winter court. The roundest and broadest of the birds, a white barrel with a deep breast and a hump; it mantles, both wings stand before it
like shields of broad feathers with a black bar. Its head is a helmet with an open visor: a cap of steel in one piece, a beak like a lance, a red plume from the comb down the neck.
Finely cut are only its things: the silver wings and studs of the helmet, the cuirass with its stone, belt and tabard, greaves, shoulder plates, the flakes of ice round it.
    python tools/art/turn.py tools/art/beasts_form/B/SnowOwlKnight.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _birds as W  # noqa: E402
import _blocks as K  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE = "SnowOwlKnight", "round", 1.0, 1.0, 3.4
RISE, FACE = .15, 6.4
CLOSE = [("LegL", 4.2, 12, 40), ("Body", 6.0, 10, 150), ("Body", 5.4, 4, 14), ("WingL", 6.6, 8, 10), ("Plume", 4.4, 14, 140)]
POSE = {"WingL": (0, -26, 0), "WingR": (0, 26, 0), "LegL": (24, 0, 0), "LegR": (-20, 0, 0), "Head": (6, 0, 34), "Tail": (12, 0, 0)}
SHADE = .75
SNOW = K.fur((248, 251, 255), (226, 234, 250), (180, 194, 228), (118, 134, 186))
WHITE, MIST, SHADY = SNOW(.45), SNOW(), SNOW(-.45)
BAR = ((86, 96, 138), (56, 64, 102), (34, 40, 70))
FROST = ((226, 248, 255), (168, 226, 252), (104, 176, 230))
STEEL = ((132, 162, 216), (82, 110, 172), (46, 64, 118))
SILVER = ((255, 255, 255), (208, 220, 244), (126, 142, 186))
RED = ((255, 104, 100), (222, 42, 58), (148, 20, 46))
PIT = ((36, 42, 74), (26, 30, 56), (16, 18, 38))
LIGHT = (255, 190, 60)
METAL = ((46, 66, 122), (84, 114, 178), (232, 242, 255))
P, HEAD_K, TILT = A((0, -.78, 5.78)), 2.0, 6
LOOK, EYES, LID = X.unit((.34, -.94, .06)), A((.35, -.60, .03)), (.52, .38, BAR[1])
LEGS = {"L": (1, -.22), "R": (-1, .16)}


def prepare(b, clay):
    W.start(b, clay, sys.modules[__name__])


def head(b, clay):
    f = b.head
    # a round white head; before it the two halves of the face, each one closed shallow dish with a clean rim, a dark one behind it as an outline
    K.skull(f, MIST, rows=[(.60, -.28, .40, .46, .38, .15), (.32, -.44, .54, .66, .52, .20), (-.08, -.46, .58, .72, .56, .20), (-.38, -.42, .52, .64, .48, .16), (-.52, -.34, .44, .52, .38, .13)])
    W.dish(f, (.35, .0), ((.70, -.16), (.845, -.26), (.86, -.34), (.76, -.41)), (BAR, BAR, BAR), top=.46, inner=-.045)
    W.dish(f, (.35, .0), ((.60, -.27), (.735, -.37), (.76, -.44), (.67, -.49), (.30, -.545)), (SILVER, SILVER, SILVER, WHITE), top=.40)
    W.eye(f, sys.modules[__name__], WHITE, BAR, PIT, -15.5, 1.60)
    # the beak: a lance of silver in one piece, the short lower half under it
    W.bill(f, ((-.46, .16, .21, .23), (-.80, .13, .185, .195), (-1.16, .01, .120, .125), (-1.46, -.13, .060, .062), (-1.67, -.27, .010, .010)), (SILVER,) * 4, cut=.62)
    clay.tube("Head", [f.at(q) for q in ((0, -.44, -.18), (0, -.72, -.19), (0, -1.02, -.24))], [(.11 * HEAD_K, .13 * HEAD_K), (.075 * HEAD_K, .09 * HEAD_K), (.02 * HEAD_K, .02 * HEAD_K)], (1, 0, 0), STEEL)
    # the helmet: a cap of steel in one piece that covers brow and nape, a comb along its middle, a brow guard like spread wings
    K.skull(f, STEEL, rows=[(.74, -.20, .30, .50, .40, .15), (.46, -.02, .64, .72, .54, .20), (.02, .20, .79, .82, .58, .20), (-.38, .32, .74, .76, .52, .16), (-.60, .40, .62, .62, .42, .10)])
    clay.tube("Head", [f.at((0, y, z)) for y, z in ((-.62, .56), (-.36, .78), (.02, .84), (.44, .72), (.74, .36))], [(.05 * HEAD_K, .035 * HEAD_K), (.085 * HEAD_K, .045 * HEAD_K), (.09 * HEAD_K, .045 * HEAD_K), (.08 * HEAD_K, .045 * HEAD_K), (.04 * HEAD_K, .035 * HEAD_K)], (1, 0, 0), SILVER)
    K.brow(f, SILVER, ((.02, -.78, .24), (.26, -.74, .36), (.62, -.56, .48), (.92, -.22, .66)), .13, .075)
    # the plume: red feathers from the comb down the neck
    for i in range(5):
        for x in ((0,) if i % 2 else (.10,)):
            W.plume(f, A((x * .5, -.24 + .19 * i, .80 - .045 * i * i * .5)), (x * 1.4, .55 + .20 * i, 1.0 - .29 * i), 1.80 - .10 * abs(i - 2), .30, (RED, RED, ((255, 150, 140), (255, 110, 104), (214, 50, 66))), up=(x * 3, -1, .3), bend=-.22, thick=.09, part="Plume")


def body(b, clay):
    # broad and round: the breast as deep in front as the hump behind
    W.trunk(clay, ((1.06, 1.92, .90, .86, .30, 128), (.70, 2.36, 1.28, 1.30, .34, 118), (.24, 2.96, 1.54, 1.60, .36, 106), (-.04, 3.62, 1.64, 1.70, .36, 97), (-.10, 4.26, 1.54, 1.50, .34, 90), (-.14, 4.84, 1.20, 1.10, .30, 88), (-.22, 5.30, .90, .80, .28, 92)),
            (WHITE, MIST, MIST, MIST, MIST, MIST))
    clay.tube("Body", [(.86, .02, 5.00), (1.26, -.04, 4.62), (1.36, .0, 4.08), (1.22, .10, 3.56)], [(.24, .14), (.54, .30), (.54, .30), (.24, .14)], (1, -.1, 0), MIST, twin=True)
    # the back in four rows, every second one with a black bar
    for i, (y, z, rx, rz, way, count, step, long) in enumerate(((.94, 2.26, 1.16, 1.02, (0, .50, -.87), 5, 40, 1.10), (.42, 2.98, 1.52, 1.44, (0, .40, -.92), 6, 38, 1.25), (.02, 3.76, 1.66, 1.62, (0, .30, -.95), 5, 40, 1.25), (-.10, 4.50, 1.46, 1.36, (0, .36, -.93), 6, 38, 1.15))):
        W.row(clay, "Body", (0, y, z), rx, rz, W.half(count, step), long, (MIST, WHITE) if i % 2 else (MIST, MIST, BAR), way)
    W.breast(clay, ((2.16, 3, .72), (2.80, 4, .72)), 1.10, ((WHITE, WHITE),), y0=-.2, splay=.45)
    W.fan(clay, lambda H: H.fan((0, 1.55, 2.15), (0, 1, -.42), 2.5, 5, W.ONE, 64, up=(0, .42, 1), cover=W.ONE), (MIST, WHITE, BAR, FROST), (MIST, WHITE))


def legs(b, clay):
    for tag, (s, dy) in LEGS.items():
        L, hip, foot = "Leg" + tag, A((.80 * s, .10, 2.20)), A((1.04 * s, -.22 + dy, 0))
        shin = hip * .42 + foot * .58 + (0, .06, .16)
        W.thigh(clay, L, s, hip, shin, (.70, .58), MIST, ((.46, .62, .80, (MIST, WHITE, BAR)), (-.10, .66, .92, (MIST, WHITE))), n=7)
        clay.tube(L, [shin + (0, .02, .30), shin * .5 + foot * .5 + (0, .05, .22), foot + (0, .06, .50), foot + (0, .04, .28)], [(.46, .44), (.42, .40), (.38, .36), (.34, .34)], (s, 0, 0), MIST)
        W.foot(clay, L, foot, STEEL, SILVER, long=1.38, w=.21, high=.42)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    legs(b, clay)
    b.wing = W.wing(clay, lambda H: H.wing((1.10, -.15, 4.75), 5.9, W.ONE, W.ONE, fold=.46, lift=24, pitch=76, sweep_=-34, size=0, seed=3, chord=1.30),
                    dict(flight=(MIST, WHITE, BAR, FROST), over=(MIST,), lead=(WHITE,), under=(MIST,), front=(WHITE,), arm=MIST), arm=.30, n=(8, 6, 5, 6, 5), shape=(.60, .92, 1.02, 1, .60), wide=.70, thick=.07)


def flake(at, out, r):
    """a flake of ice with six arms"""
    o = X.unit(out)
    x = X.unit(np.cross((0, 0, 1), o))
    y = np.cross(o, x)
    star = lambda k, z: [A(at, float) + (x * math.sin(a) + y * math.cos(a)) * r * k * (1 if i % 2 == 0 else .34) + o * z * r for i, a in enumerate(np.arange(12) * math.pi / 6)]      # noqa: E731
    return X.rings([star(.55, -.13), star(1, 0), star(.55, .13)], [(150, 214, 250), (226, 246, 255)])


def gear(b, clay):
    from beasts import _gear as G, _hair as H
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    silver, steel = [(0, (70, 88, 128)), (.5, (150, 172, 210)), (1, (236, 246, 255))], [(0, (32, 44, 84)), (.5, (58, 82, 138)), (1, (112, 146, 206))]
    K.spark(b, f.at(EYES), f.R @ LOOK, .060)
    set_, gem = X.jewel(f.at((0, -.80, .40)), f.R @ A((0, -1, .45)), .17, LIGHT, "gold", 8)      # the stone that holds the brow guard
    put("Head", set_)
    put("HeadGlow", gem)
    for s in (1, -1):                                       # the wings of the helmet: cast feathers, fanned from a rosette
        for i in range(3):
            put("Head", X.scale(f.at((.84 * s, -.02 + .10 * i, .30)), (s, -.12, .15), (.22 * s, .62 + .42 * i, 1 - .36 * i), 1.42 - .26 * i, .21, "silver", .07))
        put("Head", X.stud(f.at((.875 * s, .04, .34)), (s, 0, .1), .20, "gold", 8))
    # the gorget, the cuirass of three plates with a stone, the belt, the red tabard
    front = lambda x, z, w=.3: min(clay.hit("Body", (x + e, -.2, z), (0, -1, 0))[1] for e in (-w, 0, w))        # noqa: E731
    put("Body", W.band((0, -.16, 5.02), 1.12, 1.02, 4, .30, METAL, "silver", .10))

    def lay(x, z1, z0, w, turn=0.0):
        # the breast is round: a flat plate stands off so far that all of it clears the skin, corners too. turn = how far its outer side falls back
        skin = [(e, z, W.touch(clay, "Body", (x + e, -1.6, z), (0, -1, 0), near=1.5)[1]) for e in np.linspace(-w, w, 5) for z in np.linspace(z0, z1, 5)]
        mean = lambda at: np.mean([y for e, z, y in skin if abs(z - at) < .01])                                # noqa: E731
        fall = (mean(z0) - mean(z1)) / (z1 - z0)
        return A((x, min(y - turn * e - fall * (z1 - z) for e, z, y in skin) - .09, z1)), A((0, fall, -1.0))
    for s in (1, -1):
        p, dn = lay(.84 * s, 4.48, 3.44, .46, .34 * s)
        put("Body", X.plate(p, A((.34 * s, -1, 0)) - (0, 0, dn[1]), dn, .48, 1.10, METAL, .08, .12, ridge=False))
    p, dn = lay(0, 4.72, 3.34, .40)
    out = X.unit((0, -1.0, -dn[1]))
    put("Body", X.plate(p + out * .10, out, dn, .62, 1.34, METAL, .10, .24), X.scale(p + out * .22 + dn * .16, out, dn, .86, .38, "silver", .07), *X.jewel(p + out * .32 + dn * .52, out, .20, LIGHT, "gold", 8, long=1.15))
    put("Body", W.band((0, .34, 2.74), 1.62, 1.66, 16, .34, METAL, "silver", .12, 14))
    y = min(front(0, 2.2), front(0, 2.0)) - .10
    put("Body", X.plate((0, y, 2.50), (0, -1, .04), (0, 0, -1), .38, 1.20, ((126, 142, 186), RED[1], (232, 242, 255)), .07, -.14, ridge=False, rivets=False))
    b.solid("Body", [F.gem((0, y - .10, 1.98), (0, -1, .04), 6, .30, .12, .08)], (232, 242, 255))
    e, w = b.wing["elbow"], b.wing["wrist"]
    fore = A((.35, -1, .22))
    for s, tag in ((1, "L"), (-1, "R")):                    # a plate on each wrist and shoulder, a greave on each shin
        m = (lambda q: q) if s > 0 else H.mirror
        plate, gem = G.split(G.place(G.pauldron(.74, silver, steel, 3, light=LIGHT), w + fore * .40, fore, (.2, 0, 1)), LIGHT)
        put("Wing" + tag, m(plate), *([m(gem)] if gem.q else []), m(G.place(G.pauldron(.60, silver, steel, 2), e * .30 + A((1.1, -.15, 4.75)) * .70 + (0, -.46, .16), (.3, -1, .35))))
        y = min(clay.hit("Leg" + tag, (1.04 * s + q, 0, z), (0, -1, 0))[1] for q in (-.2, 0, .2) for z in (.8, 1.1, 1.4))
        put("Leg" + tag, X.plate((1.04 * s, y - .05, 1.46), (0, -1, .06), (0, 0, -1), .34, .80, METAL, .08, .20))
    for x, y, z, q in ((2.05, -.55, 6.75, .44), (-2.15, -.25, 6.45, .38), (-1.35, .9, 7.35, .34), (1.55, 1.0, 7.25, .34)):
        put("Flakes", flake((x, y, z), (x * .3, -1, .1), q))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
