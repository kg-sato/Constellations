"""StormDragon, version B: the storm itself, crouched low over its prey. A flat broad head like a crocodile's with a wide nose, two horns on its bridge and a fan of
silver spines behind it; elbows that stand out to the sides, calm rows of broad scales on the flanks, two crests of blades on the back; wings that hang down with a torn
edge and lightning in the skin; the tail comes over the back like a scorpion's and ends in a morning star. Finely cut are only its things: the collar with thorns, the plates of silver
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
    horn = lambda q, pts, r, tones, slim=None, twin=True, n=4, up=(0, -1, .3): W.spike(clay, q.part, [q.at(p) for p in pts], r * HEAD_K, tones, q.R @ A(up, float), slim, twin, n)      # noqa: E731
    # a flat broad skull like a crocodile's; the snout is narrow before the eyes and wide at the nose
    K.skull(f, HIDE, rows=[(.46, -.16, .48, .54, .42, .13), (.08, -.24, .58, .66, .48, .15), (-.34, -.24, .56, .60, .38, .13), (-.70, -.18, .41, .42, .25, .09), (-1.04, -.14, .29, .345, .22, .07),
                          (-1.34, -.13, .26, .39, .27, .08), (-1.58, -.08, .21, .34, .24, .07)])
    K.cheeks(f, HIDE, rows=[(-1.00, (.12, .31), -.15, .0, .05), (-.66, (.12, .53), -.22, .08, .07), (-.14, (.12, .75), -.36, .15, .11), (.18, (.12, .77), -.40, .15, .11), (.42, (.12, .60), -.32, .08, .08)])
    lip = [(-1.55, (.05, .30), -.11, .02, .04), (-1.34, (.08, .435), -.125, .045, .06), (-1.00, (.10, .395), -.165, .0, .055), (-.60, (.10, .505), -.235, -.06, .055), (-.34, (.10, .60), -.27, -.12, .04)]
    K.lips(f, TOP, rows=lip, gum=GUM)
    one((0, -.90, -.145), (.27, .62, .02), tone=GUM, bev=0)
    # the nose: two broad rims with a dark hole each; two horns on the bridge, the great one in front
    two((.20, -1.47, .235), (.125, .13, .065), (8, -10, 12), TOP, bev=.05)
    two((.215, -1.600, .215), (.052, .03, .036), (8, -10, 12), PIT, bev=0)
    horn(f, F.curve([(0, -1.12, .16), (0, -1.36, .58), (0, -1.22, 1.08)], 4), .170, (STEEL, SILVER, SILVER, BONE), (1, .88, .66, .42, .14), False, 8)
    horn(f, F.curve([(0, -.80, .28), (0, -.95, .56), (0, -.86, .82)], 3), .115, (STEEL, SILVER, BONE), (1, .80, .50, .14), False)
    # the eye in its frame under one heavy brow that runs out to the side
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, HIDE), HIDE, HIDE, LOW, PIT, fall=-17, slant=-16, s=.86)
    K.brow(f, TOP, ((.10, -1.04, .33), (.30, -.84, .45), (.60, -.48, .62), (.92, -.04, .76)), .155, .105)
    # the horns: a great pair with growth rings, a pair that points forward from the cheeks, thorns under the jaw
    horn(f, BIG, .205, (STEEL, SILVER, SILVER, BONE), (1, .92, .74, .50, .14), n=8)
    for i in (2, 3):
        e = BIG[i] + (BIG[i + 1] - BIG[i]) * .16
        clay.tube("Head", [f.at(BIG[i]), f.at(e)], [(w * HEAD_K,) * 2 for w in ((.180, .176), (.132, .128))[i - 2]], f.R @ A((0, -1, .3)), STEEL, twin=True)
    horn(f, F.curve([(.66, .04, -.12), (1.08, -.14, -.31), (1.24, -.60, -.30)], 3), .140, (STEEL, SILVER, BONE), (1, .84, .54, .14), up=(0, 0, 1))
    # the jaw hangs open: gum, a tongue of light, teeth in both rows
    K.jaw(j, HIDE, rows=[(-.04, -.54, -.22, .46, .44, .09), (-.50, -.50, -.25, .39, .36, .08), (-1.00, -.46, -.25, .30, .28, .06), (-1.30, -.47, -.22, .275, .25, .06), (-1.46, -.40, -.25, .20, .19, .04)])
    j.add((0, -.84, -.243), (.25, .50, .02), tone=GUM, bev=0)
    j.add((0, -.72, -.185), (.17, .40, .035), (-3, 0, 0), SHINE, part="JawGlow", bev=0)
    j.add((0, -1.22, -.185), (.13, .14, .030), (6, 0, 0), SHINE, part="JawGlow", bev=0)
    W.teeth(clay, f, "HeadFace", [(.27, -1.52, -.10), (.38, -1.34, -.12), (.345, -1.00, -.16), (.45, -.60, -.23), (.54, -.36, -.26)], 6, BONE, .085, .42)
    W.teeth(clay, j, "JawFace", [(.17, -1.40, -.24), (.235, -1.28, -.22), (.265, -1.00, -.25), (.345, -.50, -.25), (.39, -.24, -.24)], 5, BONE, .080, .36, 1)
    horn(j, ((.24, -1.10, -.38), (.33, -1.20, -.66), (.34, -1.04, -.92)), .095, (STEEL, BONE), up=(0, 1, 0))
    horn(j, ((.32, -.64, -.40), (.48, -.58, -.66), (.54, -.34, -.90)), .095, (STEEL, BONE), up=(0, 1, 0))
    # ---- the frill: eight silver spines round the back of the head, a skin between them that is open where the horns stand; it stands steep, so that the collar behind it stays free
    front = f.R @ A((0, -1.0, .15))
    lines = []
    for t in (38, 68, 98, 124):
        d = A((math.sin(math.radians(t)), 0, math.cos(math.radians(t))))
        q = 1.12 if t == 68 else .78 if t == 124 else 1.0
        lines.append([f.at(x) for x in (A((0, .16, .02)) + d * .40, A((0, .40, .05)) + d * .98 * q, A((0, .74, .08)) + d * 1.50 * q, A((0, .94, .08)) + d * 1.96 * q)])
        W.spike(clay, "Frill", lines[-1], .125, (STEEL, SILVER, BONE), front, (1, .80, .56, .16), True)
    f.add((0, .24, .10), (.52, .12, .44), tone=LOW, part="Frill", bev=.10)
    for i, (a, z) in enumerate(zip(lines, lines[1:])):
        W.skin(clay, "Frill", a, z, front, (SKY[2], SKY[4], SKY[5]), ((0, .84), (.5, .66), (1, .84)), .03, .05)
        if i < 2:
            on = lambda t, u: W.on_skin(a, z, t, u, front, .05)[0]                                            # noqa: E731, B023
            W.bolt(clay, "FrillGlow", [on(.16, .5), on(.30, .34), on(.36, .62), on(.60, .48)], front, .055, .075, SHINE)


def body(clay):
    W.trunk(clay, TRUNK, (DEEP, LOW, HIDE, HIDE, SILVER, SILVER))
    tube = lambda pts, sizes, up, tone: clay.tube("Body", pts, sizes, up, tone, twin=True)                      # noqa: E731
    tube([(.34, -2.18, 2.86), (.62, -2.10, 2.46), (.62, -1.72, 1.98)], [(.24, .16), (.46, .34), (.26, .16)], (0, -1, 0), HIDE)      # breast, shoulder, croup
    tube([(.56, -1.90, 3.12), (.92, -1.30, 3.14), (.86, -.50, 2.98)], [(.22, .14), (.44, .28), (.18, .10)], (.6, 0, 1), HIDE)
    # calm rows of broad scales on the flanks
    W.rows(clay, TRUNK, (6, 5, 4, 3), 11, (36, 118), 1.00, ((LOW, HIDE),), 1, tip=.62)
    # two crests of blades that lean outwards
    for i, p in enumerate(F.curve([(.30, -1.25, 3.34), (.34, .2, 3.36), (.30, 2.1, 3.28)], 4)):
        q = (.96, 1.20, 1.16, .92, .64)[i]
        o = X.unit((.42, .30, 1))
        clay.tube("Body", [p - o * .16, p + o * .42 * q, p + o * .92 * q + (0, .22 * q, 0)], [(.30 * q, .08), (.21 * q, .07), (.05, .03)], (1, 0, -.4), [STEEL, SILVER], twin=True, n=4)
    # where lightning struck its back crystals grow, and a bolt runs down each flank
    for p, d, q in (((.56, -.66, 3.32), (.75, -.15, 1), 1.1), ((-.52, .34, 3.28), (-.80, .10, 1), .95), ((.52, 1.34, 3.30), (.70, .35, 1), .80)):
        p, d = A(p), X.unit(d)
        side = X.unit(np.cross(d, (0, 1, 0)))
        for e, long, r in ((d, 1.05, .150), (d + side * .55 + (0, -.30, 0), .72, .115), (d - side * .50 + (0, .45, 0), .64, .110)):
            e = X.unit(e)
            W.spike(clay, "Body", [p - e * .06, p + e * long * .66 * q, p + e * long * q], r * q, AMBER, (0, 1, 0), (.8, 1, .16))
        clay.bar("BodyGlow", p, p + X.unit(d + side * .2 + (0, .1, 0)) * .50 * q, (0, 1, 0), .13 * q, .13 * q, SHINE)
    on = lambda y, z: clay.hit("Body", (0, y, z), (1, 0, 0)) + (.03, 0, 0)                                       # noqa: E731
    W.bolt(clay, "BodyGlow", [on(-.46, 2.90), on(-.08, 2.62), on(.16, 2.84), on(.92, 2.48)], (1, 0, 0), .095, .07, SHINE)


def tail(clay):
    r = np.linspace(.54, .19, 12)
    look = (HIDE, DEEP, SILVER, 1, .92, (.66, .17, (STEEL, SILVER)), 0, STEEL)
    W.spine(clay, "Tail", TAIL[:6], r[:6], *look)
    W.spine(clay, "Tail2", TAIL[5:], r[5:], *look)
    clay.add("Tail2", TAIL[5], (r[5] * .92, r[5] * .80, r[5] * .92), (10, 0, 6), HIDE, bev=.12)
    e = TAIL[-1]                                            # the morning star: a core of light in eight blades
    clay.add("Tail2Glow", e, (.30, .30, .30), (24, 38, 12), SHINE, bev=.09)
    for d in ((0, -1, .35), (0, -.2, 1), (0, .55, .9), (.9, -.3, .5), (-.9, -.3, .5), (.75, -.5, -.6), (-.75, -.5, -.6), (0, -.6, -.9)):
        d = X.unit(d)
        q = 1.0 if abs(d[0]) < .1 else .82
        clay.tube("Tail2", [e + d * .16, e + d * .50 * q, e + d * 1.22 * q], [(.17, .09), (.24, .09), (.04, .03)], np.cross(d, (.3, .5, .8)), [STEEL, SILVER], n=4)
    for i, a in enumerate(np.arange(6) * math.pi / 3):      # small stars of light and sickles that circle round it
        d, t, up = A((math.sin(a), math.cos(a), 0)), A((math.cos(a), -math.sin(a), 0)), A((0, 0, 1.0))
        c = e + d * 1.35
        if i % 2:
            clay.bar("SparksGlow", c - (t + up) * .11, c + (t + up) * .11, d, .155, .060, SHINE)       # a square that stands on its corner
        else:
            clay.tube("Sparks", [c - t * .46 + d * .12, c - t * .18 - d * .05, c + t * .18 - d * .05, c + t * .46 + d * .12], [(.03, .03), (.10, .045), (.10, .045), (.03, .03)], up, BONE, n=4)


def legs(clay):
    for tag, (h, k, w, (fx, fy)) in LEGS.items():
        s, front = 1 if tag[1] == "L" else -1, tag[0] == "F"
        clay.leg(tag, h, k, w, (fx, fy), (HIDE, HIDE, HIDE, LOW, (LOW, DEEP)), s=THICK, tuft=False)
        clay.paw("Shin" + tag, fx, fy, (-.34, 0, .34), .155, DEEP, BONE, None, wide=.52, long=1.10, high=1.10, hook=2.1)
        o = A(k) + (.04 * s, .30, .04) if front else A(w) + (0, .20, 0)      # a spur at the elbow or the heel
        W.spike(clay, "Shin" + tag, [o, o + (.10 * s, .40, .16), o + (.06 * s, .72, .54)], .150, (STEEL, BONE), (1, 0, 0))


def wings(clay):
    ragged = ((0, 1), (.26, .80), (.50, .97), (.74, .74), (1, 1))
    skins, out = W.skin_wing(clay, ROOT, ELBOW, WRIST, TIPS, INNER, EDGE, (SKY[1], SKY[2], SKY[3], SKY[4]), (TOP, HIDE, LOW), (STEEL, BONE), 1.10, ragged, last=((0, 1), (.5, .80), (1, 1)))
    W.spike(clay, "WingL", [WRIST, (3.02, -1.30, 6.68), (3.02, -1.72, 6.86), (3.00, -2.05, 6.90)], .22, (STEEL, SILVER, BONE), (1, 0, 0), None, True, 8)
    W.spike(clay, "WingL", F.curve([WRIST, (3.10, -.66, 6.80), (3.15, -.30, 7.45)], 3), .20, (STEEL, SILVER, BONE), (1, 0, 0), None, True)
    W.spike(clay, "WingL", [ELBOW, (1.95, .95, 5.10), (1.90, 1.25, 5.65)], .16, (STEEL, BONE), (1, 0, 0), None, True)
    for (a, c), main, fork in zip(skins, (((.18, .5), (.36, .30), (.44, .60), (.64, .36), (.86, .50)), ((.14, .5), (.32, .68), (.40, .36), (.60, .62), (.68, .40), (.88, .52)), ((.26, .5), (.44, .32), (.52, .62), (.82, .48))),
                                  (((.44, .60), (.56, .74), (.72, .72)), ((.60, .62), (.70, .78), (.76, .76)), ((.52, .62), (.62, .76), (.70, .74)))):
        for pts, w in ((main, .095), (fork, .060)):
            pts = [W.on_skin(a, c, t, u, out) for t, u in pts]
            W.bolt(clay, "WingLGlow", [p for p, _ in pts], pts[1][1], w, .075, SHINE)


def sculpt(b, clay):
    head(b, clay)
    W.spine(clay, "Neck", [A((0, -1.30, 2.86)), *NECK], [.94, *np.linspace(.92, .70, 6)], HIDE, DEEP, SILVER, -1, 1.0, None, 0, STEEL)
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
    i = 1                                                   # behind the frill, where one sees it
    p, d = NECK[i] * .4 + NECK[i + 1] * .6, X.unit(NECK[i + 1] - NECK[i])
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
