"""TeslaEel in the MIX look: a banded body of blocks that lie as it coils, a broken mooring chain on an iron ring, gold cuffs with a spark on its horns,
its tesla rings, shells and the lost spear"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.2
A = np.array
YELLOW, AMBER, PALE, NAVY, NIGHT, BLUE = (255, 214, 52), (240, 156, 34), (255, 240, 178), (50, 60, 138), (28, 32, 80), (76, 100, 206)
LIGHT = (100, 240, 255)
PATH = [(-3.05, -1.1, 1.95), (-2.35, -1.75, .95), (-.7, -2.05, .62), (1.25, -1.65, .74), (2.2, -.1, .84), (1.65, 1.6, .94), (0, 2.3, 1.06), (-1.55, 1.55, 1.42), (-1.85, .25, 2.10), (-1.25, -.75, 3.10),
        (-.15, -.95, 4.20), (.50, -.25, 5.25), (.32, .42, 6.20), (0, .15, 7.02), (0, -.70, 7.42)]
THICK = [.16, .40, .58, .72, .82, .90, .98, 1.02, 1.0, .94, .86, .78, .70, .64, .56]
TUBES = (("Tail3", 0, 9), ("Tail2", 9, 17), ("Tail", 17, 25), ("Body", 25, 46), ("Neck", 46, 56))


def before(b):
    for n, _, _ in TUBES:                                   # the tubes: dress() cuts them as blocks
        p = b.pet.parts[n]
        old = [i for i, u in enumerate(p.uvs) if not u]
        p.sign = [False] * len(old)
        for k in ("faces", "cols", "uvs"):
            setattr(p, k, [getattr(p, k)[i] for i in old])


def dress(b, M):
    line = F.curve(PATH, 56)
    r = np.interp(np.linspace(0, 1, 57), np.linspace(0, 1, len(THICK)), THICK)
    way = np.gradient(line, axis=0)
    way /= np.linalg.norm(way, axis=1, keepdims=True)
    side = np.cross(way, (0, 0, 1))
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    up = np.cross(side, way)
    for name, a, z in TUBES:
        for i in range(a, z):
            dark = i % 4 == 3
            c, d = (line[i] + line[i + 1]) / 2, X.unit(line[i + 1] - line[i])
            q, k = np.linalg.norm(line[i + 1] - line[i]), (r[i] + r[i + 1]) / 2 * (.90 if dark else 1.0 + .03 * (i % 2))
            x = X.unit(side[i] - d * (side[i] @ d))
            u = np.cross(x, d)
            u = u if u @ up[i] > 0 else -u
            s = X.rings([X.square(c + d * q * t, x, u, k * .94, k * .94, .36 * k) for t in (-.56, .56)], [YELLOW])
            for j, g in enumerate(s.q):
                n = F.normal(g)
                h, w = n @ u, abs(n @ x)
                col = (.5 * A(NAVY) + .5 * A(BLUE) if dark else NAVY) if h > .9 else (NIGHT if dark else PALE) if h < -.9 else NAVY if dark else (YELLOW if h > -.2 else AMBER) if w > .3 else AMBER
                s.c[j] = np.clip(A(col, float) * (1 + .10 * n[2]), 0, 255)
            b.put(name, s, studs=False)
    # the mooring that it tore: an iron ring round the coil in front, round links that lie on the ground
    i = 10
    o, d = line[i], way[i]
    rows, cols = X.turned(o, d, [(-.20, r[i] * .95), (-.20, r[i] * 1.12), (-.12, r[i] * 1.22), (-.06, r[i] * 1.13), (.06, r[i] * 1.13), (.12, r[i] * 1.22), (.20, r[i] * 1.12), (.20, r[i] * .95)], [X.tones("iron")[k] for k in (0, 2, 1, 0, 1, 2, 0, 0)], 10)
    b.put("Tail2", X.rings(rows, cols, loop=True), studs=False)
    f = X.unit(A((0, -1.0, .25)) - d * (A((0, -1.0, .25)) @ d))
    p = o + f * r[i] * 1.20
    b.put("Tail2", X.stud(p, f, .20, "iron", 8), X.chain([p + f * .06, p + f * .22 + (.05, 0, -.36), (p[0] + .30, p[1] - .42, .10), (p[0] + .85, p[1] - .50, .10), (p[0] + 1.35, p[1] - .22, .10)], .50, .35, .072, "iron", (0, 0, 1)), studs=False)
    q = b.pet.parts["JawGlow"]                              # the light on its tongue: a cube of the jaw stood through it
    for v in q.verts:
        v.y, v.z = v.y - .04, v.z + .09
    h = b.heads[0]
    for s in (1, -1):                                       # gold cuffs with a spark on the great horns
        c = F.curve([h.at((q[0] * s, q[1], q[2])) for q in ((.34, .06, .34), (.62, .52, .66), (.66, 1.12, .72), (.52, 1.70, 1.06))], 12)
        for k, w in ((3, .40), (5, .36)):
            d = X.unit(c[k + 1] - c[k - 1])
            rows, cols = X.turned(c[k], d, [(-.09, w * .8), (-.09, w), (0, w * 1.12), (.09, w), (.09, w * .8)], [X.tones("gold")[t] for t in (0, 2, 1, 0, 0)], 8)
            b.put("Head", X.rings(rows, cols, loop=True), studs=False)
        d = X.unit(c[4] - c[2])
        o = X.unit(A((s, -.4, .2)) - d * (A((s, -.4, .2)) @ d))
        set_, light = X.jewel(c[3] + o * .42, o, .13, LIGHT, "gold", 6)
        b.put("Head", set_, studs=False)
        b.put("HeadGlow", light, studs=False)
