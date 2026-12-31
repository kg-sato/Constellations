"""The set of the Radiant Llama (src/client/Cine/BossWays/RadiantLlama.luau): the highest peak over a sea of clouds, on it the gate of the sunrise. Steps of cloud build themselves before it; its
home is the terrace of the sunrise. Its mane is taken apart here into its ten rays (RayL1 at the top ... RayL5, RayR1 ... RayR5, all on Mane), so that the film can open them like a fan. The
lens looks toward -Z, the ground is y 0."""
import math

import numpy as np

import boss_kit as B

F, T, S = B.F, B.T, B.S
F.section(16)
for name, c in dict(Stone=(104, 52, 78), StoneM=(134, 68, 88), StoneL=(176, 98, 104), StoneD=(70, 34, 66), Rose=(206, 124, 122), RoseL=(236, 168, 150), Cream=(255, 220, 190), Gold=(230, 148, 52), GoldL=(255, 210, 120), Night=(60, 36, 84),
                    NightL=(92, 54, 112)).items():
    F.tone(name, c)
T.paint("cloud", (168, 140, 204), (255, 250, 255))
T.paint("cloud2", (190, 150, 206), (255, 255, 255))
TALL = 15
RAYS = (36, 57, 78, 99, 120)                                            # degrees from the top (tools/art/beasts_boss/RadiantLlama.py, mane)

B.body("RadiantLlama", TALL)
B.sign("RadiantLlama", 60)
_whole = T.MODELS["RadiantLlamaBody"]


@T.model
def RadiantLlamaBody():
    m = _whole()
    root = np.array((0, 4.19, -.897)) * TALL                              # where the rays meet
    way = {("L" if s > 0 else "R") + str(i + 1): np.array((-s * math.sin(math.radians(a)), math.cos(math.radians(a)), .36 * math.sin(math.radians(a)) + .06 * i)) for s in (1, -1) for i, a in enumerate(RAYS)}
    names, lines = list(way), np.array([w / np.linalg.norm(w) for w in way.values()])
    out = []
    for name, v, f, c, n in m.raw:
        if not name.endswith("__Mane") or name.startswith(("At", "Mk")):
            out.append([name, v, f, c, n])
            continue
        q = v[f].mean(1) - root
        t = np.maximum(q @ lines.T, 0)
        near = np.linalg.norm(q[:, None] - t[..., None] * lines[None], axis=2).argmin(1)
        for k, ray in enumerate(names):
            g = f[near == k]
            if len(g):
                used, back = np.unique(g, return_inverse=True)
                out.append([name.replace("__Mane", "__Ray" + ray), v[used], back.reshape(-1, 3), c[used], n[used]])
    for ray in names:
        out.append(["At__Ray%s__Mane" % ray] + B.grain(root))
    out.append(["Mk__Head__Crown"] + B.grain(np.array((0, 6.55, -1.95)) * TALL))
    out.append(["Mk__Mane__Heart2"] + B.grain(root))
    m.raw = out
    return m


# ------------------------------------------------------------------------------------------------ the peak, the clouds

@T.model
def RadiantLlamaPeak():
    """the top of the highest mountain: broken blocks below, cut steps above, a stair in front; the gate stands on its flat top, y 27; the stair runs down to y 0 at z 84"""
    m = F.Set("RadiantLlamaPeak", studs=0, grow=1.2, reach=22)
    s = 3
    g = m.cubes(s, (-108, -45, -96), (108, 30, 96))
    x, y, z = g.X, g.Y, g.Z
    ax = np.abs(x)
    r = np.maximum(ax * .92, np.abs(z + 6) * 1.05)
    col = T.K.noise(np.floor(x / 15) * .8, 0 * x, np.floor(z / 15) * .8, 3)
    rough = r < 44 + (27 - y) * (.62 + .5 * col) + 9 * (T.K.hash3(np.floor(x / 18).astype(int), np.floor(y / 12).astype(int), np.floor(z / 18).astype(int), 5) - .5)
    F.blocks(g, rough & (y < 15), ("Stone", "StoneD", "StoneM", "Stone"), 14, 3)
    for i, (h0, h1, w) in enumerate(((9, 15, 56), (15, 21, 49), (21, 27, 42))):                              # the cut steps
        on = (ax < w) & (np.abs(z + 6) < w * .86) & (y > h0) & (y < h1)
        F.blocks(g, on, ("StoneM", "StoneL"), 21, i)
        g.put("Gold" if i == 2 else "StoneL", on & (y > h1 - 3) & ((ax > w - 3) | (np.abs(z + 6) > w * .86 - 3)))
    for i in range(10):                                                 # the stair and its two cheeks
        z0 = 30 + 6 * i
        on = (ax < 15) & (y < 27 - 3 * i) & (y > -40) & (z > z0 - 6) & (z < z0 + 3)
        g.put("Rose", on)
        g.put("RoseL", on & (y > 24 - 3 * i))
        cheek = (ax > 15) & (ax < 21) & (y < 30 - 3 * i) & (y > -40) & (z > z0 - 6) & (z < z0 + 3)
        g.put("StoneM", cheek)
        g.put("Gold", cheek & (y > 27 - 3 * i))
    return m


@T.model
def RadiantLlamaFar():
    """a summit far off that looks out of the clouds, no more than its outline"""
    m = F.Set("RadiantLlamaFar", grow=1.0, reach=30)
    g = m.cubes(9, (-117, -18, -54), (117, 126, 54))
    x, y, z = g.X, g.Y, g.Z
    for cx, h, w, k in ((0, 118, 60, "Night"), (-54, 68, 48, "NightL"), (50, 82, 46, "Night"), (88, 40, 34, "NightL")):
        step = np.floor((y + 18) / 18) * 18
        on = (np.abs(x - cx) < w * (1 - step / (h + 18)) + 5) & (np.abs(z) < .7 * w * (1 - step / (h + 18)) + 5) & (y < h)
        g.put(k, on & (g.a == 0))
    g.put("Rose", g.top() & (y > 24))
    return m


@T.model
def RadiantLlamaStep():
    """a step of cloud, its top at 0, 46 by 34: flat above, heaps of soft blocks below, light in its middle"""
    r = np.random.default_rng(11)
    m = T.Set("RadiantLlamaStep", grow=1.2, least=0, reach=14)
    m.add(S.rbox((44, 6, 32), 2.2), "cloud2", at=(0, -3, 0))
    m.add(S.rbox((26, 5, 37), 2), "cloud2", at=(-5, -3.2, 0))
    m.add(S.rbox((49, 5, 18), 2), "cloud2", at=(0, -3.4, -2))
    for i in range(13):
        a = math.tau * i / 13 + r.uniform(-.2, .2)
        d = r.uniform(7, 10.5)
        m.add(S.rbox((d, d * r.uniform(.7, .95), d), 2), "cloud", at=(19 * math.cos(a), -7 - r.uniform(0, 4), 12.5 * math.sin(a)), rot=(r.uniform(-9, 9), r.uniform(0, 80), r.uniform(-9, 9)))
    for x, z, d in ((-8, 2, 13), (7, -3, 14), (0, 4, 11)):
        m.add(S.rbox((d, d * .8, d), 2.4), "cloud", at=(x, -13, z), rot=(4, 20 + 9 * x, -5))
    m.add(S.rbox((45, 1.6, 33), .5), "glow", at=(0, -6.2, 0), part="GlowRim")
    return m


# ------------------------------------------------------------------------------------------------ its home

@T.model
def RadiantLlamaTerrace():
    """a great terrace over the clouds: courses of rose stone, a sun laid in gold round its middle (0, 0, 0), steps in front"""
    m = F.Set("RadiantLlamaTerrace", studs=0, grow=1.15, reach=16)
    s = 3
    g = m.cubes(s, (-171, -24, -141), (171, 3, 123))
    x, y, z = g.X, g.Y, g.Z
    ax, d = np.abs(x), np.hypot(x, z)
    on = (ax < 168 - .25 * np.maximum(-z, 0)) & (z > -138) & (z < 105) & (y < 0)
    F.blocks(g, on, ("Stone", "StoneM", "Stone"), 24, 3)
    first = on & (y > -3)
    dice, edge = F.slabs(x[:, 0, :], z[:, 0, :], (18, 33), (15, 27), 9)
    key = (dice[..., 1] * 3.99).astype(int)[:, None, :] & np.ones(g.n, int) * 3
    for i, k in enumerate(("Rose", "StoneL", "Rose", "RoseL")):
        g.put(k, first & (key == i))
    ang = np.degrees(np.arctan2(x, z))
    beam = np.abs((ang + 11.25) % 22.5 - 11.25) * d / 57.3                                                 # rays from the plinth outward
    ray = first & (d > 66) & (d < 126) & (beam < 7.5 * (1 - (d - 66) / 66))
    g.put("Gold", ray)
    g.put("Cream", first & (np.abs(d - 60) < 3.2))
    for i, k in enumerate(("RoseL", "Rose", "StoneL")):                                                     # steps down toward the lens
        on = (ax < 168) & (z > 105 + 6 * i) & (z < 111 + 6 * i) & (y < -3 - 3 * i)
        g.put("StoneM", on)
        g.put(k, on & (y > -6 - 3 * i))
    rail = (ax > 160) & (ax < 167) & (z > -120) & (z < 102) & (y < 3)
    g.put("StoneM", rail)
    g.put("GoldL", rail & (y > 0))
    return m


@T.model
def RadiantLlamaPlinth():
    """what it stands on: three low steps with cut corners, light under the upper one"""
    m = F.Set("RadiantLlamaPlinth", studs=0, grow=1.2, reach=16)
    s = 2
    g = m.cubes(s, (-58, 0, -58), (58, 8, 58))
    ax, y, az = np.abs(g.X), g.Y, np.abs(g.Z)
    for i, (r, h0, h1, k) in enumerate(((56, 0, 2, "StoneL"), (50, 2, 4, "Rose"), (44, 4, 8, "RoseL"))):
        on = (np.maximum(ax, az) < r) & (ax + az < 1.5 * r) & (y > h0) & (y < h1)
        g.put(k, on)
        rim = on & ~((np.maximum(ax, az) < r - 2) & (ax + az < 1.5 * r - 3))
        g.put("Gold" if i < 2 else "GoldL", rim & (y > h1 - 2))
        if i == 2:
            g.put("GlowRing", rim & (y < 6))
    return m


@T.model
def RadiantLlamaLamp():
    """a pillar of the terrace, 92 high: a fluted shaft like its legs, a cup of steps, over it a small sun"""
    m = F.Set("RadiantLlamaLamp", grow=1.3, reach=22)
    s = 2
    g = m.cubes(s, (-16, 0, -16), (16, 100, 16))
    ax, y, az = np.abs(g.X), g.Y, np.abs(g.Z)
    sq = lambda r: np.maximum(ax, az) < r                                # noqa: E731
    g.put("Rose", (y < 6) & sq(14))
    g.put("Gold", (y > 6) & (y < 8) & sq(12))
    shaft = (y > 8) & (y < 62) & sq(9)
    g.put("Rose", shaft)
    g.cut(shaft & ((az > 6) & (np.abs(ax - 3) < 1.1) | (ax > 6) & (np.abs(az - 3) < 1.1)))
    for lo, hi, r, k in ((62, 64, 11, "Gold"), (64, 68, 10, "RoseL"), (68, 70, 13, "Cream"), (70, 72, 15, "GoldL")):
        g.put(k, (y > lo) & (y < hi) & sq(r))
    for lo, hi, r in ((72, 74, 7), (74, 76, 5)):
        g.put("Gold", (y > lo) & (y < hi) & sq(r))
    g.put("GlowSun", ax ** 2 + (y - 86) ** 2 + az ** 2 < 10.2 ** 2)
    return m
