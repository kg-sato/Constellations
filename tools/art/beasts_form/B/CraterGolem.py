"""CraterGolem, version B: a piece of a moon that stood up. Every rock of it is one closed boulder with wide cut edges; light holds them together in the joints. A chest of two halves with
a heart of crystal between them, fists like wrecking balls, a small head of broken rock over two ridges. Finely cut are its things: crystals, craters with their light, the heart, the crown
of stones, the flag, an iron band with a torn chain.
    python tools/art/turn.py tools/art/beasts_form/B/CraterGolem.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _brutes as B  # noqa: E402
from _blocks import A, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "CraterGolem", "round", 1.0, .84, 3.8, .09
FACE = 4.4
CLOSE = [("ForeR", 5.0, 10, 30), ("Body", 6.4, 2, 0), ("Body", 7.0, 14, 145), ("ShinL", 4.4, 14, 35), ("ForeL", 4.6, 8, 60)]
POSE = {"LegL": (22, 0, 0), "ShinL": (-14, 0, 0), "LegR": (-20, 0, 0), "ArmL": (-30, 0, 0), "ForeL": (-20, 0, 0), "ArmR": (22, 0, 0), "Head": (8, 0, 20), "Jaw": (10, 0, 0)}
SHADE = .75
ROCK = K.fur((214, 216, 232), (168, 170, 192), (116, 120, 154), (76, 80, 116))
PALE, STONE, SHADY = ROCK(.45), ROCK(.12), ROCK(-.55)
SLATE = K.fur((122, 124, 150), (86, 88, 116), (62, 63, 88), (46, 47, 68))                       # dark stone below the ribs, in the limbs and joints: face, chest and shoulders are the only light ones
BONE = ROCK(.55)                                            # the face is the lightest stone of all: grey on grey one had to look for it
BASALT = ((102, 97, 124), (73, 70, 96), (53, 51, 70))
DARK = ((73, 70, 96), (53, 51, 70), (40, 38, 54))
PIT = ((36, 42, 84), (26, 30, 62), (18, 20, 44))
GLOW = (120, 232, 255)
ARMS = {"L": ((2.52, .10, 5.10), (2.92, -.10, 3.42), (3.02, -.62, 1.92), (.02, -.25, -1), (-.3, -1, .1), .75), "R": ((-2.52, .10, 5.10), (-3.10, -.35, 4.02), (-3.18, -1.72, 4.62), (-.08, -.50, 1), (.12, -1, -.35), .30)}


def prepare(b, clay):
    for n in ("Crown", "CrownGlow"):                        # the stones that circle over it hung before its face
        for v in b.pet.parts[n].verts:
            v[2] += .62
    B.shed(b, ("Core", "Crown", "Flag", "Stones", "BodyGlow", "LegLGlow", "LegRGlow", "ArmLGlow", "ArmRGlow", "ForeLGlow", "ForeRGlow"), ("Body", "Arm", "Fore", "Shin"))
    b.pet.parts["Stones"].uvs = [False] * len(b.pet.parts["Stones"].uvs)
    X.drop(b, "BodyGlow", lambda mid, col: mid[1] < -.3)    # the old crack over its breast
    B.face(b, clay, (0, -.92, 5.92), 1.18, 0, (0, .10, -.20), 0, (.355, -.74, .15), (.30, -.95, .04), DARK[1], .25, .155)


# ------------------------------------------------------------------------------------------------ the creature

def rock(f, c, half, top, lean, spin, tone, foot=.10):
    """a broken block that grows out of the skull: c = its middle, half = half its size at the foot, top = its height over c, lean = how much its top climbs to x and to y,
    foot = where it starts, for each rock another height"""
    r = K.turn((0, 0, spin))
    ring = lambda k, z, slope: [f.at(r @ A((x, y, 0)) + (*c, z + slope * (lean[0] * x + lean[1] * y))) for x, y, _ in X.square(A((0, 0, 0)), A((1, 0, 0)), A((0, 1, 0)), half[0] * k, half[1] * k, .24 * min(half) * k)]     # noqa: E731
    f.clay.form(f.part, [ring(1, foot, 0), ring(.90, top - .13, 1), ring(.72, top, 1)], tone)


def crater(f, at, r, top, c, lean):
    """a ring wall with a dark floor on the sloping top of a rock"""
    n = X.unit((-lean[0], -lean[1], 1))
    x = X.unit(np.cross((0, 1, 0), n))
    y, o = np.cross(n, x), A((*at, top + lean[0] * (at[0] - c[0]) + lean[1] * (at[1] - c[1])))
    ring = lambda q, h: [f.at(o + (x * np.cos(a) + y * np.sin(a)) * q * r + n * h) for a in np.pi / 4 * (np.arange(8) + .5)]                   # noqa: E731
    f.clay.form(f.part, [ring(1.08, -.05), ring(1.0, .02), ring(.82, .10), ring(.64, .095), ring(.50, .0)], [STONE, STONE, PALE, SHADY], solid=False)
    f.clay.form(f.part, [ring(.60, -.03), ring(.60, .022)], PIT)


def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, BONE, rows=B.APE["skull"], wide=.98)
    K.cheeks(f, BONE, rows=B.APE["cheek"], wide=.98, high=1.07)
    K.jaw(j, BONE, rows=B.APE["jaw"], wide=1.02, high=1.04)
    # two heavy ridges, each a stone of its own: they fall to the nose, a notch between them, and end at the temples inside the width of the skull
    B.tube(f, [(.045, -.90, .37), (.18, -.90, .47), (.46, -.74, .60), (.58, -.40, .64)], [(.07, .05), (.13, .12), (.14, .13), (.09, .08)], (0, -.5, 1), PALE, twin=True)
    # the skull behind them is broken rock of four heights, no block wider than the head
    rock(f, (-.22, -.02), (.36, .31), .92, (.12, .78), -8, STONE)
    rock(f, (.31, .04), (.28, .36), .80, (-.18, .12), 10, ROCK(.20), .06)
    rock(f, (.02, .29), (.46, .21), .88, (.10, -.60), 5, ROCK(-.12), .14)
    rock(f, (.09, -.46), (.25, .20), .66, (.10, .24), 5, ROCK(.12), .18)
    crater(f, (-.22, -.03), .205, .92, (-.22, -.02), (.12, .78))
    B.eyes(b, clay, BONE, None, DARK, PIT, None, -14, -13, .96)                                 # its brows are the two ridges
    B.tube(f, [(0, -.84, .26), (0, -.98, .06), (0, -.98, -.10)], [(.09, .06), (.16, .11), (.15, .07)], (0, -1, .1), BASALT)
    for x, h, w in ((.14, .20, .09), (.40, .34, .10)):      # stone teeth of the under jaw
        y = -1.0 + .6 * x * x
        clay.tube("JawFace", [j.at((x, y, -.36)), j.at((x, y - .02, -.34 + h * .55)), j.at((x * .97, y, -.34 + h))], [(w * j.k, .09), (w * .92 * j.k, .085), (w * .50 * j.k, .045)], (0, -1, 0), ((236, 238, 248), (208, 210, 226), (164, 166, 190)), twin=True)
    clay.tube("HeadGlow", [f.at((0, .30, -.62)), f.at((0, .34, -.20))], [(.40, .34), (.46, .40)], (0, -1, 0), (GLOW,) * 3)       # light instead of a neck


def sculpt(b, clay):
    head(b, clay)
    # hips, two stones of a belly, the two halves of the chest, the back in one slab, a collar over the heart
    clay.tube("Body", [(0, .10, 1.86), (0, .10, 2.14), (0, .08, 2.52), (0, .08, 2.76)], [(.66, .46), (1.02, .70), (.98, .66), (.60, .42)], (0, -1, 0), SLATE())
    clay.tube("Body", [(0, .12, 2.60), (0, .16, 3.60)], [(.50, .40), (.60, .44)], (0, -1, 0), BASALT)
    clay.tube("Body", [(.48, -.06, 2.76), (.52, -.12, 2.96), (.54, -.10, 3.26), (.52, 0, 3.44)], [(.32, .30), (.46, .50), (.46, .50), (.30, .32)], (0, -1, 0), SLATE(.15), twin=True)
    clay.tube("Body", [(1.02, -.16, 3.28), (1.14, -.32, 3.72), (1.24, -.36, 4.50), (1.24, -.24, 5.10), (1.08, -.02, 5.52)], [(.44, .42), (.66, .76), (.77, .90), (.74, .80), (.44, .46)], (0, -1, 0), STONE, twin=True)
    clay.tube("Body", [(0, .74, 3.28), (0, .86, 3.80), (0, .92, 4.90), (0, .62, 5.52)], [(.90, .28), (1.48, .46), (1.62, .54), (1.00, .40)], (0, 1, 0), SLATE(.1))
    clay.tube("Body", [(-.86, -.34, 5.34), (-.42, -.72, 5.24), (.42, -.72, 5.24), (.86, -.34, 5.34)], [(.16, .16), (.27, .26), (.27, .26), (.16, .16)], (0, -.3, 1), PALE)
    B.vein(clay, "Body", "BodyGlow", [(.72, 0, 5.02), (1.02, 0, 4.72), (.92, 0, 4.36), (1.26, 0, 4.06), (1.18, 0, 3.72)], .055, (GLOW,) * 3)
    B.vein(clay, "Body", "BodyGlow", [(1.02, 0, 4.72), (1.40, 0, 4.66), (1.62, 0, 4.86)], .045, (GLOW,) * 3)
    for tag, (o, e, w, down, palm, curl) in ARMS.items():
        x = 1 if tag == "L" else -1
        o, e, w = (A(q, float) for q in (o, e, w))
        clay.tube("Arm" + tag, [o + (-.10 * x, 0, -.80), o + (0, 0, -.42), o + (.02 * x, 0, .30), o + (-.04 * x, 0, .78)], [(.52, .52), (.94, .92), (.96, .94), (.54, .54)], (0, -1, 0), STONE)
        m, u = (o - (0, 0, .4)) * .42 + e * .58, X.unit(e - o)
        clay.tube("Arm" + tag, [m - u * .46, m - u * .18, m + u * .18, m + u * .40], [(.32, .32), (.46, .46), (.46, .46), (.30, .30)], (0, -1, .2), SLATE())
        d, n = X.unit(w - e), np.linalg.norm(w - e)
        clay.tube("Fore" + tag, [e + d * n * .12, e + d * n * .40, e + d * n * .76, e + d * n * 1.0], [(.38, .38), (.72, .70), (.80, .77), (.58, .56)], (x, -.35, .1), BASALT)
        B.hand(clay, "Fore" + tag, w + d * .14, down, palm, x, 1.50, 4, curl, 1.0, (BASALT, BASALT, DARK), None)
    for tag, x, y in (("L", 1, -.30), ("R", -1, .22)):
        clay.tube("Leg" + tag, [(.90 * x, y * .25, 2.26), (.95 * x, y * .35, 2.04), (1.02 * x, y * .5, 1.74), (1.05 * x, y * .6, 1.52)], [(.34, .36), (.55, .58), (.55, .58), (.36, .38)], (0, -1, 0), SLATE())
        clay.tube("Shin" + tag, [(1.17 * x, y + .06, 1.16), (1.18 * x, y + .02, .92), (1.20 * x, y - .10, .34), (1.20 * x, y - .10, .0)], [(.42, .44), (.60, .62), (.70, .74), (.66, .70)], (0, -1, 0), BASALT)
        for q in (-1, 0, 1):
            clay.tube("Shin" + tag, [(1.20 * x + q * .43, y - .60, .24), (1.20 * x + q * .43, y - .98, .22), (1.20 * x + q * .43, y - 1.22, .15)], [(.19, .22), (.205, .215), (.15, .13)], (0, 0, 1), DARK)
        B.vein(clay, "Shin" + tag, "Crack" + tag, [(1.86 * x, y - .30, .98), (1.86 * x, y - .10, .72), (1.86 * x, y - .30, .50), (1.86 * x, y - .06, .22)], .050, (GLOW,) * 3, way=(x, 0, 0))
        B.vein(clay, "Shin" + tag, "Crack" + tag, [(1.0 * x, -1, .98), (1.24 * x, -1, .80), (1.10 * x, -1, .58)], .045, (GLOW,) * 3)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    K.spark(b, b.eye, b.look, .030)                         # crystals, craters, heart, crown, flag and stones are the carved ones
    # ---- an iron band with a lock round one forearm and the chain it tore
    e, w = (A(ARMS["L"][i], float) for i in (1, 2))
    d = X.unit(w - e)
    b.put("ForeL", B.shackle(w - d * .52, w - d * .10, (.35, -1, 0), .76, .73), studs=False)
    p = w - d * .30 + (.84, 0, 0)
    X.LEAN[0] = 2
    b.put("ForeL", X.chain([p, p + (.08, 0, -.34), p + (.08, -.08, -.80), p + (.04, .06, -1.16)], .46, .30, .064, "iron", (1, 0, 0)), studs=False)
    X.LEAN[0] = 0


if __name__ == "__main__":
    K.main(sys.modules[__name__])
