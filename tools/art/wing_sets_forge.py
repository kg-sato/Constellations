"""The models of the Magma Core Wings' film, "The one blow" (docs/SET_FILMS.md "7 Magma Core", src/client/Cine/SetsForge.luau) in the look of section 7
(tools/art/film_kit.py): the lake of lava with three stepped arches over it and the furnace, the anvil as long as a street, the chain with its hook and
the piece of ore. The cliffs round them are section 7's own (MagmaCliff), which the film clones; the smith is in film_figures.py.
    python tools/art/turn.py tools/art/wing_sets_forge.py [only=ForgeHall,...] [views]

The anvil's face is y 0. He comes at +Z, the smith stands at -Z and is built looking toward -Z: the film turns him round."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import film_figures as FF  # noqa: E402
import film_kit as F  # noqa: E402
import setkit as T  # noqa: E402
from wing_sets_tomb import brick  # noqa: E402

T.MODELS.clear()                                                        # the tomb's own models stay in their pack
S, K = T.S, T.K
F.section(7, steel=("BasaltL", "Ash"), iron=("BasaltD", "Basalt"), coal=("RockD", "Basalt"))
F.tone("Lava", (236, 84, 20))
F.tone("LavaL", (255, 148, 40))
for n, c in dict(HotC=(170, 138, 98), HotM=(162, 97, 50), HotE=(130, 66, 40)).items():        # what glows, from its core to its edge: Neon makes yellow, orange and red of these (Pets/BlockFx, GIVE and SHOWS)
    F.tone(n, [tuple(v * k for v in c) for k in (.74, .80, .92, 1)])
F.tone("WarmA", (150, 98, 88))                                          # stone right beside the lava, and a little farther off
F.tone("WarmB", (122, 96, 100))
F.tone("Gold", (232, 164, 60))
F.tone("GoldD", (184, 112, 48))
T.paint("gold", F.C["GoldD"][1], F.C["Gold"][2])


def falls(m):
    """the lava at the six feet of the arches (their inner sides lie at x +-50): stone and lava on two grids, in each cube only one of them"""
    lo, hi = (-51.25, -27.5, -57.5), (51.25, 53.75, 57.5)
    g, h = m.cubes(1.25, lo, hi), m.cubes(1.25, lo, hi, part="GlowFall")
    d, y = 50 - np.abs(g.X), g.Y                                        # d = how far out of the wall
    for i, z in enumerate((45, -15, -45)):
        u = np.abs(g.Z - z)
        wave = 1.25 * (K.hash3(np.floor(y / 3.75).astype(int), (g.Z > z).astype(int), np.sign(g.X).astype(int), i) > .55)      # its edges are not straight
        box = lambda out, wide, y0, y1: (d > 0) & (d < out) & (u < wide) & (y > y0) & (y < y1)      # noqa: E731,B023
        g.put("BasaltL", box(6.25, 5, 41.25, 51.25))                     # the spout: a head of stone with a channel in it
        g.put("RockL", box(7.5, 6.25, 48.75, 51.25) | box(7.5, 5, 40, 41.25))
        g.put("Gold", box(7.5, 6.25, 47.5, 48.75))
        for y0, out, wide in ((16.25, 8.75, 6.25), (-6.25, 10, 7.5)):                               # the shelves
            g.put("Basalt", box(out, wide, y0, y0 + 3.75))
            g.put("RockL", box(out, wide, y0 + 2.5, y0 + 3.75))
            g.put("BasaltD", box(out - 2.5, wide - 2.5, y0 - 2.5, y0))
        pool = (d > 0) & (np.hypot(d, 1.1 * u) < 12.5 + wave) & (y < -23.75)
        on, q = pool, np.where(pool, .75, 9.0)
        for out, wide, y0, y1 in ((5, 1.25 + wave, 18.75, 43.75), (6.25, 2.5 + wave, -3.75, 18.75), (7.5, 3.75 + wave, -27.5, -3.75), (7.5, 2.5, 42.5, 46.25), (7.5, 3.75, 18.75, 20), (8.75, 5, -3.75, -2.5),
                                  (8.75, 2.5, 16.25, 20), (10, 3.75, -6.25, -2.5)):                 # three falls, its mouth, what lies on the shelves and runs over their edges
            here = box(out, wide, y0, y1)
            on = on | here
            q = np.where(here, np.minimum(u / wide, np.abs(2 * d / out - 1)), q)                    # brightest along the middle of every side, not in bands across it
        lane = np.floor((g.Z + np.abs(g.X)) / 2.5).astype(int)         # long streaks that run down, each lane has its own
        q = q + .4 * (K.hash3(lane, np.floor((y + 7.5 * (lane % 3)) / 22.5).astype(int), np.sign(g.X).astype(int), i) - .5)
        g.cut(on)
        for key, a in (("HotE", 99), ("HotM", .86), ("HotC", .30)):
            h.put(key, on & (q < a))


@T.model
def ForgeHall():
    """the lake of lava 26 under the anvil's face, with rafts of crust; three arches that carry the chain; behind the smith the furnace. Part Lava: the film
    lets it glow. Down each foot of the arches lava runs out of a spout, over two shelves, broader with each one: part GlowFall"""
    r = np.random.default_rng(7)
    m = F.Set("ForgeHall", studs=5)
    g = m.cubes(2.5, (-80, -40, -120), (80, 105, 105))
    X, Y, Z = g.X, g.Y, g.Z
    rock, dark = ("Basalt", "BasaltL", "Rock"), ("BasaltD", "Basalt", "RockD")
    for z in (45, -15, -45):                                            # the arches stand on stepped feet and lean on the cliffs
        F.arch(g, (0, -40, z), 100, 128, 15, 12.5, rock)
        F.arch(g, (0, -40, z), 100, 128, 5, 17.5, ("RockL", "BasaltL"))
        for s in (-1, 1):
            for w, h in ((17.5, 8), (13, 14), (10, 19)):
                F.blocks(g, (np.abs(X - s * 60) < w) & (Y < -40 + h) & (np.abs(Z - z) < w * .8), dark, 7.5, 3)
            g.put("Gold", (np.abs(np.abs(X) - 57.5) < 10.1) & (np.abs(Y - 11.2) < 1.3) & (np.abs(Z - z) < 8.8) & g.solid)
        for s in (-1, 1):                                               # the stone beside the lava has its light
            off, d = np.abs(Z - z), s * X
            by = g.solid & (d > 50) & (d < 52.6) & (Y < 42)
            g.put("WarmB", by & (off < 8.8) & (Y < 34))
            g.put("WarmA", by & (off < 6.3))
    falls(m)
    # the furnace: a stepped gate of three frames, each deeper in
    for thick, z0, z1, keys in ((22.5, -112, -100, dark), (12.5, -112, -96, rock), (5, -112, -92, ("Gold", "GoldD"))):
        F.arch(g, (0, -40, (z0 + z1) / 2), 62, 102, thick, z1 - z0, keys)
    lava = m.cubes(5, (-85, -40, -125), (85, 65, 110), "Lava")
    n = K.noise(lava.X / 26, .5, lava.Z / 26, 5)
    lake = lava.Y < -25
    lava.put("Lava", lake)
    lava.put("LavaL", lake & (n > .52))
    fire = (np.abs(lava.X) < 34) & (lava.Z < -110) & (np.hypot(lava.X, np.maximum(lava.Y - 29, 0)) < 34)
    lava.put("LavaL", fire)
    lava.put("Lava", fire & (K.noise(lava.X / 12, lava.Y / 26, .5, 9) > .5))
    for _ in range(46):                                                 # rafts of crust in two steps
        x, z, w, d = r.uniform(-76, 76), r.uniform(-96, 100), r.uniform(4, 11), r.uniform(4, 11)
        if abs(x) < 20 + w:
            continue
        g.put("Crust" if r.random() < .6 else "BasaltD", g.box((x - w, -26, z - d), (x + w, -23.7, z + d)))
        g.put("Basalt", g.box((x - w * .6, -24, z - d * .6), (x + w * .5, -21, z + d * .6)))
    g.cut((np.abs(X) > 35) & (np.abs(X) < 46) & (Y > -27.5) & (Y < -20) & np.any([np.abs(Z - z) < 13 for z in (45, -15, -45)], 0))      # no crust where the lava falls in
    return m


@T.model
@F.cubed(2, studs=4)
def ForgeAnvil():
    """its face at y 0, 32 wide, from z -56 to 32; then the horn, its point at z 60. It stands in the lava"""
    m = T.Set("ForgeAnvil", grow=1.5)
    for k in range(4):                                                  # the face in four plates, a gold strip between two
        m.add(brick((32, 9, 21.6), .08), "steel", at=(0, -4.5, 21 - 22 * k))
        if k:
            m.add(brick((32.6, 8.6, 1.6), .2), "gold", at=(0, -4.44, 32 - 22 * k))
    m.add(S.loft([[(x * w, y * h - h, z) for x, y in ((-1, -.55), (-.6, -1), (.6, -1), (1, -.55), (1, .84), (.88, 1), (-.88, 1), (-1, .84))]
                  for z, w, h in ((60, 1.4, 1), (57, 4.2, 2.3), (50, 9, 3.6), (42, 13, 4.6), (32.4, 15.6, 5.2))], 40), "steel")
    m.add(brick((33.6, 5, 90), .16), "iron", at=(0, -10.6, -12))
    m.add(brick((34.4, 2.4, 91), .2), "gold", at=(0, -14, -12))
    m.add(brick((20, 14, 66), .12, (1.3, 1.14)), "iron", at=(0, -20, -12))
    return m


@T.model
@F.cubed(.6)
def ForgeChain():
    """a chain that hangs from far above; its 0 is where his soles stand in the hook"""
    m = T.Set("ForgeChain", grow=1, least=0)
    m.add(S.tube([(2.3, 4.4, 0), (2.5, 2.2, 0), (2.4, .3, 0), (1.6, -.9, 0), (0, -1.2, 0), (-1.5, -.9, 0), (-2.4, .4, 0)], [.5, .56, .6, .62, .62, .5, .24], n=8), "gold", up=(0, 1, 0))
    m.add(brick((3, .5, 2.2), .3), "iron", at=(0, -.3, 0))
    m.add(brick((1.7, 1.7, 1.7), .3), "gold", at=(2.3, 5.2, 0))
    for k in range(26):
        y, ring = 8 + 4.1 * k, []
        for i in range(10):
            a = 2 * math.pi * i / 10
            u, v = 1.15 * math.cos(a), 1.6 * math.sin(a) + (1.05 if math.sin(a) > 0 else -1.05)
            ring.append((2.3 + u, y + v, 0) if k % 2 else (2.3, y + v, u))
        m.add(S.tube(ring, .42, n=6, closed=True), "iron" if k % 2 else "gold")
    return m


@T.model
def ForgeOre():
    """a lump of black stone with fire in it, 3.6 wide: four pieces of ore that are nearly white in the middle of each side and dark red at the edges, and cracks one cube deep"""
    m = F.Set("ForgeOre", grow=1.4, least=300)
    lo, hi = (-2.2, 0, -2.2), (2.2, 3.4, 2.2)
    g, h = m.cubes(.2, lo, hi), m.cubes(.2, lo, hi, part="GlowOre")
    box = lambda t, p, q: np.maximum(np.maximum(np.abs(t.X - p[0]) / q[0], np.abs(t.Y - p[1]) / q[1]), np.abs(t.Z - p[2]) / q[2]) * 2 < 1      # noqa: E731
    stone = np.any([box(g, p, q) for p, q in (((0, .5, 0), (3.6, 1.0, 3.2)), ((.1, .8, .1), (3.2, 1.6, 2.8)), ((-.7, 1.1, .5), (1.8, 2.2, 1.8)), ((.9, 1.0, .5), (1.6, 2.0, 1.4)), ((.1, 1.3, .7), (1.8, 2.6, 1.2)),
                                               ((-1.7, .3, .5), (.8, .6, 1.6)), ((1.7, .4, -.3), (.8, .8, 1.2)))], 0)
    F.blocks(g, stone, ("RockD", "BasaltD", "RockD", "Basalt"), .8, 2)
    g.put("BasaltL", g.top() & (K.noise(g.X / .5, .5, g.Z / .5, 4) > .52))
    seam = np.abs(K.noise(g.X / .9, g.Y / .8, g.Z / .9, 6) - .5) < .055
    crack = g.surface() & seam & (g.Y > .2)
    g.cut(crack)
    under = g.surface() & seam & (g.Y > .2)                              # what lies at the bottom of a crack
    g.cut(under)
    h.put("HotE", under)
    h.put("HotM", under & (np.abs(K.noise(g.X / .9, g.Y / .8, g.Z / .9, 6) - .5) < .03))
    for p, q in (((-.5, 1.7, -.5), (1.4, 2.2, 1.4)), ((.9, 1.1, -.9), (1.4, 1.8, 1.4)), ((-1.3, .9, .3), (1.0, 1.4, 1.4)), ((.1, .5, -1.5), (1.8, 1.0, .6)), ((1.1, 1.9, .5), (1.0, .6, 1.0))):
        x, y, z = (np.abs(t - c) / (w / 2) for t, c, w in zip((g.X, g.Y, g.Z), p, q))
        on = (np.maximum(np.maximum(x, y), z) < 1) & (np.sort(np.stack([x, y, z]), 0)[1] + np.maximum(np.maximum(x, y), z) < 1.72)      # its edges are broken off
        g.cut(on)
        edge = np.sort(np.stack([x, y, z]), 0)[1]                        # on a side of a block the second largest says how near its edge is
        for key, k in (("HotE", 9), ("HotM", .62), ("HotC", .36)):
            h.put(key, on & (edge < k))
    return m


# the smith, his right arm and his hammer: film_figures.py. The film knows his shoulder (21, 27, 0) and the length of his arm, 18 and 19
FF.into(T.MODELS, "ForgeSmith", "ForgeArm", "ForgeHammer")


if __name__ == "__main__":
    T.run("Forge")
