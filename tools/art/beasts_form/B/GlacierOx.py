"""GlacierOx, version B: a musk ox that carries a glacier. All shoulder, short legs, a coat of long locks that hangs from its flanks almost to the ground and is frozen at the hem. A short
broad head held low, a pale muzzle with a ring, a curtain of hair over the brow, two horns like arms of ice. Finely cut are only its things: the crystals, belt and bell, ropes, ribbons,
lanterns, cuffs and the ring.
    python tools/art/turn.py tools/art/beasts_form/B/GlacierOx.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _hoofs as H  # noqa: E402
from _blocks import A, F, X, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "GlacierOx", "wide", 1.0, 1.0, 3.0, .24
FACE, FACE_AT = 5.4, (0, 0, -.6)
CLOSE = [("ShinFL", 3.6, 8, 45), ("Body", 6.4, 10, 90), ("Body", 7.0, 14, 150), ("Head", 5.6, 22, 30)]
POSE = {"LegFL": (24, 0, 0), "ShinFL": (-20, 0, 0), "LegFR": (-22, 0, 0), "LegHL": (-20, 0, 0), "ShinHL": (18, 0, 0), "LegHR": (20, 0, 0), "Head": (10, 0, 14), "Jaw": (6, 0, 0), "Tail": (0, 0, 20)}
SHADE = .75
FUR = K.fur((206, 134, 84), (156, 90, 56), (104, 56, 42), (66, 34, 32))
WARM, BROWN, DARK = FUR(.35), FUR(.0), FUR(-.45)
CREAM = ((252, 240, 222), (240, 224, 200), (204, 176, 148))
HORN = ((98, 64, 66), (66, 40, 46), (42, 24, 32))
PIT = ((44, 24, 32), (34, 18, 26), (24, 12, 20))
UPPER = [(0, (110, 60, 44)), (.45, (156, 90, 56)), (.80, (196, 126, 80)), (1, (214, 158, 118))]
LOWER = [(0, (92, 50, 40)), (.50, (138, 80, 54)), (.74, (166, 128, 130)), (.88, (176, 210, 244)), (1, (232, 248, 255))]
ICE = [(0, (24, 84, 196)), (.35, (44, 132, 232)), (.65, (112, 196, 252)), (.85, (186, 234, 255)), (1, (240, 252, 255))]
LIGHT, NAVY, METAL = (130, 236, 255), (48, 70, 168), ((226, 150, 36), (255, 200, 62), (255, 232, 138))
P, HEAD_K = A((0, -2.57, 3.05)), 1.42
LOOK, EYES = X.unit((.52, -.85, .04)), A((.49, -.66, .26))
SPINE = [(0, -2.0, 3.10), (0, -1.45, 3.35), (0, -.6, 3.45), (0, .4, 3.15), (0, 1.4, 2.95), (0, 2.2, 2.90), (0, 2.65, 2.75)]
WIDE = [(.86, .84, 1.0), (1.26, 1.18, 1.36), (1.34, 1.24, 1.42), (1.22, .96, 1.16), (1.10, .80, .96), (.98, .74, .82), (.56, .50, .52)]
FRONT, HIND = ((.52, .62), .42, .36), ((.52, .74), .42, .33)
LEGS = {"FL": ((.86, -1.35, 2.55), (.94, -1.50, 1.55), (.96, -1.50, .95), (.98, -1.72)), "FR": ((-.86, -1.35, 2.55), (-.94, -1.12, 1.55), (-.96, -1.02, .95), (-.98, -1.12)),
        "HL": ((.74, 1.75, 2.55), (.88, 1.42, 1.72), (.88, 2.12, 1.08), (.90, 1.90)), "HR": ((-.74, 1.75, 2.55), (-.88, 1.30, 1.72), (-.88, 1.90, 1.08), (-.90, 1.60))}
ARM, THICK = F.curve([(.42, .14, .46), (1.12, .22, .62), (1.92, -.10, .72), (2.42, -.72, 1.12), (2.36, -1.22, 1.86)], 5), (.34, .38, .34, .28, .20, 0)


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Lantern", "Lid")):
            empty(p)
    H.heads(b, clay, P, HEAD_K, 16, (0, -.25, -.26), 9)
    K.eye_place(b, b.head.at(EYES), LOOK, .36, .20, HORN[1])


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    H.face(f, j, "ox", BROWN, WARM, None, lip=CREAM, snout=CREAM)
    # a dark nose over the edge of the pale muzzle
    f.form([(-1.22, .10, .285, .22, .20, .05), (-1.46, -.04, .225, .33, .27, .08), (-1.60, -.06, .13, .29, .22, .06)], HORN)
    clay.tube("Head", [f.at(p) for p in ((.17, -1.36, .20), (.235, -1.54, .12), (.225, -1.63, -.0))], [(.07, .03), (.12, .07), (.08, .04)], f.R @ A((.3, -.6, .5)), HORN, twin=True)
    f.add((.225, -1.645, .040), (.055, .03, .050), (0, 28, 14), PIT, twin=True, bev=0)
    e = K.eye_frame(clay, "Head", f.at(EYES), LOOK, BROWN)
    K.eye_blocks(e, BROWN, WARM, HORN, PIT, fall=-17, slant=-16, s=1.05)
    H.lidlight(e, 1.05)
    K.brow(f, WARM, ((.12, -.98, .40), (.30, -.80, .50), (.56, -.54, .62), (.80, -.16, .64)), .130, .095)
    # a curtain of broad locks falls from the crown over the forehead
    for x, long, w in ((0, 1.0, .20), (.24, .92, .19), (.48, .72, .17)):
        q = [(x * .8, .16, .66), (x, -.20, .80), (x * 1.12, -.20 - .42 * long, .70), (x * 1.18, -.20 - .72 * long, .50)]
        clay.lock("Head", [f.at(p) for p in q], f.R @ A((0, -.3, 1.0)), w * HEAD_K, .10, [H.fade(UPPER, t) for t in (.20, .50, .85)], slim=(1, 1, .7), twin=x > 0)
    H.leaf_ear(f, (.60, .20, .02), (1.42, .46, -.12), (.10, -1, .15), .150, (BROWN, BROWN, WARM, WARM), HORN)
    # the horns: pieces of a glacier, block on block, in one closed piece a side
    line, size, tones = [], [], []
    for i in range(5):
        a, z, last = ARM[i], ARM[i + 1], i == 4
        d = X.unit(z - a)
        line += [a - d * (.30 if i == 0 else 0), a * .45 + z * .55, z + d * (.32 if last else -.02)]
        size += [(THICK[i] * .92,) * 2, (THICK[i] * 1.14,) * 2, (.03 if last else THICK[i + 1] * .90,) * 2]
        tones += [H.fade(ICE, .10 + .20 * i), H.fade(ICE, .22 + .20 * i), H.fade(ICE, .02 + .20 * i)]
    clay.tube("Head", [f.at(p) for p in line], [(w * HEAD_K, t * HEAD_K) for w, t in size], (0, 1, .3), tones[:-1], twin=True, cut=.5)
    for x, y in ((.09, -1.40), (.25, -1.30)):               # the teeth of the lower jaw
        clay.lock("JawFace", [j.at(p) for p in ((x, y, -.36), (x, y, -.29), (x, y, -.22))], (0, -1, 0), .11, .06, (CREAM,), slim=(1, .9), twin=True)
    # the beard
    for x, y, long in ((0, -1.02, 1.0), (.22, -.72, .80)):
        clay.lock("Jaw", [j.at(p) for p in ((x, y, -.50), (x * 1.1, y - .02, -.78), (x * 1.1, y + .08, -.78 - .34 * long), (x, y + .20, -.84 - .62 * long))], (0, -1, 0), .20, .09, [H.fade(LOWER, t) for t in (.30, .55, .92)], twin=x > 0)


def body(b, clay):
    H.trunk(clay, SPINE, WIDE, (-1.75, -1.20, -.60, .05, .70, 1.35, 2.0, 2.45), (WARM, WARM, BROWN, BROWN, DARK, DARK))
    clay.tube("Body", [(0, .20, 3.30), (0, .20, 2.70), (0, .20, 2.05), (0, .20, 1.66)], [(1.00, 2.10), (1.16, 2.28), (1.14, 2.24), (.96, 2.05)], (0, 1, 0), [H.fade(LOWER, t) for t in (.12, .20, .34)], cut=.50)
    # the coat: three rows of long broad locks, the highest over the shoulders; each row lies over the roots of the next
    curl = ((.20, .0, .40), (.02, .04, .34), (-.04, .06, .28))
    ring = lambda n, turn=0: np.arange(n) * 360 / n + turn                                                      # noqa: E731
    for z, y, rx, ry, n, long, stops, t in ((2.62, .24, 1.46, 2.60, 22, 1.72, LOWER, (.40, .64, .94)), (3.10, .20, 1.52, 2.54, 21, 1.72, UPPER, (.12, .36, .66)), (3.62, .10, 1.42, 2.26, 18, 1.62, UPPER, (.40, .66, .96))):
        clay.strands("Body", (0, y, z), rx, ry, ring(n, 90 / n if n % 2 else 0), long, .33, [[H.fade(stops, q + e) for q in t] for e in (0, .05)], back=(0, .02, -1), thick=.10, curl=curl, slim=(1, .90, .46))
    H.brush(clay, "Tail", [(0, 2.40, 3.05), (0, 2.92, 2.92), (0, 3.12, 2.30), (0, 3.10, 1.70)], (.16, .22, .24, .12), .85, UPPER, wide=.20, n=6, rounds=2)


def legs(b, clay):
    ice = tuple(tuple(c) for c in ((150, 216, 255), (70, 158, 244), (30, 92, 200)))
    for tag, places in LEGS.items():
        H.leg(clay, tag, *places, FRONT if tag[0] == "F" else HIND, (WARM, BROWN), (CREAM, CREAM), ice, (1.06, 1.18, .58))


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    legs(b, clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G, _ice as I
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), LOOK, .036)
    # ---- the glacier on its back, light in its cores
    I.bed(b, "Body", (0, -.55, 4.52), (0, .06, 1), 2.35, 8, LIGHT, spread=50, wide=.24, seed=2)
    I.bed(b, "Body", (0, .98, 3.90), (0, .45, 1), 1.45, 6, LIGHT, spread=50, wide=.23, seed=6)
    I.bed(b, "Body", (.84, -1.20, 4.18), (.75, -.12, .9), 1.05, 4, None, True, 46, .23, 4)
    # ---- shards on the horns, ropes round them, a ribbon at the inner one
    for s in (1, -1):
        k = A((s, 1, 1))
        for i, (dx, dy, dz), q in ((1, (.18, .45, .62), .17), (2, (.42, .35, .60), .17), (3, (.60, .05, .42), .13)):
            I.grow(b, "Head", f.at(ARM[i] * k), f.at((ARM[i] + (dx, dy, dz)) * k), q * HEAD_K, low=.25, kids=0)
        for i, w in ((1, .47), (3, .37)):
            a, z = ARM[i], ARM[i + 1]
            d = X.unit(z - a)
            for t in range(3):
                c = a * .9 + z * .1 + d * (.11 * t - .11)
                q = F.loft([c - d * .055, c, c + d * .055], [w * .94, w * (1.10 + .03 * (t == 1)), w * .94], 8, (.12, 0, 1), .5 * t)
                b.solid("Head", H.seat(f, q if s > 0 else F.flip(q)), lambda c_, n: F.mix((112, 78, 60), (232, 206, 164), .5 + .5 * n[:, 2] - .12 * (t % 2)))         # noqa: B023
        p = [f.at((ARM[1] + q) * k) for q in ((.06, .30, .10), (.16, .85, -.02), (.10, 1.25, -.42), (.30, 1.60, -.85))]
        put("Head", G.ribbon(p, .17, [(0, (30, 50, 140)), (.5, (62, 104, 220)), (1, (170, 206, 255))], (0, .4, 1)))
    # ---- the ring in its nose
    put("Head", X.link(f.at((0, -1.66, -.20)), f.R @ A((0, 0, 1.0)), f.R @ A((0, -1, .15)), .56, .52, .062, "gold"))
    # ---- the herdsman's belt over the coat, a cast bell under the throat
    belt, at = H.band(clay, ("Body",), (0, -1.70, 3.05), (0, -.80, .60), .36, (NAVY, METAL[1], METAL[2]), .20, .06, near=2.4)
    put("Body", belt)
    p, out = at((0, -.6, -.8))
    cup, clap = X.bell(p + out * .02 + (0, -.05, -.02), .46)
    clap.c = [A((96, 60, 40), float)] * len(clap.c)
    put("Body", cup, clap)
    # ---- iron cuffs with a stone over the front hooves
    for tag in ("FL", "FR"):
        w = A(LEGS[tag][2], float)
        cuff, at = H.band(clay, ("Shin" + tag,), (w[0], w[1] - .06, .82), (0, 0, 1), .26, ((124, 136, 168), (204, 214, 240), (240, 246, 255)), .05, .04, near=.8)
        p, out = at((0, -1, 0))
        put("Shin" + tag, cuff, K.stone(p + out * .05, out, .12, (120, 226, 255), ((112, 124, 168), (204, 214, 240), (250, 252, 255)), 6))


if __name__ == "__main__":
    H.main(sys.modules[__name__])
