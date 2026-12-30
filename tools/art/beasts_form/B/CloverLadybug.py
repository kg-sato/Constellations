"""CloverLadybug, version B: a ladybird, broad and round, that means it: one red dome with seven black spots, a black head with white cheeks, six legs, the clover on its horn.
Before 29 December: a war beetle in red. Three curved plates a side lie over each other like lamellar armour, half raised over glowing green wings, with the ladybird's black spots;
a demon's visor over a black shield of a face, sickle arms raised like a guard. Finely cut are only its things: the clover and its golden ring, the ivory pegs, the red plates on its legs.
    python tools/art/turn.py tools/art/beasts_form/B/CloverLadybug.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _armoured as M  # noqa: E402
import _blocks as K  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402
from beasts import _insect  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "CloverLadybug", "slit", 1.0, 1.0, 2.2, .20
FACE = 4.6
MOVED = 1.0                                                 # its hind claws had been drawn out to the end of the carved twin like needles: a box of its own
CLOSE = [("ShinFL", 4.0, 14, 50), ("WingL", 5.4, 30, 145), ("ArmL", 4.0, 10, 60), ("Body", 6.0, 40, 180), ("Clover", 4.0, 6, 40)]
POSE = {"LegFL": (0, 0, 16), "ShinFL": (-12, 0, 0), "LegFR": (0, 0, 14), "LegHL": (0, 0, -14), "ShinHL": (10, 0, 0), "LegHR": (0, 0, -14), "Head": (-10, 0, 0), "JawL": (0, 0, 14), "JawR": (0, 0, -14),
        "WingL": (0, -24, 8), "WingR": (0, 24, -8), "ArmL": (-14, 0, 0), "ArmR": (12, 0, 0)}
SHADE = .75
COAT = K.fur((142, 126, 164), (74, 62, 92), (42, 34, 56), (24, 18, 34))
TOP, HIDE, LOW, NIGHT = COAT(.40), COAT(), COAT(-.42), COAT(-.90)
RED = K.fur((255, 118, 82), (230, 42, 40), (160, 18, 34), (104, 10, 26))
IVORY = ((255, 250, 236), (255, 236, 204), (206, 176, 140))
JAW = (((200, 40, 44), (168, 26, 38), (112, 14, 28)), ((236, 74, 54), (212, 44, 42), (146, 22, 32)), ((255, 130, 92), (236, 84, 60), (176, 44, 44)), IVORY)
BLADE = (HIDE, TOP, ((226, 220, 236), (190, 182, 206), (140, 130, 160)), IVORY)
PIT, LIGHT = ((30, 26, 34), (22, 18, 28), (14, 10, 20)), (168, 255, 84)
SHINE = (LIGHT,) * 3
GLASS = [((214, 255, 190), (160, 232, 150), (104, 180, 112)), ((190, 246, 170), (134, 212, 132), (84, 160, 96)), ((150, 226, 142), (104, 190, 112), (66, 140, 84))]
LACQUER = ((120, 10, 26), (226, 40, 38), (255, 128, 92))
TILT, O = -24, A((0, .1, 2.15))                             # it rears up: level places are turned about the middle of the body
REAR = K.turn((TILT, 0, 0))
tp = lambda *p: REAR @ A(p, float) + O                                                                          # noqa: E731
YS = [-1.0, -.5, .3, 1.1, 1.9, 2.5]
WIDE = lambda y: float(np.interp(y, YS, [1.36, 1.86, 2.14, 1.96, 1.40, .52]))                                       # noqa: E731
HIGH = lambda y: float(np.interp(y, YS, [1.20, 1.62, 1.86, 1.66, 1.12, .30]))                                         # noqa: E731
HINGE, OPEN = A((.20, -.85, 1.0)), F.turn((2, -5, -5))
R_LEG, EYES, LOOK = .40, A((.43, -.62, .13)), X.unit((.48, -.87, .06))
LEGS, ARMS = {}, {}
for s_, t_ in ((1, "L"), (-1, "R")):
    LEGS["F" + t_] = A(((1.05 * s_, -.35, 1.62), (2.20 * s_, -.55 - .22 * s_, 2.25), (2.75 * s_, -.85 - .22 * s_, 0)))
    LEGS["H" + t_] = A(((1.02 * s_, .85, 1.30), (2.10 * s_, 1.35 + .22 * s_, 1.95), (2.70 * s_, 2.0 + .22 * s_, 0)))
    dy_, dz_ = ((-.25, .10), (.12, .34))[s_ < 0]
    ARMS[t_] = A(((.92 * s_, -1.25, 1.75), (1.72 * s_, -1.95 + dy_ * .5, 1.95), (1.95 * s_, -2.75 + dy_, .34)))


def case(a, y, up=0.0):
    """a place on the L wing case, half open: a = degrees from the top, y along the body, up = above it"""
    q = math.radians(a)
    return tp(*(OPEN @ (A(((WIDE(y) + up) * math.sin(q), y, (HIGH(y) + up) * math.cos(q))) - HINGE) + HINGE))


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Clover", "Lid")):
            empty(p)
    R = K.turn((4, 0, 0))
    b.head = Frame(clay, "Head", tp(0, -1.78, .12), R=R, k=1.22)
    K.eye_place(b, b.head.at(EYES), R @ LOOK, .37, .21, LOW[1])


# ------------------------------------------------------------------------------------------------ the animal

HEAD = dict(
    skull=[(.40, -.36, .40, .44, .38, .12), (.04, -.44, .50, .60, .50, .15), (-.32, -.44, .45, .54, .43, .14), (-.58, -.46, .26, .34, .26, .10), (-.80, -.44, .02, .24, .17, .07)],
    cheek=[(-.56, (.08, .36), -.46, -.18, .07), (-.24, (.10, .64), -.46, .0, .10), (.08, (.10, .70), -.42, .08, .12), (.32, (.10, .58), -.32, .04, .10)])


def head(b, clay):
    f = b.head
    K.skull(f, HIDE, rows=HEAD["skull"])
    K.cheeks(f, HIDE, rows=HEAD["cheek"])
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, HIDE), IVORY, NIGHT, TOP, PIT, fall=-17, slant=-16, s=1.28)          # the white cheeks of a ladybird are the frames of its eyes
    K.brow(f, RED(.3), ((.045, -.90, .20), (.20, -.80, .38), (.50, -.56, .54), (.86, -.14, .70)), .165, .100)            # the visor: two red blades over the eyes
    f.add((0, -.62, -.475), (.20, .13, .03), tone=SHINE, part="HeadGlow", bev=0)                                   # light in the mouth
    for x, y, long in ((.09, -.79, .22), (.235, -.73, .17)):
        M.thorn(clay, "HeadFace", [f.at(p) for p in ((x, y, -.40), (x * 1.05, y - .05, -.40 - long * .5), (x, y - .02, -.42 - long))], f.R @ A((0, -1.0, 0)), .085, (IVORY,), slim=(1, .6), twin=True)
    M.prong(clay, "JawL", [f.at(p) for p in ((.40, -.30, -.28), (.66, -.72, -.38), (.60, -1.06, -.36), (.24, -1.26, -.26))], (0, 0, 1), .15, .18, JAW, 6, (.9, 1, .94, .74, .46, .12), teeth=((.56, .36),), twin=True)
    # the horn that carries the clover: two red rings, three thorns on its back
    at = M.prong(clay, "Head", [f.at(p) for p in ((0, .04, .24), (0, -.34, .84), (0, -.72, 1.26), (0, -.92, 1.74))], (1, 0, 0), .16, .18, (HIDE, HIDE, LOW, LOW), 5, (1.30, .95, .78, .66, .60))
    for t, w in ((.22, .09), (.54, .08)):
        p, d, q = at(t)
        clay.bar("Head", p - d * w, p + d * w, (1, 0, 0), .18 * q * 1.34, .16 * q * 1.34, RED(.1), bev=.05)


def body(b, clay):
    # one trunk: neck shield, breast, belly; light in the seams of its back
    for y, z, rx, rz, tone in ((-1.62, .16, .92, .62, 0), (-1.18, .10, 1.22, .86, 0), (-.70, .06, 1.36, 1.00, 0), (-.20, .08, 1.40, 1.02, 0), (.35, .10, 1.54, 1.06, 1), (1.0, .08, 1.42, 1.00, 1), (1.62, .02, 1.08, .78, 1), (2.15, -.04, .62, .48, 1)):
        clay.ring("Body", tp(0, y, z), rx, rz, .28, (HIDE, HIDE, HIDE, LOW, LOW, LOW) if not tone else (NIGHT, NIGHT, LOW, LOW, HIDE, HIDE), TILT)
    for y in (.35, .95, 1.5, 2.0):
        w, z = .62 * WIDE(y) * .9, .10 + min(HIGH(y) * .84, 1.10)
        clay.tube("BodyGlow", [tp(-w, y, z - .22), tp(-w * .5, y, z), tp(w * .5, y, z), tp(w, y, z - .22)], [(.06, .10), (.10, .13), (.10, .13), (.06, .10)], REAR @ A((0, 0, 1.0)), SHINE)
    # a ridge in red on the neck shield, a cheek plate of ivory and a spur on each side
    clay.tube("Body", [tp(0, -1.72, .78), tp(0, -1.30, 1.02), tp(0, -.80, 1.14)], [(.14, .10), (.30, .20), (.26, .14)], REAR @ A((0, 0, 1.0)), HIDE)
    clay.tube("Body", [tp(.62, -1.68, .62), tp(.86, -1.42, .82), tp(1.08, -1.05, .84)], [(.12, .08), (.27, .16), (.16, .08)], REAR @ A((.6, -.2, 1.0)), IVORY, twin=True)
    M.thorn(clay, "Body", [tp(1.12, -1.00, .42), tp(1.62, -1.12, .50), tp(2.0, -1.44, .66)], (0, 0, 1), .27, (HIDE, TOP), slim=(1, .6), twin=True)


def wings(clay):
    # three plates a side, each lies with its hind edge on the next one
    # one round red dome in two halves with a black seam and seven large black spots: in three plates with thorns nobody saw a ladybird in it
    up = lambda a, y: case(a, y, .06)                                                                            # noqa: E731
    M.sheet(clay, "WingL", up, (1, 18, 36, 54, 72, 90, 106), [-1.0, -.5, .1, .7, 1.3, 1.9, 2.3, 2.5], RED(.05), LOW, thick=.18, cut=.10, twin=True)
    M.rail(clay, "WingL", up, [(3, y) for y in (-.96, -.5, .1, .7, 1.3, 1.9, 2.42)], .10, .07, NIGHT, twin=True)
    for a, y, r in ((30, -.42, .40), (74, .02, .42), (30, .74, .48), (72, 1.28, .38), (34, 1.82, .32)):
        M.patch(clay, "WingL", up, a, y, r, NIGHT, high=.07, twin=True)
    g, _ = _insect.pane((.30, -.55, 1.00), (.80, 1.75, .85), .50, (0, .2, 1), .05, 4, (.5, .9, 1.0, .74, .10))       # the glass wing under it
    under = M.net([[tp(*p) for p in row] for row in g])
    M.sheet(clay, "UnderL", under, (0, 10, 20, 30), (0, 10, 20, 30, 40), lambda i, j: GLASS[2 - min(i, 2)], GLASS[1], thick=.07, cut=.05, twin=True)
    for a in (10, 20):
        M.rail(clay, "UnderLGlow", under, [(a, y) for y in (1, 14, 27, 38)], .05, .05, SHINE, twin=True)


def limbs(clay):
    for tag, (h, k, f) in LEGS.items():
        M.thigh(clay, "Leg" + tag, h, k, R_LEG * 1.06, (TOP, HIDE, LOW, NIGHT))
        M.shin(clay, "Shin" + tag, h, k, f - X.unit((k - h) * (1, 1, 0)) * .30, R_LEG, (TOP, HIDE, LOW, NIGHT), (IVORY,), spikes=((.62, 1.0), (.86, .7)), reach=.72, keel=True)
    for t, (s, e, w) in ARMS.items():                       # the third pair of legs, set forward
        x = 1 if t == "L" else -1
        M.arm(clay, "Arm" + t, s, e, w, (.30, .25, .20), (HIDE, LOW, HIDE))
        clay.tube("Arm" + t, [w + (0, .14, -.02), w + (0, -.06, -.06), w + (0, -.34, -.20)], [(.24, .20), (.27, .20), (.18, .12)], (0, 0, 1), LOW)
        for g in (-.13, .13):
            M.thorn(clay, "Arm" + t, [w + (g, -.26, -.10), w + (g * 1.3, -.46, -.14), w + (g * 1.4, -.60, -.31)], (0, 0, 1), .085, (IVORY,), slim=(1, .7))


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    wings(clay)
    limbs(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    f = b.head
    K.spark(b, f.at(EYES), f.R @ LOOK, .036)
    d, m, l = X.tones("gold")
    o, way = f.at((0, -.86, 1.52)), f.at((0, -1.05, 1.95)) - f.at((0, -.80, 1.42))
    b.put("Head", X.rings(*X.turned(o, way, [(-.09, .09), (-.09, .20), (-.05, .24), (.05, .24), (.09, .20), (.09, .09)], [d, l, m, l, d, d]), loop=True), studs=False)
    for tag, (h, k, e) in LEGS.items():                     # a golden stud on every knee
        q = X.unit(X.unit(k - h) - X.unit(e - k))
        b.put("Shin" + tag, X.stud(k + q * R_LEG * 1.06, q, .13, "gold", 6), studs=False)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
