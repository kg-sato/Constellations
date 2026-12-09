"""sky_props (Day 3): eight stepped stud-voxel corridor props, Thunder Spire (section 3), Starlight Orbit (section 4) and
two mega distant silhouettes. Headless Blender 4.3 only.

  "<blender.exe>" -b --factory-startup -P tools/art/sky_props.py -- [Name ...] [views]

No names = all 8. Writes assets/models/CorridorProps/<Name>.glb + .blend, merges assets/models/CorridorProps/sky_props.json
and script-checks every GLB it wrote (object names, <= 2 objects, <= 2,500 tris, bbox centre at the origin, outward
normals). "views" also renders qa/day3_props/<Name>_views.png (front, 3/4, side, top, from the exported GLB) and
stitches qa/day3_props/sheet.jpg from every views sheet present.

Build: voxlib grids (any cell size per piece, islands from vox_models.island) coloured stud-style: every face takes a tone
of its key's studlib.ramp by its direction (lit top, base front / left, cooler right / back, lo underside). Cells keyed
"Glow" leave as the one <Name>Glow mesh (white vertex colour; Neon in game, its colour in the JSON). Contract: artlib
docstring (front = Blender -Y, 1 m = 1 stud, COLOR_0 pre-encoded like voxlib.build) and mid-air pivot = bbox centre of
both objects (vox_models.finish_multi), exported with vox_models.export_multi like the other voxel models.
"""
import json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh, bpy  # noqa: E402
from mathutils import Vector, Euler  # noqa: E402
import artlib as A  # noqa: E402
import voxlib as X  # noqa: E402
import studlib as S  # noqa: E402
import vox_models as VM  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "models", "CorridorProps")
QA = os.path.join(ROOT, "qa", "day3_props")
MAX_TRIS = 2500
REG = {}


def prop(section, glow):
    def deco(fn):
        REG[fn.__name__] = dict(section=section, glow=glow, build=fn)
        return fn
    return deco


def _enc(c):
    """voxlib.build's pre-encoding (Roblox reads COLOR_0 as sRGB; artlib.lin() writes linear)"""
    return tuple(int(round(255 * (max(0, min(255, v)) / 255) ** (1 / 2.2))) for v in c)


def tone(r, n):
    dark, lo, base, hi = r
    if n.z > 0.5:
        return hi
    if n.z < -0.5:
        return lo
    if n.y > 0.5:  # back faces and the right side (away from the front-left key light) a touch cooler
        return S.clampc(S.mix(base, lo, 0.5))
    if n.x > 0.5:
        return S.clampc(S.mix(base, lo, 0.3))
    return base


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


class P:
    """one prop: several voxlib grids sharing one palette (sRGB base -> studlib.ramp, or an explicit 4-tone list)"""
    def __init__(self, pal):
        self.pal = {k: ([S.clampc(t, hi=255) for t in c] if isinstance(c, list) else S.ramp(c)) for k, c in pal.items()}
        self.grids = []

    def grid(self, s, v=None):
        v = v or X.Vox(s, {})
        v.clean = True
        self.grids.append(v)
        return v

    @staticmethod
    def rename(v, m):
        v.cells = {c: m.get(k, k) for c, k in v.cells.items()}

    def faces(self):
        """greedy-meshed faces of every grid -> (main, glow, bad-normal count); exact duplicate faces across grids (two
        coincident opposite faces at a join) are dropped together"""
        out, bad = {}, 0
        for v in self.grids:
            keys = sorted(set(v.cells.values()))
            assert len(keys) < 85
            ids = {k: (3 * (i + 1), 0, 0) for i, k in enumerate(keys)}  # unique id colours survive build's quantise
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
        main, glow = [], []
        for e in out.values():
            if e is None:
                continue
            co, k, n = e
            if k == "Glow":
                glow.append((co, (255, 255, 255)))
            else:
                main.append((co, tone(self.pal[k], n)))
        return main, glow, bad

    def components(self):
        """connected pieces over every cell of every grid (6-neighbours inside a grid; touching cells across grids)"""
        cells = [(g, c) for g, v in enumerate(self.grids) for c in v.cells]
        idx = {x: n for n, x in enumerate(cells)}
        par = list(range(len(cells)))

        def find(a):
            while par[a] != a:
                par[a] = par[par[a]]
                a = par[a]
            return a

        for (g, c), n in idx.items():
            for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
                m = idx.get((g, (c[0] + d[0], c[1] + d[1], c[2] + d[2])))
                if m is not None:
                    par[find(n)] = find(m)
        e = 0.01
        for ga, va in enumerate(self.grids):
            for gb, vb in enumerate(self.grids):
                if ga == gb or va.s > vb.s:
                    continue
                for c in va.cells:
                    lo = [c[a] * va.s - e for a in range(3)]
                    hi = [(c[a] + 1) * va.s + e for a in range(3)]
                    rng = [range(math.floor(lo[a] / vb.s), math.floor(hi[a] / vb.s) + 1) for a in range(3)]
                    for i in rng[0]:
                        for j in rng[1]:
                            for k in rng[2]:
                                m = idx.get((gb, (i, j, k)))
                                if m is not None:
                                    par[find(idx[(ga, c)])] = find(m)
        sizes, where = {}, {}
        for n, (g, c) in enumerate(cells):
            r = find(n)
            sizes[r] = sizes.get(r, 0) + 1
            where.setdefault(r, [round((c[a] + 0.5) * self.grids[g].s, 1) for a in range(3)])
        return sorted(((n, where[r]) for r, n in sizes.items()), reverse=True)


# ------------------------------------------------------------------------------------------------ shape helpers

AX = {"z": (0, 1, 2), "y": (0, 2, 1), "x": (1, 2, 0)}  # (u, w, along) axes of a prism


def box(v, key, lo, hi):
    v.box(key, lo, hi, flat=True)


def octa(v, key, c, r, t0, t1, axis="z", k=0.45, edge=None):
    """axis-aligned octagon prism: flats face the two cross axes, 45-degree corners cut by k * r; c = centre (u, w)"""
    iu, iw, it = AX[axis]

    def inside(*p):
        du, dw = abs(p[iu] - c[0]), abs(p[iw] - c[1])
        return t0 <= p[it] <= t1 and du <= r and dw <= r and du + dw <= r * (2 - k)
    lo, hi = [0.0] * 3, [0.0] * 3
    lo[iu], hi[iu], lo[iw], hi[iw], lo[it], hi[it] = c[0] - r, c[0] + r, c[1] - r, c[1] + r, t0, t1
    v._fill(key, lo, hi, inside, None)
    if edge:  # two-tone facets: the four chamfered corner columns in another key
        e = r * (1 - k) + 0.01
        v.paint(edge, lambda *p: t0 <= p[it] <= t1 and abs(p[iu] - c[0]) > e and abs(p[iw] - c[1]) > e, only=[key])


def ring(v, key, c, r0, r1, h, rot=(0, 0, 0), test=None):
    """flat annulus r0..r1 (local axis Z), half-thickness h, turned by Euler degrees `rot` about c; test(local) filters"""
    Ri = Euler(tuple(math.radians(a) for a in rot)).to_matrix().transposed()
    c = Vector(c)

    def inside(x, y, z):
        q = Ri @ (Vector((x, y, z)) - c)
        return abs(q.z) <= h and r0 <= math.hypot(q.x, q.y) <= r1 and (test is None or test(q))
    m = Vector((r1 + h,) * 3)
    v._fill(key, c - m, c + m, inside, None)


def battlement(v, key, half, z0, z1, h, w=1.0):
    """parapet ring one cell thick on a square of half-width `half`: solid z0..z0+h, merlons every other w up to z1"""
    s = v.s

    def inside(x, y, z):
        m = max(abs(x), abs(y))
        if not (half - s <= m <= half and z0 <= z <= z1):
            return False
        u = x if abs(y) >= abs(x) else y
        return z <= z0 + h or math.floor(u / w) % 2 == 0
    v._fill(key, (-half, -half, z0), (half, half, z1), inside, None)


def pip(px, pz, pts):
    """point in polygon (even-odd)"""
    ins, j = False, len(pts) - 1
    for i in range(len(pts)):
        (xi, zi), (xj, zj) = pts[i], pts[j]
        if (zi > pz) != (zj > pz) and px < (xj - xi) * (pz - zi) / (zj - zi) + xi:
            ins = not ins
        j = i
    return ins


def bolt(w, h, x0=0.0, z0=0.0):
    return [(x + x0, z + z0) for x, z in S.bolt_pts(w, h)]


def zigbolt(v, key, x, y, z0, z1, n=3):
    """stepped voxel lightning bolt z0 -> z1 on column (x, y): n vertical runs two cells wide, each jogging one cell
    sideways and overlapping the last by a cell (always connected)"""
    s, h = v.s, (z1 - z0) / n
    for i in range(n):
        dx = s * (i % 2)
        box(v, key, (x + dx - s, y - s, z0 + i * h), (x + dx + s, y + s, z0 + (i + 1) * h + s))


def isle(*a, seed, **kw):
    """vox_models.island, stepping the seed past the few that trip its rock-stub min() on an empty foot column"""
    for k in range(20):
        try:
            return VM.island(*a, seed=seed + k, **kw)
        except ValueError:
            continue
    raise ValueError("no island seed from %d" % seed)


def spire(v, key, edge, x, y, z0, h, r, lean=(0.0, 0.0), n=4):
    """stepped crystal spire: n octagon tiers narrowing from r, each shifted by `lean` (a stepped tilt), two-tone
    corner facets; the top tier and a pointed cap glow"""
    for i in range(n):
        cx, cy = x + lean[0] * i, y + lean[1] * i
        octa(v, "Glow" if i == n - 1 else key, (cx, cy), r * (1 - 0.62 * i / n), z0 + h * i / n,
             z0 + h * (i + 1) / n, edge=None if i == n - 1 else edge)
    octa(v, "Glow", (x + lean[0] * n, y + lean[1] * n), max(v.s, r * 0.2), z0 + h, z0 + h * (1 + 0.6 / n))


def hsh(*a):
    """stable 0..1 hash of integers (patches, craters)"""
    h = 2166136261
    for x in a:
        h = ((h ^ (x & 0xffffffff)) * 16777619) & 0xffffffff
    return h / 0xffffffff


def top_cells(v):
    """highest cell of every (i, j) column"""
    tops = {}
    for (i, j, k) in v.cells:
        if (i, j) not in tops or k > tops[(i, j)]:
            tops[(i, j)] = k
    return tops


# ------------------------------------------------------------------------------------------------ palettes

STORM = {"Slate": (96, 110, 146), "SlateD": (74, 86, 122), "SlateL": (128, 146, 184), "SlateL2": (112, 130, 170),
         "Navy": (46, 60, 124), "NavyD": (36, 46, 100), "NavyL": (76, 98, 176), "Obsid": (60, 54, 110), "Gold": (246, 192, 64),
         "Crystal": (92, 164, 248), "CrystalD": (64, 108, 218), "Cloud": (98, 94, 148), "CloudL": (128, 124, 178)}
STORM_ISLE = {"GrassA": "SlateL", "GrassB": "SlateL2", "DirtA": "Slate", "DirtB": "SlateD", "DirtC": "Slate",
              "RockA": "Navy", "RockB": "NavyD"}
HULL = [(150, 160, 188), (188, 198, 218), (222, 228, 240), (242, 245, 250)]
ORBIT = {"Hull": HULL, "Silver": (164, 178, 204), "SilverD": (112, 124, 156), "Cell": (42, 88, 216),
         "CellL": (74, 132, 242), "Orange": (255, 138, 44), "Gold": (246, 192, 64), "Rock": (132, 120, 156),
         "RockD": (100, 92, 128)}
GREEN = {"GrassA": (116, 216, 72), "GrassB": (98, 198, 62), "DirtA": (176, 112, 64), "DirtB": (158, 98, 56),
         "RockA": (146, 150, 166), "RockB": (128, 132, 150)}


# ------------------------------------------------------------------------------------------------ section 3: Thunder Spire

@prop(3, (60, 230, 255))
def StormCitadel():
    """REF-072 storm rock + a stepped keep: octagon plinth, corner turrets, two battlements, stepped roof, gold rod"""
    p = P(STORM)
    isl = p.grid(2.0, isle(11, 2.0, 7, seed=4, divots=5, points=3, lobes=1))
    p.rename(isl, STORM_ISLE)
    t = p.grid(0.5)
    octa(t, "SlateD", (0, 0), 8, -1, 1)
    octa(t, "Navy", (0, 0), 7, 1, 2)
    octa(t, "Gold", (0, 0), 7, 2, 2.5)
    box(t, "Slate", (-5, -5, 2.5), (5, 5, 11))
    battlement(t, "Slate", 5, 11, 12.5, 0.5)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = sorted((sx * 3.5, sx * 6.5))
            y0, y1 = sorted((sy * 3.5, sy * 6.5))
            box(t, "Navy", (x0, y0, 1.5), (x1, y1, 13))
            box(t, "Gold", (x0, y0, 13), (x1, y1, 13.5))
            box(t, "NavyD", (x0 + 0.5, y0 + 0.5, 13.5), (x1 - 0.5, y1 - 0.5, 15))
            cx, cy = sx * 5, sy * 5
            box(t, "Gold", (cx - 0.5, cy - 0.5, 15), (cx + 0.5, cy + 0.5, 16.5))
    box(t, "Slate", (-3, -3, 11), (3, 3, 19.5))
    t.paint("Gold", lambda x, y, z: 17.5 < z < 18 and max(abs(x), abs(y)) > 2.5)
    battlement(t, "Slate", 3, 19.5, 21, 0.5)
    box(t, "NavyD", (-2.5, -2.5, 19.5), (2.5, 2.5, 21))
    box(t, "NavyD", (-1.5, -1.5, 21), (1.5, 1.5, 22.5))
    box(t, "Gold", (-1, -1, 22.5), (1, 1, 23))
    box(t, "Gold", (-0.5, -0.5, 23), (0.5, 0.5, 27))
    box(t, "Gold", (-1, -1, 25), (1, 1, 25.5))  # collar, not a crossbar (a crossbar reads as a cross)
    box(t, "Glow", (-0.5, -0.5, 27), (0.5, 0.5, 28))
    zigbolt(t, "Glow", 0, 0, 28, 31.5)
    # window slits on all four keep faces, a glowing door on the front, slits on the upper tower
    def keep_slit(x, y, z):
        u = x if abs(y) >= abs(x) else y
        return max(abs(x), abs(y)) > 4.5 and 1.5 < abs(u) < 2.5 and 5 < z < 9
    t.paint("Glow", keep_slit, only=["Slate"])
    t.paint("Glow", lambda x, y, z: y < -4.5 and abs(x) < 1 and 2.5 < z < 5.5, only=["Slate"])
    t.paint("Gold", lambda x, y, z: y < -4.5 and 1 < abs(x) < 1.5 and 2.5 < z < 6 or
            y < -4.5 and abs(x) < 1.5 and 5.5 < z < 6, only=["Slate"])
    t.paint("Glow", lambda x, y, z: max(abs(x), abs(y)) > 2.5 and abs(x if abs(y) >= abs(x) else y) < 0.5
            and 14 < z < 16.5, only=["Slate"])
    return p


@prop(3, (60, 230, 255))
def LightningMonolith():
    """faceted stepped obelisk (chamfered tiers, gold band, stepped pyramidion) with a glowing bolt front and back"""
    p = P(STORM)
    rock = p.grid(1.0, isle(7, 1.0, 5, seed=9, divots=3, points=3, lobes=1, tier=1))
    p.rename(rock, STORM_ISLE)
    o = p.grid(0.5)
    octa(o, "NavyD", (0, 0), 4.5, -1, 1, k=0.3)
    octa(o, "Gold", (0, 0), 4, 1, 1.5, k=0.3)
    octa(o, "Obsid", (0, 0), 3, 1.5, 9, edge="NavyL")
    octa(o, "Gold", (0, 0), 3.5, 9, 10)
    octa(o, "Navy", (0, 0), 2.5, 10, 16, edge="NavyL")
    octa(o, "Obsid", (0, 0), 2, 16, 20.5, edge="NavyL")
    octa(o, "Gold", (0, 0), 2.5, 20.5, 21)
    octa(o, "Navy", (0, 0), 1.5, 21, 22.5)
    box(o, "NavyD", (-1, -1, 22.5), (1, 1, 23.5))
    box(o, "Gold", (-0.5, -0.5, 23.5), (0.5, 0.5, 25))
    box(o, "Glow", (-0.5, -0.5, 25), (0.5, 0.5, 26))
    b = bolt(3.8, 17.0, 0.0, 11.5)
    o.front_paint("Glow", lambda x, z: z > 4.6 and pip(x, z, b))  # z cut: the tail's last cell reads as a stray dot
    o.front_paint("Glow", lambda x, z: z > 4.6 and pip(-x, z, b), from_front=False)
    return p


@prop(3, (60, 230, 255))
def StormIsle():
    """REF-072 storm peak island: slate voxel island, jagged crystal shards with glowing tips, a storm tuft and bolt"""
    p = P(STORM)
    isl = p.grid(2.0, isle(17, 2.0, 16, seed=14, divots=8, points=6, lobes=3))
    p.rename(isl, {**STORM_ISLE, "DirtB": "Slate"})  # one slate body tone: the banding cost ~250 tris
    c = p.grid(0.5)
    for x, y, h, r, lean, key, edge in ((2, 4, 17, 3.2, (0.3, 0.2), "Crystal", "CrystalD"),
                                        (7, 0, 11, 2.4, (0.7, -0.2), "CrystalD", "Crystal"),
                                        (-3, 7, 10, 2.2, (-0.6, 0.4), "Crystal", "CrystalD"),
                                        (-2, -1, 7, 1.8, (-0.5, -0.3), "CrystalD", "Crystal"),
                                        (8, -8, 8, 2.0, (0.3, -0.4), "Crystal", "CrystalD"),
                                        (-7, -6, 6, 1.6, (-0.3, -0.4), "Crystal", "CrystalD")):
        spire(c, key, edge, x, y, -1, h, r, lean)
    k = X.Vox(2.0, {})  # storm tuft in the island's 2-stud cells (no join faces; 1-stud puffs cost ~450 tris)
    for cc, rr, key in (((-13, 1, 3), (5.0, 4.4, 3.6), "Cloud"), ((-9, 3.5, 4), (3.4, 3.4, 3.2), "CloudL"),
                        ((-16, -2.5, 3), (3.4, 3.4, 2.8), "CloudL"), ((-12, -1, 7), (3.0, 3.0, 2.6), "CloudL")):
        k.ell(key, cc, rr, flat=True)
    for c, key in k.cells.items():
        if c[2] >= 0:  # flat-bottomed puffs resting on the rim
            isl.cells.setdefault(c, key)
    return p


# ------------------------------------------------------------------------------------------------ section 4: Starlight Orbit

@prop(4, (70, 236, 255))
def StationModule():
    """REF-080: stepped octagon hull (front docking ring, back thruster), trusses, blue-cell solar wings, lights"""
    p = P(ORBIT)
    o = p.grid(0.5)
    octa(o, "Hull", (0, 0), 4, -6, 6, axis="y")
    for y0, y1, key in ((-6.5, -5.5, "Silver"), (5.5, 6.5, "Silver"), (-2.5, -2, "Orange"), (2, 2.5, "Orange")):
        octa(o, key, (0, 0), 4.5, y0, y1, axis="y")
    octa(o, "Silver", (0, 0), 3, -8, -6.5, axis="y")
    ring(o, "Orange", (0, -8.5, 0), 1.5, 2.75, 0.5, rot=(90, 0, 0))
    octa(o, "Glow", (0, 0), 1.5, -8.5, -8, axis="y")
    octa(o, "Silver", (0, 0), 3, 6.5, 8, axis="y")
    octa(o, "SilverD", (0, 0), 2, 8, 9.5, axis="y")
    octa(o, "Glow", (0, 0), 1.5, 9.5, 10, axis="y")
    o.paint("Glow", lambda x, y, z: abs(x) > 3.5 and abs(z) < 0.5 and (1 < abs(y) < 1.5 or 3.5 < abs(y) < 4),
            only=["Hull"])
    box(o, "Silver", (-0.5, -0.5, 4), (0.5, 0.5, 6.5))
    box(o, "SilverD", (-1.5, -1.5, 5.5), (1.5, 1.5, 6))
    box(o, "Glow", (-0.5, -0.5, 6.5), (0.5, 0.5, 7.5))
    box(o, "SilverD", (-1, -1.5, -5), (1, 1.5, -4))
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 3.5, sx * 6))
        box(o, "SilverD", (x0, -0.5, -0.5), (x1, 0.5, 0.5))
        x0, x1 = sorted((sx * 4, sx * 5.5))
        box(o, "Gold", (x0, -1, -1), (x1, 1, 1))
        x0, x1 = sorted((sx * 6, sx * 14))
        box(o, "Silver", (x0, -0.5, -4), (x1, 0.5, 4))
        cells = ((6.5, 8.5), (9, 11), (11.5, 13.5))
        o.paint("Cell", lambda x, y, z: any(a < abs(x) < b for a, b in cells) and
                any(a < z < b for a, b in ((-3.5, -1.5), (-1, 1), (1.5, 3.5))) and x * sx > 0, only=["Silver"])
        o.paint("Glow", lambda x, y, z: x * sx > 13.5 and z > 3.5, only=["Silver"])
    return p


@prop(4, (70, 236, 255))
def FacetedPlanet():
    """stepped voxel planet in coral / orange bands, a chunky tilted ring (teal / cream, aqua glow lane), a moonlet"""
    p = P({"PlanetA": (255, 150, 74), "PlanetB": (240, 92, 112), "PlanetC": (255, 196, 120), "RingA": (250, 214, 140),
           "RingB": (150, 112, 222), "Moon": (186, 178, 216), "MoonD": (140, 130, 180)})
    g = p.grid(2.0)
    g.ell("PlanetA", (0, 0, 0), (13, 13, 13), flat=True)
    g.paint("PlanetB", lambda x, y, z: math.floor((z + 1) / 4) % 2 == 1, only=["PlanetA"])
    g.paint("PlanetC", lambda x, y, z: abs(z) > 10.5, only=["PlanetA", "PlanetB"])
    rot = (22, -10, 0)
    ring(g, "RingB", (0, 0, 0), 11.5, 21, 1.6, rot)
    R = Euler(tuple(math.radians(a) for a in rot)).to_matrix()
    Ri = R.transposed()
    rl = lambda x, y, z: (Ri @ Vector((x, y, z))).xy.length  # noqa: E731
    g.paint("RingA", lambda x, y, z: rl(x, y, z) > 18, only=["RingB"])
    g.paint("Glow", lambda x, y, z: 15.5 < rl(x, y, z) <= 18, only=["RingB"])
    m = p.grid(1.0)
    a = math.radians(-62)
    mc = R @ Vector((18.5 * math.cos(a), 18.5 * math.sin(a), 1.5))
    m.ell("Moon", mc, (3.6, 3.6, 3.6), flat=True)
    m.paint("MoonD", lambda x, y, z: hsh(int(x * 2), int(y * 2), int(z * 2)) < 0.18)
    return p


@prop(4, (70, 236, 255))
def OrbitBeacon():
    """REF-081 beacon pod on an asteroid chunk: octagon housing with orange bands, mast, gold ring, glowing orb"""
    p = P(ORBIT)
    r = p.grid(1.0)
    r.ell("Rock", (0, 0, -2.6), (5.2, 4.6, 3.1), flat=True)
    r.ell("Rock", (2.2, 1.2, -4.2), (3.0, 3.0, 2.4), flat=True)
    r.ell("RockD", (-2.8, -1.2, -2.2), (2.6, 2.6, 2.0), flat=True)
    r.paint("RockD", lambda x, y, z: hsh(int(x + 50), int(y + 50), int(z + 50)) < 0.16, only=["Rock"])
    o = p.grid(0.5)
    octa(o, "Hull", (0, 0), 3, -1, 3, k=0.5)
    octa(o, "Orange", (0, 0), 3.5, 3, 4, k=0.5)
    octa(o, "Hull", (0, 0), 2.5, 4, 8, k=0.5)
    octa(o, "Orange", (0, 0), 3, 8, 9, k=0.5)
    octa(o, "Silver", (0, 0), 1.5, 9, 10.5, k=0.5)
    box(o, "Silver", (-0.5, -0.5, 10.5), (0.5, 0.5, 15))
    box(o, "SilverD", (-1, -1, 11.5), (1, 1, 12.5))  # collar, not cross braces (they read as a cross)
    octa(o, "Gold", (0, 0), 1, 13.5, 14.5, k=0.5)
    ring(o, "Gold", (0, 0, 14), 2.5, 3.5, 0.5)
    box(o, "Gold", (-3, -0.5, 13.5), (3, 0.5, 14.5))
    box(o, "Gold", (-0.5, -3, 13.5), (0.5, 3, 14.5))
    o.ell("Glow", (0, 0, 17), (2.1, 2.1, 2.1), flat=True)
    for x0, y0, x1, y1 in ((1.5, -0.5, 2.5, 0.5), (-2.5, -0.5, -1.5, 0.5), (-0.5, 1.5, 0.5, 2.5), (-0.5, -2.5, 0.5, -1.5)):
        box(o, "Gold", (x0, y0, 14.5), (x1, y1, 17.5))
    o.paint("Glow", lambda x, y, z: 5 < z < 7 and abs(x if abs(y) >= abs(x) else y) < 0.5 and max(abs(x), abs(y)) > 2,
            only=["Hull"])
    o.paint("Glow", lambda x, y, z: 0.5 < z < 1.5 and abs(abs(x) - abs(y)) < 0.6 and max(abs(x), abs(y)) > 1.5,
            only=["Hull"])
    return p


# ------------------------------------------------------------------------------------------------ mega silhouettes

@prop("mega", (255, 214, 110))
def SkyTemple():
    """huge grass island (4-stud cells) carrying a stepped Greek temple (16 columns, gold gable roof, glowing door and
    pediment sun) and a waterfall off the front-left rim"""
    p = P({**GREEN, "Marble": (232, 228, 220), "MarbleD": (196, 190, 186), "Gold": (246, 192, 64),
           "Water": (90, 186, 250), "WaterL": (150, 218, 255), "Foam": (210, 234, 252)})
    isl = p.grid(4.0, isle(30, 4.0, 30, seed=5, divots=8, points=6, lobes=3))
    p.rename(isl, {"DirtC": "DirtA"})
    t = p.grid(1.0)  # drawn in 1-stud cells, scaled 1.5x below by the cell size
    box(t, "MarbleD", (-10, -14, -1), (10, 14, 1))
    box(t, "Marble", (-9, -13, 1), (9, 13, 2))
    box(t, "MarbleD", (-8, -12, 2), (8, 12, 3))
    cols = [(x, y) for x in (-6, -2, 2, 6) for y in (-10, 10)] + [(x, y) for x in (-6, 6) for y in (-6, -2, 2, 6)]
    for x, y in cols:
        box(t, "Marble", (x - 1.5, y - 1.5, 3), (x + 1.5, y + 1.5, 4))
        box(t, "Marble", (x - 1, y - 1, 4), (x + 1, y + 1, 12))
        box(t, "Gold", (x - 1.5, y - 1.5, 12), (x + 1.5, y + 1.5, 13))
    box(t, "MarbleD", (-4, -6, 3), (4, 7, 13))
    t.paint("Glow", lambda x, y, z: y < -5 and abs(x) < 1.5 and z < 8, only=["MarbleD"])
    box(t, "Marble", (-8, -12, 13), (8, 12, 15))
    t.paint("Gold", lambda x, y, z: 13 < z < 14 and (abs(x) > 7 or abs(y) > 11), only=["Marble"])
    for j in range(9):
        box(t, "Gold", (-(9 - j), -13, 15 + j), (9 - j, 13, 16 + j))
    t.paint("Marble", lambda x, y, z: y < -12 and abs(x) < 23 - z - 1 and z < 22, only=["Gold"])
    t.paint("Glow", lambda x, y, z: y < -12 and abs(x) < 1 and 16 < z < 19, only=["Marble"])
    t.s = 1.5
    # waterfall: a stream over the front-left rim, a two-tone falling slab and a foam puff
    tops = top_cells(isl)
    i = math.floor(-20 / isl.s)
    jf = min(j for (ii, j), k in tops.items() if ii == i and k == -1)
    for (ii, j), k in tops.items():
        if ii == i and k == -1 and j * isl.s < -18:
            isl.cells[(ii, j, k)] = "Water"
    w = p.grid(2.0)
    y1 = jf * isl.s
    box(w, "Water", (i * isl.s, y1 - 2, -34), (i * isl.s + 2, y1, 0))
    box(w, "WaterL", (i * isl.s + 2, y1 - 2, -34), ((i + 1) * isl.s, y1, 0))
    w.paint("Foam", lambda x, y, z: z > -2 or math.floor((z + x * 0.5) / 8) % 3 == 0)
    w.ell("Foam", ((i + 0.5) * isl.s, y1 - 1, -36), (4.2, 3.2, 3.0), flat=True)
    return p


@prop("mega", (230, 110, 255))
def GalaxyMonolith():
    """colossal double-ended faceted monolith (indigo / purple tiers, gold bands) with a glowing nebula seam front and
    back and a tilted asteroid belt hugging the lower band"""
    p = P({"Indigo": (58, 48, 142), "Purple": (106, 66, 188), "Gold": (246, 192, 64), "Rock": (126, 110, 156),
           "RockD": (94, 82, 126), "RockL": (156, 140, 182)})
    g = p.grid(1.0)
    for r, z0, z1, key in ((2, -30, -27, "Gold"), (4, -27, -24, "Indigo"), (6, -24, -20, "Purple"),
                           (7, -20, -4, "Indigo"), (8, -4, -2, "Gold"), (6, -2, 14, "Purple"), (7, 14, 15, "Gold"),
                           (5, 15, 22, "Indigo"), (4, 22, 26, "Purple"), (3, 26, 28, "Indigo"), (2, 28, 30, "Gold")):
        octa(g, key, (0, 0), r, z0, z1, edge={"Indigo": "Purple", "Purple": "Indigo"}.get(key))
    dots = ((-4, -4), (4, 1), (-3, 14), (3, -17), (-4, 23))

    def nebula(x, z):  # a wavy seam through two diamonds and a small top diamond, star dots off the seam
        return ((abs(x - 1.6 * math.sin(z / 4.5)) < 1 and -19 < z < 26) or abs(x + 0.5) + abs(z + 11) <= 3.5 or
                abs(x - 1) + abs(z - 7) <= 4.5 or abs(x) + abs(z - 21) <= 2 or
                any(abs(x - dx) < 1 and abs(z - dz) < 1 for dx, dz in dots))
    g.front_paint("Glow", nebula)
    g.front_paint("Glow", lambda x, z: nebula(-x, z), from_front=False)
    R = Euler((math.radians(16), math.radians(-8), 0)).to_matrix()
    for n in range(13):  # chunky asteroid blocks overlapping round a tilted circle, touching the lower gold band
        a = math.tau * n / 13 + 0.2
        c = R @ Vector((9.5 * math.cos(a), 9.5 * math.sin(a), 0)) + Vector((0, 0, -3))
        h = Vector((2.2 + 1.0 * hsh(n, 1), 2.2 + 1.0 * hsh(n, 2), 1.4 + 0.8 * hsh(n, 3)))
        key = ("Rock", "RockD", "RockL")[n % 3]
        box(g, key, c - h, c + h)
        d = Vector((0.6 * h.x * (hsh(n, 4) - 0.5), 0.6 * h.y * (hsh(n, 5) - 0.5), h.z))
        box(g, key, c + d - h * 0.5, c + d + h * 0.5 + Vector((0, 0, 0.8)))
    return p


# ------------------------------------------------------------------------------------------------ build / check / views

def build(name):
    sp = REG[name]
    A.begin()
    p = sp["build"]()
    main, glow, bad = p.faces()
    comps = p.components()
    parts = {name: Shell(main)}
    if glow:
        parts[name + "Glow"] = Shell(glow)
    obs, info = VM.finish_multi(name, parts, False)
    glb = os.path.join(OUT, name + ".glb")
    VM.export_multi(obs, glb, os.path.join(OUT, name + ".blend"))
    sz = info["size"]
    # centres: each object's own bbox centre from the prop origin, Roblox axes = Blender (-x, z, y) (finish_multi, artlib)
    row = {"tris": info["tris"], "size": [sz[0], sz[2], sz[1]], "objects": list(parts), "centres": {k: [c + 0.0 for c in v] for k, v in info["centres"].items()},
           "glow_color": list(sp["glow"]) if glow else None, "section": sp["section"]}
    jp = os.path.join(OUT, "sky_props.json")
    data = json.load(open(jp, encoding="utf-8")) if os.path.exists(jp) else {}
    data[name] = row
    data = {k: data[k] for k in [n for n in REG if n in data] + [n for n in data if n not in REG]}
    with open(jp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    print("BUILT %s tris %s (%s) size %s pieces %d %s bad_normals %d" % (
        name, info["tris"], info["parts"], row["size"], len(comps), [c[0] for c in comps[:1]] + comps[1:6], bad))
    return row


def _load(name):
    """import the exported GLB; returns its mesh objects"""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(OUT, name + ".glb"))
    return [o for o in bpy.data.objects if o not in before and o.type == "MESH"]


def check(name):
    """script check of the exported GLB alone (fresh scene)"""
    A.begin()
    obs = _load(name)
    bpy.context.view_layer.update()
    names = sorted(o.name for o in obs)
    tris = sum(len(p.vertices) - 2 for o in obs for p in o.data.polygons)
    pts = [o.matrix_world @ v.co for o in obs for v in o.data.vertices]
    ctr = [round((min(p[a] for p in pts) + max(p[a] for p in pts)) / 2, 4) for a in range(3)]
    vol = 0.0  # signed volume of the main mesh: > 0 when the faces point outward
    for o in obs:
        if o.name == name:
            M = o.matrix_world
            for poly in o.data.polygons:
                vs = [M @ o.data.vertices[i].co for i in poly.vertices]
                for k in range(1, len(vs) - 1):
                    vol += vs[0].dot(vs[k].cross(vs[k + 1])) / 6.0
    ok = (name in names and set(names) <= {name, name + "Glow"} and len(obs) <= 2 and tris <= MAX_TRIS
          and all(abs(c) <= 0.1 for c in ctr) and vol > 0)
    print("CHECK %s %s objects %s tris %d centre %s volume %.0f" % (name, "PASS" if ok else "FAIL", names, tris, ctr, vol))
    return ok


def views(name, glow):
    """front / 3/4 (yaw -38, tilted 20 toward the camera) / side / top copies of the GLB, back-face culled so a flipped
    face shows as a hole; glow mesh emissive in its JSON colour"""
    S.new_scene()
    S.lights()
    copies = []
    for rot in ((0, 0, 0), (20, 0, -38), (0, 0, -90), (90, 0, 0)):
        obs = _load(name)
        root = bpy.data.objects.new("root", None)
        bpy.context.scene.collection.objects.link(root)
        for o in obs:
            o.parent = root
            o.data.materials.clear()
            if o.name.split(".")[0].endswith("Glow"):
                o.data.materials.append(S.flat_mat(glow, 2.2, "glow"))
            else:
                m = S.vc_mat(o.data.color_attributes[0].name)
                m.use_backface_culling = True
                o.data.materials.append(m)
        root.rotation_mode = "ZYX"
        root.rotation_euler = tuple(math.radians(a) for a in rot)
        copies.append((root, obs))
    bpy.context.view_layer.update()
    ext = []
    for root, obs in copies:
        ps = [o.matrix_world @ v.co for o in obs for v in o.data.vertices]
        ext.append((min(p.x for p in ps), max(p.x for p in ps), min(p.z for p in ps), max(p.z for p in ps)))
    big = max(max(e[1] - e[0], e[3] - e[2]) for e in ext)
    gap, x, labels = big * 0.12, 0.0, []
    zlo = min(e[2] for e in ext)
    for (root, obs), e, lab in zip(copies, ext, ("FRONT", "3/4", "SIDE", "TOP")):
        root.location.x = x - e[0]
        labels.append(S.text(lab, (x + (e[1] - e[0]) / 2, 0, zlo - big * 0.1), big * 0.045))
        x += e[1] - e[0] + gap
    bpy.context.view_layer.update()
    with open(os.path.join(OUT, "sky_props.json"), encoding="utf-8") as f:
        row = json.load(f)[name]
    title = "%s   section %s   %d tris   %s studs (Roblox x, y, z)" % (name, row["section"], row["tris"],
                                                                   " x ".join("%g" % v for v in row["size"]))
    zhi = max(e[3] for e in ext)
    tt = S.text(title, (0, 0, zhi + big * 0.06), big * 0.05, align="LEFT")
    S.frame_camera([o for _, obs in copies for o in obs] + labels + [tt], width_px=2000, pad=big * 0.06)
    bpy.context.scene.camera.data.clip_end = 2000
    bpy.context.scene.camera.location -= Vector(S.cam_axes()[0]) * 300
    os.makedirs(QA, exist_ok=True)
    S.render_to(os.path.join(QA, name + "_views.png"))


def stitch():
    """qa/day3_props/sheet.jpg: every <Name>_views.png present, top to bottom in REG order (all 2000 px wide)"""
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
        raise SystemExit("unknown prop(s) %s; known: %s" % (unknown, list(REG)))
    names = [a for a in args if a in REG] or list(REG)
    os.makedirs(OUT, exist_ok=True)
    for n in names:
        build(n)
    results = {n: check(n) for n in names}
    if "views" in args:
        for n in names:
            views(n, REG[n]["glow"])
        stitch()
    print("SUMMARY", {n: "PASS" if ok else "FAIL" for n, ok in results.items()})
