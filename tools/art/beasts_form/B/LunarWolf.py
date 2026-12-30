"""LunarWolf, version B "all blocks": the example for fur. A lean wolf with a deep chest and a drawn-up belly; a long narrow snout with wrinkles over bared teeth, slanting
eyes under heavy brows. Its mane is one storm of long bars: four rounds of locks of three bars each that get narrower and lighter towards their ends, and a ruff round the
face. The brush of its tail is laid the same way. Finely cut are only its things: the crescent and its setting, the cloth, the greaves, shackles and chains.
    python tools/art/turn.py tools/art/beasts_form/B/LunarWolf.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE = "LunarWolf", "slit", 1.0, 1.0, 3.5
FACE = 4.4
CLOSE = [("ShinFL", 3.6, 14, 50), ("Body", 6.0, 14, 145), ("Mane", 5.4, 10, 75), ("Tail", 4.6, 12, 60), ("Mane", 5.4, 24, 180)]
POSE = {"LegFL": (28, 0, 0), "ShinFL": (-20, 0, 0), "LegFR": (-26, 0, 0), "LegHL": (-24, 0, 0), "ShinHL": (18, 0, 0), "LegHR": (24, 0, 0), "Head": (12, 0, 24), "Jaw": (-10, 0, 0), "Tail": (0, 0, 22)}
SHADE = .75
FUR = K.fur((242, 245, 255), (204, 210, 240), (140, 140, 206), (88, 80, 166))
WHITE, SILVER, MID, DUSK = FUR(.55), FUR(.12), FUR(-.22), FUR(-.62)      # silver, lighter towards the back, violet towards the ground
INDIGO = ((104, 92, 194), (76, 62, 162), (48, 38, 116))
NIGHT = ((70, 58, 134), (46, 36, 100), (28, 20, 68))
PIT = ((30, 20, 58), (24, 16, 48), (18, 12, 38))
GUM = ((150, 50, 104), (118, 38, 90), (80, 24, 62))
TONGUE = ((250, 120, 170), (232, 88, 146), (180, 56, 110))
TOOTH = ((255, 253, 244), (250, 245, 230), (212, 202, 196))
CLAW = ((255, 238, 164), (236, 194, 98), (176, 124, 56))
LIGHT, VIOLET, IRON, EDGE = (255, 226, 112), (150, 120, 255), (62, 60, 104), (138, 138, 190)
METAL = ((226, 150, 36), (255, 200, 62), (255, 232, 138))
P, HEAD_K, HINGE, GAPE = A((0, -2.92, 4.12)), 1.36, A((0, -.32, -.2)), 24
LOOK, EYES = X.unit((.50, -.85, .16)), A((.40, -.76, .25))
LEGS = {"FL": ((.84, -1.38, 3.12), (1.00, -1.18, 1.92), (1.02, -1.70, .84), (1.05, -2.08)), "FR": ((-.84, -1.38, 3.12), (-1.00, -.74, 1.90), (-1.02, -.92, .84), (-1.05, -1.14)),
        "HL": ((.72, 1.68, 3.20), (.96, 1.18, 1.92), (.92, 2.34, 1.16), (.96, 2.14)), "HR": ((-.72, 1.68, 3.20), (-.96, .92, 1.92), (-.92, 1.86, 1.12), (-.96, 1.60))}


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Crescent", "Lid")):
            empty(p)
    b.head = Frame(clay, "Head", P, k=HEAD_K)
    R = K.turn((GAPE, 0, 0))
    b.jaw = Frame(clay, "Jaw", P + HEAD_K * (HINGE - R @ HINGE), R=R, k=HEAD_K)
    K.eye_place(b, b.head.at(EYES), LOOK, .36, .20, INDIGO[1])


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f = b.head
    one = lambda c, h, rot=(0, 0, 0), tone=SILVER, **k: f.add(c, h, rot, tone, twin=False, **k)                 # noqa: E731
    two = lambda c, h, rot=(0, 0, 0), tone=SILVER, **k: f.add(c, h, rot, tone, twin=True, **k)                  # noqa: E731
    bar = lambda a, z, up, w, t, tone=SILVER, **k: f.bar(a, z, up, w, t, tone, **dict(dict(twin=True, bev=.022), **k))      # noqa: E731
    # four calls: skull with its snout, cheeks, lips, further down the jaw
    K.skull(f, SILVER)
    K.cheeks(f, SILVER)
    K.lips(f, WHITE, gum=GUM)
    one((0, -.92, -.150), (.21, .60, .02), (0, 0, 0), GUM, bev=0)
    one((0, -.50, .530), (.105, .24, .045), (26, 0, 0), INDIGO)
    # the nose: a pad with its own step, two nostrils, the split under it; the soft front of the lip
    one((0, -1.56, -.015), (.205, .13, .105), (0, 0, 0), WHITE, bev=.08)
    one((0, -1.72, .10), (.135, .07, .095), (0, 0, 0), NIGHT, bev=.05)
    one((0, -1.66, .20), (.115, .11, .035), (10, 0, 0), NIGHT)
    two((.075, -1.800, .10), (.032, .035, .035), (0, -20, 0), PIT, bev=0)
    one((0, -1.705, -.03), (.020, .03, .06), (0, 0, 0), NIGHT, bev=0)
    # the eye in one closed frame with its lids; a heavy brow of the skull lies over it
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), LOOK, SILVER), SILVER, INDIGO, INDIGO, NIGHT, fall=-17, slant=-16, s=.98)
    K.brow(f, WHITE, ((.03, -1.06, .31), (.20, -.86, .425), (.46, -.54, .565), (.68, -.18, .64)), .125, .085)
    # the jaw hangs open; gums, three broad locks under the chin
    j = b.jaw
    K.jaw(j, SILVER)
    j.add((0, -.84, -.228), (.185, .50, .02), tone=GUM, bev=0)
    j.coat((0, -.62, -.46), (0, 0, -1), (0, 1, -.1), 3, 1, .19, .46, (MID,), twin=False)
    # tongue and teeth: blocks too, the fangs of two pieces
    j.add((0, -.72, -.17), (.125, .36, .035), (-4, 0, 0), TONGUE, part="JawFace")
    j.add((0, -1.14, -.165), (.105, .14, .035), (10, 0, 0), TONGUE, part="JawFace")
    fang = lambda q, a, z, w, part: q.clay.lock(part, [q.at(p) for p in (a, A(a) * .55 + A(z) * .45, A(a) * .20 + A(z) * .80, z)], (0, -1, 0), w * HEAD_K, w * HEAD_K, (TOOTH,), slim=(1, .62, .28), twin=True)     # noqa: E731
    fang(f, (.165, -1.55, -.04), (.165, -1.60, -.46), .066, "HeadFace")
    fang(j, (.120, -1.40, -.24), (.128, -1.44, .10), .056, "JawFace")
    for i in range(4):
        f.add((.235 + .017 * i, -1.32 + .19 * i, -.155), (.028, .058, .075 - .008 * i), (0, 0, -6), TOOTH, twin=True, part="HeadFace", bev=0)
        j.add((.185 + .017 * i, -1.22 + .17 * i, -.195), (.026, .050, .065 - .006 * i), (0, 0, -6), TOOTH, twin=True, part="JawFace", bev=0)
    f.add((.05, -1.665, -.12), (.036, .026, .055), tone=TOOTH, twin=True, part="HeadFace", bev=0)
    # the ears lie half back: three steps to a point, a rim on both sides of a dark inside
    a, z = A((.43, .14, .46)), A((.78, .74, 1.46))
    up = X.unit((.30, -.80, .45))
    for c, w, t, tone in (((0, .46), .185, .055, SILVER), ((.40, .76), .135, .044, SILVER), ((.70, .92), .080, .033, WHITE), ((.88, 1.0), .040, .022, WHITE)):
        f.bar(a, z, up, w, t, tone, twin=True, part="EarL", cut=c, bev=0)
    side = np.cross(X.unit(z - a), up)
    for s in (-1, 1):
        f.bar(a + side * .155 * s, a + (z - a) * .80 + side * .055 * s, up, .040, .060, WHITE, twin=True, part="EarL", cut=(0, 1), lift=.05, bev=0)
    f.bar(a, z, up, .125, .03, INDIGO, twin=True, part="EarL", cut=(.05, .55), lift=.035, bev=0)
    f.bar(a, z, up, .070, .03, INDIGO, twin=True, part="EarL", cut=(.50, .80), lift=.018, bev=0)


def mane(clay):
    """one storm of broad locks: every round of them grows the same way and lies over the roots of the next, what is under it has nearly its colour"""
    m = lambda y, z: P + (0, y, z)                                                                              # noqa: E731
    clay.tube("Mane", [m(-.30, -.02), m(.10, -.05), m(.70, -.10), m(1.35, -.22), m(2.00, -.42), m(2.42, -.52)], [(.62, .68), (.86, .94), (1.04, 1.16), (1.08, 1.20), (.90, .92), (.62, .64)], (0, 0, 1), MID)
    near, far = ((SILVER, SILVER, WHITE), (MID, SILVER, WHITE)), ((MID, MID, SILVER), (MID, SILVER, SILVER))
    ring = lambda n, turn=0: np.arange(n) * 360 / n + turn                                                      # noqa: E731
    clay.strands("Mane", m(2.08, -.42), .98, 1.00, range(-150, 151, 30), 1.02, .30, far)       # short: the cloth behind it must stay in sight
    clay.strands("Mane", m(1.36, -.20), 1.16, 1.28, ring(12, 15), 1.50, .34, far)
    clay.strands("Mane", m(.68, -.10), 1.10, 1.22, ring(12), 1.75, .34, near)
    clay.strands("Mane", m(.08, -.05), .92, 1.00, [-14, 14, *range(60, 301, 24)], 1.75, .29, near)
    # the ruff round the face: shorter, laid back along the neck
    clay.strands("Mane", m(-.24, -.06), .76, .84, [0, *range(66, 297, 23)], 1.30, .19, ((SILVER, WHITE),), curl=((.60, .06, .50), (.10, .14, .50)), slim=(1, .60))


def body(b, clay):
    one = lambda c, h, rot=(0, 0, 0), tone=SILVER, **k: clay.add("Body", c, h, rot, tone, **k)                   # noqa: E731
    two = lambda c, h, rot=(0, 0, 0), tone=SILVER, **k: clay.add("Body", c, h, rot, tone, twin=True, **k)        # noqa: E731
    # the trunk: deep at the chest, drawn up at the belly; the night lies on its back
    fur, night = (SILVER, SILVER, SILVER, MID, MID, MID), (INDIGO, INDIGO, SILVER, SILVER, MID, MID)
    if getattr(K, "VOXEL", 0):                          # in the look of the game: one clean closed trunk with its neck, its rows stand in _bare_dogs.py
        import _bare_dogs
        _bare_dogs.trunk(clay, PID, SILVER)
    for y, z, rx, rz, long, tilt, tones in () if getattr(K, "VOXEL", 0) else ((-1.80, 3.46, .82, 1.00, .34, 0, fur), (-1.20, 3.32, .98, 1.16, .36, 0, fur), (-.55, 3.28, 1.00, 1.12, .38, 4, night), (.10, 3.37, .90, .90, .36, 9, night),
                                            (.74, 3.48, .78, .68, .36, 6, night), (1.36, 3.52, .84, .64, .34, 0, night), (1.92, 3.48, .84, .66, .32, -6, night), (2.32, 3.42, .62, .54, .18, -10, night)):
        clay.ring("Body", (0, y, z), rx, rz, long, tones, tilt, thick=.14)
    for i in range(6) if not getattr(K, "VOXEL", 0) else ():         # the torn lower edge of the night
        clay.hair("Body", (.80 - .02 * i, -.42 + .42 * i, 3.98 - .02 * i), (1, 0, .42), (0, .35, -1), .34, .34 + .16 * (i % 2), INDIGO, 4)
    if not getattr(K, "VOXEL", 0):
        two((.40, 2.34, 3.20), (.30, .22, .40), (10, 0, -16), MID, bev=.06)
    # long hair: a crest down the spine, a fringe under the chest and before the thigh
    if not getattr(K, "VOXEL", 0):                          # in the look of the game the mane of _manes.py lies over them, only single leaves looked out
        clay.strands("Body", (0, -.42, 3.34), .94, 1.02, range(-70, 71, 35), .74, .30, ((INDIGO, DUSK, MID), (INDIGO, MID, SILVER)))
    for i in range(6) if not getattr(K, "VOXEL", 0) else ():
        clay.hair("Body", (.52, -1.55 + .34 * i, 2.40 + .05 * max(0, i - 2) ** 2), (.45, 0, -1), (0, .8, -.6), .26, .55 - .04 * i, MID if i % 2 else DUSK, 10)
    ring = lambda n, turn=0: np.arange(n) * 360 / n + turn                                                      # noqa: E731
    # ---- the brush of the tail: a core of four bars, rounds of locks that flow to its end and turn into night
    line = [A(q, float) for q in ((0, 2.10, 3.46), (.10, 3.00, 3.70), (.42, 3.85, 3.44), (.80, 4.70, 3.42), (1.00, 5.30, 3.72))]
    clay.tube("Tail", line, [(.26, .24), (.36, .33), (.40, .37), (.32, .30), (.14, .13)], (0, 0, 1), [MID, MID, DUSK, INDIGO])
    flow = ((.58, .0, .40), (.10, .02, .34), (-.10, .0, .26))
    for i, (r, long, tones) in enumerate(((.30, 1.45, ((MID, SILVER, WHITE),)), (.42, 1.55, ((MID, SILVER, WHITE), (MID, SILVER, SILVER))), (.46, 1.55, ((SILVER, SILVER, DUSK), (MID, SILVER, DUSK))),
                                          (.42, 1.45, ((DUSK, DUSK, INDIGO), (MID, DUSK, INDIGO))), (.26, 1.10, ((DUSK, INDIGO, NIGHT),)))):
        k = i * .80
        n = min(int(k), 3)
        clay.strands("Tail", line[n] + (line[n + 1] - line[n]) * (k - n) + (0, .06, 0), r, r, ring(7, 26 * (i % 2)), long, .23, tones, back=line[n + 1] - line[n], curl=flow, thick=.05)


def legs(b, clay):
    for tag, (h, k, w, (fx, fy)) in LEGS.items():
        clay.leg(tag, h, k, w, (fx, fy), (WHITE, SILVER, MID, DUSK, (INDIGO, NIGHT)), tuft=not getattr(K, "VOXEL", 0))
        if not getattr(K, "VOXEL", 0):
            clay.coat("Shin" + tag, A(w) + (0, .24, .10), (0, 1, 0), (0, .3, -1), 2, 1, .18, .34, (INDIGO,), twin=False)
        clay.paw("Shin" + tag, fx, fy, (-.345, -.115, .115, .345), .104, NIGHT, CLAW, GUM, wide=.44, hook=2.1)


def sculpt(b, clay):
    head(b, clay)
    if not getattr(K, "VOXEL", 0):
        mane(clay)
    body(b, clay)
    legs(b, clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G, _moon
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    iron = lambda c, n: F.mix(IRON, EDGE, np.clip(.4 + .6 * n[:, 2], 0, 1))                                     # noqa: E731
    K.spark(b, f.at(EYES), LOOK, .036)
    # ---- the setting of the crescent on its brow, a drop of light in it
    b.solid("Head", [(q * HEAD_K + P, t) for q, t in [F.hull([(.10, -.52, .66), (.16, -.20, .68), (0, -.64, .62), (0, -.30, 1.02), (.05, -.05, .74)], True)]], iron)
    put("HeadGlow", K.stone(f.at((0, -.60, .72)), (0, -1, .55), .10, LIGHT, METAL))
    # ---- the cloth of a king over its loins, a moon on each side
    cloth, side = K.drape(clay.edges("Body", .10, 1.26), .12, 1.26, 3.60, 3.18, .06, (84, 68, 176), METAL[1], .11)
    put("Body", cloth)
    for s in (1, -1):
        b.solid("Body", [_moon.crescent((s * (side + .08), .69, 3.62), (-s, 0, 0), .20, .075, .04, 250, 0, 8)], (255, 226, 130))
    # ---- greaves on the forelegs with a violet stone; a broken shackle with its chain on two legs
    for tag in ("FL", "FR"):
        k, w = (A(q, float) for q in LEGS[tag][1:3])
        a, z = k * .56 + w * .44, k * .12 + w * .88
        put("Shin" + tag, K.sleeve(a, z, (0, -1, 0), .235, .27, [INDIGO[2], METAL[1], INDIGO[1], METAL[1], METAL[2], METAL[0]], ((0, -.05), (0, .08), (.16, .08), (.84, .06), (1, .07), (1, -.05))))
        d = X.unit(z - a)
        n = X.unit(A((0, -1.0, 0)) + d * d[1])
        put("Shin" + tag, X.plate(a + n * .33 - d * .10, n, d, .20, .74, METAL, .06, .20, False), K.stone((a + z) / 2 + n * .40, n, .10, VIOLET, METAL))
    for tag, s, links in (("FL", 1, 4), ("HR", -1, 3)):
        w = A(LEGS[tag][2], float)
        c = w + (0, .02, -.16 if s > 0 else -.12)
        put("Shin" + tag, K.sleeve(c + (0, 0, .10), c - (0, 0, .10), (0, -1, 0), .27, .29, [IRON, EDGE, EDGE, IRON], ((0, -.05), (0, .10), (1, .10), (1, -.05))))
        b.solid("Shin" + tag, [*_moon.chain(c + (.46 * s, -.02, -.10), (.25 * s, -.05, -1), links, .15, .045)], iron)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
