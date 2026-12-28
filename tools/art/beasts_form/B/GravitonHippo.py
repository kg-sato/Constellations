"""GravitonHippo, version B "all blocks": the hippo that bends gravity. A wall of a body in one closed piece on four pillars, the head thrown up, the maw open like a gate: a broad square
muzzle, thick lips of rose, a tongue, great tusks, eyes that stand high on the skull. Finely cut are only its things: the slabs of the temple that hover over its back, the black hole in its
throat, the whirl in a round window on each flank, plates, shackles with chains that hang upwards, gold rings on the tusks.
    python tools/art/turn.py tools/art/beasts_form/B/GravitonHippo.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _heavy as H  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "GravitonHippo", "wide", 1.0, 1.0, 2.7, .16
FACE = 5.6
CLOSE = [("ShinFL", 4.2, 12, 50), ("Body", 6.4, 8, 90), ("Body", 6.4, 16, 160), ("Head", 5.4, 4, 90)]
POSE = {"LegFL": (22, 0, 0), "ShinFL": (-16, 0, 0), "LegFR": (-22, 0, 0), "LegHL": (-22, 0, 0), "ShinHL": (16, 0, 0), "LegHR": (22, 0, 0), "Head": (8, 0, 14), "Jaw": (-26, 0, 0), "Tail": (0, 0, 20)}
SHADE = .75
SKIN = K.fur((180, 194, 240), (128, 144, 210), (80, 86, 158), (50, 52, 108))
TOP, HIDE, LOW, NIGHT = SKIN(.36), SKIN(), SKIN(-.40), SKIN(-.80)
PINK, ROSE = ((255, 190, 212), (246, 156, 190), (204, 104, 150)), ((244, 122, 164), (224, 94, 142), (164, 54, 104))
MAW, PIT = ((170, 44, 96), (140, 32, 80), (94, 20, 56)), ((34, 28, 66), (28, 22, 54), (20, 15, 40))
BONE, GOLDEN = ((255, 253, 242), (250, 242, 224), (206, 188, 184)), (255, 190, 62)
GLOW, STONE = (255, 170, 50), ((40, 38, 70), (84, 82, 126), (158, 156, 204))
P, HEAD_K, HINGE, TILT, GAPE = A((0, -2.05, 3.55)), 1.30, (0, -.18, -.22), -11, 56
SIGHT, EYES = X.unit((.46, -.88, .10)), A((.70, -.80, .90))
LEGS = {"FL": ((1.18, -1.25, 2.30), (1.38, -1.36, 1.36), (1.38, -1.42), .60), "FR": ((-1.18, -1.25, 2.30), (-1.38, -1.10, 1.34), (-1.38, -1.04), .60),
        "HL": ((1.10, 1.80, 2.30), (1.32, 1.46, 1.36), (1.32, 1.80), .60), "HR": ((-1.10, 1.80, 2.30), (-1.32, 1.70, 1.36), (-1.32, 2.08), .60)}
BACK = [(0, 2.75, 2.66), (0, 2.30, 2.64), (0, 1.55, 2.60), (0, .55, 2.60), (0, -.50, 2.72), (0, -1.20, 2.86), (0, -1.75, 2.98), (0, -2.15, 3.05)]
ROUND = [(.72, .66, .66), (1.26, 1.00, 1.00), (1.66, 1.18, 1.28), (1.76, 1.22, 1.44), (1.70, 1.32, 1.42), (1.62, 1.34, 1.30), (1.34, 1.16, 1.10), (1.02, .92, .92)]
# the head has its own sections: a skull with high eyes, a bridge that sinks, a muzzle as broad as a gate; the jaw is a trough
HEAD = dict(skull=[(.66, -.36, .58, .60, .44, .13), (.30, -.42, .74, .76, .54, .17), (-.30, -.30, .74, .74, .52, .16), (-.78, -.10, .60, .62, .44, .13), (-1.18, -.06, .54, .70, .52, .14), (-1.62, -.06, .60, .88, .66, .16),
                   (-2.06, -.05, .56, .86, .62, .16), (-2.32, .0, .44, .68, .46, .13)],
            cheek=[(-.98, (.20, .66), -.10, .22, .07), (-.55, (.20, .88), -.30, .22, .12), (-.02, (.20, .96), -.50, .24, .15), (.34, (.20, .84), -.44, .18, .13)],
            jaw=[(.12, -.72, -.18, .62, .70, .12), (-.50, -.74, -.24, .62, .72, .12), (-1.05, -.70, -.22, .70, .82, .13), (-1.60, -.64, -.18, .84, .96, .14), (-2.02, -.58, -.17, .82, .92, .14), (-2.30, -.46, -.18, .60, .68, .10)])


def prepare(b, clay):
    H.clear(b, whole=("Stone1", "Stone1Glow", "Stone2", "Stone2Glow", "Stone3", "Stone3Glow", "Hole", "HoleGlow"))
    b.head, b.jaw = H.frames(b, clay, P, HEAD_K, TILT, HINGE, GAPE)
    K.eye_place(b, b.head.at(EYES), b.head.R @ SIGHT, .32, .17, NIGHT[1])


def head(b, clay):
    f, j = b.head, b.jaw
    one, two = H.tools(f, HIDE)
    K.skull(f, HIDE, rows=HEAD["skull"])
    K.cheeks(f, HIDE, rows=HEAD["cheek"])
    K.jaw(j, HIDE, rows=HEAD["jaw"])
    # eyes on two hills of the skull, a heavy brow over each
    clay.tube("Head", [f.at(p) for p in ((.62, -.10, .66), (.66, -.40, .82), (.68, -.64, .86))], [(.24 * HEAD_K, .20 * HEAD_K), (.32 * HEAD_K, .27 * HEAD_K), (.32 * HEAD_K, .27 * HEAD_K)], f.R @ A((0, 0, 1)), HIDE, twin=True)
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ SIGHT, HIDE), HIDE, TOP, NIGHT, PIT, fall=-18, slant=-16, s=.92)
    K.brow(f, TOP, ((.30, -.94, .95), (.46, -.94, 1.03), (.72, -.80, 1.16), (.98, -.42, 1.22)), .145, .10)
    # the muzzle: two swellings with a dark hole each, thick lips of rose
    clay.tube("Head", [f.at(p) for p in ((.36, -1.66, .50), (.40, -1.96, .56), (.38, -2.24, .42))], [(.17 * HEAD_K, .08 * HEAD_K), (.23 * HEAD_K, .14 * HEAD_K), (.17 * HEAD_K, .10 * HEAD_K)], f.R @ A((0, -.2, 1)), TOP, twin=True)
    two((.40, -2.20, .545), (.085, .05, .070), (-28, 0, 0), PIT, bev=0)
    rim = [(.60, -.80), (.74, -1.16), (.90, -1.62), (.80, -2.06), (.44, -2.34)]
    for q, z in ((f, -.055), (j, -.150)):                   # each lip one piece from corner to corner
        clay.tube(q.part + "Face", [q.at((x, y, z)) for x, y in rim + [(-x, y) for x, y in rim[::-1]]], [(.065, .078) if i in (0, 9) else (.098, .110) for i in range(10)], q.R @ A((0, 0, 1.0)), ROSE)
    one((0, -1.30, -.075), (.62, .98, .025), (0, 0, 0), MAW, bev=0)
    j.add((0, -1.24, -.165), (.66, .98, .025), tone=MAW, bev=0)
    clay.tube("JawFace", [j.at(p) for p in ((0, -.40, -.18), (0, -1.00, -.06), (0, -1.60, -.02), (0, -2.00, -.10))], [(.34 * HEAD_K, .06 * HEAD_K), (.46 * HEAD_K, .12 * HEAD_K), (.42 * HEAD_K, .10 * HEAD_K), (.20 * HEAD_K, .04 * HEAD_K)],
              j.R @ A((0, 0, 1.0)), PINK)
    # teeth: tusks in the corners of the jaw, pegs behind them
    H.horn(j, F.curve([(.74, -1.92, -.20), (.96, -2.16, .36), (.92, -2.06, .92), (.70, -1.80, 1.32)], 5), (0, 1, 0), .235, (BONE,), "JawFace", slim=(1, .98, .88, .70, .44, .08))
    H.horn(j, ((.27, -2.10, -.18), (.30, -2.32, .06), (.30, -2.46, .30), (.29, -2.50, .54)), (0, 1, 0), .125, (BONE,), "JawFace", slim=(1, .94, .66, .12))
    H.horn(f, ((.62, -1.98, .02), (.70, -2.10, -.26), (.69, -2.05, -.48), (.67, -1.98, -.64)), (0, 1, 0), .155, (BONE,), "HeadFace", slim=(1, .92, .62, .10))
    H.horn(f, ((.24, -2.12, .02), (.25, -2.20, -.22), (.24, -2.20, -.42)), (0, 1, 0), .105, (BONE,), "HeadFace", slim=(1, .80, .14))
    for q, z, long in ((f, -.02, -.20), (j, -.16, .24)):
        for i, (x, y) in enumerate(((.74, -1.55), (.68, -1.27), (.58, -1.02))):
            H.horn(q, ((x, y, z), (x, y, z + long * .6), (x, y, z + long)), (0, 1, 0), .115 - .012 * i, (BONE,), q.part + "Face", slim=(1, .94, .55))
    H.ear(clay, "EarL", f, (.70, .60, .58), (.10, -.98, .12), ((-.12, -.08), (.20, -.14), (.42, .10), (.38, .44), (.12, .56), (-.10, .32)), (HIDE, PINK), thick=.05)


def body(clay):
    H.barrel(clay, BACK, ROUND, (TOP, TOP, HIDE, HIDE, HIDE, PINK))
    clay.tube("Body", [(.40, -1.55, 4.02), (.76, -1.20, 4.02), (.88, -.50, 3.78), (.76, .20, 3.50)], [(.22, .10), (.52, .22), (.50, .20), (.22, .08)], (.35, 0, 1), TOP, twin=True)      # the hump of muscle over the shoulders
    clay.tube("Body", [(.60, 1.40, 3.40), (.84, 2.00, 3.06), (.90, 2.20, 2.50), (.74, 2.02, 1.98)], [(.26, .10), (.52, .22), (.54, .22), (.34, .12)], (.5, 1, .2), HIDE, twin=True)      # the hind quarters
    line = F.curve([(0, 2.55, 2.95), (.10, 3.05, 2.95), (.26, 3.35, 2.60), (.34, 3.52, 2.15)], 4)
    H.line(clay, [("Tail", 0, 4)], line, (.26, .20, .16, .13, .12), [HIDE] * 4)
    clay.add("Tail", (.37, 3.58, 1.92), (.24, .24, .26), (20, 30, 10), H.three((84, 82, 126)), bev=.07)


def sculpt(b, clay):
    head(b, clay)
    body(clay)
    for tag, (h, k, f, r) in LEGS.items():
        H.pillar(clay, tag, h, k, f, r, (TOP, HIDE, HIDE, LOW), BONE, angles=(-52, -18, 18, 52), nails=1.15, deep=1.08)


def gear(b, clay):
    import _s10_abyss as W
    f, j = b.head, b.jaw
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    X.LEAN[0] = 2
    K.spark(b, f.at(EYES), f.R @ SIGHT, .034)
    dark, mid_, high = X.tones(STONE)
    gd, gm, gl = X.tones("gold")
    for tag, (h, k, (x, y), r) in LEGS.items():             # shackles with a golden rim and a lock, their chains hang upwards; a plate of the temple on every shoulder and haunch
        s = 1 if tag[1] == "L" else -1
        c = A((x, y + .02, .80))
        put("Shin" + tag, X.cuff(c - (r * .90, r * .98, .17), c + (r * .90, r * .98, .17), "iron", "gold", .10, .06, stitches=False, buckle=False, rivets=False))
        lock = c + (0, -r * .98 - .12, 0)
        put("Shin" + tag, X.plate(lock + (0, 0, .24), (0, -1, 0), (0, 0, -1), .20, .48, "gold", .07, .0, ridge=False, rivets=False), X.stud(lock + (0, -.06, 0), (0, -1, 0), .09, "iron"))
        o = c + (s * (r * .90 + .16), 0, .02)
        X.LEAN[0] = 3
        put("Shin" + tag, X.chain([o + (-.05 * s, 0, 0), o + (.18 * s, .05, .20), o + (.26 * s, .10, .62), o + (.14 * s, .14, 1.10)], .36, .24, .05, "gold", (0, 1, 0)))
        X.LEAN[0] = 2
        q = max(clay.hit("Leg" + tag, (0, h[1] + e, h[2] + d), (s, 0, 0))[0] * s for e in (-.35, 0, .35) for d in (-.3, .1, .5))
        put("Leg" + tag, X.plate((s * (q + .05), h[1], h[2] + .72), (s, 0, .10), (0, 0, -1), .52, 1.12, STONE, .12, .18))
    for s in (1, -1):                                       # the sign of its power: a whirl in a round window
        o = A((s, 0, 0))
        q = A((max(H.bare(clay, "Body").hit("Body", (0, .42 + e, 2.90 + d), o)[0] * s for e in (-.55, 0, .55) for d in (-.60, -.30, 0)) * s - .02 * s, .42, 2.90))
        ro = lambda k, x, n=10: X.ring_of(n, q + o * x, A((0, 1.0, 0)), A((0, 0, 1.0)), k)                       # noqa: E731, B023
        put("Body", X.rings([ro(.86, -.30), ro(.86, .07), ro(.79, .13), ro(.70, .13), ro(.66, .05), ro(.66, -.30)], [dark, high, mid_, gm, gd, dark], loop=True), X.rings([ro(.68, -.12), ro(.67, .02)], [(24, 18, 44)]))
        b.solid("BodyGlow", [W.swirl(q + o * .05, o, .24, .60, 270, .15, .05, a, 10) for a in (0, 180)], GLOW)
        put("BodyGlow", X.rings([ro(.17, -.02, 8), ro(.17, .06, 8), ro(.07, .12, 8)], [GLOW]))
        for i in range(6):
            t = math.pi / 3 * i
            put("Body", X.stud(q + (.12 * s, math.cos(t) * .78, math.sin(t) * .78), o, .055, "gold"))
    # ---- a slab on the forehead with a light, rings of gold on the great tusks and in the ears
    at = clay.hit("Head", f.at((0, -.44, .60)), f.R @ A((0, 0, 1.0)))
    out, down = f.R @ A((0, -.10, 1.0)), f.R @ A((0, -1.0, 0))
    put("Head", X.plate(at + out * .06 - down * .52, out, down, .36, 1.05, STONE, .11, .16))
    b.solid("HeadGlow", [F.gem(at + out * .22, out, 4, .30, .11, .07)], GLOW)
    c = [j.at(p) for p in F.curve([(.74, -1.92, -.20), (.96, -2.16, .36), (.92, -2.06, .92), (.70, -1.80, 1.32)], 5)]
    for t, w in ((1.05, .305), (1.75, .285)):
        i = int(t)
        a, z = c[i] + (c[i + 1] - c[i]) * (t - i - .14), c[i] + (c[i + 1] - c[i]) * (t - i + .28)
        q = K.sleeve(a, z, j.R @ A((0, 1, 0)), w, w, (gd, gl, gm, gd), ((0, -.04), (.14, .08), (.86, .08), (1, -.04)))
        put("JawFace", q, X.mirror(q))
    for s, tag in ((1, "L"), (-1, "R")):
        put("Ear" + tag, X.link(f.at((.98 * s, .66, .56)), (0, 0, 1), (0, -1, 0), .34, .30, .05, "gold"))
    put("Tail", X.cuff(A((.305, 3.445, 2.36)) - (.15, .15, .06), A((.305, 3.445, 2.36)) + (.15, .15, .06), "gold", "gold", .04, .03, stitches=False, buckle=False, rivets=False))
    X.LEAN[0] = 0


if __name__ == "__main__":
    K.main(sys.modules[__name__])
