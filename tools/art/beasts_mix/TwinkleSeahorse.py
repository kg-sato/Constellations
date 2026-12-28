"""TwinkleSeahorse in the MIX look: square ringed armour round the cubes of neck, body and tail, a breastplate of cream lames, a gold faceplate with a pink stone"""
import numpy as np
from mathutils import Vector

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.15
TILT = {"Head": 11, "Jaw": 37}
SIZE = {"Tail": .5}
A = np.array
CORAL = ((150, 26, 92), (232, 74, 132), (255, 150, 178))
CREAM = ((204, 138, 150), (246, 220, 212), (255, 250, 240))
BACK = [(0, -.55, 6.62), (0, .22, 6.42), (0, .62, 5.65), (0, .42, 4.72), (0, -.10, 3.85), (0, -.26, 3.0), (0, .12, 2.2), (0, .62, 1.62)]
LINE = F.curve(BACK, 14)
THICK = np.interp(np.linspace(0, 1, 15), np.linspace(0, 1, 8), [.50, .60, .70, .98, 1.22, 1.14, .84, .60])
ROLL = F.curve([(0, .42, 1.85), (0, .98, 1.22), (0, 1.22, .42), (0, .92, -.38), (0, .12, -.72), (0, -.66, -.34), (0, -.76, .38), (0, -.22, .72), (0, .22, .36), (0, .08, -.02)], 20)


def before(b):
    guard = lambda m: abs(m[0]) > .6 and 4.2 < m[2] < 5.1                                                       # noqa: E731
    for part in ("Neck", "Body"):                           # the round rings and the belly scales; spikes and rivets stay
        X.drop(b, part, lambda m, c: c[2] > 90 and m[1] < .75 and not guard(m))
    X.drop(b, "Tail", lambda m, c: c[2] > 90)
    for part, line in (("Neck", LINE), ("Body", LINE), ("Tail", ROLL)):              # the old nails go, and the skin draws in, so that no cube comes through the armour
        X.drop(b, part, lambda m, c: 40 < c[2] < 130 and c[0] > 200 and abs(m[0]) > .1 and not guard(m) and m[1] < 1.6)
        p = b.pet.parts[part]
        for i in {j for f, u in zip(p.faces, p.uvs) if u for j in f}:
            v = A(tuple(p.verts[i]))
            o = line[np.argmin(np.linalg.norm(line - v, axis=1))]
            p.verts[i] = Vector(o + (v - o) * .86)


def section(line, thick, t, up0, k, g=0.0):
    """the square cross section of the armour at the place t (in steps) of a line: neighbours share their planes, so that no gap opens on the outside of a bend"""
    i, u = int(min(t, len(line) - 2)), t - int(min(t, len(line) - 2))
    at = lambda q: q[i] * (1 - u) + q[i + 1] * u                                                                # noqa: E731
    p, d, side = at(line), X.unit(at(np.gradient(line, axis=0))), A((1.0, 0, 0))
    up = np.cross(side, d)
    up = up if up @ up0(p) > 0 else -up
    r = at(thick) * k + g
    return X.square(p, side, up, r, r, .30 * r), p, up, d, r


def band(line, thick, t, up0, long=.92, k=1.02):
    """one ring of armour that flares out over the next one"""
    d, m, l = X.tones(CORAL)
    ro = lambda a, g: section(line, thick, t + a * long, up0, k * g)[0]                                        # noqa: E731
    return X.rings([ro(-.5, .82), ro(-.5, .98), ro(.28, 1.06), ro(.44, 1.11), ro(.5, 1.05), ro(.5, .82)], [d, m, l, d, d, d], loop=True)


def dress(b, M):
    back, mid = (lambda p: A((0, 1, .1))), A((0, .15, .15))
    part = lambda i: "Neck" if i < 5 else "Body"                                                                # noqa: E731
    for i in range(1, 14):
        b.put(part(i), band(LINE, THICK, i, back), studs=False)
        if i % 2:
            _, p, _, _, r = section(LINE, THICK, i + .05, back, 1.05)
            for s in (-1, 1):
                b.put(part(i), X.stud(p + (s * r, 0, 0), (s, 0, 0), .05 + .03 * r, "gold"), studs=False)
    for i in range(13, 0, -1):                              # the lames of its breast, the upper one on the lower one
        _, p0, up, d, r = section(LINE, THICK, i - .5, back, 1.0)
        _, p1, up1, _, r1 = section(LINE, THICK, i + .5, back, 1.13)
        more = .13 if i in (4, 5) else 0                    # where neck and body meet their cubes lie farther out
        a, z = p0 - up * (r + .05 + more), p1 - up1 * (r1 + .03 + more)
        n = X.unit(np.cross((1, 0, 0), z - a))
        n = n if n[1] < 0 else -n
        if i == 9:                                          # the star of its heart lies on this one
            heart = (a + z) / 2 + n * .17
        b.put(part(i), X.plate(a, n, z - a, r * .56, np.linalg.norm(z - a) * 1.12, CREAM, .06, .12, ridge=i in (4, 8), rivets=False), studs=False)
    old = np.mean(X.points(b, "BodyGlow", lambda m, c: m[1] < -1.2), 0)
    X.shift(b, "BodyGlow", lambda m, c: m[1] < -1.2, heart - old)
    thin = np.linspace(.64, .15, 21)
    for i in range(1, 18, 2):
        b.put("Tail", band(ROLL, thin, i, lambda p: p - mid, 1.25, 1.06), studs=False)
    B = M["Head"]
    g = B.snout                                             # the faceplate of a war horse: gold scales down the bridge of its snout
    c, long = (g["x0"] + g["x1"]) / 2, g["y1"] - g["y0"]
    for i, t in enumerate((.92, .62, .32)):
        y = g["y0"] + long * t
        z = B.into(B.face(B.back((c, y - .1, g["z0"])), B.R[:, 2]))[2]
        b.put("Head", X.seat(X.scale((c, y + .16, z + .02), (0, -.22, 1), (0, -1, 0), .52, .20 - .02 * i, "gold", .07), B), studs=False)
    w, t = g["x1"] - g["x0"], g["z1"] - g["z0"]
    for e in (-1, 1):
        b.put("Head", X.seat(X.hole((c + e * .25 * w, g["y0"], g["z1"] - .36 * t), (0, -1, 0), min(.11 * w, .14 * t), CORAL[2], 22 * e), B), studs=False)
    x, y0, y1 = .28 * w, g["y1"] - .15, np.mean([m[1] for _, m, _ in B.eyes]) + .40                        # nobody looks through the head between snout and eyes
    b.put("Head", X.seat(X.rings([[(c + s * x, y, z) for s, z in ((-1, g["z0"] + .03), (1, g["z0"] + .03), (1, g["top"]), (-1, g["top"]))] for y in (y0, y1)], [CORAL[0]]), B), studs=False)
    B = M["Jaw"]                                            # the floor of its mouth and a tongue
    lo, hi = B.box(-99, 99)
    for k, y0, h, col in ((.72, .10, .03, (110, 20, 74)), (.46, .24, .09, (250, 120, 160))):
        x, y = (hi[0] - lo[0]) / 2 * k, lo[1] + (hi[1] - lo[1]) * y0
        rect = lambda z, q=1.0: [(-x * q, y, z), (x * q, y, z), (x, hi[1], z), (-x, hi[1], z)]                   # noqa: E731, B023
        b.put("Jaw", X.seat(X.rings([rect(hi[2] - .05), rect(hi[2] + h, .8)], [col]), B), studs=False)
    for v in b.pet.parts["Neck"].verts:                     # not in one plane with the head
        v[0] *= 1.025
