"""reveal_garden (owner, 2026-12-23: "The background / setting model for the pet reveal section needs some work, make sure its fully refined
aswell."): the place every pet reveal stands in, a ruined temple garden on a high island among the clouds. reveal_worlds.py puts the ground
into its pack Stage, reveal_sets.py the rest into Shared and Floors. Blocks with soft edges, fused or laid side by side, and the light of
the clouds the owner likes in their colours (blockkit.lit): warm heads, cool fronts, dark seams.

Everything here is in blockkit's axes (Blender studs, front -Y, up +Z); show() turns it to Roblox (front +Z). What the game tints (the
ground, grass, bushes) is near white; the stone has its own colours."""
import math
import os
import re

import numpy as np
from mathutils import Matrix, Vector, geometry

import reveal_clouds as C
from blockkit import Heap, join, lit
from worldkit import ROOT, noise2, piece

# (lamps, air, what the stones throw back into their seams): a warm sun from the left and in front, blue air, violet seams
LAMPS = (((.35, .55, -1), np.array((.78, .69, .54))), ((-.5, 1, .1), np.array((.10, .11, .15)))), (.62, .71, 1, .5), (.62, .56, .92, .34)
TOP = (((.12, .2, -1), np.array((.74, .66, .53))), ((-.5, 1, .1), np.array((.08, .09, .12)))), *LAMPS[1:]      # for what the game turns as it likes

# warmer and darker than they shall look: the day's blue air whitens them, and the pet has to stay the brightest thing in the picture
CREAM, SAND, COOL = (241, 219, 178), (230, 198, 148), (204, 202, 210)
STONE = ((199, 180, 153), CREAM)                                  # a block's foot and head


def show(pack, name, mesh, most=10, lamps=LAMPS, floor=0.0, reach=30, others=(), pivot=(0, 0, 0), gain=1.0, rays=64):
    """bakes the light into a mesh and puts it into a pack. floor = the height of the ground it stands on (None: it hangs in the air)"""
    if floor is not None:
        o = np.abs(np.asarray(mesh[0])[:, :2]).max() * 3 + 50
        others = (*others, (np.array([(-o, -o, floor), (o, -o, floor), (o, o, floor), (-o, o, floor)]), np.array([(0, 1, 2), (0, 2, 3)]), np.zeros((4, 3)), np.zeros((4, 3))))
    m = lit([mesh], most, reach, rays, lamps, gain, others)[0]
    return piece(pack, name, C.rbx(m, 1), pivot=pivot)


# ------------------------------------------------------------------------------------------------ solids

def moved(mesh, at=(0, 0, 0), rot=(0, 0, 0), k=1.0):
    """a mesh turned (degrees, x then y then z), sized and put somewhere"""
    v, f, c, n = mesh
    R = np.array(Matrix.Rotation(math.radians(rot[2]), 3, "Z") @ Matrix.Rotation(math.radians(rot[1]), 3, "Y") @ Matrix.Rotation(math.radians(rot[0]), 3, "X"))
    return np.asarray(v) @ R.T * k + np.array(at, float), f, c, np.asarray(n) @ R.T


def inset(loop, e):
    """a closed line moved e studs to its left (into a body that lies on that side)"""
    p = np.asarray(loop, float)
    d = np.roll(p, -1, 0) - p
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    n = np.c_[-d[:, 1], d[:, 0]]
    m = np.roll(n, 1, 0)
    return p + e * (n + m) / np.maximum(1 + (n * m).sum(1, keepdims=True), .3)


def inside(p, loop):
    """which points p lie in the closed line"""
    x, y = np.asarray(p, float).T
    a = np.asarray(loop, float)
    b = np.roll(a, -1, 0)
    on = np.zeros(len(x), bool)
    for (x1, y1), (x2, y2) in zip(a, b):
        if y1 != y2:
            on ^= ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / (y2 - y1) + x1)
    return on


def fill(loops, points=()):
    """triangles between closed lines (the outer one counter-clockwise, holes clockwise), with more corners on the way for the colours"""
    if len(points) == 0:
        flat = [Vector((*q, 0)) for lp in loops for q in lp]
        t = np.array(geometry.tessellate_polygon([[Vector((*q, 0)) for q in lp] for lp in loops]))
        v = np.array([q[:2] for q in flat])
    else:
        v = np.array([q for lp in loops for q in lp] + list(points), float)
        e, k = [], 0
        for lp in loops:
            e += [(k + i, k + (i + 1) % len(lp)) for i in range(len(lp))]
            k += len(lp)
        q, _, t, *_ = geometry.delaunay_2d_cdt([Vector(p) for p in v], e, [], 0, 1e-5)
        assert len(q) == len(v), "corners fell together: %d of %d left" % (len(q), len(v))
        t = np.array(t)
        mid = np.array([tuple(p) for p in q])[t].mean(1)
        ok = inside(mid, loops[0])
        for lp in loops[1:]:
            ok &= ~inside(mid, lp)
        v, t = np.array([tuple(p) for p in q]), t[ok]
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    s = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    t = t[np.abs(s) > 1e-9]
    s = s[np.abs(s) > 1e-9]
    t[s < 0] = t[s < 0][:, ::-1]
    return v, t


def slab(loops, z0, z1, e, top, side=None, points=(), under=True):
    """a flat body with a soft upper edge, e wide (one for each line, 0 = sharp). loops = its outline (counter-clockwise) or [outline, holes
    clockwise ...]; top = a colour or a function of the corners; side = (foot, head)"""
    if np.ndim(loops[0][0]) == 0:
        loops = [loops]
    edges = np.broadcast_to(e, len(loops))
    side = side or ((np.array(top) * .8, top) if not callable(top) else STONE)
    V, F, K, N = [], [], [], []
    for lp, e in zip(loops, edges):
        p, q = np.asarray(lp, float), inset(lp, e)
        n = len(p)
        d = np.roll(p, -1, 0) - p
        out = np.c_[d[:, 1], -d[:, 0]] / np.linalg.norm(d, axis=1, keepdims=True)
        for i in range(n):
            j, k = (i + 1) % n, len(V)
            V += [(*p[i], z0), (*p[j], z0), (*p[j], z1 - e), (*p[i], z1 - e), (*q[j], z1), (*q[i], z1)]
            N += [(*out[i], 0)] * 4 + [(0, 0, 1)] * 2
            t = [np.array(top(q[[j, i]]), float) if callable(top) else np.array([top, top], float)][0]
            K += [side[0], side[0], side[1], side[1], t[0], t[1]]
            F += [(k, k + 1, k + 2), (k, k + 2, k + 3)] + ([(k + 3, k + 2, k + 4), (k + 3, k + 4, k + 5)] if e else [])
    v, t = fill([inset(lp, e) for lp, e in zip(loops, edges)], points)
    k = len(V)
    V += [(*p, z1) for p in v]
    N += [(0, 0, 1)] * len(v)
    K += list(top(v)) if callable(top) else [top] * len(v)
    F += [tuple(q + k) for q in t]
    if under:
        v, t = fill([np.asarray(lp, float) for lp in loops])
        k = len(V)
        V += [(*p, z0) for p in v]
        N += [(0, 0, -1)] * len(v)
        K += [side[0]] * len(v)
        F += [tuple(q[::-1] + k) for q in t]
    return np.array(V, float), np.array(F, int), np.array(K, float), np.array(N, float)


def loft(rings, tones, ends=(True, True)):
    """a body from cross-sections with the same number of corners (counter-clockwise from above): rings = [(corners, height or a height a
    corner)], tones = a colour a ring. Every side keeps its own light: edges stay crisp"""
    P = [np.c_[np.asarray(p, float), np.broadcast_to(np.asarray(z, float), len(p))] for p, z in rings]
    V, F, K, N = [], [], [], []
    n = len(P[0])
    for a, b, ca, cb in zip(P, P[1:], tones, tones[1:]):
        for i in range(n):
            j, k = (i + 1) % n, len(V)
            q = np.array([a[i], a[j], b[j], b[i]])
            w = np.cross(q[2] - q[0], q[3] - q[1])
            if np.linalg.norm(w) < 1e-9:
                continue
            V += list(q)
            N += [w / np.linalg.norm(w)] * 4
            K += [ca, ca, cb, cb]
            F += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
    for p, c, up, on in ((P[0], tones[0], -1, ends[0]), (P[-1], tones[-1], 1, ends[1])):
        if on:
            _, t = fill([p[:, :2]])
            k = len(V)
            V += list(p)
            N += [(0, 0, up)] * n
            K += [c] * n
            F += [tuple((q if up > 0 else q[::-1]) + k) for q in t]
    return np.array(V, float), np.array(F, int), np.array(K, float), np.array(N, float)


def ngon(n, r, turn=.5, squash=1.0):
    a = (np.arange(n) + turn) * 2 * np.pi / n
    return np.c_[r * np.cos(a), squash * r * np.sin(a)] / math.cos(math.pi / n)


def box(c, size, rot=(0, 0, 0), tone=STONE, bevel=.12, taper=(1, 1)):
    return Heap(tone, bevel).add(c, size, rot, taper=taper).mesh()


def mix(a, b, u):
    return np.array(a, float) * (1 - u) + np.array(b, float) * u


# ------------------------------------------------------------------------------------------------ the ground

REACH = 112                                                         # where the middle ground ends and the outer one begins
PATHS = ((101.5, 9.5, 74), (-62, 8.5, 70), (196, 8.5, 62), (24, 7.5, 58))      # direction (degrees, 90 = the horizon), width, how far out


def rough(seed, cell):
    """smooth noise 0..1 over the set, for points in studs"""
    g = noise2((130, 130), cell / 4, seed)

    def at(p):
        u = np.clip((np.asarray(p, float) + 260) / 4, 0, 128.9)
        i = u.astype(int)
        w = u - i
        x, y, a, b = i[:, 0], i[:, 1], w[:, 0], w[:, 1]
        return (g[x, y] * (1 - a) + g[np.minimum(x + 1, 129), y] * a) * (1 - b) + (g[x, np.minimum(y + 1, 129)] * (1 - a) + g[np.minimum(x + 1, 129), np.minimum(y + 1, 129)] * a) * b
    return at


def ragged(r, n, wild, seed, squash=(1, 1)):
    """a blocky outline round the middle: n corners, uneven"""
    q = np.random.default_rng(seed)
    a = (np.arange(n) + q.uniform(-.28, .28, n)) * 2 * np.pi / n
    d = r * (1 + q.uniform(-wild, wild, n))
    return np.c_[d * np.cos(a) * squash[0], d * np.sin(a) * squash[1]]


def middle():
    """the outline of the middle ground, and of what is laid out in it: the round floor and the paths that leave it"""
    core = ragged(REACH, 26, .028, 5)
    r0, pts = 31.2, []
    q = np.random.default_rng(8)
    for deg in np.arange(0, 360, 15):
        gap = [abs((deg - p[0] + 180) % 360 - 180) for p in PATHS]
        if min(gap) > 13:
            a = math.radians(deg)
            pts.append((deg % 360, r0 * (1 + q.uniform(-.015, .03)) * np.array((math.cos(a), math.sin(a)))))
    for deg, w, far in PATHS:
        a = math.radians(deg)
        d, s = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
        way = []
        for side in (-1, 1):
            row = [(t, side * (w / 2 * (1 - .32 * (t - r0) / (far - r0)) + q.uniform(-.5, .5))) for t in np.linspace(math.sqrt(r0 * r0 - w * w / 4) + .3, far, 7)]
            way.append(row if side < 0 else row[::-1])
        way = way[0] + [(far + 2.5, .3 * w * q.uniform(-.5, .5))] + way[1]
        pts += [(deg % 360 + 1e-3 * i, t * d + u * s) for i, (t, u) in enumerate(way)]
    pts.sort(key=lambda p: p[0])
    return core, np.array([p[1] for p in pts])


def dots(loops, step, r=(0, 1e9), seed=1, clear=.42):
    """corners strewn evenly between closed lines, none close to a line"""
    q = np.random.default_rng(seed)
    lo, hi = np.min(loops[0], 0), np.max(loops[0], 0)
    gx, gy = np.meshgrid(np.arange(lo[0], hi[0], step), np.arange(lo[1], hi[1], step * .87), indexing="ij")
    p = np.stack([gx + (np.arange(gx.shape[1]) % 2) * step / 2, gy], -1).reshape(-1, 2) + q.uniform(-.2, .2, (gx.size, 2)) * step
    d = np.hypot(*p.T)
    ok = inside(p, loops[0]) & (d >= r[0]) & (d < r[1])
    for lp in loops[1:]:
        ok &= ~inside(p, lp)
    p = p[ok]
    for lp in loops:
        a = np.asarray(lp, float)
        b = np.roll(a, -1, 0)
        for s, t in zip(a, b):
            w = np.clip(((p - s) @ (t - s)) / ((t - s) @ (t - s)), 0, 1)
            p = p[np.hypot(*(p - s - w[:, None] * (t - s)).T) > step * clear]
    return p


def turf(p):
    """the colour of the grass before the game tints it: worn light where one walks, darker and cooler in the hollows, straw here and there"""
    p = np.asarray(p, float)
    a, b, c = rough(3, 34)(p), rough(11, 11)(p), rough(19, 60)(p)
    near = np.exp(-((np.hypot(*p.T) - 31) / 7) ** 2)                     # by the floor's edge it stays lush and dark
    k = np.clip(1.06 - .17 * np.clip((a - .38) * 2.2, 0, 1) - .24 * b - .1 * near, .6, 1)[:, None]      # deeper, the gold and the fire tiers' ground had dark blotches
    warm = np.clip((c - .46) * 2.8, 0, 1)[:, None]
    return 255 * k * (np.array((.91, .97, .97)) * (1 - warm) + np.array((1.0, .985, .8)) * warm)


def swell(p, cut):
    """how high the grass stands: level round the floor, along the paths and where the next ground begins, soft rises between them"""
    p = np.asarray(p, float)
    r, off = np.hypot(*p.T), np.hypot(*(p[:, None] - cut[None]).transpose(2, 0, 1)).min(1)
    room = np.clip((r - 60) / 10, 0, 1) * np.clip((105 - r) / 8, 0, 1) * np.clip((off - 4) / 8, 0, 1)
    return 1.2 * room * np.clip(rough(31, 17)(p) * 1.9 - .55, 0, 1)


def earth(p):
    b = rough(7, 9)(np.asarray(p, float))[:, None]
    return np.array((128, 122, 116)) * (1 - b) + np.array((172, 164, 148)) * b


def ground():
    """Core: the middle, 224 across, its turf cut out where the floor and the paths lie; Plain: the ground round it up to the island's
    edge, with terraces that rise behind the garden"""
    core, cut = middle()
    bed = slab([core], -26, -.42, 0, earth, ((92, 86, 96), (120, 112, 112)), points=dots([core], 9, (0, 80), 2))
    hole = cut[::-1]
    p = np.concatenate([dots([core, hole], 4.6, (0, 60), 3), dots([core, hole], 8.5, (60, 200), 4)])
    sod = slab([core, hole], -.8, 0, (0, .24), turf, ((96, 92, 84), (170, 172, 150)), points=p, under=False)
    v, f, c, n = sod
    up = n[:, 2] > .9
    p = v[up, :2]
    slope = [(swell(p + d, cut) - swell(p - d, cut)) / 2 for d in np.eye(2)]
    to = np.c_[-slope[0], -slope[1], np.ones(len(p))]
    n[up] = to / np.linalg.norm(to, axis=1, keepdims=True)
    v[up, 2] += swell(p, cut)
    return core, bed, (v, f, c, n)


def feet():
    """what stands in the garden, where RevealSet's own rows put it: it throws its soft shade on the ground (in the game it throws none)"""
    make = {"Gate": gate, "Statue": statue, "Basin": lambda: basin()[0], "Wall": wall, "Column": column, "ColumnBroken": lambda: column(broken=80), "Drum": drum, "Urn": urn,
            "BlockA": lambda: block(1, (11, 5.4, 4.6)), "BlockB": lambda: block(4, (7.6, 5.8, 4.2), False), "Bush": lambda: bush(4)}
    made, out = {}, []
    src = open(os.path.join(ROOT, "src", "client", "Pets", "RevealSet.luau"), encoding="utf-8").read()
    for name, row in re.findall(r'\{ "\w+", "Shared", "(\w+)", ([-\d., ]+) \}', src):
        x, z, turn, k, *r = (float(v) for v in row.split(","))
        made[name] = made.get(name) or make[name]()
        out.append(moved(made[name], (x, -z, r[0] - 10 * k if name == "Drum" else 0), (0, 0, turn), k))
    assert len(out) > 20, "RevealSet's GARDEN rows were not found"
    return out


SEEDS = [(0, 0)] + [(44 * math.cos(a), 44 * math.sin(a)) for a in np.arange(6) * math.tau / 6 + .3] + [(90 * math.cos(a), 90 * math.sin(a)) for a in np.arange(10) * math.tau / 10 + .1]


def cut_to(poly, nx, ny, d):
    """the part of a polygon (rows of numbers, the place first) where nx x + ny y <= d; what else the rows hold goes along"""
    out = []
    for p, q in zip(poly, np.roll(poly, -1, 0)):
        a, b = nx * p[0] + ny * p[1] - d, nx * q[0] + ny * q[1] - d
        if a <= 0:
            out.append(p)
        if a * b < 0:
            out.append(p + (q - p) * a / (a - b))
    return np.array(out).reshape(-1, len(poly[0]))


def plates(core, grass, floor):
    """the middle ground, its floor with it, broken into 17 pieces that can lift, fall or lock together: each keeps its share of the top as
    it is, on a body of earth and rock. The game gives a plate one colour, the stone's: the grass has its own darker one in the storm (TURF
    against MARBLE in RevealSet) painted on"""
    grass = (grass[0], grass[1], grass[2] * (.57, .605, .664), grass[3])
    v, f, c, n = join(grass, floor)
    rows = np.c_[v, c, n]
    q = np.random.default_rng(11)
    seeds = [(x + q.uniform(-9, 9) * (i > 0), -y - q.uniform(-9, 9) * (i > 0)) for i, (x, y) in enumerate(SEEDS)]
    for i, (x, y) in enumerate(seeds):
        sides = []
        for j, (a, b) in enumerate(seeds):
            if j != i:
                w = np.array((a - x, b - y))
                sides.append((*w, float(w @ ((x + a) / 2, (y + b) / 2))))
        lp = np.asarray(core, float)
        for h in sides:
            lp = cut_to(lp, *h)
        V, F = [], []
        for t in f:
            p = rows[t]
            for h in sides:
                if (p[:, :2] @ h[:2] > h[2]).any():
                    p = cut_to(p, *h)
                    if len(p) < 3:
                        break
            if len(p) > 2 and p[:, 2].min() > -1:
                F += [(len(V), len(V) + k, len(V) + k + 1) for k in range(1, len(p) - 1)]
                V += list(p)
        V = np.array(V)
        lp = lp[np.linalg.norm(lp - np.roll(lp, 1, 0), axis=1) > .5]
        mid = lp.mean(0)
        deep = q.uniform(24, 40)
        size = lambda k, w: mid + (lp - mid) * k * (1 + w * np.sin(np.arange(len(lp)) * 2.4 + i))[:, None]           # noqa: E731
        body = loft([(size(1, 0), 0), (size(1, 0), -3), (size(.985, .02), -11), (size(.8, .07), -.55 * deep - 4), (size(.44, .12), -deep - 2)][::-1],
                    [(112, 108, 110), (99, 94, 99), (92, 87, 93), (82, 74, 69), (112, 104, 87)][::-1], (True, False))
        body = lit([body], 40, 30, 48, TOP, 1.0)[0]
        piece("Stage", "Plate%02d" % (i + 1), C.rbx(join((V[:, :3], np.array(F), V[:, 3:6], V[:, 6:9]), body), 1), pivot=(0, 0, 0), at=[round(x, 1), round(-y, 1)])


def boulder(seed, blocks, size, tone=((142, 136, 150), (224, 218, 214))):
    """a rock, soft-edged and flat below, about `size` across"""
    q = np.random.default_rng(seed)
    h = Heap(tone, .13)
    for c, s in blocks:
        h.add(c, s, tuple(q.uniform(-13, 13, 3)), taper=(.8, .8))
    v, f, c, n = h.mesh()
    lo, hi = v.min(0), v.max(0)
    return (v - (lo + hi) / 2) * (np.array(size) / (hi - lo)), f, c, n


def peak():
    """a far landmark that rises out of the cloud sea: spires of stacked blocks under snow, 430 high"""
    q = np.random.default_rng(21)
    rock, snow = np.array(((112, 116, 160), (168, 174, 208))), np.array(((190, 206, 240), (255, 255, 255)))
    h = Heap(lambda c, z0, z1: rock if z0 < 150 else snow, .1)
    for x, y, high, w, lean in ((0, 0, 430, 104, 20), (-122, -12, 260, 92, -20), (116, 14, 326, 88, 24), (52, -56, 180, 92, 8), (-54, -50, 212, 78, -8)):
        z = 0
        for k, (part, fat, tip) in enumerate(((.44, 1.36, .72), (.34, .94, .66), (.3, .58, .42))):
            t = high * part
            m = z + t / 2
            h.add((x + lean * m / high + q.uniform(-5, 5), y + q.uniform(-5, 5), m), (w * fat, w * fat * .8, t * 1.06), (0, q.uniform(-4, 4), q.uniform(-16, 16)), taper=(tip, tip))
            if k < 2:
                a = q.uniform(-2.6, -.5)
                h.add((x + w * fat * .42 * math.cos(a), y + w * fat * .36 * math.sin(a), z + t * .34), (w * .5, w * .44, t * .72), (0, 0, q.uniform(-30, 30)), taper=(.6, .6))
            z += t * .94
    return h.mesh()


def Stage():
    core, bed, sod = ground()
    middle_ground = lit([join(bed, sod)], 40, 14, 64, LAMPS, 1.0, feet())[0]
    piece("Stage", "Core", C.rbx(middle_ground, 1), pivot=(0, 0, 0))
    bare = lit([join(bed, sod)], 40, 14, 64, LAMPS, 1.0)[0]                    # a plate flies: what stood on it has left, and most of its shade with it
    plates(core, (bare[0], bare[1], .3 * middle_ground[2] + .7 * bare[2], bare[3]), laid())

    rim = ragged(1, 34, .07, 21) * np.array((206, 208))
    rim[:, 1] = np.where(rim[:, 1] < 0, rim[:, 1] * 1.2, rim[:, 1] * .93)      # it reaches further toward the camera's side
    hole = core[::-1]
    parts = [slab([rim, hole], -34, 0, (.7, 0), turf, ((92, 86, 100), (168, 168, 150)), points=dots([rim, hole], 15, seed=6))]
    q = np.random.default_rng(4)
    for deg, r, wide, deep, steps in ((38, 160, 74, 38, 3), (141, 152, 82, 42, 3), (188, 168, 60, 38, 2), (-17, 170, 58, 40, 2), (102, 176, 40, 22, 1), (-165, 178, 60, 40, 2), (-33, 184, 60, 38, 2)):
        a, h = math.radians(deg), 0.0
        for s in range(steps):
            k, n = 1 - .27 * s, 9
            b = (np.arange(n) + q.uniform(-.25, .25, n)) * 2 * np.pi / n
            d = np.c_[deep / 2 * k * np.cos(b), wide / 2 * k * np.sin(b)] * q.uniform(.86, 1.1, (n, 1))
            lp = r * np.array((math.cos(a), math.sin(a))) + d @ np.array(((math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))))
            up = q.uniform(2.6, 4.2)
            parts.append(slab([lp], h - 1.5, h + up, .8, turf, ((104, 98, 104), (176, 176, 156)), points=dots([lp], 13, seed=20 + s), under=False))
            h += up
    show("Stage", "Plain", join(*parts), most=60, floor=None, reach=26, others=feet())

    show("Stage", "RockA", boulder(1, (((0, 0, 4), (13, 11, 9)), ((-6, -2, 2.6), (7, 8, 6)), ((5.6, 1.6, 2.8), (7.4, 8, 6.4))), (20, 16, 15)), most=14, lamps=TOP, floor=-7.4, pivot=None)
    show("Stage", "RockB", boulder(2, (((0, 0, 6), (8.6, 8, 13)), ((3.4, -2.4, 3), (6.4, 7, 6.6)), ((-3.6, 1.4, 2.4), (6, 7, 5))), (14, 14, 17)), most=14, lamps=TOP, floor=-8.4, pivot=None)
    show("Stage", "RockC", boulder(7, (((-3, 0, 1.6), (13, 12, 4)), ((6.4, 1.6, 1.3), (8.4, 10, 3.2))), (22, 16, 6)), most=16, lamps=TOP, floor=-2.9, pivot=None)
    show("Stage", "Pebble", boulder(3, (((0, 0, 4), (12, 10, 8)),), (20, 15, 12), STONE), most=40, lamps=TOP, gain=1.2, pivot=None, floor=None)   # a chip of the paving
    show("Stage", "Peak", peak(), most=130, floor=None, reach=160)
    show("Stage", "IsleA", isle(3, 210, 120, 96), most=80, floor=None, reach=60)
    show("Stage", "IsleB", isle(8, 130, 86, 74, temple=False), most=70, floor=None, reach=50)
    show("Stage", "IsleC", tiers(), most=60, floor=None, reach=40, pivot=None)


# ------------------------------------------------------------------------------------------------ the laid floor

def wedge(r0, r1, a0, a1, gap):
    """a stone of a ring: four corners, its sides `gap` studs from its neighbours"""
    h0, h1 = gap / 2 / r0, gap / 2 / r1
    return np.array([(r0 * math.cos(a0 + h0), r0 * math.sin(a0 + h0)), (r1 * math.cos(a0 + h1), r1 * math.sin(a0 + h1)), (r1 * math.cos(a1 - h1), r1 * math.sin(a1 - h1)), (r0 * math.cos(a1 - h0), r0 * math.sin(a1 - h0))])


def cracked(lp, q):
    """a stone broken in two, or with a corner gone"""
    n = len(lp)
    i, j = q.integers(0, n), q.uniform(.35, .65)
    k = (i + n // 2) % n
    a = lp[i] * (1 - j) + lp[(i + 1) % n] * j
    b = lp[k] * j + lp[(k + 1) % n] * (1 - j)
    one = [a] + [lp[(i + 1 + s) % n] for s in range((k - i) % n)] + [b]
    two = [b] + [lp[(k + 1 + s) % n] for s in range((i - k) % n)] + [a]
    return [inset(np.array(p), .13) for p in (one, two) if len(p) > 2]


def paving():
    """the round floor of the temple: a star of eight feathers in the middle, rings of worn stones round it, and flagstones that lead away"""
    q = np.random.default_rng(12)
    out = []

    def lay(lp, tone, sink=0.0, e=.13):
        k = q.uniform(.90, 1.03)
        t = np.clip(np.array(tone, float) * k + q.uniform(-5, 5), 0, 255)
        z = .05 - sink
        m = slab([lp], -.5, z, e, t, (t * .62, t * .86), under=False)
        out.append(m)

    lay(ngon(8, 2.5), CREAM, e=.2)
    for i in range(8):
        a = i * math.pi / 4 + math.pi / 8
        d, s = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
        # a feather: narrow at its root, widest two thirds out, its tip cut slantwise; the quill splits it into a light and a warm half
        for side in (-1, 1):
            lp = np.array([x * d + side * y * s for x, y in ((2.95, .06), (2.95, .62), (6.4, 1.72), (8.3 - .3 * side, 1.72), (9.75, .06))])
            lay(lp if signed(lp) > 0 else lp[::-1], CREAM if side > 0 else SAND)
        b = a + math.pi / 8
        lp = np.array([(5.0 * math.cos(b), 5.0 * math.sin(b))] + [(9.6 * math.cos(b + w), 9.6 * math.sin(b + w)) for w in (-.17, 0, .17)])
        lay(inset(lp, .08), COOL, .03)
    for r0, r1, n, tones, gone, off in ((10.1, 13.3, 20, (COOL, COOL), 0, 0), (13.65, 19.6, 20, (CREAM, SAND), .0, .5), (19.95, 26.4, 26, (CREAM, CREAM, COOL), .07, .2), (26.75, 29.6, 40, (SAND, COOL), .12, 0)):
        for i in range(n):
            if q.random() < gone:
                continue
            a0, a1 = (i + off) * 2 * math.pi / n, (i + 1 + off) * 2 * math.pi / n
            lp = wedge(r0 + q.uniform(0, .1), r1 - q.uniform(0, .12), a0, a1, .28)
            tone = tones[i % len(tones)]
            for part in cracked(lp, q) if q.random() < .16 else [lp]:
                lay(part, tone, q.uniform(0, .07))
    for deg, w, far in PATHS:
        a = math.radians(deg)
        d, s = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
        t = 31.0
        while t < far - 2:
            L = q.uniform(3.4, 5.6)
            u = (t - 31) / (far - 31)
            half = w / 2 * (1 - .32 * u) - .5
            split = q.uniform(-.3, .3) * half
            for lo, hi in ((-half, split - .16), (split + .16, half)):
                if q.random() < .1 + .5 * u:
                    continue
                c = [(t + q.uniform(0, .3), lo), (t + L - q.uniform(.3, .6), lo + q.uniform(0, .3)), (t + L - q.uniform(.3, .6), hi - q.uniform(0, .3)), (t + q.uniform(0, .3), hi)]
                lay(np.array([x * d + y * s for x, y in c]), (CREAM, COOL, SAND)[q.integers(0, 3)], q.uniform(0, .16))
            t += L
    return join(*out)


LAID = []


def laid():
    """the floor with its light, made once: a pack of its own (Paving), and part of the plates it breaks into"""
    if not LAID:
        _, bed, sod = ground()
        LAID.append(lit([paving()], 9, 6, 64, LAMPS, 1.0, (bed, sod))[0])
    return LAID[0]


def signed(lp):
    x, y = np.asarray(lp).T
    return .5 * float((x * np.roll(y, -1) - y * np.roll(x, -1)).sum())


def crater():
    """what the fallen cloud did to the floor: its stones thrown up on the far side, chips round them. Low, and none toward the camera"""
    q = np.random.default_rng(9)
    out = []
    for deg, r, w, tilt in ((14, 13.6, 4.2, 15), (38, 12.2, 3.6, 24), (57, 14.4, 4.4, 13), (76, 12.4, 3.4, 20), (97, 13.8, 4.6, 16), (120, 12.3, 3.8, 25), (143, 14.2, 4.2, 14), (166, 12.8, 3.6, 21)):
        a = math.radians(deg)
        t = mix(CREAM, COOL, q.random())
        lp = np.array([(-1.5, -w / 2), (1.5, -w / 2 * .84), (1.7, w / 2), (-1.4, w / 2 * .9)]) + q.uniform(-.2, .2, (4, 2))
        m = slab([lp], 0, .66, .13, t, (t * .7, t * .9))
        m = moved(m, rot=(0, -tilt, 0))
        out.append(moved(m, (r * math.cos(a), r * math.sin(a), 1.62 * math.sin(math.radians(tilt)) - .1), (0, 0, deg)))
    for i in range(20):
        a, r, s = math.radians(q.uniform(-4, 184)), q.uniform(9.4, 17.5), q.uniform(.4, 1.0)
        t = np.array(mix(CREAM, COOL, q.random()))
        out.append(box((r * math.cos(a), r * math.sin(a), s * .28), (s * 1.3, s, s * .7), (0, 0, q.uniform(0, 90)), (t * .74, t), .16))
    return join(*out)


# ------------------------------------------------------------------------------------------------ the temple's stones

def fluted(R, n=8, w=(.8, .4), deep=.115):
    """a column's cross-section: n sides, a wide shallow groove down each, a narrow ridge between two (broad ridges made a cogwheel of it)"""
    t, out = math.tan(math.pi / n), []
    for i in range(n):
        a = 2 * math.pi * i / n
        d, s = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
        out += [d * R * (1 - k) + s * u * t * R for u, k in ((-1, 0), (-w[0], 0), (-w[1], deep), (w[1], deep), (w[0], 0))]
    return np.array(out)


def foot(q):
    """plinth and rings a column stands on: 30 wide, 13 high"""
    s = 15
    base = slab([np.array(((-s + 1.2, -s), (s - 1.2, -s), (s, -s + 1.2), (s, s - 1.2), (s - 1.2, s), (-s + 1.2, s), (-s, s - 1.2), (-s, -s + 1.2)))], -1.5, 5, .8, CREAM, STONE)
    rings = loft([(ngon(8, r), z) for r, z in ((13.2, 5), (14.1, 5.9), (14.1, 7.7), (13, 8.6), (11.5, 9), (11.5, 9.7), (12.4, 10.2), (12.4, 11.7), (11.4, 12.4))],
                 [STONE[0], CREAM, CREAM, CREAM, STONE[0], STONE[0], CREAM, CREAM, CREAM], (False, True))
    return [base, rings]


def shaft(q, z0, z1, R0, R1, drums, broken=0.0):
    """stacked drums with a dark seam between them; broken = the last one split: two chunks of it still stand, that many studs high"""
    cuts = np.linspace(z0, z1, drums + 1)
    cuts[1:-1] += q.uniform(-1.6, 1.6, drums - 1)
    rad = lambda z: R0 + (R1 - R0) * ((z - z0) / (z1 - z0)) ** 1.5                                # noqa: E731
    rings, tones = [], []
    for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
        t, off = np.array(CREAM) * q.uniform(.93, 1.0), q.uniform(-.18, .18, 2)
        if k == 0:
            rings.append((fluted(rad(a) - .7), a))
            tones.append(t * .7)
        rings.append((fluted(rad(a)) + off, a + .75))
        tones.append(t * .93)
        c = b - broken * (k == drums - 1)
        rings += [(fluted(rad(b)) + off, c - .75), (fluted(rad(b) - .7), c)]
        tones += [t, t * (.92 if broken and k == drums - 1 else .7)]
    out = [loft(rings, tones, (False, True))]
    if broken:
        r = fluted(rad(z1) - .4) + off
        for lines, high, lean in (((((-.5, .87), .9),), .9, (-.2, .42)), ((((.5, -.87), -1.5), ((-.87, -.5), 1.6)), .34, (.22, .16))):
            lp = r
            for (nx, ny), d in lines:
                lp = cut_to(lp, nx, ny, d)
            v, f, tone, n = slab([lp], c - .6, c + broken * high, .55, t, (t * .8, t * .97), under=False)
            v = np.array(v)
            v[:, 2] += np.where(v[:, 2] > c + 1, v[:, :2] @ np.array(lean), 0)
            out.append((v, f, tone, n))
    return join(*out)


def column(high=150, broken=None):
    q = np.random.default_rng(6 if broken else 2)
    out = foot(q)
    if broken:
        out.append(shaft(q, 12.4, broken, 10.4, 9.3, 3, 11))
        for a, r, s in ((.4, 14.4, 2.6), (2.2, 15.6, 2), (3.6, 15.2, 3), (5.3, 14.8, 2.2)):
            out.append(box((r * math.cos(a), r * math.sin(a), 5 + s * .3), (s * 1.4, s, s * .8), (0, 0, math.degrees(a) + 30), bevel=.16))
        return join(*out)
    out.append(shaft(q, 12.4, high - 18, 10.4, 8.8, 5))
    z = high - 18
    out.append(loft([(ngon(8, r), h) for r, h in ((9.2, z - 5.6), (10.1, z - 4.8), (10.1, z - 1.4), (9.4, z - .6))], [(196, 126, 36)] + [(250, 204, 92)] * 3))            # its gold collar
    out.append(loft([(ngon(8, r), h) for r, h in ((8.4, z), (9.8, z + .8), (9.8, z + 2.2), (9.0, z + 2.8), (9.4, z + 4), (13.6, z + 9.6), (13.6, z + 11.4))], [STONE[0], CREAM, CREAM, STONE[0], CREAM, CREAM, CREAM], (False, True)))
    h = Heap(STONE, .1)
    h.add((0, 0, z + 14.2), (30, 30, 6.4), bevel=.9)
    for sx in (-1, 1):
        for sy in (-1, 1):
            h.add((sx * 10.6, sy * 10.6, z + 8.4), (7.4, 5, 8.4), (0, 0, sx * sy * -45), bevel=.9)
    out.append(h.mesh())
    return join(*out)


def drum():
    """a piece of a fallen shaft: three drums that slid apart as it hit the ground. Along x, lying on a flat side, 63 long"""
    q, out, x = np.random.default_rng(3), [], -31.5
    for L, R, turn, yaw, dy in ((21, 10.0, 0, 3, 0), (22, 10.0, 45, -4, .9), (17, 9.9, 90, 5, -1.2)):
        t = np.array(CREAM) * q.uniform(.94, 1)
        jag = np.round(np.sin(np.arange(40) * .55 + x) * 1.4) / 1.4 * .9 if L < 20 else 0
        f = fluted(R)
        disc = f / np.linalg.norm(f, axis=1)[:, None] * R * .97                 # the flutes run out before an open end: cut across they look like a cogwheel
        first, last = not out, L < 20
        rings = [(disc * .92, 0), (disc, .8), (disc, 2.2), (f, 3.4)] if first else [(fluted(R - .8), 0), (f, .8)]
        rings += [(f, L - 3.4 + jag), (disc, L - 2.2 + jag), (disc, L - .8 + jag), (disc * .92, L + jag)] if last else [(f, L - .8), (fluted(R - .8), L)]
        m = loft(rings, [t * .86] + [t] * (len(rings) - 2) + [t * .86])
        for end, s, open_ in ((0, -1, first), (L, 1, last)):                 # and they show how it was laid: a raised bed and the pin that held it
            if open_:
                bed = [(ngon(8, .58 * R), end - s), (ngon(8, .52 * R), end + .5 * s)], [(ngon(4, 1.5), end), (ngon(4, 1.3), end + 1.3 * s)]
                for rings, t0 in zip(bed, (t, np.array(SAND) * .8)):
                    m = join(m, loft(rings[::s], [t0, t0 * .8][::s], (s < 0, s > 0)))
        out.append(moved(moved(m, (0, 0, 0), (0, 90, 0)), (x, dy, R - 1e-3), (0, 0, yaw)))
        x += L + 1.3
    return join(*out)


def block(seed, size, ledge=True):
    """a fallen stone of the walls, lying flat"""
    q = np.random.default_rng(seed)
    L, W, H = size
    h = Heap(STONE, .09)
    h.add((0, 0, H / 2 - .15), (L, W, H + .3), (0, 0, 0))
    if ledge:
        h.add((.1 * L, 0, H * .82), (L * .86, W * 1.18, H * .34))
        h.cut((-L * .5, W * .4, H), (L * .5, W * .5, H * .7), (12, 20, 25), tone=(STONE[0], STONE[1]))
    else:
        h.cut((L * .5, -W * .42, H * .9), (L * .45, W * .6, H * .7), (0, -18, 30), tone=(STONE[0], STONE[1]))
    return h.mesh()


def wall(seed=5):
    """a stretch of the garden's old wall: three courses, the upper ones half gone"""
    q, out = np.random.default_rng(seed), []
    for row, (z, lo, hi) in enumerate(((0, -18, 18), (3.1, -18, 9), (6.2, -12, 1))):
        x = lo + (0 if row % 2 == 0 else 1.6)
        while x < hi - 2:
            L = min(q.uniform(5.4, 8.4), hi - x)
            t = np.array(CREAM) * q.uniform(.88, 1.0)
            out.append(box((x + L / 2, q.uniform(-.16, .16), z + 1.5), (L - .16, 3.6 - .25 * row, 3.06), (0, 0, q.uniform(-1.4, 1.4)), (t * .8, t), .08))
            x += L
    out.append(box((13, -3.4, 1.05), (5, 3, 2.4), (0, 0, 28), bevel=.1))
    return join(*out)


def wing(h, sx, root, arm, feathers, wide=1.5, thick=.8, vane=1.26):
    """one stone wing: a bone that follows arm (x, z from the root), and feathers that hang from it, each over the last. feathers =
    (how far along the bone 0..1, degrees over the level, length)"""
    arm, root = np.array(arm, float), np.array(root, float)
    at = np.r_[0, np.cumsum(np.linalg.norm(np.diff(arm, axis=0), axis=1))]
    for p, q in zip(arm, arm[1:]):
        m, d = (p + q) / 2, q - p
        h.add(tuple(root + (sx * m[0], -.25 * thick, m[1])), (.86 * wide, thick * 1.35, np.hypot(*d) + .7), (0, sx * (90 - math.degrees(math.atan2(d[1], d[0]))), 0), bevel=.24)
    for i, (t, a, L) in enumerate(feathers):
        u = math.radians(a)
        p = np.array([np.interp(t * at[-1], at, arm[:, k]) for k in (0, 1)]) + np.array((math.cos(u), math.sin(u))) * L * .46
        h.add(tuple(root + (sx * p[0], .1 + .11 * i * thick, p[1])), (vane, thick, L), (0, sx * (90 - a), 0), taper=(1.2, .8), bevel=.22)


def gate():
    """the garden's gate, right behind where the pet stands in the last pictures: 11 studs between its piers, 12 under its crown, two wings
    of stone on the keystone, the wall it stood in broken off to both sides, three worn steps up to it"""
    q = np.random.default_rng(17)
    h = Heap(STONE, .1)
    h.add((0, .4, 0), (25, 9.4, 1.9), bevel=.28)                              # the floor it stands on, and its steps
    h.add((.3, -5.1, -.2), (15.5, 3.6, 1.36), (0, 0, .8), bevel=.24)
    h.add((-.4, -7.6, -.36), (13.2, 3.2, .98), (0, 0, -1.4), bevel=.22)
    for sx in (-1, 1):
        x = sx * 7.4
        h.add((x, 0, 1.7), (5.2, 5, 1.7), (0, 0, q.uniform(-1, 1)))
        h.add((x + q.uniform(-.08, .08), 0, 3.6), (3.9, 3.9, 2.7), (0, 0, q.uniform(-1.6, 1.6)))
        h.add((x + q.uniform(-.08, .08), 0, 5.6), (3.9, 3.9, 1.9), (0, 0, q.uniform(-1.6, 1.6)))
        h.add((x, 0, 6.95), (5, 4.9, 1.0), (0, 0, 0))
    for x, z, L, t in ((-12.1, 2.1, 5.4, 2.6), (-12.4, 4.4, 4.6, 2.1), (-16.6, 1.7, 3.8, 2.3), (12.2, 2.1, 5.2, 2.6), (11.5, 4.3, 3.4, 2.0)):
        h.add((x, .3, z), (L, 3.1, t), (0, 0, q.uniform(-2, 2)))
    out = [h.mesh()]
    n, r0, r1, z = 9, 5.45, 8.15, 7.42
    for i in range(n):
        a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
        key = i == n // 2
        t = np.array(CREAM if i % 2 == 0 else mix(CREAM, SAND, .6)) * q.uniform(.95, 1)
        lp = wedge(r0 - (.5 if key else 0), r1 + (.9 if key else q.uniform(-.1, .15)), a0, a1, .12)
        d = 4.5 if key else 3.7 + q.uniform(-.1, .1)
        m = slab([lp], -d / 2, d / 2, .2, t, (t * .82, t))                        # lies on its back; stood up: x stays, its y becomes the height
        out.append(moved(m, (0, 0, z), (90, 0, 0)))
    w = Heap(STONE, .16)
    w.add((0, -.5, 16.7), (2.6, 2.4, 2.6), (0, 45, 0), bevel=.3)
    for sx in (-1, 1):
        wing(w, sx, (sx * .5, .1, 16.6), ((0, 0), (2.2, 1.9), (4.6, 2.9), (7, 2.7)), ((.12, -84, 2.6), (.28, -76, 3.2), (.44, -66, 3.7), (.6, -55, 4.0), (.76, -43, 4.1), (.9, -29, 3.9), (1, -10, 3.1)))
    out.append(w.mesh())
    return join(*out)


def statue():
    """a winged victory on her pedestal, 19 studs high in all"""
    h = Heap(STONE, .11)
    for c, s in (((0, 0, .55), (8, 8, 1.7)), ((0, 0, 1.75), (6.8, 6.8, .9)), ((0, 0, 3.8), (5.4, 5.4, 3.6)), ((0, 0, 5.9), (6.6, 6.6, .9))):
        h.add(c, s)
    h.add((0, .1, 8.3), (3.9, 3.3, 4.4), (0, 0, 0), taper=(.66, .7), bevel=.34)                  # her robe, and the folds that blow back
    h.add((.95, .7, 7.7), (1.7, 3.4, 3.4), (9, 0, -10), taper=(.7, .6), bevel=.3)
    h.add((-1.0, .5, 7.5), (1.6, 3.0, 3.0), (8, 0, 12), taper=(.7, .6), bevel=.3)
    h.add((-.6, -1.3, 7.7), (1.2, 1.0, 3.2), (-6, 0, 0), taper=(.7, .7), bevel=.24)
    h.add((0, 0, 11.1), (2.5, 1.8, 2.3), (0, 0, 0), taper=(1.14, 1), bevel=.3)
    h.add((0, 0, 10.2), (2.5, 2.0, .5), bevel=.14)
    h.add((0, -.05, 12.3), (3.3, 1.8, 1.0), bevel=.3)
    h.add((0, -.2, 13.05), (1.0, 1.0, .9), bevel=.12)
    h.add((0, -.25, 14.1), (1.9, 1.85, 1.9), (0, 0, 8), bevel=.34)                               # head, hair and wreath
    h.add((0, .35, 14.6), (2.2, 1.7, 1.5), (0, 0, 8), bevel=.32)
    h.add((0, 1.25, 14.2), (1.0, .9, 1.0), (0, 0, 8), bevel=.2)
    h.add((1.95, -.6, 11.5), (1.0, 1.0, 2.6), (-24, -16, 0), bevel=.22)                           # one arm down with her robe, one holds the wreath up
    h.add((1.75, -1.55, 10.2), (.95, 2.2, .95), (6, 0, 18), bevel=.22)
    h.add((-2.0, -.5, 13.4), (1.0, 1.0, 2.7), (10, -22, 0), bevel=.22)
    h.add((-2.5, -.75, 15.4), (.95, .95, 2.4), (8, -6, 0), bevel=.22)
    for i in range(8):
        a = i * math.pi / 4
        h.add((-2.65 + .95 * math.cos(a), -.9, 17.3 + .95 * math.sin(a)), (.86, .6, .5), (0, -math.degrees(a) + 90, 0), bevel=.12)
    for sx in (-1, 1):                                                                        # wings, half open, high behind her
        wing(h, sx, (sx * .6, 1.6, 11.6), ((0, 0), (1.6, 2.4), (2.7, 4.9), (3.1, 6.5)), ((.1, -76, 3.6), (.3, -60, 4.3), (.5, -42, 4.8), (.68, -20, 5.0), (.86, 6, 4.8), (1, 36, 4.0)), 1.35, .8, 1.85)
    return h.mesh()


def urn():
    rings = ((1.55, 0), (1.55, .5), (.85, .95), (.85, 1.35), (1.9, 2.4), (2.35, 3.5), (2.1, 4.6), (1.35, 5.3), (1.35, 5.7), (1.95, 6.05), (1.95, 6.55), (1.5, 6.55), (1.3, 6.0))
    body = loft([(ngon(8, r), z) for r, z in rings], [STONE[0], CREAM, STONE[0], STONE[0], CREAM, CREAM, CREAM, STONE[0], STONE[0], CREAM, CREAM, STONE[0], (96, 84, 76)])
    band = loft([(ngon(8, r), z) for r, z in ((2.36, 3.2), (2.52, 3.35), (2.5, 3.85), (2.3, 4.0))], [SAND, SAND, SAND, SAND], (False, False))
    ears = [box((sx * 2.25, 0, 4.95), (.55, .8, 1.5), (0, sx * 18, 0), bevel=.2) for sx in (-1, 1)]
    return join(body, band, *ears)


def basin():
    """the kerb of the garden's pool, 26 by 17 outside, laid of single stones; the water (Water, below) lies in it"""
    q, out = np.random.default_rng(2), []
    o = np.array(((-9.5, -8.5), (9.5, -8.5), (13, -5), (13, 5), (9.5, 8.5), (-9.5, 8.5), (-13, 5), (-13, -5)), float)
    i = inset(o, 1.9)
    for k in range(8):
        a, b, c, d = o[k], o[(k + 1) % 8], i[(k + 1) % 8], i[k]
        n = max(1, round(np.linalg.norm(b - a) / 4.6))
        for s in range(n):
            u, w = (s + (.02 if s else .01)) / n, (s + 1 - (.02 if s < n - 1 else .01)) / n
            t = np.array(mix(CREAM, SAND, q.random() * .5)) * q.uniform(.93, 1)
            out.append(slab([np.array((a + (b - a) * u, a + (b - a) * w, d + (c - d) * w, d + (c - d) * u))], -.6, 1.0 + q.uniform(-.07, .07), .2, t, (t * .7, t * .92)))
    return join(*out), inset(o, 1.4)


def shallows(loop, reach, rim=(255, 255, 255), middle=(176, 204, 232)):
    """the colour of still water: light where it is shallow, deeper `reach` studs from its edge"""
    a = np.asarray(loop, float)
    b, d = np.roll(a, -1, 0), np.roll(a, -1, 0) - a

    def at(p):
        p = np.asarray(p, float)[:, None]
        u = np.clip(((p - a) * d).sum(-1) / (d * d).sum(-1), 0, 1)[..., None]
        k = np.clip(np.linalg.norm(p - a - u * d, axis=-1).min(1) / reach, 0, 1)[:, None]
        return np.array(rim, float) * (1 - k) + np.array(middle, float) * k
    return at


def puddle(seed):
    """still water on the ground, about 8 across: a soft outline, the damp earth round it, deeper in the middle"""
    lp = ragged(4, 22, .13, seed, (1.15, .85))
    pool = inset(lp, .42)
    damp = slab([lp, pool[::-1]], -.3, -.05, (.1, 0), (104, 104, 116), ((84, 84, 98), (104, 104, 116)), under=False)
    return join(damp, slab([pool], -.3, 0, .1, shallows(pool, 2.4), ((150, 170, 196), (216, 230, 246)), points=dots([pool], 1.3, seed=seed), under=False))
    return slab([lp], -.3, 0, .16, (250, 252, 255), ((196, 206, 226), (226, 234, 246)), under=False)


# ------------------------------------------------------------------------------------------------ what grows

LEAF = ((52, 96, 66), (150, 206, 96))
GREENS, SUNNY = ((44, 104, 58), (150, 218, 88)), ((84, 148, 62), (198, 240, 118))      # Uncommon's trees: its own greens, a shade livelier


def bush(seed, n=6):
    """a clipped bush gone wild: soft blocks crowded into a cushion, 10 wide"""
    q, h = np.random.default_rng(seed), Heap(LEAF, .22)
    h.add((0, 0, 2.2), (6.4, 5.6, 5.2), tuple(q.uniform(-6, 6, 3)))
    for i in range(n):
        a = i * 2 * math.pi / n + q.uniform(-.3, .3)
        s = q.uniform(2.5, 3.9)
        h.add((3.5 * math.cos(a), 3.1 * math.sin(a), q.uniform(1.0, 1.9)), (s * 1.1, s, s), tuple(q.uniform(-14, 14, 3)))
    for i in range(3):
        a, s = i * 2.1 + q.uniform(-.4, .4), q.uniform(2.3, 3.1)
        h.add((1.9 * math.cos(a), 1.7 * math.sin(a), 4.6 + q.uniform(-.3, .5)), (s, s, s * .9), tuple(q.uniform(-16, 16, 3)))
    return h.mesh()


def crown(h, q, c, r, n, light=.3):
    """a tree's leaves: soft blocks crowded round the middle c, r = half its width and height; every now and then one in the sun"""
    c = np.array(c, float)
    tone = lambda: SUNNY if q.random() < light else None
    h.add(tuple(c), (1.5 * r[0], 1.45 * r[0], 1.4 * r[1]), tuple(q.uniform(-7, 7, 3)))
    for i in range(n):
        a, s = (i + q.uniform(-.25, .25)) * 2 * math.pi / n, r[0] * q.uniform(.66, .92)
        h.add(tuple(c + (.74 * r[0] * math.cos(a), .74 * r[0] * math.sin(a), r[1] * q.uniform(-.45, .12))), (s * 1.1, s, s * .84), tuple(q.uniform(-13, 13, 3)), tone())
    for i in range(1 + n // 6):
        a, s = i * 2.6 + q.uniform(-.4, .4), r[0] * q.uniform(.68, .86)
        h.add(tuple(c + (.36 * r[0] * math.cos(a), .36 * r[0] * math.sin(a), .66 * r[1])), (s, s, s * .72), tuple(q.uniform(-12, 12, 3)), tone())


def tree(near):
    """Uncommon's tree, 63 tall: a bent trunk on root toes, five crowns that grow into each other. near = for the places right before the lens:
    bark ribs, moss on one side, shelf mushrooms and ivy"""
    q = np.random.default_rng(8)
    way = [np.array(p, float) for p in ((0, 0, -1), (1.6, -.6, 12), (3, -1, 24), (.4, -.2, 34), (-3, 1, 46))]
    fat = (9.0, 7.4, 6.4, 5.2, 4.0)
    w = Heap(((104, 72, 58), (172, 124, 90)), .16)

    def limb(a, b, r0, r1, turn, tone=None):
        d = b - a
        L = np.linalg.norm(d)
        rot = (math.degrees(math.atan2(-d[1], d[2])), math.degrees(math.asin(d[0] / L)), 0)
        w.add(tuple((a + b) / 2), (r0, r0 * .94, L + r0 * .3), rot, tone, taper=(r1 / r0, r1 / r0), bevel=.2 * r0)
        return rot
    for i, (a, b) in enumerate(zip(way, way[1:])):
        limb(a, b, fat[i], fat[i + 1] * 1.04, 0)
    for i in range(5 if near else 4):                                    # root toes
        a = (i + q.uniform(-.2, .2)) * 2 * math.pi / (5 if near else 4)
        w.add((4.7 * math.cos(a), 4.7 * math.sin(a), .9), (10.5, 3.8, 5.2), (0, 31, math.degrees(a)), taper=(.62, .6), bevel=1)
    for a, b, r in (((2.6, -1, 21), (14, -4, 35), 4.0), ((1, -.6, 27), (-13, 5, 40), 3.6)):
        limb(np.array(a, float), np.array(b, float), r, r * .7, 0)
    if near:
        for i, (a, b) in enumerate(zip(way, way[1:])):                   # ribs of bark, broken into lengths
            for k in range(5):
                t, u = (k + .5 * (i % 2) + q.uniform(-.12, .12)) * math.pi / 2.5, q.uniform(.3, .7)
                m, r = a + (b - a) * u, (fat[i] + (fat[i + 1] - fat[i]) * u) * .5
                w.add((m[0] + r * math.cos(t), m[1] + r * math.sin(t), m[2]), (1.5, 1.7, q.uniform(6, 9.5)), (0, 0, math.degrees(t)),
                      ((118, 84, 66), (198, 148, 104)) if k % 3 else ((84, 58, 52), (136, 98, 74)), bevel=.45)
    out = [w.mesh()]
    h = Heap(GREENS, .22)
    for i, (c, r) in enumerate((((-3, 1, 52), (14, 11)), ((15, -4, 38), (10, 8)), ((-14, 5, 42), (11, 8.5)), ((4, -12, 44), (9, 7)), ((3, 13, 42), (9, 7)))):
        crown(h, q, c, r, (6 if i == 0 else 4) if near else 3 - (i > 0))
    if near:
        for z, a, k in ((13, -.6, 3.4), (26, 2.6, 3.0), (31, .2, 2.6)):        # ivy
            for j in range(3):
                h.add((3 * math.cos(a + j * .5) + (1.6 if z < 28 else .6), 3 * math.sin(a + j * .5) - .6, z - 1.9 * j), (k * 1.2, k, k * .9), tuple(q.uniform(-20, 20, 3)))
    out.append(h.mesh(one=False))
    if near:
        m = Heap(((78, 122, 58), (150, 196, 86)), .3)                       # moss on the side the sun does not reach
        for i in range(6):
            a, z = 2.2 + q.uniform(-.75, .75), 1.8 + 3.2 * i
            r = 4.2 - z * .06
            m.add((r * math.cos(a) + z * .12, r * math.sin(a) - z * .04, z), (1.7, q.uniform(3, 4.6), q.uniform(3.4, 5)), (0, 0, math.degrees(a)))
        out.append(m.mesh(one=False))
        for z, a, r in ((7, .5, 3), (10, .9, 2.2), (15, 3.6, 2.9), (19, 1.7, 2.1)):      # shelf mushrooms
            c = np.array(((3.9 - z * .05) * math.cos(a) + z * .12, (3.9 - z * .05) * math.sin(a) - z * .04))
            out.append(loft([(ngon(8, r * k) + c, z + d) for k, d in ((.55, 0), (1, .5), (.92, .95), (.5, 1.35))], [(132, 176, 158), (190, 228, 202), (226, 250, 226), (240, 255, 236)]))
    return join(*out)


MOSS = (((58, 92, 52), (118, 158, 78)), ((52, 98, 62), (104, 156, 88)), ((74, 96, 48), (142, 164, 80)))      # foot and head of a cushion


def grown(x, y, w, high, q):
    """what grows on a cushion of moss and round its edge: tufts of grass, and on some a few small flowers (2026-12-29: bare green slabs filled
    the lower half of the picture)"""
    out, turn = [], q.uniform(0, 7)
    for i in range(4 + int(w * 1.6)):
        a = turn + i * 2.39996
        on = i % 3 == 0
        r = w * (q.uniform(.1, .4) if on else q.uniform(.7, .84))
        cx, cy, z = x + r * math.cos(a), y + r * math.sin(a) * .9, high * .8 if on else 0
        for k in range(3):
            b = a + (k - 1) * 1.1 + q.uniform(-.3, .3)
            stalk = []
            blade(stalk, cx + .1 * math.cos(b), cy + .1 * math.sin(b), b, q.uniform(.5, .95) * (.75 + .25 * w), q.uniform(.15, .22), q.uniform(.15, .45), ((132, 178, 84), (104, 158, 78), (160, 184, 96))[(i + k) % 3])
            out += [moved(m, (0, 0, z)) for m in stalk]
    if q.random() < .5:
        petal = ((255, 250, 240), (255, 214, 120), (238, 200, 255))[q.integers(0, 3)]
        for i in range(2 + int(q.random() * 2)):
            a, r = q.uniform(0, 7), w * q.uniform(.15, .5)
            cx, cy, z, k = x + r * math.cos(a), y + r * math.sin(a) * .9, high + q.uniform(.12, .3), q.uniform(.15, .21)
            out.append(loft([(ngon(4, .035) + (cx, cy), high * .7), (ngon(4, .03) + (cx, cy), z)], [(92, 140, 70), (120, 168, 84)], (False, False)))
            star = np.array([(math.cos(t) * k * (1 if j % 2 else .5), math.sin(t) * k * (1 if j % 2 else .5)) for j, t in enumerate(np.arange(10) * math.tau / 10)])
            out.append(loft([(star * .8 + (cx, cy), z - .03), (star + (cx, cy), z + .06)], [np.array(petal) * .82, petal]))
            out.append(loft([(ngon(5, .34 * k) + (cx, cy), z + .05), (ngon(5, .24 * k) + (cx, cy), z + .12)], [(236, 170, 60), (255, 214, 100)], (False, True)))
    return out


def cushion(x, y, w, high, q):
    """moss between the stones: a soft low block with up to two smaller ones grown to it"""
    h = Heap(MOSS[q.integers(0, 3)], .3)
    turn = q.uniform(0, 90)
    h.add((x, y, high * .5 - .3), (1.62 * w, 1.4 * w, high + .6), (0, 0, turn), bevel=min(.46 * high, .3 * w))
    for i in range((w > 1.25) + (w > 1.9)):
        a, k = math.radians(turn + 40 + 180 * i + q.uniform(-30, 30)), q.uniform(.62, .8)
        h.add((x + .66 * w * math.cos(a), y + .6 * w * math.sin(a), high * k * .5 - .3), (1.1 * w, .96 * w, high * k + .6), (0, 0, q.uniform(0, 90)), bevel=min(.42 * high * k, .26 * w))
    return h.mesh()


def toadstool(x, y, high, w, q):
    """a mushroom that glows: what is not lit in the game has its light and shade painted on"""
    lean, a = high * q.uniform(.05, .22), q.uniform(0, 2 * math.pi)
    c = np.array((x + lean * math.cos(a), y + lean * math.sin(a)))
    stem = loft([(ngon(4, .2) + (x, y), 0), (ngon(4, .13) + c, high)], [(104, 112, 100), (178, 186, 168)], (False, False))
    cap = loft([(ngon(6, k * w) + c, high + z * w) for k, z in ((.6, -.08), (1, .1), (.84, .44), (.42, .68))], [(58, 62, 70), (92, 98, 106), (122, 130, 136), (138, 148, 150)])
    spots = []                                                                          # pale spots on it, or from above it is one bare green hexagon
    for i, (r, k, z) in enumerate(((.0, .2, .69), (.62, .15, .56), (.6, .17, .57), (.66, .13, .54), (.58, .15, .575))):
        b = a + i * 1.6 + .4 * i * i
        at = c + r * w * np.array((math.cos(b), math.sin(b)))
        spots.append(loft([(ngon(6, k * w) + at, high + (z - .06) * w), (ngon(6, .8 * k * w) + at, high + (z + .05) * w)], [(200, 206, 206), (255, 255, 255)], (False, True)))
    return join(stem, cap, *spots)


def blade(out, x, y, a, high, wide, lean, tone):
    """one blade of grass: a flat stalk of two bends, thin at the tip"""
    d, s = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
    row = []
    for u, w, c in ((0, 1, .52), (.55, .86, .84), (1, .22, 1.0)):
        m = np.array((x, y)) + d * lean * u * u
        k = wide * w / 2
        row.append((np.array([m - s * k - d * k * .5, m + d * k * .75, m + s * k - d * k * .5]), high * (u - .16 * u * u * abs(lean) / max(high, .1)), np.array(tone, float) * c))
    out.append(loft([(p, z) for p, z, _ in row], [c for *_, c in row], (False, True)))


def tuft(seed, n, spread=1.25, high=(1.5, 3.5)):
    q, out = np.random.default_rng(seed), []
    for i in range(n):
        a, r = i * 2.39996 + q.uniform(-.3, .3), spread * math.sqrt((i + .3) / n)
        k = 1 - .5 * r / max(spread, .1)
        blade(out, r * math.cos(a), r * math.sin(a), a + q.uniform(-.5, .5), (high[0] + (high[1] - high[0]) * k) * q.uniform(.85, 1.1), q.uniform(.34, .48), q.uniform(.7, 1.6) * (1.35 - k), (255, 255, 246) if i % 3 else (226, 240, 222))
    return out


def bloom(seed=5):
    """three daisies on their stalks between a few blades; the petals white, the hearts gold"""
    q = np.random.default_rng(seed)
    out = tuft(seed, 5, 1.3, (1.1, 1.9))
    green = (150, 190, 128)
    for x, y, z, r, tip in ((.5, -.8, 3.9, 1.0, 20), (-1.3, -.1, 3.0, .86, -16), (.7, 1.2, 3.3, .9, 8)):
        blade(out, x * .5, y * .5, math.atan2(y, x), z, .3, math.hypot(x, y) * .5, green)
        parts = []
        for i in range(6):
            a = i * math.pi / 3
            petal = np.array(((.2, -.1), (.86, -.36), (1, .1), (.72, .36))) * r
            parts.append(moved(loft([(petal, -.08), (petal, .1)], [(206, 210, 230), (255, 255, 255)]), (0, 0, .05 * (i % 2)), (0, -12, math.degrees(a))))
        parts.append(loft([(ngon(6, .3 * r), -.08), (ngon(6, .34 * r), .16), (ngon(6, .2 * r), .34)], [(214, 140, 40), (255, 200, 70), (255, 228, 120)]))
        out += [moved(p, (x, y, z), (tip, tip * .6, seed * 20)) for p in parts]
    return out


def plume(L, W, bands):
    """a great white feather that hangs from its root at the origin, face to -y, L long and W wide (the wings of Sacred): fine bands of barbs, each
    slanting down to its edges and a little darker where the next one lies on it, two splits where barbs have parted, a vane cupped to the
    back, a slim gold quill on both faces, a gold tip"""
    rings, tones = [], []
    zs = L * (.02 + .98 * (np.arange(bands + 1) / bands) ** .92)
    half = lambda z: W / 2 * np.clip((z / L - .005) / .06, 0, 1) ** .6 * (.82 + .18 * math.sin(math.pi * np.clip((z / L - .1) / .75, 0, 1))) * (1 - np.clip((z / L - .76) / .24, 0, 1) ** 2.2)     # noqa: E731
    lean, t = .5 * W, .05 * W
    for i in range(bands):
        a, b = zs[i], zs[i + 1]
        tone = np.array((255, 240, 206) if i >= bands * .84 else (252, 252, 255) if i % 2 else (244, 247, 255), float)
        parted = (.8 if i == bands * 4 // 9 else .86 if i == bands * 6 // 9 else 1)
        for z, k, c in ((a, parted, 1.0), (b, 1, .87)):
            w = max(half(min(z, L * .985)) * k, .02 * W)
            r = w * .88                                                                      # one vane narrower, as on a real one
            back = .22 * W * np.array((1, .3, .3, 1, .34, .34)) * (w / (W / 2)) - .1 * W
            x = np.array((-w, -w * .5, r * .5, r, r * .5, -w * .5)) + .1 * W * (z / L) ** 2
            y = back + np.array((0, -t, -t, 0, t, t))
            drop = lean * np.array((1, .42, .42, 1, .42, .42)) * min(1, (L - z) / (.3 * L))
            rings.append((np.c_[x, y], -np.minimum(z + drop, L)))
            tones.append(tone * c)
    vane = loft(rings[::-1], tones[::-1])
    out = [vane]
    for face in (-1, 1):
        s = [(z, max(.027 * W * (1 - .75 * z / L), .007 * W)) for z in np.linspace(-.02, .88, 6) * L]
        out.append(loft([(ngon(4, k, 0) * (1, .8) + (.1 * W * (max(z, 0) / L) ** 2, -.1 * W + .3 * .22 * W * min(1, half(max(z, 1)) / (W / 2)) + face * t * .9), -z) for z, k in s][::-1],
                        [mix((250, 240, 214), (240, 214, 158), 1 - i / 5) for i in range(6)]))
    return join(*out)


def feather():
    """one white feather, 9 studs, its quill along z: a bent vane whose barbs have parted in three places"""
    bend = lambda z: .055 * (z - .6) ** 2 - .3                                                   # noqa: E731
    rings, tones = [], []
    for z, l, r, t in ((-3.3, .16, .16, .9), (-2.9, .8, .5, .92), (-1.5, 1.42, 1.0, .97), (-1.05, 1.5, 1.08, .97), (-1.0, 1.06, 1.1, .94), (.2, 1.52, 1.24, 1), (.75, 1.56, 1.3, 1), (.8, 1.56, .92, .96),
                       (1.7, 1.5, 1.2, 1), (2.05, 1.46, 1.22, 1), (2.1, 1.04, 1.18, .96), (3.2, 1.0, .9, 1), (3.95, .56, .46, 1), (4.4, .1, .1, 1)):
        rings.append((np.array(((-l, .1), (-l * .5, -.13), (r * .5, -.13), (r, .1), (r * .5, .16), (-l * .5, .16))) + (0, bend(z)), z))
        tones.append(np.array((250, 251, 255)) * t)
    zs = (-4.55, -3.4, -2, -.4, 1.2, 2.8, 3.7)
    quill = loft([(ngon(6, .17 - .015 * i) + (0, bend(z) - .1), z) for i, z in enumerate(zs)], [(228, 212, 178)] * 3 + [(248, 238, 214)] * 4)
    return join(loft(rings, tones), quill)


def lawn(part, seed):
    """a quarter of the grass that comes up through the joints of the floor and round its edge, thin in the middle and before the lens:
    the pattern of the floor stays to be seen"""
    q, out = np.random.default_rng(seed), []
    joints = [9.95, 13.5, 19.8, 26.6, 30.2, 31.4]
    for i in range(46):
        r = joints[q.choice(6, p=(.05, .1, .16, .22, .25, .22))] + q.uniform(-.15, .15)
        a = q.uniform(0, 2 * math.pi)
        x, y = r * math.cos(a), r * math.sin(a)
        if y < 0 and abs(x) < 8 and r < 25:
            continue
        for k in range(q.integers(2, 5)):
            b = q.uniform(0, 7)
            blade(out, x + .3 * math.cos(b), y + .3 * math.sin(b), b, q.uniform(.7, 1.5) * (.7 + r / 50), q.uniform(.26, .4), q.uniform(.2, .6), (255, 255, 244) if k % 2 else (222, 238, 216))
    return join(*out)


# ------------------------------------------------------------------------------------------------ drawn on the floor: only its top is ever seen

HOT, EDGE, SHADE = (255, 255, 255), (188, 190, 206), (206, 200, 196)


def drawn(v, f, c):
    """a flat picture that looks up"""
    v, f = np.asarray(v, float), np.asarray(f, int)
    a, b, d = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    s = (b[:, 0] - a[:, 0]) * (d[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (d[:, 0] - a[:, 0])
    f, s = f[np.abs(s) > 1e-4], s[np.abs(s) > 1e-4]
    f[s < 0] = f[s < 0][:, ::-1]
    return np.c_[v, np.zeros(len(v))], f, np.asarray(c, float), np.tile((0.0, 0.0, 1.0), (len(v), 1))


def strips(rows, tones):
    """flat strips side by side: rows = lines with the same number of corners, tones = a colour a line"""
    m = len(rows[0])
    f = [t for i in range(len(rows) - 1) for j in range(i * m, i * m + m - 1) for t in ((j, j + 1, j + 1 + m), (j, j + 1 + m, j + m))]
    return drawn(np.concatenate(rows), f, np.repeat(np.array(tones, float), m, 0))


def polar(r, a):
    """r studs out at the game's angle a (its Z runs to the lens, our y away from it)"""
    return np.stack(np.broadcast_arrays(r * np.cos(a), -r * np.sin(a)), -1).astype(float)


def arc(r0, r1, a0, a1, n, tones):
    a = np.linspace(a0, a1, n + 1)
    return strips([polar(r, a) for r in ((r0, r1) if len(tones) == 2 else (r0, (r0 + r1) / 2, r1))], tones)


def net():
    """the net of light that moving water throws on the stones, in four parts: the seams of a field of round cells, wide where three meet"""
    q, s, out = np.random.default_rng(3), 4.1, [[], [], [], []]
    pts = np.array([((i + q.uniform(.12, .88)) * s, (j + q.uniform(.12, .88)) * s) for i in range(-8, 8) for j in range(-8, 8)])
    group = rough(8, 6)
    wave = lambda p: p + .45 * np.sin(np.c_[p[:, 1] * .9, p[:, 0] * .8 + 1])                 # noqa: E731
    for p in pts:
        if not 3 < math.hypot(*p) < 27 - 4 * q.random():
            continue
        lp = p + np.array([(-9, -9), (9, -9), (9, 9), (-9, 9)], float)
        for o in pts[np.hypot(*(pts - p).T) < 3.2 * s]:
            if (o != p).any():
                lp = cut_to(lp, *(o - p), float((o - p) @ (p + o) / 2))
        lp = lp[np.linalg.norm(lp - np.roll(lp, 1, 0), axis=1) > .5]
        n, d = len(lp), np.roll(lp, -1, 0) - lp
        side = np.c_[-d[:, 1], d[:, 0]] / np.linalg.norm(d, axis=1, keepdims=True)
        corner = lp + (p - lp) / np.linalg.norm(p - lp, axis=1, keepdims=True) * q.uniform(.62, .86)
        mid = lp + d / 2 + side * q.uniform(.1, .2, (n, 1))
        f = [t for i in range(n) for j in [(i + 1) % n] for t in ((i, j, 2 * n + i), (i, 2 * n + i, n + i), (j, n + j, 2 * n + i))]
        out[int(group(p[None])[0] * 7.99) % 4].append(drawn(wave(np.r_[lp, corner, mid]), f, np.r_[np.tile(HOT, (n, 1)), np.tile(EDGE, (2 * n, 1))]))
    return [join(*o) for o in out]


def spiral():
    """the cyclone has ground its arms into the rock: six, every other one longer, in four parts on their way out, so light can run along them"""
    out, turn = [[], [], [], []], 1.55
    for j in range(6):
        r0, r1, thin, grow = (3.2, 39, .2, .034) if j % 2 == 0 else (6, 30, .16, .016)
        k0, k1 = (4.6 * math.log(r / 3) for r in (r0, r1))
        stops = [k0, *range(math.ceil(k0 + .05), math.ceil(k1 - .05)), k1]
        for a, b in zip(stops, stops[1:]):
            r = 3 * np.exp(np.linspace(a, b, max(2, round((b - a) * 4) + 1)) / 4.6)
            th = turn * np.log(r / 4) + j * math.tau / 6
            w = (thin + grow * r) * np.clip((r1 - r) / (.16 * r1), 0, 1) ** .6 * np.clip((r - r0) / 1.2, 0, 1) ** .6
            across = (np.c_[-np.sin(th), -np.cos(th)] - turn * np.c_[np.cos(th), -np.sin(th)]) / math.sqrt(1 + turn * turn) * w[:, None]
            m = polar(r, th)
            out[math.floor((a + b) / 2) % 4].append(strips((m - across, m, m + across), (EDGE, HOT, EDGE)))
    return [join(*o) for o in out]


def sun():
    """a sun for the marble: 24 rays, every other one a flame, each cut to a ridge with a light and a shaded side, and three rings; in four
    parts, so a glint can go round it"""
    out = [[], [], [], []]
    for k in range(24):
        flame, tip = k % 2 == 1, 12.4 if k % 2 else 17.6
        r = np.linspace(3.4, tip, 11 if flame else 7)
        w = .1 + .95 * ((tip - r) / (tip - 3.4)) ** .8 * np.clip(r / 7, .42, 1)
        w[-1] = 0
        ray, side = polar(1, k * math.tau / 24), polar(1, k * math.tau / 24 + math.pi / 2)
        m = r[:, None] * ray + (.5 * np.sin(r * .9) * flame)[:, None] * side
        for s in (-1, 1):
            lit_ = .5 - .5 * s * (side @ np.array((.54, .84)))                       # the sun stands in front, on the left
            out[k % 4].append(strips((m, m + s * w[:, None] * side), [mix(SHADE, HOT, lit_)] * 2))
    for r0, r1 in ((2.5, 3.1), (19.6, 20.2), (23, 23.6)):
        for i in range(16):
            out[i % 4].append(arc(r0, r1, i * math.tau / 16, (i + 1) * math.tau / 16, 2 if r0 < 9 else 4, (SHADE, HOT)))
    return [join(*o) for o in out]


def marble():
    """the marble that sun is laid in: a round field, a ring of 24 slabs, one dark, one light, and a dark rim"""
    light, dark, seam, out, step = (252, 248, 240), (204, 194, 192), (168, 158, 162), [], math.tau / 24
    for k in range(24):
        a, b = (k - .5) * step, (k + .5) * step
        c = np.array(light) * (1 if k % 2 else .97)
        out += [arc(2.5, 18.1, a, b, 2, (c, c * .95)), arc(18.1, 18.7, a, b, 2, (seam, seam)), arc(24.2, 25, a, b, 2, (seam, seam))]
        j, c = .09 / 21, np.array(dark if k % 2 == 0 else light, float)
        out += [arc(18.7, 24.2, a + j, b - j, 2, (c * .97, c)), arc(18.7, 24.2, a, a + j, 1, (seam, seam)), arc(18.7, 24.2, b - j, b, 1, (seam, seam))]
    return join(*out)


def ripple():
    return join(arc(10.4, 11.8, 0, math.tau, 48, (EDGE, HOT, EDGE)), arc(8.6, 9.1, 0, math.tau, 40, (EDGE, EDGE)))


def cracks(paths, cold, hot):
    """paths = [(corners, half their width at each)]: the ground split along them, hot in the middle. Where two run over each other they are one"""
    v, e, f = [], [], []
    for p, w in paths:
        p, w, k, m = np.asarray(p, float), np.asarray(w, float)[:, None], len(v), len(p)
        t = np.gradient(p, axis=0)
        n = np.c_[-t[:, 1], t[:, 0]] / np.linalg.norm(t, axis=1, keepdims=True)
        v += [*p, *(p - n * w), *(p + n * w)]
        e += [(k + i, k + i + 1) for i in range(m - 1)]
        f += [q for i in range(k, k + m - 1) for q in ((i, i + 1, i + 1 + m, i + m), (i, i + 2 * m, i + 1 + 2 * m, i + 1))]
    P, _, T, *_ = geometry.delaunay_2d_cdt([Vector(p) for p in v], e, f, 1, 1e-3)
    P, T = np.array([tuple(p) for p in P]), np.array(T)

    def hot_(q):
        h = np.full(len(q), -9.0)
        for p, w in paths:
            p, w = np.asarray(p, float), np.asarray(w, float)
            for a, b, wa, wb in zip(p, p[1:], w, w[1:]):
                u = np.clip((q - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
                h = np.maximum(h, 1 - np.linalg.norm(q - a - u[:, None] * (b - a), axis=1) / np.maximum(wa + (wb - wa) * u, .05))
        return h
    heat, T = hot_(P), T[hot_(P[T].mean(1)) > -.02]                                 # not the ground that they run round
    return drawn(P, T, np.array(cold) + (np.array(hot) - cold) * np.clip(heat, 0, 1)[:, None])


# ------------------------------------------------------------------------------------------------ the distance

ROCK, GRASS = ((92, 84, 116), (176, 166, 176)), ((78, 126, 74), (148, 206, 92))
FALL = ((236, 246, 255), (190, 224, 250))


def isle(seed, W, D, deep, temple=True):
    """an island of the old sky city, its top at 0: grass over rock that tapers into the air, trees, a fall of water over its front edge,
    and a temple, whole or down to its last columns"""
    q = np.random.default_rng(seed)
    h = Heap(ROCK, .1)
    h.add((0, 0, -deep * .2), (W * .84, D * .84, deep * .4), (0, 0, 3), taper=(1.14, 1.14))
    h.add((W * .03, 0, -deep * .52), (W * .5, D * .56, deep * .5), (0, 0, -8), taper=(1.42, 1.36))
    h.add((-W * .03, 0, -deep * .84), (W * .2, D * .26, deep * .46), (0, 0, 14), taper=(2.0, 1.9))
    for i in range(6):
        a = i * 2.39996 + seed
        h.add((W * .34 * math.cos(a), D * .33 * math.sin(a), -deep * q.uniform(.3, .46)), (W * .2, D * .24, deep * q.uniform(.4, .62)), (0, 0, q.uniform(-30, 30)), taper=(1.5, 1.5))
    rock = h.mesh()
    g = Heap(GRASS, .12)
    g.add((0, 0, -2), (W * .92, D * .82, 8), (0, 0, 2), bevel=2)
    for i in range(8):
        a = i * 2 * math.pi / 8 + q.uniform(-.2, .2)
        g.add((W * .36 * math.cos(a), D * .34 * math.sin(a), -2.4 + q.uniform(-1, 1)), (W * .3, D * .32, 9), (0, 0, q.uniform(-25, 25)), bevel=2)
    g.add((W * .26, D * .1, 3), (W * .3, D * .4, 7), (0, 0, 8), bevel=2)
    out = [rock, g.mesh()]
    s = W / 200
    if temple:
        x0, y0 = -W * .08, D * .06
        t = Heap(STONE, .1)
        t.add((x0, y0, 3), (78 * s, 40 * s, 5 * s), bevel=.6 * s)
        t.add((x0, y0, 3 + 3.6 * s), (70 * s, 33 * s, 4 * s), bevel=.6 * s)
        top = 3 + 5.2 * s
        t.add((x0, y0 + 2 * s, top + 13 * s), (50 * s, 15 * s, 27 * s), tone=((128, 120, 138), (176, 168, 172)), bevel=.6 * s)
        for k in range(6):
            for y in (-13.6, 13.6):
                t.add((x0 + (-30 + 12 * k) * s, y0 + y * s, top + 13 * s), (4.6 * s, 4.6 * s, 27 * s), bevel=1.3 * s)
        t.add((x0, y0, top + 29 * s), (72 * s, 35 * s, 6 * s), bevel=.7 * s)
        t.add((x0, y0, top + 37.4 * s), (76 * s, 39 * s, 12 * s), tone=((206, 150, 130), (240, 190, 158)), taper=(1, .04), bevel=.7 * s)
        out.append(t.mesh())
    else:
        t = Heap(STONE, .1)
        t.add((-W * .06, 0, 3), (64 * s, 34 * s, 5 * s), bevel=.6 * s)
        for x, z in ((-28, 34), (-14, 34), (2, 21), (22, 28)):
            t.add((-W * .06 + x * s, -9 * s, 3 + z * s / 2), (5.4 * s, 5.4 * s, z * s), bevel=1.4 * s)
        t.add((-W * .06 - 21 * s, -9 * s, 5 + 35 * s), (24 * s, 7.4 * s, 5.4 * s), bevel=.7 * s)
        out.append(t.mesh())
    for x, y, z, k in ((.34, -.04, 6, 1.0), (.25, .2, 6, 1.25), (-.38, -.12, 1, 1.1), (-.33, .16, 1, .9), (.4, .14, 5, .8)):
        k *= 15 * s
        c = np.array((x * W, y * D, z))
        out.append(box(tuple(c + (0, 0, k * .4)), (k * .26, k * .26, k * 1.1), tone=((92, 66, 58), (128, 92, 70)), bevel=.1))
        f = Heap(((58, 112, 72), (132, 200, 92)), .2)
        f.add(tuple(c + (0, 0, k * 1.3)), (k * 1.25, k * 1.15, k * .95), tuple(q.uniform(-9, 9, 3)))
        f.add(tuple(c + (k * .4, -k * .2, k * 1.0)), (k * .8, k * .8, k * .66), tuple(q.uniform(-9, 9, 3)))
        f.add(tuple(c + (-k * .15, 0, k * 1.85)), (k * .72, k * .7, k * .6), tuple(q.uniform(-9, 9, 3)))
        out.append(f.mesh())
    x, front = W * .17, -D * .44
    w = Heap(FALL, .1)                                                       # the water: down its bed, over the edge, into a cloud of spray
    w.add((x, front * .5, 2.1), (9 * s, abs(front) + 6, 1.2), bevel=.4)
    for dx, b, L in ((0, 9.4, 1.5), (-4.6, 4.2, 1.2), (4.9, 3.6, 1.32)):
        w.add((x + dx * s, front - 3.4 - abs(dx) * .1, 2.6 - deep * L / 2), (b * s, 2.6, deep * L), taper=(1, 1), bevel=.6)
    out.append(w.mesh())
    f = Heap(((214, 228, 252), (255, 255, 255)), .2)
    for i in range(6):
        a, k = i * 2.4, q.uniform(9, 16) * s
        f.add((x + 9 * s * math.cos(a), front - 3 + 5 * s * math.sin(a), 2.6 - deep * 1.45 + q.uniform(-4, 5)), (k * 1.3, k, k * .9), tuple(q.uniform(-14, 14, 3)))
    out.append(f.mesh())
    return join(*out)


def tiers():
    """the first section's own islands, as the player knows them from the flight (CorridorProps.TieredIsle): earth in steps, grass in two
    tiers, one tall tree and a fall of water. 100 wide, its middle where the old one had it"""
    q = np.random.default_rng(5)
    e = Heap(((104, 70, 58), (190, 138, 98)), .12)
    for c, s, r, k in (((0, 0, -11), (80, 60, 20), 4, 1.12), ((5, 1, -27), (52, 42, 19), -9, 1.2), ((-3, 0, -41), (29, 25, 18), 12, 1.35), ((-27, -6, -20), (24, 26, 22), 20, 1.3), ((26, 8, -17), (26, 28, 18), -16, 1.3)):
        e.add(c, s, (0, 0, r), taper=(k, k))
    g = Heap(GRASS, .12)
    g.add((0, 0, -1), (88, 66, 9), (0, 0, 3), bevel=2.4)
    for x, y, w, d, r in ((-34, -16, 28, 30, 18), (30, -18, 34, 28, -12), (33, 17, 30, 30, 24), (-30, 18, 34, 26, -20), (4, -27, 40, 18, 5)):
        g.add((x, y, -1.6 + q.uniform(-.8, .8)), (w, d, 10), (0, 0, r), bevel=2.4)
    g.add((-13, 9, 6), (44, 34, 9), (0, 0, -7), bevel=2.4)
    t = Heap(((92, 62, 52), (150, 104, 74)), .1).add((-14, 9, 20), (8, 8, 24), (0, 0, 10))
    f = Heap(((58, 112, 72), (140, 208, 96)), .16)
    for z, w, h, r in ((33, 40, 17, 8), (46, 29, 15, -14), (57.5, 16, 12, 20)):
        f.add((-14 + q.uniform(-1.5, 1.5), 9 + q.uniform(-1.5, 1.5), z), (w, w * .94, h), (0, 0, r))
    f.add((27, 9, 8), (17, 15, 13), (0, 0, 16)).add((35, 2, 5.6), (11, 11, 9), (0, 0, -12))
    w = Heap(FALL, .1).add((14, -20, 4), (11, 32, 1.6), bevel=.5).add((14, -37.4, -17), (11, 3, 44), taper=(1, 1), bevel=.7).add((8, -37, -13), (5, 2.6, 34), taper=(1, 1), bevel=.7)
    s = Heap(((214, 228, 252), (255, 255, 255)), .2)
    for x, y, z, k in ((14, -37, -40, 15), (5, -35, -37, 11), (22, -36, -36, 11)):
        s.add((x, y, z), (k * 1.3, k, k * .9), tuple(q.uniform(-12, 12, 3)))
    return join(*(m.mesh() for m in (e, g, t, f, w, s)))


# ------------------------------------------------------------------------------------------------ into the packs

# ------------------------------------------------------------------------------------------------ the Legendary's palace: marble and gold

MARBLE, DIM, GOLD = ((206, 196, 196), (252, 247, 240)), ((168, 158, 164), (212, 203, 202)), ((204, 130, 34), (255, 212, 100))


def rings(rows, tone, n=12):
    """a ring that a shaft goes through: rows = (radius, height) from below"""
    return loft([(ngon(n, r), z) for r, z in rows], [tone[0]] + [tone[1]] * (len(rows) - 1))


def shank(z0, z1, r):
    """a fluted shaft between two rings, with corners a little way from both for the shade they throw on it"""
    z = (z0, z0 + 8, z1 - 8, z1)
    return loft([(fluted(r(h), deep=.13), h) for h in z], [MARBLE[1]] * 4, (False, False))


def pillar():
    """261 high: eight flutes, three rings of gold, and golden wings on the capital"""
    out = [shank(a, b, lambda z: 17 - 2.4 * z / 264) for a, b in ((24.1, 113.5), (120.5, 214.7))]
    h = Heap(MARBLE, .5)
    h.add((0, 0, 4.5), (48, 48, 9), tone=DIM, bevel=1.4)
    out += [h.mesh(), rings(((20, 9), (21.6, 11), (21.6, 16), (20, 18)), MARBLE), rings(((18, 18), (19.4, 19.2), (19.4, 22.8), (17.6, 24)), GOLD),
            rings(((15.8, 113.6), (18, 115), (18, 119), (15.8, 120.4)), GOLD), rings(((14.8, 214.8), (17.6, 216.6), (17.6, 223), (13.4, 224.6)), GOLD),
            rings(((13.2, 224), (13.8, 229), (16.4, 239), (21.6, 246.4)), MARBLE)]
    h = Heap(MARBLE, .5)
    h.add((0, 0, 250.5), (54, 54, 9), bevel=1.4)
    h.add((0, 0, 257.6), (47, 47, 6.8), tone=GOLD, bevel=1.2)
    out.append(h.mesh())
    w = Heap(GOLD, .2)
    w.add((0, 0, 0), (1.5, 1.2, 2.6), bevel=.3)
    for sx in (-1, 1):
        wing(w, sx, (sx * .3, 0, .2), ((0, 0), (5.8, 2.6)), ((.22, -66, 3.4), (.6, -46, 4.4), (1, -20, 4.4)), 1.5, .8, 1.9)
    w = w.mesh()
    return join(*out, moved(w, (0, -18.6, 233), (-16, 0, 0), 3.1), moved(w, (0, 18.6, 233), (-16, 0, 180), 3.1))


def step():
    """one step of its stair, 76 wide, 6 high, 20 deep: a runner up the middle between two gold bars, a half sun on its front, gold lips over
    a row of teeth beside it, and at each end three feathers of gold, so that the ends make a railing of wings"""
    h = Heap(MARBLE, .5)
    h.add((0, 1.9, -3), (76, 19.8, 6), bevel=.3)
    h.add((0, .95, -2.7), (24.6, 21.5, 5.7), bevel=.35)
    for sx in (-1, 1):
        h.add((sx * 13.1, -.95, -2.4), (2.2, 19.3, 7), tone=GOLD, bevel=.35)
        h.add((sx * 26.3, -7.2, -.6), (24.8, 5.6, 1.5), tone=GOLD, bevel=.35)
        h.add((sx * 24, 2.6, 0), (14.5, 9.4, .5), tone=DIM, bevel=0)
        h.add((sx * 36, 1, 1), (8, 6.4, 2.6), tone=DIM, bevel=.4)
        for x in range(17, 38, 4):
            h.add((sx * x, -8.2, -2.2), (2, 1.8, 2), tone=GOLD, bevel=0)
    out = [h.mesh()]
    a = np.linspace(math.pi, math.tau, 15)
    r = np.where(np.arange(15) % 2 == 0, 1, .58)
    ray = np.c_[9.4 * r * np.cos(a), 4.5 * r * np.sin(a)]
    for lp, d in ((ray, 1.1), (np.c_[3.6 * np.cos(a[::2]), 2.7 * np.sin(a[::2])], 1.8)):
        out.append(moved(slab([lp], 0, d, .3, GOLD[1], GOLD, under=False), (0, -9.7, -1.1), (90, 0, 0)))
    for sx in (-1, 1):
        for i, (x, high, lean) in enumerate(((33.6, 5.4, 4), (35.9, 8.8, 9), (38, 12, 15))):
            lp = np.array(((-1.1, 0), (1.1, 0), (1.5, .66 * high), (.2, high), (-1.35, .6 * high)))
            m = moved(slab([lp], -1.1, 1.1, .3, GOLD[1], GOLD), (0, 0, 0), (90, 0, 0))
            out.append(moved(m, (sx * x, 1.2 - .5 * i, 1.6), (0, sx * lean, 0)))
    return join(*out)


def temple():
    """what stands at the top of it, 336 wide and 288 high: six columns, a pediment with a winged sun, an open middle"""
    h = Heap(MARBLE, .5)
    h.add((0, 3, 6), (336, 78, 12), tone=DIM, bevel=2.4)
    h.add((0, 3, 18), (312, 66, 13), bevel=2.4)
    for sx in (-1, 1):
        h.add((sx * 107, 36, 99), (106, 12, 154), tone=DIM, bevel=2)
    h.add((0, 3, 186), (324, 66, 25), bevel=2.4)
    h.add((0, 3, 197), (337, 79, 9), tone=GOLD, bevel=2.4)
    for sx in (-1, 1):
        h.add((sx * 81, 3, 243.5), (186, 70, 13), (0, sx * 26.4, 0), tone=GOLD, bevel=2.6)
    out = [h.mesh(), moved(slab([np.array(((-152, 0), (152, 0), (0, 75)))], -30, 16, 0, MARBLE[1], (DIM[1], DIM[1])), (0, 0, 200), (90, 0, 0))]
    for x in (-138, -96, -54, 54, 96, 138):
        for m in (shank(33.6, 158.9, lambda z: 14.2 - z / 90),
                  rings(((15.4, 24), (17.4, 26), (17.4, 31), (14, 33.5)), GOLD, 8), rings(((12.4, 159), (15.4, 162), (18, 170), (18, 175)), GOLD, 8)):
            out.append(moved(m, (x, -6, 0)))
    w = Heap(GOLD, .2)
    for sx in (-1, 1):
        for a, L, z in ((-10, 30, 217), (-3, 42, 226), (5, 47, 235), (15, 36, 244)):
            w.add((sx * (12 + L / 2), -19, z + L / 2 * math.sin(math.radians(a))), (L, 7, 8.4), (0, -sx * a, 0), bevel=1.6)
    w.add((0, -19, 231), (30, 8, 30), (0, 45, 0), bevel=3)
    return join(*out, w.mesh(one=False), moved(slab([ngon(12, 14)], 0, 27, 2, GOLD[1], GOLD, under=False), (0, 0, 231), (90, 0, 0)))


def crust():
    """dry ground broken into slabs with dark seams between them, 33 to 205 studs out, larger the farther (2026-12-29: from above, and from a
    low lens in flight, the bare plain is one blurred smear): (slabs with stones on them, what shines up through the seams)"""
    q, n = np.random.default_rng(17), 520
    cut, room = middle()[1], [((25, 36), 17)]                                          # the pool of the garden stays free
    r = 33 * (205 / 33) ** ((np.arange(n) + .5) / n)
    a = np.arange(n) * 2.39996 + q.uniform(-.05, .05, n)
    p = np.c_[r * np.cos(a), r * np.sin(a)] * q.uniform(.985, 1.015, (n, 1))
    keep = ~inside(p, cut) & np.all([np.hypot(*(p - c).T) > d for c, d in room], axis=0)
    high = swell(p, cut)
    tint, worn = rough(23, 40), rough(29, 8)
    slabs, seams = [], []
    for i in np.flatnonzero(keep & (r < 178)):                                      # the last ones would hang over the island's edge
        s = .2 * r[i]
        lp = p[i] + np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)], float) * 1.3 * s
        d = np.hypot(*(p - p[i]).T)
        for j in np.argsort(d)[1:22]:
            w = p[j] - p[i]
            lp = cut_to(lp, *w, float(w @ (p[i] + p[j]) / 2))
        lp = lp[np.linalg.norm(lp - np.roll(lp, 1, 0), axis=1) > .16 * s]
        if len(lp) < 3:
            continue
        hot = np.clip(worn(lp) * 1.5 - .25, 0, 1)[:, None]
        k = len(lp)
        seams.append((np.c_[lp, np.full(k, high[i] + .1)], np.array([(0, j, j + 1) for j in range(1, k - 1)]), np.array((104, 20, 10)) * (1 - hot) + np.array((255, 138, 44)) * hot, np.tile((0., 0., 1.), (k, 1))))
        if q.random() < .04:
            continue                                                                    # one is gone here and there
        body = inset(lp, .05 * s)
        body = body[np.linalg.norm(body - np.roll(body, 1, 0), axis=1) > .12 * s]
        if len(body) < 3 or signed(body) < .2 * s * s:
            continue
        tone = (np.array((255, 248, 236)) * (1 - tint(p[i:i + 1])[0] * .5) + np.array((226, 214, 214)) * tint(p[i:i + 1])[0] * .5) * q.uniform(.8, 1.0)
        top = high[i] + .3 + .013 * s + q.uniform(0, .3)
        body = slab([body], -.6, top, min(.035 * s + .1, .5), lambda v, tone=tone: np.minimum(tone * (.84 + .3 * worn(v)[:, None]), 255), (tone * .4, tone * .66), under=False)
        slabs.append(body)
        if q.random() < .3:                                                             # loose stones on some
            for _ in range(q.integers(1, 4)):
                at, w = p[i] + q.uniform(-.3, .3, 2) * s, q.uniform(.045, .085) * s
                m = q.integers(5, 7)
                ring = ngon(m, w, q.uniform(0, 1)) * q.uniform(.75, 1, (m, 1))
                slabs.append(loft([(ring + at, top - .1), (ring * .94 + at, top + .55 * w), (ring * .5 + at, top + .95 * w)], [tone * .55, tone * .86, np.minimum(tone * 1.06, 255)], (False, True)))
    return join(*slabs), join(*seams)


def Legendary():
    show("Legendary", "Pillar", pillar(), most=120, floor=None, reach=60)
    s = step()
    show("Legendary", "Step", s, most=45, floor=None, reach=16, others=(moved(s, (0, 19.4, 5.4)), moved(s, (0, -19.4, -5.4))))
    show("Legendary", "Temple", temple(), most=160, floor=None, reach=90)


def Shared():
    show("Shared", "Column", column(), most=60)
    show("Shared", "ColumnBroken", column(broken=80), most=60)
    show("Shared", "Drum", drum(), most=24, lamps=TOP, pivot=None)
    show("Shared", "Crater", crater(), most=6)
    show("Shared", "Gate", gate(), most=9)
    show("Shared", "Statue", statue(), most=9)
    show("Shared", "Urn", urn(), most=6)
    show("Shared", "Wall", wall(), most=9)
    show("Shared", "BlockA", block(1, (11, 5.4, 4.6)), most=8)
    show("Shared", "BlockB", block(4, (7.6, 5.8, 4.2), False), most=8)
    kerb, water = basin()
    show("Shared", "Basin", kerb, most=8)
    show("Shared", "Water", slab([water], -.4, .55, .1, shallows(water, 5), points=dots([water], 2.6, seed=2)), most=60, floor=None)
    show("Shared", "Puddle", puddle(3), most=9, lamps=TOP, floor=None)
    show("Shared", "Bush", bush(4), most=9)
    show("Shared", "Tuft", join(*tuft(2, 11)), most=9, lamps=TOP, reach=5)
    show("Shared", "Bloom", join(*bloom()), most=9, lamps=TOP, reach=5)
    show("Shared", "Feather", feather(), most=9, floor=None, reach=5, pivot=None)


def Floors():
    piece("Floors", "Paving", C.rbx(laid(), 1), pivot=(0, 0, 0))
    for i in range(4):
        show("Floors", "Lawn%d" % (i + 1), lawn(i, 30 + i), most=9, lamps=TOP, reach=4)
