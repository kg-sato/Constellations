"""The models of the film "The drawing" (tier 6, Galaxy Starlight Wings; src/client/Cine/SetsStars.luau) in the look of section 6 (tools/art/film_kit.py):
the ground under the way of the stars, a ravine between terraces of violet star rock with pale ledges and gold edges. The crags on both sides are the
section's own wall (NebulaCrag), the planet its FacetedPlanet; the film clones them. Command: tools/art/setkit.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import film_figures as FF  # noqa: E402
import film_kit as F  # noqa: E402
import setkit as T  # noqa: E402

S = T.S


F.section(6)
CELL = 2.5


@T.model
def StarsLand():
    """the ground: a ravine along the way of the star stones, wide and low under the drawing, terraces of long slabs that climb to the crags at x = 125"""
    m = F.Set("StarsLand", studs=5, grow=1.6)
    lo, hi = (-130, -45, -150), (130, 32.5, 110)
    g = m.cubes(CELL, lo, hi)
    x, z = np.meshgrid(*[np.arange(lo[i] / CELL, hi[i] / CELL) * CELL + CELL / 2 for i in (0, 2)], indexing="ij")
    dice, _ = F.slabs(x, z, (12, 30), (10, 22), 4)
    far = np.clip((-z - 24) / 14, 0, 1) * 26 * np.clip((z + 150) / 40, .25, 1)       # under the drawing the ravine opens wide
    way = np.abs(x + 2 * np.sin(z / 19)) - far + 7 * (dice[..., 0] - .5)
    high = np.full(x.shape, -27.5)
    for edge, h in ((24, -15.0), (42, -10.0), (64, -5.0), (86, 2.5), (108, 10.0)):
        high[way > edge] = h
    bank = way > 24
    high[bank] += CELL * np.round(1.4 * dice[..., 0] - .7)[bank]
    high[~bank] += CELL * np.floor(2.4 * dice[..., 0])[~bank]
    key = np.array(("RockL", "Cap", "RockL", "Rock"), object)[np.minimum((dice[..., 1] * 4).astype(int), 3)]
    key[~bank] = np.where(dice[..., 1] < .5, "Rock", "RockD")[~bank]
    F.land(g, high, "Rock")
    col = np.repeat(key[:, None, :], g.n[1], 1)
    for k in np.unique(key):
        g.put(str(k), g.solid & (col == k) & (g.Y > high[:, None, :] - 2 * CELL))           # the top two courses, rock under them
    lip = np.zeros(x.shape, bool)                                                          # a gold edge along the ravine, as on the steps of the section
    lip[1:-1, 1:-1] = bank[1:-1, 1:-1] & ~(bank[:-2, 1:-1] & bank[2:, 1:-1] & bank[1:-1, :-2] & bank[1:-1, 2:])
    g.put("GoldD", g.top() & lip[:, None, :])
    r = np.random.default_rng(12)
    for px, pz, h, w in ((-62, -98, 15, 10), (66, -92, 17.5, 10), (-88, -22, 20, 12.5), (90, -40, 15, 10), (-84, 34, 12.5, 10), (86, 22, 20, 12.5), (-106, -70, 25, 12.5), (108, -84, 27.5, 12.5),
                         (60, 62, 12.5, 10), (98, 74, 22.5, 12.5), (-58, 78, 15, 10)):                       # crags as in the wall: blocks set back on each other, pale stone on every ledge
        y = high[int((px - lo[0]) / CELL), int((pz - lo[2]) / CELL)] - CELL
        k = w / 2
        while h > 0 and k > 1:
            t = min(h, CELL * r.integers(2, 5))
            g.put("Rock" if r.random() < .6 else "RockD", g.box((px - k, y, pz - k), (px + k, y + t, pz + k)))
            g.put("Cap", g.box((px - k - CELL, y + t - CELL, pz - k - CELL), (px + k + CELL, y + t, pz + k + CELL)) if r.random() < .5 else g.box((px - k, y + t - CELL, pz - k), (px + k, y + t, pz + k)))
            y, h, k = y + t, h - t, k - CELL / 2 * r.integers(1, 3)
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


T.paint("starstone", (92, 74, 196), (196, 184, 255))
T.paint("starfoot", (40, 34, 104), (84, 72, 170))


@T.model
def StarsStone():
    """a flat star to step on, 1 from its middle to its tips, 0, 0, 0 = the middle of its top: a plate with a rim (GlowRim) and a star of light laid into it (GlowHeart),
    rough stone under it"""
    m = T.Set("StarsStone", grow=1.6)

    def star(far, near, deep, r):
        p = [((far if i % 2 == 0 else near) * np.sin(np.pi * i / 5), (far if i % 2 == 0 else near) * np.cos(np.pi * i / 5)) for i in range(10)]
        return S.plate(S.rounded(p, [.10 * far if i % 2 == 0 else .05 for i in range(10)], 2), deep, r)
    m.add(star(1.0, .60, .16, .05), "glow", part="GlowRim", at=(0, -.12, 0), rot=(90, 0, 0))
    m.add(star(.88, .52, .16, .06), "starstone", at=(0, -.08, 0), rot=(90, 0, 0))
    m.add(star(.46, .25, .10, .03), "glow", part="GlowHeart", at=(0, -.03, 0), rot=(90, 0, 0))
    for far, y, i in ((.62, -.27, 0), (.42, -.44, 1), (.22, -.62, 0)):     # three steps that get smaller
        m.add(star(far, far * .66, .2, .05), "starfoot", at=(0, y, 0), rot=(90, 36 * i, 0))
    return m


# the stars and the small one with a face: film_figures.py
FF.into(T.MODELS, "StarsStar", "StarsStarDim", "StarsGuide")


if __name__ == "__main__":
    T.run("Stars")
