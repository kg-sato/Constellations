"""_shot: many pictures of pets in the light of the hub in one run of Blender (after tools/art/beasts_boss/_shot.py). _look.py calls it:
    python tools/art/turn.py tools/art/beasts_plates/_shot.py <views.json>
views = [dict(out=<file>, glb=<model>, eye=[x,y,z], at=[x,y,z], [lens=50], [size=[w,h]], [pose={part: [x,y,z] degrees}], [lids], [flat] = one dark colour)], places in studs of the model's file, its front = -y"""
import json
import math
import os
import pathlib
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "..", ".."), os.path.join(HERE, "..", "..", "..", "tools"), os.path.join(HERE, "..", "beasts_voxel")]
import creature_bones as B  # noqa: E402
from _light import seen  # noqa: E402

lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)                                   # noqa: E731
flat = lambda v: np.c_[v[:, 0], -v[:, 2], v[:, 1]]                                                             # noqa: E731
views = json.load(open(sys.argv[sys.argv.index("--") + 1]))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def material(kind):
    """skin = painted and mottled, face = painted, glow = light, flat = a silhouette; all of it shines by itself: the light of the hub is in the colours"""
    m = bpy.data.materials.new(kind)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    e, o = n.new("ShaderNodeEmission"), n.new("ShaderNodeOutputMaterial")
    l.new(e.outputs[0], o.inputs[0])
    if kind == "flat":
        e.inputs[0].default_value = (.004, .006, .02, 1)
        return m
    c = n.new("ShaderNodeVertexColor")
    c.layer_name = "paint"
    out = c.outputs[0]
    if kind == "skin":
        t, x = n.new("ShaderNodeTexImage"), n.new("ShaderNodeMix")
        t.image = bpy.data.images.load(os.path.abspath(os.path.join(HERE, "..", "beasts_voxel", "mottle.png")), check_existing=True)
        x.data_type, x.blend_type, x.inputs[0].default_value = "RGBA", "MULTIPLY", 1
        l.new(c.outputs[0], x.inputs[6])
        l.new(t.outputs[0], x.inputs[7])
        out = x.outputs[2]
    l.new(out, e.inputs[0])
    return m


stuff, read = {k: material(k) for k in ("skin", "face", "glow", "flat")}, {}


def model(v):
    src, pose = v["glb"], v.get("pose", {})
    if src not in read:
        read[src] = *B.read(pathlib.Path(src)), json.load(open(src[:-4] + ".json"))
    j, blob, d = read[src]
    info, place = {p["name"]: p for p in d["parts"]}, {n["name"]: np.array(n["translation"], float) for n in j["nodes"]}

    def turned(name):
        a, b, c = np.radians(pose.get(name, (0, 0, 0)))
        X = np.array([(1, 0, 0), (0, math.cos(a), -math.sin(a)), (0, math.sin(a), math.cos(a))])
        Y = np.array([(math.cos(b), 0, math.sin(b)), (0, 1, 0), (-math.sin(b), 0, math.cos(b))])
        Z = np.array([(math.cos(c), -math.sin(c), 0), (math.sin(c), math.cos(c), 0), (0, 0, 1)])
        M, o = Z @ Y @ X, flat(place[name][None])[0]
        t = o - M @ o
        if info[name]["parent"] in info:
            N, s = turned(info[name]["parent"])
            return N @ M, N @ t + s
        return M, t
    for m in j["meshes"]:
        name = m["name"]
        if name.startswith("Grey_") or info[name]["kind"] == "lid" and not v.get("lids"):
            continue
        q, kind = m["primitives"][0], info[name]["kind"]
        V, N, C, U = (B.get(j, blob, q["attributes"][a]).astype(float) for a in ("POSITION", "NORMAL", "COLOR_0", "TEXCOORD_0"))
        T = B.get(j, blob, q["indices"]).ravel().astype("i4")
        M, t = turned(name)
        V, N = flat(V + place[name]) @ M.T + t, flat(N) @ M.T
        me = bpy.data.meshes.new(name)
        me.from_pydata(V.tolist(), [], T.reshape(-1, 3).tolist())
        c = np.tile(np.array(info[name]["glow_color"]) / 255, (len(V), 1)) if kind == "glow" else seen(N[:, [0, 2, 1]] * (-1, 1, 1), np.clip(C, 0, 1) * 255 * .9) / 255 / .9
        me.color_attributes.new("paint", "FLOAT_COLOR", "CORNER").data.foreach_set("color", np.c_[lin(c), np.ones(len(c))][T].astype("f4").ravel())
        me.uv_layers.new(name="uv").data.foreach_set("uv", (U * (1, -1) + (0, 1))[T].astype("f4").ravel())
        o = bpy.data.objects.new(name, me)
        me.materials.append(stuff["flat" if v.get("flat") else "glow" if kind == "glow" else "face" if kind == "face" else "skin"])
        sc.collection.objects.link(o)


sc.world = w = bpy.data.worlds.new("w")
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (*lin(np.array((142, 194, 240)) / 255), 1)
sc.render.engine = "CYCLES"
sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = "CPU", 16, False, 0               # no light to follow: fast enough without the graphics card, whose memory Studio and other builders fill
sc.view_settings.view_transform = "Standard"
sc.render.image_settings.file_format, sc.render.image_settings.quality = "JPEG", 95
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
sc.camera, last = cam, None
for v in views:
    key = json.dumps([v["glb"], v.get("pose"), v.get("lids"), v.get("flat")])
    if key != last:                                         # the same pose from another side needs no new meshes
        for o in [o for o in sc.collection.objects if o is not cam]:
            me = o.data
            bpy.data.objects.remove(o)
            bpy.data.meshes.remove(me)
        model(v)
        last = key
    eye, at = Vector(v["eye"]), Vector(v["at"])
    sc.render.resolution_x, sc.render.resolution_y = v.get("size", (800, 800))
    cam.data.lens = v.get("lens", 50)
    cam.location, cam.rotation_euler = eye, (at - eye).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.abspath(v["out"])
    bpy.ops.render.render(write_still=True)
print("DRAWN", len(views))
