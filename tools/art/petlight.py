"""petlight (owner, 2026-12-27: "The look of the pets is hard to see because its all the same color / shade so the 3D look and the
facial structure is hard to view"): gives every form of a pet its own value, painted into the colours of its finished model.
    blender -b --factory-startup -t 2 -P tools/art/petlight.py -- <Id ...> [out=<folder>] [grow=1.6] [k=1.3] [look=<png>]
Creases, eye sockets, the chin's underside go darker with a shifted hue (red to plum, gold to orange, green to teal, white to blue,
never grey); tops and what sticks out (muzzle, brows, paws, crest, wing edges) lighter. Eyes and glowing parts stay as they are.
Each body part comes a second time as Grey_<part>: the same shape in greys that hold the pet's own light and dark parts and the same
forms, for the rare colours (PetVisualController): Part.Color times it is Golden, Ruby ... with a shape, on any pet.
Reads assets/models/SculptPets/<Id>.glb and writes PetsLit/<Id>.glb, so it can run again at any time: same parts, places and sizes."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import blockkit as K  # noqa: E402
import relight as R  # noqa: E402

MODELS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets", "models")
RAYS = 40
GREY = ((0.0, (.44, .32, .47)), (.45, (.86, .79, .84)), (.8, (1, .985, 1)), (1.0, (1, 1, 1)))    # shade, body, light


def hsv(c):
    v, lo = c.max(1), c.min(1)
    d = np.maximum(v - lo, 1e-9)
    r, g, b = c.T
    h = np.where(v == r, (g - b) / d % 6, np.where(v == g, (b - r) / d + 2, (r - g) / d + 4)) / 6
    return np.where(v - lo < 1e-6, 0, h), np.where(v > 0, (v - lo) / np.maximum(v, 1e-9), 0), v


def rgb(h, s, v):
    k = (np.array([5, 3, 1])[None] + (h % 1)[:, None] * 6) % 6
    s, v = np.clip(s, 0, 1)[:, None], np.clip(v, 0, 1)[:, None]
    return v - v * s * np.clip(np.minimum(k, 4 - k), 0, 1)


def toward(h, to, most):
    return h + np.clip((to - h + .5) % 1 - .5, -most, most)


def paint(c, form):
    """colours and how far each point lies in the shade (-1) or in the light (+1)"""
    h, s, v = hsv(c)
    pale = s < .12
    dark = rgb(np.where(pale, .63, toward(h, .72, .07)), np.where(pale, s + .36, s * 1.12 + .06), np.where(pale, v * .70, v * .55))
    light = rgb(toward(h, .15, .03), s * .74, v * 1.05 + .10 + .20 * (1 - v))
    f = np.clip(form + .45 * (1 - v) ** 2, -1, 1)[:, None]     # a dark pet shows its shape by its lights, not by its shades
    return np.where(f < 0, c + (dark - c) * -f, c + (light - c) * f)


def forms(meshes, others, size, k):
    """how each point stands: -1 deep in a crease, 0 open side, up to 1 top of something that sticks out"""
    whole = K.join(*[m[:4] for m in (*meshes, *others)])
    tree = BVHTree.FromPolygons([tuple(p) for p in whole[0]], [list(map(int, t)) for t in whole[1]])
    i = np.arange(RAYS) + .5
    r, a = np.sqrt(i / RAYS), i * 2.399963
    dome = np.c_[r * np.cos(a), r * np.sin(a), np.sqrt(1 - i / RAYS)]
    wide, near, deep = size * .16, size * .045, size * .11
    out = []
    for v, f, _, n in meshes:
        mid, many = np.zeros_like(v), np.zeros(len(v))      # a corner looks out from a little inside its own faces, not from a seam
        for q in range(3):
            np.add.at(mid, f[:, q], v[f].mean(1))
            np.add.at(many, f[:, q], 1)
        way = mid / np.maximum(many, 1)[:, None] - v
        long = np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9)
        eye = v + way / long * np.minimum(long * .3, size * .006)
        res = np.zeros(len(v))
        for j in range(len(v)):
            z = n[j]
            x = np.cross(z, (0, 0, 1) if abs(z[2]) < .9 else (1, 0, 0))
            x /= np.linalg.norm(x)
            turn = np.array([x, np.cross(z, x), z])
            at, back = Vector(eye[j] + z * size * .0008), Vector(eye[j] - z * size * .0008)
            far = close = thick = 0.0
            for d in dome @ turn:
                h = tree.ray_cast(at, Vector(d), wide)[3]
                far += 1 if h is None else h / wide
                close += 1 if h is None or h > near else h / near
                h = tree.ray_cast(back, Vector(-d), deep)[3]
                thick += 1 if h is None else h / deep
            far, close, thick = far / RAYS, close / RAYS, thick / RAYS
            res[j] = .20 * z[2] - .13 * abs(z[0]) - .85 * (1 - far) - .60 * (1 - close) + .62 * (.60 - thick) + .06
        out.append(np.clip(res * k * 1.25, -1, .8))
    return out


def shade(pet, folder, grow, k):
    path = os.path.join(MODELS, "SculptPets", pet + ".glb")
    kinds = {p["name"]: p["kind"] for p in json.load(open(path[:-4] + ".json", encoding="utf-8"))["parts"]}
    j, blob = R.read(path)
    place = {j["meshes"][d["mesh"]]["name"]: np.array(d.get("translation", (0, 0, 0))) for d in j["nodes"]}
    body, still, had = [], [], 0
    for m in j["meshes"]:
        for q in m["primitives"]:
            at = q["attributes"]
            v, n, c, f = (R.get(j, blob, i) for i in (at["POSITION"], at["NORMAL"], at["COLOR_0"], q["indices"]))
            uv = R.get(j, blob, at["TEXCOORD_0"]) if "TEXCOORD_0" in at else np.zeros((len(v), 2))
            v = v + place[m["name"]]
            mesh = (np.c_[v[:, 0], -v[:, 2], v[:, 1]], f.astype(int).reshape(-1, 3), np.hstack([c[:, :3], uv]), np.c_[n[:, 0], -n[:, 2], n[:, 1]])
            had += len(mesh[1])
            if kinds[m["name"]] in ("part", "lid"):
                body.append((m, q, mesh))
            elif kinds[m["name"]] == "face":
                still.append(mesh)      # eyes and glows keep their colours; a glow gives no shade
    size = np.ptp(np.vstack([b[2][0] for b in body]), axis=0).max()
    old, most = sum(len(b[2][1]) for b in body), size / 30
    while True:
        fine = [K.split(b[2], most) for b in body]
        if sum(len(m[1]) for m in fine) <= old * grow:
            break
        most *= 1.1
    solid = [m for b, m in zip(body, fine) if kinds[b[0]["name"]] == "part"]
    lids = [m for b, m in zip(body, fine) if kinds[b[0]["name"]] == "lid"]
    form = iter(forms(solid, still, size, k)), iter(forms(lids, [*solid, *still], size, k) if lids else [])    # an open lid shades nothing
    lum = np.concatenate([m[2][:, :3] @ np.array([.3, .59, .11]) for m in solid])
    lo, hi = np.percentile(lum, [5, 95])
    hi = max(hi, lo + .12)
    for (m, q, _), (v, f, c, n) in zip(body, fine):
        how = next(form[kinds[m["name"]] == "lid"])
        at = q["attributes"]
        at["POSITION"] = R.put(j, blob, np.c_[v[:, 0], v[:, 2], -v[:, 1]] - place[m["name"]], 5126, "VEC3", 34962)
        at["NORMAL"] = R.put(j, blob, np.c_[n[:, 0], n[:, 2], -n[:, 1]], 5126, "VEC3", 34962)
        at["COLOR_0"] = R.put(j, blob, np.clip(paint(c[:, :3], how), 0, 1), 5126, "VEC3", 34962)
        if "TEXCOORD_0" in at:
            at["TEXCOORD_0"] = R.put(j, blob, c[:, 3:], 5126, "VEC2", 34962)
        q["indices"] = R.put(j, blob, f.reshape(-1, 1), 5125, "SCALAR", 34963)
        own = np.clip((c[:, :3] @ np.array([.3, .59, .11]) - lo) / (hi - lo), 0, 1)
        x = np.clip(.34 + .44 * own + .60 * how, 0, 1)
        grey = np.stack([np.interp(x, [g[0] for g in GREY], [g[1][i] for g in GREY]) for i in range(3)], 1)
        two = {"attributes": {**at, "COLOR_0": R.put(j, blob, grey, 5126, "VEC3", 34962)}, "indices": q["indices"], **({"material": q["material"]} if "material" in q else {})}
        j["meshes"].append({"name": "Grey_" + m["name"], "primitives": [two]})
        j["nodes"].append({"mesh": len(j["meshes"]) - 1, "name": "Grey_" + m["name"], "translation": place[m["name"]].tolist()})
        j["scenes"][0]["nodes"].append(len(j["nodes"]) - 1)
    os.makedirs(folder, exist_ok=True)
    out = os.path.join(folder, pet + ".glb")
    R.write(out, j, R.pack(j, blob))
    print(f"lit {pet}: {had} -> {had - old + sum(len(m[1]) for m in fine)} triangles", flush=True)
    return path, out


# before -> how the game mixes it (PetVisualController.MUT_STYLE): Part.Color, the Highlight's colour and how see-through it is
RARE = {"Golden": ((255, 226, 150), (255, 186, 20), .3), "Ruby": ((255, 185, 195), (190, 10, 45), .3), "Emerald": ((190, 255, 215), (10, 190, 90), .35), "Diamond": ((220, 245, 255), (185, 242, 255), .35)}
NEW = {"Golden": ((255, 198, 44), (255, 206, 60), .78), "Ruby": ((255, 44, 66), (255, 110, 90), .84), "Emerald": ((40, 226, 100), (130, 255, 140), .84), "Diamond": ((186, 238, 255), (232, 252, 255), .82)}


def look(rows, png):
    """one line a pet: plain before and after, then a rare colour before and after"""
    import bpy
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    for r, (before, after, rare) in enumerate(rows):
        for i, (path, mix, grey) in enumerate(((before, None, False), (after, None, False), (before, RARE[rare], False), (after, NEW[rare], True))):
            was = set(bpy.data.objects)
            bpy.ops.import_scene.gltf(filepath=path)
            mine = [o for o in bpy.data.objects if o not in was and o.type == "MESH"]
            info = {p["name"]: p for p in json.load(open(before[:-4] + ".json", encoding="utf-8"))["parts"]}
            hold = bpy.data.objects.new("hold", None)
            bpy.context.scene.collection.objects.link(hold)
            show = []
            for o in mine:
                name = o.data.name.split(".")[0]
                p = info[name.replace("Grey_", "")]
                body = p["kind"] == "part"
                if p["kind"] == "lid" or body and name.startswith("Grey_") != grey or not body and name.startswith("Grey_"):
                    bpy.data.objects.remove(o)
                    continue
                show.append(o)
                o.parent = hold
                m = bpy.data.materials.new("x")
                m.use_nodes = True
                t = m.node_tree
                b = t.nodes["Principled BSDF"]
                b.inputs["Roughness"].default_value = 1
                vc, g = t.nodes.new("ShaderNodeVertexColor"), t.nodes.new("ShaderNodeGamma")
                g.inputs[1].default_value = 2.2
                src = vc.outputs[0]
                if p["kind"] == "glow":
                    c = t.nodes.new("ShaderNodeRGB")
                    c.outputs[0].default_value = (*[q / 255 for q in p["glow_color"]], 1)
                    src = c.outputs[0]
                elif body and mix:
                    for kind, col, fac in (("MULTIPLY", mix[0], 1), ("MIX", mix[1], 1 - mix[2])):
                        x = t.nodes.new("ShaderNodeMix")
                        x.data_type, x.blend_type = "RGBA", kind
                        x.inputs[0].default_value = fac
                        x.inputs[7].default_value = (*[q / 255 for q in col], 1)
                        t.links.new(src, x.inputs[6])
                        src = x.outputs[2]
                t.links.new(src, g.inputs[0])
                t.links.new(g.outputs[0], b.inputs["Base Color"])
                t.links.new(g.outputs[0], b.inputs["Emission Color"])
                b.inputs["Emission Strength"].default_value = .35
                o.data.materials.clear()
                o.data.materials.append(m)
            bpy.context.view_layer.update()
            box = np.array([o.matrix_world @ Vector(c) for o in show for c in o.bound_box])
            s = 100 / np.ptp(box, axis=0).max()
            hold.rotation_euler, hold.scale = (0, 0, np.radians(24)), (s,) * 3
            hold.location = (i * 116, 0, -r * 100)
    sc = bpy.context.scene
    w = sc.world = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.35, .45, .8, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = .55
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.rotation_euler = 1.9, (np.radians(42), 0, np.radians(-35))
    sc.collection.objects.link(sun)
    sc.render.engine, sc.view_settings.view_transform = "BLENDER_EEVEE_NEXT", "Standard"
    n = len(rows)
    K.ortho((174, 0, 40 - (n - 1) * 50), 470, 1880, 400 * n, elev=10)
    sc.camera.data.ortho_scale = max(470, 100 * n)
    sc.render.filepath = os.path.abspath(png)
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    opt = dict(a.split("=", 1) for a in args if "=" in a)
    rows = []
    for a in (a for a in args if "=" not in a):
        pet, _, rare = a.partition(":")
        rows.append((*shade(pet, opt.get("out", os.path.join(MODELS, "PetsLit")), float(opt.get("grow", 1.6)), float(opt.get("k", 1.3))), rare or "Golden"))
    if "look" in opt:
        look(rows, opt["look"])
