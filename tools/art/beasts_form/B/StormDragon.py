"""StormDragon, version B "all blocks": the storm itself, crouched low over its prey. A flat broad head like a crocodile's with a wide nose, two horns on its bridge and a fan of
silver spines behind it; elbows that stand out to the sides, calm rows of broad scales on the flanks, two crests of blades on the back; wings that hang down in rags with
lightning in the skin; the tail comes over the back like a scorpion's and ends in a morning star. Finely cut are only its things: the collar with thorns, the plates of silver
on breast and throat, the bracers, the golden cuffs on the great horns.
    python tools/art/turn.py tools/art/beasts_form/B/StormDragon.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _raptors as W  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "StormDragon", "slit", 1.0, .94, 2.8, .16
FACE = 5.8
CLOSE = [("ShinFL", 4.8, 14, 50), ("Body", 7.0, 24, 140), ("Frill", 6.4, 10, 150), ("WingL", 7.0, 6, 0), ("Tail2", 5.0, 14, 60)]
POSE = {"LegFL": (22, 0, 0), "ShinFL": (-18, 0, 0), "LegFR": (-20, 0, 0), "LegHL": (-20, 0, 0), "ShinHL": (16, 0, 0), "LegHR": (20, 0, 0), "Neck": (6, 0, 14), "Head": (6, 0, 14), "Jaw": (-10, 0, 0),
        "Tail": (0, 0, 14), "Tail2": (0, 0, 16), "WingL": (0, -24, 0), "WingR": (0, 24, 0)}
SHADE = .75
SKIN = K.fur((112, 232, 242), (36, 164, 192), (22, 98, 150), (16, 54, 106))
TOP, HIDE, LOW, DEEP = SKIN(.42), SKIN(), SKIN(-.45), SKIN(-.95)
SILVER = ((240, 244, 255), (198, 208, 232), (128, 142, 178))
STEEL = ((166, 178, 208), (122, 136, 172), (78, 90, 126))
BONE = ((255, 254, 246), (240, 240, 244), (180, 186, 208))
GUM = ((160, 48, 92), (124, 32, 78), (84, 20, 58))
PIT = ((16, 22, 44), (10, 16, 36), (6, 10, 26))
AMBER = [((255, 200, 70), (228, 160, 34), (160, 98, 22)), ((255, 250, 190), (255, 226, 110), (214, 158, 40))]
LIGHT = (255, 236, 80)
SHINE = (LIGHT,) * 3
SKY = [((24, 58, 116), (18, 46, 100), (12, 34, 80)), ((24, 78, 138), (18, 64, 122), (12, 46, 96)), ((28, 104, 160), (22, 88, 144), (16, 64, 114)), ((36, 134, 182), (28, 114, 166), (20, 84, 134)),
       ((58, 168, 206), (44, 146, 190), (30, 110, 156)), ((100, 208, 230), (78, 184, 214), (52, 142, 178)), ((160, 244, 248), (132, 226, 240), (90, 180, 206))]
PLATE, NAVY, GOLD = ((92, 108, 150), (190, 204, 232), (255, 226, 130)), ((16, 40, 88), (30, 78, 140), (92, 170, 220)), X.tones("gold")
P, HEAD_K, TILT = A((0, -3.95, 3.62)), 1.62, 9
LOOK, EYES = X.unit((.56, -.82, .16)), A((.47, -.72, .19))
BIG = F.curve([(.48, .04, .42), (.68, .26, .86), (.66, .36, 1.34), (.82, .66, 1.86)], 4)
# the body from the breast to the rump: (y, z, half its width, half its height)
TRUNK = [(-2.02, 2.44, .98, .84), (-1.44, 2.46, 1.24, .98), (-.84, 2.48, 1.30, .98), (-.24, 2.54, 1.20, .92), (.36, 2.62, 1.02, .82), (.96, 2.70, 1.00, .80), (1.52, 2.76, 1.04, .80), (2.06, 2.74, .74, .62)]
LEGS = {"FL": ((1.10, -1.35, 2.45), (2.02, -1.05, 1.72), (1.92, -1.95, .80), (1.96, -2.40)), "FR": ((-1.10, -1.35, 2.45), (-2.02, -.65, 1.72), (-1.96, -1.25, .80), (-2.02, -1.62)),
        "HL": ((.95, 1.45, 2.75), (1.62, .78, 1.85), (1.52, 2.05, 1.00), (1.56, 1.78)), "HR": ((-.95, 1.45, 2.75), (-1.62, 1.00, 1.85), (-1.52, 2.45, 1.02), (-1.56, 2.22))}
THICK = 1.36
NECK = F.curve([(0, -1.7, 3.0), (0, -2.5, 3.42), (0, -3.25, 3.62), (0, -3.95, 3.50)], 5)
TAIL = F.curve([(0, 1.9, 2.75), (.08, 3.1, 2.42), (.35, 4.35, 2.55), (.62, 5.10, 3.45), (.62, 5.05, 4.55), (.50, 4.45, 5.35)], 11)
# the wing, as tools/creature_bones.py knows it
ROOT, ELBOW, WRIST = (.55, -.55, 3.05), (1.95, .55, 4.65), (2.95, -.95, 6.25)
TIPS = [[WRIST, (4.35, -1.10, 6.25), (5.45, -.75, 4.85)], [WRIST, (4.45, -.10, 5.35), (5.35, .70, 3.10)], [WRIST, (3.95, .80, 4.60), (4.45, 1.95, 2.00)], [WRIST, (3.15, 1.25, 4.35), (3.10, 2.85, 2.05)]]
INNER, EDGE = [ELBOW, (1.85, 1.75, 3.75), (1.70, 2.90, 2.75)], [ROOT, (.72, .75, 3.15), (.80, 1.95, 3.05)]


def prepare(b, clay):
    W.start(b, clay, P, HEAD_K, TILT, (0, -.32, -.20), 27, EYES, LOOK, .38, .205, LOW[1])


def head(b, clay):
    f, j = b.head, b.jaw
    one = lambda c, h, rot=(0, 0, 0), tone=HIDE, **k: f.add(c, h, rot, tone, twin=False, **k)                   # noqa: E731
    two = lambda c, h, rot=(0, 0, 0), tone=HIDE, **k: f.add(c, h, rot, tone, twin=True, **k)                    # noqa: E731
    bar = lambda a, z, up, w, t, tone=HIDE, **k: f.bar(a, z, up, w, t, tone, **dict(dict(twin=True, bev=.022), **k))        # noqa: E731
    horn = lambda q, pts, up, r, tones, twin=True, slim=(1, .84, .66, .46, .24): clay.horn(q.part, [q.at(p) for p in pts], q.R @ A(up, float), r * HEAD_K, tones, slim=slim, twin=twin)      # noqa: E731
    # masses: a flat broad skull, a snout that is narrow before the eyes and wide at the nose
    one((0, .04, .14), (.58, .44, .36))
    one((0, -.02, .52), (.40, .42, .07), (5, 0, 0), TOP)
    one((0, -.76, .12), (.30, .40, .25))
    one((0, -1.12, .07), (.285, .30, .19), (4, 0, 0))
    one((0, -.96, -.03), (.33, .56, .10), tone=LOW)
    one((0, -1.38, .06), (.36, .22, .165), bev=.05)
    # the bridge: scales in steps, two horns out of it, the great one in front
    for i, (y, z, w) in enumerate(((-1.02, .27, .20), (-.72, .37, .22), (-.42, .50, .24))):
        one((0, y, z), (w, .20, .055), (18, 0, 0), TOP if i % 2 else HIDE)
    one((0, -1.20, .23), (.19, .17, .07), (6, 0, 0), LOW)
    horn(f, F.curve([(0, -1.16, .20), (0, -1.36, .58), (0, -1.22, 1.08)], 4), (0, -1, 0), .138, (STEEL, SILVER, SILVER, BONE), twin=False, slim=(1, .82, .60, .34))
    horn(f, F.curve([(0, -.84, .32), (0, -.95, .56), (0, -.86, .82)], 3), (0, -1, 0), .100, (STEEL, SILVER, BONE), twin=False, slim=(1, .74, .42))
    # the nose: broad raised rims with a dark hole each
    two((.205, -1.50, .215), (.120, .13, .075), (10, -10, 12), TOP, bev=.035)
    two((.225, -1.625, .195), (.055, .02, .040), (10, -10, 12), PIT, bev=0)
    # a snarl: three slanting folds above the lip
    for i in range(3):
        bar((.345 + .022 * i, -1.20 + .19 * i, .06), (.215, -1.08 + .20 * i, .27 + .04 * i), (1, 0, .3), .055, .040, TOP if i % 2 == 0 else HIDE, bev=0)
    W.maw(clay, f, j, [(.27, -1.57, -.02), (.40, -1.36, .0), (.355, -1.02, -.05), (.45, -.60, -.12), (.62, -.22, -.16)], [(.23, -1.40, -.24), (.315, -1.18, -.23), (.36, -.72, -.25), (.52, -.24, -.27)],
          (TOP, HIDE, LOW), GUM, BONE, SHINE, n=(6, 5), fang=.42, tooth=.095)
    # cheek bones, jaw muscle, temple
    bar((.38, -.94, .02), (.72, -.22, .09), (.8, -.5, .2), .070, .11, HIDE)
    bar((.44, -.80, -.09), (.76, -.02, -.12), (1, -.3, 0), .13, .12)
    two((.66, .04, -.24), (.14, .32, .18), (16, 0, 0), LOW)
    two((.62, -.04, .30), (.14, .34, .22), (0, 0, -6), LOW)
    f.coat((.79, .14, .02), (1, 0, 0), (0, 1, -.12), 3, 2, .18, .32, (HIDE, LOW))
    # the eye under two heavy brows
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, HIDE), HIDE, LOW, DEEP, PIT, fall=-17, slant=-13, s=.86)
    bar((.11, -1.00, .37), (.70, -.40, .57), (.1, -.5, 1), .095, .085, TOP, bev=.03)
    bar((.18, -.76, .50), (.84, -.10, .72), (.1, -.4, 1), .115, .075, HIDE)
    two((.48, -.16, .50), (.24, .32, .10), (6, 16, 0), LOW)
    # the horns: a great pair with growth rings, a pair that points forward from the cheeks, thorns under the jaw
    horn(f, BIG, (0, -1, .3), .200, (STEEL, SILVER, SILVER, BONE), slim=(1, .86, .66, .40))
    for i in (2, 3):
        f.bar(BIG[i], BIG[i] + (BIG[i + 1] - BIG[i]) * .20, (0, -1, .3), .252 - .045 * i, .252 - .045 * i, STEEL, twin=True, bev=0)
    horn(f, ((.70, .02, -.14), (1.07, -.16, -.31), (1.23, -.58, -.30)), (0, 0, 1), .125, (STEEL, BONE), slim=(1, .56))
    horn(j, ((.26, -1.10, -.34), (.34, -1.20, -.64), (.34, -1.06, -.90)), (0, 1, 0), .085, (STEEL, BONE), slim=(1, .5))
    horn(j, ((.36, -.66, -.34), (.50, -.58, -.64), (.54, -.36, -.88)), (0, 1, 0), .085, (STEEL, BONE), slim=(1, .5))
    # ---- the frill: eight silver spines, a skin between them that is open where the horns stand
    front = f.R @ A((0, -1.0, .25))
    lines = []
    for t in (38, 68, 98, 128):
        d = A((math.sin(math.radians(t)), 0, math.cos(math.radians(t))))
        q = 1.16 if t == 68 else .84 if t == 128 else 1.0
        p = [A((0, .24, .02)) + d * .42, A((0, .52, .06)) + d * .98 * q, A((0, .94, .12)) + d * 1.52 * q]
        lines.append([f.at(x) for x in (*p, 2 * p[2] - p[1] - (0, .12, 0))])
        clay.horn("Frill", lines[-1], front, .115, (STEEL, SILVER, BONE), slim=(1, .76, .46), twin=True)
    f.add((0, .32, .08), (.54, .10, .46), tone=DEEP, part="Frill")
    for i, (a, z) in enumerate(zip(lines, lines[1:])):
        W.sail(clay, "Frill", a, z, front, (SKY[2], SKY[4], SKY[5], SKY[6]))
        if i < 2:
            on = lambda t, u: W.on_skin(a, z, t, u, front, 0)[0]                                              # noqa: E731, B023
            W.bolt(clay, "FrillGlow", [on(.14, .5), on(.30, .32), on(.40, .66), on(.66, .46)], front, .050, .062, SHINE)


def body(clay):
    W.trunk(clay, TRUNK, (DEEP, LOW, HIDE, LOW, LOW), DEEP, bev=0, thick=.16, n=8)
    W.rows(clay, TRUNK, (6, 5, 4, 3, 2), 36, (30, 128), .80, ((LOW, HIDE), (HIDE, TOP)), back=1, lift=6, thick=.05)
    two = lambda c, h, rot=(0, 0, 0), tone=HIDE, **k: clay.add("Body", c, h, rot, tone, twin=True, **k)          # noqa: E731
    clay.add("Body", (0, -1.72, 2.86), (.91, .56, .50), (-22, 0, 0), LOW, bev=.08)                              # the foot of the neck, breast, muscles over the shoulder
    two((.62, -2.12, 2.34), (.40, .26, .52), (4, 0, 18), TOP, bev=.07)
    two((.92, -1.20, 3.10), (.34, .66, .24), (-8, 26, 0), HIDE, bev=.06)
    for (y, z), w, n in (((-1.78, 1.66), .62, (0, -.6, -1)), ((-1.16, 1.50), .58, (0, -.1, -1)), ((-.52, 1.53), .54, (0, 0, -1)), ((.10, 1.66), .48, (0, .1, -1)), ((.72, 1.84), .44, (0, .1, -1))):
        n = X.unit(n)
        clay.add("Body", (0, y, z), (w, .34, .12), tone=SILVER, bev=0, R=np.stack([W.SIDE, X.unit(np.cross(W.SIDE, n)), n], 1))
    # two crests of blades that lean outwards
    line = F.curve([(.30, -1.25, 3.36), (.34, .2, 3.36), (.30, 2.1, 3.28)], 5)
    for i, p in enumerate(line):
        q = (.90, 1.12, 1.14, 1.04, .86, .62)[i]
        o = X.unit((.42, .30, 1))
        clay.lock("Body", [p - o * .16, p + o * .40 * q, p + o * .86 * q + (0, .20 * q, 0)], (1, 0, -.4), .25 * q, .070, (STEEL, BONE), slim=(1, .52), twin=True)
    # where lightning struck its back crystals grow, and a bolt runs down each flank
    for p, d, q in (((.56, -.66, 3.36), (.75, -.15, 1), 1.1), ((-.52, .34, 3.30), (-.80, .10, 1), .95), ((.52, 1.34, 3.34), (.70, .35, 1), .80)):
        p, d = A(p), X.unit(d)
        side = X.unit(np.cross(d, (0, 1, 0)))
        clay.add("Body", p, (.30 * q, .32 * q, .12), (0, math.degrees(math.atan2(d[0], d[2])), 0), DEEP)
        for e, long, r in ((d, .95, .112), (d + side * .55 + (0, -.30, 0), .66, .100), (d - side * .50 + (0, .45, 0), .58, .095)):
            e = X.unit(e)
            clay.horn("Body", [p, p + e * long * .62 * q, p + e * long * q], (0, 1, 0), r * q, AMBER, slim=(1, .60))
        clay.bar("BodyGlow", p, p + X.unit(d + side * .2 + (0, .1, 0)) * .50 * q, (0, 1, 0), .11 * q, .11 * q, SHINE)
    x = max(clay.hit("Body", (0, y, 2.66), (1, 0, 0))[0] for y in (-.2, .2, .6, .9)) + .02                    # it lies in one plane, or its pieces crumple
    on = lambda y, z: A((x, y, z))                                                                           # noqa: E731
    W.bolt(clay, "BodyGlow", [on(-.50, 2.92), on(-.10, 2.64), on(.16, 2.84), on(.96, 2.50)], (1, 0, 0), .080, .10, SHINE)


def tail(clay):
    r = np.linspace(.54, .19, 12)
    W.spine(clay, ["Tail"] * 5 + ["Tail2"] * 6, TAIL, r, (HIDE, LOW), 1, (SILVER,), (HIDE, TOP), (55,), (.62, .15, (STEEL, BONE)))
    clay.add("Tail2", TAIL[5], (r[5] * .95,) * 3, (20, 30, 10), LOW, bev=.05)
    e = TAIL[-1]                                            # the morning star: a core of light in eight blades
    clay.add("Tail2Glow", e, (.29, .29, .29), (24, 38, 12), SHINE, bev=.06)
    for d in ((0, -1, .35), (0, -.2, 1), (0, .55, .9), (.9, -.3, .5), (-.9, -.3, .5), (.75, -.5, -.6), (-.75, -.5, -.6), (0, -.6, -.9)):
        d = X.unit(d)
        q = 1.0 if abs(d[0]) < .1 else .82
        clay.lock("Tail2", [e + d * .16, e + d * .62 * q, e + d * 1.18 * q], np.cross(d, (.3, .5, .8)), .20, .085, (STEEL, BONE), slim=(1, .5))
    for i, a in enumerate(np.arange(6) * math.pi / 3):      # small stars of light and sickles that circle round it
        d, t, up = A((math.sin(a), math.cos(a), 0)), A((math.cos(a), -math.sin(a), 0)), A((0, 0, 1.0))
        c = e + d * 1.35
        if i % 2:
            clay.bar("SparksGlow", c - (t + up) * .11, c + (t + up) * .11, d, .155, .060, SHINE)       # a square that stands on its corner
        else:
            clay.lock("Sparks", [c - t * .46 + d * .10, c - t * .16 - d * .05, c + t * .16 - d * .05, c + t * .46 + d * .10], up, .085, .040, (SILVER, BONE, SILVER), slim=(.7, 1, .7))


def legs(clay):
    for tag, (h, k, w, (fx, fy)) in LEGS.items():
        s, front = 1 if tag[1] == "L" else -1, tag[0] == "F"
        clay.leg(tag, h, k, w, (fx, fy), (TOP, HIDE, LOW, DEEP, (LOW, DEEP)), s=THICK, tuft=False)
        clay.paw("Shin" + tag, fx, fy, (-.34, 0, .34), .155, LOW, BONE, None, wide=.52, long=1.10, high=1.10, hook=2.1)
        o = A(k) + (.04 * s, .34, .04) if front else A(w) + (0, .22, 0)      # a spur at the elbow or the heel
        clay.horn("Shin" + tag, [o, o + (.10 * s, .36, .16), o + (.06 * s, .68, .54)], (1, 0, 0), .122, (STEEL, BONE), slim=(1, .5))
        if not front:                                       # the haunch from behind
            clay.coat("Leg" + tag, A(h) + (.06 * s, .70, .10), (0, 1, .25), (0, .15, -1), 2, 3, .40, .50, (TOP, HIDE, LOW), lift=9, thick=.05, twin=False)
        for r, t in enumerate((.72, .36)):                  # two rows of broad scales down the outside
            clay.coat("Leg" + tag, A(h) * (1 - t) + A(k) * t + (.30 * s, 0, .22), (s, 0, .35), X.unit(A(k) - h), 3 - r, 1, .28, .46, ((HIDE, TOP)[r],), lift=9, thick=.05, twin=False)


def wings(clay):
    skins, out = W.skin_wing(clay, ROOT, ELBOW, WRIST, TIPS, INNER, EDGE, SKY, (TOP, HIDE, LOW), (STEEL, BONE), r=1.08,
                             torn=(((.42, .95),), ((.58, 1.20),), ((.44, 1.05),), ((.55, 1.15),)), thumb=[WRIST, (3.02, -1.30, 6.68), (3.02, -1.72, 6.86), (3.00, -2.05, 6.90)])
    clay.lock("WingL", F.curve([WRIST, (3.10, -.66, 6.80), (3.15, -.30, 7.45)], 3), (1, 0, 0), .165, .15, (STEEL, SILVER, BONE), slim=(1, .72, .40), twin=True)
    clay.horn("WingL", [ELBOW, (1.95, .95, 5.10), (1.90, 1.25, 5.65)], (1, 0, 0), .122, (STEEL, BONE), slim=(1, .5), twin=True)
    for (a, c), main, fork in zip(skins, (((.18, .5), (.36, .30), (.44, .60), (.64, .36), (.86, .52)), ((.14, .5), (.32, .68), (.40, .36), (.60, .62), (.68, .40), (.92, .56)), ((.26, .5), (.44, .32), (.52, .62), (.84, .44))),
                                  (((.44, .60), (.70, .74)), ((.60, .62), (.80, .78)), ((.52, .62), (.68, .74)))):
        for pts, w in ((main, .085), (fork, .055)):
            pts = [W.on_skin(a, c, t, u, out) for t, u in pts]
            W.bolt(clay, "WingLGlow", [p for p, _ in pts], pts[1][1], w, .080, SHINE)


def sculpt(b, clay):
    head(b, clay)
    thick = np.linspace(.92, .66, 6)
    W.spine(clay, ["Neck"] * 5, NECK, thick, (LOW, HIDE), -1, (SILVER,), None, (), None, .74)
    body(clay)
    tail(clay)
    legs(clay)
    wings(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

RIMS = ((0, -.05), (0, .15), (.24, .13), (.76, .13), (1, .15), (1, -.05))


def gear(b, clay):
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    band = lambda a, z, up, wide, deep, cut=.3: K.sleeve(a, z, up, wide, deep, [GOLD[0], GOLD[2], NAVY[1], GOLD[2], GOLD[0], NAVY[0]], RIMS, cut)      # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .040)
    X.LEAN[0] = 3
    # golden cuffs with a stone on the great horns
    a, z = f.at(BIG[0]), f.at(BIG[1])
    up, r = f.R @ X.unit((0, -1, .3)), .200 * HEAD_K
    ring = K.sleeve(a + (z - a) * .46, a + (z - a) * .84, up, r, r, [GOLD[0], GOLD[2], GOLD[1], GOLD[2], GOLD[0], GOLD[0]])
    d = X.unit(z - a)
    n = X.unit(up - d * (up @ d))
    gem = K.stone(a + (z - a) * .65 + n * (r + .10), n, .13, LIGHT, GOLD)
    put("Head", ring, X.mirror(ring))
    put("HeadGlow", gem, X.mirror(gem))
    # plates down the breast, the throat and the belly
    for z, w in ((1.98, .62), (2.46, .74)):
        y = min(clay.hit("Body", (x * w * .6, 0, z + q), (0, -1, 0))[1] for x in (-1, 0, 1) for q in (-.2, .2))
        put("Body", X.plate((0, y - .04, z + .32), (0, -1, -.12), (0, 0, -1), w, .74, PLATE, .10, .14))
    # the collar round the thick neck, with thorns
    i = 2
    p, d = (NECK[i] + NECK[i + 1]) / 2, X.unit(NECK[i + 1] - NECK[i])
    u = X.unit(np.cross(W.SIDE, d))
    u = u if u[2] > 0 else -u
    hx = max(abs(clay.hit("Neck", p + d * q + u * e, W.SIDE)[0]) for q in (-.1, .1) for e in (-.2, 0, .2)) + .02
    hi, lo = (max((clay.hit("Neck", p + d * q, u * s) - p) @ (u * s) for q in (-.1, .1)) + .02 for s in (1, -1))
    o, hz = p + u * (hi - lo) / 2, (hi + lo) / 2
    put("Neck", band(o - d * .22, o + d * .22, u, hx, hz, .34))
    for g in (-100, -55, 0, 55, 100):
        w = W.SIDE * math.sin(math.radians(g)) + u * math.cos(math.radians(g))
        q = o + W.SIDE * np.clip(w[0] * 1.5, -1, 1) * hx + u * np.clip((w @ u) * 1.5, -1, 1) * hz + w * .06
        put("Neck", X.stud(q, w, .15, "gold", 6, .4), X.claw([q, q + w * .30, q + w * .60 + (0, .12, 0)], .12, (226, 232, 246)))
    # bracers: with thorns in front, plain ones behind
    for tag, (h, k, w, _) in LEGS.items():
        s, k, w = 1 if tag[1] == "L" else -1, A(k), A(w)
        out = A((s, 0, 0.0))
        d = X.unit(w - k)
        n = X.unit(out - d * (out @ d))
        put("Shin" + tag, band(k + (w - k) * .26, k + (w - k) * .66, out, .31 * THICK, .26 * THICK))
        if tag[0] == "F":
            for t in (.36, .56):
                q = k + (w - k) * t + n * (.26 * THICK + .06)
                put("Shin" + tag, X.claw([q, q + n * .24 + (0, 0, .03), q + n * .44 + (0, 0, .18)], .11, (226, 232, 246)))
    X.LEAN[0] = 0


if __name__ == "__main__":
    K.main(sys.modules[__name__])
