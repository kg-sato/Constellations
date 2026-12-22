"""wild_wings (2026-12-22, the owner: "you were forced to make accurate feathers ... be a little more creative and
unconventional this time"): the 12 wing tiers again, each made of its own thing instead of feather rows.

"C:/Users/kgsat/Documents/Scheduler/build/tools/blender-4.3.2-windows-x64/blender.exe" -b --factory-startup -P tools/art/wild_wings.py -- [Id ...] [norender] [quick]

Same contract as voxel_wings.py, which exports, checks and renders them (its docstring has the frame): Inner / Outer
segments per layer and side with shoulder and wrist pivots, vertex colours, Neon glow parts. New here: a glow class may be
see-through or keep its vertex colours (LOOKS), and extras may turn on a segment (JSON `spin`, `spin_axis_torso`, `parent`).
Env VW_OUT_ROOT sends models and pictures elsewhere; `quick` writes one picture a tier to VW_OUT_ROOT/quick.

A wing is drawn in the plane seen from behind: x out from the spine, z up, d toward the camera, and Pose bends that plane
back round the body. Every piece belongs to one segment, so a bent wrist opens no gap; something sits over each joint.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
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
        """the same frame without the bend, about c: for what turns"""
        c = v3(c)
        o, e = self(c), 1e-3
        J = [(self(c + Vector([e if i == j else 0 for j in range(3)])) - o) / e for i in range(3)]
        J = [j.normalized() for j in J]
        return lambda q: o + sum((J[i] * (v3(q)[i] - c[i]) for i in range(3)), Vector())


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


def curl(path, r, turn, n=9, tight=0.55):
    """the path with a curl of radius r added to its end, `turn` degrees (+ = to the left of travel)"""
    p, t = path[-1], (path[-1] - path[-2])
    a = math.atan2(t.y, t.x)
    s = 1 if turn > 0 else -1
    out, c = list(path), p + Vector((-sin(a), cos(a), 0)) * r * s
    for i in range(1, n + 1):
        k = i / n
        rr, b = r * (1 - tight * k), a - s * pi / 2 + rad(turn) * k
        out.append(c + Vector((cos(b), sin(b), 0)) * rr)
    return out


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
        g.v += ws
        for f, n, s in zip(fs, ns, sms):
            g.f.append([b + i for i in f])
            g.s.append(bool(s))
            g.uv.append(face_uv([Vector(v3(vs[i])) for i in f]) if stud and not cls else [(0.0, 0.0)] * len(f))
            g.c.append([WHITE] * len(f) if white else
                       [shade(cols if one else cols[i], (vn[i].normalized() if s and vn[i].length > 1e-6 else n), self.tint, soft, self.lift)
                        for i in f])

    # pieces ---------------------------------------------------------------------------------------
    def tube(self, seg, path, w, col, h=None, sec=8, cap0=True, cap1=True, sm=True, frame=None, **kw):
        """a swept piece: w (half width across the path, in the plane) and h (half depth; None = as w) are numbers or
        functions of the share t along the path, sec a side count or a list of unit (across, deep) points, col a colour or
        f(t, a) with a = the section angle index share. frame(i, t) may give the two section axes."""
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
                nn = Vector((-tan.y, tan.x, 0))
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


def clip(p0, p1, poly):
    """the part of the line p0 p1 inside a convex outline"""
    p0, p1 = Vector(p0[:2]), Vector(p1[:2])
    poly = [Vector(p[:2]) for p in poly]
    if sum(a.x * b.y - b.x * a.y for a, b in zip(poly, poly[1:] + poly[:1])) < 0:
        poly.reverse()
    t0, t1, d = 0.0, 1.0, p1 - p0
    for a, b in zip(poly, poly[1:] + poly[:1]):
        e = b - a
        n = Vector((-e.y, e.x))
        q, k = n.dot(p0 - a), n.dot(d)
        if abs(k) < 1e-9:
            if q < 0:
                return None
        elif k > 0:
            t0 = max(t0, -q / k)
        else:
            t1 = min(t1, -q / k)
    return (p0 + d * t0, p0 + d * t1) if t1 - t0 > 1e-3 else None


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


def on_plane(tri, x, z):
    a, b, c = (v3(q) for q in tri[:3])
    n = (b - a).cross(c - a)
    return a.z - (n.x * (x - a.x) + n.y * (z - a.y)) / n.z


# T1: folded notebook paper, taped on
PAPER, PAPER2, RULE, MARGIN = (252, 252, 248), (214, 228, 250), (120, 178, 240), (250, 96, 110)
PIVOT["FeatherStarter"] = dict(Top=((0.35, 0.2), (2.55, 2.05)), Bottom=((0.4, -0.7), (1.9, -1.75)))


@tier("FeatherStarter", tint=(118, 132, 190), glow={})
def paper(W):
    def sheet(seg, pts, col=PAPER, rules=True, ang=24, gap=0.4, margin=None):
        facet(W, seg, pts, col)
        if not rules:
            return
        a, tri = rad(ang), pts
        for i in range(-18, 19):                    # one ruling for the whole sheet: a line runs on over a fold
            o = Vector((-sin(a) * i * gap, cos(a) * i * gap))
            s = clip(o - Vector((cos(a), sin(a))) * 12, o + Vector((cos(a), sin(a))) * 12, pts)
            if s and (s[1] - s[0]).length > 0.3:
                strip(seg, tri, s[0], s[1], 0.04, RULE)
        if margin:
            s = clip(margin[0], margin[1], pts)
            if s:
                strip(seg, tri, s[0], s[1], 0.05, MARGIN)

    def strip(seg, tri, p, q, w, col, up=0.05):
        for k in (1, -1):                           # ink on both sides of the sheet
            n = Vector((-(q - p).y, (q - p).x)).normalized() * w
            c = [p + n, q + n, q - n, p - n]
            facet(W, seg, [(v.x, v.y, on_plane(tri, v.x, v.y) + k * 0.05) for v in c], col, 0.024)

    def doodle(seg, tri, c, R, col, w=0.055):
        ps = [Vector((c[0] + R * cos(rad(90 + 144 * i)), c[1] + R * sin(rad(90 + 144 * i)))) for i in range(6)]
        for a, b in zip(ps, ps[1:]):
            strip(seg, tri, a, b, w, col, 0.06)

    if W.layer == "Top":
        A, W1, W2, D, M = (0.3, 0.85, 0.1), (2.7, 2.5, 0.34), (3.3, -0.55, 0.02), (0.5, -1.7, 0.1), (1.35, -0.1, 0.42)
        for tri in ([A, W1, M], [W1, W2, M], [W2, D, M], [D, A, M]):
            sheet("Inner", tri, margin=((1.0, 3), (1.35, -3)))
        B, C, U1, U2, N = (6.0, 4.75, 0.3), (5.05, 0.75, 0.05), (2.25, 2.1, 0.05), (2.3, -0.4, -0.22), (4.05, 2.05, 0.36)
        for tri in ([U1, B, N], [B, C, N], [C, U2, N], [U2, U1, N]):
            sheet("Outer", tri)
        # the leading edge folded over: the plain back of the sheet
        sheet("Outer", [(2.5, 2.3, 0.30), (6.0, 4.75, 0.40), (4.1, 2.75, 0.52)], PAPER2, False)
        sheet("Inner", [(0.3, 0.85, 0.2), (2.72, 2.52, 0.44), (1.75, 0.95, 0.56)], PAPER2, False)
        doodle("Outer", [B, C, N], (4.78, 2.35), 0.42, (255, 138, 60))
        for p, q in (((-0.02, 0.32), (1.3, 0.5)), ((-0.02, -0.42), (1.2, -0.5))):    # masking tape across the back
            facet(W, "Inner", tape(p, q, 0.2, 0.52), (250, 214, 110), 0.03)
    else:
        A, T, D, M = (0.35, -0.55, 0.05), (4.3, -3.7, 0.2), (0.6, -2.9, 0.05), (1.75, -1.95, 0.4)
        P, Q = (2.15, -1.98, 0.12), (2.0, -3.2, 0.1)
        for tri in ([A, P, M], [Q, D, M], [D, A, M], [P, Q, M]):
            sheet("Inner", tri, ang=-20)
        K, E, F = (2.7, -2.7, 0.3), (1.8, -1.7, 0.02), (1.7, -3.1, 0.0)
        for tri in ([E, T, K], [T, F, K], [F, E, K]):
            sheet("Outer", tri, ang=-20)
        sheet("Outer", [(1.85, -1.75, 0.2), T, (2.55, -2.35, 0.42)], PAPER2, False)


def tape(p, q, w, d):
    """a strip with torn ends"""
    p, q = Vector(p), Vector(q)
    t = (q - p).normalized()
    n = Vector((-t.y, t.x)) * w
    pts = [p - n, q - n, q - n * 0.4 + t * 0.09, q, q + n * 0.5 + t * 0.09, q + n, p + n]
    return [(v.x, v.y, d) for v in pts]


# T2: a rainbow that springs out of clouds and curls
RAINBOW = [(250, 48, 76), (255, 122, 24), (255, 198, 16), (40, 200, 84), (24, 156, 250), (74, 90, 250), (156, 66, 250), (250, 82, 190)]
PIVOT["PrismFeathers"] = dict(Top=((0.4, 0.1), (2.7, 2.15)), Bottom=((0.45, -0.75), (1.75, -1.7)))


def cloud(W, seg, c, s, col=(255, 255, 255), low=(190, 204, 255), seed=0, d=0.3, soft=0.4):
    """one cartoon cloud: a big puff, smaller ones round it, all shaded as one body from col down to low"""
    c = v3(c) + Vector((0, 0, d))
    f = lambda v: mixc(low, col, smooth(-0.62 * s, 0.3 * s, v.y - c.y))     # noqa: E731
    for i, (x, z, y, r) in enumerate(((0.0, 0.08, 0.05, 0.62), (-0.55, -0.14, 0.0, 0.42), (0.56, -0.1, 0.02, 0.46),
                                      (-0.24, -0.32, 0.12, 0.4), (0.24, -0.34, 0.1, 0.38), (0.3, 0.36, -0.05, 0.4), (-0.36, 0.26, -0.03, 0.36))):
        k = 0.9 + 0.2 * hsh(i, seed, 5)
        W.ball(seg, c + Vector((x, z, y)) * s, r * s * k, f, (1.06, 0.94, 0.8), 6 if i == 0 else 5, 9 if i == 0 else 7, soft=soft)


@tier("PrismFeathers", tint=(120, 40, 170), lift=0.06,           # the hub's sun shines on the backs: pale colours went white there
      glow={(ly, sg): (255, 250, 235) for ly in ("Top", "Bottom") for sg in ("Inner", "Outer")})
def rainbow(W):
    def ribbon(seg, p0, p1, p2, p3, col, w=0.3, r=0.42, turn=300, d=0.0, n=8, pearl=True):
        path = curl(bez(p0, p1, p2, p3, n), r, turn, 8)
        path = [p + Vector((0, 0, d)) for p in path]
        W.tube(seg, path, lambda t: w * (0.62 + 0.5 * sin(pi * min(1.0, t * 1.15)) ** 0.8) * (1 - 0.35 * smooth(0.8, 1, t)),
               lambda t, a: mixc(col, lighten(col, 0.6), 0.45 if 0.7 < a < 0.9 else 0.0), 0.2, BAND)
        if pearl:
            c = path[-1]
            W.ball(seg, c + Vector((0, 0, 0.02)), r * 0.36, WHITE, rows=4, cols=6, cls=True)

    if W.layer == "Top":
        for i, c in enumerate(RAINBOW[:3]):         # through the arm: the three upper colours reach the wrist cloud
            o = Vector((0.2, -0.24)) * (i - 1) * 1.5
            W.tube("Inner", bez((0.5 + o.x, 0.0 + o.y, 0.1), (0.9 + o.x, 1.2 + o.y, 0.1), (1.8 + o.x, 2.0 + o.y, 0.1), (2.8 + o.x, 2.2 + o.y, 0.1), 6),
                   0.19, lambda t, a, c=c: mixc(c, lighten(c, 0.6), 0.45 if 0.7 < a < 0.9 else 0.0), 0.2, BAND)
        ribbon("Outer", (2.7, 2.35), (3.7, 4.2), (5.2, 5.4), (6.35, 4.55), RAINBOW[0], 0.34, 0.5, -300, 0.18)
        ribbon("Outer", (2.8, 2.1), (4.2, 3.6), (5.6, 3.9), (6.35, 2.95), RAINBOW[1], 0.33, 0.46, -300, 0.12)
        ribbon("Outer", (2.8, 1.9), (4.2, 2.6), (5.2, 2.6), (5.8, 1.6), RAINBOW[2], 0.32, 0.42, -300, 0.06)
        ribbon("Inner", (1.6, 1.4), (3.2, 1.7), (4.4, 1.5), (4.95, 0.45), RAINBOW[3], 0.32, 0.4, -300, 0.0)
        ribbon("Inner", (1.1, 0.9), (2.4, 1.0), (3.5, 0.7), (3.95, -0.4), RAINBOW[4], 0.31, 0.37, -300, -0.05)
        ribbon("Inner", (0.7, 0.4), (1.6, 0.4), (2.5, 0.1), (2.85, -0.95), RAINBOW[5], 0.3, 0.34, -300, -0.1)
        cloud(W, "Inner", (0.75, -0.05), 1.0, seed=2, d=0.42)
        cloud(W, "Outer", (2.75, 2.2), 0.82, seed=5, d=0.36)
    else:
        ribbon("Outer", (1.6, -1.6), (2.8, -1.6), (3.8, -1.9), (4.35, -2.75), RAINBOW[6], 0.29, 0.36, -300, 0.05)
        ribbon("Outer", (1.6, -1.8), (2.4, -2.2), (3.0, -2.7), (3.2, -3.6), RAINBOW[7], 0.28, 0.34, -300, 0.0)
        ribbon("Inner", (0.9, -1.3), (1.4, -1.9), (1.8, -2.7), (1.75, -3.7), RAINBOW[0], 0.26, 0.3, -300, -0.05)
        W.tube("Inner", bez((0.5, -0.7, 0.05), (0.9, -1.0, 0.05), (1.2, -1.4, 0.05), (1.7, -1.7, 0.05), 6), 0.24, RAINBOW[6], 0.18, SOFT)
        cloud(W, "Outer", (1.7, -1.7), 0.62, seed=9, d=0.26)


# T3: thunderheads throwing bolts
PIVOT["ThunderWings"] = dict(Top=((0.4, 0.1), (2.6, 2.1)), Bottom=((0.45, -0.75), (1.8, -1.7)))


# the classic bolt laid along +x, (along, across): two strokes, and three for a long one
BOLT2 = ((0.0, -0.28), (0.0, 0.62), (0.50, 0.36), (0.44, 0.02), (1.0, -0.10), (0.40, -0.66), (0.46, -0.24))
BOLT3 = ((0.0, -0.10), (0.02, 0.66), (0.40, 0.46), (0.345, 0.13), (0.70, 0.24), (0.655, 0.0), (1.0, -0.02), (0.60, -0.40), (0.635, -0.14), (0.285, -0.44), (0.335, -0.14))


def bolt_outline(p0, p1, w, form):
    p0, p1 = Vector(p0[:2]), Vector(p1[:2])
    t = p1 - p0
    n = Vector((-t.y, t.x)).normalized() * w
    return [p0 + t * a + n * b for a, b in form]


@tier("ThunderWings", tint=(24, 22, 92),
      glow={(ly, sg): (120, 244, 255) for ly in ("Top", "Bottom") for sg in ("Inner", "Outer")})
def thunder(W):
    def bolt(seg, p0, p1, w, d, form=BOLT2):
        out = bolt_outline(p0, p1, w, form)
        W.plate(seg, out, d - 0.2, d + 0.2, lambda x, z: mixc((24, 34, 128), (58, 92, 236), smooth(1, 7, math.hypot(x, z))), 0.09)
        W.plate(seg, inset(cw(out), 0.15), d - 0.27, d + 0.27, WHITE, 0.0, cls=True)

    def spark(seg, pts, d, w=0.1):
        """a thread of lightning from cloud to cloud"""
        W.tube(seg, [(x, z, d) for x, z in pts], lambda t: w * (1 - 0.5 * t), WHITE, sec=4, sm=False, cls=True)

    storm = dict(col=(176, 188, 240), low=(74, 78, 156), soft=0.35)
    if W.layer == "Top":
        bolt("Outer", (2.5, 2.2), (7.0, 7.0), 1.95, 0.08, BOLT3)
        bolt("Outer", (2.7, 2.0), (8.0, 2.9), 1.85, -0.02, BOLT3)
        bolt("Inner", (1.3, 1.0), (5.0, -1.2), 1.7, -0.12)
        spark("Inner", ((0.8, 0.5), (1.3, 0.75), (1.2, 1.2), (1.85, 1.3), (1.75, 1.75), (2.6, 2.0)), 0.75)
        cloud(W, "Inner", (0.85, -0.05), 1.25, seed=1, d=0.42, **storm)
        cloud(W, "Outer", (2.65, 2.15), 1.12, seed=8, d=0.4, **storm)
    else:
        bolt("Outer", (1.6, -1.55), (5.3, -3.5), 1.5, 0.0)
        bolt("Inner", (0.85, -1.0), (2.3, -4.6), 1.35, -0.1)
        cloud(W, "Inner", (0.75, -0.95), 0.72, seed=3, d=0.26, **storm)
        cloud(W, "Outer", (1.75, -1.65), 0.78, seed=6, d=0.26, **storm)


def cw(pts):
    """counter-clockwise, as inset() wants it"""
    pts = [Vector(p[:2]) for p in pts]
    return pts if sum(a.x * b.y - b.x * a.y for a, b in zip(pts, pts[1:] + pts[:1])) > 0 else pts[::-1]


# T4: ducted fans on swept blades
PIVOT["AeroJets"] = dict(Top=((0.5, 0.1), (2.75, 1.75)), Bottom=((0.5, -0.8), (2.1, -1.75)))
HULL, HULL2, SLATE, SLATE2, AMBER, INK = (240, 244, 250), (206, 216, 232), (86, 98, 124), (56, 66, 90), (255, 196, 48), (40, 46, 62)
FANS = dict(Top=((2.75, 1.75), 1.45), Bottom=((2.1, -1.75), 0.95))


@tier("AeroJets", tint=(46, 66, 120), extras=None,
      glow={(ly, sg): (56, 226, 255) for ly in ("Top", "Bottom") for sg in ("Inner", "Outer")} | {"Red": (255, 70, 70)})
def jets(W):
    (cx, cz), R = FANS[W.layer]
    up = 1 if W.layer == "Top" else -1
    k = R / 1.45
    W.ring("Inner", (cx, cz, 0.35 * k), R, 0.17 * k, 0.52 * k, HULL, n=28, sec=SOFT, sm=False)
    W.ring("Inner", (cx, cz, 0.35 * k), R * 0.985, 0.1 * k, 0.57 * k, SLATE, n=28, sec=BOX, sm=False)
    W.ring("Inner", (cx, cz, 0.36 * k), R + 0.16 * k, 0.05 * k, 0.12 * k, WHITE, n=28, sec=BOX, cls=True)
    for i in range(3):                              # stators in front of the fan
        a = 90 + 120 * i
        W.box("Inner", (cx + R * 0.55 * cos(rad(a)), cz + R * 0.55 * sin(rad(a)), -0.02), (R * 0.9, 0.12 * k, 0.1 * k), SLATE2, a)
    # strut from the spine
    a = math.atan2(cz, cx - 0.2)
    e = Vector((cx - R * cos(a) * 0.95, cz - R * sin(a) * 0.95))
    W.tube("Inner", [(0.3, 0.12 * up - (0 if up > 0 else 0.65), 0.35), (e.x, e.y, 0.35)], 0.36 * k, HULL2, 0.3 * k, SOFT, sm=False)
    W.tube("Inner", [(0.42, 0.2 * up - (0 if up > 0 else 0.65), 0.35), (e.x * 0.8 + 0.1, e.y * 0.8, 0.35)], 0.2 * k, SLATE, 0.37 * k, SOFT, sm=False)
    if up > 0:
        blade = [(3.75, 2.95), (6.9, 5.35), (7.35, 5.15), (6.75, 3.5), (4.25, 1.55)]
        W.plate("Outer", blade, 0.16, 0.5, HULL, 0.09, stud=True)
        W.plate("Outer", [(4.35, 1.75), (6.45, 3.42), (6.05, 2.35), (4.3, 1.1)], 0.2, 0.42, HULL2, 0.05, stud=True)       # flap
        W.plate("Outer", [(4.2, 0.95), (5.7, 1.95), (5.0, 0.85), (4.05, 0.45)], 0.22, 0.38, SLATE, 0.04)
        lead, trail = (Vector(blade[0]), Vector(blade[1])), (Vector(blade[4]), Vector(blade[3]))
        for i in range(5):                          # hazard bars across the blade, a hair proud of it
            q = [lead[0].lerp(lead[1], 0.5 + 0.055 * j).lerp(trail[0].lerp(trail[1], 0.42 + 0.06 * j), k) for j, k in ((i, 0.2), (i + 1, 0.2), (i + 1, 0.94), (i, 0.94))]
            W.plate("Outer", q, 0.2, 0.64, AMBER if i % 2 == 0 else INK, 0.0)
        W.plate("Outer", [(6.75, 5.2), (7.35, 6.5), (7.75, 6.35), (7.45, 5.05)], 0.2, 0.46, SLATE, 0.06)                    # winglet
        W.box("Outer", (7.5, 6.32, 0.33), (0.42, 0.16, 0.36), WHITE, -20, cls="Red")
        W.tube("Outer", [(3.95, 2.93, 0.52), (6.75, 5.03, 0.52)], 0.05, WHITE, 0.06, BOX, cls=True)
        W.ring("Outer", (cx, cz, 0.35), R + 0.05, 0.2, 0.3, SLATE, a0=-22, a1=62, n=8, sec=SOFT, sm=False)                   # the hinge
    else:
        W.plate("Outer", [(2.95, -1.95), (5.2, -3.1), (5.45, -3.5), (4.6, -3.6), (2.7, -2.7)], 0.14, 0.4, HULL, 0.07, stud=True)
        W.plate("Outer", [(2.6, -2.75), (4.2, -3.65), (3.7, -4.0), (2.3, -3.0)], 0.16, 0.34, SLATE, 0.04)
        W.box("Outer", (5.25, -3.35, 0.27), (0.36, 0.14, 0.32), WHITE, -40, cls="Red")
        W.tube("Outer", [(3.05, -2.1, 0.41), (5.05, -3.12, 0.41)], 0.045, WHITE, 0.05, BOX, cls=True)
        W.ring("Outer", (cx, cz, 0.24), R + 0.04, 0.15, 0.22, SLATE, a0=-75, a1=5, n=8, sec=SOFT, sm=False)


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
            g2.s, gg2.s = g.s, gg.s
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


SPIN, GLOWS = {}, {}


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
                    r = R * (0.2 + 0.72 * u)
                    s, tw = (v - 0.5) * R * (0.34 + 0.3 * u), rad(48 - 20 * u)
                    b = s * cos(tw)
                    return (cx + r * ca - b * sa, cz + r * sa + b * ca, 0.36 * k + s * sin(tw))
                W.sheet(g, fn, 2, 1, 0.05 * k, (64, 76, 102) if i % 3 else AMBER, sm=False)
            W.gem(g, (cx, cz, 0.1 * k), (cx, cz, 0.95 * k), 0.34 * k, SLATE2, 8, 0.2, 0.45, 0.9)
            W.ring(gg, (cx, cz, 0.62 * k), 0.24 * k, 0.05 * k, 0.05 * k, WHITE, n=10, sec=BOX, cls=True)
        spinner(W, "Fan" + ly, (cx, cz, 0.36 * k), ly + "Inner", draw, extras, dirs, speed=9.0, glow=(56, 226, 255), jet=True)
    return dirs


TIERS["AeroJets"]["extra"] = jet_fans

# T5: crescent moons with crystals hanging in their hollows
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


@tier("LunarShards", tint=(64, 84, 182),
      glow={(ly, sg): (150, 236, 255) for ly in ("Top", "Bottom") for sg in ("Inner", "Outer")})
def moons(W):
    def crescent(seg, p0, p1, spread, w, d, crystals, craters):
        c, R, path = arch(p0, p1, spread, d)
        half = lambda t: 0.03 + w * sin(pi * t) ** 0.8                              # noqa: E731
        W.tube(seg, path, half, lambda t, a: mixc(MOON, MOON2, 0.75 if 0.45 < a < 0.95 else 0.1), lambda t: 0.05 + 0.3 * w * sin(pi * t) ** 0.7, BAND, soft=0.45)
        for t, q, r in craters:                     # dimples: a dark floor in a pale rim, on both faces
            p = at(path, t)
            u = Vector((p.x - c.x, p.y - c.y, 0)).normalized()
            p = p + u * q * half(t)
            h = 0.3 * w * sin(pi * t) ** 0.7
            for k in (1, -1):
                o = p + Vector((0, 0, k * (h + 0.02)))
                W.ring(seg, o, r, r * 0.22, 0.06, MOON, n=9, sec=BOX)
                W.ball(seg, o, r * 0.95, MOON2, (1, 1, 0.12), 4, 9)
        rim = [p - Vector((p.x - c.x, p.y - c.y, 0)).normalized() * (half(i / 16) + 0.02) for i, p in enumerate(path)][1:-1]
        W.tube(seg, rim, 0.055, WHITE, 0.09, BOX, cls=True)
        for t, ang, L, r in crystals:
            p = at(path, t)
            u = Vector((p.x - c.x, p.y - c.y, 0)).normalized()
            o = p - u * (half(t) + 0.42)
            e = o + Vector((cos(rad(ang)), sin(rad(ang)), -0.03)) * L
            W.gem(seg, o, e, r, lambda v, o=o, L=L: mixc(ICE, ICE2, smooth(0.1, 0.95, (v - o).length / L)), 6)
            W.box(seg, o.lerp(p - u * half(t), 0.55), (0.13, 0.13, 0.13), WHITE, 45, cls=True)

    if W.layer == "Top":
        crescent("Inner", (0.45, -0.1), (2.85, 2.35), 68, 0.42, 0.1,
                 ((0.4, -62, 1.7, 0.24), (0.58, -52, 2.05, 0.27), (0.76, -44, 2.3, 0.28)), ((0.5, 0.0, 0.2), (0.36, 0.2, 0.12)))
        crescent("Outer", (2.5, 2.1), (7.15, 5.2), 74, 0.62, 0.22,
                 ((0.3, -42, 2.5, 0.3), (0.45, -33, 2.8, 0.33), (0.6, -24, 2.7, 0.32), (0.75, -14, 2.2, 0.28)),
                 ((0.5, 0.05, 0.3), (0.35, 0.15, 0.17), (0.65, -0.2, 0.18), (0.76, 0.1, 0.12)))
        W.ball("Outer", (2.7, 2.3, 0.35), 0.6, lambda v: mixc(MOON, MOON2, 0.5 * vnoise(v.x * 3, v.y * 3, 3)), rows=7, cols=12, soft=0.45)
        for x, z, r in ((2.55, 2.45, 0.17), (2.9, 2.2, 0.13), (2.6, 2.02, 0.1)):
            W.ball("Outer", (x, z, 0.35 + math.sqrt(0.36 - (x - 2.7) ** 2 - (z - 2.3) ** 2)), r, MOON2, (1, 1, 0.3), 4, 8)
    else:
        crescent("Outer", (1.3, -1.3), (5.0, -3.0), 70, 0.42, 0.12,
                 ((0.3, -76, 1.7, 0.22), (0.5, -64, 1.9, 0.24), (0.7, -50, 1.7, 0.22)), ((0.5, 0.0, 0.2), (0.36, 0.1, 0.12)))
        crescent("Inner", (0.35, -0.75), (1.75, -1.5), 50, 0.24, 0.14, ((0.3, -84, 1.5, 0.19), (0.68, -72, 1.75, 0.2)), ((0.5, 0.0, 0.11),))


# T6: shooting stars, their tails for feathers
PIVOT["GalaxyWings"] = dict(Top=((0.4, 0.15), (2.75, 2.3)), Bottom=((0.45, -0.75), (1.75, -1.65)))
NIGHT, VIOLET, PINK, GOLD, GOLD2 = (58, 32, 140), (140, 64, 236), (255, 120, 236), (255, 206, 78), (255, 170, 44)


@tier("GalaxyWings", tint=(64, 22, 122),
      glow={(ly, sg): (255, 150, 246) for ly in ("Top", "Bottom") for sg in ("Inner", "Outer")} | {"Star": (255, 244, 190)})
def comets(W):
    def comet(seg, p0, p1, p2, p3, R, w, d, turn):
        path = [p + Vector((0, 0, d)) for p in bez(p0, p1, p2, p3, 9)]
        col = lambda t, a: mixc(mixc(NIGHT, VIOLET, smooth(0, 0.5, t)), PINK, smooth(0.5, 1.0, t))      # noqa: E731
        W.tube(seg, path, lambda t: 0.1 + (w - 0.1) * smooth(0, 0.95, t) ** 0.8, col, lambda t: 0.07 + 0.1 * t, BAND)
        for q0, q1, o in ((0.2, 0.86, 0.0), (0.46, 0.9, 0.55), (0.52, 0.9, -0.55)):         # streaks of light down the tail
            pts = []
            for i in range(6):
                t = q0 + (q1 - q0) * i / 5
                p, e = at(path, t), at(path, min(1, t + 0.02)) - at(path, t - 0.02)
                pts.append(p + Vector((-e.y, e.x, 0)).normalized() * o * (0.1 + (w - 0.1) * smooth(0, 0.95, t) ** 0.8))
            W.tube(seg, pts, lambda t: 0.012 + 0.045 * sin(pi * t), WHITE, lambda t: 0.1 + 0.09 * t, BOX, cls=True)
        c = path[-1]
        W.star(seg, c, R, GOLD, 0.5, 0.62 * R, turn)
        W.star(seg, c, R * 0.52, WHITE, 0.5, 0.84 * R, turn, cls="Star")

    def spark(seg, x, z, r, d=0.1, col=GOLD):
        W.star(seg, (x, z, d), r, col, 0.3, r * 0.7, 90, 4)

    if W.layer == "Top":
        comet("Outer", (2.6, 2.3), (3.6, 4.2), (4.9, 5.6), (6.2, 6.1), 0.95, 0.46, 0.18, 80)
        comet("Outer", (2.7, 2.2), (4.0, 3.6), (5.6, 4.3), (7.0, 3.9), 0.9, 0.44, 0.08, 60)
        comet("Outer", (2.7, 2.0), (4.0, 2.7), (5.3, 2.7), (6.5, 1.8), 0.82, 0.4, -0.02, 40)
        comet("Inner", (1.5, 1.3), (2.9, 1.6), (4.2, 1.2), (5.0, 0.2), 0.74, 0.38, -0.1, 25)
        comet("Inner", (0.9, 0.7), (1.9, 0.7), (2.9, 0.1), (3.4, -0.95), 0.66, 0.34, -0.16, 10)
        W.tube("Inner", bez((0.35, -0.1, 0.25), (0.7, 1.0, 0.25), (1.6, 2.0, 0.25), (2.7, 2.3, 0.25), 9), lambda t: 0.26 - 0.08 * t, GOLD2, 0.2, BAND)
        W.star("Outer", (2.65, 2.25, 0.34), 0.72, GOLD, 0.5, 0.5, 70)
        W.star("Outer", (2.65, 2.25, 0.34), 0.36, WHITE, 0.5, 0.66, 70, cls="Star")
        W.star("Inner", (0.75, 0.1, 0.4), 0.6, GOLD, 0.5, 0.46, 90)
        for x, z, r in ((5.2, 5.05, 0.22), (6.3, 5.0, 0.16), (5.9, 3.0, 0.2), (4.5, 3.6, 0.15)):
            spark("Outer", x, z, r)
        for x, z, r in ((4.2, 1.9, 0.17), (3.9, 0.2, 0.2), (2.6, 0.9, 0.14)):
            spark("Inner", x, z, r)
    else:
        comet("Outer", (1.6, -1.6), (2.8, -1.5), (4.0, -1.9), (4.8, -2.8), 0.68, 0.34, 0.06, 20)
        comet("Outer", (1.6, -1.8), (2.5, -2.2), (3.2, -3.0), (3.4, -4.1), 0.62, 0.32, -0.02, 0)
        comet("Inner", (0.9, -1.2), (1.4, -1.9), (1.8, -3.0), (1.7, -4.1), 0.52, 0.28, -0.1, -10)
        W.tube("Inner", bez((0.4, -0.6, 0.15), (0.8, -0.9, 0.15), (1.2, -1.3, 0.15), (1.7, -1.65, 0.15), 5), 0.15, GOLD2, 0.14, BAND)
        W.star("Outer", (1.7, -1.65, 0.24), 0.46, GOLD, 0.5, 0.36, 60)


# T7: a dragon of rock and lava
PIVOT["MagmaWings"] = dict(Top=((0.4, 0.15), (2.7, 2.55)), Bottom=((0.45, -0.75), (1.7, -1.55)))
ROCK, ROCK2, LAVA0, LAVA1, LAVA2 = (74, 50, 58), (48, 32, 42), (120, 22, 24), (240, 84, 22), (255, 206, 70)


@tier("MagmaWings", tint=(96, 20, 26),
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
            pts = [e - t * 0.1, e + t * claw * 0.4 + side * 0.04 * claw, e + t * claw * 0.75 + side * 0.17 * claw, e + t * claw + side * 0.42 * claw]
            W.tube(seg, pts, lambda q: r1 * 1.15 * (1 - q) + 0.012, lambda q, a: mixc(ROCK2, LAVA2, smooth(0.45, 1, q)), sec=6, sm=False)

    def skin(seg, A, B, d, scallop=0.26, sag=0.2, drips=2, seed=0):
        """lava stretched between two bones: dark at the root, bright at the torn hem, with drops on it"""
        def fn(u, v):
            q = u * (1 - scallop * sin(pi * v) * u)
            p = at(A, q).lerp(at(B, q), v)
            return p + Vector((0, 0, d - sag * sin(pi * v) * u))
        def col(u, v):
            k = u + 0.14 * (vnoise(u * 5, v * 5, seed) - 0.5)
            return mixc(mixc(LAVA0, LAVA1, smooth(0.05, 0.6, k)), LAVA2, smooth(0.62, 1.0, k))
        W.sheet(seg, fn, 6, 6, 0.07, col)
        for j in range(2):                          # cracks of light
            v0 = 0.32 + 0.34 * j
            pts = [v3(fn(0.2 + 0.68 * i / 4, v0 + 0.08 * (hsh(i, j, seed) - 0.5) * 2)) for i in range(5)]
            W.tube(seg, pts, lambda t: 0.018 + 0.04 * t, WHITE, 0.075, BOX, cls=True)
        for j in range(drips):
            v = 0.3 + 0.4 * j / max(1, drips - 1)
            p = v3(fn(1.0, v))
            L = 0.34 + 0.3 * hsh(j, seed, 4)
            W.gem(seg, p + Vector((0, 0.1, 0)), p + Vector((0.03, -L, 0)), 0.09, WHITE, 6, 0.55, 0.8, 0.95, cls=True)

    if W.layer == "Top":
        arm = bez((0.4, -0.1, 0.12), (0.6, 1.3, 0.12), (1.5, 2.5, 0.12), (2.75, 2.6, 0.12), 10)
        f1 = bez((2.7, 2.6, 0.16), (4.0, 4.4, 0.16), (5.4, 5.4, 0.16), (6.9, 5.5, 0.16), 10)
        f2 = bez((2.7, 2.5, 0.08), (4.4, 3.5, 0.08), (5.9, 3.3, 0.08), (7.1, 2.0, 0.08), 10)
        f3 = bez((2.7, 2.4, 0.0), (3.9, 2.2, 0.0), (4.9, 1.0, 0.0), (5.4, -0.7, 0.0), 10)
        f4 = bez((2.55, 2.4, -0.14), (3.2, 1.6, -0.14), (3.6, 0.1, -0.14), (3.5, -1.5, -0.14), 10)
        hem = bez((0.5, 0.0, -0.14), (0.8, -0.7, -0.14), (1.0, -1.3, -0.14), (1.2, -2.0, -0.14), 10)
        bone("Inner", arm, 0.34, 0.27, 5, seed=1)
        for i, (f, r) in enumerate(((f1, 0.25), (f2, 0.21), (f3, 0.19))):
            bone("Outer", f, r, 0.1, 6, 0.75, seed=3 + i)
        bone("Inner", f4, 0.18, 0.09, 5, 0.6, seed=7)
        skin("Outer", f1, f2, 0.1, seed=2)
        skin("Outer", f2, f3, 0.02, seed=5)
        skin("Inner", f4, hem, -0.14, seed=8, scallop=0.2)
        skin("Outer", f3, [p + Vector((0, 0, -0.05)) for p in f4], -0.08, seed=11, scallop=0.2, drips=1)
        W.tube("Outer", [(2.7, 2.6, 0.12), (2.75, 3.1, 0.12), (2.65, 3.5, 0.12), (2.35, 3.85, 0.12)], lambda t: 0.2 * (1 - t) + 0.012,
               lambda t, a: mixc(ROCK2, LAVA2, smooth(0.45, 1, t)), sec=6, sm=False)                                         # thumb claw
        W.ball("Outer", (2.7, 2.55, 0.16), 0.36, ROCK, rows=4, cols=6, sm=False)
        W.ball("Outer", (2.7, 2.55, 0.42), 0.17, WHITE, rows=4, cols=6, sm=False, cls=True)
    else:
        arm = bez((0.4, -0.55, 0.1), (0.7, -0.9, 0.1), (1.1, -1.4, 0.1), (1.75, -1.55, 0.1), 6)
        f1 = bez((1.7, -1.5, 0.1), (2.9, -1.4, 0.1), (4.1, -1.9, 0.1), (4.9, -3.0, 0.1), 8)
        f2 = bez((1.65, -1.6, 0.02), (2.4, -2.2, 0.02), (2.9, -3.1, 0.02), (2.9, -4.2, 0.02), 8)
        f3 = bez((0.9, -1.1, -0.1), (1.2, -1.9, -0.1), (1.4, -2.8, -0.1), (1.3, -3.7, -0.1), 8)
        bone("Inner", arm, 0.24, 0.19, 3, seed=21)
        bone("Outer", f1, 0.18, 0.08, 5, 0.6, seed=22)
        bone("Outer", f2, 0.16, 0.08, 5, 0.5, seed=23)
        skin("Outer", f1, f2, 0.04, seed=24)
        skin("Inner", [p + Vector((0, 0, -0.08)) for p in f2], f3, -0.08, seed=25, drips=1)


# T8: four ringed worlds
PIVOT["SaturnWings"] = dict(Top=((0.4, 0.15), (2.2, 1.9)), Bottom=((0.45, -0.75), (1.6, -1.6)))
WORLDS = dict(Top=((4.55, 3.15), 1.12, 3.45, 37), Bottom=((3.15, -2.45), 0.72, 2.15, -37))       # middle, planet, widest ring, heading
CREAM, SAND, FROST, DEEP = (240, 190, 112), (206, 120, 46), (104, 192, 244), (30, 92, 200)


@tier("SaturnWings", tint=(36, 50, 150), lift=0.06,
      glow={(ly, sg): (150, 236, 255) for ly in ("Top", "Bottom") for sg in ("Inner", "Outer")})
def saturn(W):
    (cx, cz), r, R, head = WORLDS[W.layer]
    k = r / 1.12
    M = Matrix.Rotation(rad(head), 3, "Z") @ Matrix.Rotation(rad(LEAN), 3, "X")
    ax = M @ Vector((0, 0, 1))
    bands = [DEEP, FROST, CREAM, SAND, CREAM, (228, 156, 72), CREAM, FROST, DEEP]

    def striped(v):
        h = (v - Vector((cx, cz, 0.3))).dot(ax) / r
        return bands[max(0, min(8, int((h + 1) * 4.5)))]
    # the ball is laid along its axis, so the stripes follow the ring
    vs, fs, rows, cols = [], [], 10, 12
    c = Vector((cx, cz, 0.3))
    for i in range(rows + 1):
        a = pi * i / rows
        vs += [c + M @ Vector((r * sin(a) * cos(2 * pi * j / cols), r * sin(a) * sin(2 * pi * j / cols), r * cos(a))) for j in range(cols)]
    for i in range(rows):
        for j in range(cols):
            q = (j + 1) % cols
            f = (i * cols + j, i * cols + q, (i + 1) * cols + q, (i + 1) * cols + j)
            fs.append(f if 0 < i < rows - 1 else (f[0], f[2], f[3]) if i == 0 else (f[0], f[1], f[2]))
    W.put("Outer", vs, fs, [striped(v) for v in vs], True)
    s = 1 if W.layer == "Top" else -1
    e = Vector((cx - r * 0.7 * cos(rad(head)), cz - r * 0.7 * sin(rad(head))))
    mid = Vector(PIVOT["SaturnWings"][W.layer][1])
    a0 = Vector((0.4, 0.0 if s > 0 else -0.65))
    W.tube("Inner", bez((a0.x, a0.y, 0.2), (a0.x + 0.3, a0.y + 0.9 * s, 0.2), (mid.x - 0.7, mid.y - 0.1 * s, 0.2), (mid.x + 0.1, mid.y + 0.05 * s, 0.2), 7),
           lambda t: (0.3 - 0.08 * t) * k ** 0.5, SAND, lambda t: 0.22 * k ** 0.5, BAND)
    W.tube("Outer", bez((mid.x, mid.y, 0.2), (mid.x + 0.6, mid.y + 0.5 * s, 0.2), (e.x - 0.5, e.y - 0.35 * s, 0.25), (e.x, e.y, 0.3), 5), 0.2 * k ** 0.5, SAND, 0.18 * k ** 0.5, BAND)
    W.gem("Outer", (mid.x - 0.5 * k, mid.y - 0.42 * s * k, 0.3), (mid.x + 0.55 * k, mid.y + 0.45 * s * k, 0.3), 0.4 * k, FROST, 6, 0.3, 0.6, 1.0)
    W.gem("Outer", (mid.x - 0.4 * k, mid.y - 0.34 * s * k, 0.36), (mid.x + 0.45 * k, mid.y + 0.37 * s * k, 0.36), 0.26 * k, WHITE, 6, 0.3, 0.6, 1.0, deep=1.7, cls=True)
    # ice splinters off the shoulder
    for a, L in (((-20, 2.5), (-48, 2.2), (-76, 1.7)) if s > 0 else ((-80, 1.9), (-60, 1.6))):
        o = Vector((0.7, 0.2 if s > 0 else -0.95, 0.12))
        d = Vector((cos(rad(a)), sin(rad(a)), 0))
        W.gem("Inner", o, o + d * L, 0.26 * k ** 0.5, lambda v, o=o, L=L: mixc(FROST, DEEP, smooth(0.2, 1, (v - o).length / L)), 6)


LEAN = -64                                      # the lit side of the rings faces the camera behind and above


def saturn_rings(cfg, rmps, extras):
    dirs = {}
    for ly in ("Top", "Bottom"):
        W = Wing(ly, POSES[ly], {}, cfg["tint"], cfg.get("lift", 0.45))
        (cx, cz), r, R, head = WORLDS[ly]
        c, tilt = (cx, cz, 0.3), (head, LEAN)
        M = Matrix.Rotation(rad(head), 3, "Z") @ Matrix.Rotation(rad(LEAN), 3, "X")

        def inner(W, g, gg):
            W.ring(g, c, R * 0.52, R * 0.055, 0.05, SAND, n=26, tilt=tilt, sec=BOX, sm=False)
            W.ring(g, c, R * 0.62, R * 0.03, 0.05, CREAM, n=26, tilt=tilt, sec=BOX, sm=False)

        def outer(W, g, gg):
            W.ring(g, c, R * 0.79, R * 0.1, 0.055, FROST, n=30, tilt=tilt, sec=BOX, sm=False)
            W.ring(g, c, R * 0.79, R * 0.035, 0.075, DEEP, n=30, tilt=tilt, sec=BOX, sm=False)
            W.ring(gg, c, R * 0.925, R * 0.012, 0.06, WHITE, n=30, tilt=tilt, sec=BOX, cls=True)
            for i in range(18):                     # the outermost band is loose ice
                a = 2 * pi * (i + 0.6 * hsh(i, 1, 2)) / 18
                q, s = R * (0.97 + 0.05 * hsh(i, 2, 5)), R * (0.035 + 0.035 * hsh(i, 3, 7))
                p = Vector(c) + M @ Vector((q * cos(a), q * sin(a), 0.1 * (hsh(i, 5, 1) - 0.5)))
                W.box(g, p, (s * 1.5, s, s), (FROST, CREAM, DEEP)[i % 3], 360 * hsh(i, 4, 4), 90 * hsh(i, 6, 4))
        ax = tuple(M @ Vector((0, 0, 1)))
        spinner(W, "RingIn" + ly, c, ly + "Outer", inner, extras, dirs, ax, 0.9)
        spinner(W, "RingOut" + ly, c, ly + "Outer", outer, extras, dirs, ax, -0.55, glow=(255, 176, 60))
    return dirs


TIERS["SaturnWings"]["extra"] = saturn_rings


# T9: a swarm of hexagon shields under a small mothership
PIVOT["CyberWings"] = dict(Top=((0.5, 0.15), (2.45, 1.75)), Bottom=((0.45, -0.75), (1.6, -1.6)))
STEEL, STEEL2, ULTRA = (52, 50, 78), (84, 80, 124), (168, 96, 255)


@tier("CyberWings", tint=(34, 20, 84),
      glow={(ly, sg): (96, 255, 156) for ly in ("Top", "Bottom") for sg in ("Inner", "Outer")} | {"Violet": (176, 96, 255), "Holo": (70, 255, 150)})
def swarm(W):
    def tile(seg, x, z, r, a, kind, d=0.0):
        c = (x, z, d)
        W.ring(seg, c, r * 0.88, r * 0.13, 0.13, STEEL if kind else STEEL2, a, a + 360, 6, sec=BOX, sm=False)
        W.ring(seg, c, r * 1.02, r * 0.035, 0.07, WHITE, a, a + 360, 6, sec=BOX, cls="Violet")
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
        """honeycomb rows from o: rows = how many cells each has; those past `wrist` cells ride on the Outer"""
        e1 = Vector((cos(rad(head)), sin(rad(head))))
        e2 = Vector((cos(rad(head - 60)), sin(rad(head - 60))))
        for j, (i0, n) in enumerate(rows):
            for i in range(i0, n):
                far = max(0.0, i + 0.5 * j - wrist) / 4.5
                q = Vector(o) + (e1 * i + e2 * j) * p + (e1 + e2 * 0.25 * j) * 0.32 * far * far * p      # the far ones drift apart
                W_seg = "Outer" if i + 0.5 * j > wrist else "Inner"
                tile(W_seg, q.x, q.y, r * (1 - 0.34 * far), head + 30, kinds[(i * 2 + j * 3) % len(kinds)], 0.1 + 0.16 * hsh(i, j, 3) - 0.1 * j)

    if W.layer == "Top":
        comb((1.05, 0.85), 39, 1.2, ((0, 6), (0, 5), (0, 4)), 1.4, 0.64, (2, 1, 0, 1, 2, 1))
        W.tube("Inner", [(0.3, 0.0, 0.3), (1.05, 0.85, 0.3), (2.0, 1.6, 0.3)], 0.17, STEEL2, 0.14, SOFT, sm=False)
        W.tube("Inner", [(0.4, 0.1, 0.46), (1.05, 0.85, 0.46), (1.9, 1.52, 0.46)], 0.045, WHITE, 0.03, BOX, cls="Violet")
        W.gem("Outer", (2.42, 1.85, 0.16), (2.42, 1.85, 0.62), 0.3, STEEL2, 6, 0.1, 0.7, 0.7)
        W.gem("Outer", (2.42, 1.85, 0.2), (2.42, 1.85, 0.68), 0.16, WHITE, 6, 0.1, 0.8, 0.8, cls=True)
    else:
        comb((1.15, -1.15), -38, 0.92, ((0, 4), (0, 3)), 0.6, 0.49, (1, 2, 1, 0))
        W.tube("Inner", [(0.35, -0.6, 0.2), (1.15, -1.15, 0.2)], 0.13, STEEL2, 0.12, SOFT, sm=False)


def lathe(W, g, c, prof, col, n=16, axis=None, **kw):
    """a turned shape round the depth axis at c: prof = (radius, depth) from one end to the other"""
    c, vs, fs, cs = v3(c), [], [], []
    for i, (r, d) in enumerate(prof):
        for j in range(n):
            a = 2 * pi * j / n
            vs.append(c + Vector((r * cos(a), r * sin(a), d)))
            cs.append(col[i] if isinstance(col, list) else col)
    for i in range(len(prof) - 1):
        for j in range(n):
            k = (j + 1) % n
            fs.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j))
    fs.append(tuple(reversed(range(n))))
    fs.append(tuple(range((len(prof) - 1) * n, len(prof) * n)))
    W.put(g, vs, fs, cs, **kw)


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
    c = (0, 0.05, 0.62)
    lathe(W, g, c, [(0.3, -0.34), (0.62, -0.2), (1.02, 0.0), (0.98, 0.08), (0.62, 0.2), (0.5, 0.22)],
          [STEEL, STEEL2, STEEL2, STEEL2, STEEL, STEEL], 18, sm=False)
    lathe(W, gg, c, [(0.46, 0.2), (0.42, 0.34), (0.27, 0.46), (0.1, 0.5)], WHITE, 12, sm=True, cls=True)
    for i in range(9):
        a = 2 * pi * i / 9
        W.box(gg, (0.8 * cos(a), 0.05 + 0.8 * sin(a), 0.62 + 0.14), (0.16, 0.16, 0.1), WHITE, math.degrees(a), cls=True)


TIERS["CyberWings"]["extra"] = hub("Saucer", (0, 0.05, 0.62), saucer, 1.4, (96, 255, 156))


# T10: light bent round a black hole, hot by the hole and cold at the rim
PIVOT["HorizonWings"] = dict(Top=((0.5, 0.15), (2.6, 1.9)), Bottom=((0.45, -0.75), (1.9, -1.9)))
VOID, VOID2 = (20, 14, 38), (62, 34, 120)
HEAT = [(255, 246, 214), (255, 214, 110), (255, 156, 54), (255, 92, 70), (238, 66, 150), (170, 70, 246), (98, 72, 250), (66, 110, 255)]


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

    def rib(seg, p0, p1, p2, p3, w, d):
        """a black glass scythe with a burning edge"""
        path = [p + Vector((0, 0, d)) for p in bez(p0, p1, p2, p3, 10)]
        f = lambda t: 0.01 + w * (1 - t) ** 0.6 * (0.55 + 0.45 * sin(pi * min(1, t * 1.6)))       # noqa: E731
        W.tube(seg, path, f, lambda t, a: mixc(VOID, VOID2, 0.2 + 0.7 * t), lambda t: 0.05 + 0.35 * f(t), BAND)
        edge = []
        for i in range(9):
            t = 0.04 + 0.92 * i / 8
            e = at(path, min(1, t + 0.02)) - at(path, t - 0.02)
            edge.append(at(path, t) + Vector((-e.y, e.x, 0)).normalized() * f(t))
        W.tube(seg, edge, lambda t: 0.045 * (1 - 0.6 * t), WHITE, 0.06, BOX, cls=True)

    def debris(seg, R, a, r, seed):
        x, z = R * cos(rad(a)), 0.05 + R * sin(rad(a))
        W.gem(seg, (x - r, z - r * 0.4, 0.12), (x + r, z + r * 0.5, 0.05), r * 0.62, VOID2, 5, 0.3, 0.62, 0.9, seed)

    if W.layer == "Top":
        rib("Inner", (0.5, 0.35), (1.0, 1.5), (1.9, 2.0), (3.2, 2.3), 0.4, 0.0)
        rib("Inner", (0.6, 0.0), (1.9, 0.5), (3.4, 0.2), (4.7, -0.9), 0.36, -0.1)
        rib("Outer", (2.4, 1.85), (3.6, 3.6), (5.0, 5.3), (7.2, 6.3), 0.42, 0.02)
        rib("Outer", (2.5, 1.7), (4.4, 2.6), (6.0, 2.9), (8.0, 2.2), 0.4, -0.06)
        streak("Inner", 1.95, -44, 84, 0.17, 0, 0.3, True)
        streak("Inner", 2.62, -58, 60, 0.21, 1, 0.24)
        streak("Inner", 3.35, -36, 40, 0.24, 2, 0.18, True)
        streak("Outer", 3.45, 44, 84, 0.2, 2, 0.24)
        streak("Outer", 4.15, 2, 74, 0.28, 3, 0.2, True)
        streak("Outer", 5.02, -8, 62, 0.31, 4, 0.16)
        streak("Outer", 5.95, 6, 60, 0.33, 5, 0.12, "Cold")
        streak("Outer", 6.95, 12, 52, 0.32, 6, 0.08)
        streak("Outer", 7.9, 20, 46, 0.26, 7, 0.04)
        for R, a, r in ((4.6, 70, 0.17), (6.5, 58, 0.14), (7.45, 53, 0.11), (6.5, 7, 0.16), (7.5, 14, 0.12), (8.4, 34, 0.1)):
            debris("Outer", R, a, r, R)
        for R, a, r in ((3.0, -42, 0.15), (3.9, -26, 0.16), (4.3, -14, 0.11)):
            debris("Inner", R, a, r, R)
    else:
        rib("Inner", (0.45, -0.5), (0.9, -1.1), (1.4, -1.6), (2.2, -2.3), 0.3, 0.0)
        rib("Outer", (1.75, -1.75), (2.7, -2.5), (3.6, -3.1), (4.9, -3.4), 0.28, 0.0)
        streak("Inner", 2.35, -80, -34, 0.17, 1, 0.16, True)
        streak("Outer", 3.05, -80, -32, 0.22, 3, 0.14)
        streak("Outer", 3.85, -76, -30, 0.25, 4, 0.1, "Cold")
        streak("Outer", 4.7, -68, -30, 0.24, 6, 0.06)
        for R, a, r in ((4.3, -78, 0.12), (5.3, -52, 0.13), (5.2, -36, 0.1)):
            debris("Outer", R, a, r, R)


def blackhole(W, g, gg):
    c = (0, 0.05, 0.75)
    W.ball(g, c, 0.86, (10, 7, 18), rows=9, cols=14, soft=0.0)
    W.ring(gg, c, 1.0, 0.045, 0.045, WHITE, n=24, sec=BOX, cls=True)
    W.ring(gg, c, 1.32, 0.13, 0.03, WHITE, n=24, tilt=(14, 74), sec=BOX, cls=True)
    W.ring(g, c, 1.56, 0.1, 0.035, HEAT[2], n=24, tilt=(14, 74), sec=BOX, sm=False)
    W.ring(g, c, 1.76, 0.08, 0.03, HEAT[4], n=24, tilt=(14, 74), sec=BOX, sm=False)


TIERS["HorizonWings"]["extra"] = hub("HorizonOrb", (0, 0.05, 0.75), blackhole, 0.0, (255, 214, 120))


# T11: golden harps on marble columns
PIVOT["OlympianWings"] = dict(Top=((0.45, 0.0), (2.6, 2.25)), Bottom=((0.45, -0.75), (1.7, -1.7)))
MARBLE, MARBLE2, AUR, AUR2 = (252, 248, 240), (222, 214, 206), (255, 206, 74), (232, 160, 40)


@tier("OlympianWings", tint=(150, 104, 70),
      glow={(ly, sg): (255, 246, 206) for ly in ("Top", "Bottom") for sg in ("Inner", "Outer")})
def harps(W):
    def gold(seg, path, w, h=None, **kw):
        W.tube(seg, path, w, lambda t, a: mixc(AUR2, AUR, 0.5 + 0.5 * sin(2 * pi * a)), h, BAND, **kw)

    def strings(seg, top, low, n, t0=0.07, t1=0.93, w=0.032, d=0.0):
        for i in range(n):
            t = t0 + (t1 - t0) * i / (n - 1)
            a, b = at(top, t), at(low, t)
            W.tube(seg, [a + Vector((0, 0, d)), b + Vector((0, 0, d))], w, WHITE, w, BOX, cls=True)
            W.ball(seg, a + (a - b).normalized() * 0.04 + Vector((0, 0, 0.16)), 0.075, AUR, rows=3, cols=6)

    def leaves(seg, path, ts, L, side, d):
        for t in ts:
            p, e = at(path, t), (at(path, min(1, t + 0.03)) - at(path, t - 0.03)).normalized()
            for s in side:
                n = Vector((-e.y, e.x, 0)) * s
                v = (e * 0.75 + n).normalized()
                W.gem(seg, p + n * 0.1 + Vector((0, 0, d)), p + n * 0.1 + v * L + Vector((0, 0, d + 0.08)), 0.27 * L, AUR, 4, 0.4, 0.62, 0.92, 0.0, deep=0.42)

    def column(seg, p0, p1, r0, r1):
        """a fluted shaft with a square base and a scrolled capital"""
        p0, p1 = v3(p0), v3(p1)
        e = (p1 - p0).normalized()
        n = Vector((-e.y, e.x, 0))
        flute = [(c * (1.0 if i % 2 else 0.84), s * (1.0 if i % 2 else 0.84)) for i, (c, s) in enumerate(circle(16))]
        a = math.degrees(math.atan2(e.y, e.x))
        W.tube(seg, [p0 + e * 0.16, p0.lerp(p1, 0.5), p1 - e * 0.22], lambda t: r0 + (r1 - r0) * t, lambda t, q: MARBLE if int(q * 16) % 2 else MARBLE2, sec=flute, sm=False)
        W.box(seg, p0 + e * 0.05, (0.2, r0 * 2.7, r0 * 2.7), MARBLE, a)
        W.box(seg, p0 + e * 0.19, (0.1, r0 * 2.35, r0 * 2.35), AUR, a)
        W.box(seg, p1 - e * 0.02, (0.15, r1 * 3.5, r1 * 2.5), MARBLE, a)
        for s in (1, -1):                           # volutes
            c = p1 - e * 0.2 + n * s * r1 * 1.35
            W.ring(seg, c, r1 * 0.52, r1 * 0.2, r1 * 1.05, AUR, n=10, sec=BOX, sm=False)
            W.ball(seg, c, r1 * 0.3, AUR, (1, 1, 3.8), 4, 6)

    if W.layer == "Top":
        column("Inner", (0.42, -0.35, 0.22), (2.45, 2.1, 0.22), 0.3, 0.25)
        low = bez((0.62, -0.75, 0.05), (2.3, -2.1, 0.05), (4.9, -1.4, 0.05), (3.0, 1.95, 0.05), 14)
        gold("Inner", low, lambda t: 0.17 - 0.05 * t, 0.15)
        strings("Inner", [Vector((0.7, -0.1, 0.05)), Vector((2.75, 2.2, 0.05))], low, 7, 0.1, 0.86)
        leaves("Inner", low, (0.16, 0.3, 0.44, 0.58), 0.5, (-1,), 0.06)
        neck = curl(bez((2.55, 2.2, 0.12), (3.2, 4.6, 0.12), (5.4, 6.7, 0.12), (7.2, 5.9, 0.12), 12), 0.62, -330, 11, 0.62)
        gold("Outer", neck, lambda t: 0.24 - 0.12 * t, lambda t: 0.2 - 0.08 * t)
        base = bez((2.7, 2.0, 0.12), (4.4, 1.0, 0.12), (6.9, 1.7, 0.12), (7.55, 4.75, 0.12), 14)
        W.tube("Outer", base, lambda t: 0.2 - 0.07 * t, MARBLE, 0.17, SOFT)
        gold("Outer", [p + Vector((0, 0, 0.0)) for p in base], 0.07, 0.24)
        top = bez((2.55, 2.2, 0.12), (3.2, 4.6, 0.12), (5.4, 6.7, 0.12), (7.2, 5.9, 0.12), 12)
        strings("Outer", top, base, 10, 0.1, 0.92)
        leaves("Outer", top, (0.24, 0.38, 0.52, 0.66, 0.8), 0.72, (1,), 0.1)
        leaves("Outer", base, (0.3, 0.46, 0.62), 0.6, (-1,), 0.1)
        W.ring("Outer", (2.6, 2.25, 0.36), 0.36, 0.1, 0.12, AUR, n=12, sec=BOX, sm=False)
        W.ball("Outer", (2.6, 2.25, 0.36), 0.25, WHITE, rows=5, cols=8, cls=True)
    else:
        neck = curl(bez((1.55, -1.5, 0.08), (3.1, -1.0, 0.08), (4.7, -1.7, 0.08), (5.1, -3.1, 0.08), 9), 0.42, -320, 9, 0.6)
        gold("Outer", neck, lambda t: 0.18 - 0.09 * t, lambda t: 0.15 - 0.06 * t)
        top = bez((1.55, -1.5, 0.08), (3.1, -1.0, 0.08), (4.7, -1.7, 0.08), (5.1, -3.1, 0.08), 9)
        base = bez((1.6, -1.7, 0.08), (1.9, -3.2, 0.08), (3.2, -4.3, 0.08), (4.6, -3.7, 0.08), 10)
        W.tube("Outer", base, lambda t: 0.15 - 0.05 * t, MARBLE, 0.13, SOFT)
        gold("Outer", base, 0.05, 0.18)
        strings("Outer", top, base, 7, 0.14, 0.9)
        leaves("Outer", top, (0.36, 0.56, 0.76), 0.52, (1,), 0.08)
        column("Inner", (0.45, -0.7, 0.14), (1.6, -1.6, 0.14), 0.2, 0.17)


# T12: a stained-glass butterfly with a rose window for a heart
PIVOT["AstralWings"] = dict(Top=((0.45, 0.1), (2.5, 2.15)), Bottom=((0.45, -0.75), (1.7, -1.65)))
ROSE, ROSE2 = (255, 188, 150), (214, 120, 104)
PANES = [(70, 226, 220), (64, 176, 255), (104, 116, 255), (182, 96, 255), (255, 104, 206), (255, 142, 128), (255, 206, 104)]


@tier("AstralWings", tint=(40, 60, 150),
      glow={(ly, sg): (255, 250, 238) for ly in ("Top", "Bottom") for sg in ("Inner", "Outer")} | {"Glass": WHITE})
def cathedral(W):
    def lead(seg, path, w, h=0.12):
        W.tube(seg, path, w, lambda t, a: mixc(ROSE2, ROSE, 0.5 + 0.5 * sin(2 * pi * a)), h, BAND)

    def window(seg, A, B, over, cells, hue, d=0.0, node=True):
        """panes between two leads A and B, closed by a pointed arch that stands `over` past their ends"""
        dA, dB = at(A, 1) - at(A, 0.9), at(B, 1) - at(B, 0.9)
        tip = (A[-1] + B[-1]) / 2 + (dA.normalized() + dB.normalized()).normalized() * over
        def edge(v):                                # the arch: two arcs that meet in the tip
            k = 1 - abs(2 * v - 1)
            e = A[-1].lerp(B[-1], v)
            a = A[-1] if v < 0.5 else B[-1]
            return a.lerp(tip, k) + (e - a.lerp(tip, k)) * -0.32 * sin(pi * k)
        def fn(u, v):
            q = at(A, min(1, u)).lerp(at(B, min(1, u)), v)
            if u > 1:
                q = q.lerp(edge(v), (u - 1) / 0.0001 if u > 1.5 else (u - 1) * 2)
            return q
        n = len(cells) - 1
        for i in range(n):
            u0, u1 = cells[i], cells[i + 1]
            c0, c1 = PANES[(hue + i) % 7], PANES[(hue + i + 1) % 7]
            last = i == n - 1
            def pane(u, v, u0=u0, u1=u1, last=last):
                p0 = at(A, u0).lerp(at(B, u0), v)
                p1 = edge(v) if last else at(A, u1).lerp(at(B, u1), v)
                return p0.lerp(p1, u) + Vector((0, 0, d + 0.1 * sin(pi * v)))
            W.sheet(seg, pane, 2, 5, 0.06, lambda u, v, c0=c0, c1=c1: mixc(mixc(c0, c1, u), WHITE, 0.34 * sin(pi * v) * sin(pi * u)), cls="Glass")
            if i:                                   # the bar between two panes, a light on its middle
                W.tube(seg, [v3(pane(0, q / 4)) for q in range(5)], 0.05, ROSE, 0.1, BOX, sm=False)
                if node:
                    W.star(seg, v3(pane(0, 0.5)), 0.17, WHITE, 0.4, 0.36, 90, 4, cls=True)
        lead(seg, [v3(edge(q / 8)) + Vector((0, 0, d)) for q in range(9)], 0.075, 0.12)
        W.gem(seg, tip + Vector((0, 0, d)) - (tip - (A[-1] + B[-1]) / 2).normalized() * 0.12, tip + Vector((0, 0, d)) + (tip - (A[-1] + B[-1]) / 2).normalized() * 0.42, 0.12, WHITE, 4, 0.35, 0.6, 1.0, cls=True)

    if W.layer == "Top":
        S, J = (0.5, 0.05), (2.5, 2.15)
        r0 = bez((*J, 0.12), (2.9, 4.4, 0.12), (4.4, 6.3, 0.12), (6.3, 6.9, 0.12), 9)
        r1 = bez((*J, 0.1), (4.0, 3.9, 0.1), (5.8, 4.8, 0.1), (7.6, 4.7, 0.1), 9)
        r2 = bez((*J, 0.08), (4.1, 2.8, 0.08), (5.8, 2.7, 0.08), (7.2, 1.9, 0.08), 9)
        r3 = bez((1.9, 1.5, 0.0), (3.4, 1.7, 0.0), (4.8, 1.1, 0.0), (5.7, -0.1, 0.0), 9)
        r4 = bez((1.1, 0.7, -0.05), (2.4, 0.4, -0.05), (3.4, -0.4, -0.05), (3.9, -1.5, -0.05), 9)
        r5 = bez((*S, -0.1), (1.0, -0.6, -0.1), (1.4, -1.3, -0.1), (1.5, -2.2, -0.1), 9)
        r2b = [p + Vector((0, 0, -0.1)) for p in r2]
        window("Outer", r0, r1, 1.25, (0.14, 0.42, 0.7, 1), 0, 0.0)
        window("Outer", r1, r2, 1.15, (0.14, 0.42, 0.7, 1), 1, -0.02)
        window("Outer", r2b, [p + Vector((0, 0, -0.02)) for p in r3], 0.9, (0.3, 0.62, 1), 2, -0.06)
        window("Inner", r3, r4, 0.9, (0.1, 0.5, 1), 3, -0.06)
        window("Inner", r4, r5, 0.8, (0.1, 0.5, 1), 4, -0.08)
        for r, w in ((r0, 0.15), (r1, 0.1), (r2, 0.1)):
            lead("Outer", r, lambda t, w=w: w * (1 - 0.3 * t), 0.14)
        for r in (r3, r4, r5):
            lead("Inner", r, lambda t: 0.1 * (1 - 0.3 * t), 0.13)
        lead("Inner", bez((0.45, -0.1, 0.12), (0.7, 1.0, 0.12), (1.5, 1.9, 0.12), (2.6, 2.2, 0.12), 8), lambda t: 0.24 - 0.06 * t, 0.2)
        W.ring("Outer", (2.5, 2.15, 0.26), 0.4, 0.09, 0.12, ROSE, n=12, sec=BOX, sm=False)
        W.star("Outer", (2.5, 2.15, 0.26), 0.33, WHITE, 0.45, 0.5, 90, 8, cls=True)
    else:
        J = (1.65, -1.6)
        r0 = bez((*J, 0.1), (2.9, -1.2, 0.1), (4.0, -1.5, 0.1), (4.7, -2.4, 0.1), 9)
        r1 = bez((*J, 0.06), (2.4, -2.2, 0.06), (3.1, -3.1, 0.06), (3.3, -4.0, 0.06), 9)
        r2 = bez((0.9, -1.2, -0.04), (1.3, -2.0, -0.04), (1.6, -3.0, -0.04), (1.5, -4.0, -0.04), 9)
        window("Outer", r0, r1, 1.0, (0.14, 0.52, 1), 5, 0.0)
        window("Inner", [p + Vector((0, 0, -0.08)) for p in r1], r2, 1.1, (0.2, 0.58, 1), 0, -0.06)
        for r in (r0, r1):
            lead("Outer", r, lambda t: 0.1 * (1 - 0.3 * t), 0.12)
        lead("Inner", r2, 0.08, 0.11)
        lead("Inner", bez((0.42, -0.6, 0.08), (0.8, -0.9, 0.08), (1.2, -1.3, 0.08), (1.7, -1.6, 0.08), 5), 0.15, 0.14)
        W.ball("Outer", (1.67, -1.6, 0.2), 0.2, WHITE, rows=5, cols=8, cls=True)


def rose_window(W, g, gg):
    c = Vector((0, 0.15, 0.72))
    W.ring(g, c, 1.24, 0.1, 0.12, ROSE, n=24, sec=SOFT, sm=False)
    W.ring(g, c, 0.46, 0.07, 0.11, ROSE, n=16, sec=SOFT, sm=False)
    for i in range(10):
        a = 2 * pi * i / 10
        o = lambda r, b: c + Vector((r * cos(a + b), r * sin(a + b), 0))         # noqa: E731
        W.tube(g, [o(0.48, 0), o(1.2, 0)], 0.045, ROSE2, 0.09, BOX, sm=False)
        W.plate(g, [o(0.5, 0.1), o(0.82, 0.05), o(1.12, 0.12), o(1.17, pi / 10), o(1.12, pi / 5 - 0.12), o(0.82, pi / 5 - 0.05), o(0.5, pi / 5 - 0.1)],
                c.z - 0.03, c.z + 0.03, PANES[i % 7], 0.0)
        W.ball(gg, o(1.24, 0) + Vector((0, 0, 0.12)), 0.075, WHITE, rows=3, cols=6, cls=True)
    W.star(gg, c, 0.42, WHITE, 0.5, 0.4, 90, 8, cls=True)


TIERS["AstralWings"]["extra"] = hub("RoseWindow", (0, 0.15, 0.72), rose_window, 0.35, (255, 250, 238))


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
    m.s = list(getattr(g, "s", [False] * len(g.f)))
    return m


make_flat = vw.make_obj


def make_obj(name, geo, pivot, mat):
    ob = make_flat(name, geo, pivot, mat)
    s = getattr(geo, "s", None)
    if s:
        ob.data.polygons.foreach_set("use_smooth", s)
    return ob


def check(tid, parts, layers):
    """triangles a pair, and no wing inside the torso (put() turns every piece outward itself)"""
    bpy.context.view_layer.update()
    n = {ly: sum(vw.tris(p["ob"]) for p in parts if p["layer"] == ly) for ly in layers}
    assert max(n.values()) <= PAIR_CAP, (tid, n)
    boxes = [(vw.UT, Vector((1.0, 0.5, 0.8))), (vw.UT + Vector((0, 0, -1.0)), Vector((1.0, 0.5, 0.2)))]
    hit = sum(any(all(abs((p["ob"].matrix_world @ v.co)[i] - c[i]) < h[i] - 0.02 for i in range(3)) for c, h in boxes)
              for p in parts for v in p["ob"].data.vertices)
    print("CHECK", tid, "pairs", n, "extras", sum(vw.tris(p["ob"]) for p in parts if not p["layer"]), "in the torso", hit)


class Glow(dict):
    """a tier's glow colours; a named class that keeps its vertex colours has none"""
    def __missing__(self, k):
        if isinstance(k, tuple) and k[0] in GLOWS:
            return GLOWS[k[0]]
        if k in LOOKS:
            return WHITE
        raise KeyError(k)


def quick(tid, info, parts, out):
    """back, three quarters back, front and top in one row"""
    cfg = TIERS[tid]
    dummy = vw.render_setup(parts, cfg)
    for p in parts:                                 # the see-through classes as the game shows them
        lk = LOOKS.get(p["name"].split("Glow")[-1]) if p["kind"] == "glow" else None
        if lk:
            m = p["ob"].data.materials[0]
            if lk.get("vertex_colors"):
                m = bpy.data.materials["vc"].copy()
                p["ob"].data.materials[0] = m
            m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 1 - lk["transparency"]
            m.surface_render_method = "BLENDED"
    bpy.context.scene.eevee.taa_render_samples = 16
    obs = [p["ob"] for p in parts] + dummy
    os.makedirs(out, exist_ok=True)
    ps = [vw.shoot(os.path.join(out, "%s_%s.png" % (tid, v)), v, obs, size=520, scale=max(14.5, info["span"] * 1.05))
          for v in ("back", "back34", "front34", "top")]
    vw.grid_sheet([ps], os.path.join(out, tid + ".png"))
    for p in ps:
        os.remove(p)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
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
        if "extras" in cfg and cfg.get("extra") is None:
            cfg.pop("extra")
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
