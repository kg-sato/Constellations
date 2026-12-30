"""LaserPanther, version B "all blocks": a black machine of a cat that creeps up on its prey. A flat wedge of a head under closed armour: a ridge from nose to nape, brows that run into the
blades of its ears, a plate on each cheek, seams of laser light between them. Smooth dark hide; plates on flank and thigh lie on beds of light. Two rows of fins on its back, claws of
light, a tail of hard wedges with a scythe at its end. Finely cut are only its things: the sword on an arm at each shoulder, the ear blades, the scythe, the spurs, the ring round its neck.
    python tools/art/turn.py tools/art/beasts_form/B/LaserPanther.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _hunters as U  # noqa: E402
from _blocks import A, F, X, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE = "LaserPanther", "slit", 1.0, 1.0, 2.7
FACE = 4.6
CLOSE = [("ShinFL", 3.8, 14, 50), ("Body", 6.0, 14, 145), ("Tail2", 5.0, 12, 60)]
POSE = {"LegFL": (28, 0, 0), "ShinFL": (-20, 0, 0), "LegFR": (-26, 0, 0), "LegHL": (-24, 0, 0), "ShinHL": (18, 0, 0), "LegHR": (24, 0, 0), "Head": (-12, 0, 20), "Jaw": (-12, 0, 0), "Tail": (0, 0, 12), "Tail2": (0, 0, 12),
        "BladeL": (0, 0, 14)}
SHADE = .75
HIDE = K.fur((116, 108, 166), (62, 56, 98), (34, 30, 60), (18, 16, 36))
LIGHT, COAT, LOW = HIDE(.45), HIDE(.02), HIDE(-.26)
PLATE = ((150, 144, 198), (102, 96, 148), (54, 50, 88))
DARK = ((84, 78, 126), (56, 52, 90), (30, 28, 54))
PIT = ((20, 16, 38), (14, 12, 28), (10, 8, 20))
SHINE = ((166, 62, 255),) * 3
STEEL = ((92, 88, 132), (150, 146, 188), (206, 202, 234))
CLAW = tuple((166.0, 62.0, 255.0) for _ in range(3))        # a tone of its own: these blocks go into the part that shines
T = dict(light=LIGHT, coat=COAT, nose=DARK, pit=PIT, gum=((132, 34, 150), (100, 24, 118), (68, 16, 84)), tongue=SHINE, tooth=((250, 248, 255), (236, 232, 252), (188, 182, 218)), glow=True)
LEG = .98
LEGS = {"FL": ((.84, -1.55, 2.40), (1.16, -1.32, 1.30), (1.12, -2.52, .74), (1.12, -2.96)), "FR": ((-.84, -1.55, 2.40), (-1.18, -.72, 1.34), (-1.12, -1.02, .66), (-1.12, -1.34)),
        "HL": ((.74, 1.70, 2.96), (1.10, .86, 1.72), (1.04, 2.06, 1.02), (1.06, 1.78)), "HR": ((-.74, 1.70, 2.96), (-1.10, 1.22, 1.70), (-1.04, 2.60, 1.08), (-1.06, 2.36))}
TAIL = F.curve([(0, 2.35, 3.16), (0, 3.15, 3.10), (.10, 3.95, 3.50), (.18, 4.36, 4.40), (.12, 4.10, 5.30), (0, 3.40, 5.86)], 10)
KEEP = ("Blade", "Ear")                                     # swords on their arms and the blades of its ears are fine work already
THIGH = [(-.60, .36), (-.10, .62), (.56, .34), (.50, -.24), (.06, -.62), (-.46, -.22)]
FLANK = [(-.42, .50), (.40, .62), (.46, -.40), (.06, -.66), (-.40, -.46)]


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Lid", *KEEP)):
            empty(p)
    for s, side in ((1, "L"), (-1, "R")):                   # the ring of light at the foot of each sword would lie half in the shoulder
        X.drop(b, "Blade" + side + "Glow", lambda mid, col: np.linalg.norm(mid - A((1.30 * s, -1.28, 3.42))) < .45)      # noqa: B023
    b.head, b.jaw = U.heads(b, clay, "Head", (0, -2.92, 2.92), 1.34, (0, -.32, -.2), 27, (.40, -.70, .205), (.54, -.835, .08), PIT[0], (7, 0, 0), wide=.285, high=.145)


def head(b):
    h, j = b.head, b.jaw
    U.face(h, j, T, "cat", w=1.02, high=.90, long=1.13, teeth=3)
    U.eyes(h, COAT, PIT, PIT, PIT, s=.74, slant=-20)
    # closed armour: brows that run into the ears, a ridge from nose to nape, a plate on each cheek; light in the seams
    U.brow(h, PLATE, ((.06, -1.04, .215), (.22, -.84, .345), (.52, -.48, .500), (.74, .04, .60), (.66, .40, .60)), .165, .085, ends=(.40, 1, .95, .55))
    h.tube([(0, -1.10, .215), (0, -.74, .375), (0, -.32, .545), (0, .10, .600), (0, .46, .530)], [(.050, .04), (.110, .06), (.150, .07), (.130, .07), (.06, .05)], (0, -.25, 1), PLATE)
    U.stroke(h, [(0, -.92, .30), (0, -.60, .48), (0, -.20, .60), (0, .22, .62)], .030, (0, -.40, 1), SHINE, part="HeadGlow")
    h.form([(-.74, (.16, .40), -.20, -.01, .04), (-.46, (.20, .605), -.29, .045, .07), (.0, (.30, .775), -.34, .10, .10), (.34, (.30, .665), -.26, .06, .08)], PLATE)
    U.stroke(h, [(.60, -.42, -.05), (.74, -.10, -.02), (.74, .16, -.02)], .034, (1, -.30, .05), SHINE, True, "HeadGlow")
    h.add((0, -1.372, .085), (.036, .02, .030), tone=SHINE, part="HeadGlow", bev=0)                             # the nose shines
    j.form([(-.10, -.555, -.36, .36, .38, .06), (-.62, -.53, -.38, .30, .31, .06), (-1.02, -.51, -.36, .22, .22, .05), (-1.22, -.56, -.44, .11, .12, .03)], PLATE)


def body(clay):
    top = (LIGHT, COAT, COAT, COAT, LOW, LOW)
    U.trunk(clay, ((-1.92, 2.36, .82, .74, .32, 0, top), (-1.34, 2.40, .95, .82, .35, 3, top), (-.68, 2.54, .90, .72, .35, 8, top), (-.02, 2.77, .74, .56, .35, 11, top), (.64, 2.96, .66, .50, .34, 8, top),
                   (1.26, 3.07, .76, .56, .33, 2, top), (1.86, 3.12, .82, .62, .31, 0, top), (2.32, 3.12, .58, .48, .18, -6, top)))
    U.tail(clay, "Body", [(0, -1.60, 2.62), (0, -2.10, 2.76), (0, -2.60, 2.84), (0, -2.96, 2.88)], (.78, .70, .60), COAT)
    U.muscle(clay, "Body", [(.46, -2.00, 2.90), (.58, -1.46, 3.18), (.60, -.86, 3.10), (.54, -.20, 3.04)], .32, .22, (.6, 0, 1), LIGHT)
    U.muscle(clay, "Body", [(.52, .96, 3.34), (.62, 1.56, 3.50), (.56, 2.04, 3.38), (.36, 2.36, 3.14)], .34, .20, (.6, .1, 1), LIGHT)
    clay.tube("Body", [(0, -2.36, 2.60), (0, -2.24, 2.12), (0, -1.76, 1.68), (0, -1.10, 1.60), (0, -.50, 1.84)], [(.24, .07), (.42, .12), (.48, .12), (.40, .10), (.20, .06)], (0, -1, -.6), DARK)      # a keel of armour under its chest
    # two rows of fins down its back, each with an edge that burns
    for y, z, q in ((-1.95, 3.22, .66), (-1.28, 3.44, 1.0), (-.52, 3.22, .78), (.14, 3.20, .60), (.80, 3.36, .50)):
        for s in (1, -1):
            a, d = A((.20 * s, y, z - .14)), A((.62 * s * q, 1.15 * q, 1.12 * q))
            face, back = A((1, 0, -.4 * s)), X.unit(np.cross(d, (1, 0, 0)))
            back = back if back[2] < 0 else -back
            line = [a, a + d * .22, a + d * .66, a + d]
            clay.tube("Body", line, [(.20 * q, .055), (.27 * q, .055), (.17 * q, .040), (.02, .02)], face, PLATE if q != .78 else DARK, n=4)
            e = -back
            clay.tube("BodyGlow", [p + e * w * q for p, w in zip(line[1:], (.255, .165, .02))], [(.020, .030), (.034, .034), (.012, .02)], face, SHINE, n=4)


def tail(clay):
    """hard wedges on a line of light"""
    r = np.linspace(.24, .14, 11)
    for name, i0, i1 in (("Tail", 0, 5), ("Tail2", 5, 10)):
        clay.tube(name + "Glow", TAIL[i0:i1 + 1], [(q, q) for q in r[i0:i1 + 1]], (1, 0, 0), SHINE)
        for i in range(i0, i1):
            p, d, q = TAIL[i], TAIL[i + 1] - TAIL[i], .44 - .021 * i
            clay.tube(name, [p + d * t for t in (.04, .26, .62, .88)], [(q * k, q * k) for k in (.74, 1, .84, .60)], (1, 0, 0), DARK if i % 2 else PLATE)
    e, d = TAIL[-1], X.unit(TAIL[-1] - TAIL[-2])
    clay.tube("Tail2", [e - d * .20, e + d * .06, e + d * .30], [(.22, .22), (.34, .34), (.24, .24)], (1, 0, 0), PLATE)


def sculpt(b, clay):
    U.plain_eyes(b)
    head(b)
    body(clay)
    tail(clay)
    U.legs(clay, LEGS, (LIGHT, COAT, COAT, LOW, (LOW, DARK)), LEG, CLAW, None, hind=1.02, toes=(-.33, -.11, .11, .33), w=.102, wide=.42, long=1.04, high=.94, hook=2.3)
    for s in (1, -1) if not getattr(K, "VOXEL", 0) else ():         # plates on the flank, each on its bed of light; in the look of the game _fix_cats.py lays them on
        for i, (y, z, r) in enumerate(((-.36, 2.60, .34), (.10, 2.76, .32), (.52, 2.92, .28))):
            U.slab(clay, "Body", "BodyGlow", clay.hit("Body", (0, y, z), (s, 0, 0)), (s, 0, .16), r, 1, PLATE if i % 2 == 0 else DARK, SHINE, line=[(a * s, c) for a, c in FLANK][::s], up=(0, .24, 1))
    for q in clay.all:
        if q["tone"] is CLAW:
            q["part"] = q["part"].replace("Shin", "Claw")
    for tag, (h, k, w, _) in LEGS.items():
        s, h, k, w = 1 if tag[1] == "L" else -1, A(h), A(k), A(w)
        m, d = h * (.58 if tag[0] == "F" else .72) + k * (.42 if tag[0] == "F" else .28), X.unit(h - k)
        if not getattr(K, "VOXEL", 0):
            U.slab(clay, "Leg" + tag, "Seam" + tag, clay.hit("Leg" + tag, m * (0, 1, 1), (s, 0, 0)), (s, -.05, .06), .34 if tag[0] == "F" else .56, 1, PLATE, SHINE, line=[(a * s, c) for a, c in THIGH][::s], up=d * (0, 1, 1), step=.40)
        # a greave down the shin with a line of light in it
        e = X.unit(w - k)
        n = X.unit(A((0, -1.0, 0)) + e * e[1])
        up = .05 if getattr(K, "VOXEL", 0) else 0           # over the plates that _bare.py cuts into its legs
        a, z = k + (w - k) * .16 + n * (.245 * LEG + up), k + (w - k) * .92 + n * (.215 * LEG + up)
        clay.tube("Shin" + tag, [a, a * .6 + z * .4, z], [(.13, .05), (.19, .08), (.09, .05)], n, PLATE)
        clay.tube("Claw" + tag, [a * .8 + z * .2 + n * (.068 + up), a * .55 + z * .45 + n * (.082 + up), a * .2 + z * .8 + n * (.060 + up)], [(.012, .02), (.028, .025), (.012, .02)], n, SHINE, n=4)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _mech as M, _s9_cyber as C
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    U.spark(b, b.head)
    steel = M.metal((206, 202, 234), (92, 88, 132))
    ex = A((1.0, 0, 0))
    for tag, (h, k, w, _) in LEGS.items():                  # a spur behind elbow and hock
        s = 1 if tag[1] == "L" else -1
        p = A(k if tag[0] == "F" else w, float) + (0, .20, .02)
        cut, fire = C.sword(p, p + (s * .10, .95, .52), ex, .20, .07, -1)
        b.solid("Shin" + tag, [cut], steel)
        b.solid("Claw" + tag, [fire], SHINE[0])
    e, d = TAIL[-1], X.unit(TAIL[-1] - TAIL[-2])            # the scythe
    cut, fire = M.blade([e + d * .10, e + (0, -.95, .34), e + (0, -2.05, .06), e + (0, -2.95, -.86)], [.34, .50, .40, 0], .11, ex, 8, -1, .30)
    b.solid("Tail2", [cut], steel)
    b.solid("Tail2Glow", [fire], SHINE[0])
    b.solid("Tail2", [C.sword(e + d * .12, e + (0, .55, .95), ex, .22, .08, 1)[0]], steel)
    m, way = A((0, -2.28, 2.80)), X.unit((0, -1, .16))      # two rings round its neck, light between them
    put("Body", K.sleeve(m - way * .20, m - way * .06, (0, 0, 1), .72, .68, [STEEL[0], STEEL[1], STEEL[2], STEEL[1], STEEL[0]], ((0, -.12), (0, .05), (.5, .10), (1, .05), (1, -.12)), cut=.5),
        K.sleeve(m + way * .06, m + way * .20, (0, 0, 1), .70, .66, [STEEL[0], STEEL[1], STEEL[2], STEEL[1], STEEL[0]], ((0, -.12), (0, .05), (.5, .10), (1, .05), (1, -.12)), cut=.5))
    put("BodyGlow", K.sleeve(m - way * .06, m + way * .06, (0, 0, 1), .71, .67, [SHINE[0]], ((0, -.10), (0, .02), (1, .02), (1, -.10)), cut=.5))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
