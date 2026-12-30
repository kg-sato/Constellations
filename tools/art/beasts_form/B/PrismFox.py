"""PrismFox, version B "all blocks": a slender fox on the hunt, low before and deep in the chest. A narrow blade of a face with white cheeks that run out into points, ears as tall as
its head and lit from inside. Its mane and its brush are grown from prisms: three square blocks each, turned against each other, from deep water blue to ice. Dark stockings, a dark
saddle with a torn edge, white hair on the breast. Finely cut are only its things: the bag, the girth, the bracers, the setting on its brow.
    python tools/art/turn.py tools/art/beasts_form/B/PrismFox.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

from mathutils import Vector  # noqa: E402

import _blocks as K  # noqa: E402
import _hunters as U  # noqa: E402
from _blocks import A, F, X, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE = "PrismFox", "slit", 1.0, 1.0, 2.4
FACE = 4.4
MOVED = 1.0                                                 # a fox carries its head high, its carved twin crept along like a hyena: own joints, own places for its effects
CLOSE = [("ShinFL", 3.2, 14, 50), ("Body", 5.4, 14, 145), ("Tail", 4.4, 12, 60)]
POSE = {"LegFL": (28, 0, 0), "ShinFL": (-20, 0, 0), "LegFR": (-26, 0, 0), "LegHL": (-24, 0, 0), "ShinHL": (18, 0, 0), "LegHR": (24, 0, 0), "Head": (12, 0, 24), "Jaw": (-10, 0, 0), "Tail": (0, 0, 20)}
SHADE = .75
FUR = K.fur((255, 178, 126), (240, 110, 70), (194, 54, 58), (116, 28, 58))
LIGHT, COAT = FUR(.45), FUR(.06)
WHITE = [((250, 244, 240), (236, 226, 228), (186, 170, 190)), ((236, 226, 228), (216, 204, 212), (164, 148, 176)), ((214, 200, 210), (190, 174, 192), (140, 124, 160))]
PLUM = [((116, 52, 104), (84, 32, 76), (54, 18, 52)), ((92, 36, 82), (66, 24, 62), (42, 14, 42))]
PRISM = [((40, 156, 210), (24, 124, 184), (14, 86, 142)), ((130, 236, 250), (74, 206, 234), (30, 148, 196)), ((236, 254, 255), (200, 244, 252), (130, 208, 232))]
PIT = ((40, 14, 40), (30, 10, 32), (22, 8, 24))
SHINE = ((120, 244, 255),) * 3
CLAW = ((190, 250, 255), (104, 220, 240), (40, 150, 190))
SILVER, LEATHER = ((112, 124, 168), (204, 214, 240), (250, 252, 255)), ((62, 38, 40), (112, 66, 52), (170, 112, 80))
T = dict(light=WHITE[0], coat=COAT, jaw=WHITE[1], nose=PLUM[0], pit=PIT, gum=((176, 40, 80), (140, 28, 64), (98, 18, 48)), tongue=((252, 120, 150), (234, 88, 124), (184, 56, 96)),
         tooth=((255, 253, 246), (250, 246, 236), (210, 204, 206)))
LEG = .90
LEGS = {"FL": ((.70, -1.15, 2.30), (.84, -1.08, 1.32), (.84, -1.72, .62), (.86, -2.06)), "FR": ((-.70, -1.15, 2.30), (-.84, -.66, 1.34), (-.84, -.90, .62), (-.86, -1.12)),
        "HL": ((.58, 1.38, 2.42), (.80, .92, 1.44), (.78, 1.84, .90), (.82, 1.66)), "HR": ((-.58, 1.38, 2.42), (-.80, .66, 1.42), (-.78, 1.36, .84), (-.82, 1.12))}
TAIL = F.curve([(0, 1.75, 2.50), (0, 2.42, 2.58), (0, 3.02, 2.98), (0, 3.40, 3.62), (0, 3.40, 4.32), (0, 3.18, 4.80)], 20)


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith("Lid"):
            empty(p)
    for n, at in dict(Head=(0, -1.86, 3.42), Mane=(0, -1.50, 3.10), Tail=(0, 1.86, 2.52)).items():
        b.pet.parts[n].pivot = Vector(at)
    for n, at in dict(Mouth=(0, -4.2, 2.9), Mane=(0, -1.6, 3.9), TailTip=(0, 4.66, 5.0), TailMid=(0, 4.0, 3.0)).items():
        b.emit[n] = Vector(at)
    b.head, b.jaw = U.heads(b, clay, "Head", (0, -2.40, 3.62), 1.38, (0, -.28, -.18), 21, (.36, -.72, .21), (.52, -.84, .14), PLUM[0][1], (5, 0, 0), wide=.27, high=.14)


def head(b):
    h, j = b.head, b.jaw
    U.face(h, j, T, "snout", w=.80, high=.88, long=.90, teeth=4)
    U.eyes(h, COAT, PLUM[0], PLUM[0], PIT, s=.68, slant=-18)
    U.brow(h, LIGHT, ((.02, -.94, .275), (.16, -.78, .37), (.42, -.46, .50), (.64, -.06, .60)), .110, .075, ends=(.38, 1, .90, .34))
    # cheeks of white hair that run out into points behind the jaw
    for i, (z, long, w) in enumerate(((.02, .74, .17), (-.18, .84, .18))):
        a = A((.34 - .02 * i, -.50 + .06 * i, z))
        h.lock([a, a + A((.24, .34, -.03)) * long, a + A((.40, .80, -.08)) * long, a + A((.46, 1.24, -.10)) * long], (1, -.45, .1), w, .10, (WHITE[0],), slim=(1, .84, .46), twin=True)
    ears = ("EarL", "EarR")
    U.ear_point(h, ears, (.36, .12, .34), (.74, .32, 1.46), (.25, -.92, .22), ([COAT, COAT, COAT, PLUM[0]], PLUM[1]), w=.25)
    h.tube([A((.36, .12, .34)) * (1 - q) + A((.74, .32, 1.46)) * q + X.unit((.25, -.92, .22)) * .085 for q in (.12, .30, .52, .70)], [(.10, .03), (.13, .03), (.09, .03), (.03, .03)], (.25, -.92, .22), SHINE, twin=True, part=("EarLGlow", "EarRGlow"), n=4)
    U.crystal(h.clay, "HeadGlow", h.at((0, -.40, .46)), h.R @ A((0, -.30, 1)), .50, .13, (SHINE,) * 3)          # the shard on its brow


def crystals(clay):
    neck = [(0, -1.40, 2.42), (0, -2.00, 2.50), (0, -2.60, 2.54)]
    U.tail(clay, "Mane", neck, (.74, .66, .54), COAT)
    for k, (y, z, r0, n, long, r) in enumerate(((-2.24, 2.54, .50, 7, 1.05, .19), (-1.86, 2.52, .60, 8, 1.36, .21), (-1.44, 2.48, .68, 7, 1.62, .24))):
        for i in range(n):
            g = math.radians((i - (n - 1) / 2) * 244 / n)
            d = A((math.sin(g), 0, math.cos(g)))
            size = 1 - .28 * abs(i - (n - 1) / 2) / n * 2
            glow = (i, k) in ((2, 1), (4, 0), (5, 2))
            U.crystal(clay, "ManeGlow" if glow else "Mane", A((0, y, z)) + d * r0, d * (.62 + .10 * k) + (0, 1, .12), long * size * (1, .84)[i % 2], r * size ** .5, (SHINE,) * 3 if glow else PRISM)
    # the brush: a stem hidden in prisms that all point to its tip, thickest past the middle
    U.tail(clay, "Tail", TAIL[:18:3], (.24, .32, .34, .20), COAT, up=(1, 0, 0))
    for k, (i, n, r0, long, r) in enumerate(((3, 5, .20, .80, .16), (6, 6, .25, .98, .19), (10, 7, .27, 1.10, .21), (14, 6, .24, 1.06, .21), (17, 5, .15, .88, .18))):
        p, t = A(TAIL[i]), X.unit(A(TAIL[i + 1]) - A(TAIL[i - 1]))
        side = A((1.0, 0, 0))
        up = np.cross(side, t)
        for q in range(n):
            g = 2 * math.pi * (q + .5 * (k % 2)) / n
            d = side * math.cos(g) + up * math.sin(g)
            glow = (q, k) in ((1, 1), (4, 2), (2, 3))
            U.crystal(clay, "TailGlow" if glow else "Tail", p + d * r0, t + d * (.52 - .05 * k), long * (1 if q % 2 else .84), r, (SHINE,) * 3 if glow else PRISM)
    e, t = A(TAIL[19]), X.unit(A(TAIL[19]) - A(TAIL[17]))
    U.crystal(clay, "Tail", e - t * .3, t, 1.12, .23, PRISM)


def body(clay):
    top, saddle = (LIGHT, COAT, COAT, COAT, WHITE[1], WHITE[1]), (PLUM[0], PLUM[0], COAT, COAT, WHITE[1], WHITE[1])
    if getattr(K, "VOXEL", 0):                          # in the look of the game: one clean closed trunk with its neck, its rows stand in _bare_dogs.py
        import _bare_dogs
        _bare_dogs.trunk(clay, PID, COAT)
    else:
        U.trunk(clay, ((-1.66, 2.20, .74, .74, .30, 0, top), (-1.10, 2.06, .95, .90, .32, 0, top), (-.52, 2.08, .92, .84, .32, 3, top), (.04, 2.22, .78, .70, .31, 8, saddle), (.58, 2.38, .66, .58, .30, 7, saddle),
                       (1.10, 2.48, .68, .56, .30, 0, saddle), (1.60, 2.46, .74, .62, .28, -3, saddle), (1.94, 2.42, .52, .46, .20, -8, top)))
        U.muscle(clay, "Body", [(.42, -1.60, 2.62), (.60, -1.06, 2.76), (.62, -.50, 2.66), (.56, .0, 2.50)], .30, .18, (.7, 0, 1), LIGHT)            # shoulder blades
    for i in range(5) if not getattr(K, "VOXEL", 0) else ():                   # the torn edge of the dark saddle
        clay.hair("Body", (.58 + .02 * i, -.02 + .40 * i, 2.58 + .02 * i), (1, 0, .35), (0, .30, -1), .34, .34 + .14 * (i % 2), PLUM[0], 5)
    # white hair on the breast: narrow locks, row over row
    hang = ((.16, 0, .40), (.02, 0, .34), (-.14, 0, .28))
    if not getattr(K, "VOXEL", 0):                                              # in the look of the game _fix_cats.py lays them
        clay.strands("Body", (0, -1.52, 2.30), .66, .56, range(112, 249, 27), 1.10, .22, ((WHITE[1], WHITE[1], WHITE[0]),), back=(0, .12, -1), curl=hang, thick=.05)
        clay.strands("Body", (0, -1.86, 2.44), .54, .44, range(124, 237, 28), 1.00, .20, ((WHITE[0],),), back=(0, .16, -1), curl=hang, thick=.05)
    for s in (1, -1):                                       # a vein of light runs back from the mane
        line = [clay.hit("Body", (0, y, z), (s, 0, 0)) + (.005 * s, 0, 0) for y, z in ((-.62, 2.46), (-.24, 2.34), (.12, 2.42))]
        clay.tube("BodyGlow", line, [(.02, .04), (.05, .045), (.02, .04)], (s, 0, .1), SHINE, n=4)


def sculpt(b, clay):
    U.plain_eyes(b)
    head(b)
    if not getattr(K, "VOXEL", 0):
        crystals(clay)
    body(clay)
    U.legs(clay, LEGS, (LIGHT, COAT, COAT, PLUM[0], PLUM), LEG, CLAW, None, toes=(-.23, 0, .23), w=.105, wide=.36, long=.86, high=.86, hook=1.9)
    for tag, (h, k, w, _) in LEGS.items() if not getattr(K, "VOXEL", 0) else ():
        s = 1 if tag[1] == "L" else -1
        U.crystal(clay, "Leg" + tag, A(h) + ((.26 if tag[0] == "F" else .32) * s, .10, .06), (.45 * s, .9, .75), .66, .15, PRISM)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    h = b.head
    U.spark(b, h)
    put("Head", h.seat(X.rings([X.ring_of(8, A((0, -.40, .515)) + (0, -.05 * z, z), A((1.0, 0, 0)), A((0, 1.0, .3)), r) for z, r in ((-.06, .20), (.06, .20), (.10, .15), (.02, .14))], [SILVER[0], SILVER[2], SILVER[1], SILVER[0]], loop=True)))
    girth, side = K.drape(clay.edges("Body", .30, .56), .30, .56, 1.98, 1.98, .06, LEATHER[1], SILVER[1], .05)
    put("Body", girth)
    for s in (1, -1)[:1]:                                   # the bag in which it carries the light away
        put("Body", G.place(G.satchel(.62, metal=[(0, SILVER[0]), (.5, SILVER[1]), (1, SILVER[2])], scroll=(150, 240, 255)), (s * (side + .04), .43, 2.30), (s, 0, .06)))
    for tag in ("FL", "FR"):
        c, d = U.band(b, tag, LEGS[tag], .62, .17, LEG, U.rims(SILVER, ((90, 96, 160), (44, 46, 92), (22, 22, 48))), U.RIMS)
        n = X.unit(A((0, -1.0, 0)) + d * d[1])
        put("Shin" + tag, *X.jewel(c + n * (.295 * LEG + .04), n, .13, SHINE[0], "silver", 6, up=-d, long=1.2))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
