"""ZeusEagle, version B "all blocks": the eagle that carries the bolt. It hangs upright over its cloud with raised wings, a white ruff of long lances over a night-blue body,
a deep golden beak, a bony white brow, hackles that stand up behind the laurel, and both feet forward round the thunderbolt. The cloud is laid from blocks too.
Finely cut are only its things: the laurel, the aegis with its stone and golden scales, the rings on its shanks, the bolt with its lilies of light.
    python tools/art/turn.py tools/art/beasts_form/B/ZeusEagle.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _birds as W  # noqa: E402
import _blocks as K  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE = "ZeusEagle", "round", 1.0, 1.0, 4.1
RISE, FACE = .16, 5.2
CLOSE = [("TalonL", 4.4, 12, 40), ("Body", 5.6, 10, 150), ("Body", 5.0, 4, 14), ("WingL", 7.4, 8, 10), ("Cloud", 6.4, 10, 130)]
POSE = {"WingL": (0, -30, 0), "WingR": (0, 30, 0), "TalonL": (-26, 0, 0), "TalonR": (-26, 0, 0), "Head": (10, 0, 24), "Tail": (12, 0, 0), "Jaw": (-10, 0, 0)}
SHADE = .75
BLUE = K.fur((96, 142, 255), (48, 84, 212), (34, 54, 158), (22, 30, 92))
SNOW = K.fur((240, 244, 252), (212, 222, 244), (168, 184, 228), (112, 130, 192))
STORM, SKY, NIGHT = BLUE(), BLUE(.45), BLUE(-.50)
WHITE, MIST, DUSK = SNOW(.35), SNOW(), SNOW(-.55)
ICE = ((190, 214, 255), (150, 184, 252), (104, 138, 226))
BRIGHT = ((255, 232, 122), (255, 208, 74), (232, 152, 42))
GILT = ((255, 212, 78), (250, 180, 46), (204, 122, 30))
AMBER = ((238, 164, 46), (214, 128, 34), (160, 86, 30))
IRON = ((92, 92, 150), (56, 54, 104), (32, 30, 66))
PIT = ((40, 28, 60), (30, 20, 48), (22, 14, 38))
TONGUE = ((250, 130, 130), (236, 98, 106), (184, 58, 80))
LIGHT = (255, 232, 96)
GLOW = (LIGHT,) * 3
STEEL = ((22, 32, 104), (44, 78, 190), (255, 214, 104))
CLOUD = ((252, 253, 255), (230, 238, 254), (134, 152, 214))
P, HEAD_K, TILT, HINGE, GAPE = A((0, -1.42, 5.74)), 1.50, 10, A((0, -.36, -.16)), 24
LOOK, EYES, LID = X.unit((.66, -.75, .06)), A((.45, -.46, .15)), (.37, .255, MIST[1])
PUFFS = ((0, .75, 1.45, .98), (.98, .50, 1.22, .76), (-.98, .70, 1.15, .82), (.62, 1.70, 1.32, .78), (-.58, 1.82, 1.42, .72), (1.72, .95, 1.02, .52), (-1.78, 1.05, .98, .56), (.10, -.12, 1.02, .58), (1.30, 1.65, 1.02, .46), (-1.32, .10, .88, .46))
SHOULDER, LIFT, PITCH, BACK = (.95, .05, 4.70), 58, 74, 6
GRIP = A((0, -2.05, 2.05))


def prepare(b, clay):
    W.start(b, clay, sys.modules[__name__], keep=("Bolt", "BoltGlow"))


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    # a long flat skull in one piece, a cheek on each side
    K.skull(f, MIST, rows=[(.62, -.24, .32, .32, .26, .11), (.34, -.38, .49, .47, .37, .15), (-.08, -.38, .53, .50, .39, .15), (-.40, -.31, .47, .42, .31, .13), (-.58, -.20, .40, .30, .24, .09)])
    K.cheeks(f, MIST, "beak")
    # the beak in one piece: short, as high as the face at its root, and only its tip bends down into a hook of iron
    W.bill(f, ((-.42, .15, .33, .29), (-.70, .165, .315, .265), (-.98, .115, .245, .205), (-1.20, .0, .165, .145), (-1.32, -.20, .105, .095), (-1.28, -.44, .035, .035)), (BRIGHT, GILT, GILT, IRON, IRON), hole=(A((.272, -.66, .26)), PIT))
    W.mouth(j, ((-.20, -.42, -.17, .28, .27, .08), (-.56, -.38, -.18, .22, .21, .06), (-.86, -.31, -.18, .14, .135, .04), (-1.04, -.26, -.19, .06, .06, .02)), AMBER, PIT, TONGUE)
    # the eyes under one heavy white brow that runs back to the temple
    W.eye(f, sys.modules[__name__], MIST, IRON, PIT, -14, 1.16)
    K.brow(f, WHITE, ((.05, -.74, .42), (.30, -.66, .47), (.62, -.32, .53), (.84, .16, .54)), .17, .11)
    # hackles: they stand up behind the laurel, white with blue ends
    for x, y, long, rise in ((0, .36, 1.62, .62), (.25, .34, 1.45, .44), (.46, .30, 1.15, .16)):
        W.plume(f, A((x, y, .40 - x * .30)), (x * 1.1, 1, rise), long, .25, (MIST, WHITE, ICE), up=(x * 1.4, -.5, 1), bend=.10)


def body(b, clay):
    # the trunk hangs from the wings: from the flat rump it bends up into a deep breast; the neck is white like the ruff
    snow = (WHITE, MIST, MIST, MIST, MIST, MIST)
    W.trunk(clay, ((1.36, 2.84, .74, .58, .30, 166), (.86, 3.00, .98, .80, .32, 156), (.40, 3.28, 1.14, .96, .34, 143), (-.02, 3.68, 1.22, 1.02, .34, 129), (-.34, 4.18, 1.18, .98, .34, 114),
                   (-.60, 4.72, .96, .86, .32, 108, snow), (-.86, 5.20, .74, .70, .30, 114, snow), (-1.10, 5.52, .58, .54, .22, 122, snow)), (SKY, STORM, STORM, STORM, STORM, NIGHT))
    clay.tube("Body", [(.50, -.62, 4.40), (.56, -.80, 3.92), (.52, -.72, 3.40), (.42, -.40, 3.02)], [(.20, .14), (.46, .30), (.44, .30), (.20, .14)], (.35, -1, 0), STORM, twin=True)      # the breast muscles
    clay.tube("Body", [(0, -.50, 5.00), (0, -.80, 5.45), (0, -.92, 5.90)], [(.68, .66), (.66, .62), (.58, .52)], (0, -1, .4), MIST)       # the neck goes up into the skull
    clay.tube("Body", [(.62, .10, 4.86), (.92, .06, 4.50), (.94, .10, 4.02), (.80, .20, 3.60)], [(.20, .14), (.44, .30), (.42, .28), (.20, .14)], (1, 0, 0), STORM, twin=True)            # the shoulders, on which the wings turn
    # the back in three broad rows
    for y, z, rx, rz, way, count, step, long in ((.92, 3.00, 1.00, .84, (0, .86, -.50), 6, 38, 1.15), (.38, 3.44, 1.18, 1.02, (0, .70, -.71), 7, 36, 1.20), (-.10, 4.02, 1.22, 1.05, (0, .50, -.86), 6, 38, 1.20)):
        W.row(clay, "Body", (0, y, z), rx, rz, W.half(count, step), long, (STORM, STORM, SKY), way)
    W.breast(clay, ((3.02, 3, .62), (3.56, 4, .60)), 1.0, ((STORM, SKY),), y0=-.2)
    # the ruff: three rounds of broad white lances. In front the lowest round leaves the aegis free
    W.ruff(clay, (0, -.44, 4.80), 1.20, 1.06, [g for g in W.half(10, 36) if abs(g) > 60], 1.40, .42, (MIST, MIST, WHITE), lean=12, flare=(.34, .22, .0))
    W.ruff(clay, (0, -.70, 5.20), 1.04, 1.00, W.half(10, 36, .5), 1.20, .37, (MIST, WHITE, WHITE), lean=12, flare=(.34, .22, .0))
    W.ruff(clay, (0, -.90, 5.74), .86, .88, W.half(9, 40, .5), 1.10, .36, (MIST, WHITE, WHITE), lean=20, flare=(.34, .24, .0))
    W.fan(clay, lambda H: H.fan((0, 1.40, 2.92), (0, 1, -.55), 3.1, 7, W.ONE, 86, up=(0, .55, 1), cover=W.ONE, bend=.05, point=.24), (STORM, STORM, WHITE), (STORM, SKY))


def legs(b, clay):
    for s, tag in ((1, "L"), (-1, "R")):
        L, hip, knee, heel = "Talon" + tag, A((.66 * s, .05, 3.05)), A((.92 * s, -.82, 2.62)), A((.95 * s, -1.05, 2.08))
        foot = A((.95 * s, GRIP[1] + .55, GRIP[2] + .10))
        W.thigh(clay, L, s, hip, knee, (.62, .50), STORM, ((.48, .56, .78, (STORM, SKY)),))
        W.shank(clay, L, s, (knee + (0, .04, .08), heel, foot), .22, GILT)
        clay.tube(L, [foot + (0, .24, .02), foot + (0, .04, .06), foot + (0, -.20, .06)], [(.24, .18), (.40, .25), (.42, .20)], (0, 0, 1), GILT)
        # three toes over the bolt, each in one piece, with a claw that hooks in under it; the fourth holds from behind
        for x in (-.28, 0, .28):
            r = foot + (x, -.10, .04)
            c = [r, r + (x * .35, -.42, .26), r + (x * .45, -.76, .04), r + (x * .40, -.82, -.34)]
            clay.tube(L, [c[0], c[1], (c[1] + c[2]) / 2 + (0, -.05, .04), c[2], c[3]], [(.13, .13), (.142, .145), (.135, .135), (.135, .14), (.115, .115)], (1, 0, 0), GILT)
            clay.lock(L, [c[3] + (0, .0, .10), c[3] + (0, .06, -.18), c[3] + (0, .36, -.38)], (0, -1, -.3), .105, .095, (IRON,), slim=(1, .66))
        r = foot + (0, .05, -.18)
        clay.tube(L, [r + (0, .04, .10), r + (0, -.16, -.28), r + (0, -.46, -.40)], [(.15, .14), (.14, .13), (.11, .11)], (1, 0, 0), GILT)
        clay.lock(L, [r + (0, -.40, -.38), r + (0, -.68, -.36)], (0, 0, -1), .095, .08, (IRON,), slim=(1,))


def wings(b, clay):
    w = W.wing(clay, lambda H: H.wing(SHOULDER, 6.9, W.ONE, W.ONE, fold=.42, lift=LIFT, pitch=PITCH, sweep_=BACK, size=1, lead=W.ONE, chord=1.22, seed=3),
               dict(flight=(STORM, STORM, WHITE), over=(STORM,), lead=(WHITE,), under=(STORM,), front=(SKY,), arm=STORM), arm=.29, tall=(1.24, 1.14, 1.10, 1.05), n=(12, 9, 7, 9, 7))
    # among the flight feathers some burn: they are longer than the others and shine on both sides
    m = F.turn((0, 0, BACK))
    out, back, q = m @ A((1.0, 0, 0)), m @ A((0, 1.0, 0)), math.radians(LIFT)
    out = out * math.cos(q) + A((0, 0, 1)) * math.sin(q)
    face, q = np.cross(out, back), math.radians(PITCH)
    down, face = back * math.cos(q) - face * math.sin(q), face * math.cos(q) + back * math.sin(q)
    for a, r0, long in ((50, .55, 4.15), (66, .50, 3.95), (82, .45, 3.70), (99, .40, 3.35)):
        d = out * math.cos(math.radians(a)) + down * math.sin(math.radians(a))
        W.quill(clay, "WingLGlow", w["wrist"] + d * (r0 + .9), w["wrist"] + d * (r0 + long), face, .22, (GLOW,), .12, shape=(.36, .72, 1, .80, .22), twin=True)


def cloud(b, clay):
    """puffs of the clouds of the game: large soft blocks, on each large one a smaller"""
    for i, (x, y, z, r) in enumerate(PUFFS):
        t = (8, -14, 12, -6, 16, -10, 6, 10, -12, 14)[i]
        clay.add("Cloud", (x, y, z - .04 * r), (r * .92, r * .88, r * .62), (0, 0, t), CLOUD, bev=.27 * r)
        if r > .7:
            clay.add("Cloud", (x * 1.04, y + .05, z + .50 * r), (r * .62, r * .58, r * .32), (0, 0, t + 12), CLOUD, bev=.17 * r)
    for x, y, z, q in ((.05, .60, .72, .62), (.80, 1.10, .70, .42), (-.85, .85, .58, .46)):
        clay.add("CloudGlow", (x, y, z), (q, q, q * .6), (4, 6, 14), GLOW)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    legs(b, clay)
    wings(b, clay)
    cloud(b, clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .046)
    # the aegis: a plate of night-blue steel with a golden rim, a stone, a wing of golden scales on each side; it hangs on the breast under the ruff
    lean = .30                                              # it leans back as the breast does and touches it at its highest place
    y = min(clay.hit("Body", (x, -.2, z), (0, -1, 0))[1] - (3.9 - z) * lean for x in (-.3, 0, .3) for z in (3.1, 3.5, 3.9))
    out = X.unit((0, -1, -lean))
    at = lambda x, z, o=0: A((x, y - .08 + (3.9 - z) * lean - o + abs(x) * .22, z))                             # noqa: E731
    for s in (1, -1):
        for i in (2, 1, 0):
            p = A(((.62 + .25 * i) * s, 0, 4.02 - .10 * i))
            p[1] = min(clay.hit("Body", p + (0, -.2, e), (0, -1, 0))[1] for e in (0, -.30, -.60)) - .06 - .03 * (2 - i)
            put("Body", X.scale(p, out + A(((.30 + .25 * i) * s, 0, 0)), (.42 * s, 0, -1), .86 - .12 * i, .19, "gold", .07))
    put("Body", X.plate(at(0, 4.12, .05), out, (0, lean, -1), .56, 1.16, STEEL, .11, .22, rivets=True, ridge=False))
    set_, gem = X.jewel(at(0, 3.54, .16), out, .24, LIGHT, "gold", 8, long=1.25)
    put("Body", set_)
    put("BodyGlow", gem)
    # the laurel: a golden twig on each side from the brow to the nape, leaves in pairs that point forward
    d, m, l = X.tones("gold")
    for s in (1, -1):
        twig = [f.at(A((x * s, y_, z))) for x, y_, z in ((.07, -.60, .59), (.40, -.42, .65), (.62, -.04, .65), (.56, .34, .60), (.26, .62, .54))]
        for a, z in zip(twig, twig[1:]):
            put("Head", X.rings([X.square(q, X.unit(np.cross(z - a, (0, 0, 1))), A((0, 0, 1.0)), .055, .055, .018) for q in (a, z)], [m]))
        for t in np.linspace(.50, 3.70, 6):                 # they show their broad side to the outside, one points up, one down
            k = min(int(t), 3)
            p, way = twig[k] + (twig[k + 1] - twig[k]) * (t - k), X.unit(twig[k] - twig[k + 1])
            side = X.unit(np.cross(way, (0, 0, 1.0)))
            side = side if side @ (p - f.at((0, 0, .60))) > 0 else -side
            for e in (1, -1):
                put("Head", K.leaf(p + side * .05, side + A((0, 0, .45 - .25 * e)), way + A((0, 0, .75 * e)) + side * .30, .52, .15, .055, (d, m, l)))
    set_, gem = X.jewel(f.at((0, -.665, .60)), f.R @ A((0, -1, .45)), .105, LIGHT, "gold", 6)                      # a stone holds the two twigs together
    put("Head", set_)
    put("HeadGlow", gem)
    for s, tag in ((1, "L"), (-1, "R")):                    # two golden rings on each shank
        heel, foot = A((.95 * s, -1.05, 2.08)), A((.95 * s, GRIP[1] + .55, GRIP[2] + .10))
        for t in (.22, .56):
            o, e = heel * (1 - t) + foot * t, X.unit(foot - heel) * .055
            put("Talon" + tag, K.sleeve(o - e, o + e, (0, 0, 1), .235, .235, [d, m, l, m, d, d]))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
