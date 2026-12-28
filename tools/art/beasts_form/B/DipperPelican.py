"""DipperPelican, version B: a maw pelican, heavy and hunched on broad webbed feet. Its silhouette is the beak: twice as long as the head, broad as a spade, with a saw of teeth, and under it the
throat sack, an open bowl of violet skin with stars in it and the Big Dipper on its side. A strong neck in an S with a dark ruff, wings half raised like a cloak over its catch.
Finely cut are only its things: the band round the beak, the belt with the bag for its star charts, the rings on its feet; the stars are light.
    python tools/art/turn.py tools/art/beasts_form/B/DipperPelican.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _birds as W  # noqa: E402
import _blocks as K  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE = "DipperPelican", "round", 1.0, 1.0, 3.6
RISE, FACE = .14, 6.6
CLOSE = [("LegL", 4.0, 12, 50), ("Body", 5.4, 10, 150), ("Bag", 4.4, 4, 14), ("WingL", 6.0, 8, 10), ("Jaw", 4.6, 4, 90)]
POSE = {"WingL": (0, -30, 0), "WingR": (0, 30, 0), "LegL": (24, 0, 0), "LegR": (-20, 0, 0), "Neck": (8, 0, 0), "Head": (8, 0, 20), "Tail": (12, 0, 0), "Jaw": (-14, 0, 0)}
SHADE = .75
SNOW = K.fur((250, 248, 255), (230, 226, 244), (192, 180, 224), (134, 118, 184))
WHITE, LILAC, SHADY = SNOW(.40), SNOW(), SNOW(-.40)
VIOLET = ((164, 108, 246), (124, 74, 214), (80, 44, 160))
DUSK = ((120, 74, 206), (86, 48, 168), (54, 28, 116))
NIGHT = ((74, 46, 150), (50, 28, 112), (30, 16, 76))
ORANGE = ((255, 190, 84), (250, 156, 50), (200, 92, 34))
SUN = ((255, 226, 124), (255, 204, 86), (232, 146, 48))
RUST = ((226, 110, 50), (196, 78, 38), (136, 44, 34))
IRON = ((110, 62, 170), (74, 40, 126), (44, 22, 82))
PIT = ((90, 34, 40), (70, 24, 34), (50, 16, 26))
TOOTH = ((255, 254, 248), (246, 244, 240), (208, 202, 214))
LIGHT = (255, 236, 140)
P, HEAD_K, TILT, HINGE, GAPE = A((0, -1.38, 6.38)), 1.22, 4, A((0, -.36, -.14)), 26
LOOK, EYES, LID = X.unit((.70, -.71, .06)), A((.48, -.36, .20)), (.36, .25, VIOLET[1])
LEGS = {"L": (1, -.30), "R": (-1, .22)}


def prepare(b, clay):
    W.start(b, clay, sys.modules[__name__], keep=("JawGlow", "Stars"))


def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, WHITE, rows=[(.58, -.24, .34, .34, .28, .12), (.28, -.36, .50, .50, .39, .16), (-.12, -.36, .57, .55, .42, .16), (-.42, -.28, .52, .47, .33, .13), (-.60, -.18, .44, .33, .23, .09)])
    K.cheeks(f, LILAC, "beak", wide=1.08)
    # the beak: long, low and broad, broadest before its end like a spade; a keel along its top, a hook at its tip
    W.bill(f, ((-.44, .17, .30, .32), (-1.00, .13, .215, .34), (-1.70, .07, .165, .40), (-2.30, .01, .140, .42), (-2.78, -.01, .135, .34), (-3.10, .0, .155, .22), (-3.36, -.16, .125, .13), (-3.36, -.60, .035, .04)),
           (ORANGE, ORANGE, ORANGE, ORANGE, ORANGE, RUST, RUST), hole=(A((.275, -1.06, .27)), PIT))
    clay.tube("Head", [f.at(q) for q in ((0, -.50, .47), (0, -1.10, .35), (0, -1.90, .22), (0, -2.76, .13), (0, -3.10, .12))], [(.07, .12), (.09, .14), (.085, .12), (.075, .10), (.05, .08)], (1, 0, 0), SUN)
    for i in range(6):                                      # the saw: broad teeth of three sizes
        q, x = (.30, .38, .26, .40, .30, .36)[i], (.345, .365, .385, .395, .385, .345)[i]
        p = A((x - .035, -.86 - .34 * i, -.08))
        clay.lock("HeadFace", [f.at(p + (0, 0, .06)), f.at(p + (.01, -.02, -q * .45)), f.at(p + (.02, -.05, -q))], f.R @ A((1.0, 0, 0)), .095 * HEAD_K, .055 * HEAD_K, (TOOTH,), slim=(1, .55), twin=True)
    W.eye(f, sys.modules[__name__], WHITE, VIOLET, PIT, -14, 1.10)
    K.brow(f, WHITE, ((.08, -.66, .50), (.30, -.58, .55), (.62, -.26, .64), (.80, .16, .74)), .18, .11)
    for x, z, long, w in ((0, .46, 1.62, .30), (.18, .34, 1.46, .27), (.32, .12, 1.18, .24)):       # a crest of violet blades with burning ends
        W.plume(f, A((x, .30, .36 - x * .5)), (x * 1.5, 1.0, z), long, w, (VIOLET, DUSK, ORANGE), up=(x * 2, -.5, 1), bend=-.10)
    pouch(b, clay)


def pouch(b, clay):
    """the lower beak: a broad rail in one piece from corner to corner, and between its sides the sack, an open bowl with a dark inside"""
    j, C = b.jaw, K.BM.load(os.path.join(K.ART, "beasts", PID + ".py"), PID)
    y, half = A((-.24, -.58, -1.02, -1.55, -2.15, -2.65, -2.95)), A((.20, .54, .68, .70, .56, .36, .20))
    deep = A((.16, .56, 1.08, 1.44, 1.18, .62, .20))
    bowl, outside = C.sack(y, half - .02, deep - .02, np.full(7, -.17), .10, 6)
    skin = F.bare([(A([j.at(p) for p in bowl[0]]), bowl[1])])
    low = [np.clip((5.9 - q.mean(0)[2]) / 1.9, 0, 1) for q in skin.q]
    skin.c = [A(NIGHT[2] if outside <= i < 2 * outside else F.ramp([(0, VIOLET[1]), (.55, DUSK[1]), (1, NIGHT[1])], low[i]), float) for i in range(len(skin.q))]
    b.put("Jaw", skin, studs=False)
    rail = [A(q) for q in ((.30, -.26, -.17), (.55, -.60, -.17), (.69, -1.10, -.17), (.65, -1.80, -.17), (.42, -2.56, -.17), (0, -3.04, -.17))]
    clay.tube("Jaw", [j.at(q) for q in rail] + [j.at(q * (-1, 1, 1)) for q in rail[-2::-1]], [(.115 * HEAD_K, .125 * HEAD_K)] * 11, j.R @ A((0, 0, 1.0)), ORANGE)
    for i, q in enumerate((.26, .34, .28, .34)):
        p = A(((.645, .59, .50, .385)[i], -1.36 - .40 * i, -.10))
        clay.lock("JawFace", [j.at(p + (0, 0, -.05)), j.at(p + (0, 0, q * .5)), j.at(p + (-.01, 0, q))], j.R @ A((1.0, 0, 0)), .088 * HEAD_K, .055 * HEAD_K, (TOOTH,), slim=(1, .55), twin=True)


def body(b, clay):
    # heavy and hunched: the back is the highest place, the breast hangs
    W.trunk(clay, ((1.76, 2.80, .66, .52, .30, 172), (1.20, 2.90, .96, .78, .34, 168), (.58, 3.08, 1.16, .98, .36, 160), (.0, 3.34, 1.22, 1.06, .36, 148), (-.42, 3.74, 1.10, .98, .34, 132), (-.66, 4.20, .84, .76, .30, 106)),
            (SHADY, LILAC, LILAC, LILAC, WHITE, WHITE))
    clay.tube("Body", [(.46, -.02, 4.42), (.88, -.10, 4.14), (.96, .06, 3.66), (.82, .30, 3.26)], [(.20, .14), (.44, .30), (.44, .28), (.20, .14)], (1, 0, .2), LILAC, twin=True)
    for y, z, rx, rz, way, count, step, long, tones in ((1.02, 3.02, 1.00, .84, (0, .88, -.47), 5, 40, 1.20, (LILAC, WHITE)), (.42, 3.26, 1.18, 1.04, (0, .87, -.49), 5, 40, 1.20, (NIGHT, DUSK)), (-.16, 3.70, 1.18, 1.10, (0, .76, -.65), 5, 38, 1.15, (DUSK, VIOLET))):
        W.row(clay, "Body", (0, y, z), rx, rz, W.half(count, step), long, tones, way)
    W.breast(clay, ((3.40, 3, .64), (3.90, 3, .60)), 1.0, ((LILAC, WHITE),), y0=-.3)
    # the neck in one piece, a round of violet lances at its foot
    W.neck(clay, "Neck", ((0, -.56, 3.80), (0, -.56, 4.30), (0, -.44, 4.85), (0, -.34, 5.40), (0, -.58, 5.94), (0, -1.06, 6.26), (0, -1.40, 6.36)), ((.74, .72), (.68, .68), (.60, .60), (.56, .55), (.56, .54), (.54, .52), (.48, .46)), WHITE)
    W.ruff(clay, (0, -.56, 4.74), .90, .92, W.half(8, 45, .5), .98, .44, (DUSK, VIOLET, VIOLET), flare=(.62, .34, .04), part="Neck", thick=.09)
    W.fan(clay, lambda H: H.fan((0, 1.85, 2.80), (0, 1, .10), 1.55, 5, W.ONE, spread=80, cover=W.ONE), (WHITE, ORANGE, VIOLET), (LILAC, WHITE))


def legs(b, clay):
    for tag, (s, dy) in LEGS.items():
        L, hip = "Leg" + tag, A((.66 * s, .35, 2.75))
        knee, heel, foot = hip + (.14 * s, -.40 + dy, -.70), hip + (.16 * s, .26 + dy, -1.45), hip + (.18 * s, -.14 + dy, -2.75)
        W.thigh(clay, L, s, hip, knee, (.70, .56), LILAC, ((.24, .60, .82, (LILAC, WHITE)),))
        W.shank(clay, L, s, (knee + (0, .08, .06), heel, foot + (0, 0, .26)), .235, ORANGE, SUN, 3)
        W.foot(clay, L, foot, ORANGE, IRON, long=1.24, w=.185, high=.34, hook=1.1, web=RUST)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    legs(b, clay)
    W.wing(clay, lambda H: H.wing((.80, -.10, 4.05), 4.7, W.ONE, W.ONE, fold=.40, lift=38, pitch=62, sweep_=6, size=1, chord=1.1),
           dict(flight=(WHITE, WHITE, ORANGE, VIOLET), over=(LILAC,), lead=(VIOLET,), under=(LILAC,), front=(WHITE,), arm=LILAC), arm=.23, n=(9, 7, 6, 7, 5))


def gear(b, clay):
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .040)
    W.lit(b, f, sys.modules[__name__], LIGHT)
    blue = (NIGHT[2], DUSK[1], (255, 206, 96))
    # a riveted band round the beak
    o, w, x = f.at((0, -1.72, .075)), f.R @ A((0, -1.0, 0)), A((1.0, 0, 0))
    y = np.cross(w, x)
    ring = lambda a, g: X.square(o + w * a, x, y, .415 * HEAD_K + g, .205 * HEAD_K + g, .11)                     # noqa: E731
    put("Head", X.rings([ring(-.17, -.12), ring(-.17, .03), ring(-.11, .08), ring(-.07, .04), ring(.07, .04), ring(.11, .08), ring(.17, .03), ring(.17, -.12)],
                        [blue[0], (255, 206, 96), (246, 178, 48), DUSK[1], (246, 178, 48), (255, 206, 96), blue[0], blue[0]], loop=True))
    for s in (-1, 1):
        put("Head", X.stud(o + A((s * (.415 * HEAD_K + .04), 0, 0)), (s, 0, 0), .075, "gold"))
    # the belt round the breast and the bag for its star charts, two rolls look out of it
    put("Bag", W.band((0, .02, 3.32), 1.40, 1.30, 58, .28, "leather", "gold"))
    y0 = min(clay.hit("Body", (e, -.3, z), (0, -1, 0))[1] for e in (-.4, 0, .4) for z in (2.7, 3.1)) + .04
    ro = lambda q, k: X.square(A((0, q, 2.74)), x, A((0, 0, 1.0)), .52 * k, .40 * k, .12)                        # noqa: E731
    put("Bag", X.rings([ro(y0 + .10, .94), ro(y0 - .02, 1), ro(y0 - .34, 1), ro(y0 - .42, .90)], [NIGHT[1], VIOLET[1], VIOLET[1]]))
    put("Bag", X.plate((0, y0 - .43, 3.14), (0, -1, .08), (0, 0, -1), .54, .52, blue, .06, .30, ridge=False), X.stud((0, y0 - .50, 2.70), (0, -1, 0), .11, "gold", 8))
    for s in (-1, 1):
        put("Bag", X.rings(*X.turned((.22 * s, y0 - .20, 3.22), (.10 * s, 0, 1), [(-.2, .10), (.14, .10), (.14, .06), (.08, .05)], [(214, 180, 130), (255, 240, 206), (196, 150, 100)], 8)))
    for tag, (s, dy) in LEGS.items():                       # a golden ring with a violet stone over each foot
        hip = A((.66 * s, .35, 2.75))
        heel, foot = hip + (.16 * s, .26 + dy, -1.45), hip + (.18 * s, -.14 + dy, -2.75)
        o = heel * .40 + foot * .60
        put("Leg" + tag, W.hoop(o, heel - foot, .27, .12, .10, n=8), *X.jewel(o + (0, -.36, 0), (0, -1, 0), .12, (150, 96, 255), "gold", 8))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
