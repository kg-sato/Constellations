"""tier_bits: the small solid things of the pet tiers in the world (src/client/Pets/TierAura.luau): what a pet wears (moons, a
sun, a chariot wheel, a bell, belts of floating rock, prism shards, clock hands) and what comes up out of the grass where it
has walked (window glass, night flowers, cogs, stones, crystal, black glass, basalt). Voxels like the pets. Headless Blender.

  "<blender.exe>" -b --factory-startup -P tools/art/tier_bits.py -- [sheet <png>]

Writes assets/models/RevealWorlds/TierBits.glb + .json; python tools/reveal_worlds_install.py TierBits uploads it and builds
ReplicatedStorage.Assets.RevealWorlds.TierBits (the installer of the reveal worlds, so there is only one). Sizes are studs
beside a pet of scale 1, which is about 5 studs long."""
import colorsys
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import studlib as S  # noqa: E402
import worldkit as K  # noqa: E402
from worldkit import Grid, Mesh, noise2, piece  # noqa: E402

W = "TierBits"


def moons():
    pal = {"a": (206, 214, 246), "b": (160, 168, 224), "c": (250, 252, 255), "d": (120, 126, 196)}
    r = .5
    for name in ("Moon", "Crescent"):
        g = Grid(.0833, (-.5, -.5, -.5), (.5, .5, .5), pal)
        ball = g.ell((0, 0, 0), r)
        g.add(ball, "a")
        g.speckle("a", "b", .42, 3, 3)
        for (x, y, z, q) in ((-.18, .16, .42, .15), (.24, -.06, .40, .11), (.02, -.30, .36, .10), (-.36, -.14, .30, .10), (.20, .32, .30, .09), (0, .1, -.48, .17), (.40, .1, -.22, .12), (-.3, .3, -.28, .12)):
            d = np.sqrt((g.X - x) ** 2 + (g.Y - y) ** 2 + (g.Z - z) ** 2)
            g.paint(d < q * 1.35, "c")
            g.paint(d < q * .85, "d")
        if name == "Crescent":  # a bite out of the ball: it reads as a crescent from both sides
            g.cut(np.hypot(g.X - .24, g.Y - .06) < .43)
        piece(W, name, g, pivot=(0, 0, 0))


def sun():
    F = {"w": [(255, 252, 226)] * 4, "y": [(255, 226, 112)] * 4, "o": [(255, 178, 48)] * 4, "r": [(255, 122, 24)] * 4}
    g = Grid(.0833, (-.5, -.5, -.5), (.5, .5, .5), F, flat=True)
    n = noise2(tuple(g.n), 4, 5) * .6 + noise2(tuple(g.n), 2, 6) * .4
    g.add(g.ell((0, 0, 0), .5), "y")
    g.paint(n > .60, "w")
    g.paint(n < .38, "o")
    g.paint(n < .28, "r")
    piece(W, "Sun", g, pivot=(0, 0, 0), kind="glow")


def wheel():
    G = {"g": (250, 188, 56), "b": (206, 128, 34), "l": (255, 232, 134), "e": (255, 96, 40)}
    g = Grid(.1, (-1.1, -1.1, -.3), (1.1, 1.1, .3), G)
    r, th, az = np.hypot(g.X, g.Y), np.arctan2(g.Y, g.X), np.abs(g.Z)
    g.add((r < 1.0) & (r > .80) & (az < .13), "g").add((r < .96) & (r > .86) & (az < .20), "l")
    k = th * 8 / math.tau
    f = np.abs(k - np.round(k)) * math.tau / 8 * r
    g.add((f < .055 + .05 * r) & (r > .12) & (r < .84) & (az < .08), "g")
    g.add((r < .27) & (az < .2), "b").add((r < .16) & (az < .27), "e")
    k2 = th * 16 / math.tau + .5
    g.add((np.abs(k2 - np.round(k2)) * math.tau / 16 * r < .05) & (np.abs(r - .91) < .06) & (az < .24), "b")
    piece(W, "Wheel", g, pivot=(0, 0, 0))


def bell():
    G = {"g": (250, 188, 56), "b": (206, 128, 34), "l": (255, 232, 134), "w": (255, 250, 232)}
    g = Grid(.08, (-.72, -.16, -.72), (.72, 1.28, .72), G)
    r = np.hypot(g.X, g.Z)
    y = g.Y
    prof = np.interp(y[0, :, 0], [0, .10, .22, .55, .85, .98], [.60, .52, .40, .33, .27, .0])[None, :, None]
    body = (r < prof) & (y > 0) & (y < .98)
    g.add(body, "g")
    g.cut((r < prof - .13) & (y < .80))
    g.paint((y < .09), "l")
    g.paint((y > .30) & (y < .37), "b")
    g.paint((y > .62) & (y < .69), "l")
    g.add((np.abs(np.hypot(g.X, y - 1.06) - .12) < .05) & (np.abs(g.Z) < .05), "b")
    g.add(g.ell((0, .02, 0), .13), "w")
    g.add((r < .035) & (y > .05) & (y < .82), "b")
    piece(W, "Bell", g, pivot=(0, 1.12, 0))


def pebbles():
    """two belts of rock round the pet, each one part, so they can turn against each other"""
    pal = {"a": (150, 134, 190), "b": (112, 96, 156), "c": (190, 178, 224), "m": (255, 110, 244)}
    rng = np.random.default_rng(12)
    for name, n, R, off in (("RocksA", 5, 2.6, 0.0), ("RocksB", 4, 2.6, .5)):
        g = Grid(.0833, (-3.1, -.75, -3.1), (3.1, .75, 3.1), pal)
        for i in range(n):
            a = math.tau * (i + off + rng.uniform(-.22, .22)) / n
            q = R + rng.uniform(-.22, .2)
            c = (q * math.cos(a), rng.uniform(-.34, .34), q * math.sin(a))
            rr = rng.uniform(.17, .34)
            m = g.ell(c, (rr * rng.uniform(.9, 1.3), rr * rng.uniform(.75, 1.1), rr * rng.uniform(.9, 1.2)))
            for _ in range(5):
                v = rng.normal(size=3)
                v /= np.linalg.norm(v)
                m = m & ((g.X - c[0]) * v[0] + (g.Y - c[1]) * v[1] + (g.Z - c[2]) * v[2] < rr * rng.uniform(.6, .95))
            g.add(m, "a")
            if rr > .24:  # a vein of light in the bigger ones
                v = rng.normal(size=3)
                v /= np.linalg.norm(v)
                g.paint(m & (np.abs((g.X - c[0]) * v[0] + (g.Y - c[1]) * v[1] + (g.Z - c[2]) * v[2]) < .05), "m")
        g.speckle("a", "b", .40, 5, 2)
        g.speckle("a", "c", .30, 8, 2)
        piece(W, name, g, pivot=(0, 0, 0))


def shards():
    """cut crystal: every facet another colour of the spectrum, a white edge facet between them"""
    for name, sides, r, up, down, hue in (("ShardA", 6, .27, .92, .62, .0), ("ShardB", 5, .33, .62, .52, .33), ("ShardC", 6, .20, 1.12, .50, .62)):
        ring = [(r * math.cos(math.tau * i / sides) * (1.12 if i % 2 else .92), .06 * (-1) ** i, r * math.sin(math.tau * i / sides) * (1.12 if i % 2 else .92)) for i in range(sides)]
        neck = [(x * .82, y + up * .52, z * .82) for x, y, z in ring]
        v = ring + neck + [(.03, up, 0), (0, -down, .02)]
        f, c = [], []
        col = lambda h, s, b: tuple(int(255 * q) for q in colorsys.hsv_to_rgb((hue + h) % 1, s, b))
        for i in range(sides):
            j = (i + 1) % sides
            f += [(i, i + sides, j + sides, j), (i + sides, 2 * sides, j + sides), (2 * sides + 1, i, j)]
            c += [col(i / sides * .8, .42, 1.0), col(i / sides * .8 + .12, .20, 1.0), col(i / sides * .8 + .06, .62, .95)]
        piece(W, name, Mesh(v, f, c), pivot=(0, 0, 0))


# what comes up out of the grass where a pet has walked -----------------------------------------------------------------
# Each stands on y = 0 with its foot a little under it, so nothing hangs over the lawn. The hub is bright and nearly white:
# full colours, dark edges.

def solid(m, v, f, c):
    """adds one convex solid to the raw mesh m, every face turned outward"""
    p = np.array(v, float)
    mid, g = p.mean(0), []
    for q in f:
        n = np.cross(p[q[1]] - p[q[0]], p[q[2]] - p[q[0]])
        g.append(tuple(q) if n @ (p[list(q)].mean(0) - mid) > 0 else tuple(reversed(q)))
    return m.add([tuple(map(float, x)) for x in p], g, c)


def pane(m, pts, thick, rim, tones, inset=.74, bulge=1.0, at=(0, 0, 0), turn=0.0):
    """a cut piece of glass standing in the XY plane: `pts` its outline, a rim, and inside it a facet to each corner"""
    n = len(pts)
    c = np.mean(pts, 0)
    q = [np.array(p, float) for p in pts]
    inner = [c + (p - c) * inset for p in q]
    v, f, k = [], [], []
    for z in (-thick / 2, thick / 2):
        v += [(x, y, z) for x, y in q]
    for z in (-1, 1):
        v += [(x, y, z * thick * .62) for x, y in inner] + [(c[0], c[1], z * thick * bulge)]
    for i in range(n):
        j = (i + 1) % n
        f.append((i, j, n + j, n + i))
        k.append(tuple(int(x * .62) for x in rim))
        for side in (0, 1):
            o, w = side * n, 2 * n + side * (n + 1)
            f += [(o + i, o + j, w + j, w + i), (w + i, w + j, w + n)]
            k += [rim, tones[(i + side) % len(tones)]]
    a = np.array(v, float)
    cs, sn = math.cos(turn), math.sin(turn)
    a = np.stack([a[:, 0] * cs + a[:, 2] * sn, a[:, 1], a[:, 2] * cs - a[:, 0] * sn], 1) + np.array(at, float)
    return solid(m, a, f, k)


def tiles():
    """Sacred: pieces of a broken church window in their gold lead"""
    gold = (236, 170, 40)
    arch = [(-.30, -.42), (.30, -.42), (.34, .02), (.20, .36), (0, .56), (-.20, .36), (-.34, .02)]
    kite = [(0, -.44), (.36, .06), (0, .42), (-.30, .10)]
    slab = [(-.42, -.30), (.38, -.36), (.26, .32), (-.24, .36)]
    for name, pts, tones in (("TileA", arch, [(30, 78, 236), (16, 44, 178), (70, 140, 255), (24, 60, 210)]),
                             ("TileB", kite, [(236, 44, 110), (176, 16, 74), (255, 112, 160), (208, 26, 88)]),
                             ("TileC", slab, [(24, 178, 150), (10, 124, 110), (90, 226, 190), (16, 150, 130)])):
        piece(W, name, pane(Mesh(), pts, .15, gold, tones), pivot=(0, 0, 0))


def blooms():
    """Celestial: flowers of the night, a star of five petals each, that open where it has walked"""
    pal = {"s": (26, 58, 92), "l": (36, 96, 122), "p": (84, 88, 246), "q": (132, 146, 255), "t": (206, 218, 255), "u": (50, 40, 168), "y": (255, 206, 60)}
    for name, H, R, lean, turn in (("BloomA", 1.18, .56, .30, .2), ("BloomB", .78, .42, -.34, 1.1)):
        g = Grid(.07, (-.75, -.22, -.75), (.75, 1.62, .75), pal)
        y = g.Y
        bend = lean * np.clip(y / H, 0, 1) ** 2 * .5
        g.add((np.hypot(g.X - bend, g.Z) < .055) & (y < H), "s")
        for a0, y0, L in ((.6, .10, .52), (3.5, .24, .44)):  # two leaves
            u = g.X * math.cos(a0) + g.Z * math.sin(a0)
            v = -g.X * math.sin(a0) + g.Z * math.cos(a0)
            up = y0 + .75 * u - .55 * u ** 2
            g.add((u > 0) & (u < L) & (np.abs(v) < .13 * np.sin(np.clip(u / L, 0, 1) * math.pi) + .02) & (np.abs(y - up) < .05), "l")
        x0 = lean * .5
        for ring_, (r1, y1, w) in enumerate(((R, .30, .20), (R * .66, .40, .15))):  # an outer star and a steeper inner one
            for i in range(5):
                a0 = turn + math.tau * (i + .5 * ring_) / 5
                u = (g.X - x0) * math.cos(a0) + g.Z * math.sin(a0)
                v = -(g.X - x0) * math.sin(a0) + g.Z * math.cos(a0)
                t = np.clip(u / r1, 0, 1)
                wide = w * np.sin(np.clip(t * .86 + .14, 0, 1) * math.pi) ** .8 + .01
                rise = H + y1 * t ** 1.4
                m = (u > 0) & (u < r1) & (np.abs(v) < wide) & (np.abs(y - rise) < .055)
                g.add(m, "p" if ring_ == 0 else "q")
                g.paint(m & (t > .84), "t")
                g.paint(m & (y < rise - .02) & (t < .6), "u")
        g.add(g.ell((x0, H + .09, 0), (.12, .11, .12)), "y")
        piece(W, name, g, pivot=(0, 0, 0))


def clockwork():
    """Eternal: loose cogs and the two hands of a clock, without the clock"""
    pal = {"g": (238, 172, 56), "b": (164, 92, 36), "l": (255, 226, 128), "d": (92, 30, 30)}
    for name, R, teeth, spokes in (("CogA", .62, 10, 5), ("CogB", .42, 8, 4)):
        g = Grid(.06, (-.8, -.8, -.18), (.8, .8, .18), pal)
        r, th, az = np.hypot(g.X, g.Y), np.arctan2(g.Y, g.X), np.abs(g.Z)
        k = th * teeth / math.tau
        tooth = np.abs(k - np.round(k)) < .27
        g.add((r < R * .86) & (r > R * .56) & (az < .12), "g")
        g.add(tooth & (r < R * 1.12) & (r > R * .80) & (az < .10), "b")
        q = th * spokes / math.tau
        g.add((np.abs(q - np.round(q)) * math.tau / spokes * r < .055) & (r < R * .6) & (az < .08), "b")
        g.add((r < R * .24) & (az < .15), "l").cut(r < R * .09)
        g.paint((r > R * .78) & (r < R * .87) & (az < .13) & ~tooth, "l", "g")
        g.paint((r > R * .55) & (r < R * .63), "d", "g")
        piece(W, name, g, pivot=(0, 0, 0))
    for name, L, w in (("HandL", 1.75, .19), ("HandS", 1.15, .22)):
        g = Grid(.06, (-.4, -.4, -.12), (.4, L + .1, .12), pal)
        x, y, az = np.abs(g.X), g.Y, np.abs(g.Z)
        head = np.interp(y[0, :, 0], [L - .62, L - .50, L - .36, L], [w * .55, .34, .26, .02], left=0, right=0)[None, :, None]
        body = ((x < w * .62) & (y > -.30) & (y < L - .5)) | ((x < head) & (y > L - .62) & (y < L))
        g.add(body & (az < .07), "d")
        g.add(((x < w * .62 - .05) & (y > -.24) & (y < L - .5) | (x < head - .07) & (y > L - .56) & (y < L - .08)) & (az < .10), "g")
        r = np.hypot(g.X, g.Y)
        g.add((r < .19) & (az < .10), "d").add((r < .13) & (az < .12), "l")
        piece(W, name, g, pivot=(0, 0, 0))


def stones():
    """Cosmic: single stones that leave the ground for a while"""
    pal = {"a": (124, 104, 176), "b": (84, 66, 136), "c": (176, 160, 224), "m": (255, 96, 240)}
    rng = np.random.default_rng(31)
    for name, rr in (("StoneA", .36), ("StoneB", .27), ("StoneC", .20)):
        g = Grid(.06, (-.6, -.6, -.6), (.6, .6, .6), pal)
        m = g.ell((0, 0, 0), (rr * 1.5, rr * 1.05, rr * 1.2))
        for _ in range(8):
            v = rng.normal(size=3)
            v /= np.linalg.norm(v)
            m = m & (g.X * v[0] + g.Y * v[1] + g.Z * v[2] < rr * rng.uniform(.42, .84))
        g.add(m, "a")
        g.speckle("a", "b", .42, 5, 2)
        g.speckle("a", "c", .34, 9, 2)
        v = np.array((.5, .8, .3)) / np.linalg.norm((.5, .8, .3))
        g.paint(m & (np.abs(g.X * v[0] + g.Y * v[1] + g.Z * v[2]) < .045), "m")
        piece(W, name, g, pivot=(0, 0, 0))


def splinters():
    """Supreme: crystal that breaks out of the grass, a few points from one root"""
    col = lambda h, s, b: tuple(int(255 * q) for q in colorsys.hsv_to_rgb(h % 1, s, b))
    for name, hue, points in (("SplintA", .86, ((0, .06, 1.95, .33, 0), (.95, .50, 1.30, .26, 1.0), (3.0, .58, 1.05, .23, 4.2))),
                              ("SplintB", .50, ((.2, .18, 1.50, .30, 2.0), (3.5, .46, 1.15, .26, 5.1))),
                              ("SplintC", .12, ((0, .10, 1.15, .27, .6), (2.2, .60, .80, .20, 3.4), (4.4, .52, .92, .22, 5.6)))):
        m = Mesh()
        for j, (yaw, lean, L, r, spin) in enumerate(points):
            ax = np.array((math.sin(lean) * math.cos(yaw), math.cos(lean), math.sin(lean) * math.sin(yaw)))
            e1 = np.cross(ax, (0, 0, 1.0) if abs(ax[2]) < .9 else (1.0, 0, 0))
            e1 /= np.linalg.norm(e1)
            e2 = np.cross(ax, e1)
            ringat = lambda d, q: [tuple(ax * d + (e1 * math.cos(spin + math.tau * i / 5) + e2 * math.sin(spin + math.tau * i / 5)) * r * q) for i in range(5)]
            v = ringat(-.25, .8) + ringat(L * .62, 1.0) + [tuple(ax * L)]
            f, c = [tuple(range(5))], [col(hue, .7, .5)]
            for i in range(5):
                h = hue + .12 * j + .11 * i
                f += [(i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i), (5 + i, 5 + (i + 1) % 5, 10)]
                c += [col(h, .74, 1.0 - .22 * (i % 2)), col(h + .05, .38, 1.0)]
            solid(m, v, f, c)
        piece(W, name, m, pivot=(0, 0, 0))


def slivers():
    """Secret: pieces of the picture this world is painted on, black glass with light behind its edges"""
    edge = (40, 255, 226)
    dark = [(6, 30, 42), (10, 52, 62), (3, 16, 26), (24, 96, 104)]
    a = [(-.26, -.30), (.24, -.30), (.34, .42), (.04, 1.32), (-.16, .70)]
    b = [(-.20, -.30), (.26, -.30), (.20, .36), (-.14, .92)]
    c = [(-.30, -.30), (.16, -.30), (.30, .62), (-.06, .46)]
    piece(W, "SliverA", pane(Mesh(), a, .10, edge, dark, inset=.80, bulge=.75), pivot=(0, 0, 0))
    piece(W, "SliverB", pane(pane(Mesh(), b, .10, edge, dark, inset=.78, bulge=.75), c, .09, edge, dark[1:] + dark[:1], inset=.76, bulge=.75, at=(.20, 0, .16), turn=.9), pivot=(0, 0, 0))


def coals():
    """Primordial: black basalt that breaks out of the grass, a few columns from one root with fire between them, and a chunk of it"""
    rock, fire = [(20, 14, 18), (38, 28, 34), (58, 46, 54), (12, 8, 12)], [(255, 96, 14), (255, 168, 44)]
    for name, cols in (("CoalA", ((0, 0, 1.25, .24, .05), (.40, .06, .82, .20, .16), (-.34, .12, .62, .19, -.18), (.08, -.36, .48, .18, .06))),
                       ("CoalB", ((0, 0, .86, .25, -.08), (.38, -.10, .54, .20, .18), (-.26, -.26, .40, .18, -.12)))):
        m = Mesh()
        for j, (x, z, h, r, lean) in enumerate(cols):
            ring = lambda y, q: [(x + lean * max(y, 0) + r * q * math.cos(j + math.tau * i / 6), y, z + r * q * math.sin(j + math.tau * i / 6)) for i in range(6)]  # noqa: B023
            top = h - .09
            for y0, y1, q, tones in ((-.30, h * .34, 1.0, rock), (h * .34, h * .42, .90, fire), (h * .42, top, .97, rock)):  # a seam of fire runs through every column
                f = [tuple(range(6)), tuple(range(6, 12))] + [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)]
                solid(m, ring(y0, q) + ring(y1, q), f, [tones[0], tones[-1]] + [tones[(i + j) % len(tones)] for i in range(6)])
            f = [tuple(range(6)), tuple(range(6, 12))] + [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)]
            solid(m, ring(top, .97) + ring(h, .72), f, [rock[0], rock[2]] + [fire[i % 2] for i in range(6)])  # and round its top
        piece(W, name, m, pivot=(0, 0, 0))
    rng = np.random.default_rng(15)
    g = Grid(.06, (-.7, -.7, -.7), (.7, .7, .7), {"a": rock[1], "b": rock[0], "c": rock[2], "m": fire[0], "n": fire[1]})
    m = g.ell((0, 0, 0), (.62, .54, .58))
    for _ in range(9):
        v = rng.normal(size=3)
        v /= np.linalg.norm(v)
        m = m & (g.X * v[0] + g.Y * v[1] + g.Z * v[2] < rng.uniform(.38, .52))
    g.add(m, "a")
    g.speckle("a", "b", .42, 5, 2)
    g.speckle("a", "c", .34, 9, 2)
    for v, at, k in (((.5, .8, .3), .02, "m"), ((-.7, .3, .6), -.06, "m"), ((.2, -.5, .85), .08, "n")):  # cracks of fire right round it
        v = np.array(v) / np.linalg.norm(v)
        g.paint(m & (np.abs(g.X * v[0] + g.Y * v[1] + g.Z * v[2] - at + .05 * np.sin(g.X * 9 + g.Y * 7)) < .034), k)
    piece(W, "CoalC", g, pivot=(0, 0, 0))


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    S.new_scene()
    for fn in (moons, sun, wheel, bell, pebbles, shards, tiles, blooms, clockwork, stones, splinters, slivers, coals):
        fn()
    K.export(W)
    for o in list(K.bpy.context.scene.objects):
        K.bpy.data.objects.remove(o)
    if "sheet" in args:
        K.sheet(W, args[args.index("sheet") + 1], cols=5)
