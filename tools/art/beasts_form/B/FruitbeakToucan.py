"""FruitbeakToucan, version B: the roc of the jungle, the heaviest of the birds. A night-blue body that leans on its prey, a small broad skull and before it a battering ram, a beak as long as
the body and as high as the head, painted in bands with a saw for its edge. Its wings are boughs with seven great leaves for feathers, leaves are its crest and its tail.
Finely cut are only its things: the bands of gold and the stones on the ram, the horn on its back, the string of glowing fruit, the cuffs on the shanks.
    python tools/art/turn.py tools/art/beasts_form/B/FruitbeakToucan.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _birds as W  # noqa: E402
import _blocks as K  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE = "FruitbeakToucan", "round", 1.0, 1.0, 4.6
RISE, FACE = .11, 7.6
CLOSE = [("ShinL", 4.6, 12, 50), ("Body", 6.6, 10, 150), ("Body", 5.6, 4, 14), ("WingL", 7.6, 8, 10), ("Crest", 5.0, 14, 30)]
POSE = {"WingL": (0, -22, 0), "WingR": (0, 22, 0), "LegL": (22, 0, 0), "ShinL": (-14, 0, 0), "LegR": (-20, 0, 0), "Head": (10, 0, 20), "Tail": (12, 0, 0), "Jaw": (-10, 0, 0)}
SHADE = .75
DOWN = K.fur((104, 132, 232), (58, 76, 164), (36, 46, 112), (20, 24, 66))
NIGHT, BLUE, INK = DOWN(), DOWN(.60), DOWN(-.55)
CREAM = ((255, 250, 226), (252, 238, 200), (222, 190, 146))
SUN = ((255, 234, 116), (255, 212, 66), (228, 150, 40))
MANGO = ((255, 184, 78), (255, 146, 40), (212, 88, 32))
RED = ((242, 92, 66), (218, 54, 46), (150, 26, 42))
DARK = ((76, 60, 96), (46, 36, 64), (26, 20, 42))
SKY = ((130, 222, 252), (74, 190, 240), (40, 126, 196))
SLATE = ((178, 194, 226), (116, 132, 182), (64, 74, 126))
LEAF = [((34, 120, 74), (22, 92, 64), (14, 64, 56)), ((66, 172, 82), (44, 146, 72), (24, 98, 62)), ((130, 214, 88), (96, 190, 76), (48, 130, 64)), ((206, 246, 130), (170, 228, 104), (96, 172, 76))]
FERN = [((36, 112, 92), (24, 88, 78), (14, 60, 62)), ((60, 150, 98), (40, 122, 88), (22, 82, 68))]
PIT = ((86, 20, 34), (64, 14, 26), (42, 8, 18))
TONGUE = ((255, 140, 154), (244, 106, 124), (184, 58, 82))
LIGHT = (255, 232, 84)
GLOW = (LIGHT,) * 3
P, HEAD_K, TILT, HINGE, GAPE = A((0, -1.45, 6.55)), 1.70, 10, A((0, -.30, -.22)), 17
LOOK, EYES, LID = X.unit((.62, -.78, .06)), A((.70, -.36, .18)), (.40, .29, SKY[1])
RAM = ((-.34, .12, .36, .40), (-.92, .25, .44, .43), (-1.56, .19, .41, .38), (-2.12, -.03, .31, .28), (-2.50, -.44, .175, .155), (-2.585, -.86, .04, .04))
LEGS = {"L": (1, -.22), "R": (-1, .24)}
BOUGH = ((.85, -.30, 5.05), (2.35, .40, 6.10), (3.45, -.20, 7.35), (3.85, -.35, 8.05))
STRING = (0, -.98, 5.35), 1.28, 1.10, 38


def prepare(b, clay):
    W.start(b, clay, sys.modules[__name__])


def ram(y):
    """middle, half height and half width of the beak at y"""
    q = A(RAM)
    return [float(np.interp(-y, -q[:, 0], q[:, i])) for i in (1, 2, 3)]


def leaf(clay, part, p, way, long, wide, up, tones, twin=False, bend=.08, veins=0, glow=None):
    """a great leaf in one piece, narrow at its stalk and at its tip; veins = pairs of side veins of light beside the middle one, on both sides of the leaf"""
    p, d = A(p, float), X.unit(way)
    x = X.unit(np.cross(d, up))
    n = np.cross(x, d)
    W.quill(clay, part, p, p + d * long, up, wide, tones, .07, bend=bend, twin=twin, shape=(.20, .82, 1, .74, .06), at=(.20, .48, .78))
    for s in (1, -1) if glow else ():
        on = lambda t, w=0: p + d * long * t + n * (bend * t * t + s * .055) + x * wide * w                      # noqa: E731, B023
        W.quill(clay, glow, on(.10), on(.86), n * s, .035, (GLOW,), .035, twin=twin)
        for i in range(veins):
            for e in (1, -1):
                t = .30 + .24 * i
                W.quill(clay, glow, on(t), on(t + .17, .62 * e * (1 - .2 * i)), n * s, .024, (GLOW,), .03, twin=twin)


def head(b, clay):
    f, j = b.head, b.jaw
    # a skull that is broader than high: the eyes stand beside the ram
    K.skull(f, NIGHT, rows=[(.56, -.26, .34, .38, .32, .12), (.26, -.38, .53, .64, .50, .17), (-.12, -.38, .57, .77, .58, .18), (-.38, -.34, .52, .74, .52, .16), (-.52, -.26, .45, .56, .42, .12)])
    K.cheeks(f, NIGHT, rows=[(-.44, (.16, .60), -.38, -.04, .09), (-.12, (.16, .76), -.42, .0, .12), (.18, (.16, .72), -.40, .0, .12), (.40, (.16, .54), -.32, -.02, .09)])
    # the ram in five painted stretches, one closed piece
    W.bill(f, RAM, (RED, MANGO, SUN, DARK, DARK), cut=.42)
    for i, y in enumerate(np.linspace(-.76, -2.06, 7)):      # its edge is a saw
        z, h, w = ram(y)
        q = .20 if i % 2 else .29
        clay.lock("HeadFace", [f.at((w * .80, y, z - h * .88)), f.at((w * .82, y - .02, z - h * .95 - q * .5)), f.at((w * .80, y - .03, z - h * .95 - q))], f.R @ A((1.0, 0, 0)), .085 * HEAD_K, .05 * HEAD_K, (CREAM,), slim=(1, .55), twin=True)
    K.jaw(j, [RED, MANGO, SUN, DARK], rows=((-.12, -.52, -.23, .37, .36, .11), (-.90, -.55, -.22, .37, .36, .11), (-1.46, -.53, -.24, .29, .28, .08), (-1.94, -.52, -.32, .17, .165, .05), (-2.24, -.53, -.43, .05, .05, .015)))
    j.add((0, -.92, -.212), (.28, .62, .018), tone=PIT, bev=0)
    j.add((0, -.84, -.163), (.17, .50, .040), (-3.4, 0, 0), TONGUE, part="JawFace")
    for i in range(4):
        p = A(((.30, .275, .235, .18)[i], -.80 - .30 * i, -.253))
        clay.lock("JawFace", [j.at(p), j.at(p + (0, 0, .09)), j.at(p + (0, 0, .18))], j.R @ A((1.0, 0, 0)), .075 * HEAD_K, .045 * HEAD_K, (CREAM,), slim=(1, .55), twin=True)
    # bare skin round the eye, orange with a blue rim, under a heavy brow
    W.eye(f, sys.modules[__name__], MANGO, SKY, PIT, -13, 1.24)
    K.brow(f, NIGHT, ((.22, -.60, .50), (.46, -.60, .52), (.84, -.32, .55), (1.04, .10, .62)), .17, .11)
    for x, long in ((0, 2.5), (.42, 2.1), (.86, 1.6)):      # the crown of leaves
        leaf(clay, "Crest", f.at((x * .28, .02 + x * .16, .46 - x * .14)), (x * .95, .95, 1.15 - x * .45), long, .44, (x * .3, -1, .6), LEAF, twin=x > 0, bend=.20, veins=1, glow="CrestGlow" if not x else None)


def body(b, clay):
    # the heaviest breast of all, leaning forward; the back rises to the shoulders
    W.trunk(clay, ((1.96, 3.20, .72, .58, .32, 160), (1.42, 3.40, 1.04, .84, .34, 157), (.82, 3.68, 1.30, 1.06, .36, 150), (.20, 4.06, 1.48, 1.22, .36, 144), (-.32, 4.54, 1.50, 1.22, .36, 134), (-.72, 5.06, 1.36, 1.12, .34, 124),
                   (-.98, 5.58, 1.14, .98, .32, 115), (-1.16, 6.08, .94, .84, .28, 110)), (BLUE, NIGHT, NIGHT, NIGHT, NIGHT, INK))
    clay.tube("Body", [(.60, .02, 5.80), (1.06, -.18, 5.34), (1.14, -.06, 4.72), (.98, .16, 4.16)], [(.22, .14), (.52, .32), (.54, .32), (.24, .14)], (1, 0, .1), NIGHT, twin=True)
    # the bib runs from cream at the throat to red at the belly
    W.breast(clay, ((3.56, 3, .60), (4.12, 4, .62), (4.72, 5, .60), (5.30, 4, .58)), 1.10, ((RED, MANGO), (MANGO, SUN), (SUN, CREAM), (CREAM, CREAM)), y0=-.3)
    for y, z, rx, rz, way, count, step, long in ((1.16, 3.56, 1.12, .92, (0, .94, -.34), 5, 40, 1.35), (.42, 4.02, 1.42, 1.18, (0, .84, -.54), 6, 38, 1.45), (-.30, 4.78, 1.46, 1.20, (0, .70, -.71), 5, 40, 1.45)):
        W.row(clay, "Body", (0, y, z), rx, rz, W.half(count, step), long, (NIGHT, BLUE), way)
    W.fan(clay, lambda H: H.fan((0, 2.1, 3.05), (0, 1, -.30), 1.9, 3, W.ONE, 70), (INK, RED, MANGO))
    for x, long in ((.62, 2.8), (0, 3.3)):                  # the tail of leaves
        leaf(clay, "Tail", (x * .3, 2.05, 3.24 - x * .1), (x, 1.45, -.42), long, .70, (x * .3, .3, 1), LEAF, twin=x > 0, bend=.20, veins=2, glow="TailGlow" if not x else None)


def legs(b, clay):
    for tag, (s, dy) in LEGS.items():
        L, S = "Leg" + tag, "Shin" + tag
        hip, knee, hock, foot = A((.72 * s, .35, 3.35)), A((1.02 * s, -.30 + dy, 2.20)), A((1.02 * s, .42 + dy, 1.05)), A((1.02 * s, -.05 + dy, 0))
        W.thigh(clay, L, s, hip, knee, (.88, .70), NIGHT, ((.42, .72, .92, (NIGHT, RED, MANGO)),), n=7)
        clay.tube(S, [knee + (0, .06, .14), knee * .6 + hock * .4, hock, hock * .4 + foot * .6 + (0, 0, .16), foot + (0, 0, .34)], [(.36, .34), (.30, .28), (.32, .30), (.27, .26), (.32, .30)], (s, 0, 0), SLATE)
        W.foot(clay, S, foot, SLATE, SUN, long=1.28, w=.20, high=.42, hook=1.15)


def wings(clay):
    B = A(BOUGH)
    at = lambda t: A([np.interp(t, range(4), B[:, i]) for i in range(3)])                                       # noqa: E731
    clay.tube("WingL", [B[0] - (B[1] - B[0]) * .10, B[0] * .6 + B[1] * .4, B[1], B[1] * .5 + B[2] * .5, B[2], B[3]], [(.42, .38), (.44, .40), (.36, .34), (.33, .31), (.27, .25), (.12, .12)], (0, -1, .1), INK, twin=True)
    for i, (t, way, long, wide) in enumerate(((2.9, (.45, .10, 1), 2.5, .62), (2.5, (1.0, .16, .62), 3.1, .70), (2.1, (1.15, .24, .10), 3.35, .76), (1.75, (1.05, .34, -.42), 3.2, .76), (1.3, (.82, .44, -.86), 2.9, .74), (.85, (.52, .52, -1.05), 2.55, .70), (.45, (.24, .56, -1.1), 2.1, .62))):
        leaf(clay, "WingL", at(t) + (0, .05 + .06 * i, 0), way, long, wide, (0, -1, .25), LEAF, twin=True, bend=.10, veins=2 if i < 4 else 1, glow="WingLGlow" if i < 5 else None)
    for t, way, long in ((2.45, (.85, .05, .60), 1.65), (1.75, (.95, .15, -.35), 1.75), (.95, (.50, .25, -.90), 1.6)):       # darker leaves over their stalks
        leaf(clay, "WingL", at(t) + (0, -.20, .06), way, long, .72, (0, -1, .25), FERN, twin=True, bend=.12)
    for i, t in enumerate(np.linspace(2.7, .2, 6)):         # feathers over the bough, red with a burning edge
        a = math.radians(np.interp(t, (0, 1, 2, 2.75), (-96, -62, -8, 40)))
        d = A((math.cos(a), -.02, math.sin(a)))
        p = at(t) - d * .34 + (0, -.38 - .02 * i, .02)
        W.quill(clay, "WingL", p, p + d * 1.18, (0, -1, .1), .48, (NIGHT, RED, MANGO), .07, twin=True)
    clay.lock("WingL", [B[3] + (0, .05, -.16), (3.98, -.50, 8.30), (4.06, -.92, 8.24)], (0, 0, 1), .15, .13, (DARK, SUN), slim=(1, .7), twin=True)      # a claw at the bend


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    legs(b, clay)
    wings(clay)


def gear(b, clay):
    from beasts import _gear as G, _s14_tree as Y
    f = b.head
    R = f.R
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    d, m, l = X.tones("gold")
    K.spark(b, f.at(EYES), R @ LOOK, .044)
    W.lit(b, f, sys.modules[__name__], LIGHT)
    # three bands of gold round the ram, a great stone of light on each side, behind it a star
    for y, w in ((-.62, .115), (-1.34, .100), (-1.96, .085)):
        (z0, h, x), (z1, h1, x1) = ram(y + w), ram(y - w)
        a, e = f.at((0, y + w, z0)), f.at((0, y - w, z1))
        put("Head", K.sleeve(a, e, R @ A((0, 0, 1.0)), (x + x1) / 2 * HEAD_K, (h + h1) / 2 * HEAD_K, [d, l, m, l, d, d], cut=.42))
    for s in (1, -1):
        z, h, x = ram(-.98)
        set_, gem = X.jewel(f.at(((x + .005) * s, -.98, z - .02)), R @ A((s, 0, .06)), .40, LIGHT, "gold", 8, R @ A((0, 0, 1.0)), 1.1)
        put("Head", set_)
        put("BeakGlow", gem)
        z, h, x = ram(-1.66)
        b.solid("BeakGlow", [F.gem(f.at(((x + .02) * s, -1.66, z)), R @ A((s, 0, 0)), 4, .36, .10, .10)], LIGHT)
    put("Head", G.horn([f.at(q) for q in ((0, -.62, .58), (0, -1.02, 1.00), (0, -1.62, 1.14), (0, -2.12, .92))], .20 * HEAD_K, [(0, (120, 22, 40)), (.5, (232, 84, 34)), (1, SUN[1])], 5, socket=MANGO[1]))
    # the string of fruit round its neck, two leaves over the great one in the middle
    c, rx, ry, lean = STRING
    put("Body", W.band(c, rx, ry, lean, .20, "leather", "leather", .06))
    T = K.turn((lean, 0, 0))
    green = [(0, LEAF[0][2]), (.5, LEAF[2][1]), (1, LEAF[3][0])]
    for a, r, col in ((180, .42, None), (146, .32, (255, 92, 110)), (-146, .32, (255, 92, 110)), (112, .28, None), (-112, .28, None)):
        g = math.radians(a)
        p = A(c) + T @ A((math.sin(g) * (rx + .12), math.cos(g) * (ry + .12), 0))
        p[1] = min(p[1], clay.hit("Body", (p[0], -.3, p[2] - r), (0, -1, 0))[1] - r * .72)
        fruit = F.bare([F.loft([(p[0], p[1], p[2] + .06 - r * 2.5 * t) for t in (0, .30, .62, .84, 1)], [r * q for q in (.20, .45, 1.0, .88, .35)], 8, (0, 1, 0))])
        fruit.c = [A(col or LIGHT, float) if col is None else F.mix(A(col, float), A((255, 226, 160), float), max(0, F.normal(q)[2]) * .7) for q in fruit.q]
        put("Body" if col else "BodyGlow", fruit)
        for e in (1, -1) if a == 180 else (1 if p[0] > 0 else -1,):
            put("Body", Y.leaf(p + (0, -.04, .02), (.9 * e, -.25, .10), (0, -.4, 1), r * 1.7, r * .60, green, rows=4, veins=0, thick=.03, teeth=0)[0])
    for tag, (s, dy) in LEGS.items():                       # cuffs of painted leather round the shanks
        hock, foot = A((1.02 * s, .42 + dy, 1.05)), A((1.02 * s, -.05 + dy, 0))
        o, w = hock * .56 + foot * .44 + (0, 0, .10), X.unit(hock - foot) * .19
        put("Shin" + tag, K.sleeve(o - w, o + w, (0, -1, 0), .29, .30, [d, l, RED[1], l, d, d]))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
