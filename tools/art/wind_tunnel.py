"""wind_tunnel (owner, 2026-12-23: "Its hard to see where the coins are for the training but the idea of the mobile game training mechanism is good.
Just make it better, The upgrade icons for the training should be the a new model aswell ... Remake that whole thing" and "I really liked that
look of the clouds, for other parts pf the game"): the models of the training, a valley of cloud. Soft-edged blocks fused into closed skins,
with the light of the clouds that close over the screen (blockkit.lit) baked into their vertex colours. The rings, wind machines, crystals,
picture-frame gates and feathers of 2026-12-22 are in git (92c945d).
    blender -b --factory-startup -t 4 -P tools/art/wind_tunnel.py -- [Model ...] [views] [lens] [icons]
writes assets/models/WindTunnel/WindTunnel.glb + .json (only when no model is named); `python tools/wind_tunnel_swap.py` installs it.
"views" renders qa/train-art/<Model>_<0-5>.jpg, "lens" the valley from the player's lens before the skies of the six gears (lens_<gear>.png,
see-through where the sky is), "icons" the pictures for the screen (assets/ui/icon_train_*.png).

Written in the game's own axes, in studs: x right, y up, z toward the player, who looks to -Z. Parts: <Model> painted, <Model>_Tint near white
(the game colours it; COLORS holds the colours it starts with), <Model>_Glow for Neon.
    BankA, BankB, BankC   the RIGHT side of the valley, 60 long and a little more, so that two in a row close; low at -X, where he flies. Turned
                          half round it is the left side. Origin the middle of its box
    FloorA, FloorB        the sea of cloud under it, cut straight 60 long: tile by its box; origin the middle of its box
    Ring                  a slim hoop, open to radius 34 at size 1; origin the middle
    Coin                  6 wide, faces +Z, the same from behind; origin the middle
    GateSize, GateSpeed   two wings / two bolts under a winged sneaker: open 13 x 20; origin the middle of the opening, 17 wide in all
    GateGlide             a stopwatch, its ring open to radius 7.1 (its sheet of light is round); origin the middle of the ring
    GateLock              a padlock 9 high, the same from behind; origin its middle
    StormPuff             12 wide, 8 high, its face to +Z; origin the middle"""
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
QA = os.path.join(ROOT, "qa", "train-art")
B = np.array(((-1, 0, 0), (0, 0, 1), (0, 1, 0)), float)             # the game's axes -> Blender's
UP, OUT, NEAR = (0, 1, 0), "out", (0, 0, 1)

# what a block is painted with: its foot and its head; the light comes on top of it (shine)
CLOUD = ((206, 214, 252), (255, 255, 255))
PLAIN = ((214, 218, 236), (255, 255, 255))                          # near white, under a colour of the game
DEEP = ((168, 172, 208), (214, 218, 238))                           # the second tone of a coloured part
GOLD, GOLD2 = ((236, 142, 16), (255, 200, 44)), ((255, 196, 60), (255, 236, 130))
AMBER = ((204, 100, 6), (246, 158, 24))
SNOW, CREAM = ((196, 212, 255), (255, 255, 255)), ((255, 226, 168), (255, 250, 232))
STEEL, NAVY = ((120, 130, 178), (206, 214, 242)), ((22, 20, 58), (44, 40, 98))
RED, BLUE = ((206, 26, 52), (255, 86, 100)), ((24, 104, 226), (84, 188, 255))
INK, IVORY = ((14, 6, 40), (30, 14, 74)), ((206, 198, 240), (255, 252, 255))
WHITE = ((255, 255, 255), (255, 255, 255))
# the colours the parts start with in the place; the game changes the Tint and Glow ones. A Neon part is far brighter in the game than its colour (seen
# in Studio 2026-12-22: 70 shows as 57, 104 as 174, everything from 140 on as white), so the glow colours look dull here
COLORS = {"BankA_Tint": (208, 224, 255), "BankB_Tint": (208, 224, 255), "BankC_Tint": (208, 224, 255), "FloorA_Tint": (164, 194, 255), "FloorB_Tint": (164, 194, 255),
          "Ring_Tint": (111, 176, 255), "GateSize_Tint": (255, 178, 34), "GateSize_Glow": (140, 124, 80), "GateSpeed_Tint": (255, 74, 94), "GateSpeed_Glow": (140, 124, 70),
          "GateGlide_Tint": (63, 178, 255), "GateGlide_Glow": (92, 122, 140), "StormPuff_Glow": (215, 130, 44)}
OPEN = {"GateSize": (13, 20), "GateSpeed": (13, 20), "GateGlide": 7.1}               # what stays free: width and height, or a radius
TRIS = {"Bank": 1600, "Floor": 2000, "Ring": 1050, "Coin": 530, "Gate": 4800, "GateLock": 600, "StormPuff": 2000}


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
def hoop(n, loop, spin=0.0):
    """the closed outline loop = [(radius, z, normal outward, normal along z)] turned round the z axis in n steps"""
    def make(_):
        a = math.tau * (np.arange(n) + .5) / n + math.radians(spin)
        v = [(r * math.sin(t), r * math.cos(t), z) for t in a for r, z, _, _ in loop]
        m = [(q * math.sin(t), q * math.cos(t), w) for t in a for _, _, q, w in loop]
        k = len(loop)
        f = [[i * k + j, i * k + (j + 1) % k, (i + 1) % n * k + (j + 1) % k, (i + 1) % n * k + j] for i in range(n) for j in range(k)]
        return np.array(v) @ B.T, np.array(m, float) @ B.T, f
    r, z = max(q[0] for q in loop), [q[1] for q in loop]
    b = Body((2 * r, 2 * r, max(z) - min(z)))
    b.make = make
    return b


def bowl(n, prof, spin=0.0):
    """a solid turned round the y axis: prof = [(height, radius, normal outward, normal up)] from its foot to its head; a radius of 0 is a point"""
    def make(_):
        v, m, rings, f = [], [], [], []
        for h, r, q, w in prof:
            a = [math.tau * i / n + math.radians(spin) for i in range(n if r else 1)]
            rings.append(list(range(len(v), len(v) + len(a))))
            v += [(r * math.sin(t), h, r * math.cos(t)) for t in a]
            m += [(q * math.sin(t), w, q * math.cos(t)) if r else (0, w, 0) for t in a]
        for a, b in zip(rings, rings[1:]):
            for i in range(n):
                q = [a[i % len(a)], a[(i + 1) % len(a)], b[(i + 1) % len(b)], b[i % len(b)]]
                f.append([j for t, j in enumerate(q) if j not in q[:t]])
        f += [rings[0][::-1]] * (len(rings[0]) > 1) + [rings[-1]] * (len(rings[-1]) > 1)
        return np.array(v, float) @ B.T, np.array(m, float) @ B.T, f
    r = max(q[1] for q in prof)
    b = Body((2 * r, 2 * r, prof[-1][0] - prof[0][0]))
    b.make = make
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

    def put(self, c, size, rot=(0, 0, 0), col=PLAIN, up=UP, taper=(1, 1), bevel=None, cut=False):
        """a block in the game's axes; col = (foot, head), which run along `up`; taper = (x, z) of its top against its foot"""
        R, c = rot if isinstance(rot, np.ndarray) else turn(*rot), np.array(c, float)
        if up is OUT:
            up = (c[0], c[1], 0)
        size = size if isinstance(size, Body) else (size[0], size[2], size[1])
        b = self.bevel * min(size) if bevel is None else bevel
        R, at = B @ R @ B.T, B @ c
        d = B @ (np.array(up, float) / np.linalg.norm(up))
        s = (K._box(size, b, taper)[0] @ R.T + at) @ d
        hard = hasattr(size, "deep") and not size.soft
        REC.append((d, s.min(), max(s.max() - s.min(), 1e-6), np.array(col[0], float), np.array(col[1], float), hard, R @ B @ np.array((0, 0, 1.0)), at, getattr(size, "deep", 0) / 2))
        i = (len(REC) - 1, 0, 0)
        (self.cuts if cut else self.blocks).append((Vector(at), size, Matrix(R), b, (i, i), taper))
        return self

    def mesh(self, one=False):
        """blockkit's fused skin, each block in its own paint; plates that are not soft keep hard corners"""
        v, f, c, n = sew(*super().mesh(one))
        ids = np.rint(c[:, 0]).astype(int)
        at, V, C, N, T = {}, [], [], [], []
        for t in f:
            d, lo, span, foot, head, hard, ax, mid, half = REC[ids[t[0]]]
            p = v[t]
            row = []
            if hard:
                g = np.cross(p[1] - p[0], p[2] - p[0])
                g /= max(np.linalg.norm(g), 1e-12)
                k = g @ ax
            for q, j in zip(p, t):
                m = n[j]
                if hard:
                    m = g if abs(k) > .999 or abs(k) < .01 else ax * np.sign(k) if abs((q - mid) @ ax) > half - 1e-3 else (g - k * ax) / np.linalg.norm(g - k * ax)
                key = (j, *np.round(m, 3))
                if key not in at:
                    at[key] = len(V)
                    u = min(max((q @ d - lo) / span, 0), 1)
                    V.append(q)
                    N.append(m)
                    C.append(foot * (1 - u) + head * u)
                row.append(at[key])
            T.append(row)
        return np.array(V), np.array(T), np.array(C), np.array(N)


# ------------------------------------------------------------------------------------------------ the light

COOL = (.72, .8, 1, .56), (.5, .56, 1, .5)                          # the air of the cover's clouds, and what cloud throws back on cloud
WARM = (1, .84, .66, .56), (1, .6, .42, .5)                         # the same for gold and red: in blue shade gold turns olive


def lamps(*suns, air=COOL):
    """blockkit's lamps from the game's axes: suns = [(which way it shines, power)]"""
    return ([(tuple(B @ np.array(way, float)), power) for way, power in suns], *air)


# the cover's light: from both sides for what is seen from both, and for the banks from over the middle of the valley
BOTH = (((.3, -1, -.5), .42), ((-.3, -1, .5), .42), ((-.5, .1, -1), .15), ((.5, .1, 1), .15))
FRONT = (((.3, -1, -.5), .73), ((-.5, .1, -1), .15))
SIDE = (((.5, -1, 0), .73), ((1, .1, 0), .13))


def halve(v, f, more, cut):
    """the edges {(i, j): the number of its new corner} in two; more = the corners that are new"""
    v = [np.concatenate([a, b]) for a, b in zip(v, more)]
    out = []
    for t in f:
        w = [cut.get((min(t[i], t[(i + 1) % 3]), max(t[i], t[(i + 1) % 3]))) for i in range(3)]
        k = sum(q is not None for q in w)
        if k == 0:
            out.append(t)
        elif k == 3:
            out += [(t[0], w[0], w[2]), (w[0], t[1], w[1]), (w[2], w[1], t[2]), w]
        else:
            i = next(i for i in range(3) if w[i] is not None and (k == 1 or w[(i + 1) % 3] is not None))
            a, b, c, p, q = t[i], t[(i + 1) % 3], t[(i + 2) % 3], w[i], w[(i + 1) % 3]
            out += [(a, p, c), (p, b, c)] if k == 1 else [(p, b, q), (a, p, q), (a, q, c)]
    return v, np.array(out)


def shine(groups, reach, most, tol=10, least=.8, pull=.2, beside=()):
    """[(mesh, lamps)] that stand together -> the meshes with a render's light in their colours (blockkit.lit). Light needs corners to lie on: an
    edge is halved where its middle would come out `tol` of 255 off, the worst first, up to `most` triangles in all; pull = so far from its seam a corner asks, or else the dark of the seam
    runs over the whole side; beside = meshes of its neighbours, that only throw shade"""
    solid, none = [m for m, _ in groups], np.zeros((0, 3), int)
    room = (most - sum(len(m[1]) for m in solid)) / sum(len(m[1]) for m in solid)
    out = []
    for (v, f, c, n), lamp in groups:
        f, left = np.asarray(f, int), int(room * len(f))

        def glow(p, inward, c, n):                                  # asked a little inside its own triangles: on a seam a ray would start in the neighbour
            d = inward - p
            d *= np.minimum(.4 if pull > 1 else .12, pull / np.maximum(np.linalg.norm(d, axis=1), 1e-9))[:, None]
            d -= n * np.minimum((d * n).sum(1), 0)[:, None]         # and never under the skin
            return K.lit([(p + d, none, c, n)], 1e9, reach, lamps=lamp, others=[*solid, *beside])[0][2]

        def middles():
            a, k = np.zeros((len(v), 3)), np.zeros((len(v), 1))
            for i in range(3):
                np.add.at(a, f[:, i], v[f].mean(1))
                np.add.at(k, f[:, i], 1)
            return a / np.maximum(k, 1)
        L = glow(v, middles(), c, n)
        for _ in range(4):
            e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1)
            tri = np.tile(np.arange(len(f)), 3)
            e, inv = np.unique(e, axis=0, return_inverse=True)
            inv = inv.reshape(-1)
            a, b = e.T
            far = np.linalg.norm(v[a] - v[b], axis=1)
            _, place = np.unique(np.round(v / 1e-4).astype(np.int64), axis=0, return_inverse=True)
            place = np.sort(place.reshape(-1)[e], axis=1)
            _, twin = np.unique(place, axis=0, return_inverse=True)     # the same edge as another block's side has it
            twin = twin.reshape(-1)
            inward, k = np.zeros((len(e), 3)), np.zeros((len(e), 1))
            np.add.at(inward, inv, v[f].mean(1)[tri])
            np.add.at(k, inv, 1)
            p, m = (v[a] + v[b]) / 2, n[a] + n[b]
            m /= np.maximum(np.linalg.norm(m, axis=1), 1e-9)[:, None]
            tone = (c[a] + c[b]) / 2
            new = L[a] / 2 + L[b] / 2
            ask = far > 2 * least
            if not ask.any() or left < 2:
                break
            new[ask] = glow(p[ask], (inward / k)[ask], tone[ask], m[ask])
            off = np.abs(new - (L[a] + L[b]) / 2).max(1) * ask
            worst, cost = np.zeros(twin.max() + 1), np.zeros(twin.max() + 1)
            np.maximum.at(worst, twin, off)
            np.add.at(cost, twin, k[:, 0])
            order = np.argsort(-worst)
            order = order[worst[order] > tol]
            order = order[np.cumsum(cost[order]) <= left]
            if not len(order):
                break
            left -= int(cost[order].sum())
            cut = np.flatnonzero(np.isin(twin, order))
            at = {(int(a[i]), int(b[i])): len(v) + k for k, i in enumerate(cut)}
            (v, c, n, L), f = halve((v, c, n, L), f, (p[cut], tone[cut], m[cut], new[cut]), at)
        out.append((v, f, np.clip(L, 0, 255), n))
    return out


def build(*groups, reach=4.0, most=4000, tol=10, least=.8, pull=.2, beside=()):
    """groups = [(part, heap, lamps or None for Neon)]: cut so that they fit into each other (the first ones win), lit together, joined into the parts"""
    made = K.shards([h for _, h, _ in groups])
    lit = iter(shine([(m, g[2] or lamps()) for m, g in zip(made, groups)], reach, most, tol, least, pull, beside))
    out = {}
    for (part, _, lamp), m in zip(groups, made):
        q = next(lit)
        out.setdefault(part, []).append(q if lamp else m)
    return {part: K.join(*ms) for part, ms in out.items()}


def star(r, k=.5, n=5, up=90):
    return [((r if i % 2 == 0 else r * k) * math.cos(t), (r if i % 2 == 0 else r * k) * math.sin(t)) for i in range(2 * n) for t in [math.radians(up + 180 * i / n)]]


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
def blade(L, w, root=.5, tip=.3):
    """a broad feather along +x from its root at 0, its end cut blunt"""
    up = [(0, root / 2), (.3, .46), (.8, .45), (1, tip / 2)]
    return [(x * L, -y * w) for x, y in up] + [(x * L, y * w) for x, y in up[::-1]]


def feather(h, at, a, L, w, deep, col, s=1, z=0.0, **k):
    """on the right side as named, on the left (s = -1) mirrored; col runs from its root to its tip"""
    a = a if s > 0 else 180 - a
    d = (math.cos(math.radians(a)), math.sin(math.radians(a)), 0)
    return h.put((s * at[0], at[1], z), plate(blade(L, w, **k), deep, True), turn(0, 0, a), col=col, up=d, bevel=min(.3 * deep, .16 * w))


def limb(h, path, wide, deep, col, s=1, z=0.0, over=.35, up=None):
    """a chain of blocks along a path [(x, y)], each a little into the next"""
    for i, (p, q) in enumerate(zip(path, path[1:])):
        w = wide[i] if isinstance(wide, (list, tuple)) else wide
        a = math.degrees(math.atan2(q[1] - p[1], s * (q[0] - p[0])))
        h.put((s * (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, z), (math.dist(p, q) + 2 * over, w, deep - .12 * (i % 2)), (0, 0, a), col=col, up=up or UP)


# ------------------------------------------------------------------------------------------------ what he is after

SHINY = (((.2, -1, -.35), .4), ((-.2, -1, .35), .4), ((-.4, -.3, -1), .3), ((.4, -.3, 1), .3))        # gold for coins: bright from both sides
GLOW = (1, .95, .84, .78), (1, .72, .46, .66)


PALE = ((255, 224, 132), (255, 248, 214))                          # yellow turns green under the blue of a sky, this stays warm


def Coin():
    """a fat gold coin: a rim of amber, a face of gold, a wing in relief on both sides; the brightest thing on the screen"""
    rim, face, wing = Blocks(.1), Blocks(.1), Blocks(.1)
    rim.put((0, 0, 0), hoop(20, [(3.0, -.46, 1, -.1), (3.0, .46, 1, .1), (2.76, .84, .3, 1), (2.3, .8, -.4, 1), (2.3, -.8, -.4, -1), (2.76, -.84, .3, -1)]), col=AMBER)
    face.put((0, 0, 0), plate([(2.29 * math.cos(t), 2.29 * math.sin(t)) for t in (math.tau * (i + .5) / 20 for i in range(20))], 1.24), col=GOLD, bevel=0)
    pts = [(-1.0, -1.42), (-.3, -1.5), (.45, -1.2), (.72, -.86), (.55, -.55), (.12, -.42), (.95, -.3), (1.3, .02), (1.18, .36), (.6, .5), (1.3, .66), (1.72, 1.0), (1.62, 1.38), (.7, 1.5), (-.5, 1.22), (-1.35, .5), (-1.62, -.5)]
    wing.put((0, 0, 0), plate(pts, 1.76), col=PALE, bevel=.13)
    return build(("", wing, lamps(*SHINY, air=GLOW)), ("", face, lamps(*SHINY, air=GLOW)), ("", rim, lamps(*SHINY, air=GLOW)), reach=.6, most=TRIS["Coin"], tol=18, least=.3)


# ------------------------------------------------------------------------------------------------ the gates

def heap(h, r, spots, col=CLOUD, tilt=6):
    for x, y, z, sx, sy, sz in spots:
        h.put((x, y, z), (sx, sy, sz), tuple(r.uniform(-tilt, tilt, 3)), col=col, bevel=.24 * min(sx, sy, sz))


def plinth(h, s, seed=5):
    """a heap of cloud under a pillar; the gate beside it has its own right next to it"""
    heap(h, np.random.default_rng(seed), [(s * x, *q) for x, *q in ((6.35, -13.2, 0, 3.8, 4.6, 5.6), (4.9, -14.2, .9, 3.3, 3.0, 4.4), (6.8, -14.6, 2.7, 3.0, 2.8, 2.8), (6.35, -14.6, -2.7, 3.6, 2.8, 2.6))], tilt=5)


LIT, HOT = lamps(*BOTH), lamps(*BOTH, air=WARM)


AMBERED = ((232, 196, 160), (255, 240, 220))                      # under the gate's gold: the second row of feathers, a deeper gold and never brown


def wings(gold, row, long, lean=0, short=None):
    """a pair of great raised wings that stand on y 11; lean = degrees they are spread farther"""
    def out(x, y):
        c, k = math.cos(math.radians(lean)), math.sin(math.radians(lean))
        return 1.2 + (x - 1.2) * c + (y - 11.4) * k, 11.4 - (x - 1.2) * k + (y - 11.4) * c
    for s in (1, -1):
        limb(gold, [out(*p) for p in ((1.25, 11.4), (1.15, 14.6), (1.45, 17.8), (2.5, 20.4))], [2.0, 1.9, 1.7], 3.5, PLAIN, s, over=.45)
        for i, (x, y, a, L) in enumerate(((2.1, 18.6, 77, 7.6), (2.2, 17.8, 59, 8.0), (2.1, 16.8, 42, 7.9), (2.0, 15.6, 25, 7.0), (1.9, 14.4, 9, 6.6), (1.8, 13.1, -6, 6.7))):
            feather(long, out(x, y), a - lean, L, 2.9, 1.7, QUILLS, s, z=.16 * (i % 2))
        for i, (x, y, a, L) in enumerate(((2.0, 18.9, 70, 4.6), (2.0, 17.6, 51, 4.9), (1.9, 16.3, 33, 4.7), (1.8, 14.9, 16, 4.4), (1.7, 13.5, 0, 4.3))):
            feather(row, out(x, y), a - lean, L, 2.5, 2.8, short or AMBERED, s, z=.1 * (i % 2))


def GateSize():
    """a pair of great wings, broad as the picture on the tile has them, stands on two pillars of gold and feathers"""
    gold, row, long, cloud = Blocks(.24), Blocks(.2), Blocks(.2), Blocks(.24)
    wings(gold, row, long)
    for s in (1, -1):
        limb(gold, [(7.25, -12.6), (7.25, -4.4), (7.25, 3.8), (7.25, 11.0)], 1.36, 3.0, PLAIN, s)
        for i, y in enumerate((9.4, 4.4, -.6, -5.6)):                                                                    # feathers down the pillars
            feather(long, (7.15, y), -84, 6.4, 1.9, 3.7, QUILLS, s)
        plinth(cloud, s)
    gold.put((0, 11.1, 0), (16.6, 1.7, 3.3))
    return build(("_Tint", gold, HOT), ("_Tint", row, HOT), ("", long, HOT), ("", cloud, LIT), most=TRIS["Gate"])


QUILLS = ((255, 214, 112), (255, 255, 250))


def zigzag(s, core=False):
    """the outline of a lightning bolt that strikes down along the opening; core: the hot streak in its middle"""
    p = [(8.45, 13.4), (6.6, 13.4), (6.95, 5.2), (6.5, 5.2), (6.95, -3.6), (6.5, -3.6), (6.9, -13.6), (7.3, -13.6), (8.46, -2.0), (7.75, -2.0), (8.46, 6.8), (7.75, 6.8)]
    if core:
        p = [(7.95, 12.6), (7.2, 12.6), (7.4, 5.7), (7.0, 5.7), (7.4, -3.1), (7.0, -3.1), (7.02, -12.2), (7.28, -12.2), (7.96, -2.5), (7.45, -2.5), (7.96, 6.3), (7.45, 6.3)]
    return p if s > 0 else [(-x, y) for x, y in p[::-1]]


def sneaker(red, white, dark, wing):
    """a big sneaker with wings at its heel, its sole on y 10.3"""
    red.put((0, 0, 0), plate([(-7.3, 11.9), (6.4, 11.9), (7.3, 12.9), (6.9, 14.1), (5.2, 14.9), (3.0, 15.4), (.9, 16.6), (-1.2, 18.4), (-2.2, 18.5), (-3.2, 17.4), (-5.2, 17.1), (-6.4, 18.8), (-7.2, 18.6), (-7.6, 15.6)], 5.6), bevel=.5)
    white.put((0, 0, 0), plate([(-7.7, 10.3), (-5.6, 10.3), (-5.2, 10.7), (-3.4, 10.7), (-3.0, 10.3), (-1.0, 10.3), (-.6, 10.7), (1.2, 10.7), (1.6, 10.3), (6.0, 10.4), (7.7, 11.0), (8.3, 12.1), (7.9, 12.7), (-7.9, 12.5), (-8.2, 11.6)], 6.4), col=SNOW, bevel=.34)
    white.put((0, 0, 0), plate([(4.4, 12.2), (7.8, 12.2), (7.9, 13.2), (7.1, 14.4), (5.6, 15.1), (4.5, 15.3), (4.9, 13.8)], 6.0), col=SNOW, bevel=.36)                        # the toe cap
    white.put((-2.0, 18.4, 0), (1.5, 2.6, 3.6), (0, 0, 24), col=SNOW, bevel=.4)                                                                              # the tongue
    for x, y in ((-.7, 17.6), (.7, 16.5), (2.2, 15.65)):
        white.put((x, y - .35, 0), (.95, 1.9, 5.0), (0, 0, 34), col=SNOW, bevel=.3)                                                                          # laces
    dark.put((-4.3, 17.0, 0), (2.7, 1.2, 3.8), col=NAVY, bevel=.1)                                                                                            # and where a foot goes in
    for z in (1, -1):
        for a, L, w in ((112, 8.4, 2.1), (131, 7.2, 2.1), (151, 5.6, 1.9)):
            feather(wing, (-2.7, 13.0), a, L, w, 1.2, ((255, 206, 214), (255, 255, 255)), z=z * 3.0)


def GateSpeed():
    """two red bolts with a hot core strike down into the clouds as pillars; a big winged sneaker stands on them"""
    bolt, core, red, white, dark, wing, cloud = Blocks(.12), Blocks(.1), Blocks(.14), Blocks(.2), Blocks(.1), Blocks(.2), Blocks(.24)
    sneaker(red, white, dark, wing)
    for s in (1, -1):
        bolt.put((0, 0, 0), plate(zigzag(s), 3.2), bevel=.2)
        core.put((0, 0, 0), plate(zigzag(s, True), 3.7), col=WHITE, bevel=0)
        plinth(cloud, s, 7)
    return build(("_Glow", core, None), ("_Tint", bolt, HOT), ("", wing, HOT), ("", white, HOT), ("_Tint", red, HOT), ("", dark, HOT), ("", cloud, LIT), most=TRIS["Gate"])


def GateGlide(tile=False):
    """a stopwatch as big as a house: he flies through its ring; marks all round, two bells and the button on top, its feet in the clouds. On the
    tile it has a face and hands instead of the clouds"""
    ring, white, cloud, face = Blocks(.2), Blocks(.2), Blocks(.24), Blocks(.1)
    ring.put((0, 0, 0), hoop(32, [(8.45, -1.2, 1, -.2), (8.45, 1.2, 1, .2), (8.15, 1.9, .3, 1), (7.55, 1.9, -.3, 1), (7.1, 1.5, -1, .4), (7.1, -1.5, -1, -.4), (7.55, -1.9, -.3, -1), (8.15, -1.9, .3, -1)]))
    for i in range(12):
        a, big = math.tau * i / 12, i % 3 == 0
        x, y = math.sin(a), math.cos(a)
        white.put((7.84 * x, 7.84 * y, 0), (.95 if big else .6, 1.16 if big else .84, 4.3), (0, 0, -math.degrees(a)), col=IVORY, bevel=.16)
    ring.put((0, 9.2, 0), (2.2, 2.4, 2.4), bevel=.3)
    ring.put((0, 12.3, 0), (4.8, 2.6, 3.8), bevel=.6)
    white.put((0, 10.6, 0), (3.2, .9, 3.0), col=IVORY, bevel=.2)
    for s in (1, -1):
        a = 38
        d = np.array((s * math.sin(math.radians(a)), math.cos(math.radians(a)), 0))
        ring.put(d * 9.0, (1.2, 2.0, 1.4), (0, 0, -s * a), bevel=.2)
        white.put(d * 9.5, bowl(12, [(0, 2.5, .6, -1), (.45, 2.75, 1, 0), (1.3, 2.4, 1, .5), (2.0, 1.5, .6, 1), (2.3, 0, 0, 1)]), (0, 0, -s * a), col=IVORY)
        ring.put((s * 5.2, -8.4, 0), (1.9, 4.6, 2.6), (0, 0, s * 30), bevel=.4)                 # its feet
    if tile:
        face.put((0, 0, 0), plate([(7.2 * math.cos(t), 7.2 * math.sin(t)) for t in (math.tau * (i + .5) / 32 for i in range(32))], 1.4), col=((206, 226, 255), (255, 255, 255)), bevel=0)
        for a, L, w in ((52, 5.2, .9), (-34, 3.6, 1.1)):
            cloud.put((0, 0, 0), plate([(-w / 2, -1), (w / 2, -1), (w / 2, L), (-w / 2, L)], 2.4), (0, 0, -a), col=NAVY, bevel=.2)
        return build(("", white, HOT), ("_Tint", ring, lamps(*BOTH)), ("", cloud, LIT), ("", face, LIT), most=TRIS["Gate"])
    heap(cloud, np.random.default_rng(11), [(-5.55, -12.8, .2, 5.0, 4.6, 5.6), (5.5, -13.1, -.2, 5.1, 4.2, 5.8), (0, -12.4, 0, 6.6, 5.0, 5.4), (-2.8, -14.2, 2.4, 4.6, 3.0, 3.4), (2.9, -14.4, 2.2, 4.4, 2.8, 3.6), (.4, -14.4, -2.4, 7.6, 3.0, 3.0)], tilt=5)
    return build(("", white, HOT), ("_Tint", ring, lamps(*BOTH)), ("", cloud, LIT), most=TRIS["Gate"])


def GateLock():
    """a fat gold padlock with a steel shackle, a keyhole through it"""
    body, bow, hole = Blocks(.2), Blocks(.2), Blocks(.1)
    body.put((0, -1.7, 0), plate([(-2.5, -2.8), (2.5, -2.8), (3.2, -2.1), (3.3, 1.9), (2.7, 2.6), (-2.7, 2.6), (-3.3, 1.9), (-3.2, -2.1)], 3.0), col=GOLD, bevel=.5)
    limb(bow, [(1.95, .2), (1.95, 2.5), (1.25, 3.72), (0, 4.0), (-1.25, 3.72), (-1.95, 2.5), (-1.95, .2)], 1.0, 1.24, STEEL, over=.3)
    hole.put((0, -.9, 0), plate([(1.02 * math.cos(math.radians(a)), 1.02 * math.sin(math.radians(a))) for a in range(-50, 231, 40)] + [(-1.0, -2.3), (1.0, -2.3)], 3.24), col=NAVY, bevel=.1)
    return build(("", hole, HOT), ("", body, HOT), ("", bow, lamps(*BOTH)), reach=2.0, most=TRIS["GateLock"])


# ------------------------------------------------------------------------------------------------ the valley

def BankA(seed=3):
    """the right side of the valley, heaped as the clouds of the cover are: puffs of cubes of every size climb from his way to a rim of big heads, no
    two of them in line, so that its edge against the sky goes up and down; it is low toward him, so that the sky stays open. Its back and its
    underside, which nobody sees, are cut flat"""
    h, r = Blocks(.24), np.random.default_rng(seed)

    def cube(x, y, z, k):
        sx, sy, sz = k * r.uniform(.95, 1.12), k * r.uniform(.88, 1), k * r.uniform(.95, 1.12)
        z = max(min(z, 32 - sz / 2), sz / 2 - 32)
        h.put((max(x, sx / 2), y, z), (sx, sy, sz), tuple(r.uniform(-6, 6, 3)), col=CLOUD_T, bevel=.16 * k)
    for x, top, k, n, small in ((9, -5, 17, 3, 0), (25, 8, 18, 3, 1), (43, 20, 23, 3, 1)):
        for i in range(n):                                          # a puff: its head, a cube before it, one beside it, one on its shoulder
            q, z = k * r.uniform(.86, 1.16), -30 + 60 * (i + .5 + r.uniform(-.14, .14)) / n
            x1, y1, s = x + r.uniform(-3, 3), top + r.uniform(-5, 5) - .47 * q, r.choice((-1, 1))
            cube(x1, y1, z, q)
            cube(x1 - q * r.uniform(.4, .6), y1 - q * r.uniform(.1, .35), z + s * q * r.uniform(.1, .4), q * r.uniform(.5, .66))
            cube(x1 - q * r.uniform(-.1, .2), y1 - q * r.uniform(-.1, .25), z - s * q * r.uniform(.55, .7), q * r.uniform(.55, .74))
            if small:
                cube(x1 - q * r.uniform(.1, .35), y1 + q * r.uniform(.36, .5), z + s * q * r.uniform(.05, .3), q * r.uniform(.32, .44))
    h.put((35, -12, 0), (40, 16, 46), col=CLOUD_T, bevel=0)             # no gap lets the sky through
    h.put((46, 4, 0), (24, 20, 44), col=CLOUD_T, bevel=0)
    h.put((82, 0, 0), (60, 160, 160), bevel=0, cut=True)
    h.put((0, -50, 0), (200, 60, 160), bevel=0, cut=True)
    return centred(build(("_Tint", h, lamps(*SIDE, air=EVEN)), reach=30.0, most=TRIS["Bank"], tol=9, least=2.0, pull=2.4))


def centred(parts):
    """the origin into the middle of its box, where the game wants that of a bank and of a floor"""
    v = np.concatenate([m[0] for m in parts.values()])
    c = (v.min(0) + v.max(0)) / 2
    return {n: (m[0] - c, *m[1:]) for n, m in parts.items()}


CLOUD_T = ((150, 164, 226), (255, 255, 255))                        # every cube white at its head and in shade at its foot, as on the cover
SEA_T = ((122, 140, 214), (212, 227, 255))                          # what lies under the coins is a shade deeper: they stay the brightest thing
EVEN = (.8, .86, 1, .58), (.6, .66, 1, .5)                          # the clouds' air with less blue in it: the game brings the colour


def sea(seed):
    """the cubes of the sea of cloud: great and small ones heaped as they come, so that none of it looks paved. Cut straight at both ends through a row
    that is the same in both models: two halves make whole cubes there, and the next one goes on where it stops. The highest cube of all stands in
    that row, for the game lays the models by their tops: were one higher, every joint would show a step"""
    h = Blocks(.24)

    def cube(r, x, z, k, top):
        h.put((x, top - .42 * k, z), (k * r.uniform(.94, 1.12), .84 * k, k * r.uniform(.94, 1.12)), (r.uniform(-6, 6), r.uniform(-16, 16), r.uniform(-6, 6)), col=SEA_T, bevel=.15 * k)
    for z in (-30, 30):
        r = np.random.default_rng(6)
        for x, k, top in ((-39, 19, -3), (-23, 14, -.2), (-9, 16, -7), (6, 13, -3), (21, 16, -7), (38, 19, -3)):
            cube(r, x, z, k, top)
    r = np.random.default_rng(seed)
    for i, z in enumerate((-15, 0, 15)):                                # the great ones, each row its own way
        for s in (1, -1):
            cube(r, s * r.uniform(36, 43), z + r.uniform(-2, 2), r.uniform(17, 21), -r.uniform(1, 7))      # beside the banks
        x = -34 + r.uniform(0, 5)
        while x < 27:
            k = r.choice((11, 14, 17))
            cube(r, x + k / 2, z + r.uniform(-3, 3), k, -r.uniform(1.5, 9))
            x += .9 * k
    for i in range(6):                                                  # small ones on their shoulders
        cube(r, -26 + 10.4 * i + r.uniform(-3, 3), r.uniform(-21, 21), r.uniform(6, 9), -r.uniform(0, 2))
    h.put((0, -20, 0), (120, 18.2, 90), col=SEA_T, bevel=0)           # one deep block under them all
    for s in (1, -1):
        h.put((0, -5, 50 * s), (140, 60, 40), bevel=0, cut=True)
        h.put((52 * s, -14, 0), (18, 17, 90), col=SEA_T, bevel=0)     # a ledge under the foot of the banks: no gap lets the sky through there
        h.put((82 * s, -5, 0), (44, 60, 100), bevel=0, cut=True)
    return h


def FloorA(seed=4, other=8):
    """the sea of cloud under him, lit with the other model at both its ends as in the game: no step of light where they meet"""
    v, *skin = sea(other).mesh()
    beside = [(v + B @ np.array((0, 0, z)), *skin) for z in (-60, 60)]
    return centred(build(("_Tint", sea(seed), lamps(*FLAT, air=EVEN)), reach=16.0, most=TRIS["Floor"], tol=9, least=2.0, pull=2.0, beside=beside))


FLAT = (((.25, -1, -.5), .73), ((-.5, -.3, -1), .13))


def Ring():
    """a slim hoop wider than his picture, with tufts of cloud on it"""
    hoops, tufts, r = Blocks(.2), Blocks(.24), np.random.default_rng(9)
    hoops.put((0, 0, 0), hoop(28, [(36.0, -.6, 1, -.4), (36.0, .6, 1, .4), (35.2, 1.2, 0, 1), (34.3, .5, -1, .3), (34.3, -.5, -1, -.3), (35.2, -1.2, 0, -1)]), col=PLAIN)
    for i in range(5):
        a = math.tau * (i + r.uniform(-.2, .2)) / 5
        for da, k in ((-.07, 3.4), (.02, 4.8)):
            tufts.put(((35.4 + .12 * k) * math.sin(a + da), (35.4 + .12 * k) * math.cos(a + da), r.uniform(-.3, .3)), (k * 1.25, k * .8, k), (*r.uniform(-6, 6, 2), -math.degrees(a + da)), col=PLAIN)
    return build(("_Tint", tufts, lamps(*BOTH, air=EVEN)), ("_Tint", hoops, lamps(*BOTH, air=EVEN)), reach=5.0, most=TRIS["Ring"], tol=14, least=1.2)


def StormPuff():
    """the villain's little brother: a dark heap of cloud with a heavy brow, yellow eyes, a grim mouth and two bolts under it; a shade darker
    than he is (tools/art/storm_blocks.py), because the rings of the last gear are violet too"""
    h, glow = Blocks(.25), Blocks(.12)

    def storm(y, k=0.0):
        u = min(max((y + 2.4) / 5.4, 0), 1)
        return tuple(mix(c, (150, 120, 240), k) for c in (mix((40, 20, 104), (76, 48, 170), u), mix((92, 62, 196), (154, 126, 246), u)))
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
    return build(("_Glow", glow, None), ("", h, lamps(*FRONT)), reach=3.0, most=TRIS["StormPuff"], tol=12)


MODELS = {"Coin": Coin, "GateSize": GateSize, "GateSpeed": GateSpeed, "GateGlide": GateGlide, "GateLock": GateLock, "BankA": BankA, "BankB": lambda: BankA(12), "BankC": lambda: BankA(1),
          "FloorA": FloorA, "FloorB": lambda: FloorA(8, 4), "Ring": Ring, "StormPuff": StormPuff}


# ------------------------------------------------------------------------------------------------ checks

def game(v):
    return np.asarray(v) @ B                                        # Blender's axes -> the game's
def check(name, parts):
    """what the game counts on: closed skins, the sizes of the docstring, triangles; prints the numbers"""
    v = np.concatenate([game(m[0]) for m in parts.values()])
    lo, hi = v.min(0), v.max(0)
    bad = [f"{n or 'painted'} has {K.holes(m[0], m[1])} open edges" for n, m in parts.items() if K.holes(m[0], m[1])]
    t = sum(len(m[1]) for m in parts.values())
    most = next(k for q, k in sorted(TRIS.items(), key=lambda q: -len(q[0])) if name.startswith(q))
    bad += [f"{t} triangles, {most} allowed"] * (t > most)
    if name in ("GateSize", "GateSpeed"):
        free = (np.abs(v[:, 0]) < 6.3) & (np.abs(v[:, 1]) < 9.9)
        bad += [f"{free.sum()} corners stand in the opening"] * bool(free.any())
    if name.startswith("Gate") and name != "GateLock":
        bad += [f"{hi[0] - lo[0]:.2f} wide"] * bool(hi[0] > 8.56 or lo[0] < -8.56)
    print("  %-10s %5d tris  %s .. %s  %s" % (name, t, np.round(lo, 2), np.round(hi, 2), " ".join(f"{n or 'painted'}:{len(m[1])}" for n, m in parts.items())), "  <-- " + "; ".join(bad) if bad else "")
    return bad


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
def stage(sky=(.61, .73, .97), clear=False, front=1):
    """front = the side the player looks from: 1 = +Z, -1 = -Z"""
    sc = S.new_scene()
    _mats.clear()
    sc.render.film_transparent = clear
    if not clear:
        sc.render.image_settings.file_format = "JPEG"
        sc.render.image_settings.quality = 90
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (*sky, 1)
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = .8
    ld = bpy.data.lights.new("sun", "SUN")
    ld.energy, ld.angle, ld.use_shadow = 1.6, math.radians(3), False             # these parts throw no shadows in the game either
    o = bpy.data.objects.new("sun", ld)
    o.rotation_euler = Vector(B @ np.array((-.45, -.8, -.55 * front))).to_track_quat("-Z", "Y").to_euler()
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
    """six pictures: from the front, the side, the back, three quarters from above, from below, and as far away as the player first reads it"""
    stage()
    stand(objects(name, parts))
    vs = np.concatenate([game(m[0]) for m in parts.values()])
    c, big = (vs.min(0) + vs.max(0)) / 2, np.linalg.norm(vs.max(0) - vs.min(0))
    d, s = big * 1.42, -1 if name[:4] == "Bank" else 1                # a bank from the side he flies on
    for i, (x, y, z) in enumerate(((0, .04, 1), (s, .1, .12), (0, .1, -1), (s * .62, .5, .75), (s * -.55, -.5, .8))):
        q = np.array((x, y, z)) / np.linalg.norm((x, y, z))
        shoot(f"{name}_{i}.jpg", tuple(c + q * d), tuple(c), 44, (640, 720))
    shoot(f"{name}_5.jpg", (0, 8, 90), (0, -11.4, -10), 70, (1280, 720))


def valley(made, coins=True, gates=True):
    """what he flies through, put up as Flight/WindTunnel does it"""
    I, box = np.eye(3), lambda n: np.ptp(np.concatenate([game(np.array([v.co for v in me.vertices])) for _, me in made[n]]), axis=0)
    for i in range(2 * 11):
        n, s, k = "Bank" + "ABC"[((i + 1) * 5 // 3) % 3], 1 if i % 2 else -1, i // 2
        w, h, _ = box(n)
        stand(made[n], (s * (34 + ((i + 1) * 7 % 5) * 1.6 + w / 2), -15 + h / 2 - 6, 56 - 56 * k), I if s > 0 else turn(0, 180, 0))
    for k in range(10):
        n = "Floor" + "AB"[k % 2]
        stand(made[n], (0, -15 - box(n)[1] / 2, 60 - box(n)[2] * k), I)
    for k in range(5):
        stand(made["Ring"], (0, 0, -60 - 102 * k), I)
    if coins:
        for i in range(30):
            z = -14 - 9.0 * i
            if not gates or i > 10 or i < 8:
                stand(made["Coin"], (17 * math.sin(i * .3), 2 + 2 * math.sin(i * .21), z), turn(-14, 24 * i, 0))
    if gates:
        for x, n in ((-17, "GateSize"), (0, "GateSpeed"), (17, "GateGlide")):
            stand(made[n], (x, 0, -90 if gates is True else gates), I)


def icons():
    """the pictures for the screen, assets/ui/icon_train_*.png: the heads of the three gates and the coin, with the black edge of every other picture"""
    def size():                                                     # spread wider than on the gate, its short feathers paler: the tile behind it is gold too
        g, r, q = Blocks(.24), Blocks(.2), Blocks(.2)
        wings(g, r, q, 22, ((255, 178, 52), (255, 222, 120)))
        return build(("_Tint", g, HOT), ("", r, HOT), ("", q, HOT), most=4000)

    def speed():
        r, w, d, q = Blocks(.14), Blocks(.2), Blocks(.1), Blocks(.2)
        sneaker(r, w, d, q)
        return build(("", q, HOT), ("", w, HOT), ("_Tint", r, HOT), ("", d, HOT), most=4000)
    for name, model, like, R in (("size", size, "GateSize", (0, 0, 0)), ("speed", speed, "GateSpeed", (6, -16, 5)), ("glide", lambda: GateGlide(True), "GateGlide", (8, -20, 0)), ("coin", Coin, "Coin", (8, -26, -8))):
        sc, parts, R = stage((1, .97, .93), clear=True), model(), turn(*R)
        stand(objects(like, parts), (0, 0, 0), R)
        v = np.concatenate([game(m[0]) for m in parts.values()]) @ R.T
        lo, hi = v.min(0), v.max(0)
        c = (lo + hi) / 2
        sc.view_settings.exposure = -.02
        shoot("icon.png", (c[0], c[1], c[2] + 300), c, 10, (768, 768))
        cam = sc.camera.data
        cam.type, cam.ortho_scale = "ORTHO", 1.1 * max(hi[0] - lo[0], hi[1] - lo[1])
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(sc.render.filepath, check_existing=False)
        p = np.array(im.pixels[:]).reshape(768, 768, 4)
        ink = np.zeros((768, 768))
        for i in range(48):                                         # its shape a little bigger, in black, behind it
            for r in (7, 14):
                ink = np.maximum(ink, np.roll(p[..., 3], (round(r * math.sin(math.tau * i / 48)), round(r * math.cos(math.tau * i / 48))), (0, 1)))
        grey = p[..., :3].mean(2, keepdims=True)                    # as bright and full of colour as the painted pictures beside it
        p[..., :3] = np.clip(.5 + 1.16 * (grey + 1.34 * (p[..., :3] - grey) - .47), 0, 1)
        k = p[..., 3:]
        out = np.concatenate([p[..., :3] * k + np.array((.03, .02, .08)) * (1 - k) * ink[..., None], np.maximum(k, ink[..., None])], 2).reshape(256, 3, 256, 3, 4).mean((1, 3))
        out[..., :3] /= np.maximum(out[..., 3:], 1e-6)
        im = bpy.data.images.new("icon", 256, 256, alpha=True)
        im.pixels = np.clip(out, 0, 1).ravel()
        im.filepath_raw, im.file_format = os.path.join(ROOT, "assets", "ui", f"icon_train_{name}.png"), "PNG"
        os.makedirs(os.path.dirname(im.filepath_raw), exist_ok=True)
        im.save()
        print("PICTURE", im.filepath_raw)


LENS = (0, 9.9, 23.6), (0, 9.9 - 100 * math.sin(math.radians(9.8)), 23.6 - 100 * math.cos(math.radians(9.8))), 60         # Flight/WindTunnel's stance on a PC


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "icons" in args:
        return icons()
    names = [a for a in args if a in MODELS] or list(MODELS)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    made, bad = {}, []
    for n in names:
        made[n] = MODELS[n]()
        bad += [(n, b) for b in check(n, made[n])]
        bad += [("planes", w) for w in flicker([(n + k, game(m[0]), m[1]) for k, m in made[n].items()])]
    if len(names) == len(MODELS):
        parts = [{"name": n + k, "mesh": m, "kind": "glow" if k == "_Glow" else "tint" if k else "part", "glow": COLORS[n + k] if k == "_Glow" else None}
                 for n, p in made.items() for k, m in p.items()]
        K.export("WindTunnel", parts, colors=COLORS, open=OPEN)
    print("FAULTS", bad or "none")
    if "lens" in args:
        for f, kw in (("lens_line", {"gates": False}), ("lens_gates", {}), ("lens_near", {"gates": -44})):
            stage(clear=True)
            valley({n: objects(n, made[n]) for n in MODELS}, **kw)
            shoot(f + ".png", *LENS)
    if "views" in args:
        for n in names:
            views(n, made[n])


if __name__ == "__main__":
    main()
