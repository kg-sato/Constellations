"""CoralFlamingo, version B: a phoenix-crane that wears a reef. Two antlers of living coral over its head, a beak like a scimitar with a black tip, an S of a neck with plates of pearl
down its throat, wings open like fans of rose and gold with an eye of light on every second blade, legs as tall as a house, one foot lifted. Finely cut are only its things: the
coral with its shell and pearls, the golden bands and the medal on its neck, the shells with a stone in the fans, the rings on its legs.
    python tools/art/turn.py tools/art/beasts_form/B/CoralFlamingo.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _raptors as W  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "CoralFlamingo", "slit", 1.0, 1.05, 6.0, .06
FACE = 5.2
CLOSE = [("ShinL", 5.0, 8, 40), ("Body", 5.4, 6, 40), ("WingL", 6.4, 6, 10), ("Head", 5.6, 10, 140)]
POSE = {"WingL": (0, -20, 0), "WingR": (0, 20, 0), "LegL": (18, 0, 0), "ShinL": (-12, 0, 0), "LegR": (-14, 0, 0), "Neck": (6, 0, 10), "Neck2": (6, 0, 10), "Head": (8, 0, 14), "Jaw": (-6, 0, 0), "Tail": (12, 0, 0)}
SHADE = .75
PINK = K.fur((255, 204, 210), (255, 124, 160), (220, 60, 120), (140, 26, 84))
SHELL = K.fur((255, 250, 240), (255, 222, 214), (234, 168, 178), (182, 104, 134))
SUN = K.fur((255, 244, 176), (255, 212, 112), (246, 150, 92), (196, 84, 84))
ROSE, BLUSH, DEEP, WINE = PINK(), PINK(.55), PINK(-.5), PINK(-.95)
CREAM, PEARL, GILT = SHELL(), SHELL(.5), SUN()
INK = ((112, 50, 100), (74, 24, 66), (44, 12, 42))
IVORY = ((255, 248, 236), (250, 228, 214), (216, 176, 172))
GOLDEN = ((255, 232, 140), (250, 198, 84), (204, 130, 44))
SHANK = (((224, 74, 100), (204, 56, 88), (150, 30, 66)), ((255, 150, 132), (246, 114, 112), (200, 62, 86)), ((255, 190, 164), (255, 152, 132), (220, 88, 96)))
BONE = ((255, 253, 244), (250, 240, 228), (212, 192, 190))
PIT, MOUTH = ((66, 26, 62), (44, 14, 42), (28, 8, 28)), ((226, 62, 112), (206, 44, 96), (150, 24, 70))
LIGHT = (255, 206, 84)
GLOW = (LIGHT,) * 3
P, HEAD_K, TILT = A((0, -1.75, 9.42)), 1.42, 8
LOOK, EYES = X.unit((.66, -.75, .06)), A((.39, -.40, .12))
TRUNK = [(1.90, 5.45, .38, .34), (1.42, 5.35, .74, .58), (.75, 5.22, 1.00, .84), (0, 5.22, 1.06, .94), (-.72, 5.45, .90, .90), (-1.20, 5.80, .64, .68), (-1.42, 6.14, .50, .52)]
NECK = F.curve([(0, -1.20, 5.80), (0, -1.92, 6.45), (0, -1.86, 7.25), (0, -1.28, 7.85), (0, -1.10, 8.60), (0, -1.62, 9.25)], 12)
THICK = np.interp(np.arange(13), (0, 4, 9, 12), (.58, .43, .37, .40))
LEGS = (("L", 1, (.62, .30, 4.75), (.80, -.28, 3.72), (.84, .40, 2.10), (.88, .12), 0), ("R", -1, (-.62, .30, 4.75), (-.84, -.72, 3.90), (-.86, -.28, 2.40), (-.88, -.98), .72))
ROOT = A((.80, -.20, 5.95))
HAND = ROOT + (1.05, .30, .42)
OUT = X.unit((.10, -1, .22))
RIGHT = X.unit(np.cross((0, 0, 1.0), OUT))
RIGHT = RIGHT if RIGHT[0] > 0 else -RIGHT
UP = np.cross(OUT, RIGHT) if np.cross(OUT, RIGHT)[2] > 0 else -np.cross(OUT, RIGHT)


def prepare(b, clay):
    W.start(b, clay, P, HEAD_K, TILT, (0, -.26, -.10), 20, EYES, LOOK, .33, .19, WINE[1], keep=("Crown", "CrownGlow", "Pearls"))
    _, b.fan = K.laid(lambda H: H.fan((0, 1.75, 5.45), (0, 1, .12), 2.0, 5, [(0, (0, 0, 0)), (1, (0, 0, 0))], 80))


def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, ROSE, "beak", wide=.88, high=.86)
    K.cheeks(f, ROSE, "beak", wide=.88, high=.86)
    # a beak like a scimitar, cream to rose, its bent half black; a ridge of gold on it
    W.beak(f, [(-.38, .06, .27, .20), (-.80, .13, .240, .180), (-1.20, .09, .205, .165), (-1.53, -.11, .160, .140), (-1.76, -.46, .095, .095), (-1.81, -.84, .014, .016)], [IVORY, SHELL(-.2), INK, INK, INK], holes=(-.74, .15, .10, .028, PIT))
    clay.tube("Head", [f.at(p) for p in ((0, -.46, .275), (0, -.80, .325), (0, -1.18, .275), (0, -1.46, .110))], [(.085, .045), (.075, .045), (.055, .04), (.012, .012)], f.R @ A((0, -.3, 1)), GOLDEN, n=4)
    W.teeth(clay, f, "HeadFace", [(.22, -.62, -.04), (.20, -.92, -.03), (.16, -1.24, -.07)], 4, BONE, .055, 0, start_=.1)
    W.beak(j, [(-.18, -.21, .25, .10), (-.72, -.17, .205, .095), (-1.12, -.22, .165, .082), (-1.40, -.38, .100, .062), (-1.53, -.60, .014, .014)], [IVORY, SHELL(-.2), INK, INK])
    j.add((0, -.60, -.080), (.145, .34, .02), tone=MOUTH, bev=0)
    W.eye(clay, f, EYES, LOOK, ROSE, WINE, PIT, LIGHT, .92)
    K.brow(f, BLUSH, ((.07, -.70, .30), (.22, -.56, .39), (.48, -.26, .48), (.70, .10, .64)), .120, .080)
    for p, d, long, w in (((.10, .22, .36), (.18, 1, -.20), .98, .18), ((.30, .20, .12), (.40, 1, -.35), .84, .17)):        # a crest behind the antlers
        p, d = A(p), X.unit(d)
        W.plume(clay, "Head", f.at(p), f.at(p + d * long), f.R @ A((p[0], .2, 1)), w * HEAD_K, (ROSE, BLUSH), .06, bend=.05, twin=True)


def body(b, clay):
    W.trunk(clay, TRUNK, (ROSE, ROSE, ROSE, ROSE, BLUSH, BLUSH))
    W.rows(clay, TRUNK, (1, 2, 3, 4), 10, (0, 124), 1.24, ((DEEP, ROSE), (ROSE, BLUSH)), tip=.6)
    W.breast(clay, ((4.72, 3), (5.20, 4), (5.68, 3)), .50, ((DEEP, ROSE), (ROSE, BLUSH), (BLUSH, PEARL)), long=.80)
    # the neck in two parts, pearl down its throat
    W.spine(clay, "Neck", [A((0, -.86, 5.60)), *NECK[:7]], [.58, *THICK[:7]], ROSE, ROSE, CREAM, -1, .94, None, 0, PEARL)
    W.spine(clay, "Neck2", NECK[6:], THICK[6:], ROSE, ROSE, CREAM, -1, .94, None, 0, PEARL)
    clay.add("Neck2", NECK[6], (THICK[6] * .86, THICK[6] * .86, THICK[6] * .80), (-40, 0, 0), ROSE, bev=.13)
    W.hackle(clay, "Neck", NECK[1] + (0, .06, 0), (.44, .44), (0, 45, 90, 135, -45, -90, -135), 1.10, .26, (ROSE, BLUSH), .42)
    # the tail: a fan, a train of feathers that swell to a leaf of gold
    W.fan(clay, b.fan, (DEEP, ROSE, GILT), (ROSE, BLUSH))
    for dx, dz, long in ((.30, .2, 1.0), (.85, -.35, .86)):
        path = F.curve([(.14, 1.9, 5.42), (dx * .7, 2.9, 5.60 + dz * .4), (1.2 * dx, 1.8 + 2.2 * long, 5.10 + dz), (1.7 * dx, 1.8 + 3.0 * long, 4.35 + dz * 2)], 5)
        clay.tube("Tail", path, [(.12, .06), (.16, .06), (.18, .06), (.30, .06), (.34, .06), (.05, .03)], (0, .2, 1), [DEEP, ROSE, ROSE, BLUSH, GILT], twin=True, n=4)
        m, d = path[4], X.unit(path[5] - path[3])
        clay.tube("Tail", [m - d * .22, m, m + d * .20], [(.05, .085), (.15, .085), (.03, .085)], (0, .2, 1), IVORY, twin=True, n=4)
    for tag, s, hip, knee, heel, foot, lift in LEGS:
        W.bird_leg(clay, tag, hip, knee, heel, foot, (ROSE, ROSE, PEARL), SHANK, INK, s=1.12, long=1.26, w=.15, high=.32, shank=.175, fall=.80, spur=False, lift=lift)
        x, y = foot
        for a in (1, -1):                                   # webs between its toes
            r = [[(x + .05 * a, y - .20, lift + h) for h in (.07, .16)] + [(x + .13 * a, y - .16, lift + h) for h in (.16, .07)], [(x + .06 * a, y - .92, lift + h) for h in (.03, .10)] + [(x + .46 * a, y - .72, lift + h) for h in (.10, .03)]]
            clay.form("Shin" + tag, r, ROSE)


def wings(clay):
    """a fan: long blades from a hand, two shorter rows over them"""
    for r, (count, share, wide, off) in enumerate(((10, 1.0, .56, 0), (7, .60, .70, .16), (6, .33, .56, .30))):
        for i in range(count):
            a = math.radians(-24 + 140 * i / (count - 1))
            d = X.unit(RIGHT * math.cos(a) + UP * math.sin(a) - OUT * .12)
            long = 3.60 * (1 - .10 * abs(2 * i / (count - 1) - 1)) * share
            p = HAND + d * .15 + OUT * (off - .05 - .32 * i / (count - 1))
            tones = ((WINE, DEEP, INK) if i % 3 == 0 else (DEEP, ROSE, GILT)) if r == 0 else (ROSE, BLUSH) if r == 1 else (ROSE, GILT)
            W.plume(clay, "WingL", p, p + d * long + OUT * .06 * long * (r > 0), OUT, wide, tones, .055, tilt=-7, root=.34, full=.72, tip=.46, twin=True)
            if r == 0 and i % 2 == 0:                       # an eye of light on every second blade
                e = p + d * long * .80
                clay.tube("WingLGlow", [e - d * .22, e, e + d * .22], [(.02, .10), (.13, .10), (.02, .10)], OUT, GLOW, twin=True, n=4)
    clay.tube("WingL", [ROOT - (.42, 0, .16), ROOT, ROOT * .45 + HAND * .55 + (0, 0, .14), HAND + RIGHT * .16], [(.34, .32), (.37, .33), (.31, .27), (.22, .20)], (0, -1, .2), ROSE, twin=True)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    wings(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G, _s15_sea as Y
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .040)
    metal = X.tones("gold")
    ring = lambda a, z, up, w, d: K.sleeve(a, z, up, w, d, [metal[0], metal[2], metal[1], metal[2], metal[0], metal[0]], ((0, -.05), (0, .06), (.3, .10), (.7, .10), (1, .06), (1, -.05)))       # noqa: E731
    # two golden bands round the foot of its neck, a pearl on the upper one, the medal on the lower one
    for i in (1, 3):
        d = X.unit(NECK[i + 1] - NECK[i - 1])
        o = np.cross(d, W.SIDE)
        o = o if o[1] < 0 else -o
        put("Neck", ring(NECK[i] - d * .11, NECK[i] + d * .11, W.SIDE, THICK[i] + .02, THICK[i] + .02))
        if i == 3:
            put("Neck", *X.jewel(NECK[i] + o * (THICK[i] + .12), o, .15, (255, 244, 240), "gold", 8, d))
        else:
            tag, lit = G.split(G.place(G.tag(.80, G.GOLD, light=LIGHT), NECK[i] + o * (THICK[i] + .14) - (0, 0, .06), (0, -1, -.1)), LIGHT)
            put("Neck", tag)
            put("NeckGlow", lit)
    # a shell with a stone of light where each fan opens
    y = UP
    shell = Y.shell(HAND + OUT * .34 - y * .30 - RIGHT * .2, OUT, y * .8 + RIGHT * .6, .80, [(0, (236, 60, 116)), (.5, (255, 176, 190)), (1, (255, 240, 232))], 5, 150, .25, 0, .07, rows=2)
    boss, lit = G.split(G.place(G.jewel(.30, LIGHT, G.GOLD, LIGHT, 8), HAND + OUT * .46, OUT, y), LIGHT)
    put("WingL", shell, boss)
    put("WingR", G.mirror(shell), G.mirror(boss))
    put("WingLGlow", lit)
    put("WingRGlow", G.mirror(lit))
    for tag, s, hip, knee, heel, foot, lift in LEGS:        # rings of gold on its stilts
        k, a, z = A(knee), A(heel), A((*foot, lift + .3))
        for p, q, t in ((k, a, .24), (a, z, .30), (a, z, .46)):
            d = X.unit(q - p) * .05
            put("Shin" + tag, ring(p + (q - p) * t - d, p + (q - p) * t + d, (0, -1, .2), .205, .195))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
