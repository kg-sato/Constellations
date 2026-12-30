"""CoilSnail, version B: a siege snail. Foot, neck, tail, skull and the copper coil are one closed piece each; the coil winds round a core of light. Finely cut are its things: the
helmet with its horns, the iron skirt and collar, thorns, the electrode and the banner.
    python tools/art/turn.py tools/art/beasts_form/B/CoilSnail.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _soft as S  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "CoilSnail", "slit", 1.0, 1.1, 2.4, .12
FACE, AIM = 4.4, (0, -.2, -.1)
CLOSE = [("Head", 4.6, 6, 70), ("Shell", 5.0, 14, 40), ("Tail", 4.2, 16, 140), ("Body", 6.4, 8, 60), ("Body", 5.0, 4, 0, (0, -1.0, 0))]
POSE = {"Head": (8, 0, 14), "Jaw": (-10, 0, 0), "Tail": (0, 0, 18), "Shell": (0, 0, 40), "EarL": (0, 8, 0)}
SHADE = .75
HIDE = K.fur((255, 220, 158), (236, 162, 96), (176, 92, 58), (106, 50, 42))
SHIELD = ((255, 238, 200), (250, 214, 156), (206, 150, 100))
COPPER = K.fur((255, 198, 130), (226, 128, 62), (146, 68, 42), (86, 38, 32))
GUM = ((178, 58, 66), (150, 44, 56), (104, 26, 40))
PIT = ((44, 32, 46), (34, 24, 38), (22, 14, 26))
P, HEAD_K, TILT, HINGE, GAPE = A((0, -2.55, 3.35)), 1.42, 8, A((0, -.32, -.20)), 24
LOOK, EYES = X.unit((.44, -.88, .10)), A((.42, -.74, .12))
AXIS, TURNS = A((0, .75, 0)), 3.7


def coil(t):
    """a place on the winding: t = 0 at the collar, 1 at the top"""
    k, a = 1 - .74 * t, 2 * math.pi * TURNS * t
    return AXIS + (1.06 * k * math.sin(a), 1.06 * k * math.cos(a), 1.62 + 5.0 * (t - .37 * t * t))


def prepare(b, clay):
    X.drop(b, "Body", lambda mid, col: abs(mid[0]) < .06 and mid[1] < -1.4 and mid[2] < 3.3)                       # the old plates on its throat
    X.drop(b, "Shell", lambda mid, col: np.hypot(mid[0], mid[1] - .75) < .5 and mid[2] < 4.2)                      # the old winding
    b.things = S.keep(b, "Head")
    for n, p in b.pet.parts.items():
        if n in ("Body", "Tail", "Shell", "Head", "Jaw"):
            empty(p, n != "Head")
        elif not n.startswith("Lid"):
            p.uvs = [False] * len(p.uvs)
    R = K.turn((TILT, 0, 0))
    b.head = Frame(clay, "Head", P, R=R, k=HEAD_K)
    J = K.turn((TILT + GAPE, 0, 0))
    b.jaw = Frame(clay, "Jaw", b.head.at(HINGE) - J @ HINGE * HEAD_K, R=J, k=HEAD_K)
    K.eye_place(b, b.head.at(EYES), R @ LOOK, .33, .19, HIDE(-.4)[1])


def head(b, clay):
    f, j = b.head, b.jaw
    # ---- a ram's skull with a blunt nose under the helmet, its cheeks, the jaw
    K.skull(f, HIDE(), rows=[(.42, -.32, .36, .42, .36, .10), (.02, -.34, .44, .58, .46, .13), (-.42, -.30, .42, .55, .42, .12), (-.72, -.22, .32, .43, .32, .09), (-1.02, -.20, .23, .39, .29, .09), (-1.16, -.14, .15, .32, .24, .06)])
    K.cheeks(f, HIDE(), rows=[(-.92, (.10, .37), -.22, .0, .05), (-.60, (.10, .55), -.28, .06, .08), (-.18, (.10, .68), -.38, .10, .10), (.14, (.10, .66), -.36, .08, .10), (.34, (.10, .50), -.26, .04, .07)])
    K.jaw(j, HIDE(-.10), rows=[(-.10, -.56, -.24, .42, .44, .09), (-.50, -.54, -.25, .37, .38, .08), (-.86, -.50, -.25, .29, .30, .06), (-1.06, -.44, -.25, .21, .22, .04)])
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, HIDE()), HIDE(), HIDE(-.3), HIDE(-.5), PIT, fall=-15, slant=-10, s=.94)
    f.add((0, -.60, -.218), (.27, .36, .02), tone=GUM, bev=0)
    j.add((0, -.56, -.240), (.25, .36, .02), tone=GUM, bev=0)
    f.add((.15, -1.155, .05), (.055, .025, .045), (0, 24, 10), PIT, twin=True, bev=0)


def sculpt(b, clay):
    # ---- the foot in one piece, the neck with its pale throat, four plates on it that overlap; the tail
    clay.tube("Body", [(0, 2.50, .50), (0, 1.80, .67), (0, .80, .83), (0, -.30, .83), (0, -1.20, .80), (0, -1.98, .56)], [(.80, .44), (1.12, .62), (1.34, .78), (1.32, .78), (1.10, .75), (.70, .44)], (0, 0, 1), HIDE(-.10))
    neck = [(0, -.50, 1.10), (0, -1.35, 1.65), (0, -1.95, 2.45), (0, -2.35, 3.15)]
    S.trunk(clay, "Body", neck, (1.0, .95, .80, .64), HIDE, SHIELD, (0, 1, .6))
    for i, (y, z, w) in enumerate(((-1.74, .74, .62), (-1.98, 1.34, .62), (-2.36, 1.96, .54), (-2.68, 2.56, .46))):
        p, out = S.seat(clay, "Body", (0, 0, z), (0, -1, -.35))
        S.scute(clay, "Body", p, out, (0, 0, 1), w * .92, .33, (SHIELD,) * 3, ((1, -.10), (1, .07), (.80, .15)))
    S.trunk(clay, "Tail", [(0, 1.95, .52), (0, 2.90, .42), (0, 3.60, .36), (0, 4.15, .52)], (.72, .52, .30, .06), HIDE, SHIELD, deep=.72)
    # ---- the coil: one winding of thick copper that gets thinner to the top
    t = np.linspace(0, 1, 50)
    clay.tube("Shell", [coil(q) for q in t], [(.60 * (1 - .74 * q), .56 * (1 - .74 * q)) for q in t], (0, 0, 1), [COPPER(-.10 + .25 * (i // 3 % 2)) for i in range(49)], cut=.42)
    head(b, clay)


def gear(b, clay):
    f = b.head
    b.put("Head", b.things, studs=False)
    K.spark(b, f.at(EYES), f.R @ LOOK, .040)
    b.put("HeadGlow", K.stone(f.at((0, -.46, .74)), f.R @ A((0, -.35, .94)), .10, (60, 230, 255), ((104, 46, 34), (214, 112, 52), (255, 200, 130))), studs=False)


if __name__ == "__main__":
    S.main(sys.modules[__name__])
