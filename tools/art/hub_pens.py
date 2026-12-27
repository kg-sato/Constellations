"""hub_pens: what stands round the pens: looks 2 to 5 of a pen's fence, the gardens between the pens and the wall behind them.

  blender -b --factory-startup -t 4 -P tools/art/hub_pens.py -- [Model ...] [check | fast] [views]
  blender -b --factory-startup -t 4 -P tools/art/hub_pens.py -- hub [lens ...] [looks] [nogates] [bare] [check]

The first makes assets/models/HubSoft/<Model>.glb, .json and .png (softkit: one picture a model, with its light) and says CHECK ... ok or FAULT:
every solid closed, no two faces in one plane, the pets' room, the way in and the neighbours' lawns free. `check` stops there, `fast` bakes a small
picture, `views` takes four pictures of the model. The second puts pens, gardens, walls, training gates and pets where the game puts them, in the
game's light, and takes pictures through LENS: all pens at level 1, or with `looks` every look side by side; its `check` looks for faces that
flicker between the placed models. Pictures: qa/train-art. Into the place: tools/soft_swap.py Props, then tools/build_world.py Hub Plots.

PlotFence2 painted pickets and cloud posts, 3 a stone wall with little columns, 4 marble with gold and wings, 5 a temple's edge with crystals. Parts:
PlotFence, PlotFenceTint (the plot's colour shows through its picture), PlotFenceGlow. For a pen of 44 studs like PlotFence, the game scales
them; origin = the middle of the lawn at its top, the way in at -Z. PenGarden = the wedge between two pens, origin = where their front corners
meet; PenGardenL and R = the outer side of the most western and the most eastern pen, origin = its outer front corner; PenBack = the wall behind
one pen, one step of the ring wide, origin = the middle of the pen's back edge, its last pier (+X) covers the joint with the next piece. Those
four: Y 0 = the floor, +Z outward. Nothing here collides, the invisible walls of WorldBuilder/Plots and Hub do."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402

import hub_portal as P  # noqa: E402  (its darker marble and feathers)
import softkit as K  # noqa: E402
from softkit import Model, Solid, bezier, lathe, loft, plate, rounded, turn, wing  # noqa: E402

OUT, QA = P.OUT, os.path.join(K.ROOT, "qa", "train-art")
PAD, RING, STEP, HALF = np.array((0, 2.0, -75)), 102.66, 24.2, 18.0    # WorldConfig: the launch pad, PenRing, half a pen
TIP, BACK = 86.55, RING + HALF                                      # how far from the pad two pens' front corners and a pen's back edge lie

K.PAINT["wall"] = {**K.PAINT["cloud"], "foot": (178, 184, 216), "head": (202, 207, 230)}
K.PAINT["cap"] = {**K.PAINT["cloud"], "foot": (208, 212, 232), "head": (222, 226, 240)}
K.PAINT["niche"] = {**K.PAINT["cloud"], "foot": (176, 208, 246), "head": (120, 168, 236)}
K.PAINT["glow"] = {**K.PAINT["water"]}
K.PAINT["gem"] = {**K.PAINT["water"], "foot": (70, 120, 240), "head": (176, 240, 255)}
K.PAINT["turf"] = {**K.PAINT["grass"], "foot": (92, 168, 58), "head": (120, 198, 76)}


def mix(a, b, u):
    return tuple(p + (q - p) * u for p, q in zip(a, b))


def cbox(size, r=None, taper=(1, 1)):
    """a box with its edges cut flat, lit as if they were round: 44 triangles, softkit's rbox has 108"""
    h = np.array(size, float) / 2
    r = min(.2 * 2 * h.min() if r is None else r, .8 * h.min())
    v = []
    for ax in range(3):
        for c in range(8):
            s = np.array([1 if c >> k & 1 else -1 for k in range(3)])
            p = s * (h - r)
            p[ax] = s[ax] * h[ax]
            v.append(p)
    f = []
    for ax in range(3):
        a, b = (ax + 1) % 3, (ax + 2) % 3
        for s in (0, 1):
            o = s << ax
            f.append([ax * 8 + (o | i << a | j << b) for i, j in ((0, 0), (1, 0), (1, 1), (0, 1))])
            for t in (0, 1):                                        # the edge between this side and the next one round
                e = o | t << a
                f.append([ax * 8 + e, ax * 8 + (e | 1 << b), a * 8 + (e | 1 << b), a * 8 + e])
    f += [[c, 8 + c, 16 + c] for c in range(8)]
    v = np.array(v)
    for q in f:
        n = np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]])
        if n @ v[q].mean(0) < 0:
            q.reverse()
    s = Solid(v, f, 80)
    if taper != (1, 1):
        u = (s.v[:, 1] + h[1]) / (2 * h[1])
        s.v[:, 0] *= 1 + (taper[0] - 1) * u
        s.v[:, 2] *= 1 + (taper[1] - 1) * u
    return s


def box(size):
    h = np.array(size, float) / 2
    return Solid(np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]) * h, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]], 80)


def slab(pts, y0, y1, r=.15, steps=1, soft=50):
    """a flat body over an outline of (x, z)"""
    return plate([(x, -z) for x, z in pts], y1 - y0, r, steps, soft).at((0, (y0 + y1) / 2, 0), (-90, 0, 0))


def sweep(sec, a0, a1, n, soft=50):
    """a cross-section of (radius, y) carried round the pad from a0 to a1 degrees, written from the middle of a pen's back edge"""
    rings = []
    for i in range(n + 1):
        t = math.radians(a0 + (a1 - a0) * i / n)
        rings.append([(r * math.sin(t), y, r * math.cos(t) - BACK) for r, y in sec])
    s = loft(rings, soft)
    return s if K._volume(s) > 0 else Solid(s.v, [q[::-1] for q in s.f], soft)


def puffs(m, seed, spots, low, high, paint="cloud", foot=((150, 160, 228), (186, 196, 244)), head=((186, 197, 242), (212, 220, 250)), k=.26, tilt=6, yaw=0):
    """cushions: (x, y, z, size or (w, h, d)), y = their middle; tones from the lowest to the highest"""
    g = np.random.default_rng(seed)
    for x, y, z, e in spots:
        size = np.array(e if isinstance(e, tuple) else (e, e, e), float) * g.uniform(.94, 1.07, 3)
        u = min(max((y - low) / max(high - low, 1e-6), 0), 1)
        m.add(cbox(size, k * float(size.min())), paint, (x, y, z), tuple(g.uniform(-tilt, tilt, 3) + (0, yaw, 0)), tone=(mix(foot[0], head[0], u), mix(foot[1], head[1], u)))


LEAF = dict(paint="leaf", foot=((58, 132, 60), (92, 170, 70)), head=((78, 156, 64), (134, 204, 84)))

# ------------------------------------------------------------------------------------------------ the wall behind the pens

BAYS, FACE = 7, 122.6                                               # arches of one piece, and how far from the pad their front stands


def PenBack():
    m = Model("PenBack")
    T, w = STEP / 2 + .01, STEP / BAYS                              # a little into the next piece, or a hair of light would show between them
    at = lambda a, r, y: (r * math.sin(math.radians(a)), y, r * math.cos(math.radians(a)) - BACK)  # noqa: E731
    end = [at(T, r, 0) for r in (121.5, 123.4)]
    arc = [at(STEP / 2 - w * i, 123.4, 0) for i in range(1, BAYS)]
    foot = [(-HALF - .15, -.04), (HALF + .15, -.04), (end[0][0], end[0][2]), (end[1][0], end[1][2])] + [(p[0], p[2]) for p in arc] + [(-end[1][0], end[1][2]), (-end[0][0], end[0][2])]
    m.add(slab(foot, -.4, 1.2, .16), "wall")
    m.add(sweep([(124.0, .6), (125.2, .6), (125.2, 6.4), (124.0, 6.4)], -T, T, BAYS), "wall")
    T += .01
    m.add(sweep([(124.2, -4), (130.4, -4), (130.4, 3.7), (124.2, 3.7)], -T, T, BAYS), "rock")
    T += .01
    m.add(sweep([(124.6, 3.5), (130.75, 3.5), (130.9, 3.75), (130.9, 4.2), (130.6, 4.42), (124.6, 4.42)], -T, T, BAYS, 40), "turf")
    m.add(sweep([(122.3, 6.2), (125.35, 6.2), (125.5, 6.35), (125.5, 6.8), (125.3, 7.0), (122.35, 7.0), (122.15, 6.8), (122.15, 6.35)], -T, T, BAYS, 40), "cap")
    a, spring, wide = 2.05, 3.3, FACE * math.tan(math.radians(w / 2)) + .02
    bow = [(a * math.cos(t), spring + a * math.sin(t)) for t in np.linspace(math.pi, 0, 7)]
    o = [(-wide, .7), (-a, .7)] + bow + [(a, .7), (wide, .7), (wide, 6.3), (-wide, 6.3)]
    ring = [(q * math.cos(t), spring + q * math.sin(t)) for q, ts in ((a + .62, np.linspace(0, math.pi, 7)), (a - .06, np.linspace(math.pi, 0, 7))) for t in ts]
    g = np.random.default_rng(5)
    for i in range(BAYS):
        b = w * (i - (BAYS - 1) / 2)
        m.add(plate(o, 1.9, .2, 1), "wall", at(b, FACE + .95, 0), (0, b, 0))
        m.add(plate(ring, .7, .14, 1), "cap", at(b, FACE + .1, 0), (0, b, 0))
        m.add(cbox((2 * a + .5, 5, .5), .05), "niche", at(b, FACE + 1.35, 3.2), (0, b, 0))
        s = -1 if i % 2 else 1                                      # a cloud rests in every arch
        rows = [(s * .75, 1.75, FACE + 1.0, (1.9, 1.3, 1.5)), (-s * .85, 1.6, FACE + 1.1, (1.5, 1.0, 1.4)), (s * .45, 2.55, FACE + 1.2, (1.2, 1.0, 1.1))]
        n = len(m.items)
        puffs(m, 40 + i, rows, 1.4, 2.7)
        for it in m.items[n:]:
            it["s"] = it["s"].at((0, 0, 0), (0, b, 0)).at((0, 0, -BACK))
    for i in range(1, BAYS + 1):                                    # piers; the last one, taller, covers the end of the next piece too
        b, last = w * (i - BAYS / 2), i == BAYS
        W, H = (3.2, 8.0) if last else (1.5, 6.3)
        for s, y, z, paint in ((cbox((W, H - .9, 2.6), .2), (H + .9) / 2, .75, "wall"), (cbox((W + .5, 1.3, 3.2), .2), 1.32, .75, "wall"), (cbox((W + .5, 1.1, 4.0), .24), H + (.35 if last else .75), 1.1, "cap")):
            m.add(s, paint, at(b, FACE + z, y), (0, b, 0))
    spots = []
    for b, e in ((-10.6, 3.4), (-8.9, 2.6), (-7.3, 3.9), (-5.0, 3.0), (-3.6, 2.4), (-1.6, 3.7), (.5, 2.7), (2.2, 3.5), (4.4, 2.5), (5.9, 4.0), (8.0, 2.9), (9.6, 3.6), (11.2, 2.5)):
        spots.append((*at(b, 127.4 + g.uniform(-.6, .6), 4.2 + e * .42), (e * 1.25, e, e)))                  # a hedge on the bank: its tops look over the wall
    puffs(m, 6, spots, 5, 6.4, **LEAF)
    return m


# ------------------------------------------------------------------------------------------------ the garden between two pens

def side(z):
    """half as wide as the gap between two pens, z studs behind their front corners"""
    return .148 + math.tan(math.radians(STEP / 2)) * z


def blossom(r, seed):
    """a flower head that lies on the lawn: five round petals, higher in its middle"""
    g = np.random.default_rng(seed)
    o = [(q * r * g.uniform(.95, 1.05), math.radians(72 * i + d)) for i in range(5) for d, q in ((0, .58), (16, .92), (36, 1), (56, .92))]
    n = len(o)
    v = [(q * math.cos(t), y, q * math.sin(t)) for y in (0, .36 * r) for q, t in o] + [(0, .62 * r, 0)]
    return Solid(v, [list(range(n)), *([i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)), *([n + i, 2 * n, n + (i + 1) % n] for i in range(n))], 40)


def flowers(m, seed, x0, x1, z0, z1, y, tones, every=1.87, r=1.0):
    """a drift of flowers of one colour"""
    g = np.random.default_rng(seed)
    nz = max(1, round((z1 - z0) / every))
    for j in range(nz):
        z = z0 + (z1 - z0) * (j + .5) / nz
        a, b = x0(z), x1(z)
        nx = max(1, round((b - a) / every))
        for i in range(nx):
            x = a + (b - a) * (i + (.5 if nx == 1 else .28 if j % 2 else .72)) / nx
            e, t, spin = r * g.uniform(.88, 1.1), tones[g.integers(len(tones))], (g.uniform(-7, 7), g.uniform(0, 360), g.uniform(-7, 7))
            q = (x + g.uniform(-.1, .1), y - .1, z + g.uniform(-.1, .1))
            m.add(blossom(e, seed * 99 + j * 9 + i), "bloom", q, spin, tone=(mix(t, (120, 100, 190), .22), t))
            m.add(lathe([(0, .3), (.34, .3), (0, .8)], 5, 60).at(k=e), "gold2", q, spin, tone=((232, 160, 50), (250, 204, 96)))


TIERS = ((.2, 8.2, .8), (7.9, 15.2, 1.45), (14.9, 22.2, 2.15), (21.9, 29.4, 2.95), (29.1, 36.4, 3.8))
DRIFTS = (((238, 196, 96), (244, 210, 126)), ((150, 118, 230), (168, 138, 238)), ((230, 108, 168), (238, 132, 184)))      # the hub's sun makes what lies flat twice as bright


def floor_at(z):
    return float(np.interp(z, [6, 9, 15, 22, 29, 36], [.65, .95, 1.55, 2.3, 3.1, 3.7]))


def beds(m, left, right, walls=(-1, 1)):
    """five beds behind each other, each higher than the one before it and with a kerb of stones along its front, between two low walls that rise with them;
    left(z) and right(z) = where they end, walls = which sides have one"""
    for i, (z0, z1, y) in enumerate(TIERS):
        o = [(left(z0) + .04, z0), (right(z0) - .04, z0), (right(z1) - .04, z1), (left(z1) + .04, z1)]
        m.add(slab(o, -.2 - .01 * i, y, .06), "turf")
        if i:
            a, b = left(z0) + .25, right(z0) - .25
            us, w = along(a, b, 2.6)
            for u in us:
                m.add(cbox((w - .07, y - TIERS[i - 1][2] + .8, 1.0), .17), "cap", (u, (y + TIERS[i - 1][2] - .3) / 2, z0 + .1))
    for s in walls:
        f = right if s > 0 else left
        a, b = np.array((f(1.4), 1.4)), np.array((f(36.4), 36.4))
        o = [(0, -.3), (np.hypot(*(b - a)), -.3), (np.hypot(*(b - a)), 4.0), (0, .87)]
        m.add(plate(o, .5, .1, 1).at((0, 0, -s * .23), (0, -90, 0)), "wall", (a[0], 0, a[1]), (0, math.degrees(math.atan2(*(b - a))), 0))


def hedge(m, seed, x, z0, z1, out=1, n=5):
    """n clouds laid along a line, no two alike, leaves between them; x(z) = its outer side, out = which way that looks"""
    g = np.random.default_rng(seed)
    white, green, step = [], [], (z1 - z0) / n
    for i in range(n):
        c = z0 + step * (i + .5)
        y, e = floor_at(c), 1.55 + .036 * c
        at = lambda q, w: x(q) - out * (w / 2 + .08)  # noqa: E731
        long, f = step * g.uniform(.80, .9), e * g.uniform(.8, .9)
        white.append((at(c, e), y + e * .3, c, (e, e * 1.05, long)))
        q = c + g.uniform(-.14, .14) * step
        white.append((at(q, f) - out * .08 * e, y + e * .92, q, (f, f * .95, long * .52)))
        q = c + (.3 if q < c else -.3) * step
        f = e * g.uniform(.6, .7)
        white.append((at(q, f * 1.15), y + e * .74, q, (f, f, f * 1.25)))
        if i:
            f, q = e * g.uniform(.72, .85), c - step / 2
            green.append((at(q, f) - out * .06, floor_at(q) + e * .5, q, (f, f, f * 1.2)))
    yaw = math.degrees(math.atan2(x(z1) - x(z0), z1 - z0))
    puffs(m, seed, white, .8, 5.2, tilt=4, yaw=yaw)
    puffs(m, seed + 50, green, 1, 5, tilt=4, yaw=yaw, **LEAF)


def tree(m, seed, x, y, z, k=1.0):
    m.add(cbox((1.3 * k, 4.8 * k, 1.3 * k), .2, (.72, .72)), "bark", (x, y + 1.9 * k, z), (0, 20, 0))
    rows = [(0, 5.2, 0, (5.2, 3.0, 4.8)), (-2.0, 4.3, -1.1, (3.0, 2.4, 2.8)), (2.1, 4.6, -.6, (3.0, 2.6, 3.0)), (.3, 4.4, 2.2, (3.6, 2.4, 2.6)), (.3, 7.0, .2, (3.5, 2.4, 3.3))]
    puffs(m, seed, [(x + a * k, y + b * k, z + c * k, tuple(np.array(e) * k)) for a, b, c, e in rows], y + 4 * k, y + 7.4 * k, k=.22, **LEAF)


def gatepost(m, x, z):
    """the stone post where two pens meet, a clipped bush on it"""
    for size, y, paint in (((2.4, .8, 2.4), .3, "wall"), ((1.8, 2.2, 1.8), 1.6, "wall"), ((2.4, .6, 2.4), 2.85, "cap")):
        m.add(cbox(size, .17), paint, (x, y, z))
    puffs(m, 4, [(x, 3.95, z, (2.0, 2.0, 2.0))], 3, 5, tilt=0, k=.3, **LEAF)


def PenGarden():
    m = Model("PenGarden")
    beds(m, lambda z: -side(z), side)
    puffs(m, 3, [(0, 1.05, 4.4, (1.8, 1.8, 2.0)), (.2, 1.9, 4.5, (1.1, 1.0, 1.2)), (0, 1.2, 6.6, (2.7, 2.0, 2.1)), (-.4, 2.1, 6.6, (1.6, 1.3, 1.5))], .4, 3, tilt=3)
    puffs(m, 13, [(0, .9, 2.65, (1.0, 1.4, 1.3))], .4, 3, tilt=2, **LEAF)
    hedge(m, 5, side, 7.7, 36.0)
    hedge(m, 9, lambda z: -side(z), 7.7, 36.0, -1)
    room = lambda z: side(z) - 1.55 - .036 * z  # noqa: E731
    for i, tones in enumerate(DRIFTS):
        z0, z1, y = TIERS[i + 1]
        flowers(m, 10 + i, lambda z: -room(z), room, z0 + .75, z1 - .2, y, tones)
    tree(m, 8, 0, 3.0, 26.0)
    puffs(m, 9, [(-3.4, 4.7, 33.4, (3.0, 2.8, 2.8)), (.2, 4.8, 33.9, (3.4, 2.6, 2.4)), (3.5, 4.6, 33.4, (2.8, 2.5, 2.7)), (-1.6, 4.3, 31.6, 1.9), (1.8, 4.3, 31.5, 2.1)], 4, 5.6, **LEAF)
    gatepost(m, 0, -1.3)
    return m


def end_garden(name, s):
    """the outer side of an end pen: half a garden, and the tower in which the wall behind the pens ends; the pen lies on the side s of it"""
    m = Model(name)
    outer, inner = (lambda z: 0), (lambda z: s * side(z))
    beds(m, *((outer, inner) if s > 0 else (inner, outer)), (s,))
    for i in range(6):                                              # the plaza sees its outside: steps of wall between little pillars
        z0, z1 = 1.1 + 5.85 * i, 6.95 + 5.85 * i
        y, c = floor_at(z1) + .35, (z0 + z1) / 2
        for size, x, h, z, paint in (((.7, y + .3, z1 - z0), .2, y / 2 - .15, c, "wall"), ((1.1, .4, z1 - z0 + .1), .2, y + .12, c, "cap"),
                                     ((1.15, y + .75, 1.25), .26, y / 2 + .05, z0, "wall"), ((1.5, .45, 1.6), .42, y + .55, z0, "cap")):
            m.add(cbox(size, min(.16, .3 * min(size))), paint, (-s * x, h, z))
    puffs(m, 3, [(s * .35, 1.15, 4.5, (1.3, 1.8, 2.0)), (s * .62, 1.3, 6.7, (1.7, 2.0, 2.1)), (s * .55, 2.2, 6.4, (1.2, 1.2, 1.4))], .4, 3, tilt=3)
    hedge(m, 5, lambda z: s * side(z), 7.7, 36.0, s)
    hedge(m, 12, lambda z: s * .3, 13.4, 35.0, -s, 4)
    room = lambda z: (1.75 + .036 * z, side(z) - 1.55 - .036 * z)  # noqa: E731
    for i, tones in enumerate(DRIFTS[1:]):
        z0, z1, y = TIERS[i + 2]
        flowers(m, 14 + i, lambda z: min(s * room(z)[0], s * room(z)[1]), lambda z: max(s * room(z)[0], s * room(z)[1]), z0 + .75, z1 - .2, y, tones)
    tree(m, 8, s * 2.95, 3.0, 27.0, .8)
    puffs(m, 9, [(s * 3.2, 4.7, 33.6, (2.6, 2.8, 2.8)), (s * 5.4, 4.6, 33.4, (2.4, 2.4, 2.6)), (s * 3.6, 4.3, 31.4, 1.9)], 4, 5.6, **LEAF)
    gatepost(m, s * .9, -1.3)
    z = 123.75 - TIP                                                # the last pier of the wall stands inside of the tower
    for w, h, y, paint in ((4.8, 1.7, -.3, "wall"), (4.2, 8.0, 1.0, "wall"), (5.0, 1.1, 8.8, "cap"), (3.6, .7, 9.8, "cap")):
        m.add(cbox((w, h, w), .24), paint, (0, y + h / 2, z))
    puffs(m, 21, [(0, 11.2, z, (2.8, 1.9, 2.6)), (1, 10.9, z - .25, (1.6, 1.3, 1.7)), (-1.05, 10.85, z + .25, (1.5, 1.2, 1.8))], 10.4, 12, tilt=4)
    return m


def PenGardenL():
    return end_garden("PenGardenL", 1)


def PenGardenR():
    return end_garden("PenGardenR", -1)


# ------------------------------------------------------------------------------------------------ the pens' fences, built for 44 studs as PlotFence is

LINE, GATE = 21.0, 6.3                                              # the fence's middle line, and how far from the pen's middle the way in is free


def put(m, k, s, paint, at=(0, 0, 0), rot=(0, 0, 0), tone=None):
    """a solid at u along side k (0 = back, 1 = right, 2 = front, 3 = left), y, and v outward of the fence's line"""
    m.add(s.at((at[0], at[1], LINE + at[2]), rot), paint, rot=(0, 90 * k, 0), part={"tint": "Tint", "tintpale": "Tint", "glow": "Glow"}.get(paint, ""), tone=tone)


def stack(m, k, u, v, rows):
    """blocks on top of each other: (width, height, y of its foot, paint, tone)"""
    for w, h, y, paint, *tone in rows:
        put(m, k, cbox((w, h, w), min(.2, .3 * h, .2 * w)), paint, (u, y + h / 2, v), tone=tone[0] if tone else None)


def runs(corner, gate):
    """(side, from, to) of the five stretches between the corners and the gate"""
    a = LINE - corner
    return (0, -a, a), (1, -a, a), (3, -a, a), (2, -a, -gate), (2, gate, a)


def along(a, b, every):
    """evenly spread middles between a and b, and how far apart they are"""
    n = max(1, round((b - a) / every))
    return [a + (b - a) * (i + .5) / n for i in range(n)], (b - a) / n


def bar(m, k, a, b, y, h, deep, paint, more=.5, v=0):
    """a long piece from a to b, `more` longer so that it ends in the posts; half its depth stays under a post's face less its cut edge, or its end shows"""
    put(m, k, cbox((b - a + more, h, deep), min(.15, .3 * h)), paint, ((a + b) / 2, y + h / 2, v))


def column(m, k, u, y, v, r, h, paint="cap", head="cap"):
    """a round shaft that narrows upward, on a square foot and under a square head; y = the top of what it stands on: a foot half sunk in it bakes dark"""
    put(m, k, lathe([(0, .1), (r, .1), (r * .82, h - .1), (0, h - .1)], 8, 60, 22.5), paint, (u, y, v))
    put(m, k, box((r * 2.7, .3, r * 2.7)), paint, (u, y + .13, v))
    put(m, k, (box if r < .5 else cbox)((r * 2.7, .34, r * 2.7)), head, (u, y + h - .14, v))


def feathers(m, k, u, y, v, s, H, lean=4.0, n=(5, 3), great=("tint",)):
    """a wing on side k: its joint at (u, y, v), spread to u's side s"""
    p = [bezier(((.045, -.10), (-.03, .22), (.02, .56), (.20, .585), (.50, .66)), t) for t in np.linspace(0, 1, 6)]
    d = [np.array((-(b - a)[1], (b - a)[0])) / np.linalg.norm(b - a) * w * .55 for a, b, w in zip([p[0]] + p[:-1], p[1:] + [p[-1]], (.09, .18, .21, .20, .15, .07))]
    arm = plate([tuple((a - b) * H) for a, b in zip(p, d)] + [tuple((a + b) * H) for a, b in zip(p[::-1], d[::-1])], .25 * H, .05 * H, 1).at(rot=(0, 0, -lean))
    for q, paint in wing(H, great, "down", None, n, wide=1.14, tilt=7, lean=lean, edge=.035, fine=2, thick=(.12, .19, 0)) + [(arm, "down")]:
        put(m, k, q if s > 0 else q.mirror(), paint, (u, y, v))


def cloudhead(m, k, u, v, y, e, seed):
    """a little cloud on a post"""
    n = len(m.items)
    puffs(m, seed, [(0, y, 0, (e, e * .72, e * .94)), (-e * .4, y - e * .12, .05 * e, (e * .62, e * .52, e * .7)), (e * .4, y - e * .1, -.05 * e, (e * .6, e * .55, e * .66)), (e * .06, y + e * .4, 0, (e * .62, e * .52, e * .6))], y - .3 * e, y + .5 * e, tilt=4)
    for it in m.items[n:]:
        it["s"] = it["s"].at((u, 0, LINE + v)).at(rot=(0, 90 * k, 0))


def crystals(m, k, u, y, v, e, seed):
    """a great cut stone and three small ones round its foot that glow"""
    g = np.random.default_rng(seed)
    cut = lambda r, h: lathe([(0, 0), (r * .72, 0), (r, h * .12 + .2), (r * .92, h * .62), (0, h)], 6, 12, 30)  # noqa: E731
    put(m, k, cut(.64 * e, 2.7 * e), "gem", (u, y - .15, v), (g.uniform(-4, 4), g.uniform(0, 60), g.uniform(-4, 4)))
    for i in range(3):
        t = math.tau * (i / 3 + g.uniform(-.06, .06)) + seed
        put(m, k, cut(.3 * e, 1.4 * e * g.uniform(.8, 1.15)), "glow", (u + .66 * e * math.cos(t), y - .12, v + .66 * e * math.sin(t)), (-22 * math.sin(t), 0, 22 * math.cos(t)))


def PlotFence2():
    """boards in the plot's colour between posts that carry clouds"""
    m = Model("PlotFence2")
    for k, a, b in runs(1.1, GATE + 1.6):
        h = 2.5 if k == 2 else 3.1
        bar(m, k, a, b, -.1, .5, 1.3, "wall")
        for y in (.75, h - .95):
            bar(m, k, a, b, y, .42, .4, "cap", .4, -.42)
        us, w = along(a + (1.15 if a < -10 else .45), b - (1.15 if b > 10 else .45), 2.0)
        for i, u in enumerate(us):
            q, t = w / 2 - .1, .52 * w / 2
            o = [(-q, .25), (q, .25), (q, h - .55), (t, h), (-t, h), (-q, h - .55)]
            put(m, k, plate(o, .55, .11, 1), "tint", (u, 0, .02), tone=((206,) * 3, (236,) * 3) if i % 2 else None)
    for k in range(4):
        stack(m, k, -20.4, -.6, ((2.95, .8, -.05, "wall"), (1.6, 3.7, .6, "cap")))
        cloudhead(m, k, -20.1, -.9, 5.1, 2.7, 20 + k)
    for s in (1, -1):
        stack(m, 2, s * (GATE + 1.3), 0, ((1.9, .8, -.05, "wall"), (1.4, 3.3, .6, "cap")))
        cloudhead(m, 2, s * (GATE + 1.7), 0, 4.6, 2.4, 30 + s)
    for k in (0, 1, 3):
        for u in (-10.5, 0, 10.5):
            stack(m, k, u, 0, ((2.0, .7, -.05, "wall"), (1.2, 2.9, .5, "cap")))
            cloudhead(m, k, u, 0, 3.95, 1.9, 90 + 7 * k + round(u))
    return m


def PlotFence3():
    """a low stone wall, little columns on it, towers with roofs in the plot's colour"""
    m = Model("PlotFence3")
    g = np.random.default_rng(3)
    stones = [((134, 142, 180), (160, 168, 202)), ((150, 156, 192), (176, 183, 212)), ((142, 146, 178), (170, 174, 200))]
    for k, a, b in runs(1.6, GATE + 2.0):
        top, h = (.8, 1.25) if k == 2 else (1.25, 1.7)
        us, w = along(a - .2, b + .2, 3.0)
        for u in us:
            put(m, k, cbox((w - .08, top + .1, 1.24 + g.uniform(-.05, .05)), .16), "wall", (u, top / 2 - .05, 0), tone=stones[g.integers(3)])
        bar(m, k, a, b, top - .03, .36, 1.5, "cap")
        for u in along(a, b, 2.25)[0]:
            column(m, k, u, top + .33, 0, .42, h - .08)
        bar(m, k, a, b, top + h + .1, .55, 1.18, "tint")
    roof = lambda w, h: cbox((w, h, w), .12, (.16, .16))  # noqa: E731
    for k in range(4):
        stack(m, k, -20.45, -.55, [(w, h, y, "wall", stones[(i + k) % 3]) for i, (w, h, y) in enumerate(((3.05, 1.75, -.05), (2.7, 1.2, 1.65), (2.7, 1.1, 2.8), (2.7, 1.1, 3.85)))] + [(3.2, .45, 4.9, "cap")])
        put(m, k, roof(3.0, 2.3), "tint", (-20.45, 6.4, -.55))
        put(m, k, cbox((.7, .7, .7), .16), "gold", (-20.45, 7.6, -.55), (0, 45, 0))
    for s in (1, -1):
        u = s * (GATE + 1.15)
        stack(m, 2, u, 0, [(w, h, y, "wall", stones[(i + s) % 3]) for i, (w, h, y) in enumerate(((2.3, 1.25, -.05), (2.0, 1.15, 1.1), (2.0, 1.1, 2.15)))] + [(2.4, .4, 3.2, "cap"), (1.2, 1.2, 3.5, "glow")])
        put(m, 2, roof(2.2, 1.4), "tint", (u, 5.3, 0))
    return m


def PlotFence4():
    """marble and gold: a balustrade before a band in the plot's colour, winged pillars at the way in, golden cones on the corners, a winged shield behind"""
    m = Model("PlotFence4")
    vase = lathe([(0, 0), (.36, 0), (.19, .32), (.38, .78), (.16, 1.24), (.33, 1.5), (0, 1.5)], 4, 30, 45)
    cone = lathe([(0, 0), (.5, 0), (.62, .22), (.5, .42), (1.02, .95), (1.08, 1.5), (.72, 2.3), (0, 3.0)], 8, 30, 22.5)
    for k, a, b in runs(1.5, GATE + 1.9):
        h = 1.15 if k == 2 else 1.7
        bar(m, k, a, b, -.1, .6, 1.55, "cap")
        bar(m, k, a, b, .4, h + .2, .3, "tint")
        for u in along(a + .2, b - .2, 1.85 if k == 2 else 2.4)[0]:
            put(m, k, vase.at(k=(1.4, (h + .15) / 1.5, 1.4)), "cap", (u, .42, 0))
        bar(m, k, a, b, .45 + h, .3, 1.3, "cap")
        bar(m, k, a, b, .7 + h, .42, 1.12, "gold")
    for k in (0, 1, 3):                                             # pillars between the corners
        for u in (-7, 7):
            stack(m, k, u, 0, ((2.1, .9, -.08, "cap"), (1.65, 2.4, .7, "cap"), (2.15, .45, 3.0, "gold")))
            put(m, k, cone.at(k=.62), "gold2", (u, 3.35, 0))
    for k in range(4):                                              # corners
        stack(m, k, -20.45, -.55, ((3.15, 1.1, -.07, "cap"), (2.8, 3.2, .9, "cap"), (3.15, .5, 4.0, "gold"), (2.3, .5, 4.4, "cap")))
        put(m, k, cone.at(k=1.12), "gold2", (-20.45, 4.8, -.55))
    for s in (1, -1):                                               # the way in
        u = s * (GATE + 1.15)
        stack(m, 2, u, 0, ((2.4, 1.0, -.07, "cap"), (1.8, 3.4, .8, "cap"), (2.5, .5, 4.1, "gold")))
        feathers(m, 2, u, 4.9, 0, s, 4.8)
    put(m, 0, cbox((4.6, 4.5, 1.3), .25), "cap", (0, 2.2, 0))       # the shield behind the pets
    o = [(-1.8, 2.8), (1.8, 2.8), (1.85, .5), (0, -1.9), (-1.85, .5)]
    put(m, 0, plate(rounded(o, .3, 1), 1.0, .2, 1), "gold", (0, 6.1, 0))
    put(m, 0, plate(rounded([(x * .74, y * .74 + .1) for x, y in o], .2, 1), 1.5, .16, 1), "tint", (0, 6.1, 0))
    for s in (1, -1):
        feathers(m, 0, s * 1.3, 5.6, 0, s, 5.0, 0)
    return m


def PlotFence5():
    """a temple's edge: columns before a wall in the plot's colour and under its roof behind the pets, lower and lower to the front, great crystals"""
    m = Model("PlotFence5")
    for k, a, b in runs(1.5, GATE + 1.9):
        bar(m, k, a, b, -.1, .55, 1.6, "wall")
        if k == 0:
            continue
        h = 1.3 if k == 2 else 1.5
        bar(m, k, a, b, .35, h, 1.0, "cap")
        bar(m, k, a, b, .35 + h * .3, .62, 1.18, "tint", .4)
        bar(m, k, a, b, .3 + h, .36, 1.28, "gold")
        if k == 2:
            u = (a + b) / 2
            stack(m, k, u, 0, ((1.6, .5, .6 + h, "cap"),))
            crystals(m, k, u, 1.1 + h, 0, .8, 5 + int(a > 0))
    for k, s in ((1, 1), (3, -1)):                                  # the sides: columns that climb toward the temple
        for i, (u, h) in enumerate(((13.4, 4.6), (7.0, 3.6), (.6, 2.6))):
            stack(m, k, -s * u, 0, ((1.95, 2.4, -.06, "cap"),))
            column(m, k, -s * u, 2.34, 0, .66, h, head="gold")
            crystals(m, k, -s * u, 2.44 + h, 0, .55, 20 + i + k)
        for i, u in enumerate((6.2, 12.8)):
            crystals(m, k, s * u, 1.95, 0, .7, 30 + k + i)
    bar(m, 0, -19, 19, .4, 5.8, .5, "tintpale", v=.6)              # the temple
    for u in (-14.6, -8.8, -3.0, 3.0, 8.8, 14.6):
        column(m, 0, u, .45, -.2, .82, 5.55, head="gold")
    bar(m, 0, -19, 19, 5.95, .95, 2.1, "cap")
    bar(m, 0, -19, 19, 6.75, .42, 2.6, "gold")
    put(m, 0, cbox((38.8, 1.7, 2.4), .14, (.985, .2)), "tint", (0, 7.95, 0))
    o = [(-7.2, 0), (7.2, 0), (0, 4.5)]
    put(m, 0, plate(rounded(o, .3, 1), 2.6, .16, 1), "gold", (0, 7.0, 0))
    put(m, 0, plate(rounded([(x * .8, y * .8 + .36) for x, y in o], .2, 1), 2.9, .12, 1), "tintpale", (0, 7.0, 0))
    for s in (1, -1):
        feathers(m, 0, s * .5, 11.1, 0, s, 3.6, 2, (4, 2), ("gold2",))
    crystals(m, 0, 0, 11.0, 0, 1.15, 50)
    for k in range(4):                                              # corners
        H = 6.4 if k < 2 else 4.2
        stack(m, k, -20.45, -.55, ((3.15, 1.2, -.05, "wall"), (2.8, H - .9, 1.0, "cap"), (2.95, .8, H - 1.1, "tint"), (3.15, .5, H, "gold"), (2.4, .5, H + .4, "cap")))
        crystals(m, k, -20.45, H + .9, -.55, 1.3 if k < 2 else 1.55, 60 + k)
    for s in (1, -1):                                               # the way in
        u = s * (GATE + 1.15)
        stack(m, 2, u, 0, ((2.5, 1.0, -.07, "wall"),))
        column(m, 2, u, .93, 0, .86, 4.27, head="gold")
        crystals(m, 2, u, 5.3, 0, 1.2, 70 + s)
    return m


# ------------------------------------------------------------------------------------------------ the whole hub in one picture

ACCENT = [(255, 95, 95), (255, 165, 60), (255, 215, 60), (120, 220, 90), (70, 190, 255), (125, 125, 255), (200, 110, 255), (255, 120, 200)]     # Plots.luau
PETS = ("CloudPuppy", "AuroraStag", "BalloonPiglet", "BlazePanda", "CoralFlamingo", "CosmicLion", "CloudSlime", "AstroCat", "CloverLadybug", "AshVulture")


AIR, SHINE = (.64, .79, .90), 11.8                                  # the hub's light, measured in a film of 2026-12-23: a little blue and dim on what stands upright, twice as bright on what lies flat


def lit(nt, out):
    """a colour under that light: the same from every side, and the sun on top"""
    b, x = nt.nodes["Principled BSDF"], nt.nodes.new("ShaderNodeMix")
    x.data_type, x.blend_type = "RGBA", "MULTIPLY"
    x.inputs[0].default_value, x.inputs[7].default_value = 1, (*AIR, 1)
    nt.links.new(out, x.inputs[6])
    nt.links.new(x.outputs[2], b.inputs["Emission Color"])
    nt.links.new(out, b.inputs["Base Color"])
    b.inputs["Emission Strength"].default_value = 1
    return b


def paint_of(ob, png=None, tint=None, glow=None):
    """the material a placed part shows: its picture (over the plot's colour), its vertex colours, or its own light"""
    m = bpy.data.materials.new("hub")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = .7, .15
    if png:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(png, check_existing=True)
        out = t.outputs[0]
        if tint:
            x = nt.nodes.new("ShaderNodeMix")
            x.data_type = "RGBA"
            x.inputs[6].default_value = (*[(q / 255) ** 2.2 for q in tint], 1)
            nt.links.new(t.outputs[1], x.inputs[0])
            nt.links.new(t.outputs[0], x.inputs[7])
            out = x.outputs[2]
    else:
        t = nt.nodes.new("ShaderNodeVertexColor")
        t.layer_name = ob.data.color_attributes[0].name if ob.data.color_attributes else ""
        x = nt.nodes.new("ShaderNodeMix")
        x.data_type, x.blend_type = "RGBA", "MULTIPLY"
        x.inputs[0].default_value = 1
        x.inputs[7].default_value = (*[(q / 255) ** 2.2 for q in tint or (255, 255, 255)], 1)
        g = nt.nodes.new("ShaderNodeGamma")                         # the props' files hold their colours as the screen shows them
        g.inputs[1].default_value = 2.2
        nt.links.new(t.outputs[0], g.inputs[0])
        nt.links.new(g.outputs[0], x.inputs[6])
        out = x.outputs[2]
        if not ob.data.color_attributes:
            x.inputs[6].default_value = (1, 1, 1, 1)
            nt.links.remove(x.inputs[6].links[0])
    lit(nt, out)
    if glow:
        nt.links.remove(b.inputs["Emission Color"].links[0])
        b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*[(q / 142) ** 2.2 for q in glow], 1), 1.4
    return m


class Hub:
    """models put where the game puts them"""

    def __init__(self):
        self.kept = {}

    def load(self, path):
        if path not in self.kept:
            bpy.ops.import_scene.gltf(filepath=path)
            obs = [o for o in bpy.context.selected_objects if o.type == "MESH"]
            for o in obs:
                o.data.transform(o.matrix_world)
                o.matrix_world = K.Matrix()
                o.hide_render = True
            self.kept[path] = obs
        return self.kept[path]

    def put(self, path, pos, yaw=0.0, k=1.0, tint=None, png=None, glow=(80, 126, 142), skip=()):
        R = K.B @ turn(y=yaw) @ K.B.T
        M = K.Matrix(np.block([[R * k, (K.B @ np.array(pos, float))[:, None]], [np.zeros((1, 3)), np.ones((1, 1))]]).tolist())
        for o in self.load(path):
            n = o.name.split(".")[0]
            if any(n.endswith(q) for q in skip):
                continue
            c = o.copy()
            c.data = o.data.copy()
            c["of"] = os.path.basename(path)[:-4]
            c.matrix_world, c.hide_render = M, False
            bpy.context.scene.collection.objects.link(c)
            pic = os.path.join(OUT, n.replace("Film", "") + ".png") if n.endswith("Swirl") else png
            c.data.materials.clear()
            c.data.materials.append(paint_of(c, None if n.endswith("Glow") else pic, tint if n.endswith("Tint") else None, glow if n.endswith("Glow") else None))


def out(a, r, y=2.0):
    a = math.radians(a)
    return PAD + (r * math.sin(a), y - 2, r * math.cos(a))


def ground(name, size, pos, yaw, one, two, cell):
    """a lawn in two greens"""
    ob = Model(name).add(K.rbox(size, .02), "grass").objects(uv=False)
    ob.matrix_world = K.Matrix(np.block([[K.B @ turn(y=yaw) @ K.B.T, (K.B @ np.array(pos, float))[:, None]], [np.zeros((1, 3)), np.ones((1, 1))]]).tolist())
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    c, g = nt.nodes.new("ShaderNodeTexChecker"), nt.nodes.new("ShaderNodeTexCoord")
    c.inputs["Scale"].default_value = 1 / cell
    c.inputs["Color1"].default_value, c.inputs["Color2"].default_value = [(*[(q / 255) ** 2.2 for q in p], 1) for p in (one, two)]
    nt.links.new(g.outputs["Object"], c.inputs["Vector"])
    lit(nt, c.outputs[0]).inputs["Roughness"].default_value = .8
    ob.data.materials.clear()
    ob.data.materials.append(m)


def hub(fences, gates, gardens=True, folder=None):
    """eight pens with the looks in `fences` and `gates` (west to east), all gardens and walls, from the pad, from above and from a phone"""
    K.scene()
    h, props = Hub(), os.path.join(K.ROOT, "assets", "models")
    hp = os.path.join(props, "HubProps")
    ground("floor", (247.2, 4, 158.52), (0, 0, -30.74), 0, (80, 144, 60), (92, 162, 66), 8)
    h.put(os.path.join(hp, "HubSurround.glb"), (0, 2, -30.74))
    h.put(os.path.join(hp, "HubLaunchPad.glb"), PAD)
    for s in (1, -1):                                               # the island's rim, as far as it is seen beside the last pens
        r = Model("rim").add(K.rbox((2, 1.25, 66), .02), "marble").objects(uv=False)
        r.location = K.Vector(K.B @ np.array((s * 122.9, 2.475, -77.3)))
        r.data.materials.clear()
        r.data.materials.append(paint_of(r))
    folder = folder or QA
    for i, a in enumerate(STEP * (k - 3.5) for k in range(8)):
        c = ACCENT[[7, 5, 3, 1, 2, 4, 6, 8][i] - 1]
        ground("pen%d" % i, (36, 2, 36), out(a, RING, 1.4), a, (134, 214, 94), (142, 224, 98), 6)
        f = fences[i]
        path = os.path.join(hp if f == "PlotFence" else OUT, f)
        if os.path.exists(path + ".glb"):
            h.put(path + ".glb", out(a, RING, 2.35), a, 36 / 44, c, None if f == "PlotFence" else path + ".png", (142, 118, 60) if f == "PlotFence3" else (80, 126, 142))
        rig = PAD + turn(y=a) @ np.array((-11.75, 0, RING - 29.05))
        if gates[i]:
            h.put(os.path.join(OUT, gates[i] + ".glb"), rig, a, png=os.path.join(OUT, gates[i] + ".png"), glow=P.LOOKS[gates[i]]["glow"], skip=("Lids",))
        h.put(os.path.join(OUT, "PenSign.glb"), PAD + turn(y=a) @ np.array((9.8, 0, RING - 19.8)), a + 14, tint=c, png=os.path.join(OUT, "PenSign.png"))        # WorldConfig.PenSign
        g = np.random.default_rng(20 + i)
        for n, (u, v, size) in enumerate(((-6, -8, 4.5), (5, -5, 5.5), (-3, 3, 7), (7, 6, 5), (0, 8, 4))):
            q = PETS[(i * 3 + n * 7) % len(PETS)]
            obs = h.load(os.path.join(props, "SculptPets", q + ".glb"))
            v3 = np.concatenate([K.rbx([tuple(p.co) for p in o.data.vertices]) for o in obs])
            k = size / np.ptp(v3[:, 1])
            h.put(os.path.join(props, "SculptPets", q + ".glb"), PAD + turn(y=a) @ np.array((u, .4 - v3[:, 1].min() * k, RING + v)), a + g.uniform(-50, 50), k)
        if gardens:
            if os.path.exists(os.path.join(OUT, "PenBack.glb")):
                h.put(os.path.join(OUT, "PenBack.glb"), out(a, BACK, 1.95), a, png=os.path.join(OUT, "PenBack.png"))
    for j in range(-4, 5) if gardens else ():
        n = "PenGardenL" if j == -4 else "PenGardenR" if j == 4 else "PenGarden"
        if os.path.exists(os.path.join(OUT, n + ".glb")):
            h.put(os.path.join(OUT, n + ".glb"), out(j * STEP, TIP, 1.95), j * STEP, png=os.path.join(OUT, n + ".png"))
    man = Model("man")
    for c, size in (((0, 1.0, 0), (1.9, 2, .95)), ((0, 3, 0), (1.95, 2, 1)), ((-1.45, 3, 0), (.9, 2, .95)), ((1.45, 3, 0), (.9, 2, .95)), ((0, 4.55, 0), (1.15, 1.15, 1.15))):
        man.add(K.rbox(size, .15), "blue", (c[0], 3 + c[1], c[2] - 66))
    ob = man.objects(uv=False)
    ob.data.materials.clear()
    ob.data.materials.append(paint_of(ob))
    K.studio(front=-1, sky=(.12, .52, .93), sun=SHINE, air=0)
    s = [o for o in bpy.context.scene.objects if o.type == "LIGHT"][0]
    s.data.use_shadow, s.rotation_euler = True, K.Vector(K.B @ np.array((-.2, -.97, -.05))).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.cycles.samples = 40
    return folder


def placed():
    """what lies in one plane on top of something else once all of it stands in the hub"""
    bpy.context.view_layer.update()
    rows = []
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and not o.hide_render and o.get("of") not in PETS:
            o.data.calc_loop_triangles()
            rows.append((o.get("of", o.name), np.array(K.rbx([tuple(o.matrix_world @ q.co) for q in o.data.vertices])), np.array([t.vertices for t in o.data.loop_triangles])))
    n = {}
    for a, b, q in flicker(rows):
        if (a in MADE or b in MADE) and q[1] > 2:                   # below it the floor hides them
            n.setdefault(tuple(sorted((a, b))), []).append(tuple(map(float, q)))
    for k, q in n.items():
        print("FLICKER %s on %s: %d faces, %s" % (*k, len(q), q[:4]))
    print("PLACED %d models, %d triangles, %s" % (len(rows), sum(len(t) for _, _, t in rows), "faults above" if n else "nothing flickers"))


def before(i, x=0, y=9, back=62, at=(0, 2, -4), fov=44, size=(1280, 720)):
    """a view of pen i (0 = the most western) from `back` studs before its middle"""
    a = STEP * (i - 3.5)
    return tuple(PAD + turn(y=a) @ (x, y, RING - back)), tuple(PAD + turn(y=a) @ (at[0], at[1], RING + at[2])), fov, size


LENS = {**{"pen%d" % i: before(i) for i in range(8)}, **{"side%d" % i: before(i, 30, 15, 38, (1, 2, 0), 60) for i in range(8)}, **{"close%d" % i: before(i, 9, 9, 40, (3, 2.5, -10), 50) for i in range(8)},
        "pad": ((0, 11, -62), (0, 7.5, 20), 40, (2800, 860)), "above": ((0, 150, -215), (0, -4, -22), 44, (1600, 1000)), "phone": ((0, 11, -28), (3, 5, 40), 70, (1688, 780)),
        "bed": (tuple(PAD + (7, 13, 106)), tuple(PAD + (-1.5, 1.5, 104)), 60, (1280, 720)), "wall": ((6, 7, 14), (24, 5, 48), 56, (1600, 900)), "end": ((-92, 10, -104), (-119, 3, -86), 64, (1600, 900))}


def look(name, folder, names):
    for n in names:
        eye, at, fov, size = LENS[n]
        K.shoot(os.path.join(folder, name + "_" + n + ".jpg"), eye, at, fov, size)


MADE = {f.__name__: f for f in (PenBack, PenGarden, PenGardenL, PenGardenR, PlotFence2, PlotFence3, PlotFence4, PlotFence5)}
BAKE = dict(faint=.9, way=[(.4, -1, .6), (-.4, -1, .6), (.4, -1, -.6), (-.4, -1, -.6)], soft=34.0, below=.62, full=.74)


def flicker(rows, near=.012):
    """[(name, name, where)]: faces of different solids that look the same way and lie in one plane on top of each other; rows = (name, corners, triangles)"""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    V = np.concatenate([v for _, v, _ in rows])
    F = np.concatenate([t + b for (_, v, t), b in zip(rows, np.cumsum([0] + [len(v) for _, v, _ in rows[:-1]]))])
    who = np.repeat(np.arange(len(rows)), [len(t) for _, _, t in rows])
    p = V[F]
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    area = np.linalg.norm(n, axis=1)
    n /= np.maximum(area, 1e-12)[:, None]
    tree = BVHTree.FromPolygons([tuple(q) for q in V], [tuple(map(int, q)) for q in F])
    out = []
    for i in np.flatnonzero(area > .02):
        for w in ((1 / 3, 1 / 3, 1 / 3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6)):
            q = np.array(w) @ p[i]
            for _, _, j, _ in tree.find_nearest_range(Vector(q), near):
                if who[j] != who[i] and area[j] > .02 and n[i] @ n[j] > .9995 and abs((q - p[j][0]) @ n[j]) < near:
                    out.append((rows[who[i]][0], rows[who[j]][0], tuple(np.round(q, 2))))
                    break
            else:
                continue
            break
    return out


def check(m):
    """every solid closed, nothing that flickers, the room for the pets and the way in free"""
    bad = []
    for i, it in enumerate(m.items):
        e = {}
        for f in it["s"].f:
            for a, b in zip(f, f[1:] + f[:1]):
                e[a, b] = e.get((a, b), 0) + 1
        if any(c != 1 or (b, a) not in e for (a, b), c in e.items()) or K._volume(it["s"]) <= 0:
            bad.append("solid %d (%s) is open or inside out" % (i, it["paint"]))
    rows = [("%s%d" % (it["paint"], i), v, t) for i, (v, t, _, it) in enumerate(m.tris()) if len(t)]
    spots = flicker(rows)
    if spots:
        bad.append("%d faces flicker: %s" % (len(spots), spots[:6]))
    v = np.concatenate([v[np.unique(t)] for _, v, t in rows])
    if m.name.startswith("PlotFence"):
        inner, gate = np.abs(v[:, [0, 2]]).max(1).min(), np.abs(v[v[:, 2] < -18.5, 0]).min()
        print("      inside from %.2f (18.5 at least), the way in from %.2f (6.2), out to %.2f, front to y %.2f" % (inner, gate, np.abs(v[:, [0, 2]]).max(), v[(v[:, 2] < -20) & (np.abs(np.abs(v[:, 0]) - 13) < 4), 1].max()))
        if inner < 18.5 or gate < 6.19:
            bad.append("no room")
    if m.name.startswith("PenGarden"):
        q = v[(v[:, 2] > 0) & (v[:, 2] < 35.2) & (v[:, 1] < 8)]
        over = (np.abs(q[:, 0]) - side(q[:, 2]))[(np.sign(q[:, 0]) == 1) | (m.name != "PenGardenL")] if m.name != "PenGardenR" else (-q[:, 0] - side(q[:, 2]))
        print("      over the pens' edge by %.2f (.3 at most) at %s" % (over.max(), np.round(q[(np.abs(q[:, 0]) - side(q[:, 2])).argmax()], 1)))
        if over.max() > .3:
            bad.append("in a pen")
    print("CHECK %s %s" % (m.name, "ok" if not bad else "FAULT " + "; ".join(bad)))


def report(m):
    v = K.rbx([tuple(q.co) for q in m.ob.data.vertices])
    print("MADE %-14s %5d tris  %s .. %s" % (m.name, len(m.ob.data.polygons), np.round(v.min(0), 2), np.round(v.max(0), 2)))
    n = {}
    for _, t, _, it in m.tris():
        n[it["paint"]] = n.get(it["paint"], 0) + len(t)
    print("     ", "  ".join("%s %d" % q for q in sorted(n.items(), key=lambda q: -q[1])))


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    fast = "fast" in args
    if "hub" in args:
        lens = [a for a in args if a in LENS] or list(LENS)
        fences, gates = ["PlotFence"] * 8, ["Workshop"] * 8
        if "looks" in args:                                         # all five side by side, west to east
            fences = ["PlotFence" + q for q in ("", "", "2", "3", "4", "5", "3", "5")]
            gates = [q if q in P.LOOKS else "Workshop" for q in ("Workshop", "Workshop", "WorkshopQuarter", "WorkshopHalfway", "WorkshopThreeQuarter", "WorkshopMaxed", "WorkshopHalfway", "WorkshopMaxed")]
        if "nogates" in args:
            gates = [None] * 8
        folder = hub(fences, gates, "bare" not in args)
        if "check" in args:
            placed()
            return
        look("hub", folder, lens)
        return
    for n in [a for a in args if a in MADE] or MADE:
        K.scene()
        m = MADE[n]()
        m.name = n
        m.objects()
        report(m)
        check(m)
        if "check" in args:
            continue
        png = os.path.join(OUT, n + ".png")
        ground = Model("ground").add(K.rbox((90, 1, 90), .1), "grass", (0, -.5, 0)).objects(uv=False)
        K.bake(m, png, beside=[ground], **BAKE, **(dict(size=512, samples=96) if fast else {}))
        kinds = {"Tint": {"kind": "tint", "shadow": True}, "Glow": {"kind": "glow", "color": [142, 118, 60] if n == "PlotFence3" else [80, 126, 142]}}
        base = "PlotFence" if n.startswith("PlotFence") else n
        K.export(os.path.join(OUT, n), [(base + p, o, kinds.get(p, {"kind": "paint", "shadow": True})) for p, o in K.split(m, base)])
        if "views" in args:
            K.views(m, png, QA, sides=((0, .5, -1), (.7, .6, -.8), (0, 1, -.02), (.3, .5, 1)), front=-1, far=1.1, size=(1000, 720), fov=44)


if __name__ == "__main__":
    main()
