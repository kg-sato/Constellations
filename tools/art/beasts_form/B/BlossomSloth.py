"""BlossomSloth, version B: the slowest thing in the forest, and nobody ever got past it. A hill of green moss on short pillars with a cherry tree on its back; two long arms that end in
scythes, one flung out, one leaned on; a pale face with a dark mask under a fringe of moss, long canines. Finely cut are its things: the tree with its flowers, the wreath, the silk
girdle with bow and bell, silk and gold on the claws.
    python tools/art/turn.py tools/art/beasts_form/B/BlossomSloth.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _brutes as B  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "BlossomSloth", "round", 1.0, 1.0, 4.0, .10
FACE = 5.6
CLOSE = [("ForeR", 5.0, 10, 40), ("Body", 6.4, 2, 0), ("ForeL", 5.4, 6, 10), ("ShinL", 4.6, 14, 35), ("Body", 8.0, 14, 150)]
POSE = {"LegL": (20, 0, 0), "ShinL": (-12, 0, 0), "LegR": (-18, 0, 0), "ArmL": (-14, 0, 0), "ForeL": (-10, 0, 0), "ArmR": (18, 0, 0), "Head": (6, 0, 16), "Jaw": (-10, 0, 0)}
SHADE = .75
MOSS = K.fur((190, 236, 136), (112, 186, 98), (60, 128, 80), (30, 78, 60))
LIME, GREEN, DEEP = MOSS(.50), MOSS(.06), MOSS(-.40)
FACE_ = K.fur((255, 252, 238), (248, 234, 202), (216, 184, 142), (166, 130, 104))
CREAM, SAND = FACE_(.20), FACE_(-.30)
MASK = ((98, 72, 84), (70, 50, 64), (46, 32, 44))
NOSE = ((84, 60, 72), (56, 38, 50), (36, 24, 34))
PIT = ((34, 20, 34), (24, 14, 26), (16, 10, 18))
GUM = ((196, 70, 100), (170, 52, 80), (118, 32, 56))
TONGUE = ((255, 150, 164), (246, 120, 140), (196, 78, 102))
SCYTHE = (((176, 124, 98), (140, 92, 76), (98, 60, 54)), ((246, 214, 166), (230, 190, 138), (176, 134, 98)), ((255, 244, 214), (250, 230, 190), (206, 176, 136)), ((255, 254, 246), (252, 242, 218), (216, 194, 162)))
NAIL = (SCYTHE[2], SCYTHE[3])
GLOW, SILK = (255, 120, 190), ((150, 24, 70), (226, 52, 104), (255, 140, 160))
UP = [[(0, .34, .95), (0, 1.25, 1.45), (0, 2.35, .85)], [(0, .36, 1.05), (0, 1.35, 1.60), (0, 2.60, .95)], [(0, .34, .95), (0, 1.25, 1.45), (0, 2.35, .85)]]
DOWN = [[(0, -.10, .70), (0, .20, 1.35), (0, .80, 1.78)], [(0, -.12, .75), (0, .22, 1.50), (0, .90, 1.93)], [(0, -.10, .70), (0, .20, 1.35), (0, .80, 1.78)]]
ARMS = {"L": ((1.50, -.32, 5.05), (3.05, -.60, 5.15), (4.45, -.95, 5.95), (.78, -.16, .62), (.60, -.72, -.36), UP), "R": ((-1.50, -.32, 5.05), (-2.75, -.20, 3.95), (-2.75, -1.10, 2.62), (0, -.24, -1), (0, 1, -.24), DOWN)}


def prepare(b, clay):
    B.shed(b, ("Tree", "Petals"), ("Body", "Fore"))
    for n in ("Body", "ForeL", "ForeR"):                    # silk and gold stay, moss, bib and the old claws go
        X.drop(b, n, lambda mid, col: not (col[0] > 1.35 * col[1] or col[0] > col[1] and col[2] < .5 * col[0]))
    B.face(b, clay, (0, -1.80, 6.12), 1.80, 12, (0, -.18, -.26), 22, (.38, -.80, .17), (.40, -.91, .06), NOSE[1], .37, .225)


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, CREAM, rows=B.APE["skull"], wide=.98, high=.94)
    K.cheeks(f, CREAM, rows=B.APE["cheek"], wide=.98)
    K.lips(f, CREAM, rows=B.APE["lip"], long=1.08)
    K.jaw(j, SAND, rows=B.APE["jaw"], wide=.86, high=.88, long=.96)
    f.add((0, -.58, -.235), (.38, .36, .02), tone=GUM, bev=0)
    j.add((0, -.56, -.262), (.36, .36, .03), tone=GUM, bev=0)
    # the mask: dark round the eyes, a stripe that runs from each down the cheek; a pale brow over it, a dark nose
    B.eyes(b, clay, MASK, SAND, NOSE, PIT, GLOW, -14, -13, 1.06)
    B.tube(f, [(.60, -.62, .06), (.72, -.38, -.08), (.76, -.10, -.26)], [(.10, .05), (.13, .06), (.05, .03)], (1, -.5, 0), MASK, twin=True)
    K.brow(f, CREAM, ((.05, -.94, .32), (.24, -.88, .41), (.54, -.68, .52), (.80, -.32, .55)), .13, .10)
    B.tube(f, [(0, -.90, .20), (0, -1.02, .07), (0, -1.02, -.07)], [(.11, .06), (.20, .11), (.13, .06)], (0, -1, .1), NOSE)
    B.nostrils(f, .100, .030, .050, .034, PIT, 10)
    B.fang(f, [(.29, -.94, -.16), (.31, -1.02, -.44), (.29, -.98, -.76)], .090, "HeadFace", slim=(1, .60))
    B.teeth(f, (.08, -1.00, -.17), (.17, -.99, -.17), 2, -.11, .044, "HeadFace")
    B.teeth(f, (.40, -.72, -.22), (.42, -.48, -.24), 2, -.14, .055, "HeadFace")
    B.fang(j, [(.22, -.92, -.30), (.23, -.98, -.10), (.22, -.94, .08)], .070, "JawFace", slim=(1, .60))
    B.teeth(j, (.34, -.70, -.28), (.38, -.44, -.27), 2, .12, .050, "JawFace")
    j.add((0, -.52, -.235), (.20, .32, .05), (-5, 0, 0), TONGUE, part="JawFace", bev=.04)
    # moss: a fringe that parts over the brow and falls beside the face, long locks over the crown
    for x, y, z, path, w in ((.18, -.30, .56, ((.16, -.26, .10), (.40, -.30, -.10)), .19), (.42, -.24, .54, ((.24, -.16, .02), (.48, -.10, -.42)), .21), (.56, -.06, .40, ((.28, -.12, -.16), (.40, -.10, -.78)), .23), (.60, .06, .10, ((.26, -.06, -.26), (.28, -.02, -.84)), .23)):
        q = [(x + a, y + d, z + e) for a, d, e in ((0, 0, 0), *path)]
        clay.lock("Head", [f.at(p) for p in q], f.R @ A((.5, -.8, .6)), w * f.k, .11, (GREEN, LIME), slim=(1, .60), twin=True)
    B.tuft(clay, "Head", [f.at((x, -.18, .57)) for x in (-.36, -.12, .12, .36)], ((0, .70, .10), (0, 1.36, -.30)), (0, .2, 1), .30, (GREEN, LIME), slim=(1, .64), thick=.11)


def sculpt(b, clay):
    head(b, clay)
    B.trunk(clay, ((1.05, 1.36, .94, .76, .20), (1.02, 1.84, 1.34, 1.02, .30), (.90, 2.52, 1.52, 1.14, .38), (.62, 3.30, 1.55, 1.16, .42), (.26, 4.10, 1.52, 1.12, .42), (-.24, 4.90, 1.44, 1.02, .36), (-.82, 5.54, .98, .84, .28), (-1.28, 5.90, .74, .68, .18)),
            (SAND, SAND, GREEN, GREEN, GREEN, GREEN))
    # the coat: three rows of long broad locks round back and flanks, a cream bib of two rows
    B.pelt(clay, "Body", (((0, .92, 2.62), 1.60, 1.18), ((0, .60, 3.66), 1.66, 1.22), ((0, .06, 4.70), 1.62, 1.12)), 1.62, ((GREEN, LIME), (GREEN, GREEN)), (0, .22, -1), n=10, reach=138, thick=.11)
    for y, z, xs, long in ((-.62, 4.08, (-.54, -.18, .18, .54), 1.06), (-1.10, 4.84, (-.66, -.33, 0, .33, .66), 1.12)):
        B.tuft(clay, "Body", [(x, y + .30 * x * x, z) for x in xs], ((0, -.06, -.52 * long), (0, .16, -long)), (0, -1, .1), .25, (CREAM, CREAM), slim=(1, .60))
    b.rings = []
    for tag, (s, e, w, way, palm, tips) in ARMS.items():
        x = 1 if tag == "L" else -1
        s, e, w, d, c = A(s), A(e), A(w), X.unit(way), X.unit(palm)
        B.arm(clay, tag, s, e, w, (.80, .58, .64, .46), (LIME, GREEN, DEEP), (GREEN, GREEN, MASK), bare=False)
        # moss that hangs from the arm like a curtain on both sides
        for part, a, z, ts, r, long in (("Arm" + tag, s, e, (.10, .42, .74), .56, 1.35), ("Fore" + tag, e, w, (.02, .32, .60), .50, 1.20)):
            t = X.unit(z - a)
            side = X.unit(np.cross(t, (0, 0, 1.0)))
            fall = X.unit(t * .45 + A((0, .06, -1 if t[2] < .2 else -.80)))
            for q in (1, -1):
                B.tuft(clay, part, [a + (z - a) * u + side * q * r + (0, 0, .20) for u in ts], (side * q * .16 + fall * long * .48, side * q * .10 + fall * long), side * q + (0, 0, .3), .32, (GREEN, LIME) if q > 0 else (GREEN, GREEN), slim=(1, .64), thick=.10)
        # a broad palm, three scythes in one long piece each
        v = X.unit(np.cross(d, c))
        v = v if v[0] * x > 0 else -v
        clay.tube("Fore" + tag, [w - d * .16, w + d * .10, w + d * .50, w + d * .80], [(.36, .28), (.48, .30), (.52, .30), (.42, .20)], -c, MASK)
        for u, pts in zip((-.36, 0, .36), tips):
            o = w + v * u + d * .46
            line = F.curve([o, *[o + v * (u * .22 * i + p[0]) + c * p[1] + d * p[2] for i, p in enumerate(pts, 1)]], 5)
            clay.tube("Fore" + tag, line, [(.145, .19), (.150, .20), (.135, .18), (.11, .145), (.075, .10), (.012, .02)], -c, [SCYTHE[0], SCYTHE[1], SCYTHE[2], SCYTHE[2], SCYTHE[3]], cut=.5)
            b.rings.append(("Fore" + tag, line[2], X.unit(line[3] - line[1]), c))
    for tag, x, y in (("L", 1, -.10), ("R", -1, .22)):
        k, w = A((1.22 * x, .30 + y, 1.25)), A((1.22 * x, .58 + y, .58))
        B.limb(clay, tag, (.88 * x, .82, 1.90), k, w, (.72, .56, .48), (LIME, GREEN, DEEP), bare=False)
        B.pelt(clay, "Shin" + tag, ((k + (0, .04, .14), .60, .60),), .84, ((GREEN, LIME),), (0, .12, -1), n=7, lift=9)
        B.foot(clay, "Shin" + tag, 1.28 * x, .18 + y, (-.42, 0, .42), .20, MASK, NAIL, wide=.62, long=1.32, high=1.12, hook=1.75)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _s14_tree as Y
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    f = b.head
    K.spark(b, b.eye, b.look, .046)                         # tree, girdle, bow and ribbons are the carved ones
    petal = [(0, (250, 90, 150)), (.45, (255, 164, 202)), (1, (255, 236, 244))]
    for i, (x, y, z, r) in enumerate(((0, -.52, .70, .33), (.38, -.44, .70, .25), (-.38, -.44, .70, .25))):        # a wreath of three flowers
        pet, hot = Y.blossom(f.at((x, y, z)), f.R @ A((x * .9, -.80, .62)), r * f.k, petal, GLOW, roll=20 * i)
        put("Head", pet)
        put("HeadGlow", hot)
    dark, mid, light = X.tones("gold")
    for part, p, t, c in b.rings:                           # a ring of gold on each scythe
        put(part, K.sleeve(p - t * .09, p + t * .09, -c, .145, .19, [light, mid, light, dark], ((0, -.05), (.15, .06), (.85, .06), (1, -.05)), cut=.5))
    y = clay.hit("Body", (0, 0, 2.36), (0, -1, 0))[1]       # the bell under the knot, a stone of cherry light on both sides
    put("Body", *X.bell((0, y - .36, 1.98), .30))
    for s in (1, -1):
        set_, stone = X.jewel(clay.hit("Body", (.74 * s, 0, 2.45), (0, -1, 0)) + (0, -.17, 0), (.2 * s, -1, 0), .17, GLOW, "gold", 8, long=1.15)
        put("Body", set_, stone)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
