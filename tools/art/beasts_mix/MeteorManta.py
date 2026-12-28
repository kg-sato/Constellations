"""MeteorManta in the MIX look: two riveted iron bands that once held the meteor at its tail"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.15
TILT = {"Head": 4, "Jaw": 28}
BARE, SIZE = ("Head",), {"Head": .72}                         # with small cubes its flat round head was a pile of thin slabs, and they hid the pale brow
A = np.array
WHIP = F.curve([(0, 2.1, 2.54), (.05, 3.0, 2.30), (.16, 3.95, 2.42), (.30, 4.75, 3.15), (.34, 5.05, 4.25), (.25, 4.75, 5.20)], 12)


C = WHIP[-1] + (0, -.22, .42)                               # the middle of the meteor
LAVA, ROCK = (255, 112, 74), ((36, 28, 54), (84, 76, 108), (146, 132, 170))
G = (1 + 5 ** .5) / 2
SIDES = [X.unit(q) for s in (1, -1) for t in (1, -1) for x, y in ((s, t * G), (s * G, t / G)) for q in ((0, x, y), (x, y, 0), (y, 0, x))] + [X.unit((s, t, u)) for s in (1, -1) for t in (1, -1) for u in (1, -1)]


def PAINT(part, at, way, colour):
    """teal down to the lip, pale below it"""
    if part != "Head" or at[1] > -1.9 or colour[0] > 150 and colour[2] < 150:
        return colour
    return (62, 214, 178) if at[2] > 3.02 else (214, 222, 240) if min(colour) > 120 else colour


def before(b):
    b.game = 6.42                                           # as the carved twin measured it
    p = b.pet.parts["Tail2"]                                # the thin crust of the meteor falls to pieces as cubes: slabs take its place
    ok = [i for i, f in enumerate(p.faces) if not p.uvs[i] or np.linalg.norm(np.mean([tuple(p.verts[j]) for j in f], 0) - C) > 1.02 or max(p.cols[i]) > 170 or p.cols[i][1] > p.cols[i][2] + 8]
    p.faces, p.cols, p.uvs, p.sign = ([x[i] for i in ok] for x in (p.faces, p.cols, p.uvs, p.sign))
    for part in ("Runes", "RunesGlow"):                     # the hindmost stone hangs closer under the splinters of the meteor
        for v in b.pet.parts[part].verts:
            if v[1] > 2.2:
                v[2] += .15
                v[1] += .20


def slab(b, part, glow, at, out, r, seed, long=1.0):
    """a slab of basalt with broken edges on a bed of lava"""
    rnd = np.random.default_rng(seed)
    x = X.unit(np.cross((0, 0, 1), out)) if abs(out[2]) < .9 else A((1.0, 0, 0))
    y = np.cross(out, x)
    a = 2 * np.pi * (np.arange(6) + rnd.uniform(-.25, .25, 6)) / 6
    k = rnd.uniform(.84, 1.12, 6) * r
    ro = lambda q, z: A(at) + np.outer(np.cos(a) * k * q, x) + np.outer(np.sin(a) * k * q * long, y) + A(out) * z                     # noqa: E731
    tone = [X.lighter(c, rnd.uniform(-.18, .14)) for c in ROCK]
    b.put(glow, X.rings([ro(1.24, -.10), ro(1.24, .045), ro(1.10, .07)], [LAVA]), studs=False)
    b.put(part, X.rings([ro(1.0, -.16), ro(1.0, .15), ro(.82, .23), ro(.30, .27)], [tone[0], tone[2], tone[1]]), studs=False)


def dress(b, M):
    c = C
    for i, n in enumerate(SIDES):
        slab(b, "Tail2", "Tail2Glow", c + n * .74, n, .25, i)
    d, m, l = X.tones("iron")
    for way, r in (((.35, 1, .1), .98), ((1, -.2, .25), 1.02)):
        w = X.unit(way)
        rows, cols = X.turned(c, w, [(-.12, r - .22), (-.12, r), (-.07, r + .06), (.07, r + .06), (.12, r), (.12, r - .22)], [d, l, m, l, d, d], 12)
        b.put("Tail2", X.rings(rows, cols, loop=True), studs=False)
        x = X.unit(np.cross(w, (0, 0, 1)))
        y = np.cross(w, x)
        for a in np.radians(np.arange(6) * 60 + 20):
            n = x * np.cos(a) + y * np.sin(a)
            b.put("Tail2", X.stud(c + n * (r + .05), n, .075, "iron"), studs=False)
    p, t, _ = F.along(WHIP, 11)
    b.put("Tail2", X.shackle(p - t * .15, t, .24, .30, "iron"), studs=False)
