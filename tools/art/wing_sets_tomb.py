"""The models of the Sandglass Wings' film, "The tomb" (docs/SET_FILMS.md section 6, src/client/Cine/SetsTomb.luau): the buried hall, its falcon
statues, the great glass between its two posts, the cog wheels, sand that falls and the amber feather. How to build it: setkit.py. The stairway, its
doors and the desert, which the film left on 2026-12-27, are in git (64740f40).

Statues look toward -Z. The hall: he comes down at +Z, the glass stands at -Z."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import blockkit as B  # noqa: E402
import setkit as T  # noqa: E402

S, P = T.S, T.paint
W, E = S.WARM, S.EARTH
P("stone", (124, 60, 52), (242, 170, 100), W)
P("stone2", (150, 78, 58), (255, 198, 126), W)
P("dark", (62, 28, 58), (176, 90, 68), W)
P("floor", (146, 78, 60), (246, 184, 116), W)
P("bronze", (66, 32, 42), (204, 120, 56), W)
P("bronze2", (128, 66, 40), (255, 190, 92), W)
P("turq", (12, 104, 118), (84, 236, 214), W)
P("socket", (30, 16, 40), (52, 26, 54), W)
P("sand", (222, 144, 70), (255, 220, 138), W)
P("amber", (232, 112, 24), (255, 206, 96), W)
P("glass", (190, 240, 236), (255, 255, 250), W)


def brick(size, bevel=.2, taper=(1, 1)):
    """a block with soft edges for 44 triangles; bevel = its share of the shortest side, taper = (x, z) of its top against its foot"""
    w, h, d = size
    v, _, f = B._box((w, d, h), bevel * min(size), taper)
    return S.Solid(np.c_[v[:, 0], v[:, 2], -v[:, 1]], f, 50)


def along(a, b, size, taper=(1, 1), z=(0, 0, 1), more=0.0, bevel=.2):
    """a block from a to b: size = (wide, deep)"""
    a, b = np.array(a, float), np.array(b, float)
    y = b - a
    L = np.linalg.norm(y)
    y /= L
    x = np.cross(y, np.array(z, float))
    x /= np.linalg.norm(x)
    return brick((size[0], L + more, size[1]), bevel, taper).at((a + b) / 2, np.stack([x, y, np.cross(x, y)], 1))


def shell(outline, n, start=0.0, turn=360.0):
    """a closed outline [(radius, height)] turned round the y axis, `turn` degrees from `start` (0 = toward +Z)"""
    whole = turn >= 360
    rings = [[(r * math.sin(t), h, r * math.cos(t)) for r, h in outline] for t in (math.radians(start + turn * i / n) for i in range(n if whole else n + 1))]
    s = S.loft(rings, 40, closed=whole)
    return s if S._volume(s) > 0 else S.Solid(s.v, [q[::-1] for q in s.f], 40)


# ------------------------------------------------------------------------------------------------ the hall

HOLE = (-9, 9, 33, 51)                                                  # in the roof: x, x, z, z


@T.model
def TombHall():
    r = np.random.default_rng(13)
    m = T.Set("TombHall", grow=1.2, reach=44)
    for i in range(7):                                                  # the floor: a lane of lighter slabs down the middle
        for j in range(12):
            x, z = -42 + 14 * i, 66 - 14 * j
            m.add(brick((13.7, 5, 13.7), .09), "stone2" if i == 3 else "floor", at=(x, -2.5 - (0 if i == 3 else r.uniform(0, .5)), z))
    for s in (-1, 1):
        for j in range(6):                                              # the long walls: big courses, every pier a step out
            z = 58 - 28 * j
            m.add(brick((9, 82, 9), .12, (.86, .9)), "stone", at=(s * 41, 39, z))
            m.add(brick((11, 6, 11), .2), "bronze2", at=(s * 40.4, 2.6, z))
            m.add(brick((10.4, 5, 10.4), .2), "bronze2", at=(s * 40.6, 66, z))
            m.add(brick((8, 2.6, 8), .2), "turq", at=(s * 40, 61.6, z))
        y = 0
        for k, h in enumerate((13, 15, 14, 16, 14, 12)):
            for j in range(7):
                z = 60 - 25 * j + (12 if k % 2 else 0)
                m.add(brick((8, h - .3, 24.7), .1), "dark", at=(s * (47 + r.uniform(-.9, .9)), y + h / 2, z))
            y += h
    for i in range(6):                                                  # behind the glass: a tall niche between two shoulders
        for k in range(6):
            x = -40 + 16 * i
            back = 0 if abs(x) > 17 else 8
            m.add(brick((15.8, 13.7, 9), .1), "stone" if back == 0 else "dark", at=(x, 7 + 14 * k, -92 - back + r.uniform(-.6, .6)))
    for s in (-1, 1):
        m.add(brick((7, 74, 12), .14, (.86, 1)), "stone2", at=(s * 23, 36, -88))
        m.add(brick((9, 5, 14), .2), "bronze2", at=(s * 23, 2.4, -88))
        m.add(brick((8.6, 5, 13.4), .2), "bronze2", at=(s * 22.6, 62, -88))
    m.add(brick((58, 9, 13), .14), "stone2", at=(0, 73, -88))
    m.add(brick((10, 7, 3), .2), "turq", at=(0, 73, -80.6))
    for i in range(7):                                                  # where he comes in
        for k in range(6):
            m.add(brick((13.8, 13.7, 9), .1), "dark" if (i + k) % 3 else "stone", at=(-42 + 14 * i, 7 + 14 * k, 77 + r.uniform(-.6, .6)), part="Front")
    for j in range(8):                                                  # beams, and slabs over them; nothing where the hole is
        z = 62 - 22 * j
        if not HOLE[2] - 3 < z < HOLE[3] + 3:
            m.add(brick((92, 7, 6), .16), "bronze", at=(0, 79, z), part="Roof")
    for i in range(6):
        for j in range(11):
            x, z = -40 + 16 * i, 72 - 16 * j
            if HOLE[0] - 8 < x < HOLE[1] + 8 and HOLE[2] - 8 < z < HOLE[3] + 8:
                continue
            m.add(brick((15.8, 6, 15.8), .12), "dark", at=(x, 85 + r.uniform(-1, 1), z), part="Roof")
    for x, z, w, d in ((0, 29, 36, 8), (0, 55, 36, 8), (-13, 42, 8, 20), (13, 42, 8, 20)):
        m.add(brick((w, 8, d), .2), "stone2", at=(x, 82, z), part="Roof")
    for k in range(4):                                                  # the shaft that goes up from it
        for x, z, w, d in ((0, 29, 30, 8), (0, 55, 30, 8), (-13, 42, 8, 20), (13, 42, 8, 20)):
            m.add(brick((w, 9.8, d), .12), "stone2" if k % 2 else "stone", at=(x, 91 + 10 * k, z), part="Roof")
    for z in (52, 16, -20, -56):                                        # a strip of light under every second course
        for s in (-1, 1):
            m.add(brick((1.4, 2.2, 9), .3), "glow", at=(s * 42.6, 29.5, z - 8), part="GlowLamp")
    return m


@T.model
def TombFalcon():
    m = T.Set("TombFalcon", grow=1.3)
    m.add(brick((15, 4, 18), .16), "bronze", at=(0, 2, 0))
    m.add(brick((13, 2, 16), .2), "stone2", at=(0, 4.8, 0))
    m.add(S.ball((11.5, 24, 13), n=12, m=8, power=2.7), "stone", at=(0, 16.6, .8), rot=(8, 0, 0))
    m.add(brick((8, 14, 5), .3, (.7, .6)), "stone", at=(0, 11, 7.6), rot=(-14, 0, 0))   # its tail on the plinth
    for s in (-1, 1):
        m.add(brick((3.6, 5.4, 4), .28), "stone", at=(s * 2.9, 8, -4.4))
        for k in (-1, 0, 1):
            m.add(brick((1.25, 1.5, 4), .3), "bronze2", at=(s * 2.9 + k * 1.35, 6.4, -7), rot=(0, -k * 10, 0))
        # the folded wing: a shoulder, then three rows of long feathers
        m.add(S.ball((4.4, 9, 10), n=8, m=6, power=2.6), "stone2", at=(s * 6, 22, .4), rot=(6, 0, s * -5))
        for row, (y0, y1, z0, w, paint) in enumerate(((22, 13.5, -3.4, 3, "turq"), (20, 8.4, -3, 3.1, "stone2"), (16, 5.8, -1.6, 3.2, "bronze2"))):
            for k in range(4):
                z = z0 + 3 * k
                m.add(along((s * (7.3 - .35 * row), y0 - .5 * k, z), (s * (6.9 - .3 * row), y1 - .2 * k, z + 2.4), (w, 1.5), (.72, .8), z=(s, 0, 0)), paint)
    for row in range(4):                                                # the breast in scales
        for k in range(4 - row % 2):
            x = (k - (3 - row % 2) / 2) * 2.5
            y = 20.6 - 2.7 * row
            m.add(brick((2.3, 3.1, 1.2), .34, (1, 1)), "stone2" if row % 2 else "bronze2", at=(x, y, -5.7 - .28 * row + .1 * x * x), rot=(-6 + 5 * row, -x * 6, 0))
    m.add(shell([(6.3, -1.2), (7.2, -.9), (7.2, .9), (6.2, 1.3), (5, 0)], 12), "bronze2", at=(0, 25.4, .1), rot=(8, 0, 0))
    for a in (-52, -26, 0, 26, 52):
        t = math.radians(a)
        m.add(brick((1.6, 1.7, 1), .3), "turq", at=(-7.1 * math.sin(t), 25.4 - .95 * math.cos(t) + .9, .1 - 7.1 * math.cos(t)), rot=(0, a, 0))
    # the head: broad and flat on top
    m.add(S.ball((10.6, 10.4, 11.4), n=12, m=8, power=3.2), "stone2", at=(0, 30.4, -.6))
    m.add(brick((10.6, 2.2, 10.6), .24), "bronze2", at=(0, 35.6, -.2))
    m.add(brick((8.6, 1, 8.6), .3), "stone2", at=(0, 37, -.2))
    m.add(brick((2.6, 2.6, 1.4), .3), "turq", at=(0, 35.6, -5.6))
    m.add(S.loft([[(x * w, y * h + dy, z) for x, y in ((-1, -.9), (1, -.9), (1.1, .2), (.55, 1), (-.55, 1), (-1.1, .2))] for z, w, h, dy in ((-10.6, .3, .6, -3.1), (-9.7, .9, 1.35, -1.5), (-7.4, 1.6, 1.9, -.4), (-5, 2, 2.2, 0))], 60), "bronze2", at=(0, 30.2, 0))
    for s in (-1, 1):
        m.add(brick((4, 1.3, 2.6), .3), "bronze2", at=(s * 3.1, 32.7, -5.3), rot=(0, s * 24, s * 13))      # the brow
        m.add(brick((3.3, 3, 1.6), .3), "socket", at=(s * 3.35, 30.6, -5.35), rot=(0, s * 24, 0))
        m.add(S.ball((2.3, 2.2, 1.1), n=8, m=5, power=2.6), "glow", at=(s * 3.5, 30.6, -6.05), rot=(0, s * 24, 0), part="GlowEye")
        m.add(along((s * 4.1, 29, -5.7), (s * 4.5, 25.8, -4.9), (1.2, 1), (.5, .8)), "socket")              # the mark under its eye
        for k in range(5):                                              # the cloth of its headdress
            m.add(brick((2.6, 2.3, 4.4), .24), "turq" if k % 2 else "bronze2", at=(s * (5.7 + .22 * k), 33 - 2.2 * k, 1.2 - .35 * k), rot=(0, 0, s * 5))
    return m


@T.model
def TombGlass():
    """its middle is the axle it turns on"""
    m = T.Set("TombGlass", loose=True, grow=1.5, least=0)
    for s in (-1, 1):
        m.add(S.lathe([(12.4, 0), (13.4, .7), (13.4, 2.4), (12.6, 3.1)], n=12), "bronze2", at=(0, 17 if s > 0 else -20.1, 0))
        m.add(S.lathe([(10.4, 0), (10.8, .5), (10.4, 1)], n=12), "turq", at=(0, 16.1 if s > 0 else -17.1, 0))
        for k in range(4):
            t = math.radians(45 + 90 * k)
            x, z = 11.3 * math.sin(t), 11.3 * math.cos(t)
            m.add(brick((2.6, 2.4, 2.6), .25), "bronze2", at=(x, s * 15.6, z))
        m.add(S.lathe([(2.2, 0), (3.6, .8), (3.6, 2.2), (2.4, 3)], n=10), "bronze2", at=(s * 10.4, 0, 0), rot=(0, 0, -90 * s))
        for k in range(8):                                              # the sun on its outer side
            t = math.radians(45 * k)
            m.add(along((4.4 * math.sin(t), s * 20.1, 4.4 * math.cos(t)), (10.6 * math.sin(t), s * 20.1, 10.6 * math.cos(t)), (2.2, 1), (.5, 1), z=(0, 1, 0)), "bronze")
        m.add(S.lathe([(3.6, 0), (3.6, .8), (2.8, 1.2)], n=10), "turq", at=(0, s * 19.9, 0), rot=(0 if s > 0 else 180, 0, 0))
    for k in range(4):
        t = math.radians(45 + 90 * k)
        x, z = 11.3 * math.sin(t), 11.3 * math.cos(t)
        m.add(S.lathe([(.95, -15), (.8, -8), (1.15, 0), (.8, 8), (.95, 15)], n=8), "bronze", at=(x, 0, z))
    m.add(shell([(11.8, -1.1), (12.6, -.8), (12.6, .8), (11.8, 1.1), (10.8, 0)], 16), "bronze2")
    up = [(6.4, 16.4), (9.3, 13.6), (9.7, 9.6), (7.6, 5.4), (3, 2), (1.5, 0)]
    wall = up + [(max(r - .55, .9), h) for r, h in up[::-1]]
    m.add(shell(wall, 16), "glass", part="Glass")
    m.add(shell([(r, -h) for r, h in wall], 14, 26, 308), "glass", part="Glass")             # a piece is out of it, toward +Z
    for x, y, a, w, h in ((-3.6, -13.6, 24, 2, 3.6), (3.8, -12.8, -20, 2.2, 4.6), (3.6, -7.6, -40, 1.6, 2.6)):
        m.add(brick((w, h, .5), .3, (.3, 1)), "glass", at=(x, y, 8.9), rot=(0, 0, a), part="Glass")
    m.add(S.lathe([(5.7, -16.2), (7.6, -14.9), (7.2, -13.9), (4.2, -12.3), (0, -11.4)], n=14), "sand", part="Sand")
    m.add(S.lathe([(1, .2), (2.5, 2.2), (6.7, 5.5), (8.6, 8.6), (8.7, 11), (5, 9.6), (0, 8.4)], n=14), "sand", part="Sand")
    m.add(S.lathe([(.5, -12), (.34, -7), (.5, -3), (.75, .8)], n=6), "sand", part="Stream")
    return m


@T.model
def TombPosts():
    """what the glass hangs in; its 0 is the axle, the floor lies 26 under it"""
    m = T.Set("TombPosts", grow=1.6)
    for s in (-1, 1):
        m.add(brick((6, 31, 9), .16, (.72, .62)), "stone2", at=(s * 18.4, -10.6, 0))
        m.add(brick((9, 4, 14), .2), "bronze", at=(s * 18.6, -24.2, 0))
        m.add(brick((6, 2.6, 7.6), .24), "turq", at=(s * 18.2, -14, 0))
        m.add(S.lathe([(4.6, 0), (5.8, 1), (5.8, 4), (4.6, 5)], n=12), "bronze2", at=(s * 15.6, 0, 0), rot=(0, 0, -90 * s))
        m.add(S.ball((2, 4.6, 4.6), n=8, m=5), "glow", at=(s * 20.8, 0, 0), part="GlowGem")
    m.add(brick((36, 2, 30), .3), "stone2", at=(0, -25.2, 0))
    m.add(brick((42, 1.4, 36), .3), "floor", at=(0, -25.7, 0))
    return m


@T.model
def TombCog():
    """a wheel in the x y plane, 16 to the ends of its teeth"""
    m = T.Set("TombCog", grow=1, least=0)
    m.add(S.hoop([(10.4, -1.7), (13.3, -1.7), (13.3, 1.7), (10.4, 1.7)], n=24), "bronze2")
    m.add(S.hoop([(9.6, -1), (10.8, -1), (10.8, 1), (9.6, 1)], n=24), "bronze")
    for k in range(12):
        t = math.radians(30 * k)
        m.add(brick((4, 4, 3.8), .18, (.66, .9)), "bronze2", at=(14.2 * math.sin(t), 14.2 * math.cos(t), 0), rot=(0, 0, -30 * k), up=(0, 1, 0))
        if k % 2:
            m.add(brick((2.8, 8, 2.2), .2, (.8, 1)), "bronze", at=(6.6 * math.sin(t), 6.6 * math.cos(t), 0), rot=(0, 0, -30 * k))
    m.add(S.lathe([(3, -2.6), (4, -2), (4, 2), (3, 2.6)], n=12), "bronze2", rot=(90, 0, 0))
    m.add(S.ball((4, 4, 6.4), n=8, m=5, power=2.4), "glow", part="GlowGem")
    return m


@T.model
def TombFeather():
    """2.9 long, its quill at 0, its tip toward +y"""
    m = T.Set("TombFeather", grow=1, least=0)
    m.add(S.tube([(0, 0, 0), (.02, 1, 0), (.1, 2.1, 0)], [.09, .075, .03], n=6), "glow", part="GlowQuill")
    for s in (-1, 1):
        for k in range(6):
            y, L = .62 + .3 * k, (.62, .74, .78, .74, .62, .5)[k]
            m.add(along((.03 * k * .5, y, 0), (.02 * k + s * L * .62, y + L * .95, 0), (.42, .16), (.5, .7), bevel=.3), "amber", up=(s * .3, 1, 0))
    m.add(brick((.42, .8, .16), .3, (.3, .8)), "amber", at=(.13, 2.62, 0), rot=(0, 0, -5))
    return m


@T.model
def TombFall():
    """sand that falls: 72 long from 0 down, and 8 further it looks the same"""
    m = T.Set("TombFall", grow=1, least=0)
    fat = (1.8, 1.95, 2.15, 2)
    m.add(S.lathe([(fat[k % 4], -72 + 2 * k) for k in range(37)], n=7, soft=20), "sand", up=(1, 0, 0), tone=((240, 168, 88), (255, 224, 146)))
    return m


# ------------------------------------------------------------------------------------------------ above

if __name__ == "__main__":
    T.run("Tomb")
