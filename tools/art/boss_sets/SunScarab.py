"""The set of the Sun Scarab (src/client/Cine/BossWays/SunScarab.luau): dunes of black glass in an eclipse. Its sign, a half black sun with gold rays, stands sunk in them; its rim catches fire piece by
piece (SunScarabRim, GlowR01 ...). The middle of the desert is not a model but hundreds of blocks (SunScarabStone) that the film moves like water, with a burning heart under them (SunScarabHeart);
its home is a temple hall open to the sun. The lens looks toward -Z, the ground is y 0."""
import math

import numpy as np

import boss_kit as B

F, T, S = B.F, B.T, B.S
F.section(7)
for name, c in dict(Glass=(40, 26, 44), GlassM=(56, 34, 54), GlassL=(66, 38, 50), Dust=(104, 46, 36), Ember=(168, 74, 38), Gold=(226, 144, 50), GoldL=(255, 206, 112), GoldD=(150, 82, 34), Plum=(58, 28, 48), PlumM=(84, 40, 58),
                    Clay=(134, 62, 44), ClayL=(176, 90, 56), Lapis=(34, 62, 104)).items():
    F.tone(name, c)
T.paint("stone", (70, 66, 74), (255, 255, 255))                          # a block of the desert: dark below, the film gives it its colour
U = 60 / 32                                                             # a square of the sign


def marked(name, *marks):
    """a puppet with places that its file does not have: (joint, name, studs in the model)"""
    old = T.MODELS[name]

    def build():
        m = old()
        for joint, mark, at in marks:
            m.raw.append(["Mk__%s__%s" % (joint, mark)] + B.grain(np.array(at, float)))
        return m
    build.__name__ = name
    return T.model(build)


B.body("SunScarab", 15, crown=("HeadGlow", "SunGlow"))
marked("SunScarabBody", ("Sun", "Crown", (0, 98, -46)), ("Sun", "Ball", (0, 98, -46)), ("ShinFL", "FootL", (-66, 2, -72)), ("ShinFR", "FootR", (66, 2, -72)))
B.sign("SunScarab", 60)


@T.model
def SunScarabRim():
    """the ring of fire in the sign, in pieces from its right end over the top to its left: each comes when the fire has got there"""
    m = F.Set("SunScarabRim", grow=1.0, reach=6)
    g = m.cubes(U, (-32 * U, -2 * U, -4 * U), (32 * U, 20 * U, 4 * U))
    r, a = np.hypot(g.X, g.Y) / U, np.degrees(np.arctan2(g.Y, g.X))
    on = (r > 12.4) & (r < 15.3) & (np.abs(g.Z) < 3.6 * U) & (g.Y > -2 * U)
    for i in range(15):
        g.put("GlowR%02d" % (i + 1), on & (a >= -8 + 13.1 * i) & (a < -8 + 13.1 * (i + 1)))
    return m


# ------------------------------------------------------------------------------------------------ the desert

HOLE = (-132, 132, -118, 80)                                            # where the moving blocks lie: x, z


def dune(x, z, seed=0):
    """how high the still dunes are: long crests, higher the farther away from the middle"""
    far = np.maximum(np.maximum(np.abs(x) - 120, 0), np.maximum(-z - 100, 0) * .8)
    wave = np.sin(x / 47 + 1.4 * np.sin(z / 60 + seed) + seed) + .6 * np.sin((x + z) / 31 + 2 * seed)
    return 3 + .33 * far + (2 + .11 * far) * wave


@T.model
def SunScarabDunes():
    m = F.Set("SunScarabDunes", studs=0, grow=1.0, reach=20)
    s = 5
    g = m.cubes(s, (-260, -15, -270), (260, 90, 215))
    x, z = g.X[:, 0, :], g.Z[:, 0, :]
    high = dune(x, z)
    front = z > 80
    high = np.where(front, np.where(np.abs(x + 25) < 60, 0, np.clip(.16 * (np.abs(x + 25) - 60), 0, 30) + 4 * np.sin(z / 24 + x / 40)), high)
    high = np.minimum(high, 84)
    key = np.array(("Glass", "GlassM", "Glass", "Plum"), object)[(T.K.hash3(np.floor(x / 20).astype(int), 0, np.floor(z / 15).astype(int), 5) * 3.99).astype(int)]
    drift = T.K.noise(x / 38 + z / 90, 0 * x, z / 17, 6)
    key[drift > .66] = "Dust"
    key[drift > .8] = "Ember"
    q = s * np.round(high / s)
    crest = (q > np.roll(q, 1, 1)) & (q > np.roll(q, 5, 1)) & (q > 10)                                      # a crest catches the light on the side of the black sun
    key[crest] = "Ember"
    inside = (x > HOLE[0]) & (x < HOLE[1]) & (z > HOLE[2]) & (z < HOLE[3])
    q[inside | (front & (np.abs(x) < 110))] = -15
    F.land(g, q, key)
    return m


@T.model
def SunScarabFront():
    """the ground before the lens (z 80 to 200): low ripples that the wind has drawn into the black glass, their edges pale, dust between them"""
    m = F.Set("SunScarabFront", grow=1.0, reach=8)
    s = 2.5
    g = m.cubes(s, (-110, -7.5, 80), (110, 7.5, 200))
    x, z = g.X[:, 0, :], g.Z[:, 0, :]
    way = z / 13 + x / 60 + 2.2 * T.K.noise(x / 30, 0 * x, z / 30, 3) + 1.2 * T.K.noise(x / 11, 0 * x, z / 11, 4)
    ripple = way % 1
    side = np.abs(x + 22) > 34 + 8 * T.K.noise(x / 9, 0 * x, z / 9, 9)                                       # the lens goes over the low middle
    high = np.where(ripple > .55, 0.0, -s) + np.where(side & (ripple > .68), s, 0) + np.where(side & (np.abs(x + 22) > 62) & (ripple > .6), s, 0)
    dice, _ = F.slabs(x, z, (10, 30), (7.5, 15), 21)
    key = np.array(("Glass", "GlassM", "Glass", "Plum"), object)[(dice[..., 1] * 4).astype(int)]
    key[(ripple < .55) & (T.K.noise(x / 26, 0 * x, z / 26, 12) > .5)] = "Dust"
    key[(ripple > .55) & (ripple < .66)] = "GlassL"
    F.land(g, high, key)
    return m


@T.model
def SunScarabFar():
    """a chain of dunes far off, no more than its outline"""
    m = F.Set("SunScarabFar", grow=1.0, reach=30)
    g = m.cubes(12, (-300, -12, -48), (300, 132, 48))
    x, z = g.X[:, 0, :], g.Z[:, 0, :]
    top = 40 + 34 * np.sin(x / 70 + .5) + 22 * np.sin(x / 31 + 2) - np.abs(z) * .9 - .1 * np.abs(x)
    F.land(g, top, "Plum")
    g.put("Ember", g.top() & (g.Y > 14) & (g.Z < 0))
    return m


@T.model
def SunScarabStone():
    """one block of the desert, its top at 0, a slanted edge round it that catches the light: 18 triangles, the film moves some hundred of them and gives them their colour"""
    m = B.Raw("SunScarabStone")
    w, e, foot = 5.35, .9, -46.0
    ring = lambda q, y: [np.array((x * q, y, z * q)) for x, z in ((-1, -1), (-1, 1), (1, 1), (1, -1))]        # noqa: E731
    top, lip, low = ring(w - e, 0), ring(w, -e), ring(w, foot)
    quads = [(top, (.86,) * 4)]
    for i in range(4):
        j = (i + 1) % 4
        quads += [([lip[i], lip[j], top[j], top[i]], (1.0,) * 4), ([low[i], low[j], lip[j], lip[i]], (.12, .12, .62, .62))]
    v = np.array([q for q, _ in quads]).reshape(-1, 3)
    c = np.array([q for _, q in quads]).reshape(-1, 1) * np.ones(3)
    n = np.repeat([np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])) for q, _ in quads], 4, 0)
    n /= np.linalg.norm(n, axis=1)[:, None]
    assert (n[:4, 1] > .9).all() and all((n[4 * k] * v[4 * k:4 * k + 4].mean(0))[[0, 2]].sum() > 0 for k in range(1, 9)), "a side is inside out"
    m.raw.append(["Tint", v, (np.array((0, 1, 2, 0, 2, 3)) + 4 * np.arange(len(quads))[:, None]).reshape(-1, 3), c, n])
    return m


@T.model
def SunScarabFloor():
    """the ground under the moving blocks"""
    m = F.Set("SunScarabFloor", grow=1.0, reach=10)
    s = 5
    g = m.cubes(s, (-140, -10, -125), (140, 5, 85))
    x, z = g.X[:, 0, :], g.Z[:, 0, :]
    dice, _ = F.slabs(x, z, (15, 45), (10, 25), 12)
    key = np.array(("Glass", "GlassM", "Glass", "Plum"), object)[(dice[..., 1] * 4).astype(int)]
    key[T.K.noise(x / 14, 0 * x, z / 7, 6) > .66] = "GlassL"
    F.land(g, np.where(dice[..., 0] > .8, -5.0, 0.0), key)
    return m


@T.model
def SunScarabHeart():
    """what burns under the blocks while it crosses: a low dome of light, its middle at 0"""
    m = F.Set("SunScarabHeart", grow=1.0, reach=4)
    g = m.cubes(5, (-40, -10, -40), (40, 30, 40))
    q = np.sqrt((g.X / 36) ** 2 + (np.maximum(g.Y, 0) / 25) ** 2 + (g.Z / 36) ** 2)
    g.put("GlowHeart", q < 1)
    g.heat(q < 1, 1.15 - .75 * q)
    return m


@T.model
def SunScarabObelisk():
    """a needle of black glass, 130 high, a point of gold, a line of fire in its front"""
    m = F.Set("SunScarabObelisk", grow=1.2, reach=24)
    g = m.cubes(3, (-15, -3, -15), (15, 132, 15))
    x, y, z = np.abs(g.X), g.Y, np.abs(g.Z)
    w = np.where(y < 6, 13.5, np.where(y < 9, 11, 9.5 - 3.2 * np.clip(y / 114, 0, 1)))
    on = (np.maximum(x, z) < w) & (y < 114)
    F.blocks(g, on, ("Glass", "GlassM"), 21, 3)
    g.put("Gold", on & (y < 9) & (y > 6))
    tip = (np.maximum(x, z) < 7.5 * (1 - (y - 114) / 19)) & (y >= 114)
    g.put("GoldL", tip)
    g.put("Gold", on & (y > 108))
    line = (x < 1.6) & (g.Z > 4) & (y > 15) & (y < 102) & (y % 24 > 5)
    first = on & line & ~np.roll(on, -1, 2)
    g.put("GlowLine", first)
    return m


# ------------------------------------------------------------------------------------------------ its home

@T.model
def SunScarabHall():
    """the floor: great plates of black glass, gold in some of the joints, light in others"""
    m = F.Set("SunScarabHall", studs=5, grow=1.1, reach=14)
    s = 2.5
    g = m.cubes(s, (-190, -5, -170), (190, 5, 175))
    x, z = g.X[:, 0, :], g.Z[:, 0, :]
    dice, edge = F.slabs(x, z, (22, 40), (20, 32), 31)
    key = np.array(("Glass", "GlassM", "Plum", "GlassM"), object)[(dice[..., 1] * 4).astype(int)]
    high = np.zeros(x.shape)
    way = np.abs(x) < 26                                                  # the way of the procession: clay with an edge of gold
    key[way] = np.where((np.floor(z / 15) % 2 == 0)[way], "Clay", "ClayL")
    key[(np.abs(x) > 26) & (np.abs(x) < 31)] = "Gold"
    seam = edge & ~way & (np.abs(x) > 31)
    lit = seam & (T.K.noise(x / 30, 0 * x, z / 30, 5) > .56)
    key[seam & ~lit] = "GoldD"
    high[lit] = -s
    F.land(g, high, key)
    q = m.cubes(s, (-190, -s, -170), (190, 0, 175), at=(0, -.4 * s, 0))
    q.put("GlowSeam", lit[:, None, :] & np.ones(q.n, bool))
    return m


@T.model
def SunScarabDais():
    """what it stands on: two low broad steps, gold on their edges, a row of small suns in the front of the upper one"""
    m = F.Set("SunScarabDais", studs=0, grow=1.2, reach=20)
    s = 1.5
    g = m.cubes(s, (-129, 0, -117), (129, 6, 102))
    x, y, z = np.abs(g.X), g.Y, g.Z
    for i, k in enumerate(("GlassM", "Plum")):
        w, a, b = 129 - 12 * i, -117 + 9 * i, 102 - 9 * i
        on = (x < w) & (y > 3 * i) & (y < 3 * (i + 1)) & (z > a) & (z < b)
        F.blocks(g, on, (k, ("Glass", "PlumM")[i]), 24, i)
        g.put("Gold", on & (y > 3 * i + 1.5) & ((x > w - 3) | (z > b - 3)))
    g.put("GlowSun", (np.abs((g.X + 13.5) % 27 - 13.5) < 4.5) & (z > 91.5) & (z < 93) & (y > 3) & (y < 4.5))
    return m


@T.model
def SunScarabPillar():
    """a pillar of the hall, 168 high: a bundle of reeds in clay and gold that opens to a cup; its painted bands"""
    m = F.Set("SunScarabPillar", grow=1.25, reach=30)
    s = 3
    g = m.cubes(s, (-30, 0, -30), (30, 171, 30))
    x, y, z = g.X, g.Y, g.Z
    ax, az = np.abs(x), np.abs(z)
    round_ = lambda r: (np.maximum(ax, az) < r) & (ax + az < 1.5 * r)       # noqa: E731
    g.put("Glass", (y < 6) & (np.maximum(ax, az) < 27))
    g.put("Gold", (y > 6) & (y < 9) & round_(24))
    shaft = (y > 9) & (y < 132) & round_(np.where(y < 24, 16.6 + (y - 9) * .13, 18.5))
    F.blocks(g, shaft, ("Clay", "PlumM", "Clay"), 21, 7)
    reed = shaft & ((np.abs(ax - 9) < 1.6) & (az > 14) | (np.abs(az - 9) < 1.6) & (ax > 14))                # grooves between the reeds
    g.put("Plum", reed)
    for lo, hi, r, k in ((24, 27, 20, "Gold"), (75, 78, 20, "Gold"), (78, 90, 19.6, "Lapis"), (90, 93, 20, "Gold"), (120, 123, 20, "Gold"), (123, 129, 19.6, "Lapis"), (129, 132, 20, "Gold")):
        g.put(k, (y > lo) & (y < hi) & round_(r))
    for i, (lo, hi, r) in enumerate(((132, 138, 19.5), (138, 144, 22.5), (144, 150, 25.5), (150, 156, 28.5))):       # the cup
        on = (y > lo) & (y < hi) & round_(r)
        g.put(("ClayL", "Clay", "ClayL", "Clay")[i], on)
        g.put("GoldL" if i == 3 else "Gold", on & (y > hi - 3))
    g.put("Glass", (y > 156) & (y < 168) & (np.maximum(ax, az) < 18))
    for a, b in ((g.Z, ax), (g.X, az)):                                        # light in the painted bands, on all four sides
        g.put("GlowBand", (np.abs(a) > 18) & (b < 5) & (y > 81) & (y < 87) & round_(20))
    return m


@T.model
def SunScarabBeam():
    """what lies on the pillars of one side, 330 long (z): a hollow cornice, gold below, a row of suns"""
    m = F.Set("SunScarabBeam", grow=1.2, reach=30)
    s = 3
    g = m.cubes(s, (-27, 0, -165), (27, 39, 165))
    x, y, z = np.abs(g.X), g.Y, g.Z
    F.blocks(g, (x < 21) & (y < 24), ("Clay", "ClayL", "Clay"), 33, 2)
    g.put("Gold", (x < 21) & (y < 3))
    for i, (lo, hi, w) in enumerate(((24, 27, 21), (27, 30, 22.5), (30, 36, 25.5), (36, 39, 27))):
        g.put(("Gold", "PlumM", "Plum", "GoldL")[i], (x < w) & (y > lo) & (y < hi))
    sun = np.hypot((z + 30) % 60 - 30, y - 13.5)
    g.put("Gold", (x > 18) & (x < 21) & (sun < 9.5) & (y < 24))
    g.put("GlowSun", (x > 18) & (x < 21) & (sun < 5.5))
    return m


@T.model
def SunScarabPylon():
    """one half of the gate behind it: a tower that leans in, a cornice, a tall window of light"""
    m = F.Set("SunScarabPylon", grow=1.2, reach=30)
    s = 4
    g = m.cubes(s, (-56, 0, -16), (56, 180, 16))
    x, y, z = np.abs(g.X), g.Y, g.Z
    w = 54 - .1 * y
    on = (x < w) & (y < 160) & (np.abs(z) < 14 - .03 * y)
    F.blocks(g, on, ("Clay", "PlumM", "Clay"), 32, 4)
    g.put("Gold", on & (x > w - 4) & (z > 4))
    for lo, hi, a, k in ((160, 164, 40, "Gold"), (164, 172, 42, "Plum"), (172, 180, 46, "GoldL")):
        g.put(k, (y > lo) & (y < hi) & (x < a) & (np.abs(z) < 14))
    first = on & ~np.roll(on, -1, 2)
    slit = first & (np.abs(x - 22) < 5) & (y > 44) & (y < 128)
    g.put("GlowSlit", slit)
    return m
