"""PlasmaRex, version B "all blocks": a tyrant in mid stride. A skull as deep as a chest in one closed piece, one heavy brow a side, a jaw as heavy as the skull, a ball of plasma between them;
hams, calves and three toes with hooked claws, each one closed piece. Dark bands like the stripes of a tiger run round back and tail, light between the ribs; a sail of bent blades from the
skull to the tip of the tail, yellow at the root and crimson at the edge. Finely cut are only the irons it broke: collar with thorns, shackles, chains, bands on the horns.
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
LONG = .925                                                 # of its snout: with nostrils and teeth it just fills the box of the carved twin
P, HEAD_K, TILT, HINGE, GAPE = A((0, -2.75, 7.05)), 1.72, 6, A((0, -.24, -.20)), 34
SIGHT, EYES = X.unit((.57, -.81, .10)), A((.455, -.77, .27))
LEGS = {"L": ((.86, .45, 4.0), (1.22, -.75, 2.75), (1.20, .30, 1.45), (1.24, -.45)), "R": ((-.86, .45, 4.0), (-1.22, -.05, 2.60), (-1.20, 1.45, 1.55), (-1.24, .95))}
BACK = F.curve([(0, 2.0, 4.15), (0, 1.1, 4.25), (0, .3, 4.32), (0, -.6, 4.55), (0, -1.4, 4.95), (0, -1.9, 5.45)], 7)
ROUND = [(.66, .70, .62), (.88, .84, .80), (.98, .86, .98), (1.04, .84, 1.12), (1.06, .80, 1.14), (1.0, .78, 1.02), (.88, .76, .86), (.76, .72, .74)]      # to the side, up, down
NECK, THICK = F.curve([(0, -1.35, 5.05), (0, -1.95, 5.65), (0, -2.25, 6.30), (0, -2.65, 6.90)], 5), [.92, .88, .82, .77, .74, .72]
TAIL, THIN = F.curve([(0, 1.6, 4.18), (.12, 2.9, 4.02), (.50, 4.1, 3.92), (1.10, 5.1, 4.20), (1.55, 5.75, 4.90)], 10), np.linspace(.70, .15, 11)
GREAT = F.curve([(.36, .02, .38), (.80, .34, .98), (.86, .92, 1.26), (.70, 1.35, 1.62)], 6)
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
    H.tyrant(clay, f, j, EYES, SIGHT, (TOP, HIDE, NIGHT), GUM, PIT, SHINE, long=LONG)
    # ---- horns: a great pair, a pair on the cheeks, one over each nostril and each brow, three pairs under the jaw; every one a single piece
    H.horn(f, GREAT, (0, -.4, 1), .215, [HORN[i] for i in (0, 1, 1, 2, 3, 4)], slim=(1, .94, .84, .70, .52, .32, .06))
    H.horn(f, ((.60, .14, .10), (.90, .34, .15), (1.08, .66, .27), (1.17, 1.16, .56)), (0, 0, 1), .165, (HORN[1], HORN[2], HORN[4]), slim=(1, .86, .56, .08))
    H.horn(f, ((.15, -1.40, .37), (.19, -1.33, .59), (.20, -1.05, .87)), (1, 0, 0), .095, (HORN[1], HORN[4]), slim=(1, .74, .10))
    H.horn(f, ((.40, -.54, .66), (.48, -.44, .90), (.49, -.14, 1.08)), (1, 0, 0), .095, (HORN[1], HORN[4]), slim=(1, .74, .10))
    for q, r in ((((.33, -.62, -.50), (.42, -.52, -.78), (.44, -.20, -1.02)), .110), (((.26, -1.05, -.50), (.32, -1.00, -.74), (.32, -.74, -.96)), .095), (((.13, -1.34, -.52), (.15, -1.32, -.74), (.14, -1.10, -.92)), .080)):
        H.horn(j, q, (1, 0, 0), r, (HORN[1], HORN[4]), slim=(1, .74, .10))
    # ---- teeth: a fang in front, behind it long and short ones by turns
    H.horn(f, ((.225, -1.64 * LONG, .01), (.240, -1.70 * LONG, -.30), (.235, -1.64 * LONG, -.58)), (0, -1, 0), .090, (BONE,), "HeadFace", slim=(1, .78, .10), n=4)
    H.horn(f, ((.080, -1.64 * LONG, -.03), (.082, -1.66 * LONG, -.24)), (0, -1, 0), .060, (BONE,), "HeadFace", slim=(1, .50), n=4)
    for i in range(6):
        x, y, z, long = .345 + .022 * i, (-1.44 + .165 * i) * LONG, -.105 - .022 * i, (.205, .365)[i % 2]
        H.horn(f, ((x, y, z), (x + .008, y - .01, z - long * .55), (x, y + .02, z - long)), (0, -1, 0), .062, (BONE,), "HeadFace", slim=(1, .76, .16), n=4)
    H.horn(j, ((.170, -1.52 * LONG, -.40), (.185, -1.59 * LONG, -.06), (.178, -1.52 * LONG, .18)), (0, -1, 0), .080, (BONE,), "JawFace", slim=(1, .78, .10), n=4)
    for i in range(5):
        x, y, long = .245 + .024 * i, (-1.32 + .18 * i) * LONG, (.17, .25)[i % 2]
        H.horn(j, ((x, y, -.33), (x + .004, y - .01, -.33 + long * .55), (x, y + .01, -.33 + long)), (0, -1, 0), .054, (BONE,), "JawFace", slim=(1, .76, .16), n=4)
    # ---- the plasma it is about to spit: a ball of turned cubes, three sparks that whirl round it
    o = A(b.emit["Mouth"], float)
    for rot, h in (((0, 0, 0), .27), ((45, 0, 45), .27), ((0, 45, 20), .27)):
        clay.add("Plasma", o, (h,) * 3, rot, SHINE, bev=0)
    for i in range(3):
        q = i * 2 * math.pi / 3
        clay.add("Plasma", o + (math.sin(q) * .60, math.cos(q) * .60, .16 * (i - 1)), (.055, .16, .055), (0, 45, 90 - math.degrees(q)), SHINE, bev=0)


def neck_tail(clay):
    """each part one closed piece: light along the ridge, sand below, a dark band on every second stretch of the tail"""
    calm, dark = H.round8(TOP, HIDE, SAND), H.round8(STRIPE, STRIPE, SAND)
    H.line(clay, [("Neck", 0, 5)], [A(NECK[0]) + (0, .20, -.20), *NECK[1:]], [q * 1.02 for q in THICK], [calm] * 5, up=(0, 1, 1))
    fine = [A(TAIL[i // 2]) if i % 2 == 0 else A(TAIL[i // 2]) * .42 + A(TAIL[i // 2 + 1]) * .58 for i in range(21)]
    H.line(clay, [("Tail", 0, 12), ("Tail2", 12, 20)], fine, [float(np.interp(i / 2, range(11), THIN)) for i in range(21)], [dark if i % 2 and i < 17 else calm for i in range(20)])


def sail(clay):
    for part, line, thick, back in (("Neck", NECK, THICK, -1), ("Body", BACK, [q[1] for q in ROUND], -1), ("Tail", TAIL[:7], THIN[:7], 1), ("Tail2", TAIL[6:], THIN[6:], 1)):
        n = len(line) - 1
        at = lambda u: A([np.interp(np.clip(u, 0, 1) * n, range(n + 1), [q[k] for q in line]) for k in range(3)])         # noqa: E731, B023
        for u, long in SAIL[part]:
            t = X.unit(at(u + .05) - at(u - .05)) * back
            up = np.cross(X.unit(np.cross(t, (0, 0, 1.0))), t)
            p = at(u) + up * np.interp(u * n, range(n + 1), thick) * .92
            H.blade(clay, part + "Sail", part + "SailGlow", p, up, t, long, FLAME, SHINE, wide=.23, thick=.14 if part == "Neck" else .095, step=long > 1.2)       # neck and body overlap: not in one plane
            if part == "Body" and .3 < u < .8:              # the low row on each side
                s = np.cross(up, t)
                o = X.unit(up * math.cos(.66) + s * math.sin(.66))
                q = at(u + .08) + A((o[0] * 1.02, 0, 0)) + up * (o @ up) * .84
                clay.lock("BodySail", [q - o * .12, q + o * .34 + t * .06, q + o * .62 + t * .30], s, .20, .08, FLAME[1:], slim=(1, .50), twin=True)
    e, way = A(TAIL[-1]), X.unit(A(TAIL[-1]) - A(TAIL[-2]))
    up = np.cross((1.0, 0, 0), way)
    for v, w, long in ((way, up, 1.45), (way * .5 + up * .8, way, .85), (way * .5 - up * .8, way, .75)):       # three at the end of the tail
        H.blade(clay, "Tail2Sail", "Tail2SailGlow", e - way * .15, v, w, long, FLAME, SHINE, step=False)


def body(clay):
    # one closed piece: dark bands over the back and the flanks, a belly of sand
    H.barrel(clay, BACK, ROUND, (TOP, TOP, HIDE, HIDE, HIDE, SAND), stripe=(STRIPE, STRIPE, STRIPE, STRIPE, HIDE, SAND), broad=.40)
    clay.tube("Body", [(.44, -2.02, 5.30), (.56, -1.98, 4.92), (.60, -1.76, 4.52), (.56, -1.36, 4.26)], [(.26, .10), (.40, .20), (.42, .20), (.28, .10)], (.35, -1, -.2), HIDE, twin=True)      # the breast
    # ribs with light between them
    for i in range(3):
        y = -1.02 + .30 * i
        p = [A(q) for q in ((.86, y - .06, 4.96 - .10 * i), (1.04, y, 4.50 - .06 * i), (.94, y + .16, 3.94 + .02 * i))]
        clay.tube("BodyGlow", p, [(.045, .06), (.085, .09), (.035, .05)], (1, 0, 0), SHINE, twin=True, n=4)


def legs(clay):
    H.arm(clay, "ArmL", (.86, -1.42, 4.60), (1.10, -1.33, 3.94), (.98, -2.06, 3.86), .36, (TOP, HIDE, LOW), BONE)
    for tag, (h, k, w, f) in LEGS.items():
        H.strider(clay, tag, h, k, w, f, (.70, 1.02), (TOP, HIDE, LOW, NIGHT), BONE, long=1.42, toe=.23, shield=SAND)
        s, h, k, w = 1 if tag == "L" else -1, A(h), A(k), A(w)
        n = X.unit(np.cross((1.0, 0, 0), k - h))
        n = n if n[1] > 0 else -n                           # to the back of the thigh
        for i in range(3):                                  # its stripes run across it, broad behind and pointed in front
            p = h * (.96 - .25 * i) + k * (.04 + .25 * i) + (.70 * s, 0, .12)
            clay.lock("Leg" + tag, [p + n * (.80 - .15 * i) + (-.16 * s, 0, 0), p + n * .30 + (.02 * s, 0, 0), p - n * (.24 - .04 * i) + (.03 * s, 0, 0)], (s, 0, 0), .150, .075, (STRIPE,), slim=(1, .30))
        clay.tube("Shin" + tag, [w + (0, .10, .06), w + (0, .52, .18), w + (0, .82, .42), w + (0, .98, .76)], [(.20, .20), (.17, .17), (.10, .10), (.02, .02)], (1, 0, 0), [HORN[1], HORN[2], HORN[4]])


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
        p = o + (s * .56, .05, 0)
        put("Shin" + tag, X.chain([p, p + (.13 * s, .10, -.26), p + (.16 * s, .32, -.56), p + (.16 * s, .76, -.74)][:n], .36, .24, .055, "iron", (1, 0, 0)))
    X.LEAN[0] = 0


if __name__ == "__main__":
    K.main(sys.modules[__name__])
