"""The set of the Frozen Hydra (src/client/Cine/BossWays/FrozenHydra.luau): a gorge of black basalt, its columns stand in rows like the pipes of an organ, snow on them; at its end a waterfall that
froze as it fell, clear in the middle, so that one sees what moves behind it. Its sign is a frozen pillar with three crowns, each with a light of its own. FrozenHydraSheet is a piece of that ice close to
the lens, which cracks from three places. Its home is the hall behind the waterfall. The lens looks toward -Z, the ground is y 0."""
import json
import os

import numpy as np

import boss_kit as B

F, T, S = B.F, B.T, B.S
F.section(8)
for name, c in dict(Black=(12, 18, 40), Rock=(20, 30, 60), RockM=(30, 44, 80), RockL=(48, 68, 110), Ice=(38, 84, 138), IceM=(66, 124, 178), IceL=(122, 184, 222), IceD=(20, 50, 98), Rime=(172, 218, 240), Snow=(202, 228, 244), SnowL=(234, 246, 253),
                    Clear=(96, 168, 214), ClearL=(150, 208, 238)).items():
    F.tone(name, c)
TALL = 17
HEADS = ("", "L", "R")


def body():
    """FrozenHydraBody with a place on each of its three crowns: Crown, CrownL, CrownR (the stroke goes to all three); the ice of a crown is a part of its own (Crown__Head ...), so that it can stay
    white while the head is dark"""
    B.body("FrozenHydra", TALL, crown=("HeadGlow", "HeadLGlow", "HeadRGlow"))
    plain = T.MODELS["FrozenHydraBody"]
    info = {p["name"]: p for p in json.load(open(os.path.join(B.ROOT, "assets", "models", "BeastsBoss", "FrozenHydra.json"), encoding="utf-8"))["parts"]}

    def build():
        m = plain()
        beast = B.creature("FrozenHydra")
        unit = np.array(info["HeadL"]["pivot_roblox"]) - info["Head"]["pivot_roblox"]
        unit = TALL * abs(unit[0]) / abs(beast.HEADS["L"][0][0])          # studs a unit of the creature's script
        for t in HEADS:
            at, down, yaw, tilt, k, _, _, _, lean = beast.HEADS[t]
            R = beast.turn(z=yaw) @ beast.turn(x=down) @ beast.turn(y=tilt)
            up, foot = (R @ beast.turn(x=lean - down))[:, 2], R @ np.array((0, .4, 4.9)) * k
            i = next(i for i, q in enumerate(m.raw) if q[0] == "P__Head" + t)
            _, v, f, c, n = m.raw[i]
            rel = (v - np.array(info["Head" + t]["pivot_roblox"]) * TALL) / unit
            on = ((rel * (-1, 1, 1))[:, (0, 2, 1)] - foot) @ up > -.6
            f = np.asarray(f)
            crown = on[f].all(1)
            m.raw[i] = ["P__Head" + t, v, f[~crown], c, n]
            m.raw.append(["Crown__Head" + t, v, f[crown], c, n])
            v = np.concatenate([q[1] for q in m.raw if q[0] == "GlowCrown__Head" + t])
            p = v[v[:, 1].argmax()] + (0, 5, 0)
            m.raw.append(["Mk__Head%s__Crown%s" % (t, t)] + B.grain(p))
        return m
    build.__name__ = "FrozenHydraBody"
    T.model(build)


body()
B.sign("FrozenHydra", 74, {"GlowKing": slice(0, 7), "GlowRoar": slice(7, 16), "GlowWatch": slice(16, 23)})       # sign_FrozenHydra.SEATS: the lights in this order


# ------------------------------------------------------------------------------------------------ the gorge

@T.model
def FrozenHydraCliff():
    """one side of the gorge, it looks toward +X: three rows of great calm slabs, each row higher than the one before it, a line of snow on the lower ones"""
    m = F.Set("FrozenHydraCliff", grow=1.1, reach=30)
    g = m.cubes(5, (-60, -10, -140), (10, 235, 130))
    x, y, z = g.X, g.Y, g.Z
    r = np.random.default_rng(6)
    for row, (x0, x1, lo, hi) in enumerate(((-15, 10, 18, 58), (-35, -10, 92, 142), (-60, -30, 190, 232))):
        at = -140 - r.uniform(0, 20)
        while at < 130:
            wide = 5 * round(r.uniform(6, 11))
            high, step = 5 * round(r.uniform(lo, hi) / 5), 5 * r.integers(0, 3)
            if row or r.random() > .45:
                on = (z >= at) & (z < at + wide) & (x > x0) & (x < x1 - step) & (y < high)
                g.put(("Rock", "Black", "Rock", "RockM")[r.integers(0, 4)], on)
                g.put("Snow", on & (y > high - 5) & (row < 2))
            at += wide
    return m


def columns(x, seed, size=8):
    k = np.floor(x / size).astype(int)
    return k, T.K.hash3(k, 0 * k, 0 * k, seed), T.K.hash3(k, 0 * k + 1, 0 * k, seed)


@T.model
def FrozenHydraFall():
    """the frozen waterfall: broad strands of ice 180 high, its lip, a mound at its foot; the middle (Pane, 104 wide) is clear, a hollow lies behind it. 0 = the middle of its foot"""
    m = F.Set("FrozenHydraFall", grow=1.06, reach=24)
    g = m.cubes(4, (-112, -4, -124), (112, 196, 24))
    x, y, z = g.X, g.Y, g.Z
    k, a, b = columns(x, 21, 16)
    side = np.abs(x) > 54
    front = 4 * np.round((5 * a - 1 + 5 * np.clip((np.abs(x) - 48) / 60, 0, 1) + 2.6 * (y > 156) + 3.2 * np.exp(-np.maximum(y, 0) / 16)))
    top = 176 + 14 * (b - .5) - .02 * np.abs(x)
    pick = (T.K.hash3(k, 0 * k, 0 * k, 4) * 3).astype(int)
    solid = side & (y < top) & (z < front) & (z > -30)
    lip = ~side & (y > 146 + 10 * a) & (y < top) & (z < front + 4) & (z > -30)
    foot = ~side & (y < 5 + 5 * b) & (z < front + 4) & (z > -8)
    for i, n in enumerate(("Ice", "IceD", "Ice")):
        g.put(n, (solid | lip | foot) & (pick == i))
    g.put("IceM", (solid | lip) & (T.K.noise(x / 9, y / 90, 0 * x, 6) > .7))
    g.put("Rime", g.top() & ((y < 34) | (y > 158)))
    g.put("Black", (z < -116) & (y < 172) & (np.abs(x) < 108) | (np.abs(x) > 100) & (y < 172) & (z < -28) | (np.abs(x) < 108) & (y > 160) & (y < 172) & (z < -28))      # the rock round the hollow, and its roof
    q = m.cubes(4, (-60, -4, -8), (60, 164, 12), "Pane")
    k, a, b = columns(q.X, 21, 16)
    f = 4 * np.round(1.4 * a)
    pane = (np.abs(q.X) < 56) & (q.Y < 160) & (q.Z < f) & (q.Z > f - 4.1)
    q.put("Clear", pane)
    q.put("ClearL", pane & (T.K.noise(q.X / 7, q.Y / 70, 0 * q.X, 9) > .72))
    return m


@T.model
def FrozenHydraPool():
    """the frozen river: black ice with snow blown over it, blocks along its banks"""
    r = np.random.default_rng(14)
    m = F.Set("FrozenHydraPool", studs=5, grow=1.08, reach=14)
    lo, hi, cell = (-90, -110), (90, 170), 2.5
    g = m.cubes(cell, (lo[0], -5, lo[1]), (hi[0], 15, hi[1]))
    x, z = np.meshgrid(lo[0] + (np.arange(g.n[0]) + .5) * cell, lo[1] + (np.arange(g.n[2]) + .5) * cell, indexing="ij")
    dice, edge = F.slabs(x, z, (30, 60), (26, 48), 17)
    high = np.where(dice[..., 0] > .9, cell, 0.0)
    key = np.array(("IceD", "Rock", "IceD", "Ice"), object)[(dice[..., 1] * 4).astype(int)]
    bank = np.abs(x) - 50 - 12 * (T.K.noise(0 * x, 0 * x, z / 22, 3) - .5)
    drift = T.K.noise(np.floor(x / 5) / 6, 0 * x, np.floor(z / 5) / 8, 18) + np.clip(bank / 40, 0, .5) > .66
    key[drift] = "Snow"
    high[drift] = np.maximum(high[drift], cell * np.floor(1 + np.clip(bank[drift] / 12, 0, 3)))
    high[(np.hypot(x, z) < 26)] = 0
    F.land(g, high, key)
    for i in range(6):
        s = (-1, 1)[i % 2]
        c = np.array((s * r.uniform(60, 76), r.uniform(-90, 60)))
        w, h = r.uniform(10, 16), r.uniform(6, 13)
        g.put(("Rock", "Black", "RockM")[i % 3], g.box((c[0] - w, -5, c[1] - w), (c[0] + w, h, c[1] + w)))
        g.put("Snow", g.box((c[0] - w, h - cell, c[1] - w), (c[0] + w, h, c[1] + w)))
    return m


@T.model
def FrozenHydraStump():
    """what is left of the fall in the middle once it has burst: teeth of ice, the lowest before it"""
    m = F.Set("FrozenHydraStump", grow=1.1, reach=16)
    g = m.cubes(4, (-60, -4, -12), (60, 40, 16))
    x, y, z = g.X, g.Y, g.Z
    k, a, b = columns(x, 25)
    high = 4 + 26 * a ** 2 * np.clip((np.abs(x) - 12) / 30, .1, 1)
    on = (y < high) & (np.abs(z - 8 * (b - .5)) < 6)
    F.blocks(g, on, ("Ice", "IceM", "IceD"), 8, 3)
    g.put("Rime", g.top())
    return m


@T.model
def FrozenHydraShard():
    """a piece of the fall as it flies"""
    m = F.Set("FrozenHydraShard", grow=1.1, reach=8)
    g = m.cubes(2.5, (-15, -20, -5), (15, 20, 5))
    on = g.poly([(-9, -16), (4, -20), (12, -6), (9, 12), (1, 20), (-10, 10), (-14, -4)], -5, 5)
    F.blocks(g, on, ("IceM", "IceL", "Ice"), 11, 3)
    g.put("Rime", on & (g.Z > 2.5) & (T.K.noise(g.X / 9, g.Y / 9, 0 * g.X, 2) > .5))
    return m


# ------------------------------------------------------------------------------------------------ the ice close to the lens

STARTS = (((-40, 9), (-31, 20), (-22, 18), (-14, 29), (-4, 27), (0, 33)), ((38, 58), (29, 51), (25, 41), (14, 42), (8, 34), (0, 33)), ((22, -2), (19, 8), (10, 12), (12, 21), (3, 25), (0, 33)))
STEPS = 5                                                                # pieces of each crack


@T.model
def FrozenHydraSheet():
    """clear ice 120 wide and 76 high (Pane), strands before it; three cracks run through it (GlowA1 .. A5, B, C), from three places to the same middle"""
    m = F.Set("FrozenHydraSheet", grow=1.05, reach=14)
    q = m.cubes(2.5, (-65, -10, -7.5), (65, 80, 7.5), "Pane")
    k, a, b = columns(q.X, 31, 10)
    f = 2.5 * np.round(2.4 * a - 1)
    pane = (q.Z < f) & (q.Z > f - 2.6)
    q.put("Clear", pane)
    q.put("ClearL", pane & (T.K.noise(q.X / 5, q.Y / 30, 0 * q.X, 9) > .68))
    g = m.cubes(2.5, (-65, -10, -10), (65, 80, 12.5))
    x, y, z = g.X, g.Y, g.Z
    k, a, b = columns(x, 31, 10)
    c = np.floor(x / 10) * 10 + 5
    w = 2.6 + 2.4 * b
    on = (np.abs(x - c) < w) & (np.abs(c) > 34) & (z < 10) & (z > -5)
    on |= (np.abs(x - c) < 2.6) & (y > 66 - 14 * a) & (z < 7.6) & (z > -2.6)
    on |= (y < -2.5 + 5 * a) & (z > -5) & (z < 12)
    F.blocks(g, on, ("Ice", "IceM", "IceD", "IceM"), 10, 5)
    g.put("IceL", on & (T.K.noise(x / 5, y / 24, z / 5, 6) > .64))
    g.put("Snow", g.top() & (y < 10))
    e = m.cubes(1.25, (-46.25, -5, -10), (46.25, 65, 11.25), at=(0, 0, .6))
    x, y = e.X, e.Y
    front = 2.5 * np.round(2.4 * T.K.hash3(np.floor(x / 10).astype(int), 0, 0, 31) - 1)
    skin = (e.Z < front + 1.3) & (e.Z > front - 1.3)
    r = np.random.default_rng(5)
    for n, line in zip("ABC", STARTS):
        for i, (p, z_) in enumerate(zip(line, line[1:])):
            p, z_ = np.array(p, float), np.array(z_, float)
            d = z_ - p
            nn = np.array((-d[1], d[0])) / np.linalg.norm(d)
            near = np.full(x.shape, 1e9)
            bits = [(p, p + d * .5 + nn * r.uniform(-2, 2)), (p + d * .5, z_), (p + d * .3, p + d * .5 + nn * r.choice((-1, 1)) * r.uniform(6, 13))]
            for j, (u, v) in enumerate(bits):
                h = v - u
                t = np.clip(((x - u[0]) * h[0] + (y - u[1]) * h[1]) / (h @ h), 0, 1)
                near = np.minimum(near, np.hypot(x - u[0] - t * h[0], y - u[1] - t * h[1]) + (.5 + .7 * t if j == 2 else 0))
            e.put("Glow%s%d" % (n, i + 1), skin & (near < 1.05) & (e.a == 0))
    return m


# ------------------------------------------------------------------------------------------------ its home

@T.model
def FrozenHydraHall():
    """the floor of the hall: great dark slabs, a way of ice up the middle"""
    m = F.Set("FrozenHydraHall", studs=5, grow=1.1, reach=14)
    lo, hi, cell = (-200, -120), (200, 160), 5
    g = m.cubes(cell, (lo[0], -10, lo[1]), (hi[0], 15, hi[1]))
    x, z = np.meshgrid(lo[0] + (np.arange(g.n[0]) + .5) * cell, lo[1] + (np.arange(g.n[2]) + .5) * cell, indexing="ij")
    dice, _ = F.slabs(x, z, (40, 70), (40, 70), 6)
    high, key = np.where(dice[..., 0] > .7, cell, 0.0), np.where(dice[..., 1] > .5, "Rock", "Black").astype(object)
    ice = np.abs(x) < 40
    high[ice], key[ice] = 0, "IceD"
    F.land(g, high, key)
    return m


@T.model
def FrozenHydraPier():
    """a great plain pillar of the hall, 48 wide and 300 high, in four long blocks"""
    m = F.Set("FrozenHydraPier", grow=1.4, reach=40)
    g = m.cubes(6, (-30, 0, -30), (30, 300, 30))
    x, y, z = np.abs(g.X), g.Y, np.abs(g.Z)
    for i, (y0, y1, w) in enumerate(((0, 24, 30), (24, 108, 24), (108, 204, 21), (204, 300, 24))):
        on = (np.maximum(x, z) < w) & (y >= y0) & (y < y1)
        g.put(("Rock", "Black", "Rock", "Black")[i], on)
        g.put("RockM", on & (y > y1 - 6) & (i < 3))
    return m


@T.model
def FrozenHydraMouth():
    """the way out of the hall: a frame of great black slabs, 300 wide and 230 high inside, through which one sees the falling water. 0 = the middle of its foot"""
    m = F.Set("FrozenHydraMouth", grow=1.1, reach=40)
    g = m.cubes(10, (-300, 0, -20), (300, 400, 20))
    x, y, z = g.X, g.Y, g.Z
    k = np.floor(x / 50).astype(int)
    a = T.K.hash3(k, 0 * k, 0 * k, 13)
    low = np.where(np.abs(x) < 150, 236 - 20 * np.floor(np.abs(x) / 50) - 10 * np.round(2 * a), 0)
    on = (y > low) & (z < 20 - 10 * np.round(1.4 * a))
    for i, n in enumerate(("Black", "Rock")):
        g.put(n, on & ((k % 2 == 0) == (i == 0)))
    return m


@T.model
def FrozenHydraChain():
    """what is left of the chain that held it: five links as long as a boat, hanging from y 0 down, the last one torn open"""
    m = B.Raw("FrozenHydraChain")
    sign = B.importlib.import_module("sign_FrozenHydra")
    rows = []
    for i in range(5):
        q = sign.link(np.array((0, 0, -2.6 - 4.4 * i)), S.turn(0, 0, 90 * (i % 2) + 20))
        rows += q[1:] if i == 4 else q
    m.raw.append(["", *B.flat(sign.paint(rows, 3.4, 1, {**sign.TONES, "deep": (58, 104, 160)})["Ice"])])
    return m
