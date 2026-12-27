"""wild_wings: how the 12 wing tiers are drawn, fused, measured and rendered, and the ones that stay from 2026-12-22, when the
owner asked for more than accurate feathers ("be a little more creative and unconventional this time"): Magma (T7) and Astral (T12).

On 2026-12-23 the owner found the others "too literal ... it works with only motifs". Their new drawings sit on this file, one place
a wing: motif_wings.py (T1 Paper, T2 Rainbow, T3 Thunder), motif_lunar.py (T5), motif_wings_b.py (T4 Jets, T6 Galaxy) and
motif_wings_c.py (T8 to T11). The old drawings are in git (e9cfa24).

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
the left and the right wing run through each other in play (`draft` prints the faults and goes on). FOLD, RISE, STOP and the 0.75
of the lower wings are WingMotion's numbers: change them there too.

Then the owner found some of them "too low quality ... too thin", with "some overlap in the models". The wings since then are
drawn from few, thick parts, a pair of light and dark a colour (put's `ramp`), and each rigid body is fused into ONE closed skin
(`one`, fuse()), so nothing lies in or sticks through anything. Their lower wings lie further back (LOW) and pass behind the upper
ones; meet() measures that too.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh  # noqa: E402
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.geometry import tessellate_polygon  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402
from mathutils.kdtree import KDTree  # noqa: E402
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
        self.n = []                                 # the normals at a face's corners; the game gets them when `one` is set
        self.one = False                            # fuse() made it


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


def fuse(a, b=None, op="UNION", least=0.0):
    """the pieces of a as ONE closed skin (Blender's exact boolean), joined with those of b, less them ("DIFFERENCE") or only where
    they are ("INTERSECT"): nothing lies in it or sticks through it (the owner, 2026-12-22: "there is some overlap in the models").
    Each face keeps the colours and normals it was drawn with. A separate skin of less than `least` square studs is a crumb: out."""
    crumb = Geo()                                   # the solver wants a second body: one far below, thrown out again
    crumb.v, crumb.f = [Vector(p) for p in ((0, 0, -9e3), (1, 0, -9e3), (0, 1, -9e3), (0, 0, -8999))], [(0, 2, 1), (0, 1, 3), (0, 3, 2), (1, 2, 3)]
    crumb.c, crumb.n, crumb.p = [[WHITE] * 3] * 4, [[Vector((0, 0, 1))] * 3] * 4, [(0, 4, "")]
    src, obs = [], []
    for g, inner in ((a, False), (b or crumb, op == "DIFFERENCE")):
        me = bpy.data.meshes.new("fuse")
        me.from_pydata([tuple(v) for v in g.v], [], [tuple(f) for f in g.f])
        ob = bpy.data.objects.new("fuse", me)
        bpy.context.scene.collection.objects.link(ob)
        obs.append((ob, len(src)))
        names = [w for f0, f1, w in g.p for _ in range(f1 - f0)]
        for f, c, n, w in zip(g.f, g.c, g.n, names):
            q = [g.v[i] for i in f]
            t = [(0, 1, 2)] if len(q) == 3 else tessellate_polygon([q])
            src.append((np.array(q), np.array(c, float), np.array(n), t, -1.0 if inner else 1.0, w))
    for ob, first in obs:                           # a face's number travels through the solver as its material
        for _ in src:
            ob.data.materials.append(None)
        ob.data.polygons.foreach_set("material_index", list(range(first, first + len(ob.data.polygons))))
        ob.data.update()
    o = obs[0][0]
    m = o.modifiers.new("m", "BOOLEAN")
    m.operation, m.solver, m.use_self, m.object, m.material_mode = op, "EXACT", True, obs[1][0], "INDEX"
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    r = ev.to_mesh()
    bm = bmesh.new()                                # cut into triangles here, in the best shape: left to the export, a corner in the middle of a cut edge gave a sliver
    bm.from_mesh(r)
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="BEAUTY", ngon_method="BEAUTY")
    bm.to_mesh(r)
    bm.free()
    P, same = [v.co.copy() for v in r.vertices], []
    near = KDTree(len(P))
    for i, p in enumerate(P):
        near.insert(p, i)
    near.balance()
    for i, p in enumerate(P):                       # corners a hair apart are one corner: no slivers
        same.append(min(j for _, j, _ in near.find_range(p, 2e-3)))
    P = np.array(P).reshape(-1, 3)
    par = list(range(len(P)))

    def root(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    T = [([same[i] for i in t.vertices], t.material_index) for t in r.polygons if P[t.vertices[0]][2] > -8e3]
    T = [([i for i, j in zip(t, t[1:] + t[:1]) if i != j], w) for t, w in T]
    T = [(t, w) for t, w in T if len(set(t)) > 2]
    flat = {}
    for q in T:                                     # two faces on the same three corners: a sliver that those merged corners folded flat. Both go
        k = tuple(sorted(q[0]))
        if flat.pop(k, None) is None:
            flat[k] = q
    T = list(flat.values())
    for t, _ in T:
        for i in t:
            par[root(i)] = root(t[0])
    size = {}
    for t, _ in T:
        size[root(t[0])] = size.get(root(t[0]), 0) + sum((Vector(P[i]).cross(Vector(P[j])) for i, j in zip(t, t[1:] + t[:1])), Vector()).length / 2
    T = [t for t in T if size[root(t[0][0])] >= least]
    T.sort(key=lambda t: root(t[0][0]))             # its separate skins one after another
    g, ids = Geo(), {}
    g.one = True
    for t, w in T:
        q, c, n, tess, turn, name = src[w]
        cs, ns = [], []
        for i in t:                                 # what the drawn face had at this place
            best = None
            for x, y, z in tess:
                u, v, p = q[y] - q[x], q[z] - q[x], P[i] - q[x]
                uu, uv, vv, pu, pv = u @ u, u @ v, v @ v, p @ u, p @ v
                D = uu * vv - uv * uv
                if D > 1e-14:
                    s_, t_ = (vv * pu - uv * pv) / D, (uu * pv - uv * pu) / D
                    near = min(s_, t_, 1 - s_ - t_)
                    if best is None or near > best[0]:
                        best = near, x, y, z, min(max(s_, 0), 1), min(max(t_, 0), 1)
            _, x, y, z, s_, t_ = best or (0, 0, 0, 0, 0, 0)
            cs.append(tuple(np.clip(c[x] * (1 - s_ - t_) + c[y] * s_ + c[z] * t_, 0, 255)))
            ns.append((Vector(n[x] * (1 - s_ - t_) + n[y] * s_ + n[z] * t_) * turn).normalized())
        g.f.append([ids.setdefault(i, len(ids)) for i in t])
        g.c.append(cs)
        g.n.append(ns)
        g.s.append(True)
        g.uv.append([(0.0, 0.0)] * len(t))
        k = root(t[0])
        if not g.p or g.p[-1][3] != k:
            g.p.append([len(g.f) - 1, 0, {}, k])
        g.p[-1][1] = len(g.f)
        g.p[-1][2][name] = g.p[-1][2].get(name, 0) + 1
    g.v = [Vector(P[i]) for i in ids]
    g.p = [(f0, f1, max(w, key=w.get)) for f0, f1, w, _ in g.p]
    ev.to_mesh_clear()
    for ob, _ in obs:
        me = ob.data
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(me)
    return g


def joined(*gs):
    """the pieces of several bodies in one, as they are"""
    g = Geo()
    for a in gs:
        b, q = len(g.v), len(g.f)
        g.v += a.v
        g.f += [[b + i for i in f] for f in a.f]
        for x in ("c", "n", "s", "uv"):
            getattr(g, x).extend(getattr(a, x))
        g.p += [(q + f0, q + f1, w) for f0, f1, w in a.p]
    return g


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


def lit(n):
    """how much light a face that looks along n has, 0 to 1: from above, and from behind or, a little less, from in front"""
    return max(smooth(-0.15, 0.85, n.dot(KEY)), 0.85 * smooth(-0.15, 0.85, n.dot(Vector((0, -KEY.y, KEY.z)))))


class Pose:
    """(x, z, d) in the drawing plane -> Blender: the plane bends back round the body (phi0 at the spine, `bend` more per
    stud), leans by `lean` and sits `y0` behind the Root"""
    def __init__(self, y0=0.12, phi0=8, bend=2.6, lean=0.1):
        self.y0, self.phi0, self.k, self.lean = y0, phi0, rad(bend), lean
        self.fit(0, 1)

    def fit(self, turn, k, back=0):
        """the whole layer turned (degrees, outward and up) and scaled about the lower shoulder, so it clears the floor; back: laid that many
        degrees further back, so the lower wings pass behind the upper ones"""
        self.c, self.s, self.n, self.p = cos(rad(turn)) * k, sin(rad(turn)) * k, k, rad(self.phi0 + back)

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
BAND = [(-1, 0), (-0.6, -1), (0.6, -1), (1, 0), (0.6, 1), (-0.6, 1)]


class Wing:
    """one layer of one wing (the left one; build mirrors it): every method adds a closed piece to a segment"""
    def __init__(self, layer, pose, geos, tint, lift=0.45):
        self.layer, self.pose, self.geos, self.tint, self.lift = layer, pose, geos, tint, lift

    def geo(self, seg, cls):
        return self.geos.setdefault((self.layer, seg, "L", cls), Geo())

    def cut(self, seg):
        """where to draw what is taken away from a segment"""
        return self.geos.setdefault((self.layer, seg, "cut"), Geo())

    def put(self, seg, vs, fs, cols, sm=False, cls=False, stud=False, soft=1.0, pose=None, ramp=False, each=False):
        """vs (x, z, d) points, fs faces, cols one colour or one a vertex (`each`: one a face), sm smooth (bool or one a face); ramp: a colour is (in the
        shade, in the light) and a face takes its share by how it stands to the light"""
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
        one = isinstance(cols[0][0] if ramp else cols[0], (int, float))
        white = cls and not LOOKS.get(cls, {}).get("vertex_colors")
        b = len(g.v)
        g.p.append((len(g.f), len(g.f) + len(fs), drawn_by()))
        g.v += ws
        for k, (f, n, s) in enumerate(zip(fs, ns, sms)):
            g.f.append([b + i for i in f])
            g.s.append(bool(s))
            g.uv.append(face_uv([Vector(v3(vs[i])) for i in f]) if stud and not cls else [(0.0, 0.0)] * len(f))
            q = [vn[i].normalized() if s and vn[i].length > 1e-6 else n for i in f]
            g.n.append(q)
            g.c.append([WHITE] * len(f) if white else
                       [mixc(*(cols if one else cols[k if each else i]), lit(m)) if ramp else
                        shade(cols if one else cols[k if each else i], m, self.tint, soft, self.lift) for i, m in zip(f, q)])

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


def mount(draw, *more, one=False):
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
        extras["Mount"] = (fuse(g) if one else g, Vector(), None, "extra")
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


def cup(W, g, c, r, col, n=10, foot=None):
    """a socket for the ball of radius r at c, on a stem down to depth `foot`"""
    lathe(W, g, c, [(r * 0.75, -r * 1.35 if foot is None else foot - c.z), (r * 1.2, -r * 0.95), (r * 1.25, -r * 0.4), (r * 0.98, -r * 0.24)], col, n, sm=False)


def pylons(W, g, top, low, r, col, col2, w=0.17, root=0.12, deep=-0.1):
    """arms from the spine out to a socket under each shoulder"""
    for p, k in ((top, 1.0), (low, 0.85)):
        W.tube(g, [(root, p.y * 0.8 - 0.05, deep), (p.x, p.y, p.z - r * k * 0.9)], w * k, col, w * k, SOFT, sm=False)
        cup(W, g, p, r * k, col2)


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
LOW = dict(MagmaWings=(16, 0.83), AstralWings=(24, 0.76))
POSES = dict(Top=Pose(0.14, 8, 2.6, 0.06), Bottom=Pose(0.1, 10, 3.2, 0.1), Mid=Pose(0.5, 14, 3.0, 0.05))
SIZE = {}                                       # upper wings made smaller: none is wider than Astral's (16.36), which clears the Workshop's posts


def fit(tid):
    """both layers as SIZE and LOW have them for this tier"""
    POSES["Top"].fit(0, SIZE.get(tid, 1))
    POSES["Bottom"].fit(*LOW.get(tid, (0, 1)))


def build_wing(cfg, rmps, layer, side, k, geos, pivots):
    W = Wing(layer, POSES[layer], geos, cfg["tint"], cfg.get("lift", 0.45))
    cfg["make"](W)
    for seg, p in zip(("Inner", "Outer"), PIVOT[cfg["id"]][layer]):
        g = geos.setdefault((layer, seg, side, False), Geo())
        if cfg.get("one"):                          # one closed skin a body, cut in one go: W.cut(), and a pocket in the shape of what glows
            lights = [k for k in geos if k[:3] == (layer, seg, side) and k[3]]
            for k in lights:
                geos[k] = geos[k] if geos[k].one else fuse(geos[k])
            away = joined(geos.pop((layer, seg, "cut"), Geo()), *(geos[k] for k in lights))
            geos[(layer, seg, side, False)] = fuse(g, away, "DIFFERENCE") if away.f else fuse(g)
        pivots[(layer, seg, side)] = W.pose((p[0], p[1], 0.2))


def mirror_geo(g):
    m = Geo()
    m.v = [Vector((-p.x, p.y, p.z)) for p in g.v]
    m.f, m.c, m.uv = ([list(reversed(q)) for q in x] for x in (g.f, g.c, g.uv))
    m.s, m.p, m.one = list(g.s), list(g.p), g.one
    m.n = [[Vector((-q.x, q.y, q.z)) for q in reversed(n)] for n in g.n]
    return m


make_flat = vw.make_obj


def make_obj(name, geo, pivot, mat):
    ob = make_flat(name, geo, pivot, mat)
    if geo.s:
        ob.data.polygons.foreach_set("use_smooth", geo.s)
    if geo.one:
        ob.data.normals_split_custom_set([tuple(n) for q in geo.n for n in q])
    PIECES[name] = geo.p
    return ob


flat_setup = vw.render_setup


def render_setup(parts, cfg):
    """the light shows its vertex colours, as in the game (white, but for the ends of the rainbow)"""
    scene = flat_setup(parts, cfg)
    for p in parts:
        if p["kind"] == "glow":
            nt = p["ob"].data.materials[0].node_tree
            b, vc, gm, mul = nt.nodes["Principled BSDF"], *(nt.nodes.new("ShaderNode" + x) for x in ("VertexColor", "Gamma", "VectorMath"))
            vc.layer_name, gm.inputs[1].default_value = "Col", 2.2
            mul.operation, mul.inputs[1].default_value = "MULTIPLY", b.inputs["Emission Color"].default_value[:3]
            nt.links.new(vc.outputs["Color"], gm.inputs[0])
            nt.links.new(gm.outputs[0], mul.inputs[0])
            for x in ("Base Color", "Emission Color"):
                nt.links.new(mul.outputs["Vector"], b.inputs[x])
    return scene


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
            LunarShards=("crystal", 20, 18), GalaxyWings=("feather", 35, 26), MagmaWings=("crystal", 22, 18),
            CyberWings=("jet", 16, 18), OlympianWings=("feather", 36, 26), AstralWings=("crystal", 24, 20))


FOLD = dict(FeatherStarter=26, PrismFeathers=26, ThunderWings=26, AeroJets=26, LunarShards=26, GalaxyWings=26, AstralWings=26)
# (WingMotion's STYLE.fold, 50 for the others: how far back an arm goes)
RISE = dict(LunarShards=16, GalaxyWings=20)                                                 # and STYLE.rise: how high a pose lifts it
STOP = dict(FeatherStarter=(54, 16), PrismFeathers=(54, 28), ThunderWings=(54, 28), AeroJets=(48, 28), LunarShards=(50, 12), GalaxyWings=(52, 28), MagmaWings=(25, 45),
            AstralWings=(28, 55))
# and STYLE.stop: how far down one hard blow brings an upper and a lower arm


def slam(tid, amp, low):
    """WingMotion's slam(): the Inner and the Outer at the bottom of one hard blow"""
    over = max(0, 45 * amp - STOP[tid][low])
    return (over - 45 * amp, min(20 * amp, 14) if low else -6), (max(14 * amp - over, -12), 12)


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
    they are and with the springs' overshoot (1.13, 1.23; 1.09 in the hardest blow, and either blow is over before the outer wing
    has any; of a flutter in the fall they let a third through), and the beat on top of the flying ones. amp: the lower wings move less, only their arms sweep
    back as far; side: the same list for the wing on the other side (-1), which a bank or a turn moves the other way"""
    kind, sides, high = BEAT[tid][0], (-side, side), lambda f: min(f, RISE.get(tid, 90))
    out = []
    for k in (-1, 1):
        for b in sides:
            out += [("idle", (4 * k, 10 * b), (2 * k, 4 * b)), ("walk", (5 * k, 6 + 14 * b), (3 * k, 3 + 6 * b)), ("hop", (20 + 4 * k, max(-8 + 10 * b, -11)), (10, 4)),
                    ("falling", (6 + 2 * k, 32 + 8 * b), (3 * k, 10)), ("on the back", (14 + 2 * k, -18 + 6 * b), (16 + 2 * k, -10))]
        out += [("hover", (4 + 8 * k, 0), (4 * k, 2)), ("ride", (-6 + 3 * k, 50), (6 + 2 * k, 22)), ("charge", (15 + 3 * k, -10), (4 + 2 * k, 8)), ("ruffle", (18 * k, 0), (0, 0))]
    out += [("flare", (22, -25), (10, -6)), ("lie", (0, 8), (-4, 0)), ("open", (10, 25), (-8, 10)), ("squat", (18, -12), (6, 10)),
            ("slam", *slam(tid, 1, amp < 1)), ("stroke", *slam(tid, 1.8, amp < 1))]      # the launch's, and at the highest State.TrainAmp (the films)
    out = [(n, (high(i[0]), i[1]), e) for n, i, e in out]
    out = [("rest", (0, 0, 0, 0), (0, 0, 0, 0))] + [(n, (i[0] * o * amp, i[1] * o, 0, 0), (*(q * u * amp for q in e), 0, 0)) for n, i, e in out
                                                          for o, u in ((1, 1), (1.09 if n == "stroke" else 1.13, 1 if n in ("slam", "stroke") else 1.23))]
    out += [("struggle", (-14 * amp, 23, 22 * k * amp, 0), (12 * amp, 10 * amp, 0, 0)) for k in (-1, 1)]
    for c in (-1, 0, 1):                            # climb: gliding down, level, up
        for b in sides:                             # and the bank
            s = 22 + 15 * max(0, -c) - 8 * max(0, c)
            i, e = {"jet": ((8 + 14 * b, 14 + 18 * max(0, -c) - 10 * max(0, c)), (10 * b, 4)), "crystal": ((4 + 10 * b, 20), (2, 4))}.get(kind, ((8 + 12 * b + 6 * c, s), (4, 6)))
            i = (high(i[0]), i[1])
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
    """how far two wings cut through each other in every pose, a stud from where they are fixed outward: {"two Top": (length, pose, pieces)}, the
    left one and the right one of a pair, and "left": the upper and the lower one of a side"""
    out, at0 = {}, {n: p["ob"].location.copy() for n, p in info.items()}
    side = dict(L=-1, R=1)
    list_ = {(ly, d): moves(tid, amp, side[d]) for ly, amp in (("Top", 1.0), ("Bottom", 0.75)) for d in "LR"}
    load = {ly + s + d: B[ly + s + d] + [b for n in SPIN if info[n]["parent"] == ly + s + d for b in B[n]] for ly, d in list_ for s in ("Inner", "Outer")}
    for what, one, two in (("two Top", ("Top", "L"), ("Top", "R")), ("two Bottom", ("Bottom", "L"), ("Bottom", "R")), ("left", ("Top", "L"), ("Bottom", "L"))):
        mid, seen = (at0[one[0] + "Inner" + one[1]] + at0[two[0] + "Inner" + two[1]]) / 2, set()
        for (name, *a), (_, *b) in zip(list_[one], list_[two]):
            k = tuple(round(v, 1) for m in a + b for v in m)
            if k in seen:
                continue
            seen.add(k)
            M = []
            for (ly, d), (i, e) in ((one, a), (two, b)):
                m = turned(side[d], i, at0[ly + "Inner" + d])
                M.append({ly + "Inner" + d: m, ly + "Outer" + d: m @ turned(side[d], e, at0[ly + "Outer" + d])})
            hit = {}
            for x in M[0]:
                for y in M[1]:
                    N = M[1][y].inverted()
                    for (p, c), v in cuts(load[x], load[y], N @ M[0][x], N @ mid, 1.0).items():
                        hit["%s %s | %s %s" % (x, p, y, c)] = v
            v = sum(hit.values())
            if v > out.get(what, (0,))[0]:
                out[what] = (v, "%s %s" % (name, tuple(round(q) for m in a + b for q in m[:3])), max(hit, key=hit.get))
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
    near = lambda bits, p, r=0.7: [b for b in bits if np.linalg.norm(np.clip(p, b.lo, b.hi) - np.array(p)) < r]      # noqa: E731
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
                k = (name, *k)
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
    for (name, a, c), (v, w) in sorted(through.items(), key=lambda t: -t[1][0])[:6]:
        say("  %s cuts %.2f studs through in %s: %s | %s" % (name, v, w, a, c))
    for ly, (v, w, who) in meet(tid, info, B).items():
        say("  the %s wings cut %.2f studs through each other in %s: %s" % (ly, v, w, who))
        if v > 0.5 and ly != "left":                # the upper and the lower one of a side still touch in some of the older tiers
            bad.append("the %s wings run through each other, %.2f studs in %s: %s" % (ly, v, w, who))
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
    if TIERS[tid].get("floats"):                    # REF-046's shards hang free: the owner chose exactly that picture
        bad = [b for b in bad if " floating, " not in b and not b.startswith("BottomOuter")]
    for b in bad:
        say("FAULT", b)
    assert DRAFT or not bad, (tid, len(bad), "faults")


def check(tid, parts, layers):
    """triangles a pair, nothing but the Mount inside the torso, no skins that flicker, and every piece held
    (put() turns every piece outward itself)"""
    bpy.context.view_layer.update()
    n = {ly: sum(vw.tris(p["ob"]) for p in parts if p["layer"] == ly) for ly in layers}
    assert DRAFT or max(n.values()) <= PAIR_CAP, (tid, n)
    boxes = [(vw.UT, Vector((1.0, 0.5, 0.8))), (vw.UT + Vector((0, 0, -1.0)), Vector((1.0, 0.5, 0.2)))]
    hit = sum(any(all(abs((p["ob"].matrix_world @ v.co)[i] - c[i]) < h[i] - 0.02 for i in range(3)) for c, h in boxes)
              for p in parts if p["name"] != "Mount" for v in p["ob"].data.vertices)
    sick = [p["name"] for p in parts if p["ob"].data.copy().validate()]                      # the exporter only warns of it
    B = bodies(parts)
    over = sum(b.A[(b.P[:, 1] < -0.15) & (b.P[:, 2] > vw.UT.z + 0.82)].sum() for b in B.get("Mount", []))
    print("CHECK", tid, "pairs", n, "extras", {p["name"]: vw.tris(p["ob"]) for p in parts if not p["layer"]}, "in the torso", hit, "mount over the shoulders %.2f" % over, "not valid", sick)
    calm = flicker(tid, B)
    attached(tid, parts, B)
    assert DRAFT or calm and not hit and not sick, (tid, "z-fighting" if not calm else "in the torso" if hit else "not valid", sick)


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
    vw.build_wing, vw.mirror_geo, vw.make_obj, vw.render_setup, vw.check = build_wing, mirror_geo, make_obj, render_setup, check
    vw.build_thrusters = vw.build_ring = lambda *a: {}
    ids = [a for a in argv if a not in ("draft", "quick", "norender")]
    assert set(ids) <= set(TIERS), "not drawn in this file: %s" % (set(ids) - set(TIERS))
    for tid in ids or [t for t in TIERS if t != "MagmaWings"]:         # that one folds since 2026-12-27: fold_wings.py (this drawing of it is the old one)
        cfg = TIERS[tid]
        cfg["id"], cfg["glow"] = tid, Glow(cfg["glow"])
        SPIN.clear()
        GLOWS.clear()
        vw.TIERS[tid], vw.K_V4[tid] = cfg, 0.97 if tid == "AstralWings" else 1.0       # the widest ones clear the Workshop's posts
        fit(tid)
        info, parts = vw.build(tid)
        js = os.path.join(vw.OUT, tid + ".json")
        for p in info["parts"]:                     # what voxel_wings' JSON has no field for
            if p["name"] in SPIN:
                p.update(SPIN[p["name"]])
            if p["name"] in ("TopOuterL", "TopOuterR"):         # the widest point of the wing: its tip trail starts there
                ob = bpy.data.objects[p["name"]]
                p["tip_torso"] = vw.to_torso(ob.location + max((v.co for v in ob.data.vertices), key=lambda v: abs(v.x)))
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
