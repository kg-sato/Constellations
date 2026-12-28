"""The models of the Olympian Wings' film, "The knighting" (docs/SET_FILMS.md, src/client/Cine/SetsOlympus.luau), in the look of section 11
(tools/art/film_kit.py, 28 December 2026): the hall of the gods with the sun in its floor, its columns and doors, six kings of stone and the greatest.
A king is put together in the film: robe, torso (its 0, 0, 0 is the waist), head (the neck), upper arms (the shoulder) and forearms (the elbow) as a
chain of two bones to the hilt, and a sword (the middle of its grip, the blade goes up). All of them look toward -Z and are the same left and right, so
one model serves both rows. The mountain behind the columns is section 11's own wall (OlympusCliff), which the film clones.
    python tools/art/turn.py tools/art/wing_sets_olympus.py [only=OlympusColumn,...] [views]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import blockkit as B  # noqa: E402
import film_kit as F  # noqa: E402
import setkit as T  # noqa: E402

S = T.S
F.section(11, stone=("Marble", "Statue"), stone2=("MarbleD", "Marble"), fold=("Shade", "MarbleD"), gold=("GoldD", "Gold"), gold2="Gold", dark="RockD", lid="Marble", white="Statue")
T.paint("white", (250, 250, 246), (255, 255, 252))
F.tone("White", (244, 244, 240))
F.tone("Red", (168, 34, 54))


def brick(size, bevel=.2, taper=(1, 1)):
    """a block with soft edges for 44 triangles; bevel = its share of the shortest side, taper = (x, z) of its top against its foot"""
    w, h, d = size
    v, _, f = B._box((w, d, h), bevel * min(size), taper)
    return S.Solid(np.c_[v[:, 0], v[:, 2], -v[:, 1]], f, 50)


def both(m, solid, paint, at, rot=(0, 0, 0), **kw):
    """the same on his right and, mirrored, on his left"""
    m.add(solid, paint, at=at, rot=rot, **kw)
    m.add(solid.mirror(), paint, at=(-at[0], at[1], at[2]), rot=(rot[0], -rot[1], -rot[2]), **kw)


def disc(r, h, n=20, edge=.12):
    """a round plate that looks toward -Z, its back at z = 0"""
    return S.lathe([(r, 0), (r, h - edge), (r - edge, h), (0, h)], n, 40).at(rot=(-90, 0, 0))


# ------------------------------------------------------------------------------------------------ the place

CELL = 1.25


def sun(g, x, z, key, r=15.6):
    """the golden sun in the floor: a disc, twelve rays, a ring, in small cubes; key(name, mask of columns)"""
    q, a = np.hypot(x, z), np.arctan2(x, z)
    off = np.abs((a + math.pi / 12) % (math.pi / 6) - math.pi / 12) * q  # studs from the middle of the nearest ray
    key("Shade", q < r)
    key("Marble", q < 13.2)
    key("Gold", ((q > 5.4) & (q < 12.6) & (off < .1 + 1.15 * (12.6 - q) / 7.2)) | (q < 4.6) | ((q > 13.2) & (q < 14.8)))


@T.model
def OlympusFloor():
    """the floor: its middle is the middle of the golden sun; the carpet begins at z = 26, the greatest stands behind z = -44"""
    m = F.Set("OlympusFloor", studs=2.5, grow=1.5)
    g = m.cubes(CELL, (-62.5, -7.5, -43.75), (62.5, 0, 26.25))
    x, z = g.X[:, 0, :], g.Z[:, 0, :]
    u, v = (x + 60) % 20, (z + 43.75) % 17.5
    joint = (u < CELL) | (v < CELL)
    plate = (np.floor((x + 60) / 20) + np.floor((z + 43.75) / 17.5)).astype(int) % 2
    F.land(g, np.where(joint, -CELL, 0.0), np.where(joint, "Shade", np.where(plate == 0, "Marble", "MarbleD")))
    g.put("Gold", g.box((-63, -7, 25), (63, -CELL, 27)))
    # the sun and the carpet lie a quarter of a stud over it
    for part, only in (("", None), ("GlowSun", "Gold")):
        up = m.cubes(.5, (-16, 0, -16), (16, .5, 16), at=(0, -.25 if not only else -.17, 0))
        sun(up, up.X, up.Z, lambda k, on: up.put(part or k, on) if not only or k == only else None)          # noqa: B023
    c = m.cubes(CELL, (-6.25, 0, 15), (6.25, CELL, 27.5), at=(0, -1, 0))
    c.put("Gold", c.box((-7, 0, 15.6), (7, 2, 26.3)))
    c.put("Red", c.box((-5.1, 0, 15.6), (5.1, 2, 26.3)))
    return m


@T.model
def OlympusCarpet():
    """15 studs more of the carpet; its 0, 0, 0 is its middle, as high as the floor"""
    m = F.Set("OlympusCarpet", grow=1.2)
    g = m.cubes(CELL, (-6.25, 0, -7.5), (6.25, CELL, 7.5), at=(0, -1, 0))
    g.put("Gold", g.Y > 0)
    g.put("Red", np.abs(g.X) < 5.1)
    return m


@T.model
def OlympusColumn():
    """its 0, 0, 0 is the top, it hangs down 96 studs"""
    m = F.Set("OlympusColumn", grow=1.5)
    g = m.cubes(1.5, (-10.5, -96, -10.5), (10.5, 0, 10.5))
    F.pillar(g, (0, -96, 0), 5.6, 93, "Marble", "MarbleL", bands=3)
    x, y, z = np.abs(g.X), g.Y, np.abs(g.Z)
    g.put("MarbleD", (((x > 1.5) & (x < 3)) | ((z > 1.5) & (z < 3))) & (y < -12), ("Marble",))       # the flutes
    g.put("Gold", (np.maximum(x, z) < 7) & (x + z < 11.6) & (y > -10.5) & (y < -9))
    g.put("MarbleL", (np.maximum(x, z) < 9) & (y > -3))
    return m


@T.model
@F.cubed(1.25)
def OlympusBeam():
    """what lies on the columns, 47 studs along z; its 0, 0, 0 is the middle of its under side, its picture side looks along +x"""
    m = T.Set("OlympusBeam", grow=1.5, least=700, reach=12)
    m.add(brick((14, 5, 47), .08), "stone", at=(0, 2.5, 0))
    m.add(brick((12.6, 7, 47), .05), "fold", at=(0, 8.4, 0))
    m.add(brick((14.6, .9, 47), .2), "gold", at=(0, 5.3, 0))
    for i in range(6):
        z = -19.6 + 7.84 * i
        m.add(brick((1.4, 5.4, 4.6), .2), "stone", at=(6.4, 8.6, z))
        m.add(S.lathe([(1.5, 0), (1.5, .5), (0, .5)], 10).at(rot=(0, 0, -90)), "gold2", at=(7, 8.6, z))
    m.add(brick((18.4, 2.6, 47), .16), "stone", at=(0, 12.8, 0))
    m.add(brick((16, 1.4, 47), .2), "gold", at=(0, 14.6, 0))
    return m


@T.model
@F.cubed(1.5)
def OlympusDoor():
    """one wing of the golden gate far behind, 126 studs high"""
    m = T.Set("OlympusDoor", grow=1.2, least=600, reach=12)

    def arch(w, h, n=9):
        return [(-w / 2, 0), (w / 2, 0)] + [(w / 2 * math.cos(a), h - w / 2 + w / 2 * math.sin(a)) for a in np.linspace(0, math.pi, n)]
    m.add(S.plate(arch(40, 126), 5, 1, 1), "gold")
    m.add(S.plate(arch(34, 121), 7, .8, 1).at((0, 2, 0)), "gold2")
    for i in range(5):
        for s in (-1, 1):
            m.add(brick((13, 17, 9), .1), "gold", at=(s * 7.6, 14 + 20 * i, 0))
            m.add(brick((8.6, 12, 10.4), .16), "gold2", at=(s * 7.6, 14 + 20 * i, 0))
    m.add(S.lathe([(8, 0), (8, 4.4), (6, 5.4), (0, 5.4)], 20).at(rot=(90, 0, 0)), "gold2", at=(0, 110, 0))
    m.add(S.lathe([(8, 0), (8, 4.4), (6, 5.4), (0, 5.4)], 20).at(rot=(-90, 0, 0)), "gold2", at=(0, 110, 0))
    return m


@T.model
@F.cubed(CELL, studs=2.5)
def OlympusPlinth():
    """what a giant stands on, and into which he sinks when he kneels: 0, 0, 0 is the middle of its top"""
    m = T.Set("OlympusPlinth", grow=1.5, least=360, reach=10)
    m.add(brick((21.6, 2.4, 19.6), .2), "stone", at=(0, -1.2, 0))
    m.add(brick((19.6, 22, 17.6), .06), "stone2", at=(0, -13, 0))
    m.add(brick((20.2, 1, 18.2), .3), "gold", at=(0, -3.2, 0))
    m.add(disc(2.6, 1, 14), "gold2", at=(0, -8.6, -8.4))
    return m


@T.model
@F.cubed(.5)
def OlympusBowl():
    """a fire bowl on a foot, 4 studs high"""
    m = T.Set("OlympusBowl", grow=1.2, least=500, reach=6)
    m.add(brick((3.4, .7, 3.4), .25), "stone", at=(0, .35, 0))
    m.add(S.lathe([(1.2, .6), (.7, 1.3), (.8, 2), (2.0, 2.7), (2.7, 3.5), (2.8, 4), (2.4, 4), (1.6, 3.4), (0, 3.3)], 16), "gold")
    m.add(S.lathe([(2.7, 3.3), (3.0, 3.5), (3.0, 3.8), (2.7, 4)], 16), "gold2")
    m.add(S.lathe([(2.1, 3.3), (1.8, 3.8), (0, 4)], 10), "glow", part="GlowCoal", keep=True)
    return m


# ------------------------------------------------------------------------------------------------ the giants of the rows, 46 studs high

@T.model
@F.cubed(1)
def OlympusRobeA():
    """the guard from his belt down; 0, 0, 0 is between his feet, the waist lies at 21"""
    m = T.Set("OlympusRobeA", grow=1.15, least=300, reach=9)
    for s in (-1, 1):
        m.add(brick((6.2, 14, 6.8), .2, (1.08, 1.05)), "stone", at=(s * 4, 8, .4))
        m.add(brick((6.6, 3.6, 9.6), .32), "stone2", at=(s * 4, 1.8, -.8))
        m.add(brick((6.8, 7.4, 2), .3, (1.1, 1)), "gold", at=(s * 4, 6.4, -3.4))
        m.add(brick((5, 4.4, 2.6), .4), "gold2", at=(s * 4, 11, -3.6))
    m.add(brick((15.6, 8, 11), .16, (.94, .9)), "fold", at=(0, 16.4, 0))
    for i in range(5):
        x = -6.2 + 3.1 * i
        m.add(brick((2.8, 9, 1.4), .3), "stone", at=(x, 15.4, -5.6), rot=(0, 0, x * .5))
        m.add(brick((2.9, 1.6, 1.6), .3), "gold", at=(x * 1.04, 11.3, -5.6))
    for i in range(3):
        for s in (-1, 1):
            m.add(brick((1.4, 9, 3), .3), "stone", at=(s * 7.9, 15.4, -3.4 + 3.4 * i))
            m.add(brick((1.6, 1.6, 3.1), .3), "gold", at=(s * 8, 11.3, -3.4 + 3.4 * i))
    m.add(brick((18, 26, 1.8), .3, (.9, 1)), "stone2", at=(0, 13, 7), rot=(-3, 0, 0))
    return m


@T.model
@F.cubed(1)
def OlympusRobeB():
    """the sage from his belt down: a long robe that falls in folds"""
    m = T.Set("OlympusRobeB", grow=1.2, least=300, reach=9)
    m.add(brick((15.6, 21, 11.6), .1, (.88, .84)), "fold", at=(0, 10.5, 0))
    for i in range(6):
        x = -6.5 + 2.6 * i
        m.add(brick((2.2, 21 - .5 * (i % 2), 2.4), .32, (.84, .8)), "stone", at=(x, 10.4, -5.4), rot=(-2.2, 0, x * .32))
    for i in range(4):
        x = -6 + 4 * i
        m.add(brick((3.4, 21, 2.4), .32, (.84, .8)), "stone", at=(x, 10.4, 5.4), rot=(2.2, 0, x * .32))
    for i in range(3):
        both(m, brick((2.4, 20.6, 2.8), .32, (.8, .84)), "stone", (7.5, 10.4, -3.4 + 3.4 * i), (0, 0, 2.2))
    m.add(brick((17.4, 1.6, 13.4), .4), "gold", at=(0, 1.4, 0))
    m.add(brick((16.8, 3.6, 12.8), .3, (.9, .9)), "stone2", at=(0, 19, 0))
    return m


@T.model
@F.cubed(1)
def OlympusTorsoA():
    """0, 0, 0 is his waist; the shoulders lie at 13, the neck at 16"""
    m = T.Set("OlympusTorsoA", grow=1.15, least=300, reach=9)
    m.add(S.rbox((15, 14.6, 10.6), 2, 1, (1.14, 1.04)), "stone", at=(0, 8, 0))
    both(m, brick((7.6, 6.6, 3), .4), "stone", (3.9, 10.6, -4.9), (4, 0, 0))
    for i in range(2):
        both(m, brick((5.8, 2.6, 1.6), .4), "stone2", (3.1, 6.2 - 3 * i, -5.0))
    m.add(brick((15.8, 3, 11.6), .3), "gold", at=(0, .6, 0))
    m.add(disc(2.1, 1.2, 12), "gold2", at=(0, .7, -5.3))
    both(m, S.rbox((8, 6.4, 9.6), 2.4), "stone2", (10.4, 14, 0), (0, 0, -10))
    both(m, brick((8.6, 1.4, 10.2), .4), "gold", (11, 11.2, 0), (0, 0, -10))
    m.add(brick((12, 2.2, 9.6), .4), "gold", at=(0, 15.4, -.2))
    m.add(brick((5.4, 4, 5.4), .25), "stone", at=(0, 16.6, 0))
    m.add(brick((17, 17, 2), .3), "stone2", at=(0, 7.6, 6.2), rot=(2, 0, 0))
    return m


@T.model
@F.cubed(1)
def OlympusTorsoB():
    m = T.Set("OlympusTorsoB", grow=1.15, least=300, reach=9)
    m.add(S.rbox((14, 15.4, 10), 2.4, 1, (1.12, 1.02)), "stone2", at=(0, 7.8, 0))
    for i in range(3):                                              # the cloth crosses before the chest, the same from both sides
        both(m, brick((2.6, 17, 2.2), .4), "stone", (6.6 - 2.3 * i, 8.4 - .5 * i, -4.7 - .22 * i), (0, 0, -21))
    for i in range(2):
        both(m, brick((3.6, 16, 2.2), .4), "stone", (6.0 - 3.6 * i, 8.4 - .5 * i, 4.6), (0, 0, -14))
    m.add(brick((14.8, 2.6, 11), .35), "gold", at=(0, .4, 0))
    both(m, S.rbox((7.4, 6.6, 8.8), 2.8), "stone", (9.8, 13.4, 0), (0, 0, -14))
    both(m, disc(1.7, 1.1, 10), "gold2", (6.9, 14.2, -4.9))
    m.add(brick((10, 1.8, 8.4), .4), "gold", at=(0, 15.4, 0))
    m.add(brick((5, 4, 5), .25), "stone", at=(0, 16.6, 0))
    return m


def eyes(m, x, y, z, w, h):
    """closed lids and, in their place, the eyes he opens when he wakes"""
    both(m, S.ball((w * 1.3, h * 1.24, 1.5), 10, 5, 2.6), "lid", (x, y, z), part="Lids", keep=True)
    both(m, brick((w * 1.24, .3, .5), .4), "dark", (x, y - h * .24, z - .62), (0, 0, 5), part="Lids", keep=True)
    both(m, S.ball((w * 1.12, h * 1.08, 1.5), 10, 5, 2.6), "white", (x, y, z), part="Eyes", keep=True)
    both(m, disc(w * .36, .3, 10, .1), "gold2", (x * .97, y - h * .04, z - .62), part="Eyes", keep=True)
    both(m, disc(w * .19, .3, 8, .1), "dark", (x * .97, y - h * .04, z - .84), part="Eyes", keep=True)


@T.model
@F.cubed(.6, fine={"Eyes": .3, "Lids": .3})
def OlympusHeadA():
    """0, 0, 0 is where the neck begins; a helmet with a golden comb"""
    m = T.Set("OlympusHeadA", grow=1.15, least=300, reach=6)
    m.add(S.rbox((8.4, 8.6, 8.4), 2.2), "stone", at=(0, 5.4, -.6))
    m.add(S.rbox((10.4, 6.6, 10.8), 2.6), "stone2", at=(0, 10, .5))
    m.add(brick((10, 8, 5), .25), "stone2", at=(0, 6.4, 3.2))
    both(m, brick((2.4, 7.4, 6), .36), "stone2", (4.6, 5, -2.4))
    m.add(brick((10.8, 1.5, 11.2), .4), "gold", at=(0, 7.9, .4))
    m.add(brick((1.7, 4.4, 1.8), .3), "gold", at=(0, 6.6, -5.0))
    for i in range(8):                                              # the comb
        a = math.radians(-62 + 20 * i)
        m.add(brick((2, 3.6, 2.6), .25), "gold2" if i % 2 else "gold", at=(0, 9.2 + 5.2 * math.cos(a), .6 + 6.2 * math.sin(a)), rot=(math.degrees(a), 0, 0))
    both(m, brick((2.8, .9, 1.2), .35), "stone", (2.1, 2.9, -4.8), (0, 0, -8))
    m.add(brick((3.2, .5, .6), .35), "fold", at=(0, 2.2, -4.8))
    eyes(m, 2.2, 5.3, -4.5, 1.8, 2.1)
    return m


@T.model
@F.cubed(.6, fine={"Eyes": .3, "Lids": .3})
def OlympusHeadB():
    """a sage with thick locks and a golden wreath"""
    m = T.Set("OlympusHeadB", grow=1.1, least=300, reach=6)
    m.add(S.rbox((8.6, 9.6, 8.6), 2.6), "stone", at=(0, 5.6, -.4))
    m.add(S.rbox((10.4, 5, 10.4), 2.2), "stone2", at=(0, 10.6, .7))
    m.add(brick((9.6, 11, 4.4), .4), "stone2", at=(0, 6, 4))
    for i in range(3):
        both(m, brick((2.5, 3.8, 3.2), .42), "stone2", (4.9, 8 - 2.9 * i, 1.6 - .6 * i))
    for i in range(5):
        m.add(brick((2.4, 2.6, 2.6), .42), "stone2", at=(-4 + 2 * i, 10.2 - .25 * abs(i - 2), -4.4 + .35 * abs(i - 2)))
    m.add(S.rbox((5, 4.4, 5), 2), "stone2", at=(0, 13.2, 3))
    for i in range(5):                                              # the wreath: five leaves a side, from the temple to the brow
        a = math.radians(14 + 24 * i)
        both(m, brick((.8, 3.3, 1.9), .4, (.5, .5)), "gold2" if i % 2 else "gold", (5.8 * math.sin(a), 9.6, .4 - 6.0 * math.cos(a)), (0, -math.degrees(a) + 90, -26))
    both(m, brick((2.7, .7, 1), .35), "stone2", (2.1, 7.7, -4.6), (0, 0, -7))
    m.add(brick((1.5, 2.8, 1.7), .3, (.6, .7)), "stone", at=(0, 4.8, -4.9))
    m.add(brick((2.6, .5, .6), .35), "fold", at=(0, 2.4, -4.7))
    eyes(m, 2.1, 5.7, -4.4, 1.8, 2.0)
    return m


@T.model
@F.cubed(1)
def OlympusUpper():
    """an upper arm: 0, 0, 0 is the shoulder, the elbow lies at 0, -9.6, 0"""
    m = T.Set("OlympusUpper", grow=1.1, least=100, reach=5)
    m.add(S.rbox((5.4, 12, 5.8), 1.9), "stone", at=(0, -4.6, 0))
    m.add(brick((6, 1.6, 6.4), .35), "gold", at=(0, -6.4, 0))
    return m


@T.model
@F.cubed(.75)
def OlympusFore():
    """a forearm with its fist: 0, 0, 0 is the elbow, the middle of the fist lies at 0, -9.6, 0"""
    m = T.Set("OlympusFore", grow=1.1, least=100, reach=5)
    m.add(S.rbox((5.2, 9.6, 5.4), 1.5, 1, (1.1, 1.1)), "stone", at=(0, -3.4, 0))
    m.add(brick((6.2, 4, 6.4), .3, (1.06, 1.06)), "gold", at=(0, -4.6, 0))
    m.add(S.rbox((4.9, 4.4, 5), 1.3), "stone", at=(0, -9.4, 0))
    return m


@T.model
@F.cubed(.75)
def OlympusSword():
    """0, 0, 0 is the middle of the grip; the point lies at 0, 29, 0, the flat sides look along z"""
    m = T.Set("OlympusSword", grow=1.4, least=300, reach=6)
    m.add(S.plate(S.rounded([(-2.3, 4), (2.3, 4), (2.0, 24.4), (0, 29.4), (-2.0, 24.4)], [.1, .1, .8, .5, .8], 1), 1.5, .5, 1), "stone")
    m.add(brick((.7, 19, 1.9), .3), "gold", at=(0, 14, 0))
    both(m, brick((6.2, 2, 2.8), .35), "gold", (2.9, 4.3, 0), (0, 0, 8))
    m.add(brick((1.7, 9, 1.7), .3), "dark", at=(0, -.3, 0))
    m.add(S.ball((3.4, 3.2, 3.4), 8, 5), "gold2", at=(0, -5.4, 0))
    return m


# ------------------------------------------------------------------------------------------------ the greatest of them

@T.model
@F.cubed(1.5)
def OlympusKingTorso():
    """0, 0, 0 is his waist; the shoulders lie at (18, 34), the neck at 39"""
    m = T.Set("OlympusKingTorso", grow=1.3, least=300, reach=16)
    m.add(S.rbox((30, 38, 17), 4.4, 2, (1.12, 1.0)), "stone2", at=(0, 18, 0))
    for i in range(4):                                              # his robe crosses before the chest
        both(m, S.rbox((6, 41, 3.8), 1.7), "stone", (14.4 - 4.3 * i, 20.5 - .8 * i, -7.4 - .45 * i), (0, 0, -20))
    for i in range(4):
        both(m, brick((6, 36, 3.6), .4), "stone", (2 + 4.2 * i, 19, 8), (0, 0, -7 - 3 * i))
    m.add(S.rbox((32, 6, 19), 1.8), "gold", at=(0, .6, 0))
    for i in range(7):
        m.add(brick((4.6, 26, 3.4), .4), "stone", at=(-14.4 + 4.8 * i, -14, -8.2))
    m.add(brick((30, 26, 16), .1), "fold", at=(0, -14, 0))
    m.add(disc(4.6, 1.6, 20, .4), "gold2", at=(0, 24, -9.6))        # the sun on his chest
    for i in range(12):
        a = math.radians(30 * i)
        m.add(brick((1.5, 3.4 if i % 2 else 4.6, 1.3), .3, (.3, .6)), "gold", at=(6.6 * math.sin(a), 24 + 6.6 * math.cos(a), -9.9), rot=(0, 0, -30 * i))
    both(m, S.rbox((14, 12, 16), 4.6, 2), "stone", (19, 34, 0), (0, 0, -12))
    both(m, S.rbox((14.8, 2.4, 16.8), 1), "gold", (20.2, 28.8, 0), (0, 0, -12))
    both(m, S.rbox((9, 2, 12), .8), "gold2", (18, 40, 0), (0, 0, -12))
    m.add(S.lathe([(11, 35.6), (11, 38), (9, 39.4), (0, 39.4)], 20), "gold")
    m.add(S.lathe([(5, 38), (5, 44)], 14), "stone")
    return m


@T.model
def OlympusKingHead():
    """0, 0, 0 is where the neck begins; the eyes lie at 11, the crown ends at 27. A face in blocks, as Zeus has it in the wall of section 11"""
    m = F.Set("OlympusKingHead", grow=1.5)
    g = m.cubes(1, (-11, -9, -11), (11, 28, 12))
    x = np.abs(g.X)
    twin = lambda lo, hi: g.box(lo, hi) | g.box((-hi[0], lo[1], lo[2]), (-lo[0], hi[1], hi[2]))     # noqa: E731
    g.put("MarbleD", g.box((-4, -3, -3), (4, 5, 5)))
    g.put("Marble", g.box((-8, 2, -1), (8, 19, 10)) | g.box((-7, 0, 1), (7, 2, 9)))                    # his hair, longer behind
    g.put("Statue", twin((7, 3, -4), (9, 17, 2)) & ((np.floor(g.Y / 3) % 2 == 0) | (x < 8)))
    g.put("Face", g.box((-7, 3, -7), (7, 18, 0)))
    g.put("Shade", twin((2, 9, -7), (6, 13, -6)))                       # his eyes sit in the dark, so that one sees them light up
    g.put("Statue", twin((1, 13, -9), (7, 15, -6)) & (g.Y < 14 + (x > 3)))
    g.put("Face", g.box((-1, 7, -9), (1, 13, -6)))
    for k in range(7):                                                  # the beard, longest in the middle
        x0, low = -7 + 2 * k, (-1, -4, -6, -8, -6, -4, -1)[k]
        g.put("Statue" if k % 2 else "MarbleL", g.box((x0, low, -9 + (abs(k - 3) > 2)), (x0 + 2, 5, -5)))
    g.put("Statue", twin((0, 5, -10), (5, 7, -6)) | twin((5, 3, -9), (7, 6, -6)))
    g.put("Shade", g.box((-2, 4, -10), (2, 5, -8)))
    ring = lambda k: (np.maximum(x, np.abs(g.Z - .5)) < k) & (np.maximum(x, np.abs(g.Z - .5)) > k - 2)  # noqa: E731
    g.put("GoldD", ring(9) & (g.Y > 17) & (g.Y < 18))
    g.put("Gold", ring(10) & (g.Y > 18) & (g.Y < 20))
    a = np.where(np.abs(g.Z - .5) > x, g.X, g.Z - .5)                   # along the side it stands on
    tooth = np.abs((a + 3) % 6 - 3)
    g.put("Gold", ring(10) & (g.Y > 19) & (g.Y < 24 - 1.7 * tooth))
    g.put("Gold", g.box((-1, 19, -10), (1, 26, -8)))
    for part, white in (("Eyes", "White"), ("Lids", "Face")):
        e = m.cubes(.5, (-7, 8, -9), (7, 14, -4), part=part)
        for s in (-1, 1):
            e.put(white, e.box((s * 4 - 2, 9.5, -7.5), (s * 4 + 2, 12.5, -6.5)))
            e.put("Shade", e.box((s * 3.5 - .5, 10, -8), (s * 3.5 + .5, 12, -6.5)) if part == "Eyes" else e.box((s * 4 - 2, 9.5, -8), (s * 4 + 2, 10, -6.5)))
    return m


@T.model
@F.cubed(1.25)
def OlympusKingUpper():
    """the elbow lies at 0, -18, 0"""
    m = T.Set("OlympusKingUpper", grow=1.1, least=300, reach=8)
    m.add(S.rbox((9.2, 21, 9.8), 3, 2), "stone", at=(0, -8.6, 0))
    m.add(S.rbox((10.2, 2.6, 10.8), 1), "gold", at=(0, -11.6, 0))
    return m


@T.model
@F.cubed(1)
def OlympusKingFore():
    """the middle of the fist lies at 0, -18, 0"""
    m = T.Set("OlympusKingFore", grow=1.1, least=300, reach=8)
    m.add(S.rbox((8.6, 18, 9), 2.4, 2, (1.12, 1.12)), "stone", at=(0, -6.6, 0))
    m.add(S.rbox((9.2, 8, 9.6), 1.6, 1, (1.08, 1.08)), "gold", at=(0, -8.4, 0))
    m.add(S.rbox((9.8, 1.8, 10.2), .8), "gold2", at=(0, -4.6, 0))
    m.add(S.rbox((9.2, 1.6, 9.6), .7), "gold2", at=(0, -12.2, 0))
    m.add(S.rbox((7.6, 7, 8.2), 2.2), "stone", at=(0, -17.6, 0))
    for i in range(4):
        m.add(S.rbox((1.9, 5.6, 2.6), .8), "stone", at=(-2.9 + 1.94 * i, -18.2, -3.8))
    return m


@T.model
@F.cubed(.7)
def OlympusKingSword():
    """0, 0, 0 is the middle of the grip; the round point lies at 0, 52, 0, the flat sides look along z"""
    m = T.Set("OlympusKingSword", grow=1.5, least=900, reach=8)
    edge = [(3.9, 6), (3.7, 22), (3.5, 34), (2.9, 42), (1.7, 48.4), (0, 52)]
    m.add(S.plate(edge + [(-x, y) for x, y in edge[:-1]][::-1], 2.2, .8, 2), "stone")
    m.add(S.plate([(x * .52, y * .94 + .8) for x, y in edge] + [(-x * .52, y * .94 + .8) for x, y in edge[:-1]][::-1], 2.7, .3, 1), "stone2")
    m.add(S.plate([(-.55, 8), (.55, 8), (.5, 44), (0, 50), (-.5, 44)], 3.1, .25, 1), "gold")
    for i in range(5):
        m.add(brick((2.2, 2.2, 3.4), .2), "gold2", at=(0, 12 + 7 * i, 0), rot=(0, 0, 45))
    for i in range(3):                                              # the guard: two small wings
        both(m, brick((8.6 - 1.6 * i, 2, 3.6 - .5 * i), .35, (.94, .9)), "gold2" if i % 2 else "gold", (5 - .7 * i, 6 + 1.7 * i, 0), (0, 0, 12 + 9 * i))
    m.add(S.ball((5, 5, 5), 12, 6), "gold2", at=(0, 6.4, 0))
    m.add(S.lathe([(1.5, -8), (1.7, -3), (1.7, 2), (1.5, 6)], 12), "dark")
    for i in range(4):
        m.add(S.lathe([(1.9, -.4), (2.1, 0), (1.9, .4)], 12), "gold", at=(0, -7 + 4 * i, 0))
    m.add(S.ball((5.6, 5.2, 5.6), 12, 7), "gold2", at=(0, -10, 0))
    return m


if __name__ == "__main__":
    T.run("Olympus")
