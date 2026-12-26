"""The models of the Starsea Wings' film, "The catch" (docs/SET_FILMS.md section 6, src/client/Cine/SetsLagoon.luau): a lagoon whose ground is the
night sky, its reefs, an island with one palm, a round boat with a rod that bends, a straw hat, a huge round old fish whose veil fins wave and fold, a
pearl, small fish, what water does (crown, ring of bubbles, wake, ripples, the edge the lens stands behind) and a rainbow. How to build it: setkit.py.

The water lies at y = 0. The boat's rod points toward +X; all fish look toward -Z."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import blockkit as B  # noqa: E402
import setkit as T  # noqa: E402

S, P = T.S, T.paint
SEA, C, W = S.SEA, S.COOL, S.WARM
P("deep", (18, 22, 84), (46, 170, 206), SEA)
P("rockw", (40, 62, 140), (122, 196, 214), SEA)
P("coral", (226, 74, 116), (255, 164, 150), W)
P("coral2", (244, 126, 52), (255, 214, 116), W)
P("coral3", (126, 78, 214), (214, 164, 255), C)
P("kelp", (22, 132, 116), (132, 236, 150), SEA)
P("sandy", (236, 190, 128), (255, 240, 198), W)
P("trunk", (140, 84, 58), (226, 164, 104), W)
P("palm", (28, 138, 96), (150, 232, 104), SEA)
P("wood", (150, 74, 48), (244, 172, 100), W)
P("wood2", (214, 86, 70), (255, 150, 110), W)
P("rope", (236, 206, 150), (255, 244, 212), W)
P("straw", (236, 178, 76), (255, 232, 146), W)
P("band", (214, 62, 82), (246, 104, 104), W)
P("koi", (255, 232, 196), (255, 138, 92), W)
P("scale", (255, 122, 86), (255, 178, 122), W)
P("veil", (22, 132, 190), (150, 246, 232), SEA)
P("lip", (222, 84, 104), (255, 138, 138), W)
P("white", (222, 238, 250), (255, 255, 255), C)
P("iris", (255, 176, 60), (255, 222, 112), W)
P("pupil", (16, 20, 58), (26, 32, 82), C)
P("foamy", (206, 246, 248), (255, 255, 255), SEA)
P("ripple", (150, 238, 240), (206, 252, 250), SEA)
P("fish", (255, 142, 64), (255, 214, 96), W)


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


def out(s):
    """the same solid with its faces outward"""
    return s if S._volume(s) > 0 else S.Solid(s.v, [q[::-1] for q in s.f], s.soft)


def fin(rows, n=10, power=2.0):
    """a wing-like body along x: rows = (x, y, z of its middle, its depth along z, its thickness)"""
    rings = []
    for x, y, z, c, t in rows:
        ring = []
        for i in range(n):
            a = math.tau * i / n
            u, v = math.cos(a), math.sin(a)
            ring.append((x, y + t / 2 * math.copysign(abs(v) ** (2 / power), v), z + c / 2 * math.copysign(abs(u) ** (2 / power), u)))
        rings.append(ring)
    return out(S.loft(rings, 60))


def star(r):
    """a small block of light on its corner, 8 triangles"""
    return S.Solid([(r, 0, 0), (-r, 0, 0), (0, r, 0), (0, -r, 0), (0, 0, r), (0, 0, -r)], [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)], 10)


# ------------------------------------------------------------------------------------------------ the place

@T.model
def LagoonDeep():
    """the bowl: light at its edge, night at its ground, and there the stars"""
    r = np.random.default_rng(15)
    m = T.Set("LagoonDeep", grow=1.5, reach=60)
    prof = [(158, 3), (150, -3), (126, -16), (104, -30), (78, -50), (46, -66), (0, -74)]
    under = [(max(a - 0, 0), b - 7) for a, b in prof[::-1]]
    under[-1] = (166, 2)
    rings = [[(a * math.sin(t), b, a * math.cos(t)) for a, b in under[1:] + prof[:-1]] for t in (math.tau * i / 28 for i in range(28))]
    s = out(S.loft(rings, 30, closed=True))
    m.add(s, "deep")
    m.add(S.lathe([(48, -76), (48, -66.4), (0, -73)], n=28), "deep", tone=((18, 22, 84), (20, 30, 98)))
    for i in range(46):                                                 # boulders in terraces, so that its wall is no plain skin
        a, k = r.uniform(0, 360), r.uniform(0, 1)
        d = 66 + 80 * k
        y = np.interp(d, [46, 78, 104, 126, 150], [-66, -50, -30, -16, -3])
        w = r.uniform(12, 24) * (.7 + .5 * k)
        m.add(brick((w, r.uniform(8, 15), w * .8), .26, (.8, .8)), "rockw", at=(d * math.sin(math.radians(a)), y + 1, d * math.cos(math.radians(a))), rot=(r.uniform(-10, 10), a + r.uniform(-30, 30), r.uniform(-10, 10)),
              tone=(tuple(np.array((20, 34, 108)) * (1 - k) + np.array((40, 120, 176)) * k), tuple(np.array((44, 80, 168)) * (1 - k) + np.array((126, 224, 220)) * k)))
    for i in range(150):
        a, d = r.uniform(0, math.tau), 74 * math.sqrt(r.uniform(.01, 1))
        y = np.interp(d, [0, 46, 78], [-73, -66, -50]) + r.uniform(1, 12)
        m.add(star(r.choice([.35, .5, .5, .8, 1.3])), "glow", at=(d * math.sin(a), y, d * math.cos(a)), rot=(0, r.uniform(0, 90), 0), part="GlowStar")
    return m


@T.model
def LagoonReef():
    """a pillar of rock whose head is a garden; its top lies at 0"""
    r = np.random.default_rng(4)
    m = T.Set("LagoonReef", grow=1.6)
    m.add(brick((13, 34, 12), .2, (1.15, 1.15)), "rockw", at=(0, -19, 0))
    m.add(brick((18, 7, 15), .3), "rockw", at=(1, -5, 0), rot=(0, 20, 3))
    m.add(brick((9, 6, 9), .3), "rockw", at=(-9, -8, 2), rot=(0, -20, -6))
    for x, z, w, h, p in ((-3, 1, 7, 4.4, "coral"), (5, -3, 5.4, 3.6, "coral3"), (-9.6, 2, 4.8, 3.4, "coral2")):
        m.add(S.ball((w, h * 1.4, w), n=10, m=6, power=2.3), p, at=(x, -1.4 if x > -9 else -4.6, z))
    for x, z, h, p in ((3, 4, 6, "coral2"), (7.4, 2, 5, "coral"), (-6.4, -3, 6.4, "coral3")):       # branches
        for k in range(5):
            a = math.radians(72 * k + 20)
            top = (x + 1.9 * math.sin(a), h * r.uniform(.72, 1), z + 1.9 * math.cos(a))
            m.add(along((x, -2, z), top, (1.5, 1.5), (.6, .6), z=(.3, 0, 1)), p)
            m.add(S.ball((1.5, 1.5, 1.5), n=6, m=4), p, at=top, tone=((255, 190, 170), (255, 236, 210)))
    for k in range(7):
        a = math.radians(50 * k)
        x, z = 1 + 7.4 * math.sin(a), 6 * math.cos(a)
        m.add(along((x, -3, z), (x + r.uniform(-1.4, 1.4), r.uniform(3.4, 8), z + r.uniform(-1, 1)), (1.6, .5), (.3, .6)), "kelp")
    return m


@T.model
def LagoonIsle():
    m = T.Set("LagoonIsle", grow=1.7)
    m.add(S.ball((30, 9, 25), n=14, m=8, power=2.5), "sandy", at=(0, -1.4, 0))
    m.add(brick((22, 30, 18), .2, (1.2, 1.2)), "rockw", at=(0, -17, 0))
    for x, z, w, a in ((10.4, 5, 6, 20), (13, -1, 4.4, 50), (-10, 6.4, 5, -20), (-11, -6, 6.6, 10)):
        m.add(brick((w, w * .8, w * .9), .28), "white", at=(x, .6, z), rot=(0, a, 6), tone=((150, 176, 204), (236, 246, 250)))
    p = [S.bezier(((-3, 1.8, 0), (-5, 12, 0), (2, 21, 1), (10, 24.6, 1.4)), i / 8) for i in range(9)]   # the palm leans far over
    for i in range(8):
        m.add(along(p[i], p[i + 1], (2.7 - .13 * i, 2.7 - .13 * i), (1.16, 1.16), more=.5, bevel=.26), "trunk")
    top = np.array(p[-1])
    for k, (a, L) in enumerate(((0, 12), (52, 13), (105, 12), (160, 13.4), (212, 12), (262, 13), (312, 12.4))):
        d = np.array((math.sin(math.radians(a)), 0, math.cos(math.radians(a))))
        q = [S.bezier((top, top + d * L * .4 + (0, 4, 0), top + d * L * .8 + (0, 1.6, 0), top + d * L + (0, -5, 0)), i / 4) for i in range(5)]
        for i in range(4):
            m.add(along(q[i], q[i + 1], ((4.4, 4.8, 4, 2.6)[i], .8), ((1.1, .84, .66, .3)[i], 1), z=(0, 1, 0), more=.5, bevel=.3), "palm")
    for x, z in ((1, .8), (-.8, 1), (.2, -1)):
        m.add(S.ball((2, 2.1, 2), n=8, m=5), "trunk", at=(top[0] + x, top[1] - 1.4, top[2] + z), tone=((96, 54, 48), (170, 104, 74)))
    return m


@T.model
def LagoonRim():
    """soft blocks of cloud where the water ends"""
    r = np.random.default_rng(6)
    m = T.Set("LagoonRim", grow=1)
    for i in range(84):
        a = math.radians(i * 360 / 84)
        d = 158 + r.uniform(-5, 11)
        w = r.uniform(13, 27)
        m.add(brick((w, w * r.uniform(.5, .9), w * .85), .26, (.9, .9)), "cloud", at=(d * math.sin(a), r.uniform(-2, 4), d * math.cos(a)), rot=(r.uniform(-5, 5), math.degrees(a) + r.uniform(-20, 20), r.uniform(-5, 5)))
    return m


@T.model
def LagoonTower():
    """a tower of cloud out of soft blocks, 110 high; it stands on 0"""
    r = np.random.default_rng(21)
    m = T.Set("LagoonTower", grow=1.2, reach=30)
    for i in range(34):
        u = (i + .5) / 34
        a, d = i * 2.4, (44 * (1 - u) ** .8 + 3) * r.uniform(.45, 1)
        w = 34 * (1 - .52 * u) * r.uniform(.75, 1.15)
        m.add(brick((w, w * r.uniform(.78, .96), w), .24, (.92, .92)), "cloud", at=(d * math.sin(a), 100 * u ** .92, .7 * d * math.cos(a)), rot=(r.uniform(-6, 6), r.uniform(-24, 24), r.uniform(-6, 6)))
    return m


@T.model
def LagoonWater():
    """the water itself: the film makes it see-through"""
    m = T.Set("LagoonWater", grow=1, least=0)
    m.add(S.lathe([(0, -.4), (156, -.4), (156, 0), (0, 0)], n=36), "tint", part="TintWater")
    return m


@T.model
def LagoonRipples():
    """pale strokes on the water, longer the farther out"""
    r = np.random.default_rng(9)
    m = T.Set("LagoonRipples", grow=1, least=0)
    for i in range(80):
        d, a = 24 + 116 * (i / 80) ** .8, i * 137.5 + r.uniform(-14, 14)
        w = r.uniform(3, 7) * (.7 + d / 70)
        if d * math.cos(math.radians(a)) > 12:                          # here the low lenses stand
            continue
        m.add(brick((w, .16, w * r.uniform(.1, .16)), .45), "ripple", at=(d * math.sin(math.radians(a)), .12, d * math.cos(math.radians(a))), rot=(0, r.uniform(-24, 24), 0))
    return m


# ------------------------------------------------------------------------------------------------ the boat and what is in it

@T.model
def LagoonBoat():
    m = T.Set("LagoonBoat", grow=1.8)
    outer, inner = [(2.2, -1.5), (3.7, -.9), (4.5, .3), (4.75, 1.7)], [(4.2, 1.7), (3.9, .5), (0, .45)]
    m.add(S.lathe(outer + inner, n=18), "wood", tone=((132, 60, 48), (240, 166, 98)))
    for y, r, p in ((.55, 4.62, "wood2"), (-.35, 4.2, "wood")):
        m.add(S.hoop([(r - .2, -.3), (r + .22, -.2), (r + .22, .2), (r - .2, .3)], n=18), p, at=(0, y, 0), rot=(90, 0, 0))
    m.add(S.tube([(4.5 * math.sin(math.tau * i / 18), 1.75, 4.5 * math.cos(math.tau * i / 18)) for i in range(18)], .42, n=6, closed=True), "rope")
    m.add(brick((2.5, .5, 8.2), .3), "wood2", at=(-1.5, 2.05, 0))       # the seat
    for a in (45, 135, 225, 315):
        t = math.radians(a)
        m.add(S.ball((1, 1.5, 1), n=8, m=5, power=2.4), "band", at=(4.85 * math.sin(t), .85, 4.85 * math.cos(t)))
    m.add(along((3.5, .4, 1.9), (3.7, 2.7, 1.9), (.6, .6), (.9, .9)), "wood2")        # the rest of the rod
    m.add(along((-3.7, .4, -1.9), (-4, 5.4, -1.9), (.7, .7), (.8, .8)), "wood")     # the post for his hat
    m.add(S.ball((1, 1, 1), n=8, m=5), "band", at=(-4, 5.5, -1.9))
    return m


ROD = [2.4, 1.9, 1.7, 1.5, 1.3]


@T.model
def LagoonRod():
    """five pieces, each from 0 along +x: the film sets them one behind the other"""
    m = T.Set("LagoonRod", loose=True, grow=1, least=0)
    w = .34
    for i, L in enumerate(ROD):
        m.add(along((-.05, 0, 0), (L + .05, 0, 0), (w, w), (.8, .8), bevel=.3), "straw" if i % 2 else "wood", part=f"Seg{i + 1}")
        w *= .8
    m.add(along((-.9, 0, 0), (.7, 0, 0), (.52, .52), bevel=.3), "band", part="Seg1")
    m.add(S.lathe([(.3, -.22), (.36, -.14), (.36, .14), (.3, .22)], n=10), "band", at=(1, -.4, 0), rot=(90, 0, 0), part="Seg1")
    return m


@T.model
def LagoonHat():
    m = T.Set("LagoonHat", grow=1.4, least=0)
    m.add(S.lathe([(1.0, .1), (1.95, -.12), (2.05, .02), (1.1, .3), (.98, 1.1), (.7, 1.42), (0, 1.5)], n=12), "straw")
    m.add(S.lathe([(1.1, .22), (1.16, .3), (1.1, .62), (1.02, .66)], n=12), "band")
    return m


@T.model
def LagoonFloat():
    m = T.Set("LagoonFloat", grow=1.4, least=0)
    m.add(S.lathe([(0, -.7), (.5, -.35), (.62, 0)], n=10), "white")
    m.add(S.lathe([(.62, 0), (.5, .35), (.12, .66), (.1, 1.2), (0, 1.2)], n=10), "band")
    return m


@T.model
def LagoonPearl():
    m = T.Set("LagoonPearl", grow=1, least=0)
    m.add(S.ball((1.5, 1.5, 1.5), n=12, m=8), "white", tone=((196, 206, 255), (255, 252, 246)))
    m.add(S.ball((.36, .3, .2), n=6, m=4), "glow", at=(-.36, .4, -.52), part="GlowSpark")
    return m


# ------------------------------------------------------------------------------------------------ who lives here

def ray(pts, widths, t, wide):
    """one lobe of a veil fin through pts; wide = the way its width lies, t = its thickness in the middle"""
    p, rings = [np.array(q, float) for q in pts], []
    for i, q in enumerate(p):
        d = p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]
        n = np.cross(d, np.array(wide, float))
        n /= np.linalg.norm(n)
        w = np.cross(n, d)
        w /= np.linalg.norm(w)
        rings.append([tuple(q + w * widths[i] / 2 * math.cos(a) + n * t / 2 * math.sin(a)) for a in (math.tau * k / 8 for k in range(8))])
    return out(S.loft(rings, 60))


PALE = ((96, 226, 226), (255, 240, 176))


@T.model
def LagoonElder():
    """a round old fish, 17 wide. Body; LookL LookR LidL LidR about (4.7, 2.6, -7.9), a lid is open as built and shut at -90 about x; BrowL BrowR; Whisk1 about
    (2, -2.9, -10), Whisk2 about (8.4, -4, -12.6); the veils: InL InR about (7, -1, -3), OutL OutR about (22, -2, -3); Tail1 about z = 9, Tail2 about z = 21"""
    m = T.Set("LagoonElder", loose=True, grow=1.5, least=0)
    m.add(S.ball((17, 17.4, 21), n=18, m=11, power=2.25), "koi", part="Body")
    for k in range(4):                                                  # rows of blunt scales over his back
        for i in range(-2, 3):
            a, z = math.radians(24 * i + (12 if k % 2 else 0)), -1.6 + 3 * k
            r = 8.35 * math.sqrt(max(.1, 1 - (z / 10.6) ** 2))
            m.add(brick((3, 1, 3.2), .34), "scale", at=(r * math.sin(a), r * math.cos(a) * 1.02, z), rot=(math.degrees(math.asin(min(z / 11.5, .9))), 0, -math.degrees(a)), part="Body")
    m.add(S.hoop([(.75, -.5), (1.5, -.4), (1.5, .4), (.75, .5)], n=12), "lip", at=(0, -2.7, -10.5), rot=(0, 0, 0), part="Body")     # a tiny round mouth
    m.add(S.ball((1.7, 1.7, .6), n=10, m=5), "pupil", at=(0, -2.7, -10.3), part="Body")
    for s in (-1, 1):
        side = "R" if s > 0 else "L"
        m.add(S.ball((3, 2.2, 1.6), n=8, m=5), "lip", at=(s * 5.4, -2, -8), rot=(0, -s * 32, 0), part="Body", tone=((255, 132, 122), (255, 168, 146)))
        e = np.array((s * 4.7, 2.6, -7.9))
        m.add(S.ball((5.4, 5.4, 5.4), n=14, m=9), "white", at=tuple(e), part="Body")
        f = np.array((s * .16, -.02, -1.0))
        m.add(S.ball((3.8, 3.8, 1.5), n=14, m=6), "iris", at=tuple(e + f * 2.3), rot=(0, -s * 9, 0), part="Look" + side)
        m.add(S.ball((2.4, 2.4, 1.1), n=12, m=6), "pupil", at=tuple(e + f * 2.85), rot=(0, -s * 9, 0), part="Look" + side)
        m.add(S.ball((.9, .9, .5), n=8, m=4), "white", at=tuple(e + f * 3.2 + (-.6, .7, 0)), part="Look" + side, tone=((255, 255, 255), (255, 255, 255)))
        dome = [(2.95 * math.cos(t), 2.95 * math.sin(t)) for t in (math.radians(d) for d in (0, 25, 50, 72, 90))]
        m.add(S.lathe([(2.6, 0)] + dome, n=14), "scale", at=tuple(e), part="Lid" + side)
        m.add(S.ball((4.6, 1.5, 1.9), n=10, m=6, power=2.6), "white", at=(s * 4.8, 7.2, -8), rot=(-18, 0, -s * 12), part="Brow" + side)
        m.add(S.tube([(s * 1.5, -3, -9.8), (s * 4, -2.7, -11.6), (s * 6.6, -3.2, -12.4), (s * 8.7, -4, -12.6)], [.55, .5, .42, .36], n=6), "scale", part="Whisk1" + side)
        m.add(S.tube([(s * 8.3, -3.9, -12.6), (s * 10.4, -5.2, -13), (s * 12, -5.6, -13.8), (s * 13, -4.8, -14.6)], [.36, .32, .26, .14], n=6), "scale", part="Whisk2" + side)
        for k in range(5):                                              # the veil at his side, five lobes, each before or behind the next
            q, z = 2 - k, -3 + (.4 if k % 2 else -.4)
            m.add(ray([(s * 6.4, q * .9 - 1, z), (s * 13, q * 2 - 1.6, z), (s * 22.4, q * 3.7 - 2, z)], (2.4, 3.6, 5.6), 1, (0, 1, 0)), "veil", part="In" + side, up=(s, 0, 0), tone=((22, 132, 190), (96, 226, 226)))
            m.add(ray([(s * 21.4, q * 3.55 - 2, z), (s * 27, q * 4.7 - 2.3, z), (s * 32, q * 5.8 - 3, z), (s * (36 - abs(q)), q * 6.7 - 4, z)], (5.5, 7, 7, 2.6), .95, (0, 1, 0)), "veil", part="Out" + side, up=(s, 0, 0), tone=PALE)
        m.add(ray([(s * 2, -7, 0), (s * 3, -11, 2.4), (s * 3.4, -15, 6)], (3, 4, 1.6), .9, (0, 0, 1)), "veil", part="Body", up=(0, -1, 0), tone=PALE)
    for k in range(4):                                                  # the crest
        m.add(ray([(0, 7.4, -2 + 2.4 * k), (.2, 11.6, 1.4 + 3 * k), (0, 15.6 - k, 6 + 3.6 * k)], (3, 4.6, 1.8), 1, (0, 0, 1)), "veil", part="Body", tone=PALE)
    m.add(along((0, 0, 8), (0, .4, 13), (4.4, 7.4), (.6, .9), z=(0, 1, 0), bevel=.3), "koi", part="Tail1")
    for k in range(5):
        q, x = 2 - k, .35 if k % 2 else -.35
        m.add(ray([(x, q * .9 + .3, 11), (x, q * 2.2 + .3, 15.6), (x, q * 3.8, 21.6)], (2.2, 4, 5.8), 1, (0, 1, 0)), "veil", part="Tail1", up=(0, 0, 1), tone=((22, 132, 190), (96, 226, 226)))
        m.add(ray([(x, q * 3.7, 20.6), (x, q * 5.2 - .6, 27), (x, q * 6.4 - 1.6, 32), (x, q * 7.4 - 3, 36.6 - abs(q))], (5.7, 7.4, 6.8, 2.4), .95, (0, 1, 0)), "veil", part="Tail2", up=(0, 0, 1), tone=PALE)
    return m


@T.model
def LagoonFry():
    m = T.Set("LagoonFry", grow=1, least=0)
    m.add(S.ball((1.5, 2, 2.8), n=8, m=6, power=2.3), "fish")
    m.add(brick((1.56, 1.9, .5), .3), "white", at=(0, 0, -.1))
    m.add(brick((.36, 1.5, 1.9), .3, (1, 1.25)), "band", at=(0, .1, 1.5))
    m.add(brick((.34, 1.2, 1.4), .3, (1, .5)), "band", at=(0, .95, .3))
    for s in (-1, 1):
        m.add(S.ball((.4, .8, .8), n=8, m=4), "white", at=(s * .62, .3, -.86), rot=(0, s * -20, 0))
        m.add(S.ball((.3, .46, .46), n=6, m=4), "pupil", at=(s * .78, .3, -.98), rot=(0, s * -20, 0))
    return m


# ------------------------------------------------------------------------------------------------ what water does

@T.model
def LagoonCrown():
    """water thrown up in a ring: 8 across, 7 high"""
    r = np.random.default_rng(8)
    m = T.Set("LagoonCrown", grow=1.3, least=0)
    for i in range(17):
        a = math.tau * (i + r.uniform(-.2, .2)) / 17
        d = np.array((math.sin(a), 0, math.cos(a)))
        h, o = r.uniform(2.6, 6.2), r.uniform(1.4, 3)
        q = [S.bezier((d * 2.6 + (0, -1, 0), d * 2.9 + (0, h * .6, 0), d * (2.8 + o * .5) + (0, h, 0), d * (2.8 + o) + (0, h * .92, 0)), k / 3) for k in range(4)]
        w = r.uniform(.8, 1.25)
        for k in range(3):
            m.add(along(q[k], q[k + 1], (w * (1.15 - .3 * k), w * (.8 - .2 * k)), (.78, .8), z=d, more=.35, bevel=.34), "foamy")
        for k in range(2):
            t = r.uniform(.35, .8)
            m.add(S.ball((t, t * 1.15, t), n=6, m=4), "foamy", at=tuple(q[3] + d * r.uniform(.3, 1.6) + (r.uniform(-.6, .6), r.uniform(-.8, 1.9), r.uniform(-.6, .6))))
    return m


@T.model
def LagoonRing():
    """a ring of bubbles, 10 across, that lies flat"""
    r = np.random.default_rng(3)
    m = T.Set("LagoonRing", grow=1, least=0)
    for i in range(22):
        a = math.tau * i / 22
        w = r.uniform(.9, 2)
        d = 5 + r.uniform(-.5, .5)
        m.add(S.ball((w, w, w), n=8, m=5), "foamy", at=(d * math.sin(a), r.uniform(-.4, .4), d * math.cos(a)))
    return m


@T.model
def LagoonWake():
    """behind something that goes toward -Z: two arms of foam, 26 long"""
    m = T.Set("LagoonWake", grow=1, least=0)
    r = np.random.default_rng(5)
    for s in (-1, 1):
        for k in range(11):
            z = 1.4 + 2.2 * k
            w = (1.5 - .09 * k) * r.uniform(.8, 1.2)
            m.add(brick((w, w * .5, w * r.uniform(1.2, 1.9)), .36), "foamy", at=(s * (2 + .34 * z) + r.uniform(-.3, .3), .06, z), rot=(0, s * 20 + r.uniform(-16, 16), 0))
    for k in range(9):
        w = r.uniform(.8, 1.5)
        m.add(brick((w, w * .4, w * 1.6), .36), "foamy", at=(r.uniform(-1.4, 1.4), .03, 1.5 + 1.9 * k), rot=(0, r.uniform(-30, 30), 0))
    return m


@T.model
def LagoonLip():
    """the edge of the water right before the lens, 60 wide"""
    r = np.random.default_rng(12)
    m = T.Set("LagoonLip", grow=1, least=0)
    for i in range(30):
        x = -29 + 2 * i
        m.add(brick((2.3, .3 + .12 * math.sin(i * .9), .7), .4), "foamy", at=(x, .02 + .1 * math.sin(i * .9), r.uniform(-.06, .06)), rot=(0, 0, 5 * math.cos(i * .9)))
    return m


@T.model
def LagoonBow():
    """a rainbow, 100 across"""
    m = T.Set("LagoonBow", grow=1, least=0)
    for k, (a, b) in enumerate((((250, 92, 110), (255, 128, 136)), ((255, 166, 72), (255, 198, 110)), ((255, 232, 106), (255, 244, 156)), ((108, 226, 150), (160, 246, 184)), ((92, 172, 255), (146, 206, 255)), ((168, 122, 250), (202, 164, 255)))):
        R = 50 - 2.5 * k
        m.add(out(S.hoop([(R - 2.5, -.6), (R, -.6), (R, .6), (R - 2.5, .6)], n=30, spin=-92, span=184)), "white", tone=(a, b), part="Band", up=(1, 0, 0))
    return m


if __name__ == "__main__":
    T.run("Lagoon")
