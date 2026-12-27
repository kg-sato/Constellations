"""softkit (owner, 2026-12-23: "The models for the training still arent the best, try and rework them", and of the clouds: "I really liked that look
... is there a way to implement a similar look?"): round-edged toy shapes with a film's light on them. Shapes are put together from solids (rounded
boxes, plates, turned and swept bodies, feathers), what lies inside another solid is thrown away, and a picture is baked over the whole model: its
paint times the light of a soft sun and a wide sky, whose shade is violet on white, brown on gold. So the light is as fine as in a rendered film
and costs no triangles.
    model = Model("GateSize"); model.add(rbox((3, 9, 3), .5), "gold", at=(5, 0, 0)); model.bake(out_png); export([...])
Everything is written in the game's axes, in studs: x right, y up, z toward the player. wind_set.py and hub_portal.py build with it."""
import json
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
B = np.array(((-1, 0, 0), (0, 0, 1), (0, 1, 0)), float)             # the game's axes -> Blender's


def turn(x=0, y=0, z=0):
    """turned about x, then y, then z, in degrees"""
    r = Matrix.Rotation
    return np.array(r(math.radians(z), 3, "Z") @ r(math.radians(y), 3, "Y") @ r(math.radians(x), 3, "X"))


# ------------------------------------------------------------------------------------------------ paint
# foot, head = its colour at the lower and the upper end of each solid; shade = what the light's shade does to it: factors in full dark and in half light

COOL = ((.40, .40, .84), (.74, .77, 1.0))
WARM = ((.60, .27, .16), (.92, .70, .50))
ROSE = ((.46, .08, .26), (.84, .52, .58))
SEA = ((.26, .26, .72), (.66, .72, .98))
LEAF = ((.22, .38, .52), (.68, .84, .74))
EARTH = ((.42, .34, .56), (.80, .76, .86))
PAINT = {
    "cloud": dict(foot=(236, 240, 255), head=(255, 255, 255), shade=COOL),
    "marble": dict(foot=(232, 232, 246), head=(255, 253, 248), shade=COOL, veins=.13),
    "ivory": dict(foot=(246, 238, 226), head=(255, 252, 244), shade=COOL),
    "gold": dict(foot=(240, 156, 18), head=(255, 208, 52), shade=WARM),
    "gold2": dict(foot=(255, 190, 40), head=(255, 232, 112), shade=WARM),
    "amber": dict(foot=(214, 122, 10), head=(240, 160, 26), shade=WARM),
    "red": dict(foot=(206, 24, 34), head=(246, 66, 56), shade=ROSE),
    "blue": dict(foot=(20, 88, 216), head=(58, 142, 252), shade=SEA),
    "sky": dict(foot=(70, 160, 250), head=(128, 206, 255), shade=SEA),
    "violet": dict(foot=(112, 88, 232), head=(164, 138, 255), shade=SEA),
    "steel": dict(foot=(128, 134, 164), head=(206, 212, 230), shade=COOL),
    "navy": dict(foot=(26, 22, 60), head=(46, 40, 96), shade=SEA),
    "storm": dict(foot=(48, 54, 122), head=(98, 108, 190), shade=((.34, .32, .62), (.70, .70, .92))),
    "ink": dict(foot=(24, 14, 60), head=(34, 22, 84), shade=SEA),
    "grass": dict(foot=(86, 158, 40), head=(150, 208, 62), shade=LEAF),
    "leaf": dict(foot=(58, 136, 52), head=(118, 188, 70), shade=LEAF),
    "bloom": dict(foot=(242, 134, 190), head=(255, 196, 226), shade=ROSE),
    "rock": dict(foot=(140, 124, 128), head=(198, 184, 176), shade=EARTH),
    "bark": dict(foot=(112, 72, 56), head=(156, 108, 78), shade=EARTH),
    "water": dict(foot=(120, 206, 255), head=(196, 238, 255), shade=SEA),
    "foam": dict(foot=(226, 244, 255), head=(255, 255, 255), shade=SEA),
    "volt": dict(foot=(255, 176, 20), head=(255, 226, 60), shade=WARM),
    "flame": dict(foot=(255, 214, 70), head=(255, 92, 30), shade=((.86, .62, .5), (.96, .86, .8))),
    "floor": dict(foot=(196, 204, 246), head=(238, 243, 255), shade=COOL),
    "deep": dict(foot=(120, 124, 214), head=(136, 142, 226), shade=COOL),
    "tint": dict(foot=(222, 222, 222), head=(255, 255, 255), shade=COOL, over=0),       # the game gives its colour (MeshPart.Color), the picture lays only the shade over it
    "tintpale": dict(foot=(222, 222, 222), head=(255, 255, 255), shade=COOL, over=.45),                 # and as much white: a wall that stays behind what stands before it
}


# ------------------------------------------------------------------------------------------------ solids

class Solid:
    """verts (n, 3), faces (lists of numbers, counter-clockwise from outside), soft = the angle up to which two faces share their light"""

    def __init__(self, v, f, soft=50.0):
        self.v, self.f, self.soft = np.asarray(v, float), [list(q) for q in f], soft

    def at(self, pos=(0, 0, 0), rot=(0, 0, 0), k=1.0):
        R = rot if isinstance(rot, np.ndarray) else turn(*rot)
        return Solid(self.v * np.asarray(k, float) @ R.T + np.asarray(pos, float), self.f, self.soft)

    def mirror(self):
        return Solid(self.v * (-1, 1, 1), [q[::-1] for q in self.f], self.soft)

    def bent(self, fn):
        """every corner moved by fn(verts) -> verts"""
        return Solid(fn(self.v), self.f, self.soft)

    def merged(self, eps=1e-5):
        _, first, inv = np.unique(np.round(self.v / eps).astype(np.int64), axis=0, return_index=True, return_inverse=True)
        inv = inv.reshape(-1)
        f = []
        for q in self.f:
            r = [int(inv[i]) for i in q]
            r = [i for k, i in enumerate(r) if i != r[k - 1]]
            if len(set(r)) > 2:
                f.append(r)
        return Solid(self.v[first], f, self.soft)


def rbox(size, r=None, half=1, taper=(1, 1)):
    """a box with round edges; r = their radius, half = steps from a side to the middle of an edge, taper = (x, z) of its top against its foot"""
    h = np.array(size, float) / 2
    r = min(.24 * 2 * h.min() if r is None else r, .999 * h.min())
    ts = [math.tan(math.radians(45 * k / half)) for k in range(half + 1)]
    line = [(-1, t) for t in ts[::-1]] + [(1, t) for t in ts]
    m, v, f = len(line), [], []
    for ax in range(3):
        for s in (1, -1):
            a, b = (ax + 1) % 3, (ax + 2) % 3
            base = len(v)
            for su, tu in line:
                for sw, tw in line:
                    d = np.zeros(3)
                    d[ax], d[a], d[b] = s, su * tu, sw * tw
                    c = np.zeros(3)
                    c[ax], c[a], c[b] = s * (h[ax] - r), su * (h[a] - r), sw * (h[b] - r)
                    v.append(c + r * d / np.linalg.norm(d))
            for i in range(m - 1):
                for j in range(m - 1):
                    q = [base + i * m + j, base + (i + 1) * m + j, base + (i + 1) * m + j + 1, base + i * m + j + 1]
                    f.append(q if s > 0 else q[::-1])
    out = Solid(v, f, 80).merged()
    if taper != (1, 1):
        u = (out.v[:, 1] + h[1]) / (2 * h[1])
        out.v[:, 0] *= 1 + (taper[0] - 1) * u
        out.v[:, 2] *= 1 + (taper[1] - 1) * u
    return out


def _area(p):
    return .5 * sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))


def rounded(pts, r, steps=3):
    """an outline with its corners rounded; r = one radius or one for each corner"""
    out, n = [], len(pts)
    for i, p in enumerate(pts):
        k = r[i] if isinstance(r, (list, tuple)) else r
        p, a, b = np.array(p, float), np.array(pts[i - 1], float), np.array(pts[(i + 1) % n], float)
        da, db = a - p, b - p
        la, lb = np.linalg.norm(da), np.linalg.norm(db)
        k = min(k, .48 * la, .48 * lb)
        if k < 1e-6:
            out.append(tuple(p))
            continue
        a, b = p + da / la * k, p + db / lb * k
        for j in range(steps + 1):
            t = j / steps
            out.append(tuple((1 - t) ** 2 * a + 2 * t * (1 - t) * p + t * t * b))
    return out


def plate(pts, deep, r=.2, steps=2, soft=50, puff=0.0):
    """an outline (x, y) as a slab `deep` thick with round edges of radius r; puff = how far its face rises in the middle"""
    p = np.array(pts, float)
    if _area(pts) < 0:
        p = p[::-1]
    k = len(p)
    d = np.roll(p, -1, 0) - p
    L = np.maximum(np.linalg.norm(d, axis=1), 1e-9)
    n = np.stack([-d[:, 1], d[:, 0]], 1) / L[:, None]               # into the shape
    m = np.roll(n, 1, 0)
    into = (n + m) / np.maximum(1 + (n * m).sum(1), .35)[:, None]
    r = min(r, .49 * deep)
    e = np.full(k, float(r))                                        # a short edge or a narrow place gets a smaller one, so that nothing turns round
    for _ in range(60):
        q = p + into * e[:, None]
        left = ((np.roll(q, -1, 0) - q) * d).sum(1) / (L * L)
        i = np.flatnonzero(left < .12)
        if not len(i):
            break
        e[np.unique([i, (i + 1) % k])] *= .85
    rings = []
    for j in range(steps + 1):                                      # from the face to the side
        a = math.pi / 2 * j / steps
        rings.append((p + into * (e * (1 - math.sin(a)))[:, None], deep / 2 - r * (1 - math.cos(a))))
    v, f = [], []
    for q, z in rings + [(q, -z) for q, z in rings[::-1]]:
        v += [(x, y, z) for x, y in q]
    N = 2 * (steps + 1)
    for a in range(N - 1):
        for i in range(k):
            f.append([a * k + i, (a + 1) * k + i, (a + 1) * k + (i + 1) % k, a * k + (i + 1) % k])
    tri = _fill(rings[0][0])
    if puff:                                                        # one ring more, half the way in, raised
        c = p.mean(0)
        base = len(v)
        for s in (1, -1):
            v += [(*(c + (q - c) * .55), s * (deep / 2 + puff)) for q in rings[0][0]]
        for i in range(k):
            f.append([i, (i + 1) % k, base + (i + 1) % k, base + i])
            a, b = (N - 1) * k + i, (N - 1) * k + (i + 1) % k
            f.append([a, base + k + i, base + k + (i + 1) % k, b])
        f += [[base + i for i in t] for t in tri] + [[base + k + i for i in t[::-1]] for t in tri]
    else:
        f += [list(t) for t in tri] + [[(N - 1) * k + i for i in t[::-1]] for t in tri]
    return Solid(v, f, soft)


def _fill(q):
    """an outline in triangles, also a hollow one"""
    from mathutils.geometry import tessellate_polygon
    t = tessellate_polygon([[Vector((x, y, 0)) for x, y in q]])
    out = []
    for a, b, c in t:
        u, w = q[b] - q[a], q[c] - q[a]
        out.append((a, b, c) if u[0] * w[1] - u[1] * w[0] > 0 else (a, c, b))
    return out


def loft(rings, soft=60, caps=(True, True), closed=False):
    """a skin over rings of the same number of points, each counter-clockwise seen from its end"""
    n, v, f = len(rings[0]), [], []
    for r in rings:
        v += [tuple(p) for p in r]
    m = len(rings)
    for a in range(m if closed else m - 1):
        b = (a + 1) % m
        for i in range(n):
            f.append([a * n + i, a * n + (i + 1) % n, b * n + (i + 1) % n, b * n + i])
    if not closed:
        if caps[0]:
            f.append(list(range(n))[::-1])
        if caps[1]:
            f.append([(m - 1) * n + i for i in range(n)])
    return Solid(v, f, soft).merged()


def lathe(prof, n=24, soft=50, spin=0.0):
    """a solid turned round the y axis: prof = [(radius, height)] from its foot to its head; ends at a radius of 0 or gets a flat lid"""
    rings = [[(r * math.sin(t), h, r * math.cos(t)) for t in (math.tau * i / n + math.radians(spin) for i in range(n))] for r, h in prof]
    return loft(rings, soft)


def hoop(loop, n=36, soft=50, spin=0.0, span=360.0):
    """a closed outline loop = [(radius, z)] (counter-clockwise with the radius to the right) turned round the z axis, the whole way or `span` degrees"""
    whole = span >= 360
    rings = []
    for i in range(n if whole else n + 1):
        t = math.radians(spin + span * i / n)
        rings.append([(r * math.sin(t), r * math.cos(t), z) for r, z in loop])
    s = loft(rings, soft, closed=whole)
    return s if _volume(s) > 0 else Solid(s.v, [q[::-1] for q in s.f], soft)


def _volume(s):
    t = 0.0
    for q in s.f:
        a = s.v[q[0]]
        for i in range(1, len(q) - 1):
            t += a @ np.cross(s.v[q[i]], s.v[q[i + 1]])
    return t / 6


def tube(path, r, n=10, squash=1.0, soft=70, up=(0, 0, 1), closed=False, power=2.0):
    """a round body along a path; r = one radius or one a point, squash = its thickness along `up` against its width; power over 2 = squarer"""
    p = np.array(path, float)
    k = len(p)
    r = np.broadcast_to(np.array(r, float), (k,))
    rings = []
    for i in range(k):
        a, b = (p[i - 1], p[(i + 1) % k]) if closed else (p[max(i - 1, 0)], p[min(i + 1, k - 1)])
        t = (b - a) / np.linalg.norm(b - a)
        w = np.array(up, float) - t * (np.array(up, float) @ t)
        w /= np.linalg.norm(w)
        s = np.cross(w, t)
        ring = []
        for j in range(n):
            c, d = math.cos(math.tau * j / n), math.sin(math.tau * j / n)
            q = (abs(c) ** power + abs(d) ** power) ** (-1 / power)
            ring.append(p[i] + r[i] * q * (c * s + d * squash * w))
        rings.append(ring)
    s = loft(rings, soft, closed=closed)
    return s if _volume(s) > 0 else Solid(s.v, [q[::-1] for q in s.f], soft)


def ball(size, n=10, m=6, power=2.0):
    """an egg; power over 2 = squarer"""
    prof = []
    for i in range(m + 1):
        a = -math.pi / 2 + math.pi * i / m
        prof.append((max(math.cos(a), 0), math.sin(a)))
    s = lathe(prof, n, 80)
    if power != 2:
        q = np.abs(s.v) + 1e-9
        s.v = s.v / ((q ** power).sum(1) ** (1 / power))[:, None]
    s.v = s.v * np.array(size, float) / 2
    return s


# ------------------------------------------------------------------------------------------------ wings, the sign of the whole training

def bezier(p, t):
    p = [np.array(q, float) for q in p]
    while len(p) > 1:
        p = [a + (b - a) * t for a, b in zip(p, p[1:])]
    return p[0]


# root, tip, width, how far it is bowed: measured from the wings in concept_gates.png, their height is 1
GREAT = ((.12, .43, .93, .87, .25, .07), (.12, .37, .93, .47, .235, .08), (.11, .29, .80, .18, .22, .08), (.10, .21, .62, -.02, .20, .07), (.08, .14, .43, -.155, .18, .05), (.05, .09, .25, -.21, .16, .03))
MID = ((.10, .42, .62, .64, .21, .05), (.10, .35, .61, .42, .20, .05), (.10, .28, .52, .23, .19, .05), (.09, .20, .40, .08, .18, .04), (.07, .13, .27, -.04, .16, .03))


def blade(rx, ry, tx, ty, w, bow, tip=.6, root=.62, n=5):
    """the outline of a feather from its root to its tip, bowed like a sabre: its end sweeps up"""
    R, T = np.array((rx, ry)), np.array((tx, ty))
    d = T - R
    L = np.linalg.norm(d)
    down = np.array((d[1], -d[0])) / L * np.sign(d[0] or 1)
    C = (R + T) / 2 + down * bow * L
    ts = list(np.linspace(0, tip, 3)) + [tip + (1 - tip) * k for k in np.sin(np.linspace(0, math.pi / 2, n + 1)[1:])]
    a, b = [], []
    for t in ts:
        p = (1 - t) ** 2 * R + 2 * t * (1 - t) * C + t * t * T
        q = 2 * (1 - t) * (C - R) + 2 * t * (T - C)
        q /= np.linalg.norm(q)
        side = np.array((-q[1], q[0]))
        h = w / 2 * (root + (1 - root) * math.sin(min(t / .5, 1) * math.pi / 2)) * math.sqrt(max(1 - max(0, (t - tip) / (1 - tip)) ** 2.3, 0))
        a.append(p + side * h * 1.0)
        b.append(p - side * h)
    return [tuple(q) for q in b[:-1]] + [tuple(T)] + [tuple(q) for q in a[:-1][::-1]]


def _some(rows, n):
    """n feathers out of a row, as evenly spread as they were"""
    if n >= len(rows):
        return rows
    out = []
    for i in range(n):
        u = i * (len(rows) - 1) / (n - 1)
        k = min(int(u), len(rows) - 2)
        out.append(tuple(a + (b - a) * (u - k) for a, b in zip(rows[k], rows[k + 1])))
    return out


def wing(H, great=("cloud",), mid="cloud", arm="cloud", n=(6, 5), deep=.1, wide=1.0, tilt=8, lean=0.0, edge=.028, steps=1, rim=None, rimw=.034, thick=None, fine=5):
    """[(solid, paint)]: a spread wing as on an emblem, H = its height from the shoulder at 0 to its highest tip, spread to +x, the same from the front and
    from behind: great feathers in a fan, each a slab with round edges, turned a little about its length so that they lie on each other like shingles; a
    thicker row of short ones over them, and the arm that runs out into the first feather. great = their paints, in turn; lean = degrees farther out;
    rim = a paint: a thinner wing behind, `rimw` wider all round, so that it stands out before the pale clouds; thick = the three layers in shares of H;
    fine = points round the end of a feather"""
    out = []
    t1, t2, t3 = thick or (deep, deep * 1.75, deep * 2.3)

    def row(rows, thick, paints, turned, more=0.0):
        for i, (rx, ry, tx, ty, w, bow) in enumerate(rows):
            a = math.atan2(ty - ry, tx - rx)
            tx, ty, w = tx + math.cos(a) * more, ty + math.sin(a) * more, w * wide + 2 * more
            o = [(x * H, y * H) for x, y in blade(rx, ry, tx, ty, w, bow, n=fine)]
            c, a = np.array(((rx + tx) / 2 * H, (ry + ty) / 2 * H, 0)), math.degrees(a)
            s = plate(o, thick * H, edge * H, steps)
            s = s.at(-c).at(rot=(0, 0, -a)).at(rot=(turned, 0, 0)).at(rot=(0, 0, a)).at(c)
            out.append((s, paints[i % len(paints)]))
    row(_some(GREAT, n[0]), t1, great, tilt)
    if n[1]:
        row(_some(MID, n[1]), t2, (mid,), tilt)

    def bone(more, thick, paint):
        path = [bezier(((.045, -.10), (-.03, .22), (.02, .56), (.20, .585), (.50, .66)), t) for t in np.linspace(0, 1, 8)]
        w = [.08, .15, .19, .205, .20, .175, .13, .06]
        a, b = [], []
        for i, p in enumerate(path):
            q = path[min(i + 1, 7)] - path[max(i - 1, 0)]
            q = q / np.linalg.norm(q)
            side = np.array((-q[1], q[0])) * (w[i] / 2 * 1.1 + more)
            a.append(tuple((p + side) * H))
            b.append(tuple((p - side) * H))
        out.append((plate(rounded(b + a[::-1], .05 * H, 2), thick * H, edge * 1.5 * H, 2), paint))
    if arm:
        bone(0, t3, arm)
    if rim:
        row(_some(GREAT, n[0]), deep * .52, (rim,), tilt * .4, rimw)
        if arm:
            bone(rimw, deep * .56, rim)
    if lean:
        R = turn(0, 0, -lean)
        out = [(s.at((0, 0, 0), R), p) for s, p in out]
    return out


def prism(w, h, d, cut=.5, r=.14, taper=1.0):
    """a post: w x h x d with its four long edges cut flat, all edges a little round; taper = the size of its top against its foot"""
    a, b = w / 2, d / 2
    o = rounded([(-a + cut, -b), (a - cut, -b), (a, -b + cut), (a, b - cut), (a - cut, b), (-a + cut, b), (-a, b - cut), (-a, -b + cut)], r, 1)
    s = plate(o, h, max(r * 1.6, .2), 1, 40).at(rot=(-90, 0, 0))
    if taper != 1:
        u = (s.v[:, 1] + h / 2) / h
        s.v[:, [0, 2]] *= (1 + (taper - 1) * u)[:, None]
    return s


# ------------------------------------------------------------------------------------------------ a model

def _normals(v, tris, soft):
    """one a corner: the faces round it that are not more than `soft` degrees off, the big ones count most"""
    p = v[tris]
    g = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    a = np.maximum(np.linalg.norm(g, axis=1), 1e-12)
    u = g / a[:, None]
    by = [[] for _ in range(len(v))]
    for t, q in enumerate(tris):
        for i in q:
            by[i].append(t)
    c = math.cos(math.radians(soft))
    out = np.zeros((len(tris), 3, 3))
    for t, q in enumerate(tris):
        for k, i in enumerate(q):
            near = [s for s in by[i] if u[s] @ u[t] > c]
            m = g[near].sum(0)
            d = np.linalg.norm(m)
            out[t, k] = m / d if d > 1e-9 else u[t]
    return out


class Model:
    """solids with their paint, put into parts; bake() gives all of them one picture"""

    def __init__(self, name, loose=False):
        """loose = its parts come apart in a film: what lies inside another part stays"""
        self.name, self.items, self.loose = name, [], loose

    def add(self, solid, paint, at=(0, 0, 0), rot=(0, 0, 0), k=1.0, part="", up=(0, 1, 0), keep=False, tone=None):
        """keep = nothing of it is thrown away, though it lies in another solid; tone = (foot, head) instead of the paint's own"""
        self.items.append(dict(s=solid.at(at, rot, k), paint=paint, part=part, up=np.array(up, float), keep=keep, tone=tone))
        return self

    def group(self, rows, at=(0, 0, 0), rot=(0, 0, 0), k=1.0, part="", mirror=False, up=(0, 1, 0)):
        for s, paint in rows:
            s = s.at(k=k)
            if mirror:
                s = s.mirror()
            self.add(s, paint, at, rot, 1.0, part, up)
        return self

    def tris(self):
        """[(verts, triangles, normals, item)], without what nobody sees"""
        trees = []
        for it in self.items:
            s = it["s"]
            t = [(q[0], q[i], q[i + 1]) for q in s.f for i in range(1, len(q) - 1)] if all(len(q) < 5 for q in s.f) else [r for q in s.f for r in _cap(s.v, q)]
            t = [r for r in t if np.linalg.norm(np.cross(s.v[r[1]] - s.v[r[0]], s.v[r[2]] - s.v[r[0]])) > 1e-9]
            trees.append((s.v, np.array(t), s.v.min(0), s.v.max(0), BVHTree.FromPolygons([tuple(p) for p in s.v], [tuple(map(int, r)) for r in t])))
        out = []
        for i, (v, t, lo, hi, _) in enumerate(trees):
            nor = _normals(v, t, self.items[i]["s"].soft)
            hid = np.zeros(len(t), bool)
            if not self.items[i]["keep"]:
                pts = np.concatenate([v, v[t].mean(1)])
                for j, (_, _, lo2, hi2, tree) in enumerate(trees):
                    if j == i or (lo2 > hi).any() or (hi2 < lo).any() or self.loose and self.items[j]["part"] != self.items[i]["part"]:
                        continue
                    ask = np.flatnonzero(((pts > lo2) & (pts < hi2)).all(1))
                    deep = np.zeros(len(pts), bool)
                    for k in ask:
                        q, n, _, d = tree.find_nearest(Vector(pts[k]))
                        deep[k] = q is not None and (Vector(pts[k]) - q).dot(n) < 0 and d > .004 and _within(tree, pts[k])
                    hid |= deep[t].all(1) & deep[len(v):]
            out.append((v, t[~hid], nor[~hid], self.items[i]))
        return out

    def objects(self, uv=True, margin=.005):
        """one Blender object with all of it: UVs, the paint in vertex colours, its number in `id`; remembers which triangle is whose"""
        V, F, N, C, I, P = [], [], [], [], [], []
        parts, whose = [], []
        names = list(PAINT)
        base = 0
        for v, t, n, it in self.tris():
            if not len(t):
                continue
            u = v @ it["up"] / np.linalg.norm(it["up"])
            u = (u - u.min()) / max(np.ptp(u), 1e-6)
            foot, head = it["tone"] or (PAINT[it["paint"]]["foot"], PAINT[it["paint"]]["head"])
            c = np.array(foot, float) + (np.array(head, float) - np.array(foot, float)) * u[:, None]
            V.append(v @ B.T)
            F.append(t + base)
            N.append(n.reshape(-1, 3) @ B.T)
            C.append(c[t.reshape(-1)] / 255)
            I += [names.index(it["paint"])] * len(t)
            if it["part"] not in parts:
                parts.append(it["part"])
            P += [parts.index(it["part"])] * len(t)
            whose += [it] * len(t)
            base += len(v)
        V, F, N, C = np.concatenate(V), np.concatenate(F), np.concatenate(N), np.concatenate(C)
        me = bpy.data.meshes.new(self.name)
        me.from_pydata([tuple(p) for p in V], [], [tuple(map(int, q)) for q in F])
        me.polygons.foreach_set("use_smooth", [True] * len(F))
        ca = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
        ca.data.foreach_set("color", np.concatenate([C, np.ones((len(C), 1))], 1).ravel())
        ia = me.color_attributes.new("Id", "FLOAT_COLOR", "CORNER")
        i = np.repeat(np.array(I, float), 3) / 64
        ia.data.foreach_set("color", np.stack([i, i, i, np.ones(len(i))], 1).ravel())
        me.normals_split_custom_set([tuple(q) for q in N])
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        self.ob, self.part_of, self.parts, self.item_of = ob, np.array(P), parts, whose
        if uv:
            bpy.ops.object.select_all(action="DESELECT")
            ob.select_set(True)
            bpy.context.view_layer.objects.active = ob
            me.uv_layers.new(name="UV")
            bpy.ops.object.mode_set(mode="EDIT")
            bpy.ops.mesh.select_all(action="SELECT")
            bpy.ops.uv.smart_project(angle_limit=math.radians(58), island_margin=margin, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
            bpy.ops.object.mode_set(mode="OBJECT")
        return ob


def _cap(v, q):
    """a face with many corners in triangles, flat in its own plane"""
    if len(q) == 3:
        return [tuple(q)]
    p = v[q]
    n = np.zeros(3)
    for a, b in zip(p, np.roll(p, -1, 0)):
        n += np.cross(a - p[0], b - p[0])
    if len(q) == 4 or np.linalg.norm(n) < 1e-9:
        return [(q[0], q[i], q[i + 1]) for i in range(1, len(q) - 1)]
    n /= np.linalg.norm(n)
    e = np.eye(3)[np.argmin(np.abs(n))]
    x = np.cross(e, n)
    x /= np.linalg.norm(x)
    y = np.cross(n, x)
    return [tuple(q[i] for i in t) for t in _fill(np.stack([(p - p[0]) @ x, (p - p[0]) @ y], 1))]


def _within(tree, p):
    """is p inside the closed skin? an odd number of walls on the way out"""
    o, d, n = Vector(p), Vector((.3713, .8514, .3707)).normalized(), 0
    for _ in range(64):
        q, _, _, _ = tree.ray_cast(o, d)
        if q is None:
            break
        n += 1
        o = q + d * 1e-4
    return n % 2 == 1


# ------------------------------------------------------------------------------------------------ the light

def scene(samples=160):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    try:
        prefs.compute_device_type = "OPTIX"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type == "OPTIX"
        sc.cycles.device = "GPU"
    except Exception as e:                                          # noqa: BLE001  the processor does it too, only slower
        print("no graphics card for the light:", e)
    sc.cycles.samples, sc.cycles.use_denoising = samples, False
    sc.cycles.diffuse_bounces, sc.cycles.max_bounces = 3, 4
    sc.view_settings.view_transform = "Standard"
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    return sc


SKY, SUN = .52, .56                                                 # how much of the light is the wide sky's, and how much the sun's


def lamps(way=(.32, -1, -.55), soft=34.0, below=.55):
    """a wide white sky, a little darker from below, and a soft sun that shines along `way`; a list of ways = its light in equal shares from each"""
    sc = bpy.context.scene
    nt = sc.world.node_tree
    nt.nodes.clear()
    out, bg = nt.nodes.new("ShaderNodeOutputWorld"), nt.nodes.new("ShaderNodeBackground")
    co, sep, ramp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeMapRange")
    ramp.inputs[1].default_value, ramp.inputs[2].default_value, ramp.inputs[3].default_value, ramp.inputs[4].default_value = -.6, .5, below, 1.0
    nt.links.new(co.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs[2], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = SKY
    nt.links.new(bg.outputs[0], out.inputs[0])
    for o in [o for o in sc.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(o)
    ways = way if isinstance(way, list) else [way]
    for w in ways:
        ld = bpy.data.lights.new("sun", "SUN")
        ld.energy, ld.angle = SUN * math.pi / len(ways) * (1.25 if len(ways) > 1 else 1), math.radians(soft)
        o = bpy.data.objects.new("sun", ld)
        o.rotation_euler = Vector(B @ np.array(w, float)).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(o)


def _material(kind):
    m = bpy.data.materials.new(kind)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    if kind == "white":
        d = nt.nodes.new("ShaderNodeBsdfDiffuse")
        d.inputs[0].default_value = (.8, .8, .8, 1)
        nt.links.new(d.outputs[0], out.inputs[0])
    else:                                                           # Col, Id: what is painted there, without light
        a, e = nt.nodes.new("ShaderNodeVertexColor"), nt.nodes.new("ShaderNodeEmission")
        a.layer_name = kind
        nt.links.new(a.outputs[0], e.inputs[0])
        nt.links.new(e.outputs[0], out.inputs[0])
    img = nt.nodes.new("ShaderNodeTexImage")
    nt.nodes.active = img
    return m, img


def _shoot(ob, kind, size, samples):
    sc = bpy.context.scene
    m, node = _material(kind)
    img = bpy.data.images.new(kind, size, size, float_buffer=True, alpha=True)
    img.generated_color = (0, 0, 0, 0)
    node.image = img
    ob.data.materials.clear()
    ob.data.materials.append(m)
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    sc.cycles.samples = samples
    sc.render.bake.margin, sc.render.bake.margin_type = 0, "EXTEND"
    sc.render.bake.use_clear = False
    bpy.ops.object.bake(type="COMBINED" if kind == "white" else "EMIT")
    p = np.array(img.pixels[:], np.float32).reshape(size, size, 4)
    bpy.data.images.remove(img)
    return p


def spread(p, ok, rounds=400):
    """every texel without a value takes that of its neighbours, ring by ring, so that nothing dark stands beside a seam, however small the picture gets"""
    p, ok = p.copy(), ok.copy()
    step = 0
    while not ok.all() and step < rounds:
        s, w = np.zeros_like(p), np.zeros(ok.shape, np.float32)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            o = np.roll(ok, (dy, dx), (0, 1))
            s += np.roll(p, (dy, dx), (0, 1)) * o[..., None]
            w += o
        new = ~ok & (w > 0)
        p[new] = s[new] / w[new][:, None]
        ok |= new
        step += 1
    p[~ok] = p[ok].mean(0) if ok.any() else 0
    return p


def smooth(p, ok, r=1):
    """the grain of the light taken out, never across the edge of a side"""
    for _ in range(r):
        s, w = p * ok[..., None], ok.astype(np.float32)
        for ax in (0, 1):
            s = s * .5 + (np.roll(s, 1, ax) + np.roll(s, -1, ax)) * .25
            w = w * .5 + (np.roll(w, 1, ax) + np.roll(w, -1, ax)) * .25
        q = s / np.maximum(w, 1e-6)[..., None]
        p = np.where(ok[..., None], q, p)
    return p


def _noise(q, seed=0):
    """soft noise in space, -1..1"""
    r = np.random.default_rng(seed)
    g = r.uniform(-1, 1, (24, 24, 24))
    i = np.floor(q).astype(int)
    u = q - i
    u = u * u * (3 - 2 * u)
    out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (u[..., 0] if a else 1 - u[..., 0]) * (u[..., 1] if b else 1 - u[..., 1]) * (u[..., 2] if c else 1 - u[..., 2])
                out = out + w * g[(i[..., 0] + a) % 24, (i[..., 1] + b) % 24, (i[..., 2] + c) % 24]
    return out


def bake(model, png, size=1024, samples=512, way=(.3, -.85, -.75), below=.6, beside=(), gamma=.85, lift=0.0, vein=.55, faint=1.0, soft=34.0, grain=5, full=.80):
    """the model's picture: paint times light. beside = objects that only throw shade on it, faint = how strong the marble's veins are"""
    ob = model.ob
    lamps(way, soft, below)
    for o in bpy.context.scene.objects:
        o.hide_render = o.type == "MESH" and o is not ob and o not in beside
    paint, ids = _shoot(ob, "Col", size, 1), _shoot(ob, "Id", size, 1)
    ok = paint[..., 3] > .5
    L = _shoot(ob, "white", size, samples)[..., :3].mean(2)
    top = .8 * (SKY + SUN) * full
    sunk = ok & (L < .012 * top)                                    # what lies inside another solid gets no light at all: it takes the light beside it
    for ax, k in ((0, 1), (0, -1), (1, 1), (1, -1)):
        sunk |= np.roll(sunk, k, ax)
    lit = ok & ~sunk
    L = smooth(spread(L[..., None], lit), ok, grain)
    L = np.clip(L[..., 0] / top, 0, 1.08)
    L = np.clip(L + lift * (1 - L), 0, 1.08) ** gamma
    A = spread(paint[..., :3], ok)
    k = np.rint(spread(ids[..., :1], ok)[..., 0] * 64).astype(int)
    names = list(PAINT)
    out = np.zeros_like(A)
    for i in np.unique(k):
        sh = PAINT[names[min(i, len(names) - 1)]]["shade"]
        m = k == i
        l = L[m][:, None]
        dark, half = np.array(sh[0]), np.array(sh[1])
        ramp = np.where(l < .5, dark + (half - dark) * (l / .5), half + (1 - half) * ((l - .5) / .5))
        out[m] = A[m] * np.where(l > 1, 1 + (l - 1) * .6, ramp)
    veins = [i for i, n in enumerate(names) if PAINT[n].get("veins")]
    if np.isin(k, veins).any():
        pos = _where(ob, size)
        q = spread(pos[..., :3], ok) * vein
        w = _noise(q * .9 + 3.7 * _noise(q[..., [1, 2, 0]] * .55, 3)[..., None], 1)
        line = np.clip(1 - np.abs(w) / .055, 0, 1) ** 1.6 * np.clip(.5 + _noise(q * .4, 5), 0, 1)
        m = np.isin(k, veins)
        out[m] *= 1 - (np.array((.30, .26, .12)) * faint * line[m][:, None])
    out, a = np.clip(out, 0, 1), np.ones((size, size, 1))
    for i, n in enumerate(names):
        if "over" in PAINT[n]:
            m, p = k == i, PAINT[n]["over"]
            s = out[m].mean(1, keepdims=True) ** 1.5
            a[m] = 1 - s * (1 - p)
            out[m] = (s * p * np.array((.93, .95, 1)) + (1 - s) * np.array((.06, .05, .26))) / np.maximum(a[m], .01)
    im = bpy.data.images.new("out", size, size, alpha=bool((a < 1).any()))
    im.colorspace_settings.name = "sRGB"
    im.pixels = np.concatenate([out, a], 2).astype(np.float32).ravel()
    os.makedirs(os.path.dirname(png), exist_ok=True)
    im.filepath_raw, im.file_format = png, "PNG"
    im.save()
    print("PICTURE %s %d px, %.0f %% of it used" % (os.path.basename(png), size, 100 * ok.mean()))
    return im


def _where(ob, size):
    """where each texel lies, in studs"""
    me = ob.data
    v = np.array([tuple(q.co) for q in me.vertices])
    a = me.color_attributes.get("Pos") or me.color_attributes.new("Pos", "FLOAT_COLOR", "CORNER")
    idx = np.array([lp.vertex_index for lp in me.loops])
    a.data.foreach_set("color", np.concatenate([v[idx], np.ones((len(idx), 1))], 1).ravel())
    return _shoot(ob, "Pos", size, 1)


# ------------------------------------------------------------------------------------------------ files and pictures

def shown(ob, png, glow=None):
    """the material a preview shows: the picture under the scene's own light"""
    m = bpy.data.materials.new("shown")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(png, check_existing=False)
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .55
    b.inputs["Specular IOR Level"].default_value = .25
    ob.data.materials.clear()
    ob.data.materials.append(m)
    return m


def split(model, name=None, join=lambda part: part):
    """[(part, mesh object)]: the model cut into its parts, each with its share of the one picture; join = what a part is called in the file, those of
    one name become one"""
    out = []
    model.ob.name = model.ob.data.name = "whole"                    # else Blender numbers the parts' names
    called = [join(p) for p in model.parts]
    parts = list(dict.fromkeys(called))
    part_of = np.array([parts.index(p) for p in called])[model.part_of]
    for i, part in enumerate(parts):
        ob = model.ob.copy()
        ob.data = model.ob.data.copy()
        ob.name = ob.data.name = (name or model.name) + part
        bpy.context.scene.collection.objects.link(ob)
        if len(parts) > 1:
            import bmesh
            bm = bmesh.new()
            nor = np.array([tuple(q.vector) for q in ob.data.corner_normals]).reshape(-1, 3, 3)
            bm.from_mesh(ob.data)
            bm.faces.ensure_lookup_table()
            keep = part_of == i
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep[f.index]], context="FACES")
            bm.to_mesh(ob.data)
            bm.free()
            ob.data.normals_split_custom_set([tuple(q) for q in nor[keep].reshape(-1, 3)])
        out.append((part, ob))
    return out


def rbx(v):
    v = np.asarray(v, float)
    return v @ B


def export(path, rows, **extra):
    """rows = [(name, object, {more for the .json})] -> <path>.glb with UVs and normals, <path>.json with sizes, places and triangles in the game's axes"""
    mat = bpy.data.materials.new("plain")
    info = []
    bpy.ops.object.select_all(action="DESELECT")
    for name, ob, more in rows:
        ob.name = ob.data.name = name
        ob.data.materials.clear()
        ob.data.materials.append(mat)
        for a in [a.name for a in ob.data.color_attributes]:
            ob.data.color_attributes.remove(ob.data.color_attributes[a])
        ob.select_set(True)
        assert ob.name == name and ob.data.name == name, ob.name
        v = rbx([tuple(q.co) for q in ob.data.vertices])
        used = np.unique([i for p in ob.data.polygons for i in p.vertices])
        lo, hi = v[used].min(0), v[used].max(0)
        info.append({"name": name, "centre": [round(float(x), 4) for x in (lo + hi) / 2], "size": [round(float(x), 4) for x in hi - lo], "tris": len(ob.data.polygons), **more})
        assert len(ob.data.polygons) <= 20000, name
    bpy.context.view_layer.objects.active = rows[0][1]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=path + ".glb", export_format="GLB", use_selection=True, export_yup=True, export_apply=True, export_normals=True, export_texcoords=True,
                              export_materials="EXPORT", export_image_format="NONE", export_vertex_color="NONE")
    with open(path + ".json", "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"parts": info, **extra}, fh, indent=1)
    print("MODEL", os.path.basename(path), sum(p["tris"] for p in info), "tris,", len(info), "parts")


def studio(sky=(.61, .73, .97), front=1, clear=False, sun=1.5, air=.85):
    """a light like the game's for the previews; front = the side the lens stands on"""
    sc = bpy.context.scene
    nt = sc.world.node_tree
    nt.nodes.clear()
    out, bg = nt.nodes.new("ShaderNodeOutputWorld"), nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value, bg.inputs[1].default_value = (*sky, 1), 1
    path, white, mix = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeBackground"), nt.nodes.new("ShaderNodeMixShader")
    white.inputs[0].default_value, white.inputs[1].default_value = (.93, .96, 1, 1), air
    nt.links.new(path.outputs[0], mix.inputs[0])
    nt.links.new(white.outputs[0], mix.inputs[1])
    nt.links.new(bg.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    for o in [o for o in sc.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(o)
    ld = bpy.data.lights.new("sun", "SUN")
    ld.energy, ld.angle, ld.use_shadow = sun * .42, math.radians(3), False
    o = bpy.data.objects.new("sun", ld)
    o.rotation_euler = Vector(B @ np.array((-.45, -.8, -.55 * front))).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(o)
    sc.render.film_transparent = clear
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces, sc.cycles.diffuse_bounces = 24, False, 0, 0


def shoot(path, eye, at, fov=44, size=(800, 800), ortho=None):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = *size, 100
    cd = bpy.data.cameras.new("cam")
    cd.sensor_fit, cd.angle, cd.clip_end = "VERTICAL", math.radians(fov), 5000
    if ortho:
        cd.type, cd.ortho_scale = "ORTHO", ortho
    cam = bpy.data.objects.new("cam", cd)
    sc.collection.objects.link(cam)
    e, a = Vector(B @ np.array(eye, float)), Vector(B @ np.array(at, float))
    cam.location, cam.rotation_euler = e, (a - e).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    sc.render.image_settings.file_format = "PNG" if path.endswith(".png") else "JPEG"
    sc.render.image_settings.quality = 92
    os.makedirs(os.path.dirname(path), exist_ok=True)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def views(model, png, folder, sides=((0, .05, 1), (.62, .32, .8), (1, .1, .1), (0, .1, -1)), front=1, far=1.42, size=(640, 720), fov=44):
    shown(model.ob, png)
    for o in bpy.context.scene.objects:
        o.hide_render = o.type == "MESH" and o is not model.ob
    studio(front=front)
    v = rbx([tuple(q.co) for q in model.ob.data.vertices])
    c, big = (v.min(0) + v.max(0)) / 2, np.linalg.norm(np.ptp(v, axis=0))
    for i, d in enumerate(sides):
        d = np.array(d, float) / np.linalg.norm(d)
        shoot(os.path.join(folder, f"{model.name}_{i}.jpg"), tuple(c + d * big * far), tuple(c), fov, size)
