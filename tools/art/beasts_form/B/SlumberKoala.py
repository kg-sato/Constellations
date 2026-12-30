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
ARMS = {"L": ((1.22, .02, 3.42), (1.92, .16, 2.62), (2.34, -.92, 2.34), (.30, -.95, -.80), (-.25, .6, -.9)), "R": ((-1.22, .02, 3.42), (-1.98, -.08, 2.72), (-1.72, -1.28, 2.58), (.10, -1, -.30), (0, -.3, -1))}
MOVED = 1.0                                                 # a koala: a great round head on a short body (the owner, 30 December: "Doesnt look like a koala")
HEAD = (0, -.70, 4.62)


def prepare(b, clay):
    B.shed(b, ("Lantern", "Dreams", "BodyGlow"), ("Body",))
    X.drop(b, "Body", lambda mid, col: col[0] < .92 * col[2])        # the old hair; belt and buckle stay
    X.shift(b, "Dreams", lambda mid, col: True, (0, 0, -.42))        # the drops hang under their moons
    for n, q in dict(Head=(0, -.20, 4.3), HeadFace=(0, -.20, 4.3), HeadGlow=(0, -.20, 4.3), Jaw=(0, -1.2, 3.95), JawFace=(0, -1.2, 3.95), EarL=(1.60, -.2, 5.75), EarR=(-1.60, -.2, 5.75), Horns=(0, -.5, 6.0),
                     ArmL=ARMS["L"][0], ForeL=ARMS["L"][1], ArmR=ARMS["R"][0], ForeR=ARMS["R"][1]).items():
        b.pet.parts[n].pivot = type(b.pet.parts["Body"].pivot)(q)
    X.shift(b, "Dreams", lambda mid, col: True, (0, 0, .30))
    X.shift(b, "DreamsGlow", lambda mid, col: True, (0, 0, .30))
    for n, q in dict(HandL=(2.6, -1.8, 1.7), HandR=(-1.65, -2.3, 2.3), Mouth=(0, -2.75, 4.0)).items():
        b.emit[n] = type(b.emit[n])(q)
    B.face(b, clay, HEAD, 2.24, 4, (0, -.20, -.20), 15, (.43, -.76, .12), (.36, -.92, .06), NOSE[1], .33, .18)


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, COAT, rows=B.APE["skull"], wide=1.06)
    K.cheeks(f, COAT, rows=B.APE["cheek"], wide=1.10)
    K.lips(f, HAZE, rows=B.APE["lip"])
    K.jaw(j, HAZE, rows=B.APE["jaw"], high=.66, wide=.72, long=.80)
    f.add((0, -.56, -.235), (.40, .34, .02), tone=GUM, bev=0)
    j.add((0, -.44, -.255), (.28, .28, .03), tone=GUM, bev=0)
    # a brow that hangs low over sleepy eyes; the nose, a shield from the brow to the lip
    K.brow(f, LIGHT_, ((.04, -.92, .36), (.26, -.90, .41), (.56, -.70, .47), (.86, -.34, .46)), .15, .11)
    B.eyes(b, clay, COAT, SHADY, NOSE, PIT, GLOW, -8, -10, .94)
    B.tube(f, [(0, -.80, .40), (0, -.99, .22), (0, -1.09, -.02), (0, -1.02, -.16)], [(.10, .05), (.17, .10), (.215, .12), (.13, .06)], (0, -1, .1), NOSE)
    B.nostrils(f, .105, -.055, .050, .034, PIT, 12)
    # tusks out of the under jaw, small teeth
    B.fang(j, [(.33, -.92, -.36), (.42, -1.04, -.12), (.44, -1.02, .10), (.41, -.95, .30)], .095, "JawFace", slim=(1, .80, .46))
    B.teeth(j, (.075, -.99, -.29), (.20, -.98, -.29), 2, .12, .055, "JawFace")
    B.teeth(f, (.16, -.94, -.17), (.30, -.88, -.18), 2, -.13, .062, "HeadFace")
    # ears: bowls with a pale hollow, white tufts hang out of them, dark hair stands round the rim
    o, y = A((1.12, .06, .40)), A((0, 1.0, 0))
    e = K.Frame(clay, "EarL", f.at((0, 0, 0)), R=f.R, twin=True, k=f.k)
    B.tube(e, [(.48, .12, .34), (.80, .10, .38), (1.02, .10, .40)], [(.20, .15), (.24, .14), (.20, .11)], (0, -1, 0), COAT, twin=True)
    clay.tube("EarL", [f.at(o + y * t) for t in (.20, .06, -.08, -.15)], [(r * f.k, r * f.k) for r in (.38, .52, .52, .44)], f.R @ A((0, 0, 1.0)), COAT, cut=.586, twin=True)
    clay.tube("EarL", [f.at(o + y * t) for t in (-.10, -.175)], [(r * f.k, r * f.k) for r in (.40, .36)], f.R @ A((0, 0, 1.0)), LILAC, cut=.586, twin=True)
    # horns between the ears, one long piece each
    c = F.curve([f.at(p) for p in ((.25, .06, .60), (.34, .03, .75), (.42, -.02, .86), (.45, -.07, .97), (.41, -.12, 1.08))], 7)
    clay.tube("Horns", c, [(r * f.k, r * f.k) for r in (.100, .098, .092, .084, .073, .058, .040, .010)], (0, -1, .1), [tuple(F.ramp(HORN, (i + q) / 7) for q in (.9, .5, .0)) for i in range(7)], twin=True, cut=.42)


def sculpt(b, clay):
    head(b, clay)
    clay.forms[:] = [m for m in clay.forms if m.get("maker") != "lipline"]                                    # it lay in crumbs across the steps of the lip
    B.trunk(clay, ((.50, 1.48, .88, .72, .20), (.48, 1.90, 1.14, .92, .28), (.40, 2.42, 1.28, 1.04, .32), (.30, 2.92, 1.32, 1.06, .34), (.14, 3.40, 1.20, .94, .32), (-.06, 3.86, .98, .78, .28), (-.24, 4.20, .74, .60, .20)),
            (HAZE, HAZE, COAT, COAT, COAT, COAT))
    for tag, (s, e, w, down, palm) in ARMS.items():
        x = 1 if tag == "L" else -1
        s, e, w = (A(q, float) for q in (s, e, w))
        d, u = B.arm(clay, tag, s, e, w, (.60, .48, .52, .42), (LIGHT_, COAT, SHADY), (COAT, COAT, COAT), bare=False), X.unit(e - s)
        B.hand(clay, "Fore" + tag, w, down, palm, x, 1.04, 4, .55, .80, (COAT, COAT, SHADY), (((74, 56, 150), (52, 38, 120), (34, 24, 84)),), nail=.80)
    for tag, x, y in (("L", 1, -.18), ("R", -1, .16)):
        B.limb(clay, tag, (.76 * x, .34, 1.92), (1.10 * x, -.06 + y, 1.18), (1.13 * x, .16 + y, .56), (.60, .50, .42), (LIGHT_, COAT, SHADY), bare=False)
        B.foot(clay, "Shin" + tag, 1.18 * x, -.12 + y, (-.36, 0, .36), .175, NIGHT, (NAIL,), wide=.56, long=1.12, high=1.15, hook=1.3)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    K.spark(b, b.eye, b.look, .038)                         # belt, moon, lantern and dreams are the carved ones


if __name__ == "__main__":
    K.main(sys.modules[__name__])
