"""MechaDog, version B: a war hound of steel. Smooth closed shells over a dark frame, few clean lines where two plates meet, an axle in every joint. A deep chest with a heart of light
behind six ribs that close like a hand, a waist of turning discs, a long wedge of a head with a blue brow over the lenses, ears and tail like blades. Finely cut are only its things: the heart in its frame, the missile pods, the dog tag.
    python tools/art/turn.py tools/art/beasts_form/B/MechaDog.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _brutes as B  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE = "MechaDog", "round", .9, 1.0, 3.7
FACE = 3.9
CLOSE = [("ShinFL", 3.8, 14, 50), ("Body", 5.4, 6, 0), ("Body", 5.6, 14, 145), ("Neck", 4.4, 6, 75), ("Tail2", 5.0, 8, 75)]
POSE = {"LegFL": (28, 0, 0), "ShinFL": (-20, 0, 0), "LegFR": (-26, 0, 0), "LegHL": (-24, 0, 0), "ShinHL": (18, 0, 0), "LegHR": (24, 0, 0), "Neck": (8, 0, 0), "Head": (6, 0, 22), "Jaw": (-10, 0, 0),
        "Tail": (0, 0, 18), "Tail2": (0, 0, 16), "RibL": (0, 0, 24), "RibR": (0, 0, -24), "PodL": (10, 0, 0)}
SHADE = .75
WHITE = ((244, 248, 255), (214, 223, 244), (140, 153, 198))
SHELL = ((226, 233, 250), (190, 201, 230), (122, 136, 182))      # a second white for the plates that lie lower
BLUE = ((112, 164, 255), (54, 108, 240), (24, 52, 156))
NAVY = ((66, 104, 206), (38, 70, 176), (20, 38, 116))
DARK = ((90, 100, 134), (54, 62, 90), (24, 28, 46))
STEEL = ((230, 239, 253), (176, 191, 224), (112, 126, 170))
PIT = ((24, 30, 50), (16, 20, 36), (10, 12, 24))
LIGHT = (60, 230, 255)
GLOW = (LIGHT,) * 3
P, HEAD_K, NOD, HINGE, GAPE = A((0, -2.62, 6.34)), 1.22, (10, 0, 0), A((0, -.22, -.18)), 24
LOOK, EYES = X.unit((.56, -.82, .08)), A((.45, -.70, .215))
HEART = A((0, -2.02, 3.62))
LEGS = {"FL": ((1.08, -1.22, 3.72), (1.26, -.74, 2.30), (1.28, -1.30, .98), (1.30, -1.56)), "FR": ((-1.08, -1.22, 3.72), (-1.26, -.56, 2.30), (-1.28, -.86, .96), (-1.30, -1.06)),
        "HL": ((.90, 1.70, 3.72), (1.12, 1.02, 2.42), (1.12, 2.20, 1.36), (1.14, 1.96)), "HR": ((-.90, 1.70, 3.72), (-1.12, .84, 2.42), (-1.12, 1.86, 1.30), (-1.14, 1.58))}


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith("Lid") and n not in ("PodLGlow", "PodRGlow"):
            empty(p)
    b.head = Frame(clay, "Head", P, NOD, k=HEAD_K)
    R = b.head.R @ K.turn((GAPE, 0, 0))
    b.jaw = Frame(clay, "Jaw", b.head.at(HINGE) - HEAD_K * R @ HINGE, R=R, k=HEAD_K)
    b.look = b.head.R @ LOOK
    K.eye_place(b, b.head.at(EYES), b.look, .30, .19, NAVY[1])


# ------------------------------------------------------------------------------------------------ the machine

def head(b, clay):
    f, j = b.head, b.jaw
    one = lambda c, h, rot=(0, 0, 0), tone=WHITE, **k: f.add(c, h, rot, tone, twin=False, **k)                  # noqa: E731
    two = lambda c, h, rot=(0, 0, 0), tone=WHITE, **k: f.add(c, h, rot, tone, twin=True, **k)                   # noqa: E731
    K.skull(f, WHITE)
    K.cheeks(f, WHITE, wide=1.06)                           # another width than the lips: their inner sides would lie in one plane
    K.lips(f, SHELL, high=1.08)
    K.jaw(j, WHITE, long=1.04)
    one((0, -.92, -.166), (.21, .60, .02), (0, 0, 0), PIT, bev=0)
    j.add((0, -.86, -.228), (.19, .52, .02), tone=PIT, bev=0)
    # three clean lines where its plates meet: behind the nose, before the eyes, round the jaw
    for y in (-1.44, -.80):
        B.line(f, K.HEADS["snout"]["skull"], y, DARK)
    B.line(j, K.HEADS["snout"]["jaw"], -1.24, DARK)
    # two bars of light in a slot on each side of the snout
    up = X.unit((.94, -.08, .34))
    for z, w, h, tone, part in ((0, .062, .026, PIT, "Head"), (.028, .014, .042, GLOW, "HeadGlow"), (-.028, .014, .042, GLOW, "HeadGlow")):
        f.bar((.232 - .36 * z, -.90 + .05 * (z != 0), .085 + z), (.186 - .36 * z, -1.38 - .05 * (z == 0), .062 + z), up, w, h, tone, twin=True, part=part)
    # nose, brows that end in fins behind the eyes, a ridge over the crown
    one((0, -1.65, .10), (.155, .11, .125), (0, 0, 0), BLUE, bev=.05)
    B.nostrils(f, .075, .10, .042, .045, PIT, 8)
    B.tube(f, [(.03, -1.06, .30), (.20, -.86, .42), (.50, -.52, .56), (.70, -.14, .66), (.88, .36, .82)], [(.05, .04), (.12, .08), (.125, .085), (.10, .07), (.03, .03)], (.1, -.45, 1), BLUE, twin=True)
    B.tube(f, [(0, -.62, .46), (0, -.30, .63), (0, .20, .66), (0, .46, .54)], [(.05, .03), (.11, .07), (.11, .07), (.06, .04)], (0, -.1, 1), BLUE)
    e = K.eye_frame(clay, "Head", f.at(EYES), b.look, DARK)
    K.eye_blocks(e, DARK, NAVY, DARK, PIT, fall=-17, slant=-14, s=.84)
    e.bar((-.21, -.105, -.160), (.21, -.105, -.110), (0, -1, 0), .016, .03, GLOW, part="HeadGlow")
    # the axle of the jaw, a blue chin, light in the throat
    B.drum(clay, "Jaw", j.at((0, -.16, -.20)), .17 * HEAD_K, .70 * HEAD_K, DARK, cap=BLUE)
    B.tube(j, [(0, -1.10, -.46), (0, -1.44, -.47), (0, -1.60, -.36)], [(.07, .04), (.12, .09), (.10, .06)], (0, -.3, -1), BLUE)
    for y, w in ((-.52, .165), (-.84, .140), (-1.13, .105)):
        j.add((0, y, -.200), (w, .13, .03), tone=GLOW, part="JawGlow", bev=0)
    # teeth of steel, all of one size like a saw, and four fangs
    B.teeth(f, (.245, -1.40, -.12), (.330, -.72, -.15), 4, -.17, .052, "HeadFace", STEEL, -7)
    B.teeth(j, (.200, -1.26, -.21), (.265, -.68, -.22), 4, .16, .048, "JawFace", STEEL, -7)
    B.fang(f, [(.170, -1.58, -.03), (.180, -1.62, -.26), (.176, -1.60, -.50)], .066, "HeadFace", STEEL, slim=(1, .60))
    B.fang(j, [(.135, -1.46, -.24), (.145, -1.50, -.04), (.140, -1.49, .14)], .060, "JawFace", STEEL, slim=(1, .60))
    # ears: one blade each with a line of light down the front, in a dark socket
    a, z = A((.40, .16, .42)), A((.84, .60, 2.03))
    up, at = X.unit((.32, -.94, .10)), lambda t, d=0.0: a + (z - a) * t + up * d                                # noqa: E731
    B.tube(f, [at(0), at(.22), at(.62), at(1)], [(.165, .08), (.21, .08), (.135, .06), (.025, .02)], up, [WHITE, WHITE, STEEL], part="EarL", twin=True)
    B.tube(f, [at(.12, .07), at(.26, .07), at(.60, .055), at(.90, .03)], [(.050, .025), (.105, .025), (.060, .025), (.012, .015)], up, GLOW, part="EarLGlow", twin=True)
    B.tube(f, [at(-.05), at(.09)], [(.20, .13), (.235, .125)], up, DARK, part="EarL", twin=True)


def neck(clay):
    line = F.curve([(0, -1.40, 4.30), (0, -1.92, 5.02), (0, -2.22, 5.66), (0, -2.56, 6.12)], 12)
    clay.tube("Neck", line[::3], [(.54, .54), (.48, .50), (.44, .46), (.40, .42), (.36, .36)], (0, 1, .4), DARK)
    for i, k, w in ((0, 5, .60), (4, 9, .54), (8, 12, .48)):  # three plates that lie over each other down the nape, one blue shield on the throat
        p, t = line[[i, (i + k) // 2, k]], X.unit(line[k] - line[i])
        up = np.cross(t, (1.0, 0, 0))
        up = up if up[1] > 0 else -up
        clay.tube("Neck", [p[0] + up * .26, p[1] + up * .32, p[2] + up * .22], [(w * .92, .20), (w, .26), (w * .84, .20)], up, WHITE, cut=.6)
    up = X.unit((0, -1, -.35))
    clay.tube("Neck", [line[1] + up * .44, line[4] + up * .42, line[8] + up * .36, line[10] + up * .28], [(.16, .06), (.30, .12), (.26, .11), (.14, .05)], up, BLUE, cut=.6)


CHEST = ((-1.98, 3.60, .84, .94, .10), (-1.62, 3.58, 1.04, 1.14, .20), (-1.00, 3.60, 1.10, 1.18, .32), (-.42, 3.72, .98, 1.04, .26), (-.14, 3.80, .78, .82, .10))
RUMP = ((1.12, 3.84, .62, .56, .10), (1.44, 3.84, .80, .70, .20), (1.94, 3.80, .82, .70, .24), (2.36, 3.76, .56, .50, .12))


def body(b, clay):
    # ---- one closed shell for the chest, one for the rump, each with one clean line; between them the waist: discs that turn, two of them of light
    for part in (CHEST, RUMP):
        for y, z, rx, rz, long in part:
            clay.ring("Body", (0, y, z), rx, rz, long, (WHITE, WHITE, WHITE, SHELL, SHELL), n=8)
    clay.melt()
    B.band(clay, CHEST, -.80, DARK, n=8)
    B.band(clay, RUMP, 1.72, DARK, n=8)
    clay.tube("Body", [(0, -.30, 3.80), (0, 1.30, 3.86)], [(.46, .46)] * 2, (0, 0, 1), DARK, cut=.586)
    for y in (.12, .48, .84):
        B.drum(clay, "Body", (0, y, 3.83), .60, .115, DARK, axis=(0, 1, 0))
    for y in (.30, .66):
        B.drum(clay, "BodyGlow", (0, y, 3.83), .53, .06, GLOW, axis=(0, 1, 0))
    clay.tube("Body", F.curve([(.50, -.20, 4.26), (.70, .48, 4.36), (.52, 1.22, 4.26)], 4), [(.09, .09)] * 5, (1, .1, 0), NAVY, twin=True)
    clay.tube("Body", F.curve([(.46, -.20, 3.36), (.66, .52, 3.20), (.48, 1.24, 3.42)], 4), [(.09, .09)] * 5, (1, .1, 0), NAVY, twin=True)
    for y, r, w in ((-1.22, .44, 1.14), (1.70, .44, .98)):  # the axles of shoulders and hips: they close the gap between leg and body
        B.drum(clay, "Body", (0, y, 3.72), r, w, DARK)
    clay.tube("Body", [(0, 2.20, 4.00), (0, 2.50, 3.84), (0, 2.46, 3.40), (0, 2.10, 3.12)], [(.26, .08), (.36, .14), (.32, .14), (.18, .06)], (0, 1, .1), BLUE, cut=.6)
    # ---- slats of the vents, lights of the flanks
    for i in range(3):
        clay.add("Body", (.62, -.62 + .17 * i, 4.66 - .035 * i), (.17, .05, .05), (0, 24, 0), NAVY, twin=True, bev=0)
    for y in (-.62, -.42):
        clay.bar("BodyGlow", (1.10 - .22 * (y + .62), y, 3.46), (1.10 - .22 * (y + .62), y + .10, 3.96), (1, .15, 0), .045, .05, GLOW, twin=True)
    # ---- ribs: three a side, one claw each from its axle to the heart
    for z, w in ((4.26, .155), (3.70, .170), (3.12, .155)):
        clay.tube("RibL", [(.98, -1.80, z), (1.03, -2.26, z + .02), (.80, -2.62, z - .03), (.30, -2.72, z - .15)], [(w, w), (w * 1.12, w * 1.1), (w * .92, w * .9), (w * .22, w * .22)], (0, 0, 1), [SHELL, WHITE, STEEL], twin=True)
        B.drum(clay, "RibL", (1.00, -1.98, z), .22, .21, NAVY, axis=(0, 0, 1), cap=STEEL, twin=True)
    # ---- a ridge of blue wedges that lie back
    for y, z, q in ((-1.60, 4.68, .9), (-1.10, 4.74, 1.0), (1.42, 4.48, .76), (1.98, 4.44, .66)):
        clay.lock("Body", [(0, y - .26 * q, z - .10), (0, y + .16 * q, z + .20 * q), (0, y + .66 * q, z + .54 * q)], (1, 0, 0), .22 * q, .13 * q, (BLUE,), slim=(1, .60))
    # ---- the arms that carry the pods
    clay.tube("Body", [(.66, -.50, 4.30), (.98, -.50, 5.08)], [(.20, .22), (.18, .20)], (0, 1, 0), DARK, twin=True)


def tail(clay):
    line = F.curve([(0, 2.30, 3.90), (0, 3.02, 4.12), (0, 3.52, 4.78), (0, 3.46, 5.62), (0, 3.02, 6.20)], 8)
    for part, i0 in (("Tail", 0), ("Tail2", 4)):            # one piece each: links that taper into the next one, dark where they turn
        pts, sizes, tones = [], [], []
        for i in range(i0, i0 + 4):
            w, a, d = .46 - .024 * i, line[i], line[i + 1] - line[i]
            pts += [a + d * .02, a + d * .22, a + d * .30, a + d * .80]
            sizes += [(w * .56, w * .54), (w * .56, w * .54), (w, w * .90), (w * .74, w * .68)]
            tones += [DARK, DARK, (WHITE, BLUE)[i % 2], (WHITE, BLUE)[i % 2]]
        clay.tube(part, pts + [line[i0 + 4]], sizes + [(sizes[-1][0] * .7,) * 2], (1, 0, 0), tones)
    B.drum(clay, "Tail", line[0], .34, .34, DARK, cap=STEEL)
    B.drum(clay, "Tail2", line[4], .30, .32, DARK, cap=STEEL)
    B.drum(clay, "Tail2", line[8], .25, .24, NAVY, cap=STEEL)
    # the blade: one long sickle, its outer edge burns
    c = F.curve([line[8] + (0, .10, -.06), (0, 2.42, 7.02), (0, 1.52, 7.48), (0, .40, 7.30)], 7)
    wide = (.20, .33, .38, .36, .30, .22, .13, .03)
    t = np.gradient(c, axis=0)
    n = np.cross(t, (1.0, 0, 0))
    n = n / np.linalg.norm(n, axis=1)[:, None] * np.where((n * (c - A((0, 1.0, 5.4)))).sum(1) > 0, 1, -1)[:, None]
    clay.tube("Tail2", c, [(w, .09 - .008 * i) for i, w in enumerate(wide)], (1, 0, 0), STEEL, cut=.6)
    clay.tube("Tail2Glow", [q + m * w * .96 for q, m, w in zip(c, n, wide)][:-1] + [c[-1]], [(.075 - .006 * i, .045) for i in range(8)], (1, 0, 0), GLOW)


def sculpt(b, clay):
    head(b, clay)
    neck(clay)
    body(b, clay)
    for tag, (h, k, w, foot) in LEGS.items():
        front = tag[0] == "F"
        B.walker(clay, tag, h, k, w, foot, .47, (WHITE, BLUE, DARK, STEEL), GLOW, *((1.14, 1.4, .48) if front else (1.08, 1.35, .46)))
    tail(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    low, mid, high = BLUE[2], BLUE[1], BLUE[0]
    K.spark(b, b.head.at(EYES), b.look, .036)
    # ---- the heart: a frame with eight corners in two steps, a cut lens of light in it
    y = lambda t: HEART + (0, -t, 0)                                                                           # noqa: E731
    ring = lambda r, t, n=8: X.ring_of(n, y(t), A((1.0, 0, 0)), A((0, 0, 1.0)), r)                              # noqa: E731
    put("Body", X.rings([ring(.70, -.06), ring(.72, .10), ring(.64, .20), ring(.52, .20), ring(.47, .08), ring(.47, -.06)], [low, high, mid, high, low, low], loop=True))
    put("BodyGlow", X.rings([ring(.49, -.04), ring(.48, .14), ring(.36, .30), ring(.16, .38)], [LIGHT]))
    for i in range(4):
        a = np.pi / 4 + i * np.pi / 2
        put("Body", X.stud(y(.17) + A((np.cos(a), 0, np.sin(a))) * .63, (0, -1, 0), .06, STEEL[::-1]))
    # ---- the missile pods: a cut box, a blue lid and a band, four barrels (their light is kept from the carved ones)
    for s, tag in ((1, "PodL"), (-1, "PodR")):
        p = A((1.05 * s, -.52, 5.41))
        box = lambda x0, x1, y0, y1, z0, z1, cut, cols: B.slab(p + (x0 * s, y0, z0), p + (x1 * s, y1, z1), cut, cols)        # noqa: E731, B023
        put(tag, box(-.53, .53, -.72, .94, -.43, .43, .10, WHITE[::-1]), box(-.35, .35, -.40, .62, .39, .53, .10, (low, mid, high)), box(-.57, .57, -.30, .00, -.47, .47, .10, (low, mid, high)),
            box(-.36, .36, .90, 1.02, -.26, .26, .08, DARK[::-1]))
        put(tag, *[X.stud(p + (.53 * s, yy, z), (s, 0, 0), .07, STEEL[::-1]) for yy, z in ((-.52, .27), (-.52, -.27), (.72, .27), (.72, -.27))])
        for x in (-.21, .25):
            for z in (-.20, .20):
                at = A(((1.02 + x) * s, -1.24, 5.42 + z))
                put(tag, X.rings(*X.turned(at, (0, -1, 0), [(-.06, .22), (.12, .21), (.12, .15), (-.06, .14)], [DARK[2], DARK[0], PIT[1], PIT[1]], 6), loop=True))
    # ---- the dog tag
    X.LEAN[0] = 3
    put("Tag", X.plate((0, -2.50, 4.92), (0, -1, .12), (0, 0, -1), .25, .46, STEEL[::-1], .07, .22, False), K.stone((0, -2.57, 4.67), (0, -1, .12), .09, BLUE[0], (NAVY[2], BLUE[1], STEEL[0])))
    X.LEAN[0] = 0


if __name__ == "__main__":
    K.main(sys.modules[__name__])
