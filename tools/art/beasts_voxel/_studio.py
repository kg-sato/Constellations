"""_studio: draws a finished creature from its shipped files on a plain ground in soft light.
    python tools/art/turn.py tools/art/beasts_voxel/_studio.py <folder/Id.glb> <out.jpg> [grey | twin] [game] [dark] [lid=0..1] [pose=file.json] [size=1100x900] view ...
view = yaw,elevation,width[,x,y,z] in the units of the file (z up, front = -y); several views stand side by side, two in a row (wide=n)
game = the light of Roblox (_light.py, measured there; place=hub, Sacred, Common or Epic): no shading in corners, blue
in the shade, pale paint pressed together; judge steps and colours in this one. grey = clay without colours; twin = the grey twins, as the rare colours use them; dark = black behind it as in the reference; lid = how far the lids are shut, moved as the game does;
pose = {part: [degrees about x, y, z]} about its hinge, what hangs on it goes along"""
import math
import os
import sys
import tempfile

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[sys.argv.index("--") + 1:]
src, out = args[:2]
grey, dark = "grey" in args, "dark" in args
size = next((tuple(int(q) for q in a[5:].split("x")) for a in args if a.startswith("size=")), (1100, 900))
views = [tuple(float(q) for q in a.split(",")) for a in args[2:] if a[0] in "-0123456789"]
rows = int(next((a[5:] for a in args if a.startswith("wide=")), 2))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def material(kind):
    m = bpy.data.materials.new(kind)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Roughness"].default_value = .85
    b.inputs["Specular IOR Level"].default_value = .15
    if grey:
        b.inputs["Base Color"].default_value = (.50, .49, .48, 1)
        return m
    c = n.new("ShaderNodeVertexColor")
    c.layer_name = "paint"
    if kind == "glow" or "game" in args:
        if kind == "skin":
            t, x = n.new("ShaderNodeTexImage"), n.new("ShaderNodeMix")
            t.image = bpy.data.images.load(os.path.join(HERE, "mottle.png"))
            x.data_type, x.blend_type = "RGBA", "MULTIPLY"
            x.inputs[0].default_value = 1
            l.new(c.outputs[0], x.inputs[6])
            l.new(t.outputs[0], x.inputs[7])
            c = x
        l.new(c.outputs[2 if kind == "skin" else 0], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = 1.0
        b.inputs["Base Color"].default_value = (0, 0, 0, 1)
        return m
    if kind == "face":                                      # eyes, teeth: no mottling
        l.new(c.outputs[0], b.inputs["Base Color"])
        return m
    t = n.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(HERE, "mottle.png"))
    t.image.colorspace_settings.name = "sRGB"
    x = n.new("ShaderNodeMix")
    x.data_type, x.blend_type = "RGBA", "MULTIPLY"
    x.inputs[0].default_value = 1
    l.new(c.outputs[0], x.inputs[6])
    l.new(t.outputs[0], x.inputs[7])
    l.new(x.outputs[2], b.inputs["Base Color"])
    return m


skin, glow, bare = material("skin"), material("glow"), material("face")
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import creature_bones as B  # noqa: E402
from _light import seen  # noqa: E402
import json  # noqa: E402
import pathlib  # noqa: E402

word = lambda n, other: next((a[len(n) + 1:] for a in args if a.startswith(n + "=")), other)                    # noqa: E731
lid, pose = float(word("lid", 0)), json.load(open(word("pose", ""))) if word("pose", "") else {}
j, blob = B.read(pathlib.Path(src))
info = {p["name"]: p for p in json.load(open(src[:-4] + ".json"))["parts"]}
place = {n["name"]: np.array(n["translation"], float) for n in j["nodes"]}
flat = lambda v: np.c_[v[:, 0], -v[:, 2], v[:, 1]]          # from the file's axes to z up                         # noqa: E731


def turned(name):
    """rotation and shift of a part in the pose, along the chain of its hinges"""
    a, b, c = np.radians(pose.get(name, (0, 0, 0)))
    X = np.array([(1, 0, 0), (0, math.cos(a), -math.sin(a)), (0, math.sin(a), math.cos(a))])
    Y = np.array([(math.cos(b), 0, math.sin(b)), (0, 1, 0), (-math.sin(b), 0, math.cos(b))])
    Z = np.array([(math.cos(c), -math.sin(c), 0), (math.sin(c), math.cos(c), 0), (0, 0, 1)])
    M, o = Z @ Y @ X, flat(place[name][None])[0]
    t = o - M @ o
    up = info[name]["parent"]
    if up in info:
        N, s_ = turned(up)
        return N @ M, N @ t + s_
    return M, t


lo, hi = np.full(3, 9.0), np.full(3, -9.0)
for m in j["meshes"]:
    name = m["name"].replace("Grey_", "")
    kind = info[name]["kind"]
    if m["name"].startswith("Grey_") != ("twin" in args and kind in ("part", "lid")) or kind == "lid" and not lid:
        continue
    q = m["primitives"][0]
    V, N, C, U = (B.get(j, blob, q["attributes"][k]).astype(float) for k in ("POSITION", "NORMAL", "COLOR_0", "TEXCOORD_0"))
    T = B.get(j, blob, q["indices"]).ravel().astype("i4")
    V, N = flat(V + place[m["name"]]), flat(N)
    if kind == "lid":                                       # PetVisualController.drawLid: it hangs from its upper edge and is narrower while not shut
        a, b = V.min(0), V.max(0)
        V[:, 0] = (a[0] + b[0]) / 2 + (V[:, 0] - (a[0] + b[0]) / 2) * math.sqrt(1 - (1 - lid) ** 2)
        V[:, 2] = b[2] + (V[:, 2] - b[2]) * lid
    M, t = turned(name)
    V, N = V @ M.T + t, N @ M.T
    me = bpy.data.meshes.new(name)
    me.from_pydata(V.tolist(), [], T.reshape(-1, 3).tolist())
    c = np.clip(C if kind != "glow" else np.tile(np.array(info[name]["glow_color"]) / 255, (len(V), 1)), 0, 1)
    if "game" in args and kind != "glow":
        c = seen(N[:, [0, 2, 1]] * (-1, 1, 1), c * 255 * .9, word("place", "hub")) / 255 / .9                  # .9 = the mean of the mottled picture
    c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    me.color_attributes.new("paint", "FLOAT_COLOR", "CORNER").data.foreach_set("color", np.c_[c, np.ones(len(c))][T].astype("f4").ravel())
    uv = U * (1, -1) + (0, 1)                               # glTF counts a picture from its top
    me.uv_layers.new(name="uv").data.foreach_set("uv", uv[T].astype("f4").ravel())
    me.polygons.foreach_set("use_smooth", np.ones(len(T) // 3, bool))
    me.normals_split_custom_set(N[T].tolist())
    o = bpy.data.objects.new(name, me)
    o.data.materials.append(skin if grey or kind in ("part", "lid") else glow if kind == "glow" else bare)
    sc.collection.objects.link(o)
    lo, hi = np.minimum(lo, V.min(0)), np.maximum(hi, V.max(0))

w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
wn, wl = w.node_tree.nodes, w.node_tree.links
bg = wn["Background"]
bg.inputs[0].default_value, bg.inputs[1].default_value = (.88, .91, 1, 1), .72
if dark:                                                    # light from all sides, but black behind it
    path, black, mix = wn.new("ShaderNodeLightPath"), wn.new("ShaderNodeBackground"), wn.new("ShaderNodeMixShader")
    black.inputs[0].default_value = (0, 0, 0, 1)
    wl.new(path.outputs[0], mix.inputs[0])
    wl.new(bg.outputs[0], mix.inputs[1])
    wl.new(black.outputs[0], mix.inputs[2])
    wl.new(mix.outputs[0], wn["World Output"].inputs[0])
else:
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, min(lo[2], 0) - .005))
    g = bpy.data.materials.new("ground")
    g.use_nodes = True
    g.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.36, .40, .47, 1)
    g.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1
    bpy.context.object.data.materials.append(g)
for way, power, angle in (((-.45, .75, -1.0), 1.9, 14), ((.9, .3, -.5), .5, 40)):      # a soft sun from above on its left front, a weak second one from the other side
    s = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    s.data.energy, s.data.angle = power, math.radians(angle)
    s.rotation_euler = Vector(way).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(s)
sc.render.engine = "CYCLES"
p = bpy.context.preferences.addons["cycles"].preferences
p.compute_device_type = "OPTIX"
p.get_devices()
for v in p.devices:
    v.use = v.type == "OPTIX"
sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising = "GPU", 48, True
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y = size
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.lens = 60
sc.collection.objects.link(cam)
sc.camera = cam
got = []
for v in views:
    at = Vector(v[3:6]) if len(v) > 5 else Vector((lo + hi) / 2)
    a, e = math.radians(v[0]), math.radians(v[1])
    way = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.location = at + way * v[2] * cam.data.lens / 36
    cam.rotation_euler = (-way).to_track_quat("-Z", "Y").to_euler()
    f = os.path.join(tempfile.gettempdir(), "voxel_%d.png" % os.getpid())
    sc.render.filepath = f
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(f)
    q = np.empty(im.size[0] * im.size[1] * 4, "f4")
    im.pixels.foreach_get(q)
    got.append(q.reshape(im.size[1], im.size[0], 4))
    bpy.data.images.remove(im)
    os.remove(f)
got += [np.zeros_like(got[0])] * (-len(got) % min(rows, len(got)))
rows = min(rows, len(got))
sheet = np.vstack([np.hstack(got[i:i + rows]) for i in range(0, len(got), rows)][::-1])
im = bpy.data.images.new("out", sheet.shape[1], sheet.shape[0])
im.pixels.foreach_set(sheet.astype("f4").ravel())
sc.render.image_settings.quality = 93
im.filepath_raw, im.file_format = os.path.abspath(out), "JPEG" if out.endswith("jpg") else "PNG"
im.save()
print("DRAWN", out)
