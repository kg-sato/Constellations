"""hub_surround (Day 12, owner: "Have something covering the starting / main base so that its not just the edge of the
world at certain points. Choose between a island or a cave" -> an island, Decided by Claude: the hub already floats in
the sky). Headless Blender 4.3 only:

  "<blender.exe>" -b --factory-startup -P tools/art/hub_surround.py -- [views]

The hub floor (307.2 x 188.3 since Day 19, WorldConfig.Hub) becomes a raised plateau in the middle of a big
stepped-voxel island: a meadow shelf 12 studs below the floor, terraced hills that rise to mountains on the west, south
and east, cliffs at the outer edge with waterfalls, blocky trees, and small floating islets further out. The north side,
where flights leave, stays low (a short shelf and the islets beside the corridor), so the launch view stays open.
Day 19: the pens stand in a half ring round the launch pad, so the two south corners of the floor beyond RING are dead
ground. Land covers them (the "bowl"): 4 over the floor at RING, then terraces climbing away from the pad that run on
into the hills outside the south, south-east and south-west edges. The script asserts that nothing rises above the
floor top on the reachable floor (the rectangle minus the dead corners).

Writes assets/models/HubProps/HubSurround.glb + .blend and assets/models/HubProps/hub_surround.json (the hub_props_swap
row format: objects, centres, tris, stud flags), and with "views" qa/hub_surround/*.png plus the sheet views.png.
Frame: origin = the hub floor centre at the floor top (Roblox (0, 2, -15.85)); Roblox +X east, +Y up, +Z south; Blender
(x, y, z) = Roblox (-x, z, y) (front = Blender -Y = Roblox -Z), 1 m = 1 stud. Colours: face-corner "Col" -> COLOR_0,
sRGB / 255 like hub_decor. Objects: HubSurroundN / E / S / W (the island by quadrant, each under the triangle cap) and
HubSurroundFar (the islets). Every column is a closed box (top, exposed sides, bottom), faces outward.
"""
import json, math, os, sys

import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "models", "HubProps")
QA = os.path.join(ROOT, "qa", "hub_surround")
JSON = os.path.join(OUT, "hub_surround.json")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

CELL = 10.0                 # column size in studs
HX, HZ = 123.6, 79.26       # hub floor half extents round the origin (WorldConfig.Hub.FloorSize / 2; Day 20: 247.2 x 158.52)
FLOOR_WZ = -30.74           # world z of the floor centre (WorldConfig.Hub.FloorCenter): local z + FLOOR_WZ = world z
SHELF = -12.0               # meadow shelf top (the floor top is 0)
STEP = 4.0                  # terrace height step
TRI_CAP = 18000             # per object (Roblox meshes stay under 20k)
EXT = 320.0                 # build grid half size (the island is cropped 160 past the floor edges)
PAD = (0.0, -44.26)         # launch pad centre (local x, z)
RING = 126.5                # floor farther than this from the pad and south of DEAD_Z is dead ground (behind the pens)
DEAD_Z = -21.7
BOTTOM_IN = -2.0            # bottom of the land columns on the floor (inside the 4-stud slab, which hides the rest)

# palette (Roblox RGB): the hub's own colours (Hub.luau C, ZonesConfig section 1)
GRASS = [(110, 210, 70), (122, 218, 78), (98, 198, 66), (132, 224, 90)]
LIP = (88, 176, 58)
DIRT = [(165, 116, 72), (140, 98, 62)]
ROCK = [(150, 140, 150), (120, 126, 152)]
UNDER = (104, 100, 124)
TRUNK = (150, 100, 62)
LEAF = [(95, 205, 80), (150, 228, 95), (255, 170, 215), (80, 185, 75)]
WATER = [(120, 205, 255), (170, 228, 255), (235, 248, 255)]


# --------------------------------------------------------------------------------------------- noise (deterministic)

def _h(ix, iz, seed):
    n = (ix * 374761393 + iz * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def vnoise(x, z, seed=1):
    ix, iz = math.floor(x), math.floor(z)
    fx, fz = x - ix, z - iz
    sx, sz = fx * fx * (3 - 2 * fx), fz * fz * (3 - 2 * fz)
    a, b = _h(ix, iz, seed), _h(ix + 1, iz, seed)
    c, d = _h(ix, iz + 1, seed), _h(ix + 1, iz + 1, seed)
    return (a + (b - a) * sx) + ((c + (d - c) * sx) - (a + (b - a) * sx)) * sz


def fbm(x, z, seed=1, oct=3):
    s, amp, tot = 0.0, 1.0, 0.0
    for o in range(oct):
        s += amp * vnoise(x * (2 ** o), z * (2 ** o), seed + o * 17)
        tot += amp
        amp *= 0.5
    return s / tot


def smooth(e0, e1, x):
    t = min(max((x - e0) / (e1 - e0), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def q(v, step, base=0.0):
    return base + round((v - base) / step) * step


# ------------------------------------------------------------------------------------------------- the island field

def hub_dist(x, z):
    dx, dz = max(abs(x) - HX, 0.0), max(abs(z) - HZ, 0.0)
    return math.hypot(dx, dz)


def north_open(x, z):
    """0 in the launch channel north of the hub (flights leave over it), 1 elsewhere"""
    if z >= -HZ:
        return 1.0
    return smooth(HX, HX + 60.0, abs(x))


def channel_cap(x, z):
    """highest allowed top (local) under the flight window, or None outside it. CorridorMath: ORIGIN (0, 12, -90), 20
    degree climb toward -Z, HALF_WIDTH 100, HALF_HEIGHT 42, so the window's floor is world y = -27.5 + 0.364 * (-104 - zw)
    (zw = world z = local z + FLOOR_WZ); land stays 6 studs under it, 15 studs past the window's sides"""
    if z >= -HZ or abs(x) > 115.0:
        return None
    zw = z + FLOOR_WZ
    return (-27.5 + 0.364 * max(0.0, -104.0 - zw)) - 2.0 - 6.0


def pad_r(x, z):
    return math.hypot(x - PAD[0], z - PAD[1])


def reachable(x, z):
    """a floor point a player can reach: inside the rectangle and not in a dead corner behind the pen ring"""
    return abs(x) < HX and abs(z) < HZ and not (pad_r(x, z) > RING and z > DEAD_Z)


def box_dead(x, z, hx, hz):
    """True if the box round (x, z) with half sizes hx, hz holds no reachable floor"""
    xa, xb, za, zb = max(x - hx, -HX), min(x + hx, HX), max(z - hz, -HZ), min(z + hz, HZ)
    if xa >= xb or za >= zb:
        return True
    return za > DEAD_Z and pad_r(min(max(PAD[0], xa), xb), min(max(PAD[1], za), zb)) > RING


def bowl(x, z):
    """the dead-corner hills: 4 over the floor at RING, then a terrace step about every 10 studs away from the pad,
    levelling off at 24..52 (cell distance = the cell's nearest point to the pad)"""
    h = CELL / 2
    u = max(0.0, pad_r(min(max(PAD[0], x - h), x + h), min(max(PAD[1], z - h), z + h)) - RING)
    n1 = fbm(x / 110.0 + 3, z / 110.0 + 9, 11)
    n2 = fbm(x / 38.0 + 1, z / 38.0 + 4, 23)
    climb = min(u * 0.4 * (0.8 + 0.4 * n2), 20.0 + 28.0 * n1)
    return STEP + math.floor(climb / STEP) * STEP


FILL = 2.5                  # cell of the ring fill


def fill(x, z):
    """FILL-stud columns at the bowl's first step (+4) where a 10-stud cell touching the floor is only partly dead
    ground, so the land starts at the ring instead of up to a cell behind it. Off the floor they stand on that cell's
    -3.5 ledge; north of DEAD_Z there is none (the shelf stays)"""
    if box_dead((math.floor(x / CELL) + 0.5) * CELL, (math.floor(z / CELL) + 0.5) * CELL, CELL / 2, CELL / 2):
        return None  # the 10-stud cell carries land already, or lies off the floor
    if z < DEAD_Z or not box_dead(x, z, FILL / 2, FILL / 2):
        return None
    return (BOTTOM_IN if abs(x) < HX and abs(z) < HZ else SHELF + 8.5, STEP)


def column(x, z):
    """(bottom, top) of the column at cell centre (x, z), or None for open sky / the reachable hub floor"""
    if abs(x) < HX and abs(z) < HZ:
        # on the floor: only the dead corners carry land, shallow closed boxes the slab hides from below
        return (BOTTOM_IN, bowl(x, z)) if box_dead(x, z, CELL / 2, CELL / 2) else None
    if abs(x) > HX + 160.0 or abs(z) > HZ + 160.0:
        return None
    d = hub_dist(x, z)
    ang = math.atan2(z, x)
    rim = 165.0 + 55.0 * fbm(math.cos(ang) * 2.2 + 5, math.sin(ang) * 2.2 + 5, 7)  # outer edge distance
    k = north_open(x, z)
    rim = 70.0 + (rim - 70.0) * k if z < -HZ else rim
    if d > rim:
        return None
    n1 = fbm(x / 110.0 + 3, z / 110.0 + 9, 11)
    n2 = fbm(x / 38.0 + 1, z / 38.0 + 4, 23)
    lip = 1.0 - 0.55 * smooth(rim - 45.0, rim, d)
    rise = smooth(22.0, 95.0, d) * lip   # hills, then a lower lip at the edge
    amp = (14.0 + 52.0 * n1 * n1) * k
    top = SHELF + rise * amp * (0.5 + 0.5 * n2)
    top = q(top, STEP, SHELF)
    # behind the dead corners the bowl climbs on from the floor (no drop at the old edge); north of DEAD_Z it falls
    # away to the shelf, so the east and west edges by the pad and the whole north side stay low
    b = SHELF + (bowl(x, z) - SHELF) * lip - 1.5 * max(0.0, DEAD_Z - z)
    top = max(top, q(b, STEP, SHELF))
    if d < CELL and not box_dead(x, z, CELL / 2, CELL / 2):
        top = SHELF + 8.5  # the first ring meets the hub 0.5 over the floor slab's bottom (-4): no slot under the slab
    cap = channel_cap(x, z)
    if cap is not None and top > cap:
        top = math.floor(cap / 2.0) * 2.0
    depth = 16.0 + 70.0 * math.sqrt(max(0.0, 1.0 - (d / rim) ** 1.6)) * (0.75 + 0.5 * fbm(x / 50.0, z / 50.0, 31))
    bottom = q(min(SHELF, top) - depth, 6.0, SHELF)
    return (bottom, max(top, bottom + 4.0))


# ---------------------------------------------------------------------------------------------------- mesh builder

class Mesh:
    def __init__(self, name):
        self.name, self.verts, self.faces, self.cols, self.vi = name, [], [], [], {}

    def v(self, p):
        key = (round(p[0], 3), round(p[1], 3), round(p[2], 3))
        i = self.vi.get(key)
        if i is None:
            i = len(self.verts)
            self.vi[key] = i
            self.verts.append(key)
        return i

    def quad(self, a, b, c, d, col):
        """corners in Roblox space, counter-clockwise seen from outside"""
        self.faces.append([self.v(a), self.v(b), self.v(c), self.v(d)])
        self.cols.append(col)

    def box(self, c, s, col_top, col_side, col_bottom=None):
        x0, x1 = c[0] - s[0] / 2, c[0] + s[0] / 2
        y0, y1 = c[1] - s[1] / 2, c[1] + s[1] / 2
        z0, z1 = c[2] - s[2] / 2, c[2] + s[2] / 2
        cb = col_bottom or tone(col_side, 0.75)
        self.quad((x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0), col_top)
        self.quad((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), cb)
        self.quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), tone(col_side, 0.95))
        self.quad((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0), tone(col_side, 0.9))
        self.quad((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1), col_side)
        self.quad((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0), tone(col_side, 0.88))

    def tris(self):
        return sum(len(f) - 2 for f in self.faces)


def tone(c, k):
    return tuple(max(0, min(255, int(round(v * k)))) for v in c)


def side_col(y0, y1, top):
    """colour of a side strip from y0 to y1 under a column whose top is `top`"""
    mid = (y0 + y1) / 2
    if y1 > top - 1.6:
        return LIP
    if mid < SHELF - 34:
        return ROCK[int(math.floor(mid / 6.0)) % 2]
    return DIRT[int(math.floor(mid / 4.0)) % 2]


def side_strips(y0, y1, top):
    """split a side wall [y0, y1] at the grass lip and every 4 studs (dirt bands) / 6 studs (rock)"""
    cuts = {y0, y1}
    if y0 < top - 1.6 < y1:
        cuts.add(top - 1.6)
    y = math.floor(y0 / 4.0) * 4.0
    while y < y1:
        if y0 < y < y1 and y < top - 1.6 and y > SHELF - 34:
            cuts.add(y)
        y += 4.0
    y = math.floor(y0 / 6.0) * 6.0
    while y < y1:
        if y0 < y < min(y1, SHELF - 34):
            cuts.add(y)
        y += 6.0
    s = sorted(cuts)
    return [(s[i], s[i + 1]) for i in range(len(s) - 1) if s[i + 1] - s[i] > 0.05]


def build_field(cell, extent, colfn, mesh_for, grass_for):
    n = int(extent * 2 / cell)
    x0 = -extent
    grid = {}
    for i in range(n):
        for j in range(n):
            x, z = x0 + (i + 0.5) * cell, x0 + (j + 0.5) * cell
            c = colfn(x, z)
            if c:
                grid[(i, j)] = c

    def span(i, j):
        return grid.get((i, j))

    # tops and bottoms as runs along x of equal height and colour (fewer triangles; corners stay on the grid)
    for j in range(n):
        i = 0
        while i < n:
            c = span(i, j)
            if not c:
                i += 1
                continue
            x, z = x0 + (i + 0.5) * cell, x0 + (j + 0.5) * cell
            gc = grass_for(x, z, c[1])
            k = i + 1
            while k < n and span(k, j) and span(k, j)[1] == c[1] and grass_for(x0 + (k + 0.5) * cell, z, c[1]) == gc \
                    and mesh_for(x0 + (k + 0.5) * cell, z) is mesh_for(x, z):
                k += 1
            m = mesh_for(x, z)
            xa, xb = x0 + i * cell, x0 + k * cell
            za, zb = x0 + j * cell, x0 + (j + 1) * cell
            m.quad((xa, c[1], za), (xa, c[1], zb), (xb, c[1], zb), (xb, c[1], za), gc)
            i = k
        i = 0
        while i < n:
            c = span(i, j)
            if not c:
                i += 1
                continue
            x, z = x0 + (i + 0.5) * cell, x0 + (j + 0.5) * cell
            k = i + 1
            while k < n and span(k, j) and span(k, j)[0] == c[0] and mesh_for(x0 + (k + 0.5) * cell, z) is mesh_for(x, z):
                k += 1
            m = mesh_for(x, z)
            xa, xb = x0 + i * cell, x0 + k * cell
            za, zb = x0 + j * cell, x0 + (j + 1) * cell
            m.quad((xa, c[0], za), (xb, c[0], za), (xb, c[0], zb), (xa, c[0], zb), UNDER)
            i = k
    # sides: the part of each column's wall that its neighbour does not cover
    for (i, j), (b, t) in grid.items():
        x, z = x0 + (i + 0.5) * cell, x0 + (j + 0.5) * cell
        m = mesh_for(x, z)
        xa, xb = x0 + i * cell, x0 + (i + 1) * cell
        za, zb = x0 + j * cell, x0 + (j + 1) * cell
        for di, dj, a, bb, k in ((1, 0, (xb, za), (xb, zb), 1.0), (-1, 0, (xa, zb), (xa, za), 0.86),
                                 (0, 1, (xb, zb), (xa, zb), 0.95), (0, -1, (xa, za), (xb, za), 0.9)):
            nb = span(i + di, j + dj)
            nx, nz = x + di * cell, z + dj * cell
            if nb is None and abs(nx) < HX and abs(nz) < HZ:
                nb = (-400.0, SHELF + 9.0)   # the hub plateau: the floor slab and its underside cover this side
            gaps = [(b, t)] if nb is None else [(lo, hi) for lo, hi in ((b, min(t, nb[0])), (max(b, nb[1]), t)) if hi - lo > 0.05]
            for lo, hi in gaps:
                for y0, y1 in side_strips(lo, hi, t):
                    col = tone(side_col(y0, y1, t), k)
                    wall(m, a, bb, y0, y1, col, di, dj)
    return grid


def reach_check(fields, x0, trees):
    """assert: no column top above the floor top (0) on the reachable floor, sampled every 0.5 stud (offset so no sample
    sits on a cell edge) in every (grid, cell) field, and no tree canopy over it"""
    n, worst = 0, -999.0
    for a in range(int(HX * 4) + 1):
        x = -HX + 0.25 + 0.5 * a
        if x >= HX:
            break
        for c in range(int(HZ * 4) + 1):
            z = -HZ + 0.25 + 0.5 * c
            if z >= HZ:
                break
            if not reachable(x, z):
                continue
            n += 1
            for grid, cell in fields:
                col = grid.get((int(math.floor((x - x0) / cell)), int(math.floor((z - x0) / cell))))
                if col:
                    worst = max(worst, col[1])
    bad = [t for t in trees if not box_dead(t[0], t[1], t[2], t[2])]
    ok = n > 0 and worst <= 0.0 and not bad
    print("SURROUND reach check %s: %d reachable floor samples, highest land top there %s, %d trees over it"
          % ("PASS" if ok else "FAIL", n, "none" if worst == -999.0 else "%.1f" % worst, len(bad)))
    assert ok, "island rises over the reachable floor"


def wall(m, a, bb, y0, y1, col, di, dj):
    """side quad between the corners a and bb (x, z) facing (di, dj); checks its winding (Roblox culls back faces)"""
    p = [(bb[0], y0, bb[1]), (a[0], y0, a[1]), (a[0], y1, a[1]), (bb[0], y1, bb[1])]
    e1 = [p[1][k] - p[0][k] for k in range(3)]
    e2 = [p[2][k] - p[0][k] for k in range(3)]
    nx, nz = e1[1] * e2[2] - e1[2] * e2[1], e1[0] * e2[1] - e1[1] * e2[0]
    assert nx * di + nz * dj > 0, "wall faces inward at %s" % (a,)
    m.quad(p[0], p[1], p[2], p[3], col)


# -------------------------------------------------------------------------------------------------------- props

def tree(m, x, y, z, s, pink, rnd):
    h = 5.0 * s
    m.box((x, y + h / 2 - 0.3, z), (1.6 * s, h, 1.6 * s), tone(TRUNK, 1.05), TRUNK)
    leaf = LEAF[2] if pink else LEAF[0]
    leaf2 = tone(LEAF[2], 1.08) if pink else LEAF[1]
    m.box((x, y + h + 1.6 * s, z), (6.2 * s, 4.4 * s, 6.2 * s), tone(leaf, 1.08), leaf)
    m.box((x + 1.2 * s * rnd, y + h + 4.2 * s, z - 0.8 * s), (4.0 * s, 3.2 * s, 4.0 * s), tone(leaf2, 1.08), leaf2)


def waterfall(m, x, top, z, dx, dz, length, width):
    """a ribbon down the outside of a cliff face (dx, dz = the outward direction), foam at the lip and the bottom"""
    ox, oz = x + dx * 0.4, z + dz * 0.4
    px, pz = -dz, dx
    w = width / 2
    a = (ox - px * w, oz - pz * w)
    b = (ox + px * w, oz + pz * w)
    seg = [(top - 0.4, top + 0.6, WATER[2])]
    y = top - 0.4
    n = 0
    while y > top - length:
        y1 = max(y - 6.0, top - length)
        seg.append((y1, y, WATER[n % 2]))
        y, n = y1, n + 1
    for y0, y1, col in seg:
        m.quad((a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1]), col)
        m.quad((b[0], y0, b[1]), (a[0], y0, a[1]), (a[0], y1, a[1]), (b[0], y1, b[1]), tone(col, 0.92))


def main():
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    meshes = {k: Mesh("HubSurround" + k) for k in ("N", "E", "S", "W")}
    far = Mesh("HubSurroundFar")

    def quad_of(x, z):
        a = math.degrees(math.atan2(z, x))  # Roblox +Z = south
        if -135 <= a < -45:
            return meshes["N"]
        if -45 <= a < 45:
            return meshes["E"]
        if 45 <= a < 135:
            return meshes["S"]
        return meshes["W"]

    def grass_for(x, z, top):
        lvl = int(round((top - SHELF) / STEP))
        patch = fbm(x / 26.0 + 2, z / 26.0 + 6, 41)
        k = (lvl + (1 if patch > 0.55 else 0) + (2 if patch < 0.3 else 0)) % len(GRASS)
        g = GRASS[k]
        return tone(g, 1.0 + 0.012 * min(lvl, 10))

    grid = build_field(CELL, EXT, column, quad_of, grass_for)
    ring_fill = build_field(FILL, EXT, fill, quad_of, grass_for)
    x0 = -EXT
    # trees on the terraces: spaced by noise, never at the very edge or in the launch channel; in the bowl (south of
    # DEAD_Z) the canopy may overhang a neighbour one step up (canopy bottom 4.4 * s >= 4.4 over the cell), and every
    # canopy stays 8 studs clear of the reachable floor
    count, trees = 0, []
    for (i, j), (b, t) in sorted(grid.items()):
        x, z = x0 + (i + 0.5) * CELL, x0 + (j + 0.5) * CELL
        d = hub_dist(x, z)
        south = z > DEAD_Z
        if (d < 14 and not (south and t >= STEP)) or north_open(x, z) < 0.6 or channel_cap(x, z) is not None:
            continue
        r = _h(i, j, 91)
        dens = fbm(x / 60.0 + 8, z / 60.0 + 2, 57)
        nbs = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)) if south else ((1, 0), (-1, 0), (0, 1), (0, -1))
        if r < 0.10 + 0.32 * dens and all(grid.get((i + a, j + c), (0, -999))[1] <= t + (STEP if south else 0.0) for a, c in nbs):
            s = 0.9 + 0.9 * _h(i, j, 92) + 0.4 * smooth(40, 140, d)
            s = max(s, 1.0) if south else s
            jx, jz = (_h(i, j, 93) - 0.5) * 4.0, (_h(i, j, 94) - 0.5) * 4.0
            if not box_dead(x + jx, z + jz, 3.1 * s + 8.0, 3.1 * s + 8.0):
                continue
            tree(quad_of(x, z), x + jx, t, z + jz, s, _h(i, j, 95) < 0.18, _h(i, j, 96) - 0.5)
            trees.append((x + jx, z + jz, 3.1 * s))
            count += 1
    reach_check(((grid, CELL), (ring_fill, FILL)), x0, trees)
    # waterfalls: on outer cliff faces at chosen headings (south, south-west, south-east, east, west)
    falls = 0
    for deg in (78, 112, 140, 40, 8, 172, -22, -158):
        best = None
        for (i, j), (b, t) in grid.items():
            x, z = x0 + (i + 0.5) * CELL, x0 + (j + 0.5) * CELL
            a = math.degrees(math.atan2(z, x))
            if abs((a - deg + 180) % 360 - 180) > 6:
                continue
            d = hub_dist(x, z)
            if best is None or d > best[0]:
                best = (d, i, j, x, z, b, t)
        if not best:
            continue
        _, i, j, x, z, b, t = best
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (i + di, j + dj) not in grid and not (abs(x + di * CELL) < HX and abs(z + dj * CELL) < HZ):
                waterfall(quad_of(x, z), x + di * CELL / 2, t, z + dj * CELL / 2, di, dj, (t - b) + 30.0, CELL * 0.8)
                falls += 1
                break
    # floating islets beyond the edge, two of them either side of the launch channel
    islets = [(330, 30, -8, 38), (300, 75, 10, 30), (360, 112, -20, 44), (320, 150, 4, 32), (350, 200, -14, 40),
              (300, 235, 16, 28), (390, 255, -30, 36), (420, 285, -40, 30), (300, 300, 6, 26)]
    for k, (dist, deg, y, rad) in enumerate(islets):
        cx, cz = dist * math.cos(math.radians(deg)), dist * math.sin(math.radians(deg))
        # the list was laid out round the old 260 crop: move each islet with the new crop edges (x 310, z 250)
        cx, cz = cx + math.copysign(50.0, cx), cz - math.copysign(10.0, cz)

        def islet(x, z, cx=cx, cz=cz, y=y, rad=rad, k=k):
            r = math.hypot(x - cx, z - cz)
            edge = rad * (0.8 + 0.35 * fbm(math.atan2(z - cz, x - cx) * 1.3 + k, k * 1.7, 61))
            if r > edge:
                return None
            top = q(y + 4.0 * smooth(edge, 0.3 * edge, r) * (0.5 + fbm((x + k * 40) / 12.0, z / 12.0, 71)), 2.0)
            bottom = q(y - 4.0 - 0.9 * rad * math.sqrt(max(0.0, 1.0 - (r / edge) ** 1.5)), 3.0)
            return (bottom, max(top, bottom + 3.0))

        g2 = build_field(6.0, 440.0, islet, lambda x, z: far, grass_for) if False else None
        # islets use a local grid round their own centre (cheap): offset the field
        sub = {}
        n = int(rad * 2.6 / 6.0) + 2
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                c = islet(cx + i * 6.0, cz + j * 6.0)
                if c:
                    sub[(i, j)] = c
        _island_mesh(far, sub, cx, cz, 6.0, grass_for)
        top = max(t for _, t in sub.values()) if sub else y
        for tk in range(1 + k % 2):
            tx = cx + (tk - 0.5) * rad * 0.5
            c = islet(tx, cz)
            if c:
                tree(far, tx, c[1], cz + (k % 3 - 1) * 3.0, 1.1 + 0.3 * (k % 2), k % 3 == 0, 0.3)
    report = write(list(meshes.values()) + [far])
    print("SURROUND trees %d falls %d" % (count, falls))
    print(report)
    if "views" in ARGS:
        views()


def _island_mesh(m, sub, cx, cz, cell, grass_for):
    for (i, j), (b, t) in sub.items():
        xa, xb = cx + (i - 0.5) * cell, cx + (i + 0.5) * cell
        za, zb = cz + (j - 0.5) * cell, cz + (j + 0.5) * cell
        m.quad((xa, t, za), (xa, t, zb), (xb, t, zb), (xb, t, za), grass_for((xa + xb) / 2, (za + zb) / 2, t))
        m.quad((xa, b, za), (xb, b, za), (xb, b, zb), (xa, b, zb), UNDER)
        for di, dj, a, bb, k in ((1, 0, (xb, za), (xb, zb), 1.0), (-1, 0, (xa, zb), (xa, za), 0.86),
                                 (0, 1, (xb, zb), (xa, zb), 0.95), (0, -1, (xa, za), (xb, za), 0.9)):
            nb = sub.get((i + di, j + dj))
            gaps = [(b, t)] if nb is None else [(lo, hi) for lo, hi in ((b, min(t, nb[0])), (max(b, nb[1]), t)) if hi - lo > 0.05]
            for lo, hi in gaps:
                for y0, y1 in side_strips(lo, hi, t):
                    col = tone(LIP if y1 > t - 1.6 else (DIRT[int(y0 // 3) % 2] if (y0 + y1) / 2 > t - 9 else ROCK[int(y0 // 4) % 2]), k)
                    wall(m, a, bb, y0, y1, col, di, dj)


# ------------------------------------------------------------------------------------------------------- export

def to_bl(p):
    return (-p[0], p[2], p[1])


def _mat():
    mat = bpy.data.materials.get("vc") or bpy.data.materials.new("vc")
    mat.use_nodes = True
    nt = mat.node_tree
    if not any(n.type == "VERTEX_COLOR" for n in nt.nodes):
        vc = nt.nodes.new("ShaderNodeVertexColor")
        vc.layer_name = "Col"
        nt.links.new(vc.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
        nt.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.6
    return mat


def write(ms):
    mat = _mat()
    row = {"objects": [], "tris": 0, "tris_per_object": {}, "centres": {}, "stud": {}, "glow_color": None,
           "origin": "the hub floor centre at the floor top: Roblox (0, 2, -15.85); front -Z", "uv": "none (vertex colours)"}
    obs, lines, allv = [], [], []
    for M in ms:
        if not M.faces:
            continue
        vs = [Vector(to_bl(v)) for v in M.verts]
        # Roblox (x, y, z) -> Blender (-x, z, y) has determinant +1 (a rotation, no mirror): windings stay as built
        faces = M.faces
        me = bpy.data.meshes.new(M.name)
        me.from_pydata([tuple(v) for v in vs], [], faces)
        me.update()
        ca = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
        me.color_attributes.active_color = ca
        me.color_attributes.render_color_index = 0
        for poly in me.polygons:
            poly.use_smooth = False
            c = tuple(x / 255.0 for x in M.cols[poly.index]) + (1.0,)
            for li in poly.loop_indices:
                ca.data[li].color = c
        me.validate(clean_customdata=False)
        me.materials.append(mat)
        # self-check: every grass top must face up (+Z in Blender); a flipped winding would hide the island from above
        gset = set(GRASS) | {tone(g, 1.0 + 0.012 * k) for g in GRASS for k in range(40)}
        tops = [p for p in me.polygons if tuple(M.cols[p.index]) in gset]
        down = sum(1 for p in tops if p.normal.z < 0.9)
        assert tops and down == 0, "%s: %d of %d grass tops not facing up" % (M.name, down, len(tops))
        ob = bpy.data.objects.new(M.name, me)
        bpy.context.scene.collection.objects.link(ob)
        obs.append(ob)
        tris = M.tris()
        a = Vector([min(v[k] for v in M.verts) for k in range(3)])
        b = Vector([max(v[k] for v in M.verts) for k in range(3)])
        row["objects"].append(M.name)
        row["tris"] += tris
        row["tris_per_object"][M.name] = tris
        row["centres"][M.name] = [round((a[k] + b[k]) / 2, 4) for k in range(3)]
        row["stud"][M.name] = False
        allv += [a, b]
        lines.append("%s tris %d size %.0f x %.0f x %.0f%s" % (M.name, tris, b[0] - a[0], b[1] - a[1], b[2] - a[2],
                                                             "  OVER CAP" if tris > TRI_CAP else ""))
    mn = Vector([min(v[k] for v in allv) for k in range(3)])
    mx = Vector([max(v[k] for v in allv) for k in range(3)])
    row["size"] = [round(mx[k] - mn[k], 2) for k in range(3)]
    row["bbox_min"] = [round(v, 2) for v in mn]
    row["bbox_max"] = [round(v, 2) for v in mx]
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    kw = dict(filepath=os.path.join(OUT, "HubSurround.glb"), export_format="GLB", use_selection=True, export_yup=True,
              export_apply=True, export_normals=True, export_texcoords=True, export_materials="EXPORT")
    try:
        bpy.ops.export_scene.gltf(export_vertex_color="ACTIVE", **kw)
    except TypeError:
        bpy.ops.export_scene.gltf(export_colors=True, **kw)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "HubSurround.blend"), compress=True)
    with open(JSON, "w", encoding="utf-8") as f:
        json.dump({"HubSurround": row}, f, indent=1)
    lines.append("TOTAL tris %d, box %s" % (row["tris"], row["size"]))
    return "\n".join(lines)


def views():
    """three renders from where a player stands: the spawn looking south, a west plot looking west, the pad looking
    north-east; plus one from high above"""
    os.makedirs(QA, exist_ok=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    sc.view_settings.view_transform = "Standard"
    # the export is done: show the stored sRGB bytes as sRGB in the preview (Blender reads float colours as linear)
    for ob in sc.objects:
        if ob.type == "MESH" and ob.data.color_attributes.get("Col"):
            for e in ob.data.color_attributes["Col"].data:
                c = e.color
                e.color = (c[0] ** 2.2, c[1] ** 2.2, c[2] ** 2.2, 1.0)
    bpy.data.materials["vc"].use_backface_culling = True  # as Roblox draws it: a hole or a flipped side shows as sky
    world = bpy.data.worlds.new("w")
    sc.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.47, 0.74, 1.0, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(50), 0, math.radians(30))
    sc.collection.objects.link(sun)
    # the hub floor as a stand-in slab so the renders show the plateau, and a red ring at RING round the pad
    bpy.ops.mesh.primitive_cube_add(size=1)
    floor = bpy.context.active_object
    floor.scale = (HX * 2, HZ * 2, 4)
    floor.location = (0, 0, -2)
    bpy.ops.mesh.primitive_torus_add(major_radius=RING, minor_radius=0.7, major_segments=128, minor_segments=6,
                                     location=to_bl((PAD[0], 0.3, PAD[1])))
    red = bpy.data.materials.new("ring")
    red.use_nodes = True
    red.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (1.0, 0.05, 0.05, 1)
    bpy.context.active_object.data.materials.append(red)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.clip_end = 3000
    sc.collection.objects.link(cam)
    sc.camera = cam
    # (eye, look) in Roblox local coordinates (x, y up, z south); "top" is orthographic, north up
    shots = [("top", None, None), ("high", (0, 380, 560), (0, -20, -20)),
             ("pad_s", (0, 8, PAD[1]), (0, -4, 300)), ("mid_se", (0, 8, 0), (220, 0, 160)),
             ("west", (-80, 8, -40), (-300, -12, -30)), ("east", (80, 8, 20), (300, -4, 40)),
             ("pad_ne", (0, 8, PAD[1]), (220, -24, -260)), ("north", (0, 8, 60), (0, -10, -300)),
             ("ring_e", (105, 6, -75), (165, -2, -10))]
    files = []
    for name, eye, look in shots:
        if eye is None:
            cam.data.type, cam.data.ortho_scale = "ORTHO", 900.0
            cam.location, cam.rotation_euler = (0, 0, 900), (0, 0, math.pi)
        else:
            cam.data.type, cam.data.lens = "PERSP", 18
            e, l = Vector(to_bl(eye)), Vector(to_bl(look))
            cam.location = e
            cam.rotation_euler = (l - e).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(QA, name + ".png")
        bpy.ops.render.render(write_still=True)
        files.append(sc.render.filepath)
    # one sheet (2 columns, half size tiles) for a quick look: views.png
    import numpy as np
    w, h = sc.render.resolution_x // 2, sc.render.resolution_y // 2
    rows = (len(files) + 1) // 2
    sheet = np.ones((rows * h, 2 * w, 4), np.float32)
    for k, f in enumerate(files):
        im = bpy.data.images.load(f)
        px = np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], 4)[::2, ::2]
        r, c = divmod(k, 2)
        y0 = (rows - 1 - r) * h  # Blender image rows run bottom-up
        sheet[y0:y0 + h, c * w:(c + 1) * w] = px[:h, :w]
    out = bpy.data.images.new("views", 2 * w, rows * h, alpha=True)
    out.pixels.foreach_set(sheet.ravel())
    out.filepath_raw, out.file_format = os.path.join(QA, "views.png"), "PNG"
    out.save()
    print("VIEWS", files + [out.filepath_raw])


main()
