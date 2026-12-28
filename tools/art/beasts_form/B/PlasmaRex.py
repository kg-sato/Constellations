"""PlasmaRex, version B "all blocks": a tyrant in mid stride. A skull as deep as a chest with a snarl of slanting folds, a jaw as heavy as the skull, a ball of plasma between them; hams and
calves of large turned blocks, three toes with hooked claws. Broad scales run back along the body, every second row dark like the stripes of a tiger; ribs with light between them; a sail of
stepped blades from the skull to the tip of the tail, yellow at the root and crimson at the edge. Finely cut are only the irons it broke: collar with thorns, shackles, chains, bands on the horns.
    python tools/art/turn.py tools/art/beasts_form/B/PlasmaRex.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _heavy as H  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "PlasmaRex", "slit", 1.0, 1.0, 4.6, .08
FACE = 5.6
CLOSE = [("ShinL", 5.0, 10, 50), ("Body", 6.6, 6, 90), ("Body", 6.4, 20, 150), ("ArmL", 3.6, 4, 40), ("Tail2", 4.6, 12, 100)]
POSE = {"LegL": (26, 0, 0), "ShinL": (-20, 0, 0), "LegR": (-26, 0, 0), "ShinR": (14, 0, 0), "Neck": (8, 0, 12), "Head": (8, 0, 14), "Jaw": (-14, 0, 0), "ArmL": (-24, 0, 0), "ArmR": (-24, 0, 0),
        "Tail": (0, 0, 16), "Tail2": (0, 0, 18)}
SHADE = .75
SKIN = K.fur((252, 112, 68), (212, 50, 44), (126, 22, 40), (66, 14, 30))
TOP, HIDE, LOW, NIGHT, STRIPE = SKIN(.44), SKIN(), SKIN(-.42), SKIN(-.90), SKIN(-.72)
SAND = ((255, 210, 128), (244, 184, 98), (190, 116, 62))
HORN = [H.three(c) for c in ((66, 26, 40), (92, 38, 48), (134, 68, 64), (188, 122, 98), (236, 194, 156))]
BONE = ((255, 250, 234), (246, 234, 210), (196, 174, 152))
GUM = ((150, 30, 54), (118, 20, 44), (80, 12, 32))
PIT = ((38, 8, 22), (28, 6, 18), (20, 4, 14))
FLAME = [H.three(c, .14, -.18) for c in ((255, 208, 74), (255, 150, 44), (234, 74, 38), (150, 24, 46))]
LIGHT, GOLD = (255, 240, 120), (255, 200, 62)
SHINE, METAL = (LIGHT,) * 3, ((196, 122, 32), GOLD, (255, 232, 138))
P, HEAD_K, TILT, HINGE, GAPE = A((0, -2.75, 7.05)), 1.72, 6, A((0, -.24, -.20)), 34
SIGHT, EYES = X.unit((.57, -.81, .10)), A((.455, -.77, .27))
LEGS = {"L": ((.86, .45, 4.0), (1.22, -.75, 2.75), (1.20, .30, 1.45), (1.24, -.45)), "R": ((-.86, .45, 4.0), (-1.22, -.05, 2.60), (-1.20, 1.45, 1.55), (-1.24, .95))}
BACK = F.curve([(0, 2.0, 4.15), (0, 1.1, 4.25), (0, .3, 4.32), (0, -.6, 4.55), (0, -1.4, 4.95), (0, -1.9, 5.45)], 7)
ROUND = [(.66, .70, .62), (.88, .84, .80), (.98, .86, .98), (1.04, .84, 1.12), (1.06, .80, 1.14), (1.0, .78, 1.02), (.88, .76, .86), (.76, .72, .74)]      # to the side, up, down
NECK, THICK = F.curve([(0, -1.35, 5.05), (0, -1.95, 5.65), (0, -2.25, 6.30), (0, -2.65, 6.90)], 5), [.92, .88, .82, .77, .74, .72]
TAIL, THIN = F.curve([(0, 1.6, 4.18), (.12, 2.9, 4.02), (.50, 4.1, 3.92), (1.10, 5.1, 4.20), (1.55, 5.75, 4.90)], 10), np.linspace(.70, .15, 11)
GREAT = F.curve([(.48, .06, .56), (.80, .34, .98), (.86, .92, 1.26), (.70, 1.35, 1.62)], 6)
# the blades of the sail: place on the line, height (as the carved ones)
SAIL = {"Neck": [(.86, .85), (.60, 1.25), (.28, 2.05)], "Body": [(.845, 1.25), (.68, 2.85), (.52, 1.40), (.36, 2.25), (.20, 1.10), (.05, 1.65)],
        "Tail": [(.16, .90), (.34, 1.30), (.52, .75), (.70, 1.10), (.88, .62)], "Tail2": [(.12, .95), (.38, .55), (.62, .80)]}


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith("Lid"):
            empty(p)
    R = K.turn((TILT, 0, 0))
    b.head = Frame(clay, "Head", P, R=R, k=HEAD_K)
    J = K.turn((TILT + GAPE, 0, 0))
    b.jaw = Frame(clay, "Jaw", b.head.at(HINGE) - J @ HINGE * HEAD_K, R=J, k=HEAD_K)
    K.eye_place(b, b.head.at(EYES), R @ SIGHT, .44, .24, LOW[1])


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    H.tyrant(clay, f, j, EYES, SIGHT, (TOP, HIDE, LOW, NIGHT), GUM, PIT, SHINE)
    # ---- horns: a great pair with rings of growth, a pair on the cheeks, one over each nostril and each brow, three pairs under the jaw
    H.horn(f, GREAT, (0, -.4, 1), .205, [HORN[i] for i in (0, 1, 1, 2, 3, 4)], slim=(1, .92, .80, .64, .44, .24))
    for i in (0, 2, 3, 4):
        a, z = GREAT[i], GREAT[i] + (GREAT[i + 1] - GREAT[i]) * .18
        f.bar(a, z, (0, -.4, 1), .235 * (1 - .13 * i), .235 * (1 - .13 * i), LOW if i == 0 else HORN[0], twin=True, bev=.022 if i == 0 else 0)
    H.horn(f, ((.62, .14, .12), (1.02, .46, .16), (1.16, .98, .42)), (0, 0, 1), .165, (HORN[1], HORN[3]), slim=(1, .60))
    H.horn(f, ((1.09, .72, .29), (1.16, .98, .42), (1.17, 1.16, .56)), (0, 0, 1), .070, (HORN[4],), slim=(1, .6))
    H.horn(f, ((.17, -1.46, .36), (.20, -1.36, .64), (.19, -1.14, .84)), (1, 0, 0), .095, (HORN[1], HORN[4]), slim=(1, .55))
    H.horn(f, ((.42, -.56, .70), (.49, -.44, .92), (.49, -.18, 1.06)), (1, 0, 0), .090, (HORN[1], HORN[4]), slim=(1, .55))
    for q, r in ((((.33, -.62, -.46), (.42, -.52, -.76), (.44, -.24, -1.00)), .110), (((.26, -1.05, -.46), (.32, -1.00, -.72), (.32, -.78, -.94)), .095), (((.13, -1.44, -.48), (.15, -1.42, -.72), (.14, -1.24, -.90)), .080)):
        H.horn(j, q, (1, 0, 0), r, (HORN[1], HORN[4]), slim=(1, .55))
    # ---- teeth: a fang of three pieces in front, behind it long and short ones by turns
    H.horn(f, ((.235, -1.64, -.06), (.245, -1.69, -.36), (.240, -1.65, -.56)), (0, -1, 0), .085, (BONE,), "HeadFace", slim=(1, .52))
    f.add((.085, -1.755, -.10), (.048, .032, .085), tone=BONE, twin=True, part="HeadFace", bev=0)
    for i in range(6):
        x, y, z = .335 + .018 * i, -1.44 + .165 * i, -.15 - .018 * i
        if i % 2:
            H.horn(f, ((x, y, z), (x + .01, y - .02, z - .20), (x, y + .01, z - .32)), (0, -1, 0), .058, (BONE,), "HeadFace", slim=(1, .5))
        else:
            f.add((x, y, z - .07), (.032, .050, .095), (0, 0, -6), BONE, twin=True, part="HeadFace", bev=0)
    H.horn(j, ((.165, -1.56, -.32), (.175, -1.61, -.04), (.170, -1.56, .16)), (0, -1, 0), .075, (BONE,), "JawFace", slim=(1, .5))
    for i in range(5):
        j.add((.270 + .020 * i, -1.30 + .18 * i, -.235), (.032, .052, .115 - .010 * i - .03 * (i % 2)), (0, 0, -6), BONE, twin=True, part="JawFace", bev=0)
    # ---- the plasma it is about to spit: a ball of turned cubes, three sparks that whirl round it
    o = A(b.emit["Mouth"], float)
    for rot, h in (((0, 0, 0), .27), ((45, 0, 45), .27), ((0, 45, 20), .27)):
        clay.add("Plasma", o, (h,) * 3, rot, SHINE, bev=0)
    for i in range(3):
        q = i * 2 * math.pi / 3
        clay.add("Plasma", o + (math.sin(q) * .60, math.cos(q) * .60, .16 * (i - 1)), (.055, .16, .055), (0, 45, 90 - math.degrees(q)), SHINE, bev=0)


def neck_tail(clay):
    for i, (n, m, d, u, x, r) in enumerate(H.tube(clay, "Neck", NECK, THICK, (HIDE, LOW), ridge=-1, bev=.07)):
        t = X.unit(d - u * .22)                             # shields down the throat, scales on the sides
        clay.add(n, m - u * r * .98 + d * .04, (r * .66, .32, .11), tone=SAND, bev=.04, R=np.stack([A((1.0, 0, 0)), t, np.cross((1.0, 0, 0), t)], 1))
        for g, w in ((44, .25), (86, .27)):
            o = X.unit(A((math.sin(math.radians(g)), 0, 0)) + u * math.cos(math.radians(g)))
            clay.hair(n, m + A((o[0] * r * .97, 0, 0)) + u * (o @ u) * r * .97 + d * .26, o, -d, w * 1.75, .56, (STRIPE if i % 2 else TOP) if g < 60 else (LOW if i % 2 else HIDE), 11, .055)
    names = ["Tail"] * 6 + ["Tail2"] * 4
    for i, (n, m, d, u, x, r) in enumerate(H.tube(clay, names, TAIL, THIN, (HIDE, LOW), bev=.06)):
        clay.bar(n, A(TAIL[i]), A(TAIL[i + 1]), u, r * .60, r * .17, SAND, cut=(.03, .95), lift=-r * .98)
        if i < 8:
            for s in (1, -1):
                for g, tone in ((38, STRIPE if i % 2 else TOP), (84, LOW if i % 2 else HIDE))[:2 if i < 6 else 1]:
                    o = X.unit(x * s * math.sin(math.radians(g)) + u * math.cos(math.radians(g)))
                    clay.hair(n, m + o * r * .97 - d * .26, o, d, r * .84, .60, tone, 10, .05, twin=False)


def sail(clay):
    for part, line, thick, back in (("Neck", NECK, THICK, -1), ("Body", BACK, [q[1] for q in ROUND], -1), ("Tail", TAIL[:7], THIN[:7], 1), ("Tail2", TAIL[6:], THIN[6:], 1)):
        n = len(line) - 1
        at = lambda u: A([np.interp(np.clip(u, 0, 1) * n, range(n + 1), [q[k] for q in line]) for k in range(3)])         # noqa: E731, B023
        for u, long in SAIL[part]:
            t = X.unit(at(u + .05) - at(u - .05)) * back
            up = np.cross(X.unit(np.cross(t, (0, 0, 1.0))), t)
            p = at(u) + up * np.interp(u * n, range(n + 1), thick) * .90
            H.blade(clay, part + "Sail", part + "SailGlow", p, up, t, long, FLAME, SHINE, thick={"Neck": .125, "Body": .075}.get(part, .085),      # neck and body overlap: no two faces in one plane
                    step=long > .9)
            if part == "Body" and .2 < u < .8:              # the low row on each side
                s = np.cross(up, t)
                o = X.unit(up * math.cos(.66) + s * math.sin(.66))
                q = at(u + .08) + A((o[0] * 1.02, 0, 0)) + up * (o @ up) * .80
                clay.lock("BodySail", [q - o * .12, q + o * .34 + t * .06, q + o * .60 + t * .26], s, .19, .075, FLAME[1:], slim=(1, .55), twin=True)
    e, way = A(TAIL[-1]), X.unit(A(TAIL[-1]) - A(TAIL[-2]))
    up = np.cross((1.0, 0, 0), way)
    for v, w, long in ((way, up, 1.45), (way * .5 + up * .8, way, .85), (way * .5 - up * .8, way, .75)):       # three at the end of the tail
        H.blade(clay, "Tail2Sail", "Tail2SailGlow", e - way * .15, v, w, long, FLAME, SHINE, step=False)


def body(clay):
    two = lambda c, h, rot=(0, 0, 0), tone=HIDE, **k: clay.add("Body", c, h, rot, tone, twin=True, **k)          # noqa: E731
    hoops = H.barrel(clay, BACK, ROUND, (NIGHT, NIGHT, HIDE, HIDE, LOW, LOW), .36, under=(0, 1, 2))
    for i in (0, 2, 4, 6):                                  # what lies under the scales
        a, z = hoops[i], hoops[min(i + 2, 7)]
        clay.bar("Body", a[0], z[0], a[2], (a[3] + z[3]) * .42, (a[4] + z[4]) * .30, NIGHT, cut=(-.08, 1.08))
        clay.bar("Body", a[0], z[0], a[2], (a[3] + z[3]) * .28, (a[4] + z[4]) * .43, NIGHT, cut=(-.08, 1.08))
    # broad scales that point to the tail, every second row a stripe
    for i, (c, d, u, w, h) in enumerate(hoops):
        dark = i % 2 == 1
        clay.shingle("Body", c + d * .20, w * 1.01, h * 1.01, range(-45, 46, 30), .78, (STRIPE, STRIPE) if dark else (TOP, HIDE), way=-d, lift=6, thick=.055, tip=.76)
        if i not in (4, 5):
            clay.shingle("Body", c + d * .18, w * 1.01, h * 1.01, (75, 105), .74, (STRIPE, LOW) if dark else (HIDE, HIDE), way=-d, lift=6, thick=.055, tip=.76)
            clay.shingle("Body", c + d * .18, w * 1.01, h * 1.01, (-105, -75), .74, (STRIPE, LOW) if dark else (HIDE, HIDE), way=-d, lift=6, thick=.055, tip=.76)
    # shields from the breast to the belly, the front one over the next
    for i, (c, d, u, w, h) in enumerate(hoops):
        t = X.unit(d - u * .16)
        clay.add("Body", c - u * (h + .01), (w * (.60 if i > 1 else .50), .36, .12), tone=SAND, bev=.04, R=np.stack([A((1.0, 0, 0)), t, np.cross((1.0, 0, 0), t)], 1))
    # breast muscles, shoulder, croup, and the ribs with light between them
    two((.50, -1.86, 4.86), (.36, .28, .46), (-24, 0, 18), bev=.09)
    two((.74, -1.36, 5.02), (.32, .52, .30), (-30, 30, 0), TOP, bev=.08)
    two((.58, 1.72, 4.36), (.30, .52, .34), (-4, 20, -8), HIDE, bev=.08)
    for i in range(4):
        y = -1.16 + .30 * i
        p = [(.86, y - .06, 5.00 - .10 * i), (1.10, y, 4.48 - .06 * i), (.98, y + .16, 3.86 + .02 * i)]
        clay.lock("Body", p, (1, 0, 0), .095, .13, (TOP, HIDE), slim=(1, .86), twin=True)
        if i < 3:
            q = [A(v) + (-.045, .15, -.04) for v in p]
            clay.lock("BodyGlow", [q[0] * .8 + q[1] * .2, q[1], q[2] * .8 + q[1] * .2], (1, 0, 0), .070, .10, (SHINE,), slim=(1, .8), twin=True)


def legs(clay):
    H.arm(clay, "ArmL", (.86, -1.42, 4.60), (1.10, -1.33, 3.94), (.98, -2.06, 3.86), .36, (TOP, HIDE, LOW), BONE)
    for tag, (h, k, w, f) in LEGS.items():
        H.strider(clay, tag, h, k, w, f, (.70, 1.02), (TOP, HIDE, LOW, NIGHT), BONE, long=1.42, toe=.23, shield=SAND)
        s, h, k, w = 1 if tag == "L" else -1, A(h), A(k), A(w)
        n = X.unit(np.cross((1.0, 0, 0), k - h))
        n = n if n[1] > 0 else -n                           # to the back of the thigh
        for i in range(4):                                  # its stripes run across it, broad behind and pointed in front
            p = h * (1.0 - .21 * i) + k * .21 * i + (.70 * s, 0, .16)
            clay.lock("Leg" + tag, [p + n * (.84 - .13 * i) + (-.12 * s, 0, 0), p + n * .26, p - n * (.26 - .04 * i) + (.02 * s, 0, 0)], (s, 0, 0), .115, .075, (STRIPE,), slim=(1, .55))
        clay.horn("Shin" + tag, [w + (0, .16, .08), w + (0, .52, .18), w + (0, .82, .42), w + (0, .94, .68)], (1, 0, 0), .19, (HORN[1], HORN[2], HORN[4]), slim=(1, .70, .38))


def sculpt(b, clay):
    head(b, clay)
    neck_tail(clay)
    body(clay)
    legs(clay)
    sail(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    X.LEAN[0] = 3
    K.spark(b, f.at(EYES), f.R @ SIGHT, .040)
    # ---- two bands of gold on each great horn, a stone of light on the outer side
    for i, w in ((1, .205 * .92), (3, .205 * .64)):
        a, z = f.at(GREAT[i] * .72 + GREAT[i + 1] * .28), f.at(GREAT[i] * .36 + GREAT[i + 1] * .64)
        q = K.sleeve(a, z, f.R @ A((0, -.4, 1)), w * HEAD_K, w * HEAD_K, METAL, ((0, -.04), (.14, .08), (.86, .08), (1, -.04)))
        put("Head", q, X.mirror(q))
        d = X.unit(z - a)
        o = X.unit(A((.9, -.5, .1)) - d * (A((.9, -.5, .1)) @ d))
        for s in (1, -1):
            k = A((s, 1, 1))
            put("HeadGlow", K.stone(((a + z) / 2 + o * (w * HEAD_K + .13)) * k, o * k, .10, LIGHT, (LIGHT,) * 3, 6))
    # ---- the collar of iron with rims of gold and thorns, a plate with a stone on its throat
    (gd, gm, gl), (d, m, l) = X.tones("gold"), X.tones("iron")
    a, z = A(NECK[1]) * .85 + A(NECK[2]) * .15, A(NECK[1]) * .10 + A(NECK[2]) * .90
    way = X.unit(z - a)
    front = np.cross((1.0, 0, 0), way)
    front = front if front[1] < 0 else -front
    wide, deep = .90, .94
    put("Neck", K.sleeve(a, z, front, wide, deep, (gd, gl, gm, m, gm, gl, gd, d), ((0, -.16), (0, .07), (.12, .15), (.26, .07), (.74, .07), (.88, .15), (1, .07), (1, -.16))))
    c = (a + z) / 2
    for s in (1, -1):
        for k, o in ((-.52, (s, 0, 0)), (.05, (s, 0, 0)), (.56, (s, 0, 0)), (1.0, (s * .7, 0, 0))):
            o = X.unit(A(o, float) + front * (.10 if k < 1 else .75))
            p = c + A((s * (wide + .04), 0, 0)) + front * k * deep * .9 if k < 1 else c + A((s * wide * .84, 0, 0)) + front * deep * .84
            x = X.unit(np.cross(way, o))
            put("Neck", X.rings([X.ring_of(6, p + o * h, x, np.cross(o, x), r) for h, r in ((-.06, .15), (.08, .15), (.50, .016))], [m, l]))
    put("Neck", X.plate(c + front * (deep + .16) + way * .34, front, -way, .34, .86, METAL, .09, .26, ridge=False))
    put("NeckGlow", K.stone(c + front * (deep + .27) - way * .06, front, .19, LIGHT, (LIGHT,) * 3))
    # ---- shackles on both ankles, torn chains on them
    for tag, s, n in (("L", 1, 4), ("R", -1, 3)):
        w, g = A(LEGS[tag][2]), A((*LEGS[tag][3], 0))
        o = w * .60 + (g + (0, .10, .40)) * .40
        way = X.unit(w - g - (0, .10, .40))
        put("Shin" + tag, X.shackle(o, way, .47, .40, "iron"))
        p = o + (s * .62, .05, 0)
        put("Shin" + tag, X.chain([p, p + (.20 * s, .08, -.26), p + (.26 * s, .30, -.56), p + (.30 * s, .74, -.74)][:n], .36, .24, .055, "iron", (1, 0, 0)))
    X.LEAN[0] = 0


if __name__ == "__main__":
    K.main(sys.modules[__name__])
