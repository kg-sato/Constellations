"""hub_sets (2026-12-27): the models that the films in the hub got with the owner's notes of that day, in two packs of setkit (the place of CALL THEM BACK! is tools/art/home_set.py).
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
