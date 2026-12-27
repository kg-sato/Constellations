"""What the creatures of Mount Olympus share: metals and marble, Greek key, round shield, helmet crest, leather strips, column drums.
Shapes are closed (corners, faces) for Beast.solid; plume() gives a Skin for b.put(part, skin, studs=False).

    metal(HI, MID, LO)                                a colour function, lighter on top
    key(path, out, high, n)                           a raised meander of n hooks along a line; out = the way it looks: a direction or fn(place)
    aspis(at, look, r)                                -> (bowl, rim, front): a round shield and the place in front of its middle
    plume(line, out, long, wide, colours, n)          the brush of a helmet crest along a line; rail(line, out, r) = the metal it stands in
    strips(line, out, down, long, wide)               -> (strips, studs): the leather skirt of a hoplite
    seat(T, skin), eyes(b, "HeadL", ...)              heads that are turned or stand beside the middle: made round (0, 0, 0), then set in their place
    drum(at, axis, r, high)                           a fluted piece of a column; broken = its upper end is split
    fissure(skin, at, look, pts, wide, light, dark)   -> (dark bed, fire): a crack that is laid on a surface instead of cut into it: 12 triangles a step
Horns, tusks, belts, collars, chains, spears, the laurel of a head and everything else come from _gear."""
import math

import numpy as np
from mathutils import Vector

import beast_facets as F
from beast_facets import curve, hull, loft, ramp
from beasts import _hair as H

A = np.array


def unit(v):
    v = np.asarray(v, float)
    return v / max(np.linalg.norm(v), 1e-9)


def metal(hi, mid, lo):
    return lambda c, n: ramp([(-1, lo), (-.15, mid), (.45, mid), (1, hi)], n[:, 2])


GOLD = metal((255, 236, 140), (250, 192, 52), (176, 100, 24))
BRONZE = metal((255, 196, 128), (212, 122, 62), (112, 54, 36))
MARBLE = metal((255, 253, 248), (236, 232, 228), (170, 176, 204))
BRASS = [(0, (112, 54, 36)), (.5, (212, 122, 62)), (1, (255, 200, 136))]       # bronze as a ramp for _gear


def frame(path, out):
    """per point of a line: place, the way along it, the way out, the way across"""
    p, got = np.asarray(path, float), []
    for i in range(len(p)):
        t = unit(p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)])
        o = np.asarray(out(p[i]) if callable(out) else out, float)
        o = unit(o - t * (o @ t))
        got.append((p[i], t, o, np.cross(o, t)))
    return got


def key(path, out, high=.22, n=6, line=.055, thick=.05):
    """a raised key line: one open hook to each of n equal pieces of the line. Only on open lines: never round a shield or as a wheel, never two
    of them against each other, so that no cross or sun wheel with bent arms can come out of it (docs/CREATURE_BRIEF.md, Signs and runes)"""
    c = curve(path, n * 4)
    g = frame(c, out)

    def put(u, v):
        x = min(max(u, 0), n) * 4
        i = min(int(x), n * 4 - 1)
        a, b, f = g[i], g[i + 1], x - i
        return (a[0] * (1 - f) + b[0] * f) + (a[3] * (1 - f) + b[3] * f) * v * high / 2, unit(a[2] * (1 - f) + b[2] * f), unit(a[1] * (1 - f) + b[1] * f), unit(a[3] * (1 - f) + b[3] * f)

    got, q = [], line / 2
    for i in range(n):
        dots = [(.0, -1), (.0, 1), (.72, 1), (.72, -.25), (.36, -.25)]
        for (u0, v0), (u1, v1) in [*zip(dots, dots[1:]), ((0, -1), (1, -1))]:
            pts = []
            for u, v, e in ((u0, v0, -1), (u1, v1, 1)):
                p, o, t, s = put(i + u, v)
                along = t if v0 == v1 else s * np.sign(v1 - v0)
                over = s if v0 == v1 else t
                pts += [p + along * e * q + over * w * q + o * z for w in (-1, 1) for z in (-thick * .6, thick)]
            got.append(hull(pts))
    return got


def ring(at, axis, r, n=16, a0=0.0, arc=360.0, up=(0, 0, 1)):
    """places on a circle (r, or (r sideways, r up)) round an axis, from the top on"""
    a = unit(axis)
    u = unit(np.asarray(up, float) - a * (np.asarray(up, float) @ a))
    s = np.cross(u, a)
    r = (r, r) if np.isscalar(r) else r
    return [np.asarray(at, float) + s * math.sin(t) * r[0] + u * math.cos(t) * r[1] for t in np.radians(a0 + arc * np.arange(n + 1) / n)]


def aspis(at, look, r, n=14, deep=.30):
    from beasts._mech import hoop
    at, d = np.asarray(at, float), unit(look)
    up = (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0)
    bowl = loft([at - d * r * .10, at, at + d * r * deep * .62, at + d * r * deep], [r * .70, r * .88, r * .56, r * .16], n, up)
    return bowl, hoop(at, d, r * .92, r * .10, r * .085, n), at + d * r * deep


def rail(line, out, r=.10):
    g = frame(line, out)
    return loft([p for p, *_ in g], [(r, r * 1.3)] * len(g), 6, g[len(g) // 2][2])


def plume(line, out, long, wide, colours, n=12, lean=.35, seed=1, grow=None):
    """thick bristle bundles that stand close beside each other along a line; their cut ends make a stepped edge. lean = how far they bend back along the
    line, long = one length or one for the start, the middle and the end; grow = every second one is longer by this share"""
    c = curve(line, n - 1)
    rnd, g = np.random.default_rng(seed), frame(c, out)
    ln = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(np.atleast_1d(long))), np.atleast_1d(long))
    apart = lambda x: np.clip(np.linalg.norm(np.gradient(x, axis=0), axis=1), .02, None)      # noqa: E731
    low, high = apart(c), apart(A([p + o * q + t * lean * q for (p, t, o, _), q in zip(g, ln)]))
    got = []
    for i, (p, t, o, s) in enumerate(g):
        q = ln[i] * (1 + (grow or .10) * (i % 2)) * rnd.uniform(.96, 1.04)
        u = np.linspace(0, 1, 7)[:, None]
        path = p + o * q * u + t * lean * q * u ** 2
        a, b = low[i] * .66, high[i] * .60                  # as wide as the gap at its root and at its tip, so that the brush stays closed
        got.append(H.sweep(path, np.tile(s, (7, 1)), 1, wide, ((0, a, .8), (.30, a * .7 + b * .3, 1), (.86, b, 1), (1, b * .80, .66)), colours, 1 if i % 2 else .86))
    return H.join(got)


def strips(line, out, down, long=.7, wide=.26, n=7, thick=.07):
    """hanging strips with a metal stud at the end of each"""
    c = curve(line, n - 1)
    a, b = [], []
    for i, (p, t, o, _) in enumerate(frame(c, out)):
        d = unit(np.asarray(down, float) + o * .10)
        w = unit(t - d * (t @ d))
        k = np.cross(w, d)
        k = k if k @ o > 0 else -k
        q = long * (1 if i % 2 else .92)
        a.append(hull([p + w * x * wide / 2 + d * y * q + k * z for x, y in ((-1, 0), (1, 0), (1, .86), (-1, .86), (0, 1)) for z in (-thick / 2, thick)]))
        m = p + d * q * .74 + k * thick
        b.append(hull([m + w * x * wide * .30 + d * y * wide * .30 for x, y in ((-1, 0), (1, 0), (0, 1), (0, -1))] + [m + k * thick * 1.1, m - k * thick]))
    return a, b


def drum(at, axis, r, high, flutes=9, broken=0.0, seed=1):
    """a fluted column piece, its middle at `at`"""
    at, a = np.asarray(at, float), unit(axis)
    u = unit(np.cross(a, (1, 0, 0) if abs(a[0]) < .8 else (0, 1, 0)))
    s, m, rnd = np.cross(a, u), flutes * 2, np.random.default_rng(seed)
    v = []
    for h, k in ((-.5, .96), (.5, .96)):
        for i in range(m):
            t = 2 * math.pi * i / m
            q = r * k * (1 if i % 2 else .84)
            v.append(at + (u * math.cos(t) + s * math.sin(t)) * q + a * high * (h - (rnd.uniform(0, broken) if h > 0 and broken else 0)))
    mid = len(v)
    v += [at - a * high * .5, at + a * high * (.5 - broken * .5)]
    f = [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)] + [(mid, (i + 1) % m, i) for i in range(m)] + [(mid + 1, m + i, m + (i + 1) % m) for i in range(m)]
    return F.closed(v, f)


def fissure(skin, at, look, pts, wide, light, dark, sides=True, step=.30, high=.05, back=6.0):
    """pts = [(right, up), ...] as seen along `look` (into the surface), wide = half the width of the fire at each of them;
    back = how far before the surface the look starts (short inside a face, so that the nose does not catch it). Places beside the surface are left out"""
    comb = skin if isinstance(skin, H.Comb) else H.Comb(skin)
    at, d = np.asarray(at, float), unit(look)
    r = unit(np.cross(d, (0, 0, 1) if abs(d[2]) < .95 else (0, 1, 0)))
    u, q = np.cross(r, d), np.asarray(pts, float)
    far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    t = np.concatenate([np.linspace(a, b, max(1, int(np.ceil((b - a) / step))), endpoint=False) for a, b in zip(far, far[1:])] + [far[-1:]])
    hit = [comb.tree.ray_cast(Vector(at + r * x + u * y - d * back), Vector(d))[0] for x, y in np.c_[np.interp(t, far, q[:, 0]), np.interp(t, far, q[:, 1])]]
    on = [i for i, x in enumerate(hit) if x is not None and (not i or hit[i - 1] is None or (x - hit[i - 1]).length < 3 * step)]
    p, t = A([tuple(hit[i]) for i in on]), t[on]
    n, w = A([comb.near(x)[1] for x in p]), np.interp(t, far, wide)
    side = np.cross(n, np.gradient(p, axis=0))
    side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-9)
    from beasts import _gear as G
    got = [G.solid([[a - s * k - m * .05, a + m * h, a + s * k - m * .05] for a, s, m, k in zip(p, side, n, w * f + g)], c) for f, g, h, c in ((1.45, .06, high * .45, dark), (1, .012, high, light))]
    return tuple(H.join([x, H.mirror(x)]) if sides else x for x in got)


def seat(T, skin):
    """a Skin made round (0, 0, 0) with both sides alike, set in its place T (_s7_face.Frame): for heads that are turned or stand beside the middle"""
    return F.Skin([q @ T.m.T * T.k + T.p for q in skin.q], list(skin.c))


def eyes(b, name, tags, head, T, at, look, socket, light, dark, glow, lid, lift=.04, deep=.9):
    """eyes in a head made round (0, 0, 0), before it is seated: the glow part <name>Glow and the lids Lid<tag of L>, Lid<tag of R>"""
    head.mark([F.window(at, look, socket, deep=deep)], dark)
    shine = head.inlay([F.window(at, look, light, deep=deep)], glow, lift)
    b.part(name + "Glow", name, "glow", glow=glow)
    b.put(name + "Glow", seat(T, shine))
    lids(b, name, tags, shine, T, lid)


def lids(b, name, tags, shine, T, lid):
    for s, tag in zip((1, -1), tags):
        q = [p for p in shine.q if p.mean(0)[0] * s > 0]
        mid = np.vstack(q).mean(0)
        p = b.part("Lid" + tag, name, "lid", "follow")
        b.put("Lid" + tag, seat(T, F.Skin([mid + (x - mid) * 1.12 for x in q], [A(lid, float)] * len(q))))
        out = T.to(F.normal(max(q, key=lambda x: abs(F.normal(x)[1]))))
        p.offs = [tuple(out) for _ in p.verts]


def test():
    line = [(-1, 0, 0), (0, -.4, .2), (1, 0, 0)]
    bowl, rim, _ = aspis((0, 0, 0), (0, -1, 0), 1)
    a, c = strips(line, (0, -1, 0), (0, 0, -1))
    shapes = [*key(line, (0, -1, 0), n=2), bowl, rim, rail(line, (0, 0, 1)), *a, *c, drum((0, 0, 0), (0, 0, 1), 1, 1, broken=.3)]
    for i, s in enumerate(shapes):
        assert not H.holes(F.bare([s])), "shape %d has a hole" % i
    assert not H.holes(plume(line, (0, 0, 1), .8, .2, [(0, (0, 0, 90)), (1, (90, 160, 255))]))
    print("TEST OK", flush=True)


if __name__ == "__main__":
    test()
