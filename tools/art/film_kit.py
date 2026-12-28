"""film_kit (27 December 2026): film sets in the look of the main game: sharp cubes, steps, ledges, studs, the tones of the sections and the
same soft light in the corners. A thin layer over setkit (packs, light, export), filmkit (grids of cubes) and section_walls (the tones). How to turn
an old set with it, step by step: docs/FILM_KIT.md. Roblox axes and studs, y = 0 the ground, everywhere.

    import setkit as T, film_kit as F
    F.section(5, dust="Moon", rim="MoonM")            # the tones of section 5 are F.C["Moon"] ...; old paints of the script take them over
    @T.model
    @F.cubed(2)                                       # an old round-edged model comes out in cubes of 2 studs: same parts, places, sizes, names
    def JetArm(): ...
    @T.model
    def MoonFloor():                                  # a new one out of the shapes below
        m = F.Set("MoonFloor", studs=5)
        g = m.cubes(2.5, (-60, -10, -60), (60, 40, 60))
        F.cliff(g, (0, 0, -40), (80, 30, 20), ("Moon", "MoonM"), cap="MoonL")
        return m
Shapes: land slabs crater cliff wall pillar arch ring ball stairs tree isle blocks; filmkit's own masks (box ell cyl cap poly ...) work on the same grid.
Glass, crystals, gems, lights (Glow...) and block clouds stay as they were: do not put them through cubed()."""
import ast
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import filmkit as K  # noqa: E402
import setkit as T  # noqa: E402

S = T.S
C = {}                                                                   # the tones of the running section: name -> [under, side, front, top]
EXTRA = {}


def _tones(n):
    """the palette of section n's wall, read out of section_walls.py: {name: (r, g, b)}"""
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "section_walls.py"), encoding="utf-8").read()
    body = src[re.search(r"^@wall\(%d," % n, src, re.M).start():]
    a = body.index("Wall({") + 5
    depth = 0
    for i, ch in enumerate(body[a:], a):
        depth += (ch == "{") - (ch == "}")
        if not depth:
            return ast.literal_eval(body[a:i + 1])


def ramp(c):
    """section_walls' four tones of a colour: under, side, front, top"""
    if isinstance(c, list):
        return [tuple(map(float, t)) for t in c]
    r, g, b = (float(v) for v in c)
    clip = lambda t, hi=250: tuple(min(max(v, 12), hi) for v in t)       # noqa: E731
    return [clip(((r - 8) * .85, (g - 4) * .87, (b + 12) * .9)), clip(((r - 8) * .85, (g - 4) * .87, (b + 12) * .9)), clip((r, g, b), 244),
            clip(((r + 10) * 1.08 + 14, (g + 6) * 1.08 + 14, (b - 6) * 1.08 + 14))]


def section(n, **paints):
    """the tones of section n for everything built after it. paints: an old paint of this script = the tone it takes, or (foot, head) tones"""
    C.clear()
    C.update({k: ramp(v) for k, v in _tones(n).items()})
    for old, new in paints.items():
        foot, head = (new, new) if isinstance(new, str) else new
        T.paint(old, C[foot][1], C[head][2])


def tone(name, c):
    """one more tone, for something the section does not have"""
    C[name] = ramp(c)


class _Cubes:
    """a grid as setkit wants it: moved, with its painted mesh called `part`, two directions told apart"""

    def __init__(self, g, part, at):
        self.g, self.part, self.at = g, part, np.array(at, float)

    def quads(self, pal, ao):
        have = {k: C.get(k) or EXTRA[k] for k in self.g.keys if k and k[:4] not in ("Glow", "Tint")}
        return {(k or self.part): [([tuple(np.array(p) + self.at) for p in co], col) for co, col in fs] for k, fs in self.g.quads(have, ao).items()}


class Set(T.Set):
    """a setkit Set whose cubes wear the section's tones. studs = how far apart the classic studs stand on its level tops (two cubes is right), 0 = none"""

    def __init__(self, name, studs=0, **kw):
        super().__init__(name, **{"grow": 1.8, "least": 0, "reach": 24, **kw})
        self.studs = studs

    def cubes(self, cell, lo, hi, part="", at=(0, 0, 0)):
        """a grid of cubes; its keys are names of tones, or Glow... / Tint... for meshes of their own. at moves the whole grid by part of a cube"""
        g = K.Grid(cell, lo, hi)
        g.once = True
        self.grids.append((_Cubes(g, part, at), {}))
        return g

    def built(self):
        out = []
        for name, v, f, c, n in super().built():
            if "_Glow" not in name:                                      # section_walls.washed: slow waves, so that no wide face is one flat colour
                x, y, z = v.T
                c = np.clip(c * (.95 + .05 * np.sin((x + z) / 21 + 1.7 * np.sin(y / 47 + z / 60)) + .05 * np.sin(y / 27 + (x - z) / 71))[:, None], 0, 1)
            row = [name, v, f, c, n]
            if self.studs and "_Glow" not in name and "_Tint" not in name:
                e = v[f]
                area = np.linalg.norm(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]), axis=1)
                wide = np.zeros(len(v))
                np.maximum.at(wide, f.reshape(-1), np.repeat(area, 3))
                row.append(np.where(((n[:, 1] > .9) & (wide > .4 * self.studs ** 2))[:, None], np.c_[v[:, 0], -v[:, 2]] / self.studs / 2, 0.0))
            out.append(row)
        return out


# ------------------------------------------------------------------------------------------------ an old model in cubes

def _inside(v, t, g):
    """the cells of a grid whose middle lies in a closed solid (a side may be open): two of the three axes decide; and the cells its skin runs through"""
    s, lo = g.s, g.i0 * g.s
    votes = np.zeros(g.n, np.int8)
    p = (v[t] - lo) / s - .5
    for ax in range(3):
        a, b = [d for d in range(3) if d != ax]
        step = np.zeros((g.n[a], g.n[b], g.n[ax] + 1), np.int16)
        q = p + np.array((1.3e-4, 1.7e-4, 1.9e-4))
        for tri in q:
            x, y, z = tri[:, a], tri[:, b], tri[:, ax]
            area = (x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0])
            if abs(area) < 1e-9:
                continue
            i, j = np.arange(max(0, math.ceil(x.min())), min(g.n[a] - 1, math.floor(x.max())) + 1), np.arange(max(0, math.ceil(y.min())), min(g.n[b] - 1, math.floor(y.max())) + 1)
            if not len(i) or not len(j):
                continue
            i, j = np.meshgrid(i, j, indexing="ij")
            u = ((x[1] - i) * (y[2] - j) - (x[2] - i) * (y[1] - j)) / area
            w = ((x[2] - i) * (y[0] - j) - (x[0] - i) * (y[2] - j)) / area
            on = (u >= 0) & (w >= 0) & (u + w <= 1)
            k = np.clip(np.ceil(u * z[0] + w * z[1] + (1 - u - w) * z[2]).astype(int), 0, g.n[ax])
            np.add.at(step, (i[on], j[on], k[on]), 1 if area > 0 else -1)
        votes += (np.moveaxis(np.cumsum(step, 2)[..., :-1], 2, ax) != 0).astype(np.int8)
    return votes >= 2


def _skin(v, t, g):
    m = np.zeros(g.n, bool)
    for a, b, c in v[t]:
        n = int(math.ceil(max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b)) / (g.s * .6))) + 1
        i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1), indexing="ij")
        on = i + j <= n
        q = np.floor((a + np.outer(i[on] / n, b - a) + np.outer(j[on] / n, c - a)) / g.s).astype(int) - g.i0
        q = q[((q >= 0) & (q < g.n)).all(1)]
        m[tuple(q.T)] = True
    return m


def cubed(cell, fine=None, keep=(), steps=3, studs=0, **kw):
    """over an old setkit model: its solids come out in cubes `cell` wide. fine = {part: a smaller cell}; keep = paints or parts that stay as they
    are (glass, gems, lights keep without being named: every Glow part). steps = in how many tones a paint goes from its foot to its head.
    What is thinner than a cube becomes one cube thick"""
    def deco(fn):
        def build():
            old = fn()
            m = Set(old.name, studs=studs, loose=old.loose, **{"grow": 1.6, **kw})
            m.grids += old.grids
            parts = {}
            for it in old.items:
                if it["part"].startswith("Glow") or it["paint"] in keep or it["part"] in keep:
                    m.items.append(it)
                else:
                    parts.setdefault(it["part"], []).append(it)
            for part, items in parts.items():
                s = (fine or {}).get(part, cell)
                lo, hi = (f([f(it["s"].v, 0) for it in items], 0) for f in (np.min, np.max))
                g = m.cubes(s, lo - s, hi + s, part if part[:4] != "Tint" else "")
                for it in items:
                    v = it["s"].v
                    t = np.array([(q[0], q[i], q[i + 1]) for q in it["s"].f for i in range(1, len(q) - 1)])
                    on = _inside(v, t, g)
                    if np.ptp(v, 0).min() < 1.5 * s or on.sum() * s ** 3 < .5 * abs(S._volume(it["s"])):
                        on |= _skin(v, t, g)
                    if part[:4] == "Tint":
                        g.put(part, on)
                        continue
                    foot, head = it["tone"] or (S.PAINT[it["paint"]]["foot"], S.PAINT[it["paint"]]["head"])
                    up = it["up"] / np.linalg.norm(it["up"])
                    h = v @ up
                    u = np.clip((g.X * up[0] + g.Y * up[1] + g.Z * up[2] - h.min()) / max(np.ptp(h), 1e-6), 0, .999)
                    for q in range(steps):
                        c = tuple(int(a + (b - a) * (q + .5) / steps) for a, b in zip(foot, head))
                        key = "c%d_%d_%d" % c
                        EXTRA[key] = ramp(c)
                        g.put(key, on & (np.floor(u * steps) == q))
                    assert len(g.keys) < 250, f"{old.name} {part}: too many colours, fewer steps please"
            return m
        build.__name__ = fn.__name__
        return build
    return deco


# ------------------------------------------------------------------------------------------------ shapes on a grid; keys = names of tones

def blocks(g, mask, keys, size=10, seed=0):
    """fills a mask with blocks of two or three tones next to each other, as the walls have them"""
    pick = K.hash3(np.floor(g.X / size).astype(int), np.floor(g.Y / (size * .75)).astype(int), np.floor(g.Z / size).astype(int), seed) * len(keys)
    for i, k in enumerate(keys):
        g.put(k, mask & (np.floor(np.minimum(pick, len(keys) - .01)) == i))


def capped(g, key, only=None):
    """a pale edge on every ledge: the top cube of each column step"""
    g.put(key, g.top(), only)


def land(g, high, key):
    """ground: high = the height of every column in studs, key = its tone (both arrays [x, z], or key one name)"""
    on = g.Y < np.asarray(high)[:, None, :]
    if isinstance(key, str):
        return g.put(key, on)
    for k in np.unique(key):
        g.put(str(k), on & (key == k)[:, None, :])


def slabs(x, z, wide, deep, seed=0):
    """ground out of long blocks as the sections have them: rows of slabs of uneven size. wide, deep = (least, most) studs along x and z.
    Returns two arrays over the columns: two dice 0..1 per slab [x, z, 2] for its height and its tone, and which cells lie at a slab's own edge"""
    r = np.random.default_rng(seed)
    cut_ = lambda lo, hi, s: np.cumsum(np.r_[lo, r.uniform(*s, int((hi - lo) / s[0]) + 2)])      # noqa: E731
    row = np.digitize(z, cut_(z.min() - 1, z.max(), deep))
    col = np.zeros(x.shape, int)
    for i in np.unique(row):
        col = np.where(row == i, np.digitize(x, cut_(x.min() - r.uniform(1, wide[0]), x.max(), wide)), col)
    dice = r.uniform(size=(row.max() + 1, col.max() + 1, 2))[row, col]
    edge = np.zeros(x.shape, bool)
    edge[:-1] |= (col[:-1] != col[1:]) | (row[:-1] != row[1:])
    edge[:, :-1] |= (col[:, :-1] != col[:, 1:]) | (row[:, :-1] != row[:, 1:])
    return dice, edge


def crater(high, key, x, z, at, r, deep, tones=("MoonL", "MoonM", "MoonD", "MoonDD"), s=1.25):
    """digs a crater into land's arrays as the crater wall has them: a raised pale rim, a bowl in three steps, a peak in the middle of a big one"""
    q = np.hypot(x - at[0], z - at[1]) / r
    for lo, hi, dy, k in ((.84, 1.12, s * (3 if r > 12 else 2), 0), (.66, .84, -.35 * deep, 1), (.42, .66, -.7 * deep, 2), (0, .42, -deep, 3), (0, .16 if r > 12 else 0, -.45 * deep, 1)):
        on = (q >= lo) & (q < hi)
        high[on], key[on] = s * round(dy / s), tones[k]


def cliff(g, at, size, keys, cap=None, steps=4, seed=0):
    """a mass that climbs away from its front (-z) in broken terraces; at = the middle of its foot"""
    w, h, d = size
    x, y, z = g.X - at[0], g.Y - at[1], g.Z - at[2]
    col = np.floor(x / (w / 7))
    lip = h * (1 - .28 * K.hash3(col.astype(int), 0, 0, seed)) - .25 * h * np.maximum(np.abs(x) / (w / 2) - .55, 0) / .45
    back = np.floor(np.clip(y + 3 * g.s * (K.hash3(col.astype(int), 1, 0, seed) - .5), 0, None) / (h / steps)) * d / steps * .8
    on = (np.abs(x) < w / 2) & (y > 0) & (y < lip) & (z > -d / 2 + back) & (z < d / 2)
    blocks(g, on, keys, max(4 * g.s, w / 9), seed)
    if cap:
        g.put(cap, g.top() & on)


def wall(g, at, size, keys, ledge, dark, bay=15, floor=15, axis=0, windows=True):
    """a layered wall: courses of blocks, a ledge over every floor, a buttress at every bay, arched windows between. axis = along x (0) or z (2)"""
    w, h, d = size
    a, y, b = (g.X - at[0], g.Y - at[1], g.Z - at[2]) if axis == 0 else (g.Z - at[2], g.Y - at[1], g.X - at[0])
    s = g.s
    body = (np.abs(a) < w / 2) & (y > 0) & (y < h) & (np.abs(b) < d / 2 - s)
    u, v = (a + w / 2) % bay - bay / 2, y % floor
    blocks(g, body, keys, bay / 2, int(at[0] + at[2]))
    if windows:
        half = bay * .22
        hole = body & (np.abs(u) < half) & (v > floor * .28) & (v < floor * .6 + np.sqrt(np.maximum(half ** 2 - u ** 2, 0)))
        g.put(dark, hole)
        g.cut(hole & (np.abs(b) > d / 2 - 2.5 * s))
    out = (np.abs(a) < w / 2) & (y > 0) & (y < h) & (np.abs(b) < d / 2)
    g.put(keys[0], out & (np.abs(np.abs(u) - bay / 2) < 1.1 * s))
    g.put(ledge, (np.abs(a) < w / 2) & (y > 0) & (y < h + s) & (np.abs(b) < d / 2 + s) & ((v > floor - s) | (y > h - s) | (y < s)))


def pillar(g, at, r, h, key, ledge, bands=2):
    """a square pillar with cut corners on a plinth, ledges round it, a cap in two steps"""
    x, y, z = np.abs(g.X - at[0]), g.Y - at[1], np.abs(g.Z - at[2])
    s = g.s
    sq = lambda k: (np.maximum(x, z) < k) & (x + z < 1.65 * k)           # noqa: E731
    on = (y > 0) & (y < h)
    g.put(key, on & sq(r))
    for lo, hi, k in [(0, 2 * s, r + 2 * s), (2 * s, 3 * s, r + s), (h - 3 * s, h - s, r + s), (h - s, h, r + 2 * s)] + [(h * (i + 1) / (bands + 1), h * (i + 1) / (bands + 1) + s, r + s) for i in range(bands)]:
        g.put(ledge, on & (y >= lo) & (y < hi) & sq(k))


def arch(g, at, wide, high, thick, deep, keys, axis=0):
    """a round-headed arch out of stairs of cubes: the way through is `wide` and `high`; at = the middle of its foot"""
    a, y, b = (g.X - at[0], g.Y - at[1], g.Z - at[2]) if axis == 0 else (g.Z - at[2], g.Y - at[1], g.X - at[0])
    r = wide / 2
    body = lambda q: (np.abs(a) < q) & (y > 0) & (y < high - r) | (a ** 2 + (y - high + r) ** 2 < q ** 2) & (y >= high - r)    # noqa: E731
    blocks(g, body(r + thick) & ~body(r) & (np.abs(b) < deep / 2), keys, 3 * g.s)


def ring(g, c, r, thick, deep, keys, axis=2, part=16):
    """a ring out of stairs of cubes that looks along an axis; its tones change every 1/part of the way round"""
    p = [g.X - c[0], g.Y - c[1], g.Z - c[2]]
    u, v = [p[i] for i in range(3) if i != axis]
    q = np.hypot(u, v)
    on = (np.abs(q - r) < thick / 2) & (np.abs(p[axis]) < deep / 2)
    turn = np.floor((np.arctan2(v, u) / math.tau + .5) * part).astype(int) % len(keys)
    for i, k in enumerate(keys):
        g.put(k, on & (turn == i))


def ball(g, c, r, keys, seed=0, dome=False):
    """a ball (or a dome over c) out of cubes"""
    x, y, z = g.X - c[0], g.Y - c[1], g.Z - c[2]
    on = x * x + y * y + z * z < r * r
    blocks(g, on & (y > 0) if dome else on, keys, max(4 * g.s, r / 3), seed)


def stairs(g, at, wide, n, key, edge, way=-1):
    """n steps of one cube, two cubes deep, that climb toward -z (way = 1: toward +z)"""
    x, y, z = np.abs(g.X - at[0]), g.Y - at[1], (g.Z - at[2]) * way
    s = g.s
    for i in range(n):
        on = (x < wide / 2) & (y > 0) & (y < (i + 1) * s) & (z > 2 * s * i)
        g.put(key, on & (z < 2 * s * n))
        g.put(edge, on & (y > i * s) & (z < 2 * s * i + s))


def tree(g, at, h, trunk, leaves, seed=0):
    """a tree of the island: a square trunk with roots, three crowns of cubes over each other"""
    x, y, z = g.X - at[0], g.Y - at[1], g.Z - at[2]
    r = max(g.s, h * .055)
    g.put(trunk, (y > 0) & (y < h * .62) & (np.maximum(np.abs(x), np.abs(z)) < r + g.s * (y < 2 * g.s)))
    for i, (dy, k) in enumerate(((.55, .36), (.74, .29), (.9, .19))):
        a = 2.4 * i + seed
        q = ((x - h * .07 * math.cos(a)) ** 2 + (z - h * .07 * math.sin(a)) ** 2) / (h * k) ** 2 + (y - h * dy) ** 2 / (h * k * .62) ** 2
        blocks(g, q < 1, leaves, 3 * g.s, seed + i)


def isle(g, at, r, top, rock, seed=0):
    """an island far off: a flat head of `top` tones, under it steps of rock that grow narrow"""
    x, y, z = g.X - at[0], g.Y - at[1], g.Z - at[2]
    q = np.maximum(np.abs(x), np.abs(z)) * .55 + np.hypot(x, z) * .45 + 1.6 * g.s * (K.hash3(np.floor(g.X / (2 * g.s)).astype(int), 0, np.floor(g.Z / (2 * g.s)).astype(int), seed) - .5)
    down = np.ceil(-y / (r * .16)) * .16
    blocks(g, (y <= 0) & (y > -.95 * r) & (q < r * (1 - down * .72)), rock, r / 3, seed)
    blocks(g, (y > -2 * g.s) & (y < g.s) & (q < r), top, r / 2, seed)
