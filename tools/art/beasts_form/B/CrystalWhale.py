"""CrystalWhale, version B "all blocks": a leviathan of glacier ice. Its trunk is laid of large slabs, each in its own blue, cracks of gold light between a few of them, and
narrow pale pleats from the chin to the belly. A ram of a head in steps with a ledge of ice over each eye, a jaw that juts out and carries the tusks; long fins with knuckles on
the front edge, flukes that stand up behind, blocks of ice that circle the root of its tail. Finely cut are only its things: the crystal peak on its shoulders, corals, the windows
in silver on its flanks, the gold bands on its tusks.
    python tools/art/turn.py tools/art/beasts_form/B/CrystalWhale.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _swimmers as W  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "CrystalWhale", "slit", 1.0, 1.0, 4.0, .05
FACE = 6.4
CLOSE = [("Body", 8.4, 10, 90), ("FinL", 7.6, 26, 40), ("Tail", 8.4, 16, 130), ("Jaw", 5.4, 4, 20), ("Body", 10.0, 40, 150)]
POSE = {"Head": (-10, 0, 10), "Jaw": (12, 0, 0), "FinL": (0, 24, 0), "FinR": (0, 20, 0), "Tail": (14, 0, 16)}
SHADE = .75
ICE = K.fur((150, 220, 255), (48, 134, 238), (22, 80, 196), (12, 46, 136))
DEEP, TOP, SIDE, LOW, CLEAR = ICE(-1.0), ICE(-.68), ICE(-.24), ICE(.26), ICE(.68)
PALE = K.fur((250, 254, 255), (218, 238, 253), (160, 200, 240), (96, 148, 214))
BELLY, UNDER = PALE(.10), PALE(-.45)
FROST = ((252, 254, 255), (222, 242, 255), (156, 200, 242))
MOUTH = ((52, 66, 160), (38, 50, 132), (24, 32, 92))
TONGUE = ((132, 158, 240), (104, 132, 224), (74, 96, 180))
PIT = ((14, 22, 66), (8, 14, 48), (6, 10, 36))
GLOW = (255, 208, 84)
SHINE = (GLOW,) * 3
BLADE = [TOP, SIDE, SIDE, LOW, CLEAR, BELLY, FROST]
P, HEAD_K, TILT, HINGE, GAPE = A((0, -2.15, 3.45)), 1.30, -6, A((0, -.15, -.35)), 17
LOOK, EYES = X.unit((.70, -.71, .04)), A((1.22, -1.20, .22))
TRUNK = W.Hull([(0, -2.4, 3.40), (0, -1.4, 3.35), (0, -.2, 3.25), (0, 1.0, 3.25), (0, 2.0, 3.50), (0, 2.9, 3.95)],
               [(1.62, 1.50, 1.42), (2.02, 1.70, 1.74), (2.06, 1.66, 1.74), (1.72, 1.42, 1.42), (1.24, 1.10, 1.04), (.78, .74, .68)], .84)
STEM = W.Hull([(0, 2.5, 3.8), (0, 3.65, 4.10), (0, 4.70, 4.95), (0, 5.25, 6.45)], [(.84, .74), (.70, .62), (.57, .53), (.47, .45), (.40, .39), (.36, .34), (.33, .30)])
UPPER = [(1.18, -.72, -.32), (1.06, -1.55, -.29), (.84, -2.35, -.24), (.50, -2.92, -.20), (0, -3.10, -.18)]
LOWER = [(1.08, -.95, -.42), (1.02, -1.70, -.41), (.84, -2.45, -.40), (.46, -3.06, -.38), (0, -3.22, -.38)]
TUSK = F.curve([(1.02, -2.10, -.62), (1.56, -2.54, -.52), (1.86, -2.86, .04), (1.80, -3.06, .80), (1.46, -3.06, 1.52)], 7)
THIN = (1, .95, .86, .74, .60, .44, .26)                 # the pieces of a tusk
chance = lambda i: math.modf(abs(math.sin(i * 12.99 + 4.1)) * 437.5)[0]                                         # noqa: E731


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith("Lid"):
            empty(p)
    R = K.turn((TILT, 0, 0))
    b.head = Frame(clay, "Head", P, R=R, k=HEAD_K)
    J = K.turn((TILT + GAPE, 0, 0))
    b.jaw = Frame(clay, "Jaw", b.head.at(HINGE) - J @ HINGE * HEAD_K, R=J, k=HEAD_K)
    K.eye_place(b, b.head.at(EYES), R @ LOOK, .50, .27, TOP[1])


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    one = lambda c, h, rot=(0, 0, 0), tone=SIDE, **k: f.add(c, h, rot, tone, twin=False, **k)                   # noqa: E731
    two = lambda c, h, rot=(0, 0, 0), tone=SIDE, **k: f.add(c, h, rot, tone, twin=True, **k)                    # noqa: E731
    bar = lambda a, z, up, w, t, tone=SIDE, **k: f.bar(a, z, up, w, t, tone, **dict(dict(twin=True, bev=.04), **k))         # noqa: E731
    side = lambda m: X.unit((m[0] + .05, -.15 - .5 * max(0, -m[1] - 1.6), 0))                                   # noqa: E731
    # masses: skull, then the ram in three steps
    one((0, -.20, .40), (1.24, .86, .74), tone=TOP)
    one((0, -1.45, .40), (.90, .75, .66), tone=TOP)
    one((0, -2.36, .30), (.84, .52, .58), (4, 0, 0), SIDE, bev=.08)
    one((0, -2.94, .18), (.66, .24, .45), (6, 0, 0), SIDE, bev=.10)
    two((.315, -3.14, .13), (.265, .13, .36), (6, 0, 10), LOW, bev=.06)         # the ram itself: two slabs, the seam of light runs down between them
    one((0, -3.17, .15), (.055, .10, .37), (6, 0, 0), SHINE, part="HeadCore", bev=0)
    # slabs of ice on top in pairs, the front ones under the next, a seam of gold light between them
    for i, (y, z, w, tone) in enumerate(((-2.72, .76, .36, LOW), (-2.16, .94, .42, SIDE), (-1.52, 1.08, .46, TOP), (-.84, 1.20, .50, SIDE), (-.14, 1.24, .50, TOP))):
        two((w + .045, y, z - .02), (w, .42, .10), (11, 8, 0), tone, bev=.04)
        if i < 4:
            one((0, y - .04, z + .045), (.07, .30, .06), (11, 0, 0), SHINE, part="HeadCore", bev=0)
    # flanks of the ram: one large slab a side before the eye, cheeks behind it
    bar((.86, -1.86, .34), (.76, -2.88, .28), (1, -.10, .05), .34, .09, LOW, bev=.05)
    two((1.28, -.20, .52), (.16, .62, .44), (0, 6, 0), SIDE, bev=.05)
    two((1.30, -.10, -.16), (.15, .60, .28), (4, -4, 0), LOW, bev=.05)
    two((1.06, .06, .96), (.28, .54, .16), (4, 32, 0), TOP, bev=.04)
    for i in range(3):                                      # gills of light in the cheek
        y = -.42 + .30 * i
        two((1.47 - .012 * i, y, .22 - .02 * i), (.035, .055, .32 - .04 * i), (8, 2, 0), SHINE, part="HeadGlow", bev=0)
        two((1.45 - .012 * i, y + .14, .22 - .02 * i), (.075, .065, .38 - .04 * i), (8, 2, 0), CLEAR, bev=0)
    # the eye under a ledge of ice in two steps, a cheek bone below it
    e = K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, SIDE)
    K.eye_blocks(e, TOP, TOP, DEEP, PIT, fall=-15, slant=-11, s=1.42)
    bar((.74, -1.98, .60), (1.66, -.70, .90), (.15, -.4, 1), .260, .120, LOW, bev=.06)
    bar((.80, -1.48, .84), (1.44, -.42, 1.04), (.15, -.4, 1), .200, .100, SIDE, bev=.05)
    bar((1.00, -1.90, -.12), (1.50, -.52, -.12), (1, -.4, .1), .130, .12, LOW)
    # roof of the mouth, the lip in pieces of clear ice
    one((0, -1.05, -.27), (1.04, .72, .06), (0, 0, 0), MOUTH, bev=0)
    one((0, -2.25, -.21), (.72, .62, .06), (0, 0, 0), MOUTH, bev=0)
    W.rail(f, [(x + (.07 if x else 0), y - (.05 if x else -.06), z + .12) for x, y, z in UPPER], side, .10, .10, (CLEAR, LOW), bev=.04)
    # the jaw: a floor, beams at the sides and in front, a chin; pleats below that run on in the belly
    j.add((0, -1.35, -.90), (.92, 1.30, .20), tone=TOP)
    j.add((0, -1.10, -.655), (.92, 1.12, .05), tone=MOUTH, bev=0)
    j.add((0, -2.55, -.650), (.56, .45, .05), tone=MOUTH, bev=0)
    j.add((0, -1.55, -.56), (.44, .98, .07), (-3, 0, 0), TONGUE, bev=.04)
    j.add((0, -2.62, -.55), (.24, .22, .06), (6, 0, 0), TONGUE, bev=.04)
    j.bar((1.14, .10, -.72), (1.02, -2.34, -.66), (1, 0, 0), .270, .15, SIDE, twin=True, bev=.05)
    j.bar((1.16, .02, -.52), (1.06, -1.30, -.48), (1, 0, 0), .110, .18, LOW, twin=True, bev=.04)
    j.bar((1.06, -2.14, -.64), (.42, -3.16, -.60), (1, -.62, 0), .240, .14, LOW, twin=True, bev=.05)
    j.add((0, -3.14, -.62), (.48, .17, .24), tone=SIDE, bev=.08)
    j.add((0, -3.16, -.86), (.36, .16, .12), (-14, 0, 0), BELLY, bev=.05)
    for x, y0, z in ((0, -3.12, -1.14), (.35, -3.00, -1.11), (.71, -2.66, -1.04), (1.05, -2.12, -.93)):
        j.bar((x * .84, y0, z + .13), (x, -1.2, z), (x * .5, 0, -1), .155, .10, BELLY if x in (0, .71) else UNDER, twin=x > 0, bev=0)
        j.bar((x, -1.3, z), (x * 1.04, .12, z + .06), (x * .5, 0, -1), .155, .10, BELLY if x in (0, .71) else UNDER, twin=x > 0, bev=0)
    W.teeth(f, "HeadFace", UPPER, 7, .125, .46, FROST)
    W.teeth(j, "JawFace", LOWER, 6, .120, .42, FROST, down=(0, 0, 1))
    # tusks out of the corners of the jaw
    clay.add("Jaw", j.at((1.10, -2.14, -.62)), A((.30, .36, .30)) * HEAD_K, tone=TOP, R=j.R @ K.turn((0, 0, -38)), twin=True, bev=.08)
    clay.horn("Jaw", [j.at(p) for p in TUSK], (0, 1, 0), .245 * HEAD_K, (TOP, SIDE, SIDE, LOW, CLEAR, BELLY, FROST), slim=THIN, twin=True)


def body(clay):
    def tone(t, a, i):                                      # every slab has its own step of blue, darker on the back
        a = abs(a)
        return (DEEP, TOP, SIDE)[min(2, int(chance(i * 7 + a) * 2.2 + a / 62))] if a < 75 else (SIDE, LOW, CLEAR)[min(2, int(chance(i * 5 + a) * 2 + (a > 100)))]
    W.planks(clay, "Body", TRUNK, 12, 4, tone, thick=.22, dip=.05, bev=.06, core=DEEP, skip=lambda t, a: abs(a) > 112)
    W.planks(clay, "Body", TRUNK, 26, 3, lambda t, a, i: BELLY if round(abs(a) * 26 / 360) % 2 else UNDER, thick=.10, dip=.03, bev=0, skip=lambda t, a: abs(a) < 103)
    # slabs along the ridge behind the peak, the front one over the next; a ledge along each shoulder
    for i in range(5):
        W.lay(clay, "Body", TRUNK, (.44 + .11 * i, 0), (.62 + .10 * i, 0), .52 - .07 * i, .15, (LOW, SIDE)[i % 2], both=False, lift=.10 - .015 * i, bev=.05)
    W.lay(clay, "Body", TRUNK, (.08, 52), (.44, 50), .42, .20, SIDE, lift=.06, bev=.07)
    W.lay(clay, "Body", TRUNK, (.36, 47), (.70, 44), .32, .16, LOW, lift=.03, bev=.06)
    for line in (((.30, 73), (.36, 66), (.42, 70), (.50, 62)), ((.56, 92), (.61, 100), (.68, 96), (.73, 103)), ((.70, 62), (.76, 56), (.82, 60))):
        for p, q in zip(line, line[1:]):                    # cracks with gold light in them
            W.lay(clay, "BodyGlow", TRUNK, p, q, .040, .05, SHINE, lift=.05, cut=(-.05, 1.05))


def limbs(clay):
    edge, frame = W.fin(clay, "FinL", [(1.25, -1.0, 2.75), (2.55, -.95, 2.25), (3.95, -.20, 2.35), (5.10, 1.15, 3.05), (5.75, 2.85, 4.25)], [1.44, 2.40, 2.92, 2.72, 2.0, 1.1, .20], (0, 0, 1), BLADE,
                        n=9, thick=.17, lead=[TOP, SIDE, LOW, CLEAR, FROST], rib=[SIDE, LOW, CLEAR], twin=True, bev=.04)
    for i, t in enumerate((.20, .34, .48, .62, .75, .87)):  # knuckles on the front edge
        q = .26 - .024 * i
        p, d, e, o, _ = frame(t)
        clay.add("FinL", edge(t, -.97), (q * 1.1, q * .8, q * .8), tone=(SIDE, LOW, LOW, CLEAR, CLEAR, FROST)[i], R=np.stack([d, e, o], 1) if np.cross(d, e) @ o > 0 else np.stack([d, e, -o], 1), twin=True, bev=.05)
    for t in (.665, .70):                                   # a band of light across it
        clay.bar("FinLGlow", edge(t, -.80), edge(t, .90), frame(t)[3], .040, .17, SHINE, twin=True)
    clay.bar("FinL", (1.30, -1.02, 2.86), (2.45, -.98, 2.40), (.35, 0, 1), .66, .30, TOP, twin=True, bev=.10)
    # the tail: a stem of slabs that rises, two pairs of flukes
    W.planks(clay, "Tail", STEM, 8, 5, lambda t, a, i: UNDER if abs(a) > 170 else (TOP, SIDE, LOW)[min(2, int(chance(i * 3 + abs(a)) * 1.6 + abs(a) / 90))], thick=.13, dip=.04, core=DEEP, bev=.03)
    clay.add("Tail", (0, 5.24, 6.26), (.42, .34, .40), (-24, 0, 0), TOP, bev=.08)
    up, w = (-.25, -.55, .8), 1.92
    W.fin(clay, "Tail", [(.05, 5.10, 6.15), (1.35, 5.30, 7.25), (2.90, 6.20, 7.65), (3.85, 7.45, 7.15)], [.62 * w, w, .95 * w, .60 * w, .10 * w], up, BLADE, n=8, thick=.17,
          lead=[TOP, SIDE, LOW, CLEAR, FROST], rib=[SIDE, LOW, CLEAR], twin=True, bev=.04)
    W.fin(clay, "Tail", [(.05, 5.30, 6.25), (.85, 6.05, 6.85), (1.50, 7.10, 6.85)], [.7, 1.08, .9, .16], up, [SIDE, LOW, CLEAR, FROST], n=5, thick=.17, twin=True)
    mid = A((0, 4.62, 4.95))
    for i in range(11):                                     # the ring: blocks of ice that circle the root of the tail
        a, q = 2 * math.pi * i / 11, (.32, .22, .28, .24)[i % 4]
        d = A((math.sin(a), math.cos(a), 0))
        clay.add("RingGlow" if i % 4 == 1 else "Ring", mid + d * (1.34 + .06 * math.sin(4.1 * i)), (q * 1.35, q * .95, q * .52), (14 * math.sin(3.3 * i), 14 * math.cos(2.1 * i), -math.degrees(a) + 25 * math.sin(5 * i)),
                 SHINE if i % 4 == 1 else (LOW, CLEAR, SIDE, FROST)[i % 3], bev=.05)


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
        for i in (2, 4):                                    # gold where one piece of the tusk goes over into the next
            r = .245 * HEAD_K * THIN[i]
            a, z = (j.at(TUSK[i] + (TUSK[i + 1] - TUSK[i]) * t) for t in (-.06, .34))
            c = K.sleeve(a, z, (0, 1, 0), r, r, [m, l, m, d], steps=((0, -.03), (0, .06), (.35, .09), (.65, .09), (1, .06), (1, -.03)))
            put("Jaw", c if s > 0 else X.mirror(c))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
