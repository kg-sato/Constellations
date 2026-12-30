"""wing_sets_rainbow (2026-12-23, in the look of section 2 since 2026-12-28, docs/FILM_KIT.md): the set of the Rainbow Wings' film (docs/SET_FILMS.md):
a round lake with stepping stones between two waterfalls, the last piece of a slide, and in the water a stepped rainbow out of cubes, as they stand in
Rainbow Cloudlands. Shores, falls and lollipops wear the tones of that section's wall (CumulusWall), which the film clones for the background. The film
paints the Tint parts, first in slate, then in colour; the painted ones it darkens until then.
    python tools/art/turn.py tools/art/wing_sets_rainbow.py [only=RainbowTree] [views]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import film_kit as F  # noqa: E402
import setkit as T  # noqa: E402

S, K = T.S, T.K
UP = np.array((0, 1.0, 0))
F.section(2)
F.tone("Leaf", (112, 206, 128))
F.tone("LeafD", (84, 178, 112))
F.tone("Gold", (255, 214, 92))

# the slide: x, y, z, bank (degrees; + = its left edge is the high one). The film rides on its last piece (RIDE in src/client/Cine/SetsRainbow.luau)
PATH = ((50, 250, -885, 0), (36, 212, -815, 0), (-14, 176, -735, -6), (-66, 148, -655, -26), (-66, 122, -565, -32), (0, 100, -480, -24), (92, 82, -405, 6), (150, 62, -320, 30), (140, 38, -232, 30),
        (94, 18, -170, 12), (64, 13, -126, 0), (47, 21, -93, 0), (35, 38, -66, 0))


def curve(p):
    """Sets.Curve: studs along it -> point, direction; and its length"""
    p = [np.array(q, float) for q in p]
    n, far = len(p), [0.0]
    for a, b in zip(p, p[1:]):
        far.append(far[-1] + max(np.linalg.norm(b - a), 1e-3))

    def side(i):
        a, b = max(i - 1, 0), min(i + 1, n - 1)
        return (p[b] - p[a]) / max(far[b] - far[a], 1e-3)

    def at(s):
        s, i = min(max(s, 0), far[-1]), 1
        while i < n - 1 and s > far[i]:
            i += 1
        h = far[i] - far[i - 1]
        t = (s - far[i - 1]) / h
        a, b, u, v = p[i - 1], p[i], side(i - 1) * h, side(i) * h
        d = a * (6 * t * t - 6 * t) + u * (3 * t * t - 4 * t + 1) + b * (6 * t - 6 * t * t) + v * (3 * t * t - 2 * t)
        return a * (2 * t ** 3 - 3 * t * t + 1) + u * (t ** 3 - 2 * t * t + t) + b * (3 * t * t - 2 * t ** 3) + v * (t ** 3 - t * t), d / np.linalg.norm(d), far, i, t
    return at, far[-1]


ON, LONG = curve([q[:3] for q in PATH])


def deck(s):
    """the slide s studs down: its middle, the way it goes, its right, its up"""
    p, d, _, i, t = ON(s)
    a, b = PATH[i - 1][3], PATH[i][3]
    r = math.radians(a + (b - a) * t * t * (3 - 2 * t))
    x = np.cross(d, UP)
    x /= np.linalg.norm(x)
    y = np.cross(x, d)
    return p, d, x * math.cos(r) - y * math.sin(r), y * math.cos(r) + x * math.sin(r)


def puff(g, key, at, r, only_up=False):
    """a piece of cloud as the wall has them: a block whose corners and edges are cut in steps"""
    x, y, z = np.abs(g.X - at[0]) / r[0], (g.Y - at[1]) / r[1], np.abs(g.Z - at[2]) / r[2]
    on = (np.maximum(np.maximum(x, np.abs(y)), z) < 1) & (x + np.abs(y) + z < 2.15) & (np.maximum(np.maximum(x + np.abs(y), np.abs(y) + z), x + z) < 1.72)
    g.put(key, on & (g.Y > at[1]) if only_up else on)


# ------------------------------------------------------------------------------------------------ the two rainbows

@T.model
def RainbowSlide():
    """the last 300 studs of it, down to the jump at its end: seven bands of cubes, TintB<band>; stands where PATH says"""
    m = F.Set("RainbowSlide", loose=True, grow=1.2)
    s = 1.75
    pts, band = [], []
    for q in np.arange(LONG * 29 / 42, LONG, .7):
        p, _, r, u = deck(q)
        for x in np.arange(-12.1, 12.2, .7):
            for h in (-.4, -1.2, -2.0):
                pts.append(p + r * x + u * (.02 * x * x + h))
                band.append(min(int((12.25 - x) / 3.5), 6))
    pts, band = np.array(pts), np.array(band)
    g = m.cubes(s, pts.min(0) - s, pts.max(0) + s)
    cell = np.floor(pts / s).astype(int) - g.i0
    for k in range(7):
        on = np.zeros(g.n, bool)
        on[tuple(cell[band == k].T)] = True
        g.put("TintB%d" % (k + 1), on)
    return m


@T.model
def RainbowBands():
    """the arch in the lake, 84 high: seven bands, each one cube wide, so that they go round in steps like all rainbows of section 2; red outside.
    TintB<band>S<stretch>: a stretch is both sides at one height (1 at the water, 5 at the top), so that a colour can climb it from both feet. It is a
    whole ring, its middle on the water: the lower half is what the lake shows of it"""
    s = 4.6
    m = F.Set("RainbowBands", loose=True, grow=1.3)
    g = m.cubes(s / 2, (-88, -88, -s), (88, 88, s))
    x, y = (np.floor(g.X / s) + .5) * s, (np.floor(g.Y / s) + .5) * s
    r = np.hypot(x, y)
    k, j = np.floor((84.6 - r) / s), np.minimum(np.degrees(np.arcsin(np.abs(y) / r)) // 18, 4)
    for a in range(7):
        for b in range(5):
            g.put("TintB%dS%d" % (a + 1, b + 1), (k == a) & (j == b) & (np.abs(g.Z) < (s if a % 2 == 0 else s / 2)))   # every second band lies half a cube back
    return m


@T.model
def RainbowDrop():
    """a fat drop, 3.8 high, 0, 0, 0 = its middle; the only thing in the valley that has kept its colour. TintB1 .. 10 = slanting bands from its foot to its tip, through
    which the film lets the colours run; GlowCore = the light inside, which shines through them; TintShine = the bright spot on the side of the lens (-Z)"""
    s = .2
    m = F.Set("RainbowDrop", loose=True, grow=1.5)
    wide = lambda y: np.interp(y, (-1.4, -1.2, -.9, -.5, -.1, .3, .7, 1.1, 1.5, 1.95, 2.05, 2.35), (.6, .95, 1.2, 1.32, 1.28, 1.12, .88, .66, .48, .34, .22, .15), left=0, right=0)      # noqa: E731
    box = ((-1.4, -1.4, -1.4), (1.4, 2.4, 1.4))
    g = m.cubes(s, *box)
    on = np.hypot(g.X, g.Z) < wide(g.Y)
    k = np.clip(np.floor((g.Y + 1.7 + .45 * g.X) / 4.2 * 10), 0, 9)
    for i in range(10):
        g.put("TintB%d" % (i + 1), on & (k == i))
    front = on & (g.Z < 0)                                             # a crescent and a dot, level with the skin; the lens stands to the left of -Z
    g.put("TintShine", front & (np.hypot((g.X + .2) / .36, (g.Y - .35) / .52) < 1) & (np.hypot((g.X + .46) / .38, (g.Y - .2) / .52) >= 1) | front & (np.hypot(g.X + .1, g.Y + .4) < .15))
    c = m.cubes(s, *box)
    c.put("GlowCore", np.hypot(c.X, c.Z) < .62 * wide(c.Y * 1.35 - .1))
    return m


# ------------------------------------------------------------------------------------------------ the land

@T.model
def RainbowAsh():
    """the wall of section 2 without its colours, for the time before the arch wakes: the same mesh with the same soft light, every colour as bright as it was"""
    import json
    import struct
    home = os.path.join(K.ROOT, "assets", "models", "SectionWalls")
    raw = open(os.path.join(home, "CumulusWall.glb"), "rb").read()
    size = struct.unpack("<I", raw[12:16])[0]
    j, blob = json.loads(raw[20:20 + size]), raw[28 + size:]

    def read(i):
        a = j["accessors"][i]
        view, kind, n = j["bufferViews"][a["bufferView"]], {5126: "f4", 5125: "u4", 5123: "u2", 5121: "u1"}[a["componentType"]], {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        got = np.frombuffer(blob, kind, a["count"] * n, view.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, n)
        return got / np.iinfo(got.dtype).max if a.get("normalized") else got
    node = next(q for q in j["nodes"] if q.get("name") == "CumulusWall")
    p = j["meshes"][node["mesh"]]["primitives"][0]
    turned = np.array((-1, 1, -1.0))
    v, n, c, f = (read(i) for i in (p["attributes"]["POSITION"], p["attributes"]["NORMAL"], p["attributes"]["COLOR_0"], p["indices"]))
    v, c = v * turned, c[:, :3].astype(float)
    mid = json.load(open(os.path.join(home, "section_walls.json"), encoding="utf-8"))["CumulusWall"]["centres"]["CumulusWall"]
    v = v - (v.min(0) + v.max(0)) / 2 + mid
    m = F.Set("RainbowAsh")
    m.built = lambda: [["RainbowAsh", v, f.reshape(-1, 3).astype(int), np.repeat((c @ (.3, .5, .2))[:, None], 3, 1), n * turned]]
    return m



@T.model
def RainbowGround():
    """the shore: plates of cloud in three tones that climb in steps from the water to the foot of the walls, round heads of cloud on them"""
    s, far = 2.5, 215
    m = F.Set("RainbowGround", grow=1.3)
    g = m.cubes(s, (-far, -7.5, -far), (far, 40, far))
    x, z = g.X[:, 0, :], g.Z[:, 0, :]
    r = np.hypot(x, z)
    i, j = np.floor((x + 6 * np.sin(z / 31)) / 20).astype(int), np.floor((z + 6 * np.sin(x / 27)) / 17.5).astype(int)
    dice, tone = K.hash3(i, 0, j, 3), K.hash3(i, 1, j, 4)
    high = s * (1 + np.floor(np.clip(r - 108, 0, None) / 17) + np.floor(dice * 2.4 - .7))
    high[(np.abs(x - 34) < 22) & (z > 100)] = s                          # the slide passes low over it
    high = np.maximum(high, s)
    key = np.array(("White", "Blush", "Lilac"), object)[np.minimum((tone * 3).astype(int), 2)]
    F.land(g, high, key)
    rnd = np.random.default_rng(8)
    for n in range(46):
        a, d, q = math.tau * (n * .381966 % 1), rnd.uniform(122, 196), rnd.uniform(7, 14)
        at = np.array((math.sin(a) * d, 0, math.cos(a) * d))
        if abs(at[0] - 34) < 34 and at[2] > 90:
            continue
        y = 2.5 + 2.5 * (d - 108) // 17
        puff(g, ("White", "Blush", "White", "Lilac")[n % 4], at + UP * y, (q, q * .8, q * .9), True)
    g.cut((np.hypot(g.X, g.Z) < 101) | (np.hypot(g.X, g.Z) > far))
    return m


@T.model
def RainbowPool():
    """what lies round the water and on it: a rim of white cloud, leaves and flowers. The water itself is the film's"""
    m = F.Set("RainbowPool", grow=1.3)
    rnd = np.random.default_rng(91)
    g = m.cubes(2.5, (-118, -5, -118), (118, 10, 118))
    for i in range(34):
        a, q = math.tau * i / 34, rnd.uniform(6, 10)
        puff(g, "White" if i % 3 else "Blush", (104 * math.sin(a), 0, 104 * math.cos(a)), (q, rnd.uniform(4, 8), q))
    for n, (x, z, r) in enumerate(((-34, -44, 5), (-44, -36, 3.6), (-58, -12, 4.6), (30, 44, 4.6), (43, 38, 3.4), (-20, 62, 4.4), (62, 8, 4), (-66, 30, 4.8), (4, -66, 4.4), (-14, -72, 3.4),
                                   (17, 2, 3.8), (41, 8, 4.6), (15, 24, 4.2), (38, 27, 3.2), (17, 48, 4.4), (42, -12, 3.4))):
        g = m.cubes(.8, (x - 6, 0, z - 6), (x + 6, 4, z + 6), at=(0, -.35, 0))
        u, v = g.X - x, g.Z - z
        g.put("Leaf", (np.hypot(u, v) < r) & (g.Y < .8) & ~((np.abs(v) < .9) & (u > .5)))
        g.put("LeafD", (np.hypot(u, v) < r) & (g.Y < .8) & (np.hypot(u, v) > r - 1) & ~((np.abs(v) < .9) & (u > .5)))
        if n % 2 == 0:
            for q, w, h, k in ((2.1, .9, 1.6, "Blush"), (1.3, 1.3, 2.4, "Blush"), (.5, .5, 3.2, "Gold")):
                g.put(k, (np.maximum(np.abs(u), np.abs(v)) < q) & (np.minimum(np.abs(u), np.abs(v)) < w) & (g.Y > .8) & (g.Y < h))
    return m


@T.model
def RainbowStones():
    """the stepping stones, with studs: the great one in the middle (its top at 1.2) and the row that leads to it (tops at .9)"""
    m = F.Set("RainbowStones", studs=1.5, grow=1.3)
    for x, z, r, top in ((0, 0, 6.8, 1.2), (13, -13, 4.4, .9), (25, -23, 4.7, .9), (38, -31, 4.2, .9), (52, -36, 4.9, .9), (67, -42, 4.4, .9), (82, -47, 5, .9), (-34, 20, 4, .6), (60, 30, 3.6, .6)):
        s = .75
        g = m.cubes(s, (x - 8, -3, z - 8), (x + 8, s, z + 8), at=(0, top - s, 0))
        u, v = np.abs(g.X - x), np.abs(g.Z - z)
        q = np.maximum(np.hypot(u, v), (u + v) * .78)
        g.put("Lilac", (q < r) & (g.Y < 0))
        g.put("White", (q < r - s) & (g.Y > 0))
    return m


@T.model
def RainbowTree():
    """a lollipop as the walls of section 2 have them, 26 high, its face to +z and -z: TintCrown = one half of its spiral, the other is white"""
    s = 1.25
    m = F.Set("RainbowTree", grow=1.3)
    g = m.cubes(s, (-10, -2.5, -2.5), (10, 28, 2.5))
    x, y = g.X, g.Y - 17.5
    r, thin = np.hypot(x, y), np.abs(g.Z) < s
    g.put("White", (np.abs(g.X) < s) & (g.Y < 11) & thin)
    turn = (np.arctan2(y, x) / math.tau + r / 6.6) % 1
    g.put("White", (r < 9) & thin)
    g.put("TintCrown", (r < 9) & thin & ((turn < .5) | (r > 7.9)))
    return m


@T.model
def RainbowBloom():
    """a clump of three square flowers, 12 wide; the film lets it spring up"""
    s = .8
    m = F.Set("RainbowBloom", grow=1.3)
    g = m.cubes(s, (-6, 0, -4), (6, 12, 4))
    g.put("Leaf", g.box((-5, 0, -2.4), (5, 1.6, 2.4)) | g.box((-3.2, 0, -1.6), (3.2, 2.4, 1.6)))
    for x, h, z in ((-3.6, 5.6, .8), (.4, 8, -.8), (3.6, 4.8, .8)):
        g.put("LeafD", g.box((x - .4, 0, z - .4), (x + .4, h, z + .4)))
        u, v = np.abs(g.X - x), np.abs(g.Y - h - 1.2)
        g.put("TintHead", (u + v < 2.9) & (np.maximum(u, v) < 2.1) & (np.abs(g.Z - z) < 1.3))
        g.put("Gold", (np.maximum(u, v) < .9) & (np.abs(g.Z - z) > .5) & (np.abs(g.Z - z) < 1.3))
    return m


@T.model
def RainbowGate():
    """a waterfall between two cliffs of cloud, 126 wide, 145 high: 0, 0, 0 = 88 over its foot, the water comes toward -z"""
    s = 2.5
    m = F.Set("RainbowGate", grow=1.3)
    g = m.cubes(s, (-64, -88, -30), (64, 62, 32))
    ax, y = np.abs(g.X), g.Y
    top = 52.5 - 7.5 * np.floor(np.clip(ax - 17.5, 0, None) / 12.5) - 5 * np.floor(3 * K.hash3(np.floor(g.X / 12.5).astype(int), 0, 0, 5))
    front = -2.5 - 5 * np.floor(np.clip(40 - y, 0, None) / 32) + 5 * np.floor(2 * K.hash3(np.floor(g.X / 12.5).astype(int), np.floor(y / 25).astype(int), 0, 6))
    body = (ax > 17.5) & (y < top) & (g.Z > front) & (g.Z < 30)
    F.blocks(g, body, ("Lilac", "Blush", "Lilac"), 12.5, 2)
    F.blocks(g, (ax <= 17.5) & (y < 45) & (g.Z > 5) & (g.Z < 25), ("Lilac",), 12.5, 3)
    g.put("White", body & (y > top - 5))
    col = np.floor((g.X + 17.5) / 5).astype(int)
    step = 2.5 * np.floor(2 * K.hash3(col, 0, 0, 7))
    fall = (ax < 17.5) & (y < 47.5) & (g.Z < 5) & (g.Z > -7.5 - step)
    g.put("TintWater", fall | (ax < 17.5) & (y > 42.5) & (y < 47.5) & (g.Z < 25) & (g.Z > -7.5 - step))
    g.put("Foam", fall & (K.hash3(col, np.floor((y + 5 * col) / 15).astype(int), 0, 8) > .72))
    for x, q in ((-15, 9), (-3, 12), (10, 10), (20, 7), (-22, 7)):
        puff(g, "White", (x, -86, -12), (q, q * .9, q * .9))
    F.C.setdefault("Foam", F.ramp((232, 244, 255)))
    return m


if __name__ == "__main__":
    T.run("Rainbow")
