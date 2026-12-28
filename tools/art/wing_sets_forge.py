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
F.tone("Gold", (232, 164, 60))
F.tone("GoldD", (184, 112, 48))
T.paint("gold", F.C["GoldD"][1], F.C["Gold"][2])


@T.model
def ForgeHall():
    """the lake of lava 26 under the anvil's face, with rafts of crust; three arches that carry the chain; behind the smith the furnace. Part Lava: the film
    lets it glow"""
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
@F.cubed(.42)
def ForgeOre():
    """a lump of black stone with fire in it, 3.4 wide"""
    m = T.Set("ForgeOre", grow=1.4, least=300)
    for p, s, a in (((0, .75, .1), (2.6, 1.6, 2.3), 12), ((-1.1, .5, -.5), (1.4, 1.1, 1.5), 40), ((1.1, .55, .5), (1.5, 1.2, 1.4), -24), ((.2, 1.5, .5), (1.5, 1.1, 1.2), 60)):
        m.add(brick(s, .28, (.8, .8)), "coal", at=p, rot=(0, a, 6))
    for p, s, a in (((-.5, 1.75, -.35), (1.1, 1.9, 1), 14), ((.75, 1.35, -.65), (.9, 1.5, .9), -26), ((-1.35, 1.05, .45), (.8, 1.2, .8), 30), ((.15, .7, -1.15), (1.3, .7, .6), 0)):
        m.add(brick(s, .1, (.5, .5)), "glow", at=p, rot=(0, a, -a), part="GlowOre")
    return m


# the smith, his right arm and his hammer: film_figures.py. The film knows his shoulder (21, 27, 0) and the length of his arm, 18 and 19
FF.into(T.MODELS, "ForgeSmith", "ForgeArm", "ForgeHammer")


if __name__ == "__main__":
    T.run("Forge")
