"""The models of the film "The drawing" (tier 6, Galaxy Starlight Wings; src/client/Cine/SetsStars.luau): open space in the look of the painted sky it
plays in (StarlightOrbit): heaps of round-edged blocks. Kit and command: tools/art/setkit.py."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import setkit as T  # noqa: E402

S = T.S
T.paint("space", (74, 58, 190), (146, 116, 246), S.SEA)
T.paint("dusk", (58, 44, 158), (112, 86, 220), S.SEA)
T.paint("lilac", (150, 96, 226), (206, 150, 255), S.SEA)
T.paint("rose", (232, 126, 214), (255, 196, 240), S.ROSE)
T.paint("sea", (42, 46, 138), (74, 92, 206), S.SEA)
T.paint("land", (28, 74, 136), (48, 126, 186), S.SEA)
T.paint("lash", (52, 26, 88), (64, 34, 104), S.SEA)


def block(size, c=.3):
    """a box with its edges cut off, the light runs round them: 44 triangles, for heaps of many"""
    h = np.array(size, float) / 2
    c = min(c * 2 * h.min(), .9 * h.min())
    v, at = [], {}
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                for ax in range(3):                     # the corner's point on the side whose normal is ax
                    p = np.array((sx, sy, sz)) * (h - c)
                    p[ax] = (sx, sy, sz)[ax] * h[ax]
                    at[sx, sy, sz, ax] = len(v)
                    v.append(p)
    f = [[at[s + (ax,)] for ax in range(3)] for s in ((a, b, d) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1))]
    for ax in range(3):
        a, b = (ax + 1) % 3, (ax + 2) % 3

        def key(x, y, z):
            s = [0, 0, 0]
            s[ax], s[a], s[b] = x, y, z
            return tuple(s)
        for s in (-1, 1):
            f.append([at[key(s, y, z) + (ax,)] for y, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        for y in (-1, 1):
            for z in (-1, 1):                           # the edge that runs along ax
                f.append([at[key(-1, y, z) + (a,)], at[key(1, y, z) + (a,)], at[key(1, y, z) + (b,)], at[key(-1, y, z) + (b,)]])
    v = np.array(v)
    out = []
    for q in f:                                         # each side turned outwards
        n = np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]])
        out.append(q if n @ v[q].mean(0) > 0 else q[::-1])
    return S.Solid(v, out, 80)


def heap(m, rng, at, paint, lean=14, k=1.0):
    """at = [(place, size)]: a heap of blocks, each a little turned"""
    for p, s in at:
        s = np.array(s, float) * k
        m.add(block(s, .27), paint(np.array(p, float)) if callable(paint) else paint, at=np.array(p, float) * k, rot=tuple(rng.uniform(-lean, lean, 3)))
    return m


DEEP = .46


def star_edge(a):
    """how far the cushion star reaches in the direction a (radians, 0 = up)"""
    return .60 + .40 * ((1 + math.cos(5 * a)) / 2) ** 1.25


def star_face(x, y):
    """how far its face stands out over the point x, y"""
    t = math.hypot(x, y) / star_edge(math.atan2(x, y))
    return DEEP * (1 - min(t, 1) ** 2.4) ** (1 / 1.9)


def cushion(n, rings):
    """the body of every star of this film, 2 studs wide, the same from both sides"""
    v, f = [(0, 0, -DEEP), (0, 0, DEEP)], []
    at = {}
    for s in (-1, 1):
        for t in rings:
            for i in range(n):
                a = math.tau * i / n
                r = star_edge(a) * t
                if t == 1.0 and s == 1:
                    at[s, t, i] = at[-1, t, i]
                    continue
                at[s, t, i] = len(v)
                v.append((r * math.sin(a), r * math.cos(a), s * star_face(r * math.sin(a), r * math.cos(a)) if t < 1 else 0))
    for s, c in ((-1, 0), (1, 1)):
        for i in range(n):
            j = (i + 1) % n
            q = [[c, at[s, rings[0], i], at[s, rings[0], j]]] + [[at[s, u, i], at[s, w, i], at[s, w, j], at[s, u, j]] for u, w in zip(rings, rings[1:])]
            f += [k[::-1] for k in q] if s == 1 else q
    body = S.Solid(v, f, 85)
    return body if S._volume(body) >= 0 else S.Solid(v, [q[::-1] for q in f], 85)


@T.model
def StarsStar():
    """a star he has touched"""
    m = T.Set("StarsStar", grow=1, least=250)
    m.add(cushion(20, (.55, .88, 1.0)), "gold2")
    return m


@T.model
def StarsStarDim():
    """a star he has not touched yet"""
    m = T.Set("StarsStarDim", grow=1, least=250)
    m.add(cushion(20, (.55, .88, 1.0)), "space")
    return m


@T.model
def StarsGuide():
    """the small star he runs after, a cushion 2 studs wide; its face looks to -Z"""
    m = T.Set("StarsGuide", loose=True, grow=1.5, least=250)
    m.add(cushion(50, (.30, .58, .80, .93, 1.0)), "gold2")

    def on(x, y, out=0.0):
        return (x, y, -star_face(x, y) - out)
    for s in (1, -1):
        m.add(S.ball((.23, .38, .15), 10, 6), "lash", at=on(s * .235, .11), part="Eyes")
        m.add(S.ball((.10, .13, .07), 6, 4), "foam", at=on(s * .235 + .035, .195, .06), part="Eyes")
        m.add(S.tube([on(s * .235 + x, .06 + .11 * (1 - (x / .14) ** 2), .015) for x in (-.14, -.08, 0, .08, .14)], .04, 6), "lash", part="Shut")
        m.add(S.ball((.23, .15, .10), 8, 4), "bloom", at=on(s * .43, -.10, -.01))
    m.add(S.tube([on(x, -.13 - .09 * (1 - (x / .13) ** 2), .012) for x in (-.13, -.08, 0, .08, .13)], .036, 6), "lash")
    return m


def rock(name, seed, size, n, sparks=0):
    rng = np.random.default_rng(seed)
    m = T.Set(name)
    size = np.array(size, float)
    m.add(block(size * .74, .3), "space", rot=(8, 20, 6))
    for i in range(n):
        y = 1 - 2 * (i + .5) / n
        a = i * 2.39996 + rng.uniform(-.2, .2)
        d = np.array((math.sqrt(1 - y * y) * math.cos(a), y, math.sqrt(1 - y * y) * math.sin(a)))
        s = size * rng.uniform(.30, .52, 3)
        m.add(block(s, .27), ("space", "space", "dusk", "lilac")[int(rng.integers(4))], at=d * size * rng.uniform(.27, .37), rot=tuple(rng.uniform(-24, 24, 3)))
    return m


@T.model
def StarsRockA():
    return rock("StarsRockA", 5, (17, 13, 13), 15)


@T.model
def StarsRockB():
    return rock("StarsRockB", 12, (12, 8, 9), 11)


@T.model
def StarsRockC():
    return rock("StarsRockC", 23, (7, 9, 7), 9)


def mist(name, seed, size, n):
    """a bank of the painted star clouds as a thing of its own: rose in its middle, violet and blue at its rim"""
    rng = np.random.default_rng(seed)
    m = T.Set(name, grow=1.7)
    size = np.array(size, float)
    rows = []
    for i in range(n):
        d = rng.normal(size=3)
        d *= rng.uniform(.25, 1) ** .6 / np.linalg.norm(d)
        far = np.linalg.norm(d)
        s = size.min() * rng.uniform(.34, .56) * (1.25 - .62 * far)
        rows.append((d * size / 2, (s * rng.uniform(.85, 1.35), s, s * rng.uniform(.85, 1.2)), far))
    for p, s, far in rows:
        tone = "rose" if far + rng.uniform(-.14, .14) < .62 else "lilac" if far + rng.uniform(-.1, .1) < .84 else "space"
        m.add(block(s, .27), tone, at=p, rot=tuple(rng.uniform(-20, 20, 3)))
    return m


@T.model
def StarsMistA():
    return mist("StarsMistA", 3, (100, 40, 44), 64)


@T.model
def StarsMistB():
    return mist("StarsMistB", 8, (66, 44, 40), 46)


@T.model
def StarsPlanet():
    """a planet as big as a house; its pivot is where he stands"""
    rng = np.random.default_rng(4)
    m = T.Set("StarsPlanet")
    R = 8.2
    m.add(S.ball((2 * R * .93,) * 3, 14, 9), "sea", at=(0, -R, 0))
    m.add(block((6.6, 2.4, 6.6), .3), "land", at=(0, -1.2, 0))
    n = 74
    for i in range(n):
        y = 1 - 2 * (i + .5) / n
        a = i * 2.39996
        d = np.array((math.sqrt(1 - y * y) * math.cos(a), y, math.sqrt(1 - y * y) * math.sin(a)))
        if y > .9:
            continue
        s = rng.uniform(2.9, 4.1)
        q = np.array((0, 1.0, 0))                       # the block's top looks away from the middle
        ax = np.cross(q, d)
        ang = math.acos(max(-1, min(1, float(q @ d))))
        ax = ax / max(np.linalg.norm(ax), 1e-9)
        c, sn = math.cos(ang), math.sin(ang)
        X = np.array(((0, -ax[2], ax[1]), (ax[2], 0, -ax[0]), (-ax[1], ax[0], 0)))
        rot = np.eye(3) + sn * X + (1 - c) * X @ X
        land = math.sin(3.1 * d[0] + 1.3) + math.cos(2.7 * d[2] - .6) + .8 * math.sin(4 * d[1]) > .35
        up = .35 if land else 0
        m.add(block((s, 2.4, s * rng.uniform(.85, 1.1)), .27), "land" if land else "sea", at=d * (R - .75 + up) + (0, -R, 0), rot=rot, up=tuple(d))
    for x, z, k in ((-3.6, 1.6, 1.0), (-4.3, .2, .7), (3.9, -1.2, .85), (2.9, 2.8, .6)):    # small rose bushes
        h = math.sqrt(R * R - x * x - z * z) - R
        m.add(block((1.5 * k, 1.5 * k, 1.5 * k), .3), "rose", at=(x, h + .5 * k, z), rot=(0, 30 * x, 8))
        m.add(block((1.0 * k, 1.0 * k, 1.0 * k), .3), "rose", at=(x + .8 * k, h + .35 * k, z + .5 * k), rot=(0, 50 * z, -8))
    return m


@T.model
def StarsDust():
    """far small stars, 700 studs wide: one mesh, so that the lens flies past hundreds of them"""
    rng = np.random.default_rng(9)
    m = T.Set("StarsDust", grow=1)
    one = S.lathe([(0, -1), (.42, 0), (0, 1)], n=4, soft=10)
    for i in range(230):
        k = .55 + 1.9 * rng.random() ** 5
        m.add(one, "glow", at=rng.uniform((-350, -190, -350), (350, 190, 350)), rot=(0, rng.uniform(0, 90), 0), k=k, part="GlowDust")
    return m


if __name__ == "__main__":
    T.run("Stars")
