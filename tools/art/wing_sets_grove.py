"""The models of the World Tree Wings' film, "The dance" (docs/SET_FILMS.md section 6, src/client/Cine/SetsGrove.luau): a clearing at night under roots
as thick as houses, moss round a still pond, mushrooms that are drums, hanging blossoms, two roots that carry him from cap to cap, the vines the stats
hang from. How to build it: setkit.py.

The clearing's middle is 0, 0, 0; he looks toward +Z, where the pond lies and the last picture's lens stands. The green belongs to the wings: all else is
teal, indigo and violet with warm lights. Big meshes are cut in two (B = behind him, F = before him), so that half of them is never drawn."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import blockkit as B  # noqa: E402
import setkit as T  # noqa: E402

S, P = T.S, T.paint
P("root", (40, 28, 96), (128, 108, 212))
P("root2", (30, 24, 84), (104, 94, 194))
P("bark", (72, 46, 128), (180, 148, 238))
P("moss", (10, 58, 88), (56, 158, 164))
P("moss2", (14, 74, 96), (84, 190, 178))
P("moss3", (14, 60, 98), (62, 150, 176))
P("earth", (14, 58, 92), (34, 96, 126))
P("leaf", (8, 34, 72), (44, 122, 158))
P("leaf2", (18, 24, 84), (78, 96, 188))
P("leaf3", (12, 58, 86), (92, 190, 186))
P("stem", (168, 140, 214), (250, 240, 255))
P("spot", (255, 236, 214), (255, 252, 240))
P("pebble", (70, 70, 140), (168, 176, 226))
P("vine", (22, 84, 104), (86, 176, 164))
P("night", (34, 84, 156), (30, 74, 146))

POND = (0.0, 14.5, 17.5, 11.0)                                           # its middle (x, z) and its half axes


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


def way(az):
    """a direction on the floor: 0 = toward +Z, 90 = toward +X"""
    return np.array((math.sin(math.radians(az)), 0, math.cos(math.radians(az))))


def side(z):
    return "B" if z < 0 else "F"


def pond(x, z, more=0.0):
    """under 1 = in the pond, made `more` studs wider"""
    return math.hypot((x - POND[0]) / (POND[2] + more), (z - POND[1]) / (POND[3] + more))


def limb(m, path, r, paint, rng, moss=0.0, n=None, twist=6):
    """a root: blocks that follow each other along a path, a ridge of bark on it, pads of moss on what looks up"""
    p = np.array(path, float)
    r = np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, len(r)), r)
    for i in range(len(p) - 1):
        a, b, k = p[i], p[i + 1], (r[i] + r[i + 1]) / 2
        d = (b - a) / np.linalg.norm(b - a)
        z = np.array((0, 0, 1.0)) if abs(d[2]) < .8 else np.array((1.0, 0, 0))
        z = z + rng.uniform(-1, 1, 3) * math.radians(twist)
        part = side((a[2] + b[2]) / 2)
        t = r[i + 1] / r[i]
        m.add(along(a, b, (2 * k * rng.uniform(.96, 1.06), 2 * k * rng.uniform(.94, 1.04)), (t, t), z, k * .7, .24), paint, part=part)
        up = np.array((0, 1.0, 0)) - d * d[1]
        if np.linalg.norm(up) > .35:
            up /= np.linalg.norm(up)
            if moss and rng.random() < moss:
                c = (a + b) / 2 + up * k * .92
                m.add(along(c - d * k * .8, c + d * k * .8, (k * 1.5, k * .62), (1, 1), up, 0, .3), "moss" if i % 2 else "moss2", part=part)
        out = np.cross(d, up if np.linalg.norm(up) > .1 else (1, 0, 0))
        for s in (-1, 1):
            c = out * k * .86 * s + d * rng.uniform(-.2, .2) * k
            m.add(along(a + c, b + c, (k * .55, k * .6), (t, t), z, k * .5, .3), "bark" if s > 0 else paint, part=part)


# ------------------------------------------------------------------------------------------------ the clearing

@T.model
def GroveGround():
    """the moss round the pond; its heads lie at 0 where he walks. Under it is nothing: the pond shows what stands above it"""
    r = np.random.default_rng(5)
    m = T.Set("GroveGround", grow=1.25, reach=14)
    n, rings = 40, []
    for k, y in ((1.0, -.5), (None, -.5), (None, -1.3), (1.0, -1.3)):
        ring = []
        for i in range(n):
            a = -math.tau * i / n
            if k:
                ring.append((POND[0] + POND[2] * math.sin(a), y, POND[1] + POND[3] * math.cos(a)))
            else:
                ring.append((62 * math.sin(a), y, 62 * math.cos(a)))
        rings.append(ring)
    s = S.loft(rings, 40, (False, False), closed=True)
    if S._volume(s) < 0:
        s = S.Solid(s.v, [q[::-1] for q in s.f], 40)
    m.add(s, "earth", keep=True)
    # cushions of moss: small ones near him, larger ones outside
    for R0, size, step in ((0, 5.2, 0), (5.2, 5.4, 9), (10.6, 6.0, 12), (16.6, 6.8, 16), (23.4, 8.0, 19), (31.4, 9.6, 21), (41, 12, 22), (52, 13, 24)):
        for i in range(max(step, 1)):
            a = 360 * (i + r.uniform(-.12, .12)) / max(step, 1) + R0 * 7
            x, _, z = way(a) * (R0 + (size * .35 if step else 0))
            w = size * r.uniform(1.16, 1.36)
            if pond(x, z, w * .52) < 1:
                continue
            far = max(R0 - 16, 0)
            top = -abs(r.uniform(0, .2)) + (r.uniform(.2, 1) * far * .035 if z < 0 or abs(x) > 12 else 0)
            h = 1.0 + max(top, 0)
            m.add(brick((w, h, w * r.uniform(.85, 1.05)), .46, (.86, .86)), ("moss", "moss2", "moss", "moss3")[r.integers(4)], at=(x, top - h / 2, z), rot=(0, a + r.uniform(-12, 12), 0))
    # stones and tufts round the water, which hide its edge
    for i in range(34):
        a = math.tau * (i + r.uniform(-.2, .2)) / 34
        x, z = POND[0] + (POND[2] + .5) * math.sin(a), POND[1] + (POND[3] + .5) * math.cos(a)
        if z < 5 and abs(x) < 7:                                         # where he stands the moss itself is the edge
            m.add(brick((2.6, .9, 2.2), .3, (.9, .9)), "moss2", at=(x, -.5 - r.uniform(0, .06), z - .5), rot=(0, r.uniform(-20, 20), 0))
            continue
        k = r.uniform(1.4, 2.7)
        m.add(brick((k * 1.2, k * .75, k), .3, (.8, .8)), "pebble" if i % 3 else "moss2", at=(x, -.75 + k * .2, z), rot=(r.uniform(-8, 8), r.uniform(0, 90), r.uniform(-8, 8)))
    return m


@T.model
def GroveRoots():
    """the tree itself: its foot stands behind like a wall, five roots come out of it over the clearing, low ones lie all round"""
    r = np.random.default_rng(8)
    m = T.Set("GroveRoots", grow=1.2, reach=40)
    for x, z, k in ((-46, -50, 12), (-24, -62, 14), (2, -66, 15), (28, -61, 13), (49, -49, 12)):
        limb(m, [(x * 1.05, -4, z + 6), (x * .98, 16, z), (x * .86, 38, z + 1), (x * .74, 62, z + 6), (x * .6, 88, z + 14)], [k * 1.15, k, k * .92, k * .86], "root" if x % 4 else "root2", r)
    # arches: out of the wall, over the clearing, into the ground before and beside it
    limb(m, [(-26, 46, -54), (-37, 47, -36), (-46, 41, -16), (-51, 28, 4), (-52, 12, 20), (-50, -4, 31)], [8.5, 7.6, 6.6, 6, 7], "root", r, .8)
    limb(m, [(28, 40, -54), (39, 42, -38), (48, 37, -20), (52, 25, -2), (51, 10, 13), (47, -4, 22)], [8, 7.2, 6.4, 5.8, 7], "root2", r, .8)
    limb(m, [(-10, 66, -56), (-13, 66, -34), (-8, 62, -10), (6, 57, 14), (24, 46, 36), (38, 26, 50), (44, -4, 56)], [7.5, 6.6, 6, 5.6, 5.6, 6.4], "root", r, .4)
    # low ones that lie round the moss
    limb(m, [(-36, 14, -48), (-29, 9, -38), (-25, 4.6, -29), (-26, 1.6, -20), (-30, -2, -12)], [5, 4, 3.4, 3], "root2", r, .9)
    limb(m, [(34, 13, -46), (27, 9, -37), (24, 5, -29), (25.5, 1.4, -21), (31, -2.4, -14)], [4.8, 4, 3.3, 2.8], "root", r, .9)
    limb(m, [(-54, 5, 34), (-40, 6, 42), (-24, 4.5, 47), (-6, 2.6, 49), (10, 2, 48), (24, -2, 45)], [5.4, 4.6, 4, 3.4], "root2", r, .9)
    return m


@T.model
def GroveCrown():
    """leaves all round and overhead, seen from inside, with holes for the night; bushes close the foot of it"""
    r = np.random.default_rng(12)
    m = T.Set("GroveCrown", grow=1.12, reach=30)
    for el, n, R, size in ((4, 26, 66, 17), (19, 24, 70, 17), (35, 19, 71, 18), (51, 14, 72, 19), (67, 9, 72, 20)):
        for i in range(n):
            a = 360 * (i + r.uniform(-.25, .25)) / n + el * 3
            if el > 12 and r.random() < .1:
                continue
            e = math.radians(el + r.uniform(-4, 4))
            q = way(a) * math.cos(e) * R + np.array((0, math.sin(e) * R * 1.05, 0))
            k = size * r.uniform(.85, 1.2)
            m.add(brick((k * 1.08, k * r.uniform(.86, 1.12), k * .7), .26, (.88, .88)), ("leaf", "leaf2", "leaf")[r.integers(3)], at=tuple(q), rot=(r.uniform(-14, 14), a + r.uniform(-16, 16), r.uniform(-14, 14)), part=side(q[2]))
            for _ in range(1 if el < 60 else 0):                         # a brighter, smaller one before it
                c = q * r.uniform(.86, .9) + np.array((r.uniform(-7, 7), r.uniform(-5, 4), r.uniform(-7, 7)))
                j = k * r.uniform(.38, .55)
                m.add(brick((j, j * .75, j * .8), .28, (.86, .86)), "leaf3" if r.random() < .5 else "leaf2", at=tuple(c), rot=(r.uniform(-20, 20), a + r.uniform(-40, 40), r.uniform(-20, 20)), part=side(c[2]))
    return m


@T.model
def GroveSky():
    """the night behind the leaves, seen from inside; the film gives it a plain skin"""
    m = T.Set("GroveSky", loose=True, grow=1.0, least=0)
    s = S.lathe([(118 * math.cos(math.radians(a)), 118 * math.sin(math.radians(a)) - 6) for a in (-6, 10, 30, 50, 70)] + [(0, 114)], 24, 90)
    m.add(S.Solid(s.v, [q[::-1] for q in s.f if len(q) < 24], 90), "night", part="GlowSky", keep=True, tone=((40, 104, 172), (14, 22, 74)))
    return m


@T.model
def GroveDeep():
    """what lies behind the picture in the pond: the same night, upside down"""
    m = T.Set("GroveDeep", loose=True, grow=1.0, least=0)
    s = S.lathe([(0, -46), (26, -42), (46, -28), (57, -12), (61, -1.35)], 24, 90)
    m.add(S.Solid(s.v, [q[::-1] for q in s.f if len(q) < 24], 90), "night", part="GlowDeep", keep=True, tone=((6, 14, 50), (18, 62, 112)))
    return m


@T.model
def GroveWater():
    m = T.Set("GroveWater", loose=True, grow=1.0, least=0)
    n = 32
    m.add(S.plate([((POND[2] + .7) * math.cos(math.tau * i / n), (POND[3] + .7) * math.sin(math.tau * i / n)) for i in range(n)], .1, .02, 1), "tint", at=(POND[0], -.68, POND[1]), rot=(90, 0, 0), part="TintWater", keep=True)
    return m


# ------------------------------------------------------------------------------------------------ what plays

@T.model
def GroveShroom():
    """a drum: 6.4 to the flat of its cap. Its cap takes the film's colour; the spots and the gills light up when it is struck"""
    r = np.random.default_rng(2)
    m = T.Set("GroveShroom", loose=True, grow=1.5, least=500, reach=5)
    m.add(S.lathe([(1.9, -.6), (1.75, .3), (1.3, 1.5), (1.05, 3), (1.1, 4.3), (1.5, 5)], 8, 50), "stem")
    m.add(S.lathe([(1.35, 3.2), (2.0, 2.95), (2.1, 3.15), (1.25, 3.75)], 8, 50), "stem", tone=((206, 176, 240), (255, 250, 255)))
    m.add(S.lathe([(3.4, 4.35), (4.15, 4.25), (4.55, 4.6), (4.4, 5.2), (3.8, 5.85), (2.6, 6.3), (1.2, 6.42), (0, 6.42)], 12, 46), "tint", part="TintCap", keep=True, tone=((150, 146, 190), (255, 255, 255)))
    m.add(S.lathe([(1.2, 4.3), (3.9, 4.18), (3.9, 4.5), (1.2, 4.5)], 12, 30), "glow", part="GlowGills", keep=True)
    for i in range(9):
        a, R = i * 40 + r.uniform(-9, 9), (3.65, 2.35, 4.2)[i % 3]
        y = np.interp(R, (1.2, 2.6, 3.8, 4.4), (6.42, 6.3, 5.85, 5.2))
        k, tip = r.uniform(.8, 1.25) * (1.0 if R < 4 else .8), (0, 16, 38, 62)[int(np.digitize(R, (1.2, 2.6, 3.9)))]
        m.add(brick((k, .34, k), .4, (.8, .8)).at(rot=(tip, 0, 0)), "glow", at=tuple(way(a) * R + (0, y, 0)), rot=(0, a, 0), part="GlowSpots", keep=True)
    return m


@T.model
def GroveBlossom():
    """a bell on a stalk, its 0 at the bough it hangs from, its mouth 7 below. Half open: the film makes it narrow and long or wide and short"""
    m = T.Set("GroveBlossom", loose=True, grow=1.4, least=500, reach=5)
    m.add(S.tube([(0, .4, 0), (.12, -1, .1), (-.1, -2.2, 0), (0, -3.4, 0)], .16, 5), "vine", part="Stalk", keep=True)
    m.add(brick((1.3, .8, 1.3), .3, (.5, .5)), "vine", at=(0, -3.4, 0), rot=(0, 30, 0), part="Stalk", keep=True)
    for i in range(6):
        d = way(i * 60)
        a, b, c = d * .5 + (0, -3.6, 0), d * 1.35 + (0, -5.5, 0), d * 2.25 + (0, -6.7, 0)
        m.add(along(b, a, (1.55, .42), (.5, .8), d, .3, .4), "tint", part="TintBell", keep=True, tone=((255, 250, 255), (186, 170, 220)))
        m.add(along(c, b, (1.25, .4), (1.2, 1), d, .3, .4), "tint", part="TintBell", keep=True, tone=((255, 255, 255), (246, 236, 252)))
    m.add(S.ball((1.05, 1.7, 1.05), 6, 4), "glow", at=(0, -5.1, 0), part="GlowHeart", keep=True)
    return m


@T.model
def GroveLift():
    """a root that carries him: its foot at 0, a flat curl 9 studs up to stand on; the film leans it over from cap to cap"""
    r = np.random.default_rng(6)
    m = T.Set("GroveLift", loose=True, grow=1.4, least=900, reach=8)
    p = [(0, -7, 0), (0, -2, 0), (.7, 2, .2), (.3, 5, 0), (-.5, 7.4, 0)]
    for i in range(len(p) - 1):
        k = (3.4, 2.7, 2.1, 1.7)[i]
        m.add(along(p[i], p[i + 1], (k, k * .92), (.82, .82), (0.05, 0, 1), k * .5, .26), "bark" if i % 2 else "root", keep=True)
        m.add(along(np.array(p[i]) + (k * .36, 0, k * .3), np.array(p[i + 1]) + (k * .3, 0, k * .24), (k * .5, k * .5), (.8, .8), (0, 0, 1), k * .4, .3), "root", keep=True)
    m.add(brick((4.2, 1.1, 3.6), .36, (.92, .92)), "bark", at=(0, 8.45, 0), keep=True)
    m.add(brick((3.5, .5, 3.0), .4, (.9, .9)), "moss2", at=(0, 8.8, 0), keep=True)
    for a, b in (((2.0, 8.4, .3), (3.3, 9.4, .4)), ((3.3, 9.4, .4), (2.7, 10.5, .4)), ((-1.9, 8.4, -.4), (-3.0, 7.6, -.5))):
        m.add(along(a, b, (.95, .9), (.75, .75), (0, 0, 1), .5, .3), "root", keep=True)
    for i in range(5):
        a = i * 72 + 20
        m.add(brick((.7, .22, 1.2), .4, (.8, .8)), "leaf3", at=tuple(way(a) * 1.8 + (0, 5 + i * .7, 0)), rot=(-30, a, 0), keep=True)
    return m


def leafy(m, a, b, w, deep, paint, part="", face=(0, 0, 1), tone=None):
    """a thick leaf from its stalk to its tip"""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    L = np.linalg.norm(d)
    x = d / L
    z = np.array(face, float) - x * (np.array(face, float) @ x)
    z /= np.linalg.norm(z)
    o = [(0, 0), (.16 * L, .34 * w), (.45 * L, .5 * w), (.78 * L, .32 * w), (L, 0), (.78 * L, -.32 * w), (.45 * L, -.5 * w), (.16 * L, -.34 * w)]
    m.add(S.plate(o, deep, .3 * deep, 1, puff=deep * .4), paint, at=tuple(a), rot=np.stack([x, np.cross(z, x), z], 1), part=part, up=tuple(x), tone=tone, keep=True)


@T.model
def GroveVine():
    """a vine 26 long that hangs from 0 upward: its lower end is 0, where a card is tied to it"""
    r = np.random.default_rng(9)
    m = T.Set("GroveVine", loose=True, grow=1.1, least=400, reach=3)
    p = [(.16 * math.sin(i * 1.3), i * 2.0, .14 * math.cos(i * 1.7)) for i in range(14)]
    m.add(S.tube(p, .13, 5), "vine", keep=True)
    m.add(brick((.5, .42, .5), .35), "vine", at=(0, .1, 0), keep=True)
    for i in range(1, 13):
        a = i * 137 + r.uniform(-20, 20)
        d, q = way(a), np.array(p[i]) + (0, r.uniform(-.6, .6), 0)
        leafy(m, q, q + d * 1.25 + (0, -.55, 0), .8, .16, "leaf3" if i % 3 else "moss2", face=(0, 1, .3))
    return m


@T.model
def GroveSpray():
    """a branch with big leaves for the near edge of a picture: it comes from +x and points to -x, 14 long"""
    r = np.random.default_rng(4)
    m = T.Set("GroveSpray", loose=True, grow=1.2, least=700, reach=6)
    p = [(9, 1.0, 0), (4, .7, .2), (0, 0, 0), (-3, -.8, -.1), (-5.4, -1.8, 0)]
    m.add(S.tube(p, [.42, .36, .28, .2, .1], 6), "root", keep=True)
    for i, (x, y) in enumerate(((7, .9), (5, .8), (3, .5), (1, .2), (-1, -.3), (-2.6, -.8), (-4.2, -1.3), (-5.3, -1.8))):
        s = 1 if i % 2 else -1
        L = r.uniform(3.3, 4.4) * (1 - .03 * i)
        leafy(m, (x, y, 0), (x - L * .55, y + s * L * .7 - .4, r.uniform(-.7, .7)), L * .52, .3, ("leaf3", "leaf", "leaf2")[i % 3], face=(r.uniform(-.3, .3), .15, 1))
    leafy(m, (-5.3, -1.8, 0), (-9, -3.2, .2), 1.9, .3, "leaf3")
    return m


@T.model
def GroveBough():
    """the bough over the last picture, 44 wide, from side to side, moss on its back and leaves under it"""
    r = np.random.default_rng(15)
    m = T.Set("GroveBough", loose=False, grow=1.3, least=1500, reach=10)
    p = [(-24, 3.4, -2), (-15, 1.4, -.5), (-6, .3, .4), (4, .2, .3), (13, 1.6, -.4), (23, 4.2, -2)]
    k = (3.4, 2.9, 2.5, 2.4, 2.8, 3.4)
    for i in range(5):
        w = (k[i] + k[i + 1]) / 2
        m.add(along(p[i], p[i + 1], (w, w * .95), (k[i + 1] / k[i],) * 2, (0, .08, 1), w * .5, .26), "root" if i % 2 else "bark")
        q = (np.array(p[i]) + p[i + 1]) / 2 + (0, w * .5, 0)
        m.add(brick((6.4, 1.1, w * .9), .36, (.86, .8)), "moss2" if i % 2 else "moss", at=tuple(q), rot=(0, 0, math.degrees(math.atan2(p[i + 1][1] - p[i][1], p[i + 1][0] - p[i][0]))))
    for i in range(15):
        x = -21 + i * 3 + r.uniform(-.8, .8)
        y = np.interp(x, [q[0] for q in p], [q[1] for q in p]) - 1.1
        leafy(m, (x, y, .6), (x + r.uniform(-1.4, 1.4), y - r.uniform(1.8, 3.0), r.uniform(.4, 1.6)), 1.5, .26, ("leaf3", "leaf2", "leaf")[i % 3], face=(r.uniform(-.4, .4), 0, 1))
    return m


if __name__ == "__main__":
    T.run("Grove")
