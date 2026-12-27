"""Moon rock for any creature: crescents, craters with a rim and a floor, chiselled boulders."""
import math

import numpy as np

from beast_facets import closed, hull, loft, turn
from beasts import _gear as G


def frame(look):
    """-> right, up and forward for something that faces `look`"""
    f = np.asarray(look, float) / np.linalg.norm(look)
    r = np.cross((0, 0, 1) if abs(f[2]) < .95 else (0, 1, 0), f)
    r /= np.linalg.norm(r)
    return r, np.cross(f, r), f


def crescent(at, look, r, wide, thick, span=250, roll=0.0, m=8):
    """a moon with two sharp tips and a sharp edge all round; its open side is up, `roll` turns it. r = from the middle to the thickest place"""
    x, y, f = frame(look)
    path, radii = [], []
    for i in range(m + 1):
        q = 2 * i / m - 1
        a, k = math.radians(roll + q * span / 2), math.cos(q * math.pi / 2) ** .8 if 0 < i < m else 0
        path.append(np.asarray(at, float) + (x * math.sin(a) - y * math.cos(a)) * (r + wide * (1 - k) * .55))
        radii.append((wide * k, thick * k) if k else 0)
    return loft(path, radii, 4, f, 0)


def crater(at, look, r, high=.14, n=8, floor=.46):
    """a ring wall with a sunken floor -> (the rock, the floor as a thin piece of its own, for a colour or a light)"""
    x, y, f = frame(look)
    ring = lambda q, h: [np.asarray(at, float) + (x * math.cos(a) + y * math.sin(a)) * q * r + f * h for a in (2 * math.pi * (i + .5) / n for i in range(n))]     # noqa: E731
    rows = [ring(1, -.16), ring(.98, .02), ring(.80, high), ring(.62, high * .92), ring(floor, .0)]
    side = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(rows) - 1) for i in range(n)]
    o = (len(rows) - 1) * n
    rock = closed(np.vstack(rows), side + [tuple(reversed(range(n))), tuple(o + i for i in range(n))])
    return rock, hull(ring(floor * 1.08, .035) + ring(floor * 1.0, -.05))


def boulder(c, r, seed=0, n=15, square=.62, rot=(0, 0, 0)):
    """a chiselled block: large flat sides, its corners a little uneven. square < 1 = boxier"""
    g = np.random.default_rng(seed)
    i = np.arange(n) + .5
    a, z = np.pi * (1 + 5 ** .5) * i + g.uniform(-.25, .25, n), np.clip(1 - 2 * i / n + g.uniform(-.06, .06, n), -1, 1)
    p = np.c_[np.cos(a) * np.sqrt(1 - z * z), np.sin(a) * np.sqrt(1 - z * z), z]
    p = np.sign(p) * np.abs(p) ** square
    return hull(p / np.abs(p).max(0) * np.asarray(r, float) @ turn(rot).T + np.asarray(c, float))


def ring(at, look, r, thick, n=8, wide=1.0):
    """a closed ring: a shackle, a link of a chain, a collar. thick = half its thickness, wide = how broad it is along `look` against that"""
    x, y, f = frame(look)
    v, q = [], []
    for i in range(n):
        a = 2 * math.pi * i / n
        d = x * math.cos(a) + y * math.sin(a)
        v += [np.asarray(at, float) + d * (r + e * thick) + f * h * thick * wide for e, h in ((1, -1), (1, 1), (-1, 1), (-1, -1))]
        q += [(i * 4 + k, i * 4 + (k + 1) % 4, ((i + 1) % n) * 4 + (k + 1) % 4, ((i + 1) % n) * 4 + k) for k in range(4)]
    return closed(v, q)


def chain(start, way, links, r, thick):
    """links that hang from `start` along `way`, every second one turned"""
    d = np.asarray(way, float) / np.linalg.norm(way)
    side = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0))
    side /= np.linalg.norm(side)
    return [ring(np.asarray(start, float) + d * i * r * 1.55, side if i % 2 else np.cross(d, side), r, thick, 6) for i in range(links)]


def runes(at, look, size=1.0, kind=0):
    """one of our own star signs (_gear.SIGNS) as filled strokes with soft ends that never lie over each other -> [(points, widths), ...] for
    beast_facets.stroke, right and up seen along `look`. kind 0 = moon, 1 = star, 2 = drop. No letters of any alphabet: this is a children's game"""
    name = ("moon", "star", "drop")[kind % 3]
    p = [np.array(q, float) * size for q in G.SIGNS[name]]
    if name == "moon":                                      # the space between its outer and its inner line
        return [((p[0] + p[1]) / 2, np.linalg.norm(p[0] - p[1], axis=1))]
    (x, y), far, top = p[0][1], p[0][2][0], p[0][0][1]
    if name == "star":                                      # an upright spindle and a point on each side
        return [(np.array([(0, top), (0, y), (0, -y), (0, -top)]), np.array((0, 2 * x, 2 * x, 0))), *[(np.array([(s * x, 0), (s * far, 0)]), np.array((2 * y, 0))) for s in (1, -1)]]
    half = p[0][:4]
    return [(half * (0, 1), 2 * half[:, 0])]


def outline(name, w=.06):
    """a star sign of _gear.SIGNS as a broad band -> convex pieces [(right, up), ...] that touch but never lie over each other, for beast_facets.window; w = half its width"""
    out = []
    for line in G.SIGNS[name]:
        p = np.array(line, float)
        ring = np.linalg.norm(p[0] - p[-1]) < 1e-9
        p = p[:-1] if ring else p
        d = np.diff(np.vstack([p, p[:1]]) if ring else p, axis=0)
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        if not ring and any(np.linalg.norm(p[-1] - np.array(q[0])) < 1e-9 for q in G.SIGNS[name] if q is not line):
            p[-1] -= d[-1] * w * 1.15                       # it ends at the edge of the ring that it leads to
        n, side = np.c_[-d[:, 1], d[:, 0]], []
        for k in range(len(p)):
            a, b = (n[k - 1], n[k]) if ring else (n[max(k - 1, 0)], n[min(k, len(n) - 1)])
            m = (a + b) / np.linalg.norm(a + b)
            side.append(m * w / max(m @ a, .34))
        q = range(len(p)) if ring else range(len(p) - 1)
        out += [[p[k] + side[k], p[(k + 1) % len(p)] + side[(k + 1) % len(p)], p[(k + 1) % len(p)] - side[(k + 1) % len(p)], p[k] - side[k]] for k in q]
    return out
