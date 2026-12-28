"""SnowLeopard in the MIX look: raised rosettes on its flanks, shoulder guards of frost in three lames, shin guards of ice, a chain of silver across the breast with a
violet stone, a nose of its own"""
import math

import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.15
TILT = {"Head": 4, "Jaw": 26}
LEAN, COUNT = 3, 32
A = np.array
_refine = X.refine
X.refine = lambda s, unit_=1.0, most=90: _refine(s, unit_ * 1.5, most)      # noqa: E731   panes of ice keep their facets
FROST, LIGHT, INK, SLATE = ((54, 104, 204), (126, 192, 246), (232, 246, 255)), (206, 150, 255), (58, 52, 96), (116, 108, 164)


def rosette(p, out, r, turn):
    """a broken dark ring with a grey heart, one step high"""
    o = X.unit(out)
    x = X.unit(np.cross((0, 0, 1), o))
    y = np.cross(o, x)
    at = lambda k, a, h: A(p, float) + (x * math.cos(a) + y * math.sin(a) * 1.15) * r * k + o * h              # noqa: E731
    got = [X.rings([X.square(A(p, float) + o * h, x, y, r * .42 * k, r * .48 * k, .14 * r) for h, k in ((-.20, 1), (.03, .9))], [SLATE])]
    for i in range(3):
        a0, a1 = turn + i * 2.094, turn + i * 2.094 + 1.62
        rows = [[at(.72, a, -.34), at(1.12, a, -.34), at(1.08, a, .045), at(.76, a, .045)] for a in (a0, (a0 + a1) / 2, a1)]
        got.append(X.rings(rows, [INK]))
    return X.join(*got)


def before(b):
    X.drop(b, "Body", lambda mid, col: abs(mid[0]) < .1 and mid[1] < -2.45 and mid[2] < 2.7)
    X.drop(b, "BodyGlow", lambda mid, col: abs(mid[0]) < .1 and mid[1] < -2.3)
    for tag in ("ShinFL", "ShinFR"):
        X.drop(b, tag, lambda mid, col: mid[2] > .62)
    p = b.pet.parts["Tail"]                                 # its long locks cannot follow the curl: dress() builds the tail of banded blocks
    p.faces, p.cols, p.uvs, p.sign = [], [], [], []


def dress(b, M):
    for n, by in (("LegFR", (-.012, .015, .010)),):      # a hair aside: some of its faces lay in one plane with those of its neighbour
        for v in b.pet.parts[n].verts:
            v.x, v.y, v.z = v.x + by[0], v.y + by[1], v.z + by[2]
    H = M["Head"]
    g = H.snout
    if g:                                                   # the nostrils on the snout: the nose has its own
        X.drop(b, "Head", lambda mid, col: (lambda q: abs(q[1] - g["y0"]) < .14 and q[2] > g["z0"] + .25 * (g["z1"] - g["z0"]) and abs(q[0]) < g["x1"] - g["x0"])(H.into(mid)))
        X.nose(b, H, "Head", (84, 72, 130), high=.44)
    c = F.curve([(0, 2.30, 2.75), (.10, 3.25, 2.35), (.45, 4.20, 2.05), (.95, 5.00, 2.55), (1.12, 5.20, 3.75), (.85, 4.75, 4.85), (.45, 4.20, 5.45)], 17)
    for i, (a, z) in enumerate(zip(c, c[1:])):
        d = X.unit(z - a)
        u = X.unit(np.cross(d, (1, 0, 0)))
        v = np.cross(d, u)
        r = float(np.interp(i, (0, 4, 10, 14, 16), (.26, .32, .46, .40, .22))) * (1.0 if i % 2 else .93)
        ink = i in (4, 7, 10, 13) or i > 14
        s = X.rings([X.square(p, u, v, r * k, r * k, .30 * r) for p, k in ((a - d * .06, 1), (z + d * .06, .96 if i < 16 else .45))], [INK if ink else (238, 240, 252)])
        s.c = [np.clip(A(q, float) * (.93 + .09 * F.normal(f)[2] + (.0 if j % 2 else .04)), 0, 255) for j, (f, q) in enumerate(zip(s.q, s.c))]
        b.put("Tail", s, studs=False)
        if i == 5:                                          # a band of silver
            sq = lambda t, k: X.square((a + z) / 2 + d * t, u, v, r * k, r * k, .30 * r)                       # noqa: E731, B023
            b.put("Tail", X.rings([sq(-.13, .9), sq(-.13, 1.14), sq(-.06, 1.24), sq(.06, 1.24), sq(.13, 1.14), sq(.13, .9)], [X.tones("silver")[k] for k in (0, 1, 2, 1, 0, 0)], loop=True), studs=False)
    for tag, y, z in (("FL", -1.42, 2.92), ("FR", -1.36, 2.92)):
        s, L = 1 if tag[1] == "L" else -1, M["Leg" + tag]
        x = max(abs(L.face((0, y + e, z - d), (s, 0, 0))[0]) for d in (.2, .6, .9) for e in (-.2, .2))
        b.put("Leg" + tag, X.lames((s * (x + .04), y, z), (s, -.05, .12), (0, 0, -1), .50, .54, 3, FROST, .08), studs=False)
        lo, hi = M["Shin" + tag].box(.80, 1.25)
        y0 = min(M["Shin" + tag].face(((lo[0] + hi[0]) / 2, 0, h), (0, -1, 0))[1] for h in (.85, 1.05, 1.25))
        b.put("Shin" + tag, X.lames(((lo[0] + hi[0]) / 2, y0 - .05, 1.52), (0, -1, .10), (0, 0, -1), .30, .46, 2, FROST, .07), studs=False)
    for s in (1, -1):
        for y, z, r, t in ((-.40, 2.50, .22, .2), (.14, 2.72, .20, 1.0), (.62, 2.40, .22, 2.0), (1.06, 2.76, .18, .6), (.12, 2.18, .16, 1.4)):
            p = M["Body"].face((0, y, z), (s, 0, 0))
            if abs(p[0]) > .3:
                b.put("Body", rosette(p, (s, 0, 0), r, t), studs=False)
        for tag, y, z, r, t in (("HL" if s > 0 else "HR", 1.44, 2.66, .19, .4), ("HL" if s > 0 else "HR", 1.94, 2.30, .16, 1.7)):
            p = M["Leg" + tag].face((0, y, z), (s, 0, 0))
            if abs(p[0]) > .3:
                b.put("Leg" + tag, rosette(p, (s, 0, 0), r, t), studs=False)
    way = [(-.86, -1.98, 2.96), (-.52, -2.42, 2.62), (0, -2.62, 2.44), (.52, -2.42, 2.62), (.86, -1.98, 2.96)]
    b.put("Body", X.chain(way, .36, .25, .05, "silver"), *[X.stud(way[i], (.7 * (1 if i else -1), -1, .2), .15, "silver", 8) for i in (0, -1)], studs=False)
    set_, stone = X.jewel((0, -2.74, 2.24), (0, -1, 0), .22, LIGHT, "silver", 8, long=1.25)
    b.put("Body", set_, studs=False)
    b.put("BodyGlow", stone, studs=False)
