"""vox_models: the pixel / voxel versions of Constellation's pets, eggs, islands and columns (owner, 2026-12-07).

  "<blender.exe>" -b --factory-startup -P tools/art/vox_models.py -- SkyChick Egg_1 ...   (or: -- all)

Writes assets/models/Vox/<Name>.glb + .blend and merges assets/models/Vox/build_info.json (same fields as models.py).
Design source: the Claude Design board "Constellation Pixel Art" (palette ramps, cell sizes and the reference per model).
"""
import json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artlib as A  # noqa: E402
import voxlib as X  # noqa: E402
from mathutils import Vector  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "models", "Vox")
REG = {}


def spec(kind, grounded, refs, attach=False):
    """attach: built around the UpperTorso centre at the origin; build_info gets attachCFrame like models.py"""
    def deco(fn):
        REG[fn.__name__] = dict(kind=kind, grounded=grounded, refs=refs, build=fn, attach=attach)
        return fn
    return deco


# ------------------------------------------------------------------------------------------------ pets

# Pet kits v3 (plan 2026-12-07, clean voxel): 0.25-stud cells, tone bands from the form normal's height only (light
# top, base middle, darker underside), no AO or speckle. Eyes are painted flush on the face (never protruding) with a two-cell shine, and
# moving parts leave as their own objects (WingL / WingR / Tail) so PetVisualController can flap and sway them.
PS = 0.25


def _recess(v, key, cells, depth=1):
    """set front-view cells (i, k) into the face: drop the first `depth` cells of each column, paint the next one"""
    cols = {}
    for (i, j, k) in v.cells:
        cols.setdefault((i, k), []).append(j)
    for q in cells:
        js = sorted(cols.get(q, []))
        for j in js[:depth]:
            del v.cells[(q[0], j, q[1])]
            v.nrm.pop((q[0], j, q[1]), None)
        if len(js) > depth:
            v.cells[(q[0], js[depth], q[1])] = key
            v.nrm[(q[0], js[depth], q[1])] = None


def _paint_front(v, key, cells):
    """paint the first cell seen from the front in each listed (i, k) column"""
    cols = {}
    for (i, j, k) in v.cells:
        cols.setdefault((i, k), []).append(j)
    for q in cells:
        if q in cols:
            j = min(cols[q])
            v.cells[(q[0], j, q[1])] = key
            v.nrm[(q[0], j, q[1])] = None


def _eyes(v, ci, ck, depth=0):
    """two cute eyes: a solid 2 x 3 cell block whose lower-left cell sits at column ci, row ck (right eye; the left eye
    is the mirror), flush with the face, one white shine cell at the screen-left top of both. (A 3 x 4 eye with cut
    corners left a plus shape that read as a dark cross; recessed eyes read as slits on a round face.)"""
    for cols in ((ci, ci + 1), (-2 - ci, -1 - ci)):
        _recess(v, "Eye", [(c, ck + dk) for c in cols for dk in (0, 1, 2)], depth)
        _paint_front(v, "Shine", [(cols[0], ck + 2)])


@spec("Pet", True, ["REF-104"])
def SkyChick():
    # REF-104 (bird kit, Common): one round yellow ball, white belly, orange beak and feet, a two-feather tuft, stubby
    # side wings (their own parts, they flap), big glossy eyes set into the face, pink cheeks.
    pal = {"Yellow": [(222, 150, 20), (248, 186, 30), (255, 210, 52), (255, 232, 110)],
           "Belly": [(196, 200, 214), (230, 232, 240), (250, 250, 252), (255, 255, 255)],
           "Orange": [(178, 70, 18), (230, 108, 30), (250, 140, 46), (255, 180, 92)],
           "Eye": [(40, 26, 40)], "Shine": [(255, 255, 255)], "Blush": [(255, 150, 160)]}
    v = X.Vox(PS, pal, clean=True)
    v.ell("Yellow", (0, 0, 2.15), (1.75, 1.6, 1.9))
    v.ell("Belly", (0, -0.5, 1.5), (1.3, 1.2, 1.15))
    v.carve(lambda x, y, z: z < 0.45)
    for sx in (1, -1):
        v.box("Orange", (sx * 0.55 - 0.3, -0.75, 0.0), (sx * 0.55 + 0.3, 0.2, 0.45))     # legs and feet
        v.box("Orange", (sx * 0.55 - 0.4, -1.05, 0.0), (sx * 0.55 + 0.4, -0.75, 0.22))   # toes
    v.cap("Yellow", (0.0, -0.1, 3.85), (-0.4, 0.05, 4.65), 0.4, 0.3)    # tuft: two round feathers
    v.cap("Yellow", (0.1, -0.05, 3.85), (0.5, 0.1, 4.45), 0.36, 0.28)
    v.box("Orange", (-0.4, -1.95, 2.05), (0.4, -1.25, 2.5))             # beak: 4 x 2 upper, 2 x 1 lower
    v.box("Orange", (-0.2, -1.75, 1.8), (0.2, -1.25, 2.0))
    _eyes(v, 2, 10)
    for c in (4, 5):
        _paint_front(v, "Blush", [(c, 8), (-1 - c, 8)])
    parts = {"Body": v}
    for nm, sx in (("WingL", 1), ("WingR", -1)):   # WingL on Blender +X = Roblox -X, the pet's left
        w = X.Vox(PS, pal, clean=True)
        w.ell("Yellow", (sx * 1.66, 0.1, 2.0), (0.42, 0.72, 0.95))
        w.cap("Yellow", (sx * 1.8, 0.15, 1.6), (sx * 2.08, 0.3, 0.95), 0.36, 0.2)
        parts[nm] = w
    return parts


@spec("Pet", True, ["REF-146", "REF-147"])
def CosmicLion():
    # REF-146 (four-legged kit, Legendary): a gold cub with a huge faceted galaxy mane (eight alternating purple facets
    # with star sparkles) framing a round head, cream muzzle and paws, pink nose, round ears, big eyes, four short legs,
    # and a tail with a purple star tuft (its own part, it sways).
    pal = {"Gold": [(196, 128, 24), (234, 166, 40), (250, 196, 64), (255, 224, 116)],
           "Cream": [(214, 190, 146), (240, 222, 184), (252, 240, 212), (255, 250, 236)],
           "ManeA": [(54, 24, 112), (88, 38, 164), (120, 56, 202), (154, 94, 230)],
           "ManeB": [(66, 28, 134), (108, 46, 188), (142, 72, 222), (180, 122, 242)],
           "Pink": [(244, 140, 162)], "Eye": [(40, 26, 40)], "Shine": [(255, 255, 255)], "Star": [(255, 246, 210)]}
    v = X.Vox(PS, pal, clean=True)
    for sx in (1, -1):
        for y in (-0.55, 1.55):
            v.box("Gold", (sx * 0.62 - 0.33, y - 0.33, 0.3), (sx * 0.62 + 0.33, y + 0.33, 1.4))
            v.box("Cream", (sx * 0.62 - 0.36, y - 0.42, 0.0), (sx * 0.62 + 0.36, y + 0.36, 0.34))  # paws
    v.ell("Gold", (0, 0.5, 1.75), (1.15, 1.6, 0.95))
    # mane: an octagonal dome around the head, eight facets alternating two purples
    R, cy, cz = 2.2, -0.5, 3.0
    def oct_r(dx, dz):
        a = math.atan2(dz, dx)
        seg = math.tau / 8
        return math.hypot(dx, dz) * math.cos(((a + seg / 2) % seg) - seg / 2) / math.cos(seg / 2)
    for (key, par) in (("ManeA", 0), ("ManeB", 1)):
        def inside(x, y, z, par=par):
            dx, dz = x, z - cz
            d = oct_r(dx, dz)
            if d > R or abs(y - cy) > 1.2 * (1 - 0.55 * (d / R) ** 2):
                return False
            return int(((math.atan2(dz, dx) + math.tau) % math.tau) // (math.tau / 8)) % 2 == par
        def normal(x, y, z):
            return Vector((x / R, (y - cy) * 0.6, (z - cz) / R)).normalized()
        v._fill(key, (-R, cy - 1.25, cz - R), (R, cy + 1.25, cz + R), inside, normal)
    v.ell("Gold", (0, -1.35, 3.0), (1.2, 0.95, 1.1))                      # head
    for sx in (1, -1):
        v.ell("Gold", (sx * 0.9, -1.25, 3.95), (0.38, 0.24, 0.38))          # round ears
    v.ell("Cream", (0, -2.12, 2.55), (0.64, 0.4, 0.42))                   # muzzle
    v.box("Pink", (-0.25, -2.62, 2.76), (0.25, -2.3, 3.0))                # nose
    _eyes(v, 1, 11)
    for c in (3,):
        _paint_front(v, "Pink", [(c, 15), (-1 - c, 15)])                   # inner ears
    stars = [(-1.35, 4.05, False), (1.45, 3.55, True), (-1.6, 2.45, True), (1.6, 2.0, False), (-1.05, 1.3, False),
             (1.1, 1.2, False), (0.35, 4.55, False)]  # fixed sparkle spots between the head and the rim
    for x, z, plus in stars:
        i, k = math.floor(x / PS), math.floor(z / PS)
        _paint_front(v, "Star", [(i, k)] + ([(i + 1, k), (i - 1, k), (i, k + 1), (i, k - 1)] if plus else []))
    t = X.Vox(PS, pal, clean=True)
    t.cap("Gold", (0, 2.0, 1.95), (0, 2.85, 2.85), 0.15, 0.13)
    t.ell("ManeB", (0, 2.95, 3.05), (0.3, 0.32, 0.36))
    _paint_front(t, "Star", [(0, 12), (-1, 12)])
    return {"Body": v, "Tail": t}


# ------------------------------------------------------------------------------------------------ islands (REF-057, REF-010, REF-026)
# Blocky sky islands: an irregular grass top (2-stud cells, 4-stud checker in two greens) with divots notched into the
# rim, a grass lip that drips over the dirt, and a body shaped like an upside-down stepped cone that tapers to an
# off-centre point, with smaller hanging cones and rock stubs (owner 2026-12-07: v1 read as straight columns). The grass
# top is the highest cell layer, so the model's bounding-box top IS the walkable top (Corridor.luau places it so).

GRASS = {"GrassA": [(96, 196, 60), (116, 216, 72), (136, 232, 86), (172, 246, 120)],
         "GrassB": [(78, 176, 50), (98, 198, 62), (116, 216, 74), (150, 234, 104)]}
DIRT = {"DirtA": [(150, 92, 52), (176, 112, 64), (198, 132, 78), (218, 156, 98)],
        "DirtB": [(132, 80, 46), (158, 98, 56), (180, 116, 68), (204, 140, 88)],
        "DirtC": [(166, 108, 64), (192, 130, 78), (214, 152, 94), (232, 176, 116)],
        "RockA": [(120, 124, 140), (146, 150, 166), (170, 174, 188), (196, 200, 212)],
        "RockB": [(104, 108, 124), (128, 132, 150), (152, 156, 172), (178, 182, 198)]}


def _noise2(seed):
    """cheap value noise on a 2D lattice (smooth enough for rims and depths)"""
    import random as _r
    rnd = _r.Random(seed)
    table = {}
    def g(ix, iy):
        if (ix, iy) not in table:
            table[(ix, iy)] = rnd.random()
        return table[(ix, iy)]
    def n(x, y):
        ix, iy = math.floor(x), math.floor(y); fx, fy = x - ix, y - iy
        sx, sy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        a = g(ix, iy) + (g(ix + 1, iy) - g(ix, iy)) * sx
        b = g(ix, iy + 1) + (g(ix + 1, iy + 1) - g(ix, iy + 1)) * sx
        return a + (b - a) * sy
    return n


def island(r, s, depth, seed, pal_grass=GRASS, divots=7, points=6, p=2.0, rim_amp=1.0, tier=2, lobes=2):
    """Inverted stepped cone (REF-026 silhouette, REF-057 steps): a wide grass slab whose dirt body narrows tier by
    tier into one off-centre point, with `lobes` smaller hanging cones and `points` short rock stubs under the ledges."""
    import random as _r
    rnd = _r.Random(seed)
    v = X.Vox(s, {**pal_grass, **DIRT})
    n1, n2 = _noise2(seed), _noise2(seed + 99)
    N = int(math.ceil(r / s)) + 2
    gk = list(pal_grass)
    nz = max(4, int(round(depth / s)))
    notch = [(rnd.uniform(0, math.tau), rnd.uniform(0.14, 0.26)) for _ in range(divots)]

    def rim(a):
        rr = r * (1 - 0.18 * rim_amp + 0.24 * rim_amp * n1(math.cos(a) * 2.2 + 5, math.sin(a) * 2.2 + 5))
        for na, nw in notch:
            d = abs((a - na + math.pi) % math.tau - math.pi)
            if d < nw * 0.5:
                rr -= s * 2 * (1 - d / (nw * 0.5)) + s * 0.6
        return rr

    def dist(x, y):
        return math.hypot(x, y) if p == 2.0 else (abs(x) ** p + abs(y) ** p) ** (1 / p)

    # each tier keeps a slightly random share of the radius so the steps are uneven, and the axis drifts toward the tip
    ta = rnd.uniform(0, math.tau)
    tip = (math.cos(ta) * r * 0.22, math.sin(ta) * r * 0.22)
    tiers = nz // tier + 1
    jit = [rnd.uniform(-0.07, 0.07) for _ in range(tiers + 1)]

    def body(L, x, y):
        """inside the main cone at layer L (0 = grass top)?"""
        tz = (L // tier) * tier / nz  # stepped depth fraction
        if L <= 1:
            f = 1.0 - 0.04 * L  # grass slab overhangs the first dirt layer
        else:
            f = max(0.0, (1 - tz) ** 0.75 + jit[L // tier] * (1 - tz))
        cx, cy = tip[0] * tz ** 1.4, tip[1] * tz ** 1.4
        dx, dy = x - cx, y - cy
        return dist(dx, dy) <= rim(math.atan2(dy, dx)) * f, tz

    # smaller hanging cones under the rim (start below the slab, end above the main tip)
    lob = []
    for k in range(lobes):
        a = ta + math.pi * (0.7 + 0.6 * k / max(1, lobes - 1)) + rnd.uniform(-0.3, 0.3)
        rr = r * rnd.uniform(0.26, 0.36)
        dd = r * rnd.uniform(0.42, 0.58)
        lob.append((math.cos(a) * dd, math.sin(a) * dd, rr, int(nz * rnd.uniform(0.18, 0.3)), int(nz * rnd.uniform(0.5, 0.7))))
    # rock stubs: 1-2 cell wide stalks hanging a few tiers under the lowest ledge around the cone
    stubs = []
    for _ in range(points):
        a = rnd.uniform(0, math.tau)
        stubs.append((a, rnd.uniform(0.45, 0.8), rnd.randint(2, 4) * tier))

    for L in range(nz + tier * 2):
        k = -1 - L
        for i in range(-N, N):
            for j in range(-N, N):
                x, y = (i + 0.5) * s, (j + 0.5) * s
                inside, tz = body(L, x, y) if L < nz else (False, 1.0)
                if not inside:
                    for lx, ly, lr, z0, z1 in lob:
                        if z0 <= L <= z1:
                            lz = ((L - z0) // tier * tier) / max(1, z1 - z0)
                            if math.hypot(x - lx, y - ly) <= lr * (1 - lz) ** 0.8:
                                inside, tz = True, max(tz, 0.55 + 0.45 * lz)
                                break
                if not inside:
                    continue
                chk = ((i // 2) + (j // 2)) % 2
                if L == 0:
                    key = gk[chk]
                elif L == 1 and not body(2, x, y)[0]:
                    key = gk[chk]  # grass lip on the overhang
                else:
                    rocky = tz > 0.5 + 0.18 * (n2(x / (r * 0.3), y / (r * 0.3)) - 0.5) * 2
                    band = ((L // tier) + (i // 3 + j // 3) % 2) % 3
                    blk = ((i // 2) * 7 + (j // 2) * 13 + L // 2 * 5) % 3
                    key = ("RockA", "RockB", "RockA")[blk] if rocky else ("DirtA", "DirtB", "DirtC")[band]
                v.cells[(i, j, k)] = key
                v.nrm[(i, j, k)] = None
    # the main tip: a short 1-cell spike under the lowest cone cell
    low = min((c for c in v.cells), key=lambda c: c[2])
    for d in range(1, tier + 1):
        v.cells[(low[0], low[1], low[2] - d)] = "RockB"; v.nrm[(low[0], low[1], low[2] - d)] = None
    # stubs: chunky 2x2 rock teeth under the ledge at that angle, narrowing to one cell (not thin sticks)
    for a, fr, ln in stubs:
        i, j = int(math.floor(math.cos(a) * r * fr / s)), int(math.floor(math.sin(a) * r * fr / s))
        foot = [(i + di, j + dj) for di in (0, 1) for dj in (0, 1)]
        col = [c[2] for c in v.cells if (c[0], c[1]) in foot]
        if len(col) < 4 or min(col) > -3:
            continue
        base = max(min(c[2] for c in v.cells if (c[0], c[1]) == f) for f in foot)  # the shallowest of the four bottoms
        ln = max(2, ln // 2)
        for d in range(1, ln + 1):
            for f in (foot if d <= ln // 2 + 1 else foot[:1]):
                key = (f[0], f[1], base - d)
                v.cells[key] = "RockA" if d < ln else "RockB"; v.nrm[key] = None
    # grass drips: short grass runs down the overhang at random spots (REF-057 lip)
    for (i, j, k), key in list(v.cells.items()):
        if k == -2 and key in gk and rnd.random() < 0.25 and (i, j, -3) in v.cells:
            v.cells[(i, j, -3)] = key
    # divots in the top: a few one-cell-deep dips (never raised, so the top stays the bounding-box top)
    for _ in range(int(r / s * 0.3)):
        ci, cj = rnd.randint(-N // 2, N // 2), rnd.randint(-N // 2, N // 2)
        for di in range(rnd.randint(1, 2)):
            for dj in range(rnd.randint(1, 2)):
                if (ci + di, cj + dj, -2) in v.cells and (ci + di, cj + dj, -1) in v.cells:
                    del v.cells[(ci + di, cj + dj, -1)]
                    v.cells[(ci + di, cj + dj, -2)] = gk[((ci + di) // 2 + (cj + dj) // 2) % 2]
    return v


@spec("Prop", False, ["REF-057", "REF-026"])
def VoxIsland():
    return island(22, 2.0, 30, seed=7, lobes=2, points=4)


@spec("Prop", False, ["REF-057", "REF-010"])
def VoxIslandBig():
    return island(40, 2.0, 52, seed=21, divots=11, points=8, lobes=3)


@spec("Prop", False, ["REF-026", "REF-057"])
def HubUnderside():
    # under the 220 x 220 hub floor: a rounded-square voxel body (4-stud cells) that stays inside the floor footprint
    return island(108, 4.0, 96, seed=42, divots=14, points=12, p=7.0, rim_amp=0.3, lobes=4)


@spec("Prop", True, ["REF-057"])
def VoxTree():
    # blocky round tree: 2-stud cells, trunk 1 x 1 x 3, canopy a lumpy block in two greens with a lit top
    s = 1.0
    v = X.Vox(s, {"Trunk": [(84, 50, 28), (110, 68, 38), (134, 86, 50), (160, 110, 66)],
                  "Leaf": [(40, 120, 44), (58, 156, 56), (82, 190, 70), (128, 224, 100)],
                  "Leaf2": [(34, 104, 40), (50, 138, 50), (70, 170, 62), (110, 206, 88)]})
    v.box("Trunk", (-0.9, -0.9, 0), (0.9, 0.9, 5.2))
    for c, rr in (((0, 0, 7.2), (3.6, 3.6, 2.9)), ((1.6, 0.8, 8.8), (2.2, 2.2, 2.0)), ((-1.4, -1.0, 8.4), (2.0, 2.2, 1.9)),
                  ((0.2, -1.6, 6.2), (2.6, 2.0, 1.8))):
        v.ell("Leaf", c, rr)
    v.speckle("Leaf2", "Leaf", 0.3, seed=3)
    return v


@spec("Prop", True, ["REF-057"])
def VoxTreePink():
    s = 1.0
    v = X.Vox(s, {"Trunk": [(96, 70, 40), (124, 92, 54), (150, 114, 68), (176, 140, 90)],
                  "Bloom": [(214, 120, 160), (238, 160, 196), (255, 196, 222), (255, 228, 240)],
                  "Bloom2": [(232, 232, 240), (246, 246, 250), (255, 255, 255), (255, 255, 255)]})
    v.box("Trunk", (-0.9, -0.9, 0), (0.9, 0.9, 6.2))
    v.cap("Trunk", (0, 0, 5.5), (2.2, 0.6, 7.4), 0.7, 0.5)
    for c, rr in (((0.5, 0, 8.6), (3.8, 3.4, 2.6)), ((2.4, 0.8, 9.6), (2.2, 2.0, 1.8)), ((-1.8, -0.6, 9.2), (2.2, 2.4, 1.8))):
        v.ell("Bloom", c, rr)
    v.speckle("Bloom2", "Bloom", 0.22, seed=5)
    return v


# ------------------------------------------------------------------------------------------------ Roman column
# Gate_1's pillars (owner: "high quality, think ancient Roman pillar"): a Corinthian column in white marble at 0.5-stud
# cells. Square plinth, two torus mouldings over a scotia, an entasis shaft with 20 flutes, a gold astragal, a bell
# capital with two rows of acanthus leaves curling out, corner volutes, and a concave-sided abacus. Bottom-centre pivot.

MARBLE = {"Marble": [(176, 178, 196), (214, 214, 226), (240, 238, 244), (255, 253, 248)],
          "Vein": [(160, 162, 182), (196, 196, 212), (222, 222, 232), (240, 240, 246)],
          "Gold": [(170, 112, 30), (214, 156, 44), (246, 198, 72), (255, 234, 150)],
          "Leaf": [(186, 190, 200), (222, 224, 232), (246, 246, 250), (255, 255, 255)],
          "Flute": [(140, 142, 166), (172, 174, 196), (196, 198, 216), (218, 218, 232)]}


def roman_column(H, R, s=0.5, flutes=20):
    v = X.Vox(s, MARBLE)
    plinth, b1, b2, b3 = 1.5, 2.6, 3.1, 3.9           # tops of plinth, lower torus, scotia, upper torus
    cap0 = H - 8.0                                     # shaft top / astragal
    v.box("Marble", (-R * 1.42, -R * 1.42, 0), (R * 1.42, R * 1.42, plinth))
    v.box("Gold", (-R * 1.42 - 0.01, -R * 1.42 - 0.01, plinth - 0.5), (R * 1.42 + 0.01, R * 1.42 + 0.01, plinth))
    v.cyl("Marble", (0, 0), R * 1.3, plinth, b1)
    v.cyl("Marble", (0, 0), R * 1.12, b1, b2)
    v.cyl("Marble", (0, 0), R * 1.2, b2, b3)
    # shaft with entasis (slight swell low, taper high) and flutes
    def shaft_r(z):
        u = (z - b3) / (cap0 - b3)
        return R * (1.0 + 0.04 * math.sin(math.pi * min(u * 1.6, 1.0))) * (1 - 0.12 * u)
    def inside_shaft(x, y, z):
        if not (b3 <= z <= cap0):
            return False
        d = math.hypot(x, y); rr = shaft_r(z)
        if d > rr:
            return False
        a = math.atan2(y, x) % (math.tau / flutes) - math.tau / flutes / 2
        return not (d > rr - 0.62 and abs(a) * d < 0.5)
    def n_shaft(x, y, z):
        from mathutils import Vector
        return Vector((x, y, 0)).normalized()
    v._fill("Marble", (-R * 1.1, -R * 1.1, b3), (R * 1.1, R * 1.1, cap0), inside_shaft, n_shaft)
    # fillets: flute ends stop short of the mouldings (solid rings top and bottom)
    def flute_floor(x, y, z):
        if not (b3 + 1.0 < z < cap0 - 1.0):
            return False
        d = math.hypot(x, y); rr = shaft_r(z)
        a = math.atan2(y, x) % (math.tau / flutes) - math.tau / flutes / 2
        return rr - 1.25 < d <= rr - 0.62 and abs(a) * d < 0.62
    v.paint("Flute", flute_floor, only={"Marble"}, flat=False)
    v.cyl("Marble", (0, 0), R * 1.04, b3, b3 + 1.0)
    v.cyl("Marble", (0, 0), shaft_r(cap0) * 1.0, cap0 - 1.0, cap0)
    v.cyl("Gold", (0, 0), shaft_r(cap0) + 0.45, cap0, cap0 + 0.6)                 # astragal
    # bell + acanthus
    bell0, bell1 = cap0 + 0.6, H - 1.6
    v._fill("Marble", (-R * 1.6, -R * 1.6, bell0), (R * 1.6, R * 1.6, bell1),
            lambda x, y, z: math.hypot(x, y) <= shaft_r(cap0) * (1 + 0.28 * (z - bell0) / (bell1 - bell0)),
            lambda x, y, z: __import__("mathutils").Vector((x, y, 0.2)).normalized())
    for row, (z0, h, rr, n, off) in enumerate(((bell0, 3.0, R * 1.1, 8, 0.0), (bell0 + 1.9, 3.1, R * 1.2, 8, math.pi / 8))):
        for k in range(n):
            a = off + k * math.tau / n
            ca, sa = math.cos(a), math.sin(a)
            bx, by = ca * rr * 0.92, sa * rr * 0.92
            # leaf body: a flattened capsule up the bell, its tip curling outward and down
            v.cap("Leaf", (bx, by, z0 + 0.3), (ca * rr * 1.12, sa * rr * 1.12, z0 + h * 0.8), 0.95, 0.7)
            v.cap("Leaf", (ca * rr * 1.12, sa * rr * 1.12, z0 + h * 0.8), (ca * rr * 1.48, sa * rr * 1.48, z0 + h * 0.66), 0.65, 0.4)
            v.cap("Gold", (ca * rr * 1.48, sa * rr * 1.48, z0 + h * 0.66), (ca * rr * 1.55, sa * rr * 1.55, z0 + h * 0.42), 0.42, 0.28)
    # corner volutes: scrolls under the abacus corners
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        ca, sa = math.cos(a), math.sin(a)
        c = (ca * R * 1.55, sa * R * 1.55, bell1 - 0.9)
        pts = []
        for t in range(14):
            th = t / 13 * math.tau * 1.1
            rad = 0.95 * (1 - t / 16)
            pts.append((c[0] + ca * rad * math.cos(th), c[1] + sa * rad * math.cos(th), c[2] + rad * math.sin(th)))
        for p0, p1 in zip(pts, pts[1:]):
            v.cap("Gold", p0, p1, 0.32, 0.3)
        v.cap("Marble", (ca * R * 0.9, sa * R * 0.9, bell1 - 0.6), c, 0.45, 0.4)
    # abacus: square slab with concave sides and a gold edge
    A_ = R * 1.78
    def inside_abacus(x, y, z):
        if not (bell1 <= z <= H):
            return False
        for u in (x, y):
            pass
        ax, ay = abs(x), abs(y)
        cx = A_ - 0.55 * (1 - (ay / A_) ** 2)  # concave: the middle of each side is pulled in
        cy = A_ - 0.55 * (1 - (ax / A_) ** 2)
        return ax <= cx and ay <= cy
    v._fill("Marble", (-A_, -A_, bell1), (A_, A_, H), inside_abacus, None)
    v.paint("Gold", lambda x, y, z: bell1 + 0.45 < z < bell1 + 0.95 and (abs(x) > A_ - 1.1 or abs(y) > A_ - 1.1), only={"Marble"})
    v.speckle("Vein", "Marble", 0.07, seed=11)
    return v


@spec("Prop", True, ["REF-030", "REF-211"])
def RomanColumn():
    return roman_column(64.0, 3.25)


# ------------------------------------------------------------------------------------------------ main

# ------------------------------------------------------------------------------------------------ wings (REF-034..051)
# One feathered wing builder for all six tiers (owner 2026-12-07: wings in the same pixel style; reuse, don't remake).
# Built around the UpperTorso centre (origin; character faces -Y, back = +Y): a covert arm arching up to the wrist, a fan
# of primaries under it, swept back 15 degrees. Tiers differ only by palette, span, feather count, tip cut and one
# accent pattern. Cell 0.2 studs, like the pets.

def wing(pal, span=1.0, n=7, tip="round", accent=None, seed=1):
    import random as _r
    rnd = _r.Random(seed)
    s = 0.2
    v = X.Vox(s, pal)
    sw = math.tan(math.radians(15))
    P = [(0.4, 0.7), (2.1 * span, 2.75), (3.7 * span, 3.05)]  # leading edge: shoulder -> wrist -> hand tip (x, z)

    def seg(px, pz, a, b):
        """(distance to segment a-b, position along it 0..1)"""
        ax, az = a; bx, bz = b
        dx, dz = bx - ax, bz - az
        t = max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / (dx * dx + dz * dz)))
        return math.hypot(px - ax - t * dx, pz - az - t * dz), t

    def along(u):  # point at fraction u of the leading edge's length
        l0 = math.dist(P[0], P[1]); l1 = math.dist(P[1], P[2]); d = u * (l0 + l1)
        a, b, t = (P[0], P[1], d / l0) if d <= l0 else (P[1], P[2], (d - l0) / l1)
        return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t

    feathers = []
    for f in range(n):
        u = 0.08 + 0.92 * f / (n - 1)
        rx, rz = along(u)
        ang = math.radians(-100 + 66 * u ** 1.1)  # inner feathers hang straight down, outer ones sweep out
        L = (1.3 + 1.05 * u) * (0.92 + 0.08 * span)
        feathers.append(((rx, rz), (rx + math.cos(ang) * L, rz + math.sin(ang) * L), 0.25 + 0.05 * u, f))

    def in_feather(px, pz, fe):
        a, b, w, _ = fe
        d, t = seg(px, pz, a, b)
        if tip == "point":
            w *= min(1.0, (1 - t) * 3.2 + 0.08)
        elif tip == "zig":
            w *= 1.0 if t < 0.72 else (0.55 if int(t * 14) % 2 else 1.0) * min(1.0, (1 - t) * 3.5 + 0.1)
        elif tip == "square":
            return d <= w and 0 < t < 1 or (t >= 1 and d <= w * 0.9 and abs(pz - b[1]) < w)
        return d <= w

    X0, X1, Z0, Z1 = 0.0, 7.0 * span, -1.8, 3.6
    for i in range(int(X0 / s), int(X1 / s) + 1):
        x = (i + 0.5) * s
        for k in range(int(math.floor(Z0 / s)), int(Z1 / s) + 1):
            z = (k + 0.5) * s
            d0, t0 = seg(x, z, P[0], P[1])
            d1, _ = seg(x, z, P[1], P[2])
            cov = d0 <= 0.3 + 0.14 * math.sin(t0 * math.pi) or d1 <= 0.24 or math.hypot(x - P[1][0], z - P[1][1]) <= 0.38
            key, back = None, 0
            if cov:
                key, back = "Cov", 3
            else:
                for fe in reversed(feathers):  # outer feathers lie over inner ones
                    if in_feather(x, z, fe):
                        _, t = seg(x, z, fe[0], fe[1])
                        key = "Tip" if t > 0.66 else ("Fea" if fe[3] % 2 == 0 else "Fea2")
                        back = 2
                        break
            if key is None:
                continue
            j0 = 2 * int(math.floor((0.62 + x * sw) / (2 * s)))  # sweep in 2-cell steps: half the stair faces
            for j in range(j0, j0 + back):
                v.cells[(i, j, k)] = key
                v.nrm[(i, j, k)] = None
    # a darker seam row where the coverts end over the feathers (reads as two layers)
    for (i, j, k), key in list(v.cells.items()):
        if key == "Cov" and (i, j, k - 1) in v.cells and v.cells[(i, j, k - 1)] in ("Fea", "Fea2", "Tip"):
            v.cells[(i, j, k)] = "Line"
    if accent == "bolt":  # a zigzag bolt across the fan (REF-040)
        for (i, j, k), key in list(v.cells.items()):
            x, z = (i + 0.5) * s, (k + 0.5) * s
            zz = 1.35 - 0.32 * x + (0.35 if int(x / 0.7) % 2 else -0.05)
            if key in ("Fea", "Fea2", "Tip") and abs(z - zz) < 0.16:
                v.cells[(i, j, k)] = "Bolt"
    elif accent == "stars":  # star speckles on the back face (REF-049)
        for (i, j, k), key in list(v.cells.items()):
            if (i, j + 1, k) not in v.cells and key != "Line" and rnd.random() < 0.02:
                v.cells[(i, j, k)] = "Star"
    elif accent == "jets":  # cyan exhaust blocks at the wing roots (REF-043)
        for (i, j, k), key in list(v.cells.items()):
            if key == "Cov" and (i + 0.5) * s < 1.1 and (k + 0.5) * s < 1.2:
                v.cells[(i, j, k)] = "Bolt"
    v.mirror_x()
    return v


def _wp(cov, fea, fea2, tip_c, line, extra=None):
    p = {"Cov": [cov], "Fea": [fea], "Fea2": [fea2], "Tip": [tip_c], "Line": [line]}
    for k, c in (extra or {}).items():
        p[k] = [c]
    return p




@spec("Wing", False, ["REF-037", "REF-038"], attach=True)
def PrismFeathers():
    return wing(_wp((255, 232, 248), (255, 196, 238), (214, 192, 255), (140, 216, 255), (232, 150, 210)), span=1.08, n=7)


@spec("Wing", False, ["REF-040", "REF-041"], attach=True)
def ThunderWings():
    return wing(_wp((70, 176, 255), (96, 194, 255), (54, 146, 238), (210, 244, 255), (36, 96, 200), {"Bolt": (255, 228, 40)}),
                span=1.12, n=8, tip="zig", accent="bolt")


@spec("Wing", False, ["REF-043", "REF-044"], attach=True)
def AeroJets():
    return wing(_wp((246, 249, 255), (226, 234, 248), (204, 216, 238), (64, 212, 255), (150, 170, 205), {"Bolt": (90, 230, 255)}),
                span=1.18, n=7, tip="square", accent="jets")


@spec("Wing", False, ["REF-046", "REF-047"], attach=True)
def LunarShards():
    return wing(_wp((200, 222, 255), (172, 200, 255), (140, 170, 250), (236, 244, 255), (110, 130, 220)), span=1.26, n=9, tip="point")




# ------------------------------------------------------------------------------------------------ wings v2 (plan 2026-12-07)
# Clean voxel wings. Each side is a 2D profile (x out, z up, studs, built on the character's left = Blender +X) of
# layered shapes; later shapes lie on top. A paint pass marks seams, top highlights and bottom shadows, then the profile is
# extruded toward the camera (+Y), each shape `dep` cells deep so upper rows stand proud, and swept back in 2-cell steps.
# Details go on the camera-facing cell only, so the hidden side stays one merged colour. The pair leaves as two objects,
# WingL (Blender +X, the character's left) and WingR, so the client can flap them (src/client/Flight/WingMotion.luau).
WS = 0.25


def _ax(px, pz, a, b):
    """(t along a->b, unclamped; signed perpendicular distance, + = left of a->b; length)"""
    dx, dz = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dz)
    ux, uz = dx / L, dz / L
    rx, rz = px - a[0], pz - a[1]
    return (rx * ux + rz * uz) / L, ux * rz - uz * rx, L


def _along(P, u):
    lens = [math.dist(P[i], P[i + 1]) for i in range(len(P) - 1)]
    d = u * sum(lens)
    for i, l in enumerate(lens):
        if d <= l or i == len(lens) - 1:
            t = min(1.0, d / l)
            return (P[i][0] + (P[i + 1][0] - P[i][0]) * t, P[i][1] + (P[i + 1][1] - P[i][1]) * t)
        d -= l


def _polyd(px, pz, P):
    """(distance to the polyline, signed side of the nearest segment, + = left)"""
    best = (1e9, 0.0)
    for i in range(len(P) - 1):
        t, side, L = _ax(px, pz, P[i], P[i + 1])
        tc = max(0.0, min(1.0, t))
        d = math.hypot(px - P[i][0] - (P[i + 1][0] - P[i][0]) * tc, pz - P[i][1] - (P[i + 1][1] - P[i][1]) * tc)
        if d < best[0]:
            best = (d, side)
    return best


class _Prof:
    """2D side profile: (i, k) -> [key, owner]; owners carry draw order and depth"""
    def __init__(self):
        self.g, self.dep, self.order = {}, {}, {}

    def shape(self, owner, dep, box, fn):
        """fn(x, z) -> key or None; later shapes overwrite earlier ones"""
        self.dep[owner] = dep
        self.order[owner] = len(self.order)
        x0, z0, x1, z1 = box
        for i in range(math.floor(x0 / WS) - 1, math.ceil(x1 / WS) + 1):
            for k in range(math.floor(z0 / WS) - 1, math.ceil(z1 / WS) + 1):
                key = fn((i + 0.5) * WS, (k + 0.5) * WS)
                if key:
                    self.g[(i, k)] = [key, owner]

    def nb(self, i, k):
        return [self.g.get(q) for q in ((i + 1, k), (i - 1, k), (i, k + 1), (i, k - 1))]

    def under(self, i, k):
        """True when a 4-neighbour belongs to a shape drawn later (this cell sits in its shadow / seam)"""
        o = self.order[self.g[(i, k)][1]]
        return any(n is not None and self.order[n[1]] > o for n in self.nb(i, k))


def _extrude(pal, prof, base, sweep=20.0, y0=0.55):
    """prof -> Vox; `base` maps a detail key to the key of the cells behind it (None = same key)"""
    v = X.Vox(WS, pal, clean=True)
    tn = math.tan(math.radians(sweep))
    for (i, k), (key, owner) in prof.g.items():
        jb = 2 * math.floor((y0 + (i + 0.5) * WS * tn) / (2 * WS))
        dep = prof.dep[owner]
        for j in range(jb, jb + dep):
            kk = key if j == jb + dep - 1 else base.get(key, key)
            v.cells[(i, j, k)] = kk
            v.nrm[(i, j, k)] = None
    return v


def _pair(v):
    """the built side is WingL (Blender +X = Roblox -X = the character's left); WingR is its mirror"""
    r = X.Vox(v.s, v.pal, clean=True)
    for (i, j, k), key in v.cells.items():
        r.cells[(-1 - i, j, k)] = key
        r.nrm[(-1 - i, j, k)] = None
    return {"WingL": v, "WingR": r}


def _sprite_shade(pr, meta, fam):
    """tone every profile cell like a pixel artist: a cell beside a shape drawn later sits in its shadow (lo), top
    silhouette cells catch the light (rim), the outer column of each plank is its lit side (hi), bottom edge cells are lo.
    meta[(i, k)] = (owner, family); fam[family] = (base, hi, lo, rim)"""
    out = {}
    for (i, k), (_, owner) in pr.g.items():
        f = fam[meta[(i, k)][1]]
        o = pr.order[owner]
        nb = pr.nb(i, k)
        if any(n is not None and pr.order[n[1]] > o for n in nb):
            out[(i, k)] = f[2]
        elif nb[2] is None:
            out[(i, k)] = f[3]
        elif nb[0] is None or nb[0][1] != owner:
            out[(i, k)] = f[1]
        elif nb[3] is None:
            out[(i, k)] = f[2]
        else:
            out[(i, k)] = f[0]
    for q, key in out.items():
        pr.g[q][0] = key


@spec("Wing", False, ["REF-034", "REF-035"], attach=True)
def FeatherStarter():
    # REF-035 as pixel art: five covert lobes climbing from the shoulder to head height in a clean 2-up-3-out staircase,
    # two straight secondaries hanging under the inner lobes and three primaries fanning out on clean slopes (1/6, 1/4,
    # 1/3), every plank 3 cells wide with a one-cell rounded tip, warm white with gold tips. Planks alternate in depth so
    # each one reads as its own board from any angle.
    pal = {"C": [(255, 251, 240)], "Chi": [(255, 255, 252)], "Clo": [(214, 210, 216)], "Rim": [(255, 255, 255)],
           "F": [(244, 237, 224)], "Fhi": [(255, 252, 244)], "Flo": [(198, 196, 206)],
           "G": [(248, 196, 72)], "Ghi": [(255, 222, 120)], "Glo": [(212, 150, 44)]}
    fam = {"C": ("C", "Chi", "Clo", "Rim"), "F": ("F", "Fhi", "Flo", "Fhi"), "G": ("G", "Ghi", "Glo", "Ghi"),
           "B": ("Flo", "Flo", "Flo", "Flo")}
    pr, meta = _Prof(), {}

    def add(owner, dep, cells):
        pr.dep[owner], pr.order[owner] = dep, len(pr.order)
        for q, fm in cells.items():
            pr.g[q] = [None, owner]
            meta[q] = (owner, fm)

    def plank(c0, ktop, length, slope, gold):
        cells = {}
        for d in range(length):
            sh = int(d * slope)
            cols = [c0 + sh + 1] if d == length - 1 else range(c0 + sh, c0 + sh + 3)
            for i in cols:
                cells[(i, ktop - d)] = "G" if d >= length - gold else "F"
        return cells
    add("S0", 2, plank(1, 8, 8, 0.0, 2))
    add("S1", 2, plank(4, 10, 9, 0.0, 2))
    add("P2", 3, plank(13, 15, 9, 1 / 3, 3))
    add("P1", 2, plank(10, 14, 10, 1 / 4, 3))
    add("P0", 3, plank(7, 12, 11, 1 / 6, 3))
    lobes = [(13, 17), (10, 16), (7, 14), (4, 12), (1, 10)]  # (first column, top row), outer first
    for n, (c0, top) in enumerate(lobes):
        cells = {(i, k): "C" for i in range(c0, c0 + 3) for k in range(top - 3, top + 1)}
        cells.pop((c0, top - 3)); cells.pop((c0 + 2, top - 3))   # scalloped bottom
        if n == 0:
            cells.pop((c0 + 2, top))
            cells.update({(16, 15): "C", (16, 16): "C"})        # the wrist curls out at the top corner
        add("L%d" % n, 5 if n % 2 else 4, cells)
    # backing: close row gaps of up to 2 cells between planks with a recessed darker under-layer, so the wing is one
    # body with notches only at the tips (an open comb is an automatic fail)
    rows_ = {}
    for (i, k) in pr.g:
        rows_.setdefault(k, []).append(i)
    back = {}
    for k, cols in rows_.items():
        cols.sort()
        for c0, c1 in zip(cols, cols[1:]):
            if 1 < c1 - c0 <= 3:
                back.update({(i, k): "B" for i in range(c0 + 1, c1)})
    pr.dep["Back"], pr.order["Back"] = 1, -1
    for q in back:
        pr.g[q] = [None, "Back"]
        meta[q] = ("Back", "B")
    _sprite_shade(pr, meta, fam)
    # row 3 -> z 0 (the UpperTorso centre): the wing tops rise above the head and the tips end at the lower back
    # (row 6 hung them to the thighs in game, qa/vox/v3_wing_t1_back_9.png)
    pr.g = {(i, k - 3): v for (i, k), v in pr.g.items()}
    base = {k: k[0] for k in ("Chi", "Clo", "Fhi", "Flo", "Ghi", "Glo")}
    base["Rim"] = "C"
    return _pair(_extrude(pal, pr, base))


@spec("Wing", False, ["REF-049", "REF-050"], attach=True)
def GalaxyWings():
    # REF-049: an ornate gold frame (S curve with spikes and a curl at the top) holding five long faceted crystal
    # shards fanned out on clean pixel slopes (1:1, 2:1, flat, 2:-1, 1:-2), deep purple at the root to magenta at the
    # point, a lighter facet stripe on the lit side, a darker edge on the shadow side, white plus-shaped star sparkles.
    pal = {"D": [(84, 36, 160)], "M": [(132, 52, 206)], "T": [(196, 84, 226)],
           "D2": [(112, 60, 194)], "M2": [(166, 92, 234)], "T2": [(224, 134, 244)],
           "E": [(56, 22, 110)], "Star": [(255, 250, 222)],
           "G": [(246, 196, 72)], "GHi": [(255, 232, 136)], "GLo": [(190, 134, 42)]}
    shards = [((0.8, -0.2), (1, -2), 1.4), ((1.0, 0.45), (2, -1), 2.8), ((1.05, 1.05), (1, 0), 3.3),
              ((1.05, 1.65), (2, 1), 3.2), ((1.0, 2.25), (1, 1), 2.7)]  # root, cell direction, length; drawn bottom up
    pr = _Prof()
    stars = []
    for n, (a, d, L) in enumerate(shards):
        dl = math.hypot(*d)
        b = (a[0] + d[0] / dl * L, a[1] + d[1] / dl * L)
        w = 0.4

        def fn(x, z, a=a, b=b, w=w):
            t, side, _ = _ax(x, z, a, b)
            if not 0.0 <= t <= 1.0:
                return None
            hw = w * min(0.6 + t * 1.6, 1.0, (1.0 - t) / 0.4)
            if abs(side) > hw:
                return None
            band = "D" if t < 0.36 else "M" if t < 0.7 else "T"
            if side < -hw + 0.26:
                return "E"                       # shadow-side edge
            return band + "2" if 0.0 <= side <= 0.4 * hw else band
        pr.shape("Sh%d" % n, 2, (min(a[0], b[0]) - w, min(a[1], b[1]) - w, max(a[0], b[0]) + w, max(a[1], b[1]) + w), fn)
        for t, plus in (((0.55, True),) if n in (2, 3) else ((0.72, False),)):
            stars.append((a[0] + d[0] / dl * L * t, a[1] + d[1] / dl * L * t, plus))
    F = [(0.3, -0.75), (0.75, 0.1), (0.95, 1.1), (0.9, 2.1), (1.15, 2.75), (1.65, 3.05)]
    spikes = [((0.6, -0.35), (1.05, -0.85)), ((0.92, 0.75), (1.5, 0.6)), ((0.95, 1.95), (1.5, 2.1))]

    def frame(x, z):
        if _polyd(x, z, F)[0] <= 0.2:
            return "G"
        r = math.hypot(x - 1.65, z - 2.75)  # the curl at the top end: an open ring turning out and down
        if abs(r - 0.3) <= 0.12 and math.atan2(z - 2.75, x - 1.65) > -2.2 and x > 1.5:
            return "G"
        for a, b in spikes:
            t, side, L = _ax(x, z, a, b)
            if 0.0 <= t <= 1.0 and abs(side) <= 0.2 * (1.0 - t) + 0.04:
                return "G"
        return None
    pr.shape("Frame", 4, (0.0, -1.2, 2.2, 3.4), frame)
    paint = {}
    for (i, k), (key, owner) in pr.g.items():
        if owner == "Frame":
            if pr.g.get((i, k + 1), [None, None])[1] != "Frame":
                paint[(i, k)] = "GHi"
            elif pr.g.get((i, k - 1), [None, None])[1] != "Frame":
                paint[(i, k)] = "GLo"
    for q, key in paint.items():
        pr.g[q][0] = key
    for x, z, plus in stars:  # plus-shaped sparkles (one cell on the shorter shards)
        i, k = math.floor(x / WS), math.floor(z / WS)
        for q in ([(i, k), (i + 1, k), (i - 1, k), (i, k + 1), (i, k - 1)] if plus else [(i, k)]):
            if q in pr.g and pr.g[q][1] != "Frame":
                pr.g[q][0] = "Star"
    pr.g = {(i, k + 2): v for (i, k), v in pr.g.items()}  # lift 0.5 stud: the tips end at the lower back, not the thighs
    v = _extrude(pal, pr, {"D2": "D", "M2": "M", "T2": "T", "E": "D", "Star": "M", "GHi": "G", "GLo": "G"})
    return _pair(v)


# ------------------------------------------------------------------------------------------------ eggs (REF-059..)
# One voxel egg for all six sections (owner 2026-12-07: reuse by recolouring): the same shell profile as the smooth
# eggs (H 6, R 2.25, k 0.13), 0.3-stud cells with 4-tone form shading; each section only swaps the palette, one surface
# pattern, one front emblem and one base trim.
EGG_H, EGG_R, EGG_K = 6.0, 2.25, 0.13


def _egg_r(z):
    ph = math.acos(max(-1.0, min(1.0, 1 - 2 * z / EGG_H)))
    return EGG_R * math.sin(ph) * (1 + EGG_K * math.cos(ph))


def egg(shell, pattern=None, emblem=None, base=None, extra=None, seed=1, z0=0.0):
    import random as _r
    rnd = _r.Random(seed)
    pal = {"Shell": shell, **(extra or {})}
    v = X.Vox(0.3, pal)
    c = (0.0, 0.0, z0 + EGG_H * 0.46)

    def inside(x, y, z):
        return 0 <= z - z0 <= EGG_H and x * x + y * y <= _egg_r(z - z0) ** 2

    def normal(x, y, z):
        return Vector((x / EGG_R ** 2, y / EGG_R ** 2, (z - c[2]) / (EGG_H / 2) ** 2)).normalized()
    v._fill("Shell", (-EGG_R * 1.2, -EGG_R * 1.2, z0), (EGG_R * 1.2, EGG_R * 1.2, z0 + EGG_H), inside, normal)
    zz = lambda z: (z - z0) / EGG_H  # 0 bottom .. 1 top
    if pattern == "spots":
        spots = [(rnd.uniform(0, math.tau), rnd.uniform(0.25, 0.85)) for _ in range(9)]
        def t(x, y, z):
            a, h = math.atan2(y, x), zz(z)
            return any(abs((a - sa + math.pi) % math.tau - math.pi) < 0.32 and abs(h - sh) < 0.06 for sa, sh in spots)
        v.paint("Spot", t, only={"Shell"}, flat=False)
    elif pattern == "bands":
        cols = ["B1", "B2", "B3", "B4", "B5"]
        v.paint("B1", lambda x, y, z: 0.25 <= zz(z) < 0.65, only={"Shell"}, flat=False)
        for i, key in enumerate(cols):
            v.paint(key, lambda x, y, z, i=i: 0.25 + 0.08 * i <= zz(z) < 0.33 + 0.08 * i, only={"Shell", "B1"}, flat=False)
    elif pattern == "zig":
        v.paint("Zig", lambda x, y, z: abs(zz(z) - (0.42 + 0.06 * (1 if int((math.atan2(y, x) + math.pi) / 0.52) % 2 else -1))) < 0.045,
                only={"Shell"}, flat=False)
    elif pattern == "stripes":
        v.paint("Stripe", lambda x, y, z: zz(z) > 0.6 and int(zz(z) * 18) % 3 == 0, only={"Shell"}, flat=False)
    elif pattern == "craters":
        cr = [(rnd.uniform(0, math.tau), rnd.uniform(0.2, 0.85), rnd.uniform(0.18, 0.3)) for _ in range(7)]
        def t(x, y, z):
            a, h = math.atan2(y, x), zz(z)
            return any(math.hypot(((a - ca + math.pi) % math.tau - math.pi) * 0.45, h - ch) < cw * 0.3 for ca, ch, cw in cr)
        v.paint("Crater", t, only={"Shell"}, flat=False)
    elif pattern == "band":
        v.paint("Band", lambda x, y, z: 0.36 <= zz(z) < 0.46, only={"Shell"}, flat=False)
        v.speckle("Star", "Shell", 0.05, seed=seed)
    if emblem == "bolt":  # yellow lightning bolt on the front
        pts = [(x * 2.1, h) for x, h in [(-0.35, 0.84), (0.25, 0.84), (0.0, 0.62), (0.4, 0.62), (-0.3, 0.26), (-0.05, 0.52), (-0.45, 0.52)]]
        def inpoly(px, pz):
            h = zz(pz); inside_ = False
            for k in range(len(pts)):
                (x1, y1), (x2, y2) = pts[k], pts[k - 1]
                if (y1 > h) != (y2 > h) and px < (x2 - x1) * (h - y1) / (y2 - y1) + x1:
                    inside_ = not inside_
            return inside_
        v.front_paint("Bolt", inpoly, depth=1)
    elif emblem == "moon":  # crescent
        v.front_paint("Moon", lambda x, z: math.hypot(x, (zz(z) - 0.58) * EGG_H) < 1.05 and math.hypot(x - 0.45, (zz(z) - 0.62) * EGG_H) > 0.85, depth=1)
    elif emblem == "star":  # five-point star
        def star(x, z):
            dx, dz = x, (zz(z) - 0.66) * EGG_H
            r, a = math.hypot(dx, dz), math.atan2(dz, dx) - math.pi / 2
            return r < 0.55 + 0.75 * (0.5 + 0.5 * math.cos(5 * a)) ** 2.5
        v.front_paint("Gold", star, depth=1)
    if base == "leaves":  # green leaf crown round the bottom
        for k in range(10):
            a = k / 10 * math.tau
            v.cap("Leaf", (math.cos(a) * 1.5, math.sin(a) * 1.5, z0 + 0.1), (math.cos(a) * 2.5, math.sin(a) * 2.5, z0 + 1.4), 0.36, 0.12)
    elif base == "clouds":
        for k in range(6):
            a = k / 6 * math.tau
            v.ell("Cloud", (math.cos(a) * 1.7, math.sin(a) * 1.7, z0 + 0.45), (0.75, 0.75, 0.55))
    elif base == "ring":  # tilted planet ring
        for i in range(-12, 12):
            for j in range(-12, 12):
                x, y = (i + 0.5) * 0.3, (j + 0.5) * 0.3
                d = math.hypot(x, y)
                if 2.5 < d < 3.3:
                    k = int(math.floor((z0 + EGG_H * 0.62 + 0.18 * x) / 0.3))
                    v.cells[(i, j, k)] = "Ring"; v.nrm[(i, j, k)] = None
    return v


def _r(*c):
    return X.ramp(c)


@spec("Egg", True, ["REF-059", "REF-061"])
def Egg_1():
    return egg((236, 250, 228), "spots", None, "leaves", {"Spot": (120, 212, 96), "Leaf": (92, 190, 70)}, seed=1, z0=0.0)


@spec("Egg", True, ["REF-067", "REF-069"])
def Egg_2():
    return egg((255, 252, 250), "bands", "star", "clouds", {"B1": (255, 150, 160), "B2": (255, 200, 120), "B3": (250, 236, 130),
               "B4": (150, 226, 160), "B5": (150, 200, 255), "Gold": (255, 214, 80), "Cloud": (255, 236, 248)}, seed=2)


@spec("Egg", True, ["REF-075", "REF-076"])
def Egg_3():
    return egg((70, 80, 130), "zig", "bolt", None, {"Zig": (100, 236, 255), "Bolt": (255, 224, 50)}, seed=3)


@spec("Egg", True, ["REF-083", "REF-082"])
def Egg_4():
    return egg((246, 250, 255), "stripes", None, "ring", {"Stripe": (110, 206, 250), "Ring": (80, 180, 245)}, seed=4)


@spec("Egg", True, ["REF-091", "REF-093"])
def Egg_5():
    return egg((214, 220, 236), "craters", "moon", None, {"Crater": (160, 168, 190), "Moon": (255, 236, 130)}, seed=5)


@spec("Egg", True, ["REF-099", "REF-101"])
def Egg_6():
    return egg((176, 60, 210), "band", "star", None, {"Band": (255, 196, 60), "Star": (255, 250, 230), "Gold": (255, 210, 70)}, seed=6)


def finish_multi(name, parts, grounded):
    """parts {partName: Vox} -> one object per part (named partName, vertex-colour material each), all moved by the
    pivot offset of their shared bounding box (artlib.finish rules). Returns (objects, info with per-part tris)."""
    import bpy
    from mathutils import Matrix
    obs = []
    for pn, v in parts.items():
        A.PARTS.clear()
        v.to_object()
        ob, _ = A.finish(pn, grounded)  # per-part material + its own pivot; undone below
        ob.data.transform(Matrix.Translation(Vector(_["offset"])))
        obs.append(ob)
    xs = [p.co for o in obs for p in o.data.vertices]
    mn = Vector((min(p.x for p in xs), min(p.y for p in xs), min(p.z for p in xs)))
    mx = Vector((max(p.x for p in xs), max(p.y for p in xs), max(p.z for p in xs)))
    off = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z if grounded else (mn.z + mx.z) / 2))
    for o in obs:
        o.data.transform(Matrix.Translation(-off))
        o.data.update()
    tris = {o.name: A.tris_of(o) for o in obs}
    centres = {}  # each part's bounding-box centre from the model pivot, in Roblox axes (x, y, z) = Blender (-x, z, y)
    for o in obs:
        ps = [p.co for p in o.data.vertices]
        c = [(min(p[a] for p in ps) + max(p[a] for p in ps)) / 2 for a in range(3)]
        centres[o.name] = [round(-c[0], 4), round(c[2], 4), round(c[1], 4)]
    return obs, {"tris": sum(tris.values()), "parts": tris, "centres": centres, "size": [round(v, 3) for v in (mx - mn)],
                 "offset": [round(v, 4) for v in off]}


def export_multi(obs, glb_path, blend_path=None):
    import bpy
    os.makedirs(os.path.dirname(glb_path), exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    kw = dict(filepath=glb_path, export_format="GLB", use_selection=True, export_yup=True, export_apply=True,
              export_normals=True, export_texcoords=False, export_materials="EXPORT")
    try:
        bpy.ops.export_scene.gltf(export_vertex_color="ACTIVE", **kw)
    except TypeError:
        bpy.ops.export_scene.gltf(export_colors=True, **kw)
    if blend_path:
        bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)


def build(name):
    sp = REG[name]
    A.begin()
    v = sp["build"]()
    glb = os.path.join(OUT, name + ".glb")
    if isinstance(v, dict):  # multi-part (moving parts): one object per part, a shared pivot
        ob, info = finish_multi(name, v, sp["grounded"])
        export_multi(ob, glb, os.path.join(OUT, name + ".blend"))
        cells = sum(len(p.cells) for p in v.values())
    else:
        v.to_object()
        ob, info = A.finish(name, sp["grounded"])
        A.export(ob, glb, os.path.join(OUT, name + ".blend"))
        cells = len(v.cells)
    size = info["size"]
    row = dict(kind=sp["kind"], folder="Vox", file=os.path.relpath(glb, ROOT).replace("\\", "/"), tris=info["tris"],
               sizeStuds=[size[0], size[2], size[1]], grounded=sp["grounded"], refs=sp["refs"], cells=cells)
    if "parts" in info:
        row["parts"] = info["parts"]
        row["centres"] = info["centres"]
    if sp["attach"]:  # model pivot (bbox centre) relative to the UpperTorso centre, Blender -> Roblox: (x, y, z) -> (-x, z, y)
        ox, oy, oz = info["offset"]
        row["attachCFrame"] = [round(-ox, 3), round(oz, 3), round(oy, 3)]
    p = os.path.join(OUT, "build_info.json")
    data = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    data[name] = row
    json.dump(data, open(p, "w", encoding="utf-8"), indent=1)
    print("BUILT", name, row)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    os.makedirs(OUT, exist_ok=True)
    for n in (list(REG) if args in ([], ["all"]) else args):
        build(n)
