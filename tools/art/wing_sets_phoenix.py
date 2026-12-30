"""The models of the Frost Phoenix Wings' film, "The hatching" (docs/SET_FILMS.md "8 Frost Phoenix", src/client/Cine/SetsPhoenix.luau) in the look of
section 8 (tools/art/film_kit.py): a floor of studded floes with steps up to the walls, the tunnel in the glacier, a nest of cubes and an egg of cubes
that comes apart. The glaciers round them are section 8's own (GlacierRing), which the film clones; the eye that the egg and the bird share, the grown
bird and its wings are in film_figures.py.
    python tools/art/turn.py tools/art/wing_sets_phoenix.py [only=PhoenixEgg,...] [views]

Animals look toward -Z. The egg's window looks toward +Z, where the tunnel comes in."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import blockkit as B  # noqa: E402
import film_figures as FF  # noqa: E402
import film_kit as F  # noqa: E402
import setkit as T  # noqa: E402

S, K = T.S, T.K
F.section(8, ice=("IceD", "IceL"), snow=("IceM", "Snow"), deepice=("Deep", "IceM"), bough=("RoadD", "Road"))
F.tone("Water", (52, 112, 206))
F.tone("Pane", (26, 58, 156))
F.tone("Teal", (92, 206, 232))
F.tone("Lilac", (170, 152, 232))


def brick(size, bevel=.2, taper=(1, 1)):
    """a block with soft edges for 44 triangles; bevel = its share of the shortest side, taper = (x, z) of its top against its foot"""
    w, h, d = size
    v, _, f = B._box((w, d, h), bevel * min(size), taper)
    return S.Solid(np.c_[v[:, 0], v[:, 2], -v[:, 1]], f, 50)


def way(az):
    """a direction on the floor: 0 = toward +Z, 90 = toward +X"""
    return np.array((math.sin(math.radians(az)), 0, math.cos(math.radians(az))))


# ------------------------------------------------------------------------------------------------ the hall

@T.model
def PhoenixCave():
    """the floor of the hall, its way at y 0, and the tunnel he comes through; Floor and Tunnel are parts of their own"""
    r = np.random.default_rng(3)
    m = F.Set("PhoenixCave", studs=5)
    g = m.cubes(2.5, (-130, -10, -130), (130, 15, 130), "Floor")
    x, z = np.meshgrid(g.X[:, 0, 0], g.Z[0, 0, :], indexing="ij")
    q = np.hypot(x, z)
    sites = np.array([(-128 + 17 * i + r.uniform(-5, 5), -128 + 17 * j + r.uniform(-5, 5)) for i in range(16) for j in range(16)])      # floes: every place belongs to the nearest one
    d = np.stack([np.maximum(np.abs(x - a), np.abs(z - b)) for a, b in sites])
    near = d.argmin(0)
    two = np.partition(d, 1, 0)
    lift, look = r.choice([-2.5, 0, 0, 0, 2.5], len(sites)), r.choice(["Snow", "IceL", "IceL", "Ice", "IceM"], len(sites))
    high, key = lift[near].astype(float), look[near].astype(object)
    gap = two[1] - two[0] < 2.6
    high[gap], key[gap] = -5, "Water"
    lane = (np.abs(x + .6) < 11 + 2 * ((np.floor(z / 14).astype(int)) % 2)) & (z > 16)          # the way to the nest: broad slabs, no gaps to fall into
    high[lane], key[lane] = 0, "Snow"
    seam = lane & (np.floor(z / 2.5).astype(int) % 6 == 0)
    high[seam], key[seam] = -2.5, "IceM"
    for i, (far, up, k) in enumerate(((99, 2.5, "IceL"), (108, 7.5, "Ice"), (117, 12.5, "Snow"))):                      # terraces at the foot of the glaciers
        on = (q + 5 * (K.hash3(np.floor(x / 15).astype(int), i, np.floor(z / 15).astype(int), 4) - .5) > far) & ~((np.abs(x) < 13) & (z > 0))
        high[on], key[on] = up, k
    F.land(g, high, key)
    g.cut(np.hypot(g.X, g.Z) > 129)
    t = m.cubes(1.25, (-15, -5, 90), (15, 20, 136), "Tunnel")
    for k in range(9):
        big = k % 3 == 0
        F.arch(t, (0, -5, 93.7 + 5 * k), 12.5, 17.5 + 1.25 * (k % 2), 5 if big else 3.75, 5, ("IceD", "IceM") if big else ("Deep", "IceD", "IceM"))
    t.put("Snow", t.top() & (t.Y > 10))
    t.put("IceM", t.box((-9, -5, 90), (9, 0, 136)))
    t.put("Deep", t.box((-9, 0, 132.5), (9, 16, 136)))
    return m


@T.model
@F.cubed(1.25)
def PhoenixNest():
    r = np.random.default_rng(5)
    m = T.Set("PhoenixNest", grow=1.5, reach=16)
    for i in range(30):                                                # blocks of ice, two rows
        a = i * 24 + r.uniform(-6, 6)
        R, y = (22, 2.6) if i < 15 else (18.2, 6.2)
        if i >= 15 and abs((a + 12 + 180) % 360 - 180) < 20:
            continue
        s = r.uniform(5.4, 8.2)
        m.add(brick((s * 1.25, s, s), .26), ("ice", "snow", "deepice")[i % 3], at=tuple(way(a + (12 if i >= 15 else 0)) * (R + r.uniform(-1, 1)) + (0, y, 0)), rot=(r.uniform(-14, 14), a + r.uniform(-15, 15), r.uniform(-14, 14)))
    for i in range(44):                                                # boughs laid round it, frost on their upper sides
        a, R, y = i * 360 / 11 + r.uniform(-10, 10), r.uniform(15.5, 24.5), 1.4 + (i // 11) * 2.5 + r.uniform(-.6, .6)
        half = r.uniform(26, 40)
        if y > 5 and abs((a + 180) % 360 - 180) < half + 9:
            continue
        w = r.uniform(.75, 1.35)
        pts = [way(a + t * half) * (R + 1.6 * t * r.uniform(-1, 1) + 2.4 * t * t) + (0, y + 1.8 * t * r.uniform(-.8, 1), 0) for t in np.linspace(-1, 1, 6)]
        m.add(S.tube(pts, [w * .55, w, w * 1.05, w, w * .8, w * .35], 6, soft=50, up=(0, 1, 0)), "bough")
        if i % 3 == 0:                                                 # a twig that sticks out
            b = pts[4]
            m.add(S.tube([b, b + way(a + half) * 2.4 + (0, 1.4, 0), b + way(a + half) * 4.2 + (0, 3.4, 0)], [w * .5, w * .4, w * .18], 5, soft=50, up=(1, 0, 0)), "bough")
    m.add(S.lathe([(16, -1), (17, 2.4), (13, 4.4), (0, 3.6)], 18), "snow")   # the bed of snow the egg lies on
    # three steps up to the egg, toward the tunnel
    for z, top, w in ((29.6, 3.1, 13), (23.4, 6.2, 12), (15.4, 9, 13)):
        m.add(brick((w, 6.4, 8.8), .22), "snow", at=(0, top - 3.2, z), rot=(0, r.uniform(-6, 6), 0))
    return m


# ------------------------------------------------------------------------------------------------ the egg

EH, EW = 26.0, 19.4
WINDOW = 8.5                                                           # how high in the egg the eye is


def shell(t):
    """the egg's outline, t = -90 at its foot .. 90 at its head: how wide, how high, the way out"""
    def at(t):
        a = math.radians(t)
        return np.array((EW / 2 * math.cos(a) * (1 - .17 * math.sin(a)), EH / 2 * (1 + math.sin(a))))
    d = at(t + .1) - at(t - .1)
    d /= np.linalg.norm(d)
    return at(t), np.array((d[1], -d[0]))


PALM = (-1.75, -1.5)                                                   # where his hand lies on the pane, from the middle of the window
T.paint("plume", (26, 62, 168), (62, 128, 230))
T.paint("plume2", (52, 112, 220), (112, 184, 248))
T.paint("plume3", (108, 176, 246), (206, 236, 255))
T.paint("pane", (84, 150, 236), (150, 212, 255))


@T.model
def PhoenixEgg():
    """26 high, a shell of cubes in blocks of one to three tones that stand out or lie back by a cube. Its pieces: Cup, Mid1 to 6, Up1 to 5, Hat, Window (a
    wreath, frost at its edge, and the feathers round the eye deep in it); before it the pane: Ice (the film makes it clear), IceShine (what it mirrors), GlowCrack1 .. 5
    = the cracks, from his hand outwards; GlowPrint = what his hand melts. For these the hand is 0, 0, 0; it lies about at PALM. GlowCore shines through when they part"""
    cell = .8
    m = F.Set("PhoenixEgg", loose=True)
    ts = np.linspace(-90, 90, 181)
    pts = np.array([shell(t)[0] for t in ts])
    core = [(p[0] * .7, 1.8 + p[1] * .84) for p in pts[::12]]
    core[0], core[-1] = (0, core[0][1]), (0, core[-1][1])
    m.add(S.lathe(core, 20), "glow", part="GlowCore")
    lo, hi = (-12, 0, -12), (12, 28, 12)
    grids = {}

    def at(part):
        return grids.setdefault(part, m.cubes(cell, lo, hi, part))
    g = at("Cup")
    X, Y, Z = g.X, g.Y, g.Z
    R, az = np.interp(Y, pts[:, 1], pts[:, 0], left=0, right=0), np.degrees(np.arctan2(X, Z)) % 360
    row = np.floor(Y / 3.25).astype(int)
    n = np.maximum(np.round(2 * math.pi * R / 5.4), 4)
    along_ = (az / 360 * n + .5 * (row % 2)) % n
    col = np.floor(along_).astype(int)
    seam = (Y % 3.25 < cell) | ((along_ % 1) * 2 * math.pi * R / n < cell)      # the joints lie a cube back and are darker
    pick = K.hash3(col, row, 0, 11)                                     # one number for every block
    q = np.hypot(X, Z)
    on = (q < R + cell * ((pick > .72) - 1.0 * seam)) & (q > R - 3 * cell) & (Y < EH)
    on |= (q < R) & ((Y > EH - 2.6) | (Y < 1.3))
    win = np.array((0, WINDOW, np.interp(WINDOW, pts[:, 1], pts[:, 0])))
    w = np.hypot(X - win[0], Y - win[1])
    front = Z > 0
    on &= ~((w < 5.2) & front)
    f = Y / EH
    part = np.where(f < .3, "Cup", np.where(f < .64, np.char.add("Mid", (np.floor(((az + 30) % 360) / 60).astype(int) + 1).astype(str)),
                                            np.where(f < .87, np.char.add("Up", (np.floor(((az + 12) % 360) / 72).astype(int) + 1).astype(str)), "Hat")))
    tone = np.where(seam, "IceD", np.select([pick < .08, pick < .15, pick < .3], ["Teal", "Lilac", "IceL"], "Snow"))
    for name in np.unique(part):
        for k in np.unique(tone):
            at(str(name)).put(str(k), on & (part == name) & (tone == k))
    g = at("Window")
    F.blocks(g, (w < 5.2) & (w > 3.2) & front & (Z > win[2] - 3.6) & (Z < win[2] + .7 - .1 * w), ("Snow", "IceL"), 2.6, 3)
    g.put("Pane", (w <= 3.4) & front & (Z > win[2] - 3) & (Z < win[2] - 2.2))
    # the bird behind it: two rows of feathers lie round the eye like a flower
    eye, r = np.array((0, WINDOW - .1, win[2] - 2.3)), np.random.default_rng(6)
    for far, n, long, wide, tone, lift in ((2.55, 9, 1.9, 1.7, ("plume", "plume2"), 0), (1.85, 7, 1.5, 1.5, ("plume2", "plume3"), .35)):
        for i in range(n):
            t = 360 * (i + r.uniform(-.12, .12)) / n
            way_ = np.array((math.sin(math.radians(t)), math.cos(math.radians(t)), 0))
            m.add(brick((wide, long, .45), .3, (.55, .8)), tone[i % 2], part="Window", at=tuple(eye + way_ * far + (0, 0, lift)), rot=S.turn(0, 0, -t) @ S.turn(-16, 0, 0))
    # the pane. Its cubes are half as large, and it is moved a little so that no two faces lie in one plane
    c = .4
    lo, hi = (-4.8, WINDOW - 4.8, 6), (4.8, WINDOW + 4.8, 11.2)
    lay = np.floor((win[2] - .1) / c) * c                              # the back of the pane
    disc = lambda r, n, wave=0: [(r * (1 + wave * math.sin(3 * t + 1) + wave * math.sin(5 * t)) * math.cos(t), r * (1 + wave * math.sin(3 * t + 1) + wave * math.sin(5 * t)) * math.sin(t)) for t in np.arange(n) * math.tau / n]      # noqa: E731
    m.add(S.plate(disc(3.6, 20), .3, .04, 1), "pane", part="Ice", at=(0, WINDOW, lay + .22))
    flat = lambda g, z: (g.Z > z) & (g.Z < z + c)                      # noqa: E731
    frost = m.cubes(c, lo, hi, "Window", at=(0, 0, .13))
    x, y = frost.X, frost.Y - WINDOW
    q, a = np.hypot(x, y), np.arctan2(y, x)
    reach = 3.05 - .55 * np.abs(np.sin(3.5 * a + 1)) - .7 * K.hash3(np.floor(a * 7).astype(int), 2, 0, 5) ** 2
    far = np.hypot(x - PALM[0], y - PALM[1])
    frost.put("Snow", (q > reach) & (q < 3.9) & flat(frost, lay) & (far > 1.1))
    frost.put("IceL", (q > reach + .1) & (q < 3.9) & flat(frost, lay + c) & (q > 2.9) & (far > 1.3))
    for a0, a1, b0, b1 in ((-.5, .5, -1.0, 2.5), (.95, 1.35, -1.3, 2.1)):    # two slanting streaks of light
        m.add(S.plate([(a0 - .45 * b0, b0), (a1 - .45 * b0, b0), (a1 - .45 * b1, b1), (a0 - .45 * b1, b1)], .03, .01), "snow", part="IceShine", at=(.5, WINDOW, lay + c + .02))
    r = np.random.default_rng(4)
    crack = lambda a, b, k, far: m.add(S.tube([a, b], [.052 * (1 - k / far) + .007, .052 * (1 - (k + 1) / far) + .004], 3, soft=20), "glow", part="GlowCrack%d" % min(1 + k * 5 // 8, 5))      # noqa: E731
    for i, (deg, long) in enumerate(((66, 4.7), (24, 4.5), (104, 3.0), (-16, 3.6), (152, 1.5), (-62, 1.3), (45, 3.2), (4, 2.6))):
        p, t = np.zeros(3), math.radians(deg)
        for k in range(8):                                             # crooked lines from his hand, thinner and thinner; piece by piece, so that they can run
            q = p + long / 8 * np.array((math.cos(t + (.42 if k % 2 else -.36) * r.uniform(.5, 1.5)), math.sin(t + (.42 if k % 2 else -.36) * r.uniform(.5, 1.5)), 0))
            if math.hypot(q[0] + PALM[0], q[1] + PALM[1]) > 3.1:
                break
            crack(p, q, k, 8)
            if k in (2, 4) and i < 5:                                  # and a twig
                s = t + (.9 if (i + k) % 2 else -.9)
                e = q + .34 * np.array((math.cos(s), math.sin(s), 0))
                crack(q, e, k + 1, 8)
                crack(e, e + .3 * np.array((math.cos(s + .5), math.sin(s + .5), 0)), k + 3, 8.5)
            p = q
    m.add(S.plate(disc(.95, 16, .09), .1, .04, 1), "glow", part="GlowPrint")
    return m


# the eye that the egg and the bird share, the grown bird and its wings: film_figures.py
FF.into(T.MODELS, "PhoenixEye", "PhoenixBird", "PhoenixWings")


if __name__ == "__main__":
    T.run("Phoenix")
