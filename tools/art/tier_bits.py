"""tier_bits: the small solid things the pet tiers wear in the world (src/client/Pets/TierAura.luau): moons, a sun, a chariot
wheel, a bell, belts of floating rock, prism shards. Voxels like the pets. Headless Blender.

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


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    S.new_scene()
    for fn in (moons, sun, wheel, bell, pebbles, shards):
        fn()
    K.export(W)
    for o in list(K.bpy.context.scene.objects):
        K.bpy.data.objects.remove(o)
    if "sheet" in args:
        K.sheet(W, args[args.index("sheet") + 1], cols=5)
