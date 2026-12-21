"""The new cloud (owner, 2026-12-21: "the model for the cloud is terrible, needs a full redo"), after REF-021 and REF-064:
a long body with tapered ends and a flat belly, broad domes on its back, wide soft-edged planes, white tops, pale blue belly. Renders each shape on a
transparent background for the loading screen and saves the meshes.
    blender -b --factory-startup -P tools/art/cloud_v5.py -- <out folder> [shape ...]"""
import math
import pathlib
import random
import sys

import bpy
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = pathlib.Path(ARGS[0]).resolve()
# seed, half length, half depth, height, how many domes, resolution
SHAPES = {"big": (3, 7.0, 1.7, 4.6, 4, (1500, 700)), "mid": (6, 6.0, 1.4, 3.1, 4, (1200, 480)),
          "small": (5, 4.0, 1.0, 1.7, 3, (900, 340)), "bank": (8, 17.0, 2.6, 4.6, 10, (2400, 600))}
PLANES = {"big": 420, "mid": 340, "small": 240, "bank": 1000}  # triangles before the soft edges are cut


def lin(rgb):
    return [((v / 255) / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4) for v in rgb] + [1]


def build(name):
    """a long body that tapers to a point at both ends and is cut flat below, a few broad domes on its back, all melted
    together and then cut into wide planes"""
    seed, L, D, H, n, _ = SHAPES[name]
    random.seed(seed)
    lobes = []
    for i in range(27):
        u = -1 + 2 * i / 26
        r = (.16 + .84 * (1 - abs(u) ** 1.7)) * H * .33
        lobes.append((Vector((u * L, 0, r * .55 + .12 * math.sin(i * 1.3 + seed))), r, 1.0, D / H * 2.2))
    for i in range(n):  # the domes: one tall one off the middle, the others step down to the ends
        u = -.8 + 1.6 * (i + random.uniform(.25, .75)) / n
        env = (1 - abs(u - .14 * (-1) ** seed) ** 1.5) if name != "bank" else .5 + .5 * abs(math.sin(i * 2.1 + seed))
        r = H * (.17 + .27 * env) * random.uniform(.92, 1.1)
        lobes.append((Vector((u * L, random.uniform(-.25, .3) * D, max(r * .5, (H * env - r) * .92))), r, .94, 1.15))
        lobes.append((Vector((u * L + random.uniform(-.8, .8) * r, -D * .42, (H * env - r) * .42)), r * .82, .8, 1.1))
    for c, r, sz, sy in lobes:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=r, location=c)
        bpy.context.object.scale = (1.25, sy, sz)
    bpy.ops.object.select_all(action="SELECT")
    bpy.context.view_layer.objects.active = bpy.context.selected_objects[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.join()
    o = bpy.context.object
    o.name = "Cloud_" + name
    for v in o.data.vertices:
        if v.co.z < 0:
            v.co.z *= .45
    for kind, kw in (("REMESH", {"mode": "VOXEL", "voxel_size": H * .03}), ("SMOOTH", {"factor": .5, "iterations": 14}),
                     ("DECIMATE", {"ratio": 1.0}), ("DECIMATE", {"decimate_type": "DISSOLVE", "angle_limit": math.radians(13)}), ("BEVEL", {"width": H * .035, "segments": 2, "limit_method": "ANGLE", "angle_limit": math.radians(9)})):
        m = o.modifiers.new("m", kind)
        for k, v in kw.items():
            setattr(m, k, v)
        if "ratio" in kw:
            m.ratio = min(1, PLANES[name] / sum(len(p.vertices) - 2 for p in o.data.polygons))
        bpy.ops.object.modifier_apply(modifier="m")
    for p in o.data.polygons:
        p.use_smooth = True
    w = o.modifiers.new("w", "WEIGHTED_NORMAL")
    w.weight, w.keep_sharp = 100, False
    return o


def material(H):
    """a painted cloud with its light in the colour, so no side can go grey or burn out: the sun side is white, the turn away
    from it and every crease go through pale blue to sky blue, and the foot is bluest"""
    m = bpy.data.materials.new("cloud")
    m.use_nodes = True
    t = m.node_tree
    N, K = t.nodes, t.links
    N.clear()

    def math_(op, a, b, clamp=False):
        q = N.new("ShaderNodeMath")
        q.operation, q.use_clamp = op, clamp
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                q.inputs[i].default_value = v
            else:
                K.new(v, q.inputs[i])
        return q.outputs[0]
    geo, dot, pos, ao = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeVectorMath"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeAmbientOcclusion")
    dot.operation = "DOT_PRODUCT"
    dot.inputs[1].default_value = Vector((.42, -.42, .8)).normalized()
    K.new(geo.outputs["Normal"], dot.inputs[0])
    K.new(geo.outputs["Position"], pos.inputs[0])
    ao.inputs["Distance"].default_value, ao.samples = H * .3, 8
    sun = math_("ADD", math_("MULTIPLY", dot.outputs["Value"], .5), .5)
    crease = math_("POWER", ao.outputs["AO"], .8)
    high = math_("ADD", math_("MULTIPLY", math_("DIVIDE", pos.outputs["Z"], H), .55), .5, True)
    shade = math_("MULTIPLY", math_("MULTIPLY", sun, math_("ADD", math_("MULTIPLY", crease, .62), .38)), math_("ADD", math_("MULTIPLY", high, .4), .62))
    r = N.new("ShaderNodeValToRGB")
    e = r.color_ramp.elements
    e[0].position, e[0].color = .12, lin((140, 206, 250))
    e[1].position, e[1].color = .8, lin((255, 255, 255))
    e.new(.32).color = lin((172, 224, 252))
    e.new(.52).color = lin((214, 238, 254))
    e.new(.66).color = lin((242, 250, 255))
    K.new(shade, r.inputs[0])
    em, out = N.new("ShaderNodeEmission"), N.new("ShaderNodeOutputMaterial")
    K.new(r.outputs[0], em.inputs[0])
    K.new(em.outputs[0], out.inputs[0])
    return m


OUT.mkdir(parents=True, exist_ok=True)
for name in ARGS[1:] or SHAPES:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene
    _, L, D, H, *_, res = SHAPES[name]
    o = build(name)
    o.data.materials.append(material(H))
    bpy.ops.object.camera_add(location=(0, -60, H * .42 - 9))
    c = bpy.context.object
    c.data.type, c.data.ortho_scale = "ORTHO", (L + 1.0) * 2
    c.rotation_euler = (Vector((0, 0, H * .46)) - c.location).to_track_quat("-Z", "Y").to_euler()
    S.camera, S.render.engine = c, "CYCLES"
    try:
        pref = bpy.context.preferences.addons["cycles"].preferences
        pref.compute_device_type = "OPTIX"
        pref.get_devices()
        for dv in pref.devices:
            dv.use = True
        S.cycles.device = "GPU"
    except Exception as ex:
        print("CPU", ex)
    S.cycles.samples, S.cycles.use_denoising = 24, True
    S.view_settings.view_transform, S.render.film_transparent = "Standard", True
    S.render.resolution_x, S.render.resolution_y = res
    S.render.filepath = str(OUT / f"cloud_{name}.png")
    bpy.ops.render.render(write_still=True)
    print("CLOUD", name, "tris", sum(len(p.vertices) - 2 for p in o.data.polygons), [round(v, 1) for v in o.dimensions])
