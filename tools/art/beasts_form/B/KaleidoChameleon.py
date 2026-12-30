"""KaleidoChameleon, version B: a chameleon dragon on tall legs with two great toes, green in front and blue behind. A casque like a helmet, three long horns, eyes in turrets that turn, a
sail of glass on its hunched back (closed panes between rays), the tail wound up like a spring in one closed piece. Finely cut are only its things: the rosettes on its flanks, the cuffs,
the gold and the stones on its horns, the drops of glass and the floating tiles.
    python tools/art/turn.py tools/art/beasts_form/B/KaleidoChameleon.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _scaled as S  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "KaleidoChameleon", "slit", 1.0, 1.1, 3.0, .10
FACE = 6.0
CLOSE = [("ShinFL", 4.0, 14, 50), ("Body", 6.4, 8, 90), ("Tail", 5.0, 10, 70), ("EyeL", 2.8, 4, 40), ("Body", 6.4, 24, 150)]
POSE = {"LegFL": (22, 0, 0), "ShinFL": (-16, 0, 0), "LegFR": (-22, 0, 0), "LegHL": (-22, 0, 0), "ShinHL": (16, 0, 0), "LegHR": (22, 0, 0), "Head": (4, 0, 16), "Jaw": (-12, 0, 0), "Tail": (0, 0, 14), "EyeL": (0, 0, 24), "EyeR": (0, 0, 24)}
SHADE = .75
GREEN = K.fur((170, 248, 110), (74, 204, 88), (26, 140, 92), (12, 84, 72))
AQUA = K.fur((128, 240, 184), (48, 190, 158), (22, 128, 134), (12, 76, 98))
BLUE = K.fur((140, 224, 255), (52, 168, 230), (28, 104, 186), (16, 58, 128))
IVORY = ((255, 252, 224), (250, 236, 184), (212, 182, 110))
HORN = (((176, 100, 36), (146, 78, 26), (100, 50, 18)), ((238, 158, 46), (222, 134, 30), (160, 88, 20)), ((255, 220, 96), (250, 198, 66), (196, 140, 36)), ((255, 250, 216), (252, 236, 178), (212, 182, 118)))
NIGHT = ((58, 84, 158), (32, 56, 122), (18, 34, 84))
SUN = ((255, 232, 118), (255, 214, 78), (206, 154, 44))
GUM, MAW = ((222, 74, 118), (190, 46, 94), (128, 26, 64)), ((176, 32, 84), (130, 20, 60), (86, 12, 42))
TONGUE = ((255, 150, 176), (240, 104, 142), (178, 58, 98))
PIT = ((20, 40, 60), (12, 28, 44), (8, 20, 32))
GLASS = [((150, 246, 150), (60, 196, 132), (24, 140, 104)), ((96, 236, 226), (34, 174, 184), (14, 122, 142)), ((110, 214, 255), (46, 148, 222), (22, 98, 178)), ((122, 190, 255), (60, 116, 220), (34, 74, 176)), ((150, 176, 255), (76, 92, 206), (44, 56, 160))]
LIGHT = (255, 236, 96)
SHINE = (LIGHT,) * 3
P, HEAD_K, TILT, HINGE, GAPE = (0, -2.15, 3.92), 1.42, 6, (0, -.20, -.22), 20
TOWER, LOOK = A((.54, -.58, .22)), X.unit((.62, -.78, .03))
LEGS = {"FL": ((.84, -1.15, 3.05), (1.42, -.78, 1.92), (1.24, -1.62, .82), (1.26, -1.92)), "FR": ((-.84, -1.15, 3.05), (-1.42, -.52, 1.92), (-1.24, -1.02, .80), (-1.26, -1.24)),
        "HL": ((.72, 1.45, 2.85), (1.36, .95, 1.80), (1.18, 1.95, .92), (1.22, 1.66)), "HR": ((-.72, 1.45, 2.85), (-1.36, .72, 1.80), (-1.18, 1.46, .88), (-1.22, 1.16))}
LINE = [(0, 2.15, 2.75), (0, 1.55, 2.95), (0, .75, 3.25), (0, -.1, 3.45), (0, -.95, 3.40), (0, -1.65, 3.45), (0, -2.05, 3.60)][::-1]
SIZE = [(.50, .48, .46), (.80, .78, .78), (.96, 1.05, 1.02), (1.04, 1.18, 1.10), (1.06, 1.00, 1.02), (.88, .78, .84), (.68, .64, .66)][::-1]
FEET = [(0, -.88, 4.22), (0, -.40, 4.50), (0, .18, 4.48), (0, .80, 4.18), (0, 1.38, 3.72), (0, 1.90, 3.22)]
TIPS = [(0, -.82, 6.10), (0, -.20, 7.05), (0, .75, 7.25), (0, 1.80, 6.55), (0, 2.45, 5.45), (0, 2.65, 4.25)]
MID = A((0, 3.55, 3.42))
_t = np.linspace(0, 1, 22)
_g, _r = -math.pi / 2 + _t * 1.70 * 2 * math.pi, 1.40 - 1.05 * _t ** .85
TAIL = np.vstack([[(0, 1.85, 2.80), (0, 2.40, 2.38), (.02, 3.00, 2.04)], MID + np.c_[.06 + .46 * _t, _r * np.cos(_g), _r * np.sin(_g)]])
THICK = np.r_[(.46, .41, .37), np.linspace(.35, .14, 22)]
BROWS = [((.34, -.50, .54), (.44, -1.05, .96), (.56, -1.62, 1.16), (.60, -2.12, 1.56)), ((.46, .36, .0), (.86, .74, .10), (.98, 1.12, .34))]


def prepare(b, clay):
    S.start(b, clay, P, HEAD_K, TILT, GAPE, HINGE, TOWER, LOOK, 1.0, EYE, (64, 206, 76), ("TilesA", "TilesAGlow", "TilesB", "TilesBGlow", "TilesC", "TilesCGlow"))
    K.eye_place(b, b.head.at(TOWER + LOOK * .30), b.head.R @ LOOK, .31, .22, (64, 206, 76))


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    S.face(b, {**K.HEADS["snout"]}, GREEN(), GREEN(.4), GUM, MAW, IVORY, wide=1.18, high=1.0, long=.92)
    f.form([(-.52, .40, .60, .30, .16, .05), (-.24, .40, .84, .36, .11, .05), (.14, .36, 1.10, .38, .09, .04), (.50, .30, 1.18, .30, .08, .04), (.74, .30, .96, .12, .05, .03)], GREEN(.4))         # the casque
    S.nose(f, -1.53, .10, .10, GREEN(.4), PIT, .065)
    up = f.R @ A((0, .2, 1.0))
    S.horn(clay, "Head", [f.at(p) for p in ((0, -1.02, .12), (0, -1.60, .46), (0, -2.05, .62), (0, -2.55, .92))], up, .27, HORN)
    S.horn(clay, "Head", [f.at(p) for p in BROWS[0]], up, .29, HORN, twin=True)
    S.horn(clay, "Head", [f.at(p) for p in BROWS[1]], up, .21, HORN[1:], m=5, twin=True)
    # the turrets: one closed cone in two steps, a heavy lid of bone over it, low towards the nose
    at = lambda *p: f.at(TOWER + LOOK * p[0] + A(p[1:]) if len(p) > 1 else TOWER + LOOK * p[0])               # noqa: E731
    k = HEAD_K
    S.pod(clay, "Head", [at(-.26), at(.02), at(.10), at(.13), at(.27)], [(.42 * k, .42 * k), (.42 * k, .42 * k), (.38 * k, .38 * k), (.355 * k, .355 * k), (.315 * k, .315 * k)], f.R @ A((0, 0, 1.0)), [GREEN(), GREEN(), AQUA(-.3), AQUA(-.3)], cut=.58, twin=True)
    side = X.unit(np.cross((0, 0, 1.0), LOOK))
    side = side if side[1] > 0 else -side
    S.pod(clay, "Head", [f.at(TOWER + LOOK * w + side * x + (0, 0, z)) for w, x, z in ((.10, -.44, .06), (.17, -.28, .26), (.16, .04, .40), (.06, .36, .42), (-.10, .56, .30))],
          [(.13, .07), (.24, .11), (.27, .13), (.22, .11), (.08, .05)], f.R @ A((0, -.3, 1.0)), GREEN(.42), twin=True)
    S.pod(clay, "Tongue", [j.at(p) for p in ((0, -.30, -.21), (0, -.85, -.17), (0, -1.16, -.13), (0, -1.46, -.09), (0, -1.74, -.09))], [(.21, .10), (.20, .11), (.25, .17), (.28, .21), (.14, .10)], j.R @ A((0, 0, 1.0)), TONGUE)
    for i, q in enumerate((1.0, .66, .82)):                 # a beard of blades: large, small, middle
        p, z = j.at((.25 - .07 * i, -.34 - .34 * i, -.42)), j.at((.27 - .07 * i, -.12 - .36 * i, -1.10))
        S.blade(clay, "Jaw", p, z - p, j.R @ A((0, 1.0, 0)), .66 * q, .17 * q, .08, HORN[1:], twin=True, lean=.3)
    S.teeth(f, "HeadFace", [(.07, -1.50, -.12, .16, .040), (.17, -1.42, -.13, .44, .064), (.26, -1.18, -.16, .18, .042), (.32, -.96, -.18, .22, .046), (.38, -.74, -.21, .18, .042), (.44, -.52, -.24, .16, .040)], IVORY, -1)
    S.teeth(j, "JawFace", [(.07, -1.36, -.22, .16, .038), (.15, -1.24, -.21, .24, .046), (.21, -1.02, -.22, .18, .042), (.26, -.78, -.23, .20, .042), (.30, -.54, -.24, .16, .038)], IVORY, 1)


def body(clay):
    tone = [GREEN, GREEN, GREEN, AQUA, AQUA, BLUE, BLUE]
    S.trunk(clay, "Body", LINE, SIZE, [(t(.4), t(.4), t(), t(-.3), IVORY, IVORY) for t in tone])
    S.pod(clay, "Body", [(.52, -1.66, 3.42), (.76, -1.28, 3.30), (.76, -.82, 3.10), (.60, -.44, 2.84)], [(.14, .14), (.34, .48), (.34, .46), (.12, .12)], (0, 0, 1), GREEN(), twin=True)
    S.pod(clay, "Body", [(.56, .86, 2.98), (.70, 1.24, 2.94), (.62, 1.66, 2.86), (.40, 2.04, 2.74)], [(.12, .12), (.34, .48), (.32, .42), (.12, .12)], (0, 0, 1), BLUE(), twin=True)
    skin = [S.lay(clay, "Body", p, o) for p, o in (((0, -1.95, 3.2), (0, -1, -.6)), ((0, -1.50, 2.6), (0, -.6, -1)), ((0, -.85, 2.4), (0, -.2, -1)), ((0, -.05, 2.4), (0, 0, -1)), ((0, .75, 2.4), (0, 0, -1)), ((0, 1.45, 2.4), (0, .2, -1)))]
    S.throat(clay, "Body", [p for p, _ in skin], [o for _, o in skin], (.44, .52, .54, .52, .46, .38), (IVORY,), .10)
    rows = [S.lay(clay, "Body", (1, y, z), (1, 0, .6)) for y, z in ((-.62, 3.98), (-.16, 4.12), (.32, 4.06), (.80, 3.86), (1.24, 3.56))]
    for i, (p, o) in enumerate(rows):                       # a row of raised scales above the rosettes
        S.scute(clay, "Body", p, o, (0, 1, -.2), .15, .19, (GREEN, AQUA, AQUA, AQUA, BLUE)[i](.42), .10)
    # the sail: a closed pane of glass between every two rays, its edge hollow, a rhomb of light in it
    for i in range(5):
        a, z = ([A(FEET[k]), (A(FEET[k]) + TIPS[k]) / 2 + (0, .10, 0), A(TIPS[k])] for k in (i, i + 1))
        at = lambda q, t: A([np.interp(t, (0, .5, 1), A(q)[:, k]) for k in range(3)])                          # noqa: E731
        grid = [[at(a, t), (at(a, t - dip) + at(z, t - dip)) / 2, at(z, t)] for t, dip in ((-.12, 0), (.30, .02), (.64, .06), (.97, .20))]
        S.sheet(clay, "Body", [[p + A((.06, 0, 0)) for p in r] for r in grid], (1, 0, 0), GLASS[i], GLASS[i], thick=.12, step=0)
        m, d = (at(a, .52) + at(z, .52)) / 2, X.unit(at(a, 1) + at(z, 1) - at(a, 0) - at(z, 0))
        k = (.20, .25, .25, .20, .14)[i]
        S.pod(clay, "BodyGlow", [m - d * k * 1.7, m, m + d * k * 1.7], [(.015, .09), (k, .11), (.015, .09)], (1, 0, 0), SHINE, "dia")
    for a, z in zip(FEET, TIPS):
        a, z = A(a, float), A(z, float)
        d = X.unit(z - a)
        S.horn(clay, "Body", [a - d * .30, (a + z) / 2 + (0, .10, 0), z + d * .42], (1, 0, 0), .18, (NIGHT, AQUA(-.4), HORN[1], HORN[2]), m=6)


def legs(clay):
    for tag, (h, k, w, (fx, fy)) in LEGS.items():
        x, front = 1 if tag[1] == "L" else -1, tag[0] == "F"
        t = GREEN if front else BLUE
        clay.leg(tag, h, k, w, (fx, fy), (t(.42), t(), t(-.3), t(-.4), (t(-.1), t(-.1))), s=1.10, tuft=False)
        clay.paw("Shin" + tag, fx, fy, (-.235, .235), .205, t(.15), IVORY, None, wide=.43, long=.95, high=1.25, hook=2.3)
        q = A(k) + (0, .24, 0) if front else A(w) + (0, .20, 0)
        S.horn(clay, "Shin" + tag, [q, q + (x * .06, .34, .10), q + (x * .10, .68, .42)], (1, 0, 0), .16, HORN[1:], m=4)


def tail(clay):
    t = [BLUE(.1 - .02 * i) for i in range(24)]
    got = S.spine(clay, "Tail", TAIL, THICK, THICK * 1.02, lambda i: (SUN,) * 3 if i % 4 == 3 else (t[i], t[i], BLUE(.42)))
    for q in got[4:19:3]:                                   # thorns on the outside of the spring
        s = (1.0, .66, .84)[(q.i // 3) % 3]
        S.blade(clay, "Tail", q.mid - q.up * q.high * .85, -q.up, q.way, q.high * 2.4 * s, q.high * .62, .09, HORN[:3], lean=.6)


def sculpt(b, clay):
    head(b, clay)
    body(clay)
    legs(clay)
    tail(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def flower(at, out, r, n, k, thick, colour):
    """a star of many short rays, flat, with a cut edge"""
    o = X.unit(out)
    x = X.unit(np.cross((0, 0, 1.0), o))
    y = np.cross(o, x)
    ring = lambda q, z: [A(at) + (x * math.sin(a) + y * math.cos(a)) * r * q * (1 if i % 2 == 0 else k) + o * z for i, a in enumerate(np.pi * np.arange(2 * n) / n)]      # noqa: E731
    return X.rings([ring(1, -.14), ring(1, thick * .6), ring(.88, thick)], [X.lighter(A(colour, float), -.2), X.lighter(A(colour, float), .25), colour])


def gear(b, clay):
    from beasts import _gear as G
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(TOWER + LOOK * .30), f.R @ LOOK, .042)
    w_ = lambda *p: [f.at(q) for q in p]                                                                       # noqa: E731
    drop = G.place(G.earring(.36, G.GOLD, (44, 176, 240)), f.at(A(BROWS[1][1]) * .4 + A(BROWS[1][2]) * .6) - (0, 0, .02), (0, -1, 0))
    for piece in (G.cuffs(w_(*BROWS[0]), .325, (.34, .50), .06, light=LIGHT), drop):           # gold with a stone of glass round the great horns, a drop of glass on the small ones
        for side in (piece, G.mirror(piece)):
            for part, q in zip(("Head", "HeadGlow"), G.split(side, LIGHT)):
                put(part, q)
    for part, s in zip(("Head", "HeadGlow"), G.split(G.place(G.jewel(.22, LIGHT, G.GOLD, light=LIGHT), f.at((0, -.66, .56)), f.R @ A((0, -.62, .78))), LIGHT)):       # the third eye
        put(part, s)
    for s in (1, -1):                                       # a rosette of glass set in gold, a large and a small one on each flank
        for y, z, r in ((.12, 3.42, .54), (.98, 3.16, .36)):
            p, o = S.lay(clay, "Body", (s, y, z), (s, 0, 0))
            o = X.unit(o * (1, .4, 1))
            put("Body", flower(p + o * .04, o, r * 1.12, 8, .80, .08, X.METAL["gold"][1]), flower(p + o * .10, o, r * .92, 8, .72, .08, NIGHT[1]), flower(p + o * .17, o, r * .64, 8, .55, .06, SUN[1]))
            put("BodyGlow", X.jewel(p + o * .24, o, r * .24, LIGHT, "gold", 8)[1])
    d, m, l = X.tones("gold")
    for tag, (_, k, w, _) in LEGS.items():                  # cuffs of night blue and gold, a stone on the front ones
        k, w, s, front = A(k), A(w), 1 if tag[1] == "L" else -1, tag[0] == "F"
        a, z = k + (w - k) * (.46 if front else .44), k + (w - k) * (.80 if front else .82)
        put("Shin" + tag, K.sleeve(a, z, (s, 0, 0), .30, .265, [d, l, d, A(NIGHT[1]), d, l, d, d], ((0, -.05), (.04, .13), (.22, .13), (.28, .07), (.72, .07), (.78, .13), (.96, .13), (1, -.05))))
        if front:
            u = X.unit(z - a)
            n = X.unit(A((0, -1.0, 0)) + u * u[1])
            set_, stone = X.jewel((a + z) / 2 + n * .37, n, .16, (90, 226, 255), "gold", 6, long=1.1)
            put("Shin" + tag, set_, stone)
    S.reach(b)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
