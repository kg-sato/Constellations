"""The set of the Siren Manatee (src/client/Cine/BossWays/SirenManatee.luau): a night sea so still that it is a mirror. Its sign, a conch as tall as a tower, stands on a reef; both stand a second time
on their heads under the water (SirenManateeBelow), which is what makes a mirror of the film's flat see-through sea. The sea behind the reef is seven rings (SirenManateeRing0 .. 6) that sink one
after the other: steps of water down into the dark. Its home is a drowned cathedral: a wall with a rose of light, bays with tall windows of glass, coral. The lens looks toward -Z, the water is y 0."""
import math

import numpy as np

import boss_kit as B

F, T, S = B.F, B.T, B.S
F.section(8)
for name, c in dict(Reef=(46, 16, 38), ReefM=(82, 24, 50), ReefL=(124, 40, 62), Coral=(196, 66, 80), CoralL=(236, 128, 122), Pale=(255, 204, 182), Deep=(5, 24, 38), Tide=(8, 44, 58), TideM=(12, 62, 74), TideL=(30, 104, 110),
                    Foam=(124, 184, 178), Stone=(20, 66, 82), StoneM=(32, 88, 100), StoneL=(74, 140, 142), StoneD=(10, 38, 54), Sand=(104, 132, 124), SandM=(60, 104, 106)).items():
    F.tone(name, c)
UP, HIGH = 9, 72                                                         # where the conch stands on the reef, how high it is

B.body("SirenManatee", 15)
B.sign("SirenManatee", HIGH)


# ------------------------------------------------------------------------------------------------ the reef and its mirror

def reef():
    r = np.random.default_rng(12)
    m = F.Set("SirenManateeReef", studs=4, grow=1.3, reach=20)
    g = m.cubes(2.5, (-70, -10, -50), (70, 32.5, 60))
    slabs = [((-27, 28), (-22, 14), 7.5, "ReefM"), ((-38, 34), (-28, 20), 5, "Reef"), ((-20, 24), (12, 30), 5, "ReefM"), ((-50, 44), (-32, 28), 2.5, "Reef"), ((-34, 40), (24, 42), 2.5, "ReefM"), ((-60, -36), (-12, 16), 2.5, "ReefL"),
             ((38, 58), (-22, 6), 2.5, "ReefM"), ((-14, 10), (36, 50), 0, "Reef"), ((-20, 20), (-16, 6), 10, "ReefL")]
    for (x0, x1), (z0, z1), y, k in slabs:
        g.put(k, g.box((x0, -10, z0), (x1, y, z1)) & (g.a == 0))
    F.blocks(g, g.has("Reef"), ("Reef", "ReefM", "Reef"), 15, 3)
    for x, z, h, w in ((-42, -8, 24, 4), (-35, 4, 14, 3), (-49, 6, 11, 3), (40, -10, 19, 4), (47, -2, 11, 3), (33, -19, 26, 3), (-30, -20, 30, 3), (28, 22, 10, 2), (-26, 24, 13, 2)):           # pillars of coral, fingers up
        for k in range(3):
            a, b = h * (0, .5, .8)[k], h * (.5, .8, 1)[k]
            dx, dz = (0, 1.4, -1.2)[k], (0, -1.2, 1.2)[k]
            q = w * (1, .72, .45)[k]
            g.put(("ReefL", "Coral", "Pale")[k], g.box((x + dx - q, a if k else -4, z + dz - q), (x + dx + q, b, z + dz + q)))
    top = g.top() & (g.Y > 0) & g.has("Reef", "ReefM", "ReefL")
    g.put("Coral", top & (T.K.noise(g.X / 9, g.Y / 9, g.Z / 9, 4) > .66))
    g.put("CoralL", top & (r.random(g.n) > .985))
    g.cut(g.Y < 0)                                                      # what lay under the water would stand up out of it in the mirror
    return m


@T.model
def SirenManateeReef():
    """the reef: its top lies at 7.5 (10 under the conch), the step before it, where he stands, at 5"""
    return reef()


@T.model
def SirenManateeBelow():
    """the reef and the conch, standing on their heads under the water; GlowSign as in the sign"""
    m = B.Raw("SirenManateeBelow")
    flip = np.array((1, -1, 1.0))
    got = B.importlib.import_module("sign_SirenManatee").crown(HIGH)
    rows = [["", *B.flat(got["Shell"])], ["GlowSign", *B.flat(got["Light"])]]
    for q in rows:
        q[1] = q[1] + (0, UP, 0)
    rows += [["Reef", *q[1:5]] for q in reef().built()]
    for part, v, t, c, n in rows:
        c = c if part.startswith("Glow") else c * (.62, .78, .84)
        m.raw.append([part, v * flip, np.asarray(t)[:, ::-1], c, n * flip])
    return m


# ------------------------------------------------------------------------------------------------ the sea that opens

EDGE = (0, 30, 52, 74, 96, 118, 142)                                    # the rings' radii, from the middle outward


def ring(i, r0, r1):
    def build():
        m = F.Set("SirenManateeRing%d" % i, grow=1.02, reach=20)
        cell = 4
        g = m.cubes(cell, (-148, -56, -148), (148, 0, 148))
        q = np.hypot(g.X, g.Z)
        on = (q < r1) & (q >= r0) if i < 6 else (q >= r0) & (np.maximum(np.abs(g.X), np.abs(g.Z)) < 148) & (g.Y > -16)
        F.blocks(g, on, ("Tide", "TideM", "Tide", "Deep"), 28, i)
        g.put("TideL", on & (g.Y > -cell) & (q < r0 + 2 * cell) & (i > 0))                                     # its lip is light, foam on it here and there
        g.put("Foam", on & (g.Y > -cell) & (q < r0 + 1.3 * cell) & (i > 0) & (T.K.noise(g.X / 12, 0 * g.X, g.Z / 12, 20 + i) > .4))
        return m
    build.__name__ = "SirenManateeRing%d" % i
    return T.model(build)


for i in range(7):
    ring(i, EDGE[i], EDGE[i + 1] if i < 6 else 999)


# ------------------------------------------------------------------------------------------------ its home

def lancet(x, y, half, foot, spring, tip):
    """a tall window with a pointed head: which cells lie in it"""
    u = np.clip((y - spring) / (tip - spring), 0, 1)
    return (y > foot) & (y < tip) & (np.abs(x) < half * np.where(y < spring, 1, np.sqrt(np.clip(1 - u ** 1.5, 0, 1))))


@T.model
def SirenManateeFloor():
    """the floor of the nave: old tiles, a carpet of sand up the middle, dunes that have come in"""
    m = F.Set("SirenManateeFloor", studs=5, grow=1.1, reach=14)
    lo, hi, cell = (-180, -120), (180, 160), 2.5
    g = m.cubes(cell, (lo[0], -6 - 1.5, lo[1]), (hi[0], 12.5, hi[1]))
    x, z = np.meshgrid(lo[0] + (np.arange(g.n[0]) + .5) * cell, lo[1] + (np.arange(g.n[2]) + .5) * cell, indexing="ij")
    dice, edge = F.slabs(x, z, (14, 26), (14, 26), 31)
    high = np.where(dice[..., 0] > .88, cell, 0.0)
    key = np.array(("Stone", "StoneM", "StoneD", "Stone"), object)[(dice[..., 1] * 4).astype(int)]
    high[edge], key[edge] = -cell, "StoneD"
    dune = T.K.noise(np.floor(x / 5) * 5 / 50, 0 * x, np.floor(z / 5) * 5 / 38, 33) + np.clip(np.abs(x) / 180 - .5, 0, 1) * .5
    sand = dune > .7
    high[sand] = cell * np.floor(1 + 5 * np.clip(dune[sand] - .7, 0, .4))
    key[sand] = "Sand"
    key[(dune > .66) & ~sand] = "SandM"
    way = np.abs(x) < 24 + 5 * T.K.noise(0 * x, 0 * x, z / 20, 35)
    high[way & (high > 0)] = 0
    F.land(g, high, key)
    return m


@T.model
def SirenManateeRose():
    """the end of the nave: a wall with a round window of light, 104 wide, its middle at 0 100 0; its gable has fallen in"""
    m = F.Set("SirenManateeRose", grow=1.15, reach=30)
    g = m.cubes(4, (-112, 0, -12), (112, 196, 12))
    x, y, z = g.X, g.Y, g.Z
    col = np.floor(x / 16)
    top = 184 - .62 * np.abs(x) - 26 * T.K.hash3(col.astype(int), 0, 0, 7) - 26 * (x > 40)
    wall = (y < top) & (np.abs(z) < 6)
    F.blocks(g, wall, ("Stone", "StoneM", "StoneD", "Stone"), 20, 3)
    g.put("StoneL", g.top() & wall)
    r, a = np.hypot(x, y - 100), np.arctan2(y - 100, x)
    rim = (r < 62) & (r > 51)
    g.put("StoneL", rim & (z < 10) & (z > -8))
    g.put("StoneM", rim & (r > 57) & (z > 6))
    g.cut((r < 51) & wall)
    spoke = np.abs(np.sin(6 * a)) * r / 6 < 2.4
    bones = (r < 51) & (np.abs(z) < 4) & ((np.abs(r - 36) < 2.6) | (np.abs(r - 13) < 3) | spoke & (r > 13))
    g.put("StoneD", bones)
    glass = (r < 51) & (np.abs(z) < 2.1) & ~bones
    petal = np.floor((a + math.tau) / (math.tau / 12)).astype(int) % 2 == 0
    g.put("GlowPearl", glass & ((r < 13) | (r > 13) & (r < 36) & petal))
    g.put("GlowCoral", glass & (r > 13) & (r < 36) & ~petal)
    g.put("GlowSea", glass & (r > 36) & petal)
    g.put("GlowRose", glass & (r > 36) & ~petal)
    for s in (-1, 1):                                                   # a buttress on each side, in three steps
        for w, h, d in ((13, 60, 12), (10, 108, 9), (7, 150, 7)):
            g.put("StoneM", (np.abs(x - s * 84) < w) & (y < h) & (z < d) & (z > -4) & (g.a == 0) | (np.abs(x - s * 84) < w) & (y < h) & (z > 5) & (z < d))
            g.put("StoneL", (np.abs(x - s * 84) < w) & (np.abs(y - h) < 2.1) & (z < d) & (z > -4))
    g.put("Coral", g.top() & (y > 90) & (T.K.noise(x / 11, y / 11, 0 * x, 9) > .62))
    return m


@T.model
def SirenManateeBay():
    """one bay of the nave: a wall with a tall window of coloured glass, piers at both sides, broken off above; it looks toward +Z, 64 wide"""
    m = F.Set("SirenManateeBay", grow=1.1, reach=26)
    g = m.cubes(3, (-36, 0, -12), (36, 162, 18))
    x, y, z = g.X, g.Y, g.Z
    top = 146 - 22 * T.K.hash3(np.floor((x + 40) / 12).astype(int), 0, 0, 5) - .5 * (x + 36)
    wall = (y < top) & (np.abs(z) < 6)
    F.blocks(g, wall, ("Stone", "StoneM", "Stone", "StoneD"), 18, 6)
    frame, hole = lancet(x, y, 20, 14, 78, 122), lancet(x, y, 15, 21, 76, 114)
    g.put("StoneL", frame & (z < 9) & (z > -8) & (y < top + 8))
    g.cut(hole)
    i, j = np.floor((x + 15) / 3).astype(int), np.floor((y - 21) / 3).astype(int)                          # small panes in lead: two cubes wide, four high
    bars = hole & (np.abs(z) < 3.1) & ((i % 3 == 2) | (j % 5 == 4))
    g.put("StoneD", bars)
    glass = hole & (np.abs(z) < 1.6) & ~bars
    k = T.K.hash3(i // 3, j // 5, 0 * i, 21)
    for n, lo, hi in (("GlowSea", -1, .5), ("GlowPearl", .5, .78), ("GlowCoral", .78, 2)):
        g.put(n, glass & (k >= lo) & (k < hi))
    g.cut(hole & (y > 66) & (x > 3) & (y < 92))                        # a piece is out
    for s in (-1, 1):
        for w, h, d in ((9, 44, 15), (7, 96, 12), (5, 132, 9)):
            on = (np.abs(x - s * 28) < w) & (y < h) & (y < top + 6) & (z < d) & (z > -7)
            g.put("StoneM", on)
            g.put("StoneL", on & (y > h - 4))
    g.put("Coral", g.top() & (y > 60) & (T.K.noise(x / 9, y / 9, z / 9, 9) > .6))
    return m


@T.model
def SirenManateeCoral():
    """a tree of red coral, 40 high"""
    m = F.Set("SirenManateeCoral", grow=1.3, reach=12)
    g = m.cubes(2, (-22, 0, -10), (22, 42, 10))
    r = np.random.default_rng(8)
    todo = [((0, 0, 0), (0, 1, 0), 13, 3.0, 0)]
    while todo:
        p, d, n, w, k = todo.pop()
        p, d = np.array(p, float), np.array(d, float)
        q = p + d / np.linalg.norm(d) * n
        g.put(("ReefL", "Coral", "Coral", "CoralL")[k], g.cap(p, q, w, w * .8))
        if k == 3:
            g.put("Pale", g.cap(q, q + (0, 1.5, 0), w))
            continue
        for s in (-1, 1) if k else (-1, 0, 1):
            todo.append((q, d / np.linalg.norm(d) + (s * r.uniform(.5, .85), .15, r.uniform(-.25, .25)), n * r.uniform(.66, .82), w * .74, k + 1))
    return m


@T.model
def SirenManateeBench():
    """a row of the nave's benches, half in the sand"""
    m = F.Set("SirenManateeBench", grow=1.3, reach=10)
    g = m.cubes(2, (-20, -4, -6), (20, 12, 8))
    g.put("ReefM", g.box((-18, 4, -4), (18, 6, 4)))
    g.put("ReefL", g.box((-18, 6, -4), (12, 12, -2)))
    for x in (-18, 14):
        g.put("Reef", g.box((x, -4, -4), (x + 4, 12 if x < 0 else 8, 6)))
    return m
