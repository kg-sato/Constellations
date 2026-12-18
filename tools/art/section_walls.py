"""section_walls (Day 4): big stepped stud-voxel backdrop walls, one per section (1-6, then 7-9, then 10-12, then 13-16), to line both sides of
the flight corridor (DAY4_ISSUES section 5: scenery should fill about 90% of the screen). Headless Blender 4.3 only.

  "<blender.exe>" -b --factory-startup -P tools/art/section_walls.py -- [Name ...] [views]

No names = all of them. Writes assets/models/SectionWalls/<Name>.glb + .blend, merges section_walls.json and script-checks
every GLB it wrote (object names, <= 2 objects, main + glow <= 6,000 tris, bbox centre at the origin, outward normals).
"views" also renders qa/day4_walls/<Name>_views.png (front, 3/4, side, top), <Name>_corridor.png (copies lining both
sides of a 300-stud corridor, seen from the flight line, 85 degree horizontal FOV, 16:9, with the frame coverage) and
stitches qa/day4_walls/sheet.jpg.

Wall frame (before the pivot move): X -130..130 (length), Z 0..300 (height), back plane Y = 0, the detailed FRONT
toward Blender -Y (up to 80 deep). Back-plane faces (+Y at Y = 0) and bottom faces (-Z at Z = 0) are left out: never
seen. Build and contract follow tools/art/sky_props.py: voxlib grids (big 10-stud cells for the rock / cloud mass, 5-stud
cells for detail) plus a few convex solids (beams, crystals, sparkles) as raw faces; every face takes a tone of its
key's ramp by its direction (lit top, base front darkened with recess depth for parallax, cooler sides, lo underside).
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
from mathutils import Vector  # noqa: E402
import artlib as A  # noqa: E402
import voxlib as X  # noqa: E402
import vox_models as VM  # noqa: E402
from sky_props import P as SkyP, lava_cracks, sphere  # noqa: E402  (sections 7-9: lava cracks, crumb pruning)

OUT = os.path.join(ROOT, "assets", "models", "SectionWalls")
QA = os.path.join(ROOT, "qa", "day4_walls")
MAX_TRIS = 6000
REG = {}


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

    def faces(self):
        """greedy-meshed faces of every grid + the raw solids -> (main, glow, bad-normal count). Exact duplicate faces
        across grids are dropped together; back-plane (+Y at y = 0) and bottom (-Z at z = 0) main faces are left out."""
        out, bad = {}, 0
        for v in self.grids:
            for c in [c for c in v.cells if c[1] >= 0 or c[2] < 0 or abs((c[0] + 0.5) * v.s) > 131]:
                del v.cells[c]  # nothing behind the back plane, under the floor or past the ends
            keys = sorted(set(v.cells.values()))
            assert len(keys) < 85
            ids = {k: (3 * (i + 1), 0, 0) for i, k in enumerate(keys)}
            back = {_enc(c): k for k, c in ids.items()}
            v.pal = {k: [c] for k, c in ids.items()}
            v.nrm = {}
            bm, fcols = v.build(ao=0.0)
            bm.normal_update()
            s = v.s
            for f, c in zip(bm.faces, fcols):
                k = back[c]
                n = f.normal.copy()
                ctr = f.calc_center_median()
                o, i = ctr + n * (s / 2), ctr - n * (s / 2)
                if tuple(math.floor(a / s) for a in o) in v.cells or tuple(math.floor(a / s) for a in i) not in v.cells:
                    bad += 1
                co = tuple((round(p.co.x, 4), round(p.co.y, 4), round(p.co.z, 4)) for p in f.verts)
                sig = frozenset(co)
                if sig in out:
                    out[sig] = None
                    continue
                out[sig] = (co, k, n)
            bm.free()
        for co, k in self.extra:
            assert all(p[1] <= 1e-3 and p[2] >= -1e-3 for p in co), "solid behind the back plane / under the floor"
            out[("x", len(out))] = (co, k, newell([Vector(p) for p in co]))
        main, glow = [], []
        for e in out.values():
            if e is None:
                continue
            co, k, n = e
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
    out = []
    for a, b in zip(pts, pts[1:]):
        out += beam(a, b, w, t)
    return out


def bolt_path(x, z0, z1, n, amp, seed):
    pts = []
    for i in range(n + 1):
        z = z0 + (z1 - z0) * i / n
        pts.append((x + (amp if i % 2 else -amp) * (0.5 + hsh(seed, i)), z))
    return pts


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

@wall(3, "Thunder Spire", (60, 230, 255))
def StormWall():
    """jagged stepped basalt spires (two-tone columnar facets, cyan moss tops) rising out of a dark slate storm cloud
    mass of layered shelves; glowing cyan lightning veins over clouds and spires, a few bright yellow bolts"""
    w = Wall({"Storm": (92, 102, 146), "StormD": (66, 74, 114), "StormL": (126, 138, 182), "StormV": (104, 92, 156),
              "Basalt": (62, 68, 88), "BasaltL": (88, 96, 120), "Moss": (64, 214, 214), "Bolt": (255, 226, 84)})
    g = w.grid(10.0)
    spires = ((-110, 22, 250, 70, 4), (-62, 28, 280, 80, -4), (-12, 20, 210, 66, 4), (36, 30, 268, 80, 5),
              (88, 22, 256, 72, -4), (122, 14, 190, 60, 0))
    for n, (x, half, h, dep, lean) in enumerate(spires):
        z, hw, cx, dd = 0.0, half, float(x), dep
        while z < h and hw >= 5:
            tier = 34 + 20 * hsh(n, int(z))
            z1 = min(h, z + tier)
            box(g, "Basalt", (cx - hw, -dd, z), (cx + hw, 0, z1))
            z, cx = z1, cx + lean * (0.6 + hsh(n, int(z)))
            hw -= 2 + 4 * hsh(n, int(z), 3)
            dd = max(30.0, dd - 6)
        box(g, "Basalt", (cx - 5, -dd + 10, z), (cx + 5, -10, z + 20))  # needle tip
    g.paint("BasaltL", lambda x, y, z: math.floor(x / 10) % 2 == 0, only=["Basalt"])
    for c in tops(g):
        g.cells[c] = "Moss"
    # storm clouds: a low heavy mass + layered flat shelves wrapping the spires (only where empty)
    m = 0
    for n, x in enumerate(range(-125, 131, 34)):
        puff(g, "StormD", (x, -26, 24), (32, 40, 36), keep=True)
    for zc, rz, key, pts in ((72, 26, "Storm", (-96, -30, 30, 104)), (126, 22, "StormV", (-120, -56, 4, 70)),
                             (172, 18, "StormL", (-88, -30, 56, 112))):
        for x in pts:
            m += 1
            rx = 26 + 14 * hsh(m, 1)
            puff(g, key, (x + (hsh(m, 2) - 0.5) * 20, -24, zc + (hsh(m, 3) - 0.5) * 14), (rx, 38, rz), keep=True)
            puff(g, key, (x + rx * 0.5, -22, zc + rz * 0.7), (rx * 0.55, 30, rz * 0.7), keep=True)  # a puff on top
    # lightning veins (glow) crawling down cloud fronts and spire faces; a few yellow bolts in the gaps
    for n, (x, z0, z1) in enumerate(((-90, 70, 200), (-36, 40, 170), (10, 90, 230), (64, 50, 190), (108, 60, 160),
                                      (-62, 190, 290), (36, 180, 270))):
        pts = [(x2, front_y(g, x2, z, -30) - 2.5, z) for x2, z in bolt_path(x, z1, z0, 5, 7, n)]
        w.add("Glow", zig(pts, 3.0, 2.0))
        mid = pts[2]
        w.add("Glow", zig([mid, (mid[0] + 18, mid[1] - 2, mid[2] - 22), (mid[0] + 24, mid[1] - 4, mid[2] - 40)], 2.0))
    for n, (x, z0, z1) in enumerate(((-37, 150, 270), (62, 140, 262), (110, 170, 280))):
        pts = [(x2, -60, z) for x2, z in bolt_path(x, z1, z0, 4, 8, 40 + n)]
        w.add("Bolt", zig(pts, 5.0, 3.0))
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

@wall(5, "Lunar Crater", (140, 220, 255))
def CraterRim():
    """pale silver-blue moon-rock cliff stepping back in terraces, a skyline of crater-rim bowls with raised lips, round
    crater pits (dark floor, bright raised ring) over the face, a window through the upper rim; ice crystals glow"""
    w = Wall({"Moon": (176, 186, 216), "MoonL": (226, 232, 248), "MoonD": (118, 128, 176), "MoonDD": (80, 88, 140),
              "Crust": (146, 156, 198), "Dust": (200, 206, 232)})
    g = w.grid(10.0)
    bowls = ((-70, 46), (48, 52))
    craters = ((-100, 70, 26), (-30, 150, 34), (40, 70, 22), (95, 170, 28), (-80, 210, 20), (10, 40, 16), (70, 120, 16))

    def top(x):
        t = 238 + 30 * n1(x, 31, 40)
        for bx, bw in bowls:
            dx = abs(x - bx) / bw
            if dx < 1:
                t -= 70 * math.sqrt(1 - dx * dx) - 26 * math.exp(-((dx - 0.9) / 0.12) ** 2)
        e = abs(x) - 104
        if e > 0:
            t -= 45 * math.ceil(e / 9)
        return t

    def crater(x, z):
        for cx, cz, r in craters:
            q = math.hypot(x - cx, z - cz) / r
            if q < 1.25:
                return q
        return None

    def depth(x, z):
        d = 72 - 13 * math.floor(z / 48) + 12 * (hsh(math.floor(x / 30), 4) - 0.5)
        q = crater(x, z)
        if q is not None:
            d += -24 if q < 0.8 else 12
        if (x / 16) ** 2 + ((z - 205) / 20) ** 2 < 1:
            return 0
        return max(10, min(d, 80))

    def key(x, y, z):
        q = crater(x, z)
        if q is not None:
            return "MoonDD" if q < 0.5 else "MoonD" if q < 0.8 else "MoonL"
        return ("Moon", "Crust", "Moon", "Dust")[int(z // 48) % 4]
    relief(g, top, depth, key)
    for c in tops(g):
        if g.cells[c] not in ("MoonD", "MoonDD"):
            g.cells[c] = "MoonL"
    # ice crystal clusters on terraces and rims, a few jutting out of crater pits
    sites = [(x, None) for x in (-104, -88, -40, -8, 16, 82, 100)]
    sites += [(cx, cz) for cx, cz, r in craters[:5]]
    for n, (x, z) in enumerate(sites):
        if z is None:
            zt, yc = column_top(g, x)
            base, up = (x, min(yc, -12), zt - 2), Vector((0, -0.2, 1))
        else:
            base, up = (x, front_y(g, x, z) + 2, z), Vector((0, -1, 0.35))
        for q in range(4 if z is None else 3):
            a = (q - 1.5) * 0.5 + (hsh(n, q) - 0.5) * 0.4
            dv = (up.normalized() + Vector((math.sin(a), -0.3 * hsh(n, q, 2), 0))).normalized()
            ln = (34 if z is None else 22) * (0.55 + 0.6 * hsh(n, q, 3))
            w.add("Glow", crystal(Vector(base) + Vector(((q - 1.5) * 4, 0, 0)), dv, 2.5 + 2.5 * hsh(n, q, 4), ln,
                                  roll=n))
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

@wall(7, "Mars Magma Core", (255, 120, 40))
def MagmaCliff():
    """REF-198/199 volcanic basalt cliff: 20-stud column groups of dark basalt and red rock stepping in and out under a
    skyline of four volcanic peaks (a glowing crater lake in the tallest), lava seams glowing between column groups and
    along their joints, two lava falls down gullies into a lava shelf at the foot, three cracked magma boulders bulging
    out of the face and obsidian / ember shards on the crests"""
    w = Wall({"Basalt": (64, 46, 56), "BasaltL": (92, 64, 70), "Rock": (124, 52, 44), "RockD": (92, 40, 42),
              "Ash": (82, 70, 80), "Obsid": (44, 32, 46), "Boulder": (132, 56, 46), "BoulderL": (160, 74, 54)})
    g = w.grid(5.0)
    peaks = ((-98, 290), (-30, 246), (40, 300), (104, 262))
    falls = (-60.0, 70.0)

    def top(x):
        x = q10(x)
        t = max(h - 1.7 * abs(x - px) for px, h in peaks) + 16 * (n1(x, 71, 23) - 0.5)
        if abs(x - 40) < 14:
            t -= 24  # crater notch in the tallest peak
        if any(abs(x - fx) < 10 for fx in falls):
            t -= 20  # fall notches
        return math.floor(max(t, 150) / 10) * 10

    def grp(x, z):
        m = math.floor((q10(x) + 130) / 20)
        return m, math.floor((q10(z) + 47 * hsh(m, 4)) / 60)

    def depth(x, z):
        m, t = grp(x, z)
        z = q10(z)
        if z < 30:
            return 80  # the lava shelf at the foot
        if any(abs(q10(x) - fx) < 10 for fx in falls):
            return 20  # gully
        d = 30 + 40 * hsh(m, 3) + 20 * (hsh(m, t, 5) - 0.5) + (10 if z > top(x) - 30 else 0)
        return max(10, min(80, round(d / 10) * 10))

    def key(x, y, z):
        return ("Basalt", "BasaltL", "Rock", "Basalt", "RockD")[int(hsh(*grp(x, z), 6) * 5)]
    relief(g, top, depth, key)
    for c in tops(g):
        x = (c[0] + 0.5) * 5
        g.cells[c] = "Glow" if abs(x - 40) < 14 and c[2] > 30 else "Ash"
    # lava seams: vertical between some column groups, along the joints of others
    f = fronts(g)
    for m in range(1, 13):
        if hsh(m, 9) < 0.6:
            i = math.floor((-130 + 20 * m) / 5)
            z0 = 35 + 70 * hsh(m, 10)
            for k in range(int(z0 // 5), int(min(z0 + 70 + 90 * hsh(m, 11), top(i * 5 + 2.5) - 25) // 5)):
                seam(g, f, i, k)
        for t in range(1, 5):
            zt = 60 * t - 47 * hsh(m, 4)
            if 35 < zt and hsh(m, t, 12) < 0.45:
                for i in range(math.floor((-130 + 20 * m) / 5), math.floor((-130 + 20 * m) / 5) + 4):
                    if zt < top(i * 5 + 2.5) - 25:
                        seam(g, f, i, math.floor(zt / 5))
    # lava falls: a stream over each notch lip, a glowing slab down the gully, pools on the shelf
    for fx in falls:
        T = top(fx)
        box(g, "Glow", (fx - 10, -20, T), (fx + 10, -5, T + 5))
        box(g, "Glow", (fx - 10, -30, 30), (fx + 10, -20, T + 5))
    for c in tops(g):
        x = (c[0] + 0.5) * 5
        if c[2] == 5 and any(abs(x - fx) < 30 for fx in falls):
            g.cells[c] = "Glow"
    # magma boulders bulging out of the face, cracked into glowing plates
    bould = ((-100, -48, 112, 26), (8, -43, 150, 30), (112, -52, 92, 22))  # y = -78 + 1.15 r: inside the 80 frame
    for n, (x, y, z, r) in enumerate(bould):
        puff(g, "Boulder" if n % 2 else "BoulderL", (x, y, z), (r, r * 1.15, r * 0.9))

    def near_boulder(q):
        x, y, z, r = min(bould, key=lambda b: math.dist(q, b[:3]) / b[3])
        return sphere((x, y, z), 24)(q)
    lava_cracks(g, 15, 3.2, seed=77, keys={"Boulder", "BoulderL"}, solid=BACK, proj=near_boulder)
    # obsidian / ember shards on the crests
    for n, x in enumerate((-104, -92, -36, -24, 34, 48, 98, 112)):
        zt, yc = column_top(g, x)
        for q in range(2):
            a = (q - 0.5) * 0.7 + (hsh(n, q) - 0.5) * 0.4
            w.add("Glow" if (n + q) % 3 == 0 else "Obsid",
                  crystal((x + (q - 0.5) * 6, min(yc, -12), zt - 3), (math.sin(a), -0.2, math.cos(a)),
                          3 + 2 * hsh(n, q, 2), 18 + 14 * hsh(n, q, 3), sides=5, roll=n))
    SkyP.prune(w)
    return w


# ------------------------------------------------------------------------------------------------ 8: Saturnian Ice Rings

@wall(8, "Saturnian Ice Rings", (120, 225, 255))
def GlacierRing():
    """REF-201/202 frozen glacier cliff: pale ice terraces in snow / frost / ice / deep-blue strata stepping back under a
    skyline of blocky seracs, a giant icy ring-highway band sweeping diagonally across the face (gold rails, a glowing
    cyan lane, icicles hanging off it), two frozen comets bursting out of the ice with glowing tails, glowing ice
    crystal clusters on the crests"""
    w = Wall({"Snow": (244, 250, 255), "Frost": (214, 238, 255), "IceL": (172, 222, 250), "Ice": (130, 194, 240),
              "IceD": (90, 146, 220), "Deep": (66, 100, 190), "Gold": (255, 204, 84)})
    g = w.grid(5.0)

    def top(x):
        x = q10(x)
        t = 226 + 40 * n1(x, 81, 45) + (36 if hsh(math.floor((x + 130) / 30), 82) > 0.55 else 0)
        e = abs(x) - 108
        if e > 0:
            t -= 40 * math.ceil(e / 10)
        return math.floor(t / 10) * 10

    def depth(x, z):
        x, z = q10(x), q10(z)
        d = 76 - 12 * math.floor(z / 50) + 16 * (hsh(math.floor((x + 130) / 30), 4) - 0.5)
        if z > top(x) - 40:
            d = min(d, 40)
        return max(10, min(80, round(d / 10) * 10))

    def key(x, y, z):
        return ("Ice", "IceL", "Ice", "IceD", "Frost", "Deep")[int((q10(z) + 12 * n1(q10(x), 83, 60)) // 36) % 6]
    relief(g, top, depth, key)
    for c in tops(g):
        g.cells[c] = "Snow"
    # the ring highway: a band of a circle round (-160, -60), radius 300, standing 10-20 proud of the ice
    R, cx, cz = 300.0, -160.0, -60.0
    bands = ((5, "Gold"), (11, "IceL"), (17, "Glow"), (23, "IceL"), (28, "Gold"))
    for i in range(-26, 26):
        for k in range(0, 60):
            x, z = (i + 0.5) * 5, (k + 0.5) * 5
            d = R - math.hypot(x - cx, z - cz)
            if 0 <= d < 28:
                kk = next(b for lim, b in bands if d < lim)
                for j in range(-16, -4):  # rails and lane on the front 10 studs, frosted ice behind (its top / underside)
                    g.cells[(i, j, k)] = kk if j < -14 else "Frost"
    for n, x in enumerate(range(-110, 121, 22)):  # icicles off the band's underside
        if x - cx >= R - 28:
            continue
        dz = cz + math.sqrt((R - 28) ** 2 - (x - cx) ** 2)  # the band's underside at x
        if dz < 24:
            continue
        ln = min(dz - 6, 16 + 16 * hsh(n, 91))
        w.add("Glow" if n % 3 == 0 else "IceL",
              crystal((x, -62 - 8 * hsh(n, 92), dz + 3), (0.1 * (hsh(n, 93) - 0.5), -0.15, -1), 3 + 2 * hsh(n, 94), ln, sides=5))
    # frozen comets bursting out of the ice, glowing tails streaming up and away
    for n, (hx, hz, r, tx, tz) in enumerate(((-62, 92, 17, -10, 160), (74, 196, 14, 118, 262))):
        hy, ty = max(front_y(g, hx, hz, -40) - 0.35 * r, r - 79), front_y(g, tx, tz, -30) - 3  # half sunk in the ice
        t = X.Vox(5.0, {})
        t.cap("Glow", (hx, hy, hz), (tx, ty, tz), r * 0.8, 3, flat=True)
        t.cap("Frost", (hx + 4, hy + 4, hz + 2), (tx + 10, ty + 2, tz - 16), r * 0.55, 2.5, flat=True)
        t.ell("IceL", (hx, hy, hz), (r, r, r), flat=True)
        t.paint("Frost", lambda x, y, z: hsh(math.floor(x / 5), math.floor(z / 5), 95) < 0.3, only=["IceL"])
        for c, kk in t.cells.items():
            g.cells[c] = kk
    # glowing ice crystal clusters on the crests
    for n, x in enumerate((-118, -86, -50, -18, 14, 48, 82, 114)):
        zt, yc = column_top(g, x)
        for q in range(3):
            a = (q - 1) * 0.5 + (hsh(n, q) - 0.5) * 0.3
            w.add("Glow", crystal((x + (q - 1) * 5, min(yc, -12), zt - 3), (math.sin(a), -0.25, math.cos(a)),
                                  2.6 + 2 * hsh(n, q, 4), (30 if q == 1 else 18) * (0.7 + 0.5 * hsh(n, q, 3)), roll=n))
    SkyP.prune(w)
    return w


# ------------------------------------------------------------------------------------------------ 9: Cyber Mothership

@wall(9, "Cyber Mothership", (90, 255, 150))
def MothershipHull():
    """REF-204/205 alien mothership hull: a dark violet stepped deck and four tiered towers (lavender plate caps, glowing
    window rows, violet domes, antenna masts), raised tech plates with green circuit traces along the base, two
    half-saucer decks bursting out of the hull with rim lights and tractor beams down to the deck, and neon beam-ring
    balconies (violet core) round three towers"""
    w = Wall({"Hull": (80, 78, 128), "HullD": (56, 54, 96), "Plate": (150, 154, 204), "PlateL": (190, 194, 234),
              "PlateD": (112, 114, 166), "Violet": (164, 96, 255), "Dome": (196, 160, 255)})
    g = w.grid(5.0)
    box(g, "HullD", (-130, -50, 0), (130, 0, 70))
    box(g, "Hull", (-130, -40, 70), (130, 0, 150))
    towers = ((-102, 16, 250, 40), (-40, 20, 292, 46), (32, 16, 236, 40), (98, 20, 272, 44))
    for x, hw, h, d in towers:
        box(g, "Hull", (x - hw, -d, 150), (x + hw, 0, h - 30))
        box(g, "PlateD", (x - hw + 5, -d + 5, h - 30), (x + hw - 5, 0, h - 10))
        box(g, "Plate", (x - hw + 10, -d + 10, h - 10), (x + hw - 10, 0, h))
        g.paint("Glow", lambda px, py, pz, x=x, hw=hw, d=d: py < -d + 5 and abs(px - x) < hw - 4 and
                (pz - 150) % 30 < 5 and pz < 0.8 * 300, only=["Hull"])
    for x, hw, h, d in towers[1::2]:
        puff(g, "Dome", (x, -d / 2, h), (hw - 8, d / 2 - 4, 14), keep=True)
    # tech plates along the base deck: raised panels, green circuit traces, a light row on the mid hull
    for x0 in range(-125, 115, 30):
        for z0, z1 in ((10, 35), (40, 65)):
            box(g, "Plate", (x0, -55, z0), (x0 + 25, -50, z1))
            zt = z0 + 10 + 5 * int(hsh(x0, z0) * 2)
            xt = x0 + 5 + 5 * int(hsh(x0, z0, 2) * 3)
            g.paint("Glow", lambda px, py, pz, x0=x0, zt=zt, xt=xt, z0=z0, z1=z1: py < -50 and
                    ((zt <= pz < zt + 5 and px < xt + 5) or (xt <= px < xt + 5 and zt <= pz < z1 - 5)), only=["Plate"])
    g.paint("Glow", lambda x, y, z: y < -35 and 110 <= z < 115 and math.floor(x / 10) % 3 != 0, only=["Hull"])
    g.paint("Violet", lambda x, y, z: y < -45 and 65 <= z < 70, only=["HullD"])
    # half-saucer decks with rim lights and tractor beams down to the deck below
    for cx, cz, rx, ry, rz, zb in ((-70, 118, 62, 70, 14, 70), (55, 205, 56, 64, 12, 150)):
        t = X.Vox(5.0, {})
        t.ell("Plate", (cx, 0, cz), (rx, ry, rz), flat=True)
        t.paint("PlateD", lambda x, y, z, cz=cz: z < cz)
        t.paint("Glow", lambda x, y, z, cx=cx, cz=cz, rx=rx, ry=ry: cz - 5 <= z < cz + 5 and
                ((x - cx) / rx) ** 2 + (y / ry) ** 2 > 0.72 and math.floor(x / 10) % 2 == 0)
        for n in range(int((cz - rz - zb) // 10) + 1):  # the beam: stepped glow discs widening downward
            r = 10 + 2.5 * n
            z1 = cz - rz + 2 - 10 * n
            t._fill("Glow", (cx - r, -45 - r, z1 - 10), (cx + r, -45 + r, z1),
                    lambda x, y, z, r=r, z1=z1: math.hypot(x - cx, y + 45) <= r and max(zb, z1 - 10) <= z < z1, None)
        for c, kk in t.cells.items():
            g.cells[c] = kk
    # neon beam-ring balconies round three towers (half rings hugging the tower outline, jutting from the hull)
    for (x, hw, h, d), z in zip(towers[:2] + towers[3:], (196, 214, 236)):
        e = (lambda px, py, x=x, hw=hw, d=d: math.hypot((px - x) / (hw + 4), py / (d + 4)))
        g._fill("Glow", (x - 2 * hw - 10, -2 * d - 10, z), (x + 2 * hw + 10, 0, z + 5),
                lambda px, py, pz, e=e: 1 <= e(px, py) <= 1.3, None)
        g.paint("Violet", lambda px, py, pz, x=x, z=z: z <= pz < z + 5 and math.floor(math.atan2(-py, px - x) / 0.3) % 2 == 0,
                only=["Glow"])  # dashed neon ring
    # antenna masts with glowing tips
    for n, (x, hw, h, d) in enumerate(towers):
        for dx in ((-6, 6) if n % 2 == 0 else (0,)):
            top = h + (14 if n % 2 else 0)
            w.add("PlateD", beam((x + dx, -16, top - 2), (x + dx, -16, top + 26 + 8 * hsh(n, dx)), 3))
            w.add("Glow", beam((x + dx, -16, top + 26 + 8 * hsh(n, dx)), (x + dx, -16, top + 32 + 8 * hsh(n, dx)), 5))
    return w


def setcells(v, t):
    """copy grid t's cells into v (same cell size) where v is still empty"""
    for c, k in t.cells.items():
        v.cells.setdefault(c, k)


# ------------------------------------------------------------------------------------------------ 10: Event Horizon

@wall(10, "Event Horizon", (255, 170, 70))
def AccretionWall():
    """REF-207 accretion disc seen edge-on: eight long level bands of dark rubble and violet dust stacked up the face
    (orbit lanes), each jutting out or stepping back by its own lumpy depth, amber Neon seams glowing between the bands,
    and three stretched teardrop boulders with amber cracks streaming along the skyline"""
    w = Wall({"Rubble": (44, 32, 68), "RubbleD": (30, 22, 50), "Dust": (78, 54, 116), "DustL": (104, 74, 150),
              "Violet": (118, 74, 196), "Rock": (74, 56, 92), "RockL": (100, 78, 116)})
    g = w.grid(5.0)
    cuts = (0, 30, 60, 90, 120, 160, 190, 220)  # band floors; a seam glows along each one above the first
    keys = ("RubbleD", "Dust", "Rubble", "DustL", "RubbleD", "Violet", "Rubble", "Dust")
    base = (70, 45, 62, 35, 58, 30, 48, 28)  # each band's mean depth in front of the back plane

    def band(z):
        return max(i for i, c in enumerate(cuts) if z >= c)

    def top(x):
        x = q10(x)
        t = 250 + 20 * (n1(x, 101, 50) - 0.5)
        e = abs(x) - 106
        if e > 0:
            t -= 40 * math.ceil(e / 10)
        return math.floor(t / 10) * 10

    def depth(x, z):
        b, i = band(z), math.floor(q10(x) / 10)
        d = base[b] + 24 * (n1(q10(x), 110 + b, 70) - 0.5)
        d += 10 if hsh(i, b, 111) < 0.3 else -10 if hsh(i, b, 112) > 0.85 else 0  # rubble lumps along the lane
        return max(10, min(80, round(d / 10) * 10))

    def key(x, y, z):
        return keys[band(z)]
    relief(g, top, depth, key)
    # amber seams: along each band floor, in whichever of the two rows meeting there stands further forward
    f = fronts(g)
    for c in cuts[1:]:
        ku, kl = c // 5, c // 5 - 1
        for i in range(-26, 26):
            if hsh(i, c, 113) < 0.12 or (i, ku) not in f or (i, kl) not in f:
                continue  # a few breaks, and none past the skyline
            seam(g, f, i, ku if f[(i, ku)] < f[(i, kl)] else kl)
    # stretched boulders on the skyline: a round head drawn out into a tail along the orbit (+x), cracked amber
    heads = []
    for n, (hx, tx, r) in enumerate(((-108, -56, 18), (-14, 52, 22), (74, 124, 15))):
        hz = top(hx) + 0.3 * r
        heads.append((hx, -40.0, hz))
        t = X.Vox(5.0, {})
        t.cap("Rock", (hx, -40, hz), (tx, -38, hz + 12), r, 4, flat=True)
        t.paint("RockL", lambda x, y, z: hsh(math.floor(x / 10), math.floor(z / 10), n, 114) < 0.35)
        for cc, kk in t.cells.items():
            g.cells[cc] = kk

    def near_head(q):
        return sphere(min(heads, key=lambda h: math.dist(q, h)), 24)(q)
    lava_cracks(g, 22, 2.4, seed=97, keys={"Rock", "RockL"}, solid=BACK, proj=near_head)
    SkyP.prune(w)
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

@wall(12, "Astral Pantheon", (226, 250, 255))
def PantheonColonnade():
    """REF-213/214 star temple: a dark teal glass back wall (lighter pane lines) under a stepped crest, a curved row of
    seven tall frosted-glass columns (rose-gold plinths and capitals, a white Neon core) on three star-chart floor steps,
    a rose-gold beam and cornice with star finials on top, and constellation line drawings glowing in the gaps"""
    w = Wall({"Teal": (16, 66, 86), "TealL": (30, 94, 112), "Step": (20, 78, 98), "StepL": (46, 118, 134),
              "Glass": (196, 236, 236), "Rose": (255, 170, 140), "RoseD": (214, 124, 108)})
    g = w.grid(5.0)

    def crest(x):
        t = 270 + 10 * sum(abs(x) < c for c in (100, 70, 40))
        e = abs(x) - 110
        return t - 40 * math.ceil(e / 10) if e > 0 else t

    def yc(x):  # the colonnade's line curves forward at the ends: a shallow exedra facing the corridor
        return (math.floor((-45 - 15 * (x / 130) ** 2) / 5) + 0.5) * 5
    for i in range(-26, 26):
        x = (i + 0.5) * 5
        for k in range(int(crest(x) // 5)):
            g.cells[(i, -2, k)] = g.cells[(i, -1, k)] = "Teal"
        for k in range(9):  # three star-chart steps, 15 tall, each 10 further forward
            for j in range(math.floor(max(-80, yc(x) - 10 * (3 - k // 3)) / 5), -2):
                g.cells[(i, j, k)] = "Step"
    g.paint("TealL", lambda x, y, z: y > -10 and (math.floor(x / 5) % 8 == 0 or math.floor(z / 5) % 10 == 9), only=["Teal"])
    for c in tops(g):  # the chart: meridian lines and star dots on the step treads, a few stars on the risers
        if g.cells[c] == "Step":
            g.cells[c] = "Glow" if hsh(*c, 131) < 0.07 else "StepL" if c[0] % 6 == 0 else "Step"
    f = fronts(g)
    for (i, k), j in f.items():
        if k < 9 and hsh(i, k, 132) < 0.04 and g.cells[(i, j, k)] == "Step":
            g.cells[(i, j, k)] = "Glow"
    cols = [-122.5 + 40 * n for n in range(7)]
    for xn in cols:
        y0 = yc(xn)
        octa(g, "RoseD", (xn, y0), 10, 45, 55, k=0.6)
        octa(g, "Glass", (xn, y0), 7.5, 55, 220, k=0.8)
        octa(g, "Rose", (xn, y0), 10, 220, 235, k=0.6)
        g.front_paint("Glow", lambda x, z, xn=xn: abs(x - xn) < 2.5 and 70 < z < 205)
    for i in range(-26, 26):  # the beam on the capitals, along the curve, and a cornice a cell proud of it
        j0 = math.floor(yc((i + 0.5) * 5) / 5)
        for k in range(47, 51):
            for j in range(j0 - 2, j0 + 3):
                g.cells[(i, j, k)] = "RoseD" if k == 47 else "Rose"
        for j in range(j0 - 3, j0 + 3):
            g.cells[(i, j, 51)] = "Rose"
    for xn in cols:  # star finials over the columns
        y0 = yc(xn)
        box(g, "Rose", (xn - 2.5, y0 - 2.5, 260), (xn + 2.5, y0 + 2.5, 270))
        w.add("Glow", sparkle((xn, y0, 281), 9))
    # constellations in the gaps, in front of the back wall: Ram, Bull, Crab, Scorpion, Fish, Sea-goat
    figures = (((-6, 200), (4, 188), (8, 168), (2, 150), (-8, 134)),
               ((-8, 206), (0, 186), (6, 170), (-2, 150), (8, 130), (-6, 110)),
               ((0, 184), (-8, 164), (0, 144), (8, 164), (0, 184), (0, 204)),
               ((-6, 212), (0, 192), (4, 172), (2, 152), (-2, 132), (4, 112), (9, 104)),
               ((-8, 200), (2, 178), (8, 152), (0, 128), (-8, 106)),
               ((6, 206), (-4, 186), (-8, 160), (2, 140), (8, 120)))
    for xn, pts in zip(cols, figures):
        p3 = [(xn + 20 + dx, -16, z) for dx, z in pts]
        w.add("Glow", zig(p3, 1.6, 1.0))
        for n, p in enumerate(p3):
            if n == 0 or p3[n] not in p3[:n]:
                w.add("Glow", sparkle(p, 6 if n % 3 == 0 else 4))
    return w


# ------------------------------------------------------------------------------------------------ 13: Chrono Sanctum

@wall(13, "Chrono Sanctum", (255, 224, 150))
def DuneCanyon():
    """REF-208 canyon of time at dusk: a sandstone wall in eleven warm level bands (layers of time, each jutting out or
    stepping back by its own lumpy depth; the dark bands keep the pale wall readable) under a sandy mesa rim with two
    capped hoodoos; a giant ammonite with its spiral groove in the face and a buried beast on the rim (rib arches, spine,
    horned skull); two brass gears half sunk in the rock (one face-on, one edge-on sticking out at the corridor;
    verdigris patches, turquoise hub jewels); two sand-falls glowing down dark gullies onto sand fans; one clock face
    carved high up (dark surround, copper bezel, turquoise hour marks, blued-steel hands at ten past ten), drawn 1/1.4
    as tall so WALL_TALL 1.4 stretches it round"""
    w = Wall({"Cream": (240, 214, 164), "Sand": (226, 186, 120), "Ochre": (212, 150, 84), "Rust": (190, 112, 70),
              "Brown": (146, 86, 62), "Plum": (112, 70, 76), "Bone": (244, 232, 206), "BoneD": (188, 160, 122),
              "Brass": (222, 170, 76), "Copper": (190, 120, 60), "Verd": (64, 224, 200), "Face": (244, 230, 196),
              "Steel": (52, 62, 92)})
    g = w.grid(5.0)
    bands = ((0, "Rust", 72), (30, "Brown", 58), (45, "Sand", 66), (85, "Plum", 46), (100, "Cream", 58),
             (140, "Rust", 44), (155, "Ochre", 52), (195, "Brown", 34), (210, "Sand", 44), (250, "Rust", 30),
             (262, "Cream", 36))  # (floor z, key, mean depth)
    falls = (-25.0, 100.0)  # sand-fall gullies, 20 wide
    cx, cz, R, SQ = -70.0, 227.5, 27.0, 1 / 1.4  # the clock
    ax, az, AR = 52.5, 107.5, 32.0  # the ammonite
    rim = (-15, 92)  # the flat stretch of rim the beast lies on

    def band(z):
        return max(i for i, b in enumerate(bands) if z >= b[0])

    def gully(x, z):
        return z >= 30 and any(abs(x - fx) < 10 for fx in falls)

    def clock(x, z):
        return ((x - cx) / R) ** 2 + ((z - cz) / (R * SQ)) ** 2

    def shell(x, z):
        """distance from the ammonite's centre and whether (x, z) lies on its spiral groove (r = 3.5 * 2.4 ** turns)"""
        r = math.hypot(x - ax, z - az)
        t = math.atan2(z - az, x - ax) % math.tau / math.tau
        return r, r < 4 or any(abs(r - 3.5 * 2.4 ** (n + t)) < 3.2 for n in range(4))

    def top(x):
        if rim[0] <= x <= rim[1]:
            return 270
        t = math.floor((266 + 12 * (n1(q10(x), 131, 40) - 0.5)) / 10) * 10 - (15 if gully(x, 99) else 0)
        e = abs(x) - 106
        return t - 40 * math.ceil(e / 10) if e > 0 else t

    def depth(x, z):
        if gully(x, z):
            return 20
        e = clock(x, z)
        if e <= 1.45:
            return 40 if e <= 0.64 else 55 if e <= 1 else 46  # face, bezel, dark surround
        r, groove = shell(x, z)
        if r <= AR + 5:
            return 50 if r > AR else 60 + 10 * (1 - (r / AR) ** 2) - (5 if groove else 0)  # domed; groove a cell deep
        if z >= 250 and rim[0] <= x <= rim[1]:
            return 50
        b = band(z)
        return max(15, min(75, bands[b][2] + 24 * (n1(q10(x), 132 + b, 60) - 0.5)))

    def key(x, y, z):
        if gully(x, z):
            return "Plum"
        e = clock(x, z)
        if e <= 1.45:
            return "Face" if e <= 0.64 else "Copper" if e <= 1 else "Brown"
        r, groove = shell(x, z)
        if r <= AR + 5:
            return "Plum" if r > AR else "BoneD" if groove else "Bone"
        return bands[band(z)][1]
    relief(g, top, depth, key)
    for c in tops(g):
        if (c[2] >= 50 or c[2] == 5) and g.cells[c] != "Plum":
            g.cells[c] = "Sand"  # sand on the mesa rim and the foot ledge
    # sand-falls: a glowing strip a cell proud of each dark gully, a glowing lip at the rim notch, a sand fan at the foot
    for fx in falls:
        T = top(fx + 2.5)
        box(g, "Glow", (fx - 5, -25, 30), (fx + 5, -20, T))
        g.paint("Glow", lambda x, y, z, fx=fx, T=T: abs(x - fx) < 5 and z > T - 5 and y < -5, only=["Plum"])
        puff(g, "Sand", (fx, -42, 30), (17, 24, 12), keep=True)

    def gear(cu, cw, R, teeth, cells, n, skip=lambda i, k: False):
        """solid gear in its own plane (u, w) round (cu, cw): square teeth 6 deep on a brass rim, a copper disc with a dark
        groove ring and verdigris patches, a brass hub round a turquoise jewel (cut holes break up at 5-stud cells);
        cells(i, k) -> the grid cells of plane cell (i, k)"""
        for i in range(math.floor((cu - R) / 5), math.ceil((cu + R) / 5)):
            for k in range(math.floor((cw - R) / 5), math.ceil((cw + R) / 5)):
                u, v = (i + 0.5) * 5 - cu, (k + 0.5) * 5 - cw
                r, a = math.hypot(u, v), math.atan2(v, u) % math.tau
                if r > R or (r > R - 6 and a * teeth / math.tau % 1 > 0.5) or skip(i, k):
                    continue
                kk = ("Verd" if r < 5 else "Brass" if r < 10 or r > R - 11 else "Brown" if abs(r - 0.55 * R) < 3 else
                      "Verd" if hsh(math.floor(u / 10), math.floor(v / 10), n, 133) < 0.15 else "Copper")
                for c in cells(i, k):
                    g.cells[c] = kk
    gear(-75, 42.5, 36, 14, lambda i, k: [(i, -15, k), (i, -14, k)], 1, lambda i, k: k < 6)  # face-on, sunk in the foot ledge
    gear(-42.5, 167.5, 36, 12, lambda j, k: [(0, j, k), (1, j, k)], 2)  # edge-on in (y, z): sticks out at the corridor
    # the clock: turquoise hour marks and blued-steel hands a little in front of the carved face, a copper centre pin
    fy = -40.0

    def cp(a, r, y):
        return (cx + r * math.sin(a), y, cz + r * math.cos(a) * SQ)
    for m in range(12):
        a = math.tau * m / 12
        w.add("Verd", beam(cp(a, 15, fy - 1.2), cp(a, 21, fy - 1.2), 4.5 if m % 3 == 0 else 2.8, 2))
    w.add("Steel", beam(cp(0, 0, fy - 1.5), cp(-math.tau / 6, 12, fy - 1.5), 4, 2))  # hour hand at ten
    w.add("Steel", beam(cp(0, 0, fy - 3.5), cp(math.tau / 6, 18, fy - 3.5), 3, 2))  # minute hand at two
    w.add("Copper", beam((cx, fy - 0.5, cz), (cx, fy - 5.5, cz), 5))
    # two capped hoodoos on the rim
    for hx, ht in ((-97.5, 300), (-47.5, 292)):
        T = column_top(g, hx)[0]
        box(g, "Ochre", (hx - 5, -30, T), (hx + 5, -15, ht - 10))
        box(g, "Brown", (hx - 10, -35, ht - 10), (hx + 10, -10, ht))
    # the buried beast: rib arches across the rim, a spine of vertebrae along their crowns, a horned skull at the head
    za_prev = None
    for n, xr in enumerate((17.5, 32.5, 47.5, 62.5, 77.5)):
        rz = 30 - 3 * abs(n - 1.5)
        i = math.floor(xr / 5)
        for j in range(-10, 0):
            for k in range(54, 54 + int(rz // 5) + 2):
                y, z = (j + 0.5) * 5, (k + 0.5) * 5
                if abs(math.hypot((y + 27.5) / 17.5, (z - 270) / rz) - 1) * 17.5 < 3:
                    g.cells[(i, j, k)] = "Bone"
        za = math.floor((270 + rz) / 5) * 5 + 2.5
        box(g, "Bone", (xr - 5, -32.5, za - 2.5), (xr + 5, -22.5, za + 2.5))
        if za_prev is not None:
            box(g, "BoneD", (xr - 10, -27.5, min(za, za_prev)), (xr - 5, -27.5, min(za, za_prev)))
        za_prev = za
    box(g, "Bone", (-2.5, -42.5, 270), (12.5, -17.5, 285))  # cranium
    box(g, "Bone", (-12.5, -37.5, 270), (-2.5, -22.5, 280))  # snout
    g.cells[(1, -9, 55)] = "Plum"  # eye socket
    w.add("Bone", crystal((5, -35, 284), (-0.45, -0.3, 1), 3.5, 24, sides=5))
    w.add("Bone", crystal((5, -22, 284), (-0.45, 0.2, 1), 3.5, 20, sides=5))
    SkyP.prune(w)
    return w


# ------------------------------------------------------------------------------------------------ 14: World Tree

@wall(14, "World Tree", (214, 245, 120))
def TrunkWall():
    """the World Tree's trunk: tall ridged bark plates between deep 5-stud furrows, each split into staggered segments
    by dark cracks with moss on every step and on the crest; glowing gold-green sap veins wandering up the plate fronts;
    staircases of cream shelf fungus with orange-brown rims; two moss ledges trailing hanging roots and leafy vines;
    two knot-holes with raised burl lips and lantern light glowing inside"""
    w = Wall({"Bark": (120, 80, 50), "BarkD": (78, 50, 38), "BarkL": (150, 102, 66), "BarkG": (108, 90, 74),
              "Moss": (70, 150, 80), "MossL": (112, 186, 86), "Fungus": (236, 208, 150), "FungusR": (204, 124, 62),
              "Root": (92, 62, 44), "Vine": (56, 128, 66), "Leaf": (98, 184, 82), "Knot": (56, 36, 28)})
    g = w.grid(5.0)
    plates, x0, n = [], -130.0, 0
    while x0 < 130:  # (x0, x1, id, depth, top, segment floors): tall plates between 5-stud furrows
        x1 = min(130.0, x0 + (10, 15, 20, 15, 20)[int(hsh(n, 141) * 5)])
        cuts = [0.0]
        while cuts[-1] < 300:
            cuts.append(cuts[-1] + 35 + 10 * int(hsh(n, len(cuts), 142) * 5))
        plates.append((x0, x1, n, 40 + 5 * int(hsh(n, 143) * 6), 250 + 10 * int(hsh(n, 144) * 4), cuts))
        x0, n = x1 + 5, n + 1
    knots = ((-62.5, 157.5, 12.0, 16.0), (77.5, 232.5, 11.0, 15.0))

    def plate(x):
        return next((p for p in plates if p[0] <= x < p[1]), None)

    def knot(x, z):
        return min(((x - kx) / rx) ** 2 + ((z - kz) / rz) ** 2 for kx, kz, rx, rz in knots)

    def seg(p, z):
        s = max(i for i, c in enumerate(p[5]) if z >= c)
        return s, s > 0 and z < p[5][s] + 5  # segment, crack row

    def top(x):
        p = plate(x)
        t = p[4] if p else 240
        e = abs(x) - 106
        return t - 40 * math.ceil(e / 10) if e > 0 else t

    def depth(x, z):
        e = knot(x, z)
        if e <= 1.9:
            return 10 if e <= 1 else 70  # the hole (lantern at its back), the burl lip
        p = plate(x)
        if p is None:
            return 15  # furrow
        s, crack = seg(p, z)
        return p[3] - 15 if crack else p[3] + 5 * round(2 * (hsh(p[2], s, 145) - 0.5))

    def key(x, y, z):
        e = knot(x, z)
        if e <= 1.9:
            return "Knot" if e <= 1.3 else "BarkL"
        p = plate(x)
        if p is None:
            return "BarkD"
        s, crack = seg(p, z)
        return "BarkD" if crack else ("Bark", "Bark", "BarkL", "BarkG")[int(hsh(p[2], s, 146) * 4)]
    relief(g, top, depth, key)
    for c in list(g.cells):
        if c[1] == -2 and knot((c[0] + 0.5) * 5, (c[2] + 0.5) * 5) <= 0.6:
            g.cells[c] = "Glow"  # lantern light at the back of each knot-hole
    # sap veins: up the middle of some plates, stepping a column aside now and then, one short branch each
    f = fronts(g)
    for p in plates:
        if p[1] - p[0] < 15 or hsh(p[2], 147) > 0.55:
            continue
        ia, ib = math.floor(p[0] / 5), math.floor(p[1] / 5)
        i = (ia + ib) // 2
        k0 = int((10 + 60 * hsh(p[2], 148)) // 5)
        k1 = int(min(k0 * 5 + 100 + 90 * hsh(p[2], 149), top(p[0] + 2.5) - 20) // 5)
        lit, kb = [], (k0 + k1) // 2
        for k in range(k0, k1):
            if k % 4 == 0 and hsh(p[2], k, 150) < 0.5:
                lit.append((i, k))
                i = min(ib - 1, max(ia, i + (1 if hsh(p[2], k, 151) < 0.5 else -1)))
            lit.append((i, k))
            if k == kb:
                side = 1 if i - ia < ib - 1 - i else -1
                lit += [(i + side * s, k + s) for s in range(1, 3) if ia <= i + side * s < ib]
        for ii, kk in lit:
            j = f.get((ii, kk))
            if j is not None and j < -1 and knot((ii + 0.5) * 5, (kk + 0.5) * 5) > 2.2:
                g.cells[(ii, j, kk)] = "Glow"

    def shelf(cx, z, rx, ry):
        """one shelf fungus at height z: a cream half-disc out of the bark with an orange-brown rim, thicker at the root"""
        k = int(z // 5)
        xs = [(i, (i + 0.5) * 5) for i in range(math.floor((cx - rx) / 5), math.ceil((cx + rx) / 5))
              if abs((i + 0.5) * 5 - cx) <= rx]
        fy = min(front_y(g, x, z + 2.5) for _, x in xs)
        ry = min(ry, 78 + fy)
        for i, x in xs:
            ex = ((x - cx) / rx) ** 2
            for j in range(-16, 0):
                e = ex + (max(0.0, fy - (j + 0.5) * 5) / ry) ** 2
                if e <= 1:
                    g.cells.setdefault((i, j, k), "FungusR" if e > 0.55 else "Fungus")
                if e <= 0.3:
                    g.cells.setdefault((i, j, k - 1), "FungusR")
    for x, z, m, dx, dz in ((-102.5, 40, 3, 11, 17), (32.5, 115, 3, -11, 16), (102.5, 140, 2, -10, 16),
                            (-17.5, 205, 3, 10, 15)):
        for s in range(m):
            shelf(x + dx * s, z + dz * s, 14 - 2 * s, 16 - 2 * s)
    # moss ledges (two cells proud of the bark) trailing roots and leafy vines
    f = fronts(g)
    hangs = []
    for xa, xb, z in ((-125, -25, 100), (10, 125, 185)):
        k = int(z // 5)
        for i in range(math.floor(xa / 5), math.floor(xb / 5)):
            jf = min(f.get((i, k), 0), f.get((i, k + 1), 0))
            for j in range(max(-16, jf - 2), jf):
                g.cells.setdefault((i, j, k), "Moss")
                g.cells.setdefault((i, j, k + 1), "MossL")
            if i % 5 == 2:
                hangs.append(((i + 0.5) * 5, (max(-16, jf - 2) + 0.5) * 5, z, len(hangs)))
    for x, y, z, n in hangs:
        L = 28 + 30 * hsh(n, 153)
        s = 3 if n % 2 else -3
        pts = [(x, y, z + 1), (x + s, y - 1.5, z - L * 0.5), (x - s * 0.6, y - 0.5, z - L)]
        if n % 3 == 1:
            w.add("Vine", zig(pts, 2.5, 2.5))
            for t in (0.3, 0.65, 1.0):
                px, pz = x + s * (1.6 * t if t <= 0.5 else 1.6 * (1 - t) - 0.6 * (2 * t - 1)), z - L * t
                w.add("Leaf", beam((px, y - 1, pz), (px + 3, y - 3, pz + 2), 4, 2))
        else:
            w.add("Root", zig(pts, 3, 3))
    # moss on every step and the crest, leaf clumps on a few plate tops
    for c in tops(g):
        if g.cells[c] in ("Bark", "BarkL", "BarkG", "BarkD"):
            g.cells[c] = "MossL" if hsh(*c, 152) < 0.3 else "Moss"
    for n, x in enumerate((-112.5, -67.5, -2.5, 52.5, 97.5)):
        T, yc = column_top(g, x)
        puff(g, "Leaf", (x, min(yc, -12.5), T + 3), (10, 8, 6), keep=True)
    SkyP.prune(w)
    return w


# ------------------------------------------------------------------------------------------------ 15: Starsea Lagoon

@wall(15, "Starsea Lagoon", (184, 255, 240))
def ReefWall():
    """a reef cliff in the sky lagoon: pale reef rock in rose and mauve strata stepping back in four terraces with
    pearl-sand ledges, pocked with dark holes; table corals (coral pink, lilac, yellow plates on stalks) standing on the
    ledges, tube sponge clusters, two giant clams (fluted cream shells with a zigzag rim, blue mantles) holding glowing
    pearls, kelp ribbons swaying up the face, and two waterfalls running upward (aqua-white Neon channels from glowing
    pools on the first ledge to foam crowns over the crest); round coral heads on the skyline"""
    w = Wall({"Rock": (216, 194, 170), "RockR": (206, 156, 150), "RockD": (150, 116, 140), "Sand": (250, 236, 200),
              "Coral": (255, 120, 110), "Lilac": (188, 148, 232), "Yellow": (255, 208, 86), "Sponge": (160, 84, 196),
              "SpongeO": (255, 146, 64), "Shell": (242, 230, 210), "ShellD": (204, 184, 166), "Mantle": (60, 92, 204),
              "Kelp": (112, 158, 62), "Foam": (248, 252, 255)})
    g = w.grid(5.0)
    floors, deep = (60, 130, 200), (80, 56, 36, 22)
    falls = (-40.0, 70.0)  # upward falls, 10 wide

    def tier(z):
        return sum(z >= fl for fl in floors)

    def top(x):
        t = math.floor((248 + 24 * n1(q10(x), 151, 36)) / 10) * 10
        e = abs(x) - 106
        return t - 40 * math.ceil(e / 10) if e > 0 else t

    def depth(x, z):
        t = tier(z)
        d = deep[t]
        if z < (floors + (999,))[t] - 10:  # lumpy terrace faces; their top 10 studs stay whole (ledge edges)
            d += 10 * round(2 * (n1(q10(x), 152 + t, 34) - 0.5))
        return max(10, min(80, d))

    def key(x, y, z):
        return ("Rock", "RockR", "Rock", "RockR", "RockD")[int((z + 6 * n1(q10(x), 153, 50)) // 24) % 5]
    relief(g, top, depth, key)
    for c in tops(g):
        g.cells[c] = "Sand"
    f = fronts(g)
    for (i, k), j in list(f.items()):  # pock holes in patches
        if (hsh(i // 2, k // 2, 154) < 0.25 and hsh(i, k, 155) < 0.35 and j + 1 < -1 and (i, j, k + 1) in g.cells
                and (i, j, k - 1) in g.cells and g.cells[(i, j, k)] != "Sand"):
            del g.cells[(i, j, k)]
            g.cells[(i, j + 1, k)] = "RockD"
    # upward falls: every exposed cell of two columns from the first ledge up glows, a glowing pool round the foot
    for fx in falls:
        cols = (math.floor(fx / 5) - 1, math.floor(fx / 5))
        for c in list(g.cells):
            if (c[0] in cols and c[2] >= 12 and c[1] < -1
                    and ((c[0], c[1] - 1, c[2]) not in g.cells or (c[0], c[1], c[2] + 1) not in g.cells)):
                g.cells[c] = "Glow"
        for c in tops(g):
            if c[2] == 11 and abs((c[0] + 0.5) * 5 - fx) < 12 and c[1] < -1:
                g.cells[c] = "Glow"

    def table(x, z, rx, ry, h, kk, yc):
        """a table coral standing on a ledge: a one-cell stalk under a flat oval plate"""
        box(g, kk, (x - 2.5, yc - 2.5, z), (x + 2.5, yc + 2.5, z + h))
        for i in range(math.floor((x - rx) / 5), math.ceil((x + rx) / 5)):
            for j in range(max(-16, math.floor((yc - ry) / 5)), 0):
                if (((i + 0.5) * 5 - x) / rx) ** 2 + (((j + 0.5) * 5 - yc) / ry) ** 2 <= 1:
                    g.cells.setdefault((i, j, int((z + h) // 5)), kk)
    for x, z, rx, ry, h, kk, yc in ((-102.5, 60, 16, 12, 14, "Coral", -67.5), (-72.5, 60, 14, 12, 28, "Yellow", -67.5),
                                    (97.5, 60, 16, 12, 12, "Lilac", -67.5), (-17.5, 130, 14, 14, 12, "Coral", -47.5),
                                    (42.5, 130, 16, 14, 18, "Yellow", -47.5), (-102.5, 200, 12, 11, 10, "Lilac", -27.5),
                                    (2.5, 200, 12, 11, 12, "Coral", -27.5), (102.5, 200, 10, 10, 8, "Yellow", -27.5)):
        table(x, z, rx, ry, h, kk, yc)
    for x, yc, z, hs, kk in ((42.5, -67.5, 60, (30, 18), "Sponge"), (-62.5, -47.5, 130, (22,), "SpongeO"),
                             (92.5, -47.5, 130, (26, 14), "Sponge"), (-67.5, -27.5, 200, (18,), "Sponge"),
                             (37.5, -27.5, 200, (14,), "SpongeO")):
        for q, h in enumerate(hs):
            octa(g, kk, (x + 15 * q, yc), 7, z, z + h, k=0.6, hole=3)  # tube sponges, open at the top

    def clam(x, y, z, rx, ry, rz):
        """giant clam: a fluted lower valve with a zigzag rim, the upper valve opened 70 degrees back about the hinge,
        blue mantle lining both, a glowing pearl"""
        A, hy = math.radians(70), y + ry
        for i in range(math.floor((x - rx) / 5), math.ceil((x + rx) / 5)):
            for j in range(max(-16, math.floor((y - ry) / 5)), 0):
                for k in range(math.floor((z - rz) / 5), math.ceil((z + 2 * ry) / 5)):
                    px, py, pz = (i + 0.5) * 5, (j + 0.5) * 5, (k + 0.5) * 5
                    fl = "ShellD" if i % 2 else "Shell"
                    if ((px - x) / rx) ** 2 + ((py - y) / ry) ** 2 + ((pz - z) / rz) ** 2 <= 1 and pz <= z + (5 if i % 2 == 0 else 0):
                        g.cells[(i, j, k)] = fl
                    qy = hy + (py - hy) * math.cos(A) - (pz - z) * math.sin(A)
                    qz = z + (py - hy) * math.sin(A) + (pz - z) * math.cos(A)
                    if ((px - x) / rx) ** 2 + ((qy - y) / ry) ** 2 + ((qz - z) / rz) ** 2 <= 1 and qz >= z:
                        g.cells[(i, j, k)] = "Mantle" if qz < z + 4 else fl
        for c in tops(g):
            px, py = (c[0] + 0.5) * 5, (c[1] + 0.5) * 5
            if g.cells[c] in ("Shell", "ShellD") and ((px - x) / (rx - 5)) ** 2 + ((py - y) / (ry - 4)) ** 2 <= 1 and abs((c[2] + 0.5) * 5 - z) < 8:
                g.cells[c] = "Mantle"
        puff(g, "Glow", (x, y - 2.5, z + 7.5), (7.6, 7.6, 7.6))
    clam(12.5, -66.0, 62.5, 22, 13, 10)
    clam(-92.5, -47.5, 132.5, 18, 10, 8)
    for n, (x, z0, y0, h) in enumerate(((-117.5, 60, -66, 90), (-57.5, 60, -64, 110), (117.5, 60, -64, 80),
                                         (22.5, 130, -44, 70), (-27.5, 130, -42, 60))):
        pts = [(x + 5 * math.sin(n * 1.7 + q * 1.1) * (q > 0), y0 - 2 * math.sin(n + q), z0 - 2 + h * q / 5) for q in range(6)]
        w.add("Kelp", zig(pts, 4.5, 1.5))
    for fx in falls:  # foam crowns where the falls spill over the crest
        T, yc = column_top(g, fx)
        puff(g, "Foam", (fx, yc, T + 4), (13, 10, 9), keep=True)
        puff(g, "Foam", (fx + 5, yc - 2, T + 13), (8, 7, 6), keep=True)
    for n, x in enumerate((-112.5, -82.5, -7.5, 22.5, 107.5)):  # coral heads on the skyline
        T, yc = column_top(g, x)
        puff(g, ("Yellow", "Coral", "Lilac")[n % 3], (x, yc - 2, T + 2), (11, 9, 8), keep=True)
    SkyP.prune(w)
    return w


# ------------------------------------------------------------------------------------------------ 16: First Light

@wall(16, "First Light", (255, 232, 160))
def RadiantWall():
    """First Light: immense pearl crystal columns of different heights packed like basalt (a tall back row of octagonal
    pearl and half-clear lavender columns, a middle and a front row stepping down toward the corridor like a
    causeway), gold seams round every column, gold caps on the skyline and crystal tips on the tallest three; three wide
    shafts of white-gold Neon rising out of dark lavender recesses between the columns; four-colour spectrum lines up
    five column fronts. Risk 10 (white on white): the half-clear columns are mid lavender, pearl keeps deep lavender
    shadow tones, the back-row columns stand a cell apart on a dark lavender back wall (dark joints) and every column is
    gold-capped, so the wall reads against a pale sky"""
    w = Wall({"Pearl": [(110, 100, 160), (164, 154, 206), (246, 242, 236), (255, 253, 248)],
              "Clear": [(92, 84, 156), (128, 122, 192), (176, 174, 228), (214, 214, 248)],
              "Shade": (124, 108, 166), "Gold": (236, 170, 56),
              "SpecP": [(255, 110, 200)] * 4, "SpecY": [(255, 215, 80)] * 4, "SpecG": [(110, 230, 160)] * 4,
              "SpecB": [(100, 190, 255)] * 4})
    g = w.grid(5.0)
    cols = ((-130, 5, 185, "Clear", 0), (-105, 6, 250, "Pearl", 0), (-75, 5, 222, "Clear", 0), (-35, 7, 296, "Pearl", 0),
            (0, 5, 262, "Clear", 0), (45, 6, 280, "Pearl", 0), (90, 4, 232, "Clear", 0), (110, 4, 172, "Pearl", 0),
            (-125, 5, 120, "Pearl", -25), (-100, 5, 160, "Clear", -30), (-30, 5, 190, "Clear", -35),
            (5, 4, 130, "Pearl", -25), (50, 5, 170, "Clear", -30), (95, 4, 125, "Pearl", -20),
            (-120, 4, 50, "Clear", -50), (-95, 4, 85, "Pearl", -55), (-25, 4, 105, "Pearl", -60),
            (55, 4, 95, "Pearl", -55), (100, 3, 60, "Clear", -40))  # (x0, cells wide and deep, top, key, back y)
    cols = [(x0, m - 1, top, kk, 0) if y0 == 0 else (x0, m, top, kk, y0 + 5) for x0, m, top, kk, y0 in cols]
    back = [c for c in cols if c[4] == 0]  # back row one cell narrower: a dark joint on its right
    for (x0, m, top, kk, y0), nxt in zip(back, back[1:] + [(130, 0, 9999, "", 0)]):
        box(g, "Shade", (x0 + 5 * m, -15, 0), (x0 + 5 * m + 5, 0, min(top, nxt[2]) - 15))
    for n, (x0, m, top, kk, y0) in enumerate(cols):
        c, r = (x0 + 2.5 * m, y0 - 2.5 * m), 2.5 * m - 0.5
        octa(g, kk, c, r, 0, top, k=0.5)
        for q in range(1 + (top > 150)):  # gold seams round the column
            zs = 5 * round(top * (0.22 + 0.25 * q + 0.2 * hsh(n, q, 161)) / 5)
            octa(g, "Gold", c, r, zs, zs + 4, k=0.5)
        octa(g, "Gold", c, r, top - 4, top, k=0.5)  # gold cap
    for xa, xb, zt in ((-50, -35, 205), (25, 45, 245), (75, 90, 210)):  # light shafts on dark lavender recesses
        box(g, "Shade", (xa, -15, 0), (xb, 0, zt + 15))
        box(g, "Glow", (xa, -30, 0), (xb, -15, zt - 10))
        box(g, "Glow", (xa + 5, -30, zt - 10), (xb - 5, -15, zt))
    for x0, m, top, kk, y0 in (cols[1], cols[3], cols[5], cols[10], cols[12]):  # spectrum lines up the column fronts
        cx, fy = x0 + 2.5 * m, y0 - 5 * m
        xl = cx - {4: 5, 5: 7.5, 6: 10, 7: 12.5}[m] + 1.2
        for q, kk2 in enumerate(("SpecP", "SpecY", "SpecG", "SpecB")):
            x = xl + 1.6 * q + 0.7
            w.add(kk2, beam((x, fy - 0.7, 12), (x, fy - 0.7, top - 12), 1.4, 1.2))
    for x0, m, top, kk, y0 in (cols[1], cols[3], cols[5]):  # crystal tips on the tallest
        w.add("Clear", crystal((x0 + 2.5 * m, y0 - 2.5 * m, top - 3), (0, -0.12, 1), 2.5 * m * 0.55, 28, sides=6, roll=0.3))
    SkyP.prune(w)
    return w


# ------------------------------------------------------------------------------------------------ build / check / renders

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
    print("BUILT %s tris %s (%s) size %s bad_normals %d" % (name, info["tris"], info["parts"], row["size"], bad))
    if info["tris"] > MAX_TRIS:
        raise SystemExit("FAIL %s: %d tris > %d" % (name, info["tris"], MAX_TRIS))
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


def corridor(name, glow):
    """five copies on each side of a 300-stud corridor (fronts at y = +-150, far side turned 180 degrees and shifted
    half a wall, scales varied), camera on the flight line at mid height looking down the corridor, pitched 10 degrees
    up, 85 degree horizontal FOV, 16:9; returns the fraction of the frame the walls cover"""
    new_scene()
    probe = _load(name)
    bpy.context.view_layer.update()
    D = max(o.dimensions.y for o in probe)
    for o in probe:
        bpy.data.objects.remove(o)
    for k in range(5):
        s = 1.0 + 0.12 * math.sin(k * 2.1)
        placed(name, glow, loc=(-k * 260, 150 + D * s / 2, 0), scale=s)
        s = 1.0 + 0.12 * math.cos(k * 1.7)
        placed(name, glow, loc=(-k * 260 - 130, -150 - D * s / 2, 0), rot=(0, 0, 180), scale=s)
    cd = bpy.data.cameras.new("cam")
    cd.sensor_fit = "HORIZONTAL"
    cd.angle = math.radians(85)
    cd.clip_end = 5000
    cam = bpy.data.objects.new("cam", cd)
    bpy.context.scene.collection.objects.link(cam)
    cam.location = (140, 0, 0)
    cam.rotation_euler = (math.radians(90 + 10), 0, math.radians(90))  # looks down -X, 10 degrees up
    bpy.context.scene.camera = cam
    cover = render(os.path.join(QA, name + "_corridor.png"), 1280, 720)
    print("CORRIDOR %s cover %.3f" % (name, cover))
    return cover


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
