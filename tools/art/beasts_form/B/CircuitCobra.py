"""CircuitCobra, version B: a king cobra without legs, few closed pieces with wide edges. Each round of its coils is one piece of broad rings with two rows of large scales; below them runs
the path of light with the chips. Each half of the hood is one closed skin, night green in front and violet behind, with five ribs, a rim and hooks; paths of light lie on it. The
head is a broad wedge, its jaw torn open. Finely cut are only its things: the crest with its jewel, the blades, the two eyes of the hood, the chips, the rings and the plug of its tail,
the crown of chips.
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
TOP, HIDE, LOW, INK = SKIN(.38), SKIN(), SKIN(-.38), SKIN(-.85)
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
         [(-.80, 1.06), (-.30, 1.06), (-.02, .80), (-.02, .50)], [(.88, .70), (.62, .70), (.36, .44)], [(1.02, .16), (.50, .16)], [(.52, -.36), (.38, -.26)], [(.08, -.74), (.08, -.46)]]
SKULL = [(.66, -.18, .34, .38, .30, .12), (.30, -.25, .46, .64, .44, .17), (-.10, -.24, .48, .64, .42, .16), (-.52, -.18, .40, .50, .33, .12), (-.92, -.14, .30, .385, .27, .09), (-1.22, -.12, .23, .34, .24, .09), (-1.38, -.06, .18, .25, .18, .06)]
GLAND = [(-.70, (.10, .50), -.20, .02, .06), (-.22, (.10, .78), -.25, .12, .11), (.22, (.10, .87), -.27, .14, .13), (.56, (.10, .64), -.20, .10, .10)]
LIP = [(-1.37, (.0, .235), -.165, -.02, .04), (-1.12, (.06, .385), -.195, .0, .06), (-.70, (.10, .49), -.215, -.03, .06), (-.30, (.12, .67), -.19, -.01, .06), (.04, (.14, .77), -.12, .03, .05)]
JAW = [(-.10, -.48, -.24, .44, .52, .11), (-.50, -.47, -.25, .40, .49, .10), (-.90, -.43, -.25, .29, .37, .08), (-1.18, -.40, -.24, .20, .26, .06), (-1.31, -.35, -.27, .13, .17, .03)]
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
    S.eye_place(b, b.head, EYES, LOOK, 1.2, EYE, (34, 26, 78))


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, S.under(len(SKULL) - 1, HIDE, GUM), rows=SKULL)
    K.cheeks(f, HIDE, rows=GLAND)
    K.lips(f, TOP, rows=LIP, gum=GUM)
    K.jaw(j, S.under(len(JAW) - 1, HIDE, STEEL, MAW), rows=JAW)
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, HIDE), HIDE, HIDE, INK, PIT, fall=-17, slant=-16, s=1.2)
    K.brow(f, TOP, ((.10, -1.12, .24), (.24, -.92, .36), (.52, -.56, .50), (.80, -.16, .52), (.90, .10, .44)), .13, .075)
    # nostrils: two rims that grow out of the tip of the snout, a dark hole in each
    f.form([(-1.02, (.10, .26), .08, .20, .03), (-1.22, (.09, .33), .02, .245, .06), (-1.37, (.12, .32), .04, .215, .05)], TOP)
    S.nostril(f, (.222, -1.375, .128), (.052, .042), PIT)
    f.add((0, -.24, -.30), (.42, .07, .24), (24, 0, 0), MAW, twin=False, bev=0)
    for i in range(3):
        f.add((0, -.46 - .26 * i, -.15), (.25 - .03 * i, .05, .030), tone=((226, 92, 180), (190, 56, 150), (120, 30, 100)), twin=False, bev=0)
    # its forked tongue of light, in one piece to the fork
    up = j.R @ A((0, 0, 1.0))
    S.pod(clay, "JawGlow", [j.at(p) for p in ((0, -.30, -.18), (0, -.80, -.09), (0, -1.38, -.10))], [(.19, .06), (.17, .06), (.12, .05)], up, SHINE)
    S.pod(clay, "JawGlow", [j.at(p) for p in ((.035, -1.32, -.10), (.11, -1.60, -.03), (.24, -1.88, .10))], [(.085, .05), (.075, .045), (.02, .02)], up, SHINE, "trap", twin=True)
    # fangs like sabres with a drop of light, small teeth behind them and below
    S.horn(clay, "HeadFace", [f.at(p) for p in ((.27, -1.13, -.06), (.30, -1.29, -.46), (.28, -1.20, -1.00))], f.R @ A((0, -1.0, 0)), .20, (BONE,), tip=.10, m=5, twin=True)
    S.pod(clay, "HeadFace", [f.at(p) for p in ((.27, -1.12, -.08), (.275, -1.16, -.18), (.285, -1.20, -.27))], [(.24, .23), (.27, .26), (.225, .21)], f.R @ A((0, -1.0, 0)), GUM, twin=True)
    f.add((.28, -1.19, -1.045), (.045, .045, .075), (0, 0, 45), SHINE, twin=True, part="HeadGlow", bev=0)
    S.teeth(f, "HeadFace", [(.45, -.84, -.18, .24, .046), (.51, -.62, -.17, .20, .042), (.58, -.42, -.15, .16, .038)], BONE, -1)
    S.teeth(j, "JawFace", [(.18, -1.18, -.25, .36, .056), (.30, -.92, -.25, .20, .042), (.36, -.70, -.25, .20, .042), (.42, -.48, -.25, .16, .038)], BONE, 1)


def coils(clay):
    got = S.spine(clay, [("Coil3", 0, 14), ("Coil2", 14, 28), ("Coil", 28, 41)], COIL, THICK * .97, THICK * .90, (TOP, HIDE, LOW), bands=2, step=.06)
    for q in got[:39]:                                      # two clear rows of large scales on the outer shoulder of the coil
        if q.i < 28:
            S.scales(clay, q, (16, 56), lambda g: TOP if g < 30 else HIDE, wide=.36, long=1.30, thick=.08)
        elif q.i % 2 == 0 and q.i < 36:
            S.scales(clay, q, (40,), TOP, wide=.40, long=2.45, thick=.08)
    for i in range(0, 39, 4):                               # below them the path of light, one closed line from chip to chip with two steps at right angles
        at = lambda k, t, h: got[k].mid + got[k].way * got[k].long * t + got[k].side * (got[k].wide + .02) + got[k].up * h        # noqa: E731
        pts = [at(i + k, t, h) for k, t, h in ((0, -.44, .14), (0, .47, .14), (1, -.42, -.14), (1, .42, -.14), (2, -.47, .14), (2, .44, .14)) if i + k < 39 and (i or k)]
        if len(pts) > 1:
            S.pod(clay, got[i + 1].part + "Glow", pts, [(.062, .06)] * len(pts), got[i + 1].side, SHINE, "trap")


def neck(clay):
    column = [(0, 1.42, 1.90), (0, 1.43, 2.46), (0, 1.40, 3.02), (0, 1.30, 3.60)]
    low = S.spine(clay, "Body", column, (1.08, 1.02, .97, .93), (1.02, .95, .90, .86), (TOP, HIDE, HIDE), (0, 1, 0), bands=1, step=.05)
    top = S.spine(clay, "Neck", NECK, GIRTH * 1.12, GIRTH, (TOP, HIDE, HIDE), (0, 1, 0), bands=3, step=.05)
    for part, got, w in (("Body", low, .74), ("Neck", top, .80)):           # the plates of its throat: one closed flight of steps in each part
        q = [s.z - s.up * s.high * .97 for s in got[::-1]] + [got[0].a - got[0].up * got[0].high * .97]
        S.throat(clay, part, q, [-s.up for s in got[::-1]] + [-got[0].up], [s.wide * w for s in got[::-1]] + [got[0].wide * w], (STEEL,), .17)
    for q in low[1:]:
        S.scales(clay, q, (44, -44, 92, -92), HIDE, wide=.36, long=1.35, way=-1, thick=.08)
    for q in top[1::2]:                                     # two rows of large scales on each side of its back, between them the cooling fins, three abreast
        S.scales(clay, q, (52, -52, 88, -88), HIDE, wide=.34, long=2.3, way=-1, thick=.08)
        for x in (-.27, 0, .27):
            S.blade(clay, "Neck", q.mid + A((x, 0, 0)) + q.up * q.high * .95, q.up + A((x * .5, 0, 0)), -q.way, .82, .27, .075, (PLUM, VIOLET, VIOLET), lean=-.5)
        for s in (1, -1):
            p, o = S.skin(q, 112 * s)
            S.pod(clay, "NeckGlow", [p - q.way * .24, p + q.way * .24], [(.06, .06)] * 2, o, SHINE, "trap")


def hood(clay):
    # one closed skin a side in four strips that share their edges: green in front, violet behind
    vs, us = np.linspace(.04, 5.50, 10), (.04, .28, .52, .77, 1.0)
    grid = [[hood_at(v, u) for u in us] for v in vs]
    green = lambda i, j: tuple(tuple(np.clip(A(q) * (.92 + .042 * i) * (1.06 if j % 2 else .97), 0, 255)) for q in ((44, 158, 138), (30, 124, 112), (18, 84, 86)))        # noqa: E731
    S.sheet(clay, "HoodL", grid, (0, -1, 0), green, lambda i, j: (HIDE, LOW)[j % 2], thick=.20, step=0, twin=True)                      # 30 December: no steps, their violet edges were thin lines on the green
    # the paths of light on its front, each one closed line with a square pad at its end
    on = lambda q: S.lay(clay, "HoodL", EYE_AT + (q[0] * 1.74, 0, q[1] * 1.74), (0, -1, 0))                    # noqa: E731
    for way in PATHS:
        way = [A(q, float) for q in way]
        fine = [way[0]] + [a + (z - a) * t for a, z in zip(way, way[1:]) for t in np.linspace(0, 1, 1 + max(1, int(round(np.linalg.norm(z - a) * 1.74 / .30))))[1:]]
        got = [on(q) for q in fine]
        S.pod(clay, "HoodLGlow", [p + n * .06 for p, n in got], [(.068, .055)] * len(got), got[0][1] + got[-1][1], SHINE, "trap", twin=True)
        p, n = got[0]
        clay.bar("HoodLGlow", p - (0, 0, .13), p + (0, 0, .13), n, .13, .062, SHINE, twin=True, lift=.035)
    for v in (1, 2, 3, 4, 5):                               # five ribs behind it, each one piece that gets thinner to the rim
        S.pod(clay, "HoodL", [hood_at(v, u) + (0, .24, .06) for u in (.04, .36, .68, .99)], [(.17, .16), (.16, .15), (.13, .12), (.09, .09)], (0, 1, 0), VIOLET, twin=True)
    rim = [hood_at(v, 1) + (0, .06, 0) for v in np.linspace(0, 5.50, 12)] + [hood_at(5.52, u) + (0, .10, 0) for u in (.66, .33, .06)]
    r = A([.07, .15, .18, .20, .21, .215, .215, .21, .205, .19, .18, .17, .15, .13, .12])
    S.pod(clay, "HoodL", rim, [(q, q * 1.15) for q in r], (0, -1, 0), VIOLET, twin=True)
    for i, k in ((3, .62), (5, .84), (7, 1.0), (9, .80)):   # hooks of steel
        d = X.unit((1, -.25, .30 + .10 * (i - 6)))
        S.pod(clay, "HoodL", [rim[i], rim[i] + d * .30 * k, rim[i] + d * .62 * k, rim[i] + d * .90 * k], [(.20 * k, .17), (.17 * k, .14), (.10 * k, .09), (.02, .02)], (0, -1, 0), STEEL, twin=True)


def tail(clay):
    r = np.linspace(.64, .29, 10)
    for q in S.spine(clay, "Tail", TAIL, r, r * .94, (TOP, HIDE, LOW), bands=2, step=.06):
        if q.i:
            S.scales(clay, q, (22, -48), TOP, wide=.36, long=1.30, thick=.07)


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
        r = (THICK[i] + THICK[i + 1]) / 2 * .97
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
