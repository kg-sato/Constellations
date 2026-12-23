"""reveal_sets: the set pieces of the pet reveal's shared part and of its first six worlds, Common to Mythic
(docs/FILM_PLAN.md, 2026-12-21; the films are src/client/Pets/RevealFilm.luau and RevealWorlds/<Rarity>.luau). The seven
rarest worlds and the plain itself ("Stage") are in reveal_worlds.py. Headless Blender.

  "<blender.exe>" -b --factory-startup -P tools/art/reveal_sets.py -- [World ...] [sheet]      (no names = all)

Worlds: Shared (cloud banks, cloud sea, cloud lumps, one feather, and the ruined garden's pieces: reveal_garden.py), Uncommon, Rare, Epic, Legendary, Mythic,
Floors (the ground of every tier) and Storm (the wall and the roof of cloud round the slow ramp).
Each writes assets/models/RevealWorlds/<World>.glb + .json; "sheet" also renders qa/reveal_worlds/<World>.png.
Pieces with near-white colours are tinted in the game through Part.Color. Written in Roblox space (tools/art/worldkit.py)."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import reveal_clouds as C  # noqa: E402
import reveal_garden as G  # noqa: E402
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


# ------------------------------------------------------------------------------------------------ Shared

@world
def Shared():
    G.Shared()                                                  # the ruin: columns, gate, statue, stones, pool, plants
    piece("Shared", "BankA", C.bank(3, ((-92, 214, 62), (4, 300, 76), (98, 236, 58))), pivot=(0, 0, 0))
    piece("Shared", "BankB", C.bank(8, ((-104, 262, 60), (-10, 190, 66), (86, 288, 72))), pivot=(0, 0, 0))

    piece("Shared", "Sea", C.sea(), pivot=(0, 0, 0))

    # cloud lumps: storm debris, spray, trails, the parting sea
    piece("Shared", "PuffA", C.puff(1))
    piece("Shared", "PuffB", C.puff(6, -1))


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

    # the trees that shoot up where the wind passes, in the garden's own blocks; the near one is for the places right before the lens
    G.show("Uncommon", "Tree", G.tree(False), most=60)
    G.show("Uncommon", "TreeNear", G.tree(True), most=24)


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
    piece("Epic", "BandA", C.funnel(2, 3), pivot=(0, 0, 0))
    piece("Epic", "BandB", C.funnel(7, 2), pivot=(0, 0, 0))

    piece("Epic", "Gleam", C.gleam(4), pivot=(0, 0, 0), kind="glow")
    piece("Epic", "Bolt", C.bolt(), pivot=(0, 0, 0), kind="glow")


# ------------------------------------------------------------------------------------------------ Legendary: Olympus gold

@world
def Legendary():
    G.Legendary()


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
    # Two pieces: the near ones (out to 36) and the far ones
    rng, kink = np.random.default_rng(21), np.random.default_rng(5)
    paths = []

    def run(x, z, a, left, depth):
        at = [(x, z)]
        paths.append(at)
        while left > 0:
            d = rng.uniform(6, 15)
            a2 = a + rng.uniform(-0.6, 0.6)
            x1, z1 = x + d * math.cos(a2), z + d * math.sin(a2)
            if math.hypot(x1, z1) > 148:
                return
            if math.hypot(x, z) < 44:                                    # near the pet each length breaks once more on its way
                side = kink.uniform(-0.16, 0.16)
                at.append(((x + x1) / 2 - side * (z1 - z), (z + z1) / 2 + side * (x1 - x)))
            at.append((x1, z1))
            if depth and rng.random() < 0.4:
                run(x1, z1, a2 + rng.choice([-1, 1]) * rng.uniform(0.5, 1.0), left * 0.45, depth - 1)
            x, z, left = x1, z1, left - d
    for i in range(9):
        a = math.tau * i / 9 + rng.uniform(-0.2, 0.2)
        run(7 * math.cos(a), 7 * math.sin(a), a, rng.uniform(90, 150), 2)
    split = []
    for at in paths:
        p = np.array(at) * (1, -1)
        r = np.hypot(*p.T)
        w = np.clip(0.24 + 0.045 * r, 0.4, 3.4) * kink.uniform(0.72, 1.25, len(p)) * np.clip(np.arange(len(p))[::-1] / 2.5, 0, 1) * np.clip((r - 6.6) / 5, 0.12, 1)
        if len(p) > 1:
            split.append((p, w))
    v, f, c, n = G.cracks(split, FIRE["o"][1], FIRE["y"][2])
    v[:, 2] = np.maximum(0, G.swell(v[:, :2], G.middle()[1]) - 0.18)               # the film lays them at 0.38; where the grass stands higher they go over it
    inner = np.hypot(*v[f].mean(1)[:, :2].T) < 36
    for name, t in (("CracksIn", f[inner]), ("Cracks", f[~inner])):
        use, t = np.unique(t, return_inverse=True)
        piece("Mythic", name, C.rbx((v[use], t.reshape(-1, 3), c[use], n[use]), 1), pivot=(0, 0, 0), kind="glow")

    # a burnt thorn of rock, 96 tall, bent like a claw, its tip still glowing
    g = Grid(4, (-24, 0, -16), (36, 100, 16), {"k": ramp((18, 10, 16), (30, 18, 24), (46, 28, 34), (68, 42, 46)), "d": ramp((12, 6, 12), (20, 12, 18), (32, 20, 26), (48, 30, 34)), "e": FIRE["o"]})
    for i in range(12):
        t0, t1 = i / 12, (i + 1) / 12
        g.add(g.cap((26 * t0 ** 2.2, 96 * t0, 0), (26 * t1 ** 2.2, 96 * t1, 0), 15 * (1 - t0) ** 0.8 + 1.4, 15 * (1 - t1) ** 0.8 + 1.4, flat=(1, 1, 0.8)), "k")
    g.speckle("k", "d", 0.42, 5, 3)
    g.paint(g.Y > 82, "e")
    piece("Mythic", "Thorn", g.mesh(skip=(UNDER,)), pivot=(0, 0, 0))


# ------------------------------------------------------------------------------------------------ Floors: the ground of every tier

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
    G.Floors()                                                  # the temple's paving, and Common's grass between its stones

    # Uncommon: cushions of moss (two parts) and mushrooms that glow (two parts, Neon)
    moss, caps, some = [[], []], [[], []], np.random.default_rng(6)
    for i, (x, z, d, q) in enumerate(spots(62, 3.4, 25, 5)):
        if -9.5 < x < -2.6 and -2.6 < z < 4:                                        # the player's place
            continue
        w = (0.9 + 1.5 * q) * (1 + d / 60)
        h = (0.5 + 0.8 * q) * (0.6 if z > 2 and abs(x) < 7 else 1)                   # low where the lens looks through
        moss[i % 2].append(G.cushion(x, -z, w, h, some))
    for i, (x, z, d, q) in enumerate(spots(40, 4.6, 21, 9)):
        if abs(x) < 9.5 and z > -2.6:                                               # the pictures at the end look through here
            continue
        for k in range(2 + int(q * 2.4)):
            cx, cz, h, w = x + 1.1 * math.cos(k * 2.2 + i), z + 1.1 * math.sin(k * 2.2 + i), (1.25 - 0.36 * k) * (0.7 + 0.6 * q), (0.72 - 0.15 * k) * (0.8 + 0.4 * q)
            caps[i % 2].append(G.toadstool(cx, -cz, h, w, some))
    for i in range(2):
        G.show("Floors", "Moss%d" % (i + 1), G.join(*moss[i]), most=9, lamps=G.TOP, reach=5)
        piece("Floors", "Caps%d" % (i + 1), C.rbx(G.join(*caps[i]), 1), pivot=(0, 0, 0), kind="glow")

    # what the tiers draw on it: smooth shapes, in parts that the game lights one after the other
    for name, parts, kind in (("Net", G.net(), "part"), ("Spiral", G.spiral(), "glow"), ("Sun", G.sun(), "part")):       # Rare, Epic, Legendary
        for i, m in enumerate(parts):
            piece("Floors", "%s%d" % (name, i + 1), C.rbx(m, 1), pivot=(0, 0, 0), kind=kind)
    piece("Floors", "Ripple", C.rbx(G.ripple(), 1), pivot=(0, 0, 0))
    piece("Floors", "Marble", C.rbx(G.marble(), 1), pivot=(0, 0, 0))


def thunder(kind, seed, heads, bolts):
    """a wall of storm cloud, 410 wide, its front +Z (reveal_clouds.storm), and the lightning over its face (bolts = start, direction,
    length) as a piece of its own, for the game to light up"""
    from mathutils.bvhtree import BVHTree
    rng = np.random.default_rng(seed)
    u = rng.uniform
    piece("Storm", "Cloud" + kind + "Low", C.storm(seed, heads, low=True), pivot=(0, 0, 0))       # phones: a storm shot holds up to seventeen
    body = C.storm(seed, heads)
    piece("Storm", "Cloud" + kind, body, pivot=(0, 0, 0))

    # lightning that crawls over its face: jagged branches laid on the billows
    skin = BVHTree.FromPolygons(body.verts, body.faces)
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
