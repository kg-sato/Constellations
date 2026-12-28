"""CircuitCobra, version B "all blocks": a king cobra without legs. Its coils are one line of crossed blocks with rows of broad scales; between the rows runs a groove, and in it lies
the path of light with the chips. The hood is laid from planks like a roof, night green in front and violet behind, held by five ribs and a rim of beams with hooks; paths of light lie
on it. The head is a broad wedge under the great shields that a cobra has, its jaw torn open. Finely cut are only its things: the crest with its jewel, the blades, the two eyes of the
hood, the chips, the rings and the plug of its tail, the crown of chips.
    python tools/art/turn.py tools/art/beasts_form/B/CircuitCobra.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _scaled as S  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "CircuitCobra", "slit", 1.0, 1.2, 4.0, .07
FACE = 5.2
CLOSE = [("HoodL", 6.4, 4, 0), ("Coil3", 7.4, 16, 40), ("Neck", 5.6, 8, 150), ("Tail", 5.0, 12, -20), ("Head", 5.0, 30, 150)]
POSE = {"Neck": (10, 0, 12), "Head": (-10, 0, 14), "Jaw": (-22, 0, 0), "HoodL": (0, 0, -20), "HoodR": (0, 0, 20), "Coil": (0, 0, 6), "Coil2": (0, 0, 6), "Coil3": (0, 0, 6), "Tail": (0, 0, 8)}
SHADE = .75
SKIN = K.fur((146, 124, 244), (84, 68, 178), (50, 38, 122), (28, 20, 74))
TOP, HIDE, LOW, INK = SKIN(.42), SKIN(), SKIN(-.42), SKIN(-.85)
STEEL = ((246, 244, 255), (200, 194, 238), (122, 112, 184))
BRIGHT = ((255, 255, 255), (232, 230, 252), (160, 152, 212))
VIOLET = ((214, 150, 255), (164, 92, 236), (96, 48, 172))
PLUM = ((174, 108, 244), (128, 66, 204), (76, 36, 146))
BONE = ((255, 255, 255), (240, 242, 255), (184, 180, 224))
GUM = ((206, 60, 160), (168, 40, 132), (108, 22, 92))
MAW = ((150, 30, 120), (116, 22, 94), (72, 14, 62))
PIT = ((20, 16, 46), (14, 10, 34), (10, 8, 26))
CHIP = ((24, 18, 50), (58, 48, 104), (120, 106, 190))
LIGHT = (90, 255, 150)
SHINE = (LIGHT,) * 3
P, HEAD_K, TILT, HINGE, GAPE = A((0, -.96, 7.38)), 1.86, 10, A((0, -.32, -.20)), 42
EYES, LOOK = A((.50, -.74, .16)), X.unit((.58, -.78, .14))
NECK = F.curve([(0, 1.30, 3.40), (0, 1.14, 4.30), (0, .72, 5.30), (0, .08, 6.20), (0, -.62, 6.95)], 9)
GIRTH = np.linspace(.85, .66, 10)
T = np.linspace(0, 1020 / 360, 42)
TURNS, RAD = np.radians(np.linspace(-60, 960, 42)), np.where(T < 2.25, 3.15 - .86 * T, np.interp(T, [2.25, 2.84], [1.215, .10]))
COIL = np.c_[np.cos(TURNS) * RAD, 1.30 + np.sin(TURNS) * RAD, .70 + .70 * np.clip(T - .45, 0, 1.9)]
THICK = np.interp(T, [0, .3, 1, 2.9], [.62, .74, .78, .70])
TAIL = F.curve([COIL[1], COIL[0], (.45, -2.26, .60), (-1.10, -2.62, .54), (-2.55, -2.36, .62), (-3.30, -2.00, 1.24), (-3.52, -1.84, 2.02)], 9)
of = lambda i: "Coil3" if i < 14 else "Coil2" if i < 28 else "Coil"                                             # noqa: E731
_z, _w = A([3.10, 4.00, 5.00, 6.00, 7.00, 7.90, 8.50]), A([.12, 2.00, 3.60, 4.60, 4.60, 3.40, 1.10])
HOOD = F.curve(np.c_[_w, A([1.30, 1.20, .88, .42, .16, .40, .70]), _z], 60)      # width, depth and height of the hood from below to its top
EYE_AT = A((2.55, 0, 5.95))
PATHS = [[(-.90, -.90), (-.62, -.62), (-.62, -.30)], [(-.62, -1.12), (-.30, -.80), (-.30, -.48)], [(-.98, .10), (-.50, .10)], [(-.95, .66), (-.68, .66), (-.40, .40)],
         [(-.80, 1.06), (-.30, 1.06), (-.02, .80), (-.02, .50)], [(.88, .70), (.62, .70), (.36, .44)], [(1.02, .16), (.50, .16)], [(.62, -.42), (.42, -.28)], [(.14, -.84), (.14, -.48)]]
KEPT = ("Halo", "HaloGlow")                                 # the crown of chips stays as it was cut


def hood_at(v, u):
    """a place on the hood: v = 0 .. 6 from its foot to its top, u = 0 .. 1 from the neck to its rim"""
    w, y, z = (np.interp(v, np.linspace(0, 6, 61), HOOD[:, i]) for i in range(3))
    return A((.16 + (w - .16) * u, y - .12 - .56 * u ** 2 * w / 2.6 + .10 * u, z + .20 * u * w / 2.6))


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith("Lid") and n not in KEPT:
            empty(p)
    R = K.turn((TILT, 0, 0))
    b.head = Frame(clay, "Head", P, R=R, k=HEAD_K)
    J = K.turn((TILT + GAPE, 0, 0))
    b.jaw = Frame(clay, "Jaw", b.head.at(HINGE) - J @ HINGE * HEAD_K, R=J, k=HEAD_K)
    K.eye_place(b, b.head.at(EYES), R @ LOOK, .42, .23, (34, 26, 78))


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    one = lambda c, h, rot=(0, 0, 0), tone=HIDE, **k: f.add(c, h, rot, tone, twin=False, **k)                   # noqa: E731
    two = lambda c, h, rot=(0, 0, 0), tone=HIDE, **k: f.add(c, h, rot, tone, twin=True, **k)                    # noqa: E731
    bar = lambda a, z, up, w, t, tone=HIDE, **k: f.bar(a, z, up, w, t, tone, **dict(dict(twin=True, bev=.022), **k))        # noqa: E731
    # masses: skull, the glands that make a cobra's head broad behind, the snout in two steps, the nape
    one((0, .14, .10), (.50, .46, .28))
    two((.58, .06, -.03), (.25, .42, .20), (4, 0, 7), LOW, bev=.10)
    one((0, -.70, .07), (.39, .42, .21))
    one((0, -1.10, .05), (.32, .23, .165), bev=.06)
    one((0, .56, -.06), (.44, .26, .28), (-14, 0, 0), LOW, bev=.08)
    # the great shields on its head, the front one under the next
    one((0, -1.32, .07), (.13, .06, .14), (-12, 0, 0), HIDE, bev=.05)
    two((.125, -.98, .235), (.120, .20, .045), (17, 9, 0), TOP, bev=.03)
    two((.155, -.66, .325), (.150, .21, .045), (13, 8, 0), HIDE, bev=.03)
    one((0, -.24, .40), (.165, .28, .045), (7, 0, 0), TOP, bev=.03)
    two((.235, .24, .395), (.215, .30, .050), (-5, 8, 5), HIDE, bev=.03)
    two((.56, .22, .24), (.16, .30, .055), (-6, 34, 6), TOP, bev=.03)
    # nostrils
    two((.245, -1.255, .125), (.090, .11, .085), (8, 0, 14), TOP, bev=.04)
    two((.262, -1.368, .135), (.046, .02, .040), (8, 0, 14), PIT, bev=0)
    # scales of the lip, gum, the roof of the mouth, the dark throat
    lip = [(.0, -1.36, -.10), (.24, -1.31, -.10), (.37, -1.04, -.12), (.45, -.76, -.13), (.55, -.48, -.12), (.68, -.18, -.08), (.76, .10, -.04)]
    S.line(f, lip, (1, -.35, 0), .072, .050, (HIDE, TOP))
    S.line(f, lip[:6], (1, -.35, 0), .040, .040, (GUM,), shift=(-.03, .03, -.085), bev=0)
    one((0, -.70, -.135), (.36, .58, .02), tone=GUM, bev=0)
    for i in range(3):
        one((0, -.44 - .28 * i, -.165), (.28 - .04 * i, .05, .022), tone=((226, 92, 180), (190, 56, 150), (120, 30, 100)), bev=0)
    one((0, -.22, -.30), (.44, .07, .24), (24, 0, 0), MAW, bev=0)
    two((.45, -.24, -.26), (.06, .16, .17), (20, 0, -10), GUM, bev=0)
    # the eye under two heavy brows, the bone below it, scales on the cheek
    e = K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, HIDE)
    K.eye_blocks(e, HIDE, LOW, INK, PIT, fall=-17, slant=-13, s=1.15)
    bar((.18, -.96, .245), (.72, -.50, .355), (.1, -.5, 1), .075, .065, TOP, bev=.03)
    two((.60, -.20, .24), (.18, .30, .13), (4, 8, -10), LOW, bev=.04)
    bar((.29, -.72, .335), (.78, -.14, .400), (.1, -.35, 1), .095, .060, HIDE, bev=.03)
    bar((.42, -1.00, .005), (.82, -.16, .030), (.8, -.4, .2), .062, .060, TOP, bev=.03)
    f.coat((.83, .04, .02), (1, 0, 0), (0, 1, -.1), 3, 3, .150, .25, (TOP, HIDE, LOW), lift=10, thick=.05)
    # the jaw: floor, rails, a chin, muscles, three plates below
    j.add((0, -.72, -.345), (.34, .50, .085), tone=LOW)
    j.add((0, -1.14, -.330), (.24, .15, .080), tone=HIDE, bev=.05)
    j.add((.47, -.34, -.330), (.11, .24, .140), (0, 0, -8), LOW, twin=True, bev=.06)
    rim = [(.0, -1.29, -.285), (.21, -1.24, -.285), (.33, -.96, -.275), (.45, -.56, -.270), (.55, -.20, -.260)]
    S.line(j, rim, (1, -.35, 0), .068, .048, (TOP, HIDE))
    S.line(j, rim, (1, -.35, 0), .034, .036, (GUM,), shift=(-.03, .03, .075), bev=0)
    j.add((0, -.76, -.250), (.32, .46, .02), tone=MAW, bev=0)
    for i, (y, w) in enumerate(((-1.06, .19), (-.76, .27), (-.42, .34))):
        j.add((0, y, -.435 - .012 * i), (w, .20, .045), (6, 0, 0), STEEL, bev=.03)
    # its forked tongue of light
    for a, z, w in (((0, -.36, -.17), (0, -.90, -.07), .100), ((0, -.86, -.07), (0, -1.36, -.10), .080)):
        j.bar(a, z, (0, 0, 1), w, .032, SHINE, twin=False, part="JawGlow")
    j.bar((.035, -1.32, -.10), (.11, -1.62, -.02), (0, 0, 1), .046, .028, SHINE, twin=True, part="JawGlow")
    j.bar((.105, -1.58, -.035), (.23, -1.85, .09), (0, 0, 1), .030, .024, SHINE, twin=True, part="JawGlow")
    # fangs like sabres with a drop of light, small teeth behind them
    clay.horn("HeadFace", [f.at(p) for p in F.curve([(.27, -1.16, -.10), (.30, -1.29, -.46), (.28, -1.20, -.97)], 4)], f.R @ A((0, -1.0, 0)), .098 * HEAD_K, (BONE,), slim=(1, .84, .62, .34), twin=True)
    f.add((.27, -1.155, -.17), (.125, .115, .070), (0, 0, 0), GUM, twin=True, bev=.03)
    f.add((.28, -1.19, -1.045), (.045, .045, .075), (0, 0, 45), SHINE, twin=True, part="HeadGlow", bev=0)
    S.teeth(f, "HeadFace", [(.43, -.88, -.20, .17, .036), (.48, -.70, -.20, .20, .038), (.54, -.52, -.20, .16, .036)], BONE, -1)
    S.teeth(j, "JawFace", [(.195, -1.20, -.21, .30, .056), (.33, -.96, -.20, .15, .034), (.38, -.79, -.20, .19, .036), (.43, -.62, -.20, .16, .034), (.48, -.45, -.20, .13, .032)], BONE, 1)


def coils(clay):
    for q in S.spine(clay, of, COIL, THICK * .95, THICK * .88, (HIDE, LOW), bev=(0, 0)):
        i = q.i
        if i > 38:
            continue
        S.scales(clay, q, (24, 56, 124) if i < 14 else (24, 56), (TOP, HIDE, LOW) if i % 2 else (HIDE, TOP, HIDE), wide=.29, long=1.12, thick=.055, lift=7)
        if i < 1 or i % 4 == 3:                             # in the groove between them lies a chip or the path of light, high and low by turns
            continue
        at = lambda t, g: S.skin(q, g)[0] + q.way * q.long * t                                                 # noqa: E731, B023
        g, w = (82, 98)[i % 4 == 1], .058
        clay.bar(q.part + "Glow", at(-.50, g), at(.50, g), q.side, w, .070, SHINE)
        if i % 4 == 1:
            for e in (-.46, .46):
                clay.bar(q.part + "Glow", at(e, 80), at(e, 100), q.side, w, .066, SHINE)


def neck(clay):
    column = [(0, 1.42, 1.90), (0, 1.43, 2.46), (0, 1.40, 3.02), (0, 1.30, 3.60)]
    for q in S.spine(clay, "Body", column, (1.05, 1.01, .97, .93), (1.0, .95, .90, .86), (LOW, HIDE), (0, 1, 0), bev=(0, 0)):
        S.scales(clay, q, (38, -38, 78, -78, 116, -116), (TOP, TOP, HIDE, HIDE, HIDE, HIDE) if q.i % 2 else (HIDE, HIDE, TOP, TOP, LOW, LOW), wide=.30, long=.95, thick=.055, way=-1)
        S.shields(clay, q, (STEEL, BRIGHT), wide=.76, lean=.20, long=.68)
    for q in S.spine(clay, "Neck", NECK, GIRTH * 1.10, GIRTH, (HIDE, LOW), (0, 1, 0), bev=(0, 0)):
        i = q.i
        S.shields(clay, q, (STEEL, BRIGHT), wide=.86 - .012 * i, thick=.10, lean=.24, long=.70)
        S.scales(clay, q, (32, -32, 66, -66), (TOP, TOP, HIDE, HIDE) if i % 2 else (HIDE, HIDE, TOP, TOP), wide=.32, long=1.15, thick=.055, way=-1)
        if i:                                               # the cooling fins down its back: three high ones, one low one by turns
            k = (.70, 1.0)[i % 2]
            for x in (-.27, 0, .27) if i % 2 else (0,):
                S.blade(clay, "Neck", q.mid + A((x, 0, 0)) + q.up * q.high * .92, q.up + A((x * .5, 0, 0)), -q.way, .80 * k, .25 * k ** .5, .055, (PLUM, VIOLET, VIOLET) if i % 2 else (INK, LOW, HIDE), lean=-.5)
        if i % 2:
            for e in (1, -1):
                p, o = S.skin(q, 92 * e)
                clay.bar("NeckGlow", p - q.way * .20 + q.up * .14, p + q.way * .20 + q.up * .14, o, .060, .085, SHINE)


def hood(clay):
    def normal(v, u):
        a, c = hood_at(v, min(u + .05, 1)) - hood_at(v, u - .05), hood_at(min(v + .1, 6), u) - hood_at(v - .1, u)
        n = X.unit(np.cross(a, c))
        return (n if n[1] < 0 else -n), X.unit(c)

    def planks(edge, count, off, thick, sign, tone):
        """strips that run with the rim from the foot of the hood to its top, each in `count` planks, the upper one with its lower end over the next; every second strip half a plank higher"""
        for c, (a, z) in enumerate(zip(edge, edge[1:])):
            cuts = np.linspace(.10, 5.42, count + 1)
            cuts = cuts if c % 2 == 0 else np.r_[cuts[0], (cuts[1:] + cuts[:-1]) / 2, cuts[-1]]
            u = (a + z) / 2
            for r, (v0, v1) in enumerate(zip(cuts, cuts[1:])):
                v = (v0 + v1) / 2
                n = normal(v, u)[0] * sign
                half = np.linalg.norm(hood_at(v, z) - hood_at(v, a)) / 2
                clay.bar("HoodL", hood_at(v0, u) + n * .05, hood_at(v1, u) - n * .03, n, half * 1.07, thick, tone(v, r + c), twin=True, cut=(-.08, 1.06), lift=off + .018 * (c % 2))
    green = lambda v, k: tuple(tuple(np.clip(A(q) * (.92 + .075 * v) * (1.09 if k % 2 else .97), 0, 255)) for q in ((44, 158, 138), (28, 118, 108), (16, 76, 80)))         # noqa: E731
    planks((.10, .34, .57, .79, .985), 9, .02, .060, 1, green)
    planks((.08, .40, .70, .985), 6, .10, .070, -1, lambda v, k: (HIDE, LOW)[k % 2])
    for v in (1, 2, 3, 4, 5):                               # five ribs behind it
        p = [hood_at(v, u) + (0, .24, .06) for u in (.12, .42, .72, .99)]
        for i in range(3):
            clay.bar("HoodL", p[i], p[i + 1], (0, 1, 0), (.165, .135, .105)[i], (.17, .14, .11)[i], (PLUM, VIOLET)[i % 2], twin=True, cut=(-.05, 1.05))
    rim = [hood_at(v, 1) + (0, .05, 0) for v in np.linspace(0, 6, 13)]
    r = A([.09, .13, .16, .18, .195, .20, .205, .205, .20, .185, .16, .11])
    for i in range(11):                                     # it ends before the blades of the head
        clay.bar("HoodL", rim[i], rim[i + 1], (0, -1, 0), r[i], r[i] * 1.12, (VIOLET, PLUM)[i % 2], twin=True, cut=(-.06, 1.06), bev=.03)
    for i, k in ((3, .62), (5, .84), (7, 1.0), (9, .80), (11, .5)):
        d = X.unit((1, -.25, .30 + .10 * (i - 6)))
        clay.add("HoodL", rim[i], A((.24, .24, .24)) * (.5 + .5 * k), (0, -45, 0), PLUM, twin=True, bev=0)
        clay.horn("HoodL", [rim[i] + d * .08, rim[i] + d * .42 * k, rim[i] + d * .66 * k, rim[i] + d * .86 * k], rim[i + 1] - rim[i - 1], .124 * k ** .4, (STEEL, STEEL, BRIGHT), slim=(1, .66, .34), twin=True)
    # the paths of light on its front, a square pad where each of them ends
    on = lambda q: S.lay(clay, "HoodL", EYE_AT + (q[0] * 1.74, 0, q[1] * 1.74), (0, -1, 0))                    # noqa: E731
    for way in PATHS:
        way = [A(q, float) for q in way]
        for a, z in zip(way, way[1:]):
            m = max(1, int(round(np.linalg.norm(z - a) * 1.74 / .60)))
            pts = [on(a + (z - a) * t) for t in np.linspace(0, 1, m + 1)]
            for (p, n), (q, o) in zip(pts, pts[1:]):
                clay.bar("HoodLGlow", p, q, n + o, .062, .050, SHINE, twin=True, cut=(-.05, 1.05), lift=.035)
        p, n = on(way[0])
        clay.bar("HoodLGlow", p - (0, 0, .12), p + (0, 0, .12), n, .12, .060, SHINE, twin=True, lift=.035)


def tail(clay):
    r = np.linspace(.62, .29, 10)
    for q in S.spine(clay, "Tail", TAIL, r, r * .94, (HIDE, LOW), bev=(0, 0)):
        if q.i:
            S.scales(clay, q, (28, -28, 72, -72), (TOP, HIDE, LOW, HIDE) if q.i % 2 else (HIDE, TOP, HIDE, LOW), wide=.31, long=1.12, thick=.05)


def sculpt(b, clay):
    head(b, clay)
    coils(clay)
    neck(clay)
    hood(clay)
    tail(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beast_facets import both, hull
    from beasts import _gear as G
    from beasts import _mech as M
    from beasts import _s9_cyber as C
    h = b.head
    in_head = lambda *shapes: [(F.move(s, rot=(TILT, 0, 0))[0] * HEAD_K + P, s[1]) for s in shapes]             # noqa: E731
    in_jaw = lambda *shapes: in_head(*[F.move(s, rot=(GAPE, 0, 0), about=HINGE) for s in shapes])               # noqa: E731

    def pin(a, z, out, r):
        w = X.unit(z - a)
        n = X.unit(out - w * (out @ w))
        return X.rings([[p + np.cross(w, n) * x * r * k + n * y * r * k for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                        for p, k in ((a, 1), (z, .72))], [CHIP[2]])
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    violet, steel = M.metal((184, 112, 255), (82, 38, 168)), M.metal((216, 214, 250), (120, 112, 180))
    K.spark(b, h.at(EYES), h.R @ LOOK, .048)
    # the crest over its brow with the jewel, two blades with a burning edge, two of violet below, plates on the jaw
    b.solid("Head", in_head(hull([(.05, -1.06, .30), (.16, -.60, .42), (.22, .10, .46), (.04, .66, .50), (.04, -.98, .42), (.10, -.56, .64), (.10, .10, .76), (.02, .50, .78)], True)), violet)
    C.wear(b, "Head", G.place(G.jewel(.20, LIGHT, [(0, (110, 104, 170)), (.5, (190, 184, 232)), (1, (246, 244, 255))], LIGHT), h.at((0, -.46, .69)), (0, -.62, .78)), LIGHT)
    for s in (1, -1):
        cut, fire = C.sword((.46, -.02, .44), (1.02, 1.62, .66), (.5, 0, 1), .27, .08, 1)
        b.solid("Head", in_head(C.side(s)(cut)), steel)
        b.solid("HeadGlow", in_head(C.side(s)(fire)), LIGHT)
        cut, _ = C.sword((.74, .10, .08), (1.18, 1.10, .20), (.3, 0, 1), .18, .07, 1)
        b.solid("Head", in_head(C.side(s)(cut)), violet)
    b.solid("Jaw", in_jaw(*both(M.plate((.505, -.62, -.35), (1, -.25, -.2), (0, 0, 1), [(-.36, .10), (.34, .12), (.28, -.12), (-.22, -.14)], .08, .76))), violet)
    # the two eyes of the hood: a chip with eight pins, a ring of light, a slit
    q, o = S.lay(clay, "HoodL", EYE_AT, (0, -1, 0))
    v = [S.lay(clay, "HoodL", EYE_AT + (x, 0, z), (0, -1, 0))[0] for x, z in ((.6, 0), (-.6, 0), (0, .6), (0, -.6))]
    o = X.unit(np.cross(v[0] - v[1], v[2] - v[3]))
    o = o if o[1] < 0 else -o
    q = q + o * max((p - q) @ o for p in v + [q])
    d, m, l = X.tones(CHIP)
    x = X.unit(np.cross((0, 0, 1.0), o))
    u = np.cross(o, x)
    for t in "LR":
        flip = (lambda s: s) if t == "L" else X.mirror
        rows, cols = X.turned(q, o, [(-.12, .60), (-.12, .74), (.10, .74), (.17, .66), (.12, .60)], [d, m, l, m, d], 8)
        put("Hood" + t, flip(X.rings(rows, cols, loop=True)), flip(X.rings([X.ring_of(8, q + o * e, x, u, .62) for e in (-.10, .07)], [d * .7])))
        for i in range(8):
            a = math.pi / 4 * (i + .5)
            w = x * math.cos(a) + u * math.sin(a)
            put("Hood" + t, flip(pin(q + w * .68 + o * .04, q + w * .98 + o * .04, o, .075)))
        g = C.side(1 if t == "L" else -1)
        b.solid("Hood" + t + "Glow", [g(M.hoop(q + o * .13, o, .52, .08, .06, 8, 22.5, bevel=1)),
                                      g(hull([q + o * .20 + x * c + u * e for c, e in ((-.13, 0), (.13, 0), (-.05, .39), (.05, -.39))] + [q + o * .06 + x * c + u * e for c, e in ((-.17, 0), (.17, 0), (-.07, .44), (.07, -.44))]))], LIGHT)
    # chips in the groove of the coils, by turns violet and burning
    for i in range(3, 39, 4):
        a, z = COIL[i], COIL[i + 1]
        way = X.unit(z - a)
        out = X.unit(np.cross(way, (0, 0, 1.0)))
        r = (THICK[i] + THICK[i + 1]) / 2 * .95 * .98
        p = (a + z) / 2 + out * (r + .03)
        v = np.cross(out, way)
        box = lambda k, e: [p + out * e + way * x * k + v * y * k for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]          # noqa: E731, B023
        put(of(i), X.rings([box(.27, -.10), box(.27, .06), box(.23, .10), box(.15, .06)], [CHIP[0], CHIP[2], CHIP[1]]),
            *[pin(p + way * e * .24 + v * c, p + way * e * min(.46, np.linalg.norm(z - a) * .47) + v * c, out, .05) for e in (1, -1) for c in (-.13, .13)])
        put(of(i) + ("Glow" if i // 4 % 2 else ""), X.rings([box(.15, .02), box(.15, .11), box(.09, .17)], [((176, 108, 255), LIGHT)[i // 4 % 2]]))
    # rings and plug of its tail
    e, d = TAIL[9], X.unit((-.22, .10, .97))
    d0, m0, l0 = X.tones((PLUM[2], PLUM[1], VIOLET[0]))
    for i, r in ((8, .40), (7, .45)):
        t = X.unit(TAIL[i + 1] - TAIL[i - 1])
        put("Tail", X.rings(*X.turned(TAIL[i], t, [(-.10, r * .8), (-.05, r * 1.16), (.05, r * 1.16), (.10, r * .8)], [m0, l0, d0, d0], 8), loop=True))
    put("Tail", X.rings(*X.turned(e, d, [(-.24, .30), (.02, .42), (.08, .49), (.50, .49), (.58, .42), (.64, .36)], [d0, d0, m0, l0, m0], 8)))
    b.solid("TailGlow", [hull([e + d * a + A((x, y, 0)) for a, w in ((.58, .09), (1.26, .09), (1.42, .05)) for x in (c - w, c + w) for y in (-.11, .11)]) for c in (-.21, .21)], LIGHT)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
