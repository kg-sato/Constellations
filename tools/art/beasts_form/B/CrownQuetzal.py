"""CrownQuetzal, version B: the feathered serpent that climbs the air in a spiral round nothing. Every part of its body is one closed piece, green on the back and ivory below, golden plates
down throat and breast, three clear rows of large feathers along the back; a wheel of broad plumes round its face; wings of long feathers in three rows; five plumes at the end of the tail.
Finely cut are only its things: the floating crown, the sun on its breast, the bands of gold with jade.
    python tools/art/turn.py tools/art/beasts_form/B/CrownQuetzal.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _scaled as S  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "CrownQuetzal", "slit", 1.0, 1.15, 6.0, .05
FACE = 6.4
CLOSE = [("WingL", 7.4, 4, 0), ("Ruff", 7.4, 4, 10), ("Tail2", 7.4, 16, 20), ("Body", 6.6, 8, 180), ("Plumes", 6.4, 8, 20)]
POSE = {"Neck": (8, 0, 10), "Head": (0, 0, 12), "Jaw": (-18, 0, 0), "WingL": (0, 24, 0), "WingR": (0, -24, 0), "Tail": (0, 0, 8), "Tail2": (0, 0, 8), "Tail3": (0, 0, 8), "Tail4": (0, 0, 8)}
SHADE = .75
LEAF = K.fur((136, 244, 186), (42, 184, 122), (16, 116, 90), (10, 66, 64))
MINT, JADE, FOREST, NIGHT = LEAF(.45), LEAF(), LEAF(-.5), LEAF(-.95)
WHITE = K.fur((255, 255, 252), (242, 244, 230), (186, 204, 196), (132, 160, 158))
IVORY, PEARL, SHADY = WHITE(), WHITE(.4), WHITE(-.4)
GOLD = ((255, 234, 140), (250, 202, 86), (202, 138, 44))
SUNNY = [((250, 146, 62), (232, 108, 42), (172, 66, 28)), ((255, 196, 96), (248, 164, 62), (196, 108, 36)), ((255, 236, 160), (252, 214, 110), (206, 156, 60))]
PLUME = [((30, 128, 100), (18, 100, 82), (10, 66, 62)), ((60, 190, 132), (36, 160, 110), (18, 108, 82)), ((160, 246, 198), (118, 224, 166), (62, 162, 118))]
BONE = ((255, 254, 244), (252, 248, 232), (210, 202, 178))
GUM, MAW = ((232, 84, 104), (202, 52, 78), (138, 28, 54)), ((190, 44, 70), (142, 28, 52), (92, 16, 34))
RED = ((255, 112, 130), (240, 66, 94), (176, 34, 62))
PIT = ((24, 52, 56), (14, 36, 40), (10, 24, 28))
LIGHT = (255, 210, 84)
SHINE = (LIGHT,) * 3
P, HEAD_K, TILT, HINGE, GAPE = (0, -1.95, 9.25), 1.62, 12, (0, -.26, -.20), 30
EYES, LOOK, EYE_S = A((.47, -.62, .22)), X.unit((.58, -.81, .06)), 1.25
LINE = F.curve([(0, -1.75, 9.05), (0, -1.45, 8.35), (0, -.70, 7.45), (0, .35, 6.75), (-.10, 1.35, 6.05), (-.05, 2.15, 5.15), (.75, 2.15, 4.10), (1.85, 1.05, 3.40), (1.85, -.55, 2.75), (.45, -1.45, 2.10), (-1.15, -.95, 1.55),
                (-1.95, .45, 1.25), (-1.45, 1.95, 1.20), (-.10, 2.75, 1.45), (1.30, 2.90, 1.95)], 42)
WAY = np.gradient(LINE, axis=0)
WAY /= np.linalg.norm(WAY, axis=1, keepdims=True)
_n = np.linspace(0, 1, 43)
_w = np.interp(_n, [.26, .46], [0, 1])[:, None]             # above, the back looks behind; in the coil it looks up and outward
BACK = A((0, 1, .1)) * (1 - _w) + (A((0, 0, 1.0)) + (LINE - (0, .6, 0)) * (.22, .22, 0)) * _w
BACK -= WAY * np.sum(BACK * WAY, axis=1, keepdims=True)
BACK /= np.linalg.norm(BACK, axis=1, keepdims=True)
FAT = np.interp(_n, [0, .10, .24, .36, .55, .80, 1], [.60, .62, .92, .84, .74, .52, .22])
CUTS, NAMES = (0, 7, 15, 22, 30, 37, 42), ("Neck", "Body", "Tail", "Tail2", "Tail3", "Tail4")
PLACES = sorted(set(range(0, 43, 2)) - {6, 8, 14, 16, 36, 38} | set(CUTS))
SUN = []                                                    # place and direction of the stone on its breast


def prepare(b, clay):
    S.start(b, clay, P, HEAD_K, TILT, GAPE, HINGE, EYES, LOOK, EYE_S, EYE, (22, 176, 112), ("Crown", "CrownGlow", "PlumesGlow", "Feathers"))


# ------------------------------------------------------------------------------------------------ the animal

def plume(clay, part, p, q, out, wide, tones, thick=.09, twin=False, bend=.0):
    """a broad feather in one closed piece: narrow at its root p, broadest before its end q"""
    p, q = A(p, float), A(q, float)
    o = X.unit(out)
    at = lambda t: p + (q - p) * t + o * bend * math.sin(math.pi * t) * np.linalg.norm(q - p)                  # noqa: E731
    S.pod(clay, part, [at(t) for t in (0, .42, .80, 1)], [(wide * .52, thick), (wide * .88, thick), (wide, thick * .85), (wide * .42, thick * .5)], o, list(tones), "trap", twin=twin)


def head(b, clay):
    f, j = b.head, b.jaw
    S.face(b, "serpent", IVORY, PEARL, GUM, MAW, SHADY, wide=.98, high=.95, long=1.03, cheek=JADE, crown=JADE)
    S.pod(clay, "Head", [f.at(p) for p in ((0, .30, .06), (0, .60, -.02), (0, .92, -.22))], [(.66, .62), (.62, .60), (.44, .44)], f.R @ A((0, 0, 1.0)), JADE)
    S.eye(b, clay, EYES, LOOK, EYE_S, JADE, JADE, NIGHT, PIT, ((.08, -1.06, .30), (.24, -.86, .44), (.52, -.52, .56), (.74, -.02, .60)), MINT, fall=-17, slant=-15, wide=.13, thick=.085)
    S.glint(b, clay, EYES, LOOK, EYE_S, SHINE)
    S.nose(f, -1.71, .145, .10, PEARL, PIT, .08)
    S.horn(clay, "Head", [f.at(p) for p in ((0, -1.34, .18), (0, -1.62, .34), (0, -1.76, .56), (0, -1.66, .84))], (1, 0, 0), .24, (JADE, JADE, MINT), tip=.16)        # the nose turns up, as on the old temples
    lip = [f.at(p) for p in ((.27, -1.62, -.01), (.40, -1.20, .02), (.47, -.80, .02), (.66, -.34, .02), (.80, .06, .04))]
    S.pod(clay, "Head", lip, [(.05, .05), (.08, .07), (.08, .07), (.08, .07), (.04, .04)], f.R @ A((1.0, -.3, 0)), GOLD, twin=True)          # a golden lip
    S.horn(clay, "Head", [f.at(p) for p in ((.38, .0, .48), (.70, .50, .84), (.86, 1.10, .86), (.78, 1.62, 1.14))], f.R @ A((0, -.3, 1.0)), .29, (SUNNY[0], SUNNY[1], GOLD, IVORY), twin=True)
    up = j.R @ A((0, 0, 1.0))                               # a forked tongue
    S.pod(clay, "JawFace", [j.at(p) for p in ((0, -.30, -.18), (0, -.90, -.13), (0, -1.40, -.12), (0, -1.72, .0))], [(.26, .06), (.24, .07), (.18, .06), (.13, .05)], up, RED)
    S.pod(clay, "JawFace", [j.at(p) for p in ((.04, -1.64, -.02), (.12, -1.94, .09), (.20, -2.14, .05))], [(.085, .05), (.07, .045), (.015, .02)], up, RED, "trap", twin=True)
    S.teeth(f, "HeadFace", [(.09, -1.66, -.13, .20, .044), (.24, -1.54, -.14, .62, .080), (.33, -1.26, -.16, .22, .048), (.38, -1.02, -.16, .38, .062), (.46, -.76, -.18, .20, .046), (.54, -.54, -.20, .18, .042)], BONE, -1)
    S.teeth(j, "JawFace", [(.09, -1.54, -.23, .18, .042), (.18, -1.44, -.19, .42, .064), (.26, -1.14, -.20, .22, .048), (.34, -.84, -.20, .20, .046), (.41, -.58, -.20, .16, .040)], BONE, 1)


def body(clay):
    cut = [PLACES.index(i) for i in CUTS]
    got = S.spine(clay, list(zip(NAMES, cut, cut[1:])), LINE[PLACES], FAT[PLACES], FAT[PLACES] * .96, (JADE, FOREST, IVORY), BACK[PLACES], cut=.52)
    for name, idx in (("Neck", (1, 3, 5, 7)), ("Body", (7, 9, 11, 13, 15))):         # golden plates down throat and breast
        S.throat(clay, name, [LINE[i] - BACK[i] * FAT[i] * .95 for i in idx], [-BACK[i] for i in idx], [FAT[i] * .60 for i in idx], (GOLD,), .13)
    out, up = -BACK[9], -WAY[9]                             # the sun on its breast: a disc of gold with eight rays, a disc of jade, a stone of light
    p, x = S.lay(clay, "Body", LINE[9] + out, out)[0], np.cross(up, out)
    for a in np.radians(range(0, 360, 45)):
        w = x * math.sin(a) + up * math.cos(a)
        S.pod(clay, "Body", [p + w * .60, p + w * .80 + out * .02, p + w * 1.16], [(.22, .10), (.19, .10), (.015, .02)], out, GOLD, "dia")
    for r, z, tone in ((.80, .10, GOLD), (.54, .19, JADE)):
        S.pod(clay, "Body", [p - out * .30, p + out * z, p + out * (z + .05)], [(r, r), (r, r), (r * .88, r * .88)], up, tone, cut=.58)
    SUN[:] = [p + out * .26, out]
    for n, q in enumerate(got):                             # three clear rows of large feathers along its back
        if n:
            k = 1.22 - .40 * n / len(got)
            for g in (-58, 58, 0) if n % 2 else (-30, 30):
                p, o = S.skin(q, g, .52)
                plume(clay, q.part, p - q.way * q.long * .55 - o * .06, p + q.way * (q.long * .5 + .62 * k) + o * .16, o, .36 * k, [FOREST, JADE, MINT])
    root, e, t = LINE[42], LINE[42], WAY[42]                # five long plumes at the end of the tail
    for dx, dz, long in ((0, 0, 1.0), (-.50, .55, .86), (.45, -.35, .84), (-.9, 1.05, .68), (.75, -.62, .66)):
        c = F.curve([e - t * .15, e + A((1.3 + dx * .3, .15, .55 + dz * .5)) * long, e + A((2.5 + dx * .8, -.45, 1.7 + dz * 1.0)) * long, e + A((3.2 + dx * 1.3, -1.35, 3.1 + dz * 1.3)) * long], 7)
        S.pod(clay, "Plumes", c, [(.36 * q, .09 * (1 - .06 * i)) for i, q in enumerate((.34, .60, .84, 1.0, 1.0, .92, .60, .05))], (-.3, -1, .4), [NIGHT, FOREST, FOREST, JADE, JADE, MINT, MINT], "dia")
    S.pod(clay, "Plumes", [root - t * .3, root, root + t * .26], [(.20, .20), (.27, .27), (.16, .16)], BACK[42], JADE)


def ruff(b, clay):
    """the wheel of plumes behind its face: long green ones, each with an eye of light, short sun-coloured ones before them"""
    f = b.head
    ax, o = f.R @ X.unit((0, -1, -.05)), f.at((0, .30, .10))
    z = X.unit(A((0, 0, 1.0)) - ax * ax[2])
    x = np.cross(z, ax)
    for n, r0, long, wide, cols, tilt, y, eye in ((13, .50, 2.78, .52, PLUME, .42, .16, True), (13, .56, 1.60, .40, SUNNY, .20, .0, False)):
        for i in range(n):
            a = 2 * math.pi * (i + (0 if eye else .5)) / n
            d = x * math.sin(a) + z * math.cos(a)
            ln = long * (1.0 if i % 2 == 0 else .86) * (1 if d[2] > -.5 else .82)
            p, way = o + d * r0 - ax * (y + .06 * (i % 2)), X.unit(d - ax * tilt)
            plume(clay, "Ruff", p, p + way * ln, ax, wide * (.94 if i % 2 else 1), cols, .10)
            if eye:
                u = X.unit(ax - way * (ax @ way))
                m = p + way * ln * .74 + u * .10
                S.pod(clay, "RuffGlow", [m - way * .30, m, m + way * .30], [(.015, .03), (.15, .07), (.015, .03)], u, SHINE, "dia")
    S.pod(clay, "Ruff", [o + ax * .10, o - ax * .22, o - ax * .46], [(1.02, 1.0), (1.0, .98), (.62, .60)], z, FOREST, cut=.6)


def wings(clay):
    w, got = K.laid(lambda H: H.wing((.62, .30, 6.95), 6.1, [(0, (0, 0, 0)), (1, (0, 0, 0))], [(0, (0, 0, 0)), (1, (0, 0, 0))], fold=.06, lift=34, pitch=48, sweep_=8, size=1, chord=1.30, lead=[(0, (0, 0, 0)), (1, (0, 0, 0))], under=[(0, (0, 0, 0)), (1, (0, 0, 0))], seed=5))
    at, n = [i for i, q in enumerate(got) if q[4] == "feather"], 0
    up = X.unit(got[at[0]][2])
    for n, i in enumerate(at):
        p, q, o, h, _ = got[i]                              # the long feathers, green with golden ends
        plume(clay, "WingL", p, q, o, h * 1.0, [JADE, (JADE, FOREST)[n % 2], GOLD], .055, True)
        p, q, o, h, _ = got[i + 1]                          # over them a row half as long, one feather over every second
        if n % 2 == 0:
            plume(clay, "WingL", p + up * .05, q + up * .05, o, h * 1.75, [JADE, MINT, MINT], .07, True)
        if n % 3 == 0:                                      # a last short row from the front edge over the bone
            p, q, o, h, _ = got[i + 1]
            d = X.unit(q - p)
            plume(clay, "WingL", p - d * .30 + up * .16, p + d * .78 + up * .17, o, h * 2.5, [GOLD, SUNNY[1], SUNNY[1]], .08, True)
    root = A((.62, .30, 6.95))
    bone = [root - (w["elbow"] - root) * .14, root + (w["elbow"] - root) * .5, w["elbow"], w["elbow"] * .4 + w["wrist"] * .6, w["wrist"], w["wrist"] + (got[at[0]][0] - w["wrist"]) * 1.25]
    S.pod(clay, "WingL", bone, [(.34, .30), (.34, .30), (.30, .27), (.25, .22), (.23, .20), (.08, .08)], up, SUNNY[1], twin=True)


def sculpt(b, clay):
    head(b, clay)
    body(clay)
    ruff(b, clay)
    wings(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .048)
    b.solid("BodyGlow", [F.gem(SUN[0], SUN[1], 8, .42, .22, .12)], LIGHT)
    d, m, l = X.tones("gold")
    for i, part in ((25, "Tail2"), (33, "Tail3")):          # bands of gold round its coils, one with a stone of jade
        r, t = FAT[i] * 1.20, WAY[i]
        put(part, X.rings(*X.turned(LINE[i], t, [(-.20, r * .7), (-.20, r * 1.04), (-.13, r * 1.12), (-.07, r), (.07, r), (.13, r * 1.12), (.20, r * 1.04), (.20, r * .7)], [d, l, m, d, m, l, m, d], 8), loop=True))
        if part == "Tail2":
            set_, stone = X.jewel(LINE[i] + BACK[i] * r * 1.02, BACK[i], .17, (60, 226, 160), "gold", 8, t)
            put(part, set_, stone)
    S.reach(b)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
