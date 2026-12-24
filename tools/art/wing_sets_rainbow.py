"""wing_sets_rainbow (2026-12-23): the set of the Rainbow Wings' film "The ride" (docs/SET_FILMS.md): a rainbow of seven thick bands as a slide, from
a rock in the clouds down a valley of round blocks to a pool. The film paints every Tint part, first in slate, then in the colour it gets back.

    "<blender.exe>" -b --factory-startup -t 4 -P tools/art/wing_sets_rainbow.py -- [only=RainbowTree] [views]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import setkit as T  # noqa: E402

S, K = T.S, T.K
UP = np.array((0, 1.0, 0))

# the slide: x, y, z, bank (degrees; + = its left edge is the high one). The same list stands in src/client/Cine/SetsRainbow.luau: he rides on it
PATH = ((50, 250, -885, 0), (36, 212, -815, 0), (-14, 176, -735, -6), (-66, 148, -655, -26), (-66, 122, -565, -32), (0, 100, -480, -24), (92, 82, -405, 6), (150, 62, -320, 30), (140, 38, -232, 30),
        (94, 18, -170, 12), (64, 13, -126, 0), (47, 21, -93, 0), (35, 38, -66, 0))
GATE, WALL = 150, (545, 725)                                        # studs down the slide: the fall he rides through, the fall that hangs beside him
HUES = ((255, 72, 104), (255, 140, 56), (255, 212, 62), (92, 216, 108), (46, 194, 240), (92, 130, 255), (170, 104, 255))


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


def cush(size, r=.27, soft=80):
    """a cushion: a cube with its edges and corners cut off, 44 triangles; its soft light makes it round. r = how much is cut, of its shortest side"""
    h = np.array(size, float) / 2
    c = r * h.min() * 2
    v, at = [], {}
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                for ax in range(3):
                    q = h - c
                    q[ax] = h[ax]
                    at[sx, sy, sz, ax] = len(v)
                    v.append(q * (sx, sy, sz))
    f = []
    sg = [(a, b) for a in (-1, 1) for b in (-1, 1)]
    for ax in range(3):
        i, j = [k for k in range(3) if k != ax]

        def key(s, a, b, face):
            q = [0, 0, 0]
            q[ax], q[i], q[j] = s, a, b
            return at[(*q, face)]
        f += [[key(s, -1, -1, ax), key(s, 1, -1, ax), key(s, 1, 1, ax), key(s, -1, 1, ax)] for s in (-1, 1)]
        f += [[key(-1, a, b, i), key(1, a, b, i), key(1, a, b, j), key(-1, a, b, j)] for a, b in sg]
    f += [[at[sx, sy, sz, 0], at[sx, sy, sz, 1], at[sx, sy, sz, 2]] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    v = np.array(v)
    f = [q if np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]]) @ v[q].mean(0) > 0 else q[::-1] for q in f]
    return S.Solid(v, f, soft)


OCTA = [[0, 5, 3], [5, 1, 3], [1, 4, 3], [4, 0, 3], [5, 0, 2], [1, 5, 2], [4, 1, 2], [0, 4, 2]]     # eight faces over the ends of three axes


def heap(m, paint, part, spots, seed, tilt=7, foot=None, head=None, r=.27, wide=.08):
    """cushions, none in line with the next: spots = (x, y, z, size or (x, y, z) sizes). foot, head = the tones of the lowest and of the highest one"""
    rnd = np.random.default_rng(seed)
    ys = [q[1] for q in spots]
    foot, head = foot or ((150, 152, 178), (222, 224, 238)), head or ((214, 216, 232), (255, 255, 255))
    for x, y, z, e in spots:
        u = (y - min(ys)) / max(max(ys) - min(ys), 1e-6)
        size = np.array(e if isinstance(e, tuple) else (e, e, e), float) * rnd.uniform(1 - wide, 1 + wide, 3)
        m.add(cush(size, r), paint, (x, y, z), tuple(rnd.uniform(-tilt, tilt, 3)), part=part, tone=tuple(tuple(a + (b - a) * u for a, b in zip(foot[i], head[i])) for i in (0, 1)))


ROCK = dict(foot=((112, 104, 134), (150, 140, 160)), head=((150, 138, 152), (206, 194, 192)))
WHITE = dict(foot=((206, 216, 250), (236, 242, 255)), head=((232, 240, 255), (255, 255, 255)))


# ------------------------------------------------------------------------------------------------ the slide

@T.model
def RainbowSlide():
    """seven bands of blocks, in five stretches that light up one after the other: TintB<band>S<stretch>, stands at the set's 0, 0, 0"""
    m = T.Set("RainbowSlide", loose=True, grow=1, least=100)
    n = 42
    cuts, one = (0, 6, 15, 26, 36, n), LONG / n
    for k in range(7):
        x = 3.5 * (3 - k)
        for j in range(5):
            for b in range(cuts[j], cuts[j + 1]):
                rings = []
                for s, w in ((b * one + .1, .0), (b * one + 1.0, 1), (b * one + one - 1.0, 1), (b * one + one - .1, .0)):
                    p, d, r, u = deck(s)
                    if s < 1:                                       # its beginning runs flat into the ledge
                        p, w = p - np.array((d[0], 0, d[2])) * (0 if w else 7) - UP * (0 if w else .5), 1
                    a = math.atan(.04 * x)                          # the bands lie in a hollow: he does not fall off
                    o, e, h = p + r * x + u * (.02 * x * x), r * math.cos(a) + u * math.sin(a), u * math.cos(a) - r * math.sin(a)
                    half, top, low = 1.86 - .3 * (1 - w), -.42 * (1 - w), -2.1 + .5 * (1 - w)   # wider than their distance: no gap between two bands, a groove
                    rings.append([o + e * q[0] + h * q[1] for q in ((half, -.5 + top), (half - .55, top), (-half + .55, top), (-half, -.5 + top), (-half + .5, low), (half - .5, low))])
                s = S.loft(rings, 50)
                if S._volume(s) < 0:
                    s = S.Solid(s.v, [q[::-1] for q in s.f], 50)
                _, d, _, u = deck((b + .5) * one)
                m.add(s, "tint", part=f"TintB{k + 1}S{j + 1}", up=u + d * .06, tone=((150, 150, 182), (255, 255, 255)))
    return m


@T.model
def RainbowBow():
    """the great rainbow over the valley, and what the pool shows of it: a whole ring, its middle on the water"""
    m = T.Set("RainbowBow", loose=True, grow=1)
    for k, c in enumerate(HUES):
        r = 196 - 8 * k
        loop = [(r - 3.9, -3), (r, -5), (r + 3.9, -3), (r + 3.9, 3), (r, 5), (r - 3.9, 3)]
        m.add(S.hoop(loop, 32, 60), "tint", tone=(tuple(.9 * q for q in c), tuple(q + (255 - q) * .12 for q in c)), part="")
    return m


# ------------------------------------------------------------------------------------------------ the land

@T.model
def RainbowGround():
    """the valley's floor in steps, each as deep under the water's level as it stands over it: seen through the pool it is its own mirror image"""
    m = T.Set("RainbowGround", grow=1, reach=60)
    tone = ((120, 124, 132), (255, 255, 255))
    ring = [(101, -1.6), (103, -3.2), (150, -4.4), (182, -2.4), (184, 0), (182, 2.4), (150, 4.4), (103, 3.2), (101, 1.6)]
    m.add(S.hoop(ring, 40, 50), "tint", rot=(90, 0, 0), part="TintGrass", tone=((206, 210, 206), (255, 255, 255)))
    rnd = np.random.default_rng(11)
    for z0, z1, x0, x1, h in ((-235, -128, -230, 250, 6), (-335, -228, -260, 300, 14), (-440, -328, -270, 320, 26), (-545, -432, -270, 300, 44), (-655, -538, -280, 270, 66), (-770, -648, -270, 260, 92), (-930, -764, -260, 280, 118)):
        x = x0
        while x < x1 - 20:
            w = min(rnd.uniform(78, 128), x1 - x)
            g = h * rnd.uniform(.88, 1.1)
            f = z1 + rnd.uniform(-8, 12)
            m.add(S.rbox((w + 5, 2 * g, f - z0 + 6), min(9, g * .7), 1), "tint", (x + w / 2, 0, (z0 + f) / 2), (0, rnd.uniform(-3, 3), 0), part="TintGrass", tone=tone)
            x += w
    return m


def hill(name, spots, tops, seed):
    m = T.Set(name, grow=1.5, reach=40)
    heap(m, "tint", "TintA", spots, seed, 6, ((136, 138, 158), (214, 216, 228)), ((206, 208, 222), (255, 255, 255)))
    heap(m, "tint", "TintB", tops, seed + 1, 12, ((196, 198, 214), (244, 244, 250)), ((226, 228, 238), (255, 255, 255)), .32)
    return m


@T.model
def RainbowHillA():
    """a hillside of round blocks, about 170 x 80 x 110; TintB = the flower beds on it"""
    return hill("RainbowHillA", [(-58, 12, 8, (58, 44, 62)), (-6, 16, 24, (62, 52, 58)), (50, 12, 14, (60, 46, 60)), (-40, 14, -30, (62, 50, 54)), (22, 16, -34, (68, 54, 56)), (66, 8, -22, (44, 34, 48)), (-80, 5, -14, (40, 30, 46)),
                                 (-34, 40, -4, (54, 40, 50)), (16, 44, -4, (58, 42, 52)), (52, 34, -8, (42, 34, 44)), (-8, 66, -10, (52, 34, 44)), (24, 74, -16, (34, 26, 34)), (4, 30, 50, (34, 28, 30)), (-36, 8, 42, (38, 28, 32)), (42, 6, 46, (36, 24, 30))],
                [(-60, 35, 14, (26, 9, 24)), (-32, 61, 0, (30, 9, 26)), (14, 66, 14, (24, 9, 20)), (48, 52, -4, (24, 9, 24)), (54, 36, 24, (28, 9, 22)), (-8, 84, -8, (28, 9, 24)), (-2, 43, 38, (28, 9, 18)), (24, 88, -16, (18, 7, 18)),
                 (4, 46, 54, (20, 7, 16)), (-38, 23, 46, (22, 8, 18)), (42, 19, 50, (22, 7, 18)), (-82, 21, -10, (22, 7, 24)), (68, 26, -18, (24, 7, 24))], 21)


@T.model
def RainbowHillB():
    """a steeper one, about 110 x 100 x 90"""
    return hill("RainbowHillB", [(-28, 16, 12, (54, 54, 54)), (24, 16, 16, (56, 52, 52)), (-34, 14, -24, (48, 48, 46)), (18, 18, -28, (58, 56, 46)), (46, 8, -10, (32, 34, 40)), (-12, 50, 0, (50, 42, 46)), (22, 46, -6, (42, 38, 44)), (4, 80, -8, (38, 34, 36)),
                                 (-46, 6, 26, (34, 26, 30)), (6, 8, 42, (36, 30, 28))],
                [(-30, 44, 20, (26, 9, 24)), (28, 43, 24, (26, 9, 22)), (-14, 72, 6, (26, 9, 24)), (26, 66, 2, (22, 8, 24)), (4, 98, -8, (24, 9, 22)), (8, 24, 45, (24, 8, 18)), (-46, 20, 28, (22, 8, 18)), (48, 26, -8, (18, 7, 22))], 31)


@T.model
def RainbowTree():
    """a round block tree, 25 high; its crown takes the colour of the hill it stands on"""
    m = T.Set("RainbowTree", grow=1.3, least=300)
    m.add(S.lathe([(0, -2), (2.3, -2), (1.5, 3), (1.3, 11), (0, 12)], 7), "bark")
    heap(m, "tint", "TintCrown", [(0, 14, 0, (13, 10, 12)), (-4.2, 10.4, 2, (8, 7, 8)), (4.6, 11, -1.5, (8.5, 7.5, 9)), (.5, 21, .4, (8.6, 7.4, 8.4))], 5, 9, ((150, 152, 176), (226, 228, 240)))
    return m


@T.model
def RainbowBloom():
    """a clump of big flowers, 12 wide; the film lets it spring up"""
    m = T.Set("RainbowBloom", grow=1, least=100)
    heap(m, "leaf", "", [(-2.4, .5, .6, (6, 3.4, 5.4)), (2.6, .4, -.4, (5.6, 3, 5))], 3, 10, ((44, 116, 62), (96, 178, 74)), ((58, 134, 62), (122, 200, 84)))
    for i, (x, h, z, a) in enumerate(((-3.5, 5.6, 1.2, -10), (.3, 8, -.4, 2), (3.6, 4.9, 1.4, 11))):
        m.add(S.lathe([(0, -h / 2), (.45, -h / 2), (.4, h / 2), (0, h / 2)], 4), "leaf", (x - .5 * h * math.tan(math.radians(-a)), h / 2, z), (0, 0, -a))
        m.add(cush((3, 3.3, 3), .34).at((x, h + 1, z), (0, 20 * i, -a)), "tint", part="TintHead", tone=((186, 184, 206), (255, 255, 255)))
    return m


@T.model
def RainbowPeak():
    """a far mountain, 330 wide, 230 high"""
    m = T.Set("RainbowPeak", grow=1, reach=60)
    heap(m, "tint", "TintPeak", [(-104, 14, 10, (110, 90, 96)), (-20, 24, 24, (126, 110, 104)), (78, 16, 12, (116, 92, 100)), (-60, 70, -8, (104, 84, 88)), (32, 78, -8, (112, 92, 90)), (120, 40, -10, (72, 60, 70)), (-10, 132, -14, (88, 76, 76))], 41, 7,
         ((176, 182, 214), (236, 240, 252)), ((214, 218, 240), (255, 255, 255)))
    heap(m, "cloud", "Snow", [(-10, 180, -14, (64, 46, 60)), (-14, 206, -16, (36, 30, 36)), (-62, 114, -6, (66, 26, 62)), (34, 126, -4, (66, 24, 62))], 42, 9, **WHITE)
    return m


@T.model
def RainbowCloudA():
    """round block clouds; the film makes them slate before the rain is over"""
    m = T.Set("RainbowCloudA", grow=1.4, least=700, reach=20)
    heap(m, "tint", "TintCloud", [(-15, 0, 0, (12, 9, 11)), (-6, 2.4, 2, (13, 12, 12)), (4, 3, -1, (14, 13, 13)), (14, .6, 1, (13, 10, 12)), (22, -1.6, -1, (8, 6, 8)), (-1, -2, 5, (12, 7, 9)), (9, -2, 5.4, (10, 6, 8)), (0, 9.4, -1, (9, 8, 9)), (-10, -1.6, -5, (11, 7, 8)), (12, -1.4, -6, (11, 7, 8))], 51, 7,
         ((178, 180, 236), (218, 220, 252)), ((222, 226, 250), (255, 255, 255)))
    return m


@T.model
def RainbowCloudB():
    m = T.Set("RainbowCloudB", grow=1.4, least=500, reach=20)
    heap(m, "tint", "TintCloud", [(-8, 0, 0, (11, 8, 9)), (1, 2, 1, (13, 11, 11)), (10, -.4, 0, (10, 7, 9)), (3, -1.8, 5, (9, 6, 7)), (-3, -1.6, -4.6, (9, 6, 7)), (-1, 7.4, 0, (7, 6, 7))], 52, 7, ((178, 180, 236), (218, 220, 252)), ((222, 226, 250), (255, 255, 255)))
    return m


# ------------------------------------------------------------------------------------------------ rock and water

def strand(m, path, r, part="TintWater", tone=((176, 186, 214), (255, 255, 255)), up=(0, 0, 1), squash=.6, sides=6):
    m.add(S.tube(path, r, sides, squash, 100 if sides > 6 else 70, up=up), "tint" if part.startswith("Tint") else "foam", part=part, tone=tone)


def drop(m, at, out, tall, r):
    """a long round drop on a strand: a fall that is seen near is a heap of them, not a row of stripes. out = the side it bulges to"""
    out = np.array(out, float)
    strand(m, [at + UP * tall * k + out * r * b for k, b in ((.5, -.2), (.3, .2), (-.2, .35), (-.42, .3), (-.5, -.1))], [r * .2, r * .7, r, r * .8, r * .25], "TintWater", ((222, 236, 255), (255, 255, 255)), out, .75, 8)


@T.model
def RainbowGate():
    """the fall he rides through: a gate of rock over the slide, water off its brow. 0, 0, 0 = the slide's middle, he comes out toward -z"""
    m = T.Set("RainbowGate", grow=1, reach=40)
    for s in (1, -1):
        heap(m, "rock", "", [(s * 30, -66, 8, (30, 44, 34)), (s * 29, -26, 7, (27, 44, 31)), (s * 27, 12, 8, (23, 40, 28)), (s * 47, -48, 13, (28, 74, 30)), (s * 45, 4, 14, (23, 40, 26)), (s * 24, 38, 7, (24, 22, 26))], 61 + s, 4, r=.2, **ROCK)
    heap(m, "rock", "", [(-13, 40, 6, (24, 17, 26)), (9, 41, 7, (26, 19, 25)), (0, 34, 10, (30, 11, 18))], 64, 4, r=.2, **ROCK)
    heap(m, "tint", "TintGrass", [(-44, 28, 14, (25, 9, 27)), (-24, 51, 8, (26, 8, 27)), (0, 52, 9, (28, 8, 26)), (24, 51.6, 8, (25, 9, 27)), (45, 27, 15, (25, 8, 27))], 65, 3)
    rnd = np.random.default_rng(66)
    for i, x in enumerate(np.linspace(-15.5, 15.5, 8)):
        w, e = rnd.uniform(2.5, 3.2), rnd.uniform(-1.2, 1.2)
        strand(m, [(x, 50.5, 2), (x, 50, -7 + e), (x, 44, -11.5 + e), (x, 10, -13.6 + e), (x, -84, -15 + e)], [w * .8, w, w, w * 1.05, w * 1.3], "TintWater" if i % 3 else "Foam", ((150, 168, 206), (216, 228, 250)) if i % 3 else ((176, 208, 250), (230, 242, 255)), (0, .3, -1), sides=9)
        for y in (rnd.uniform(24, 40), rnd.uniform(-6, 14)):
            drop(m, np.array((x + rnd.uniform(-.8, .8), y, -13.4 + e + (44 - y) * .02)), (0, 0, -1), rnd.uniform(9, 15), w * rnd.uniform(.5, .72))
    heap(m, "foam", "Foam", [(-14, -84, -16, 14), (-2, -86, -20, 17), (11, -84, -16, 15), (20, -87, -12, 11), (-22, -87, -11, 11)], 67, 10, **WHITE)
    return m


@T.model
def RainbowWall():
    """a broad fall that hangs along the slide's left edge, so near that his hand runs through it; stands at the set's 0, 0, 0"""
    m = T.Set("RainbowWall", grow=1, reach=40)
    rnd = np.random.default_rng(71)
    a, b = WALL
    n = 27
    for i in range(n):
        s = a + (b - a) * (i + .5) / n
        p, d, _, _ = deck(s)
        left = np.cross(UP, d)
        left /= np.linalg.norm(left)
        q = p + left * (15.2 + rnd.uniform(-1.2, 1.2))
        end = 1 - abs(2 * (i + .5) / n - 1) ** 3                    # lower at both ends
        w = (b - a) / n * rnd.uniform(.54, .7)
        foam = i % 5 == 2
        strand(m, [q + left * 7 + UP * (30 + 16 * end), q + left * 1.5 + UP * (29 + 16 * end), q + UP * (22 + 14 * end), q - UP * 12, (*(q - left * 1.5)[[0]], 2, (q - left * 1.5)[2])], [w * .8, w, w, w * 1.05, w * 1.25], "Foam" if foam else "TintWater", ((176, 208, 250), (230, 242, 255)) if foam else ((150, 168, 206), (216, 228, 250)), -left, sides=9)
        for y in (rnd.uniform(-8, 19),):
            drop(m, q + UP * (y + 6 * end) - left * w * .3, -left, rnd.uniform(8, 14), w * rnd.uniform(.45, .7))
    face = lambda s: (lambda p, d: (p, np.cross(UP, d) / np.linalg.norm(np.cross(UP, d)), math.degrees(math.atan2(d[0], d[2]))))(*deck(s)[:2])     # noqa: E731
    for i, s in enumerate(np.linspace(a - 4, b + 4, 6)):
        p, left, turn = face(s)
        top = p[1] + 22 + 17 * (1 - abs(2 * i / 5 - 1) ** 3)
        c = p + left * 33
        m.add(cush((30 + rnd.uniform(0, 5), top + 6, 38), .16, 40), "rock", (c[0], top / 2 - 3, c[2]), (0, turn, 0), tone=((112, 104, 134), (196, 184, 186)))
        g = p + left * 37
        m.add(cush((30, 9, 40), .3), "tint", (g[0], top + 3, g[2]), (rnd.uniform(-3, 3), turn, rnd.uniform(-3, 3)), part="TintGrass", tone=((150, 154, 168), (255, 255, 255)))
    for i, s in enumerate(np.linspace(a + 6, b - 6, 7)):
        p, left, _ = face(s)
        q = p + left * 12
        m.add(cush(tuple(rnd.uniform(13, 18, 3)), .3), "foam", (q[0], 7, q[2]), tuple(rnd.uniform(-10, 10, 3)), part="Foam", tone=((214, 230, 255), (255, 255, 255)))
    return m


@T.model
def RainbowFall():
    """a fall at the valley's side, 100 high, 26 wide, it comes toward -z"""
    m = T.Set("RainbowFall", grow=1.3, least=500)
    for i, (x, w, e) in enumerate(((-9, 3.6, 0), (-3.6, 3.2, 1.4), (1.6, 3.4, -.4), (6.6, 3, 1), (11, 2.6, .2))):
        strand(m, [(x, 100, 9), (x, 99.6, 1 - e), (x, 93, -4 - e), (x, 50, -6 - e), (x * 1.1, 0, -8 - e)], [w * .8, w, w, w * 1.1, w * 1.4], "Foam" if i == 1 else "TintWater", up=(0, .3, -1))
    heap(m, "foam", "Foam", [(-10, 2, -10, 13), (0, 1, -13, 15), (11, 2, -10, 12)], 68, 10, **WHITE)
    return m


@T.model
def RainbowLedge():
    """the rock in the clouds he sits on: 0, 0, 0 = where the slide begins, it runs out toward -z; its top is the floor"""
    m = T.Set("RainbowLedge", grow=1.5, reach=40)
    heap(m, "rock", "", [(0, -12.5, 23, (38, 19, 40)), (-13, -33, 27, (32, 30, 40)), (13, -36, 25, (32, 34, 38)), (0, -68, 28, (54, 42, 50)), (-16, -108, 30, (44, 48, 54)), (18, -110, 30, (46, 50, 54)), (0, -152, 32, (82, 50, 70)),
                         (-24, 1, 40, (17, 26, 20)), (25, -3, 36, (16, 18, 22)), (-14, 8, 52, (20, 30, 16)), (12, 3, 54, (22, 20, 16))], 81, 4, r=.17, **ROCK)
    heap(m, "tint", "TintGrass", [(0, -1.7, 21, (37, 3.4, 37)), (-24, 15, 40, (17, 4, 20)), (25, 7, 36, (16, 4, 21)), (-14, 24, 52, (20, 5, 16)), (12, 14, 54, (22, 4, 16))], 82, 0, r=.4, wide=0)
    heap(m, "rock", "", [(-13.4, .6, 9, (4.4, 3.4, 4)), (-16, .4, 13, (3, 2.4, 3)), (14.6, .8, 12, (5, 4, 4.4))], 83, 12, r=.24, **ROCK)
    return m


@T.model
def RainbowPool():
    """what stands in the pool and round it; the water itself is the film's. All of it goes as far down as up, for the mirror. The middle stone's top: y = 1.2"""
    m = T.Set("RainbowPool", grow=1, reach=14)
    rnd = np.random.default_rng(91)
    for i in range(30):
        a = math.tau * i / 30
        e = rnd.uniform(11, 21)
        m.add(cush((e, rnd.uniform(5, 9), rnd.uniform(10, 14)), .3), "rock", (103 * math.sin(a), 0, 103 * math.cos(a)), (0, math.degrees(a), 0), tone=((150, 142, 166), (232, 222, 220)))
    stone = lambda x, z, r, h, t: m.add(S.lathe([(0, -h), (r * .8, -h), (r, -h * .45), (r, h * .45), (r * .8, h), (0, h)], 11, 40), "marble", (x, 0, z), (0, t, 0), tone=((186, 186, 214), (250, 246, 240)))     # noqa: E731
    stone(0, 0, 6.6, 1.2, 10)
    for x, z, r, t in ((13, -13, 4.2, 40), (25, -23, 4.6, 5), (38, -31, 3.9, 70), (52, -36, 4.8, 20), (67, -42, 4.3, 55), (82, -47, 5, 0)):
        stone(x, z, r, .9, t)
    for x, z, r, t in ((-34, -44, 5, 0), (-44, -36, 3.6, 60), (-58, -12, 4.6, 30), (30, 44, 4.6, 0), (43, 38, 3.4, 70), (-20, 62, 4.4, 20), (62, 8, 4, 0), (-66, 30, 4.8, 10), (4, -66, 4.4, 44), (-14, -72, 3.4, 0),
                       (17, 2, 3.8, 0), (41, 8, 4.6, 30), (15, 24, 4.2, 50), (38, 27, 3.2, 0), (17, 48, 4.4, 15), (42, -12, 3.4, 10)):          # leaves on the water
        m.add(S.lathe([(0, -.35), (r, -.3), (r, .3), (0, .35)], 9, 40, t), "leaf", (x, 0, z), tone=((70, 160, 84), (128, 214, 106)))
    for x, z, k in ((-34, -44, 0), (30, 44, 1), (-66, 30, 0), (62, 8, 1), (4, -66, 0), (-58, -12, 1), (41, 8, 0), (15, 24, 1), (17, 48, 0)):
        for j in range(5):
            a = math.tau * j / 5
            m.add(S.Solid(np.array(((-1.1, 0, 0), (1.1, 0, 0), (0, -.6, 0), (0, .6, 0), (0, 0, -1.3), (0, 0, 1.7))), OCTA, 90), "bloom", (x + 1.5 * math.sin(a), 1, z + 1.5 * math.cos(a)), (-34, math.degrees(a), 0), tone=(((255, 150, 190), (255, 214, 232)) if k else ((255, 214, 150), (255, 246, 214))))
        m.add(cush((1.3, 1.3, 1.3), .34), "gold2", (x, 1.4, z))
    for _ in range(90):                                             # glints on the water, all lying across the valley: the still pool has something that passes
        a, r, w, d = rnd.uniform(0, math.tau), 94 * math.sqrt(rnd.uniform(.01, 1)), rnd.uniform(1.4, 4.4), rnd.uniform(.22, .45)
        m.add(S.Solid(np.array(((-w, 0, 0), (w, 0, 0), (0, -.14, 0), (0, .14, 0), (0, 0, -d), (0, 0, d))), OCTA, 40), "foam", (r * math.sin(a), 0, r * math.cos(a)),
              (0, rnd.uniform(-9, 9), 0), tone=((214, 236, 255), (255, 255, 255)))
    return m


if __name__ == "__main__":
    T.run("Rainbow")
