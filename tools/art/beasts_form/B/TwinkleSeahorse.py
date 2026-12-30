"""TwinkleSeahorse, version B: a sea-dragon knight. Neck, body and tail are closed pieces of broad rings that flare over each other like armour, cream plates down the breast, a rolled tail
in coral and violet; a horse's skull with a long snout that widens at its end; fins like wings, closed skins between golden rays. Finely cut are only its things: the lance with its gold and
ribbon, the faceplate, the shoulder guards, the nails, the stars.
    python tools/art/turn.py tools/art/beasts_form/B/TwinkleSeahorse.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _scaled as S  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "TwinkleSeahorse", "slit", 1.0, 1.1, 3.8, .08
FACE = 5.6
MOVED = 1.0                                                 # its lance points up, not far before its nose as that of the carved twin: a box and an effect place of its own
CLOSE = [("FinL", 5.6, 4, 20), ("Body", 5.6, 6, 0), ("Body", 6.0, 8, 90), ("Tail", 3.6, 6, 60), ("Body", 6.6, 12, 160)]
POSE = {"Neck": (8, 0, 10), "Head": (6, 0, 10), "Jaw": (-14, 0, 0), "FinL": (0, 0, -22), "FinR": (0, 0, 22), "Tail": (10, 0, 0)}
SHADE = .75
SKIN = K.fur((255, 168, 190), (244, 92, 142), (190, 42, 112), (118, 24, 90))
TOP, HIDE, LOW, INK = SKIN(.40), SKIN(), SKIN(-.40), SKIN(-.9)
VIO = K.fur((190, 134, 250), (134, 78, 214), (84, 44, 158), (48, 26, 104))
VIOLET, DEEP = VIO(), VIO(-.45)
CREAM = ((255, 252, 246), (252, 236, 224), (222, 182, 184))
GOLD = ((255, 230, 130), (250, 196, 74), (196, 124, 36))
HORN = (((190, 104, 44), (160, 82, 38), (112, 52, 26)), ((236, 158, 52), (218, 136, 38), (160, 90, 26)), GOLD, ((255, 252, 232), (255, 240, 214), (220, 190, 150)))
WEB = [((92, 56, 176), (70, 40, 146), (46, 26, 104)), ((164, 104, 240), (136, 80, 214), (92, 50, 156)), ((255, 140, 184), (236, 104, 164), (176, 66, 128))]
BONE = ((255, 254, 244), (252, 246, 230), (210, 196, 176))
GUM, MAW = ((228, 82, 130), (196, 52, 104), (134, 30, 72)), ((150, 30, 92), (112, 20, 72), (74, 12, 48))
TONGUE = ((255, 160, 190), (246, 118, 158), (186, 68, 112))
PIT = ((46, 16, 60), (32, 10, 46), (22, 6, 34))
LIGHT = (255, 230, 120)
P, HEAD_K, TILT, HINGE, GAPE = (0, -.62, 6.74), 1.36, 11, (0, -.42, -.22), 26
EYES, LOOK, EYE_S = A((.43, -.62, .22)), X.unit((.62, -.78, .06)), 1.1
ROWS = dict(
    skull=[(.54, -.28, .44, .42, .34, .12), (.14, -.36, .60, .60, .42, .17), (-.30, -.32, .60, .56, .38, .15), (-.64, -.18, .45, .40, .26, .11), (-1.04, -.12, .33, .28, .20, .08), (-1.48, -.10, .245, .23, .175, .07),
           (-1.84, -.10, .26, .31, .23, .09), (-2.06, -.09, .23, .31, .21, .08), (-2.18, -.04, .16, .20, .13, .05)],
    cheek=[(-.62, (.10, .42), -.34, .0, .08), (-.24, (.10, .62), -.47, .06, .14), (.12, (.10, .67), -.45, .10, .15), (.44, (.10, .48), -.28, .06, .10)],
    lip=[(-2.16, (.0, .20), -.135, -.01, .04), (-1.92, (.06, .345), -.155, .02, .06), (-1.50, (.05, .262), -.145, .0, .05), (-1.04, (.08, .325), -.185, -.02, .05), (-.66, (.10, .42), -.25, -.07, .05)],
    jaw=[(-.24, -.50, -.22, .34, .40, .10), (-.70, -.45, -.20, .26, .32, .08), (-1.28, -.37, -.185, .175, .22, .06), (-1.74, -.35, -.17, .18, .225, .06), (-1.95, -.29, -.19, .11, .14, .03)])
LINE = F.curve([(0, -.55, 6.62), (0, .22, 6.42), (0, .62, 5.65), (0, .42, 4.72), (0, -.10, 3.85), (0, -.26, 3.0), (0, .12, 2.2), (0, .62, 1.62)], 14)
THICK = np.interp(np.linspace(0, 1, 15), np.linspace(0, 1, 8), [.50, .60, .70, .98, 1.22, 1.14, .84, .60])
ROLL = F.curve([(0, .42, 1.85), (0, .98, 1.22), (0, 1.22, .42), (0, .92, -.38), (0, .12, -.72), (0, -.66, -.34), (0, -.76, .38), (0, -.22, .72), (0, .22, .36), (0, .08, -.02)], 20)
THIN = np.linspace(.66, .18, 21)


def rays(root, tips):
    root = A(root, float)
    return [[root, root * .45 + A(t) * .55 + A(bow), A(t, float)] for t, bow in tips]


SAIL = rays((0, .55, 3.7), [((0, 2.05, 5.75), (0, 0, .10)), ((0, 2.65, 4.75), (0, 0, .10)), ((0, 2.55, 3.65), (0, 0, .06)), ((0, 1.95, 2.75), (0, 0, 0))])
FIN = rays((.80, .05, 4.1), [((2.75, .85, 7.55), (.24, 0, -.05)), ((4.10, 1.05, 6.45), (.12, 0, .12)), ((4.50, 1.25, 4.95), (0, 0, .20)), ((3.85, 1.35, 3.50), (0, 0, .18)), ((2.45, 1.15, 2.60), (0, 0, .10))])
CHEEK = rays((.50, .10, -.10), [((1.22, .62, .72), (.05, 0, .02)), ((1.48, .72, .12), (.03, 0, .04)), ((1.20, .62, -.52), (0, 0, .04))])


def prepare(b, clay):
    S.start(b, clay, P, HEAD_K, TILT, GAPE, HINGE, EYES, LOOK, EYE_S, EYE, (204, 40, 112), ("Ribbon", "Stars", "FinLGlow", "FinRGlow"),
            {"Head": lambda m, c: abs(m[0]) < .12, "HeadGlow": lambda m, c: abs(m[0]) < .12, "Body": lambda m, c: abs(m[0]) > .6 and 4.2 < m[2] < 5.1, "BodyGlow": lambda m, c: m[1] > 0})


# ------------------------------------------------------------------------------------------------ the animal

def fan(clay, part, spines, out, r, twin=False):
    """closed skins between golden rays"""
    S.web(clay, part, spines, WEB, out, .11, .24, .08, twin)
    for a, m, z in spines:
        S.horn(clay, part, [a, m, z + X.unit(z - m) * .10], (1, 0, 0) if abs(out[0]) < .5 else (0, 0, 1), r, (GOLD,), tip=.25, m=4, twin=twin)


def head(b, clay):
    f, j = b.head, b.jaw
    S.face(b, ROWS, HIDE, TOP, GUM, MAW, LOW)
    S.eye(b, clay, EYES, LOOK, EYE_S, HIDE, HIDE, INK, PIT, ((.10, -1.06, .32), (.24, -.86, .46), (.52, -.52, .60), (.76, -.06, .66)), TOP, fall=-17, slant=-15, wide=.14, thick=.09)
    S.nose(f, -2.17, .135, .12, TOP, PIT, .08)
    S.tongue(j, TONGUE, -.40, -1.66, .15, -.15)
    up = f.R @ A((0, -.3, 1.0))
    S.horn(clay, "Head", [f.at(p) for p in ((.32, .08, .44), (.62, .55, .98), (.68, 1.05, 1.62), (.48, 1.30, 2.30))], up, .28, HORN, twin=True)
    S.horn(clay, "Head", [f.at(p) for p in ((.44, .20, .18), (.84, .60, .40), (1.06, 1.08, .78))], up, .19, HORN[1:], m=5, twin=True)
    fan(clay, "Head", [[f.at(p) for p in q] for q in CHEEK], (0, -1, 0), .085, True)
    S.horn(clay, "Jaw", [j.at(p) for p in ((0, -1.58, -.28), (0, -1.70, -.56), (0, -1.52, -.82))], (1, 0, 0), .13, HORN[1:], m=4)
    S.teeth(f, "HeadFace", [(.10, -2.10, -.10, .16, .040), (.24, -1.98, -.12, .40, .064), (.23, -1.70, -.12, .20, .044), (.23, -1.42, -.12, .18, .042), (.27, -1.14, -.14, .20, .044), (.33, -.86, -.18, .18, .042)], BONE, -1)
    S.teeth(j, "JawFace", [(.09, -1.88, -.20, .16, .038), (.17, -1.78, -.18, .28, .050), (.17, -1.48, -.19, .18, .040), (.20, -1.18, -.20, .18, .040), (.25, -.88, -.20, .16, .038)], BONE, 1)


def body(clay):
    got = S.spine(clay, [("Neck", 0, 5), ("Body", 5, 14)], LINE, THICK * 1.04, THICK * 1.06, (TOP, HIDE, LOW), (0, 1, 0), bands=1, step=.13, cut=.50)
    for name, i0, i1, w in (("Neck", 0, 5, .62), ("Body", 5, 13, .58)):      # the cream plates of its breast, one closed flight in neck and body
        idx = range(i0, i1 + 1)
        up = [got[min(i, 13)].up for i in idx]
        S.throat(clay, name, [LINE[i] - u * THICK[i] * 1.03 for i, u in zip(idx, up)], [-u for u in up], [THICK[i] * w for i in idx], (CREAM,), .16)
    for i in (1, 2, 3, 4, 10, 11, 12):                      # thorns of horn down neck and back, where no sail stands
        q = got[i]
        S.blade(clay, q.part, q.z + q.up * THICK[i + 1] * .96, q.up, q.way, (.95, .70, .55)[i % 3], .22, .09, HORN[1:], lean=.6)
    fan(clay, "Body", SAIL, (1, 0, 0), .10)
    fan(clay, "FinL", FIN, (0, -1, 0), .15, True)
    S.pod(clay, "FinL", [(.62, .02, 4.55), (.86, .06, 4.15), (.66, .06, 3.70)], [(.14, .16), (.32, .34), (.14, .16)], (0, 1, 0), VIOLET, twin=True)
    # the tail rolls up under it, rings of coral over violet
    for q in S.spine(clay, "Tail", ROLL, THIN * [1.08 if i % 2 else .98 for i in range(21)], THIN * [1.10 if i % 2 else 1.0 for i in range(21)], lambda i: (DEEP, VIOLET, VIOLET) if i % 2 else (TOP, HIDE, LOW), (0, 1, .6), bands=1, step=.09, cut=.46):
        if q.i % 2 == 0 and q.i < 14:
            k = (1, .62, .8)[q.i // 2 % 3] * (1 - .04 * q.i)
            S.blade(clay, "Tail", q.mid + q.up * q.high * .95, q.up, q.way, .80 * k, .20 * k ** .5, .08, HORN[1:], lean=.7)


def sculpt(b, clay):
    head(b, clay)
    body(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    f = b.head
    S.back(b)
    K.spark(b, f.at(EYES), f.R @ LOOK, .042)
    p, o = S.lay(clay, "Body", (0, -.2, 3.78), (0, -1, .05))
    b.solid("BodyGlow", [F.gem(p + (0, -.06, 0), (0, -1, .05), 4, .60, .20, .17)], LIGHT)       # the star of its heart
    for i in (2, 4, 6, 8, 10, 12):                          # a golden nail on both ends of every second ring
        for s in (1, -1):
            p, o = S.lay(clay, "Neck" if i < 5 else "Body", LINE[i] - (LINE[i] - LINE[i - 1]) * .28, (s, 0, 0))
            b.put("Neck" if i < 5 else "Body", X.stud(p, o, .06 + .035 * THICK[i], "gold"), studs=False)
    for y, z, w in ((-1.72, .27, .19), (-1.98, .25, .21)):  # two golden scales go on from the faceplate to the end of the snout
        b.put("Head", X.scale(f.at((0, y + .30, z + .02)), f.R @ A((0, -.16, 1.0)), f.R @ A((0, -1.0, -.02)), .42 * HEAD_K, w * HEAD_K, "gold", .07), studs=False)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
