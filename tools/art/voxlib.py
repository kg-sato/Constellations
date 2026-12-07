"""voxlib: pixel / voxel builder for Constellation's blocky art pass (owner, 2026-12-07: pets, eggs and islands must read as
pixel / bit style). Blender headless only, imported by tools/art/vox_models.py; meshes leave through artlib.finish/export,
so units, axes (front = Blender -Y), vertex colours and pivots follow artlib's docstring.

A model is a dict of cubic cells (cell size s studs). Shapes rasterise into it; each cell keeps a palette key and a form
normal (the normal of the shape that made it). At build time every exposed cell face gets a pixel-art tone from its ramp
(dark, lo, base, hi) by how its form normal faces the key light, a small face-direction factor and a corner-occlusion
factor; equal-coloured coplanar faces are then merged into rectangles (greedy meshing) to keep the triangle count low.
"""
import math, random
import bmesh
from mathutils import Vector

import artlib as A

LIGHT = Vector((-0.45, -0.55, 0.70)).normalized()  # key light: front-left-top (front = -Y)
DIRS = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
DIR_F = {(0, 0, 1): 1.0, (0, 0, -1): 0.92, (1, 0, 0): 0.97, (-1, 0, 0): 0.99, (0, 1, 0): 0.96, (0, -1, 0): 1.0}  # Roblox lights faces too


def ramp(base, hi=None, lo=None, dark=None):
    """four tones from one sRGB colour: hue-shifted highlight (warmer), cooler shadows (pixel-art ramps)"""
    b = base
    hi = hi or tuple(min(255, int(c * 1.13 + 18)) for c in (b[0] + 8, b[1] + 6, b[2] - 4))
    lo = lo or tuple(max(0, int(c * 0.82)) for c in (b[0] - 6, b[1] - 2, b[2] + 10))
    dark = dark or tuple(max(0, int(c * 0.64)) for c in (b[0] - 12, b[1] - 6, b[2] + 16))
    return [dark, lo, tuple(b), hi]


class Vox:
    def __init__(self, s, pal, clean=False):
        self.s = s
        self.clean = clean  # clean voxel (plan 2026-12-07): tone bands from n.z only, no AO, no face-direction noise
        self.pal = {k: (v if isinstance(v, list) else ramp(v)) for k, v in pal.items()}
        self.cells = {}  # (i, j, k) -> key
        self.nrm = {}    # (i, j, k) -> form normal (Vector) or None (flat: always base tone)

    # ---------------------------------------------------------------- rasterising
    def _fill(self, key, lo, hi, inside, normal):
        s = self.s
        for i in range(math.floor(lo[0] / s) - 1, math.ceil(hi[0] / s) + 1):
            x = (i + 0.5) * s
            for j in range(math.floor(lo[1] / s) - 1, math.ceil(hi[1] / s) + 1):
                y = (j + 0.5) * s
                for k in range(math.floor(lo[2] / s) - 1, math.ceil(hi[2] / s) + 1):
                    z = (k + 0.5) * s
                    if inside(x, y, z):
                        self.cells[(i, j, k)] = key
                        self.nrm[(i, j, k)] = normal(x, y, z) if normal else None

    def ell(self, key, c, r, flat=False):
        c, r = Vector(c), Vector(r)
        def inside(x, y, z):
            return ((x - c.x) / r.x) ** 2 + ((y - c.y) / r.y) ** 2 + ((z - c.z) / r.z) ** 2 <= 1.0
        def normal(x, y, z):
            return Vector(((x - c.x) / r.x ** 2, (y - c.y) / r.y ** 2, (z - c.z) / r.z ** 2)).normalized()
        self._fill(key, c - r, c + r, inside, None if flat else normal)

    def box(self, key, lo, hi, flat=False):
        lo, hi = Vector(lo), Vector(hi)
        c, h = (lo + hi) / 2, (hi - lo) / 2
        def inside(x, y, z):
            return lo.x <= x <= hi.x and lo.y <= y <= hi.y and lo.z <= z <= hi.z
        def normal(x, y, z):
            d = Vector(((x - c.x) / max(h.x, 1e-6), (y - c.y) / max(h.y, 1e-6), (z - c.z) / max(h.z, 1e-6)))
            return d.normalized() if d.length > 1e-6 else Vector((0, 0, 1))
        self._fill(key, lo, hi, inside, None if flat else normal)

    def cap(self, key, a, b, r0, r1, flat=False):
        """tapered capsule a -> b (limbs, tufts, feet, horns)"""
        a, b = Vector(a), Vector(b)
        ab = b - a
        L2 = max(ab.length_squared, 1e-9)
        m = max(r0, r1)
        def t_of(p):
            return max(0.0, min(1.0, (p - a).dot(ab) / L2))
        def inside(x, y, z):
            p = Vector((x, y, z)); t = t_of(p)
            return (p - (a + ab * t)).length <= r0 + (r1 - r0) * t
        def normal(x, y, z):
            p = Vector((x, y, z)); t = t_of(p); d = p - (a + ab * t)
            return d.normalized() if d.length > 1e-6 else Vector((0, 0, 1))
        lo = Vector((min(a.x, b.x) - m, min(a.y, b.y) - m, min(a.z, b.z) - m))
        hi = Vector((max(a.x, b.x) + m, max(a.y, b.y) + m, max(a.z, b.z) + m))
        self._fill(key, lo, hi, inside, None if flat else normal)

    def cyl(self, key, c, r, z0, z1, sides=0, flat=False):
        """upright cylinder (axis Blender Z) from z0 to z1; sides > 0 makes a regular prism"""
        c = Vector(c)
        def inside(x, y, z):
            if not (z0 <= z <= z1):
                return False
            dx, dy = x - c.x, y - c.y
            if sides:
                a = math.atan2(dy, dx); seg = math.tau / sides
                return math.hypot(dx, dy) * math.cos((a % seg) - seg / 2) <= r * math.cos(seg / 2)
            return dx * dx + dy * dy <= r * r
        def normal(x, y, z):
            d = Vector((x - c.x, y - c.y, 0))
            return d.normalized() if d.length > 1e-6 else Vector((0, 0, 1))
        self._fill(key, (c.x - r, c.y - r, z0), (c.x + r, c.y + r, z1), inside, None if flat else normal)

    def carve(self, test):
        s = self.s
        for k in [k for k in self.cells if test((k[0] + 0.5) * s, (k[1] + 0.5) * s, (k[2] + 0.5) * s)]:
            del self.cells[k]; self.nrm.pop(k, None)

    def paint(self, key, test, only=None, flat=True):
        s = self.s
        for k, v in list(self.cells.items()):
            if (only is None or v in only) and test((k[0] + 0.5) * s, (k[1] + 0.5) * s, (k[2] + 0.5) * s):
                self.cells[k] = key
                if flat:
                    self.nrm[k] = None

    def front_paint(self, key, test_xz, depth=1, from_front=True):
        """paint the first `depth` cells seen from the front (-Y) in every (x, z) column where test_xz holds: eyes, cheeks"""
        s = self.s
        cols = {}
        for (i, j, k) in self.cells:
            cols.setdefault((i, k), []).append(j)
        for (i, k), js in cols.items():
            if not test_xz((i + 0.5) * s, (k + 0.5) * s):
                continue
            for j in sorted(js, reverse=not from_front)[:depth]:
                self.cells[(i, j, k)] = key; self.nrm[(i, j, k)] = None

    def speckle(self, key, base, frac, seed=1):
        """dither a fraction of surface cells of `base` (pixel texture, never everywhere)"""
        rnd = random.Random(seed)
        for k, v in list(self.cells.items()):
            if v == base and self.surface(k) and rnd.random() < frac:
                self.cells[k] = key

    def surface(self, k):
        i, j, kk = k
        return any((i + d[0], j + d[1], kk + d[2]) not in self.cells for d in DIRS)

    def mirror_x(self):
        """copy every cell to the other side of x = 0 (cells are centred at (i + .5) * s, so i -> -1 - i)"""
        for (i, j, k), v in list(self.cells.items()):
            self.cells[(-1 - i, j, k)] = v
            n = self.nrm.get((i, j, k))
            self.nrm[(-1 - i, j, k)] = Vector((-n.x, n.y, n.z)) if n is not None else None

    # ---------------------------------------------------------------- meshing
    def tone(self, k):
        r = self.pal[self.cells[k]]
        n = self.nrm.get(k)
        if n is None or len(r) == 1:
            return r[2] if len(r) > 2 else r[0]
        if self.clean:
            return r[3] if n.z > 0.55 else r[1] if n.z < -0.35 else r[2]
        d = n.dot(LIGHT)
        return r[3] if d > 0.68 else r[2] if d > -0.4 else r[1] if d > -0.9 else r[0]

    def build(self, ao=0.035):
        """exposed faces -> greedy-merged quads in one bmesh; returns (bm, face_colors)"""
        cells, s = self.cells, self.s
        if self.clean:
            ao = 0.0
        planes = {}  # (axis, sign, layer) -> {(u, v): colour}
        for k in cells:
            base = None
            for d in DIRS:
                nb = (k[0] + d[0], k[1] + d[1], k[2] + d[2])
                if nb in cells:
                    continue
                if base is None:
                    base = self.tone(k)
                ax = 0 if d[0] else 1 if d[1] else 2
                sg = d[ax]
                u_ax, v_ax = [a for a in (0, 1, 2) if a != ax]
                occ = 0
                for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    q = list(nb); q[u_ax] += du; q[v_ax] += dv
                    occ += tuple(q) in cells
                f = (1.0 if self.clean else DIR_F[d]) * (1.0 - ao * occ)
                col = tuple(max(0, min(255, int(round(c * f / 3.0) * 3))) for c in base)  # quantise so merges happen
                # Roblox reads COLOR_0 as sRGB, but artlib.lin() writes linear (glTF spec): pre-encode so the game shows `col`
                col = tuple(int(round(255 * (c / 255) ** (1 / 2.2))) for c in col)
                layer = k[ax] + (1 if sg > 0 else 0)
                planes.setdefault((ax, sg, layer), {})[(k[u_ax], k[v_ax])] = col
        bm = bmesh.new()
        vmap, fcols = {}, []
        def vert(p):
            key = (round(p[0], 5), round(p[1], 5), round(p[2], 5))
            if key not in vmap:
                vmap[key] = bm.verts.new(key)
            return vmap[key]
        for (ax, sg, layer), grid in planes.items():
            u_ax, v_ax = [a for a in (0, 1, 2) if a != ax]
            left = dict(grid)
            for (u, v) in sorted(grid):
                if (u, v) not in left:
                    continue
                col = left[(u, v)]
                w = 1
                while left.get((u + w, v)) == col:
                    w += 1
                h = 1
                while all(left.get((u + x, v + h)) == col for x in range(w)):
                    h += 1
                for x in range(w):
                    for y in range(h):
                        del left[(u + x, v + y)]
                quad = []
                for du, dv in ((0, 0), (w, 0), (w, h), (0, h)):
                    p = [0.0, 0.0, 0.0]
                    p[ax] = layer * s; p[u_ax] = (u + du) * s; p[v_ax] = (v + dv) * s
                    quad.append(vert(p))
                # winding: outward normal along +ax when sg > 0 (u x v order depends on the axis pair)
                cross_pos = (u_ax, v_ax) in ((0, 1), (1, 2), (2, 0))
                if (sg > 0) != cross_pos:
                    quad.reverse()
                bm.faces.new(quad)
                fcols.append(col)
        return bm, fcols

    def to_object(self):
        bm, fcols = self.build()
        return A._obj(bm, (255, 255, 255), smooth=False, face_colors=fcols)

    def stats(self):
        return {"cells": len(self.cells)}
