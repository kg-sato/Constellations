"""SingularitySerpent, version B: the world serpent that stands upright as a ring round a small black hole and looks at you over its own gate. The ring is one closed piece in each part, made
of broad armoured rings, gold, gold and black, violet on its inner side; large plates on the flanks of the gold ones, windows of light in the black ones, a crest of blades whose tips burn.
Finely cut are only its things: the crown, the hole with its disc, the double axe at the end of its tail.
    python tools/art/turn.py tools/art/beasts_form/B/SingularitySerpent.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _scaled as S  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "SingularitySerpent", "slit", .80, 1.1, 4.4, .07
FACE = 5.8
CLOSE = [("Body", 7.4, 4, 0), ("Tail2", 5.0, 6, -30), ("Head", 5.6, 24, 150), ("Body", 7.4, 10, 90), ("Tail3", 4.0, 6, -20)]
POSE = {"Head": (6, 0, 16), "Jaw": (-18, 0, 0), "Tail": (0, -6, 0), "Tail2": (0, -8, 0), "Tail3": (0, -10, 0)}
SHADE = .75
SUN = K.fur((255, 236, 150), (248, 192, 74), (198, 126, 42), (128, 74, 34))
BRIGHT, GOLD, BRASS = SUN(.42), SUN(), SUN(-.45)
NIGHT = K.fur((112, 94, 164), (62, 48, 102), (36, 26, 64), (22, 14, 40))
COAL, BLACK, DEEP = NIGHT(.42), NIGHT(), NIGHT(-.5)
BELLY = ((150, 108, 230), (108, 66, 192), (70, 38, 134))
BONE = ((255, 254, 240), (252, 244, 222), (208, 194, 164))
GUM, MAW = ((196, 62, 160), (160, 40, 130), (106, 22, 90)), ((118, 28, 102), (88, 18, 76), (56, 10, 50))
PIT = ((26, 16, 48), (18, 10, 34), (12, 6, 22))
LIGHT = (190, 120, 255)
SHINE = (LIGHT,) * 3
P, HEAD_K, TILT, HINGE, GAPE = (.02, -1.80, 7.12), 1.36, 9, (0, -.26, -.20), 30
EYES, LOOK, EYE_S = A((.56, -.72, .24)), X.unit((.56, -.82, .08)), 1.15
C = A((0, .25, 4.35))
_a = np.radians((38, 78, 118, 158, 198, 238, 270, 292))
LINE = F.curve([(.10, -1.45, 7.00), (.66, -.75, 7.50), *np.c_[C[0] + 3.0 * np.sin(_a), C[1] + A((.15, .30, .35, .30, .20, .05, -.15, -.60)), C[2] + 3.0 * np.cos(_a)], (-2.62, -1.75, 6.05), (-2.02, -2.65, 6.0)], 37)
WIDE = np.interp(range(38), (0, 3, 8, 18, 28, 37), (.62, .74, .88, .84, .58, .20))
PARTS = [("Body", 0, 19), ("Tail", 19, 26), ("Tail2", 26, 32), ("Tail3", 32, 37)]
OUT = [X.unit((q - C) * (1, .15, 1)) for q in LINE]
END = X.unit(LINE[37] - LINE[35])


def prepare(b, clay):
    axe = lambda m, c: (m - LINE[37]) @ END > -.25                                                             # noqa: E731
    S.start(b, clay, P, HEAD_K, TILT, GAPE, HINGE, EYES, LOOK, EYE_S, EYE, (38, 28, 62), ("Hole", "HoleGlow", "Disc", "DiscGlow"), {"Tail3": axe, "Tail3Glow": axe})


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    S.face(b, "serpent", GOLD, BRIGHT, GUM, MAW, DEEP, wide=1.24, high=1.02, long=1.13, crown=BLACK, below=BLACK)
    S.eye(b, clay, EYES, LOOK, EYE_S, GOLD, GOLD, DEEP, PIT, ((.12, -1.22, .32), (.30, -1.0, .47), (.64, -.64, .60), (.96, -.06, .66)), BRIGHT, fall=-17, slant=-15, wide=.15, thick=.09)
    S.nose(f, -1.87, .165, .125, BRIGHT, PIT, .10)
    S.pod(clay, "Head", [LINE[0] + (0, -.55, -.02), LINE[0], (LINE[0] + LINE[1]) / 2, LINE[1] + (LINE[1] - LINE[0]) * .3], [(.56, .56), (.64, .64), (.64, .66), (.56, .58)], OUT[1], GOLD)
    up = f.R @ A((0, -.4, 1.0))
    S.horn(clay, "Head", [f.at(p) for p in ((.44, .06, .40), (.86, .66, .74), (1.24, 1.30, 1.20), (1.16, 1.55, 2.00))], up, .32, (DEEP, BLACK, COAL, GOLD, BRIGHT), twin=True)
    S.horn(clay, "Head", [f.at(p) for p in ((.84, .18, .08), (1.42, .70, .06), (1.72, .98, .46))], up, .22, (DEEP, BLACK, GOLD), m=5, twin=True)
    S.blade(clay, "Head", f.at((.86, .20, -.26)), f.R @ X.unit((.5, .75, -.55)), f.R @ A((0, 1.0, 0)), 1.05, .23, .10, (BRASS, GOLD, BRIGHT), twin=True, lean=.3)
    S.pod(clay, "HeadGlow", [f.at((1.02, .10, z)) for z in (-.22, .02, .26)], [(.012, .03), (.11, .08), (.012, .03)], f.R @ A((1.0, -.2, .1)), SHINE, "dia", twin=True)
    for p, d, q in (((.36, -.56, -.44), (.45, .75, -.75), .72), ((.25, -1.12, -.40), (.3, .7, -.8), .52)):         # a beard of golden blades
        S.blade(clay, "Jaw", j.at(p), f.R @ X.unit(d), f.R @ A((0, 1.0, 0)), q, q * .25, .08, (BRASS, GOLD, BRIGHT), twin=True, lean=.3)
    up = j.R @ A((0, 0, 1.0))                               # a forked tongue of light
    S.pod(clay, "JawGlow", [j.at(p) for p in ((0, -.30, -.18), (0, -.95, -.10), (0, -1.55, .04), (0, -1.90, .02))], [(.24, .06), (.21, .06), (.15, .05), (.12, .045)], up, SHINE)
    S.pod(clay, "JawGlow", [j.at(p) for p in ((.035, -1.84, .03), (.10, -2.10, -.04), (.22, -2.36, -.02))], [(.08, .045), (.06, .04), (.015, .02)], up, SHINE, "trap", twin=True)
    # a serpent's teeth (the owner, 30 December: "Teeth are not from a serpent"): two long fangs above that bend back, out of a fold of gum, two small ones below, no row
    S.horn(clay, "HeadFace", [f.at(p) for p in ((.265, -1.54, -.10), (.285, -1.68, -.42), (.29, -1.64, -.86), (.28, -1.42, -1.22))], f.R @ A((1.0, 0, 0)), .125 * f.k, (BONE,), tip=.06, m=7, twin=True)
    S.pod(clay, "HeadFace", [f.at(p) for p in ((.255, -1.46, -.15), (.272, -1.58, -.27), (.282, -1.655, -.40))], [(.115 * f.k, .115 * f.k), (.145 * f.k, .14 * f.k), (.128 * f.k, .125 * f.k)], f.R @ A((1.0, 0, 0)), GUM, twin=True)
    S.horn(clay, "JawFace", [j.at(p) for p in ((.21, -1.50, -.30), (.225, -1.60, -.06), (.22, -1.52, .16))], j.R @ A((1.0, 0, 0)), .075 * j.k, (BONE,), tip=.08, m=5, twin=True)


def body(clay):
    wide = [w * (.94 if i % 3 == 2 or i % 3 == 0 and i else 1.0) for i, w in enumerate(WIDE)]
    got = S.spine(clay, PARTS, LINE, [w * .94 for w in wide], wide, lambda i: (DEEP, BLACK, BELLY) if i % 3 == 2 else (BRIGHT, GOLD, BELLY), OUT, bands=1, step=.09, cut=.46)
    for q in got:
        i = q.i
        if i % 3 == 2:                                      # windows of light on both flanks of the black rings
            for s in (1, -1):
                p, r = q.mid + q.side * s * q.wide * .96, q.high
                S.pod(clay, q.part + "Glow", [p - q.way * q.long * .42, p, p + q.way * q.long * .42], [(.015, .04), (r * .42, .10), (.015, .04)], q.side * s, SHINE, "dia")
        elif i:                                             # a large plate on both flanks of the golden ones
            S.scales(clay, q, (90, -90), BRIGHT, wide=.66, long=1.02, thick=.085, lift=3, tip=.80)
        if i > 1 and i < 36:                                # the crest: great blades, middle ones and small ones, black and gold by turns; the great ones burn
            k = (1, .52, .74, .42)[i % 4]
            h = WIDE[i] * 1.42 * k
            S.blade(clay, q.part, LINE[i] + OUT[i] * WIDE[i] * .88, OUT[i], q.way, h, .30 * h ** .6, .12, (BRASS, GOLD, BRIGHT) if i % 2 else (DEEP, BLACK, COAL), q.part + "Glow" if k == 1 else None, lean=.62)


def sculpt(b, clay):
    head(b, clay)
    body(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .046)
    up = f.R @ X.unit((0, .10, 1))                          # the crown, forged from golden blades with set stones
    c = f.at((0, .06, .40))
    top = max((S.lay(clay, "Head", c + f.R @ A((np.sin(q) * g, -np.cos(q) * g, 0)), up)[0] - c) @ up for q in np.radians(np.arange(0, 360, 45)) for g in (.2, .60))
    c = c + up * (top - .10)
    d, m, l = X.tones("gold")
    put("Head", X.rings(*X.turned(c, up, [(0, .50), (0, .74), (.07, .80), (.13, .74), (.23, .74), (.29, .80), (.36, .72), (.36, .50)], [d, l, m, d, m, l, m, d], 12), loop=True))
    for i in range(8):
        a = np.pi / 4 * i
        o = X.unit(f.R @ A((np.sin(a), -np.cos(a), 0)))
        big = i % 2 == 0
        put("Head", X.scale(c + o * .69 + up * .28, o + up * -.12, up, .78 if big else .48, .23 if big else .17, "gold", .06))
        if i in (0, 1, 7, 2, 6):
            set_, stone = X.jewel(c + o * .76 + up * .18, o, .12 if i == 0 else .08, LIGHT, "gold", 6, up=up)
            put("Head", set_)
            put("HeadGlow", stone)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
