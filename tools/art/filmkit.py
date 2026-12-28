"""filmkit: a fast voxel builder for the big film sets (docs/FILM_PLAN.md, films 3 to 6), used by tools/art/film_sets.py.
Headless Blender 4.3 only.

Everything is modelled in ROBLOX axes (x right, y up, z back: a model's front is -Z, its LookVector) and in studs, so the
numbers in the art script are the numbers in the game script. A model is one or more Grids (own cell size each); a cell
holds a palette key. Keys that start with "Glow" leave as separate white meshes named <Model>_<Key> (Neon in the game, its
colour set there; Grid.heat bakes a gradient of eight greys into them, which the game's colour multiplies); keys that start with "Tint" leave as separate near-white meshes <Model>_<Key> that the game colours
through Part.Color; every other key goes into the one mesh <Model>.

Colours follow the corridor props (sky_props.P): studlib.ramp tones by face direction, plus a light corner shade so the
flat walls of a 200-stud statue still read. Equal neighbours merge into rectangles.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh  # noqa: E402
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

import artlib as A  # noqa: E402
import studlib as S  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "models", "FilmSets")
QA = os.path.join(ROOT, "qa", "film_sets")


def angles(rx, ry, rz):
    """CFrame.Angles(rx, ry, rz) in degrees as a 3x3 matrix"""
    a, b, c = (math.radians(v) for v in (rx, ry, rz))
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return X @ Y @ Z


def hash3(i, j, k, seed):
    h = (i * 374761393 + j * 668265263 + k * 2147483647 + seed * 1274126177) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    return ((h ^ (h >> 16)) & 0xffff) / 65535.0


def noise(x, y, z, seed=0):
    """smooth value noise 0..1 on arrays"""
    xi, yi, zi = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64), np.floor(z).astype(np.int64)
    fx, fy, fz = x - xi, y - yi, z - zi
    fx, fy, fz = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy), fz * fz * (3 - 2 * fz)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (fx if dx else 1 - fx) * (fy if dy else 1 - fy) * (fz if dz else 1 - fz)
                out = out + w * hash3(xi + dx, yi + dy, zi + dz, seed)
    return out


def cover(g, under, once=False):
    """[(u, v, w, h, code)]: rectangles that cover a layer of faces (0 = no face). Each may run on over the cells `under` other blocks,
    where nobody sees it (once = no two over the same cell); the shorter of two greedy tries, along u first and along v first"""
    best = None
    for flip in (False, True):
        a, free = (g.T, under.T) if flip else (g, under)
        left, spare, out = a != 0, free.copy(), []
        for u, v in zip(*np.nonzero(a)):
            if not left[u, v]:
                continue
            c = a[u, v]
            fits = lambda i, j: (left[i, j] & (a[i, j] == c)) | spare[i, j]
            line = fits(slice(u, None), v)
            w = len(line) if line.all() else int(np.argmin(line))
            w = int(np.nonzero(a[u:u + w, v])[0].max()) + 1  # it ends on a face, not on a covered cell
            h = 1
            while v + h < a.shape[1] and fits(slice(u, u + w), v + h).all():
                h += 1
            h = int(np.nonzero(a[u:u + w, v:v + h].any(axis=0))[0].max()) + 1
            left[u:u + w, v:v + h] = False
            if once:
                spare[u:u + w, v:v + h] = False
            out.append((v, u, h, w, c) if flip else (u, v, w, h, c))
        if best is None or len(out) < len(best):
            best = out
    return best


class Grid:
    once = False  # True: its faces never lie double, not even inside the solid (round shapes cost up to a tenth more triangles)

    def __init__(self, s, lo, hi):
        self.s = float(s)
        self.i0 = np.floor(np.array(lo, float) / s).astype(int)
        n = np.ceil(np.array(hi, float) / s).astype(int) - self.i0
        self.n = tuple(int(v) for v in n)
        self.a = np.zeros(self.n, np.uint8)
        self.keys = [None]
        self.h = np.full(self.n, 7, np.uint8)  # the heat of Glow cells
        self.folds = set()  # the Tint keys that got a heat of their own
        ax = [((np.arange(self.n[d]) + self.i0[d] + 0.5) * s).astype(np.float32) for d in range(3)]
        self.X, self.Y, self.Z = np.meshgrid(*ax, indexing="ij")

    def id(self, key):
        if key not in self.keys:
            self.keys.append(key)
        return self.keys.index(key)

    # ---------------------------------------------------------------- shapes: masks over the grid
    def loc(self, c, rot=None):
        x, y, z = self.X - c[0], self.Y - c[1], self.Z - c[2]
        if rot is None or not any(rot):
            return x, y, z
        R = angles(*rot).T  # world -> local
        return tuple(R[i, 0] * x + R[i, 1] * y + R[i, 2] * z for i in range(3))

    def box(self, lo, hi):
        return ((self.X >= lo[0]) & (self.X <= hi[0]) & (self.Y >= lo[1]) & (self.Y <= hi[1]) & (self.Z >= lo[2]) & (self.Z <= hi[2]))

    def rbox(self, c, half, rot=None, taper=None, rnd=0.0):
        """a turned box; taper = (kx, kz) scales the half-width at the local top (bottom = 1); rnd rounds its edges"""
        x, y, z = self.loc(c, rot)
        hx, hz = half[0], half[2]
        if taper:
            t = np.clip((y / half[1] + 1) / 2, 0, 1)
            hx, hz = half[0] * (1 + (taper[0] - 1) * t), half[2] * (1 + (taper[1] - 1) * t)
        if rnd <= 0:
            return (abs(x) <= hx) & (abs(y) <= half[1]) & (abs(z) <= hz)
        qx, qy, qz = np.maximum(abs(x) - hx + rnd, 0), np.maximum(abs(y) - half[1] + rnd, 0), np.maximum(abs(z) - hz + rnd, 0)
        return qx * qx + qy * qy + qz * qz <= rnd * rnd

    def ell(self, c, r, rot=None):
        x, y, z = self.loc(c, rot)
        return (x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2 <= 1

    def cap(self, a, b, ra, rb=None):
        """a tapered capsule from a to b"""
        rb = ra if rb is None else rb
        a, b = np.array(a, float), np.array(b, float)
        d = b - a
        px, py, pz = self.X - a[0], self.Y - a[1], self.Z - a[2]
        t = np.clip((px * d[0] + py * d[1] + pz * d[2]) / max(d @ d, 1e-9), 0, 1)
        return (px - d[0] * t) ** 2 + (py - d[1] * t) ** 2 + (pz - d[2] * t) ** 2 <= (ra + (rb - ra) * t) ** 2

    def cyl(self, c, r, h, axis=1, r2=None, sides=0, rot=None):
        """a cylinder (or a regular prism with `sides`) centred on c, half-height h along a local axis, r at the low end"""
        p = self.loc(c, rot)
        u, w = [p[i] for i in range(3) if i != axis]
        t = p[axis]
        rr = r if r2 is None else r + (r2 - r) * np.clip((t / h + 1) / 2, 0, 1)
        d = np.sqrt(u * u + w * w)
        if sides:
            seg = 2 * math.pi / sides
            a = np.arctan2(w, u)
            d = d * np.cos((a % seg) - seg / 2) / math.cos(seg / 2)
        return (d <= rr) & (abs(t) <= h)

    def poly(self, pts, lo, hi, axis=2):
        """an outline extruded along an axis: pts are (u, v) = (x, y) for axis 2, (z, y) for axis 0, (x, z) for axis 1"""
        u, v, t = {2: (self.X, self.Y, self.Z), 0: (self.Z, self.Y, self.X), 1: (self.X, self.Z, self.Y)}[axis]
        ins = np.zeros(self.n, bool)
        j = len(pts) - 1
        for i in range(len(pts)):
            (xi, zi), (xj, zj) = pts[i], pts[j]
            if zi != zj:
                ins ^= ((zi > v) != (zj > v)) & (u < (xj - xi) * (v - zi) / (zj - zi) + xi)
            j = i
        return ins & (t >= lo) & (t <= hi)

    def feather(self, a, b, w, t, up=(0, 0, 1)):
        """a flat feather from root a to tip b: width w (rounded tip, narrow root), thickness t along `up`"""
        a, b = np.array(a, float), np.array(b, float)
        d = b - a
        L = np.linalg.norm(d)
        f = d / L
        n = np.array(up, float)
        n = n - f * (n @ f)
        n /= np.linalg.norm(n)
        s = np.cross(f, n)
        px, py, pz = self.X - a[0], self.Y - a[1], self.Z - a[2]
        u = (px * f[0] + py * f[1] + pz * f[2]) / L
        v = px * s[0] + py * s[1] + pz * s[2]
        q = px * n[0] + py * n[1] + pz * n[2]
        half = w / 2 * np.clip(0.55 + 1.3 * u, 0, 1) * np.sqrt(np.clip(1 - ((u - 0.72) / 0.28).clip(0, 1) ** 2, 0, 1))
        return (u >= 0) & (u <= 1) & (abs(v) <= half) & (abs(q) <= t / 2)

    # ---------------------------------------------------------------- editing
    def put(self, key, mask, only=None):
        if only is not None:
            mask = mask & self.has(*only)
        self.a[mask] = self.id(key)

    def heat(self, mask, v, steps=7):
        """how hot these Glow cells are, 0..1 (a big glowing face in one flat colour looks cut out of paper); on cells of a Tint
        key: how light, for folds in cloth"""
        q = np.round(np.clip(np.broadcast_to(v, self.n), 0, 1) * steps) * 7 / steps
        self.h[mask] = np.round(q[mask]).astype(np.uint8)
        self.folds |= {int(i) for i in np.unique(self.a[mask]) if i and self.keys[i].startswith("Tint")}

    def cut(self, mask):
        self.a[mask] = 0

    def has(self, *keys):
        m = np.zeros(self.n, bool)
        for k in keys:
            if k in self.keys:
                m |= self.a == self.keys.index(k)
        return m

    @property
    def solid(self):
        return self.a > 0

    def surface(self, sides=False):
        """solid cells with an open side (sides = only the four walls)"""
        p = np.pad(self.a > 0, 1)
        m = np.zeros(self.n, bool)
        for ax in range(3):
            if sides and ax == 1:
                continue
            for sg in (1, -1):
                m |= ~np.roll(p, sg, ax)[1:-1, 1:-1, 1:-1]
        return m & self.solid

    def top(self):
        """solid cells with nothing above them"""
        p = np.pad(self.a > 0, 1)
        return self.solid & ~np.roll(p, -1, 1)[1:-1, 1:-1, 1:-1]

    def mirror(self):
        """copy x > 0 onto x < 0 (the grid must be symmetric about x = 0)"""
        assert self.i0[0] * 2 == -self.n[0], "mirror needs a grid symmetric about x = 0"
        h = self.n[0] // 2
        self.a[:h] = self.a[h:][::-1]

    def patches(self, key, base, scale, cut, seed=0):
        """repaint soft patches of `base` cells with `key`: stone that is not one flat colour"""
        s = self.s * scale
        self.put(key, noise(self.X / s, self.Y / s, self.Z / s, seed) > cut, [base])

    # ---------------------------------------------------------------- meshing
    def quads(self, pal, ao, skip=()):
        """{mesh key: [(four Roblox points, sRGB)]}; skip = the sides nobody ever sees, as (axis, sign)"""
        a = np.pad(self.a, 1).astype(np.int32)
        solid = a > 0
        glow = np.isin(a, [i for i, k in enumerate(self.keys) if k and (k.startswith("Glow") or i in self.folds)])
        heat = np.pad(self.h, 1).astype(np.int32)
        ramps = {i: pal[k] if k in pal else neutral() for i, k in enumerate(self.keys) if k and (k in pal or k.startswith("Tint"))}
        out = {}
        for ax in range(3):
            u_ax, v_ax = [d for d in range(3) if d != ax]
            for sg in (1, -1):
                if (ax, sg) in skip:
                    continue
                nb = np.roll(solid, -sg, ax)  # is the cell in front of this face filled
                exp = solid & ~nb
                occ = np.zeros(a.shape, np.int32)
                if ao:
                    for d in (u_ax, v_ax):
                        for e in (1, -1):
                            occ += np.roll(nb, e, d)
                code = np.where(exp, a * 8 + np.where(glow, heat, np.minimum(occ, 2) * (1 if ao else 0)), 0)
                code = np.moveaxis(code[1:-1, 1:-1, 1:-1], ax, 0)
                under = np.moveaxis((solid & nb)[1:-1, 1:-1, 1:-1], ax, 0)
                for layer in np.nonzero(code.any(axis=(1, 2)))[0]:
                    pos = (layer + self.i0[ax] + (1 if sg > 0 else 0)) * self.s
                    for u, v, w, h, c in cover(code[layer], under[layer], self.once):
                        key = self.keys[c // 8]
                        u0, v0 = (u + self.i0[u_ax]) * self.s, (v + self.i0[v_ax]) * self.s
                        co = []
                        for du, dv in ((0, 0), (w, 0), (w, h), (0, h)):
                            p = [0.0, 0.0, 0.0]
                            p[ax], p[u_ax], p[v_ax] = pos, u0 + du * self.s, v0 + dv * self.s
                            co.append(tuple(p))
                        # outward winding: (u, v, axis) is right-handed for axis x and z, left-handed for y
                        if (sg > 0) == (ax == 1):
                            co.reverse()
                        if key.startswith("Glow"):
                            v = 255 * (0.2 + 0.8 * (c % 8) / 7)
                            out.setdefault(key, []).append((co, (v, v, v)))
                            continue
                        dark, lo, base, hi = ramps[c // 8]
                        col = hi if ax == 1 and sg > 0 else dark if ax == 1 else base if ax == 2 else S.mix(base, lo, 0.45)
                        k = 0.5 + 0.5 * (c % 8) / 7 if c // 8 in self.folds else 1 - 0.07 * (c % 8)
                        out.setdefault(key if key.startswith("Tint") else "", []).append((co, tuple(k * t for t in col)))
        return out


def neutral(v=1.0):
    """a near-white ramp for a part the game colours"""
    return [tuple(v * t for t in c) for c in ((168, 168, 178), (198, 198, 206), (228, 228, 232), (250, 250, 250))]


def _enc(c):
    """the pre-encoding every other model here uses (Roblox reads COLOR_0 as sRGB, artlib writes it linear)"""
    return tuple(int(round(255 * (max(0, min(255, v)) / 255) ** (1 / 2.2))) for v in c)


def stud_uv(co, wall, floor):
    """where the corners of a flat, axis-aligned face lie on the stud picture (two bumps wide): upright on the walls, so the light
    on every bump comes from above"""
    a, b, c = (np.array(p) for p in co[:3])
    n = np.cross(b - a, c - a)
    k = int(np.argmax(abs(n)))
    if k == 1:
        return [(x / floor / 2, -z / floor / 2) for x, _, z in co]
    s = 1 if n[k] > 0 else -1
    return [((s * x if k == 2 else -s * z) / wall / 2, y / wall / 2) for x, y, z in co]


class Model:
    """grids sharing one palette and one origin (the model's pivot in the game)"""

    def __init__(self, name, pal, ao=True, cap=20000, stud=0, studs=("",), skip=()):
        """stud: how many studs apart the bumps of the stud picture stand on the walls and on the floors, (4, 2), of the meshes
        named in studs ("" = the painted one), which tools/film_sets_swap.py gives that picture; 0 = none. skip: see Grid.quads"""
        self.name, self.ao, self.cap, self.stud, self.studs = name, ao, cap, stud, studs if stud else ()
        self.pal = {k: (c if isinstance(c, list) else S.ramp(c)) for k, c in pal.items()}
        self.grids = []
        self.skip = skip
        self.bars = {}  # straight bars that lie across the grid
        self.leave = ()  # keys that get no mesh: another model's meshes stand in their place

    def grid(self, s, lo, hi):
        g = Grid(s, lo, hi)
        self.grids.append(g)
        return g

    def bar(self, key, a, b, w):
        """a straight square bar w studs thick from a to b: blocks along a slant would be a stair"""
        a, b = np.array(a, float), np.array(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        u = np.cross(d, (0, 1, 0) if abs(d[1]) < 0.9 else (1, 0, 0))
        u *= w / 2 / np.linalg.norm(u)
        v = np.cross(d, u)
        ring = [u + v, v - u, -u - v, u - v]
        dark, lo, base, hi = self.pal.get(key) or neutral()
        for i in range(4):
            p, q = ring[i], ring[(i + 1) % 4]
            n = p + q
            col = hi if n[1] > w * 0.3 else dark if n[1] < -w * 0.3 else base
            self.bars.setdefault(key if key.startswith("Tint") else "", []).append(([tuple(c) for c in (a + p, a + q, b + q, b + p)], tuple(col)))

    def build(self):
        """one Blender object per mesh, standing at the model's origin; returns (objects, info)"""
        sets = {k: list(v) for k, v in self.bars.items()}
        for g in self.grids:
            for key, fs in g.quads(self.pal, self.ao, self.skip).items():
                sets.setdefault(key, []).extend(fs)
        obs, info = [], {"parts": {}}
        for key, fs in sorted(sets.items()):
            if key in self.leave:
                continue
            bm, vm, cols = bmesh.new(), {}, []
            uv = bm.loops.layers.uv.new("UVMap") if key in self.studs else None
            for co, col in fs:
                vs = []
                for x, y, z in co:
                    p = (round(-x, 4), round(z, 4), round(y, 4))  # Roblox -> Blender
                    if p not in vm:
                        vm[p] = bm.verts.new(p)
                    vs.append(vm[p])
                try:
                    f = bm.faces.new(vs)
                except ValueError:
                    continue  # the same face from two grids that touch
                if uv:
                    for loop, at in zip(f.loops, stud_uv(co, *self.stud)):
                        loop[uv].uv = at
                cols.append(_enc(col))
            ob = A._obj(bm, (255, 255, 255), smooth=False, face_colors=cols)
            A.PARTS.clear()
            ob.name = ob.data.name = self.name + (("_" + key) if key else "")
            ob.data.materials.append(material("Glow" if key.startswith("Glow") else "Col"))
            ps = np.array([v.co for v in ob.data.vertices])
            mn, mx = ps.min(0), ps.max(0)
            c = (mn + mx) / 2
            info["parts"][ob.name] = {"tris": A.tris_of(ob), "centre": [round(float(-c[0]), 4), round(float(c[2]), 4), round(float(c[1]), 4)],
                                      "size": [round(float(v), 3) for v in ((mx - mn)[0], (mx - mn)[2], (mx - mn)[1])], "glow": key.startswith("Glow")}
            if uv:
                info["parts"][ob.name]["stud"] = "painted" if key == "" else "tinted"
            obs.append(ob)
        info["tris"] = sum(p["tris"] for p in info["parts"].values())
        for n, p in info["parts"].items():
            assert p["tris"] <= self.cap, f"{n}: {p['tris']} triangles"
        return obs, info


_mats = {}


def material(kind):
    m = _mats.get(kind)
    try:
        if m and m.name:
            return m
    except ReferenceError:
        pass
    m = bpy.data.materials.new(kind)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    gm = nt.nodes.new("ShaderNodeGamma")  # undo _enc, so a render shows the colours the game shows
    gm.inputs[1].default_value = 2.2
    nt.links.new(vc.outputs["Color"], gm.inputs[0])
    if kind == "Glow":
        mix = nt.nodes.new("ShaderNodeMixRGB")
        mix.blend_type = "MULTIPLY"
        mix.inputs[0].default_value = 1
        mix.inputs[2].default_value = (1, 0.42, 0.06, 1)
        nt.links.new(gm.outputs[0], mix.inputs[1])
        nt.links.new(mix.outputs[0], bsdf.inputs["Base Color"])
        nt.links.new(mix.outputs[0], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 2.2
    else:
        nt.links.new(gm.outputs[0], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.55
    _mats[kind] = m
    return m


def export(name, obs, infos):
    """every model of a pack in one GLB plus its JSON (part centres from each model's own origin)"""
    os.makedirs(OUT, exist_ok=True)
    glb = os.path.join(OUT, name + ".glb")
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_yup=True, export_apply=True,
                              export_normals=True, export_texcoords=any("stud" in p for i in infos.values() for p in i["parts"].values()), export_materials="EXPORT", export_vertex_color="ACTIVE")
    with open(os.path.join(OUT, name + ".json"), "w", encoding="utf-8") as f:
        json.dump({"pack": name, "models": infos}, f, indent=1)
    print("PACK", name, os.path.getsize(glb) // 1024, "KB", {k: v["tris"] for k, v in infos.items()})


# ---------------------------------------------------------------- renders

def rb(p):
    """a Roblox point in Blender axes"""
    return Vector((-p[0], p[2], p[1]))


def stage(sky=(0.45, 0.68, 0.98), sun=(50, -30), power=3.2):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = 16
    sc.view_settings.view_transform = "Standard"
    w = sc.world or bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*sky, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.75
    ld = bpy.data.lights.new("sun", "SUN")
    ld.energy = power
    lo = bpy.data.objects.new("sun", ld)
    lo.rotation_euler = (math.radians(sun[0]), 0, math.radians(sun[1]))
    sc.collection.objects.link(lo)


def shoot(path, eye, look, mm=35, size=(960, 540)):
    """a picture from Roblox point eye to look, lens in full-frame mm by height as Film.luau counts it"""
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = size
    cd = bpy.data.cameras.new("cam")
    cd.sensor_fit, cd.sensor_height, cd.lens, cd.clip_end = "VERTICAL", 24, mm, 20000
    cam = bpy.data.objects.new("cam", cd)
    sc.collection.objects.link(cam)
    cam.location = rb(eye)
    cam.rotation_euler = (rb(look) - rb(eye)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    os.makedirs(os.path.dirname(path), exist_ok=True)
    sc.render.filepath = path
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 88
    bpy.ops.render.render(write_still=True)
