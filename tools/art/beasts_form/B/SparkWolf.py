"""SparkWolf, version B "all blocks": a lean storm wolf that creeps up on its prey, head below its shoulders, one paw far ahead. A mask of ice under a night-blue crown, yellow eyes,
ears laid back, one of them torn, a scar over the left eye. Its hackles stand up stiffly from the neck to the loins, the tips of some carry the charge; the tail branches like
lightning. Blue flanks, pale belly, dark stockings. Finely cut are only its things: the knee plates, the bands with their stones, the ring in its ear, the three star stones over its back.
    python tools/art/turn.py tools/art/beasts_form/B/SparkWolf.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _hunters as U  # noqa: E402
from _blocks import A, F, X, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE = "SparkWolf", "slit", 1.0, 1.0, 2.9
FACE = 4.4
CLOSE = [("ShinFL", 3.4, 14, 50), ("Body", 5.8, 14, 145), ("Tail", 5.0, 12, 60)]
POSE = {"LegFL": (28, 0, 0), "ShinFL": (-20, 0, 0), "LegFR": (-26, 0, 0), "LegHL": (-24, 0, 0), "ShinHL": (18, 0, 0), "LegHR": (24, 0, 0), "Head": (-14, 0, 22), "Jaw": (-10, 0, 0), "Tail": (0, 0, 20)}
SHADE = .75
FUR = K.fur((116, 184, 255), (54, 126, 234), (34, 74, 176), (20, 36, 108))
ICEFUR = K.fur((240, 247, 255), (208, 226, 250), (146, 172, 226), (92, 114, 186))
BLUE, SKY = FUR(.02), FUR(.48)
ICE, FROST = ICEFUR(.05), ICEFUR(.50)
NAVY = ((50, 68, 154), (32, 46, 116), (20, 28, 78))
STORM = ((44, 82, 186), (32, 62, 158), (20, 40, 112))
NIGHT, PIT = ((30, 38, 92), (20, 26, 70), (14, 18, 50)), ((20, 22, 56), (14, 16, 42), (10, 12, 32))
BONE = ((255, 255, 248), (248, 248, 240), (206, 208, 216))
SPARK = ((255, 230, 40),) * 3
SCAR = ((196, 150, 238), (168, 120, 216), (124, 84, 170))
STEEL, SILVER = ((30, 44, 116), (66, 92, 190), (236, 244, 255)), ((112, 124, 168), (204, 214, 240), (255, 255, 255))
T = dict(light=FROST, coat=ICE, nose=NIGHT, pit=PIT, gum=((150, 44, 82), (118, 32, 66), (80, 22, 50)), tongue=((250, 118, 146), (232, 90, 120), (184, 60, 96)), tooth=BONE)
LEG = .98
LEGS = {"FL": ((.74, -1.35, 2.70), (.90, -1.45, 1.66), (.92, -2.30, .84), (.94, -2.70)), "FR": ((-.74, -1.35, 2.70), (-.90, -.75, 1.64), (-.92, -.82, .74), (-.94, -1.06)),
        "HL": ((.60, 1.50, 2.80), (.82, 1.00, 1.76), (.80, 2.10, 1.08), (.82, 1.92)), "HR": ((-.60, 1.50, 2.80), (-.82, 1.30, 1.72), (-.80, 2.62, 1.12), (-.82, 2.50))}
TAIL = F.curve([(0, 1.85, 2.95), (0, 3.00, 3.22), (0, 3.80, 3.95), (0, 4.20, 5.00), (0, 4.55, 6.10)], 12)


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Lid", "Runes")):              # the star stones are fine work already
            empty(p)
    b.head, b.jaw = U.heads(b, clay, "Head", (0, -2.73, 3.0), 1.36, (0, -.32, -.2), 26, (.385, -.76, .235), (.54, -.83, .12), NAVY[1], (9, 0, 0))


def head(b):
    h, j = b.head, b.jaw
    U.face(h, j, T, "snout", w=.92, high=.94, long=1.0, snout=[NAVY, NAVY, ICE, ICE, ICE, ICE])
    U.eyes(h, ICE, NAVY, NIGHT, PIT, s=.70, slant=-19)
    U.brow(h, NAVY, ((.02, -1.04, .285), (.18, -.84, .385), (.44, -.52, .52), (.66, -.10, .60)), .125, .085)
    U.stroke(h, [(0, -.70, .425), (0, -1.10, .318), (0, -1.52, .240)], .070, (0, -.25, 1), NAVY, ends=(1.2, .7), thick=.028)          # a dark line down the nose
    U.gleam(h, SPARK, .28)
    for x in (.32, .46):                   # the scar: two raised strokes over its left eye
        U.stroke(h, [(x - .02, -.34, .62), (x, -.54, .62), (x + .03, -.76, .60)], .030, (.10, -.45, 1), SCAR, ends=(.5, .5))
    # a ruff of ice that lies back from the cheeks, its longest lock in the middle
    for i, (z, long) in enumerate(((.20, .86), (-.02, 1.10), (-.24, .92))):
        a = A((.46 - .03 * i, -.30 + .06 * i, z))
        h.lock([a, a + A((.24, .36, .02)) * long, a + A((.34, .78, -.05)) * long, a + A((.36, 1.12, -.14)) * long], (1, -.3, .1), .17, .10, (ICE, FROST, FROST), slim=(1, .86, .46), twin=True)
    j.coat((0, -.62, -.46), (0, 0, -1), (0, 1, -.1), 3, 1, .17, .44, (ICE,))
    ear = ((.36, .16, .40), (.62, .74, 1.12), (.32, -.70, .55), (BLUE, NIGHT))
    U.ear_point(h, "EarL", *ear, w=.19, twin=False)
    U.ear_point(h.half, "EarR", *ear, w=.19, twin=False, cut=.80)


def mane(clay):
    """hackles: stiff locks that stand up from the neck, highest over the shoulders; the lower ones lie flat"""
    clay.tube("Mane", [(0, -2.95, 3.08), (0, -2.45, 3.16), (0, -1.80, 3.24), (0, -1.15, 3.26), (0, -.50, 3.20), (0, -.05, 3.14)], [(.50, .50), (.84, .92), (.96, 1.06), (.96, .98), (.78, .66), (.50, .36)], (0, 0, 1), STORM)
    stiff, flat = ((.80, -.14, .40), (.34, .0, .34), (.04, .14, .26)), ((.46, .06, .40), (.16, .16, .34), (-.02, .24, .26))
    dark, mid = ((NAVY, STORM, STORM), (NAVY, NAVY, STORM)), ((NAVY, STORM, BLUE), (STORM, STORM, BLUE))
    for (y, z), rx, rz, n, long, tones in (((-.62, 3.20), .74, .72, 7, 1.35, dark), ((-1.20, 3.24), .78, .94, 8, 1.60, dark), ((-1.80, 3.22), .78, 1.02, 9, 1.72, mid), ((-2.36, 3.14), .72, .92, 9, 1.55, mid)):
        a = len(clay.forms)
        clay.strands("Mane", (0, y, z), rx, rz, np.linspace(-84, 84, n), long, .27, tones, curl=stiff, thick=.08, slim=(1, .80, .40))
        U.charge(clay, "ManeGlow", a, SPARK)
        clay.strands("Mane", (0, y, z), rx, rz, (-132, -108, 108, 132), long * .85, .26, tones, curl=flat, thick=.075)


def body(clay):
    top = (NAVY, NAVY, BLUE, BLUE, ICE, ICE)
    if getattr(K, "VOXEL", 0):                          # in the look of the game: one clean closed trunk with its neck, its rows stand in _bare_dogs.py
        import _bare_dogs
        _bare_dogs.trunk(clay, PID, BLUE)
    else:
        U.trunk(clay, ((-1.74, 2.62, .72, .74, .30, 0, top), (-1.30, 2.60, .88, .90, .32, 0, top), (-.62, 2.66, .87, .84, .34, 6, top), (.04, 2.86, .72, .66, .33, 10, top), (.66, 3.02, .60, .52, .32, 7, top),
                       (1.24, 3.05, .60, .50, .32, -3, top), (1.76, 2.96, .68, .58, .28, -8, top), (2.10, 2.88, .48, .44, .18, -12, top)))
        U.muscle(clay, "Body", [(.36, -1.72, 3.10), (.54, -1.20, 3.38), (.58, -.62, 3.28), (.50, .0, 3.06)], .30, .20, (.6, 0, 1), BLUE)             # shoulder blades higher than the head
    for i, y in enumerate((.10, .66, 1.22, 1.74)):          # the hackles run on down the spine, a pair a time
        z = (3.44, 3.48, 3.50, 3.46)[i]
        for s in (1, -1):
            p = A((.13 * s, y, z - .06))
            clay.lock("Body", [p, p + (.10 * s, .34, .16), p + (.12 * s, .72, .22), p + (.10 * s, 1.0, .20)], (.5 * s, -.3, 1), .19, .07, (NAVY, STORM, STORM if i % 2 else BLUE))
    clay.strands("Body", (0, -1.10, 2.30), .56, .60, (130, 160, 180, 200, 230), .95, .22, ((ICE, FROST, FROST),), back=(0, .8, -.6), curl=((.20, 0, .40), (.02, 0, .34), (-.12, 0, .26)), thick=.05)
    # ---- the tail branches like lightning: a trunk under broad locks, four strands leave it in turns
    fat = np.interp(np.linspace(0, 1, 7), (0, .25, .60, 1), (.20, .30, .24, .10))
    clay.tube("Tail", TAIL[::2], [(q, q * .94) for q in fat], (1, 0, 0), STORM)
    way = lambda i: X.unit(A(TAIL[min(i + 1, 12)]) - A(TAIL[max(i - 1, 0)]))                                     # noqa: E731
    ring = lambda n, turn=0: np.arange(n) * 360 / n + turn                                                      # noqa: E731
    for i, r, long, tones in ((1, .20, 1.45, ((NAVY, NAVY, STORM),)), (3, .27, 1.55, ((NAVY, STORM, BLUE), (NAVY, NAVY, STORM))), (6, .24, 1.55, ((STORM, STORM, BLUE), (NAVY, STORM, BLUE))), (8, .18, 1.30, ((STORM, BLUE, SKY),))):
        clay.strands("Tail", TAIL[i], r, r, ring(6, 30 * (i % 2)), long, .20, tones, back=way(i) + (0, .001, 0), curl=((.40, 0, .40), (.08, 0, .34), (-.14, 0, .26)), thick=.055)
    for i, tip, wide in ((3, (.60, 5.00, 3.30), .20), (5, (-.66, 5.30, 4.50), .19), (7, (.42, 3.10, 5.35), .16), (9, (-.30, 5.05, 5.60), .14)):
        p, q = A(TAIL[i]), A(tip)
        d = q - p
        over = X.unit(np.cross(np.cross(d, (0, 0, 1.0)), d))
        for x, far, k in ((0, 1, 1), (1, .74, .8)):         # a long lock and a shorter one beside it
            o = np.cross(X.unit(d), over) * .11 * x
            clay.lock("Tail", [p - d * .04 + o * .4, p + d * .36 * far + o + over * .10, p + d * .72 * far + o * 1.5 + over * .05, p + d * far + o * 1.8], over, wide * k, .075, (STORM, BLUE, SKY), slim=(.9, 1, .42))


def sculpt(b, clay):
    U.plain_eyes(b)
    head(b)
    if not getattr(K, "VOXEL", 0):
        mane(clay)
    body(clay)
    U.legs(clay, LEGS, (SKY, BLUE, BLUE, NAVY, (NAVY, NAVY)), LEG, BONE, None, hind=.94, toes=(-.33, -.11, .11, .33), w=.102, wide=.42, long=.98, high=1.0, hook=2.1)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    h = b.head
    U.spark(b, h)
    strap = ((90, 96, 160), (44, 46, 92), (22, 22, 48))
    for tag, places in LEGS.items():
        front = tag[0] == "F"
        c, d = U.band(b, tag, places, .66 if front else .78, .15 if front else .11, LEG, U.rims(SILVER, strap), U.RIMS)
        if front:
            n = X.unit(A((0, -1.0, 0)) + d * d[1])
            put("Shin" + tag, *X.jewel(c + n * (.29 * LEG + .05), n, .12, (120, 206, 255), "silver", 8))
            k = A(places[1], float)
            put("Shin" + tag, X.plate(k + n * (.31 * LEG) - d * .10, n, d, .24, .50, STEEL, .08, .10))
    e = h.half.at((.50, .50, .80))
    put("EarR", X.link(e, (0, 0, 1), (.3, 1, 0), .34, .30, .05, "silver"))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
