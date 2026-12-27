"""hub_sets (2026-12-27): the models that the films in the hub got with the owner's notes of that day, in three packs of setkit.
  Shrine  the wind shrine of CALL THEM BACK! (Cine/SetsCallBack): a round terrace with a great bell, islets as stepping stones, pinwheels
  Heaven  the golden hall of the bundles (Cine/SetsBundle): ten arches of white blocks, a dome of cloud with a round window, a halo
  Ribbon  the pet gift's ribbon and bow (Cine/SetsGift): one wide band of cloth over the lid and down the walls, a closed bow
    "<blender.exe>" -b --factory-startup -t 3 -P tools/art/hub_sets.py -- <pack> [only=...] [views]
Game axes and studs: +X right, +Y up, -Z front."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import blockkit as B  # noqa: E402
import setkit as T  # noqa: E402

S = T.S
PACK = sys.argv[sys.argv.index("--") + 1]
T.paint("pearl", (226, 222, 246), (255, 252, 246))
T.paint("lilac", (150, 128, 214), (206, 186, 250))
T.paint("turf", (74, 160, 92), (150, 220, 118), S.LEAF)
T.paint("crag", (128, 112, 160), (196, 178, 206), S.EARTH)
T.paint("blossom", (236, 116, 184), (255, 190, 226), S.ROSE)
T.paint("azure", (40, 130, 240), (110, 200, 255), S.SEA)
CLOTH = ((206, 206, 206), (255, 255, 255))  # the ribbon's own colour comes from the film: here only how light it is
HEM, FOLD = ((150, 150, 150), (196, 196, 196)), ((112, 112, 112), (150, 150, 150))


def block(size, r=.24, taper=(1, 1)):
    return S.rbox(size, r * min(size), 1, taper)


def brick(size, bevel=.24, taper=(1, 1)):
    """the same for 44 triangles, for what there are many of"""
    w, h, d = size
    v, _, f = B._box((w, d, h), bevel * min(size), taper)
    return S.Solid(np.c_[v[:, 0], v[:, 2], -v[:, 1]], f, 50)


def model(pack):
    return T.model if pack == PACK else lambda fn: fn


def rocks(m, wide, deep, tall, seed, top=-2.4, levels=4, z=0):
    """the crag under an isle: rings of blocks that grow narrower downwards"""
    rnd = np.random.default_rng(seed)
    for k in range(levels):
        u = k / levels
        rx, rz, h = wide / 2 * (1 - u) ** .8, deep / 2 * (1 - u) ** .8, tall / levels
        n = max(3, round(7 * (1 - u) + 2))
        for i in range(n):
            a = math.tau * (i + .5 * (k % 2)) / n
            s = 1.15 * max(rx, rz) * math.sin(math.pi / n) * 2
            w = min(s, max(rx, rz)) * rnd.uniform(.95, 1.15)
            m.add(block((w, h * 1.35, w * .9), .2, (1.16, 1.16)), "crag", at=(math.cos(a) * max(rx - w * .42, 0), top - h * (k + .55), z + math.sin(a) * max(rz - w * .42, 0)), rot=(rnd.uniform(-5, 5), -math.degrees(a) + 90 + rnd.uniform(-9, 9), rnd.uniform(-5, 5)))
        m.add(block((max(1.5 * rx, 2), h * 1.3, max(1.5 * rz, 2)), .2), "crag", at=(0, top - h * (k + .6), z))


def flowers(m, spots, seed):
    rnd = np.random.default_rng(seed)
    for x, y, z in spots:
        for j in range(3):
            dx, dz, h = rnd.uniform(-1.7, 1.7), rnd.uniform(-1.7, 1.7), rnd.uniform(1.1, 2.3)
            m.add(S.rbox((.45, h, .45), .1), "leaf", at=(x + dx, y + h / 2 - .1, z + dz))
            m.add(S.rbox((1.6, 1.1, 1.6), .4), ("blossom", "gold2", "cloud")[(j + int(abs(x))) % 3], at=(x + dx, y + h + .15, z + dz), rot=(0, rnd.uniform(0, 90), 0))


def wings(m, H, at, paints=(("cloud", "pearl"), "gold", "gold2"), n=(5, 4), part=""):
    rows = S.wing(H, great=paints[0], mid=paints[1], arm=paints[2], n=n, steps=1, fine=3, deep=.13)
    m.group(rows, at=at, part=part)
    m.group(rows, at=at, part=part, mirror=True)


# ---------------------------------------------------------------------------------------------------------------- Shrine

@model("Shrine")
def ShrineTerrace():
    """a round terrace, 50 across, its floor at y 0; 0, 0, 0 = the brink he stands on, its middle 22 behind that (+Z)"""
    m = T.Set("ShrineTerrace", grow=1.5, reach=30)
    c = (0, 0, 22)
    m.add(S.lathe([(0, -4), (24.2, -4), (25, -3.4), (25, -.7), (24.4, 0), (0, 0)], n=40), "pearl", at=c)
    m.add(S.lathe([(0, -7.6), (22.4, -7.6), (23, -7), (23, -3.6), (0, -3.6)], n=36), "lilac", at=c)
    for i in range(28):  # a rim of gold blocks let into the edge
        a = math.tau * (i + .5) / 28
        m.add(S.rbox((3.4, 1.5, 1.4), .3), "gold", at=(25 * math.sin(a), -2.1, 22 + 25 * math.cos(a)), rot=(0, math.degrees(a), 0))
    for r, h, k in ((18.4, .14, "gold"), (17.2, .28, "pearl"), (12, .42, "lilac"), (11, .56, "pearl")):
        m.add(S.lathe([(0, -1), (r, -1), (r, h - .06), (r - .1, h), (0, h)], n=40), k, at=c)
    for s in (1, -1):  # a pair of wings lies in the floor
        rows = S.wing(9.4, great=("gold2", "gold"), mid="gold", arm="gold2", n=(5, 0), steps=1, fine=3, deep=.05)
        for q, p in rows:
            q = q.mirror() if s < 0 else q
            m.add(q.at((0, 0, 0), (-90, 0, 0)), p, at=(s * .8, .62, 24))
    rocks(m, 40, 40, 34, 3, -7, z=22)
    for x, z, w in ((-21, 34, 7), (21.5, 33, 6), (-23.6, 14, 5), (23.4, 12, 5.4)):  # turf hangs over the edge here and there
        m.add(block((w, 2.6, w * .9), .3), "turf", at=(x, .2, z), rot=(0, 30 * x, 0))
        flowers(m, [(x * .98, 1.3, z)], int(z))
    return m


@model("Shrine")
def ShrineArch():
    """the arch of the great bell, 58 wide and 50 tall; origin: on the floor between its feet. The bell hangs at y 35"""
    m = T.Set("ShrineArch", grow=1.4, reach=20)
    for s in (1, -1):
        x = 19 * s
        m.add(block((9, 3, 9), .2), "lilac", at=(x, 1.2, 0))
        m.add(block((7.4, 2.2, 7.4), .2), "gold", at=(x, 3.4, 0))
        for k in range(4):
            m.add(block((5.8 - .2 * k, 7.6, 5.8 - .2 * k), .16), "pearl", at=(x, 8 + 7.3 * k, 0))
            m.add(S.rbox((6.1 - .2 * k, .8, 6.1 - .2 * k), .25), "gold", at=(x, 11.7 + 7.3 * k, 0))
        m.add(block((8.4, 2.6, 8), .22), "gold2", at=(x, 35, 0))
        m.add(block((5, 6, 5), .18), "pearl", at=(x, 38, 0))
        m.add(block((5, 5, 3.4), .2), "azure", at=(x, 29.4, -2.2))
    m.add(block((40, 3, 4), .22), "lilac", at=(0, 31.2, 0))
    xs = np.linspace(-29, 29, 13)
    up = lambda x: 37.6 + .0095 * x * x  # noqa: E731  its ends sweep up
    m.add(S.plate([(x, up(x) - 1.8) for x in xs] + [(x * 1.03, up(x) + 1.9) for x in xs[::-1]], 7, .7, 1), "pearl")
    m.add(S.plate([(x, up(x) + 1.7) for x in xs] + [(x * 1.03, up(x) + 3.7) for x in xs[::-1]], 9, .7, 1), "gold")
    wings(m, 11, (0, 43.4, 0))
    m.add(S.ball((6.4, 6.4, 4.4), 12, 6, 2.6), "gold2", at=(0, 43.6, 0))
    return m


@model("Shrine")
def ShrineBell():
    """the great bell; origin: the point it hangs from, so that it swings about it"""
    m = T.Set("ShrineBell", grow=1.6, reach=10)
    m.add(S.lathe([(0, -14.6), (5.6, -14.6), (7, -14.9), (7.4, -14.2), (6.7, -12.6), (5.6, -9.4), (4.9, -6.2), (3.6, -3.8), (0, -3)], n=22), "gold")
    m.add(S.lathe([(0, -13), (6.9, -13), (7.15, -12.7), (6.9, -12), (0, -12)], n=22), "gold2")
    m.add(S.lathe([(0, -7.4), (5.2, -7.4), (5.5, -7.1), (5.2, -6.6), (0, -6.6)], n=22), "azure")
    m.add(S.tube([(0, 1, 0), (0, -3.6, 0)], .7, 8), "lilac")
    m.add(S.rbox((3, 2.4, 3), .5), "gold2", at=(0, -2.9, 0))
    m.add(S.ball((2.6, 2.6, 2.6), 10, 6), "amber", at=(0, -15.4, 0))
    return m


@model("Shrine")
def ShrineIsle():
    """a stepping stone in the sky: turf 28 x 22, its top at y 0, flat where they run (|x| < 9)"""
    m = T.Set("ShrineIsle", grow=1.5, reach=14)
    m.add(S.rbox((28, 3.6, 22), 1.1, 2), "turf", at=(0, -1.8, 0))
    m.add(S.rbox((26.4, 2.4, 20.4), .7), "crag", at=(0, -4, 0), tone=((120, 92, 96), (176, 138, 122)))
    rocks(m, 25, 20, 20, 8, -4.8, 3)
    for x, z, w in ((-12, 7, 4), (12.4, -6, 4.6), (11, 8.4, 3)):
        m.add(block((w, w * .8, w), .24), "pearl", at=(x, .7, z), rot=(4, 40 * z, 5))
    flowers(m, [(-11.6, 0, -6), (11.6, 0, 2.6), (-11, 0, 1)], 5)
    return m


@model("Shrine")
def ShrineFar():
    """the isle they ran away to: 56 x 44, its top at y 0; a gate of its own, a tree in blossom and a fall over its right edge"""
    m = T.Set("ShrineFar", grow=1.4, reach=20)
    m.add(S.rbox((56, 5, 44), 1.4, 2), "turf", at=(0, -2.5, 0))
    m.add(S.rbox((53, 3, 41), .8), "crag", at=(0, -5.6, 0), tone=((120, 92, 96), (176, 138, 122)))
    rocks(m, 50, 40, 40, 21, -6.4)
    for s in (1, -1):  # the small gate
        m.add(block((3.4, 17, 3.4), .18), "pearl", at=(9 * s, 8.4, -12))
        m.add(block((4.6, 2, 4.6), .2), "gold", at=(9 * s, .9, -12))
    m.add(block((26, 2.6, 4), .3), "gold", at=(0, 18, -12))
    m.add(block((21, 1.8, 2.6), .25), "lilac", at=(0, 14.2, -12))
    wings(m, 5, (0, 19.6, -12))
    path = [S.bezier(((-19, -1, -3), (-20, 8, -3), (-15, 12, -3), (-17, 19, -3)), t) for t in np.linspace(0, 1, 6)]
    m.add(S.tube(path, [2.4, 1.9, 1.7, 1.5, 1.3, 1.1], 8, power=3), "bark")
    rnd = np.random.default_rng(4)
    for x, y, z, w in ((-17, 21, -3, 13), (-24, 18, 0, 9), (-11, 18.6, 1, 9), (-16, 27, -4, 9), (-20, 20, -9, 9), (-13, 23, -8, 8)):
        m.add(block((w, w * .72, w), .26), "blossom", at=(x, y, z), rot=(rnd.uniform(-6, 6), rnd.uniform(0, 90), rnd.uniform(-6, 6)))
    for i, x in enumerate(np.linspace(16, 25, 5)):  # the fall
        w = rnd.uniform(1.4, 1.8)
        m.add(S.tube([(x, -.3, 8), (x, .3, 19), (x, -1.4, 23), (x, -8, 24.2), (x, -58, 25.6)], [w * .8, w, w, w * 1.05, w * 1.4], 8, .7, 70, up=(0, 1, .4)), "foam" if i % 2 else "water")
    for i in range(6):
        a = 1.05 * i
        m.add(S.ball((7, 6, 7), 8, 5, 2.4), "foam", at=(20.5 + 6 * math.cos(a), -58, 26 + 4 * math.sin(a)))
    flowers(m, [(-22, 0, 14), (9, 0, 16), (-8, 0, 17), (23, 0, -12)], 9)
    return m


@model("Shrine")
def ShrineWheel():
    """a pinwheel on a post, 13 tall; its wheel turns about the z axis at y 10"""
    m = T.Set("ShrineWheel", loose=True, grow=1.4, reach=8)
    m.add(block((1.1, 10.6, 1.1), .2), "pearl", at=(0, 5.2, 0))
    m.add(block((2.2, 1, 2.2), .24), "gold", at=(0, .4, 0))
    m.add(S.ball((1.6, 1.6, 1.6), 10, 6), "gold", at=(0, 10.8, 0))
    for i in range(6):
        o = S.blade(.1, .35, .52, 3.5, 1.7, .16, n=3)
        s = S.plate(o, .42, .14, 1).at((0, 0, 0), (14, 0, 0)).at((0, 0, 0), (0, 0, 60 * i))
        m.add(s, ("azure", "cloud", "gold2")[i % 3], at=(0, 10, -1.2), part="Wheel", keep=True)
    m.add(S.ball((1.5, 1.5, 1.3), 10, 6), "gold", at=(0, 10, -1.3), part="Wheel", keep=True)
    return m


# ---------------------------------------------------------------------------------------------------------------- Heaven

BAYS, R = 10, 40


@model("Heaven")
def HeavenFloor():
    """the round floor of the hall, 92 across, its top at y 0 in the middle; gold rays run out from a round stone in the middle"""
    m = T.Set("HeavenFloor", grow=1.7, reach=30)
    m.add(S.lathe([(0, -5), (45, -5), (46, -4.2), (46, -.8), (45.2, 0), (0, 0)], n=50), "pearl")
    for r, h, k in ((37.4, .12, "gold"), (36.2, .24, "pearl"), (13.4, .36, "gold"), (12.2, .48, "ivory")):
        m.add(S.lathe([(0, -1), (r, -1), (r, h - .05), (r - .1, h), (0, h)], n=50), k)
    for i in range(20):
        a = 18 * i + 9
        long = 33.6 if i % 2 else 27
        o = [(-.5, 15.4), (.5, 15.4), (1.5, long - 3), (0, long), (-1.5, long - 3)]
        s = S.plate(S.rounded(o, .3, 1), .5, .12, 1).at((0, 0, 0), (-90, 0, 0)).at((0, 0, 0), (0, a, 0))
        m.add(s, "gold2" if i % 2 else "gold", at=(0, .1, 0))
    rnd = np.random.default_rng(12)
    for i in range(44):  # it lies on a bank of cloud
        a, w = math.tau * i / 44, rnd.uniform(7, 12)
        m.add(block((w, w * .75, w), .27), "cloud", at=((48 + rnd.uniform(-1, 5)) * math.sin(a), -4.6 + rnd.uniform(-1.5, 1), (48 + rnd.uniform(-1, 5)) * math.cos(a)), rot=(rnd.uniform(-7, 7), rnd.uniform(0, 90), rnd.uniform(-7, 7)))
    return m


@model("Heaven")
def HeavenArches():
    """ten arches of white blocks round the floor, 46 tall, each pillar with a gold foot and head, a wing over every second one"""
    m = T.Set("HeavenArches", grow=1.3, reach=18)
    half = R * math.sin(math.pi / BAYS)
    for i in range(BAYS):
        a = 360 / BAYS * i
        spot = lambda x, y, z, a=a: (x * math.cos(math.radians(a)) + z * math.sin(math.radians(a)), y, -x * math.sin(math.radians(a)) + z * math.cos(math.radians(a)))  # noqa: E731
        m.add(brick((7.4, 2.4, 7.4), .2), "gold", at=spot(0, 1.2, R), rot=(0, a, 0))
        for k in range(3):
            m.add(brick((5.4, 7.8, 5.4), .2), "ivory", at=spot(0, 6 + 7.5 * k, R), rot=(0, a, 0))
        m.add(brick((7, 2.4, 7), .24), "gold2", at=spot(0, 26, R), rot=(0, a, 0))
        b, far = a + 180 / BAYS, R * math.cos(math.pi / BAYS)
        turn = lambda x, y, z, b=b: (x * math.cos(math.radians(b)) + z * math.sin(math.radians(b)), y, -x * math.sin(math.radians(b)) + z * math.cos(math.radians(b)))  # noqa: E731
        for k in range(7):  # the arch out of seven stones
            t = math.radians(-90 + 180 * (k + .5) / 7)
            r = half - 1.6
            m.add(brick((5.6, 4.6, 5 if k % 2 else 5.5), .2), "gold2" if k == 3 else "ivory" if k % 2 == 0 else "cloud", at=turn(r * math.sin(t), 27.2 + r * math.cos(t), far), rot=S.turn(0, b, 0) @ S.turn(0, 0, -math.degrees(t)))
        m.add(brick((2 * half * 1.04, 3, 4.4), .24), "gold", at=turn(0, 42.4, far), rot=(0, b, 0))
        if i % 2 == 0:
            for s in (1, -1):
                for q, p in S.wing(6.4, great=("cloud", "ivory"), mid="gold", arm="gold2", n=(4, 0), steps=1, fine=3, deep=.14):
                    q = q.mirror() if s < 0 else q
                    m.add(q, p, at=turn(0, 36.6, far - 3.4), rot=(0, b, 0))
    return m


@model("Heaven")
def HeavenDome():
    """the dome of cloud blocks over the arches, open in the middle: a round window with a gold rim, 25 across, at y 75"""
    m = T.Set("HeavenDome", grow=1.3, reach=26)
    rnd = np.random.default_rng(31)
    for k in range(6):
        e = math.radians(6 + 11.4 * k)
        r, y = 42 * math.cos(e), 45 + 32 * math.sin(e)
        n = max(9, round(math.tau * r / 10.4))
        for i in range(n):
            a = math.tau * (i + .5 * (k % 2)) / n
            w = math.tau * r / n * rnd.uniform(1.12, 1.3)
            m.add(brick((w, 10.5 * rnd.uniform(.95, 1.15), 8), .27), "cloud", at=(r * math.sin(a), y + rnd.uniform(-.6, .6), r * math.cos(a)),
                  rot=S.turn(0, math.degrees(a), 0) @ S.turn(-math.degrees(e) * .8 + rnd.uniform(-5, 5), 0, rnd.uniform(-5, 5)))
    loop = [(12.8, -1.6), (15, -1.6), (15.8, 0), (15, 1.6), (12.8, 1.6), (12.2, 0)]
    m.add(S.hoop(loop, n=36), "gold", at=(0, 75.4, 0), rot=(90, 0, 0))
    return m


@model("Heaven")
def HeavenHalo():
    """a ring of gold, 11 across, upright (its hole looks along z); GlowRim = a line of light on its inner side"""
    m = T.Set("HeavenHalo", loose=True, grow=1.5, reach=6)
    circle = lambda r, t, n: [(r + t * math.cos(math.tau * i / n), t * math.sin(math.tau * i / n)) for i in range(n)]  # noqa: E731
    m.add(S.hoop(circle(5, .62, 8), n=40), "gold2")
    m.add(S.hoop(circle(4.42, .16, 6), n=40), "glow", part="GlowRim")
    return m


@model("Heaven")
def HeavenPerch():
    """the round stone in the middle that the pet comes down on: 20 across, its top at y 1.6"""
    m = T.Set("HeavenPerch", grow=1.8, reach=10)
    m.add(S.lathe([(0, -.4), (10.4, -.4), (10.8, 0), (10.8, .6), (10.4, .9), (0, .9)], n=36), "gold")
    m.add(S.lathe([(0, .4), (9.6, .4), (9.7, 1.4), (9.3, 1.6), (0, 1.6)], n=36), "cloud")
    return m


# ---------------------------------------------------------------------------------------------------------------- Ribbon

HALF = 5.5  # half its width


def band(m, path, thick=.8, up=(1, 0, 0), wide=HALF):
    """a band of cloth along a path: the cloth, a hem sewn along each edge, a light stripe down its middle"""
    path = np.array(path, float)
    side = np.array(up, float)
    strip = lambda x, r, w, tone, part: m.add(S.tube(path + side * x, r, 16, w / r, 40, up=up, power=7), "tint", part=part, tone=tone, up=(0, 1, 0), keep=True)  # noqa: E731
    strip(0, thick, wide, CLOTH, "TintRib")  # parts of their own: what lies on a mesh leaves dark spots in its light
    for s in (1, -1):
        strip(s * (wide - .95), thick + .1, .42, HEM, "TintRibHem")
    strip(0, thick + .12, 1.7, ((232, 232, 232), (255, 255, 255)), "TintRibMid")


@model("Ribbon")
def GiftBandWall():
    """the ribbon down one wall of the gift (film_sets.GiftWall: 44 wide, 36 tall, its outside at z -2); origin as the wall's"""
    m = T.Set("GiftBandWall", loose=True, grow=1.6, reach=6)
    band(m, [(0, .1, -2.3), (0, 12, -2.3), (0, 24, -2.3), (0, 35.9, -2.3)])
    return m


@model("Ribbon")
def GiftBandLid():
    """the ribbon crossed over the lid (film_sets.GiftLid) and down over its rim; origin as the lid's"""
    m = T.Set("GiftBandLid", loose=True, grow=1.6, reach=6)
    for i in range(4):
        d = np.array((round(math.sin(i * math.pi / 2)), 0, round(math.cos(i * math.pi / 2))), float)
        lift = .03 * (i % 2)  # they cross under the bow
        band(m, [d * r + (0, y + lift, 0) for r, y in ((1, 6.6), (13, 6.6), (24.4, 6.6), (26, 6.25), (26.75, 5.2), (26.8, 3.6), (26.8, -4.4))], up=(d[2], 0, -d[0]))
    return m


@model("Ribbon")
def GiftBow():
    """the bow, 50 wide, 20 tall: two plump loops that are closed (the back of the cloth fills them), a knot, two tails that lie on the lid in
    front and two behind; origin: the bottom of its knot, 5 over the lid's own"""
    m = T.Set("GiftBow", grow=1.7, reach=12)
    for s in (1, -1):
        outer, inner = [], []
        for k in range(22):
            t = math.tau * k / 22
            u = .5 - .5 * math.cos(t)
            fat = 8.4 * math.sin(t) * (.34 + .66 * u ** .8)
            for out, L, more in ((outer, 23.5, 0), (inner, 21.6, 1.5)):
                x, y = 1.2 + L * u, fat - math.copysign(min(more, abs(fat) * .7), fat)
                c, d = math.cos(math.radians(17)), math.sin(math.radians(17))
                out.append((x * c - y * d, 5.6 + x * d + y * c))
        flip = lambda q: q if s > 0 else q.mirror()  # noqa: E731
        ring = np.array([(x, y, 0) for x, y in outer])
        root = np.array([.72 + .28 * min(1, x / 9) for x, _ in outer])
        m.add(flip(S.tube(ring, 1.15 * root, 12, 6 / 1.15, 50, up=(0, 0, 1), closed=True, power=6)), "tint", part="TintRib", tone=CLOTH)
        for z in (5.1, -5.1):
            m.add(flip(S.tube(ring + (0, 0, z), 1.27 * root, 8, .36, 50, up=(0, 0, 1), closed=True, power=5)), "tint", part="TintRib", tone=HEM)
        m.add(flip(S.plate(inner, 7.4, .8, 2)), "tint", part="TintRib", tone=FOLD)
        for z in (1, -1):  # the tails, cut like a swallow's
            o = [(-2.9, 0), (2.9, 0), (3.5, 15), (0, 12), (-3.5, 15)]
            q = S.plate(S.rounded(o, .3, 1), 1.0, .3, 1).at((0, 0, 0), (95, 0, 0)).at((0, 0, 0), (0, 0 if z > 0 else 180, 0)).at((0, 0, 0), (0, s * z * 36, 0))
            m.add(q, "tint", at=(s * 5.6, 3.1, z * 4), part="TintRib", tone=CLOTH)
    m.add(S.rbox((9.6, 9.4, 13.4), 2.9, 3), "tint", at=(0, 5.6, 0), part="TintKnot", tone=((190, 190, 190), (255, 255, 255)))
    for z in (4.2, -4.2):
        m.add(S.rbox((10, 9.8, .9), .4), "tint", at=(0, 5.6, z), part="TintKnot", tone=HEM)
    return m


if __name__ == "__main__":
    T.run(PACK)
