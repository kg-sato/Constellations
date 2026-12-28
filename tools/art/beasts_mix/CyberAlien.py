"""CyberAlien in the MIX look: lames on the thighs, greaves with a lamp, a war belt with a stone, bars of light laid across the long skull, a calm green hide"""
import numpy as np
from mathutils import Vector

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.05
A = np.array
_refine = X.refine


def refine(skin, unit_=1.0, most=90):
    """only the large pieces get lit edges: the triangles go into the new gear"""
    was, X.LEAN[0] = X.LEAN[0], max(X.LEAN[0], 3)
    try:
        return _refine(skin, unit_, most)
    finally:
        X.LEAN[0] = was


X.refine = refine
LIGHT = (60, 255, 200)
VIOLET = ((46, 28, 112), (92, 62, 190), (218, 212, 248))
GREEN, LIME, DEEP = (84, 190, 96), (140, 232, 118), (24, 86, 80)


def flat(b, part, colours):
    p, c = b.pet.parts[part], A(colours, float)
    p.cols = [tuple(c[np.argmin(np.linalg.norm(c - q, axis=1))]) if u else q for q, u in zip(p.cols, p.uvs)]
    p.sign = [False] * len(p.faces)


def before(b):
    f = b.heads[0]
    for s, tag in ((1, "L"), (-1, "R")):                    # a calmer outline for the eyes: the carved slits run far up the brow
        k, p = A((s, 1, 1)), b.pet.parts["Lid" + tag]
        n = X.unit(-(F.turn((f.tilt, 0, 0)) @ (A((-.52, .84, -.10)) * k)))
        r = X.unit(np.cross((0, 0, 1.0), n))
        r = r if r[0] * s > 0 else -r
        u = np.cross(n, r)
        u = u if u[2] > 0 else -u
        o = f.at(A((.36, -.80, .17)) * k)
        o = o + n * (np.mean([A(tuple(v)) @ n for v in p.verts]) - o @ n)
        q = A([o + r * x + u * y for x, y in ((-.40, -.05), (-.22, .17), (.10, .25), (.44, .20), (.40, -.04), (.02, -.19))])
        q = q if np.cross(q[1] - q[0], q[2] - q[0]) @ n > 0 else q[::-1]
        col = p.cols[0]
        p.verts, p.faces, p.cols, p.uvs, p.seen, p.sign = [], [], [], [], {}, []
        b.put("Lid" + tag, F.Skin([q], [A(col, float)]))
        p.offs, p.way = [tuple(n) for _ in p.verts], (n, o)
    X.drop(b, "HeadGlow", lambda mid, col: mid[1] > f.at((0, -.55, 0))[1] or abs(mid[0]) > .30)                   # the ribs and the old slits; the stone on its brow stays
    for n in ("Head", "HeadGlow"):                          # the plate on its brow comes a little forward, clear of the cubes
        X.shift(b, n, lambda mid, col: abs(mid[0]) < .15 and mid[1] < f.at((0, -.62, 0))[1] and mid[2] > f.at((0, 0, .2))[2] and col[2] > col[1] * .9, (0, -.13, .07))
    flat(b, "Head", [GREEN, LIME, (104, 22, 110)])
    p = b.pet.parts["Head"]                                 # the colour of the mouth stays inside
    p.cols = [GREEN if u and c[1] < 60 and np.mean([abs(p.verts[i][0]) for i in g]) > .36 else c for c, u, g in zip(p.cols, p.uvs, p.faces)]
    flat(b, "Body", [GREEN, LIME])
    for tag in "LR":
        X.drop(b, "Leg" + tag, lambda mid, col: True)
        X.drop(b, "Shin" + tag, lambda mid, col: mid[2] > .75)
        X.drop(b, "Shin" + tag + "Glow", lambda mid, col: True)
        flat(b, "Leg" + tag, [GREEN])
        flat(b, "Shin" + tag, [GREEN, DEEP])
    X.drop(b, "Body", lambda mid, col: 3.50 < mid[2] < 3.95 and max(col) < 130 and abs(mid[0]) < .2)              # the old belt


def dress(b, M):
    for s, tag, hip, knee, hock in ((1, "L", (.74, .10, 3.52), (1.34, -.56, 2.26), (1.40, .38, 1.06)), (-1, "R", (-.74, .10, 3.52), (-1.34, -.12, 2.18), (-1.40, 1.06, 1.12))):
        h, k, w = A(hip), A(knee), A(hock)
        L = M["Leg" + tag]
        d = X.unit(k - h)
        out = X.unit(A((.45 * s, -1, .1)))
        o = h * .92 + k * .08
        r = max((L.face(o + d * t, out) - o) @ out for t in (0, .4, .8))
        for i in (2, 1, 0):                                 # three lames, the upper one on top
            b.put("Leg" + tag, X.plate(o + d * .44 * i + out * (r + .03 + .045 * (2 - i)), out, d, .40 - .035 * i, .62, VIOLET, .08, .06 + .07 * i, ridge=i == 0, rivets=False), studs=False)
        S = M["Shin" + tag]
        e = X.unit(w - k)
        front = X.unit(A((.12 * s, -1.0, 0)) - e * (A((.12 * s, -1.0, 0)) @ e))
        o = k * .86 + w * .14
        r = max((S.face(o + e * t, front) - o) @ front for t in (0, .3, .6))
        p = o + front * (r + .03)
        b.put("Shin" + tag, X.plate(p, front, e, .30, .86, VIOLET, .08, .20, ridge=False), studs=False)
        b.put("Shin" + tag, X.stud(p + e * .42 + front * .06, front, .17, "silver", 8, .25), studs=False)
        b.put("Shin" + tag + "Glow", X.stud(p + e * .42 + front * .10, front, .11, (LIGHT, LIGHT, LIGHT), 6, .5), studs=False)
    B = M["Body"]
    lo, hi = B.box(3.62, 3.90)
    b.put("Body", X.cuff((lo[0], lo[1], 3.56), (hi[0], hi[1], 3.94), ((22, 16, 50), (48, 38, 96), (110, 96, 170)), "silver", .10, .06, stitches=False, buckle=False), studs=False)
    set_, stone = X.jewel((0, lo[1] - .14, 3.75), (0, -1, 0), .19, LIGHT, "silver", 8)
    b.put("Body", set_, studs=False)
    b.put("BodyGlow", stone, studs=False)
    H, f = M["Head"], b.heads[0]
    q = lambda *p: H.into(f.at(p))                                                                               # noqa: E731
    for y in (.0, .38, .76, 1.14, 1.50):                    # ribs of light: a bar on each side of the long skull, a short one above it
        for s in (1, -1):
            high = float(np.interp(y, (-.6, .1, 1.0, 1.9), (.42, .70, .94, 1.02)))          # the middle of the skull rises towards its end
            m = q(.3 * s, y, high - .04)
            x = H.into(H.face(H.back(m), H.R[:, 0] * s))[0]
            b.put("HeadGlow", X.seat(X.beam((x, m[1] - .04, m[2] + .20), (x, m[1] + .05, m[2] - .22), (s, 0, 0), (0, 1, 0), .06, .10, LIGHT), H), studs=False)
            m = q(.27 * s, y + .02, high + .4)
            z = H.into(H.face(H.back(m), H.R[:, 2]))[2]
            b.put("HeadGlow", X.seat(X.beam((m[0] - .10 * s, m[1] - .03, z), (m[0] + .12 * s, m[1] + .03, z), (0, 0, 1), (0, 1, 0), .06, .10, LIGHT), H), studs=False)
    for names, by in ((("LowL", "LowR"), (.012, .014, .012)), (("LowForeL", "LowForeR"), (.022, .026, .024))):      # no two parts keep a face in one plane
        for n in names:
            for v in b.pet.parts[n].verts:
                v += Vector(by)
    for v in b.pet.parts["LowL"].verts:                     # no face of it shares a plane with its neighbour
        v[:] = v[0] + .011, v[1] + .012, v[2]
