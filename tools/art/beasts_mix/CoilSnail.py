"""CoilSnail in the MIX look: throat plates with rims that lie on the square neck, a helmet with rivets and a copper rim, its white star large again on the banner,
a chain from the collar that once moored it"""
import math

import numpy as np

import _fine as X

PUPIL, FIERCE, EYE = "slit", 1.0, 1.1
A = np.array
SHELL, COPPER = ((198, 126, 72), (246, 206, 140), (255, 238, 200)), ((124, 60, 34), (222, 124, 60), (255, 190, 122))
sign = lambda mid, col: mid[1] > 1.8 and mid[2] > 2.5 and col.min() > 150                                       # noqa: E731


def before(b):
    X.drop(b, "Body", lambda mid, col: abs(mid[0]) < .06 and mid[1] < -1.4 and mid[2] < 3.3)
    b.star = [p for p in X.points(b, "Body", sign)]
    X.drop(b, "Body", sign)


def dress(b, M):
    for n, by in (("Tail", (.010, .012, .008)),):      # a hair aside: some of its faces lay in one plane with those of its neighbour
        for v in b.pet.parts[n].verts:
            v.x, v.y, v.z = v.x + by[0], v.y + by[1], v.z + by[2]
    N = M["Body"]
    for z, w, long in ((.94, .74, .60), (1.52, .76, .60), (2.10, .68, .60), (2.66, .60, .58), (3.16, .52, .54)):      # edge to edge: where they overlapped they cut through each other
        zs = np.array((z - .06, z - .24, z - .42, z - .60))      # each one leans as the neck does
        ys = np.array([min(N.face((e * w * .6, 0, h), (0, -1, 0))[1] for e in (-1, 0, 1)) for h in zs])
        k = float(np.clip((ys[0] - ys[-1]) / (zs[0] - zs[-1]), -.75, 0))
        b.put("Body", X.plate((0, (ys - k * (zs - z)).min() - .05, z), (0, -1, k), (0, -k, -1), w, long, SHELL, .10, .10, rivets=False), studs=False)
    if b.star:
        c = np.mean(b.star, 0)
        for y, o in ((c[1] - .02, -1),):
            star = lambda k, h, y=y, o=o: [(c[0] + math.sin(a) * r * k, y + o * h, c[2] + math.cos(a) * r * k * 1.2) for r, a in ((.50 if i % 2 == 0 else .15, i * math.pi / 4) for i in range(8))]      # noqa: E731
            b.put("Body", X.rings([star(1, -.06), star(1, .05), star(.45, .12)], [(214, 240, 255), (244, 252, 255)]), studs=False)
    f, g = b.heads[0], getattr(M["Head"], "snout", None)
    for s in (1, -1) if g else ():
        wide = g["x1"] - g["x0"]
        b.put("Head", X.seat(X.hole((.27 * wide * s, g["y0"], g["z0"] + .62 * (g["z1"] - g["z0"])), (.1 * s, -1, 0), .075 * wide, (196, 118, 66), 28 * s), M["Head"]), studs=False)
    for p in ((.26, -.90, .42), (.50, -.68, .52), (.74, -.36, .64), (.80, -.02, .62), (.70, .28, .50)):
        for s in (1, -1):
            b.put("Head", X.stud(f.at((p[0] * s, p[1], p[2])), (p[0] * s, p[1] - .2, .5), .075, COPPER, 6), studs=False)
    for s in (1, -1):                                       # a rosette where the cheek plate turns
        b.put("Head", X.stud(f.at((.76 * s, -.08, .06)), (s, -.2, 0), .15, COPPER, 8), studs=False)
    for s in (1, -1):                                       # torn moorings, bolted to the collar
        a = math.radians(152)
        o = A((math.sin(a) * 1.78 * s, .75 + math.cos(a) * 1.78, 1.42))
        out = A((math.sin(a) * s, math.cos(a), 0))
        b.put("Body", X.stud(o, out, .16, "iron", 8), X.chain([o + out * .10, o + out * .26 + (0, 0, -.30), o + out * .30 + (0, 0, -.66), o + out * .34 + (0, 0, -1.02)][:3 if s < 0 else 4], .34, .23, .05, "iron", out), studs=False)
