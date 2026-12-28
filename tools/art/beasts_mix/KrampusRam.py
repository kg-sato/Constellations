"""KrampusRam in the MIX look: ringed horns that coil, a coat of pleats cut from blocks with its rim of fur, a belt with a buckle and a cast bell, wrist cuffs,
round links of ice with icicles, fingers of blocks that carry its claws"""
import math
import sys

import numpy as np

import _fine as X

PUPIL, FIERCE, EYE = "wide", 1.0, 1.15                      # the lying pupil of a ram
LEAN, COUNT, SIZE = 3, 29, {"ShinL": .75, "ShinR": .75}
sys.modules["__main__"].MOST = 11700                        # ten of the Winter Egg stand in one film
A = np.array
RED, WINE, PELT, LIGHT = (212, 38, 48), (126, 18, 38), (66, 54, 76), (84, 156, 255)
ICE = ((40, 104, 206), (124, 198, 250), (232, 248, 255))
FIST = A((-2.62, -1.50, 5.88))
_refine = X.refine
X.refine = lambda s, unit_=1.0, most=90: _refine(s, unit_ * 1.4, most)      # noqa: E731   only the larger pieces get bevels


def shard(p, way, long, r, n=5):
    p, d = A(p, float), X.unit(way)
    x = X.unit(np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)))
    y = np.cross(d, x)
    return X.rings([X.ring_of(n, p + d * long * t, x, y, r * k) for t, k in ((0, .55), (.28, 1), (.72, .60), (1, .06))], list(ICE))


def before(b):
    X.drop(b, "Body", lambda mid, col: abs(mid[0]) < .12 and 2.35 < mid[2] < 2.95 and col[1] > 60 and mid[1] < 1.2)
    X.drop(b, "Body", lambda mid, col: abs(mid[0]) > .15 and col[0] > 80 and col[1] < 70)       # four of the five rags of its skirt: thighs and coat hide them
    X.drop(b, "Bell", lambda mid, col: True)
    X.drop(b, "Head", lambda mid, col: True)
    X.drop(b, "Chain", lambda mid, col: mid[2] > 3.38)
    for tag in "LR":
        X.drop(b, "Fore" + tag, lambda mid, col: col[0] > 1.5 * col[2])
        p = b.pet.parts["Fore" + tag]                       # forearm and hand: dress() builds them of blocks that lie as they reach
        old = [i for i, u in enumerate(p.uvs) if not u]
        p.sign = [False] * len(old)
        for k in ("faces", "cols", "uvs"):
            setattr(p, k, [getattr(p, k)[i] for i in old])


def fingers(b, tag, wrist, down, palm, side, s, curl):
    """the hand of _brute.hand in blocks: two for each finger, up to its claw"""
    d, c = X.unit(down), A(palm, float)
    c = X.unit(c - d * (c @ d))
    w = np.cross(d, c)
    w = w if w[0] * side > 0 else -w
    at = lambda x, y, z: A(wrist, float) + (w * x + c * y + d * z) * s                                          # noqa: E731
    got = [((-.34, .02, .05), (-.66, .16, .42), (-.68, .34, .72), .15)]
    for i in range(4):
        q = 2 * i / 3 - 1
        n = 1 - .14 * q * q
        got.append(((q * .34, 0, .45), (q * .40, .05 + .10 * curl, .62 + .36 * n), (q * .42, .10 + .52 * curl, .66 + .66 * n), .125))
    palm_ = [at(x, y, z) for z in (-.10, .66) for x, y in ((-.46, -.22), (.46, -.22), (.46, .22), (-.46, .22))]
    b.put("Fore" + tag, X.rings([palm_[:4], palm_[4:]], [PELT]), studs=False)
    for p0, p1, p2, r in got:
        p0, p1, p2 = at(*p0), at(*p1), at(*p2)
        for a, z, k, t in ((p0, p1, 1.0, 0), (p1, p2, .88, .10)):
            e = X.unit(z - a)
            u = X.unit(w - e * (w @ e))
            v = np.cross(e, u)
            row = lambda p, k=k: [p + (u * i + v * j) * r * s * k for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]      # noqa: E731, B023
            b.put("Fore" + tag, X.rings([row(a - e * .05), row(z + e * .04)], [X.lighter(PELT, t)]), studs=False)


def dress(b, M):
    f, B = b.heads[0], M["Body"]
    u = np.linspace(0, 1, 13)
    phi, q = np.radians(-38 + 440 * u), 1.02 - .62 * u
    path = A(f.at((.34, -.16, .50))) + np.c_[.10 + 1.42 * u ** 1.15, .62 + np.sin(phi) * q, -.78 + np.cos(phi) * q] - (.10, 0, .02)
    h = X.ringed_horn(path, .43, (178, 142, 112), 9, .84)
    b.put("Head", h, X.mirror(h), studs=False)
    # the coat: pleats round the back, their hem is torn
    zs = (5.36, 5.12, 4.50, 3.60, 2.55, 1.75, 1.30)
    mid = lambda z: np.interp(-z, [-q for q in zs], (-.30, -.08, .12, .46, .78, 1.02, 1.12))                    # noqa: E731
    wide = lambda z: np.interp(-z, [-q for q in zs], (.90, 1.62, 1.80, 1.54, 1.44, 1.50, 1.52)) + .13          # noqa: E731
    deep = lambda z: np.interp(-z, [-q for q in zs], (.70, 1.02, 1.10, .96, .84, .78, .78)) + .13              # noqa: E731
    n = 11
    edge = np.radians(np.linspace(-104, 104, n + 1))
    for i in range(n):
        fold = .09 * (i % 2)
        cuts = (5.34, 4.96, 3.9 - .12 * (i % 3), 2.8 + .12 * (i % 2), (2.02, 2.14, 1.94)[i % 3])
        for j, (z1, z0) in enumerate(zip(cuts, cuts[1:])):
            out = .05 * (j % 2) + .03 * j
            row = lambda z, i=i, fold=fold, out=out: [(math.sin(a) * (wide(z) + e), mid(z) + math.cos(a) * (deep(z) + e), z) for a, e in ((edge[i], -.20), (edge[i + 1], -.20), (edge[i + 1], fold + out), (edge[i], fold + out))]      # noqa: E731
            b.put("Body", X.rings([row(z0), row(z1 + .03)], [F_mix(RED, WINE, .16 * j + .10 * (1 - i % 2))]), studs=False)
    lo, hi = B.box(2.48, 2.86, lambda p: (np.abs(p[:, 0]) < 1.15) & (p[:, 1] < 1.0))
    b.put("Body", X.cuff((lo[0], lo[1], 2.46), (hi[0], hi[1], 2.86), "leather", "gold", .11, .065), studs=False)
    at = A((.46, lo[1] - .40, 2.42))
    b.put("Bell", *X.bell(at, .42, "gold", 8), X.link(at + (0, .04, .30), (0, 0, 1), (1, 0, 0), .36, .24, .05, "gold"), X.link(at + (0, .16, .40), (0, 1, .4), (0, 0, 1), .34, .22, .05, "gold"), studs=False)
    for tag, el, wr in (("L", (2.28, .10, 3.60), (2.42, -.62, 2.62)), ("R", (-2.42, -.10, 4.30), (-2.62, -1.02, 5.25))):
        el, wr = A(el), A(wr)
        d = X.unit(wr - el)
        x = X.unit(np.cross(d, (0, 1, 0)))
        y = np.cross(d, x)
        for a, z, r, t in ((-.34, .46, .54, .04), (.40, 1.22, .48, 0)):
            s = X.rings([X.square(el + (wr - el) * k, x, y, r * q, r * q, .28 * r) for k, q in ((a, .86), (a + .10, 1), (z, .94))], [X.lighter(PELT, t)])
            b.put("Fore" + tag, s, studs=False)
        lt, gd = X.tones("leather"), X.tones("gold")
        o = el + (wr - el) * .80
        sq = lambda k, g: X.square(o + d * k, x, y, .47 + g, .47 + g, .15)                                     # noqa: E731, B023
        b.put("Fore" + tag, X.rings([sq(-.21, -.05), sq(-.21, .13), sq(-.12, .13), sq(-.10, .08), sq(.10, .08), sq(.12, .13), sq(.21, .13), sq(.21, -.05)], [gd[0], gd[2], gd[1], lt[1], gd[1], gd[2], gd[0], gd[0]], loop=True), studs=False)
        b.put("Fore" + tag, *[X.stud(o + e * .55, e, .08, "gold") for e in (x, -x, y, -y)], studs=False)
    fingers(b, "L", (2.42, -.62, 2.62), (.10, -.42, -1), (-.55, -.8, .1), 1, 1.02, .55)
    fingers(b, "R", (-2.62, -1.02, 5.25), (-.10, -.25, 1), (.35, -1, -.1), -1, 1.02, 1.15)
    path = [FIST + q for q in ((.62, .10, -.05), (.20, -.18, .12), (-.40, -.20, .02), (-.78, -.30, -.70), (-.86, -.45, -1.65), (-.70, -.60, -2.52))]
    b.put("Chain", X.chain(path, .62, .42, .095, ICE), *[shard(FIST + p, (0, 0, -1), long, .075, 4) for p, long in (((-.60, -.26, -.34), .46), ((-.84, -.38, -1.16), .56), ((-.80, -.50, -1.98), .40))], studs=False)


def F_mix(a, c, t):
    return A(a, float) * (1 - t) + A(c, float) * t
