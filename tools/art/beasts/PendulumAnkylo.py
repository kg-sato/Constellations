"""PendulumAnkylo (Celestial): a living fortress of brass and dark teal hide. The bones in its back have become the wheels of a clock, the great one in the middle
turns for ever, blades stand out of its flanks, and its tail ends in a gridiron pendulum: a disc as large as its head, with crescents that cut.
MOVE: it digs in its feet and lowers its head (0 to 0.34 s), swings the great pendulum over its back to the other side (0.8 s) and back again (1.2 s), slow
at the ends and fast in the middle, the body leans against it, the great wheel turns there and back; it settles (to 2.5 s).
EFFECT: teal hour strokes (64, 224, 200) leave Disc on the way and stand as an upright ring at both ends of the swing, the second one larger with brass sparks
(255, 236, 170), a ring of dust at its feet; its lights flare from Wheel outwards. Written in src/client/Pets/Moves/S13.luau."""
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
from beast_facets import blob, both, hull, loft  # noqa: E402

A = np.array
TEAL, SEA, DEEP = (20, 112, 124), (62, 176, 172), (10, 48, 70)
SAND, DARK, LIGHT, MOUTH = (240, 206, 150), (14, 26, 40), (64, 224, 200), (120, 34, 60)
BRASS = [(0, (96, 50, 30)), (.5, (206, 138, 62)), (1, (255, 218, 134))]
BLADE = [(0, (110, 58, 32)), (.45, (210, 140, 62)), (.85, (255, 220, 140)), (1, (255, 246, 214))]
SLATE = [(0, (10, 50, 72)), (.5, (24, 122, 132)), (1, (110, 214, 200))]
hide = T.coat(SEA, TEAL, DEEP)
brass = lambda c, n: F.mix(A((150, 88, 42), float), A((255, 220, 134), float), np.clip(.42 + .58 * n[:, 2], 0, 1))         # noqa: E731


def leg(b, tag, hip, knee, hock, foot, r):
    up, low, claws = F.limb(hip, knee, hock, foot, r, (150, 200), w=1.55, l=1.50, h=.52, toes=4, claw=.95)
    s = 1 if hip[0] > 0 else -1
    b.leg(tag, hip, knee, up.paint(hide), low.paint(hide).mark(F.below(.60), DEEP, **F.ROUND))
    b.solid("Shin" + tag, claws, lambda c, n: F.mix(SAND, (255, 250, 232), np.clip(n[:, 2], 0, 1)))
    h, k, w = (A(q, float) for q in (hip, knee, hock))
    T.wear(b, "Leg" + tag, G.place(G.pauldron(r[0][1] * .98, BRASS, SLATE, 2), h * .55 + k * .45 + (s * r[0][0] * .92, -.05, .08), (s, -.20, .25)))
    if tag[0] == "F":
        T.wear(b, "Shin" + tag, G.strap(low, k * .38 + w * .62, w - k, .30, BRASS, None, .10, 10, round_=True))
        T.wear(b, "Shin" + tag, T.cog(k + (s * r[1] * .95, 0, 0), (s, -.15, 0), .36, 7, .10, BRASS, 0))
    b.spot("Foot" + tag, (foot[0], foot[1] - .5, .1), "Shin" + tag)


def build():
    b = F.Beast("PendulumAnkylo", "Celestial", 8.0, 9.5)

    # ---- body: wide and low, highest over the hips
    b.part("Body", None, "part", "breathe", (0, .2, 2.7))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    spine = [(0, -2.75, 2.75), (0, -2.1, 2.72), (0, -1.2, 2.78), (0, 0, 2.86), (0, 1.2, 2.95), (0, 2.2, 2.92), (0, 3.0, 2.78)]
    body = F.skin([loft(spine, [(.90, .74), (1.52, 1.0), (2.02, 1.22, 1.16), (2.22, 1.36, 1.24), (2.10, 1.34, 1.16), (1.52, 1.06, .94), (.80, .66)], 10, square=.88),
                   *both(blob((1.35, -1.5, 2.75), (.80, .95, .72)), blob((1.32, 1.7, 2.8), (.84, 1.05, .80)))], 270, .075, 2, True).paint(hide)
    b.put("Body", body)
    b.solid("Body", F.scutes([(0, y, 2.75) for y in np.linspace(-2.6, 2.6, 8)], [.8, 1.1, 1.3, 1.3, 1.25, 1.1, .8, .5], [.70, 1.0, 1.15, 1.18, 1.12, 1.0, .8, .6], lambda i: (0, -.05, -1), .10), lambda c, n: F.mix((150, 116, 82), SAND, np.clip(.8 + n[:, 2], 0, 1)))

    # ---- its back: wheels in rows, large, middle, small; the great one turns
    rows = ((0, ((-2.05, .62, 8), (2.05, .66, 8), (2.90, .42, 7))), (41, ((-1.66, .56, 6), (-.42, .66, 7), (.98, .70, 7))))
    for angle, wheels in rows:
        for y, r, n in wheels:
            for s in ((1, -1) if angle else (1,)):
                p, o = G.spot(body, (0, y, 2.8), (0, 1, 0), s * angle, .5)
                T.wear(b, "Body", T.cog(p + o * .06, o, r, n, .13, BRASS, 0, turn=12 * y))
                T.wear(b, "Body", G.place(G.stone(r * .28, LIGHT, 4), p + o * .24, o), LIGHT)
    # the seat of the great wheel: a dark drum with a light under it
    top = A((0, 0, 4.24))
    T.wear(b, "Body", T.disc(top - (0, 0, .08), (0, 0, 1), 1.12, .14, SLATE, 16))
    T.wear(b, "Body", T.ring(top + (0, 0, .04), (0, 0, 1), .80, .20, .10, LIGHT, 12), LIGHT)
    b.part("Wheel", "Body", "part", "spin", tuple(top))
    T.wear(b, "Wheel", T.cog(top + (0, 0, .26), (0, 0, 1), 1.22, 12, .13, BRASS, .56))
    for k in range(5):                                      # five spokes: four in a ring would be a sign that must not appear
        d = A((math.sin(k * math.pi * .4), math.cos(k * math.pi * .4), 0))
        T.wear(b, "Wheel", T.hand(top + (0, 0, .28), d, (-d[1], d[0], 0), .84, .15, BRASS, "leaf", .5))
    T.wear(b, "Wheel", T.cog(top + (0, 0, .46), (0, 0, 1), .46, 8, .12, BRASS, 0))
    T.wear(b, "Wheel", G.crystals(top + (0, 0, .52), (0, 0, 1), .95, [(0, (10, 90, 96)), (.6, LIGHT), (1, (214, 255, 246))], 4, 40, light=LIGHT, wide=.20), LIGHT)
    # plates below the wheels, then the blades of the flank: large, middle, small
    for y in (-1.2, 0, 1.2):
        for s in (1, -1):
            p, o = G.spot(body, (0, y, 2.8), (0, 1, 0), s * 68, .5)
            T.wear(b, "Body", G.place(G.plaque([(-.54, .28), (.54, .28), (.58, -.10), (0, -.42), (-.58, -.10)], BRASS, SLATE, .07, .11, .14, .04, .08), p + o * .02, o))
    for i, (y, long) in enumerate(((-2.05, 1.05), (-1.20, 1.65), (-.30, 1.15), (.50, 1.75), (1.35, 1.20), (2.15, 1.45))):
        for s in (1, -1):
            p, o = G.spot(body, (0, min(y, 2.6), 2.8), (0, 1, 0), s * 90, .4)
            way = A((s, .10 + .16 * (y + .5), .12))
            T.wear(b, "Body", G.fin(p - o * .22, way, (0, 1, 0), long, .36 + .10 * long, BLADE, "plate" if i % 2 else "blade", .34))
    for s in (1, -1):                                       # chains of a clock between the blades
        T.wear(b, "Body", G.chain([(2.52 * s, -1.20, 2.72), (2.66 * s, -.35, 1.96), (2.50 * s, .50, 2.72)], .42, BRASS))
    # two half rings of the neck, as ankylosaurs wear them
    for y, r in ((-2.42, .50), (-1.62, .0)):
        if r:
            T.wear(b, "Body", G.strap(body, (0, y, 2.72), (0, 1, 0), .46, SLATE, BRASS, .12, 12))
            for a in (-66, -24, 24, 66):
                p, o = G.spot(body, (0, y, 2.72), (0, 1, 0), a)
                T.wear(b, "Body", G.fin(p + o * .04, o + A((0, .35, 0)), (0, 1, 0), .62 if abs(a) > 30 else .50, .24, BLADE, "blade", .5))

    front, hind = ((.62, .74), .50, .44), ((.66, .84), .52, .44)
    leg(b, "FL", (1.62, -1.55, 2.35), (2.02, -1.55, 1.36), (1.94, -2.00, .72), (1.98, -2.26), front)
    leg(b, "FR", (-1.62, -1.55, 2.35), (-2.02, -1.20, 1.36), (-1.94, -1.36, .72), (-1.98, -1.58), front)
    leg(b, "HL", (1.50, 1.75, 2.45), (1.86, 1.40, 1.42), (1.80, 1.98, .78), (1.84, 1.78), hind)
    leg(b, "HR", (-1.50, 1.75, 2.45), (-1.86, 1.62, 1.42), (-1.80, 2.32, .78), (-1.84, 2.16), hind)

    # ---- head: a wedge with horns at its corners, a beak like bolt cutters
    P = E.Frame((0, -3.02, 2.92), 1.62, (4, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(P.at((0, .28, -.1))))
    neck = loft([P.at((0, .62, -.10)), P.at((0, .20, -.06)), P.at((0, -.1, 0))], [(.78, .66), (.80, .66), (.70, .56)], 8)
    skull = hull([(.40, .42, .52), (.44, -.42, .52), (.78, .16, .34), (.72, -.46, .12), (.74, .22, -.12), (.52, -.50, -.26), (.50, .30, -.40)], True)
    snout = hull([(.40, -.40, .44), (.30, -.98, .34), (.40, -1.05, .08), (.38, -1.02, -.16), (.52, -.50, -.22)], True)
    cheek = hull([(.52, -.62, -.02), (.84, -.16, .10), (.92, .18, -.10), (.74, -.14, -.40), (.46, -.45, -.26)])
    head = F.skin(P(skull, snout, *both(cheek)) + [neck], 380, .05, 1, True).paint(hide)
    E.maw(head, P, (0, 0, -1), MOUTH, .55)
    E.eyes(b, head, P, (.52, -.56, .22), (-.62, .76, -.16), DARK, LIGHT, DEEP, 1.02)
    b.put("Head", head)
    # brow plates of brass over the eyes, bone plates on the forehead
    for s, m in ((1, lambda q: q), (-1, H.mirror)):
        b.put("Head", m(F.bare(P(hull([(.10, -.62, .50), (.20, -1.00, .42), (.66, -.62, .54), (.92, -.06, .66), (.80, -.36, .36), (.20, -.92, .30), (.42, -.10, .72), (.12, -.20, .64)]))).paint(brass)), studs=False)
        for path, w, n in (([(.66, .20, .40), (1.02, .56, .66), (1.16, 1.10, .84), (1.06, 1.52, 1.16)], .23, 3), ([(.76, .16, -.06), (1.22, .36, -.14), (1.52, .80, .0)], .19, 2), ([(.60, -.10, .62), (.80, .06, .92), (.80, .34, 1.14)], .11, 0)):
            T.wear(b, "Head", m(G.horn([P.at(q) for q in path], w * P.k, BLADE, n, keel=.4, socket=TEAL)))
    T.wear(b, "Head", G.place(T.cog((0, 0, 0), (0, -1, 0), .34, 8, .10, BRASS, 0), P.at((0, -.46, .60)), P.to((0, -.55, 1)), P.to((0, 1, .5))))
    T.wear(b, "Head", G.place(G.stone(.15, LIGHT), P.at((0, -.54, .72)), P.to((0, -.55, 1))), LIGHT)
    lines = [[P.at((-.30, y, .58)), P.at((.30, y, .58))] for y in (.42, .18, -.06)]
    b.put("Head", G.scales(head, lines, P.to((0, -1, .1)), .50, 3, BLADE), studs=False)
    b.solid("Head", P(hull([(.34, -.90, .34), (.44, -.96, .02), (.20, -1.36, .22), (.26, -1.34, -.08), (.40, -.98, -.22), (.08, -1.50, .10), (.09, -1.50, -.26)], True)), brass)
    b.solid("Head", P(*both(hull([(.17, -1.12, .28), (.27, -1.08, .22), (.19, -1.26, .18), (.27, -1.22, .12), (.18, -1.14, .14)]))), DARK)
    b.part("HeadFace", "Head", "face")
    b.solid("HeadFace", P(*E.row((.44, -.94, -.18), (.54, -.52, -.24), 4, (.26, .20), .075)), (255, 248, 230))
    hinge = (0, -.18, -.24)
    b.part("Jaw", "Head", "part", "snap", tuple(P.at(hinge)))
    J = P.open(hinge, 24)
    jaw = F.skin(J(hull([(.54, -.08, -.22), (.50, -.16, -.54), (.38, -1.0, -.26), (.30, -.94, -.56), (.54, -.5, -.28)], True)), 120, .045, 1, True).paint(hide)
    E.maw(jaw, P, E.tongue_way(24), MOUTH, .8, 9, 9)
    b.put("Jaw", jaw)
    b.solid("Jaw", J(hull([(.36, -.86, -.26), (.32, -.84, -.60), (.24, -1.24, -.24), (.08, -1.34, -.10), (.12, -1.16, -.58)], True)), brass)
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", J(*E.row((.40, -.86, -.28), (.48, -.46, -.26), 4, (.24, .18), .07, 1), loft([(0, -.16, -.20), (0, -.56, -.17), (0, -.92, -.22)], [(.30, .07), (.26, .08), (.12, .04)], 6)), lambda c, n: np.where((abs(c[:, 0]) < .30 * P.k)[:, None], A((232, 100, 120), float), A((255, 248, 230), float)))
    T.wear(b, "Head", G.place(G.earring(.62, BRASS, light=LIGHT), P.at((0, -1.44, -.06)), P.to((0, -1, 0))), LIGHT)

    # ---- tail: two parts of muscle under brass rings, then the gridiron and the disc
    line = F.curve([(0, 2.6, 2.90), (.35, 3.9, 2.62), (1.45, 5.20, 2.85), (2.65, 5.55, 4.00), (3.05, 5.25, 5.35)], 12)
    r = np.linspace(.84, .30, 13)
    b.part("Tail", "Body", "part", "swish", (0, 2.75, 2.86))
    b.part("Tail2", "Tail", "part", "swish", tuple(line[6]))
    b.put("Tail", F.skin([loft(line[:7], [(q * 1.1, q * .92) for q in r[:7]], 8)], 150, .06).paint(hide))
    b.put("Tail2", F.skin([blob(line[6], (r[6] * .98,) * 3), loft(line[6:], [(q, q) for q in r[6:]], 8)], 130, .05).paint(hide))
    for i in range(1, 12):
        p, t, side = F.along(line, i)
        up = np.cross(side, t)
        up = up if up[2] > -.2 else -up
        part = "Tail" if i < 6 else "Tail2"
        for e in (1, -1) if i < 9 else ():
            T.wear(b, part, G.fin(p + side * e * r[i] * .82, side * e + t * .45, t, (.92, .62, .76)[i % 3] * (1.15 - .05 * i), .30 - .010 * i, BLADE, "blade", .4))
        if i < 9:
            T.wear(b, part, G.fin(p + up * r[i] * .55, up * .75 + t, side, r[i] * 1.6, r[i] * .74, BRASS, "scale", .34))
    e, t = line[-1], T.unit(line[-1] - line[-2])
    u = T.unit(A((.30, -.20, 1.0)))                         # the way of the rods
    face = T.unit(A((.30, -1.0, -.05)) - u * (A((.30, -1.0, -.05)) @ u))
    x = np.cross(face, u)
    T.wear(b, "Tail2", T.cog(e - u * .06, u, .56, 9, .20, BRASS, 0, up=face))
    long = 1.15
    for q in (-.34, -.12, .12, .34):
        c = e + x * q
        T.wear(b, "Tail2", G.solid([[c + u * h + x * a * .055 + face * d * .055 for a, d in ((-1, 0), (0, -1), (1, 0), (0, 1))] for h in (.05, long + .3)], lambda i, k: G.ink(BRASS if abs(q) < .2 else T.IVORY, .85 - .2 * (k % 2))))           # noqa: B023
    for h in (.42, .82):
        c = e + u * h
        T.wear(b, "Tail2", G.solid([[c + x * a * .48 + u * d * .07 + face * f * .12 for d, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for a in (-1, 1)], lambda i, k: G.ink(BRASS, .5 + .15 * k)))
    m, big = e + u * (long + 1.18), 1.12
    b.part("Tail2Glow", "Tail2", "glow", glow=LIGHT)
    T.wear(b, "Tail2", T.disc(m, face, big, .24, BRASS, 16, up=u))
    for side in (1, -1):
        T.wear(b, "Tail2", T.ring(m + face * .20 * side, face, big * .84, .10, .13, T.IVORY, 14, up=u))
        T.wear(b, "Tail2", T.strokes(m + face * .20 * side, face * side, big * .50, big * .72, 12, .06, LIGHT, .10, up=u), LIGHT)
        T.wear(b, "Tail2", T.cog(m + face * .24 * side, face * side, big * .40, 8, .10, BRASS, 0, up=u) if side > 0 else T.disc(m + face * .24 * side, face * side, big * .34, .10, BRASS, 8, up=u))
        T.wear(b, "Tail2", G.place(G.stone(.18, LIGHT), m + face * .42 * side, face * side, u), LIGHT)
        for a, ln in ((1, 1.75), (-1, 1.75)):               # crescents to both sides and a point above
            if side > 0:
                T.wear(b, "Tail2", G.fin(m + x * a * big * .84 - u * .62, u + x * a * .30, x * -a, ln, .52, BLADE, "crescent", .30))
    T.wear(b, "Tail2", T.hand(m + u * big * .90, u, x, .95, .26, BRASS, "leaf", .6))

    b.spot("Disc", m, "Tail2")
    b.spot("Wheel", top + (0, 0, .5), "Wheel")
    b.spot("Mouth", P.at((0, -1.2, -.3)), "Head")
    return b
