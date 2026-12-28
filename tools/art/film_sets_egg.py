"""The place where the Winter Eggs hatch (docs/WINTER_EGG.md, src/client/Cine/SetsEgg.luau): the top of the highest peak at night, since 28 December in
the look of the icy section, 8 (docs/FILM_KIT.md): studded plates of snow and ice with stepped edges, terraces up to the walls, a round plinth of
cubes in the middle. The walls and the far mountains are section 8's own (GlacierRing), which the film clones. Smooth stay the crystals: the nest's
shards, the flowers of frost and the crown, ice as high as a house that stands like two open wings, the sky between them, with veins of light in it.
    python tools/art/turn.py tools/art/film_sets_egg.py [only=EggNest,...] [views]

The lens looks toward -Z: he comes up at +Z, the crown stands at -Z. Glow parts are dark until the egg answers; the film lights them from the middle out."""
import heapq
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import film_kit as F  # noqa: E402
import setkit as T  # noqa: E402

S, P = T.S, T.paint
F.section(8)
P("ice", (34, 86, 196), (206, 246, 255))
P("ice2", (70, 146, 228), (232, 252, 255))


def way(az):
    """a direction on the floor: 0 = toward +Z (the lens), 90 = toward +X"""
    return np.array((math.sin(math.radians(az)), 0, math.cos(math.radians(az))))


def shard(r, h, foot=.8, wide=.2, neck=.7, n=6, spin=0.0):
    """a crystal with an edge toward +Z: from its foot at 0 up to its point"""
    return S.lathe([(r * foot, 0), (r, h * wide), (r * .86, h * neck), (r * .12, h * .985), (0, h)], n, 24, spin)


def icicle(r, h):
    return S.lathe([(0, -h), (r * .45, -h * .55), (r, 0), (r * .6, .4)], 6, 40)


def heap(g, at, w, d, h, keys=("IceL", "Snow")):
    """snow in steps: each lower layer a cube wider"""
    n = max(int(round(h / g.s)), 1)
    for k in range(n):
        u = (n - 1 - k) * g.s
        x, z = np.abs(g.X - at[0]), np.abs(g.Z - at[2])
        on = (x < w / 2 + u) & (z < d / 2 + u) & (x + z < (w + d) / 2 + 1.5 * u - .4 * g.s)
        g.put(keys[min(k * len(keys) // n, len(keys) - 1)], on & (g.Y > at[1] + k * g.s) & (g.Y < at[1] + (k + 1) * g.s))


# ------------------------------------------------------------------------------------------------ the top of the peak

FLOOR, NEST, DOWN = 62, (0, -4), -.1                                    # DOWN: the plinth's steps lie at .9, 1.9 and 2.9, where the film puts his feet


def ground():
    """the plates as arrays over their columns, a cube of 1 stud each: x, z, height, tone, which cells are cracks. Each cube goes to the plate whose middle
    is nearest, counted along the cubes. Level where he, the nests and the crystals stand; from 41 studs on it climbs in terraces to the walls"""
    r = np.random.default_rng(23)
    x, z = np.meshgrid(*[np.arange(-FLOOR, FLOOR) + .5] * 2, indexing="ij")
    pts = [np.array((math.cos(t), math.sin(t))) * 15.5 for t in np.arange(9) * math.tau / 9 + .2]
    for _ in range(5000):
        a, d = r.uniform(0, math.tau), FLOOR * 1.25 * math.sqrt(r.uniform(.08, 1))
        q = np.array((math.cos(a), math.sin(a))) * d
        if d > 21 and min(np.abs(q - p).max() for p in pts) > 7.5 + d * .05:
            pts.append(q)
    cx, cz = (np.floor(x / 2) + .5) * 2, (np.floor(z / 2) + .5) * 2
    far = np.stack([.75 * np.maximum(np.abs(cx - p[0]), np.abs(cz - p[1])) + .25 * (np.abs(cx - p[0]) + np.abs(cz - p[1])) for p in pts])
    plate = far.argmin(0)
    mid = np.array(pts)[plate]
    d = np.hypot(*np.moveaxis(mid, -1, 0))
    dice = r.uniform(size=(len(pts), 2))[plate]
    front = np.abs(mid[..., 0]) < 16
    high = np.where(d > 41, np.round(dice[..., 0] * 1.6 + np.clip((d - 41) / 4, 0, 6)), 0.0) * ~(front & (mid[..., 1] > 0))
    key = np.array(("Snow", "IceL", "Snow", "Ice", "IceL"), object)[np.minimum((dice[..., 1] * 5).astype(int), 4)]
    crack = np.zeros(x.shape, bool)
    crack[:-1] |= plate[:-1] != plate[1:]
    crack[:, :-1] |= plate[:, :-1] != plate[:, 1:]
    a, b, c, e = crack[:-1, :-1], crack[1:, 1:], crack[1:, :-1], crack[:-1, 1:]      # no two of them touch at a corner only: the light has to get through
    crack[1:, :-1] |= a & b & ~c & ~e
    a, b, c, e = crack[1:, :-1], crack[:-1, 1:], crack[:-1, :-1], crack[1:, 1:]
    crack[:-1, :-1] |= a & b & ~c & ~e
    q = np.hypot(x, z)
    turn = np.floor((np.arctan2(z, x) / math.tau + 1) * 15).astype(int)
    for k, R in enumerate((13.2, 11.4, 9.6)):                           # the plinth: blocks of three tones, no joint over another
        on = q < R
        high[on], crack[on] = k + 1, False
        key[on] = np.array((("Ice", "IceL"), ("IceL", "Snow", "Ice"), ("Snow", "Snow", "IceL"))[k], object)[(turn[on] + k) % (2 if k == 0 else 3)]
    return x, z, high, key, crack


@T.model
def EggSummit():
    x, z, high, key, crack = ground()
    m = F.Set("EggSummit", studs=2, grow=1.15, reach=18)
    g = m.cubes(1, (-FLOOR, -5, -FLOOR), (FLOOR, 16, FLOOR), at=(0, DOWN, 0))
    high, key = high.copy(), key.copy()
    high[crack], key[crack] = np.minimum(high[crack], 0) - 2, "IceD"
    F.land(g, high, key)
    g.cut(np.hypot(g.X, g.Z) > FLOOR)
    r = np.random.default_rng(4)
    for i in range(34):                                                 # blocks of ice and drifts of snow on the terraces, none where he comes up
        az, d = r.uniform(24, 336), r.uniform(43, 57)
        c, w = way(az) * d, r.uniform(2, 4.5)
        y = high[int(c[0] + FLOOR), int(c[2] + FLOOR)]
        if y < 0:
            continue
        if i % 3:
            heap(g, (round(c[0]), y, round(c[2])), 2 * round(w), 2 * round(w * .7), round(r.uniform(1, 3)))
        else:
            t = round(w * r.uniform(1.2, 2.4))
            g.put("IceM" if i % 2 else "Ice", g.box((c[0] - w, y - 1, c[2] - w * .8), (c[0] + w, y + t, c[2] + w * .8)))
            g.put("Snow", g.box((c[0] - w, y + t, c[2] - w * .8), (c[0] + w, y + t + 1, c[2] + w * .8)))
    return m


@T.model
def EggVeins():
    """light in the cracks: V0 on the plinth, from the nest to its edge; V1, V2 on the shortest ways from there to the terraces. Half as wide as a crack"""
    x, z, _, _, crack = ground()
    n = len(x)
    m = F.Set("EggVeins", grow=1)
    g = m.cubes(.5, (-FLOOR, -.5, -FLOOR), (FLOOR, 0, FLOOR), at=(0, DOWN + .05, 0))                # a hair over the plates: seen from low down too

    def path(cells, key, grid):
        on = np.zeros(grid.n[::2], bool)
        for (i, j), (k, q) in zip(cells, cells[1:]):
            for t in range(3):
                on[2 * i + (k - i) * t + 1, 2 * j + (q - j) * t + 1] = True
        grid.put(key, on[:, None, :] & np.ones(grid.n, bool))
    rim = [c for c in zip(*np.nonzero(crack)) if math.hypot(x[c], z[c]) < 14.6]
    dist, came, todo = {c: 0.0 for c in rim}, {}, [(0.0, c) for c in rim]
    heapq.heapify(todo)
    while todo:
        d, (i, j) = heapq.heappop(todo)
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            c = (i + a, j + b)
            if 0 <= c[0] < n and 0 <= c[1] < n and crack[c] and math.hypot(x[c], z[c]) < 42 and d + 1 < dist.get(c, 1e9):
                dist[c], came[c] = d + 1, (i, j)
                heapq.heappush(todo, (d + 1, c))
    for i in range(17):
        goal = way(360 / 17 * i + 5) * (40, 30, 36)[i % 3]
        c = min(dist, key=lambda c: math.hypot(x[c] - goal[0], z[c] - goal[2]))
        cells = [c]
        while c in came:
            c = came[c]
            cells.append(c)
        cut = max(len(cells) - 11, 0)                                   # the last ones are the nearest to the plinth
        path(cells[:cut + 1], "GlowV2", g)
        path(cells[cut:], "GlowV1", g)
    top = m.cubes(.5, (-FLOOR, 2.5, -FLOOR), (FLOOR, 3, FLOOR), at=(0, DOWN + .05, 0))
    r = np.random.default_rng(6)
    for i in range(7):                                                  # on the plinth: out of the nest in steps
        at, v, cells = np.array((0.0, -4.0)) + way(51 * i + 20)[[0, 2]] * 5, way(51 * i + 20)[[0, 2]], []
        while math.hypot(*at) < 9.2:
            c = (int(at[0] + FLOOR), int(at[1] + FLOOR))
            while cells and cells[-1] != c:                             # one axis after the other
                k = cells[-1]
                a = 0 if abs(c[0] - k[0]) >= abs(c[1] - k[1]) and c[0] != k[0] else 1
                cells.append((k[0] + int(np.sign(c[0] - k[0])), k[1]) if a == 0 else (k[0], k[1] + int(np.sign(c[1] - k[1]))))
            cells = cells or [c]
            at = at + v + r.uniform(-.5, .5, 2)
        path(cells, "GlowV0", top)
    return m


# ------------------------------------------------------------------------------------------------ the crown

def crack(m, pts, r, part):
    """a thin vein of light along points on a surface, thinner toward its end"""
    k = len(pts)
    m.add(S.tube(pts, [r * (1 - .7 * i / (k - 1)) for i in range(k)], 4, power=2), "glow", part=part)

@T.model
def EggCrown():
    """its foot is the paving behind the round stone; two wings of crystals, low in the middle, so that what hatches stands before the sky"""
    r = np.random.default_rng(11)
    m = F.Set("EggCrown", grow=1.8, reach=34)
    veins = "ABCDE"

    def stand(x, z, rad, h, lean, back, paint, vein=None):
        R = S.turn(-back, 0, -lean)
        s = shard(rad, h)
        m.add(s, paint, at=(x, -2, z), rot=R)
        if vein:                                                        # on both faces that look at us, each in its own plane
            for sd in (-1, 1):
                def on(u, turn):
                    rr = np.interp(u, (0, .2, .7, .985), (.8 * rad, rad, .86 * rad, .12 * rad)) * math.cos(math.pi / 6) / math.cos(math.radians(turn - 30))
                    t = math.radians(sd * turn)
                    return tuple(np.array((x, -2, z)) + R @ np.array((rr * math.sin(t), h * u, rr * math.cos(t))))
                us = np.linspace(.07, .9 - .16 * (sd > 0), 9) + np.r_[0, r.uniform(-.025, .025, 7), 0]
                ts = [26 + (-1) ** k * r.uniform(3, 13) for k in range(9)]
                crack(m, [on(u, t) for u, t in zip(us, ts)], .06 * rad + .04, "Glow" + vein)
                for k in (2, 4, 6):                                     # branches
                    end = 5 if ts[k] < 26 else 50
                    crack(m, [on(us[k], ts[k]), on(us[k] + .035, (ts[k] + end) / 2 + 4), on(us[k] + .085, end)], .04 * rad + .02, "Glow" + vein)

    for i in range(-5, 6):                                              # the great fan
        a = abs(i)
        h = (13, 25, 41, 55, 46, 30)[a] * r.uniform(.96, 1.04)
        stand(6.7 * i, -31 + .5 * a * a, (3.4, 4.4, 5.3, 6.1, 5.3, 4.2)[a], h, 5.6 * i, 5, "ice", veins[min(a, 4)])
        R = S.turn(-5, 0, -5.6 * i)                                     # two or three that grow out of its side
        for k in range(3 if a < 3 else 2):
            u, sd = r.uniform(.12, .5), 1 if (k + i) % 2 else -1
            rad = (3.4, 4.4, 5.3, 6.1, 5.3, 4.2)[a]
            at = np.array((6.7 * i, -2, -31 + .5 * a * a)) + R @ np.array((sd * rad * .55, h * u, rad * .45))
            m.add(shard(rad * r.uniform(.2, .32), h * r.uniform(.14, .24)), "ice2", at=tuple(at), rot=R @ S.turn(r.uniform(18, 34), 0, -sd * r.uniform(26, 44)))
    for i in range(-5, 5):                                              # before it, in the gaps, a lower one
        x = i + .5
        a = abs(x)
        stand(6.7 * x, -25.4 + .5 * a * a, 2.3 + .22 * a, (9 + 3.4 * a) * r.uniform(.85, 1.15), 7.5 * x, 0, "ice2" if i % 2 else "ice", None)
    for i in range(17):                                                 # and at its foot small ones, every way
        x = -34 + 4.2 * i + r.uniform(-1, 1)
        stand(x, -20.6 + .012 * x * x + r.uniform(-1, 1), r.uniform(.9, 1.7), r.uniform(4.5, 10), .7 * x + r.uniform(-14, 14), r.uniform(-24, 6), "ice2", None)
    g = m.cubes(1, (-46, -4, -46), (46, 6, -8))
    for i in range(11):                                                 # snow between them, in steps
        x = -35 + 7 * i
        heap(g, (round(x), -2, round(-24 + .012 * x * x)), 2 * round(r.uniform(2, 3.5)), 2 * round(r.uniform(1.5, 2.5)), 2 + round(r.uniform(1.6, 3.4)))
    return m


# ------------------------------------------------------------------------------------------------ the nest, and small things

@T.model
def EggNest():
    """0 = where the egg stands, open toward +Z and -X"""
    r = np.random.default_rng(2)
    m = F.Set("EggNest", grow=1.6, reach=10)
    g = m.cubes(.5, (-7, -1.5, -7), (7, 2.5, 7), at=(0, -.08, 0))
    q = np.hypot(g.X, g.Z)
    g.put("Snow", (q < 5.3) & (g.Y < .5))
    g.put("IceL", (q >= 4.6) & (q < 5.3) & (g.Y < .5))
    for i in range(13):
        az = 360 / 13 * i + r.uniform(-5, 5)
        d = way(az)
        h = r.uniform(3.4, 5.6)
        if 62 < az % 360 < 238:                                         # open to the lens and to the left, where he stands
            m.add(shard(r.uniform(.7, 1), h, .9), "ice" if i % 3 else "ice2", at=tuple(d * 4.5 + (0, -.5, 0)), rot=S.turn(0, az, 0) @ S.turn(r.uniform(30, 44), 0, r.uniform(-14, 14)))
        c, w, t = way(az + 14) * 5.4, r.uniform(.6, 1), r.choice((.5, 1, 1))
        if 250 < (az + 14) % 360 < 335:                                 # his feet
            continue
        g.put(("Ice", "Snow", "IceM")[i % 3], g.box((c[0] - w, -1, c[2] - w), (c[0] + w, t, c[2] + w)))
    return m


@T.model
def EggCluster():
    r = np.random.default_rng(8)
    m = F.Set("EggCluster", grow=1.3, reach=8)
    heap(m.cubes(.5, (-5, -1.5, -5), (5, 2, 5)), (0, -.5, 0), 4, 3.5, 1.5)
    for x, z, rad, h, a, b in ((0, 0, 1.35, 8.6, 3, 4), (1.7, .4, 1, 5.6, -24, 2), (-1.7, .3, 1.05, 6.2, 22, 6), (.6, 1.6, .75, 3.6, -8, 28), (-.8, -1.5, .8, 4.6, 10, -26), (2.6, -.9, .6, 3, -40, -10)):
        m.add(shard(rad, h), "ice" if rad > 1 else "ice2", at=(x, 0, z), rot=(b, r.uniform(-20, 20), a))
    m.add(S.ball((1.6, 1.2, 1.6), 8, 5, 2.4), "glow", at=(.5, 1.4, 1.1), part="GlowCore")
    return m


@T.model
def EggFlower():
    """a flower of frost, 2.4 high"""
    m = T.Set("EggFlower", grow=1, least=0, reach=4)
    m.add(S.tube([(0, -.3, 0), (.05, .7, 0), (0, 1.5, .1)], [.16, .13, .11], 6), "ice")
    for k in range(6):
        R = S.turn(0, 60 * k, 0) @ S.turn(52, 0, 0)
        m.add(shard(.3, 1.35, .5, .5, .75, 4), "ice2", at=tuple(np.array((0, 1.5, .1)) + R @ np.array((0, .1, 0))), rot=R)
    for s in (-1, 1):
        m.add(shard(.2, .95, .5, .45, .75, 4), "ice", at=(0, .4, 0), rot=(0, 0, s * 58))
    m.add(S.ball((.55, .5, .55), 8, 5), "glow", at=(0, 1.75, .1), part="GlowHeart")
    return m


@T.model
def EggLedge():
    """a wall of ice blocks that hangs over, close to the lens: snow on every step, icicles under its brow. It stands left of the picture"""
    r = np.random.default_rng(21)
    m = F.Set("EggLedge", grow=1.4, reach=16)
    g = m.cubes(1, (-16, -7, -9), (9, 23, 13))
    blocks = (((-14, -6, -6), (-7, 14, 4), "Ice"), ((-8, -6, -7), (-2, 11, 3), "IceL"), ((-15, -6, 3), (-9, 8, 9), "IceM"), ((-9, -6, 2), (-4, 4, 10), "Ice"), ((-4, -6, 1), (1, 1, 8), "IceM"),      # the foot
              ((-15, 14, -7), (-5, 18, 6), "IceL"), ((-9, 11, -7), (0, 14, 4), "IceM"), ((-6, 13, -6), (4, 17, 5), "Ice"), ((2, 14, -5), (7, 17, 4), "IceL"))                                           # the brow, in three steps
    for lo, hi, k in blocks:
        g.put(k, g.box(lo, hi))
        for y in range(lo[1] + 4, hi[1] - 2, 6):                        # darker layers, as the walls have them
            g.put("IceD" if k != "IceM" else "Deep", g.box((lo[0], y, lo[2]), (hi[0], y + 1, hi[2])))
    for (x0, _, z0), (x1, y1, z1), k in blocks:                         # snow on every step, a cube over its edge, a lower cap on it
        if y1 not in (14, 11) or k in ("Ice", "IceL"):
            g.put("Snow", g.box((x0 - 1, y1 - 1, z0 - 1), (x1 + 1, y1 + 1, z1 + 1)) & ((g.a == 0) | (g.Y > y1 - 1)))
            g.put("Snow", g.box((x0 + 1, y1 + 1, z0 + 1), (x1 - 2, y1 + 2, z1 - 1)) & (g.a == 0))
    for x, y, z, n in ((-4.5, 13, 5.6, 5), (3, 14, 4.6, 5), (-13, 14, 6.6, 6), (-14, 7, 9.6, 5), (-8, 3, 10.6, 4)):       # icicles under the caps
        for i in range(n):
            m.add(icicle(r.uniform(.28, .6), r.uniform(1.4, 4.6)), "ice2" if i % 2 else "ice", at=(x + 1.15 * i, y, z + r.uniform(-.3, .2)))
    for x, z, h in ((6.6, 7.4, 4.6), (8, 6.2, 3.2), (5.4, 8.6, 2.6)):
        m.add(shard(.24 * h, h), "ice2", at=(x, -1, z), rot=(r.uniform(0, 14), 0, -10 * (x - 6.4)))
    return m


if __name__ == "__main__":
    T.run("Egg")
