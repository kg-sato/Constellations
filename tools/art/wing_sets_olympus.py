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
import film_figures as FF  # noqa: E402
import film_kit as F  # noqa: E402
import setkit as T  # noqa: E402

S = T.S
F.section(11, stone=("Marble", "Statue"), stone2=("MarbleD", "Marble"), fold=("Shade", "MarbleD"), gold=("GoldD", "Gold"), gold2="Gold", dark="RockD", lid="Marble", white="Statue")
T.paint("white", (250, 250, 246), (255, 255, 252))
F.tone("White", (244, 244, 240))
F.tone("Red", (168, 34, 54))
F.tone("RedD", (112, 20, 50))
F.tone("RedL", (204, 62, 70))
T.paint("steel", (178, 184, 214), (234, 238, 255))
T.paint("finger", (178, 174, 198), (242, 238, 238))
T.paint("trim", (232, 168, 62), (255, 230, 142))
T.paint("inlay", F.C["GoldD"][2], F.C["Gold"][3])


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


def weave(g, x, z, top, ends=()):
    """the carpet on a grid of .3125: a gold hem a step lower, a braid, a dark border with gold studs, lozenges every five studs from the seam at z = 26.25 on;
    top = the height of its pile; it needs x, z of every column"""
    s = .3125
    a = np.abs(np.floor(x / .625) + .5) * .625
    v = (np.floor(z / .625) + .5) * .625 - 26.25
    p = np.abs((v + 2.5) % 5 - 2.5)                                      # studs from the middle of the nearest lozenge
    key = np.full(x.shape, "Red", object)
    rim = a + 1.35 * p
    key[(rim < 3.7) & (rim > 2.7)] = "RedL"
    key[rim < 1.5] = "RedD"
    key[(a < .7) & (p < .7)] = "Gold"
    key[a > 3.9] = "RedD"
    key[(a > 4.2) & (a < 4.8) & (np.floor(v / .625).astype(int) % 4 < 2)] = "Gold"
    key[a > 5] = np.where(np.floor(v / .625 + (a > 5.6)).astype(int) % 2 == 0, "Gold", "GoldD")[a > 5]
    F.land(g, np.where(np.abs(x) > 5.9, top - s, np.where(a > 5, top + s, top)), key)


@T.model
def OlympusCarpetEnd():
    """the end of the carpet, laid over it; its 0 is the seam, it looks toward +z: a gold band, a fold that a foot has pushed up, and tassels"""
    m = F.Set("OlympusCarpetEnd", grow=1.3)
    s = .3125
    g = m.cubes(s, (-6.25, -s, -4.375), (6.25, 4 * s, 1.25), at=(0, .06 + .25 - 2 * s, 0))
    x, z = g.X[:, 0, :], g.Z[:, 0, :]
    fold = -2.7 + .9 * np.sin(x / 2.1 + .8)                              # where the fold runs
    q = np.abs(z - fold)
    high = np.where(z < 0, 2 * s, 0) + s * np.where(z < -.9, (q < .75).astype(int) + (q < .35), 0)
    key = np.where(z > -.9, np.where(np.floor(x / .625).astype(int) % 2 == 0, "Gold", "GoldD"), np.where(z > -1.5, "RedD", "Red")).astype(object)
    key[(z < -1.5) & (q < .75)] = "RedL"
    key[(np.abs(x) > 5) & (z < -.9)] = "Gold"
    high[(z < fold - .75) | (z > 0)] = -9                                # behind the fold lies the carpet itself
    tassel = (z > 0) & (np.floor((x + 6.25) / s).astype(int) % 3 != 2) & (z < .7 + .3 * (np.floor((x + 6.25) / s / 3).astype(int) % 2))
    high[tassel] = 2 * s
    key[tassel] = "Gold"
    F.land(g, high, key)
    return m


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
    c = m.cubes(.3125, (-6.25, 0, 15.625), (6.25, 1.25, 26.25), at=(0, -.375, 0))
    weave(c, c.X[:, 0, :], c.Z[:, 0, :], .625)
    return m


@T.model
def OlympusCarpet():
    """15 studs more of the carpet; its 0, 0, 0 is its middle, as high as the floor"""
    m = F.Set("OlympusCarpet", grow=1.2)
    g = m.cubes(.3125, (-6.25, 0, -7.5), (6.25, 1.25, 7.5), at=(0, -.375, 0))
    weave(g, g.X[:, 0, :], g.Z[:, 0, :] + 26.25, .625)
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


def blade(m, wide, thick, k=1.0, lights=0, runes=()):
    """a blade along +y whose flat sides look along z: wide = [(height, half its width)] from the guard to the point; two bevels that end in an edge, a groove with a
    gold line in it, k = how large those are. lights = in how many pieces, from the point up, the light runs in the groove (GlowL1 ..), a hair over the gold;
    runes = heights of the signs that lie across it"""
    def out(q):
        return q if S._volume(q) > 0 else S.Solid(q.v, [f[::-1] for f in q.f], q.soft)
    full = wide[-3][1]
    thin = lambda y: float(np.clip(np.interp(y, [q for q, _ in wide], [h for _, h in wide]) / full, .02, 1))      # noqa: E731  toward the point all of it grows thin
    rings = []
    for y, h in wide:
        u = thin(y)
        t = thick * u
        side = [(.8 * h, .64 * t), (.5 * h, t), (.8 * k * u, t), (.5 * k * u, t - .45 * k * u)]
        rings.append([(q, y, z) for q, z in [(h, 0), *side, *[(-q, z) for q, z in side[::-1]], (-h, 0), *[(-q, -z) for q, z in side], *[(q, -z) for q, z in side[::-1]]]])
    m.add(out(S.loft(rings, 14)), "steel")
    y0, y1 = wide[0][0], wide[-3][0] + .68 * (wide[-1][0] - wide[-3][0])
    n = max(lights, 1)

    def inlay(more, paint, part):
        for i in range(n):
            hi, lo = y1 - (y1 - y0) * i / n, y1 - (y1 - y0) * (i + 1) / n
            name = part and part % (i + 1)
            ys = sorted({lo, hi, *[y for y, _ in wide if lo < y < hi]})
            m.add(out(S.loft([[(q * ((.05 if y == y1 else .32 * k * thin(y)) + more), y, v * ((thick - .31 * k) * thin(y) + more)) for q, v in ((1, 1), (1, -1), (-1, -1), (-1, 1))] for y in ys], 14)), paint, part=name)
            for r, big in runes:
                if lo <= r < hi:
                    z = thick * thin(r + big) + .12 * k + more
                    for cx, w, h in ((0, 1 * big, 1.5 * big), (1.75 * big, .42 * big, .75 * big), (-1.75 * big, .42 * big, .75 * big)):
                        ring = [(cx + (w + more) * q, r + (h + more) * v) for q, v in ((1, 0), (0, 1), (-1, 0), (0, -1))]
                        m.add(out(S.loft([[(q, v, e * z) for q, v in ring] for e in (-1, 1)], 14)), paint, part=name)
    inlay(0, "inlay", "")
    if lights:
        inlay(.05, "glow", "GlowL%d")


@T.model
@F.cubed(.75, keep=("steel", "inlay"))
def OlympusSword():
    """0, 0, 0 is the middle of the grip; the point lies at 0, 30, 0, the flat sides look along z"""
    m = T.Set("OlympusSword", grow=1.3, least=300, reach=6)
    blade(m, [(4.2, 2.4), (22, 2.15), (27, 1.25), (30, .02)], .9, .8)
    both(m, brick((6.2, 2, 2.8), .35), "gold", (2.9, 4.3, 0), (0, 0, 8))
    m.add(brick((1.7, 9, 1.7), .3), "dark", at=(0, -.3, 0))
    m.add(S.ball((3.4, 3.2, 3.4), 8, 5), "gold2", at=(0, -5.4, 0))
    return m


# ------------------------------------------------------------------------------------------------ the greatest of them

# the king's torso (waist at 0, shoulders at (18, 34), neck at 39), head (neck at 0, eyes at 11, parts Eyes and Lids) and his upper arm (18 long, as the forearm): film_smooth_men.py
FF.into(T.MODELS, "OlympusKingTorso", "OlympusKingHead", "OlympusKingUpper")


@T.model
@F.cubed(.75, keep=("trim",))
def OlympusKingFore():
    """a forearm without its hand: 0, 0, 0 is the elbow, the hand (OlympusKingFist) sits at 0, -18, 0; a broad gold cuff with a stud to every side"""
    m = T.Set("OlympusKingFore", grow=1.2, least=300, reach=6)
    m.add(S.rbox((9.6, 12, 9.8), 1.6, 1, (1.12, 1.12)), "stone", at=(0, -3.4, 0))
    m.add(brick((7.6, 6.4, 7.2), .2), "stone", at=(0, -13.4, 0))
    m.add(brick((9.2, 5.4, 9.2), .16, (1.24, 1.24)), "gold", at=(0, -10.2, 0))
    for y, w in ((-12.8, 9.8), (-7.4, 12.2)):
        m.add(brick((w, 1, w + .2), .3), "trim", at=(0, y, 0))
    for a in range(4):
        t = math.radians(90 * a)
        m.add(S.lathe([(1.7, 0), (1.7, .5), (1.1, 1), (0, 1.1)], 8, 30).at(rot=(90, 0, 0)).at(rot=(0, 90 * a, 0)), "trim", at=(5.1 * math.sin(t), -10.1, 5.1 * math.cos(t)), keep=True)
    return m


def king_fist(name, thumb):
    """a closed hand round a grip that runs along x, 6 studs of it; +y goes to the arm, the fingers lie before it at -z; its thumb lies at the end `thumb` (-1 or 1). Every
    finger is one round bow of wide facets, from the knuckle down before the grip and back under it"""
    m = T.Set(name, grow=1.3, least=0, reach=4)
    m.add(S.rbox((5.9, 5.2, 4.8), .9), "stone", at=(0, 0, .3))
    m.add(brick((5.6, 2.6, 4.4), .2), "stone", at=(0, 3.3, .2))
    m.add(brick((4.9, 2.4, 3.8), .2), "stone", at=(0, 5.2, .2))
    for i in range(4):
        x, more = -2.25 + 1.5 * i, (0, .25, .2, -.15)[i if thumb > 0 else 3 - i]
        way = [(x, 3.1, -.9), (x, 2.7, -2.3), (x, 1.5, -3.1 - more), (x, -.9, -3.15 - more), (x, -2.5, -2.4 - more * .5), (x, -3, -.8)]
        m.add(S.tube(way, (.56, .74, .78, .76, .72, .5), n=8, soft=30, up=(1, 0, 0), power=2.5), "finger")
    t = thumb
    m.add(S.tube([(2.7 * t, 2.8, 1.3), (3.5 * t, 1.9, -1), (2.9 * t, .7, -3.3), (1.2 * t, -.3, -4.25), (.5 * t, -.6, -4.3)], (.8, .92, .92, .82, .45), n=8, soft=30, up=(0, 1, 0), power=2.5), "finger")
    return m


@T.model
def OlympusKingFist():
    return king_fist("OlympusKingFist", -1)


@T.model
def OlympusKingFistL():
    """the other hand: the film turns it half round its arm, so its thumb has to lie at the other end"""
    return king_fist("OlympusKingFistL", 1)


@T.model
@F.cubed(.7, keep=("steel", "inlay"))
def OlympusKingSword():
    """0, 0, 0 is the middle of the grip; the point lies at 0, 53, 0, the flat sides look along z. GlowL1 .. GlowL8 = the light in its groove, from the point up"""
    m = T.Set("OlympusKingSword", loose=True, grow=1.3, least=900, reach=8)      # loose: the gold stays though the light lies round it
    blade(m, [(7, 3.8), (24, 3.6), (42, 3.2), (48.6, 1.75), (53, .02)], 1.3, 1, 8, ((46.2, .5), (41.6, .85), (36, 1), (30, 1), (23.5, 1), (17, 1), (10.8, 1)))
    for i in range(3):                                              # the guard: two small wings
        both(m, brick((8.6 - 1.6 * i, 2, 3.6 - .5 * i), .35, (.94, .9)), "gold2" if i % 2 else "gold", (5 - .7 * i, 6 + 1.7 * i, 0), (0, 0, 12 + 9 * i))
    m.add(S.ball((5, 5, 5), 12, 6), "gold2", at=(0, 6.4, 0))
    m.add(S.lathe([(1.5, -13), (1.7, -6), (1.7, 2), (1.5, 6)], 12), "dark")
    for y in (-12.4, 4):
        m.add(S.lathe([(1.9, -.4), (2.2, 0), (1.9, .4)], 12), "gold", at=(0, y, 0))
    m.add(S.ball((5.6, 5.2, 5.6), 12, 7), "gold2", at=(0, -15, 0))
    return m


if __name__ == "__main__":
    T.run("Olympus")
