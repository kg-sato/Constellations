"""DuneCamel in the MIX look: a war harness of leather and bronze round the neck with a stone of lava, laced greaves on all legs"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "wide", 1.0, 1.15
TILT = {"Head": 7, "Jaw": 31}
A = np.array
LAVA, STONE = (255, 122, 36), ((60, 42, 56), (112, 88, 98), (190, 164, 160))
LINE = F.curve([(0, -1.55, 3.95), (0, -2.60, 3.72), (0, -3.50, 3.88), (0, -4.10, 4.50), (0, -4.40, 5.30)], 8)
LEGS = ("ShinFL", "ShinFR", "ShinHL", "ShinHR")


def before(b):
    for tag in LEGS:                                        # the old greaves under the caps of the knees
        X.drop(b, tag, lambda m, c: m[2] > .75)
        X.drop(b, "Leg" + tag[-2:], lambda m, c: True)      # and the slabs on shoulder and haunch, which the cubes broke up
    X.drop(b, "Head", lambda m, c: m[1] < -4.8 - 1.40 * 1.86 and max(c) < 110)
    X.drop(b, "JawFace", lambda m, c: abs(m[0]) < .45)      # teeth that only show as crumbs


def nostrils(b, B, colour):
    g = B.snout
    w, t, c = g["x1"] - g["x0"], g["z1"] - g["z0"], (g["x0"] + g["x1"]) / 2
    for e in (-1, 1):
        b.put("Head", X.seat(X.hole((c + e * .25 * w, g["y0"], g["z1"] - .36 * t), (0, -1, 0), min(.11 * w, .14 * t), colour, 22 * e), B), studs=False)


def fit(blocks, o, way, wide):
    """the band's middle and half its sides, so that it goes round every cube between its rims"""
    w, x = X.unit(way), A((1.0, 0, 0))
    y = np.cross(w, x)
    d = np.vstack([B.c + B.lo + (np.argwhere(B.solid) + .5) * B.h for B in blocks]) - o
    d, h = d[(abs(d @ w) < wide / 2 + .12) & (np.linalg.norm(d, axis=1) < 2.1)], max(B.h for B in blocks) / 2
    lo, hi = (d @ y).min(), (d @ y).max()
    return o + y * (lo + hi) / 2, abs(d @ x).max() + h + .02, (hi - lo) / 2 + h + .02


def hoop(o, way, hx, hy, wide, body, trim, thick=.10):
    """a square band round a slanting neck: a strap with a raised rim on both sides"""
    (d, m, _), (dt, mt, lt) = X.tones(body), X.tones(trim)
    w, x = X.unit(way), A((1.0, 0, 0))
    y = np.cross(w, x)
    ro = lambda a, g: X.square(A(o, float) + w * a * wide / 2, x, y, hx + g, hy + g, .34 * min(hx, hy))          # noqa: E731
    e = 1 - .22 / wide * .5
    return X.rings([ro(-1, -.2), ro(-1, thick), ro(-e, thick * 1.7), ro(-e * .72, thick), ro(e * .72, thick), ro(e, thick * 1.7), ro(1, thick), ro(1, -.2)], [dt, lt, mt, m, mt, lt, dt, d], loop=True)


def dress(b, M):
    nostrils(b, M["Head"], (168, 92, 56))
    for tag, y in (("FL", -1.58), ("FR", -1.45), ("HL", 1.62), ("HR", 1.72)):
        s = 1 if tag[1] == "L" else -1
        x = max(abs(M["Leg" + tag].face((0, y + e, 3.72 - d), (s, 0, 0))[0]) for d in (0, .5, 1.0) for e in (-.3, .3))
        b.put("Leg" + tag, X.lames((s * (x + .05), y, 3.92), (s, 0, .10), (0, 0, -1), .60, .74, 3, STONE, .10), studs=False)
    for tag in LEGS:
        lo, hi = M[tag].box(1.02, 1.42)
        b.put(tag, X.cuff((lo[0], lo[1], .98), (hi[0], hi[1], 1.46), "leather", "bronze", .09, .065, buckle=tag[-2] == "H"), studs=False)
        if tag[-2] == "F":
            x = (lo[0] + hi[0]) / 2
            b.put(tag, X.plate((x, lo[1] - .16, 2.02), (0, -1, .10), (0, 0, -1), .34, .60, STONE, .09, .22), studs=False)
    p, t, _ = F.along(LINE, 3)
    p = p + t * .22                                         # clear of the shoulders
    p, hx, hy = fit((M["Neck"], M["Body"]), p, t, .50)
    b.put("Neck", hoop(p, t, hx, hy, .50, "leather", "bronze"), studs=False)
    y = np.cross(t, (1, 0, 0))
    y = y if y[2] < 0 else -y
    for s in (-1, 1):
        for k in (-.62, 0, .62):
            b.put("Neck", X.stud(p + ((hx + .10) * s, 0, 0) + y * k, (s, 0, 0), .12, "bronze", 8), studs=False)
    q = p + y * (hy + .13)
    set_, stone = X.jewel(q, y, .30, LAVA, "bronze", 8, up=t, long=1.2)
    b.put("Neck", set_, stone, studs=False)
    for v in b.pet.parts["BodyGlow"].verts:                 # no face of it shares a plane with its neighbour
        v[2] -= .010
