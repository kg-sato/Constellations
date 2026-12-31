"""The set of the Blizzard Titan (src/client/Cine/BossWays/BlizzardTitan.luau): a glacier in a white storm. Its sign, a fist of ice as large as a house, folds open by its joints; behind it stands
the front of the glacier with a giant shut into it, whose outline cracks open in violet light piece by piece (GlowC01 ...); an edge of a crevasse for its hand; the rim it breaks through; and its
home, a throne of ice. The lens looks toward -Z, the ground is y 0."""
import math

import numpy as np

import boss_kit as B

F, T, S = B.F, B.T, B.S
F.section(8)
for name, c in dict(Deep=(20, 22, 58), Ice=(34, 42, 94), IceM=(52, 66, 134), IceL=(84, 106, 184), Vio=(66, 46, 134), Rime=(140, 158, 216), Snow=(196, 208, 240), SnowL=(226, 232, 250)).items():
    F.tone(name, c)

B.body("BlizzardTitan", 15)
SIGN = B.importlib.import_module("sign_BlizzardTitan")


def frames(close):
    """how each joint of the fist lies (sign_BlizzardTitan.hand and finger, the same turns)"""
    turn, R, out = SIGN.turn, np.array(((1, 0, 0), (0, 0, -1), (0, 1, 0)), float), {}
    bend = [a + (b - a) * close for a, b in zip(SIGN.OPEN, SIGN.SHUT)]
    rows = [(n, R @ turn(z=-f[3]), bend) for n, f in zip(("Index", "Middle", "Ring", "Little"), SIGN.FINGERS)]
    rows.append(("Thumb", R @ turn(z=52 - 40 * close) @ turn(y=30), (14 + 50 * close, 18 + 46 * close, 12)))
    for n, Q, b in rows:
        for i in range(3):
            Q = Q @ turn(x=b[i])
            out["%s%d" % (n, i)] = Q
    return out


FLIP = np.array((-1.0, 1, 1))


def shut():
    """the fist as the film wants it: no black in its joints, and the light it holds as wide as the hand, so that nobody looks through it"""
    got = SIGN.fist(60, 1)
    v = np.concatenate([p["V"] for p in got["GripGlow"][0]])
    mid = (v.min(0) + v.max(0)) / 2
    for n, (pieces, lit, _, _) in got.items():
        for p in pieces:
            if n == "GripGlow":
                p["V"] = mid + (p["V"] - mid) * (1.2, 1.0, .9)
            elif not lit:
                p["C"] = np.maximum(p["C"], (40, 34, 96))
    return got


def mirrored(parts):
    return {n: ([{**p, "V": p["V"] * FLIP, "F": [list(f)[::-1] for f in p["F"]]} for p in q], lit, np.array(at, float) * FLIP, up) for n, (q, lit, at, up) in parts.items()}


B.folding("BlizzardTitanSign", shut(), frames(1), frames(0), ("GripGlow",))
B.folding("BlizzardTitanHand", mirrored(shut()), *({n: np.diag(FLIP) @ r @ np.diag(FLIP) for n, r in frames(c).items()} for c in (1, 0)), ("GripGlow",))      # its other hand


def ground(m, lo, hi, cell, seed, flat=lambda x, z: 0 * x < -1, snow=.5, light="GlowSeam", seams=.5):
    """plates of ice with snow on them, light in some of the joints"""
    g = m.cubes(cell, (lo[0], -6, lo[1]), (hi[0], 9, hi[1]))
    x, z = np.meshgrid(lo[0] + (np.arange(g.n[0]) + .5) * cell, lo[1] + (np.arange(g.n[2]) + .5) * cell, indexing="ij")
    dice, edge = F.slabs(x, z, (12, 34), (10, 26), seed)
    high = np.where(dice[..., 0] > .9, 2 * cell, np.where(dice[..., 0] > .66, cell, 0.0))
    high[flat(x, z)] = 0
    key = np.array(("Ice", "IceM", "Deep", "Ice"), object)[(dice[..., 1] * 4).astype(int)]
    drift = T.K.noise(x / 24, 0 * x, z / 17, seed + 1) > 1 - snow
    key[drift] = "Snow"
    seam = edge & ~drift & (T.K.noise(x / 26, 0 * x, z / 26, seed + 2) > 1 - seams)
    high[seam] = -cell
    F.land(g, high, key)
    if light:
        q = m.cubes(cell, (lo[0], -cell, lo[1]), (hi[0], 0, hi[1]), at=(0, -.4 * cell, 0))
        q.put(light, seam[:, None, :] & np.ones(q.n, bool))
    return g


# ------------------------------------------------------------------------------------------------ the glacier

@T.model
def BlizzardTitanIce():
    """the glacier round the fist: 0 = where its arm comes out of the ice, a heap of broken blocks round it"""
    r = np.random.default_rng(4)
    m = F.Set("BlizzardTitanIce", studs=5, grow=1.1, reach=14)
    g = ground(m, (-150, -100), (150, 160), 2.5, 11, lambda x, z: (np.abs(x - 8) < 30) & (z > 10), .55, None)
    for i in range(30):
        a, d = r.uniform(0, math.tau), r.uniform(25, 46)
        c, w, h = np.array((math.cos(a), math.sin(a))) * d, r.uniform(5, 11), r.uniform(5, 18) * (1.5 - d / 46)
        if abs(c[0] - 8) < 13 and c[1] > 12:                             # his way up to it
            continue
        g.put(("Ice", "IceM", "Deep")[i % 3], g.box((c[0] - w, -6, c[1] - w * .7), (c[0] + w, h, c[1] + w * .7)))
        g.put("Snow", g.box((c[0] - w, h - 2.5, c[1] - w * .7), (c[0] + w, h, c[1] + w * .7)) & (r.random() < .6))
    return m


# the giant in the ice, drawn on the wall: its outline from the hand on, in the order in which it cracks open. x to the right, y up; 0 = where the wall stands behind the fist
LINE = [(6, 0), (20, 16), (34, 12), (46, 34), (62, 44), (74, 66), (92, 72), (98, 86), (94, 104), (102, 112), (98, 138), (110, 116), (118, 148), (127, 118), (138, 148), (146, 116), (158, 138), (154, 112), (162, 104),
        (158, 86), (166, 72), (186, 66), (198, 42), (212, 34), (222, 12), (236, 0)]
FIGURE = [(0, -20), (20, 20), (46, 38), (70, 68), (94, 74), (92, 106), (98, 140), (118, 150), (138, 150), (158, 140), (164, 106), (162, 74), (190, 68), (212, 38), (240, -20), (178, -20), (176, 30), (128, 56), (80, 28), (60, -20)]


@T.model
def BlizzardTitanWall():
    m = F.Set("BlizzardTitanWall", grow=1.05, reach=26)
    g = m.cubes(3, (-150, -9, -45), (330, 201, 24))
    x, y, z = g.X, g.Y, g.Z
    col = np.floor(x / 27)
    top = 150 + 44 * T.K.noise(col * .7, 0 * x, 0 * x, 3) - 26 * (T.K.hash3(col.astype(int), 0, 0, 5) > .6)
    face = 3 * np.round((T.K.noise(x / 40, y / 30, 0 * x, 7) - .5) * 5) - np.floor(np.maximum(y, 0) / 36) * 3                   # it leans back in ledges
    inside = g.poly(FIGURE, -99, 99)
    face = np.where(inside, 9 - np.floor(np.maximum(y, 0) / 60) * 3, face)                                                       # the giant stands out of it
    on = (y < top) & (z < face)
    F.blocks(g, on, ("Ice", "Deep", "IceM", "Ice"), 24, 9)
    g.put("IceM", on & inside)
    g.put("IceL", on & inside & (T.K.noise(x / 13, y / 15, 0 * x, 8) > .62))
    g.put("Snow", g.top() & on)
    ledge = (np.abs(y % 36 - 34.5) < 1.6) & on & ~inside & (T.K.noise(x / 22, y / 36, 0 * x, 4) > .45)
    g.put("Rime", ledge)

    def lit(key, mask):                                                 # the foremost cube of every place on it, and one more before that
        solid = on & mask
        first = solid & ~np.roll(solid, -1, 2)
        g.put(key, first)
        g.put(key, np.roll(first, 1, 2))
    r = np.random.default_rng(2)
    for i, (a, b) in enumerate(zip(LINE, LINE[1:])):
        a, b = np.array(a, float), np.array(b, float)
        d = b - a
        n = np.array((-d[1], d[0])) / np.linalg.norm(d)
        pts = [a, a + d * .34 + n * r.uniform(-4, 4), a + d * .68 + n * r.uniform(-4, 4), b]
        near = np.full(x.shape, 1e9)
        for p, q in zip(pts, pts[1:]):
            e = q - p
            t = np.clip(((x - p[0]) * e[0] + (y - p[1]) * e[1]) / (e @ e), 0, 1)
            near = np.minimum(near, np.hypot(x - p[0] - t * e[0], y - p[1] - t * e[1]))
        lit("GlowC%02d" % (i + 1), near < (2.6 if i % 3 else 3.2))
    for s in (-1, 1):                                                   # its eyes, slanted
        u, v = (x - 128) * s, y - 93
        lit("GlowGaze", (u > 6) & (u < 21) & (np.abs(v - .42 * (u - 6)) < 4.4))
    return m


@T.model
def BlizzardTitanPlate():
    """a sheet of ice that comes off the wall"""
    m = F.Set("BlizzardTitanPlate", grow=1.1, reach=8)
    g = m.cubes(2.5, (-20, -25, -5), (20, 25, 5))
    on = g.poly([(-15, -20), (6, -25), (18, -10), (15, 14), (3, 24), (-13, 17), (-20, -2)], -5, 5)
    F.blocks(g, on, ("IceM", "IceL", "Ice"), 14, 3)
    g.put("Rime", on & (g.Z > 2.5) & (T.K.noise(g.X / 9, g.Y / 9, 0 * g.X, 2) > .55))
    return m


# ------------------------------------------------------------------------------------------------ the crevasse and the rim

@T.model
def BlizzardTitanEdge():
    """the edge of a crevasse: before it (+Z) the ice one stands on, behind it the dark, and the other side. The edge lies along z 0"""
    m = F.Set("BlizzardTitanEdge", studs=5, grow=1.15, reach=20)
    g = m.cubes(2.5, (-100, -80, -135), (100, 45, 70))
    x, y, z = g.X, g.Y, g.Z
    rim = 4 * np.round((T.K.noise(x / 14, 0 * x, 0 * x, 6) - .5) * 3)
    near = (z > rim) & (y < 2.5 * np.round(2.4 * T.K.noise(x / 17, 0 * x, z / 13, 2) - .6)) & (y > -80)
    F.blocks(g, near, ("Ice", "IceM", "Deep"), 16, 5)
    g.put("Snow", near & g.top() & (T.K.noise(x / 18, 0 * x, z / 12, 9) > .42))
    far = (z < -100 + 5 * np.round((T.K.noise(x / 19, y / 16, 0 * x, 1) - .5) * 4)) & (y < 12 + 26 * T.K.noise(np.floor(x / 20), 0 * x, 0 * x, 4))
    F.blocks(g, far, ("Deep", "Ice", "Deep"), 18, 7)
    g.put("Rime", far & g.top())
    line = np.zeros(x.shape, bool)                                      # cracks that run from the edge to us
    for x0, way, long in ((-24, -.35, 44), (2, .1, 58), (22, .5, 40), (44, .2, 30)):
        line |= (np.abs(x - x0 - way * z - 3 * np.sin(z / 5 + x0)) < 1.4) & (z > rim) & (z < long)
    first = near & line & g.top()
    g.put("GlowSplit", first)
    return m


@T.model
def BlizzardTitanRim():
    """the hole it breaks through: slabs that stand up round it"""
    r = np.random.default_rng(9)
    m = F.Set("BlizzardTitanRim", grow=1.2, reach=16)
    for i in range(17):
        a = 2 * math.pi * i / 17 + r.uniform(-.1, .1)
        if .5 < a < 2.64:                                              # open toward the lens
            continue
        d, w, h, t = r.uniform(58, 70), r.uniform(9, 16), r.uniform(14, 30), r.uniform(4, 7)
        R = S.turn(0, 90 - math.degrees(a), 0) @ S.turn(r.uniform(16, 34), 0, r.uniform(-16, 16))
        m.add(S.rbox((2 * w, h, t), .5), "ice" if i % 3 else "ice2", at=(math.cos(a) * d, h * .3 - 4, math.sin(a) * d), rot=R)
    return m


T.paint("ice", (26, 30, 78), (92, 116, 196))
T.paint("ice2", (40, 34, 100), (150, 164, 226))


# ------------------------------------------------------------------------------------------------ its home

@T.model
def BlizzardTitanHall():
    m = F.Set("BlizzardTitanHall", studs=5, grow=1.1, reach=14)
    ground(m, (-160, -150), (160, 150), 2.5, 23, lambda x, z: (np.abs(x) < 60) & (z > -40), .34, "GlowSeam", .42)
    return m


@T.model
def BlizzardTitanThrone():
    """a throne for something that size: a back of seven towers, those beside it the highest, so that its head stands free between them, two arms, three steps. 0 = the middle of its seat's front edge"""
    m = F.Set("BlizzardTitanThrone", grow=1.2, reach=30)
    g = m.cubes(4, (-168, -4, -92), (168, 204, 40))
    x, y, z = np.abs(g.X), g.Y, g.Z
    for i in range(3):
        g.put(("Deep", "Ice", "IceM")[i], (x < 152 - 14 * i) & (y > 0) & (y < 8 * (i + 1)) & (z < 36 - 14 * i))
        g.put("Snow", (x < 152 - 14 * i) & (y > 8 * i + 4) & (y < 8 * (i + 1)) & (z < 36 - 14 * i) & (z > 32 - 14 * i))
    for cx, w, h in ((0, 26, 100), (62, 18, 128), (102, 20, 178), (142, 14, 134)):
        u = np.abs(x - cx)
        for k in range(5):                                              # each narrows in steps to its point
            y0, y1 = (0, h * .62, h * .76, h * .88, h * .95)[k], (h * .62, h * .76, h * .88, h * .95, h)[k]
            on = (u < w * (1 - .2 * k)) & (y >= y0) & (y < y1) & (z < -52 + 4 * k) & (z > -88)
            g.put(("Ice", "IceM", "IceM", "IceL", "Rime")[k], on)
            g.put("Rime", on & (y > y1 - 4))
        g.put("Deep", (np.abs(u - w) < 2.2) & (y < h * .6) & (z < -52) & (z > -80))
        g.put("GlowVein", (u < 2.1) & (y > 40) & (y < h * .8) & (z < -44) & (z > -56) & ((y % 44) > 5))
    arm = (np.abs(x - 80) < 14) & (z < 28) & (z > -60)                      # its hands lie on these
    F.blocks(g, arm & (y < 44), ("Ice", "IceM"), 20, 4)
    g.put("Rime", arm & (y > 44) & (y < 48))
    return m


@T.model
def BlizzardTitanSpire():
    """a tower of ice in steps with light in its front, 150 high"""
    m = F.Set("BlizzardTitanSpire", grow=1.25, reach=24)
    g = m.cubes(3, (-24, -3, -24), (24, 153, 24))
    x, y, z = np.abs(g.X), g.Y, np.abs(g.Z)
    for k, (w, y0, y1) in enumerate(((21, -3, 12), (17, 12, 78), (13, 78, 112), (9, 112, 134), (5, 134, 150))):
        on = (np.maximum(x, z) < w) & (x + z < 1.62 * w) & (y >= y0) & (y < y1)
        F.blocks(g, on, (("Ice", "Deep"), ("IceM", "Ice"), ("IceM", "IceL"), ("IceL", "IceM"), ("Rime", "IceL"))[k], 18, k)
        g.put("Rime", on & (y > y1 - 3))
    g.put("GlowVein", (x < 1.6) & (g.Z > 15) & (g.Z < 18.1) & (y > 18) & (y < 72))
    return m
