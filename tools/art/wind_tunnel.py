"""wind_tunnel (owner, 2026-12-22: "PLan with me to design a better training system to be more fun and incorporate the updates in there
too"; of three sketches they picked the Wind Tunnel): its 14 models, soft-edged blocks fused into closed skins like the films' clouds.
    blender -b --factory-startup -t 4 -P tools/art/wind_tunnel.py -- [Model ...] [views] [tunnel]
writes assets/models/WindTunnel/WindTunnel.glb + .json (only when no model is named); `python tools/wind_tunnel_swap.py` installs it.
"views" renders qa/tunnel-art/tmp/<Model>_<0-5>.jpg, "tunnel" the whole tunnel from the player's camera (tunnel_<0-1>.jpg, near_*.jpg).

Written in the game's own axes, in studs: x right, y up, z toward the player, who looks to -Z. Parts: <Model> painted, <Model>_Tint and
<Model>_Tint2 near white (the game colours them; COLORS holds the colours they start with), <Model>_Glow for Neon.
    RingA cloud wreath, RingB wind machine, RingC stars and crystals   open to radius 28, at most 42 outside and 14 deep; origin the middle
    FanHouse, FanBlades   radius 40, faces +Z; the blades turn about Z through the origin
    GateFrame             opening 14 x 24, 17 wide; origin the middle of the opening. The price goes on the plate PLATE, a crest on FOOT
    GateDoorL, GateDoorR, GateLock   together they fill the opening; origin the frame's
    CrestSize, CrestSpeed, CrestGlide   9 wide; origin their foot
    Feather               3.6 long, tip to +Y; origin the middle
    StormPuff             12 wide, 8 high, its face to +Z; origin the middle"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import blockkit as K  # noqa: E402
import studlib as S  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
K.OUT = os.path.join(ROOT, "assets", "models", "WindTunnel")
QA = os.path.join(ROOT, "qa", "tunnel-art")
B = np.array(((-1, 0, 0), (0, 0, 1), (0, 1, 0)), float)             # the game's axes -> Blender's
UP, OUT, NEAR = (0, 1, 0), "out", (0, 0, 1)

# what a block is painted with: its foot and its head
CLOUD = ((176, 184, 240), (255, 255, 255))
PLAIN = ((218, 200, 214), (255, 255, 255))
DEEP = ((176, 148, 174), (226, 208, 230))                           # the second tone of a coloured part; a little mauve, so that gold and orange get no olive shade
PALE = ((182, 192, 240), (255, 255, 255))
GOLD, GOLD2 = ((224, 130, 20), (255, 194, 50)), ((255, 180, 40), (255, 226, 114))     # the first gear's blue sky pulls gold toward lemon, the last one's violet toward orange: this is between them
STAT, STAT2 = ((222, 188, 198), (255, 240, 238)), ((172, 140, 160), (222, 198, 214))  # under the colour of a stat, the same way
LIGHT, LIGHT2 = ((255, 255, 255), (255, 255, 255)), ((240, 240, 240), (240, 240, 240))
STEEL, NAVY = ((104, 112, 160), (186, 196, 232)), ((22, 20, 58), (38, 34, 88))
SLATE, SLATE2, SLATE3 = ((58, 56, 104), (104, 104, 164)), ((72, 70, 124), (126, 126, 188)), ((50, 48, 92), (90, 90, 148))
INK, IVORY = ((14, 6, 40), (30, 14, 74)), ((206, 198, 240), (255, 252, 255))
WHITE = ((255, 255, 255), (255, 255, 255))
# the colours the parts start with in the place; the game changes the Tint and Glow ones. The rings and the fan keep to the wind's colour, white
# and pale light: gold is for what to catch (feathers) and to buy (gates), dark is for what to dodge. The glow colours look dull here because Neon
# is far brighter in the game (seen in Studio 2026-12-22: 70 shows as 57, 104 as 174, everything from 140 on as white); the lights of the
# rings, the fan and the gates get theirs from src/client/Flight/WindTunnel.luau
COLORS = {"RingA_Tint": (255, 255, 255), "RingA_Tint2": (143, 227, 210), "RingB_Tint": (111, 176, 255), "RingB_Tint2": (255, 255, 255), "RingB_Glow": (205, 132, 92),
          "RingC_Tint": (176, 140, 255), "RingC_Tint2": (226, 238, 255), "RingC_Glow": (205, 138, 106), "FanHouse_Tint": (111, 176, 255), "FanHouse_Glow": (205, 132, 92),
          "GateFrame_Tint": (255, 197, 46), "GateFrame_Glow": (140, 124, 80), "CrestSize_Tint": (255, 197, 46), "CrestSpeed_Tint": (255, 74, 94), "CrestSpeed_Glow": (215, 124, 52),
          "CrestGlide_Tint": (63, 178, 255), "Feather_Glow": (215, 124, 62), "StormPuff_Glow": (215, 130, 44)}
TRIS = {"RingA": 3500, "RingB": 3500, "RingC": 3500, "Fan": 5000, "GateFrame": 2500, "GateDoor": 1500, "CrestSize": 1200, "CrestSpeed": 1200, "CrestGlide": 1200,
        "Feather": 500, "StormPuff": 2500}
PLATE = ((0, 15.9, 2.7), (10, 3.4))                                 # the middle of the sunk plate for the price, and its size
FOOT = (0, 18.2, 0)                                                 # where a crest stands on the frame


def turn(x=0, y=0, z=0):
    """turned about x, then y, then z, in degrees"""
    r = Matrix.Rotation
    return np.array(r(math.radians(z), 3, "Z") @ r(math.radians(y), 3, "Y") @ r(math.radians(x), 3, "X"))


def mix(a, b, k):
    return tuple(a[i] + (b[i] - a[i]) * k for i in range(3))


# ------------------------------------------------------------------------------------------------ bodies that are not boxes

class Body(tuple):
    """a block of another shape for blockkit's heap: three numbers for its size, and make(bevel) -> verts, normals, faces"""


_box = K._box
K._box = lambda size, bevel, taper: size.make(bevel) if isinstance(size, Body) else _box(size, bevel, taper)


def plate(pts, deep, soft=False):
    """an outline (x, y), counter-clockwise, cut out of a slab `deep` studs thick, its edges bevelled; soft: round about, for feathers"""
    p = np.array(pts, float)
    d = np.roll(p, -1, 0) - p
    d /= np.linalg.norm(d, axis=1)[:, None]
    n = np.stack([-d[:, 1], d[:, 0]], 1)                            # into the shape, one an edge
    m = np.roll(n, 1, 0)
    into = (n + m) / (1 + (n * m).sum(1))[:, None]
    into /= np.maximum(np.linalg.norm(into, axis=1) / 1.3, 1)[:, None]          # sharp corners and notches keep their bevel small
    k = len(p)

    def make(e):
        side = [tuple(-(a + b) / np.linalg.norm(a + b)) + (0,) for a, b in zip(n, m)]
        if not e:
            v = [(*q, z) for z in (deep / 2, -deep / 2) for q in p]
            f = [list(range(k)), list(range(2 * k - 1, k - 1, -1))] + [[i, k + i, k + (i + 1) % k, (i + 1) % k] for i in range(k)]
            return np.array(v) @ B.T, np.array(side + side, float) @ B.T, f
        e = np.full((k, 1), float(e))
        for _ in range(40):                                         # a short edge gets a smaller bevel, so that it never turns round
            q = p + into * e
            left = ((np.roll(q, -1, 0) - q) * d).sum(1) / ((np.roll(p, -1, 0) - p) * d).sum(1)
            if left.min() > .2:
                break
            i = np.flatnonzero(left <= .2)
            e[np.unique([i, (i + 1) % k])] *= .85
        v = [(*q, z) for ring, zs in ((p + into * e, e * 0 + deep / 2), (p, deep / 2 - e), (p, e - deep / 2), (p + into * e, e * 0 - deep / 2)) for q, z in zip(ring, zs[:, 0])]
        nor = [(0, 0, 1)] * k + side + side + [(0, 0, -1)] * k
        f = [list(range(k)), list(range(4 * k - 1, 3 * k - 1, -1))]
        for r in range(3):
            f += [[r * k + i, (r + 1) * k + i, (r + 1) * k + (i + 1) % k, r * k + (i + 1) % k] for i in range(k)]
        return np.array(v) @ B.T, np.array(nor, float) @ B.T, f
    b = Body((*(p.max(0) - p.min(0)), deep))
    b.make, b.soft, b.deep = make, soft, deep
    return b


def gem(n, prof, spin=0.0):
    """n flat sides round the y axis through the rings prof = [(height, radius)]; radius 0 = a point"""
    def make(_):
        v, rings, f = [], [], []
        for h, r in prof:
            m = 1 if r == 0 else n
            rings.append(list(range(len(v), len(v) + m)))
            v += [(r * math.sin(a), h, r * math.cos(a)) for a in (math.tau * i / n + math.radians(spin) for i in range(m))]
        for a, b in zip(rings, rings[1:]):
            for i in range(n):
                q = [a[i % len(a)], a[(i + 1) % len(a)], b[(i + 1) % len(b)], b[i % len(b)]]
                f.append([j for t, j in enumerate(q) if j not in q[:t]])
        f += [rings[0][::-1]] * (len(rings[0]) > 1) + [rings[-1]] * (len(rings[-1]) > 1)
        v = np.array(v, float)
        mid = v.mean(0)
        w = v - mid
        return v @ B.T, (w / np.linalg.norm(w, axis=1)[:, None]) @ B.T, f
    r = max(r for _, r in prof)
    b = Body((2 * r, prof[-1][0] - prof[0][0], 2 * r))
    b.make, b.flat = make, True
    return b


# ------------------------------------------------------------------------------------------------ a heap that knows how each block is painted

REC = []                                                            # one entry a block; its number travels through blockkit as its colour


def sew(v, f, c, n):
    """blockkit drops triangles without area; where one of them joined a long edge to two short ones, the long edge's triangle is cut in two"""
    _, at = np.unique(np.round(v / 1e-4).astype(np.int64), axis=0, return_inverse=True)
    at = at.reshape(-1)
    edge = {(at[t[i]], at[t[(i + 1) % 3]]): (k, i) for k, t in enumerate(f) for i in range(3)}
    lone = [e for e in edge if e[::-1] not in edge]
    v, f, c, n = list(v), [list(t) for t in f], list(c), list(n)
    for a, b in lone:
        k, i = edge[(a, b)]
        for m in [y for x, y in lone if x == b and (y, a) in edge and (a, y) not in edge]:
            p, q, r = f[k][i], f[k][(i + 1) % 3], f[k][(i + 2) % 3]
            mid = v[next(j for j in range(len(at)) if at[j] == m)]
            d = v[q] - v[p]
            s = (mid - v[p]) @ d / (d @ d)
            if not 0 < s < 1 or np.linalg.norm(v[p] + s * d - mid) > 1e-3:
                continue
            v.append(mid)
            c.append(c[p])
            n.append(n[p] * (1 - s) + n[q] * s)
            f[k] = [p, len(v) - 1, r]
            f.append([len(v) - 1, q, r])
            break
    return np.array(v), np.array(f), np.array(c), np.array(n)


class Blocks(K.Heap):
    def __init__(self, bevel=.12):
        super().__init__(None, bevel)

    def put(self, c, size, rot=(0, 0, 0), col=PLAIN, up=UP, taper=(1, 1), bevel=None, cut=False, side=.86):
        """a block in the game's axes; col = (foot, head), which run along `up`; taper = (x, z) of its top against its foot; side: how much
        darker a plate's edge is than its face, a gem's far side than its near one"""
        R, c = rot if isinstance(rot, np.ndarray) else turn(*rot), np.array(c, float)
        if up is OUT:
            up = (c[0], c[1], 0)
        size = size if isinstance(size, Body) else (size[0], size[2], size[1])
        b = self.bevel * min(size) if bevel is None else bevel
        R, at = B @ R @ B.T, B @ c
        d = B @ (np.array(up, float) / np.linalg.norm(up))
        s = (K._box(size, b, taper)[0] @ R.T + at) @ d
        kind = "flat" if getattr(size, "flat", 0) else "plate" if hasattr(size, "deep") and not size.soft else "box"
        REC.append((d, s.min(), max(s.max() - s.min(), 1e-6), np.array(col[0], float), np.array(col[1], float), kind, R @ B @ np.array((0, 0, 1.0)), at,
                    getattr(size, "deep", 0) / 2, side))
        i = (len(REC) - 1, 0, 0)
        (self.cuts if cut else self.blocks).append((Vector(at), size, Matrix(R), b, (i, i), taper))
        return self

    def mesh(self, one=False):
        """blockkit's fused skin, each block in its own paint: plates keep hard corners, gems a tone a side"""
        v, f, c, n = sew(*super().mesh(one))
        ids = np.rint(c[:, 0]).astype(int)
        at, V, C, N, T = {}, [], [], [], []
        for t in f:
            d, lo, span, foot, head, kind, ax, mid, half, side = REC[ids[t[0]]]
            p = v[t]
            row = []
            if kind != "box":
                g = np.cross(p[1] - p[0], p[2] - p[0])
                g /= max(np.linalg.norm(g), 1e-12)
                k = g @ ax
            for q, j in zip(p, t):
                m, tone = n[j], 1.0
                if kind == "flat":
                    m, tone = g, side - .06 + (1.1 - side) * (.5 + .5 * float(g @ (.36, .48, .8)))
                elif kind == "plate":
                    m = g if abs(k) > .999 or abs(k) < .01 else ax * np.sign(k) if abs((q - mid) @ ax) > half - 1e-3 else (g - k * ax) / np.linalg.norm(g - k * ax)
                    tone = 1 if abs(m @ ax) > .5 else side
                key = (j, *np.round(m, 3), round(tone, 3))
                if key not in at:
                    at[key] = len(V)
                    u = min(max((q @ d - lo) / span, 0), 1)
                    V.append(q)
                    N.append(m)
                    C.append(np.minimum((foot * (1 - u) + head * u) * tone, 255))
                row.append(at[key])
            T.append(row)
        return np.array(V), np.array(T), np.array(C), np.array(N)


def ring(h, a, r, z, size, rot=(0, 0, 0), **k):
    """a block on the ring at the angle a, r from the middle: its size counts along the ring, outward and deep"""
    t = math.radians(a)
    return h.put((r * math.cos(t), r * math.sin(t), z), size, turn(0, 0, a - 90) @ turn(*rot), **k)


def star(r, k=.5, n=5, up=90):
    return [((r if i % 2 == 0 else r * k) * math.cos(t), (r if i % 2 == 0 else r * k) * math.sin(t)) for i in range(2 * n) for t in [math.radians(up + 180 * i / n)]]


def petal(L, w, root=.3):
    """a broad feather along +x from its root at 0"""
    up = [(0, root / 2), (.3, .43), (.66, .5), (.88, .36)]
    return [(x * L, -y * w) for x, y in up] + [(L, 0)] + [(x * L, y * w) for x, y in up[::-1]]


def move(pts, at=(0, 0), a=0.0, k=1.0):
    c, s = math.cos(math.radians(a)) * k, math.sin(math.radians(a)) * k
    return [(at[0] + x * c - y * s, at[1] + x * s + y * c) for x, y in pts]


def slab(w, h, deep):
    """a flat board with hard corners"""
    return plate([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], deep)


def grow(pts, e):
    """the outline e studs wider all round"""
    p = np.array(pts, float)
    d = np.roll(p, -1, 0) - p
    d /= np.linalg.norm(d, axis=1)[:, None]
    n = np.stack([d[:, 1], -d[:, 0]], 1)
    m = np.roll(n, 1, 0)
    return [tuple(q) for q in p + (n + m) / np.maximum(1 + (n * m).sum(1), .5)[:, None] * e]


def quill(L, w, bend, at=(0, 0), a=0.0):
    """a feather bowed to the left, its quill at `at`, its tip L further along +y turned by a: the outlines of its broad half, its
    notched half, its shaft and the whole of it"""
    def on(t, side):                                                # a point beside the shaft, side in studs to the right
        dx = 2 * bend * t / L
        k = math.hypot(1, dx)
        return (bend * t * t + side / k, t * L - side * dx / k)
    broad = [(.2, .27), (.38, .5), (.6, .55), (.76, .48), (.9, .28), (1, 0)]
    cut = [(.15, .26), (.33, .54), (.35, .24), (.43, .5), (.57, .55), (.585, .25), (.67, .46), (.86, .32), (1, 0)]
    mid = (.82, .5)
    left = [on(t, .04 * w) for t in (.18, *mid[::-1])] + [on(t, -k * w) for t, k in broad[::-1]]
    right = [on(t, k * w) for t, k in cut] + [on(t, -.04 * w) for t in (*mid, .17)]
    rib = [on(t, k * w) for t, k in ((0, .1), (.35, .1), (.65, .075), (.96, .035))] + [on(t, -k * w) for t, k in ((.96, .035), (.65, .075), (.35, .1), (0, .1))]
    whole = [on(t, k * w) for t, k in cut] + [on(t, -k * w) for t, k in broad[-2::-1]]
    return [move(p, at, a) for p in (left, right, rib, whole)]


# ------------------------------------------------------------------------------------------------ the tunnel

def RingA():
    """eight big heaps of cloud in a wreath, every second one in the second colour, two low blocks where they meet"""
    r = np.random.default_rng(12)
    hs = Blocks(.27), Blocks(.27)
    for i in range(8):
        h, a = hs[i % 2], 45 * i + 22.5
        for da, rad, z, s in ((-9, 36.0, -.4, 9.2), (3.5, 36.5, -1.2, 9.4), (-3.5, 32.6, 1.6, 8.2), (9.5, 33.4, .6, 9.4), (.5, 35.4, 3.4, 7.2), (17.5, 35.2, -.6, 7.4), (-17, 33.8, .6, 7.0)):
            k = s * r.uniform(.97, 1.04)
            ring(h, a + da, rad, z, (k * 1.12, k, k), tuple(r.uniform(-7, 7, 3)), col=((204, 172, 220), WHITE[0]) if i % 2 else CLOUD, up=OUT)
    a, b = K.shards(hs)
    return {"_Tint": a, "_Tint2": b}


def RingB():
    """a wind machine: an eight-sided casing, a lamp on each corner, and sixteen broad blades that all turn the wind the same way"""
    case, vanes, lamp = Blocks(.11), Blocks(.13), Blocks(.2)
    for i in range(8):
        a = 45 * i
        ring(case, a, 37.2, 0, (26, 5.0, 9.4), col=DEEP, up=NEAR)
        ring(case, a + 22.5, 38.1, 0, (9.6, 6.8, 12.4), col=PLAIN, up=NEAR)
        ring(case, a, 37.6, 0, (6.4, 5.6, 11.4), col=PLAIN, up=NEAR)
        ring(lamp, a + 22.5, 38.1, 6.0, (5.6, 4.2, 2.2), col=WHITE)
        for d in (-11.25, 11.25):
            ring(vanes, a + d, 32.3, .4, (8.6, 7.8, 3.2), (0, 38, 0), col=PALE, up=OUT)
    a, b = K.shards((case, vanes))
    return {"_Tint": a, "_Tint2": b, "_Glow": lamp.mesh()}


def crystal(h, at, lean, L, w, col, z=0.0, tip=.36):
    """a crystal of six sides that grows from the point `at` of the ring: lean in the ring's plane, z toward the player, in degrees"""
    return h.put(at, gem(6, [(0, w * .42), (L * (1 - tip), w * .5), (L, 0)], 30), turn(0, 0, lean - 90) @ turn(z, 0, 0), col=col, up=(math.cos(math.radians(lean)), math.sin(math.radians(lean)), 0), side=.7)


def RingC():
    """a constellation: six stars with a heart of light, joined by beams with a line of light in them, and white crystals that grow out of every beam"""
    frame, rock, glow = Blocks(.12), Blocks(0), Blocks(.1)
    ICE = ((124, 152, 238), (255, 255, 255))
    for i in range(6):
        a = 90 + 60 * i
        t = math.radians(a)
        at = (34.7 * math.cos(t), 34.7 * math.sin(t), 0)
        frame.put(at, plate(star(7.2, .55, up=a), 6.4), col=PLAIN, up=NEAR, bevel=.6)
        glow.put(at, plate(star(4.8, .55, up=a), 7.8), col=WHITE, bevel=.4)
        m = a + 30
        ring(frame, m, 30.75, 0, (27, 5, 5.2), col=DEEP, up=NEAR)
        ring(glow, m, 30.75, 0, (24, 1.5, 5.9), col=WHITE)
        c = np.array((math.cos(math.radians(m)), math.sin(math.radians(m)), 0))
        s = np.array((-c[1], c[0], 0))
        for off, lean, L, w, z in ((0, 0, 11.2, 6.4, 0), (4.8, -20, 9.6, 5.2, 5), (-5.0, 23, 8.6, 5.0, -5), (2.4, -6, 7.6, 4.6, 34), (-2.6, 9, 7.0, 4.4, -36), (8.0, -36, 6.0, 4.2, -8)):
            crystal(rock, tuple(c * 30.7 + s * off), m + lean, L, w, ICE, z)
    a, b = K.shards((frame, rock))
    return {"_Tint": a, "_Tint2": b, "_Glow": glow.mesh()}


def FanHouse():
    """the ring the propeller turns in, its motor on four arms behind it, and a ring of light inside"""
    case, iron, glow = Blocks(.13), Blocks(.12), Blocks(.16)
    for i in range(16):
        ring(case, 22.5 * i, 36.1, 0, (14.6, 6.4, 13 if i % 2 else 15), col=PLAIN if i % 2 else DEEP, up=NEAR)
        ring(glow, 22.5 * i + 11.25, 32.7, 4.4, (10.4, 2.6, 3.4), col=WHITE)
    for i in range(4):
        a = 45 + 90 * i
        ring(iron, a, 21, -8.4, (6.4, 30, 4.4), col=STEEL, up=NEAR)
        ring(iron, a, 36.0, -1, (8.4, 7.4, 17.4), col=STEEL, up=NEAR)
    iron.put((0, 0, -9.4), gem(8, [(-5, 8.4), (-3.4, 10), (4.4, 10), (5.4, 9)], 22.5), (90, 0, 0), col=STEEL, up=NEAR)
    a, b = K.shards((iron, case))
    return {"": a, "_Tint": b, "_Glow": glow.mesh()}


def FanBlades():
    """a toy propeller: four fat white paddles with red tips on a round red hub"""
    h = Blocks(.13)
    PAD, TIP, RED = ((206, 212, 244), (255, 255, 255)), ((210, 30, 46), (255, 82, 78)), ((190, 26, 42), (255, 82, 78))
    root = [(5, -4), (10, -8), (17, -10.6), (22.6, -11), (22.6, 7.6), (17, 7.6), (10, 6), (5, 4)]
    end = [(22.6, -11.4), (26.6, -9.8), (29.6, -6.2), (31, -1.6), (30, 3.2), (27, 6.6), (22.6, 8)]
    for i in range(4):
        R = turn(0, 0, 90 * i) @ turn(-24, 0, 0)
        up = R @ np.array((0, 1.0, 0))
        h.put((0, 0, 0), plate(root, 3.4, True), R, col=PAD, up=up, bevel=.7)
        h.put((0, 0, 0), plate(end, 4.2, True), R, col=TIP, up=up, bevel=.8)
        h.put(tuple(R @ np.array((9.4, 0, 0))), (3.4, 3.4, 5.2), R, col=STEEL, up=NEAR)
    h.put((0, 0, 0), gem(12, [(-4.2, 7.6), (3.4, 8.4), (5, 7.2)]), (90, 0, 0), col=RED, up=NEAR)
    h.put((0, 0, 0), gem(12, [(4, 5.6), (7.2, 4.9), (9.4, 3.0), (10, 0)]), (90, 0, 0), col=PAD, up=NEAR)
    return {"": h.mesh()}


# ------------------------------------------------------------------------------------------------ the gates

def GateFrame():
    """an arch of stacked blocks on a bank of cloud, light all round its opening, a board with a sunk plate over it"""
    paint, tint, glow = Blocks(.16), Blocks(.1), Blocks(.1)
    for s in (-1, 1):
        for i in range(4):
            tint.put((s * 7.97, -9 + 6 * i, 0), (1.06, 6.3, 6.6 if i % 2 else 5.8), col=STAT if i % 2 else STAT2)
        tint.put((s * 7.8, -12.6, 0), (.9, 1.6, 5.2), col=STAT)
        for i in range(5):
            glow.put((s * 7.27, -9.6 + 4.8 * i, 0), (.5, 5.0, 4.8 - .14 * (i % 2)), col=LIGHT2 if i % 2 else LIGHT, bevel=.12)
        tint.put((s * 7.25, 14.6, 0), (2.5, 2.6, 5), col=STAT2)
        for y, d in ((11.6, 8.2), (-11.2, 8)):
            paint.put((s * 7.72, y, 0), (1.2, 2.4, d), col=GOLD2, bevel=.2)
        paint.put((s * 5.7, 15.9, 0), (.9, 3, 7), col=GOLD2, bevel=.2)
    for i in range(3):
        for s in (-1, 1):
            glow.put((-4.67 + 4.67 * i, s * 12.27, 0), (4.9, .5, 4.7 - .14 * (i % 2)), col=LIGHT2 if i % 2 else LIGHT, bevel=.12)
    tint.put((0, 13.15, 0), (17, 1.6, 7), col=STAT)
    tint.put((0, 15.9, 0), (12.8, 4.6, 6), col=STAT)
    tint.put((0, 15.9, 3.3), slab(10, 3.4, 2), col=STAT, bevel=.04, cut=True)
    paint.put((0, 15.9, 2.35), slab(10.5, 3.9, .7), col=NAVY, bevel=.05)
    r = np.random.default_rng(5)
    for x, y, z, sx, sy, sz in ((-2.8, -15.1, .1, 7.4, 5.4, 8.8), (3.4, -15.4, .3, 7.4, 6.0, 9.4), (-4.3, -15.7, 3.3, 5.2, 4.2, 5.0), (1.6, -15.2, 3.7, 5.4, 4.4, 5.0), (-4.0, -15.4, -3.2, 5.0, 4.0, 4.8), (3.8, -15.6, -3.2, 5.0, 4.0, 4.8)):
        paint.put((x, y, z), (sx, sy, sz), tuple(r.uniform(-5, 5, 3)), col=CLOUD, bevel=.27 * min(sx, sy, sz))
    for s in (-1, 1):                                               # half a cloud at each end: the sister beside it has the other half
        paint.put((s * 8.5, -14.9, 0), (6.6, 4.9, 8.4), col=CLOUD, bevel=1.32)
        paint.put((s * 8.5, -16.2, 2.9), (4.6, 3.6, 4.8), col=CLOUD, bevel=.97)
        paint.put((s * 13.5, -16, 0), slab(10, 8, 30), bevel=.04, cut=True)
    return {"": paint.mesh(), "_Tint": tint.mesh(), "_Glow": glow.mesh()}


def door(s):
    """one shutter: five rows of blocks, its teeth lock into the other's; its outer edges reach into the frame, so that no light shows"""
    h = Blocks(.1)
    ys = np.linspace(-12.3, 12.3, 6)
    for i in range(5):
        lo, hi, w = ys[i] - .14 * (i > 0), ys[i + 1] + .14 * (i < 4), 7.3 + (.9 if (i % 2 == 0) == (s < 0) else -.85)
        for a, b, d, c in ((0, .5, 3.5, SLATE), (.45, 1, 2.8, SLATE3)) if i % 2 == 0 else ((0, 1, 3.15, SLATE2),):
            h.put((s * (7.3 - w * (a + b) / 2), (lo + hi) / 2, 0), (w * (b - a), hi - lo, d), col=c)
    return h.mesh()


def GateLock():
    """a fat gold padlock, as the game's own lock picture"""
    h = Blocks(.16)
    h.put((0, -1.6, 3.0), (7.2, 5.8, 3.0), col=GOLD)
    h.put((0, -1.6, 3.25), (5.8, 4.4, 3.2), col=GOLD2, bevel=.4)
    for s in (-1, 1):
        h.put((s * 2.2, 2.2, 3.0), (1.5, 3.0, 1.74), col=STEEL)
        h.put((s * 1.7, 4.3, 3.0), (1.5, 2.6, 1.62), (0, 0, s * 38), col=STEEL)
    h.put((0, 5.1, 3.0), (2.9, 1.5, 1.7), col=STEEL)
    h.put((0, -.95, 5.0), (1.8, 1.7, 2.2), col=NAVY, cut=True, bevel=.4)
    h.put((0, -2.5, 5.0), (1.1, 1.9, 2.0), col=NAVY, cut=True, bevel=0)
    return {"": h.mesh()}


# ------------------------------------------------------------------------------------------------ the crests

def crest(parts, wide=9.0):
    """made 9 wide and stood on its foot"""
    v = np.concatenate([game(m[0]) for m in parts.values()])
    lo, hi = v.min(0), v.max(0)
    k = wide / (hi[0] - lo[0])
    at = B @ np.array(((lo[0] + hi[0]) / 2, lo[1], 0))
    return {n: ((m[0] - at) * k, *m[1:]) for n, m in parts.items()}


def cup(parts, knots):
    """bowed back in straight pieces between the heights knots = [(y, how far toward the player)], so that it is a feather from the side too;
    every part is cut at those heights first, else long triangles would let one part show through another"""
    ys, zs = np.array(knots, float).T
    slope = np.diff(zs) / np.diff(ys)
    out = {}
    for name, (v, f, c, m) in parts.items():
        v, m, c, f = list(game(v)), list(game(m)), list(c), [list(t) for t in f]
        for h in ys[1:-1]:
            mid, done = {}, []
            for t in f:
                k = [v[i][1] - h for i in t]
                k = [0 if abs(q) < 1e-5 else q for q in k]
                if min(k) >= 0 or max(k) <= 0:
                    done.append(t)
                    continue
                poly = []
                for a in range(3):
                    i, j, p, q = t[a], t[(a + 1) % 3], k[a], k[(a + 1) % 3]
                    poly.append((i, p))
                    if p * q < 0:
                        if (i, j) not in mid:
                            s = p / (p - q)
                            mid[(i, j)] = mid[(j, i)] = len(v)
                            v.append(np.array((*(v[i] + s * (v[j] - v[i])),)) * (1, 0, 1) + (0, h, 0))
                            c.append(c[i] + s * (c[j] - c[i]))
                            m.append(m[i] + s * (m[j] - m[i]))
                        poly.append((mid[(i, j)], 0))
                for part in ([i for i, q in poly if q >= 0], [i for i, q in poly if q <= 0]):
                    done += [[part[0], part[a], part[a + 1]] for a in range(1, len(part) - 1)]
            f = done
        v, m = np.array(v), np.array(m)
        left, right = [np.clip(np.searchsorted(ys, v[:, 1] + e) - 1, 0, len(slope) - 1) for e in (-1e-4, 1e-4)]
        m[:, 1] -= (slope[left] + slope[right]) / 2 * m[:, 2]
        v[:, 2] += np.interp(v[:, 1], ys, zs)
        out[name] = (v @ B.T, np.array(f), np.array(c), (m / np.linalg.norm(m, axis=1)[:, None]) @ B.T)
    return out


def CrestSize():
    """a pair of wings as the game's own wing picture: a gold upper edge, short white feathers under it, long blue ones under those"""
    white, gold = Blocks(.16), Blocks(.16)
    SKY, SNOW = ((176, 220, 255), (58, 148, 242)), ((255, 255, 255), (208, 228, 255))
    for s in (-1, 1):
        for x, y, u, v, w, z, col in ((2.4, 5.9, 4.7, 5.5, 1.6, -.3, SKY), (1.7, 5.6, 4.6, 3.9, 1.9, -.3, SKY), (1.2, 5.0, 3.8, 2.25, 1.9, -.3, SKY), (.7, 4.4, 2.35, 1.1, 1.8, -.3, SKY),
                                      (2.3, 5.9, 4.1, 5.2, 1.5, .2, SNOW), (1.4, 5.2, 3.3, 3.45, 1.7, .2, SNOW), (.45, 4.6, 1.0, .5, 1.6, .2, SNOW)):
            L, a = math.dist((x, y), (u, v)), math.degrees(math.atan2(v - y, u - x))
            p = move([(0, -.36 * w), (.66 * L, -.5 * w), (L, -.13 * w), (L, .13 * w), (.66 * L, .5 * w), (0, .36 * w)], (x, y), a)
            p = p if s > 0 else [(-q, t) for q, t in p[::-1]]
            white.put((0, 0, z), plate(p, 1.3, True), col=col, up=(s * (u - x), v - y, 0), bevel=.26)
        for (x, y), (u, v), w, d in (((.1, 4.1), (1.9, 6.0), 1.0, 2.3), ((1.7, 5.8), (4.4, 7.3), .85, 2.1)):
            gold.put((s * (x + u) / 2, (y + v) / 2, 0), (w, math.dist((x, y), (u, v)) + .3, d), (0, 0, -s * math.degrees(math.atan2(u - x, v - y))), col=STAT)
    gold.put((0, .55, 0), (3.2, 1.1, 2.7), col=STAT, taper=(.8, .9))
    a, b = K.shards((gold, white))
    return crest({"": b, "_Tint": a})


BOLT = [(-4.9, -.9), (-1.5, -.6), (-1.5, -1.9), (2.2, -1.0), (2.4, -2.5), (5.2, .3), (1.5, 2.6), (1.9, 1.15), (-.7, .35), (-.9, 1.5)]


def CrestSpeed():
    """a bolt of lightning that ends in an arrow, up and away"""
    red, hot = Blocks(.12), Blocks(.12)
    p = move(BOLT, (0, 3.9), 27)
    red.put((0, 0, 0), plate(grow(p, .5), 1.8), col=STAT, bevel=.25)
    hot.put((0, 0, 0), plate(p, 2.7), col=WHITE, bevel=.2)
    red.put((-.6, .7, 0), (3.6, 1.4, 2.4), col=STAT, taper=(.8, .9))
    red.put((-.4, 1.8, 0), (1.6, 2.4, 1.6), col=STAT)
    return crest({"_Tint": red.mesh(), "_Glow": hot.mesh()})


def CrestGlide():
    """a big soft feather that glides on a curl of wind"""
    wind, soft = Blocks(.2), Blocks(.16)
    curl = [(2.2 + r * math.cos(math.radians(a)), 2.1 + r * math.sin(math.radians(a))) for a, r in ((-90, 1.5), (-38, 1.52), (14, 1.5), (66, 1.46), (118, 1.36), (178, 1.15))]
    path = [(-4.4, .75), (-2.2, .6), (.2, .6)] + curl
    for i, (a, b) in enumerate(zip(path, path[1:])):
        wind.put(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0), (math.dist(a, b) + .5, 1.1, 2.5 - .12 * (i % 2)), (0, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))), col=PLAIN)
    left, right, shaft = [[(-x, y) for x, y in p[::-1]] for p in quill(9.4, 3.5, 1.5)[:3]]
    left, right, shaft = [move(p, (-4.4, 3.0), -72) for p in (left, right, shaft)]
    soft.put((0, 0, 0), plate(left, 1.8, True), col=((122, 186, 255), (214, 234, 255)), up=(.3, .95, 0), bevel=.34)
    soft.put((0, 0, 0), plate(right, 1.5, True), col=((214, 234, 255), (255, 255, 255)), up=(.3, .95, 0), bevel=.28)
    soft.put((0, 0, 0), plate(shaft, 2.2, True), col=((40, 108, 208), (92, 164, 244)), up=(.3, .95, 0), bevel=.12)
    a, b = K.shards((wind, soft))
    return crest({"_Tint": a, "": b})


# ------------------------------------------------------------------------------------------------ what flies in the wind

def Feather():
    """a fat golden feather: a pale half, a deep gold half, and a shaft and a rim of light, so that it shines from far away"""
    h, glow = Blocks(.16), Blocks(.3)
    left, right, shaft, whole = quill(3.47, 1.55, .5, (-.14, -1.8))
    h.put((0, 0, 0), plate(left, .8, True), col=((255, 182, 36), (255, 226, 112)), bevel=.15)
    h.put((0, 0, 0), plate(right, .66, True), col=((226, 120, 14), (255, 176, 36)), bevel=.13)
    glow.put((0, 0, 0), plate([shaft[1], shaft[3], shaft[4], shaft[6], (shaft[6][0] - .04, shaft[6][1] - .8), (shaft[1][0] - .04, shaft[1][1] - .8)], .94, True), col=WHITE, bevel=0)
    glow.put((-.13, -1.48, 0), slab(.33, .64, .44), col=WHITE, bevel=0)
    glow.put((0, 0, 0), plate(grow(whole, .1), .3, True), col=WHITE, bevel=0)
    return cup({"": h.mesh(), "_Glow": glow.mesh()}, ((-1.8, -.14), (.35, .12), (1.8, -.3)))


def StormPuff():
    """the villain's little brother: a dark heap of cloud with a heavy brow, yellow eyes, a grim mouth and two bolts under it; a shade darker
    than he is (tools/art/storm_blocks.py), because the rings of the last gear are violet too"""
    h, glow = Blocks(.25), Blocks(.12)

    def storm(y, k=0.0):
        u = min(max((y + 2.4) / 5.4, 0), 1)
        return tuple(mix(c, (150, 120, 240), k) for c in (mix((24, 11, 72), (54, 32, 138), u), mix((66, 41, 160), (128, 100, 228), u)))
    r = np.random.default_rng(3)
    for x, y, z, sx, sy, sz in ((0, .6, .2, 7.4, 4.2, 4.8), (-3.9, .3, -.5, 4.0, 3.9, 4.4), (3.9, .2, -.6, 3.9, 3.7, 4.2), (-2.2, 2.25, -.7, 4.4, 3.2, 4.2), (1.3, 2.5, -1.1, 4.0, 2.8, 4.2), (3.7, 1.9, -.9, 2.9, 2.6, 3.2),
                                (-1.5, .9, -2.7, 4.6, 3.8, 2.7), (2.2, .7, -2.6, 4.2, 3.4, 2.5), (-2.6, -.9, -.5, 3.8, 1.9, 3.8), (.5, -1.0, -.4, 3.6, 1.8, 4.2), (2.9, -.9, -.6, 3.4, 1.8, 3.6),
                                (-4.8, -.8, .7, 2.0, 1.9, 2.2), (4.7, -.7, .6, 1.9, 1.9, 2.0), (-4.6, 1.9, -.6, 2.1, 1.9, 2.2)):
        h.put((x, y, z), (sx, sy, sz), tuple(r.uniform(-7, 7, 3)), col=storm(y))
    for s in (-1, 1):
        h.put((s * 1.95, 2.0, 2.7), (3.6, 1.2, 1.6), (8, 0, s * 20), col=storm(3, .2), bevel=.24)                  # the brow
        h.put((s * 1.85, .75, 2.4), (2.9, 1.9, .5), col=INK, bevel=.1)
        glow.put((s * 1.85, .75, 2.55), (2.4, 1.4, .6), col=WHITE, bevel=.12)
        h.put((s * 1.5, .67, 2.8), (.8, 1.1, .5), col=((96, 0, 30), (150, 10, 36)), bevel=.08)
        bolt = move([(-.55, 1.2), (-1.2, -.5), (-.2, -.5), (-1.0, -1.85), (1.25, .3), (.3, .3), (.85, 1.2)], (3.2, -2.15))
        glow.put((0, 0, .2), plate(bolt if s > 0 else [(-x, y) for x, y in bolt[::-1]], 1.6), col=WHITE, bevel=.14)
    h.put((0, -.8, 2.35), (3.0, .95, .8), col=INK, bevel=.1)
    for s in (-1, 1):
        h.put((s * 1.7, -1.1, 2.35), (1.1, .9, .74), (0, 0, -s * 34), col=INK, bevel=.1)
        h.put((s * .75, -.75, 2.65), (.62, .6, .6), col=IVORY, taper=(.5, .8), bevel=.06)
    return {"": h.mesh(), "_Glow": glow.mesh()}


MODELS = {"RingA": RingA, "RingB": RingB, "RingC": RingC, "FanHouse": FanHouse, "FanBlades": FanBlades, "GateFrame": GateFrame, "GateDoorL": lambda: {"": door(-1)},
          "GateDoorR": lambda: {"": door(1)}, "GateLock": GateLock, "CrestSize": CrestSize, "CrestSpeed": CrestSpeed, "CrestGlide": CrestGlide, "Feather": Feather, "StormPuff": StormPuff}


# ------------------------------------------------------------------------------------------------ checks

def game(v):
    return np.asarray(v) @ B                                        # Blender's axes -> the game's


def check(name, parts):
    """what the game counts on: closed skins, the sizes of the docstring, triangles; prints the numbers"""
    v = np.concatenate([game(m[0]) for m in parts.values()])
    lo, hi = v.min(0), v.max(0)
    bad = [f"{n or 'painted'} has {K.holes(m[0], m[1])} open edges" for n, m in parts.items() if K.holes(m[0], m[1])]
    r = np.hypot(v[:, 0], v[:, 1])
    if name.startswith("Ring"):
        inner = min(np.hypot(*np.stack([game(m[0])[m[1]][:, i, :2] * (1 - t) + game(m[0])[m[1]][:, (i + 1) % 3, :2] * t]).T.reshape(2, -1)).min()
                    for m in parts.values() for i in range(3) for t in np.linspace(0, 1, 9))
        bad += [w for w, no in ((f"open only to {inner:.2f}", inner < 28), (f"radius {r.max():.2f}", r.max() > 42), (f"{hi[2] - lo[2]:.2f} deep", hi[2] - lo[2] > 14)) if no]
    if name == "GateFrame":
        free = (np.abs(v[:, 0]) < 7) & (np.abs(v[:, 1]) < 12)
        bad += [f"{free.sum()} corners stand in the opening"] * bool(free.any())
    if name.startswith("Fan") and r.max() > 40.01:
        bad.append(f"radius {r.max():.2f}")
    print("  %-10s %5d tris  %s .. %s  r %.1f..%.1f  %s" % (name, sum(len(m[1]) for m in parts.values()), np.round(lo, 2), np.round(hi, 2), r.min(), r.max(),
                                                            " ".join(f"{n or 'painted'}:{len(m[1])}" for n, m in parts.items())), "  <-- " + "; ".join(bad) if bad else "")
    return bad


def gaps(meshes):
    """where one could see through the shut gate: rays from the front, a fifth of a stud apart"""
    from mathutils.bvhtree import BVHTree
    trees = [BVHTree.FromPolygons([tuple(p) for p in game(m[0])], [list(map(int, t)) for t in m[1]]) for m in meshes]
    open_ = [(round(x, 1), round(y, 1)) for x in np.arange(-6.9, 6.95, .2) for y in np.arange(-11.9, 11.95, .2) if all(t.ray_cast((x, y, 50), (0, 0, -1))[0] is None for t in trees)]
    return [f"open at {len(open_)} places: {open_[:9]}"] if open_ else []


def flicker(sets, most=.06):
    """the places where two parts have faces that look the same way in the same plane: they would flicker. sets = [(name, verts, faces)]"""
    tri = []
    for n, v, f in sets:
        p = v[f]
        g = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
        a = np.linalg.norm(g, axis=1)
        k = a > 1e-3
        tri.append((n, p[k], g[k] / a[k, None]))
    out = {}
    for i, (n, p, g) in enumerate(tri):
        for m, q, h in tri[i + 1:]:
            for j in range(len(p)):
                near = np.flatnonzero((h @ g[j] > .9995) & (np.abs((q - p[j][0]) @ g[j]).max(1) < most))
                if not len(near):
                    continue
                e = np.eye(3)[np.argmin(np.abs(g[j]))]
                ax = np.cross(g[j], e)
                ax /= np.linalg.norm(ax)
                F = np.stack([ax, np.cross(g[j], ax)], 1)
                a = p[j] @ F
                for t in near:
                    b = q[t] @ F
                    d = [w for u in (a, b) for w in np.roll(u, -1, 0) - u]
                    gap = max(max((a @ w).min() - (b @ w).max(), (b @ w).min() - (a @ w).max()) for w in (np.array((-y, x)) / max(math.hypot(x, y), 1e-9) for x, y in d))
                    if gap < -.05:
                        key = (n, m)
                        out[key] = max(out.get(key, (0,)), (round(-gap, 2), tuple(np.round(p[j].mean(0), 1)), tuple(np.round(g[j], 2))))
    return [f"{n} and {m} share a plane, {w[0]} wide at {w[1]}, facing {w[2]}" for (n, m), w in out.items()]


# ------------------------------------------------------------------------------------------------ pictures

_mats = {}


def look(name, rgb, glow):
    """the vertex colours times the part's colour, as the game shows them"""
    key = (tuple(rgb), glow)
    if key not in _mats:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        vc, gm, mul = nt.nodes.new("ShaderNodeVertexColor"), nt.nodes.new("ShaderNodeGamma"), nt.nodes.new("ShaderNodeMixRGB")
        vc.layer_name, gm.inputs[1].default_value, mul.blend_type, mul.inputs[0].default_value = "Col", 2.2, "MULTIPLY", 1
        mul.inputs[2].default_value = (*((c / 255) ** 2.2 for c in rgb), 1)
        nt.links.new(vc.outputs[0], gm.inputs[0])
        nt.links.new(gm.outputs[0], mul.inputs[1])
        nt.links.new(mul.outputs[0], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = .55
        if glow:                                                    # as bright as Neon is in the game: 4.6 times all that is above 0.05
            last = mul.outputs[0]
            for op, k in (("SUBTRACT", .05), ("MULTIPLY", 4.6), ("MAXIMUM", 0), ("MINIMUM", 1)):
                m2 = nt.nodes.new("ShaderNodeVectorMath")
                m2.operation, m2.inputs[1].default_value = op, (k, k, k)
                nt.links.new(last, m2.inputs[0])
                last = m2.outputs[0]
            nt.links.new(last, b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = 1.0
            b.inputs["Base Color"].default_value = (0, 0, 0, 1)
        _mats[key] = m
    return _mats[key]


def objects(name, parts):
    out = []
    for n, (v, f, c, nor) in parts.items():
        me = bpy.data.meshes.new(name + n)
        me.from_pydata([tuple(p) for p in v], [], [list(map(int, q)) for q in f])
        ca = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
        idx = np.array([lp.vertex_index for lp in me.loops])
        ca.data.foreach_set("color", np.concatenate([c[idx] / 255, np.ones((len(idx), 1))], 1).ravel())
        me.polygons.foreach_set("use_smooth", [True] * len(f))
        me.normals_split_custom_set_from_vertices([tuple(q) for q in nor])
        out.append((name + n, me))
    return out


def stand(meshes, at=(0, 0, 0), R=None, colors=None, k=1.0):
    """a copy of a model in the scene, at a place in the game's axes"""
    for n, me in meshes:
        o = bpy.data.objects.new(n, me)
        o.matrix_world = Matrix.Translation(Vector(B @ np.array(at, float))) @ Matrix(B @ (np.eye(3) if R is None else R) @ B.T * k).to_4x4()
        bpy.context.scene.collection.objects.link(o)
        o.data = me
        if not me.materials:
            me.materials.append(None)
        o.material_slots[0].link = "OBJECT"
        o.material_slots[0].material = look(n, (colors or {}).get(n, COLORS.get(n, (255, 255, 255))), n.endswith("_Glow"))


def stage(sky=(.61, .73, .97)):
    sc = S.new_scene()
    _mats.clear()
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 90
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (*sky, 1)
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = .62
    ld = bpy.data.lights.new("sun", "SUN")
    ld.energy, ld.angle, ld.use_shadow = 2.7, math.radians(3), False             # the tunnel's parts throw no shadows in the game either
    o = bpy.data.objects.new("sun", ld)
    o.rotation_euler = Vector(B @ np.array((-.45, -.8, -.55))).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(o)
    return sc


def shoot(path, eye, at, fov=70, size=(1280, 720)):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = size
    cd = bpy.data.cameras.new("cam")
    cd.sensor_fit, cd.angle, cd.clip_end = "VERTICAL", math.radians(fov), 5000
    cam = bpy.data.objects.new("cam", cd)
    sc.collection.objects.link(cam)
    e, a = Vector(B @ np.array(eye, float)), Vector(B @ np.array(at, float))
    cam.location, cam.rotation_euler = e, (a - e).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    os.makedirs(QA, exist_ok=True)
    sc.render.filepath = os.path.join(QA, path)
    bpy.ops.render.render(write_still=True)


def views(name, parts):
    """six pictures: from the front, the side, the back, three quarters from above, from below, and from the player's distance"""
    stage()
    stand(objects(name, parts))
    vs = np.concatenate([game(m[0]) for m in parts.values()])
    c, big = (vs.min(0) + vs.max(0)) / 2, np.linalg.norm(vs.max(0) - vs.min(0))
    d = big * 1.42
    far = {"F": 45, "S": 60, "C": 60}.get(name[0], 110)
    for i, (x, y, z) in enumerate(((0, .04, 1), (1, .1, .12), (0, .1, -1), (.62, .5, .75), (-.55, -.5, .8))):
        q = np.array((x, y, z)) / np.linalg.norm((x, y, z))
        shoot(f"tmp/{name}_{i}.jpg", tuple(c + q * d), tuple(c), 44, (640, 560))
    shoot(f"tmp/{name}_5.jpg", (0, 5, far), (0, 1.5, far - 51), 70, (640, 560))


def tunnel(made):
    """the whole of it from the player's camera, 21 studs behind the middle: six rings, the fan, three gates, a string of feathers, two storm
    clouds, in the colours src/client/Flight/WindTunnel.luau gives them (gears 1 and 6)"""
    white, stat = (255, 255, 255), ((255, 197, 46), (255, 84, 108), (63, 178, 255))

    def lit(c, k):                                                  # the game's own formula for a light in the colour c
        return tuple(48 + .36 * q for q in mix(white, c, k))
    for k, (a, b) in enumerate((((143, 227, 200), (111, 196, 255)), ((176, 104, 255), (255, 132, 226)))):
        stage()
        obs = {n: objects(n, p) for n, p in made.items()}
        for i in range(1, 7):
            n, c = "Ring" + "ABC"[(i - 1) % 3], b if i % 2 else a
            col = {"RingA_Tint": white, "RingA_Tint2": c} if n == "RingA" else {n + "_Tint": c, n + "_Tint2": COLORS[n + "_Tint2"], n + "_Glow": lit(c, .6)}
            stand(obs[n], (0, 0, 14 - 34 * i), turn(0, 0, math.degrees(.7 * i)), col)
        for n in ("FanHouse", "FanBlades"):
            stand(obs[n], (0, 0, -232), turn(0, 0, 20 if n == "FanBlades" else 0), {"FanHouse_Tint": b, "FanHouse_Glow": lit(b, .6)})
        for i in range(8):
            stand(obs["Feather"], (-12 + 1.7 * i, -7 + 4.5 * math.sin(i * .55), -12 - 11 * i), turn(0, math.degrees(.55 * i - .6), 0) @ turn(0, 0, 20), k=1.15)
        stand(obs["StormPuff"], (-24, 9, -52))
        stand(obs["StormPuff"], (17, -11, -60), turn(0, -11, 0))
        for i, n in enumerate(("CrestSize", "CrestSpeed", "CrestGlide") if k == 0 else ()):
            at, shut = (17 * (i - 1), 0, -112), i == 2
            stand(obs["GateFrame"], at, colors={"GateFrame_Tint": mix(stat[i], (112, 116, 152), .7) if shut else stat[i], "GateFrame_Glow": (70, 70, 104) if shut else lit(stat[i], .8)})
            stand(obs[n], (at[0], 18.4, at[2]), colors={n + "_Tint": stat[i]})
            for n in ("GateDoorL", "GateDoorR", "GateLock") if shut else ():
                stand(obs[n], at)
        shoot(f"tunnel_{k}.jpg", (0, 5, 21), (0, 1.5, -30), 70, (1920, 1080))
        for n, eye, at in (("gates", (5, 7, -62), (0, 5, -112)), ("stars", (-9, 5, -22), (-9, 3, -66))) if k == 0 else (("fan", (3, 4, -164), (0, 0, -232)), ("blades", (6, 4, -10), (-20, 14, -50))):
            shoot(f"near_{n}.jpg", eye, at, 70, (1280, 720))


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    names = [a for a in args if a in MODELS] or list(MODELS)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    made, bad = {}, []
    for n in names:
        made[n] = MODELS[n]()
        bad += [(n, b) for b in check(n, made[n])]
    for k, most in TRIS.items():
        t = sum(len(m[1]) for n, p in made.items() if n.startswith(k) or (k == "GateDoor" and n == "GateLock") for m in p.values())
        if t > most:
            bad.append((k, f"{t} triangles, {most} allowed"))
    if {"GateDoorL", "GateDoorR"} <= set(names):
        bad += [("GateDoor", w) for w in gaps([made["GateDoorL"][""], made["GateDoorR"][""]])]
    for g in [[n] for n in names] + [["FanHouse", "FanBlades"], ["GateFrame", "GateDoorL", "GateDoorR", "GateLock"]] * (len(names) == len(MODELS)):
        bad += [("planes", w) for w in flicker([(n + k, game(m[0]), m[1]) for n in g for k, m in made[n].items()])]
    if len(names) == len(MODELS):
        parts = [{"name": n + k, "mesh": m, "kind": "glow" if k == "_Glow" else "tint" if k else "part", "glow": COLORS[n + k] if k == "_Glow" else None}
                 for n, p in made.items() for k, m in p.items()]
        K.export("WindTunnel", parts, colors=COLORS, plate=PLATE, foot=FOOT)
    print("FAULTS", bad or "none")
    if "views" in args:
        for n in names:
            views(n, made[n])
    if "tunnel" in args:
        tunnel(made)


if __name__ == "__main__":
    main()
