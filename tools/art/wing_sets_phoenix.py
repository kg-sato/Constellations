"""The models of the Frost Phoenix Wings' film, "The hatching" (docs/SET_FILMS.md section 6, src/client/Cine/SetsPhoenix.luau): a cathedral of ice
with a hole in its roof, a nest, an egg of ice blocks that comes apart along its own seams, the eye that all three of them share, the chick, the grown
bird in pieces that follow each other, the glacier above, the flowers that carry the stats, the feather. How to build it: setkit.py.

Animals look toward -Z. The egg's window looks toward +Z, where the tunnel comes in."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import blockkit as B  # noqa: E402
import setkit as T  # noqa: E402

S, P = T.S, T.paint
P("cave", (9, 24, 88), (40, 98, 200))
P("cave2", (14, 36, 112), (62, 128, 224))
P("rib", (34, 92, 200), (184, 228, 255))
P("ice", (78, 150, 234), (218, 243, 255))
P("deepice", (20, 66, 174), (78, 158, 244))
P("frost", (172, 210, 250), (250, 253, 255))
P("snow", (150, 194, 246), (252, 254, 255))
P("bough", (66, 52, 104), (208, 226, 255))
P("down", (158, 202, 248), (252, 254, 255))
P("downblue", (104, 174, 242), (204, 238, 255))
P("lilac", (140, 112, 234), (214, 192, 255))
P("teal", (20, 122, 210), (96, 232, 247))
P("root", (62, 60, 176), (120, 126, 236))
P("beak", (238, 134, 38), (255, 210, 96))
P("mouth", (190, 60, 90), (240, 120, 130))
P("eyeball", (34, 60, 150), (12, 16, 56))
P("iris", (160, 252, 255), (34, 126, 240))
P("pupil", (16, 22, 72), (5, 7, 30))


def brick(size, bevel=.2, taper=(1, 1)):
    """a block with soft edges for 44 triangles; bevel = its share of the shortest side, taper = (x, z) of its top against its foot"""
    w, h, d = size
    v, _, f = B._box((w, d, h), bevel * min(size), taper)
    return S.Solid(np.c_[v[:, 0], v[:, 2], -v[:, 1]], f, 50)


def frame(z, y=(0, 1, 0)):
    """a turn whose z runs along `z` and whose y lies as near `y` as it can"""
    z = np.array(z, float) / np.linalg.norm(z)
    x = np.cross(np.array(y, float), z)
    x /= np.linalg.norm(x)
    return np.stack([x, np.cross(z, x), z], 1)


def along(a, b, size, taper=(1, 1), z=(0, 0, 1), more=0.0, bevel=.2):
    """a block from a to b: size = (wide, deep)"""
    a, b = np.array(a, float), np.array(b, float)
    y = b - a
    L = np.linalg.norm(y)
    y /= L
    x = np.cross(y, np.array(z, float))
    x /= np.linalg.norm(x)
    return brick((size[0], L + more, size[1]), bevel, taper).at((a + b) / 2, np.stack([x, y, np.cross(x, y)], 1))


def way(az):
    """a direction on the floor: 0 = toward +Z, 90 = toward +X"""
    return np.array((math.sin(math.radians(az)), 0, math.cos(math.radians(az))))


def feather(m, paint, root, tip, w, deep=.5, bow=.08, part="", face=(0, 0, 1), k=1.0, tone=None, point=.6):
    """a flat feather from root to tip in space, its flat side toward `face`"""
    root, tip = np.array(root, float), np.array(tip, float)
    d = tip - root
    L = np.linalg.norm(d)
    x = d / L
    z = np.array(face, float) - x * (np.array(face, float) @ x)
    z /= np.linalg.norm(z)
    o = S.blade(0, 0, L, 0, w, bow, tip=point, n=4)
    m.add(S.plate(o, deep, .3 * deep, 1), paint, at=tuple(root), rot=np.stack([x, np.cross(z, x), z], 1), part=part, up=tuple(x), tone=tone)


def tuft(w, L, t, n=5):
    """a short feather for 32 triangles (n = points round its end): its root toward -y, its round end toward +y, its outer side toward +z"""
    o = np.array([(-.36 * w, -.5 * L), (.36 * w, -.5 * L), (.5 * w, -.04 * L)] + [(.5 * w * math.cos(a), .5 * L * math.sin(a)) for a in np.radians(np.linspace(30, 150, n))] + [(-.5 * w, -.04 * L)])
    n, c = len(o), np.array((0, -.06 * L))
    v = [(x, y, -t / 2) for x, y in o] + [(x, y, t / 2) for x, y in c + (o - c) * .78]
    return S.Solid(v, [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [[n + i for i in range(n)], list(range(n))[::-1]], 75)


def plume(m, part, p, n, tip, size, r, tone, lift=12, fine=5):
    """one tuft on a skin: at p, the way out n, its free end toward `tip`"""
    n = np.array(n, float) / np.linalg.norm(n)
    y = np.array(tip, float) - n * (np.array(tip, float) @ n)
    y /= np.linalg.norm(y)
    a = math.radians(lift + r.uniform(-.35, .35) * lift)
    y = y * math.cos(a) + n * math.sin(a)
    z = n - y * (n @ y)
    z /= np.linalg.norm(z)
    g = r.uniform(-7, 7)
    k = r.uniform(.93, 1.09)
    m.add(tuft(size[0] * k, size[1] * k, size[2], fine).at(rot=(0, 0, r.uniform(-7, 7))), "down", at=tuple(np.array(p, float) + y * size[1] * .3 + n * size[2] * .1), rot=np.stack([np.cross(y, z), y, z], 1), part=part, up=tuple(y),
          tone=tuple(tuple(np.clip(np.array(c, float) + g, 0, 255)) for c in tone))


# ------------------------------------------------------------------------------------------------ the cave

@T.model
def PhoenixCave():
    r = np.random.default_rng(3)
    m = T.Set("PhoenixCave", grow=1.7, reach=46)
    # the skin: three rings of dark slabs that lean in to the hole
    for i in range(20):
        az = i * 18 + r.uniform(-2, 2)
        d, R = way(az), 113 + r.uniform(-5, 4)
        foot = 12 if i == 0 else -8
        m.add(along(d * R + (0, foot, 0), d * (R - 6) + (0, 92 + r.uniform(-4, 8), 0), (43, 18), z=d), "cave" if i % 3 else "cave2", part="Shell")
    for s in (-1, 1):
        m.add(brick((24, 34, 20)), "cave2", at=(s * 18.2, 9, 111), rot=(0, s * 7, 0), part="Shell")
    m.add(brick((20, 12, 20)), "cave", at=(0, 15.6, 111.5), part="Shell")
    for i in range(16):
        d = way(i * 22.5 + 9 + r.uniform(-2, 2))
        m.add(along(d * (112 + r.uniform(-3, 3)) + (0, 80, 0), d * 74 + (0, 138 + r.uniform(-3, 3), 0), (47, 18), z=d, taper=(.78, 1)), "cave2" if i % 3 == 0 else "cave", part="Shell")
    for i in range(12):
        d = way(i * 30 + r.uniform(-3, 3))
        m.add(along(d * 84 + (0, 128, 0), d * 38 + (0, 166 + r.uniform(-2, 2), 0), (47, 16), z=d, taper=(.55, 1)), "cave2" if i % 2 else "cave", part="Shell")
    # the ribs of the cathedral: up the wall and over into the ring round the hole
    path = [(101, -6), (99, 34), (92, 78), (76, 116), (54, 144), (34, 157)]
    for i in range(10):
        az = i * 36 + 18
        d = way(az)
        for k in range(5):
            (r0, y0), (r1, y1) = path[k], path[k + 1]
            j = r.uniform(-1.2, 1.2, 3)
            w = 17 - 1.8 * k
            m.add(along(d * r0 + (0, y0, 0) + j, d * r1 + (0, y1, 0), (w, w * 1.05), z=d, taper=(.9, .9), more=5, bevel=.26).at(), "rib", part="Ribs", tone=((30 + 8 * k, 86 + 12 * k, 196 + 8 * k), (120 + 18 * k, 190 + 11 * k, 252)))
        # a foot of broken blocks
        for q in range(3):
            side = way(az + 90) * r.uniform(-13, 13)
            h = r.uniform(9, 24)
            m.add(brick((r.uniform(8, 12), h, r.uniform(8, 12)), .24, (.7, .7)), "ice", at=tuple(d * r.uniform(82, 92) + side + (0, h * .38, 0)), rot=(r.uniform(-16, 16), r.uniform(0, 90), r.uniform(-16, 16)), part="Ribs")
    for i in range(12):
        d = way(i * 30 + 15)
        m.add(brick((18, 13, 11), .26), "frost", at=tuple(d * 34 + (0, 161 + r.uniform(-1.5, 1.5), 0)), rot=(0, i * 30 + 15 + r.uniform(-6, 6), r.uniform(-4, 4)), part="Ribs")
        L = r.uniform(9, 26)
        m.add(brick((4.6, L, 4.6), .3, (1.9, 1.9)), "rib", at=tuple(d * 33 + (0, 156 - L / 2, 0)), rot=(0, r.uniform(0, 90), 0), part="Ribs", tone=((210, 242, 255), (96, 168, 238)))
    # icicles under the vault, a frozen fall on each side behind the nest
    trees = [BVHTree.FromPolygons([tuple(p) for p in it["s"].v], it["s"].f) for it in m.items if it["part"] == "Shell"]

    def vault(p):
        """how high the ceiling is over a point of the floor"""
        return min(h[0][1] for h in (t.ray_cast((p[0], 40, p[2]), (0, 1, 0)) for t in trees) if h[0])
    for i in range(22):
        d, L, w = way(i * 16.4 + r.uniform(-5, 5)), r.uniform(16, 46), r.uniform(5, 9)
        R = r.uniform(58, 88)
        high = [vault(d * (R + a) + way(i * 16.4 + 90) * b) for a in (-w, w) for b in (-w, w)]
        top, tip = max(high) + 3, min(high) - L                        # all of its upper end lies in the ice
        m.add(brick((w, top - tip, w), .3, (1.8, 1.8)), "rib", at=tuple(d * R + (0, (top + tip) / 2, 0)), rot=(0, i * 16.4, 0), part="Falls", tone=((196, 236, 255), (16, 48, 136)))   # dark where it grows out of the ice
    for az0 in (122, 243):
        for k in range(8):
            a = az0 + (k - 3.5) * 5.2
            d, L = way(a), 104 - abs(k - 3.5) * 13 + r.uniform(-7, 7)
            m.add(brick((r.uniform(10, 13), L, 13), .3, (1, 1)), "ice", at=tuple(d * (99 + r.uniform(-3, 2)) + (0, L / 2 - 5, 0)), rot=(0, a, r.uniform(-2, 2)), part="Falls", tone=((40, 112, 214), (196, 234, 255)))
    # the floor: floes over deep blue
    m.add(S.lathe([(118, -9), (118, -3.2), (0, -3.2)], 28), "cave2", part="Floor", tone=((14, 44, 140), (30, 92, 210)))
    at = []
    for _ in range(4000):
        a, R = r.uniform(0, 360), 92 * math.sqrt(r.uniform(.05, 1))
        c = way(a) * R
        if R > 20 and not (abs(c[0]) < 13 and c[2] > 0) and all(np.linalg.norm(c - o) > 17.5 for o in at):
            at.append(c)
    for c in at:
        m.add(brick((r.uniform(15, 20), 5, r.uniform(14, 19)), .2), "snow" if r.random() < .5 else "ice", at=(c[0], -2.6 + r.uniform(-.7, .9), c[2]), rot=(r.uniform(-2, 2), r.uniform(0, 90), r.uniform(-2, 2)), part="Floor")
    for i in range(6):
        m.add(brick((22 + r.uniform(-2, 3), 5, 15.5), .16), "snow", at=(r.uniform(-1.5, 1.5), -2.5, 21 + i * 14.6), rot=(0, r.uniform(-7, 7), 0), part="Floor")
    # the tunnel he comes through
    for k in range(6):
        z, R = 97 + k * 6, 6.9 - .1 * k
        for q in range(9):
            a = math.radians(-32 + q * 30.5 + r.uniform(-3, 3))
            n = np.array((math.cos(a), math.sin(a), 0))
            m.add(brick((4.4 + r.uniform(0, .8), 4.6, 7 + r.uniform(-.6, 1.4)), .24), "deepice" if (q + k) % 3 else "ice", at=(n[0] * R, 3.2 + n[1] * R * .82, z + r.uniform(-.6, .6)), rot=(0, 0, math.degrees(a) - 90 + r.uniform(-5, 5)), part="Tunnel")
    m.add(brick((13, 4, 40), .2), "ice", at=(0, -2, 112), part="Tunnel")
    for x, L in ((-3.4, 3.4), (-1.3, 2), (1.5, 2.8), (3.6, 4)):
        m.add(brick((.7, L, .7), .3, (2.2, 2.2)), "ice", at=(x, 8.6 - L / 2 - abs(x) * .28, 94.6), part="Tunnel")
    # light in the cracks of the wall
    for i in range(16):
        d = way(i * 22.5 + 6)
        y = r.uniform(18, 70)
        side = way(i * 22.5 + 96)
        a = d * 103.4 + (0, y, 0)
        for q in range(3):
            b = a + side * r.uniform(-5, 5) + np.array((0, r.uniform(8, 13), 0)) - d * .5
            m.add(along(a, b, (.75, .75), z=d, more=.4), "glow", part="GlowVein")
            a = b
    return m


@T.model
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
WINDOW = 9.7                                                           # how high in the egg the eye is


def shell(t):
    """the egg's outline, t = -90 at its foot .. 90 at its head: how wide, how high, the way out"""
    def at(t):
        a = math.radians(t)
        return np.array((EW / 2 * math.cos(a) * (1 - .17 * math.sin(a)), EH / 2 * (1 + math.sin(a))))
    d = at(t + .1) - at(t - .1)
    d /= np.linalg.norm(d)
    return at(t), np.array((d[1], -d[0]))


@T.model
def PhoenixEgg():
    r = np.random.default_rng(11)
    m = T.Set("PhoenixEgg", loose=True, grow=1.3, least=260)
    ts = np.linspace(-90, 90, 721)
    pts = np.array([shell(t)[0] for t in ts])
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    rows = 9
    pitch = arc[-1] / (rows + .5)
    (wr, wy), wn = shell(np.interp(WINDOW, pts[:, 1], ts))
    win = np.array((0, wy, wr))
    for j in range(rows + 1):
        c = pitch * (j + .25)
        t = float(np.interp(min(c, arc[-1]), arc, ts))
        (R, h), n = shell(t)
        lo, hi = (pts[np.searchsorted(arc, np.clip(c + s * pitch / 2, 0, arc[-1] - .01)), 0] for s in (-1, 1))
        if j == rows:                                                  # the lid on top
            m.add(S.lathe([(2.9, -.9), (3.5, -.4), (3, .5), (1.6, 1.15), (0, 1.3)], 9, 40), "frost", at=(0, EH - 1.1, 0), part="Hat")
            continue
        k = max(int(round(2 * math.pi * R / 4.3)), 4)
        for i in range(k):
            az = 360 * (i + .5 * (j % 2)) / k + (14 if j == 3 else 0)
            d = way(az)
            at = d * R + (0, h, 0)
            if np.linalg.norm(at - win) < 3.9:
                continue
            out = d * n[0] + np.array((0, n[1], 0))
            f = h / EH
            s = ((az + (30 if f < .64 else 12)) % 360)
            part = "Cup" if f < .3 else f"Mid{int(s // 60) + 1}" if f < .64 else f"Up{int(s // 72) + 1}" if f < .87 else "Hat"
            g, spot, foot = r.uniform(-9, 9), r.random(), max(lo, .3 * hi)
            tone = ((36, 120, 216), (110, 222, 246)) if spot < .15 else ((128, 112, 232), (206, 190, 255)) if spot < .24 else ((104 + g, 170 + g, 242), (234 + g, 248, 255))
            m.add(brick((2 * math.pi * foot / k - .14, pitch - .14, 2 + r.uniform(-.2, .45)), .2, (hi / foot, 1)), "ice", at=tuple(at - out * .55), rot=frame(out), part=part, tone=tone)
    # the window: a wreath of small blocks, dark clear ice in it, two glints
    f = frame(np.array((0, wn[1], wn[0])))
    for i in range(12):
        a = math.radians(i * 30 + r.uniform(-4, 4))
        p = f @ np.array((math.cos(a) * 3.75, math.sin(a) * 3.75, -.35))
        m.add(brick((2.3, 1.9, 2.3 + r.uniform(-.2, .5)), .24), "frost", at=tuple(win + p), rot=f @ S.turn(0, 0, math.degrees(a) + 90 + r.uniform(-9, 9)), part="Window")
    m.add(S.ball((6.4, 6.4, 1.7), 16, 8), "deepice", at=tuple(win + f @ np.array((0, 0, -1.25))), rot=f, part="Window", tone=((10, 34, 112), (24, 74, 184)))
    for x, w in ((-1.15, .5), (-.25, .2)):
        m.add(brick((w, 3.4, .1), .3), "glow", at=tuple(win + f @ np.array((x + .9, 1.1, .8))), rot=f @ S.turn(0, 0, -38), part="GlowGlint")
    for i, (x, y, w, h) in enumerate(((-2.1, 1.3, 3.6, 3), (-1.9, -1.4, 3.4, 3.2), (.4, .2, 3.4, 3.6), (1.9, 1.7, 3.4, 2.8), (2.1, -1.1, 3.2, 3.4))):
        m.add(brick((w, h, 1.1), .34), "frost", at=tuple(win + f @ np.array((x, y, .75 + .12 * (i % 2)))), rot=f @ S.turn(0, 0, r.uniform(-25, 25)), part=f"Frost{i + 1}")
    core = [(p[0] * .87, 1.4 + p[1] * .895) for p in pts[::48]]
    core[0], core[-1] = (0, core[0][1]), (0, core[-1][1])
    m.add(S.lathe(core, 20), "glow", part="GlowCore")
    return m


@T.model
def PhoenixEye():
    """an eye of radius 1 that looks toward -Z; its lid turns about x: 0 = shut, 158 = open and out of sight in the head"""
    m = T.Set("PhoenixEye", loose=True, grow=1, least=300)

    def cap(a0, a1, k, paint, part=""):
        t = np.radians(np.linspace(a0, a1, 5))
        prof = [(math.sin(t[0]) * .93, math.cos(t[0]) * .93)] + [(math.sin(a) * k, math.cos(a) * k) for a in t]
        prof[-1] = (0, k)
        m.add(S.lathe(prof, 20, 60), paint, rot=(-90, 0, 0), part=part)
    m.add(S.ball((2, 2, 2), 18, 10), "eyeball")
    cap(56, 0, 1.012, "iris")
    cap(41, 0, 1.03, "pupil")
    for x, y, s in ((-.34, .42, .5), (.3, -.34, .24)):
        d = np.array((x, y, -math.sqrt(max(1 - x * x - y * y, 0))))
        m.add(S.ball((s, s, .1), 10, 6), "glow", at=tuple(d * 1.035), rot=frame(-d), part="GlowSpark")
    n = 9
    v, q = [], []
    for k in (1.16, 1.05):                                             # the lid: a bowl over the front half
        for i in range(n + 1):
            a = math.pi * i / n
            for j in range(n + 1):
                b = math.pi * j / n
                v.append((k * math.cos(b), k * math.sin(b) * math.cos(a), -k * math.sin(b) * math.sin(a)))
    N = (n + 1) ** 2
    ix = lambda k, i, j: k * N + i * (n + 1) + j  # noqa: E731
    for i in range(n):
        for j in range(n):
            q.append([ix(0, i, j), ix(0, i, j + 1), ix(0, i + 1, j + 1), ix(0, i + 1, j)])
            q.append([ix(1, i, j), ix(1, i + 1, j), ix(1, i + 1, j + 1), ix(1, i, j + 1)])
    for i in (0, n):
        for j in range(n):
            e = [ix(0, i, j), ix(1, i, j), ix(1, i, j + 1), ix(0, i, j + 1)]
            q.append(e if i == 0 else e[::-1])
    lid = S.Solid(v, q, 50).merged()
    if S._volume(lid) < 0:
        lid = S.Solid(lid.v, [f[::-1] for f in lid.f], 50)
    m.add(lid, "down", part="Lid", tone=((120, 150, 236), (226, 240, 255)))
    return m


# ------------------------------------------------------------------------------------------------ the chick

def down(m, part, c, rad, size, r, tone, skip=None, lift=15, close=(.86, .56)):
    """a ball of down: an egg-shaped body under rows of tufts that hang from its crown; tone(way out) -> (root, tip)"""
    c, rad = np.array(c, float), np.array(rad, float)
    m.add(S.ball(tuple(2 * rad), 18, 12), "down", at=tuple(c), part=part, tone=((150, 198, 247), (228, 244, 255)))
    rows = int(math.pi * rad.mean() / (size[1] * close[1]))
    for j in range(1, rows):
        th = math.pi * j / rows
        k = max(int(round(2 * math.pi * math.sin(th) * (rad[0] + rad[2]) / 2 / (size[0] * close[0]))), 3)
        for i in range(k):
            ph = 2 * math.pi * (i + .5 * (j % 2) + r.uniform(-.12, .12)) / k
            u = np.array((math.sin(th) * math.sin(ph), math.cos(th), math.sin(th) * math.cos(ph)))
            p, n = c + u * rad, u / rad
            if skip is None or not skip(p):
                plume(m, part, p, n, (math.cos(th) * math.sin(ph), -math.sin(th), math.cos(th) * math.cos(ph)), size, r, tone(n / np.linalg.norm(n)), lift)


EYE = np.array((2.45, 10.35, -3.75))                                    # the chick's left and right eye, 1.62 across from the middle


@T.model
def PhoenixChick():
    """13 studs high; its pieces are moved about: the head about 0, 7.4, -.4; a wing about +-4.6, 7.6, .4. Its eyes are PhoenixEye at EYE, 1.62 big"""
    r = np.random.default_rng(21)
    m = T.Set("PhoenixChick", loose=True, grow=1.1, least=300)

    def coat(n):
        if n[2] < -.35 and n[1] < .75:                                 # a white face and belly
            return (184, 216, 250), (252, 254, 255)
        return (120, 186, 246), (226, 244, 255)
    down(m, "Body", (0, 5.35, .5), (5.2, 4.55, 5.4), (2.2, 2.7, .6), r, coat)
    for x, L, y in ((0, 5.4, 1.9), (-1.5, 4.3, .9), (1.5, 4.3, .9)):
        feather(m, "teal", (x * .6, 6, 4.6), (x * 1.5, 6.6 + y, 4.8 + L), 2.1, .7, .05, "Body", face=(0, 1, -.3))
    near = lambda p: min(np.linalg.norm(p - EYE * (s, 1, 1)) for s in (-1, 1))  # noqa: E731
    down(m, "Head", (0, 9.95, -.6), (4.75, 4.2, 4.4), (1.9, 2.2, .5), r, coat, lambda p: near(p + np.array((0, -.55, 0))) < 1.95 or abs(p[0]) < 1.3 and p[2] < -3.4 and 8.2 < p[1] < 10.6)
    for i in range(11):                                                # the crown: tufts that stand up a little
        a = math.tau * (i + .5 * (i > 6)) / (7 if i < 7 else 4)
        u = np.array((math.sin(a), 0, math.cos(a))) * (1.25 if i < 7 else .4)
        plume(m, "Head", (u[0], 13.95 - (.18 if i < 7 else 0), -.6 + u[2]), (u[0] * .3, 1, u[2] * .3), u, (1.8, 2, .5), r, coat(np.array((0, .8, 0))), 34 if i < 7 else 52)
    for s in (-1, 1):                                                  # rosy in its own way: a lilac cheek
        m.add(S.ball((2, 1.35, .9), 12, 6), "lilac", at=(s * 3.5, 8.15, -4), rot=(8, -s * 40, s * 8), part="Head")
    for x, z, L, w, lean in ((0, -1.2, 4.4, 1.5, .5), (-1.1, -.4, 3.3, 1.3, -1.7), (1.1, -.4, 3.3, 1.3, 1.7), (0, 1.1, 3.1, 1.3, 0)):
        feather(m, "teal", (x, 13.2, z), (x + lean, 13.4 + L, z + 1.7), w, .6, .05, "Head", face=(0, .4, -1))
    m.add(brick((2.2, 1.2, 2.3), .34, (.5, .74)), "beak", at=(0, 9.2, -5.35), rot=(12, 0, 0), part="Beak")
    m.add(brick((1.8, .7, 1.7), .34), "beak", at=(0, 8.35, -5.1), rot=(-4, 0, 0), part="Jaw", tone=((226, 116, 34), (250, 176, 70)))
    for s, side in ((-1, "Left"), (1, "Right")):
        for i, (y, L, w) in enumerate(((7.5, 5.4, 2.3), (6.5, 4.9, 2.2), (5.7, 4, 2))):
            feather(m, "teal", (s * 4.7, y, -.5 + i * .5), (s * (5.9 + .25 * i), y - 2.6 + .5 * i, L - .7), w, .8, .1, side, face=(s, .2, 0))
        for i in range(9):
            q = np.array((s * (5 + .12 * (i // 3)), 8.2 - 1.05 * (i // 3), -1.4 + 1.35 * (i % 3) + .5 * (i // 3)))
            plume(m, side, q, (s, .25, -.1), (0, -.75, 1), (1.9, 2.3, .55), r, ((108, 178, 244), (214, 240, 255)), 10)
        m.add(S.ball((1.6, 3.4, 4.2), 10, 7), "downblue", at=(s * 4.7, 7.2, .3), part=side)
        m.add(S.tube([(s * 1.9, 1.9, .2), (s * 1.95, .6, 0)], [.45, .4], 8), "beak", part="Feet")
        for a in (-28, 0, 28):
            m.add(S.tube([(s * 1.95, .34, .1), (s * 1.95 + math.sin(math.radians(a)) * 1.2, .34, -math.cos(math.radians(a)) * 1.2), (s * 1.95 + math.sin(math.radians(a)) * 2.1, .16, -math.cos(math.radians(a)) * 2.1)], [.42, .4, .14], 7, up=(0, 1, 0)), "beak", part="Feet")
        m.add(S.tube([(s * 1.95, .32, 0), (s * 1.95, .2, 1.3)], [.36, .12], 7, up=(0, 1, 0)), "beak", part="Feet")
    return m


@T.model
def PhoenixCap():
    """the snow that lies on him after the sneeze: on his head and shoulders; its 0, 0, 0 is the middle of his head"""
    r = np.random.default_rng(4)
    m = T.Set("PhoenixCap", loose=True, grow=1.6, least=500)
    for x, y, z, s in ((0, 1.05, 0, 1.5), (-.5, .95, .25, 1.0), (.5, .92, -.1, 1.05), (.05, 1.5, .1, .85), (0, .85, .55, 1.0), (.35, .82, .5, .8)):
        m.add(brick((s, s * .62, s), .32), "snow", at=(x, y, z), rot=(r.uniform(-8, 8), r.uniform(0, 90), r.uniform(-8, 8)), part="Top")
    for x in (-1.45, 1.45):
        for q in range(3):
            m.add(brick((.8, .45, .85), .34), "snow", at=(x + r.uniform(-.25, .25), -.5 + .12 * q, (q - 1) * .32), rot=(r.uniform(-9, 9), r.uniform(0, 90), r.uniform(-9, 9)), part="Side")
    return m


# ------------------------------------------------------------------------------------------------ the grown bird, 1 = its size over the glacier

def skin(rings, n=14, power=2.4):
    """a round body over rings (x, y, z, wide, high) that run along z"""
    out = []
    for x, y, z, w, h in rings:
        row = []
        for j in range(n):
            c, d = math.cos(math.tau * j / n), math.sin(math.tau * j / n)
            q = (abs(c) ** power + abs(d) ** power) ** (-1 / power)
            row.append((x + w / 2 * q * c, y + h / 2 * q * d, z))
        out.append(row)
    s = S.loft(out, 60)
    return s if S._volume(s) > 0 else S.Solid(s.v, [q[::-1] for q in s.f], 60)


def coat(m, part, rings, r, size, tones, lift=9, only=None):
    """rows of tufts over a body that runs along z, their free ends toward +Z like shingles"""
    for a, (x, y, z, w, h) in enumerate(rings):
        k = max(int(round(math.pi * (w + h) / 2 / (size[0] * .84))), 5)
        for i in range(k):
            t = 2 * math.pi * (i + .5 * (a % 2)) / k
            n = np.array((math.cos(t) / w, math.sin(t) / h, 0))
            n /= np.linalg.norm(n)
            if only is None or only(n):
                plume(m, part, (x + w / 2 * math.cos(t), y + h / 2 * math.sin(t), z), n, (0, 0, 1), size, r, tones(n), lift)


def between(rings, step):
    """the rings of a body every `step` studs"""
    q = np.array(sorted(rings, key=lambda q: q[2]), float)
    return [tuple(np.interp(z, q[:, 2], q[:, i]) if i != 2 else z for i in range(5)) for z in np.arange(q[0, 2] + step * .4, q[-1, 2] - step * .2, step)]


BLUEWHITE = ((112, 178, 244), (238, 250, 255))


@T.model
def PhoenixBird():
    """about 0, 0, 0 = the middle of its back; it flies toward -Z. Neck1..3 and Tail1..4 have their joint at 0, 0, 0 of their own and run to -Z (neck) and
    +Z (tail): the film puts them one on the end of the other. So has the head, with its jaw and crest."""
    r = np.random.default_rng(31)
    m = T.Set("PhoenixBird", loose=True, grow=1.1, least=420)
    body = [(0, .7, -13.5, 6, 6.2), (0, .1, -10, 9.4, 9.6), (0, -.5, -4.5, 12.2, 12), (0, -.5, 1.5, 12, 11.4), (0, .1, 7.5, 9, 8.4), (0, .8, 13, 5.2, 4.6)]
    m.add(skin(body, 16, 2.15), "down", part="Body", tone=BLUEWHITE)

    def plain(n):
        if n[1] > .35:                                                 # its back as blue as its wings, its breast white, a breath of lilac below
            return (44, 122, 216), (138, 214, 250)
        return ((150, 138, 240), (226, 216, 255)) if n[1] < -.82 else ((132, 188, 246), (246, 252, 255))
    coat(m, "Body", between(body, 2.15), r, (2.7, 3.5, .6), plain)
    for s in (-1, 1):                                                  # its feet, drawn in under it
        m.add(brick((2.6, 5.4, 3.4), .34, (1.3, 1.2)), "downblue", at=(s * 2.8, -6.2, 3.2), rot=(-52, 0, 0), part="Body")
        m.add(S.tube([(s * 2.8, -7.4, 5), (s * 2.8, -7.6, 9)], [.62, .55], 7, up=(0, 1, 0)), "beak", part="Body")
        for a in (-20, 0, 20):
            m.add(S.tube([(s * 2.8, -7.6, 8.7), (s * 2.8 + a * .05, -7.9, 10.8), (s * 2.8 + a * .07, -9.2, 12)], [.5, .45, .14], 6, up=(0, 1, 0)), "beak", part="Body")
    for i, (L, w0, w1) in enumerate(((6.6, 7.6, 6.2), (6.2, 6.2, 5.2), (5.8, 5.2, 4.8))):
        part = f"Neck{i + 1}"
        ring = [(0, 0, -z, w, w) for z, w in ((-2.2, w0 * .72), (0, w0), (L * .55, (w0 + w1) / 2), (L, w1), (L + 1.4, w1 * .8))]
        m.add(skin(ring[::-1], 14, 2.1), "down", part=part, tone=BLUEWHITE)
        coat(m, part, [(0, 0, -L * u, w1 + (w0 - w1) * (1 - u), w1 + (w0 - w1) * (1 - u)) for u in (.96, .64, .32, 0)], r, (2, 2.9, .5), plain, 10)
    # the head: its joint 0, 0, 0 is where the neck comes in, its eyes 2.45, 1.35, -4.1
    skull = [(0, 1.45, -8, 2.6, 2.7), (0, 1.45, -6.6, 4.5, 4.5), (0, 1.3, -4.2, 5.8, 5.8), (0, .9, -1.6, 5.9, 5.8), (0, .3, 1.4, 4.4, 4.4)]
    m.add(skin(skull, 18, 2.3), "down", part="Head", tone=((150, 200, 248), (248, 253, 255)))
    coat(m, "Head", between(skull, 1.25)[3:], r, (1.7, 2.3, .4), plain, 8, only=lambda n: True)
    for s in (-1, 1):
        m.add(brick((1.1, .85, 4.2), .34), "downblue", at=(s * 2.25, 3.15, -4.4), rot=(11, s * 13, -s * 24), part="Head")       # the brow
        for k, (y, L, w) in enumerate(((.4, 5.4, 1.9), (-.9, 4.6, 1.8), (2, 6, 1.8))):
            feather(m, "teal" if k else "lilac", (s * 2.5, y, -2.6), (s * 3.9, y - .4 + .5 * k, -2.6 + L), w, .55, .05, "Head", face=(s, .15, 0))
    beak = [(0, 1.75, -7.4, 3, 2.5), (0, 1.9, -9.4, 2.4, 2.2), (0, 1.6, -11.2, 1.55, 1.7), (0, .75, -12.7, .8, 1.3), (0, -.35, -13.3, .3, .5)]
    m.add(skin(beak[::-1], 10, 2.6), "beak", part="Head", up=(0, 0, 1), tone=((255, 226, 130), (240, 146, 44)))
    m.add(skin([(0, .1, -11.4, .5, .5), (0, 0, -10, 1.6, 1), (0, -.05, -7.8, 2.5, 1.5), (0, 0, -6, 2.2, 1.6)], 10, 2.6), "beak", part="Jaw", tone=((222, 116, 36), (250, 180, 74)))
    m.add(brick((1.6, .3, 3.6), .3), "mouth", at=(0, .62, -8.6), part="Jaw")
    for x, L, w, up in ((0, 13.5, 2.1, 8.2), (-1.1, 11.4, 1.9, 6.2), (1.1, 11.4, 1.9, 6.2), (-1.9, 8.6, 1.7, 3.6), (1.9, 8.6, 1.7, 3.6)):
        feather(m, "teal", (x, 3.3, -3.4), (x * 2.7, 3.3 + up, -3.4 + L), w, .55, .16, "Crest", face=(x * .3, 1, -.5), tone=((52, 120, 226), (190, 248, 255)))
        tip = np.array((x * 2.7, 3.3 + up, -3.4 + L)) * .9 + np.array((x, 3.3, -3.4)) * .1
        m.add(S.ball((.95, .5, 1.9), 8, 6), "glow", at=tuple(tip + (0, .32, 0)), rot=(-34, 0, 0), part="GlowCrest")
    # the tail: a fan, then plumes that grow narrower, a drop of light on each end
    spread = ((-8.6, 13, 3.3), (-4.6, 16, 3.6), (0, 18, 3.9), (4.6, 16, 3.6), (8.6, 13, 3.3))
    for x, L, w in spread:
        feather(m, "teal", (x * .22, -.1 * abs(x) * .2, -1.5), (x, -.35 * abs(x) * .3, L), w, .9, .04 * np.sign(x), "Tail1", face=(x * .05, 1, 0), tone=((74, 74, 196), (52, 140, 226)))
    for x, L, w in ((-3.4, 9, 3), (0, 10.5, 3.4), (3.4, 9, 3), (-1.6, 6, 2.8), (1.6, 6, 2.8)):
        feather(m, "lilac", (x * .3, .75, -2), (x, .75, L - 1), w, .8, 0, "Tail1", face=(x * .06, 1, 0))
    flow = [(74, 74, 196), (52, 140, 226), (60, 192, 240), (116, 230, 250), (224, 253, 255)]
    for k, (part, L, wide, w) in enumerate((("Tail2", 20, 6.4, 3.5), ("Tail3", 20, 5.6, 3), ("Tail4", 19, 4.8, 3.1))):
        for x, more, slim in ((-1, 0, 1), (0, 2.5, 1.12), (1, 0, 1), (-.52, -2, .62), (.52, -2, .62)):
            side, long, ww = x * wide, L + more, w * slim
            thin = slim < 1
            feather(m, "teal", (side * .9, -.35 if thin else 0, -5.5), (side, -.35 if thin else 0, long), ww, .75, 0, part, face=(-.55 * x, 1, 0), tone=((150, 128, 240), (196, 208, 255)) if thin else (flow[k + 1], flow[k + 2]), point=.55)
            if k and not thin:                                         # a drop of light in a violet setting, like those on its wings
                z = long - ww * .8
                m.add(S.ball((ww * .56, .72, ww * 1.02), 10, 6), "lilac", at=(side, .16, z), rot=(0, 0, 29 * x), part=part, tone=((60, 50, 150), (96, 84, 200)))
                m.add(S.ball((ww * .38, .84, ww * .76), 10, 6), "glow", at=(side - .1 * x, .26, z), rot=(0, 0, 29 * x), part="Glow" + part)
    return m


# ------------------------------------------------------------------------------------------------ outside

@T.model
def PhoenixGlacier():
    """the ice above: 900 studs of broken floes, ridges on both sides of a long valley (it runs along z), the hole at 0, 0, 0, a level place round 96, 0, 40"""
    r = np.random.default_rng(9)
    m = T.Set("PhoenixGlacier", grow=1.45, reach=60)
    at = []
    for _ in range(26000):
        c = np.array((r.uniform(-450, 450), r.uniform(-450, 450)))
        far = np.linalg.norm(c)
        gap = 25 + far * .05
        if far < 52 or np.linalg.norm(c - (96, 40)) < 46 or far > 470:
            continue
        if all(abs(c[0] - o[0]) > gap or np.linalg.norm(c - o) > gap for o in at):
            at.append(c)
    for x, z in at:
        far = math.hypot(x, z)
        valley = 70 * math.sin(z / 150) * min(far / 200, 1)
        side = max(abs(x - valley) - 105, 0)
        high = side ** 1.12 * .34 * (.8 + .4 * math.sin(z / 61 + x / 90)) + r.uniform(-3, 5) + (r.uniform(6, 30) if r.random() < .13 and far > 130 else 0)
        s = (25 + far * .05) * 1.34
        deep = 34 + high * .5
        blue = r.random() < .26
        tilt = 5 + side * .05
        m.add(brick((s * r.uniform(.9, 1.15), deep, s * r.uniform(.9, 1.15)), .15, (.86, .86)), "ice", at=(x, high - deep / 2, z), rot=(r.uniform(-tilt, tilt), r.uniform(0, 90), r.uniform(-tilt, tilt)), part="Near" if far < 230 else "Far",
              tone=((26, 84, 200), (110, 188, 250)) if blue else ((74, 142, 232), (246, 252, 255)))
    m.add(S.lathe([(470, -34), (470, -22), (44, -22)], 26), "deepice", part="Far", tone=((16, 60, 170), (34, 110, 226)))
    # the hole and its lip
    for k in range(3):
        for i in range(12):
            d = way(i * 30 + 15 * (k % 2) + r.uniform(-3, 3))
            y = -8 - k * 24
            m.add(brick((22, 28, 14), .2), "deepice", at=tuple(d * (38 + 2 * k) + (0, y, 0)), rot=(0, i * 30 + 15 * (k % 2), r.uniform(-4, 4)), part="Near", tone=((14 - 3 * k, 44 - 10 * k, 130 - 26 * k), (120 - 40 * k, 196 - 50 * k, 252 - 40 * k)))
    for i in range(13):
        d = way(i * 27.7 + r.uniform(-4, 4))
        s = r.uniform(13, 21)
        m.add(brick((s, r.uniform(10, 17), s * .9), .28, (.8, .8)), "snow", at=tuple(d * 47 + (0, 2, 0)), rot=(r.uniform(-12, 12), r.uniform(0, 90), r.uniform(-12, 12)), part="Near")
    # the level place: new snow
    for i in range(19):
        a, R = (0, 0) if i == 0 else (i * 60, 19.5) if i < 7 else (i * 30, 37)
        c = way(a) * R
        m.add(brick((23, 14, 23), .16), "snow", at=(96 + c[0], -7 + (0 if i < 7 else r.uniform(-.6, 1.4)), 40 + c[2]), rot=(0, r.uniform(0, 90), 0), part="Near", tone=((120, 178, 244), (250, 253, 255)))
    return m


@T.model
def PhoenixPeak():
    """a mountain for the horizon, 300 wide, 260 high: columns of ice that rise to three summits"""
    r = np.random.default_rng(14)
    m = T.Set("PhoenixPeak", grow=1.5, reach=60)
    tops, at = ((-14, 8, 250, 150), (62, -22, 176, 112), (-88, 26, 138, 96)), []
    for _ in range(6000):
        x, z = r.uniform(-160, 160), r.uniform(-120, 120)
        if all(math.hypot(x - a, z - b) > 33 for a, b in at):
            at.append((x, z))
    for x, z in at:
        h, (cx, cz) = max((H * max(1 - math.hypot(x - a, (z - b) * 1.15) / R, 0) ** 1.15, (a, b)) for a, b, H, R in tops)
        if h < 14:
            continue
        h += r.uniform(-9, 9)
        s = r.uniform(43, 56)
        lean = np.array((z - cz, 0, cx - x)) / 150 * 11
        m.add(brick((s, h + 30, s * r.uniform(.8, 1)), .13, (.56, .6)), "ice", at=(x, h / 2 - 15, z), rot=(lean[0] + r.uniform(-4, 4), r.uniform(0, 90), lean[2] + r.uniform(-4, 4)),
              tone=((28, 84, 196), (104, 180, 248)) if r.random() < .24 else ((44, 104, 212), (246, 252, 255)))
    return m


@T.model
def PhoenixFlower():
    """a flower of ice, 9 studs: its petals turn about 0, 6, 0 (they stand upright here, their inner side toward -Z)"""
    m = T.Set("PhoenixFlower", loose=True, grow=1.4, least=300)
    r = np.random.default_rng(2)
    m.add(brick((1.5, 6.6, 1.5), .3, (.62, .62)), "ice", at=(0, 3.1, 0), rot=(0, 20, 0), part="Stem")
    for i in range(6):
        d, h = way(i * 60 + 11), r.uniform(1.8, 3.4)
        m.add(brick((1.25, h, 1.25), .28, (.35, .35)), "deepice" if i % 2 else "ice", at=tuple(d * 1.35 + (0, h * .42, 0)), rot=tuple(np.array((d[2], 0, -d[0])) * 24), part="Stem")
    feather(m, "teal", (0, 6, .35), (0, 11.4, .95), 2.9, .5, 0, "Petal", face=(0, 0, 1), tone=((58, 130, 232), (206, 250, 255)), point=.5)
    feather(m, "lilac", (0, 6, .2), (0, 9.2, .3), 2, .5, 0, "Inner", face=(0, 0, 1), point=.5)
    m.add(S.ball((1.7, 1.7, 1.7), 10, 7), "glow", at=(0, 6.5, 0), part="GlowHeart")
    return m


@T.model
def PhoenixFeather():
    """one long feather of the wings, 4.6 studs, its quill at 0, 0, 0, its flat side toward -Z"""
    m = T.Set("PhoenixFeather", loose=True, grow=1, least=700)
    feather(m, "teal", (0, .7, 0), (.35, 4.6, 0), 1.05, .16, .1, "Vane", tone=((66, 90, 214), (130, 240, 250)), point=.55)
    feather(m, "frost", (0, .75, 0), (.24, 3.9, 0), .3, .26, .1, "Vane")
    m.add(S.tube([(0, 0, 0), (.02, .9, 0)], [.05, .08], 6), "frost", part="Vane")
    m.add(S.ball((.5, .95, .3), 10, 6), "glow", at=(.27, 3.85, 0), rot=(0, 0, -7), part="GlowDrop")
    return m


if __name__ == "__main__":
    T.run("Phoenix")
