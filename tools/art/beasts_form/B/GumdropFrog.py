"""GumdropFrog, version B "all blocks": a horned toad warrior. A low wide wedge of a head under two thorned brows, a mouth as wide as its shoulders with a lip that runs all the way
round, glands behind the eyes, warts in bunches, thighs folded like springs, long toes with skin between them. Its throat is a stack of soft folds with light in the grooves.
Finely cut are only its things: the sugar crystals, the bracers and the bronze plates on its shoulders.
    python tools/art/turn.py tools/art/beasts_form/B/GumdropFrog.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _hoofs as H  # noqa: E402
from _blocks import A, F, X, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE = "GumdropFrog", "wide", .8, 1.0, 2.2
FACE, FACE_AT = 5.6, (0, 0, -.5)
CLOSE = [("ShinFL", 4.2, 16, 45), ("Body", 6.4, 16, 140), ("LegHL", 4.6, 10, 75), ("Head", 5.0, 40, 20), ("Throat", 4.2, -4, 20)]
POSE = {"LegFL": (24, 0, 0), "ShinFL": (-20, 0, 0), "LegFR": (-22, 0, 0), "LegHL": (-20, 0, 0), "ShinHL": (22, 0, 0), "LegHR": (18, 0, 0), "Head": (-8, 0, 16), "Jaw": (12, 0, 0)}
SHADE = .75
SKIN = K.fur((158, 248, 188), (58, 206, 144), (16, 142, 114), (12, 94, 96))
LIME, COAT, MID, DEEP = SKIN(.50), SKIN(.06), SKIN(-.35), SKIN(-.80)
SPOT = ((24, 138, 118), (14, 112, 104), (10, 80, 84))
WART = ((206, 255, 172), (142, 238, 150), (70, 190, 134))
LEMON = ((255, 246, 176), (255, 234, 134), (230, 188, 90))
FOLD = ((255, 240, 156), (255, 222, 116), (232, 172, 84))
MOUTH = ((186, 40, 108), (150, 24, 84), (108, 14, 66))
TONGUE = ((255, 150, 178), (255, 112, 150), (206, 66, 118))
TOOTH = ((255, 253, 244), (250, 245, 230), (214, 204, 198))
CLAW = ((255, 236, 248), (255, 204, 232), (214, 140, 186))
WEB = ((120, 236, 170), (40, 184, 134), (14, 122, 106))
PIT = ((14, 62, 66), (10, 48, 54), (8, 34, 42))
CANDY = [(0, (150, 16, 104)), (.35, (206, 36, 128)), (.7, (255, 92, 172)), (1, (255, 214, 238))]
LIGHT, STONE = (255, 238, 96), (255, 112, 190)
METAL, BRONZE, LEATHER = ((226, 150, 36), (255, 200, 62), (255, 232, 138)), ((110, 58, 30), (190, 112, 52), (240, 176, 96)), (112, 66, 52)
P, HEAD_K, TILT, HINGE = A((0, -1.21, 3.02)), 1.06, 4, (0, .15, -.24)
LOOK, EYES = X.unit((.50, -.86, .06)), A((1.05, -1.00, .31))
SPINE = [(0, 2.25, 1.10), (0, 1.55, 1.42), (0, .6, 1.95), (0, -.4, 2.40), (0, -1.15, 2.70)]
WIDE = [(.55, .40, .42), (1.20, .78, .82), (1.52, .92, 1.10), (1.42, .86, 1.15), (1.10, .62, .85)]
FORE, HIND = ((.46, .56), .40, .30), ((.56, .60), .46, .30)
ARMS = {"FL": ((1.12, -.72, 2.35), (1.86, -.42, 1.42), (1.74, -1.10, .58)), "FR": ((-1.12, -.72, 2.35), (-1.86, -.42, 1.42), (-1.74, -1.10, .58))}
JUMP = {"HL": ((1.00, 1.30, 1.42), (1.98, .30, 1.95), (1.86, 1.72, .55)), "HR": ((-1.00, 1.30, 1.42), (-1.98, .30, 1.95), (-1.86, 1.72, .55))}


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith("Lid"):
            empty(p)
    H.heads(b, clay, P, HEAD_K, TILT, HINGE, 17)
    K.eye_place(b, b.head.at(EYES), LOOK, .48, .29, SPOT[1])


# ------------------------------------------------------------------------------------------------ the animal

# the head of a toad: a low wide wedge, the mouth from cheek to cheek (sections as in K.HEADS)
SKULL = [(.60, -.12, .50, .96, .70, .16), (.12, -.18, .65, 1.30, .84, .22), (-.48, -.18, .60, 1.30, .80, .22), (-1.00, -.17, .43, 1.02, .62, .17), (-1.40, -.15, .29, .68, .44, .12), (-1.60, -.10, .18, .50, .33, .08)]
CHEEK = [(-.92, (.30, 1.10), -.14, .10, .08), (-.36, (.30, 1.50), -.20, .24, .13), (.14, (.30, 1.54), -.22, .22, .13), (.52, (.30, 1.24), -.14, .14, .10)]
LIP = [(-1.70, (.0, .42), -.215, -.03, .05), (-1.50, (.0, .76), -.225, -.02, .06), (-1.08, (.16, 1.14), -.225, -.02, .07), (-.46, (.30, 1.50), -.215, -.02, .07), (.12, (.30, 1.52), -.19, -.02, .06)]
JAW = [(.24, -.62, -.28, 1.06, 1.18, .11), (-.40, -.66, -.30, 1.14, 1.32, .14), (-1.02, -.62, -.30, .88, 1.02, .12), (-1.44, -.56, -.30, .56, .68, .09), (-1.60, -.50, -.32, .40, .50, .06)]
UNDER = [(-1.68, (.0, .44), -.46, -.245, .05), (-1.48, (.0, .78), -.48, -.245, .06), (-1.06, (.16, 1.14), -.48, -.245, .07), (-.44, (.30, 1.44), -.48, -.25, .07), (.14, (.30, 1.34), -.46, -.26, .06)]


def wart(clay, part, p, out, r, twin=True):
    """a lump with a broad foot and a lighter, narrower top, in one piece each side"""
    o = X.unit(out)
    clay.tube(part, [A(p) - o * r * .5, A(p) + o * r * .30, A(p) + o * r * .95], [(r, r), (r * .92, r * .92), (r * .45, r * .45)], (0, 0, 1) if abs(o[2]) < .7 else (0, 1, 0), [LIME, WART], twin=twin, cut=.5)


def head(b, clay):
    f, j = b.head, b.jaw
    two = lambda c, h, rot=(0, 0, 0), tone=COAT, **k: f.add(c, h, rot, tone, twin=True, **k)                    # noqa: E731
    K.skull(f, COAT, rows=SKULL)
    K.cheeks(f, COAT, rows=CHEEK)
    K.lips(f, LIME, rows=LIP)
    K.jaw(j, COAT, rows=JAW)
    K.lips(j, LIME, rows=UNDER)
    j.form([(-.10, -.74, -.60, .70, .86, .05), (-.80, -.73, -.58, .60, .74, .05), (-1.30, -.65, -.50, .38, .48, .04)], LEMON)       # the pale skin under the chin
    # inside the mouth: roof, floor, a broad tongue in one piece
    f.form([(.20, -.21, -.15, 1.10, 1.10, .02), (-1.00, -.21, -.15, .88, .88, .02), (-1.44, -.21, -.15, .50, .50, .02)], MOUTH)
    j.form([(.20, -.32, -.27, 1.08, 1.08, .02), (-1.00, -.32, -.27, .86, .86, .02), (-1.44, -.32, -.27, .48, .48, .02)], MOUTH)
    j.form([(.0, -.30, -.20, .34, .30, .03), (-.60, -.30, -.17, .44, .38, .04), (-1.08, -.30, -.18, .40, .34, .04), (-1.30, -.29, -.21, .24, .20, .03)], TONGUE)
    # the nose: two bumps with a dark hole in front
    clay.tube("Head", [f.at(p) for p in ((.20, -1.30, .29), (.225, -1.50, .22), (.235, -1.64, .12))], [(.10, .05), (.14, .09), (.10, .07)], (0, -.5, 1), LIME, twin=True)
    two((.235, -1.685, .125), (.055, .03, .038), (0, 0, 14), PIT, bev=0)
    # the eye bulges out in its closed frame; the great brow over it with three thorns
    e = K.eye_frame(clay, "Head", f.at(EYES), LOOK, COAT)
    K.eye_blocks(e, COAT, MID, SPOT, PIT, fall=-15, slant=-13, s=1.36)
    H.lidlight(e, 1.36)
    K.brow(f, LIME, ((.16, -1.44, .32), (.48, -1.24, .49), (1.00, -.94, .72), (1.48, -.50, .90)), .215, .145)
    for x, y, z, r in ((.84, -.84, .78, .085), (1.12, -.64, .88, .10), (1.38, -.42, .94, .11)):
        clay.spike("Head", [f.at(q) for q in ((x, y, z - .10), (x + .05, y + .06, z + .17), (x + .13, y + .20, z + .42))], (0, 1, 0), r * 1.45, (LIME, WART), slim=(1, .70, .10), twin=True)      # 30 December: thorns, they had been little boxes
    # teeth: closed pegs above, few below, and the two tusks of the lower jaw
    peg = lambda q, a, z, w, part: clay.lock(part, [q.at(p) for p in (a, A(a) * .5 + A(z) * .5, z)], (0, -1, 0), w, w, (TOOTH,), slim=(1, .80), twin=True)      # noqa: E731
    for x, y, long in ((.15, -1.60, .22), (.44, -1.55, .27), (.74, -1.38, .22), (1.18, -.90, .24), (1.34, -.60, .20)):
        peg(f, (x, y, -.17), (x, y, -.20 - long), .092, "HeadFace")
    for x, y, long in ((.17, -1.58, .20), (.50, -1.52, .24), (1.14, -.92, .20), (1.30, -.56, .18)):
        peg(j, (x, y, -.32), (x, y, -.25 + long), .082, "JawFace")
    clay.lock("JawFace", [j.at(q) for q in ((.80, -1.33, -.36), (.90, -1.48, -.10), (.93, -1.53, .14), (.86, -1.47, .42))], (0, 1, 0), .145, .145, (TOOTH,), slim=(1, .92, .62), twin=True)
    # the horns: ring after ring of growth, from dark sugar to pale tips; they stand in the skull
    for path, r, n in ((((.68, .24, .40), (.80, .62, .60), (1.0, 1.0, .92), (1.02, 1.42, 1.42)), .250, 7), (((1.12, .10, .10), (1.44, .30, .16), (1.82, .52, .28), (2.02, .84, .70)), .195, 6)):
        H.ringhorn(clay, "Head", [f.at(p) for p in path], r, n, CANDY)
    for x, y, z, r, o in ((.70, -.04, .64, .115, (.2, 0, 1)), (.44, .26, .64, .085, (0, .1, 1)), (1.52, .10, .08, .105, (1, .1, .3))):
        wart(clay, "Head", f.at((x, y, z)), f.R @ A(o, float), r)


def body(b, clay):
    H.trunk(clay, SPINE, WIDE, (-1.00, -.45, .15, .75, 1.30, 1.80), (LIME, LIME, COAT, COAT, LEMON, LEMON))
    muscle = lambda line, size, up, tone=COAT: clay.tube("Body", line, size, up, tone, twin=True)                # noqa: E731
    # the glands behind the eyes, the mass of the shoulders, the hips that stand out when a toad sits
    muscle(((.56, -1.10, 3.52), (.80, -.60, 3.44), (1.0, -.02, 3.02), (1.06, .40, 2.62)), ((.14, .08), (.30, .20), (.30, .19), (.12, .07)), (.4, .4, 1), LIME)
    muscle(((.80, -1.20, 2.80), (1.10, -.80, 2.72), (1.24, -.30, 2.42), (1.20, .10, 1.96)), ((.24, .14), (.50, .36), (.48, .34), (.20, .12)), (1, 0, .3))
    muscle(((.62, .44, 2.60), (.86, 1.06, 2.10), (.92, 1.70, 1.50), (.66, 2.16, 1.06)), ((.16, .10), (.44, .30), (.48, .36), (.24, .18)), (.6, .3, 1))
    # the pale breast in one piece
    clay.tube("Body", [(0, -1.20, 2.66), (0, -1.38, 2.20), (0, -1.22, 1.74), (0, -.80, 1.40)], [(.66, .14), (.92, .26), (.88, .26), (.50, .12)], (0, -1, 0), LEMON)
    for p, way, r in (((1.4, -.05, 2.7), (1, 0, .55), .14), ((1.3, .30, 2.6), (1, 0, .7), .10), ((1.2, 1.56, 2.0), (.8, .3, 1), .15), ((1.0, 1.96, 1.7), (.7, .6, .8), .10), ((.5, .75, 3), (.3, .3, 1), .12), ((.42, 1.62, 2.4), (.2, .5, 1), .10)):
        wart(clay, "Body", H.hit(clay, "Body", p, way), way, r)
    # ---- the throat sac: soft folds in one closed piece, light in the grooves between them
    line, size, tones = [(0, -1.44, 2.30)], [(.62, .34)], []
    for i, (z, w, d) in enumerate(((2.12, .82, .47), (1.86, .97, .60), (1.60, 1.0, .66), (1.34, .90, .60), (1.09, .66, .44))):
        o = -1.50 + .03 * i
        line += [(0, o, z + .07), (0, o, z - .07), (0, o, z - .125)]
        size += [(w, d), (w, d), (w * .86, d * .80)]
        tones += [LEMON if i % 2 else FOLD] * 3
        if i < 4:
            clay.add("ThroatGlow", (0, o, z - .130), (w * .90, d * .88, .030), (0, 0, 0), LEMON, bev=0)
    clay.tube("Throat", line, size, (0, -1, 0), tones, cut=.42)


def legs(b, clay):
    tones = (LIME, COAT)
    for tag, (h, k, w) in ARMS.items():
        s = 1 if tag[1] == "L" else -1
        H.arm(clay, tag, h, k, w, FORE, tones)
        H.webfoot(clay, "Shin" + tag, 1.80 * s, -1.30, 1.18, 1.30, .42, tones, CLAW, WEB, spread=23, turn=5 * s)
    for tag, (h, k, c) in JUMP.items():
        s = 1 if tag[1] == "L" else -1
        H.jumper(clay, tag, h, k, c, (1.93 * s, .98, .30), HIND, tones, SPOT)
        H.webfoot(clay, "Shin" + tag, 1.93 * s, .80, 1.18, 1.62, .40, tones, CLAW, WEB, spread=17, turn=3 * s)
        for t, d, r in ((.30, (.30, 0, .52), .14), (.52, (.10, .10, .56), .10)):
            wart(clay, "Leg" + tag, A(h) * (1 - t) + A(k) * t + A(d) * (s, 1, 1), (.5 * s, .0, 1), r, twin=False)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    legs(b, clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, b.head.at(EYES), LOOK, .052)
    # ---- the sugar crystals, where the carved one has them
    bed = (12, 98, 96)
    put("Body", G.crystals((0, .30, 2.88), (0, .42, 1), 2.55, CANDY, 6, 58, bed=bed, seed=4), G.crystals((0, 1.50, 2.02), (0, .95, 1), 1.45, CANDY, 3, 50, bed=bed, seed=7))
    c = G.crystals((.95, .62, 2.42), (.95, .50, 1), 1.30, CANDY, 3, 54, bed=bed, seed=3)
    put("Body", c, G.mirror(c))
    for s, tag in ((1, "FL"), (-1, "FR")):
        # ---- a bracer of leather and gold with a sugar stone on the forearm
        k, w = (A(q, float) for q in ARMS[tag][1:])
        a, z = k * .52 + w * .48, k * .06 + w * .94
        up = X.unit((s, -.15, .25))
        put("Shin" + tag, K.sleeve(a, z, up, .345, .335, [METAL[0], METAL[2], METAL[1], LEATHER, LEATHER, METAL[1], METAL[2], METAL[0], METAL[0]],
                                   ((0, -.06), (0, .07), (.12, .12), (.24, .07), (.76, .07), (.88, .12), (1, .07), (1, -.06))))
        d = X.unit(z - a)
        n = X.unit(A((.25 * s, -1, .35)) - d * (A((.25 * s, -1, .35)) @ d))
        put("Shin" + tag, *X.jewel((a + z) / 2 + n * .44, n, .17, STONE, "gold", 6, long=1.1))
        # ---- two plates of bronze on the shoulder, held by a strap
        h, e = (A(q, float) for q in ARMS[tag][:2])
        way = X.unit((s, -.05, .42))
        p = max((H.hit(clay, "Leg" + tag, h * (1 - t) + e * t, way) for t in (.0, .2, .4)), key=lambda q: q @ way)
        X.LEAN[0] = 3
        put("Leg" + tag, X.lames(p + (0, .02, .34) + way * .02, way, (.42 * s, 0, -1), .44, .54, 2, BRONZE, .09))
        X.LEAN[0] = 0
        put("Leg" + tag, X.beam(p + A((-.02 * s, 0, .30)), p + A((-.52 * s, .04, .52)), (.4 * s, 0, 1), (0, 1, 0), .06, .32, LEATHER))


if __name__ == "__main__":
    H.main(sys.modules[__name__])
