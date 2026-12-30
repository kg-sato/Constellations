"""BubblePuffer, version B "all blocks": a living sea mine from few closed pieces. One round trunk with horns in every direction whose tips glow, a face that is all brow, beak and
underjaw, webbed fans. Things: the riveted iron band with rims of gold, six-sided bosses in rows, the broken chain, a sea star and barnacles, bubbles that circle it.
    python tools/art/turn.py tools/art/beasts_form/B/BubblePuffer.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _swimmers as W  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "BubblePuffer", "round", 1.0, 1.0, 3.3, .08
FACE = 7.4
CLOSE = [("Body", 7.4, 10, 90), ("FinL", 4.6, 14, 30), ("Tail", 5.0, 10, 70), ("Jaw", 6.4, 0, 20), ("Body", 9.0, 40, 150)]
POSE = {"Head": (6, 0, 8), "Jaw": (-14, 0, 0), "FinL": (0, 24, 0), "FinR": (0, 20, 0), "Tail": (0, 0, 24)}
SHADE = .75
SKIN = K.fur((184, 252, 238), (66, 212, 204), (28, 134, 168), (22, 72, 132))
MINT, AQUA, DEEP, SEA = SKIN(.50), SKIN(), SKIN(-.42), SKIN(-.95)
PALE = K.fur((252, 253, 250), (234, 240, 248), (176, 194, 226), (120, 130, 190))
WHITE, UNDER = PALE(.12), PALE(-.25)
HORN = K.fur((236, 236, 252), (170, 166, 232), (94, 76, 172), (52, 36, 116))
HORN_, ROOT = HORN(.25), HORN(-.55)
NIGHT = ((66, 50, 142), (46, 33, 110), (30, 20, 78))
BONE = ((255, 255, 252), (246, 248, 250), (196, 206, 228))
GUM = ((244, 112, 172), (226, 84, 150), (156, 46, 104))
MAW = ((96, 32, 112), (70, 20, 84), (44, 12, 56))
PIT = ((40, 28, 96), (28, 20, 74), (18, 12, 50))
GLOW = (118, 62, 255)
SHINE = (GLOW,) * 3
C = A((0, 0, 3.3))
P, HEAD_K, TILT, HINGE, GAPE = C, 1.0, 0, A((0, -.45, -.55)), 28
LOOK, EYES = X.unit((.52, -.85, .05)), A((1.20, -2.02, .58))
SKULL = [(-.06, -.36, 2.24, 2.24, 1.20, .64), (-.80, -.38, 2.12, 2.14, 1.10, .60), (-1.40, -.38, 1.76, 1.84, .90, .48), (-1.95, -.36, 1.28, 1.40, .74, .34), (-2.32, -.34, .92, 1.02, .56, .22), (-2.54, -.30, .64, .66, .38, .12)]
UPPER = [(2.02, -.86, -.44), (1.66, -1.66, -.44), (1.18, -2.28, -.42), (.76, -2.58, -.42)]
LOWER = [(1.98, -.90, -.56), (1.72, -1.72, -.56), (1.24, -2.36, -.56), (.84, -2.70, -.56)]
TRUNK = W.Hull([C + (0, y, 0) for y in (-1.05, -.4, .4, 1.1, 1.7, 2.2, 2.5)], [(r * 1.04, r * .98, r * .94) for r in (1.86, 2.22, 2.30, 2.06, 1.56, .92, .52)], 1.0)
SPIKES = [((0, .70, 1), 2.0), ((.78, .72, .74), 1.75), ((1, .60, .06), 1.55), ((.42, -.30, 1), 1.35), ((.85, -.24, .52), 1.20), ((.60, 1.5, .85), 1.45), ((.80, 1.35, -.16), 1.15), ((0, 1.9, .95), 1.15), ((.72, .25, -.70), 1.05),
          ((.30, 1.0, -.95), .90)]


def prepare(b, clay):
    W.start(b, clay, P, HEAD_K, TILT, HINGE, GAPE, EYES, LOOK, DEEP[1], .60, .34, keep=("Chain", "Bubbles"))
    X.drop(b, "Chain", lambda mid, col: -.5 < mid[2] < 1.08)         # round links take the place of the old chain


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, W.jawed(AQUA, MAW, rows=5, top=MINT, tip=0), rows=SKULL)
    W.lips(f, WHITE, GUM, [(-2.74, (.0, .62), -.44, -.12, .09), (-2.50, (.0, 1.04), -.46, -.09, .12), (-2.00, (.50, 1.58), -.47, -.10, .12), (-1.36, (.80, 2.02), -.47, -.13, .11), (-.66, (1.0, 2.26), -.47, -.18, .09)])
    K.jaw(j, W.jawed(AQUA, MAW, GUM, UNDER, 5, WHITE), rows=[(-.34, -1.62, -.50, 1.40, 2.10, .46), (-1.00, -1.80, -.53, 1.50, 2.22, .52), (-1.74, -1.64, -.54, 1.26, 1.94, .46), (-2.42, -1.36, -.54, .90, 1.38, .36), (-2.86, -1.14, -.53, .58, .88, .24), (-3.00, -.96, -.60, .40, .60, .10)])
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, AQUA), AQUA, DEEP, SEA, PIT, fall=-15, slant=-14, s=1.76)
    K.brow(f, MINT, ((.12, -2.58, .72), (.86, -2.44, 1.10), (1.72, -1.78, 1.58), (2.36, -.86, 1.92)), .30, .17)
    for s in (1, -1):                                       # nostrils like slits, dark spots on cheek and forehead
        W.mark(f, [(.12 * s, -2.55, .18), (.22 * s, -2.55, .27), (.36 * s, -2.50, .32)], [(.03, .04), (.075, .05), (.03, .04)], (0, -1, .1), PIT, twin=False)
        for p, o, r in (((.30, -1.62, 0), (.10, -.45, 1), .17), ((.24, -1.14, 0), (.08, -.30, 1), .12)):                       # clear of the eyes and of the collars of the horns, which had cut them
            o = A(o, float) * (s, 1, 1)
            q = W.touch(clay, "Head", f.at(A(p) * (s, 1, 1)), o)
            W.spot(clay, "Head", q, o, r, NIGHT, .04, up=(0, 1, 0))
            if r > .15:                                     # the large ones have a light in them
                W.spot(clay, "HeadGlow", q, o, r * .50, SHINE, .07, up=(0, 1, 0))
    # the beak: a hooked blade above, one below; teeth beside it, a tongue
    W.tube(f, [(0, -2.54, -.36), (0, -2.76, -.62), (0, -2.80, -.96), (0, -2.66, -1.34)], [(.50, .20), (.46, .23), (.29, .19), (.04, .05)], (0, -1, 0), BONE, part="HeadFace", twin=False)
    W.tube(j, [(0, -2.72, -.62), (0, -2.94, -.32), (0, -2.96, -.02), (0, -2.82, .30)], [(.52, .19), (.46, .21), (.27, .17), (.04, .05)], (0, -1, 0), BONE, part="JawFace", twin=False)
    W.teeth(f, "HeadFace", UPPER, 5, .150, .56, BONE, grow=(.55, 1))
    W.teeth(j, "JawFace", LOWER, 5, .155, .62, BONE, down=(0, 0, 1), grow=(.50, 1), lean=.08)
    W.tube(j, [(0, -.7, -.54), (0, -1.4, -.44), (0, -2.0, -.42), (0, -2.42, -.48)], [(.60, .07), (.66, .12), (.50, .11), (.24, .05)], (0, 0, 1), GUM, twin=False)
    for y, z, q in ((-2.66, -1.16, .70), (-1.98, -1.52, 1.0), (-1.10, -1.76, .80)):                            # thorns under the chin
        W.spike(clay, "Jaw", [j.at(p) for p in ((0, y - .06, z + .10), (0, y + .06, z - .34 * q), (0, y + .30 * q, z - .72 * q))], (1, 0, 0), .20 * q, [HORN_, BONE], tip=.12, flat=.8)


def body(clay):
    W.trunk(clay, "Body", TRUNK, (.0, .17, .33, .48, .66, .83, 1.0), lambda t, a: UNDER if a > 140 else WHITE if a > 110 else MINT if a < 40 else AQUA, n=12, ends=(.90, .7))
    # horns in every direction, large, middle, small, their tips glow; each stands in an iron collar
    for d, long in SPIKES:
        o = A(d, float)
        o = X.unit(o) if abs(o[1]) < .7 or o[1] > .8 else X.unit((o[0], o[1] * .30, o[2]))
        p = W.touch(clay, "Body", C + (0, .25, 0), o)
        long *= 1.22
        r = .15 + .090 * long
        up = (0, -1, .01)
        c = F.curve([p - o * .15, p + o * long * .55 + (0, .02 * long, 0), p + o * long + (0, .16 * long, .03)], 6)
        clay.tube("Spikes", [p - o * .14, p + o * .05, p + o * .13], [(r * 1.42, r * 1.42), (r * 1.42, r * 1.42), (r * 1.12, r * 1.12)], up, NIGHT, twin=d[0] > 0)
        clay.tube("Spikes", c[:6], [(r * q, r * q) for q in (1, .92, .78, .60, .42, .26)], up, [ROOT, ROOT, HORN_, HORN_, BONE], twin=d[0] > 0)
        W.spark(clay, "SpikesGlow", c[5] + (c[6] - c[5]) * .3, X.unit(c[6] - c[5]), A(up), r * .52, SHINE, twin=d[0] > 0)
    for q in ((1.5, 1.05, 1.5), (.35, 1.3, 1.9), (1.9, .05, .55)):
        o = X.unit(A(q) - (0, .25, 0))
        p = W.touch(clay, "Body", C + (0, .25, 0), o)
        W.spike(clay, "Spikes", [p - o * .10, p + o * .25, p + o * .55 + (0, .06, 0)], (0, -1, .01), .15, [ROOT, HORN_], twin=True, tip=.12)
    # webbed fans at the sides and behind
    clay.tube("FinL", [(1.86, -.10, 2.92), (2.10, -.04, 2.72), (2.34, .06, 2.50)], [(.46, .34), (.56, .42), (.44, .30)], (.7, 0, .7), DEEP, twin=True)
    roots = [(2.02, -.42 + .20 * i, 2.98 - .16 * i) for i in range(5)]
    tips = [(3.35, -.55, 3.72), (3.78, -.12, 3.20), (3.82, .42, 2.58), (3.52, .86, 2.02), (3.02, 1.12, 1.62)]
    skin, bone = [NIGHT, DEEP, AQUA, MINT], [ROOT, HORN_, BONE]
    W.fan(clay, "FinL", list(zip(roots, tips)), (0, -1, 0), skin, .07, bone, .10, .26, .10, twin=True)
    clay.tube("Tail", [(0, 2.10, 3.3), (0, 2.5, 3.3), (0, 2.95, 3.32), (0, 3.40, 3.35)], [(.46, .54), (.46, .54), (.32, .46), (.20, .52)], (0, 0, 1), [AQUA, AQUA, DEEP])
    W.fan(clay, "Tail", [((0, 3.10, 3.78 - .22 * i), q) for i, q in enumerate(((0, 3.95, 5.05), (0, 4.42, 4.25), (0, 4.50, 3.38), (0, 4.40, 2.52), (0, 3.92, 1.72)))], (1, 0, 0), skin, .08, bone, .11, .28, .10)


def sculpt(b, clay):
    head(b, clay)
    body(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G
    from beasts import _s15_sea as Y
    f, j = b.head, b.jaw
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    iron = ((52, 44, 98), (104, 96, 168), (190, 186, 236))
    shell = (((20, 104, 140), (56, 212, 204), (190, 255, 240)), ((24, 84, 134), (38, 170, 186), (150, 240, 226)))
    K.spark(b, f.at(EYES), f.R @ LOOK, .070)
    star = F.gem((0, -.95, .02), (0, -1, .3), 6, .52, .26, .16)
    b.solid("JawGlow", [(A([j.at(p) for p in star[0]]), star[1])], GLOW)
    # the band of iron with a rim of gold on both sides and studs
    (d, m, l), (gd, gm, gl) = X.tones(iron), X.tones("gold")
    ro = lambda y, g: [TRUNK.at(.405 + y / 4.2, 30 * (i - .5), k=1 / math.cos(math.pi / 12)) + TRUNK.out(.405, 30 * (i - .5)) * (.03 + g * .62) for i in range(12)]      # noqa: E731
    put("Body", X.rings([ro(-.24, -.3), ro(-.24, .10), ro(.24, .10), ro(.24, -.3)], [d, m, d, d], loop=True))
    for s in (1, -1):
        put("Body", X.rings([ro(s * .24 - .08, -.1), ro(s * .24 - .08, .15), ro(s * .24 - .03, .20), ro(s * .24 + .03, .20), ro(s * .24 + .08, .15), ro(s * .24 + .08, -.1)], [gd, gm, gl, gm, gd, gd], loop=True))
        for a in (30, 90, 120, 150):
            put("Body", X.stud(TRUNK.at(.405, a * s) + TRUNK.out(.405, a * s) * .18, TRUNK.out(.405, a * s), .13, "gold", 6))
        for t, a, r, i in ((.10, 62, .40, 0), (.13, 90, .34, 1), (.57, 72, .42, 0), (.58, 96, .36, 1), (.58, 40, .38, 1), (.74, 84, .32, 0), (.74, 48, .34, 0)):      # rows of bosses
            o = TRUNK.out(t, a * s)
            put("Body", X.stud(W.touch(clay, "Body", TRUNK.at(t, a * s), o), o, r, shell[i], 6, .36))
    put("Chain", X.chain([(0, .70, 1.16), (.05, .74, .60), (.22, .86, .05), (.52, 1.10, -.45)], .52, .34, .07, iron))
    ring = lambda y: K.sleeve((0, y - .11, 3.32), (0, y + .11, 3.32), (0, 0, 1), .34, .48, [d, m, l, m, d], steps=((0, -.05), (0, .06), (.3, .11), (.7, .11), (1, .06), (1, -.05)))      # noqa: E731
    put("Tail", ring(2.92))
    o = X.unit((-1.25, 1.10, 1.35))
    put("Body", Y.seastar(W.touch(clay, "Body", C + (0, .25, 0), o) + o * .08, o, .62, [(0, (190, 60, 130)), (.6, (226, 84, 150)), (1, (255, 190, 214))], dots=(250, 250, 245)))
    put("Body", G.barnacles(W.comb(clay, "Body"), [(1.9, 1.15, 2.7), (-2.0, -.2, 2.6), (1.0, 1.6, 1.9), (-1.0, .1, 1.3)], .19, [(0, (176, 196, 226)), (1, (250, 250, 245))], (42, 30, 104)))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
