"""RunetailSquirrel, version B "all blocks": the runner on the world tree. A lean red beast in full run: a wedge of a head with fat cream cheeks and two teeth like chisels, tall ears with
brushes, horns of living wood. Behind it a tail as large as a tree: three closed pieces that climb in a great S, under eight rounds of broad locks that lie over each other like the
branches of a fir, dark at the root and cream at the end. Leaves of light in rims of gold on shoulders, haunches and tail. Finely cut are only its things: the leaves, the belt with the
messenger's bag, the ring round its neck, the straps, the stones that circle the tail.
    python tools/art/turn.py tools/art/beasts_form/B/RunetailSquirrel.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _hunters as U  # noqa: E402
from _blocks import A, F, X, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "RunetailSquirrel", "slit", 1.0, 1.0, 3.0, .16
FACE = 5.6
CLOSE = [("ShinFL", 3.8, 14, 50), ("Body", 6.4, 14, 60), ("Tail2", 9.0, 8, 180), ("Head", 5.6, 6, 90)]
POSE = {"LegFL": (26, 0, 0), "ShinFL": (-20, 0, 0), "LegFR": (-24, 0, 0), "LegHL": (-22, 0, 0), "ShinHL": (18, 0, 0), "LegHR": (22, 0, 0), "Neck": (4, 0, 12), "Head": (6, 0, 14), "Jaw": (-14, 0, 0),
        "Tail": (0, 0, 8), "Tail2": (0, 5, 0), "Tail3": (0, 8, 0)}
SHADE = .75
FUR = K.fur((255, 172, 84), (230, 108, 42), (168, 62, 34), (96, 34, 32))
LIGHT, COAT, LOW = FUR(.45), FUR(.04), FUR(-.28)
WINE = ((150, 54, 40), (118, 38, 32), (76, 24, 26))
SOOT = [((92, 58, 60), (64, 38, 42), (40, 22, 28)), ((78, 48, 52), (52, 30, 36), (32, 18, 24))]
CREAM = [((255, 246, 222), (250, 232, 200), (212, 182, 150)), ((248, 226, 190), (236, 206, 164), (190, 152, 116))]
WOOD = ((168, 116, 80), (126, 80, 58), (78, 48, 42))
PIT = ((36, 18, 24), (26, 12, 18), (18, 8, 12))
MINT = ((120, 255, 170),) * 3
GOLDEN = ((255, 218, 110), (246, 182, 52), (186, 116, 32))
METAL, LEATHER = ((168, 98, 26), (246, 178, 48), (255, 226, 126)), ((62, 38, 40), (112, 66, 52), (170, 112, 80))
RAMP = [(0, (126, 42, 32)), (.18, (190, 70, 30)), (.45, (240, 126, 42)), (.72, (252, 178, 80)), (.90, (252, 218, 156)), (1, (248, 236, 208))]
LEAVES = [(0, (18, 104, 84)), (.45, (54, 190, 118)), (1, (190, 255, 176))]
T = dict(light=CREAM[0], coat=COAT, cheek=CREAM[1], jaw=CREAM[1], nose=SOOT[0], pit=PIT, gum=((176, 48, 66), (142, 34, 52), (98, 22, 38)), tongue=((255, 150, 140), (238, 116, 112), (188, 78, 82)), tooth=CREAM[0])
LEG = 1.06
LEGS = {"FL": ((.88, -1.25, 2.55), (1.16, -1.55, 1.55), (1.16, -2.72, .95), (1.18, -3.30)), "FR": ((-.88, -1.25, 2.55), (-1.16, -.55, 1.52), (-1.12, -.90, .72), (-1.14, -1.22)),
        "HL": ((.78, 1.60, 2.95), (1.20, .75, 1.85), (1.14, 1.95, 1.12), (1.18, 1.62)), "HR": ((-.78, 1.60, 2.95), (-1.20, 1.30, 1.75), (-1.14, 2.75, 1.20), (-1.18, 2.62))}
# a wedge of a head: a short narrow snout, cheeks as fat as if there were nuts in them
ROWS = dict(skull=[(.44, -.16, .50, .42, .34, .11), (.06, -.26, .57, .53, .39, .14), (-.34, -.24, .54, .51, .32, .12), (-.66, -.17, .39, .37, .21, .09), (-1.02, -.13, .26, .27, .15, .06), (-1.28, -.08, .18, .20, .12, .05)],
            cheek=[(-.92, (.10, .27), -.22, .0, .06), (-.52, (.10, .60), -.42, .09, .12), (-.06, (.10, .82), -.52, .14, .16), (.26, (.10, .68), -.42, .08, .13)],
            jaw=[(-.04, -.48, -.20, .36, .34, .08), (-.50, -.46, -.23, .31, .28, .07), (-.94, -.42, -.23, .22, .20, .05), (-1.12, -.38, -.23, .15, .14, .04)],
            lip=[(-1.27, (.02, .185), -.16, .02, .05), (-1.02, (.02, .30), -.20, .02, .06), (-.70, (.06, .42), -.27, -.02, .07), (-.44, (.08, .52), -.34, -.10, .06)])
MOUTH = dict(nose=(-1.31, .115, .115, .075), ledge=(-1.24, .180, .10, .09), hole=(.060, -1.375, .115), split=(-1.285, -.03, .060), pad=None, palate=(-.76, -.175, .20, .40), floor=(-.60, -.225, .19, .42),
             front=(-1.20, -.14), tongue=(.14, -.52, .32, -.86, .12), rows=(((.27, -.92, -.215), (.36, -.56, -.29)), ((.185, -.88, -.195), (.25, -.46, -.195))))
LEAF = [(0, .54), (.20, .30), (.27, .02), (.20, -.26), (0, -.46), (-.20, -.26), (-.27, .02), (-.20, .30)]      # the outline of a leaf of light
LINE = F.curve([(0, 2.05, 3.05), (.10, 3.30, 2.85), (.55, 4.70, 3.60), (1.00, 5.25, 5.30), (.65, 4.75, 7.20), (-.45, 3.75, 8.90), (-1.05, 3.20, 10.5), (-.60, 3.45, 11.8), (.80, 3.95, 12.75), (2.50, 4.40, 12.70), (3.75, 4.65, 11.75),
                (4.10, 4.70, 10.6)], 36)
FAT = np.interp(np.arange(37), [0, 3, 7, 11, 16, 20, 24, 28, 32, 36], [.55, .95, 1.50, 2.05, 2.45, 2.35, 1.90, 1.40, .90, 0])
WHERE = lambda i: "Tail" if i < 12 else "Tail2" if i < 22 else "Tail3"                                           # noqa: E731


def prepare(b, clay):
    from beasts import _gear as G
    for n, p in b.pet.parts.items():
        if not n.startswith("Lid") and n != "Stones":       # the stones that circle the tail stay
            empty(p)
    b.head, b.jaw = U.heads(b, clay, "Head", (0, -2.90, 3.62), 1.62, (0, -.24, -.22), 34, (.395, -.62, .235), (.56, -.82, .10), SOOT[0][1], (9, 0, 0), wide=.26, high=.145)
    _, side, front = G.ways(LINE, (1, 0, 0))
    b.ways = side, np.where((front @ (0, -1, .35) < 0)[:, None], -front, front)                                   # across the tail, and towards the head


def head(b, clay):
    h, j = b.head, b.jaw
    U.face(h, j, T, "snout", rows=ROWS, bite=MOUTH, teeth=3, fangs=False)
    U.eyes(h, COAT, WINE, SOOT[0], PIT, s=.70, slant=-19)
    U.brow(h, LIGHT, ((.03, -.92, .29), (.18, -.76, .40), (.44, -.46, .525), (.68, -.04, .60)), .115, .080)
    U.stroke(h, [(0, -.76, .385), (0, -.30, .572), (0, .16, .590)], .080, (0, -.25, 1), WINE, ends=(.5, 1))                 # the dark stripe of a squirrel begins on its brow
    # the drill teeth: two chisels as long as the head is high, a groove of light in each; two short ones below
    for x in (1, -1):
        c = [A((.098 * x, y, z)) for y, z in ((-1.18, -.08), (-1.27, -.40), (-1.27, -.74), (-1.20, -1.04))]
        h.tube(c, [(.092, .075), (.095, .075), (.090, .065), (.075, .022)], (0, -1, 0), T["tooth"], part="HeadFace", n=4)
        h.tube([p + (0, -.062, 0) for p in c[:3]] + [c[3] + (0, -.03, .06)], [(.016, .02), (.026, .02), (.024, .02), (.012, .02)], (0, -1, 0), MINT, part="HeadGlow", n=4)
        j.tube([(.072 * x, -1.04, -.24), (.072 * x, -1.09, -.05), (.070 * x, -1.07, .10)], [(.064, .05), (.064, .045), (.050, .02)], (0, -1, 0), T["tooth"], part="JawFace", n=4)
    U.stroke(h, [(.490, -.66, -.06), (.640, -.42, -.10), (.760, -.20, -.14)], .046, (1, -.5, .10), MINT, True, "HeadGlow", ends=(.35, .35))      # war paint of light on its cheeks
    for i, (z, long) in enumerate(((.02, .78), (-.20, .92), (-.38, .70))):                                       # hair of the cheeks, laid back
        a = A((.56 - .03 * i, -.18 + .06 * i, z))
        h.lock([a, a + A((.24, .36, -.02)) * long, a + A((.34, .78, -.08)) * long, a + A((.36, 1.10, -.16)) * long], (1, -.35, .1), .17, .10, (CREAM[1], CREAM[0], CREAM[0]), slim=(1, .84, .42), twin=True)
    ears = ("EarL", "EarR")
    U.ear_point(h, ears, (.36, .14, .40), (.76, .24, 1.26), (.25, -.93, .22), (COAT, WINE), w=.21)
    for x, d, long, w in ((0, (.12, .40, 1), .92, .12), (.05, (.42, .50, 1), .70, .10)):                         # their brushes
        a, d = A((.70 + x, .22, 1.10)), X.unit(d)
        h.lock([a, a + d * long * .42, a + d * long * .76 + (0, .05, 0), a + d * long + (0, .14, 0)], (0, -1, .4), w, .07, (COAT, LIGHT, CREAM[0]), slim=(.9, 1, .36), twin=True, part=ears)
    # horns of living wood: a beam that bends up, three tines
    beam = [A(q) for q in ((.24, .10, .46), (.44, .42, .88), (.70, .72, 1.30), (.96, .90, 1.80), (1.04, .82, 2.24), (1.02, .72, 2.62))]
    h.tube(beam, [(r, r) for r in (.135, .125, .11, .095, .07, .025)], (0, -1, .3), WOOD, twin=True)
    for i, d, long in ((1, (.35, -.62, .75), .42), (2, (.90, .25, .55), .52), (3, (-.30, -.50, .90), .44)):
        a, d = beam[i], X.unit(d)
        h.tube([a, a + d * long * .55, a + d * long + (0, 0, .06)], [(.085, .085), (.06, .06), (.02, .02)], (0, -1, .3), WOOD, twin=True)


def body(clay):
    top = (WINE, COAT, COAT, COAT, LOW, LOW)
    clay_rows = ((-1.92, 2.76, .76, .70, .30, -6, top), (-1.42, 2.60, .94, .84, .32, 0, top), (-.80, 2.62, 1.00, .88, .33, 6, top), (-.16, 2.82, .87, .76, .33, 10, top), (.48, 3.04, .76, .64, .33, 10, top), (1.12, 3.22, .78, .64, .32, 5, top),
                 (1.72, 3.24, .86, .70, .31, -2, top), (2.18, 3.10, .66, .56, .22, -12, top))
    U.trunk(clay, clay_rows)
    U.muscle(clay, "Body", [(.46, -1.84, 3.02), (.70, -1.30, 3.20), (.72, -.62, 3.14), (.62, .02, 3.10)], .36, .22, (.7, 0, 1), LIGHT)
    U.muscle(clay, "Body", [(.56, .80, 3.44), (.70, 1.40, 3.64), (.62, 1.92, 3.46), (.40, 2.24, 3.12)], .40, .24, (.6, .1, 1), LIGHT)
    clay.strands("Body", (0, -1.52, 2.44), .74, .60, (118, 146, 180, 214, 242), 1.15, .28, ((CREAM[1], CREAM[0], CREAM[0]),), back=(0, .46, -1), curl=((.18, 0, .40), (.02, 0, .34), (-.14, 0, .26)), thick=.07)
    U.tail(clay, "Neck", [(0, -1.72, 2.82), (0, -2.24, 3.12), (0, -2.72, 3.42), (0, -2.98, 3.62)], (.74, .68, .58), COAT)


def tail(b, clay):
    """three closed pieces, each bends a little later than the one below, under rounds of broad locks that follow the body of the tail"""
    side, front = b.ways
    step = np.linalg.norm(np.diff(LINE, axis=0), axis=1).mean()

    def tone(t, k=1.0):
        c = A(F.ramp(RAMP, float(np.clip(t, 0, 1))), float) * k
        return tuple(X.lighter(c, .16)), tuple(c), tuple(X.lighter(c, -.24))
    for n, i0, i1 in (("Tail", 0, 13), ("Tail2", 11, 23), ("Tail3", 21, 35)):
        idx = list(range(i0, i1 + 1, 3))
        clay.tube(n, LINE[idx], [(r * .80, r * .70) for r in FAT[idx]], side[i0], [tone(i / 36, .92) for i in idx[:-1]])
    for q, i in enumerate((1, 5, 9, 13, 17, 21, 25, 29)):
        r, many = FAT[i], (5, 6, 7, 8, 8, 8, 7, 5)[q]
        for m in range(many):
            a = np.pi + 2 * np.pi * (m + .5 * (q % 2)) / many
            long = min(r * (1.70 if m % 2 else 1.98) + .45, (36.5 - i) * step) if q < 7 else (36.5 - i) * step * (1, .82, .92, .76, .88)[m]
            u = A((0, .34, .70, 1))
            k = np.minimum(i + u * long / step, 36)
            at = lambda x: np.stack([np.interp(k, range(37), x[:, c]) for c in range(3)], 1)                   # noqa: E731, B023
            o = at(side) * np.sin(a) + at(front) * np.cos(a) * .84
            p = at(LINE) + o * (np.maximum(np.interp(k, range(37), FAT), r * .16) * (.70 + .40 * u ** 2.2))[:, None]
            clay.lock(WHERE(i), p, o[1], r * np.pi / many * 1.10, r * .15, [tone((i + (k[e] - i) * .9) / 36 + .06 * e) for e in (0, 1, 2)], slim=(1, .90, .44))
    # leaves of light in rims of gold climb up both faces of it
    for q, (z, i, size) in enumerate(((1, 13.6, 1.40), (1, 17.2, 1.50), (1, 21.0, 1.40), (-1, 11.5, 1.5), (-1, 15.4, 1.50), (-1, 19.6, 1.40), (1, 24.4, 1.05))):
        for shift in (0, .8, -.8, 1.6, -1.6):               # a little higher or lower, until it lies whole on the locks
            e = i + shift
            k = int(e)
            c, o = LINE[k] * (1 - e + k) + LINE[k + 1] * (e - k), front[k] * z
            way = X.unit(LINE[k + 1] - LINE[k])
            if U.badge(clay, WHERE(k), WHERE(k) + "Glow", clay.hit(WHERE(k), c, o), o, way + np.cross(way, front[k]) * (.4 if q % 2 else -.4), LEAF, size, GOLDEN, MINT, step=.55):
                break


def sculpt(b, clay):
    U.plain_eyes(b)
    head(b, clay)
    body(clay)
    tail(b, clay)
    U.legs(clay, LEGS, (LIGHT, COAT, COAT, SOOT[0], SOOT), LEG, CREAM[0], None, hind=1.24, toes=(-.33, -.11, .11, .33), w=.105, wide=.42, long=1.14, high=.98, hook=2.4)
    for tag, (h, k, *_) in LEGS.items():
        s, m = 1 if tag[1] == "L" else -1, A(h) * .62 + A(k) * .38
        U.badge(clay, "Leg" + tag, "Leg" + tag + "Glow", clay.hit("Leg" + tag, m * (0, 1, 1), (s, 0, 0)), (s, 0, .06), (0, -.25, 1), LEAF, .74 if tag[0] == "F" else .92, GOLDEN, MINT)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G, _s14_tree as Y
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    keep = lambda k: F.Skin([np.asarray(q).view(X.Kept) for q in k.q], k.c)                                    # noqa: E731
    leaf = lambda p, w, long, wide, up=(0, -1, .3): keep(Y.leaf(p, w, up, long, wide, LEAVES, rows=4, veins=0, teeth=.2, curl=.10)[0])        # noqa: E731
    h = b.head
    U.spark(b, h)
    gold = [(0, METAL[0]), (.5, METAL[1]), (1, METAL[2])]
    for f, s in ((h, 1), (h.half, -1)):                     # leaves on its horns, a small light at the foot of each
        for p, w, long in (((1.02, .74, 2.50), (.3, -.1, 1), 1.05), ((1.18, .82, 1.56), (1, .2, .6), .90)):
            q, w = f.at(p), X.unit(A(w) * (s, 1, 1))
            put("Head", leaf(q - w * .10, w, long, .33, (0, -1, .4)))
            b.solid("HeadGlow", [F.gem(q + w * .10 + (0, -.09, -.06), (0, -1, 0), 2, .16, .10, .10)], MINT[0])
    # ---- a torc of gold round the neck, a broad belt with a stone, the messenger's bag
    m, d = A((0, -2.32, 3.17)), X.unit((0, -.50, .32))
    put("Neck", K.sleeve(m - d * .16, m + d * .16, (0, 0, 1), .69, .65, [METAL[0], METAL[1], METAL[2], METAL[1], METAL[0], METAL[0]], ((0, -.12), (0, .06), (.30, .12), (.70, .12), (1, .06), (1, -.12)), cut=.5))
    belt, side = K.drape(clay.edges("Body", .24, .60), .24, .60, 2.62, 2.62, .07, LEATHER[1], METAL[1], .06)
    put("Body", belt)
    set_, stone = X.jewel((side + .06, .42, 3.34), (1, 0, .25), .17, MINT[0], "gold", 8)
    put("Body", set_)
    put("BodyGlow", stone)
    put("Body", G.place(G.satchel(.74, metal=gold), (side + .05, .52, 2.80), (1, 0, .06)))
    for tag in ("FL", "FR"):
        c, d = U.band(b, tag, LEGS[tag], .62, .16, LEG, U.rims(METAL, (LEATHER[2], LEATHER[1], LEATHER[0])), U.RIMS)
        n = X.unit(A((0, -1.0, 0)) + d * d[1])
        U.buckle(b, "Shin" + tag, c + n * (.29 * LEG + .06), n, -d, .13, METAL)
    # ---- short boughs with fans of large leaves up both sides of the tail, three leaves for a crown, a ring of light round each stone
    side, front = b.ways
    for q, (i, x, out, up, big) in enumerate(((10, 1, .35, .55, 2.0), (13, -1, .35, .60, 2.2), (18, 1, .40, .70, 2.4), (21, -1, .40, .80, 2.3))):
        n, a = WHERE(i), LINE[i] + side[i] * x * FAT[i] * .5
        e = LINE[i] + side[i] * x * (FAT[i] + out) + A((0, -.30, up))
        put(n, keep(Y.root([a, a * .45 + e * .55 + (0, 0, -.15), e], (.32, .24, .10), Y.BARK, 4, 2, seed=q)))
        for w, z in (((x * .95, -.25, .50), 1.0), ((x * .80, .05, -.60), .74), ((x * .15, -.15, 1), .84)):
            put(n, leaf(e - X.unit(w) * .20, w, z * big, z * big * .36))
    top = LINE[26] + A((-.15, 0, FAT[26] * .60))
    for w, z in (((-.75, -.10, .9), 2.2), ((-.10, .05, 1), 2.7), ((.65, -.10, .9), 2.3)):
        put("Tail3", leaf(top, w, z, z * .33))
    for i, (a, q, z, r) in enumerate(((.45, 4.3, 5.0, .66), (2.0, 4.1, 8.6, .56), (3.5, 4.2, 3.4, .52), (4.9, 4.3, 7.0, .62))):
        c = A((np.sin(a) * q, 4.1 + np.cos(a) * q, z))
        x, y = X.unit((np.cos(a), -np.sin(a), .25 * (-1) ** i)), A((np.sin(a), np.cos(a), .1))
        put("StonesGlow", X.rings([X.ring_of(8, c + X.unit(np.cross(x, y)) * e, x, y, r * .72 * k) for e, k in ((-.05, 1), (0, 1.18), (.05, 1))], [MINT[0]], loop=True))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
