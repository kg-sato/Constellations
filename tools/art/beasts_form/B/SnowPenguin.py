"""SnowPenguin, version B: the warlord of the ice. A tower of a body with a white breast behind a plate of gold and ice, a small head that is all beak and brow, a black hook on the beak,
flippers like scythes with a cutting edge of ice. Finely cut are its things: crown, breastplate, gorget, belt, shoulder plates with their crystals, the edge of the flippers, scarf, banner.
    python tools/art/turn.py tools/art/beasts_form/B/SnowPenguin.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _brutes as B  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "SnowPenguin", "round", 1.0, 1.0, 3.6, .11
FACE = 4.6
CLOSE = [("WingR", 5.4, 10, 30), ("Body", 6.0, 2, 0), ("Body", 7.4, 14, 145), ("LegL", 4.4, 14, 35), ("Head", 5.0, 30, 160)]
POSE = {"LegL": (22, 0, 0), "LegR": (-20, 0, 0), "WingL": (0, -24, 0), "WingR": (0, 24, 0), "Head": (8, 0, 20), "Jaw": (-10, 0, 0), "Tail": (0, 0, 16)}
SHADE = .75
COAT_ = K.fur((86, 124, 214), (46, 72, 146), (26, 40, 94), (14, 22, 58))
TOP, COAT, NIGHT = COAT_(.50), COAT_(.12), COAT_(-.45)
SNOW = K.fur((250, 253, 255), (232, 240, 254), (182, 200, 236), (128, 150, 206))(.10)
GOLD = ((255, 226, 120), (250, 184, 50), (204, 122, 28))
LEATHER = ((255, 196, 76), (240, 152, 34), (182, 98, 22))
BLACK = ((52, 62, 112), (28, 36, 76), (16, 20, 48))
PIT = ((20, 24, 54), (14, 16, 40), (10, 10, 28))
GUM = ((190, 56, 82), (164, 42, 68), (112, 26, 48))
TONGUE = ((250, 134, 152), (242, 108, 130), (190, 70, 94))
NAIL = (((92, 176, 246), (44, 120, 226), (22, 66, 164)), ((172, 228, 255), (112, 196, 250), (58, 128, 216)), ((248, 254, 255), (214, 242, 255), (150, 200, 244)))
GLOW, ICE, ENAMEL = (120, 240, 255), (52, 120, 236), ((18, 28, 74), (44, 84, 186), (110, 156, 240))
RIM = ((.95, 1.35), (1.28, .70), (1.22, -.75), (.55, -1.75), (0, -2.05))


def prepare(b, clay):
    B.shed(b, ("Scarf", "Banner", "BodyGlow"), ("Body", "Wing"))
    B.face(b, clay, (0, -.62, 5.72), 1.28, 6, (0, -.36, -.16), 24, (.43, -.56, .13), (.52, -.85, .08), BLACK[1], .30, .185)


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, COAT, "beak", wide=1.08)
    K.cheeks(f, GOLD, "beak", wide=1.12, high=.96)
    K.lips(f, LEATHER, "beak", wide=1.10, long=1.34)        # the upper beak
    K.jaw(j, LEATHER, "beak", wide=1.02, long=1.30)
    f.add((0, -.96, -.120), (.16, .52, .02), tone=GUM, bev=0)
    j.add((0, -.80, -.190), (.16, .44, .02), tone=GUM, bev=0)
    B.tube(j, [(0, -.42, -.18), (0, -.84, -.12), (0, -1.16, -.15)], [(.10, .04), (.105, .045), (.04, .02)], (0, 0, 1), TONGUE)
    B.tube(f, [(0, -1.40, .14), (0, -1.66, .07), (0, -1.79, -.18), (0, -1.70, -.50)], [(.13, .13), (.125, .13), (.085, .10), (.02, .025)], (0, -1, .3), BLACK)
    K.brow(f, TOP, ((.10, -.92, .26), (.26, -.82, .35), (.54, -.56, .50), (.80, -.10, .60)), .13, .10)
    B.eyes(b, clay, COAT, NIGHT, BLACK, PIT, GLOW, -17, -15, .84)
    B.teeth(f, (.10, -1.36, -.09), (.215, -.74, -.10), 4, -.15, .042, "HeadFace")


def sculpt(b, clay):
    head(b, clay)
    B.trunk(clay, ((.26, .74, 1.04, .84, .18), (.17, 1.26, 1.52, 1.18, .34), (.06, 2.10, 1.76, 1.38, .46), (-.02, 3.00, 1.86, 1.36, .46), (-.12, 3.90, 1.80, 1.20, .42), (-.26, 4.60, 1.40, .98, .30), (-.36, 5.10, .92, .78, .22), (-.42, 5.44, .72, .66, .14)),
            (SNOW, SNOW, COAT, COAT, COAT, COAT))
    clay.tube("Body", [(1.10, -.08, 4.86), (1.62, -.06, 4.50), (1.86, -.04, 3.96), (1.76, .02, 3.40)], [(.40, .18), (.66, .34), (.62, .30), (.34, .12)], (1, 0, .5), COAT, twin=True)
    for tag, x, dy in (("L", 1, -.18), ("R", -1, .14)):
        B.pillar(clay, tag, (.86 * x, .10, 1.36), (.92 * x, .06 + dy * .5, .98), (.96 * x, -.02 + dy, .50), (.70, .58), (TOP, COAT, COAT), bare=False)
        B.foot(clay, "Leg" + tag, .98 * x, -.22 + dy, (-.40, 0, .40), .20, LEATHER, NAIL, wide=.62, long=1.30, high=1.20, hook=1.45, light=GOLD)
    for x, l in ((0, 1.5), (.36, 1.15), (-.36, 1.15)):      # three stiff feathers of a tail, ice at their ends
        clay.lock("Tail", [(x * .6, .80, 1.12), (x * 1.0, 1.2 + l * .35, .82), (x * 1.5, 1.15 + l * .75, .56), (x * 1.8, 1.25 + l * 1.05, .40)], (0, .4, 1), .30, .12, (COAT, COAT, NAIL[1]), slim=(1, .84, .56))
    # flippers: one blade each, a row of broad feathers over the shoulder edge
    c = F.curve([(1.40, -.05, 4.5), (1.82, -.10, 4.45), (2.95, .02, 3.65), (3.55, -.42, 2.40), (3.55, -.95, .95)], 6)
    clay.tube("WingL", c, [(.46, .40), (.62, .50), (.68, .40), (.72, .33), (.66, .27), (.46, .19), (.12, .06)], (1, .35, .4), COAT, twin=True)
    for i, (t, w) in enumerate(((3.6, .30), (2.9, .36), (2.2, .38), (1.5, .36))):
        k = int(t)
        p = c[k] + (c[k + 1] - c[k]) * (t - k)
        d = X.unit(c[min(k + 2, 6)] - c[k])
        o = X.unit(A((1.0, .35, .4)) - d * (A((1.0, .35, .4)) @ d))
        for q in (-1, 1):
            s = np.cross(d, o) * q * w * .78
            clay.lock("WingL", [p + o * .24 + s, p + o * (.44 - .04 * i) + s + d * .55, p + o * (.34 - .03 * i) + s + d * 1.05], o, w, .08, (TOP, COAT) if i % 2 else (COAT, COAT), slim=(1, .72), twin=True)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _ice as I
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    f = b.head
    K.spark(b, b.eye, b.look, .038)
    v = A([tuple(q) for q in b.pet.parts["Body"].verts])    # rivets round the rim of the breastplate; its star lies on the panes
    front = lambda x, z: v[(np.abs(v[:, 0] - x) < .22) & (np.abs(v[:, 2] - z) < .22), 1].min(initial=-1.4)       # noqa: E731
    for x, z in RIM:
        for s in ((1, -1) if x else (1,)):
            p = x * .93 * s, 3.05 + z * .95
            put("Body", X.stud((p[0], front(*p) - .01, p[1]), (.2 * s * (x > .6), -1, 0), .085, "gold", 6))
    star = lambda mid, col: abs(mid[0]) < .2 and 3 < mid[2] < 4                                                 # noqa: E731
    X.shift(b, "BodyGlow", star, (0, front(0, 3.42) - A(X.points(b, "BodyGlow", star))[:, 1].max() + .14, 0))
    for x, dy in ((1, -.18), (-1, .14)):                    # anklets
        a = A((.96 * x, .0 + dy, .90))
        put("Leg" + ("L" if x > 0 else "R"), K.sleeve(a, a - (0, 0, .26), (0, -1, 0), .62, .64, [ENAMEL[0], X.tones("gold")[2], ENAMEL[1], X.tones("gold")[2], ENAMEL[0]], ((0, -.06), (.05, .09), (.30, .06), (.70, .06), (.95, .09), (1, -.06)), cut=.32))
    # ---- the crown: a band of enamel with golden rims, a cap in it, stones, seven crystals, the middle one the highest
    ro = lambda z, r: [(np.sin(q) * (.56 + r), .10 - np.cos(q) * (.62 + r), z) for q in np.arange(12) * np.pi / 6 + np.pi / 12]        # noqa: E731
    d, m, l = X.tones("gold")
    put("Head", B.seat(f, X.rings([ro(.40, -.06), ro(.40, .07), ro(.46, .07), ro(.46, .04), ro(.66, .06), ro(.66, .09), ro(.72, .09), ro(.72, -.04)], [d, l, m, ENAMEL[1], m, l, d, d], loop=True)),
        B.seat(f, X.rings([ro(.50, -.03), ro(.64, -.03), ro(.70, -.20)], [ENAMEL[0], ENAMEL[1]])))
    for x in (-.33, .33):
        set_, stone = X.jewel(f.at((x, -.55 + .10 * abs(x), .56)), f.R @ A((x * .9, -1, 0)), .13, ICE, "gold", 6)
        put("Head", set_, stone)
    for i, q in enumerate((0, 38, 78, 122)):
        w = A((np.sin(np.radians(q)), -np.cos(np.radians(q)), 0))
        I.grow(b, "Head", f.at(w * (.44, .50, 0) + (0, .10, .60)), f.at(w * (.74, .68, 0) + (0, .14 + .1 * (i == 0), .62 + (1.10, .82, .66, .60)[i])), (.20, .16, .14, .14)[i] * f.k, i > 0, n=6 if i == 0 else 5)
    put("HeadGlow", K.stone(f.at((0, -.60, .56)), f.R @ A((0, -1, .05)), .15, GLOW, X.tones("gold")))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
