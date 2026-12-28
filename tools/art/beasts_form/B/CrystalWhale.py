"""CrystalWhale, version B "all blocks": a leviathan of ice from few closed pieces. A ram of a head with a seam of gold light down its middle and a ledge of ice over each eye, a jaw
that juts out and carries the tusks; pale pleats from the chin to the belly; long fins with knuckles on the front edge, flukes that stand up behind, pieces of ice that circle the
root of its tail. Finely cut are only its things: the crystal peak on its shoulders, corals, the windows in silver on its flanks, the gold bands on its tusks.
    python tools/art/turn.py tools/art/beasts_form/B/CrystalWhale.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _swimmers as W  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "CrystalWhale", "slit", 1.0, 1.0, 4.0, .05
FACE = 6.4
CLOSE = [("Body", 8.4, 10, 90), ("FinL", 7.6, 26, 40), ("Tail", 8.4, 16, 130), ("Jaw", 5.4, 4, 20), ("Body", 10.0, 40, 150)]
POSE = {"Head": (-10, 0, 10), "Jaw": (12, 0, 0), "FinL": (0, 24, 0), "FinR": (0, 20, 0), "Tail": (14, 0, 16)}
SHADE = .75
ICE = K.fur((150, 220, 255), (48, 134, 238), (22, 80, 196), (12, 46, 136))
DEEP, TOP, SIDE2, SIDE, LOW, CLEAR = ICE(-1.0), ICE(-.62), ICE(-.02), ICE(-.22), ICE(.34), ICE(.80)
PALE = K.fur((250, 254, 255), (218, 238, 253), (160, 200, 240), (70, 132, 214))
BELLY, PLEAT, UNDER = PALE(.10), PALE(.10), ICE(-.10)
FROST = ((252, 254, 255), (222, 242, 255), (156, 200, 242))
MOUTH = ((52, 66, 160), (38, 50, 132), (24, 32, 92))
TONGUE = ((132, 158, 240), (104, 132, 224), (74, 96, 180))
PIT = ((14, 22, 66), (8, 14, 48), (6, 10, 36))
GLOW = (255, 208, 84)
SHINE = (GLOW,) * 3
BLADE = [TOP, SIDE, LOW, LOW, CLEAR, BELLY, BELLY]
P, HEAD_K, TILT, HINGE, GAPE = A((0, -2.15, 3.45)), 1.30, -6, A((0, -.15, -.35)), 17
LOOK, EYES = X.unit((.70, -.71, .04)), A((1.14, -1.26, .21))
TRUNK = W.Hull([(0, -2.4, 3.40), (0, -1.4, 3.35), (0, -.2, 3.25), (0, 1.0, 3.25), (0, 2.0, 3.50), (0, 2.9, 3.95)],
               [(1.62, 1.50, 1.42), (2.02, 1.70, 1.74), (2.06, 1.66, 1.74), (1.72, 1.42, 1.42), (1.24, 1.10, 1.04), (.78, .74, .68)], .84)
STEM = W.Hull([(0, 2.5, 3.8), (0, 3.65, 4.10), (0, 4.70, 4.95), (0, 5.25, 6.45)], [(.84, .74), (.70, .62), (.57, .53), (.47, .45), (.40, .39), (.36, .34), (.33, .30)])
UPPER = [(1.18, -.72, -.32), (1.06, -1.55, -.29), (.84, -2.35, -.24), (.50, -2.92, -.20), (0, -3.10, -.18)]
LOWER = [(1.08, -.95, -.42), (1.02, -1.70, -.41), (.84, -2.45, -.40), (.46, -3.06, -.38), (0, -3.22, -.38)]
TUSK = F.curve([(1.02, -2.10, -.62), (1.56, -2.54, -.52), (1.86, -2.86, .04), (1.80, -3.06, .80), (1.46, -3.06, 1.52)], 7)
SKULL = [(.68, -.30, 1.00, 1.16, .84, .24), (.12, -.38, 1.18, 1.26, .92, .28), (-.66, -.36, 1.18, 1.14, .90, .28), (-1.24, -.33, 1.10, .96, .84, .26), (-2.00, -.27, .98, .92, .78, .26), (-2.70, -.21, .80, .84, .68, .25),
         (-3.12, -.14, .60, .64, .52, .20), (-3.25, -.02, .44, .46, .36, .10)]


def prepare(b, clay):
    W.start(b, clay, P, HEAD_K, TILT, HINGE, GAPE, EYES, LOOK, TOP[1], .50, .27)


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    # four calls: the ram in one piece with the skull, its underside is the roof of the mouth
    K.skull(f, W.jawed(SIDE, MOUTH, rows=7), rows=SKULL)
    K.cheeks(f, SIDE, rows=[(-1.56, (.30, .98), -.36, .02, .09), (-1.06, (.30, 1.30), -.46, .10, .13), (-.66, (.30, 1.50), -.56, .60, .17), (.24, (.30, 1.50), -.62, .64, .17), (.66, (.30, 1.20), -.50, .44, .14)])
    W.lips(f, LOW, DEEP, [(-3.20, (.0, .42), -.24, -.04, .06), (-2.90, (.0, .70), -.27, .0, .07), (-2.30, (.20, .97), -.32, -.03, .08), (-1.50, (.30, 1.14), -.40, -.10, .08), (-.86, (.30, 1.26), -.46, -.18, .07)])
    K.jaw(j, W.jawed(SIDE, MOUTH, LOW, BELLY, 5, BELLY), rows=[(.14, -1.16, -.36, 1.12, 1.22, .26), (-.90, -1.16, -.38, 1.08, 1.20, .25), (-1.90, -1.10, -.38, .98, 1.10, .23), (-2.70, -1.02, -.37, .72, .84, .20), (-3.14, -.92, -.36, .46, .56, .15), (-3.28, -.80, -.42, .34, .42, .08)])
    # the seam of gold light: down the middle of the head and over its front
    W.tube(f, [(0, .30, 1.19), (0, -.66, 1.20), (0, -1.20, 1.12), (0, -2.00, 1.00), (0, -2.70, .82), (0, -3.10, .62)], [(.03, .05), (.075, .05), (.075, .05), (.075, .05), (.075, .05), (.065, .05)], (0, -.1, 1), SHINE, part="HeadCore", twin=False, n=4)
    W.tube(f, [(0, -3.10, .60), (0, -3.23, .44), (0, -3.26, .06)], [(.065, .05), (.065, .05), (.030, .04)], (0, -1, .3), SHINE, part="HeadCore", twin=False, n=4)
    # a black eye with a gold light under a ledge of ice; gills of light in the cheek
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, SIDE), SIDE, TOP, TOP, PIT, fall=-15, slant=-14, s=1.40)
    K.brow(f, CLEAR, ((.72, -2.02, .58), (1.06, -1.72, .74), (1.46, -1.02, .96), (1.58, -.34, 1.06)), .24, .14)
    for i in range(3):
        y, h = -.20 + .26 * i, .30 - .05 * i
        W.tube(f, [(1.49, y - .04, .02 + h), (1.51, y, .02), (1.49, y + .05, .02 - h)], [(.022, .05), (.058, .06), (.022, .05)], (1, 0, 0), SHINE, part="HeadGlow", n=4)
    # the tongue, the pleats of the throat, teeth like icicles
    W.tube(j, [(0, -.30, -.37), (0, -1.60, -.31), (0, -2.70, -.34)], [(.44, .06), (.50, .09), (.26, .06)], (0, 0, 1), TONGUE, twin=False)
    for x, y, out in ((.0, -2.96, (0, 0, -1)), (.36, -2.86, (0, 0, -1)), (.72, -2.48, (.2, 0, -1)), (1.03, -1.90, (1, 0, -1))):
        z = -1.12 if x < .8 else -.98
        W.tube(j, [(x * .86, y, z + .10), (x, y + .70, z), (x * 1.02, -.60, z - .02), (x * 1.02, .22, z + .02)], [(.06, .04), (.135, .08), (.145, .085), (.12, .06)], out, PLEAT, twin=x > 0, n=4)
    W.teeth(f, "HeadFace", UPPER, 7, .150, .50, FROST)
    W.teeth(j, "JawFace", LOWER, 6, .140, .46, FROST, down=(0, 0, 1))
    # tusks out of the corners of the jaw
    W.tube(j, [(.86, -1.86, -.70), (1.14, -2.18, -.64), (1.34, -2.38, -.60)], [(.26, .24), (.33, .32), (.27, .26)], (0, 0, 1), TOP)
    W.spike(clay, "Jaw", [j.at(p) for p in TUSK], (0, 1, 0), .25 * HEAD_K, [TOP, SIDE, LOW, CLEAR, FROST, FROST, FROST], twin=True, tip=.20, full=1.6)


def body(clay):
    W.trunk(clay, "Body", TRUNK, (.0, .16, .34, .52, .70, .86, 1.0), lambda t, a: UNDER if a > 100 else TOP if a < 30 else SIDE if a < 60 else SIDE2, n=12)
    for a in (172.5, 157.5, 142.5, 127.5, 112.5, 100):      # pleats from the throat to the belly, blue in the furrows: they bend where the trunk bends
        q = .20 if a > 105 else .13
        W.lay(clay, "Body", TRUNK, [(t, a) for t in (.0, .16, .34, .52, .70, .86)], [(q * k, .07) for k in (.80, 1, 1, .86, .60, .22)], PLEAT, lift=.045, n=4)
    # a shoulder of ice on each side, shields down the back behind the peak
    W.lay(clay, "Body", TRUNK, [(.06, 50), (.24, 48), (.46, 46), (.70, 42)], [(.14, .06), (.44, .20), (.36, .18), (.08, .04)], LOW, lift=-.05)
    for i in range(4):
        W.lay(clay, "Body", TRUNK, [(.46 + .13 * i, 0), (.55 + .13 * i, 0), (.66 + .12 * i, 0)], [(.40 - .06 * i, .05), (.50 - .07 * i, .13), (.34 - .05 * i, .06)], (LOW, SIDE)[i % 2], both=False, lift=.05)
    for line in (((.31, 72), (.38, 65), (.44, 71), (.52, 63)), ((.70, 66), (.77, 59), (.84, 65))):
        W.lay(clay, "BodyGlow", TRUNK, line, [(.022, .05), (.05, .06), (.05, .06), (.022, .05)][:len(line) - 1] + [(.022, .05)], SHINE, n=4)       # a crack with gold light in it


def limbs(clay):
    edge, frame = W.fin(clay, "FinL", [(1.25, -1.0, 2.75), (2.55, -.95, 2.25), (3.95, -.20, 2.35), (5.10, 1.15, 3.05), (5.75, 2.85, 4.25)], [1.60, 2.50, 2.92, 2.72, 2.0, 1.1, .24], (0, 0, 1), BLADE,
                        m=7, thick=.19, lead=[SIDE, SIDE, LOW, CLEAR, BELLY], rays=((-.34, -.30, .84), (.26, .26, .70)), twin=True)
    for i, t in enumerate((.22, .38, .54, .69, .83)):       # knuckles on the front edge
        q, (_, d, e, o, _) = .30 - .034 * i, frame(t)
        clay.tube("FinL", [edge(t, -1) - d * q * 1.6 + e * .20, edge(t, -1) - d * q * .5 + e * .06, edge(t, -1) + d * q * .5 + e * .06, edge(t, -1) + d * q * 1.6 + e * .20],
                  [(q * .5, q * .4), (q * .95, q * .85), (q * .95, q * .85), (q * .5, q * .4)], o, (SIDE, LOW, LOW, CLEAR, BELLY)[i], twin=True)
    clay.tube("FinLGlow", [edge(.66, -.86), edge(.66, 0), edge(.66, .97)], [(.06, .19), (.06, .22), (.05, .09)], frame(.66)[3], SHINE, twin=True, n=4)      # one band of light across it
    clay.tube("FinL", [(1.10, -.96, 2.92), (1.80, -.94, 2.62), (2.95, -.78, 2.24)], [(.60, .30), (.62, .36), (.24, .16)], (.35, 0, 1), SIDE, twin=True)
    # the tail: a stem in one piece that rises, two pairs of flukes
    W.trunk(clay, "Tail", STEM, (.0, .2, .4, .6, .8, 1.0), lambda t, a: UNDER if a > 140 else TOP if a < 40 else SIDE, n=8, ends=(.9, .8))
    up, w = (-.25, -.55, .8), 1.92
    W.fin(clay, "Tail", [(.0, 5.10, 6.05), (1.35, 5.30, 7.25), (2.90, 6.20, 7.65), (3.85, 7.45, 7.15)], [.66 * w, w, .95 * w, .60 * w, .10 * w], up, BLADE, m=6, thick=.18,
          lead=[SIDE, SIDE, LOW, CLEAR, BELLY], rays=((-.30, -.30, .80), (.25, .25, .66)), twin=True)
    W.fin(clay, "Tail", [(.0, 5.30, 6.15), (.85, 6.05, 6.85), (1.50, 7.10, 6.85)], [.76, 1.08, .9, .16], up, [SIDE, LOW, CLEAR, BELLY], m=4, thick=.20, twin=True)
    clay.tube("Tail", [(0, 4.98, 5.80), (0, 5.24, 6.30), (0, 5.36, 6.66)], [(.34, .32), (.44, .38), (.20, .16)], (0, -1, .4), TOP)
    mid = A((0, 4.62, 4.95))
    for i in range(11):                                     # the ring: pieces of ice that circle the root of the tail
        a, q = 2 * math.pi * i / 11, (.32, .22, .28, .24)[i % 4]
        d, s = A((math.sin(a), math.cos(a), 0)), A((math.cos(a), -math.sin(a), .22 * math.sin(3.3 * i)))
        p = mid + d * (1.34 + .06 * math.sin(4.1 * i))
        clay.tube("RingGlow" if i % 4 == 1 else "Ring", [p - s * q * 1.35, p - s * q * .5, p + s * q * .6, p + s * q * 1.35], [(q * .4, q * .24), (q * .95, q * .52), (q * .85, q * .50), (q * .3, q * .2)], (0, 0, 1),
                  SHINE if i % 4 == 1 else (LOW, CLEAR, SIDE, BELLY)[i % 3])


def sculpt(b, clay):
    head(b, clay)
    body(clay)
    limbs(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G
    from beasts import _ice as I
    f, j = b.head, b.jaw
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .055)
    top = W.touch(clay, "Body", (0, -.55, 4), (0, 0, 1))[2]
    I.bed(b, "Body", (0, -.55, top - .12), (0, -.04, 1), 2.05, 7, GLOW, spread=52, wide=.25, seed=2)
    reef = [(0, (196, 112, 36)), (.55, (255, 190, 66)), (1, (255, 236, 160))]
    way = X.unit((-1, .2, .75))
    put("Body", G.coral(W.touch(clay, "Body", (-1.70, .75, 3.95), way), way, 1.0, reef, 5, 3, (255, 255, 246)))
    way = f.R @ X.unit((.55, .10, 1))
    put("Head", G.coral(W.touch(clay, "Head", f.at((.80, .10, 1.10)), way), way, .95, reef, 5, 2, (255, 255, 246)))
    for s in (1, -1):
        for y, z, r, i in ((-.62, 3.42, .48, 3), (.50, 3.36, .38, 4), (1.42, 3.55, .28, 5)):
            frame, light = X.panel(W.touch(clay, "Body", (0, y, z), (s, 0, 0)), (s, 0, 0), r, GLOW, ((14, 48, 140), (30, 98, 210), (120, 200, 252)), "silver", i, long=.9)
            put("Body", frame)
            put("BodyGlow", light)
        d, m, l = X.tones("gold")
        for i in (2, 4):                                    # gold bands round the tusk
            r = .25 * HEAD_K * (1 - ((i + .15) / 7) ** 1.6 * .80)
            a, z = (j.at(TUSK[i] + (TUSK[i + 1] - TUSK[i]) * t) for t in (-.06, .36))
            c = K.sleeve(a, z, (0, 1, 0), r, r, [m, l, m, d], steps=((0, -.03), (0, .06), (.35, .09), (.65, .09), (1, .06), (1, -.03)))
            put("Jaw", c if s > 0 else X.mirror(c))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
