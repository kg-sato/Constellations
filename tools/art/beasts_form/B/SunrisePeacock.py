"""SunrisePeacock, version B: a sun basilisk. The legs and talons of a raptor under an ivory body, a snake's neck with a cobra's hood, a hooked beak with fangs, and behind it a wall of
spear feathers, each in one piece with a burning eye. Finely cut are only its things: the crown of sun rays with its little suns, the pectoral of golden feathers round a stone.
    python tools/art/turn.py tools/art/beasts_form/B/SunrisePeacock.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _raptors as W  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "SunrisePeacock", "slit", 1.0, 1.0, 4.0, .08
FACE = 4.4
CLOSE = [("LegL", 3.8, 12, 50), ("Body", 5.0, 6, 40), ("Neck", 5.0, 10, 150)]
POSE = {"FinL": (0, 10, 0), "FinR": (0, -10, 0), "WingL": (0, -20, 0), "WingR": (0, 20, 0), "LegL": (24, 0, 0), "LegR": (-20, 0, 0), "Neck": (6, 0, 12), "Head": (8, 0, 18), "Jaw": (-8, 0, 0)}
SHADE = .75
SNOW = K.fur((255, 253, 244), (242, 236, 236), (204, 192, 216), (146, 130, 176))
TEAL = K.fur((120, 228, 236), (32, 160, 186), (18, 104, 144), (12, 62, 104))
GOLD = K.fur((255, 236, 144), (255, 194, 56), (224, 132, 34), (156, 82, 30))
CORAL = K.fur((255, 178, 140), (255, 116, 88), (204, 60, 82), (138, 30, 74))
IVORY, PEARL, SEA, SKY, DEEP = SNOW(), SNOW(.5), TEAL(), TEAL(.75), TEAL(-.7)
GILT, BRIGHT, EMBER, ROSE = GOLD(), GOLD(.55), CORAL(), CORAL(-.6)
BEAK = ((255, 222, 110), (252, 188, 52), (214, 124, 34))
IRON = ((104, 76, 112), (66, 44, 74), (40, 24, 48))
SHANK = (((26, 128, 158), (18, 104, 138), (12, 70, 104)), ((62, 184, 206), (32, 152, 180), (18, 104, 140)), ((255, 226, 124), (250, 188, 60), (208, 124, 36)))
BONE = ((255, 254, 244), (246, 238, 226), (204, 190, 196))
PIT, MOUTH, TONGUE = ((40, 26, 52), (28, 16, 38), (18, 10, 26)), ((166, 44, 88), (140, 26, 70), (98, 16, 50)), ((255, 122, 144), (246, 80, 110), (190, 50, 84))
LIGHT = (112, 246, 255)
GLOW = (LIGHT,) * 3
P, HEAD_K, TILT = A((0, -1.85, 6.72)), 1.10, 6
LOOK, EYES = X.unit((.66, -.74, .08)), A((.45, -.45, .13))
TRUNK = [(1.42, 2.72, .52, .48), (.95, 2.75, .84, .72), (.25, 2.75, .98, .86), (-.45, 2.90, .94, .88), (-.98, 3.24, .74, .72), (-1.22, 3.64, .56, .56)]
NECK = F.curve([(0, -.90, 3.30), (0, -1.55, 4.00), (0, -1.45, 4.85), (0, -.98, 5.60), (0, -1.10, 6.35), (0, -1.70, 6.72)], 8)
HOOD = ((6.34, .52), (5.92, 1.08), (5.30, 1.30), (4.66, 1.02), (4.12, .48))
ROOT, BACK = A((0, 1.30, 2.75)), .34


def prepare(b, clay):
    W.start(b, clay, P, HEAD_K, TILT, (0, -.34, -.16), 24, EYES, LOOK, .295, .165, DEEP[1], keep=("Suns", "SunsGlow"))


def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, SEA, "beak")
    K.cheeks(f, SEA, "beak", high=1.06)
    W.beak(f, [(-.42, .11, .28, .27), (-.84, .16, .235, .230), (-1.20, .11, .180, .190), (-1.48, -.03, .125, .150), (-1.62, -.28, .075, .100), (-1.56, -.62, .014, .018)], [BEAK, BEAK, BEAK, IRON, IRON], holes=(-.84, .19, .09, .030, PIT))
    W.teeth(clay, f, "HeadFace", [(.21, -.80, -.04), (.17, -1.10, -.02)], 1, BONE, .09, .50, first=.10, start_=.9)
    W.beak(j, [(-.20, -.28, .27, .11), (-.74, -.25, .210, .095), (-1.12, -.23, .135, .070), (-1.40, -.24, .02, .02)], BEAK)
    j.add((0, -.64, -.140), (.145, .36, .02), tone=MOUTH, bev=0)
    clay.tube("Jaw", [j.at(p) for p in ((0, -.42, -.11), (0, -.95, -.08), (0, -1.36, .0))], [(.10, .04), (.08, .035), (.05, .03)], j.R @ A((0, 0, 1.0)), TONGUE, n=4)      # a forked tongue
    W.spike(clay, "Jaw", [j.at(p) for p in ((.0, -1.32, .0), (.05, -1.54, .05), (.13, -1.80, .0))], .045, (TONGUE,), j.R @ A((0, 0, 1.0)), None, True)
    W.eye(clay, f, EYES, LOOK, SEA, DEEP, PIT, None, .80)
    K.brow(f, GILT, ((.08, -.84, .35), (.26, -.66, .45), (.58, -.24, .58), (.94, .32, .76)), .135, .085)
    W.plume(clay, "Head", f.at((.50, -.14, -.12)), f.at((.92, .54, -.26)), f.R @ A((1, -.35, 0)), .16 * HEAD_K, (IVORY, PEARL), .06, twin=True)


def neck(clay):
    """a snake's neck in one piece, gold down its throat; the hood is a sheet on each side with a light rim, on it the marks of a cobra"""
    r = np.interp(np.linspace(0, 1, 9), [0, .3, .7, 1], [.58, .50, .42, .42])
    W.spine(clay, "Neck", NECK, r, SEA, SEA, GILT, -1, .94, (.62, .13, (GILT, BRIGHT)), 1, BRIGHT)
    at = lambda z: np.interp(z, NECK[:7, 2], NECK[:7, 1])                                                      # noqa: E731
    for x0, x1, tone in ((.10, .74, SEA), (.70, 1.0, SKY)):
        rings = []
        for z, w in HOOD:
            y = [at(z) + .14 - .16 * x ** 2 for x in (x0, x1)]
            rings.append([(x0 * w, y[0] - .09, z + .10 * x0), (x1 * w, y[1] - .06, z + .10 * x1), (x1 * w, y[1] + .06, z + .10 * x1), (x0 * w, y[0] + .09, z + .10 * x0)])
        clay.form("Neck", rings, tone, twin=True)
    for z, w in ((5.90, .74), (5.30, .86), (4.74, .66)):
        o = A((w, at(z) + .14 - .16 * (w / 1.3) ** 2, z + .07))
        clay.bar("NeckGlow", o + (-.16, .02, -.12), o + (.16, -.02, .12), (0, -1, 0), .085, .125, GLOW, twin=True)


def body(b, clay):
    W.trunk(clay, TRUNK, (IVORY, IVORY, IVORY, IVORY, PEARL, PEARL))
    W.rows(clay, TRUNK, (1, 2, 3), 10, (0, 60), 1.30, ((IVORY, GILT), (IVORY, PEARL), (IVORY, GILT)), tip=.6)
    W.breast(clay, ((2.86, 3), (3.32, 3)), .54, ((IVORY, PEARL),), long=.80)
    for tag, s, dy in (("L", 1, -.36), ("R", -1, .20)):
        hip = A((.62 * s, .25, 2.70))
        W.bird_leg(clay, tag, hip, hip + (.18 * s, -.44 + dy, -.84), hip + (.16 * s, .34 + dy, -1.52), hip + (.18 * s, -.10 + dy, 0), (IVORY, IVORY, GILT), SHANK, IRON, s=.92, long=1.14, w=.18, high=.36)
    # short wings, folded over the flank: three calm rows
    for x, y, z, count, step, long, wide, tones, drop in ((.90, .02, 2.98, 4, .20, 1.75, .30, (DEEP, SEA, SKY), -.12), (.99, -.24, 3.08, 4, .22, 1.22, .30, (SEA, SKY), -.22), (1.12, -.40, 3.12, 3, .28, .92, .32, (IVORY, GILT), -.30)):
        for i in range(count):                              # the lowest feather first, each next one a little over it
            q = i / (count - 1)
            p = A((x + .05 * q - .10 * (1 - q), y + .12 * q, z - .42 + step * i))
            W.plume(clay, "WingL", p, p + X.unit((.10, 1, drop - .22 * (1 - q))) * long * (.82 + .18 * q), (1, 0, .35), wide, tones, .05, tilt=6, root=.8, twin=True)
    clay.tube("WingL", [(.66, -.90, 3.16), (.92, -.62, 3.16), (1.04, -.16, 3.12)], [(.34, .20), (.50, .26), (.42, .12)], (1, 0, .3), IVORY, twin=True)


def tail(clay):
    """nine spears with burning eyes, before them the fan of teal"""
    for a in (0, 19, 38, 57, 76, -19, -38, -57, -76):
        name, g = "Tail" if a == 0 else "FinL" if a > 0 else "FinR", math.radians(a)
        d = X.unit((math.sin(g), BACK, math.cos(g)))
        n = X.unit(A((0, -1, .30)) - d * (A((0, -1, .30)) @ d))
        side, long, k = np.cross(d, n), 5.45 - .24 * (abs(a) / 38) ** 2, abs(a) // 19
        o = ROOT + d * .20 - n * (.10 + .06 * (k % 2))
        c = [o, o + d * long * .30 - n * .06, o + d * long * .62, o + d * long * .80 + n * .06, o + d * long + n * .16]
        clay.tube(name, c, [(.16, .05), (.42, .07), (.78, .10), (.56, .08), (.05, .03)], n, [DEEP, SEA, EMBER, GILT], n=4)
        m = o + d * long * .64 + n * .02
        for e in (1, -1):                                   # barbs that turn the leaf into a spearhead
            W.spike(clay, name, [m + side * e * .46 + d * .16, m + side * e * .80 + d * .02, m + side * e * 1.06 - d * .46], .15, (GILT, BRIGHT), n, (1, .8, .14))
        for r0, r1, h, tone, part in ((.42, .60, .135, ROSE, name), (.24, .38, .185, GLOW, name + "Glow")):       # the eye: a dark heart, a drop of light in it
            clay.tube(part, [m - d * r1 * .9, m - d * r1 * .25, m + d * r1 * .35, m + d * r1], [(r0 * .30, h), (r0, h), (r0 * .92, h), (r0 * .16, h)], n, tone, n=4)
    # before the spears three clear rows of long slim feathers that spread from the rump, each row shorter, lighter and a step further in front;
    # the longest end below the burning eyes, so that one sees all nine
    def quill(a, long):
        d = X.unit((math.sin(math.radians(a)), BACK * .9, math.cos(math.radians(a))))
        o = X.unit(A((0, -1, .30)) - d * (A((0, -1, .30)) @ d))
        return ROOT + d * .15, ROOT + d * long, o
    for long, side, tones, lift, wide in ((3.10, 5, (TEAL(-.35), SKY), .10, .66), (2.20, 4, (SEA, SEA), .24, .70), (1.35, 3, (SKY, SKY), .38, .74)):
        step = 86 / side
        half = wide * .6 * long * math.radians(step)
        K.plumage(clay, "FinL", [quill(a, long) for a in np.linspace(86, step, side)], side, tones, wide, lift=lift, roll=5)
        clay.vane("Tail", *quill(0, long * 1.02), half, .05, tones, lift + .03)
    clay.add("Tail", ROOT + (0, -.10, .16), (.34, .26, .30), (20, 0, 0), SEA, bev=.12)


def sculpt(b, clay):
    head(b, clay)
    neck(clay)
    body(b, clay)
    tail(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    gold = lambda c, n: F.mix(F.mix((255, 188, 40), (255, 228, 124), np.clip(n[:, 2], 0, 1)), (222, 118, 24), np.clip(.08 - n[:, 2], 0, 1) * .8)        # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .036)
    # the crown: a band and six rays, two of them with a stone of light
    band = [A((math.sin(a) * .46, .06 - math.cos(a) * .44, .54)) for a in np.linspace(0, 2 * math.pi, 9)]
    b.solid("Head", W.cut(f, *[F.hull([p + q for p in (p0, p1) for q in ((0, 0, -.12), (0, 0, .14), tuple(A((p[0], p[1] - .06, 0)) * .22 + (0, 0, .02)))]) for p0, p1 in zip(band, band[1:])]), gold)
    for a, long in ((0, .86), (-52, .70), (52, .70), (-104, .56), (104, .56), (180, .62)):
        d = A((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
        o, t = A((0, .06, .62)) + d * .48, np.cross(d, (0, 0, 1))
        b.solid("Head", W.cut(f, F.hull([o - t * .13, o + t * .13, o + d * .08, o - d * .07, o + (0, 0, long * .42) + t * .17 + d * .06, o + (0, 0, long * .42) - t * .17 + d * .06, o + (0, 0, long * .45) + d * .14, o + d * .22 + (0, 0, long)])), gold)
        if abs(a) < 60:
            b.solid("HeadGlow", W.cut(f, F.gem(o + d * .15 + (0, 0, long * .36), d, 4, .12, .07, .06)), LIGHT)
    # the pectoral of cast gold feathers, a stone in its middle
    for x, z, w, long in ((-.62, 3.22, .19, .62), (.62, 3.22, .19, .62), (-.34, 2.98, .21, .74), (.34, 2.98, .21, .74), (0, 2.80, .25, .84)):
        y = min(clay.hit("Body", (x + d, 0, z - e), (0, -1, 0))[1] for d in (-.1, .1) for e in (.05, .3, .5))
        put("Body", X.scale((x, y - .06 - .04 * (x == 0), z), (x * .5, -1, .06), (x * .35, 0, -1), long, w, "gold", .09))
        if x == 0:
            ring, stone = X.jewel((0, y - .21, z - .34), (0, -1, .05), .17, LIGHT, "gold", 8, long=1.3)
            put("Body", ring)
            put("BodyGlow", stone)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
