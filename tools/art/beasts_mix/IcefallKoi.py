"""IcefallKoi in the MIX look: gold plates that overlap down its belly, a row of lacquered koi scales along each flank, scales on the bridge of its snout, gold bands set across the tail"""
import math

import numpy as np
from mathutils import Vector

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.05
TILT = {"Head": 10, "Jaw": 38}
A = np.array
_refine = X.refine


def refine(skin, unit_=1.0, most=90):
    """only the large pieces get lit edges: the triangles go into the scales"""
    was, X.LEAN[0] = X.LEAN[0], max(X.LEAN[0], 2)
    try:
        return _refine(skin, unit_, most)
    finally:
        X.LEAN[0] = was


X.refine = refine
GOLD, LACQUER = ((206, 132, 44), (248, 196, 84), (255, 236, 164)), ((196, 60, 22), (250, 116, 40), (255, 196, 120))
line = F.curve([(0, -2.45, 4.75), (0, -2.05, 3.75), (.18, -1.0, 2.75), (.34, .45, 2.30), (.10, 1.95, 2.75), (-.30, 3.05, 3.85), (-.22, 3.62, 5.05)], 12)
thick = np.interp(np.arange(13), [0, 2, 4, 6, 8, 10, 12], [.78, 1.02, 1.16, 1.10, .84, .56, .30])
name = lambda i: "Body" if i < 6 else "Tail" if i < 9 else "Tail2"                                              # noqa: E731


def before(b):
    pale = lambda mid, col: col[0] > 235 and col[1] > 180 and 80 < col[2] < 185                                 # noqa: E731
    for n in ("Body", "Tail", "Tail2"):                     # the old belly plates and the old bands
        X.drop(b, n, pale)
    X.drop(b, "Tail", lambda mid, col: col[0] > 150 and col[2] < 110 and col[1] > 90)
    X.drop(b, "Head", lambda mid, col: abs(mid[0]) > .70 and col[0] > 190 and col[2] < 110 and mid[2] < 5.6)       # the smooth gill plates
    X.drop(b, "Tail2", lambda mid, col: col[0] > 150 and col[2] < 110 and 90 < col[1] and mid[2] < 5.0)


def reach(B, p, out, way, half):
    """how far the cubes stand out of the line under a plate"""
    return max((B.face(p + way * d, out) - p) @ out for d in (-half, 0, half))


def dress(b, M):
    ways = [F.along(line, i)[1] for i in range(13)]
    ups = [A((0, -t[2], t[1])) / math.hypot(t[1], t[2]) for t in ways]
    for i in range(11, 0, -1):                              # from the tail, so that the front one lies on the one behind it
        t, down = X.unit(ways[i]), -ups[i]
        r = reach(M[name(i)], line[i], down, t, .18)
        b.put(name(i), X.plate(line[i] + down * min(r + .03, thick[i] * 1.16) - t * .46, down + t * -.12, t, thick[i] * .60, 1.14 * np.linalg.norm(line[min(i + 1, 12)] - line[i - 1]) / 2, GOLD, .08, .14, rivets=False), studs=False)
    for i in range(9, 1, -1):                               # two rows of scales, set like tiles
        for s in (1, -1):
            o = A((s, 0, 0))
            for h, e in ((.42, 0), (.08, .5)):
                if e and i == 9:
                    continue
                c, u = line[i] * (1 - e) + line[i + 1] * e, X.unit(ups[i] * (1 - e) + ups[i + 1] * e)
                t, w = X.unit(ways[i] * (1 - e) + ways[i + 1] * e), thick[i] * (1 - e) + thick[i + 1] * e
                p = c + u * w * h
                r = reach(M[name(i)], p, o, t, .2)
                b.put(name(i), X.scale(p + o * (r + .03 + .03 * (e == 0)) - t * .34, o + t * -.14, t, .80, w * .30, LACQUER if (i + (e > 0)) % 2 else GOLD, .08), studs=False)
    B = M["Head"]
    q = lambda *p: B.into(F.turn((10, 0, 0)) @ A(p, float) * 1.32 + (0, -2.75, 5.10))                             # noqa: E731
    for s in (1, -1):                                       # the gill cover: three great scales, the front one on top
        x = max(abs(B.into(B.face(B.back(q(.4 * s, y, z)), B.R[:, 0] * s))[0]) for y in (.0, .3) for z in (-.25, .1))
        for i in (2, 1, 0):
            p = q(0, -.16 + .27 * i, .02)
            b.put("Head", X.seat(X.scale((s * (x + .16 - .06 * i), p[1], p[2]), (s, -.18, 0), (0, 1, 0), .74, .66 - .06 * i, LACQUER if i == 1 else GOLD, .10), B), studs=False)
    g = B.snout
    if g:
        c, long = (g["x0"] + g["x1"]) / 2, g["y1"] - g["y0"]
        for i, e in enumerate((.92, .62, .32)):
            y = g["y0"] + long * e
            z = B.into(B.face(B.back((c, y - .1, g["z0"])), B.R[:, 2]))[2]
            b.put("Head", X.seat(X.scale((c, y + .16, z + .02), (0, -.22, 1), (0, -1, 0), .44, .21 - .02 * i, GOLD, .06), B), studs=False)
    for names, by in ((("Tail",), (0, 0, .024)), (("Tail2",), (0, .012, .028))):      # no two parts keep a face in one plane
        for n in names:
            for v in b.pet.parts[n].verts:
                v += Vector(by)
