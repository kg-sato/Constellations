"""Ice that reads as ice, for every creature that carries some: cut shards, cracked panes, icicles and blades, from deep blue at the root to white.
Every facet has its own step of blue, as in a broken block of glacier ice; white frost lies in the cracks. Use: from beasts import _ice as I"""
import numpy as np

import beast_facets as F
from beasts import _gear as G

A = np.array
DEEP, BLUE, SKY, PALE, WHITE = (12, 50, 146), (28, 112, 222), (92, 192, 252), (184, 234, 255), (248, 254, 255)
STEPS = A([DEEP, (18, 78, 184), BLUE, (58, 152, 240), SKY, PALE, WHITE], float)


def chance(v):
    """a number from 0 to 1 that belongs to a place or direction, the same on both sides of the creature"""
    v = np.round(np.abs(np.atleast_2d(v)) * A((1, 1, 1)) + (0, 3, 3), 1)
    return np.modf(np.abs(np.sin(v @ A((12.99, 78.23, 37.72))) * 43758.5))[0]


def step(t):
    """0 = deep blue ... 1 = white, in seven clean steps"""
    return STEPS[np.clip(np.round(np.asarray(t, float) * 6), 0, 6).astype(int)]


def tone(root, tip, spread=.5, low=.08, high=.95):
    """colours for a piece of ice that grows from root to tip"""
    o, d = A(root, float), A(tip, float) - A(root, float)
    return lambda c, n: step(low + (high - low) * ((c - o) @ d) / (d @ d) + spread * (chance(n) - .5) + .10 * n[:, 2])


def shard(at, tip, r, n=5, flat=1.0, up=(0, 0, 1), waist=.62, lean=.35):
    """a crystal: a prism, a shoulder and a slanting cut for its tip"""
    p, q = A(at, float), A(tip, float)
    d = q - p
    up = A(up, float) if np.linalg.norm(np.cross(d / np.linalg.norm(d), up)) > .3 else A((0, 1, 0), float)
    s = np.cross(d, up)
    s = s / np.linalg.norm(s) * r * lean
    return F.loft([p, p + d * waist, p + d * (.55 + .45 * waist) + s * .5, q + s], [(r * k, r * k * flat) for k in (.72, 1, .58, .17)], n, up, 0)


def grow(b, part, at, tip, r, mirror=False, low=.05, high=.95, spread=.5, kids=None, **k):
    """puts a crystal on a part (and its mirror image on the other side); a big one comes as a cluster with `kids` small ones at its foot"""
    p, d = A(at, float), A(tip, float) - A(at, float)
    side = np.cross(d, (0, 1, 0) if abs(d[1]) < .8 * np.linalg.norm(d) else (1, 0, 0))
    side /= np.linalg.norm(side)
    ahead = np.cross(d, side) / np.linalg.norm(d)
    for i in range((2 if r >= .24 else 0) if kids is None else kids):
        a = 2.4 * i + 7 * chance(p)[0]
        o = side * np.cos(a) + ahead * np.sin(a)
        grow(b, part, p + d * .12 + o * r * .7, p + d * (.74 - .14 * i) + o * r * (1.9 + .3 * i), r * (.52 - .10 * i), mirror, low, high, spread, 0, **{**k, "n": 5})
    s = shard(at, tip, r, **k)
    m = A((-1, 1, 1))
    b.solid(part, [s], tone(at, tip, spread, low, high))
    if mirror:
        b.solid(part, [F.flip(s)], tone(A(at) * m, A(tip) * m, spread, low, high))


def lock(b, part, path, r, stops, n=4, m=3, flat=.8, full=.4, up=(1, 0, 0), mirror=False):
    """a tapering strand (fur, an icicle, a plume) whose colours run from root to tip"""
    s = F.horn(path, r, n, m, up, flat, full)
    o = A(path[0], float)
    long = sum(np.linalg.norm(A(q, float) - A(p, float)) for p, q in zip(path, path[1:]))
    for k, x in ((A((1, 1, 1)), s), (A((-1, 1, 1)), F.flip(s)))[:1 + mirror]:
        b.solid(part, [x], lambda c, n_: F.ramp(stops, np.linalg.norm(c - o * k, axis=1) / long) * (1 + .10 * n_[:, 2:]))


FROST = [(0, DEEP), (.35, BLUE), (.62, SKY), (.82, PALE), (1, WHITE)]


def blade(path, w, up, flat=.24, m=4):
    """a broad blade that ends in a point: a feather, a fin, a sword of ice. up = the way its flat side looks"""
    c = F.curve(path, m)
    r = np.interp(np.linspace(0, 1, m + 1), (0, .3, .62, .85, 1), (.55, 1, .92, .55, 0))
    return F.loft(c, [(w * x, w * x * flat) if x else 0 for x in r], 6, up, 0)


def panes(skin, seeds, gap=.05, lift=.05, low=.0, high=.85, slope=.7, keep=None, base=None):
    """breaks a surface into panes of ice; the surface itself becomes the frost in the cracks -> the panes, to be added to the same part.
    base = fn(place of a pane) -> how light it is, 0 to 1 (else by chance)"""
    v = chance(A(seeds, float) * 1.7)
    if base:
        v = A([base(A(s, float)) for s in seeds]) + .5 * (v - .5)
    skin.paint(lambda c, n: np.tile(A(WHITE, float), (len(c), 1)))
    return skin.plates(seeds, lambda i, c, n: step(low + (high - low) * v[i] + .22 * n[2] + .16 * (chance(n)[0] - .5))[()], gap, lift, slope, keep)


ICE = [(0, DEEP), (.42, BLUE), (.74, SKY), (.90, PALE), (1, WHITE)]


def bed(b, part, at, up, big, count=6, light=None, mirror=False, spread=46, wide=.21, seed=1):
    """a cluster of crystals out of one bed of snow and ice (_gear.crystals); light = the cores glow"""
    still = G.crystals(at, up, big, ICE, count, spread, [(0, SKY), (.35, PALE), (.6, WHITE)], light, wide, seed)
    still, glow = G.split(still, light) if light else (still, None)
    b.put(part, still, *([G.mirror(still)] if mirror else []), studs=False)
    if light:
        b.part(part + "Glow", part, "glow", glow=light)
        b.put(part + "Glow", glow, *([G.mirror(glow)] if mirror else []))


def floes(b, places, light=None, name="Floes", parent="Body", motion="float"):
    """loose pieces of ice that hang in the air and move by themselves: [(place, length, thickness), ...] on both sides; every third one glows"""
    mid = A([p for p, *_ in places], float).mean(0) * (0, 1, 1)
    b.part(name, parent, "part", motion, tuple(mid))
    if light:
        b.part(name + "Glow", name, "glow", glow=light)
    for i, (p, long, r) in enumerate(places):
        p = A(p, float)
        lean = A((.35 * np.sin(5.1 * i), .35 * np.cos(3.3 * i), 1)) * long / 2
        for k in (A((1, 1, 1)), A((-1, 1, 1)))[:1 + (p[0] > .01)]:
            a, m, z = (p - lean * .9) * k, p * k, (p + lean) * k
            if light and i % 3 == 2:
                b.solid(name + "Glow", [shard(a, z, r)], light)
            else:                                       # two points: a splinter that broke off
                b.solid(name, [shard(m, z, r, waist=.45), shard(m, a, r * .96, waist=.30)], tone(a, z, .5))


def cracks(at, look, size=1.0, seed=0, wide=.05, arms=3, **k):
    """white cracks that run over a surface: windows for Skin.mark"""
    g = np.random.default_rng(seed)
    x = np.linspace(-1, 1, 5)
    line = np.c_[x, g.uniform(-.28, .28, 5)]
    out = F.stroke(at, look, line, wide * A((.3, 1, 1.2, 1, .2)) / size, size=size, **k)
    for i in range(arms):
        p = line[1 + i % 3]
        e = 1 if i % 2 else -1
        q = p + (g.uniform(.12, .3), e * g.uniform(.25, .45))
        out += F.stroke(at, look, [p, q, q + (g.uniform(-.1, .3), e * g.uniform(.2, .4))], wide * A((1, .8, .1)) / size, size=size, **k)
    return out
