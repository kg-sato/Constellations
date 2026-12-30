"""IcefallKoi, version B: a koi half way to becoming a dragon, swimming in one long wave. Body and tail are closed pieces, white with orange saddles in their colour, golden plates down the
belly, two clear rows of large lacquered scales along each flank, a sail of ice on the back. Veil fins: closed skins from orange over white to ice, between red spines with tips of ice.
Finely cut are only its things: the pearl in its gold rings, the whiskers, the gold bands of the tail, the star on its brow.
    python tools/art/turn.py tools/art/beasts_form/B/IcefallKoi.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _scaled as S  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "IcefallKoi", "slit", 1.0, 1.1, 3.6, .08
FACE = 6.0
CLOSE = [("FinL", 6.4, 8, 10), ("Body", 6.4, 6, 90), ("Tail2", 7.0, 10, 160), ("Body", 6.6, 30, 120), ("Head", 5.6, 14, 150)]
POSE = {"Head": (6, 0, 14), "Jaw": (-16, 0, 0), "FinL": (0, 24, 0), "FinR": (0, -24, 0), "Tail": (0, 0, 12), "Tail2": (0, 0, 14)}
SHADE = .75
WHITE = K.fur((255, 255, 255), (240, 240, 250), (186, 194, 228), (130, 140, 190))
SNOW, BRIGHT, SHADY = WHITE(), WHITE(.4), WHITE(-.4)
FIRE = K.fur((255, 166, 84), (255, 122, 44), (220, 66, 28), (150, 36, 24))
ORANGE, RED = FIRE(.1), FIRE(-.55)
GOLD = ((255, 232, 144), (250, 200, 84), (200, 132, 44))
LACQUER = ((255, 150, 72), (246, 106, 38), (182, 56, 22))
ICE = (((92, 148, 236), (52, 104, 214), (30, 64, 160)), ((146, 204, 252), (102, 170, 242), (60, 116, 206)), ((236, 250, 255), (198, 232, 252), (140, 188, 232)))
VEIL = [((255, 142, 62), (248, 110, 40), (186, 66, 24)), ((255, 232, 208), (255, 206, 164), (220, 150, 110)), ((168, 216, 255), (118, 182, 248), (74, 130, 214))]
BONE = ((255, 254, 246), (252, 246, 234), (208, 196, 180))
GUM, MAW = ((226, 78, 74), (194, 48, 52), (132, 28, 38)), ((158, 34, 44), (118, 22, 32), (78, 14, 24))
TONGUE = ((255, 150, 142), (242, 108, 104), (184, 62, 68))
PIT = ((30, 40, 80), (20, 28, 60), (14, 20, 44))
LIGHT = (130, 240, 255)
SHINE = (LIGHT,) * 3
P, HEAD_K, TILT, HINGE, GAPE = (0, -2.75, 5.10), 1.32, 10, (0, -.22, -.18), 28
EYES, LOOK, EYE_S = A((.50, -.66, .24)), X.unit((.58, -.81, .07)), 1.15
LINE = F.curve([(0, -2.45, 4.75), (0, -2.05, 3.75), (.18, -1.0, 2.75), (.34, .45, 2.30), (.10, 1.95, 2.75), (-.30, 3.05, 3.85), (-.22, 3.62, 5.05)], 12)
THICK = np.interp(range(13), [0, 2, 4, 6, 8, 10, 12], [.78, 1.02, 1.16, 1.10, .84, .56, .32])
WAY = [F.along(LINE, i)[1] for i in range(13)]
UP = [A((0, -t[2], t[1])) / math.hypot(t[1], t[2]) for t in WAY]
name = lambda i: "Body" if i < 6 else "Tail" if i < 9 else "Tail2"                                              # noqa: E731
ROOT = A((.70, -1.45, 2.95))
FIN = [[ROOT, (1.9, -1.75, 4.0), (3.35, -1.15, 5.0)], [ROOT, (2.2, -1.2, 3.35), (4.05, -.05, 3.75)], [ROOT, (2.0, -.65, 2.65), (3.75, .95, 2.3)], [ROOT + (0, .15, -.1), (1.45, -.25, 2.0), (2.65, 1.25, 1.1)]]
TAIL = [[(0, 0, 0), (.55, .35, 1.25), (1.35, 1.10, 2.35)], [(0, 0, 0), (1.05, .95, 1.0), (2.35, 2.35, 1.35)], [(0, 0, 0), (.85, 1.20, .25), (1.85, 2.75, -.15)], [(0, 0, 0), (.35, .95, -.25), (.75, 2.05, -1.15)]]


def prepare(b, clay):
    S.start(b, clay, P, HEAD_K, TILT, GAPE, HINGE, EYES, LOOK, EYE_S, EYE, (255, 112, 34), ("Whiskers", "Pearl", "PearlGlow"), {"HeadGlow": lambda m, c: abs(m[0]) < .1})


# ------------------------------------------------------------------------------------------------ the animal

def veil(clay, part, spines, out, r, twin=False):
    """closed skins of a fin between red spines whose ends are ice"""
    S.web(clay, part, spines, VEIL, out, .11, .22, .06, twin)
    for a, m, z in spines:
        a, m, z = A(a, float), A(m, float), A(z, float)
        d = X.unit(z - m)
        S.pod(clay, part, [a, m, z - d * .10], [(r, r), (r * .82, r * .82), (r * .62, r * .62)], (0, 1, 0), RED, twin=twin)
        S.pod(clay, part, [z - d * .22, z - d * .02, z + d * .42], [(r * .7, r * .7), (r * 1.15, r * 1.15), (.015, .015)], (0, 1, 0), [ICE[0], ICE[2]], twin=twin)


def head(b, clay):
    f, j = b.head, b.jaw
    S.face(b, "serpent", SNOW, BRIGHT, GUM, MAW, SHADY, wide=1.10, high=.96, long=.90, crown=ORANGE)
    S.eye(b, clay, EYES, LOOK, EYE_S, SNOW, ORANGE, RED, PIT, ((.10, -.98, .33), (.26, -.82, .49), (.56, -.50, .66), (.84, .02, .69)), ORANGE, fall=-17, slant=-15, wide=.14, thick=.09)
    S.nose(f, -1.49, .16, .11, BRIGHT, PIT, .09)
    S.tongue(j, TONGUE, -.20, -1.20, .26, -.18)
    for i, (x, w) in enumerate(((.60, .52), (.66, .46), (.70, .38))):         # the gill cover: three large plates a side, the front one over the next
        S.scale(clay, "Head", f.at((x + .03 * (2 - i), -.10 + .26 * i, .0)), f.R @ A((1.0, -.12, 0)), f.R @ A((0, 1.0, 0)), w * HEAD_K * .62, .78 * HEAD_K, (GOLD, LACQUER, GOLD)[i], .13, 7, True, .62)
    for y, z, r in ((.62, .36, .15), (.78, -.02, .17), (.66, -.40, .14)):     # thorns of ice at its rim
        S.horn(clay, "Head", [f.at((.50, y - .24, z * .75)), f.at((.88, y + .22, z * 1.2)), f.at((1.22, y + .78, z * 1.75))], f.R @ A((0, 0, 1.0)), r * HEAD_K, ICE, m=4, twin=True)
    up = f.R @ A((0, -.3, 1.0))
    for path, r in ((((.28, .10, .40), (.52, .80, .86), (.74, 1.45, 1.02), (.70, 2.05, 1.46)), .19), (((.60, 1.02, .90), (.92, 1.30, 1.28), (.98, 1.42, 1.72)), .125), (((.42, .52, .68), (.40, .72, 1.10), (.34, .80, 1.42)), .115)):
        S.horn(clay, "Head", [f.at(p) for p in path], up, r * HEAD_K, (ICE[0], ICE[0], ICE[1], ICE[2]), m=5, twin=True)
    S.teeth(f, "HeadFace", [(.10, -1.46, -.13, .18, .042), (.28, -1.34, -.15, .46, .070), (.38, -1.06, -.17, .24, .050), (.42, -.84, -.18, .22, .048), (.50, -.62, -.20, .18, .044)], BONE, -1)
    S.teeth(j, "JawFace", [(.09, -1.36, -.24, .16, .040), (.20, -1.26, -.20, .32, .058), (.30, -.98, -.20, .22, .048), (.38, -.70, -.21, .18, .044)], BONE, 1)


def body(clay):
    side = {1: ORANGE, 2: ORANGE, 5: ORANGE, 6: ORANGE, 9: ORANGE, 10: ORANGE, 11: ORANGE}
    back = {3: ORANGE, 4: SNOW, 7: ORANGE, 8: SNOW}
    got = S.spine(clay, [("Body", 0, 6), ("Tail", 6, 9), ("Tail2", 9, 12)], LINE, THICK * .90, THICK * 1.04, lambda i: (back.get(i, RED), side.get(i, SNOW), SHADY), UP, cut=.50)
    for part, i0, i1 in (("Body", 0, 6), ("Tail", 6, 9), ("Tail2", 9, 12)):   # golden plates down its belly, one closed flight in each part
        idx = range(i0, i1 + 1)
        S.throat(clay, part, [LINE[i] - UP[i] * THICK[i] * 1.0 for i in idx], [-UP[i] for i in idx], [THICK[i] * .60 for i in idx], (GOLD,), .22)
    for q in got[1:11]:                                     # two clear rows of large scales on each flank, one of lacquer, one of gold
        S.scales(clay, q, (64, -64), LACQUER, wide=.36, long=1.32, thick=.085, tip=.45)
        S.scales(clay, q, (98, -98), GOLD, wide=.34, long=1.32, thick=.080, start=-.95, tip=.45) if q.i > 1 else None
    high = (1.25, 1.55, 1.55, 1.35, 1.15, 1.0, .9, .78, .66, .56, .46)
    for part, idx in (("Body", (1, 2, 3, 4, 5)), ("Tail", (6, 7, 8)), ("Tail2", (9, 10, 11))):          # the sail of ice along its back
        sail = [[LINE[i] + UP[i] * THICK[i] * .85, LINE[i] + UP[i] * (THICK[i] * .85 + high[i - 1] * .55) + WAY[i] * high[i - 1] * .18, LINE[i] + UP[i] * (THICK[i] * .85 + high[i - 1]) + WAY[i] * high[i - 1] * .62] for i in idx]
        S.web(clay, part, sail, ICE, (1, 0, 0), .13, .20)
        for a, m, z in sail:
            S.horn(clay, part, [a - (m - a) * .3, m, z + (z - m) * .3], (1, 0, 0), .13, ICE, m=4)
    for i in (2, 4, 6, 8, 10):                              # lights along the flank, between the two rows
        for s in (1, -1):
            p, o = S.lay(clay, name(i), LINE[i] + UP[i] * THICK[i] * .12, (s, 0, 0))
            q = .24 - .012 * i
            S.pod(clay, name(i) + "Glow", [p - WAY[i] * q * 1.3, p + o * .03, p + WAY[i] * q * 1.3], [(.015, .04), (q * .62, .10), (.015, .04)], o, SHINE, "dia")


def fins(clay):
    veil(clay, "FinL", FIN, (0, -1, 0), .15, True)
    S.pod(clay, "FinL", [ROOT + (-.28, -.10, .52), ROOT + (.06, .0, .02), ROOT + (-.22, .18, -.46)], [(.20, .22), (.46, .44), (.18, .20)], (0, 1, 0), ORANGE, twin=True)
    for s in (1, -1):                                       # the tail: a double veil
        veil(clay, "Tail2", [[LINE[12] + A(p) * (s, 1, 1) for p in q] for q in TAIL], (0, -1, 0), .12)


def sculpt(b, clay):
    head(b, clay)
    body(clay)
    fins(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    f = b.head
    S.back(b)
    K.spark(b, f.at(EYES), f.R @ LOOK, .044)
    d, m, l = X.tones("gold")
    for c, t, r in ((LINE[7] * .5 + LINE[8] * .5, WAY[7], .92), (LINE[10], WAY[10], .60), (LINE[11] * .8 + LINE[12] * .2, WAY[11], .44)):           # gold bands round its tail
        u = X.unit(A((0, -t[2], t[1])))
        b.put("Tail" if r > .8 else "Tail2", K.sleeve(c - t * .12, c + t * .12, u, r * .96, r * 1.14, [d, m, l, d], ((0, -.05), (.12, .08), (.88, .08), (1, -.05)), .5), studs=False)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
