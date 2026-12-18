"""sky_props (Day 3): stepped stud-voxel corridor props, Thunder Spire (section 3), Starlight Orbit (section 4) and two
mega distant silhouettes; later Mars Magma Core (7), Saturnian Ice Rings (8) and Cyber Mothership (9), three props and a
mega each; Day 17 Event Horizon (10), Mount Olympus (11) and Astral Pantheon (12), four props and a mega each (SignRing
in four zodiac variants); Day 18 Chrono Sanctum (13) and World Tree (14), four props and a mega each. Headless Blender
4.3 only.

  "<blender.exe>" -b --factory-startup -P tools/art/sky_props.py -- [Name ...] [views]

No names = all of them. Writes assets/models/CorridorProps/<Name>.glb + .blend, merges assets/models/CorridorProps/sky_props.json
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


def prop(section, glow, ring=False):
    """ring = a framing-beat ring round the tunnel: build() also writes its fitted clearance (ring_fit)"""
    def deco(fn):
        REG[fn.__name__] = dict(section=section, glow=glow, ring=ring, build=fn)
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
        sizes, where, members = {}, {}, {}
        for n, (g, c) in enumerate(cells):
            r = find(n)
            sizes[r] = sizes.get(r, 0) + 1
            members.setdefault(r, []).append((g, c))
            where.setdefault(r, [round((c[a] + 0.5) * self.grids[g].s, 1) for a in range(3)])
        self.pieces = sorted(members.values(), key=len, reverse=True)  # [(grid index, cell)] per piece, biggest first
        return sorted(((n, where[r]) for r, n in sizes.items()), reverse=True)

    def prune(self, n=6):
        """drop loose pieces of at most n cells (crumbs a crack or carve cut off the body); duck-typed, so section_walls'
        Wall can use it too"""
        P.components(self)
        for piece in self.pieces[1:]:
            if len(piece) <= n:
                for g, c in piece:
                    del self.grids[g].cells[c]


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


# ------------------------------------------------------------------------------------------------ sections 7-9 helpers

N6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))


def worley(p, L, seed):
    """cellular noise (spacing L): distances from p to the nearest two jittered lattice seeds and the nearest one's 0..1 id"""
    c = [math.floor(p[a] / L) for a in range(3)]
    ds = sorted((math.dist(p, ((i + hsh(seed, i, j, k, 1)) * L, (j + hsh(seed, i, j, k, 2)) * L,
                                (k + hsh(seed, i, j, k, 3)) * L)), hsh(seed, i, j, k, 4))
                for i in range(c[0] - 1, c[0] + 2) for j in range(c[1] - 1, c[1] + 2) for k in range(c[2] - 1, c[2] + 2))
    return ds[0][0], ds[1][0], ds[0][1]


def plates(v, L, seed, keys, only=None):
    """tint each Worley plate (spacing L) one of `keys`: faceted rock / ice"""
    for c, k in v.cells.items():
        if only is None or k in only:
            v.cells[c] = keys[int(worley([(c[a] + 0.5) * v.s for a in range(3)], L, seed)[2] * len(keys))]


def sphere(c, R):
    """projection for lava_cracks: onto a sphere round c, so crack borders cut the surface square-on (even width); for an
    island's underside put c above it, so its flat tier undersides never light up whole"""
    return lambda p: tuple(c[a] + (p[a] - c[a]) * R / max(1e-6, math.dist(p, c)) for a in range(3))


def lava_cracks(v, L, w, seed, keys=None, solid=None, proj=None, recess=True):
    """REF-198 cracked crust: surface cells (of `keys`) on a Worley border (d2 - d1 < w, at proj(cell centre)) are cut one
    cell deep and the inner cells that bares turn Glow, so plates stand proud of glowing seams. solid(c): empty cells
    that count as filled (a wall's back plane / floor, never seen). recess=False paints the crack cells themselves
    (small 1-stud rocks: there a one-cell recess breaks the lines into dots)"""
    s, cells = v.s, v.cells
    full = (lambda c: c in cells or (solid is not None and solid(c)))
    surf = {c for c in cells if (keys is None or cells[c] in keys)
            and any(not full((c[0] + d[0], c[1] + d[1], c[2] + d[2])) for d in N6)}
    allsurf = {c for c in cells if any(not full((c[0] + d[0], c[1] + d[1], c[2] + d[2])) for d in N6)}
    crack = set()
    for c in surf:
        q = [(c[a] + 0.5) * s for a in range(3)]
        d1, d2, _ = worley(proj(q) if proj else q, L, seed)
        if d2 - d1 < w:
            crack.add(c)
    if not recess:
        for c in crack:
            cells[c] = "Glow"
        return
    for c in crack:
        del cells[c]
        v.nrm.pop(c, None)
    for c in crack:
        for d in N6:
            nb = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
            if nb in cells and nb not in allsurf:
                cells[nb] = "Glow"


def zfight(faces):
    """same-facing coplanar faces that overlap (z-fighting) among [(corners, colour)]: faces grouped by plane, a pair
    counts when their bounds overlap with area on two axes (exact for axis-aligned quads, a flag for any other plane)"""
    groups = {}
    for f in faces:
        co = [Vector(p) for p in f[0]]
        n = Vector()
        for a, b in zip(co, co[1:] + co[:1]):
            n += a.cross(b)
        if n.length < 1e-9:
            continue
        n.normalize()
        key = (round(n.x, 3), round(n.y, 3), round(n.z, 3), round(n.dot(co[0]), 2))
        groups.setdefault(key, []).append(([min(p[a] for p in co) for a in range(3)], [max(p[a] for p in co) for a in range(3)]))
    bad = 0
    for fs in groups.values():
        for i in range(len(fs)):
            for j in range(i + 1, len(fs)):
                ov = [min(fs[i][1][a], fs[j][1][a]) - max(fs[i][0][a], fs[j][0][a]) for a in range(3)]
                if min(ov) > -1e-4 and sum(o > 1e-3 for o in ov) >= 2:
                    bad += 1
    return bad


def keep_z(v, z0):
    """drop the cells under height z0 (an arch or ring standing on a surface)"""
    v.carve(lambda x, y, z: z < z0)


def merge(v, t, keep=True):
    """copy grid t's cells into v (same cell size); keep = only fill empty cells"""
    for c, k in t.cells.items():
        if keep:
            v.cells.setdefault(c, k)
        else:
            v.cells[c] = k


def lava_stream(v, c, a0, wd, r0, keys=None, z0=-1e9):
    """paint Glow on the cells of v (of `keys`) within arc length wd of the ray at angle a0 from centre c (x, y), from
    radius r0 out and above z0: the top cells make a river, the side and underside cells a lava fall hugging the rock"""
    def on(x, y, z):
        r = math.hypot(x - c[0], y - c[1])
        a = math.atan2(y - c[1], x - c[0])
        return r >= r0 and z > z0 and abs((a - a0 + math.pi) % math.tau - math.pi) * max(r, 1) < wd
    v.paint("Glow", on, only=keys)


def bottoms(v):
    """cells with nothing directly under them"""
    return [c for c in v.cells if (c[0], c[1], c[2] - 1) not in v.cells]


# ------------------------------------------------------------------------------------------------ section 7: Mars Magma Core

MAGMA = {"Rock": (122, 50, 44), "RockL": (150, 66, 50), "RockD": (90, 38, 40), "Basalt": (62, 46, 56),
         "BasaltL": (90, 64, 70), "Ash": (74, 64, 74), "AshL": (100, 86, 94), "Ember": (255, 170, 70)}
MAGMA_ISLE = {"GrassA": "Ash", "GrassB": "AshL", "DirtA": "Rock", "DirtB": "RockD", "DirtC": "RockL",
              "RockA": "Basalt", "RockB": "BasaltL"}


@prop(7, (255, 120, 40))
def MagmaBoulder():
    """REF-198 floating volcanic boulder: a lumpy red-basalt rock with four smaller boulders fused to it, its crust split
    into plates by glowing lava cracks"""
    p = P(MAGMA)
    g = p.grid(1.0)
    blobs = (((0, 0, 0), (7.5, 7.0, 6.6), "Rock"), ((6.2, -3.2, 3.6), (3.6, 3.4, 3.2), "RockL"),
             ((-6.6, 2.4, -2.6), (3.4, 3.2, 3.2), "RockD"), ((1.8, 4.6, -5.4), (3.0, 3.0, 2.6), "Rock"),
             ((-3.0, -5.0, 4.4), (2.6, 2.4, 2.4), "RockL"))
    for c, r, key in blobs:
        t = X.Vox(1.0, {})
        t.ell(key, c, r, flat=True)
        merge(g, t)

    def proj(q):  # onto a sphere round the blob the cell belongs to (each blob its own plates)
        c, r, _ = min(blobs, key=lambda b: sum(((q[a] - b[0][a]) / b[1][a]) ** 2 for a in range(3)))
        return sphere([20 * c[a] for a in range(3)], 8)([q[a] + 19 * c[a] for a in range(3)])
    lava_cracks(g, 7.0, 0.5, seed=8, proj=proj, recess=False)
    p.prune()
    return p


@prop(7, (255, 120, 40))
def LavaSpire():
    """basalt column cluster on a floating rock foot: five stepped hexagonal columns of mixed height cracked by glowing
    lava seams, a molten crown on the tallest and lava pooled on two short tops"""
    p = P(MAGMA)
    f = p.grid(1.0)
    for z0, z1, r, cx in ((-2, 0, 6.5, 0), (-3, -2, 5.5, 0.5), (-5, -3, 4.2, 1), (-6, -5, 2.8, 1.5), (-7, -6, 1.4, 2)):
        octa(f, "RockD", (cx, 0), r, z0, z1, k=0.6)
    lava_cracks(f, 4.5, 0.6, seed=17, proj=sphere((0.8, 0, 3), 9))
    g = p.grid(0.5)
    cols = ((0, 0, 2.4, 26), (3.6, 1.4, 1.9, 18), (-3.2, 1.8, 2.0, 14.5), (1.2, -3.4, 1.8, 11), (-2.6, -2.6, 1.6, 8))
    for n, (x, y, r, h) in enumerate(cols):
        octa(g, "Basalt" if n % 2 == 0 else "BasaltL", (x, y), r, 0, h, k=0.55)
    for n, (x, y, r, h) in enumerate(cols):  # broken glowing joint rings round every column
        for zj in (round(h * 0.36 * 2) / 2 + 0.25, round(h * 0.72 * 2) / 2 + 0.25):
            g.paint("Glow", lambda px, py, pz, x=x, y=y, r=r, zj=zj, n=n: abs(pz - zj) < 0.1 and
                    math.hypot(px - x, py - y) > r - 0.8 and hsh(n, int(zj * 4), math.floor(math.atan2(py - y, px - x) * 1.3) + 9) < 0.7,
                    only=["Basalt", "BasaltL"])
    for x, y, r, h in cols[3:]:  # lava pools on the two short tops
        g.paint("Glow", lambda px, py, pz: pz > h - 0.5 and math.hypot(px - x, py - y) < r - 0.6)
    g.paint("Glow", lambda x, y, z: z > 24.5)  # molten crown
    octa(g, "Glow", (0, 0), 1.2, 26, 27.5, k=0.55)
    p.prune()
    return p


@prop(7, (255, 120, 40))
def MagmaIsle():
    """floating volcanic island: ash-crusted rock with a stepped cone volcano (glowing crater), a lava river from its
    flank across the top and over the rim as a lava fall, cracked glowing underside"""
    p = P(MAGMA)
    isl = p.grid(2.0, isle(17, 2.0, 16, seed=21, divots=7, points=5, lobes=3))
    p.rename(isl, MAGMA_ISLE)
    plates(isl, 7.0, 22, ("Rock", "RockL", "RockD"), only={"Rock", "RockD", "RockL"})
    lava_cracks(isl, 9.0, 0.9, seed=23, keys={"Rock", "RockD", "RockL", "Basalt", "BasaltL"}, proj=sphere((0, 0, 8), 20))
    c = p.grid(1.0)
    cx, cy = -3.0, 2.0
    for n, r in enumerate((8.5, 7.5, 6.5, 5.5, 4.5, 4.0)):
        octa(c, "Basalt" if n % 2 else "BasaltL", (cx, cy), r, 1.5 * n, 1.5 * (n + 1), k=0.5)
    c.carve(lambda x, y, z: z > 6 and math.hypot(x - cx, y - cy) < 2.4)  # crater
    c.paint("Glow", lambda x, y, z: 5 < z < 7 and math.hypot(x - cx, y - cy) < 2.9)
    # one lava stream toward the front-right: down the cone flank, across the top, over the rim and down the side
    lava_stream(c, (cx, cy), -0.75, 1.3, 2.0)
    lava_stream(isl, (cx, cy), -0.75, 1.2, 8.0, z0=-9)  # the fall dies out halfway down
    p.prune()
    return p


@prop("mega", (255, 120, 40))
def VolcanoMega():
    """giant floating volcano: a 4-stud-cell rock island under a stepped octagon cone with a glowing crater lake, three
    lava rivers running down the cone and over the rim as lava falls, lava cracks glowing over the underside"""
    p = P(MAGMA)
    isl = p.grid(4.0, isle(30, 4.0, 30, seed=41, divots=8, points=6, lobes=3))
    p.rename(isl, MAGMA_ISLE)
    plates(isl, 12.0, 42, ("Rock", "RockL", "RockD"), only={"Rock", "RockD", "RockL"})
    lava_cracks(isl, 14.0, 2.2, seed=43, keys={"Rock", "RockD", "RockL", "Basalt", "BasaltL"}, proj=sphere((0, 0, 12), 34))
    c = p.grid(2.0)
    for n, r in enumerate((21, 18, 15, 12.5, 10.5, 9, 8)):
        octa(c, ("Basalt", "BasaltL", "Ash")[n % 3], (0, 0), r, 4 * n, 4 * (n + 1), k=0.5)
    c.carve(lambda x, y, z: z > 22 and math.hypot(x, y) < 5)
    c.paint("Glow", lambda x, y, z: 20 < z < 24 and math.hypot(x, y) < 6)
    for a0 in (-1.9, -0.4, 1.3):  # three lava streams, the first toward the front-left
        lava_stream(c, (0, 0), a0, 2.2, 4.0)
        lava_stream(isl, (0, 0), a0, 3.0, 19.0)
    p.prune(12)
    return p


# ------------------------------------------------------------------------------------------------ section 8: Saturnian Ice Rings

ICE = {"Ice": (140, 206, 244), "IceL": (196, 234, 255), "IceD": (92, 150, 220), "Frost": (230, 244, 255),
       "Snow": (246, 250, 255), "Deep": (70, 108, 196), "Gold": (255, 204, 84), "GoldD": (226, 162, 60)}
ICE_ISLE = {"GrassA": "Snow", "GrassB": "Frost", "DirtA": "Ice", "DirtB": "IceD", "DirtC": "IceL",
            "RockA": "Deep", "RockB": "IceD"}


@prop(8, (120, 225, 255))
def RingHighway():
    """REF-201 icy ring highway: an upright broad ice ring (axis = front / back) with two raised gold rails, a glowing
    cyan lane between them, a frosted jagged outer edge and icicles hanging off its lowest arc"""
    p = P(ICE)
    g = p.grid(1.0)
    S = 1.3  # stud size of a cell (radii in studs, thickness in cells)

    def outer(x, z):
        return 24.5 + 1.8 * hsh(int(math.atan2(z, x) * 3.5 + 40), 3)

    def ring_cell(x, y, z):
        r = math.hypot(x, z)
        if r < 15.5 or r > outer(x, z):
            return None
        if r < 17.5 or 20.5 <= r < 22:
            return "Gold" if abs(y) <= 2.5 else None
        return ("Glow" if 18.2 <= r < 20 and abs(y) > 1 else "IceL" if r >= 22 else "Ice") if abs(y) <= 2 else None
    for i in range(-22, 22):
        for j in range(-4, 4):
            for k in range(-22, 22):
                key = ring_cell((i + 0.5) * S, j + 0.5, (k + 0.5) * S)
                if key:
                    g.cells[(i, j, k)] = key
    for a in (-2.3, -1.75, -1.25, -0.75):  # icicles off the lowest arc (cell units)
        x, z = 23 / S * math.cos(a), 23 / S * math.sin(a)
        g.cap("IceL", (x, 0, z), (x * 1.04, 0, z - 3.5 - 2 * hsh(int(a * 10), 5)), 1.2, 0.5, flat=True)
    g.s = S
    p.prune()
    return p


@prop(8, (120, 225, 255))
def FrozenComet():
    """REF-202 frozen comet: a faceted blue ice head (frost-veined plates, a few jutting shards) trailing a glowing cyan
    core streak and two frosted streamers behind it (+Y)"""
    p = P(ICE)
    g = p.grid(1.0)
    g.ell("Ice", (0, 0, 0), (4.8, 4.6, 4.4), flat=True)
    plates(g, 4.0, 52, ("Ice", "IceL", "Ice"))
    t = X.Vox(1.0, {})  # the glowing tail: a flame cone flaring past the head's back, then tapering to a point
    t.cap("Glow", (0, 1.5, 0), (0, 5, 0), 4.2, 4.6, flat=True)
    t.cap("Glow", (0, 5, 0), (0, 25, 0), 4.6, 0.6, flat=True)
    merge(g, t)
    for dx, dz, key in ((-4.6, 3.0, "IceL"), (4.4, -2.6, "Frost")):
        t = X.Vox(1.0, {})
        t.cap(key, (dx * 0.5, 3.0, dz * 0.5), (dx, 18, dz), 1.6, 0.6, flat=True)
        merge(g, t)
    p.prune()
    return p


@prop(8, (120, 225, 255))
def FrostIsle():
    """frozen floating island: snow and frost slab over a stepped blue ice body, glowing-tipped ice crystal spires, a
    gold ring arch half sunk in the snow and icicles under the rim"""
    p = P(ICE)
    isl = p.grid(2.0, isle(17, 2.0, 15, seed=33, divots=7, points=5, lobes=3))
    p.rename(isl, ICE_ISLE)
    c = p.grid(0.5)
    for x, y, h, r, lean, key, edge in ((3, 3, 16, 3.0, (0.25, 0.15), "Ice", "IceL"),
                                        (8, -2, 10, 2.2, (0.6, -0.2), "IceL", "Ice"),
                                        (-2, 7, 9, 2.0, (-0.5, 0.35), "Ice", "IceL"),
                                        (-6, -5, 6, 1.6, (-0.3, -0.4), "IceL", "Ice")):
        spire(c, key, edge, x, y, 0, h, r, lean)
    ring(c, "Gold", (-6, 1, 0), 5.5, 7.0, 0.75, rot=(90, 0, 25))
    keep_z(c, 0)
    ic = p.grid(1.0)
    for n, (i, j, k) in enumerate(sorted(bottoms(isl))):  # icicles under a few of the lowest-but-one ledges
        if hsh(i, j, k, 61) < 0.08 and k > -6:
            x, y, z = (i + 0.5) * 2, (j + 0.5) * 2, k * 2
            ic.cap("IceL" if n % 2 else "Frost", (x, y, z - 0.5), (x, y, z - 3.5 - 2 * hsh(i, j, 62)), 0.9, 0.3, flat=True)
    p.prune()
    return p


@prop("mega", (120, 225, 255))
def SaturnGiant():
    """ringed ice giant (REF-201): a cream-gold banded planet with frost poles inside a broad tilted ice ring (dim
    inner band, gold lane, glowing cyan lane, frosted jagged edge) carrying two frozen moonlets"""
    p = P({**ICE, "PlanetA": (255, 226, 160), "PlanetB": (240, 196, 124), "PlanetC": (255, 242, 208)})
    g = p.grid(2.0)
    rot = (20, -12, 0)
    ring(g, "IceD", (0, 0, 0), 10, 27.5, 1.2, rot)
    R = Euler(tuple(math.radians(a) for a in rot)).to_matrix()
    Ri = R.transposed()
    rl = lambda x, y, z: (Ri @ Vector((x, y, z))).xy.length  # noqa: E731
    g.paint("Gold", lambda x, y, z: 15 < rl(x, y, z) <= 17.5, only=["IceD"])
    g.paint("Ice", lambda x, y, z: 17.5 < rl(x, y, z), only=["IceD"])
    g.paint("Glow", lambda x, y, z: 19.5 < rl(x, y, z) <= 22, only=["Ice"])
    g.paint("IceL", lambda x, y, z: 24 < rl(x, y, z), only=["Ice"])
    ang = lambda x, y, z: math.atan2(*reversed((Ri @ Vector((x, y, z))).xy))  # noqa: E731
    g.carve(lambda x, y, z: rl(x, y, z) > 25 and hsh(math.floor(ang(x, y, z) * 5) + 40, 71) < 0.45)  # notched frost edge
    t = X.Vox(2.0, {})
    t.ell("PlanetA", (0, 0, 0), (13, 13, 13), flat=True)
    t.paint("PlanetB", lambda x, y, z: math.floor((z + 1) / 4) % 2 == 1)
    t.paint("PlanetC", lambda x, y, z: abs(z) > 7 and abs(z) <= 10)
    t.paint("Frost", lambda x, y, z: abs(z) > 10)
    merge(g, t, keep=False)
    for a, rr in ((-0.9, 3.4), (2.3, 2.8)):
        mc = R @ Vector((23 * math.cos(a), 23 * math.sin(a), 0.5))
        t = X.Vox(2.0, {})
        t.ell("Frost", mc, (rr, rr, rr), flat=True)
        t.paint("IceL", lambda x, y, z: hsh(int(x * 2), int(y * 2), int(z * 2)) < 0.3)
        merge(g, t, keep=False)
    p.prune()
    return p


# ------------------------------------------------------------------------------------------------ section 9: Cyber Mothership

CYBER = {"Plate": (156, 160, 206), "PlateL": (196, 200, 236), "PlateD": (112, 114, 166), "Hull": (78, 76, 124),
         "HullD": (52, 50, 90), "Violet": (164, 96, 255), "VioletD": (116, 66, 214), "Dome": (200, 168, 255)}


def disc(v, key, r, z0, z1, c=(0, 0)):
    v.cyl(key, (c[0], c[1], 0), r, z0, z1, flat=True)


@prop(9, (90, 255, 150))
def BeamRing():
    """REF-204 floating UFO beam ring: an upright neon green torus (axis = front / back) with a violet core stripe on
    both faces and four violet-grey tech clamps"""
    p = P(CYBER)
    g = p.grid(1.0)
    S = 1.25  # stud size of a cell (radii in studs, thickness in cells)
    for i in range(-18, 18):
        for j in range(-4, 4):
            for k in range(-18, 18):
                x, y, z = i + 0.5, j + 0.5, k + 0.5
                r = math.hypot(x, z) * S
                if ((r - 17) / 3.0) ** 2 + (y / 2.6) ** 2 <= 1:
                    g.cells[(i, j, k)] = "Violet" if abs(r - 17) < 1.0 and abs(y) > 1 else "Glow"
    for sx, sz in ((1, 0), (-1, 0), (0, 1), (0, -1)):  # clamps (cell units)
        cx, cz = 13.6 * sx, 13.6 * sz
        hx, hz = (3.2, 1.0) if sx else (1.0, 3.2)
        box(g, "Hull", (cx - hx, -3.5, cz - hz), (cx + hx, 3.5, cz + hz))
        box(g, "PlateL", (cx - hx + 1, -4.5, cz - hz + 1), (cx + hx - 1, 4.5, cz + hz - 1))
    g.s = S
    return p


@prop(9, (90, 255, 150))
def UfoSaucer():
    """REF-204 UFO: stepped lavender saucer (violet trim, glowing rim lights), a violet glass dome, a green emitter and a
    short stepped tractor beam cone under it"""
    p = P(CYBER)
    g = p.grid(0.5)
    disc(g, "PlateL", 7.5, -0.5, 0.5)
    disc(g, "Plate", 6.5, 0.5, 1.5)
    disc(g, "Hull", 5.0, 1.5, 2.5)
    g.ell("Dome", (0, 0, 2.5), (3.4, 3.4, 3.2), flat=True)
    disc(g, "Hull", 6.5, -1.5, -0.5)
    disc(g, "HullD", 4.5, -2.5, -1.5)
    disc(g, "Glow", 2.5, -3.0, -2.5)
    g.paint("Violet", lambda x, y, z: 1.5 < z < 2.5 and math.hypot(x, y) > 4.4, only=["Hull"])
    g.paint("Glow", lambda x, y, z: abs(z) < 0.5 and math.hypot(x, y) > 6.9 and
            math.floor((math.atan2(y, x) / math.tau) * 24) % 3 == 0, only=["PlateL"])
    for n in range(5):  # the beam: a stepped cone of glow layers widening downward
        disc(g, "Glow", 2.0 + 0.55 * n, -3.0 - 1.6 * (n + 1), -3.0 - 1.6 * n)
    return p


@prop(9, (90, 255, 150))
def TechPlate():
    """REF-204 floating tech plate island: a chamfered lavender slab of raised panels (dark seams, green circuit traces,
    glowing edge dashes) on a stepped hull keel with a thruster, a light tower, a dish mast and a violet vent block"""
    p = P(CYBER)
    g = p.grid(0.5)
    g._fill("Plate", (-13, -9, -1), (13, 9, 1), lambda x, y, z: abs(x) / 13 + abs(y) / 9 <= 1.72 and -1 <= z <= 1, None)
    for x0, x1 in ((-12, -0.5), (0.5, 12)):
        for y0, y1 in ((-8, -0.5), (0.5, 8)):
            g._fill("PlateL", (x0, y0, 1), (x1, y1, 2), lambda x, y, z, x0=x0, x1=x1, y0=y0, y1=y1:
                    x0 <= x <= x1 and y0 <= y <= y1 and abs(x) / 13 + abs(y) / 9 <= 1.6 and 1 <= z <= 2, None)
    g.paint("Glow", lambda x, y, z: abs(z) < 0.5 and (abs(x) > 12.5 or abs(y) > 8.5 or abs(x) / 13 + abs(y) / 9 > 1.62)
            and math.floor((x + y) / 1.5) % 3 == 0, only=["Plate"])

    def trace(x, y):  # Manhattan circuit lines with corner turns on the four panels
        ax, ay = abs(x), abs(y)
        return ((abs(ay - 4.5) < 0.5 and 2 < ax < 8) or (abs(ax - 8) < 0.5 and 2 < ay < 4.5) or
                (abs(ax - 3.5) < 0.5 and 4.5 < ay < 7) or (abs(ay - 2) < 0.5 and 8 < ax < 11))
    g.paint("Glow", lambda x, y, z: 1.5 < z < 2 and trace(x, y), only=["PlateL"])
    box(g, "Hull", (-9, -5, -3), (9, 5, -1))
    box(g, "HullD", (-5, -3, -5), (5, 3, -3))
    octa(g, "Glow", (0, 0), 1.6, -6, -5)
    box(g, "Hull", (-9, 2.5, 2), (-6, 5.5, 8))  # light tower
    box(g, "PlateD", (-9.5, 2, 8), (-5.5, 6, 9))
    box(g, "Glow", (-8, 3.5, 9), (-7, 4.5, 10))
    box(g, "PlateD", (6.5, -4.5, 2), (7.5, -3.5, 6))  # dish mast
    ring(g, "PlateL", (7, -4, 6.75), 0, 2.6, 0.5, rot=(30, 0, 0))
    box(g, "Glow", (6.5, -4.5, 6.5), (7.5, -3.5, 7.5))
    box(g, "PlateD", (3, 3, 2), (8, 6.5, 4))  # vent block
    g.paint("Violet", lambda x, y, z: 3 < z < 3.5, only=["PlateD"])
    return p


@prop("mega", (90, 255, 150))
def Mothership():
    """REF-204 mothership: a huge stepped lavender saucer (violet trim ring, glowing rim windows), a violet glass dome
    with antenna masts, a dark stepped underside with a green emitter ring and a long stepped tractor beam"""
    p = P(CYBER)
    g = p.grid(2.0)
    disc(g, "PlateL", 24, -2, 2)
    disc(g, "Plate", 21, 2, 4)
    disc(g, "Hull", 16, 4, 6)
    disc(g, "Plate", 11, 6, 8)
    g.ell("Dome", (0, 0, 8), (8, 8, 8), flat=True)
    disc(g, "Hull", 21, -4, -2)
    disc(g, "HullD", 16, -6, -4)
    disc(g, "Hull", 10, -8, -6)
    g.paint("Violet", lambda x, y, z: 4 < z < 6 and math.hypot(x, y) > 14, only=["Hull"])
    g.paint("Glow", lambda x, y, z: abs(z) < 2 and math.hypot(x, y) > 22.5 and
            math.floor((math.atan2(y, x) / math.tau) * 28) % 2 == 0, only=["PlateL"])
    g.paint("Glow", lambda x, y, z: -6 < z < -4 and math.hypot(x, y) > 14, only=["HullD"])
    # halo: a neon beam ring round the hull (violet core stripe) on four spokes
    for i in range(-18, 18):
        for j in range(-18, 18):
            for k in range(-2, 2):
                x, y, z = (i + 0.5) * 2, (j + 0.5) * 2, (k + 0.5) * 2
                r = math.hypot(x, y)
                if 30 <= r <= 36 and abs(z) < 2:
                    g.cells[(i, j, k)] = "Violet" if 32 < r < 34 else "Glow"
    for a in (0.4, 0.4 + math.pi / 2, 0.4 + math.pi, 0.4 + 3 * math.pi / 2):
        for t in range(22, 32, 1):
            x, y = t * math.cos(a), t * math.sin(a)
            box(g, "PlateD", (x - 1.5, y - 1.5, -1), (x + 1.5, y + 1.5, 1))
    for a in (0.4 + math.pi / 4, 0.4 + 5 * math.pi / 4):  # two antenna towers
        x, y = 12 * math.cos(a), 12 * math.sin(a)
        box(g, "PlateD", (x - 1, y - 1, 6), (x + 1, y + 1, 20))
        box(g, "Glow", (x - 1, y - 1, 20), (x + 1, y + 1, 22))
    for n in range(6):
        disc(g, "Glow", 4 + 1.3 * n, -8 - 4 * (n + 1), -8 - 4 * n)
    return p


# ------------------------------------------------------------------------------------------------ sections 10-12 helpers

BEAT_CLEAR = 112.0  # doc 1.2 / risk 9: a beat ring's clear radius must pass the window corner (108.5) and 109; 3 of margin


def oval(v, key, a, b, w, y0, y1, roll=0.0):
    """upright elliptic band round the front / back axis (Blender Y): outer semi-axes a (x) by b (z), band w, turned
    `roll` degrees about Y"""
    cr, sr = math.cos(math.radians(roll)), math.sin(math.radians(roll))

    def inside(x, y, z):
        u, t = x * cr + z * sr, z * cr - x * sr
        return y0 <= y <= y1 and (u / a) ** 2 + (t / b) ** 2 <= 1 < (u / (a - w)) ** 2 + (t / (b - w)) ** 2
    m = max(a, b)
    v._fill(key, (-m, y0, -m), (m, y1, m), inside, None)


def path(v, keys, pts, r0, r1):
    """tapered stroke of capsules through pts, radius r0 -> r1; keys = one key or one per segment"""
    n = len(pts) - 1
    for i in range(n):
        v.cap(keys if isinstance(keys, str) else keys[i], pts[i], pts[i + 1], r0 + (r1 - r0) * i / n,
              r0 + (r1 - r0) * (i + 1) / n, flat=True)


def seg_d(x, y, a, b):
    """distance from (x, y) to the segment a-b in a plane"""
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((x - a[0]) * dx + (y - a[1]) * dy) / max(dx * dx + dy * dy, 1e-9)))
    return math.hypot(x - a[0] - t * dx, y - a[1] - t * dy)


def clip(v, t):
    """carve the cells of grid v whose centres fall inside grid t's cells (v's cell size divides t's, same lattice): then
    no face of v lies on a face of t facing the same way (no z-fighting where the two grids meet)"""
    S = t.s
    v.carve(lambda x, y, z: (math.floor(x / S), math.floor(y / S), math.floor(z / S)) in t.cells)


def ring_fit(p):
    """meshProp(m, name, cf, r) scales the largest bbox size to 2r. At that fit the clear radius round the authoring axis
    (Blender Y through x = z = 0) is inner_ratio * r, the axis sits axis * r from the pivot (Roblox model axes: pivot the
    model at frame * CFrame.new(-axis * r) to centre the ring on the tunnel), and beat_r is the smallest whole r whose
    clear radius reaches BEAT_CLEAR"""
    lo, hi, inner = [1e9] * 3, [-1e9] * 3, 1e9
    for v in p.grids:
        s = v.s
        for c in v.cells:
            b = [c[a] * s for a in range(3)]
            for a in range(3):
                lo[a], hi[a] = min(lo[a], b[a]), max(hi[a], b[a] + s)
            inner = min(inner, math.hypot(max(b[0], 0, -b[0] - s), max(b[2], 0, -b[2] - s)))
    half = max(hi[a] - lo[a] for a in range(3)) / 2
    cx, cz = (lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2
    return {"inner_ratio": round(inner / half, 4), "axis": [round(cx / half, 4), round(-cz / half, 4), 0.0],
            "beat_r": math.ceil(BEAT_CLEAR * half / inner)}


# ------------------------------------------------------------------------------------------------ section 10: Event Horizon

HORIZON = {"Rock": (78, 60, 100), "RockL": (104, 82, 130), "RockD": (52, 40, 74), "Gold": (255, 184, 64),
           "GoldD": (196, 132, 56), "White": (255, 236, 200), "Amber": (255, 150, 60), "Red": (214, 70, 74),
           "Plum": (140, 50, 124), "Void": [(6, 4, 12), (8, 6, 16), (12, 9, 22), (24, 18, 40)], "Hull": (78, 76, 124), "HullD": (52, 50, 90),
           "HullL": (104, 100, 156), "Tube": (64, 150, 100), "Violet": (150, 90, 255)}


@prop(10, (255, 196, 96), ring=True)
def LensRing():
    """a thin gold ring of light pulled into an oval (Glow) and, just behind it, a fainter dull-gold lensed echo: the same
    oval turned 64 degrees, crossing the front ring four times and touching it there; the centre stays open (dark sky)"""
    p = P(HORIZON)
    g = p.grid(1.0)
    oval(g, "Glow", 22, 19, 2, -1, 1)
    oval(g, "GoldD", 22, 19, 1.6, 1, 2, roll=64)
    return p


@prop(10, (255, 170, 70))
def StretchRock():
    """an asteroid drawn out by tidal pull into a long teardrop: a lumpy round head tapering into a tail that bends up and
    away, its crust split lengthwise into long plates by glowing amber cracks along the stretch"""
    p = P(HORIZON)
    g = p.grid(1.0)
    g.ell("Rock", (-8, 0, 0), (6.2, 5.8, 5.6), flat=True)
    g.ell("RockL", (-10, -2.2, 2.6), (3.2, 3.0, 2.8), flat=True)
    g.ell("RockD", (-5.5, 2.6, -2.8), (3.0, 2.8, 2.6), flat=True)
    path(g, "Rock", ((-8, 0, 0), (-1, 0.5, 0.7), (6, 0.8, 1.8), (12, 1.0, 3.1), (16.5, 1.1, 4.4)), 5.8, 0.8)
    stretch = lambda q: (q[0] * 0.15, q[1], q[2])  # noqa: E731  long Worley cells: their borders run along the stretch
    for c in g.cells:  # plate tones on the same stretched cells the cracks outline
        g.cells[c] = ("Rock", "RockL", "RockD")[int(worley(stretch([c[a] + 0.5 for a in range(3)]), 5.0, 82)[2] * 3)]
    lava_cracks(g, 5.0, 0.32, seed=82, proj=stretch, recess=False)
    p.prune()
    return p


@prop(10, (255, 170, 70))
def WreckShard():
    """a torn plate of mothership hull in section 9's dark violet metal: a bowed slab with a jagged torn outline, light and
    dark panels split by seams, two punched holes, three ribs behind it with bent stringers out of the torn edges, a torn
    conduit, and a light strip whose green tubes have died (dull green) while its last run still burns amber (Glow)"""
    p = P(HORIZON)
    g = p.grid(0.75)
    rim = ((-16, -7), (-11, -10.5), (-6, -9), (-2, -11.5), (3, -9.5), (7, -11), (12, -8), (15.5, -9.5), (14, -4),
           (16.5, 1), (13.5, 4), (15, 8), (10, 10.5), (6, 9), (1, 11.5), (-3, 9.5), (-8, 11), (-12, 8), (-16.5, 9.5),
           (-14, 4), (-17, -1), (-14.5, -4))
    bow = lambda x: 0.012 * x * x - 1.5  # noqa: E731  front face (-Y): the torn edges curl back
    g._fill("Hull", (-17, -2, -12), (17, 3, 12), lambda x, y, z: pip(x, z, rim) and bow(x) <= y <= bow(x) + 1.5, None)
    g.paint("HullL", lambda x, y, z: (math.floor((x + 18) / 7) + math.floor((z + 12) / 6.5)) % 2 == 0)
    g.paint("HullD", lambda x, y, z: (x + 18) % 7 < 0.75 or (z + 12) % 6.5 < 0.75)
    g.carve(lambda x, y, z: ((x + 6) / 2.4) ** 2 + ((z - 4) / 1.8) ** 2 < 1 or ((x - 8) / 1.6) ** 2 + ((z + 5) / 2) ** 2 < 1)
    g.paint("HullD", lambda x, y, z: -2.25 < z < 1.5)  # the light strip's dark band

    def tube(x, y, z):
        return -1.5 < z < 0.75 and (x + 18) % 3 < 2.1 and y < bow(x) + 0.75
    dead = lambda x: x < -6 or (x < 1 and math.floor((x + 18) / 3) % 2 == 0)  # noqa: E731
    g.paint("Tube", lambda x, y, z: tube(x, y, z) and dead(x))
    g.paint("Glow", lambda x, y, z: tube(x, y, z) and not dead(x))
    for x in (-9, 0, 9):  # ribs behind the plate
        g._fill("HullD", (x - 1, 0, -12), (x + 1, 5, 12), lambda px, py, pz, x=x: abs(px - x) <= 0.75 and pip(px, pz, rim)
                and bow(px) + 1.5 < py <= bow(px) + 3, None)
    path(g, "HullD", ((0, 0.8, 10.5), (0.6, 2.2, 13), (2.2, 3.6, 14.5)), 0.8, 0.6)  # bent stringers out of the tear
    path(g, "HullD", ((-9, 1.7, -9.5), (-9.8, 2.6, -12), (-11.5, 3.6, -13)), 0.8, 0.6)
    path(g, "Violet", ((-14.5, 2.1, 2), (-18, 2.6, 2.6), (-19.5, 3.6, 4)), 0.6, 0.45)  # a torn conduit
    p.prune()
    return p


@prop(10, (255, 236, 180))
def PhotonOrb():
    """a small white-gold orb of light (Glow) with a short streak swept round behind it along its orbit, fading from white
    through gold and amber to ultraviolet at the tip"""
    p = P(HORIZON)
    g = p.grid(0.5)
    g.ell("Glow", (0, 0, 0), (3.6, 3.6, 3.6), flat=True)
    R = 11.0
    pts = [(-R + R * math.cos(-0.22 * i), 0.3 * R * math.sin(-0.22 * i), R * math.sin(-0.22 * i)) for i in range(10)]
    path(g, ("Glow", "Glow", "White", "White", "Gold", "Gold", "Amber", "Amber", "Violet"), pts, 1.9, 0.3)
    return p


@prop("mega", (255, 226, 160))
def BlackHoleMega():
    """the black hole: a black ball (main mesh, not Neon) at the heart of a broad flat accretion disc tilted toward the
    viewer, white-gold Glow at its inner edge cooling through gold, amber and red to red-violet at a ragged rim in
    swirling bands, and a thin ring of white-gold light (the lensed far side of the disc) arcing over the top of the ball"""
    p = P(HORIZON)
    g = p.grid(2.0)
    rot = (14, 0, 0)
    ring(g, "Plum", (0, 0, 0), 12.5, 33, 1.3, rot)  # 1.3: at 1.2 a 14-degree tilt leaves 2-stud columns joined by edges only
    Ri = Euler(tuple(math.radians(a) for a in rot)).to_matrix().transposed()
    loc = lambda x, y, z: (Ri @ Vector((x, y, z))).xy  # noqa: E731

    def band(x, y, z):  # disc radius pushed in and out along two swirling arms
        q = loc(x, y, z)
        return q.length + 2.0 * math.sin(2 * math.atan2(q.y, q.x) + q.length * 0.22)
    for lim, key in ((15.5, "Glow"), (19, "Gold"), (23, "Amber"), (27.5, "Red")):
        g.paint(key, lambda x, y, z, lim=lim: band(x, y, z) < lim, only=["Plum"])
    g.carve(lambda x, y, z: loc(x, y, z).length > 30 and hsh(math.floor(math.atan2(loc(x, y, z).y, loc(x, y, z).x) * 5) + 40, 91) < 0.45)
    g.ell("Void", (0, 0, 0), (12, 12, 12), flat=True)
    a = p.grid(1.0)
    oval(a, "Glow", 19.5, 19.5, 1.8, -1, 1)
    a.carve(lambda x, y, z: z < -1)
    p.prune(12)
    return p


# ------------------------------------------------------------------------------------------------ section 11: Mount Olympus

OLYMPUS = {"Marble": (244, 240, 230), "MarbleD": (210, 202, 190), "Stone": (226, 214, 194), "StoneD": (194, 180, 160),
           "StoneL": (238, 232, 218), "Gold": (255, 206, 70), "GoldD": (226, 162, 52), "Cypress": (46, 96, 60),
           "CypressD": (32, 72, 46), "Bark": (120, 88, 66), "Laurel": (190, 220, 90), "LaurelD": (120, 164, 62),
           "Cloud": (255, 232, 190), "CloudD": (246, 206, 150), "Snow": (250, 250, 255)}
OLYMPUS_ISLE = {"GrassA": "Marble", "GrassB": "StoneL", "DirtA": "Stone", "DirtB": "StoneD", "DirtC": "Stone",
                "RockA": "StoneD", "RockB": "MarbleD"}


@prop(11, None)
def TempleIsle():
    """a chunk of pale rock (marble top, warm stone body) carrying a small round temple: a three-step stylobate, ten
    marble columns round a cella with a gold door, a gold-banded entablature ring and a stepped gold dome with a finial;
    and one dark cypress"""
    p = P(OLYMPUS)
    isl = p.grid(2.0, isle(20, 2.0, 15, seed=51, divots=7, points=5, lobes=3))
    p.rename(isl, OLYMPUS_ISLE)
    b = p.grid(1.0)  # the temple body in 1-stud cells (0.5 cost ~2,400 tris), its columns and the cypress in 0.5
    cx, cy = -3.0, 1.0
    for r, z0, key in ((9.2, 0, "MarbleD"), (8.2, 1, "Marble"), (7.4, 2, "MarbleD")):
        disc(b, key, r, z0 + 0.5, z0 + 0.5, (cx, cy))
    disc(b, "MarbleD", 4.6, 3.5, 8.5, (cx, cy))  # cella
    b.paint("Gold", lambda x, y, z: y < cy - 3 and abs(x - cx) < 1 and 3 < z < 6, only=["MarbleD"])  # door (not the steps)
    disc(b, "Marble", 7.4, 9.5, 10.5, (cx, cy))
    b.paint("Gold", lambda x, y, z: z > 10 and math.hypot(x - cx, y - cy) > 6.3)
    for r, z0, key in ((6.6, 11, "Gold"), (5.6, 12, "GoldD"), (4.4, 13, "Gold"), (2.9, 14, "GoldD"), (1.5, 15, "Gold")):
        disc(b, key, r, z0 + 0.5, z0 + 0.5, (cx, cy))
    box(b, "Gold", (cx - 0.5, cy - 0.5, 16.5), (cx + 0.5, cy + 0.5, 17.5))
    t = p.grid(0.5)
    for n in range(10):  # columns every 36 degrees, so the door (-90) sits between two
        a = math.tau * n / 10
        octa(t, "Marble", (cx + 6.25 * math.cos(a), cy + 6.25 * math.sin(a)), 0.75, 3.25, 8.75, k=0.5)
    x, y, z = 9.0, -5.0, 2.0  # the cypress: a trunk stub under a dark stepped flame
    box(t, "Bark", (x - 0.5, y - 0.5, -0.5), (x + 0.5, y + 0.5, z))
    for n, (r, h) in enumerate(((2.2, 3), (2.5, 4), (2.1, 3), (1.5, 2.5), (0.9, 2), (0.5, 1.5))):
        octa(t, "CypressD" if n % 2 else "Cypress", (x, y), r, z, z + h, k=0.5)
        z += h
    clip(b, isl)
    clip(t, isl)
    p.prune()
    return p


@prop(11, None)
def ColumnRow():
    """a temple ruin: two fluted marble columns (two-tone facets) with gold bases and capitals standing on a broken
    two-step stylobate over a pale rock foot, the third column fallen in two drums along the step and over its jagged
    broken end"""
    p = P(OLYMPUS)
    f = p.grid(1.0)  # the foot ends on the step's base plane (z -1), so no side face of the two grids shares a plane
    f.ell("Stone", (0, 0, -2.5), (11, 5.5, 4), flat=True)
    f.ell("StoneD", (-5, 1, -4.5), (5, 4, 3.4), flat=True)
    f.ell("Stone", (4, -1, -5), (3.6, 3.2, 3.2), flat=True)
    f.carve(lambda x, y, z: z > -1)
    t = p.grid(0.5)
    box(t, "MarbleD", (-14, -5, -1), (13, 5, 0))
    box(t, "Marble", (-13, -4, 0), (12, 4, 1.5))
    t.carve(lambda x, y, z: x > 8.5 + 1.2 * math.sin(y * 1.4) - 0.9 * (z + 1.5))  # the snapped end, the top shortest
    for x in (-9.5, -3):
        octa(t, "Gold", (x, 0), 2.1, 1.5, 2.5)
        octa(t, "Marble", (x, 0), 1.6, 2.5, 19, edge="MarbleD")
        octa(t, "GoldD", (x, 0), 2.1, 19, 20)
        box(t, "Gold", (x - 2.5, -2.5, 20), (x + 2.5, 2.5, 21))
    octa(t, "Marble", (0, 3.1), 1.6, 0.5, 5.5, axis="x", edge="MarbleD")  # the fallen column (axis x), two drums
    octa(t, "Marble", (0.6, 3.1), 1.6, 6, 10.5, axis="x", edge="MarbleD")
    octa(t, "GoldD", (0.6, 3.1), 2.1, 10.5, 11.5, axis="x")
    p.prune()
    return p


@prop(11, (255, 240, 190))
def BoltPillar():
    """one tall fluted marble column on a stepped plinth, gold capital and gold orb finial; from the orb a stepped
    white-gold Neon bolt (the Glow mesh: the game can blink it with the StormFlash tag) zigzags out and down past the
    plinth toward the cloud below"""
    p = P(OLYMPUS)
    t = p.grid(0.5)
    box(t, "MarbleD", (-3, -3, 0), (3, 3, 1.5))
    box(t, "Marble", (-2.5, -2.5, 1.5), (2.5, 2.5, 2.5))
    octa(t, "Gold", (0, 0), 2.0, 2.5, 3.5)
    octa(t, "Marble", (0, 0), 1.6, 3.5, 21, edge="MarbleD")
    octa(t, "GoldD", (0, 0), 2.0, 21, 22)
    box(t, "Gold", (-2.5, -2.5, 22), (2.5, 2.5, 23))
    t.ell("Gold", (0, 0, 25.4), (2.4, 2.4, 2.4), flat=True)
    path(t, "Glow", ((1.6, 0, 26.2), (5, 0, 24), (3.6, 0, 19), (7, 0, 14.5), (5.4, 0, 9), (8.6, 0, 4), (6.6, 0, -1.5),
                     (8.2, 0, -5.5)), 0.65, 0.45)
    p.prune()
    return p


@prop(11, None)
def LaurelCloud():
    """a small golden cumulus puff (flat base, warmer underside) with an upright laurel wreath over its crown: two leafy
    branches curving up from a gold knot at the bottom to an open top, the knot's ribbon tails trailing into the puff"""
    p = P(OLYMPUS)
    c = p.grid(1.0)
    for cc, rr in (((-6.5, 0, 0.5), (5.2, 4.6, 4.4)), ((0, 0.4, 2), (6, 5.2, 5.6)), ((6.5, -0.4, 0.6), (5, 4.4, 4.6)),
                   ((-2.5, -2.8, 0.4), (3.8, 3.2, 3.6)), ((3, 2.8, 0.8), (3.8, 3.4, 3.8)),
                   ((-10.5, 0.5, -0.4), (2.8, 2.8, 2.6)), ((10.4, 0, -0.2), (2.8, 2.6, 2.6))):
        c.ell("Cloud", cc, rr, flat=True)
    c.carve(lambda x, y, z: z < -1.5)
    c.paint("CloudD", lambda x, y, z: z < 0)
    w = p.grid(0.5)
    oz, R = 13.0, 5.0  # wreath centre height and radius (in the XZ plane, facing front)
    for side in (-1, 1):
        th = [math.radians(-75 + 22.5 * i) for i in range(7)]  # from the knot round to 60 degrees: open at the top
        path(w, "LaurelD", [(side * R * math.cos(a), 0, oz + R * math.sin(a)) for a in [-math.pi / 2] + th], 0.5, 0.4)
        for i, a in enumerate(th):
            b = Vector((side * R * math.cos(a), 0, oz + R * math.sin(a)))
            rad, tan = Vector((side * math.cos(a), 0, math.sin(a))), Vector((-side * math.sin(a), 0, math.cos(a)))
            w.cap("Laurel" if i % 2 == 0 else "LaurelD", b, b + 2.4 * (0.6 * rad + 0.8 * tan), 0.8, 0.35, flat=True)
            w.cap("LaurelD" if i % 2 == 0 else "Laurel", b, b + 2.1 * (-0.55 * rad + 0.85 * tan), 0.7, 0.3, flat=True)
    w.ell("Gold", (0, 0, oz - R), (1.3, 1.0, 1.1), flat=True)
    path(w, "Gold", ((0, 0, oz - R), (-1.4, -0.4, oz - R - 1.8), (-1.8, -0.4, oz - R - 3.2)), 0.55, 0.4)
    path(w, "Gold", ((0, 0, oz - R), (1.3, 0.4, oz - R - 2.0), (2.0, 0.4, oz - R - 3.4)), 0.55, 0.4)
    clip(w, c)
    p.prune()
    return p


@prop("mega", (255, 200, 80))
def OlympusPeak():
    """the gods' mountain rising through the cloud: uneven stepped pale-rock tiers (snow on the upper ledges) standing in
    a flat-based golden cloud bank, a ring of golden cloud round its middle, and on the flat summit a great marble temple
    (two rows of columns round a cella, a stepped gold gable roof) with a blazing gold brazier on the roof ridge"""
    p = P(OLYMPUS)
    m = p.grid(4.0)

    def rad(x, y, z):  # a stepped cone, widest just under the cloud bank, rough ledges every 8 studs
        if not -16 <= z <= 44:
            return -1
        r = 18 + 8 * (z + 16) / 12 if z < -4 else 26 - 20 * (z + 4) / 48
        a, t = math.atan2(y, x), math.floor(z / 8)
        return r * (1 + 0.1 * math.sin(3 * a + 1.3 * t) + 0.06 * math.sin(5 * a + 2.1 * t))
    m._fill("Stone", (-30, -30, -16), (30, 30, 44), lambda x, y, z: math.hypot(x, y) <= rad(x, y, z), None)
    m.paint("StoneD", lambda x, y, z: math.floor(z / 8) % 2 == 1)
    for (i, j), k in top_cells(m).items():
        if (k + 0.5) * m.s > 16:
            m.cells[(i, j, k)] = "Snow"
    c = X.Vox(4.0, {})  # the clouds share the mountain's cells (one lattice: no z-fighting, ~1,000 tris fewer)
    c.ell("Cloud", (0, 0, -13), (17, 17, 5), flat=True)
    for n in range(8):  # the bank at the foot
        a = math.tau * n / 8
        c.ell("Cloud", (25 * math.cos(a), 25 * math.sin(a), -12), (11, 11, 6.5), flat=True)
    for n in range(8):  # the ring round the middle
        a = math.tau * n / 8 + 0.3
        c.ell("Cloud", (21 * math.cos(a), 21 * math.sin(a), 14), (8, 8, 5), flat=True)
    c.carve(lambda x, y, z: z < -18)
    c.paint("CloudD", lambda x, y, z: z < -14 or z < 12 and z > 0)
    merge(m, c)
    t = p.grid(1.0)
    box(t, "MarbleD", (-9, -6, 43), (9, 6, 45))
    box(t, "Marble", (-8, -5, 45), (8, 5, 46))
    box(t, "MarbleD", (-4, -2, 46), (4, 2, 53))  # cella
    for x in (-6, -3, 0, 3, 6):
        for y in (-4, 4):
            box(t, "Marble", (x - 1, y - 1, 46), (x + 1, y + 1, 53))
    box(t, "Marble", (-8, -5, 53), (8, 5, 55))
    t.paint("GoldD", lambda x, y, z: z < 54, only=["Marble"])
    t.paint("Marble", lambda x, y, z: z < 46 or z < 53 and abs(y) > 2.5, only=["GoldD"])  # keep the steps and columns marble
    for j in range(4):
        box(t, "Gold" if j % 2 == 0 else "GoldD", (-8.5, -(5.5 - 1.4 * j), 55 + j), (8.5, 5.5 - 1.4 * j, 56 + j))
    t.paint("Marble", lambda x, y, z: z > 55 and abs(x) > 8, only=["Gold", "GoldD"])  # pediment ends
    box(t, "GoldD", (-1, -1, 59), (1, 1, 61))  # the brazier: a stand, a bowl, a blazing flame
    disc(t, "Gold", 3.3, 61, 63)
    disc(t, "Glow", 2.6, 63, 66)
    disc(t, "Glow", 1.8, 66, 69)
    disc(t, "Glow", 1.0, 69, 72)
    box(t, "Glow", (-0.5, -0.5, 72), (0.5, 0.5, 74))
    t.cap("Glow", (1.5, 0, 64), (2.6, 0.4, 68.5), 0.9, 0.3, flat=True)
    t.cap("Glow", (-1.4, 0.3, 64), (-2.4, -0.6, 67.5), 0.8, 0.3, flat=True)
    p.prune(12)
    return p


# ------------------------------------------------------------------------------------------------ section 12: Astral Pantheon

PANTHEON = {"Glass": (200, 236, 236), "GlassD": (150, 210, 214), "Teal": (36, 132, 140), "TealD": (16, 72, 92),
            "Rose": (255, 170, 140), "RoseD": (212, 124, 104), "RoseL": (255, 214, 150)}
WHITE = (255, 250, 240)
CHART = (((-15, 3), (-11, 5), (-7, 4), (-4, 6), (-3, 10), (-7, 12), (-8, 8), (-4, 6)),  # the dipper
         ((3, 13), (6, 9), (9, 12), (12, 8), (15, 11)),  # the W
         ((4, -4), (6, -8), (5, -14)), ((12, -3), (10, -9), (13, -13)), ((6, -8), (8, -8.5), (10, -9)),  # the hunter
         ((-12, -6), (-8, -9), (-13, -11), (-12, -6)), ((-13, -11), (-9, -14.5)))  # the kite


@prop(12, WHITE)
def StarChartDisc():
    """a round floor plate of frosted teal glass over a stepped teal keel, a rose-gold edge and raised rim, faint chart
    circles and on top a star map in white Neon: four constellations of lines and star dots round a bigger pole star"""
    p = P(PANTHEON)
    g = p.grid(1.0)
    disc(g, "Glass", 21, 0, 1)
    disc(g, "Teal", 20, -1, 0)
    for r, z0, key in ((16.5, -2, "TealD"), (11.5, -3, "Teal"), (6, -4, "TealD")):
        disc(g, key, r, z0, z0 + 1)
    g.paint("Rose", lambda x, y, z: math.hypot(x, y) > 19.6)
    ring(g, "RoseL", (0, 0, 1.5), 19.6, 21.5, 0.5)
    g.paint("GlassD", lambda x, y, z: z > 0 and min(abs(math.hypot(x, y) - 7.5), abs(math.hypot(x, y) - 14)) < 0.5,
            only=["Glass"])
    nodes = {q for line in CHART for q in line} | {(-1, -3), (2, 3), (16, -2), (-17, -3), (1, 17), (-2, -17)}

    def star(x, y, z):
        return z > 0 and (math.hypot(x, y) < 1.6 or any(math.hypot(x - a, y - b) < 1.0 for a, b in nodes) or
                          any(seg_d(x, y, ln[i], ln[i + 1]) < 0.55 for ln in CHART for i in range(len(ln) - 1)))
    g.paint("Glow", star, only=["Glass", "GlassD"])
    return p


SIGN_R = 19.0  # SignRing outer radius (band 2); a sign's feet stand on its top arc


def foot(x):
    return (x, math.sqrt(SIGN_R ** 2 - x * x) - 0.4)


# zodiac line drawings standing on the ring top: polylines of (x, z) stars; every sign's highest star is at z 27, so the
# four rings share one box and one beat fit
SIGNS = {
    "Ram": (((-7.5, 24.5), (-6, 24), (3.5, 24.2), (5.5, 26.2), (8, 25.2)), ((5.5, 26.2), (5.2, 27), (3.6, 26.6), (3.9, 25.4)),
            ((-6, 24), (-5.5, 21.2), (3, 21.2), (3.5, 24.2)),
            ((-5.5, 21.2), foot(-6.5)), ((-5.5, 21.2), foot(-4.5)), ((3, 21.2), foot(2.5)), ((3, 21.2), foot(4.5))),
    "Bull": (((-7.4, 21), (-7.6, 23.4), (-6, 25), (2, 26), (6, 24.2), (7.8, 22.6)),
             ((6, 24.2), (5.2, 26), (6.6, 27)), ((6, 24.2), (7.6, 25.8), (8.6, 26.4)),
             ((-6, 25), (-5.5, 21.5), (3, 21.2), (2, 26)),
             ((-5.5, 21.5), foot(-6.4)), ((-5.5, 21.5), foot(-4.4)), ((3, 21.2), foot(2.2)), ((3, 21.2), foot(4.2))),
    "Crab": (((-3, 22), (-1.6, 23.8), (1.6, 23.8), (3, 22), (1.6, 20.2), (-1.6, 20.2), (-3, 22)),
             ((1.6, 23.8), (4, 24.8), (5.6, 27)), ((4, 24.8), (6.8, 25.6)),
             ((-1.6, 23.8), (-4, 24.8), (-5.6, 27)), ((-4, 24.8), (-6.8, 25.6)),
             ((3, 22), (6, 21.4), foot(7.8)), ((1.6, 20.2), (4.2, 19.6), foot(5.6)),
             ((-3, 22), (-6, 21.4), foot(-7.8)), ((-1.6, 20.2), (-4.2, 19.6), foot(-5.6))),
    "Scorpion": (((5, 21.4), (2, 22.2), (-1, 22.4), (-3.6, 23.4), (-5.4, 25.2), (-4.4, 27), (-2.6, 26)),
                 ((5, 21.4), (7, 22.8), (8.6, 24.2)), ((7, 22.8), (8.8, 22.4)),
                 ((5, 21.4), foot(5.8)), ((2, 22.2), foot(2.8)), ((-1, 22.4), foot(-1.4)), ((-3.6, 23.4), foot(-4.6))),
}


def sign_ring(sign):
    """an open rose-gold ring (axis front / back, two-tone band) with twelve white star studs through it at the clock
    hours and, standing on its top, one zodiac animal as a line drawing: white Neon sticks between star balls"""
    p = P(PANTHEON)
    g = p.grid(1.0)
    oval(g, "Rose", SIGN_R, SIGN_R, 2, -1, 1)
    g.paint("RoseD", lambda x, y, z: math.hypot(x, z) < SIGN_R - 1)
    for n in range(12):
        x, z = (SIGN_R - 1) * math.cos(math.tau * n / 12), (SIGN_R - 1) * math.sin(math.tau * n / 12)
        box(g, "Glow", (x - 0.5, -2, z - 0.5), (x + 0.5, 2, z + 0.5))
    f = p.grid(0.5)
    for ln in SIGNS[sign]:
        path(f, "Glow", [(x, 0, z) for x, z in ln], 0.5, 0.5)
        for x, z in ln:
            if z > SIGN_R:  # a star at every node but the feet
                f.ell("Glow", (x, 0, z), (0.9, 0.9, 0.9), flat=True)
    clip(f, g)
    return p


def _sign(sign):
    def fn():
        return sign_ring(sign)
    fn.__name__ = "SignRing" if sign == "Ram" else "SignRing" + sign  # the Ram is the K-table SignRing
    prop(12, WHITE, ring=True)(fn)


for _s in SIGNS:
    _sign(_s)


@prop(12, WHITE)
def GlassObelisk():
    """a tall frosted-glass octagon prism (two-tone facets) on a stepped rose-gold base under a rose-gold collar and a
    stepped pyramidion, its white Neon core showing through a recessed slot down each face and at the tip"""
    p = P(PANTHEON)
    o = p.grid(0.5)
    octa(o, "RoseD", (0, 0), 4.0, -1, 0.5)
    octa(o, "Rose", (0, 0), 3.5, 0.5, 1.5)
    octa(o, "Glass", (0, 0), 2.75, 1.5, 22, edge="GlassD")
    octa(o, "Rose", (0, 0), 3.25, 22, 23)
    octa(o, "RoseL", (0, 0), 2.5, 23, 24.5)
    octa(o, "Rose", (0, 0), 1.75, 24.5, 25.5)
    octa(o, "RoseL", (0, 0), 1.0, 25.5, 26.5)
    box(o, "Glow", (-0.5, -0.5, 26.5), (0.5, 0.5, 27.5))
    for ax in (0, 1):  # carve the outer cell down the middle of each flat face and light the cell behind it
        o.carve(lambda x, y, z, ax=ax: 3 < z < 20.5 and abs((y, x)[ax]) < 0.5 and abs((x, y)[ax]) > 2.5)
        o.paint("Glow", lambda x, y, z, ax=ax: 3 < z < 20.5 and abs((y, x)[ax]) < 0.5 and 2.0 < abs((x, y)[ax]) <= 2.5)
    return p


@prop(12, WHITE)
def StarLantern():
    """an eight-point star of white Neon (crossed with a second one at right angles, so it reads from the side too) in a
    small rose-gold cage: octagon foot and lid, eight bars and a hanging loop; the star's long points touch the cage"""
    p = P(PANTHEON)
    g = p.grid(0.5)
    octa(g, "Rose", (0, 0), 3.5, -1, 0)
    octa(g, "RoseD", (0, 0), 4.5, 0, 1)
    octa(g, "RoseD", (0, 0), 4.5, 13, 14)
    octa(g, "Rose", (0, 0), 3.0, 14, 15)
    ring(g, "RoseL", (0, 0, 16.5), 1.0, 2.0, 0.5, rot=(90, 0, 0))
    for n in range(8):
        x, y = 4.0 * math.cos(math.tau * n / 8), 4.0 * math.sin(math.tau * n / 8)
        box(g, "Rose", (x - 0.5, y - 0.5, 1), (x + 0.5, y + 0.5, 13))
    c = Vector((0, 0, 7))
    g.ell("Glow", c, (1.6, 1.6, 1.6), flat=True)
    for d, L in (((1, 0, 0), 4.2), ((-1, 0, 0), 4.2), ((0, 1, 0), 4.2), ((0, -1, 0), 4.2), ((0, 0, 1), 6.2), ((0, 0, -1), 6.2),
                 ((1, 0, 1), 2.6), ((-1, 0, 1), 2.6), ((1, 0, -1), 2.6), ((-1, 0, -1), 2.6),
                 ((0, 1, 1), 2.6), ((0, -1, 1), 2.6), ((0, 1, -1), 2.6), ((0, -1, -1), 2.6)):
        g.cap("Glow", c, c + Vector(d).normalized() * L, 1.2, 0.25, flat=True)
    p.prune()
    return p


@prop("mega", (255, 220, 196))
def PantheonDome():
    """the open-roofed glass temple at the edge of the universe: a frosted-glass floor over a stepped
    teal keel with rose-gold bands and a pendant (the mega flies over the route, so its underside shows), eight glass
    columns under a rose-gold ring beam, four rose-gold ribs arching up to an open oculus ring, and inside a light orrery
    on a rose-gold stand: a sun, two tilted rings and four planets in one Neon mesh (PantheonDomeGlow) whose box centre
    is the sun, so the game can turn it slowly about the vertical"""
    p = P(PANTHEON)
    f = p.grid(2.0)  # floor, keel, ring beam and oculus in 2-stud cells (a mega seen far off; 1-stud cost ~5,200 tris)
    disc(f, "Glass", 28, -1, -1)
    for r, z0, z1, key in ((25, -3, -3, "Teal"), (18, -5, -5, "TealD"), (11, -7, -7, "Rose"), (5.2, -11, -9, "Teal"),
                           (1.5, -15, -13, "RoseL")):
        disc(f, key, r, z0, z1)
    ring(f, "RoseL", (0, 0, 23), 20.5, 25.5, 1.0)
    ring(f, "Rose", (0, 0, 37), 6, 9.5, 1.0)
    for d in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0)):  # four ribs on the axes (flat stepped arcs: cheap); radius
        # 1.8 keeps their diagonal steps face-joined in 2-stud cells
        path(f, "Rose", [(7.75 + 15.25 * math.cos(t)) * Vector(d) + Vector((0, 0, 24 + 13 * math.sin(t)))
                         for t in (math.pi / 2 * i / 6 for i in range(7))], 1.8, 1.8)
    c = p.grid(1.0)
    for n in range(8):  # glass columns every 45 degrees
        u, v = round(23 * math.cos(math.tau * n / 8)), round(23 * math.sin(math.tau * n / 8))
        box(c, "Rose", (u - 2, v - 2, 0), (u + 2, v + 2, 1))
        box(c, "Glass", (u - 1.5, v - 1.5, 1), (u + 1.5, v + 1.5, 22))
    disc(c, "Rose", 3, 0.5, 1.5)  # the orrery stand
    box(c, "RoseD", (-1, -1, 1.5), (1, 1, 9))
    clip(c, f)
    o = p.grid(1.5)  # the sun's centre (z 12) sits on a cell boundary, so the Glow box stays centred on it
    sun = Vector((0, 0, 12))
    o.ell("Glow", sun, (3.4, 3.4, 3.4), flat=True)
    for rr, rot, ph in ((9.0, (20, 0, 0), 0.9), (13.5, (-14, 0, 90), 2.2)):
        ring(o, "Glow", sun, rr - 1.3, rr + 1.3, 1.25, rot)
        R = Euler(tuple(math.radians(a) for a in rot)).to_matrix()
        for sgn in (-1, 1):  # spokes and planets in opposite pairs
            path(o, "Glow", (sun, sun + sgn * (R @ Vector((rr, 0, 0)))), 1.3, 1.3)
            o.ell("Glow", sun + sgn * (R @ Vector((rr * math.cos(ph), rr * math.sin(ph), 0))), (1.9, 1.9, 1.9), flat=True)
    p.prune(12)
    return p


# ------------------------------------------------------------------------------------------------ sections 13-14 helpers

def lean_keys(v, rot, c, rad, kind, at=None):
    """one pass over the cells of v within rad of world point `at` (default c) on every axis: kind(q), q the cell centre
    in the local frame turned by Euler degrees `rot` about c, gives the key to set there or None (shapes built upright,
    then leaned as one)"""
    M, c = Euler(tuple(math.radians(a) for a in rot)).to_matrix(), Vector(c)
    Mi, at, s = M.transposed(), (Vector(at) if at is not None else c), v.s
    rng = [range(math.floor((at[a] - rad) / s), math.ceil((at[a] + rad) / s)) for a in range(3)]
    for i in rng[0]:
        for j in rng[1]:
            for k in rng[2]:
                key = kind(Mi @ (Vector(((i + 0.5) * s, (j + 0.5) * s, (k + 0.5) * s)) - c))
                if key:
                    v.cells[(i, j, k)] = key
                    v.nrm[(i, j, k)] = None


def strata(v, top, bands, keys):
    """repaint the cells of v of `keys` in level bands down from height top (layers of time): bands = ((depth, key), ...),
    the last key for everything deeper"""
    for c, k in v.cells.items():
        if k in keys:
            d = top - (c[2] + 0.5) * v.s
            v.cells[c] = next((b for dd, b in bands if d < dd), bands[-1][1])


def gear(v, key, c, r0, r1, rt, n, h, rot=(0, 0, 0), wb=0.25, wt=0.17):
    """flat gear on local axis Z turned by `rot` about c: a band r0..r1 and n teeth out to rt, half thickness h; tooth
    half widths wb at the root and wt at the tip as fractions of the pitch at r1, tooth centres at local angle 0, 360 / n.."""
    pitch = math.tau * r1 / n

    def test(q):
        r = math.hypot(q.x, q.y)
        if r <= r1:
            return True
        f = (math.atan2(q.y, q.x) * n / math.tau + 0.5) % 1 - 0.5
        return abs(f) * math.tau * r / n <= pitch * (wb + (wt - wb) * (r - r1) / (rt - r1))
    ring(v, key, c, r0, rt, h, rot, test=test)


def hourglass(R, H, neck, rp, pw, plate, nh, line, s_top=0.62, s_bot=0.3, collar=0.62):
    """kind(q) for lean_keys: an upright hourglass, waist at the origin. Two glass bulbs (radius R, a highlight on the
    front-left) joined by a Glow neck (radius `neck`, half length nh), half height H to brass end plates (thickness plate,
    two tiers out to rp + 2 pw) with copper knobs and a turquoise finial; three brass pillars (half width pw, dark collars)
    at radius rp, one behind and two at the front corners so the front shows the glass; the dark collars sit at the waist
    and at `collar` H (None: waist only). The sand runs UP: it lies in the
    top of each bulb (above s_top H in the upper one, from -s_bot H to the neck in the lower one) and a Glow line (half
    width `line`) climbs the front and back of the upper bulb from the neck to its sand"""
    pil = [(rp * math.cos(a), rp * math.sin(a)) for a in (math.pi / 2, math.radians(210), math.radians(330))]
    top = H + plate

    def kind(q):
        az, rr = abs(q.z), math.hypot(q.x, q.y)
        if az > top:  # copper knobs over the pillars, a finial with a turquoise jewel at the centre
            if az <= top + pw * 1.5 and any(math.hypot(q.x - x, q.y - y) <= pw * 0.9 for x, y in pil):
                return "Copper"
            if rr <= pw * 0.9 and az <= top + pw * 2:
                return "Turq" if az > top + pw else "Copper"
            return None
        if az > H:
            r = rp + pw * (1 if az <= H + plate / 2 else 2)
            if abs(q.x) <= r and abs(q.y) <= r and abs(q.x) + abs(q.y) <= r * 1.55:
                return "Brass" if az <= H + plate / 2 else "BrassD"
            return None
        for x, y in pil:
            if abs(q.x - x) <= pw and abs(q.y - y) <= pw:
                return "BrassD" if az <= pw or (collar and abs(az - collar * H) <= pw * 0.5) else "Brass"
        if az < nh:
            return "Glow" if rr <= neck else None  # the waist: the sand streams up through the neck
        t = (az - nh) / (H - nh)
        if rr > neck + (R - neck) * math.sin(0.82 * math.pi * t) ** 0.55:
            return None
        if q.z > s_top * H or -s_bot * H < q.z < 0:
            return "Grain"
        if q.z > 0 and abs(q.x) <= line:
            return "Glow"
        if -2.6 < math.atan2(q.y, q.x) < -1.9 and 0.25 < t < 0.85:
            return "GlassL"
        return "Glass"
    return kind


def blade(v, key, a, b, w, t, mid=None):
    """flat pointed leaf from a to b: half width w (widest near the middle), half thickness t, its flat side up (the plane
    through a-b holding a-b's horizontal normal); mid = key of a one-cell midrib"""
    a, b = Vector(a), Vector(b)
    L = (b - a).length
    u = (b - a) / L
    side = u.cross(Vector((0, 0, 1)))
    side = side.normalized() if side.length > 1e-6 else Vector((1, 0, 0))
    nrm = side.cross(u)

    def inside(x, y, z):
        q = Vector((x, y, z)) - a
        f = q.dot(u) / L
        return 0 <= f <= 1 and abs(q.dot(nrm)) <= t and abs(q.dot(side)) <= w * math.sin(math.pi * min(1.0, f * 1.15)) ** 0.7
    m = Vector((w + t + v.s,) * 3)
    v._fill(key, Vector([min(a[i], b[i]) for i in range(3)]) - m, Vector([max(a[i], b[i]) for i in range(3)]) + m, inside,
            None)
    if mid:
        v.paint(mid, lambda x, y, z: abs((Vector((x, y, z)) - a).dot(side)) < v.s * 0.5 and
                0 <= (Vector((x, y, z)) - a).dot(u) <= L * 0.85, only=[key])


# ------------------------------------------------------------------------------------------------ section 13: Chrono Sanctum

CHRONO = {"Sand": (226, 186, 120), "SandL": (240, 208, 150), "SandD": (200, 156, 100), "Ochre": (204, 134, 70),
          "Terra": (166, 96, 62), "Umber": (116, 72, 60), "Plum": (84, 56, 74), "Brass": (222, 168, 74),
          "BrassD": (150, 100, 48), "Copper": (190, 114, 60), "CopperD": (124, 70, 46), "Verd": (80, 172, 142),
          "Turq": (64, 224, 200), "Ivory": (242, 230, 204), "IvoryD": (204, 184, 148), "Socket": (64, 40, 48),
          "Glass": (190, 230, 236), "GlassL": (236, 250, 250), "Grain": (246, 196, 96), "Stone": (218, 190, 146),
          "StoneD": (170, 136, 100)}
CHRONO_ISLE = {"GrassA": "Sand", "GrassB": "SandL", "DirtA": "Ochre", "DirtB": "Terra", "DirtC": "Ochre",
               "RockA": "Umber", "RockB": "Plum"}
LAYERS = ((4, "Ochre"), (8, "Terra"), (12, "Umber"), (99, "Plum"))  # sandstone bands under the sand top, top down
ROCKS = {"Ochre", "Terra", "Umber", "Plum"}


@prop(13, (255, 206, 110))
def HourglassIsle():
    """a chunk of sand rock (sand top over ochre, terracotta, umber and plum layers of time) carrying a brass-framed
    hourglass whose sand runs up (see hourglass: the stream is the Glow neck and line)"""
    p = P(CHRONO)
    isl = p.grid(2.0, isle(14, 2.0, 12, seed=137, divots=6, points=4, lobes=2))
    p.rename(isl, CHRONO_ISLE)
    strata(isl, 0, LAYERS, ROCKS)
    h = p.grid(1.0)
    lean_keys(h, (0, 0, 0), (-1, 1, 14), 16, hourglass(6, 12, 0.9, 7.5, 1.0, 2.0, nh=1.0, line=0.5))
    clip(h, isl)
    p.prune()
    return p


@prop(13, (64, 224, 200), ring=True)
def CogRing():
    """an open brass gear standing round the front / back axis: a band with a raised dark inner lip, twelve teeth out to
    the rim (no spokes), turquoise Glow jewels on both faces under every tooth and verdigris patches on the brass"""
    p = P(CHRONO)
    g = p.grid(1.0)
    gear(g, "Brass", (0, 0, 0), 14.5, 17, 20, 12, 1.25, rot=(90, 0, 0))
    ring(g, "BrassD", (0, 0, 0), 14.5, 15.75, 2.0, rot=(90, 0, 0))
    plates(g, 5.0, 133, ("Brass", "Brass", "Verd", "Brass", "Brass"), only={"Brass"})
    for k in range(12):
        a = math.tau * k / 12
        x, z = 16.4 * math.cos(a), 16.4 * math.sin(a)
        for y0 in (-2.25, 1.25):
            box(g, "Glow", (x - 0.9, y0, z - 0.9), (x + 0.9, y0 + 1, z + 0.9))
    return p


@prop(13, (64, 224, 200))
def FossilRib():
    """a floating dune chunk (sand over the layers of time) with a low dune, a curved row of giant ivory ribs rising
    from a half-buried spine at the back and arching forward over the sand (so a pair arches in toward the route), and a
    horned skull half buried at the right end, turquoise Glow eyes in its dark sockets"""
    p = P(CHRONO)
    isl = p.grid(2.0, isle(12, 2.0, 10, seed=131, divots=5, points=4, lobes=2))
    p.rename(isl, CHRONO_ISLE)
    strata(isl, 0, LAYERS, ROCKS)
    d = p.grid(1.0)
    d._fill("Sand", (-14, -10, 0), (12, 8, 5), lambda x, y, z: z >= 0 and
            ((x + 1) / 12) ** 2 + ((y + 1.5) / 7.5) ** 2 + (z / 3.6) ** 2 <= 1, None)
    xs = (-10.5, -6.5, -2.5, 1.5, 5.5)
    for n, x in enumerate(xs):
        k = 1 - 0.09 * abs(n - 2) ** 1.6  # the middle ribs stand tallest: a curved row
        y0 = 5.2 - 0.015 * x * x
        path(d, "Ivory", [(x, y0, 0.2), (x, y0 + 0.6, 7 * k), (x, y0 - 2.2, 12.5 * k), (x, y0 - 7, 14 * k),
                          (x, y0 - 11, 10.5 * k), (x, y0 - 12.6, 5.5 * k), (x, y0 - 12.8, 1.5)], 1.3, 0.75)
    path(d, "IvoryD", [(-12.5, 5.2 - 0.015 * 156, 0.6), (-4, 5.0, 0.8), (4, 4.9, 0.8), (8.5, 4.2, 0.6)], 1.2, 1.2)
    sk = (10.5, -0.5, 1.6)  # the skull, facing front, half sunk
    d.ell("Ivory", (sk[0], sk[1] + 1, sk[2] + 0.6), (3.2, 3.2, 2.8), flat=True)
    d.ell("Ivory", (sk[0], sk[1] - 2.8, sk[2]), (2.2, 3.0, 1.8), flat=True)
    for sx in (-1, 1):
        e = Vector((round(sk[0] + 1.4 * sx), round(sk[1] - 1.6), round(sk[2] + 1.5)))  # a cell corner: 2 x 2 glowing cells
        d.paint("Socket", lambda x, y, z, e=e: (Vector((x, y, z)) - e).length < 1.6, only=["Ivory"])
        d.paint("Glow", lambda x, y, z, e=e: (Vector((x, y, z)) - e).length < 0.9, only=["Socket"])
        path(d, "Ivory", [(sk[0] + 2.6 * sx, sk[1] + 1, sk[2] + 2), (sk[0] + 5 * sx, sk[1] + 0.6, sk[2] + 3.4),
                          (sk[0] + 6.2 * sx, sk[1] - 0.8, sk[2] + 6), (sk[0] + 5.4 * sx, sk[1] - 2.4, sk[2] + 8)], 1.1, 0.45)
    d._fill("Sand", (sk[0] - 6, sk[1] - 6, 0), (sk[0] + 6, sk[1] + 6, 3), lambda x, y, z: z >= 0 and
            ((x - sk[0]) / 5) ** 2 + ((y - sk[1]) / 5.5) ** 2 + (z / 2.0) ** 2 <= 1, None)  # the drift burying it
    clip(d, isl)
    p.prune()
    return p


@prop(13, (64, 224, 200))
def SundialStone():
    """a small round stone dial on a rock foot: a dark stepped rim, a copper rim band, twelve turquoise Glow hour marks
    (the four quarters longer), a copper gnomon blade and a turquoise centre stud"""
    p = P(CHRONO)
    f = p.grid(1.0, isle(7, 1.0, 5, seed=139, divots=3, points=2, lobes=1, tier=1))
    p.rename(f, CHRONO_ISLE)
    strata(f, 0, ((2, "Ochre"), (4, "Terra"), (99, "Umber")), ROCKS)
    g = p.grid(0.5)
    disc(g, "StoneD", 10, 0, 1)
    disc(g, "Stone", 9.5, 1, 2)
    ring(g, "Copper", (0, 0, 2.25), 8.5, 9.5, 0.25)
    for n in range(12):
        a, q = math.tau * n / 12, n % 3 == 0
        g.paint("Glow", lambda x, y, z, a=a, q=q: z > 1.5 and (5.5 if q else 6.5) < math.hypot(x, y) < 8.2 and
                abs(-x * math.sin(a) + y * math.cos(a)) < (0.75 if q else 0.5) and x * math.cos(a) + y * math.sin(a) > 0,
                only=["Stone"])
    tri = ((-2.5, 2), (6.5, 2), (6.5, 9.5))
    g._fill("Copper", (-0.5, -3, 2), (0.5, 7, 10), lambda x, y, z: abs(x) <= 0.5 and pip(y, z, tri), None)
    g.paint("CopperD", lambda x, y, z: y > 5.5 or z < 2.5, only=["Copper"])
    octa(g, "Turq", (0, 0), 1.0, 2, 2.5)
    clip(g, f)
    p.prune()
    return p


@prop("mega", (255, 206, 110))
def GrandHourglass():
    """a colossal hourglass leaning 15 degrees whose sand flows up (see hourglass), and round its waist a tilted orbit:
    a dark brass ring held out from the three pillars on struts, carrying twelve sandstone numeral stones, each with a
    turquoise mark. One 3-stud grid (a mega seen far off: 2-stud cells and a 1-stud orbit cost ~6,800 tris)"""
    p = P(CHRONO)
    lean = (0, 15, 0)
    g = p.grid(3.0)
    lean_keys(g, lean, (0, 0, 0), 48, hourglass(13, 30, 3.0, 16.5, 2.5, 6.0, nh=3.0, line=1.5, collar=None))
    T = Euler((math.radians(24), 0, 0)).to_matrix()  # the orbit plane, tipped toward the front
    Ti, ro = T.transposed(), 27.0
    pil = (math.pi / 2, math.radians(210), math.radians(330))

    def orbit(q):  # band 1.9 thick: thinner leaves leaned 3-stud cells joined by edges only
        u = Ti @ q
        r = math.hypot(u.x, u.y)
        if abs(u.z) > 1.9:
            return None
        if abs(r - ro) <= 1.9:
            return "BrassD"
        a = math.atan2(u.y, u.x)
        if 15.5 <= r <= ro and any(abs(math.sin(a - b)) * r <= 1.9 and math.cos(a - b) > 0 for b in pil):
            return "BrassD"  # struts out from the pillars
        return None
    lean_keys(g, lean, (0, 0, 0), 32, orbit)
    M = Euler(tuple(math.radians(a) for a in lean)).to_matrix()
    for k in range(12):
        a = math.tau * k / 12
        rd, td = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))

        def stone(q, rd=rd, td=td):
            u = Ti @ q - ro * rd
            t, w, h = u.dot(td), u.dot(rd), u.z
            if abs(t) > 4.5 or abs(w) > 3.0 or abs(h) > 4.5:
                return None
            return "Turq" if abs(h) <= 3.0 and abs(t) <= 1.5 else "Stone"
        lean_keys(g, lean, (0, 0, 0), 8, stone, at=M @ (T @ (ro * rd)))
    p.prune(12)
    return p


# ------------------------------------------------------------------------------------------------ section 14: World Tree

TREE = {"Bark": (120, 80, 50), "BarkD": (82, 52, 36), "BarkL": (156, 108, 68), "Wood": (222, 180, 120),
        "WoodD": (176, 128, 78), "Moss": (70, 150, 80), "MossL": (120, 194, 88), "Leaf": (50, 146, 72),
        "LeafL": (120, 200, 80), "LeafD": (26, 92, 56), "Lime": (186, 232, 96), "Rib": (168, 214, 110),
        "Vine": (92, 132, 58), "VineD": (62, 96, 46), "Fern": (74, 168, 84), "Petal": (252, 242, 230),
        "Gold": (255, 204, 92), "GoldD": (206, 144, 56), "Skin": (236, 160, 60), "Star": (255, 252, 244),
        "Stalk": (232, 222, 196), "Mist": (130, 206, 170), "MistD": (86, 164, 136)}


def lantern(v, top, r=1.8, stem=2.0):
    """a hanging lantern-fruit under point `top`: a vine stem, a gold cap, a Glow fruit and a gold drip tip"""
    x, y, z = top
    v.cap("Vine", (x, y, z), (x, y, z - stem), 0.45, 0.45, flat=True)
    v.cyl("Gold", (x, y, 0), r * 0.75, z - stem - 0.6, z - stem, flat=True)
    v.ell("Glow", (x, y, z - stem - 0.4 - r * 1.2), (r, r, r * 1.2), flat=True)
    v.cap("GoldD", (x, y, z - stem - 0.4 - r * 2.2), (x, y, z - stem - 0.6 - r * 2.6), 0.5, 0.3, flat=True)


@prop(14, (255, 214, 110))
def BranchBridge():
    """a curved length of giant branch arching like a bridge, its thick end broken off (pale wood rings) at the left and
    its thin end forking into twigs at the right: ridged bark plates along the grain, a moss top, three leaf clusters with
    lime tips and three gold lantern-fruits hanging under the arch on vine stems"""
    p = P(TREE)
    g = p.grid(1.0)
    pts = [(-25, 0, -3), (-16, 0.6, 2), (-6, 0, 5), (4, -0.6, 5.5), (13, 0, 3.5), (21, 0.4, 0)]
    path(g, "Bark", pts, 5.0, 2.4)
    g.carve(lambda x, y, z: x < -24)
    grain = lambda q: (q[0] * 0.18, q[1], q[2])  # noqa: E731  long bark plates along the branch
    for c in list(g.cells):
        g.cells[c] = ("Bark", "BarkD", "Bark")[int(worley(grain([(c[a] + 0.5) for a in range(3)]), 9.0, 141)[2] * 3)]
    for (i, j), k in top_cells(g).items():
        if i > -24:
            g.cells[(i, j, k)] = "Moss"
    g.paint("Wood", lambda x, y, z: x < -23 and math.floor(math.hypot(y, z + 2.4) / 1.3) % 2 == 0)
    g.paint("WoodD", lambda x, y, z: x < -23 and math.floor(math.hypot(y, z + 2.4) / 1.3) % 2 == 1)
    for a, b in (((18, 0.3, 0.8), (24.5, -2, 3.5)), ((18.5, 0.2, 0), (25, 2.2, -2.2))):
        g.cap("Bark", a, b, 1.0, 0.5, flat=True)
    for cc, rr in (((-13, 0, 8.6), (5, 4, 2.4)), ((-9.5, 1.5, 8.2), (3, 3, 2.2)), ((3, 0.4, 9.6), (4.6, 3.8, 2.4)),
                   ((26, 0, 2), (4.2, 4.4, 3.4)), ((24.5, -1.5, 4.8), (3.4, 3.2, 2.6))):
        t = X.Vox(1.0, {})
        t.ell("Leaf", cc, rr, flat=True)
        for c in t.cells:
            z = (c[2] + 0.5)
            t.cells[c] = "LeafD" if z < cc[2] - rr[2] * 0.3 else ("LeafL" if hsh(c[0] // 2, c[1] // 2, c[2] // 2, 9) < 0.3 else "Leaf")
        for (i, j), k in top_cells(t).items():
            if hsh(i // 2, j // 2, 11) < 0.3:
                t.cells[(i, j, k)] = "Lime"
        merge(g, t, keep=False)
    for x in (-11, 2, 12):
        zb = min(k for (i, j, k) in g.cells if i == x and j == 0)
        lantern(g, (x + 0.5, 0.5, zb + 1.0), r=1.9, stem=2.6)
    p.prune()
    return p


@prop(14, (255, 214, 110), ring=True)
def VineHoop():
    """an open wreath standing round the front / back axis: two vines (bark brown and green) braided round the
    ring, leaf sprays and white flowers on its front, back and outer edge, and three gold lantern-fruits hanging from its
    lower outer edge (outside the ring, so the clear radius is the braid's inner edge)"""
    p = P(TREE)
    g = p.grid(1.0)
    Rc, wrap, tube, tw, ny = 16.5, 1.0, 1.3, 6, 0.75  # ny: the braid is flattened front to back. The game scales the
    # ring to its fitted size, so a smaller ring only means chunkier cells (a 20-stud one cost ~1,900 tris in braid alone)
    keys = ("Bark", "Vine")
    for i in range(-24, 24):
        for j in range(-4, 4):
            for k in range(-24, 24):
                x, y, z = i + 0.5, j + 0.5, k + 0.5
                th, dr = math.atan2(z, x), math.hypot(x, z) - Rc
                best = None
                for s in range(2):
                    ph = tw * th + math.pi * s
                    d = math.hypot(dr - wrap * math.cos(ph), y / ny - wrap * math.sin(ph))
                    if d <= tube and (best is None or d < best[0]):
                        best = (d, keys[s])
                if best:
                    g.cells[(i, j, k)] = best[1]
    for n in range(6):  # leaf sprays round the ring: front, back and outer edge in turn
        th = math.tau * (n + 0.3) / 6
        u, w = Vector((math.cos(th), 0, math.sin(th))), Vector((-math.sin(th), 0, math.cos(th)))
        base = Rc * u
        side = (Vector((0, -1, 0)), Vector((0, 1, 0)), u)[n % 3]
        for m, (tt, key) in enumerate(((1, "Leaf"), (-1, "LeafL"))):
            tip = base + side * 2.0 + u * 1.2 + w * (3.4 * tt)
            g.cap(key, base + side * 1.0 + u * 0.4, tip, 1.1, 0.35, flat=True)
    for n in range(4):  # white flowers with gold hearts on the front and back faces
        th = math.tau * (n + 0.6) / 4
        x, z = Rc * math.cos(th), Rc * math.sin(th)
        y = -2.0 if n % 2 == 0 else 1.0
        box(g, "Petal", (x - 1.5, y, z - 0.5), (x + 1.5, y + 1, z + 0.5))
        box(g, "Petal", (x - 0.5, y, z - 1.5), (x + 0.5, y + 1, z + 1.5))
        box(g, "Gold", (x - 0.5, y + (-0.5 if y < 0 else 0.5), z - 0.5), (x + 0.5, y + (0.5 if y < 0 else 1.5), z + 0.5))
    for th in (-30, -90, -150):  # each stem starts on a cell centre inside the braid and drops 1 stud clear of its outside
        x = math.floor(Rc * math.cos(math.radians(th))) + 0.5
        z = math.floor(Rc * math.sin(math.radians(th))) + 0.5
        lantern(g, (x, 0.5, z), r=1.9, stem=math.ceil(z + math.sqrt((Rc + wrap + tube) ** 2 - x * x) + 1.0))
    p.prune()
    return p


@prop(14, (170, 255, 130))
def LeafIsle():
    """a giant curled leaf floating as an island: a pointed blade (green top with a pale raised midrib and dark side
    veins, a paler underside) cupped up at its edges, its tip curling up and its stalk curling down behind; on it a moss
    garden of two mounds, two fern sprays and five mushrooms with glowing caps"""
    p = P(TREE)
    g = p.grid(1.0)
    L = 19.0

    def hw(x):
        t = (x + L) / (2 * L)
        return 0 if not 0 <= t <= 1 else 12.5 * math.sin(math.pi * t) ** 0.85 * (1 - 0.25 * t)

    def zs(x, y):
        t = (x + L) / (2 * L)
        return 0.06 * y * y + 7 * max(0.0, (t - 0.7) / 0.3) ** 2 + 2.5 * max(0.0, (0.12 - t) / 0.12) ** 2

    g._fill("Leaf", (-L, -13, -1), (L, 13, 18), lambda x, y, z: abs(y) <= hw(x) and
            zs(x, y) - 0.7 - 0.13 * abs(y) - (3 if x > 7 else 0) * 0.5 <= z <= zs(x, y) + 0.8, None)
    g.paint("Rib", lambda x, y, z: abs(y) < 0.8)
    g._fill("Rib", (-L, -1, -1), (L * 0.8, 1, 14), lambda x, y, z: abs(y) < 0.8 and zs(x, y) + 0.8 < z <= zs(x, y) + 1.8,
            None)
    g.paint("LeafD", lambda x, y, z: abs(y) > 1.5 and abs((x - 1.1 * abs(y)) % 6.5 - 3.25) < 0.55, only=["Leaf"])
    for (i, j, k) in bottoms(g):
        if g.cells[(i, j, k)] == "Leaf":
            g.cells[(i, j, k)] = "LeafL"
    path(g, "Vine", ((-18, 0, 1.2), (-21.5, 0, 0.6), (-24, 0, -1.4), (-24.6, 0, -4), (-23, 0, -5.6)), 1.2, 0.7)
    for cc, rr, key in (((-4, 0.5, 0), (8, 5.5, 3.0), "Moss"), ((4.5, -1, 0), (4.5, 4, 2.4), "MossL")):
        g._fill(key, Vector(cc) - Vector(rr), Vector(cc) + Vector(rr), lambda x, y, z, cc=cc, rr=rr:
                sum(((p_ - c_) / r_) ** 2 for p_, c_, r_ in zip((x, y, z), cc, rr)) <= 1 and z > zs(x, y) + 0.8, None)
    f = g
    for x, y, h, r in ((-7, 2.6, 4.5, 1.7), (-2.5, -3.2, 3.2, 1.3), (2.2, 2.8, 5.5, 2.0), (6.5, -1.2, 3.6, 1.4),
                       (-10.5, -1.4, 2.6, 1.1)):
        f.cap("Stalk", (x, y, 0.5), (x, y, 1.5 + h), 0.55, 0.45, flat=True)
        f._fill("Glow", (x - r, y - r, 1 + h), (x + r, y + r, 2.6 + h), lambda px, py, pz, x=x, y=y, h=h, r=r:
                pz >= 1.3 + h and ((px - x) / r) ** 2 + ((py - y) / r) ** 2 + ((pz - 1.3 - h) / (r * 0.7)) ** 2 <= 1, None)
    for x, y in ((-10, -4.5), (8.5, 3)):
        for m in range(4):
            a = math.tau * m / 4 + x
            dx, dy = math.cos(a), math.sin(a)
            path(f, "Fern" if m % 2 else "LeafL", [(x, y, 1.2), (x + 1.4 * dx, y + 1.4 * dy, 3.8),
                                                    (x + 3 * dx, y + 3 * dy, 4.6), (x + 4.2 * dx, y + 4.2 * dy, 3.6)], 0.75, 0.6)
    p.prune()
    return p


@prop(14, (255, 214, 110))
def LanternFruit():
    """a glowing gold lantern-fruit: a Glow core showing between eight raised amber skin ribs (the glass skin's frame),
    a tiny two-armed pinwheel galaxy of white star dots on its front and back, a dark green calyx, a curled stem with two
    leaves on top and a gold drip tip below"""
    p = P(TREE)
    g = p.grid(0.75)
    rx, rz = 6.0, 7.0
    g.ell("Glow", (0, 0, 0), (rx, rx, rz), flat=True)

    def galaxy(x, z):
        r, a = math.hypot(x, z), math.atan2(z, x)
        if r < 1.0:
            return True
        arm = min(abs((a - 0.7 * r - math.pi * s + math.pi) % math.tau - math.pi) for s in (0, 1)) * r
        return 1.2 < r < 5.2 and arm < 0.5 and math.floor(r / 0.75) % 2 == 0
    g.paint("Star", lambda x, y, z: abs(y) > 3.5 and galaxy(x if y < 0 else -x, z), only=["Glow"])
    g._fill("Skin", (-rx - 1, -rx - 1, -rz - 1), (rx + 1, rx + 1, rz + 1), lambda x, y, z:
            (x / (rx + 0.6)) ** 2 + (y / (rx + 0.6)) ** 2 + (z / (rz + 0.6)) ** 2 <= 1 and
            (abs((math.atan2(y, x) * 8 / math.tau) % 1 - 0.5) < 0.17 or abs(z) > rz * 0.86) and
            (x / (rx - 0.8)) ** 2 + (y / (rx - 0.8)) ** 2 + (z / (rz - 0.8)) ** 2 > 1, None)
    for m in range(5):
        a = math.tau * m / 5
        g.cap("LeafD", (0, 0, rz - 0.2), (2.8 * math.cos(a), 2.8 * math.sin(a), rz - 1.6), 1.0, 0.4, flat=True)
    path(g, "Bark", ((0, 0, rz), (0.3, 0, rz + 2.6), (1.4, 0, rz + 4.3), (3.2, 0, rz + 4.8)), 0.75, 0.45)
    blade(g, "Leaf", (0.4, 0, rz + 2.4), (-5.2, -1.2, rz + 4.2), 2.0, 0.45, mid="LeafL")
    blade(g, "Leaf", (0.6, 0, rz + 2.8), (5.0, 1.6, rz + 2.4), 1.8, 0.45, mid="LeafL")
    g.cap("GoldD", (0, 0, -rz + 0.3), (0, 0, -rz - 1.8), 0.9, 0.35, flat=True)
    p.prune()
    return p


@prop("mega", (255, 214, 110))
def WorldTreeCrown():
    """the World Tree rising out of the mist: a flat-based bank of pale green mist round its foot, a tall ridged bark
    trunk with two gold sap veins rising into a broad stepped crown disc (deep green under, green on top) dotted with gold
    lantern lights over its top and lanterns hanging under its rim. No roots or branches: the mist and the crown hid
    them"""
    p = P(TREE)
    m = p.grid(4.0)
    m.ell("Leaf", (0, 0, 36), (44, 44, 11), flat=True)
    for n in range(8):
        a = math.tau * n / 8 + 0.2
        m.ell("Leaf", (40 * math.cos(a), 40 * math.sin(a), 33 + 3 * hsh(n, 5)), (15, 15, 8), flat=True)
    for n in range(4):
        a = math.tau * n / 4 + 0.9
        m.ell("Leaf", (22 * math.cos(a), 22 * math.sin(a), 44), (12, 12, 6), flat=True)
    m.paint("LeafD", lambda x, y, z: z < 32)
    for (i, j), k in top_cells(m).items():
        h = hsh(i, j, 23)
        m.cells[(i, j, k)] = "Glow" if h < 0.08 else m.cells[(i, j, k)]
    for (i, j, k) in bottoms(m):
        if math.hypot(i + 0.5, j + 0.5) * 4 > 26 and hsh(i, j, k, 25) < 0.06:
            m.cells[(i, j, k - 1)] = "Glow"
    c = X.Vox(4.0, {})
    c.ell("Mist", (0, 0, -40), (26, 26, 8), flat=True)
    for n in range(5):
        a = math.tau * n / 5 + 0.4
        c.ell("Mist", (25 * math.cos(a), 25 * math.sin(a), -40 + 2 * hsh(n, 3)), (12, 12, 7), flat=True)
    c.carve(lambda x, y, z: z < -44)
    c.paint("MistD", lambda x, y, z: z < -40)
    merge(m, c)
    t = p.grid(2.0)  # 2 divides the crown's 4, so clip leaves no coplanar faces (a 3-stud trunk z-fought the crown)

    def trunk(x, y, z):
        r = 11 - 5 * (z + 44) / 74
        return -44 <= z <= 30 and abs(x) <= r and abs(y) <= r and abs(x) + abs(y) <= r * 1.5
    t._fill("Bark", (-12, -12, -44), (12, 12, 30), trunk, None)
    t.paint("BarkD", lambda x, y, z: (math.atan2(y, x) * 10 / math.tau) % 1 < 0.28)
    for a0 in (-2.0, -1.0):
        t.paint("Glow", lambda x, y, z, a0=a0: abs(math.atan2(y, x) - a0 - 0.12 * math.sin(z / 5)) < 0.09 and
                -30 < z < 22, only=["Bark"])
    clip(t, m)
    p.prune(12)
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
    if sp.get("ring"):
        row["ring"] = ring_fit(p)
        print("RING %s inner_ratio %.4f axis %s beat_r %d (inner %.1f)" % (name, row["ring"]["inner_ratio"], row["ring"]["axis"],
              row["ring"]["beat_r"], row["ring"]["inner_ratio"] * row["ring"]["beat_r"]))
    print("ZFIGHT %s %d" % (name, zfight(main + glow)))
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
