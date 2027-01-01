"""The game's logo, sculpted (owner, 2026-12-21, on the v5 loading screen: "looks very poor and not high quality. Do research").
What the top games' loading screens share (Bubble Gum Simulator Infinity, Pet Simulator 99, Blox Fruits): a modelled logo is the
picture: two arched lines of fat bevelled glossy letters, a colour per line, theme pieces built in, one dark outline.
    blender -b --factory-startup -P tools/art/logo_v6.py -- <layer> <out.png> [samples]
layers: text | wing | all (a preview of everything together) | winter (the text with snow on it and a red hat: Frostfall's loading screen,
owner 2026-12-31: "maybe make a festive themed version")"""
import math
import pathlib
import random
import sys

import bpy
from mathutils import Matrix, Vector

ARGS = sys.argv[sys.argv.index("--") + 1:]
WHAT, OUT, SAMPLES = ARGS[0], ARGS[1], int(ARGS[2]) if len(ARGS) > 2 else 64
ROOT = pathlib.Path(__file__).resolve().parents[2]
FONT = next((pathlib.Path.home() / "AppData/Local/Roblox/Versions").glob("*/content/fonts/FredokaOne-Regular.ttf"))
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene


def lin(rgb):
    return [((v / 255) / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4) for v in rgb] + [1]


def paint(stops, lo, hi, rough=.22, coat=.8, bump=0.0, side=None):
    """a glossy paint whose colour runs up the object (world z from lo to hi); `side` is the darker colour of faces that
    look away from the viewer, so the letters' thickness reads as one deep band"""
    m = bpy.data.materials.new("p")
    m.use_nodes = True
    N, K = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]
    geo, sep, mr, r = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeMapRange"), N.new("ShaderNodeValToRGB")
    K.new(geo.outputs["Position"], sep.inputs[0])
    K.new(sep.outputs["Z"], mr.inputs[0])
    mr.inputs[1].default_value, mr.inputs[2].default_value = lo, hi
    K.new(mr.outputs[0], r.inputs[0])
    e = r.color_ramp.elements
    e[0].position, e[0].color = stops[0][0], lin(stops[0][1])
    e[1].position, e[1].color = stops[-1][0], lin(stops[-1][1])
    for p, c in stops[1:-1]:
        e.new(p).color = lin(c)
    col = r.outputs[0]
    if side:
        nrm, face, mix = N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeMapRange"), N.new("ShaderNodeMix")
        K.new(geo.outputs["True Normal"], nrm.inputs[0])
        K.new(nrm.outputs["Y"], face.inputs[0])
        face.inputs[1].default_value, face.inputs[2].default_value = -.25, -.05
        mix.data_type = "RGBA"
        K.new(face.outputs[0], mix.inputs["Factor"])
        K.new(col, mix.inputs[6])
        mix.inputs[7].default_value = lin(side)
        col = mix.outputs[2]
        for name, on in (("Coat Weight", coat), ("Specular IOR Level", .5)):  # seen from the front the sides graze: gloss would mirror white
            v = N.new("ShaderNodeMapRange")
            K.new(face.outputs[0], v.inputs[0])
            v.inputs[3].default_value, v.inputs[4].default_value = on, 0
            K.new(v.outputs[0], b.inputs[name])
    K.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value, b.inputs["Coat Roughness"].default_value = rough, .06
    if not side:
        b.inputs["Coat Weight"].default_value = coat
    if bump:
        n, bp = N.new("ShaderNodeTexNoise"), N.new("ShaderNodeBump")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = 2.2, 1.0
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = bump, .1
        K.new(n.outputs[0], bp.inputs["Height"])
        K.new(bp.outputs[0], b.inputs["Normal"])
    return m


def word(text, size, y0, arch, depth, mat, gap=.0, tilt=5.0, grow=.05, wave=()):
    """letters one by one on an arch: each turned with the arch, the ones in the middle a little bigger"""
    glyphs = []
    for ch in text:
        if ch == " ":
            glyphs.append((None, size * .16))
            continue
        cu = bpy.data.curves.new("t", "FONT")
        cu.body, cu.font, cu.size = ch, bpy.data.fonts.load(str(FONT), check_existing=True), size
        cu.offset, cu.extrude, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = size * grow, depth, size * .05, 6, 14
        o = bpy.data.objects.new("L_" + ch, cu)
        S.collection.objects.link(o)
        bpy.context.view_layer.update()
        xs = [v[0] for v in o.bound_box]
        glyphs.append((o, max(xs) - min(xs)))
        o["x0"] = min(xs)
    W = sum(w for _, w in glyphs) + gap * (len(glyphs) - 1)
    x = -W / 2
    out = []
    for i, (o, w) in enumerate(glyphs):
        u = (x + w / 2) / (W / 2)
        if o:
            bpy.context.view_layer.objects.active = o
            for q in bpy.context.selected_objects:
                q.select_set(False)
            o.select_set(True)
            bpy.ops.object.convert(target="MESH")
            o = bpy.context.object
            for v in o.data.vertices:
                v.co.x -= o["x0"] + w / 2
            k = 1 + .10 * (1 - u * u) + (wave[i] if i < len(wave) else 0)
            o.scale = (k, k, 1)
            o.rotation_euler = (math.radians(90), 0, 0)
            o.rotation_euler.rotate_axis("Z", math.radians(-u * tilt))
            o.location = (x + w / 2, 0, y0 + arch * (1 - u * u) - (k - 1) * size * .32)
            for p in o.data.polygons:
                p.use_smooth = True
            md = o.modifiers.new("e", "EDGE_SPLIT")
            md.split_angle = math.radians(40)
            o.data.materials.clear()
            o.data.materials.append(mat)
            out.append(o)
        x += w + gap
    return out


def feather(L, w, mat, bend=.25, thick=.10):
    """one feather: a fat blade with a round tip, a raised spine and a slight curl, lying along +x"""
    n, m = 40, 10
    vs, fs = [], []
    for i in range(n + 1):
        t = 1 - (1 - i / n) ** 1.6  # rings close together near the tip, so it is round
        half = w * (.42 + .58 * math.sin(min(1, t * 1.7) * math.pi / 2)) * (math.sqrt(max(0, 1 - max(0, (t - .72) / .28) ** 2)) if t > .72 else 1)
        for j in range(m + 1):
            v = -1 + 2 * j / m
            vs.append((t * L, v * half - bend * L * t * t * .5, thick * (1 - v * v) * (1 - .6 * t) + .02 + .05 * (abs(v) < .1)))
    for i in range(n):
        for j in range(m):
            a = i * (m + 1) + j
            fs.append((a, a + 1, a + m + 2, a + m + 1))
    me = bpy.data.meshes.new("f")
    me.from_pydata(vs, [], fs)
    me.validate()
    o = bpy.data.objects.new("feather", me)
    S.collection.objects.link(o)
    so = o.modifiers.new("s", "SOLIDIFY")
    so.thickness, so.offset = .07, -1
    o.modifiers.new("r", "SUBSURF").render_levels = 1
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    return o


def wing(at, k=1.0):
    """a raised wing in three rows of feathers over a gold shoulder; built for the right side, the left is its mirror picture"""
    white = [paint([(0, (150, 200, 255)), (.45, (226, 241, 255)), (1, (255, 255, 255))], -1.0, 4.2, .38, .3)]
    tip = paint([(0, (96, 164, 255)), (.5, (170, 214, 255)), (1, (240, 249, 255))], -1.4, 4.6, .35, .4)
    gold = paint([(0, (255, 150, 20)), (.6, (255, 206, 50)), (1, (255, 240, 140))], -.5, 2.6, .2, .9)
    e = bpy.data.objects.new("wing", None)
    S.collection.objects.link(e)
    rows = [(9, 5.6, .56, -22, 66, .42, tip), (8, 3.9, .50, -20, 68, .2, white[0]), (6, 2.35, .42, -12, 70, -.02, white[0])]
    for r, (n, L, w, a0, a1, back, mt) in enumerate(rows):
        for i in range(n):
            t = i / (n - 1)
            a = a0 + (a1 - a0) * t
            ln = L * (.52 + .48 * math.sin((.16 + .84 * t) * math.pi / 2))
            f = feather(ln, w * (.85 + .2 * t), mt)
            f.rotation_euler = (math.radians(90), math.radians(-a), 0)
            f.location = (.55 * t, back + .035 * (n - i) - r * .12, .1 + 1.25 * t)
            f.parent = e
    for i in range(7):  # the gold leading edge: a run of shrinking knuckles from the shoulder up the arm
        t = i / 6
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=.5 - .22 * t, location=(-.1 + 1.05 * t, -.35 + .1 * t, .05 + 2.15 * t))
        o = bpy.context.object
        o.scale = (1, .7, 1.12)
        for p in o.data.polygons:
            p.use_smooth = True
        o.data.materials.append(gold)
        o.parent = e
    e.location, e.scale = at, (k,) * 3
    return e


def top(sky=((0, (70, 172, 255)), (.4, (138, 222, 255)), (.75, (238, 252, 255)), (1, (255, 255, 255)))):
    m = paint(sky, 1.35, 3.75, .16, 1, .0, (24, 74, 190))
    return word("FLY & SAVE", 2.5, 1.2, .62, .75, m, -.02, 9, .006)


def bottom():
    m = paint([(0, (255, 122, 10)), (.4, (255, 178, 24)), (.8, (255, 226, 60)), (1, (255, 246, 150))], -2.1, 1.35, .16, 1, .0, (190, 62, 6))
    return word("PETS!", 3.9, -2.0, .2, 1.0, m, .05, 5, -.002, (.02, 0, .0, .02, .06))


def cloth(rgb, rough=.6, glow=0.0):
    m = bpy.data.materials.new("c")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = lin(rgb), rough
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = lin(rgb), glow
    return m


def lump(balls, mat, voxel=.045, rounds=6):
    """balls (x, y, z, r) melted into one soft body"""
    import bmesh
    import numpy as np
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
    v, f = np.array([q.co for q in bm.verts]), np.array([[q.index for q in p.verts] for p in bm.faces])
    b = np.array(balls)
    me = bpy.data.meshes.new("lump")
    me.from_pydata((v[None] * b[:, None, 3:] + b[:, None, :3]).reshape(-1, 3).tolist(), [], (f[None] + len(v) * np.arange(len(b))[:, None, None]).reshape(-1, 3).tolist())
    o = bpy.data.objects.new("lump", me)
    S.collection.objects.link(o)
    rm = o.modifiers.new("r", "REMESH")
    rm.mode, rm.voxel_size, rm.use_smooth_shade = "VOXEL", voxel, True
    sm = o.modifiers.new("s", "SMOOTH")
    sm.factor, sm.iterations = .5, rounds
    me.materials.append(mat)
    return o


def snow(letters, deep, drop, seed=3):
    """snow as it lies on every letter: thick on what faces the sky, its edge hanging over the front in round tongues"""
    from mathutils.bvhtree import BVHTree
    rnd, balls, step = random.Random(seed), [], .07
    for n, o in enumerate(letters):
        m = o.matrix_world
        vs = [m @ v.co for v in o.data.vertices]
        tree = BVHTree.FromPolygons(vs, [p.vertices[:] for p in o.data.polygons])
        x0, x1, y0, y1 = min(v.x for v in vs), max(v.x for v in vs), min(v.y for v in vs), max(v.y for v in vs)
        ph = [rnd.uniform(0, 6.3) for _ in range(3)]
        for i in range(int((x1 - x0) / step) + 1):
            x = x0 + i * step
            front = None
            for j in range(int((y1 - y0) / .12) + 1):
                hit, nrm, _, _ = tree.ray_cast(Vector((x, y0 + .02 + j * .12, 20)), Vector((0, 0, -1)))
                if hit is None or nrm.z < .5 or hit.z < max(v.z for v in vs) - .45 * (max(v.z for v in vs) - min(v.z for v in vs)):
                    continue
                r = deep * (.85 + .25 * math.sin(x * 3.1 + ph[0])) * min(1, .55 + 1.6 * min(x - x0, x1 - x) / (x1 - x0) * 2)
                balls.append((x, hit.y, hit.z + r * .35, r))
                front = front or (hit, r)
            if front:
                hit, r = front
                long = drop * max(.15, .55 + .45 * math.sin(x * 4.3 + ph[1]) + .25 * math.sin(x * 9.1 + ph[2]))
                for k in range(int(long / .06) + 1):
                    q = k * .06 / max(long, .06)
                    balls.append((x, hit.y - .06, hit.z - k * .06, r * (.72 - .3 * q)))
    return lump(balls, paint([(0, (176, 208, 255)), (.35, (232, 242, 255)), (1, (255, 255, 255))], -1.2, 3.6, .55, .0))


def hat(at, lean, k):
    """the red hat: a soft cone that bends over and hangs, a fur brim and a ball"""
    red, fur = cloth((222, 30, 44), .55), cloth((250, 252, 255), .8, .08)
    e = bpy.data.objects.new("hat", None)
    S.collection.objects.link(e)
    spine = [(0, 0, 0, .98), (-.02, 0, .45, .93), (-.12, 0, .9, .78), (-.36, 0, 1.3, .6), (-.74, 0, 1.52, .43), (-1.14, 0, 1.46, .29), (-1.42, 0, 1.18, .18), (-1.54, 0, .86, .1)]
    vs, fs, sides = [], [], 40
    for i, (x, y, z, r) in enumerate(spine):
        a, b = spine[max(i - 1, 0)], spine[min(i + 1, len(spine) - 1)]
        t = Vector((b[0] - a[0], 0, b[2] - a[2])).normalized()
        u = Vector((t.z, 0, -t.x))
        for j in range(sides):
            g = 2 * math.pi * j / sides
            vs.append(Vector((x, y, z)) + u * r * math.cos(g) + Vector((0, 1, 0)) * r * math.sin(g))
    for i in range(len(spine) - 1):
        for j in range(sides):
            fs.append((i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j))
    me = bpy.data.meshes.new("cone")
    me.from_pydata(vs, [], fs)
    o = bpy.data.objects.new("cone", me)
    S.collection.objects.link(o)
    o.modifiers.new("r", "SUBSURF").render_levels = 2
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(red)
    rnd = random.Random(4)
    brim = lump([(1.02 * math.cos(g), 1.02 * math.sin(g), .02 + rnd.uniform(-.03, .03), rnd.uniform(.25, .31)) for g in [2 * math.pi * i / 26 for i in range(26)]], fur, .04, 3)
    ball = lump([(-1.56 + rnd.uniform(-.1, .1), rnd.uniform(-.1, .1), .66 + rnd.uniform(-.1, .1), .3) for _ in range(12)], fur, .04, 2)
    for q in (o, brim, ball):
        q.parent = e
    e.location, e.rotation_euler, e.scale = at, (math.radians(-8), math.radians(lean), 0), (k,) * 3


def winter():
    a, b = top(((0, (40, 132, 255)), (.5, (74, 188, 255)), (1, (126, 220, 255)))), bottom()  # no white in the letters: that is the snow's
    bpy.context.view_layer.update()
    snow(a[1:], .2, .34), snow(b, .27, .5, 8)  # the F wears the hat
    hat((-6.28, -.05, 3.0), -13, .84)


def lights():
    for at, size, en, col in [((-6, -13, 11), 7, 900, (1, .98, .94)), ((9, -10, 5), 5, 420, (1, 1, 1)), ((0, -8, -9), 9, 300, (1, .97, .92)), ((0, 9, 9), 8, 900, (1, .93, .8))]:
        bpy.ops.object.light_add(type="AREA", location=at)
        l = bpy.context.object
        l.data.size, l.data.energy, l.data.color = size, en, col
        l.rotation_euler = (Vector((0, 0, .5)) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    W = bpy.data.worlds.new("w")
    S.world, W.use_nodes = W, True
    N, K = W.node_tree.nodes, W.node_tree.links
    tc, sp, r = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeValToRGB")
    K.new(tc.outputs["Generated"], sp.inputs[0])
    K.new(sp.outputs["Z"], r.inputs[0])
    e = r.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0, lin((205, 215, 230)), .9, lin((255, 255, 255))
    e.new(.42).color = lin((238, 244, 255))
    K.new(r.outputs[0], N["Background"].inputs[0])
    N["Background"].inputs[1].default_value = .85


if WHAT == "all":
    top(), bottom()
    wing((4.6, 1.3, -.4), .94)
    w = wing((-4.6, 1.3, -.4), .94)
    w.scale.x *= -1
elif WHAT == "text":
    top(), bottom()
elif WHAT == "wing":
    wing((4.6, 1.3, -.4), .94)
else:
    globals()[WHAT]()
lights()
bpy.ops.object.camera_add(location=(0, -30, -3.2))
c = bpy.context.object
c.rotation_euler = (Vector((0, 0, .75)) - c.location).to_track_quat("-Z", "Y").to_euler()
c.data.lens = 50
S.camera, S.render.engine = c, "CYCLES"
try:
    pref = bpy.context.preferences.addons["cycles"].preferences
    pref.compute_device_type = "OPTIX"
    pref.get_devices()
    for d in pref.devices:
        d.use = True
    S.cycles.device = "GPU"
except Exception as ex:
    print("CPU", ex)
S.cycles.samples, S.cycles.use_denoising = SAMPLES, True
S.view_settings.view_transform, S.render.film_transparent = "Standard", True
S.render.resolution_x, S.render.resolution_y = 1920, 1080
S.render.filepath = str(pathlib.Path(OUT).resolve())
bpy.ops.render.render(write_still=True)
print("WROTE", WHAT)
