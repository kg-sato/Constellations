"""ZephyrDragonfly, version B: a dragon of the air with the wings of a dragonfly. A long flat head from the four calls with two pairs of ribbed horns, a short neck that grows out of a deep
chest, four grabbing claws, a tail in three pieces that swell from ring to ring with light in the gaps. Kept as they are: the four wings of glass panes and the splinters round the lance.
Finely cut are only its things: neck ring, horn cuffs, shoulder plates, cuffs and the lance of light.
    python tools/art/turn.py tools/art/beasts_form/B/ZephyrDragonfly.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _armoured as M  # noqa: E402
import _blocks as K  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "ZephyrDragonfly", "slit", 1.0, 1.0, 3.6, .09
FACE = 4.8
CLOSE = [("ShinFL", 3.6, 12, 50), ("Body", 5.6, 10, 70), ("Tail2", 5.4, 12, 60), ("Tail3", 4.6, 10, 40), ("Body", 6.0, 36, 150)]
POSE = {"LegFL": (20, 0, 0), "ShinFL": (-20, 0, 0), "LegFR": (-16, 0, 0), "LegHL": (-20, 0, 0), "LegHR": (20, 0, 0), "Neck": (8, 0, 10), "Head": (8, 0, 14), "Jaw": (-12, 0, 0), "Tail": (0, 0, 12), "Tail2": (0, 0, 16),
        "Tail3": (0, 0, 14), "WingL": (0, -18, 0), "WingR": (0, 18, 0), "Wing2L": (0, 14, 0), "Wing2R": (0, -14, 0)}
SHADE = .75
SKIN = K.fur((136, 252, 206), (40, 200, 158), (16, 122, 116), (10, 64, 80))
TOP, HIDE, LOW, NIGHT = SKIN(.42), SKIN(), SKIN(-.42), SKIN(-.88)
PLATE = K.fur((236, 255, 250), (172, 224, 220), (104, 172, 182), (60, 116, 134))
PALE, SEA = PLATE(.1), PLATE(-.5)
HORN = (((74, 132, 146), (56, 110, 126), (34, 74, 90)), ((134, 194, 200), (104, 168, 178), (64, 118, 132)), ((206, 244, 238), (176, 222, 218), (120, 172, 174)), ((255, 255, 240), (250, 250, 226), (200, 206, 190)))
BONE = ((255, 255, 244), (250, 250, 226), (204, 208, 190))
GUM, PIT = ((176, 48, 104), (138, 36, 84), (92, 22, 60)), ((14, 40, 54), (8, 28, 42), (4, 18, 30))
LIGHT = (255, 240, 112)
SHINE = (LIGHT,) * 3
P, HEAD_K, TILT, HINGE, GAPE = A((0, -2.45, 5.05)), 1.28, 6, A((0, -.30, -.18)), 26
EYES, LOOK, LONG = A((.40, -.75, .22)), X.unit((.52, -.84, .16)), 1.16
NECK = F.curve([(0, -1.4, 3.85), (0, -1.95, 4.35), (0, -2.35, 4.95)], 4)
LEGS = {"FL": (A(((.62, -1.0, 3.2), (1.10, -1.15, 2.30), (.98, -1.95, 1.95))), .92), "FR": (A(((-.62, -1.0, 3.2), (-1.14, -.95, 2.25), (-1.05, -1.60, 1.70))), .92),
        "HL": (A(((.56, .25, 3.0), (1.02, -.02, 2.02), (.92, -.10, 1.10))), .84), "HR": (A(((-.56, .25, 3.0), (-1.02, .20, 2.05), (-.92, .35, 1.15))), .84)}
TAIL = F.curve([(0, 1.2, 3.35), (.05, 2.4, 2.62), (.35, 3.8, 1.95), (.95, 5.2, 1.70), (1.45, 6.25, 2.35), (1.50, 6.30, 3.65)], 13)
THICK = A([.46, .50, .48, .46, .44, .42, .40, .38, .35, .33, .31, .28, .26, .22])
END, AXIS, FLAT = TAIL[-1], A((0, -.42, .907)), A((0, .907, .42))      # the lance at the end of the tail


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Wing", "Shards", "Lid")):
            empty(p)
    R = K.turn((TILT, 0, 0))
    b.head = Frame(clay, "Head", P, R=R, k=HEAD_K)
    J = K.turn((TILT + GAPE, 0, 0))
    b.jaw = Frame(clay, "Jaw", b.head.at(HINGE) - J @ HINGE * HEAD_K, R=J, k=HEAD_K)
    K.eye_place(b, b.head.at(EYES), R @ LOOK, .35, .20, LOW[1])


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, HIDE, high=.94, long=LONG)
    K.cheeks(f, HIDE, high=.94, long=LONG)
    K.lips(f, TOP, gum=GUM, long=LONG)
    f.add((0, -1.06, -.150), (.20, .70, .02), tone=GUM, bev=0)
    f.add((0, -.42, -.215), (.17, .12, .02), tone=SHINE, part="HeadGlow", bev=0)                                   # light far back in the throat
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, HIDE), HIDE, LOW, NIGHT, PIT, fall=-17, slant=-16, s=.98)
    K.brow(f, TOP, ((.03, -1.16, .28), (.20, -.92, .40), (.48, -.56, .56), (.76, -.06, .68)), .130, .090)
    f.add((0, -1.86, .118), (.165, .10, .095), tone=TOP, bev=.06)                                                   # the nose, two nostrils, two small horns over it
    f.add((.085, -1.970, .130), (.036, .03, .036), (0, -18, 10), PIT, twin=True, bev=0)
    M.thorn(clay, "Head", [f.at(p) for p in ((.10, -1.72, .16), (.125, -1.68, .38), (.11, -1.44, .60))], (1, 0, 0), .095, HORN[1:], slim=(1, .8), twin=True)
    for path, w, rings in ((((.30, .04, .40), (.60, .56, .84), (.72, 1.30, 1.02), (.58, 2.10, 1.62)), .25, (.30, .42, .54, .66)), (((.44, .10, .10), (.92, .60, .28), (1.12, 1.22, .20), (1.04, 1.76, .48)), .18, (.34, .50))):
        side = np.cross(A(path[1]) - A(path[0]), A(path[-1]) - A(path[1]))
        M.prong(clay, "Head", [f.at(p) for p in path], f.R @ side, w, w * 1.08, HORN, 7, (1.1, 1, .92, .80, .62, .38, .05), rings=[(t, HORN[1 if t < .5 else 2]) for t in rings], twin=True)
    # the jaw hangs open, a tongue of light in it, horns at the chin and at its corners
    K.jaw(j, HIDE, long=LONG)
    j.add((0, -.98, -.228), (.18, .56, .02), tone=GUM, bev=0)
    clay.tube("JawGlow", [j.at(p) for p in ((0, -.34, -.17), (0, -.86, -.155), (0, -1.32, -.18), (0, -1.58, -.21))], [(.17, .05), (.16, .055), (.11, .045), (.03, .02)], j.R @ A((0, 0, 1.0)), SHINE)
    M.thorn(clay, "Jaw", [j.at(p) for p in ((.24, -.56, -.38), (.34, -.44, -.62), (.36, -.12, -.86))], (1, 0, 0), .13, HORN[1:], slim=(1, .8), twin=True)
    M.thorn(clay, "Jaw", [j.at(p) for p in ((0, -1.40, -.38), (0, -1.46, -.66), (0, -1.22, -.94))], (1, 0, 0), .13, HORN[1:], slim=(1, .8))
    M.thorn(clay, "HeadFace", [f.at(p) for p in ((.150, -1.78, -.04), (.165, -1.86, -.30), (.150, -1.79, -.54))], (0, -1, 0), .085, (BONE,), slim=(1, .72), twin=True)
    M.thorn(clay, "JawFace", [j.at(p) for p in ((.105, -1.62, -.24), (.110, -1.68, -.02), (.100, -1.62, .15))], (0, -1, 0), .070, (BONE,), slim=(1, .72), twin=True)
    for i in range(5):
        f.add((.225 + .018 * i, -1.52 + .20 * i, -.150), (.028, .056, .078 - .008 * i), (0, 0, -6), BONE, twin=True, part="HeadFace", bev=0)
        j.add((.165 + .018 * i, -1.42 + .19 * i, -.195), (.026, .050, .066 - .006 * i), (0, 0, -6), BONE, twin=True, part="JawFace", bev=0)


def body(clay):
    for y, z, rx, rz, long in ((-1.62, 3.96, .56, .56, .24), (-1.16, 3.74, .80, .82, .28), (-.58, 3.62, 1.00, 1.02, .32), (.12, 3.55, 1.02, 1.03, .34), (.80, 3.45, .82, .78, .32), (1.34, 3.32, .52, .50, .24)):
        clay.ring("Body", (0, y, z), rx, rz, long, (HIDE, HIDE, HIDE, LOW, LOW, NIGHT))
    clay.tube("Body", [(.34, -1.10, 4.16), (.58, -.52, 4.34), (.62, .12, 4.28), (.42, .80, 3.98)], [(.14, .10), (.44, .34), (.46, .34), (.14, .10)], (.2, 0, 1), TOP, twin=True)             # the humps where the wings sit
    for (y, z), way, w in (((-1.62, 3.44), (0, -1, -.6), .46), ((-1.20, 2.98), (0, -.7, -1), .58), ((-.62, 2.66), (0, -.1, -1), .64), ((.04, 2.58), (0, .1, -1), .56)):                       # shields under it
        n = X.unit(way)
        t = X.unit(np.cross((1.0, 0, 0), n))
        t = t if t[1] > 0 else -t
        clay.lock("Body", [A((0, y, z)) - t * .16, A((0, y, z)) + t * .36, A((0, y, z)) + t * .72 + n * .05], n, w, .13, (PALE,), slim=(1, .84))
    for y, z, q in ((-1.12, 4.18, .55), (-.72, 4.40, .85), (-.12, 4.48, 1.15), (.40, 4.36, .80), (.80, 4.08, .52)):    # a row of blades between the wings
        M.thorn(clay, "Body", [(0, y, z - .10), (0, y + .20 * q, z + .42 * q), (0, y + .62 * q, z + .95 * q)], (1, 0, 0), .24 * q + .03, HORN[1:], slim=(1, .8))
    M.bent(clay, "Neck", NECK, [(.52, .54), (.56, .56), (.52, .52), (.47, .48), (.42, .42)], (1.0, 0, 0), HIDE)
    for i in range(4):
        a, d = NECK[i], X.unit(NECK[i + 1] - NECK[i])
        n = np.cross(d, (1.0, 0, 0))
        n = n if n[1] < 0 else -n
        o = a + n * (.55 - .03 * i)
        clay.lock("Neck", [o + d * .62 + n * .03, o + d * .22 + n * .05, o - d * .06 + n * .09], n, .40 - .03 * i, .09, (PALE,), slim=(.92, 1))


def limbs(clay):
    for tag, ((h, k, w), long) in LEGS.items():
        r, d = .33, X.unit(w - k)
        M.thigh(clay, "Leg" + tag, h, k, r, (PALE, HIDE, LOW, LOW))
        M.knee(clay, "Shin" + tag, h, k, w, r * .92, HIDE)
        clay.tube("Shin" + tag, [k, k + (w - k) * .35, k + (w - k) * .75, w + d * .06], [(.26, .26), (.30, .30), (.22, .22), (.24, .24)], (0, -1, .3), [HIDE, HIDE, LOW])
        M.thorn(clay, "Shin" + tag, [k + (0, r * .5, .04), k + (0, .52, .16), k + (0, .86, .36)], (1, 0, 0), .17, HORN[1:], slim=(1, .8))
        clay.add("Shin" + tag, w, (.27, .25, .22), tone=LOW, bev=.08)
        for x in (-1, 0, 1):                                # three hooks and a thumb
            q = A((x * .36, -.45, -.10)) + d * .25
            clay.lock("Shin" + tag, [w + q * .10 + (x * .10, 0, 0), w + q * long, w + q * long * 1.25 + (0, .10, -.34 * long), w + q * long * .75 + (0, .20, -.80 * long)], (1, 0, .1), .145, .125, (HORN[1], HORN[2], BONE), slim=(1, .84, .46))
        q = d * .2 + (0, .42, -.05)
        clay.lock("Shin" + tag, [w, w + q * long * .8, w + q * long * .7 + (0, 0, -.52 * long)], (1, 0, .1), .13, .12, (HORN[2], BONE), slim=(1, .7))


def tail(clay):
    for name, i0, i1 in (("Tail", 0, 5), ("Tail2", 5, 9), ("Tail3", 9, 13)):
        line, size, tone = [], [], []
        for i in range(i0, i1):
            for t, q, c in ((.0, .84, HIDE), (.20, 1.12, HIDE), (.70, 1.12, LOW), (.92, .84, NIGHT)):
                w = (THICK[i] * (1 - t) + THICK[i + 1] * t) * q
                line.append(TAIL[i] * (1 - t) + TAIL[i + 1] * t)
                size.append((w, w * .97))
                tone.append(c)
        d = X.unit(TAIL[i1] - TAIL[i1 - 1])
        M.bent(clay, name, [*line, TAIL[i1] + d * .06], [*size, (THICK[i1] * .84, THICK[i1] * .80)], (1.0, 0, 0), tone)
        for i in range(i0, i1):
            d = X.unit(TAIL[i + 1] - TAIL[i])
            if i:
                M.bent(clay, name + "Glow", [TAIL[i] - d * .05, TAIL[i] + d * .06], [(THICK[i] * .96, THICK[i] * .93)] * 2, (1.0, 0, 0), SHINE)
            up = np.cross((1.0, 0, 0), d)
            up = up if (up[2] > 0 if i < 7 else up[1] > 0) else -up
            o, k = (TAIL[i] + TAIL[i + 1]) / 2 + up * THICK[i] * .98, (1.75, .95, 1.3)[i % 3] * THICK[i]
            M.thorn(clay, name, [o, o + up * k * .50 + d * k * .16, o + up * k * .92 + d * k * .70], (1, 0, 0), .10 + .13 * k, HORN[1:], slim=(1, .8))
    clay.tube("Tail3", [END - AXIS * .30, END + AXIS * .02, END + AXIS * .34], [(.24, .24), (.38, .38), (.26, .26)], (1, 0, 0), PALE)
    for s in (1, -1):
        clay.lock("Tail3", [END + (.16 * s, 0, 0), END + (.62 * s, 0, 0) + AXIS * .34, END + (.96 * s, 0, 0) + AXIS * 1.10], FLAT, .34, .13, (PALE, HORN[3]), slim=(1, .72))


def sculpt(b, clay):
    head(b, clay)
    body(clay)
    limbs(clay)
    tail(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    f, gold = b.head, X.tones("gold")
    K.spark(b, f.at(EYES), f.R @ LOOK, .036)
    ring, slope = (gold[2], gold[1], gold[2], gold[0]), ((0, -.05), (.2, .09), (.8, .09), (1, -.05))
    for path, w in ((((.30, .04, .40), (.60, .56, .84), (.72, 1.30, 1.02), (.58, 2.10, 1.62)), .26), (((.44, .10, .10), (.92, .60, .28), (1.12, 1.22, .20), (1.04, 1.76, .48)), .19)):
        c = F.curve([f.at(p) for p in path], 20)
        d = X.unit(c[4] - c[2])
        M.both(b, "Head", K.sleeve(c[3] - d * .09, c[3] + d * .09, (0, -.4, 1), w * 1.02, w * 1.02, ring, slope))
    # a golden ring round the neck with a stone, a stone set into the throat
    a, z = NECK[1] * .4 + NECK[2] * .6, NECK[2] * .7 + NECK[3] * .3
    d = X.unit(z - a)
    n = np.cross(d, (1.0, 0, 0))
    n = n if n[1] < 0 else -n
    put("Neck", K.sleeve(a, z, n, .56, .60, ring, slope))
    for part, s in zip(("Neck", "NeckGlow"), M.gem((a + z) / 2 + n * .74, n, .15, LIGHT)):
        put(part, s)
    for part, s in zip(("Body", "BodyGlow"), M.gem((0, -1.50, 3.10), (0, -.9, -.45), .25, LIGHT, n=8)):
        put(part, s)
    # three plates over each shoulder with golden rims
    for i, (y, z, q) in enumerate(((-.86, 3.92, 1.0), (-.34, 3.72, .86), (.16, 3.56, .72))):
        rim = [(0, -.36, .34), (0, .30, .36), (.12, .44, -.10), (.10, .10, -.56), (.10, -.36, -.22)]
        for lift, k, col in ((.02, 1.0, lambda c, n: F.mix((96, 176, 184), (206, 246, 236), .55 + .5 * n[:, 2])), (-.03, 1.12, (255, 200, 62))):
            b.solid("Body", F.both(F.hull([(.92 + .05 * i + x + e + lift, y + v * q * k, z + w * q * k) for x, v, w in rim for e in (-.10, .05)] + [(1.08 + .05 * i + lift, y, z - .02)])), col)
    for tag, ((h, k, w), _) in LEGS.items():                # a cuff before every claw
        put("Shin" + tag, K.sleeve(k * .42 + w * .58, k * .16 + w * .84, (0, -1, .3), .27, .27, (gold[2], (24, 60, 72), gold[2], gold[1], gold[2], gold[0]), ((0, -.05), (0, .07), (.3, .05), (.7, .05), (1, .07), (1, -.05))))
    b.solid("Tail3Glow", [F.hull([END + (x * .24, 0, 0) + AXIS * .1 for x in (-1, 1)] + [END + (x * .36, 0, 0) + AXIS * .75 for x in (-1, 1)] + [END + AXIS * 2.35 - FLAT * .30, END + AXIS * .7 + FLAT * .20, END + AXIS * .7 - FLAT * .20])], LIGHT)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
