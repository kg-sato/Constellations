"""reveal_sets: the set pieces of the pet reveal's shared part and of its first six worlds, Common to Mythic
(docs/FILM_PLAN.md, 2026-12-21; the films are src/client/Pets/RevealFilm.luau and RevealWorlds/<Rarity>.luau). The seven
rarest worlds and the plain itself ("Stage") are in reveal_worlds.py. Headless Blender.

  "<blender.exe>" -b --factory-startup -P tools/art/reveal_sets.py -- [World ...] [sheet]      (no names = all)

Worlds: Shared (cloud banks, cloud sea, giant columns, cloud lumps, grass, one feather), Uncommon, Rare, Epic, Legendary, Mythic,
Floors (the ground of every tier) and Storm (the wall and the roof of cloud round the slow ramp).
Each writes assets/models/RevealWorlds/<World>.glb + .json; "sheet" also renders qa/reveal_worlds/<World>.png.
Pieces with near-white colours are tinted in the game through Part.Color. Written in Roblox space (tools/art/worldkit.py)."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import studlib as S  # noqa: E402
import worldkit as K  # noqa: E402
from worldkit import Grid, noise2, piece  # noqa: E402

QA = os.path.join(K.ROOT, "qa", "reveal_worlds")
REG = {}
BACK, UNDER = (2, -1), (1, -1)          # face directions a camera never sees on a wall and on something that lies down


def world(fn):
    REG[fn.__name__] = fn
    return fn


def ramp(*c):
    return [S.clampc(x, hi=255) for x in c]


TINT = ramp((150, 156, 184), (198, 204, 224), (238, 241, 249), (255, 255, 255))
TINT2 = ramp((128, 134, 164), (172, 178, 202), (212, 217, 232), (236, 240, 250))
MARBLE = {"m": ramp((158, 152, 160), (204, 198, 196), (240, 234, 224), (255, 251, 242)),
          "d": ramp((132, 126, 138), (176, 169, 170), (212, 204, 196), (232, 226, 216)),
          "g": ramp((160, 96, 24), (208, 142, 36), (250, 194, 66), (255, 228, 128))}


STONE = [ramp((112, 116, 150), (142, 146, 174), (176, 180, 200), (206, 210, 224)), ramp((98, 102, 136), (126, 130, 160), (156, 160, 184), (184, 188, 206)), ramp((126, 130, 158), (160, 164, 186), (196, 200, 214), (226, 230, 240))]


def lump(g, balls, key="c"):
    for c, r in balls:
        g.add(g.ell(c, r), key)
    return g


# ------------------------------------------------------------------------------------------------ Shared

def bank(seed, heads):
    """a storm tower wall, 300 wide: three heads of stacked puffs on a row of fat ones; its front is +Z"""
    rng = np.random.default_rng(seed)
    g = Grid(16, (-176, -48, -88), (176, 320, 72), {"c": TINT, "b": TINT2})  # nine and more stand in one picture, 300 studs away
    for x0, top, r0 in heads:
        y = 0.0
        while y < top - r0 * 0.4:
            r = r0 * (1 - 0.34 * y / top) * rng.uniform(0.86, 1.1)
            g.add(g.ell((x0 + rng.uniform(-20, 20), y, rng.uniform(-26, 2)), (r * 1.15, r * 0.82, r * 0.78)), "c")
            y += r * 0.7
    for x in np.arange(-138, 139, 46):
        g.add(g.ell((x + rng.uniform(-9, 9), -6, rng.uniform(0, 14)), (rng.uniform(34, 46), rng.uniform(30, 52), 40)), "c")
    n = noise2(g.g.shape, 5, seed + 40)
    g.paint((g.Y < 40 + 70 * n) & (n > 0.35), "b")
    return g.mesh(skip=(BACK, UNDER))


def column(g, h, broken=0.0, seed=0):
    """a giant Doric column, 28 wide at the foot: plinth, fluted shaft, gold neck, capital; broken = the height its top snapped at"""
    r, th = np.hypot(g.X, g.Z), np.arctan2(g.Z, g.X)
    t = np.clip(g.Y / h, 0, 1)
    top = h - 18
    if broken:
        top = broken + 9 * np.sin(th * 2 + seed) + 5 * np.sin(th * 5 + seed * 2) + 0.7 * g.X
    g.add(g.box((-14, 0, -14), (14, 6, 14)), "d")
    g.add((r < 13) & (g.Y > 6) & (g.Y < 11), "m")
    shaft = (r < 11 - 1.6 * t) & (g.Y > 11) & (g.Y < top)
    g.add(shaft, "m")
    g.cut(shaft & (r > 8.8 - 1.6 * t) & (np.cos(12 * th) > 0.3) & (g.Y > 16) & (g.Y < (h - 30 if not broken else 999)))
    if not broken:
        g.add((r < 11) & (g.Y > h - 30) & (g.Y < h - 24), "g")
        g.add((r < 9 + (g.Y - h + 24) * 0.42) & (g.Y >= h - 20) & (g.Y < h - 8), "m")
        g.add(g.box((-15, h - 8, -15), (15, h, 15)), "d")
        g.add((np.abs(np.abs(g.X) - 13) < 4) & (np.abs(np.abs(g.Z) - 13) < 4) & (g.Y > h - 18) & (g.Y < h - 6), "g")
    return g


@world
def Shared():
    piece("Shared", "BankA", bank(3, ((-92, 214, 62), (4, 300, 76), (98, 236, 58))), pivot=(0, 0, 0))
    piece("Shared", "BankB", bank(8, ((-104, 262, 60), (-10, 190, 66), (86, 288, 72))), pivot=(0, 0, 0))

    # the cloud sea round the plain: one mesh, a hole where the plain stands
    c = 36
    g = Grid(c, (-1008, -108, -1008), (1008, 72, 1008), {"c": TINT, "b": TINT2})
    rng = np.random.default_rng(5)
    X, Z = np.meshgrid((np.arange(56) + 0.5) * c - 1008, (np.arange(56) + 0.5) * c - 1008, indexing="ij")
    H = np.full(X.shape, -40.0)
    for _ in range(120):
        a, d = rng.uniform(0, math.tau), rng.uniform(300, 990)
        R, hh = rng.uniform(90, 190), rng.uniform(40, 100)
        q = 1 - ((X - d * math.cos(a)) ** 2 + (Z - d * math.sin(a)) ** 2) / R ** 2
        H = np.maximum(H, -40 + hh * np.sqrt(np.clip(q, 0, 1)))
    H = np.floor(H / c) * c
    r = np.hypot(X, Z)
    H = H[:, None, :]
    g.add((g.Y < H) & (g.Y > H - 58) & ((r > 316) & (r < 1000))[:, None, :], "c")
    g.paint(g.Y < -40, "b")
    piece("Shared", "Sea", g.mesh(skip=(UNDER,)), pivot=(0, 0, 0))

    g = column(Grid(2, (-16, 0, -16), (16, 150, 16), MARBLE), 150)
    piece("Shared", "Column", g.mesh(skip=(UNDER,)), pivot=(0, 0, 0))
    g = column(Grid(2, (-16, 0, -16), (16, 110, 16), MARBLE), 150, broken=82, seed=1.3)
    piece("Shared", "ColumnBroken", g.mesh(skip=(UNDER,)), pivot=(0, 0, 0))
    # a fallen piece of shaft, lying along X, snapped at both ends
    g = Grid(2, (-34, -11, -11), (34, 11, 11), MARBLE)
    r, th = np.hypot(g.Y, g.Z), np.arctan2(g.Z, g.Y)
    end = 27 + 5 * np.sin(th * 2 + 1) + 3 * np.sin(th * 5)
    g.add((r < 10.4) & (g.X > -end) & (g.X < 30 + 3 * np.sin(th * 3)), "m")
    g.cut((r > 8.2) & (np.cos(12 * th) > 0.3))
    g.paint(np.abs(np.abs(g.X) - 22) < 2, "d")
    piece("Shared", "Drum", g)

    # the crater round the fallen cloud, 32 across: a low broken rim, chips and tilted marble slabs; nothing on the camera's
    # side (+Z), where the close shots stand on the ground
    pal = dict(MARBLE, a=STONE[0], b=STONE[1], c=STONE[2])
    g = Grid(0.7, (-17.5, -1.4, -17.5), (17.5, 4.9, 17.5), pal)
    r, th = np.hypot(g.X, g.Z), np.arctan2(g.Z, g.X)
    low = np.clip((0.12 - np.sin(th)) / 0.4, 0, 1)
    h = 2.3 * np.exp(-((r - 11.5) / 2.2) ** 2) * (0.72 + 0.4 * np.sin(th * 3 + 1) + 0.28 * np.sin(th * 7)) * low
    g.add((g.Y < h) & (g.Y > -1.4) & (r > 8) & (r < 16.4) & (h > 0.25), "a")
    g.speckle("a", "b", 0.45, 3, 4)
    rng = np.random.default_rng(14)
    for i in range(17):
        a, d, q = rng.uniform(0, math.tau), rng.uniform(9, 16), rng.uniform(0.7, 1.7)
        m = g.ell((d * math.cos(a), q * 0.4, d * math.sin(a)), (q * 1.2, q, q))
        n = rng.normal(size=3)
        n /= np.linalg.norm(n)
        if math.sin(a) > 0.05:
            continue
        g.add(m & ((g.X - d * math.cos(a)) * n[0] + (g.Y - q * 0.4) * n[1] + (g.Z - d * math.sin(a)) * n[2] < q * 0.5), "c" if i % 3 else "b")
    for a, d, tilt in ((3.25, 12.6, 26), (3.75, 13.4, -18), (4.5, 12.4, 30), (5.4, 13, -24), (6.1, 13.2, 20)):
        ca, sa, ct, st = math.cos(a), math.sin(a), math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
        u = (g.X - d * ca) * ca + (g.Z - d * sa) * sa
        w = -(g.X - d * ca) * sa + (g.Z - d * sa) * ca
        v = g.Y - 1.0 * abs(st) - 0.3
        g.add((np.abs(u * ct + v * st) < 2.2) & (np.abs(-u * st + v * ct) < 0.55) & (np.abs(w) < 2.9), "m")
    piece("Shared", "Crater", g.mesh(skip=(UNDER,)), pivot=(0, 0, 0))

    # cloud lumps: storm debris, spray, trails, the parting sea
    for name, seed in (("PuffA", 1), ("PuffB", 6)):
        rng = np.random.default_rng(seed)
        g = Grid(2, (-16, -12, -14), (16, 14, 14), {"c": TINT, "b": TINT2})
        lump(g, [((0, 0, 0), (9.4, 8, 8))] + [((rng.uniform(-8, 8), rng.uniform(-4, 5), rng.uniform(-6, 6)), rng.uniform(4.4, 6.6)) for _ in range(6)])
        g.paint(g.Y < -3, "b")
        piece("Shared", name, g)

    # a tuft of grass with a flower or two: near white, tinted in the game
    for name, seed, n in (("Tuft", 2, 9), ("Bloom", 5, 4)):
        rng = np.random.default_rng(seed)
        g = Grid(0.4, (-3.2, 0, -3.2), (3.2, 5.2, 3.2), {"a": TINT, "b": TINT2, "f": ramp((206, 206, 214), (232, 232, 240), (252, 252, 255), (255, 255, 255)), "y": ramp((214, 140, 40), (240, 176, 60), (255, 214, 96), (255, 236, 150))})
        for i in range(n):
            a, d, h = rng.uniform(0, math.tau), rng.uniform(0.2, 2.0), rng.uniform(1.2, 3.6)
            x, z = d * math.cos(a), d * math.sin(a)
            bend = 0.32 + 0.1 * rng.random()
            for lo, hi, k in ((0, h * 0.6, 0), (h * 0.6, h, 1)):
                cx, cz = x + k * bend * math.cos(a), z + k * bend * math.sin(a)
                g.add((np.abs(g.X - cx) < 0.21) & (np.abs(g.Z - cz) < 0.21) & (g.Y >= lo) & (g.Y < hi), "a" if i % 3 else "b")
        if name == "Bloom":
            for x, z, h in ((0.6, 0.8, 4.0), (-1.4, 0.2, 3.0), (0.8, -1.4, 3.4)):
                g.add((np.abs(g.X - x) < 0.21) & (np.abs(g.Z - z) < 0.21) & (g.Y < h), "b")
                g.add((np.abs(g.X - x) + np.abs(g.Z - z) < 1.1) & (np.abs(g.Y - h) < 0.21), "f")
                g.add((np.abs(g.X - x) < 0.3) & (np.abs(g.Z - z) < 0.3) & (np.abs(g.Y - h - 0.4) < 0.21), "y")
        piece("Shared", name, g.mesh(skip=(UNDER,)), pivot=(0, 0, 0))

    # one white feather, 9 studs, curved, quill along Y
    g = Grid(0.35, (-1.9, -5, -1.2), (1.9, 5, 1.2), {"a": TINT, "b": TINT2, "q": ramp((190, 176, 150), (220, 206, 180), (244, 234, 212), (255, 248, 232))})
    t = np.clip((g.Y + 4.6) / 9.2, 0, 1)
    half = 1.6 * np.sqrt(np.clip(np.sin(np.pi * np.clip(t * 1.02, 0, 1) ** 0.75), 0, 1))
    zc = 0.9 * (t - 0.45) ** 2 * 2.2 - 0.3 + 0.18 * (g.X / 1.6) ** 2
    vane = (g.X > -half * 1.05) & (g.X < half * 0.78) & (t > 0.12) & (np.abs(g.Z - zc) < 0.2)
    for at, side in ((0.36, -1), (0.6, 1), (0.74, -1)):
        vane = vane & ~((np.abs(t - at - 0.05 * np.abs(g.X)) < 0.02) & (g.X * side > 0.3))
    g.add(vane, "a")
    g.paint((np.abs(g.X) > half * 0.62), "b")
    g.add((np.abs(g.X) < 0.18) & (t > 0) & (t < 0.94) & (np.abs(g.Z - zc - 0.2) < 0.2), "q")
    piece("Shared", "Feather", g)


# ------------------------------------------------------------------------------------------------ Uncommon: the leaf wind

@world
def Uncommon():
    def leaf(name, L, W, lobes, pal):
        """lies flat, its stem toward +Z, its tip toward -Z, cupped like a boat"""
        g = Grid(1, (-W - 1.4, -1, -L - 1), (W + 1.4, 5, L + 4), pal)
        t = np.clip((L - g.Z) / (2 * L), 0, 1)
        half = W * np.sin(np.pi * np.clip(t, 0, 1) ** 0.82) ** 0.8
        if lobes:
            half = half * (0.78 + 0.26 * np.cos(t * math.tau * lobes))
        q = np.abs(g.X) / np.maximum(half, 0.3)
        y0 = 1.7 * np.clip(np.abs(g.X) / W, 0, 1.2) ** 2 + 2.6 * np.abs(g.Z / L) ** 2.6
        on = (q < 1) & (np.abs(g.Z) < L) & (np.abs(g.Y - y0) < 0.75)
        g.add(on, "a")
        g.paint(g.X > 0, "b")
        g.paint((g.X > 0.5) & (g.X < 1.5) & (np.floor(g.Z) % 4 == 1) | (g.X > -1.5) & (g.X < -0.5) & (np.floor(g.Z) % 4 == 1), "v")
        g.paint(np.abs(g.X - 0.5) < 0.6, "v")
        g.add((np.abs(g.X - 0.5) < 0.6) & (g.Z >= L - 1) & (g.Z < L + 3.6) & (np.abs(g.Y - 2.4 - (g.Z - L) * 0.3) < 0.6), "s")
        piece("Uncommon", name, g, pivot=(0, 0, 0))
    GREEN = {"a": ramp((22, 96, 44), (46, 146, 56), (92, 204, 72), (150, 236, 96)), "b": ramp((18, 82, 44), (36, 126, 54), (68, 176, 64), (116, 214, 84)),
             "v": ramp((92, 150, 48), (142, 196, 72), (206, 240, 128), (236, 255, 170)), "s": ramp((70, 60, 30), (104, 92, 40), (146, 130, 58), (180, 164, 84))}
    GOLD = {"a": ramp((150, 74, 16), (208, 118, 26), (250, 176, 52), (255, 216, 104)), "b": ramp((128, 58, 18), (184, 94, 26), (228, 144, 44), (250, 186, 80)),
            "v": ramp((190, 120, 40), (232, 168, 70), (255, 224, 140), (255, 244, 190)), "s": ramp((70, 46, 26), (104, 70, 36), (146, 102, 52), (180, 134, 76))}
    leaf("Leaf", 6.6, 3.6, 0, GREEN)
    leaf("LeafGold", 5.8, 3.8, 3, GOLD)

    # a young tree that shoots up where the wind passes: 60 studs, a bent trunk, five leaf crowns
    g = Grid(3, (-27, 0, -27), (27, 66, 27), {"t": ramp((64, 40, 34), (98, 62, 44), (140, 92, 60), (172, 120, 80)), "a": GREEN["a"], "b": GREEN["b"], "h": ramp((70, 160, 60), (116, 206, 76), (172, 240, 104), (214, 255, 140))})
    g.add(g.cap((0, 0, 0), (3, 24, 1), 4.6, 3.2) | g.cap((3, 24, 1), (-3, 44, -1), 3.2, 2) | g.cap((2, 22, 1), (15, 34, 4), 2.2, 1.6) | g.cap((1, 28, 1), (-14, 38, -5), 2.0, 1.6), "t")
    g.add(g.ell((0, 1, 0), (8, 3, 8)), "t")
    for c, r in (((-3, 52, -1), (14, 11, 14)), ((15, 38, 4), (10, 8, 10)), ((-14, 42, -5), (11, 8.5, 11)), ((4, 44, 12), (9, 7, 9)), ((3, 42, -13), (9, 7, 9))):
        g.add(g.ell(c, r), "a", keep=True)
    g.speckle("a", "b", 0.4, 4, 3)
    g.paint((noise2(g.g.shape, 3, 9) > 0.7) & (g.Y > 38), "h", "a")
    piece("Uncommon", "Tree", g.mesh(skip=(UNDER,)), pivot=(0, 0, 0))

    # the same tree for the places right before the lens: its wood is three times finer, with bark, root toes, moss on one side,
    # shelf mushrooms and ivy
    g.cut(np.isin(g.g, [g._k("t")]))
    wood = Grid(1, (-20, 0, -12), (20, 46, 12), {"t": ramp((58, 40, 36), (92, 64, 48), (134, 94, 64), (166, 122, 84)), "k": ramp((40, 28, 30), (62, 44, 40), (88, 62, 50), (112, 80, 60)),
                                                "a": GREEN["a"], "h": ramp((56, 128, 52), (92, 170, 62), (136, 208, 84), (178, 232, 116)), "c": ramp((120, 176, 150), (168, 216, 184), (214, 246, 212), (240, 255, 236))}, ao=0)
    Y = wood.Y
    ax = np.where(Y < 24, 3 * Y / 24, 3 - 6 * (Y - 24) / 20)
    az = np.where(Y < 24, Y / 24, 1 - 2 * (Y - 24) / 20)
    r, th = np.hypot(wood.X - ax, wood.Z - az), np.arctan2(wood.Z - az, wood.X - ax)
    full = np.where(Y < 24, 4.7 - 1.4 * Y / 24, 3.3 - 1.2 * (Y - 24) / 20) + 4.2 * np.exp(-Y / 2.6) * (0.55 + 0.45 * np.cos(5 * th + 0.6))
    wood.add((r < full) & (Y < 44), "t")
    groove = (np.cos(6 * th + 0.9 * np.sin(Y * 0.17) + 1.4 * np.floor(Y / 11)) > 0.62) & (r > full - 1.25) & (Y > 1)
    wood.paint((r > full - 2.4) & (np.cos(6 * th + 0.9 * np.sin(Y * 0.17) + 1.4 * np.floor(Y / 11)) > 0.62), "k", "t")
    wood.cut(groove & (Y < 43))
    wood.add(wood.cap((2, 22, 1), (15, 34, 4), 2.2, 1.6) | wood.cap((1, 28, 1), (-14, 38, -5), 2.0, 1.6), "t", keep=True)
    wood.paint((noise2(wood.g.shape, 4, 21) > 0.5) & (np.cos(th - 2.2) > 0.1) & (Y < 21), "h", "t")
    for y, a, w in ((7, 0.5, 3), (10, 0.9, 2), (15, 3.6, 3), (19, 1.7, 2)):      # shelf mushrooms
        wood.add((np.hypot(wood.X - ax - 4.2 * math.cos(a), wood.Z - az - 4.2 * math.sin(a)) < w) & (np.abs(Y - y - 0.5) < 0.6), "c", keep=True)
    for y, a in ((13, -0.6), (25, 2.6), (31, 0.2)):                              # ivy
        wood.add(wood.ell((3.2 * math.cos(a) + 1.5, y, 3.2 * math.sin(a)), (2.4, 2.8, 2.4)), "a", keep=True)
    tree, trunk = g.mesh(), wood.mesh(skip=(UNDER,))
    piece("Uncommon", "TreeNear", tree.add(trunk.verts, trunk.faces, trunk.cols), pivot=(0, 0, 0))


# ------------------------------------------------------------------------------------------------ Rare: the sky-water

WATER = {"d": ramp((8, 42, 118), (14, 70, 164), (24, 104, 208), (52, 146, 236)), "a": ramp((14, 80, 176), (26, 118, 216), (48, 160, 250), (104, 200, 255)),
         "l": ramp((60, 150, 226), (104, 190, 246), (150, 222, 255), (196, 240, 255)), "w": ramp((150, 206, 240), (196, 230, 252), (236, 250, 255), (255, 255, 255))}


@world
def Rare():
    def wave(name, seed):
        """64 wide, 150 tall: a wall of water that leans over at the top; front +Z; its sides meet the next one's"""
        g = Grid(4, (-32, -8, -20), (32, 172, 44), WATER)
        t = np.clip(g.Y / 150, 0, 1)
        n = noise2((g.n[0], g.n[2]), 4, seed)[:, None, :]
        edge = noise2((g.n[0], 4), 3, seed + 3)[:, 1][:, None, None]
        front = 6 + 5 * np.sin(t * 7 + 0.6) + 30 * np.clip((t - 0.72) / 0.28, 0, 1) ** 2
        back = -14 + 16 * np.clip((t - 0.6) / 0.4, 0, 1) ** 1.5
        top = 134 + 22 * edge + np.clip(g.Z, 0, 40) * 0.1
        g.add((g.Z < front) & (g.Z > back) & (g.Y < top), "a")
        g.cut((g.Y < 118) & (g.Z > 24))
        streak = noise2((g.n[0], g.n[1]), 3, seed + 7)
        k = np.take(noise2((g.n[0], 3), 1, seed + 11)[:, 1:2], [0], 1)[:, :, None]
        s = (0.55 * k + 0.45 * streak[:, :, None])
        g.paint(s < 0.42, "d")
        g.paint(s > 0.62, "l")
        g.paint((g.Y > top - 14 - 10 * n), "w")
        g.paint((g.Y < 6 + 12 * edge), "w")
        # drips and spray that hang off the lip
        rng = np.random.default_rng(seed)
        for _ in range(7):
            x, y, z = rng.uniform(-28, 28), rng.uniform(98, 128), rng.uniform(22, 38)
            g.add(g.box((x - 2, y, z - 2), (x + 2, y + rng.uniform(6, 16), z + 2)), "w", keep=True)
        piece("Rare", name, g.mesh(skip=(BACK, UNDER)), pivot=(0, 0, 0))
    wave("WaveA", 4)
    wave("WaveB", 9)

    # a block of rain, 48 x 48 x 48: drops with a fat foot, 1 to 2 studs long
    g = K.Mesh()
    rng = np.random.default_rng(12)
    b = Grid(0.5, (-0.75, -2, -0.75), (0.75, 2, 0.75), {"l": WATER["l"], "w": WATER["w"]})
    b.add((np.abs(b.X) < 0.3) & (np.abs(b.Z) < 0.3), "l")
    b.add((np.abs(b.X) + np.abs(b.Z) < 0.8) & (b.Y < 0) & (b.Y > -1.6), "l")
    b.paint((b.X < -0.2) & (b.Y < -0.4), "w")
    m = b.mesh()
    for i in range(7):
        for j in range(7):
            x, z, y = (i + rng.uniform(0.1, 0.9)) * 48 / 7 - 24, (j + rng.uniform(0.1, 0.9)) * 48 / 7 - 24, rng.uniform(-23, 23)
            k = rng.uniform(0.28, 0.5)
            g.add([(x + vx * k, y + vy * k, z + vz * k) for vx, vy, vz in m.verts], m.faces, m.cols)
    piece("Rare", "Rain", g, kind="glow")

    # one drop for the lens, 1.6 studs
    g = Grid(0.2, (-0.8, -1, -0.8), (0.8, 1.4, 0.8), WATER)
    g.add(g.ell((0, -0.2, 0), (0.66, 0.7, 0.66)) | ((np.hypot(g.X, g.Z) < 0.5 * (1 - (g.Y - 0.2) / 1.1)) & (g.Y > 0.1)), "a")
    g.paint(g.Y < -0.4, "d")
    g.paint((g.X < -0.2) & (g.Z > 0.1) & (g.Y > -0.4) & (g.Y < 0.5), "w")
    piece("Rare", "Drop", g)

    # the pool the plain becomes: 132 across, rings running out, a foam rim
    g = Grid(4, (-72, -4, -72), (72, 0, 72), WATER)
    r, th = np.hypot(g.X, g.Z), np.arctan2(g.Z, g.X)
    rim = 62 + 4 * np.sin(th * 5) + 3 * np.sin(th * 9 + 1)
    g.add(r < rim, "a")
    g.paint(np.abs(r % 18 - 4) < 2.6, "l")
    g.paint(r > rim - 7, "w")
    piece("Rare", "Pool", g.mesh(skip=(UNDER,)), pivot=(0, 0, 0))

    # a splash crown, 40 across, 24 tall
    g = Grid(1.2, (-24, 0, -24), (24, 28.8, 24), WATER)
    r, th = np.hypot(g.X, g.Z), np.arctan2(g.Z, g.X)
    h = 8 + 11 * np.abs(np.cos(th * 5)) ** 2.4 + 3 * np.sin(th * 3)
    ring = 11 + 0.34 * g.Y
    g.add((np.abs(r - ring) < 1.9) & (g.Y < h), "a")
    g.paint(g.Y > h - 5, "w")
    g.paint((g.Y < h - 5) & (np.cos(th * 5) > 0.7), "l")
    rng = np.random.default_rng(3)
    for i in range(12):
        a = math.tau * i / 12 + rng.uniform(-0.2, 0.2)
        c = (rng.uniform(17, 21) * math.cos(a), rng.uniform(17, 26), rng.uniform(17, 21) * math.sin(a))
        g.add(g.box([v - 1.4 for v in c], [v + 1.4 for v in c]), "w", keep=True)
    piece("Rare", "Crown", g.mesh(skip=(UNDER,)), pivot=(0, 0, 0))


# ------------------------------------------------------------------------------------------------ Epic: the cyclone

@world
def Epic():
    pal = {"d": ramp((26, 14, 60), (44, 26, 96), (70, 42, 138), (98, 64, 178)), "a": ramp((58, 30, 118), (88, 48, 166), (126, 74, 214), (164, 110, 240)),
           "l": ramp((130, 82, 214), (166, 116, 240), (204, 160, 255), (230, 202, 255))}

    def band(name, seed, arms):
        """one storey of the funnel, 100 across, 44 high: torn ribbons that climb round it, so a turn is seen"""
        g = Grid(5, (-60, -30, -60), (60, 30, 60), pal)
        r, th = np.hypot(g.X, g.Z), (np.arctan2(g.Z, g.X) / math.tau) % 1
        R = 42 + g.Y * 0.2
        for i in range(arms):
            u = (th * 1.0 + i / arms) % 1                      # how far along this ribbon, 0 root to 1 tip
            yc = -17 + 34 * u
            thick = 10.5 * np.sin(np.pi * np.clip(u * 1.04, 0, 1)) ** 0.5
            wob = 2.6 * np.sin(u * 19 + seed + i)
            on = (np.abs(g.Y - yc - wob) < thick) & (np.abs(r - R - 2 * np.sin(u * 11 + i)) < 5 - 1.6 * u)
            g.add(on, "a")
            g.paint(on & (g.Y - yc - wob < -thick * 0.35), "d")
            g.paint(on & (g.Y - yc - wob > thick * 0.55), "l")
        n = noise2(g.g.shape, 3, seed)
        g.cut(n < 0.09)
        piece("Epic", name, g, pivot=(0, 0, 0))
    band("BandA", 2, 3)
    band("BandB", 7, 2)

    # a bolt of the storm, 150 tall, forked: Neon
    g = Grid(3, (-40, 0, -4), (40, 150, 4), {"b": ramp((150, 90, 255), (190, 140, 255), (228, 200, 255), (255, 246, 255))})
    pts = [(6, 150), (-10, 122), (4, 112), (-14, 78), (2, 70), (-12, 34), (0, 0)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        g.add(g.cap((x0, y0, 0), (x1, y1, 0), 2.8, 2.4), "b")
    for a, bb, c in (((-14, 78), (-30, 52), (-26, 30)), ((-10, 122), (22, 98), (16, 74)), ((-12, 34), (18, 18), (14, 4))):
        g.add(g.cap((*a, 0), (*bb, 0), 2, 1.6) | g.cap((*bb, 0), (*c, 0), 1.6, 1.2), "b")
    piece("Epic", "Bolt", g, pivot=(0, 0, 0), kind="glow")


# ------------------------------------------------------------------------------------------------ Legendary: Olympus gold

@world
def Legendary():
    # a temple column 260 studs tall: marble, gold rings, a capital with two pairs of little wings
    g = Grid(3, (-30, 0, -30), (30, 264, 30), MARBLE)
    r, th = np.hypot(g.X, g.Z), np.arctan2(g.Z, g.X)
    g.add(g.box((-24, 0, -24), (24, 9, 24)), "d")
    g.add((r < 21) & (g.Y > 9) & (g.Y < 18), "m")
    g.add((r < 19) & (g.Y > 18) & (g.Y < 24), "g")
    shaft = (r < 17 - 2.4 * np.clip(g.Y / 264, 0, 1)) & (g.Y > 24) & (g.Y < 222)
    g.add(shaft, "m")
    g.cut(shaft & (r > 13.4 - 2.4 * np.clip(g.Y / 264, 0, 1)) & (np.cos(10 * th) > 0.35) & (g.Y > 30) & (g.Y < 210))
    g.add((r < 18) & (((g.Y > 216) & (g.Y < 225)) | ((g.Y > 114) & (g.Y < 120))), "g")
    g.add((r < 13 + (g.Y - 222) * 0.32) & (g.Y >= 222) & (g.Y < 246), "m")
    g.add(g.box((-27, 246, -27), (27, 255, 27)), "d")
    g.add(g.box((-24, 255, -24), (24, 261, 24)), "g")
    for i in range(3):                                                   # wing feathers fan out at the capital's front
        y, w = 228 + 6 * i, 14 + 5 * i
        for zz in (1, -1):
            g.add((np.abs(g.X) < w) & (np.abs(g.X) > 5) & (np.abs(g.Y - y) < 3.1) & (np.abs(g.Z - zz * 19) < 2.6), "g")
    piece("Legendary", "Pillar", g.mesh(skip=(UNDER,)), pivot=(0, 0, 0))

    # one step of the stair: 76 wide, 6 high, 18 deep. A bright runner with a winged sun climbs the middle between two gold
    # borders; beside it a gold edge over a row of teeth; three gold feathers stand at each end, so the ends make a railing of wings
    g = Grid(1, (-42, -6, -10), (42, 12, 11), MARBLE, ao=0)
    x = np.abs(g.X)
    g.add(g.box((-38, -6, -9), (38, 0, 8)), "m")
    g.add(g.box((-38, -1, 5), (38, 0, 10)), "g")
    g.paint(g.box((-38, -4, 7), (38, -1, 8)), "d")
    g.add((x > 14) & (x < 37) & (np.mod(x, 4) < 2) & (g.Y > -3) & (g.Y < -1) & (g.Z > 8) & (g.Z < 9), "g")
    g.paint((x > 17) & (x < 31) & (g.Y > -1) & (g.Y < 0) & (g.Z > -7) & (g.Z < 3), "d")
    g.paint((x < 12) & (g.Y > -4), "m")
    g.add((x > 12) & (x < 14) & (g.Y < 1) & (g.Z > -9) & (g.Z < 10), "g")
    sun = (x < 2) & (g.Y > -5) & (g.Y < -1) | (x > 2) & (((x < 9) & (g.Y > -2) & (g.Y < -1)) | ((x < 7) & (g.Y > -3) & (g.Y < -2)) | ((x < 5) & (g.Y > -4) & (g.Y < -3)))
    g.add(sun & (g.Z > 8) & (g.Z < 9), "g")
    g.add((x > 32) & (x < 40) & (g.Y > 0) & (g.Y < 2) & (np.abs(g.Z) < 3), "d")
    for i in range(3):
        g.add((x > 33 + 2 * i) & (x < 35 + 2 * i) & (g.Y > 2) & (g.Y < 5 + 3 * i) & (g.Z > -1) & (g.Z < 2 - 0.5 * i), "g")
    piece("Legendary", "Step", g.mesh(skip=(BACK,)), pivot=(0, 0, 0))

    # the temple at the top of the stair, 330 wide, 280 tall: six columns, a pediment with a winged sun, an open middle
    g = Grid(6, (-174, 0, -48), (174, 288, 42), MARBLE)
    g.add(g.box((-168, 0, -42), (168, 12, 36)), "d")
    g.add(g.box((-156, 12, -36), (156, 24, 30)), "m")
    for x in (-138, -96, -54, 54, 96, 138):
        rr = np.hypot(g.X - x, g.Z - 6)
        g.add((rr < 14) & (g.Y > 24) & (g.Y < 174), "m")
        g.add((rr < 17) & (((g.Y > 24) & (g.Y < 33)) | ((g.Y > 162) & (g.Y < 174))), "g")
    g.add(g.box((-160, 24, -42), (-54, 174, -30)) | g.box((54, 24, -42), (160, 174, -30)), "d")
    g.add(g.box((-162, 174, -36), (162, 198, 30)), "m")
    g.add(g.box((-168, 192, -42), (168, 201, 36)), "g")
    g.add((np.abs(g.X) < (282 - g.Y) * 2.0) & (g.Y >= 201) & (g.Y < 280) & (g.Z > -36) & (g.Z < 18), "m")
    g.add((np.abs(np.abs(g.X) - (282 - g.Y) * 2.0) < 11) & (g.Y >= 201) & (g.Y < 284) & (g.Z > -36) & (g.Z < 30), "g")
    g.add((np.hypot(g.X, g.Y - 232) < 21) & (g.Z > 12) & (g.Z < 30), "g")
    for i, w in enumerate((42, 60, 78, 66)):                             # its wings: four feathers a side, the third the longest
        y = 219 + 9 * i
        g.add((np.abs(g.X) < w - np.abs(g.Y - y)) & (np.abs(g.X) > 24) & (g.Y > y - 3) & (g.Y < y + 3.1) & (g.Z > 12) & (g.Z < 26), "g")
    piece("Legendary", "Temple", g.mesh(skip=(UNDER, BACK)), pivot=(0, 0, 0))


# ------------------------------------------------------------------------------------------------ Mythic: the eclipse

FIRE = {"w": ramp((255, 210, 120), (255, 232, 160), (255, 246, 206), (255, 255, 240)), "y": ramp((255, 150, 20), (255, 178, 40), (255, 206, 72), (255, 226, 120)),
        "o": ramp((226, 74, 8), (248, 98, 14), (255, 128, 28), (255, 158, 62)), "r": ramp((150, 14, 22), (190, 24, 30), (226, 42, 44), (246, 78, 66)),
        "k": ramp((52, 4, 18), (78, 8, 26), (108, 14, 34), (140, 24, 44))}


@world
def Mythic():
    # the moon: a dome 300 across facing +Z, grey stone with pale crater rims and a sunlit edge. The game shows it unlit, so all of
    # that is colour alone, and tints it black as it covers the sun (black from the start it was a hole in the day's sky)
    g = Grid(8, (-160, -160, -32), (160, 160, 48), {"k": ramp((84, 78, 106), (100, 94, 124), (116, 110, 140), (132, 126, 156)), "c": ramp((132, 126, 152), (152, 146, 172), (172, 166, 190), (190, 184, 206)),
                                                   "f": ramp((54, 48, 74), (66, 60, 88), (78, 72, 100), (90, 84, 112)), "r": ramp((168, 160, 180), (190, 182, 200), (212, 204, 218), (230, 224, 234))}, flat=True)
    r = np.hypot(g.X, g.Y)
    g.add((r < 150) & (g.Z < 44 * np.sqrt(np.clip(1 - (r / 150) ** 2, 0, 1))) & (g.Z > -24), "k")
    for x, y, R in ((-50, 42, 42), (48, 66, 27), (34, -36, 36), (-72, -50, 24), (92, 4, 20), (-6, 108, 18), (-20, -104, 26), (-112, 8, 17), (6, 14, 15), (76, -88, 17)):
        d = np.hypot(g.X - x, g.Y - y)
        g.paint(d < R, "c")
        g.paint(np.hypot(g.X - x - 3, g.Y - y + 3) < R - 8, "f")
        if R > 30:
            g.paint(d < 9, "c")
    g.paint(r > 141, "r")
    piece("Mythic", "Moon", g.mesh(skip=(BACK,)), pivot=(0, 0, 0))

    def corona(name, s, r0, flames, lick, cols, seed, swirl):
        """a ring of flame tongues that lean one way: turned slowly against its twin it burns"""
        R = r0 + lick + 2 * s
        g = Grid(s, (-R, -R, -s), (R, R, s), FIRE)
        r, th = np.hypot(g.X, g.Y), np.arctan2(g.Y, g.X)
        rng = np.random.default_rng(seed)
        ph, am = rng.uniform(0, math.tau, 4), rng.uniform(0.7, 1.3, 4)
        a = th + swirl * np.clip((r - r0) / lick, 0, 1.2) ** 1.3
        long = 0.55 + 0.25 * np.sin(a * 3 + ph[0]) + 0.2 * np.sin(a * 7 + ph[1])
        tongue = np.abs(np.cos(a * flames / 2 + 0.5 * np.sin(a * 4 + ph[2]))) ** 1.5
        out = r0 + lick * (0.16 + 0.84 * tongue * np.clip(long, 0.2, 1.1) * am[3] ** 0.2)
        g.add((r > r0 - 1.5 * s) & (r < out), cols[0])
        u = (r - r0) / np.maximum(out - r0, s)
        for i, c in enumerate(cols[1:]):
            g.paint(u > (0.22, 0.5, 0.78)[i], c)
        piece("Mythic", name, g.mesh(skip=(BACK,)), pivot=(0, 0, 0), kind="glow")
    corona("CoronaIn", 8, 146, 26, 74, ("w", "y", "o"), 4, 0.35)
    corona("CoronaOut", 12, 150, 17, 190, ("y", "o", "r", "k"), 9, -0.55)

    # the feathers of the fire wings, root at the origin, lying along +Y; Neon: white-gold at the root, dark red at the split tip
    for name, L, W in (("PlumeLong", 120, 26), ("PlumeMid", 84, 24), ("PlumeShort", 50, 20)):
        s = 4 if L > 60 else 3
        g = Grid(s, (-W, 0, -s), (W, L + s, s * 2), FIRE)
        t = np.clip(g.Y / L, 0, 1)
        half = W / 2 * np.minimum(1, (t / 0.18 + 0.12) ** 0.6) * np.sqrt(np.clip(1 - np.clip((t - 0.66) / 0.36, 0, 1) ** 2, 0, 1))
        bend = 5 * t * t * W / 26
        x = g.X - bend
        on = (np.abs(x) < half + 0.5) & (np.abs(g.Z) < s)
        lick = 0.05 * np.sin(g.X * 1.7)                                       # flames eat into both edges
        for at, side, w in ((0.44, -1, 0.05), (0.58, 1, 0.05), (0.72, -1, 0.055), (0.84, 1, 0.05)):
            on = on & ~((np.abs(t - at - 0.13 * np.abs(x) / W + lick) < w * (0.4 + np.abs(x) / W)) & (x * side > W * 0.1))
        g.add(on, "o")
        g.paint((t + 0.35 * np.abs(x) / (W / 2)) < 0.42, "y")
        g.paint((t + 0.3 * np.abs(x) / (W / 2)) > 0.92, "r")
        g.paint((t + 0.22 * np.abs(x) / (W / 2)) > 1.04, "k")
        g.add((np.abs(x) < s * 0.55) & (t < 0.8) & (np.abs(g.Z - s) < s * 0.6), "w")
        piece("Mythic", name, g, pivot=(0, 0, 0), kind="glow")

    # the ground splits: cracks that run out from the middle, 300 across, hair-thin at the pet's feet and wide far out; Neon.
    # Two pieces: the near ones (out to 36) in small cubes, the far ones in large
    rng = np.random.default_rng(21)
    segs = []

    def run(x, z, a, left, depth):
        while left > 0:
            d = rng.uniform(6, 15)
            a2 = a + rng.uniform(-0.6, 0.6)
            x1, z1 = x + d * math.cos(a2), z + d * math.sin(a2)
            if math.hypot(x1, z1) > 148:
                return
            segs.append((x, z, x1, z1))
            if depth and rng.random() < 0.4:
                run(x1, z1, a2 + rng.choice([-1, 1]) * rng.uniform(0.5, 1.0), left * 0.45, depth - 1)
            x, z, left = x1, z1, left - d
    for i in range(9):
        a = math.tau * i / 9 + rng.uniform(-0.2, 0.2)
        run(7 * math.cos(a), 7 * math.sin(a), a, rng.uniform(90, 150), 2)
    for name, cell, near, far in (("CracksIn", 0.9, 7, 36), ("Cracks", 3, 36, 153)):
        g = Grid(cell, (-min(far, 153), -cell, -min(far, 153)), (min(far, 153), 0, min(far, 153)), FIRE)
        X, Z = g.X[:, 0, :], g.Z[:, 0, :]
        r = np.hypot(X, Z)
        w = np.clip(0.24 + 0.045 * r, cell * 0.6, 3.4)
        dist = np.full(X.shape, 1e9)
        for x, z, x1, z1 in segs:
            q = np.clip(((X - x) * (x1 - x) + (Z - z) * (z1 - z)) / ((x1 - x) ** 2 + (z1 - z) ** 2), 0, 1)
            dist = np.minimum(dist, np.hypot(X - x - q * (x1 - x), Z - z - q * (z1 - z)))
        ring = (r >= near) & (r < far)
        g.add((ring & (dist < w))[:, None, :], "o")
        g.paint((ring & (dist < w * 0.45))[:, None, :], "y")
        piece("Mythic", name, g.mesh(skip=(UNDER, BACK, (2, 1), (0, 1), (0, -1))), pivot=(0, 0, 0), kind="glow")

    # a burnt thorn of rock, 96 tall, bent like a claw, its tip still glowing
    g = Grid(4, (-24, 0, -16), (36, 100, 16), {"k": ramp((18, 10, 16), (30, 18, 24), (46, 28, 34), (68, 42, 46)), "d": ramp((12, 6, 12), (20, 12, 18), (32, 20, 26), (48, 30, 34)), "e": FIRE["o"]})
    for i in range(12):
        t0, t1 = i / 12, (i + 1) / 12
        g.add(g.cap((26 * t0 ** 2.2, 96 * t0, 0), (26 * t1 ** 2.2, 96 * t1, 0), 15 * (1 - t0) ** 0.8 + 1.4, 15 * (1 - t1) ** 0.8 + 1.4, flat=(1, 1, 0.8)), "k")
    g.speckle("k", "d", 0.42, 5, 3)
    g.paint(g.Y > 82, "e")
    piece("Mythic", "Thorn", g.mesh(skip=(UNDER,)), pivot=(0, 0, 0))


# ------------------------------------------------------------------------------------------------ Floors: the ground of every tier

FLAT = (UNDER, BACK, (2, 1), (0, 1), (0, -1))      # something drawn on the ground: only its top is ever seen


def spots(n, d0, d1, seed):
    """n points spread evenly from d0 to d1 studs round the middle: x, z, how far out, 0..1 chance"""
    rng = np.random.default_rng(seed)
    for i in range(n):
        d = d0 + (d1 - d0) * ((i + 0.5) / n) ** 0.72
        a = i * 2.399 + rng.uniform(-0.3, 0.3)
        yield d * math.cos(a), d * math.sin(a), d, rng.random()


@world
def Floors():
    """owner, 2026-12-22: no background is one stale colour. The ruin's paving, and a floor of its own for each of the first five
    tiers (Mythic has its cracks), in pieces the game lights one after the other, so something always moves over it"""
    near = ramp((214, 214, 222), (232, 232, 238), (246, 246, 250), (255, 255, 255))
    dim = ramp((176, 178, 190), (198, 200, 210), (216, 218, 226), (228, 230, 236))

    # the round floor of the temple that stood here: rings of worn slabs, more of them gone the further out
    s = 0.6
    g = Grid(s, (-46, -s, -46), (46, 0, 46), {"a": ramp((150, 154, 180), (176, 180, 202), (200, 204, 222), (216, 220, 234)), "b": ramp((140, 144, 170), (164, 168, 192), (188, 192, 212), (205, 209, 225)),
                                             "c": ramp((130, 134, 162), (154, 158, 184), (177, 181, 203), (194, 198, 216)), "j": ramp((92, 96, 124), (108, 112, 140), (126, 130, 158), (140, 144, 172))})
    X, Z = np.broadcast_arrays(g.X[:, 0, :], g.Z[:, 0, :])
    r, th = np.hypot(X, Z), np.arctan2(Z, X) % math.tau
    rough = noise2(X.shape, 3, 31)
    edges = [3.4, 6.6, 10.2, 14.4, 19.2, 24.6, 30.6, 37.4, 45]
    rng = np.random.default_rng(12)
    for i, (r0, r1) in enumerate(zip(edges[:-1], edges[1:])):
        n = max(6, round(math.tau * (r0 + r1) / 2 / (1.35 * (r1 - r0))))
        u = (th / math.tau * n + 0.37 * i) % n
        k = np.floor(u).astype(int) % n
        gone, tone, split = rng.random(n) < 0.05 + 0.065 * i, rng.integers(0, 3, n), rng.uniform(-1, 1, n)
        ring = (r >= r0) & (r < r1) & ~gone[k]
        side = np.minimum(u % 1, 1 - u % 1) * math.tau * r / n                      # studs to the slab's side
        joint = (np.minimum(side, np.minimum(r - r0, r1 - r)) < 0.36 + 0.3 * (rough > 0.8))
        crack = (np.abs((u % 1 - 0.5) * math.tau * r / n * split[k] + (r - (r0 + r1) / 2) * (1 - np.abs(split[k])) + 0.8 * rough - 0.4) < 0.3) & (np.abs(split[k]) > 0.55)
        for j, key in enumerate("abc"):
            g.add((ring & (tone[k] == j))[:, None, :], key)
        g.add((ring & (joint | crack))[:, None, :], "j")
    piece("Floors", "Paving", g.mesh(skip=FLAT), pivot=(0, 0, 0))

    # Common: grass the wind has combed, long low strands that all lie one way; four parts, a strand's part is where it lies
    # along the wind, so lit in turn the gust runs through them
    s = 0.3
    lawn = [Grid(s, (-26, 0, -26), (26, 3 * s, 26), {"a": near, "b": dim}, ao=0) for _ in range(4)]
    for x, z, d, q in spots(560, 2.8, 25, 7):
        L = (1.2 + 2.4 * q) * (1 + d / 40)
        g = lawn[int((x * 0.55 + z * 0.24 + 1.3 * math.sin(z * 0.5)) / 2.1) % 4]
        bend = 0.3 * np.sign(g.X - x) * (1 if q > 0.5 else -1)
        strand = (np.abs(g.X - x) < L / 2) & (np.abs(g.Z - z - 0.5 * bend) < s * (0.55 if q < 0.6 else 1.1))
        g.add(strand & (g.Y < s), "a" if q > 0.35 else "b")
        if q > 0.6 and d > 9 and not (abs(x) < 9 and z > 0):                       # only out of the lens' way does it stand higher
            g.add((np.abs(g.X - x - 0.2 * L) < 0.22 * L) & (np.abs(g.Z - z - 0.5 * bend) < s * 0.55) & (g.Y < s * (3 if q > 0.86 else 2)), "a")
    for i, g in enumerate(lawn):
        piece("Floors", "Lawn%d" % (i + 1), g.mesh(skip=(UNDER,)), pivot=(0, 0, 0))

    # Uncommon: cushions of moss (two parts) and mushrooms that glow (two parts, Neon)
    s = 0.4
    moss = [Grid(s, (-26, 0, -26), (26, 4 * s, 26), {"a": near, "b": dim}, ao=0) for _ in range(2)]
    caps = [Grid(0.3, (-22, 0, -22), (22, 2.4, 22), {"c": near, "s": ramp((96, 104, 92), (124, 132, 116), (150, 158, 140), (170, 178, 160)), "d": dim}, ao=0) for _ in range(2)]
    for i, (x, z, d, q) in enumerate(spots(62, 3.4, 25, 5)):
        if -9.5 < x < -2.6 and -2.6 < z < 4:                                        # the player's place
            continue
        g, w = moss[i % 2], (0.9 + 1.5 * q) * (1 + d / 60)
        h = (0.5 + 0.8 * q) * (0.6 if z > 2 and abs(x) < 7 else 1)                   # low where the lens looks through
        g.add(g.ell((x, 0, z), (w, h, w * 0.86)), "b")
        g.paint(g.ell((x - 0.25 * w, h * 0.7, z + 0.2 * w), (w * 0.62, h * 0.8, w * 0.55)), "a")
    for i, (x, z, d, q) in enumerate(spots(40, 4.6, 21, 9)):
        if abs(x) < 9.5 and z > -2.6:                                               # the pictures at the end look through here
            continue
        g = caps[i % 2]
        for k in range(2 + int(q * 2.4)):
            cx, cz, h, w = x + 1.1 * math.cos(k * 2.2 + i), z + 1.1 * math.sin(k * 2.2 + i), (1.25 - 0.36 * k) * (0.7 + 0.6 * q), (0.72 - 0.15 * k) * (0.8 + 0.4 * q)
            g.add((np.abs(g.X - cx) < 0.2) & (np.abs(g.Z - cz) < 0.2) & (g.Y < h), "s")
            g.add(g.ell((cx, h, cz), (w, 0.62 * w, w)) & (g.Y > h - 0.16), "c")
            g.paint(g.ell((cx, h, cz), (w, 0.62 * w, w)) & (g.Y > h - 0.16) & (np.abs(g.Y - h) < 0.16), "d")
    for i, g in enumerate(moss):
        piece("Floors", "Moss%d" % (i + 1), g.mesh(skip=(UNDER,)), pivot=(0, 0, 0))
    for i, g in enumerate(caps):
        piece("Floors", "Caps%d" % (i + 1), g.mesh(skip=(UNDER,)), pivot=(0, 0, 0), kind="glow")

    # Rare: the net of light that moving water throws on the stones, in four parts, and one ripple
    s = 0.4
    rng = np.random.default_rng(3)
    base = Grid(s, (-28, -s, -28), (28, 0, 28), {"a": near})
    X, Z = np.broadcast_arrays(base.X[:, 0, :], base.Z[:, 0, :])
    r = np.hypot(X, Z)
    cell = 3.7
    pts = np.array([((i + rng.uniform(0.1, 0.9)) * cell, (j + rng.uniform(0.1, 0.9)) * cell) for i in range(-9, 9) for j in range(-9, 9)])
    wx, wz = X + 0.7 * np.sin(Z * 0.9), Z + 0.7 * np.sin(X * 0.8 + 1)
    D = np.sort(np.hypot(wx[None] - pts[:, 0, None, None], wz[None] - pts[:, 1, None, None]), 0)
    net = (D[1] - D[0] < 0.42 + 0.35 * noise2(X.shape, 7, 5)) & (r > 2.2) & (r < 27 - 3 * noise2(X.shape, 5, 6))
    part = np.floor(X * 0.16 + Z * 0.11 + 3.2 * noise2(X.shape, 14, 8)).astype(int) % 4
    for i in range(4):
        g = Grid(s, (-28, -s, -28), (28, 0, 28), {"a": near})
        g.add((net & (part == i))[:, None, :], "a")
        piece("Floors", "Net%d" % (i + 1), g.mesh(skip=FLAT), pivot=(0, 0, 0))
    g = Grid(0.4, (-12, -0.4, -12), (12, 0, 12), {"a": near, "b": dim})
    r = np.hypot(g.X, g.Z)
    g.add((r > 10.6) & (r < 11.6), "a")
    g.add((r > 8.6) & (r < 9.1), "b")
    piece("Floors", "Ripple", g.mesh(skip=FLAT), pivot=(0, 0, 0))

    # Epic: the cyclone has ground its spiral into the rock; four parts along the arms, so light can run down them (Neon)
    s = 0.5
    base = Grid(s, (-40, -s, -40), (40, 0, 40), {"a": near})
    X, Z = np.broadcast_arrays(base.X[:, 0, :], base.Z[:, 0, :])
    r, th = np.maximum(np.hypot(X, Z), 0.1), np.arctan2(Z, X)
    turn, arms = 1.55, 6
    u = (th - turn * np.log(r / 4)) * arms / math.tau
    off = np.abs(u - np.round(u)) * math.tau * r / arms / math.sqrt(1 + turn * turn)  # studs to the middle of the arm
    long = np.round(u).astype(int) % 2 == 0
    arm = (off < np.where(long, 0.2 + 0.034 * r, 0.16 + 0.016 * r)) & (r > np.where(long, 3.2, 6)) & (r < np.where(long, 39, 30))
    arm = arm & (noise2(X.shape, 4, 9) < 0.93)
    part = np.floor(np.log(r / 3) * 4.6).astype(int) % 4
    for i in range(4):
        g = Grid(s, (-40, -s, -40), (40, 0, 40), {"a": near})
        g.add((arm & (part == i))[:, None, :], "a")
        piece("Floors", "Spiral%d" % (i + 1), g.mesh(skip=FLAT), pivot=(0, 0, 0), kind="glow")

    # Legendary: a sun laid in marble, its rays gold in four parts, so a glint can go round them
    s = 0.4
    pal = {"m": ramp((196, 190, 190), (222, 216, 212), (246, 242, 234), (255, 253, 247)), "d": ramp((150, 140, 146), (176, 166, 168), (204, 194, 192), (222, 213, 208)), "a": near}
    field = Grid(s, (-26, -s, -26), (26, 0, 26), pal)
    X, Z = np.broadcast_arrays(field.X[:, 0, :], field.Z[:, 0, :])
    r, th = np.hypot(X, Z), np.arctan2(Z, X) % math.tau
    field.add(((r > 2.5) & (r < 25))[:, None, :], "m")
    k = np.floor(th / math.tau * 24 + 0.5).astype(int) % 24
    field.paint(((r > 18.4) & (k % 2 == 0))[:, None, :], "d")                        # the outer ring: one slab dark, one light
    field.paint(((np.abs(r - 18.4) < 0.3) | (r > 24.2))[:, None, :], "d")
    rays = 24
    v = th / math.tau * rays
    k = np.round(v).astype(int) % rays
    flame = np.where(k % 2 == 1, 0.5 * np.sin(r * 0.9), 0)                           # every other ray is a flame
    off = np.abs((v - np.round(v)) * math.tau * r / rays - flame)
    tip = np.where(k % 2 == 1, 12.4, 17.6)
    ray = (r > 3.4) & (off < 0.1 + 0.95 * np.clip((tip - r) / (tip - 3.4), 0, 1) ** 0.8 * np.clip(r / 7, 0.42, 1)) & (r < tip)
    bands = ((r > 2.5) & (r < 3.1)) | ((r > 19.6) & (r < 20.2)) | ((r > 23) & (r < 23.6))
    for i in range(4):
        g = Grid(s, (-26, -s, -26), (26, 0, 26), pal)
        g.add((ray & (k % 4 == i))[:, None, :], "a")
        g.add((bands & (np.floor(th / math.tau * 16).astype(int) % 4 == i))[:, None, :], "a")
        piece("Floors", "Sun%d" % (i + 1), g.mesh(skip=FLAT), pivot=(0, 0, 0))
    piece("Floors", "Marble", field.mesh(skip=FLAT), pivot=(0, 0, 0))


def soft(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def fused(name, balls, voxel):
    """balls melted into one skin -> verts, triangles"""
    import bmesh
    from mathutils import Matrix
    bpy = K.bpy
    bm = bmesh.new()
    for c, r in balls:
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r, matrix=Matrix.Translation(c))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    mod = ob.modifiers.new("skin", "REMESH")
    mod.mode, mod.voxel_size = "VOXEL", voxel
    return shape(ob)


def shape(ob):
    """an object with its modifiers applied -> verts, triangles; the object goes"""
    bpy = K.bpy
    me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    me.calc_loop_triangles()
    v = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", v)
    f = np.empty(len(me.loop_triangles) * 3, int)
    me.loop_triangles.foreach_get("vertices", f)
    bpy.data.objects.remove(ob)
    return v.reshape(-1, 3), f.reshape(-1, 3)


def lighter(name, v, f, tris):
    """the same skin in about so many triangles"""
    bpy = K.bpy
    me = bpy.data.meshes.new(name)
    me.from_pydata(v.tolist(), [], f.tolist())
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.modifiers.new("less", "DECIMATE").ratio = min(1, tris / len(f))
    return shape(ob)


def thunder(kind, seed, heads, bolts):
    """a thunderhead of round billows, 380 wide, its front +Z: the little cloud he picks, grown to a wall. The film's own light is
    too dim to model it, so its light is painted on: pale crowns, dark bellies, darker creases. The lightning
    over its face (bolts = start, direction, length) is a piece of its own, for the game to light up"""
    from mathutils.bvhtree import BVHTree
    rng = np.random.default_rng(seed)
    u = rng.uniform
    big = [(np.array((x + u(-14, 14), u(26, 54), u(12, 32))), u(46, 64)) for x in (-150, -78, 0, 74, 148)]
    big += [(np.array((x + u(-16, 16), u(98, 124), u(-14, 4))), u(50, 68)) for x in (-114, -38, 34, 112)]
    for x0, top, r0 in heads:
        big += [(np.array((x0 + u(-10, 10), top - 1.75 * r0, u(-34, -20))), r0 * u(1.0, 1.12)), (np.array((x0 + u(-12, 12), top - r0 * 0.8, u(-48, -34))), r0 * 0.8)]
    balls = list(big)
    for lumps, lo, hi in ((9, 0.3, 0.52), (5, 0.16, 0.26)):       # cauliflower: lumps on the crowns, small ones among them
        for c, r in big:
            for _ in range(lumps):
                a, e, k = u(-1.45, 1.45), u(-0.25, 1.35), r * u(lo, hi)
                balls.append((c + np.array((math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e))) * (r - k * u(0.1, 0.42)), k))
    v, f = fused("skin", balls, 5.0)
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    n_of = np.bincount(e.ravel(), minlength=len(v))[:, None]

    def smooth(p, times):
        for _ in range(times):
            q = np.stack([np.bincount(e[:, 0], p[e[:, 1], k], len(v)) + np.bincount(e[:, 1], p[e[:, 0], k], len(v)) for k in range(p.shape[1])], 1)
            p = p + 0.6 * (q / n_of - p)
        return p

    v = smooth(v, 3)
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    n = np.stack([sum(np.bincount(f[:, c], fn[:, k], len(v)) for c in range(3)) for k in range(3)], 1)
    n /= np.linalg.norm(n, axis=1)[:, None]
    near, wide = (((smooth(v, k) - v) * n).sum(1) for k in (10, 70))      # + in a crease, - on a crown; fine and coarse
    eyes = np.array([(x, y, z) for x in (-220, 0, 220) for y in (0, 60, 180) for z in (190, 420)], float)      # where a lens may stand
    mid = v[f].mean(1)
    front = ((eyes[None] - mid[:, None]) * fn[:, None]).sum(2).max(1) > 0
    f = f[front]
    tree = BVHTree.FromPolygons(v.tolist(), f.tolist())
    stops = np.array(((34, 32, 66), (84, 82, 128), (168, 168, 210), (250, 250, 255)), float)
    for tail, tris in (("Low", 1300), ("", 2300)):       # phones take the light one: a storm shot holds up to seventeen
        lv, lf = lighter("body" + tail, v, f, tris)
        at = [f[tree.find_nearest(p)[2]] for p in lv.tolist()]
        ln, a, b = n[at].mean(1), near[at].mean(1), wide[at].mean(1)
        ln /= np.linalg.norm(ln, axis=1)[:, None]
        t = 0.08 + 0.78 * soft(-0.35, 0.95, ln[:, 1] + 0.2 * ln[:, 2]) * (1 - 0.72 * np.clip(a / 1.7, 0, 1)) * (1 - 0.6 * np.clip(b / 8, 0, 1)) + 0.12 * np.clip(-a / 2.2, 0, 1) + 0.12 * np.clip(lv[:, 1] / 300, 0, 1)
        t = np.clip(t, 0, 1) * 3
        k = np.minimum(t.astype(int), 2)
        piece("Storm", "Cloud" + kind + tail, K.Mesh(lv.tolist(), [tuple(x) for x in lf.tolist()], [(200, 200, 230)] * len(lf), round=((stops[k] + (stops[k + 1] - stops[k]) * (t - k)[:, None]).tolist(), ln.tolist())), pivot=(0, 0, 0))

    # lightning that crawls over its face: jagged branches laid on the billows
    skin = BVHTree.FromPolygons(lv.tolist(), lf.tolist())
    verts, faces, cols = [], [], []

    def lift(x, y):
        z = [h[0][2] for h in (skin.ray_cast((x + dx, y + dy, 400), (0, 0, -1)) for dx in (-5, 0, 5) for dy in (-5, 0, 5)) if h[0] is not None]
        return max(z) + 1.5 if len(z) > 6 else None

    def crawl(x, y, way, long, fat, forks):
        side, path, gone = rng.choice((-1, 1)), [(x, y)], 0.0
        while gone < long:
            step, a = u(16, 34), way + side * u(0.3, 0.95)
            side = -side
            path.append((path[-1][0] + step * math.cos(a), path[-1][1] + step * math.sin(a)))
            gone += step
            if forks and u(0, 1) < 0.42 and gone < long * 0.75:
                crawl(*path[-1], way - side * u(0.5, 1.0), long * u(0.28, 0.45), fat * 0.62, forks - 1)
        corner = [None] * len(path)
        for q in range(len(path)):
            a, b = path[max(q - 1, 0)], path[min(q + 1, len(path) - 1)]
            d = np.array((-(b[1] - a[1]), b[0] - a[0])) / max(math.hypot(b[0] - a[0], b[1] - a[1]), 1e-6)
            corner[q] = d * fat * (0.12 + 0.88 * (1 - q / (len(path) - 1)) ** 0.8)
        row = None
        for q in range(len(path) - 1):
            for h in range(3 if q < len(path) - 2 else 4):          # each stretch in three, so that it follows the billows
                w = h / 3
                c, d = np.array(path[q]) * (1 - w) + np.array(path[q + 1]) * w, corner[q] * (1 - w) + corner[q + 1] * w
                z = lift(*c)
                if z is None:
                    return
                k = len(verts)
                verts.extend(((*(c + d), z), (*(c - d), z)))
                cols.extend([(150 + 105 * min(1, float(np.hypot(*d)) / 1.6),) * 3] * 2)
                if row is not None:
                    up = (row, row + 1, k + 1, k)
                    a1, b1, c1 = (np.array(verts[g]) for g in up[:3])
                    faces.append(up if np.cross(b1 - a1, c1 - a1)[2] > 0 else up[::-1])
                row = k

    for x, y, way, long in bolts:
        crawl(x, y, way, long, 3.4, 2)
    piece("Storm", "Vein" + kind, K.Mesh(verts, faces, [(255, 255, 255)] * len(faces), round=(cols, [(0, 0, 1)] * len(verts))), pivot=(0, 0, 0), kind="glow")


@world
def Storm():
    thunder("A", 3, ((-96, 232, 56), (4, 300, 68), (100, 250, 58)), ((-128, 168, -0.35, 210), (96, 196, 3.5, 150), (30, 262, -1.2, 130)))
    thunder("B", 8, ((-106, 276, 60), (-6, 226, 56), (92, 296, 66)), ((134, 158, 3.4, 230), (-112, 232, -1.0, 170), (-20, 92, 0.25, 120)))


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    names = [n for n in REG if n in args] or list(REG)
    S.new_scene()
    os.makedirs(QA, exist_ok=True)
    for n in names:
        REG[n]()
        K.export(n)
        for o in list(K.bpy.context.scene.objects):
            K.bpy.data.objects.remove(o)
        if "sheet" in args:
            K.sheet(n, os.path.join(QA, n + ".png"), cols=min(4, len(K.WORLDS[n])))


if __name__ == "__main__":
    main()
