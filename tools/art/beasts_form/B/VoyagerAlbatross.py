"""VoyagerAlbatross, version B: a solar albatross, half probe. The longest and narrowest wings of the birds: white arms with golden joints, along them panels of solar cells that are short
at the body and long at the hand; a second small pair below. A smooth white head with a dark mask, a very long straight beak in jointed stretches with a hook at its end.
Finely cut are only its things: the dish behind its head, the golden record on its chain, the reactor in its breast, the shields on its flanks, the shackles.
    python tools/art/turn.py tools/art/beasts_form/B/VoyagerAlbatross.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _birds as W  # noqa: E402
import _blocks as K  # noqa: E402
from _blocks import A, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE = "VoyagerAlbatross", "round", 1.0, 1.0, 3.9
RISE, FACE = .14, 5.2
CLOSE = [("LegL", 3.6, 12, 50), ("Body", 5.4, 10, 150), ("Body", 5.0, 4, 20), ("WingL", 7.4, 8, 10), ("Wing2L", 5.4, 14, 160)]
POSE = {"WingL": (0, -24, 0), "WingR": (0, 24, 0), "Wing2L": (0, -18, 0), "Wing2R": (0, 18, 0), "LegL": (24, 0, 0), "LegR": (-20, 0, 0), "Head": (10, 0, 24), "Tail": (12, 0, 0), "Jaw": (-10, 0, 0)}
SHADE = .75
SHELL = K.fur((246, 249, 255), (222, 230, 248), (176, 190, 228), (116, 132, 188))
WHITE, MIST = SHELL(.40), SHELL()
GOLD = ((255, 222, 110), (250, 188, 62), (206, 128, 34))
NAVY = ((78, 102, 178), (48, 68, 140), (26, 38, 92))
IRON = ((62, 78, 140), (36, 48, 100), (20, 26, 64))
CELLS = (((250, 184, 60), (232, 156, 42), (170, 100, 26)), ((255, 204, 78), (248, 180, 50), (184, 116, 30)), ((255, 226, 116), (255, 206, 80), (200, 138, 40)))
PIT = ((30, 36, 74), (22, 26, 58), (14, 18, 42))
TONGUE = ((252, 138, 112), (236, 104, 84), (176, 62, 58))
LIGHT = (60, 200, 255)
GLOW = (LIGHT,) * 3
P, HEAD_K, TILT, HINGE, GAPE = A((0, -1.44, 5.62)), 1.22, 6, A((0, -.36, -.14)), 17
LOOK, EYES, LID = X.unit((.64, -.77, .07)), A((.47, -.46, .15)), (.36, .25, NAVY[1])
HEART, FRONT = A((0, -1.19, 3.60)), X.unit((0, -1, -.28))


def prepare(b, clay):
    W.start(b, clay, sys.modules[__name__], keep=("Dish", "DishGlow", "Record"))


def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, WHITE, rows=[(.64, -.22, .30, .32, .26, .11), (.34, -.36, .47, .50, .38, .15), (-.08, -.37, .53, .55, .42, .16), (-.42, -.30, .47, .47, .34, .13), (-.64, -.20, .37, .32, .24, .10)])
    K.cheeks(f, MIST, "beak", wide=1.06)
    # the probe: a long straight beak whose stretches are joined by dark sleeves, a hook of iron at its end
    line, tones = [(-.44, .08, .27, .25)], []
    for y0, y1, h0, h1, tone in ((-.50, -.98, .235, .190, GOLD), (-1.12, -1.54, .165, .145, GOLD), (-1.68, -1.94, .130, .120, WHITE)):
        g = .030
        line += [(y0 - .001, .055, h0, h0), (y1, .045, h1, h1), (y1 - .02, .045, h1 + g, h1 + g), (y1 - .10, .042, h1 + g - .01, h1 + g - .01)]
        tones += [NAVY, tone, NAVY, NAVY]
    line += [(-2.20, .02, .115, .100), (-2.36, -.14, .085, .080), (-2.31, -.50, .028, .028)]
    W.bill(f, line, tones + [IRON, IRON, IRON], hole=(A((.215, -.74, .13)), PIT))
    f.bar((.160, -1.20, .06), (.150, -1.48, .05), (1, 0, 0), .024, .020, GLOW, twin=True, part="HeadGlow")
    W.mouth(j, ((-.18, -.38, -.15, .27, .26, .07), (-.60, -.35, -.16, .20, .19, .05), (-1.15, -.30, -.16, .15, .145, .04), (-1.72, -.24, -.165, .09, .085, .03), (-1.98, -.20, -.17, .035, .035, .012)), GOLD, PIT, TONGUE, (.50, .38))
    # the eye in a dark mask, a wide white brow over it
    W.eye(f, sys.modules[__name__], NAVY, IRON, PIT, -13, 1.10)
    K.brow(f, WHITE, ((.07, -.72, .33), (.27, -.64, .42), (.60, -.34, .54), (.80, .12, .66)), .18, .12)
    # the crest: three antenna blades with a line of light
    for x, long, z in ((0, 1.66, .46), (.22, 1.36, .40)):
        a, way = f.at(A((x, .10, z))), f.R @ X.unit((x * 1.5, 1.0, .52))
        up = f.R @ A((x * .5, -.5, 1.0))
        W.quill(clay, "Head", a, a + way * long, up, .20, (NAVY,), .07, shape=(.70, 1, .95, .75, .20), twin=x > 0)
        W.quill(clay, "HeadGlow", a + way * long * .22, a + way * long * .86, up, .055, (GLOW,), .05, .045, twin=x > 0)


def body(b, clay):
    # a boat of a body that rises into a slender neck
    W.trunk(clay, ((1.52, 2.88, .52, .50, .28, 172), (.98, 2.97, .74, .76, .32, 165), (.36, 3.18, .90, .96, .34, 152), (-.14, 3.54, 1.00, 1.02, .34, 138), (-.52, 4.00, .92, .92, .34, 126),
                   (-.82, 4.46, .76, .76, .30, 116), (-1.04, 4.92, .60, .60, .28, 112)), (WHITE, WHITE, MIST, MIST, MIST, MIST))
    clay.tube("Body", [(0, -.94, 4.70), (0, -1.16, 5.16), (0, -1.30, 5.62)], [(.60, .56), (.54, .52), (.52, .48)], (0, -1, .4), WHITE)
    clay.tube("Body", [(.36, .06, 4.50), (.74, -.20, 4.24), (.80, .16, 3.68), (.70, .52, 3.34)], [(.18, .12), (.40, .28), (.42, .28), (.20, .14)], (1, 0, .2), MIST, twin=True)      # the shoulder of both wings
    # lames of gold under the record and under the belly, shells of navy down the back with a light on each
    for z, w in ((4.26, .66),):
        y = clay.hit("Body", (0, -.6, z), (0, -1, 0))[1]
        W.quill(clay, "Body", (0, y - .02, z + .20), (0, clay.hit("Body", (0, -.6, z - .50), (0, -1, 0))[1] - .16, z - .50), (0, -1, 0), w, (GOLD,), .10, shape=(.80, .98, 1, .86, .30))
    for y, z, w in ((1.02, 2.30, .46), (.46, 2.36, .60), (-.12, 2.62, .66)):
        W.quill(clay, "Body", (0, y - .52, z + .10 - .16 * (y < 0)), (0, y + .34, z - .06), (0, 0, -1), w, (GOLD,), .10, shape=(.80, .98, 1, .88, .40))
    for y, z, w in ((1.22, 3.46, .56), (.66, 3.92, .74), (.12, 4.46, .80), (-.42, 4.98, .62)):
        n, d = X.unit((0, .62, .78)), X.unit((0, .78, -.62))
        q = clay.hit("Body", (0, y, z), n)
        W.quill(clay, "Body", q - d * .42 - n * .02, q + d * .50 + n * .12, n, w, (NAVY,), .12, shape=(.78, .98, 1, .84, .30))
        W.quill(clay, "BodyGlow", q - d * .14 + n * .06, q + d * .26 + n * .12, n, .085, (GLOW,), .10)


def panel(clay, part, p, d, w, long, wide, lift, m):
    """a feather of solar cells: a dark frame in one piece, three golden cells that stand out on both sides, light along its end. d = where it points, w = along the arm, m = mirror"""
    d = X.unit(d)
    n = X.unit(np.cross(w, d))
    p, up = (A(p, float) + n * lift) * m, n * m
    d = d * m
    W.quill(clay, part, p, p + d * long, up, wide / 2, (NAVY,), .05, shape=(.60, .98, 1, 1, .84), at=(.14, .5, .86))
    for i, tone in enumerate(CELLS):
        a, z = .17 + .265 * i, .17 + .265 * (i + 1) - .025
        clay.bar(part, p + d * long * a, p + d * long * z, up, wide * (.40 if i < 2 else .385), .070, tone, bev=0)
    clay.bar(part + "Glow", p + d * long * .985, p + d * (long + .075), up, wide * .40, .055, GLOW)


def arm(clay, part, joints, places, dirs, longs, n, wide, r, cover, m):
    """an arm of white plates with golden joints and a line of light along its front edge, panels along it, a white cover over every second root"""
    j = A(joints, float)
    u, key = np.linspace(*places, n), np.linspace(*places, len(dirs))
    on = lambda t: A([np.interp(t, range(len(j)), j[:, k]) for k in range(3)])                                 # noqa: E731
    for i, t in enumerate(u):
        d = X.unit([np.interp(t, key, [q[k] for q in dirs]) for k in range(3)])
        w = on(min(t + .25, len(j) - 1)) - on(max(t - .25, 0))
        panel(clay, part, on(t), d, w, np.interp(t, key, longs), wide, .055 if i % 2 else -.055, m)
        if i % 2 == 0:
            c = on(min(t + .5 * (u[1] - u[0]), len(j) - 1))
            W.quill(clay, part, (c - d * .10) * m, (c + d * cover) * m, X.unit(np.cross(w, d)) * m, wide * .98, (WHITE,), .20, shape=(.80, 1, .98, .80, .30))
    for i in range(len(j) - 1):
        a, c, q = j[i], j[i + 1], r * (1 - .20 * i)
        e = c - a
        clay.tube(part, [(a + e * t) * m for t in (0, .22, .55, 1)], [(q * k, q * k * .92) for k in (.66, 1.12, 1.0, .60)], (0, 1, .1), WHITE)
        f = X.unit(np.cross(e, (0, 1.0, .1)))
        f = f if f[2] > 0 else -f
        o = A((0, -1.0, 0)) * q * .92 + f * q * .30
        clay.tube(part + "Glow", [(a + e * t + o * k) * m for t, k in ((.26, 1.06), (.50, 1.02), (.76, .84))], [(.035, .035)] * 3, (0, -1, 0), GLOW, n=4)
        y = A((0, 1.0, .1)) * q * 1.05
        clay.tube(part, [(c - y) * m, (c + y) * m], [(q * .82, q * .82)] * 2, (0, 0, 1), GOLD, cut=.45)
        clay.tube(part, [(c - y * 1.16) * m, (c - y * .8) * m], [(q * .42, q * .42)] * 2, (0, 0, 1), NAVY, cut=.45)


def wings(clay):
    for s, tag in ((1, "L"), (-1, "R")):
        m = A((s, 1, 1))
        arm(clay, "Wing" + tag, ((.70, -.32, 4.14), (1.95, .14, 5.42), (3.40, -.36, 6.56), (4.62, .02, 7.20)), (.40, 3), ((.10, .56, -.82), (.24, .56, -.79), (.46, .54, -.70), (.74, .50, -.44), (.95, .40, .02), (.76, .30, .58)),
            (1.40, 1.50, 1.70, 2.15, 2.90, 2.55), 10, .72, .36, .90, m)
        arm(clay, "Wing2" + tag, ((.72, .42, 3.52), (1.80, .80, 3.60), (2.85, .82, 3.30)), (.50, 2), ((.22, .60, -.77), (.52, .60, -.60), (.90, .42, -.20)), (1.15, 1.40, 2.05), 5, .60, .27, .62, m)


def legs(b, clay):
    for s, tag in ((1, "L"), (-1, "R")):
        L, hip = "Leg" + tag, A((.48 * s, .42, 2.72))
        knee, heel, foot = hip + (.14 * s, -.50, -.42), hip + (.16 * s, -.02, -.98), hip + (.18 * s, -.42, -1.66)
        W.thigh(clay, L, s, hip, knee, (.48, .40), MIST, ((.30, .42, .56, (WHITE,)),))
        W.shank(clay, L, s, (knee + (0, .06, .04), heel, foot + (0, .02, .20)), .165, GOLD)
        W.foot(clay, L, foot, GOLD, IRON, long=.86, w=.125, high=.26)


def tail(clay):
    for i in (2, -2, 1, -1, 0):
        x = i / 2
        d = X.unit((x * .62, 1, -.20 - .06 * abs(i)))
        p, w = A((x * .34, 1.62, 2.88 - .05 * abs(i))), A((-1.0, x * .62, 0))
        panel(clay, "Tail", p, d, w, 2.35 - .28 * abs(i), .62, -.05 * abs(i), A((1, 1, 1)))
    W.quill(clay, "Tail", (0, 1.34, 2.96), (0, 2.34, 2.80), (0, .1, 1), .52, (WHITE,), .20, shape=(.80, 1, .98, .80, .30))


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    wings(clay)
    legs(b, clay)
    tail(clay)


def gear(b, clay):
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .040)
    W.lit(b, f, sys.modules[__name__], LIGHT)
    # the heart: a blue reactor in a golden frame on a dark drum
    o = clay.hit("Body", HEART, FRONT) + FRONT * .46
    put("Body", X.rings(*X.turned(o, FRONT, [(-.20, .60), (.06, .60), (.10, .54), (.10, .30)], [A(NAVY[2]), A(NAVY[1]), A(NAVY[0])], 8)))
    set_, gem = X.jewel(o + FRONT * .12, FRONT, .36, LIGHT, "gold", 8)
    put("Body", set_)
    put("BodyGlow", gem)
    # shields on the flanks, gold with a navy field
    for s in (1, -1):
        for z, y, lean, k in ((4.36, -.52, -.30, .82), (3.62, -.10, -.55, 1.0)):
            n = X.unit((s, -.34, .06))
            q = clay.hit("Body", (0, y, z), n) + n * .03
            put("Body", X.plate(q + A((0, -.10, .40)) * k, n, (0, .25, -1), .32 * k, .84 * k, (NAVY[2], NAVY[1], GOLD[0]), .08, .22, ridge=False, rivets=True))
    # the record on its chain, the shackles
    X.shift(b, "Record", lambda mid, col: True, (0, -.12, .02))      # it hangs clear of the throat
    q = A((0, -1.78, 4.76))
    for s, tag in ((1, "L"), (-1, "R")):
        put("Record", X.chain([q + (.10 * s, 0, .34), q + (.34 * s, .16, .44), q + (.62 * s, .50, .46)], .26, .18, .038, "gold"))
        hip = A((.48 * s, .42, 2.72))
        heel, foot = hip + (.16 * s, -.02, -.98), hip + (.18 * s, -.42, -1.66)
        put("Leg" + tag, X.shackle(heel * .55 + foot * .45, heel - foot, .20, .26, "gold"))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
