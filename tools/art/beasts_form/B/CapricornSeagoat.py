"""CapricornSeagoat, version B: the goat that climbs out of the sea. Its white breast and its green coils are closed pieces, two clear rows of large scales on the coils; forelegs of two
pieces with a hoof in two halves and a wreath of foam; two horns like scimitars with notches of light; fins and fluke are closed skins between their rays. Finely cut are only its things:
the breast plate, the pearls, the cuffs, the stars, the breakers of its mane.
    python tools/art/turn.py tools/art/beasts_form/B/CapricornSeagoat.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _scaled as S  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "CapricornSeagoat", "wide", 1.0, 1.15, 4.2, .07
FACE = 5.0
CLOSE = [("ForeL", 4.0, 6, 30), ("Coil", 6.4, 16, 20), ("Tail2", 6.0, 10, 160), ("Head", 6.4, 6, 60), ("Body", 6.6, 10, 90)]
POSE = {"Head": (-8, 0, 14), "Jaw": (-10, 0, 0), "ArmL": (20, 0, 0), "ForeL": (-20, 0, 0), "ArmR": (-20, 0, 0), "ForeR": (16, 0, 0), "WingL": (0, 0, -20), "WingR": (0, 0, 20), "Coil": (0, 0, 5), "Coil2": (0, 0, 5), "Tail": (0, 0, 8), "Tail2": (0, 0, 8)}
SHADE = .75
WOOL = K.fur((255, 255, 255), (234, 244, 250), (178, 206, 226), (124, 152, 190))
BRIGHT, WHITE, SHADY = WOOL(.4), WOOL(), WOOL(-.4)
SEA = K.fur((120, 238, 214), (36, 172, 160), (14, 112, 124), (8, 60, 86))
AQUA, TEAL, DEEP, ABYSS = SEA(.45), SEA(), SEA(-.5), SEA(-.95)
PLATE = ((236, 252, 248), (190, 234, 226), (124, 186, 188))
HORN = (((98, 80, 170), (74, 58, 140), (48, 36, 98)), ((146, 122, 218), (116, 92, 194), (78, 58, 142)), ((206, 190, 250), (176, 156, 232), (124, 102, 184)), ((255, 254, 255), (236, 228, 252), (186, 172, 220)))
WEB = [((26, 132, 136), (14, 104, 116), (8, 66, 84)), ((132, 122, 232), (104, 92, 208), (68, 58, 152)), ((206, 182, 255), (176, 146, 246), (124, 96, 190))]
HOOF = ((150, 124, 214), (112, 88, 178), (72, 54, 124))
BONE = ((255, 255, 250), (246, 246, 240), (200, 204, 212))
GUM, MAW = ((206, 92, 150), (172, 64, 124), (116, 38, 86)), ((128, 52, 122), (96, 36, 94), (60, 20, 62))
PIT = ((20, 44, 66), (12, 30, 48), (8, 20, 34))
LIGHT = (200, 120, 255)
SHINE = (LIGHT,) * 3
P, HEAD_K, TILT, HINGE, GAPE = (0, -1.02, 6.05), 1.36, 12, (0, -.22, -.24), 17
EYES, LOOK, EYE_S = A((.40, -.56, .24)), X.unit((.68, -.73, .05)), 1.05
LINE = F.curve([(0, -.55, 5.25), (0, -.62, 4.55), (0, -.42, 3.65), (0, -.05, 2.75), (0, .30, 1.90), (.10, .55, 1.15)], 7)
SIZE = [(.62, .74), (.86, .92), (1.02, 1.06), (1.00, 1.00), (.94, .92), (.92, .90), (.92, .88), (.88, .82)]
PATH = F.curve([(.10, .45, 1.35), (.75, -.75, .72), (-.35, -1.75, .62), (-1.75, -.85, .62), (-1.75, .95, .66), (-.35, 1.95, .80), (1.15, 2.05, 1.30), (1.95, 2.55, 2.50), (1.55, 3.05, 3.90), (.55, 3.10, 5.00)], 20)
WIDE = np.interp(range(21), (0, 5, 12, 20), (.86, .74, .56, .26))
PIECES = [("Body", 0, 3), ("Coil", 3, 8), ("Coil2", 8, 12), ("Tail", 12, 16), ("Tail2", 16, 20)]
HORNS = [(.24, -.02, .46), (.42, .10, 1.10), (.80, .62, 1.82), (1.22, 1.55, 2.12), (1.62, 2.48, 1.78), (1.86, 3.10, 1.05)]
FINS = [(2.05, -.10, 5.55), (2.90, 1.05, 4.85), (2.85, 1.90, 3.75), (1.85, 2.00, 2.70)]


def ups():
    got = []
    for i in range(21):
        p, d, side = F.along(PATH, i)
        up = np.cross(side, d)
        up = up if up[2] > 0 else -up
        if i > 13:                                          # where it climbs, the back looks outward
            o = p - A((.2, 1.6, 3.2))
            up = X.unit(o - d * (o @ d))
        got.append(up)
    return got


UP, COILS = ups(), []
_d = X.unit(F.along(PATH, 20)[1] + A((-.25, 0, .25)))
_s = X.unit(A((1.0, .10, .45)) - _d * (_d @ A((1.0, .10, .45))))
FLUKE = {s: [PATH[20] + (_d * a + _s * s * c) * 2.15 for a, c in ((1.18, .10), (1.12, .55), (.72, .92), (.16, .98), (-.22, .62))] for s in (1, -1)}


def arm(s):
    """hip, knee, ankle and end of a foreleg that beats the air, and the turn of its lower half"""
    hip, knee = A((.66 * s, -1.05, 4.05)), A((.86 * s, -1.95, 3.60 + (.55 if s > 0 else .10)))
    R = K.turn((-38 if s > 0 else -14, 0, 0))
    return hip, knee, knee + R @ A((.02 * s, -.02, -.98)), knee + R @ A((.02 * s, -.08, -1.62)), R


def prepare(b, clay):
    S.start(b, clay, P, HEAD_K, TILT, GAPE, HINGE, EYES, LOOK, EYE_S, EYE, (160, 204, 222), ("Mane", "WingLGlow", "WingRGlow"), {"Body": lambda m, c: m[1] > .5 and m[2] > 2.6})


# ------------------------------------------------------------------------------------------------ the animal

def rays(roots, tips):
    return [[A(r), A(r) * .5 + A(t) * .5, A(t)] for r, t in zip(roots, tips)]


def fan(clay, part, spines, out, r, twin=False):
    S.web(clay, part, spines, WEB, out, .11, .20, .04, twin)
    for a, m, z in spines:
        S.horn(clay, part, [a, m, z + X.unit(z - m) * .16], (0, 0, 1) if abs(out[2]) < .5 else (1, 0, 0), r, (TEAL, AQUA), tip=.25, m=4, twin=twin)


def head(b, clay):
    f, j = b.head, b.jaw
    S.pod(clay, "Head", [f.at(p) for p in ((0, .62, -1.05), (0, .46, -.62), (0, .20, -.16), (0, .0, .08))], [(.60, .70), (.60, .72), (.55, .62), (.40, .40)], f.R @ A((0, 1.0, .3)), WHITE)
    S.face(b, dict(K.HEADS["snout"]), WHITE, BRIGHT, GUM, MAW, SHADY, wide=.92, high=1.0, long=.88, crown=TEAL)
    f.form([(-1.24, .02, .235, .15, .10, .04), (-1.40, -.02, .215, .19, .125, .05), (-1.52, .0, .18, .165, .11, .05)], DEEP)     # its dark nose
    S.nostril(f, (.095, -1.515, .105), (.045, .032), PIT)
    S.eye(b, clay, EYES, LOOK, EYE_S, WHITE, WHITE, DEEP, PIT, ((.08, -.90, .30), (.22, -.74, .42), (.48, -.42, .54), (.66, .02, .54)), BRIGHT, fall=-15, slant=-13, wide=.12, thick=.08)
    S.web(clay, "EarL", [[f.at(p) for p in (r, (A(r) + t) / 2, t)] for r, t in (((.38, .02, .22), (1.10, .12, .52)), ((.38, .12, .08), (1.22, .30, .10)), ((.36, .20, -.06), (.96, .36, -.28)))], WEB, f.R @ A((0, -1.0, .2)), .10, .18, .0, True)     # its ears are fins
    for r, t in (((.36, .02, .22), (1.18, .12, .56)), ((.36, .12, .08), (1.32, .32, .10)), ((.34, .20, -.06), (1.04, .38, -.32))):
        S.horn(clay, "EarL", [f.at(r), f.at((A(r) + t) / 2), f.at(t)], (0, 0, 1), .085, (TEAL, AQUA), tip=.25, m=3, twin=True)
    path = [f.at(p) for p in HORNS]
    S.horn(clay, "Head", path, (1, 0, 0), .40, HORN, tip=.08, m=12, twin=True, flat=.80)
    c = F.curve(path, 48)                                   # a notch of light for every year
    for i in range(4, 36, 4):
        t, r = X.unit(c[i + 1] - c[i - 1]), .40 * (1 - .92 * (i / 48) ** 1.25)
        S.pod(clay, "HornGlow", [c[i] - t * .055, c[i] + t * .055], [(r * 1.07, r * .87)] * 2, (1, 0, 0), SHINE, twin=True, cut=.30)
    for x, long, w in ((0, .95, .30), (.17, .75, .22), (-.17, .75, .22)):      # the beard: three closed locks that go from foam to sea
        S.pod(clay, "Jaw", [j.at(p) for p in ((x * .6, -1.02, -.36), (x, -1.14, -.62), (x * 1.1, -1.20, -.36 - long * .55), (x * .9, -1.12, -.36 - long * .85))], [(w * .8, .16 - .2 * abs(x)), (w, .20 - .2 * abs(x)), (w * .7, .15 - .2 * abs(x)), (.02, .03)], (0, -1, 0), [WHITE, AQUA, TEAL], "trap")
    S.teeth(f, "HeadFace", [(.08, -1.40, -.12, .14, .046), (.20, -1.10, -.15, .14, .046), (.27, -.86, -.18, .14, .046)], BONE, -1)
    S.teeth(j, "JawFace", [(.07, -1.26, -.24, .16, .046), (.16, -1.06, -.24, .14, .044)], BONE, 1)


def body(clay):
    w, h = zip(*SIZE)
    got = S.spine(clay, "Body", LINE, w, h, lambda i: (WHITE, WHITE, WHITE) if i < 3 else (DEEP, TEAL, TEAL), (0, 1, 0), cut=.50)
    S.pod(clay, "Body", [(.44, -1.16, 4.60), (.66, -1.10, 4.18), (.62, -1.06, 3.70), (.40, -.92, 3.36)], [(.14, .14), (.40, .40), (.38, .38), (.12, .12)], (0, -1, 0), WHITE, twin=True)
    S.pod(clay, "Body", [(.60, -.40, 4.72), (.92, -.36, 4.30), (.90, -.30, 3.78), (.66, -.16, 3.36)], [(.14, .14), (.40, .44), (.38, .42), (.12, .12)], (1, 0, 0), WHITE, twin=True)
    q = [LINE[i] - got[min(i, 6)].up * h[i] * .98 for i in range(3, 8)]
    S.throat(clay, "Body", q, [-got[min(i, 6)].up for i in range(3, 8)], [w[i] * .66 for i in range(3, 8)], (PLATE,), .15)
    for g in got[2:7]:                                      # two rows of large scales a side where the coat ends
        S.scales(clay, g, (34, -34, 78, -78), AQUA if g.i == 2 else TEAL, wide=.36, long=1.45, thick=.09)
    coil = S.spine(clay, PIECES, PATH, WIDE, WIDE * .94, (DEEP, TEAL, ABYSS), UP, cut=.48)
    COILS[:] = [coil]
    for g in coil[1:]:
        far = 1 if g.i >= 12 else np.sign(g.side @ (g.mid - A((-.45, .10, g.mid[2]))))        # the outer flank of the coil
        S.scales(clay, g, (22 * far, 66 * far) if g.i < 12 else (44, -44), lambda a: AQUA if abs(a) < 45 and g.i < 12 else TEAL, wide=.38, long=1.32, thick=.09)      # noqa: B023
        if g.i % 2 == 1 and g.i > 4:                        # a blade on every second ring
            k = (1.0, .66, .84)[g.i // 2 % 3] * (WIDE[g.i] + .30)
            S.blade(clay, g.part, g.mid + g.up * g.high * .92, g.up, g.way, k, .30 * k, .10, (WEB[0], WEB[1], WEB[2]), lean=.75)
    for name, i0, i1 in PIECES:                             # the line of Capricorn along coils and tail
        pts = [star(clay, coil, i) for i in range(max(i0, 1), min(i1, 19) + 1)]
        S.pod(clay, name + "Glow", [p + o * .06 for p, o in pts], [(.035, .045)] * len(pts), [o for _, o in pts], SHINE, "sq")
    for s in (1, -1):                                       # the fluke: two great fans
        fan(clay, "Tail2", rays([PATH[20] + _s * s * .04 * i - _d * .08 * i for i in range(5)], FLUKE[s]), np.cross(_d, _s), .11)
    root = A((.70, .10, 3.55))
    fan(clay, "WingL", rays([root + (0, .17 * i - .1, .12 - .21 * i) for i in range(4)], FINS), (0, -1, 0), .13, True)


def star(clay, coil, i):
    """a place for a star on the outer flank of the coils"""
    g = coil[min(i, 19)]
    far = np.sign(g.side @ (PATH[i] - A((-.45, .10, PATH[i][2])))) if i < 12 else np.sign(g.side[0] + 1e-6)
    return S.lay(clay, tuple(n for n, _, _ in PIECES), PATH[i], X.unit(g.side * far + g.up * .02))


def arms(clay):
    for s, tag in ((1, "L"), (-1, "R")):
        hip, knee, ankle, toe, R = arm(s)
        x = A((1.0, 0, 0))
        S.pod(clay, "Arm" + tag, [hip + (-.10 * s, .12, .46), hip, hip * .5 + knee * .5, knee, knee + (knee - hip) * .16], [(.34, .40), (.50, .56), (.42, .44), (.33, .34), (.20, .20)], x, [WHITE, WHITE, WHITE, SHADY])
        d = X.unit(ankle - knee)
        S.pod(clay, "Fore" + tag, [knee - d * .24, knee + d * .12, knee * .5 + ankle * .5, ankle, ankle + d * .14], [(.24, .25), (.37, .38), (.28, .29), (.27, .28), (.22, .22)], x, [WHITE, WHITE, SHADY, SHADY])
        for e in (-1, 1):                                   # the hoof in two halves
            S.pod(clay, "Fore" + tag, [ankle + A((e * .10, 0, 0)), ankle * .45 + toe * .55 + A((e * .155, 0, 0)), toe + A((e * .175, 0, 0))], [(.11, .20), (.145, .30), (.155, .36)], R @ A((0, -1.0, 0)), HOOF)
        for a in range(6):                                  # a wreath of foam over it
            o = x * math.sin(a * math.pi / 3) + np.cross(d, x) * math.cos(a * math.pi / 3)
            S.scale(clay, "Fore" + tag, ankle - d * .16 + o * .22, o, d, .19, .62, (BRIGHT, AQUA)[a % 2], .08, 20)


def sculpt(b, clay):
    head(b, clay)
    body(clay)
    arms(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .040)
    SILVER = [(0, (92, 116, 160)), (.5, (190, 214, 236)), (1, (255, 255, 255))]
    dark = [(0, (8, 44, 74)), (.5, (10, 92, 112)), (1, (22, 160, 150))]
    p, _ = S.lay(clay, "Body", (0, -.5, 4.15), (0, -1, 0))  # the breast plate with its stone
    plate = G.plaque([(0, .30), (.42, .62), (.72, .22), (.44, -.12), (.52, -.50), (0, -1.05), (-.52, -.50), (-.44, -.12), (-.72, .22), (-.42, .62)], SILVER, dark, .09, .15, .12, .06, .5, (0, -.05))
    solid, glow = G.split(G.place(G.join([plate, G.place(G.jewel(.21, None, SILVER, light=LIGHT), (0, -.20, -.10), (0, -1, 0))]), p + (0, -.06, -.02), (0, -1, .08), size=1.05), LIGHT)
    put("Body", solid)
    put("BodyGlow", glow)
    for i in range(16):                                     # a string of pearls that hangs deeper in front
        a = math.radians(i * 22.5)
        o = A((math.sin(a), -math.cos(a), 0))
        q, n = S.lay(clay, "Body", (0, -.60, 4.72 - .20 * o[1] * -1 - .34 * max(0, math.cos(a)) ** 2), o)
        r = .17 if i % 4 == 0 else .125
        put("Body", X.rings([X.ring_of(6, q + n * r * .7 + A((0, 0, z * r)), A((1.0, 0, 0)), A((0, 1.0, 0)), r * k) for z, k in ((-1, .45), (-.5, 1), (.5, 1), (1, .45))], [(196, 216, 232), (236, 246, 252), (255, 255, 255)]))
    d, m, l = X.tones("silver")
    sea = A((24, 128, 128))
    for s, tag in ((1, "L"), (-1, "R")):                    # silver cuffs with a lamp
        _, knee, ankle, _, R = arm(s)
        a, z = knee + (ankle - knee) * .42, knee + (ankle - knee) * .74
        put("Fore" + tag, K.sleeve(a, z, (1, 0, 0), .285, .285, [m, l, m, sea, m, l, m, d], ((0, -.05), (.04, .12), (.22, .12), (.28, .07), (.72, .07), (.78, .12), (.96, .12), (1, -.05))))
        n = R @ A((0, -1.0, 0))
        set_, stone = X.jewel((a + z) / 2 + n * .37, n, .12, LIGHT, "silver", 8)
        put("Fore" + tag, set_)
        put("Fore" + tag + "Glow", stone)
    n = X.unit(f.R @ A((0, -.42, .90)))
    put("Head", G.place(G.plaque([(0, .34), (.17, .06), (0, -.40), (-.17, .06)], SILVER, SILVER, .05, .10, .03, .04), S.lay(clay, "Head", f.at((0, -.52, 1.0)), n)[0] + n * .06, n, size=HEAD_K))
    b.put("HeadGlow", G.place(G.stone(.13, LIGHT), S.lay(clay, "Head", f.at((0, -.52, 1.0)), n)[0] + n * .20, n), studs=False)
    coil = COILS[0]
    of = lambda i: next(n_ for n_, i0, i1 in PIECES if i <= i1)                                                # noqa: E731
    for i in range(1, 20, 2):                               # the stars of Capricorn
        p, o = star(clay, coil, i)
        b.solid(of(i) + "Glow", [F.gem(p + o * .03, o, 4, .28 if i % 4 == 1 else .21, .08, .09)], LIGHT)
    for s in (1, -1):
        b.solid("Tail2Glow", [F.gem(t + (t - PATH[20]) * .10, np.cross(_d, _s), 4, .20, .07, .07) for t in FLUKE[s][1:4]], LIGHT)
    S.reach(b)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
