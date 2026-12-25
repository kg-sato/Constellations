"""hub_ground (owner, 2026-12-25: "make it so that the areas around the cutscenes / detail of the map and quality checking of them is much
higher"): what lies on the hub's lawn. Flush paths of pale stone, small groups of plants beside them, a low balustrade in the style of the
wall behind the pens (hub_pens.PenBack) over the rim behind the pad, and stepped feet for Gate_1's columns.

  blender -b --factory-startup -t 4 -P tools/art/hub_ground.py -- [Model ...] [make] [check] [flicker] [views | lens ...] [before]

make = assets/models/HubProps/<Model>.glb and hub_ground.json (tools/hub_props_swap.py uploads them); check = where Hub.luau puts them: heights,
the free lane, the pens' walks, triangles; flicker = faces of placed models that lie in one plane; views = qa/hub_ground/hub_<lens>.jpg, the
whole hub in the game's light (before = without all this).
Where the plants stand is read from src/server/WorldBuilder/Hub.luau (GREENS), so the picture and the game are one.
Written in the game's axes, in studs, Y 0 = the lawn. The paths' origin is the middle of the launch pad: HubGroundRing = the piece of the ring
road before one pen with the way to its gate, eight of them close the ring; HubGroundRunway = from the ring past the spawn to the pad;
HubGroundCourtW and E = from the ring to the pad and to the stands; HubGroundSleigh = the way to Frostfall's sleigh, which goes when it goes."""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(HERE, "tools", "art"))
import bpy  # noqa: E402
import numpy as np  # noqa: E402

import blockkit  # noqa: E402
import hub_pens as P  # noqa: E402  (the wall's shapes, and the hub with the game's light)
import relight as R  # noqa: E402
import softkit as K  # noqa: E402
from softkit import Model, Solid, lathe, plate  # noqa: E402

OUT, QA = os.path.join(HERE, "assets", "models", "HubProps"), os.path.join(HERE, "qa", "hub_ground")
HUB = os.path.join(HERE, "src", "server", "WorldBuilder", "Hub.luau")
PROPS = os.path.join(K.ROOT, "assets", "models", "HubProps")
SINK = .05                                                          # Hub.luau's prop() puts every model this much lower
RIN, ROUT, EDGE = 61.6, 69.6, .5                                    # the ring road: outside of the gift's corner (59.8), up to the training gates' steps (70.2)
BED, TOP, KERB = .08, .17, .23                                      # joints, stones and the edge over the lawn: never in its plane, no step
HALF = {"HubWingStand": 11, "HubSkyTree": 9, "HubGiftStand": 9.5, "HubFrostSleigh": 5}          # Hub.luau's STAND, TREE, GIFT, FROST
STATIONS = {"HubWingStand": (42, -87), "HubSkyTree": (62.68, -87.67), "HubGiftStand": (-50.28, -85.25), "HubFrostSleigh": (-35.8, -87.8)}     # WorldConfig.Hub

# what lies flat gets the hub's full sun, about 1.3 times its colour: nothing here may come near white
STONE = [((126, 137, 184), (158, 168, 199)), ((132, 143, 188), (166, 175, 204)), ((120, 132, 182), (150, 162, 197)), ((136, 144, 184), (169, 175, 200))]
GROUT, BLUE, GOLD = ((96, 108, 164),) * 2, ((62, 104, 214), (84, 134, 232)), ((196, 146, 40), (222, 176, 62))
MOSS = ((66, 134, 56), (98, 172, 66))
WHITE, YELLOW, PINK, VIOLET = (222, 224, 244), (244, 204, 104), (232, 116, 172), (156, 126, 232)


# ------------------------------------------------------------------------------------------------ paving

def pillow(o, y0, y1, into, soft=80):
    """a flat stone over an outline of (x, z): its side leans in to the top; y1 = one height or one a corner"""
    o = np.array(o, float)
    if K._area(o) > 0:                                              # counter-clockwise seen from above is clockwise in (x, z)
        o = o[::-1]
    n, c = len(o), o.mean(0)
    d = np.linalg.norm(o - c, axis=1)[:, None]
    q = o + (c - o) / d * np.minimum(into, .6 * d)
    y1 = np.broadcast_to(y1, (n,))
    v = [(x, y0, z) for x, z in o] + [(x, y, z) for (x, z), y in zip(q, y1)]
    return Solid(v, [list(range(n))[::-1], [n + i for i in range(n)], *([i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n))], soft)


def strip(m, f, long, wide, seed, every=2.45, across=(3, 2), edge=BLUE, gap=.17):
    """a stretch of path: courses of stones and an edge on both sides. f(s, t) -> (x, z), s along it, t from -wide/2 to wide/2"""
    g = np.random.default_rng(seed)
    h = wide / 2
    n = max(1, round(long / every))
    cut = np.linspace(0, long, n + 1)
    cut[1:-1] += g.uniform(-.2, .2, n - 1)
    line = np.linspace(0, long, max(2, math.ceil(long / 3.2) + 1))
    side = np.linspace(-h, h, 5)[1:-1]
    bed = np.array([f(s, -h) for s in line] + [f(long, t) for t in side] + [f(s, h) for s in line[::-1]] + [f(0, t) for t in side[::-1]])
    u, w = bed - np.roll(bed, 1, 0), np.roll(bed, -1, 0) - bed
    bend = u[:, 0] * w[:, 1] - u[:, 1] * w[:, 0]                    # a point on a straight line would leave a hole in the slab
    m.add(P.slab(bed[np.abs(bend) > 1e-3 * np.linalg.norm(u, axis=1) * np.linalg.norm(w, axis=1)], -.12, BED, .004), "wall", tone=GROUT)
    e = h - EDGE

    def stone(s0, s1, t0, t1, top, tone, c, wild=.05):
        k = gap / 2
        q = np.array([(s0 + k, t0 + k), (s1 - k, t0 + k), (s1 - k, t1 - k), (s0 + k, t1 - k)]) + g.uniform(-wild, wild, (4, 2))
        o = []
        for i in range(4):
            for to in (q[i - 1], q[(i + 1) % 4]):
                o.append(q[i] + (to - q[i]) / np.linalg.norm(to - q[i]) * c * g.uniform(.7, 1.3))
        m.add(pillow([f(*p) for p in o], BED - .05, top + g.uniform(-.012, .012, 8), .13), "wall", tone=tone)

    for i in range(n):
        k = across[i % len(across)]
        w = np.r_[-e, np.linspace(-e, e, k + 1)[1:-1] + g.uniform(-.28, .28, k - 1), e]
        for a, b in zip(w, w[1:]):
            stone(cut[i], cut[i + 1], a, b, TOP, STONE[g.integers(4)], .3)
    n = max(1, round(long / 4.4))
    for side in (-1, 1):
        for i in range(n):
            a, b = sorted((side * e, side * h))
            stone(long * i / n, long * (i + 1) / n, a, b, KERB, edge, .1, .0)
    return cut, e


def flower(m, x, y, z, r, tone, seed, top):
    """five petals and a yellow heart, its face at the height `top`, on a stalk when that is well over y"""
    g = np.random.default_rng(seed)
    spin, tall = g.uniform(0, 6.28), top - y > .3
    o = [(x + q * r * math.cos(a + spin), z + q * r * math.sin(a + spin)) for i in range(5) for a, q in ((i * math.tau / 5, .62), ((i + .5) * math.tau / 5, 1.0))]
    if tall:
        m.add(lathe([(0, 0), (.06, 0), (.045, top - y - .02), (0, top - y - .02)], 3, 80), "leaf", (x, y, z), tone=MOSS)
        m.add(pillow(o, top - .3 * r, top, .32 * r), "bloom", tone=(P.mix(tone, (120, 100, 190), .25), tone))
        m.add(lathe([(.4 * r, 0), (0, .4 * r)], 5, 80), "gold2", (x, top - .02, z), tone=((236, 170, 60), (252, 212, 104)))
    else:
        m.add(pillow(o, top - .1, top, .3 * r), "bloom", tone=(tone, tone))


def moss(m, f, laid, spots, seed, bloom=(WHITE, YELLOW)):
    """green in the nearest joint, hardly over the stones, or over the edge with a few blades and a tiny flower: (s, t, size); laid = what strip() gave back"""
    g = np.random.default_rng(seed)
    cut, e = laid
    for i, (s, t, r) in enumerate(spots):
        joint = abs(t) < e - r
        if joint:
            s = cut[np.abs(cut - s).argmin()]
        a = np.arange(7) * math.tau / 7 + g.uniform(0, .8)
        q = g.uniform(.85, 1.15, 7)
        o = [f(s + (.15 if joint else .72 * r) * k * math.cos(b), t + (1.25 if joint else 1) * r * k * math.sin(b)) for b, k in zip(a, q)]
        m.add(pillow(o, -.1, (.187 if joint else .238) + .003 * (i % 5), .05 if joint else .3 * r + .06), "leaf", tone=(MOSS[0], (80, 150, 60)) if joint else MOSS)
        if r > .42:
            flower(m, *np.insert(f(s + .3 * r, t), 1, .02), .2, bloom[i % len(bloom)], seed + i, .28)
            tuft(m, *f(s - .35 * r, t), .2, seed + i, n=3, wide=2)


def HubGroundRing():
    m = Model("HubGroundRing")
    mid, T = (RIN + ROUT) / 2, math.radians(P.STEP)
    long = mid * T

    def ring(s, t):
        a, r = s / mid - T / 2, mid + t
        return r * math.sin(a), r * math.cos(a)
    laid = strip(m, ring, long, ROUT - RIN, 3, across=(3, 4, 3, 2))
    end = P.RING - P.HALF + .03                                     # a hair under the pen's own floor

    def way(s, t):
        a = math.sqrt(ROUT ** 2 - t * t) + .02
        return t, a + (end - a) * s / 15
    laid2 = strip(m, way, 15, 6.8, 5, across=(2, 3))
    moss(m, ring, laid, [(3.2, -3.72, .5), (4.0, -3.9, .34), (9.1, .55, .36), (15.6, -1.1, .46), (17.0, 3.75, .5), (17.8, 3.95, .3), (22.4, -3.8, .56), (24.4, 1.3, .34), (6.6, 2.1, .32)], 7)
    moss(m, way, laid2, [(3.6, 3.2, .52), (4.5, 3.4, .32), (9.9, -3.25, .46), (7.5, .3, .32), (13.6, 3.2, .44)], 8, (YELLOW, WHITE))
    return m


def HubGroundRunway():
    m = Model("HubGroundRunway")
    long = 40.0

    def f(s, t):                                                    # from the pad's step (its gold lip ends 21.5 before the middle) to the ring
        return t, 21.52 + (math.sqrt(RIN ** 2 - t * t) - .02 - 21.52) * s / long
    laid = strip(m, f, long, 13, 11, every=2.65, across=(5, 4), edge=GOLD)
    moss(m, f, laid, [(5.2, 6.2, .5), (6.1, 6.4, .32), (13.3, -6.2, .46), (21.2, 6.25, .44), (29.0, -6.2, .54), (30.1, -6.4, .32), (36.4, 6.2, .4), (17.2, 1.5, .3), (26.6, -2.2, .3)], 12)
    return m


def court(m, s, seed):
    """the straight way from the pad to the ring on the side s, 7.4 wide"""
    def f(u, t):
        a, b = math.sqrt(18.85 ** 2 - t * t), math.sqrt(RIN ** 2 - t * t) - .02
        return s * (a + (b - a) * u / 42.6), t
    return f, strip(m, f, 42.6, 7.4, seed, across=(3, 2, 3))


def doorstep(m, stand, wide, seed, across=(2, 3)):
    """from the road to the front of a stand, turned as that is"""
    x, z = STATIONS[stand]
    a = math.radians(10) * (1 if x < 0 else -1)
    look, side = np.array((math.sin(a), math.cos(a))), np.array((math.cos(a), -math.sin(a)))
    at = np.array((x, z + 75)) + look * 1.47                        # the front edge of the deck

    def f(s, t):
        p = at + side * t
        return tuple(p + look * (-3.72 - p[1]) / look[1] * s / 6.5)
    return f, strip(m, f, 6.5, wide, seed, every=2.3, across=across)


def HubGroundCourtW():
    m = Model("HubGroundCourtW")
    f, laid = court(m, -1, 21)
    moss(m, f, laid, [(4.1, 3.5, .46), (12.4, -3.55, .5), (13.3, -3.7, .3), (22.4, .6, .32), (30.6, 3.55, .5), (38.8, -3.55, .4)], 22)
    f, laid = doorstep(m, "HubGiftStand", 6.8, 23)
    moss(m, f, laid, [(3.4, 3.2, .44), (1.6, -3.3, .4)], 24)
    a0, a1 = (math.radians(-4 * P.STEP - q) for q in (.03, math.degrees(EDGE / 65.6)))      # the ring ends here: an edge across it
    for i in range(2):
        r0, r1 = RIN + 4 * i + .08, RIN + 4 * i + 3.92
        m.add(pillow([(r * math.sin(a), r * math.cos(a)) for a, r in ((a0, r0), (a1, r0), (a1, r1), (a0, r1))], -.12, KERB, .12), "wall", tone=BLUE)
    return m


def HubGroundCourtE():
    m = Model("HubGroundCourtE")
    f, laid = court(m, 1, 31)
    moss(m, f, laid, [(6.6, -3.55, .5), (7.5, -3.7, .3), (17.4, 3.5, .46), (26.0, -.8, .32), (34.8, 3.55, .52), (40.0, -3.5, .36)], 32)
    f, laid = doorstep(m, "HubWingStand", 7.6, 33, (3, 2))
    moss(m, f, laid, [(2.0, 3.6, .46), (4.6, -3.6, .4)], 34)
    x, z = STATIONS["HubSkyTree"]                                   # the ring runs on to the Sky Tree's front
    a, look = math.radians(4 * P.STEP), np.array((-math.sin(math.radians(10)), math.cos(math.radians(10))))
    front, d, mid = np.array((x, z + 75)) + look * 1.47, np.array((math.cos(a), -math.sin(a))), (RIN + ROUT) / 2

    def tree(s, t):
        p = np.array(((mid + t) * math.sin(a), (mid + t) * math.cos(a))) + d * .02
        return tuple(p + d * ((front - p) @ look / (d @ look)) * s / 2.7)
    strip(m, tree, 2.7, ROUT - RIN, 35, across=(3,))
    return m


def HubGroundSleigh():
    m = Model("HubGroundSleigh")
    f, laid = doorstep(m, "HubFrostSleigh", 6.2, 41)
    moss(m, f, laid, [(2.6, -2.9, .46), (5.2, 3.0, .4)], 42)
    return m


# ------------------------------------------------------------------------------------------------ the balustrade: the arcade behind the pens, as low as a rail

WALL = [((158, 166, 206), (190, 197, 226)), ((166, 173, 210), (198, 204, 230)), ((150, 160, 204), (182, 191, 224))]
CAP = ((178, 186, 218), (200, 207, 230))


def courses(m, g, long, rows):
    """rows of blocks along x: (thickness, y0, y1, length of a block, bevel)"""
    for j, (deep, y0, y1, every, r) in enumerate(rows):
        n = max(1, round(long / every))
        x = np.linspace(-long / 2, long / 2, n + 1)
        x[1:-1] += (every * .25 if j % 2 else 0) + g.uniform(-.2, .2, n - 1)
        for a, b in zip(x, x[1:]):
            m.add(P.cbox((b - a - .03, y1 - y0, deep), r), "wall", ((a + b) / 2, (y0 + y1) / 2, 0), tone=WALL[g.integers(3)] if y1 < 2 else CAP)


def arcade(m, a, b, every=2.24):
    """arches one sees through from a to b: a block for each, by turns a little thinner, so that no two faces share a plane"""
    n = round((b - a) / every)
    w, r, y = (b - a) / n, .68, 1.85
    h = w / 2 + .03
    for i in range(n):
        o = [(-h, 1.2), (-r, 1.2)] + [(r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(math.pi, 0, 6)] + [(r, 1.2), (h, 1.2), (h, 2.8), (-h, 2.8)]
        m.add(plate(o, .95 - .06 * (i % 2), .1, 1, 30), "wall", (a + w * (i + .5), 0, 0), tone=((172, 180, 216), (198, 204, 230)))


def pier(m, x=0.0):
    for w, y0, y1, r, tone in ((3.3, -.12, .62, .16, WALL[0]), (2.75, .5, 3.1, .18, WALL[1]), (3.25, 3.0, 3.5, .15, CAP)):
        m.add(P.cbox((w, y1 - y0, w), r), "wall", (x, (y0 + y1) / 2, 0), tone=tone)


def HubGroundRail():
    """40.4 long, a pier in its middle; its ends stand in the piers the game puts there"""
    m, g = Model("HubGroundRail"), np.random.default_rng(51)
    courses(m, g, 40.4, ((2.75, -.12, .55, 6.7, .14), (2.42, .45, 1.32, 6.7, .13), (1.8, 2.68, 3.16, 6.7, .13)))
    for s in (-1, 1):
        arcade(m, *sorted((s * 1.2, s * 20.2)))
    pier(m)
    return m


def HubGroundRailEnd():
    m, g = Model("HubGroundRailEnd"), np.random.default_rng(52)
    courses(m, g, 9.0, ((2.75, -.12, .55, 4.5, .14), (2.42, .45, 1.32, 4.5, .13), (1.8, 2.68, 3.16, 4.5, .13)))
    arcade(m, -4.5, 4.5)
    return m


def HubGroundPier():
    m = Model("HubGroundPier")
    pier(m)
    return m


# ------------------------------------------------------------------------------------------------ plants

def tuft(m, x, z, k, seed, y=-.1, n=6, wide=1):
    """blades that lean out of one spot, the first the tallest: at most 1.44 k high"""
    g = np.random.default_rng(seed)
    for i in range(n):
        a = i * math.tau / n + g.uniform(-.4, .4)
        h, w, lean = k * g.uniform(.75, 1.15) * (1.25 if i == 0 else 1), .17 * k * wide * g.uniform(.9, 1.2), .0 if i == 0 else g.uniform(.3, .55) * k
        c, s = math.cos(a), math.sin(a)
        v = []
        for u, q in ((0, 1.0), (.5, .85)):
            e = .12 * k + lean * u * .7
            v += [(x + c * e + w * q * math.cos(a + b), y + (h - y) * u, z + s * e + w * q * math.sin(a + b)) for b in (0, -2.1, 2.1)]
        e = .12 * k + lean * 1.25
        f = [[0, 1, 2], [3, 6, 4], [4, 6, 5], [5, 6, 3], *([i, 3 + i, 3 + (i + 1) % 3, (i + 1) % 3] for i in range(3))]
        blade = Solid([*v, (x + c * e, h, z + s * e)], f, 75)
        m.add(blade if K._volume(blade) > 0 else Solid(blade.v, [q[::-1] for q in f], 75), "leaf", tone=((84, 160, 62), (156, 216, 94)) if i % 2 else ((72, 146, 62), (134, 202, 84)))


def bushes(m, seed, spots):
    P.puffs(m, seed, spots, .3, 2.0, k=.3, tilt=5, **P.LEAF)


def pebbles(m, seed, spots):
    g = np.random.default_rng(seed)
    for x, z, e in spots:
        m.add(P.cbox((e, .62 * e, .8 * e), .2 * e), "rock", (x, .2 * e, z), (g.uniform(-6, 6), g.uniform(0, 180), g.uniform(-6, 6)), tone=((132, 138, 178), (182, 188, 216)))


def HubGroundTuft():
    """grass, low flowers and pebbles, about 4 wide"""
    m = Model("HubGroundTuft")
    tuft(m, -.9, .1, 1.05, 61)
    tuft(m, .75, -.55, .8, 62)
    pebbles(m, 63, ((.35, .75, .72), (1.05, .5, .46)))
    for i, (x, z, r, y, c) in enumerate(((-.1, .15, .34, .72, WHITE), (1.5, -.1, .3, .58, YELLOW), (-1.75, .55, .3, .56, WHITE), (.2, -1.15, .28, .5, YELLOW))):
        flower(m, x, -.1, z, r, c, 64 + i, y)
    return m


def HubGroundBush():
    """round bushes with grass and a few flowers at their foot, about 5 wide"""
    m = Model("HubGroundBush")
    bushes(m, 71, ((-.75, .62, -.1, (1.9, 1.6, 1.8)), (.85, .45, .15, (1.5, 1.2, 1.4)), (-.15, .3, .95, (1.1, .85, 1.0)), (-.95, 1.35, -.2, (1.1, .8, 1.05))))
    tuft(m, 1.95, .5, .75, 72, n=5)
    for i, (x, z, r, y, c) in enumerate(((-1.35, 1.25, .34, .62, PINK), (.75, 1.45, .32, .55, VIOLET), (1.35, 1.15, .3, .7, PINK), (-2.0, .55, .28, .5, VIOLET))):
        flower(m, x, -.1, z, r, c, 73 + i, y)
    return m


def HubGroundFoot():
    """two steps round a column's plinth (9.2 wide, turned 45 degrees), plants on the lower one toward +Z"""
    m = Model("HubGroundFoot")

    def eight(flat, slant):                                         # flat = how far its sides on the axes lie, slant = the ones between
        q = slant * math.sqrt(2) - flat
        return [(flat, q), (q, flat), (-q, flat), (-flat, q), (-flat, -q), (-q, -flat), (q, -flat), (flat, -q)]
    m.add(P.slab(eight(7.15, 7.6), -.12, .36, .14), "wall", tone=((138, 148, 194), (166, 175, 206)))
    m.add(P.slab(eight(6.9, 5.75), .2, .68, .13), "wall", tone=((154, 163, 202), (182, 190, 216)))
    for s in (-1, 1):
        def at(u, v, s=s):                                          # u = out along the diagonal, v = across it
            return s * (u + v) / math.sqrt(2), (u - v) / math.sqrt(2)
        rows = [(6.75, -2.1, .62, (1.35, 1.0, 1.35)), (6.8, -.9, .8, (1.5, 1.3, 1.4)), (6.75, .55, .58, (1.2, .9, 1.3)), (6.65, 2.3, .7, (1.45, 1.1, 1.3))]
        bushes(m, 81 + s, [(at(u, v)[0], y, at(u, v)[1], e) for u, v, y, e in rows])
        for i, (u, v, k) in enumerate(((7.9, -1.6, .95), (8.0, 1.5, .8))):
            tuft(m, *at(u, v), k, 84 + 2 * i + s)
        for i, (u, v, y, c) in enumerate(((7.0, 1.4, .95, PINK), (8.1, -.3, .55, WHITE), (7.9, 2.5, .6, VIOLET))):
            x, z = at(u, v)
            flower(m, x, .3 if u < 7.5 else -.1, z, .32, c, 91 + i + s, y)
    pebbles(m, 95, ((4.4, 7.2, .7), (-6.6, 5.5, .6)))
    return m


PATHS = {f.__name__: f for f in (HubGroundRing, HubGroundRunway, HubGroundCourtW, HubGroundCourtE, HubGroundSleigh)}
MADE = {**PATHS, **{f.__name__: f for f in (HubGroundRail, HubGroundRailEnd, HubGroundPier, HubGroundTuft, HubGroundBush, HubGroundFoot)}}


# ------------------------------------------------------------------------------------------------ files

def skin(m):
    """the model as one mesh: corners, triangles, colours 0 to 1, normals; what lies inside another solid is left out"""
    out, n = ([], [], [], []), 0
    for v, t, nor, it in m.tris():
        if not len(t):
            continue
        u = (v[:, 1] - v[:, 1].min()) / max(np.ptp(v[:, 1]), 1e-6)
        foot, head = it["tone"] or (K.PAINT[it["paint"]]["foot"], K.PAINT[it["paint"]]["head"])
        c = (np.array(foot, float) + (np.array(head, float) - foot) * u[:, None]) / 255
        i, w = t.reshape(-1), nor.reshape(-1, 3)
        _, first, inv = np.unique(np.c_[i, np.round(w, 3)], axis=0, return_index=True, return_inverse=True)
        for q, x in zip(out, (v[i[first]], inv.reshape(-1, 3) + n, c[i[first]], w[first])):
            q.append(x)
        n += len(first)
    return [np.concatenate(q) for q in out]


def make(name):
    m = MADE[name]()
    for i, it in enumerate(m.items):                                # closed all round, right side out
        e = {}
        for f in it["s"].f:
            for a, b in zip(f, f[1:] + f[:1]):
                e[a, b] = e.get((a, b), 0) + 1
        assert all(c == 1 and (b, a) in e for (a, b), c in e.items()) and K._volume(it["s"]) > 0, (name, i, it["paint"], "is open or inside out")
    path = name in PATHS
    v, f, c, n = blockkit.split(skin(m), 7.5 if "Rail" in name else 9)
    lawn = K.rbox((400, 1, 400), .1).at((0, -.5, 0))                # it shades what stands on it
    tri = np.array([(q[0], q[i], q[i + 1]) for q in lawn.f for i in range(1, len(q) - 1)])
    shade = R.light([(v, f, c, n), (lawn.v, tri, np.ones_like(lawn.v), np.tile((0., 1., 0.), (len(lawn.v), 1)))], .9 if path else 1.8)[0]
    c, v = np.clip(c * np.maximum(shade, .74 if "Rail" in name else .5), 0, 1), v + (0, SINK, 0)
    turn = np.array((-1, 1, -1))                                    # a .glb looks the other way
    lo, hi = v.min(0), v.max(0)
    mid = (lo + hi) / 2
    j, blob = {"asset": {"version": "2.0", "generator": "hub_ground.py"}, "scene": 0, "scenes": [{"nodes": [0]}], "bufferViews": [], "accessors": []}, bytearray()
    q = {"attributes": {"POSITION": R.put(j, blob, (v - mid) * turn, 5126, "VEC3", 34962), "NORMAL": R.put(j, blob, n * turn, 5126, "VEC3", 34962), "COLOR_0": R.put(j, blob, c, 5126, "VEC3", 34962)},
         "indices": R.put(j, blob, f.reshape(-1, 1), 5125, "SCALAR", 34963), "material": 0}
    j.update(materials=[{"name": "vc", "pbrMetallicRoughness": {"metallicFactor": 0, "roughnessFactor": .8}}], meshes=[{"name": name, "primitives": [q]}],
             nodes=[{"name": name, "mesh": 0, "translation": (mid * turn).tolist()}], buffers=[{"byteLength": len(blob) + -len(blob) % 4}])
    os.makedirs(OUT, exist_ok=True)
    R.write(os.path.join(OUT, name + ".glb"), j, blob)              # marked as lit: relight.py leaves it alone
    assert len(f) < 19900, name

    def r3(q):
        return [round(float(x), 4) for x in q]
    file = os.path.join(OUT, "hub_ground.json")
    data = json.load(open(file, encoding="utf-8")) if os.path.exists(file) else {}
    data[name] = {"objects": [name], "tris": len(f), "tris_per_object": {name: len(f)}, "centres": {name: r3(mid)}, "stud": {name: False}, "size": r3(hi - lo), "bbox_min": r3(lo), "bbox_max": r3(hi), "glow_color": None,
                  "origin": "the middle of the launch pad on the floor" if path else "centre of the footprint on the ground", "uv": "none (vertex colours, light baked in)"}
    with open(file, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(dict(sorted(data.items())), fh, indent=1)
    print("MADE %-17s %5d tris, %4d solids  %s .. %s" % (name, len(f), len(m.items), r3(lo), r3(hi)))


# ------------------------------------------------------------------------------------------------ in the hub

def places():
    """[(model, x, z, turned, size)] in the world, as Hub.luau puts them"""
    out = [("HubGroundRing", 0, -75, P.STEP * (k - 3.5), 1) for k in range(8)]
    out += [(n, 0, -75, 0, 1) for n in PATHS if n != "HubGroundRing"]
    x = [0, 40.8, 82.8, 122.9]                                      # the rim's posts
    for s in (-1, 1):
        out += [("HubGroundRail", s * (a + b) / 2, -109.3, 0, 1) for a, b in zip(x, x[1:])]
        out += [("HubGroundPier", s * a, -109.3, 0, 1) for a in x[1:]] + [("HubGroundPier", s * 122.9, -100.3, 0, 1)]
        out += [("HubGroundRailEnd", s * 122.9, z, 90, 1) for z in (-104.8, -95.8)]
        out.append(("HubGroundFoot", s * 74, -101, 0 if s < 0 else 90, 1))
    out.append(("HubGroundPier", 0, -109.3, 0, 1))
    rows = re.search(r"local GREENS[^=]*= \{(.*?)\n\}", open(HUB, encoding="utf-8").read(), re.S).group(1)
    for n, *q in re.findall(r'\{ "(\w+)", (-?[\d.]+), (-?[\d.]+), (-?[\d.]+), (-?[\d.]+) \}', rows):
        a, r, turned, k = map(float, q)
        a = math.radians(a)
        out.append(("HubGround" + n, r * math.sin(a), -75 + r * math.cos(a), turned, k))
    return out


def corners(name, x, z, turned, k):
    """where a model's corners lie in the world, over the lawn"""
    j, blob = R.read(os.path.join(OUT, name + ".glb"))
    v = (R.get(j, blob, 0) + j["nodes"][0]["translation"]) * (-1, 1, -1) * k
    return v @ K.turn(y=turned).T + (x, -SINK, z)


def check():
    """the rules of docs/HUB_SPATIAL_BLUEPRINT.md and the budget"""
    tris, bad, parts = 0, [], 0
    info = json.load(open(os.path.join(OUT, "hub_ground.json"), encoding="utf-8"))
    for name, x, z, turned, k in places():
        tris, parts = tris + info[name]["tris"], parts + 1
        v = corners(name, x, z, turned, k)
        if name in PATHS:
            if v[:, 1].max() > .3:
                bad.append("%s is %.2f high" % (name, v[:, 1].max()))
            continue
        if ((np.abs(v[:, 0]) < 20) & (v[:, 2] > -101) & (v[:, 2] < -26)).any():
            bad.append("%s at %.0f, %.0f stands in the launch lane" % (name, x, z))
        if name in ("HubGroundTuft", "HubGroundBush"):
            for i in range(8):                                      # the pens' own frames: the way to the pad, the training spot, the pad that sells
                q = (v - (0, 0, -75)) @ K.turn(y=P.STEP * (i - 3.5))
                if ((np.abs(q[:, 0]) < 3) & (q[:, 2] > 0) & (q[:, 2] < 85)).any():
                    bad.append("%s at %.0f, %.0f stands in the walk of pen %d" % (name, x, z, i))
                if (np.hypot(q[:, 0] + 11.75, q[:, 2] - 75.01) < 4).any() or (np.hypot(q[:, 0] + 17.35, q[:, 2] - 75.4) < 2.4).any() or ((np.abs(q[:, 0]) < 18.1) & (q[:, 2] > 84.5) & (q[:, 2] < 121)).any():
                    bad.append("%s at %.0f, %.0f is in the way of pen %d or its training" % (name, x, z, i))
            for s, (a, b) in STATIONS.items():
                q = (v - (a, 0, b)) @ K.turn(y=170 if a > 0 else 190)
                if ((np.abs(q[:, 0]) < HALF[s] + .3) & (q[:, 2] > -9) & (q[:, 2] < 9.5)).any():
                    bad.append("%s at %.0f, %.0f stands before %s" % (name, x, z, s))
    if tris > 60000:
        bad.append("too many triangles")
    print("CHECK %d parts of %d models, %d triangles: %s" % (parts, len(info), tris, "ok" if not bad else "FAULT\n  " + "\n  ".join(bad)))


def stand(before):
    """the hub as it is (hub_pens.hub), its stands and columns, and the ground"""
    P.hub(["PlotFence"] * 8, ["Workshop"] * 8, True, QA)
    h = P.Hub()
    for o in [o for o in bpy.context.scene.objects if o.get("of") == "HubLaunchPad"]:       # hub_pens has it the wrong way round: in the game its step faces the spawn
        bpy.data.objects.remove(o)
    h.put(os.path.join(PROPS, "HubLaunchPad.glb"), P.PAD, 180)
    for n, (x, z) in STATIONS.items():
        h.put(os.path.join(PROPS, n + ".glb"), (x, 1.95, z), 170 if x > 0 else 190)
    for s in (-1, 1):
        h.put(os.path.join(K.ROOT, "assets", "models", "Vox", "RomanColumn.glb"), (s * 74, 2, -101), 45)
        for x, z in ((40.8, -109.3), (82.8, -109.3), (122.9, -109.3), (122.9, -100.3)):
            h.put(os.path.join(PROPS, "RimPost.glb"), (s * x, 1.95, z))
    for n, x, z, turned, k in () if before else places():
        h.put(os.path.join(OUT, n + ".glb"), (x, 2 - SINK, z), turned, k)
    b = Model("rim").add(K.rbox((243.8, 1.25, 2), .02), "marble").objects(uv=False)
    b.location = K.Vector(K.B @ np.array((0, 2.475, -109.3)))
    b.data.materials.clear()
    b.data.materials.append(P.paint_of(b))


WIDE = (1600, 720)
LENS = {"spawn": ((0, 9.5, -21), (0, 4.5, -75), 60, WIDE), "gate": ((21, 9, 26), (12, 3, -30), 60, WIDE), "pad": ((17, 7.5, -50), (-10, 2.5, -88), 60, WIDE),
        "gift": ((-38, 8, -60), (-52, 3, -92), 60, WIDE), "shop": ((36, 8, -60), (54, 3, -92), 60, WIDE), "back": ((0, 9, -56), (0, 4, 10), 60, WIDE),
        "west": ((-14, 8, -88), (-78, 1, -100), 60, WIDE), "close": ((-6, 6, -4), (3, 0, -22), 60, WIDE), "rail": ((30, 7, -94), (46, 2.5, -110), 60, WIDE),
        "above": ((0, 118, 70), (0, 0, -52), 50, (1600, 1100)), "top": ((0, 260, -36), (0, 0, -36.1), 40, (1600, 1100)), "foot": ((-60, 8, -86), (-75, 2, -101), 60, WIDE),
        "bush": ((20, 6.5, -9), (34, 1.5, 1), 50, (1200, 720)), "phone": ((4, 8, -62), (-8, 2, -14), 70, (1688, 780))}


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    if "make" in args:
        for n in [a for a in args if a in MADE] or MADE:
            make(n)
    if "check" in args:
        check()
    lens = [a for a in args if a in LENS] or (list(LENS) if "views" in args else [])
    if lens or "flicker" in args:
        stand("before" in args)
        if "flicker" in args:
            P.MADE = MADE
            P.placed()
        bpy.context.scene.cycles.samples = 24
        for n in lens:
            eye, at, fov, size = LENS[n]
            K.shoot(os.path.join(QA, ("before_" if "before" in args else "hub_") + n + ".jpg"), eye, at, fov * .8, size)


if __name__ == "__main__":
    main()
