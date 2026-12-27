"""ClockworkCuckoo (Divine): a roc that is a cuckoo clock come to life. Its breast stands open and shows the wheels at work before a warm light, its wings are the
hands of a hundred clocks, a carved gable rises behind its head, pine cone weights hang from its hips and a pendulum swings between its legs.
MOVE: it shuts its wings and ducks (0 to 0.3 s), throws them open and strikes the hour: three calls at 0.5, 0.86 and 1.22 s, the head shot forward out
of the gable, the beak wide open, the wheels jump a tooth each time and the pendulum swings; then it settles (to 2.3 s).
EFFECT: at each call an upright ring of twelve hour strokes without digits, pale gold (255, 236, 170), flies out of Breast, each wider than the last; with the
third small brass cogs (224, 160, 70) spring out of Gable and fall. Written in src/client/Pets/Moves/S13.luau."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _hair as H  # noqa: E402
import _s13_time as T  # noqa: E402
import _s7_face as E  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, hull, loft, window  # noqa: E402

A = np.array
TEAL, SKY, DEEP = (44, 168, 182), (112, 222, 224), (16, 78, 100)
IVORY, DARK, LIGHT = (250, 244, 230), (30, 34, 52), (255, 236, 170)
WOOD = [(0, (74, 40, 30)), (.5, (140, 82, 48)), (1, (206, 140, 84))]
PLUME = [(0, (14, 66, 88)), (.45, (36, 150, 170)), (.80, (96, 214, 218)), (1, (250, 244, 230))]
SLATE = [(0, (16, 70, 92)), (.5, (40, 156, 172)), (1, (130, 230, 228))]
hide = T.coat(SKY, TEAL, DEEP)


def wing(b, tag, side):
    """a bent arm of brass and teal plates with a wheel in each joint; from it blades, and over them the hands of clocks"""
    name = "Wing" + tag
    b.part(name, "Body", "part", "flap", tuple(side_point(side, (1.10, .25, 5.55))))
    m = (lambda s: s) if side > 0 else H.mirror
    pose = lambda s: F.Skin([(q - joint) @ F.turn((0, 0, -20)).T + joint for q in s.q], list(s.c))     # noqa: E731  the wing reaches a little forward
    joint = A((1.0, .30, 5.5))
    put = lambda s: T.wear(b, name, m(pose(s)), LIGHT)                              # noqa: E731
    root, elbow, wrist, tip = A((.95, .30, 5.45)), A((2.45, .62, 5.75)), A((3.25, .40, 7.05)), A((3.55, .30, 7.65))
    arm = F.skin([loft([root, root * .5 + elbow * .5, elbow], [.40, .44, .34], 7, (0, 1, 0)), loft([elbow, elbow * .5 + wrist * .5, wrist, tip], [.34, .32, .30, .16], 7, (0, 1, 0))], 150, .05, 1).paint(hide)
    b.put(name, m(pose(arm)))
    line = [tip, wrist, elbow, root + (.35, .10, -.20)]
    turned = (86, 48, -38, -72)
    lengths = (3.10, 3.35, 2.75, 1.75)
    for i, t in enumerate(np.linspace(0, 3, 13)):
        j = min(int(t), 2)
        p = line[j] * (1 - t + j) + line[j + 1] * (t - j)
        a, ln = math.radians(np.interp(t, range(4), turned)), np.interp(t, range(4), lengths)
        way, back = A((math.cos(a), .22, math.sin(a))), A((math.sin(a), 0, -math.cos(a)))
        if i % 2 == 0:
            put(G.fin(p + (0, .20 - .012 * i, 0), way, back, ln * .92, .44, PLUME, "blade", .16))
        else:
            put(T.hand(p + (0, .02 - .012 * i, 0), way, back, ln * (1.04 if i % 4 == 1 else .94), .36, T.BRASS if i % 4 == 1 else T.IVORY, "spade", .30))
        if i % 2 == 0:                                      # short coverts over the roots
            put(G.fin(p + (0, -.16 - .010 * i, 0) - way * .20, way, back, ln * .40, .40, SLATE, "leaf", .20))
    for p, r, n in ((elbow, .52, 8), (wrist, .44, 8)):
        put(T.cog(p + (0, -.42, 0), (0, -1, 0), r, n, .10, T.BRASS, 0))
        put(G.place(G.stone(.13, LIGHT), p + (0, -.60, 0)))
    put(G.place(G.pauldron(.78, T.BRASS, SLATE, 3), root + (.30, -.10, .28), (.62, -.62, .42)))
    b.spot(name, side_point(side, (5.0, -1.0, 9.2)), name)


def side_point(side, p):
    return A(p, float) * (side, 1, 1)


def build():
    b = F.Beast("ClockworkCuckoo", "Divine", 8.0, 8.5)

    # ---- body: a shell that stands open in front
    b.part("Body", None, "part", "breathe", (0, .2, 4.2))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    shell = F.skin([
        loft([(0, .95, 3.05), (0, .80, 3.7), (0, .62, 4.6), (0, .48, 5.5), (0, .10, 6.1)], [(.70, .52), (1.16, .60), (1.34, .62), (1.12, .58), (.72, .58)], 8, (0, -1, 0)),
        *both(loft([(.74, -.10, 3.10), (1.08, -.22, 3.8), (1.20, -.28, 4.6), (1.00, -.20, 5.4), (.62, -.20, 5.9)], [(.26, .52), (.28, .80), (.28, .86), (.30, .66), (.36, .50)], 8, (0, -1, 0))),
        hull([(.80, .8, 2.95), (.86, -.70, 3.05), (.96, -1.00, 3.42), (.98, .6, 3.60), (.50, -.9, 2.70), (.45, .9, 2.55)], True),
        hull([(.92, .5, 5.45), (.90, -.80, 5.50), (.70, -.98, 5.72), (.62, .5, 6.30), (.52, -.75, 6.25)], True)], 460, .055, 2, True).paint(hide)
    b.put("Body", shell)
    b.solid("Body", [hull([(.90, .12, 3.5), (.98, .12, 5.5), (.90, -.10, 3.5), (.98, -.10, 5.5)], True)], DARK)                     # the back wall of the works
    b.put("BodyGlow", T.disc((0, -.22, 4.55), (0, -1, 0), .84, .10, LIGHT, 14), studs=False)
    # a frame round the opening, and hour strokes on it
    T.wear(b, "Body", T.ring((0, -1.02, 4.55), (0, -1, .0), 1.00, .17, .16, T.BRASS, 20), LIGHT)
    T.wear(b, "Body", T.strokes((0, -1.12, 4.55), (0, -1, 0), .90, 1.10, 12, .055, DARK, .10), LIGHT)
    # the wheels: they tick, each the other way than its neighbour
    for name, at, r, n, y, way in (("WheelL", (.30, 4.80), .60, 9, -.62, 0), ("WheelR", (-.36, 4.18), .50, 8, -.62, 9), ("Wheel2R", (-.42, 5.02), .34, 7, -.80, 0), ("Wheel2L", (.46, 4.02), .30, 7, -.80, 12)):
        b.part(name, "Body", "part", "twitch", (at[0], y, at[1]))
        T.wear(b, name, T.cog((at[0], y, at[1]), (0, -1, 0), r, n, .09, T.BRASS if "2" not in name else T.IVORY, .46 if r > .45 else 0, turn=way))
        if r > .45:
            for k in range(3):                              # spokes and a hub
                a = math.radians(120 * k + way)
                d = A((math.sin(a), 0, math.cos(a)))
                T.wear(b, name, T.hand(A((at[0], y, at[1])), d, np.cross(d, (0, 1, 0)), r * .56, .085, T.BRASS, "leaf", .7))
            T.wear(b, name, G.place(G.stone(.12, T.BRASS[2][1]), (at[0], y - .10, at[1])))
    # brass: a collar of plates at the throat, a keel below, rivets, a belt
    T.wear(b, "Body", G.place(G.plaque([(-.80, .26), (-.36, .40), (.36, .40), (.80, .26), (.46, -.22), (0, -.36), (-.46, -.22)], T.BRASS, SLATE, .08, .12, .10, .04, .30), (0, -1.00, 5.86), (0, -1, .35)))
    T.wear(b, "Body", G.place(G.plaque([(-.66, .22), (.66, .22), (.42, -.30), (0, -.62), (-.42, -.30)], T.BRASS, SLATE, .08, .12, .12, .04, .35), (0, -1.02, 3.18), (0, -1, -.35)))
    T.wear(b, "Body", G.strap(shell, (0, .1, 3.32), (0, 0, 1), .26, T.BRASS, None, .10, 14))
    for z in (4.0, 4.75, 5.4):                              # plates like slates down the back
        w = {4.0: 1.0, 4.75: 1.12, 5.4: .92}[z]
        for x in (-.62, 0, .62):
            p, o = G.spot(shell, (0, .4, z), (0, 0, 1), math.degrees(math.atan2(x * w, 1.0)))
            T.wear(b, "Body", G.place(G.plaque([(-.34, .30), (.34, .30), (.38, -.12), (0, -.46), (-.38, -.12)], T.BRASS, SLATE, .055, .08, .08, .03, .1), p + o * .04 + (0, 0, .05 * abs(x)), o))

    for z, w in ((3.95, .34), (4.62, .37), (5.25, .32)):    # and on its flanks, a rivet between them
        for s in (1, -1):
            p, o = G.spot(shell, (0, .2, z), (0, 0, 1), s * 94)
            T.wear(b, "Body", G.place(G.plaque([(-w, .28), (w, .28), (w * 1.1, -.10), (0, -.42), (-w * 1.1, -.10)], T.BRASS, SLATE, .055, .08, .08, .03, .1), p + o * .02, o))
            T.wear(b, "Body", G.place(G.rivet(.06, T.BRASS), p + o * .13, o))

    # ---- the gable behind its head, with a carved comb and leaves
    b.part("Gable", "Body", "part", "follow", (0, .5, 6.3))
    roof, peak = [], A((0, .62, 9.35))
    for s in (1, -1):
        d = A((1.95 * s, 0, -1.55))
        u = T.unit(np.cross(d, (0, s, 0)))
        for k, (o, wide, deep, ramp_) in enumerate(((.0, .30, .44, WOOD), (.17, .10, .52, T.BRASS))):
            ln = 1.18 - .02 * k
            q = lambda t, h, y: peak + d * t * ln + u * h + (0, y, 0)               # noqa: E731,B023
            roof.append(G.solid([[q(t, o - wide / 2, -deep), q(t, o + wide / 2, -deep), q(t, o + wide / 2, deep), q(t, o - wide / 2, deep)] for t in (-.01 * k, .5, 1)], lambda i, k_: G.ink(ramp_, (.15, .75, .4, .3)[k_ % 4], 1.0)))       # noqa: B023
        for i in range(4):                                  # a hem of carved drops below the roof
            p = peak + d * (.20 + .26 * i) - u * .12 + (0, -.44, 0)
            roof.append(G.fin(p, -u + d * .10, d, .42 - .04 * (i % 2), .20, T.IVORY, "scale", .30))
        for j, y in enumerate((-.30, .02, .34)):             # shingles on the roof, the lowest row first
            for i in range(4):
                t = 1.02 - .27 * i - (.12 if j % 2 else 0)
                roof.append(G.fin(peak + d * (t - .22) + u * (.25 + .01 * (3 - i)) + (0, y, 0), d + u * .10, (0, 1, 0), .74, .21, SLATE, "scale", .22))
        e = peak + d * 1.18
        roof.append(G.fin(e + (0, -.2, 0), d + u * 1.6, u, .80, .22, WOOD, "plate", .4))        # its ends curl up
    post = [G.solid([[(x * s + .14 * e * 1, .55 + y, z) for e, y in ((-1, -.14), (1, -.14), (1, .14), (-1, .14))] for x, z in ((.55, 5.7), (.95, 8.35))], lambda i, k: G.ink(WOOD, .3 + .15 * k)) for s in (1, -1)]
    roof += post
    T.wear(b, "Gable", H.join(roof))
    T.wear(b, "Gable", T.cog((0, .02, 8.80), (0, -1, 0), .46, 9, .10, T.BRASS, .0))
    T.wear(b, "Gable", G.place(G.stone(.17, LIGHT), (0, -.16, 8.80)), LIGHT)
    T.wear(b, "Gable", T.hand((0, .62, 9.40), (0, 0, 1), (1, 0, 0), .95, .26, T.BRASS, "spade", .5))

    # ---- legs of brass with teal thighs
    for tag, s, y in (("L", 1, -.30), ("R", -1, .22)):
        hip = A((.72 * s, .12, 3.05))
        knee, heel, foot = hip + (.26 * s, -.42 + y, -.78), hip + (.28 * s, .42 + y, -1.62), (1.02 * s, -.10 + y)
        up, low = T.birdleg(b, tag, hip, knee, heel, foot, ((.52, .66), .36, .24, .20), hide, T.coat((255, 226, 140), (220, 156, 66), (126, 72, 34)), T.IVORY, 2.0, .24)
        T.wear(b, "Leg" + tag, G.place(G.pauldron(.52, T.BRASS, SLATE, 2), hip * .70 + knee * .30 + (.42 * s, -.16, .05), (s, -.45, .15)))
        T.wear(b, "Shin" + tag, T.cog(knee + (.34 * s, 0, 0), (s, 0, 0), .34, 7, .09, T.BRASS, 0))
        T.wear(b, "Shin" + tag, G.strap(low, heel * .35 + A((*foot, .3)) * .65, heel - A((*foot, .3)), .22, SLATE, T.BRASS, .08, 10))

    # ---- the pendulum between its legs, the weights at its hips
    b.part("Pendulum", "Body", "part", "wave", (0, .30, 2.75))
    T.wear(b, "Pendulum", G.solid([[(x * .06, .30 + y * .06, z) for x, y in ((-1, 0), (0, -1), (1, 0), (0, 1))] for z in (2.85, 1.35)], lambda i, k: G.ink(T.BRASS, .8 - .2 * (k % 2))))
    T.wear(b, "Pendulum", T.disc((0, .30, 1.10), (0, -1, 0), .48, .11, T.BRASS, 14))
    T.wear(b, "Pendulum", H.join([T.ring((0, .22, 1.10), (0, -1, 0), .40, .06, .09, T.IVORY, 14), G.place(G.stone(.19, LIGHT), (0, .19, 1.10))]), LIGHT)
    b.part("Weights", "Body", "part", "bob", (0, .4, 3.0))
    for s, z in ((1, 1.62), (-1, 2.12)):
        p = A((1.42 * s, .62, 3.30))
        T.wear(b, "Weights", G.chain([p, p + (.02 * s, 0, -.5 * (3.30 - z)), (p[0] + .02 * s, p[1], z)], .38, T.BRASS))
        T.wear(b, "Weights", G.place(T.pine(.72, WOOD), (p[0] + .02 * s, p[1], z + .02)))
        T.wear(b, "Body", G.thorn((1.05 * s, .60, 3.36), (s, .02, .25), .52, .10, T.BRASS))

    # ---- head: a hooked beak of brass under brows like blades
    P = E.Frame((0, -.62, 6.72), 1.42, (4, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(P.at((0, .20, -.2))))
    neck = loft([P.at((0, .34, -.62)), P.at((0, .22, -.22)), P.at((0, .06, .10))], [(.46, .50), (.50, .52), (.42, .42)], 8, (0, -1, 0))
    skull = hull([(.34, .52, .40), (.40, -.34, .50), (.54, .05, .12), (.52, -.42, .02), (.40, .46, -.34), (.36, -.48, -.28)], True)
    brow = hull([(.07, -.58, .40), (.12, -.94, .34), (.56, -.52, .58), (.78, .16, .82), (.62, -.28, .36), (.12, -.84, .22), (.30, -.08, .58)])
    head = F.skin(P(skull, *both(brow)) + [neck], 300, .045, 1, True).paint(hide)
    E.eyes(b, head, P, (.45, -.42, .16), (-.70, .70, -.10), DARK, LIGHT, DEEP, 1.10)
    b.put("Head", head)
    metal = lambda c, n: F.mix(T.ink(T.BRASS, .30), T.ink(T.BRASS, 1), np.clip(.45 + .55 * n[:, 2], 0, 1))      # noqa: E731
    b.solid("Head", P(hull([(.25, -.42, .26), (.11, -.62, .38), (.30, -.46, -.12), (.13, -1.20, .30), (.21, -1.14, -.06), (.06, -1.44, .16), (.08, -1.46, -.08)], True)), metal)
    b.solid("Head", P(F.horn([(0, -1.24, .12), (0, -1.56, .04), (0, -1.66, -.30), (0, -1.56, -.58)], .19, 6, 4, up=(1, 0, 0), full=.55)), lambda c, n: F.mix((120, 96, 84), IVORY, np.clip(.55 + .5 * n[:, 2], 0, 1)))
    b.solid("Head", P(*both(hull([(.17, -.84, .27), (.23, -.80, .20), (.19, -.98, .19), (.22, -.96, .12), (.12, -.90, .18)]))), DARK)
    for x in (.24, .22):
        b.solid("Head", P(*both(F.horn([(x, -.62 - (.24 - x) * 14, -.08), (x, -.64 - (.24 - x) * 14, -.24)], .07, 4, 1, up=(0, 1, 0), full=0))), IVORY)
    hinge = (0, -.34, -.18)
    b.part("Jaw", "Head", "part", "snap", tuple(P.at(hinge)))
    J = P.open(hinge, 27)
    b.solid("Jaw", J(hull([(.30, -.32, -.16), (.24, -.38, -.40), (.17, -1.12, -.18), (.06, -1.32, -.15), (.10, -1.0, -.38)], True)), lambda c, n: np.where((n[:, 2] > .55)[:, None], A((150, 44, 40), float), metal(c, n)))
    b.part("JawGlow", "Jaw", "glow", glow=LIGHT)
    b.solid("JawGlow", J(hull([(.13, -.40, -.13), (.12, -.86, -.13), (0, -1.06, -.13), (0, -.7, -.05)], True)), LIGHT)
    # cheeks: a wheel over each ear; on the crown a crest of three clock hands and slates down the neck
    for s, m in ((1, lambda q: q), (-1, H.mirror)):
        T.wear(b, "Head", m(H.join([T.cog(P.at((.56, .14, .0)), (1, -.1, .1), .34, 8, .10, T.BRASS, 0), G.place(G.stone(.12, LIGHT), P.at((.66, .13, .0)), (1, -.1, .1))])), LIGHT)
    for x, ln, up in ((0, 1.30, .80), (.24, 1.08, .56), (-.24, 1.08, .56)):
        T.wear(b, "Head", T.hand(P.at((x, .16, .42 - abs(x) * .3)), (x * 1.3, 1, up), (x, -up, 1), ln * 1.1, .24, T.IVORY if x else T.BRASS, "spade", .34))
    lines = [[P.at((-.36, .48, z)), P.at((.36, .48, z))] for z in (-.42, -.14, .14)]
    b.put("Head", G.scales(head, lines, (0, .2, -1), .46, 4, SLATE), studs=False)

    # ---- tail: long hands over teal blades
    b.part("Tail", "Body", "part", "swish", (0, 1.15, 3.35))
    for i in range(7):
        q = i - 3
        a = math.radians(q * 17)
        way, back = A((math.sin(a), .92 * math.cos(a), -.34)), A((math.cos(a), -math.sin(a), 0))
        ln = 2.75 - .16 * abs(q)
        s = G.fin((q * .10, 1.10, 3.45 - .05 * abs(q)), way, back, ln, .36, PLUME, "blade", .18) if i % 2 == 0 else T.hand((q * .10, 1.10, 3.58 - .05 * abs(q)), way, back, ln * 1.08, .32, T.BRASS, "spade", .34)
        T.wear(b, "Tail", s)
    T.wear(b, "Tail", G.fin((0, .85, 3.80), (0, .9, -.30), (1, 0, 0), 1.25, .52, SLATE, "scale", .30))

    wing(b, "L", 1)
    wing(b, "R", -1)
    b.spot("Mouth", P.at((0, -1.2, -.3)), "Head")
    b.spot("Breast", (0, -1.2, 4.55), "Body")
    b.spot("Gable", (0, .1, 8.8), "Gable")
    return b
