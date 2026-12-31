"""The set of the Aurora Wyrm (src/client/Cine/BossWays/AuroraWyrm.luau): a frozen black sea with floes, a black rock with the crown of ice on it, as tall as a tower (tools/art/boss_crown.py), and
its home, a hall under the ice with pillars and ribs like a cathedral. AuroraWyrmRing is one ring of its body, the film threads a snake of them. The lens looks toward -Z."""
import numpy as np

import boss_kit as B

F, T, S, Raw, flat = B.F, B.T, B.S, B.Raw, B.flat
TALL = 15                                                               # studs a unit of the creature's file: 120 high
F.section(8)
for name, c in dict(Rock=(27, 31, 58), RockM=(36, 42, 74), RockL=(50, 60, 98), Rime=(128, 164, 214), RimeD=(74, 104, 164), Hall=(44, 96, 158), HallM=(58, 122, 182), HallL=(104, 178, 220), HallD=(28, 62, 118),
                    HallW=(178, 232, 246)).items():
    F.tone(name, c)

B.body("AuroraWyrm", TALL)


def one_ring():
    """[part, corners, triangles, colours, normals] of one ring of its body"""
    W = B.creature("AuroraWyrm")
    W.LINE = np.array([(0, -20.0 + 3 * i, 40, 3.2) for i in range(22)])
    w = W.Wyrm()
    s = 20 + .8
    W.ring(w, "Body", s - 1.2, s + 1.2, np.random.default_rng(3), ("BodyGlow", (255, 255, 255)))
    out = []
    for key, part in (("Body", ""), ("BodyGlow", "GlowBelly")):
        q = flat(W.pieces(w.cells[key], W.plain), B.TURN, TALL * .2096)
        q[0] -= np.array((0, 40, -.8)) * TALL * .2096
        out.append([part, *q])
    return out


@T.model
def AuroraWyrmRing():
    """one ring of its body, 0 = its middle, its belly down, its front edge at -Z; 7.5 long, 10 to each side, a blade of ice on its back"""
    m = Raw("AuroraWyrmRing")
    m.raw = one_ring()
    g = m.cubes(1, (-3, 8, -5), (3, 20, 6), "Blade")
    for i, (z0, z1) in enumerate(((-3, 4), (-2, 4), (-1, 5), (0, 5), (1, 5), (2, 5), (3, 5))):
        g.put("RimeD" if i < 4 else "Rime", g.box((-1, 9 + 1.4 * i, z0), (1, 10.6 + 1.4 * i, z1)))
    return m


@T.model
def AuroraWyrmFlank():
    """the plates of one ring for where it passes close by the lens: each lifts its rear edge, a pale rim on it and light under it. It lies over a AuroraWyrmRing"""
    m, got = Raw("AuroraWyrmFlank"), {"": [], "GlowEdge": []}
    cube = np.array([(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)])
    faces = np.array(((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)))
    pts, hull = sorted({(round(float(x), 2), round(float(y), 2)) for x, y in one_ring()[0][1][:, :2]}), []
    for way in (pts, pts[::-1]):                                            # its outline, seen from the front
        side = []
        for q in way:
            while len(side) > 1 and np.cross(np.subtract(side[-1], side[-2]), np.subtract(q, side[-1])) <= 0:
                side.pop()
            side.append(q)
        hull += side[:-1]
    for p, q in zip(hull, hull[1:] + hull[:1]):
        p, q = np.array(p), np.array(q)
        long, out = np.linalg.norm(q - p), np.array((q[1] - p[1], p[0] - q[0], 0)) / max(np.linalg.norm(q - p), 1e-6)
        if long < 1.6 or out[1] < -.8:                                      # none on its belly: that is light
            continue
        back, n = np.array((0, 0, 1.0)), max(1, round(long / 4.4))
        R = np.stack([np.cross(out, back), out, back], 1) @ S.turn(-6, 0, 0)       # across, outward, back; its rear edge lifted: the lens looks along it toward the head
        for i in range(n):
            mid = np.array((*(p + (q - p) * (i + .5) / n), 0)) + out * .55
            wide = long / n * .92
            for key, size, at, tone in (("", (wide, .7, 6.6), (0, 0, 0), (52, 68, 132)), ("", (wide * .8, .5, 4.4), (0, .5, -.6), (88, 114, 192)), ("", (wide, .8, .7), (0, .4, 3.2), (168, 204, 244)),
                                        ("GlowEdge", (wide * .86, .45, .5), (0, -.3, 3.5), (255, 255, 255))):
                got[key].append(dict(V=(cube * size + at) @ R.T + mid, F=faces, C=np.tile(np.array(tone, float), (8, 1))))
    m.raw = [[k, *flat(q, np.eye(3))] for k, q in got.items()]
    return m


@T.model
def AuroraWyrmSign():
    """60 high, its foot at 0, its front to the lens (+Z)"""
    import boss_crown
    got = boss_crown.crown(60)
    m = Raw("AuroraWyrmSign")
    m.raw = [["", *flat(got["Ice"])], ["GlowVein", *flat(got["Light"][:-1])], ["GlowFire", *flat(got["Light"][-1:])]]
    return m


# ------------------------------------------------------------------------------------------------ the sea

@T.model
def AuroraWyrmRock():
    """the black rock: flat blocks in steps, rime on their edges. Its top lies at 10, the step before it, where he stands, at 6"""
    r = np.random.default_rng(5)
    m = F.Set("AuroraWyrmRock", studs=4, grow=1.4, reach=22)
    g = m.cubes(2, (-50, -10, -36), (50, 14, 42))
    slabs = [((-26, 26), (-18, 14), 10, "RockM"), ((-36, 30), (-24, 20), 6, "Rock"), ((-20, 22), (12, 28), 6, "RockM"), ((-44, 38), (-28, 26), 2, "Rock"), ((-30, 34), (20, 36), 2, "RockM"), ((-48, -30), (-10, 14), 4, "RockL"),
             ((26, 46), (-16, 8), 4, "RockM"), ((8, 40), (26, 40), 0, "Rock"), ((-24, -8), (-14, -4), 12, "RockL"), ((14, 26), (-16, -8), 12, "RockM")]
    for (x0, x1), (z0, z1), y, k in slabs:
        g.put(k, g.box((x0, -10, z0), (x1, y, z1)) & (g.a == 0))
    F.blocks(g, g.has("Rock"), ("Rock", "RockM", "Rock", "RockL"), 12, 3)
    top = g.top()
    edge = top & ~(np.roll(top, 1, 0) & np.roll(top, -1, 0) & np.roll(top, 1, 2) & np.roll(top, -1, 2))
    g.put("RimeD", edge & (g.Y > 1) & (r.random(g.n) < .8))
    g.put("Rime", top & (g.Y > 1) & (T.K.noise(g.X / 9, g.Y / 9, g.Z / 9, 4) > .62))
    return m


def floe(g, pts, top, r):
    on = g.poly(pts, -4, top, axis=1)
    g.put("RimeD", on)
    g.put("Hall", on & (g.Y < 0))
    g.put("Rime", on & (g.Y > top - 2))
    g.put("HallW", on & (g.Y > top - 2) & (T.K.noise(g.X / 7, 0 * g.Y, g.Z / 7, r) > .5))


SHEET = [(-22, -8), (-14, -16), (2, -14), (12, -18), (24, -8), (20, 6), (22, 12), (6, 16), (-6, 12), (-18, 14), (-26, 4)]


@T.model
def AuroraWyrmFloe():
    m = F.Set("AuroraWyrmFloe", studs=4, grow=1.1, reach=8)
    floe(m.cubes(2, (-28, -4, -20), (28, 6, 20)), SHEET, 2, 1)
    return m


@T.model
def AuroraWyrmFloeSmall():
    m = F.Set("AuroraWyrmFloeSmall", studs=4, grow=1.1, reach=8)
    g = m.cubes(2, (-14, -4, -12), (14, 6, 12))
    floe(g, [(-10, -4), (-2, -10), (8, -8), (12, 2), (4, 10), (-8, 8)], 2, 6)
    g.put("Rime", g.box((-4, 2, -4), (2, 4, 2)))
    return m


def half(name, side):
    def build():
        m = F.Set(name, studs=4, grow=1.1, reach=8)
        g = m.cubes(2, (-28, -4, -20), (28, 6, 20))
        floe(g, SHEET, 4, 2)
        g.cut((g.X + 4 * np.sin(g.Z / 4) + 2 > 0) == (side < 0))
        return m
    build.__name__ = name
    return T.model(build)


half("AuroraWyrmFloeA", -1)
half("AuroraWyrmFloeB", 1)


@T.model
def AuroraWyrmBerg():
    """a mountain of ice far off, no more than its outline"""
    m = F.Set("AuroraWyrmBerg", grow=1.1, reach=30)
    g = m.cubes(6, (-90, -12, -36), (90, 90, 36))
    for x, w, h, z in ((-50, 52, 34, 0), (-14, 44, 66, 4), (16, 36, 84, -6), (48, 50, 44, 2), (72, 34, 22, -8)):
        n = max(h // 12, 1)
        for i in range(n):
            u = i / n
            g.put(("RockL", "RimeD", "RockL")[i % 3], g.box((x - w / 2 * (1 - .8 * u) + 6 * u, -12, z - 24 * (1 - .7 * u)), (x + w / 2 * (1 - .8 * u) + 6 * u, h * (i + 1) / n, z + 24 * (1 - .7 * u))) & (g.a == 0))
    g.put("Rime", g.top() & (g.Y > 6))
    return m


# ------------------------------------------------------------------------------------------------ its home

@T.model
def AuroraWyrmFloor():
    """the ground of the hall: long plates of ice, light in the joints"""
    m = F.Set("AuroraWyrmFloor", studs=4, grow=1.15, reach=16)
    g = m.cubes(2, (-150, -6, -170), (150, 6, 140))
    x, z = np.arange(g.n[0]) * 2 - 149.0, np.arange(g.n[2]) * 2 - 169.0
    x, z = np.meshgrid(x, z, indexing="ij")
    dice, edge = F.slabs(x, z, (14, 30), (14, 26), 7)
    high = np.where(dice[..., 0] > .86, 2.0, 0.0)
    high[(np.abs(x) < 44) & (z > -110)] = 0
    key = np.array(("Hall", "HallM", "HallD", "HallM"), object)[(dice[..., 1] * 4).astype(int)]
    seam = edge & (T.K.noise(x / 26, 0 * x, z / 26, 5) > .5)
    high[seam] = -2
    F.land(g, high, key)
    q = m.cubes(2, (-150, -2, -170), (150, 0, 140), at=(0, -.9, 0))
    q.put("GlowSeam", seam[:, None, :] & np.ones(q.n, bool))
    return m


@T.model
def AuroraWyrmPillar():
    """a bundle of shafts of ice, 138 high, that opens to its ribs; a vein of light up its front (+Z) and the side toward the middle (+X)"""
    m = F.Set("AuroraWyrmPillar", grow=1.3, reach=30)
    g = m.cubes(3, (-21, -3, -21), (21, 141, 21))
    x, y, z = np.abs(g.X), g.Y, np.abs(g.Z)
    core = (np.maximum(x, z) < 8) & (y < 138)
    F.blocks(g, core, ("Hall", "HallM"), 15, 2)
    g.put("HallL", (np.hypot(x - 8, z - 8) < 4.4) & (y < 138))
    for lo, hi, r in ((-3, 6, 18), (6, 12, 15), (12, 15, 12), (66, 72, 13), (120, 126, 14), (126, 132, 17), (132, 138, 20)):
        on = (y >= lo) & (y < hi) & (np.maximum(x, z) < r) & (x + z < 1.6 * r)
        g.put("HallM" if hi - lo > 5 else "HallL", on)
        g.put("HallW", on & (y > hi - 3))
    g.cut(core & (g.Z > 5) & (x < 2) & (y > 18) & (y < 114) & ((y < 63) | (y > 75)))
    g.cut(core & (g.X > 5) & (z < 2) & (y > 18) & (y < 114) & ((y < 63) | (y > 75)))
    v = m.cubes(3, (-21, 0, -21), (21, 141, 21), at=(-1.4, 0, -1.4))
    on = (v.Y > 18) & (v.Y < 114) & ((v.Y < 63) | (v.Y > 75))
    v.put("GlowVein", on & (((v.Z > 5) & (v.Z < 9) & (np.abs(v.X) < 2)) | ((v.X > 5) & (v.X < 9) & (np.abs(v.Z) < 2))))
    return m


@T.model
def AuroraWyrmRib():
    """a pointed arch from pillar to pillar, 0 = the middle between them, its springing at 0, 164 wide"""
    m = F.Set("AuroraWyrmRib", grow=1.3, reach=24)
    g = m.cubes(4, (-96, -8, -8), (96, 112, 8))
    x, y = np.abs(g.X), g.Y
    d = np.hypot(x + 38, y + 4)                                         # each half is a piece of a ring whose middle lies beyond the other side
    on = (d > 114) & (d < 126) & (y > -8)
    F.blocks(g, on & (np.abs(g.Z) < 8), ("HallM", "Hall", "HallL"), 14, 4)
    g.cut(on & (d < 118) & (np.abs(g.Z) > 4))
    g.put("HallW", on & (d > 122) & (np.abs(g.Z) < 8))
    g.put("HallL", (x < 7) & (y > 98) & (y < 112) & (np.abs(g.Z) < 8))
    return m
