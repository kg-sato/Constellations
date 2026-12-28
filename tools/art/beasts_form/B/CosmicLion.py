"""CosmicLion, version B "all blocks": a prowling star lion that roars. A broad flat skull, a short deep muzzle with whisker pads, one straight line from brow to nose. The mane is
its body of night: six rounds of heavy locks of three and four bars, dark and long behind, lighter and shorter towards the face, a beard that hangs to its wrists. Behind it a lean
trunk with short hair, a rope of a tail with a tuft. Finely cut are only its things: the crown with the star, the cape, bracers and cuffs, the stars on its haunches and its tail.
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
LIGHT, COAT, LOW, DUSK = FUR(.45), FUR(.10), FUR(-.28), FUR(-.70)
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
    b.head, b.jaw = U.heads(b, clay, "Head", P, HEAD_K, HINGE, GAPE, (.43, -.75, .31), (.44, -.88, .14), T["dark"][1], wide=.29, high=.16)


# ------------------------------------------------------------------------------------------------ the animal

def head(b):
    h, j = b.head, b.jaw
    U.cat_face(h, j, T, w=1.10, long=.80, folds=0)
    U.eyes(h, COAT, T["dark"], T["dark"], PIT, s=.78)
    h.bar((.13, -.93, .475), (.66, -.52, .64), (.1, -.5, 1), .080, .070, LIGHT, twin=True, bev=.03)       # two heavy brows, the outer end higher
    h.bar((.22, -.70, .59), (.66, -.26, .70), (.1, -.4, 1), .110, .070, COAT, twin=True, bev=.022)
    for i in range(2):                                      # the gold strokes on its cheeks
        h.bar((.60, -.62 + .10 * i, .04 - .17 * i), (.79, -.14 + .06 * i, .10 - .16 * i), (1, -.4, .1), .032, .03, GOLDEN, twin=True, lift=.105, bev=0)
    j.coat((0, -1.10, -.47), (0, -.3, -1), (0, .5, -1), 3, 2, .13, .30, (LIGHT, COAT))                     # a little beard of its own under the chin
    U.ear_round(h, ("EarL", "EarR"), (.60, .06, .58), (.93, .04, 1.10), (.30, -1, .10), (COAT, LIGHT, ((206, 140, 190), (180, 108, 166), (130, 72, 130))))


def mane(clay):
    m = lambda y, z: P + (0, y, z)                                                                              # noqa: E731
    for y, z, rx, rz in ((-.10, .02, .92, .96), (.42, -.02, 1.06, 1.22), (.98, -.10, 1.18, 1.28), (1.55, -.24, 1.10, 1.16), (2.10, -.38, .84, .86)):       # what lies under the hair
        clay.add("Mane", m(y, z), (rx, .33, rz * .62), tone=NIGHT, bev=0)
        clay.add("Mane", m(y, z), (rx * .62, .32, rz), tone=NIGHT, bev=0)
    clay.add("Mane", (0, -2.40, 2.0), (.62, .34, .74), tone=NIGHT, bev=0)
    ring = lambda n, turn=0: np.arange(n) * 360 / n + turn                                                      # noqa: E731
    back, mid, front = ((DEEP, VIOLET, ORCHID), (NIGHT, DEEP, VIOLET)), ((VIOLET, ORCHID, ROSE), (DEEP, VIOLET, ORCHID)), ((ORCHID, ROSE, PALE), (VIOLET, ORCHID, ROSE))
    flow = ((.55, .10, .38), (.16, .38, .34), (.02, .66, .28))                                                  # off the skin, back along the neck, and down at the end
    clay.strands("Mane", m(2.18, -.42), .78, .80, range(-90, 91, 30), .95, .34, back, curl=flow, thick=.075)
    clay.strands("Mane", m(1.72, -.26), 1.18, 1.16, range(-126, 127, 28), 1.25, .34, back, curl=flow, thick=.075)
    clay.strands("Mane", m(1.16, -.14), 1.50, 1.36, range(-144, 145, 24), 1.55, .35, back, curl=flow, thick=.075)
    clay.strands("Mane", m(.60, -.04), 1.58, 1.42, range(-132, 133, 24), 1.70, .36, mid, curl=flow, thick=.075)
    clay.strands("Mane", m(.10, .0), 1.30, 1.27, range(-138, 139, 23), 1.60, .33, mid, curl=((.95, .08, .36), (.30, .34, .36), (.05, .66, .28)), thick=.075)
    # the beard: it hangs from throat and breast, the outer locks first
    hang = ((.10, 0, .40), (.02, 0, .34), (-.16, 0, .26))
    clay.strands("Mane", (0, -2.20, 2.75), 1.16, .80, range(96, 265, 24), 1.32, .33, ((DEEP, VIOLET, ORCHID), (NIGHT, DEEP, VIOLET)), back=(0, .04, -1), curl=hang, thick=.075)
    clay.strands("Mane", (0, -2.42, 2.62), .62, .80, range(122, 239, 29), 1.36, .30, ((VIOLET, ORCHID, ROSE), (DEEP, VIOLET, ORCHID)), back=(0, .02, -1), curl=hang, thick=.075)
    # the frame of the face: it stands out like rays and falls back
    clay.strands("Mane", m(-.28, .02), .90, .94, range(-126, 127, 21), 1.25, .28, front, curl=((1.70, .05, .36), (.80, .28, .36), (.52, .60, .28)), thick=.07)


def body(clay):
    back, fur = (LIGHT, COAT, COAT, LOW, LOW, DUSK), (COAT, COAT, COAT, LOW, DUSK, DUSK)
    U.trunk(clay, ((-1.75, 2.42, .92, .88, .34, 0, fur), (-1.10, 2.42, 1.00, .92, .36, 0, fur), (-.45, 2.46, 1.00, .86, .36, 4, fur), (.20, 2.58, .90, .74, .36, 8, back),
                   (.84, 2.72, .82, .66, .35, 8, back), (1.46, 2.84, .86, .70, .34, 3, back), (2.02, 2.86, .74, .62, .28, -8, back)), DUSK)
    two = lambda c, h, rot=(0, 0, 0), tone=COAT, **k: clay.add("Body", c, h, rot, tone, twin=True, **k)          # noqa: E731
    two((.60, -1.0, 3.14), (.30, .60, .24), (6, 22, 0), LIGHT, bev=.06)                                          # shoulder blades, the hollow of the flank, the point of the hip
    two((.86, .38, 2.62), (.10, .52, .20), (10, 6, 4), LIGHT, bev=.04)
    two((.80, .62, 2.24), (.12, .40, .12), (14, 0, 4), LOW)
    two((.48, 1.72, 3.38), (.24, .42, .14), (-6, 18, 0), LIGHT, bev=.05)
    two((.42, 2.28, 2.70), (.28, .16, .40), (8, 0, -14), LOW, bev=.05)
    line = F.curve([(0, 1.95, 3.10), (.12, 2.75, 3.10), (.52, 3.35, 3.0), (.88, 3.70, 3.30), (.93, 3.73, 3.62)], 7)
    U.rope(clay, "Tail", line, (.20, .15, .13), (COAT, LIGHT))
    root = A((.93, 3.73, 3.36))                             # the tuft: a flame of locks that close over each other, the star stands on it
    clay.add("Tail", root + (0, 0, .34), (.20, .20, .40), (0, 0, 20), DEEP, bev=0)
    clay.add("Tail", root + (0, 0, .86), (.13, .13, .26), (0, 0, 50), VIOLET, bev=0)
    ring = lambda n, turn=0: np.arange(n) * 360 / n + turn                                                      # noqa: E731
    for r, n, long, wide, tones, z in ((.10, 7, .95, .20, ((DEEP, VIOLET, ORCHID), (NIGHT, DEEP, VIOLET)), .0), (.08, 5, 1.10, .17, ((VIOLET, ORCHID, ROSE), (DEEP, VIOLET, ORCHID)), .22)):
        clay.strands("Tail", root + (0, 0, z), r, r, ring(n, 20 * z), long, wide, tones, back=(.02, .06, 1), curl=((.66, 0, .36), (.02, 0, .36), (-.66, 0, .30)), thick=.055, slim=(1, .92, .62))


def sculpt(b, clay):
    U.plain_eyes(b)
    head(b)
    mane(clay)
    body(clay)
    U.legs(clay, LEGS, (LIGHT, COAT, LOW, DUSK, (DEEP, NIGHT)), LEG, GOLDEN, T["gum"], toes=(-.37, -.124, .124, .37), w=.115, wide=.47, high=1.12, hook=1.9)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    h = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    U.spark(b, h)
    # ---- the crown: a band that lies round the skull, seven points of which the middle one is tallest, the star before it
    at = lambda a, k=1.0, z=0.0: A((np.sin(a) * .60 * k, -.10 - np.cos(a) * .50 * k, .66 + z))                  # noqa: E731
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
