"""RimeWolf in the MIX look: a hunter's iron shackle that it tore loose, frozen over; bracers and elbows of ice, icicles in its beard, three raised scars over its left eye"""
import sys

import numpy as np

import _fine as X

PUPIL, FIERCE, EYE = "slit", 1.0, 1.25
LEAN, COUNT, SLIM = 3, 32, {"lock": .84, "tuft": .8}
sys.modules["__main__"].MOST = 11600                        # ten of the Winter Egg stand in one film
A = np.array
DEEP, ICE, RIME, SCAR = (58, 124, 214), (136, 208, 250), (226, 244, 255), (255, 142, 160)
_tuft = X.tuft


def tuft(path, out, wide, high, shape, colours, *a, **k):
    """a lock is one long wedge whose end is frozen white"""
    was, X.LEAN[0] = X.LEAN[0], 3
    s = _tuft(path, out, wide, high, shape, colours, *a, **k)
    X.LEAN[0] = was
    if shape == "lock" or not isinstance(shape, str):
        for i in (-6, -5, -4, -3, -1):
            s.c[i] = X.lighter(RIME, (0, .3, 0, -.12, 0, .3)[i])
    return s


X.tuft = tuft


def shard(p, way, long, r, n=5):
    """a splinter of ice: thickest in its lower third"""
    p, d = A(p, float), X.unit(way)
    x = X.unit(np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)))
    y = np.cross(d, x)
    return X.rings([X.ring_of(n, p + d * long * t, x, y, r * k) for t, k in ((0, .55), (.28, 1), (.72, .60), (1, .06))], [DEEP, ICE, RIME])


def lock(at, r):
    x, z, o = np.eye(3)[0], np.eye(3)[2], A((0, -1.0, 0))
    d, m, l = X.tones("iron")
    return X.join(X.rings([X.square(at + o * h, x, z, r * k, r * 1.2 * k, .3 * r) for h, k in ((-.08, 1), (.10, 1), (.14, .80))], [m, l]),
                  X.rings([X.ring_of(6, at + o * h + z * .22 * r, x, z, .26 * r) for h in (.10, .155)], [d * .4]), X.rings([X.square(at + o * h - z * .28 * r, x, z, .11 * r, .36 * r, .03 * r) for h in (.10, .155)], [d * .4]))


def before(b):
    X.drop(b, "Needles", lambda mid, col: True)
    p = b.pet.parts["Head"]                                 # the painted scars: raised ones take their place
    p.cols = [(46, 56, 86) if c[0] > 240 and c[1] < 160 else c for c in p.cols]


def dress(b, M):
    for x, y, z, q in ((1.75, -.75, 4.45, .95), (-1.75, -.55, 4.70, .85), (1.45, .55, 4.95, .70), (-1.40, .85, 4.60, .62), (.10, .35, 5.45, .78)):
        d = A((x * .10, .35, 1.0)) * q
        b.put("Needles", shard(A((x, y, z)) - d * .56, d, 1.06 * np.linalg.norm(d), .15 * q + .02), studs=False)
    B = M["Head"]
    nose = b.heads[0].at((0, -1.5, 0))[1]
    X.drop(b, "Head", lambda mid, col: mid[1] < nose and abs(mid[0]) < .1)
    X.nose(b, B, "Head", (58, 50, 86))
    ring, mid, _ = max(B.eyes, key=lambda e: e[1][0])       # the scars: three claws over the brow
    top, h = ring[:, 2].max(), B.h
    for dx, up, down in ((-.12, 1.7, .7), (.08, 2.3, 1.0), (.28, 1.9, .5)):
        z0, z1, x = top + up * h, top - down * h, mid[0] + dx + .10
        y = B.into(B.face(B.back((x, mid[1], top + .5 * h)), B.R @ A((0, -1.0, 0))))[1]
        b.put("Head", X.seat(X.beam((x + .07, y - .01, z0), (x - .07, y - .01, z1), (0, -1, 0), (1, 0, 0), .06, .10, SCAR), B), studs=False)
    lo, hi = M["ShinFL"].box(.92, 1.30)                     # the shackle, its chain frozen stiff
    b.put("ShinFL", X.cuff((lo[0], lo[1], .92), (hi[0], hi[1], 1.32), "iron", "iron", .10, .055, buckle=False), lock(A(((lo[0] + hi[0]) / 2, lo[1] - .12, 1.12)), .20), studs=False)
    x, y = hi[0] + .14, (lo[1] + hi[1]) / 2
    path = [(x, y, 1.12), (x + .18, y + .02, .86), (x + .22, y + .14, .50), (x + .24, y + .42, .16)]
    b.put("ShinFL", X.chain(path, .46, .32, .068, "iron", (1, 0, 0)), *[shard((x + .02 + .10 * i, y + .02 + .08 * i, .98 - .28 * i), (.12, .05, -1), .34 - .06 * i, .055, 4) for i in range(2)], studs=False)
    lo, hi = M["ShinFR"].box(.98, 1.40)                     # ice that has grown round the other foreleg
    b.put("ShinFR", X.cuff((lo[0], lo[1], .96), (hi[0], hi[1], 1.36), (ICE, RIME, RIME), (ICE, RIME, RIME), .10, .05, buckle=False, rivets=False), studs=False)
    for y, z, q in ((lo[1] + .10, 1.10, .62), ((lo[1] + hi[1]) / 2, 1.16, .84), (hi[1] - .08, 1.10, .60)):
        b.put("ShinFR", shard((lo[0] - .02, y, z), (-.50, .30, 1), q, .13), studs=False)
    for tag in ("LegHL", "LegHR"):                          # and out of its haunches
        s = 1 if tag[-1] == "L" else -1
        for y, z, q in ((1.10, 2.62, .60), (1.52, 2.86, .80), (1.92, 2.60, .54)):
            p = M[tag].face((s, y, z), (s, 0, 0))
            b.put(tag, shard(p - A((.10 * s, 0, 0)), (.55 * s, .55, .8), q, .14), studs=False)
    v = A([tuple(q) for q in b.pet.parts["Mane"].verts])    # icicles under the ruff
    for x, y, long in ((0, -3.0, .62), (.40, -2.95, .84), (.78, -2.7, .60), (1.02, -2.2, .72), (1.05, -1.6, .54)):
        near = v[np.hypot(v[:, 0] - x, v[:, 1] - y) < .30]
        if len(near):
            s = shard((x, y, near[:, 2].min() + .16), (x * .12, .05, -1), long, .095)
            b.put("Mane", *([s, X.mirror(s)] if x else [s]), studs=False)
