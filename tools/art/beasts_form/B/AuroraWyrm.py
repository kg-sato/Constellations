"""AuroraWyrm, version B: the northern lights, asleep in a dragon of clear ice. Its shell is a line of broad closed rings with wide edges, and in the gaps between them the aurora burns; a
long noble head under a crown, antlers like frozen boughs in closed pieces, bows of ice from which the curtains of light hang. The curtains, whiskers and stars stay as they were cut;
finely cut are also its things: crown, collar and bands of silver, the chains with their drops of ice.
    python tools/art/turn.py tools/art/beasts_form/B/AuroraWyrm.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _scaled as S  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "AuroraWyrm", "slit", 1.0, 1.2, 5.6, .05
FACE = 7.0
CLOSE = [("Neck", 6.4, 4, 40), ("Body", 8.0, 12, 10), ("WingL", 8.0, 6, 0), ("Head", 8.0, 10, 150), ("Tail", 8.0, 18, 150)]
POSE = {"Neck": (8, 0, 10), "Head": (0, 0, 12), "Jaw": (-10, 0, 0), "Chest": (0, 0, 6), "WingL": (0, 16, 0), "WingR": (0, -16, 0), "Tail": (0, 0, 8), "Tail2": (0, 0, 10)}
SHADE = .75
CLEAR = K.fur((246, 253, 255), (172, 224, 244), (84, 160, 204), (38, 90, 146))
FROST, GLASS, SEA, DEEP = CLEAR(.45), CLEAR(), CLEAR(-.5), CLEAR(-.95)
ICE = (((84, 156, 204), (52, 118, 172), (28, 72, 124)), ((164, 218, 242), (120, 186, 222), (68, 130, 178)), ((248, 254, 255), (214, 240, 252), (150, 200, 230)))
BONE = ((255, 255, 255), (244, 250, 255), (186, 206, 228))
GUM, MAW = ((150, 92, 200), (116, 62, 168), (76, 36, 118)), ((92, 44, 140), (66, 28, 106), (42, 16, 72))
PIT = ((24, 48, 90), (14, 32, 66), (10, 20, 44))
GREEN, TEAL = (120, 255, 170), (90, 246, 230)
SHINE = (GREEN,) * 3
SILVER, RIME = ((104, 128, 172), (196, 218, 242), (255, 255, 255)), ((62, 138, 186), (132, 202, 234), (236, 250, 255))
P, HEAD_K, TILT, HINGE, GAPE = (0, -2.05, 9.78), 1.90, 14, (0, -.32, -.20), 20
EYES, LOOK, EYE_S = A((.46, -.68, .24)), X.unit((.58, -.81, .06)), 1.3
LINE = F.curve([(4.05, -1.75, 2.05), (4.25, -.55, .95), (3.55, 1.25, .60), (1.75, 2.75, .66), (-.65, 3.05, .74), (-2.75, 1.80, .82), (-3.15, -.45, 1.02), (-1.95, -2.35, 1.55), (.35, -2.55, 2.35), (1.95, -1.20, 3.35),
                (1.70, .70, 4.40), (.10, 1.45, 5.40), (-1.05, .75, 6.45), (-.85, -.35, 7.55), (-.15, -.95, 8.60), (.0, -1.55, 9.35)], 60)
WIDE = np.interp(range(61), [0, 8, 20, 30, 40, 50, 60], [.12, .36, .68, .90, .90, .74, .62])
AXES = [F.along(LINE, i) for i in range(61)]
UP = [np.cross(s, d) for _, d, s in AXES]
PIECES = (("Tail2", 1, 9), ("Tail", 9, 19), ("Body", 19, 32), ("Chest", 32, 44), ("Neck", 44, 60))
ANT = [(.34, .06, .46), (.80, .42, 1.02), (1.02, .36, 1.62), (1.50, .74, 2.12), (1.62, .52, 2.86)]
BOWS = (("Wing", 43, ((.0, .0, .0), (1.15, .50, 1.75), (3.00, .95, 2.90), (5.05, .80, 2.75), (6.70, .10, 1.55)), 15, .32), ("Fin", 34, ((.0, .0, .0), (1.05, .45, .80), (2.30, .70, 1.05), (3.45, .40, .40)), 9, .24))
KEPT = ("Mane", "Mane2", "WhiskerL", "WhiskerR", "Stars", "StarsGlow", *[n + "Glow" for n, _, _ in PIECES], *[n + t + e for n in ("Wing", "Fin") for t in "LR" for e in ("Veil", "Glow")])


def prepare(b, clay):
    S.start(b, clay, P, HEAD_K, TILT, GAPE, HINGE, EYES, LOOK, EYE_S, EYE, (58, 142, 188), KEPT, {"HeadGlow": lambda m, c: m[2] > 13})          # the lights at the tips of its antlers


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    S.face(b, "serpent", GLASS, FROST, GUM, MAW, SEA, wide=.96, high=1.0, long=1.12)
    S.eye(b, clay, EYES, LOOK, EYE_S, GLASS, GLASS, DEEP, PIT, ((.08, -1.14, .32), (.24, -.92, .46), (.54, -.54, .60), (.80, .04, .66)), FROST, fall=-17, slant=-15, wide=.125, thick=.08)
    S.nose(f, -1.86, .13, .115, FROST, PIT, .085)
    f.form([(-.40, .44, .60, .20, .10, .03), (-.80, .36, .49, .16, .08, .03), (-1.30, .24, .36, .11, .05, .02), (-1.62, .20, .28, .04, .02, .01)], FROST)     # a ridge of ice down the bridge
    c = F.curve([f.at(p) for p in ANT], 12)                 # antlers like frozen boughs, five tines each
    S.horn(clay, "Head", [f.at(p) for p in ANT], (0, 1, 0), .36, (ICE[0], ICE[1], ICE[1], ICE[2]), tip=.16, m=10, twin=True)
    for k, way, long, r in ((3, (.60, -.80, .50), 1.35, .21), (5, (.15, .90, .55), 1.70, .20), (7, (.80, -.50, .55), 1.45, .17), (8, (-.55, .55, .65), 1.15, .145), (10, (.65, -.25, .70), .90, .115)):
        d = X.unit(way)
        S.horn(clay, "Head", [c[k], c[k] + d * long * .55, c[k] + d * long + (0, 0, .18 * long)], (0, 1, 0), r, (ICE[1], ICE[2]), m=4, twin=True)
    for i, (y, z, long) in enumerate(((.18, .10, 1.45), (.12, -.14, 1.18), (.0, -.34, .88))):         # a frill of three blades at each cheek
        S.blade(clay, "Head", f.at((.62, y, z)), f.R @ X.unit((.80 - .10 * i, .85, .20 - .42 * i)), f.R @ A((0, .3, -1.0)), long, .26, .10, ICE, twin=True, lean=.3)
    for y, z, up, long in ((.02, .56, .95, 1.05), (.30, .50, .62, 1.30), (.50, .30, .22, 1.0)):      # the crest that leads into the mane
        S.blade(clay, "Head", f.at((0, y, z - .06)), f.R @ X.unit((0, .85, up)), (0, 0, -1), long, .34, .12, ICE, lean=.3)
    for y, z, r in ((-.32, -.13, .11), (-.06, -.06, .14), (.22, .0, .16)):   # light runs along its cheeks
        p, o = S.lay(clay, "Head", f.at((1.2, y, z)), f.R @ A((1.0, 0, 0)))
        S.pod(clay, "HeadGlow", [p - (0, 0, r * 1.2), p + o * .02, p + (0, 0, r * 1.2)], [(.015, .04), (r, .09), (.015, .04)], o, SHINE, "dia", twin=True)
    for x, long, w in ((0, 1.10, .25), (.12, .86, .18), (-.12, .86, .18)):    # its beard: three closed locks of ice
        S.pod(clay, "Jaw", [j.at(p) for p in ((x * .7, -1.16, -.34), (x, -1.14, -.60), (x * 1.2, -1.0, -.34 - long * .62), (x, -.70, -.34 - long * 1.05))], [(w * .8, .14), (w, .17), (w * .66, .13), (.02, .03)], (0, -1, 0), list(ICE), "trap")
    S.tongue(j, SHINE, -.24, -1.48, .22, -.19, "JawGlow")
    S.teeth(f, "HeadFace", [(.09, -1.80, -.14, .18, .040), (.24, -1.68, -.15, .56, .072), (.32, -1.40, -.17, .24, .046), (.37, -1.14, -.17, .24, .046), (.44, -.86, -.19, .20, .044), (.52, -.60, -.21, .18, .040)], BONE, -1)
    S.teeth(j, "JawFace", [(.09, -1.68, -.24, .18, .040), (.18, -1.56, -.19, .40, .060), (.26, -1.26, -.20, .20, .044), (.34, -.94, -.20, .20, .044), (.41, -.64, -.20, .16, .040)], BONE, 1)


def body(clay):
    n = 0
    for part, a, z in PIECES:                               # the shell: broad closed rings with wide edges, light in the gaps
        for i in range(a, z, 2):
            k = min(i + 1, z)
            m = (LINE[i] + LINE[min(i + 2, 60)]) / 2
            d = X.unit(LINE[min(i + 2, 60)] - LINE[i])
            u = X.unit(UP[k] - d * (UP[k] @ d))
            q = np.linalg.norm(LINE[min(i + 2, 60)] - LINE[i])
            r = WIDE[k] * (1.10 if n % 2 else 1.03)
            S.pod(clay, part, [m + d * q * t for t in (-.40, -.24, .20, .36)], [(r * g, r * g * .97) for g in (.86, 1.04, 1.04, .86)], u, [FROST, GLASS if n % 2 else SEA, FROST], cut=.62)
            if n % 2 == 0 and i > 2:                        # a blade on every second ring
                h = (1.0, .70)[n // 2 % 2] * (.50 + 1.0 * WIDE[k])
                S.blade(clay, part, m + u * r * .98, u, -d, h, .30 * h ** .5, .11, ICE, lean=.6)
            n += 1
    for a in (0, 2.1, 4.2):                                 # three blades at the end of the tail
        S.blade(clay, "Tail2", LINE[1], X.unit((.35 * math.cos(a), -.55, 1.0 + .35 * math.sin(a))), (math.cos(a), 0, math.sin(a)), 1.25, .20, .10, ICE, lean=.35)


def bows(clay):
    for name, i, bow, amount, r0 in BOWS:                   # the bows of ice that carry the curtains of light, with thorns at their joints
        for s, tag in ((1, "L"), (-1, "R")):
            p = LINE[i]
            root = A((p[0] + s * WIDE[i] * .55, p[1], p[2] + .25))
            c = F.curve([root + A(q) * (s, 1, 1) for q in bow], 2 * (amount - 1))
            m = len(c) - 1
            idx = [round(m * t) for t in np.linspace(0, 1, 9 if name == "Wing" else 7)]
            S.pod(clay, name + tag, c[idx], [(r, r * 1.1) for r in np.linspace(r0, .08, len(idx))], (0, 1, 0), [GLASS] * (len(idx) - 3) + [FROST] * 2)
            for k in (.30, .56, .80):
                h = (1.15 - .5 * k) * (1 if name == "Wing" else .7)
                S.horn(clay, name + tag, [c[int(k * m)] - (0, 0, .06), c[int(k * m)] + A((s * .10, .04, .55)) * h, c[int(k * m)] + A((s * .40, .15, 1.0)) * h], (0, 1, 0), .17 * (1 if name == "Wing" else .8), ICE[1:], m=3)


def sculpt(b, clay):
    head(b, clay)
    body(clay)
    bows(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def drop_of(p, long, r):
    x, y = A((1.0, 0, 0)), A((0, 1.0, 0))
    return X.rings([X.ring_of(5, A(p, float) + (0, 0, -long * t), x, y, r * k) for t, k in ((0, .25), (.55, 1), (.80, .72), (1, .08))], list(RIME))


def gear(b, clay):
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    S.back(b)
    K.spark(b, f.at(EYES), f.R @ LOOK, .048)
    c = F.curve([f.at(q) for q in ANT], 12)
    for m in (lambda k: k, X.mirror):                       # silver cuffs with a stone at the root of the antlers, chains with drops of ice
        d = X.unit(c[2] - c[0])
        put("Head", m(X.rings(*X.turned(c[1], d, [(-.17, .30), (-.17, .43), (-.09, .47), (.09, .45), (.17, .41), (.17, .28)], [SILVER[0], SILVER[2], SILVER[1], SILVER[2], SILVER[0], SILVER[0]], 8), loop=True)))
        o = X.unit(A((0, -1.0, .1)) - d * (A((0, -1.0, .1)) @ d))
        set_, stone = X.jewel(c[1] + o * .46, o, .13, TEAL, SILVER, 6)
        put("Head", m(set_))
        put("HeadGlow", m(stone))
        a, z = c[3] + X.unit((.60, -.80, .50)) * 1.0, f.at((.76, -.10, .56))
        sag = [a + (z - a) * t - (0, 0, .62 * np.sin(np.pi * t)) for t in np.linspace(0, 1, 7)]
        put("Head", m(X.chain(sag, .34, .22, .046, SILVER, (1, 0, 0))), *[m(drop_of(sag[k] - A((0, 0, .06)), l, .08)) for k, l in ((1, .34), (3, .50), (5, .34))])
    n = f.R @ X.unit((0, -1, .22))                          # the crown: plates of silver that stand on the brow, the stone of the lights in the middle one
    for x, high, wide, back in ((.52, .40, .13, .18), (.30, .54, .155, .07), (0, .80, .20, 0)):
        for s in (1, -1) if x else (1,):
            foot = S.lay(clay, "Head", f.at((x * s, -.46 + back, 1.4)), f.R @ A((0, 0, 1.0)))[0]
            up = f.R @ X.unit((.10 * x * s, .22, 1))
            put("Head", X.plate(foot + up * high * HEAD_K * .92, f.R @ A((.6 * x * s, -1, .22)), -up, wide * HEAD_K, high * HEAD_K, (RIME[0], RIME[1], SILVER[2]), .08, .0, rivets=False))
            if not x:
                set_, stone = X.jewel(foot + up * high * HEAD_K * .46 + n * .12, n, .26, GREEN, SILVER, 8, long=1.35)
                put("Head", set_)
                put("HeadGlow", stone)
    # scales of ice over the light inside it (2026-12-29: between two rings the bare glow lay across its belly like a lamp): seven to a row, each row half a scale
    # further round and its ends over the next one's roots, so that the aurora burns only in the gaps
    for name, a, z in (("Body", 19, 32), ("Chest", 32, 44)):
        for i in range(a, z):
            p, d, side = AXES[i]
            q, r = np.linalg.norm(LINE[i + 1] - LINE[i]), WIDE[i] * .93
            for k in range(7):
                t = 2 * math.pi * (k + .5 * (i % 2)) / 7
                o = side * math.sin(t) + UP[i] * math.cos(t)
                x, tip = np.cross(d, o), o * .10 * r + d * q * .80         # its free end lifts, against the way of its head
                row = lambda g, h: [p + o * (r + h) + tip * v + x * r * .395 * u for u, v in A([(-.62, -.84), (.62, -.84), (1, -.30), (.74, .52), (0, .98), (-.74, .52), (-1, -.30)]) * g]      # noqa: E731, B023
                deep, mid, light_ = ICE[0][2 - (i + k) % 3], ICE[1][(i + 2 * k) % 3], ICE[2][(i * 2 + k) % 3]
                put(name, X.rings([row(.96, -.10), row(1, 0), row(.72, .07 * r)], [deep, F.mix(mid, light_, .35)]))
    for name, i, light in (("Neck", 49, GREEN), ("Body", 27, None), ("Tail", 13, None)):         # collar and bands of silver
        p, d, side = AXES[i]
        up, r, h = UP[i], WIDE[i] * 1.14, .15 + .10 * WIDE[i]
        put(name, K.sleeve(p - d * h, p + d * h, up, r, r * .97, [SILVER[0], SILVER[2], SILVER[1], RIME[0], SILVER[1], SILVER[2], SILVER[0], SILVER[0]], ((0, -.10), (0, .05), (.14, .14 * r), (.28, .05), (.72, .05), (.86, .14 * r), (1, .05), (1, -.10)), .5))
        for o in (side, -side, up):
            put(name, X.stud(p + o * r * 1.06, o, .11 + .05 * WIDE[i], SILVER, 6))
        if light:
            set_, stone = X.jewel(p - up * r * 1.12, -up, .27, light, SILVER, 8, up=d, long=1.15)
            put(name, set_)
            put(name + "Glow", stone)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
