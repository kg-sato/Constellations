"""The models of the Starsea Wings' film, "The sleeper in the reef" (docs/SET_FILMS.md "15 Starsea", src/client/Cine/SetsLagoon.luau): a blue bowl under
water whose ground is the night sky, its reefs, an arch of rock, the giant that sleeps there and lifts its fins like wings, small fish, a ring of
bubbles and the water over it all. How to build it: setkit.py. The boat, the island and the old fish, which the film left on 2026-12-28, are in git
(ac225fbd).

The water lies at y = 0; all fish look toward -Z."""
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
P("band", (214, 62, 82), (246, 104, 104), W)
P("white", (222, 238, 250), (255, 255, 255), C)
P("pupil", (16, 20, 58), (26, 32, 82), C)
P("foamy", (206, 246, 248), (255, 255, 255), SEA)
P("fish", (255, 142, 64), (255, 214, 96), W)
P("hide", (18, 38, 110), (58, 112, 214), SEA)                           # the giant
P("hide2", (30, 66, 156), (104, 166, 236), SEA)
P("belly", (108, 156, 206), (226, 246, 250), SEA)
P("pearl", (150, 178, 222), (255, 250, 240), C)
P("fin", (28, 62, 168), (74, 214, 226), SEA)
P("fin2", (42, 40, 150), (130, 120, 246), C)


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
def LagoonWater():
    """the water itself: the film makes it see-through"""
    m = T.Set("LagoonWater", grow=1, least=0)
    m.add(S.lathe([(0, -.4), (156, -.4), (156, 0), (0, 0)], n=36), "tint", part="TintWater")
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
def LagoonArch():
    """an arch of rock, 92 wide inside; its 0 is the middle of the circle, it stands in the x y plane"""
    r = np.random.default_rng(9)
    m = T.Set("LagoonArch", grow=1.3)
    for k in range(-2, 15):
        a = math.radians(15 * k)
        x, y = 53 * math.cos(a), 53 * math.sin(a)
        m.add(brick((15.5, r.uniform(14, 19), r.uniform(15, 20)), .24, (1.1, 1)), "rockw", at=(x, y, r.uniform(-1.5, 1.5)), rot=(0, r.uniform(-8, 8), 15 * k - 90))
        if k % 2:
            m.add(brick((9, 8, 9), .3), "rockw", at=(x * 1.02, y * 1.02, 8 * (1 if k % 4 == 1 else -1)), rot=(r.uniform(-20, 20), 30, 15 * k))
        if 1 <= k <= 11 and k % 2 == 0:                                 # what grows on it hangs down into the opening
            for i in range(3):
                x2, y2 = 45.6 * math.cos(a + .05 * (i - 1)), 45.6 * math.sin(a + .05 * (i - 1))
                m.add(along((x2, y2 + 2, 5 * (i - 1)), (x2 + r.uniform(-1, 1), y2 - r.uniform(5, 11), 5 * (i - 1) + 1), (2, .8), (.4, .6)), "kelp")
    for a, z, w, p in ((30, 7, 9, "coral"), (52, 8, 6.4, "coral3"), (100, 8, 8, "coral2"), (133, 8, 9.4, "coral"), (158, 9, 7, "coral3"), (12, 8, 6.6, "coral2")):
        t = math.radians(a)
        m.add(S.ball((w, w * .8, w), n=10, m=6, power=2.3), p, at=(50 * math.cos(t), 50 * math.sin(t), z))
    return m


# ------------------------------------------------------------------------------------------------ the giant

BACK = [(-36, 9, 5, 0), (-33, 15, 8.5, .5), (-26, 20, 12, 1.5), (-12, 23, 15, 2.5), (6, 21, 15, 2.5), (26, 15, 11, 1.5), (44, 8, 6.5, .5), (56, 4.5, 4, 0)]     # z, half its width, half its height, middle
JAW = [(-35, 8, 4, -4.4), (-31, 14.4, 7.4, -5), (-22, 19, 10, -6), (-8, 20.6, 12, -6.5), (10, 18.4, 12, -6), (30, 11, 8, -4), (46, 5.6, 4.6, -2)]
EYE = (17, 2.6, -25)                                                # the film turns the lids about it; it looks 42 degrees out


def hull(rows, n=16, power=2.7):
    return out(S.loft([[(w * math.copysign(abs(math.cos(a)) ** (2 / power), math.cos(a)), y + h * math.copysign(abs(math.sin(a)) ** (2 / power), math.sin(a)), z)
                        for a in (math.tau * i / n for i in range(n))] for z, w, h, y in rows], 46))


def on(z, deg, more=0.0, power=2.7):
    """a point on its back: deg = 90 on top, 0 at its side"""
    w, h, y = (np.interp(z, [r[0] for r in BACK], [r[i] for r in BACK]) for i in (1, 2, 3))
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return ((w + more) * math.copysign(abs(c) ** (2 / power), c), y + (h + more) * abs(s) ** (2 / power), z)


@T.model
def LagoonGiant():
    """a sleeper as large as a house, 46 wide and 92 long; its nose is at z -36. Its fins stand like wings in the x y plane: In turns about (19, 2, 0),
    Out about the end of In. The lids are domes over the eyes, open as they are here"""
    r = np.random.default_rng(15)
    m = T.Set("LagoonGiant", loose=True, grow=1.5, least=900)
    m.add(hull(BACK), "hide", part="Body")
    m.add(hull(JAW), "belly", part="Body")
    for x in (-10.5, -6.3, -2.1, 2.1, 6.3, 10.5):                        # the folds of its throat
        m.add(along((x * .8, -9.4 + .05 * abs(x), -31.6), (x, -16.6 + .1 * abs(x), -14), (2.5, 2.4), more=3, bevel=.34), "belly", part="Body")
    m.add(brick((13, 4.6, 8), .28, (.8, .8)), "pearl", at=(0, 5.4, -33.4), rot=(14, 0, 0), part="Body")
    for i, z in enumerate((-26, -18.6, -11, -3, 5.4, 14, 23, 32)):       # plates from its brow to its tail
        p = on(z, 90)
        m.add(brick((10.6 - i, 4.4, 7.6), .28, (.72, .8)), "pearl" if i % 2 == 0 else "hide2", at=(0, p[1] + .5, z), rot=(-9 + 3.4 * i, 0, 0), part="Body")
    for s in (-1, 1):
        for i, z in enumerate((-15, -6, 3, 12, 21)):
            for k, deg in enumerate((66, 40)):
                p = on(z + 3 * k, deg)
                m.add(brick((8.4 - .6 * i, 3, 8.6), .3, (.8, .8)), "hide2", at=(s * p[0], p[1], p[2]), rot=(2.4 * i, 0, s * (deg - 90)), part="Body")
        # the eye: a ring of pearl, a dark ball, a disc that shines, a tall pupil; a heavy brow drawn down to the nose
        yaw = -42 * s
        look = S.turn(0, yaw, 0)
        m.add(S.hoop([(6.9, -1.6), (9, -1.2), (9, 1.2), (7, 1.8)], n=16), "pearl", at=tuple(np.array(EYE) * (s, 1, 1) + look @ np.array((0, 0, -1.6))), rot=(0, yaw, 0), part="Body")
        m.add(S.ball((13.6, 13.6, 13.6), n=14, m=9), "pupil", at=(s * EYE[0], EYE[1], EYE[2]), part="Body")
        for size, far, paint, part in (((10.4, 10.8, 3), 5.7, "glow", "GlowEyeR" if s > 0 else "GlowEyeL"), ((3.6, 8.6, 2), 6.8, "pupil", "Body"), ((2.1, 2.3, 1.2), 7.6, "white", "Body")):
            at = np.array(EYE) * (s, 1, 1) + look @ np.array(((2.4 * s if paint == "white" else 0), 2.6 if paint == "white" else 0, -far))
            m.add(S.ball(size, n=12, m=6), paint, at=tuple(at), rot=(0, yaw, 0), part=part)
        dome = [(8.3 * math.cos(a), 8.3 * math.sin(a)) for a in (math.radians(b) for b in (-6, 18, 42, 66, 90))]
        m.add(out(S.lathe([(0, -.9)] + dome[:-1] + [(0, 8.3)], n=14)), "hide2", at=(s * EYE[0], EYE[1], EYE[2]), rot=(0, yaw, 0), part="LidR" if s > 0 else "LidL")
        m.add(brick((19, 5.4, 9), .28, (.86, .8)), "hide2", at=(s * 15.6, 12.2, -26.6), rot=(8, yaw * .8, s * 15), part="Body")
        m.add(brick((13, 3.4, 7), .3, (.86, .8)), "pearl", at=(s * 14.6, 15.2, -27), rot=(8, yaw * .8, s * 15), part="Body")
        # two lobes before its mouth, as a manta has them
        m.add(along((s * 13.4, -1.6, -31), (s * 14.6, -4.4, -39.4), (5, 3.4), (.8, .9), z=(0, 1, 0), more=2, bevel=.3), "hide2", part="Body")
        m.add(along((s * 14.6, -4.4, -39.4), (s * 11.6, -6.8, -45), (4.2, 3), (.6, .8), z=(0, 1, 0), more=1.4, bevel=.3), "pearl", part="Body")
        # the fins: four broad fingers each side, a knee in each, light on the end of every one
        side = "R" if s > 0 else "L"
        for k, (deg, far) in enumerate(((32, 46), (18, 44), (4, 38), (-10, 32), (-25, 24))):
            a, b = math.radians(deg), math.radians(deg + (8 if k == 0 else 3))
            p0 = np.array((s * 17, 7 - 3.6 * k, 1.1 * k))
            p1 = p0 + 30 * np.array((s * math.cos(a), math.sin(a), 0))
            p2 = p1 + far * np.array((s * math.cos(b), math.sin(b), 0))
            m.add(along(p0, p1, (12 if k else 10, 3.6), (1.16, .8), more=3, bevel=.26), "fin2" if k % 2 else "fin", up=(s * math.cos(a), math.sin(a), 0), tone=((22, 44, 134), (44, 118, 208)) if k % 2 == 0 else ((36, 40, 146), (72, 84, 216)), part="In" + side)
            m.add(along(p1, p2, (16 if k else 11, 3), (.56 if k else .4, .6), more=4, bevel=.26), "fin", up=(s * math.cos(b), math.sin(b), 0), tone=((44, 118, 208), (150, 250, 236)) if k % 2 == 0 else ((72, 84, 216), (190, 190, 255)), part="Out" + side)
            for part, p, q in (("GlowIn", p0 + (p1 - p0) * .66, 1.9), ("GlowOut", p1 + (p2 - p1) * .3, 1.7), ("GlowOut", p1 + (p2 - p1) * .66, 1.3)):
                m.add(star(q), "glow", at=(p[0], p[1], p[2] - 2), part=part + side)
        m.add(along((s * 15, 10, -1.6), (s * 43.4, 28.2, -1.6), (5, 5.4), (.8, .8), more=3, bevel=.3), "pearl", part="In" + side)       # the bone at the front of the fin
        m.add(along((s * 43.4, 28.2, -1.6), (s * 74, 55, -1.6), (4.2, 4.6), (.3, .4), more=2, bevel=.3), "pearl", part="Out" + side)
        for k in range(9):                                              # stars on its skin
            z, deg = r.uniform(-28, 8), r.uniform(14, 78)
            p = on(z, deg, .5)
            m.add(star(r.choice([.5, .7, 1])), "glow", at=(s * p[0], p[1], p[2]), part="GlowSkin")
    for p, w, paint in (((8.4, 17.4, -4), 5, "coral"), ((-9, 17, 5), 6, "coral2"), ((5, 17.6, 9), 4, "coral3")):            # so long has it slept
        m.add(S.ball((w, w * .8, w), n=10, m=6, power=2.3), paint, at=p, part="Body")
    for k in range(5):
        a = math.radians(72 * k)
        m.add(along((-6, 16, -7), (-6 + 2.4 * math.sin(a), 22 + (k % 2), -7 + 2.4 * math.cos(a)), (1.7, 1.7), (.6, .6), z=(.3, 0, 1)), "coral3", part="Body")
    for a in (60, 90, 120):                                             # its tail
        t = math.radians(a)
        m.add(along((0, 0, 52), (26 * math.cos(t), 24 * math.sin(t), 74), (11, 3), (.5, .6), z=(1, 0, 0), more=2, bevel=.26), "fin", part="Body")
        m.add(along((0, 0, 52), (20 * math.cos(t), -18 * math.sin(t), 72), (10, 3), (.5, .6), z=(1, 0, 0), more=2, bevel=.26), "fin", part="Body")
    return m


if __name__ == "__main__":
    T.run("Lagoon")
