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
ONE = [(0, (255, 255, 255)), (1, (255, 255, 255))]
SHOULDER, LIFT, PITCH, BACK = (.95, .05, 4.70), 58, 74, 6
GRIP = A((0, -2.05, 2.05))


def prepare(b, clay):
    W.start(b, clay, sys.modules[__name__], keep=("Bolt", "BoltGlow"))


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    one = lambda c, h, rot=(0, 0, 0), tone=MIST, **k: f.add(c, h, rot, tone, twin=False, **k)                    # noqa: E731
    two = lambda c, h, rot=(0, 0, 0), tone=MIST, **k: f.add(c, h, rot, tone, twin=True, **k)                     # noqa: E731
    # masses: a long flat skull, the crown, the nape, the face before the eyes, temples, soft cheeks
    one((0, .08, .06), (.45, .48, .38))
    one((0, .04, .47), (.36, .46, .07), (-3, 0, 0), WHITE)
    one((0, .54, .08), (.35, .22, .36), (-12, 0, 0), DUSK)
    one((0, -.40, .10), (.30, .22, .32), (0, 0, 0), WHITE)
    two((.44, .18, .14), (.12, .32, .28), (0, 0, 5))
    two((.36, -.16, -.24), (.17, .26, .13), (-8, 0, 14), DUSK, bev=.05)
    # the beak: short, and so deep at its root that it is as high as the face. Wax skin, blade, and only its tip bends down into a hook of iron
    W.beak(f, ((-.40, .06, .30, .42), (-.70, .08, .27, .37), (-.98, .04, .21, .28), (-1.20, -.03, .150, .19)), (BRIGHT, GILT, GILT), BRIGHT, AMBER, (A((.262, -.66, .24)), PIT), crest=(.42, .14))
    W.path(f, ((0, -1.12, .06), (0, -1.32, -.05), (0, -1.38, -.22)), (0, -1, .7), .135, .125, (GILT, IRON), slim=(1, .80), twin=False)
    W.path(f, ((0, -1.375, -.16), (0, -1.36, -.34), (0, -1.28, -.47)), (0, -1, .2), .086, .080, (IRON,), slim=(1, .58), twin=False)
    # lower beak, tongue, the corner of the mouth
    j.add((0, -.60, -.27), (.20, .30, .080), (4, 0, 0), GILT)
    j.add((0, -.93, -.230), (.125, .13, .055), (9, 0, 0), BRIGHT)
    j.add((0, -.40, -.28), (.27, .18, .11), (0, 0, 0), AMBER)
    j.add((0, -.60, -.178), (.150, .28, .02), tone=PIT, bev=0)
    j.add((0, -.58, -.145), (.095, .24, .028), (-3, 0, 0), TONGUE)
    f.bar((.27, -.46, -.10), (.42, -.10, -.14), (1, -.3, 0), .06, .05, AMBER, twin=True)
    # the eyes under a bony brow: short, thick, white, two layers that end at the temple
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, MIST), MIST, DUSK, DUSK, PIT, fall=-13, slant=-8, s=1.14)
    W.path(f, ((.10, -.78, .33), (.44, -.58, .42), (.72, -.16, .48), (.84, .20, .50)), (.12, -.45, 1), .165, .065, (DUSK, MIST, MIST), slim=(1, .94, .62))
    W.path(f, ((.08, -.80, .43), (.42, -.62, .52), (.67, -.22, .58)), (.12, -.45, 1), .125, .050, (WHITE,), slim=(1, .84))
    one((0, -.62, .46), (.12, .20, .06), (16, 0, 0), WHITE)
    # cheek feathers that run back over the jaw into the ruff
    W.path(f, ((.42, -.40, -.18), (.56, -.02, -.24), (.62, .34, -.36)), (1, -.4, 0), .150, .05, (MIST, WHITE), slim=(1, .78))
    W.path(f, ((.36, -.30, -.36), (.48, .06, -.44), (.52, .36, -.58)), (1, -.3, -.2), .125, .05, (DUSK, MIST), slim=(1, .74))
    f.coat((.565, .10, .26), (1, .05, .1), (0, 1, -.22), 3, 2, .20, .46, (MIST, WHITE))
    f.coat((0, .76, .36), (0, 1, .12), (0, .22, -1), 3, 2, .24, .52, (MIST, WHITE), twin=False)                  # the nape
    # hackles: they stand up behind the laurel, white with blue ends
    for x, y, long, rise in ((0, .36, 1.62, .62), (.24, .34, 1.45, .46), (.44, .32, 1.18, .20), (.13, .22, 1.10, 1.05)):
        W.plume(f, A((x, y, .42 - x * .30)), (x * 1.1, 1, rise), long, .215, (MIST, WHITE, ICE), up=(x * 1.4, -.5, 1), thick=.045)


def body(b, clay):
    two = lambda c, h, rot=(0, 0, 0), tone=STORM, **k: clay.add("Body", c, h, rot, tone, twin=True, **k)         # noqa: E731
    # the trunk hangs from the wings: from the flat rump it bends up into a deep breast
    W.trunk(clay, ((1.36, 2.84, .74, .58, .30, 166), (.86, 3.00, .98, .80, .32, 156), (.40, 3.28, 1.14, .96, .34, 143), (-.02, 3.68, 1.22, 1.02, .34, 129),
                   (-.34, 4.18, 1.16, .98, .34, 114), (-.60, 4.72, .96, .86, .32, 108), (-.86, 5.20, .74, .70, .30, 114), (-1.14, 5.56, .58, .54, .26, 122)),
            (SKY, STORM, STORM, STORM, NIGHT, NIGHT), core=((0, .10, 3.72), (.74, .56, 1.0), (24, 0, 0), NIGHT), bev=0)
    two((.52, -.72, 3.66), (.42, .30, .56), (-22, 0, 18), STORM, bev=.07)
    two((.90, .06, 4.40), (.32, .42, .40), (0, 14, 0), STORM, bev=.07)       # the shoulders, on which the wings turn
    # back and flanks in calm rows from the rump up to the ruff
    W.cloak(clay, ((.98, 2.98, 1.00, .86, (0, .86, -.50), 7, 33, .92, (NIGHT, STORM)), (.52, 3.28, 1.16, 1.00, (0, .74, -.67), 8, 31, .92, (NIGHT, STORM)),
                   (.10, 3.70, 1.25, 1.06, (0, .60, -.80), 7, 31, .92, (NIGHT, STORM)), (-.24, 4.20, 1.20, 1.02, (0, .42, -.90), 8, 31, .92, (NIGHT, STORM))))
    # the mail of the belly, dark with light ends
    W.breast(clay, ((2.98, 3, .56), (3.40, 4, .56), (3.84, 5, .54)), .80, ((STORM, SKY), (NIGHT, STORM)), y0=-.2)
    # the ruff: three rounds of white lances, the longest below. In front the lowest round leaves the aegis free
    W.ruff(clay, (0, -.44, 4.78), 1.22, 1.08, [g for g in W.half(12, 30) if abs(g) > 60], 1.36, .33, (DUSK, MIST, WHITE), lean=12, flare=(.34, .22, .0))
    W.ruff(clay, (0, -.72, 5.18), 1.06, 1.00, W.half(12, 30, .5), 1.24, .30, (MIST, WHITE, WHITE), lean=12, flare=(.34, .22, .0))
    W.ruff(clay, (0, -.98, 5.56), .84, .84, W.half(10, 36), 1.04, .29, (MIST, WHITE, WHITE), lean=20, flare=(.34, .24, .0))
    W.fan(clay, lambda H: H.fan((0, 1.40, 2.92), (0, 1, -.55), 3.1, 7, ONE, 86, up=(0, .55, 1), cover=ONE, bend=.05, point=.24), (NIGHT, STORM, WHITE), (NIGHT, SKY), ICE)


def legs(b, clay):
    for s, tag in ((1, "L"), (-1, "R")):
        L, hip, knee, heel = "Talon" + tag, A((.66 * s, .05, 3.05)), A((.92 * s, -.82, 2.62)), A((.95 * s, -1.05, 2.08))
        foot = A((.95 * s, GRIP[1] + .55, GRIP[2] + .10))
        W.thigh(clay, L, s, hip, knee, (.56, .44), STORM, SKY, ((.90, .47, .62, (STORM, SKY)), (.38, .58, .78, (NIGHT, STORM))), n=6, lift=2)
        clay.bar(L, knee + (0, .06, .06), heel, (s, 0, 0), .26, .24, GILT, bev=.05)
        clay.add(L, heel, (.25, .25, .24), (30, 0, 0), GILT, bev=.05)
        clay.bar(L, heel, foot, (0, 0, 1), .22, .20, GILT, bev=.04)
        clay.add(L, foot + (0, -.02, .02), (.36, .26, .24), (12, 0, 0), GILT, bev=.06)
        # three toes over the bolt, each of three members with a scale on every joint, and a claw that hooks in under it; the fourth holds from behind
        for x in (-.27, 0, .27):
            r = foot + (x, -.12, .04)
            c = [r, r + (x * .35, -.42, .26), r + (x * .45, -.76, .04), r + (x * .40, -.82, -.34)]
            clay.lock(L, c, (0, -.4, 1), .135, .135, (GILT, BRIGHT, GILT), slim=(1, .95, .86), bev=.03)
            clay.add(L, c[1] + (0, -.03, .10), (.115, .13, .05), (12, 0, 0), BRIGHT, bev=0)
            clay.add(L, c[2] + (0, -.10, .03), (.105, .05, .12), (18, 0, 0), BRIGHT, bev=0)
            clay.lock(L, [c[3] + (0, .0, .08), c[3] + (0, .08, -.20), c[3] + (0, .34, -.38)], (0, -1, -.3), .098, .085, (IRON,), slim=(1, .62))
        r = foot + (0, .05, -.18)
        clay.lock(L, [r + (0, .04, .08), r + (0, -.16, -.28), r + (0, -.46, -.40)], (0, 1, 0), .14, .12, (AMBER, GILT), slim=(1, .84), bev=.03)
        clay.lock(L, [r + (0, -.40, -.38), r + (0, -.66, -.36)], (0, 0, -1), .085, .07, (IRON,), slim=(1,))


def wings(b, clay):
    w = W.wing(clay, lambda H: H.wing(SHOULDER, 6.9, ONE, ONE, fold=.42, lift=LIFT, pitch=PITCH, sweep_=BACK, size=1, lead=ONE, chord=1.22, seed=3),
               dict(flight=(NIGHT, STORM, WHITE), over=(NIGHT, STORM), lead=(MIST, WHITE), under=(NIGHT, SKY), front=(STORM, ICE), arm=STORM), arm=.29, tall=(1.24, 1.14, 1.10, 1.05), shaft=None)
    # among the flight feathers some burn: they are longer than the others and shine on both sides
    m = F.turn((0, 0, BACK))
    out, back, q = m @ A((1.0, 0, 0)), m @ A((0, 1.0, 0)), math.radians(LIFT)
    out = out * math.cos(q) + A((0, 0, 1)) * math.sin(q)
    face, q = np.cross(out, back), math.radians(PITCH)
    down, face = back * math.cos(q) - face * math.sin(q), face * math.cos(q) + back * math.sin(q)
    for a, r0, long in ((50, .55, 4.15), (66, .50, 3.95), (82, .45, 3.70), (99, .40, 3.35)):
        d = out * math.cos(math.radians(a)) + down * math.sin(math.radians(a))
        clay.feather("WingLGlow", w["wrist"] + d * (r0 + .9), w["wrist"] + d * (r0 + long), face, .20, .115, (GLOW,), ((0, .22, .42), (.17, .46, .76), (.40, .80, 1), (.76, .92, .70), (.89, 1, .36)), twin=True)


def cloud(b, clay):
    """puffs of the clouds of the game: each a large soft block, on it a smaller one turned a little"""
    for i, (x, y, z, r) in enumerate(PUFFS):
        t = (8, -14, 12, -6, 16, -10, 6, 10, -12, 14)[i]
        clay.add("Cloud", (x, y, z - .04 * r), (r * .92, r * .88, r * .62), (0, 0, t), CLOUD, bev=.17 * r + .03)
        if r > .6:
            clay.add("Cloud", (x * 1.04, y + .05, z + .52 * r), (r * .62, r * .58, r * .30), (0, 0, t + 12), CLOUD, bev=.12)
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
    y = min(clay.hit("Body", (x, -.2, z), (0, -1, 0))[1] for x in (-.3, 0, .3) for z in (3.0, 3.4, 3.8)) - .07
    out = X.unit((0, -1, -.18))
    at = lambda x, z, o=0: A((x, y - (3.9 - z) * -.18 - o + abs(x) * .22, z))                                   # noqa: E731
    for s in (1, -1):
        for i in (2, 1, 0):
            p = A(((.62 + .25 * i) * s, 0, 4.02 - .10 * i))
            p[1] = min(clay.hit("Body", p + (0, -.2, e), (0, -1, 0))[1] for e in (0, -.30, -.60)) - .06 - .03 * (2 - i)
            put("Body", X.scale(p, out + A(((.30 + .25 * i) * s, 0, 0)), (.42 * s, 0, -1), .86 - .12 * i, .19, "gold", .07))
    put("Body", X.plate(at(0, 4.12, .05), out, (0, 0, -1), .56, 1.16, STEEL, .11, .22, rivets=True, ridge=False))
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
