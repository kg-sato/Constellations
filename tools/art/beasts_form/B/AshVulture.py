"""AshVulture, version B: a condor of ash that mantles over its prey. A bare skull with the horns of a ram on a naked folded neck, a collar of long feathers with fire inside, ash and
char in broad rows on the breast, flight feathers that still burn at their tips. Finely cut are only its things: the stolen amulet, an ember in gold on a chain, two claws beside it.
    python tools/art/turn.py tools/art/beasts_form/B/AshVulture.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _raptors as W  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "AshVulture", "round", 1.0, 1.1, 3.6, .14
FACE = 5.0
CLOSE = [("LegL", 4.0, 12, 50), ("Body", 5.4, 6, 20), ("Mane", 5.0, 20, 140)]
POSE = {"WingL": (0, -30, 0), "WingR": (0, 30, 0), "LegL": (24, 0, 0), "LegR": (-20, 0, 0), "Neck": (6, 0, 12), "Head": (6, 0, 16), "Tail": (12, 0, 0), "Jaw": (-8, 0, 0)}
SHADE = .75
ASH = K.fur((250, 244, 238), (212, 202, 196), (158, 144, 144), (106, 90, 96))
CHAR = K.fur((146, 124, 128), (92, 74, 82), (60, 46, 56), (36, 26, 36))
EMBER = K.fur((255, 186, 104), (246, 104, 52), (196, 52, 38), (120, 26, 34))
SKIN = K.fur((236, 132, 112), (190, 82, 72), (140, 50, 56), (88, 28, 42))
BONE = K.fur((255, 250, 232), (240, 222, 196), (200, 172, 148), (142, 110, 100))
PALE, PLUME, GREY, SOOT, COAL = ASH(.35), ASH(), CHAR(.30), CHAR(), CHAR(-.5)
FIRE, GLOWING = EMBER(.1), EMBER(-.35)
NAKED, FOLD = SKIN(), SKIN(.35)
SKULL, BROW = BONE(), BONE(.4)
BLACK = ((116, 96, 100), (82, 64, 72), (50, 36, 46))
CLAW = ((255, 246, 224), (238, 220, 192), (186, 160, 138))
PIT, MOUTH = ((46, 24, 30), (34, 16, 24), (24, 10, 18)), ((172, 46, 48), (146, 30, 38), (102, 18, 30))
LIGHT = (255, 90, 50)
GLOW = (LIGHT,) * 3
P, HEAD_K, TILT = A((0, -2.80, 5.45)), 1.42, 10
LOOK, EYES = X.unit((.60, -.79, .12)), A((.42, -.56, .17))
TRUNK = [(1.92, 2.48, .44, .36), (1.24, 2.70, .82, .68), (.45, 3.15, 1.04, .90), (-.26, 3.80, 1.08, .98), (-.80, 4.46, .96, .84), (-1.14, 4.96, .66, .60)]
NECK = F.curve([(0, -.95, 4.75), (0, -1.50, 5.45), (0, -2.15, 5.55), (0, -2.60, 5.35)], 6)
HORN = [(.30, .10, .40), (.72, .46, .74), (1.06, .94, .54), (1.08, 1.08, -.08), (.96, .68, -.52), (1.04, .16, -.50), (1.22, -.10, -.22)]
LEGS = {"L": (1, -.22), "R": (-1, .22)}


def prepare(b, clay):
    W.start(b, clay, P, HEAD_K, TILT, (0, -.36, -.18), 28, EYES, LOOK, .38, .22, COAL[1], keep=("Embers",))
    b.wing = W.lay_wing((.78, -.45, 4.55), 6.0, fold=.36, lift=40, pitch=58, sweep_=-8, size=1, seed=4)
    _, b.fan = K.laid(lambda H: H.fan((0, 1.60, 2.55), (0, 1, -.32), 2.3, 5, [(0, (0, 0, 0)), (1, (0, 0, 0))], 62))


def head(b, clay):
    f, j = b.head, b.jaw
    # a long bare skull; the beak is an axe of char
    K.skull(f, SKULL, rows=[(.52, -.26, .36, .34, .28, .11), (.22, -.36, .54, .49, .36, .15), (-.20, -.34, .54, .50, .34, .15), (-.50, -.24, .43, .37, .24, .11), (-.70, -.16, .36, .28, .18, .08)])
    K.cheeks(f, SKULL, "beak")
    W.beak(f, [(-.50, .12, .29, .27), (-.94, .17, .255, .240), (-1.30, .14, .205, .215), (-1.58, .00, .150, .170), (-1.72, -.28, .090, .115), (-1.62, -.68, .014, .018)], [BLACK, BLACK, BLACK, COAL, COAL], holes=(-.96, .19, .10, .034, PIT))
    clay.tube("Head", [f.at(p) for p in ((0, -.30, .53), (0, -.72, .42), (0, -1.10, .39), (0, -1.40, .30))], [(.17, .05), (.15, .06), (.10, .05), (.03, .02)], f.R @ A((0, -.3, 1)), BROW, n=4)     # the bone runs out on the ridge of the beak
    W.beak(j, [(-.20, -.29, .29, .12), (-.76, -.26, .235, .105), (-1.16, -.24, .155, .080), (-1.44, -.25, .02, .02)], [BLACK, BLACK, COAL])
    j.add((0, -.66, -.142), (.165, .38, .02), tone=MOUTH, bev=0)
    j.add((0, -.64, -.115), (.105, .32, .03), (-3, 0, 0), GLOW, part="JawGlow", bev=0)
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, SKULL), SKULL, SKULL, SOOT, PIT, fall=-17, slant=-16, s=.98)
    K.brow(f, BROW, ((.08, -.90, .37), (.26, -.74, .47), (.56, -.38, .57), (.82, .06, .74)), .150, .095)
    # the horns of a ram: one piece each, embers glow in its grooves
    path = F.curve([f.at(p) for p in HORN], 9)
    size = [.25 * HEAD_K * q for q in (1.0, 1.04, .98, .90, .80, .68, .54, .40, .24, .06)]
    W.spike(clay, "Head", path, 1.0, (SOOT, GREY, GREY, BONE(-.5), SKULL, BROW), (1, 0, 0), size, True, 8)
    for i in range(1, 7):
        d = X.unit(path[i + 1] - path[i - 1])
        clay.tube("HeadGlow", [path[i] - d * .035, path[i] + d * .035], [(size[i] * 1.03,) * 2] * 2, (1, 0, 0), GLOW, twin=True)


def neck(clay):
    """naked and folded between the shoulders; the collar lies round its root, fire inside"""
    clay.tube("Neck", NECK, [(q, q * .94) for q in (.54, .50, .47, .45, .44, .44, .45)], W.SIDE, NAKED, cut=.45)
    for i in range(1, 6):                                   # folds of skin
        d = X.unit(NECK[i + 1] - NECK[i - 1])
        q = (.50, .47, .45, .44, .44)[i - 1]
        clay.tube("Neck", [NECK[i] - d * .11, NECK[i], NECK[i] + d * .11], [(q * .96, q * .90), (q * 1.14, q * 1.08), (q * .96, q * .90)], W.SIDE, FOLD, cut=.45)
    back = X.unit((0, .60, -.80))
    clay.tube("Mane", [(0, -1.56, 5.30), (0, -1.26, 4.98), (0, -.84, 4.52), (0, -.52, 4.16)], [(.58, .56), (.78, .74), (.94, .84), (.84, .72)], (0, .8, .6), GLOWING)
    burnt, ash = ((GLOWING, FIRE, PLUME), (GLOWING, GREY, PLUME)), ((FIRE, PLUME, PALE), (GLOWING, PLUME, PALE))
    round_ = lambda n, turn=0: np.arange(n) * 360 / n + turn                                                    # noqa: E731
    clay.strands("Mane", (0, -1.02, 4.80), 1.10, 1.02, round_(12, 15), 1.55, .34, burnt, back=back, curl=((.34, .02, .38), (.10, .06, .34), (.06, .14, .28)), slim=(1, .92, .52))
    clay.strands("Mane", (0, -1.38, 5.16), .80, .78, round_(11), 1.45, .31, ash, back=back, curl=((.62, .02, .38), (.22, .08, .34), (.08, .20, .28)), slim=(1, .92, .50))


def body(b, clay):
    W.trunk(clay, TRUNK, (PLUME, PLUME, PLUME, GREY, GREY, GREY))
    W.rows(clay, TRUNK, (1, 2, 3, 4), 10, (0, 112), 1.20, ((SOOT, FIRE), (GREY, PLUME)), tip=.6)
    W.breast(clay, ((2.98, 3), (3.50, 4), (4.02, 3)), .54, ((SOOT, FIRE), (PLUME, PALE)), long=.86)
    clay.tube("Body", [(.36, -.42, 4.60), (.86, -.42, 4.58), (1.22, -.36, 4.62)], [(.36, .36), (.44, .42), (.28, .28)], (0, 0, 1), GREY, twin=True)
    W.fan(clay, b.fan, (SOOT, GLOWING, FIRE), (GREY, PLUME))
    for tag, (s, dy) in LEGS.items():
        hip = A((.62 * s, .35, 2.85))
        W.bird_leg(clay, tag, hip, hip + (.14 * s, -.50 + dy, -.90), hip + (.14 * s, .26 + dy, -1.70), hip + (.18 * s, -.16 + dy, 0), (GREY, SOOT, FIRE), (COAL, SOOT, GREY), CLAW, s=1.0, long=1.24, w=.19, high=.38)


def sculpt(b, clay):
    head(b, clay)
    neck(clay)
    body(b, clay)
    W.wing(clay, b.wing, (SOOT, FIRE), (GREY,), (PLUME,), (SOOT,), GREY, 1.2)
    w = b.wing[0]["wrist"]
    W.spike(clay, "WingL", [w, w + (.10, -.35, .45), w + (-.05, -.78, .78)], .20, (GREY, BONE(), BROW), (1, 0, 0), None, True, 8)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .042)
    a, z = A((0, -1.78, 5.46)), A((0, -1.52, 5.24))         # the fire inside the collar
    put("ManeGlow", K.sleeve(a, z, (0, .7, .7), .50, .50, [LIGHT], ((0, -.05), (0, .12), (1, .20), (1, -.05)), .4))
    # the amulet it stole: an ember in gold on a chain that lies on the collar, two claws of its prey beside it
    front = lambda x, h: min((clay.hit(n, (x, 0, h), (0, -1, 0)) for n in ("Mane", "Body")), key=lambda q: q[1])         # noqa: E731
    at = front(0, 3.72) + (0, -.12, 0)
    ring, stone = X.jewel(at, (0, -1, .10), .31, LIGHT, "gold", 8, long=1.25)
    put("Body", ring, X.link(at + (0, .02, .56), (0, 0, 1), (0, -1, 0), .32, .28, .055, "gold"))
    put("BodyGlow", stone)
    for s in (1, -1):
        line = [front(x * s, h) + (0, -.08, 0) for x, h in ((1.00, 4.86), (.82, 4.62), (.56, 4.42), (.28, 4.30))] + [at + (.06 * s, 0, .58)]
        put("Body", X.chain(line, .36, .24, .055, "gold"), X.stud(line[0], (.5 * s, -1, .1), .14, "gold", 8))
        q = line[2] + (0, -.02, -.10)
        put("Body", X.claw([q, q + (0, -.03, -.26), q + (-.08 * s, .02, -.56)], .11, (252, 238, 212), (1, 0, 0)))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
