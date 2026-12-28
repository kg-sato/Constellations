"""RingletSeal in the MIX look: a turned ring of Saturn with a groove of ice, gold cuffs with a stone on the square flippers, whisker pads and a nose of a walrus, two calm coats"""
import math

import numpy as np
from mathutils import Vector

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "round", 1.0, 1.08
TILT = {"Head": 4, "Jaw": 38}
A = np.array
CREAM, TAN, BACK, DARK = (246, 224, 184), (232, 200, 152), (160, 96, 62), (74, 40, 40)
LIGHT, ICE = (140, 226, 255), (44, 104, 224)
P, K = A((0, -2.05, 4.95)), 1.30
at = lambda *p: F.turn((4, 0, 0)) @ A(p, float) * K + P                                                          # noqa: E731


def flat(b, part, colours, keep=()):
    """the shades of a coat become a few calm colours; keep = colours that stay"""
    p, c = b.pet.parts[part], A(colours, float)
    p.cols = [tuple(c[np.argmin(np.linalg.norm(c - q, axis=1))]) if u and not any(np.allclose(q, k, atol=3) for k in keep) else q for q, u in zip(p.cols, p.uvs)]
    p.sign = [False] * len(p.faces)


def block(lo, hi, cut, c):
    """a block with broken edges, lighter on top"""
    lo, hi, c = A(lo, float), A(hi, float), A(c, float)
    m, h = (lo + hi) / 2, (hi - lo) / 2
    row = lambda e, g: X.square(m + (0, 0, e), A((1.0, 0, 0)), A((0, 1.0, 0)), h[0] - g, h[1] - g, cut * 1.4)    # noqa: E731
    return X.rings([row(-h[2], cut), row(-h[2] + cut, 0), row(h[2] - cut, 0), row(h[2], cut)], [X.lighter(c, -.22), c, X.lighter(c, .25)])


def before(b):
    flat(b, "Head", [CREAM], [(116, 36, 60)])
    flat(b, "Body", [BACK])
    for tag in ("LegFL", "LegFR", "LegHL", "LegHR"):
        flat(b, tag, [CREAM if tag[3] == "F" else TAN])
        X.drop(b, tag, lambda mid, col: col[0] > 180 and col[2] < 110)
    X.drop(b, "Ring", lambda mid, col: True)


def dress(b, M):
    B = M["Head"]
    q = lambda *p: B.into(at(*p))                                                                                # noqa: E731
    for s in (1, -1):                                       # whisker pads, with the dark roots of the bristles
        x0, x1 = sorted((.03 * s, .72 * s))
        b.put("Head", X.seat(block(q(x0, -1.68, -.45), q(x1, -.95, .10), .11, CREAM), B), studs=False)
        for x, z in ((.22, -.04), (.42, -.02), (.58, -.12), (.30, -.24), (.50, -.28)):
            b.put("Head", X.seat(X.stud(q(x * s, -1.68, z), (0, -1, 0), .042, (DARK, DARK, (116, 70, 62)), 6, .3), B), studs=False)
    n = A(DARK, float)
    b.put("Head", X.seat(block(q(-.24, -1.70, .08), q(.24, -1.20, .36), .09, n), B), *[X.seat(X.hole(q(.12 * s, -1.71, .20), (.2 * s, -1, 0), .085, (110, 66, 60), 30 * s), B) for s in (1, -1)], studs=False)
    # the ring of Saturn: two rims, between them a groove of ice; a stone between two stars
    mid = A((0, -1.42, 4.02))
    prof = [(0, 1.20), (.13, 1.25), (.17, 1.34), (.09, 1.39), (.09, 1.49), (.16, 1.53), (.11, 1.63), (0, 1.67), (-.11, 1.63), (-.16, 1.53), (-.09, 1.49), (-.09, 1.39), (-.17, 1.34), (-.13, 1.25)]
    d, m, l = X.tones("gold")
    rows, cols = X.turned(mid, (0, 0, 1), prof, [d, l, m, ICE, m, l, m, m, l, m, ICE, m, l, d], 24)
    b.put("Ring", X.rings(rows, cols, loop=True), studs=False)
    for i in range(6):
        a = 2 * math.pi * (i + .5) / 6
        w = A((math.sin(a), -math.cos(a), 0))
        set_, stone = X.jewel(mid + w * 1.66, w, .13, ICE, "gold", 6)
        b.put("Ring", set_, stone, studs=False)
    for tag in ("LegFL", "LegFR"):
        lo, hi = M[tag].box(.68, .98, lambda p: p[:, 1] > -1.75)
        b.put(tag, X.cuff((lo[0], lo[1], .66), (hi[0], hi[1], 1.00), ((216, 146, 46), (255, 218, 112), (255, 240, 170)), "gold", .11, .035, stitches=False, buckle=False), studs=False)
        set_, stone = X.jewel(((lo[0] + hi[0]) / 2, lo[1] - .13, .83), (0, -1, 0), .15, LIGHT, "gold", 8)
        b.put(tag, set_, stone, studs=False)
    for names, by in ((("Body",), (0, 0, .015)),):      # no two parts keep a face in one plane
        for n in names:
            for v in b.pet.parts[n].verts:
                v += Vector(by)
