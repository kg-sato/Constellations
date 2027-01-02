"""worldkit: colossal voxel set pieces for the reveal worlds (tools/art/reveal_worlds.py). Headless Blender only.

The pets' sculpt.py works on one small lattice around a pet and voxlib.py loops over cells in Python; a wing, a moon or a
clock ring as tall as a mountain needs a few hundred thousand cells, so this grid is numpy from end to end. The look is the
same: cubes, a palette ramp picked by face direction (studlib.tone), darker creases, equal coplanar faces merged.

Everything is written in ROBLOX space, in studs: X right, Y up, Z toward the camera (a piece's front faces +Z). Export turns
it into Blender's axes, so a MeshPart lands in Studio exactly as it was written here.

    g = Grid(2.5, (-50, 0, -50), (50, 90, 50), {"gold": (255, 200, 60)})      # cell size, box, palette
    g.add(g.ell((0, 40, 0), (30, 40, 30)), "gold")      # masks are bool arrays; g.X, g.Y, g.Z are the cell centres
    g.cut(...); g.paint(mask, "rim"); g.speckle("gold", "rim", 0.1)
    piece(world, "Bell", g, pivot=(0, 90, 0), kind="part")
    export(world)                                        # assets/models/RevealWorlds/<world>.glb + .json
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

import studlib as S  # noqa: E402
from sculpt import rich_ramp  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "models", "RevealWorlds")
MAX_TRIS = 20000
DIRS = [(0, 1), (0, -1), (1, 1), (1, -1), (2, 1), (2, -1)]
# a Roblox-space direction as studlib.tone wants it (Blender axes: -x, z, y); the camera side +Z counts as the front
TONE = {(0, 1): (0, 0, 0), (0, -1): (0.1, 0, 0), (1, 1): (0, 0, 1), (1, -1): (0, 0, -1), (2, 1): (0, -1, 0), (2, -1): (0, 1, 0)}
WORLDS = {}
OWN_LIGHT = {"Stage", "Shared", "Floors", "Storm", "Uncommon", "Epic", "Legendary"}     # their scripts paint the soft light themselves; the others get it at the export (relight.py)


def noise2(shape, cell, seed):
    """blocky-smooth value noise in 0..1 over a 2-D or 3-D shape, one random value every `cell` cells"""
    rng = np.random.default_rng(seed)
    small = rng.random([max(2, int(math.ceil(n / cell)) + 2) for n in shape])
    out = small
    for ax, n in enumerate(shape):
        t = np.arange(n) / cell
        i = np.floor(t).astype(int)
        f = t - i
        f = f * f * (3 - 2 * f)
        sh = [1] * out.ndim
        sh[ax] = n
        f = f.reshape(sh)
        out = np.take(out, i, ax) * (1 - f) + np.take(out, i + 1, ax) * f
    return out


class Grid:
    def __init__(self, s, lo, hi, pal, ao=1.0, flat=False):
        self.s, self.ao, self.flat = float(s), ao, flat
        self.lo = np.floor(np.array(lo, float) / s) * s
        self.n = np.maximum(np.ceil((np.array(hi, float) - self.lo) / s).astype(int), 1)
        self.g = np.zeros(self.n, np.uint8)
        self.keys = [None]
        self.pal = {k: (v if isinstance(v, list) else rich_ramp(v)) for k, v in pal.items()}
        c = [(np.arange(self.n[a]) + 0.5) * s + self.lo[a] for a in range(3)]
        self.X, self.Y, self.Z = c[0][:, None, None], c[1][None, :, None], c[2][None, None, :]

    # ------------------------------------------------------------------ masks
    def ell(self, c, r):
        r = (r, r, r) if isinstance(r, (int, float)) else r
        return ((self.X - c[0]) / r[0]) ** 2 + ((self.Y - c[1]) / r[1]) ** 2 + ((self.Z - c[2]) / r[2]) ** 2 <= 1

    def box(self, lo, hi):
        return ((self.X >= lo[0]) & (self.X <= hi[0]) & (self.Y >= lo[1]) & (self.Y <= hi[1]) & (self.Z >= lo[2]) & (self.Z <= hi[2]))

    def cap(self, a, b, ra, rb=None, flat=(1, 1, 1)):
        rb = ra if rb is None else rb
        a, b = np.array(a, float), np.array(b, float)
        d = b - a
        px, py, pz = self.X - a[0], self.Y - a[1], self.Z - a[2]
        t = np.clip((px * d[0] + py * d[1] + pz * d[2]) / max(d @ d, 1e-9), 0, 1)
        q = ((px - t * d[0]) / flat[0]) ** 2 + ((py - t * d[1]) / flat[1]) ** 2 + ((pz - t * d[2]) / flat[2]) ** 2
        return q <= (ra + (rb - ra) * t) ** 2

    def poly(self, pts, axis, a, b):
        """a polygon in the plane across `axis` (0 x: (z, y), 1 y: (x, z), 2 z: (x, y) points), from a to b along it"""
        U, V, W = {0: (self.Z, self.Y, self.X), 1: (self.X, self.Z, self.Y), 2: (self.X, self.Y, self.Z)}[axis]
        inside = np.zeros(np.broadcast(U, V).shape, bool)
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if y1 != y2:
                inside = inside ^ (((y1 > V) != (y2 > V)) & (U < (x2 - x1) * (V - y1) / (y2 - y1) + x1))
        return inside & (W >= a) & (W <= b)

    # ------------------------------------------------------------------ edits
    def _k(self, key):
        if key not in self.keys:
            self.keys.append(key)
        return self.keys.index(key)

    def _full(self, m):
        return np.broadcast_to(m, self.g.shape)

    def add(self, m, key, keep=False):
        m = self._full(m)
        if keep:
            m = m & (self.g == 0)
        self.g[m] = self._k(key)
        return self

    def cut(self, m):
        self.g[self._full(m)] = 0
        return self

    def paint(self, m, key, only=None):
        m = self._full(m) & (self.g > 0)
        if only:
            m = m & np.isin(self.g, [self._k(k) for k in ([only] if isinstance(only, str) else only)])
        self.g[m] = self._k(key)
        return self

    def speckle(self, only, key, frac, seed=1, cell=2):
        """recolours patches of `only` (noise blobs `cell` cells wide): broken-up stone, not salt and pepper"""
        return self.paint(noise2(self.g.shape, cell, seed) < frac, key, only)

    # ------------------------------------------------------------------ mesh
    def mesh(self, skip=()):
        """skip = (axis, sign) directions nobody ever sees, such as the underside of something that lies on the ground"""
        g = np.pad(self.g, 1)
        occ = g > 0
        verts, quads, cols = [], [], []
        ramps = [None] + [self.pal[k] for k in self.keys[1:]]
        for axis, sign in DIRS:
            if (axis, sign) in skip:
                continue
            front = np.roll(occ, -sign, axis)
            face = occ & ~front
            if not face.any():
                continue
            u, v = [a for a in range(3) if a != axis]
            lvl = np.zeros(g.shape, np.uint8)
            if self.ao > 0 and not self.flat:
                near = sum(np.roll(np.roll(front, du, u), dv, v).astype(np.uint8) for du in (-1, 0, 1) for dv in (-1, 0, 1) if du or dv)
                lvl[near >= 3] = 1
                lvl[near >= 5] = 2
            fid = np.zeros(g.shape, np.int32)
            table = [None]
            for ki in range(1, len(ramps)):
                r = ramps[ki]
                base = tuple(r[2]) if self.flat else S.tone(r, Vector(TONE[(axis, sign)]))
                if (axis, sign) == (0, 1):          # the left side takes the key light, the right side a shade
                    base = S.clampc(S.mix(r[2], r[1], 0.35), hi=255)
                for a in range(3):
                    m = face & (g == ki) & (lvl == a)
                    if m.any():
                        table.append(S.clampc(S.mix(base, r[0], (0.0, 0.2, 0.38)[a] * self.ao), hi=255) if a else base)
                        fid[m] = len(table) - 1
            F = np.moveaxis(fid, axis, 0)
            for si in np.flatnonzero(F.any(axis=(1, 2))):
                plane = (si - 1 + (1 if sign > 0 else 0)) * self.s + self.lo[axis]
                for i0, i1, j0, j1, c in _rects(F[si]):
                    q = [(i0, j0), (i1, j0), (i1, j1), (i0, j1)]
                    if (sign > 0) != ((u, v) in ((0, 1), (1, 2))):   # u x v points along +axis for (x, y) and (y, z)
                        q.reverse()
                    k = len(verts)
                    for a, b in q:
                        p = [0.0, 0.0, 0.0]
                        p[axis], p[u], p[v] = plane, (a - 1) * self.s + self.lo[u], (b - 1) * self.s + self.lo[v]
                        verts.append(p)
                    quads.append((k, k + 1, k + 2, k + 3))
                    cols.append(table[c])
        return Mesh(verts, quads, cols)


def _rects(A):
    """equal cells of a 2-D int array merged into rectangles (i0, i1, j0, j1, id); 0 = empty"""
    out, live = [], {}
    H, W = A.shape
    for i in range(H + 1):
        cur = {}
        if i < H and A[i].any():
            row = A[i]
            cuts = np.concatenate(([0], np.flatnonzero(row[1:] != row[:-1]) + 1, [W]))
            for j0, j1 in zip(cuts[:-1], cuts[1:]):
                c = int(row[j0])
                if c:
                    key = (int(j0), int(j1), c)
                    cur[key] = live.pop(key, i)
        for (j0, j1, c), i0 in live.items():
            out.append((i0, i, j0, j1, c))
        live = cur
    return out


class Mesh:
    """raw polygons in Roblox space: verts, faces (any length, counter-clockwise from outside), one sRGB colour a face, uv
    per face corner (None = no texture). round = (a colour, a normal) for every vertex: light and colour run smoothly over it"""
    def __init__(self, verts=(), faces=(), cols=(), uvs=None, round=None):
        self.verts, self.faces, self.cols, self.uvs, self.round = list(verts), list(faces), list(cols), uvs, round
        self.corners = {}

    def add(self, verts, faces, cols, corners=None):
        """corners = for every face a colour at each of its corners (or None): a flat facet with light running over it"""
        k = len(self.verts)
        for i, c in enumerate(corners or ()):
            if c is not None:
                self.corners[len(self.faces) + i] = c
        self.verts += [tuple(v) for v in verts]
        self.faces += [tuple(i + k for i in f) for f in faces]
        self.cols += [tuple(c) for c in cols]
        return self

    def tris(self):
        return sum(len(f) - 2 for f in self.faces)


def crystal(m, c, r, up, down, sides, ramp, twist=0.0, squash=1.0):
    """a faceted crystal (two pyramids on one belt) added to the raw mesh m: ramp = [dark, lo, base, hi], a tone a facet"""
    n = sides
    ring = [(c[0] + r * math.cos(twist + math.tau * i / n), c[1], c[2] + r * squash * math.sin(twist + math.tau * i / n)) for i in range(n)]
    v = ring + [(c[0], c[1] + up, c[2]), (c[0], c[1] - down, c[2])]
    f, k = [], []
    for i in range(n):
        j = (i + 1) % n
        lit = 0.5 + 0.5 * math.cos(twist + math.tau * (i + 0.5) / n - 2.2)     # the key light comes from the upper left
        f.append((n, j, i))
        k.append(ramp[3] if lit > 0.66 else ramp[2] if lit > 0.33 else S.clampc(S.mix(ramp[2], ramp[1], 0.6), hi=255))
        f.append((n + 1, i, j))
        k.append(ramp[2] if lit > 0.75 else ramp[1] if lit > 0.35 else ramp[0])
    return m.add(v, f, k)


# ------------------------------------------------------------------------------------------------ pieces and export

def piece(world, name, m, pivot=None, kind="part", **extra):
    """registers a piece. pivot = the point (Roblox space) the game turns it about (default: the box's centre). kind: part
    (lit) | glow (Neon, keeps its vertex colours) | glass | tex (textured, unlit)"""
    m = m.mesh() if isinstance(m, Grid) else m
    v = np.array(m.verts, float)
    lo, hi = v.min(0), v.max(0)
    c = (lo + hi) / 2
    p = c if pivot is None else np.array(pivot, float)
    t = m.tris()
    WORLDS.setdefault(world, []).append((name, m, dict(name=name, kind=kind, tris=t, size=[round(float(x), 3) for x in hi - lo],
                                                       pivot=[round(float(x), 3) for x in p - c], **extra)))
    print("PIECE %-10s %-14s %6d tris  %s%s" % (world, name, t, "x".join("%.0f" % x for x in hi - lo),
                                               "   OVER THE LIMIT" if t > MAX_TRIS or (hi - lo).max() > 2048 else ""), flush=True)
    return m


def _object(name, m):
    v = np.array(m.verts, float)
    c = (v.min(0) + v.max(0)) / 2
    v = v - c
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-x, z, y) for x, y, z in v.tolist()], [], m.faces)
    me.update()
    if m.uvs is not None:
        uv = me.uv_layers.new(name="UVMap")
        for poly in me.polygons:
            for ci, li in enumerate(poly.loop_indices):
                uv.data[li].uv = m.uvs[poly.index][ci]
    ca = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    me.color_attributes.active_color = ca
    me.color_attributes.render_color_index = 0
    col = np.array([tuple(c[:3]) for c in m.cols], np.float32) / 255.0     # sRGB numbers, as studlib writes them
    n = np.array([len(f) for f in m.faces])
    flat = np.ones((int(n.sum()), 4), np.float32)
    flat[:, :3] = np.repeat(col, n, 0)
    if m.corners:
        first = np.concatenate([[0], np.cumsum(n)])
        for i, c in m.corners.items():
            flat[first[i]:first[i + 1], :3] = np.array(c, np.float32)[:, :3] / 255.0
    if m.round:
        flat[:, :3] = np.array(m.round[0], np.float32)[np.concatenate([np.array(f) for f in m.faces])] / 255.0
    ca.data.foreach_set("color", flat.ravel())
    me.validate(clean_customdata=False)
    if m.round:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.normals_split_custom_set_from_vertices([(-x, z, y) for x, y, z in np.array(m.round[1], float).tolist()])
    me.materials.append(bpy.data.materials.get("vc") or S.Pet._material(None))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def export(world):
    os.makedirs(OUT, exist_ok=True)
    obs = [_object(n, m) for n, m, _ in WORLDS[world]]
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, world + ".glb"), export_format="GLB", use_selection=True, export_yup=True,
                              export_apply=True, export_normals=True, export_texcoords=True, export_materials="EXPORT",
                              export_vertex_color="ACTIVE")
    with open(os.path.join(OUT, world + ".json"), "w", encoding="utf-8") as f:
        json.dump({"world": world, "pieces": [i for _, _, i in WORLDS[world]]}, f, indent=1)
    glb = os.path.join(OUT, world + ".glb")
    import relight
    if world in OWN_LIGHT:
        relight.mark(glb)
    else:
        relight.relight(glb, glb, 1 if world == "TierBits" else 1.22, 0, True, keep=[i["name"] for _, _, i in WORLDS[world] if i["kind"] != "part"])  # TierBits: many copies of them float in the hub
    print("WORLD %s: %d pieces, %d tris -> %s.glb" % (world, len(obs), sum(i["tris"] for _, _, i in WORLDS[world]), world), flush=True)
    return obs


def sheet(world, path, cols=4, cell=480):
    """a look at every piece of a world, three-quarter view, each scaled to the same size (Workbench, vertex colours)"""
    sc = bpy.context.scene
    keep = {o.name for o in sc.objects}
    obs = [_object("v_" + n, m) for n, m, _ in WORLDS[world]]
    n = len(obs)
    rows = math.ceil(n / cols)
    for i, o in enumerate(obs):
        big = max(max(o.dimensions), 1e-3)
        o.scale = [2.0 / big] * 3
        o.rotation_euler = (math.radians(-22), 0, math.radians(32))       # front (+Z in Roblox = +Y here) toward the camera
        o.location = ((i % cols) * -2.6, 0, -(i // cols) * 2.6)
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "FLAT"
    sc.display.shading.color_type = "VERTEX"
    sc.view_settings.view_transform = "Raw"
    sc.render.film_transparent = False
    sc.display.shading.background_type = "VIEWPORT"
    sc.display.shading.background_color = (0.30, 0.34, 0.42)
    cd = bpy.data.cameras.new("sheet")
    cd.type = "ORTHO"
    cd.ortho_scale = 2.6 * max(cols, rows * 1.0)
    cd.clip_end = 1000
    cam = bpy.data.objects.new("sheet", cd)
    sc.collection.objects.link(cam)
    cam.location = (-(cols - 1) * 1.3, 100, -(rows - 1) * 1.3)
    cam.rotation_euler = (math.radians(90), 0, math.radians(180))
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = cols * cell, rows * cell
    if rows > cols:
        cd.ortho_scale = 2.6 * rows
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    for o in list(sc.objects):
        if o.name not in keep:
            bpy.data.objects.remove(o)
    print("SHEET", path, flush=True)
