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
P, HEAD_K, TILT, HINGE = A((0, -1.30, 3.02)), 1.06, 4, (0, .15, -.24)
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

def wart(clay, part, p, out, r, twin=True):
    """a lump of two blocks, the upper one smaller, lighter and turned"""
    o = X.unit(out)
    x = X.unit(np.cross(o, (0, 1.0, 0) if abs(o[1]) < .8 else (1.0, 0, 0)))
    y = np.cross(o, x)
    x, y = x * .91 + y * .41, y * .91 - x * .41               # not one of them lies square to the hide
    clay.add(part, A(p) + o * r * .10, (r, r, r * .55), tone=LIME, twin=twin, bev=0, R=np.stack([x, y, o], 1))
    clay.add(part, A(p) + o * r * .66, (r * .62, r * .62, r * .42), tone=WART, twin=twin, bev=0, R=np.stack([(x + y) / 2 ** .5, (y - x) / 2 ** .5, o], 1))


def lay(clay, part, p, way, size, tone, spin=0):
    """a flat patch of another colour where a line against `way` meets the L side of a part, and its twin on the other side"""
    q, o = clay.hit(part, p, way), X.unit(way)
    x = X.unit(np.cross((0, 1.0, 0) if abs(o[1]) < .8 else (0, 0, 1.0), o))
    g = math.radians(spin)
    y = np.cross(o, x)
    clay.add(part, q, (*size, .045), tone=tone, twin=True, bev=0, R=np.stack([x * math.cos(g) + y * math.sin(g), y * math.cos(g) - x * math.sin(g), o], 1))


def head(b, clay):
    f, j = b.head, b.jaw
    one = lambda c, h, rot=(0, 0, 0), tone=COAT, **k: f.add(c, h, rot, tone, twin=False, **k)                   # noqa: E731
    two = lambda c, h, rot=(0, 0, 0), tone=COAT, **k: f.add(c, h, rot, tone, twin=True, **k)                    # noqa: E731
    bar = lambda a, z, up, w, t, tone=COAT, q=f, **k: q.bar(a, z, up, w, t, tone, **dict(dict(twin=True, bev=.022), **k))      # noqa: E731
    # masses: skull, the blunt snout in two steps with its corners, the side of the head behind the mouth
    one((0, -.10, .18), (1.02, .60, .40))
    one((0, -.92, .10), (.84, .50, .27), bev=.05)
    one((0, -1.34, .04), (.56, .26, .20), bev=.07)
    two((.74, -1.10, .02), (.28, .32, .20), (0, 0, 34), bev=.06)
    two((1.16, -.10, .06), (.30, .52, .30), (0, 0, -7), bev=.08)
    one((0, -.44, -.175), (1.10, .62, .03), (0, 0, 0), MOUTH, bev=0)
    one((0, -1.10, -.180), (.66, .38, .03), (0, 0, 0), MOUTH, bev=0)
    # the top: crown, the slope to the nose in three steps, a groove between two ridges, slanting sides
    one((0, -.02, .575), (.62, .52, .075), (3, 0, 0), LIME)
    one((0, -.62, .490), (.46, .32, .070), (12, 0, 0))
    one((0, -1.00, .375), (.42, .30, .060), (16, 0, 0), LIME)
    one((0, -1.38, .240), (.34, .22, .050), (18, 0, 0))
    two((.30, -.42, .600), (.10, .40, .055), (9, 0, 7), LIME)
    two((.50, -1.00, .310), (.18, .32, .065), (12, 28, 12))
    two((.82, .02, .520), (.30, .44, .080), (3, 22, 0))
    # the nose: two bumps with a dark hole under each
    two((.215, -1.52, .165), (.125, .10, .085), (14, 0, 14), LIME, bev=.035)
    two((.235, -1.625, .150), (.055, .03, .038), (0, 0, 14), PIT, bev=0)
    # the lip runs round the whole mouth in four soft pieces a side
    lip = [(-.02, -1.60), (.52, -1.50), (1.04, -1.12), (1.40, -.46), (1.36, .22)]
    for i, (a, z) in enumerate(zip(lip, lip[1:])):
        d = X.unit((z[0] - a[0], z[1] - a[1]))
        o = (-d[1], d[0], .1)
        bar((*a, -.105), (*z, -.105), o, .095, .085, LIME if i % 2 == 0 else COAT, bev=.045, cut=(-.05, 1.05))
        bar((*a, -.36), (*z, -.36), o, .090, .085, COAT if i % 2 == 0 else LIME, q=j, bev=.045, cut=(-.05, 1.05))
    two((1.38, .20, -.16), (.13, .16, .17), (0, 0, -6), MID, bev=.05)               # the corner of the mouth
    # cheek: a bone from the snout to under the eye, a pouch behind it
    bar((.72, -1.36, .09), (1.42, -.58, .06), (.7, -.7, .2), .085, .080, LIME)
    two((1.42, -.18, .10), (.12, .36, .13), (4, 0, -8), LIME, bev=.05)
    # the eye bulges out under the brow; two bars of bone over it, three thorns on the upper one
    e = K.eye_frame(clay, "Head", f.at(EYES), LOOK, COAT)
    K.eye_blocks(e, COAT, MID, SPOT, PIT, fall=-15, slant=-11, s=1.36)
    e.bar((-.34, -.045, -.245), (.32, -.045, -.180), (0, -1, 0), .022, .05, SPOT, part="HeadGlow")      # a line of light on the lower lid
    bar((.38, -1.20, .44), (1.50, -.64, .80), (.05, -.45, 1), .125, .085, LIME, bev=.05)
    bar((.46, -.90, .56), (1.44, -.28, .86), (.05, -.3, 1), .180, .085, COAT, bev=.05)
    bar((.40, -.50, .58), (1.30, .06, .74), (.05, -.2, 1), .200, .080, MID, bev=.04)
    two((.64, -1.06, .12), (.20, .24, .13), (8, 0, 30), bev=.05)                     # it closes the step between the snout and the eye
    two((1.36, -.40, .30), (.14, .30, .32), (0, 0, -10), bev=.05)
    for x, y, z, r in ((.84, -.70, .76, .080), (1.14, -.50, .86, .095), (1.40, -.30, .94, .105)):
        clay.horn("Head", [f.at(q) for q in ((x, y, z - .04), (x + .05, y + .03, z + .13), (x + .13, y + .10, z + .24))], (0, 1, 0), r, (LIME, WART), slim=(1, .60), twin=True)
    # the lower jaw: floor, chin in two steps, its corners, a pale underside, the muscle at the hinge
    j.add((0, -.58, -.46), (1.04, .72, .13), tone=MID, bev=.05)
    j.add((0, -1.24, -.44), (.62, .30, .13), tone=COAT, bev=.06)
    j.add((.78, -1.04, -.45), (.28, .32, .13), (0, 0, 34), COAT, twin=True, bev=.05)
    j.add((1.20, -.26, -.46), (.20, .46, .14), (0, 0, -7), COAT, twin=True, bev=.06)
    j.add((0, -.86, -.60), (.74, .60, .07), (-4, 0, 0), LEMON, bev=.03)
    j.add((0, -.42, -.315), (1.08, .62, .02), tone=MOUTH, bev=0)
    j.add((0, -1.08, -.320), (.64, .38, .02), tone=MOUTH, bev=0)
    j.add((0, -.52, -.255), (.40, .46, .055), tone=TONGUE, bev=.03)
    j.add((0, -1.04, -.235), (.31, .22, .055), (-5, 0, 0), TONGUE, bev=.03)
    j.add((0, -.62, -.195), (.05, .40, .02), tone=TONGUE, bev=0)
    # teeth: short pegs of two blocks above, few below, and the two tusks of the lower jaw
    peg = lambda q, a, z, w, part, slim=(1, .64): clay.lock(part, [q.at(p) for p in (a, A(a) * .30 + A(z) * .70, z)], (0, -1, 0), w, w, (TOOTH,), slim=slim, twin=True)      # noqa: E731
    for x, y, long in ((.13, -1.52, .20), (.38, -1.48, .24), (.64, -1.34, .20), (.84, -1.19, .22), (1.05, -.96, .20), (1.20, -.70, .20), (1.31, -.42, .16)):
        peg(f, (x, y, -.14), (x, y, -.20 - long), .085, "HeadFace")
    for x, y, long in ((.16, -1.52, .16), (.46, -1.46, .20), (1.10, -.92, .18), (1.26, -.58, .16)):
        peg(j, (x, y, -.33), (x, y, -.25 + long), .075, "JawFace")
    clay.horn("JawFace", [j.at(q) for q in ((.80, -1.27, -.36), (.88, -1.40, -.12), (.90, -1.44, .12), (.85, -1.40, .36))], (0, 1, 0), .135, (TOOTH,), slim=(1, .80, .50), twin=True)
    j.add((.80, -1.28, -.27), (.155, .125, .06), (0, 0, 34), MID, twin=True)
    # the horns: ring after ring of growth, from dark sugar to pale tips, out of a dark socket
    for path, r, n in ((((.74, .36, .46), (.98, .92, .82), (1.02, 1.42, 1.42)), .235, 7), (((1.30, .16, .14), (1.80, .50, .26), (2.02, .84, .70)), .185, 6)):
        way = F.curve([f.at(p) for p in path], n)
        clay.add("Head", way[0], (r * 1.35, r * 1.10, r * 1.25), (-20, 20, 0), SPOT, twin=True, bev=.05)
        for i, (a, z) in enumerate(zip(way, way[1:])):
            t = i / (n - 1)
            c = A(F.ramp(CANDY, .10 + .85 * t), float).reshape(-1)[:3]
            tone = tuple(np.clip(c * 1.15 + 14, 0, 255)), tuple(c), tuple(c * .68)
            w = r * (1 - .80 * t ** 1.25)
            clay.bar("Head", a, z, (0, 1, 0), w, w, tone, twin=True, cut=(-.05, .62))
            clay.bar("Head", a, z, (0, 1, 0), w * .80, w * .80, tone, twin=True, cut=(.50, 1.08), bev=0)
    at = lambda n, x, y, z, r, o: wart(clay, n, f.at((x, y, z)), f.R @ A(o, float), r)                           # noqa: E731
    at("Head", .74, -.10, .60, .115, (.2, 0, 1))
    at("Head", .52, .20, .64, .080, (0, .1, 1))
    at("Head", .16, -.78, .47, .080, (0, -.2, 1))
    at("Head", .90, -1.33, .08, .080, (.6, -.8, .2))
    at("Head", 1.44, .12, .20, .100, (1, .1, .3))


def body(b, clay):
    H.trunk(clay, SPINE, WIDE, (-.95, -.40, .20, .80, 1.35, 1.85), (LIME, COAT, COAT, MID, LEMON, LEMON), DEEP, bev=.05)
    two = lambda c, h, rot=(0, 0, 0), tone=COAT, **k: clay.add("Body", c, h, rot, tone, twin=True, **k)          # noqa: E731
    bar = lambda a, z, up, w, t, tone=COAT, **k: clay.bar("Body", a, z, up, w, t, tone, twin=True, **dict(dict(bev=.06), **k))        # noqa: E731
    # the mass of the shoulders and of the hips, the glands behind the eyes, two ridges down the back, the bone of the hip that sticks out when a toad sits
    two((1.02, -.62, 2.60), (.46, .60, .48), (-20, 18, 0), bev=.12)
    two((.86, 1.34, 1.52), (.52, .74, .50), (-28, 10, 0), bev=.12)
    bar((.62, -.92, 3.52), (.92, .16, 3.02), (.35, .4, 1), .24, .15, LIME, bev=.08)
    bar((.34, -.30, 3.26), (.52, 1.20, 2.38), (.15, .5, 1), .13, .11, LIME)
    bar((.62, .62, 2.62), (.78, 1.92, 1.66), (.45, .5, 1), .17, .15)
    two((.32, 2.06, 1.46), (.30, .32, .40), (-30, 0, -12), bev=.10)
    clay.add("Body", (0, 1.86, 1.72), (.24, .40, .12), (-32, 0, 0), LIME, bev=.05)
    # the flank in three folds that hang down and back
    for i in range(3):
        y = -.02 + .42 * i
        bar((1.40, y, 2.50 - .20 * i), (1.30, y + .36, 1.56 - .14 * i), (1, 0, .15), .18, .11, MID if i % 2 else COAT)
    # the pale breast in three broad bars
    for i, (y, z, w) in enumerate(((-1.28, 2.30, .86), (-1.22, 1.96, .92), (-1.02, 1.62, .86))):
        clay.add("Body", (0, y, z), (w, .17, .19), (16 + 10 * i, 0, 0), LEMON, bev=.06)
    for p, way, size, spin in (((1.0, .35, 3), (.75, 0, 1), (.20, .26), 20), ((.72, -.45, 4), (.4, 0, 1), (.13, .17), 40), ((1.3, 1.45, 2), (1, .2, .6), (.17, .22), -20), ((1.5, .95, 2.2), (1, 0, .5), (.11, .14), 15)):
        lay(clay, "Body", p, way, size, SPOT, spin)
    for p, way, r in (((1.4, -.05, 2.7), (1, 0, .55), .135), ((1.3, .26, 2.6), (1, 0, .7), .10), ((1.2, 1.56, 2.0), (.8, .3, 1), .14), ((1.0, 1.90, 1.7), (.7, .6, .8), .10), ((.5, .75, 3), (.3, .3, 1), .11)):
        wart(clay, "Body", clay.hit("Body", p, way), way, r)
    # ---- the throat sac: five soft folds, light between them
    for i, (z, w, d, h) in enumerate(((2.16, .80, .46, .115), (1.89, .95, .58, .115), (1.62, .98, .64, .115), (1.35, .88, .58, .115), (1.11, .62, .42, .095))):
        clay.add("Throat", (0, -1.50 + .03 * i, z), (w, d, h), (-3 * i, 0, 0), FOLD if i % 2 else LEMON, bev=.075)
        if i:
            clay.add("ThroatGlow", (0, -1.50 + .03 * i, z + .135), (w * .94, d * .95, .045), (-3 * i, 0, 0), LEMON, bev=0)


def legs(b, clay):
    tones = (LIME, COAT, MID)
    for tag, (h, k, w) in ARMS.items():
        s = 1 if tag[1] == "L" else -1
        H.arm(clay, tag, h, k, w, FORE, tones)
        H.webfoot(clay, "Shin" + tag, 1.80 * s, -1.30, 1.18, 1.30, .42, tones, CLAW, WEB, spread=23, turn=5 * s)
        wart(clay, "Leg" + tag, A(h) * .45 + A(k) * .55 + (.24 * s, -.18, .32), (s, -.5, .9), .11, twin=False)
    for tag, (h, k, c) in JUMP.items():
        s = 1 if tag[1] == "L" else -1
        H.jumper(clay, tag, h, k, c, (1.93 * s, .98, .30), HIND, tones)
        H.webfoot(clay, "Shin" + tag, 1.93 * s, .80, 1.18, 1.62, .40, tones, CLAW, WEB, spread=17, turn=3 * s)
        for part, a, z, up, wide, lift, ts in (("Leg", h, k, (.5 * s, 0, 1), .50, .575, (.22, .50, .78)), ("Shin", k, c, (s, 0, .15), .30, .42, (.16, .42))):      # the dark bands of a frog's leg
            for i, t in enumerate(ts):
                clay.bar(part + tag, a, z, up, wide * (1 - .10 * i), .05, SPOT, cut=(t - .055, t + .055), lift=lift)
        mid = A(h) * .5 + A(k) * .5
        for d, r in (((.36, -.06, .36), .13), ((.10, .22, .50), .10)):
            wart(clay, "Leg" + tag, mid + A(d) * (s, 1, 1), (.7 * s, .1, 1), r, twin=False)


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
        p = max((clay.hit("Leg" + tag, h * (1 - t) + e * t, way) for t in (.0, .2, .4)), key=lambda q: q @ way)
        X.LEAN[0] = 3
        put("Leg" + tag, X.lames(p + (0, .02, .34) + way * .02, way, (.42 * s, 0, -1), .44, .54, 2, BRONZE, .09))
        X.LEAN[0] = 0
        put("Leg" + tag, X.beam(p + A((-.02 * s, 0, .30)), p + A((-.52 * s, .04, .52)), (.4 * s, 0, 1), (0, 1, 0), .06, .32, LEATHER))


if __name__ == "__main__":
    H.main(sys.modules[__name__])
