"""SkyChick, version B: a fierce young sky raptor, golden with sky-blue tips. A flat skull under brows like two blades, a heavy hooked beak, a bib of cream feathers, heavy talons,
wings half open as a threat. Finely cut are only its things: the cord with five claws and a sky stone, the leather ring with one blue feather on its right shank.
    python tools/art/turn.py tools/art/beasts_form/B/SkyChick.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _raptors as W  # noqa: E402
from _blocks import A, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE = "SkyChick", "round", 1.0, 1.0, 2.9
FACE = 4.0
CLOSE = [("LegL", 3.6, 12, 50), ("Body", 4.4, 6, 20), ("WingL", 5.0, 14, 30)]
POSE = {"WingL": (0, -30, 0), "WingR": (0, 30, 0), "LegL": (24, 0, 0), "LegR": (-20, 0, 0), "Head": (10, 0, 24), "Tail": (12, 0, 0), "Jaw": (-8, 0, 0)}
SHADE = .75
GOLD = K.fur((255, 226, 112), (252, 182, 42), (226, 130, 30), (166, 84, 26))
PLUME, WARM, SHADY = GOLD(), GOLD(.42), GOLD(-.40)
CREAM, TIP = K.fur((255, 250, 226), (250, 230, 184), (222, 180, 124), (176, 126, 84))(.2), K.fur((255, 236, 190), (240, 204, 140), (206, 154, 92), (160, 108, 66))()
SKY, BLUE = K.fur((156, 222, 255), (76, 176, 250), (42, 120, 222), (28, 76, 170))(), K.fur((110, 180, 255), (44, 118, 230), (28, 82, 190), (20, 54, 136))()
BEAK, IRON = ((255, 186, 74), (250, 146, 40), (206, 92, 22)), ((112, 72, 60), (76, 44, 38), (46, 26, 24))
SHANK = (((240, 132, 36), (222, 106, 26), (176, 74, 18)), BEAK, ((255, 206, 100), (255, 170, 60), (222, 116, 32)))
PIT, TONGUE, MOUTH = ((54, 26, 24), (42, 20, 20), (30, 14, 14)), ((252, 136, 130), (240, 104, 108), (190, 66, 76)), ((190, 60, 54), (166, 42, 42), (118, 26, 30))
P, HEAD_K = A((0, -1.55, 4.62)), 1.22
LOOK, EYES = X.unit((.66, -.74, .08)), A((.45, -.44, .15))
TRUNK = [(1.66, 2.62, .36, .32), (1.10, 2.62, .76, .64), (.36, 2.72, 1.00, .90), (-.40, 2.98, 1.02, .96), (-.94, 3.46, .86, .82), (-1.28, 4.02, .66, .64), (-1.44, 4.52, .56, .54)]


def prepare(b, clay):
    W.start(b, clay, P, HEAD_K, 0, (0, -.36, -.16), 24, EYES, LOOK, .31, .19, SHADY[1])
    b.wing = W.lay_wing((.62, -.45, 3.45), 4.4, fold=.30, lift=30, pitch=48, size=0)
    _, b.fan = K.laid(lambda H: H.fan((0, 1.40, 2.66), (0, 1, .26), 1.9, 5, [(0, (0, 0, 0)), (1, (0, 0, 0))], 74))


def head(b, clay):
    f, j = b.head, b.jaw
    leaf = lambda p, q, up, w, tones, **k: W.plume(clay, "Head", f.at(p), f.at(q), f.R @ A(up, float), w * HEAD_K, tones, **dict(dict(twin=True, thick=.06), **k))      # noqa: E731
    K.skull(f, PLUME, "beak", high=.98)
    K.cheeks(f, PLUME, "beak")
    clay.tube("Head", [f.at((0, .02, -.10)), f.at((0, .10, -.48))], [(.52, .54), (.58, .58)], (0, -1, .2), PLUME)
    W.beak(f, [(-.42, .11, .29, .27), (-.80, .16, .250, .240), (-1.14, .11, .190, .195), (-1.38, -.04, .130, .150), (-1.51, -.28, .075, .100), (-1.47, -.56, .014, .018)], [BEAK, BEAK, BEAK, IRON, IRON], holes=(-.80, .19, .085, .030, PIT))
    W.teeth(clay, f, "Head", [(.22, -.72, -.03), (.17, -1.00, -.02)], 0, BEAK, fang=.18, first=.5)
    W.beak(j, [(-.22, -.27, .27, .11), (-.72, -.24, .215, .095), (-1.06, -.22, .140, .070), (-1.30, -.23, .02, .02)], BEAK)
    j.add((0, -.62, -.135), (.150, .36, .02), tone=MOUTH, bev=0)
    j.add((0, -.60, -.115), (.085, .28, .03), (-3, 0, 0), TONGUE, bev=0)
    W.eye(clay, f, EYES, LOOK, PLUME, SHADY, PIT, (130, 236, 255), .92)
    K.brow(f, WARM, ((.08, -.82, .35), (.26, -.66, .45), (.56, -.30, .58), (.84, .16, .80)), .135, .085)
    leaf((.52, -.10, -.12), (.80, .50, -.22), (1, -.35, 0), .15, (WARM, WARM))
    # the crest: five broad feathers that sweep back
    for x, long, lift in ((0, 1.75, .62), (.20, 1.50, .46), (.36, 1.18, .28)):
        p, d = A((x, .08 + x * .3, .42 - x * .25)), X.unit((x * .9, 1, lift))
        leaf(p, p + d * long / HEAD_K, (x * 1.6, -.3, 1), .19, (PLUME, SKY, BLUE), bend=.06, twin=x > 0)


def body(b, clay):
    W.trunk(clay, TRUNK, (CREAM, CREAM, PLUME, PLUME, WARM, WARM))
    W.rows(clay, TRUNK, (1, 2, 3, 4), 9, (0, 104), 1.10, ((PLUME, WARM), (SHADY, WARM)), tip=.6)
    W.breast(clay, ((2.98, 3), (3.42, 4), (3.86, 3)), .46, ((CREAM, TIP),), long=.70)
    clay.tube("Body", [(.30, -.40, 3.50), (.72, -.44, 3.46), (.98, -.36, 3.44)], [(.30, .30), (.36, .34), (.22, .22)], (0, 0, 1), PLUME, twin=True)
    W.fan(clay, b.fan, (PLUME, SKY, BLUE), (WARM, WARM))
    for tag, s, dy in (("L", 1, -.16), ("R", -1, .16)):
        W.bird_leg(clay, tag, (.64 * s, .10, 2.45), (.76 * s, -.32 + dy, 1.73), (.76 * s, .40 + dy, 1.03), (.78 * s, -.02 + dy), (PLUME, PLUME, WARM), SHANK, IRON, s=.86, long=1.02, w=.165, high=.32, count=6)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    W.wing(clay, b.wing, (PLUME, BLUE), (PLUME,), (WARM,), (SHADY,), PLUME)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .038)
    # the cord round its neck: five claws, a sky stone in gold
    y, z, rx, rz = -1.17, 3.84, .74, .71
    d = W.way(TRUNK, 4)
    n = np.cross(d, W.SIDE)                                 # to the breast
    n = n if n[1] < 0 else -n
    leather, bone = X.tones("leather"), (250, 236, 210)
    put("Body", K.sleeve(A((0, y, z)) - d * .08, A((0, y, z)) + d * .08, n, rx, rz, [leather[0], leather[2], leather[1], leather[2], leather[0], leather[0]], ((0, -.05), (0, .05), (.3, .08), (.7, .08), (1, .05), (1, -.05)), .55))
    front = lambda x: clay.hit("Body", (x, y, z - .12), (0, -1, 0))                                            # noqa: E731
    for x in (-.44, -.24, .24, .44):
        o = front(x) + (0, -.09, .04)
        put("Body", X.claw([o, o + (x * .1, -.09, -.22), o + (x * .1, .0, -.50 + abs(x) * .3)], .095, bone, up=(1, 0, 0)))
    ring, stone = X.jewel(front(0) + (0, -.10, -.02), (0, -1, .05), .16, (92, 196, 255), "gold", 8, long=1.25)
    put("Body", ring, stone)
    # the leather ring with a feather on the right shank
    heel, foot = A((-.76, .56, 1.03)), A((-.78, .14, 0))
    o, way = heel * .62 + foot * .38, heel - foot
    dark, mid, light = leather
    put("LegR", X.rings(*X.turned(o, way, [(-.13, .18), (-.13, .29), (-.08, .33), (.08, .33), (.13, .29), (.13, .18)], [dark, light, mid, light, dark, dark]), loop=True), X.stud(o + (0, -.31, .02), (0, -1, 0), .09, "gold", 8))
    path = [o + (-.33 - .05 * t, .02 + .10 * t, .02 - .62 * t) for t in np.linspace(0, 1, 9)]
    put("LegR", X.tuft(path, np.tile((-1.0, 0, .1), (9, 1)), .12, .07, "feather", [(0, (28, 92, 214)), (.6, (70, 176, 255)), (1, (190, 236, 255))]))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
