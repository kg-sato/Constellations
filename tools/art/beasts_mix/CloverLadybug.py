"""CloverLadybug in the MIX look: wing cases of clean cubes with the ladybird's spots, square legs in red armour of three plates with gold rims, a gold ring under the clover"""
import math

import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, .95
BARE = ("Head",)
A = np.array
IVORY = ((190, 160, 120), (255, 236, 204), (255, 250, 236))
LACQUER = ((120, 10, 26), (226, 40, 38), (255, 128, 92))


def cubes(p, ids):
    """these hard pieces become cubes too"""
    p.uvs = [u or f[0] in ids for f, u in zip(p.faces, p.uvs)]


def before(b):
    from beasts import CloverLadybug as C
    parts = b.pet.parts
    level = lambda q: F.turn((-C.TILT, 0, 0)) @ (A(q, float) - C.O)                                              # noqa: E731
    X.drop(b, "Body", lambda mid, col: abs(mid[0]) < .1 and level(mid)[1] > -.8 and max(col) < 150)            # the rings of the belly hid its cubes
    for s, tag in ((1, "L"), (-1, "R")):                    # the thin shields became crumbs: thicker ones, painted cube by cube
        p = parts["Wing" + tag]
        X.drop(b, "Wing" + tag, lambda mid, col: min(col) > 150 or abs(mid[0]) < 1.5)       # straps and pegs lay half in the cubes
        keep = [i for i, u in enumerate(p.uvs) if not u]
        for k in ("faces", "cols", "uvs", "sign"):
            setattr(p, k, [getattr(p, k)[i] for i in keep])
        hinge = (.20, -.85, 1.0)
        m = lambda q, s=s: C.t(F.move(q, rot=(4, -13, -13), about=hinge) if s > 0 else F.flip(F.move(q, rot=(4, -13, -13), about=hinge)))[0]      # noqa: E731
        case = F.bare([m(C._insect.sheet(C.shield(-1.02, 2.46, -.20, -.16, 3, 106, 8, 8), .62))])
        spots = []
        for y, deg, r in ((.16, 30, .42), (.16, 76, .46), (1.06, 50, .48), (1.92, 26, .34)):
            a = math.radians(deg)
            spots.append((m((A([(C.WIDE(y) * math.sin(a), y, C.HIGH(y) * math.cos(a))]), []))[0][0], r))
        case = case.paint(C.red)
        fine = F.Skin([], [])                               # every facet in small squares, so that a spot can be round
        for q, c in zip(case.q, case.c):
            for t in range(1, len(q) - 1):
                tri = [A([q[0], q[t], q[t + 1]])]
                for _ in range(2):
                    tri = [A(x) for a_, b_, c_ in tri for x in ((a_, (a_ + b_) / 2, (a_ + c_) / 2), (b_, (b_ + c_) / 2, (a_ + b_) / 2), (c_, (a_ + c_) / 2, (b_ + c_) / 2), ((a_ + b_) / 2, (b_ + c_) / 2, (a_ + c_) / 2))]
                for x in tri:
                    fine.q.append(x)
                    fine.c.append(A(C.BLACK, float) if any(np.linalg.norm(x.mean(0) - o) < r for o, r in spots) else c)
        b.put("Wing" + tag, fine)
        p.sign = [False] * len(p.faces)
    for tag in ("FL", "FR", "HL", "HR"):
        X.drop(b, "Leg" + tag, lambda mid, col: col[0] > 120)
        X.drop(b, "Shin" + tag, lambda mid, col: col[0] > 120 and col[2] < 100 and mid[2] > 1.2)
        for n in ("Leg", "Shin"):
            cubes(parts[n + tag], X.picked(b, n + tag, lambda mid, col: max(col) < 120))
    f = b.heads[0]
    cubes(parts["Head"], X.picked(b, "Head", lambda mid, col: np.linalg.norm(mid - f.at((0, -.17, .04))) < .2 and max(col) < 130))


def dress(b, M):
    for tag, y in (("FL", -.60), ("FR", -.50), ("HL", 1.25), ("HR", 1.05)):
        s = 1 if tag[1] == "L" else -1
        B = M["Leg" + tag]
        lo, hi = B.box(-9, 9)
        p = B.face((s * 9, (lo[1] + hi[1]) / 2, (lo[2] * .4 + hi[2] * .6)), (s, 0, 0))
        S_ = M["Shin" + tag]
        lo, hi = S_.box(1.2, 2.6)
        q = S_.face((s * 9, (lo[1] + hi[1]) / 2, 1.9), (s, 0, 0))
        at = A((max(p[0] * s, q[0] * s) * s, (lo[1] + hi[1]) / 2, 2.52))
        b.put("Shin" + tag, X.lames(at + (.15 * s, 0, 0), (s, 0, .10), (.12 * s, 0, -1), .40, .52, 3, LACQUER, .08), studs=False)
        b.put("Shin" + tag, X.stud(at + (.22 * s, 0, -.14), (s, 0, .1), .10, "gold", 8), studs=False)
        W = M["Wing" + tag[1]]
        for deg, y in ((30, .1), (62, .1), (30, 1.1), (62, 1.1)) if tag[0] == "F" else ():
            a = math.radians(deg)
            out = X.unit((math.sin(a) * s, 0, math.cos(a)))
            b.put("Wing" + tag[1], X.stud(W.face((0, y, 1.6), out) - out * .02, (0, 0, 1) if deg < 45 else (s, 0, 0), .11, IVORY, 8), studs=False)
    f = b.heads[0]
    B = M["Head"]
    for x, long in ((.12, .36), (.31, .27)):
        for s in (1, -1):
            p = B.face(f.at((x * s, -.4, -.24)), (0, -1, 0))
            b.put("HeadFace", X.tooth([p + (0, .05, .06), p + (0, -.05, -.10), p + (0, -.02, -long)], .085, IVORY[1], up=(1, 0, 0)), studs=False)
    o, way = f.at((0, -.86, 1.56)), f.at((0, -1.05, 1.95)) - f.at((0, -.80, 1.42))
    d, m, l = X.tones("gold")
    b.put("Head", X.rings(*X.turned(o, way, [(-.10, .12), (-.10, .26), (-.05, .31), (.05, .31), (.10, .26), (.10, .12)], [d, l, m, l, d, d]), loop=True), studs=False)
