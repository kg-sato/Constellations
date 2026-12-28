"""CosmicLion, the example for the voxel look: a white star lion that prowls and roars, a mane of night in large pointed leaves, crown, cuffs, saddle cloth, a star on its tail.
    python tools/art/beasts_voxel/CosmicLion.py        writes assets/models/BeastsVoxel/CosmicLion.glb, .json; _studio.py draws it"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import A, Animal, ball, drop, sheet, star, tube, unit  # noqa: E402

COAT, UNDER, SOCK = (214, 184, 200), (176, 146, 180), (98, 72, 152)
GOLD, BRASS, SHINE = (246, 180, 52), (196, 122, 34), (255, 226, 130)
NIGHT, CLOTH, STAR = (44, 28, 104), (58, 42, 146), (120, 236, 255)
TONES = dict(coat=COAT, pale=(242, 228, 231), under=UNDER, sock=SOCK, ear=(214, 150, 196), root=(52, 32, 130))
LEGS = {"FL": ((.88, -1.35, 2.42), (1.12, -1.20, 1.46), (1.10, -1.98, .70), (1.12, -2.52)), "FR": ((-.88, -1.35, 2.42), (-1.12, -.66, 1.42), (-1.08, -.92, .70), (-1.10, -1.36)),
        "HL": ((.74, 1.55, 2.72), (.96, 1.12, 1.62), (.94, 2.12, .96), (.98, 1.84)), "HR": ((-.74, 1.55, 2.72), (-.96, .92, 1.62), (-.94, 1.72, .92), (-.98, 1.38))}
DEEP, MID, LIGHT = [(46, 28, 120), (78, 42, 172), (108, 54, 204)], [(58, 34, 146), (100, 50, 200), (148, 70, 226)], [(78, 42, 172), (134, 64, 220), (196, 104, 240)]


def mane(a):
    mass = [(-3.42, 3.30, .84, .96, .90), (-3.26, 3.30, 1.16, 1.28, 1.20), (-3.00, 3.30, 1.42, 1.50, 1.42), (-2.55, 3.26, 1.58, 1.62, 1.46), (-2.05, 3.18, 1.58, 1.56, 1.36), (-1.50, 3.08, 1.44, 1.34, 1.16), (-1.00, 3.00, 1.24, 1.06, .96),
              (-.40, 2.98, 1.10, .82, .80), (.6, 2.98, 1.0, .72, .7)]
    rounds = [(-1.72, 11, 122, 1.35, .40, .02, DEEP), (-2.10, 14, 164, 1.50, .43, .02, DEEP), (-2.50, 16, 180, 1.55, .43, .03, MID), (-2.88, 17, 180, 1.50, .42, .03, MID), (-3.26, 18, 180, 1.25, .36, .04, LIGHT)]
    a.rounds("Mane", mass, rounds, 5, ((-3.36, -3.1, -2.5, -1.8, -.75), (44, 26, 112)), (-2.1, 3.1, 1.70))


def tail(a):
    line = [(0, 2.25, 3.22), (.10, 2.78, 2.86), (.45, 3.26, 2.62), (.86, 3.50, 2.86), (.95, 3.48, 3.30)]
    a.add("Tail", tube(line, [.20, .15, .125, .12, .12], [COAT, COAT, COAT, UNDER, SOCK], n=8, m=11))
    axis = lambda t: A(line[-1]) + A(0, .20 * t * t, t)     # the tuft is a brush that leans back                 # noqa: E731
    a.tuft("Tail", axis, ((-.12, 6, .84, .25), (.02, 5, 1.04, .20), (.26, 3, 1.04, .10)), MID[:2] + LIGHT[2:])
    a.add("TailGlow", star(axis(1.50), (.3, -1, 0), (0, 0, 1), .34, .10, STAR, 4, .26))


def crown(a, h):
    at = lambda g, k, z: h.at((np.sin(g) * .68 * k, -.20 - np.cos(g) * .60 * k, 1.00 + z - .10 * np.cos(g)))      # noqa: E731
    up = h.R @ A(0, 0, 1)
    prof = ((.93, .0), (1.03, -.02), (1.08, .04), (1.03, .09), (1.03, .19), (1.08, .23), (1.03, .28), (.93, .26))
    a.add("Head", sheet([[at(2 * np.pi * i / 16, k, z) for k, z in prof] for i in range(17)], [[BRASS, GOLD, SHINE, GOLD, GOLD, SHINE, GOLD, BRASS]] * 17, True, True, (False, False)))
    for i, g in enumerate(np.radians((0, 38, -38, 76, -76))):
        long, w = (.60, .46, .46, .40, .40)[i], .17 if i else .21
        o, out = at(g, 1.02, .20), unit(at(g, 2, .2) - at(g, 1, .2))
        x = unit(np.cross(up, out))                         # a point like a spearhead, straight to its tip
        ring = lambda t, k: [o + up * t * long + out * (.05 * t) + x * u * w * k + out * v * .06 for u, v in ((-1, 0), (0, 1), (1, 0), (0, -1))]     # noqa: E731, B023
        a.add("Head", sheet([ring(-.12, .55), ring(.12, .62), ring(.40, 1.0), ring(1.0, .03)], np.clip([[A(c) * q for q in (.92, 1.1, .92, .8)] for c in (BRASS, BRASS, GOLD, SHINE)], 0, 255), False, True, (False, True)))
        if i:
            a.add("Head", ball(at(g, 1.09, .135), A(.07, .07, .085), STAR if i > 2 else (196, 84, 232), 6, 4))
    a.add("HeadGlow", star(at(0, 1.22, .36), h.R @ A(0, -1, .10), up, .34, .13, STAR, 4, .30))


def cuffs(a):
    for tag, (h, k, w, f) in LEGS.items():
        if tag[0] == "F":
            at, R = a.ring("Shin" + tag, k, w, .60, .45, .47, .30, band=CLOTH)
            c, n, S = at(0, -.50, .15), -R[:, 2], np.stack([R[:, 0], -R[:, 2], R[:, 1]], 1)
            a.add("Shin" + tag, ball(c, A(.155, .07, .155), GOLD, 8, 5, S), ball(c + n * .055, A(.105, .06, .105), STAR, 6, 5, S))
        else:
            a.ring("Shin" + tag, A(w) + (0, .02, .1), (f[0], f[1] + .16, .34), .30, .38, .39, .17, band=GOLD)


def cloth(a):
    """the saddle cloth: it lies on back and flanks, three points a side, a hem of gold"""
    y0, y1, m = -.50, .66, 11                               # it ends before the thigh, which swings under it
    ys = np.linspace(y0, y1, m)
    side = [(1.27, 3.02), (1.26, 3.36), (1.10, 3.62), (.72, 3.85), (0, 3.92)]
    line = lambda y: (2.78 - .34 * abs(np.sin(np.pi * 3 * (y - y0) / (y1 - y0))) ** .75)                         # noqa: E731
    rows, cols = [], []
    for y in ys:
        half = [(1.29, line(y)), (1.285, (line(y) + 3.02) / 2), *side]
        ring = half + [(-x, z) for x, z in half[-2::-1]]
        rows.append([(x, y, z) for x, z in ring])
        c = [A(NIGHT) * 1.0, A(CLOTH), A(CLOTH), A(CLOTH) * 1.05, A(CLOTH) * 1.10, A(CLOTH) * 1.15, A(CLOTH) * 1.18]
        cols.append(c + c[-2::-1])
    a.add("Body", sheet(rows, np.clip(cols, 0, 255), True, False, (False, False)))         # one skin only: its edges are hidden in the hem
    for s in (1, -1):
        hem = [(s * 1.30, y, line(y)) for y in np.linspace(y0, y1, 19)]
        a.add("Body", tube(hem, [.052] * 19, GOLD, (1, 0, 0), 5, 19))
        for i in range(3):
            y = y0 + (y1 - y0) * (i + .5) / 3
            a.add("Body", drop((s * 1.31, y, 2.46), (s * 1.32, y, 2.14), .07, .07, (s, 0, 0), SHINE, .0, 4, 6))
        a.add("Body", star((s * 1.30, (y0 + y1) / 2, 3.02), (s, 0, 0), (0, 0, 1), .30, .06, SHINE, 4, .30))
    for y in (y0, y1):
        hem = [(1.30, y, line(y)), (1.31, y, 3.0), *[(x + .02, y, z + .02) for x, z in side[1:]]]
        a.add("Body", tube(hem + [(-x, a, z) for x, a, z in hem[-2::-1]], [.052] * (2 * len(hem) - 1), GOLD, (0, 1, 0), 5, 17))


def build():
    a = Animal("CosmicLion", TONES, step=.17)
    a.trunk([(-2.40, .72, 2.20, 3.28), (-2.05, .98, 1.98, 3.52), (-1.30, 1.06, 1.92, 3.64), (-.40, 1.06, 1.96, 3.62), (.25, .96, 2.10, 3.54), (.90, .92, 2.20, 3.56), (1.50, .99, 2.20, 3.64), (2.05, .96, 2.24, 3.60),
             (2.46, .80, 2.42, 3.36)], ((.62, -.10, 2.66), (.60, .92, .74)), ((.60, 1.62, 2.98), (.62, .78, .66)), (-.70, 2.02, .33, 3.80), (.9, .9, 2.18))
    a.legs(LEGS, claw=GOLD)
    h = a.head("cat", (0, -2.86, 3.32), light=(28, 148, 240))
    a.ear(h, "L"), a.ear(h, "R")
    mane(a), tail(a), crown(a, h), cuffs(a), cloth(a)
    for s, tag in ((1, "HL"), (-1, "HR")):                  # a star of gold on each haunch
        c = A(LEGS[tag][0]) * .62 + A(LEGS[tag][1]) * .38 + (0, .06, .30)
        c[0] = s * np.abs(a.cells["Leg" + tag][0].piece(a.paint)["V"][:, 0]).max()
        a.add("Leg" + tag, star(c, (s, 0, .05), (0, 0, 1), .34, .10, GOLD, 4, .30))
    return a


if __name__ == "__main__":
    build().save()
