"""KrampusRam, version B: it comes in the longest night to fetch those who were loud. A hunched beast on goat's legs in a torn red coat with a rim of white fur; a ram's long skull under
horns that coil twice, a beard of frost; one hand hangs with open claws, the other lifts a chain of ice with a lantern of blue fire. Finely cut are its things: coat, belt, bell,
cuffs, chain and lantern.
    python tools/art/turn.py tools/art/beasts_form/B/KrampusRam.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _brutes as B  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "KrampusRam", "wide", 1.0, 1.0, 3.8, .12
FACE = 4.8
CLOSE = [("ForeR", 4.6, 10, 40), ("Body", 6.4, 2, 0), ("ForeL", 4.4, 6, 10), ("ShinL", 4.4, 14, 35), ("Body", 7.4, 14, 150)]
POSE = {"LegL": (22, 0, 0), "ShinL": (-14, 0, 0), "LegR": (-20, 0, 0), "ArmL": (-24, 0, 0), "ForeL": (-16, 0, 0), "ArmR": (16, 0, 0), "Head": (6, 0, 18), "Jaw": (-10, 0, 0), "Tail": (0, 0, 16)}
SHADE = .75
PELT = K.fur((150, 130, 164), (92, 76, 106), (56, 44, 68), (32, 24, 42))
TOP, COAT, DEEP = PELT(.55), PELT(.12), PELT(-.40)
HIDE = K.fur((214, 194, 194), (148, 126, 140), (100, 82, 98), (62, 48, 64))
PALE, SKIN = HIDE(.50), HIDE(.05)
FROST = ((255, 255, 255), (232, 242, 254), (184, 200, 234))
HOOF = ((116, 110, 138), (74, 68, 94), (38, 34, 52))
NOSE = ((78, 62, 76), (48, 36, 50), (28, 20, 32))
PIT = ((26, 18, 30), (18, 12, 22), (12, 8, 16))
GUM = ((150, 44, 74), (112, 26, 54), (74, 16, 36))
TONGUE = ((248, 104, 128), (228, 70, 98), (170, 44, 70))
NAIL = (((116, 102, 118), (86, 74, 92), (54, 44, 60)), ((240, 230, 224), (218, 206, 200), (166, 152, 154)))
HORN = [(0, (106, 82, 74)), (.40, (164, 132, 108)), (.80, (208, 182, 150)), (1, (252, 240, 214))]
RED, WINE, GLOW = (212, 38, 48), (126, 18, 38), (84, 156, 255)
SKULL = [(.44, -.16, .55, .44, .37, .12), (.10, -.24, .62, .55, .42, .14), (-.34, -.24, .63, .52, .36, .12), (-.68, -.20, .57, .39, .26, .10), (-1.04, -.17, .43, .32, .21, .08), (-1.34, -.15, .29, .29, .19, .07), (-1.50, -.09, .20, .24, .16, .06)]
ARMS = {"L": ((1.50, -.05, 4.85), (2.28, .10, 3.60), (2.42, -.62, 2.62), (.10, -.42, -1), (-.55, -.8, .1), .55), "R": ((-1.50, -.05, 4.85), (-2.42, -.10, 4.30), (-2.62, -1.02, 5.25), (-.10, -.25, 1), (.35, -1, -.1), 1.15)}
ZS = (1.30, 1.75, 2.55, 3.60, 4.50, 5.12, 5.36)           # the coat from its hem to the neck: its middle, half its width and depth


def prepare(b, clay):
    B.shed(b, ("Bell", "Chain"), ("Body",))
    X.drop(b, "Body", lambda mid, col: col[2] > 150 or abs(mid[0]) > .15 and col[0] > 80 and col[1] < 70)      # the old rim of fur, rags that nobody sees
    B.face(b, clay, (0, -1.42, 5.62), 1.44, 12, (0, -.32, -.2), 20, (.42, -.74, .27), (.46, -.88, .08), NOSE[1], .32, .19)


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, SKIN, rows=SKULL)
    K.cheeks(f, SKIN, wide=1.04, long=.95)
    K.lips(f, PALE, long=.93, wide=1.08, gum=GUM)
    K.jaw(j, SKIN, long=.94, wide=1.16)
    f.add((0, -.86, -.175), (.26, .56, .02), tone=GUM, bev=0)
    j.add((0, -.80, -.226), (.20, .48, .02), tone=GUM, bev=0)
    B.tube(f, [(0, -.40, .635), (0, -.72, .575), (0, -1.10, .415), (0, -1.38, .285)], [(.08, .03), (.15, .045), (.13, .04), (.07, .03)], (0, -.4, 1), PALE)      # the pale bridge of a ram's nose
    K.brow(f, TOP, ((.10, -.98, .42), (.26, -.86, .48), (.54, -.60, .58), (.78, -.22, .60)), .13, .10)
    B.eyes(b, clay, SKIN, COAT, NOSE, PIT, GLOW, -17, -15, .88)
    B.tube(f, [(0, -1.44, .20), (0, -1.55, .08), (0, -1.53, -.05)], [(.15, .05), (.21, .08), (.15, .05)], (0, -1, .1), NOSE)
    B.nostrils(f, .115, .085, .050, .036, PIT, 20)
    B.fang(f, [(.22, -1.36, -.10), (.24, -1.42, -.30), (.23, -1.38, -.50)], .074, "HeadFace", slim=(1, .60))
    B.teeth(f, (.26, -1.18, -.15), (.33, -.72, -.18), 4, -.16, .050, "HeadFace")
    B.fang(j, [(.16, -1.28, -.24), (.18, -1.33, -.02), (.17, -1.28, .18)], .072, "JawFace", slim=(1, .60))
    B.teeth(j, (.21, -1.08, -.21), (.29, -.66, -.22), 4, .15, .046, "JawFace")
    j.add((0, -.78, -.18), (.15, .38, .045), (-4, 0, 0), TONGUE, part="JawFace", bev=.035)
    # the beard of frost: long locks from the chin
    for y, z, n, long in ((-1.00, -.38, 3, 1.70), (-1.28, -.36, 4, 1.45)):
        for i in range(n):
            x = (i - (n - 1) / 2) * .16
            p, q = j.at((x, y, z)), long * (1 - .9 * abs(x))
            clay.lock("Jaw", [p, p + (x * .4, -.06, -q * .45), p + (x * .3, .10, -q)], (.35 * x, -1, 0), .20, .10, (FROST, FROST), slim=(1, .60))
    # horns: they coil twice round the ears, one long piece each
    u = np.linspace(0, 1, 14)
    phi, q = np.radians(-38 + 440 * u), 1.02 - .62 * u
    path = f.at((.30, -.16, .46)) + np.c_[.02 + 1.44 * u ** 1.15, .62 + np.sin(phi) * q, -.78 + np.cos(phi) * q]
    clay.tube("Head", path, [(r * (1.06 if i % 2 else .97),) * 2 for i, r in enumerate(np.interp(u, (0, .5, .85, 1), (.44, .34, .19, .04)))], (1, 0, 0), [tuple(F.ramp(HORN, (i + t) / 13) for t in (1.2, .5, -.6)) for i in range(13)], twin=True, cut=.42)
    p = f.at((.50, .04, .20))                               # ears that hang under the coils
    clay.lock("EarL", [p, p + (.46, .04, -.10), p + (.88, .06, -.42)], (.2, -.3, 1), .22, .08, (SKIN, SKIN), slim=(1, .72), twin=True)
    # the mane: shaggy from the brow down the nape
    B.tuft(clay, "Mane", [f.at((x, -.10, .56)) for x in (-.24, 0, .24)], ((0, -.40, .12), (0, -.74, -.12)), (0, -.4, 1), .20, (COAT, TOP), slim=(1, .60))
    for y, z, long in ((.52, .44, 1.50), (.10, .58, 1.45)):
        B.tuft(clay, "Mane", [f.at((x, y, z - .3 * x * x)) for x in (-.42, -.14, .14, .42)], ((0, long * .52, -.10), (0, long * .92, -.55)), (0, .3, 1), .30, (COAT, TOP), slim=(1, .64))


def sculpt(b, clay):
    head(b, clay)
    B.trunk(clay, ((.46, 1.98, .64, .56, .18), (.42, 2.44, .82, .72, .30), (.28, 3.10, .96, .82, .36), (.10, 3.80, 1.22, .92, .36), (-.12, 4.52, 1.42, .98, .36), (-.38, 5.10, 1.06, .80, .26), (-.54, 5.44, .72, .58, .14)), (COAT,) * 6)
    B.breast(clay, (0, -.80, 4.28), 10, SKIN, 1.18)
    B.belly(clay, (0, -.72, 3.66), (0, -.26, 2.70), .52, SKIN, .13)
    # the rim of white fur: a thick collar over the shoulders, a hem at the back
    B.pelt(clay, "Body", (((0, .16, 1.96), 1.52, 1.72),), .62, ((FROST, FROST),), (0, .06, -1), n=9, reach=74, lift=12, thick=.13, tip=.62)
    B.pelt(clay, "Body", (((0, .08, 4.80), 1.98, 1.46), ((0, .02, 5.26), 1.72, 1.36)), .98, ((FROST, FROST),), (0, .06, -1), n=12, lift=18, thick=.13, tip=.62)
    for tag, (s, e, w, down, palm, curl) in ARMS.items():
        x = 1 if tag == "L" else -1
        s, e, w = A(s), A(e), A(w)
        d, u = B.arm(clay, tag, s, e, w, (.62, .43, .47, .33), (TOP, COAT, DEEP), bare=False), X.unit(e - s)
        B.pelt(clay, "Arm" + tag, ((s + (e - s) * .36, .56, .56),), 1.24, ((COAT, TOP),), u * .7 + (0, .12, -.6), n=7, lift=10)
        B.pelt(clay, "Fore" + tag, ((e + d * .10, .48, .48),), 1.00, ((COAT, TOP),), (0, .20, -1) if x > 0 else (-.1, .75, -.60), n=7, lift=12)
        B.hand(clay, "Fore" + tag, w, down, palm, x, 1.06, 4, curl, 1.0, (TOP, COAT, DEEP), NAIL, nail=1.15 if x > 0 else .9)
    for tag, x, y in (("L", 1, -.36), ("R", -1, .30)):
        h, k, w = A((.62 * x, .34, 2.35)), A((.92 * x, -.42 + y * .7, 1.72)), A((.90 * x, .42 + y, .98))
        B.limb(clay, tag, h, k, w, (.62, .40, .27), (TOP, COAT, DEEP), bare=False)
        B.pelt(clay, "Leg" + tag, ((h * .55 + k * .45 + (0, 0, .16), .60, .62),), 1.16, ((COAT, TOP),), (0, .10, -1), n=8, lift=9)
        fx, fy = .96 * x, .02 + y
        clay.tube("Shin" + tag, [w + (0, 0, .14), w + (0, 0, -.10), (fx, fy + .02, .58), (fx, fy - .04, .40)], [(.26, .27), (.28, .29), (.27, .30), (.32, .34)], (0, -1, 0), COAT)
        B.pelt(clay, "Shin" + tag, (((fx, fy + .02, .82), .28, .30),), .46, ((FROST, FROST),), (0, .06, -1), n=7, lift=16, thick=.08)
        for q in (-1, 1):                                   # a cloven hoof
            clay.tube("Shin" + tag, [(fx + q * .26, fy + .02, .56), (fx + q * .29, fy - .08, .40), (fx + q * .31, fy - .24, .16), (fx + q * .31, fy - .28, .0)], [(.20, .26), (.25, .36), (.275, .48), (.27, .50)], (0, -1, 0), HOOF)
    clay.tube("Tail", [(0, .86, 2.46), (0, 1.16, 2.10), (0, 1.40, 1.66)], [(.20, .18), (.22, .20), (.12, .12)], (0, .4, 1), COAT)
    clay.strands("Tail", (0, 1.20, 2.02), .20, .20, np.arange(6) * 60, 1.10, .22, ((COAT, TOP),), back=(0, .50, -.86), curl=((.35, .0, .52), (-.12, .10, .48)), thick=.08, slim=(1, .58))


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    K.spark(b, b.eye, b.look, .036)                         # belt, bell, chain and lantern are the carved ones
    lt, gd = X.tones("leather"), X.tones("gold")            # cuffs of leather with golden rims
    for tag, (_, e, w, *_) in ARMS.items():
        e, w = A(e), A(w)
        d = X.unit(w - e)
        o = e + (w - e) * .84
        b.put("Fore" + tag, K.sleeve(o - d * .22, o + d * .22, (0, -1, 0) if abs(d[1]) < .7 else (0, 0, 1), .38, .36, [gd[0], gd[2], lt[1], gd[2], gd[0]], ((0, -.05), (0, .15), (.24, .10), (.76, .10), (1, .15), (1, -.05))), studs=False)
    # ---- the red coat: pleats round the back, one piece each from the collar to the torn hem
    at = lambda z, q: np.interp(z, ZS, q)                                                                       # noqa: E731
    n = 11
    edge = np.radians(np.linspace(-104, 104, n + 1))
    for i in range(n):
        rows = []
        for j, z in enumerate(((2.02, 2.14, 1.94)[i % 3], 2.80, 3.80, 4.90, 5.34)):
            mid, wide, deep = at(z, (1.12, 1.02, .78, .46, .12, -.08, -.30)), at(z, (1.52, 1.50, 1.44, 1.54, 1.80, 1.62, .90)) + .10, at(z, (.78, .78, .84, .96, 1.10, 1.02, .70)) + .10
            out = (.13 - .02 * j) * (i % 2) + .05
            rows.append([(np.sin(a) * (wide + e), mid + np.cos(a) * (deep + e), z) for a, e in ((edge[i], -.16), (edge[i + 1], -.16), (edge[i + 1], out), (edge[i], out))])
        b.put("Body", X.rings(rows, [F.mix(A(RED, float), A(WINE, float), t + .12 * (1 - i % 2)) for t in (.42, .28, .14, .06)]), studs=False)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
