"""DawnFalcon, version B: the falcon at the gate of the morning. The tallest of the birds, it stands like a statue: a breast like a shield, a small mask of gold in a high striped hood, the sun
over it. Its wings are no wings of feathers but the two leaves of a door: a beam of gold on top, six stiff boards of enamel down to the ground, a row of short ones over them.
Finely cut are only its things: the disc of the sun, the star on its breast, the bands of hood and belt, shoulder plates, greaves, the stones in the boards.
    python tools/art/turn.py tools/art/beasts_form/B/DawnFalcon.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _birds as W  # noqa: E402
import _blocks as K  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE = "DawnFalcon", "round", 1.0, 1.0, 5.0
RISE, FACE = .09, 6.6
CLOSE = [("LegL", 5.0, 12, 40), ("Body", 7.0, 10, 150), ("Body", 6.4, 4, 14), ("WingL", 7.6, 4, 10), ("Head", 6.4, 14, 150)]
POSE = {"WingL": (0, -10, 14), "WingR": (0, 10, -14), "LegL": (20, 0, 0), "LegR": (-16, 0, 0), "Head": (8, 0, 22), "Tail": (8, 0, 0), "Jaw": (-8, 0, 0)}
SHADE = .75
ROSE = K.fur((255, 188, 140), (252, 136, 100), (200, 80, 88), (138, 42, 74))
CORAL, FLAME, DUSK = ROSE(), ROSE(.50), ROSE(-.55)
CLOTH = K.fur((255, 253, 246), (250, 238, 224), (226, 192, 184), (172, 122, 134))
IVORY = CLOTH(.30)
PALE = ((255, 252, 244), (250, 238, 224), (222, 190, 180))
GOLD = ((255, 226, 116), (252, 192, 60), (206, 122, 34))
HONEY = ((255, 238, 160), (255, 214, 96), (222, 146, 46))
NIGHT = ((100, 74, 184), (66, 46, 140), (38, 24, 92))
VIOLET = ((142, 110, 232), (102, 72, 200), (62, 40, 140))
PEACH = ((255, 176, 132), (255, 138, 100), (208, 84, 76))
HORN = ((150, 112, 200), (100, 66, 146), (58, 34, 92))
PIT = ((48, 28, 84), (36, 20, 66), (22, 10, 44))
TONGUE = ((252, 128, 134), (232, 92, 106), (170, 50, 74))
LIGHT = (255, 224, 112)
GLOW = (LIGHT,) * 3
P, HEAD_K, TILT, HINGE, GAPE = A((0, -.80, 8.00)), 1.84, 4, A((0, -.36, -.18)), 17
LOOK, EYES, LID = X.unit((.66, -.75, .03)), A((.45, -.44, .14)), (.46, .33, NIGHT[1])
LEGS = {"L": (1, -.20), "R": (-1, .22)}
BEAM = F.curve([(1.05, .10, 6.55), (3.05, .50, 7.25), (5.40, .35, 7.35)], 40)
at = lambda t: A(BEAM[int(round(t * 40))])                                                                      # noqa: E731


def prepare(b, clay):
    W.start(b, clay, sys.modules[__name__], keep=("Sun", "SunGlow"))


def head(b, clay):
    f, j = b.head, b.jaw
    # the front of the head is one mask of gold; the cheek is ivory with the dark stripe that every falcon has
    K.skull(f, [CORAL, GOLD, GOLD, GOLD], rows=[(.56, -.36, .36, .42, .34, .14), (.20, -.40, .54, .54, .42, .17), (-.14, -.36, .57, .54, .42, .16), (-.44, -.29, .50, .45, .33, .13), (-.62, -.20, .42, .32, .24, .09)])
    K.cheeks(f, PALE, "beak", wide=1.06, high=1.12)
    W.path(f, ((.50, -.44, -.08), (.555, -.30, -.26), (.54, -.18, -.44)), (1, -.5, 0), .095, .045, (NIGHT,), slim=(1, .55))
    # the beak: a chisel, short and thick, violet from the notch on
    W.bill(f, ((-.46, .13, .32, .29), (-.78, .13, .29, .25), (-1.04, .07, .225, .185), (-1.27, -.07, .145, .125), (-1.39, -.27, .090, .085), (-1.33, -.55, .028, .028)), (GOLD, GOLD, HORN, HORN, HORN), hole=(A((.245, -.74, .24)), PIT))
    W.mouth(j, ((-.18, -.43, -.18, .30, .29, .08), (-.56, -.40, -.19, .24, .23, .07), (-.90, -.32, -.19, .15, .145, .04), (-1.12, -.26, -.20, .05, .05, .015)), GOLD, PIT, TONGUE)
    W.eye(f, sys.modules[__name__], GOLD, NIGHT, PIT, -14, 1.44)
    K.brow(f, HONEY, ((.05, -.74, .44), (.28, -.64, .50), (.60, -.32, .57), (.80, .14, .66)), .16, .10)
    # the hood: a high cap in one piece, seven strips of striped cloth that fall behind the head
    clay.tube("Head", [f.at(q) for q in ((0, .14, .28), (0, .14, .48), (0, .20, .66), (0, .26, .80))], [(1.02, 1.16), (1.05, 1.20), (.86, 1.02), (.42, .54)], (0, 1, 0), [NIGHT, GOLD, NIGHT], cut=.55)
    for i in (0, 6, 1, 5, 2, 4, 3):
        a = math.radians(-96 + 32 * i)
        d = A((math.sin(a), math.cos(a), 0))
        p = f.at((0, .16, .36)) + d * (.86, .98, 0)
        q = p + d * (.42, .40, 0) + A((0, 0, -1.95 + .35 * abs(i - 3) / 3))
        W.board(clay, "Head", p, q, d, (.42, .52), ((.18, GOLD), (.34, NIGHT), (.50, GOLD), (.66, NIGHT), (.82, GOLD), (1, NIGHT)), .09 + .01 * (i % 2), point=.90)
    clay.tube("Body", [(0, -.24, 6.92), (0, -.40, 7.44), (0, -.56, 7.90)], [(.96, .86), (.84, .78), (.78, .70)], (0, -1, .2), CORAL)
    m = f.at((0, .16, 1.66))                                # two stiff feathers that rise beside the sun
    W.board(clay, "Head", m + A((.62, .10, -1.35)), m + A((1.75, .30, .55)), (0, -1, .1), (.20, .36), ((.34, NIGHT), (.42, GOLD), (.74, PEACH), (.80, GOLD), (1, PALE)), .08, GOLD, .12, twin=True)


def body(b, clay):
    # upright, the breast vaulted like a shield, ivory before and coral behind
    W.trunk(clay, ((1.04, 3.28, .88, .78, .30, 118), (.60, 3.82, 1.18, 1.14, .34, 112), (.14, 4.48, 1.40, 1.48, .36, 106), (-.26, 5.16, 1.50, 1.68, .36, 99), (-.52, 5.84, 1.46, 1.64, .36, 93), (-.52, 6.48, 1.26, 1.34, .34, 88), (-.44, 7.04, 1.02, 1.02, .30, 92)),
            (IVORY, IVORY, CORAL, CORAL, CORAL, CORAL))
    clay.tube("Body", [(.72, .14, 7.10), (1.14, .06, 6.66), (1.24, .06, 6.02), (1.08, .14, 5.40)], [(.22, .14), (.50, .30), (.50, .30), (.22, .14)], (1, 0, 0), CORAL, twin=True)
    W.breast(clay, ((4.30, 3, .72), (4.96, 4, .70)), 1.24, ((IVORY, IVORY),), y0=-.4, splay=.45)
    for y, z, rx, rz, way, count, step, long in ((.66, 3.90, 1.18, 1.06, (0, .40, -.92), 5, 40, 1.35), (.10, 4.86, 1.48, 1.52, (0, .30, -.95), 6, 38, 1.50), (-.30, 5.90, 1.46, 1.52, (0, .20, -.98), 5, 40, 1.45)):
        W.row(clay, "Body", (0, y, z), rx, rz, W.half(count, step), long, (CORAL, FLAME), way)
    # the broad collar: three rounds of stiff plates, the lowest first
    for z, rx, ry, long, wide, n, cols in ((6.30, 1.34, 1.42, .74, .30, 9, (GOLD, NIGHT)), (6.68, 1.22, 1.24, .66, .28, 9, (PALE, PEACH)), (7.02, 1.06, 1.06, .56, .27, 7, (VIOLET, GOLD))):
        plates = []
        for g in W.half(n, 172 / n):
            a = math.radians(g)
            o = X.unit((math.sin(a) / rx, -math.cos(a) / ry, 0))
            p = A((math.sin(a) * rx, -.50 - math.cos(a) * ry, z))
            plates.append((*W.lay(clay, "Body", p, p - (0, 0, long), o, .09), o))
        for i, (p, q, o) in enumerate(plates):              # only now, so that every round lies on what is under it
            W.board(clay, "Body", p + o * .07, q + o * .05, o, (wide * .92, wide), ((1, cols[i % 2]),), .10 + .012 * (i % 2), point=.86)
    # the kilt: a cloth in front, a narrower one on each side
    W.board(clay, "Body", (0, -.86, 3.84), (0, -1.12, 1.55), (0, -1, .1), (.42, .62), ((.30, NIGHT), (.36, GOLD), (.62, PEACH), (.68, GOLD), (1, NIGHT)), .09, GOLD, .30)
    for s in (1, -1):
        W.board(clay, "Body", (.78 * s, -.52, 3.76), (1.00 * s, -.80, 2.20), (.3 * s, -1, .1), (.32, .42), ((.5, PALE), (.6, GOLD), (1, PEACH)), .08, GOLD, .30)
    for i in (2, -2, 1, -1, 0):                             # the tail: five boards to the ground
        p = A((.32 * i, 1.32 - .05 * abs(i), 3.20 - .05 * abs(i)))
        W.board(clay, "Tail", p, p + A((.26 * i, 1.30 - .12 * abs(i), -2.60 + .22 * abs(i))), (0, .9, .45), (.32, .44), ((.40, PEACH), (.46, GOLD), (.74, NIGHT), (.80, GOLD), (1, PALE)), .08, GOLD, .26)


def legs(b, clay):
    for tag, (s, dy) in LEGS.items():
        L, hip = "Leg" + tag, A((.74 * s, .42, 3.35))
        knee, heel, foot = hip + (.18 * s, -.52 + dy, -.92), hip + (.20 * s, .26 + dy, -1.98), hip + (.22 * s, -.14 + dy, -3.35)
        W.thigh(clay, L, s, hip, knee, (.90, .68), CORAL, ((.34, .74, 1.02, (CORAL, FLAME)),))
        W.shank(clay, L, s, (knee + (0, .10, .06), heel, foot + (0, 0, .34)), .29, GOLD)
        clay.lock(L, [heel + (0, .16, .02), heel + (0, .54, .10), heel + (0, .74, .42)], (0, -.5, 1), .15, .13, (HORN,), slim=(1, .60))
        W.foot(clay, L, foot, GOLD, HORN, long=1.34, w=.215, high=.42, hook=1.15)


def feather(t):
    """how the board at the place t of the beam hangs: the way it points, how long it is. As boards of one length they looked like a fence, now they fan out like the feathers of a wing"""
    a = math.radians(4 + 50 * t ** 1.5)
    return A((math.sin(a), -.06, -math.cos(a))), 3.3 + 2.0 * math.sin(math.pi * min(1, t * .74 + .04))


def wings(clay):
    """the L wing and its twin: boards of enamel under a beam of gold"""
    fore = A((.05, -1.0, 0))
    for i in range(6):
        t = (i + .5) / 6
        p = at(t) + (0, .085 * (i % 2), -.05)
        d, long = feather(t)
        q = p + d * long
        bands = ((.34, PEACH), (.40, GOLD), (.62, NIGHT), (.68, GOLD), (.90, PEACH), (1, PALE)) if i % 2 == 0 else ((.40, VIOLET), (.46, GOLD), (.72, PEACH), (.78, GOLD), (.90, VIOLET), (1, PALE))
        W.board(clay, "WingL", p, q, fore, (.46, .60), bands, .085 + .006 * i, GOLD, .20, twin=True)
        clay.add("WingLGlow", p * .44 + q * .56, (.115, .125, .115), (0, 45, 0), GLOW, twin=True, bev=0)          # a stone of light in it, seen from both sides
    for i in range(6):
        t = (i + .5) / 6
        p = at(t)
        for side in (1, -1):
            o, g, h = fore * side, .13 + .014 * (i % 2), .24 + .014 * (i % 2)
            W.board(clay, "WingL", p + o * g, p + o * g + feather(t)[0] * 1.80, o, (.44, .50), ((.55, PALE), (.64, GOLD), (1, FLAME)), .055, point=.55, twin=True)
            W.board(clay, "WingL", p + o * h, p + o * h + feather(t)[0] * .95, o, (.44, .47), ((1, NIGHT if i % 2 else VIOLET),), .055, point=.55, twin=True)
    clay.tube("WingL", [at(0) - (.10, 0, .02), at(.25), at(.5), at(.75), at(1) + (.06, 0, 0)], [(.42, .42), (.40, .40), (.48, .46), (.36, .36), (.26, .26)], (0, 0, 1), GOLD, twin=True)
    for q, long in enumerate((1.22, 1.02, .80)):            # the beam ends in a winged horn
        p = at(1) + (-.30 * q, .02, .05)
        W.quill(clay, "WingL", p, p + X.unit((1, .05, .95 - .42 * q)) * long, (0, -1, 0), .26, (GOLD, HONEY), .10, shape=(.80, 1, .86, .60, .12), twin=True)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    legs(b, clay)
    wings(clay)


def gear(b, clay):
    from beasts import _gear as G, _hair as H, _s16_dawn as D
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731

    def lit(part, glow, skin):
        solid, shine = G.split(skin, LIGHT)
        put(part, solid)
        if shine.q:
            put(glow, shine)
    K.spark(b, f.at(EYES), f.R @ LOOK, .050)
    W.lit(b, f, sys.modules[__name__], LIGHT)
    d, m, l = X.tones("gold")
    c = A(tuple(b.pet.parts["Sun"].pivot))                  # the star in the disc: eight points, for one with four looks like a cross
    X.drop(b, "Sun", lambda mid, col: abs(mid[1] - c[1]) > .1)
    b.put("Sun", F.bare([F.gem(c + (0, .27 * s, 0), (0, s, 0), 8, .74, .36, .10) for s in (1, -1)]).paint(lambda q, n: F.mix((226, 96, 74), (255, 190, 130), np.clip(.5 + .5 * n[:, 2], 0, 1))), studs=False)
    # the golden band of the hood with a star on the brow, ribs from the brow to the nape
    put("Head", W.band(f.at((0, .12, .40)), 1.12, 1.26, TILT, .30, "gold", "gold", .08))
    b.solid("Head", [F.gem(f.at((0, -.68, .58)), f.R @ A((0, -.75, .66)), 4, .52, .17, .22)], l)
    for u in (-.62, 0, .62):
        v = math.sqrt(1 - u * u)
        pts = [f.at((0, y0, z0)) + A((u * rx, k * v * ry, .05)) for y0, z0, rx, ry, k in ((.14, .46, 1.09, 1.24, -1), (.20, .66, .90, 1.06, -1), (.26, .81, .44, .56, -1), (.26, .81, .44, .56, 1), (.20, .66, .90, 1.06, 1), (.14, .46, 1.09, 1.28, 1))]
        b.solid("Head", [F.loft(pts, [(.09, .07)] * 6, 4, (0, .02, 1), 0)], m)
    # a sun of gold on the breast, the belt
    y = min(clay.hit("Body", (x, -.4, z), (0, -1, 0))[1] for x in (-.3, 0, .3) for z in (4.8, 5.1, 5.4)) - .18        # it hangs before the collar, near the place where its light starts
    lit("Body", "BodyGlow", G.place(H.join([D.rays((0, 0, 0), (0, -1, 0), .36, 8, .50, D.RAMP, .15, (1, .66), thick=.5), G.jewel(.40, None, G.GOLD, LIGHT, 8)]), (0, y, 5.10), (0, -1, -.05)))
    put("Body", W.band((0, .42, 3.92), 1.30, 1.28, 22, .36, (NIGHT[2], NIGHT[1], VIOLET[1]), "gold", .11, 14))
    # shoulder plates over the hinges, a flower stone in the middle of each beam, greaves
    for s, tag in ((1, "L"), (-1, "R")):
        k = A((s, 1, 1))
        lit("Body", "BodyGlow", G.place(G.pauldron(.92, G.GOLD, [(0, DUSK[2]), (1, PEACH[1])], lames=2, light=LIGHT), (1.46 * s, -.24, 6.76), (s, -.45, .35)))
        for side in (1, -1):
            set_, gem = X.jewel((at(.5) + (0, -.47 * side, .04)) * k, (0, -side, .1), .30, LIGHT, "gold", 5)
            put("Wing" + tag, set_)
            put("Wing" + tag + "Glow", gem)
        s_, dy = LEGS[tag]
        hip = A((.74 * s, .42, 3.35))
        heel, foot = hip + (.20 * s, .26 + dy, -1.98), hip + (.22 * s, -.14 + dy, -3.35)
        e = X.unit(heel - foot)
        o = X.unit(A((0, -1, 0)) + e * e[1])
        lit("Leg" + tag, "Leg" + tag + "Glow", G.place(G.greave(.66, G.GOLD, [(0, NIGHT[2]), (1, VIOLET[1])], light=LIGHT), heel * .52 + foot * .48 + o * .32, o, e))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
