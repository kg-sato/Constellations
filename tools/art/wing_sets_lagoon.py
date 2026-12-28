"""The models of the Starsea Wings' film, "The sleeper in the reef" (docs/SET_FILMS.md "15 Starsea", src/client/Cine/SetsLagoon.luau) in the look of
section 15 (tools/art/film_kit.py): a basin of stepped rock whose ground is the night sky, reefs with corals of cubes, the great coral arch and a ring of
bubbles. The reef walls round them are section 15's own (ReefWall), which the film clones; the giant that sleeps there and the small fish are in
film_figures.py.
    python tools/art/turn.py tools/art/wing_sets_lagoon.py [only=LagoonArch,...] [views]

The surface of the water lies at y = 0; all fish look toward -Z."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import blockkit as B  # noqa: E402
import film_figures as FF  # noqa: E402
import film_kit as F  # noqa: E402
import setkit as T  # noqa: E402

S, K = T.S, T.K
F.section(15, rockw=("RockD", "RockL"), coral=("CoralD", "CoralL"), coral2=("Sun", "SunL"), coral3=("Violet", "VioletL"))
F.tone("Night", (40, 44, 96))
F.tone("Kelp", (64, 170, 140))
F.tone("Foam", (236, 250, 252))
T.paint("kelp", F.C["Kelp"][1], F.C["Kelp"][2])
T.paint("foamy", F.C["Foam"][1], F.C["Foam"][2])


def brick(size, bevel=.2, taper=(1, 1)):
    """a block with soft edges for 44 triangles; bevel = its share of the shortest side, taper = (x, z) of its top against its foot"""
    w, h, d = size
    v, _, f = B._box((w, d, h), bevel * min(size), taper)
    return S.Solid(np.c_[v[:, 0], v[:, 2], -v[:, 1]], f, 50)


def along(a, b, size, taper=(1, 1), z=(0, 0, 1), more=0.0, bevel=.2):
    """a block from a to b: size = (wide, deep)"""
    a, b = np.array(a, float), np.array(b, float)
    y = b - a
    L = np.linalg.norm(y)
    y /= L
    x = np.cross(y, np.array(z, float))
    x /= np.linalg.norm(x)
    return brick((size[0], L + more, size[1]), bevel, taper).at((a + b) / 2, np.stack([x, y, np.cross(x, y)], 1))


def out(s):
    """the same solid with its faces outward"""
    return s if S._volume(s) > 0 else S.Solid(s.v, [q[::-1] for q in s.f], s.soft)


def star(r):
    """a small block of light on its corner, 8 triangles"""
    return S.Solid([(r, 0, 0), (-r, 0, 0), (0, r, 0), (0, -r, 0), (0, 0, r), (0, 0, -r)], [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)], 10)


def horn(g, at, size, keys, r, way=(0, 1, 0)):
    """a staghorn coral out of cubes, as they stand on the walls of the section: a stem that forks twice"""
    at, up = np.array(at, float), np.array(way, float)
    side = np.cross(up, (.3, .2, 1.0))
    side /= np.linalg.norm(side)
    w = max(g.s * .55, size * .1)

    def rod(a, b, k):
        for u in np.linspace(0, 1, int(np.linalg.norm(b - a) / g.s * 2) + 2):
            p = a + (b - a) * u
            g.put(k, (np.maximum(np.maximum(np.abs(g.X - p[0]), np.abs(g.Y - p[1])), np.abs(g.Z - p[2])) < w))
    top = at + up * size * .4
    rod(at - up * g.s, top, keys[0])
    for s in (-1, 1):
        elbow = top + side * s * size * .34
        rod(top, elbow, keys[0])
        rod(elbow, elbow + up * size * r.uniform(.3, .6), keys[1])
        rod(elbow + side * s * size * .02, elbow + side * s * size * .24 + up * size * .16, keys[1])


# ------------------------------------------------------------------------------------------------ the place

@T.model
def LagoonDeep():
    """the basin: terraces of rock that climb away from a ground of night, sand on their edges; GlowStar = the stars down there"""
    r = np.random.default_rng(15)
    m = F.Set("LagoonDeep", grow=1.5, reach=40)
    g = m.cubes(4, (-164, -84, -164), (164, 12, 164))
    x, z = np.meshgrid(g.X[:, 0, 0], g.Z[0, 0, :], indexing="ij")
    q = np.maximum(np.maximum(np.abs(x), np.abs(z)) * 1.02, np.hypot(x, z) * .94) + 16 * (K.noise(x / 40, .5, z / 40, 7) - .5) + 9 * (K.hash3(np.floor(x / 16).astype(int), 0, np.floor(z / 16).astype(int), 3) - .5)
    high, key = np.full(x.shape, -76.0), np.full(x.shape, "Night", object)
    for i, (far, up, k) in enumerate(((46, -68, "Deep"), (60, -60, "RockD"), (76, -52, "Rock"), (92, -40, "RockD"), (108, -32, "Rock"), (124, -20, "RockL"), (142, -8, "Rock"))):
        high[q > far], key[q > far] = up, k
        edge = (q > far) & (q < far + 5)
        if i > 1:
            key[edge & (K.noise(x / 22, i, z / 22, 5) > .5)] = "Sand" if i % 2 == 0 else "RockL"
    F.land(g, high, key)
    g.cut(np.hypot(g.X, g.Z) > 163)
    for _ in range(26):                                                 # blocks that lie on the terraces
        a, d, s = r.uniform(0, math.tau), r.uniform(58, 132), r.uniform(4, 9)
        x0, z0 = d * math.cos(a), d * math.sin(a)
        y = high[int((x0 + 164) / 4), int((z0 + 164) / 4)]
        for w, h, k in ((s, s * .8, "Rock"), (s * .6, s * 1.5, "RockL")):
            g.put(k, g.box((x0 - w, y - 1, z0 - w), (x0 + w, y + h, z0 + w)))
    for i in range(150):
        a, d = r.uniform(0, math.tau), 74 * math.sqrt(r.uniform(.01, 1))
        y = np.interp(d, [0, 46, 60, 78], [-76, -76, -64, -52]) + r.uniform(2, 13)
        m.add(star(r.choice([.35, .5, .5, .8, 1.3])), "glow", at=(d * math.sin(a), y, d * math.cos(a)), rot=(0, r.uniform(0, 90), 0), part="GlowStar")
    return m


@T.model
def LagoonArch():
    """the great coral arch of section 15 in stairs of cubes, 92 wide inside; its 0 is the middle of the circle, it stands in the x y plane"""
    r = np.random.default_rng(9)
    m = F.Set("LagoonArch", grow=1.3)
    g = m.cubes(2.5, (-75, -45, -20), (75, 85, 20))
    q, a = np.hypot(g.X, g.Y), np.degrees(np.arctan2(g.Y, g.X))
    open_ = (a > -36) | (a < -144)
    turn = np.floor((a + 360) / 7.5).astype(int)
    for lo, hi, deep, keys in ((50, 62.5, 7.5, ("CoralD", "CoralD", "Coral")), (46, 52.5, 10, ("Coral", "Coral", "CoralL")), (57.5, 61, 10, ("CoralD", "CoralD", "CoralD"))):
        on = open_ & (q > lo) & (q < hi + 2.5 * (turn % 3 == 0)) & (np.abs(g.Z) < deep)
        for i, k in enumerate(keys):
            g.put(k, on & (turn % 3 == i))
    for s in (-1, 1):                                                   # it stands on rock
        for w, y, k in ((17.5, -30, "RockD"), (13.5, -22, "Rock"), (10, -14, "RockL")):
            F.blocks(g, (np.abs(g.X - s * 52) < w) & (g.Y < y) & (np.abs(g.Z) < w), (k, "Rock"), 10, 2)
    fine = m.cubes(1.25, (-75, -20, -20), (75, 90, 20), at=(0, 0, 0))
    for deg, z, size, keys in ((38, 8, 15, ("Violet", "VioletL")), (66, -4, 13, ("Sun", "SunL")), (96, 5, 17, ("Violet", "VioletL")), (124, 8, 14, ("Sun", "SunL")), (150, 6, 13, ("Violet", "VioletL"))):
        t = math.radians(deg)
        horn(fine, (61 * math.cos(t), 61 * math.sin(t), z), size, keys, r)
    for deg in (26, 37, 47, 58, 118, 127, 139, 150):                    # weed hangs down into the opening, not over his head
        t = math.radians(deg + r.uniform(-3, 3))
        x, y, L = 46 * math.cos(t), 46 * math.sin(t), r.uniform(3, 8)
        fine.put("Kelp", (np.abs(fine.X - x) < 1.3) & (fine.Y < y + 3) & (fine.Y > y - L) & (np.abs(fine.Z - r.uniform(-6, 6)) < .7))
    return m


@T.model
def LagoonReef():
    """a pillar of stepped rock whose head is a garden of corals; its top lies at 0"""
    r = np.random.default_rng(4)
    m = F.Set("LagoonReef", grow=1.4)
    g = m.cubes(1.25, (-16, -38, -14), (16, 14, 14))
    X, Y, Z = g.X, g.Y, g.Z
    for i, (y0, y1, w, d, k) in enumerate(((-38, -27, 8.5, 7.5, "RockD"), (-27, -17.5, 7, 6.5, "Rock"), (-17.5, -8.5, 8.5, 7.5, "RockD"), (-8.5, -1, 10.5, 9, "Rock"))):
        F.blocks(g, (np.abs(X - .6 * (i % 2)) < w) & (np.abs(Z) < d) & (Y > y0) & (Y < y1), (k, "Rock" if k == "RockD" else "RockL"), 6, i)
        g.put("Sand" if i % 2 else "RockL", (np.abs(X - .6 * (i % 2)) < w + 1.25) & (np.abs(Z) < d + 1.25) & (Y > y1 - 1.25) & (Y < y1))
    F.blocks(g, g.box((-14, -10, -3), (-7, -4, 5)), ("RockL", "Rock"), 5, 7)
    for x, z, size, keys in ((-4.4, 1.6, 13, ("CoralD", "Coral")), (5, -3.4, 11, ("Violet", "VioletL")), (3.6, 5, 8, ("Sun", "SunL"))):
        horn(g, (x, -1, z), size, keys, r)
    F.blocks(g, g.box((-12.4, -4, -1.4), (-8.4, -1.2, 3.4)), ("Sun", "SunL"), 2.5, 1)
    for x, z, h in ((-8, -5, 6), (-1.4, -6.4, 8), (8.6, 2, 7), (0, 7.4, 5), (9, -6.6, 5)):
        g.put("Kelp", (np.abs(X - x) < .7) & (np.abs(Z - z) < .7) & (Y > -2) & (Y < h))
        g.put("Kelp", (np.abs(X - x - 1.2) < .7) & (np.abs(Z - z) < .7) & (Y > h * .4) & (Y < h * .7))
    return m


@T.model
def LagoonRing():
    """a ring of bubbles, 10 across, that lies flat"""
    r = np.random.default_rng(3)
    m = T.Set("LagoonRing", grow=1, least=0)
    for i in range(22):
        a = math.tau * i / 22
        w = r.uniform(.9, 2)
        d = 5 + r.uniform(-.5, .5)
        m.add(brick((w, w, w), .05), "foamy", at=(d * math.sin(a), r.uniform(-.4, .4), d * math.cos(a)))
    return m


# the small fish and the giant: film_figures.py. The film turns the giant's lids about its eyes (17, 2.6, -25), which look 42 degrees out
FF.into(T.MODELS, "LagoonFry", "LagoonGiant")


if __name__ == "__main__":
    T.run("Lagoon")
