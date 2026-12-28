"""NovaCaterpillar in the MIX look: stepped shields that lie along its rings, every heart a window of light in a gold rim, rivets, square elbows"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.1
TILT = {"Head": 9, "Jaw": 33}
A = np.array
LINE = F.curve([(1.55, 4.25, .52), (1.05, 3.35, .78), (.42, 2.42, 1.02), (.08, 1.42, 1.20), (0, .50, 1.52), (0, -.10, 2.42), (0, -.10, 3.52), (0, -.46, 4.55)], 7)
R = (.52, .74, .94, 1.10, 1.22, 1.20, 1.08, .92)
HOME = ("Coil3", "Coil2", "Coil", "Body", "Body", "Neck", "Neck2", "Neck3")
GLOW, BED = (255, 226, 96), ((66, 14, 58), (104, 20, 70), (190, 60, 140))
PLUM, SHELL, PLATE, TOP, HIDE = (104, 20, 70), (206, 62, 34), (255, 134, 44), (255, 196, 96), (246, 56, 164)


def before(b):
    for part in sorted(set(HOME)):
        X.drop(b, part, lambda m, c: c[0] < 150 and c[1] < 85 and (part[0] == "C" or abs(m[0]) < .3 and m[1] < -.5))          # the old settings of the hearts
        X.drop(b, part, lambda m, c: c[0] > 170 and 80 < c[1] < 150 and c[2] < 90)   # the shields and the balls of the elbows
    for i in range(1, 9):
        g = b.pet.parts["Heart%d" % i]
        g.verts, g.faces, g.cols, g.uvs, g.seen = [], [], [], [], {}


def dress(b, M):
    for part, up in (("Coil", .03), ("Coil3", .03), ("Coil2", .06)):                 # what lies on the ground shares the height of its cubes with its neighbour: they would flicker
        for v in b.pet.parts[part].verts:
            if v[2] > .25:
                v[2] += up
    for i, (p, part, q) in enumerate(zip(LINE, HOME, R)):
        _, t, side = F.along(LINE, i)
        up = np.cross(t, side)
        up = up if up @ A((0, .5, 1.0)) > 0 else -up
        side = np.cross(up, t)
        side = side * np.sign(side[0])
        long = np.linalg.norm(LINE[min(i + 1, 7)] - LINE[max(i - 1, 0)]) / (2 if 0 < i < 7 else 1) * .5

        def block(rows, cols, cut):                         # rows = (along, half its width, from, to), all but the first in sizes of the ring
            k = 1.10 if i < 3 else 1.0                      # the thin rings have large cubes under them
            return X.rings([X.square(p + t * z * long + up * q * (lo + hi) / 2 * k, side, up, w * q * k, (hi - lo) / 2 * q * k, cut * q) for z, w, lo, hi in rows], cols)        # noqa: B023
        b.put(part, block([(.98, .92, -.26, .84), (.84, 1.02, -.32, .94), (-.62, 1.10, -.36, 1.02), (-.70, 1.18, -.40, 1.10), (-1.04, 1.20, -.42, 1.12), (-1.10, 1.08, -.34, 1.02)],
                          [SHELL, PLATE, TOP, SHELL, PLUM], .26),
              block([(.62, .50, .5, .98), (.50, .60, .5, 1.12), (-.44, .66, .5, 1.20), (-.56, .56, .5, 1.08)], [TOP, TOP, SHELL], .14), studs=False)
        for s in (-1, 1):                                   # a stripe of its hide between two rivets on each flank
            o = p + side * s * q * (1.17 if i < 3 else 1.06) + up * q * .30
            b.put(part, X.beam(o + t * long * .52 - side * s * .03 * q, o - t * long * .40, side * s + up * .05, up, .05 * q, .20 * q, HIDE), studs=False)
            for z in (.60, -.48) if q > .8 else ():
                b.put(part, X.stud(p + side * s * q * (1.06 - .06 * z) + up * q * -.08 + t * long * z, side * s, .075 * q, "gold"), studs=False)
        heart = "Heart%d" % (i + 1)
        if i > 3:
            z, r = 1.36 if i == 4 else p[2] - .10, (.36 if i > 4 else .27) * q
            y = front(M, z, r)
            frame, light = X.panel((0, y - .03, z), (0, -1, 0), r, GLOW, BED, "gold", i, long=1.08)
            b.put(part, frame, studs=False)
            b.put(heart, light, studs=False)
        else:
            for s in (-1, 1):
                n = X.unit(side * s - up * .55)
                at = M[part].face(p - up * q * .55, n)
                frame, light = X.panel(at + n * .05, n, .25 * q, GLOW, BED, "gold", i)
                b.put(part, frame, studs=False)
                b.put(heart, light, studs=False)
        if i > 4:                                           # square elbows with a rivet
            j = i - 5
            for s in (-1, 1):
                hip = p + side * s * q * .84 - up * q * .34
                e = hip + A((s * (.72 + .12 * j), -.18, -.10 + .26 * j))
                d = X.unit(e - hip)
                v = X.unit(np.cross(d, (0, 1, 0)))
                w = np.cross(d, v)
                b.put(part, X.rings([X.square(e + d * a, v, w, k, k, .07) for a, k in ((-.27, .19), (-.19, .27), (.19, .27), (.27, .19))], [SHELL, PLATE, TOP]), X.stud(e + d * .27, d, .10, "gold"), studs=False)


def front(M, z, r):
    """the foremost cube of the standing rings about a height"""
    y = []
    for B in (M["Body"], M["Neck"], M["Neck2"], M["Neck3"]):
        c = B.c + B.lo + (np.argwhere(B.solid) + .5) * B.h
        c = c[(abs(c[:, 2] - z) < r * 1.2) & (abs(c[:, 0]) < r)]
        y += [c[:, 1].min() - B.h / 2] if len(c) else []
    return min(y)
