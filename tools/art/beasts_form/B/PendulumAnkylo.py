"""PendulumAnkylo, version B "all blocks": a living fortress. Wide and low, one closed piece from the neck to the tail; a broad wedge of a head with a beak of brass like bolt cutters, horns at
its corners, a tail that carries a gridiron pendulum. Finely cut are only its things, the clockwork: wheels, blades, chains, plates, pendulum.
    python tools/art/turn.py tools/art/beasts_form/B/PendulumAnkylo.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _heavy as H  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "PendulumAnkylo", "slit", 1.0, 1.0, 2.8, .16
FACE = 6.0
CLOSE = [("ShinFL", 4.6, 12, 50), ("Body", 8.0, 10, 90), ("Tail", 7.0, 16, 150), ("Head", 5.4, 6, 90)]
POSE = {"LegFL": (20, 0, 0), "ShinFL": (-14, 0, 0), "LegFR": (-20, 0, 0), "LegHL": (-20, 0, 0), "ShinHL": (14, 0, 0), "LegHR": (20, 0, 0), "Head": (8, 0, 14), "Jaw": (-12, 0, 0), "Tail": (0, 0, 12), "Tail2": (0, 0, 14)}
SHADE = .75
SKIN = K.fur((108, 206, 200), (40, 140, 148), (18, 82, 104), (10, 46, 68))
TOP, HIDE, LOW, NIGHT = SKIN(.30), SKIN(), SKIN(-.40), SKIN(-.80)
SAND = ((250, 224, 176), (232, 198, 146), (176, 134, 100))
BRASS = [H.three(c) for c in ((150, 88, 44), (206, 138, 62), (240, 188, 96), (255, 232, 170))]
BONE = ((255, 253, 240), (250, 240, 218), (204, 186, 168))
PIT, GUM, TONGUE = ((18, 26, 40), (14, 21, 33), (10, 15, 24)), ((156, 50, 78), (124, 36, 62), (84, 22, 42)), ((248, 130, 148), (232, 100, 122), (176, 62, 86))
LIGHT, LEATHER = (64, 224, 200), ((60, 30, 28), (112, 56, 44), (160, 92, 66))
P, HEAD_K, HINGE = A((0, -3.02, 2.92)), 1.62, (0, -.18, -.24)
SIGHT, EYES = X.unit((.62, -.78, .10)), A((.545, -.58, .20))
LEGS = {"FL": ((1.62, -1.55, 2.35), (2.02, -1.55, 1.36), (1.98, -2.00), .56), "FR": ((-1.62, -1.55, 2.35), (-2.02, -1.20, 1.36), (-1.98, -1.36), .56),
        "HL": ((1.50, 1.75, 2.45), (1.86, 1.40, 1.42), (1.84, 1.72), .60), "HR": ((-1.50, 1.75, 2.45), (-1.86, 1.62, 1.42), (-1.84, 2.08), .60)}
BACK = [(0, 2.95, 2.80), (0, 2.25, 2.92), (0, 1.25, 2.95), (0, .10, 2.86), (0, -1.15, 2.78), (0, -2.05, 2.72), (0, -2.65, 2.75)]
ROUND = [(.92, .70, .70), (1.60, 1.04, .96), (2.10, 1.30, 1.16), (2.18, 1.33, 1.24), (2.00, 1.20, 1.16), (1.54, .98, 1.0), (1.00, .78, .78)]
TAIL, THICK = F.curve([(0, 2.6, 2.90), (.35, 3.9, 2.62), (1.45, 5.20, 2.85), (2.65, 5.55, 4.00), (3.05, 5.25, 5.35)], 12), np.linspace(.84, .30, 13)


def prepare(b, clay):
    every = lambda m, c: True                                                                                   # noqa: E731
    H.clear(b, keep={"Body": lambda m, c: m[2] > 2.05, **{n: every for n in ("LegFL", "LegFR", "LegHL", "LegHR", "Tail", "Tail2")}}, whole=("BodyGlow", "Wheel", "WheelGlow", "Tail2Glow"))
    for tag in LEGS:                                        # the plates lie on the new legs, not in them
        X.shift(b, "Leg" + tag, every, (.13 if tag[1] == "L" else -.13, -.02, 0))
    b.head, b.jaw = H.frames(b, clay, P, HEAD_K, 4, HINGE, 24)
    K.eye_place(b, b.head.at(EYES), b.head.R @ SIGHT, .38, .22, NIGHT[1])


def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, HIDE, rows=H.CERATOPS["skull"], wide=1.14)
    K.cheeks(f, HIDE, "heavy", wide=1.10, long=.80)
    K.lips(f, TOP, rows=H.CERATOPS["lip"], wide=1.12, gum=GUM)
    K.jaw(j, HIDE, rows=H.CERATOPS["jaw"], wide=1.16)
    H.beak(f, j, BRASS[1], PIT, wide=1.10)
    clay.tube("Body", [f.at(p) for p in ((0, .95, -.10), (0, .40, -.08), (0, .05, -.02))], [(1.14, .90), (1.04, .84), (.86, .70)], (0, 0, 1), HIDE)      # the neck
    f.add((0, -.62, -.215), (.36, .34, .02), tone=GUM, twin=False, bev=0)
    j.add((0, -.56, -.270), (.38, .34, .02), tone=GUM, bev=0)
    clay.tube("JawFace", [j.at(p) for p in ((0, -.30, -.26), (0, -.62, -.21), (0, -.92, -.24))], [(.34, .07), (.32, .08), (.14, .04)], j.R @ A((0, 0, 1.0)), TONGUE)
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ SIGHT, HIDE), HIDE, BRASS[2], NIGHT, PIT, fall=-17, slant=-16, s=1.10)
    K.brow(f, BRASS[2], ((.08, -.98, .41), (.26, -.86, .46), (.60, -.56, .58), (.94, -.06, .66)), .155, .10)       # plates of brass instead of brows
    H.horn(f, F.curve([(.52, .10, .30), (1.00, .52, .62), (1.16, 1.06, .84), (1.06, 1.52, 1.16)], 5), (0, 0, 1), .225, BRASS, slim=(1, .94, .80, .60, .36, .05))
    H.horn(f, F.curve([(.58, .08, -.06), (1.20, .34, -.14), (1.52, .80, .0)], 4), (0, 0, 1), .190, BRASS, slim=(1, .92, .70, .40, .05))
    H.horn(f, ((.50, -.12, .48), (.76, .02, .84), (.80, .34, 1.14)), (1, 0, 0), .125, BRASS[1:], slim=(1, .74, .08))
    H.teeth(f, "HeadFace", (.44, -.86, -.20), (.54, -.44, -.28), 4, .16, .060, BONE)
    H.teeth(j, "JawFace", (.36, -.78, -.31), (.42, -.40, -.31), 4, .15, .055, BONE, up=1)
    for i, y in enumerate((.02, .26, .50)):                 # three broad scales behind the forehead, each under the next
        z = (.545, .53, .47)[i]
        f.form([(y - .16, z - .05, z + .05, .24, .19, .03), (y + .10, z - .05, z + .085, .30 - .03 * i, .22 - .03 * i, .04), (y + .16, z - .05, z + .05, .24, .18, .03)], BRASS[1 + i % 2])


def sculpt(b, clay):
    head(b, clay)
    H.barrel(clay, BACK, ROUND, (TOP, TOP, HIDE, HIDE, LOW, SAND))
    H.line(clay, [("Tail", 0, 6), ("Tail2", 6, 12)], TAIL, THICK, [HIDE] * 12, up=(0, -.6, 1), wide=1.04)
    for tag, (h, k, f, r) in LEGS.items():
        H.pillar(clay, tag, h, k, f, r, (TOP, HIDE, HIDE, LOW), SAND, angles=(-52, -18, 18, 52), nails=1.25, deep=1.06)


def gear(b, clay):
    from beasts import _gear as G, _s13_time as T
    f = b.head
    X.LEAN[0] = 3
    K.spark(b, f.at(EYES), f.R @ SIGHT, .042)
    brass = [(0, (96, 50, 30)), (.5, (206, 138, 62)), (1, (255, 218, 134))]

    def wear(part, skin):
        still, lit = G.split(skin, LIGHT)
        b.put(part, still, studs=False)
        if lit.q:
            b.put(part + "Glow", lit, studs=False)
    out = f.R @ X.unit((0, -.42, 1))                        # a wheel with a light on the forehead, a ring in the beak
    at = clay.hit("Head", f.at((0, -.50, .45)), out)
    wear("Head", G.place(T.cog((0, 0, 0), (0, -1, 0), .36, 8, .10, brass, 0), at + out * .06, out, f.R @ A((0, 1, .4))))
    wear("Head", G.place(G.stone(.16, LIGHT), at + out * .22, out))
    wear("Head", G.place(G.earring(.60, brass, light=LIGHT), f.at((0, -1.52, -.20)), f.R @ A((0, -1.0, 0))))
    for tag in ("FL", "FR"):
        _, k, (x, y), r = LEGS[tag]
        t = (1.0 - .15) / (k[2] - .15)
        c = A((x * (1 - t) + k[0] * t, y * (1 - t) + k[1] * t, 1.0))
        b.put("Shin" + tag, X.cuff(c - (r * .90, r * .96, .18), c + (r * .90, r * .96, .18), LEATHER, "gold", .09, .06, stitches=False, buckle=False, rivets=False), studs=False)
    X.LEAN[0] = 0


if __name__ == "__main__":
    K.main(sys.modules[__name__])
