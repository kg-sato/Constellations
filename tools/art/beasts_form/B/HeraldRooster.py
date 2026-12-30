"""HeraldRooster, version B: the herald of the gods, a cockatrice. A rooster that throws its head up to crow, a comb of five flames with light in their hearts, wattles like flames upside
down, golden hackles over a red breast, the wings and the plated tail of a dragon in the colours of a sunrise. Finely cut are only its things: the sun of golden blades on its
breast, the winged shin guards, the staff of the herald with two snakes at the end of its tail.
    python tools/art/turn.py tools/art/beasts_form/B/HeraldRooster.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _raptors as W  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "HeraldRooster", "slit", 1.0, 1.05, 4.2, .08
FACE = 5.6
CLOSE = [("LegL", 4.0, 12, 50), ("Body", 5.4, 6, 15), ("WingL", 7.0, 6, 0), ("Tail", 6.6, 14, 110)]
POSE = {"WingL": (0, -26, 0), "WingR": (0, 26, 0), "LegL": (24, 0, 0), "LegR": (-20, 0, 0), "Head": (8, 0, 20), "Comb": (6, 0, 0), "Tail": (6, 0, 14), "Jaw": (-10, 0, 0)}
SHADE = .75
RED = K.fur((255, 160, 92), (234, 82, 52), (170, 36, 44), (112, 18, 40))
GOLD = K.fur((255, 240, 158), (255, 204, 76), (226, 140, 38), (156, 84, 28))
COCK, FLAME, WINE, HACKLE, SUN, AMBER = RED(), RED(.55), RED(-.8), GOLD(), GOLD(.55), GOLD(-.55)
BEAK = ((255, 226, 120), (255, 196, 66), (216, 132, 38))
IRON = ((98, 62, 74), (62, 32, 48), (38, 18, 30))
SHANK = (((232, 156, 44), (212, 130, 34), (164, 90, 26)), BEAK, ((255, 240, 168), (255, 220, 112), (226, 158, 56)))
WHITE = ((255, 255, 250), (250, 244, 232), (210, 196, 190))
BURN = [((255, 224, 110), (255, 198, 74), (228, 136, 48)), ((255, 162, 66), (255, 130, 44), (208, 78, 34)), ((250, 84, 54), (232, 52, 42), (172, 30, 38)), ((214, 44, 52), (182, 26, 46), (122, 14, 34))]
SKIN = [((255, 252, 226), (255, 240, 190), (232, 190, 130)), ((255, 224, 118), (255, 204, 80), (224, 146, 56)), ((255, 158, 76), (255, 128, 58), (208, 80, 44)), ((236, 84, 58), (216, 56, 50), (156, 32, 42))]
PIT, MOUTH = ((66, 28, 44), (44, 16, 32), (28, 8, 22)), ((178, 34, 64), (150, 20, 50), (104, 10, 36))
LIGHT = (255, 206, 80)
GLOW = (LIGHT,) * 3
P, HEAD_K, TILT = A((0, -.98, 5.95)), 1.36, -16
LOOK, EYES = X.unit((.66, -.74, .06)), A((.45, -.44, .15))
TRUNK = [(1.68, 2.86, .56, .50), (1.10, 2.90, .88, .76), (.32, 3.05, 1.10, .98), (-.42, 3.45, 1.12, 1.04), (-.76, 4.15, .86, .84), (-.72, 4.92, .62, .62), (-.78, 5.56, .54, .54)]
LEGS = (("L", 1, -.30), ("R", -1, .25))
ROOT, ELBOW, WRIST = A((.72, -.05, 4.05)), A((1.95, .75, 4.75)), A((2.55, .15, 6.55))
TIPS = [[WRIST, (3.55, .20, 7.75), (4.85, .55, 8.15)], [WRIST, (3.95, .55, 6.55), (5.35, 1.15, 6.25)], [WRIST, (3.60, .85, 5.35), (4.75, 1.65, 4.35)], [WRIST, (2.95, 1.05, 4.55), (3.55, 1.95, 3.05)]]
INNER, EDGE = [ELBOW, (2.15, 1.75, 2.75)], [ROOT + (0, .1, .1), (1.0, 1.0, 3.25), (1.05, 1.55, 2.55)]
TAIL = F.curve([(0, 1.45, 2.90), (0, 2.45, 2.55), (0, 3.45, 2.55), (.10, 4.25, 3.25), (.15, 4.45, 4.35), (.10, 4.05, 5.40)], 12)


def prepare(b, clay):
    W.start(b, clay, P, HEAD_K, TILT, (0, -.34, -.16), 36, EYES, LOOK, .34, .20, WINE[1])


def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, COCK, "beak")
    K.cheeks(f, COCK, "beak")
    clay.tube("Head", [f.at((0, .0, -.06)), (0, -.80, 5.60), (0, -.78, 5.20)], [(.56, .56), (.54, .54), (.52, .52)], (0, -1, 0), COCK)
    W.beak(f, [(-.42, .11, .285, .265), (-.80, .16, .245, .240), (-1.14, .11, .190, .195), (-1.40, -.03, .130, .150), (-1.54, -.27, .078, .102), (-1.48, -.60, .014, .018)], [BEAK, BEAK, BEAK, IRON, IRON], holes=(-.80, .19, .09, .030, PIT))
    clay.tube("HeadTeeth", [f.at(q) for q in ((.255, -.50, -.085), (.245, -.80, -.065), (.19, -1.12, -.055), (.13, -1.34, -.145))], [(.022 * HEAD_K, .022 * HEAD_K)] * 4, f.R @ A((1.0, 0, 0)), IRON, twin=True)      # no teeth: the dark edge on which the beak closes
    W.beak(j, [(-.20, -.28, .275, .11), (-.72, -.25, .220, .100), (-1.06, -.23, .145, .072), (-1.32, -.24, .02, .02)], BEAK)
    j.add((0, -.62, -.138), (.155, .36, .02), tone=MOUTH, bev=0)
    j.add((0, -.62, -.114), (.095, .32, .03), (-3, 0, 0), GLOW, part="JawGlow", bev=0)
    W.eye(clay, f, EYES, LOOK, COCK, WINE, PIT, (LIGHT), .92)
    K.brow(f, FLAME, ((.07, -.84, .35), (.25, -.68, .45), (.56, -.32, .58), (.84, .10, .78)), .135, .090)
    # the wattles hang like two flames upside down
    a = j.at((.12, -.50, -.30))
    clay.tube("Wattle", [a + (0, .02, .10), a + (.05, 0, -.34), a + (.09, -.03, -.80), a + (.06, -.10, -1.24)], [(.12, .09), (.25, .13), (.21, .11), (.02, .02)], (.8, -.5, 0), [WINE, COCK, FLAME], twin=True, n=4)
    # the comb: five tongues of fire, light in their hearts
    for y, long, wide, lean in ((-.54, .95, .26, -.40), (-.25, 1.45, .33, -.12), (.08, 1.85, .37, .22), (.38, 1.55, .33, .60), (.60, 1.15, .27, 1.05)):
        o, d = f.at((0, y, .40 - .12 * abs(y))), f.R @ X.unit((0, lean, 1.0))
        side, long = np.cross(d, W.SIDE), long * 1.10
        c = [o - d * .12, o + d * long * .26, o + d * long * .58 + side * .05, o + d * long * .84 - side * .03, o + d * long - side * .12]
        clay.tube("Comb", c, [(wide * .72, .15), (wide * 1.12, .17), (wide * .86, .14), (wide * .42, .09), (.02, .02)], W.SIDE, BURN, n=8, cut=.40)
        clay.tube("CombGlow", [o + d * long * .16, o + d * long * .34, o + d * long * .66], [(.03, .17), (wide * .46, .205), (.02, .15)], W.SIDE, GLOW, n=4)


def body(b, clay):
    W.trunk(clay, TRUNK, (COCK, COCK, COCK, COCK, COCK, COCK))
    W.rows(clay, TRUNK, (1, 2, 3), 10, (0, 116), 1.34, ((WINE, COCK, HACKLE), (WINE, COCK, FLAME)), tip=.55)
    W.breast(clay, ((2.82, 3), (3.30, 4)), .54, ((COCK, HACKLE), (COCK, FLAME)), long=.80)
    # golden hackles in three rounds over neck and shoulders
    for (y, z), r, n, long, w, tones in (((-.72, 4.62), (.84, .80), 11, 1.50, .32, (AMBER, HACKLE, SUN)), ((-.72, 5.12), (.66, .64), 10, 1.32, .29, (AMBER, HACKLE, SUN)), ((-.78, 5.56), (.56, .55), 9, 1.10, .27, (HACKLE, HACKLE, SUN))):
        W.hackle(clay, "Body", (0, y, z), r, np.arange(n) * 360 / n + (18 if n == 10 else 0), long, w, tones, .27, tip=.36)
    # the tail of a dragon: gold below, flames of plate on its ridge
    r = np.interp(np.arange(13), (0, 4, 12), (.60, .44, .18))
    W.spine(clay, "Tail", [A((0, .95, 2.95)), *TAIL], [.62, *r], COCK, WINE, HACKLE, 1, .94, None, 1, AMBER)                                # its ridge is one piece: rooster_tail() of _bare_birds1.py
    for tag, s, dy in LEGS:
        hip = A((.66 * s, .15, 2.75))
        heel, foot = hip + (.18 * s, .32 + dy, -1.38), hip + (.20 * s, -.10 + dy, -2.75)
        W.bird_leg(clay, tag, hip, hip + (.18 * s, -.42 + dy, -.72), heel, foot, (COCK, COCK, HACKLE), SHANK, IRON, s=1.02, long=1.28, w=.195, high=.40, spur=False, shank=.20)
        mid = heel * .55 + foot * .45
        W.spike(clay, "Leg" + tag, [mid + (0, .14, .10), mid + (0, .62, .12), mid + (0, 1.0, .54)], .17, (BEAK, WHITE), (1, 0, 0), None, False)
        for i, (long, z) in enumerate(((1.30, .95), (1.10, .50), (.85, .10))):     # the small wing on the outer side of each guard
            p = mid + (.30 * s, -.05 + .05 * i, .20 - .16 * i)
            W.plume(clay, "Leg" + tag, p, p + X.unit((.42 * s, .85, z)) * long, (s, -.4, .1), .20, (BEAK, WHITE), .05, bend=.05)


def wings(clay):
    W.skin_wing(clay, ROOT, ELBOW, WRIST, TIPS, INNER, EDGE, SKIN, (FLAME, COCK, WINE), (BEAK, WHITE), 1.12, ((0, 1), (.5, .76), (1, 1)))
    W.spike(clay, "WingL", [WRIST, WRIST + (-.05, -.45, .45), WRIST + (.05, -.98, .30)], .23, (AMBER, HACKLE, SUN), (1, 0, 0), None, True, 8)
    for t, long, w in ((.92, .80, .28), (.60, 1.00, .30), (.28, 1.10, .32)):       # golden feathers over the shoulder
        p = ROOT + (ELBOW - ROOT) * t + (0, -.34, .20)
        W.plume(clay, "WingL", p, p + X.unit((.42, .10, -1)) * long, (.2, -1, .3), w, (AMBER, HACKLE, SUN), .06, root=.8, tilt=-6, twin=True)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    wings(clay)
    e, d = TAIL[-1], X.unit(TAIL[-1] - TAIL[-2])
    clay.add("TailGlow", e + d * 2.08, (.19, .19, .19), (24, 38, 12), GLOW, bev=.06)


# ------------------------------------------------------------------------------------------------ its things, finely cut

GUARD = ((168, 98, 26), (226, 228, 244), (255, 214, 104))


def gear(b, clay):
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .040)
    # the sun on its breast: twelve golden blades round a stone
    y = min(clay.hit("Body", (x, 0, z), (0, -1, 0))[1] for x in (-.3, 0, .3) for z in (3.4, 3.7, 4.0))
    c = A((0, y - .10, 3.70))
    for i in list(range(1, 12, 2)) + list(range(0, 12, 2)):
        a = math.pi / 6 * i
        o, big = A((math.sin(a), 0, math.cos(a))), i % 2 == 0
        put("Body", X.scale(c + o * .30 + (0, .04 if big else .10, 0), (0, -1, -.05), o, .86 if big else .56, .125 if big else .10, "gold", .06))
    ring, stone = X.jewel(c + (0, -.02, 0), (0, -1, -.05), .30, LIGHT, "gold", 10)
    put("Body", ring)
    put("BodyGlow", stone)
    for tag, s, dy in LEGS:                                 # a guard with a gold rim over the front of each shank
        hip = A((.66 * s, .15, 2.75))
        heel, foot = hip + (.18 * s, .32 + dy, -1.38), hip + (.20 * s, -.10 + dy, -2.75)
        mid, down = heel * .55 + foot * .45, X.unit(foot - heel)
        o = X.unit(A((.12 * s, -1, .0)) - down * (A((.12 * s, -1, 0)) @ down))
        put("Leg" + tag, X.plate(mid - down * .44 + o * .33, o, down, .33, .84, GUARD, .09, .22, rivets=False), X.stud(mid - down * .26 + o * .44, o, .10, "gold", 8))
    # the staff of the herald: two snakes wound round it, a pair of wings
    e, d, x = TAIL[-1], X.unit(TAIL[-1] - TAIL[-2]), W.SIDE
    v = np.cross(d, x)
    gold = lambda p, n: F.mix((255, 200, 62), (214, 122, 24), np.clip(.35 - .7 * n[:, 2], 0, 1))              # noqa: E731
    b.solid("Tail", [F.loft([e - d * .15, e + d * .1, e + d * 1.85, e + d * 1.95], [.14, .09, .08, .05], 6, x)], gold)
    for k in (1, -1):
        q = [e + d * (.10 + 1.55 * t) + (x * math.cos(t * 8.2 + (0 if k > 0 else math.pi)) + v * math.sin(t * 8.2 + (0 if k > 0 else math.pi)) * .8) * (.12 + .22 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 13)]
        b.solid("Tail", [F.loft(q, [.03, .055, .07, .075, .075, .075, .075, .075, .075, .075, .07, .09, .05], 5, d)], lambda p, n: F.mix((255, 252, 240), (200, 206, 230), np.clip(.4 - n[:, 2], 0, 1)))
        for i, (long, lift) in enumerate(((1.20, .75), (1.0, .35), (.75, -.02))):
            put("Tail", K.blade(e + d * (1.62 - .12 * i) + v * (.03 * k + .012 * i), x * k + d * lift, v, long, .17, [(240, 190, 80), (255, 252, 240)], .05))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
