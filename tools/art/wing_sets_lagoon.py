"""The models of the Starsea Wings' film, "The sleeper in the reef" (docs/SET_FILMS.md "15 Starsea", src/client/Cine/SetsLagoon.luau) in the look of
section 15 (tools/art/film_kit.py): a basin of stepped rock whose ground is the night sky, reefs with corals of cubes, the great coral arch and a ring of
bubbles. The reef walls round them are section 15's own (ReefWall), which the film clones; the giant that sleeps there and the small fish are in
film_figures.py.
    python tools/art/turn.py tools/art/wing_sets_lagoon.py [only=LagoonArch,...] [views]

The surface of the water lies at y = 0; all fish look toward -Z."""
import json
import math
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import blockkit as B  # noqa: E402
import film_figures as FF  # noqa: E402
import film_kit as F  # noqa: E402
import setkit as T  # noqa: E402

S, K = T.S, T.K
F.section(15, rockw=("RockD", "RockL"), coral=("CoralD", "CoralL"), coral2=("Sun", "SunL"), coral3=("Violet", "VioletL"))
F.tone("Night", (40, 44, 96))
F.tone("Kelp", (64, 170, 140))
F.tone("KelpD", (42, 128, 122))
F.tone("KelpL", (142, 218, 150))
F.tone("CoralT", (255, 206, 196))                                        # the tips of the corals
F.tone("VioletT", (222, 204, 255))
F.tone("SunT", (255, 240, 190))
F.tone("Foam", (236, 250, 252))
T.paint("kelp", F.C["Kelp"][1], F.C["Kelp"][2])
T.paint("foamy", F.C["Foam"][1], F.C["Foam"][2])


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


def coral(g, at, size, keys, r, forks=3, turn=0):
    """a staghorn coral as they stand on the walls of the section: a stem that forks `forks` times, now to the sides, now to the front, every limb thinner than the
    one it comes from, its tips pale. keys = stem, limbs, tips"""
    s = g.s
    at = np.array(at, float)

    def rod(a, b, w, k):
        g.put(k, g.box(np.minimum(a, b) - w, np.maximum(a, b) + w))

    def grow(p, n):
        w = max((4, 3, 2, 1)[min(n + 3 - forks, 3)] * s / 2, s / 2) * .98
        top = p + (0, size * (.3, .24, .2, .17)[n] * r.uniform(.8, 1.25), 0)
        rod(p, top, w, keys[0] if n == 0 else keys[1])
        if n == forks:
            rod(top, top + (0, s * .6, 0), w, keys[2])
            return
        for side in (-1, 1):
            if n == forks - 1 and side > 0 and r.uniform() < .35:        # not every limb forks to both sides
                continue
            out = np.array(((1, 0, .25), (.35, 0, 1))[(n + turn) % 2]) * side * size * (.2, .15, .1)[n]
            rod(top, top + out, max(w - s / 2, s / 2 * .98), keys[1])
            grow(top + out, n + 1)
        if r.uniform() < .7:                                             # a bud on the limb
            rod(p + (0, (top - p)[1] * .5, 0), p + ((w + s * .5) * r.choice((-1, 1)), (top - p)[1] * .5, 0), s * .49, keys[2])
    grow(at - (0, s, 0), 0)


def fan(g, at, R, keys):
    """a sea fan that stands across x: a plate one cube thick with rows of holes and a pale rim"""
    x, y = g.X - at[0], g.Y - at[1]
    q, a = np.hypot(x, y * .92), np.arctan2(y, x)
    on = (np.abs(g.Z - at[2]) < g.s * .55) & (y > -g.s) & (q < R + g.s * (np.floor(a * 5).astype(int) % 2))
    row = np.floor(q / (1.5 * g.s)).astype(int)
    holes = (row % 2 == 1) & (np.floor(a * 9 + .5 * (row % 4 == 1)).astype(int) % 2 == 0) & (q > .25 * R) & (q < R - g.s)
    vein = np.floor(a * 4.5 + .25).astype(int) % 2 == 0
    g.put(keys[0], on & ~holes & ((q > .3) | (y > 0)) & (np.abs(x) < 1.2 * y + 2.2 * g.s))
    g.put(keys[1], on & ~holes & vein & (q > .3 * R) & (row % 2 == 0) & (np.abs(x) < 1.2 * y + 2.2 * g.s))
    g.put(keys[1], on & (q > R - 1.2 * g.s) & (np.abs(x) < 1.2 * y + 2.2 * g.s))


def sponge(g, at, tubes, keys):
    """tubes that stand together, open at their heads"""
    for dx, dz, w, h in tubes:
        x, z, y = np.abs(g.X - at[0] - dx), np.abs(g.Z - at[2] - dz), g.Y - at[1]
        g.put(keys[0], (np.maximum(x, z) < w) & (y > -g.s) & (y < h))
        g.put(keys[1], (np.maximum(x, z) < w) & (y > h - g.s) & (y < h))
        g.cut((np.maximum(x, z) < w - g.s) & (y > h - 2.5 * g.s) & (y < h))


def weed(g, at, h, r, down=False):
    """a blade of kelp out of cubes: it winds, grows narrow toward its end and carries small leaves on both sides; down = it hangs"""
    y = (at[1] - g.Y) if down else (g.Y - at[1])
    t, ph = np.clip(y / h, 0, 1), r.uniform(0, 6)
    x = g.X - at[0] - np.round(.8 * np.sin(y * .42 + ph) * t / g.s) * g.s
    z = np.abs(g.Z - at[2])
    on = (y > -g.s) & (y < h) & (z < g.s * .55)
    wide = np.maximum(np.ceil(1.5 * (1 - t) ** .8 / g.s) * g.s, g.s) * .5
    g.put("Kelp", on & (np.abs(x) < wide))
    out = np.clip(np.ceil((np.abs(x) - wide) / g.s), 0, 2)                 # a leaf climbs as it leaves the blade
    leaf = (np.floor(y / g.s + ph - out).astype(int) % 7 < 2) & (t > .12) & (t < .86)
    g.put("KelpD", on & leaf & (np.where(np.floor(y / 3.75 + ph / 3).astype(int) % 2 == 0, x, -x) > 0) & (np.abs(x) < wide + 2 * g.s))
    g.put("KelpL", on & (np.abs(x) < wide) & (t > .8))


# ------------------------------------------------------------------------------------------------ the place

@T.model
def LagoonDeep():
    """the basin: terraces of rock that climb away from a ground of night, sand on their edges; GlowStar = the stars down there"""
    r = np.random.default_rng(15)
    m = F.Set("LagoonDeep", grow=1.5, reach=40)
    g = m.cubes(4, (-164, -84, -164), (164, 12, 164))
    x, z = np.meshgrid(g.X[:, 0, 0], g.Z[0, 0, :], indexing="ij")
    q = np.maximum(np.maximum(np.abs(x), np.abs(z)) * 1.02, np.hypot(x, z) * .94) + 16 * (K.noise(x / 40, .5, z / 40, 7) - .5) + 9 * (K.hash3(np.floor(x / 16).astype(int), 0, np.floor(z / 16).astype(int), 3) - .5)
    high, key = np.full(x.shape, -76.0), np.full(x.shape, "Night", object)
    for i, (far, up, k) in enumerate(((46, -68, "Deep"), (60, -60, "RockD"), (76, -52, "Rock"), (92, -40, "RockD"), (108, -32, "Rock"), (124, -20, "RockL"), (142, -8, "Rock"))):
        high[q > far], key[q > far] = up, k
        edge = (q > far) & (q < far + 5)
        if i > 1:
            key[edge & (K.noise(x / 22, i, z / 22, 5) > .5)] = "Sand" if i % 2 == 0 else "RockL"
    F.land(g, high, key)
    g.cut(np.hypot(g.X, g.Z) > 163)
    for _ in range(26):                                                 # blocks that lie on the terraces
        a, d, s = r.uniform(0, math.tau), r.uniform(58, 132), r.uniform(4, 9)
        x0, z0 = d * math.cos(a), d * math.sin(a)
        y = high[int((x0 + 164) / 4), int((z0 + 164) / 4)]
        for w, h, k in ((s, s * .8, "Rock"), (s * .6, s * 1.5, "RockL")):
            g.put(k, g.box((x0 - w, y - 1, z0 - w), (x0 + w, y + h, z0 + w)))
    for i in range(150):
        a, d = r.uniform(0, math.tau), 74 * math.sqrt(r.uniform(.01, 1))
        y = np.interp(d, [0, 46, 60, 78], [-76, -76, -64, -52]) + r.uniform(2, 13)
        m.add(star(r.choice([.35, .5, .5, .8, 1.3])), "glow", at=(d * math.sin(a), y, d * math.cos(a)), rot=(0, r.uniform(0, 90), 0), part="GlowStar")
    return m


@T.model
def LagoonArch():
    """the great coral arch of section 15 in stairs of cubes, 92 wide inside; its 0 is the middle of the circle, it stands in the x y plane"""
    r = np.random.default_rng(9)
    m = F.Set("LagoonArch", loose=True, grow=1.2)
    g = m.cubes(2.5, (-75, -45, -20), (75, 85, 20))
    q, a = np.hypot(g.X, g.Y), np.degrees(np.arctan2(g.Y, g.X))
    open_ = (a > -36) | (a < -144)
    turn = np.floor((a + 360) / 7.5).astype(int)
    for lo, hi, deep, keys in ((50, 62.5, 7.5, ("CoralD", "CoralD", "Coral")), (46, 52.5, 10, ("Coral", "Coral", "CoralL")), (57.5, 61, 10, ("CoralD", "CoralD", "CoralD"))):
        on = open_ & (q > lo) & (q < hi + 2.5 * (turn % 3 == 0)) & (np.abs(g.Z) < deep)
        for i, k in enumerate(keys):
            g.put(k, on & (turn % 3 == i))
    for s in (-1, 1):                                                   # it stands on rock
        for w, y, k in ((17.5, -30, "RockD"), (13.5, -22, "Rock"), (10, -14, "RockL")):
            F.blocks(g, (np.abs(g.X - s * 52) < w) & (g.Y < y) & (np.abs(g.Z) < w), (k, "Rock"), 10, 2)
    fine = m.cubes(1.25, (-75, -20, -20), (75, 95, 20))
    for i, (deg, z, size, keys) in enumerate(((38, 8, 17, ("Violet", "VioletL", "VioletT")), (66, -4, 14, ("Sun", "SunL", "SunT")), (96, 5, 18, ("Violet", "VioletL", "VioletT")), (124, 8, 15, ("Sun", "SunL", "SunT")), (150, 6, 15, ("Violet", "VioletL", "VioletT")))):
        t = math.radians(deg)
        coral(fine, (61 * math.cos(t), 61 * math.sin(t), z), size, keys, r, 2, i)
    hang = m.cubes(.625, (-46, 0, -9), (46, 52, 9), "Kelp")
    for deg in (26, 33, 37, 47, 52, 58, 118, 122, 127, 139, 144, 150):   # weed hangs down into the opening, not over his head
        t = math.radians(deg + r.uniform(-3, 3))
        weed(hang, (46 * math.cos(t), 46 * math.sin(t) + 2.5, r.uniform(-7, 7)), r.uniform(6, 12), r, True)
    return m


@T.model
def LagoonReef():
    """a pillar of stepped rock whose head is a garden: staghorn corals, a sea fan, sponges; its top lies at 0. Kelp = what sways"""
    r = np.random.default_rng(4)
    m = F.Set("LagoonReef", loose=True, grow=1.15)
    g = m.cubes(1.25, (-16, -38, -14), (16, 14, 14))
    X, Y, Z = g.X, g.Y, g.Z
    for i, (y0, y1, w, d, k) in enumerate(((-38, -27, 8.5, 7.5, "RockD"), (-27, -17.5, 7, 6.5, "Rock"), (-17.5, -8.5, 8.5, 7.5, "RockD"), (-8.5, -1, 10.5, 9, "Rock"))):
        F.blocks(g, (np.abs(X - .6 * (i % 2)) < w) & (np.abs(Z) < d) & (Y > y0) & (Y < y1), (k, "Rock" if k == "RockD" else "RockL"), 6, i)
        g.put("Sand" if i % 2 else "RockL", (np.abs(X - .6 * (i % 2)) < w + 1.25) & (np.abs(Z) < d + 1.25) & (Y > y1 - 1.25) & (Y < y1))
    F.blocks(g, g.box((-14, -10, -3), (-7, -4, 5)), ("RockL", "Rock"), 5, 7)
    f = m.cubes(.625, (-16, -11, -11), (16, 17, 11))
    for i, (x, z, size, keys) in enumerate(((-4.4, 1.6, 13, ("CoralD", "Coral", "CoralT")), (5, -3.4, 11, ("Violet", "VioletL", "VioletT")))):
        coral(f, (x, -1, z), size, keys, r, 3, i)
    fan(f, (4, -1, 5.3), 5.6, ("CoralL", "CoralT"))
    sponge(f, (-10.4, -3.8, 1), ((-1.2, -.8, 1.25, 4.4), (1.3, .2, 1.25, 6.2), (-.4, 1.9, .95, 3)), ("Sun", "SunL"))
    k = m.cubes(.625, (-13, -3, -10), (13, 12, 10), "Kelp")
    for x, z, h in ((-8, -5, 7.5), (-6.4, -5.6, 5), (-1.4, -6.4, 9.5), (.4, -7, 6), (8.6, 2, 8.5), (-1, 7.4, 6), (9, -6.6, 6.5)):
        weed(k, (x, -1.2, z), h, r)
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
        m.add(brick((w, w, w), .05), "foamy", at=(d * math.sin(a), r.uniform(-.4, .4), d * math.cos(a)))
    return m


T.paint("shell", (196, 164, 176), (250, 236, 222))
T.paint("shell2", (150, 122, 150), (214, 190, 200))
T.paint("hollow", (86, 66, 108), (104, 80, 124))
T.paint("scar", (128, 176, 226), (196, 226, 250))
T.paint("scard", (34, 52, 122), (48, 74, 150))
for i, (a, b) in enumerate((((64, 114, 200), (112, 172, 238)), ((52, 98, 184), (92, 150, 226)), ((80, 134, 214), (136, 194, 248)))):
    T.paint("lid%d" % i, a, b)


def fronts():
    """how far the giant's body stands out toward its nose (z) over x = -26 .. 26 and y = -12 .. 18, in steps of a half; 99 where there is nothing"""
    b = open(os.path.join(K.ROOT, "assets", "models", "FilmSets", "SetLagoon.glb"), "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])

    def read(i, kind, w):
        a = j["accessors"][i]
        return np.frombuffer(b, kind, a["count"] * (w if a["type"] == "VEC3" else 1), 28 + n + j["bufferViews"][a["bufferView"]].get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, w)
    p = j["meshes"][next(q for q in j["nodes"] if q["name"] == "LagoonGiant_Body")["mesh"]]["primitives"][0]
    v, t = read(p["attributes"]["POSITION"], np.float32, 3) * (-1.0, 1.0, -1.0), read(p["indices"], np.uint32, 3)
    xs, ys = np.arange(-26, 26, .5) + .25, np.arange(-12, 18, .5) + .25
    out = np.full((len(xs), len(ys)), 99.0)
    for a, b_, c in v[t]:
        if min(a[2], b_[2], c[2]) > -20:
            continue
        area = (b_[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b_[1] - a[1])
        if abs(area) < 1e-6:
            continue
        i0, i1 = np.searchsorted(xs, (min(a[0], b_[0], c[0]), max(a[0], b_[0], c[0])))
        j0, j1 = np.searchsorted(ys, (min(a[1], b_[1], c[1]), max(a[1], b_[1], c[1])))
        if i0 == i1 or j0 == j1:
            continue
        x, y = np.meshgrid(xs[i0:i1], ys[j0:j1], indexing="ij")
        u = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / area
        w = ((b_[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b_[1] - a[1])) / area
        on = (u >= 0) & (w >= 0) & (u + w <= 1)
        z = a[2] + u * (b_[2] - a[2]) + w * (c[2] - a[2])
        q = out[i0:i1, j0:j1]
        q[on] = np.minimum(q, z)[on]
    return out


@T.model
def LagoonSkin():
    """what lies on the sleeper's snout, brow and lids, which are bare from close by; in the giant's own frame. Rows of scales with a pale edge, three old scars, barnacles, spots
    of light (GlowSpots); LidR, LidL = the scales of its lids, which move with them"""
    m = F.Set("LagoonSkin", loose=True, grow=1.02, least=0)
    s, high = .5, fronts()
    at = lambda x, y: high[int((x + 26) / .5), int((y + 12) / .5)]      # noqa: E731
    r = np.random.default_rng(15)

    def scale(mid, x, down, z, w, h, paint, part="", up=None):
        """a scale: a shield that narrows downward, a little smaller in front than behind; x, down, z = the way it lies, z away from the skin"""
        y = np.cross(z, x)
        ring = lambda e, k_: [mid + x * w * u * k_ + y * h * v * k_ + z * e for u, v in ((-.5, -.42), (.5, -.42), (.5, .3), (.24, .56), (-.24, .56), (-.5, .3))]      # noqa: E731
        m.add(out(S.loft([ring(-.25, 1), ring(.2, .94)], 20)), paint, part=part, up=tuple(down))

    def plate(cx, cy, w, h, key):
        """a scale on the front of its head, only where the skin under it is level"""
        i0, i1, j0, j1 = int((cx - w * .4 + 26) / s), int((cx + w * .4 + 26) / s), int((cy - h * .45 + 12) / s), int((cy + h * .4 + 12) / s)
        q = high[max(i0, 0):i1, max(j0, 0):j1]
        if not q.size or np.ptp(q) > 1.2 or q.max() > 50 or cy > 8.5 and q.min() < -31.5:      # (its white brows stay bare)
            return
        z = np.array((0, .12, -1.0))
        z /= np.linalg.norm(z)
        down = np.array((0, -1.0, 0))
        x = np.cross(down, z)
        scale(np.array((cx, cy, q.min() - .1)), x / np.linalg.norm(x), down, z, w * 1.02, h * 1.35, key)
    nostril = lambda x, y: .6 < abs(x) < 6.6 and -.6 < y < 4.8           # noqa: E731
    scar = lambda x, y: abs((x - 8.2) - .55 * (y - 3)) < 2.1 and -1.5 < y < 7.4      # noqa: E731
    for row in range(6):                                                 # the snout
        for i in range(-4, 5):
            x, y = 2.5 * i + 1.25 * (row % 2), 7 - 1.5 * row
            if abs(x) < 9.6 and not nostril(x, y) and not scar(x, y):
                plate(x, y, 2.5, 2, "lid%d" % r.choice((0, 0, 1, 2)))
    for row in range(3):                                                 # the brow
        for i in range(-8, 9):
            plate(3 * i + 1.5 * (row % 2), 13 - 2 * row, 3, 2.2, "lid%d" % r.choice((0, 1, 1, 2)))
    for side in (-1, 1):                                                 # beside the eyes and under them
        for x, y in ((11.5, 7), (11.5, 4), (12, -1.5), (21.5, 7), (22, 4.5), (10.5, -8), (13, -9)):
            plate(side * x, y, 2.5, 2, "lid1")
    def slash(p, q, bow, wide, lift, paint):
        """a cut in the skin: wide in its middle, a point at both ends"""
        p, q, rows = np.array(p, float), np.array(q, float), []
        d = (q - p) / np.linalg.norm(q - p)
        n = np.array((d[1], -d[0]))
        for u in np.linspace(0, 1, 7):
            c = p + (q - p) * u + n * bow * math.sin(math.pi * u)
            h, z = wide / 2 * math.sin(math.pi * (.04 + .92 * u)) ** .7, min(at(*(c + n * e)) for e in (-.4, 0, .4))
            rows.append([(*(c + n * h * e), z + o) for e, o in ((-1, .1), (-.6, -lift), (.6, -lift), (1, .1))])
        m.add(out(S.loft(rows, 24)), paint, up=(0, 1, 0))
    for p, q, bow in (((6.5, -1.4), (8.6, 7.2), .5), ((7.7, -1.2), (9.7, 6), .45), ((8.9, -.9), (10.1, 4), .3)):      # three old scars, a pale edge round a dark cut
        slash(p, q, bow, 1.05, .3, "scar")
        slash(p, q, bow, .42, .42, "scard")
    for cx, cy, big in ((9.6, 6.9, 1.1), (8.4, 7.6, .75), (10.1, 5.4, .6), (-8.8, -1.4, 1.2), (-9.8, .3, .8), (-7.4, -2, .65), (10, -1.8, .9), (9, -2.2, .6), (13.5, 10, 1.2), (15.2, 9.6, .8), (12.1, 9.4, .7), (-17, 10, 1.1), (-15.4, 9.5, .75),
                        (7.4, -5, .9), (8.8, -5.6, .65), (-3, -8.6, .8), (-4.3, -8.2, .6)):
        z = at(cx, cy)
        if z < 50:
            m.add(S.lathe([(big, 0), (big * .86, big * .5), (big * .62, big * .9), (big * .32, big * .92)], 7, 24).at(rot=(-90, 0, 0)), "shell" if big > .7 else "shell2", at=(cx, cy, z + .1), up=(0, 0, -1))
            m.add(S.lathe([(big * .32, 0), (big * .32, .06)], 7, 24).at(rot=(-90, 0, 0)), "hollow", at=(cx, cy, z + .1 - big * .9), up=(0, 0, -1))
    for x, y, big in ((-8.2, 8.1, .5), (-5.4, 8.5, .8), (-2.7, 8.2, .5), (0, 8.7, 1), (2.7, 8.2, .5), (5.4, 8.5, .8), (0, 5.6, .7), (0, 3.2, .5), (-8.6, 3.4, .7), (-8.9, 5.4, .45), (11.6, 1.5, .6), (11.4, -.4, .4), (-11.6, 1.5, .6)):
        z = at(x, y)
        if z < 50:
            m.add(star(big * .8), "glow", at=(x, y, z - .35), part="GlowSpots")
    for side, part in ((1, "LidR"), (-1, "LidL")):                       # the lids: scales in rings round the head of the dome, each row over the next
        eye, dome = np.array((17 * side, 2.6, -25)), 8.25
        t0 = math.radians(42 * side)                                     # they look 42 degrees out; the film turns a lid about its cross axis
        front, cross, up_ = np.array((math.sin(t0), 0, -math.cos(t0))), np.array((math.cos(t0), 0, math.sin(t0))), np.array((0, 1.0, 0))
        for k, deg in enumerate(range(22, 176, 17)):                     # rows across it, each over the next, down to the edge that closes
            for i in range(-5, 6):
                b_, a_ = math.radians(15.5 * (i + .5 * (k % 2))), math.radians(deg)
                if abs(b_) > 1.36:
                    continue
                out_ = cross * math.sin(b_) + math.cos(b_) * (up_ * math.sin(a_) - front * math.cos(a_))
                if out_[1] < .03:
                    continue
                down = up_ * math.cos(a_) + front * math.sin(a_)
                down -= out_ * (down @ out_)
                down /= np.linalg.norm(down)
                z = out_ - down * .12                                    # its lower edge stands off
                z /= np.linalg.norm(z)
                x = np.cross(down, z)
                x /= np.linalg.norm(x)
                scale(eye + out_ * dome, x, down, z, 2.15, 2.75, "lid%d" % r.choice((0, 1, 1, 2)), part)
        for a in range(0, 360, 60):
            t, b = math.radians(42), math.radians(a + 30)
            m.add(star(.42), "glow", at=tuple(eye + (dome + .35) * np.array((math.sin(t) * math.sin(b), math.cos(t), math.sin(t) * math.cos(b)))), part="Glow" + part)
    return m


# the small fish and the giant: film_figures.py. The film turns the giant's lids about its eyes (17, 2.6, -25), which look 42 degrees out
FF.into(T.MODELS, "LagoonFry", "LagoonGiant")


if __name__ == "__main__":
    T.run("Lagoon")
