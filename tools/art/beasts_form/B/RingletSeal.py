"""RingletSeal, version B: a reared, roaring walrus of Saturn's rings. A mountain of muscle in one closed piece with three heavy folds at its neck, pale plates down its breast, two whisker
pads like fists under a dark nose, flippers with five fingers. Finely cut are only its things and its ice: the ring of Saturn, the tusks and claws of ice, the crystals on brow and back, the
harpoon, the barnacles, the gold cuffs.
    python tools/art/turn.py tools/art/beasts_form/B/RingletSeal.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _scaled as S  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "RingletSeal", "round", 1.0, 1.1, 2.8, .12
FACE = 5.6
CLOSE = [("LegFL", 4.6, 14, 50), ("Body", 6.8, 10, 90), ("Body", 6.8, 22, 180), ("Ring", 5.0, 14, 30), ("LegHL", 5.0, 24, 150)]
POSE = {"LegFL": (18, 0, 0), "LegFR": (-18, 0, 0), "LegHL": (0, 0, 12), "LegHR": (0, 0, -12), "Head": (-10, 0, 16), "Jaw": (-14, 0, 0)}
SHADE = .75
SKIN = K.fur((206, 142, 98), (168, 106, 72), (118, 68, 48), (74, 40, 36))
TOP, HIDE, LOW = SKIN(.40), SKIN(), SKIN(-.42)
SAND = K.fur((255, 244, 212), (244, 220, 176), (206, 166, 118), (150, 104, 74))
PALE, CREAM, SHADY = SAND(.40), SAND(), SAND(-.45)
PLATE = ((255, 248, 222), (250, 232, 192), (212, 178, 128))
DARK = ((112, 72, 72), (80, 48, 50), (52, 30, 34))
BONE = ((255, 254, 244), (252, 246, 228), (210, 198, 172))
GUM, MAW = ((226, 92, 116), (196, 64, 90), (134, 38, 64)), ((140, 44, 72), (108, 32, 56), (72, 20, 38))
TONGUE = ((250, 138, 152), (230, 98, 118), (168, 56, 80))
PIT = ((40, 28, 36), (28, 20, 28), (18, 12, 20))
LIGHT, ICE = (140, 226, 255), (44, 104, 224)
P, HEAD_K, TILT, HINGE, GAPE = (0, -2.05, 4.95), 1.30, 4, (0, -.20, -.26), 34
EYES, LOOK, EYE_S = A((.50, -.62, .26)), X.unit((.52, -.85, .08)), 1.1
PADS = [(-.62, (.02, .46), -.34, .04, .10), (-.90, (.012, .66), -.46, .13, .17), (-1.36, (.012, .70), -.48, .14, .19), (-1.60, (.012, .60), -.42, .08, .16), (-1.70, (.02, .44), -.32, .0, .10)]
LINE = [(0, 3.5, .62), (0, 2.7, .82), (0, 1.7, 1.25), (0, .6, 1.75), (0, -.4, 2.45), (0, -1.05, 3.35), (0, -1.45, 4.25), (0, -1.65, 4.75)]
SIZE = [(.44, .37), (.82, .64), (1.26, 1.01), (1.52, 1.36), (1.50, 1.38), (1.24, 1.10), (1.02, .92), (.82, .80)]


def prepare(b, clay):
    ice = lambda m, c: c[2] > c[0]                                                                             # noqa: E731
    S.start(b, clay, P, HEAD_K, TILT, GAPE, HINGE, EYES, LOOK, EYE_S, EYE, (146, 84, 54), ("RingGlow",),
            {"Body": lambda m, c: abs(m[0]) > .3 or m[1] > 0, "Tail": ice, "Head": lambda m, c: m[2] > 4.9, "LegFL": ice, "LegFR": ice, "HeadFace": lambda m, c: abs(m[0]) > .85, "BodyGlow": lambda m, c: True})


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    cat = K.HEADS["cat"]
    S.face(b, dict(skull=cat["skull"], cheek=cat["cheek"], jaw=cat["jaw"]), CREAM, PALE, GUM, MAW, PALE, wide=1.12, high=.96, long=1.0)
    f.form(PADS, PALE)                                      # the whisker pads, two closed fists, with the dark roots of the bristles
    for x, z in ((.20, -.03), (.40, .0), (.55, -.10), (.29, -.22), (.48, -.26)):
        f.add((x, -1.665 + .08 * (x > .45), z), (.034, .045, .034), (0, 45, 0), DARK, twin=True, bev=0)
    f.form([(-.98, .12, .34, .15, .11, .04), (-1.26, .06, .38, .22, .17, .07), (-1.58, .08, .37, .24, .18, .08), (-1.72, .13, .31, .18, .13, .05)], DARK)
    S.nostril(f, (.105, -1.70, .22), (.055, .045), PIT)
    S.eye(b, clay, EYES, LOOK, EYE_S, CREAM, CREAM, HIDE, PIT, ((.10, -.98, .34), (.28, -.86, .48), (.60, -.54, .62), (.90, -.06, .62)), HIDE, fall=-16, slant=-14, wide=.16, thick=.11)
    S.glint(b, clay, EYES, LOOK, EYE_S, (LIGHT,) * 3)
    S.tongue(j, TONGUE, -.10, -.82, .26, -.20, "JawFace")
    S.teeth(f, "HeadFace", [(.11, -1.02, -.36, .20, .05), (.50, -.60, -.32, .20, .05)], BONE, -1)
    S.teeth(j, "JawFace", [(.10, -.96, -.28, .22, .052), (.21, -.80, -.27, .20, .05), (.28, -.58, -.27, .18, .048)], BONE, 1)


def body(clay):
    w, h = zip(*SIZE)
    got = S.spine(clay, "Body", LINE, w, h, lambda i: (TOP, HIDE, LOW) if i < 5 else (HIDE, HIDE, LOW), cut=.52)
    for i, (t, r) in enumerate(((.10, 1.10), (.62, 1.09))):           # heavy folds of its neck: closed rolls that lie round it
        for k in (5, 6):
            q, u = got[k], (i, t)[1]
            c = q.a + (q.z - q.a) * u
            s = [x * (1 - u) + z * u for x, z in ((w[k], w[k + 1]), (h[k], h[k + 1]))]
            S.pod(clay, "Body", [c + q.way * e for e in (-.22, -.10, .10, .22)], [(s[0] * g, s[1] * g) for g in (.94, r, r, .94)], q.up, HIDE, cut=.52)
    S.pod(clay, "Body", [(.74, -1.12, 3.40), (1.10, -.84, 2.86), (1.12, -.36, 2.36), (.86, .16, 1.92)], [(.18, .18), (.52, .58), (.52, .60), (.16, .16)], (1, 0, .3), HIDE, twin=True)
    S.pod(clay, "Body", [(.86, .52, 1.62), (1.02, 1.10, 1.42), (.86, 1.86, 1.10), (.50, 2.50, .86)], [(.16, .16), (.46, .56), (.42, .50), (.14, .14)], (1, 0, .3), HIDE, twin=True)
    skin = [S.lay(clay, "Body", p, o) for p, o in (((0, -1.7, 4.45), (0, -1, -.30)), ((0, -1.5, 3.86), (0, -1, -.35)), ((0, -1.2, 3.2), (0, -1, -.45)), ((0, -.8, 2.5), (0, -1, -.55)), ((0, -.3, 1.9), (0, -1, -.75)), ((0, .2, 1.4), (0, -.7, -1)), ((0, .9, 1.0), (0, -.3, -1)))]
    S.throat(clay, "Body", [p for p, _ in skin], [o for _, o in skin], (.60, .74, .88, 1.0, 1.04, .98, .80), (PLATE,), .26)


def flippers(clay):
    for tag, s, dy in (("L", 1, -.18), ("R", -1, .22)):
        m = A((s, 1, 1))
        S.pod(clay, "LegF" + tag, [A(q) * m for q in ((.70, -.55, 2.55), (1.10, -.62, 2.20), (1.72, -.58 + dy * .6, 1.62), (1.98, -.60 + dy, 1.16), (1.97, -.86 + dy, .66), (1.98, -1.10 + dy, .30))],
              [(.42, .40), (.76, .66), (.62, .58), (.52, .50), (.46, .42), (.44, .30)], (s, 0, .4), [CREAM, CREAM, CREAM, CREAM, SHADY])
        o = A((2.0, -1.02 + dy, 0)) * m
        S.pod(clay, "LegF" + tag, [o + (0, .30, .22), o + (0, -.10, .26), o + (.05 * s, -.62, .18)], [(.40, .20), (.60, .24), (.66, .14)], (0, 0, 1), SHADY)
        for x, y in ((1.52, -1.86), (1.88, -2.10), (2.26, -2.18), (2.62, -1.88), (2.86, -1.54)):           # five fingers, each ends at a claw of ice
            e = A((x, y + dy, .16)) * m
            d = X.unit((e - o) * (1, 1, 0))
            S.pod(clay, "LegF" + tag, [o + d * .20 + (0, 0, .20 + .02 * (x % .7)), o * .4 + e * .6 + (0, 0, .09 + .03 * (x % .7)), e + d * .10 - (0, 0, .02)], [(.15, .13), (.20, .15), (.13, .10)], (0, 0, 1), [SHADY, CREAM], "trap")
        S.pod(clay, "LegH" + tag, [A(q) * m for q in ((.40, 2.60, .66), (.46, 3.10, .52), (.62, 3.62, .32))], [(.32, .34), (.40, .30), (.40, .20)], (0, 0, 1), CREAM)
        for q in (-.35, .3, 1.0):                           # the hind flippers lie behind it like a fan
            S.pod(clay, "LegH" + tag, [A((.58 + .10 * q, 3.36, .32)) * m, A((.6 + .55 * q, 4.10, .24)) * m, A((.6 + .95 * q, 4.85 - .28 * abs(q), .12)) * m], [(.24, .18), (.30, .15), (.10, .07)], (0, 0, 1), [CREAM, PALE], "trap")


def sculpt(b, clay):
    head(b, clay)
    body(clay)
    flippers(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    S.back(b)
    K.spark(b, b.head.at(EYES), b.head.R @ LOOK, .046)
    mid = A((0, -1.42, 4.02))                               # the ring of Saturn: two rims, a groove of ice between them, a stone between two stars
    prof = [(0, 1.20), (.13, 1.25), (.17, 1.34), (.09, 1.39), (.09, 1.49), (.16, 1.53), (.11, 1.63), (0, 1.67), (-.11, 1.63), (-.16, 1.53), (-.09, 1.49), (-.09, 1.39), (-.17, 1.34), (-.13, 1.25)]
    d, m, l = X.tones("gold")
    rows, cols = X.turned(mid, (0, 0, 1), prof, [d, l, m, ICE, m, l, m, m, l, m, ICE, m, l, d], 24)
    put("Ring", X.rings(rows, cols, loop=True))
    for i in range(6):
        a = 2 * math.pi * (i + .5) / 6
        w = A((math.sin(a), -math.cos(a), 0))
        set_, stone = X.jewel(mid + w * 1.66, w, .13, ICE, "gold", 6)
        put("Ring", set_, stone)
    for s, tag, dy in ((1, "L", -.18), (-1, "R", .22)):     # gold cuffs with a stone on the front flippers
        a, z = A((1.98 * s, -.68 + dy, 1.02)), A((1.97 * s, -.90 + dy, .60))
        put("LegF" + tag, K.sleeve(a, z, (s, 0, .2), .50, .46, [d, l, m, A((188, 118, 52)), m, l, d, d], ((0, -.05), (.04, .12), (.18, .12), (.24, .07), (.76, .07), (.82, .12), (.96, .12), (1, -.05)), .42))
        u = X.unit(z - a)
        n = X.unit(A((0, -1.0, 0)) + u * u[1])
        set_, stone = X.jewel((a + z) / 2 + n * .56, n, .16, LIGHT, "gold", 8)
        put("LegF" + tag, set_, stone)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
