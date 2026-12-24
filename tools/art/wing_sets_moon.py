"""wing_sets_moon (2026-12-23): the moon of Lunar Crystal's film "The seed" (docs/SET_FILMS.md section 6, src/client/Cine/SetsMoon.luau): a crater of
round-edged slabs with veins of light in its gaps, a rim to walk on, hills, the blue planet of blocks, and the crystals. Every crystal is cut like the wings'
own shards (tools/art/motif_lunar.py): thick, few large facets, each with a light line at its rim and a lighter core, violet blue at the foot, pale ice at the tip.
    "<blender.exe>" -b --factory-startup -t 4 -P tools/art/wing_sets_moon.py -- [only=MoonShard,...] [views]"""
import heapq
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import setkit as T  # noqa: E402

S = T.S
WHITE = np.array((255, 255, 255.0))
T.paint("dust", (128, 130, 196), (186, 188, 236))
T.paint("rim", (104, 104, 172), (196, 196, 240))
T.paint("pale", (170, 172, 224), (232, 234, 255))
T.paint("hole", (40, 36, 96), (62, 58, 136))
T.paint("far", (92, 92, 162), (150, 150, 210))
ICE = ((0, (58, 40, 150)), (.3, (76, 84, 214)), (.62, (120, 176, 248)), (.85, (190, 232, 255)), (1, (236, 251, 255)))


def ice(u):
    """a crystal's colour from its foot (0) to its tip (1)"""
    return np.array([np.interp(u, [q[0] for q in ICE], [q[1][i] for q in ICE]) for i in range(3)])


def mix(a, b, k):
    return np.asarray(a, float) * (1 - k) + np.asarray(b, float) * k


class Cut(T.Set):
    """a Set that also takes flat faces with a colour in every corner"""

    def __init__(self, name, **kw):
        super().__init__(name, **{"grow": 1.0, "least": 0, **kw})
        self.flat = {}

    def face(self, pts, cols, inside, part=""):
        """a convex face; inside = a point of the solid behind it"""
        p, c = np.array(pts, float), np.clip(np.array(cols, float) / 255, 0, 1)
        n = sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1))
        if n @ (p.mean(0) - np.array(inside, float)) < 0:
            p, c, n = p[::-1], c[::-1], -n
        n /= max(np.linalg.norm(n), 1e-9)
        for i in range(1, len(p) - 1):
            self.flat.setdefault(part, []).append((p[[0, i, i + 1]], c[[0, i, i + 1]], np.tile(n, (3, 1))))

    def meshes(self):
        out = super().meshes()
        for part, rows in self.flat.items():
            v, c, n = (np.concatenate([r[i] for r in rows]) for i in range(3))
            f = np.arange(len(v)).reshape(-1, 3)
            old = [m for m in out if m[0] == part]
            if old:
                m = old[0]
                m[1:] = [np.vstack([m[1], v]), np.vstack([m[2], f + len(m[1])]), np.vstack([m[3], c]), np.vstack([m[4], n])]
            else:
                out.append([part, v, f, c, n])
        return out


def facet(m, pts, tone, inside, k=1.0, rim=.22, core=.42, edge=.62, part=""):
    """one cut face: a light line round it, its own colour inside that, light again along its middle: the light sits in the stone"""
    p = np.array(pts, float)
    n, c = len(p), p.mean(0)
    q = np.array([a + (c - a) * min(.45, rim / max(np.linalg.norm(c - a) * .55, 1e-6)) for a in p])
    out, inn = [mix(tone(a), WHITE, edge) * mix(1, k, .4) for a in p], [tone(a) * k for a in q]
    for i in range(n):
        j = (i + 1) % n
        m.face((p[i], p[j], q[j], q[i]), (out[i], out[j], inn[j], inn[i]), inside, part)
    lit = lambda a: mix(tone(a), WHITE, core) * mix(1, k, .5)               # noqa: E731
    if n == 4:                                                               # long: a line of light, not a star
        a, b = (q[0] + q[1]) / 2, (q[2] + q[3]) / 2
        a, b = a + (b - a) * .26, b + (a - b) * .26
        for face, col in (((q[0], q[1], a), (inn[0], inn[1], lit(a))), ((q[1], q[2], b, a), (inn[1], inn[2], lit(b), lit(a))),
                          ((q[2], q[3], b), (inn[2], inn[3], lit(b))), ((q[3], q[0], a, b), (inn[3], inn[0], lit(a), lit(b)))):
            m.face(face, col, inside, part)
    else:
        for i in range(n):
            j = (i + 1) % n
            m.face((q[i], q[j], c), (inn[i], inn[j], lit(c)), inside, part)


def line(m, loop, z, way, w, high, part):
    """a thin raised line of light along a flat closed loop [(x, y)] at the height z; way = the side it looks to, 1 or -1"""
    a, b = grown(loop, w / 2), grown(loop, -w / 2)
    n = len(loop)
    for i in range(n):
        j = (i + 1) % n
        g = [(*WHITE,)] * 4
        lo, hi = z - way * .03, z + way * high
        mid = (*(np.array(loop[i]) + np.array(loop[j])) / 2, z - way * .3)
        m.face(((*a[i], hi), (*a[j], hi), (*b[j], hi), (*b[i], hi)), g, mid, part)
        m.face(((*a[i], lo), (*a[j], lo), (*a[j], hi), (*a[i], hi)), g, mid, part)
        m.face(((*b[i], lo), (*b[j], lo), (*b[j], hi), (*b[i], hi)), g, mid, part)


def grown(poly, r):
    """a convex outline moved out by r on every side (in for r < 0)"""
    p = np.array(poly, float)
    s = 1 if S._area([tuple(q) for q in p]) > 0 else -1
    u = np.roll(p, -1, 0) - p
    u /= np.linalg.norm(u, axis=1)[:, None]
    n = np.stack([u[:, 1], -u[:, 0]], 1) * s
    k = n + np.roll(n, 1, 0)
    k /= np.linalg.norm(k, axis=1)[:, None]
    return p + k * (r / np.maximum((k * n).sum(1), .45))[:, None]


# ------------------------------------------------------------------------------------------------ crystals

SHARD = [(0, 0), (2.95, 3.7), (3.4, 8.7), (.5, 15), (-2.75, 10.5), (-3.15, 4.5)]        # the wings' long shard, its tip up


@T.model
def MoonShard():
    """one scale of the seed, 15 high, the same from both sides; its glowing line is a part of its own"""
    m, e, h = Cut("MoonShard"), .42, 1.55
    o, f = np.array(SHARD), grown(SHARD, -.95)
    tone = lambda a: ice(a[1] / 15)                                          # noqa: E731
    mid = (0, 7.5, 0)
    for z in (1, -1):
        for i in range(6):
            j = (i + 1) % 6
            way = np.array((o[j][1] - o[i][1], o[i][0] - o[j][0]))
            k = .80 + .34 * (way / np.linalg.norm(way) @ np.array((-.5, .86)) * .5 + .5) * (1 if z > 0 else .94)
            q = ((*o[i], z * e), (*o[j], z * e), (*f[j], z * h), (*f[i], z * h))
            m.face(q, [mix(tone(a), WHITE, .30 if r < 2 else .5) * k for r, a in enumerate(q)], mid)
        c = [(-.1, 5.2, z * h), (.25, 9.4, z * h)]                           # the core, a line of light
        g = [(*q, z * h) for q in f]
        lit, own = [mix(tone(a), WHITE, .62) for a in c], [tone(a) * .96 for a in g]
        for idx, use in (((0, 1), (0,)), ((1, 2), (1, 0)), ((2, 3), (1,)), ((3, 4), (1,)), ((4, 5), (0, 1)), ((5, 0), (0,))):
            m.face([g[i] for i in idx] + [c[i] for i in use], [own[i] for i in idx] + [lit[i] for i in use], mid)
        line(m, f, z * h, z, .2, .05, "GlowEdge")
    for i in range(6):
        j = (i + 1) % 6
        q = ((*o[i], -e), (*o[j], -e), (*o[j], e), (*o[i], e))
        m.face(q, [mix(tone(a), WHITE, .18) * .82 for a in q], mid)
    return m


# the closed bud, rows of scales from the foot to the tip: how many, foot (distance from the middle, height), tip, size, turn. SetsMoon.luau has the same
# list: the great one that closes over him is this one, nine times as large
BUD = ((8, (4.6, -2.6), (10.6, 13.0), 1.12, 0), (8, (7.6, 4.0), (4.0, 20.6), 1.12, .5), (5, (4.6, 12.0), (.9, 27.0), 1.03, .2))


@T.model
def MoonBud():
    """the seed he finds, three studs high"""
    m, one = Cut("MoonBud"), MoonShard()
    for n, a, b, size, off in BUD:
        for i in range(n):
            t = math.tau * (i + off) / n
            out = np.array((math.sin(t), 0, math.cos(t)))
            foot, tip = out * a[0] + (0, a[1], 0), out * b[0] + (0, b[1], 0)
            y = (tip - foot) / np.linalg.norm(tip - foot)
            z = out - y * (out @ y)
            z /= np.linalg.norm(z)
            R = np.stack([np.cross(y, z), y, z])                             # its rows: the scale's own axes
            for part, rows in one.flat.items():
                m.flat.setdefault(part, []).extend((((v * size) @ R + foot) * .115, c, q @ R) for v, c, q in rows)
    return m


def spire(m, h, r, seed, at=(0, 0), lean=(0, 0), foot=-3.0, flat=.86):
    """a six-sided crystal that stands in the ground and leans"""
    g = np.random.default_rng(seed)
    a = np.arange(6) * math.tau / 6 + g.uniform(0, 1)
    k = g.uniform(.84, 1.14, 6)
    R = S.turn(lean[0], 0, lean[1])
    put = lambda x, y, z: R @ np.array((x, y, z)) + np.array((at[0], 0, at[1]))  # noqa: E731
    low = [put(math.cos(t) * r * .80 * q, foot, math.sin(t) * r * .80 * q * flat) for t, q in zip(a, k)]
    y = h * (.66 + g.uniform(-.09, .09, 6))
    top = [put(math.cos(t) * r * q, v, math.sin(t) * r * q * flat) for t, q, v in zip(a, k, y)]
    tip = put(g.uniform(-.25, .25) * r, h, g.uniform(-.25, .25) * r)
    axis = tip - put(0, 0, 0)
    tone = lambda p: ice(np.clip((p - put(0, 0, 0)) @ axis / (axis @ axis), 0, 1))  # noqa: E731
    mid = put(0, h * .4, 0)
    for i in range(6):
        j = (i + 1) % 6
        k = (.98, .78, 1.06, .86, 1.0, .8)[i]
        rim = min(.09 * r + .06, .4)
        facet(m, (low[i], low[j], top[j], top[i]), tone, mid, k, rim)
        facet(m, (top[i], top[j], tip), tone, mid, mix(1, k, .5), rim, core=.55, edge=.75)


@T.model
def MoonSpireA():
    m = Cut("MoonSpireA")
    spire(m, 21, 2.9, 3, lean=(0, 4))
    spire(m, 12.5, 2.0, 8, at=(3.5, 1.2), lean=(6, -21))
    spire(m, 8.5, 1.6, 5, at=(-3.0, -1.4), lean=(-14, 24))
    return m


@T.model
def MoonSpireB():
    m = Cut("MoonSpireB")
    spire(m, 13.5, 3.2, 21, lean=(5, -5))
    spire(m, 8.0, 2.2, 22, at=(-3.8, .8), lean=(4, 26))
    spire(m, 6.0, 1.5, 23, at=(2.6, 2.9), lean=(26, -16))
    return m


@T.model
def MoonSpireC():
    m = Cut("MoonSpireC")
    spire(m, 6.6, 1.5, 31, lean=(-4, 8))
    spire(m, 4.4, 1.1, 32, at=(1.9, .5), lean=(8, -24))
    spire(m, 3.4, .9, 33, at=(-1.3, 1.3), lean=(24, 14))
    return m


@T.model
def MoonMirror():
    """a tall cut stone, hollow, with a window of 18 x 26 in its front (-Z): his mirror image hangs in it. Pane = what closes the window, see-through in the film"""
    m = Cut("MoonMirror")
    o = [(x * 3.62, (y - 7.4) * 2.5) for x, y in SHARD]
    f, w = grown(o, -1.25), grown(o, -2.9)
    back = grown(o, -2.6)
    tone = lambda a: ice(np.clip((a[1] + 20) / 40, 0, 1))                    # noqa: E731
    mid = (0, 0, 9.5)
    for i in range(6):
        j = (i + 1) % 6
        k = (.86, .8, .92, 1.08, 1.12, .96)[i]
        z = lambda p, d: (*p, d)                                             # noqa: E731
        q = (z(o[i], -1.2), z(o[j], -1.2), z(f[j], -3.2), z(f[i], -3.2))     # the bevel round its front
        m.face(q, [mix(tone(a), WHITE, .28 if r < 2 else .5) * k for r, a in enumerate(q)], (0, 0, 3))
        q = (z(f[i], -3.2), z(f[j], -3.2), z(w[j], -2.7), z(w[i], -2.7))     # the front of the frame
        m.face(q, [mix(tone(a), WHITE, .34) for a in q], (*((np.array(f[i]) + f[j]) / 2), 3))
        q = (z(w[i], -2.7), z(w[j], -2.7), z(w[j], 8.2), z(w[i], 8.2))       # the hollow's side, seen from inside
        c = np.array((*((np.array(o[i]) + o[j]) / 2), 2.0)) * 1.4
        m.face(q, [mix(tone(a), WHITE, .45) if r < 2 else tone(a) * .7 for r, a in enumerate(q)], c)
        facet(m, (z(o[i], -1.2), z(o[j], -1.2), z(o[j], 7.5), z(o[i], 7.5)), lambda a: tone(a) * .86, (0, 0, 3), k, .5)
        q = (z(o[i], 7.5), z(o[j], 7.5), z(back[j], 10.6), z(back[i], 10.6))
        m.face(q, [mix(tone(a), WHITE, .2) * k for a in q], (0, 0, 3))
        m.face((z(back[i], 10.6), z(back[j], 10.6), (0, 0, 10.6)), (tone(back[i]), tone(back[j]), mix(tone((0, 0)), WHITE, .4)), (0, 0, 3))
        for r0, r1, a0, a1 in ((1, .52, .0, .34), (.52, 0, .34, .62)):       # the hollow's back: light gathers in its middle
            a, b, c2, d = np.array(w[i]) * r0, np.array(w[j]) * r0, np.array(w[j]) * r1, np.array(w[i]) * r1
            q, g = [z(a, 8.2), z(b, 8.2), z(c2, 8.2), z(d, 8.2)], [mix(tone(p) * .74, WHITE, s) for p, s in ((a, a0), (b, a0), (c2, a1), (d, a1))]
            m.face(q if r1 else q[:3], g if r1 else g[:3], (0, 0, 20))
    line(m, f, -3.2, -1, .42, .1, "GlowEdge")
    p = [tuple(q) for q in grown(w, .12)]
    m.add(S.plate(p, .5, .1, 1), "tint", at=(0, 0, -2.2), part="TintPane")
    return m


@T.model
def MoonPane():
    """a cut stone one looks through: thick rim, clear middle (part TintPane, see-through in the film); it rises between the lens and his face"""
    m = Cut("MoonPane")
    o = [(x * 1.5, (y - 7.4) * 1.05) for x, y in SHARD]
    w = grown(o, -1.05)
    tone = lambda a: ice(np.clip((a[1] + 9) / 17, 0, 1))                     # noqa: E731
    for i in range(6):
        j = (i + 1) % 6
        k = (.86, .8, .92, 1.08, 1.12, .96)[i]
        c = (*((np.array(o[i]) + o[j] + w[i] + w[j]) / 4), 0)
        for z in (1, -1):
            q = ((*o[i], z * .35), (*o[j], z * .35), (*((np.array(o[j]) + w[j]) / 2), z * .95), (*((np.array(o[i]) + w[i]) / 2), z * .95))
            m.face(q, [mix(tone(a), WHITE, .25 if r < 2 else .6) * k for r, a in enumerate(q)], c)
            q = (q[3], q[2], (*w[j], z * .3), (*w[i], z * .3))
            m.face(q, [mix(tone(a), WHITE, .6 if r < 2 else .3) for r, a in enumerate(q)], c)
        m.face(((*o[i], -.35), (*o[j], -.35), (*o[j], .35), (*o[i], .35)), [tone(o[i]) * k, tone(o[j]) * k] * 2, c)
        m.face(((*w[i], -.3), (*w[j], -.3), (*w[j], .3), (*w[i], .3)), [mix(tone(w[i]), WHITE, .5)] * 4, c)
    m.add(S.plate([tuple(q) for q in grown(w, .1)], .3, .08, 1), "tint", part="TintPane")
    return m


# ------------------------------------------------------------------------------------------------ ground

def clip(poly, at, n):
    """what of a convex outline lies on the side of the line through `at` that n does not point to"""
    out, d = [], [(q - at) @ n for q in poly]
    for i, q in enumerate(poly):
        j = (i + 1) % len(poly)
        if d[i] <= 0:
            out.append(q)
        if d[i] * d[j] < 0:
            out.append(q + (poly[j] - q) * (d[i] / (d[i] - d[j])))
    return out


def inset(poly, g):
    out = list(poly)
    s = 1 if S._area([tuple(q) for q in poly]) > 0 else -1
    for i, a in enumerate(poly):
        u = poly[(i + 1) % len(poly)] - a
        L = np.linalg.norm(u)
        if L > 1e-6 and len(out) > 2:
            n = np.array((u[1], -u[0])) / L * s
            out = clip(out, a - n * g, n)
    return out


FLOOR, SEED = 119.0, 11
HOLES = ((-47, -39, 13), (50, -52, 16), (-76, 22, 13), (66, 8, 9), (-14, -80, 10), (34, 46, 10), (-34, 44, 8))     # x, z, radius: small craters


def voronoi():
    """the slabs: outlines (x, z) round points that stand the farther apart the farther out they are; none lies in the middle, so gaps run out from the seed"""
    g = np.random.default_rng(SEED)
    pts = [np.array((math.cos(t), math.sin(t))) * 6.6 for t in np.arange(7) * math.tau / 7 + g.uniform(-.13, .13, 7)]
    for _ in range(9000):
        r = FLOOR * math.sqrt(g.uniform(.008, 1))
        p = np.array((math.cos(a := g.uniform(0, math.tau)), math.sin(a))) * r
        if r > 12 and min(np.linalg.norm(p - q) for q in pts) > 7.2 + r * .105:
            pts.append(p)
    ring = [np.array((math.cos(t), math.sin(t))) * FLOOR for t in np.arange(48) * math.tau / 48]
    out = []
    for i, p in enumerate(pts):
        d = [np.linalg.norm(q - p) for q in pts]
        poly = ring
        for j in np.argsort(d)[1:]:
            if d[j] / 2 > max(np.linalg.norm(q - p) for q in poly):
                break
            poly = clip(poly, (p + pts[j]) / 2, pts[j] - p)
        out.append(poly)
    return out


def slab(poly, top, b, low, chamfer):
    """a stone of the floor: a flat top with a soft edge and walls, open below"""
    p = [tuple(q) for q in poly]
    if S._area([(x, -z) for x, z in p]) < 0:
        p = p[::-1]
    if chamfer:
        p = S.rounded(p, chamfer, 1)
    q = [np.array(a) for a in p]
    inner = grown(p, -b)
    rings = [[(x, low, z) for x, z in q], [(x, top - b * .8, z) for x, z in q], [(x, top, z) for x, z in inner]]
    return S.loft(rings, 50, caps=(False, True))


@T.model
def MoonFloor():
    m = T.Set("MoonFloor", grow=1.2, least=0, reach=9)
    g = np.random.default_rng(SEED + 1)
    for poly in voronoi():
        c = np.mean(poly, 0)
        r = np.linalg.norm(c)
        if any(max(math.dist(q, h[:2]) for q in poly) < h[2] * .96 for h in HOLES):
            continue
        q = inset(poly, .55 + r * .0035)
        if len(q) < 3 or abs(S._area([tuple(a) for a in q])) < 4:
            continue
        k = 1 + g.uniform(-.075, .075)
        top = 0 if r < 12 else g.uniform(-.38, .3)
        m.add(slab(q, top, .55, -2.4, 1.3 if r < 40 else 0), "dust", tone=(np.array((92, 92, 160)) * k, np.array((188, 189, 236)) * k))
    m.add(S.lathe([(FLOOR + 6, -5), (FLOOR + 6, -1.5), (0, -1.5)], n=40), "hole", tone=((44, 40, 104), (66, 62, 146)))
    for x, z, r in HOLES:
        m.add(S.lathe([(r, -2), (r, .5), (r * .72, .42), (0, .36)], n=18), "hole", at=(x, 0, z), tone=((30, 26, 78), (56, 52, 128)))
        n = max(9, round(math.tau * r / 3.7))
        for i in range(n):
            a = math.tau * i / n
            s = g.uniform(.86, 1.14, 3)
            m.add(stone((3.6 * s[0], 2.9 * s[1], 2.9 * s[2]), .5), "pale", at=(x + math.cos(a) * (r + .5), .4 + g.uniform(-.2, .25), z + math.sin(a) * (r + .5)), rot=(g.uniform(-5, 5), 90 - math.degrees(a) + g.uniform(-7, 7), 0))
    return m


@T.model
def MoonVeins():
    """light in the gaps between the slabs: from the seed along the shortest ways to the rim; GlowV1 .. GlowV9 = how far from it, so that the film can let it run"""
    m = T.Set("MoonVeins", grow=1, least=0)
    g = np.random.default_rng(SEED + 5)
    way, at = {}, {}

    def key(q):
        k = (round(q[0], 2), round(q[1], 2))
        at[k] = np.array(q)
        return k
    for poly in voronoi():
        for a, b in zip(poly, poly[1:] + poly[:1]):
            if np.linalg.norm(a - b) > .05 and max(np.linalg.norm(a), np.linalg.norm(b)) < FLOOR - 1 and not any(math.dist((a + b) / 2, h[:2]) < h[2] + 2 for h in HOLES):
                a, b = key(a), key(b)
                way.setdefault(a, {}).setdefault(b, math.dist(a, b) * g.uniform(.8, 1.5))
                way.setdefault(b, {})[a] = way[a][b]
    start = min(at, key=lambda k: np.linalg.norm(at[k]))
    far, came, todo = {start: 0.0}, {}, [(0.0, start)]
    while todo:
        d, k = heapq.heappop(todo)
        if d > far[k]:
            continue
        for n, w in way[k].items():
            if d + w < far.get(n, 1e9):
                far[n], came[n] = d + w, k
                heapq.heappush(todo, (d + w, n))
    used = {}
    for i in range(17):
        t = math.tau * (i + g.uniform(-.25, .25)) / 17
        goal = np.array((math.cos(t), math.sin(t))) * (108 if i % 2 else 76)
        k = min(far, key=lambda q: math.dist(at[q], goal))
        n = 0
        while k in came:
            used[(k, came[k])] = max(used.get((k, came[k]), 0), 1)
            k, n = came[k], n + 1
    long = lambda k: sum(math.dist(a, b) for a, b in trail(k))               # noqa: E731

    def trail(k):
        while k in came:
            yield k, came[k]
            k = came[k]
    for a, b in used:
        la, lb = long(a), long(b)
        w = max(1.15 - lb * .006, .5)
        p, q = at[b], at[a]
        d = (q - p) / np.linalg.norm(q - p)
        s = np.array((-d[1], d[0])) * w / 2
        p, q = p - d * w * .2, q + d * w * .2
        body = S.loft([[(*(c + s * u), y) for u, y in ((-1, -1.45), (1, -1.45), (.72, -.12), (-.72, -.12))] for c in (p, q)], 30)
        body = S.Solid(body.v[:, [0, 2, 1]], body.f, 30)
        if S._volume(body) < 0:
            body.f = [f[::-1] for f in body.f]
        m.add(body, "glow", part="GlowV%d" % min(1 + int(((la + lb) / 2) // 13), 9), keep=True)
    return m


# the crest's flat-topped blocks: where he lands and where he stands at the end. Angle from -Z toward +X in degrees, height; the film knows the same numbers
CREST = {-33: 35.5, -22: 37.5, -11: 34.5, 0: 37.0, 11: 35.0, 22: 36.5}


def polar(r, a):
    return r * math.sin(math.radians(a)), -r * math.cos(math.radians(a))


def stone(size, b=.7, chamfer=0.0):
    """a small block with a soft upper edge, open below: 18 triangles"""
    w, h, d = size
    return slab([np.array(q) for q in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))], h / 2, b, -h / 2, chamfer)


@T.model
def MoonRim():
    """the crater's wall: a heap of big soft blocks that climbs to the crest and falls away behind it, open at the back (+Z), where no lens looks"""
    m = T.Set("MoonRim", grow=1.35, least=0, reach=30)
    g = np.random.default_rng(17)

    def block(r, a, top, w, d, tilt=5.0, sink=-5.0):
        x, z = polar(r, a)
        h = top - sink
        k = 1 + g.uniform(-.07, .07)
        side = "WallL" if a < -52 else ("WallR" if a > 52 else ("" if a < 0 else "WallB"))
        b = min(w, h, d) * .15
        m.add(stone((w, h, d), b, b * 1.1) if tilt else S.rbox((w, h, d), b), "rim", at=(x, sink + h / 2, z), rot=(g.uniform(-tilt, tilt) * .4, -a + g.uniform(-tilt, tilt) * 2, g.uniform(-tilt, tilt) * .4),
              part=side, tone=(np.array((88, 88, 158)) * k, np.array((204, 204, 245)) * k))
    for a, y in CREST.items():
        block(150, a, y, 19.5, 21, 0)
        block(150 + g.uniform(-3, 3), a + 5.5, y - g.uniform(6, 10), 14, 20)
    for s in (-1, 1):
        a, i = 33 if s > 0 else 41, 0
        while a < 116:
            w = g.uniform(15, 30)
            a += math.degrees(w / 300)
            block(150 + g.uniform(-4, 5), s * a, 36 + min(i, 4) * 2.2 + g.uniform(-6, 9), w * 1.04, g.uniform(21, 28))
            a += math.degrees(w / 300)
            i += 1
    for r, low, high in ((136, 15, 29), (123, 7, 19), (110, 2.5, 9), (168, 19, 31), (188, 6, 17)):
        a = -112 + g.uniform(0, 5)
        while a < 112:
            w = g.uniform(12, 29)
            t = math.degrees(w / r) / 2
            a += t
            block(r + g.uniform(-4, 4), a, g.uniform(low, high) * (1 + .22 * max(0, abs(a) - 40) / 70), w * 1.05, g.uniform(16, 25))
            a += t
    for _ in range(46):                                                      # rubble at its foot
        a, s = g.uniform(-104, 104), g.uniform(2, 6.5)
        x, z = polar(g.uniform(92, 104), a)
        if any(math.dist((x, z), q[:2]) < q[2] + 5 for q in HOLES):
            continue
        m.add(stone((s, s * .8, s * g.uniform(.8, 1.2)), s * .16, s * .2), "pale", at=(x, s * .34, z), rot=(g.uniform(-6, 6), g.uniform(0, 90), g.uniform(-6, 6)), part="WallL" if a < -52 else ("WallR" if a > 52 else ("" if a < 0 else "WallB")))
    return m


@T.model
def MoonPlain():
    """the ground behind the rim as far as one sees"""
    m = T.Set("MoonPlain", grow=1, least=0, reach=30)
    m.add(S.lathe([(860, -22), (860, -9), (640, -4), (430, -6), (260, -1), (175, -1), (175, -8)], n=56), "far", tone=((112, 112, 184), (164, 164, 222)))
    g = np.random.default_rng(4)
    for _ in range(15):
        a, r, q = g.uniform(-75, 75), g.uniform(250, 720), g.uniform(16, 44)
        x, z = polar(r, a)
        n = max(9, int(math.tau * q / 13))
        for i in range(n):
            t = math.tau * i / n
            m.add(stone((13.4, 11, 10), 1.6), "pale", at=(x + math.cos(t) * q, -2, z + math.sin(t) * q), rot=(0, 90 - math.degrees(t) + g.uniform(-8, 8), 0), tone=((120, 120, 190), (206, 206, 246)))
    return m


def heap(m, rows, seed, paint="rim", tone=None):
    """hills as the painted sky has them: big soft blocks that carry smaller ones"""
    g = np.random.default_rng(seed)
    for x, z, w, h in rows:
        m.add(stone((w, h + 8, w * g.uniform(.82, 1.05)), w * .13, w * .14), paint, at=(x, h / 2 - 4, z), rot=(g.uniform(-4, 4), g.uniform(-24, 24), g.uniform(-4, 4)), tone=tone)
    return m


@T.model
def MoonHillA():
    m = T.Set("MoonHillA", grow=1.3, least=0, reach=30)
    return heap(m, [(0, 0, 44, 58), (-31, 6, 36, 40), (30, 4, 38, 36), (-10, -4, 24, 74), (12, 2, 20, 70), (-52, 10, 26, 20), (52, 9, 28, 19), (-30, 16, 20, 47), (34, 12, 18, 44), (2, 24, 32, 30), (-5, -2, 13, 83), (20, 26, 18, 38), (-70, 12, 14, 9), (70, 12, 14, 9)], 2)


@T.model
def MoonHillB():
    m = T.Set("MoonHillB", grow=1.3, least=0, reach=30)
    return heap(m, [(-14, 0, 40, 38), (22, 2, 46, 30), (-16, 4, 22, 50), (16, 2, 26, 41), (-44, 8, 28, 22), (54, 8, 26, 16), (30, 16, 20, 36), (-2, 20, 26, 26), (-60, 10, 14, 10), (22, 0, 12, 48)], 9)


@T.model
def MoonRock():
    m = T.Set("MoonRock", grow=2, least=0, reach=6)
    return heap(m, [(0, 0, 9, 6.5), (6, 1.5, 6, 3.6), (-5.4, 2, 5, 2.8), (1.6, 5, 5, 2.4), (-1.5, -.5, 5.4, 9.2)], 5, "pale", ((112, 112, 182), (214, 215, 248)))


# ------------------------------------------------------------------------------------------------ the planet

R, ROWS = 240.0, 21


LANDS = ((30, -30, 19, 27), (12, -12, 13, 15), (-20, -46, 17, 13), (-33, 26, 11, 19), (-24, 42, 9, 10), (44, 44, 9, 17), (4, 62, 9, 8))                  # latitude, longitude, half height, half width: degrees
BANDS = ((20, -62, 6, 9, 34, 0), (-6, -20, 78, 8, 27, 1.2), (-44, -52, 12, 5, 30, 2), (50, -14, 40, 4, 25, .5), (-60, 0, 66, 4, 30, 0), (33, 24, 74, 5, 22, 2.4))       # clouds: latitude, from, to, how far they swing, how long the swing, its start


@T.model
def MoonPlanet():
    """the blue world: a ball laid in rows of big round-edged tiles, land higher than the sea, and its clouds as thick tiles that float over it (part Cloud, so
    that they can drift). Only the half that faces +Z exists"""
    m = Cut("MoonPlanet", reach=26)
    g = np.random.default_rng(3)
    sea, deep, land, high, snow = [np.array(c, float) for c in ((86, 184, 255), (30, 104, 238), (84, 206, 166), (158, 232, 158), (246, 250, 255))]
    lean = S.turn(0, 0, 19)
    at = lambda la, lo: lean @ np.array((math.cos(la) * math.sin(lo), math.sin(la), math.cos(la) * math.cos(lo)))  # noqa: E731

    def tile(la0, la1, lo0, lo1, r, thick, gap, b, head, part, foot=None):
        """between two latitudes and two longitudes (radians); gap to its neighbours and soft edge in shares of the ball's radius"""
        c = math.cos((la0 + la1) / 2)
        foot = head * .8 if foot is None else foot
        ring = lambda e, r: [at(la, lo) * r for la, lo in ((la0 + e, lo0 + e / c), (la0 + e, lo1 - e / c), (la1 - e, lo1 - e / c), (la1 - e, lo0 + e / c))]  # noqa: E731
        low, edge, top = ring(gap, r - thick), ring(gap, r - b * R * .7), ring(gap + b, r)
        mid = at((la0 + la1) / 2, (lo0 + lo1) / 2) * (r - thick)
        for a in range(4):
            j = (a + 1) % 4
            m.face((low[a], low[j], edge[j], edge[a]), (foot * .86, foot * .86, foot, foot), mid, part)
            m.face((edge[a], edge[j], top[j], top[a]), (foot, foot, head, head), mid, part)
        m.face(top, (head,) * 4, mid, part)
    step = math.pi / ROWS
    for i in range(ROWS):
        la = -math.pi / 2 + step * i
        c = math.cos(la + step / 2)
        n = max(3, round(math.tau * c / step))
        off = g.uniform(0, math.tau)
        for j in range(n):
            lo0, lo1 = off + math.tau * j / n, off + math.tau * (j + 1) / n
            p = at(la + step / 2, (lo0 + lo1) / 2)
            if p[2] < -.15:
                continue
            lat, lon = math.degrees(la + step / 2), (math.degrees((lo0 + lo1) / 2) + 180) % 360 - 180
            a = max(1 - math.hypot((lat - q[0]) / q[2], (lon - q[1]) / q[3]) for q in LANDS) + g.uniform(-.10, .10)
            k = 1 + g.uniform(-.045, .045)
            if abs(lat) > 72:
                r, head = R + 5, snow
            elif a > 0:
                r, head = R + 5 + 6 * (a > .42), (high if a > .42 else land)
            else:
                r, head = R + g.uniform(-1, 1), mix(deep, sea, np.clip(.5 + a * .5 + g.uniform(-.1, .1), 0, 1))
            tile(la, la + step, lo0, lo1, r, 12, .003, .015, head * k, "")
            for q in BANDS:
                w = 1.25 - abs(lat - q[0] - q[3] * math.sin(lon / q[4] * 1.6 + q[5])) / math.degrees(step) * 1.25
                w *= np.clip((lon - q[1]) / 14 + .7, 0, 1) * np.clip((q[2] - lon) / 14 + .7, 0, 1)
                if w > .5:
                    tile(la - .03 * w, la + step + .03 * w, lo0 - .03 / c, lo1 + .03 / c, R + 21 + 8 * w + g.uniform(-2, 2), 15, .003, .03, np.array((255, 255, 255.0)), "Cloud", np.array((184, 204, 248.0)))
                    break
    ball = S.ball((2 * R - 14,) * 3, 28, 14)
    ball.f = [q for q in ball.f if ball.v[q].mean(0)[2] > -.2 * R]
    m.add(ball, "blue", tone=((22, 70, 178), (34, 100, 216)))
    return m


if __name__ == "__main__":
    T.run("Moon")
