"""The set of the Frozen Hydra (src/client/Cine/BossWays/FrozenHydra.luau): a gorge of black basalt, its columns stand in rows like the pipes of an organ, snow on them; at its end a waterfall that
froze as it fell, clear in the middle, so that one sees what moves behind it. Its sign is a frozen pillar with three crowns, each with a light of its own. FrozenHydraSheet is a piece of that ice close to
the lens, which cracks from three places. Its home is the hall behind the waterfall. The lens looks toward -Z, the ground is y 0."""
import math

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
    """FrozenHydraBody with a place on each of its three crowns: Crown, CrownL, CrownR (the stroke goes to all three)"""
    B.body("FrozenHydra", TALL, crown=("HeadGlow", "HeadLGlow", "HeadRGlow"))
    plain = T.MODELS["FrozenHydraBody"]

    def build():
        m = plain()
        for t in HEADS:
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
    """one side of the gorge, it looks toward +X; rows of square columns, each row higher than the one before it, snow on their heads, ice hanging from some"""
    m = F.Set("FrozenHydraCliff", grow=1.04, reach=26)
    g = m.cubes(5, (-60, -10, -140), (10, 230, 130))
    x, y, z = g.X, g.Y, g.Z
    row, col = np.floor(-x / 10).astype(int), np.floor(z / 10).astype(int)
    h = T.K.hash3(row + 9, 0 * row, col + 40, 3)
    base = np.interp(row, (-1, 0, 1, 2, 3, 4, 5), (12, 46, 92, 136, 176, 206, 224))
    high = base + 34 * (h - .5)
    on = (y < high) & ((row > 0) | (T.K.hash3(col, 1, 0, 5) > .38 + .3 * (row < 0)))
    F.blocks(g, on, ("Rock", "Black", "RockM", "Rock"), 10, 2)
    edge = on & ((np.floor(z / 5).astype(int) % 2 == 0) & (T.K.hash3(col, row, 0, 8) > .55))
    g.put("RockM", edge & g.has("Rock"))
    top = g.top() & on
    g.put("Snow", top & (y > 0))
    g.put("SnowL", top & (h > .6) & (y > 0))
    hang = (y < high) & (y > high - 14 - 40 * T.K.hash3(col, row, 2, 11)) & (T.K.hash3(col, row, 1, 12) > .74)     # what froze as it ran down
    g.put("Ice", on & hang)
    g.put("IceL", on & hang & (y > high - 12))
    g.put("SnowL", top & (h > .6) & (y > 0))
    return m


def columns(x, seed, size=8):
    k = np.floor(x / size).astype(int)
    return k, T.K.hash3(k, 0 * k, 0 * k, seed), T.K.hash3(k, 0 * k + 1, 0 * k, seed)


@T.model
def FrozenHydraFall():
    """the frozen waterfall: strands of ice 180 high, its lip, a mound at its foot; the middle (Pane, 96 wide) is clear, a hollow lies behind it. 0 = the middle of its foot"""
    m = F.Set("FrozenHydraFall", grow=1.06, reach=24)
    g = m.cubes(4, (-112, -4, -84), (112, 196, 24))
    x, y, z = g.X, g.Y, g.Z
    k, a, b = columns(x, 21)
    side = np.abs(x) > 48 + 6 * (b - .5)
    front = 4 * np.round((6 * a - 2 + 5 * np.clip((np.abs(x) - 48) / 60, 0, 1) + 2.6 * (y > 150) + 3.2 * np.exp(-np.maximum(y, 0) / 16)))
    top = 176 + 14 * (b - .5) - .02 * np.abs(x)
    keys = ("Ice", "IceM", "IceD", "IceM")
    pick = (T.K.hash3(k, np.floor((y + 40 * a) / 34).astype(int), 0 * k, 4) * 4).astype(int)
    solid = side & (y < top) & (z < front) & (z > -30)
    lip = ~side & (y > 134 + 12 * a) & (y < top) & (z < front + 4) & (z > -30)
    foot = ~side & (y < 8 + 10 * b) & (z < front + 4) & (z > -8)
    thin = ~side & (k % 3 == 0) & (np.abs(x - 8 * k - 4) < 4.1) & (z > -2) & (z < 6)
    hang = thin & (y > 134 - 74 * a - 14) | thin & (y < 14 + 40 * b * (np.abs(x) > 24))
    for i, n in enumerate(keys):
        g.put(n, (solid | lip | foot | hang) & (pick == i))
    bright = (solid | lip | hang) & (T.K.noise(x / 6, y / 40, 0 * x, 6) > .62)
    g.put("IceL", bright)
    g.put("Snow", g.top() & ((y < 34) | (y > 158)))
    g.put("Black", (z < -76) & (y < 172) & (np.abs(x) < 108) | (np.abs(x) > 100) & (y < 172) & (z < -28) | (np.abs(x) < 108) & (y > 156) & (y < 172) & (z < -28))      # the rock round the hollow, and its roof
    q = m.cubes(4, (-56, -4, -8), (56, 152, 12), "Pane")
    k, a, b = columns(q.X, 21)
    f = 4 * np.round(1.4 * a)
    pane = (np.abs(q.X) < 52) & (q.Y < 150) & (q.Z < f) & (q.Z > f - 4.1)
    q.put("Clear", pane)
    q.put("ClearL", pane & (T.K.noise(q.X / 5, q.Y / 46, 0 * q.X, 9) > .66))
    return m


@T.model
def FrozenHydraPool():
    """the frozen river: black ice with snow blown over it, blocks along its banks"""
    r = np.random.default_rng(14)
    m = F.Set("FrozenHydraPool", studs=5, grow=1.08, reach=14)
    lo, hi, cell = (-90, -110), (90, 170), 2.5
    g = m.cubes(cell, (lo[0], -5, lo[1]), (hi[0], 15, hi[1]))
    x, z = np.meshgrid(lo[0] + (np.arange(g.n[0]) + .5) * cell, lo[1] + (np.arange(g.n[2]) + .5) * cell, indexing="ij")
    dice, edge = F.slabs(x, z, (16, 36), (14, 30), 17)
    high = np.where(dice[..., 0] > .9, cell, 0.0)
    key = np.array(("IceD", "Rock", "IceD", "Ice"), object)[(dice[..., 1] * 4).astype(int)]
    bank = np.abs(x) - 50 - 12 * (T.K.noise(0 * x, 0 * x, z / 22, 3) - .5)
    drift = T.K.noise(np.floor(x / 5) / 6, 0 * x, np.floor(z / 5) / 8, 18) + np.clip(bank / 40, 0, .5) > .66
    key[drift] = "Snow"
    high[drift] = np.maximum(high[drift], cell * np.floor(1 + np.clip(bank[drift] / 12, 0, 3)))
    high[(np.hypot(x, z) < 26)] = 0
    F.land(g, high, key)
    for i in range(16):
        s = (-1, 1)[i % 2]
        c = np.array((s * r.uniform(52, 80), r.uniform(-90, 90)))
        w, h = r.uniform(4, 9), r.uniform(5, 14)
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
    """the floor of the hall: heads of basalt columns like tiles, ice between them, a way of ice up the middle"""
    m = F.Set("FrozenHydraHall", studs=5, grow=1.08, reach=14)
    lo, hi, cell = (-180, -120), (180, 160), 5
    g = m.cubes(cell, (lo[0], -10, lo[1]), (hi[0], 30, hi[1]))
    x, z = np.meshgrid(lo[0] + (np.arange(g.n[0]) + .5) * cell, lo[1] + (np.arange(g.n[2]) + .5) * cell, indexing="ij")
    i, k = np.floor(x / 10).astype(int), np.floor(z / 10).astype(int)
    h = T.K.hash3(i, 0 * i, k, 6)
    out = np.clip((np.abs(x) - 60) / 110, 0, 1)
    high = cell * np.floor(h * 1.9 + 4.6 * out * h)
    key = np.array(("Rock", "RockM", "Black", "Rock"), object)[(T.K.hash3(i, 0 * i + 1, k, 7) * 4).astype(int)]
    ice = np.abs(x) < 34 + 12 * (T.K.noise(0 * x, 0 * x, z / 30, 8) - .5)
    high[ice], key[ice] = 0, "IceD"
    key[ice & (T.K.hash3(i, 0 * i, k, 12) > .6)] = "Ice"
    snow = (high > 0) & (T.K.hash3(i, 0 * i + 2, k, 9) > .55)
    F.land(g, high, key)
    g.put("Snow", g.top() & snow[:, None, :])
    g.put("IceL", g.top() & (high > 0)[:, None, :] & ~snow[:, None, :] & (T.K.hash3(i, 0 * i + 3, k, 9) > .7)[:, None, :])
    return m


@T.model
def FrozenHydraPier():
    """a pillar that grew from above and from below until it met, 170 high, light in its waist"""
    m = F.Set("FrozenHydraPier", grow=1.2, reach=26)
    g = m.cubes(4, (-28, 0, -28), (28, 172, 28))
    x, y, z = g.X, g.Y, g.Z
    i, k = np.floor(x / 8).astype(int), np.floor(z / 8).astype(int)
    h = T.K.hash3(i, 0 * i, k, 2)
    r = np.hypot(np.floor(x / 8) * 8 + 4, np.floor(z / 8) * 8 + 4)
    on = (r < 9) | (y < 92 * np.exp(-r / 13) * (.7 + .8 * h)) & (r < 30) | (y > 172 - 120 * np.exp(-r / 14) * (.7 + .8 * h)) & (r < 30)
    F.blocks(g, on, ("Ice", "IceM", "IceD", "IceM"), 8, 4)
    g.put("IceL", on & (T.K.noise(x / 5, y / 30, z / 5, 5) > .62))
    g.put("Snow", g.top() & (y < 100))
    vein = (np.abs(x) < 2.1) & (z > 3.9) & (z < 8.1) & (y > 50) & (y < 118)
    g.cut(vein)
    q = m.cubes(4, (-28, 0, -28), (28, 172, 28), at=(0, 0, -1.6))
    q.put("GlowVein", (np.abs(q.X) < 2.1) & (q.Z > 3.9) & (q.Z < 8.1) & (q.Y > 50) & (q.Y < 118))
    return m


@T.model
def FrozenHydraMouth():
    """the way out of the hall: an arch of black columns that hang down like the pipes of an organ, ice at their ends; the water falls behind it. 0 = the middle of its foot"""
    m = F.Set("FrozenHydraMouth", grow=1.05, reach=30)
    g = m.cubes(5, (-200, -5, -20), (200, 210, 20))
    x, y, z = g.X, g.Y, g.Z
    k, row = np.floor(x / 10).astype(int), np.floor(z / 10).astype(int)
    h = T.K.hash3(k, row, 0 * k, 13)
    arch = 132 * np.sqrt(np.clip(1 - (np.abs(k * 10 + 5) / 118.0) ** 2, 0, 1))
    low = arch - 30 * (h - .35) + 9 * (1 - row)
    on = (y > np.where(np.abs(k * 10 + 5) < 116, low, -5)) & (y < 205)
    F.blocks(g, on, ("Black", "Rock", "Black", "RockM"), 10, 2)
    tip = on & (y < low + 10) & (np.abs(x) < 116)
    g.put("Ice", tip)
    g.put("IceL", tip & (y < low + 5))
    ice = (np.abs(x - k * 10 - 5) < 2.6) & (y > low - 26 * T.K.hash3(k, row, 1, 14)) & (y < low + 5) & (np.abs(x) < 112) & (np.abs(z - row * 10 - 5) < 2.6) & (h > .4)
    g.put("Rime", ice)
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
