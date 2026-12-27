"""What the creatures of the Astral Pantheon share: constellations that lie on a body, star stones in settings, great ribbed horns, belts that hug.
Use: from beasts import _s12_zodiac as Z
    ground = Z.Ground(body)                                             the surface things are laid on (one Skin or several)
    lines, stars = Z.sky(ground, at, look, pts, links, size)            a constellation; pts = [(right, up, size of the star), ...], links = [(i, j), ...]
    gold, gems = Z.stone(at, look, r)                                   a cut star stone in its setting
    shape, thread = Z.ribbed(path, r, ribs)                             a horn with a root collar, ribs that close up towards the tip, and a worn tip
    band = Z.girdle(ground, middle, axis, wide, thick)                  a belt, collar or bracelet that follows the surface all round
    python tools/art/turn.py tools/art/beasts/_s12_zodiac.py            checks that every shape is closed"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import beast_facets as F  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

A = np.array


def unit(v):
    v = np.asarray(v, float)
    return v / max(np.linalg.norm(v), 1e-9)


class Ground:
    """a surface that things are laid on"""
    def __init__(self, *skins):
        v, f = [], []
        for s in skins:
            for q in s.q:
                f.append(tuple(range(len(v), len(v) + len(q))))
                v += [tuple(p) for p in q]
        self.tree = BVHTree.FromPolygons(v, f)

    def hit(self, start, way):
        """-> (place, direction out of the surface) where a ray meets it, or None"""
        p, n, _, _ = self.tree.ray_cast(Vector(start), Vector(way))
        return None if p is None else (A(p), A(n))

    def near(self, p):
        q, n, _, _ = self.tree.find_nearest(Vector(p))
        return A(q), A(n)


def plane(look, up=(0, 0, 1)):
    """right and up as one sees them who looks along `look`"""
    look = unit(look)
    r = unit(np.cross(look, up))
    return r, np.cross(r, look)


def sky(ground, at, look, pts, links, size=1.0, wide=.055, star=.20, up=(0, 0, 1), both=True, step=.22, lift=.035, far=3.0):
    """a constellation on a surface, seen along `look` -> (its lines, its stars, the places of the stars). size = studs of the file per unit of pts"""
    look = unit(look)
    r, u = plane(look, up)
    spot = lambda x, y: ground.hit(A(at, float) + (r * x + u * y) * size - look * far, look)                     # noqa: E731
    lines, stars, places = [], [], []
    for x, y, k in pts:
        h = spot(x, y)
        places.append(h[0] if h else None)
        if h:
            stars.append(F.gem(h[0] + h[1] * lift, h[1] * .6 - look * .4, 4, star * k, star * k * .34, .10 * k ** .5))
    for i, j in links:
        a, b = A(pts[i][:2], float), A(pts[j][:2], float)
        n = max(2, int(np.linalg.norm(b - a) * size / step))
        got = [spot(*(a + (b - a) * t)) for t in np.linspace(.06, .94, n + 1)]
        got = [g for g in got if g]
        if len(got) > 1:
            out = unit(sum(g[1] for g in got) - look)
            lines.append(F.loft([g[0] + g[1] * lift * .6 for g in got], [(wide * .5, lift)] * len(got), 4, out, 0))
    return (F.both(*lines), F.both(*stars), places) if both else (lines, stars, places)


def stone(at, look, r, n=8, points=0):
    """a cut stone in its setting -> (the setting, the stone); points = a star of that many points instead of a round one"""
    at, d = A(at, float), unit(look)
    up = (0, 0, 1) if abs(d[2]) < .8 else (0, 1, 0)
    if points:
        frame = F.gem(at + d * r * .04, d, points, r * 1.55, r * .72, r * .30)
        return [frame], [F.gem(at + d * r * .16, d, points, r * 1.12, r * .50, r * .36)]
    return ([F.loft([at - d * r * .5, at + d * r * .12, at + d * r * .30], [r * 1.42, r * 1.42, r * 1.10], n, up)],
            [F.loft([at, at + d * r * .34, at + d * r * .66], [r * .90, r * .90, r * .46], n, up)])


def shares(ribs, smooth, deep=.17, m=4):
    """where the rings of a ribbed horn lie (shares of its length) and how thick they are"""
    e = (1 - smooth) * (1 - np.linspace(1, 0, ribs + 1) ** 1.25)                                              # the ribs get closer towards the tip
    q, w = [0.0], [1.10]
    for a, b in zip(e, e[1:]):
        q += [a + (b - a) * .30, a + (b - a) * .78, b]
        w += [1.08, 1.02, 1 - deep]
    return q + [1 - smooth + smooth * i / m for i in range(1, m + 1)], w + [1.0] * m


def rings(stops, ribs, smooth, n=7, shade=.16):
    """a colour function for a whole ribbed horn, also a wound one: the ramp runs along it ring by ring, its grooves are darker"""
    q, w = shares(ribs, smooth)
    s = np.repeat([(a + b) / 2 for a, b in zip(q, q[1:])], n)
    k = np.repeat([.80 if min(a, b) < 1 and b >= a else 1.0 for a, b in zip(w, w[1:])], n)
    return lambda c, d: F.ramp(stops, np.r_[s, np.ones(len(c))][:len(c)]) * (np.r_[k, np.ones(len(c))][:len(c), None] + shade * d[:, 2:])


def ribbed(path, r, ribs=8, smooth=.34, n=7, up=(0, 0, 1), flat=.92, deep=.17, power=.62, tip=.0, side=(0, 0, 0), out=1.0):
    """a great horn -> (the horn, a thread that runs along it on the way `side` points). r = half width at the root; ribs that close up towards the tip;
    smooth = the share of its length without ribs; power < 1 = it stays thick for long; out = how far the thread lies from the middle"""
    c = F.curve(path, 72)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    s /= s[-1]
    at = lambda q: np.stack([np.interp(q, s, c[:, i]) for i in range(3)], -1)                                    # noqa: E731
    fat = lambda q: r * (max(1 - q, 0) ** power * (1 - tip) + tip)                                              # noqa: E731
    q, w = shares(ribs, smooth, deep)
    rad = [(fat(a) * b, fat(a) * b * flat) if a < 1 or tip else 0 for a, b in zip(q, w)]
    if tip:
        rad[-1] = (r * tip * .5, r * tip * .5 * flat)
    shape = F.loft(at(A(q)), rad, n, up, 0)
    side, t = A(side, float), np.linspace(.03, .94, 15)
    if not side.any():
        return shape, None
    p = at(t)
    way = np.gradient(p, axis=0)
    way /= np.linalg.norm(way, axis=1, keepdims=True)
    o = side - way * (way @ side)[:, None]
    o /= np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-9)
    f = A([fat(x) for x in t])
    return shape, F.loft(p + o * f[:, None] * out, [(max(x * .20, .02), max(x * .13, .015)) for x in f], 4, unit(o.mean(0)), 0)


def girdle(ground, middle, axis, wide=.3, thick=.08, n=18, start=0, turn=360, up=(0, 0, 1), sink=.05):
    """a band round a body, laid where rays from its middle leave the surface -> one closed shape. axis = the way the belt does not go;
    start, turn = only a part of the round, in degrees from `up` towards the right"""
    middle, axis = A(middle, float), unit(axis)
    x = unit(np.cross(axis, up) if abs(axis @ unit(up)) < .95 else np.cross(axis, (0, 1, 0)))
    y = np.cross(x, axis)
    ring = turn >= 359
    v, f = [], []
    a = np.radians(start + np.linspace(0, turn, n + (not ring), endpoint=not ring))
    for t in a:
        d = x * math.sin(t) + y * math.cos(t)
        far = []
        for e in (-.5, .5):
            h = ground.hit(middle + axis * wide * e, d)
            far.append(np.linalg.norm(h[0] - middle - axis * wide * e) if h else None)
        far = [q if q is not None else next((z for z in far if z is not None), 1.0) for q in far]
        for e, q, o in ((-.5, far[0], -sink), (-.5, far[0], thick * .7), (-.28, far[0] * .78 + far[1] * .22, thick), (.28, far[1] * .78 + far[0] * .22, thick), (.5, far[1], thick * .7), (.5, far[1], -sink)):
            v.append(middle + axis * wide * e + d * (q + o))
    m = len(a)
    for i in range(m if ring else m - 1):
        j = (i + 1) % m
        f += [(i * 6 + k, i * 6 + (k + 1) % 6, j * 6 + (k + 1) % 6, j * 6 + k) for k in range(6)]
    if not ring:
        f += [tuple(reversed(range(6))), tuple(range((m - 1) * 6, m * 6))]
    f = [t for q in f for t in (((q[0], q[1], q[2]), (q[0], q[2], q[3])) if len(q) == 4 else ((q[0], q[1], q[2]), (q[0], q[2], q[3]), (q[0], q[3], q[4]), (q[0], q[4], q[5])))]
    return F.closed(v, f)


def tone(low, high, base=.35, gain=.65):
    """a colour function: `high` on what looks up, `low` on what looks down"""
    return lambda c, n: F.mix(low, high, np.clip(base + gain * n[:, 2], 0, 1))


def grade(line, stops, shade=.14):
    """a colour function: the ramp runs along a line from its first to its last point"""
    p = F.curve(line, 40)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    s /= s[-1]
    return lambda c, n: F.ramp(stops, A([s[np.argmin(np.linalg.norm(p - q, axis=1))] for q in c])) * (1 + shade * n[:, 2:])


def ring(middle, axis, r, wide, thick, n=16, up=(0, 0, 1)):
    """a free hoop: r = its half width, wide along its axis, thick outwards"""
    middle, axis = A(middle, float), unit(axis)
    x = unit(np.cross(axis, up) if abs(axis @ unit(up)) < .95 else np.cross(axis, (0, 1, 0)))
    y = np.cross(x, axis)
    v = [middle + (x * math.sin(t) + y * math.cos(t)) * (r + o * thick) + axis * wide * e
         for t in np.linspace(0, 2 * math.pi, n, endpoint=False) for e, o in ((-.5, 0), (-.5, .7), (0, 1), (.5, .7), (.5, 0))]
    f = [(i * 5 + k, i * 5 + (k + 1) % 5, (i + 1) % n * 5 + (k + 1) % 5, (i + 1) % n * 5 + k) for i in range(n) for k in range(5)]
    return F.closed(v, [t for q in f for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))])


def test():
    import _hair as H
    box = F.bare([F.blob((0, 0, 0), (1, 1.4, 1))])
    g = Ground(box)
    lines, stars, _ = sky(g, (0, 0, 0), (-1, 0, 0), [(-.5, 0, 1), (.5, .3, 1)], [(0, 1)])
    assert len(lines) == 2 and len(stars) == 4, "a constellation lost a piece"
    for s in (ribbed([(0, 0, 0), (0, 1, 1), (0, 0, 2)], .3, side=(1, 0, 0))[0], ribbed([(0, 0, 0), (0, 1, 1), (0, 0, 2)], .3, side=(1, 0, 0))[1], girdle(g, (0, 0, 0), (0, 1, 0)),
              girdle(g, (0, 0, 0), (0, 1, 0), start=90, turn=120), ring((0, 0, 0), (0, 0, 1), 1, .2, .1), *lines, *stars, *stone((0, 0, 0), (1, 0, 0), .3)[0]):
        assert not H.holes(F.bare([s])), "a shape has a hole"
    print("TEST OK", flush=True)


if __name__ == "__main__":
    test()
