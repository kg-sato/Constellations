"""What the creatures of the Event Horizon share: ringed horns, blade scales that lie on a skin, tentacles, chiselled rocks, rows of teeth along a curved jaw,
and light that turns round a dark middle. Everything gives back closed shapes for Beast.solid, F.bare or F.skin."""
import numpy as np

import beast_facets as F

A = np.array


def unit(v):
    v = np.asarray(v, float)
    return v / max(np.linalg.norm(v), 1e-9)


def shade(top, main, low, z=1.0):
    """a colour function: light where the surface looks up, dark where it looks down"""
    return lambda c, n: F.mix(F.mix(main, top, np.clip(n[:, 2] * z, 0, 1) * .85), low, np.clip(-n[:, 2] * z, 0, 1) * .85)


def tone(path, stops, m=24):
    """a colour function: the ramp runs along the path from its first to its last place"""
    c = F.curve(path, m)
    return lambda p, n: F.ramp(stops, np.argmin(np.linalg.norm(np.asarray(p)[:, None] - c[None], axis=2), axis=1) / m)


def ringed(path, r, rings=5, n=6, m=None, up=(0, 0, 1), upto=.62, deep=.16, cut=.10, flat=1.0):
    """a grown horn: a thick root, swollen rings on its lower part, a smooth upper part and a worn, cut tip"""
    m = m or rings * 2 + 4
    c = F.curve(path, m)
    t = np.linspace(0, 1, m + 1)
    w = r * (1 - t ** 1.7 * (1 - cut))
    w = w * np.where(t < upto, np.where(np.arange(m + 1) % 2 == 1, 1 + deep * .55, 1 - deep), 1 - deep * .5)
    w[0] = r * 1.12
    return F.loft(c, [(q, q * flat) for q in w], n, up, 0)


def blade(at, way, out, long, wide, thick=.16, rise=.10, tip=.10):
    """one scale like a blade: a kite with a ridge, its root sunk in, its cut tip lifted off the body"""
    d = unit(way)
    n = unit(A(out, float) - d * (A(out, float) @ d))
    s = np.cross(d, n)
    return F.hull([A(at, float) + d * a * long + s * b * wide + n * (c * thick + rise * long * max(a, 0) ** 1.5) for a, b, c in
                   ((-.34, -.55, -.6), (-.34, .55, -.6), (.12, -1, -.3), (.12, 1, -.3), (.66, -tip, -.2), (.66, tip, -.2), (-.30, 0, .75), (.22, 0, 1), (.62, 0, .35))])


def blades(skin, rows, way, size, both=True, thick=.16, rise=.10, tip=.10, ratio=.46, comb=None):
    """rows of blade scales on a skin. rows = [[places], ...], way = a direction or fn(place, out), size = the length per row or one for all"""
    import _hair
    comb, got = comb or _hair.Comb(skin), []
    for j, row in enumerate(rows):
        q = size[j % len(size)] if hasattr(size, "__len__") else size
        for p in row:
            p, n = comb.near(p)
            s = blade(p, way(p, n) if callable(way) else way, n, q, q * ratio, q * thick, rise, tip)
            got += [s, F.flip(s)] if both and abs(p[0]) > .04 else [s]
    return got


def shingles(comb, places, way, long, wide=.50, thick=.09, rise=.12, both=False):
    """large plain scales that lie like roof tiles, each one a light plate with a darker, smaller one on it, so that every scale shows a bright edge
    -> (the light plates, the dark ones). comb = _hair.Comb of the body, way = the direction the tips point to"""
    low, top = [], []
    for p in places:
        p, n = comb.near(p)
        d = np.array(way(p, n) if callable(way) else way, float)
        d = unit(d - n * (d @ n))
        s = np.cross(d, n)
        put = lambda a, c, z: p + d * a * long + s * c * long * wide + n * (z * thick * long + rise * long * max(a + .1, 0))      # noqa: E731
        rim = ((-.36, -.60), (-.36, .60), (.14, -1), (.14, 1), (.52, -.66), (.52, .66), (.80, 0))
        a = F.hull([put(x, y, -.8) for x, y in rim] + [put(-.34, 0, .5), put(.60, 0, .5)])
        b = F.hull([put(-.02 + (x - .04) * .80, y * .78, .1) for x, y in rim] + [put(-.34, 0, 1.6), put(.46, 0, 1.7)])
        for q, out in ((a, low), (b, top)):
            out += [q, F.flip(q)] if both and abs(p[0]) > .04 else [q]
    return low, top


def tentacle(path, r0, r1, m=12, n=7, up=(0, 0, 1), power=.8, flat=.86):
    """an arm that thins to its end -> (shape, centre line, radius at each point)"""
    c = F.curve(path, m)
    w = r1 + (r0 - r1) * (1 - np.linspace(0, 1, m + 1)) ** power
    return F.loft(c, [(q, q * flat) for q in w], n, up), c, w


def suckers(line, w, down, first=1, step=1, big=.42, side=.36):
    """two rows of round cups below an arm; down = a direction or fn(i, along)"""
    out = []
    for i in range(first, len(line) - 1, step):
        t = unit(line[i + 1] - line[i - 1])
        d = A(down(i, t) if callable(down) else down, float)
        d = unit(d - t * (d @ t))
        s = np.cross(t, d)
        for k in (1, -1):
            q = unit(d + s * k * side * 1.6)
            p, r = line[i] + q * w[i] * .74, w[i] * big
            out.append(F.loft([p, p + q * w[i] * .28], [r, r * .66], 5, t))
    return out


def rock(at, r, seed=1, flat=(1, 1, 1), n=14, rot=(0, 0, 0)):
    """a broken stone with few large planes"""
    rnd = np.random.default_rng(seed)
    p = rnd.normal(size=(n, 3))
    p /= np.abs(p).max(1, keepdims=True) * .55 + np.linalg.norm(p, axis=1, keepdims=True) * .45
    return F.move(F.hull(p * A(flat, float) * r), at, rot)


def teeth(line, count, long, r, out=.0, lean=0.0, down=-1, both=True, flat=.62, m=2, bend=.10):
    """teeth along half a jaw, given from its middle to its corner: long and r run from the first to the last, every second one is shorter"""
    c = F.curve(line, 40)
    far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    w = (np.arange(count) + .5) / count * far[-1]
    p = np.stack([np.interp(w, far, c[:, i]) for i in range(3)], 1)
    t = np.gradient(p, axis=0)
    got = []
    for i in range(count):
        o = unit(np.cross(t[i], (0, 0, 1.0)))
        o = o if o @ (1, -1, 0) > 0 else -o
        k, q = i / max(count - 1, 1), .68 if i % 2 else 1
        ln, a = (long[0] + (long[1] - long[0]) * k) * q, (r[0] + (r[1] - r[0]) * k) * (.5 + .5 * q)
        d = A((0, 0, float(down))) + o * lean
        x = p[i] + o * out
        got.append(F.horn([x - d * .06, x + d * ln * .5 + o * bend * ln, x + d * ln], a, 4, m, up=o, flat=flat, full=.35))
    return F.both(*got) if both else got


def swirl(at, axis, r0, r1, turn, wide, thick=.05, start=0.0, m=12, lift=0.0, squash=1.0):
    """one arm of a whirl: a flat ribbon that winds from r0 out to r1 by `turn` degrees round the axis, broad in the middle, pointed at its ends"""
    a = unit(axis)
    e = unit(np.cross(a, (0, 1, 0) if abs(a[1]) < .9 else (1, 0, 0)))
    g = np.cross(a, e)
    t = np.linspace(0, 1, m + 1)
    w = np.radians(start + turn * t)
    r = r0 + (r1 - r0) * t ** .85
    p = A(at, float) + (np.cos(w) * r)[:, None] * e + (np.sin(w) * r * squash)[:, None] * g + a * (lift * t ** 2)[:, None]
    b = np.interp(t, (0, .12, .5, .85, 1), (.2, .8, 1, .5, 0)) * wide
    return F.loft(p, [(q, thick) if q > 1e-6 else 0 for q in b], 4, a, 0)


def test():
    """every shape is closed and looks outward"""
    line = [(0, 0, 0), (1, 0, .4), (2, .5, 1.4)]
    c, w = tentacle(line, .4, .1)[1:]
    for s in (ringed(line, .3), blade((0, 0, 0), (0, 1, 0), (0, 0, 1), 1, .4), tentacle(line, .4, .1)[0], *suckers(c, w, (0, 0, -1)), rock((0, 0, 0), 1),
              *teeth([(0, -1, 0), (1, 0, 0)], 4, (.4, .2), (.1, .08)), swirl((0, 0, 0), (0, 0, 1), .5, 2, 200, .3)):
        n = {}
        for q in s[1]:
            for a, b in zip(q, (*q[1:], q[0])):
                n[(a, b)] = n.get((a, b), 0) + 1
        assert all(n.get((b, a)) == k for (a, b), k in n.items()), "a shape has a hole"
        assert np.isfinite(s[0]).all()
    print("TEST OK", flush=True)


if __name__ == "__main__":
    test()
