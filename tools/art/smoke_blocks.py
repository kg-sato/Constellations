"""vfx_haze_fb, vfx_haze2_fb (owner, 2026-12-27: "the blocky style for smoke was good, just it looked too solid"): a puff of smoke made of the
clouds' soft blocks, as a 4x4 flipbook of its one life: close together at first, then the blocks part, thin out one by one and are gone.
Every block has its own strength and nothing doubles where two lie over each other. White, so ImageColor3 tints it; Pets/BlockFx plays it.
    "%USERPROFILE%/Documents/Scheduler/build/tools/blender-4.3.2-windows-x64/blender.exe" -b --factory-startup --python tools/art/smoke_blocks.py -- <folder for the single pictures>
then python tools/art/smoke_blocks.py sheet <that folder>   -> assets/textures/vfx/vfx_haze_fb.png and vfx_haze2_fb.png"""
import math
import pathlib
import sys

NAMES = {"vfx_haze_fb": 5, "vfx_haze2_fb": 23}  # two puffs, so a cloud of them is not one picture
N, FRAMES, BLOCKS = 256, 16, 17


def render(out):
    import bpy
    import random
    from mathutils import Euler, Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine, s.cycles.samples, s.cycles.use_denoising = "CYCLES", 40, False
    s.render.resolution_x = s.render.resolution_y = N
    s.render.film_transparent, s.view_settings.view_transform = True, "Standard"
    s.world = bpy.data.worlds.new("w")
    s.world.use_nodes = True
    sky = s.world.node_tree.nodes["Background"].inputs
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.type, cam.data.ortho_scale, cam.location, cam.rotation_euler = "ORTHO", 1.62, (0, -6, 0), (math.pi / 2, 0, 0)
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle, sun.rotation_euler = 2.1, 0.7, Euler((math.radians(38), math.radians(-24), 0))
    s.collection.objects.link(cam), s.collection.objects.link(sun)
    s.camera = cam
    bpy.ops.mesh.primitive_cube_add(size=2)
    cube = bpy.context.object
    m = cube.modifiers.new("round", "BEVEL")
    m.width, m.segments = 0.42, 4
    bpy.ops.object.modifier_apply(modifier="round")
    bpy.ops.object.shade_smooth()

    def look(name, glow):  # the lit block, and the flat picture of how strong it is (Object Info's colour)
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        t = mat.node_tree
        t.nodes.clear()
        end = t.nodes.new("ShaderNodeOutputMaterial")
        sh = t.nodes.new("ShaderNodeEmission" if glow else "ShaderNodeBsdfDiffuse")
        if glow:
            t.links.new(t.nodes.new("ShaderNodeObjectInfo").outputs["Color"], sh.inputs[0])
        else:
            sh.inputs[0].default_value = (0.86, 0.87, 0.95, 1)
        t.links.new(sh.outputs[0], end.inputs[0])
        return mat
    lit, flat = look("lit", False), look("flat", True)
    cube.data.materials.append(lit)
    blocks = [cube] + [cube.copy() for _ in range(BLOCKS - 1)]
    for b in blocks[1:]:
        s.collection.objects.link(b)
    for name, seed in NAMES.items():
        r = random.Random(seed)
        L = []
        for i in range(BLOCKS):
            a = i * 2.39996 + r.uniform(-0.3, 0.3)  # round the middle, the big ones inside
            far = 0.1 + 0.42 * math.sqrt(i / (BLOCKS - 1))
            L.append(dict(way=Vector((math.cos(a) * far, r.uniform(-0.35, 0.35), math.sin(a) * far * 0.86)), wide=r.uniform(0.19, 0.25) - 0.1 * i / BLOCKS, turn=[r.uniform(-0.5, 0.5) for _ in range(3)],
                          goes=r.uniform(0.62, 1.12), strong=r.uniform(0.45, 1.0), rise=r.uniform(0, 0.1)))
        for f in range(FRAMES):
            u = f / (FRAMES - 1)
            for b, q in zip(blocks, L):
                v = min(u / q["goes"], 1)  # each wastes away in its own time
                size = q["wide"] * (0.78 + 0.3 * min(u * 4, 1)) * (1 - 0.72 * v ** 2.2)
                b.location = q["way"] * (0.94 + 0.4 * u ** 0.7) + Vector((0, 0, q["rise"] * u))
                b.rotation_euler = [x * (1 + 0.35 * u) for x in q["turn"]]
                b.scale = (size,) * 3
                k = q["strong"] * (1 - v ** 1.6)
                b.color, b.hide_render = (k, k, k, 1), k < 0.02
            for way, mat, light in (("lit", lit, (0.62, 0.68, 1.0, 1)), ("flat", flat, (0, 0, 0, 1))):
                cube.data.materials[0] = mat
                sky[0].default_value, sky[1].default_value = light, 0.62
                s.cycles.samples = 40 if way == "lit" else 8
                s.view_settings.view_transform = "Standard" if way == "lit" else "Raw"
                s.render.filepath = str(pathlib.Path(out) / f"{name}_{f:02d}_{way}.png")
                bpy.ops.render.render(write_still=True)


def sheet(folder):
    import numpy as np
    from PIL import Image
    for name in NAMES:
        pics = []
        for f in range(FRAMES):
            a = np.asarray(Image.open(pathlib.Path(folder) / f"{name}_{f:02d}_lit.png").convert("RGBA")).astype(float)
            k = np.asarray(Image.open(pathlib.Path(folder) / f"{name}_{f:02d}_flat.png").convert("RGBA")).astype(float)
            a[..., :3] = np.clip(a[..., :3] * 1.06, 0, 255)
            a[..., 3] *= k[..., 0] / 255
            a[[0, -1]] = a[:, [0, -1]] = 0  # nothing bleeds into the next picture
            pics.append(a.round().astype(np.uint8))
        whole = np.vstack([np.hstack(pics[r * 4:r * 4 + 4]) for r in range(4)])
        Image.fromarray(whole, "RGBA").save(pathlib.Path(__file__).resolve().parents[2] / "assets/textures/vfx" / f"{name}.png")
        print(name, "cover", [round(float((p[..., 3] > 20).mean()), 2) for p in pics])


if __name__ == "__main__":
    if "sheet" in sys.argv[1:2]:
        sheet(sys.argv[2])
    else:
        render(sys.argv[sys.argv.index("--") + 1])
