"""BalloonPiglet, version B "all blocks": a sky boar as heavy as a rhino, all shoulder. A battering ram of a head with a disc for a nose and four tusks, a crest and shoulder sails of blue
skin in closed panes between spines, lifting sacs of eight smooth lobes with light in their seams. Finely cut are only its things: the harness with its anchor, plates of blue steel, the
captain's stone, cuffs, the bands of the sacs.
    python tools/art/turn.py tools/art/beasts_form/B/BalloonPiglet.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _heavy as H  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "BalloonPiglet", "round", 1.0, 1.0, 2.8, .14
FACE = 4.8
CLOSE = [("ShinFL", 4.0, 12, 50), ("Body", 6.0, 8, 90), ("Balloons", 6.6, 10, 150), ("WingL", 5.4, 8, 10)]
POSE = {"LegFL": (22, 0, 0), "ShinFL": (-16, 0, 0), "LegFR": (-22, 0, 0), "LegHL": (-22, 0, 0), "ShinHL": (16, 0, 0), "LegHR": (22, 0, 0), "Head": (10, 0, 14), "Jaw": (-10, 0, 0), "WingL": (0, -22, 0), "WingR": (0, 22, 0),
        "Tail": (0, 0, 20)}
SHADE = .75
SKIN = K.fur((255, 178, 212), (246, 126, 178), (190, 66, 134), (124, 32, 92))
TOP, HIDE, LOW, NIGHT = SKIN(.34), SKIN(), SKIN(-.40), SKIN(-.85)
PAINT = ((206, 62, 146), (176, 42, 122), (122, 24, 88))        # its war paint
BLUSH = ((255, 222, 234), (255, 200, 220), (222, 146, 178))
BONE, HOOF = ((255, 253, 246), (252, 242, 230), (212, 190, 188)), ((116, 60, 112), (84, 38, 84), (52, 20, 54))
SPINE = [H.three(c) for c in ((168, 40, 116), (214, 84, 146), (248, 168, 190), (255, 240, 226))]
SAIL = [H.three(c, .14, -.16) for c in ((28, 78, 196), (36, 108, 222), (46, 142, 244), (88, 184, 250), (146, 224, 255))]
BAG = [H.three(c, .16, -.20) for c in ((120, 44, 140), (56, 86, 206), (40, 126, 238), (80, 180, 252), (170, 232, 255))]
PIT, GUM = ((40, 14, 44), (32, 11, 36), (22, 8, 25)), ((172, 40, 92), (136, 26, 72), (92, 16, 48))
STEEL, LIGHT = ((22, 44, 112), (48, 102, 200), (140, 204, 255)), (124, 232, 255)
P, HEAD_K, HINGE = A((0, -2.35, 3.05)), 1.36, (0, -.40, -.22)
SIGHT, EYES = X.unit((.54, -.83, .14)), A((.46, -.68, .24))
LEGS = {"FL": ((1.02, -1.25, 2.5), (1.16, -1.02, 1.42), (1.16, -1.26, .72), (1.18, -1.42, 0)), "FR": ((-1.02, -1.25, 2.5), (-1.16, -1.42, 1.44), (-1.16, -1.90, .80), (-1.18, -2.02, 0)),
        "HL": ((.80, 1.5, 2.35), (.98, 1.14, 1.42), (.96, 1.74, .82), (.98, 1.62, 0)), "HR": ((-.80, 1.5, 2.35), (-.98, 1.34, 1.42), (-.96, 2.06, .86), (-.98, 2.02, 0))}
BACK = [(0, 2.35, 2.62), (0, 1.90, 2.66), (0, 1.10, 2.72), (0, .20, 2.88), (0, -.75, 3.10), (0, -1.45, 3.14), (0, -1.90, 3.10), (0, -2.25, 3.06)]
ROUND = [(.66, .56, .54), (1.02, .80, .84), (1.10, .82, .92), (1.24, 1.00, 1.12), (1.44, 1.30, 1.32), (1.40, 1.28, 1.26), (1.18, 1.04, 1.08), (.94, .84, .88)]
SACS = (((0, .70, 5.55), 1.12, 1.08), ((0, 2.00, 4.75), .84, 1.08), ((.98, 1.02, 4.42), .58, 1.1), ((-.98, 1.02, 4.42), .58, 1.1), ((0, 2.78, 3.86), .52, 1.1))
CREST = [((0, -2.42, 3.92), (0, -2.62, 4.78)), ((0, -2.00, 4.10), (0, -2.10, 5.42)), ((0, -1.50, 4.26), (0, -1.30, 5.92)), ((0, -.98, 4.28), (0, -.36, 5.86)), ((0, -.50, 4.08), (0, .34, 5.26))]
SHOULDER, ENDS = A((1.12, -.55, 3.72)), ((3.05, -1.05, 5.55), (3.62, -.10, 4.95), (3.55, .95, 4.10), (2.75, 1.80, 3.30))


def prepare(b, clay):
    H.clear(b, whole=("Anchor",))
    b.head, b.jaw = H.frames(b, clay, P, HEAD_K, 10, HINGE, 20)
    K.eye_place(b, b.head.at(EYES), b.head.R @ SIGHT, .37, .22, NIGHT[1])


def head(b, clay):
    f, j = b.head, b.jaw
    one, two = H.tools(f, HIDE)
    K.skull(f, HIDE, wide=1.26, high=1.08, long=.98)
    K.cheeks(f, HIDE, wide=1.26)
    K.lips(f, TOP, gum=GUM, wide=1.22, long=.98)
    K.jaw(j, HIDE, wide=1.22, long=.98)
    one((0, -.92, -.150), (.25, .58, .02), (0, 0, 0), GUM, bev=0)
    j.add((0, -.84, -.228), (.22, .48, .02), tone=GUM, bev=0)
    f.form([(-.08, .62, .725, .26, .18, .05), (-.60, .44, .560, .20, .13, .05), (-1.10, .30, .395, .10, .06, .03)], PAINT)       # the stripe of paint down its forehead
    clay.tube("Head", [f.at(p) for p in ((0, -1.46, .03), (0, -1.60, .02), (0, -1.74, .02), (0, -1.80, .025))], [(.26 * HEAD_K, .22 * HEAD_K), (.35 * HEAD_K, .29 * HEAD_K), (.35 * HEAD_K, .29 * HEAD_K), (.27 * HEAD_K, .22 * HEAD_K)],
              f.R @ A((0, 0, 1.0)), BLUSH)
    two((.125, -1.800, .035), (.055, .025, .085), (0, 14, 0), PIT, bev=0)
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ SIGHT, HIDE), HIDE, PAINT, NIGHT, PIT, fall=-17, slant=-16, s=1.04)
    K.brow(f, TOP, ((.05, -1.00, .37), (.22, -.86, .47), (.52, -.56, .63), (.84, -.16, .72)), .135, .095)
    # four tusks, a thorn under the chin, a few teeth
    H.horn(j, F.curve([(.26, -1.18, -.36), (.64, -1.52, -.40), (.98, -1.62, -.14), (1.12, -1.50, .26), (1.06, -1.34, .60)], 7), (.6, 0, -1), .215, (BONE,), "Jaw", slim=(1, 1, .96, .88, .74, .56, .32, .04))
    H.horn(f, ((.40, -1.00, -.16), (.74, -1.16, -.20), (.98, -1.14, -.06), (1.12, -1.02, .16), (1.16, -.88, .36)), (1, 0, -1), .165, (BONE,), slim=(1, .94, .76, .46, .06))
    H.horn(j, ((0, -1.18, -.46), (0, -1.28, -.76), (0, -1.10, -1.06)), (1, 0, 0), .13, (BONE,), "Jaw", twin=False, slim=(1, .74, .08))
    H.teeth(f, "HeadFace", (.30, -1.36, -.10), (.42, -.80, -.17), 4, .17, .054, BONE)
    H.teeth(j, "JawFace", (.25, -1.16, -.25), (.34, -.76, -.25), 3, .15, .048, BONE, up=1)
    clay.tube("EarL", [f.at(p) for p in ((.50, .06, .46), (.78, .10, .74), (.98, .30, .98), (1.10, .72, 1.24))], [(.15 * HEAD_K, .06 * HEAD_K), (.25 * HEAD_K, .07 * HEAD_K), (.19 * HEAD_K, .055 * HEAD_K), (.02 * HEAD_K, .02 * HEAD_K)],
              f.R @ A((.3, -1, .2)), HIDE, twin=True)
    clay.tube("EarL", [f.at(p) for p in ((.66, -.02, .62), (.80, .02, .74), (.98, .22, .97), (1.06, .52, 1.13))], [(.08 * HEAD_K, .03 * HEAD_K), (.15 * HEAD_K, .05 * HEAD_K), (.10 * HEAD_K, .04 * HEAD_K), (.01 * HEAD_K, .01 * HEAD_K)],
              f.R @ A((.3, -1, .2)), PAINT, twin=True)


def sails(clay):
    """crest and shoulder sails: closed panes between spines of bone"""
    skin = lambda part, one, two, up, twin: H.pane(clay, part, one, two, up, SAIL, thick=.035, billow=.04, hollow=.80, twin=twin)       # noqa: E731
    lines = [[A(r), (A(r) + A(t)) / 2 + (0, -.10, .04), A(t)] for r, t in CREST]
    for p, q in zip(lines, lines[1:]):
        skin("Sail", p, q, (1, 0, 0), False)
    for p in lines:
        c = [p[0] - (p[1] - p[0]) * .3, p[0] * .4 + p[1] * .6, p[1] * .3 + p[2] * .7, p[2] + (p[2] - p[1]) * .24]
        clay.tube("Sail", c, [(.15, .13), (.13, .12), (.09, .08), (.01, .01)], (1, 0, 0), SPINE[1:])
    bones = [[SHOULDER + (0, .10 * i, -.10 * i), SHOULDER * .5 + A(e) * .5 + (0, -.06, .22), A(e)] for i, e in enumerate(ENDS)]
    for p, q in zip(bones, bones[1:]):
        skin("WingL", p, q, (0, -1, .5), True)
    for p in bones:
        c = [p[0] - (p[1] - p[0]) * .22, p[0] * .45 + p[1] * .55, p[1] * .4 + p[2] * .6, p[2] + (p[2] - p[1]) * .20]
        clay.tube("WingL", c, [(.17, .16), (.15, .14), (.10, .09), (.01, .01)], (0, 1, 0), SPINE[1:], twin=True)
    clay.tube("WingL", [SHOULDER - (.40, 0, .20), SHOULDER, SHOULDER + (.34, .06, .22)], [(.26, .26), (.32, .32), (.18, .18)], (0, 1, 0), SPINE[1], twin=True)


def sacs(clay):
    """gas bags: one closed piece with eight broad lobes, a seam of light on every second edge, a valve on top"""
    for at, r, tall in SACS:
        o, up = A(at), A((0, 0, r * tall))
        prof = ((-1.45, .16), (-1.05, .26), (-.62, .74), (0, 1.0), (.55, .82), (.86, .40), (.98, .16))
        clay.tube("Balloons", [o + up * z for z, _ in prof], [(r * q * .96,) * 2 for _, q in prof], (0, 1, 0), [BAG[i] for i in (0, 1, 1, 2, 3, 4)], cut=.56)
        for k in range(4):
            a = math.radians(45 + 90 * k)
            d = A((math.cos(a), math.sin(a), 0))
            clay.tube("BalloonsGlow", [o + up * z + d * r * q * .985 for z, q in prof[2:6]], [(.03 * r, .05 * r), (.085 * r, .06 * r), (.08 * r, .06 * r), (.03 * r, .05 * r)], d, (LIGHT,) * 3, n=4)
        clay.tube("BalloonsGlow", [o + up * z for z in (.92, 1.04, 1.16)], [(.20 * r,) * 2, (.27 * r,) * 2, (.13 * r,) * 2], (0, 1, 0), (LIGHT,) * 3)


def sculpt(b, clay):
    head(b, clay)
    H.barrel(clay, BACK, ROUND, (TOP, TOP, HIDE, HIDE, HIDE, BLUSH))
    clay.tube("Body", [(.40, -1.86, 3.86), (.58, -2.10, 3.30), (.58, -1.96, 2.72), (.44, -1.52, 2.22)], [(.26, .10), (.44, .20), (.42, .20), (.28, .10)], (.3, -1, 0), HIDE, twin=True)       # the breast
    for y, z, q in ((-.10, 3.16, 1.0), (.46, 3.00, .92)):   # war paint: hooked slashes down the ribs
        clay.lock("Body", [clay.hit("Body", (0, y + e, z + h * q), (1, 0, .12)) for e, h in ((.12, .62), (-.08, .16), (.06, -.34), (.26, -.56))], (1, 0, 0), .15 * q, .045, (PAINT,), slim=(.8, 1, .35), twin=True)
    sails(clay)
    sacs(clay)
    for tag, (h, k, w, f) in LEGS.items():
        front = tag[0] == "F"
        H.trotter(clay, tag, h, k, w, f, ((.62, .76), .47, .33) if front else ((.58, .76), .42, .29), (TOP, HIDE, HIDE), HOOF, .96 if front else .88)
    line = F.curve([(0, 2.15, 2.78), (.10, 2.80, 2.72), (.34, 3.25, 2.35), (.42, 3.62, 2.60)], 5)
    H.line(clay, [("Tail", 0, 5)], line, (.21, .19, .16, .13, .11, .09), [HIDE] * 5, up=(0, .3, 1))
    e = A(line[-1])
    clay.tube("Tail", [e + (0, -.12, -.04), e + (0, .18, .16), e + (0, .42, .34), e + (0, .66, .66)], [(.12, .05), (.34, .07), (.26, .06), (.03, .02)], (1, 0, 0), SAIL[2:])      # a fin at its end


def gear(b, clay):
    f, j = b.head, b.jaw
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    X.LEAN[0] = 2
    K.spark(b, f.at(EYES), f.R @ SIGHT, .038)
    gd, gm, gl = X.tones("gold")
    # ---- the harness: two belts, buckles on the flanks, a strap between them; the anchor hangs from it
    ends = []
    for y, rim in ((.32, gm), (1.18, A((126, 66, 80)))):
        band, _ = H.girdle(clay, y, .17, (A((70, 32, 46)), rim, A((100, 48, 64))), thick=.09, z=2.80)
        put("Body", band)
        for s in (1, -1):
            q = max((clay.hit("Body", (0, y, 3.02 + d), (s, 0, 0)) for d in (-.2, .2)), key=lambda p: p[0] * s) + (.16 * s, 0, 0)
            ro = lambda k, h: X.square(q + (h * s, 0, 0), A((0, 1.0, 0)), A((0, 0, 1.0)), .27 * k, .25 * k, .07 * k)       # noqa: E731, B023
            put("Body", X.rings([ro(1, -.06), ro(1, .06), ro(.90, .10), ro(.62, .08), ro(.60, .02)], [gd, gl, gm, gd, (56, 22, 40)]))
            ends.append((s, q))
    for s in (1, -1):
        a, z = (q for t, q in ends if t == s)
        put("Body", X.beam(a - (.10 * s, 0, 0), z - (.10 * s, 0, 0), (s, 0, 0), (0, 0, 1), .06, .16, (100, 48, 64)))
    # ---- plates of blue steel, cuffs over the hooves
    for tag, (h, k, w, _) in LEGS.items():
        s, h, k, w = 1 if tag[1] == "L" else -1, A(h), A(k), A(w)
        q = max(clay.hit("Leg" + tag, (0, h[1] + e, h[2] + d), (s, 0, 0))[0] * s for e in (-.3, 0, .3) for d in (-.3, .1, .4))
        if tag[0] == "F":
            put("Leg" + tag, X.lames((s * (q + .05), h[1], h[2] + .66), (s, -.12, .16), (0, 0, -1), .56, .62, 3, STEEL, .10), K.stone((s * (q + .20), h[1] - .02, h[2] + .36), (s, -.12, .16), .17, LIGHT, (gd, gl, gm)))
        else:
            put("Leg" + tag, X.plate((s * (q + .05), h[1], h[2] + .60), (s, .08, .10), (0, 0, -1), .50, .98, STEEL, .11, .20))
        c = k * .22 + w * .78
        r = .37 if tag[0] == "F" else .33
        put("Shin" + tag, X.cuff(c - (r, r * 1.08, .15), c + (r, r * 1.08, .15), "leather", "gold", .07, .05, stitches=False, buckle=tag[0] == "F", rivets=False))
    # ---- the captain's stone between the eyes, rings on the lower tusks
    out = f.R @ X.unit((0, -.62, 1.0))
    at = clay.hit("Head", f.at((0, -.42, .50)), out)
    down = f.R @ X.unit((0, -1.0, -.62))
    put("Head", X.plate(at + out * .05 - down * .32, out, down, .30, .64, STEEL, .09, .14, False))
    set_, stone = X.jewel(at + out * .18, out, .17, LIGHT, "gold", 8, long=1.25)
    put("Head", set_)
    put("HeadGlow", stone)
    c = [j.at(p) for p in F.curve([(.26, -1.18, -.36), (.64, -1.52, -.40), (.98, -1.62, -.14), (1.12, -1.50, .26), (1.06, -1.34, .60)], 7)]
    for i, w in ((2, .285), (4, .235)):
        q = K.sleeve(c[i] * .80 + c[i + 1] * .20, c[i] * .30 + c[i + 1] * .70, j.R @ A((.6, 0, -1)), w, w, (gd, gl, gm, gd), ((0, -.04), (.14, .07), (.86, .07), (1, -.04)))
        put("Jaw", q, X.mirror(q))
    # ---- bands of gold at the foot and the head of every sac
    for at, r, tall in SACS:
        for z, k, h in ((-1.12, .27, .11), (.90, .40, .07)):
            o = A(at) + (0, 0, z * r * tall)
            ro = lambda g, e: X.square(o + (0, 0, e * r), A((1.0, 0, 0)), A((0, 1.0, 0)), g * r, g * r, g * r * .56)      # noqa: E731, B023
            put("Balloons", X.rings([ro(k * .8, -h), ro(k * 1.12, -h * .6), ro(k * 1.12, h * .6), ro(k * .8, h)], [gd, gl, gm, gd]))
    X.LEAN[0] = 0


if __name__ == "__main__":
    K.main(sys.modules[__name__])
