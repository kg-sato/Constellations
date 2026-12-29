"""CometTadpole, version B "all blocks": a comet eater from few closed pieces. A skull of ice as broad as the whole animal, a jaw that is broader still and full of icicles, light in its
throat; great shards that the flight has swept back from the rim of the skull; a burning tail sheathed in blades of ice. Things: the harpoon with its torn chain, the hook's
ring in its lip, the lumps of a broken moon.
    python tools/art/turn.py tools/art/beasts_form/B/CometTadpole.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _swimmers as W  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "CometTadpole", "slit", 1.0, 1.0, 3.0, .08
FACE = 5.4
CLOSE = [("Body", 7.0, 10, 90), ("FinL", 4.6, 24, 50), ("Tail2", 6.0, 10, 70), ("Jaw", 4.4, 4, 20), ("Body", 8.0, 40, 150)]
POSE = {"Head": (7, 0, 12), "Jaw": (-14, 0, 0), "FinL": (0, 24, 0), "FinR": (0, 20, 0), "Tail": (0, 0, 20), "Tail2": (0, 0, 22)}
SHADE = .75
ICE = K.fur((226, 246, 255), (124, 194, 248), (52, 120, 222), (18, 62, 156))
DEEP, SHADY, FACE_, CROWN, CLEAR = ICE(-.95), ICE(-.50), ICE(-.12), ICE(.62), ICE(.95)
NIGHT = K.fur((120, 176, 246), (34, 84, 196), (18, 44, 128), (8, 22, 78))                         # the skull is a dark stone, only the ice round it is light: blue on blue it had no face
ROCK, ROCK2 = NIGHT(), NIGHT(-.4)
WHITE = ((255, 255, 255), (234, 246, 255), (176, 212, 246))
MOUTH = ((34, 62, 150), (22, 44, 120), (12, 26, 84))
PIT = ((14, 28, 84), (10, 20, 66), (8, 14, 48))
GLOW = (255, 226, 90)
SHINE = (GLOW,) * 3
P, HEAD_K, TILT, HINGE, GAPE = A((0, -.35, 3.05)), 1.0, 4, A((0, -.42, -.55)), 29
LOOK, EYES = X.unit((.60, -.79, .06)), A((1.02, -2.02, .54))
SKULL = [(.66, -.30, 1.26, 1.00, .66, .26), (.22, -.50, 1.66, 1.44, .96, .36), (-.60, -.54, 1.80, 1.60, 1.04, .40), (-1.32, -.52, 1.68, 1.50, .98, .38), (-1.92, -.46, 1.28, 1.20, .80, .30), (-2.40, -.38, .84, .96, .60, .22),
         (-2.68, -.30, .54, .78, .48, .14)]
UPPER = [(1.50, -.98, -.42), (1.40, -1.56, -.38), (1.14, -2.20, -.34), (.66, -2.62, -.31), (0, -2.74, -.30)]
LOWER = [(1.46, -1.02, -.56), (1.34, -1.72, -.55), (1.02, -2.38, -.54), (.60, -2.80, -.53), (0, -2.94, -.53)]
LINE = F.curve([(0, 2.3, 2.95), (0, 3.4, 2.90), (.10, 4.6, 3.10), (.22, 5.8, 3.62), (.26, 6.7, 4.30)], 10)


def prepare(b, clay):
    W.start(b, clay, P, HEAD_K, TILT, HINGE, GAPE, EYES, LOOK, SHADY[1], .46, .25, keep=("Moons",))


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, W.jawed(ROCK, MOUTH, rows=6, top=ROCK, tip=0), rows=SKULL)
    K.cheeks(f, ROCK, rows=[(-1.96, (.50, 1.22), -.50, .06, .12), (-1.40, (.50, 1.56), -.60, .16, .16), (-.70, (.50, 1.76), -.74, .24, .19), (-.10, (.50, 1.70), -.76, .22, .19), (.28, (.50, 1.36), -.62, .12, .15)])
    W.lips(f, WHITE, DEEP, [(-2.84, (.0, .66), -.38, -.10, .06), (-2.60, (.0, .94), -.41, -.09, .08), (-2.10, (.30, 1.24), -.44, -.12, .09), (-1.44, (.50, 1.54), -.50, -.17, .09), (-.90, (.50, 1.68), -.56, -.24, .07)])
    K.jaw(j, W.jawed(ROCK, MOUTH, DEEP, ROCK2, 5, ROCK2), rows=[(-.26, -1.40, -.52, 1.34, 1.52, .26), (-.90, -1.40, -.54, 1.38, 1.60, .28), (-1.66, -1.30, -.53, 1.20, 1.46, .25), (-2.34, -1.14, -.51, .88, 1.14, .21), (-2.84, -1.00, -.50, .60, .84, .16), (-3.00, -.88, -.56, .46, .66, .09)])
    # what stands on it: a brow like a broken floe, the two holes of its nose
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, ROCK), ROCK, WHITE, ROCK2, PIT, fall=-17, slant=-16, s=1.42)
    K.brow(f, WHITE, ((.10, -2.56, .70), (.60, -2.34, .98), (1.24, -1.78, 1.30), (1.72, -1.00, 1.50)), .24, .13)
    for s in (1, -1):
        W.tube(f, [(.09 * s, -2.67, .45), (.19 * s, -2.70, .27), (.27 * s, -2.72, .09)], [(.02, .05), (.075, .06), (.085, .05)], (0, -1, .5), PIT, twin=False)
    # a comet drawn over the cheek, the light in its throat
    W.mark(f, [(1.57, -1.40, -.02), (1.66, -1.14, .0), (1.76, -.76, .0), (1.78, -.42, -.05)], [(.05, .05), (.11, .06), (.055, .05), (.02, .05)], (1, 0, .1), SHINE, part="HeadGlow", n=4)
    W.tube(f, [(0, -1.10, -.50), (0, -.70, -.62), (0, -.26, -.66)], [(.55, .20), (.98, .36), (.90, .30)], (0, 0, 1), SHINE, part="HeadGlow", twin=False)
    W.tube(j, [(0, -.40, -.52), (0, -1.20, -.46), (0, -2.00, -.47), (0, -2.52, -.51)], [(.80, .06), (.84, .10), (.60, .09), (.24, .05)], (0, 0, 1), SHINE, part="JawGlow", twin=False)
    W.teeth(f, "HeadFace", UPPER, 7, .170, .66, WHITE, grow=(.50, 1), lean=.06)
    W.teeth(j, "JawFace", LOWER, 7, .165, .78, WHITE, down=(0, 0, 1), grow=(.46, 1), lean=.12)
    # the coma: great shards that lie back from the rim of the skull, the short round over the roots of the long one
    for i, t in enumerate((0, 38, 74, 112, 148)):
        a = math.radians(t)
        d, q = A((math.sin(a), 0, math.cos(a))), (1.12, .86, 1.06, .80, .72)[i]
        for k, (r0, y, long, w) in enumerate(((1.10, -.30, 1.95, .44), (.92, .35, 1.40, .34))):
            o = f.at(d * r0 + (0, y - .1, .42))
            e = (d * (1.30 - .30 * k) + (0, 1.55 + .3 * k, 0)) * long * .62 * q
            r = w * (.8 + .2 * q)
            clay.tube("Head", [o - e * .10, o + e * .28, o + e * .66, o + e], [(r * .70, r * .52), (r, r * .66), (r * .66, r * .46), (r * .10, r * .10)], d, [SHADY, FACE_, CROWN] if k else [FACE_, CROWN, CLEAR], twin=t > 0)


def body(clay):
    W.trunk(clay, "Body", W.Hull([(0, -.3, 3.0), (0, .8, 3.0), (0, 1.9, 2.95), (0, 2.6, 2.95)], [(q, q * .96) for q in (1.42, 1.32, 1.12, .92, .78, .62)], 1.0), (.0, .25, .5, .75, 1.0), lambda t, a: CROWN if a < 40 else FACE_ if a < 100 else SHADY, n=10)
    # fins: three blades each, the longest in front
    for d, long, w, y in (((1.0, .55, -.05), 2.25, .40, 0), ((.86, .92, -.38), 1.80, .34, .10), ((.60, 1.1, -.72), 1.35, .28, .18)):
        o, d = A((.72, .75 + y, 2.66)), X.unit(d)
        W.fin(clay, "FinL", [o, o + d * long * .5 + (0, -.12, .10), o + d * (long + .12)], [w * q for q in (1.3, 2.1, 1.9, 1.2, .2)], (0, -.35, 1), [SHADY, FACE_, CROWN, CLEAR], m=4, thick=.34, twin=True)
    # the tail: a burning core, sheathed in blades that grow longer to the end
    r = np.linspace(.66, .20, 11)
    for part, i0, i1 in (("Tail", 0, 5), ("Tail2", 5, 10)):
        clay.tube(part + "Glow", LINE[i0:i1 + 1], [(q * .92, q * .92) for q in r[i0:i1 + 1]], (0, 0, 1), SHINE)
    for i in range(0, 10, 2):
        p, t, side = F.along(LINE, i)
        up = np.cross(side, t)
        for k in range(5):
            a = math.radians(72 * k + (36 if i % 4 else 0))
            d = side * math.cos(a) + up * math.sin(a)
            long, w = 1.62 + .10 * i + .30 * (k % 2), .43 - .016 * i
            o = p + d * r[i] * .66 - t * .15
            clay.tube("Tail" if i < 5 else "Tail2", [o, o + t * long * .34 + d * (.28 + .02 * i), o + t * long * .70 + d * (.42 + .03 * i), o + t * long + d * (.42 + .05 * i)],
                      [(w * .72, .10), (w, .13), (w * .72, .10), (w * .14, .04)], d, [SHADY, FACE_, CROWN])
    p, t, side = F.along(LINE, 10)
    up = np.cross(side, t)
    for q, h, long, w in ((0, 0, 2.3, .34), (.42, .10, 1.8, .28), (-.42, .10, 1.8, .28), (0, .62, 1.7, .28), (0, -.55, 1.6, .26)):          # the end flares out
        d = X.unit(t + side * q + up * h)
        clay.tube("Tail2", [p - t * .5, p + d * long * .30, p + d * long * .68, p + d * long], [(w * .60, w * .30), (w * 1.05, w * .40), (w * .74, w * .28), (w * .12, w * .10)], up if abs(q) or not h else side, [FACE_, CROWN, CLEAR])


def sculpt(b, clay):
    head(b, clay)
    body(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G
    f, j = b.head, b.jaw
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .050)
    way = X.unit((.42, -.28, -1))
    a = W.touch(clay, "Head", f.at((-.72, -1.10, 1.34)), -way)
    put("Head", G.spear(a, way, 2.5, G.WOOD, (240, 190, 60), G.IRON, .38))
    a = a - way * .95                                       # its chain is torn off
    put("Head", X.link(a, way, (0, 1, 0), .34, .34, .05, "iron"), X.chain([a + (-.10, -.06, -.12), a + (-.42, -.10, -.42), a + (-.56, .0, -.86), a + (-.52, .10, -1.30)], .34, .22, .048, "iron", (1, 0, 0)))
    q = W.touch(clay, "Jaw", j.at((-.56, -2.9, -.70)), (0, -1, 0))                                               # the ring of a hook that it bit through
    put("Jaw", X.link(q + (0, -.02, .10), (0, -.2, 1), (1, -.8, 0), .50, .46, .06, "iron"))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
