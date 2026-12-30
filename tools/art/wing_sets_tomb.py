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
import film_figures as FF  # noqa: E402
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
P("quill", (150, 66, 22), (255, 214, 132), W)
P("hemp0", (238, 184, 112), (238, 184, 112), W)                          # the rope: two pale strands and a dark one; every turn has to look like the next, so no foot and head
P("hemp1", (156, 88, 50), (156, 88, 50), W)
P("hemp2", (252, 214, 148), (252, 214, 148), W)
P("cord", (122, 54, 44), (164, 82, 56), W)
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


def shell(outline, n, start=0.0, turn=360.0, soft=40):
    """a closed outline [(radius, height)] turned round the y axis, `turn` degrees from `start` (0 = toward +Z)"""
    whole = turn >= 360
    rings = [[(r * math.sin(t), h, r * math.cos(t)) for r, h in outline] for t in (math.radians(start + turn * i / n) for i in range(n if whole else n + 1))]
    s = S.loft(rings, soft, closed=whole)
    return s if S._volume(s) > 0 else S.Solid(s.v, [q[::-1] for q in s.f], soft)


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


for n, c in (("Gilt", (250, 196, 92)), ("GiltL", (255, 232, 158)), ("GiltD", (206, 138, 60)), ("Jade", (40, 200, 186))):
    F.tone(n, c)
P("shine", (255, 255, 255), (255, 255, 255))


def gilt(m, s):
    """the outer side of a lid (s = 1 above, -1 below), carved and gilded: a rim of teeth, a ring of jade stones, a great flower of sixteen petals in two rows, its heart"""
    c = .5 if s < 0 else .75                                             # the lower one turns its face to the lens, the upper one never does
    g = m.cubes(c, (-13.5, 19.5 if s > 0 else -23, -13.5), (13.5, 23.25 if s > 0 else -19.5, 13.5), at=(0, .5 * s, 0))
    r, a = np.hypot(g.X, g.Z), np.degrees(np.arctan2(g.X, g.Z)) % 360
    h = (np.abs(g.Y) - 19.5) / c / 2                                     # how far out: a cube is .5
    ring = lambda lo, hi, up, key: g.put(key, (r > lo) & (r < hi) & (h < up))      # noqa: E731
    ring(0, 13, .5, "GiltD")
    ring(11.4, 13, 1, "Gilt")
    g.put("GiltL", (r > 11.4) & (r < 13) & (h < 1.5) & (np.floor(a / 7.5).astype(int) % 2 == 0))
    ring(9.6, 10.1, 1, "Gilt")
    if s > 0:
        return ring(0, 5, 1, "Gilt")
    stone = np.abs(a % 22.5 - 11.25) * np.radians(1) * r
    g.put("Jade", (np.abs(r - 10.7) < .75) & (stone < .9) & (h < 1))
    for off, long, up, body, rib in ((22.5, 9.4, 1, "Rust", "Copper"), (0, 9, 1.5, "Gilt", "GiltL")):
        d = np.abs((a - off + 22.5) % 45 - 22.5) * np.radians(1) * r      # from the middle of the nearest petal
        half = np.interp(r, (3, 5.5, 7.5, long), (1.2, 2.1, 1.7, .1))
        g.put(body, (r > 3) & (r < long) & (d < half) & (h < up))
        g.put(rib, (r > 3) & (r < long - 1) & (d < half - 1) & (h < up + .5))
    ring(0, 3.8, 2, "Gilt")
    ring(0, 3.1, 2.5, "Jade")
    ring(0, 1.7, 3, "GiltL")


@T.model
@F.cubed(.75, keep=("glass", "sand", "shine"), grow=1.15)
def TombGlass():
    """its middle is the axle it turns on. Shine = what its wall mirrors"""
    m = F.Set("TombGlass", loose=True, grow=1.1, least=0)
    for s in (-1, 1):
        m.add(S.lathe([(12.4, 0), (13.4, .7), (13.4, 2.4), (12.6, 3.1)], n=12), "bronze2", at=(0, 17 if s > 0 else -20.1, 0))
        m.add(S.lathe([(10.4, 0), (10.8, .5), (10.4, 1)], n=12), "turq", at=(0, 16.1 if s > 0 else -17.1, 0))
        for k in range(4):
            t = math.radians(45 + 90 * k)
            x, z = 11.3 * math.sin(t), 11.3 * math.cos(t)
            m.add(brick((2.6, 2.4, 2.6), .25), "bronze2", at=(x, s * 15.6, z))
        m.add(S.lathe([(2.2, 0), (3.6, .8), (3.6, 2.2), (2.4, 3)], n=10), "bronze2", at=(s * 10.4, 0, 0), rot=(0, 0, -90 * s))
        gilt(m, s)
    for k in range(4):
        t = math.radians(45 + 90 * k)
        x, z = 11.3 * math.sin(t), 11.3 * math.cos(t)
        m.add(S.lathe([(.95, -15), (.8, -8), (1.15, 0), (.8, 8), (.95, 15)], n=8), "bronze", at=(x, 0, z))
    m.add(shell([(11.8, -1.1), (12.6, -.8), (12.6, .8), (11.8, 1.1), (10.8, 0)], 16), "bronze2")
    up = [(6.4, 16.4), (9.3, 13.6), (9.7, 9.6), (7.6, 5.4), (3, 2), (1.5, 0)]
    wall = up + [(max(r - .55, .9), h) for r, h in up[::-1]]
    m.add(shell(wall, 24, soft=80), "glass", part="Glass")
    m.add(shell([(r, -h) for r, h in wall], 28, 26, 308, soft=80), "glass", part="Glass")      # it is open toward +Z
    for sign, spots in ((-1, ((33, 5.5, 1), (44, 1.6, .8), (-36, 3.4, 1), (-46, 1.2, .7), (150, 6, 1), (164, 2, .8))), (1, ((28, 6, 1), (40, 2, .8), (-52, 4, 1), (170, 6, 1)))):
        for mid, wide, long in spots:                                   # what it mirrors: bands of light that follow its curve and run out at both ends
            for side in (-.62, .06) if mid in (33, 28) else (-.62,) if abs(mid) < 90 else (.06,):      # on its inner or on its outer skin
                rows = []
                for u in np.linspace(0, 1, 13):
                    h = 3.6 + (13.2 - 3.6) * (.5 + (u - .5) * long)
                    r = np.interp(h, [q for _, q in up[::-1]], [q for q, _ in up[::-1]]) + side
                    half = math.radians(wide) / 2 * math.sin(math.pi * u) ** .6 + .002
                    rows.append([(q * math.sin(math.radians(mid) + e * half), sign * h, q * math.cos(math.radians(mid) + e * half)) for q, e in ((r - .03, -1), (r - .03, 1), (r + .03, 1), (r + .03, -1))])
                q = S.loft(rows, 80)
                m.add(q if S._volume(q) > 0 else S.Solid(q.v, [k[::-1] for k in q.f], 80), "shine", part="Shine")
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
    """2.9 long, its quill at 0, its tip toward +y; the quill goes on to a point 0.95 under 0, where it sticks in the sand. Heap = the dent round it"""
    m = T.Set("TombFeather", grow=1, least=0)
    m.add(S.tube([(.02, 1.1, 0), (.05, 1.6, 0), (.1, 2.1, 0)], [.075, .055, .03], n=6), "glow", part="GlowQuill")
    m.add(S.tube([(-.1, -.95, 0), (-.06, -.55, 0), (-.01, .05, 0), (.01, .56, 0), (.02, 1.14, 0)], [.012, .07, .1, .092, .076], n=6), "quill", part="Quill")
    m.add(S.tube([(-.02, -.02, 0), (0, .16, 0)], [.13, .12], n=6), "amber", part="Quill")
    for s in (-1, 1):
        for k in range(6):
            y, L = .62 + .3 * k, (.62, .74, .78, .74, .62, .5)[k]
            m.add(along((.03 * k * .5, y, 0), (.02 * k + s * L * .62, y + L * .95, 0), (.42, .16), (.5, .7), bevel=.3), "amber", up=(s * .3, 1, 0))
    m.add(brick((.42, .8, .16), .3, (.3, .8)), "amber", at=(.13, 2.62, 0), rot=(0, 0, -5))
    m.add(S.lathe([(1.5, -.3), (1.15, .0), (.8, .2), (.5, .24), (.3, .06), (.14, -.16), (0, -.2)], 9, 30), "sand", part="Heap")
    r = np.random.default_rng(5)
    for k in range(14):                                                 # grains that rolled off it
        a, d, w = math.tau * k / 14 + r.uniform(-.2, .2), r.uniform(.7, 1.7), r.uniform(.1, .22)
        m.add(brick((w, w, w), .12), ("sand", "amber")[k % 4 == 1], at=(d * math.sin(a), np.interp(d, (.5, .8, 1.15, 1.3), (.24, .2, 0, -.1)) + .05, d * math.cos(a)), rot=(20 * k, 31 * k, 0), part="Heap")
    return m


STRANDS, TURN = 3, 2.4                                                   # of the rope: how many, and how many studs one turn takes


def strand(k, y0, y1, r=.2, out=.24, n=6, ends=(1, 1)):
    """one strand of the rope from y0 to y1; ends = how fat it is there"""
    rows = max(2, round((y1 - y0) / TURN * n) + 1)
    ys = np.linspace(y0, y1, rows)
    a = math.tau * (ys / TURN + k / STRANDS)
    return S.tube(np.c_[out * np.sin(a), ys, out * np.cos(a)], np.interp(ys, (y0, y1), (r * ends[0], r * ends[1])), n=5, soft=36, up=(.02, 0, 1))


@T.model
def TombRope():
    """one turn of the rope he slides down, from 0 up: the next one goes on where it ends. Three strands, one of them dark"""
    m = T.Set("TombRope", grow=1, least=0)
    for k in range(STRANDS):
        m.add(strand(k, -.05, TURN + .05), "hemp%d" % k)
    return m


@T.model
def TombKnot():
    """a knot in it: the rope wound twice round itself and drawn through, its middle at 0"""
    m = T.Set("TombKnot", grow=1.4, least=0)
    for y, tilt, r, key in ((-.3, 13, .36, "hemp0"), (.04, -11, .42, "hemp2"), (.36, 15, .35, "hemp0")):
        ring = [(r * math.sin(a), y + r * math.sin(a + 1) * math.tan(math.radians(tilt)), r * math.cos(a)) for a in np.linspace(0, math.tau, 10, endpoint=False)]
        m.add(S.tube(ring, .24, n=6, soft=40, up=(0, 1, 0), closed=True), key)
    m.add(S.tube([(-.1, -.5, -.42), (.2, -.12, -.68), (.24, .3, -.62), (-.06, .58, -.36)], [.16, .2, .2, .15], n=5, soft=40, up=(1, 0, 0)), "hemp1")
    return m


@T.model
def TombRopeEnd():
    """its lower end: bound with cord, under that the strands come apart. 0 = where the last turn begins, it hangs down 1.9"""
    m = T.Set("TombRopeEnd", grow=1.4, least=0)
    for y in (-.06, -.24, -.42):
        m.add(S.lathe([(.4, -.1), (.47, -.04), (.47, .04), (.4, .1)], 8, 40).at((0, y, 0)), "cord")
    r = np.random.default_rng(2)
    for k in range(9):                                                  # three threads of every strand, each its own way
        a = math.tau * k / 9 + r.uniform(-.2, .2)
        d, L = np.array((math.sin(a), 0, math.cos(a))), r.uniform(1, 1.5)
        side = np.array((d[2], 0, -d[0])) * r.uniform(-.25, .25)
        m.add(S.tube([d * .2 + (0, -.4, 0), d * .34 + side * .4 + (0, -.4 - L * .4, 0), d * r.uniform(.5, .8) + side + (0, -.4 - L * .8, 0), d * r.uniform(.6, 1) + side * 1.6 + (0, -.4 - L, 0)], [.13, .11, .08, .02], n=4, soft=40, up=(.1, 0, 1)), "hemp%d" % (k % 3))
    return m


@T.model
def TombFall():
    """sand that falls: 72 long from 0 down, and 8 further it looks the same"""
    m = T.Set("TombFall", grow=1, least=0)
    fat = (1.8, 1.95, 2.15, 2)
    m.add(S.lathe([(fat[k % 4], -72 + 2 * k) for k in range(37)], n=7, soft=20), "sand", up=(1, 0, 0), tone=((240, 168, 88), (255, 224, 146)))
    return m


# ------------------------------------------------------------------------------------------------ above

# the falcon statues: film_smooth_birds.py
FF.into(T.MODELS, "TombFalcon")


if __name__ == "__main__":
    T.run("Tomb")
