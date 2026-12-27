"""What the creatures of First Light share: enamel feathers in gold frames, the rays of a sun, a sphere of dawn, clouds.
Use: from beasts import _s16_dawn as D
    f = D.slat(root, tip, side, half, bands)            a flat feather or door leaf: bands of enamel in a frame of gold, the same on both faces
    ray = D.rays(mid, look, r, count, long, colours)    the straight rays of a sun round a disc, long and short in turns
    glow = D.sign("star", at, look, up, size)           one of our own star signs, as strokes of light
    puffs = D.cloud(mid, size, seed)                    shapes for a cloud, to melt together with F.skin
    python tools/art/turn.py tools/art/beasts/_s16_dawn.py          checks that every shape is closed"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _hair as H  # noqa: E402
import beast_facets as F  # noqa: E402

A = np.array
unit = H.unit
GOLD, HONEY, BRONZE = (255, 190, 52), (255, 234, 142), (190, 104, 30)
RAMP = [(0, BRONZE), (.45, GOLD), (1, HONEY)]
VIOLET, NIGHT = (70, 48, 160), (36, 26, 88)
ROSE, WHITE = (255, 112, 150), (255, 248, 238)


def tone(low, high, base=.40, gain=.60):
    """a colour function: `high` on what looks up, `low` on what looks down"""
    return lambda c, n: F.mix(low, high, np.clip(base + gain * n[:, 2], 0, 1))


gold = tone(BRONZE, HONEY, .50, .55)


def slat(root, tip, side, half, bands, trim=GOLD, thick=.06, rim=.20, end="round", bow=(0, 0, 0)):
    """one feather or door leaf from root to tip. side = the way its width lies, half = its half width at the root and before its end,
    bands = [(end of the band as a share of the length, colour), ...]; end = "round", "point" or "flat"; bow = how far its middle is pushed out"""
    a, z, s = A(root, float), A(tip, float), A(side, float)
    d = z - a
    s = unit(s - unit(d) * (s @ unit(d)))
    n = np.cross(unit(d), s)
    cut = {"round": ((.90, .74), (1, .34)), "point": ((.80, .92), (1, .05)), "flat": ((1, 1),)}[end]
    stops = sorted({0.0, *(q[0] for q in bands if q[0] < cut[0][0] - .02), *(q[0] for q in cut)})
    prof = [(0, 1), (cut[0][0] - .001, 1)] + list(cut) if end == "flat" else [(0, 1), (cut[0][0] - .22, 1)] + list(cut)
    rows = []
    for t in stops:
        w = np.interp(t, (0, 1), half) * np.interp(t, *zip(*prof))
        p, r = a + d * t + A(bow, float) * math.sin(math.pi * t), max(w * (1 - rim * 2), w * .3)
        rows.append([p + s * w, p + s * r + n * thick, p - s * r + n * thick, p - s * w, p - s * r - n * thick, p + s * r - n * thick])

    def paint(i, k):
        if k in (0, 2, 3, 5) or i < 0 or i >= len(stops) - 1:
            return G.ink(trim, .5, 1.10 if k in (0, 3) else .90)
        t = (stops[i] + stops[i + 1]) / 2
        return next((c for q, c in bands if t < q), bands[-1][1])
    return G.solid(rows, paint)


def rays(mid, look, r, count, long, colours=RAMP, wide=.16, sizes=(1, .55), start=0, turn=360, up=(0, 0, 1), shape="leaf", thick=.45, lean=0.0, light=None, edge=None):
    """rays round a middle, seen along -look; start, turn = a part of the round in degrees from `up`; light = the points glow (the pieces in that colour)"""
    look = unit(look)
    x = unit(np.cross(up, look))
    y = np.cross(look, x)
    out = []
    for i in range(count):
        a = math.radians(start + turn * (i / count if turn >= 359 else i / max(count - 1, 1)))
        d = x * math.sin(a) + y * math.cos(a)
        k = sizes[i % len(sizes)]
        out.append(G.fin(A(mid, float) + d * r, d + look * lean, np.cross(d, look), long * k, wide * (.55 + .45 * k), colours, shape, thick, light=light if k > .8 else None, edge=edge))
    return H.join(out)


def band(path, up, half, colours, trim=GOLD, thick=.05, rim=.24, m=24, curl=0.0):
    """a silk band with sewn edges along a path. up = the way its broad side looks at each point (or one for all), half = half its width at each point,
    colours = a ramp from its beginning to its end, curl = degrees it turns about itself from one end to the other"""
    c = F.curve(path, m)
    at, u = np.linspace(0, 1, m + 1), A(up, float)
    u = np.stack([np.interp(at, np.linspace(0, 1, len(u)), u[:, i]) for i in range(3)], 1) if u.ndim > 1 else np.tile(u, (m + 1, 1))
    w, t, rows = np.interp(at, np.linspace(0, 1, len(half)), half), np.gradient(c, axis=0), []
    for i in range(m + 1):
        d = unit(t[i])
        n = unit(u[i] - d * (u[i] @ d))
        a = math.radians(curl * (at[i] - .5))
        n = n * math.cos(a) + np.cross(d, n) * math.sin(a)
        s, r = np.cross(d, n), w[i] * (1 - rim * 2)
        rows.append([c[i] + s * w[i], c[i] + s * r + n * thick, c[i] - s * r + n * thick, c[i] - s * w[i], c[i] - s * r - n * thick, c[i] + s * r - n * thick])
    return G.solid(rows, lambda i, k: G.ink(colours, (i + .5) / m) if k in (1, 4) and 0 <= i < m else G.ink(trim, .5, 1.08 if k in (0, 3) else .92))


def sign(name, at, look, up, size, wide=.09):
    """one of our own star signs (G.SIGNS: star, moon, dipper, drop, eye) as strokes that stand out of a surface -> shapes for Beast.solid"""
    d = unit(look)
    r = unit(np.cross(up, d))
    u, out = np.cross(d, r), []
    for line in G.SIGNS[name]:
        for a, z in zip(line, line[1:]):
            p, q = (A(at, float) + (r * x + u * y) * size for x, y in (a, z))
            out.append(F.loft([p - (q - p) * .08, q + (q - p) * .08], [(size * wide, size * wide * .9)] * 2, 4, d, .5))
    return out


def cloud(mid, size, seed=1, count=6, flat=.62, long=(1, 1)):
    """a heap of round puffs with a level foot"""
    rnd, mid, out = np.random.default_rng(seed), A(mid, float), [F.blob(mid, (size * .62 * long[0], size * .62 * long[1], size * .55 * flat / .62))]
    for i in range(count):
        a = 2 * math.pi * (i + rnd.uniform(-.2, .2)) / count
        q = rnd.uniform(.34, .52) * size
        out.append(F.blob(mid + (math.cos(a) * size * .62 * long[0], math.sin(a) * size * .62 * long[1], rnd.uniform(-.10, .10) * size), (q, q, q * flat * 1.25)))
    return out


def sphere(mid, r, count=26, gap=.13, lift=.05, colour=None, keep=None, seed=0):
    """a ball of light under a crust of plates -> (plates, the core); keep = fn(place, direction): where the crust still lies"""
    core = F.bare([F.blob(mid, (r, r, r))])
    i = np.arange(count) + .5
    z, a = 1 - 2 * i / count, i * 2.39996 + seed
    seeds = A(mid, float) + np.c_[np.cos(a) * np.sqrt(1 - z * z), np.sin(a) * np.sqrt(1 - z * z), z] * r
    return core.plates(seeds, colour or (lambda i, p, n: F.ramp([(0, ROSE), (.45, GOLD), (1, HONEY)], (p[2] - mid[2]) / r * .5 + .5)), gap, lift, keep=keep), core


def test():
    for name, s in (("slat", slat((0, 0, 0), (0, 0, -3), (1, 0, 0), (.3, .4), [(.5, NIGHT), (.6, GOLD), (1, ROSE)])), ("flat", slat((0, 0, 0), (0, 0, -3), (1, 0, 0), (.3, .4), [(.5, NIGHT), (1, ROSE)], end="flat")),
                    ("rays", rays((0, 0, 0), (0, -1, 0), 1, 8, 1))):
        assert not H.holes(s), name + " has a hole"
        print(name, H.tris(s))
    print("TEST OK", flush=True)


if __name__ == "__main__":
    test()
