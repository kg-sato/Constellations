"""SaucerSquid, version B: the mothership is alive. Its head is one closed bell, the eight arms are one closed piece each; brow, beak, saucer, lanterns, plates and blades are
the carved ones, for they are its things. One great eye that looks, between two heavy lids.
    python tools/art/turn.py tools/art/beasts_form/B/SaucerSquid.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _soft as S  # noqa: E402
from _blocks import A, F, X, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "SaucerSquid", "slit", 1.0, 1.0, 4.6, .07
FACE, HEAD, AIM = 5.6, "Body", (0, -.6, .2)
CLOSE = [("Tentacle1", 5.0, 6, 40), ("Body", 6.0, 10, 150), ("Crown", 8.0, 24, 30), ("Tentacle5", 4.6, 6, 10), ("Body", 6.4, 6, 60, (0, 0, -1.6))]
POSE = {"Tentacle1": (0, 0, 12), "Tentacle2": (0, 0, -12), "Tentacle5": (10, 0, 0), "Tentacle8": (-10, 0, 0), "FinL": (0, 14, 0), "FinR": (0, -14, 0), "Jaw": (12, 0, 0)}
SHADE = .75
HIDE = K.fur((170, 144, 255), (100, 74, 204), (54, 38, 130), (28, 20, 78))
DEEP = K.fur((112, 90, 210), (62, 44, 150), (34, 24, 92), (18, 12, 54))
BELLY = ((92, 74, 176), (58, 44, 132), (34, 24, 88))
LIGHT, NIGHT = (60, 255, 160), (16, 12, 44)
mix = K.BM.load(os.path.join(K.ART, "beasts_mix", "SaucerSquid.py"), "mix_squid")       # its great eye, the places of its lamps and arms
BELL = [(0, 0, 3.40), (0, 0, 3.80), (0, -.02, 4.35), (0, .0, 5.0), (0, .06, 5.80), (0, .14, 6.60), (0, .16, 7.15)]
WIDE = [(.80, .78), (1.20, 1.14), (1.24, 1.14), (1.48, 1.38), (1.88, 1.73), (1.96, 1.83), (1.62, 1.54)]


def prepare(b, clay):
    K.X.eyes = mix.great_eye
    near = lambda mid: np.linalg.norm(mid - mix.EYE_AT - mix.LOOK * .4) < .75                                    # noqa: E731
    X.drop(b, "BodyGlow", lambda mid, col: near(mid) or mid[2] > 4.8 and abs(mid[0]) > .5)
    X.drop(b, "BodyFace", lambda mid, col: near(mid))
    X.drop(b, "Body", lambda mid, col: max(col) < 125 and abs(mid[0]) > .9 and mid[2] > 4.9)
    for n, p in b.pet.parts.items():
        if n == "Body" or n.startswith("Tentacle") and not n.endswith("Glow"):
            empty(p, True)
        elif not n.startswith("Lid"):
            p.uvs = [False] * len(p.uvs)
    x = A((1.0, 0, 0))
    for tag in "LR":                                        # one eye, so both lids are the whole lid, one in the place of the other: two halves gape while they are not quite shut
        p = b.pet.parts["Lid" + tag]
        empty(p)
        b.put("Lid" + tag, X.rings([X.ring_of(16, mix.EYE_AT + mix.LOOK * z, x, np.cross(x, mix.LOOK), r) for r, z in ((.90, .36), (.92, .63), (.80, .69))], [HIDE(-.2)[2], HIDE()[1], HIDE(.1)[1]]), studs=False)
        p.offs = [tuple(mix.LOOK)] * len(p.verts)


def sculpt(b, clay):
    # ---- the head in one closed bell, a swelling over the eye, on each cheek and each flank
    S.hood(clay, "Body", BELL, WIDE, [DEEP(), DEEP(.2), S.blend(DEEP, HIDE, .6)(), HIDE(-.10), HIDE(.05), HIDE(.15)])
    clay.tube("Body", [(.10, -1.72, 6.42), (.86, -1.60, 6.62), (1.56, -1.06, 6.74), (1.98, -.20, 6.70)], [(.16, .10), (.34, .26), (.36, .26), (.16, .08)], (.4, -1, .2), HIDE(.30), twin=True)
    clay.tube("Body", [(.52, -1.40, 4.56), (1.12, -1.30, 4.74), (1.58, -.78, 4.98), (1.66, -.10, 5.16)], [(.16, .08), (.36, .24), (.36, .24), (.14, .06)], (.6, -1, 0), HIDE(.10), twin=True)
    clay.tube("Body", [(1.40, .30, 5.10), (1.72, .46, 5.62), (1.80, .60, 6.16), (1.66, .70, 6.66)], [(.16, .06), (.50, .24), (.50, .24), (.18, .08)], (1, .3, 0), HIDE(.20), twin=True)
    # ---- the arms: one piece each, dark towards the blade
    for i, (g, pts, r) in enumerate(mix.ARMS):
        g = np.radians(g)
        d, t = A((np.sin(g), -np.cos(g), 0)), A((np.cos(g), np.sin(g), 0))
        line = A(F.curve([d * o + t * q + (0, 0, z) for o, z, q in pts], 11), float)
        way = np.gradient(line, axis=0)
        way /= np.linalg.norm(way, axis=1, keepdims=True)
        out = np.cross(way, t)
        out *= np.sign((out * A((0, 0, 1.0)) + out * d * .4).sum(1))[0] or 1
        S.arm(clay, "Tentacle%d" % (i + 1), line, np.interp(np.linspace(0, 1, 12), [0, .12, .6, 1], [r, r * .98, r * .56, r * .30]), lambda k: -out[k], lambda k: S.blend(HIDE, DEEP, min(1, k / 8)),      # noqa: B023
              BELLY, None, cups=(), flat=.92)


def gear(b, clay):
    for s in (1, -1):                                       # lamps in a bow from the brow to the back
        for g, z, q in mix.LAMPS:
            g = np.radians(g)
            o = A((np.sin(g) * s, -np.cos(g), .06))
            p = clay.hit("Body", (0, .05, z), o)
            b.put("Body", X.stud(p - o * .03, o, q + .12, ((30, 22, 80), (44, 32, 110), (78, 60, 160)), 6, .5), studs=False)
            b.put("BodyGlow", X.stud(p + o * .05, o, q, (LIGHT,) * 3, 6, .5), studs=False)


if __name__ == "__main__":
    S.main(sys.modules[__name__])
