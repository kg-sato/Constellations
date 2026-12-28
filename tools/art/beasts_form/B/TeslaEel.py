"""TeslaEel, version B: an electric leviathan that rises in a spiral out of its own coil. Every part of the body is one closed piece whose bands of yellow and navy lie in its colour, with
plates under the throat, a comb of blades along the back and lamps on the bright bands. A long dragon's wedge of a head full of needles, a sail on the skull and two wide fins, closed skins
between yellow spines. Finely cut are only its things: the tesla rings, the mooring chain, the lost spear, the shells, the gold on its horns, the bolts of light.
    python tools/art/turn.py tools/art/beasts_form/B/TeslaEel.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _scaled as S  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "TeslaEel", "slit", 1.0, 1.15, 4.2, .07
FACE = 6.4
CLOSE = [("FinL", 5.6, 4, 20), ("Tail2", 7.0, 14, 20), ("Body", 6.0, 8, 90), ("Head", 6.0, 20, 150), ("Tail", 6.4, 16, 150)]
POSE = {"Neck": (10, 0, 12), "Head": (-6, 0, 14), "Jaw": (-18, 0, 0), "FinL": (0, 0, -20), "FinR": (0, 0, 20), "Tail": (0, 0, 6), "Tail2": (0, 0, 6), "Tail3": (0, 0, 10)}
SHADE = .75
GOLD = K.fur((255, 236, 110), (252, 204, 52), (226, 144, 36), (156, 88, 30))
YELLOW, LIGHT_Y, AMBER = GOLD(), GOLD(.42), GOLD(-.45)
SEA = K.fur((112, 128, 222), (60, 72, 158), (36, 42, 104), (22, 26, 68))
NAVY, BLUE, NIGHT = SEA(), SEA(.45), SEA(-.6)
PALE = ((255, 250, 212), (255, 238, 172), (226, 188, 108))
SKIN = [((52, 60, 138), (36, 42, 104), (24, 28, 70)), ((80, 100, 200), (56, 72, 164), (38, 48, 114)), ((130, 170, 246), (92, 130, 224), (62, 88, 168))]
STEEL = ((206, 216, 248), (150, 164, 226), (96, 106, 170))
BONE = ((255, 255, 255), (240, 248, 255), (186, 200, 226))
GUM, MAW = ((214, 66, 128), (178, 42, 102), (118, 24, 70)), ((140, 34, 90), (104, 22, 66), (68, 12, 44))
PIT = ((16, 20, 56), (10, 14, 40), (8, 10, 28))
LIGHT = (100, 240, 255)
SHINE = (LIGHT,) * 3
P, HEAD_K, TILT, HINGE, GAPE = (0, -1.0, 7.50), 1.95, 6, (0, -.24, -.18), 34
EYES, LOOK, EYE_S = A((.43, -.62, .17)), X.unit((.56, -.81, .06)), 1.25
PATH = [(-3.05, -1.1, 1.95), (-2.35, -1.75, .95), (-.7, -2.05, .62), (1.25, -1.65, .74), (2.2, -.1, .84), (1.65, 1.6, .94), (0, 2.3, 1.06), (-1.55, 1.55, 1.42), (-1.85, .25, 2.10), (-1.25, -.75, 3.10),
        (-.15, -.95, 4.20), (.50, -.25, 5.25), (.32, .42, 6.20), (0, .15, 7.02), (0, -.70, 7.42)]
LINE = F.curve(PATH, 56)
R = np.interp(np.linspace(0, 1, 57), np.linspace(0, 1, 15), [.16, .40, .58, .72, .82, .90, .98, 1.02, 1.0, .94, .86, .78, .70, .64, .56])
WAY = np.gradient(LINE, axis=0)
WAY /= np.linalg.norm(WAY, axis=1, keepdims=True)
SIDE = np.cross(WAY, (0, 0, 1.0))
SIDE /= np.linalg.norm(SIDE, axis=1, keepdims=True)
UP = np.cross(SIDE, WAY)
RINGS = (36, 42, 3)                                         # where the tesla rings float
PLACES = sorted({i for i in range(57) if i % 4 in (0, 3)} | {1, 9, 17, 25, 46} | set(range(30, 56, 4)))
owner = lambda i: "Tail3" if i < 9 else "Tail2" if i < 17 else "Tail" if i < 25 else "Body" if i < 46 else "Neck"      # noqa: E731
RAYS = [[(0, -.44, .36), (0, -.44, .78), (0, -.30, 1.16)], [(0, -.16, .40), (0, .06, 1.02), (0, .46, 1.56)], [(0, .12, .36), (0, .56, .92), (0, 1.16, 1.42)], [(0, .36, .28), (0, .92, .64), (0, 1.62, .92)]]
O = A((.30, .10, 6.15))
FIN = [[O + (0, 0, .35), (1.55, .25, 7.35), (2.75, .75, 7.95)], [O + (.05, 0, .12), (1.85, .45, 6.55), (3.25, 1.10, 6.55)], [O + (.05, 0, -.12), (1.65, .60, 5.75), (2.85, 1.30, 5.20)], [O + (0, 0, -.35), (1.15, .60, 5.15), (1.85, 1.20, 4.25)]]
HORNS = [((.32, .04, .30), (.62, .52, .66), (.66, 1.12, .72), (.52, 1.70, 1.06)), ((.52, .18, -.06), (.88, .50, -.22), (1.0, 1.0, -.08))]


def prepare(b, clay):
    spear = lambda m, c: m[2] > 2.15 or np.linalg.norm(m - (1.75, 1.70, 1.75)) < .6 or (m[2] < 1.25 and math.hypot(m[0], m[1]) > 2.55)         # noqa: E731
    S.start(b, clay, P, HEAD_K, TILT, GAPE, HINGE, EYES, LOOK, EYE_S, EYE, (50, 60, 138), ("Tail3Glow", "FinLGlow", "FinRGlow", *["Ring%d%s" % (i, g) for i in (1, 2, 3) for g in ("", "Glow")]),
            {"Tail": spear, "Tail2": lambda m, c: m[1] < -2.3 and m[2] < 1.3})


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    S.face(b, "serpent", YELLOW, LIGHT_Y, GUM, MAW, AMBER, wide=.86, high=.80, long=1.04, crown=NAVY)
    S.eye(b, clay, EYES, LOOK, EYE_S, YELLOW, YELLOW, NIGHT, PIT, ((.08, -1.02, .25), (.22, -.84, .36), (.46, -.52, .46), (.66, -.06, .50)), LIGHT_Y, fall=-17, slant=-16, wide=.115, thick=.07)
    S.nose(f, -1.765, .115, .10, LIGHT_Y, PIT, .075)
    up = f.R @ A((0, -.4, 1.0))
    S.horn(clay, "Head", [f.at(p) for p in HORNS[0]], up, .37, (NIGHT, NAVY, NAVY, STEEL, BONE), twin=True)
    S.horn(clay, "Head", [f.at(p) for p in HORNS[1]], up, .25, (NIGHT, NAVY, STEEL), m=5, twin=True)
    S.web(clay, "Head", [[f.at(p) for p in q] for q in RAYS], SKIN, (1, 0, 0), .12)        # the sail on its skull
    for q in RAYS:
        q = [f.at(p) for p in q]
        S.horn(clay, "Head", [*q, q[2] * 2 - q[1] - (0, 0, .2)], (1, 0, 0), .15, (AMBER, YELLOW, LIGHT_Y), m=5)
    S.tongue(j, SHINE, -.24, -1.36, .19, -.18, "JawGlow")
    S.teeth(f, "HeadFace", [(.10, -1.69, -.12, .34, .042), (.21, -1.56, -.13, .62, .058), (.27, -1.32, -.14, .30, .042), (.32, -1.06, -.15, .46, .050), (.38, -.80, -.17, .26, .040), (.45, -.56, -.18, .20, .036)], BONE, -1)
    S.teeth(j, "JawFace", [(.09, -1.58, -.22, .32, .040), (.17, -1.46, -.18, .60, .056), (.23, -1.18, -.19, .30, .042), (.29, -.88, -.19, .40, .048), (.35, -.60, -.19, .22, .038)], BONE, 1)
    S.horn(clay, "Jaw", [j.at(p) for p in ((.13, -1.36, -.36), (.20, -1.42, -.68), (.17, -1.20, -1.0))], (1, 0, 0), .18, (NAVY, NIGHT), m=4, twin=True)


def body(clay):
    cut = [PLACES.index(i) for i in (0, 9, 17, 25, 46, 56)]
    dark = [PLACES[k] % 4 == 3 for k in range(len(PLACES) - 1)]
    wide = [R[i] * (.95 if i % 4 in (0, 3) else 1.03) for i in PLACES]
    S.spine(clay, list(zip(("Tail3", "Tail2", "Tail", "Body", "Neck"), cut, cut[1:])), LINE[PLACES], [w * .95 for w in wide], wide, lambda k: (NIGHT,) * 3 if dark[k] else (NAVY, YELLOW, PALE), UP[PLACES], cut=.52)
    idx = (54, 52, 50, 48, 46)                              # plates under the throat, one closed flight
    S.throat(clay, "Neck", [LINE[i] - UP[i] * R[i] * .93 for i in idx], [-UP[i] for i in idx], [R[i] * .60 for i in idx], (PALE,), .13)
    for i in range(5, 53, 3):                               # a comb of blades all along the back
        if min(abs(i - k) for k in RINGS) >= 2:
            q = (.50 + .55 * R[i]) * (1.15, .86)[i // 3 % 2]
            S.blade(clay, owner(i), LINE[i] + UP[i] * R[i] * .90, UP[i], -WAY[i], 1.02 * q, .36 * q, .11, (NIGHT, NAVY, YELLOW), lean=.75)
    for i in range(9, 53, 4):                               # a lamp on every bright band, on both sides
        for s in (1, -1):
            q = .26 * R[i] + .06
            p = LINE[i] + SIDE[i] * s * R[i] * .97
            S.pod(clay, owner(i) + "Glow", [p - UP[i] * q * 1.5, p, p + UP[i] * q * 1.5], [(.015, .04), (q * .72, .10), (.015, .04)], SIDE[i] * s, SHINE, "dia")
    e, t = LINE[0], -WAY[0]                                 # the end of the tail: a fork round the blade of light
    for a in (1, -1):
        S.pod(clay, "Tail3", [e - t * .3, e + t * .45 + UP[0] * a * .34, e + t * .90 + UP[0] * a * .68, e + t * 1.35 + UP[0] * a * .95], [(.13, .11), (.17, .10), (.12, .08), (.015, .02)], SIDE[0], [NIGHT, NAVY, BLUE], "dia")


def fins(clay):
    S.web(clay, "FinL", FIN, SKIN, (0, -1, 0), .12, .18, .06, True)
    for q in FIN:
        q = [A(p, float) for p in q]
        S.horn(clay, "FinL", [*q, q[2] * 2 - q[1] - (.75, .30, .05)], (0, 1, 0), .17, (AMBER, YELLOW, LIGHT_Y), m=6, twin=True)
    S.pod(clay, "FinL", [O - (.25, 0, -.42), O + (.06, 0, 0), O - (.25, 0, .42)], [(.10, .12), (.26, .24), (.10, .12)], (0, 1, 0), AMBER, twin=True)


def sculpt(b, clay):
    head(b, clay)
    body(clay)
    fins(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .046)
    i = 10                                                  # the mooring that it tore: an iron ring round the coil, round links that lie on the ground
    o, d, r = LINE[i], WAY[i], R[i]
    rows, cols = X.turned(o, d, [(-.20, r * .95), (-.20, r * 1.14), (-.12, r * 1.24), (-.06, r * 1.15), (.06, r * 1.15), (.12, r * 1.24), (.20, r * 1.14), (.20, r * .95)], [X.tones("iron")[k] for k in (0, 2, 1, 0, 1, 2, 0, 0)], 10)
    put("Tail2", X.rings(rows, cols, loop=True))
    n = X.unit(A((0, -1.0, .25)) - d * (A((0, -1.0, .25)) @ d))
    p = o + n * r * 1.22
    put("Tail2", X.stud(p, n, .20, "iron", 8), X.chain([p + n * .06, p + n * .22 + (.05, 0, -.36), (p[0] + .30, p[1] - .42, .10), (p[0] + .85, p[1] - .50, .15), (p[0] + 1.35, p[1] - .22, .09)], .50, .35, .072, "iron", (0, 0, 1)))
    for s in (1, -1):                                       # gold cuffs with a spark on the great horns
        c = F.curve([f.at(A(q) * (s, 1, 1)) for q in HORNS[0]], 12)
        for k, w in ((3, .385), (5, .345)):
            d = X.unit(c[k + 1] - c[k - 1])
            put("Head", X.rings(*X.turned(c[k], d, [(-.09, w * .8), (-.09, w), (0, w * 1.12), (.09, w), (.09, w * .8)], [X.tones("gold")[t] for t in (0, 2, 1, 0, 0)], 8), loop=True))
        d = X.unit(c[4] - c[2])
        o = X.unit(A((s, -.4, .2)) - d * (A((s, -.4, .2)) @ d))
        set_, light = X.jewel(c[3] + o * .42, o, .13, LIGHT, "gold", 6)
        put("Head", set_)
        put("HeadGlow", light)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
