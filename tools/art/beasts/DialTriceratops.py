"""DialTriceratops (Celestial): the sun beast of an old temple. Its frill is a sundial of ivory as wide as its back, with hour strokes of blue light, a gold
gnomon stands on its brow and throws its shadow over the hours, a small sun circles above it. Three ringed horns, blue light in every groove.
MOVE: it points its horns and scrapes with one foot (0 to 0.62 s), throws the head up (0.92 s), and the frill turns tooth by tooth, three times (0.98 to 1.34 s),
the shadow runs ahead of it; everything turns back, and it stamps (1.92 s).
EFFECT: at 1.0 s twelve long hour strokes, blue (70, 140, 255), run out over the ground round it, twinkles leave Dial; at 1.36 s gold sparks from Sun; dust when
it stamps. Written in src/client/Pets/Moves/S13.luau."""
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
from beast_facets import blob, both, hull, loft, stroke, window  # noqa: E402

A = np.array
MINT, PALE, MOSS, DARK = (84, 206, 148), (156, 244, 192), (22, 104, 92), (14, 34, 48)
IVORY, LIGHT, MOUTH = (250, 246, 230), (44, 118, 255), (120, 40, 80)
GOLD = [(0, (150, 88, 30)), (.5, (238, 176, 58)), (1, (255, 230, 140))]
BONE = [(0, (136, 116, 96)), (.4, (226, 210, 178)), (1, (255, 252, 240))]
HORN = [(0, (70, 92, 104)), (.35, (176, 184, 172)), (.7, (246, 238, 214)), (1, (255, 255, 250))]
ROYAL = [(0, (18, 40, 116)), (.5, (38, 84, 196)), (1, (120, 170, 255))]
hide = T.coat(PALE, MINT, MOSS)
ivory = lambda c, n: F.mix(A((186, 170, 140), float), A((255, 252, 238), float), np.clip(.55 + .5 * n[:, 2], 0, 1))      # noqa: E731


def leg(b, tag, hip, knee, hock, foot, r):
    up, low, claws = F.limb(hip, knee, hock, foot, r, (150, 200), w=1.40, l=1.35, h=.60, toes=3, claw=.55)
    s = 1 if hip[0] > 0 else -1
    look = (-s, 0, 0)
    h, k, w = (A(q, float) for q in (hip, knee, hock))
    up.paint(hide)
    for i in range(3):                                      # stripes that wrap the thigh
        up.mark(stroke(h * .8 + k * .2 + (0, 0, .30 - .42 * i), look, [(-1.0, .14), (-.2, .0), (.5, -.20)], (.26, .20, .02)), MOSS, False)
    b.leg(tag, hip, knee, up, low.paint(hide).mark(F.below(.66), MOSS, **F.ROUND))
    b.solid("Shin" + tag, claws, ivory)
    if tag[0] == "F":
        T.wear(b, "Leg" + tag, G.place(G.pauldron(.86, GOLD, ROYAL, 3, light=LIGHT), h * .86 + k * .14 + (s * r[0][0] * 1.02, -.10, .10), (s, -.30, .22)), LIGHT)
    m = k * (.42 if tag[0] == "F" else .60) + w * (.58 if tag[0] == "F" else .40)
    T.wear(b, "Shin" + tag, G.strap(low, m, w - k, .34, ROYAL, GOLD, .10, 10))
    p, o = G.spot(low, m, w - k, 180 if tag[0] == "F" else s * 90)
    T.wear(b, "Shin" + tag, G.place(G.jewel(.15, None, GOLD, LIGHT), p + o * .10, o), LIGHT)
    b.spot("Foot" + tag, (foot[0], foot[1] - .5, .1), "Shin" + tag)


def build():
    b = F.Beast("DialTriceratops", "Celestial", 8.0, 9.5)

    # ---- body: heavy shoulders, a high back
    b.part("Body", None, "part", "breathe", (0, .2, 3.2))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    body = F.skin([loft([(0, -2.35, 3.45), (0, -1.7, 3.42), (0, -.8, 3.40), (0, .3, 3.48), (0, 1.3, 3.50), (0, 2.1, 3.38), (0, 2.75, 3.20)],
                        [(1.05, .98), (1.42, 1.26, 1.24), (1.60, 1.38, 1.40), (1.62, 1.40, 1.40), (1.46, 1.26, 1.20), (1.08, .94, .86), (.62, .54)], 9, square=.88),
                   *both(blob((.98, -1.3, 3.45), (.66, .92, .92)), blob((.94, 1.45, 3.45), (.72, 1.05, .92)))], 360, .07, 2, True).paint(hide)
    look = (-1, 0, 0)
    for i, y in enumerate((-1.75, -1.0, 1.5, 2.15)):        # dark saddles that run down from the back
        body.mark([window((0, y, 4.1), look, [(-.26, 1.2), (.24, 1.2), (.16, -.1), (-.02, -.95 + .22 * (i % 2)), (-.20, -.1)])], MOSS, **F.ROUND)
    b.put("Body", body)
    b.solid("Body", F.scutes([(0, y, 3.4) for y in np.linspace(-2.3, 2.4, 8)], [.6, .8, .95, 1.0, .95, .85, .65, .4], [.95, 1.22, 1.34, 1.34, 1.24, 1.08, .86, .6], lambda i: (0, -.1, -1), .12), ivory)
    # a cloth of honour with a gold hem, a girth with stones, tassels
    T.wear(b, "Body", G.cloth(body, [(0, -.72, 3.45), (0, 1.02, 3.45)], 88, ROYAL, GOLD, lift=.15, stripe=IVORY))
    T.wear(b, "Body", G.strap(body, (0, .15, 3.45), (0, 1, 0), .30, G.LEATHER, GOLD, .24))
    for s in (1, -1):
        for a, q in ((44, .24), (74, .17)):
            p, o = G.spot(body, (0, .15, 3.45), (0, 1, 0), s * a)
            T.wear(b, "Body", G.place(G.jewel(q, None, GOLD, LIGHT), p + o * .27, o), LIGHT)
        for y in (-.60, .90):
            p, o = G.spot(body, (0, y, 3.45), (0, 1, 0), s * 90)
            T.wear(b, "Body", G.place(G.tassel(.55, ROYAL, GOLD), p + o * .20))
    T.wear(b, "Body", T.disc((0, .15, 4.96), (0, 0, 1), .58, .10, GOLD, 14))
    T.wear(b, "Body", G.crystals((0, .15, 5.02), (0, .12, 1), 1.15, [(0, (20, 50, 150)), (.6, LIGHT), (1, (206, 230, 255))], 6, 44, bed=GOLD, light=LIGHT, wide=.17), LIGHT)
    T.wear(b, "Body", G.crest(body, [(0, 1.15, 4.9), (0, 1.9, 4.4), (0, 2.7, 3.8)], 4, .95, BONE, "blade", (1, .7, .85), .42, .6, (1.0, .9, .6), thick=.4))

    front, hind = ((.62, .80), .50, .42), ((.68, .96), .52, .42)
    leg(b, "FL", (1.14, -1.40, 2.95), (1.42, -1.62, 1.72), (1.38, -2.20, .92), (1.40, -2.50), front)
    leg(b, "FR", (-1.14, -1.40, 2.95), (-1.42, -1.10, 1.72), (-1.38, -1.24, .92), (-1.40, -1.44), front)
    leg(b, "HL", (1.06, 1.60, 3.05), (1.34, 1.18, 1.82), (1.30, 2.00, 1.02), (1.32, 1.80), hind)
    leg(b, "HR", (-1.06, 1.60, 3.05), (-1.34, 1.42, 1.82), (-1.30, 2.40, 1.02), (-1.32, 2.24), hind)

    # ---- head
    P = E.Frame((0, -2.62, 3.72), 1.92, (10, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(P.at((0, .22, 0))))
    neck = loft([P.at((0, .62, -.02)), P.at((0, .20, -.02)), P.at((0, -.1, 0))], [(.95, .90), (.92, .88), (.70, .66)], 8)
    skull = hull([(.38, .40, .52), (.40, -.40, .52), (.56, .06, .26), (.56, -.46, .08), (.50, .35, -.30), (.46, -.52, -.24)], True)
    snout = hull([(.30, -.40, .46), (.22, -.98, .30), (.30, -1.06, .06), (.28, -1.02, -.18), (.42, -.52, -.24), (.14, -.90, .40)], True)
    cheek = hull([(.42, -.58, -.06), (.70, -.20, .02), (.88, .20, -.20), (.66, -.10, -.50), (.40, -.40, -.30)])
    boss = hull([(.10, -.52, .44), (.18, -.80, .36), (.56, -.50, .46), (.66, -.06, .60), (.60, -.34, .28), (.18, -.76, .24), (.34, -.06, .66)])
    head = F.skin(P(skull, snout, *both(cheek, boss)) + [neck], 420, .055, 1, True).paint(hide)
    E.maw(head, P, (0, 0, -1), MOUTH, .55)
    head.mark(stroke(P.at((.6, -.3, .1)), P.to((-.95, .3, 0)), [(-.50, .40), (-.16, .06), (-.10, -.40)], (.05, .24, .04), deep=1.0), MOSS)
    E.eyes(b, head, P, (.45, -.58, .14), (-.62, .76, -.12), DARK, LIGHT, MOSS, 1.02)
    b.put("Head", head)
    # the three horns: grown rings, blue light between them
    for path, r, n, two in (([(.42, -.34, .56), (.62, -.80, .98), (.72, -1.48, 1.12), (.66, -2.10, 1.50)], .22, 5, True), ([(0, -.92, .36), (0, -1.12, .66), (0, -1.10, 1.04)], .17, 3, False)):
        g = G.horn([P.at(q) for q in path], r * P.k, HORN, n, keel=.34, socket=PALE, light=LIGHT, upto=.62)
        T.wear(b, "Head", g, LIGHT)
        if two:
            T.wear(b, "Head", H.mirror(g), LIGHT)
    for s, m in ((1, lambda q: q), (-1, H.mirror)):         # horns of the cheeks, scales behind the eye
        T.wear(b, "Head", m(G.horn([P.at(q) for q in ((.80, .12, -.22), (1.10, .16, -.40), (1.24, .10, -.70))], .15 * P.k, HORN, 0, keel=.4, socket=PALE)))
    b.solid("Head", P(hull([(.24, -.92, .30), (.33, -.98, .02), (.10, -1.36, .20), (.16, -1.34, -.06), (.32, -.96, -.20), (.04, -1.56, -.02), (.05, -1.52, -.40)], True)), ivory)
    b.solid("Head", P(*both(hull([(.13, -1.10, .26), (.22, -1.04, .20), (.14, -1.24, .16), (.21, -1.20, .08), (.12, -1.12, .12)]))), DARK)
    b.part("HeadFace", "Head", "face")
    b.solid("HeadFace", P(*E.row((.32, -.90, -.18), (.46, -.50, -.24), 4, (.20, .16), .065)), (255, 250, 236))
    hinge = (0, -.20, -.26)
    b.part("Jaw", "Head", "part", "snap", tuple(P.at(hinge)))
    J = P.open(hinge, 25)
    jaw = F.skin(J(hull([(.44, -.10, -.24), (.40, -.18, -.58), (.28, -.96, -.26), (.22, -.90, -.54), (.42, -.5, -.30)], True)), 110, .05, 1, True).paint(hide)
    E.maw(jaw, P, E.tongue_way(25), MOUTH, .8, 9, 9)
    b.put("Jaw", jaw)
    b.solid("Jaw", J(hull([(.27, -.84, -.27), (.23, -.82, -.58), (.17, -1.20, -.24), (.05, -1.34, -.06), (.08, -1.12, -.56)], True)), ivory)
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", J(loft([(0, -.18, -.22), (0, -.56, -.19), (0, -.90, -.24)], [(.24, .07), (.20, .08), (.09, .04)], 6)), (236, 104, 140))

    # ---- the frill: a sundial. d = where it looks, u = its twelve
    d, u = T.unit(P.to((0, -1, .52))), T.unit(P.to((0, .52, 1)))
    c, R = P.at((0, .30, .74)), 2.20
    b.part("Frill", "Head", "part", "twitch", tuple(c))
    b.part("FrillGlow", "Frill", "glow", glow=LIGHT)
    fr = lambda s: T.wear(b, "Frill", s, LIGHT)                                     # noqa: E731
    dish = F.skin([loft([c - d * .42, c - d * .20, c + d * .06], [.70, R * .96, R], 18, u)], 260, .06, 1, True).paint(hide)
    for i in range(11):                                     # its back: dark rays between bones that hold it
        a = math.radians(-150 + 30 * i)
        o = np.cross(d, u) * math.sin(a) + u * math.cos(a)
        dish.mark([window(c + o * R * .62, d, [(-.12, -.70), (.12, -.70), (.26, .85), (-.26, .85)], up=o, deep=2)], MOSS, False, least=.05)
        a -= math.radians(15)
        o = np.cross(d, u) * math.sin(a) + u * math.cos(a)
        T.wear(b, "Frill", G.fin(c - d * .30 + o * .55, o + d * .16, np.cross(o, d), R * .74, .17, BONE, "leaf", .7))
    b.put("Frill", dish)
    fr(T.disc(c + d * .10, d, R * .86, .09, [(0, (170, 150, 120)), (.55, (238, 228, 200)), (1, IVORY)], 18, up=u))
    fr(T.ring(c + d * .14, d, R * .90, .12, .14, GOLD, 18, up=u))
    fr(T.ring(c + d * .18, d, R * .50, .06, .08, GOLD, 16, up=u))
    fr(T.strokes(c + d * .14, d, R * .56, R * .80, 12, .085, LIGHT, .12, up=u))
    x = np.cross(d, u)
    for i in range(15):                                     # the bones of its rim: large, small, middle
        a = math.radians(-126 + 18 * i)
        o = x * math.sin(a) + u * math.cos(a)
        ln = (.95, .58, .74)[i % 3] if i != 7 else 1.15
        if i == 7:
            fr(G.fin(c + o * R * .92, o, x, ln, .42, GOLD, "scale", .40))
        else:
            fr(G.fin(c + o * R * .92, o + d * .12, np.cross(o, d) * (1 if a > 0 else -1), ln, .36, BONE, "blade" if i % 3 == 0 else "scale", .40))
    # the gnomon on its brow and the shadow it throws
    g = [c + d * q + u * v for q, v in ((.10, -.70), (.10, 1.12), (1.42, .96), (1.05, .30))]
    fr(F.bare([hull([p + x * e * k for p, k in zip(g, (.15, .15, .04, .10)) for e in (-1, 1)])]).paint(lambda c_, n: F.mix(T.ink(GOLD, .35), T.ink(GOLD, 1), np.clip(.5 + .6 * n[:, 2], 0, 1))))
    fr(G.place(G.jewel(.20, None, GOLD, LIGHT), c + d * 1.44 + u * .98, d))
    b.part("Shadow", "Frill", "part", "twitch", tuple(c))
    a = math.radians(-52)
    o = x * math.sin(a) + u * math.cos(a)
    T.wear(b, "Shadow", T.hand(c + d * .20, o, np.cross(o, d), R * .80, .20, [(0, (20, 34, 86)), (1, (36, 60, 140))], "spade", .22))
    # a small sun that circles over it
    top = c + u * (R + .55)
    b.part("Sun", "Head", "part", "orbit", (c[0], c[1], top[2]))
    q = A((1.55, c[1] - .55, top[2] - .10))
    T.wear(b, "Sun", G.place(G.halo(.36, GOLD, 8, light=None), q, (0, -1, 0)))
    b.part("SunGlow", "Sun", "glow", glow=(255, 226, 120))
    b.solid("SunGlow", [blob(q, (.27, .27, .27))], (255, 226, 120))

    # ---- tail
    b.part("Tail", "Body", "part", "swish", (0, 2.55, 3.22))
    line = F.curve([(0, 2.35, 3.25), (.05, 3.3, 2.95), (.30, 4.2, 2.62), (.70, 5.0, 2.75)], 8)
    r = np.linspace(.66, .12, 9)
    tail = F.skin([loft(line, [(q_, q_ * 1.05) for q_ in r], 8)], 170, .055).paint(hide)
    for i, y in enumerate((3.0, 3.6, 4.2, 4.7)):
        tail.mark([window((0, y, 3.4), look, [(-.16, .8), (.16, .8), (.02, -.45)])], MOSS, **F.ROUND)
    b.put("Tail", tail)
    T.wear(b, "Tail", G.crest(tail, line[1:] + (0, 0, .5), 6, .85, BONE, "blade", (1, .66, .84), .42, .7, (1.0, .9, .7), thick=.4))
    T.wear(b, "Tail", G.neck_rings(tail, [line[4], line[5]], 1, .22, GOLD, .10))

    b.spot("Dial", c + d * .4, "Frill")
    b.spot("Sun", q, "Sun")
    b.spot("Mouth", P.at((0, -1.3, -.3)), "Head")
    return b
