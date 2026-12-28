"""SlumberKoala, version B: it walks in its sleep and takes the village with it. A hunched giant under a cape of long violet hair, arms down to its knees, one of them groping ahead like a
sleepwalker's; bowls of ears with white tufts, a nose like a shield, eyes half shut, tusks, two horns bent like young moons. Finely cut are its things: the belt with the moon, the
lantern of sleep, the small moons of its dream.
    python tools/art/turn.py tools/art/beasts_form/B/SlumberKoala.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _brutes as B  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "SlumberKoala", "slit", .85, 1.0, 3.4, .12
FACE = 5.4
CLOSE = [("ForeR", 4.6, 10, 30), ("Body", 6.4, 2, 0), ("Body", 7.0, 14, 145), ("LegL", 4.4, 14, 35), ("EarL", 4.4, 6, 20)]
POSE = {"LegL": (24, 0, 0), "ShinL": (-14, 0, 0), "LegR": (-22, 0, 0), "ArmL": (-30, 0, 0), "ForeL": (-20, 0, 0), "ArmR": (22, 0, 0), "Head": (8, 0, 20), "Jaw": (-10, 0, 0), "EarL": (0, 16, 0), "EarR": (0, -16, 0)}
SHADE = .75
FUR = K.fur((212, 192, 255), (164, 138, 228), (112, 86, 184), (68, 50, 130))
LIGHT_, COAT, SHADY = FUR(.50), FUR(.06), FUR(-.45)
PALE = K.fur((250, 246, 255), (222, 212, 246), (170, 156, 216), (118, 102, 172))
HAZE = PALE(.15)
NIGHT = ((94, 74, 156), (66, 50, 124), (42, 30, 88))
NOSE = ((84, 64, 142), (54, 40, 106), (36, 26, 76))
PIT = ((34, 24, 62), (26, 18, 50), (18, 12, 36))
LILAC = ((250, 226, 250), (236, 204, 240), (196, 160, 214))
GUM = ((144, 58, 122), (112, 40, 96), (76, 26, 70))
NAIL = ((250, 246, 255), (226, 216, 246), (172, 156, 214))
HORN = [(0, (100, 76, 158)), (.35, (190, 160, 196)), (.70, (246, 224, 196)), (1, (255, 250, 226))]
GLOW = (255, 226, 120)
ARMS = {"L": ((1.78, -.06, 4.12), (2.34, .30, 2.95), (2.42, -.62, 1.92), (.05, -.30, -1), (-.25, .9, -.1)), "R": ((-1.78, -.06, 4.12), (-2.36, -.02, 3.10), (-2.12, -1.50, 2.86), (.12, -1, -.18), (0, -.2, -1))}


def prepare(b, clay):
    B.shed(b, ("Lantern", "Dreams", "BodyGlow"), ("Body",))
    X.drop(b, "Body", lambda mid, col: col[0] < .92 * col[2])        # the old hair; belt and buckle stay
    X.shift(b, "Dreams", lambda mid, col: True, (0, 0, -.42))        # the drops hang under their moons
    B.face(b, clay, (0, -.92, 4.82), 1.62, 8, (0, -.20, -.20), 15, (.42, -.80, .13), (.36, -.92, .06), NOSE[1], .33, .18)


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, COAT, rows=B.APE["skull"], wide=1.06)
    K.cheeks(f, COAT, rows=B.APE["cheek"], wide=1.10)
    K.lips(f, HAZE, rows=B.APE["lip"])
    K.jaw(j, HAZE, rows=B.APE["jaw"], high=.86, wide=.96)
    f.add((0, -.56, -.235), (.40, .34, .02), tone=GUM, bev=0)
    j.add((0, -.58, -.255), (.42, .38, .03), tone=GUM, bev=0)
    # a brow that hangs low over sleepy eyes; the nose, a shield from the brow to the lip
    K.brow(f, LIGHT_, ((.04, -.92, .36), (.26, -.90, .41), (.56, -.70, .47), (.86, -.34, .46)), .15, .11)
    B.eyes(b, clay, COAT, SHADY, NOSE, PIT, GLOW, -8, -10, .94)
    B.tube(f, [(0, -.80, .40), (0, -.99, .22), (0, -1.09, -.02), (0, -1.02, -.16)], [(.10, .05), (.17, .10), (.215, .12), (.13, .06)], (0, -1, .1), NOSE)
    f.add((.105, -1.195, -.055), (.050, .03, .034), (0, 0, 12), PIT, twin=True, bev=0)
    # tusks out of the under jaw, small teeth
    B.fang(j, [(.33, -.92, -.36), (.42, -1.04, -.12), (.44, -1.02, .10), (.41, -.95, .30)], .095, "JawFace", slim=(1, .80, .46))
    B.teeth(j, (.075, -.99, -.29), (.20, -.98, -.29), 2, .12, .055, "JawFace")
    B.teeth(f, (.16, -.94, -.17), (.30, -.88, -.18), 2, -.13, .062, "HeadFace")
    # ears: bowls with a pale hollow, white tufts hang out of them, dark hair stands round the rim
    o, y = A((1.34, .06, .36)), A((0, 1.0, 0))
    e = K.Frame(clay, "EarL", f.at((0, 0, 0)), R=f.R, twin=True, k=f.k)
    B.tube(e, [(.52, .12, .28), (.95, .10, .34), (1.20, .10, .36)], [(.22, .16), (.28, .16), (.24, .12)], (0, -1, 0), COAT, twin=True)
    clay.tube("EarL", [f.at(o + y * t) for t in (.20, .06, -.08, -.15)], [(r * f.k, r * f.k) for r in (.52, .72, .72, .60)], f.R @ A((0, 0, 1.0)), COAT, cut=.586, twin=True)
    clay.tube("EarL", [f.at(o + y * t) for t in (-.10, -.175)], [(r * f.k, r * f.k) for r in (.54, .48)], f.R @ A((0, 0, 1.0)), LILAC, cut=.586, twin=True)
    for i, a in enumerate(np.radians((62, 22, -18, -58))):
        d = f.R @ A((np.cos(a), .10, np.sin(a)))
        p = f.at(o) + d * .58 * f.k
        clay.lock("EarL", [p, p + d * .38 + (0, 0, -.08), p + d * .54 + (.02, .04, -.40)], (0, -1, .4), .36, .10, (COAT, LIGHT_), slim=(1, .60), twin=True)
    for i, (x, z) in enumerate(((1.02, .66), (1.22, .46), (1.02, .24), (1.30, .16))):
        p = f.at((x, -.12, z))
        clay.lock("EarL", [p, p + A((.10, -.16, -.42)), p + A((.20 - .1 * (i % 2), -.08, -1.02 + .10 * (i % 2)))], (0, -1, .1), .20, .08, (HAZE, HAZE), slim=(1, .60), twin=True)
    # horns between the ears, one long piece each
    c = F.curve([f.at(p) for p in ((.30, .10, .52), (.66, .06, 1.02), (1.06, .0, 1.42), (1.24, -.10, 2.00), (1.02, -.18, 2.56))], 7)
    clay.tube("Horns", c, [(r * f.k, r * f.k) for r in (.27, .26, .24, .215, .185, .15, .105, .03)], (0, -1, .1), [tuple(F.ramp(HORN, (i + q) / 7) for q in (.9, .5, .0)) for i in range(7)], twin=True, cut=.42)
    # a forelock over the brow, whiskers before the shoulders
    B.tuft(clay, "Head", [f.at((x, -.10, .60)) for x in (-.34, -.12, .12, .34)], ((0, -.40, .18), (0, -.82, -.10)), (0, -.4, 1), .22, (COAT, LIGHT_), slim=(1, .60))
    B.tuft(clay, "Head", [f.at((x, .30, .56)) for x in (-.40, -.14, .14, .40)], ((0, .46, -.10), (0, .84, -.90)), (0, .6, 1), .27, (COAT, COAT), slim=(1, .70))
    for y_, z, long in ((-.18, .10, 1.10), (-.16, -.20, 1.05)):
        p = f.at((.66, y_, z))
        clay.lock("Head", [p, p + A((.36, -.06, -.26)) * long, p + A((.44, -.02, -.94)) * long], (.6, -1, .2), .27, .09, (HAZE, HAZE), slim=(1, .60), twin=True)


def sculpt(b, clay):
    head(b, clay)
    B.trunk(clay, ((.50, 1.48, .88, .72, .20), (.48, 1.90, 1.14, .92, .28), (.40, 2.42, 1.28, 1.04, .32), (.26, 3.00, 1.38, 1.08, .34), (.08, 3.60, 1.56, 1.02, .34), (-.16, 4.22, 1.50, .88, .32), (-.40, 4.70, .98, .66, .20)),
            (HAZE, HAZE, COAT, COAT, COAT, COAT))
    # the cape: long hair from the nape over the back, a white bib under the chin
    down = (0, .16, -1)
    B.pelt(clay, "Body", (((0, .40, 2.70), 1.42, 1.10), ((0, .10, 3.62), 1.66, 1.10), ((0, -.20, 4.46), 1.54, .96)), 1.62, ((COAT, LIGHT_), (COAT, COAT)), down, n=8, reach=106, lift=7)
    for z, y, xs, long in ((3.72, -.92, (-.42, -.14, .14, .42), 1.02), (4.20, -1.02, (-.56, -.28, 0, .28, .56), 1.05)):
        B.tuft(clay, "Body", [(x, y + .25 * x * x, z) for x in xs], ((0, -.10, -.50 * long), (0, .02, -long)), (0, -1, .1), .20, (HAZE, HAZE), slim=(1, .60))
    for tag, (s, e, w, down, palm) in ARMS.items():
        x = 1 if tag == "L" else -1
        s, e, w = (A(q, float) for q in (s, e, w))
        d, u = B.arm(clay, tag, s, e, w, (.70, .50, .56, .42), (LIGHT_, COAT, SHADY), (COAT, COAT, NIGHT), bare=False), X.unit(e - s)
        B.pelt(clay, "Arm" + tag, ((s + (e - s) * .30, .66, .66), (s - u * .36, .76, .76)), 1.22, ((COAT, LIGHT_), (COAT, COAT)), u, n=7)
        B.pelt(clay, "Fore" + tag, ((e + (w - e) * .16, .58, .58),), 1.30, ((COAT, LIGHT_),), d + (0, .01, -.12), n=7, lift=8)
        B.tuft(clay, "Fore" + tag, [e + A((.26 * (i - 1) * x, .26, .20)) for i in range(3)], ((.10 * x, .34, -.36), (.16 * x, .46, -1.12)), (0, 1, .3), .24, (COAT, LIGHT_), slim=(1, .60))
        B.hand(clay, "Fore" + tag, w, down, palm, x, 1.16, 4, .55, .92, (COAT, NIGHT, NIGHT), (NAIL,), nail=1.0 if x > 0 else 1.25)
    for tag, x, y in (("L", 1, -.18), ("R", -1, .16)):
        B.limb(clay, tag, (.76 * x, .34, 1.92), (1.10 * x, -.06 + y, 1.18), (1.13 * x, .16 + y, .56), (.60, .50, .42), (LIGHT_, COAT, SHADY), bare=False)
        B.pelt(clay, "Leg" + tag, (((.92 * x, .20, 1.76), .62, .62),), .86, ((COAT, LIGHT_),), (.25 * x, -.25, -1), n=7, lift=8)
        B.foot(clay, "Shin" + tag, 1.18 * x, -.12 + y, (-.36, 0, .36), .175, NIGHT, (NAIL,), wide=.56, long=1.12, high=1.15, hook=1.3)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    K.spark(b, b.eye, b.look, .038)                         # belt, moon, lantern and dreams are the carved ones


if __name__ == "__main__":
    K.main(sys.modules[__name__])
