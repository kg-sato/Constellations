"""The solid things in the 13 pet-tier worlds (docs/FILM_PLAN.md, the tier table), modelled and rendered on a transparent
background in the look of the game's logo (tools/art/logo_v6.py: soft glossy sculpted shapes, light from the upper left).
tools/art/tier_paint.py paints the light, fire, water and sky, and packs both into the textures the game loads.
    blender -b --factory-startup -P tools/art/tier_props.py -- <out folder> [name ...]
Names: feather leaf tuft wave column rose wing bell wheel clock gear hands crystal shard splash gull branch puff (default: all)."""
import math
import pathlib
import random
import sys

import bpy
from mathutils import Matrix, Vector

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = pathlib.Path(ARGS[0]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
PI = math.pi


def lin(rgb):
    return [((v / 255) / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4) for v in rgb[:3]] + [1]


def reset(res, ortho, samples=72, turns=False, look=(0, 0, 0)):
    """an empty scene, an orthographic camera looking along +y at `look`, and the logo's light: a key from the upper left,
    a soft fill, a cool rim. Suns instead of lamps, so a strip that repeats is lit the same in every period. `turns`: the
    game spins this picture, so its light comes from the viewer and is the same all the way round."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene
    S.render.engine = "CYCLES"
    try:
        pref = bpy.context.preferences.addons["cycles"].preferences
        pref.compute_device_type = "OPTIX"
        pref.get_devices()
        for d in pref.devices:
            d.use = True
        S.cycles.device = "GPU"
    except Exception as ex:  # no OptiX: the CPU renders the same picture, slower
        print("CPU", ex)
    S.cycles.samples, S.cycles.use_denoising = samples, True
    S.view_settings.view_transform, S.render.film_transparent = "Standard", True
    S.render.resolution_x, S.render.resolution_y = res
    S.render.image_settings.color_mode = "RGBA"
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    S.collection.objects.link(cam)
    cam.data.type, cam.data.ortho_scale = "ORTHO", ortho
    cam.location = (look[0], look[1] - 40, look[2])
    cam.rotation_euler = (PI / 2, 0, 0)
    S.camera = cam
    key = (((0, 1, 0), 2.1, (1, .985, .95), 70), ((0, -1, 0), 1.0, (.86, .93, 1), 25)) if turns else (((.55, .9, -1.0), 3.1, (1, .985, .95), 14), ((-.9, .7, .15), .9, (.92, .96, 1), 40), ((.1, -1, -.35), 1.5, (.86, .93, 1), 25))
    for d, en, col, ang in key:
        l = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
        S.collection.objects.link(l)
        l.data.energy, l.data.color, l.data.angle = en, col, math.radians(ang)
        l.rotation_euler = Vector(d).to_track_quat("-Z", "Y").to_euler()
    W = bpy.data.worlds.new("w")
    S.world, W.use_nodes = W, True
    N, K = W.node_tree.nodes, W.node_tree.links
    tc, sp, r = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeValToRGB")
    K.new(tc.outputs["Generated"], sp.inputs[0])
    e = r.color_ramp.elements
    if turns:  # a ring of light round the viewer: faces square to the viewer stay deep, every edge round the picture shines
        mr = N.new("ShaderNodeMapRange")
        K.new(sp.outputs["Y"], mr.inputs[0])
        mr.inputs[1].default_value, mr.inputs[2].default_value = -1, 1
        K.new(mr.outputs[0], r.inputs[0])
        e[0].position, e[0].color, e[1].position, e[1].color = 0, lin((96, 90, 110)), 1, lin((60, 56, 90))
        for at, c in ((.05, (110, 104, 124)), (.10, (255, 255, 255)), (.22, (255, 255, 255)), (.34, (120, 110, 130))):
            e.new(at).color = lin(c)
    else:
        K.new(sp.outputs["Z"], r.inputs[0])
        e[0].position, e[0].color, e[1].position, e[1].color = 0, lin((120, 130, 160)), .95, lin((255, 255, 255))
        e.new(.5).color = lin((206, 218, 240))
    K.new(r.outputs[0], N["Background"].inputs[0])
    N["Background"].inputs[1].default_value = .7
    return S


def shot(name):
    bpy.context.scene.render.filepath = str(OUT / f"{name}.png")
    bpy.ops.render.render(write_still=True)
    print("WROTE", name, flush=True)


def paint(stops, axis="Z", lo=-1.0, hi=1.0, rough=.3, coat=.5, metal=0.0, glow=0.0, local=True, bump=None, spec=.5, sss=0.0):
    """a glossy paint whose colour runs along one axis of the object. bump: (kind, scale, strength, distortion)"""
    m = bpy.data.materials.new("p")
    m.use_nodes = True
    N, K = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]
    src, sep = N.new("ShaderNodeTexCoord" if local else "ShaderNodeNewGeometry"), N.new("ShaderNodeSeparateXYZ")
    K.new(src.outputs["Object" if local else "Position"], sep.inputs[0])
    mr, r = N.new("ShaderNodeMapRange"), N.new("ShaderNodeValToRGB")
    K.new(sep.outputs[axis], mr.inputs[0])
    mr.inputs[1].default_value, mr.inputs[2].default_value = lo, hi
    K.new(mr.outputs[0], r.inputs[0])
    e = r.color_ramp.elements
    e[0].position, e[0].color = stops[0][0], lin(stops[0][1])
    e[1].position, e[1].color = stops[-1][0], lin(stops[-1][1])
    for p, c in stops[1:-1]:
        e.new(p).color = lin(c)
    K.new(r.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value, b.inputs["Coat Weight"].default_value = rough, coat
    b.inputs["Coat Roughness"].default_value, b.inputs["Metallic"].default_value = .08, metal
    b.inputs["Specular IOR Level"].default_value = spec
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (.3, .3, .3)
    if glow:
        K.new(r.outputs[0], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = glow
    if bump:
        kind, scale, strength, dist = bump
        n = N.new("ShaderNodeTexNoise" if kind == "noise" else "ShaderNodeTexWave" if kind == "wave" else "ShaderNodeTexVoronoi")
        n.inputs["Scale"].default_value = scale
        if kind == "wave":
            n.inputs["Distortion"].default_value = dist
        if kind == "noise":
            n.inputs["Detail"].default_value = 4
        K.new(src.outputs["Object" if local else "Position"], n.inputs["Vector"])
        bp = N.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = strength, .05
        K.new(n.outputs[1 if kind == "wave" else 0], bp.inputs["Height"])
        K.new(bp.outputs[0], b.inputs["Normal"])
    return m


GOLD = [(0, (196, 92, 10)), (.35, (246, 168, 34)), (.7, (255, 214, 78)), (1, (255, 246, 178))]


def gold(lo=-1.0, hi=1.0, rough=.24, local=True, axis="Z", stops=None):
    return paint(stops or GOLD, axis, lo, hi, rough, .9, .35, .06, local)


def turngold(c=(255, 190, 52), rough=.26):
    """one gold all the way round, for the things the game spins"""
    return paint([(0, c), (1, c)], "Y", rough=rough, coat=.9, metal=.55, glow=.10, local=False)


def mesh(name, vs, fs, mat=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in vs], [], fs)
    me.validate()
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    for p in me.polygons:
        p.use_smooth = smooth
    if mat:
        me.materials.append(mat)
    return o


def mod(o, kind, **kw):
    m = o.modifiers.new("m", kind)
    for k, v in kw.items():
        setattr(m, k, v)
    return m


def prim(kind, mat, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), smooth=True, **kw):
    getattr(bpy.ops.mesh, "primitive_" + kind + "_add")(location=loc, rotation=rot, **kw)
    o = bpy.context.object
    o.scale = scale
    for p in o.data.polygons:
        p.use_smooth = smooth
    if mat:
        o.data.materials.append(mat)
    return o


def lathe(profile, mat, seg=96, axis="Z", loc=(0, 0, 0), flute=None):
    """a turned solid from (radius, height) points; flute(angle, k) -> radius factor for the shaft of a column"""
    vs, fs = [], []
    n = len(profile)
    for j in range(seg):
        a = 2 * PI * j / seg
        for i, (r, h) in enumerate(profile):
            rr = r * (flute(a, i / (n - 1)) if flute else 1)
            vs.append((rr * math.cos(a), rr * math.sin(a), h))
    for j in range(seg):
        for i in range(n - 1):
            a, b = j * n + i, ((j + 1) % seg) * n + i
            fs.append((a, b, b + 1, a + 1))
    o = mesh("lathe", vs, fs, mat)
    if axis == "Y":
        o.rotation_euler = (-PI / 2, 0, 0)  # height -> depth away from the camera
    o.location = loc
    mod(o, "EDGE_SPLIT", split_angle=math.radians(50))
    return o


def tube(pts, rad, mat, closed=False, taper=None, res=8, flat=None):
    """a rounded bar along points in the picture plane (x, z), y = depth; taper(k) -> radius factor"""
    cu = bpy.data.curves.new("c", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", rad, res, True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        x, z = p[0], p[1]
        y = p[2] if len(p) > 2 else 0
        sp.points[i].co = (x, y, z, 1)
        sp.points[i].radius = taper(i / max(1, len(pts) - 1)) if taper else 1
    sp.use_cyclic_u, sp.use_smooth = closed, True
    o = bpy.data.objects.new("tube", cu)
    bpy.context.scene.collection.objects.link(o)
    cu.materials.append(mat)
    if flat:
        o.scale = (1, flat, 1)
    return o


def plate(outline, mat, depth=.12, bevel=.05, y=0.0, seg=4):
    """a flat cut-out of an outline (x, z) with a round edge"""
    cu = bpy.data.curves.new("c", "CURVE")
    cu.dimensions, cu.fill_mode, cu.extrude, cu.bevel_depth, cu.bevel_resolution = "2D", "BOTH", depth, bevel, seg
    sp = cu.splines.new("POLY")
    sp.points.add(len(outline) - 1)
    for i, (x, z) in enumerate(outline):
        sp.points[i].co = (x, z, 0, 1)
    sp.use_cyclic_u = True
    o = bpy.data.objects.new("plate", cu)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler, o.location = (PI / 2, 0, 0), (0, y, 0)
    cu.materials.append(mat)
    return o


def group(objs):
    e = bpy.data.objects.new("g", None)
    bpy.context.scene.collection.objects.link(e)
    for o in objs:
        o.parent = e
    return e


# ---------------------------------------------------------------------------------------------------------------- props
def vane(L, w, mat, spine, notch=(), curl=.16, seed=1):
    """a real feather: a slim curved vane with a few splits in its edge, a pale shaft standing proud of it, down at the foot"""
    rnd = random.Random(seed)
    n, m = 160, 14
    vs, fs = [], []
    mid = lambda t: -curl * L * (t - .1) ** 2
    for i in range(n + 1):
        t = i / n
        half = w * (.30 + .70 * math.sin(min(1, t / .62) * PI / 2) ** 1.2) * max(0, 1 - max(0, (t - .58) / .42) ** 2.6) ** .55
        for j in range(m + 1):
            v = -1 + 2 * j / m
            cut = 1.0
            for (nt, side, deep, wide) in notch:
                if (v > 0) == (side > 0):
                    d = (t - nt - abs(v) * .05) / wide
                    if abs(d) < 1:
                        cut = min(cut, 1 - deep * (1 - abs(d)) ** .8 * abs(v) ** 1.5)
            side = 1.0 if v > 0 else .74
            vs.append((t * L + abs(v) * half * .42, v * half * cut * side + mid(t), .22 * w * (1 - v * v) - .10 * w * abs(v)))
    for i in range(n):
        for j in range(m):
            a = i * (m + 1) + j
            fs.append((a, a + 1, a + m + 2, a + m + 1))
    o = mesh("vane", vs, fs, mat)
    mod(o, "SOLIDIFY", thickness=.05 * w, offset=-1)
    parts = [o]

    def line(pts, rad, mt, taper):
        cu = bpy.data.curves.new("s", "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", rad, 5
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            sp.points[i].co = (*p, 1)
            sp.points[i].radius = taper(i / (len(pts) - 1))
        q = bpy.data.objects.new("line", cu)
        bpy.context.scene.collection.objects.link(q)
        cu.materials.append(mt)
        parts.append(q)
    line([((-.16 + 1.10 * i / 40) * L, mid(-.16 + 1.10 * i / 40), .24 * w) for i in range(41)], .07 * w, spine, lambda k: 1.2 - k)
    for i in range(16):  # the down
        s, t = (1 if i % 2 else -1), .01 + .13 * (i // 2) / 8
        ln, bend = w * rnd.uniform(.7, 1.15), rnd.uniform(.5, 1.1)
        line([(t * L + ln * (q / 8) * .75 - .25 * ln * bend * (q / 8) ** 2, mid(t) + s * ln * (q / 8) * .75, .12 * w + .1 * w * math.sin(q)) for q in range(9)], .06 * w, mat, lambda k: 1 - .7 * k)
    return group(parts)


def feather():
    """eight poses of one white feather rocking from side to side: the game steps through them as it swings"""
    for f in range(8):
        reset((384, 384), 3.0, 64)
        white = paint([(0, (150, 178, 226)), (.35, (206, 222, 250)), (1, (244, 249, 255))], "X", 0, 2.5, .5, .15, bump=("wave", 14, .3, .8))
        g = vane(2.35, .32, white, paint([(0, (255, 226, 176)), (1, (255, 246, 224))], "X", -.3, 2.4, .35, .5),
                 ((.34, 1, .5, .035), (.55, -1, .55, .035), (.73, 1, .42, .03)))
        roll = math.radians(-58 + 116 * f / 7)
        g.matrix_world = Matrix.Rotation(math.radians(-22), 4, "Y") @ Matrix.Rotation(roll, 4, "X") @ Matrix.Rotation(PI / 2, 4, "X") @ Matrix.Translation((-1.0, .14, 0))
        shot(f"feather_{f}")


def leaf_shape(L, w, mat, rib, curl):
    n, m = 40, 14
    vs, fs = [], []
    for i in range(n + 1):
        t = i / n
        half = w * math.sin(PI * t ** .78) ** .9 * (1 - .15 * t) + .001
        for j in range(m + 1):
            v = -1 + 2 * j / m
            vein = .012 * math.cos((t * 9 - abs(v) * 2.2) * 2 * PI) * (1 - abs(v)) * w / .5
            vs.append((t * L, v * half, .30 * w * abs(v) ** 1.3 + curl * L * math.sin(PI * t) * .5 + vein))
    for i in range(n):
        for j in range(m):
            a = i * (m + 1) + j
            fs.append((a, a + 1, a + m + 2, a + m + 1))
    o = mesh("leaf", vs, fs, mat)
    mod(o, "SOLIDIFY", thickness=.035, offset=0)
    cu = bpy.data.curves.new("s", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", .035, 5
    sp = cu.splines.new("POLY")
    sp.points.add(24)
    for i in range(25):
        t = -.22 + 1.16 * i / 24
        z = curl * L * math.sin(PI * max(0, t)) * .5 + .03
        sp.points[i].co = (t * L, .10 * min(0, t) * L, z, 1)
        sp.points[i].radius = 1.4 - 1.2 * i / 24
    s = bpy.data.objects.new("rib", cu)
    bpy.context.scene.collection.objects.link(s)
    cu.materials.append(rib)
    return group([o, s])


def leaf():
    """two leaves, each turning once over its length in eight poses"""
    for kind, (stops, ribc) in enumerate((([(0, (24, 128, 36)), (.5, (72, 200, 58)), (1, (186, 244, 92))], (214, 255, 150)), ([(0, (150, 140, 16)), (.5, (222, 206, 44)), (1, (255, 244, 130))], (255, 252, 200)))):
        for f in range(8):
            reset((256, 256), 2.75, 56)
            mt = paint(stops, "X", 0, 2, .32, .6, bump=("wave", 5, .2, .6), sss=.1)
            g = leaf_shape(2.0, .62, mt, paint([(0, ribc), (1, ribc)], rough=.4), .22 if kind == 0 else -.12)
            a = 2 * PI * (f + .35) / 8
            g.matrix_world = Matrix.Rotation(math.radians(-28 + 14 * math.sin(a)), 4, "Y") @ Matrix.Rotation(a, 4, "X") @ Matrix.Rotation(PI / 2, 4, "X") @ Matrix.Translation((-.95, 0, 0))
            shot(f"leaf{kind}_{f}")


def blade(h, w, lean, mat, y, x0, seed):
    n = 18
    vs, fs = [], []
    rnd = random.Random(seed)
    curl = lean * h
    for i in range(n + 1):
        t = i / n
        half = w * (1 - t ** 1.7) + .004
        cx, cz = x0 + curl * t ** 1.9, h * (t - .18 * abs(lean) * t ** 3)
        for j, (sx, sy) in enumerate(((-1, 0), (0, -.55), (1, 0))):
            vs.append((cx + sx * half, y + sy * half, cz))
    for i in range(n):
        for j in range(2):
            a = i * 3 + j
            fs.append((a, a + 1, a + 4, a + 3))
    o = mesh("blade", vs, fs, mat)
    mod(o, "SOLIDIFY", thickness=.03, offset=0)
    return o


def tuft():
    """grass tufts: the foot of the tuft sits in the middle of the picture, so the game can swing it about its foot"""
    for k in range(3):
        reset((512, 512), 4.0, 64)
        rnd = random.Random(40 + k)
        mats = [paint([(0, (8, 74, 24)), (.4, (34, 150, 44)), (.8, (120, 224, 62)), (1, (214, 255, 120))], "Z", 0, 1.7, .4, .45, local=False),
                paint([(0, (6, 60, 22)), (.5, (22, 124, 40)), (1, (92, 200, 58))], "Z", 0, 1.7, .45, .3, local=False)]
        n = (13, 11, 15)[k]
        for i in range(n):
            u = -1 + 2 * (i + .5) / n
            h = (1.75 - .75 * abs(u) ** 1.4) * rnd.uniform(.72, 1.05)
            blade(h, rnd.uniform(.10, .15), u * .62 + rnd.uniform(-.14, .14), mats[i % 3 == 1], rnd.uniform(-.3, .35), u * .62, i)
        if k == 1:  # one small white flower with a gold eye
            st = paint([(0, (22, 120, 40)), (1, (92, 200, 58))], "Z", 0, 1.6, local=False)
            tube([(.1, 0), (.18, .8), (.32, 1.42)], .03, st)
            for a in range(6):
                q = prim("uv_sphere", paint([(0, (255, 255, 255)), (1, (240, 246, 255))], rough=.4), (.32 + .19 * math.cos(a * PI / 3), -.05, 1.44 + .19 * math.sin(a * PI / 3)), (.13, .05, .13), radius=1)
            prim("uv_sphere", gold(1.3, 1.6, local=False), (.32, -.12, 1.44), (.10, .07, .10), radius=1)
        shot(f"tuft{k}")


def through(ps, step=10):
    """a smooth line through points (Catmull-Rom)"""
    out = []
    for i in range(len(ps) - 1):
        p0, p1, p2, p3 = ps[max(0, i - 1)], ps[i], ps[i + 1], ps[min(len(ps) - 1, i + 2)]
        for q in range(step):
            t = q / step
            out.append(tuple(.5 * (2 * p1[k] + (p2[k] - p0[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t + (3 * p1[k] - p0[k] - 3 * p2[k] + p3[k]) * t ** 3) for k in (0, 1)))
    return out + [ps[-1]]


def wave():
    """two strips of breaking waves that repeat every half picture: a curling crest with a foam lip over a deep blue body"""
    P = 4.0
    back = [(-2.0, -.40), (-1.3, -.30), (-.6, .10), (.0, .66), (.42, 1.08), (.80, 1.30)]
    lip = [(.80, 1.30), (1.16, 1.32), (1.50, 1.10), (1.68, .74), (1.64, .40)]
    under = [(1.64, .40), (1.50, .66), (1.26, .82), (.98, .80), (.74, .60), (.66, .30), (.80, .00), (1.12, -.24), (1.55, -.37), (2.0, -.40)]
    for k, (tall, col) in enumerate(((1.0, [(0, (4, 34, 112)), (.42, (10, 88, 200)), (.78, (50, 176, 248)), (1, (190, 244, 255))]),
                                     (.66, [(0, (10, 58, 146)), (.5, (30, 120, 222)), (.85, (104, 202, 255)), (1, (214, 250, 255))]))):
        reset((1024, 420), 2 * P, 80, look=(0, 0, .08))
        sc = lambda ps: [(x, z * tall) for x, z in ps]
        b, l, u = through(sc(back)), through(sc(lip)), through(sc(under))
        body = paint(col, "Z", -1.2 * tall, 1.35 * tall, .16, .9, local=False, glow=.12)
        deep = paint([(0, (4, 40, 120)), (1, (24, 120, 214))], "Z", -.4 * tall, 1.0 * tall, .3, .6, local=False)
        foam = paint([(0, (190, 226, 255)), (1, (255, 255, 255))], "Z", -.5, 1.4 * tall, .55, .1, local=False, glow=.2)
        ln = paint([(0, (110, 204, 255)), (1, (220, 250, 255))], "Z", -.5, 1.2, .3, .4, local=False, glow=.3)
        rnd = random.Random(5 + k)
        spots = []
        for i in range(30):  # foam along the lip, thickest at its point, with fingers running back up the crest
            x, z = (b[-14:] + l)[min(int(i / 29 * (13 + len(l))), 13 + len(l) - 1)]
            q = i / 29
            spots.append((x + rnd.uniform(-.04, .05), z + rnd.uniform(-.03, .05), (.055 + .115 * q ** 1.3) * rnd.uniform(.8, 1.15) * (.55 + .45 * tall)))
        for i in range(8):  # the splash where the lip comes down, and drops thrown ahead
            spots.append((1.62 + rnd.uniform(-.22, .30), tall * (.36 + rnd.uniform(-.16, .10)), rnd.uniform(.06, .15) * (.5 + .5 * tall)))
            spots.append((1.55 + rnd.uniform(-.1, .75), tall * rnd.uniform(.5, 1.45), rnd.uniform(.022, .05)))
        for i in range(26):  # the foam it throws up: a heap under the lip that thins out ahead of the wave
            x = 1.56 + rnd.gauss(0, .26)
            heap = math.exp(-((x - 1.52) / .20) ** 2)
            spots.append((x, tall * -.38 + .03 + rnd.uniform(0, .26) * heap * tall, (.035 + .075 * heap) * rnd.uniform(.7, 1.25)))
        for c in range(-2, 3):
            plate([(x + c * P, z) for x, z in b[:-1] + l[:-1] + u] + [(2.0 + c * P, -3.4), (-2.0 + c * P, -3.4)], body, .45, .06, 0)
            mouth = through(sc([(1.62, .52), (1.40, .34), (1.28, .10), (1.34, -.16), (1.62, -.42)]))  # the open side of the barrel
            plate([(x + c * P, z) for x, z in [(.2, .2 * tall), (.6, 1.0 * tall), (1.2, 1.12 * tall)] + mouth + [(1.6, -.5 * tall), (.2, -.5 * tall)]], deep, .02, 0, 1.2)
            for x, z, r in spots:
                prim("ico_sphere", foam, (x + c * P, -.50, z), (r, r * .8, r), subdivisions=3, radius=1)
            for off, a0, a1, w in ((.20, .24, .90, .032), (.44, .36, .82, .024), (.74, .46, .74, .017)):
                seg = [b[int((len(b) - 1) * (a0 + (a1 - a0) * q / 24))] for q in range(25)]
                tube([(x + off * .35 + c * P, z - off * tall, -.56) for x, z in seg], w * 1.4, ln, taper=lambda q: math.sin(PI * min(max(q, .02), .98)) ** .6)
        shot(f"wave{k}")


def column():
    """a marble column: fluted shaft, scrolled capital, gold on the mouldings"""
    reset((416, 1024), 8.0, 96)
    marble = paint([(0, (216, 196, 172)), (.5, (250, 240, 224)), (1, (255, 252, 244))], "Z", -3.8, 3.8, .3, .45, local=False, bump=("noise", 1.6, .12, 0))
    gd = gold(-.5, .5, local=False)
    g2 = paint(GOLD, "X", -1.2, 1.2, .24, .9, .35, .06, False)
    fl = lambda a, k: 1 - .085 * abs(math.cos(a * 10)) ** .55
    prof = [(.74 + .10 * math.sin(PI * (.15 + .75 * (1 - i / 40))), -2.75 + 5.15 * i / 40) for i in range(41)]
    lathe(prof, marble, 240, flute=fl)
    ring = lambda z, r, h, mt: lathe([(r - h * .55, z - h), (r - h * .1, z - h * .8), (r, z), (r - h * .1, z + h * .8), (r - h * .55, z + h)], mt)
    for z, r, h, mt in ((-2.82, .98, .13, g2), (-3.06, 1.10, .15, marble), (2.44, .84, .08, g2)):
        ring(z, r, h, mt)
    prim("cube", marble, (0, 0, -3.42), (1.24, 1.24, .22), size=1).scale = (2.5, 2.5, .44)
    mod(bpy.context.object, "BEVEL", width=.06, segments=4)
    lathe([(.74, 2.5), (.86, 2.62), (1.0, 2.86), (1.04, 3.0)], marble)
    for s in (-1, 1):  # the scrolls
        pts = []
        for i in range(90):
            a = i / 89 * PI * 4.4
            r = .47 * (1 - i / 89) ** .85 + .045
            pts.append((s * (.98 + r * math.cos(PI / 2 - a) * 1.0), 2.80 + r * math.sin(PI / 2 - a), -1.02))
        tube(pts, .085, g2, taper=lambda q: 1.1 - .55 * q)
        o = lathe([(.0, -.05), (.47, -.05), (.52, 0), (.52, .9), (0, .9)], marble, 64, "Y", (s * .98, -.95 + .9, 2.80))
        prim("uv_sphere", g2, (s * .98, -1.06, 2.80), (.11, .08, .11), radius=1)
    tube([(-.98, 3.27, -1.02), (0, 3.24, -1.05), (.98, 3.27, -1.02)], .085, g2)
    prim("cube", marble, (0, 0, 3.12), size=1).scale = (2.0, 1.9, .5)
    prim("cube", marble, (0, 0, 3.55), size=1).scale = (2.9, 2.6, .34)
    mod(bpy.context.object, "BEVEL", width=.07, segments=4)
    shot("column")


def petal_outline(r0, r1, w, n=26):
    """a pointed church-window petal from radius r0 to r1 along +x"""
    a, b = [], []
    for i in range(n + 1):
        t = i / n
        x = r0 + (r1 - r0) * t
        h = w * math.sin(min(1, t * 1.35) * PI / 2) ** .8 * (math.sqrt(max(0, 1 - max(0, (t - .62) / .38) ** 2)))
        a.append((x, h))
        b.append((x, -h))
    return a + b[::-1][1:-1]


def rot2(pts, a):
    c, s = math.cos(a), math.sin(a)
    return [(x * c - z * s, x * s + z * c) for x, z in pts]


def rose():
    """a rose window: gold tracery, glass lit from behind"""
    reset((768, 768), 4.3, 96, True)
    gd = turngold()

    def glass(c0, c1):
        m = bpy.data.materials.new("glass")
        m.use_nodes = True
        N, K = m.node_tree.nodes, m.node_tree.links
        b = N["Principled BSDF"]
        geo, n1, vo, r, mul = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeTexNoise"), N.new("ShaderNodeTexVoronoi"), N.new("ShaderNodeValToRGB"), N.new("ShaderNodeMath")
        n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = 2.4, 3
        vo.inputs["Scale"].default_value = 7
        K.new(geo.outputs["Position"], n1.inputs["Vector"])
        K.new(geo.outputs["Position"], vo.inputs["Vector"])
        K.new(n1.outputs[0], r.inputs[0])
        e = r.color_ramp.elements
        e[0].position, e[0].color, e[1].position, e[1].color = .3, lin(c0), .72, lin(c1)
        K.new(r.outputs[0], b.inputs["Base Color"])
        K.new(r.outputs[0], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = .42
        b.inputs["Roughness"].default_value, b.inputs["Coat Weight"].default_value = .12, .6
        bp = N.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = .35
        K.new(vo.outputs[0], bp.inputs["Height"])
        K.new(bp.outputs[0], b.inputs["Normal"])
        return m
    ivory, sky, rosec, amber = glass((255, 206, 110), (255, 244, 196)), glass((40, 110, 236), (140, 200, 255)), glass((236, 60, 110), (255, 150, 170)), glass((255, 140, 20), (255, 200, 80))
    circ = lambda R, n=120: [(R * math.cos(2 * PI * i / n), R * math.sin(2 * PI * i / n)) for i in range(n)]
    for i in range(12):
        a = 2 * PI * i / 12
        ol = rot2(petal_outline(.62, 1.56, .235), a)
        plate(ol, (ivory, sky)[i % 2], .02, 0, .06)
        tube(ol, .038, gd, True)
        inner = rot2(petal_outline(.78, 1.36, .115), a)
        plate(inner, (rosec, ivory)[i % 2], .02, 0, .03)
        tube(inner, .018, gd, True)
        b = a + PI / 12
        c = [(1.555 * math.cos(b) + .135 * math.cos(2 * PI * q / 28), 1.555 * math.sin(b) + .135 * math.sin(2 * PI * q / 28)) for q in range(28)]
        plate(c, amber, .02, 0, .04)
        tube(c, .028, gd, True)
        prim("uv_sphere", gd, (1.90 * math.cos(b), -.08, 1.90 * math.sin(b)), (.055, .055, .055), radius=1)
        d = rot2(petal_outline(.24, .55, .085), b)
        plate(d, (sky, rosec)[i % 2], .02, 0, .05)
        tube(d, .016, gd, True)
    for R, w in ((.60, .045), (1.735, .05), (1.90, .085), (2.03, .035)):
        tube(circ(R), w, gd, True, flat=1.2)
    plate(circ(.21), amber, .02, 0, .03)
    tube(circ(.215), .04, gd, True)
    for i in range(6):
        a = 2 * PI * i / 6
        tube([(0, 0), (.2 * math.cos(a), .2 * math.sin(a))], .018, gd)
    prim("uv_sphere", gd, (0, -.08, 0), (.075, .06, .075), radius=1)
    # the glass shows through: a ring of plain light behind the tracery between the petals
    shot("rose")


def quill(L, w, mat, bend, seed=0):
    """one flight feather lying along +x: a long soft-tipped blade with a raised shaft"""
    n, m = 46, 10
    vs, fs = [], []
    for i in range(n + 1):
        t = 1 - (1 - i / n) ** 1.5
        half = w * (.46 + .54 * math.sin(min(1, t * 1.6) * PI / 2)) * (math.sqrt(max(0, 1 - max(0, (t - .74) / .26) ** 2)) if t > .74 else 1)
        for j in range(m + 1):
            v = -1 + 2 * j / m
            vs.append((t * L, v * half - bend * L * t * t * .5, .16 * w * (1 - v * v) + (.05 if abs(v) < .1 else 0) * w * 2))
    for i in range(n):
        for j in range(m):
            a = i * (m + 1) + j
            fs.append((a, a + 1, a + m + 2, a + m + 1))
    o = mesh("quill", vs, fs, mat)
    mod(o, "SOLIDIFY", thickness=.05, offset=-1)
    return o


def wing():
    """an angel's right wing, spread: the shoulder is at the middle of the picture's left edge, so the game can beat it"""
    reset((768, 768), 9.4, 96, look=(4.55, 0, 1.35))
    far = paint([(0, (150, 184, 236)), (.4, (214, 230, 255)), (1, (255, 255, 255))], "X", 0, 5.4, .42, .3, sss=.1)
    mid = paint([(0, (176, 200, 242)), (.5, (238, 245, 255)), (1, (255, 255, 255))], "X", 0, 3.2, .42, .3, sss=.1)
    near = paint([(0, (255, 226, 170)), (.45, (255, 248, 232)), (1, (255, 255, 255))], "X", 0, 1.8, .42, .3, sss=.1)
    gd = gold(-.4, 3.6, local=False)

    def arm(t):  # the bone of the wing: out and up from the shoulder, over the wrist
        return Vector((.15 + 2.55 * t, 0, .1 + 3.0 * math.sin(min(1, t * 1.02) * PI * .52) - .10 * t))
    for r, (n, L0, L1, w, a0, a1, y, mt) in enumerate(((13, 2.7, 5.0, .46, -54, 28, .5, far), (11, 1.9, 3.1, .42, -50, 34, .2, mid), (9, 1.0, 1.75, .36, -46, 42, -.08, near))):
        for i in range(n):
            t = i / (n - 1)
            f = quill(L0 + (L1 - L0) * math.sin(t * PI * .56), w, mt, .22 * (1 - t) + .04)
            f.rotation_euler = (PI / 2, math.radians(-(a0 + (a1 - a0) * t ** 1.15)), 0)
            f.location = arm(t * .98) + Vector((0, y + .035 * (n - i), 0))
    pts = [arm(i / 24) for i in range(25)]
    tube([(p.x, p.z, -.42) for p in pts], .24, near, taper=lambda k: (1.1 - .55 * k) * max(0, 1 - k ** 9) ** .5)
    tube([(p.x, p.z + .05, -.60) for p in pts], .085, gd, taper=lambda k: (1.2 - .7 * k) * max(0, 1 - k ** 7) ** .5)
    shot("wing")


def bell():
    """a gold temple bell; its ring is at the middle of the picture, so the game swings it from the ring"""
    reset((512, 512), 6.2, 96)
    gd = gold(-2.9, 0, .2, local=False)
    dk = paint([(0, (150, 70, 6)), (1, (226, 138, 20))], "Z", -2.8, -.2, .3, .6, .4, local=False)
    lathe([(.0, -.42), (.30, -.46), (.52, -.62), (.66, -.95), (.74, -1.4), (.86, -1.85), (1.10, -2.2), (1.22, -2.38), (1.20, -2.5), (1.0, -2.46), (.6, -2.3)], gd)
    for z, r in ((-1.02, .70), (-2.02, .985)):
        lathe([(r - .05, z - .06), (r + .045, z), (r - .05, z + .06)], dk)
    prim("uv_sphere", dk, (0, 0, -2.56), (.24, .24, .24), radius=1)
    prim("torus", gd, (0, 0, -.22), rot=(PI / 2, 0, 0), major_radius=.22, minor_radius=.075, major_segments=48)
    bow = paint([(0, (206, 220, 250)), (.5, (244, 248, 255)), (1, (255, 255, 255))], "Z", -.9, .3, .35, .5, local=False)
    for s in (-1, 1):  # a white ribbon tied at the ring
        prim("torus", bow, (s * .44, -.24, -.30), (1.0, .55, .62), (PI / 2, 0, 0), major_radius=.32, minor_radius=.13, major_segments=48)
        tube([(s * .08, -.32, -.34), (s * .40, -.72, -.42), (s * .62, -1.10, -.36)], .11, bow, flat=.6, taper=lambda k: 1 - .35 * k)
    prim("uv_sphere", bow, (0, -.36, -.32), (.17, .14, .17), radius=1)
    shot("bell")


def wheel():
    """the sun chariot's wheel: a gold rim with a red band and studs, eight turned spokes, a sun on the hub"""
    reset((768, 768), 4.5, 96, True)
    gd = turngold()
    red = paint([(0, (226, 52, 14)), (1, (226, 52, 14))], rough=.25, coat=.9, glow=.15)
    ring = lambda r0, r1, y0, y1, mt, b=.04: lathe([(r0, y0 + b), (r0 + b, y0), (r1 - b, y0), (r1, y0 + b), (r1, y1), (r0, y1), (r0, y0 + b)], mt, 160, "Y")
    ring(1.52, 1.98, -.22, .2, gd)
    ring(1.64, 1.86, -.27, .0, red, .03)
    for i in range(16):
        a = 2 * PI * (i + .5) / 16
        prim("uv_sphere", gd, (1.75 * math.cos(a), -.27, 1.75 * math.sin(a)), (.075, .06, .075), radius=1)
    for i in range(8):
        a = 2 * PI * i / 8
        o = lathe([(.10, .30), (.17, .42), (.10, .52), (.115, .70), (.17, .98), (.10, 1.22), (.17, 1.34), (.12, 1.44), (.13, 1.60)], gd, 40)
        o.rotation_euler = (0, a, 0)
    lathe([(.0, -.46), (.12, -.44), (.20, -.36), (.30, -.34), (.40, -.26), (.44, -.1), (.44, .2)], gd, 72, "Y")
    ring(.30, .52, -.24, .15, red, .03)
    for i in range(12):  # the sun's points round the hub
        a = 2 * PI * i / 12
        L = .74 if i % 2 == 0 else .62
        ol = rot2([(.44, .085), (L, 0), (.44, -.085)], a)
        plate(ol, gd, .03, .02, -.20)
    shot("wheel")


def clock():
    """the ring of Eternal: gold Roman numerals standing on a crimson band between two beaded gold rings"""
    reset((1024, 1024), 4.4, 96, True)
    gd = turngold()
    red = paint([(0, (118, 4, 22)), (1, (118, 4, 22))], rough=.36, coat=.2, glow=.03, spec=.25)
    ring = lambda r0, r1, y0, y1, mt, b=.03: lathe([(r0, y0 + b), (r0 + b, y0), (r1 - b, y0), (r1, y0 + b), (r1, y1), (r0, y1), (r0, y0 + b)], mt, 200, "Y")
    ring(1.42, 2.0, -.06, .1, red)
    ring(1.98, 2.12, -.16, .1, gd, .05)
    ring(1.34, 1.44, -.16, .1, gd, .04)
    fnt = bpy.data.fonts.load(r"C:\Windows\Fonts\timesbd.ttf")
    for i, tx in enumerate("XII I II III IV V VI VII VIII IX X XI".split()):
        cu = bpy.data.curves.new("t", "FONT")
        cu.body, cu.font, cu.size, cu.extrude, cu.bevel_depth, cu.bevel_resolution, cu.offset = tx, fnt, .52, .06, .018, 4, .012
        cu.align_x, cu.align_y, cu.space_character = "CENTER", "CENTER", .92
        o = bpy.data.objects.new("n", cu)
        bpy.context.scene.collection.objects.link(o)
        cu.materials.append(gd)
        a = PI / 2 - 2 * PI * i / 12
        o.matrix_world = Matrix.Translation((1.71 * math.cos(a), -.12, 1.71 * math.sin(a))) @ Matrix.Rotation(-(a - PI / 2), 4, "Y") @ Matrix.Rotation(PI / 2, 4, "X") @ Matrix.Diagonal((.80 if len(tx) > 3 else 1, 1, 1, 1))
    for i in range(60):
        a = 2 * PI * i / 60
        if i % 5 == 0:
            prim("uv_sphere", gd, (2.05 * math.cos(a), -.18, 2.05 * math.sin(a)), (.05, .05, .05), radius=1)
        else:
            prim("uv_sphere", gd, (2.05 * math.cos(a), -.17, 2.05 * math.sin(a)), (.022, .022, .022), radius=1, segments=12, ring_count=8)
    for i in range(12):
        a = 2 * PI * (i + .5) / 12
        prim("cube", gd, (1.71 * math.cos(a), -.08, 1.71 * math.sin(a)), rot=(0, -a + PI / 4, 0), size=1).scale = (.055, .05, .055)
    shot("clock")


def gear():
    """a gold gear ring with a flower of arches inside it, seen through"""
    reset((640, 640), 4.5, 80, True)
    gd = turngold((232, 132, 62))
    n = 24
    ol = []
    for i in range(n):
        a = 2 * PI * i / n
        d = 2 * PI / n
        for da, r in ((-.30, 1.72), (-.20, 1.98), (.20, 1.98), (.30, 1.72), (.5, 1.70)):
            ol.append((r * math.cos(a + da * d), r * math.sin(a + da * d)))
    cu = bpy.data.curves.new("c", "CURVE")
    cu.dimensions, cu.fill_mode, cu.extrude, cu.bevel_depth, cu.bevel_resolution = "2D", "BOTH", .1, .035, 4
    for pts in (ol, [(1.42 * math.cos(-2 * PI * i / 120), 1.42 * math.sin(-2 * PI * i / 120)) for i in range(120)]):
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for i, (x, z) in enumerate(pts):
            sp.points[i].co = (x, z, 0, 1)
        sp.use_cyclic_u = True
    o = bpy.data.objects.new("gear", cu)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = (PI / 2, 0, 0)
    cu.materials.append(gd)
    circ = lambda R, m=96: [(R * math.cos(2 * PI * i / m), R * math.sin(2 * PI * i / m)) for i in range(m)]
    tube(circ(1.56), .05, gd, True)
    for i in range(6):
        a = 2 * PI * i / 6
        tube([(.42 * math.cos(a), .42 * math.sin(a)), (1.44 * math.cos(a), 1.44 * math.sin(a))], .07, gd, taper=lambda k: .8 + .6 * abs(k - .5))
        c = [(.93 * math.cos(a + PI / 6) + .40 * math.cos(2 * PI * q / 48), .93 * math.sin(a + PI / 6) + .40 * math.sin(2 * PI * q / 48)) for q in range(48)]
        tube(c, .045, gd, True)
    tube(circ(.42), .075, gd, True)
    shot("gear")


def hands():
    """the two clock hands, each with its pivot in the middle of the picture"""
    for name, L, w in (("hand_hour", 1.35, 1.0), ("hand_minute", 1.92, .74)):
        reset((640, 640), 4.2, 80, True)
        gd = turngold((255, 206, 90))
        dk = paint([(0, (190, 20, 44)), (1, (190, 20, 44))], rough=.28, coat=.9, glow=.12)
        sp = [(0, .0)]
        body = [(-.07 * w, 0), (-.05 * w, L * .52), (-.20 * w, L * .60), (-.24 * w, L * .70), (-.13 * w, L * .82), (-.045 * w, L * .88), (0, L), (.045 * w, L * .88), (.13 * w, L * .82), (.24 * w, L * .70), (.20 * w, L * .60), (.05 * w, L * .52), (.07 * w, 0)]
        tail = [(.07 * w, 0), (.10 * w, -L * .20), (.0, -L * .30), (-.10 * w, -L * .20), (-.07 * w, 0)]
        plate(body, gd, .05, .035, -.1)
        plate(tail, gd, .05, .035, -.1)
        plate([(0, L * .64), (.09 * w, L * .72), (0, L * .82), (-.09 * w, L * .72)], dk, .03, .02, -.2)
        lathe([(0, -.32), (.10, -.31), (.17, -.24), (.19, -.1), (.19, .05)], gd, 64, "Y")
        prim("uv_sphere", dk, (0, -.30, 0), (.085, .06, .085), radius=1)
        shot(name)


def rainbow(lo=.0, sat=.55, val=1.0, glow=.35, rough=.08):
    """crystal: its colour turns with the way each facet faces, with white on the edges"""
    m = bpy.data.materials.new("crystal")
    m.use_nodes = True
    N, K = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]
    geo, sep, add, hsv = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeMath"), N.new("ShaderNodeCombineColor")
    hsv.mode = "HSV"
    K.new(geo.outputs["True Normal"], sep.inputs[0])
    mul, mul2, pos = N.new("ShaderNodeMath"), N.new("ShaderNodeMath"), N.new("ShaderNodeSeparateXYZ")
    mul.operation, mul2.operation = "MULTIPLY", "MULTIPLY"
    K.new(sep.outputs["X"], mul.inputs[0])
    mul.inputs[1].default_value = .42
    K.new(geo.outputs["Position"], pos.inputs[0])
    K.new(pos.outputs["Z"], mul2.inputs[0])
    mul2.inputs[1].default_value = .16
    K.new(mul.outputs[0], add.inputs[0])
    K.new(mul2.outputs[0], add.inputs[1])
    add2 = N.new("ShaderNodeMath")
    K.new(add.outputs[0], add2.inputs[0])
    add2.inputs[1].default_value = lo + .5
    fr = N.new("ShaderNodeMath")
    fr.operation = "FRACT"
    K.new(add2.outputs[0], fr.inputs[0])
    K.new(fr.outputs[0], hsv.inputs[0])
    hsv.inputs[1].default_value, hsv.inputs[2].default_value = sat, val
    K.new(hsv.outputs[0], b.inputs["Base Color"])
    K.new(hsv.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = glow
    b.inputs["Roughness"].default_value, b.inputs["Coat Weight"].default_value, b.inputs["Coat Roughness"].default_value = rough, 1, .02
    b.inputs["Specular IOR Level"].default_value = .9
    return m


def spike(h, r, mat, loc, rot, sides=6, tip=.34, seed=0):
    """one crystal: a prism with an off-centre point"""
    rnd = random.Random(seed)
    vs = [(r * .8 * math.cos(2 * PI * i / sides + .2), r * .8 * math.sin(2 * PI * i / sides + .2), 0) for i in range(sides)]
    vs += [(r * math.cos(2 * PI * i / sides + .2), r * math.sin(2 * PI * i / sides + .2), h * (1 - tip) + rnd.uniform(-.06, .06) * h) for i in range(sides)]
    vs += [(rnd.uniform(-.2, .2) * r, rnd.uniform(-.2, .2) * r, h), (0, 0, -.0)]
    fs = [(i, (i + 1) % sides, sides + (i + 1) % sides, sides + i) for i in range(sides)] + [(sides + i, sides + (i + 1) % sides, 2 * sides) for i in range(sides)]
    o = mesh("spike", vs, fs, mat, smooth=False)
    o.location, o.rotation_euler = loc, rot
    mod(o, "BEVEL", width=.022 * max(1, r / .3), segments=2, limit_method="ANGLE", angle_limit=math.radians(12))
    return o


def crystal():
    """a bed of crystals for the lower corner of a picture, leaning away from the corner"""
    reset((768, 640), 6.6, 110, look=(-.25, 0, 1.95))
    rnd = random.Random(11)
    rows = [(-2.2, .5, 3.6, .50, -.50), (-1.35, .7, 4.35, .60, -.26), (-.35, .9, 3.35, .52, -.02), (.55, .7, 2.6, .46, .20), (1.35, .5, 1.9, .40, .40), (2.1, .4, 1.25, .34, .60), (-1.9, -.4, 2.1, .46, -.62), (-.85, -.6, 2.5, .50, -.16), (.1, -.7, 1.7, .42, .12), (.95, -.6, 1.25, .36, .42), (-2.6, -.8, 1.25, .40, -.80), (-.3, -1.2, 1.0, .34, -.1), (1.7, -.9, .75, .28, .62), (-1.5, -1.2, 1.15, .36, -.40)]
    for i, (x, y, h, r, lean) in enumerate(rows):
        spike(h, r, rainbow(rnd.uniform(-.25, .25), .72, 1, .16), (x, y, -.25), (rnd.uniform(-.12, .1), lean * .75, rnd.uniform(0, 1)), seed=i)
    shot("crystal")


def shard():
    """three loose prism shards"""
    for k, (sx, h) in enumerate(((.55, 1.5), (.75, 1.2), (.45, 1.7))):
        reset((320, 320), 3.6, 90)
        rnd = random.Random(70 + k)
        s = 5 + k % 2
        vs = [(sx * math.cos(2 * PI * i / s) * rnd.uniform(.8, 1.15), sx * math.sin(2 * PI * i / s) * rnd.uniform(.8, 1.15), rnd.uniform(-.2, .25)) for i in range(s)] + [(0, 0, h), (.05, 0, -h * .85)]
        fs = [(i, (i + 1) % s, s) for i in range(s)] + [((i + 1) % s, i, s + 1) for i in range(s)]
        o = mesh("sh", vs, fs, rainbow(.2 * k, .7, 1, .18), smooth=False)
        mod(o, "BEVEL", width=.03, segments=2)
        o.rotation_euler = (.15, .35 - .3 * k, .5 + k)
        shot(f"shard{k}")


def splash():
    """the crown of water a foot throws up, sixteen frames from the first ring to the last drop (Rare, in the world)"""
    rnd = random.Random(90)
    N = 11
    tips = [(rnd.uniform(.72, 1.25), rnd.uniform(-.10, .10)) for _ in range(N)]
    drops = [(2 * PI * (i + rnd.uniform(-.3, .3)) / 16, rnd.uniform(.55, 1.05), rnd.uniform(2.3, 3.6), rnd.uniform(.035, .085), rnd.uniform(.04, .16)) for i in range(16)]
    for f in range(16):
        t = (f + .6) / 16
        reset((256, 256), 3.3, 64, look=(0, 0, .55))
        water = paint([(0, (22, 104, 226)), (.35, (70, 176, 255)), (.75, (176, 232, 255)), (1, (255, 255, 255))], "Z", -.05, 1.05, .10, 1.0, glow=.16, local=False)
        pale = paint([(0, (150, 222, 255)), (1, (255, 255, 255))], "Z", -.1, .2, .12, 1.0, glow=.2, local=False)
        H = 1.15 * max(0, math.sin(PI * min(1, t / .86))) ** .8
        Rb, R = .22 + .52 * t ** .5, .30 + .86 * t ** .6
        parts = []
        if H > .02:
            n, m = 176, 12
            vs, fs = [], []
            for i in range(n):
                a = 2 * PI * i / n
                k = a / (2 * PI) * N
                j, q = int(k) % N, k % 1
                tip = tips[j][0] * (.5 + .5 * math.cos(2 * PI * (q - .5 - tips[j][1]))) ** 1.7
                h = H * (.42 + .62 * tip)
                for e in range(m + 1):
                    s = e / m
                    rr = Rb + (R - Rb) * s ** 1.7 + .10 * tip * s ** 3
                    vs.append((rr * math.cos(a), rr * math.sin(a), h * s ** .85))
            for i in range(n):
                for e in range(m):
                    a, b = i * (m + 1) + e, ((i + 1) % n) * (m + 1) + e
                    fs.append((a, b, b + 1, a + 1))
            o = mesh("crown", vs, fs, water)
            mod(o, "SOLIDIFY", thickness=.075 * (1.1 - t), offset=0)
            mod(o, "SUBSURF", levels=1, render_levels=1)
            parts.append(o)
        for k, (rr, w) in enumerate(((.34 + 1.02 * t ** .62, .085 * (1 - t) ** .7), (.12 + .80 * t ** .75, .05 * (1 - t) ** .7))):
            if w > .008:
                parts.append(prim("torus", pale, (0, 0, .02), (1, 1, .7), major_radius=rr, minor_radius=w, major_segments=96, minor_segments=12))
        if .42 < t < .97:  # the thin column that jumps up in the middle when the hole closes
            q = (t - .42) / .55
            h = .85 * math.sin(PI * q) ** .8
            parts.append(lathe([(0, 0), (.20 * (1 - .5 * q), 0), (.09, h * .35), (.055, h * .8), (.085, h * .95), (.06, h * 1.04), (0, h * 1.08)], water, 32))
        for a, out, up, size, t0 in drops:
            q = t - t0
            z = up * q - 4.1 * q * q + .1
            if q > 0 and z > 0:
                d = Rb + out * q
                parts.append(prim("uv_sphere", water, (d * math.cos(a), d * math.sin(a), z), (size, size, size * 1.25), radius=1))
        g = group(parts)
        g.rotation_euler = (math.radians(24), 0, 0)
        shot(f"splash_{f}")


def gull():
    """a white bird far away, eight poses of one wing beat (0 = wings high, 4 = wings low): Common's sky"""
    for f in range(8):
        reset((448, 384), 3.5, 64)
        ph = 2 * PI * f / 8
        a1, a2 = math.radians(14 + 34 * math.cos(ph)), math.radians(-8 + 40 * math.cos(ph - .8))  # the hand follows the arm
        parts = []
        for side in (1, -1):
            vs, fs = [], []
            n, m = 30, 8
            for i in range(n + 1):
                t = i / n
                s, arm = .10 + 1.62 * t, .72
                y = min(s, arm) * math.cos(a1) + max(0, s - arm) * math.cos(a2)
                z = min(s, arm) * math.sin(a1) + max(0, s - arm) * math.sin(a2)
                chord = .30 * max(0, 1 - max(0, (t - .42) / .58) ** 2.2) ** .75 + .012
                sweep = .16 * math.sin(min(1, t / .42) * PI / 2) - .52 * max(0, t - .42) ** 1.35
                for j in range(m + 1):
                    v = -1 + 2 * j / m
                    vs.append((sweep + chord * v, side * y, z + .05 * (1 - v * v)))
            for i in range(n):
                for j in range(m):
                    a = i * (m + 1) + j
                    fs.append((a, a + 1, a + m + 2, a + m + 1) if side > 0 else (a, a + m + 1, a + m + 2, a + 1))
            tip = max(abs(v[1]) for v in vs)
            o = mesh("wing", vs, fs, paint([(0, (250, 252, 255)), (.62, (236, 242, 252)), (.80, (120, 136, 170)), (1, (38, 44, 72))], "Y", 0, side * tip, .5, .2))
            mod(o, "SOLIDIFY", thickness=.05, offset=0)
            parts.append(o)
        white = paint([(0, (190, 204, 230)), (.5, (246, 249, 255)), (1, (255, 255, 255))], "Z", -.2, .2, .5, .2)
        parts.append(prim("uv_sphere", white, (-.02, 0, 0), (.56, .16, .17), radius=1))
        parts.append(prim("uv_sphere", white, (.50, 0, .06), (.17, .14, .14), radius=1))
        parts.append(prim("cone", paint([(0, (255, 168, 40)), (1, (255, 214, 90))], rough=.4), (.72, 0, .04), (1, 1, 1), (0, PI / 2, 0), radius1=.055, radius2=0, depth=.20))
        tail = mesh("tail", [(-.44, -.07, .02), (-.44, .07, .02), (-.86, .17, .03), (-.90, 0, .05), (-.86, -.17, .03)], [(0, 1, 2, 3, 4)], white)
        mod(tail, "SOLIDIFY", thickness=.04, offset=0)
        parts.append(tail)
        g = group(parts)
        g.matrix_world = Matrix.Rotation(math.radians(16), 4, "X") @ Matrix.Rotation(math.radians(-52), 4, "Z")
        shot(f"gull_{f}")


def branch():
    """a leafy twig that hangs into the picture from its left end, which the game swings it about: Uncommon's canopy"""
    reset((1280, 600), 5.7, 80, look=(2.45, 0, -.44))
    rnd = random.Random(5)
    line = [(4.35 * t, .10 - .95 * t ** 1.7) for t in [i / 40 for i in range(41)]]
    tube([(-.35, .12)] + line, .055, paint([(0, (92, 58, 30)), (1, (150, 104, 52))], "X", 0, 4, .6, .2, local=False), taper=lambda k: 1.35 - 1.0 * k)
    dark = paint([(0, (10, 84, 40)), (.5, (30, 146, 52)), (1, (92, 204, 66))], "X", 0, 2, .34, .55, bump=("wave", 5, .2, .6), sss=.1)
    pale = paint([(0, (36, 138, 36)), (.5, (96, 208, 60)), (1, (206, 250, 110))], "X", 0, 2, .34, .55, bump=("wave", 5, .2, .6), sss=.1)
    rib = paint([(0, (190, 244, 130)), (1, (226, 255, 170))], rough=.4)
    n = 27
    for i in range(n):
        t = .06 + .94 * i / (n - 1)
        x, z = 4.35 * t, .10 - .95 * t ** 1.7
        slope = math.degrees(math.atan2(-.95 * 1.7 * t ** .7, 4.35))
        side = 0 if i == n - 1 else (1 if i % 2 else -1)
        k = rnd.uniform(.38, .50) * (1 - .20 * t)
        g = leaf_shape(2.0, .64, pale if i % 3 == 0 else dark, rib, rnd.uniform(-.10, .16))
        turn = math.radians(slope + side * rnd.uniform(38, 66) - (12 if side < 0 else 0))
        g.matrix_world = Matrix.Translation((x, -.05 - .22 * rnd.random() if i % 3 == 0 else .12 * rnd.random(), z)) @ Matrix.Rotation(-turn, 4, "Y") @ Matrix.Rotation(PI / 2 + rnd.uniform(-.5, .5), 4, "X") @ Matrix.Scale(k, 4) @ Matrix.Translation((.36, 0, 0))
    shot("branch")


def puff():
    """a cloud of dust, sixteen frames: it bursts, rolls over itself, and each lump of it wastes away in its own time"""
    rnd = random.Random(12)
    lumps = [(i * 2.4 + rnd.uniform(-.4, .4), rnd.uniform(.30, 1.0), rnd.uniform(-.34, .50), rnd.uniform(.20, .42), rnd.uniform(-.06, .34), i) for i in range(26)] + [(0, 0, .05, .56, 0, 99)]
    for f in range(16):
        reset((256, 256), 3.6, 40)
        t = (f + .6) / 16
        mt = paint([(0, (128, 130, 146)), (.45, (206, 208, 220)), (1, (255, 255, 255))], "Z", -.9, 1.0, .9, 0, local=False, sss=.1)  # the game tints it: dust, or a cloud
        for a, d, z, r, late, seed in lumps:
            grow = min(1, t / .22) ** .5
            left = 1 - min(1, max(0, (t - .30 - late) / .42)) ** 1.6
            k = r * grow * left * (1 + .35 * t)
            if k < .03:
                continue
            q = d * (.35 + .95 * min(1, t / .5) ** .6)
            prim("ico_sphere", mt, (q * math.cos(a + t * .7), q * math.sin(a + t * .7) * .6, z * (.6 + .8 * t) + .38 * t), (k * (1 + .22 * math.sin(seed * 5)), k, k * (1 + .18 * math.cos(seed * 3))), (seed, seed * 2.1, t * 1.4), smooth=False, radius=1, subdivisions=2)
        shot(f"puff_{f}")


ALL = dict(gull=gull, branch=branch, puff=puff, splash=splash, feather=feather, leaf=leaf, tuft=tuft, wave=wave, column=column, rose=rose, wing=wing, bell=bell, wheel=wheel, clock=clock, gear=gear, hands=hands, crystal=crystal, shard=shard)
for nm in (ARGS[1:] or ALL):
    ALL[nm]()
print("DONE")
