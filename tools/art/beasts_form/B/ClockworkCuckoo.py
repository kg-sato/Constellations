"""ClockworkCuckoo, version B: a roc that is a cuckoo clock come to life. Its body is a case that stands open: a broad back, two pillars and a keel in smooth teal plates round the wheels at
work before a warm light. A head with a heavy brass beak, long legs like stilts, wings of which every second feather is the hand of a clock, bent like the arms of a crane.
Finely cut are only its things: the dial, the wheels, the hands, the gable behind its head, the pendulum, the weights, the winding key, cogs and plates on the joints.
    python tools/art/turn.py tools/art/beasts_form/B/ClockworkCuckoo.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _birds as W  # noqa: E402
import _blocks as K  # noqa: E402
from _blocks import A, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE = "ClockworkCuckoo", "round", 1.0, 1.0, 4.4
RISE, FACE = .11, 6.0
CLOSE = [("ShinL", 4.4, 12, 50), ("Body", 6.0, 10, 150), ("Body", 5.4, 4, 14), ("WingL", 7.4, 8, 10), ("Tail", 5.6, 20, 160)]
POSE = {"WingL": (0, -20, 0), "WingR": (0, 20, 0), "LegL": (22, 0, 0), "ShinL": (-14, 0, 0), "LegR": (-20, 0, 0), "Head": (10, 0, 22), "Tail": (12, 0, 0), "Jaw": (-10, 0, 0)}
SHADE = .75
HIDE = K.fur((120, 226, 226), (52, 176, 188), (26, 116, 140), (14, 70, 94))
TEAL, AQUA, DEEP = HIDE(), HIDE(.50), HIDE(-.60)
SLATE = ((92, 204, 208), (42, 152, 170), (20, 92, 116))
IVORY = ((255, 252, 240), (246, 236, 212), (198, 176, 146))
BRASS = ((255, 222, 132), (226, 164, 74), (156, 98, 44))
DARK = ((58, 66, 96), (34, 40, 64), (20, 24, 42))
PIT = ((90, 40, 34), (66, 26, 26), (42, 14, 16))
LIGHT = (255, 236, 170)
GLOW = (LIGHT,) * 3
P, HEAD_K, TILT, HINGE, GAPE = A((0, -.62, 6.72)), 1.42, 4, A((0, -.34, -.18)), 27
LOOK, EYES, LID = X.unit((.68, -.73, .06)), A((.45, -.43, .16)), (.38, .27, DARK[1])
LEGS = {"L": (1, -.30), "R": (-1, .22)}
JOINT = A((1.0, .30, 5.5))
ARM = [A(q) for q in ((.95, .30, 5.45), (2.45, .62, 5.75), (3.25, .40, 7.05), (3.55, .30, 7.65))]
THINGS = ("WheelL", "WheelR", "Wheel2L", "Wheel2R", "Gable", "GableGlow", "Pendulum", "PendulumGlow", "Weights")


def prepare(b, clay):
    W.start(b, clay, sys.modules[__name__], keep=THINGS)


def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, TEAL, rows=[(.58, -.26, .36, .36, .28, .12), (.28, -.38, .52, .51, .40, .16), (-.12, -.38, .55, .53, .42, .16), (-.42, -.31, .49, .45, .33, .13), (-.60, -.21, .41, .33, .24, .09)])
    K.cheeks(f, TEAL, "beak", wide=1.04)
    # a heavy beak of brass with an ivory hook
    W.bill(f, ((-.42, .13, .34, .29), (-.78, .15, .30, .26), (-1.12, .12, .24, .20), (-1.42, .02, .165, .145), (-1.60, -.18, .110, .100), (-1.58, -.56, .032, .032)), (BRASS, BRASS, BRASS, IVORY, IVORY), hole=(A((.258, -.74, .26)), PIT))
    K.jaw(j, BRASS, rows=((-.18, -.44, -.18, .30, .29, .08), (-.60, -.40, -.19, .24, .23, .06), (-1.02, -.32, -.19, .15, .145, .04), (-1.30, -.25, -.20, .05, .05, .015)))
    j.add((0, -.66, -.172), (.17, .34, .018), tone=PIT, bev=0)
    j.add((0, -.64, -.140), (.105, .28, .030), (-3, 0, 0), GLOW, part="JawGlow", bev=0)
    W.eye(f, sys.modules[__name__], TEAL, DARK, PIT, -15, 1.18)
    K.brow(f, SLATE, ((.06, -.72, .44), (.28, -.62, .50), (.58, -.28, .60), (.80, .18, .76)), .16, .11)
    for c, rz, way, count in (((0, .30, -.12), .36, (0, .12, -1), 5), ((0, .26, .22), .40, (0, .60, -1), 4)):       # slates down the nape
        W.row(clay, "Head", f.at(c), .58 * f.k, rz * f.k, W.half(count, 40), .80, (TEAL, AQUA), f.R @ X.unit(way))
    clay.tube("Body", [(0, .02, 5.70), (0, -.22, 6.20), (0, -.42, 6.66)], [(.78, .66), (.70, .62), (.62, .54)], (0, -1, .3), TEAL)


def body(b, clay):
    """a case that stands open in front: back, two pillars, keel and lintel, every one a closed piece"""
    clay.tube("Body", [(0, .66, 2.62), (0, .82, 3.30), (0, .72, 4.45), (0, .54, 5.50), (0, .16, 6.20)], [(.70, .42), (1.18, .56), (1.36, .60), (1.18, .56), (.72, .44)], (0, 1, 0), [DEEP, TEAL, TEAL, TEAL])
    clay.tube("Body", [(.70, -.06, 2.78), (1.08, -.20, 3.60), (1.20, -.26, 4.55), (1.04, -.20, 5.44), (.66, -.14, 6.02)], [(.60, .26), (.86, .29), (.92, .30), (.76, .30), (.50, .30)], (1, 0, 0), TEAL, twin=True)
    clay.tube("Body", [(-1.02, -.10, 3.22), (-.46, -.14, 2.96), (.46, -.14, 2.96), (1.02, -.10, 3.22)], [(.80, .34), (.92, .44), (.92, .44), (.80, .34)], (0, 0, 1), DEEP)
    clay.tube("Body", [(-.96, -.08, 5.64), (-.42, -.14, 5.86), (.42, -.14, 5.86), (.96, -.08, 5.64)], [(.74, .28), (.84, .34), (.84, .34), (.74, .28)], (0, 0, 1), TEAL)
    clay.add("Body", (0, .10, 4.52), (1.00, .16, 1.10), tone=DARK, bev=0)
    for y, z, count, long, tones in ((.72, 3.42, 4, 1.25, (TEAL, AQUA)), (.60, 4.34, 5, 1.30, (TEAL, AQUA)), (.42, 5.24, 4, 1.25, (TEAL, AQUA))):       # plates like slates down the back
        W.row(clay, "Body", (0, y - .56, z), 1.36, 1.18, W.half(count, 34), long, tones, (0, .16, -1))
    for q in range(-3, 4):                                  # the tail: broad blades, between them hands of brass (gear)
        a = math.radians(q * 17)
        if q % 2:
            d = X.unit((math.sin(a), .92 * math.cos(a), -.34))
            p = A((q * .10, 1.02, 3.45 - .05 * abs(q)))
            W.quill(clay, "Tail", p, p + d * (2.86 - .16 * abs(q)), (0, .34, 1), .42, (DEEP, TEAL, IVORY), .07)
    W.quill(clay, "Tail", (0, .60, 3.82), (0, 1.86, 3.30), (0, .34, 1), .62, (SLATE,), .12, shape=(.80, 1, .98, .80, .34))


def legs(b, clay):
    for tag, (s, y) in LEGS.items():
        L, S, hip = "Leg" + tag, "Shin" + tag, A((.72 * s, .12, 3.05))
        knee, heel, foot = hip + (.26 * s, -.42 + y, -.78), hip + (.28 * s, .42 + y, -1.62), A((1.02 * s, -.10 + y, 0))
        W.thigh(clay, L, s, hip, knee, (.70, .54), TEAL, ((.26, .58, .80, (TEAL, AQUA)),))
        W.shank(clay, S, s, (knee, heel, foot + (0, 0, .28)), .235, BRASS, IVORY, 4)
        clay.tube(S, [knee - (.30 * s, 0, 0), knee + (.30 * s, 0, 0)], [(.33, .33)] * 2, (0, 0, 1), BRASS, cut=.45)
        W.foot(clay, S, foot, BRASS, IVORY, long=1.16, w=.185, high=.36, hook=1.1)


def spread():
    """the thirteen places along a wing where a feather or a hand sits -> [(root, way, the side along the arm, length)], turned a little forward as the carved wing is"""
    line, turned, lengths, R = [ARM[3], ARM[2], ARM[1], ARM[0] + (.35, .10, -.20)], (86, 48, -38, -72), (3.10, 3.35, 2.75, 1.75), K.turn((0, 0, -20))
    got = []
    for i, t in enumerate(np.linspace(0, 3, 13)):
        j = min(int(t), 2)
        p = line[j] * (1 - t + j) + line[j + 1] * (t - j)
        a = math.radians(np.interp(t, range(4), turned))
        got.append((R @ (p - JOINT) + JOINT, R @ X.unit((math.cos(a), .22, math.sin(a))), R @ A((math.sin(a), 0, -math.cos(a))), np.interp(t, range(4), lengths)))
    return got, [R @ (q - JOINT) + JOINT for q in ARM], R


def wings(clay):
    places, arm, R = spread()
    back = R @ A((0, 1.0, 0))
    for i, (p, d, side, long) in enumerate(places):
        if i % 2 == 0:
            W.quill(clay, "WingL", p + back * (.20 - .012 * i), p + back * (.20 - .012 * i) + d * long * .95, back, .50, (DEEP, TEAL, IVORY), .08, twin=True)
            o = p - back * (.12 + .010 * i) - d * .24       # a broad covert over its root
            W.quill(clay, "WingL", o, o + d * long * .46, -back, .52, (SLATE,), .10, shape=(.70, .96, 1, .84, .34), twin=True)
    clay.tube("WingL", [arm[0] - (arm[1] - arm[0]) * .14, arm[0] * .6 + arm[1] * .4, arm[1], arm[1] * .5 + arm[2] * .5, arm[2], arm[3]], [(.36, .40), (.44, .44), (.36, .36), (.38, .36), (.32, .30), (.14, .14)], back, TEAL, twin=True)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    legs(b, clay)
    wings(clay)


def gear(b, clay):
    from beasts import _gear as G, _hair as H, _s13_time as T
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    slate, brass = [(0, SLATE[2]), (.5, SLATE[1]), (1, SLATE[0])], T.BRASS
    K.spark(b, f.at(EYES), f.R @ LOOK, .042)
    # the opening: a warm light behind the wheels, a dial ring with twelve strokes, four rivets
    put("BodyGlow", T.disc((0, -.22, 4.55), (0, -1, 0), .84, .10, LIGHT, 14))
    put("Body", T.ring((0, -1.10, 4.55), (0, -1, 0), 1.00, .19, .20, brass, 16), T.strokes((0, -1.24, 4.55), (0, -1, 0), .90, 1.10, 12, .055, DARK[1], .09))
    for e in (-1, 1):
        for g in (-1, 1):
            put("Body", X.stud((.86 * e, clay.hit("Body", (.86 * e, -.4, 4.55 + .86 * g), (0, -1, 0))[1] - .02, 4.55 + .86 * g), (0, -1, 0), .10, "gold", 8))
    # plates at the throat and on the keel, the winding key in its back
    y = clay.hit("Body", (0, -.4, 5.86), (0, -1, 0))[1]
    put("Body", G.place(G.plaque([(-.80, .26), (-.36, .40), (.36, .40), (.80, .26), (.46, -.22), (0, -.36), (-.46, -.22)], brass, slate, .08, .12, .10, .04, .30), (0, y - .06, 5.86), (0, -1, .35)))
    y = clay.hit("Body", (0, -.4, 3.05), (0, -1, 0))[1]
    put("Body", G.place(G.plaque([(-.66, .22), (.66, .22), (.42, -.30), (0, -.62), (-.42, -.30)], brass, slate, .08, .12, .12, .04, .35), (0, y - .06, 3.16), (0, -1, -.25)))
    p = clay.hit("Body", (0, .5, 5.0), (0, 1, 0))
    d, m, l = X.tones("gold")
    put("Body", X.rings(*X.turned(p + (0, .05, 0), (0, 1, 0), [(-.2, .20), (.12, .20), (.16, .11), (.62, .10), (.66, .17), (.84, .17), (.88, .08)], [m, l, m, m, l, m, l], 8)))
    for s in (1, -1):
        put("Body", X.scale(p + (.06 * s, .78, 0), (0, 1, 0), (s, 0, 0), .72, .30, "gold", .09), X.scale(p + (.06 * s, .74, 0), (0, -1, 0), (s, 0, 0), .72, .30, "gold", .09))
        put("Body", G.thorn((1.05 * s, .60, 3.36), (s, .02, .25), .52, .10, brass))                            # the hooks on which the weights hang
    # the hands of clocks between the feathers of wings and tail, a wheel with a stone in each joint, a plate on each shoulder
    places, arm, R = spread()
    fore = R @ A((0, -1.0, 0))
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else H.mirror
        for i, (p, way, side, long) in enumerate(places):
            if i % 2:
                put("Wing" + tag, m(T.hand(p - fore * (.02 - .012 * i), way, side, long * (1.04 if i % 4 == 1 else .94), .36, brass if i % 4 == 1 else T.IVORY, "spade", .30)))
        for q, r in ((arm[1], .52), (arm[2], .44)):
            put("Wing" + tag, m(T.cog(q + fore * .44, fore, r, 8, .10, brass, 0)))
            T.wear(b, "Wing" + tag, m(G.place(G.stone(.14, LIGHT), q + fore * .62, fore)), LIGHT)
        put("Wing" + tag, m(G.place(G.pauldron(.78, brass, slate, 3), arm[0] + (.34, -.24, .30), (.62, -.62, .42))))
        put("Head", m(T.cog(f.at((.60, .16, .0)), (1, -.1, .1), .34, 8, .10, brass, 0)))
        T.wear(b, "Head", m(G.place(G.stone(.12, LIGHT), f.at((.70, .15, .0)), (1, -.1, .1))), LIGHT)
        s_, y = LEGS[tag]
        hip = A((.72 * s, .12, 3.05))
        knee, heel, foot = hip + (.26 * s, -.42 + y, -.78), hip + (.28 * s, .42 + y, -1.62), A((1.02 * s, -.10 + y, .3))
        put("Leg" + tag, G.place(G.pauldron(.52, brass, slate, 2), hip * .70 + knee * .30 + (.50 * s, -.18, .05), (s, -.45, .15)))
        put("Shin" + tag, T.cog(knee + (.34 * s, 0, 0), (s, 0, 0), .34, 7, .09, brass, 0), W.hoop(heel * .32 + foot * .68, heel - foot, .24, .12, .08, (SLATE[2], SLATE[1], BRASS[0]), 8))
    for q in (-2, 0, 2):
        a = math.radians(q * 17)
        put("Tail", T.hand((q * .10, 1.02, 3.62 - .05 * abs(q)), (math.sin(a), .92 * math.cos(a), -.34), (math.cos(a), -math.sin(a), 0), (2.75 - .16 * abs(q)) * 1.08, .32, brass, "spade", .34))
    for x, long, up in ((0, 1.30, .80), (.24, 1.08, .56), (-.24, 1.08, .56)):        # a crest of three hands
        put("Head", T.hand(f.at((x, .16, .44 - abs(x) * .3)), (x * 1.3, 1, up), (x, -up, 1), long * 1.1, .24, T.IVORY if x else brass, "spade", .34))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
