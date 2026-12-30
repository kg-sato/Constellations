"""The set of the Thunderbolt Wings' film (docs/SET_FILMS.md section 6, src/client/Cine/SetsThunder.luau), in the look of section 3 since 2026-12-28
(docs/FILM_KIT.md): a cliff of studded basalt plates with columns at its rim, a rod of the tower as a stepped pillar with light in its seams, the black
sea far below, and the lightning. The storm's walls round it are section 3's own (StormWall), which the film clones. Build it with
    python tools/art/turn.py tools/art/wing_sets_thunder.py [only=ThunderSpire,...] [views]
The set's 0, 0, 0 is the middle of the cliff's top; the sea lies 320 studs under it."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import film_kit as F  # noqa: E402
import setkit as T  # noqa: E402

S, K = T.S, T.K
F.section(3)
F.tone("Copper", (206, 132, 122))
T.paint("zap", (112, 206, 255), (54, 136, 250), ((.42, .56, .98), (.86, .94, 1)))
T.paint("zap2", (150, 226, 255), (84, 168, 255), ((.42, .56, .98), (.86, .94, 1)))


def block(size, r, jag=0.0, seed=0, taper=(1, 1)):
    """a stone with its edges cut: 44 triangles that shade like a round one; jag = how far its corners stray, as a share of its size"""
    h, rng = np.array(size, float) / 2, random.Random(seed)
    r = min(r, .45 * h.min())
    v, of = [], {}
    for s in ((x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)):
        off = np.array([rng.uniform(-1, 1) * jag * h[i] * 2 for i in range(3)])
        for a in range(3):
            p = np.array([s[i] * (h[i] - (0 if i == a else r)) for i in range(3)])
            of[s, a] = len(v)
            v.append(p + off)
    f = []
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3

        def at(sa, sb, sc):
            s = [0, 0, 0]
            s[a], s[b], s[c] = sa, sb, sc
            return tuple(s)
        for sa in (-1, 1):
            f.append([of[at(sa, *q), a] for q in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            for sb in (-1, 1):
                f.append([of[at(sa, sb, -1), a], of[at(sa, sb, 1), a], of[at(sa, sb, 1), b], of[at(sa, sb, -1), b]])
    f += [[of[s, a] for a in range(3)] for s in {k[0] for k in of}]
    v = np.array(v)
    if taper != (1, 1):
        u = (v[:, 1] / h[1] + 1) / 2
        v[:, 0] *= 1 + (taper[0] - 1) * u
        v[:, 2] *= 1 + (taper[1] - 1) * u
    out = []
    for q in f:
        p = v[q]
        n = np.cross(p[1] - p[0], p[2] - p[0])
        out.append(q if n @ (p.mean(0) - v.mean(0)) > 0 else q[::-1])
    return S.Solid(v, out, 80)


def stick(a, b, wide, deep=None, over=.5, taper=1.0, jag=0.0, seed=0):
    """a bar from a to b as (solid, dict(at, rot)); it stands over both ends by `over` of its width, so that two of them close a corner"""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    n = np.linalg.norm(d)
    y = d / n
    x = np.cross(y, (0, 0, 1.0))
    x /= np.linalg.norm(x)
    s = block((wide, n + 2 * over * wide, deep or wide), min(wide, deep or wide) * .28, jag, seed, (taper, taper))
    return s, dict(at=(a + b) / 2, rot=np.stack([x, y, np.cross(x, y)], 1))


def bar(size):
    """a plain box, 12 triangles: for what glows, which has no shading"""
    x, y, z = np.array(size, float) / 2
    v = np.array([(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)])
    return S.Solid(v, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]], 30)


def bolt(m, pts, wide, no="", thin=.4, deep=.85, seed=0):
    """lightning as a thing one could hold: a chunky zigzag of azure stones, thick at its beginning and a point at its end, and through it runs a paler
    heart that stands out of them a little in front and behind (part GlowCore; the stones are the part Bolt, if there is a number)"""
    pts, n, rng = [np.array(p, float) for p in pts], len(pts) - 1, random.Random(seed)
    for i in range(n):
        a, d = pts[i], pts[i + 1] - pts[i]
        w = wide * (1 + (thin - 1) * i / max(n - 1, 1))
        k, end = 2 if np.linalg.norm(d) > 4.5 * w else 1, i == n - 1
        for j in range(k):
            g = w * rng.uniform(.92, 1.14)
            s, how = stick(a + d * (j / k), a + d * ((j + 1) / k), g, g * deep, .42 if k == 1 else .3, .3 if end and j == k - 1 else thin ** (.5 / n), .035, rng.random())
            m.add(s, ("zap", "zap2")[(i + j) % 2], part="Bolt%s" % no if no else "", **how)
        _, how = stick(a, a + d, 1)
        m.add(bar((w * .36, np.linalg.norm(d) * (.8 if end else 1) + w * .3, w * deep * 1.2)), "glow", part="GlowCore%s" % no, keep=True, at=a + d * (.4 if end else .5), rot=how["rot"])


def ground(g, seeds, way):
    """plates of basalt: which one is nearest, counted along the cubes; how high each lies (0 where he walks) and the cracks between them"""
    x, z = g.X[:, 0, :], g.Z[:, 0, :]
    far = np.stack([.75 * np.maximum(np.abs(x - a), np.abs(z - b)) + .25 * (np.abs(x - a) + np.abs(z - b)) for a, b in seeds])
    plate = far.argmin(0)
    crack = np.zeros(x.shape, bool)
    crack[:-1] |= plate[:-1] != plate[1:]
    crack[:, :-1] |= plate[:, :-1] != plate[:, 1:]
    dice = np.array([K.hash3(i, 7, 3, 5) for i in range(len(seeds))]).reshape(-1)[plate]
    high = np.where(np.abs(np.array(seeds)[plate][..., 0]) < way, 0, g.s * np.floor(dice * 3 - .5))
    return x, z, plate, crack, high


def seam(g, on, off, deep, seed):
    """light in a crack of the stone: a groove one cube deep, white-hot at its bottom (GlowCore), and here and there a cube of its edge that burns blue (GlowEdge).
    off = how many cubes beside its line, deep = how many studs under the face"""
    g.put("GlowEdge", on & (off > .7) & (off < 1.7) & (deep < g.s) & (K.hash3(g.I[0], g.I[1], np.sign(g.I[2]).astype(int), seed) < .42))
    g.put("GlowCore", on & (off < .7) & (deep > g.s) & (deep < 2 * g.s))
    g.cut(on & (off < .7) & (deep < g.s))


def column(g, x, z, w, d, h, key, moss=True):
    """a basalt column as in the walls of section 3: joints across it, moss on its head and in roots over its edges, a crooked seam of light in its front"""
    s = g.s
    on = g.box((x - w / 2, -30, z - d / 2), (x + w / 2, h, z + d / 2))
    g.put(key, on)
    for k in range(3):
        y = h * (.3 + .22 * k)
        g.put("BasaltD", on & (np.abs(g.Y - y) < s / 2))
    if moss:
        g.put("Moss", g.box((x - w / 2 - s, h, z - d / 2 - s), (x + w / 2 + s, h + s, z + d / 2 + s)))
        hang = 1 + np.floor(3 * K.hash3(g.I[0], 0, g.I[2], int(h)))
        edge = g.box((x - w / 2 - s, h - 4 * s, z - d / 2 - s), (x + w / 2 + s, h, z + d / 2 + s)) & ~on
        g.put("MossD", edge & (g.Y > h - hang * s) & (K.hash3(g.I[0], 1, g.I[2], 3) < .5))
    if h > 12:
        line = x + s * (np.round(np.sin(g.Y / 3.1 + x) * w / 5 / s) - .5)
        seam(g, on & (g.Y > 2) & (g.Y < h - 2 * s), np.abs(g.X - line) / s, d / 2 - np.abs(g.Z - z), int(h))


@T.model
def ThunderSpire():
    """half of the cliff, 46 x 38: ten plates with studs, under their joints the light that runs through the rock (GlowSeam), columns with cracks of light at the rim. The film
    stands two of them against each other; he walks down the middle, where all is level"""
    s = 1.25
    m = F.Set("ThunderSpire", studs=2.5, grow=1.5)
    g = m.cubes(s, (-30, -30, -20), (30, 26, 21.25))
    g.I = [np.floor(v / s).astype(int) for v in (g.X, g.Y, g.Z)]
    seeds = [(-3, -4), (8, -11), (-14, -9), (13, 4), (1, 8), (-12, 5), (22, -5), (-3, -15), (7, 17), (-7, 17), (-22, 13), (20, 15)]
    x, z, plate, crack, high = ground(g, seeds, 9)
    rim = 23 + 1.5 * np.round(np.sin(z / 5) + .5 * np.sin(z / 2.3))
    high = np.where(np.abs(x) > rim, -99, high)
    key = np.array(("Basalt", "BasaltL", "Basalt", "StormD"), object)[plate % 4]
    F.land(g, np.where(crack & (high > -50), -2 * s, high), key)
    g.put("GlowSeam", (crack & (high > -50))[:, None, :] & (np.abs(g.Y + 2.5 * s) < s / 2))
    for q in ((-23.75, 7.5, 5, 5, 20, "BasaltL"), (-26.25, 1.25, 5, 5, 10, "Basalt"), (-26.25, 13.75, 5, 5, 12.5, "BasaltD"), (-25, -8.75, 5, 5, 6.25, "BasaltL"),
              (25, 3.75, 5, 5, 13.75, "Basalt"), (26.25, -2.5, 5, 5, 7.5, "BasaltL"), (26.25, -11.25, 5, 5, 5, "Basalt")):
        column(g, *q)
    return m


@T.model
def ThunderRod():
    """one pillar of the tower, 150 long: 0, 0, 0 = the top of its head, a copper spike of 5 stands on it, where the lightning sits; a bar goes through it along x with an
    insulator on each end. It grows wider in steps, a ledge with moss and a ring of light (GlowRing) at each, and light runs in a seam down its front and back"""
    s = 1.0
    m = F.Set("ThunderRod", grow=1.3)
    g = m.cubes(s, (-14, -150, -9), (14, 5, 9))
    g.I = [np.floor(v / s).astype(int) for v in (g.X, g.Y, g.Z)]
    x, y, z = np.abs(g.X), g.Y, np.abs(g.Z)
    sq = lambda r: (np.maximum(x, z) < r) & (x + z < 1.7 * r)              # noqa: E731
    g.put("Copper", (y > 0) & (y < 4) & sq(1.2))
    g.put("GlowCore", (y > 3) & sq(1.2))
    g.put("Copper", (y > -1) & (y < 0) & sq(2.2))
    g.put("Storm", (y > -5) & (y < -1) & sq(3) | (y > -4) & (y < -1) & sq(4))
    g.put("BasaltD", (y > -3) & (y < -2) & sq(4))
    g.put("GlowRing", (y < -5) & (y > -6) & sq(3))
    for i in range(4):
        g.put("Copper", (y < -6 - 2 * i) & (y > -7 - 2 * i) & sq(4))
        g.put("BasaltD", (y < -7 - 2 * i) & (y > -8 - 2 * i) & sq(3))
    lo = -14
    for i, h in enumerate((26, 32, 36, 42)):
        r = 3 + i
        on = (y < lo) & (y > lo - h) & sq(r)
        F.blocks(g, on, ("Basalt", "BasaltL", "Basalt"), 6, i)
        line = np.round(1.2 * np.sin(g.Y / 3.3 + i))
        seam(g, on & (y < lo - 4) & (y > lo - h + 3), np.abs(g.X - line), r - z, i)
        lo -= h
        g.put("StormD", (y < lo + 2) & (y > lo) & sq(r + 2))
        g.put("Moss", (y < lo + 3) & (y > lo + 2) & sq(r + 2) & ~on)
        g.put("GlowRing", (y < lo) & (y > lo - 1) & sq(r + 1))
        lo -= 1
    g.put("StormD", (x < 14) & (np.abs(y + 17) < 1.1) & (z < 1.1))         # the bar with its copper ends, and its struts in steps
    g.put("Copper", (x > 13) & (np.abs(y + 17) < 1.1) & (z < 1.1))
    g.put("BasaltD", (x > 2) & (x < 10) & (np.abs(y + 28 - x) < 1.1) & (z < 1.1))
    for way in (-1, 1):                                                    # an insulator: a copper cap, three plates that get smaller, light between them, a copper tip
        c = m.cubes(.5, (way * 12 - 3, -27, -3), (way * 12 + 3, -18, 3))
        a, b = np.abs(c.X - way * 12), np.abs(c.Z)
        for key, top, foot, r in (("Copper", -18, -19, 2), ("StormD", -19, -19.5, 1.5), ("BasaltL", -19.5, -20.5, 3), ("BasaltD", -20.5, -21, 2.5), ("GlowCore", -21, -22, 1.5), ("BasaltL", -22, -23, 2.5),
                                  ("BasaltD", -23, -23.5, 2), ("GlowCore", -23.5, -24.5, 1), ("BasaltL", -24.5, -25.5, 2), ("Copper", -25.5, -26, 1.5), ("Copper", -26, -27, .5)):
            c.put(key, (c.Y < top) & (c.Y > foot) & (np.maximum(a, b) < r) & (a + b < 1.6 * r + .3))
    return m


@T.model
def ThunderSpear():
    """the bolt he catches: 0, 0, 0 = where he holds it, its point down"""
    m = T.Set("ThunderSpear", grow=1)
    bolt(m, [(1.5, 8.4, 0), (-1.0, 3.0, 0), (1.3, 4.3, 0), (-1.2, -2.9, 0), (1.2, -1.6, 0), (0, -8.8, 0)], 1.35, thin=.72)
    bolt(m, [(-1.0, 3.0, 0), (-2.6, 1.2, 0), (-1.9, 1.2, 0), (-3.1, -.8, 0)], .55, thin=.6, seed=3)
    bolt(m, [(1.2, -1.6, 0), (2.5, -3.2, 0), (2.0, -3.2, 0), (2.9, -5.0, 0)], .5, thin=.6, seed=4)
    return m


# the blades of the Thunderbolt Wings (tools/art/motif_wings.py): root, tip, and where the light in them turns
BLADES = [((3.6, 3.4), (8.9, 7.0)), ((3.6, 3.05), (9.3, 4.7)), ((3.3, 2.65), (8.7, 2.4)), ((3.0, 2.3), (7.3, .2)), ((2.7, 2.0), (5.5, -1.5)), ((1.9, 1.62), (3.84, -1.82)), ((2.2, -1.35), (6.2, -1.7)), ((2.0, -1.65), (5.3, -3.6)), ((1.75, -1.85), (3.4, -4.5))]


@T.model
def ThunderSkyWing():
    """his right wing written into the sky by lightning, 330 studs long; 0, 0, 0 = his shoulder. Bolt1 .. 3 and GlowCore1 .. 3 = the arm, the great
    blades, the lower ones: they strike one after the other"""
    m, k = T.Set("ThunderSkyWing", grow=1), 35.0
    bolt(m, [(x * k, y * k, 0) for x, y in ((.35, -.2), (1.7, 2.1), (2.1, 1.5), (3.5, 3.9), (4.0, 3.3), (8.9, 7.4))], 24, "1", thin=.45)
    for i in (1, 2, 3, 4, 5, 7):
        a, b = np.array(BLADES[i][0]), np.array(BLADES[i][1])
        d = b - a
        n = np.array((-d[1], d[0])) / np.linalg.norm(d) * (1 if i % 2 else -1)
        bolt(m, [(x * k, y * k, 0) for x, y in (a, a + d * .52 + n * .3, a + d * .44 - n * .24, b)], 18 if i < 4 else 14, "2" if i < 4 else "3", thin=.4, seed=i)
    return m


@T.model
def ThunderSea():
    """a piece of the storm sea, 624 x 624: steep crooked waves out of large cubes, torn white where they are highest"""
    s = 26
    m = F.Set("ThunderSea", grow=1.2, reach=60)
    F.tone("Brine", (40, 74, 158))
    F.tone("BrineD", (26, 44, 112))
    F.tone("Spray", (190, 214, 246))
    g = m.cubes(s, (-312, -52, -312), (312, 78, 312))
    x, z = g.X[:, 0, :], g.Z[:, 0, :]
    turn = lambda a, k: np.sin(math.tau * a * k / 624)                     # noqa: E731    it goes on in the next piece without a seam
    h = 22 * turn(x + 90 * turn(z, 1), 3) * turn(z + 60 * turn(x, 2), 4) + 14 * turn(x + z, 5) + 10 * turn(z - 2 * x, 2)
    F.land(g, h, np.where(h > 22, "Spray", np.where(h > 0, "Brine", "BrineD")).astype(object))
    return m


if __name__ == "__main__":
    T.run("Thunder")
