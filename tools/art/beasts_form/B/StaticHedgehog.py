"""StaticHedgehog, version B "all blocks": a spine-back brute with the mask of a badger. Low wedge of a head, dark fields round the eyes, tusks; behind it a wall of large quills in seven
rows, each one closed piece: night at the root, violet, a yellow point; every fourth point glows. Finely cut are only its broken shackles and chains.
    python tools/art/turn.py tools/art/beasts_form/B/StaticHedgehog.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _heavy as H  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "StaticHedgehog", "slit", 1.0, 1.0, 1.9, .16
FACE = 4.2
CLOSE = [("ShinFL", 3.8, 14, 50), ("Body", 6.0, 10, 90), ("Mane", 6.4, 20, 150), ("ShinHR", 3.8, 14, -60)]
POSE = {"LegFL": (24, 0, 0), "ShinFL": (-18, 0, 0), "LegFR": (-24, 0, 0), "LegHL": (-24, 0, 0), "ShinHL": (18, 0, 0), "LegHR": (24, 0, 0), "Head": (8, 0, 18), "Jaw": (-10, 0, 0), "Mane": (-10, 0, 0)}
SHADE = .75
FUR, SLATE = K.fur((254, 240, 206), (240, 216, 174), (194, 156, 132), (136, 98, 94)), K.fur((130, 120, 176), (86, 80, 124), (52, 47, 82), (30, 27, 50))
CREAM, PALE, SAND, DARK, NIGHT = FUR(), FUR(.35), FUR(-.40), SLATE(), SLATE(-.55)
PIT, GUM = ((26, 22, 40), (22, 18, 34), (16, 13, 26)), ((190, 70, 84), (152, 48, 66), (104, 30, 50))
BONE = ((255, 253, 240), (250, 242, 222), (204, 190, 178))
CLAW = ((92, 84, 124), (62, 55, 90), (38, 34, 60))
VIOLET, YELLOW, LIGHT = H.three((128, 116, 188)), H.three((255, 208, 40), .22, -.20), (255, 232, 60)
P, HEAD_K, HINGE = A((0, -2.2, 1.95)), 1.38, (0, -.32, -.2)
SIGHT, EYES = X.unit((.50, -.86, .14)), A((.43, -.70, .23))
LEGS = {"FL": ((1.02, -1.25, 1.9), (1.38, -1.12, 1.12), (1.42, -1.62, .60), (1.46, -1.98)), "FR": ((-1.02, -1.25, 1.9), (-1.38, -.92, 1.12), (-1.42, -1.22, .60), (-1.46, -1.52)),
        "HL": ((.92, 1.45, 1.7), (1.22, 1.12, 1.05), (1.24, 1.62, .62), (1.28, 1.42)), "HR": ((-.92, 1.45, 1.7), (-1.22, .95, 1.05), (-1.24, 1.40, .62), (-1.28, 1.16))}
YS = (-1.9, -1.2, -.3, .8, 1.8, 2.5)                        # the trunk: places along it, height, half width, half height
ZS, WIDE, HIGH = (1.95, 2.2, 2.32, 2.15, 1.85, 1.6), (.84, 1.24, 1.45, 1.38, 1.08, .55), (.72, 1.04, 1.2, 1.08, .85, .45)


def prepare(b, clay):
    H.clear(b)
    b.head, b.jaw = H.frames(b, clay, P, HEAD_K, 6, HINGE, 22)
    K.eye_place(b, b.head.at(EYES), b.head.R @ SIGHT, .36, .20, NIGHT[1])


def head(b, clay):
    f, j = b.head, b.jaw
    one, two = H.tools(f, CREAM)
    size = dict(wide=1.24, long=.90)
    K.skull(f, CREAM, **size)
    K.cheeks(f, CREAM, wide=1.34, long=.92)
    K.lips(f, PALE, gum=GUM, **size)
    K.jaw(j, CREAM, **size)
    one((0, -.86, -.150), (.25, .54, .02), (0, 0, 0), GUM, bev=0)
    j.add((0, -.78, -.228), (.22, .46, .02), tone=GUM, bev=0)
    # the nose; the dark field round the eye that runs back to the ear; a pale brow over it
    one((0, -1.41, .10), (.16, .10, .10), (0, 0, 0), NIGHT, bev=.05)
    two((.075, -1.520, .10), (.034, .03, .034), (0, 45, 0), PIT, bev=0)
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ SIGHT, DARK), DARK, DARK, NIGHT, PIT, fall=-17, slant=-16, s=1.0)
    clay.tube("Head", [f.at(p) for p in ((.52, -.42, .34), (.56, -.02, .38), (.52, .40, .30))], [(.17 * HEAD_K, .06 * HEAD_K), (.20 * HEAD_K, .08 * HEAD_K), (.12 * HEAD_K, .06 * HEAD_K)], f.R @ A((.8, 0, .6)), DARK, twin=True)
    K.brow(f, PALE, ((.03, -.98, .31), (.20, -.82, .43), (.48, -.52, .58), (.74, -.14, .66)), .125, .09)
    for q, r in ((((.44, .06, .44), (.72, .14, .70), (.92, .22, 1.00)), .17),):        # torn ears that lie against the quills
        clay.tube("Head", [f.at(p) for p in q], [(r * HEAD_K, .06 * HEAD_K), (r * .86 * HEAD_K, .055 * HEAD_K), (r * .22 * HEAD_K, .03 * HEAD_K)], f.R @ A((.2, -1, .3)), DARK, twin=True)
    # two fangs, two tusks that stand out of the lower jaw, a row of teeth between them
    H.horn(f, ((.24, -1.34, -.06), (.25, -1.38, -.28), (.24, -1.32, -.48)), (0, -1, 0), .075, (BONE,), "HeadFace", slim=(1, .76, .12), n=4)
    H.horn(j, ((.21, -1.14, -.34), (.31, -1.26, -.10), (.35, -1.22, .24)), (0, -1, 0), .095, (BONE,), "JawFace", slim=(1, .80, .10), n=4)
    H.teeth(f, "HeadFace", (.32, -1.14, -.13), (.44, -.62, -.20), 4, .20, .052, BONE)
    H.teeth(j, "JawFace", (.27, -.94, -.25), (.34, -.56, -.25), 3, .16, .048, BONE, up=1)


def body(clay):
    under, back = (NIGHT, NIGHT, DARK, CREAM, SAND, SAND), (DARK, DARK, DARK, CREAM, CREAM, SAND)
    for y, tilt in ((-2.15, -14), (-1.75, -10), (-1.2, -5), (-.3, 0), (.8, 5), (1.8, 8), (2.45, 14), (2.80, 18)):
        z, w, h = (float(np.interp(y, YS, q)) for q in (ZS, WIDE, HIGH))
        clay.ring("Body", (0, y, z), w * (.72 if y > 2.6 else 1), h * (.70 if y > 2.6 else 1), .40 if y < 2.4 else .16, back if y < -1.5 or y > 2.6 else under, tilt)
    clay.tube("Body", [(.36, -2.02, 2.30), (.44, -2.10, 1.86), (.40, -1.80, 1.44)], [(.26, .10), (.40, .22), (.28, .12)], (.2, -1, -.1), CREAM, twin=True)      # the breast


def quills(clay, aims):
    """aims = the places where sparks leave the points: the nearest quill reaches exactly there"""
    every, k = [], 0
    for i, (y, long, n) in enumerate(((-1.45, 1.9, 6), (-.95, 2.5, 7), (-.35, 2.5, 6), (.30, 2.4, 7), (.95, 2.2, 6), (1.55, 2.0, 5), (2.10, 1.6, 4))):
        w, h, z = (float(np.interp(y, YS, q)) for q in (WIDE, HIGH, ZS))
        stand = math.radians(74 - 48 * i / 6)
        for q in range(n):
            a = math.radians(-80 + 160 * q / (n - 1))
            lie = stand * (1 - .20 * (a / 1.4) ** 2)       # the lower ones lie back along the flank
            o = X.unit((math.sin(a) / w, 0, math.cos(a) / h))
            d = o * math.sin(lie) + A((0, 1, .1)) * math.cos(lie)
            p, l, r = A((w * math.sin(a), y, z + h * math.cos(a))) - o * .12, long * .92 * (1 + .12 * math.sin(k * 2.3)), .155
            every.append([p, d, l, r, o, k % 4 == 0])
            k += 1
    for aim in aims:
        q = min((q for q in every if len(q) == 6), key=lambda q: np.linalg.norm(q[0] + q[1] * q[2] - aim))
        q[1], q[2] = X.unit(aim - q[0]), float(np.linalg.norm(aim - q[0])) + .05
        q.append(True)
    for p, d, l, r, o, tip, *_ in every:
        H.spine(clay, "Mane", p, d, o, l, r, (NIGHT, VIOLET, YELLOW), "ManeGlow" if tip else None, LIGHT)


def sculpt(b, clay):
    head(b, clay)
    body(clay)
    quills(clay, [A(b.emit[n], float) for n in ("QuillFront", "QuillTop", "QuillBack", "QuillL", "QuillR")])
    for tag, (h, k, w, (x, y)) in LEGS.items():
        front = tag[0] == "F"
        clay.leg(tag, h, k, w, (x, y), (DARK, DARK, SAND, CREAM, (CREAM, CREAM)), s=1.30 if front else 1.22, tuft=False)
        clay.paw("Shin" + tag, x, y, (-.36, -.12, .12, .36), .110, CREAM, CLAW, wide=.46, long=1.0, high=.95, hook=2.4 if front else 1.5)


def gear(b, clay):
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    X.LEAN[0] = 1
    H.eyeline(b, b.head, EYES, SIGHT, .36, .20, LIGHT)
    K.spark(b, b.head.at(EYES), b.head.R @ SIGHT, .038)
    for tag, r, line in (("FL", .46, ((.60, .02, -.02), (.80, .02, -.30), (.88, -.10, -.54), (.92, -.52, -.60), (.72, -1.06, -.60))), ("HR", .42, ((-.54, 0, 0), (-.70, .02, -.28), (-.72, .06, -.56)))):      # nobody keeps it
        _, k, w, _ = LEGS[tag]
        o = A(k) * .28 + A(w) * .72
        put("Shin" + tag, X.shackle(o, A(k) - A(w), r, .36, "iron"), X.chain([o + q for q in line], .34, .23, .05, "iron", (1, 0, 0)))
    X.LEAN[0] = 0


if __name__ == "__main__":
    K.main(sys.modules[__name__])
