"""beast_facets (2026-12-27): imposing creatures with one closed skin per part, cut in clean planes.
    python tools/art/turn.py tools/art/beast_facets.py [Id ...] [raw] [noviews] [nobuild] [swing] [line=<name>] [test]
Each creature is one file tools/art/beasts/<Id>.py with a function build() -> Beast. Results: assets/models/Beasts/<Id>.glb and .json,
qa/beasts/<Id>.jpg (front, three quarters, side, back). swing = the legs turned by 35 degrees, to look for gaps (qa/beasts/swing_<Id>.jpg).
line = the named creatures at their game sizes beside a 5-stud figure (qa/beasts/line_<name>.jpg). raw = without the light of petlight.

How a part is made: muscles and bones are simple closed shapes with flat sides (loft, hull, blob, horn). skin() melts them into one closed
surface (voxel remesh, a little smoothing) and cuts it down to few triangles, so that the flat sides of the shapes become big facets.
Skin.paint colours it by place and direction, Skin.mark cuts a marking with straight, crisp borders into the surface, Skin.inlay raises
one (an eye, a gem, a glowing sign), Skin.plates breaks the surface into raised plates with gaps. Beast.solid adds horns, claws and teeth.
The game's stud tile lies on every skin through its UVs (STUD studs from knob to knob); hard pieces, eyes and glows stay plain.
Space: Blender, front -Y, up +Z, x > 0 is the creature's L side (Roblox x = -x). Units are free, finish() scales the creature to `size` studs."""
import bmesh
import bpy
import importlib.util
import json
import math
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
from mathutils import Euler, Vector  # noqa: E402

import pet_seats as T  # noqa: E402
import petlight as L  # noqa: E402
import relight as R  # noqa: E402
import studlib as S  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "assets", "models", "Beasts")
QA = os.path.join(ROOT, "qa", "beasts")
A = np.array
SEAT = {"GumdropFrog": (4.1, 1.4), "CapricornSeagoat": (5.1, -.4), "ThunderOwl": (5.65, 0)}       # height and way ahead of the middle, studs in the file, where pet_seats would find a crystal, not a back: the flat top of the frog's and the owl's head, the goat's mane
STUD = .5      # studs from knob to knob in the game, the same on every creature, so that the bricks belong to one world


# ------------------------------------------------------------------------------------------------ closed shapes: (corners, faces)

def closed(v, f):
    """faces turned outward"""
    v = np.asarray(v, float)
    vol = sum(np.dot(v[q[0]], np.cross(v[q[i]], v[q[i + 1]])) for q in f for i in range(1, len(q) - 1))
    return v, [tuple(q) if vol > 0 else tuple(reversed(q)) for q in f]


def hull(pts, both=False):
    """the tightest closed solid round the points; both = the points and their mirror images"""
    pts = [tuple(p) for p in pts] + ([(-p[0], p[1], p[2]) for p in pts] if both else [])
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    got = bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=list({g for g in got["geom_interior"] + got["geom_unused"] if isinstance(g, bmesh.types.BMVert)}), context="VERTS")
    bmesh.ops.dissolve_limit(bm, angle_limit=.01, verts=bm.verts, edges=bm.edges)
    bm.verts.index_update()
    v, f = [tuple(p.co) for p in bm.verts], [[p.index for p in q.verts] for q in bm.faces]
    bm.free()
    return closed(v, f)


def curve(pts, m):
    """m + 1 points on a smooth line through pts (Catmull-Rom)"""
    p = np.asarray(pts, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for t in np.linspace(0, len(p) - 3 - 1e-9, m + 1):
        i, u = int(t), t - int(t)
        a, b, c, d = p[i:i + 4]
        out.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return A(out)


def loft(path, radii, n=8, up=(0, 0, 1), phase=.5, square=1.0):
    """a closed limb along the path. radii per point: r, (side, up) or (side, up, down); 0 = a tip. square < 1 = boxier section"""
    p, up = np.asarray(path, float), np.asarray(up, float)
    v, f, rings = [], [], []
    for i in range(len(p)):
        t = p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]
        s = np.cross(t, up)
        s /= np.linalg.norm(s)
        u = np.cross(s, t)
        u /= np.linalg.norm(u)
        r = radii[i]
        r = (r, r, r) if np.isscalar(r) else (*r, r[-1]) if len(r) == 2 else r
        if max(r) < 1e-6:
            rings.append([len(v)])
            v.append(p[i])
            continue
        rings.append(list(range(len(v), len(v) + n)))
        for k in range(n):
            a = 2 * math.pi * (k + phase) / n
            c, d = (math.copysign(abs(q) ** square, q) for q in (math.cos(a), math.sin(a)))
            v.append(p[i] + s * c * r[0] + u * d * (r[1] if d > 0 else r[2]))
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            q = [a[k % len(a)], a[(k + 1) % len(a)], b[(k + 1) % len(b)], b[k % len(b)]]
            q = [x for i, x in enumerate(q) if x != q[i - 1]]
            if len(q) > 2:
                f.append(q)
    f += [r if i else list(reversed(r)) for i, r in enumerate((rings[0], rings[-1])) if len(r) > 1]
    return closed(v, f)


def horn(path, r, n=5, m=5, up=(0, 0, 1), flat=1.0, full=.7):
    """a curved spike: horns, claws, fangs, spines, locks of a mane. flat = its thickness against its width, full = how late it thins"""
    c = curve(path, m)
    return loft(c, [(r * (1 - (i / m) ** (1 / (1 - full + 1e-9)) if full else 1 - i / m), r * flat * (1 - (i / m) ** (1 / (1 - full + 1e-9)))) if i < m else 0
                    for i in range(m + 1)], n, up, 0)


def gem(at, look, n=4, big=.25, small=.08, thick=.07, roll=0.0):
    """a solid n-pointed star that faces `look`"""
    look = A(look, float) / np.linalg.norm(look)
    r = np.cross(look, (0, 0, 1) if abs(look[2]) < .9 else (0, 1, 0))
    r /= np.linalg.norm(r)
    u = np.cross(r, look)
    v = [A(at) + look * thick, A(at) - look * thick]
    for i in range(2 * n):
        a, q = i * math.pi / n + math.radians(roll), small if i % 2 else big
        v.append(A(at) + r * math.sin(a) * q + u * math.cos(a) * q)
    m = 2 * n
    return closed(v, [(0, 2 + i, 2 + (i + 1) % m) for i in range(m)] + [(1, 2 + (i + 1) % m, 2 + i) for i in range(m)])


def blob(c, r, rot=(0, 0, 0)):
    """a faceted muscle"""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
    v, f = A([tuple(p.co) for p in bm.verts]), [[p.index for p in q.verts] for q in bm.faces]
    bm.free()
    return move((v * A(r), f), c, rot)


def turn(rot):
    return A(Euler([math.radians(a) for a in rot]).to_matrix())


def move(shape, to=(0, 0, 0), rot=(0, 0, 0), about=(0, 0, 0), size=1.0):
    return (shape[0] - A(about)) * size @ turn(rot).T + A(about) + A(to), shape[1]


def flip(shape):
    """the same on the other side"""
    return shape[0] * A((-1, 1, 1)), [tuple(reversed(q)) for q in shape[1]]


def both(*shapes):
    return [q for s in shapes for q in (s, flip(s))]


# ------------------------------------------------------------------------------------------------ colours, sRGB 0 to 255

def mix(a, b, t):
    t = np.clip(np.asarray(t, float), 0, 1)[..., None]
    return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t


def ramp(stops, t):
    """stops: [(place, colour), ...]"""
    return np.stack([np.interp(t, [s[0] for s in stops], [s[1][i] for s in stops]) for i in range(3)], -1)


# ------------------------------------------------------------------------------------------------ where a marking lies: planes (point, outward normal)

def window(at, look, pts, up=(0, 0, 1), deep=1e3, size=1.0, roll=0.0):
    """a convex outline [(right, up), ...] seen along `look` (into the surface), centred on `at`, as far as `deep` behind and before it"""
    look, up, at = A(look, float), A(up, float), A(at, float)
    look = look / np.linalg.norm(look)
    r = np.cross(look, up)
    r /= np.linalg.norm(r)
    u = np.cross(r, look)
    a = math.radians(roll)
    r, u = r * math.cos(a) + u * math.sin(a), u * math.cos(a) - r * math.sin(a)
    q = A(pts, float) * size
    if sum(q[i - 1][0] * q[i][1] - q[i][0] * q[i - 1][1] for i in range(len(q))) < 0:
        q = q[::-1]
    out = [(at + look * deep, look), (at - look * deep, -look)]
    for a, b in zip(q, np.roll(q, -1, 0)):
        d = b - a
        if np.linalg.norm(d) > 1e-9:
            n = r * d[1] - u * d[0]
            out.append((at + r * a[0] + u * a[1], n / np.linalg.norm(n)))
    return out


def stroke(at, look, pts, wide, up=(0, 0, 1), deep=1e3, size=1.0, roll=0.0):
    """a painted line with its own width at each point -> one window per piece"""
    p = A(pts, float)
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    side = np.c_[-d[:, 1], d[:, 0]] * (A(wide, float) / 2)[:, None]
    a, b = p + side, p - side
    return [window(at, look, [a[i], a[i + 1], b[i + 1], b[i]], up, deep, size, roll) for i in range(len(p) - 1)]


def star(at, look, n, big, small, **k):
    """an n-pointed star -> windows (its points and its middle)"""
    p = A([((big if i % 2 == 0 else small) * math.sin(i * math.pi / n), (big if i % 2 == 0 else small) * math.cos(i * math.pi / n)) for i in range(2 * n)])
    return [window(at, look, [(0, 0), p[i - 1], p[i], p[(i + 1) % (2 * n)]], **k) for i in range(0, 2 * n, 2)]


def at(place, windows):
    """windows made round (0, 0, 0), moved to a place"""
    return [[(A(p) + A(place), n) for p, n in w] for w in windows]


def below(z):
    """everything below the height z"""
    return [[(A((0, 0, z), float), A((0, 0, 1.0)))]]


ROUND = dict(sides=False, facing=(0, 0, 0), least=-1)       # for Skin.mark: all round, whatever way the surface faces


def across(planes):
    """the same place on the other side"""
    m = A((-1, 1, 1))
    return [(A(p) * m, A(n) * m) for p, n in planes]


def clip(poly, planes):
    """-> (what lies inside all planes or None, [the pieces outside])"""
    out = []
    for p, n in planes:
        d = (poly - p) @ n
        if d.max() <= 1e-6:
            continue
        if d.min() >= -1e-6:
            return None, out
        a, b = [], []
        for i in range(len(poly)):
            j = (i + 1) % len(poly)
            (a if d[i] <= 0 else b).append(poly[i])
            if d[i] == 0:
                b.append(poly[i])
            if d[i] * d[j] < 0:
                x = poly[i] + (poly[j] - poly[i]) * (d[i] / (d[i] - d[j]))
                a.append(x)
                b.append(x)
        if len(b) > 2:
            out.append(A(b))
        if len(a) < 3:
            return None, out
        poly = A(a)
    return poly, out


def normal(q):
    n = sum(np.cross(q[i] - q[0], q[i + 1] - q[0]) for i in range(1, len(q) - 1))
    return n / max(np.linalg.norm(n), 1e-12)


class Skin:
    """a surface as flat pieces with one colour each"""
    def __init__(self, polys, cols=None):
        self.q = polys
        self.c = cols or [A((200, 200, 200), float)] * len(polys)

    def paint(self, fn, facing=None):
        """fn(places, directions) -> colours; both n x 3"""
        n = A([normal(q) for q in self.q])
        self.c = list(np.asarray(fn(A([q.mean(0) for q in self.q]), n), float))
        return self

    def cut(self, windows, facing=None, least=.15):
        """marks the pieces inside: cuts the surface on the borders -> places in self.q"""
        got = []
        for planes in windows:
            q2, c2 = [], []
            look = -A(planes[0][1])
            for i, (q, c) in enumerate(zip(self.q, self.c)):
                inside, rest = (None, []) if (normal(q) @ (look if facing is None else A(facing))) < least else clip(q, planes)
                if inside is None:
                    q2.append(q)
                    c2.append(c)
                    continue
                q2 += rest
                c2 += [c] * len(rest)
                q2.append(inside)
                c2.append(("in", c))
            inside = [i for i, c in enumerate(c2) if isinstance(c, tuple)]
            self.q, self.c = q2, [c[1] if isinstance(c, tuple) else c for c in c2]
            got.append(inside)
            yield inside

    def mark(self, windows, colour, sides=True, **k):
        """paints a marking with crisp borders. windows = a list of windows; sides = also on the other side"""
        w = list(windows)
        for inside in self.cut(w + ([across(p) for p in w] if sides else []), **k):
            for i in inside:
                self.c[i] = A(colour, float)
        return self

    def inlay(self, windows, colour, lift=.03, sides=True, slope=.6, **k):
        """raised pieces that lie on the surface -> a Skin of their own (for the same part, a face part or a glow part)"""
        w, out = list(windows), Skin([], [])
        for p in w + ([across(p) for p in w] if sides else []):
            for inside in self.cut([p], **k):
                got = raise_([self.q[i] for i in inside], lift, slope)
                out.q += got
                out.c += [A(colour, float)] * len(got)
        return out

    def plates(self, seeds, colour, gap=.08, lift=.12, slope=.8, keep=None):
        """breaks the surface into raised plates, one round each seed, with gaps between them -> a Skin; the surface itself stays below.
        colour = one colour or fn(number of the seed, place, direction)"""
        s, out = A(seeds, float), Skin([], [])
        mids = A([q.mean(0) for q in self.q])
        reach = A([np.linalg.norm(q - q.mean(0), axis=1).max() for q in self.q])
        for i, a in enumerate(s):
            planes = [((a + b) / 2 - (b - a) / np.linalg.norm(b - a) * gap / 2, (b - a) / np.linalg.norm(b - a)) for j, b in enumerate(s) if j != i]
            near = np.linalg.norm(mids - a, axis=1) - reach <= np.min(np.linalg.norm(s[:, None] - mids[None], axis=2), axis=0) + reach * 2
            cell = [c for c in (clip(self.q[j], planes)[0] for j in np.nonzero(near)[0]) if c is not None]
            if keep:
                cell = [c for c in cell if keep(c.mean(0), normal(c))]
            got = raise_(cell, lift if np.isscalar(lift) else lift(i, a), slope)
            out.q += got
            out.c += [A(colour(i, q.mean(0), normal(q)) if callable(colour) else colour, float) for q in got]
        return out

    def __add__(self, o):
        return Skin(self.q + o.q, self.c + o.c)


def raise_(polys, lift, slope):
    """lifts a patch off its surface and closes it with sloping sides that reach a little under the surface"""
    polys = [q for q in polys if len(q) > 2]
    if not polys:
        return []
    key = lambda p: tuple(np.round(p / 2e-4).astype(int))      # noqa: E731
    ns, edge = {}, {}
    for q in polys:
        n = normal(q)
        for i, p in enumerate(q):
            ns.setdefault(key(p), []).append(n)
            e = (key(p), key(q[(i + 1) % len(q)]))
            edge[e] = edge.get(e, 0) + 1
    up = {k: sum(n) / max(np.linalg.norm(sum(n)), 1e-9) for k, n in ns.items()}
    place = {key(p): p for q in polys for p in q}
    rim = [e for e in edge if e[0] != e[1] and (e[1], e[0]) not in edge]
    into = {}
    for a, b in rim:                                        # the rim of the top moves in, so the sides slope
        t = np.cross(up[a], place[b] - place[a])
        t /= max(np.linalg.norm(t), 1e-9)
        for k in (a, b):
            into.setdefault(k, []).append(t)
    top = {}
    for k, p in place.items():
        d = sum(into[k]) if k in into else np.zeros(3)
        top[k] = p + up[k] * lift + (d / max(np.linalg.norm(d), 1e-9)) * lift * slope * (k in into)
    out = [A([top[key(p)] for p in q]) for q in polys]
    out = [q for q in out if len(q) > 2]
    for a, b in rim:
        out.append(A([place[a] - up[a] * .03, place[b] - up[b] * .03, top[b], top[a]]))
    return out


def mesh_object(shapes):
    v, f = [], []
    for s in shapes:
        f += [tuple(i + len(v) for i in q) for q in s[1]]
        v += [tuple(p) for p in s[0]]
    me = bpy.data.meshes.new("raw")
    me.from_pydata(v, [], f)
    o = bpy.data.objects.new("raw", me)
    bpy.context.scene.collection.objects.link(o)
    return o


def skin(shapes, tris, voxel=.045, smooth=2, sym=False):
    """one closed skin round all shapes, cut down to about `tris` triangles; sym = the same on both sides of x = 0"""
    o = mesh_object(shapes)
    m = o.modifiers.new("r", "REMESH")
    m.mode, m.voxel_size, m.adaptivity = "VOXEL", voxel, 0
    if smooth:
        m = o.modifiers.new("s", "SMOOTH")
        m.factor, m.iterations = .5, smooth
    bpy.context.view_layer.update()
    n = sum(len(p.vertices) - 2 for p in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons)
    m = o.modifiers.new("d", "DECIMATE")
    m.ratio, m.use_collapse_triangulate = min(1, tris / n), True
    if sym:
        m.use_symmetry, m.symmetry_axis = True, "X"
    bpy.context.view_layer.update()
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    v = A([tuple(p.co) for p in me.vertices])
    out = Skin([v[list(p.vertices)] for p in me.polygons if p.area > 1e-7])
    bpy.data.objects.remove(o)
    return out


def bare(shapes):
    """hard pieces as they are, without melting them together"""
    return Skin([s[0][list(q)] for s in shapes for q in s[1]])


# ------------------------------------------------------------------------------------------------ limbs every beast shares

def paw(x, y, w=.98, l=1.2, h=.5, toes=4, claw=1.0):
    """a heavy foot on the ground, its middle at x, y -> (shapes to melt together, claws)"""
    skin_ = [hull([(x - w * .40, y + l * .42, 0), (x + w * .40, y + l * .42, 0), (x - w * .34, y + l * .36, h * 1.1), (x + w * .34, y + l * .36, h * 1.1),
                   (x - w * .48, y - l * .1, 0), (x + w * .48, y - l * .1, 0), (x - w * .40, y - l * .12, h * 1.02), (x + w * .40, y - l * .12, h * 1.02)])]
    claws = []
    for i in range(toes):
        q = 2 * i / (toes - 1) - 1
        cx, tip, r = x + q * w * .39, y - l * (.56 - .11 * q * q), w * .54 / toes
        skin_.append(hull([(cx - r, y, 0), (cx + r, y, 0), (cx - r * .9, y - l * .05, h * .95), (cx + r * .9, y - l * .05, h * .95),
                           (cx - r, tip + .12, h * .86), (cx + r, tip + .12, h * .86), (cx - r * .8, tip, 0), (cx + r * .8, tip, 0),
                           (cx - r * .8, tip - .05, h * .5), (cx + r * .8, tip - .05, h * .5)]))
        claws.append(horn([(cx, tip + .1, h * .46), (cx, tip - .16 * claw, h * .42), (cx, tip - .32 * claw, .02)], r * .74, 4, 3, up=(0, -1, .3)))
    return skin_, claws


def limb(hip, knee, hock, foot, r, tris=(190, 330), top=(.12, .35), **foot_):
    """one leg in its two rigid parts -> (upper Skin, lower Skin, claws). r = (half width and depth at the hip), at the knee, at the hock.
    Both parts end in a ball round the knee, so no gap opens when the shin turns"""
    h, k, w = (A(p, float) for p in (hip, knee, hock))
    s = 1 if h[0] > 0 else -1
    (a, d), rk, rh = r
    up = skin([loft([h + (-top[0] * s, 0, top[1]), h, h * .5 + k * .5, k, k + (k - h) * .10], [(a * .7, d * .7), (a, d), (a * .84, d * .80), rk, rk * .6], 8, (0, -1, 0))], tris[0])
    skin_, claws = paw(foot[0], foot[1], **foot_)
    low = skin([blob(k, (rk * .92,) * 3), loft([k, k * .45 + w * .55, w, (foot[0], foot[1] + .22, .28)], [rk * .94, rh * 1.12, rh, rh * 1.2], 8, (0, -1, 0)), *skin_], tris[1], .04, 1)
    return up, low, claws


def talons(x, y, w=1.5, l=1.6, r=.2, h=.34):
    """a bird's or raptor's foot: three toes in front, one behind -> (shapes to melt together, claws)"""
    skin_, claws = [blob((x, y, h * .8), (r * 1.35, r * 1.5, h * .8))], []
    for a, q in ((-30, .92), (0, 1), (30, .92), (180, .55)):
        d = A((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
        p = A((x, y, 0)) + d * l * .5 * q
        skin_.append(loft([A((x, y, h * .9)), A((x, y, h * .95)) + d * l * .26 * q, p + (0, 0, h * .62), p + d * .12 + (0, 0, h * .5)], [r * .9, r * .95, r * .92, r * .7], 6))
        claws.append(horn([p + (0, 0, h * .62), p + d * .30 + (0, 0, h * .66), p + d * .50 + (0, 0, .02)], r * .72, 4, 3, up=(0, 0, 1), full=.45))
    return skin_, claws


def along(line, i):
    """place, direction and the way down (away from the back) at point i of a line that runs along a neck, belly or tail"""
    p = A(line, float)
    t = p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]
    t /= np.linalg.norm(t)
    side = np.cross(t, (0, 0, 1) if abs(t[2]) < .95 else (0, 1, 0))
    side /= np.linalg.norm(side)
    return p[i], t, side


def scutes(line, wide, deep, down, thick=.10):
    """broad plates one after the other under a neck, belly or tail. wide, deep = half width and distance from the line at each point;
    down = fn(i) -> the direction they look"""
    out = []
    for i in range(len(line) - 1):
        a, b = A(line[i], float), A(line[i + 1], float)
        t = (b - a) / np.linalg.norm(b - a)
        d = A(down(i), float)
        d = d - t * (d @ t)
        d /= np.linalg.norm(d)
        s = np.cross(t, d)
        w, q = wide[i], deep[i]
        out.append(hull([p + s * x * w + d * (q + e) for p, e in ((a - t * .02, .0), (a + t * .06, thick), (b - t * .02, -.02)) for x in (-.62, .62)]
                        + [p + s * x * w + d * q * .55 for p in (a, b) for x in (-1, 1)]))
    return out


def web(a, b, sag=.24, billow=.10, rows=5, thick=.05):
    """the skin of a wing between two bones a and b (points from root to tip), its free edge drawn in by `sag` -> a closed thin sheet"""
    a, b = curve(a, rows), curve(b, rows)
    grid = []
    for i in range(rows + 1):
        t = i / rows
        line = []
        for u in np.linspace(0, 1, 5):
            pull = 1 - sag * 4 * u * (1 - u) * t
            j = t * pull * rows
            k, f = min(int(j), rows - 1), j - min(int(j), rows - 1)
            p, q = a[k] * (1 - f) + a[k + 1] * f, b[k] * (1 - f) + b[k + 1] * f
            line.append(p * (1 - u) + q * u)
        grid.append(line)
    g = A(grid)
    n = np.cross(g[-1, 0] - g[0, 0], g[-1, -1] - g[0, -1])
    n /= max(np.linalg.norm(n), 1e-9)
    bow = np.sin(np.linspace(0, np.pi, 5))[None, :, None] * np.linspace(0, 1, rows + 1)[:, None, None]
    g = g - n * bow * billow * np.linalg.norm(g[-1, 0] - g[-1, -1])
    m, w = g.shape[:2]
    v = np.vstack([(g + n * thick / 2).reshape(-1, 3), (g - n * thick / 2).reshape(-1, 3)])
    f, o = [], m * w
    for i in range(m - 1):
        for j in range(w - 1):
            q = (i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j)
            for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])) if j < w // 2 else ((q[0], q[1], q[3]), (q[1], q[2], q[3])):
                f += [t, tuple(o + x for x in reversed(t))]
    rim = [j for j in range(w)] + [i * w + w - 1 for i in range(1, m)] + [(m - 1) * w + j for j in range(w - 2, -1, -1)] + [i * w for i in range(m - 2, 0, -1)]
    for x, y in zip(rim, rim[1:] + rim[:1]):
        f.append((y, x, o + x, o + y))
    return closed(v, f), g, n


# ------------------------------------------------------------------------------------------------ the creature

class Beast:
    def __init__(self, pid, rarity, size, game):
        """size = its longer side (height or length) in the file, in studs; game = the height it should have in the game"""
        self.pet, self.game, self.emit, self.on = S.Pet(pid, rarity, size, {}), game, {}, {}

    def part(self, name, parent="Body", kind="part", motion=None, pivot=None, glow=None):
        return self.pet.part(name, parent, kind, motion, pivot, glow)

    def put(self, name, *skins, studs=True):
        """adds skins to a part; corners at the same place become one"""
        p = self.pet.parts[name]
        seen = p.__dict__.setdefault("seen", {})
        for s in skins:
            for q, c in zip(s.q, s.c):
                ids = []
                for x in q:
                    k = tuple(np.round(x / 1e-4).astype(int))
                    if k not in seen:
                        seen[k] = len(p.verts)
                        p.verts.append(Vector(x))
                    if seen[k] not in ids:
                        ids.append(seen[k])
                for i in range(1, len(ids) - 1):
                    p.faces.append((ids[0], ids[i], ids[i + 1]))
                    p.cols.append(tuple(np.clip((255, 255, 255) if p.kind == "glow" else c, 0, 255)))
                    p.uvs.append(studs and p.kind == "part")
        return p

    def solid(self, name, shapes, colour):
        """hard pieces in one colour, or colour = fn(places, directions)"""
        s = bare(shapes)
        return self.put(name, s.paint(colour if callable(colour) else lambda c, n: np.tile(A(colour, float), (len(c), 1))), studs=False)

    def leg(self, tag, hip, knee, up, low):
        """puts the two parts of a leg in place: Leg<tag> turns about the hip, Shin<tag> about the knee"""
        self.part("Leg" + tag, "Body", "part", "leg", hip)
        self.part("Shin" + tag, "Leg" + tag, "part", "shin", knee)
        self.put("Leg" + tag, up)
        self.put("Shin" + tag, low)

    def lid(self, side, eye, colour):
        """an eyelid over an eye (a Skin from inlay): hidden until the creature blinks"""
        x = [i for i, q in enumerate(eye.q) if (q.mean(0)[0] > 0) == (side == "L")]
        p = self.part("Lid" + side, "Head", "lid", "follow")
        mid = np.vstack([eye.q[i] for i in x]).mean(0)      # a little larger than the eye, so no light shows at its rim
        self.put("Lid" + side, Skin([mid + (eye.q[i] - mid) * 1.12 for i in x], [A(colour, float)] * len(x)))
        out = normal(max((eye.q[i] for i in x), key=lambda q: abs(normal(q)[1])))
        p.offs = [tuple(out) for _ in p.verts]

    def spot(self, name, at, on):
        """a place an effect comes from, on a part"""
        self.emit[name], self.on[name] = Vector(at), on

    def finish(self, light=True, k=1.0, grow=1.25):
        pet = self.pet
        raw = os.path.join(tempfile.gettempdir(), "beasts_%d" % os.getpid(), "SculptPets")
        os.makedirs(raw, exist_ok=True)
        os.makedirs(OUT, exist_ok=True)
        v = A([tuple(p) for n in pet.order if pet.parts[n].kind != "lid" for p in pet.parts[n].verts])
        off = A([(v[:, 0].min() + v[:, 0].max()) / 2, (v[:, 1].min() + v[:, 1].max()) / 2, v[:, 2].min()])
        k_ = self.game / np.ptp(v[:, 2])                    # units to studs in the game
        for p in pet.parts.values():                        # the stud tile as if poured over the creature from six sides, so it runs on from facet to facet
            for i, on in enumerate(p.uvs):
                q = A([tuple(p.verts[j]) for j in p.faces[i]]) * k_
                a = int(np.argmax(abs(normal(q))))
                p.uvs[i] = [tuple(np.delete(x, a) / (2 * STUD)) if on else (0, 0) for x in q]
        for p in pet.parts.values():                        # a part that got no surface is not written: what hangs on it goes to the next one up
            while p.parent and not pet.parts[p.parent].faces:
                p.parent = pet.parts[p.parent].parent
        data = pet.finish(raw)
        data["emit"] = {n: S.to_rbx((A(tuple(p)) - off) * data["scale_from_design"]) for n, p in self.emit.items()}
        data["emit_on"], data["game_height"] = self.on, self.game
        path = os.path.join(raw, pet.id + ".json")
        json.dump(data, open(path, "w"), indent=1)
        if light:
            L.MODELS = os.path.dirname(raw)
            L.shade(pet.id, OUT, grow, k)
            j, _ = R.read(os.path.join(OUT, pet.id + ".glb"))
            n = {m["name"]: sum(j["accessors"][q["indices"]]["count"] for q in m["primitives"]) // 3 for m in j["meshes"]}
            for p in data["parts"]:
                p["tris"] = n[p["name"]]
            data["tris"] = sum(p["tris"] for p in data["parts"])
        else:
            shutil.copy(os.path.join(raw, pet.id + ".glb"), OUT)
        json.dump(data, open(os.path.join(OUT, pet.id + ".json"), "w"), indent=1)
        print("BEAST %s tris %d h %.2f len %.2f w %.2f | %s" % (pet.id, data["tris"], data["height"], data["length"], data["width"],
                                                               " ".join("%s:%d" % (p["name"], p["tris"]) for p in data["parts"])), flush=True)
        for p in data["parts"]:
            if p["name"].startswith(("Leg", "Shin")) and any(abs(a - b) > c / 2 + .3 for a, b, c in zip(p["pivot_roblox"], p["bbox_center_roblox"], p["bbox_size_roblox"])):
                print("   HINGE OFF ITS PART", p["name"])
        return data


# ------------------------------------------------------------------------------------------------ looking at it

GROUND, SKY = (112, 176, 236), ((92, 168, 240), (206, 232, 252))


def stage():
    S.new_scene()
    sc = bpy.context.scene
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.70, .80, 1, 1)
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = .85
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle = 2.7, math.radians(3)
    sun.rotation_euler = Vector((.62, .55, -.95)).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(sun)
    bpy.ops.mesh.primitive_plane_add(size=600)
    bpy.context.object.data.materials.append(S.flat_mat(GROUND))
    return sc


def load(pid, pose=None):
    """the finished creature under an empty; its grey twins and lids stay away. pose = {part: (degrees about x, y, z)} about its hinge"""
    was = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(OUT, pid + ".glb"))
    data = json.load(open(os.path.join(OUT, pid + ".json")))
    info = {p["name"]: p for p in data["parts"]}
    root = bpy.data.objects.new(pid, None)
    bpy.context.scene.collection.objects.link(root)
    mine = {}
    for o in [o for o in bpy.data.objects if o not in was and o is not root]:
        name = o.name.split(".")[0]
        if o.type != "MESH" or name not in info or info[name]["kind"] == "lid":
            bpy.data.objects.remove(o)
            continue
        mine[name] = o
        o.data.materials.clear()
        o.data.materials.append(S.flat_mat(info[name]["glow_color"], 1.5, "glow") if info[name]["kind"] == "glow" else S.vc_mat(o.data.color_attributes[0].name))
    for m in bpy.data.materials:
        if m.use_nodes and m.name.startswith("vcr_"):
            m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .85
    bpy.context.view_layer.update()
    place = {n: o.matrix_world.translation.copy() for n, o in mine.items()}
    for n, o in mine.items():
        up = info[n]["parent"]
        o.rotation_mode = "XYZ"
        o.parent = mine[up] if up in mine else root
        o.location = place[n] - (place[up] if up in mine else Vector())
        o.rotation_euler = [math.radians(a) for a in (pose or {}).get(n, (0, 0, 0))]
    return root, list(mine.values()), data


def camera(centre, wide, elev, yaw, w, h, lens=None):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = w, h
    cd = bpy.data.cameras.new("c")
    cam = bpy.data.objects.new("c", cd)
    sc.collection.objects.link(cam)
    cd.lens, cd.clip_end = lens or 70, 3000
    dist = wide * cd.lens / 36
    e, a = math.radians(elev), math.radians(yaw)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.location = Vector(centre) + d * dist
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam


def shoot():
    """-> the picture as an array, row 0 at the bottom, over a sky"""
    sc = bpy.context.scene
    f = os.path.join(tempfile.gettempdir(), "beasts_%d" % os.getpid(), "shot.png")
    os.makedirs(os.path.dirname(f), exist_ok=True)
    sc.render.filepath = f
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(f)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    a = a.reshape(h, w, 4)
    t = np.linspace(0, 1, h)[:, None, None]
    bg = (A(SKY[1]) * (1 - t) + A(SKY[0]) * t) / 255
    return a[..., :3] * a[..., 3:] + bg * (1 - a[..., 3:])


def save(a, path):
    h, w = a.shape[:2]
    o = bpy.data.images.new("o", w, h, alpha=False)
    o.pixels.foreach_set(np.concatenate([a, np.ones((h, w, 1))], 2).astype(np.float32).ravel())
    bpy.context.scene.render.image_settings.quality = 92
    o.filepath_raw, o.file_format = path, "JPEG"
    o.save()
    bpy.data.images.remove(o)
    print("PICTURE", path, flush=True)


def fit(obs, elev, yaw, w, h, lens=70, room=1.08):
    """a picture that the creature just fills"""
    bpy.context.view_layer.update()
    p = np.vstack([A([tuple(o.matrix_world @ v.co) for v in o.data.vertices]) for o in obs])
    e, a = math.radians(elev), math.radians(yaw)
    d = A((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    r = A((math.cos(a), math.sin(a), 0))
    u = np.cross(d, r)
    mid, wide = (p.min(0) + p.max(0)) / 2, np.ptp(p, axis=0).max()
    for _ in range(12):
        dist = wide * lens / 36
        z = dist - (p - mid) @ d
        x, y = (p - mid) @ r / z * lens / 36, (p - mid) @ u / z * lens / 36
        mid = mid + (r * (x.max() + x.min()) / 2 + u * (y.max() + y.min()) / 2) * wide
        wide *= max(np.ptp(x), np.ptp(y) * w / h) * room
    camera(mid, wide, elev, yaw, w, h, lens)
    return shoot()


def views(pid, path, pose=None):
    sc = stage()
    _, obs, d = load(pid, pose)
    bpy.context.view_layer.update()
    got = []
    for yaw, elev in ((0, 6), (38, 12), (90, 6), (180, 12)):
        got.append(fit(obs, elev, yaw, 800, 720))
    save(np.vstack([np.hstack(got[2:]), np.hstack(got[:2])]), path)


def row(ids):
    """all at their game sizes beside a 5-stud figure"""
    stage()
    human = S.humanoid((0, 0, 0), 0)
    human.rotation_euler = (0, 0, math.radians(-30))
    x, tall = 2.2, 5
    for pid in ids:
        root, obs, d = load(pid)
        k = d["game_height"] / d["height"]
        root.scale, root.rotation_euler = (k,) * 3, (0, 0, math.radians(-34))
        bpy.context.view_layer.update()
        box = A([o.matrix_world @ Vector(c) for o in obs for c in o.bound_box])
        root.location = (x - box[:, 0].min(), 0, 0)
        x += np.ptp(box[:, 0]) + 1.0
        tall = max(tall, d["game_height"])
    x -= 1.0
    camera(((x - 1.6) / 2, 0, tall * .46), (x + 1.6) * 1.05, 9, 0, 2000, int(2000 * max(.34, tall * 1.25 / (x + 1.6))), 120)
    return shoot()


def lines(ids, path):
    """rows of three or four under each other"""
    n = math.ceil(len(ids) / max(1, math.ceil(len(ids) / 4)))
    save(np.vstack([row(ids[i:i + n]) for i in range(0, len(ids), n)][::-1]), path)


def test():
    """a cut keeps the whole surface, a mark lands on both sides, a raised piece and every shape is closed"""
    import blockkit as K
    area = lambda qs: sum(np.linalg.norm(sum(np.cross(q[i] - q[0], q[i + 1] - q[0]) for i in range(1, len(q) - 1))) / 2 for q in qs)     # noqa: E731
    fan = lambda qs: (np.vstack(qs), [(o, o + i, o + i + 1) for q, o in zip(qs, np.cumsum([0] + [len(q) for q in qs])) for i in range(1, len(q) - 1)])      # noqa: E731
    box = hull([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)])
    s = bare([box]).mark([window((0, 0, 0), (-1, 0, 0), [(-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)])], (255, 0, 0))
    red = [q for q, c in zip(s.q, s.c) if c[1] == 0]
    assert abs(area(s.q) - 24) < 1e-6 and abs(area(red) - 2) < 1e-6 and {round(q[0][0]) for q in red} == {-1, 1}
    for shape in (box, horn([(0, 0, 0), (0, 1, 1), (0, 2, 1)], .3), loft([(0, 0, 0), (0, 0, 1)], [.5, .3]), gem((0, 0, 0), (0, 1, 0)), web([(0, 0, 0), (1, 0, 0)], [(0, 0, 0), (0, 1, 0)], .2)[0]):
        assert not K.holes(*fan([shape[0][list(q)] for q in shape[1]])), "a shape has a hole"
    print("TEST OK", flush=True)


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    flags = {a for a in args if a in ("raw", "noviews", "swing", "nobuild", "test") or a.startswith("line=")}
    os.makedirs(QA, exist_ok=True)
    for pid in (a for a in args if a not in flags):
        if "nobuild" not in flags:
            S.new_scene()
            spec = importlib.util.spec_from_file_location(pid, os.path.join(HERE, "beasts", pid + ".py"))
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            mod.build().finish("raw" not in flags)
            T.OUT, T.SEAT = OUT, {p: s[0] for p, s in SEAT.items()}      # where a rider stands
            T.seat(pid)
            if pid in SEAT:
                path = os.path.join(OUT, pid + ".json")
                d = json.load(open(path))
                d["seat_ahead"] = SEAT[pid][1]
                json.dump(d, open(path, "w"), indent=1)
        if "noviews" not in flags:
            views(pid, os.path.join(QA, "%s.jpg" % pid))
        if "swing" in flags:
            turn_ = {"LegFL": 35, "LegHR": 35, "LegFR": -35, "LegHL": -35, "LegL": 35, "LegR": -35, "Head": 14, "Jaw": 12}      # Mane rolls: the game ruffles it by up to 30 degrees
            views(pid, os.path.join(QA, "swing_%s.jpg" % pid), {"Mane": (0, 30, 0), "Coil": (0, 0, 9), "Coil2": (0, 0, -9), "Coil3": (0, 0, 9), "Coil4": (0, 0, -9), "Coil5": (0, 0, 9), **{n: (a, 0, 0) for n, a in turn_.items()}})
    if "test" in flags:
        test()
    for a in flags:
        if a.startswith("line="):
            lines([p for p in args if p not in flags], os.path.join(QA, "line_%s.jpg" % a[5:]))


if __name__ == "__main__":
    sys.modules["beast_facets"] = sys.modules["__main__"]
    main()
