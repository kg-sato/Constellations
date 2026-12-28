"""SunbaskIguana, version B: the iguana that drank the first sun. A deep narrow head on a raised neck with a sail below its throat, a broad body with flames that hang from the back, a heavy
tail with whorls of thorns. Finely cut are only its things: the half sun of carved stone with its nine spines, the crown of plumes, the shields on its cheeks, the plates of jade, the
cuffs, the stones round its neck, the gold bands and the club of its tail with its blades of black glass.
    python tools/art/turn.py tools/art/beasts_form/B/SunbaskIguana.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _scaled as S  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "SunbaskIguana", "slit", 1.0, 1.08, 3.0, .11
FACE = 6.0
CLOSE = [("ShinFL", 5.0, 14, 50), ("Body", 7.6, 14, 90), ("Tail2", 6.0, 14, 150), ("Neck", 5.6, 0, 40), ("Body", 7.6, 26, 160)]
POSE = {"LegFL": (22, 0, 0), "ShinFL": (-16, 0, 0), "LegFR": (-22, 0, 0), "LegHL": (-22, 0, 0), "ShinHL": (16, 0, 0), "LegHR": (22, 0, 0), "Neck": (4, 0, 12), "Head": (0, 0, 10), "Jaw": (-14, 0, 0), "Tail": (0, 0, 12), "Tail2": (0, 0, 14)}
SHADE = .75
SKIN = K.fur((178, 240, 100), (74, 178, 88), (22, 120, 88), (10, 76, 74))
TOP, HIDE, LOW, PINE = SKIN(.42), SKIN(), SKIN(-.42), SKIN(-.85)
CREAM = ((255, 250, 220), (250, 232, 180), (212, 176, 116))
FIRE = ((255, 176, 72), (250, 136, 40), (206, 88, 28))
RED = ((250, 112, 52), (232, 78, 36), (170, 46, 28))
GOLDEN = ((255, 226, 126), (246, 184, 64), (184, 116, 34))
GLASS = ((190, 160, 250), (112, 82, 180), (60, 40, 112))
BONE = ((255, 254, 238), (250, 244, 220), (206, 192, 160))
GUM, MAW = ((222, 70, 80), (190, 44, 62), (128, 24, 44)), ((160, 30, 50), (120, 20, 38), (80, 12, 28))
PIT = ((34, 22, 44), (24, 14, 32), (16, 10, 22))
LIGHT = (255, 232, 116)
SHINE = (LIGHT,) * 3
P, HEAD_K, TILT, HINGE, GAPE = (0, -3.65, 5.35), 1.70, 10, (0, -.30, -.22), 26
EYES, LOOK, EYE_S = A((.46, -.66, .22)), X.unit((.62, -.78, .06)), 1.3
LEGS = {"FL": ((1.10, -1.35, 2.80), (2.35, -.85, 2.15), (2.25, -1.85, .95), (2.35, -2.25)), "FR": ((-1.10, -1.35, 2.80), (-2.35, -.55, 2.15), (-2.25, -1.25, .95), (-2.35, -1.50)),
        "HL": ((1.02, 1.65, 2.60), (2.40, .95, 2.20), (2.15, 2.45, 1.05), (2.35, 2.05)), "HR": ((-1.02, 1.65, 2.60), (-2.40, 1.25, 2.20), (-2.15, 2.95, 1.05), (-2.35, 2.65))}
LINE = [(0, -2.05, 2.95), (0, -1.45, 2.80), (0, -.55, 2.62), (0, .5, 2.60), (0, 1.4, 2.60), (0, 2.15, 2.55), (0, 2.75, 2.42)]
SIZE = [(w, h, h) for w, h in ((.78, .76), (1.16, .96), (1.36, 1.00), (1.42, 1.02), (1.28, .96), (1.02, .82), (.70, .62))]
NECK = F.curve([(0, -1.55, 2.95), (0, -2.35, 3.60), (0, -2.95, 4.45), (0, -3.45, 5.20)], 6)
THICK = np.linspace(1.06, .76, 7)
TAIL = F.curve([(0, 2.45, 2.45), (.05, 3.40, 2.05), (.45, 4.25, 1.50), (1.25, 4.80, 1.15), (2.15, 4.80, 1.35), (2.75, 4.50, 2.05)], 14)
R = np.interp(np.linspace(0, 1, 15), [0, .3, .7, 1], [.82, .74, .54, .36])
END = X.unit(TAIL[14] - TAIL[13])


def prepare(b, clay):
    for q in b.pet.parts["StoneGlow"].verts:                # the round light behind the tiles came out below its belly
        q.z = max(q.z, 2.6)
    S.start(b, clay, P, HEAD_K, TILT, GAPE, HINGE, EYES, LOOK, EYE_S, EYE, (20, 146, 96), ("Crown", "CrownGlow", "StoneGlow", "Tail2Glow", *["Spine%d" % (i + 1) for i in range(9)]),
            {"Body": lambda m, c: m[2] > 3.15 and abs(m[0]) < .5, "Tail2": lambda m, c: (m - TAIL[14]) @ END > .08})


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    S.face(b, "lizard", HIDE, TOP, GUM, MAW, CREAM, wide=.74, high=1.12, long=1.05)
    S.eye(b, clay, EYES, LOOK, EYE_S, HIDE, HIDE, PINE, PIT, ((.08, -1.06, .34), (.22, -.90, .48), (.48, -.58, .66), (.74, -.10, .72)), TOP, wide=.13, thick=.09)
    S.glint(b, clay, EYES, LOOK, EYE_S, SHINE)
    S.nose(f, -1.47, .165, .16, TOP, PIT, .105)
    for i in range(3):                                      # three marks of fire down its nose
        f.form([(-.66 - .24 * i, .30 - .03 * i, .555 - .105 * i, .02, .02, .004), (-.74 - .24 * i, .30 - .03 * i, .545 - .105 * i, .17 - .03 * i, .15 - .03 * i, .01), (-.82 - .24 * i, .28 - .03 * i, .505 - .105 * i, .02, .02, .004)], FIRE)
    S.tongue(j, RED, -.30, -1.20, .26, -.21)
    S.teeth(f, "HeadFace", [(.09, -1.45, -.18, .22, .048), (.21, -1.36, -.19, .34, .060), (.31, -1.20, -.20, .22, .048), (.38, -1.02, -.22, .30, .056), (.44, -.84, -.24, .20, .046), (.50, -.66, -.25, .18, .044)], BONE, -1)
    S.teeth(j, "Jaw", [(.09, -1.38, -.29, .20, .046), (.20, -1.28, -.27, .32, .058), (.28, -1.08, -.26, .22, .048), (.35, -.88, -.26, .24, .050), (.41, -.68, -.26, .18, .044)], BONE, 1)


def body(clay):
    S.trunk(clay, "Body", LINE, SIZE, (TOP, TOP, HIDE, LOW, CREAM, CREAM))
    S.pod(clay, "Body", [(.70, -2.0, 2.92), (1.08, -1.52, 2.88), (1.10, -.94, 2.80), (.90, -.40, 2.66)], [(.16, .16), (.44, .50), (.44, .48), (.14, .14)], (0, 0, 1), HIDE, twin=True)
    S.pod(clay, "Body", [(.96, .84, 2.64), (1.06, 1.38, 2.66), (.94, 1.98, 2.60), (.66, 2.48, 2.50)], [(.14, .14), (.46, .52), (.42, .48), (.14, .14)], (0, 0, 1), HIDE, twin=True)
    skin = [S.lay(clay, "Body", p, o) for p, o in (((0, -2.2, 2.7), (0, -1, -.6)), ((0, -1.6, 2.0), (0, -.6, -1)), ((0, -.8, 1.6), (0, -.2, -1)), ((0, .1, 1.5), (0, 0, -1)), ((0, 1.0, 1.5), (0, 0, -1)), ((0, 1.9, 1.6), (0, .1, -1)))]
    S.throat(clay, "Body", [p for p, _ in skin], [o for _, o in skin], (.62, .78, .86, .88, .80, .62), (CREAM,), .13)
    for y, q in ((-.78, .90), (-.10, 1.12), (.58, 1.12), (1.24, .86), (2.12, .80)):           # flames that hang from the back over the flanks, each one closed tongue
        line = [S.lay(clay, "Body", (x, y + .05 * i, z), (.75, 0, 1) if i < 2 else (1, 0, .35))[0] for i, (x, z) in enumerate(((.62, 3.4), (.98, 3.4), (1.2, 3.02), (1.2, 3.02 - .34 * q), (1.2, 3.02 - .66 * q)))]
        S.pod(clay, "Body", line, [(.20 * q, .035), (.21 * q, .045), (.17 * q, .05), (.10 * q, .045), (.012, .02)], (1, 0, .6), FIRE, "trap", twin=True)


def neck(clay):
    got = S.spine(clay, "Neck", NECK, THICK * .92, THICK, (TOP, HIDE, CREAM), up=(0, .8, 1), bands=2, step=.05)
    for q in got[1::2]:
        S.scales(clay, q, (52, -52), TOP, wide=.40, long=1.9, way=-1, thick=.09)
    # the sail below its throat: one closed form that runs out thin, three drops of fire at its edge
    near, far = ((-3.70, 4.70), (-3.50, 3.80), (-3.05, 3.05), (-2.30, 2.70)), ((-4.25, 4.35), (-4.35, 3.30), (-3.80, 2.35), (-2.75, 2.05))
    clay.form("Neck", [[(.24, y0, z0), (.17, y0 * .4 + y1 * .6, z0 * .4 + z1 * .6), (.05, y1, z1), (-.05, y1, z1), (-.17, y0 * .4 + y1 * .6, z0 * .4 + z1 * .6), (-.24, y0, z0)] for (y0, z0), (y1, z1) in zip(near, far)],
              [[FIRE, RED, RED, RED, FIRE, FIRE] for _ in range(3)])
    for i, (y, z) in enumerate(((-4.30, 3.95), (-4.16, 2.88), (-3.35, 2.18))):
        d = X.unit((0, -.8 + .35 * i, -.35 - .3 * i))
        S.pod(clay, "Neck", [A((0, y, z)) - d * .10, A((0, y, z)) + d * .20, A((0, y, z)) + d * .58], [(.08, .07), (.17, .10), (.02, .02)], (1, 0, 0), GOLDEN, "dia")


def legs(clay):
    for tag, (h, k, w, (fx, fy)) in LEGS.items():
        x, front = 1 if tag[1] == "L" else -1, tag[0] == "F"
        S.sprawl(clay, tag, h, k, w, (fx, fy), (TOP, HIDE, HIDE, TOP), s=1.18 if front else 1.26)
        clay.paw("Shin" + tag, fx, fy, (-.47, -.16, .16, .47), .138, TOP, GLASS, None, wide=.60, long=1.12, high=1.25, hook=2.4)
        for q in range(2):                                  # a comb of blades behind the elbow
            p = A(k) * (1 - .30 * q) + A(w) * .30 * q + (.06 * x, .26, 0)
            S.blade(clay, "Shin" + tag, p, (.35 * x, 1, .35 - .2 * q), (0, 0, 1), (.74, .54)[q], .20, .09, (HIDE, TOP, CREAM), lean=.5)


def tail(clay):
    got = S.spine(clay, [("Tail", 0, 7), ("Tail2", 7, 14)], TAIL, R, R * .92, (TOP, HIDE, CREAM), bands=3, step=.05)
    for i in (1, 3, 4, 6, 7, 9, 10, 12):                    # whorls of thorns, by turns three and two
        q = got[i]
        three = i % 3 == 0
        for a in (-44, 0, 44) if three else (-26, 26):
            p, o = S.skin(q, a)
            S.blade(clay, q.part, p, o, q.way, (1.0 if a == 0 else .72) * (1 - .035 * i) + .1, .26 * (1 - .03 * i), .11, (RED, FIRE, GOLDEN) if three else (LOW, HIDE, TOP), lean=.6)


def sculpt(b, clay):
    head(b, clay)
    body(clay)
    neck(clay)
    legs(clay)
    tail(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .05)
    JADE, EMBER = ((190, 112, 34), (18, 126, 92), (255, 206, 92)), ((150, 42, 30), (240, 96, 34), (255, 176, 84))
    d, m, l = X.tones("gold")
    for s in (1, -1):
        p, o = S.lay(clay, "Head", f.at((.72 * s, .06, -.20)), f.R @ A((s, -.10, 0)))
        put("Head", G.place(G.jewel(.30, (20, 146, 96), G.GOLD, None, 8), p, o))              # the shield on its cheek
        set_, stone = X.jewel((.44 * s, .46, 3.74), (s, 0, 0), .36, LIGHT, "gold", 8)         # the heart of the stone sun
        put("Body", set_)
        put("StoneGlow", stone)
    rim = ((0, -.05), (.04, .14), (.22, .14), (.28, .07), (.72, .07), (.78, .14), (.96, .14), (1, -.05))
    for tag, (h, k, w, _) in LEGS.items():
        h, k, w, s, front = A(h), A(k), A(w), 1 if tag[1] == "L" else -1, tag[0] == "F"
        a, z = k + (w - k) * .62, k + (w - k) * .90
        put("Shin" + tag, K.sleeve(a, z, (s, 0, 0), .375 if front else .40, .36 if front else .385, [d, l, d, A(EMBER[1]), d, l, d, d], rim))
        o, dn = X.unit((.86 * s, 0, .52)), X.unit((.52 * s, 0, -.86))           # three plates of jade in one line down the outside of the elbow
        p = k - dn * .52
        p = p + o * (max((S.lay(clay, ("Leg" + tag, "Shin" + tag), p + dn * e + A((0, g, 0)), o)[0] - p) @ o for e in (.1, .5, .9) for g in (-.25, 0, .25)) + .03)
        for i in range(3):
            put("Leg" + tag, X.plate(p + dn * .38 * i - o * .03 * i, o + dn * -.12, dn, .50 - .05 * i, .54, JADE, .09, .16 if i == 2 else .06, False, False))
        p = p + dn * .24
        set_, stone = X.jewel(p + o * .10, o, .15, LIGHT, "gold", 8)
        put("Leg" + tag, set_)
        put("Leg" + tag + "Glow", stone)
    stones = (((8, 84, 66), (24, 176, 116), (150, 250, 190)), ((140, 30, 22), (240, 80, 36), (255, 180, 110)), ((92, 140, 24), (170, 236, 70), (240, 255, 170)))
    for c, r in ((NECK[2], .20), (NECK[4] - (0, 0, .10), .17)):                                # two strings of stones round its neck
        way = X.unit(NECK[4] - NECK[2])
        u = X.unit(np.cross(way, (1.0, 0, 0)))
        for i in range(7):
            g = math.radians((i - 3) * 40)
            o = u * -math.cos(g) * (1 if u[1] > 0 else -1) + A((math.sin(g), 0, 0))
            p, n = S.lay(clay, "Neck", c, o)
            put("Neck", X.stud(p + o * .02, o, r, stones[i % 3], 6, .75))
    for i in (2, 5, 8, 11):                                 # bands of gold round its tail
        q = X.unit(TAIL[i + 1] - TAIL[i - 1])
        put("Tail" if i < 7 else "Tail2", K.sleeve(TAIL[i] - q * .13, TAIL[i] + q * .13, (0, 0, 1), R[i], R[i] * .92, [d, m, l, d], ((0, -.05), (.12, .09), (.88, .09), (1, -.05)), .42))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
