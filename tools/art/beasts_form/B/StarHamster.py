"""StarHamster, version B: a hamster that was sent to the stars and came back angry. Heavy cheeks, a badger's mask with a pale blaze, long chisel teeth, one of them broken, one ear torn;
a wide chest in the rest of a suit, one fist on the ground and one in the air. Finely cut are its things: suit, belt, boots, gauntlets, collar with the broken glass, rockets.
    python tools/art/turn.py tools/art/beasts_form/B/StarHamster.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _brutes as B  # noqa: E402
from _blocks import A, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "StarHamster", "round", 1.0, 1.0, 3.6, .13
FACE = 4.6
CLOSE = [("ForeR", 4.4, 10, 30), ("Body", 6.0, 6, 0), ("Body", 7.0, 14, 145), ("LegL", 4.4, 14, 35), ("Tail", 4.0, 14, 160)]
POSE = {"LegL": (24, 0, 0), "LegR": (-22, 0, 0), "ArmL": (-30, 0, 0), "ForeL": (-20, 0, 0), "ArmR": (26, 0, 0), "Head": (8, 0, 22), "Jaw": (-14, 0, 0), "Tail": (0, 0, 22)}
SHADE = .75
FUR = K.fur((255, 184, 98), (244, 136, 48), (188, 86, 32), (122, 48, 26))
LIGHT_, COAT, SHADY = FUR(.50), FUR(.08), FUR(-.45)
PALE = K.fur((255, 250, 236), (255, 236, 204), (228, 178, 128), (170, 110, 76))
CREAM, SAND = PALE(.25), PALE(-.25)
MASK = ((122, 58, 40), (92, 42, 32), (62, 28, 26))
NOSE = ((78, 42, 46), (52, 26, 32), (34, 16, 22))
PIT = ((30, 14, 20), (24, 10, 16), (16, 8, 12))
GUM = ((160, 48, 66), (128, 32, 54), (84, 20, 38))
TONGUE = ((250, 126, 140), (236, 100, 120), (184, 62, 84))
RUBBER = ((78, 86, 118), (54, 60, 86), (28, 32, 52))
SUIT, RUST, NAVY = ((132, 144, 190), (214, 222, 246), (255, 255, 255)), ((150, 70, 26), (246, 152, 62), (255, 206, 130)), ((24, 30, 64), (56, 74, 126), (110, 132, 190))
GLOW = (104, 208, 255)
ARMS = {"L": ((1.60, -.14, 4.42), (2.30, .30, 3.20), (2.16, -.50, 2.18)), "R": ((-1.60, -.14, 4.42), (-2.62, -.02, 3.88), (-2.58, -.86, 4.72))}


def prepare(b, clay):
    X.drop(b, "Body", lambda mid, col: 2.30 < mid[2] < 4.75 and col[0] > 135 and not (np.hypot(mid[0], mid[2] - 3.44) < .74 and mid[1] < -1.1))      # the old suit
    B.shed(b, ("BodyGlow", "Collar", "Jetpack", "ForeLGlow", "ForeRGlow"), ("Body", "Leg", "Arm", "Fore"))
    B.face(b, clay, (0, -.98, 5.36), 1.46, 3, (0, -.32, -.2), 34, (.45, -.74, .24), (.42, -.90, .06), MASK[1], .33, .21)


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    one = lambda c, h, rot=(0, 0, 0), tone=COAT, **k: f.add(c, h, rot, tone, twin=False, **k)                   # noqa: E731
    K.skull(f, COAT, "cat", wide=1.12)
    K.cheeks(f, CREAM, "cat", wide=1.34, high=1.05)         # the pouches of a hamster
    K.lips(f, CREAM, "cat", wide=1.08)
    K.jaw(j, CREAM, "cat", wide=1.14)
    one((0, -.66, -.275), (.30, .40, .02), tone=GUM, bev=0)
    j.add((0, -.62, -.245), (.26, .34, .02), tone=GUM, bev=0)
    # the mask: a pale blaze from the crown to the nose, dark round the eyes, a brow that falls hard
    B.tube(f, [(0, -.34, .55), (0, -.58, .385), (0, -.78, .275), (0, -.98, .195)], [(.12, .04), (.13, .045), (.115, .045), (.105, .04)], (0, -.4, 1), CREAM)
    K.brow(f, LIGHT_, ((.10, -.92, .32), (.28, -.86, .43), (.56, -.64, .56), (.86, -.26, .64)), .13, .10)
    B.eyes(b, clay, MASK, SHADY, NOSE, PIT, GLOW, -16, -14, .92)
    one((0, -1.13, .085), (.155, .09, .095), (8, 0, 0), NOSE, bev=.06)
    f.add((.075, -1.215, .065), (.040, .02, .034), tone=PIT, twin=True, bev=0)
    # two chisels in front, one of them broken, fangs beside them, square teeth behind
    for x, long in ((.097, .42), (-.097, .26)):
        one((x, -1.06, -.16 - long / 2), (.084, .06, long / 2), tone=B.TOOTH, part="HeadFace", bev=0)
    B.fang(f, [(.31, -.94, -.16), (.33, -1.0, -.36), (.31, -.95, -.56)], .080, "HeadFace", slim=(1, .60))
    B.fang(j, [(.17, -.92, -.26), (.19, -.98, -.02), (.18, -.94, .18)], .080, "JawFace", slim=(1, .60))
    B.teeth(j, (.25, -.72, -.24), (.29, -.48, -.24), 2, .14, .060, "JawFace")
    j.add((0, -.56, -.20), (.17, .28, .05), (-4, 0, 0), TONGUE, part="JawFace", bev=.04)
    # round ears, the right one torn
    for s, part, line, w in ((1, "EarL", ((.58, .34), (.70, .54), (.86, .78), (.95, .95)), (.16, .27, .29, .17)), (-1, "EarR", ((.58, .34), (.70, .54), (.84, .72), (.98, .80)), (.16, .26, .24, .09))):
        for y, k, tone in ((.11, 1.0, COAT), (.03, .64, MASK)):
            B.tube(f, [(x * s, y, z) for x, z in line[:4 if k == 1 else 3]], [(q * k, .11) for q in w], (0, -1, 0), tone, part=part)
    # its hair: pale locks behind the cheeks, a ridge from the brow over the skull
    for y, z, long in ((.10, .20, .92), (.14, -.10, 1.0), (.06, -.34, .86)):
        p = f.at((.70, y, z))
        clay.lock("Head", [p, p + A((.42, .26, -.10)) * long, p + A((.62, .56, -.42)) * long], (.8, -.3, .5), .25, .09, (CREAM, CREAM), slim=(1, .60), twin=True)
    B.tuft(clay, "Head", [f.at((x, .02, .60)) for x in (-.22, 0, .22)], ((0, .60, .10), (0, 1.12, -.22)), (0, .2, 1), .22, (COAT, LIGHT_), slim=(1, .60))
    B.tuft(clay, "Head", [f.at((x, -.36, .54)) for x in (-.30, -.10, .10, .30)], ((0, .40, .34), (0, .92, .40)), (0, -.3, 1), .17, (COAT, LIGHT_), slim=(1, .60))


def sculpt(b, clay):
    head(b, clay)
    fur, suit = (COAT,) * 6, (RUBBER,) * 6
    for (y, z, rx, ry, h), tone in zip(((.34, 1.62, .80, .72, .20), (.30, 1.98, 1.04, .90, .24), (.23, 2.40, 1.18, 1.02, .28), (.06, 3.10, 1.34, 1.10, .40), (-.10, 3.86, 1.52, 1.12, .40), (-.24, 4.44, 1.42, 1.02, .30), (-.46, 4.90, 1.10, .84, .24), (-.74, 5.20, .80, .70, .18)),
                                       (fur, suit, suit, suit, suit, fur, fur, fur)):
        clay.ring("Body", (0, y, z), rx, ry, h, tone, 98 if z < 4 else 118)
    B.pelt(clay, "Body", (((0, .26, 2.06), 1.10, .94),), .72, ((COAT, LIGHT_),), (0, .06, -1), n=10, lift=8)      # its fur comes out under the belt
    for tag, (s, e, w) in ARMS.items():
        x = 1 if tag == "L" else -1
        s, e, w = (A(q) for q in (s, e, w))
        d = B.arm(clay, tag, s, e, w, (.54, .46, .58, .43), (LIGHT_, COAT, SHADY), bare=False)
        B.pelt(clay, "Fore" + tag, ((e + (w - e) * .06, .52, .52),), .84, ((COAT, LIGHT_),), d + (0, .01, 0), n=7, lift=9)
        B.tuft(clay, "Fore" + tag, [e + (.24 * (i - 1) * x, .30, .18) for i in range(3)], ((.12 * x, .34, -.24), (.20 * x, .56, -.72)), (0, 1, .4), .22, (COAT, LIGHT_), slim=(1, .60))
    for tag, x, dy in (("L", 1, -.20), ("R", -1, .16)):
        clay.tube("Leg" + tag, [(.66 * x, .24, 2.34), (.80 * x, .16, 1.92), (.96 * x, -.04 + dy, 1.36), (1.0 * x, .02 + dy, .96)], [(.46, .56), (.64, .74), (.58, .64), (.46, .50)], (0, -1, 0), COAT)
    # the tail: a round brush
    clay.tube("Tail", [(0, 1.0, 1.98), (0, 1.46, 1.72), (0, 1.90, 1.82)], [(.20, .20), (.28, .28), (.16, .16)], (0, .3, 1), COAT)
    clay.strands("Tail", (0, 1.26, 1.84), .24, .24, np.arange(7) * 360 / 7, .92, .24, ((COAT, LIGHT_),), back=(0, .95, .10), curl=((.75, .0, .50), (-.10, .0, .50)), thick=.08, slim=(1, .60))


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, b.eye, b.look, .040)
    # ---- what is left of the suit: plates with a rim, one of another colour, one lost
    down = (0, 0, -1)
    for x, z, w, h, m in ((.80, 4.42, .42, .66, SUIT), (.92, 3.66, .34, .62, SUIT), (-.92, 3.66, .34, .62, RUST), (.50, 2.86, .30, .46, SUIT), (-.50, 2.86, .30, .46, SUIT)):
        way = X.unit((.34 * np.sign(x), -1, 0))
        p = max((clay.hit("Body", (x, 0, z - h * t), way) for t in (.1, .5, .9)), key=lambda q: q @ way)
        put("Body", X.plate((p[0], p[1], z) + way * .03, way, down, w, h, m, .08, .10, rivets=z > 4))
    for s, m in ((1, SUIT), (-1, RUST)):
        p = clay.hit("Body", (0, .02, 3.30), (s, 0, 0))
        put("Body", X.plate((p[0] + .03 * s, .02, 3.62), (s, 0, 0), down, .46, .62, m, .08, .10, rivets=False))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
