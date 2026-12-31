"""wind_set (owner, 2026-12-23: "The models for the training still arent the best, try and rework them"): everything of the training's valley,
built with softkit after the pictures in References/M_Training_Models. The models of the day before (wind_tunnel.py) are in git (28519a4f).
    blender -b --factory-startup -t 4 -P tools/art/wind_set.py -- [Model ...] [views]
each model gets assets/models/WindTunnel/<Model>.glb + .json + .png (its picture); `python tools/soft_swap.py WindTunnel [Model ...]` installs them.
"views" renders qa/train-art/<Model>_<0-3>.jpg, "icons" instead makes the pictures for the screen (assets/ui/icon_train_*.png). In the game's axes, in studs: x right, y up, z toward the player, who looks to -Z."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402

import softkit as K  # noqa: E402
from softkit import Model, ball, hoop, lathe, loft, plate, prism, rbox, rounded, tube, turn, wing  # noqa: E402,F401

OUT = os.path.join(K.ROOT, "assets", "models", "WindTunnel")
QA = os.path.join(K.ROOT, "qa", "train-art")
OPEN = {"GateSize": (10, 16.6), "GateSpeed": (10, 16.6), "GateGlide": (10, 16.6)}   # what stays free: width and height


def mix(a, b, u):
    return tuple(x + (y - x) * u for x, y in zip(a, b))


def heap(m, seed, spots, low=None, high=None, part="", tilt=7, foot=((172, 172, 240), (214, 216, 255)), head=((214, 218, 252), (255, 255, 255)), k=.27):
    """cubes of cloud, round as cushions, none in line with the next: white at the top of the heap, violet at its foot. foot, head = the two tones of the
    lowest and of the highest cube"""
    r = np.random.default_rng(seed)
    ys = [q[1] for q in spots]
    low, high = min(ys) if low is None else low, max(ys) if high is None else high
    for x, y, z, e in spots:
        size = np.array(e if isinstance(e, tuple) else (e, e, e), float) * r.uniform(.93, 1.1, 3)
        u = min(max((y - low) / max(high - low, 1e-6), 0), 1) ** .8
        m.add(rbox(size, k * float(size.min()), 1), "cloud", (x, y, z), tuple(r.uniform(-tilt, tilt, 3)), part=part, tone=(mix(foot[0], head[0], u), mix(foot[1], head[1], u)))


# ------------------------------------------------------------------------------------------------ the three gates, one family

def frame(m, col):
    """two fat posts with cut edges on plinths, a heavy beam of three stones, a heap of cloud under them; open 10 x 16.6, 16.9 wide"""
    for s in (1, -1):
        m.add(prism(3.4, 13, 3.8, .64), col, (s * 6.6, .5, 0))
        m.add(prism(3.85, 1.75, 4.3, .74, .16), "ivory", (s * 6.5, -5.8, 0))
        m.add(prism(3.85, 1.75, 4.3, .74, .16), "ivory", (s * 6.5, 6.75, 0))
        m.add(prism(4.2, 3.7, 5.1, .74, .2, .94), col, (s * 6.33, -8.5, 0))
    top = rounded([(-5.6, 7.6), (-4.6, 7.6), (-3.0, 8.35), (3.0, 8.35), (4.6, 7.6), (5.6, 7.6), (5.6, 11.5), (3.4, 12.7), (-3.4, 12.7), (-5.6, 11.5)], .3, 1)
    m.add(plate(top, 4.3, .45, 1), col)
    for s in (1, -1):                                               # the outer stones are thicker than the middle one
        m.add(plate(rounded([(s * 8.45, 7.5), (s * 4.7, 7.5), (s * 4.05, 12.4), (s * 5.4, 12.5), (s * 8.45, 10.8)], .4, 1), 5.1, .5, 1), col)
    heap(m, 5, [(-6.9, -11.9, .6, 4.9), (6.9, -12.1, 0, 4.8), (-2.5, -11.7, 1.8, 5.6), (2.6, -13.3, 2.6, 5.2), (.2, -11.2, -1.6, 4.6), (5.6, -14.9, 1.6, 3.2), (-5.6, -15.1, 1.8, 3.3),
                (-4.4, -12.3, -2.7, 4.4), (4.2, -12.0, -2.9, 4.6), (-.8, -16.1, .6, 3.9), (8.1, -10.3, 2.6, 2.5), (-8.3, -10.5, 2.8, 2.4), (2.9, -17.3, .2, 2.7), (-3.2, -17.7, -.2, 2.3), (0, -14.3, -2.8, 3.6)])


def GateSize():
    m = Model("GateSize")
    frame(m, "gold")
    for s in (1, -1):
        m.group(wing(9.2, ("gold",), "gold", "gold", deep=.13), (s * .35, 14.3, 0), mirror=s < 0)
    m.add(rbox((2.6, 2.4, 3.4), .6), "gold", (0, 12.7, 0))
    return m


def upper(x):
    """the shoe's cross-section at x: foot, top, half its width"""
    X = (-4.6, -4.3, -3.4, -2.0, -.6, .8, 2.2, 3.6, 4.8, 5.6, 5.95)
    lo = (1.0, .9, .9, .9, .9, .9, .9, .9, .9, 1.0, 1.4)
    hi = (3.4, 5.0, 5.7, 5.7, 5.2, 4.45, 3.85, 3.5, 3.05, 2.45, 1.7)
    w = (1.0, 1.65, 1.95, 1.95, 1.95, 2.05, 2.25, 2.35, 2.1, 1.45, .5)
    return tuple(float(np.interp(x, X, k)) for k in (lo, hi, w))


def slice_(x, grow=0.0, n=14, lean=0.0):
    lo, hi, w = upper(x)
    ring = []
    for j in range(n):
        a = math.tau * j / n
        c, d = math.cos(a), math.sin(a)
        q = (abs(c) ** 2.6 + abs(d) ** 2.6) ** (-1 / 2.6)
        y = (lo + hi) / 2 + q * d * ((hi - lo) / 2 + grow)
        ring.append((x + lean * (y - lo), y, -q * c * (w + grow) * (1 if d < .3 else .88)))
    return ring


def closed(rings, soft=70):
    s = loft(rings, soft)
    return s if K._volume(s) > 0 else K.Solid(s.v, [q[::-1] for q in s.f], soft)


def shoe(m, at, rot, k=1.0):
    """a fat sneaker, its toe to +x, 11 long, its sole on y 0"""
    R = turn(*rot)

    def put(s, paint, pos=(0, 0, 0), r=(0, 0, 0)):
        m.add(s.at(pos, r).at(k=k), paint, at, R, up=R @ (0, 1, 0))
    put(closed([slice_(x) for x in (-4.6, -4.3, -3.4, -2.0, -.6, .8, 2.2, 3.6, 4.8, 5.6, 5.95)]), "violet")
    ring = [(-2.55 + 1.9 * math.cos(t), 5.95 - .5 * math.cos(t), 1.5 * math.sin(t)) for t in (math.tau * i / 14 for i in range(14))]
    put(tube(ring, .68, 8, 1, up=(0, 1, 0), closed=True), "violet")                                                      # the collar round the foot, dark inside
    put(lathe([(0, -.4), (1.0, -.4), (1.0, .3), (0, .3)], 14).bent(lambda v: v * (1.7, 1, 1.3)), "navy", (-2.55, 5.45, 0), (0, 0, -14))
    put(rbox((1.0, 2.8, 2.1), .42), "ivory", (-.55, 5.9, 0), (0, 0, 22))                                             # the tongue
    foot = [(-5.0, 0), (-4.7, 1.6), (-3.2, 2.3), (-.6, 2.25), (1.6, 2.5), (3.8, 2.75), (5.6, 2.2), (6.5, .9), (6.5, -.9), (5.6, -2.2), (3.8, -2.75), (1.6, -2.5), (-.6, -2.25), (-3.2, -2.3), (-4.7, -1.6)]
    put(plate(rounded(foot, 1.3, 2), 1.7, .55).at(rot=(-90, 0, 0)), "ivory", (0, .85, 0))
    for x0, x1 in ((-.15, 1.05), (1.75, 2.85)):                                                                       # two broad straps over the instep
        put(closed([slice_(x0 + .02, .02, lean=-.18), slice_(x0 + .06, .24, lean=-.18), slice_(x0 + .24, .36, lean=-.18), slice_(x1 - .24, .36, lean=-.18), slice_(x1 - .06, .24, lean=-.18), slice_(x1 - .02, .02, lean=-.18)]), "ivory")


def GateSpeed():
    m = Model("GateSpeed")
    frame(m, "violet")
    shoe(m, (-.5, 12.1, .3), (8, -60, 0), 1.16)
    for s in (1, -1):                                               # white wings with a violet rim
        m.group(wing(6.6, ("cloud",), "cloud", "cloud", (4, 3), .15, rim="violet"), (s * 1.6, 16.6, -1.6), mirror=s < 0)
    return m


def watch(m, at=(0, 0, 0), k=1.0, wings=True):
    """a fat stopwatch 10 across, its face to both sides, two wings"""
    def put(s, paint, pos=(0, 0, 0), r=(0, 0, 0), **kw):
        m.add(s.at(pos, r).at(k=k), paint, at, **kw)
    put(hoop([(5.0, -1.2), (5.0, 1.2), (4.75, 1.65), (4.25, 1.8), (3.85, 1.6), (3.7, 1.0), (3.7, -1.0), (3.85, -1.6), (4.25, -1.8), (4.75, -1.65)], 40, 55), "blue")
    put(lathe([(0, -.9), (3.9, -.9), (3.9, .9), (0, .9)], 40, 40).at(rot=(90, 0, 0)), "ivory")
    for s in (1, -1):
        for i in range(4):
            a = math.pi / 2 * i
            put(rbox((.6, 1.0, .5), .18), "blue", (2.9 * math.sin(a), 2.9 * math.cos(a), s * 1.0), (0, 0, -90 * i))
        put(tube([(0, 0, 0), (1.15, 1.35, 0), (1.9, 2.25, 0)], [.46, .42, .34], 8, .9), "blue", (0, 0, s * 1.1))
        put(lathe([(0, -.3), (.85, -.3), (.92, 0), (.74, .34), (0, .4)], 16).at(rot=(90 * s, 0, 0)), "blue", (0, 0, s * 1.1))
    put(rbox((1.6, 1.5, 1.7), .32), "ivory", (0, 5.4, 0))
    put(lathe([(0, -.8), (1.6, -.8), (1.9, -.5), (1.9, .5), (1.6, .8), (0, .84)], 20), "blue", (0, 6.65, 0))
    put(rbox((1.4, 1.6, 1.6), .36), "blue", (5.3 * math.sin(math.radians(40)), 5.3 * math.cos(math.radians(40)), 0), (0, 0, -40))
    if wings:
        for s in (1, -1):
            for w, p in wing(5.4, ("cloud",), "cloud", "cloud", (4, 3), .15, rim="blue"):
                put(w if s > 0 else w.mirror(), p, (s * 4.35, -.5, 0))


def GateGlide():
    m = Model("GateGlide")
    frame(m, "blue")
    watch(m, (0, 16.6, 0), 1.0)
    return m


# ------------------------------------------------------------------------------------------------ what comes along the way

def Coin():
    """6 across: a fat golden rim, a blue face, a white wing on both sides: the blue wing is Wing Power everywhere, gold alone is money (2026-12-31)"""
    m = Model("Coin")
    m.add(hoop([(3.0, -.6), (3.0, .6), (2.78, .9), (2.44, .9), (2.24, .56), (2.24, -.56), (2.44, -.9), (2.78, -.9)], 28, 40), "gold2")
    m.add(lathe([(0, -.5), (2.4, -.5), (2.4, .5), (0, .5)], 28, 40).at(rot=(90, 0, 0)), "blue", tone=((16, 84, 214), (52, 150, 255)))
    H = 2.9
    m.group(wing(H, ("cloud",), "cloud", "cloud", (5, 0), wide=1.16, tilt=5, edge=.04, thick=(1.5 / H, 0, 1.86 / H), lean=-22, fine=3), (-1.0, -1.15, 0))
    return m


def GateLock():
    """a fat padlock 9 high with two small wings, the same from behind"""
    m = Model("GateLock")
    body = rounded([(-3.3, -3.9), (3.3, -3.9), (3.3, 1.5), (-3.3, 1.5)], 1.0, 2)
    m.add(plate(body, 3.4, .62, 2), "gold")
    for s in (1, -1):
        m.add(rbox((.9, 2.4, 2.2), .24), "amber", (s * 3.35, -1.3, 0))
        m.add(rbox((1.5, .9, 2.0), .3), "steel", (s * 1.75, 1.5, 0))
    arch = [(-1.75, 1.2, 0), (-1.75, 2.6, 0)] + [(1.75 * -math.cos(t), 2.6 + 1.75 * math.sin(t), 0) for t in np.linspace(.35, math.pi - .35, 6)] + [(1.75, 2.6, 0), (1.75, 1.2, 0)]
    m.add(tube(arch, .62, 8), "steel")
    hole = [(1.0 * math.sin(t), -.55 + 1.0 * math.cos(t)) for t in np.linspace(-2.55, 2.55, 12)] + [(1.0, -3.0), (-1.0, -3.0)]
    m.add(plate(hole, 3.62, .1, 1), "navy")
    for s in (1, -1):
        m.group(wing(4.4, ("cloud",), "cloud", "cloud", (4, 3), .15, lean=-10, fine=4), (s * 3.2, -1.7, 0), mirror=s < 0)
    return m


def StormPuff():
    """a storm cloud that is cross with him, 12 wide: dark cubes, burning eyes, three bolts under it"""
    m = Model("StormPuff")
    r = np.random.default_rng(4)
    for x, y, z, k in ((0, .9, .2, 6.1), (-3.5, .5, .1, 4.4), (3.6, .4, 0, 4.5), (-1.7, 3.5, -.7, 4.1), (2.0, 3.2, -.6, 3.8), (-4.9, -.6, -.8, 2.9), (5.0, -.7, -.8, 2.8), (-2.8, -1.4, 1.5, 2.5), (2.9, -1.5, 1.4, 2.6),
                       (0, .6, -2.4, 4.8), (-3.2, 2.6, -2.0, 3.2), (3.7, 2.4, -2.0, 3.0), (.3, 4.8, -1.8, 2.8)):
        m.add(rbox(k * r.uniform(.94, 1.08, 3) * (1, .92, 1), .22 * k, 2), "storm", (x, y, z), tuple(r.uniform(-7, 7, 3) * (k < 6)))
    for s in (1, -1):
        m.add(rbox((3.0, 1.25, 1.7), .42), "storm", (s * 1.45, 2.42, 3.0), (10, 0, s * 20))                           # the brows
        eye = [(s * .42, .0), (s * 2.35, .92), (s * 2.3, -.1), (s * 1.7, -.8), (s * .85, -.8)]
        m.add(plate(rounded(eye, .22, 1), 1.0, .2, 1), "volt", (0, .95, 3.3), part="_Glow", keep=True)
    zig = [(-.1, 1.7), (1.25, 1.7), (.5, .35), (1.2, .35), (-.75, -2.3), (-.15, -.4), (-.95, -.4)]
    for x, y, z, k in ((0, -3.0, .8, 1.5), (-3.4, -2.4, .2, 1.02), (3.5, -2.5, .1, 1.02)):
        m.add(plate(rounded(zig, .08, 1), .9, .2, 1).at(k=k), "volt", (x, y, z))
    return m


def Ring():
    """a marble ring round the whole valley with golden clasps, open to a radius of 34; a strip of light runs along its inside, in the gear's colour"""
    m = Model("Ring")
    R, w, d = 36.5, 2.3, 2.9
    loop = []
    for j in range(12):
        a = math.tau * (j + .5) / 12
        c, q = math.cos(a), math.sin(a)
        k = (abs(c) ** 3 + abs(q) ** 3) ** (-1 / 3)
        loop.append((R + w * k * c, d * k * q))
    m.add(hoop(loop, 72, 55), "cloud", part="_Tint", tone=((214, 220, 246), (255, 255, 255)))
    m.add(hoop([(34.0, -.7), (34.5, -.7), (34.5, .7), (34.0, .7)], 72, 50), "cloud", part="_Glow", keep=True)
    for a in (0, 45, -45, 90, -90):
        big = a == 0
        T = turn(0, 0, -a)
        s = plate(rounded([(-4.0, -3.3), (4.0, -3.3), (4.0, 3.3), (-4.0, 3.3)], 1.1, 1), 7.6, .9, 1).at(k=1.2 if big else 1)
        m.add(s, "gold", T @ np.array((0, R, 0)), T, up=T @ np.array((0, 1, 0)))
        if big:
            m.add(lathe([(0, -5.0), (1.5, -5.0), (2.3, -4.6), (2.3, 4.6), (1.5, 5.0), (0, 5.0)], 14, 40).at(rot=(90, 0, 0)), "sky", (0, R, 0))
            for q in (1, -1):
                m.group(wing(15.5, ("gold2",), "gold2", "gold", (5, 4), .13, fine=4, wide=1.12), (q * 3.2, R - 1.0, 0), mirror=q < 0)
    return m


# ------------------------------------------------------------------------------------------------ the valley. x runs from its middle outward, so that a piece
# stands on the right side as it is drawn and on the left one turned half round: its light comes from the middle of the valley and is the same from the front and
# from behind

def Floor(name, seed):
    """120 wide, 60 long: cubes of cloud, higher and lower like the keys of a piano, their tops at y 0 at the most; the other one lies at both of its ends"""
    m = Model(name)
    r = np.random.default_rng(seed)
    m.add(rbox((120, 5, 60), .1), "deep", (0, -16, 0))
    for row in range(5):
        z = -24 + 12 * row
        x = -58 + (row % 2) * 6 + r.uniform(-1.5, 1.5)
        while x < 58:
            mid = abs(x) < 27
            k = r.uniform(12, 16.5) if mid else r.uniform(15, 20)
            top = r.uniform(-7, 0) if mid else r.uniform(-4, 5)
            deep = r.uniform(12.5, 16)
            u = (top + 7) / 9
            m.add(rbox((k, 16, deep), 3.3, 1), "floor", (x + r.uniform(-.8, .8), top - 8, z + r.uniform(-1.8, 1.8)), (r.uniform(-3, 3), r.uniform(-10, 10), r.uniform(-3, 3)),
                  tone=(mix((130, 142, 236), (160, 174, 248), u), mix((206, 216, 252), (248, 250, 255), u)))
            x += k * r.uniform(.8, .92)
    return m


def Bank(name, seed):
    """a wall of cloud 66 long in four great steps up to 50, its foot at x 0"""
    m = Model(name)
    r = np.random.default_rng(seed)
    spots = []
    for x, top, k, n in ((3.5, 6, 12, 5), (10, 16, 16, 4), (19.5, 28, 20, 4), (31, 40, 25, 3), (43, 50, 28, 3)):
        z0 = r.uniform(-4, 4)
        for i in range(n):
            e = k * r.uniform(.86, 1.14)
            size = np.array((e, e * r.uniform(1.0, 1.35), 66 / n * r.uniform(1.02, 1.22)))
            z = -33 + 66 / n * (i + .5) + z0 * (.5 if n > 3 else .3)
            spots.append((x + r.uniform(-1.8, 1.8), top + r.uniform(-3.2, 3.2) - size[1] / 2, z, tuple(size)))
        for _ in range(3):                                          # small ones lie on the steps
            e = k * r.uniform(.34, .5)
            spots.append((x - k * .42 + r.uniform(-1, 1), top - k * .52 + r.uniform(-1, 3), r.uniform(-28, 28), e))
    spots.append((26, 10, 0, (30, 40, 62)))                         # what is behind them
    heap(m, seed + 50, spots, 0, 44, tilt=5, foot=((150, 154, 232), (196, 204, 250)), head=((206, 212, 252), (255, 255, 255)), k=.24)
    return m


def Puff():
    """a piece of the bank of cloud he flies through at a gust, 42 wide and round, for it is turned in every way"""
    m = Model("Puff")
    r = np.random.default_rng(12)
    spots = [(0, 0, 0, (27, 25, 19))]
    for i in range(8):
        a = math.tau * (i + r.uniform(-.2, .2)) / 8
        spots.append((14.5 * math.cos(a), 12.5 * math.sin(a), r.uniform(-3, 3), r.uniform(12.5, 16.5)))
    for x, y, z in ((-7, 5, 9), (7, 6, 8), (1, -6, 9.5), (6, -5, -9), (-6, -4, -8.5), (0, 7, -9)):
        spots.append((x, y, z, r.uniform(10.5, 13.5)))
    heap(m, 5, spots, -14, 14, foot=((176, 180, 242), (212, 218, 254)), head=((214, 220, 253), (255, 255, 255)), k=.27)
    return m


def Tower(name, seed):
    """a cumulus some 90 wide that stands far behind the walls, its middle at the foot"""
    m = Model(name)
    r = np.random.default_rng(seed)
    spots = [(0, 14, 0, (48, 40, 32)), (0, 34, 0, (26, 24, 20))]
    for y, rx, rz, e, n in ((0, 37, 19, 23, 10), (15, 30, 16, 22, 8), (29, 20, 12, 20, 6), (42, 10, 7, 17, 4), (53, 2, 0, 13, 1)):
        t = r.uniform(0, 6)
        for i in range(n):
            a = t + math.tau * (i + r.uniform(-.2, .2)) / n
            spots.append((rx * math.cos(a), y + r.uniform(-3.5, 3.5), rz * math.sin(a), e * r.uniform(.78, 1.2)))
    heap(m, seed + 9, spots, 0, 50, tilt=6, foot=((158, 162, 236), (200, 208, 252)), head=((210, 216, 252), (255, 255, 255)), k=.25)
    return m


# ------------------------------------------------------------------------------------------------ islands in the walls of cloud: the world of the gods beside
# his way. Their ground is y 0, the middle of the valley lies to -x; temple and statue look the same from the front and from behind

def ground(m, rx, rz, deep, seed, fall=None):
    """an island: grass that hangs over its edge, bushes at its rim, rock that runs to a point below; fall = z where water falls off it toward the valley"""
    r = np.random.default_rng(seed)
    out = []
    for i in range(18):
        a = math.tau * i / 18
        k = 1 + .07 * math.sin(3 * a + seed) + r.uniform(-.05, .05)
        out.append((rx * k * math.cos(a), rz * k * math.sin(a)))
    m.add(plate(rounded(out, 1.2, 1), 2.4, .9, 2).at(rot=(-90, 0, 0)), "grass", (0, -1.2, 0))
    for i in range(16):                                             # its fringe
        a = math.tau * (i + r.uniform(-.3, .3)) / 16
        w, h = r.uniform(3.0, 4.6), r.uniform(2.2, 4.2)
        m.add(rbox((w, h, 1.5), .7, 1), "grass", (rx * 1.0 * math.cos(a), -1.6 - h * .3, rz * 1.0 * math.sin(a)), (0, 90 - math.degrees(a), 0))
    rings = []
    for y, k in ((-1.4, .97), (-deep * .28, .9), (-deep * .55, .66), (-deep * .8, .38), (-deep, .1)):
        o = [(rx * k * (1 + r.uniform(-.1, .1)) * math.cos(math.tau * j / 11), y + r.uniform(-.8, .8) * (k < .95), -rz * k * (1 + r.uniform(-.1, .1)) * math.sin(math.tau * j / 11)) for j in range(11)]
        rings.append(o)
    s = loft(rings[::-1], 22)
    m.add(s if K._volume(s) > 0 else K.Solid(s.v, [q[::-1] for q in s.f], 22), "rock")
    if fall is not None:
        water(m, -rx * 1.02, fall, 5.0, deep + 13)


def water(m, x, z, w, h):
    """a fall of water in round strands, some of which end sooner, foam at its head and its foot"""
    for dz, ww, p, e, far in ((0, .3, "foam", 1, .45), (-.25, .26, "water", 1, .2), (.27, .27, "water", 1, .25), (-.44, .2, "foam", .94, 0), (.45, .18, "sky", .9, 0), (.13, .12, "sky", .62, .8), (-.13, .1, "foam", .45, .75)):
        q = z + dz * w
        path = [(x + 3.0, .1, q), (x + .4, .2, q), (x - .9 - far, -.7, q), (x - 1.35 - far, -3.0, q), (x - 1.5 - far, -h * .5 * e, q), (x - 1.6 - far, -h * e, q)]
        m.add(tube(path, [ww * w * k * .56 for k in (.7, .9, 1, 1, 1.08, 1.2 if e == 1 else .5)], 7, .62, 60, up=(-1, .35, 0)), p)
    heap(m, 3, [(x - 1.6, -h + .4, z, 3.4), (x - 2.0, -h - .2, z + 2.4, 2.8), (x - 1.9, -h, z - 2.4, 3.0), (x - 3.6, -h - .4, z + .8, 2.6), (x + .4, -h - .4, z - 1.2, 3.0)], head=((226, 240, 255), (255, 255, 255)), foot=((214, 232, 255), (250, 253, 255)))


def bush(m, x, z, k, seed, y=0.0):
    r = np.random.default_rng(seed)
    for dx, dy, dz, e in ((0, .35, 0, 1), (-.62, .2, .2, .72), (.6, .22, -.15, .76), (.05, .24, .6, .66), (-.1, .8, -.1, .62)):
        m.add(rbox(e * k * r.uniform(.92, 1.08, 3), .33 * e * k, 1), "leaf", (x + dx * k, y + dy * k, z + dz * k), tuple(r.uniform(-14, 14, 3)))


def cypress(m, x, z, h, y=0.0):
    m.add(lathe([(0, -.4), (.5, -.4), (.42, h * .16)], 6), "bark", (x, y, z))
    m.add(lathe([(0, 0), (h * .13, h * .02), (h * .19, h * .2), (h * .155, h * .52), (h * .07, h * .82), (0, h * .92)], 9, 70), "leaf", (x, y + h * .1, z), (3, 20, -2))


def column(m, x, y, z, h, w=1.0, cut=None, paint="ivory", rot=(0, 0, 0), up=(0, 1, 0), cap=None):
    """a fluted column h high; cut = broken off, its end slanted by so many degrees; cap = another paint for its capital"""
    R = turn(*rot)

    def put(s, py, paint=paint):
        m.add(s, paint, np.array((x, y, z)) + R @ np.array((0, py, 0)), R, up=R @ np.array(up, float))
    put(rbox((2.5 * w, .8 * w, 2.5 * w), .2 * w), .4 * w)
    put(lathe([(0, -.35 * w), (1.0 * w, -.35 * w), (1.18 * w, 0), (1.0 * w, .35 * w), (0, .35 * w)], 12), 1.1 * w)
    n = 20
    a, b = 1.3 * w, h - (0 if cut else 1.5 * w)
    rings = []
    for q, k in ((a, 1.0), ((a + b) / 2, .97), (b, .86)):
        ring = [(w * k * (.92 if j % 2 else .8) * math.sin(math.tau * j / n), q, w * k * (.92 if j % 2 else .8) * math.cos(math.tau * j / n)) for j in range(n)]
        if cut and q == b:
            ring = [(u, v + math.tan(math.radians(cut)) * u + .22 * w * math.sin(5 * t), t) for u, v, t in ring]
        rings.append(ring)
    put(loft(rings, 32), 0)
    if not cut:
        put(lathe([(0, -.45 * w), (.82 * w, -.45 * w), (1.2 * w, .3 * w), (0, .3 * w)], 12), h - 1.2 * w, cap or paint)
        put(rbox((2.6 * w, .7 * w, 2.6 * w), .18 * w), h - .35 * w)


def IsleTemple():
    m = Model("IsleTemple")
    ground(m, 14, 13, 17, 2, fall=5.5)
    for i, (a, b) in enumerate(((17.5, 15.5), (15.6, 13.6), (13.7, 11.7))):
        m.add(rbox((a, 1.0, b), .26), "ivory", (.8, .45 + .85 * i, -.6))
    for sx in (-1, 1):
        for k in range(4):
            column(m, .8 + sx * 5.2, 2.6, -.6 - 4.4 + 2.95 * k, 8.4, .92, cap="gold")
    for z in (-4.4, 4.45):
        for x in (-1.75, 1.75):
            column(m, .8 + x, 2.6, -.6 + z, 8.4, .92, cap="gold")
    m.add(rbox((7.4, 7.6, 5.4), .3), "marble", (.8, 6.4, -.6), tone=((176, 180, 224), (214, 216, 244)))                 # the room of the god
    m.add(rbox((13.6, 1.5, 11.8), .3), "ivory", (.8, 11.6, -.6))
    m.add(rbox((14.5, .9, 12.7), .28), "ivory", (.8, 12.7, -.6))
    gable = rounded([(-6.9, 0), (6.9, 0), (0, 3.7)], .22, 1)
    m.add(plate(gable, 12.3, .3, 1), "ivory", (.8, 13.0, -.6))
    a = math.degrees(math.atan2(3.7, 7.0))
    for s in (1, -1):                                               # blue tiles, so that it stands out from the white behind it
        for i in range(6):
            m.add(rbox((8.9, .95, 2.3), .3), "blue", (.8 + s * 3.95, 15.35, -.6 - 5.75 + 2.3 * i), (0, 0, -s * a))
    m.add(rbox((1.5, 1.2, 14.2), .4), "gold", (.8, 17.55, -.6))
    for s in (1, -1):
        m.add(plate([(-4.6, 0), (4.6, 0), (0, 2.3)], .3, .1, 1), "gold", (.8, 13.45, -.6 + s * 6.12))
        m.add(rbox((1.9, 1.9, 1.5), .45), "gold2", (.8, 18.0, -.6 + s * 6.5), (0, 0, 45))
    for x, z, k, q in ((-10.4, -5, 3.4, 1), (-9.6, 10.0, 3.0, 2), (11.4, 6.4, 3.6, 3), (9.6, -10, 3.2, 4), (-3, 10.6, 2.4, 5)):
        bush(m, x, z, k, q)
    cypress(m, 11.4, 1.0, 10)
    cypress(m, -11.0, 0.2, 7.6)
    return m


def IsleRuin():
    """columns that time has broken"""
    m = Model("IsleRuin")
    ground(m, 11.5, 10.5, 14, 5)
    m.add(rbox((12.5, 1.1, 10.5), .3), "ivory", (.5, .4, 0), (0, 8, 0))
    column(m, -3.4, .9, -2.0, 12.5, 1.25, cap="gold")
    m.add(lathe([(0, 0), (1.0, 0), (1.75, .75), (1.95, 1.4), (1.6, 1.4), (0, 1.0)], 12), "gold", (-3.4, 13.4, -2.0))      # a bowl of fire on it
    for dx, dz, h, w in ((0, 0, 3.4, 1.25), (.75, .3, 2.2, .85), (-.7, -.2, 2.4, .9), (.1, -.7, 1.9, .8)):
        m.add(lathe([(0, 0), (w * .8, h * .12), (w, h * .32), (w * .62, h * .62), (0, h)], 8, 60), "flame" if h > 3 else "volt", (-3.4 + dx, 14.2, -2.0 + dz), (0, 0, -8 * dx))
    column(m, 2.9, .9, -2.9, 8.2, 1.25, cut=24)
    column(m, 4.6, .9, 3.0, 5.0, 1.25, cut=-20)
    m.add(rbox((7.4, 1.6, 2.7), .34), "ivory", (-.5, 1.7, 7.2), (0, 14, 5))                                               # a fallen beam
    R = (0, 24, 90)
    column(m, 3.4, 2.1, 4.9, 8.0, 1.15, cut=14, rot=R)
    for x, z, k, q in ((-8.0, 3.4, 3.4, 1), (8.6, -4.2, 3.2, 2), (-6.4, -6.6, 2.8, 3), (7.8, 6.2, 2.4, 6)):
        bush(m, x, z, k, q)
    for i, t in enumerate(np.linspace(0, 1, 9)):                                                                         # ivy up the tall one
        a = 1.2 + 5.2 * t
        m.add(rbox((1.0, 1.0, .8), .3), "leaf", (-3.4 + 1.25 * math.sin(a), 1.8 + 9.4 * t, -2.0 + 1.25 * math.cos(a)), (0, math.degrees(a), 20 * (i % 3)))
    cypress(m, -8.2, -2.4, 9)
    return m


def IsleArch():
    m = Model("IsleArch")
    ground(m, 13, 9.5, 15, 7)
    m.add(rbox((17.5, 1.0, 7.4), .3), "ivory", (0, .4, 0))
    for s in (1, -1):
        for i in range(4):
            m.add(rbox((4.4 - .1 * (i % 2), 2.3, 4.4), .32), "ivory", (s * 5.9, 1.9 + 2.2 * i, 0), (0, (i % 2) * 2 - 1, 0))
        m.add(rbox((5.2, .9, 5.2), .24), "gold", (s * 5.9, 10.2, 0))
    n = 9
    for i in range(n):                                                                                                  # the stones of the arch
        a = math.pi * (i + .5) / n
        p = np.array((-5.4 * math.cos(a), 10.4 + 5.0 * math.sin(a), 0))
        k = 1.2 if i == n // 2 else 1
        m.add(rbox((2.15 * k, 2.8 * k, 4.4 * k), .28), "gold" if i == n // 2 else "ivory", p, (0, 0, 90 - math.degrees(a)))
    m.add(rbox((17.4, 1.5, 5.4), .32), "ivory", (0, 17.6, 0))
    m.add(rbox((18.6, 1.0, 6.4), .28), "gold", (0, 18.8, 0))
    for s in (1, -1):
        m.add(rbox((4.2, 6.2, 3.7), .3), "ivory", (s * 6.2, 13.9, 0))
    path = [(8.5, 19.4), (8.6, 17.4), (7.6, 15.4), (8.1, 13.2), (7.3, 11.0), (7.9, 8.8), (7.2, 6.6), (7.9, 4.4), (7.4, 2.4)]
    for i, (x, y) in enumerate(path):                                                                                    # ivy on both faces of one side
        for s in (1, -1):
            m.add(rbox((1.6, 1.9, .9), .36), "leaf", (x - .4, y, s * 2.4), (0, 0, 34 * (i % 3) - 30))
    for x, z, k, q in ((-9.8, 4.4, 3.2, 1), (10.4, 3.6, 3.4, 2), (-10.0, -4.6, 2.9, 3), (10.0, -5.0, 2.8, 4)):
        bush(m, x, z, k, q)
    return m


def IsleTree():
    """a tree in pink bloom, like the ones in the film of the pets"""
    m = Model("IsleTree")
    ground(m, 9.5, 9, 13, 4, fall=-2.5)
    m.add(tube([(0, -1, 0), (.3, 2, 0), (-.4, 4.6, .2), (.5, 7.2, 0), (.2, 9.6, 0)], [1.7, 1.15, .95, .9, .6], 9), "bark")
    m.add(tube([(-.2, 4.8, .2), (-2.6, 7.0, .8), (-4.0, 8.8, 1.0)], [.7, .55, .4], 7), "bark")
    m.add(tube([(.3, 6.0, 0), (2.8, 7.6, -.8), (4.2, 9.2, -1.2)], [.65, .5, .4], 7), "bark")
    r = np.random.default_rng(2)
    for x, y, z, k in ((0, 12.0, 0, 7.4), (-4.4, 10.2, 1.2, 5.6), (4.6, 10.6, -1.0, 5.8), (-1.6, 10.2, -4.2, 5.0), (1.8, 10.0, 4.3, 5.2), (-2.6, 14.4, -.6, 4.8), (2.6, 14.6, .8, 4.6), (-5.8, 8.4, -1.8, 3.4), (6.2, 8.8, 1.8, 3.4), (.2, 16.4, 0, 3.4)):
        m.add(rbox(k * r.uniform(.94, 1.06, 3) * (1, .86, 1), .3 * k, 1), "bloom", (x, y, z), tuple(r.uniform(-9, 9, 3)))
    for x, z, k, q in ((-6.4, 3.4, 2.6, 1), (6.4, -2.4, 2.8, 2), (3.4, 6.4, 2.2, 3)):
        bush(m, x, z, k, q)
    return m


def pegasus(m, at, k=1.0):
    """a winged horse that rears a little, its head to -x"""
    P = "gold2"

    def body(path, r, squash=1.0, n=10, power=2.3):
        m.add(tube(path, r, n, squash, up=(0, 0, 1), power=power).at(k=k), P, at)
    body([(3.5, 5.3, 0), (3.0, 5.35, 0), (1.9, 5.25, 0), (.3, 5.2, 0), (-1.2, 5.6, 0), (-2.2, 6.1, 0), (-2.8, 6.3, 0)], [.5, 1.25, 1.55, 1.4, 1.55, 1.35, .6], .92, 12)
    body([(-1.4, 6.0, 0), (-2.4, 7.3, 0), (-3.0, 8.7, 0), (-3.1, 9.8, 0)], [1.35, 1.1, .88, .72], .74)
    body([(-2.5, 9.9, 0), (-3.3, 9.95, 0), (-4.5, 9.15, 0), (-5.3, 8.5, 0), (-5.6, 8.25, 0)], [.6, .85, .66, .56, .36], .84)
    for s in (1, -1):
        m.add(lathe([(0, 0), (.3, 0), (.22, .5), (0, 1.05)], 6).at(k=k), P, np.array(at) + np.array((-2.75, 10.5, s * .4)) * k, (s * 12, 0, 8))
        body([(-1.7, 5.4, s * .85), (-3.4 if s > 0 else -2.9, 5.0 if s > 0 else 4.3, s * .95), (-3.9 if s > 0 else -4.3, 3.2 if s > 0 else 3.4, s * .95), (-3.3 if s > 0 else -4.3, 2.5 if s > 0 else 2.0, s * .95)], [.85, .6, .46, .42], 1, 8)
        m.add(rbox(np.array((.95, .8, .95)) * k, .22 * k), P, np.array(at) + np.array((-3.1 if s > 0 else -4.3, 2.1 if s > 0 else 1.6, s * .95)) * k, (0, 0, 30 if s > 0 else -4))
        dx = .5 * s
        body([(2.5 + dx * .3, 5.0, s * .8), (3.0 + dx, 3.4, s * .95), (2.5 + dx, 2.0, s * .95), (3.1 + dx, .7, s * .95)], [1.15, .82, .52, .46], 1, 8)
        m.add(rbox(np.array((1.15, .95, 1.05)) * k, .24 * k), P, np.array(at) + np.array((3.05 + dx, .42, s * .95)) * k)
        rows = wing(7.0, (P,), P, P, (5, 4), .085, fine=4)
        for w, p in rows:
            m.add(w.at(rot=(0, -s * 16, 0)).at(k=k), p, np.array(at) + np.array((-.9, 6.2, s * 1.25)) * k, tone=((255, 196, 52), (255, 240, 150)))
    for i, t in enumerate(np.linspace(0, 1, 6)):                                                                         # the mane
        p = K.bezier(((-2.4, 10.7), (-1.7, 9.4), (-1.2, 7.4)), t)
        m.add(rbox(np.array((1.25, 1.2, .62)) * k, .26 * k), P, np.array(at) + np.array((*p, 0)) * k, (0, 0, -30 + 10 * i))
    body([(3.4, 5.8, 0), (4.6, 5.9, 0), (5.4, 4.8, 0), (5.6, 3.2, 0), (5.0, 1.9, 0)], [.36, .62, .78, .66, .18], .8, 8)


def IslePegasus():
    m = Model("IslePegasus")
    ground(m, 11.5, 9.5, 15, 9)
    for i, (a, b, h) in enumerate(((13.5, 8.4, 1.1), (11.6, 6.6, 1.1), (10.2, 5.2, 1.5))):
        m.add(rbox((a, h, b), .28), "ivory", (.4, .4 + 1.0 * i, 0))
    m.add(rbox((6.5, .9, 5.5), .2), "blue", (.4, 2.4, 0))
    pegasus(m, (.2, 3.0, 0), 1.12)
    for x, z, k, q in ((-8.2, 3.8, 2.8, 1), (8.6, 3.0, 3.2, 2), (8.0, -4.4, 2.8, 3), (-7.6, -4.4, 2.6, 4)):
        bush(m, x, z, k, q)
    cypress(m, 9.2, -.6, 8.5)
    return m


ISLES = {"IsleTemple": IsleTemple, "IsleRuin": IsleRuin, "IsleArch": IsleArch, "IsleTree": IsleTree, "IslePegasus": IslePegasus}
MODELS = {"GateSize": GateSize, "GateSpeed": GateSpeed, "GateGlide": GateGlide, "Coin": Coin, "GateLock": GateLock, "StormPuff": StormPuff, "Ring": Ring,
          "FloorA": lambda: Floor("FloorA", 3), "FloorB": lambda: Floor("FloorB", 8), "BankA": lambda: Bank("BankA", 1), "BankB": lambda: Bank("BankB", 2), "BankC": lambda: Bank("BankC", 6), "Puff": Puff, "TowerA": lambda: Tower("TowerA", 3), "TowerB": lambda: Tower("TowerB", 8), **ISLES}
KIND = {"Ring_Tint": "tint", "Ring_Glow": "glow", "StormPuff_Glow": "glow", **{k: "tint" for k in ("FloorA", "FloorB", "BankA", "BankB", "BankC", "TowerA", "TowerB", "Puff")}}                                                            # a part's kind for soft_swap.py: paint, tint or glow
COLOR = {"StormPuff_Glow": (215, 130, 44)}                          # Neon comes out far brighter than its colour
SIDES = dict(way=[(.42, -1, -.62), (.42, -1, .62)], soft=50.0, below=.5, full=.56)
BAKE = {**{k: dict(way=[(.42, -1, -.7), (.42, -1, .7)], soft=30.0, below=.6, full=.66) for k in ISLES}, "BankA": SIDES, "BankB": SIDES, "BankC": SIDES, "TowerA": SIDES, "TowerB": SIDES, "Puff": dict(way=[(.5, -.8, -.7), (-.5, -.8, .7)], soft=60.0, below=.75, full=.5),             # what a model's light has of its own
        "FloorA": dict(way=[(.2, -1, -.6), (-.2, -1, .6)], soft=50.0, below=.5, full=.72), "FloorB": dict(way=[(.2, -1, -.6), (-.2, -1, .6)], soft=50.0, below=.5, full=.72)}


def neighbours(n):
    """what stands beside a piece of the valley and shades it: the next pieces before and behind it, and for the floor the banks"""
    out = []

    def copy(k, z):
        o = MODELS[k]().objects(uv=False)
        o.location = tuple(K.B @ np.array((0, 0, z), float))
        out.append(o)

    def block(size, at):
        out.append(Model("block").add(rbox(size, .5), "cloud", at).objects(uv=False))
    if n.startswith("Floor"):
        other = "FloorB" if n == "FloorA" else "FloorA"
        copy(other, 60)
        copy(other, -60)
        for s in (1, -1):
            for x, h in ((51, 12), (60, 34)):
                block((14, h + 10, 190), (s * x, h / 2 - 5, 0))
    if n.startswith("Bank"):                                        # not the next banks: which one follows is by chance, and what stood in it would be dark
        block((120, 8, 190), (-30, -5.5, 0))
    return out


def attributes(n):
    return {"Open": OPEN[n]} if n in OPEN else {}


LENS = (0, 9.9, 23.6)                                                # behind him; it looks down 9.8 degrees (Flight/WindTunnel.luau)
CLOUD = {1: (236, 243, 255), 2: (250, 214, 252), 3: (196, 226, 240), 4: (160, 172, 246), 5: (240, 150, 160), 6: (204, 172, 255)}


def valley(folder, gear=1, tag="valley"):
    """the exported files put together the way the game does it, from his lens"""
    import bpy
    K.scene()
    got = {}

    def take(n):
        if n not in got:
            path = os.path.join(OUT, n)
            if not os.path.exists(path + ".glb"):
                got[n] = []
                return got[n]
            bpy.ops.import_scene.gltf(filepath=path + ".glb")
            obs = [o for o in bpy.context.selected_objects if o.type == "MESH"]
            for o in obs:
                m = K.shown(o, path + ".png")
                if KIND.get(o.name.split(".")[0]) == "tint":
                    nt = m.node_tree
                    mul = nt.nodes.new("ShaderNodeMix")
                    mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
                    mul.inputs["Factor"].default_value = 1
                    c = [((q / 255 + .055) / 1.055) ** 2.4 for q in ((255, 255, 255) if n == "Ring" else CLOUD[gear])]
                    mul.inputs["B"].default_value = (*c, 1)
                    tex, bsdf = [q for q in nt.nodes if q.type == "TEX_IMAGE"][0], nt.nodes["Principled BSDF"]
                    nt.links.new(tex.outputs[0], mul.inputs["A"])
                    nt.links.new(mul.outputs["Result"], bsdf.inputs["Base Color"])
                o.hide_render = True
                w = o.matrix_world.copy()
                o.parent = None
                o.matrix_world = w
            got[n] = obs
        return got[n]

    def put(n, at, turned=0.0, k=1.0):
        from mathutils import Matrix
        for o in take(n):
            c = o.copy()
            c.hide_render = False
            c.matrix_world = Matrix.Translation(K.B @ np.array(at, float)) @ Matrix.Rotation(math.radians(turned), 4, "Z") @ Matrix.Scale(k, 4) @ o.matrix_world
            bpy.context.scene.collection.objects.link(c)
    for i in range(-1, 9):
        put("FloorB" if i % 2 else "FloorA", (0, -15, -60 * i))
    for i in range(18):
        side, out = (1 if i % 2 == 0 else -1), (i * 7 % 5) * 1.6
        put(("BankA", "BankB", "BankC")[(i * 5 // 3) % 3], (side * (34 + out), -15, 30 - 56 * (i // 2)), 0 if side > 0 else 180)
    for i, n in enumerate(("IsleTemple", "IslePegasus", "IsleRuin", "IsleArch", "IsleTree", "IsleTemple", "IslePegasus")):
        side = 1 if i % 2 else -1
        put(n, (side * 45, (2, 8, -4, 5, 10)[i % 5], -52 - 70 * i), 0 if side > 0 else 180)
    put("Ring", (0, 0, -150))
    put("Ring", (0, 0, -252))
    for i, n in enumerate(("GateSize", "GateSpeed", "GateGlide")):
        put(n, (17 * (i - 1), 0, -205))
    for i in range(9):
        put("Coin", (6 - 1.2 * i, -4 + .5 * i, -14 - 12 * i))
    put("StormPuff", (-15, 0, -62))
    sky = {1: (.42, .68, .98), 5: (.9, .4, .25)}.get(gear, (.7, .6, .95))
    K.studio(sky=sky, sun=1.3, air=1.0)
    a = math.radians(9.8)
    K.shoot(os.path.join(folder, f"{tag}.jpg"), LENS, (0, LENS[1] - math.sin(a) * 100, LENS[2] - math.cos(a) * 100), 60, (1600, 900))


ONLY = [a for a in sys.argv if a in ("size", "speed", "glide", "coin", "gate")]      # icons coin gate = only these


def icons():
    """the pictures for the screen, assets/ui/icon_train_*.png: the heads of the three gates and the coin, with the black edge of every other picture"""
    def size():
        m = Model("size")
        for s in (1, -1):
            m.group(wing(9.2, ("gold",), "gold2", "gold2", deep=.13), (s * .35, 0, 0), mirror=s < 0)
        return m.add(rbox((2.2, 2.2, 3.4), .6), "gold", (0, -1.7, 0))

    def speed():
        m = Model("speed")
        shoe(m, (-.5, -4, .3), (8, -52, 0), 1.16)
        for s in (1, -1):
            m.group(wing(6.6, ("cloud",), "cloud", "cloud", (4, 3), .15, rim="violet"), (s * 1.6, .5, -1.6), mirror=s < 0)
        return m

    def glide():
        m = Model("glide")
        watch(m)
        return m
    for name, make, at in (("size", size, (0, 0, 1)), ("speed", speed, (0, .18, 1)), ("glide", glide, (-.3, .12, 1)), ("coin", Coin, (.42, .10, 1)), ("gate", GateSize, (0, 0, 1))):
        if ONLY and name not in ONLY:
            continue
        K.scene()
        m = make()
        ob, png = m.objects(), os.path.join(QA, "icon_" + name + ".png")
        K.bake(m, png, soft=60.0, below=.8, full=.6)
        K.shown(ob, png)
        K.studio(clear=True, sun=1.5, air=.95)
        v = K.rbx([tuple(q.co) for q in ob.data.vertices])
        at = np.array(at, float) / np.linalg.norm(at)
        side = np.cross((0, 1, 0), at)
        side /= np.linalg.norm(side)
        q = np.stack([v @ side, v @ np.cross(at, side)], 1)
        lo, hi = q.min(0), q.max(0)
        c = side * (lo + hi)[0] / 2 + np.cross(at, side) * (lo + hi)[1] / 2
        out = os.path.join(QA, "icon_big_" + name + ".png")
        K.shoot(out, c + at * 100, c, size=(768, 768), ortho=1.1 * (hi - lo).max())
        p = np.array(bpy.data.images.load(out, check_existing=False).pixels[:]).reshape(768, 768, 4)
        ink = np.zeros((768, 768))
        for i in range(48):                                         # its shape a little bigger, in black, behind it
            for r in (7, 14):
                ink = np.maximum(ink, np.roll(p[..., 3], (round(r * math.sin(math.tau * i / 48)), round(r * math.cos(math.tau * i / 48))), (0, 1)))
        grey = p[..., :3].mean(2, keepdims=True)                    # as bright and full of colour as the painted pictures beside it
        p[..., :3] = np.clip(.5 + 1.16 * (grey + 1.30 * (p[..., :3] - grey) - .44), 0, 1)
        k = p[..., 3:]
        o = np.concatenate([p[..., :3] * k + np.array((.03, .02, .08)) * (1 - k) * ink[..., None], np.maximum(k, ink[..., None])], 2).reshape(256, 3, 256, 3, 4).mean((1, 3))
        o[..., :3] /= np.maximum(o[..., 3:], 1e-6)
        im = bpy.data.images.new("icon", 256, 256, alpha=True)
        im.pixels = np.clip(o, 0, 1).ravel()
        im.filepath_raw, im.file_format = os.path.join(K.ROOT, "assets", "ui", f"icon_train_{name}.png"), "PNG"
        im.save()
        print("PICTURE", os.path.basename(im.filepath_raw))


def main():
    if "valley" in sys.argv:
        valley(QA)
        return
    if "icons" in sys.argv:
        icons()
        return
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    names = [a for a in args if a in MODELS] or list(MODELS)
    for n in names:
        K.scene()
        m = MODELS[n]()
        ob = m.objects()
        png = os.path.join(OUT, n + ".png")
        K.bake(m, png, beside=neighbours(n), **BAKE.get(n, {}))
        v = K.rbx([tuple(q.co) for q in ob.data.vertices])
        print("MADE %-10s %5d tris  %s .. %s" % (n, len(ob.data.polygons), np.round(v.min(0), 2), np.round(v.max(0), 2)))
        if "views" in args:
            K.views(m, png, QA)
        if "head" in args:                                          # the emblem on a gate, near
            K.shoot(os.path.join(QA, n + "_head.jpg"), (-9, 19.5, 40), (0, 15, 0), 28, (900, 640))
        K.export(os.path.join(OUT, n), [(n + part, o, {"kind": KIND.get(n + part, "paint"), **({"color": COLOR[n + part]} if n + part in COLOR else {})}) for part, o in K.split(m)], attributes=attributes(n))


if __name__ == "__main__":
    main()
