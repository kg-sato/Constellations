"""cutkit: shared pieces of the after-fall cutscene art (plan 2026-12-19, Aeolus' wind jars): aeolus.py, wind_jar.py,
crash_site.py. Headless Blender 4.3 only; the models are studlib Pets sculpted with sculpt.py, so they export the pet
contract (GLB nodes + JSON parts: name, parent, kind, motion, pivot_roblox, bbox_center_roblox) that
tools/cutscene_swap.py installs as ReplicatedStorage.Assets.Cutscene.<Name>.

Differences from a pet:
  - Rig(name, k, ...) builds at a fixed scale, k studs per design unit (a pet is scaled to a target height instead).
  - rig.rbx(point) gives a design point in Roblox model space (origin = bottom centre, as the swap script places it).
  - annotate(name, **fields) adds model data to the JSON (poses, anchors, a dressing table).
  - No stud UVs (no shape is added with stud=True): the swap script sets no TextureID, so Part.Color tints any part.

Poses (aeolus.py): {pose: {"joints": {part: [rx, ry, rz] or [rx, ry, rz, dx, dy, dz]}, ...}}. Degrees about the part's
Joint in Roblox model axes (CFrame.Angles(rx, ry, rz)), studs of offset at scale 1. Parent first:
  T[part] = T[parent] * CFrame.new(J) * CFrame.new(d) * CFrame.Angles(rx, ry, rz) * CFrame.new(-J)
  part.CFrame = pivot * T[part] * rest[part]        (rest = the part's CFrame in pivot space; J = its Joint there)
pose_world() below is the same sum in Blender axes, so the renders show exactly what the game will do.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import studlib as S  # noqa: E402
from sculpt import rich_ramp  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "models", "Cutscene")
QA = os.path.join(ROOT, "qa", "cutscene_art")
BLENDER = r"C:\Users\kgsat\Documents\Scheduler\build\tools\blender-4.3.2-windows-x64\blender.exe"
# Blender (x, y, z) -> Roblox (-x, z, y): C maps a Blender vector to Roblox, C.T back
C = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))


def neutral(v=1.0):
    """a near-white ramp [dark, lo, base, hi] for a part the game tints through Part.Color (vertex colour x Color)"""
    return [S.clampc((150 * v, 152 * v, 162 * v)), S.clampc((196 * v, 198 * v, 206 * v)),
            S.clampc((228 * v, 228 * v, 232 * v)), S.clampc((250 * v, 250 * v, 250 * v), hi=252)]


class Rig(S.Pet):
    """a studlib Pet built at k studs per design unit; pal values: an RGB tuple (rich_ramp) or a 4-tone list"""

    def __init__(self, name, k, pitch, pal):
        pal = {key: (v if isinstance(v, list) else rich_ramp(v)) for key, v in pal.items()}
        super().__init__(name, "Cutscene", 1.0, pal)
        self.k = k
        self.pitch0 = self.pitch = pitch
        self.stud = 4
        self.eye_grow = 1.0
        self.keep_covered = True        # sculpt.emit_all: keep faces under moving parts (a turned head uncovers them)
        self.off = Vector()

    def _bounds(self):
        vs = [v for n in self.order for v in self.parts[n].verts if self.parts[n].faces and self.parts[n].kind != "lid"]
        mn = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
        mx = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
        return mn, mx

    def finish(self, out_dir=OUT):
        mn, mx = self._bounds()                       # the same box studlib.Pet.finish scales and centres
        self.target = self.k * max(mx.z - mn.z, mx.y - mn.y)
        self.off = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
        return super().finish(out_dir)

    def rbx(self, p):
        """design point -> Roblox model space (the swap script's Root sits at the bottom centre)"""
        return S.to_rbx((Vector(p) - self.off) * self.k)


def annotate(name, **fields):
    path = os.path.join(OUT, name + ".json")
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    data.update(fields)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    return data


def report(data):
    print("MODEL %s: %d tris, h %.2f len %.2f w %.2f studs, %d parts" % (
        data["id"], data["tris"], data["height"], data["length"], data["width"], len(data["parts"])))
    for e in data["parts"]:
        print("   %-12s %-6s parent %-10s motion %-8s tris %5d  size %s" % (
            e["name"], e["kind"], e["parent"], e["motion"], e["tris"], e["bbox_size_roblox"]))
        if e["tris"] > 20000:
            print("   OVER THE ROBLOX MESH LIMIT (20,000):", e["name"])


# ------------------------------------------------------------------------------------------------ poses (Blender side)

def rot_b(rx, ry, rz):
    """CFrame.Angles(rx, ry, rz) (degrees, Roblox axes) as a Blender 4x4 matrix"""
    r = (Matrix.Rotation(math.radians(rx), 3, "X") @ Matrix.Rotation(math.radians(ry), 3, "Y")
         @ Matrix.Rotation(math.radians(rz), 3, "Z"))
    return (C.transposed() @ r @ C).to_4x4()


def pose_world(obs, data, joints, puff=None):
    """pose imported objects (origins on their joints, rest rotation identity, all under one root at identity)"""
    by = {o.name.split(".")[0]: o for o in obs}
    par = {e["name"]: e["parent"] for e in data["parts"]}
    rest = {n: o.matrix_world.copy() for n, o in by.items()}
    T = {}

    def tf(n):
        if n in T:
            return T[n]
        p = par.get(n)
        Tp = tf(p) if p in by else Matrix.Identity(4)
        J = rest[n].to_translation()
        d = joints.get(n)
        if d:
            off = C.transposed() @ Vector(d[3:6]) if len(d) >= 6 else Vector()
            T[n] = Tp @ Matrix.Translation(J + off) @ rot_b(*d[:3]) @ Matrix.Translation(-J)
        else:
            T[n] = Tp
        return T[n]
    for n, o in by.items():
        o.matrix_world = tf(n) @ rest[n]
    if puff:
        for n, k in puff.items():
            if n in by:
                by[n].matrix_world = by[n].matrix_world @ Matrix.Diagonal((k, k, k, 1))


def tint_mat(attr, rgb, name):
    """vertex colour x Part.Color, the way Roblox draws a tinted vertex-coloured MeshPart"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = attr
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MULTIPLY"
    mx.inputs[0].default_value = 1.0
    nt.links.new(vc.outputs["Color"], mx.inputs[6])
    mx.inputs[7].default_value = tuple(c / 255.0 for c in rgb) + (1.0,)
    gm = nt.nodes.new("ShaderNodeGamma")
    gm.inputs[1].default_value = 2.2
    nt.links.new(mx.outputs[2], gm.inputs[0])
    nt.links.new(gm.outputs[0], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.55
    return m


def load(name, hide=(), tints=None, glows=None):
    """import assets/models/Cutscene/<name>.glb; hide = part names left out of the render; tints = {part: rgb};
    glows = {part: rgb} overrides a glow part's colour"""
    root, obs, data = S.import_pet(OUT, name)
    kinds = {e["name"]: e["kind"] for e in data["parts"]}
    for o in obs:
        n = o.name.split(".")[0]
        if n in hide:
            o.hide_render = o.hide_viewport = True
        elif glows and n in glows:
            o.data.materials.clear()
            o.data.materials.append(S.flat_mat(glows[n], 2.2, "glow_" + n))
        elif tints and n in tints and kinds.get(n) != "glow":
            o.data.materials.clear()
            attr = o.data.color_attributes[0].name if len(o.data.color_attributes) else "Col"
            o.data.materials.append(tint_mat(attr, tints[n], "tint_" + n))
    return root, [o for o in obs if not o.hide_render], data


def place(root, loc=(0, 0, 0), yaw=0.0, pitch=0.0):
    root.rotation_mode = "ZXY"
    root.rotation_euler = (math.radians(pitch), 0, math.radians(yaw))
    root.location = loc
    bpy.context.view_layer.update()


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


# ------------------------------------------------------------------------------------------------ z-fight scan

def triangles(obs):
    out = []
    dg = bpy.context.evaluated_depsgraph_get()
    for o in obs:
        if o.type != "MESH" or o.hide_render:
            continue
        me = o.evaluated_get(dg).to_mesh()
        me.calc_loop_triangles()
        M = o.matrix_world
        for t in me.loop_triangles:
            out.append((o.name.split(".")[0], [M @ me.vertices[i].co for i in t.vertices]))
        o.evaluated_get(dg).to_mesh_clear()
    return out


def _area(poly):
    return sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
               for i in range(len(poly))) / 2 if len(poly) > 2 else 0.0


def _clip(subj, clip):
    out = subj
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp, out = out, []
        if not inp:
            break
        for j in range(len(inp)):
            p, q = inp[j], inp[(j + 1) % len(inp)]
            sp = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
            sq = (b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])
            if sp >= 0:
                out.append(p)
            if (sp >= 0) != (sq >= 0):
                t = sp / (sp - sq)
                out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


def zfight(tris, tol=1e-3):
    """triangle pairs that lie in one plane and overlap. same = both face the same way (they z-fight in Roblox);
    opp = back to back (one is always culled, harmless). Returns (same, opp) lists of (part a, part b, area, centre)."""
    groups = {}
    for name, t in tris:
        n = (t[1] - t[0]).cross(t[2] - t[0])
        if n.length < 1e-9:
            continue
        n.normalize()
        k = max(range(3), key=lambda a: abs(n[a]))
        s = 1 if n[k] > 0 else -1
        nc = n * s
        key = (round(nc.x, 3), round(nc.y, 3), round(nc.z, 3), round(nc.dot(t[0]), 2))
        groups.setdefault(key, []).append((name, t, nc, s))
    same, opp = [], []
    for items in groups.values():
        if len(items) < 2:
            continue
        nc = items[0][2]
        e1 = (Vector((1, 0, 0)) if abs(nc.x) < 0.9 else Vector((0, 1, 0))).cross(nc).normalized()
        e2 = nc.cross(e1)
        polys = []
        for name, t, _, s in items:
            q = [(p.dot(e1), p.dot(e2)) for p in t]
            if _area(q) < 0:
                q.reverse()
            polys.append((name, q, s, (min(a for a, _ in q), max(a for a, _ in q), min(b for _, b in q),
                                       max(b for _, b in q)), t))
        polys.sort(key=lambda p: p[3][0])
        for i in range(len(polys)):
            bi = polys[i][3]
            for j in range(i + 1, len(polys)):
                bj = polys[j][3]
                if bj[0] >= bi[1] - tol:
                    break
                if bi[3] <= bj[2] + tol or bj[3] <= bi[2] + tol:
                    continue
                a = _area(_clip(polys[i][1], polys[j][1]))
                if a > tol:
                    c = [round(v, 2) for v in sum(polys[i][4], Vector()) / 3]
                    (same if polys[i][2] == polys[j][2] else opp).append((polys[i][0], polys[j][0], round(a, 3), c))
    return same, opp


def scan(label, obs):
    same, opp = zfight(triangles(obs))
    pairs = {}
    for a, b, ar, c in same:
        pairs.setdefault(tuple(sorted((a, b))), []).append((ar, c))
    print("ZFIGHT %s: %s (%d same-facing overlaps, %d back-to-back)" % (
        label, "PASS" if not same else "FAIL", len(same), len(opp)))
    for k, v in sorted(pairs.items(), key=lambda kv: -len(kv[1]))[:12]:
        print("   %s x %s: %d pairs, e.g. area %.3f at %s" % (k[0], k[1], len(v), v[0][0], v[0][1]))
    return not same
