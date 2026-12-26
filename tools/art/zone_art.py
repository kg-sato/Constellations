"""The section popup's art (owner, 2026-12-21: "New sections should each have their own unique icon ... The top part should display
something related to the section, similar to how the shop popups display the wings"): one glossy icon per section in the HUD icons'
style, and one painted-looking scene per section made of the game's own landmark models.
    blender -b --factory-startup -P tools/art/zone_art.py -- <work dir> icon|scene <section numbers...>
    python tools/art/zone_art.py <work dir> [section numbers...]      renders both (in parallel) and writes assets/ui/zone_NN.png, zone_sky_NN.png
An icon is two renders: the colour one and a flat one with a colour per part, whose edges become the dark lines between the parts."""
import math
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BLENDER = "C:/Users/kgsat/Documents/Scheduler/build/tools/blender-4.3.2-windows-x64/blender.exe"
ICON, SKY = 512, (1024, 440)
# per section: sky top, sky bottom, fog, light behind the icon, space (stars and nebula) or day, tint of the glowing parts and
# clouds, then the landmarks (model, across -1..1, up -1..1, depth in studs, size as a share of the picture's height, turn).
# The middle third stays free for the icon.
SCENES = {
    1: ((40, 132, 246), (190, 236, 255), (178, 224, 255), (255, 246, 206), 0, (255, 244, 170), (255, 255, 255), [
        ("TieredIsle", -.66, .02, 120, 1.05, 20), ("ArchGate_1", .69, -.02, 150, 1.0, -24), ("TieredIsle", .36, .56, 420, .3, 50), ("LeafIsle", -.33, .6, 420, .34, -20), ("TieredIsle", -.98, .62, 380, .34, 0)]),
    2: ((122, 150, 255), (255, 206, 238), (255, 214, 242), (255, 244, 252), 0, (255, 255, 255), (255, 222, 244), [
        ("RainbowArch", 0, .12, 330, 1.95, 0), ("CrystalPagoda", -.72, -.04, 130, 1.2, 20), ("ArchGate_2", .7, -.06, 150, .98, -24), ("CrystalPagoda", .33, .5, 420, .36, 0)]),
    3: ((16, 18, 58), (96, 116, 196), (74, 88, 150), (130, 226, 255), 0, (120, 236, 255), (100, 92, 156), [
        ("StormCitadel", -.67, -.06, 130, 1.25, 20), ("StormIsle", .7, -.08, 130, 1.0, -20), ("StormAnvil", -.8, .82, 240, .75, 0), ("StormAnvil", .74, .86, 240, .8, 40), ("BoltBranch", -.36, .3, 300, 1.0, 10), ("BoltBranch", .4, .36, 330, .9, 160), ("StormCitadel", .32, -.35, 420, .5, 60)]),
    4: ((5, 8, 40), (30, 78, 190), (40, 80, 176), (140, 220, 255), 1, (150, 226, 255), None, [
        ("StationModule", -.64, .12, 130, .78, 32), ("OrbitBeacon", .73, -.02, 130, 1.2, -20), ("ArchGate_4", .34, .58, 420, .34, -30), ("TrussRing", -.98, -.5, 300, .8, 20)]),
    5: ((7, 9, 44), (62, 78, 156), (58, 70, 136), (200, 226, 255), 1, (130, 214, 255), None, [
        ("LunarAsteroid", -.67, -.04, 130, .98, 20), ("MoonTempleArch", .7, -.05, 130, 1.15, -30), ("LunarAsteroid", .34, .6, 420, .26, 60), ("CrystalComet", -.3, .56, 300, .42, 60), ("RuinPillar", .98, -.3, 220, .8, 0)]),
    6: ((24, 6, 70), (160, 46, 176), (112, 40, 146), (255, 150, 244), 1, (255, 190, 250), None, [
        ("VoidRift", 0, .05, 420, 1.45, 0), ("GalaxyMonolith", -.72, -.02, 130, 1.3, -15), ("ArchGate_6", .7, -.02, 150, 1.0, -24), ("CryoShard", -.36, .6, 380, .34, 20), ("CryoShard", .37, -.66, 300, .36, 70)]),
    7: ((40, 8, 16), (232, 92, 36), (146, 50, 34), (255, 190, 90), 0, (255, 150, 40), (92, 40, 44), [
        ("VolcanoMega", -.65, -.02, 130, 1.12, 20), ("LavaSpire", .73, -.03, 130, 1.35, -20), ("MagmaIsle", .36, .52, 380, .4, 0), ("MagmaBoulder", -.3, .66, 380, .24, 30), ("MagmaBoulder", .98, .7, 300, .3, 80)]),
    8: ((6, 16, 60), (84, 164, 236), (84, 140, 214), (196, 242, 255), 1, (220, 248, 255), None, [
        ("SaturnGiant", -.65, .02, 130, .98, 20), ("FrostIsle", .7, -.04, 130, 1.08, -30), ("FrozenComet", .34, .66, 380, .24, -60), ("CrystalComet", -.3, .68, 380, .32, 40)]),
    9: ((8, 5, 32), (70, 34, 150), (54, 32, 122), (140, 255, 176), 1, (130, 255, 150), None, [
        ("Mothership", 0, .46, 480, 1.25, 0), ("UfoSaucer", -.68, -.05, 130, .92, 10), ("TechPlate", .7, -.3, 130, .92, -24), ("BeamRing", .7, .48, 260, .62, -30), ("UfoSaucer", .37, .7, 420, .24, 0)]),
    10: ((3, 2, 14), (62, 26, 122), (44, 20, 88), (255, 206, 110), 1, (255, 200, 96), None, [
        ("BlackHoleMega", 0, .3, 460, 1.5, 0), ("WreckShard", -.7, -.12, 130, .84, 20), ("HourglassIsle", .7, -.05, 130, 1.12, -20), ("LensRing", -.38, .66, 380, .3, 30), ("StretchRock", .38, .74, 340, .3, 160)]),
    11: ((70, 146, 240), (255, 226, 176), (255, 230, 192), (255, 236, 170), 0, (255, 232, 140), (255, 248, 232), [
        ("OlympusPeak", -.67, 0, 130, 1.28, 20), ("TempleIsle", .69, -.04, 130, 1.06, -20), ("SkyTemple", .33, .54, 420, .36, -30), ("SkyTemple", -.31, .6, 420, .28, 30)]),
    12: ((4, 26, 50), (34, 136, 150), (24, 98, 114), (255, 220, 176), 1, (255, 232, 200), None, [
        ("SignRing", 0, .06, 420, 1.35, 0), ("PantheonDome", -.66, -.04, 130, 1.04, 0), ("StarLantern", .73, -.02, 130, 1.3, 0), ("StarChartDisc", .35, .6, 380, .4, 15), ("GlassObelisk", -.99, .1, 260, .9, 15)]),
}


# ------------------------------------------------------------------------------------------------ in Blender
def blender_side(work, what, nums):
    import bpy
    from mathutils import Vector

    def lin(rgb):
        return [((v / 255) / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4) for v in rgb] + [1]

    def fresh(w, h, samples):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        S = bpy.context.scene
        S.render.engine = "CYCLES"
        p = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("OPTIX", "CUDA"):
            try:
                p.compute_device_type = kind
                p.get_devices()
                for d in p.devices:
                    d.use = d.type == kind
                S.cycles.device = "GPU"
                break
            except TypeError:
                continue
        S.cycles.samples, S.cycles.use_denoising = samples, True
        S.render.resolution_x, S.render.resolution_y = w, h
        S.view_settings.view_transform = "Standard"
        S.world = bpy.data.worlds.new("w")
        S.world.use_nodes = True
        return S

    def shot(S, path):
        S.render.filepath = path
        bpy.ops.render.render(write_still=True)

    def camera(S, at, look, lens):
        c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        S.collection.objects.link(c)
        c.location = at
        c.rotation_euler = (Vector(look) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
        c.data.lens, c.data.clip_end = lens, 5000
        S.camera = c

    def lamp(S, kind, at, look, energy, col, size):
        d = bpy.data.lights.new("l", kind)
        d.energy, d.color = energy, lin(col)[:3]
        if kind == "AREA":
            d.size = size
        else:
            d.angle = size
        o = bpy.data.objects.new("l", d)
        S.collection.objects.link(o)
        o.location = at
        o.rotation_euler = (Vector(look) - Vector(at)).to_track_quat("-Z", "Y").to_euler()

    # -------------------------------------------------------------------- icons
    def icon(n):
        S = fresh(ICON * 2, ICON * 2, 96)
        S.render.film_transparent = True
        S.world.node_tree.nodes["Background"].inputs[0].default_value = lin((214, 226, 255))
        S.world.node_tree.nodes["Background"].inputs[1].default_value = .55
        parts = []

        def mat(rgb, glow=0.0, rough=.3, metal=0.0, nodes=None):
            m = bpy.data.materials.new("m")
            m.use_nodes = True
            b = m.node_tree.nodes["Principled BSDF"]
            b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = lin(rgb), rough
            b.inputs["Metallic"].default_value, b.inputs["Coat Weight"].default_value = metal, .7
            b.inputs["Coat Roughness"].default_value = .12
            b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = lin(rgb), glow
            if nodes:
                nodes(m.node_tree, b)
            return m

        def add(o, m, part, bev=0.0, smooth=True):
            o.data.materials.append(m)
            if bev:
                b = o.modifiers.new("b", "BEVEL")
                b.width, b.segments, b.limit_method, b.angle_limit = bev, 4, "ANGLE", .6
            if smooth:
                for f in o.data.polygons:
                    f.use_smooth = True
                if bev:
                    o.modifiers.new("n", "WEIGHTED_NORMAL").keep_sharp = True
            parts.append((o, part))
            return o

        def rad(r):
            return [math.radians(v) for v in r]

        def ball(at, r, m, part, sq=(1, 1, 1), rot=(0, 0, 0)):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=r, location=at, rotation=rad(rot))
            o = bpy.context.object
            o.scale = sq
            return add(o, m, part)

        def box(at, size, m, part, bev=.06, rot=(0, 0, 0)):
            bpy.ops.mesh.primitive_cube_add(size=1, location=at, rotation=rad(rot))
            o = bpy.context.object
            o.scale = size
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
            return add(o, m, part, bev)

        def cone(at, r1, r2, h, m, part, bev=.06, rot=(0, 0, 0), n=48):
            bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r1, radius2=r2, depth=h, location=at, rotation=rad(rot))
            return add(bpy.context.object, m, part, bev, n > 8)

        def torus(at, R, r, m, part, rot=(0, 0, 0), sq=1.0):
            bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=96, minor_segments=24, location=at, rotation=rad(rot))
            o = bpy.context.object
            o.scale = (1, 1, sq)
            return add(o, m, part)

        def slab(pts, depth, at, m, part, rot=(90, 0, 0), bev=.07):
            me, k = bpy.data.meshes.new("p"), len(pts)
            me.from_pydata([(x, y, z) for z in (-depth / 2, depth / 2) for x, y in pts], [],
                           [list(range(k))[::-1], [k + i for i in range(k)]] + [[i, (i + 1) % k, k + (i + 1) % k, k + i] for i in range(k)])
            o = bpy.data.objects.new("p", me)
            S.collection.objects.link(o)
            o.location, o.rotation_euler = at, rad(rot)
            return add(o, m, part, bev, False)

        def star(at, R, depth, m, part, rot=(90, 0, 0), inner=.5, n=5):
            return slab([(R * (1 if i % 2 == 0 else inner) * math.sin(i * math.pi / n), R * (1 if i % 2 == 0 else inner) * math.cos(i * math.pi / n)) for i in range(2 * n)], depth, at, m, part, rot, .1)

        def cloud(at, k, m, part):
            for x, z, r in ((-1.05, -.05, .62), (-.35, .28, .85), (.5, .18, .78), (1.15, -.12, .55), (0, -.28, .8)):
                ball((at[0] + x * k, at[1], at[2] + z * k), r * k, m, part, (1, .8, 1))

        def crystal(at, h, m, part, rot=(0, 0, 0), r=.3):
            cone(at, r, r * .72, h * .7, m, part, .02, rot, 6)
            a = Vector((0, 0, h * .35 + h * .19))
            from mathutils import Euler
            a.rotate(Euler(rad(rot)))
            cone(tuple(Vector(at) + a), r * .72, .02, h * .38, m, part, .0, rot, 6)

        gold, white, ink = mat((255, 196, 40), .12, .22), mat((250, 252, 255)), mat((30, 32, 58))
        if n == 1:  # a windmill on a floating isle
            grass, rock = mat((96, 214, 60)), mat((150, 98, 62))
            cone((0, 0, -1.65), .35, 1.75, 1.5, rock, 1, .12)
            for x, y, r in ((-.7, -.6, .5), (.8, -.4, .45), (.1, -.9, .42)):
                ball((x, y, -1.5), r, rock, 1, (1, 1, 1.3))
            ball((0, 0, -.82), 1.95, grass, 2, (1, 1, .32))
            cone((0, .1, .55), .82, .55, 2.5, mat((255, 240, 214)), 3, .08)
            cone((0, .1, 2.15), .86, .05, .95, mat((236, 58, 52)), 4, .08)
            box((0, -.74, -.2), (.42, .12, .75), mat((150, 88, 40)), 5, .06)
            for a in (20, 110, 200, 290):
                c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
                box((1.02 * c, -.86, 1.45 + 1.02 * s), (1.75, .1, .16), mat((150, 88, 40)), 6, .03, (0, -a, 0))
                box((1.2 * c - .27 * s, -.9, 1.45 + 1.2 * s + .27 * c), (1.35, .08, .5), white, 7, .05, (0, -a, 0))
            ball((0, -.95, 1.45), .24, gold, 8)
            ball((-1.35, -.4, -.3), .42, mat((60, 178, 60)), 9)
            view = (6.6, 1.5, .35)  # at 6 the picture cut the upper sail off
        elif n == 2:  # a rainbow between two clouds
            for i, c in enumerate([(255, 74, 92), (255, 150, 44), (255, 222, 60), (84, 220, 96), (70, 176, 255), (170, 104, 255)]):
                o = torus((0, 0, 0), 2.35 - i * .27, .155, mat(c), 1 + i, (90, 0, 0), 2.2)
                bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
                bpy.ops.object.mode_set(mode="EDIT")
                bpy.ops.mesh.select_all(action="SELECT")
                bpy.ops.mesh.bisect(plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_inner=True)
                bpy.ops.object.mode_set(mode="OBJECT")
                o.location = (0, 0, -.95)
            cloud((-1.75, -.45, -1.0), .82, mat((255, 176, 222)), 10)
            cloud((1.75, -.45, -1.0), .82, mat((150, 214, 255)), 11)
            star((0, -.5, -.72), .7, .4, mat((255, 226, 70), .25), 12)
            view = (7.6, .6, 0)
        elif n == 3:  # a storm spire with a bolt
            rock = mat((66, 72, 108), rough=.5)
            for x, y, h, r, t in ((0, 0, 3.7, 1.0, 0), (-1.0, .1, 2.3, .72, -9), (.95, .1, 2.0, .7, 10), (.3, -.55, 1.5, .6, 4)):
                cone((x, y, -2.1 + h / 2), r, r * .18, h, rock, 1, .05, (0, t, 0), 7)
            cy = mat((70, 236, 255), .9)
            crystal((0, -.05, 1.55), 1.1, cy, 2, (0, 0, 20), .3)
            crystal((-1.22, -.1, .35), .8, cy, 2, (0, -12, 0), .22)
            crystal((1.18, -.1, .05), .75, cy, 2, (0, 14, 0), .2)
            pc = mat((112, 86, 186))
            cloud((-.95, -.75, 1.0), .62, pc, 3)
            cloud((1.05, -.7, 1.35), .55, pc, 3)
            slab([(.1, 1.75), (.95, 1.75), (.48, .55), (1.02, .55), (-.35, -1.75), (.02, -.2), (-.55, -.2)], .4, (-.05, -1.15, -.35), mat((255, 222, 40), .45), 4)
            view = (6.3, .7, -.05)
        elif n == 4:  # a satellite before a star
            star((.35, 1.0, .35), 2.35, .5, gold, 1, (90, 0, 0), .52)
            tilt = (0, -28, 0)
            body, pan = mat((244, 248, 255)), mat((40, 116, 255), .15)

            def turned(x, z):
                a = math.radians(28)
                return x * math.cos(a) - z * math.sin(a), x * math.sin(a) + z * math.cos(a)
            for s in (-1, 1):
                x, z = turned(s * 1.85, 0)
                box((x, -.55, z), (1.75, .14, 1.15), pan, 3, .05, tilt)
                for k in (-.45, .45):
                    x2, z2 = turned(s * 1.85 + k, 0)
                    box((x2, -.64, z2), (.07, .06, 1.15), white, 4, .01, tilt)
                box((x, -.64, z), (1.75, .06, .07), white, 4, .01, tilt)
                x3, z3 = turned(s * .8, 0)
                box((x3, -.55, z3), (.5, .22, .22), mat((150, 164, 196)), 5, .04, tilt)
            cone((0, -.55, 0), .58, .58, 1.5, body, 2, .12, (0, -28, 0))
            x, z = turned(0, -1.02)
            cone((x, -.55, z), .72, .2, .42, gold, 6, .05, (0, -28, 0))
            x, z = turned(0, .98)
            ball((x, -.55, z), .36, mat((255, 92, 70), .2), 7)
            view = (6.6, .4, .1)
        elif n == 5:  # a crescent moon with crystals
            pts, R = [], 2.25
            for i in range(41):
                a = math.radians(52 + i * (256 / 40))
                pts.append((R * math.cos(a), R * math.sin(a)))
            ex, ey = pts[-1][0], pts[-1][1]
            c, r2 = 1.12, math.hypot(ex - 1.12, ey - 0)
            a0, a1 = math.atan2(ey, ex - c) % (2 * math.pi), math.atan2(pts[0][1], pts[0][0] - c)
            for i in range(1, 40):
                a = a0 + (a1 - a0) * i / 40
                pts.append((c + r2 * math.cos(a), r2 * math.sin(a)))
            moon = mat((214, 222, 246), rough=.4)
            slab(pts, 1.0, (.2, 0, 0), moon, 1, (90, 0, 0), .3)
            for x, z, r in ((-1.45, .55, .34), (-1.2, -.75, .42), (-.35, -1.62, .3), (-.75, 1.45, .24)):
                torus((x + .2, -.5, z), r, r * .22, mat((232, 238, 255)), 2, (90, 0, 0))
                ball((x + .2, -.47, z), r * .95, mat((150, 160, 204), rough=.5), 3, (1, .12, 1))
            ice = mat((104, 206, 255), .5)
            crystal((.55, -.35, -1.15), 1.6, ice, 4, (0, 10, 10), .34)
            crystal((1.12, -.4, -1.3), 1.15, ice, 5, (0, 30, 0), .27)
            crystal((.02, -.5, -1.4), .95, ice, 6, (0, -20, 0), .23)
            crystal((1.5, -.45, -1.55), .8, ice, 6, (0, 50, 0), .22)
            star((1.35, -.2, 1.05), .55, .3, gold, 7)
            view = (6.2, .3, 0)
        elif n == 6:  # a celestial astrolabe
            torus((0, 0, 0), 2.2, .17, gold, 1, (90, 0, 0), 1.5)
            torus((0, 0, 0), 1.85, .14, gold, 2, (24, 58, 0), 1.4)
            torus((0, 0, 0), 1.5, .13, gold, 3, (100, -52, 0), 1.4)
            ball((0, 0, 0), .84, mat((150, 40, 214), .2, .15), 4)
            star((0, -.86, 0), .98, .36, mat((255, 110, 226), .6), 5)
            for a in (90, 162, 234, 306, 18):
                star((2.2 * math.cos(math.radians(a)), -.22, 2.2 * math.sin(math.radians(a))), .36, .2, mat((255, 246, 200), .4), 6)
            view = (6.2, .5, 0)
        elif n == 7:  # a cracked lava planet
            def cracks(t, b):
                N, L = t.nodes, t.links
                co, v, r, mx = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeTexVoronoi"), N.new("ShaderNodeValToRGB"), N.new("ShaderNodeMix")
                v.feature, v.inputs["Scale"].default_value, v.inputs["Randomness"].default_value = "DISTANCE_TO_EDGE", 1.15, .85
                r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .035, .085
                r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (1, 1, 1, 1), (0, 0, 0, 1)
                L.new(co.outputs["Object"], v.inputs["Vector"])
                L.new(v.outputs["Distance"], r.inputs["Fac"])
                mx.data_type = "RGBA"
                mx.inputs[6].default_value, mx.inputs[7].default_value = lin((150, 30, 30)), lin((255, 170, 30))
                L.new(r.outputs["Color"], mx.inputs[0])
                L.new(mx.outputs[2], b.inputs["Base Color"])
                L.new(mx.outputs[2], b.inputs["Emission Color"])
                m2 = N.new("ShaderNodeMath")
                m2.operation, m2.inputs[1].default_value = "MULTIPLY", 1.5
                L.new(r.outputs["Color"], m2.inputs[0])
                L.new(m2.outputs[0], b.inputs["Emission Strength"])
                bump = N.new("ShaderNodeBump")
                bump.inputs["Strength"].default_value, bump.invert = .9, True
                L.new(r.outputs["Color"], bump.inputs["Height"])
                L.new(bump.outputs["Normal"], b.inputs["Normal"])
            lava = mat((150, 30, 30), rough=.42, nodes=cracks)
            ball((-.1, 0, -.1), 1.95, lava, 1, rot=(20, 0, 35))
            for x, z, r, a in ((1.95, 1.35, .52, 10), (-2.0, 1.45, .4, 70), (1.95, -1.6, .36, 130)):
                bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=(x, -.3, z), rotation=rad((a, a, 0)))
                add(bpy.context.object, lava, 2, .03, False)
            view = (6.3, .5, .1)
        elif n == 8:  # an ice planet in its ring
            ball((0, 0, 0), 1.45, mat((132, 220, 255), .08, .18), 1)
            for z, w in ((.55, .1), (-.35, .14)):
                torus((0, 0, z), math.sqrt(1.45 ** 2 - z * z), w, mat((206, 244, 255)), 2, (0, 0, 0), .8)
            for R, r, c, p in ((2.05, .2, (196, 240, 255), 3), (2.42, .11, (255, 206, 84), 4), (2.72, .16, (150, 214, 255), 5)):
                torus((0, 0, 0), R, r, mat(c, .08), p, (22, -16, 0), .35)
            ice = mat((190, 246, 255), .35)
            crystal((0, -.1, 1.75), 1.1, ice, 6, (0, 0, 0), .26)
            crystal((-.5, -.15, 1.55), .8, ice, 6, (0, -24, 0), .2)
            crystal((.5, -.15, 1.55), .75, ice, 6, (0, 26, 0), .2)
            view = (6.6, 1.5, .15)
        elif n == 9:  # an alien saucer with its beam
            hull = mat((132, 70, 226))
            cone((0, 0, -1.55), 1.35, .5, 1.7, mat((110, 255, 120), 1.0), 1, .05)
            ball((0, 0, 0), 2.25, hull, 2, (1, 1, .3))
            torus((0, 0, -.02), 2.2, .2, mat((92, 40, 176)), 3, (0, 0, 0), .8)
            cone((0, 0, -.62), .75, 1.25, .35, mat((78, 34, 150)), 4, .08)
            ball((0, 0, .42), 1.18, mat((120, 255, 110), .35, .08), 5, (1, 1, .95))
            torus((0, 0, .5), 1.2, .12, gold, 6)
            for i in range(12):
                a = math.radians(i * 30 + 15)
                ball((1.78 * math.cos(a), 1.78 * math.sin(a), .28), .19, mat((206, 255, 90), .9), 7)
            view = (6.4, 1.7, -.25)
        elif n == 10:  # a black hole in its disc
            def swirl(t, b):
                N, L = t.nodes, t.links
                co, sep, at2, ln, mth, wav, rmp = (N.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMath", "ShaderNodeVectorMath", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeValToRGB"))
                at2.operation, ln.operation = "ARCTAN2", "LENGTH"
                L.new(co.outputs["Object"], sep.inputs[0])
                L.new(sep.outputs["Y"], at2.inputs[0])
                L.new(sep.outputs["X"], at2.inputs[1])
                L.new(co.outputs["Object"], ln.inputs[0])
                mth.operation, mth.inputs[1].default_value = "MULTIPLY_ADD", 3.0
                L.new(at2.outputs[0], mth.inputs[0])
                k = N.new("ShaderNodeMath")
                k.operation, k.inputs[1].default_value = "MULTIPLY", 4.2
                L.new(ln.outputs["Value"], k.inputs[0])
                L.new(k.outputs[0], mth.inputs[2])
                wav.operation = "SINE"
                L.new(mth.outputs[0], wav.inputs[0])
                h = N.new("ShaderNodeMath")
                h.operation, h.inputs[1].default_value, h.inputs[2].default_value = "MULTIPLY_ADD", .5, .5
                L.new(wav.outputs[0], h.inputs[0])
                e = rmp.color_ramp.elements
                e[0].color, e[1].color = lin((150, 60, 255)), lin((255, 214, 90))
                e.new(.5).color = lin((255, 128, 70))
                L.new(h.outputs[0], rmp.inputs["Fac"])
                L.new(rmp.outputs["Color"], b.inputs["Base Color"])
                L.new(rmp.outputs["Color"], b.inputs["Emission Color"])
            disc = mat((255, 180, 60), .75, .3, nodes=swirl)
            for R, r, p in ((2.1, .42, 1), (1.45, .34, 1)):
                torus((0, 0, 0), R, r, disc, p, (28, -14, 0), .42)
            hole = mat((8, 6, 18), 0, 1)
            hole.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 0
            hole.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = .1
            ball((0, 0, 0), 1.12, hole, 2)
            torus((0, -.1, 0), 1.2, .1, mat((255, 232, 160), 1.6), 3, (90, 0, 0))
            for x, z, r, a in ((-2.2, 1.25, .33, 20), (2.25, 1.4, .26, 80), (2.0, -1.5, .34, 140), (-1.75, -1.55, .24, 40)):
                bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r, location=(x, -.4, z), rotation=rad((a, a, 0)))
                add(bpy.context.object, mat((128, 120, 158)), 4, .03, False)
            view = (6.4, 1.0, 0)
        elif n == 11:  # the temple on its peak
            marble = mat((252, 246, 232))
            cone((0, 0, -1.55), 2.3, 1.35, 1.35, mat((150, 160, 206), rough=.5), 1, .1, n=9)
            cloud((-1.5, -.75, -1.55), .62, white, 2)
            cloud((1.6, -.7, -1.65), .58, white, 2)
            for k, w in ((0, 3.3), (1, 2.9)):
                box((0, 0, -.8 + k * .2), (w, 1.9, .22), marble, 3, .04)
            for x in (-1.08, -.36, .36, 1.08):
                cone((x, -.62, .25), .22, .19, 1.55, marble, 4, .04)
                box((x, -.62, 1.06), (.5, .5, .14), gold, 5, .03)
            box((0, .15, .25), (2.2, .8, 1.5), mat((255, 196, 96), .35), 6, .03)
            box((0, 0, 1.25), (3.0, 1.75, .28), marble, 7, .05)
            slab([(-1.7, 0), (1.7, 0), (0, 1.05)], 1.75, (0, 0, 1.42), gold, 8, bev=.07)
            star((0, -.92, 1.78), .34, .2, white, 9)
            view = (6.5, .9, .05)
        elif n == 12:  # the star seal over the pearl
            ball((0, .1, 0), 1.5, mat((60, 206, 206), .12, .1), 1)
            torus((0, 0, 0), 2.1, .3, gold, 2, (90, 0, 0), 1.1)
            torus((0, -.1, 0), 1.66, .09, mat((255, 240, 200), .2), 3, (90, 0, 0))
            for i in range(12):
                a = math.radians(i * 30)
                star((2.1 * math.cos(a), -.3, 2.1 * math.sin(a)), .24, .16, mat((255, 252, 232), .6), 4)
            nodes = [(-.75, .55), (-.2, .85), (.35, .4), (.75, .62), (.25, -.3), (-.45, -.55), (.62, -.85)]
            for a, b in ((0, 1), (1, 2), (2, 3), (2, 4), (4, 5), (4, 6)):
                (x1, z1), (x2, z2) = nodes[a], nodes[b]
                box(((x1 + x2) / 2, -1.42, (z1 + z2) / 2), (math.hypot(x2 - x1, z2 - z1), .06, .07), mat((255, 246, 214), .7), 5, .01, (0, -math.degrees(math.atan2(z2 - z1, x2 - x1)), 0))
            for x, z in nodes:
                star((x, -1.5, z), .25, .14, mat((255, 226, 130), .7), 6, inner=.45)
            view = (6.0, .3, 0)
        elif n == 13:  # an hourglass before a brass wheel
            brass, glass, sand, jade = mat((214, 122, 50), .05), mat((160, 244, 236), .25, .08), mat((255, 190, 50), .3), mat((40, 220, 196), .5)
            slab([(r * math.cos((i + k) * math.pi / 12), r * math.sin((i + k) * math.pi / 12)) for i in range(24) for k, r in (((.1, 2.45), (.9, 2.45)) if i % 2 else ((.1, 2.02), (.9, 2.02)))], .5, (0, 1.2, 0), brass, 1)
            for s in (-1, 1):
                ball((0, 0, s * .98), 1.05, glass, 2)
                o = ball((0, 0, s * .98), 1.09, sand, 3)
                bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
                bpy.ops.object.mode_set(mode="EDIT")
                bpy.ops.mesh.select_all(action="SELECT")
                bpy.ops.mesh.bisect(plane_co=(0, 0, 1.08 if s > 0 else -1.2), plane_no=(0, 0, 1), clear_outer=True, use_fill=True)
                bpy.ops.object.mode_set(mode="OBJECT")
                for z, r in ((2.05, 1.5), (2.36, 1.2)):
                    cone((0, 0, s * z), r, r, .36, gold, 4 if r > 1.3 else 5, .1)
                for x in (-1.24, 1.24):
                    cone((x, -.2, s * .98), .17, .17, 1.9, gold, 6, .03)
                ball((0, -1.42, s * 2.05), .27, jade, 7, (1, .6, 1))
            cone((0, 0, 0), .34, .34, .5, sand, 3, .05)
            cone((0, 0, -1.05), .62, .1, .62, sand, 3, .04)
            for x in (-1.24, 1.24):
                ball((x, -.2, 0), .29, gold, 5)
            view = (6.4, .9, 0)
        elif n == 14:  # the world tree with its lights before the moon
            bark, leaf, light, lamp_ = mat((150, 88, 50), rough=.45), mat((44, 168, 76)), mat((104, 214, 84)), mat((255, 206, 60), .7)
            ball((0, 2.4, .85), 2.1, mat((214, 246, 214), .35), 1)  # right behind the crown: beside it the tree stood off the middle (owner, 2026-12-26)
            cone((0, 0, -1.15), .62, .4, 2.3, bark, 2, .06)
            for x, a in ((-.62, 38), (.62, -38), (-.2, 14), (.3, -16)):
                cone((x * 1.15, -.18, -2.02), .34, .12, 1.0, bark, 2, .05, (0, a, 0))
            for x, a in ((-.62, -48), (.62, 48)):
                cone((x, -.1, -.1), .26, .18, 1.5, bark, 2, .05, (0, a, 0))
            for x, y, z, r, m, p in ((0, 0, 1.35, 1.12, leaf, 3), (-1.25, .05, .72, .88, leaf, 4), (1.25, .05, .72, .88, leaf, 5), (-.62, -.5, 1.6, .7, light, 6), (.66, -.52, 1.42, .74, light, 7), (0, -.75, .62, .72, light, 8), (-1.62, -.25, .34, .52, light, 9), (1.62, -.25, .34, .52, light, 10)):
                ball((x, y, z), r, m, p, (1, .9, .88))
            for x, y, z in ((-1.1, -1.0, 1.0), (1.05, -1.05, .82), (-.1, -1.35, 1.35), (.72, -1.2, 1.85), (-1.7, -.9, -.12), (1.72, -.9, -.1), (-.45, -1.4, .28), (.5, -1.45, .2)):
                ball((x, y, z), .21, lamp_, 11)
            view = (6.2, .5, -.05)
        elif n == 15:  # a clam with its pearl
            pink, pale, foam = mat((255, 104, 136)), mat((255, 178, 178)), mat((236, 254, 255))
            for i, a in enumerate(range(-72, 73, 18)):
                s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
                long = 1.42 - .2 * abs(s)
                cone((.98 * long * s, .5 - .1 * (i % 2), -.75 + .98 * long * c), .1, .52, 1.96 * long, pale if i % 2 else pink, 1 + i % 2, .1, (0, a, 0))
                ball((1.96 * long * s, .42, -.75 + 1.96 * long * c), .5, gold, 3, (1, .8, .62), (0, a, 0))
            ball((0, -.1, -1.05), 1, pink, 4, (2.15, 1.5, .62))
            for i, x in enumerate((-1.6, -.8, 0, .8, 1.6)):
                ball((x, -1.05 + .22 * abs(x), -1.08), 1, pale if i % 2 else pink, 5 + i % 2, (.46, .62, .56 - .08 * abs(x)))
            torus((0, -.12, -.72), 1.62, .16, gold, 7, (0, 0, 0))
            ball((0, -.75, -.22), .82, mat((255, 246, 250), .3, .06), 8)
            cloud((-1.45, -1.1, -1.85), .5, foam, 9)
            cloud((1.45, -1.1, -1.85), .5, foam, 10)
            view = (6.4, 1.3, 0)
        else:  # 16: the newborn sun with its sixteen rays
            hues = [mat(c, .4) for c in ((255, 150, 70), (255, 120, 170), (255, 190, 60), (176, 130, 255))]
            for i in range(16):
                a, big = i * 22.5, i % 2 == 0
                r = 1.98 if big else 1.72
                crystal((r * math.sin(math.radians(a)), .1, r * math.cos(math.radians(a)) + .1), 1.25 if big else .8, hues[i % 4], 1 + i % 4, (0, a, 0), .3 if big else .24)
            ball((0, 0, .1), 1.34, mat((255, 204, 50), .4), 6)
            ball((-.42, -.86, .56), .5, mat((255, 240, 150), .6), 6, (1, .5, 1))
            cloud((-1.35, -1.0, -1.45), .74, mat((255, 226, 236)), 7)
            cloud((1.4, -1.0, -1.5), .7, mat((236, 220, 255)), 8)
            view = (6.6, .4, -.05)
        half, high, midz = view
        d = 17
        lens = 36 * d / half
        camera(S, (0, -d, midz + high), (0, 0, midz), lens)
        lamp(S, "AREA", (-5, -8, 9), (0, 0, 0), 1500, (255, 250, 240), 4)
        lamp(S, "AREA", (8, -6, 0), (0, 0, 0), 260, (190, 210, 255), 6)
        lamp(S, "AREA", (3, 8, 7), (0, 0, 0), 1500, (255, 236, 255), 5)
        shot(S, f"{work}/icon_{n:02d}.png")
        for o, part in parts:  # the flat pass: one colour a part, whose borders become the lines
            m = bpy.data.materials.new("id")
            m.use_nodes = True
            t = m.node_tree
            e = t.nodes.new("ShaderNodeEmission")
            e.inputs[0].default_value = ((part % 4 * 64 + 32) / 255, (part // 4 % 4 * 64 + 32) / 255, .5, 1)
            t.links.new(e.outputs[0], t.nodes["Material Output"].inputs[0])
            o.data.materials.clear()
            o.data.materials.append(m)
        S.cycles.samples, S.cycles.use_denoising, S.cycles.filter_width = 1, False, .01
        S.view_settings.view_transform, S.render.dither_intensity = "Raw", 0
        shot(S, f"{work}/id_{n:02d}.png")

    # -------------------------------------------------------------------- scenes
    def scene(n):
        top, low, fog, glow, space, shine_tint, tint, props = SCENES[n]
        S = fresh(SKY[0], SKY[1], 72)
        S.render.film_transparent = True
        bg = S.world.node_tree.nodes["Background"].inputs
        bg[0].default_value, bg[1].default_value = lin([(v + 255) / 2 for v in low]), .75

        def vc(is_glow, tone=None):
            m = bpy.data.materials.new("vc")
            m.use_nodes = True
            t = m.node_tree
            b, out = t.nodes["Principled BSDF"], t.nodes["Material Output"]
            a, g, mul = t.nodes.new("ShaderNodeVertexColor"), t.nodes.new("ShaderNodeGamma"), t.nodes.new("ShaderNodeMix")
            g.inputs[1].default_value = 2.2  # COLOR_0 holds the sRGB numbers themselves
            mul.data_type, mul.blend_type, mul.inputs[0].default_value = "RGBA", "MULTIPLY", 1
            mul.inputs[7].default_value = lin(tone or (255, 255, 255))
            t.links.new(a.outputs[0], g.inputs[0])
            t.links.new(g.outputs[0], mul.inputs[6])
            t.links.new(mul.outputs[2], b.inputs["Base Color"])
            b.inputs["Roughness"].default_value = .5
            if is_glow:
                t.links.new(mul.outputs[2], b.inputs["Emission Color"])
                b.inputs["Emission Strength"].default_value = 1.3
            cam, rng, mix, em = (t.nodes.new(k) for k in ("ShaderNodeCameraData", "ShaderNodeMapRange", "ShaderNodeMixShader", "ShaderNodeEmission"))
            rng.inputs[1].default_value, rng.inputs[2].default_value, rng.inputs[4].default_value = 130, 520, .72 if not is_glow else .4
            em.inputs[0].default_value = lin(fog)
            t.links.new(cam.outputs["View Distance"], rng.inputs[0])
            t.links.new(rng.outputs[0], mix.inputs[0])
            t.links.new(b.outputs[0], mix.inputs[1])
            t.links.new(em.outputs[0], mix.inputs[2])
            t.links.new(mix.outputs[0], out.inputs[0])
            return m
        solid, shine, puff = vc(False), vc(True, shine_tint), vc(False, tint)
        LENS = 30
        half = 18 / LENS  # half the picture's width at depth 1

        def put(name, u, v, z, size, turn, only=None):
            old = set(bpy.data.objects)
            vox = f"{ROOT}/assets/models/Vox/corridor/{name}.glb"  # the model the game wears (tools/vox_install.py), where it has one of blocks
            bpy.ops.import_scene.gltf(filepath=vox if os.path.exists(vox) else f"{ROOT}/assets/models/CorridorProps/{name}.glb")
            new = [o for o in bpy.data.objects if o not in old]
            h = bpy.data.objects.new("h", None)
            S.collection.objects.link(h)
            for o in new:
                if o.type == "MESH":
                    o.data.materials.clear()
                    o.data.materials.append(only or (shine if o.name.split(".")[0].endswith("Glow") or name == "BoltBranch" else solid))
                if o.parent is None:
                    o.parent = h
            h.rotation_euler = (0, 0, math.radians(turn))
            bpy.context.view_layer.update()
            lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
            for o in new:
                if o.type == "MESH":
                    for c in o.bound_box:
                        w = o.matrix_world @ Vector(c)
                        lo, hi = Vector(map(min, lo, w)), Vector(map(max, hi, w))
            tall = 2 * z * half * SKY[1] / SKY[0]  # the picture's height at this depth, studs
            k = size * tall / max(hi.x - lo.x, hi.z - lo.z)
            h.scale = (k,) * 3
            h.location = Vector((u * z * half, z, v * tall / 2)) - (lo + hi) / 2 * k
        for p in props:
            put(*p)
        rnd = random.Random(n * 7)
        if tint:  # a cloud sea along the foot of the picture, near and far
            for i in range(11):
                far = i / 10
                put("FlatCumulus", -1.1 + 2.2 * ((i * 7) % 11) / 10 + rnd.uniform(-.1, .1), -.98 + .34 * far, 100 + 380 * far, 1.15 - .62 * far, rnd.uniform(-30, 30), puff)
        camera(S, (0, 0, 0), (0, 300, 0), LENS)
        lamp(S, "SUN", (-60, -50, 90), (0, 60, 0), 3.4, (255, 246, 226) if not space else (232, 238, 255), .12)
        lamp(S, "SUN", (80, 160, 50), (0, 0, 0), 2.4, glow, .3)
        S.render.image_settings.color_mode = "RGBA"
        shot(S, f"{work}/scene_{n:02d}.png")

    for n in nums:
        (icon if what == "icon" else scene)(n)
        print("DONE", what, n, flush=True)


# ------------------------------------------------------------------------------------------------ outside Blender
def finish_icon(work, n):
    import numpy as np
    from PIL import Image, ImageFilter
    from scipy import ndimage
    im = np.asarray(Image.open(f"{work}/icon_{n:02d}.png").convert("RGBA"), np.float32) / 255
    ids = np.asarray(Image.open(f"{work}/id_{n:02d}.png").convert("RGBA"), np.int32)
    solid = im[..., 3] > .5
    key = ids[..., 0] // 64 * 4 + ids[..., 1] // 64
    # the two renders differ by a pixel along the silhouette: a pixel without a part of its own takes its neighbour's, or
    # a false line shows there as dark ticks on the emblem's rim
    key = key[tuple(ndimage.distance_transform_edt(ids[..., 3] < 255, return_distances=False, return_indices=True))]
    edge = np.zeros(solid.shape, bool)
    for ax in (0, 1):
        d = np.diff(key, axis=ax) != 0
        s = np.minimum(solid[1:], solid[:-1]) if ax == 0 else np.minimum(solid[:, 1:], solid[:, :-1])
        if ax == 0:
            edge[1:] |= d & s
        else:
            edge[:, 1:] |= d & s
    side = im.shape[0]
    line = np.clip(1.4 - ndimage.distance_transform_edt(~edge) / (side * .0045), 0, 1)
    line = np.clip(ndimage.gaussian_filter(line, side * .0018) * 1.9 - .35, 0, 1)  # the pixel steps of the edge, smoothed
    rgb = im[..., :3] * (1 - line[..., None]) + np.array([.055, .04, .15]) * line[..., None]
    out = ndimage.distance_transform_edt(~solid)
    rim = np.clip(side * .021 - out, 0, 1)  # the thick outline round it all
    a = np.maximum(im[..., 3], rim)
    k = np.where(a > 0, im[..., 3] / np.maximum(a, 1e-4), 0)[..., None]
    rgb = rgb * k + np.array([.055, .04, .15]) * (1 - k)
    pic = Image.fromarray((np.dstack([rgb, a]).clip(0, 1) * 255).astype(np.uint8), "RGBA")
    x0, y0, x1, y1 = pic.getchannel("A").getbbox()
    s = max(x1 - x0, y1 - y0) * 1.04
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    pic = pic.crop((int(cx - s / 2), int(cy - s / 2), int(cx + s / 2), int(cy + s / 2)))
    small = Image.fromarray(np.asarray(pic.convert("RGBa").resize((ICON, ICON), Image.LANCZOS).convert("RGBA")), "RGBA")
    small.save(f"{ROOT}/assets/ui/zone_{n:02d}.png")


def finish_scene(work, n):
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    top, low, fog, glow, space, _, tint, _ = SCENES[n]
    im = np.asarray(Image.open(f"{work}/scene_{n:02d}.png").convert("RGBA"), np.float32) / 255
    h, w = im.shape[:2]
    rnd = np.random.default_rng(n * 11)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    c = lambda v: np.array(v, np.float32) / 255  # noqa: E731
    t = np.clip(y / h, 0, 1)[..., None] ** 1.25
    sky = c(top) * (1 - t) + c(low) * t

    def noise(k, seed, stretch=1.0):  # soft fractal noise 0..1
        out, r = np.zeros((h, w), np.float32), np.random.default_rng(seed)
        for o in range(5):
            f = k * 2 ** o
            g = r.random((max(2, int(h / f * stretch) + 3), max(2, int(w / f) + 3))).astype(np.float32)
            out += ndimage.zoom(g, (h / (g.shape[0] - 1) * 1.02, w / (g.shape[1] - 1) * 1.02), order=3)[:h, :w] / 2 ** o
        return np.clip((out - out.min()) / (out.max() - out.min()), 0, 1)
    if space:
        band = np.exp(-(((y - h * .55) + (x - w / 2) * .22) / (h * .42)) ** 2)
        neb = np.clip(noise(190, n) - .42, 0, 1) * 1.7 * band
        dark = np.clip(noise(120, n + 50) - .5, 0, 1) * band
        hue = noise(260, n + 90)[..., None]
        col = c(glow) * hue + c([(a * 2 + 90) / 3 for a in low]) * (1 - hue)
        sky = 1 - (1 - sky) * (1 - np.clip(neb, 0, .8)[..., None] * col * .85)
        sky *= (1 - dark * .5)[..., None]
        for _ in range(260):  # stars, a few of them with a cross glint
            px, py, r = rnd.integers(0, w), rnd.integers(0, h), rnd.random() ** 5
            s0 = .7 + 2.2 * r
            y0, y1, x0, x1 = max(0, py - 22), py + 23, max(0, px - 22), px + 23
            yy, xx = y[y0:y1, x0:x1] - py, x[y0:y1, x0:x1] - px
            b = np.exp(-(xx ** 2 + yy ** 2) / s0 ** 2)
            if r > .25:
                b = b + .8 * np.exp(-np.abs(xx) / 5) * np.exp(-(yy / .8) ** 2) + .8 * np.exp(-np.abs(yy) / 5) * np.exp(-(xx / .8) ** 2)
            sky[y0:y1, x0:x1] = 1 - (1 - sky[y0:y1, x0:x1]) * (1 - np.clip(b * (.45 + .55 * r), 0, 1)[..., None] * np.array([1, .97, .92]))
    else:
        soft = np.clip(noise(230, n, 2.2) - .5, 0, 1)[..., None] * np.clip(1.25 - y / h, 0, 1)[..., None]
        sky = sky * (1 - soft * .7) + (c(tint) * .55 + c(glow) * .45) * soft * .7
    ang = np.arctan2(y - h * .42, x - w / 2)  # light rays from behind the icon
    ray = np.clip(np.sin(ang * 9 + n) * .5 + np.sin(ang * 5 - n) * .5, 0, 1) * np.clip(1 - np.hypot(x - w / 2, y - h * .42) / (w * .55), 0, 1)
    sky = 1 - (1 - sky) * (1 - ray[..., None] * c(glow) * .3)
    d = np.hypot((x - w / 2) / (w * .34), (y - h * .45) / (h * .72))
    add = np.clip(1 - d, 0, 1)[..., None] ** 1.5
    if n in (4, 5):  # a world below: the blue planet, the pale moon
        R, cx, cy = w * .95, w * .5, h * .74 + w * .95
        q = np.hypot(x - cx, y - cy)
        inside = np.clip(R - q, 0, 1)[..., None]
        depth = np.clip((R - q) / (h * .5), 0, 1)[..., None]
        land = np.clip((noise(150, 70 + n) - .5) * 9, 0, 1)[..., None]
        base = c((36, 134, 255)) * (1 - land) + c((92, 206, 120)) * land if n == 4 else c((168, 180, 224)) * (1 - land * .35)
        white = np.clip((noise(90, 80 + n, 2.4) - .56) * 5, 0, 1)[..., None] * (.8 if n == 4 else 0)
        base = (base * (1 - white) + white) * (1.05 - depth * .45)
        sky = sky * (1 - inside) + base * inside
        halo = np.exp(-np.abs(q - R) / (h * .07))[..., None]
        sky = 1 - (1 - sky) * (1 - halo * c((150, 222, 255)) * .85)
    if n == 8:  # the giant planet rings across the sky
        u, v = (x - w * .5) * .94 + (y + h * .5) * .34, (y + h * .5) * .94 - (x - w * .5) * .34
        q = np.hypot(u / 1.0, v / .42) / h
        for r0, r1, col, k in ((2.1, 2.34, (150, 216, 255), .5), (2.38, 2.47, (255, 214, 130), .62), (2.5, 2.86, (206, 240, 255), .55), (2.92, 2.98, (255, 226, 160), .5)):
            m = np.clip((q - r0) * 60, 0, 1) * np.clip((r1 - q) * 60, 0, 1) * (.78 + .22 * np.sin(q * 190)) * k
            sky = sky * (1 - m[..., None]) + c(col) * m[..., None]
    pic = sky * (1 - im[..., 3:]) + im[..., :3] * im[..., 3:]
    pic = 1 - (1 - pic) * (1 - add * c(glow) * .62)
    lum = np.clip(pic.max(-1) - .82, 0, 1)[..., None] * pic * 3  # bright parts bleed a little light
    pic = 1 - (1 - np.clip(pic, 0, 1)) * (1 - np.clip(ndimage.gaussian_filter(lum, (9, 9, 0)), 0, 1) * .55)
    g = pic.mean(-1, keepdims=True)
    pic = np.clip(g + (pic - g) * 1.14, 0, 1)
    Image.fromarray((pic * 255).astype(np.uint8)).save(f"{ROOT}/assets/ui/zone_sky_{n:02d}.png")


if __name__ == "__main__":
    if "--" in sys.argv:
        a = sys.argv[sys.argv.index("--") + 1:]
        blender_side(a[0], a[1], [int(v) for v in a[2:]])
    else:
        import subprocess
        work = os.path.abspath(sys.argv[1])
        os.makedirs(work, exist_ok=True)
        kinds = [k for k in ("icon", "scene") if k in sys.argv] or ["icon"]  # (the section pictures come from zone_scenes.py since 2026-12-23)
        nums = [v for v in sys.argv[2:] if v.isdigit()] or [str(n) for n in SCENES]
        jobs = [subprocess.Popen([BLENDER, "-b", "--factory-startup", "-P", os.path.abspath(__file__), "--", work, k, *part], stdout=open(f"{work}/{k}{i}.log", "w"), stderr=subprocess.STDOUT)
                for k in kinds for i, part in enumerate((nums[::2], nums[1::2])) if part]
        for j in jobs:
            j.wait()
        for k in kinds:
            for n in nums:
                try:
                    (finish_icon if k == "icon" else finish_scene)(work, int(n))
                except FileNotFoundError as e:
                    print("missing", k, n, e)
        print("done", kinds, nums)
