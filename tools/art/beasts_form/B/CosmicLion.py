"""CosmicLion, version B "all blocks": a prowling star lion that roars. A broad flat skull, a short deep muzzle with whisker pads, heavy brows. The mane is
its body of night: four rounds of long broad locks that lie over each other, dark behind, light round the face, and a beard that hangs from the throat. Behind it a lean
trunk with short hair, a thin tail with a tuft. Finely cut are only its things: the crown with the star, the cape, bracers and cuffs, the stars on its haunches and its tail.
    python tools/art/turn.py tools/art/beasts_form/B/CosmicLion.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _hunters as U  # noqa: E402
from _blocks import A, F, X, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE = "CosmicLion", "slit", .9, 1.0, 2.8
FACE = 4.6
CLOSE = [("ShinFL", 3.8, 14, 50), ("Body", 6.0, 14, 145), ("Mane", 5.6, 8, 75), ("Tail", 4.4, 12, 60), ("Mane", 5.6, 24, 180)]
POSE = {"LegFL": (28, 0, 0), "ShinFL": (-20, 0, 0), "LegFR": (-26, 0, 0), "LegHL": (-24, 0, 0), "ShinHL": (18, 0, 0), "LegHR": (24, 0, 0), "Head": (10, 0, 22), "Jaw": (-12, 0, 0), "Tail": (0, 0, 22)}
SHADE = .75
FUR = K.fur((240, 230, 224), (218, 204, 212), (168, 150, 200), (104, 86, 160))      # warm moonlight, lilac towards the ground
LIGHT, COAT, LOW = FUR(.50), FUR(.12), FUR(-.24)
NIGHT = ((66, 44, 150), (48, 32, 122), (30, 20, 84))
DEEP = ((96, 56, 204), (76, 42, 172), (50, 28, 124))
VIOLET = ((140, 76, 236), (116, 56, 212), (82, 38, 160))
ORCHID = ((192, 100, 246), (166, 76, 230), (122, 52, 182))
ROSE = ((238, 142, 250), (216, 108, 240), (166, 74, 198))
PALE = ((250, 178, 252), (234, 146, 246), (190, 108, 212))
PIT = ((34, 20, 58), (26, 16, 48), (20, 12, 38))
GOLDEN = ((255, 214, 96), (246, 176, 44), (190, 120, 34))
T = dict(light=LIGHT, coat=COAT, shade=LOW, dark=((84, 58, 150), (62, 42, 122), (42, 28, 90)), nose=((96, 62, 140), (70, 44, 112), (46, 28, 80)), pit=PIT,
         gum=((160, 48, 96), (126, 36, 80), (88, 24, 60)), tongue=((250, 120, 156), (234, 90, 130), (184, 58, 100)), tooth=((255, 253, 244), (250, 245, 230), (212, 202, 196)))
STAR = (120, 236, 255)
METAL = ((168, 98, 26), (246, 178, 48), (255, 226, 126))
P, HEAD_K, HINGE, GAPE = A((0, -2.86, 3.32)), 1.30, A((0, -.34, -.20)), 27
LEG = 1.14
LEGS = {"FL": ((.88, -1.35, 2.42), (1.12, -1.20, 1.46), (1.10, -1.98, .70), (1.10, -2.42)), "FR": ((-.88, -1.35, 2.42), (-1.12, -.66, 1.42), (-1.08, -.92, .70), (-1.08, -1.22)),
        "HL": ((.74, 1.55, 2.72), (.96, 1.12, 1.62), (.94, 2.12, .96), (.96, 1.92)), "HR": ((-.74, 1.55, 2.72), (-.96, .92, 1.62), (-.94, 1.72, .92), (-.96, 1.46))}


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if n != "TailGlow" and not n.startswith("Lid"):
            empty(p)
    b.head, b.jaw = U.heads(b, clay, "Head", P, HEAD_K, HINGE, GAPE, (.405, -.70, .25), (.50, -.86, .10), T["dark"][1], wide=.29, high=.16)


# ------------------------------------------------------------------------------------------------ the animal

def head(b):
    h, j = b.head, b.jaw
    U.face(h, j, T, "cat", w=1.06, high=1.04, long=1.13)
    U.eyes(h, COAT, T["dark"], T["dark"], PIT, s=.76)
    U.brow(h, LIGHT, ((.03, -.98, .30), (.20, -.86, .44), (.46, -.58, .575), (.70, -.20, .66)), .135, .090)
    for i in range(2):                                      # the gold strokes on its cheeks
        h.tube([(.462, -.75, -.05 - .15 * i), (.594, -.55, -.03 - .15 * i), (.682, -.28, .00 - .15 * i)], [(.018, .03), (.038, .03), (.020, .03)], (1, -.5, .05), GOLDEN, twin=True, n=4)
    j.coat((0, -.62, -.50), (0, -.1, -1), (0, 1, -.1), 3, 1, .20, .44, (LIGHT,))
    U.ear_round(h, ("EarL", "EarR"), (.50, .06, .46), (.92, .02, 1.10), (.30, -1, .10), (COAT, ((206, 140, 190), (180, 108, 166), (130, 72, 130)), LIGHT))


def mane(clay):
    """long broad locks that grow back from the face and fall at their ends, each round over the roots of the next; dark behind, light round the face"""
    m = lambda y, z: P + (0, y, z)                                                                              # noqa: E731
    clay.tube("Mane", [m(-.36, .02), m(.06, .02), m(.62, -.02), m(1.20, -.14), m(1.80, -.28), m(2.46, -.40)], [(.72, .76), (1.06, 1.10), (1.28, 1.34), (1.36, 1.38), (1.24, 1.20), (.86, .82)], (0, 0, 1), [VIOLET, VIOLET, DEEP, DEEP, DEEP])
    clay.tube("Mane", [(0, -2.36, 2.86), (0, -2.42, 2.20), (0, -2.34, 1.60), (0, -2.24, 1.22)], [(.92, .52), (.80, .46), (.52, .32), (.22, .16)], (0, -1, 0), [DEEP, DEEP, VIOLET])
    ring = lambda n, turn=0: np.arange(n) * 360 / n + turn                                                      # noqa: E731
    far, mid, near = ((DEEP, DEEP, VIOLET), (DEEP, VIOLET, VIOLET)), ((VIOLET, VIOLET, ORCHID), (DEEP, VIOLET, ORCHID)), ((VIOLET, ORCHID, ORCHID), (VIOLET, ORCHID, ROSE))
    flow = ((.50, .06, .40), (.16, .26, .34), (.02, .50, .30))                                                  # off the skin, back along the neck, down at the end
    clay.strands("Mane", m(2.06, -.32), 1.12, 1.08, range(-130, 131, 26), 1.25, .34, far, curl=flow, thick=.08)
    clay.strands("Mane", m(1.40, -.20), 1.26, 1.28, range(-150, 151, 27), 1.70, .37, far, curl=flow, thick=.08)
    clay.strands("Mane", m(.74, -.06), 1.38, 1.40, range(-140, 141, 25), 2.00, .38, mid, curl=flow, thick=.08)
    clay.strands("Mane", m(.12, .02), 1.20, 1.24, range(-138, 139, 23), 2.05, .35, near, curl=((.78, .06, .38), (.30, .24, .34), (.10, .48, .30)), thick=.08)
    # the beard hangs from throat and breast
    hang = ((.12, 0, .40), (.02, 0, .34), (-.16, 0, .26))
    clay.strands("Mane", (0, -2.24, 2.80), 1.12, .74, range(100, 261, 23), 1.55, .33, ((DEEP, VIOLET, VIOLET), (DEEP, DEEP, VIOLET)), back=(0, .04, -1), curl=hang, thick=.08)
    clay.strands("Mane", (0, -2.46, 2.62), .62, .70, range(126, 235, 27), 1.50, .30, ((VIOLET, VIOLET, ORCHID), (VIOLET, ORCHID, ORCHID)), back=(0, .02, -1), curl=hang, thick=.08)
    # the ruff round the face: it stands out a little and is laid back along the neck
    clay.strands("Mane", m(-.26, .04), .86, .88, range(-126, 127, 21), 1.45, .27, ((ORCHID, ROSE), (ORCHID, ROSE), (ROSE, PALE)), curl=((1.05, .06, .50), (.42, .34, .50)), thick=.075, slim=(1, .66))


def body(clay):
    fur = (LIGHT, COAT, COAT, COAT, LOW, LOW)
    U.trunk(clay, ((-1.75, 2.42, .92, .88, .34, 0, fur), (-1.10, 2.42, 1.00, .92, .36, 0, fur), (-.45, 2.46, 1.00, .86, .36, 4, fur), (.20, 2.58, .90, .74, .36, 8, fur),
                   (.84, 2.72, .82, .66, .35, 8, fur), (1.46, 2.84, .86, .70, .34, 3, fur), (2.02, 2.86, .74, .62, .28, -8, fur)))
    U.muscle(clay, "Body", [(.50, -1.72, 2.90), (.74, -1.10, 3.02), (.78, -.40, 2.88), (.72, .20, 2.74)], .34, .20, (.7, 0, 1), LIGHT)           # shoulder, hind quarters
    U.muscle(clay, "Body", [(.62, .84, 2.98), (.66, 1.40, 3.16), (.56, 1.92, 3.10), (.36, 2.24, 2.84)], .32, .18, (.6, .1, 1), LIGHT)
    line = F.curve([(0, 1.95, 3.10), (.12, 2.75, 3.10), (.52, 3.35, 3.0), (.88, 3.70, 3.30), (.93, 3.73, 3.62)], 7)
    U.tail(clay, "Tail", line, (.24, .17, .14), COAT)
    root = A((.93, 3.73, 3.36))                             # the tuft: a flame of broad locks, the star stands on it
    clay.tube("Tail", [root + (0, 0, z) for z in (-.02, .30, .70, 1.06)], [(.14, .14), (.30, .30), (.24, .24), (.08, .08)], (1, 0, 0), [DEEP, VIOLET, ORCHID])
    ring = lambda n, turn=0: np.arange(n) * 360 / n + turn                                                      # noqa: E731
    clay.strands("Tail", root, .10, .10, ring(6), 1.20, .25, ((DEEP, VIOLET, VIOLET), (DEEP, VIOLET, ORCHID)), back=(.02, .06, 1), curl=((.60, 0, .34), (.02, 0, .36), (-.60, 0, .32)), thick=.06, slim=(1, .95, .55))


def sculpt(b, clay):
    U.plain_eyes(b)
    head(b)
    mane(clay)
    body(clay)
    U.legs(clay, LEGS, (LIGHT, COAT, COAT, LOW, (DEEP, NIGHT)), LEG, GOLDEN, T["gum"], toes=(-.37, -.124, .124, .37), w=.115, wide=.47, high=1.12, hook=1.9)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    h = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    U.spark(b, h)
    # ---- the crown: a band that lies round the skull, seven points of which the middle one is tallest, the star before it
    at = lambda a, k=1.0, z=0.0: A((np.sin(a) * .56 * k, -.12 - np.cos(a) * .46 * k, .60 + z))                  # noqa: E731
    put("Head", h.seat(X.rings([[at(2 * np.pi * i / 14, k, z) for k, z in ((.92, .0), (1.04, -.02), (1.08, .05), (1.02, .12), (.92, .12))] for i in range(14)], [METAL[0], METAL[1], METAL[2], METAL[1], METAL[0]], loop=True)))
    for a, long, wide in ((0, .62, .17), (.52, .46, .14), (1.02, .40, .13), (1.54, .34, .12)):
        for s in (1, -1)[:2 if a else 1]:
            o = at(a * s)
            out = X.unit(A((o[0], (o[1] + .10) * 1.2, 0)))
            put("Head", h.seat(K.leaf(o + out * .03 + (0, 0, .02), out, A((0, 0, 1)) + out * .16, long, wide, .09, METAL, ((0, .72), (.45, 1), (1, .06)))))
    b.solid("HeadGlow", [F.gem(h.at(at(0, 1.26, .30)), h.R @ A((0, -1, .12)), 4, .36, .12, .10)], STAR)
    # ---- the cape of night with its hem of gold, three pennants a side
    cloth, side = K.drape(clay.edges("Body", .10, 1.62), .10, 1.64, 2.98, 2.72, .07, (58, 42, 150), METAL[1], .11)
    put("Body", cloth)
    for s in (1, -1):
        for i, y in enumerate((.36, .76, 1.14)):
            put("Body", X.scale((s * (side + .05), y, 2.90 - .06 * (i == 1)), (s, 0, .04), (0, 0, -1), (.46, .56, .46)[i], .18, (METAL[1], (58, 42, 150), METAL[2]), .07))
    # ---- bracers with a stone, cuffs behind
    for tag, places in LEGS.items():
        front = tag[0] == "F"
        c, d = U.band(b, tag, places, .66 if front else .80, .22 if front else .13, LEG, [NIGHT[2], METAL[1], METAL[2], DEEP[1], DEEP[1], METAL[2], METAL[1], NIGHT[2]] if front else [METAL[0], METAL[1], METAL[2], METAL[0]],
                      ((0, -.14), (0, .07), (.20, .10), (.22, .06), (.78, .06), (.80, .10), (1, .07), (1, -.14)) if front else ((0, -.14), (0, .08), (1, .08), (1, -.14)))
        if front:
            n = X.unit(A((0, -1.0, 0)) + d * d[1])
            put("Shin" + tag, K.stone(c + n * .42, n, .14, STAR, METAL))
    # ---- a star of gold on each haunch
    for s, tag in ((1, "HL"), (-1, "HR")):
        y, z = LEGS[tag][0][1] - .06, 2.36
        x = max(abs(clay.hit("Leg" + tag, (0, y + e, z + g), (s, 0, 0))[0]) for e, g in ((0, 0), (.1, 0), (-.1, 0), (0, .15), (0, -.15)))
        star = lambda r, q: A([(s * (x + q), y + np.sin(a) * e, z + np.cos(a) * e) for a, e in ((np.pi * k / 4, r * (.32 if k % 2 else 1)) for k in range(8))])       # noqa: E731, B023
        put("Leg" + tag, X.rings([star(.44, -.20), star(.44, .04), star(.36, .08), star(.32, .04), star(.10, .12)], [METAL[0], METAL[2], METAL[0], METAL[1]]))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
