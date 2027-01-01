"""relight (owner, 2026-12-23: "I really liked that look of the clouds, for other parts pf the game, even if its not clouds, is there a
way to implement a similar look?"): what makes the clouds between two places look good is a render's soft light on every block. This
puts it into the colours of the world's own models, where it costs the game nothing: gaps, corners and the undersides of ledges
go darker and a little violet, every big face runs from light to shade instead of being one flat colour.
    blender -b --factory-startup -t 4 -P tools/art/relight.py -- <model.glb ...> [out=<folder>] [grow=2.5] [least=1800] [apart=1] [keep=<part,part>] [look=<png>]
Rewrites each .glb in place (or into out): same parts, names, places and sizes, up to `grow` times the triangles, since light needs
corners to lie on. Parts called ...Glow and ..._Glow... shine by themselves and stay as they are; apart = the parts are models of their own, which
do not shade each other (a film's set pieces in one file); keep = parts that have their light already (a figure out of a film). A model that has been through here is marked and
left alone; the scripts that make the models start again from flat colours, so run it after them. look = before beside after."""
import json
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import blockkit as K  # noqa: E402
import unflicker  # noqa: E402

SEAM = np.array((.46, .48, .7))         # what is left of the light at the bottom of a gap
RAYS = 48
KIND = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
WIDE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def read(path):
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20:20 + n]), bytearray(b[28 + n:])


def get(j, blob, i):
    a = j["accessors"][i]
    w = j["bufferViews"][a["bufferView"]]
    t, k = np.dtype(KIND[a["componentType"]]), WIDE[a["type"]]
    assert w.get("byteStride", t.itemsize * k) == t.itemsize * k and "sparse" not in a
    x = np.frombuffer(blob, t, a["count"] * k, w.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k).astype(float)
    return x / np.iinfo(t).max if a.get("normalized") else x


def put(j, blob, x, kind, form, target):
    x = np.asarray(x, KIND[kind])
    while len(blob) % 4:
        blob.append(0)
    j["bufferViews"].append({"buffer": 0, "byteOffset": len(blob), "byteLength": x.nbytes, "target": target})
    blob += x.tobytes()
    a = {"bufferView": len(j["bufferViews"]) - 1, "componentType": kind, "count": len(x), "type": form}
    if form == "VEC3":
        a["min"], a["max"] = x.min(0).tolist(), x.max(0).tolist()
    j["accessors"].append(a)
    return len(j["accessors"]) - 1


def write(path, j, blob):
    j["asset"].setdefault("extras", {})["light"] = 1
    text = json.dumps(j, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    blob += b"\0" * (-len(blob) % 4)
    with open(path, "wb") as w:
        w.write(b"glTF" + struct.pack("<II", 2, 28 + len(text) + len(blob)) + struct.pack("<I", len(text)) + b"JSON" + text + struct.pack("<I", len(blob)) + b"BIN\0" + blob)


def pack(j, blob):
    """the numbers no part uses any more go -> the new blob"""
    keep = sorted({i for m in j["meshes"] for q in m["primitives"] for i in (*q["attributes"].values(), q["indices"])})
    new, views, turn = bytearray(), [], {}
    for i in keep:
        a = j["accessors"][i]
        w = j["bufferViews"][a["bufferView"]]
        long, at = np.dtype(KIND[a["componentType"]]).itemsize * WIDE[a["type"]] * a["count"], w.get("byteOffset", 0) + a.pop("byteOffset", 0)
        while len(new) % 4:
            new.append(0)
        views.append({"buffer": 0, "byteOffset": len(new), "byteLength": long, **({"target": w["target"]} if "target" in w else {})})
        new += blob[at:at + long]
        a["bufferView"], turn[i] = len(views) - 1, len(turn)
    for m in j["meshes"]:
        for q in m["primitives"]:
            q["attributes"], q["indices"] = {k: turn[i] for k, i in q["attributes"].items()}, turn[q["indices"]]
    j["accessors"], j["bufferViews"], j["buffers"] = [j["accessors"][i] for i in keep], views, [{"byteLength": len(new)}]
    return new


def mark(path):
    """for a model whose own script has baked its light"""
    write(path, *read(path))
    unflicker.mend(path)


def light(meshes, reach):
    """[(corners, triangles, colours, normals)] of one model -> how much light each corner gets, 0 to 1 and tinted"""
    whole = K.join(*[m[:4] for m in meshes])
    tree = BVHTree.FromPolygons([tuple(p) for p in whole[0]], [list(map(int, t)) for t in whole[1]])
    i = np.arange(RAYS) + .5
    r, a = np.sqrt(i / RAYS), i * 2.399963
    dome = np.c_[r * np.cos(a), r * np.sin(a), np.sqrt(1 - i / RAYS)]
    out = []
    for v, _, _, n in meshes:
        open_ = np.zeros(len(v))
        for k in range(len(v)):
            z = n[k]
            x = np.cross(z, (0, 0, 1) if abs(z[2]) < .9 else (1, 0, 0))
            x /= np.linalg.norm(x)
            at = Vector(v[k] + z * reach * .004)
            for d in dome @ np.array([x, np.cross(z, x), z]):
                h = tree.ray_cast(at, Vector(d), reach)
                open_[k] += 1 if h[0] is None else h[3] / reach
        out.append(SEAM + (1 - SEAM) * (open_ / RAYS)[:, None] ** 1.2)
    return out


def relight(path, out, grow, least=1800, apart=False, keep=()):
    j, blob = read(path)
    if j["asset"].get("extras", {}).get("light"):
        return print("lit already", os.path.basename(path))
    prims = [(m["name"], q) for m in j["meshes"] for q in m["primitives"] if "COLOR_0" in q["attributes"]]
    place = {}
    for d in j["nodes"]:
        if "mesh" in d:
            assert not {"rotation", "matrix", "scale"} & set(d), d
            place[j["meshes"][d["mesh"]]["name"]] = np.array(d.get("translation", (0, 0, 0)))
    parts = []
    for name, q in prims:
        if name.endswith("Glow") or "_Glow" in name or name in keep:
            continue
        at = q["attributes"]
        v, n, c, f = (get(j, blob, i) for i in (at["POSITION"], at["NORMAL"], at["COLOR_0"], q["indices"]))
        uv = [get(j, blob, at["TEXCOORD_0"])] if "TEXCOORD_0" in at else []
        v = v + place[name]
        parts.append([q, np.c_[v[:, 0], -v[:, 2], v[:, 1]], f.astype(int).reshape(-1, 3), np.hstack([c[:, :3], *uv]), np.c_[n[:, 0], -n[:, 2], n[:, 1]], name])
    had = now = 0
    for group in [[p] for p in parts] if apart else [parts]:
        size, old = np.ptp(np.vstack([p[1] for p in group]), axis=0).max(), sum(len(p[2]) for p in group)
        most = size / 40
        while True:
            fine = [K.split(p[1:5], most) for p in group]
            if sum(len(m[1]) for m in fine) <= max(old * grow, 0 if apart else least) and max(len(m[1]) for m in fine) < 19900:
                break
            most *= 1.12
        for (q, _, _, _, _, name), (v, f, c, n), how in zip(group, fine, light(fine, min(size * .16, 36))):
            v = np.c_[v[:, 0], v[:, 2], -v[:, 1]] - place[name]
            at = q["attributes"]
            at["POSITION"], at["NORMAL"] = put(j, blob, v, 5126, "VEC3", 34962), put(j, blob, np.c_[n[:, 0], n[:, 2], -n[:, 1]], 5126, "VEC3", 34962)
            at["COLOR_0"] = put(j, blob, np.clip(c[:, :3] * how, 0, 1), 5126, "VEC3", 34962)
            if c.shape[1] > 3:
                at["TEXCOORD_0"] = put(j, blob, c[:, 3:], 5126, "VEC2", 34962)
            q["indices"] = put(j, blob, f.reshape(-1, 1), 5125, "SCALAR", 34963)
        had, now = had + old, now + sum(len(m[1]) for m in fine)
    write(out, j, pack(j, blob))
    unflicker.mend(out)
    print(f"lit {os.path.basename(path)[:-4]}: {had} -> {now} triangles, edges up to {most:.1f} of {size:.0f}")


def look(pairs, png):
    """before beside after, in a plain daylight"""
    import bpy
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    z = 0
    for before, after in pairs:
        for i, path in enumerate((before, after)):
            was = set(bpy.data.objects)
            bpy.ops.import_scene.gltf(filepath=path)
            mine = [o for o in bpy.data.objects if o not in was]
            bpy.context.view_layer.update()
            box = np.array([o.matrix_world @ Vector(c) for o in mine if o.type == "MESH" for c in o.bound_box])
            k = 100 / np.ptp(box, axis=0).max()
            hold = bpy.data.objects.new("hold", None)
            bpy.context.scene.collection.objects.link(hold)
            for o in mine:
                if o.parent is None:
                    o.parent = hold
            hold.rotation_euler, hold.scale = (0, 0, np.radians(28)), (k,) * 3
            hold.location = (i * 130, 0, -z - np.ptp(box, axis=0)[2] * k / 2)
        z += np.ptp(box, axis=0)[2] * k + 34
    for m in bpy.data.materials:
        m.use_nodes = True
        t = m.node_tree
        p, c = t.nodes.get("Principled BSDF"), t.nodes.new("ShaderNodeVertexColor")
        if p:
            t.links.new(c.outputs[0], p.inputs["Base Color"])
            p.inputs["Roughness"].default_value = 1
    s = bpy.context.scene
    w = s.world = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.62, .72, .95, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = .75
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.rotation_euler = 2.6, (np.radians(42), 0, np.radians(-35))
    s.collection.objects.link(sun)
    s.render.engine, s.view_settings.view_transform = "BLENDER_EEVEE_NEXT", "Standard"
    K.ortho((65, 0, -z / 2 + 17), 270, 1700, int(1700 / 270 * (z + 20)), elev=14)
    s.camera.data.ortho_scale = max(270, z + 20)
    s.render.filepath = os.path.abspath(png)
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    opt = dict(a.split("=", 1) for a in args if "=" in a)
    pairs = []
    for p in (a for a in args if "=" not in a):
        to = os.path.join(opt["out"], os.path.basename(p)) if "out" in opt else p
        relight(p, to, float(opt.get("grow", 2.5)), int(opt.get("least", 1800)), "apart" in opt, opt.get("keep", "").split(","))
        pairs.append((p, to))
    if "look" in opt:
        look(pairs, opt["look"])
