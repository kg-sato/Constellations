"""HerculesBeetle, version B: a siege engine on four beams. Each wing case is one golden dome with a dark field laid in; the great horn is one arch with growth rings, teeth and the golden
brush below it. Over its neck shield lies the skin of the lion: a golden head from the four calls, a mane of long locks. Finely cut are only its things: the laurel and the key line on the
wing cases, the rim of the neck shield, cuffs and clasps, the steel plates on its legs.
    python tools/art/turn.py tools/art/beasts_form/B/HerculesBeetle.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _armoured as M  # noqa: E402
import _blocks as K  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402
from beasts import _gear as G, _s11_greek as O  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "HerculesBeetle", "slit", 1.0, 1.0, 2.6, .16
FACE = 5.4
CLOSE = [("ShinFL", 4.4, 14, 50), ("WingL", 6.0, 30, 145), ("Mane", 5.6, 12, 70), ("Horn", 7.0, 6, 60), ("Body", 7.4, 40, 180)]
POSE = {"LegFL": (0, 0, 16), "ShinFL": (-14, 0, 0), "LegFR": (0, 0, 14), "LegHL": (0, 0, -14), "ShinHL": (12, 0, 0), "LegHR": (0, 0, -14), "Horn": (-14, 0, 0), "Head": (-10, 0, 0), "JawL": (0, 0, 14),
        "JawR": (0, 0, -14), "WingL": (0, -20, 8), "WingR": (0, 20, -8)}
SHADE = .75
SHELL = K.fur((150, 134, 170), (78, 66, 92), (42, 34, 54), (22, 18, 32))
MASK = SHELL(.85)                                           # its own face, lighter than the armour
MASK = SHELL(.85)                                           # its own face, lighter than the armour
TOP, HIDE, LOW, NIGHT = SHELL(.40), SHELL(), SHELL(-.42), SHELL(-.90)
GOLD = ((255, 232, 126), (240, 182, 52), (176, 108, 30))
OLD = ((246, 206, 92), (206, 146, 40), (142, 84, 28))
FIELD = ((112, 88, 100), (76, 58, 72), (46, 34, 48))
HORN = (((66, 56, 80), (44, 36, 56), (26, 20, 34)), ((74, 62, 86), (50, 40, 60), (30, 24, 38)), ((88, 72, 90), (62, 50, 64), (36, 28, 42)), ((124, 94, 84), (94, 70, 68), (56, 40, 46)),
        ((190, 140, 84), (156, 108, 66), (100, 66, 48)), ((255, 230, 156), (238, 194, 110), (170, 118, 60)))
CLAW = (OLD, GOLD, ((255, 246, 196), (255, 226, 140), (206, 150, 64)))
CREAM = ((255, 250, 232), (248, 234, 206), (200, 176, 150))
PIT, NOSE = ((36, 24, 34), (26, 18, 28), (18, 12, 20)), ((110, 60, 40), (78, 42, 30), (48, 26, 22))
FUR = K.fur((248, 186, 86), (206, 124, 42), (142, 74, 28), (88, 42, 20))
LOCKS = [((FUR(-.1), FUR(.1), FUR(.35)), (FUR(-.2), FUR(0), FUR(.25))), ((FUR(-.3), FUR(-.1), FUR(.15)), (FUR(-.4), FUR(-.2), FUR(.05)))]
GOLDEN = K.fur((255, 236, 140), (242, 188, 60), (190, 120, 36), (120, 70, 26))
LIGHT = (255, 232, 140)
SHINE = (LIGHT,) * 3
STEEL = ((30, 24, 36), (92, 78, 106), (255, 206, 92))
# the body leans back by TILT about this place, as the carved one does; T.at() takes a place of the level body
TILT, ABOUT = -13, A((0, .8, 2.0))
LEAN = K.turn((TILT, 0, 0))
tp = lambda *p: LEAN @ (A(p, float) - ABOUT) + ABOUT                                                                # noqa: E731
LEGS = {}
for s_, t_ in ((1, "L"), (-1, "R")):
    LEGS["F" + t_] = A(((1.35 * s_, -.85, 1.75), (2.75 * s_, -1.65 - .3 * s_, 2.55), (3.35 * s_, -2.35 - .3 * s_, 0)))
    LEGS["H" + t_] = A(((1.45 * s_, 1.55, 1.45), (2.85 * s_, 2.35 + .3 * s_, 2.15), (3.35 * s_, 3.35 + .3 * s_, 0)))
R_LEG = .46
HEAD_K, LOOK, EYES = 1.36, X.unit((.50, -.86, .04)), A((.54, -.62, .15))
GREAT = [tp(0, -1.45, 3.45), tp(0, -2.20, 4.70), tp(0, -3.70, 5.58), tp(0, -5.10, 5.40), tp(0, -6.05, 4.45)]
# a wing case: a = degrees from the top, y along the body, up = above it; a little open, then tilted with the body
Y = (-.25, .35, 1.2, 2.2, 3.1, 3.75)
WIDE = lambda y: float(np.interp(y, Y, (1.62, 1.98, 2.10, 1.86, 1.22, .30)))                                        # noqa: E731
HIGH = lambda y: float(np.interp(y, Y, (1.32, 1.62, 1.70, 1.42, .90, .20)))                                         # noqa: E731
HINGE, OPEN = A((.30, -.30, 3.1)), F.turn((3, -5, -5))


def case(a, y, up=0.0):
    q = math.radians(a)
    return tp(*(OPEN @ (A(((WIDE(y) + up) * math.sin(q), y, 1.95 + (HIGH(y) + up) * math.cos(q))) - HINGE) + HINGE))


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Motes", "Lid")):
            empty(p)
    b.level = Frame(clay, "Body", tp(0, 0, 0), R=LEAN)
    R = K.turn((TILT + 6, 0, 0))
    b.head = Frame(clay, "Head", tp(0, -1.75, 1.70), R=R, k=HEAD_K)
    b.lion = Frame(clay, "Horn", tp(0, -1.40, 3.22), R=LEAN @ K.turn((2, 0, 0)), k=1.12)
    K.eye_place(b, b.head.at(EYES), R @ LOOK, .34, .19, LOW[1])


# ------------------------------------------------------------------------------------------------ the animal

HEAD = dict(                                                # a broad low shield, no snout
    skull=[(.46, -.32, .38, .46, .40, .12), (.10, -.42, .50, .60, .50, .16), (-.30, -.42, .46, .60, .46, .15), (-.62, -.42, .27, .44, .32, .12), (-.88, -.38, .06, .31, .22, .08), (-.98, -.32, -.04, .22, .15, .05)],
    cheek=[(-.74, (.08, .38), -.40, -.10, .07), (-.36, (.10, .66), -.42, .02, .11), (.04, (.10, .74), -.42, .10, .13), (.34, (.10, .60), -.34, .06, .11)])


def head(b, clay):
    f = b.head
    K.skull(f, MASK, rows=HEAD["skull"])
    K.cheeks(f, SHELL(.55), rows=HEAD["cheek"])
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, MASK), MASK, NIGHT, HIDE, PIT, fall=-17, slant=-16, s=1.20)
    K.brow(f, GOLDEN(.2), ((.05, -.98, .22), (.24, -.86, .40), (.56, -.60, .56), (.92, -.22, .66)), .150, .100)
    # the mouth: a lip below the shield, light behind it, two feelers that hang down
    f.add((0, -.62, -.47), (.30, .28, .06), tone=LOW, bev=.04)
    f.add((0, -.80, -.425), (.17, .13, .02), tone=SHINE, part="HeadGlow", bev=0)
    clay.lock("Head", [f.at(p) for p in ((.20, -.72, -.46), (.28, -.96, -.62), (.22, -1.14, -.82))], (0, -1, 0), .066, .060, (TOP, OLD), slim=(1, .7), twin=True)
    # mandibles that close under the horn, and the lower horn with its teeth above
    M.prong(clay, "JawL", [f.at(p) for p in ((.42, -.44, -.28), (.94, -.94, -.36), (.86, -1.42, -.34), (.30, -1.66, -.24))], (0, 0, 1), .18, .24, HORN, 5, (1, .96, .84, .62, .40, .14), teeth=((.62, .34),), twin=True)
    low = [f.at(p) for p in ((0, -.36, -.14), (0, -1.40, -.50), (0, -2.40, -.46), (0, -3.10, -.02), (0, -3.30, .52))]
    b.low = M.prong(clay, "Head", low, (1, 0, 0), .22, .31, HORN, 8, (1.20, 1.06, .96, .86, .72, .50, .14), TOP, teeth=((.40, .48), (.56, .68), (.72, .42)))


def lion(b, clay):
    f = b.lion
    K.skull(f, GOLDEN(), "cat")
    K.cheeks(f, GOLDEN(), "cat")
    K.lips(f, GOLDEN(.3), "cat")
    at, way = A((.44, -.60, .19)), X.unit((.50, -.86, .06))
    e = K.eye_frame(clay, "Horn", f.at(at), f.R @ way, GOLDEN())                      # a skin that is worn: its eyes are shut, the only face is that of the beetle below it
    clay.tube("Horn", [e.at(p) for p in ((-.30, -.10, -.10), (-.05, -.13, -.13), (.24, -.10, -.02), (.40, -.02, .08))], [(.03, .03), (.055, .05), (.05, .05), (.02, .02)], e.R @ A((0, -1.0, 0)), NOSE, twin=True)
    K.brow(f, GOLDEN(.5), ((.04, -.92, .27), (.22, -.80, .42), (.52, -.50, .58), (.80, -.12, .66)), .150, .105)
    f.add((0, -1.065, .125), (.150, .095, .070), tone=NOSE, bev=.045)
    f.add((.070, -1.172, .12), (.034, .025, .030), (0, -18, 10), PIT, twin=True, bev=0)
    # ears stand in the skull, one piece each with a dark inside
    ear = [f.at(p) for p in ((.56, .10, .44), (.74, .12, .74), (.90, .14, 1.06))]
    clay.tube("Horn", ear, [(.27, .13), (.27, .12), (.13, .07)], f.R @ A((.1, -1.0, .1)), GOLDEN(.1), twin=True)
    clay.tube("Horn", [q + f.R @ A((0, -.10, .02)) for q in ear], [(.13, .06), (.15, .06), (.06, .03)], f.R @ A((.1, -1.0, .1)), NOSE, twin=True)
    # the teeth bite over the head of the beetle
    M.thorn(clay, "Horn", [f.at(p) for p in ((.20, -1.02, -.14), (.215, -1.08, -.38), (.20, -1.02, -.68))], f.R @ A((0, -1.0, 0)), .115, (CREAM,), slim=(1, .60), twin=True)
    for i in range(3):
        f.add((.33 + .040 * i, -.86 + .14 * i, -.27), (.036, .056, .085 - .012 * i), (0, 0, -18), CREAM, twin=True, bev=0)
    # the mane: a saddle in nearly its own colour, three rounds of long locks over it; short at the sides, so that the wing cases stay in sight
    way = LEAN @ X.unit((0, 1, -.12))
    clay.tube("Mane", [tp(0, y, z) for y, z in ((-1.72, 3.02), (-1.30, 2.86), (-.80, 2.74), (-.20, 2.72), (.12, 2.74))], [(.80, .74), (1.22, .94), (1.56, 1.02), (1.66, 1.02), (1.40, .84)], (0, 0, 1), FUR(-.3))
    for y, z, rx, rz, angles, long, wide, kind in ((-.30, 2.55, 1.82, 1.36, range(-64, 65, 32), 1.45, .44, 1), (-.62, 2.52, 1.80, 1.36, range(-100, 101, 25), 1.10, .40, 0), (-1.08, 2.64, 1.62, 1.30, range(-112, 113, 28), 1.25, .40, 1),
                                                   (-1.42, 2.84, 1.22, 1.12, range(-120, 121, 30), 1.20, .34, 0)):
        clay.strands("Mane", tp(0, y, z), rx, rz, angles, long, wide, LOCKS[kind], way, curl=((.40, .02, .36), (.16, .12, .36), (.10, .26, .34)), thick=.095, slim=(1, .80, .48))


def horn(b, clay):
    b.great = at = M.prong(clay, "Horn", GREAT, (1, 0, 0), .35, .50, HORN, 10, (1.06, 1.0, .97, .90, .80, .64, .40, .10), TOP, rings=((.50, HORN[2]), (.62, HORN[3])), teeth=((.50, -.86), (.66, -.62)))
    for i, t in enumerate((.17, .26, .35)):                 # the golden brush
        p, d, q = at(t)
        n = -np.cross(d, (1.0, 0, 0))
        for x in (-.20, 0, .20):
            o = p + n * .50 * q * .70 + A((x, 0, 0))
            w = X.unit(n - d * .10 + A((x * .5, 0, -.35)))
            long = (.62, .82, .66)[i] * (1 if x else 1.2)
            clay.lock("Horn", [o, o + w * long * .6, o + w * long + d * .10], d, .125, .10, (FUR(-.1), FUR(.4)), slim=(1, .7))


def body(b, clay):
    f = b.level
    # one closed trunk: the neck shield, a waist, the belly that gets narrow behind
    for y, z, rx, rz, long, tones, lean in ((-1.56, 2.14, 1.36, 1.02, .28, 0, 0), (-1.06, 2.28, 1.74, 1.28, .32, 0, 0), (-.50, 2.33, 1.86, 1.36, .32, 0, 0), (-.08, 2.16, 1.62, 1.16, .16, 1, 0), (.45, 2.06, 1.78, 1.18, .34, 1, 0),
                                            (1.10, 2.06, 1.86, 1.20, .36, 1, 0), (1.80, 2.02, 1.70, 1.12, .36, 1, 2), (2.45, 1.96, 1.34, .92, .34, 1, 5), (3.05, 1.90, .88, .66, .30, 1, 9), (3.52, 1.86, .46, .40, .22, 1, 12)):
        clay.ring("Body", f.at((0, y, z)), rx, rz, long, (HIDE, HIDE, HIDE, LOW, LOW, LOW) if not tones else (NIGHT, NIGHT, LOW, LOW, HIDE, HIDE), TILT + lean)
    clay.tube("BodyGlow", [tp(0, y, z) for y, z in ((-.2, 3.06), (.9, 3.36), (2.0, 3.24), (2.8, 2.90), (3.42, 2.42))], [(.12, .16), (.20, .20), (.21, .20), (.16, .18), (.05, .12)], (0, 0, 1), SHINE)


def wings(b, clay):
    ys = (-.25, .30, 1.0, 1.7, 2.4, 3.05, 3.70)
    M.sheet(clay, "WingL", case, (3, 24, 45, 66, 88, 110), ys, lambda i, j: OLD if j in (0, 4) else GOLD, NIGHT, thick=.20, cut=.14, lift=.03, twin=True)
    M.sheet(clay, "WingL", case, (17, 35, 55, 74), (.42, 1.0, 1.7, 2.4, 3.0), FIELD, NIGHT, thick=.32, cut=.09, lift=.10, twin=True)


def legs(clay):
    for tag, (h, k, f) in LEGS.items():
        M.thigh(clay, "Leg" + tag, h, k, R_LEG * 1.06, (TOP, HIDE, LOW, NIGHT), ridge=False)
        M.shin(clay, "Shin" + tag, h, k, f - X.unit((k - h) * (1, 1, 0)) * .40, R_LEG, (TOP, HIDE, LOW, NIGHT), CLAW)


def sculpt(b, clay):
    head(b, clay)
    lion(b, clay)
    horn(b, clay)
    body(b, clay)
    wings(b, clay)
    legs(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, b.head.at(EYES), b.head.R @ LOOK, .034)
    gold = X.tones("gold")
    ring, slope = (gold[2], gold[1], gold[2], gold[0]), ((0, -.05), (.2, .10), (.8, .10), (1, -.05))
    b.put("HornGlow", K.stone(b.lion.at((0, -.66, .60)), b.lion.R @ X.unit((0, -.8, .6)), .13, LIGHT, gold), studs=False)      # a stone on the brow of the skin
    b.put("HornGlow", K.stone(b.lion.at((0, -.66, .60)), b.lion.R @ X.unit((0, -.8, .6)), .13, LIGHT, gold), studs=False)      # a stone on the brow of the skin
    b.put("HornGlow", K.stone(b.lion.at((0, -.66, .60)), b.lion.R @ X.unit((0, -.8, .6)), .13, LIGHT, gold), studs=False)      # a stone on the brow of the skin

    def cuff(at, t, w, h, long, part, side=(1.0, 0, 0)):    # round a horn: half sizes w along side, h in its plane
        p, d, q = at(t)
        put(part, K.sleeve(p - d * long, p + d * long, side, h * q, w * q, ring, slope))
    cuff(b.great, .10, .36, .52, .13, "Horn")
    cuff(b.great, .41, .36, .52, .12, "Horn")
    cuff(b.low, .24, .22, .31, .09, "Head")
    put("Body", M.hoop(tp(0, -.34, 2.33), 1.86, 1.36, TILT, .15))
    # the wing cases: a branch of laurel in the dark field, a key line along the side
    mid = 45
    out = lambda a, y: M.around(case, a, y)[1][:, 2]                                                             # noqa: E731
    both = lambda n, s: (put(n + "L", s), put(n + "R", X.mirror(s)))                                             # noqa: E731
    line = [case(91, y, .09) for y in (.62, 1.0, 1.4, 1.8, 2.2, 2.6)]
    key = O.key(line, lambda p: out(91, 1.4), .36, 5, .080, .07)
    b.solid("WingL", key, O.GOLD)
    b.solid("WingR", [F.flip(q) for q in key], O.GOLD)
    stem = [case(mid, y, .17) for y in (3.0, 2.4, 1.8, 1.2, .80)]
    twig = F.loft(stem, [.045, .06, .06, .055, .03], 4, (1, 0, 0))
    b.solid("WingLGlow", [twig], LIGHT)
    b.solid("WingRGlow", [F.flip(twig)], LIGHT)
    for i, y in enumerate((2.84, 2.38, 1.90, 1.42, 1.00)):
        p, n = case(mid, y, .16), out(mid, y)
        up = X.unit(A((0, -1.0, 0)) - n * -n[1])
        side, k = np.cross(n, up), (.70, .90, .98, .90, .64)[i]
        for e in (1, -1):
            d = X.unit(up * .80 + side * e)
            both("Wing", K.leaf(p, n, d + n * .16, k, k * .27, .07, gold))
            if i in (1, 2, 3):
                g = G.place(G.stone(.115, LIGHT, 5), p + side * e * .20 * k - up * .20 * k + n * .05, n)
                put("WingLGlow", g)
                put("WingRGlow", X.mirror(g))
    both("Wing", K.leaf(case(mid, .98, .17), out(mid, .98), (0, -1, .1), .54, .15, .07, gold))
    # the legs: steel with golden rims on thigh and shin, golden clasps, a stud on the knee
    r = R_LEG
    for tag, (h, k, f) in LEGS.items():
        d, u, s = M.axes(h, k, (0, 0, 1))
        put("Leg" + tag, X.plate(h + d * .40 + u * r * 1.16, u, d, .36, .84, STEEL, .09, .20, rivets=False), K.sleeve(h + (k - h) * .74 - d * .11, h + (k - h) * .74 + d * .11, u, r * 1.10, r * 1.12, ring, slope))
        away = X.unit((k - h) * (1, 1, 0))
        f = f - away * .40
        d, u, s = M.axes(k, f, away)
        put("Shin" + tag, X.plate(k + d * .40 + u * r * .86, u, d, .27, .92, STEEL, .09, .24, rivets=False), K.sleeve(k + (f - k) * .70 - d * .09, k + (f - k) * .70 + d * .09, u, r * .84, r * .76, ring, slope))
        q = X.unit(X.unit(k - h) - X.unit(f - k))
        put("Shin" + tag, X.stud(k + q * r * 1.06, q, .17, "gold", 6))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
