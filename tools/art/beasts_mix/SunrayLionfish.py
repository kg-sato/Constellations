"""SunrayLionfish in the MIX look: coral lips cut as bars along the cubes, a square collar of wine and gold with five suns, a striped body in fine cubes"""
import importlib.util
import os

import numpy as np

import _fine as X


def of(name):
    """another file of this folder: the builder beside it has the same name"""
    s = importlib.util.spec_from_file_location("mix_" + name, os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


PUPIL, FIERCE, EYE = "slit", 1.0, 1.10
TILT, SIZE = {"Head": 4, "Jaw": 31}, {"Body": .62}
A = np.array
SNOW = ((196, 170, 176), (250, 240, 236), (255, 255, 255))
LIGHT, CORAL, WINE = (255, 206, 80), (255, 112, 96), ((92, 12, 38), (196, 36, 50), (255, 120, 104))


def lips(b, M, coral=CORAL):
    """bars of coral along the edge of both jaws"""
    B = M["Head"]
    s, h = B.snout, B.h * 1.15
    if s:
        z, c = s["z0"] + .35 * h, (s["x0"] + s["x1"]) / 2
        for e in (-1, 1):
            b.put("Head", X.seat(X.beam((c + e * (s["x1"] - s["x0"]) / 2, s["y0"] - .2 * h, z), (c + e * (s["wide"] / 2 + .5 * B.h), s["y1"] + 2 * B.h, z), (e, 0, 0), (0, 0, 1), h * .8, h, coral), B), studs=False)
        b.put("Head", X.seat(X.beam((s["x0"] - .5 * h, s["y0"], z), (s["x1"] + .5 * h, s["y0"], z), (0, -1, 0), (0, 0, 1), h * .9, h, coral), B), studs=False)
    B = M["Jaw"]
    h = B.h * .85
    lo, hi = B.box(-99, 99)
    front, _ = B.box(-99, 99, lambda p: p[:, 1] < lo[1] + 3 * B.h)
    z = hi[2] - .1 * h
    for e in (-1, 1):
        b.put("Jaw", X.seat(X.beam((e * abs(front[0]), lo[1] - .2 * h, z), (e * hi[0], lo[1] + .72 * (hi[1] - lo[1]), z), (e, 0, 0), (0, 0, 1), h * .8, h, coral), B), studs=False)
    b.put("Jaw", X.seat(X.beam((front[0] - .4 * h, lo[1], z), (-front[0] + .4 * h, lo[1], z), (0, -1, 0), (0, 0, 1), h * .9, h, coral), B), studs=False)


def before(b):
    lip = lambda mid, col: abs(mid[0]) < .05 and col[0] > 220 and col[1] < 150                                   # noqa: E731
    X.drop(b, "HeadFace", lip)
    X.drop(b, "JawFace", lambda mid, col: lip(mid, col) and mid[1] < -2.2)
    X.drop(b, "Body", lambda mid, col: -.15 < mid[1] < .55 and (abs(mid[0]) < .1 or mid[2] > 3.2) and abs(mid[0]) < 1.6 and not (col[0] > 225 and col[1] < 150 and mid[2] < 3.6))
    X.drop(b, "BodyGlow", lambda mid, col: -.15 < mid[1] < .55 and 2.6 < mid[2])


def dress(b, M):
    lips(b, M)
    B, y, w = M["Body"], .30, .42
    lo, hi = (q + B.c for q in B.box(-99, 99, lambda p: abs(p[:, 1] - y) < w * .6))
    mid, hx, hz = (lo + hi) / 2, (hi[0] - lo[0]) / 2, (hi[2] - lo[2]) / 2
    ro = lambda t, g: X.square(A((mid[0], y + t, mid[2])), A((1.0, 0, 0)), A((0, 0, 1.0)), hx + g, hz + g, .32 * hx)      # noqa: E731
    d, m, l = X.tones(WINE)
    b.put("Body", X.rings([ro(-w / 2, .10), ro(w / 2, .10)], [m]), studs=False)      # closed behind: the body gets narrow at once
    d, m, l = X.tones("gold")
    for e in (-1, 1):
        q = e * w / 2
        b.put("Body", X.rings([ro(q - .06, -.05), ro(q - .06, .14), ro(q, .19), ro(q + .06, .14), ro(q + .06, -.05)], [d, m, l, d, d], loop=True), studs=False)
    stone = of("SunScarab").light
    for at, out, r in (((mid[0], y, lo[2] - .10), (0, 0, -1), .24), ((hi[0] + .10, y, mid[2] - .55), (1, 0, 0), .20), ((hi[0] + .10, y, mid[2] + .35), (1, 0, 0), .20), ((lo[0] - .10, y, mid[2] - .55), (-1, 0, 0), .20), ((lo[0] - .10, y, mid[2] + .35), (-1, 0, 0), .20)):
        stone(b, "Body", at, out, r, (0, 1, 0), LIGHT)
    hoop = of("LoomSpider").hoop
    for y, wide, metal in ((.98, .20, SNOW), (1.34, .12, "gold"), (1.68, .20, SNOW), (2.00, .12, "gold")):       # its stripes
        hoop(b, M, "Body", y, wide, metal, .05)
