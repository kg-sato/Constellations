"""SirenManatee in the MIX look: the queen of the Starsea. Wings, fins, fluke and hair are waves of blocks that break; scales of mother-of-pearl lie under her crown
and down her breast; spires of twisted blocks, a string of pearls with a star stone, tusks in gold, guards of gold with a stone on her arms"""
import importlib.util
import math
import os

import numpy as np

import _fine as X
import beast_facets as F


def of(name):
    """another file of this folder: the builder beside it has the same name"""
    s = importlib.util.spec_from_file_location("mix_" + name, os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


PUPIL, FIERCE, EYE = "slit", .85, 1.18
TILT = {"Head": 6, "Jaw": 30}
A = np.array
LIGHT, PINK = (255, 226, 116), (238, 84, 146)
PEARL = ((214, 120, 172), (255, 206, 226), (255, 255, 255))
UP, TURN = A((0, 0, 1.0)), F.turn((6, 0, 0))
at = lambda *p: TURN @ A(p, float) * 1.50 + A((0, -1.62, 7.66))                                                  # noqa: E731  a place on her head, as in the builder
CROWN = at(0, .08, .80)


def wave(path, out, wide, high, shape, colours, tone=1.0, ridge=0.0, slant=0.0, part=(0, 1), cut=None):
    """a wave or a lock of water: blocks that follow the whole curve of it to its hook, each one a little narrower, the last one a smooth crest.
    The kit's own tuft() makes one straight wedge of every lock, and a wave has to break"""
    path, out = A(path, float), A(out, float)
    s, prof = np.linspace(0, 1, len(path)), A(shape, float)
    line = lambda t, x: A([np.interp(t, s, x[:, i]) for i in range(3)])                                         # noqa: E731
    cut = cut or ((0, .22, .40, .56, .70, .82, .92, 1) if X.LEAN[0] < 3 else (0, .26, .48, .66, .80, .91, 1))
    q, c = [], []
    for i, (a, z) in enumerate(zip(cut, cut[1:])):
        last, p, e = i == len(cut) - 2, line(a, path), line(z, path)
        d = X.unit(e - p)
        up = X.unit(line((a + z) / 2, out) - d * (line((a + z) / 2, out) @ d))
        side, long = np.cross(d, up), np.linalg.norm(e - p)
        size = lambda t, k, v: max(float(np.interp(t, prof[:, 0], prof[:, k])), .24) * v                        # noqa: E731
        rows = [(p - d * long * .10 * (i > 0), size(a + .02, 1, wide) * (.93 if i else 1), size(a, 2, high) * 1.08), (e + d * long * .05, size(z, 1, wide), size(z, 2, high) * 1.28)]      # each one comes out of the one before it
        if last:
            rows = [rows[0], (e, rows[0][1] * .16, rows[0][2] * .3)]
        col = np.clip(F.ramp(colours, float((a + z) / 2)) * tone, 0, 255)
        one = X.rings([[r + side * x * w + up * y * h for x, y in ((1, -.42), (.84, .85), (-.84, .85), (-1, -.42))] for r, w, h in rows], [col])
        q += one.q
        c += [X.lighter(x, .13) if abs(F.normal(g) @ up) < .6 and abs(F.normal(g) @ d) < .5 else x for g, x in zip(one.q, one.c)]
    return F.Skin(q, c)


_tuft = X.tuft
X.tuft = lambda path, out, wide, high, shape, *a, **k: _tuft(path, out, wide, high, shape, *a, **k) if isinstance(shape, str) else wave(path, out, wide, high, shape, *a, **k)
X.snouts = lambda b, M: None                                # large round nostrils would make a pig of her: dress() cuts two narrow ones


def spire(o, way, long, r, colours, n=5):
    """a shell like a tower: square blocks, each turned a little against the one below"""
    w = X.unit(way)
    x = X.unit(np.cross(w, (0, 1, .01)))
    y, got = np.cross(w, x), []
    ts = 1 - (1 - np.linspace(0, 1, n + 1)) ** 1.25
    for i in range(n):
        t = math.radians(24 * i)
        u, v = x * math.cos(t) + y * math.sin(t), y * math.cos(t) - x * math.sin(t)
        k, col = r * (1.12 - .92 * (i / (n - 1)) ** 1.1), F.ramp(colours, i / (n - 1))
        lo, hi = o + w * long * (ts[i] - .02 * (i > 0)), o + w * long * ts[i + 1]
        e = .84 if i < n - 1 else .12
        rows = [X.square(lo, u, v, k, k, k * .3), X.square(lo * .3 + hi * .7, u, v, k, k, k * .3), X.square(hi, u, v, k * e, k * e, k * e * .3)]
        s = X.rings(rows, [col, X.lighter(col, .30)]) if X.LEAN[0] < 2 or n > 4 or i == n - 1 else X.rings([rows[0], rows[2]], [col])
        got.append(s)
    return X.join(*got)


def before(b):
    parts = b.pet.parts
    p = parts["Head"]                                       # the painted stripes make crumbs on small cubes; they come back as mail
    sea = lambda c: A((150, 214, 246)) * min(1.0, .62 + .45 * float(np.mean(c)) / 255)                           # noqa: E731
    p.cols = [tuple(sea(c)) if u and c[0] > c[1] + 20 and c[1] > 60 else c for c, u in zip(p.cols, p.uvs)]
    for n in ("LidL", "LidR"):
        parts[n].cols = [(58, 128, 204)] * len(parts[n].cols)
    X.drop(b, "Head", lambda mid, col: mid[1] < -2.9 and mid[2] < 7.5)                      # tusks
    X.drop(b, "HeadFace", lambda mid, col: abs(mid[0]) < .05 and col[1] < 150 or max(col) < 120)
    X.drop(b, "JawFace", lambda mid, col: abs(mid[0]) < .05 and col[0] > 220 and col[1] < 110)
    X.drop(b, "Body", lambda mid, col: mid[1] < 1.3 and abs(mid[0]) < 1.6 and not (mid[1] > .2 and col[2] < 200 and mid[2] > 4))      # plates, pearls and star of the breast
    X.drop(b, "BodyGlow", lambda mid, col: mid[1] < -1.9)
    X.drop(b, "Crown", lambda mid, col: mid[2] > CROWN[2] + .3 and mid[1] > CROWN[1] - .62)
    for t in "LR":
        X.drop(b, "Arm" + t, lambda mid, col: col[2] < 150 and mid[1] > -3.3)


def dress(b, M):
    of("SunrayLionfish").lips(b, M, PINK)
    B = M["Head"]
    f = lambda x, z: B.into(B.face(B.back((x, 0, z)), -B.R[:, 1]))                                               # noqa: E731
    top, s = max(r[:, 2].max() for r, _, _ in B.eyes), B.snout
    def brow(x):
        """the highest place of her forehead at x: there the cubes are not equally high"""
        z = B.box(-99, 99)[1][2] - .5 * B.h
        while f(x, z)[1] < 2 * B.h and z > top:
            z -= .5 * B.h
        return z
    for x in (-.50, 0, .50):                                # three scales of pearl under the crown
        z = brow(x)
        b.put("Head", X.seat(X.scale((x, f(x, z)[1] - .08, z + .16), (x * .25, -1, .30), (0, 0, -1), .60, .27, PEARL, .09), B), studs=False)
    if s:
        w, t = s["x1"] - s["x0"], s["z1"] - s["z0"]
        for e in (-1, 1):
            b.put("Head", X.seat(X.hole(((s["x0"] + s["x1"]) / 2 + e * .27 * w, s["y0"], s["z1"] - .30 * t), (e * .2, -1, 0), .075 * w, (96, 160, 214), 34 * e), B), studs=False)
    for e in (1, -1):                                       # tusks in two rings of gold
        line = F.curve([at(.42, -1.22, -.20), at(.62, -1.46, -.62), at(.68, -1.56, -1.12), at(.58, -1.84, -1.62)], 20)
        k = lambda q: q if e > 0 else X.mirror(q)                                                                # noqa: E731, B023
        b.put("Head", k(X.claw(line, .225, (255, 246, 228), up=(1, 0, 0))), studs=False)
        for i, r in ((4, .235), (8, .215)):
            b.put("Head", k(X.rings(*X.turned(line[i], line[i + 1] - line[i - 1], [(-.09, r * .8), (-.09, r * 1.12), (0, r * 1.30), (.09, r * 1.12), (.09, r * .8)], [X.tones("gold")[j] for j in (0, 2, 2, 0, 0)], 8), loop=True)), studs=False)
    B = M["Body"]
    for i, z in enumerate((6.02, 5.52, 5.02, 4.52, 4.02, 3.52)):                            # the mail of her breast, from above so that the lower ones look out below
        p = min((B.face((x, 0, z - d), (0, -1, 0)) for x in (-.3, .3) for d in (.05, .4)), key=lambda q: q[1])
        b.put("Body", X.scale((0, p[1] - .05 - .015 * (i % 2), z + .14), (0, -1, .16), (0, 0, -1), .80, .56 + .05 * min(i, 3), PEARL, .10), studs=False)
    ring = [A((1.12 * math.sin(a), -1.45 - .62 * math.cos(a), 6.42 - .42 * math.cos(a))) for a in np.radians(np.linspace(-84, 84, 9))]
    for i, q in enumerate(ring):                            # a string of pearls with a star stone
        if i != 4:
            p = B.face(q, (q[0] * .8, -1, 0))
            b.put("Body", X.stud(p + X.unit((q[0] * .8, -1, 0)) * .06, (q[0] * .8, -1, .2), .19, ((186, 160, 206), (244, 236, 250), (255, 255, 255)), 8, .9), studs=False)
    p = B.face((0, 0, 5.98), (0, -1, 0)) + (0, -.22, 0)
    b.put("Body", F.bare([F.gem(p, (0, -1, .1), 5, .52, .25, .13)]).paint(lambda c, n: F.mix((214, 136, 40), (255, 234, 140), np.clip(.45 + n[:, 2], 0, 1))), studs=False)
    set_, stone = X.jewel(p + (0, -.10, 0), (0, -1, .1), .17, LIGHT, "gold", 8)
    b.put("Body", set_, studs=False)
    b.put("BodyGlow", stone, studs=False)
    for t, e in (("L", 1), ("R", -1)):                      # a guard of gold with a stone on each arm
        el, wr = A((1.98 * e, -1.90, 4.25)), A((1.42 * e, -3.05, 3.65))
        of("SunScarab").lay(b, M["Arm" + t], "Arm" + t, el * .95 + wr * .05, el * .20 + wr * .80, UP, .34, "gold", .18)
        p = M["Arm" + t].face(el * .6 + wr * .4, UP)
        for q in X.jewel(p + (0, -.05, .20), (0, -.35, 1), .18, PINK, "gold", 8, up=(0, 1, 0)):
            b.put("Arm" + t, q, studs=False)
    way = X.unit(TURN @ A((0, .10, 1.0)))
    for a, long, r, lean in ((0, 1.55, .30, .10), (52, 1.20, .26, .34), (-52, 1.20, .26, .34), (108, .86, .23, .60), (-108, .86, .23, .60), (180, 1.05, .24, .25)):
        d = A((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
        o = CROWN + d * .60 + way * .05 + (A((0, .18, 0)) if a == 0 else 0)
        b.put("Crown", spire(o, way + d * lean * (1 if a else -.3), long * 1.27, r, [(0, (214, 60, 128)), (.35, (255, 140, 186)), (.7, (255, 232, 226)), (1, (255, 255, 255))], 5 if a == 0 else 4), studs=False)
