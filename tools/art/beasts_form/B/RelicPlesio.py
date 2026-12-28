"""RelicPlesio, version B "all blocks": a sea dragon that carries a drowned temple, from few closed pieces. A broad trunk, dark above and sand below, a neck like a tower in two parts
with a row of plates behind, four flippers of one blade each with a golden front edge, a long jaw full of needles, antlers of coral. Things: the ruin with its columns, the
free roof ring and the heart of light, the light that runs over the floor's edge, crown, neck rings and collar, lit windows, coral and weed.
    python tools/art/turn.py tools/art/beasts_form/B/RelicPlesio.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _swimmers as W  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "RelicPlesio", "slit", 1.0, 1.0, 5.6, .03
FACE = 5.6
CLOSE = [("Body", 9.0, 10, 90), ("FinL", 7.0, 24, 40), ("Tail2", 5.4, 10, 70), ("Neck", 6.4, 6, 60), ("Body", 15.0, 30, 150)]
POSE = {"Head": (8, 0, 14), "Jaw": (-14, 0, 0), "Neck": (6, 0, 10), "Neck2": (6, 0, 10), "FinL": (0, 20, 0), "FinR": (0, 20, 0), "Fin2L": (0, -14, 0), "Tail": (0, 0, 14), "Tail2": (0, 0, 14)}
SHADE = .75
SKIN = K.fur((140, 240, 220), (44, 182, 180), (18, 110, 132), (10, 54, 86))
PALE, AQUA, DEEP, ABYSS = SKIN(.60), SKIN(.05), SKIN(-.50), SKIN(-.95)
MILK = K.fur((255, 246, 212), (252, 222, 142), (214, 158, 82), (150, 98, 56))
CREAM, SAND, UNDER = MILK(.45), MILK(.05), MILK(-.35)
GOLD = ((255, 240, 168), (246, 194, 78), (176, 112, 40))
CORAL = [((250, 170, 96), (224, 130, 64), (160, 82, 44)), ((255, 220, 130), (255, 194, 96), (208, 138, 64)), ((255, 252, 226), (255, 242, 200), (222, 190, 140))]
FIN = [DEEP, AQUA, PALE]
IVORY = ((255, 255, 250), (255, 252, 240), (214, 214, 206))
MAW = ((138, 46, 98), (110, 34, 78), (72, 20, 52))
PIT = ((14, 44, 76), (8, 28, 54), (4, 16, 36))
GLOW = (64, 240, 216)
SHINE = (GLOW,) * 3
P, HEAD_K, TILT, HINGE, GAPE = A((0, -4.62, 10.42)), 1.62, 10, A((0, -.28, -.20)), 30
LOOK, EYES = X.unit((.57, -.82, .06)), A((.42, -.70, .24))
SKULL = [(.50, -.30, .50, .46, .34, .12), (.10, -.34, .60, .58, .42, .16), (-.34, -.26, .61, .53, .35, .14), (-.72, -.19, .47, .41, .24, .10), (-1.16, -.16, .36, .33, .19, .08), (-1.66, -.14, .27, .32, .19, .07),
         (-1.92, -.07, .17, .24, .14, .05)]
TRUNK = W.Hull([(0, -3.0, 4.35), (0, -2.2, 4.15), (0, -1.1, 3.98), (0, .3, 3.92), (0, 1.7, 3.98), (0, 2.9, 4.10), (0, 3.8, 4.25)],
               [(1.02, .98), (1.55, 1.18, 1.22), (1.98, 1.32, 1.42), (2.10, 1.38, 1.48), (1.80, 1.24, 1.28), (1.15, .90, .90), (.66, .56)], .92)
NECK = F.curve([(0, -2.75, 4.40), (0, -3.95, 4.95), (0, -4.55, 6.20), (0, -4.20, 7.65), (0, -3.85, 8.95), (0, -4.35, 10.05)], 14)
THICK = np.interp(np.linspace(0, 1, 15), (0, .25, .6, 1), (1.06, .88, .70, .56))
WAY = np.gradient(NECK, axis=0)
NAPE = [X.unit(np.cross((1.0, 0, 0), d)) * (1 if np.cross((1.0, 0, 0), d) @ (0, 1, .3) > 0 else -1) for d in WAY]       # the way away from the throat
TAIL = F.curve([(0, 3.3, 4.20), (.05, 4.4, 4.08), (.25, 5.4, 4.02), (.62, 6.3, 4.35), (.90, 6.95, 4.95)], 10)
SLIM = np.linspace(.74, .16, 11)
FLIPPERS = {"Fin": ([(1.35, -1.55, 3.85), (2.85, -1.55, 3.20), (4.35, -.85, 1.95), (5.45, .45, .75)], (.80, 1.02, .86, .20), .40),
            "Fin2": ([(1.15, 1.95, 3.85), (2.40, 2.35, 3.25), (3.55, 3.20, 2.25), (4.25, 4.25, 1.35)], (.62, .80, .66, .15), .40)}


def prepare(b, clay):
    W.start(b, clay, P, HEAD_K, TILT, HINGE, GAPE, EYES, LOOK, DEEP[1], .44, .24, keep=("Roof", "Core"))


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, W.jawed(AQUA, MAW, rows=6, top=DEEP, tip=1), rows=SKULL)
    K.cheeks(f, AQUA, rows=[(-.92, (.12, .38), -.21, .0, .05), (-.48, (.20, .58), -.31, .08, .08), (.02, (.20, .75), -.44, .14, .10), (.38, (.20, .63), -.40, .09, .09)])
    W.lips(f, PALE, MAW, [(-1.98, (.0, .22), -.14, .0, .04), (-1.70, (.0, .35), -.18, .02, .05), (-1.16, (.08, .385), -.20, .0, .05), (-.72, (.12, .49), -.25, -.05, .05), (-.38, (.20, .62), -.30, -.11, .05)])
    K.jaw(j, W.jawed(AQUA, MAW, MAW, UNDER, 4, SAND), rows=[(-.06, -.60, -.20, .37, .45, .12), (-.55, -.56, -.21, .33, .41, .11), (-1.10, -.51, -.21, .23, .28, .08), (-1.62, -.46, -.20, .17, .21, .06), (-1.80, -.38, -.24, .11, .14, .03)])
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, AQUA), AQUA, DEEP, ABYSS, PIT, fall=-17, slant=-16, s=1.24)
    K.brow(f, PALE, ((.06, -1.06, .39), (.27, -.88, .51), (.55, -.50, .62), (.78, .0, .78)), .120, .085)
    for s in (1, -1):
        W.spot(clay, "Head", f.at((.13 * s, -1.80, .225)), f.R @ A((.4 * s, -.4, 1)), .085, PIT, .02, up=(0, 1, 0))
    W.tube(j, [(0, -.30, -.21), (0, -.80, -.16), (0, -1.36, -.16), (0, -1.58, -.19)], [(.24, .04), (.22, .06), (.14, .05), (.05, .02)], (0, 0, 1), SHINE, part="JawGlow", twin=False)
    W.teeth(f, "HeadFace", [(.46, -.62, -.24), (.34, -1.16, -.18), (.31, -1.62, -.16), (.18, -1.88, -.13)], 7, .062, .34, IVORY, grow=(.62, .9))
    W.teeth(j, "JawFace", [(.36, -.58, -.21), (.25, -1.08, -.21), (.19, -1.56, -.20), (.10, -1.74, -.21)], 7, .056, .28, IVORY, down=(0, 0, 1), grow=(.60, .9))
    W.spike(clay, "HeadFace", [f.at(p) for p in ((.25, -1.80, -.08), (.29, -1.90, -.34), (.26, -1.84, -.64))], (0, -1, 0), .085 * HEAD_K, IVORY, twin=True, tip=.12)
    W.spike(clay, "Jaw", [j.at(p) for p in ((0, -.92, -.48), (0, -.92, -.84), (0, -.62, -1.16))], (1, 0, 0), .17 * HEAD_K, [DEEP, PALE], tip=.12, flat=.45)
    # antlers of coral in a gold socket, fins of skin behind the cheeks
    main = F.curve([(.38, .10, .46), (.86, .40, 1.12), (1.02, .62, 1.86), (.84, .60, 2.50)], 6)
    W.tube(f, [main[0] - (main[1] - main[0]) * .12, main[0] + (main[1] - main[0]) * .42], [(.22, .22), (.20, .20)], (0, -1, 0), GOLD)
    W.spike(clay, "Head", [f.at(p) for p in main], f.R @ A((0, -1, 0)), .165 * HEAD_K, [CORAL[0], CORAL[0], CORAL[1], CORAL[1], CORAL[2], CORAL[2]], twin=True, tip=.12)
    for i, d, l in ((1.5, (.55, -.80, .75), .52), (2.8, (.75, .62, .85), .62), (4.2, (-.70, -.35, 1.0), .48)):
        o = main[int(i)] + (main[int(i) + 1] - main[int(i)]) * (i % 1)
        d = X.unit(d)
        W.spike(clay, "Head", [f.at(p) for p in (o - d * .06, o + d * l * .5, o + d * l + (0, 0, .10))], f.R @ A((0, -1, .3)), .10 * HEAD_K, [CORAL[1], CORAL[2]], twin=True, tip=.12)
    W.fan(clay, "GillL", [[f.at(p) for p in q] for q in (((.50, .02, .34), (1.22, .72, .74)), ((.58, .16, .10), (1.42, .92, .16)), ((.56, .20, -.16), (1.14, .84, -.42)))], (.3, -1, 0), FIN, .06, GOLD, .10, .24, .14, twin=True)


def plate(clay, part, p, up, back, k, gold):
    """one of the plates down its back"""
    W.spike(clay, part, [p - up * .12, p + up * .34 * k + back * .10 * k, p + up * .68 * k + back * .34 * k, p + up * .92 * k + back * .72 * k], X.unit(np.cross(up, back)), .30 * k, GOLD if gold else [DEEP, AQUA, PALE], tip=.12, flat=.34)


def neck_tail(clay):
    skin = lambda i, a: DEEP if a < 40 else AQUA if a < 112 else SAND if i % 2 else CREAM                       # noqa: E731
    for part, i0, i1 in (("Neck", 0, 7), ("Neck2", 7, 14)):
        n = slice(i0, i1 + 1)
        W.limb(clay, part, NECK[n], NAPE[n], [(q * .94, q) for q in THICK[n]], skin, n=10)
        W.joint(clay, part, NECK[i0], WAY[i0], NAPE[i0], (THICK[i0] * .94, THICK[i0]), skin)
        for i in range(i0 + 1, i1 + (part == "Neck2")):
            t = X.unit(WAY[i])
            plate(clay, part, NECK[i] + NAPE[i] * THICK[i] * .92, NAPE[i], -t, (1.25, .72, .96)[i % 3] * (1.12 - .03 * i), i % 3 == 0)
    d = np.gradient(TAIL, axis=0)
    for part, i0, i1 in (("Tail", 0, 5), ("Tail2", 5, 10)):
        n = slice(i0, i1 + 1)
        W.limb(clay, part, TAIL[n], [(0, 0, 1)] * (i1 + 1 - i0), [(q, q * .95) for q in SLIM[n]], skin, n=8)
        for i in range(max(i0, 1), i1):
            plate(clay, part, TAIL[i] + (0, 0, SLIM[i] * .86), X.unit((0, .1, 1)), X.unit(d[i]), (.95, .56, .74)[i % 3] * (1.1 - .04 * i), i % 3 == 0)
    W.joint(clay, "Tail2", TAIL[5], d[5], (0, 0, 1), (SLIM[5], SLIM[5] * .95), skin, n=8)
    e, t = TAIL[-1], X.unit(TAIL[-1] - TAIL[-2])
    x = X.unit(np.cross(t, (0, 0, 1)))
    u = np.cross(x, t)
    for s in (1, -1):                                       # the great fluke
        W.fan(clay, "Tail2", [(e + x * s * .06 - t * .45, e + x * s * 1.75 + t * .75 - u * .10), (e + x * s * .10 - t * .15, e + x * s * 1.45 + t * 1.55), (e + x * s * .06 + t * .10, e + x * s * .30 + t * 1.45 + u * .05)],
              u, FIN, .07, GOLD, .11, .24, .10)


def body(clay):
    W.trunk(clay, "Body", TRUNK, (.0, .14, .30, .48, .66, .84, 1.0), lambda t, a: DEEP if a < 50 else AQUA if a < 105 else SAND if a < 135 else UNDER, n=12)
    W.lay(clay, "Body", TRUNK, [(.12, 70), (.24, 72), (.38, 74), (.50, 74)], [(.16, .06), (.46, .22), (.40, .20), (.10, .05)], AQUA, lift=-.03)
    W.lay(clay, "Body", TRUNK, [(.66, 74), (.76, 74), (.88, 74)], [(.14, .05), (.38, .18), (.10, .05)], AQUA, lift=-.03)
    for i in range(6):                                      # broad scutes under the belly
        W.lay(clay, "Body", TRUNK, [(.03 + .15 * i, 180), (.10 + .15 * i, 180), (.185 + .15 * i, 180)], [(.60, .05), (.86, .11), (.70, .05)], CREAM, both=False, lift=.03)
    for name, (path, half, thick) in FLIPPERS.items():      # flippers: a golden front edge with hooks, two bones, sand below
        own = W.Aside(clay, np.eye(3), (0, 0, 0))
        edge, frame = W.fin(own.clay, "FinL", path, [2 * q for q in half], (0, 0, 1), [DEEP, AQUA, AQUA, PALE], m=6, thick=thick, lead=[GOLD], under=[UNDER, SAND, SAND, CREAM], rays=((-.24, -.16, .84), (.34, .30, .68)), ray=[DEEP, DEEP, AQUA],
                            twin=True, slim=.78)
        for t in (.34, .66):
            _, d, e, o, q = frame(t)
            a = edge(t, -.94)
            W.spike(own.clay, "FinL", [a + e * .10, a - e * .28 + d * .14, a - e * .44 + d * .52], o, .17, GOLD, twin=True, tip=.14)
        own.set({"FinL": name + "L", "FinR": name + "R"})
    # light runs over the edge of the temple's floor and parts into three streams
    t = .5 + .15 / 1.4 / 6
    for s in (1, -1):
        clay.tube("BodyGlow", [(1.72 * s, .45, 5.40), TRUNK.at(t, 58 * s, .06), TRUNK.at(t, 78 * s, .06)], [(.52, .06), (.60, .07), (.60, .07)], TRUNK.out(t, 62 * s), SHINE, n=4)
        for dt, wide, end in ((-.056, .13, 108), (0, .19, 150), (.060, .12, 126)):
            q = np.linspace(72, end, 4)
            clay.tube("BodyGlow", [TRUNK.at(t + dt, a * s, .05) for a in q], [(wide * k, .07) for k in (1.1, 1, .9, .45)], TRUNK.out(t, 100 * s), SHINE, n=4)


def sculpt(b, clay):
    head(b, clay)
    neck_tail(clay)
    body(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    old = K.BM.load(os.path.join(K.ART, "beasts", PID + ".py"), "carved_" + PID)                                 # the ruin is built with the carved one's own tools
    G, T, rock, gold = old.G, old.T, old.ROCK, old.GOLD
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .048)
    c = A((0, .55, 5.22))
    a = (np.arange(12) + .5) * math.pi / 6
    rough = A([1, .90, 1.07, .94, 1.04, .88, 1.05, .96, 1.08, .90, 1.02, .95])
    row = lambda k, z, q=1: c + np.c_[np.sin(a) * k * (rough if q else 1) * .92, np.cos(a) * k * (rough if q else 1) * 1.12, np.full(12, z)]       # noqa: E731
    put("Body", G.solid([row(2.16, -.85), row(2.28, -.30), row(2.06, -.02), [c - (0, 0, .02)]], lambda i, k: G.ink(rock, (.0, .15, .45, .55)[i + 1], .80 - .10 * (k % 2))))
    for r, z in ((1.96, .16), (1.76, .32)):
        put("Body", G.solid([row(r, z - .22, 0), row(r, z, 0), [c + (0, 0, z)]], lambda i, k: G.ink(rock, (.4, .5, .92)[i + 1], 1 - .06 * (k % 2))))
    T.wear(b, "Body", T.ring(c + (0, 0, .33), (0, 0, 1), 1.02, .09, .05, GLOW, 12), GLOW)
    for i in range(6):                                      # six columns, two of them broken
        q, short = math.radians(30 + 60 * i), {1: .62, 4: .40}.get(i)
        put("Body", old.column(c + (math.sin(q) * 1.36, math.cos(q) * 1.52, .30), 3.05 * (short or 1), .29, bool(short), (0, 0) if short else (.03 * math.sin(i * 2), .02)))
    for y0, z0, w in ((-1.72, 5.22, .62), (-2.02, 5.02, .70), (-2.30, 4.82, .78)):       # steps down to the neck
        put("Body", F.bare([F.hull([(x * w, y0 + e, z0 + k) for x in (-1, 1) for e in (-.22, .24) for k in (-.35, .0)])]).paint(lambda c_, n: F.mix(G.ink(rock, .35), G.ink(rock, .95), np.clip(n[:, 2], 0, 1))))
    skin = W.comb(clay, "Body")
    for x, y, z, k, seed in ((1.66, -.95, 5.02, 1.35, 1), (-1.64, 1.35, 5.02, 1.55, 2)):                        # what has grown there
        put("Body", G.coral((x, y, z), (x * .35, .12, 1), k, old.CORAL, 3, seed=seed))
    put("Body", G.vine(skin, [(1.2, -1.1, 5.0), (1.75, .1, 4.6), (1.7, 1.3, 4.5), (1.0, 2.5, 4.8)], .06, old.WEED, 6, seed=3))
    for s in (1, -1):
        for i, y in enumerate(np.linspace(-2.5, 3.2, 7)):   # a line of small lights along the flank
            if abs(y - .45) > 1.1:
                b.solid("BodyGlow", [F.gem(W.touch(clay, "Body", (0, y, 3.62 + .06 * abs(y)), (s, 0, 0)) + (.03 * s, 0, 0), (s, 0, 0), 4, .26 if i % 2 else .18, .08, .07)], GLOW)
        for name, (path, half, _) in FLIPPERS.items():      # a star on each flipper
            q = F.curve(path, 6)
            p, d = q[2] * .5 + q[3] * .5, X.unit(q[3] - q[2])
            o = X.unit(np.cross(d, np.cross((0, 0, 1.0), d)))
            tag = name + ("L" if s > 0 else "R")
            m = A((s, 1, 1))
            b.solid(tag + "Glow", [F.gem(W.touch(clay, tag, p * m, o * m) + o * m * .03, o * m, 4, .46 * half[1], .15, .09)], GLOW)
        for part, i, r in (("Neck", 2, .30), ("Neck", 6, .22), ("Neck2", 8, .26), ("Neck2", 10, .20)):           # lit windows in the neck
            rim, light = X.panel(W.touch(clay, part, NECK[i], (s, 0, 0)) + (.02 * s, 0, 0), (s, 0, 0), r, GLOW, "night", "gold", i, long=1.25)
            put(part, rim)
            put(part + "Glow", light)
    put("Neck", G.neck_rings(W.comb(clay, "Neck"), [NECK[4], NECK[5]], 2, .26, gold, .13))
    T.wear(b, "Neck2", G.collar(W.comb(clay, "Neck2"), NECK[11], NECK[12] - NECK[10], .36, [(0, (9, 46, 78)), (.5, (14, 98, 122)), (1, (38, 172, 172))], gold, hang="tag", size=.95, studs=6, light=GLOW), GLOW)
    T.wear(b, "Head", G.place(G.crown(.46 * HEAD_K, .62 * HEAD_K, gold, points=5, light=GLOW), f.at((0, .04, .57)), f.R @ A((.06, -1, .10)), f.R @ A((.10, .12, 1))), GLOW)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
