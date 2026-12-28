"""AstroCat, version B "all blocks": a panther of the night sky, flat and stretched before the leap: a low wide head with its ears laid back, shoulder blades higher than its crown, a
hollow back, high hips. Its short coat is one deep violet with a band of nebula along the flank and stars in it. Two tails swell from a thin root into violet fire. Finely cut are only
its things: the mask with the star, the collar that floats round its neck, the plates on its shoulders, the cuffs with their stones, the stars.
    python tools/art/turn.py tools/art/beasts_form/B/AstroCat.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _hunters as U  # noqa: E402
from _blocks import A, F, X, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE = "AstroCat", "slit", 1.0, 1.0, 2.6
FACE = 4.4
CLOSE = [("ShinFL", 3.8, 14, 50), ("Body", 6.0, 14, 145), ("Tail", 5.0, 12, 160)]
POSE = {"LegFL": (28, 0, 0), "ShinFL": (-20, 0, 0), "LegFR": (-26, 0, 0), "LegHL": (-24, 0, 0), "ShinHL": (18, 0, 0), "LegHR": (24, 0, 0), "Head": (-14, 0, 20), "Jaw": (-12, 0, 0), "Tail": (0, 0, 16), "TailR": (0, 0, -10)}
SHADE = .75
NIGHT = K.fur((134, 108, 232), (80, 60, 170), (46, 32, 110), (26, 16, 68))
LIGHT, COAT, LOW = NIGHT(.50), NIGHT(.04), NIGHT(-.28)
NEBULA = ((206, 96, 226), (160, 66, 200), (104, 40, 146))
DEEP = ((58, 40, 118), (38, 26, 84), (24, 14, 56))
PIT = ((20, 14, 46), (14, 10, 34), (10, 6, 24))
FIRE = [((74, 46, 160), (54, 32, 124), (34, 20, 84)), ((124, 70, 214), (96, 50, 182), (62, 30, 126)), ((190, 84, 226), (160, 62, 206), (108, 40, 150)), ((250, 140, 236), (234, 106, 222), (176, 70, 172)), ((255, 214, 250), (252, 184, 242), (206, 132, 204))]
CYAN, STAR = (90, 240, 255), (244, 244, 255)
SILVER = ((126, 120, 190), (222, 222, 246), (255, 255, 255))
BONE = ((255, 254, 252), (246, 244, 252), (204, 198, 222))
T = dict(light=LIGHT, coat=COAT, nose=DEEP, pit=PIT, gum=((160, 48, 132), (128, 34, 108), (88, 22, 78)), tongue=((250, 120, 204), (232, 92, 188), (180, 60, 144)), tooth=BONE)
P, TILT = A((0, -2.93, 2.42)), -2
LEG = 1.12
LEGS = {"FL": ((.90, -1.40, 2.36), (1.08, -1.86, 1.42), (1.10, -2.78, .78), (1.10, -3.14)), "FR": ((-.90, -1.40, 2.36), (-1.10, -.66, 1.56), (-1.10, -1.06, .70), (-1.10, -1.34)),
        "HL": ((.80, 1.62, 2.86), (1.08, .74, 1.68), (1.04, 1.98, 1.04), (1.06, 1.74)), "HR": ((-.80, 1.62, 2.86), (-1.08, 1.10, 1.62), (-1.04, 2.46, 1.12), (-1.06, 2.26))}


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Lid", "Collar")):             # the floating collar is fine work already
            empty(p)
    b.head, b.jaw = U.heads(b, clay, "Head", P, 1.30, (0, -.32, -.2), 24, (.42, -.68, .215), (.52, -.85, .08), DEEP[1], (TILT, 0, 0), wide=.285, high=.15)


def head(b):
    h, j = b.head, b.jaw
    U.face(h, j, T, "cat", w=1.12, high=.92, long=1.10)
    U.eyes(h, COAT, DEEP, DEEP, PIT, s=.76, slant=-19)
    U.brow(h, LIGHT, ((.05, -.96, .24), (.22, -.82, .36), (.50, -.54, .485), (.78, -.14, .53)), .130, .085)
    for i in range(2):                                      # strokes of nebula over the cheek
        U.stroke(h, [(.490, -.72 + .04 * i, -.05 - .13 * i), (.625, -.52, -.03 - .13 * i), (.735, -.22, -.01 - .13 * i)], .042, (1, -.5, .10), NEBULA, True)
    U.ear_point(h, ("EarL", "EarR"), (.46, .02, .36), (1.02, .66, .78), (.10, -.50, .85), (COAT, NEBULA), w=.24)


def body(clay):
    top = (LIGHT, COAT, COAT, COAT, LOW, LOW)
    band = (LIGHT, COAT, NEBULA, COAT, LOW, LOW)
    U.trunk(clay, ((-1.74, 2.28, .84, .78, .33, 0, top), (-1.14, 2.26, .98, .86, .35, 2, top), (-.50, 2.36, .92, .78, .35, 8, top), (.16, 2.60, .78, .62, .35, 12, band), (.82, 2.84, .69, .55, .34, 9, band),
                   (1.44, 2.96, .80, .62, .33, 2, band), (2.02, 2.92, .74, .58, .30, -6, top)))
    U.tail(clay, "Body", [(0, -1.40, 2.46), (0, -2.05, 2.52), (0, -2.70, 2.42)], (.84, .74, .66), COAT)
    # shoulder blades that stand over the back, the arch of the hips
    U.muscle(clay, "Body", [(.50, -1.90, 2.86), (.56, -1.40, 3.42), (.58, -.88, 3.48), (.60, -.26, 2.98)], .36, .26, (.7, 0, 1), LIGHT, ends=(.40, .40))
    U.muscle(clay, "Body", [(.50, .86, 3.18), (.60, 1.46, 3.42), (.56, 2.00, 3.26), (.36, 2.36, 2.96)], .36, .22, (.6, .1, 1), LIGHT)


def tails(clay):
    """thin at the root, then a flame of broad locks"""
    for s, name in ((1, "Tail"), (-1, "TailR")):
        line = F.curve([(.16 * s, 2.14, 2.92), (.50 * s, 2.96, 2.82), (1.10 * s, 3.46, 3.24), (1.44 * s, 3.62, 3.96), (1.36 * s, 3.52, 4.60)], 8)
        fat = (.17, .19, .24, .34, .44, .48, .42, .28, .12)
        clay.tube(name, line, [(q, q * .92) for q in fat], (0, -1, .2), [FIRE[0], FIRE[0], FIRE[0], FIRE[1], FIRE[1], FIRE[2], FIRE[2], FIRE[3]])
        e = A((2.20 * s, 3.36, 5.64))                       # the longest tongue ends where sparks leave the tail
        clay.lock(name, [line[5], line[7] + (.16 * s, .02, .02), line[8] + (.42 * s, -.08, .42), e], (0, -1, .2), .24, .10, (FIRE[2], FIRE[3], FIRE[4]), slim=(1, .84, .34))
        for i, n, long, w, a in ((3, 6, 1.50, .24, 0), (5, 7, 1.42, .28, 1), (7, 6, 1.12, .24, 2)):
            back = X.unit(A(line[i + 1]) - A(line[i]))
            clay.strands(name, line[i], fat[i] * .86, fat[i] * .80, np.arange(n) * 360 / n + 24 * (i % 3), long, w, ((FIRE[a], FIRE[a + 1], FIRE[a + 2]),), back=back + (0, .001, 0), curl=((.48, -.10, .40), (.16, -.24, .34), (.0, -.36, .26)), thick=.08, slim=(1, .84, .36))


def sculpt(b, clay):
    U.plain_eyes(b)
    head(b)
    body(clay)
    tails(clay)
    U.legs(clay, LEGS, (LIGHT, COAT, COAT, NEBULA, (DEEP, DEEP)), LEG, BONE, None, toes=(-.36, -.12, .12, .36), w=.112, wide=.46, long=1.05, high=1.0, hook=2.1)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    h = b.head
    U.spark(b, h)
    # ---- a mask of white metal on its brow, two blades that follow the skull, a star in it
    metal = [SILVER[0], SILVER[1], SILVER[2]]
    line = [((0, -.90, .285), .070), ((0, -.66, .430), .200), ((0, -.34, .590), .260), ((0, .00, .650), .185), ((0, .34, .610), .035)]
    put("Head", h.seat(X.rings([[A(p) + (w * a, 0, .5 * t * w + e) for a, t, e in ((-1, 0, -.03), (1, 0, -.03), (.80, 0, .05), (0, .20, .085), (-.80, 0, .05))] for p, w in line], [metal[1]])))
    for s in (1, -1):
        put("Head", h.seat(K.leaf((.27 * s, -.46, .565), (.25 * s, -.25, 1), (.30 * s, 1, .10), .92, .125, .085, metal, ((0, .30), (.35, 1), (1, .06)))))
    b.solid("HeadGlow", [F.gem(h.at((0, -.52, .625)), h.R @ A((0, -.55, 1)), 4, .33, .11, .10)], CYAN)
    # ---- plates that overlap over each shoulder
    for s, tag in ((1, "FL"), (-1, "FR")):
        y = -1.44 if s > 0 else -1.30
        p = max((clay.hit("Leg" + tag, (0, y + e, z), (s, 0, 0)) for e in (-.2, 0, .2) for z in (2.2, 2.6)), key=lambda q: q[0] * s)
        X.LEAN[0] = 2
        put("Leg" + tag, X.lames((p[0] - .02 * s, y, 2.98), (s, 0, .16), (0, .10, -1), .50, .62, 3, SILVER, .09))
        X.LEAN[0] = 0
    # ---- cuffs of night and silver, a cut star stone on the front ones
    for tag, places in LEGS.items():
        c, d = U.band(b, tag, places, .74 if tag[0] == "F" else .80, .14, LEG, U.rims(SILVER, ((104, 78, 190), (66, 48, 144), (30, 20, 72))), U.RIMS)
        if tag[0] == "F":
            n = X.unit(A((0, -1.0, 0)) + d * d[1])
            put("Shin" + tag, *X.jewel(c + n * (.29 * LEG + .05), n, .12, CYAN, SILVER, 8, up=-d, long=1.25))
    # ---- stars: they lie close along the nebula and thin out to its edges
    for s, side in ((1, "L"), (-1, "R")):
        for i, (y, z, r) in enumerate(((-.42, 2.66, .15), (-.10, 2.90, .26), (.22, 2.58, .12), (.50, 2.98, .20), (.78, 2.78, .13), (.98, 3.06, .24), (.60, 2.60, .09))):
            U.star(b, clay, "Body" if i % 2 else "BodyGlow", clay.hit("Body", (0, y, z), (s, 0, 0)), (s, 0, .15), r, STAR if i % 2 else CYAN)
        for leg, places in (("F", ((.84, .02, .12), (.98, .10, .08))), ("H", ((.10, -.10, .21), (.34, .04, .12), (.06, .28, .13), (.62, .02, .11)))):
            hip, knee = (A(q, float) for q in LEGS[leg + side][:2])
            for i, (t, dy, r) in enumerate(places):         # places between hip and knee
                _, y, z = hip * (1 - t) + knee * t + (0, dy, 0)
                U.star(b, clay, "Star" + leg + side if i % 2 == 0 else "Leg" + leg + side, clay.hit("Leg" + leg + side, (0, y, z), (s, 0, 0)), (s, 0, .05), r, CYAN if i % 2 == 0 else STAR, "Leg" + leg + side)
        name = "Tail" if s > 0 else "TailR"
        for x, y, z, r in ((1.20, 3.6, 3.42, .17), (1.86, 3.8, 4.10, .20), (1.66, 3.7, 4.62, .14), (2.05, 3.7, 4.95, .16)):
            U.star(b, clay, name + "Glow", clay.hit(name, (x * s, 0, z), (0, 1, 0)), (0, 1, .1), r, CYAN)
            U.star(b, clay, name + "Glow", clay.hit(name, (x * s, 0, z - .1), (0, -1, 0)), (0, -1, .1), r * .85, CYAN)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
