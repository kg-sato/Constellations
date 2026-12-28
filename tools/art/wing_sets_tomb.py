"""The models of the Sandglass Wings' film, "The tomb" (docs/SET_FILMS.md section 6, src/client/Cine/SetsTomb.luau): the buried hall, its falcon
statues, the great glass between its two posts, the cog wheels, sand that falls and the amber feather. Since 28 December 2026 its stone is the layered,
stepped stone of section 13 (tools/art/film_kit.py); the glass, its sand and the feather stay as they were. How to build it: setkit.py.

Statues look toward -Z. The hall: he comes down at +Z, the glass stands at -Z."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import blockkit as B  # noqa: E402
import film_kit as F  # noqa: E402
import setkit as T  # noqa: E402

S, P = T.S, T.paint
W = S.WARM
F.section(13)
# the tones of section 13, drawn to the amber of this film's own light, which the owner has approved; nothing in the hall is black
WARM = dict(Sand=(232, 162, 104), SandL=(248, 198, 130), SandM=(208, 134, 86), Umber=(204, 134, 84), Ochre=(186, 108, 70), Rust=(146, 74, 58), RustD=(116, 58, 60), Plum=(98, 48, 74), Copper=(172, 92, 54), Brass=(242, 182, 88), Verd=(34, 184, 174))
for n, c in WARM.items():
    F.tone(n, c)
for old, foot, head in (("stone", "Ochre", "Sand"), ("stone2", "SandM", "SandL"), ("dark", "RustD", "Rust"), ("floor", "Ochre", "Sand"), ("bronze", "Rust", "Copper"), ("bronze2", "Copper", "Brass"), ("turq", "Verd", "Verd"), ("socket", "Plum", "Plum")):
    P(old, WARM[foot], WARM[head])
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


def layers(g, on, out, keys=("Rust", "Ochre", "Rust"), high=14, ledge="SandM", band="RustD"):
    """layered stone: courses of blocks of `keys`, a dark hard band and a pale ledge over every course. on = the wall, out = the wall one step nearer"""
    v = g.Y % high
    F.blocks(g, on, keys, 12)
    g.put(band, on & (v < 2))
    g.put(ledge, out & (v >= high - 2) & (g.Y > 0))
    g.put(band, out & (g.Y > 0) & (g.Y < 2))


@T.model
def TombHall():
    r = np.random.default_rng(13)
    m = F.Set("TombHall", studs=2, grow=1.3, reach=44)
    f = m.cubes(1, (-49, -4, -101), (49, 0, 75))                        # the floor: plates with studs, a lane of lighter ones down the middle
    x, z = f.X[:, 0, :], f.Z[:, 0, :]
    i, j = np.floor((x + 49) / 14).astype(int), np.floor((z + 101) / 14).astype(int)
    drop = r.choice((0, 0, 0, 1), (8, 14))
    drop[3] = 0
    joint = ((x + 49) % 14 < 1) | ((z + 101) % 14 < 1)
    key = np.where(i == 3, "Sand", np.where((i + j) % 2 == 0, "SandM", "Ochre")).astype("U8")
    key[joint] = "Rust"
    F.land(f, -(drop[i, j] + joint).astype(float), key)

    g = m.cubes(2, (-54, 0, -108), (54, 90, 76))
    x, y = np.abs(g.X), g.Y
    u = (g.Z - 58 + 14) % 28 - 14                                       # from the middle of the nearest pier; they stand 28 apart
    side = (g.Z > -90) & (y < 84)
    layers(g, side & (x > 44), side & (x > 42))
    niche = side & (np.abs(np.abs(u) - 14) < 5) & (y > 16) & (y < 36 + np.sqrt(np.maximum(25 - (np.abs(u) - 14) ** 2, 0)))
    g.put("Umber", niche & (x > 44))                                    # a tall blind window between two piers
    g.cut(niche & (x < 46))
    for lo, hi, half, key in ((0, 6, 6, "Copper"), (6, 60, 4, "Sand"), (60, 63, 5, "Verd"), (63, 70, 6, "Copper"), (70, 84, 4, "Ochre")):    # the piers
        g.put(key, side & (np.abs(u) < half) & (y > lo) & (y < hi) & (x > 40 - half + 2))
    g.put("Brass", side & (np.abs(u) < 6) & (y > 66) & (y < 68) & (x > 36))
    g.put("SandL", side & (np.abs(u) < 4) & (np.abs(y % 18 - 9) < 1) & (y > 6) & (y < 60) & (x > 36))
    back = (y < 84) & (g.Z < -88)
    layers(g, back & (g.Z < -96), back & (g.Z < -94))                   # behind the glass: a tall niche between two shoulders
    layers(g, back & (x > 17), back & (x > 17) & (g.Z < -86), ("Ochre", "SandM", "Ochre"), ledge="Sand", band="Rust")
    for lo, hi, half, front, key in ((0, 5, 5, -81, "Copper"), (5, 60, 4, -83, "Sand"), (60, 64, 5, -81, "Brass"), (64, 78, 4, -82, "Ochre")):
        g.put(key, (np.abs(x - 23) < half) & (y > lo) & (y < hi) & (g.Z < front) & (g.Z > -96))
    g.put("SandL", (x < 30) & (y > 68) & (y < 78) & (g.Z < -82) & (g.Z > -96))
    g.put("Rust", (x < 30) & (y > 68) & (y < 70) & (g.Z < -80) & (g.Z > -96))
    g.put("Verd", (x < 5) & (y > 70) & (y < 76) & (g.Z < -80) & (g.Z > -86))

    n = m.cubes(2, (-50, 0, 70), (50, 86, 90), part="Front")            # where he comes in: a wall in layers with blind windows
    F.wall(n, (0, 0, 80), (98, 84, 14), ("Ochre", "SandM", "Ochre"), "Sand", "Umber", bay=20, floor=28)      # the windows lie deep in the shade: this comes out as a dark brown

    c = m.cubes(2, (-52, 74, -110), (52, 130, 84), part="Roof")
    box = lambda key, x, y, z, w, h, d: c.put(key, c.box((x - w / 2, y - h / 2, z - d / 2), (x + w / 2, y + h / 2, z + d / 2)))      # noqa: E731
    for i in range(6):                                                  # slabs, and beams under them; nothing where the hole is
        for j in range(11):
            x, z = -40 + 16 * i, 72 - 16 * j
            if not (HOLE[0] - 8 < x < HOLE[1] + 8 and HOLE[2] - 8 < z < HOLE[3] + 8):
                box("Rust" if (i + j) % 2 else "RustD", x, 85 + 2 * ((i + j) % 2), z, 16, 6, 16)
    for j in range(8):
        z = 62 - 22 * j
        if not HOLE[2] - 3 < z < HOLE[3] + 3:
            box("Copper", 0, 79, z, 96, 6, 6)
            box("Brass", 0, 77, z, 96, 2, 8)
    for x, z, w, d in ((0, 29, 36, 8), (0, 55, 36, 8), (-13, 42, 8, 20), (13, 42, 8, 20)):
        box("SandL", x, 82, z, w, 8, d)
        for k in range(4):                                              # the shaft that goes up from it
            box("Sand" if k % 2 else "Ochre", x, 91 + 10 * k, z, w - 6 * (w > 20), 10, d)
            box("Rust", x, 87 + 10 * k, z, w - 6 * (w > 20), 2, d)
    for z in (52, 16, -20, -56):                                        # a strip of light under every second course
        for s in (-1, 1):
            m.add(brick((1.4, 2.2, 9), .3), "glow", at=(s * 42.6, 29.5, z - 8), part="GlowLamp")
    return m


@T.model
@F.cubed(1)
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
            for k in range(4):                                          # cubes: each row stands a step under the one over it, a groove between two feathers
                z = -3 + 3 * k
                m.add(brick((.9, y0 - y1 - 2 * (k % 2) - .1, 1.9), .02), paint, at=(s * (8.5 - row), (y0 + y1) / 2 + k % 2, z))
    for row in range(4):                                                # the breast in scales
        for k in range(4 - row % 2):
            x = (k - (3 - row % 2) / 2) * 3
            m.add(brick((1.9, 1.9, 1.9), .02), "stone2" if row % 2 else "bronze2", at=(x, 21 - 3 * row, -6 + (abs(x) > 4)))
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
@F.cubed(.75, keep=("glass", "sand"))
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
@F.cubed(1)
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
@F.cubed(.8)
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
