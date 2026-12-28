"""SunrayLionfish, version B "all blocks": a lionfish as a sun priest, from few closed pieces. A small striped body, a head with a coral lip and a red mask round the eyes, and round it
the great plumes: broad pieces in red and white that lie over each other like shingles, a light at every tip, skin between their lower halves. Things: the disc of the sun, the
priest's mask on its forehead, the collar of suns, the stones at the roots of its fins, small suns that circle it.
    python tools/art/turn.py tools/art/beasts_form/B/SunrayLionfish.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _swimmers as W  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "SunrayLionfish", "slit", 1.0, 1.0, 4.2, .05
FACE = 5.0
CLOSE = [("Body", 6.4, 10, 90), ("FinL", 7.0, 10, 20), ("Tail", 6.0, 10, 70), ("Jaw", 4.0, 0, 20), ("Body", 12.0, 30, 150)]
POSE = {"Head": (6, 0, 10), "Jaw": (-14, 0, 0), "FinL": (0, 14, 0), "FinR": (0, 14, 0), "Tail": (0, 0, 24), "Crown": (8, 0, 0)}
SHADE = .75
COAT = K.fur((255, 254, 250), (252, 240, 228), (228, 194, 176), (170, 110, 116))
SNOW, CREAM, SAND = COAT(.40), COAT(.0), COAT(-.35)
BLOOD = K.fur((250, 104, 84), (216, 48, 54), (150, 24, 48), (96, 12, 40))
RED, RED2, WINE = BLOOD(.10), BLOOD(-.25), BLOOD(-.85)
CORAL = ((255, 146, 124), (255, 112, 96), (206, 66, 74))
PEACH = ((255, 216, 160), (255, 190, 124), (222, 138, 96))
GOLD = ((255, 236, 146), (255, 200, 72), (198, 116, 34))
WHITE = ((255, 255, 252), (252, 246, 240), (218, 196, 192))
MAW = ((146, 24, 58), (116, 16, 44), (78, 10, 32))
PIT = ((74, 20, 52), (52, 10, 38), (34, 6, 26))
GLOW = (255, 206, 80)
SHINE = (GLOW,) * 3
VEIL = [WINE, RED2, CORAL, PEACH]
P, HEAD_K, TILT, HINGE, GAPE = A((0, -1.10, 4.20)), 1.46, 4, A((0, -.12, -.24)), 30
LOOK, EYES = X.unit((.60, -.79, .05)), A((.58, -.78, .25))
SKULL = [(.58, -.48, .84, .64, .44, .14), (.14, -.42, .92, .76, .50, .18), (-.30, -.30, .79, .72, .42, .16), (-.72, -.18, .55, .58, .32, .12), (-1.10, -.12, .39, .46, .24, .09), (-1.36, -.07, .24, .30, .15, .06)]
UPPER = [(.70, -.26, -.20), (.62, -.68, -.17), (.47, -1.12, -.14), (.24, -1.33, -.12), (0, -1.38, -.11)]
LOWER = [(.64, -.26, -.24), (.58, -.68, -.24), (.42, -1.12, -.23), (.21, -1.34, -.23), (0, -1.40, -.23)]
LINE = [(0, -1.1, 4.25), (0, -.5, 4.30), (0, .3, 4.28), (0, 1.1, 4.18), (0, 1.9, 4.08), (0, 2.6, 4.02), (0, 3.0, 4.02)]
TRUNK = W.Hull(LINE, [(.98, 1.22, 1.20), (1.12, 1.42, 1.36), (1.08, 1.40, 1.34), (.86, 1.14, 1.06), (.56, .78, .74), (.32, .50, .48), (.22, .42, .40)], .92)
at_y = lambda y: float(np.interp(y, [p[1] for p in LINE], np.linspace(0, 1, 7)))                                # noqa: E731
STRIPES = ((.66, 1.02), (1.24, 1.44), (1.62, 1.92), (2.10, 2.24), (2.40, 2.62))


def prepare(b, clay):
    W.start(b, clay, P, HEAD_K, TILT, HINGE, GAPE, EYES, LOOK, RED[1], .40, .22, keep=("Sun", "Motes"))


# ------------------------------------------------------------------------------------------------ the animal

def plume(clay, part, path, out, wide, glow=True, n=4, twin=False, rib=True):
    """a broad plume like a silk pennant: n pieces, each red with a white end, each wider at its end than the next one begins, a leaf of light at the tip"""
    c = F.curve(path, 40)
    on = lambda f: A([np.interp(f * 40, np.arange(41), c[:, i]) for i in range(3)])                             # noqa: E731
    fat = lambda f: wide * float(np.interp(f, (0, .20, .40, .68, .86, 1), (.34, .80, 1, .82, .52, .14)))        # noqa: E731
    o = X.unit(out)
    cut = np.cumsum(np.r_[0, np.linspace(1.15, .85, n)])
    cut = cut / cut[-1] * .84
    for i in reversed(range(n)):
        f0, f1 = cut[i], cut[i + 1]
        fs = (max(.012, f0 - .03), f0 + (f1 - f0) * .70, f1 + .015)
        clay.tube(part, [on(f) for f in fs], [(fat(f0) * .80, .045), (fat(fs[1]) * 1.02, .085), (fat(f1) * 1.10, .070)], o, [RED if i else RED2, WHITE], twin=twin, n=4)
    lit = part + "Glow" if glow else part
    clay.tube(lit, [on(.82), on(.89), on(1.0) + (on(1.0) - on(.96)) * .8], [(fat(.84) * .80, .06), (fat(.84) * 1.12, .07), (.03, .03)], o, SHINE if glow else CORAL, twin=twin, n=4)
    if rib:
        clay.tube(part, [on(f) for f in (.03, .22, .44, .66)], [(wide * q, wide * q * .8 + .085) for q in (.12, .11, .085, .04)], o, GOLD, twin=twin, n=4)


def veil(clay, part, rays, wide, out, web=.52, sag=.24, twin=False, **k):
    """plumes with a skin between their lower halves"""
    lines = [F.curve(p, 12)[:int(round(12 * web)) + 1] for p in rays]
    W.fan(clay, part, [q[::2] for q in lines], out, VEIL, .045, sag=sag, twin=twin)
    for i, p in enumerate(rays):
        plume(clay, part, A(p) + X.unit(out) * .017 * i, out, wide if np.isscalar(wide) else wide[i], twin=twin, **k)      # no two in one plane


def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, W.jawed(CREAM, MAW, rows=5, top=SNOW, tip=1), rows=SKULL)
    K.cheeks(f, CREAM, rows=[(-.84, (.20, .58), -.24, .02, .06), (-.42, (.20, .80), -.36, .10, .09), (.08, (.20, .92), -.50, .15, .12), (.46, (.20, .80), -.48, .10, .11)])
    W.lips(f, CORAL, WINE, [(-1.44, (.0, .28), -.15, .0, .04), (-1.24, (.0, .47), -.17, .01, .05), (-.84, (.16, .62), -.21, -.03, .05), (-.44, (.20, .78), -.26, -.09, .05), (-.14, (.20, .86), -.31, -.15, .04)])
    K.jaw(j, W.jawed(CREAM, MAW, CORAL, SAND, 4, SAND), rows=[(.02, -.80, -.24, .56, .68, .14), (-.44, -.78, -.25, .54, .66, .14), (-.92, -.64, -.24, .42, .53, .12), (-1.26, -.51, -.22, .24, .32, .08), (-1.41, -.43, -.25, .15, .20, .04)])
    # a red mask: the rims of the eyes, a heavy brow, a stripe down the snout, two that run from the eye over the cheek
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, CREAM), CREAM, RED2, RED, PIT, fall=-17, slant=-16, s=1.16)
    K.brow(f, RED, ((.08, -1.12, .36), (.34, -.96, .48), (.68, -.60, .68), (.90, -.16, .82)), .125, .085)
    W.mark(f, [(0, -1.33, .22), (0, -1.10, .385), (0, -.72, .545), (0, -.44, .70)], [(.09, .03), (.12, .035), (.10, .035), (.03, .03)], (0, -.4, 1), RED, twin=False)
    for line in ([(.76, -.36, -.06), (.92, .06, -.02), (.86, .40, .0)], [(.70, -.50, -.20), (.92, .04, -.28), (.86, .38, -.34)]):
        W.mark(f, line, [(.03, .03), (.075, .04), (.03, .03)], (1, -.1, 0), RED)
    for s in (1, -1):
        W.spot(clay, "Head", f.at((.13 * s, -1.345, .12)), f.R @ A((.3 * s, -1, .3)), .065, PIT, .02)
    W.teeth(f, "HeadFace", UPPER, 7, .070, .25, WHITE, grow=(.75, .85))
    W.teeth(j, "JawFace", LOWER, 7, .066, .24, WHITE, down=(0, 0, 1), grow=(.70, .85))
    W.spike(clay, "HeadFace", [f.at(p) for p in ((.36, -1.22, -.10), (.40, -1.30, -.36), (.36, -1.24, -.66))], (0, -1, 0), .092 * HEAD_K, WHITE, twin=True, tip=.12)
    W.spike(clay, "JawFace", [j.at(p) for p in ((.25, -1.32, -.26), (.29, -1.38, .02), (.26, -1.33, .30))], (0, -1, 0), .080 * HEAD_K, WHITE, twin=True, tip=.12)
    W.tube(j, [(0, -.20, -.26), (0, -.70, -.20), (0, -1.08, -.20), (0, -1.22, -.23)], [(.36, .05), (.37, .07), (.24, .06), (.10, .03)], (0, 0, 1), CORAL, twin=False)
    # plumes over the eyes, three blades behind the jaw, two barbels at the chin
    plume(clay, "Head", [f.at(p) for p in ((.58, -.30, .62), (.94, -.40, 1.10), (1.22, -.18, 1.62), (1.56, .40, 1.92))], f.R @ A((.45, -1, .2)), .21 * HEAD_K, twin=True, n=3)
    for y, z, q in ((.12, .30, .8), (.26, .02, 1.0), (.22, -.30, .78)):
        o, d, e = f.at((.76, y - .06, z)), f.R @ X.unit((.85, .70, .12 + z * .4)), f.R @ A((0, .2, -1.0))
        W.fin(clay, "Head", [o, o + d * .62 * q, o + d * 1.30 * q], [.46 * q, .62 * q, .07], np.cross(d, e), [WINE, RED, CORAL, PEACH], m=4, thick=.24, back=e, lead=[GOLD], twin=True)
    o = j.at((.26, -1.16, -.52))
    plume(clay, "BeardL", [o + (0, 0, .1), o + (.10, -.25, -.45), o + (.30, -.05, -.95), o + (.26, .45, -1.35)], (.2, -1, -.2), .21, glow=False, n=3, twin=True, rib=False)


def body(clay):
    cuts = sorted({.0, .12, .24, 1.0, *(at_y(y) for s in STRIPES for y in s)})
    red = lambda t: any(at_y(a) < t < at_y(z) for a, z in STRIPES)                                              # noqa: E731
    W.trunk(clay, "Body", TRUNK, cuts, lambda t, a: RED if red(t) else SAND if a > 140 else SNOW if a < 40 else CREAM, n=12)
    W.lay(clay, "Body", TRUNK, [(.04, 52), (.16, 50), (.28, 48)], [(.12, .05), (.38, .17), (.12, .05)], SNOW, lift=-.03)
    # the crown: five pennants of different length that stand out of the back behind the disc and bend far back
    rays = []
    for i, a in enumerate(np.radians((-70, -35, 0, 35, 70))):
        d, long = A((math.sin(a), 0, math.cos(a))), (4.4, 3.9, 5.2, 3.9, 4.4)[i]
        o = A((0, .05, 5.0)) + d * (.55, 0, .62)
        rays.append([o, o + d * long * .34 + (0, .05, 0), o + d * long * .66 + (0, .30, 0), o + d * long * .90 + (0, .85, -.05), o + d * long * 1.04 + (0, 1.55, -.20)])
    veil(clay, "Crown", rays, (.60, .54, .68, .54, .60), (0, -1, .25))
    # the veils: breast fins like two hands with long fingers, short ones at the belly
    root = A((1.02, -.35, 3.95))
    clay.tube("FinL", [root - (.24, 0, 0), root + (.06, 0, 0), root + (.52, .02, 0)], [(.40, .38), (.46, .40), (.32, .20)], (0, -1, 0), CREAM, twin=True)
    rays = []
    for i, a in enumerate(np.radians((36, 0, -36, -70))):
        d, long = A((math.cos(a), -.30, math.sin(a))), (3.7, 4.4, 3.6, 3.1)[i]
        o = root + (.40, .03 * i, .27 - .18 * i)
        rays.append([o, o + d * long * .36, o + d * long * .68 + (0, .28, -.03), o + d * long * .92 + (-.05, .85, -.08), o + d * long * 1.05 + (-.15, 1.55, -.18)])
    veil(clay, "FinL", rays, (.52, .62, .52, .44), (.25, -1, .10), .56, .26, twin=True)
    veil(clay, "Body", [[(.45, .15 + .16 * i, 3.05), (.85 + .1 * i, .3 + .50 * i, 2.35), (1.10 + .06 * i, .7 + .80 * i, 1.55 + .16 * i)] for i in (0, 1.6)], .30, (1, -.35, .3), .60, .30, twin=True, n=3)
    # the tail: a round veil
    clay.tube("Tail", [(0, 2.55, 4.02), (0, 2.90, 4.02), (0, 3.02, 4.03), (0, 3.22, 4.04), (0, 3.52, 4.05)], [(.30, .48), (.26, .45), (.24, .45), (.18, .46), (.12, .50)], (0, 0, 1), [CREAM, CREAM, RED, CREAM])
    rays = []
    for i, a in enumerate(np.radians((62, 22, -22, -62))):
        d, long = A((0, math.cos(a), math.sin(a))), (2.75, 2.3, 2.6, 2.4)[i]
        o = A((0, 3.32, 4.05)) + d * .12
        rays.append([o, o + d * long * .4 + (.05, 0, 0), o + d * long * .75 + (.16, 0, 0), o + d * long + (.42, .2, -.12)])
    veil(clay, "Tail", rays, (.44, .40, .42, .40), (1, -.2, 0), .60, n=3)


def sculpt(b, clay):
    head(b, clay)
    body(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G
    f, j = b.head, b.jaw
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    wine = [(0, (116, 16, 44)), (1, (214, 44, 52))]
    K.spark(b, f.at(EYES), f.R @ LOOK, .044)
    star = F.gem((0, -.32, .06), (0, -1, .3), 6, .30, .15, .10)
    b.solid("JawGlow", [(A([j.at(p) for p in star[0]]), star[1])], GLOW)
    o = f.R @ X.unit((0, -.55, .84))
    at = W.touch(clay, "Head", f.at((0, -.56, .60)), o)
    mask, lit = G.split(G.place(G.brow(.52 * HEAD_K, G.GOLD, wine, light=GLOW), at + o * .02, o, f.R @ A((0, .84, .55))), GLOW)
    put("Head", mask)
    put("HeadGlow", lit)
    root = A((1.02, -.35, 3.95))
    ring, lit = G.split(G.place(G.jewel(.26, GLOW, G.GOLD, GLOW, 8), root + (.40, -.42, .05), (.45, -1, .1)), GLOW)      # the stones at the roots of its fins
    for m, tag in ((lambda q: q, "L"), (G.mirror, "R")):
        put("Fin" + tag, m(ring))
        put("Fin" + tag + "Glow", m(lit))
    loft = lambda g: F.bare([F.loft([(0, -.2, 4.28), (0, .8, 4.2)], [(1.20 + g, 1.48 + g), (1.04 + g, 1.32 + g)], 12)])         # noqa: E731
    put("Body", G.strap(loft(0), (0, .22, 4.25), (0, 1, .10), .30, wine, G.GOLD, .09, 14))                      # a chain of suns across its chest
    for a in (180, 146, 112, 78):
        p, o = G.spot(loft(.06), (0, .22, 4.25), (0, 1, .10), a)
        solid, lit = G.split(G.place(G.jewel(.17 if a < 180 else .28, GLOW, G.GOLD, GLOW), p + o * .05, o, (0, 1, 0)), GLOW)
        put("Body", solid, *([G.mirror(solid)] if a < 180 else []))
        put("BodyGlow", lit, *([G.mirror(lit)] if a < 180 else []))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
