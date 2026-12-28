"""BygoneDodo, version B: the bird that died out came back and wears its own fossil as armour. A terror bird as heavy as a bull, a beak like a headsman's axe under a mask of old bone,
ribs and vertebrae over slate-blue feathers, a bone crest with amber light in its cracks, one foot raised to stamp. Finely cut are only its things: the shells on its hips, the
hourglass on its brass ring, the band with a maker's plate on one leg, the bones and amber that turn round its crest.
    python tools/art/turn.py tools/art/beasts_form/B/BygoneDodo.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _blocks as K  # noqa: E402
import _raptors as W  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "BygoneDodo", "slit", 1.0, 1.05, 4.2, .12
FACE = 6.6
CLOSE = [("ShinL", 5.0, 12, 40), ("Body", 7.0, 8, 60), ("Body", 7.0, 20, 150)]
POSE = {"WingL": (0, -30, 0), "WingR": (0, 30, 0), "LegL": (20, 0, 0), "ShinL": (-14, 0, 0), "LegR": (-16, 0, 0), "Head": (8, 0, 18), "Tail": (12, 0, 0), "Jaw": (-8, 0, 0)}
SHADE = .75
BLUE = K.fur((170, 198, 240), (98, 130, 194), (58, 80, 144), (36, 48, 100))
IVORY = K.fur((255, 252, 238), (232, 230, 226), (180, 184, 206), (124, 130, 168))
BONE = K.fur((255, 250, 232), (238, 220, 186), (194, 166, 126), (136, 108, 82))
SLATE, PALE, NIGHT = BLUE(), BLUE(.6), BLUE(-.5)
BREAST, HEM = IVORY(-.1), IVORY(.5)
MASK, BRIGHT, OLD = BONE(), BONE(.45), BONE(-.5)
HORNY = ((255, 236, 186), (244, 212, 152), (196, 152, 100))
WORN, HOOK = ((206, 166, 124), (168, 128, 94), (118, 84, 66)), ((132, 104, 98), (92, 70, 70), (58, 42, 46))
SHANK = (((190, 128, 70), (164, 104, 58), (118, 70, 44)), ((236, 184, 104), (212, 150, 78), (158, 100, 56)), ((255, 220, 146), (248, 196, 116), (200, 142, 76)))
CLAW = ((160, 140, 132), (112, 92, 92), (68, 52, 60))
PIT, MOUTH, TONGUE = ((44, 36, 56), (30, 26, 44), (20, 16, 32)), ((152, 56, 76), (128, 40, 60), (90, 26, 44)), ((236, 116, 132), (222, 92, 110), (170, 60, 80))
LIGHT = (255, 206, 90)
GLOW = (LIGHT,) * 3
P, HEAD_K, TILT = A((0, -2.35, 6.12)), 1.95, 9
LOOK, EYES = X.unit((.66, -.74, .06)), A((.44, -.42, .14))
TRUNK = [(2.52, 4.55, .58, .52), (1.95, 4.44, 1.08, .96), (1.10, 4.26, 1.52, 1.28), (.10, 4.16, 1.70, 1.42), (-.90, 4.32, 1.56, 1.36), (-1.66, 4.84, 1.18, 1.10), (-2.06, 5.52, .90, .88)]
LEGS = (("L", 1, (1.02, .55, 3.55), (1.38, -.45, 2.55), (1.34, .62, 1.42), (1.38, -.05), 0), ("R", -1, (-1.02, .55, 3.55), (-1.34, -.80, 2.92), (-1.30, -.20, 1.80), (-1.30, -1.05), .75))
COMB = ((0, -.02, .86, .22, 1), (.22, .08, .78, .19, .62), (.40, .18, .60, .15, .30))


def prepare(b, clay):
    W.start(b, clay, P, HEAD_K, TILT, (0, -.30, -.22), 24, EYES, LOOK, .50, .29, NIGHT[1], keep=("Glass", "GlassGlow", "Crown", "CrownGlow"))
    b.wing = W.lay_wing((1.35, -.95, 5.0), 2.5, fold=.52, lift=16, pitch=34, size=0, sweep_=14)
    _, b.fan = K.laid(lambda H: H.fan((0, 2.20, 4.60), (0, 1, -.10), 1.7, 5, [(0, (0, 0, 0)), (1, (0, 0, 0))], 90))


def head(b, clay):
    f, j = b.head, b.jaw
    # blue feathers behind, in front the mask of its own skull: brow, cheeks and the root of the axe are old bone
    K.skull(f, SLATE, "beak", high=.96)
    K.cheeks(f, MASK, "beak")
    clay.tube("Head", [f.at((0, .02, -.05)), f.at((0, .20, -.34)), f.at((0, .30, -.66))], [(.50 * HEAD_K, .48 * HEAD_K), (.48 * HEAD_K, .46 * HEAD_K), (.46 * HEAD_K, .46 * HEAD_K)], (0, -1, .2), SLATE)
    W.beak(f, [(-.40, .13, .33, .30), (-.76, .24, .285, .345), (-1.12, .24, .235, .335), (-1.42, .10, .180, .275), (-1.70, -.16, .125, .190), (-1.88, -.46, .065, .100), (-1.90, -.78, .014, .018)],
           [HORNY, HORNY, HORNY, WORN, HOOK, HOOK], cut=.30, holes=(-.96, .34, .10, .040, PIT))
    W.teeth(clay, f, "Head", [(.27, -.56, -.08), (.23, -.84, -.06), (.17, -1.16, -.05)], 5, BONE(.5), .085, 0, start_=.06)
    W.beak(j, [(-.16, -.38, .33, .18), (-.62, -.38, .275, .175), (-1.00, -.32, .190, .115), (-1.32, -.25, .02, .02)], [HORNY, HORNY, WORN])
    j.add((0, -.56, -.205), (.200, .36, .02), tone=MOUTH, bev=0)
    j.add((0, -.60, -.180), (.115, .30, .03), (-4, 0, 0), TONGUE, bev=0)
    W.eye(clay, f, EYES, LOOK, MASK, NIGHT, PIT, None, 1.36)
    K.brow(f, BRIGHT, ((.07, -.78, .42), (.26, -.64, .50), (.56, -.30, .58), (.80, .14, .76)), .150, .100)
    # the crest: blades of bone, amber light in their cracks
    for x, y, long, wide, up in COMB:
        p, d = A((x, y, .42 - x * .25)), X.unit((x * 1.5, .62, up))
        W.plume(clay, "Head", f.at(p), f.at(p + d * long), f.R @ A((0, 1, -.4)), wide * HEAD_K, (OLD, MASK, BRIGHT), .16, full=.45, tip=.12, root=.8, twin=x > 0)
        clay.bar("HeadGlow", f.at(p), f.at(p + d * long), f.R @ A((0, 1, -.4)), .075, .185, GLOW, cut=(.30, .74), twin=x > 0)      # a little thicker than the blade
    W.hackle(clay, "Head", f.at((0, .16, -.10)), (.94, .92), (0, 40, 80, -40, -80), 1.30, .46, (SLATE, PALE), .28)


def body(b, clay):
    W.trunk(clay, TRUNK, (BREAST, BREAST, SLATE, SLATE, SLATE, SLATE))
    W.rows(clay, TRUNK, (1, 2, 3, 4), 11, (0, 122), 1.75, ((NIGHT, SLATE, PALE),), tip=.55, thick=.06)
    W.breast(clay, ((3.62, 3), (4.18, 4), (4.74, 5), (5.28, 4)), .66, ((BREAST, HEM),), long=1.04)
    # the fossil: ribs that close round the flanks, vertebrae with blades along the back
    for i, y in enumerate((-1.0, -.35, .32, .98)):
        pts = []
        for a in (6, 38, 72, 104, 130, 146 - 6 * i):
            g = math.radians(a)
            o = A((math.sin(g), 0, math.cos(g)))
            pts.append(clay.hit("Body", (0, y - (a / 150) ** 2 * .30, 4.25), o) + o * .08)
        clay.tube("Body", pts, [(q, q * .72) for q in (.20, .19, .18, .165, .13, .05)], (0, 1, 0), [BRIGHT, MASK, MASK, MASK, OLD], twin=True)
    spine = F.curve([(0, -1.50, 5.86), (0, -.7, 5.66), (0, .3, 5.48), (0, 1.3, 5.40), (0, 2.1, 5.16)], 6)
    clay.tube("Body", [p - (0, 0, .06) for p in spine], [(.24, .16)] * 7, (0, 0, 1), MASK)
    for i, p in enumerate(spine):
        q = (.78, 1, .84, 1, .84, .96, .66)[i] * .95
        W.plume(clay, "Body", p - (0, .10, .08), p + (0, .42 * q, .92 * q), (1, 0, 0), .24 * q, (MASK, BRIGHT), .11, full=.30, tip=.30, root=.95)
    # curled plumes over a fan
    W.fan(clay, b.fan, (NIGHT, PALE), (SLATE, SLATE))
    for x, long, lean in ((0, 2.2, 1.35), (.50, 1.95, 1.05), (1.00, 1.55, .62)):
        p = A((x * .5, 2.24, 4.80 - x * .3))
        d = X.unit((x * .9, .75, lean))
        clay.tube("Tail", [p, p + d * long * .38 + (0, -.10, 0), p + d * long * .72 + (0, -.10, .10), p + d * long + (0, .16, .06), p + d * long * 1.02 + (0, .52, -.22)], [(.14, .07), (.27, .08), (.34, .08), (.30, .07), (.08, .04)],
                  (0, -1, .4), [SLATE, BREAST, HEM, HEM], twin=x > 0, n=4)      # it curls over at its end
    for tag, s, hip, knee, heel, foot, lift in LEGS:
        W.bird_leg(clay, tag, hip, knee, heel, foot, (SLATE, SLATE, PALE), SHANK, CLAW, s=1.36, long=1.48, w=.25, high=.50, shank=.27, fall=.62, lift=lift)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    W.wing(clay, b.wing, (SLATE, PALE), (SLATE,), (PALE,), (NIGHT,), SLATE, .8, count=(7, 6, 5, 5))
    w = b.wing[0]["wrist"]
    for x, z in ((.0, .10), (.16, -.06), (-.14, .20)):      # a hand of bone claws
        p = w + (x, -.05, z)
        W.spike(clay, "WingL", [p + (-.04, .10, 0), p + (.22, -.42, .16), p + (.26, -.78, -.10)], .13, (MASK, BRIGHT), (1, 0, 0), None, True)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G, _s13_time as T
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .055)
    for s in (1, -1):                                       # a coiled shell on each hip
        o = X.unit((math.sin(math.radians(62)) * s, 0, math.cos(math.radians(62))))
        p = clay.hit("Body", (0, 1.65, 4.3), o)
        put("Body", T.ammonite(p + o * .14, o, .62, T.STONE, roll=-40 * s))
        put("BodyGlow", *[q for q in G.split(G.place(G.stone(.13, LIGHT), p + o * .28, o), LIGHT) if q.q])
    bronze, gold = X.tones("bronze"), X.tones("gold")
    band = [gold[0], gold[2], bronze[1], gold[2], gold[0], gold[0]]
    rims = ((0, -.05), (0, .13), (.24, .10), (.76, .10), (1, .13), (1, -.05))
    n = f.R @ A((0, -1.0, 0))                               # the brass ring round its neck, the hourglass hangs from it
    put("Head", K.sleeve(f.at((0, .24, -.36)), f.at((0, .28, -.52)), n, .47 * HEAD_K, .46 * HEAD_K, band, rims, .42))
    heel, foot = A(LEGS[0][4]), A((*LEGS[0][5], .4))        # the ring by which it was once kept
    a, z = heel * .72 + foot * .28, heel * .36 + foot * .64
    put("ShinL", K.sleeve(a, z, (0, -1, .2), .30, .30, band, rims), X.plate((a * .85 + z * .15) + (0, -.46, .06), (0, -1, 0), (0, .1, -1), .24, .46, "gold", .07, .18))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
