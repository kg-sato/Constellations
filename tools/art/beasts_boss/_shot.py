"""_shot: draws the boss from its file in the light of a storm, with a player of five studs beside it.
    python tools/art/turn.py tools/art/beasts_boss/_shot.py <out.jpg> [flat | game] [size=1200x1500] [pose=Part:x,y,z;...] [glb=<file>[@x,y[,scale]] ...] [noplayer] [lids] [sky=ember | dawn | moon | glacier] eye=x,y,z at=x,y,z [lens=35]
All places in studs of the game, z up, its front = -y, its left = x. flat = a silhouette in one colour, game = the colours of the hub (_light.py) without shadows; pose = degrees about the hinges; lids = its eyes are shut; several glb= stand together;
sky = another light than the storm of the wyrm: ember = an eclipse over dunes of black glass, dawn = the last night above the clouds,
moon = a still night sea under a low moon, glacier = a gorge of ice"""
import json
import math
import os
import pathlib
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..", "..")
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(HERE, "..", "beasts_voxel")]
import creature_bones as B  # noqa: E402
from _light import seen  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
word = lambda n, other: next((a[len(n) + 1:] for a in args if a.startswith(n + "=")), other)                    # noqa: E731
nums = lambda t: [float(q) for q in t.split(",")]                                                              # noqa: E731
mode = "flat" if "flat" in args else "game" if "game" in args else "storm"
pose = {q.split(":")[0]: nums(q.split(":")[1]) for q in word("pose", "").split(";") if q}
models = [a[4:] for a in args if a.startswith("glb=")] or ["assets/models/BeastsBoss/AuroraWyrm.glb"]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)                                   # noqa: E731


def material(name, kind):
    """skin = painted, mottled ice; face = painted; glow = light"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    if mode == "flat":
        b.inputs["Base Color"].default_value = b.inputs["Emission Color"].default_value = (.004, .006, .02, 1)
        return m
    c = n.new("ShaderNodeVertexColor")
    c.layer_name = "paint"
    out = c.outputs[0]
    if kind == "skin":
        t, x = n.new("ShaderNodeTexImage"), n.new("ShaderNodeMix")
        t.image = bpy.data.images.load(os.path.abspath(os.path.join(HERE, "..", "beasts_voxel", "mottle.png")), check_existing=True)
        x.data_type, x.blend_type = "RGBA", "MULTIPLY"
        x.inputs[0].default_value = 1
        l.new(c.outputs[0], x.inputs[6])
        l.new(t.outputs[0], x.inputs[7])
        out = x.outputs[2]
    if kind == "glow" or mode == "game":
        l.new(out, b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = 1.0
        b.inputs["Base Color"].default_value = (0, 0, 0, 1)
        b.inputs["Specular IOR Level"].default_value = 0
        return m
    l.new(out, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .55
    b.inputs["Specular IOR Level"].default_value = .35
    return m


skin, face, glow = (material(k, k) for k in ("skin", "face", "glow"))
flat = lambda v: np.c_[v[:, 0], -v[:, 2], v[:, 1]]                                                             # noqa: E731


def model(text):
    src, _, where = text.partition("@")
    x, y, k = (nums(where) + [1])[:3] if where else (0, 0, 1)
    j, blob = B.read(pathlib.Path(src))
    d = json.load(open(src[:-4] + ".json"))
    k *= d["game_height"] / d["height"]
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
        if name.startswith("Grey_") or info[name]["kind"] == "lid" and "lids" not in args:
            continue
        q, kind = m["primitives"][0], info[name]["kind"]
        V, N, C, U = (B.get(j, blob, q["attributes"][a]).astype(float) for a in ("POSITION", "NORMAL", "COLOR_0", "TEXCOORD_0"))
        T = B.get(j, blob, q["indices"]).ravel().astype("i4")
        M, t = turned(name)
        V, N = (flat(V + place[name]) @ M.T + t) * k + (x, y, 0), flat(N) @ M.T
        me = bpy.data.meshes.new(name)
        me.from_pydata(V.tolist(), [], T.reshape(-1, 3).tolist())
        c = np.clip(C if kind != "glow" else np.tile(np.array(info[name]["glow_color"]) / 255, (len(V), 1)), 0, 1)
        if mode == "game" and kind != "glow":
            c = seen(N[:, [0, 2, 1]] * (-1, 1, 1), c * 255 * .9, word("place", "hub")) / 255 / .9
        me.color_attributes.new("paint", "FLOAT_COLOR", "CORNER").data.foreach_set("color", np.c_[lin(c), np.ones(len(c))][T].astype("f4").ravel())
        me.uv_layers.new(name="uv").data.foreach_set("uv", (U * (1, -1) + (0, 1))[T].astype("f4").ravel())
        o = bpy.data.objects.new(name, me)
        me.materials.append(glow if kind == "glow" else face if kind == "face" else skin)
        sc.collection.objects.link(o)


def box(c, s, colour, rough=.8):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c, scale=s)
    m = bpy.data.materials.new("box")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*lin(np.array(colour) / 255), 1) if mode != "flat" else (.4, .02, .02, 1)
    b.inputs["Roughness"].default_value = rough
    if mode != "storm":
        b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = b.inputs["Base Color"].default_value, 1
    bpy.context.object.data.materials.append(m)


for m in models:
    model(m)
if "noplayer" not in args:                                  # an R6 figure, five studs high
    x, y = nums(word("player", "7,-12"))
    for dx, z, w, h, c in ((0, 3, 2, 2, (214, 60, 52)), (-.5, 1, .96, 2, (44, 62, 120)), (.5, 1, .96, 2, (44, 62, 120)), (-1.5, 3, .96, 2, (250, 206, 150)), (1.5, 3, .96, 2, (250, 206, 150)), (0, 4.55, 1.15, 1.1, (250, 206, 150))):
        box((x + dx, y, z), (w, 1, h), c)
# a sky: its dark, its eye, the four colours between, then the lights: from the lens, from the eye, from the other side, from below; the ground
SKY = dict(storm=((.004, .008, .024), (.50, .72, .86), ((.012, .022, .058), (.030, .058, .12), (.12, .22, .34)), ((.80, .88, 1), (.70, .95, 1), (.62, .66, 1), (.45, 1, .8)), (3.8, 4.2, 3.0, .7), (12, 18, 34)),
           ember=((.010, .003, .006), (1.0, .42, .12), ((.026, .007, .009), (.080, .018, .012), (.36, .085, .020)), ((1, .84, .72), (1, .62, .32), (1, .40, .26), (1, .42, .16)), (3.4, 3.6, 2.4, .9), (26, 14, 16)),
           dawn=((.006, .005, .030), (1.0, .62, .40), ((.014, .010, .055), (.045, .020, .088), (.32, .11, .14)), ((1, .92, .88), (1, .74, .56), (.80, .56, 1), (1, .66, .74)), (5.2, 4.4, 3.0, 1.3), (40, 28, 66)),
           moon=((.006, .010, .034), (.92, .84, .74), ((.016, .024, .070), (.040, .056, .15), (.17, .20, .34)), ((.96, .94, 1), (1, .93, .80), (.56, .62, 1), (.45, .95, 1)), (3.9, 4.0, 2.8, .9), (12, 24, 44)),
           glacier=((.008, .024, .060), (.60, .84, 1.0), ((.014, .044, .10), (.034, .10, .21), (.15, .32, .50)), ((.94, .98, 1), (.80, .96, 1), (.60, .78, 1), (.60, .82, 1)), (6.4, 4.8, 3.4, 1.9), (30, 62, 98)))[word("sky", "storm")]
sc.world = w = bpy.data.worlds.new("w")
w.use_nodes = True
n, l = w.node_tree.nodes, w.node_tree.links
bg, eye, at = n["Background"], Vector(nums(word("eye", "0,-30,2"))), Vector(nums(word("at", "0,0,14")))
way = (at - eye).normalized()
if mode == "flat":
    bg.inputs[0].default_value = (.75, .8, .9, 1)
elif mode == "game":
    bg.inputs[0].default_value = (*lin(np.array((150, 200, 240)) / 255), 1)
else:                                                       # a dark sky with one bright eye behind it; the light on it comes from there, from its own bands and a little from the lens
    co, dot, ramp = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeVectorMath"), n.new("ShaderNodeValToRGB")
    dot.operation = "DOT_PRODUCT"
    e = (way + Vector((.16, 0, .10))).normalized()
    dot.inputs[1].default_value = e
    l.new(co.outputs["Generated"], dot.inputs[0])
    r = ramp.color_ramp
    r.elements[0].position, r.elements[0].color = .0, (*SKY[0], 1)
    r.elements[1].position, r.elements[1].color = 1.0, (*SKY[1], 1)
    near = lambda p: math.cos(math.acos(p) * min(1, 35 / float(word("lens", 35))))                            # noqa: E731    the sky keeps its look in every lens
    for p, c in zip((.72, .92, .985), SKY[2]):
        r.elements.new(near(p)).color = (*c, 1)
    l.new(dot.outputs["Value"], ramp.inputs[0])
    cloud, wide, mix, soft = (n.new("ShaderNode" + k) for k in ("TexNoise", "Mapping", "Mix", "MapRange"))      # torn clouds before it
    wide.inputs["Scale"].default_value, cloud.inputs["Scale"].default_value, cloud.inputs["Detail"].default_value, cloud.inputs["Distortion"].default_value = (1, 1, 3.2), 2.2, 6, 1.6
    soft.inputs["From Min"].default_value, soft.inputs["From Max"].default_value, soft.inputs["To Min"].default_value, soft.inputs["To Max"].default_value = .35, .70, .45, 1.5
    mix.data_type, mix.blend_type, mix.inputs[0].default_value = "RGBA", "MULTIPLY", 1
    l.new(co.outputs["Generated"], wide.inputs[0])
    l.new(wide.outputs[0], cloud.inputs[0])
    l.new(cloud.outputs[0], soft.inputs[0])
    l.new(ramp.outputs[0], mix.inputs[6])
    l.new(soft.outputs[0], mix.inputs[7])
    l.new(mix.outputs[2], bg.inputs[0])
    bg.inputs[1].default_value = .8
    side = way.cross(Vector((0, 0, 1))).normalized()
    for d, power, angle, c in zip((-way * 1.0 - side * .8 + Vector((0, 0, 1.0)), way + side * .9 + Vector((0, 0, .6)), way - side * 1.1 + Vector((0, 0, .3)), -way + Vector((0, 0, -.7))), SKY[4], (10, 6, 6, 40), SKY[3]):
        s = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
        s.data.energy, s.data.angle, s.data.color = power, math.radians(angle), c
        s.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(s)
if "noground" not in args:
    box((0, 0, -.55), (400, 400, 1), SKY[5] if mode == "storm" else (120, 150, 190), .28)
sc.render.engine = "CYCLES"
p = bpy.context.preferences.addons["cycles"].preferences
p.compute_device_type = "OPTIX"
p.get_devices()
for v in p.devices:
    v.use = v.type == "OPTIX"
sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising = "GPU", 48 if mode == "storm" else 16, True
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y = (int(v) for v in word("size", "1200x1500").split("x"))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.lens = float(word("lens", 35))
cam.location, cam.rotation_euler = eye, way.to_track_quat("-Z", "Y").to_euler()
sc.collection.objects.link(cam)
sc.camera = cam
if mode == "storm":                                         # what shines has a halo, as Neon has in the game
    sc.use_nodes = True
    c = sc.node_tree
    g = c.nodes.new("CompositorNodeGlare")
    g.glare_type, g.threshold, g.size, g.mix = "FOG_GLOW", .75, 7, -.72
    c.links.new(c.nodes["Render Layers"].outputs[0], g.inputs[0])
    c.links.new(g.outputs[0], c.nodes["Composite"].inputs[0])
sc.render.image_settings.file_format, sc.render.image_settings.quality = "JPEG", 93
sc.render.filepath = os.path.abspath(args[0])
bpy.ops.render.render(write_still=True)
print("DRAWN", args[0])
