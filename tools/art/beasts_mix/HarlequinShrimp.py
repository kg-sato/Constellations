"""HarlequinShrimp in the MIX look: a champion with square hammers (a riveted striking plate, a gold band with bolts), legs of stepped blocks, eyes on cubes that see in a band"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "wide", .75, 1.15                      # the eye of a mantis shrimp looks through a level band
TILT = {"Head": 6}
A = np.array
TEAL, DEEP, INK, FIRE = (24, 120, 134), (12, 62, 88), (34, 40, 92), ((150, 34, 30), (222, 66, 34), (255, 250, 240))
Y, Z = A((0, 1.0, 0)), A((0, 0, 1.0))


def limb(path, radii, colour):
    """a limb of square blocks that get narrower step by step"""
    got = []
    for i, (a, z) in enumerate(zip(path, path[1:])):
        w = X.unit(z - a)
        x = X.unit(np.cross(w, Y))
        r = radii[i]
        got.append(X.rings([X.square(a - w * .05 * (i > 0), x, np.cross(w, x), r, r, r * .3), X.square(z, x, np.cross(w, x), r, r, r * .3)], [X.lighter(colour, .10 - .12 * i)]))
    return X.join(*got)


def before(b):
    parts = b.pet.parts
    for s, tag in ((1, "L"), (-1, "R")):
        v = A([tuple(q) for q in parts["Lid" + tag].verts])
        parts["Lid" + tag].way = X.unit((-.20 * s, -1, -.02)), (v.min(0) + v.max(0)) / 2     # the lid is a closed slit: it has no front of its own
        mid = tuple(parts["Lid" + tag].way[1])
        X.drop(b, "Ear" + tag, lambda q, col: col[2] > col[1] * 1.3)                          # the round ball: a block takes its place
        d, m = X.unit((-.20 * s, -1, -.02)), A(mid)
        x = X.unit(np.cross(d, Z))
        b.put("Ear" + tag, X.rings([X.square(m + d * o, x, np.cross(x, d), .62 * k, .46 * k, .14) for o, k in ((-.86, .74), (-.66, .74), (-.66, 1), (-.02, 1))], [INK]), studs=False)
        for q in parts["Feel" + tag].verts:                  # its whips rise between the eyes and part above them
            t = np.clip((q.z - mid[2] - .1) / 1.0, 0, 1)
            if q.z > mid[2] - .95 and q.y < -1.6:
                q.x *= .30 + .70 * t * t * (3 - 2 * t)
        if s < 0:                                            # its front fist stands at the edge of the box: a little room for the plate
            for q in parts["ArmR"].verts:
                q.y += .22
        X.drop(b, "Arm" + tag, lambda mid, col: mid[1] < -2.3 and (min(col) > 150 or col[2] < 110 and col[1] > 150 or max(col) < 90 or abs(col[0] - col[2]) < 60 and mid[2] < 6.2))
        parts["Arm" + tag + "Glow"].faces, parts["Arm" + tag + "Glow"].cols, parts["Arm" + tag + "Glow"].uvs = [], [], []
        for n in "FMH":
            for q in ("Leg", "Shin"):
                X.drop(b, q + n + tag, lambda mid, col: col[2] > col[0] * 1.5)


def dress(b, M):
    parts = b.pet.parts
    for s, tag in ((1, "L"), (-1, "R")):
        f = parts["Ear" + tag + "Face"]                     # the ball belongs to the stalk: this creature has no part of its own for it
        b.put("Ear" + tag, F.Skin([A([tuple(f.verts[j]) for j in g]).view(X.Kept) for g in f.faces], list(f.cols)), studs=False)
        f.faces, f.cols, f.uvs = [], [], []
        for q in ("Eye" + tag, "Eye" + tag + "Glow"):
            c = A(tuple(parts[q].pivot))
            parts[q].verts = [type(v)(c + (A(tuple(v)) - c) * (1.35, 1, 1.35)) for v in parts[q].verts]
        B, n = M["Arm" + tag], "Arm" + tag
        c = A((1.92 * s, -3.4 - .38 * (s < 0), 4.95))
        p = min((B.face(c + A((x, 0, z)), -Y) for x in (-.4, 0, .4) for z in (-.4, 0, .4)), key=lambda q: q[1])      # the foremost of its cubes: one ray can pass beside them
        lo, hi = B.box(c[2] - .9, c[2] + .9, lambda q: q[:, 1] < p[1] + 1.0)
        mid = A(((lo[0] + hi[0]) / 2, p[1], (lo[2] + hi[2]) / 2))
        w, h = (hi[0] - lo[0]) / 2, (hi[2] - lo[2]) / 2
        b.put(n, X.plate(mid + Z * h * .94 - Y * .05, -Y, -Z, w * .92, h * 1.88, FIRE, .11, ridge=False), studs=False)
        b.put(n + "Glow", F.bare([F.gem(mid - Y * .16, -Y, 5, min(w, h) * .66, min(w, h) * .29, .13)]), studs=False)
        ro = lambda y, g: X.square(mid + Y * y, A((1.0, 0, 0)), Z, w + g, h + g, .30)                             # noqa: E731, B023
        b.put(n, X.rings([ro(.62, -.08), ro(.62, .10), ro(.70, .17), ro(.92, .17), ro(1.0, .10), ro(1.0, -.08)], [X.tones("gold")[i] for i in (0, 1, 2, 1, 0, 0)], loop=True), studs=False)
        for x, z in ((s, .42), (s, -.42), (s * .42, 1), (-s * .42, 1)):
            o = A((x if abs(x) == 1 else 0, 0, 1.0 if z == 1 else 0))
            b.put(n, X.stud(mid + Y * .81 + A((x * w, 0, z * h)) + o * .17, o, .10, "gold"), studs=False)
        for k, hip, knee, foot, r in (("F", (.62, .55, 2.45), (1.95, .15, 2.75), (2.55, -.35, 0), .27), ("M", (.66, 1.55, 2.05), (2.10, 1.55, 2.55), (2.78, 1.55, 0), .26), ("H", (.60, 2.60, 1.95), (1.90, 3.0, 2.40), (2.45, 3.55, 0), .25)):
            i, j, e = (A(q) * (s, 1, 1) for q in (hip, knee, foot))
            b.put("Leg" + k + tag, limb([i - (j - i) * .12, i * .45 + j * .55, j + (j - i) * .06], [r * 1.02, r * .84], TEAL), studs=False)
            b.put("Shin" + k + tag, limb([j + (0, 0, .16), j * .62 + e * .38, j * .30 + e * .70, j * .06 + e * .94], [r * .98, r * .76, r * .54], DEEP), studs=False)
