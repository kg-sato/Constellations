"""HerculesBeetle, version B "all blocks": a siege engine on four beams. Its wing cases are domes of plates, dark in a golden frame; the great horn is one arch of heavy beams with growth
rings, teeth and the golden brush below it. Over its neck shield lies the skin of the lion: a head of gold blocks, a mane of long locks. Finely cut are only its things: the laurel and
the key line on the wing cases, the rim of the neck shield, cuffs and clasps, the steel plates on its legs.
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
TOP, HIDE, LOW, NIGHT = SHELL(.40), SHELL(), SHELL(-.42), SHELL(-.90)
GOLD = ((255, 232, 126), (240, 182, 52), (176, 108, 30))
OLD = ((246, 206, 92), (206, 146, 40), (142, 84, 28))
FIELD, RIB = ((104, 80, 90), (72, 54, 66), (44, 32, 44)), ((124, 98, 106), (88, 66, 78), (52, 38, 50))
HORN = (((66, 56, 80), (44, 36, 56), (26, 20, 34)), ((74, 62, 86), (50, 40, 60), (30, 24, 38)), ((88, 72, 90), (62, 50, 64), (36, 28, 42)), ((124, 94, 84), (94, 70, 68), (56, 40, 46)),
        ((190, 140, 84), (156, 108, 66), (100, 66, 48)), ((255, 230, 156), (238, 194, 110), (170, 118, 60)))
CLAW = (OLD, GOLD, ((255, 246, 196), (255, 226, 140), (206, 150, 64)))
CREAM = ((255, 250, 232), (248, 234, 206), (200, 176, 150))
PIT, NOSE = ((36, 24, 34), (26, 18, 28), (18, 12, 20)), ((110, 60, 40), (78, 42, 30), (48, 26, 22))
FUR = [((255, 214, 112), (232, 164, 60), (170, 98, 32)), ((240, 178, 74), (204, 128, 42), (140, 78, 28)), ((206, 128, 48), (164, 90, 32), (104, 54, 24)), ((150, 82, 34), (112, 56, 24), (70, 36, 20))]
LOCKS = [(FUR[2], FUR[1], FUR[0]), (FUR[3], FUR[2], FUR[1])]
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
HEAD_K, LOOK, EYES = 1.20, X.unit((.50, -.86, .04)), A((.54, -.62, .15))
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
    b.lion = Frame(clay, "Horn", tp(0, -1.62, 2.98), R=LEAN @ K.turn((12, 0, 0)), k=1.22)
    K.eye_place(b, b.head.at(EYES), R @ LOOK, .34, .19, LOW[1])


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f = b.head
    one = lambda c, h, rot=(0, 0, 0), tone=HIDE, **k: f.add(c, h, rot, tone, twin=False, **k)                    # noqa: E731
    two = lambda c, h, rot=(0, 0, 0), tone=HIDE, **k: f.add(c, h, rot, tone, twin=True, **k)                     # noqa: E731
    bar = lambda a, z, up, w, t, tone=HIDE, **k: f.bar(a, z, up, w, t, tone, **dict(dict(twin=True, bev=.022), **k))        # noqa: E731
    # masses: skull, neck, the shield over the mouth in two steps, the root of the lower horn
    one((0, .04, .0), (.58, .46, .42), bev=.08)
    one((0, .40, .06), (.44, .30, .36), tone=NIGHT)
    one((0, -.10, .42), (.46, .38, .09), (8, 0, 0), TOP)
    one((0, -.58, -.16), (.36, .26, .24), bev=.06)
    one((0, -.80, -.30), (.27, .13, .12), (-12, 0, 0), LOW, bev=.05)
    one((0, -.70, .16), (.17, .16, .18), (-10, 0, 0), TOP)
    # the eye in its socket, the cheek behind and below it
    e = K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, HIDE)
    K.eye_blocks(e, HIDE, LOW, NIGHT, PIT, fall=-17, slant=-13, s=.94)
    two((.62, .02, .06), (.16, .30, .30), (0, 0, -8), LOW, bev=.05)
    two((.52, -.26, -.28), (.20, .30, .13), (0, 0, -14), HIDE, bev=.05)
    bar((.30, -.86, -.12), (.74, -.42, -.10), (.6, -.8, .1), .070, .060, TOP)
    # the golden brows: a heavy one that slants to the middle, a thin one above it
    bar((.09, -.98, .30), (.92, -.42, .66), (.1, -.5, 1), .135, .075, GOLD, bev=.03)
    bar((.14, -.78, .46), (.88, -.14, .76), (.1, -.4, 1), .110, .055, OLD)
    # the mouth: light between two lips, feelers of the mouth that hang down
    one((0, -.74, -.44), (.20, .16, .045), tone=LOW, bev=0)
    one((0, -.72, -.505), (.15, .14, .02), tone=SHINE, part="HeadGlow", bev=0)
    one((0, -.62, -.55), (.24, .18, .045), tone=NIGHT, bev=0)
    bar((.20, -.70, -.50), (.27, -.98, -.66), (0, 0, 1), .050, .050, TOP, bev=0)
    bar((.27, -.96, -.64), (.21, -1.14, -.84), (0, 0, 1), .036, .036, OLD, bev=0)
    # mandibles that close under the horn, and the lower horn with its teeth above
    M.prong(clay, "JawL", [f.at(p) for p in ((.42, -.44, -.28), (.94, -.94, -.36), (.86, -1.42, -.34), (.30, -1.66, -.24))], (0, 0, 1), .17, .23, HORN, 5, (1, .92, .78, .56, .30), TOP, teeth=((.62, .34),), twin=True)
    low = [f.at(p) for p in ((0, -.50, -.24), (0, -1.40, -.52), (0, -2.40, -.46), (0, -3.10, -.02), (0, -3.30, .52))]
    b.low = M.prong(clay, "Head", low, (1, 0, 0), .20, .28, HORN, 7, (1, .96, .88, .78, .64, .46, .24), HIDE, rings=((.30, HORN[2]), (.58, HORN[3])), teeth=((.36, .46), (.53, .66), (.70, .40)))


def lion(b, clay):
    f = b.lion
    one = lambda c, h, rot=(0, 0, 0), tone=GOLD, **k: f.add(c, h, rot, tone, twin=False, **k)                    # noqa: E731
    two = lambda c, h, rot=(0, 0, 0), tone=GOLD, **k: f.add(c, h, rot, tone, twin=True, **k)                     # noqa: E731
    bar = lambda a, z, up, w, t, tone=GOLD, **k: f.bar(a, z, up, w, t, tone, **dict(dict(twin=True, bev=.022), **k))        # noqa: E731
    # masses: skull, the snout in two steps, the two pads of the muzzle, the nose
    one((0, .06, .36), (.66, .42, .34), tone=OLD, bev=.08)
    one((0, -.40, .16), (.52, .26, .26), tone=OLD)
    one((0, -.76, .10), (.27, .36, .19), tone=OLD, bev=.05)
    one((0, -.76, .305), (.15, .36, .06), (12, 0, 0))
    one((0, -.42, .56), (.22, .26, .10), (24, 0, 0))
    two((.155, -1.03, .01), (.15, .15, .135), (0, 0, 10), bev=.05)
    one((0, -1.17, .165), (.135, .06, .075), tone=NOSE, bev=.022)
    one((0, -1.20, .05), (.030, .03, .08), tone=NOSE, bev=0)
    # cheeks and brows; the light in the hollow between them
    two((.44, -.60, .24), (.21, .08, .13), (0, 0, 30), PIT, bev=0)
    bar((.27, -.785, .20), (.60, -.585, .33), (.5, -.86, .05), .055, .035, SHINE, part="HornGlow", bev=0)
    bar((.10, -.86, .34), (.86, -.34, .70), (.1, -.6, 1), .125, .085, bev=.04)
    bar((.16, -.62, .56), (.84, -.06, .84), (.1, -.4, 1), .130, .065, OLD)
    bar((.26, -.92, .06), (.80, -.36, .14), (.6, -.8, .3), .100, .080, bev=.04)
    bar((.34, -.72, -.10), (.80, -.12, -.10), (1, -.6, 0), .130, .090, OLD, bev=.04)
    two((.72, .02, .34), (.13, .28, .30), (0, 0, -8), OLD, bev=.05)
    # ears
    two((.90, .12, .84), (.20, .085, .22), (-10, 24, -18), bev=.05)
    two((.905, .045, .82), (.115, .04, .14), (-10, 24, -18), NOSE, bev=0)
    # upper lip and teeth: they bite over the head of the beetle
    bar((.13, -1.14, -.115), (.40, -.62, -.16), (1, -.4, 0), .050, .050, OLD, bev=0)
    clay.horn("Horn", [f.at(p) for p in ((.225, -1.06, -.08), (.24, -1.12, -.36), (.22, -1.04, -.62))], (0, -1, 0), .105, (CREAM,), slim=(1, .58), twin=True)
    for i in range(3):
        two((.31 + .035 * i, -.90 + .13 * i, -.20), (.032, .050, .085 - .012 * i), (0, 0, -18), CREAM, bev=0)
    # the mane: three rounds of locks, the lower ones dark, the upper ones over their roots
    way = LEAN @ X.unit((0, 1, -.12))
    clay.add("Mane", tp(0, -.92, 2.75), (1.10, .62, .92), (TILT, 0, 0), FUR[3], bev=0)
    for y, z, rx, rz, n, end, long, kind in ((-.30, 2.36, 1.80, 1.50, 9, 84, 1.70, 1), (-.80, 2.50, 1.72, 1.52, 11, 104, 1.80, 0), (-1.22, 2.72, 1.42, 1.34, 11, 126, 1.80, 1), (-1.46, 2.92, 1.12, 1.12, 9, 122, 1.45, 0)):
        clay.strands("Mane", tp(0, y, z), rx, rz, np.linspace(-end, end, n), long, .27 * rx / 1.6 + .03, [LOCKS[kind], LOCKS[kind][:2] + (FUR[0],)], way, curl=((.74, .02, .34), (.20, .34, .36), (.10, .62, .34)), thick=.085, slim=(1, .78, .46))
    for i, g in enumerate(np.linspace(-96, 96, 10)):      # the ruff round the golden face
        o = A((math.sin(math.radians(g)), 0, math.cos(math.radians(g))))
        p = tp(*(A((0, -1.52, 2.98)) + o * (.80, 0, .86)))
        o = LEAN @ o
        clay.lock("Mane", [p, p + o * .42 + way * .16, p + o * .66 + way * .62 - (0, 0, .10)], X.unit(way - o * .3), .19, .085, LOCKS[i % 2][1:], slim=(1, .62))


def horn(b, clay):
    at = M.prong(clay, "Horn", GREAT, (1, 0, 0), .33, .47, HORN, 9, (1.0, .97, .92, .86, .78, .68, .55, .40, .22), TOP, rings=((.44, HORN[2]), (.56, HORN[3]), (.68, HORN[3])), teeth=((.50, -.86), (.66, -.62)))
    b.great = at
    clay.add("Horn", GREAT[0] + (0, -.02, -.04), (.50, .50, .30), (TILT, 0, 0), OLD, bev=.07)                       # the block on the brow of the mask that it grows out of
    for i, t in enumerate((.16, .235, .31, .385)):       # the golden brush
        p, d, q = at(t)
        n = -np.cross(d, (1.0, 0, 0))
        for x in (-.20, 0, .20):
            o = p + n * .47 * q * .70 + A((x + .03 * (i % 2), 0, 0))
            w = X.unit(n * 1.0 - d * .10 + A((x * .5, 0, -.35)))
            long = (.54, .72, .72, .54)[i] * (1 if x else 1.18)
            clay.lock("Horn", [o, o + w * long * .62, o + w * long], d, .105, .075, (FUR[1], FUR[0]) if (i + (x == 0)) % 2 else (FUR[2], FUR[1]), slim=(1, .62))


def body(b, clay):
    f = b.level
    # the belly: hoops that get narrower to the end, plates below them
    f.add((0, 1.4, 2.1), (1.15, 1.9, .70), tone=NIGHT, bev=0)
    f.add((0, -.95, 2.2), (1.15, .75, .75), tone=NIGHT, bev=0)
    for i, y in enumerate((.12, .78, 1.44, 2.10, 2.72, 3.26)):
        w, h = min(WIDE(y), WIDE(y + .34)), min(HIGH(y), HIGH(y + .34))                                       # so that no corner comes through the wing cases
        clay.ring("Body", f.at((0, y, 2.08 - .03 * i)), w * (.92 if i < 4 else .84), min(h * (.84 if i < 3 else .74), 1.22 - .02 * i), .37 - .03 * (i > 3), (NIGHT, NIGHT, LOW, LOW if i % 2 else HIDE, LOW, HIDE if i % 2 else LOW), TILT + (0, 0, 0, 4, 10, 16)[i], thick=.16, under=(0,), bev=0)
    f.add((0, 3.55, 2.02), (.34, .26, .28), (12, 0, 0), HIDE, bev=.06)
    for i, y in enumerate((.30, .96, 1.62, 2.28)):
        f.add((0, y, .90 + .05 * i), (.62 - .08 * i, .30, .10), (4, 0, 0), TOP if i % 2 else HIDE, bev=0)
    # the light in the seam of its back
    for (y0, z0), (y1, z1), w in (((-.2, 2.98), (.9, 3.36), .15), ((.8, 3.34), (2.1, 3.22), .22), ((2.0, 3.26), (2.8, 2.98), .18), ((2.72, 3.00), (3.45, 2.46), .11)):
        f.bar((0, y0, z0), (0, y1, z1), (0, 0, 1), w, .20, SHINE, part="BodyGlow", twin=False)
    # the neck shield: three hoops, the front one the smallest, a keel on each side; the breast below it
    for y, z, rx, rz, long, th in ((-1.52, 2.16, 1.40, 1.05, .30, .20), (-1.02, 2.28, 1.72, 1.26, .34, .20), (-.46, 2.33, 1.84, 1.34, .34, .20)):
        clay.ring("Body", f.at((0, y, z)), rx, rz, long, (NIGHT, NIGHT, HIDE, HIDE, LOW, LOW), TILT, thick=th, under=(0,), bev=.05)
    f.add((1.60, -.86, 1.72), (.20, .62, .20), (0, 14, -14), TOP, twin=True, bev=.06)
    f.add((0, -1.05, 1.02), (.80, .52, .16), (-8, 0, 0), HIDE, bev=.05)
    f.add((0, -1.50, 1.24), (.52, .26, .16), (-24, 0, 0), LOW, bev=.05)


def wings(b, clay):
    ys = (-.25, .36, 1.04, 1.72, 2.40, 3.08, 3.72)

    def tone(i, j):
        if 1 <= j <= 3 and 1 <= i <= 4:
            return (RIB, .035) if j == 2 else FIELD
        return (GOLD if (i + j) % 2 else OLD, .03 * ((i + j) % 2))
    M.shell(clay, "WingL", case, (3, 15, 35, 56, 75, 92, 110), ys, lambda i, j: None if 1 <= j <= 3 and 1 <= i <= 4 else tone(i, j), thick=.12, twin=True)
    M.shell(clay, "WingL", case, (3, 15, 35, 56, 75, 92, 110), ys, lambda i, j: tone(i, j) if 1 <= j <= 3 and 1 <= i <= 4 else None, thick=.12, twin=True, bev=0, lift=-.05)
    # its frame: raised edges round the field, along the seam and below; the hump of the shoulder
    e = dict(twin=True)
    for a in (16, 75):
        M.rail(clay, "WingL", case, [(a, y) for y in (.36, 1.04, 1.72, 2.40, 3.08)], .085, .085, GOLD, **e)
    for y in (.36, 3.08):
        M.rail(clay, "WingL", case, [(a, y) for a in (16, 45, 75)], .11, .11, GOLD, **e)
    M.rail(clay, "WingL", case, [(4, y) for y in (-.25, .6, 1.4, 2.2, 3.0, 3.66)], .10, .11, OLD, **e)
    M.rail(clay, "WingL", case, [(111, y) for y in (-.25, .4, 1.2, 2.1, 2.95, 3.5)], .11, .11, OLD, **e)
    p, R = M.around(case, 66, .02)
    clay.add("WingL", p + R[:, 2] * .02, (.40, .27, .13), tone=GOLD, R=R @ K.turn((-6, 0, 0)), twin=True, bev=.06)


def legs(clay):
    tones = (TOP, HIDE, LOW, NIGHT)
    for tag, (h, k, f) in LEGS.items():
        M.thigh(clay, "Leg" + tag, h, k, R_LEG * 1.06, tones, ridge=False, fringe=(FUR[2], FUR[1], FUR[1]))
        away = X.unit((k - h) * (1, 1, 0))
        M.shin(clay, "Shin" + tag, h, k, f - away * .40, R_LEG, tones, CLAW, keel=False, reach=.66, spikes=((.58, 1.0), (.84, .9)))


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

    def cuff(at, t, w, h, long, part, side=(1.0, 0, 0)):    # round a horn: half sizes w along side, h in its plane
        p, d, q = at(t)
        put(part, K.sleeve(p - d * long, p + d * long, side, h * q, w * q, ring, slope))
    cuff(b.great, .10, .33, .47, .13, "Horn")
    cuff(b.great, .36, .33, .47, .12, "Horn")
    cuff(b.low, .20, .20, .28, .09, "Head")
    put("Body", M.hoop(tp(0, -.30, 2.33), 1.86, 1.36, TILT, .13))
    # the wing cases: a branch of laurel in the dark field, a key line along the side
    mid = 45
    out = lambda a, y: M.around(case, a, y)[1][:, 2]                                                             # noqa: E731
    both = lambda n, s: (put(n + "L", s), put(n + "R", X.mirror(s)))                                             # noqa: E731
    line = [case(93, y, .08) for y in (.40, .9, 1.5, 2.2, 2.8, 3.3)]
    key = O.key(line, lambda p: out(93, 1.4), .30, 5, .070, .07)
    b.solid("WingL", key, O.GOLD)
    b.solid("WingR", [F.flip(q) for q in key], O.GOLD)
    stem = [case(mid, y, .10) for y in (3.0, 2.4, 1.8, 1.2, .80)]
    twig = F.loft(stem, [.045, .06, .06, .055, .03], 4, (1, 0, 0))
    b.solid("WingLGlow", [twig], LIGHT)
    b.solid("WingRGlow", [F.flip(twig)], LIGHT)
    for i, y in enumerate((2.84, 2.38, 1.90, 1.42, 1.00)):
        p, n = case(mid, y, .09), out(mid, y)
        up = X.unit(A((0, -1.0, 0)) - n * -n[1])
        side, k = np.cross(n, up), (.70, .90, .98, .90, .64)[i]
        for e in (1, -1):
            d = X.unit(up * .80 + side * e)
            both("Wing", K.leaf(p, n, d + n * .16, k, k * .27, .07, gold))
            if i in (1, 2, 3):
                g = G.place(G.stone(.115, LIGHT, 5), p + side * e * .20 * k - up * .20 * k + n * .05, n)
                put("WingLGlow", g)
                put("WingRGlow", X.mirror(g))
    both("Wing", K.leaf(case(mid, .98, .10), out(mid, .98), (0, -1, .1), .54, .15, .07, gold))
    # the legs: steel with golden rims on thigh and shin, golden clasps, a stud on the knee
    r = R_LEG
    for tag, (h, k, f) in LEGS.items():
        d, u, s = M.axes(h, k, (0, 0, 1))
        put("Leg" + tag, X.plate(h + d * .40 + u * r * 1.24, u, d, .36, .84, STEEL, .09, .20, rivets=False), K.sleeve(h + (k - h) * .74 - d * .11, h + (k - h) * .74 + d * .11, u, r * 1.10, r * 1.12, ring, slope))
        away = X.unit((k - h) * (1, 1, 0))
        f = f - away * .40
        d, u, s = M.axes(k, f, away)
        put("Shin" + tag, X.plate(k + d * .34 + u * r * .80, u, d, .27, .92, STEEL, .09, .24, rivets=False), K.sleeve(k + (f - k) * .70 - d * .09, k + (f - k) * .70 + d * .09, u, r * .84, r * .76, ring, slope))
        q = X.unit(X.unit(k - h) - X.unit(f - k))
        put("Shin" + tag, X.stud(k + q * r * 1.17, q, .17, "gold", 6))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
