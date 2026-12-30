"""reveal_sets: the set pieces of the pet reveal's shared part and of its first six worlds, Common to Mythic
(docs/FILM_PLAN.md, 2026-12-21; the films are src/client/Pets/RevealFilm.luau and RevealWorlds/<Rarity>.luau). The seven
rarest worlds and the plain itself ("Stage") are in reveal_worlds.py. Headless Blender.

  "<blender.exe>" -b --factory-startup -P tools/art/reveal_sets.py -- [World ...] [sheet]      (no names = all)

Worlds: Shared (cloud banks, cloud sea, cloud lumps, one feather, and the ruined garden's pieces: reveal_garden.py), Uncommon, Rare, Epic, Legendary, Mythic,
Floors (the ground of every tier), Storm (the wall and the roof of cloud round the slow ramp) and Eye (what looks out of the cloud in one of the held breaths).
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
    def leaf(name, L, W, teeth, pal):
        """lies flat, its stem toward +Z, its point toward -Z, cupped like a boat (2026-12-29: of cubes it was a lump like a pickle): a thin curved
        blade with a jagged edge, a light half and a shaded one, a vein and its branches, and a point"""
        V, F, N, K = [], [], [], []
        up = lambda x, z: 1.5 * (abs(x) / W) ** 1.6 + 2.2 * abs(z / L) ** 2.4 - 0.5 * max(0, -z / L - 0.7) / 0.3                  # noqa: E731

        def quad(p, tones, both=True):
            p = [np.array((x, y, z), float) for x, y, z in p]
            n = np.cross(p[2] - p[0], p[3] - p[1])
            if np.linalg.norm(n) < 1e-6:
                return
            n /= np.linalg.norm(n)
            for s in (1, -1) if both else (1,):
                k = len(V)
                V.extend(q + n * s * 0.05 for q in p)
                N.extend([n * s] * 4)
                K.extend(np.array(c, float) * (1 if s > 0 else 0.86) for c in tones)
                F.extend([(k, k + 1, k + 2), (k, k + 2, k + 3)] if s > 0 else [(k, k + 2, k + 1), (k, k + 3, k + 2)])
        t = np.linspace(0, 1, teeth + 1)
        half = lambda u: W * math.sin(math.pi * u ** 0.74) ** 0.86                                                                 # noqa: E731
        at = lambda u: L * (1 - 2 * u)                                                                                             # noqa: E731
        for i in range(teeth):
            z0, z1 = at(t[i]), at(t[i + 1])
            w0, w1 = half(t[i]) * (0.86 if i else 1), half(t[i + 1])                       # every length ends in a tooth
            for side in (-1, 1):
                inner, rim = pal["a" if side < 0 else "b"], pal["e"]
                for f0, f1, c0, c1 in ((0, 0.5, inner[0], inner[1]), (0.5, 1, inner[1], rim)):
                    p = [(side * w0 * f0, up(w0 * f0, z0), z0), (side * w0 * f1, up(w0 * f1, z0), z0), (side * w1 * f1, up(w1 * f1, z1), z1), (side * w1 * f0, up(w1 * f0, z1), z1)]
                    c = [c0, c1, c1, c0]
                    quad(p if side > 0 else p[::-1], c if side > 0 else c[::-1])
                if 0 < i < teeth - 1:                                                       # a branch of the vein, out to the tooth
                    a, b = (0.05 * W, z0), (0.8 * w1, z1 * 0.86 + z0 * 0.14)
                    r = [(side * a[0], up(a[0], a[1]) + 0.07, a[1] + 0.13), (side * b[0], up(b[0], b[1]) + 0.07, b[1] + 0.03), (side * b[0], up(b[0], b[1]) + 0.07, b[1] - 0.03), (side * a[0], up(a[0], a[1]) + 0.07, a[1] - 0.13)]
                    quad(r if side > 0 else r[::-1], [pal["v"]] * 4)
        for i in range(teeth):                                                             # the vein, a low ridge that thins out to the point
            z0, z1 = at(t[i]), at(t[i + 1])
            k0, k1 = 0.085 * W * (1 - 0.9 * t[i]), 0.085 * W * (1 - 0.9 * t[i + 1])
            for side in (-1, 1):
                for h in (1, -1):
                    p = [(0, up(0, z0) + 0.2 * h, z0), (side * k0, up(0, z0) + 0.05 * h, z0), (side * k1, up(0, z1) + 0.05 * h, z1), (0, up(0, z1) + 0.2 * h, z1)]
                    quad(p if side * h > 0 else p[::-1], [pal["v"]] * 4, False)
        y = up(0, L)
        for a in range(4):                                                                 # the stem
            c = [(0.2 * math.cos(q), 0.2 * math.sin(q)) for q in (a * math.pi / 2, (a + 1) * math.pi / 2)]
            quad([(c[0][0], y + c[0][1], L - 0.2), (c[1][0], y + c[1][1], L - 0.2), (c[1][0] * 0.7, y + 0.9 + c[1][1] * 0.7, L + 3.2), (c[0][0] * 0.7, y + 0.9 + c[0][1] * 0.7, L + 3.2)][::-1], [pal["s"]] * 4, False)
        piece("Uncommon", name, K_mesh(V, F, K, N), pivot=(0, 0, 0))

    def K_mesh(V, F, C_, N):
        light = [0.74 + 0.26 * max(0, 0.86 * n[1] + 0.5 * n[2] - 0.16 * n[0]) for n in N]
        return K.Mesh([tuple(v) for v in V], F, [(255, 255, 255)] * len(F), round=([tuple(np.minimum(np.array(c) * k, 255)) for c, k in zip(C_, light)], [tuple(n) for n in N]))
    # a = the light half from the vein out, b = the shaded one, e = the edge
    GREEN = {"a": ((62, 148, 62), (96, 186, 74)), "b": ((40, 116, 58), (70, 156, 68)), "e": (158, 220, 104), "v": (212, 240, 150), "s": (134, 120, 62)}
    GOLD = {"a": ((214, 128, 40), (244, 176, 66)), "b": ((184, 98, 34), (222, 142, 50)), "e": (255, 214, 116), "v": (255, 236, 176), "s": (134, 94, 52)}
    leaf("Leaf", 6.6, 3.6, 9, GREEN)
    leaf("LeafGold", 5.8, 3.8, 7, GOLD)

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

    # the rainbow behind the plain, 580 across, seven colours in small steps; its ends come apart in loose blocks and pale away (2026-12-29: a
    # few coarse steps with a straight cut looked like a flag)
    BOWS = ((255, 98, 104), (255, 158, 82), (255, 222, 104), (128, 226, 128), (92, 208, 236), (104, 156, 255), (184, 136, 255))
    pal = {"%s%d" % (k, i): ramp(*[tuple(c * (1 - u) + 255 * u for c in b)] * 4) for i, b in enumerate(BOWS) for k, u in (("b", 0.3), ("p", 0.58), ("w", 0.82))}
    g = Grid(5, (-300, 0, -5), (300, 300, 5), pal, flat=True)
    r, a = np.hypot(g.X, g.Y), np.degrees(np.arctan2(g.Y, np.abs(g.X)))
    pick = np.random.default_rng(8).random(tuple(g.n))
    there = np.clip((a - 3) / 33, 0, 1)
    band = np.clip(((290 - r) / 74 * 7), 0, 6.99).astype(int)
    on = (r > 216) & (r < 290) & (pick < there ** 0.75 * 1.02) & (g.Z > 0)
    for i in range(7):
        soft = there + 0.24 * (pick - 0.5)
        g.add(on & (band == i), "b%d" % i)
        g.paint(on & (band == i) & (soft < 0.8), "p%d" % i)
        g.paint(on & (band == i) & (soft < 0.42), "w%d" % i)
    piece("Rare", "Rainbow", g.mesh(skip=(BACK,)), pivot=(0, 0, 0), kind="glow")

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
    # (2026-12-29: rings of flat colour on a disc looked like a biscuit) every cube has the light that falls on a ball with craters in it, from
    # the upper right, in fourteen tones: a bright limb there, a shaded side here, and in each crater a lit wall opposite a dark one
    TONES = 14
    foot, head = np.array((58, 52, 88), float), np.array((246, 240, 230), float)
    g = Grid(6, (-156, -156, -30), (156, 156, 54), {"t%d" % i: ramp(*[tuple(foot + (head - foot) * (i / (TONES - 1)) ** 1.1)] * 4) for i in range(TONES)}, flat=True)
    X, Y = g.X[:, :, 0], g.Y[:, :, 0]
    r = np.hypot(X, Y)
    dome = 150 * np.sqrt(np.clip(1 - (r / 150) ** 2, 0, 1))
    dents = np.zeros(dome.shape)
    for x, y, R in ((-50, 42, 42), (48, 66, 27), (34, -36, 36), (-72, -50, 24), (92, 4, 20), (-6, 108, 18), (-20, -104, 26), (-112, 8, 17), (6, 14, 15), (76, -88, 17), (-96, 74, 13), (112, 50, 12), (-44, -20, 11)):
        d = np.hypot(X - x, Y - y) / R
        dents += np.where(d < 1, -0.42 * R * (1 - d ** 2.4), 0) + 0.2 * R * np.exp(-((d - 1.06) / 0.17) ** 2)      # a bowl and the wall round it
    dents += 5 * (noise2(dome.shape, 5, 7) - 0.5)
    dx, dy = np.gradient(dome * 0.92 + dents, 6)
    light = np.array((0.52, 0.5, 0.69))
    falls = lambda way: np.clip((-dx * way[0] - dy * way[1] + way[2]) / np.sqrt(dx ** 2 + dy ** 2 + 1), 0, 1)                 # noqa: E731
    lamp = 0.76 * falls(light) + 0.34 * falls((-0.5, 0.1, 0.86))                                                          # and the day's air from the other side
    rim = np.clip((r - 128) / 22, 0, 1) * np.clip((X + Y) / 150, 0, 1)                                              # the edge the sun is behind
    lamp = np.clip(0.94 * lamp + 0.5 * rim, 0, 1)
    g.add((np.hypot(g.X, g.Y) < 150) & (g.Z < 0.3 * dome[:, :, None] + 0.5 * dents[:, :, None]) & (g.Z > -24), "t0")
    level = np.round(lamp * (TONES - 1)).astype(int)
    for i in range(1, TONES):
        g.paint((level == i)[:, :, None], "t%d" % i)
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
        front = z > -2 and abs(x) < 9                                               # low and small where the lens looks through, or they hide the pet's feet
        w = (0.6 + 0.8 * q) * (1 + d / 70) * (0.75 if front else 1)
        h = (0.28 + 0.45 * q) * (0.5 if front else 1)
        if not (front and i % 2):
            moss[i % 2].append(G.cushion(x, -z, w, h, some))
        moss[i % 2] += G.grown(x, -z, w, 0.05 if front and i % 2 else h, some)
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
    for name, m, kind in zip(("Crust", "CrustGlow"), G.crust(), ("part", "glow")):       # Divine, Legendary
        piece("Floors", name, C.rbx(m, 0.74 if kind == "part" else 1), pivot=(0, 0, 0), kind=kind)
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


@world
def Eye():
    """a monster's eye (2026-12-29: it was a bare ball with a flat drawn disc stuck on it). The ball has a hole in front in which the iris lies sunk like a dish, fibres and all;
    veins creep in from its edges; a slit; a clear skin over it; two lights on that skin; lids of blocks that turn about the ball's own middle, so they always lie on it.
    Everything is written round the ball's middle, front +Z. RevealWays puts it together."""
    R, A0 = .74, .50                                                    # half the ball's width; how far from its front the hole reaches (radians)
    rn = np.random.default_rng(5)
    at = lambda a, t, r=R: (r * math.sin(a) * math.cos(t), r * math.sin(a) * math.sin(t), r * math.cos(a))      # noqa: E731
    mixed = lambda stops, k: tuple(float(np.interp(k, [s for s, _ in stops], [c[i] for _, c in stops])) for i in range(3))      # noqa: E731

    def net(rows, colour, normal, shut=False):
        """rows of places round the front, as one smooth skin; colour(row, place) and normal(point)"""
        n = len(rows[0])
        v = [p for r in rows for p in r]
        f = []
        for i in range(len(rows) - 1):
            for q in range(n):
                p = (q + 1) % n
                a, b, c, d = i * n + q, i * n + p, (i + 1) * n + p, (i + 1) * n + q
                want = np.array(normal(v[a]))
                f.append((a, b, c, d) if np.cross(np.subtract(v[b], v[a]) + 1e-12, np.subtract(v[c], v[a])) @ want > 0 else (d, c, b, a))
        if shut:
            v.append(tuple(np.mean(rows[-1], 0)))
            k, last = len(v) - 1, (len(rows) - 1) * n
            for q in range(n):
                t = (last + q, last + (q + 1) % n, k)
                f.append(t if np.cross(np.subtract(v[t[1]], v[t[0]]), np.subtract(v[k], v[t[0]])) @ np.array((0, 0, 1)) > 0 else t[::-1])
        c = [colour(i, q) for i in range(len(rows)) for q in range(n)] + ([colour(len(rows) - 1, 0)] if shut else [])
        return K.Mesh(v, f, [(255, 255, 255)] * len(f), round=(c, [tuple(np.array(normal(p)) / np.linalg.norm(normal(p))) for p in v]))

    # the ball: ivory in front, bloodshot and violet towards its edges
    n = 44
    al = [A0, A0 + .03, A0 + .08, A0 + .17, .80, .95, 1.10, 1.25, 1.40, 1.58, 1.8, 2.1, 2.5]
    skin = [(A0, (84, 44, 52)), (A0 + .05, (196, 160, 146)), (A0 + .16, (244, 232, 210)), (.85, (240, 218, 204)), (1.1, (222, 164, 170)), (1.4, (160, 88, 128)), (1.8, (78, 40, 92)), (2.5, (30, 16, 48))]
    ball = net([[at(a, math.tau * q / n) for q in range(n)] for a in al], lambda i, q: mixed(skin, al[i] + .05 * math.sin(q * 2.9 + i)), lambda p: p)
    piece("Eye", "Ball", ball, pivot=(0, 0, 0))

    # veins: thin at the iris, branching towards the edge, a hair above the ball
    v, f, c = [], [], []

    def vein(a, t, turn, wide, steps):
        row = None
        for i in range(steps + 1):
            k = 1 - i / steps
            p, q = np.array(at(a, t, R * 1.006)), np.array(at(a - .05 * math.cos(turn), t + .05 * math.sin(turn) / max(math.sin(a), .3), R * 1.006))
            way = (q - p) / np.linalg.norm(q - p)
            s = np.cross(p / np.linalg.norm(p), way) * wide * (.12 + .88 * k)
            m = len(v)
            v.extend((tuple(p - s), tuple(p + s)))
            c.extend([mixed(((0, (232, 150, 132)), (.5, (206, 62, 66)), (1, (138, 22, 52))), k)] * 2)
            if row is not None:
                g = (row, row + 1, m + 1, m)
                f.append(g if np.cross(np.subtract(v[g[1]], v[g[0]]), np.subtract(v[g[2]], v[g[0]])) @ p > 0 else g[::-1])
            row = m
            a, t = a - .058 * math.cos(turn), t + .058 * math.sin(turn) / max(math.sin(a), .3)
            if a < A0 + .10:
                break
            turn = .72 * turn + rn.uniform(-.75, .75)
            if i in (2, 5) and steps > 6:
                vein(a, t, turn + rn.choice((-1, 1)) * rn.uniform(.6, 1.0), wide * k * .62, max(steps - i - 2, 3))
    for i in range(17):
        vein(1.42 + rn.uniform(-.06, .06), math.tau * (i + rn.uniform(-.3, .3)) / 17, rn.uniform(-.4, .4), rn.uniform(.010, .017), int(rn.integers(9, 14)))
    piece("Eye", "Veins", K.Mesh(v, f, [(255, 255, 255)] * len(f), round=(c, [tuple(np.array(p) / np.linalg.norm(p)) for p in v])), pivot=(0, 0, 0))

    # the iris: a dish that sinks in towards the slit; its fibres are light and shade in one tone, the game gives the colour
    r0, z0 = R * math.sin(A0), R * math.cos(A0)
    dish = lambda q: z0 - .20 * R * (1 - q * q)                         # noqa: E731   q = share of the way out
    n, qs = 96, [1.0, .95, .88, .79, .70, .60, .50, .40, .30, .20, .10]
    fibre = [.5 + .5 * math.sin(q * 2.39 + 1.7 * math.sin(q * .9)) for q in range(n)]
    ragged = [.44 + .07 * math.sin(q * 1.31) + .05 * math.sin(q * 3.7) for q in range(n)]

    def tone(i, q):
        u = qs[i]
        if u > .97:
            return (10, 8, 16)
        lines = .52 + .48 * fibre[q] * (1 - .5 * abs(u - .7) / .3)
        k = {.95: .14, .88: .34}.get(u, 1) * lines * (.72 + .5 * (1 - u))
        k = k * (1.35 if abs(u - ragged[q]) < .07 else 1) * (.30 if u < .16 else .62 if u < .26 else 1)
        k *= 1 + .34 * math.sin(math.tau * q / n + math.pi)                # light falls through the clear skin on the lower half of the dish
        return tuple(float(np.clip(255 * k * w, 4, 255)) for w in (1, .97, .90))
    iris = net([[(r0 * u * math.cos(math.tau * q / n), r0 * u * math.sin(math.tau * q / n), dish(u)) for q in range(n)] for u in qs], tone, lambda p: (-p[0], -p[1], .8), shut=True)
    piece("Eye", "Iris", iris, pivot=(0, 0, 0), kind="glow")

    # the slit follows the dish; the game makes it wider
    v, f = [], []
    for i in range(17):
        y = -1 + i / 8
        w = .20 * (1 - y * y) ** .8 + .004
        for x in (-w, w):
            q = min(math.hypot(x, .80 * y), 1)
            v.append((r0 * x, r0 * .80 * y, dish(q) + .022))
        if i:
            k = 2 * i
            f.append((k - 2, k - 1, k + 1, k))
    piece("Eye", "Slit", K.Mesh(v, f, [(5, 3, 12)] * len(f)), pivot=(0, 0, 0), kind="glow")

    # the clear skin over it, and the lights that lie on that: a window and a small one opposite, bent with the ball
    al2 = [A0 + .05, A0 - .08, .28, .14]
    n = 28
    piece("Eye", "Clear", net([[at(a, math.tau * q / n, R * (1.004 + .035 * (1 - a / A0) if a < A0 else 1.004)) for q in range(n)] for a in al2], lambda i, q: (255, 255, 255), lambda p: p, shut=True), pivot=(0, 0, 0))
    v, f = [], []
    for cx, cy, w, h, panes in ((-.20, .24, .13, .17, 1), (.20, -.25, .06, .05, 1)):
        for px in range(panes):
            for py in range(panes):
                x0, x1 = cx - w / 2 + w * px / panes + .008 * (px > 0), cx - w / 2 + w * (px + 1) / panes - .008 * (px < panes - 1)
                y0, y1 = cy - h / 2 + h * py / panes + .008 * (py > 0), cy - h / 2 + h * (py + 1) / panes - .008 * (py < panes - 1)
                e = min(x1 - x0, y1 - y0) * .28
                ring = [(x0 + e, y0), (x1 - e, y0), (x1, y0 + e), (x1, y1 - e), (x1 - e, y1), (x0 + e, y1), (x0, y1 - e), (x0, y0 + e)]
                k = len(v)
                v += [(x, y, math.sqrt((R * 1.05) ** 2 - x * x - y * y)) for x, y in ring]
                f.append(tuple(range(k, k + 8)))
    piece("Eye", "Shine", K.Mesh(v, f, [(255, 255, 255)] * len(f)), pivot=(0, 0, 0), kind="glow")

    # the lids: rows of blocks bent round the ball, their edge (at the height of the middle) a wet, dark rim. The lower one is the upper one upside down
    def lid(rows, seed):
        rl = np.random.default_rng(seed)
        m = K.Mesh()
        on = lambda th, ph, r: (r * math.sin(ph), r * math.cos(ph) * math.sin(th), r * math.cos(ph) * math.cos(th))      # noqa: E731   th = up from the edge, ph = to the side
        sun = np.array((-.38, .72, .58)) / np.linalg.norm((-.38, .72, .58))

        def face(pts, base, k0=.42):
            c0 = np.mean(pts, 0)
            nn = np.cross(np.subtract(pts[1], pts[0]), np.subtract(pts[2], pts[0]))
            nn = nn / max(np.linalg.norm(nn), 1e-9)
            return nn, tuple(float(np.clip(b * (k0 + (1.12 - k0) * np.clip(.5 + .5 * (nn @ sun), 0, 1) ** 1.2), 0, 255)) for b in base), c0

        def solid(th0, th1, ph0, ph1, r1, base, bevel):
            mid = np.array(on((th0 + th1) / 2, (ph0 + ph1) / 2, (R + r1) / 2))
            low = [on(t, p, R * 1.012) for t, p in ((th0, ph0), (th0, ph1), (th1, ph1), (th1, ph0))]
            edge = [on(t, p, r1 - bevel) for t, p in ((th0, ph0), (th0, ph1), (th1, ph1), (th1, ph0))]
            bt, bp = bevel / r1, bevel / r1
            top = [on(t, p, r1) for t, p in ((th0 + bt, ph0 + bp), (th0 + bt, ph1 - bp), (th1 - bt, ph1 - bp), (th1 - bt, ph0 + bp))]
            v_ = low + edge + top
            for q in [(8, 9, 10, 11), (0, 3, 2, 1)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4 + i, 4 + (i + 1) % 4, 8 + (i + 1) % 4, 8 + i) for i in range(4)]:
                pts = [v_[i] for i in q]
                nn, col, c0 = face(pts, base)
                if nn @ (c0 - mid) < 0:
                    pts = pts[::-1]
                    nn, col, c0 = face(pts, base)
                m.add(pts, [(0, 1, 2, 3)], [col])
        for i, (t0, t1, n_, out) in enumerate(rows):
            cuts = np.linspace(-1.34, 1.34, n_ + 1) + np.r_[0, rl.uniform(-.06, .06, n_ - 1), 0]
            for a, b in zip(cuts, cuts[1:]):
                base = np.array(((74, 46, 168), (88, 56, 196), (70, 42, 158), (96, 64, 206))[rl.integers(4)]) * (1.05 if i == 0 else .92)
                solid(t0, t1, a, b, R * (out + rl.uniform(-.05, .07)), base, .035)
            for a, b in zip(np.linspace(-1.36, 1.36, 7), np.linspace(-1.36, 1.36, 7)[1:]):    # under the gaps
                solid(t0 - .02 * (i > 0), t1 + .02, a, b, R * 1.09, (34, 18, 84), .01)
        for a, b in zip(np.linspace(-1.36, 1.36, 13), np.linspace(-1.36, 1.36, 13)[1:]):          # the wet rim that lies on the ball
            solid(-.065, .03, a, b, R * 1.10, (126, 44, 96), .02)
        return m
    piece("Eye", "LidTop", lid(((0, .40, 5, 1.27), (.40, .84, 4, 1.36), (.84, 1.45, 4, 1.30)), 3), pivot=(0, 0, 0))
    piece("Eye", "LidLow", lid(((0, .36, 6, 1.20), (.36, .80, 5, 1.27), (.80, 1.40, 4, 1.22)), 4), pivot=(0, 0, 0))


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
