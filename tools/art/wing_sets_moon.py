"""wing_sets_moon (2026-12-23, in cubes since 2026-12-28): the moon of Lunar Crystal's film "The seed" (docs/SET_FILMS.md, src/client/Cine/SetsMoon.luau) in
the look of section 5 (tools/art/film_kit.py): the crater's floor of studded plates with light in its cracks, the blue planet out of cubes, and the crystals.
The crater's wall is section 5's own (CraterRim), which the film clones. Every crystal is cut like the wings' own shards (tools/art/motif_lunar.py): thick,
few large facets, each with a light line at its rim and a lighter core, violet blue at the foot, pale ice at the tip.
    python tools/art/turn.py tools/art/wing_sets_moon.py [only=MoonShard,...] [views]"""
import heapq
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import film_kit as F  # noqa: E402
import setkit as T  # noqa: E402

S, K = T.S, T.K
WHITE = np.array((255, 255, 255.0))
F.section(5)
ICE = ((0, (58, 40, 150)), (.3, (76, 84, 214)), (.62, (120, 176, 248)), (.85, (190, 232, 255)), (1, (236, 251, 255)))


def ice(u):
    """a crystal's colour from its foot (0) to its tip (1)"""
    return np.array([np.interp(u, [q[0] for q in ICE], [q[1][i] for q in ICE]) for i in range(3)])


def mix(a, b, k):
    return np.asarray(a, float) * (1 - k) + np.asarray(b, float) * k


class Cut(T.Set):
    """a Set that also takes flat faces with a colour in every corner"""

    def __init__(self, name, **kw):
        super().__init__(name, **{"grow": 1.0, "least": 0, **kw})
        self.flat = {}

    def face(self, pts, cols, inside, part=""):
        """a convex face; inside = a point of the solid behind it"""
        p, c = np.array(pts, float), np.clip(np.array(cols, float) / 255, 0, 1)
        n = sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1))
        if n @ (p.mean(0) - np.array(inside, float)) < 0:
            p, c, n = p[::-1], c[::-1], -n
        n /= max(np.linalg.norm(n), 1e-9)
        for i in range(1, len(p) - 1):
            self.flat.setdefault(part, []).append((p[[0, i, i + 1]], c[[0, i, i + 1]], np.tile(n, (3, 1))))

    def meshes(self):
        out = super().meshes()
        for part, rows in self.flat.items():
            v, c, n = (np.concatenate([r[i] for r in rows]) for i in range(3))
            f = np.arange(len(v)).reshape(-1, 3)
            old = [m for m in out if m[0] == part]
            if old:
                m = old[0]
                m[1:] = [np.vstack([m[1], v]), np.vstack([m[2], f + len(m[1])]), np.vstack([m[3], c]), np.vstack([m[4], n])]
            else:
                out.append([part, v, f, c, n])
        return out


def facet(m, pts, tone, inside, k=1.0, rim=.22, core=.42, edge=.62, part=""):
    """one cut face: a light line round it, its own colour inside that, light again along its middle: the light sits in the stone"""
    p = np.array(pts, float)
    n, c = len(p), p.mean(0)
    q = np.array([a + (c - a) * min(.45, rim / max(np.linalg.norm(c - a) * .55, 1e-6)) for a in p])
    out, inn = [mix(tone(a), WHITE, edge) * mix(1, k, .4) for a in p], [tone(a) * k for a in q]
    for i in range(n):
        j = (i + 1) % n
        m.face((p[i], p[j], q[j], q[i]), (out[i], out[j], inn[j], inn[i]), inside, part)
    lit = lambda a: mix(tone(a), WHITE, core) * mix(1, k, .5)               # noqa: E731
    if n == 4:                                                               # long: a line of light, not a star
        a, b = (q[0] + q[1]) / 2, (q[2] + q[3]) / 2
        a, b = a + (b - a) * .26, b + (a - b) * .26
        for face, col in (((q[0], q[1], a), (inn[0], inn[1], lit(a))), ((q[1], q[2], b, a), (inn[1], inn[2], lit(b), lit(a))),
                          ((q[2], q[3], b), (inn[2], inn[3], lit(b))), ((q[3], q[0], a, b), (inn[3], inn[0], lit(a), lit(b)))):
            m.face(face, col, inside, part)
    else:
        for i in range(n):
            j = (i + 1) % n
            m.face((q[i], q[j], c), (inn[i], inn[j], lit(c)), inside, part)


def line(m, loop, z, way, w, high, part):
    """a thin raised line of light along a flat closed loop [(x, y)] at the height z; way = the side it looks to, 1 or -1"""
    a, b = grown(loop, w / 2), grown(loop, -w / 2)
    n = len(loop)
    for i in range(n):
        j = (i + 1) % n
        g = [(*WHITE,)] * 4
        lo, hi = z - way * .03, z + way * high
        mid = (*(np.array(loop[i]) + np.array(loop[j])) / 2, z - way * .3)
        m.face(((*a[i], hi), (*a[j], hi), (*b[j], hi), (*b[i], hi)), g, mid, part)
        m.face(((*a[i], lo), (*a[j], lo), (*a[j], hi), (*a[i], hi)), g, mid, part)
        m.face(((*b[i], lo), (*b[j], lo), (*b[j], hi), (*b[i], hi)), g, mid, part)


def grown(poly, r):
    """a convex outline moved out by r on every side (in for r < 0)"""
    p = np.array(poly, float)
    s = 1 if S._area([tuple(q) for q in p]) > 0 else -1
    u = np.roll(p, -1, 0) - p
    u /= np.linalg.norm(u, axis=1)[:, None]
    n = np.stack([u[:, 1], -u[:, 0]], 1) * s
    k = n + np.roll(n, 1, 0)
    k /= np.linalg.norm(k, axis=1)[:, None]
    return p + k * (r / np.maximum((k * n).sum(1), .45))[:, None]


# ------------------------------------------------------------------------------------------------ crystals

SHARD = [(0, 0), (2.95, 3.7), (3.4, 8.7), (.5, 15), (-2.75, 10.5), (-3.15, 4.5)]        # the wings' long shard, its tip up


@T.model
def MoonShard():
    """one scale of the seed, 15 high, the same from both sides; its glowing line is a part of its own"""
    m, e, h = Cut("MoonShard"), .42, 1.55
    o, f = np.array(SHARD), grown(SHARD, -.95)
    tone = lambda a: ice(a[1] / 15)                                          # noqa: E731
    mid = (0, 7.5, 0)
    for z in (1, -1):
        for i in range(6):
            j = (i + 1) % 6
            way = np.array((o[j][1] - o[i][1], o[i][0] - o[j][0]))
            k = .80 + .34 * (way / np.linalg.norm(way) @ np.array((-.5, .86)) * .5 + .5) * (1 if z > 0 else .94)
            q = ((*o[i], z * e), (*o[j], z * e), (*f[j], z * h), (*f[i], z * h))
            m.face(q, [mix(tone(a), WHITE, .30 if r < 2 else .5) * k for r, a in enumerate(q)], mid)
        c = [(-.1, 5.2, z * h), (.25, 9.4, z * h)]                           # the core, a line of light
        g = [(*q, z * h) for q in f]
        lit, own = [mix(tone(a), WHITE, .62) for a in c], [tone(a) * .96 for a in g]
        for idx, use in (((0, 1), (0,)), ((1, 2), (1, 0)), ((2, 3), (1,)), ((3, 4), (1,)), ((4, 5), (0, 1)), ((5, 0), (0,))):
            m.face([g[i] for i in idx] + [c[i] for i in use], [own[i] for i in idx] + [lit[i] for i in use], mid)
        line(m, f, z * h, z, .2, .05, "GlowEdge")
    for i in range(6):
        j = (i + 1) % 6
        q = ((*o[i], -e), (*o[j], -e), (*o[j], e), (*o[i], e))
        m.face(q, [mix(tone(a), WHITE, .18) * .82 for a in q], mid)
    return m


def spire(m, h, r, seed, at=(0, 0), lean=(0, 0), foot=-3.0, flat=.86):
    """a six-sided crystal that stands in the ground and leans"""
    g = np.random.default_rng(seed)
    a = np.arange(6) * math.tau / 6 + g.uniform(0, 1)
    k = g.uniform(.84, 1.14, 6)
    R = S.turn(lean[0], 0, lean[1])
    put = lambda x, y, z: R @ np.array((x, y, z)) + np.array((at[0], 0, at[1]))  # noqa: E731
    low = [put(math.cos(t) * r * .80 * q, foot, math.sin(t) * r * .80 * q * flat) for t, q in zip(a, k)]
    y = h * (.66 + g.uniform(-.09, .09, 6))
    top = [put(math.cos(t) * r * q, v, math.sin(t) * r * q * flat) for t, q, v in zip(a, k, y)]
    tip = put(g.uniform(-.25, .25) * r, h, g.uniform(-.25, .25) * r)
    axis = tip - put(0, 0, 0)
    tone = lambda p: ice(np.clip((p - put(0, 0, 0)) @ axis / (axis @ axis), 0, 1))  # noqa: E731
    mid = put(0, h * .4, 0)
    for i in range(6):
        j = (i + 1) % 6
        k = (.98, .78, 1.06, .86, 1.0, .8)[i]
        rim = min(.09 * r + .06, .4)
        facet(m, (low[i], low[j], top[j], top[i]), tone, mid, k, rim)
        facet(m, (top[i], top[j], tip), tone, mid, mix(1, k, .5), rim, core=.55, edge=.75)


@T.model
def MoonSpireA():
    m = Cut("MoonSpireA")
    spire(m, 21, 2.9, 3, lean=(0, 4))
    spire(m, 12.5, 2.0, 8, at=(3.5, 1.2), lean=(6, -21))
    spire(m, 8.5, 1.6, 5, at=(-3.0, -1.4), lean=(-14, 24))
    return m


@T.model
def MoonSpireB():
    m = Cut("MoonSpireB")
    spire(m, 13.5, 3.2, 21, lean=(5, -5))
    spire(m, 8.0, 2.2, 22, at=(-3.8, .8), lean=(4, 26))
    spire(m, 6.0, 1.5, 23, at=(2.6, 2.9), lean=(26, -16))
    return m


@T.model
def MoonSpireC():
    m = Cut("MoonSpireC")
    spire(m, 6.6, 1.5, 31, lean=(-4, 8))
    spire(m, 4.4, 1.1, 32, at=(1.9, .5), lean=(8, -24))
    spire(m, 3.4, .9, 33, at=(-1.3, 1.3), lean=(24, 14))
    return m


# ------------------------------------------------------------------------------------------------ ground

FLOOR, CELL = 126, 1.25
HOLES = ((-47, -39, 13), (50, -52, 16), (-76, 22, 13), (66, 8, 9), (-14, -80, 10), (34, 46, 10), (-34, 44, 8))     # x, z, radius: small craters


def ground():
    """the crater's floor as arrays over its columns: x, z, height, tone, and which cells are cracks. Plates with stepped edges: each cube goes to the plate
    whose middle is nearest, counted along the cubes; none has its middle at 0, so cracks run out from the small crystal"""
    r = np.random.default_rng(11)
    x, z = np.meshgrid(*[(np.arange(-FLOOR / CELL, FLOOR / CELL) + .5) * CELL] * 2, indexing="ij")
    pts = [np.array((math.cos(t), math.sin(t))) * 8 for t in np.arange(6) * math.tau / 6 + .3]
    for _ in range(6000):
        a, d = r.uniform(0, math.tau), FLOOR * 1.05 * math.sqrt(r.uniform(.008, 1))
        q = np.array((math.cos(a), math.sin(a))) * d
        if d > 14 and min(np.abs(q - p).max() for p in pts) > 8 + d * .12:
            pts.append(q)
    cx, cz = (np.floor(x / 2.5) + .5) * 2.5, (np.floor(z / 2.5) + .5) * 2.5
    far = np.stack([.75 * np.maximum(np.abs(cx - p[0]), np.abs(cz - p[1])) + .25 * (np.abs(cx - p[0]) + np.abs(cz - p[1])) for p in pts])
    plate = far.argmin(0)
    mid = np.array(pts)[plate]
    d = np.hypot(mid[..., 0], mid[..., 1])
    dice = r.uniform(size=(len(pts), 2))[plate]
    way = (np.abs(x) < 9) & (z > -12) & (z < 54) | (np.hypot(x, z) < 16)     # here he walks: level
    high = CELL * np.round((dice[..., 0] * 2.6 - 1.1) + np.clip((d - 62) / 11, 0, None))
    high[way] = 0
    key = np.array(("Moon", "MoonM", "Moon", "Dust"), object)[np.minimum((dice[..., 1] * 4).astype(int), 3)]
    crack = np.zeros(x.shape, bool)
    crack[:-1] |= plate[:-1] != plate[1:]
    crack[:, :-1] |= plate[:, :-1] != plate[:, 1:]
    a, b, c, d = crack[:-1, :-1], crack[1:, 1:], crack[1:, :-1], crack[:-1, 1:]      # no two of them touch at a corner only: the light has to get through
    crack[1:, :-1] |= a & b & ~c & ~d
    a, b, c, d = crack[1:, :-1], crack[:-1, 1:], crack[:-1, :-1], crack[1:, 1:]
    crack[:-1, :-1] |= a & b & ~c & ~d
    for hx, hz, hr in HOLES:
        F.crater(high, key, x, z, (hx, hz), hr, hr * .5, s=CELL)
        crack &= np.hypot(x - hx, z - hz) > hr * 1.15
    crack &= np.hypot(x, z) < FLOOR - 6
    return x, z, high, key, crack


@T.model
def MoonFloor():
    """plates with studs, stepped edges and cracks between them, craters as in the walls of section 5, boulders at the foot of the walls"""
    x, z, high, key, crack = ground()
    m = F.Set("MoonFloor", studs=2.5, grow=1.5)
    g = m.cubes(CELL, (-FLOOR, -10, -FLOOR), (FLOOR, 22, FLOOR))
    high, key = high.copy(), key.copy()
    high[crack], key[crack] = np.minimum(high[crack], 0) - 2 * CELL, "MoonDD"
    F.land(g, high, key)
    g.cut(np.hypot(g.X, g.Z) > FLOOR + 4)                                # the walls stand there
    r = np.random.default_rng(5)
    for _ in range(26):
        a, d, s = r.uniform(0, math.tau), r.uniform(84, 118), r.uniform(2.5, 6)
        at = np.array((math.cos(a), math.sin(a))) * d
        if any(math.dist(at, h[:2]) < h[2] + 8 for h in HOLES):
            continue
        y = high[int((at[0] + FLOOR) / CELL), int((at[1] + FLOOR) / CELL)]
        for w, t, k in ((s, s * .75, "MoonM"), (s * .72, s * 1.15, "Moon"), (s * .5, s * 1.4, "MoonL")):
            g.put(k, g.box((at[0] - w, y - 1, at[1] - w), (at[0] + w, y + t, at[1] + w)))
    return m


@T.model
def MoonVeins():
    """light in the cracks: from the small crystal along the shortest ways to the edge; GlowV1 .. GlowV9 = how far from it, so that the film can let it run.
    A groove, not a lid: deep blue at the edges of the plates, nearly white where it is deepest, so that the light comes from below"""
    x, z, high, _, crack = ground()
    n = len(x)
    start = min(zip(*np.nonzero(crack)), key=lambda c: math.hypot(x[c], z[c]))
    far, came, todo = {start: 0.0}, {}, [(0.0, start)]
    while todo:
        d, (i, j) = heapq.heappop(todo)
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            c = (i + a, j + b)
            if 0 <= c[0] < n and 0 <= c[1] < n and crack[c] and d + CELL < far.get(c, 1e9):
                far[c], came[c] = d + CELL, (i, j)
                heapq.heappush(todo, (d + CELL, c))
    used, r = {}, np.random.default_rng(16)
    for i in range(34):
        t = math.tau * (i + r.uniform(-.25, .25)) / 34
        goal = np.array((math.cos(t), math.sin(t))) * (112, 60, 90, 36)[i % 4]
        c = min(far, key=lambda c: math.hypot(x[c] - goal[0], z[c] - goal[1]))
        while c in came:
            used[c] = min(1 + int(far[c] / 1.25 // 13), 9)
            c = came[c]
    for (i, j), v in list(used.items()):                                 # the whole breadth of the crack, or its edge would be a saw
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if crack[i + a, j + b]:
                used.setdefault((i + a, j + b), v)
    m = Cut("MoonVeins")
    edge, deep = (66, 84, 122), (150, 165, 175)                        # what Neon makes of them: a deep blue, and white
    level = lambda i, j: min(float(high[i, j]), 0) + .05                 # noqa: E731    a hair over its plate: seen from low down too

    def low(i, j):
        """the bottom of the groove in a cell: as far under the lowest plate beside it everywhere, so that it runs on evenly"""
        beside = [level(i + a, j + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (i + a, j + b) not in used]
        return (min(beside) if beside else level(i, j)) - .8

    def at(cells):
        """a point of the groove: up at the plates if one of the cells round it is stone, else down in the light"""
        stone = [level(*c) for c in cells if c not in used]
        return (min(stone), edge) if stone else (min(low(*c) for c in cells), deep)
    for (i, j), v in used.items():
        X, Z = x[i, j], z[i, j]
        if math.hypot(X, Z) > 66:                                        # far off nobody sees into it
            y, c, h = level(i, j) - .3, (100, 124, 152), CELL / 2
            m.face([(X + a * h, y, Z + b * h) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [c] * 4, (X, -9, Z), "GlowV%d" % v)
            continue
        near = lambda a, b: [(i, j), (i + a, j), (i, j + b), (i + a, j + b)]      # noqa: E731,B023
        rim = []
        for a, b in ((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0)):
            y, c = at(near(a, b) if a and b else [(i, j), (i + a, j + b)])
            rim.append(((X + a * CELL / 2, y, Z + b * CELL / 2), c))
        mid = (X, low(i, j), Z)
        for (p, c), (q, e) in zip(rim, rim[1:] + rim[:1]):
            m.face((p, q, mid), (c, e, deep), (X, -9, Z), "GlowV%d" % v)
    return m


LANDS = ((30, -30, 19, 27), (12, -12, 13, 15), (-20, -46, 17, 13), (-33, 26, 11, 19), (-24, 42, 9, 10), (44, 44, 9, 17), (4, 62, 9, 8))                  # latitude, longitude, half height, half width: degrees
BANDS = ((20, -62, 6, 9, 34, 0), (-6, -20, 78, 8, 27, 1.2), (-44, -52, 12, 5, 30, 2), (50, -14, 40, 4, 25, .5), (-60, 0, 66, 4, 30, 0), (33, 24, 74, 5, 22, 2.4))       # clouds: latitude, from, to, how far they swing, how long the swing, its start


@T.model
def MoonPlanet():
    """the blue world out of cubes, 250 across: land a cube higher than the sea, clouds a cube higher still. Only the half that faces +Z exists"""
    R, s = 121.0, 7.8
    m = F.Set("MoonPlanet", grow=1, reach=30)
    g = m.cubes(s, (-150, -150, -30), (150, 150, 150))
    lean = np.array((g.X, g.Y, g.Z)).reshape(3, -1).T @ S.turn(0, 0, 19)
    x, y, z = lean.T
    q = np.linalg.norm(lean, axis=1)
    la, lo = np.degrees(np.arcsin(np.clip(y / q, -1, 1))), np.degrees(np.arctan2(x, z))
    noise = K.noise(g.X / 26, g.Y / 26, g.Z / 26, 3).reshape(-1)
    earth = np.max([1 - np.hypot((la - a) / h, (lo - b) / w) for a, b, h, w in LANDS], axis=0) + (noise - .5) * .5
    white = np.max([(np.abs(la - a - w * np.sin(lo / p * 1.6 + o)) < 5.2) & (lo > b) & (lo < c) for a, b, c, w, p, o in BANDS], axis=0)
    F.tone("Sea", (70, 160, 255))
    F.tone("Deep", (38, 112, 240))
    F.tone("Land", (84, 206, 150))
    F.tone("High", (158, 232, 150))
    F.tone("White", (244, 248, 255))
    for key, on in (("Sea", (q < R) & (noise >= .5)), ("Deep", (q < R) & (noise < .5)), ("Land", (q < R + s) & (earth > 0)), ("High", (q < R + 1.6 * s) & (earth > .42)), ("White", (q < R + s) & (np.abs(la) > 72) | (q < R + 1.9 * s) & white)):
        g.put(key, on.reshape(g.n))
    g.cut(g.Z < -10)
    return m


if __name__ == "__main__":
    T.run("Moon")
