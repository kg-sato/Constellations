"""blockkit (owner, 2026-12-22: the clouds and the villain "looks poor at certain angles, make sure its filled and not
overlapped", "it looks too round and not blocky"): solids built of chunky blocks with soft edges.

A shape is a heap of boxes, turned and tapered as you like. The heap is fused into ONE closed skin: nothing inside, nothing
sticking through, no open side, so it looks right from every angle. The normals of the flat sides run round the bevels, so an
edge looks rounded for two triangles; each block fades from its head to its foot, which keeps blocks of one colour apart.

    h = Heap(tone=lambda c, z0, z1: (foot_rgb, head_rgb))            # Blender studs: front -Y, up +Z
    h.add((0, 0, 3), (8, 6, 6), rot=(0, 0, 12), tone=(foot, head))   # taper=(x, y): the head's size against the foot's
    h.cut((0, -3, 3), (4, 2, 2), tone=(foot, head))                  # a hollow; its walls take this tone
    v, f, col, nor = h.mesh()                                        # for export()
Runs inside Blender (its exact boolean does the fusing)."""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Euler, Vector  # noqa: E402

import studlib as S  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets", "models", "Cutscene")


def _box(size, bevel, taper):
    """verts, their normals, faces of a box with chamfered edges round 0; every vert lies on one of the six sides"""
    h = [s / 2 for s in size]
    if bevel <= 0:                      # a hard box for what glows by itself: 12 triangles, no shading to look after
        v = np.array([(x * h[0] * (taper[0] if z > 0 else 1), y * h[1] * (taper[1] if z > 0 else 1), z * h[2]) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)])
        return v, v / np.linalg.norm(v, axis=1)[:, None], [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]
    e = min(bevel, *[x * .8 for x in h])
    if taper != (1, 1):
        e = min(e, .8 * h[0] * taper[0] or e, .8 * h[1] * taper[1] or e)
    v, side, ix = [], [], {}
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                for a in range(3):
                    p = [h[i] - (0 if i == a else e) for i in range(3)]
                    ix[(sx, sy, sz, a)] = len(v)
                    u = (sz * p[2] / h[2] + 1) / 2
                    v.append((sx * p[0] * (1 + (taper[0] - 1) * u), sy * p[1] * (1 + (taper[1] - 1) * u), sz * p[2]))
                    side.append((a, (sx, sy, sz)[a]))
    f = []
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        for s in (1, -1):
            q = []
            for t, u in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                k = [0, 0, 0]
                k[a], k[b], k[c] = s, t, u
                q.append(ix[(*k, a)])
            f.append(q if s > 0 else q[::-1])
        for t in (1, -1):
            for u in (1, -1):
                k = [[0, 0, 0], [0, 0, 0]]
                for i, s in enumerate((-1, 1)):
                    k[i][a], k[i][b], k[i][c] = s, t, u
                q = [ix[(*k[0], b)], ix[(*k[1], b)], ix[(*k[1], c)], ix[(*k[0], c)]]
                f.append(q if t * u < 0 else q[::-1])
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                q = [ix[(sx, sy, sz, a)] for a in range(3)]
                f.append(q if sx * sy * sz > 0 else q[::-1])
    v = np.array(v)
    flat = {}
    for q in f:
        if len(q) == 4 and len({side[i] for i in q}) == 1:
            n = np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]])
            flat[side[q[0]]] = n / max(np.linalg.norm(n), 1e-9)
    return v, np.array([flat[s] for s in side]), f


def _blend(p, q, val):
    """val, given at the corners q of a flat convex polygon, at the point p in it"""
    best, out = -1e9, val[0]
    for k in range(1, len(q) - 1):
        a, b, c = q[0], q[k], q[k + 1]
        u, w, r = b - a, c - a, p - a
        uu, uw, ww, ru, rw = u @ u, u @ w, w @ w, r @ u, r @ w
        d = uu * ww - uw * uw
        if abs(d) < 1e-12:
            continue
        s, t = (ww * ru - uw * rw) / d, (uu * rw - uw * ru) / d
        m = min(s, t, 1 - s - t)
        if m > best:
            best, out = m, val[0] * (1 - s - t) + val[k] * s + val[k + 1] * t
    return out


class Heap:
    def __init__(self, tone=None, bevel=.1):
        self.tone, self.bevel, self.blocks, self.cuts = tone, bevel, [], []

    def add(self, c, size, rot=(0, 0, 0), tone=None, bevel=None, taper=(1, 1), into=None):
        """bevel in studs (default: the heap's share of the block's shortest side)"""
        b = self.bevel * min(size) if bevel is None else bevel
        (self.blocks if into is None else into).append((Vector(c), tuple(size), Euler([math.radians(r) for r in rot]).to_matrix(), b, tone, taper))
        return self

    def cut(self, c, size, rot=(0, 0, 0), tone=None, bevel=None, taper=(1, 1)):
        return self.add(c, size, rot, tone, bevel, taper, self.cuts)

    def _body(self, blocks, info, name):
        V, F, M = [], [], []
        for c, size, R, bev, tone, taper in blocks:
            v, n, f = _box(size, bev, taper)
            w = np.array([R @ Vector(p) + c for p in v])
            m = np.array([R @ Vector(p) for p in n])
            z0, z1 = w[:, 2].min(), w[:, 2].max()
            tone = tone or self.tone
            lo, hi = [np.array(t, float) for t in (tone(c, z0, z1) if callable(tone) else tone)]
            b = len(info)
            for q in f:
                M.append(len(info))
                info.append((b, w[q], m[q], z0, z1, lo, hi, blocks is self.cuts))
            F += [[k + len(V) for k in q] for q in f]
            V += [tuple(p) for p in w]
        me = bpy.data.meshes.new(name)
        me.from_pydata(V, [], F)
        me.polygons.foreach_set("material_index", [0] * len(F))
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        return o, M

    def mesh(self, one=True):
        """-> verts, triangles, colours 0..255, normals of the fused skin; one: blocks that touch nothing are left out"""
        info = []
        o, M = self._body(self.blocks, info, "heap")
        if self.cuts:
            p, Mc = self._body(self.cuts, info, "cuts")
        else:                      # the solver wants a second body: a crumb far below, thrown out again
            me = bpy.data.meshes.new("far")
            me.from_pydata([(0, 0, -9e3), (1, 0, -9e3), (0, 1, -9e3), (0, 0, -8999)], [], [(0, 2, 1), (0, 1, 3), (0, 3, 2), (1, 2, 3)])
            p, Mc = bpy.data.objects.new("far", me), [0] * 4
            bpy.context.scene.collection.objects.link(p)
        for q, m in ((o, M), (p, Mc)):     # a side's number travels through the solver as its material
            for _ in info:
                q.data.materials.append(None)
            q.data.polygons.foreach_set("material_index", m)
            q.data.update()
        u = o.modifiers.new("u", "BOOLEAN")
        u.operation, u.solver, u.use_self, u.object, u.material_mode = ("DIFFERENCE" if self.cuts else "UNION"), "EXACT", True, p, "INDEX"
        ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        r = ev.to_mesh()
        r.calc_loop_triangles()
        P = np.array([q.co for q in r.vertices])
        at, W, C, N, T = {}, [], [], [], []
        for t in r.loop_triangles:
            if P[t.vertices[0]][2] < -8e3:
                continue
            b, q, n, z0, z1, lo, hi, inner = info[r.polygons[t.polygon_index].material_index]
            row = []
            for j in t.vertices:
                if (j, b) not in at:
                    at[(j, b)] = len(W)
                    m = _blend(P[j], q, n)
                    m = m / max(np.linalg.norm(m), 1e-9) * (-1 if inner else 1)
                    s = min(max((P[j][2] - z0) / max(z1 - z0, 1e-6), 0), 1)
                    W.append(P[j])
                    N.append(m)
                    C.append(lo * (1 - s) + hi * s)
                row.append(at[(j, b)])
            T.append(row)
        ev.to_mesh_clear()
        for q in (o, p):
            bpy.data.objects.remove(q, do_unlink=True)
        W, T, C, N = np.array(W), np.array(T), np.array(C), np.array(N)
        assert holes(W, T) == 0, "the skin has %d open edges" % holes(W, T)
        if one:
            T = T[biggest(W, T)]
        area = np.linalg.norm(np.cross(W[T[:, 1]] - W[T[:, 0]], W[T[:, 2]] - W[T[:, 0]]), axis=1)
        T = T[area > 1e-9]
        used, T = np.unique(T, return_inverse=True)
        return W[used], T.reshape(-1, 3), C[used], N[used]


def biggest(v, f, eps=1e-4):
    """which triangles belong to the largest connected body"""
    _, inv = np.unique(np.round(np.asarray(v) / eps).astype(np.int64), axis=0, return_inverse=True)
    t = inv.reshape(-1)[np.asarray(f)]
    root = np.arange(t.max() + 1)
    while True:
        m = root[t].min(1)
        new = root.copy()
        np.minimum.at(new, t.ravel(), np.repeat(m, 3))
        new = new[new]
        if (new == root).all():
            break
        root = new
    k = root[t[:, 0]]
    ids, n = np.unique(k, return_counts=True)
    return k == ids[n.argmax()]


def shards(heaps, reach=1.0):
    """heaps that lie into one another made into pieces that fit: what an earlier one fills is cut away from the later ones"""
    out = []
    own = [list(h.blocks) for h in heaps]
    for k, h in enumerate(heaps):
        for o in own[:k]:
            h.cuts += [(c, size, R, bev, tone, taper) for c, size, R, bev, tone, taper in o
                       if any((c - b[0]).length < .5 * reach * (np.linalg.norm(size) + np.linalg.norm(b[1])) for b in h.blocks)]
        out.append(h.mesh())
    return out


def join(*meshes):
    """several skins that do not touch as one mesh"""
    out, n = [[], [], [], []], 0
    for m in meshes:
        for i in range(4):
            out[i].append(np.asarray(m[i]) + (n if i == 1 else 0))
        n += len(m[0])
    return tuple(np.concatenate(p) for p in out)


def holes(v, f, eps=1e-4):
    """edges of the skin that only one triangle has, corners at the same place counted as one: 0 = closed all round"""
    _, inv = np.unique(np.round(np.asarray(v) / eps).astype(np.int64), axis=0, return_inverse=True)
    t = inv.reshape(-1)[np.asarray(f)]
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    a = {}
    for x, y in map(tuple, e[e[:, 0] != e[:, 1]]):
        a[(x, y)] = a.get((x, y), 0) + 1
    return sum(1 for (x, y), k in a.items() if a.get((y, x), 0) != k)


# ------------------------------------------------------------------------------------------------ light that stays in the colours

LAMPS = (((.3, .5, -1), .73), ((-.5, 1, .1), .13)), (.72, .8, 1, .56), (.5, .56, 1, .5)      # lamps and air of the cover's clouds (BOLD in ui_block_clouds.py), and what cloud throws back on cloud: blue seams, not black ones


def split(mesh, most):
    """every edge longer than `most` studs halved until none is, the same way on both of its sides: baked light needs corners to lie on"""
    v, f, c, n = np.asarray(mesh[0], float), np.asarray(mesh[1], int), np.asarray(mesh[2], float), np.asarray(mesh[3], float)
    while True:
        e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1)
        u, inv = np.unique(e, axis=0, return_inverse=True)
        far = np.linalg.norm(v[u[:, 0]] - v[u[:, 1]], axis=1) > most * 1.0001
        if not far.any():
            return v, f, c, n
        mid = np.full(len(u), -1)
        mid[far] = len(v) + np.arange(far.sum())
        a, b = u[far].T
        m = n[a] + n[b]
        v, c = np.vstack([v, (v[a] + v[b]) / 2]), np.vstack([c, (c[a] + c[b]) / 2])
        n = np.vstack([n, m / np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9)])
        q = mid[inv.reshape(3, -1)].T                              # the middles of the sides ab, bc, ca
        cut, out = q >= 0, []
        k = cut.sum(1)
        out.append(f[k == 0])
        t, w = f[k == 3], q[k == 3]
        out += [np.c_[t[:, 0], w[:, 0], w[:, 2]], np.c_[w[:, 0], t[:, 1], w[:, 1]], np.c_[w[:, 2], w[:, 1], t[:, 2]], w]
        for i in range(3):                                         # turned so that the side i comes first
            t, w = f[:, [i, (i + 1) % 3, (i + 2) % 3]], q[:, [i, (i + 1) % 3, (i + 2) % 3]]
            o = (k == 1) & cut[:, i]
            out += [np.c_[t[o, 0], w[o, 0], t[o, 2]], np.c_[w[o, 0], t[o, 1], t[o, 2]]]
            o = (k == 2) & ~cut[:, (i + 2) % 3]
            out += [np.c_[w[o, 0], t[o, 1], w[o, 1]], np.c_[t[o, 0], w[o, 0], w[o, 1]], np.c_[t[o, 0], w[o, 1], t[o, 2]]]
        f = np.concatenate(out)


def lit(meshes, most=8.0, reach=60.0, rays=64, lamps=LAMPS, gain=1.1, others=()):
    """[mesh] that stand together (others = more that only throw shade) -> the same with the light of a render in their colours: lamps
    with soft shadows, and air that gets lost in the seams. most = the longest edge left, reach = how far a block still shades"""
    from mathutils.bvhtree import BVHTree
    whole = join(*[m[:4] for m in (*meshes, *others)])
    tree = BVHTree.FromPolygons([tuple(p) for p in whole[0]], [list(map(int, t)) for t in whole[1]])
    (suns, air, back), out = lamps, []
    i = np.arange(rays) + .5
    r, a = np.sqrt(i / rays), i * 2.399963
    dome = np.c_[r * np.cos(a), r * np.sin(a), np.sqrt(1 - i / rays)]
    soft = []                                                      # each lamp as seven a little apart: its shadows have soft edges
    for way, power in suns:
        w = -np.array(way, float) / np.linalg.norm(way)
        s = np.cross(w, (0, 0, 1) if abs(w[2]) < .9 else (1, 0, 0))
        s /= np.linalg.norm(s)
        t = np.cross(w, s)
        ring = [w] + [w + .22 * (np.cos(b) * s + np.sin(b) * t) for b in np.arange(6) * np.pi / 3]
        soft.append((w, power, [Vector(q / np.linalg.norm(q)) for q in ring]))
    air, back = (np.array(q[:3]) * q[3] for q in (air, back))
    for m in meshes:
        v, f, c, n = split(m, most)
        light = np.zeros((len(v), 3))
        for j in range(len(v)):
            z = n[j]
            x = np.cross(z, (0, 0, 1) if abs(z[2]) < .9 else (1, 0, 0))
            x /= np.linalg.norm(x)
            at = Vector(v[j] + z * .03)
            open_ = 0.0
            for d in dome @ np.array([x, np.cross(z, x), z]):
                h = tree.ray_cast(at, Vector(d), reach)
                open_ += 1 if h[0] is None else h[3] / reach
            light[j] = back + (air - back) * (open_ / rays)
            for w, power, ring in soft:
                k = float(z @ w)
                if k > 0:
                    light[j] += power * k * sum(tree.ray_cast(at, d)[0] is None for d in ring) / len(ring)
        rgb = np.clip(c / 255, 0, 1)
        lin = np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055) ** 2.4) * light * gain
        out.append((v, f, 255 * np.clip(np.where(lin <= .0031308, lin * 12.92, 1.055 * np.maximum(lin, 1e-9) ** (1 / 2.4) - .055), 0, 1), n))
    return out


# ------------------------------------------------------------------------------------------------ the pack, and the cameras of its test pictures

def export(name, parts, smooth=True, **extra):
    """parts = [{name, mesh = (verts, faces, colours[, normals]), parent, kind, motion, pivot, glow, flat}] in Blender studs ->
    <name>.glb + .json as studlib.Pet.finish writes them (each part is its own node with its origin on its joint)"""
    mat = bpy.data.materials.new("vc")
    mat.use_nodes = True
    nt = mat.node_tree
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    nt.links.new(vc.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    obs, info = [], []
    for p in parts:
        v, f, col, *nor = p["mesh"]
        piv = Vector(p.get("pivot") or (0, 0, 0))
        me = bpy.data.meshes.new(p["name"])
        me.from_pydata([tuple(Vector(q) - piv) for q in v], [], [list(map(int, q)) for q in f])
        me.update()
        for poly in me.polygons:
            poly.use_smooth = not p.get("flat")
        ca = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
        me.color_attributes.active_color = ca
        me.color_attributes.render_color_index = 0
        rgb = np.asarray(col, float) / 255.0
        for loop in me.loops:
            ca.data[loop.index].color = tuple(rgb[loop.vertex_index]) + (1.0,)
        me.materials.append(mat)
        if nor:                 # cut out of a bigger mesh: that one's normals, so no seam shows
            me.normals_split_custom_set_from_vertices([tuple(q) for q in nor[0]])
        o = bpy.data.objects.new(p["name"], me)
        o.location = piv
        bpy.context.scene.collection.objects.link(o)
        if p.get("flat"):        # soft edges on wide planes: normals weighted by area, as the loading screen's clouds
            for poly in me.polygons:
                poly.use_smooth = True
            w = o.modifiers.new("w", "WEIGHTED_NORMAL")
            w.weight, w.keep_sharp = 100, False
        obs.append(o)
        v = np.asarray(v, float)
        lo, hi = v.min(0), v.max(0)
        e = {"name": p["name"], "parent": p.get("parent"), "kind": p.get("kind", "part"), "pivot_roblox": S.to_rbx(piv),
             "bbox_center_roblox": S.to_rbx((lo + hi) / 2),
             "bbox_size_roblox": [round(hi[0] - lo[0], 4), round(hi[2] - lo[2], 4), round(hi[1] - lo[1], 4)],
             "tris": len(f), "motion": p.get("motion", "none")}
        if p.get("glow"):
            e["glow_color"] = list(p["glow"])
        assert len(f) <= 20000, (p["name"], len(f))
        info.append(e)
        print("   %-12s %-6s parent %-8s tris %6d  size %s" % (e["name"], e["kind"], e["parent"], e["tris"], e["bbox_size_roblox"]))
    data = {"id": name, "front": "-Z (Roblox LookVector)", "tris": sum(e["tris"] for e in info), "parts": info, **extra}
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + ".glb"), export_format="GLB", use_selection=True, export_yup=True,
                              export_apply=True, export_normals=True, export_texcoords=False, export_materials="EXPORT",
                              export_vertex_color="ACTIVE")
    with open(os.path.join(OUT, name + ".json"), "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1)
    print("MODEL", name, data["tris"], "tris,", len(info), "parts")


def persp(eye, look, lens=50, width=1600, height=900):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = width, height
    cd = bpy.data.cameras.new("pcam")
    cd.lens = lens
    cd.clip_end = 5000
    cam = bpy.data.objects.new("pcam", cd)
    sc.collection.objects.link(cam)
    cam.location = Vector(eye)
    cam.rotation_euler = (Vector(look) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    return cam


def ortho(centre, width_studs, width=1600, height=900, elev=0.0):
    """orthographic camera from the front (looking along +Y), elev degrees down, centred on centre"""
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = width, height
    cd = bpy.data.cameras.new("ocam")
    cd.type = "ORTHO"
    cd.ortho_scale = width_studs
    cd.clip_end = 5000
    cam = bpy.data.objects.new("ocam", cd)
    sc.collection.objects.link(cam)
    e = math.radians(elev)
    cam.location = Vector(centre) + Vector((0, -1000 * math.cos(e), 1000 * math.sin(e)))
    cam.rotation_euler = (math.radians(90) - e, 0, 0)
    sc.camera = cam
    return cam
