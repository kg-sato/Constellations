"""wild_wings (2026-12-22, the owner: "you were forced to make accurate feathers ... be a little more creative and
unconventional this time"): the 12 wing tiers again, each made of its own thing instead of feather rows.

"C:/Users/kgsat/Documents/Scheduler/build/tools/blender-4.3.2-windows-x64/blender.exe" -b --factory-startup -P tools/art/wild_wings.py -- [Id ...] [norender] [quick] [draft]

Same contract as voxel_wings.py, which exports, checks and renders them (its docstring has the frame): Inner / Outer
segments per layer and side with shoulder and wrist pivots, vertex colours, Neon glow parts. New here: a glow class may be
see-through or keep its vertex colours (LOOKS), and extras may turn on a segment (JSON `spin`, `spin_axis_torso`, `parent`).
Env VW_OUT_ROOT sends models and pictures elsewhere; `quick` writes a sheet a tier to VW_OUT_ROOT/quick: the wing from four
sides, its joints from near, and the poses of the game.

A wing is drawn in the plane seen from behind: x out from the spine, z up, d toward the camera, and Pose bends that plane
back round the body. Every piece belongs to one segment.

Later the same day the owner found that "some of the pieces dont look the most attached". So every piece now grows out of
another one: a round thing sits exactly on each pivot (d 0.2) and the arms end inside it, so a joint holds at any angle; the
Outer lies nearer the camera than the Inner, so a bent wrist slides instead of cutting through; and each wing has a Mount,
one still extra sunk into the back that carries the four shoulders. attached() measures all of that, at rest, in every pose
of WingMotion.luau and while the turning parts turn, and stops the build when a piece floats, holds by a corner only, or when
the left and the right wing run through each other in play (`draft` prints the faults and goes on). FOLD, RISE and the 0.75 of
the lower wings are WingMotion's numbers: change them there too.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402
import voxel_wings as vw  # noqa: E402
from voxel_wings import KEY, mixc, newell, smooth, hsh, vnoise, face_uv, inset  # noqa: E402

sin, cos, pi, rad = math.sin, math.cos, math.pi, math.radians
WHITE = (255, 255, 255)
PAIR_CAP = 5600                                 # triangles a wing pair
# named glow classes: how the game shows them (voxel_wings_swap.py); no entry = Neon in the tier's glow colour
LOOKS = {"Glass": dict(material="SmoothPlastic", transparency=0.3, vertex_colors=True, reflectance=0.12),
         "Holo": dict(material="Neon", transparency=0.55)}


# ------------------------------------------------------------------------------------------------ geometry

class Geo(vw.Geo):
    def __init__(self):
        super().__init__()
        self.s = []                                 # smooth flag per face
        self.p = []                                 # its closed pieces: (first face, end face, which lines drew it)


def drawn_by():
    f, out = sys._getframe(2), []
    while f and f.f_code.co_name not in ("build_wing", "spinner", "make", "<module>"):
        out.append(f.f_code.co_name + ":%d" % f.f_lineno * bool(out))
        f = f.f_back
    return " < ".join(out)


def clip(q, by):
    """the part of the polygon q inside the convex polygon `by`, both counter-clockwise lists of (x, y)"""
    for a, b in zip(by, by[1:] + by[:1]):
        s, out = [(b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) for p in q], []
        for i, p in enumerate(q):
            r, t = q[i - 1], s[i - 1]
            if (s[i] >= 0) != (t >= 0):
                out.append((r[0] + (p[0] - r[0]) * t / (t - s[i]), r[1] + (p[1] - r[1]) * t / (t - s[i])))
            if s[i] >= 0:
                out.append(p)
        q = out
    return q


def lighten(c, k=0.45):
    return tuple(min(255.0, v + (255 - v) * k + d) for v, d in zip(c, (8, 5, -3)))


def shade(base, n, tint, soft=1.0, lift=0.45):
    """voxel_wings' four tones as one smooth run: lit from behind and above, cool below, plain on the chest side"""
    d = n.dot(KEY)
    lo = mixc(tuple(v * (1 - 0.2 * soft) for v in base), tint, 0.22 * soft)
    dk = mixc(tuple(v * (1 - 0.42 * soft) for v in base), tint, 0.42 * soft)
    c = mixc(base, lighten(base, lift), smooth(0.4, 0.95, d)) if d > 0.4 else mixc(lo, base, smooth(-0.3, 0.4, d)) if d > -0.3 \
        else mixc(dk, lo, smooth(-1.0, -0.3, d))
    return mixc(c, base, smooth(0.35, 0.75, -n.y))


class Pose:
    """(x, z, d) in the drawing plane -> Blender: the plane bends back round the body (phi0 at the spine, `bend` more per
    stud), leans by `lean` and sits `y0` behind the Root"""
    def __init__(self, y0=0.12, phi0=8, bend=2.6, lean=0.1):
        self.y0, self.p, self.k, self.lean = y0, rad(phi0), rad(bend), lean
        self.fit(0, 1)

    def fit(self, turn, k):
        """the whole layer turned (degrees, outward and up) and scaled about the lower shoulder, so it clears the floor"""
        self.c, self.s, self.n = cos(rad(turn)) * k, sin(rad(turn)) * k, k

    def __call__(self, q):
        x, z, d = q
        x, z, d = x - 0.45, z + 0.75, d * self.n
        x, z = 0.45 + x * self.c - z * self.s, -0.75 + x * self.s + z * self.c
        a = self.p + self.k * x
        return Vector(((sin(a) - sin(self.p)) / self.k - d * sin(a),
                       self.y0 + (cos(self.p) - cos(a)) / self.k + d * cos(a) + self.lean * abs(z), z))


    def rigid(self, c):
        """the same frame about c, square and without the bend: what turns runs true in it"""
        c = v3(c)
        o = self(c)
        u, v = ((self(c + Vector(e)) - o).normalized() for e in ((1e-3, 0, 0), (0, 1e-3, 0)))
        w = v.cross(u).normalized()
        J = u, u.cross(w), w
        return lambda q: o + sum((J[i] * (v3(q)[i] - c[i]) for i in range(3)), Vector()) * self.n


# paths in the drawing plane ------------------------------------------------------------------------

def v3(p):
    return Vector(p) if len(p) == 3 else Vector((p[0], p[1], 0.0))


def bez(p0, p1, p2, p3, n=12):
    p0, p1, p2, p3 = map(v3, (p0, p1, p2, p3))
    return [p0 * (1 - t) ** 3 + p1 * 3 * t * (1 - t) ** 2 + p2 * 3 * t * t * (1 - t) + p3 * t ** 3
            for t in (i / n for i in range(n + 1))]


def arc(c, r, a0, a1, n=12, d=0.0, rz=None):
    return [Vector((c[0] + r * cos(rad(a)), c[1] + (rz or r) * sin(rad(a)), d))
            for a in (a0 + (a1 - a0) * i / n for i in range(n + 1))]


def curl(path, r, turn, n=9, tight=0.55, tip=0.0):
    """the path with a curl of radius r added to its end, `turn` degrees (+ = to the left of travel); tip: it ends in the
    curl's middle, that share of r from it"""
    p, t = path[-1], (path[-1] - path[-2])
    a = math.atan2(t.y, t.x)
    s = 1 if turn > 0 else -1
    out, c = list(path), p + Vector((-sin(a), cos(a), 0)) * r * s
    for i in range(1, n + 1):
        k = i / n
        rr, b = r * (1 - tight * k), a - s * pi / 2 + rad(turn) * k
        out.append(c + Vector((cos(b), sin(b), 0)) * rr)
    return out + [c + Vector((cos(b + s), sin(b + s), 0)) * r * tip] * (tip > 0)


def at(path, t):
    """point a share t along a path"""
    ls = [(b - a).length for a, b in zip(path, path[1:])]
    s = max(0.0, min(1.0, t)) * sum(ls)
    for (a, b), l in zip(zip(path, path[1:]), ls):
        if s <= l or l == ls[-1] and (b is path[-1]):
            return a.lerp(b, min(1.0, s / max(l, 1e-9)))
        s -= l
    return path[-1]


def circle(n, turn=0.0):
    return [(cos(2 * pi * i / n + turn), sin(2 * pi * i / n + turn)) for i in range(n)]


BOX = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
SOFT = [(-1, -0.55), (-0.62, -1), (0.62, -1), (1, -0.55), (1, 0.55), (0.62, 1), (-0.62, 1), (-1, 0.55)]     # a bevelled box
DIAMOND = [(-1, 0), (0, -1), (1, 0), (0, 1)]
BAND = [(-1, 0), (-0.6, -1), (0.6, -1), (1, 0), (0.6, 1), (-0.6, 1)]


class Wing:
    """one layer of one wing (the left one; build mirrors it): every method adds a closed piece to a segment"""
    def __init__(self, layer, pose, geos, tint, lift=0.45):
        self.layer, self.pose, self.geos, self.tint, self.lift = layer, pose, geos, tint, lift

    def geo(self, seg, cls):
        return self.geos.setdefault((self.layer, seg, "L", cls), Geo())

    def put(self, seg, vs, fs, cols, sm=False, cls=False, stud=False, soft=1.0, pose=None):
        """vs (x, z, d) points, fs faces, cols one colour or one a vertex, sm smooth (bool or one a face)"""
        g = seg if isinstance(seg, Geo) else self.geo(seg, cls)
        pose = pose or self.pose
        ws = [pose(v) for v in vs]
        c = sum(ws, Vector()) / len(ws)
        vol = 0.0
        for f in fs:
            for i in range(1, len(f) - 1):
                vol += (ws[f[0]] - c).dot((ws[f[i]] - c).cross(ws[f[i + 1]] - c))
        if vol < 0:
            fs = [tuple(reversed(f)) for f in fs]
        sms = sm if isinstance(sm, (list, tuple)) else [sm] * len(fs)
        ns = [newell([ws[i] for i in f]) for f in fs]
        vn = {}
        for f, n, s in zip(fs, ns, sms):
            if s:
                for i in f:
                    vn[i] = vn.get(i, Vector()) + n
        one = isinstance(cols[0], (int, float))
        white = cls and not LOOKS.get(cls, {}).get("vertex_colors")
        b = len(g.v)
        g.p.append((len(g.f), len(g.f) + len(fs), drawn_by()))
        g.v += ws
        for f, n, s in zip(fs, ns, sms):
            g.f.append([b + i for i in f])
            g.s.append(bool(s))
            g.uv.append(face_uv([Vector(v3(vs[i])) for i in f]) if stud and not cls else [(0.0, 0.0)] * len(f))
            g.c.append([WHITE] * len(f) if white else
                       [shade(cols if one else cols[i], (vn[i].normalized() if s and vn[i].length > 1e-6 else n), self.tint, soft, self.lift)
                        for i in f])

    # pieces ---------------------------------------------------------------------------------------
    def tube(self, seg, path, w, col, h=None, sec=8, cap0=True, cap1=True, sm=True, frame=None, across=None, **kw):
        """a swept piece: w (half width across the path, in the plane) and h (half depth; None = as w) are numbers or
        functions of the share t along the path, sec a side count or a list of unit (across, deep) points, col a colour or
        f(t, a) with a = the section angle index share. frame(i, t) may give the two section axes, `across` a fixed first
        one (for a path that runs toward the camera)."""
        path = [v3(p) for p in path]
        prof = circle(sec) if isinstance(sec, int) else sec
        n, m = len(path), len(prof)
        fw = w if callable(w) else (lambda t: w)
        fh = fw if h is None else h if callable(h) else (lambda t: h)
        ls = [0.0]
        for a, b in zip(path, path[1:]):
            ls.append(ls[-1] + (b - a).length)
        vs, cs, fs = [], [], []
        for i, p in enumerate(path):
            t = ls[i] / max(ls[-1], 1e-9)
            tan = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
            if frame:
                nn, bb = frame(i, t)
            else:
                nn = Vector(across or (-tan.y, tan.x, 0))
                nn = nn.normalized() if nn.length > 1e-6 else Vector((1, 0, 0))
                bb = tan.cross(nn)
            for j, (a, b) in enumerate(prof):
                vs.append(p + nn * a * fw(t) + bb * b * fh(t))
                cs.append(col(t, j / m) if callable(col) else col)
        for i in range(n - 1):
            for j in range(m):
                k = (j + 1) % m
                fs.append((i * m + j, i * m + k, (i + 1) * m + k, (i + 1) * m + j))
        sms = [sm] * len(fs)
        for end, on in ((0, cap0), (n - 1, cap1)):
            if on:                                  # own corners, so a smooth side keeps a crisp end
                b = len(vs)
                vs += vs[end * m:end * m + m]
                cs += cs[end * m:end * m + m]
                f = tuple(range(b, b + m))
                fs.append(f if end else tuple(reversed(f)))
                sms.append(False)
        self.put(seg, vs, fs, cs, sms, **kw)

    def plate(self, seg, pts, d0, d1, col, ch=0.05, back=True, front=True, **kw):
        """a flat outline (any winding, may be concave) from depth d0 to d1 with both rims bevelled; col a colour or f(x, z)"""
        pts = [Vector((p[0], p[1])) for p in pts]
        if sum(a.x * b.y - b.x * a.y for a, b in zip(pts, pts[1:] + pts[:1])) < 0:
            pts.reverse()
        inn = inset(pts, ch) if ch else pts
        n = len(pts)
        rings = ([(inn, d0), (pts, d0 + ch)] if ch else [(pts, d0)]) + ([(pts, d1 - ch), (inn, d1)] if ch else [(pts, d1)])
        vs, cs, fs = [], [], []
        for ring, d in rings:
            for p in ring:
                vs.append((p.x, p.y, d))
                cs.append(col(p.x, p.y) if callable(col) else col)
        for k in range(len(rings) - 1):
            for i in range(n):
                j = (i + 1) % n
                fs.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
        fs.append(tuple(reversed(range(n))))
        fs.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
        self.put(seg, vs, fs, cs, **kw)

    def ball(self, seg, c, r, col, s=(1, 1, 1), rows=6, cols=9, **kw):
        c = v3(c)
        vs, fs = [c + Vector((0, r * s[1], 0))], []
        for i in range(1, rows):
            a = pi * i / rows
            vs += [c + Vector((r * s[0] * sin(a) * cos(b), r * s[1] * cos(a), r * s[2] * sin(a) * sin(b)))
                   for b in (2 * pi * (j + 0.5 * (i % 2)) / cols for j in range(cols))]
        vs.append(c - Vector((0, r * s[1], 0)))
        for j in range(cols):
            fs.append((0, 1 + (j + 1) % cols, 1 + j))
            fs.append((len(vs) - 1, len(vs) - 1 - cols + j, len(vs) - 1 - cols + (j + 1) % cols))
        for i in range(rows - 2):
            for j in range(cols):
                a, b = 1 + i * cols + j, 1 + i * cols + (j + 1) % cols
                e, f = a + cols, b + cols
                fs += [(a, b, f), (a, f, e)] if i % 2 else [(a, b, e), (b, f, e)]
        cs = [col(v) for v in vs] if callable(col) else col
        self.put(seg, vs, fs, cs, kw.pop("sm", True), **kw)

    def sheet(self, seg, fn, nu, nv, th, col, sm=True, **kw):
        """a skin of thickness th: fn(u, v) -> (x, z, d), u and v 0..1, col a colour or f(u, v)"""
        vs, cs, fs = [], [], []
        for s in (0.5, -0.5):
            for i in range(nu + 1):
                for j in range(nv + 1):
                    u, v = i / nu, j / nv
                    p = v3(fn(u, v))
                    vs.append(p + Vector((0, 0, s * th)))
                    cs.append(col(u, v) if callable(col) else col)
        m, half = nv + 1, (nu + 1) * (nv + 1)
        for i in range(nu):
            for j in range(nv):
                q = (i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1)
                fs += [q, tuple(half + k for k in reversed(q))]
        sms = [sm] * len(fs)
        rim = [i * m for i in range(nu + 1)] + [nu * m + j for j in range(1, m)] + \
              [i * m + nv for i in range(nu - 1, -1, -1)] + list(range(nv - 1, 0, -1))
        b, k = len(vs), len(rim)
        vs += [vs[i] for i in rim] + [vs[half + i] for i in rim]
        cs += [cs[i] for i in rim] * 2
        for i in range(k):
            j = (i + 1) % k
            fs.append((b + j, b + i, b + k + i, b + k + j))
            sms.append(False)
        self.put(seg, vs, fs, cs, sms, **kw)

    def star(self, seg, c, R, col, r=0.45, th=0.3, turn=90, points=5, **kw):
        """a faceted star, a low pyramid to either side"""
        c = v3(c)
        ring = [c + Vector((q * cos(a), q * sin(a), 0)) for q, a in
                ((R if i % 2 == 0 else R * r, rad(turn) + pi * i / points) for i in range(2 * points))]
        n = len(ring)
        vs = ring + [c + Vector((0, 0, th / 2)), c - Vector((0, 0, th / 2))]
        fs = [(i, (i + 1) % n, n) for i in range(n)] + [((i + 1) % n, i, n + 1) for i in range(n)]
        self.put(seg, vs, fs, col, **kw)

    def gem(self, seg, p0, p1, r, col, sides=6, s0=0.16, s1=0.68, r1=0.86, turn=0.3, deep=1.0, **kw):
        """a crystal from p0 to p1: a short point, a faceted body, a long point"""
        p0, p1 = v3(p0), v3(p1)
        t = (p1 - p0).normalized()
        n = Vector((-t.y, t.x, 0))
        n = n.normalized() if n.length > 1e-6 else Vector((1, 0, 0))
        b = t.cross(n)
        vs = [p0] + [p0.lerp(p1, s) + (n * a + b * e * deep) * r * k for s, k in ((s0, 1.0), (s1, r1)) for a, e in circle(sides, turn)] + [p1]
        fs = []
        for j in range(sides):
            k = (j + 1) % sides
            fs += [(0, 1 + k, 1 + j), (1 + j, 1 + k, 1 + sides + k, 1 + sides + j), (1 + sides + j, 1 + sides + k, 2 * sides + 1)]
        self.put(seg, vs, fs, [col(v) for v in vs] if callable(col) else col, **kw)

    def box(self, seg, c, size, col, turn=0.0, yaw=0.0, **kw):
        """a block round c: size (along, across, deep), turned in the plane, yaw = about its own across axis"""
        c, h = v3(c), [q / 2 for q in size]
        R = Matrix.Rotation(rad(turn), 3, "Z") @ Matrix.Rotation(rad(yaw), 3, "Y")
        vs = [c + R @ Vector((x * h[0], y * h[1], z * h[2])) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        self.put(seg, vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], col, **kw)

    def ring(self, seg, c, R, w, h, col, a0=0, a1=360, n=24, tilt=(0, 0), sec=SOFT, **kw):
        """a hoop (or part of one) of radius R round c: w half width in its own plane, h half depth; tilt = (heading of the
        long axis in degrees, how far the hoop leans about it)"""
        c = v3(c)
        M = Matrix.Rotation(rad(tilt[0]), 3, "Z") @ Matrix.Rotation(rad(tilt[1]), 3, "X")
        full = abs(a1 - a0) >= 360
        angs = [rad(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
        path = [c + M @ Vector((R * cos(a), R * sin(a), 0)) for a in angs]
        ax = M @ Vector((0, 0, 1))
        self.tube(seg, path, w, col, h, sec, cap0=not full, cap1=not full,
                  frame=lambda i, t: (M @ Vector((cos(angs[i]), sin(angs[i]), 0)), ax), **kw)


# ------------------------------------------------------------------------------------------------ the tiers
# each maker(W) draws the layer W.layer; PIVOT gives the shoulder and wrist of each layer in the drawing plane

TIERS, PIVOT = {}, {}


def tier(tid, **cfg):
    def deco(fn):
        c = dict(vw.TIERS[tid])
        c.update(cfg, make=fn, plan=None)
        c.pop("layers", None)
        c.pop("extra", None)
        c["layers"] = {ly: {} for ly in cfg.get("pairs", ("Top", "Bottom"))}
        if "extras" in cfg:
            c["extra"] = cfg["extras"]
        TIERS[tid] = c
        return fn
    return deco


def facet(W, seg, pts, col, th=0.07, **kw):
    """one flat facet of folded paper / plate through 3D points (x, z, d), th thick"""
    n = len(pts)
    p = [v3(q) for q in pts]
    vs = [q + Vector((0, 0, th / 2)) for q in p] + [q - Vector((0, 0, th / 2)) for q in p]
    fs = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    W.put(seg, vs, fs, col, **kw)


def on_plane(W, tri, x, z):
    """the depth of a flat facet at x, z: it stays flat where the drawing plane bends"""
    a, b, c = (W.pose(q) for q in tri[:3])
    n, o = (b - a).cross(c - a), W.pose((x, z, 0))
    return n.dot(a - o) / n.dot(W.pose((x, z, 1)) - o)


def loft(W, seg, rings, col, sm=False, **kw):
    """a closed skin over outlines of equal corner count; col one colour or one an outline"""
    n = len(rings[0])
    vs = [v3(p) for r in rings for p in r]
    fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rings) - 1) for j in range(n)]
    fs += [tuple(reversed(range(n))), tuple(range(len(vs) - n, len(vs)))]
    W.put(seg, vs, fs, [col[i // n] for i in range(len(vs))] if isinstance(col, list) else col, sm, **kw)


def lathe(W, g, c, prof, col, n=16, axis=(0, 0, 1), **kw):
    """a turned shape round `axis` (the depth) at c: prof = (radius, way along the axis) from one end to the other"""
    c, vs, fs, cs, q = v3(c), [], [], [], Vector((0, 0, 1)).rotation_difference(Vector(axis))
    for i, (r, d) in enumerate(prof):
        for j in range(n):
            a = 2 * pi * j / n
            vs.append(c + q @ Vector((r * cos(a), r * sin(a), d)))
            cs.append(col[i] if isinstance(col, list) else col)
    for i in range(len(prof) - 1):
        for j in range(n):
            k = (j + 1) % n
            fs.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j))
    fs.append(tuple(reversed(range(n))))
    fs.append(tuple(range((len(prof) - 1) * n, len(prof) * n)))
    W.put(g, vs, fs, cs, **kw)


def rise(path, d, e=None):
    """the path lifted to depth d (or from d at its start to e at its end), from the height of its start within its first quarter"""
    n = len(path) - 1
    h = [d if e is None else d + (e - d) * i / n for i in range(n + 1)]
    return [Vector((p.x, p.y, path[0].z + (h[i] - path[0].z) * smooth(0, 0.25, i / n) if path[0].z else h[i])) for i, p in enumerate(path)]


def mount(draw, *more):
    """the extra a wing rests on: one still part sunk into the back that reaches the four shoulder pivots. draw(W, geo, s, top,
    low) runs for the middle (s 0) and for each side (s 1, -1: mirrored), in points (x, z, y) with y away from the back,
    whose skin is at -0.12; top and low are the side's shoulder pivots. `more`: the tier's other extras"""
    def make(cfg, rmps, extras):
        g, dirs = Geo(), {}
        top, low = (POSES[ly]((*PIVOT[cfg["id"]][ly][0], 0.2)).xzy for ly in ("Top", "Bottom"))
        for s in (0, 1, -1):
            draw(Wing("Mount", lambda q, k=s or 1: Vector((q[0] * k, q[2], q[1])), {}, cfg["tint"], cfg.get("lift", 0.45)), g, s, top, low)
        for v in g.v:                               # above the shoulders it stays behind the back: nothing shows beside the neck from in front
            if v.z > vw.UT.z + 0.78 and v.y < -0.11:
                v.y = 0.1 * v.y - 0.1
        extras["Mount"] = (g, Vector(), None, "extra")
        for m in more:
            dirs.update(m(cfg, rmps, extras))
        return dirs
    return make


SPIN, GLOWS = {}, {}


def spinner(W, name, c, parent, draw, extras, dirs, axis=(0, 0, 1), speed=2.0, glow=None, jet=False):
    """an extra that turns about its own middle on `parent` (both sides); draw(W, geo, glowgeo) adds to its own parts"""
    for side in ("L", "R"):
        g, gg = Geo(), Geo()
        R = Wing(W.layer, W.pose.rigid(c), {}, W.tint, W.lift)
        draw(R, g, gg)
        p = R.pose(v3(c))
        q = R.pose(v3(c) + v3(axis)) - p
        if side == "R":
            g2, gg2 = vw.mirror_geo(g), vw.mirror_geo(gg)
            g, gg, p, q = g2, gg2, Vector((-p.x, p.y, p.z)), Vector((-q.x, q.y, q.z))
        q.normalize()
        nm = name + side
        extras[nm] = (g, p, parent + side, "extra")
        SPIN[nm] = dict(spin=speed * (1 if side == "L" else -1))
        if jet:
            SPIN[nm]["exhaust_dir_torso"] = [round(v, 4) for v in (-q.x, q.z, q.y)]
        dirs[nm] = [round(v, 4) for v in (-q.x, q.z, q.y)]
        if gg.f:
            extras[nm + "Glow"] = (gg, p, nm, "glow")
            GLOWS[nm] = glow


# T1: folded notebook paper, pinned together with brass fasteners and taped on
PAPER, PAPER2, RULE, MARGIN, TAPE, BRASS = (252, 252, 248), (214, 228, 250), (120, 178, 240), (250, 96, 110), (250, 214, 110), (240, 184, 72)
PIVOT["FeatherStarter"] = dict(Top=((0.35, 0.2), (2.55, 2.05)), Bottom=((0.4, -0.7), (1.9, -1.75)))


def band(p, q, w):
    p, q = Vector(p), Vector(q)
    n = Vector((p.y - q.y, q.x - p.x)).normalized() * w
    return [p + n, p - n, q - n, q + n]


def lay(W, tris, x, z):
    """the depth of a folded sheet at x, z"""
    for t in tris:
        p = [Vector(q[:2]) for q in t]
        s = [(b - a).cross(Vector((x, z)) - a) for a, b in zip(p, p[1:] + p[:1])]
        if min(s) > -1e-6 or max(s) < 1e-6:
            return on_plane(W, t, x, z)


def paper_spine(W, g, s, top, low):
    """a folded strip of the same paper under the pins, taped to the back"""
    hi, lo = top.z, low.z - 0.23
    at_z = lambda z: hi + (lo - hi) * (0.4 - z) / 1.4                                        # noqa: E731
    if s == 0:
        ends = ((0.54, 0.05, 0.56), (0.42, hi, 0.72), (0.36, at_z(0.36), 0.84), (0.28, at_z(0.28), 0.98), (-1.0, lo, 0.98), (-1.3, -0.06, 0.98))
        loft(W, g, [[(x * w, z, d) for x, d in ((-1, -0.36), (1, -0.36), (0.7, h), (0.09, h), (0, h - min(0.1, h + 0.2)), (-0.09, h), (-0.7, h))] for z, h, w in ends], PAPER)
        return
    for z in (0.24, -0.04, -0.32, -0.6, -0.88):
        facet(W, g, [(x, q, at_z(q) + 0.006) for x, q in ((0.1, z), (0.1, z - 0.04), (0.66, z - 0.04), (0.66, z))], RULE, 0.03)
    for z in (0.17, -0.82):
        h = at_z(z)
        x = 0.98 - 0.3 * 0.24 / (h + 0.36)          # where the fold meets the back
        W.tube(g, [(0.5, z, h + 0.02), (0.69, z, h + 0.02), (x + 0.015, z, -0.105), (0.995, z, -0.105)], 0.13, TAPE, 0.018, BOX, sm=False)


@tier("FeatherStarter", tint=(118, 132, 190), glow={}, extras=mount(paper_spine))
def paper(W):
    def decal(seg, tris, poly, col, lift=0.037, th=0.03, faces=(1, -1)):
        """ink or tape: a flat shape laid over the facets of a sheet up to 0.016 from its edge, one piece that bends with the folds"""
        ps, fs, size = [], [], 0
        for t in tris:
            q = [Vector(p[:2]) for p in t]          # the edge runs from the first corner to the second, the last one lies inside the sheet
            m = (q[1] - q[0]).length * 0.016 / abs((q[1] - q[0]).cross(q[2] - q[0]))
            f = []
            for x, z in clip([tuple(p[:2]) for p in poly], [tuple(p) for p in cw([q[0].lerp(q[2], m), q[1].lerp(q[2], m), q[2]])]):
                i = next((i for i, p in enumerate(ps) if math.dist(p[:2], (x, z)) < 2e-3), len(ps))
                if i == len(ps):
                    ps.append((x, z, on_plane(W, t, x, z)))
                if i not in f:
                    f.append(i)
            if len(f) > 2:
                fs.append(f)
                size += abs(sum(ps[a][0] * ps[b][1] - ps[b][0] * ps[a][1] for a, b in zip(f, f[1:] + f[:1]))) / 2
        if size < 0.03:                             # no crumbs in a corner
            return
        n, es = len(ps), [e for f in fs for e in zip(f, f[1:] + f[:1])]
        for k in faces:
            W.put(seg, [(x, z, d + k * lift + e) for e in (th / 2, -th / 2) for x, z, d in ps],
                  fs + [[n + i for i in reversed(f)] for f in fs] + [(a, n + a, n + b, b) for a, b in es if (b, a) not in es], col)

    def sheet(seg, tris, ang=24, gap=0.4, margin=None):
        for t in tris:
            facet(W, seg, t, PAPER)
        u = Vector((cos(rad(ang)), sin(rad(ang))))
        for i in range(-18, 19):                    # one ruling for the whole sheet: a line runs on over a fold
            o = Vector((-u.y, u.x)) * i * gap
            decal(seg, tris, band(o - u * 12, o + u * 12, 0.04), RULE)
        if margin:
            decal(seg, tris, band(*margin, 0.05), MARGIN, 0.052, 0.026)

    def fold(seg, t, a, b, c):
        """the sheet's edge a b turned over onto its facet t: the plain back of the paper and the round of the fold"""
        facet(W, seg, [(x, z, on_plane(W, t, x, z) + h) for (x, z), h in ((a, 0.045), (b, 0.045), (c, 0.06))], PAPER2, 0.09)
        W.tube(seg, [(*p, on_plane(W, t, *p) + 0.025) for p in (a, b)], 0.05, PAPER2, 0.075, SOFT)

    def pin(seg, c, lo, hi, r, mid=None):
        """a brass paper fastener through the sheets from depth lo to hi, a washer between them, its domed head behind"""
        k = [(r * 0.8, lo - 0.05), (r * 0.9, lo - 0.02), (r * 0.9, lo), (r * 0.6, lo + 0.003)]
        if mid:
            k += [(r * 0.6, mid[0]), (r, mid[0] + 0.003), (r, mid[1] - 0.003), (r * 0.6, mid[1])]
        lathe(W, seg, (*c, 0), k + [(r * 0.6, hi), (r * 1.1, hi + 0.003), (r * 1.1, hi + 0.04), (r * 0.75, hi + 0.1), (r * 0.2, hi + 0.13)], BRASS, 10, sm=False)

    (sx, sz), (jx, jz) = PIVOT["FeatherStarter"][W.layer]
    if W.layer == "Top":
        A, A2, D, W2, W1, M = (0.12, 0.52, 0.22), (0.13, 0.02, 0.22), (1.2, -1.5, 0.3), (2.72, -0.42, 0.22), (2.78, 2.4, 0.14), (1.45, 0.05, 0.42)
        inner = [(A, W1, M), (W1, W2, M), (W2, D, M), (D, A2, M), (A2, A, M)]
        sheet("Inner", inner, margin=((1.0, 3), (1.35, -3)))
        B, C, U1, U2, N = (6.0, 4.75, 0.34), (5.05, 0.75, 0.12), (2.2, 2.0, 0.38), (2.5, -0.25, 0.5), (4.05, 2.05, 0.5)
        outer = [(U1, B, N), (B, C, N), (C, U2, N), (U2, U1, N)]
        sheet("Outer", outer)
        fold("Outer", outer[0], (2.24, 2.03), (5.96, 4.72), (4.1, 2.85))
        fold("Inner", inner[0], (0.15, 0.54), (2.1, 1.95), (1.4, 0.8))
        ps = [Vector((4.78 + 0.42 * cos(rad(90 + 144 * i)), 2.35 + 0.42 * sin(rad(90 + 144 * i)))) for i in range(6)]      # a star drawn in felt pen
        for i, (a, b) in enumerate(zip(ps, ps[1:])):
            decal("Outer", outer[1:2], band(a, b, 0.055), (255, 138, 60), 0.053 + 0.011 * i, 0.024)
        for p, q in (((0.17, 0.2), (1.3, 0.3)), ((0.78, -0.7), (1.75, -0.6))):       # masking tape, pressed onto the sheet
            decal("Inner", inner, tape(p, q, 0.17), TAPE, 0.044, 0.068, (1,))
    else:
        A, A2, D, Q, P, M = (0.16, -0.42, 0.02), (0.18, -1.0, 0.02), (0.75, -2.75, -0.02), (1.95, -2.95, -0.02), (2.2, -1.55, 0.0), (1.3, -1.95, 0.1)
        inner = [(A, P, M), (P, Q, M), (Q, D, M), (D, A2, M), (A2, A, M)]
        sheet("Inner", inner, ang=-20)
        E, T, F, K = (1.55, -1.12, 0.18), (4.3, -3.7, 0.24), (1.75, -3.0, 0.18), (2.75, -2.7, 0.3)
        outer = [(E, T, K), (T, F, K), (F, E, K)]
        sheet("Outer", outer, ang=-20)
        fold("Outer", outer[0], (1.62, -1.18), (4.23, -3.64), (2.6, -2.3))
    lo, i, o = lay(W, inner, sx, sz), lay(W, inner, jx, jz), lay(W, outer, jx, jz)
    pin("Inner", (sx, sz), lo - (0.4 if W.layer == "Top" else 0.3), lo + 0.035, 0.19)       # down into the spine
    pin("Inner", (jx, jz), i - 0.035, o + 0.035, 0.18, (i + 0.035, o - 0.035))


def tape(p, q, w):
    """a strip with torn ends"""
    p, q = Vector(p), Vector(q)
    t = (q - p).normalized()
    n = Vector((-t.y, t.x)) * w
    return [p - n, q - n, q - n * 0.4 + t * 0.09, q, q + n * 0.5 + t * 0.09, q + n, p + n]


# T2: a rainbow that springs out of clouds and curls
RAINBOW = [(250, 48, 76), (255, 122, 24), (255, 198, 16), (40, 200, 84), (24, 156, 250), (74, 90, 250), (156, 66, 250), (250, 82, 190)]
PIVOT["PrismFeathers"] = dict(Top=((0.4, 0.1), (2.7, 2.15)), Bottom=((0.45, -0.75), (1.75, -1.7)))


def cloud(W, seg, c, s, col=(255, 255, 255), low=(190, 204, 255), seed=0, d=0.2, soft=0.4, puffs=7, deep=0.8):
    """one cartoon cloud: a big puff, smaller ones round it, all shaded as one body from col down to low"""
    c = v3(c) + Vector((0, 0, d))
    f = lambda v: mixc(low, col, smooth(-0.62 * s, 0.3 * s, v.y - c.y))     # noqa: E731
    for i, (x, z, y, r) in enumerate(((0.0, 0.08, 0.05, 0.62), (-0.55, -0.14, 0.0, 0.42), (0.56, -0.1, 0.02, 0.46),
                                      (-0.24, -0.32, 0.12, 0.4), (0.24, -0.34, 0.1, 0.38), (0.3, 0.36, -0.05, 0.4), (-0.36, 0.26, -0.03, 0.36))[:puffs]):
        k = 0.9 + 0.2 * hsh(i, seed, 5)
        W.ball(seg, c + Vector((x, z, y)) * s, r * s * k, f, (1.06, 0.94, 0.8 if i == 0 else deep), 6 if i == 0 else 5, 9 if i == 0 else 7, soft=soft)


def cloud_back(col=(255, 255, 255), low=(190, 204, 255), soft=0.4):
    """a cloud that lies on the back: a puff behind each shoulder, more between them"""
    def draw(W, g, s, top, low_):
        puffs = ((top, 0.44), (low_, 0.42), (Vector((0.5, -0.32, 0.02)), 0.4)) if s else ((Vector((0, 0.32, 0.0)), 0.46), (Vector((0, -0.2, 0.06)), 0.52), (Vector((0, -0.78, 0.0)), 0.46))
        f = lambda v: mixc(low, col, smooth(-1.1, 0.4, v.y))                                 # noqa: E731
        for c, r in puffs:
            W.ball(g, c, r, f, (1.06, 0.98, 0.95), 5, 8, soft=soft)
    return draw


@tier("PrismFeathers", tint=(120, 40, 170), lift=0.06,           # the hub's sun shines on the backs: pale colours went white there
      glow={(ly, sg): (255, 250, 235) for ly in ("Top", "Bottom") for sg in ("Inner", "Outer")}, extras=mount(cloud_back()))
def rainbow(W):
    sheen = lambda c: lambda t, a: mixc(c, lighten(c, 0.6), 0.45 if 0.7 < a < 0.9 else 0.0)     # noqa: E731

    def ribbon(seg, p0, p1, p2, p3, col, w=0.3, r=0.42, turn=300, d=0.0, n=8):
        """slim where it leaves the cloud or the arm, wide in the middle, a pearl on the end of the curl"""
        path = rise(curl(bez(p0, p1, p2, p3, n), r, turn, 7, 0.45, 0.1), d)
        slim = lambda t: (0.45 + 0.55 * smooth(0, 0.16, t)) * (1 - 0.42 * smooth(0.8, 1, t))    # noqa: E731
        W.tube(seg, path, lambda t: w * (0.62 + 0.5 * sin(pi * min(1.0, t * 1.15)) ** 0.8) * slim(t), sheen(col), lambda t: 0.17 * slim(t), BAND)
        W.ball(seg, path[-1], max(0.16, r * 0.42), WHITE, (1, 1, 1.35), 5, 8, cls=True)

    (sx, sz), (jx, jz) = PIVOT["PrismFeathers"][W.layer]
    if W.layer == "Top":
        arm = bez((sx, sz, 0.2), (1.05, 1.0, 0.2), (1.6, 1.95, 0.2), (jx, jz, 0.2), 8)
        for i, c in enumerate(RAINBOW[:3]):         # the arm: the three upper colours side by side, gathered in both clouds
            strand = [p + Vector((0.24, -0.38, 0)) * (i - 1) * (0.3 + 0.7 * sin(pi * q / 8) ** 0.7) + Vector((0, 0, 0.012 * i)) for q, p in enumerate(arm)]
            W.tube("Inner", strand, 0.19, sheen(c), 0.19, BAND)
        ribbon("Outer", (jx, jz + 0.1), (3.7, 4.2), (5.2, 5.4), (6.35, 4.55), RAINBOW[0], 0.34, 0.5, -300, 0.36)
        ribbon("Outer", (jx, jz), (4.2, 3.6), (5.6, 3.9), (6.35, 2.95), RAINBOW[1], 0.33, 0.46, -300, 0.32)
        ribbon("Outer", (jx, jz - 0.1), (4.2, 2.6), (5.2, 2.6), (5.8, 1.6), RAINBOW[2], 0.32, 0.42, -300, 0.28)
        for t, p1, p2, p3, c, w, r, d in ((0.68, (3.2, 1.7), (4.4, 1.5), (4.95, 0.45), RAINBOW[3], 0.32, 0.4, -0.04), (0.42, (2.4, 1.0), (3.5, 0.7), (3.95, -0.4), RAINBOW[4], 0.31, 0.37, -0.08),
                                          (0.2, (1.6, 0.4), (2.5, 0.1), (2.85, -0.95), RAINBOW[5], 0.3, 0.34, -0.12)):
            ribbon("Inner", at(strand, t), p1, p2, p3, c, w, r, -300, d)
        cloud(W, "Inner", (sx + 0.22, sz - 0.12), 0.95, seed=2, d=0.24)
        cloud(W, "Outer", (jx, jz), 0.86, seed=5)
    else:
        arm = bez((sx, sz, 0.2), (0.9, -1.0, 0.2), (1.2, -1.4, 0.2), (jx, jz, 0.2), 6)
        ribbon("Outer", (jx, jz + 0.08), (2.8, -1.6), (3.8, -1.9), (4.35, -2.75), RAINBOW[6], 0.29, 0.36, -300, 0.3)
        ribbon("Outer", (jx, jz - 0.08), (2.4, -2.2), (3.0, -2.7), (3.2, -3.6), RAINBOW[7], 0.28, 0.34, -300, 0.26)
        ribbon("Inner", at(arm, 0.4), (1.4, -1.9), (1.8, -2.7), (1.75, -3.7), RAINBOW[0], 0.26, 0.3, -300, -0.05)
        W.tube("Inner", arm, 0.22, sheen(RAINBOW[6]), 0.18, BAND)
        cloud(W, "Outer", (jx, jz), 0.64, seed=9)


# T3: thunderheads throwing bolts
PIVOT["ThunderWings"] = dict(Top=((0.4, 0.1), (2.6, 2.1)), Bottom=((0.45, -0.75), (1.8, -1.7)))


# the classic bolt laid along +x, (along, across): two strokes, and three for a long one; the root is slim, it starts inside a cloud
BOLT2 = ((0.0, -0.02), (0.0, 0.24), (0.14, 0.58), (0.50, 0.36), (0.44, 0.02), (1.0, -0.10), (0.40, -0.66), (0.46, -0.24), (0.13, -0.26))
BOLT3 = ((0.0, 0.08), (0.0, 0.34), (0.10, 0.62), (0.40, 0.46), (0.345, 0.13), (0.70, 0.24), (0.655, 0.0), (1.0, -0.02), (0.60, -0.40), (0.635, -0.14), (0.285, -0.44), (0.335, -0.14), (0.10, -0.12))
STORM = dict(col=(176, 188, 240), low=(74, 78, 156), soft=0.35)


def bolt_outline(p0, p1, w, form):
    p0, p1 = Vector(p0[:2]), Vector(p1[:2])
    t = p1 - p0
    n = Vector((-t.y, t.x)).normalized() * w
    p0 = p0 - n * (form[0][1] + form[1][1]) / 2     # the root's middle stands on p0
    return [p0 + t * a + n * b for a, b in form]


@tier("ThunderWings", tint=(24, 22, 92),
      glow={(ly, sg): (120, 244, 255) for ly in ("Top", "Bottom") for sg in ("Inner", "Outer")}, extras=mount(cloud_back(**STORM)))
def thunder(W):
    def bolt(seg, p0, p1, w, d, form=BOLT2):
        out = bolt_outline(p0, p1, w, form)
        W.plate(seg, out, d - 0.17, d + 0.17, lambda x, z: mixc((24, 34, 128), (58, 92, 236), smooth(1, 7, math.hypot(x, z))), 0.09)
        W.plate(seg, inset(cw(out), 0.15), d - 0.22, d + 0.22, WHITE, 0.0, cls=True)

    def arm(p, q, r0, r1, n, seed):
        """the cloud drawn out from shoulder to wrist, with a thread of lightning over it"""
        p, q = v3(p) + Vector((0, 0, 0.2)), v3(q) + Vector((0, 0, 0.2))
        lo = min(p.y, q.y)
        f = lambda v: mixc(STORM["low"], STORM["col"], smooth(-0.5, 0.35, v.y - p.y - (q.y - p.y) * min(1, max(0, (v.x - p.x) / (q.x - p.x)))))     # noqa: E731
        t = (q - p).normalized()
        n_ = Vector((-t.y, t.x, 0))
        for i in range(n):
            k = (i + 1) / (n + 1)
            W.ball("Inner", p.lerp(q, k) + n_ * 0.12 * (1 if (i + seed) % 2 else -1), r0 + (r1 - r0) * k, f, (1.1, 1.0, 0.85), 5, 7, soft=STORM["soft"])
        pts = [p.lerp(q, i / 7) + n_ * (0.16 if i % 2 else -0.16) * (0 < i < 6) + Vector((0, 0, 0.8 * (r0 + (r1 - r0) * i / 7) * (0 < i < 6))) for i in range(7)]
        W.tube("Inner", pts, 0.075, WHITE, 0.09, sec=4, sm=False, cls=True)

    S, J = PIVOT["ThunderWings"][W.layer]
    if W.layer == "Top":
        bolt("Outer", (2.7, 2.2), (7.0, 7.0), 1.95, 0.36, BOLT3)
        bolt("Outer", (2.7, 2.05), (8.0, 2.9), 1.85, 0.3, BOLT3)
        bolt("Inner", (1.25, 0.95), (5.0, -1.2), 1.7, -0.03)
        arm(S, J, 0.55, 0.48, 4, 0)
        cloud(W, "Inner", (S[0] + 0.3, S[1] - 0.1), 1.15, seed=1, d=0.26, **STORM)
        cloud(W, "Outer", J, 1.14, seed=8, d=0.32, deep=1.0, **STORM)
    else:
        bolt("Outer", (1.8, -1.7), (5.3, -3.5), 1.4, 0.2)
        bolt("Inner", (1.0, -1.15), (2.3, -4.6), 1.35, 0.0)
        arm(S, J, 0.42, 0.36, 2, 1)
        cloud(W, "Outer", J, 0.86, seed=6, deep=1.05, **STORM)


def cw(pts):
    """counter-clockwise, as inset() wants it"""
    pts = [Vector(p[:2]) for p in pts]
    return pts if sum(a.x * b.y - b.x * a.y for a, b in zip(pts, pts[1:] + pts[:1])) > 0 else pts[::-1]


# T4: ducted fans on swept blades
PIVOT["AeroJets"] = dict(Top=((0.5, 0.1), (2.75, 1.75)), Bottom=((0.5, -0.8), (2.1, -1.75)))
HULL, HULL2, SLATE, SLATE2, AMBER, INK = (240, 244, 250), (206, 216, 232), (86, 98, 124), (56, 66, 90), (255, 196, 48), (40, 46, 62)
FANS = dict(Top=((2.75, 1.75), 1.45), Bottom=((2.1, -1.75), 0.95))


def cup(W, g, c, r, col, n=10, foot=None):
    """a socket for the ball of radius r at c, on a stem down to depth `foot`"""
    lathe(W, g, c, [(r * 0.75, -r * 1.35 if foot is None else foot - c.z), (r * 1.2, -r * 0.95), (r * 1.25, -r * 0.4), (r * 0.98, -r * 0.24)], col, n, sm=False)


def pylons(W, g, top, low, r, col, col2, w=0.17, root=0.12, deep=-0.1):
    """arms from the spine out to a socket under each shoulder"""
    for p, k in ((top, 1.0), (low, 0.85)):
        W.tube(g, [(root, p.y * 0.8 - 0.05, deep), (p.x, p.y, p.z - r * k * 0.9)], w * k, col, w * k, SOFT, sm=False)
        cup(W, g, p, r * k, col2)


def machine_spine(W, g, s, top, low):
    if s:
        return pylons(W, g, top, low, 0.3, SLATE, HULL2)
    W.plate(g, [(-0.28, 0.6), (0.28, 0.6), (0.44, 0.38), (0.44, -0.98), (0.26, -1.22), (-0.26, -1.22), (-0.44, -0.98), (-0.44, 0.38)], -0.36, 0.06, HULL, 0.06)
    W.plate(g, [(-0.14, 0.46), (0.14, 0.46), (0.2, 0.3), (0.2, -0.92), (0.12, -1.06), (-0.12, -1.06), (-0.2, -0.92), (-0.2, 0.3)], -0.1, 0.13, SLATE, 0.04)
    for z in (0.2, -0.1, -0.4, -0.7):
        W.box(g, (0, z, 0.12), (0.26, 0.09, 0.06), AMBER)


@tier("AeroJets", tint=(46, 66, 120), extras=mount(machine_spine, lambda *a: jet_fans(*a)),
      glow={(ly, sg): (56, 226, 255) for ly in ("Top", "Bottom") for sg in ("Inner", "Outer")} | {"Red": (255, 70, 70)})
def jets(W):
    (cx, cz), R = FANS[W.layer]
    k = R / 1.45
    W.ring("Inner", (cx, cz, 0.35 * k), R, 0.17 * k, 0.52 * k, HULL, n=28, sec=SOFT, sm=False)
    W.ring("Inner", (cx, cz, 0.35 * k), R * 0.985, 0.1 * k, 0.57 * k, SLATE, n=28, sec=BOX, sm=False)
    W.ring("Inner", (cx, cz, 0.36 * k), R + 0.16 * k, 0.05 * k, 0.12 * k, WHITE, n=28, sec=BOX, cls=True)
    for i in range(3):                              # stators in front of the fan, from the duct to the axle it turns on
        a = 90 + 120 * i
        W.box("Inner", (cx + R * 0.5 * cos(rad(a)), cz + R * 0.5 * sin(rad(a)), -0.02), (R * 0.98, 0.13 * k, 0.11 * k), SLATE2, a)
    lathe(W, "Inner", (cx, cz, 0), [(0.08 * k, -0.2 * k), (0.2 * k, -0.12 * k), (0.23 * k, 0.0), (0.23 * k, 0.26 * k)], SLATE, 8, sm=False)
    # strut from the ball in the spine's socket to the duct
    S = Vector(PIVOT["AeroJets"][W.layer][0])
    t = (Vector((cx, cz)) - S).normalized()
    p, e = Vector((*S, 0.2)), Vector((*(Vector((cx, cz)) - t * R * 0.97), 0.3 * k + 0.04))
    W.ball("Inner", p, 0.3 if W.layer == "Top" else 0.26, SLATE2, rows=5, cols=9)
    W.tube("Inner", [p, p.lerp(e, 0.3), e], lambda q: (0.24 + 0.14 * smooth(0, 0.35, q)) * (0.4 + 0.6 * k), HULL2, lambda q: (0.18 + 0.12 * smooth(0, 0.35, q)) * (0.4 + 0.6 * k), SOFT, sm=False)
    W.tube("Inner", [p.lerp(e, 0.3), e], 0.2 * k, SLATE, 0.3 * (0.4 + 0.6 * k) + 0.045, SOFT, sm=False)
    if W.layer == "Top":
        blade = [(3.72, 2.93), (6.9, 5.35), (7.35, 5.15), (6.75, 3.5), (4.25, 1.52)]
        W.plate("Outer", blade, 0.16, 0.5, HULL, 0.09, stud=True)
        W.plate("Outer", [(4.3, 1.75), (6.45, 3.45), (6.05, 2.35), (4.2, 1.02)], 0.2, 0.42, HULL2, 0.05, stud=True)       # the flap, its hinge rod, and the tab behind it
        W.tube("Outer", [Vector((4.35, 1.6, 0.34)).lerp(Vector((6.62, 3.36, 0.34)), i / 4) for i in range(5)], 0.075, SLATE, 0.12, SOFT)
        W.plate("Outer", [(4.15, 1.1), (5.75, 2.24), (5.0, 0.85), (4.02, 0.45)], 0.23, 0.38, SLATE, 0.04)
        W.tube("Outer", [Vector((4.14, 1.02, 0.32)).lerp(Vector((5.86, 2.24, 0.32)), i / 3) for i in range(4)], 0.06, SLATE2, 0.11, SOFT)
        lead, trail = (Vector(blade[0]), Vector(blade[1])), (Vector(blade[4]), Vector(blade[3]))
        for i in range(5):                          # hazard bars across the blade's back, a hair proud of it
            q = [lead[0].lerp(lead[1], 0.5 + 0.055 * j).lerp(trail[0].lerp(trail[1], 0.42 + 0.06 * j), q) for j, q in ((i, 0.19), (i + 1, 0.19), (i + 1, 0.86), (i, 0.86))]
            W.plate("Outer", q, 0.34, 0.6 + 0.012 * (i % 2), AMBER if i % 2 == 0 else INK, 0.0)
        W.plate("Outer", [(6.7, 5.0), (7.35, 6.5), (7.75, 6.35), (7.36, 4.9)], 0.2, 0.46, SLATE, 0.06)                     # winglet
        W.box("Outer", (7.5, 6.32, 0.33), (0.42, 0.16, 0.36), WHITE, -20, cls="Red")
        W.tube("Outer", [(3.95, 2.93, 0.5), (6.75, 5.03, 0.5)], 0.05, WHITE, 0.07, BOX, cls=True)
        W.ring("Outer", (cx, cz, 0.35), R + 0.05, 0.2, 0.32, SLATE, a0=-34, a1=70, n=11, sec=SOFT, sm=False)                # the hinge: a collar that rides on the duct
    else:
        W.plate("Outer", [(2.9, -1.9), (5.2, -3.1), (5.45, -3.5), (4.6, -3.6), (2.62, -2.6)], 0.14, 0.4, HULL, 0.07, stud=True)
        W.plate("Outer", [(2.75, -2.6), (4.55, -3.5), (3.7, -4.0), (2.3, -2.85)], 0.17, 0.35, SLATE, 0.04)
        W.tube("Outer", [Vector((2.66, -2.68, 0.28)).lerp(Vector((4.5, -3.62, 0.28)), i / 3) for i in range(4)], 0.06, SLATE2, 0.11, SOFT)
        W.box("Outer", (5.25, -3.35, 0.27), (0.36, 0.14, 0.32), WHITE, -40, cls="Red")
        W.tube("Outer", [(3.05, -2.08, 0.4), (5.05, -3.12, 0.4)], 0.045, WHITE, 0.06, BOX, cls=True)
        W.ring("Outer", (cx, cz, 0.24), R + 0.04, 0.15, 0.24, SLATE, a0=-86, a1=16, n=10, sec=SOFT, sm=False)


def jet_fans(cfg, rmps, extras):
    dirs = {}
    for ly in ("Top", "Bottom"):
        W = Wing(ly, POSES[ly], {}, cfg["tint"], cfg.get("lift", 0.45))
        (cx, cz), R = FANS[ly]
        k = R / 1.45

        def draw(W, g, gg):
            n = 9
            for i in range(n):
                a = 2 * pi * i / n
                ca, sa = cos(a), sin(a)
                def fn(u, v, ca=ca, sa=sa):         # a twisted blade
                    r = R * (0.09 + 0.7 * u)
                    s, tw = (v - 0.5) * R * (0.34 + 0.3 * u), rad(48 - 20 * u)
                    b = s * cos(tw)
                    return (cx + r * ca - b * sa, cz + r * sa + b * ca, 0.36 * k + s * sin(tw))
                W.sheet(g, fn, 2, 1, 0.05 * k, (64, 76, 102) if i % 3 else AMBER, sm=False)
            lathe(W, g, (cx, cz, 0), [(0.26 * k, 0.08 * k), (0.37 * k, 0.16 * k), (0.37 * k, 0.58 * k), (0.27 * k, 0.78 * k), (0.1 * k, 0.94 * k)], SLATE2, 10, sm=False)
            W.ring(gg, (cx, cz, 0.69 * k), 0.31 * k, 0.05 * k, 0.06 * k, WHITE, n=10, sec=BOX, cls=True)
        spinner(W, "Fan" + ly, (cx, cz, 0.36 * k), ly + "Inner", draw, extras, dirs, speed=9.0, glow=(56, 226, 255), jet=True)
    return dirs


# T5: crescent moons with crystals set in their hollows
PIVOT["LunarShards"] = dict(Top=((0.4, 0.15), (2.75, 2.35)), Bottom=((0.45, -0.75), (1.6, -1.6)))
MOON, MOON2, ICE, ICE2 = (244, 246, 255), (164, 178, 226), (176, 226, 255), (84, 130, 246)


def arch(p0, p1, spread, d=0.0, n=16):
    """an arc from p0 to p1 that bulges to the left of travel, `spread` degrees either side of its middle"""
    p0, p1 = Vector(p0), Vector(p1)
    c = p1 - p0
    R = c.length / (2 * sin(rad(spread)))
    m = (p0 + p1) / 2 - Vector((-c.y, c.x)).normalized() * R * cos(rad(spread))
    h = math.degrees(math.atan2(c.y, c.x)) + 90
    return m, R, arc(m, R, h + spread, h - spread, n, d)


def crater(W, seg, c, r, look=(0, 0, 1)):
    """a dimple with a pale rim, sunk into a skin that looks along `look`"""
    h = min(0.022, 0.17 * r)
    lathe(W, seg, c, [(r * 1.12, -0.05), (r, h - 0.002), (r * 0.8, h), (r * 0.66, 0.006)], [MOON, MOON, MOON2, MOON2], 9, look, sm=False, soft=0.45)


def moon_ball(W, seg, c, r, dimples, s=(1, 1, 1), rows=7, cols=12):
    c = v3(c)
    W.ball(seg, c, r, lambda v: mixc(MOON, MOON2, 0.5 * vnoise(v.x * 3, v.y * 3, 3)), s, rows, cols, soft=0.45)
    for x, z, q in dimples:
        y = math.sqrt(1 - x * x - z * z)
        crater(W, seg, c + Vector((x * s[0], z * s[1], y * s[2])) * (r - 0.012), q * r, Vector((x / s[0], z / s[1], y / s[2])).normalized())


def moon_back(W, g, s, top, low):
    """a full moon that lies on the back: the four shoulder moons sit in its rim"""
    if s:
        for p, r in ((top, 0.34), (low, 0.29)):
            cup(W, g, p, r, MOON2, 12)
    else:
        moon_ball(W, g, (0, -0.49, -0.1), 0.86, ((-0.06, 0.07, 0.2), (-0.8, 0.16, 0.13), (0.8, 0.1, 0.16)), (1.06, 1, 0.48), 8, 16)


@tier("LunarShards", tint=(64, 84, 182), extras=mount(moon_back),
      glow={(ly, sg): (150, 236, 255) for ly in ("Top", "Bottom") for sg in ("Inner", "Outer")})
def moons(W):
    def crescent(seg, p0, p1, spread, w, d, crystals, craters):
        c, R, path = arch(p0, p1, spread, d)
        half = lambda t: 0.05 + w * sin(pi * t) ** 0.8                              # noqa: E731
        deep = lambda t: 0.07 + 0.3 * w * sin(pi * t) ** 0.7                        # noqa: E731
        W.tube(seg, path, half, lambda t, a: mixc(MOON, MOON2, 0.75 if 0.45 < a < 0.95 else 0.1), deep, BAND, soft=0.45)
        out = lambda p: Vector((p.x - c.x, p.y - c.y, 0)).normalized()              # noqa: E731
        for t, q, r in craters:                     # on both faces
            p = at(path, t)
            for k in (1, -1):
                crater(W, seg, p + out(p) * q * half(t) + Vector((0, 0, k * (deep(t) - 0.012))), r, (0, 0, k))
        rim = [p - out(p) * (half(i / 16) + 0.01) for i, p in enumerate(path)][1:-1]
        W.tube(seg, rim, 0.055, WHITE, lambda t: 0.09, BOX, cls=True)
        for t, ang, L, r in crystals:               # each one stands in a collar on the rim, a light at its foot
            p = at(path, t)
            foot = p - out(p) * (half(t) - 0.1)
            v = Vector((cos(rad(ang)), sin(rad(ang)), -0.03))
            W.tube(seg, [foot, foot + v * 0.34], lambda q, r=r: r * (0.95 + 0.25 * q), MOON2, sec=6, sm=False, soft=0.45)
            o = foot + v * 0.08
            W.gem(seg, o, o + v * (L + 0.3), r, lambda v_, o=o, L=L: mixc(ICE, ICE2, smooth(0.1, 0.95, (v_ - o).length / L)), 6, 0.1, 0.62, 0.92, deep=0.85)
            W.tube(seg, [foot + v * 0.26, foot + v * 0.42], r * 1.12, WHITE, sec=6, sm=False, cls=True)

    def knob(r):
        """the shoulder: one more crystal, cut round, that turns in a collar on the moon"""
        W.ball("Inner", (*S, 0.2), r, lambda v: mixc(ICE2, ICE, smooth(-0.8, 0.7, (v.y - S[1]) / r)), (1, 1, 1), 5, 9, sm=False)

    S, J = PIVOT["LunarShards"][W.layer]
    if W.layer == "Top":
        crescent("Inner", (S[0] + 0.1, S[1] - 0.05), J, 45, 0.42, 0.04,
                 ((0.4, -62, 1.7, 0.24), (0.58, -52, 2.05, 0.27), (0.76, -44, 2.3, 0.28)), ((0.5, 0.0, 0.2), (0.36, 0.2, 0.12)))
        crescent("Outer", (J[0] - 0.1, J[1] - 0.05), (7.15, 5.2), 74, 0.62, 0.32,
                 ((0.3, -42, 2.4, 0.3), (0.45, -33, 2.6, 0.33), (0.6, -24, 2.35, 0.32), (0.75, -14, 1.65, 0.28)),
                 ((0.5, 0.05, 0.3), (0.35, 0.15, 0.17), (0.65, -0.2, 0.18), (0.76, 0.1, 0.12)))
        moon_ball(W, "Outer", (*J, 0.2), 0.6, ((-0.25, 0.25, 0.28), (0.34, -0.15, 0.21), (-0.16, -0.46, 0.17)))
        knob(0.34)
    else:
        crescent("Outer", J, (5.0, -3.0), 70, 0.42, 0.28,
                 ((0.3, -76, 1.7, 0.22), (0.5, -64, 1.9, 0.24), (0.7, -50, 1.7, 0.22)), ((0.5, 0.0, 0.2), (0.36, 0.1, 0.12)))
        crescent("Inner", S, J, 50, 0.24, 0.06, ((0.3, -84, 1.5, 0.19), (0.68, -72, 1.75, 0.2)), ((0.5, 0.0, 0.11),))
        moon_ball(W, "Outer", (*J, 0.2), 0.38, ((-0.2, 0.2, 0.26), (0.3, -0.2, 0.2)), rows=6, cols=10)
        knob(0.29)


# T6: shooting stars, their tails for feathers
PIVOT["GalaxyWings"] = dict(Top=((0.4, 0.15), (2.75, 2.3)), Bottom=((0.45, -0.75), (1.75, -1.65)))
NIGHT, VIOLET, PINK, GOLD, GOLD2 = (58, 32, 140), (140, 64, 236), (255, 120, 236), (255, 206, 78), (255, 170, 44)


def star_back(W, g, s, top, low):
    """a gold star with four points, one under each shoulder"""
    if s:
        cup(W, g, top, 0.3, GOLD2, foot=-0.1)
        cup(W, g, low, 0.25, GOLD2, foot=-0.1)
        return
    c = Vector((0, (top.y + low.y) / 2))
    a = math.atan2(top.y - c.y, top.x)
    pts = [c + Vector((q * cos(b), q * sin(b))) for b, q in ((a, 0.98), (pi / 2, 0.42), (pi - a, 0.98), (pi, 0.34), (pi + a, 0.98), (-pi / 2, 0.42), (-a, 0.98), (0, 0.34))]
    W.plate(g, pts, -0.36, 0.04, GOLD, 0.05)
    W.star(g, (*c, 0.04), 0.5, GOLD2, 0.5, 0.3, 90, 4)


@tier("GalaxyWings", tint=(64, 22, 122), extras=mount(star_back),
      glow={(ly, sg): (255, 150, 246) for ly in ("Top", "Bottom") for sg in ("Inner", "Outer")} | {"Star": (255, 244, 190)})
def comets(W):
    def comet(seg, p0, p1, p2, p3, R, w, d):
        path = rise(bez(p0, p1, p2, p3, 9), d)
        turn = math.degrees(math.atan2(path[-1].y - path[-2].y, path[-1].x - path[-2].x))       # point first: the tail lies between two points
        col = lambda t, a: mixc(mixc(NIGHT, VIOLET, smooth(0, 0.5, t)), PINK, smooth(0.5, 1.0, t))      # noqa: E731
        wide, deep = lambda t: (0.12 + (w - 0.12) * smooth(0, 0.95, t) ** 0.8) * (1 - 0.5 * smooth(0.78, 1, t)), lambda t: 0.08 + 0.09 * t
        W.tube(seg, path, wide, col, deep, BAND)
        ls = [sum((b - a).length for a, b in zip(path[:i], path[1:i + 1])) for i in range(len(path))]
        for i0, i1, o in ((2, 8, 0.0), (4, 8, 0.55), (5, 8, -0.55)):                        # streaks of light down the tail, corner on corner with it
            pts, (t0, t1) = [], (ls[i] / ls[-1] for i in (i0, i1))
            for i in range(i0, i1 + 1):
                e = path[i + 1] - path[i - 1]
                pts.append(path[i] + Vector((-e.y, e.x, 0)).normalized() * o * wide(ls[i] / ls[-1]))
            W.tube(seg, pts, lambda t: 0.012 + 0.045 * sin(pi * t), WHITE, lambda t: deep(t0 + (t1 - t0) * t) + 0.028, BOX, cls=True)
        c = path[-1]
        W.star(seg, c, R, GOLD, 0.5, 0.62 * R, turn)
        W.star(seg, c, R * 0.52, WHITE, 0.5, 0.84 * R, turn, cls="Star")
        return path

    def tie(seg, a, b, t, u, r):
        """a small star on a thread of light between two tails"""
        p, q = at(a, t), at(b, u)
        W.tube(seg, [p, q], 0.03, WHITE, 0.03, BOX, cls=True)
        W.star(seg, p.lerp(q, 0.5), r, GOLD, 0.36, r * 0.8, 90, 4)

    S, J = (Vector((*p, 0.2)) for p in PIVOT["GalaxyWings"][W.layer])
    up = lambda k: J + Vector((0, k, 0))                                                    # noqa: E731
    slim = lambda w0, w1: lambda t: (w0 + (w1 - w0) * t) * (0.62 + 0.38 * smooth(0, 0.2, t))     # noqa: E731
    if W.layer == "Top":
        arm = bez(S, (0.7, 1.15, 0.2), (1.6, 2.05, 0.2), J, 9)
        a = comet("Outer", up(0.08), (3.6, 4.2), (4.9, 5.6), (6.2, 6.1), 0.95, 0.46, 0.38)
        b = comet("Outer", J, (4.0, 3.6), (5.6, 4.3), (7.0, 3.9), 0.9, 0.44, 0.33)
        c = comet("Outer", up(-0.08), (4.0, 2.7), (5.3, 2.7), (6.5, 1.8), 0.82, 0.4, 0.28)
        d = comet("Inner", at(arm, 0.62), (2.9, 1.6), (4.2, 1.2), (5.0, 0.2), 0.74, 0.38, -0.04)
        e = comet("Inner", at(arm, 0.3), (1.9, 0.7), (2.9, 0.1), (3.4, -0.95), 0.66, 0.34, -0.1)
        W.tube("Inner", arm, slim(0.26, 0.2), GOLD2, slim(0.21, 0.18), BAND)
        W.star("Inner", S, 0.44, GOLD, 0.58, 0.84, 72)                      # a notch to the middle, so the two stars stay apart
        W.star("Outer", J, 0.76, GOLD, 0.54, 0.86, 70)
        W.star("Outer", J, 0.4, WHITE, 0.5, 1.04, 70, cls="Star")
        for p, q, t, u, r in ((a, b, 0.6, 0.62, 0.22), (a, b, 0.86, 0.84, 0.18), (b, c, 0.66, 0.66, 0.2)):
            tie("Outer", p, q, t, u, r)
        tie("Inner", d, e, 0.62, 0.66, 0.2)
    else:
        arm = bez(S, (0.8, -0.95, 0.2), (1.2, -1.3, 0.2), J, 6)
        a = comet("Outer", up(0.05), (2.8, -1.5), (4.0, -1.9), (4.8, -2.8), 0.68, 0.34, 0.3)
        b = comet("Outer", up(-0.05), (2.5, -2.2), (3.2, -3.0), (3.4, -4.1), 0.62, 0.32, 0.26)
        comet("Inner", at(arm, 0.45), (1.4, -1.9), (1.8, -3.0), (1.7, -4.1), 0.52, 0.28, -0.06)
        W.tube("Inner", arm, slim(0.19, 0.16), GOLD2, slim(0.17, 0.14), BAND)
        W.star("Inner", S, 0.46, GOLD, 0.54, 0.68, 105)
        W.star("Outer", J, 0.52, GOLD, 0.54, 0.68, 60)
        tie("Outer", a, b, 0.62, 0.6, 0.17)


# T7: a dragon of rock and lava
PIVOT["MagmaWings"] = dict(Top=((0.4, 0.15), (2.7, 2.55)), Bottom=((0.45, -0.75), (1.7, -1.55)))
ROCK, ROCK2, LAVA0, LAVA1, LAVA2 = (74, 50, 58), (48, 32, 42), (120, 22, 24), (240, 84, 22), (255, 206, 70)


def boulder(W, seg, c, r, seed, s=(1, 1, 1), col=ROCK, n=6, **kw):
    """a rough chunk of basalt"""
    c = v3(c)
    rings = []
    for i, (k, d) in enumerate(((0.55, -0.95), (0.98, -0.4), (1.0, 0.3), (0.6, 0.9))):
        rings.append([c + Vector((r * s[0] * k * (0.86 + 0.28 * hsh(i, j, seed)) * cos(a), r * s[1] * k * (0.86 + 0.28 * hsh(i, j, seed)) * sin(a), r * s[2] * d))
                      for j, a in enumerate(2 * pi * (q + 0.5 * (i % 2)) / n + seed for q in range(n))])
    loft(W, seg, rings, col, sm=False, **kw)


def rock_back(W, g, s, top, low):
    """slabs of basalt on a bed of lava; the shoulders are boulders sunk into it"""
    if s:
        boulder(W, g, (top.x, top.y, top.z - 0.34), 0.4, 3, (1, 1, 0.8), ROCK2)
        boulder(W, g, (low.x, low.y, low.z - 0.32), 0.36, 5, (1, 1, 0.8), ROCK2)
    else:
        W.ball(g, (0, -0.32, -0.12), 0.74, lambda v: mixc(LAVA1, LAVA2, vnoise(v.x * 4, v.y * 4, 2)), (0.95, 1.05, 0.3), 5, 10, sm=False)
        for z, r, k in ((0.1, 0.3, 1), (-0.36, 0.33, 2), (-0.84, 0.29, 4)):
            boulder(W, g, (0, z, -0.02), r, k, (1.15, 0.72, 0.75), mixc(ROCK, ROCK2, 0.3 * (k % 2)))


@tier("MagmaWings", tint=(96, 20, 26), extras=mount(rock_back),
      glow={(ly, sg): (255, 132, 36) for ly in ("Top", "Bottom") for sg in ("Inner", "Outer")})
def dragon(W):
    def bone(seg, path, r0, r1, n, claw=0.0, seed=0):
        """basalt chunks strung on a core of lava, ending in a claw"""
        W.tube(seg, [at(path, 0.02 + 0.94 * i / 5) for i in range(6)], lambda t: 0.66 * (r0 + (r1 - r0) * t), WHITE, sec=4, sm=False, cls=True)
        for i in range(n):
            a, b = (i + 0.06) / n, (i + 0.94) / n
            k = r0 + (r1 - r0) * (a + b) / 2
            prof = [(x * (0.86 + 0.3 * hsh(i, j, seed)), z * (0.86 + 0.3 * hsh(i, j, seed + 9))) for j, (x, z) in enumerate(circle(6, 0.3 * i))]
            W.tube(seg, [at(path, a + (b - a) * q) for q in (0, 0.45, 1)], lambda t, k=k: k * (0.8 + 0.32 * sin(pi * t)),
                   ROCK if i % 2 else mixc(ROCK, ROCK2, 0.5), sec=prof, sm=False)
        if claw:
            e, t = path[-1], (path[-1] - path[-2]).normalized()
            side = Vector((t.y, -t.x, 0))
            pts = [e - t * 0.16, e + t * claw * 0.4 + side * 0.04 * claw, e + t * claw * 0.75 + side * 0.17 * claw, e + t * claw + side * 0.42 * claw]
            W.tube(seg, pts, lambda q: r1 * 1.15 * (1 - q) + 0.012, lambda q, a: mixc(ROCK2, LAVA2, smooth(0.45, 1, q)), sec=6, sm=False)

    def tendon(seg, path, r0, r1):
        """the hem of a skin that has no bone there: a cord of cooled lava"""
        W.tube(seg, [at(path, i / 6) for i in range(7)], lambda t: r0 + (r1 - r0) * t, lambda t, a: mixc(ROCK2, LAVA0, 0.7 * t), sec=5, sm=False)

    def skin(seg, A, B, sag=0.2, scallop=0.26, drips=2, seed=0, nu=6, nv=6):
        """lava stretched between two bones: dark at the root, bright at the torn hem, with drops hanging from it"""
        def fn(u, v):
            q = 0.05 + 0.95 * u * (1 - scallop * sin(pi * v) * u)
            return at(A, q).lerp(at(B, q), v) + Vector((0, 0, -sag * sin(pi * v) * u))
        def col(u, v):
            k = u + 0.14 * (vnoise(u * 5, v * 5, seed) - 0.5)
            return mixc(mixc(LAVA0, LAVA1, smooth(0.05, 0.6, k)), LAVA2, smooth(0.62, 1.0, k))
        W.sheet(seg, fn, nu, nv, 0.07, col)
        for j in range(2):                          # cracks of light
            v0 = 0.32 + 0.34 * j
            pts = [v3(fn(0.2 + 0.68 * i / 4, v0 + 0.08 * (hsh(i, j, seed) - 0.5) * 2)) for i in range(5)]
            W.tube(seg, pts, lambda t: 0.018 + 0.04 * t, WHITE, 0.075, BOX, cls=True)
        for j in range(drips):
            p = v3(fn(1.0, 0.3 + 0.4 * j / max(1, drips - 1)))
            L = 0.34 + 0.3 * hsh(j, seed, 4)
            W.gem(seg, p + Vector((0, 0.24, 0)), p + Vector((0.03, -L, 0)), 0.1, WHITE, 6, 0.3, 0.72, 0.95, cls=True)

    S, J = PIVOT["MagmaWings"][W.layer]
    if W.layer == "Top":
        arm = bez((*S, 0.2), (0.9, 1.4, 0.2), (1.5, 2.5, 0.2), (*J, 0.2), 10)
        f1 = rise(bez(J, (4.0, 4.4), (5.4, 5.4), (6.9, 5.5), 10), 0.32)
        f2 = rise(bez(J, (4.4, 3.5), (5.9, 3.3), (7.1, 2.0), 10), 0.28)
        f3 = rise(bez(J, (3.9, 2.3), (4.9, 1.1), (5.4, -0.7), 10), 0.24)
        f3b = rise(bez(J, (3.35, 1.7), (3.8, 0.3), (3.85, -1.05), 10), 0.22)                 # the last skin of the Outer has a hem of its own over f4
        f4 = rise(bez(at(arm, 0.93), (3.1, 1.6), (3.6, 0.1), (3.5, -1.5), 10), -0.14)
        hem = rise(bez((S[0] + 0.05, S[1] - 0.1), (0.8, -0.6), (1.0, -1.3), (1.2, -2.0), 10), -0.12)
        bone("Inner", arm, 0.34, 0.27, 5, seed=1)
        for i, (f, r) in enumerate(((f1, 0.25), (f2, 0.21), (f3, 0.19))):
            bone("Outer", f, r, 0.1, 6, 0.75, seed=3 + i)
        bone("Inner", f4, 0.18, 0.09, 5, 0.6, seed=7)
        tendon("Outer", f3b, 0.12, 0.05)
        tendon("Inner", hem, 0.14, 0.06)
        skin("Outer", f1, f2, seed=2)
        skin("Outer", f2, f3, seed=5)
        skin("Inner", f4, hem, seed=8, scallop=0.2, sag=0.12)
        skin("Outer", f3, f3b, seed=11, scallop=0.2, drips=1, sag=0.1, nu=5, nv=4)
        W.tube("Outer", [(*J, 0.2), (2.75, 3.1, 0.2), (2.65, 3.5, 0.2), (2.35, 3.85, 0.2)], lambda t: 0.22 * (1 - t) + 0.012,
               lambda t, a: mixc(ROCK2, LAVA2, smooth(0.45, 1, t)), sec=6, sm=False)                                         # thumb claw
        boulder(W, "Outer", (*J, 0.2), 0.42, 8)
        W.ball("Outer", (*J, 0.54), 0.19, WHITE, rows=4, cols=6, sm=False, cls=True)
        boulder(W, "Inner", (*S, 0.2), 0.37, 9)
    else:
        arm = bez((*S, 0.2), (0.75, -1.05, 0.2), (1.1, -1.45, 0.2), (*J, 0.2), 6)
        f1 = rise(bez(J, (2.9, -1.4), (4.1, -1.9), (4.9, -3.0), 8), 0.3)
        f2 = rise(bez(J, (2.4, -2.2), (2.9, -3.1), (2.9, -4.2), 8), 0.24)
        f2b = rise(bez(at(arm, 0.85), (2.2, -2.2), (2.65, -3.05), (2.62, -4.0), 8), -0.08)
        f3 = rise(bez(at(arm, 0.35), (1.2, -1.9), (1.4, -2.8), (1.3, -3.7), 8), -0.1)
        bone("Inner", arm, 0.24, 0.19, 3, seed=21)
        bone("Outer", f1, 0.18, 0.08, 5, 0.6, seed=22)
        bone("Outer", f2, 0.16, 0.08, 5, 0.5, seed=23)
        tendon("Inner", f2b, 0.11, 0.05)
        tendon("Inner", f3, 0.12, 0.05)
        skin("Outer", f1, f2, seed=24)
        skin("Inner", f2b, f3, seed=25, drips=1, sag=0.1)
        boulder(W, "Outer", (*J, 0.2), 0.32, 12)
        boulder(W, "Inner", (*S, 0.2), 0.31, 13)


# T8: four ringed worlds, each held by its pole
PIVOT["SaturnWings"] = dict(Top=((0.4, 0.15), (2.2, 1.9)), Bottom=((0.45, -0.75), (1.6, -1.6)))
WORLDS = dict(Top=((4.7, 3.15, 0.05), 1.12, 3.3, 37), Bottom=((3.3, -2.3, 0.5), 0.72, 2.1, -37))       # middle, planet, widest ring, heading
CREAM, SAND, FROST, DEEP = (240, 190, 112), (206, 120, 46), (104, 192, 244), (30, 92, 200)
LEAN = -64                                      # the lit side of the rings faces the camera behind and above
BANDS = [DEEP, FROST, CREAM, SAND, CREAM, (228, 156, 72), CREAM, FROST, DEEP]


def world(W, seg, c, r, M, s=1.0, rows=10, cols=12):
    """a ball laid along its axis (M's third), so its stripes follow the ring; s flattens it"""
    vs, fs, c = [], [], v3(c)
    for i in range(rows + 1):
        a = pi * i / rows
        vs += [c + M @ Vector((r * sin(a) * cos(2 * pi * j / cols), r * sin(a) * sin(2 * pi * j / cols) * s, r * cos(a))) for j in range(cols)]
    for i in range(rows):
        for j in range(cols):
            q = (j + 1) % cols
            f = (i * cols + j, i * cols + q, (i + 1) * cols + q, (i + 1) * cols + j)
            fs.append(f if 0 < i < rows - 1 else (f[0], f[2], f[3]) if i == 0 else (f[0], f[1], f[2]))
    W.put(seg, vs, fs, [BANDS[max(0, min(8, int((cos(pi * (k // cols) / rows) + 1) * 4.5)))] for k in range(len(vs))], True)


def axis_of(head):
    return Matrix.Rotation(rad(head), 3, "Z") @ Matrix.Rotation(rad(LEAN), 3, "X")


def world_back(W, g, s, top, low):
    """half a world on the back, a socket for each arm in it"""
    if s:
        pylons(W, g, top, low, 0.3, SAND, CREAM, 0.2)
    else:
        world(W, g, (0, (top.y + low.y) / 2, -0.12), 0.66, Matrix.Rotation(-pi / 2, 3, "X") @ Matrix.Rotation(0.0, 3, "Z"), 0.62, 8, 12)


@tier("SaturnWings", tint=(36, 50, 150), lift=0.06,
      glow={(ly, sg): (150, 236, 255) for ly in ("Top", "Bottom") for sg in ("Inner", "Outer")})
def saturn(W):
    c, r, R, head = WORLDS[W.layer]
    c, k, M, s = Vector(c), r / 1.12, axis_of(head), 1 if W.layer == "Top" else -1
    pole = M @ Vector((0, 0, s))                    # the upper worlds hang from their north pole, the lower ones stand on the south one: the arm keeps off the rings
    world(W, "Outer", c, r, M)
    S, J = (Vector((*p, 0.2)) for p in PIVOT["SaturnWings"][W.layer])
    w = k ** 0.5
    neck = lambda t: 0.66 + 0.34 * smooth(0, 0.22, t)                                       # noqa: E731
    W.tube("Inner", bez(S, S + Vector((0.3, 0.95 * s, 0)), J - Vector((0.8, 0.12 * s, 0)), J, 8), lambda t: (0.3 - 0.08 * t) * w * neck(t), SAND, lambda t: 0.22 * w * neck(t), BAND)
    W.ball("Inner", S, 0.3 if s > 0 else 0.26, CREAM, rows=5, cols=9)
    top = c + pole * r
    W.tube("Outer", bez(J, J + Vector((0.35 * k, 1.3 * s * k, 0.12)), top + pole * 0.8 * k, top - pole * 0.14, 9), lambda t: (0.2 - 0.04 * t) * w, SAND, lambda t: (0.19 - 0.03 * t) * w, BAND)
    cap = Matrix.Rotation(rad(head), 3, "Z") @ Matrix.Rotation(rad(LEAN if s > 0 else LEAN + 180), 3, "X")
    loft(W, "Outer", [[top + cap @ Vector((q * k * cos(a), q * k * sin(a), d * k)) for a in (2 * pi * j / 10 for j in range(10))] for q, d in ((0.5, -0.16), (0.44, 0.02), (0.26, 0.1), (0.2, 0.2))],
         [CREAM, CREAM, SAND, SAND], sm=False)       # the bearing on the pole
    W.ball("Outer", J, 0.33 * w, CREAM, rows=5, cols=9)
    W.gem("Outer", J, J + Vector((0, 0, 0.52 * w)), 0.2 * w, WHITE, 6, 0.3, 0.72, 0.8, cls=True)
    # ice splinters grown out of the shoulder
    for a, L in (((-8, 2.2), (-31, 1.55), (-56, 1.05)) if s > 0 else ((-87, 1.7), (-101, 1.15))):
        d = Vector((cos(rad(a)), sin(rad(a)), 0))
        o = S + d * 0.05
        W.gem("Inner", o, o + d * L, 0.25 * w, lambda v, o=o, L=L: mixc(FROST, DEEP, smooth(0.2, 1, (v - o).length / L)), 6, 0.24, 0.66, 0.9)


def saturn_rings(cfg, rmps, extras):
    dirs = {}
    for ly in ("Top", "Bottom"):
        W = Wing(ly, POSES[ly], {}, cfg["tint"], cfg.get("lift", 0.45))
        c, r, R, head = WORLDS[ly]
        tilt, M = (head, LEAN), axis_of(head)

        def inner(W, g, gg):
            """a belt on the planet's equator, spokes, two bands, and the rail the outer ring runs on"""
            W.ring(g, c, r, 0.07 * r, 0.07 * r, DEEP, n=24, tilt=tilt, sec=BOX, sm=False)
            for i in range(8):
                a = 2 * pi * i / 8
                u, v = M @ Vector((cos(a), sin(a), 0)), M @ Vector((-sin(a), cos(a), 0))
                W.tube(g, [v3(c) + u * q for q in (r * 0.92, R * 0.49)], 0.03 * R, SAND, 0.03, BOX, sm=False, frame=lambda i, t, v=v: (v, M @ Vector((0, 0, 1))))
            W.ring(g, c, R * 0.52, R * 0.055, 0.05, SAND, n=26, tilt=tilt, sec=BOX, sm=False)
            W.ring(g, c, R * 0.61, R * 0.045, 0.065, CREAM, n=26, tilt=tilt, sec=BOX, sm=False)
            W.ring(g, c, R * 0.68, R * 0.04, 0.032, DEEP, n=26, tilt=tilt, sec=BOX, sm=False)

        def outer(W, g, gg):
            W.ring(g, c, R * 0.795, R * 0.11, 0.055, FROST, n=30, tilt=tilt, sec=BOX, sm=False)
            W.ring(g, c, R * 0.79, R * 0.035, 0.075, DEEP, n=30, tilt=tilt, sec=BOX, sm=False)
            W.ring(gg, c, R * 0.905, R * 0.014, 0.07, WHITE, n=30, tilt=tilt, sec=BOX, cls=True)
            for i in range(18):                     # ice frozen onto the rim
                a = 2 * pi * (i + 0.6 * hsh(i, 1, 2)) / 18
                s = R * (0.035 + 0.035 * hsh(i, 3, 7))
                q = R * 0.915 + 0.3 * s
                p = v3(c) + M @ Vector((q * cos(a), q * sin(a), 0.05 * (hsh(i, 5, 1) - 0.5)))
                W.box(g, p, (s * 1.5, s, s), (FROST, CREAM, DEEP)[i % 3], 360 * hsh(i, 4, 4), 90 * hsh(i, 6, 4))
        ax = tuple(M @ Vector((0, 0, 1)))
        spinner(W, "RingIn" + ly, c, ly + "Outer", inner, extras, dirs, ax, 0.9)
        spinner(W, "RingOut" + ly, c, ly + "Outer", outer, extras, dirs, ax, -0.55, glow=(255, 176, 60))
    return dirs


TIERS["SaturnWings"]["extra"] = mount(world_back, saturn_rings)


# T9: a swarm of hexagon shields under a small mothership
PIVOT["CyberWings"] = dict(Top=((0.5, 0.15), (2.45, 1.75)), Bottom=((0.45, -0.75), (1.6, -1.6)))
STEEL, STEEL2, ULTRA = (52, 50, 78), (84, 80, 124), (168, 96, 255)


def dock(W, g, s, top, low):
    """the mothership's dock: a steel hexagon on the back, a socket for each arm and the axle the saucer turns on"""
    if s:
        return pylons(W, g, top, low, 0.24, STEEL2, STEEL, 0.13, 0.3, -0.05)
    for r, d0, d1, c in ((0.86, -0.36, 0.0, STEEL), (0.64, -0.1, 0.08, STEEL2)):
        W.plate(g, [(r * x, r * z - 0.41) for x, z in circle(6)], d0, d1, c, 0.05)
    lathe(W, g, (0, 0.05, 0), [(0.36, -0.05), (0.36, 0.2), (0.24, 0.34), (0.22, 0.8)], STEEL2, 12, sm=False)


@tier("CyberWings", tint=(34, 20, 84),
      glow={(ly, sg): (96, 255, 156) for ly in ("Top", "Bottom") for sg in ("Inner", "Outer")} | {"Violet": (176, 96, 255), "Holo": (70, 255, 150)})
def swarm(W):
    def tile(seg, x, z, r, a, kind, d=0.0):
        c = (x, z, d)
        W.ring(seg, c, r * 0.88, r * 0.13, 0.13, STEEL if kind else STEEL2, a, a + 360, 6, sec=BOX, sm=False)
        if kind == 1:                               # its lit rim; behind armour a plain plate does
            W.ring(seg, c, r * 1.02, r * 0.035, 0.07, WHITE, a, a + 360, 6, sec=BOX, cls="Violet")
        else:
            W.plate(seg, [(x + r * 1.055 * cos(rad(a + 60 * i)), z + r * 1.055 * sin(rad(a + 60 * i))) for i in range(6)], d - 0.07, d + 0.07, WHITE, 0.0, cls="Violet")
        hexa = [(x + r * 0.78 * cos(rad(a + 60 * i)), z + r * 0.78 * sin(rad(a + 60 * i))) for i in range(6)]
        if kind == 1:                               # a pane of light
            W.plate(seg, hexa, d - 0.03, d + 0.03, WHITE, 0.0, cls="Holo")
            W.ring(seg, c, r * 0.4, r * 0.05, 0.05, WHITE, a, a + 360, 6, sec=BOX, cls=True)
        else:                                       # armour with a lit core
            W.plate(seg, hexa, d - 0.09, d + 0.09, STEEL if kind == 2 else STEEL2, 0.0)
            W.ring(seg, c, r * 0.5, r * 0.055, 0.12, WHITE, a, a + 360, 6, sec=BOX, cls=True)
            if kind == 2:
                W.gem(seg, (x, z, d - 0.2), (x, z, d + 0.22), r * 0.22, WHITE, 6, 0.4, 0.6, 1.0, cls=True)

    def comb(o, head, p, rows, wrist, r, kinds):
        """honeycomb rows from o: rows = how many cells each has; those past `wrist` cells ride on the Outer. Cells that
        share an edge are bolted together by a short bar"""
        e1 = Vector((cos(rad(head)), sin(rad(head))))
        e2 = Vector((cos(rad(head - 60)), sin(rad(head - 60))))
        cells = {}
        for j, n in enumerate(rows):
            for i in range(n):
                far = max(0.0, i + 0.5 * j - wrist) / 4.5
                q = Vector(o) + (e1 * i + e2 * j) * p + (e1 + e2 * 0.25 * j) * 0.32 * far * far * p      # the far ones drift apart
                seg = "Outer" if i + 0.5 * j > wrist else "Inner"
                d = 0.04 + 0.1 * hsh(i, j, 3) - 0.08 * j + (0.36 if seg == "Outer" else 0.0)
                cells[(i, j)] = (seg, Vector((*q, d)), r * (1 - 0.34 * far))
                tile(seg, *q, cells[(i, j)][2], head + 30, kinds[(i * 2 + j * 3) % len(kinds)], d)
        for (i, j), (seg, c, q) in cells.items():
            for n in ((i + 1, j), (i, j + 1)):
                if n in cells and cells[n][0] == seg:
                    c2, q2 = cells[n][1:]
                    t = (c2 - c).normalized()
                    W.tube(seg, [c + t * q * 0.76, c2 - t * q2 * 0.76], 0.1 * q / 0.64, STEEL2, 0.07, BOX, sm=False)
        return cells

    S, J = PIVOT["CyberWings"][W.layer]
    if W.layer == "Top":
        comb((1.05, 0.85), 39, 1.2, (6, 5, 4), 1.4, 0.64, (2, 1, 0, 1, 2, 1))
        W.tube("Inner", [(*S, 0.2), (1.05, 0.72, 0.22), (*J, 0.24)], 0.17, STEEL2, 0.13, SOFT, sm=False)
        W.tube("Inner", [(0.8, 0.44, 0.22), (1.05, 0.72, 0.23), (2.2, 1.55, 0.25)], 0.045, WHITE, 0.16, BOX, cls="Violet")
        W.ball("Inner", (*S, 0.2), 0.245, STEEL2, rows=6, cols=10, sm=False)
        lathe(W, "Outer", (*J, 0), [(0.2, -0.02), (0.34, 0.06), (0.34, 0.4), (0.24, 0.5)], STEEL2, 6, sm=False)      # the wrist's bolt
        lathe(W, "Outer", (*J, 0), [(0.17, 0.4), (0.17, 0.52), (0.1, 0.6)], WHITE, 6, sm=False, cls=True)
    else:
        comb((1.206, -1.363), -31, 0.92, (4, 3), 0.6, 0.49, (0, 2, 1, 1))         # the wrist lies where the first two cells meet
        W.tube("Inner", [(*S, 0.2), (*J, 0.2)], 0.13, STEEL2, 0.11, SOFT, sm=False)
        W.ball("Inner", (*S, 0.2), 0.21, STEEL2, rows=6, cols=10, sm=False)
        lathe(W, "Outer", (*J, 0), [(0.15, 0.0), (0.26, 0.06), (0.26, 0.34), (0.18, 0.42)], STEEL2, 6, sm=False)


def hub(name, c, draw, speed, glow, axis=(0, 0, 1)):
    """an extra on the spine, turning about its own middle"""
    def make(cfg, rmps, extras):
        W = Wing("Top", Pose(0.12, 0.01, 0.001, 0.0).rigid(c), {}, cfg["tint"])
        g, gg = Geo(), Geo()
        draw(W, g, gg)
        p = W.pose(v3(c))
        q = (W.pose(v3(c) + v3(axis)) - p).normalized()
        extras[name] = (g, p, None, "extra")
        extras[name + "Glow"] = (gg, p, name, "glow")
        GLOWS[name] = glow
        SPIN[name] = dict(spin=speed)
        return {name: [round(v, 4) for v in (-q.x, q.z, q.y)]}
    return make


def saucer(W, g, gg):
    c = (0, 0.05, 0.9)
    lathe(W, g, c, [(0.3, -0.34), (0.36, -0.1), (0.97, 0.02), (0.93, 0.1), (0.62, 0.2), (0.5, 0.22)],
          [STEEL, STEEL2, STEEL2, STEEL2, STEEL, STEEL], 18, sm=False)
    lathe(W, gg, c, [(0.46, 0.18), (0.42, 0.34), (0.27, 0.46), (0.1, 0.5)], WHITE, 12, sm=True, cls=True)
    for i in range(9):
        a = 2 * pi * i / 9
        W.box(gg, (0.77 * cos(a), 0.05 + 0.77 * sin(a), c[2] + 0.14), (0.16, 0.16, 0.1), WHITE, math.degrees(a), cls=True)


TIERS["CyberWings"]["extra"] = mount(dock, hub("Saucer", (0, 0.05, 0.9), saucer, 1.4, (96, 255, 156)))


# T10: light bent round a black hole, hot by the hole and cold at the rim
PIVOT["HorizonWings"] = dict(Top=((0.5, 0.15), (2.6, 1.9)), Bottom=((0.45, -0.75), (1.9, -1.9)))
VOID, VOID2 = (20, 14, 38), (62, 34, 120)
HEAT = [(255, 246, 214), (255, 214, 110), (255, 156, 54), (255, 92, 70), (238, 66, 150), (170, 70, 246), (98, 72, 250), (66, 110, 255)]


def claw_setting(W, g, s, top, low):
    """the black hole is set like a stone: a dark plate on the back, a claw above and two below that carry the lower wings"""
    glass = lambda t, a: mixc(VOID2, VOID, 0.2 + 0.7 * t)                                    # noqa: E731
    if s:
        W.tube(g, bez((0.2, -0.3, -0.1), (0.66, -0.76, -0.05), (0.74, -0.84, 0.45), (0.5, -0.6, 1.13), 7), lambda t: 0.2 - 0.12 * t, glass, lambda t: 0.16 - 0.1 * t, BAND, across=(0.707, 0.707, 0))
        cup(W, g, low, 0.27, VOID2)
    else:
        lathe(W, g, (0, -0.34, 0), [(0.68, -0.36), (0.68, 0.0), (0.52, 0.14)], [VOID, VOID2, VOID2], 12, sm=False)
        W.tube(g, bez((0, 0.14, -0.05), (0, 0.98, -0.02), (0, 1.12, 0.5), (0, 0.86, 1.2), 7), lambda t: 0.2 - 0.12 * t, glass, lambda t: 0.16 - 0.1 * t, BAND, across=(1, 0, 0))


@tier("HorizonWings", tint=(40, 16, 90),
      glow={(ly, sg): (255, 196, 84) for ly in ("Top", "Bottom") for sg in ("Inner", "Outer")} | {"Cold": (178, 104, 255)})
def horizon(W):
    def streak(seg, R, a0, a1, w, heat, d, lit=None):
        """matter smeared along its orbit: thick in the middle, a point at both ends, hot on the side of the hole"""
        path = arc((0, 0.05), R, a0, a1, 12, d)
        c0, c1 = HEAT[heat], HEAT[min(7, heat + 1)]
        f = lambda t: 0.015 + w * sin(pi * t ** 0.8) ** 0.75                       # noqa: E731
        W.tube(seg, path, f, lambda t, a: mixc(c1, c0, 0.5 + 0.5 * cos(2 * pi * a)), lambda t: 0.05 + 0.4 * f(t), BAND)
        if lit:
            path = arc((0, 0.05), R - 0.02, a0 + (a1 - a0) * 0.1, a1 - (a1 - a0) * 0.12, 10, d)
            W.tube(seg, path, lambda t: 0.01 + 0.3 * w * sin(pi * t), WHITE, lambda t: 0.09 + 0.42 * f(t), BOX, cls=lit)

    def rib(seg, path, w, f=None):
        """a black glass scythe with a burning edge"""
        f = f or (lambda t: 0.01 + w * (1 - t) ** 0.6 * (0.55 + 0.45 * sin(pi * min(1, t * 1.6))))       # noqa: E731
        W.tube(seg, path, f, lambda t, a: mixc(VOID, VOID2, 0.2 + 0.7 * t), lambda t: 0.06 + 0.35 * f(t), BAND)
        edge = []
        for i in range(9):
            t = 0.04 + 0.92 * i / 8
            e = at(path, min(1, t + 0.02)) - at(path, t - 0.02)
            edge.append(at(path, t) + Vector((-e.y, e.x, 0)).normalized() * f(t))
        W.tube(seg, edge, lambda t: 0.05 * (1 - 0.6 * t), WHITE, 0.06, BOX, cls=True)

    def knuckle(seg, p, r, lit=True):
        """a small dark world over a joint, its own ring of light round it"""
        W.ball(seg, (*p, 0.2), r, VOID, rows=6, cols=10)
        if lit:
            W.ring(seg, (*p, 0.2), r, 0.045, 0.05, WHITE, n=14, sec=BOX, cls=True)

    S, J = PIVOT["HorizonWings"][W.layer]
    if W.layer == "Top":
        rib("Inner", bez((*S, 0.2), (0.9, 1.35, 0.2), (1.7, 1.95, 0.2), (*J, 0.2), 10), 0.4, lambda t: 0.36 - 0.1 * t)
        rib("Inner", rise(bez((S[0] + 0.05, S[1] - 0.1), (1.9, 0.5), (3.4, 0.2), (4.7, -0.9), 10), -0.04), 0.36)
        rib("Outer", rise(bez(J, (3.6, 3.6), (5.0, 5.3), (7.2, 6.3), 10), 0.28), 0.42)
        rib("Outer", rise(bez(J, (4.4, 2.75), (6.0, 2.95), (8.0, 2.2), 10), 0.24), 0.4)
        streak("Inner", 1.95, -44, 74, 0.17, 0, 0.1, True)
        streak("Inner", 2.62, -58, 60, 0.21, 1, 0.08)
        streak("Inner", 3.35, -36, 24, 0.24, 2, 0.04, True)
        streak("Outer", 3.3, 36, 74, 0.22, 2, 0.3)
        streak("Outer", 4.15, 2, 72, 0.28, 3, 0.35, True)
        streak("Outer", 5.02, -8, 62, 0.31, 4, 0.34)
        streak("Outer", 5.95, 6, 60, 0.33, 5, 0.33, "Cold")
        streak("Outer", 6.95, 12, 52, 0.32, 6, 0.32)
        streak("Outer", 7.9, 14, 46, 0.26, 7, 0.3)
        knuckle("Outer", J, 0.42)
        knuckle("Inner", S, 0.38, False)
    else:
        rib("Inner", bez((*S, 0.2), (0.85, -1.15, 0.2), (1.3, -1.6, 0.2), (*J, 0.2), 10), 0.3, lambda t: 0.24 - 0.07 * t)
        rib("Outer", rise(bez(J, (2.7, -2.5), (3.6, -3.1), (4.9, -3.4), 10), 0.26), 0.28)
        streak("Inner", 2.35, -80, -40, 0.17, 1, 0.0, True)
        streak("Outer", 3.05, -80, -32, 0.22, 3, 0.34)
        streak("Outer", 3.85, -76, -30, 0.25, 4, 0.33, "Cold")
        streak("Outer", 4.7, -68, -30, 0.24, 6, 0.31)
        knuckle("Outer", J, 0.33)
        knuckle("Inner", S, 0.27, False)


def blackhole(W, g, gg):
    """the hole, light at its edge, and one unbroken disc of matter from the hole outward; it stops short of the back"""
    c = (0, 0.05, 0.88)
    W.ball(g, c, 0.86, (10, 7, 18), rows=9, cols=14, soft=0.0)
    W.ring(gg, c, 0.875, 0.05, 0.05, WHITE, n=24, sec=BOX, cls=True)
    for i, (q, R, w, h, col) in enumerate(((g, 0.98, 0.18, 0.022, (110, 34, 60)), (gg, 1.3, 0.17, 0.034, WHITE), (g, 1.54, 0.12, 0.046, HEAT[2]), (g, 1.74, 0.1, 0.034, HEAT[4]))):
        W.ring(q, c, R, w, h, col, 15 + i, 165 - i, 14, (14, 74), BOX, sm=False, cls=q is gg)


TIERS["HorizonWings"]["extra"] = mount(claw_setting, hub("HorizonOrb", (0, 0.05, 0.88), blackhole, 0.0, (255, 214, 120)))


# T11: golden harps on marble columns
PIVOT["OlympianWings"] = dict(Top=((0.45, 0.0), (2.6, 2.25)), Bottom=((0.45, -0.75), (1.7, -1.7)))
MARBLE, MARBLE2, AUR, AUR2 = (252, 248, 240), (222, 214, 206), (255, 206, 74), (232, 160, 40)


def plinth(W, g, s, top, low):
    """a stepped marble block on the back, a gold socket on it for each column"""
    if s:
        cup(W, g, top, 0.31, AUR, 12)
        cup(W, g, low, 0.24, AUR, 12)
        return
    z = (top.y + low.y) / 2
    W.plate(g, [(-0.8, z - 0.78), (0.8, z - 0.78), (0.8, z + 0.74), (-0.8, z + 0.74)], -0.36, -0.02, MARBLE2, 0.05)
    W.plate(g, [(-0.72, z - 0.7), (0.72, z - 0.7), (0.72, z + 0.66), (-0.72, z + 0.66)], -0.1, 0.05, AUR, 0.03)
    W.plate(g, [(-0.66, z - 0.64), (0.66, z - 0.64), (0.66, z + 0.6), (-0.66, z + 0.6)], -0.05, 0.13, MARBLE, 0.05)


@tier("OlympianWings", tint=(150, 104, 70), extras=mount(plinth),
      glow={(ly, sg): (255, 246, 206) for ly in ("Top", "Bottom") for sg in ("Inner", "Outer")})
def harps(W):
    def gold(seg, path, w, h=None, **kw):
        W.tube(seg, path, w, lambda t, a: mixc(AUR2, AUR, 0.5 + 0.5 * sin(2 * pi * a)), h, BAND, **kw)

    def strings(seg, top, low, n, t0=0.07, t1=0.93, w=0.032, h=0.16):
        for i in range(n):
            t = t0 + (t1 - t0) * i / (n - 1)
            a, b = at(top, t), at(low, t)
            W.tube(seg, [a, b], w, WHITE, w, BOX, cls=True)
            W.ball(seg, a + (a - b).normalized() * 0.04 + Vector((0, 0, h * (1 - 0.35 * t))), 0.075, AUR, rows=3, cols=6)

    def leaves(seg, path, ts, L, side):
        """laurel, each stem grown out of the frame"""
        for t in ts:
            p, e = at(path, t), (at(path, min(1, t + 0.03)) - at(path, t - 0.03)).normalized()
            n = Vector((-e.y, e.x, 0)) * side
            v = (e * 0.75 + n).normalized()
            W.gem(seg, p - v * 0.04, p + v * (L + 0.1) + Vector((0, 0, 0.08)), 0.27 * L, AUR, 4, 0.42, 0.64, 0.92, 0.0, deep=0.5)

    def column(seg, p0, p1, r0, r1):
        """a fluted shaft with a square base and a scrolled capital"""
        p0, p1 = v3(p0), v3(p1)
        e = (p1 - p0).normalized()
        n = Vector((-e.y, e.x, 0))
        flute = [(c * (1.0 if i % 2 else 0.84), s * (1.0 if i % 2 else 0.84)) for i, (c, s) in enumerate(circle(16))]
        a = math.degrees(math.atan2(e.y, e.x))
        W.tube(seg, [p0 + e * 0.16, p0.lerp(p1, 0.5), p1 - e * 0.04], lambda t: r0 + (r1 - r0) * t, lambda t, q: MARBLE if int(q * 16) % 2 else MARBLE2, sec=flute, sm=False)
        W.box(seg, p0 + e * 0.05, (0.2, r0 * 2.7, r0 * 2.7), MARBLE, a)
        W.box(seg, p0 + e * 0.19, (0.1, r0 * 2.35, r0 * 2.35), AUR, a)
        W.box(seg, p1 - e * 0.02, (0.15, r1 * 3.5, r1 * 2.5), MARBLE, a)
        for s in (1, -1):                           # volutes, solid
            c = p1 - e * 0.2 + n * s * r1 * 1.3
            lathe(W, seg, c, [(r1 * 0.3, -r1 * 1.25), (r1 * 0.72, -r1 * 1.05), (r1 * 0.72, r1 * 1.05), (r1 * 0.3, r1 * 1.25)], AUR, 10, sm=False)

    S, J = (Vector(p) for p in PIVOT["OlympianWings"][W.layer])
    e = (J - S).normalized()
    n = Vector((-e.y, e.x))
    if W.layer == "Top":
        column("Inner", (*(S + e * 0.26), 0.2), (*(J - e * 0.36), 0.2), 0.3, 0.25)
        W.ball("Inner", (*S, 0.2), 0.31, AUR, rows=5, cols=10)
        low = bez((*(S + e * 0.3 - n * 0.2), 0.12), (1.9, -2.4, -0.32), (5.0, -1.6, -0.12), (*(J - e * 0.36 - n * 0.3), 0.12), 14)
        gold("Inner", low, lambda t: 0.17 - 0.05 * t, 0.15)
        strings("Inner", [Vector((*(S + e * 0.2), 0.1)), Vector((*(J - e * 0.3), 0.1))], low, 7, 0.12, 0.86)
        leaves("Inner", low, (0.16, 0.3, 0.44, 0.58), 0.5, -1)
        curve = rise(bez(J, (3.2, 4.6), (5.4, 6.7), (7.2, 5.9), 12), 0.3)
        neck = curl(curve, 0.62, -330, 11, 0.62)
        gold("Outer", neck, lambda t: 0.24 - 0.12 * t, lambda t: 0.2 - 0.08 * t)
        W.ball("Outer", neck[-1], 0.17, AUR, rows=5, cols=8)
        base = rise(bez(J, (4.4, 1.0), (7.0, 1.7), (7.53, 5.12), 14), 0.3)                   # the marble arm runs up to the scroll and closes the harp
        W.tube("Outer", base, lambda t: 0.2 - 0.07 * t, MARBLE, 0.17, SOFT)
        gold("Outer", base, 0.07, 0.24)
        strings("Outer", curve, base, 10, 0.1, 0.92)
        leaves("Outer", curve, (0.24, 0.38, 0.52, 0.66, 0.8), 0.72, 1)
        leaves("Outer", base, (0.3, 0.46, 0.62), 0.6, -1)
        lathe(W, "Outer", (*J, 0), [(0.32, -0.1), (0.42, -0.02), (0.42, 0.44), (0.34, 0.5)], AUR, 12, sm=False)
        W.ball("Outer", (*J, 0.44), 0.26, WHITE, rows=5, cols=8, cls=True)
    else:
        curve = rise(bez(J, (3.1, -1.0), (4.7, -1.7), (5.1, -3.1), 9), 0.26)
        neck = curl(curve, 0.42, -320, 9, 0.6)
        gold("Outer", neck, lambda t: 0.18 - 0.09 * t, lambda t: 0.15 - 0.06 * t)
        W.ball("Outer", neck[-1], 0.12, AUR, rows=4, cols=8)
        base = rise(bez(J, (1.8, -3.3), (3.2, -4.5), (4.62, -3.62), 10), 0.26)
        W.tube("Outer", base, lambda t: 0.15 - 0.05 * t, MARBLE, 0.13, SOFT)
        gold("Outer", base, 0.05, 0.18)
        strings("Outer", curve, base, 7, 0.14, 0.9, h=0.13)
        leaves("Outer", curve, (0.36, 0.56, 0.76), 0.52, 1)
        column("Inner", (*(S + e * 0.2), 0.2), (*(J - e * 0.24), 0.2), 0.2, 0.17)
        W.ball("Inner", (*S, 0.2), 0.24, AUR, rows=5, cols=9)
        lathe(W, "Outer", (*J, 0), [(0.22, -0.04), (0.29, 0.02), (0.29, 0.36), (0.22, 0.42)], AUR, 10, sm=False)


# T12: a stained-glass butterfly with a rose window for a heart
PIVOT["AstralWings"] = dict(Top=((0.45, 0.1), (2.5, 2.15)), Bottom=((0.45, -0.75), (1.7, -1.65)))
ROSE, ROSE2 = (255, 188, 150), (214, 120, 104)
PANES = [(70, 226, 220), (64, 176, 255), (104, 116, 255), (182, 96, 255), (255, 104, 206), (255, 142, 128), (255, 206, 104)]


def window_frame(W, g, s, top, low):
    """a rose-gold plate on the back with arms to the four shoulders and the axle the rose window turns on"""
    if s:
        return pylons(W, g, top, low, 0.27, ROSE2, ROSE, 0.15, 0.2, -0.05)
    lathe(W, g, (0, -0.12, 0), [(0.62, -0.36), (0.68, -0.3), (0.68, -0.02), (0.56, 0.05)], ROSE2, 14, sm=False)
    lathe(W, g, (0, 0.15, 0), [(0.38, -0.1), (0.36, 0.26), (0.23, 0.46), (0.22, 1.2)], ROSE, 12, sm=False)


@tier("AstralWings", tint=(40, 60, 150),
      glow={(ly, sg): (255, 250, 238) for ly in ("Top", "Bottom") for sg in ("Inner", "Outer")} | {"Glass": WHITE})
def cathedral(W):
    def lead(seg, path, w, h=0.12):
        W.tube(seg, path, w, lambda t, a: mixc(ROSE2, ROSE, 0.5 + 0.5 * sin(2 * pi * a)), h, BAND)

    def window(seg, A, B, over, cells, hue, node=True):
        """panes between two leads A and B, closed by a pointed arch that stands `over` past their ends"""
        dA, dB = at(A, 1) - at(A, 0.9), at(B, 1) - at(B, 0.9)
        tip = (A[-1] + B[-1]) / 2 + (dA.normalized() + dB.normalized()).normalized() * over
        def edge(v):                                # the arch: two arcs that meet in the tip
            k = 1 - abs(2 * v - 1)
            e = A[-1].lerp(B[-1], v)
            a = A[-1] if v < 0.5 else B[-1]
            return a.lerp(tip, k) + (e - a.lerp(tip, k)) * -0.32 * sin(pi * k)
        n = len(cells) - 1
        for i in range(n):
            u0, u1 = cells[i], cells[i + 1]
            c0, c1 = PANES[(hue + i) % 7], PANES[(hue + i + 1) % 7]
            last = i == n - 1
            def pane(u, v, u0=u0, u1=u1, last=last):
                p0 = at(A, u0).lerp(at(B, u0), v)
                p1 = edge(v) if last else at(A, u1).lerp(at(B, u1), v)
                return p0.lerp(p1, u) + Vector((0, 0, 0.1 * sin(pi * v)))
            W.sheet(seg, pane, 2, 5, 0.06, lambda u, v, c0=c0, c1=c1: mixc(mixc(c0, c1, u), WHITE, 0.34 * sin(pi * v) * sin(pi * u)), cls="Glass")
            if i:                                   # the bar between two panes, a light on its middle
                W.tube(seg, [v3(pane(0, q / 4)) for q in range(5)], 0.05, ROSE, 0.1, BOX, sm=False)
                if node:
                    W.star(seg, v3(pane(0, 0.5)), 0.17, WHITE, 0.4, 0.36, 90, 4, cls=True)
        lead(seg, [v3(edge(q / 8)) for q in range(9)], 0.085, 0.13)
        t = (tip - (A[-1] + B[-1]) / 2).normalized()
        W.gem(seg, tip - t * 0.16, tip + t * 0.42, 0.13, WHITE, 4, 0.3, 0.6, 1.0, cls=True)

    def collar(seg, c, R, w, h, n):
        """the joint: a rose-gold ring with a floor in it, a star of light on the floor"""
        lathe(W, seg, (c[0], c[1], 0), [(R * 0.8, 0.2 - h), (R + w, 0.2 - h * 0.6), (R + w, 0.2 + h), (R - w, 0.2 + h), (R - w, 0.2 + h * 0.4)], [ROSE2, ROSE2, ROSE, ROSE2, ROSE2], n, sm=False)
        W.star(seg, (c[0], c[1], 0.2 + h * 0.4), R * 0.84, WHITE, 0.45, h * 2.2, 90, 8, cls=True)

    S, J = PIVOT["AstralWings"][W.layer]
    wall = lambda p, r: Vector(J) + (Vector(p) - Vector(J)).normalized() * r                # noqa: E731
    if W.layer == "Top":
        arm = bez((*S, 0.2), (0.7, 1.05, 0.2), (1.5, 1.9, 0.2), (*J, 0.12), 8)
        r0, r1, r2, r3b = (rise(bez(wall(b, 0.4), b, c, e, 7), *d) for b, c, e, d in (                     # r3b: the Outer's own edge over r3
            ((2.9, 4.4), (4.4, 6.3), (6.3, 6.9), (0.32,)), ((4.0, 3.9), (5.8, 4.8), (7.6, 4.7), (0.3,)), ((4.1, 2.8), (5.8, 2.7), (7.2, 1.9), (0.3, 0.36)),
            ((3.6, 1.75), (4.85, 1.2), (5.75, 0.0), (0.32, 0.5))))
        r3 = rise(bez(at(arm, 0.8), (3.4, 1.6), (4.75, 1.05), (5.6, -0.15), 7), -0.18)
        r4 = rise(bez(at(arm, 0.4), (2.4, 0.4), (3.4, -0.4), (3.9, -1.5), 7), -0.12)
        r5 = rise(bez(S, (1.0, -0.6), (1.4, -1.3), (1.5, -2.2), 7), -0.14)
        window("Outer", r0, r1, 1.25, (0.05, 0.42, 0.7, 1), 0)
        window("Outer", r1, r2, 1.15, (0.05, 0.42, 0.7, 1), 1)
        window("Outer", r2, r3b, 0.9, (0.06, 0.55, 1), 2)
        window("Inner", r3, r4, 0.9, (0.04, 0.5, 1), 3)
        window("Inner", r4, r5, 0.8, (0.04, 0.5, 1), 4)
        for r, w in ((r0, 0.15), (r1, 0.1), (r2, 0.1), (r3b, 0.085)):
            lead("Outer", r, lambda t, w=w: w * (1 - 0.3 * t), 0.14)
        for r in (r3, r4, r5):
            lead("Inner", r, lambda t: 0.1 * (1 - 0.3 * t), 0.13)
        lead("Inner", arm, lambda t: 0.24 - 0.06 * t, lambda t: 0.2 - 0.07 * t)
        W.ball("Inner", (*S, 0.2), 0.27, ROSE, rows=5, cols=9)
        collar("Outer", J, 0.4, 0.1, 0.22, 12)
    else:
        arm = bez((*S, 0.2), (0.8, -1.0, 0.2), (1.2, -1.4, 0.2), (*J, 0.15), 5)
        r0 = rise(bez(wall((2.9, -1.2), 0.24), (2.9, -1.2), (4.0, -1.5), (4.7, -2.4), 7), 0.28, 0.36)
        r1 = rise(bez(wall((2.4, -2.2), 0.24), (2.4, -2.2), (3.1, -3.1), (3.3, -4.0), 7), 0.28, 0.46)
        r1b = rise(bez(at(arm, 0.85), (2.3, -2.3), (2.95, -3.1), (3.1, -3.95), 7), 0.05, -0.06)
        r2 = rise(bez(at(arm, 0.35), (1.3, -2.0), (1.6, -3.0), (1.5, -4.0), 7), 0.08, 0.0)
        window("Outer", r0, r1, 1.0, (0.05, 0.52, 1), 5)
        window("Inner", r1b, r2, 1.1, (0.05, 0.58, 1), 0)
        for r in (r0, r1):
            lead("Outer", r, lambda t: 0.1 * (1 - 0.3 * t), 0.12)
        lead("Inner", r1b, 0.075, 0.11)
        lead("Inner", r2, 0.08, 0.11)
        lead("Inner", arm, 0.15, lambda t: 0.14 - 0.04 * t)
        W.ball("Inner", (*S, 0.2), 0.24, ROSE, rows=5, cols=9)
        collar("Outer", J, 0.24, 0.07, 0.17, 10)


def rose_window(W, g, gg):
    c = Vector((0, 0.15, 1.12))
    W.ring(g, c, 1.17, 0.1, 0.12, ROSE, n=24, sec=SOFT, sm=False)
    W.ring(g, c, 0.46, 0.07, 0.11, ROSE, n=16, sec=SOFT, sm=False)
    lathe(W, g, (c.x, c.y, 0), [(0.42, c.z - 0.06), (0.42, c.z + 0.02)], ROSE2, 16, sm=False)      # the floor under the star: it turns on the axle
    for i in range(10):
        a = 2 * pi * i / 10
        o = lambda r, b: c + Vector((r * cos(a + b), r * sin(a + b), 0))         # noqa: E731
        W.tube(g, [o(0.45, 0), o(1.13, 0)], 0.05, ROSE2, 0.09, BOX, sm=False)
        W.plate(g, [o(0.48, 0.07), o(0.78, 0.03), o(1.09, 0.09), o(1.12, pi / 10), o(1.09, pi / 5 - 0.09), o(0.78, pi / 5 - 0.03), o(0.48, pi / 5 - 0.07)],
                c.z - 0.03, c.z + 0.03, PANES[i % 7], 0.0)
        W.ball(gg, o(1.17, 0) + Vector((0, 0, 0.12)), 0.075, WHITE, rows=3, cols=6, cls=True)
    W.star(gg, c + Vector((0, 0, 0.03)), 0.42, WHITE, 0.5, 0.36, 90, 8, cls=True)


TIERS["AstralWings"]["extra"] = mount(window_frame, hub("RoseWindow", (0, 0.15, 1.12), rose_window, 0.35, (255, 250, 238)))


# ------------------------------------------------------------------------------------------------ build

# lower wings turned up and made smaller, so that nobody's wings stand in the floor of the hub (3.2 under the torso)
LOW = dict(FeatherStarter=(6, 1), PrismFeathers=(13, 0.86), ThunderWings=(18, 0.83), AeroJets=(9, 0.95), GalaxyWings=(20, 0.83), MagmaWings=(16, 0.83),
           SaturnWings=(9, 0.95), CyberWings=(5, 0.96), HorizonWings=(15, 0.82), OlympianWings=(9, 0.95), AstralWings=(24, 0.76))
POSES = dict(Top=Pose(0.14, 8, 2.6, 0.06), Bottom=Pose(0.1, 10, 3.2, 0.1), Mid=Pose(0.5, 14, 3.0, 0.05))


def build_wing(cfg, rmps, layer, side, k, geos, pivots):
    W = Wing(layer, POSES[layer], geos, cfg["tint"], cfg.get("lift", 0.45))
    cfg["make"](W)
    for seg, p in zip(("Inner", "Outer"), PIVOT[cfg["id"]][layer]):
        geos.setdefault((layer, seg, side, False), Geo())
        pivots[(layer, seg, side)] = W.pose((p[0], p[1], 0.2))


def mirror_geo(g):
    m = Geo()
    m.v = [Vector((-p.x, p.y, p.z)) for p in g.v]
    m.f, m.c, m.uv = ([list(reversed(q)) for q in x] for x in (g.f, g.c, g.uv))
    m.s, m.p = list(g.s), list(g.p)
    return m


make_flat = vw.make_obj


def make_obj(name, geo, pivot, mat):
    ob = make_flat(name, geo, pivot, mat)
    if geo.s:
        ob.data.polygons.foreach_set("use_smooth", geo.s)
    PIECES[name] = geo.p
    return ob


# ------------------------------------------------------------------------------------------------ does every piece hold?
# A wing is many closed pieces on a few rigid bodies: Mount, Inner, Outer and what turns. attached() fails the build when a
# piece floats, when it only touches at a corner, when a joint lets go in one of the game's poses, or when skins z-fight.

TOL = 0.02                                      # two skins this near and face to face touch
HOLD = (0.03, 0.012, 0.1)                       # a hold covers this share of the smaller skin, but at least / at most so many square studs
JOINT = 0.12                                    # what a shoulder, a wrist or an axle keeps in touch in every pose
PIECES = {}                                     # part name -> its closed pieces (Geo.p)
DRAFT = False                                   # print the faults, build all the same
RAYS = [Vector(v).normalized() for v in ((0.5313, 0.2171, 0.8189), (-0.713, 0.571, -0.407))]
AXES = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))                                       # Blender -> torso


class Bit:
    """one closed piece: its skin as small samples (middle, normal, area) and as a tree"""
    def __init__(self, name, part, V, T, h=0.09):
        self.name, self.part, self.V, self.T = name, part, V, T
        tri = V[T]
        while True:                                 # halve the longest edges until every sample is small
            e = np.linalg.norm(tri - np.roll(tri, -1, 1), axis=2)
            k, big = e.argmax(1), e.max(1) > h
            if not big.any():
                break
            a, k = tri[big], k[big]
            r = np.arange(len(a))
            p, q, o = a[r, k], a[r, (k + 1) % 3], a[r, (k + 2) % 3]
            m = (p + q) / 2
            tri = np.concatenate([tri[~big], np.stack([p, m, o], 1), np.stack([m, q, o], 1)])
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        A = np.linalg.norm(n, axis=1) / 2
        ok = A > 1e-10
        self.P, self.N, self.A = tri.mean(1)[ok], n[ok] / (2 * A[ok, None]), A[ok]
        self.lo, self.hi, self.area = V.min(0), V.max(0), float(A.sum())
        self.tree = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(int(i) for i in t) for t in T])

    def inside(self, p):
        for d in RAYS:                              # an odd number of skins on the way out, both ways
            k, o = 0, p
            while k < 64:
                q = self.tree.ray_cast(o, d)[0]
                if q is None:
                    break
                k, o = k + 1, q + d * 1e-5
            if k % 2 == 0:
                return False
        return True


def holes(b):
    """edges of a piece that no second face closes"""
    ids, n = {}, {}
    v = [ids.setdefault(tuple(p), len(ids)) for p in np.round(b.V, 4)]
    for t in b.T:
        for i, j in ((0, 1), (1, 2), (2, 0)):
            a, c = v[t[i]], v[t[j]]
            if a != c:
                n[min(a, c), max(a, c)] = n.get((min(a, c), max(a, c)), 0) + (1 if a < c else -1)
    return sum(k != 0 for k in n.values())


def rub(a, b, M=None):
    """how much of a's skin (put in place by M) lies inside b or flat on it"""
    P, N = a.P, a.N
    if M is not None:
        R, t = np.array(M.to_3x3()), np.array(M.translation)
        P, N = P @ R.T + t, N @ R.T
    s = 0.0
    for i in np.flatnonzero(np.all((P > b.lo - TOL) & (P < b.hi + TOL), axis=1)):
        p = Vector(P[i])
        q, n, _, d = b.tree.find_nearest(p)
        if d < TOL and n.dot(Vector(N[i])) < -0.7 or b.inside(p):
            s += a.A[i]
    return s


def hold(a, b, M=None):
    return max(rub(a, b, M), rub(b, a, M.inverted() if M is not None else None))


def need(a, b):
    return min(HOLD[2], max(HOLD[1], HOLD[0] * min(a.area, b.area)))


def gap(a, b):
    g = 9e9
    for p, q in ((a, b), (b, a)):
        pts = np.concatenate([p.P, p.V])
        far = np.linalg.norm(pts - np.clip(pts, q.lo, q.hi), axis=1)
        for i in np.argsort(far):
            if far[i] >= g:
                break
            g = min(g, q.tree.find_nearest(Vector(pts[i]))[3])
    return g


def crossing(a, V, tree, b):
    """where the skins of a (its corners now at V, tree over them) and b cut each other: [(middle, length)]"""
    pairs = tree.overlap(b.tree)
    if not pairs:
        return []
    pairs = np.array(pairs)
    X, Y = V[a.T[pairs[:, 0]]], b.V[b.T[pairs[:, 1]]]
    lo, hi = np.full(len(X), -9e9), np.full(len(X), 9e9)
    nx, ny = (np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) for t in (X, Y))
    D = np.cross(nx, ny)
    L = np.linalg.norm(D, axis=1)
    ok = L > 1e-12
    D[ok] /= L[ok, None]
    pt = np.zeros_like(D)
    for t, n, o in ((X, ny, Y), (Y, nx, X)):        # the share of the common line inside each triangle
        h = np.einsum("kij,kj->ki", t - o[:, :1], n)
        a0, a1 = np.full(len(X), 9e9), np.full(len(X), -9e9)
        for i in range(3):
            j = (i + 1) % 3
            cut = (h[:, i] > 0) != (h[:, j] > 0)
            u = h[:, i] / np.where(np.abs(h[:, i] - h[:, j]) < 1e-12, 1e-12, h[:, i] - h[:, j])
            q = t[:, i] + u[:, None] * (t[:, j] - t[:, i])
            s = np.einsum("ij,ij->i", q, D)
            pt[cut] = q[cut]
            a0[cut], a1[cut] = np.minimum(a0, s)[cut], np.maximum(a1, s)[cut]
        lo, hi = np.maximum(lo, a0), np.minimum(hi, a1)
    ok &= hi - lo > 1e-6
    mid = pt + (((lo + hi) / 2 - np.einsum("ij,ij->i", pt, D))[:, None]) * D
    return [(Vector(mid[i]), float(hi[i] - lo[i])) for i in np.flatnonzero(ok)]


# the wing animator's poses ------------------------------------------------------------------------

BEAT = dict(FeatherStarter=("feather", 30, 24), PrismFeathers=("feather", 31, 24), ThunderWings=("feather", 32, 24), AeroJets=("jet", 14, 18),
            LunarShards=("crystal", 20, 18), GalaxyWings=("feather", 35, 26), MagmaWings=("crystal", 22, 18), SaturnWings=("crystal", 24, 20),
            CyberWings=("jet", 16, 18), HorizonWings=("crystal", 24, 20), OlympianWings=("feather", 36, 26), AstralWings=("crystal", 24, 20))


FOLD = dict(SaturnWings=18, CyberWings=26, HorizonWings=26, AstralWings=26)       # WingMotion's STYLE.fold, 50 for the others: how far back an arm goes
RISE = dict(LunarShards=16, HorizonWings=12)                                      # and STYLE.rise: how high a pose lifts it, but for the fall
FILMS = ("falling", "on the back", "struggle", "slam", "train", "stroke")          # the fall, and the blows of a launch and of Flap Training (over in 0.2 s)


def beats(tid):
    """eight moments of the wing beat as ((flap, sweep, twist) of the Inner, the same of the Outer): WingMotion's beatOf"""
    kind, half, sink = BEAT[tid]
    D = 0.38
    beat = lambda p: cos(pi * p / D) if p < D else -cos(pi * (p - D) / (1 - D))            # noqa: E731
    up = lambda p: 0.0 if p < D else sin(pi * (p - D) / (1 - D))                            # noqa: E731
    ease = lambda u: u * u * (3 - 2 * u)                                                    # noqa: E731
    lift = lambda p: ease(p / 0.35) if p < 0.35 else 1 - ease((p - 0.35) / 0.65)            # noqa: E731
    for i in range(8):
        p = i / 8
        if kind == "jet":
            yield (half * beat(p) - sink, 12 * max(0, 1 - p / 0.12), 0), (0.4 * half * beat((p - 0.1) % 1), 0, 0)
        elif kind == "crystal":
            a, b = lift(p), lift((p - 0.2) % 1)
            yield (half * (2 * a - 1) - sink, -6 * a, 0), (0.6 * half * (2 * b - 1), -6 * b, 0)
        else:
            q, t = (p - 0.12) % 1, -8 * sin(pi * p / D) if p < D else 12 * up(p)
            yield (half * beat(p) - sink, 10 * up(p), t), (0.55 * half * beat(q) - 22 * up(q), 16 * up((p - 0.08) % 1), t / 2)


def moves(tid, amp=1.0, side=1):
    """[(name, Inner, Outer)] with (flap, sweep, beat, twist) in degrees: the ends of every pose in WingMotion's target(), as
    they are and with the springs' overshoot (1.13, 1.23), and the beat on top of the flying ones. amp: the lower wings move
    less, only their arms sweep back as far; side: the same list for the wing on the other side (-1), which a bank or a turn
    moves the other way"""
    kind, sides, high = BEAT[tid][0], (-side, side), lambda n, f: f if n in ("falling", "on the back", "struggle") else min(f, RISE.get(tid, 90))
    out = []
    for k in (-1, 1):
        for b in sides:
            out += [("idle", (4 * k, 10 * b), (2 * k, 4 * b)), ("walk", (5 * k, 6 + 14 * b), (3 * k, 3 + 6 * b)), ("hop", (20 + 4 * k, -8 + 10 * b), (10, 4)),
                    ("falling", (6 + 5 * k, 32 + 8 * b), (20 * k, 10)), ("on the back", (28 + 6 * k, -22 + 6 * b), (20 + 18 * k, -10))]
        out += [("hover", (4 + 8 * k, 0), (4 * k, 2)), ("ride", (-6 + 3 * k, 50), (6 + 2 * k, 22)), ("charge", (15 + 3 * k, -10), (4 + 2 * k, 8)), ("ruffle", (18 * k, 0), (0, 0))]
    out += [("flare", (22, -25), (10, -6)), ("lie", (0, 8), (-4, 0)), ("struggle", (6, 45), (35, 10)), ("slam", (-45, 20), (14, 12)), ("open", (10, 25), (-8, 10)), ("squat", (18, -12), (6, 10)),
            ("train", (-61, 27), (19, 12)), ("stroke", (-81, 36), (25, 12))]        # the slam at State.TrainAmp 1.35 (Flap Training) and 1.8 (the upgrade film)
    out = [(n, (high(n, i[0]), i[1]), e) for n, i, e in out]
    out = [("rest", (0, 0, 0, 0), (0, 0, 0, 0))] + [(n, (i[0] * o * amp, i[1] * o, 0, 0), (*(q * u * amp for q in e), 0, 0)) for n, i, e in out for o, u in ((1, 1), (1.13, 1.23))]
    for c in (-1, 0, 1):                            # climb: gliding down, level, up
        for b in sides:                             # and the bank
            s = 22 + 15 * max(0, -c) - 8 * max(0, c)
            i, e = {"jet": ((8 + 14 * b, 14 + 18 * max(0, -c) - 10 * max(0, c)), (10 * b, 4)), "crystal": ((4 + 10 * b, 20), (2, 4))}.get(kind, ((8 + 12 * b + 6 * c, s), (4, 6)))
            i = (high("", i[0]), i[1])
            sink = BEAT[tid][2]
            out.append(("glide", (i[0] * amp, i[1], -sink * amp, 0), (e[0] * amp, e[1] * amp, 0, 0)))
            out += [("beat", (i[0] * amp, i[1] + p[1], p[0] * amp, p[2]), (e[0] * amp, e[1] * amp + q[1], q[0] * amp, q[2])) for p, q in beats(tid)]
    return [(n, (i[0], min(i[1], FOLD.get(tid, 50)), *i[2:]), e) for n, i, e in out]


def turned(side, move, pivot):
    """WingMotion's joint turn (torso axes) about the pivot, in Blender"""
    f, s, b, t = (rad(v) for v in move)
    R = Matrix.Rotation(-side * s, 3, "Y") @ Matrix.Rotation(side * f, 3, "Z")
    if b or t:                                      # the beat goes round the line of flight
        R = Matrix.Rotation(side * b, 3, Vector((0, -sin(rad(55)), cos(rad(55))))) @ R @ Matrix.Rotation(t, 3, "X")
    R = (AXES.transposed() @ R @ AXES).to_4x4()
    return Matrix.Translation(pivot) @ R @ Matrix.Translation(-pivot)


def bodies(parts):
    """rigid body -> its pieces; a glow part moves with the part it lights"""
    out = {}
    for p in parts:
        me = p["ob"].data
        me.calc_loop_triangles()
        nv, nt = len(me.vertices), len(me.loop_triangles)
        V, T, F = np.empty(nv * 3), np.empty(nt * 3, np.int32), np.empty(nt, np.int32)
        me.vertices.foreach_get("co", V)
        me.loop_triangles.foreach_get("vertices", T)
        me.loop_triangles.foreach_get("polygon_index", F)
        V, T = V.reshape(nv, 3) + np.array(p["ob"].location), T.reshape(nt, 3)
        for f0, f1, name in PIECES[p["name"]]:
            t = T[(F >= f0) & (F < f1)]
            ids, inv = np.unique(t, return_inverse=True)
            out.setdefault(p["parent"] if p["kind"] == "glow" else p["name"], []).append(Bit(name, p["name"], V[ids], inv.reshape(-1, 3)))
    return out


def groups(n, edges):
    par = list(range(n))

    def root(i):
        while par[i] != i:
            i = par[i]
        return i
    for i, j in edges:
        par[root(i)] = root(j)
    out = {}
    for i in range(n):
        out.setdefault(root(i), []).append(i)
    return list(out.values())


def at_rest(bits):
    """the pieces of one rigid body: groups that float [(names, gap, nearest)] and groups that hold by a corner only [(names, share of the hold they need)]"""
    n, soft, firm, best = len(bits), [], [], [0.0] * len(bits)
    for i in range(n):
        for j in range(i + 1, n):
            a, b = bits[i], bits[j]
            if np.any(a.lo > b.hi + TOL) or np.any(b.lo > a.hi + TOL):
                continue
            r = hold(a, b) / need(a, b)
            if r > 0:
                soft.append((i, j))
                best[i], best[j] = max(best[i], r), max(best[j], r)
            if r >= 1:
                firm.append((i, j))
    size = lambda g: -sum(bits[i].area for i in g)                                           # noqa: E731
    names = lambda g: sorted({bits[i].name for i in g})                                      # noqa: E731
    free, held = sorted(groups(n, soft), key=size)[1:], sorted(groups(n, firm), key=size)[1:]
    loose = {i for g in free for i in g}
    return ([(len(g), names(g), *min((gap(bits[i], bits[j]), bits[j].name) for i in g for j in range(n) if j not in g)) for g in free],
            [(len(g), names(g), max(best[i] for i in g)) for g in held if not loose & set(g)])


def grip(A, C, M=None):
    return sum(hold(a, c, M) for a in A for c in C)


def cuts(A, C, M, o, zone):
    """how far the pieces A and C cut through each other away from the joint at o: {(a, c): length}"""
    out = {}
    for a in A:
        V, tree = a.V, a.tree
        if M is not None:
            V, tree = V @ np.array(M.to_3x3()).T + np.array(M.translation), None
        lo, hi = V.min(0), V.max(0)
        for c in C:
            if np.any(lo > c.hi) or np.any(hi < c.lo):
                continue
            tree = tree or BVHTree.FromPolygons([tuple(v) for v in V], [tuple(int(i) for i in t) for t in a.T])
            s = sum(q for m, q in crossing(a, V, tree, c) if (m - o).length > zone)
            if s > 0.05:
                k = (a.name, c.name)
                out[k] = out.get(k, 0) + s
    return out


def meet(tid, info, B):
    """how far the left and the right wing cut through each other in every pose, a stud from the middle of the back outward: {(in play, layer): (length, pose, pieces)}"""
    out, at0 = {}, {n: p["ob"].location.copy() for n, p in info.items()}
    for ly in ("Top", "Bottom"):
        amp, segs, seen = 0.75 if ly == "Bottom" else 1.0, [ly + s for s in ("Inner", "Outer")], set()
        load = {s + d: B[s + d] + [b for n in SPIN if info[n]["parent"] == s + d for b in B[n]] for s in segs for d in "LR"}
        mid = (at0[segs[0] + "L"] + at0[segs[0] + "R"]) / 2
        for (name, *left), (_, *right) in zip(moves(tid, amp, -1), moves(tid, amp, 1)):
            k = tuple(round(v, 1) for m in left + right for v in m)
            if k in seen:
                continue
            seen.add(k)
            M = {}
            for d, side, m in (("L", -1, left), ("R", 1, right)):
                M[segs[0] + d] = turned(side, m[0], at0[segs[0] + d])
                M[segs[1] + d] = M[segs[0] + d] @ turned(side, m[1], at0[segs[1] + d])
            hit = {}
            for x in segs:
                for y in segs:
                    N = M[y + "R"].inverted()
                    for (a, c), v in cuts(load[x + "L"], load[y + "R"], N @ M[x + "L"], N @ mid, 1.0).items():
                        hit["%s %s | %s %s" % (x, a, y, c)] = v
            k, v = (name not in FILMS, ly), sum(hit.values())
            if v > out.get(k, (0,))[0]:
                out[k] = (v, "%s %s" % (name, tuple(round(q) for m in left + right for q in m[:3])), max(hit, key=hit.get))
    return out


def flicker(tid, B):
    """prints the pieces whose skins lie in one plane, face the same way and overlap: the game would draw them flickering"""
    planes, found = {}, {}
    for b in (b for bits in B.values() for b in bits):
        X = b.V[b.T]
        n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])
        L = np.linalg.norm(n, axis=1)
        for i in np.flatnonzero(L > 1e-9):
            m = n[i] / L[i]
            for k in (0, 1):                        # planes less than 0.01 apart share one of their two slots
                planes.setdefault((*np.round(m, 3), math.floor(m @ X[i, 0] * 100) + k), []).append((b, X[i], m))
    for g in planes.values():
        m = g[0][2]
        e = np.cross(m, (1, 0, 0) if abs(m[0]) < 0.9 else (0, 1, 0))
        E = np.stack([e, np.cross(m, e)], 1) / np.linalg.norm(e)
        Q = np.stack([x for _, x, _ in g]) @ E
        lo, hi = Q.min(1) + 1e-3, Q.max(1)
        for i, j in np.argwhere(np.triu(np.all((lo[:, None] < hi) & (lo < hi[:, None]), axis=2), 1)):
            q = clip(Q[i].tolist(), Q[j].tolist())
            a = sum(u[0] * v[1] - v[0] * u[1] for u, v in zip(q, q[1:] + q[:1])) / 2
            if a < 1e-3:
                continue
            c = E @ np.mean(q, 0) + m * (m @ g[i][1][0])
            if abs(g[i][2] @ (g[i][1][0] - c) - g[j][2] @ (g[j][1][0] - c)) < 0.01:
                k = tuple(sorted("%s %s" % (g[x][0].part, g[x][0].name) for x in (i, j)))
                found[k] = max(found.get(k, (0,)), (round(a, 4), [round(v, 2) for v in c]))
    print("ZFIGHT %s: %s (%d overlaps)" % (tid, "FAIL" if found else "PASS", len(found)))
    for k, (a, c) in sorted(found.items(), key=lambda t: -t[1][0])[:12]:
        print("ZFIGHT  ", " x ".join(k), "area", a, "at", c)
    return not found


def attached(tid, parts, B):
    """prints what holds and what does not; stops the build on a fault"""
    info = {p["name"]: p for p in parts}
    bad, count, say = [], [0, 0, 0], lambda *a: print("HOLD", tid, *a)                       # noqa: E731
    for name, bits in B.items():
        free, weak = at_rest(bits)
        count = [count[0] + len(bits), count[1] + sum(g[0] for g in free), count[2] + sum(g[0] for g in weak)]
        bad += ["%s: %d open edges in %s" % (name, holes(b), b.name) for b in bits if holes(b)]
        bad += ["%s: %d floating, %.3f from %s: %s" % (name, k, d, o, "; ".join(w)[:200]) for k, w, d, o in free]
        bad += ["%s: %d held by a corner, %.0f %% of what it needs: %s" % (name, k, 100 * r, "; ".join(w)[:200]) for k, w, r in weak]
    say("pieces %d, floating %d, held by a corner %d" % tuple(count))

    boxes = []                                      # the avatar's back
    for c, h in ((vw.UT, (1.0, 0.5, 0.8)), (vw.UT + Vector((0, 0, -1.0)), (1.0, 0.5, 0.2))):
        V = np.array([[c[i] + s[i] * h[i] for i in range(3)] for s in [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]])
        boxes.append(Bit("the back", "torso", V, np.array([(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)])))
    spine = [b for n, q in B.items() if info[n]["kind"] == "extra" and not info[n]["parent"] for b in q]
    heart = [b for n in SPIN if not info[n]["parent"] for b in B[n]]                         # the wheel that turns on the spine
    least = {"back": (grip(B.get("Mount", []), boxes), "rest")}
    near = lambda bits, p, r=1.9 if tid == "AeroJets" else 0.7: [b for b in bits if np.linalg.norm(np.clip(p, b.lo, b.hi) - np.array(p)) < r]      # noqa: E731
    through = {}
    for name, bits in B.items():                    # shoulders and wrists in every pose
        p = info[name]
        if p["kind"] != "segment" or p["side"] == "R":          # the right wing is the mirror image and so are its poses
            continue
        o, inner, low = p["ob"].location.copy(), "Inner" in name, p["layer"] == "Bottom"
        base, seen = spine + boxes if inner else B[p["parent"]], set()
        A, C = near(bits, o), near(base, o)
        load = bits + [b for n in SPIN if info[n]["parent"] == name for b in B[n]]
        for pose, i, e in moves(tid, 0.75 if low else 1.0):
            m = tuple(round(v, 1) for v in (i if inner else e))
            if m in seen:
                continue
            seen.add(m)
            M = turned(-1, m, o)
            g = grip(A, C, M)
            if g < least.get(name, (9e9,))[0]:
                least[name] = (g, "%s %s" % (pose, m))
            for k, v in cuts(load, heart if inner else base, M, o, 0.6 if low or inner else 0.8).items():
                k = (pose not in FILMS, name) + k
                if v > through.get(k, (0,))[0]:
                    through[k] = (v, "%s %s" % (pose, m))
    for name in SPIN:                               # what turns, on its axle at twelve angles
        p = info[name]
        if (p["parent"] or "L")[-1] == "R":
            continue
        o, kin = p["ob"].location.copy(), [n for n in SPIN if n != name and info[n]["parent"] == p["parent"] and (info[n]["ob"].location - p["ob"].location).length < 0.01]
        axis, runs = AXES.transposed() @ Vector(p.get("spin_axis_torso", (0, 0, 1))), {}
        for i in range(12):
            M = Matrix.Translation(o) @ Matrix.Rotation(rad(30 * i + 7 * (i > 0)), 4, axis) @ Matrix.Translation(-o)
            on = B[p["parent"]] if p["parent"] else B.get("Mount", []) + boxes
            for k, base in ((name, on), (name + " on " + ",".join(kin), [b for n in kin for b in B[n]])):
                if base:
                    g = grip(B[name], base, M)
                    if g < least.get(k, (9e9,))[0]:
                        least[k] = (g, "%d deg" % (30 * i))
            if not SPIN[name]["spin"]:
                break
            for other in B:                         # a round bearing cuts about the same length at every angle, an obstacle does not
                if other != name and other not in kin and other[-1:] != "R":
                    for j, b in enumerate(B[name]):
                        for k, v in cuts([b], B[other], M, o, 0.0).items():
                            runs.setdefault((j, other, *k), [0.0] * 12)[i] = v
        bad += ["%s runs into %s, %.2f to %.2f studs: %s | %s" % (name, k[1], min(v), max(v), *k[2:]) for k, v in runs.items() if max(v) - min(v) > 0.15 + 0.4 * min(v)]
    bad += ["%s lets go: %.3f of %.2f square studs in %s" % (k, v, JOINT, w) for k, (v, w) in least.items() if v < JOINT and " on " not in k and not any(
        q[0] >= JOINT and least[q2.split(" on ")[1].split(",")[0]][0] >= JOINT for q2, q in least.items() if q2.startswith(k + " on "))]
    say("least hold in any pose:", ", ".join("%s %.2f (%s)" % (k, v, w) for k, (v, w) in least.items()))
    for play in (True, False):
        for (_, name, a, c), (v, w) in sorted(((k, v) for k, v in through.items() if k[0] == play), key=lambda t: -t[1][0])[:6]:
            say("  %s: %s cuts %.2f studs through in %s: %s | %s" % ("in play" if play else "in the fall or a blow", name, v, w, a, c))
    for (play, ly), (v, w, who) in meet(tid, info, B).items():
        say("  %s: the two %s wings cut %.2f studs through each other in %s: %s" % ("in play" if play else "in the fall or a blow", ly, v, w, who))
        if play and v > 0.3:
            bad.append("the two %s wings run through each other, %.2f studs in %s: %s" % (ly, v, w, who))
    names = list(B)
    for i, x in enumerate(names):                   # at rest: what goes through a piece of another body, away from the joints
        for y in names[i + 1:]:
            if x[-1:] == "R" and y[-1:] == "R":
                continue
            js = [info[n]["ob"].location for n in (x, y) if info[n]["kind"] == "segment"] or [Vector((0, 0, 0))]
            r = sum((cuts([a], [c], None, js[-1], 0.0) or {(a.name, c.name): 0})[(a.name, c.name)] for a in B[x] for c in B[y]
                    if not any((Vector(np.clip(j, a.lo, a.hi)) - j).length < 0.45 and (Vector(np.clip(j, c.lo, c.hi)) - j).length < 0.45 for j in js))
            if r:
                say("  at rest %s goes %.2f studs through %s" % (x, r, y))
    for b in bad:
        say("FAULT", b)
    assert DRAFT or not bad, (tid, len(bad), "faults")


def check(tid, parts, layers):
    """triangles a pair, nothing but the Mount inside the torso, no skins that flicker, and every piece held
    (put() turns every piece outward itself)"""
    bpy.context.view_layer.update()
    n = {ly: sum(vw.tris(p["ob"]) for p in parts if p["layer"] == ly) for ly in layers}
    assert max(n.values()) <= PAIR_CAP, (tid, n)
    boxes = [(vw.UT, Vector((1.0, 0.5, 0.8))), (vw.UT + Vector((0, 0, -1.0)), Vector((1.0, 0.5, 0.2)))]
    hit = sum(any(all(abs((p["ob"].matrix_world @ v.co)[i] - c[i]) < h[i] - 0.02 for i in range(3)) for c, h in boxes)
              for p in parts if p["name"] != "Mount" for v in p["ob"].data.vertices)
    B = bodies(parts)
    over = sum(b.A[(b.P[:, 1] < -0.15) & (b.P[:, 2] > vw.UT.z + 0.82)].sum() for b in B.get("Mount", []))
    print("CHECK", tid, "pairs", n, "extras", {p["name"]: vw.tris(p["ob"]) for p in parts if not p["layer"]}, "in the torso", hit, "mount over the shoulders %.2f" % over)
    calm = flicker(tid, B)
    attached(tid, parts, B)
    assert DRAFT or calm and not hit, (tid, "z-fighting" if not calm else "in the torso")


class Glow(dict):
    """a tier's glow colours; a named class that keeps its vertex colours has none"""
    def __missing__(self, k):
        if isinstance(k, tuple) and k[0] in GLOWS:
            return GLOWS[k[0]]
        if k in LOOKS:
            return WHITE
        raise KeyError(k)


def pose(parts, moves_):
    """puts a built tier in a pose: moves_[layer] = (Inner, Outer) as moves() lists them"""
    info, rest = {p["name"]: p for p in parts}, {p["name"]: p["ob"].location.copy() for p in parts}

    def M(n):
        p = info[n]
        up = M(p["parent"]) if p["parent"] else Matrix()
        return up @ turned(-1 if p["side"] == "L" else 1, moves_[p["layer"]]["Outer" in n], rest[n]) if p["kind"] == "segment" else up
    put_ = {n: M(n) @ Matrix.Translation(rest[n]) for n in info}
    for n, m in put_.items():
        info[n]["ob"].matrix_world = m
    return rest


def quick(tid, info, parts, out):
    """three rows: the wing from behind, in front, beside and above; its joints from near; four poses of the game"""
    vw.render_setup(parts, TIERS[tid])
    for p in parts:                                 # the see-through classes as the game shows them
        lk = LOOKS.get(p["name"].split("Glow")[-1]) if p["kind"] == "glow" else None
        if lk:
            m = p["ob"].data.materials[0]
            if lk.get("vertex_colors"):
                m = bpy.data.materials["vc"].copy()
                p["ob"].data.materials[0] = m
            m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 1 - lk["transparency"]
            m.surface_render_method = "BLENDED"
    os.makedirs(out, exist_ok=True)
    sc, ps = bpy.context.scene, []
    sc.eevee.taa_render_samples = 16
    sc.render.resolution_x = sc.render.resolution_y = 620
    sc.camera = cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    cam.data.type, cam.data.clip_end = "ORTHO", 200

    def shot(d, at, width):
        d = Vector(d).normalized()
        cam.data.ortho_scale, cam.location = width, Vector(at) + d * 60
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        ps.append(os.path.join(out, "_%s_%d.png" % (tid, len(ps))))
        sc.render.filepath = ps[-1]
        bpy.ops.render.render(write_still=True)
    S, J = (POSES["Top"]((*p, 0.2)) for p in PIVOT[tid]["Top"])
    back, mid, wide = Vector((0, 0.3, S.z - 0.5)), (0, 0.5, 0.8), info["span"] + 1
    for d in ((0, 1, 0.16), (0, -1, 0.05), (1, 0.04, 0.1), (0, 0.42, 1)):
        shot(d, mid, wide)
    for d, at in (((0.25, 1, 0.25), back), ((1, 0.55, 0.45), back), ((0.25, 1, 0.25), J), ((0.2, -1, 0.15), J)):
        shot(d, at, 4)
    for n in ("glide", "flare", "hop", "ride"):
        rest = pose(parts, {ly: next(m[1:] for m in moves(tid, a) if m[0] == n) for ly, a in (("Top", 1.0), ("Bottom", 0.75))})
        shot((0.45, 1, 0.3), mid, wide)
        for p in parts:
            p["ob"].matrix_world = Matrix.Translation(rest[p["name"]])
    vw.grid_sheet([ps[:4], ps[4:8], ps[8:]], os.path.join(out, tid + ".png"))
    for p in ps:
        os.remove(p)


def main():
    global DRAFT
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    DRAFT = "draft" in argv
    import json
    vw.build_wing, vw.mirror_geo, vw.make_obj, vw.check = build_wing, mirror_geo, make_obj, check
    vw.build_thrusters = vw.build_ring = lambda *a: {}
    for tid in [a for a in argv if a in TIERS] or list(TIERS):
        cfg = TIERS[tid]
        cfg["id"], cfg["glow"] = tid, Glow(cfg["glow"])
        SPIN.clear()
        GLOWS.clear()
        vw.TIERS[tid], vw.K_V4[tid] = cfg, 0.97 if tid == "AstralWings" else 1.0       # the widest ones clear the Workshop's posts
        POSES["Bottom"].fit(*LOW.get(tid, (0, 1)))
        info, parts = vw.build(tid)
        js = os.path.join(vw.OUT, tid + ".json")
        for p in info["parts"]:                     # what voxel_wings' JSON has no field for
            if p["name"] in SPIN:
                p.update(SPIN[p["name"]])
            lk = LOOKS.get(p["name"].split("Glow")[-1]) if p["kind"] == "glow" else None
            if lk:
                p.update(lk)
        with open(js, "w") as fh:
            json.dump(info, fh, indent=2)
        if "quick" in argv:
            quick(tid, info, parts, os.path.join(vw.OUT_ROOT, "quick"))
        elif "norender" not in argv:
            vw.render_tier(tid, parts)


if __name__ == "__main__":
    main()
