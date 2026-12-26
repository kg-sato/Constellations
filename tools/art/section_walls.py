"""section_walls (Day 4): big stepped stud-voxel backdrop walls, one per section (1-6, then 7-9, then 10-12, then 13-16), to line both sides of
the flight corridor (DAY4_ISSUES section 5: scenery should fill about 90% of the screen). Headless Blender 4.3 only.

  "<blender.exe>" -b --factory-startup -P tools/art/section_walls.py -- [Name ...] [views]

No names = all of them. Writes assets/models/SectionWalls/<Name>.glb + .blend, merges section_walls.json and script-checks
every GLB it wrote (object names, <= 2 objects, main + glow <= 9,000 tris with the soft light baked in, bbox centre at the origin, outward normals).
"views" also renders qa/day4_walls/<Name>_views.png (front, 3/4, side, top), <Name>_corridor.png (the two views
tools/coverage_probe.py takes in the game: same places, camera and light, without rings and obstacles; prints cover, flat,
black and glow in % of the view as tools/map_check.py measures them) and stitches qa/day4_walls/sheet.jpg. WALLS_OUT = another
output folder, to try things.

Wall frame (before the pivot move): X -130..130 (length), Z 0..300 (height), back plane Y = 0, the detailed FRONT
toward Blender -Y (up to 80 deep). Back-plane faces (+Y at Y = 0) and bottom faces (-Z at Z = 0) are left out: never
seen. Build and contract follow tools/art/sky_props.py: voxlib grids (big 10-stud cells for the rock / cloud mass, 5-stud
cells for detail) plus a few convex solids (beams, crystals, sparkles) as raw faces; every face takes a tone of its
key's ramp by its direction (lit top, base front darkened with recess depth for parallax, cooler sides, lo underside).
Sections 3, 5, 7 to 10 and 12 to 16 were rebuilt on 2026-12-25 on a 2.5-stud grid (put / cut / ink / vein ...): three sizes of
shape, light only in windows, lamps, cracks and stars, colours chosen for the light of their section (LOOK).
Faces keyed "Glow" leave as the one <Name>Glow mesh (white vertex colour, Neon colour in the JSON). Pivot = bbox centre
of both objects (vox_models.finish_multi), exported with vox_models.export_multi.
"""
import json, math, os, sys

_HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = (os.environ.get("CONSTELLATION_ROOT") or
        (os.path.dirname(os.path.dirname(_HERE)) if os.path.basename(_HERE) == "art"
         else "C:/Users/kgsat/Documents/Roblox/Games/Constellation"))
sys.path.insert(0, os.path.join(ROOT, "tools", "art"))
import bmesh, bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
import artlib as A  # noqa: E402
import voxlib as X  # noqa: E402
import relight  # noqa: E402
import vox_models as VM  # noqa: E402
from sky_props import P as SkyP, lava_cracks, sphere  # noqa: E402  (sections 7-9: lava cracks, crumb pruning)

OUT = os.environ.get("WALLS_OUT") or os.path.join(ROOT, "assets", "models", "SectionWalls")
QA = os.path.join(ROOT, "qa", "day4_walls")
MAX_TRIS = 9000  # main + glow of the finished file, soft light baked in
REG = {}
WASHED = {3, 5, 7, 8, 9, 10, 12, 13, 14, 15, 16}  # sections whose light also gets the slow waves of washed()


def wall(section, zone, glow):
    def deco(fn):
        REG[fn.__name__] = dict(section=section, zone=zone, glow=glow, build=fn)
        return fn
    return deco


# ------------------------------------------------------------------------------------------------ colour (studlib copies)

def clampc(c, lo=12, hi=250):
    return tuple(int(round(max(lo, min(hi, v)))) for v in c[:3])


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def ramp(b):
    """[dark, lo, base, hi] (copy of studlib.ramp: warm hue-shifted highlight, cooler shadows)"""
    b = tuple(float(v) for v in b[:3])
    hi = clampc(((b[0] + 10) * 1.08 + 14, (b[1] + 6) * 1.08 + 14, (b[2] - 6) * 1.08 + 14))
    base = clampc(b, hi=244)
    lo = clampc(((b[0] - 8) * 0.85, (b[1] - 4) * 0.87, (b[2] + 12) * 0.9))
    dark = clampc(((b[0] - 14) * 0.72, (b[1] - 8) * 0.74, (b[2] + 18) * 0.8))
    return [dark, lo, base, hi]


def tone(r, n, y):
    """face tone by direction; front faces darken with recess (y = face plane, 0 = back plane) so relief reads"""
    dark, lo, base, hi = r
    if n.z > 0.5:
        return hi
    if n.z < -0.5:
        return lo
    if n.y < -0.5:
        return clampc(mix(base, lo, 0.75 * min(1.0, max(0.0, (y + 70) / 60))))
    if n.y > 0.5:
        return clampc(mix(base, lo, 0.5))
    if n.x > 0.5:
        return clampc(mix(base, lo, 0.35))
    return clampc(mix(base, hi, 0.2))


def _enc(c):
    """voxlib.build's pre-encoding (Roblox reads COLOR_0 as sRGB; artlib.lin() writes linear)"""
    return tuple(int(round(255 * (max(0, min(255, v)) / 255) ** (1 / 2.2))) for v in c)


def hsh(*a):
    h = 2166136261
    for x in a:
        h = ((h ^ (int(x) & 0xffffffff)) * 16777619) & 0xffffffff
    return h / 0xffffffff


def n1(x, seed, period):
    """smooth 1D value noise 0..1"""
    t = x / period
    i = math.floor(t)
    f = t - i
    f = f * f * (3 - 2 * f)
    a, b = hsh(seed, i), hsh(seed, i + 1)
    return a + (b - a) * f


# ------------------------------------------------------------------------------------------------ mesh pieces

class Shell:
    """finish_multi wants {part: object with to_object()}; this hands it prebuilt faces [(corners, sRGB)]"""
    def __init__(self, faces):
        self.faces = faces

    def to_object(self):
        bm, vm, cols = bmesh.new(), {}, []
        for co, col in self.faces:
            vs = []
            for p in co:
                if p not in vm:
                    vm[p] = bm.verts.new(p)
                vs.append(vm[p])
            bm.faces.new(vs)
            cols.append(_enc(col))
        return A._obj(bm, (255, 255, 255), smooth=False, face_colors=cols)


def newell(pts):
    n = Vector((0, 0, 0))
    for a, b in zip(pts, pts[1:] + pts[:1]):
        n.x += (a.y - b.y) * (a.z + b.z)
        n.y += (a.z - b.z) * (a.x + b.x)
        n.z += (a.x - b.x) * (a.y + b.y)
    return n.normalized() if n.length > 1e-9 else n


def solid(faces):
    """faces of a solid star-shaped about its vertex mean -> each wound outward (normal away from that centre)"""
    pts = [p for f in faces for p in f]
    c = sum(pts, Vector()) / len(pts)
    out = []
    for f in faces:
        fc = sum(f, Vector()) / len(f)
        if newell(f).dot(fc - c) < 0:
            f = f[::-1]
        out.append(tuple((round(p.x, 4), round(p.y, 4), round(p.z, 4)) for p in f))
    return out


def _frame(d):
    d = d.normalized()
    ref = Vector((0, -1, 0)) if abs(d.y) < 0.9 else Vector((0, 0, 1))
    u = d.cross(ref).normalized()
    return d, u, u.cross(d).normalized()


def beam(a, b, w, t=None):
    """box from a to b (width w, thickness t), one broad side toward the front"""
    a, b = Vector(a), Vector(b)
    d, u, v = _frame(b - a)
    t = t or w
    cs = [u * (sx * w / 2) + v * (sy * t / 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    A_, B_ = [a + c for c in cs], [b + c for c in cs]
    fs = [A_[::-1], B_] + [[A_[i], A_[(i + 1) % 4], B_[(i + 1) % 4], B_[i]] for i in range(4)]
    return solid(fs)


def crystal(base, d, r, length, sides=6, tip=0.32, roll=0.0):
    """faceted crystal prism from base along d, pointed tip"""
    base = Vector(base)
    d, u, v = _frame(Vector(d))
    ring = [base + (u * math.cos(roll + math.tau * i / sides) + v * math.sin(roll + math.tau * i / sides)) * r
            for i in range(sides)]
    top = [p + d * length * (1 - tip) for p in ring]
    apex = base + d * length
    fs = [ring[::-1]] + [[ring[i], ring[(i + 1) % sides], top[(i + 1) % sides], top[i]] for i in range(sides)]
    fs += [[top[i], top[(i + 1) % sides], apex] for i in range(sides)]
    return solid(fs)


def sparkle(c, r, thick=0.3):
    """four-point star (tips up / down / left / right) as a bipyramid facing -Y"""
    c = Vector(c)
    ring = []
    for i in range(8):
        a = math.tau * i / 8 + math.pi / 2
        rr = r if i % 2 == 0 else r * 0.3
        ring.append(c + Vector((math.cos(a) * rr, 0, math.sin(a) * rr)))
    f, b = c + Vector((0, -r * thick, 0)), c + Vector((0, r * thick, 0))
    fs = [[ring[i], ring[(i + 1) % 8], f] for i in range(8)] + [[ring[(i + 1) % 8], ring[i], b] for i in range(8)]
    return solid(fs)


AX = {"z": (0, 1, 2), "y": (0, 2, 1), "x": (1, 2, 0)}  # (u, w, along) axes of a prism


def octa(v, key, c, r, t0, t1, axis="z", k=0.45, hole=0.0):
    """axis-aligned octagon prism (sky_props.octa) with an optional octagonal hole of radius `hole`"""
    iu, iw, it = AX[axis]

    def ins(du, dw, rr):
        return du <= rr and dw <= rr and du + dw <= rr * (2 - k)

    def inside(*p):
        du, dw = abs(p[iu] - c[0]), abs(p[iw] - c[1])
        return t0 <= p[it] <= t1 and ins(du, dw, r) and not (hole and ins(du, dw, hole))
    lo, hi = [0.0] * 3, [0.0] * 3
    lo[iu], hi[iu], lo[iw], hi[iw], lo[it], hi[it] = c[0] - r, c[0] + r, c[1] - r, c[1] + r, t0, t1
    v._fill(key, lo, hi, inside, None)


class Wall:
    """voxlib grids sharing one palette plus raw convex solids [(corners, key)]"""
    def __init__(self, pal):
        self.pal = {k: ([clampc(t, hi=255) for t in c] if isinstance(c, list) else ramp(c)) for k, c in pal.items()}
        self.grids, self.extra = [], []

    def grid(self, s):
        v = X.Vox(s, {})
        v.clean = True
        self.grids.append(v)
        return v

    def add(self, key, faces):
        self.extra += [(f, key) for f in faces]

    def merged(self):
        """every grid on the finest cell size, a later grid over an earlier one: one skin, so no two faces lie in one
        plane over each other (grids of 10 and 5 studs meshed apart flickered in the game)"""
        m = X.Vox(min(v.s for v in self.grids), {})
        m.clean = True
        for v in self.grids:
            r = round(v.s / m.s)
            assert abs(r * m.s - v.s) < 1e-6, "grid sizes must be multiples of the finest"
            for (i, j, k), key in v.cells.items():
                for d in range(r ** 3):
                    m.cells[(i * r + d % r, j * r + d // r % r, k * r + d // (r * r))] = key
        for c in [c for c in m.cells if c[1] >= 0 or c[2] < 0 or abs((c[0] + 0.5) * m.s) > 130]:
            del m.cells[c]  # nothing behind the back plane, under the floor or past the ends
        return m

    def faces(self):
        """greedy-meshed faces of the merged grid + the raw solids -> (main, glow, bad-normal count). Back-plane (+Y at
        y = 0) and bottom (-Z at z = 0) main faces are left out."""
        out, bad = [], 0
        v = self.merged()
        keys = sorted(set(v.cells.values()))
        assert len(keys) < 85
        ids = {k: (3 * (i + 1), 0, 0) for i, k in enumerate(keys)}
        back = {_enc(c): k for k, c in ids.items()}
        v.pal = {k: [c] for k, c in ids.items()}
        bm, fcols = v.build(ao=0.0)
        bm.normal_update()
        s = v.s
        for f, c in zip(bm.faces, fcols):
            n = f.normal.copy()
            ctr = f.calc_center_median()
            o, i = ctr + n * (s / 2), ctr - n * (s / 2)
            if tuple(math.floor(a / s) for a in o) in v.cells or tuple(math.floor(a / s) for a in i) not in v.cells:
                bad += 1
            out.append((tuple((round(p.co.x, 4), round(p.co.y, 4), round(p.co.z, 4)) for p in f.verts), back[c], n))
        bm.free()
        for co, k in self.extra:
            assert all(p[1] <= 1e-3 and p[2] >= -1e-3 for p in co), "solid behind the back plane / under the floor"
            out.append((co, k, newell([Vector(p) for p in co])))
        main, glow = [], []
        for co, k, n in out:
            if k == "Glow":
                glow.append((co, (255, 255, 255)))
                continue
            if n.y > 0.5 and all(abs(p[1]) < 1e-3 for p in co):
                continue
            if n.z < -0.5 and all(abs(p[2]) < 1e-3 for p in co):
                continue
            yc = sum(p[1] for p in co) / len(co)
            main.append((co, tone(self.pal[k], n, yc)))
        return main, glow, bad


# ------------------------------------------------------------------------------------------------ shape helpers

def relief(v, top, depth, key, x0=-130, x1=130):
    """wall columns: every (x, z) cell under the skyline top(x) is filled from the back plane to depth(x, z) studs in
    front of it (0 = see-through hole); key(x, y, z) names each cell"""
    s = v.s
    for i in range(math.floor(x0 / s), math.ceil(x1 / s)):
        x = (i + 0.5) * s
        T = top(x)
        k = 0
        while (k + 0.5) * s < T:
            z = (k + 0.5) * s
            n = int(round(depth(x, z) / s))
            for j in range(-n, 0):
                v.cells[(i, j, k)] = key(x, (j + 0.5) * s, z)
            k += 1


def puff(v, key, c, r, keep=False):
    """flat-shaded voxel ellipsoid; keep = only fill empty cells"""
    t = X.Vox(v.s, {})
    t.ell(key, c, r, flat=True)
    for cc, kk in t.cells.items():
        if keep:
            v.cells.setdefault(cc, kk)
        else:
            v.cells[cc] = kk


def box(v, key, lo, hi):
    v.box(key, lo, hi, flat=True)


def tops(v):
    """cells with nothing directly above them"""
    return [c for c in v.cells if (c[0], c[1], c[2] + 1) not in v.cells]


def column_top(v, x):
    """highest filled z of the column at x (any depth) and the y centre of its top cells"""
    i = math.floor(x / v.s)
    cs = [c for c in v.cells if c[0] == i]
    k = max(c[2] for c in cs)
    js = [c[1] for c in cs if c[2] == k]
    return (k + 1) * v.s, (min(js) + max(js) + 1) / 2 * v.s


def front_y(v, x, z, default=-10.0):
    """front plane y of the grid at (x, z), or default when the column there is empty"""
    i, k = math.floor(x / v.s), math.floor(z / v.s)
    js = [c[1] for c in v.cells if c[0] == i and c[2] == k]
    return min(js) * v.s if js else default


def zig(pts, w, t=None):
    """one closed ribbon along pts (w wide as seen from the front, t deep), mitred at every joint: beams laid end to end
    lay over each other in one plane there, which flickers. Last point = first point: a ring"""
    pts, t = [Vector(p) for p in pts], t or w
    ring = len(pts) > 3 and (pts[0] - pts[-1]).length < 1e-6
    nor = []
    for a, b in zip(pts, pts[1:]):
        d = Vector((b.x - a.x, b.z - a.z))
        nor.append(Vector((-d.y, d.x)).normalized())
    rings = []
    for i, p in enumerate(pts):
        n0, n1_ = nor[-1 if ring and i == 0 else max(i - 1, 0)], nor[0 if ring and i == len(nor) else min(i, len(nor) - 1)]
        m = (n0 + n1_).normalized()
        m *= w / 2 / max(m.dot(n0), 0.5)
        rings.append([p + Vector((sx * m.x, sy * t / 2, sx * m.y)) for sx, sy in ((1, -1), (-1, -1), (-1, 1), (1, 1))])
    out = []
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        fs = [[a[q], a[(q + 1) % 4], b[(q + 1) % 4], b[q]] for q in range(4)]
        out += solid(fs + ([a] if i == 0 and not ring else []) + ([b] if i == len(rings) - 2 and not ring else []))
    return out


def bolt_path(x, z0, z1, n, amp, seed):
    pts = []
    for i in range(n + 1):
        z = z0 + (z1 - z0) * i / n
        pts.append((x + (amp if i % 2 else -amp) * (0.5 + hsh(seed, i)), z))
    return pts


# --- blocks of the walls rebuilt on 2026-12-25 (cells of 2.5 studs; every size below is a multiple of 2.5). d = studs in front
# of the back plane, so a block "d0 to d1" stands at y = -d1 .. -d0

def span(a, b, s=2.5):
    return range(round(a / s), round(b / s))


def put(v, key, x0, x1, z0, z1, d1, d0=0.0):
    """a block"""
    for i in span(x0, x1):
        for k in span(z0, z1):
            for j in span(-d1, -d0):
                v.cells[(i, j, k)] = key


def pad(v, key, x, d, r, z0, z1, c=2.5):
    """a square block 2 r wide round (x, d), its corners cut by c"""
    put(v, key, x - r + c, x + r - c, z0, z1, min(80, d + r), max(0, d - r))
    put(v, key, x - r, x + r, z0, z1, min(80, d + r - c), max(0, d - r + c))


def cut(v, x0, x1, z0, z1, d1, d0):
    """a hollow"""
    for i in span(x0, x1):
        for k in span(z0, z1):
            for j in span(-d1, -d0):
                v.cells.pop((i, j, k), None)


def ink(v, key, x0, x1, z0, z1, d, only=None):
    """colour on a front that stands at d: only where that front is"""
    j = round(-d / 2.5)
    for i in span(x0, x1):
        for k in span(z0, z1):
            c = (i, j, k)
            if c in v.cells and (i, j - 1, k) not in v.cells and (only is None or v.cells[c] in only):
                v.cells[c] = key


def edge(v, key, x, d0, d1, z0, z1):
    """colour on both sides, at x[0] and x[1], of a block"""
    for i in (round(x[0] / 2.5), round(x[1] / 2.5) - 1):
        out = -1 if i == round(x[0] / 2.5) else 1
        for j in span(-d1, -d0):
            for k in span(z0, z1):
                if (i, j, k) in v.cells and (i + out, j, k) not in v.cells:
                    v.cells[(i, j, k)] = key


def hoop(c, r, a0=0.0, a1=360.0, n=16, flat=1.0, tilt=0.0):
    """points of a ring (or of a piece of one, a0 to a1 degrees) round c, squashed and tilted: the path of a zig"""
    m = max(1, round(n * (a1 - a0) / 360))
    out = []
    for q in range(m + 1):
        a = math.radians(a0 + (a1 - a0) * q / m)
        x, z = r * math.cos(a), r * math.sin(a) * flat
        out.append((c[0] + x, c[1], c[2] + z + tilt * x))
    if a1 - a0 >= 360:
        out[-1] = out[0]
    return out


def wheel(c, r, t, n=16, flat=1.0, tilt=0.0):
    """a closed n-sided plate facing the corridor, t deep"""
    ring = [Vector(p) for p in hoop(c, r, n=n, flat=flat, tilt=tilt)[:-1]]
    a, b = [p + Vector((0, -t / 2, 0)) for p in ring], [p + Vector((0, t / 2, 0)) for p in ring]
    return solid([a, b] + [[a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]] for i in range(n)])


def vein(v, key, path, deep=1):
    """a glowing crack: along the path of (x, z) points, straight up or across, the front block goes and the one behind glows"""
    done = set()
    for (xa, za), (xb, zb) in zip(path, path[1:]):
        for i in span(min(xa, xb), max(xa, xb) + 2.5):
            for k in span(min(za, zb), max(za, zb) + 2.5):
                done.add((i, k))
    front = {}
    for i, j, k in v.cells:
        if (i, k) in done:
            front[(i, k)] = min(j, front.get((i, k), 0))
    for (i, k), j in front.items():
        if j < -deep - 1:
            for q in range(deep):
                v.cells.pop((i, j + q, k), None)
            v.cells[(i, j + deep, k)] = key


def spike(x, d, z, r, h):
    """an icicle: a four-sided point hanging from z (its root sits a little inside the block above)"""
    ring = [Vector((x + r * a, -d + r * b, z + 0.4)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    tip = Vector((x, -d, z - h))
    return solid([ring] + [[ring[i], ring[(i + 1) % 4], tip] for i in range(4)])


def arch(v, cx, wide, z0, top, d1, d0):
    """a hollow with a stepped round head"""
    r = wide / 2
    cut(v, cx - r, cx + r, z0, top - r, d1, d0)
    for k in span(0, r):
        half = 2.5 * round(math.sqrt(max(0, r * r - (2.5 * k + 1.25) ** 2)) / 2.5)
        if half:
            cut(v, cx - half, cx + half, top - r + 2.5 * k, top - r + 2.5 * k + 2.5, d1, d0)


def drum(w, cx, d, prof, n=8):
    """a column turned on a lathe: prof = (z, r, key of the part from here to the next z). One skin, so its flat sides stay pale
    in the baked light (the stepped edges of a block octagon gather shade over their whole length). Both ends must be hidden"""
    def ring(z, r):
        return [(cx + r * math.cos(math.tau * (i + 0.5) / n), -d + r * math.sin(math.tau * (i + 0.5) / n), z) for i in range(n)]
    for (z0, r0, key), (z1, r1, _) in zip(prof, prof[1:]):
        a, b = ring(z0, r0), ring(z1, r1)
        w.add(key, [[a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]] for i in range(n)])


def disc(v, key, cx, cd, r, z0, z1, k=0.55):
    """an eight-sided plate lying flat, its middle cd in front of the back plane"""
    octa(v, key, (cx, -cd), r, z0, z1, k=k)


# ------------------------------------------------------------------------------------------------ 1: Breeze Valley

@wall(1, "Breeze Valley", (255, 255, 255))
def ValleyCliff():
    """grass-topped cliff: brown / sand / grey strata with stepped overhanging ledges, buttresses, a natural arch and a
    see-through notch, two waterfalls dropping down gullies into a ledge pool, round trees, bushes and flowers on top"""
    w = Wall({"Grass": (110, 206, 72), "GrassB": (92, 186, 62), "Dirt": (168, 110, 64), "Sand": (214, 176, 120),
              "RockA": (156, 152, 158), "RockB": (124, 122, 136), "Clay": (190, 128, 82),
              "Water": (90, 182, 250), "WaterL": (160, 220, 255), "Foam": (240, 248, 255),
              "Leaf": (78, 176, 66), "LeafL": (128, 214, 82), "LeafD": (60, 146, 70), "Trunk": (118, 78, 50),
              "FlowerP": (255, 112, 178), "FlowerY": (255, 214, 64), "FlowerW": (250, 250, 238)})
    g = w.grid(10.0)
    falls = (-45.0, 65.0)

    def top(x):
        t = 245 + 45 * n1(x, 1, 38)
        e = abs(x) - 88
        if e > 0:
            t -= e * (2.4 + 1.2 * n1(x, 7, 12))
        for fx in falls:
            if abs(x - fx) < 12:
                t -= 30
        if -10 < x < 10:
            t -= 60  # see-through notch in the skyline
        return t

    def arch(x, z):
        return ((x - 12) / 26) ** 2 + ((z - 118) / 40) ** 2 < 1 or ((x + 100) / 10) ** 2 + ((z - 150) / 24) ** 2 < 1

    def depth(x, z):
        d = 30 + 20 * n1(x, 2, 34)
        if z % 70 > 50:
            d += 20  # stratum ledge overhanging the band below
        if n1(x, 3, 26) > 0.6 and z < 180:
            d += 20  # buttress
        if z > top(x) - 35:
            d += 10  # cliff-top overhang
        for fx in falls:
            if abs(x - fx) < 12:
                d = 20 if z > 90 else (60 if z > 75 else d)
            elif abs(x - fx) < 25 and 75 < z < 90:
                d = 60  # the pool ledge
        if arch(x, z):
            return 0
        return min(d, 70)

    def key(x, y, z):
        if z > top(x) - 28:
            return "Dirt"
        return ("RockA", "Sand", "RockB", "Clay", "RockA", "Dirt")[int((z + 10 * n1(x, 5, 50)) // 30) % 6]
    relief(g, top, depth, key)
    for c in tops(g):
        x = (c[0] + 0.5) * g.s
        pool = any(abs(x - fx) < 25 for fx in falls) and c[2] == 8
        g.cells[c] = "Water" if pool else ("Grass" if hsh(c[0], c[1], c[2], 3) < 0.7 else "GrassB")
    # waterfalls: a stream over the notch lip, a striped falling slab in the gully, a foam puff on the pool
    d = w.grid(5.0)
    for fx in falls:
        T = top(fx)
        tz = math.ceil(T / 10) * 10
        box(d, "Water", (fx - 10, -20, tz), (fx + 10, 0, tz + 5))
        box(d, "Water", (fx - 10, -30, 90), (fx + 10, -20, tz + 5))
        d.paint("WaterL", lambda x, y, z: y < -20 and math.floor((x - fx) / 5) % 2 == 0 and math.floor(z / 25) % 2 == 0,
                only=["Water"])
        d.paint("Foam", lambda x, y, z: y < -20 and (z < 100 or math.floor((z + x) / 40) % 4 == 0), only=["Water", "WaterL"])
        puff(d, "Foam", (fx, -38, 94), (18, 12, 9))
    # trees on the skyline, bushes on ledges, flowers
    t = w.grid(5.0)
    for n, x in enumerate((-118, -78, -22, 22, 40, 92, 116)):
        zt, yc = column_top(g, x)
        yc = min(yc, -12)
        h = 14 + 8 * hsh(n, 1)
        box(t, "Trunk", (x - 3, yc - 3, zt), (x + 3, yc + 3, zt + h))
        r = 13 + 6 * hsh(n, 2)
        puff(t, ("Leaf", "LeafL", "LeafD")[n % 3], (x, yc, zt + h + r * 0.6), (r, min(r, 12), r * 0.85))
    for n, c in enumerate(sorted(tops(g))):
        if g.cells[c] == "Water" or c[2] > 26:
            continue
        x, y, z = (c[0] + 0.5) * 10, (c[1] + 0.5) * 10, (c[2] + 1) * 10
        if hsh(*c, 9) < 0.07:
            puff(t, "LeafL" if n % 2 else "Leaf", (x, y, z + 3), (8, 6, 6), keep=True)
        elif hsh(*c, 11) < 0.16:
            box(t, ("FlowerP", "FlowerY", "FlowerW")[n % 3], (x - 2.5, y - 2.5, z), (x + 2.5, y + 2.5, z + 5))
    return w


# ------------------------------------------------------------------------------------------------ 2: Rainbow Cloudlands

@wall(2, "Rainbow Cloudlands", (255, 176, 245))
def CumulusWall():
    """towering pastel cloud bank (white / pink / lavender / cyan / peach stepped puffs, gaps between the towers),
    three stepped rainbow-banded ledges and a rainbow bridge, glowing prism crystals and sparkles"""
    bands = ["R0", "R1", "R2", "R3", "R4", "R5"]
    w = Wall({"White": (248, 248, 255), "Pink": (255, 192, 224), "Lav": (206, 188, 255), "Cyan": (176, 230, 255),
              "Peach": (255, 216, 196),
              "R0": (255, 96, 116), "R1": (255, 164, 74), "R2": (255, 228, 96), "R3": (116, 222, 124),
              "R4": (92, 178, 255), "R5": (178, 124, 255)})
    g = w.grid(10.0)
    cols = ("White", "Pink", "Lav", "Cyan", "White", "Peach", "Lav", "Pink")
    for n, x in enumerate(range(-120, 131, 40)):  # the bank's base
        puff(g, cols[(n + 2) % 8], (x + 8 * hsh(n, 1), -22, 30), (36, 46, 40))
    m = 0
    for n, (x, h) in enumerate(((-108, 225), (-58, 292), (-2, 190), (52, 268), (104, 205))):
        z, r = 60.0, 44.0
        while z < h - r * 0.4:
            m += 1
            jx = (hsh(n, m, 1) - 0.5) * 22
            rr = r * (0.85 + 0.3 * hsh(n, m, 2))
            puff(g, cols[(n * 3 + m) % 8], (x + jx, -18, z), (rr, min(rr * 0.9, 50), rr * 0.8))
            z += rr * 0.62
            r = max(18.0, r * 0.84)
    # rainbow ledges: six bands, top band juts furthest, each lower band a step shorter (a stepped rainbow shelf)
    rb = w.grid(5.0)
    for (x0, x1, zt, jut) in ((-128, -42, 150, 22), (18, 112, 118, 26), (-78, 12, 228, 20)):
        fy = min(front_y(g, x, zt - 10) for x in range(int(x0), int(x1), 10))
        for b, k in enumerate(bands):
            inset = 4 * b
            box(rb, k, (x0 + inset, fy - jut + 3 * b, zt - 5 * (b + 1)), (x1 - inset, 0, zt - 5 * b))
    # rainbow bridge across the gap between the two tallest towers (an upright arch, bands outer to inner)
    cx, cz = -30.0, 196.0
    for b, k in enumerate(bands):
        r1, r0 = 44 - 5 * b, 39 - 5 * b
        rb._fill(k, (cx - 50, -30, cz), (cx + 50, -14, cz + 50),
                 lambda x, y, z, r0=r0, r1=r1: z >= cz and r0 <= math.hypot(x - cx, z - cz) < r1, None)
    # prism crystals on tops and ledges, sparkles in front of the bank
    for n, (x, z, ln) in enumerate(((-96, 150, 26), (-70, 150, 18), (62, 118, 30), (84, 118, 20), (-40, 228, 22),
                                     (-58, 292, 24), (52, 268, 28), (104, 205, 22), (-108, 225, 20), (-2, 190, 20))):
        zt, yc = column_top(g, x) if z in (292, 268, 205, 225, 190) else (z, -12.0)
        for q in range(3):
            a = (q - 1) * 0.55 + (hsh(n, q) - 0.5) * 0.3
            w.add("Glow", crystal((x + (q - 1) * 4, min(yc, -8), zt - 3), (math.sin(a), -0.25, math.cos(a)),
                                  3.2 if q == 1 else 2.4, ln * (1.0 if q == 1 else 0.65), roll=0.4 * n))
    for n in range(18):
        x = -120 + 240 * hsh(n, 21)
        z = 30 + 230 * hsh(n, 22)
        w.add("Glow", sparkle((x, front_y(g, x, z, -40) - 6, z), 4 + 4 * hsh(n, 23)))
    return w


# ------------------------------------------------------------------------------------------------ 3: Thunder Spire

@wall(3, "Thunder Spire", (60, 190, 215))
def StormWall():
    """six thunder spires, each a bundle of basalt columns stepping up to a needle, with moss on every step and roots of moss
    hanging over the edges; banks of blocky storm cloud pile up between them; thin forked lightning runs over the rock"""
    w = Wall({"Storm": (186, 176, 188), "StormL": (232, 236, 240), "StormD": (142, 126, 146), "Basalt": (125, 108, 128), "BasaltL": (166, 154, 184),
              "BasaltD": (100, 84, 104), "Moss": (142, 230, 176), "MossD": (104, 178, 140)})
    v = w.grid(2.5)
    put(v, "BasaltD", -130, 130, 0, 120, 12.5)  # (the light here is deep blue: the rock is pale in the file)
    put(v, "Basalt", -100, 100, 120, 170, 12.5)
    spires = ((-107.5, 215, 45), (-65, 290, 60), (-22.5, 200, 45), (27.5, 270, 65), (75, 235, 50), (112.5, 180, 40))
    for n, (cx, h, deep) in enumerate(spires):
        for q, (off, wide, part, back) in enumerate(((-15, 10, 0.52, 7.5), (-10, 10, 0.78, 2.5), (-2.5, 7.5, 1, 7.5), (2.5, 10, 0.86, 0), (10, 10, 0.62, 5),
                                                     (-7.5, 12.5, 0.44, -10), (5, 10, 0.3, -12.5))):
            x0 = max(-130, cx + 2.5 * round((off if n % 2 else -off - wide) / 2.5))
            x1 = min(130, x0 + wide)
            top = 2.5 * round(h * (part + (0.07 * (hsh(n, q, 411) - 0.5) if part < 1 else 0)) / 2.5)
            d = deep - back
            key = ("Basalt", "BasaltL", "Basalt", "BasaltD")[int(4 * hsh(n, q, 412))]
            put(v, key, x0, x1, 0, top, d)
            for m in range(2):  # joints across the column
                z = 2.5 * round(top * (0.35 + 0.3 * m + 0.2 * hsh(n, q, m, 413)) / 2.5)
                ink(v, "BasaltD" if key != "BasaltD" else "Basalt", x0, x1, z, z + 2.5, d)
            if part == 1:  # the needle
                put(v, key, x0 + 2.5, x1 - 2.5, top - 10, top, d - 5, 5)
                continue
            put(v, "Moss", x0, x1, top, top + 2.5, d + 2.5)
            put(v, "Moss", x0, x1, top - 2.5, top, d + 2.5, d)
            for m in range(int(wide / 2.5)):
                if hsh(n, q, m, 414) < 0.5:
                    put(v, "MossD", x0 + 2.5 * m, x0 + 2.5 * m + 2.5, top - 5 - 2.5 * int(4 * hsh(n, q, m, 415)), top - 2.5, d + 2.5, d)
    # storm clouds between the spires: heaps of blocks, paler toward the top
    g = w.grid(5.0)
    for n, (x, d, z, r) in enumerate(((-115, 30, 20, 32), (-85, 45, 62, 24), (-44, 38, 28, 34), (-42, 34, 108, 22), (2, 44, 30, 32), (4, 32, 92, 25),
                                      (52, 44, 22, 34), (54, 32, 118, 21), (94, 36, 58, 25), (118, 30, 20, 30), (-88, 22, 150, 17), (6, 20, 150, 18), (96, 20, 150, 16))):
        key = "StormD" if z < 45 else "Storm" if z < 100 else "StormL"
        for q in range(3):
            a = 2.4 * q + n
            puff(g, key, (x + r * 0.55 * math.cos(a), -min(d, 80 - 0.8 * r), z + r * 0.4 * math.sin(a)), (r * 0.72, r * 0.8, r * 0.6))
    for c in tops(g):  # the light catches the top of every heap
        g.cells[c] = {"StormD": "Storm", "Storm": "StormL"}.get(g.cells[c], g.cells[c])
    for c in [c for c in g.cells if c[1] >= 0 or c[2] < 0]:
        del g.cells[c]
    # lightning: thin, forked, close to the rock
    solidv = w.merged() if hasattr(w, "merged") else v
    for n, (x, z0, z1) in enumerate(((-68, 150, 262), (-100, 95, 190), (-24, 110, 180), (30, 125, 245), (74, 110, 205), (110, 90, 160))):
        pts = [(x2, front_y(solidv, x2, z, -30) - 1.6, z) for x2, z in bolt_path(x, z1, z0, 5, 6, n)]
        w.add("Glow", zig(pts, 1.7, 1.2))
        m = pts[2]
        dx = 9 if n % 2 else -9
        fork = [m] + [(m[0] + dx * f, front_y(solidv, m[0] + dx * f, m[2] - 17 * f, -30) - 1.9, m[2] - 17 * f) for f in (1, 1.8)]
        w.add("Glow", zig(fork, 1.1, 0.7))
    return w


# ------------------------------------------------------------------------------------------------ 4: Starlight Orbit

@wall(4, "Starlight Orbit", (70, 236, 255))
def OrbitHull():
    """long stepped white-grey station hull (keel, three tiers, ribs, orange bands), an open truss tower, blue solar
    panel wings on masts, antenna masts, two docking rings; cyan window rows, beacon lights and ring lights glow"""
    w = Wall({"Hull": [(150, 160, 188), (188, 198, 218), (226, 230, 242), (246, 248, 252)],
              "HullD": (176, 186, 208), "Silver": (164, 178, 204), "SilverD": (112, 124, 156), "Dark": (66, 74, 102),
              "Cell": (40, 84, 210), "CellL": (96, 150, 246), "Orange": (255, 138, 44), "Truss": (150, 160, 186)})
    h = w.grid(5.0)
    box(h, "HullD", (-105, -40, 0), (95, 0, 20))  # keel
    box(h, "Hull", (-122, -50, 20), (122, 0, 110))
    box(h, "SilverD", (-130, -36, 34), (-122, 0, 96))  # stepped end caps
    box(h, "Silver", (122, -40, 30), (130, 0, 60))
    box(h, "Hull", (-92, -42, 110), (58, 0, 165))
    box(h, "Hull", (-64, -32, 165), (16, 0, 205))
    box(h, "HullD", (-50, -24, 205), (0, 0, 222))
    for x in range(-110, 121, 40):  # ribs on the base hull, shorter ribs on tier 2
        box(h, "HullD", (x - 5, -60, 15), (x + 5, -45, 115))
        if -90 < x < 56:
            box(h, "HullD", (x - 5, -52, 110), (x + 5, -40, 170))
    h.paint("Orange", lambda x, y, z: 100 < z < 110 or 160 < z < 165, only=["Hull"])
    # windows: strips on each tier front, broken by the ribs
    h.paint("Glow", lambda x, y, z: y < -45 and (40 < z < 45 or 65 < z < 70 or 85 < z < 90), only=["Hull"])
    h.paint("Glow", lambda x, y, z: y < -37 and (125 < z < 130 or 145 < z < 150), only=["Hull"])
    h.paint("Glow", lambda x, y, z: y < -27 and (180 < z < 185 or 190 < z < 195), only=["Hull"])
    # docking rings (octagon frames standing off the hull, a dark hatch inside, a glowing inner lip)
    for cx, cz, r, yf in ((-68, 62, 26, -50), (22, 136, 20, -42)):
        octa(h, "Silver", (cx, cz), r, yf - 12, yf, axis="y", hole=r - 8)
        octa(h, "Glow", (cx, cz), r - 8, yf - 9, yf, axis="y", hole=r - 12)
        h.paint("Dark", lambda x, y, z: max(abs(x - cx), abs(z - cz)) < r - 12, only=["Hull", "Glow", "Orange"])
    # truss tower on the right: corner posts, rails every 30, cross braces (see-through)
    for x in (72, 116):
        for y in (-34, -4):
            box(h, "Truss", (x - 3, y - 3, 110), (x + 3, y + 3, 252))
    for z in range(130, 252, 30):
        box(h, "Truss", (69, -37, z - 3), (119, -31, z + 3))
        box(h, "Truss", (69, -7, z - 3), (119, -1, z + 3))
    for z in range(110, 230, 30):
        w.add("Truss", beam((72, -36, z), (116, -36, z + 30), 3, 3))
    box(h, "Silver", (64, -40, 252), (124, 0, 260))
    # solar wings on masts
    for (x0, x1, z0, z1, mx) in ((-126, -40, 200, 262, -84), (-4, 92, 222, 292, 40)):
        box(h, "Silver", (mx - 3, -24, 110 if mx < 0 else 165), (mx + 3, -18, z0))
        box(h, "Cell", (x0, -26, z0), (x1, -18, z1))
        h.paint("CellL", lambda x, y, z: (x - x0) % 20 < 5 or (z - z0) % 20 < 5 or x > x1 - 5 or z > z1 - 5,
                only=["Cell"])
    # antenna masts with beacons
    for n, (x, z0, z1) in enumerate(((-56, 205, 292), (-20, 222, 282), (8, 205, 256), (110, 60, 120))):
        y = -14
        w.add("SilverD", beam((x, y, z0), (x, y, z1), 3))
        w.add("SilverD", beam((x - 8, y, z1 - 16), (x + 8, y, z1 - 16), 2))
        w.add("Glow", sparkle((x, y - 3, z1 + 3), 5))
    return w


# ------------------------------------------------------------------------------------------------ 5: Lunar Crater

@wall(5, "Lunar Crater", (120, 165, 185))
def CraterRim():
    """a moon cliff in five terraces under a broken crater rim: craters of three sizes with raised pale rims, stepped bowls and a
    peak in the middle of the big ones, two winding rilles, boulders on the ledges, a few clusters of pale ice (one glows)"""
    w = Wall({"Moon": (226, 220, 206), "MoonL": (245, 245, 239), "MoonM": (206, 200, 192), "MoonD": (183, 176, 173), "MoonDD": (140, 132, 135),
              "Dust": (240, 238, 226), "Ice": (240, 245, 245)})
    v = w.grid(2.5)
    # x, z, radius, depth of the bowl
    craters = ((-60, 170, 40, 20), (60, 102, 40, 25), (-22, 80, 25, 15), (25, 195, 22, 12.5), (-102, 92, 22, 15), (104, 182, 20, 12.5),
               (-66, 38, 17, 10), (12, 142, 15, 10), (112, 50, 17, 10), (18, 34, 16, 10), (-112, 152, 13, 7.5), (-26, 128, 13, 7.5), (-10, 215, 12, 7.5))

    def top(x):  # the rim of a far bigger crater: blocks of rock, lower at the ends, broken in two places
        m = math.floor((x + 130) / 15)
        t = 226 + 26 * math.sin((x + 40) / 42) * (abs(x) < 118) + 15 * (hsh(m, 401) - 0.5) - 18 * max(0, (abs(x) - 95) / 35)
        return 5 * round(t / 5) + (5 if hsh(m, 402) < 0.3 else 0)

    def ground(x, z):  # terraces with wavy, broken edges
        z += 14 * (n1(x, 403, 34) - 0.5) + 14 * (hsh(math.floor((x + 130) / 20), 404) - 0.5)
        for lip, d in ((22, 75), (46, 62.5), (88, 50), (134, 40), (182, 30), (400, 20)):
            if z < lip:
                return d - (7.5 if abs(x) > 105 else 0)

    def dig(x, z):  # what the craters add: a slope up to a raised rim, a stepped bowl, a peak in the middle of big ones
        for cx, cz, r, deep in craters:
            q, big = math.hypot(x - cx, z - cz) / r, r > 18
            if q < 1.35:
                if q > 1.12:
                    return 2.5 * big, None
                if q > 0.84:
                    return (5 if big else 2.5), "MoonL"
                if r > 30 and q < 0.2:
                    return 5 - deep, "MoonM"
                step = 0.35 if q > 0.68 else 0.7 if q > 0.45 else 1
                return -deep * step, "MoonM" if q > 0.68 else "MoonD" if q > 0.45 else "MoonDD"
        return 0, None
    s = 2.5
    for i in span(-130, 130):
        x = (i // 2 + 0.5) * 5  # the ground is cut in blocks of 5
        t = top(x)
        for k in span(0, t):
            z = (k // 2 + 0.5) * 5
            cx, cz, r, _ = min(craters, key=lambda c: math.hypot(x - c[0], z - c[1]) / c[2])
            base = ground(cx, cz) if math.hypot(x - cx, z - cz) < 1.35 * r else ground(x, z)  # a crater lies on one level
            add, key = dig(x, z)
            for wave, rx, rz in ((0, -8, 44), (1, 84, 40)):  # rilles: narrow winding trenches
                if key is None and abs(x - rx - 9 * math.sin(z / 17 + wave)) < 3 and rz < z < rz + 175:
                    add, key = -5, "MoonD"
            d = max(7.5, 2.5 * round((base + add) / 2.5))
            key = key or ("Moon", "MoonM", "Moon", "Dust")[int(4 * hsh(math.floor((x + 130) / 20), round(base), 405))]
            for j in range(-round(d / s), 0):
                v.cells[(i, j, k)] = key
    # pale dust on every ledge
    for c in tops(v):
        if v.cells[c] not in ("MoonD", "MoonDD"):
            v.cells[c] = "MoonL"
            if v.cells.get((c[0], c[1], c[2] - 1)) in ("Moon", "MoonM", "Dust"):
                v.cells[(c[0], c[1], c[2] - 1)] = "MoonL"
    # boulders: blocks with cut corners, on the ledges and on the rim
    for n, x in enumerate((-116, -88, -36, -4, 40, 78, 120, -70, 22, 100)):
        z, y = column_top(v, x) if n < 5 else (0, 0)
        if n >= 5:
            for z in range(180 - 48 * (n % 3), 30, -1):  # the next ledge down
                k = math.floor(z / s)
                js = [c for c in range(-28, 0) if (math.floor(x / s), c, k) in v.cells and (math.floor(x / s), c, k + 1) not in v.cells]
                if len(js) >= 3:
                    z, y = (k + 1) * s, (min(js) + 2) * s
                    break
        r = 2.5 * (2 + int(2 * hsh(n, 406)))
        x, d = 2.5 * round(x / 2.5), 2.5 * round(-y / 2.5)
        put(v, "MoonM", x - r, x + r, z, z + r, d + r - 2.5, max(0, d - r + 2.5))
        put(v, "MoonM", x - r + 2.5, x + r - 2.5, z, z + r + 2.5, d + r, max(0, d - r))
        put(v, "Moon", x - r + 2.5, x + r - 2.5, z + r, z + r + 2.5, d + r - 2.5, max(0, d - r + 2.5))
    # pale ice: clusters behind the rim and in one bowl
    for n, (x, y, z, h) in enumerate(((-92, -9, 0, 44), (4, -9, 0, 29), (84, -9, 0, 40), (62, -28, 92, 26))):
        z = z or top(x) - 12
        for q in range(4):
            a = (q - 1.5) * 0.34
            w.add("Glow" if q == 1 and n in (1, 3) else "Ice",
                  crystal((x + (q - 1.5) * 6, y - 1.7 * (q % 2), z), (math.sin(a), -0.12, 1), 3 + 1.4 * hsh(n, q, 407), h * (0.6 + 0.4 * (q in (1, 2))), roll=n + q))
    return w


# ------------------------------------------------------------------------------------------------ 6: Zodiac Nebula

@wall(6, "Zodiac Nebula", (255, 210, 110))
def NebulaCrag():
    """deep purple crystal-asteroid crags (lumpy stacked towers on a shared base, floating chunks in the gaps), gold
    and hot-pink crystal clusters; three constellations of glowing gold star nodes and lines in front of the crags"""
    w = Wall({"Purple": (100, 64, 172), "PurpleD": (72, 46, 132), "Violet": (138, 94, 214), "Indigo": (60, 50, 128),
              "Gold": (255, 198, 70), "Pink": (255, 92, 206), "PinkL": (255, 156, 236)})
    g = w.grid(10.0)
    keys = ("Purple", "PurpleD", "Violet", "Indigo", "Purple", "Violet")
    for n, x in enumerate(range(-125, 131, 36)):
        puff(g, keys[n % 4], (x, -28, 24), (34, 44, 40))
    m = 0
    for n, (x, h) in enumerate(((-104, 262), (-46, 196), (20, 292), (84, 230), (122, 150))):
        z, r = 64.0, 38.0
        while z < h - r * 0.5:
            m += 1
            rr = r * (0.8 + 0.35 * hsh(n, m))
            puff(g, keys[m % 6], (x + (hsh(n, m, 2) - 0.5) * 26, -26, z), (rr, min(rr, 42), rr * 0.75))
            z += rr * 0.7
            r = max(16.0, r * 0.86)
    chunks = ((-74, 262, 14), (-14, 250, 18), (52, 284, 12), (110, 214, 14), (-12, 160, 12))
    for n, (x, z, r) in enumerate(chunks):
        puff(g, keys[n % 4], (x, -30, z), (r, r, r * 0.8))
    # crystal clusters: gold and pink on tower tops and front bulges
    sites = [(x, None) for x in (-104, -46, 20, 84, 122)] + [(-80, 120), (50, 100), (-20, 70), (100, 150), (-110, 190)]
    for n, (x, z) in enumerate(sites):
        if z is None:
            zt, yc = column_top(g, x)
            base, up = (x, min(yc, -12), zt - 4), Vector((0, -0.25, 1))
        else:
            base, up = (x, front_y(g, x, z) + 3, z), Vector((0, -1, 0.5))
        for q in range(3):
            a = (q - 1) * 0.6 + (hsh(n, q) - 0.5) * 0.3
            dv = (up.normalized() + Vector((math.sin(a), 0, 0.2 * q))).normalized()
            key = ("Gold", "Pink", "PinkL")[(n + q) % 3]
            w.add(key, crystal(Vector(base) + Vector(((q - 1) * 5, 0, 0)), dv, 3 + 2 * hsh(n, q, 2),
                               (28 if z is None else 20) * (0.6 + 0.5 * hsh(n, q, 3)), roll=n * 0.7))
    # constellations: star nodes (sparkles) joined by lines, floating just in front of the crags
    figures = (((-122, 92), (-98, 128), (-70, 116), (-58, 150), (-84, 178), (-110, 160)),
               ((-30, 210), (-4, 236), (26, 220), (44, 248), (70, 236), (60, 200), (34, 186)),
               ((40, 60), (66, 84), (96, 74), (112, 104), (88, 126)))
    for f, pts in enumerate(figures):
        p3 = [(x, min(-64.0, front_y(g, x, z, -40) - 8), z) for x, z in pts]
        w.add("Glow", zig(p3, 1.6, 1.0))
        for n, p in enumerate(p3):
            w.add("Glow", sparkle(p, 7 if n % 3 == 0 else 5))
    for n in range(8):  # loose small stars
        x, z = -120 + 240 * hsh(n, 61), 40 + 240 * hsh(n, 62)
        w.add("Glow", sparkle((x, front_y(g, x, z, -40) - 4, z), 3 + 2 * hsh(n, 63)))
    return w


BACK = (lambda c: c[1] >= 0 or c[2] < 0)  # cells behind the back plane / under the floor: never seen, count as filled


def q10(a):
    """centre of the 10-stud cell holding a: 5-stud walls keep a 10-stud relief (same tris as a 10-stud grid)"""
    return (math.floor(a / 10) + 0.5) * 10


def fronts(v):
    """{(i, k): front-most j} of every filled column"""
    f = {}
    for (i, j, k) in v.cells:
        if (i, k) not in f or j < f[(i, k)]:
            f[(i, k)] = j
    return f


def seam(v, f, i, k):
    """lava / light seam: cut the front cell of column (i, k) and light the cell behind it (never a back-row cell: the
    glow mesh has to stay closed)"""
    j = f.get((i, k))
    if j is not None and j + 1 < -1 and (i, j + 1, k) in v.cells and v.cells[(i, j, k)] != "Glow":
        del v.cells[(i, j, k)]
        v.cells[(i, j + 1, k)] = "Glow"
        f[(i, k)] = j + 1


# ------------------------------------------------------------------------------------------------ 7: Mars Magma Core

@wall(7, "Mars Magma Core", (220, 95, 40))
def MagmaCliff():
    """REF-198/199 two volcanoes built of basalt columns like organ pipes, in five steps with ash on the ledges; one lava
    stream runs from the big crater down a channel to a pool on the lowest ledge, crust rafts float on it; a few cracks run
    along the joints between columns and branch. Lava only in the channel, the pool and the cracks"""
    w = Wall({"Basalt": (75, 101, 122), "BasaltL": (124, 141, 146), "BasaltD": (34, 78, 104), "Rock": (128, 112, 104),
              "RockL": (152, 138, 122), "RockD": (98, 94, 98), "Ash": (166, 190, 180), "Crust": (24, 78, 103)})
    v = w.grid(2.5)
    c = -42.5  # the lava stream and its crater

    def peak(m):  # the outline of the two volcanoes, steeper toward the top
        return max(300 * math.exp(-abs(m - c) / 150) - 8 * (abs(m - c) < 8), 247 * math.exp(-abs(m - 75) / 170))
    # five rows of columns, the front ones lower and darker; joints = where two columns meet
    joints = []
    rows = ((1.0, 17.5, 0.1, ("Rock", "RockL", "Rock", "RockD")), (0.86, 27.5, 0.25, ("Rock", "RockD", "BasaltL", "Rock")),
            (0.66, 40, 0.35, ("BasaltL", "Rock", "Basalt", "RockD")), (0.45, 52.5, 0.4, ("Basalt", "BasaltL", "Basalt", "BasaltD")),
            (0.24, 70, 0.55, ("Basalt", "BasaltD", "BasaltL", "Basalt")))
    for row, (part, deep, ash, keys) in enumerate(rows):
        x, n = -130.0, 0
        while x < 130:
            wide = (7.5, 10, 12.5, 10, 17.5)[int(5 * hsh(row, n, 203))]
            x1 = min(130, x + wide)
            m = (x + x1) / 2
            end = max(0, (abs(m) - 95) / 35)
            top = 2.5 * round((peak(m) * (part + (0.1 * (n1(m, 204 + row, 45) - 0.5) if row else 0)) - 12 * end) / 2.5)
            top += 2.5 * int((4 if row else 2) * hsh(row, n, 205))
            d = deep - 2.5 * int(4 * hsh(row, n, 206)) - 2.5 * round(3 * end)
            put(v, keys[int(4 * hsh(row, n, 207))], x, x1, 0, min(top, 300), d)
            put(v, "Ash" if hsh(row, n, 208) < ash else "RockL" if row < 2 else "BasaltL", x, x1, min(top, 300) - 5, min(top, 300), d)
            if hsh(row, n, 209) < 0.4:  # a break across the column
                z = 2.5 * round((top - 15 - 0.2 * top * hsh(row, n, 210)) / 2.5)
                ink(v, "BasaltD" if row > 1 else "RockD", x, x1, z, z + 2.5, d)
            joints.append((row, x, top))
            x, n = x1, n + 1
    # the crater: a ring of columns, open in front where the lava leaves
    cut(v, c - 30, c + 30, 285, 310, 40, 0)
    for x0, x1, top, d in ((c - 30, c - 20, 277.5, 20), (c - 22.5, c - 12.5, 292.5, 27.5), (c - 15, c - 7.5, 305, 22.5), (c - 7.5, c + 7.5, 295, 5),
                           (c + 7.5, c + 15, 297.5, 25), (c + 15, c + 25, 287.5, 22.5), (c + 25, c + 32.5, 270, 17.5)):
        put(v, "Rock", x0, x1, 200, top - 5, d)
        put(v, "RockL", x0, x1, top - 5, top, d)
    put(v, "RockD", c - 7.5, c + 7.5, 200, 280, 20)
    put(v, "Glow", c - 7.5, c + 7.5, 280, 285, 20, 5)
    # the lava stream: it winds down a channel with raised banks from the crater to the pool
    for k in range(17, 113):
        z = 2.5 * k
        m = c + 2.5 * round(2.2 * math.sin(z / 23))
        dd = max(-2.5 * j for i, j, kk in v.cells if kk == k and m - 7.5 <= 2.5 * i < m + 7.5)
        put(v, "BasaltD", m - 7.5, m + 7.5, z, z + 2.5, dd)
        put(v, "Glow", m - 2.5, m + 2.5, z, z + 2.5, dd)
        for x in (m - 7.5, m + 5):
            put(v, "Crust", x, x + 2.5, z, z + 2.5, dd + 2.5)
        if hsh(k // 3, 211) < 0.3:  # rafts of crust at one bank or the other
            x = m - 5 if hsh(k // 3, 212) < 0.5 else m
            put(v, "Crust", x, x + 5, z, z + 2.5, dd + 2.5)
    # the pool on the lowest ledge, with a rim and rafts
    cut(v, -70, -12.5, 42.5, 100, 80, 57.5)
    put(v, "BasaltD", -72.5, -10, 0, 42.5, 77.5)
    put(v, "BasaltL", -72.5, -10, 42.5, 47.5, 80, 75)
    for x in (-72.5, -15):
        put(v, "BasaltL", x, x + 5, 42.5, 47.5, 80, 57.5)
    put(v, "Glow", -67.5, -15, 42.5, 45, 75, 57.5)
    for x0, x1, d0, d1 in ((-65, -52.5, 57.5, 67.5), (-50, -40, 65, 75), (-32.5, -20, 60, 72.5), (-37.5, -35, 57.5, 62.5), (-62.5, -55, 70, 75)):
        put(v, "Crust", x0, x1, 42.5, 47.5, d1, d0)
    # cracks: each follows the joint between two columns, jumps to the next joint and goes on; some fork
    for row, near, z0, z1, dx, fork in ((4, 30, 5, 47.5, 12.5, 0), (4, 100, 10, 40, -10, 1), (3, 14, 60, 105, -7.5, 1), (3, 84, 60, 102.5, 15, 0),
                                        (2, -96, 95, 145, 10, 1), (3, -108, 55, 85, 7.5, 0), (2, 48, 95, 137.5, -10, 0), (1, 72, 145, 200, 10, 1)):
        x = min((q[1] for q in joints if q[0] == row), key=lambda q: abs(q - near))
        m = 2.5 * round((z0 + (z1 - z0) * (0.35 + 0.3 * hsh(row, near, 213))) / 2.5)
        vein(v, "Glow", ((x, z1), (x, m), (x + dx, m), (x + dx, z0)))
        if fork:
            vein(v, "Glow", ((x, m + 15), (x - dx, m + 15), (x - dx, m + 5)))
    # obsidian shards on the ledges
    for x, y, z, r, h in ((15, -58, 45, 5, 34), (23, -56, 45, 3.6, 24), (102, -52, 30, 5, 34), (-104, -52, 30, 4.6, 34),
                          (-95, -54, 30, 3.4, 26), (52, -44, 75, 4.2, 28)):
        w.add("Crust", crystal((x, y, z), (0.18 * (1 if x > 40 else -1), -0.12, 1), r, h, sides=5, roll=x))
    return w


# ------------------------------------------------------------------------------------------------ 8: Saturnian Ice Rings

@wall(8, "Saturnian Ice Rings", (120, 180, 200))
def GlacierRing():
    """REF-201/202 a glacier in three steps: blocks of ice with snow caps, icicles and darker layers, great shards on the two
    peaks, an ice arch the frozen fall comes out of, blue caves at the foot; in front of it the ring road on arches, with a rail
    and lamp posts. Light only in the lamps and in a few crystals"""
    w = Wall({"Snow": (245, 245, 245), "IceL": (232, 238, 242), "Ice": (206, 222, 232), "IceM": (178, 198, 216),
              "IceD": (151, 168, 194), "Deep": (120, 126, 158), "Road": (178, 168, 190), "RoadD": (146, 142, 170),
              "Gold": (236, 196, 118), "GoldD": (204, 156, 104)})
    v = w.grid(2.5)
    def ridge(m):
        return 172 + 78 * max(math.exp(-((m + 62) / 38) ** 2), 0.8 * math.exp(-((m - 68) / 36) ** 2)) - 22 * max(0, (abs(m) - 100) / 30)

    def serac(x0, x1, z0, z1, d, body, cap, t):  # a block of ice with cut corners, layers and a snow cap
        put(v, body, x0 + 5, x1 - 5, z0, z1, d)
        put(v, body, x0 + 2.5, x1 - 2.5, z0, z1, d - 2.5)
        put(v, body, x0, x1, z0, z1, d - 5)
        for q in range(2):
            z = 2.5 * round((z0 + (z1 - z0) * (0.3 + 0.35 * q + 0.15 * hsh(t, q, 306))) / 2.5)
            for k in span(z, z + (5 if q else 2.5)):
                for c in [c for c in v.cells if c[2] == k and x0 <= 2.5 * c[0] < x1 and -d <= 2.5 * c[1] and v.cells[c] == body]:
                    v.cells[c] = "IceD" if q else "IceM"
        put(v, "Snow", x0 + 2.5, x1 - 2.5, z1 - cap, z1, d + 2.5)
        put(v, "Snow", x0, x1, z1 - cap, z1, d)
        put(v, "Snow", x0 + 5, x1 - 7.5, z1, z1 + 2.5, d - 2.5)
        for q in range(int((x1 - x0 - 5) / 4)):  # icicles under the cap
            if hsh(t, q, 307) < 0.5:
                w.add("IceL", spike(x0 + 4.5 + 4 * q, d + 1.2, z1 - cap, 0.9 + 0.7 * hsh(t, q, 308), 5 + 12 * hsh(t, q, 310)))
    # the ridge at the back, then two rows of seracs in front of it, each lower and further out
    for row, (part, deep, w0) in enumerate(((1.0, 15, 17.5), (0.8, 30, 22.5), (0.56, 45, 27.5))):
        x, n = -130.0, 0
        while x < 130:
            x1 = min(130, x + w0 + 2.5 * int(5 * hsh(row, n, 301)))
            if 130 - x1 < 15:
                x1 = 130
            m = (x + x1) / 2
            top = 2.5 * round((ridge(m) * part + 26 * (hsh(row, n, 302) - 0.5)) / 2.5)
            d = deep + 2.5 * int(4 * hsh(row, n, 303)) - (5 if abs(m) > 105 and row else 0)
            if row == 0 or not -22.5 < m < 27.5 or row == 2:
                serac(x, x1, 0, min(top, 267.5 if row == 0 else 240), d, ("Ice", "IceL", "IceM", "Ice", "IceL")[int(5 * hsh(row, n, 305))],
                      (5, 7.5)[row > 0], 10 * row + n)
            x, n = x1 + (2.5 if row and hsh(row, n, 309) < 0.6 else 0), n + 1
    # great shards of clear ice on the two peaks and on the ledges
    for x, y, z, r, h, lean in ((-78, -13, 195, 11, 72, -0.2), (-60, -13, 195, 13, 92.4, -0.02), (-41, -13, 190, 10, 62, 0.24), (54, -13, 185, 9, 60, -0.18),
                                (71, -13, 185, 12, 84, 0.04), (90, -13, 175, 9.5, 56, 0.24), (-114, -12, 140, 8, 56, -0.1), (118, -12, 135, 8, 56, 0.06),
                                (-24, -30, 120, 6, 40, 0.1), (38, -34, 100, 7, 50, 0.12), (-98, -40, 80, 6, 42, -0.14)):
        w.add("IceL", crystal((x, y, z), (lean, -0.02, 1), r, h, roll=x))
    # an ice arch between the peaks, the frozen fall comes out of it: ribs of ice down to a stepped foot
    for x0, x1, top in ((-30, -10, 212.5), (-10, 15, 220), (15, 35, 212.5)):
        put(v, "Ice", x0, x1, 85, top - 5, 17.5)
        put(v, "Snow", x0, x1, top - 5, top, 20)
    arch(v, 2.5, 35, 155, 200, 60, 0)
    put(v, "IceM", -15, 20, 85, 155, 27.5)
    for q in range(14):
        a = -15 + 2.5 * q
        r = 2.5 * (1 + (q * 7) % 4)
        put(v, ("Snow", "IceL", "Ice")[q % 3], a, a + 2.5, 85, 155 - 2.5 * ((q * 5) % 4), 27.5 + r)
    put(v, "Snow", -15, 20, 152.5, 157.5, 30)
    for r, z0, z1 in ((27.5, 85, 95), (20, 95, 102.5), (12.5, 102.5, 110)):
        octa(v, "Snow", (2.5, -30), r, z0, z1, k=0.5)
    # the ring road on its arches
    put(v, "RoadD", -130, 130, 0, 72.5, 72.5, 57.5)
    for q in range(7):
        c = -110 + 37.5 * q
        arch(v, c, 27.5, 0, 65, 72.5, 57.5)
        x = 2.5 * round((c + 15) / 2.5)
        if x < 125:
            put(v, "Road", x, x + 7.5, 0, 72.5, 75, 72.5)
    put(v, "Road", -130, 130, 72.5, 80, 77.5, 40)
    put(v, "GoldD", -130, 130, 77.5, 80, 80, 77.5)
    for q in range(7):
        x = -122.5 + 37.5 * q
        put(v, "Gold", x + 5, x + 30, 85, 87.5, 77.5, 75)
        for u in (5, 27.5):
            put(v, "GoldD", x + u, x + u + 2.5, 80, 85, 77.5, 75)
        if q % 2:
            continue
        put(v, "Gold", x, x + 2.5, 80, 97.5, 77.5, 75)
        put(v, "GoldD", x - 2.5, x + 5, 95, 97.5, 80, 72.5)
        put(v, "Glow", x, x + 2.5, 97.5, 102.5, 77.5, 75)
        put(v, "Gold", x - 2.5, x + 5, 102.5, 105, 80, 72.5)
    # blue caves in the ice behind the arches, crystals on the ledges
    for c in (-72.5, 77.5):
        arch(v, c, 25, 0, 60, 80, 20)
    for x, y, z, r, h in ((-96, -36, 80, 4.5, 30), (-88, -38, 80, 3.2, 19), (92, -36, 80, 4.5, 32), (101, -38, 80, 3.2, 20),
                          (36, -36, 80, 4, 25)):
        w.add("Glow" if h > 30.5 else "IceL", crystal((x, y, z), (0.16 * (1 if x > 0 else -1), -0.1, 1), r, h, roll=x))
    return w


# ------------------------------------------------------------------------------------------------ 9: Cyber Mothership

@wall(9, "Cyber Mothership", (95, 190, 115))
def MothershipHull():
    """REF-204/205 the mothership's hull as a city: a deck of bays (vents, hangar doors, circuit plates) between buttresses, a
    promenade with a parapet, five towers in slate, lilac and plum with setbacks and window rows, pipes and bridges between
    them, a saucer held out on a docking arm, a landing deck, a docking ring, a dome and aerials. Green light only in windows,
    deck lamps and thin circuit lines"""
    w = Wall({"Deck": (189, 207, 175), "DeckD": (152, 166, 144), "Plate": (245, 245, 221), "PlateD": (212, 233, 195),
              "Slate": (173, 243, 193), "SlateD": (133, 185, 153), "Plum": (229, 198, 184), "PlumD": (173, 151, 143),
              "Violet": (245, 192, 225), "Teal": (161, 245, 191), "Glass": (120, 170, 136), "Pipe": (182, 245, 201)})
    v = w.grid(2.5)
    put(v, "DeckD", -130, 130, 0, 190, 15)
    put(v, "DeckD", -100, 105, 190, 205, 15)
    for z in (95, 130, 165):  # plate joints of the hull behind the towers
        put(v, "SlateD", -130, 130, z, z + 5, 17.5)
    # the deck: bays between buttresses
    put(v, "DeckD", -130, 130, 0, 57.5, 40)
    for n in range(8):
        x = -130 + 32.5 * n
        put(v, "Deck", x, x + 7.5, 0, 45, 52.5)
        put(v, "Deck", x, x + 7.5, 45, 52.5, 47.5)
        ink(v, "Violet", x + 2.5, x + 5, 10, 35, 52.5)
        a, b = x + 7.5, min(x + 32.5, 130)
        if n % 3 == 0:  # a vent: slats over a dark hollow
            cut(v, a + 2.5, b - 2.5, 10, 45, 40, 30)
            for z in (12.5, 22.5, 32.5):
                put(v, "Slate", a + 2.5, b - 2.5, z, z + 5, 37.5, 27.5)
        elif n % 3 == 1:  # a hangar door under a lit lintel
            cut(v, a + 2.5, b - 2.5, 0, 42.5, 40, 25)
            for z in (5, 15, 25):
                put(v, "PlumD", a + 2.5, b - 2.5, z, z + 7.5, 27.5, 22.5)
            put(v, "PlateD", a, b, 42.5, 47.5, 45)
            ink(v, "Glow", a + 7.5, b - 7.5, 42.5, 45, 45)
        else:  # a circuit plate: one line with a branch
            put(v, "Slate", a + 2.5, b - 2.5, 7.5, 45, 42.5)
            ink(v, "Glow", a + 5, a + 7.5, 12.5, 32.5, 42.5)
            ink(v, "Glow", a + 7.5, b - 7.5, 30, 32.5, 42.5)
            ink(v, "Teal", a + 12.5, b - 5, 12.5, 25, 42.5)
    # the promenade over it
    put(v, "Plate", -130, 130, 57.5, 62.5, 55)
    for n in range(7):
        x = -127.5 + 37.5 * n
        put(v, "Slate", x, x + 27.5, 62.5, 67.5, 55, 52.5)
        ink(v, "Glow", x + 12.5, x + 15, 60, 62.5, 55)
    # towers: x0, x1, body top, depth, crown top, body, piers
    towers = ((-125, -95, 190, 32.5, 215, "Slate", "SlateD"), (-82.5, -45, 255, 45, 290, "Deck", "Plate"),
              (-27.5, 5, 205, 32.5, 230, "Plum", "PlumD"), (22.5, 65, 270, 47.5, 305, "Slate", "PlateD"),
              (85, 120, 185, 32.5, 220, "PlumD", "Plum"))
    for n, (x0, x1, top, d, crown, body, pier) in enumerate(towers):
        put(v, body, x0, x1, 62.5, top, d)
        for x in (x0, x1 - 5):  # corner piers
            put(v, pier, x, x + 5, 62.5, top, d + 2.5)
        put(v, "Plate", x0 - 2.5, x1 + 2.5, top, top + 5, d + 5)
        put(v, body, x0 + 5, x1 - 5, top + 5, crown - 5, d - 10)
        ink(v, "Glass", x0 + 7.5, x1 - 7.5, top + 10, top + 15, d - 10)
        put(v, "PlateD", x0 + 2.5, x1 - 2.5, crown - 5, crown, d - 7.5)
        for f, z in enumerate(range(75, int(top) - 10, 17)):  # a storey: a sunk band of glass, a few rooms lit
            z = math.floor(z / 2.5) * 2.5
            if f % 4 == 3:
                put(v, "Violet" if f % 8 == 3 else "Plate", x0 + 5, x1 - 5, z + 2.5, z + 5, d + 2.5)
                continue
            cut(v, x0 + 5, x1 - 5, z, z + 7.5, d, d - 2.5)
            ink(v, "Glass", x0 + 5, x1 - 5, z, z + 7.5, d - 2.5)
            edge(v, "Glass", (x0, x1), 20, d - 5, z, z + 7.5)
            for q in range(int((x1 - x0 - 10) // 7.5)):
                if hsh(n, f, q, 91) < 0.34:
                    ink(v, "Glow", x0 + 7.5 + 7.5 * q, x0 + 12.5 + 7.5 * q, z + 2.5, z + 5, d - 2.5)
            if hsh(n, f, 92) < 0.45:
                edge(v, "Glow", (x0, x1), 22.5, 27.5, z + 2.5, z + 5)
    for x0, x1, z, d in ((-120, -102.5, 122.5, 32.5), (92.5, 112.5, 105, 32.5), (30, 52.5, 105, 47.5)):  # balconies
        put(v, "Plate", x0, x1, z, z + 2.5, d + 12.5)
        put(v, "Teal", x0, x1, z + 2.5, z + 7.5, d + 12.5, d + 10)
    # pipes in the gaps, with collars; bridges between the towers
    for x, z1 in ((-90, 180), (-40, 190), (12.5, 185), (72.5, 180), (125, 150)):
        put(v, "Pipe", x, x + 5, 62.5, z1, 25)
        put(v, "Pipe", x, x + 5, z1 - 5, z1, 25, 10)
        for z in (85, 130, 170):
            if z < z1 - 10:
                put(v, "Violet", x - 2.5, x + 7.5, z, z + 5, 27.5)
    put(v, "Plate", 5, 22.5, 142.5, 157.5, 32.5, 15)
    ink(v, "Glass", 5, 22.5, 147.5, 152.5, 32.5)
    ink(v, "Glow", 10, 15, 147.5, 152.5, 32.5)
    put(v, "PlateD", 65, 85, 112.5, 125, 30, 15)
    ink(v, "Glass", 65, 85, 117.5, 122.5, 30)
    # a landing deck on brackets, with lamps and a stack of crates
    put(v, "PlateD", -75, -52.5, 105, 112.5, 52.5)
    put(v, "PlateD", -80, -47.5, 112.5, 117.5, 57.5)
    put(v, "Plate", -87.5, -40, 117.5, 122.5, 65)
    for x in (-85, -65, -45):
        ink(v, "Glow", x, x + 2.5, 120, 122.5, 65)
    put(v, "Pipe", -82.5, -72.5, 122.5, 132.5, 60, 50)
    put(v, "Plum", -70, -62.5, 122.5, 127.5, 60, 52.5)
    # the saucer on its docking arm in front of the plum tower
    cx, cd = -11.25, 47.5
    put(v, "PlateD", -20, -2.5, 145, 155, 35)
    for key, r, z0, z1 in (("PlumD", 8.75, 137.5, 142.5), ("PlateD", 16.25, 142.5, 147.5), ("Plate", 22.5, 147.5, 152.5),
                           ("Teal", 16.25, 152.5, 157.5), ("Violet", 11.25, 157.5, 165), ("Violet", 6.25, 165, 170)):
        disc(v, key, cx, cd, r, z0, z1)
    for x in (-20, -12.5, -5):
        ink(v, "Glow", x, x + 2.5, 150, 152.5, 70)
    # the docking ring on the tall tower
    octa(v, "Plate", (43.75, 206.25), 18.75, -55, -45, axis="y", hole=13.75)
    octa(v, "Glow", (43.75, 206.25), 13.75, -50, -45, axis="y", hole=11.25)
    octa(v, "Violet", (43.75, 206.25), 11.25, -47.5, -40, axis="y")
    # crowns: a dome, aerials with short rungs on one side, a dish
    for r, z in ((13.75, 290), (11.25, 297.5), (6.25, 305)):
        disc(v, "Violet", -63.75, 23.75, r, z, z + (7.5 if r > 7 else 5))
    for x, z0, z1 in ((-112.5, 215, 250), (-12.5, 230, 272.5), (32.5, 305, 345), (102.5, 220, 247.5)):
        put(v, "Pipe", x, x + 2.5, z0, z1 - 5, 17.5, 15)
        for q in range(3):
            put(v, "Pipe", x + 2.5, x + 10 - 2.5 * q, z1 - 25 + 5 * q, z1 - 22.5 + 5 * q, 17.5, 15)
        put(v, "Glow", x, x + 2.5, z1 - 5, z1, 17.5, 15)
    put(v, "Pipe", 50, 52.5, 305, 312.5, 25, 22.5)
    put(v, "Plate", 45, 57.5, 312.5, 325, 27.5, 25)
    put(v, "Teal", 47.5, 55, 315, 322.5, 30, 27.5)
    return w


def setcells(v, t):
    """copy grid t's cells into v (same cell size) where v is still empty"""
    for c, k in t.cells.items():
        v.cells.setdefault(c, k)


# ------------------------------------------------------------------------------------------------ 10: Event Horizon

@wall(10, "Event Horizon", (230, 120, 60))
def AccretionWall():
    """REF-207/208 the rim of the black hole: a small black hole sunk in the wall inside stepped, bent rings of broken stone
    (never gold hoops: those are what the player flies through), and on both sides a ruined city whose towers bend toward it
    storey by storey, with broken tops and rows of small amber windows; orbit lanes of rubble along the foot"""
    w = Wall({"Rock": (212, 222, 205), "RockD": (175, 184, 172), "RockL": (240, 242, 232), "Mauve": (243, 240, 222),
              "Indigo": (178, 226, 236), "Rose": (245, 214, 170), "Glass": (142, 152, 146), "Hole": (92, 96, 96),
              "Copper": (240, 212, 152), "CopperD": (212, 184, 146)})
    v = w.grid(2.5)

    def crest(x):  # a jagged edge of broken wall, lower over the hole
        return math.floor((205 - 25 * math.exp(-(x / 45) ** 2) + 30 * hsh(math.floor((x + 130) / 12.5), 101)) / 2.5) * 2.5
    for n in range(21):
        x0 = -130 + 12.5 * n
        x1 = min(x0 + 12.5, 130)
        if x1 > x0:
            put(v, "Rock" if n % 3 else "RockD", x0, x1, 0, crest(x0 + 1), 20)
    # orbit lanes: three long ledges of rubble blocks, each its own length, depth and tone
    for t, (z0, z1, d) in enumerate(((0, 25, 77.5), (25, 45, 60), (45, 60, 47.5))):
        x, n = -130.0, 0
        while x < 130:
            x1 = min(130, x + 15 + 2.5 * math.floor(11 * hsh(t, n, 102)))
            dd = min(80, d + 2.5 * math.floor(4 * hsh(t, n, 103)))
            put(v, ("Rock", "RockL", "RockD", "Mauve")[int(4 * hsh(t, n, 104))], x, x1, z0, z1 - 2.5 * (hsh(t, n, 105) < 0.5), dd)
            if hsh(t, n, 106) < 0.35 and x1 - x > 20:
                ink(v, "Glow", x + 5, x1 - 5, z1 - 7.5, z1 - 5, dd)
            x, n = x1, n + 1
    # the bent towers: storeys of blocks, each pushed a little further toward the hole
    towers = ((-125, 30, 222.5, 42.5, 12.5, "Indigo", "Rock"), (-92.5, 35, 285, 50, 27.5, "Mauve", "RockD"),
              (57.5, 35, 260, 52.5, -25, "Rose", "RockD"), (97.5, 30, 210, 40, -10, "Indigo", "Rock"))
    for n, (x0, wide, top, d, lean, body, band) in enumerate(towers):
        z, f = 57.5, 0
        while z < top - 5:
            h = 22.5 if f % 2 else 17.5
            z1 = min(z + h, top)
            q = 2.5 * round(lean * ((z - 57.5) / (top - 57.5)) ** 1.6 / 2.5)
            slim = 2.5 * (z > 150) + 2.5 * (z > 210)
            a, b, dd = x0 + q + slim, x0 + q + wide - slim, d - 2 * slim
            put(v, band, a - 2.5, b + 2.5, z, z + 2.5, dd + 2.5)
            if z1 >= top - 5:  # the broken top: three stumps
                for m, hh in enumerate((0.45, 1.0, 0.65)):
                    u0 = a + 2.5 * math.floor((b - a) * m / 7.5)
                    u1 = b if m == 2 else a + 2.5 * math.floor((b - a) * (m + 1) / 7.5)
                    put(v, body, u0, u1, z + 2.5, min(280, z + 2.5 * max(2, round((z1 - z) * hh / 2.5))), dd - 5 * (m % 2))
                break
            put(v, body, a, b, z + 2.5, z1, dd)
            cut(v, a + 5, b - 5, z + 7.5, z1 - 5, dd, dd - 2.5)
            ink(v, "Glass", a + 5, b - 5, z + 7.5, z1 - 5, dd - 2.5)
            edge(v, "Glass", (a, b), 25, dd - 7.5, z + 7.5, z1 - 5)
            for m in range(int((b - a - 10) // 5)):  # rooms still lit
                if hsh(n, f, m, 107) < 0.4:
                    ink(v, "Glow", a + 6.25 + 5 * m, a + 8.75 + 5 * m, z + 7.5, z + 12.5, dd - 2.5)
            if hsh(n, f, 108) < 0.5:
                edge(v, "Glow", (a, b), 30, 32.5, z + 7.5, z + 12.5)
            z, f = z1, f + 1
    # a bridge torn off half way, slabs leaning on the wall
    put(v, "RockL", -57.5, -42.5, 82.5, 90, 40, 20)
    put(v, "RockL", -42.5, -37.5, 85, 90, 37.5, 20)
    put(v, "Rose", 32.5, 45, 60, 80, 35)
    put(v, "RockL", 45, 55, 60, 95, 30)
    put(v, "Mauve", -32.5, -15, 60, 72.5, 37.5)
    put(v, "Indigo", -15, -5, 60, 67.5, 42.5)
    # the black hole and its rings, squashed and tilted: whole stone rings near it, further out only broken pieces of ring
    c, bend = (0.0, 152.5), dict(flat=0.82, tilt=0.16)
    w.add("Hole", wheel((c[0], -21, c[1]), 24, 5, **bend))
    w.add("Glow", zig(hoop((c[0], -23.5, c[1]), 24.5, **bend), 2, 4))
    for r, wide, d0, d1, key in ((30.5, 10, 17.5, 29, "Rose"), (42, 12, 17, 35, "RockD")):
        w.add(key, zig(hoop((c[0], -(d0 + d1) / 2, c[1]), r, **bend), wide, d1 - d0))
    for r, wide, d0, d1, key, a0, a1 in ((54.5, 12, 16.5, 41, "CopperD", 25, 160), (54.5, 12, 16, 39, "Rock", 175, 262),
                                         (54.5, 12, 16.5, 42, "Copper", 275, 340), (70, 10, 15.5, 47.5, "RockD", 50, 105),
                                         (68, 9, 15.5, 45.5, "Copper", 205, 250), (69, 9, 15, 46.5, "Rock", 290, 325)):
        path = hoop((c[0], -(d0 + d1) / 2, c[1]), r, a0, a1, n=20, **bend)
        w.add(key, zig(path, wide, d1 - d0))
    return w


# ------------------------------------------------------------------------------------------------ 11: Mount Olympus

@wall(11, "Mount Olympus", (255, 206, 70))
def OlympusCliff():
    """REF-210 Olympus: a white mountain face stepped back in four terraces under a two-peak skyline with a snow cap,
    colonnades on three ledges (marble columns, gold capitals, an entablature with a gold frieze, shade behind), thin
    falls of gold light down the face, dark cypress spires and round olive trees on the ledges and crests"""
    w = Wall({"Rock": (226, 220, 206), "RockW": (238, 230, 212), "RockD": (198, 186, 168), "Marble": (248, 246, 240),
              "Shade": (168, 156, 150), "Snow": (250, 252, 255), "Gold": (255, 206, 70),
              "Cypress": (50, 100, 64), "CypressD": (34, 74, 52), "Olive": (150, 172, 98), "OliveD": (118, 142, 80),
              "Trunk": (124, 98, 72)})
    g = w.grid(5.0)
    peaks = ((-55, 300), (70, 278))
    ledges = (70, 140, 200)  # terrace floors: the face steps back at each
    deep = (80, 60, 40, 25)  # terrace depths, foot to crest

    def top(x):
        x = q10(x)
        t = max(max(h - 1.25 * abs(x - px) for px, h in peaks) + 12 * (n1(x, 121, 30) - 0.5), 215)
        e = abs(x) - 108
        if e > 0:
            t -= 40 * math.ceil(e / 10)
        return math.floor(t / 10) * 10

    def tier(z):
        return sum(z >= L for L in ledges)

    runs = ((70, -115, -25), (140, 25, 115), (200, -95, -30))  # colonnades: (ledge, x range)

    def depth(x, z):
        t = tier(z)
        d = deep[t]
        lip = z >= (ledges + (999,))[t] - 10  # the top 10 studs of each terrace stay whole: ledge edges, column feet
        under = any(x0 - 5 <= x <= x1 + 5 and L <= z < L + 40 for L, x0, x1 in runs)
        if not lip and not under and hsh(math.floor((q10(x) + 130) / 10), t, 126) < 0.3:
            d -= 10  # recessed bays between rock piers
        return d

    def key(x, y, z):
        if top(x) >= 250 and z > top(x) - 25:
            return "Snow"
        return ("Rock", "RockW", "Rock", "RockD", "RockW")[int((z + 8 * n1(q10(x), 123, 40)) // 28) % 5]
    relief(g, top, depth, key)
    for c in tops(g):
        if (c[2] + 1) * 5 >= 240:
            g.cells[c] = "Snow"
    # colonnades: columns on the ledge's front edge, an entablature back to the face, the face behind in shade
    for L, x0, x1 in runs:
        yf, yb = -deep[tier(L - 1)], -deep[tier(L)]
        xs = [x for x in range(x0, x1, 5) if top(x) >= L + 45]
        if not xs:
            continue
        x0, x1 = xs[0], xs[-1] + 5
        g.paint("Shade", lambda x, y, z: x0 < x < x1 and yb < y < yb + 5 and L < z < L + 25)
        for x in range(x0, x1 - 4, 15):
            box(g, "Marble", (x, yf, L), (x + 5, yf + 5, L + 20))
            box(g, "Gold", (x, yf, L + 20), (x + 5, yf + 5, L + 25))
        box(g, "Marble", (x0, yf, L + 25), (x1, yb, L + 30))
        box(g, "Gold", (x0, yf, L + 30), (x1, yf + 5, L + 35))
    # falls of gold light: recessed glowing lines from under the crest down the terraces
    f = fronts(g)
    for x, z0, z1 in ((-2.5, 10, 300), (-112.5, 110, 300), (72.5, 180, 300), (102.5, 10, 135), (-62.5, 240, 300)):
        i = math.floor(x / 5)  # each clear of the colonnades
        for k in range(z0 // 5, int((min(z1, top(x) - 15)) // 5)):
            seam(g, f, i, k)
    # cypress spires and olive trees on ledges (between the colonnades) and on the crests
    t = X.Vox(5.0, {})
    sites = [(x, L, -(deep[tier(L - 1)] + deep[tier(L)]) / 2) for L, xs in ((70, (0, 20, 45, 90, 115)), (140, (-110, -60, -15, 0)),
                                                                             (200, (0, 15, 60, 100))) for x in xs]
    sites += [(x,) + column_top(g, x) for x in (-80, -40, -25, 55, 85)]
    for n, (x, z, y) in enumerate(sites):
        if top(x) < z + 10:
            continue
        x, y = math.floor(x / 5) * 5 + 2.5, min(math.floor(y / 5) * 5 + 2.5, -12.5)  # cell centres: odd-width boxes
        near = (lambda px, x=x: abs(px - x) < 14)
        if n % 3 != 1:  # cypress: a 15-wide two-tone dark green column (round plus section) under a 5-wide spire
            h = 40 + 10 * int(hsh(n, 125) * 3)
            octa(t, "Cypress", (x, y), 7.5, z, z + h - 20, k=0.8)
            box(t, "Cypress", (x - 2.5, y - 2.5, z + h - 20), (x + 2.5, y + 2.5, z + h))
            t.paint("CypressD", lambda px, py, pz, x=x: near(px) and px > x, only=["Cypress"])
        else:  # olive: a short trunk under a wide grey-green crown
            box(t, "Trunk", (x - 2.5, y - 2.5, z), (x + 2.5, y + 2.5, z + 10))
            puff(t, "Olive", (x, y, z + 16), (13, 9, 8))
            t.paint("OliveD", lambda px, py, pz, n=n: near(px) and hsh(math.floor(px / 5), math.floor(pz / 5), n) < 0.3,
                    only=["Olive"])
    setcells(g, t)
    SkyP.prune(w)
    return w


# ------------------------------------------------------------------------------------------------ 12: Astral Pantheon

def hero(v, cx, z, d, pose):
    """a statue of a winged hero, 65 high, standing at d: robe, belt, chest, head with a crest, stepped wings, one arm up with a
    spear or a star, the other on a shield"""
    def b(key, x0, x1, z0, z1, d1, d0=0.0):  # mirrored for every second statue
        if pose % 2:
            x0, x1 = -x1, -x0
        put(v, key, cx + x0, cx + x1, z + z0, z + z1, d + d1, d + d0)
    b("Statue", -7.5, -2.5, 0, 12.5, 7.5)  # legs under the robe, one a step ahead
    b("Statue", 0, 5, 0, 12.5, 10, 2.5)
    b("Statue", -7.5, 7.5, 12.5, 20, 7.5)
    b("Statue", -5, 5, 20, 27.5, 7.5)
    b("Rose", -5, 5, 25, 27.5, 10)
    b("Statue", -7.5, 7.5, 27.5, 40, 7.5)
    b("Marble", -5, 5, 30, 37.5, 10)
    b("Statue", -2.5, 2.5, 40, 42.5, 5)
    b("Statue", -5, 5, 42.5, 50, 7.5)
    b("Rose", -2.5, 2.5, 50, 55, 7.5, 2.5)  # the crest
    b("Statue", 7.5, 12.5, 32.5, 45, 7.5, 2.5)  # the raised arm
    b("Statue", 10, 12.5, 45, 50, 7.5, 2.5)
    b("Rose", 10, 12.5, 10, 32.5, 10, 7.5)  # the spear
    b("Rose", 10, 12.5, 32.5, 62.5, 10, 7.5)
    b("Marble", 10, 12.5, 57.5, 65, 10, 5)
    b("Statue", -12.5, -7.5, 25, 37.5, 7.5, 2.5)
    b("Rose", -15, -7.5, 10, 27.5, 12.5, 7.5)  # the shield
    b("Marble", -12.5, -10, 15, 22.5, 15, 12.5)
    for q, (out, lo, hi) in enumerate(((10, 25, 47.5), (12.5, 20, 52.5), (15, 22.5, 55), (17.5, 27.5, 60), (20, 35, 62.5), (22.5, 45, 65))):  # feathers
        for sx in (-1, 1):
            x0, x1 = sorted((sx * (out - 2.5), sx * out))
            put(v, "Marble" if q % 2 else "Statue", cx + x0, cx + x1, z + lo, z + hi, d + 2.5)


@wall(12, "Astral Pantheon", (170, 150, 135))
def PantheonColonnade():
    """REF-213/214 a pantheon front: four pale columns with rose-gold rings, stepped feet and capitals under a beam with teeth
    and a stepped gable; in the open bays winged heroes on pedestals before dark star maps with thin constellation lines, in the
    middle the great star wheel over a double door; three wide steps with a star chart. Light only in small stars and lamps"""
    w = Wall({"Marble": (245, 245, 242), "MarbleD": (212, 218, 218), "Frost": (238, 245, 245), "Teal": (153, 160, 167), "TealD": (125, 126, 138),
              "Step": (222, 228, 228), "StepD": (184, 194, 198), "Rose": (245, 200, 172), "RoseD": (238, 164, 142), "Statue": (245, 242, 230)})
    v = w.grid(2.5)
    # the wall: dark glass panels between marble ribs, lower and plain at the ends
    put(v, "Teal", -130, 130, 0, 195, 15)
    put(v, "Teal", -112.5, 112.5, 195, 245, 15)
    for x in (-130, 125):
        put(v, "MarbleD", x, x + 5, 45, 195, 20)
    put(v, "Marble", -130, 130, 195, 202.5, 22.5)
    put(v, "RoseD", -130, 130, 190, 195, 20)
    # the steps, the lowest carries a star chart
    for n, (z1, d) in enumerate(((17.5, 80), (32.5, 70), (45, 60))):
        put(v, ("Step", "Marble", "Step")[n], -130, 130, 0, z1, d)
        ink(v, "StepD", -130, 130, z1 - 5, z1 - 2.5, d)
    for x in range(-115, 130, 30):
        ink(v, "RoseD", x, x + 10, 5, 7.5, 80)
        ink(v, "Glow", x + 2.5, x + 5, 5, 7.5, 80)
    # four columns: foot, drum with stripes for flutes, rings, capital with scrolls
    for x in (-97.5, -32.5, 32.5, 97.5):
        put(v, "Marble", x - 15, x + 15, 45, 55, 57.5, 15)
        prof = [(54, 14.5, "Rose"), (59, 14.5, "Rose"), (60, 12.4, "Frost")]
        for z0, z1 in ((60, 108), (112, 156), (160, 194)):
            prof += [(z0 + 7, 12.2, "Frost"), ((z0 + z1) / 2, 12, "Marble"), (z1 - 7, 11.8, "Frost"), (z1, 11.8, "Rose"), (z1 + 0.5, 14, "Rose"), (z1 + 3.5, 14, "Rose"),
                     (z1 + 4, 11.8, "Frost")]
        drum(w, x, 40, prof + [(206, 13, "Frost")])
        put(v, "Marble", x - 12.5, x + 12.5, 205, 210, 55, 15)
        put(v, "Marble", x - 15, x + 15, 210, 217.5, 57.5, 15)
        for u in (-17.5, 12.5):
            put(v, "Rose", x + u, x + u + 5, 205, 212.5, 57.5, 47.5)
    # the beam: rose gold, a frieze of plates and stars, teeth, cornice
    put(v, "RoseD", -112.5, 112.5, 217.5, 225, 52.5)
    put(v, "Teal", -110, 110, 225, 240, 47.5)
    for n in range(9):
        x = -110 + 25 * n
        put(v, "Marble", x, x + 10, 225, 240, 50)
        if n < 8:
            w.add("Glow", sparkle((x + 17.5, -48.1, 232.5), 4.6, 0.6))
    for n in range(23):
        put(v, "Marble", -112.5 + 10 * n, -107.5 + 10 * n, 240, 245, 55)
    put(v, "Marble", -115, 115, 245, 252.5, 60)
    put(v, "Rose", -117.5, 117.5, 252.5, 255, 62.5)
    # the stepped gable with a star wheel, winged corner stones
    for n in range(6):
        r = 85 - 15 * n
        put(v, "Marble" if n % 2 else "MarbleD", -r, r, 255 + 6 * n - (6 * n) % 2.5, 261 + 6 * n - (6 * n + 6) % 2.5 + 0, 37.5 - 2.5 * n)
        put(v, "Rose", -r - 2.5, -r + 5, 255 + 6 * n - (6 * n) % 2.5, 263.5 + 6 * n - (6 * n + 6) % 2.5, 42.5 - 2.5 * n)
        put(v, "Rose", r - 5, r + 2.5, 255 + 6 * n - (6 * n) % 2.5, 263.5 + 6 * n - (6 * n + 6) % 2.5, 42.5 - 2.5 * n)
    octa(v, "Rose", (0, 270), 13.75, -42.5, -20, axis="y", hole=8.75)
    octa(v, "TealD", (0, 270), 8.75, -37.5, -20, axis="y")
    w.add("Glow", sparkle((0, -39, 271), 6.5, 1.2))
    for x in (-97.5, 97.5):
        put(v, "Marble", x - 10, x + 10, 255, 262.5, 47.5, 15)
        for q in range(4):
            for sx in (-1, 1):
                x0, x1 = sorted((x + sx * (2.5 + 2.5 * q), x + sx * (5 + 2.5 * q)))
                put(v, "Statue", x0, x1, 262.5 + 2.5 * q, 275 + 5 * q, 32.5, 25)
        put(v, "Rose", x - 2.5, x + 2.5, 262.5, 280, 35, 25)
    put(v, "Rose", -2.5, 2.5, 287.5, 292.5, 27.5, 17.5)
    w.add("Marble", sparkle((0, -22.5, 293), 7, 2))
    # the bays: a hero on a pedestal before a tall star map
    for n, x in enumerate((-65, 65)):
        arch(v, x, 40, 55, 185, 15, 10)
        put(v, "MarbleD", x - 25, x - 20, 45, 165, 20)
        put(v, "MarbleD", x + 20, x + 25, 45, 165, 20)
        put(v, "Marble", x - 15, x + 15, 45, 72.5, 52.5)
        put(v, "Rose", x - 17.5, x + 17.5, 72.5, 77.5, 55)
        put(v, "TealD", x - 10, x + 10, 52.5, 67.5, 52.5)
        w.add("Glow", sparkle((x, -53.1, 60), 5, 0.6))
        hero(v, x, 77.5, 37.5, n)
    for path in (((-79, 96), (-71, 112), (-80, 132), (-68, 150), (-56, 160)), ((-50, 98), (-55, 118), (-49, 136)),
                 ((79, 100), (70, 118), (78, 136), (64, 152), (72, 168)), ((50, 104), (57, 124), (51, 144))):
        w.add("Marble", zig([(x, -10.6, z) for x, z in path], 0.9, 0.8))
        for n, (x, z) in enumerate(path):
            w.add("Glow", sparkle((x, -11.6, z), 3.4 if n % 3 else 4.6, 0.6))
    # the middle bay: the great star map, rings round a pole star, a double door of glass under it
    octa(v, "Rose", (0, 157.5), 23.75, -27.5, -12.5, axis="y", hole=18.75)
    octa(v, "TealD", (0, 157.5), 18.75, -20, -10, axis="y")
    w.add("Marble", zig(hoop((0, -20.4, 157.5), 12, n=12), 0.9, 1))
    w.add("Glow", sparkle((0, -21, 157.5), 7, 1.4))
    for q in range(6):
        a = math.tau * q / 6 + 0.3
        w.add("Glow", sparkle((12 * math.cos(a), -21.2, 157.5 + 12 * math.sin(a)), 2.4, 0.6))
    arch(v, 0, 30, 45, 117.5, 15, 7.5)
    put(v, "MarbleD", -20, -15, 45, 125, 20)
    put(v, "MarbleD", 15, 20, 45, 125, 20)
    put(v, "Marble", -22.5, 22.5, 120, 127.5, 22.5)
    put(v, "Rose", -1.25, 1.25, 45, 115, 10)
    for x in (-10, 7.5):
        for z in (55, 75, 95):
            put(v, "RoseD", x, x + 2.5, z, z + 10, 10)
    # lamps on the top step
    for x in (-12.5, 10):
        put(v, "Rose", x, x + 2.5, 45, 60, 57.5, 55)
        put(v, "Glow", x, x + 2.5, 60, 65, 57.5, 55)
        put(v, "Rose", x - 2.5, x + 5, 65, 67.5, 60, 52.5)
    return w


# ------------------------------------------------------------------------------------------------ 13: Chrono Sanctum

@wall(13, "Chrono Sanctum", (255, 224, 150))
def DuneCanyon():
    """four sand-worn mesas of different height in front of a dark cleft, the same bands of rock running through all of them: thick
    soft bands worn back, thin hard ones standing out as ledges; a natural bridge between two of them, balanced stones on top, a
    great sundial with turquoise hours carved into the tallest, a small one, a temple front with columns at the foot, sand that runs
    from the ledges onto the dunes, one fossil and one gear half in the sand. Light only in the temple's lamps"""
    w = Wall({"Sand": (202, 160, 140), "SandL": (218, 198, 166), "Ochre": (166, 122, 106), "Rust": (124, 86, 88), "RustD": (92, 66, 80), "Plum": (48, 50, 78), "Bone": (222, 220, 204), "BoneD": (176, 158, 152),
              "Verd": (30, 216, 208), "Copper": (150, 100, 78), "Brass": (206, 168, 104)})
    v = w.grid(2.5)
    q5 = lambda a: 2.5 * round(a / 2.5)  # noqa: E731
    put(v, "Plum", -130, 130, 0, 200, 10)
    bands = ((25, "Rust", 5), (7.5, "Ochre", 10), (35, "Ochre", 0), (7.5, "SandL", 7.5), (35, "Sand", 0), (7.5, "Rust", 5), (32.5, "Ochre", -2.5), (10, "SandL", 5), (35, "Sand", -2.5), (7.5, "Rust", 2.5),
             (35, "Ochre", -5), (7.5, "SandL", 2.5), (30, "Sand", -7.5), (7.5, "SandL", 0))

    def mesa(n, cx, hw, top, d):
        """a mesa: the bands from the bottom up, each a block with cut corners and worn steps, a gully down its front"""
        z = 0.0
        for m, (h, key, out) in enumerate(bands):
            z0, z = z, z + h
            if z0 >= top:
                break
            t, z1 = z0 / 300, min(z, top)
            dx = 5 * hsh(n, m, 161) - 2.5
            x0, x1 = q5(cx - hw * (1.08 - 0.35 * t) - out + dx), q5(cx + hw * (1.08 - 0.35 * t) + out + dx)
            dd = q5(d * (1.05 - 0.35 * t) + out)
            soft = h > 12
            put(v, key, max(-130, x0), min(130, x1), z0, z1, dd - (10 if soft else 5))
            put(v, key, max(-130, x0 + (7.5 if soft else 5)), min(130, x1 - (7.5 if soft else 5)), z0, z1, dd)
            if soft:  # the lower half worn less than the upper half, blocks left standing
                a = q5(x0 + 7.5 + (x1 - x0 - 35) * hsh(n, m, 162))
                put(v, key, max(-130, a), min(130, a + 20), z0, q5(z0 + (z1 - z0) * 0.6), dd + 5)
                g = q5(x0 + 12.5 + (x1 - x0 - 30) * hsh(n, m, 163))
                cut(v, g, g + 5, z0, z1, 80, dd - 7.5)
                put(v, "RustD", g, g + 5, z0, z1, dd - 7.5, 10)
        return q5(cx), min(z, top)
    mesa(0, -98, 34, 245, 50)
    mesa(1, -34, 27, 150, 66)
    mesa(2, 32, 37, 282.5, 47)
    mesa(3, 100, 31, 210, 58)
    # the natural bridge, thinner in the middle
    for k, (x0, x1, z0, z1) in enumerate(((-80, -57.5, 177.5, 210), (-57.5, -40, 187.5, 212.5), (-40, -17.5, 192.5, 212.5), (-17.5, 0, 187.5, 210), (0, 12.5, 175, 207.5))):
        put(v, "Ochre", x0, x1, z0, z1 - 7.5, 37.5, 15)
        put(v, "SandL", x0, x1, z1 - 7.5, z1, 40, 12.5)

    def stones(x, d, z, sizes):
        """stones balanced on one another, a wide flat one on top"""
        for q, (r, h, key) in enumerate(sizes):
            pad(v, key, x + (2.5 if q % 2 else 0), d, r, z, z + h)
            z += h
    stones(-110, 25, 245, ((7.5, 12.5, "Ochre"), (5, 10, "Sand"), (12.5, 10, "SandL")))
    stones(-80, 30, 245, ((5, 10, "Rust"), (10, 7.5, "SandL")))
    stones(-50, 40, 150, ((7.5, 10, "Rust"), (5, 12.5, "Ochre"), (10, 7.5, "SandL")))
    stones(97.5, 30, 210, ((12.5, 17.5, "Ochre"), (7.5, 15, "Sand"), (5, 7.5, "Rust"), (15, 10, "SandL")))
    stones(122.5, 27.5, 210, ((5, 12.5, "Rust"), (7.5, 7.5, "SandL")))
    stones(40, 22.5, 282.5, ((7.5, 10, "Rust"), (12.5, 7.5, "SandL")))

    def sundial(cx, cz, r, d, d0):
        """a round face with a copper rim, twelve turquoise hours and a hand of steps that stands out"""
        for k in range(int(-r / 2.5), int(r / 2.5)):
            zz = 2.5 * k + 1.25
            a = q5(math.sqrt(r * r - zz * zz))
            put(v, "Copper", cx - a, cx + a, cz + zz - 1.25, cz + zz + 1.25, d, d0)
            if abs(zz) < r - 5:
                b = q5(math.sqrt((r - 5) ** 2 - zz * zz))
                cut(v, cx - b, cx + b, cz + zz - 1.25, cz + zz + 1.25, 80, d - 5)
                ink(v, "Bone", cx - b, cx + b, cz + zz - 1.25, cz + zz + 1.25, d - 5)
        s = 5 if r > 20 else 2.5
        for h in range(12):
            a = math.tau * h / 12
            x, z = q5(cx + (r - 6 - s / 2) * math.sin(a) - s / 2), q5(cz + (r - 6 - s / 2) * math.cos(a) - s / 2)
            put(v, "Verd", x, x + s, z, z + s, d - 2.5, d - 7.5)
        for q in range(int(r * 0.6 // 5)):
            put(v, "Copper", cx - 2.5, cx + 2.5, cz - 2.5 + 5 * q, cz + 2.5 + 5 * q, d + 10 - 2.5 * q, d - 7.5)
        pad(v, "Brass", cx, d - 2.5, 5, cz - 5, cz)
    sundial(30, 205, 32.5, 55, 15)
    sundial(-97.5, 135, 20, 62.5, 20)

    # the temple at the foot of the tallest mesa: steps, four columns, a dark door, two lamps
    cut(v, 2.5, 62.5, 0, 75, 80, 25)
    put(v, "Plum", 2.5, 62.5, 0, 75, 25)
    put(v, "RustD", 2.5, 62.5, 0, 75, 30)
    cut(v, 25, 40, 0, 47.5, 80, 15)
    put(v, "Plum", 25, 40, 0, 47.5, 15)
    for q in range(3):
        put(v, "SandL" if q % 2 else "Sand", -2.5 + 2.5 * q, 67.5 - 2.5 * q, 5 * q, 5 * q + 5, 75 - 5 * q)
    for x in (5, 17.5, 40, 52.5):
        put(v, "Sand", x, x + 7.5, 15, 57.5, 57.5, 50)
        put(v, "SandL", x - 2.5, x + 10, 15, 20, 60, 47.5)
        put(v, "SandL", x - 2.5, x + 10, 55, 60, 60, 47.5)
    put(v, "Sand", 0, 65, 60, 67.5, 62.5)
    put(v, "Verd", 5, 60, 62.5, 65, 65, 62.5)
    for q in range(4):
        put(v, "SandL" if q == 0 else "Ochre", 0 + 7.5 * q, 65 - 7.5 * q, 67.5 + 5 * q, 72.5 + 5 * q, 65 - 2.5 * q)
    w.add("Glow", beam((32.5, -36, 25), (32.5, -36, 37), 7, 7))
    put(v, "Copper", 30, 35, 37.5, 47.5, 37.5, 35)
    for x in (-7.5, 72.5):  # a fire bowl on each side of the steps
        pad(v, "Rust", x, 72.5, 5, 0, 20)
        pad(v, "Copper", x, 72.5, 7.5, 20, 25)
        w.add("Glow", beam((x, -72.5, 25.3), (x, -72.5, 33), 8, 8))
    # one gear half in the sand, one fossil in the rock
    for k in range(-2, 10):
        zz = 2.5 * k + 1.25
        a = q5(math.sqrt(max(0, 25 ** 2 - zz * zz)))
        b = q5(math.sqrt(max(0, 11 ** 2 - zz * zz)))
        for lo, hi in ((-a, -b), (b, a)):
            put(v, "Brass", -102.5 + lo, -102.5 + hi, 12.5 + 2.5 * k, 15 + 2.5 * k, 72.5, 62.5)
    for q in range(7):
        a = math.pi * (q + 0.5) / 7
        x, z = q5(-102.5 + 26 * math.cos(a) - 3.75), q5(12.5 + 26 * math.sin(a) - 3.75)
        put(v, "Brass", x, x + 7.5, z, z + 7.5, 70, 65)
    for k in range(-8, 8):
        zz = 2.5 * k + 1.25
        a = q5(math.sqrt(20 ** 2 - zz * zz))
        put(v, "Bone", 100 - a, 100 + a, 92.5 + 2.5 * k, 95 + 2.5 * k, 65 if abs(k + 0.5) < 6 else 62.5, 45)
    for q in range(120):  # the groove winds in
        rr = 17 - 0.115 * q
        x, z = 2.5 * math.floor((100 + rr * math.cos(0.13 * q)) / 2.5), 2.5 * math.floor((92.5 + rr * math.sin(0.13 * q)) / 2.5)
        cut(v, x, x + 2.5, z, z + 2.5, 80, 62.5)
        put(v, "BoneD", x, x + 2.5, z, z + 2.5, 62.5, 45)
    # sand that runs down: from a ledge onto a heap
    for x, z0, z1, d, wide in ((-62.5, 10, 140, 62.5, 5), (75, 10, 70, 62.5, 5), (-125, 10, 110, 52.5, 5), (62.5, 72.5, 240, 45, 5), (-20, 10, 65, 75, 5)):
        put(v, "SandL", x, x + wide, z0, z1, d, d - 5)
        put(v, "SandL", x + 2.5, x + 7.5, z0, q5(z0 + 0.5 * (z1 - z0)), d - 2.5, d - 5)
    for n, (cx, r, h, d) in enumerate(((-122.5, 25, 17.5, 80), (-60, 32.5, 25, 77.5), (-20, 22.5, 15, 80), (82.5, 27.5, 22.5, 77.5), (120, 25, 15, 80))):
        for q in range(int(h // 5)):
            t = q / (h // 5)
            put(v, "SandL" if q % 2 else "Sand", max(-130, q5(cx - r * (1 - t) - 2.5)), min(130, q5(cx + r * (1 - 0.8 * t) + 2.5)), 5 * q, 5 * q + 5, q5(d - 12 * t))
    return w


# ------------------------------------------------------------------------------------------------ 14: World Tree

@wall(14, "World Tree", (214, 245, 120))
def TrunkWall():
    """three giant living trunks, each a bundle of long bark ridges round a dark core, wide roots at the foot and boughs that fork
    into heaps of leaves at the top; in front of them moss shelves with ragged edges, mint mushrooms of three sizes with light under
    their caps, vines with leaves, steps of shelf fungus and one hollow with a lantern in it. Light only in the mushrooms, the
    lanterns and two thin veins of sap"""
    w = Wall({"Bark": (214, 128, 104), "BarkL": (240, 160, 128), "BarkD": (164, 92, 86), "Dark": (108, 66, 78), "Heart": (245, 190, 140), "Moss": (176, 200, 128),
              "MossL": (232, 240, 150), "MossD": (120, 150, 104), "Leaf": (150, 178, 132), "LeafL": (206, 226, 150), "LeafD": (112, 124, 110),
              "Vine": (134, 160, 104), "Stem": (245, 236, 214), "Cap": (190, 226, 238), "CapD": (132, 176, 206), "Shelf": (245, 196, 150)})
    v = w.grid(2.5)
    q5 = lambda a: 2.5 * round(a / 2.5)  # noqa: E731
    put(v, "Dark", -130, 130, 0, 200, 7.5)
    for n, (x0, x1, top, d) in enumerate(((-52.5, -42.5, 225, 15), (55, 65, 215, 15))):
        put(v, "BarkD" if n % 2 else "Dark", x0, x1, 0, top, d)  # thin trunks far behind
    trunks = ((-87, 34, 50, 222, 0.6), (6, 41, 62.5, 235, 2.2), (97, 29, 47.5, 212, 4.0))  # middle, half width, depth, top, sway

    def trunk(n, z):
        """middle, half width and depth of trunk n at height z: wide at the roots and where it forks"""
        c, r, d, top, ph = trunks[n]
        wide = 0.8 + 0.8 * math.exp(-z / 22) + 0.22 * max(0, (z - top + 50) / 50)
        return c + 4 * math.sin(z / 52 + ph), r * wide, min(72.5, d * (0.92 + 0.42 * math.exp(-z / 26)))
    for n, (_, r, _, top, _) in enumerate(trunks):
        cutsu = [-1.0]  # where one ridge ends and the next begins, -1 to 1 across the trunk
        while cutsu[-1] < 0.99:
            cutsu.append(min(1.0, cutsu[-1] + (8.5 + 3 * int(3 * hsh(n, len(cutsu), 141))) / r))
        steps = [0, 12.5, 35, 110, 190, top]
        for z0, z1 in zip(steps, steps[1:]):
            c, hw, dd = trunk(n, (z0 + z1) / 2)
            for a in (0.55, 0.95):  # the dark core, seen in the grooves
                put(v, "Dark", max(-130, q5(c - hw * a)), min(130, q5(c + hw * a)), z0, z1, max(10, q5(dd * math.sqrt(1 - a * a) - 7.5)))
            for q, (a, b) in enumerate(zip(cutsu, cutsu[1:])):
                x0, x1 = q5(c + hw * a), q5(c + hw * b)
                d = q5(dd * math.sqrt(max(0.05, 1 - ((a + b) / 2) ** 2)))
                piece = math.floor((z0 + 75 * hsh(n, q, 142)) / 80)  # a ridge is broken now and then
                d += 2.5 * int(3 * hsh(n, q, piece, 143)) - (0 if q % 2 else 2.5)
                key = (("Bark", "BarkL", "Bark"), ("BarkL", "Bark", "BarkL"), ("BarkD", "Bark", "BarkD"))[n][int(3 * hsh(n, q, piece, 144))]
                put(v, key, max(-130, x0 + 2.5), min(130, x1), z0, z1, min(77.5, d))
    solidf = lambda x, z: -front_y(v, x, z, 0)  # noqa: E731
    # roots: they leave the trunks low down and creep out over the ground, step by step
    for n, sx, x, z, d, k in ((0, -1, -110, 42.5, 40, 4), (0, 1, -60, 47.5, 45, 6), (1, -1, -24, 50, 55, 5), (1, 1, 40, 55, 52.5, 6), (2, -1, 72, 45, 40, 5), (2, 1, 116, 37.5, 45, 3)):
        for m in range(k):
            x0 = q5(x + sx * 8.5 * m)
            put(v, "Bark" if (m + n) % 3 else "BarkL", max(-130, x0 - 5), min(130, x0 + 7.5), 0, max(7.5, z - 7.5 * m), min(80, d + 5 * m))
            put(v, "Moss", max(-130, x0 - 5), min(130, x0 + 7.5), max(7.5, z - 7.5 * m), max(7.5, z - 7.5 * m) + 2.5, min(80, d + 5 * m), min(80, d + 5 * m) - 12.5)
    # the ground between the roots
    x, n = -130.0, 0
    while x < 130:
        x1 = min(130, x + 12.5 + 2.5 * int(5 * hsh(n, 145)))
        h, d = 5 + 2.5 * int(4 * hsh(n, 146)), 62.5 + 2.5 * int(6 * hsh(n, 147))
        put(v, "MossD", x, x1, 0, h, d)
        put(v, ("Moss", "MossL")[n % 2], x, x1, h, h + 2.5, d)
        x, n = x1, n + 1
    # moss shelves: half round plates that stand out from a trunk, with a ragged edge and moss hanging down
    shelves = ((-90, 120, 35, 70), (5, 82.5, 35, 77.5), (25, 170, 25, 72.5), (100, 130, 30, 67.5))
    for n, (cx, z, r, d) in enumerate(shelves):
        for x in range(int(cx - r), int(cx + r), 5):
            i = x // 5
            if x < -130 or x > 125:
                continue
            e = math.sqrt(max(0, 1 - ((x + 2.5 - cx) / r) ** 2))
            f = q5(10 + (d - 10) * e ** 0.6 - 2.5 * (hsh(i, n, 148) < 0.4))
            put(v, "BarkD", x, x + 5, z - 7.5, z - 2.5, f - 7.5)
            put(v, "Moss", x, x + 5, z - 2.5, z + 2.5, f)
            put(v, "MossL", x, x + 5, z + 2.5, z + 5, f - 2.5)
            if hsh(i, n, 149) < 0.6:
                put(v, "Moss" if i % 2 else "MossD", x, x + (5 if i % 3 else 2.5), z - 5 - 2.5 * int(6 * hsh(i, n, 150)), z - 2.5, f, f - 2.5)

    def lamp(x0, x1, z0, z1, d1, d0):  # a block of light, a solid of its own
        w.add("Glow", beam(((x0 + x1) / 2, -(d0 + d1) / 2, z0 + 0.3), ((x0 + x1) / 2, -(d0 + d1) / 2, z1 - 0.3), x1 - x0 - 0.6, d1 - d0 - 0.6))

    def mushroom(x, d, z, r, h):
        s = 2.5 if r < 9 else 5
        put(v, "Stem", x - s, x + s, z, z + h, d + s, d - s)
        lamp(x - r + 5, x + r - 5, z + h - 2, z + h + 0.5, d + r - 5, d - r + 5)
        pad(v, "CapD", x, d, r, z + h, z + h + 2.5)
        pad(v, "Cap", x, d, r, z + h + 2.5, z + h + 5)
        if r > 9:
            pad(v, "Cap", x, d, r - 2.5 if r < 12 else r - 5, z + h + 5, z + h + (7.5 if r < 12 else 10))
    for x, d, z, r, h in ((-105, 50, 122.5, 17.5, 30), (-82.5, 60, 122.5, 7.5, 12.5), (-15, 60, 87.5, 12.5, 20), (32.5, 57.5, 175, 15, 25), (15, 67.5, 175, 7.5, 10),
                          (110, 50, 132.5, 12.5, 20), (-42.5, 62.5, 15, 20, 35), (-17.5, 70, 12.5, 7.5, 12.5), (62.5, 67.5, 15, 10, 15)):
        mushroom(x, d, z, r, h)
    # the hollow in the middle trunk: a thick lip, light wood inside, a lantern
    c, z = 5, 125
    d = 47.5
    for k in span(-20, 22.5):
        half = 2.5 * round(15 * math.sqrt(max(0, 1 - ((2.5 * k + 1.25) / 21.5) ** 2)) / 2.5)
        zz = z + 2.5 * k
        put(v, "BarkL", c - half - 7.5, c + half + 7.5, zz, zz + 2.5, 65)
        if half:
            cut(v, c - half, c + half, zz, zz + 2.5, 80, 20)
            put(v, "Heart", c - half, c + half, zz, zz + 2.5, 20)
    put(v, "Vine", c, c + 2.5, z + 7.5, z + 22.5, 45, 42.5)
    pad(v, "Shelf", c, 42.5, 7.5, z + 5, z + 7.5)
    lamp(c - 7, c + 7, z - 7.7, z + 5.3, 49.5, 35.5)
    pad(v, "Shelf", c, 42.5, 5, z - 10, z - 7.5)
    # shelf fungus: steps of half plates up the bark
    for x, z, m, dx in ((-107.5, 62.5, 3, 7.5), (82.5, 165, 3, 7.5), (-70, 155, 3, -5)):
        for q in range(m):
            xx, zz, r = q5(x + dx * q), z + 12.5 * q, 12.5 - 2.5 * (q % 2)
            d = q5(max(solidf(xx - 5, zz), solidf(xx + 5, zz), 10))
            pad(v, "Shelf", xx, d, r, zz, zz + 5)
    # boughs and leaves
    for n, (x, d, z, r) in enumerate(((-108, 36, 246, 28), (-74, 46, 260, 34), (-38, 32, 244, 25), (8, 50, 272, 38), (48, 38, 250, 28), (96, 46, 254, 34), (-96, 62, 230, 14), (32, 66, 240, 14))):
        for q in range(5):  # a heap of blocks: one big, six round it, the light on their tops
            a, far = 1.05 * q + n, 0.62 * (q > 0)
            rr = 2.5 * round(r * ((0.72, 0.44, 0.52, 0.4, 0.5, 0.42, 0.46)[q]) / 2.5)
            xx, dd, zz = q5(x + r * far * math.cos(a)), q5(d + 0.55 * r * far * math.sin(2 * a + n)), q5(z + r * 0.75 * far * math.sin(a))
            hh = 2.5 * round(rr * 0.8 / 2.5)
            for key, za, zb in (("LeafD" if zz < z - 5 else "Leaf", zz - hh, zz + hh - 2.5), ("LeafL", zz + hh - 2.5, min(300, zz + hh))):
                x0, x1, d1 = max(-130, xx - rr), min(130, xx + rr), min(80, dd + rr)
                put(v, key, x0, x1, za, zb, d1 - 5 * (q == 0), max(0, dd - rr + 5))
                if q == 0:
                    put(v, key, x0 + 5, x1 - 5, za, zb, d1, max(0, dd - rr))
    for n, (_, _, d, top, _) in enumerate(trunks):  # the boughs carry the leaves
        c = trunk(n, top)[0]
        for sx in (-1, 0, 1):
            for m in range(4):
                x0 = q5(c + sx * (12 + 8 * m) - 5)
                put(v, "Bark" if sx else "BarkL", max(-130, x0), min(130, x0 + 10), top - 20 + 10 * m, top - 7.5 + 10 * m, d - 7.5 * abs(sx) - 5, 12.5)
    # lanterns under the leaves
    for x, d, z, h in ((-105, 60, 222.5, 20), (-45, 40, 225, 27.5), (30, 65, 235, 22.5), (62.5, 45, 227.5, 30), (112.5, 57.5, 230, 17.5), (-20, 52.5, 237.5, 32.5)):
        x = q5(x)
        put(v, "Vine", x, x + 2.5, z - h, z + 5, d, d - 2.5)
        put(v, "Shelf", x - 2.5, x + 5, z - h - 2.5, z - h, d + 2.5, d - 5)
        lamp(x - 2, x + 4.5, z - h - 10, z - h - 2.2, d + 2, d - 4.5)
    # vines: from the shelves and the boughs, a leaf on one side and then on the other
    for n, (x, d, z, h) in enumerate(((-65, 47.5, 117.5, 60), (32.5, 57.5, 80, 50), (47.5, 47.5, 170, 65), (77.5, 45, 127.5, 55), (122.5, 40, 127.5, 70), (-47.5, 25, 232.5, 110), (60, 25, 225, 80))):
        x = q5(x)
        put(v, "Vine", x, x + 2.5, z - h, z, d + 2.5, d)
        for q in range(int(h // 15)):
            s = 2.5 if (q + n) % 2 else -5
            put(v, "Leaf" if q % 3 else "LeafL", x + s, x + s + 5, z - h + 15 * q, z - h + 15 * q + 5, d + 5, d + 2.5)
    # sap: two thin veins up the bark
    vein(v, "Glow", ((-92.5, 25), (-92.5, 62.5), (-85, 62.5), (-85, 100)))
    vein(v, "Glow", ((107.5, 45), (107.5, 80), (100, 80), (100, 110)))
    return w


# ------------------------------------------------------------------------------------------------ 15: Starsea Lagoon

@wall(15, "Starsea Lagoon", (184, 255, 240))
def ReefWall():
    """a drowned coast: two towers of lilac rock, between them one great coral arch with a dark grotto, a second small arch at the foot
    of the right tower; shell terraces, each a basin with a ribbed rim and water in it, spill into one another all the way down;
    staghorn corals make the outline, a fan shell with a pearl sits in the grotto. Light only in the pearls"""
    w = Wall({"Rock": (150, 98, 128), "RockL": (190, 128, 150), "RockD": (102, 74, 106), "Deep": (62, 58, 78), "Sand": (240, 186, 168), "Shell": (245, 170, 160), "ShellD": (222, 122, 128),
              "Coral": (245, 98, 92), "CoralL": (245, 142, 118), "CoralD": (200, 66, 78), "Sun": (245, 122, 54), "SunL": (245, 160, 96), "Violet": (168, 80, 168), "VioletL": (206, 120, 190),
              "Water": (92, 156, 170), "WaterL": (214, 206, 208)})
    v = w.grid(2.5)
    q5 = lambda a: 2.5 * round(a / 2.5)  # noqa: E731
    put(v, "Deep", -130, 130, 0, 205, 7.5)
    x, n = -130.0, 0
    while x < 130:  # far rock, in columns
        x1 = min(130, x + 12.5 + 2.5 * int(4 * hsh(n, 201)))
        put(v, "RockD", x, x1, 0, 190 + 2.5 * int(14 * hsh(n, 202)), 12.5 + 2.5 * (n % 3))
        x, n = x1, n + 1

    def tower(n, cx, hw, top, d):
        """layers of rock, wide and narrow in turn, sand on every ledge"""
        z, m = 0.0, 0
        while z < top:
            z1 = min(top, z + 22.5 + 2.5 * int(7 * hsh(n, m, 203)))
            out = 1 if m % 2 else 0
            dx = 5 * hsh(n, m, 204) - 2.5
            a, b = max(-130, q5(cx - hw * (1.08 if out else 0.9) + dx)), min(130, q5(cx + hw * (1.08 if out else 0.9) + dx))
            dd = q5(d * (1.1 - 0.3 * z / top) + 7.5 * out)
            put(v, ("Rock", "RockL", "RockD", "RockL")[m % 4], a, b, z, z1, dd)
            xb = q5(a + (b - a - 25) * hsh(n, m, 205))  # a block that stands out of the layer
            put(v, "RockL" if out else "Rock", xb, xb + 25, z + 5, z1, dd + 5)
            if m % 4 == 1:
                put(v, "Sand", a, b, z1 - 2.5, z1, dd)
            z, m = z1, m + 1
    tower(0, -95, 33, 232, 35)
    tower(1, 95, 34, 262, 40)
    tower(2, -5, 50, 200, 22)

    def coral_arch(cx, r, t, z0, d1, d0, cols):
        """a round arch of coral on two legs: rows of blocks, the outer edge knobbly"""
        for k in range(0, int(z0 + r + t), 5):
            dz = max(0, k + 2.5 - z0)
            ro, ri = r + t, r
            a = q5(math.sqrt(max(0, ro * ro - dz * dz)))
            b = q5(math.sqrt(max(0, ri * ri - dz * dz)))
            key = cols[(k // 15) % 2]
            for s in (-1, 1):
                bump = 2.5 * (hsh(k // 15, s, int(cx), 206) < 0.5)
                lo, hi = sorted((cx + s * b, cx + s * (a + bump)))
                put(v, key, max(-130, lo), min(130, hi), k, k + 5, d1 - (5 if (k // 15) % 2 else 0), d0)
    cut(v, -42.5, 32.5, 0, 125, 80, 7.5)
    put(v, "Deep", -42.5, 32.5, 0, 130, 10)
    coral_arch(-5, 40, 17.5, 85, 62.5, 27.5, ("Coral", "CoralD"))
    cut(v, 67.5, 107.5, 0, 60, 80, 7.5)
    put(v, "Deep", 65, 110, 0, 62.5, 10)
    coral_arch(87.5, 20, 12.5, 35, 67.5, 30, ("Sun", "Sun"))

    def basin(cx, z, r, d):
        """a half round shell full of water: ribs round the rim, two steps under it"""
        n = 2 * int(r // 5)
        for i in range(n):
            x0, x1 = (min(130, max(-130, q5(cx - r + 2 * r * q / n))) for q in (i, i + 1))
            e = math.sin(math.pi * (i + 0.5) / n) ** 0.7
            f = q5(12.5 + (d - 12.5) * e)
            put(v, "ShellD", x0, x1, z - 17.5, z - 7.5, max(10, f - 12.5))
            put(v, "ShellD" if i % 2 else "Shell", x0, x1, z - 7.5, z, max(10, f - 5))
            put(v, "Shell" if i % 2 else "Sand", x0, x1, z, z + 5 + 2.5 * (i % 2), f - 2.5 * (i % 2))
            cut(v, x0, x1, z + 5, z + 7.5, max(10, f - 7.5), 10)
            put(v, "Water", x0, x1, z, z + 5, max(10, f - 7.5))

    def fall(x, wide, z0, z1, d):
        """water over a rim in three strands, straight down, foam where it lands"""
        h = z1 - z0
        put(v, "Water", x - wide / 2, x + wide / 2, z0, z1, d, d - 5)
        put(v, "Water", x - wide / 2 - 5, x - wide / 2, q5(z0 + 0.45 * h), z1, d - 2.5, d - 5)
        put(v, "Water", x + wide / 2, x + wide / 2 + 5, q5(z0 + 0.7 * h), z1, d - 2.5, d - 5)
        ink(v, "WaterL", x - wide / 2, x - wide / 2 + 2.5, z0, q5(z0 + 0.6 * h), d, ("Water",))
        ink(v, "WaterL", x + wide / 2 - 5, x + wide / 2 - 2.5, q5(z0 + 0.3 * h), z1, d, ("Water",))
        put(v, "WaterL", x - wide / 2 - 5, x + wide / 2 + 2.5, z0, z0 + 5, d + 2.5, d - 7.5)
        put(v, "WaterL", x - wide / 2 + 2.5, x + wide / 2 + 5, z0, z0 + 2.5, min(80, d + 5), d - 7.5)
    basins = ((-90, 65, 40, 80), (-97.5, 147.5, 32.5, 67.5), (0, 162.5, 40, 70), (92.5, 97.5, 37.5, 80), (97.5, 187.5, 32.5, 70))
    for b in basins:
        basin(*b)
    fall(-85, 10, 70, 152.5, 67.5)
    fall(20, 10, 5, 167.5, 67.5)
    fall(107.5, 10, 5, 102.5, 77.5)
    fall(87.5, 10, 102.5, 192.5, 70)

    # the sea bed: sand in steps, a pool under each fall
    x, n = -130.0, 0
    while x < 130:
        x1 = min(130, x + 12.5 + 2.5 * int(5 * hsh(n, 207)))
        put(v, "Sand" if n % 2 else "Shell", x, x1, 0, 5 + 2.5 * (n % 2), 65 + 2.5 * int(7 * hsh(n, 208)))
        x, n = x1, n + 1

    def staghorn(x, d, z, h, key, tip, s=1):
        """a branching coral: arms that spread from one foot in steps, pale tips"""
        x, d, z = q5(x), q5(d), q5(z)
        put(v, key, x - 7.5, x + 7.5, z, z + 7.5, d + 5, d - 5)
        for q, (lean, far) in enumerate(((-0.95, 0.62), (-0.35, 0.95), (0.25, 0.75), (0.8, 0.9), (1.5, 0.5))):
            m, dd = max(2, round(h * far / 12.5)), d + 2.5 * (q % 2)
            for k in range(m):
                xx = q5(x + s * lean * 10 * (k + 0.4))
                put(v, tip if k == m - 1 else key, xx - 2.5, xx + (5 if k < m - 1 else 2.5), z + 5 + 12.5 * k, z + 17.5 + 12.5 * k + (2.5 if k < m - 1 else 0), dd + 2.5, dd - 5)
    for a in ((-112.5, 22.5, 230, 45, "Violet", "VioletL"), (-75, 30, 230, 60, "Coral", "CoralL", -1), (-5, 27.5, 197.5, 55, "Sun", "SunL"), (65, 25, 230, 50, "Violet", "VioletL", -1), (102.5, 30, 260, 40, "Coral", "CoralL"),
              (-60, 67.5, 5, 50, "Violet", "VioletL"), (50, 65, 7.5, 60, "Violet", "VioletL", -1), (-40, 35, 165, 35, "Coral", "CoralL")):
        staghorn(*a)

    def tubes(x, d, z, key):
        for q, (dx, dd, h) in enumerate(((0, 0, 27.5), (12.5, 5, 17.5), (-10, 7.5, 12.5))):
            pad(v, key, x + dx, d + dd, 5, z, z + h)
            put(v, "Deep", x + dx - 2.5, x + dx + 2.5, z + h - 2.5, z + h, d + dd + 2.5, d + dd - 2.5)
    tubes(-105, 47.5, 70, "Sun")

    def brain(x, d, z, r, key, top):
        pad(v, key, x, d, r, z, z + r, 5)
        pad(v, top, x, d, r - 5, z + r, z + r + 5, 2.5)
    for a in ((-25, 67.5, 5, 12.5, "Coral", "CoralL"), (75, 55, 102.5, 12.5, "Coral", "CoralL"), (122.5, 70, 5, 10, "Coral", "CoralL"), (-120, 70, 5, 10, "Violet", "VioletL"), (87.5, 45, 7.5, 12.5, "Violet", "VioletL")):
        brain(*a)

    def pearl(x, d, z, s):
        """two blocks through each other, solids of their own"""
        w.add("Glow", beam((x, -d, z + 0.18 * s), (x, -d, z + 0.82 * s), s, s))
        w.add("Glow", beam((x, -d, z), (x, -d, z + s), 0.68 * s, 0.68 * s))

    def scallop(x, d, z, r, d0):
        """a fan shell that stands up, seven ribs, open to the front, a pearl at its foot"""
        for m in range(int(r * 1.3 // 7.5) + 1):
            zz = z + 7.5 * m
            t = (zz + 3.75 - z) / (r * 1.3)
            hw = r * (0.3 + 1.25 * t if t < 0.56 else math.sqrt(max(0, 1 - ((t - 0.56) / 0.5) ** 2)))
            for q in range(7):
                a, b = q5(x + hw * (2 * q / 7 - 1)), q5(x + hw * (2 * q / 7 + 2 / 7 - 1))
                put(v, "ShellD" if q % 2 else "Sand", a, b, zz, zz + 7.5, d - 5 * (q % 2) + (2.5 if t > 0.7 else 0), d0)
        put(v, "Shell", x - 10, x + 10, z - 5, z + 5, d + 15, d0)
        pearl(x, d + 6, z + 5.3, 0.5 * r)
    scallop(-17.5, 30, 15, 27.5, 10)
    scallop(-15, 35, 172.5, 17.5, 20)
    for x, d, z, s in ((-112, 47, 152.8, 9), (27, 47, 167.8, 9), (112, 47, 192.8, 9), (-68, 60, 70.3, 10), (112, 57, 102.8, 10)):
        pearl(x, d, z, s)
    return w


# ------------------------------------------------------------------------------------------------ 16: First Light

@wall(16, "First Light", (255, 232, 160))
def RadiantWall():
    """towers of crystal like the pipes of an organ, tall and low by turns, on terraces of pearl: lilac in their folds, rose and pearl
    where the sun meets them, a gold band round each and a cut point on top; two gates with gold arches lead into the dark behind,
    a sun of gold rays stands over the middle, clouds lie on the terraces. Light only in thin seams and in the heart of the sun"""
    w = Wall({"Pearl": (150, 146, 152), "PearlL": (172, 168, 166), "Rose": (150, 108, 124), "RoseD": (116, 66, 96), "Lilac": (98, 84, 136), "LilacD": (62, 50, 108), "Deep": (30, 34, 80),
              "Gold": (166, 122, 48), "GoldD": (122, 78, 44), "Cloud": (170, 164, 170)})
    v = w.grid(2.5)
    q5 = lambda a: 2.5 * round(a / 2.5)  # noqa: E731
    put(v, "Deep", -130, 130, 0, 200, 7.5)

    def tower(cx, d, r, top, tone, z0=0):
        """a crystal: a square block with cut corners, darker facets, a gold band, a point in three steps"""
        face, side, cap = {"p": ("Pearl", "Lilac", "PearlL"), "r": ("Rose", "RoseD", "Pearl"), "l": ("Lilac", "LilacD", "Rose")}[tone]
        c = max(2.5, q5(r * 0.4))
        x0, x1, b = max(-130, cx - r), min(130, cx + r), max(0, d - r)
        put(v, side, x0, x1, z0, top, min(80, d + r - c), b)
        put(v, face, max(-130, cx - r + c), min(130, cx + r - c), z0, top, min(80, d + r), b)
        band = q5(z0 + (top - z0) * (0.62 + 0.16 * hsh(int(cx), int(d), 221)))
        put(v, "Gold", max(-130, x0 - 2.5), min(130, x1 + 2.5), band, band + 7.5, min(80, d + r - c + 2.5), b)
        put(v, "Gold", max(-130, cx - r + c), min(130, cx + r - c), band, band + 7.5, min(80, d + r + 2.5), b)
        z, q = top, 0
        put(v, "GoldD", x0, x1, z, z + 2.5, min(80, d + r - c), b)
        put(v, "GoldD", max(-130, cx - r + c), min(130, cx + r - c), z, z + 2.5, min(80, d + r), b)
        z, rr = z + 2.5, r - 2.5
        while rr >= 2.5:
            h = 7.5 + 2.5 * (rr < 6)
            put(v, cap if q % 2 == 0 else face, max(-130, cx - rr), min(130, cx + rr), z, z + h, min(80, d + rr), max(0, d - rr))
            z, rr, q = z + h, rr - max(2.5, q5(r * 0.35)), q + 1
        return band
    for a in ((-120, 17.5, 12.5, 235, "l"), (-90, 17.5, 15, 255, "l"), (-55, 15, 12.5, 215, "l"), (-25, 17.5, 15, 245, "l"), (25, 17.5, 15, 240, "l"), (55, 15, 12.5, 220, "l"), (85, 17.5, 15, 270, "l"), (117.5, 17.5, 12.5, 230, "l"),
              (-105, 35, 17.5, 205, "p"), (-70, 32.5, 15, 175, "r"), (-40, 32.5, 12.5, 190, "p"), (37.5, 32.5, 12.5, 180, "r"), (67.5, 35, 15, 200, "p"), (102.5, 37.5, 20, 220, "p"),
              (-122.5, 52.5, 10, 120, "r"), (-85, 55, 12.5, 140, "p"), (80, 57.5, 12.5, 130, "r"), (120, 57.5, 10, 150, "p")):
        tower(*a)
    # terraces of pearl, a gold lip on each
    for x0, x1, z, d in ((-130, -72.5, 45, 72.5), (70, 130, 50, 75), (-75, -15, 85, 52.5), (15, 75, 90, 55), (-130, 130, 15, 77.5)):
        put(v, "Lilac", x0, x1, max(0, z - 25), z - 12.5, d - 10)
        put(v, "Rose", x0, x1, z - 12.5, z - 2.5, d - 5)
        put(v, "Gold", x0, x1, z - 2.5, z, d)
        put(v, "Pearl", x0, x1, z, z + 5, d - 2.5)
    # two gates
    for cx in (-45, 45):
        cut(v, cx - 17.5, cx + 17.5, 20, 72.5, 80, 7.5)
        put(v, "Deep", cx - 17.5, cx + 17.5, 20, 75, 10)
        for k in range(0, 30):
            zz = 20 + 2.5 * k
            dz = max(0, zz + 1.25 - 50)
            a, b = (q5(math.sqrt(max(0, rr * rr - dz * dz))) for rr in (25, 17.5))
            for lo, hi in ((cx - a, cx - b), (cx + b, cx + a)):
                put(v, "Gold" if k % 6 else "GoldD", lo, hi, zz, zz + 2.5, 60, 20)
    # the sun over the middle
    for q in range(12):
        a = math.tau * q / 12
        far = 47.5 if q % 2 == 0 else 37.5
        w.add("Gold" if q % 2 == 0 else "Rose", beam((18 * math.sin(a), -40, 165 + 18 * math.cos(a)), (far * math.sin(a), -40, 165 + far * math.cos(a)), 7 if q % 2 == 0 else 5, 7 if q % 2 == 0 else 5))
    for k in range(-9, 9):
        zz = 2.5 * k + 1.25
        a = q5(math.sqrt(22.5 ** 2 - zz * zz))
        put(v, "Gold", -a, a, 165 + 2.5 * k, 167.5 + 2.5 * k, 50, 20)
        if abs(zz) < 16:
            b = q5(math.sqrt(16.5 ** 2 - zz * zz))
            put(v, "PearlL", -b, b, 165 + 2.5 * k, 167.5 + 2.5 * k, 52.5, 20)
    for half, tall, deep in ((10, 5, 4.5), (7.5, 7.5, 5), (5, 10, 5.5)):  # a round heart of three blocks
        w.add("Glow", beam((0, -55.5, 165 - tall), (0, -55.5, 165 + tall), 2 * half, deep))
    # clouds on the terraces
    for x, d, z, r in ((-107.5, 62.5, 20, 17.5), (-72.5, 65, 20, 12.5), (0, 60, 20, 20), (70, 65, 20, 12.5), (105, 62.5, 20, 17.5), (-112.5, 57.5, 50, 12.5), (110, 60, 55, 15), (0, 30, 90, 17.5)):
        pad(v, "Cloud", x, d, r, z, z + 7.5, 5)
        pad(v, "Cloud", q5(x + 0.7 * r), d - 5, q5(0.7 * r), z, z + 12.5, 2.5)
        pad(v, "Cloud", q5(x - 0.3 * r), d - 5, q5(0.6 * r), z + 7.5, z + 17.5, 2.5)
    # seams of light
    for x, d, z0, z1 in ((-105, 52.5, 65, 120), (102.5, 57.5, 70, 135), (-40, 45, 100, 125), (67.5, 50, 105, 135)):
        put(v, "Glow", x - 1.25 - 1.25, x, z0, z1, d, d - 2.5)
    return w


# ------------------------------------------------------------------------------------------------ build / check / renders

SOFT = relight.light


def washed(meshes, reach):
    """relight's soft light, times slow waves of a few percent across the wall: no wide face stays one flat colour"""
    import numpy as np
    out = []
    for m, how in zip(meshes, SOFT(meshes, reach)):
        x, _, z = np.asarray(m[0]).T
        out.append(how * (0.95 + 0.05 * np.sin(x / 21 + 1.7 * np.sin(z / 47)) + 0.05 * np.sin(z / 27 + x / 71))[:, None])
    return out


def build(name):
    sp = REG[name]
    A.begin()
    wl = sp["build"]()
    main, glow, bad = wl.faces()
    parts = {name: Shell(main)}
    if glow:
        parts[name + "Glow"] = Shell(glow)
    obs, info = VM.finish_multi(name, parts, False)
    glb = os.path.join(OUT, name + ".glb")
    VM.export_multi(obs, glb, os.path.join(OUT, name + ".blend"))
    raw, gl = info["parts"][name], info["parts"].get(name + "Glow", 0)
    if raw + gl > MAX_TRIS:
        raise SystemExit("FAIL %s: %d tris before the light > %d" % (name, raw + gl, MAX_TRIS))
    relight.light = washed if sp["section"] in WASHED else SOFT
    relight.relight(glb, glb, min(2.5, (MAX_TRIS - gl) / raw), min(1800, MAX_TRIS - gl))  # the clouds' soft light
    j = relight.read(glb)[0]
    info["parts"] = {m["name"]: sum(j["accessors"][q["indices"]]["count"] // 3 for q in m["primitives"]) for m in j["meshes"]}
    info["tris"] = sum(info["parts"].values())
    sz = info["size"]
    row = {"name": name, "section": sp["section"], "zone": sp["zone"], "size": [sz[0], sz[2], sz[1]],
           "tris": info["tris"], "tris_main": info["parts"].get(name, 0), "tris_glow": info["parts"].get(name + "Glow", 0),
           "objects": list(parts), "glow_color": list(sp["glow"]) if glow else None,
           "files": {"glb": name + ".glb", "blend": name + ".blend"},
           "centres": info["centres"], "bad_normals": bad,
           "note": "size / centres in Roblox axes (x, y, z) = Blender (-x, z, y); detailed front = the Roblox -Z side"}
    jp = os.path.join(OUT, "section_walls.json")
    data = json.load(open(jp, encoding="utf-8")) if os.path.exists(jp) else {}
    data[name] = {**data.get(name, {}), **row}
    data = {k: data[k] for k in [n for n in REG if n in data] + [n for n in data if n not in REG]}
    with open(jp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    print("BUILT %s tris %s (%s, %d before the light) size %s bad_normals %d" % (name, info["tris"], info["parts"], raw + gl, row["size"], bad))
    return row


def _load(name):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(OUT, name + ".glb"))
    return [o for o in bpy.data.objects if o not in before and o.type == "MESH"]


def check(name):
    """script check of the exported GLB alone. Outward normals: the main mesh is closed except the left-out back-plane
    and bottom faces, so its signed volume about a point on both of those planes (y = back, z = bottom) is the solid's
    true volume, > 0 only when the faces point outward. The glow mesh is closed solids (volume about any point) plus
    glowing grid cells, open where they meet the rock, so it is measured about the same point (a front / top glow patch
    far behind or below the bbox centre made a correct mesh read negative about the centre)."""
    A.begin()
    obs = _load(name)
    bpy.context.view_layer.update()
    names = sorted(o.name for o in obs)
    tris = sum(len(p.vertices) - 2 for o in obs for p in o.data.polygons)
    pts = [o.matrix_world @ v.co for o in obs for v in o.data.vertices]
    ctr = [round((min(p[a] for p in pts) + max(p[a] for p in pts)) / 2, 4) for a in range(3)]
    vols = {}
    mo = next((o for o in obs if o.name == name), obs[0])
    vs_all = [mo.matrix_world @ v.co for v in mo.data.vertices]
    ref = Vector((0, max(p.y for p in vs_all), min(p.z for p in vs_all)))
    for o in obs:
        M = o.matrix_world
        vol = 0.0
        for poly in o.data.polygons:
            vs = [M @ o.data.vertices[i].co - ref for i in poly.vertices]
            for k in range(1, len(vs) - 1):
                vol += vs[0].dot(vs[k].cross(vs[k + 1])) / 6.0
        vols[o.name] = round(vol)
    bad = json.load(open(os.path.join(OUT, "section_walls.json"), encoding="utf-8"))[name]["bad_normals"]
    ok = (name in names and set(names) <= {name, name + "Glow"} and len(obs) <= 2 and tris <= MAX_TRIS
          and all(abs(c) <= 0.1 for c in ctr) and all(v > 0 for v in vols.values()) and bad == 0)
    print("CHECK %s %s objects %s tris %d centre %s volumes %s bad_normals %d" % (
        name, "PASS" if ok else "FAIL", names, tris, ctr, vols, bad))
    return ok


# --- render helpers (copies of the few studlib ones the views need)

SKY_TOP, SKY_BOT = (150, 196, 240), (226, 236, 250)
_mats = {}


def lin(c):
    return tuple((max(0, min(255, v)) / 255.0) ** 2.2 for v in c[:3]) + (1.0,)


def new_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = 16
    sc.view_settings.view_transform = "Standard"
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    wd = bpy.data.worlds.new("w")
    sc.world = wd
    wd.use_nodes = True
    wd.node_tree.nodes["Background"].inputs[0].default_value = (0.82, 0.86, 0.95, 1)
    wd.node_tree.nodes["Background"].inputs[1].default_value = 0.55
    for nm, e, dv in (("key", 2.6, (0.45, 0.75, -0.9)), ("fill", 0.6, (-0.6, -0.5, -0.5)),
                      ("rim", 0.7, (0.0, -1.0, -0.3))):
        ld = bpy.data.lights.new(nm, "SUN")
        ld.energy = e
        lo = bpy.data.objects.new(nm, ld)
        lo.rotation_euler = Vector(dv).normalized().to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(lo)
    return sc


def vc_mat(attr):
    if ("vc", attr) not in _mats:
        m = bpy.data.materials.new("vcr_" + attr)
        m.use_nodes = True
        nt = m.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        vc = nt.nodes.new("ShaderNodeVertexColor")
        vc.layer_name = attr
        gm = nt.nodes.new("ShaderNodeGamma")  # COLOR_0 holds sRGB numbers: undo for the render
        gm.inputs[1].default_value = 2.2
        nt.links.new(vc.outputs["Color"], gm.inputs[0])
        nt.links.new(gm.outputs[0], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.5
        m.use_backface_culling = True
        _mats[("vc", attr)] = m
    return _mats[("vc", attr)]


def flat_mat(c, emit=0.0):
    if ("flat", tuple(c), emit) not in _mats:
        m = bpy.data.materials.new("flat")
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = lin(c)
        if emit:
            b.inputs["Emission Color"].default_value = lin(c)
            b.inputs["Emission Strength"].default_value = emit
        _mats[("flat", tuple(c), emit)] = m
    return _mats[("flat", tuple(c), emit)]


def placed(name, glow, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    obs = _load(name)
    root = bpy.data.objects.new("root", None)
    bpy.context.scene.collection.objects.link(root)
    for o in obs:
        o.parent = root
        o.data.materials.clear()
        o.data.materials.append(flat_mat(glow, 2.2) if o.name.split(".")[0].endswith("Glow")
                                else vc_mat(o.data.color_attributes[0].name))
    root.rotation_mode = "ZYX"
    root.rotation_euler = tuple(math.radians(a) for a in rot)
    root.location = loc
    root.scale = (scale,) * 3
    return root, obs


def render(path, w, h):
    """render; composite the transparent film over a light-sky gradient; returns the covered fraction (alpha > .5)"""
    import numpy as np
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = w, h
    tmp = path + ".tmp.png"
    sc.render.filepath = tmp
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(tmp)
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)
    t = np.linspace(0, 1, h)[:, None, None]
    bg = np.broadcast_to(np.array(SKY_BOT) / 255.0 * (1 - t) + np.array(SKY_TOP) / 255.0 * t, (h, w, 3))
    rgb = a[..., :3] * a[..., 3:4] + bg * (1 - a[..., 3:4])
    o = bpy.data.images.new("out", w, h, alpha=False)
    o.pixels.foreach_set(np.concatenate([rgb, np.ones((h, w, 1))], 2).astype(np.float32).ravel())
    o.filepath_raw = path
    o.file_format = "PNG"
    o.save()
    cover = float((a[..., 3] > 0.5).mean())
    bpy.data.images.remove(im)
    bpy.data.images.remove(o)
    os.remove(tmp)
    return cover


def views(name, glow):
    """front / 3/4 / side / top copies side by side, orthographic from the front, back-face culled (a flipped face
    shows as a hole)"""
    new_scene()
    copies = [placed(name, glow, rot=r) for r in ((0, 0, 0), (20, 0, -38), (0, 0, -90), (90, 0, 0))]
    bpy.context.view_layer.update()
    ext = []
    for root, obs in copies:
        ps = [o.matrix_world @ v.co for o in obs for v in o.data.vertices]
        ext.append((min(p.x for p in ps), max(p.x for p in ps), min(p.z for p in ps), max(p.z for p in ps)))
    gap, x = 30.0, 0.0
    for (root, obs), e in zip(copies, ext):
        root.location.x = x - e[0]
        x += e[1] - e[0] + gap
    z0, z1 = min(e[2] for e in ext) - 20, max(e[3] for e in ext) + 20
    W = x - gap + 40
    cd = bpy.data.cameras.new("cam")
    cd.type = "ORTHO"
    cd.ortho_scale = W
    cd.clip_end = 3000
    cam = bpy.data.objects.new("cam", cd)
    bpy.context.scene.collection.objects.link(cam)
    cam.location = ((x - gap) / 2, -1000, (z0 + z1) / 2)
    cam.rotation_euler = (math.radians(90), 0, 0)
    bpy.context.scene.camera = cam
    os.makedirs(QA, exist_ok=True)
    render(os.path.join(QA, name + "_views.png"), 2000, int(2000 * (z1 - z0) / W))


# --- the flight view: the walls and floor pieces where Corridor.luau puts them, from the flight camera, in the game's light

WALL_TALL = (1.25, 1.25, 1.45, 1.35, 1.4, 1.65, 1.4, 1.5, 1.45, 1.5, 1.35, 1.5, 1.4, 1.65, 1.45, 1.5)  # Corridor.luau
MEGA_SIDE = "RLRRLLRLURLURLRU"  # Corridor.luau MEGAS: no wall in front of the section's landmark
CLIMB = math.radians(20)
ALONG, ABOVE = Vector((0, math.sin(CLIMB), -math.cos(CLIMB))), Vector((0, math.cos(CLIMB), math.sin(CLIMB)))
# the light of each section, fitted on 2026-12-25 to the game's pictures in qa/day4_coverage/map_before_pc_16x9 (mean error
# 4 to 8 of 255; section 1 is only rough): log light on a face looking -x, +x, -y, +y, down, up in the Blender view (r, g, b
# each), then contrast, brightness, saturation, haze (r, g, b). 13 to 16 have no pictures of the game yet: the row of a section with the
# sun in the same place (7, 12, 8, 11), turned until a mid grey shows about the section's OutdoorAmbient, as it does in the other twelve
LOOK = {
    1: (-1.55, -1.05, -0.98, -1.81, -1.21, -1.31, -1.71, -1.15, -1.18, -0.5, -0.5, -0.5, -0.5, -0.31, 0.63, -1.49, -0.94, -1.06, 0.54, 0.32, 1.26, -0.01, -0.01, 0.12),
    2: (-0.38, -0.61, -0.34, -0.84, -1.13, -0.85, -0.68, -1.01, -0.72, -0.5, -0.5, -0.5, -0.82, -1.15, -0.81, -0.15, -0.38, -0.19, 0.92, 0.31, 1.28, -0.01, -0.03, -0.01),
    3: (-2.31, -2.04, -1.75, -3.47, -2.97, -2.27, -3.23, -2.73, -2.12, -0.5, -0.5, -0.5, -3.58, -3.1, -2.28, -2.54, -2.17, -1.85, 2.13, 0.58, 1.07, 0, 0, 0.03),
    4: (-3.82, -3.36, -2.45, -3.79, -3.35, -2.44, -2.88, -2.61, -2.07, -0.5, -0.5, -0.5, -3.16, -2.87, -2.2, -1.82, -1.7, -1.56, 2.1, 0.61, 1.33, 0, 0, 0),
    5: (-3.51, -3.38, -2.66, -2.94, -2.85, -2.42, -3.02, -2.91, -2.44, -0.5, -0.5, -0.5, -3.03, -2.93, -2.51, -2.37, -2.33, -2.07, 2.74, 0.89, 1.19, 0, 0, 0),
    6: (0.7, 0.35, 1.06, 0.06, -0.47, 0.62, 0.31, -0.33, 0.79, -0.5, -0.5, -0.5, 0.22, 0.01, 0.67, 0.77, 0.41, 1.14, 0.8, -0.23, 1.32, 0, -0.02, 0.06),
    7: (-1.49, -2.16, -2.4, -2.21, -3.31, -3.66, -2.02, -3.06, -3.35, -0.5, -0.5, -0.5, -2.22, -3.8, -4.26, -1.83, -2.77, -3.12, 2.36, 0.71, 1.21, 0.01, 0, 0),
    8: (-1.42, -0.81, -0.32, -1.18, -0.66, -0.25, -0.97, -0.47, -0.12, -1.17, -0.65, -0.3, -1.13, -0.59, -0.19, 0.05, 0.18, 0.34, 0.88, 0.07, 1.36, -0.03, -0.04, -0.02),
    9: (-3.08, -3.36, -2.24, -3.52, -3.91, -2.48, -3.05, -3.35, -2.22, -0.5, -0.5, -0.5, -3.21, -3.53, -2.32, -2.07, -2.22, -1.65, 2.45, 0.73, 1.41, 0, 0, 0),
    10: (-0.17, -0.4, 0.31, -0.97, -1.67, -0.24, -0.5, -0.92, 0.13, -0.5, -0.5, -0.5, -0.87, -1.39, -0.12, -0.05, -0.47, 0.58, 0.94, -0.26, 1.14, 0.02, 0, -0.01),
    11: (1.61, 1.42, 0.98, 2.07, 1.9, 1.55, 1.83, 1.63, 1.22, -0.5, -0.5, -0.5, 1.74, 1.52, 1.04, 2.28, 2.11, 1.68, 0.36, 0.01, 1.23, -0.01, -0.1, -0.16),
    12: (-1.23, -0.31, -0.13, -1.65, -0.5, -0.28, -0.78, -0.1, 0.03, -0.5, -0.5, -0.5, -1.08, -0.3, -0.09, 0.13, 0.52, 0.67, 0.99, -0.1, 1.14, -0.02, -0.02, -0.03),
    13: (-1.39, -1.42, -1.79, -2.11, -2.57, -3.05, -1.92, -2.32, -2.74, -0.4, 0.24, 0.11, -2.12, -3.06, -3.65, -1.73, -2.03, -2.51, 2.36, 0.77, 1.21, 0.01, 0, 0),
    14: (-1.74, -0.52, -1.0, -2.16, -0.71, -1.15, -1.29, -0.31, -0.84, -1.01, -0.71, -1.37, -1.59, -0.51, -0.96, -0.38, 0.31, -0.2, 0.99, 0.02, 1.14, -0.02, -0.02, -0.03),
    15: (-0.8, 0.09, 0.11, -0.56, 0.24, 0.18, -0.35, 0.43, 0.31, -0.55, 0.25, 0.13, -0.51, 0.31, 0.24, 0.67, 1.08, 0.77, 0.88, 0.1, 1.36, -0.03, -0.04, -0.02),
    16: (1.74, 1.66, 1.58, 2.2, 2.14, 2.15, 1.96, 1.87, 1.82, -0.37, -0.26, 0.1, 1.87, 1.76, 1.64, 2.41, 2.35, 2.28, 0.36, 0.07, 1.23, -0.01, -0.1, -0.16),
}


class Rnd:
    """Roblox's Random (PCG32): the same seed gives the same places as in the game"""
    def __init__(self, seed):
        self.s = 0
        self.u32()
        self.s = (self.s + seed) & (2 ** 64 - 1)
        self.u32()

    def u32(self):
        o = self.s
        self.s = (o * 6364136223846793005 + 105) & (2 ** 64 - 1)
        x, r = (((o >> 18) ^ o) >> 27) & 0xffffffff, o >> 59
        return ((x >> r) | (x << (-r & 31))) & 0xffffffff

    def num(self, a, b):
        lo = self.u32()
        return a + (b - a) * (lo | self.u32() << 32) / 2 ** 64


def spans():
    import re
    src = open(os.path.join(ROOT, "src", "shared", "Config", "ZonesConfig.luau"), encoding="utf-8").read()
    return [(int(a), int(b)) for a, b in re.findall(r"StartS = (\d+), EndS = (\d+)", src)]


def at(s, ox=0.0, oy=0.0):
    return Vector((0, 12, -90)) + ALONG * s + Vector((ox, 0, 0)) + ABOVE * oy


def look_at(p, t, up=Vector((0, 1, 0))):
    z = (p - t).normalized()
    x = up.cross(z).normalized()
    m = Matrix((x, z.cross(x), z)).transposed().to_4x4()
    m.translation = p
    return m


TO_BLENDER = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
FROM_FILE = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))


def stands(z):
    """where section z's walls and floor pieces stand: buildWalls and buildFloor of Corridor.luau, number for number"""
    out, r, (st, en) = [], Rnd(7600 + z), spans()[z - 1]
    s0, tall = max(st, 120), WALL_TALL[z - 1]
    n = max(2, math.ceil((en - s0) / 245))
    for i in range(1, n + 1):
        s = s0 + (en - s0) * (i - 0.5) / n
        for sign in (-1, 1):
            k = r.num(1.38, 1.8)
            off, dy, turn = 250 + r.num(-15, 25) + (k - 1) * 40, r.num(-30, 25), r.num(-0.1, 0.1)
            if "L R"[sign + 1] == MEGA_SIDE[z - 1] and abs(s - s0 - (en - s0) * 0.55) < 245 * 0.55:
                continue
            axis, pos = at(s), at(s, sign * off) + Vector((0, dy, 0))
            to = Vector((axis.x - pos.x, 0, axis.z - pos.z)).normalized()
            out.append(look_at(pos, pos + to) @ Matrix.Rotation(turn, 4, "Y") @ Matrix.Diagonal((k, k * tall, k, 1)))
    r, n = Rnd(7700 + z), max(1, math.ceil((en - s0) / 470))
    for i in range(1, n + 1):
        ox = r.num(-12, 12)
        pos = at(s0 + (en - s0) * (i - 0.5) / n, ox, -(240 + r.num(0, 25)))
        out.append(look_at(pos, pos + ABOVE, -ALONG) @ Matrix.Rotation(0 if i % 2 else math.pi, 4, "Z") @ Matrix.Diagonal((1.8, 1.8, 1.8, 1)))
    return [TO_BLENDER @ m @ FROM_FILE for m in out]


def in_game(look, rgb, nor):
    """a face's own colour (0..1) and normal -> its colour on the game's screen"""
    import numpy as np
    look = np.array(look)
    light = np.exp(look[:18].reshape(6, 3))
    axis = np.abs(nor).argmax(1)
    way = axis * 2 + (nor[np.arange(len(nor)), axis] > 0)
    x = np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055) ** 2.4) * light[way] + look[21:24]
    x = np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055)
    x = (x - .5) * look[18] + .5 + look[19]
    m = (x @ np.array((.299, .587, .114)))[:, None]
    return np.clip(m + (x - m) * look[20], 0, 1)


def neon(c):
    """a Neon part's colour on the game's screen: three times as bright, cut off at white, then more saturated"""
    import numpy as np
    x = np.clip(np.minimum(3 * (np.array(c) / 255) ** 2.2, 1) ** (1 / 2.2), 0, 1)
    m = x @ np.array((.299, .587, .114))
    return np.clip(m + (x - m) * 2, 0, 1)


def pixels(im):
    import numpy as np
    a = np.empty(im.size[0] * im.size[1] * 4, np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(im.size[1], im.size[0], 4)


def corridor(name, glow):
    """<Name>_corridor.png: the two views tools/coverage_probe.py takes of the section in the game (30% above, 72% below, the
    next section behind), walls and floor only, over the game's own sky (sections 13 to 16: over the painted one). Prints what
    tools/map_check.py views measures."""
    import numpy as np
    zone, W, H, B = REG[name]["section"], 1280, 720, 16
    look = LOOK[zone]
    order = {v["section"]: k for k, v in REG.items()}
    st, en = spans()[zone - 1]
    shots, seen = [], []
    for tag, part in (("a", 0.3), ("b", 0.72)):
        sc = new_scene()
        sc.view_settings.view_transform, sc.eevee.taa_render_samples, sc.render.filter_size = "Raw", 1, 0
        sc.render.image_settings.file_format, sc.render.image_settings.color_depth = "OPEN_EXR", "32"
        mats = {}
        for kind in ("col", "nor"):
            m = mats[kind] = bpy.data.materials.new(kind)
            m.use_nodes = m.use_backface_culling = True
            t = m.node_tree
            t.nodes.clear()
            e, o = t.nodes.new("ShaderNodeEmission"), t.nodes.new("ShaderNodeOutputMaterial")
            t.links.new(e.outputs[0], o.inputs[0])
            if kind == "col":
                t.links.new(t.nodes.new("ShaderNodeVertexColor").outputs[0], e.inputs[0])
            else:  # a negative colour is cut off: normals travel as n / 2 + 1 / 2
                h = t.nodes.new("ShaderNodeVectorMath")
                h.operation, h.inputs[1].default_value, h.inputs[2].default_value = "MULTIPLY_ADD", (.5,) * 3, (.5,) * 3
                t.links.new(t.nodes.new("ShaderNodeNewGeometry").outputs["Normal"], h.inputs[0])
                t.links.new(h.outputs[0], e.inputs[0])
        shine = {}
        for q in ((zone, zone + 1) if zone < 16 else (zone,)):
            wn = name if q == zone else order[q]
            m = shine[q] = bpy.data.materials.new("shine%d" % q)
            m.use_nodes = m.use_backface_culling = True
            t = m.node_tree
            t.nodes.clear()
            e, o = t.nodes.new("ShaderNodeEmission"), t.nodes.new("ShaderNodeOutputMaterial")
            e.inputs[0].default_value = (*[10 + v for v in neon(REG[wn]["glow"])], 1)  # 10 and more = glows
            t.links.new(e.outputs[0], o.inputs[0])
            obs = _load(wn)
            bpy.context.view_layer.update()
            for o in obs:
                me = o.data
                me.transform(o.matrix_world)
                me.materials.clear()
                me.materials.append(m if o.name.split(".")[0].endswith("Glow") else mats["col"])
                for M in stands(q):
                    c = bpy.data.objects.new("w", me)
                    sc.collection.objects.link(c)
                    c.matrix_world = M
            for o in obs:
                bpy.data.objects.remove(o)
        s = round(max(st, 120) + (en - max(st, 120)) * part)
        cd = bpy.data.cameras.new("cam")
        cd.sensor_fit, cd.angle, cd.clip_start, cd.clip_end = "VERTICAL", math.radians(86), 1, 8000
        cam = sc.camera = bpy.data.objects.new("cam", cd)
        sc.collection.objects.link(cam)
        cam.matrix_world = TO_BLENDER @ look_at(at(s - 21, 0, 6.25), at(s + 30))
        sc.render.resolution_x, sc.render.resolution_y = 2 * W, 2 * H
        got = {}
        for kind in ("col", "nor"):
            for me in bpy.data.meshes:
                if me.materials and me.materials[0] in (mats["col"], mats["nor"]):
                    me.materials[0] = mats[kind]
            sc.render.filepath = os.path.join(QA, name + ".tmp.exr")
            bpy.ops.render.render(write_still=True)
            im = bpy.data.images.load(sc.render.filepath)
            got[kind] = pixels(im)
            bpy.data.images.remove(im)
            os.remove(sc.render.filepath)
        c, n, there = got["col"][..., :3], got["nor"][..., :3] * 2 - 1, got["col"][..., 3] > .5
        out = np.zeros((2 * H, 2 * W, 3))
        path = os.path.join(ROOT, "qa", "day4_coverage", "map_before_pc_16x9", "z%d_%s_sky.png" % (zone, tag))
        if zone > 12:
            path = os.path.join(ROOT, "qa", "day4_sky", REG[name]["zone"].replace(" ", "") + "_view_pc.png")
        if os.path.exists(path):
            im = bpy.data.images.load(path)
            im.colorspace_settings.name = "Non-Color"
            sky = pixels(im)[..., :3]
            out[:] = sky[(np.arange(2 * H) * sky.shape[0] // (2 * H))[:, None], np.arange(2 * W) * sky.shape[1] // (2 * W)]
        lit = there & (c[..., 0] >= 9.5)
        out[lit] = c[lit] - 10
        rock = there & ~lit
        out[rock] = in_game(look, np.clip(c[rock], 0, 1), n[rock])
        half = lambda q: q.reshape(H, 2, W, 2, -1).mean((1, 3))  # noqa: E731
        pic, own = half(out), half(there.astype(float))[..., 0]
        sq = lambda q: q.reshape(H // B, B, W // B, B, -1).swapaxes(1, 2).reshape(H // B, W // B, -1)  # noqa: E731
        light, on = sq(255 * (pic @ np.array((.299, .587, .114)))), sq(own).mean(-1) > .5
        seen.append([100 * v for v in (own.mean(), (on & (light.std(-1) < 1.5)).mean(), (on & (light.mean(-1) < 14)).mean(), lit.mean())])
        shots.append(pic)
    o = bpy.data.images.new("out", W, 2 * H, alpha=False)
    o.pixels.foreach_set(np.concatenate([np.concatenate(shots[::-1]), np.ones((2 * H, W, 1))], 2).astype(np.float32).ravel())
    o.filepath_raw = os.path.join(QA, name + "_corridor.png")
    o.file_format = "PNG"
    o.save()
    cover, flat, black, shining = [sum(v) / 2 for v in zip(*seen)]
    print("CORRIDOR %s cover %.0f%% flat %.0f%% black %.0f%% glow %.1f%%" % (name, cover, flat, black, shining))
    return cover / 100


def stitch():
    import numpy as np
    rows = []
    for n in REG:
        path = os.path.join(QA, n + "_views.png")
        if not os.path.exists(path):
            continue
        im = bpy.data.images.load(path)
        w, h = im.size
        a = np.empty(w * h * 4, np.float32)
        im.pixels.foreach_get(a)
        rows.append(a.reshape(h, w, 4))
        bpy.data.images.remove(im)
    if not rows:
        return
    W = min(r.shape[1] for r in rows)
    out = np.concatenate([r[:, :W] for r in reversed(rows)], 0)  # Blender rows run bottom to top
    o = bpy.data.images.new("sheet", W, out.shape[0], alpha=False)
    o.pixels.foreach_set(out.ravel())
    o.filepath_raw = os.path.join(QA, "sheet.jpg")
    o.file_format = "JPEG"
    o.save()


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    unknown = [a for a in args if a not in REG and a != "views"]
    if unknown:
        raise SystemExit("unknown wall(s) %s; known: %s" % (unknown, list(REG)))
    names = [a for a in args if a in REG] or list(REG)
    os.makedirs(OUT, exist_ok=True)
    for n in names:
        build(n)
    results = {n: check(n) for n in names}
    covers = {}
    if "views" in args:
        for n in names:
            views(n, REG[n]["glow"])
            covers[n] = round(corridor(n, REG[n]["glow"]), 3)
        stitch()
        jp = os.path.join(OUT, "section_walls.json")
        data = json.load(open(jp, encoding="utf-8"))
        for n, c in covers.items():
            data[n]["corridor_cover"] = c
        with open(jp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=1)
    print("SUMMARY", {n: "PASS" if ok else "FAIL" for n, ok in results.items()}, covers)
    if not all(results.values()):
        raise SystemExit(1)
