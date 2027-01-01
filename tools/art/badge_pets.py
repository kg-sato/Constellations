"""Portraits of the game's pets for the achievements' pictures (tools/badges.py): the face large, three quarters from the front and a little from
below, in studio light; clear ground.
    blender -b --factory-startup -P tools/art/badge_pets.py -- <folder> <pixels> <samples> <Pet[:yaw[:share[:down[:aside]]]]> ...
share = how much of its height the picture shows, round its eyes; down, aside = how far the middle goes from there, in shares of the picture"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import creature_bones  # noqa: E402

A = sys.argv[sys.argv.index("--") + 1:]
FOLDER, SIZE, SPP = os.path.abspath(A[0]), int(A[1]), int(A[2])


def paint(attribute, glow):
    """the models' colours are sRGB numbers; what glows is one colour and shines"""
    m = bpy.data.materials.new("paint")
    m.use_nodes = True
    t, b = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    if glow:
        c = (*[(v / 255) ** 2.2 for v in glow], 1)
        b.inputs["Base Color"].default_value, b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = c, c, 1.25
        return m
    c, g = t.nodes.new("ShaderNodeVertexColor"), t.nodes.new("ShaderNodeGamma")
    c.layer_name, g.inputs[1].default_value = attribute, 2.2
    t.links.new(c.outputs[0], g.inputs[0])
    t.links.new(g.outputs[0], b.inputs["Base Color"])
    t.links.new(g.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = .10                            # no black in the gaps at the joints
    b.inputs["Roughness"].default_value, b.inputs["Coat Weight"].default_value, b.inputs["Coat Roughness"].default_value = .5, .35, .25
    return m


for arg in A[3:]:
    pid, *more = arg.split(":")
    yaw, share, down, aside = [float(v) for v in more] + [26, .55, .12, 0][len(more):]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    try:
        pref = bpy.context.preferences.addons["cycles"].preferences
        pref.compute_device_type = "OPTIX"
        pref.get_devices()
        for d in pref.devices:
            d.use = True
        sc.cycles.device = "GPU"
    except Exception as ex:
        print("CPU", ex)
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = SPP, True, 4
    sc.view_settings.view_transform, sc.render.film_transparent = "Standard", True
    sc.render.resolution_x = sc.render.resolution_y = SIZE
    w = sc.world = bpy.data.worlds.new("air")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value, w.node_tree.nodes["Background"].inputs[1].default_value = (.72, .82, 1, 1), .62
    path = os.path.join(str(creature_bones.GAME), pid + ".glb")
    wings = not os.path.exists(path)                                             # a pair of wings (voxel_wings.py) instead of a pet: all of it, round its middle
    if wings:
        path = os.path.join(ROOT, "assets", "models", "VoxelWings", pid + ".glb")
    bpy.ops.import_scene.gltf(filepath=path)
    for o in [o for o in sc.objects if o.name.startswith("Grey_")]:
        bpy.data.objects.remove(o)
    bpy.context.view_layer.update()
    rows = [] if wings else json.load(open(path[:-4] + ".json", encoding="utf-8"))["parts"]
    glow = {r["name"]: r.get("glow_color") for r in rows}
    meshes = [o for o in sc.objects if o.type == "MESH"]
    name = {o: o.name.split(".")[0] for o in meshes}

    for o in meshes:
        o.hide_render = name[o].startswith(("Lid", "Bird"))
        o.data.materials.clear()
        o.data.materials.append(paint(o.data.color_attributes[0].name, glow.get(name[o])) if o.data.color_attributes else paint("", (255, 240, 200)))
    box = [o.matrix_world @ Vector(c) for o in meshes if not o.hide_render for c in o.bound_box]
    eyes = [o for o in meshes if name[o].startswith("Eye")] or [o for o in meshes if name[o].startswith("Head")] or meshes
    pts = [o.matrix_world @ Vector(c) for o in eyes for c in o.bound_box]
    mid, r = sum(pts, Vector()) / len(pts), (max(p.z for p in box) - min(p.z for p in box)) * share / 2
    mid.z -= 2 * r * down
    a = math.radians(yaw)
    way = Vector((math.sin(a), -math.cos(a), -.06)).normalized()                 # the files look to -Y
    mid += Vector((math.cos(a), math.sin(a), 0)) * 2 * r * aside
    cam = bpy.data.objects.new("lens", bpy.data.cameras.new("lens"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.lens, cam.data.sensor_width = 55, 36
    far = r / (18 / 55)
    cam.location = mid + way * far
    cam.rotation_euler = (-way).to_track_quat("-Z", "Y").to_euler()
    for side, high, front, size, power, colour in ((1.0, 1.1, 1.0, 1.6, 1.0, (1, .96, .9)), (-1.3, .2, .8, 2.2, .38, (.75, .86, 1)), (-.9, 1.2, -1.3, 1.4, 1.35, (1, .92, .78)), (1.3, .5, -1.2, 1.2, 1.0, (.7, .85, 1))):
        l = bpy.data.lights.new("l", "AREA")
        l.size, l.energy, l.color = size * r * 2, power * 95 * (r * 2.4) ** 2, colour
        o = bpy.data.objects.new("l", l)
        right = Vector((math.cos(a), math.sin(a), 0))
        o.location = mid + right * side * r * 3 + Vector((0, 0, high * r * 3)) + Vector((way.x, way.y, 0)) * front * r * 3
        o.rotation_euler = (mid - o.location).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(o)
    sc.render.filepath = os.path.join(FOLDER, pid + ".png")
    bpy.ops.render.render(write_still=True)
    print("WROTE", pid, flush=True)
