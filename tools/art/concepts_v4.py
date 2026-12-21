"""Concept renders for the owner's boards (2026-12-21), not game assets: the simple Workshop at three upgrade stages beside a
5.5-stud player, the storm monster, and the loading screen's key art in three layers (sky, monster, flyer with pets).
    blender -b --factory-startup -P tools/art/concepts_v4.py -- workshop|monster|key_sky|key_boss|key_hero <out.png>"""
import math
import random
import sys

import bpy
from mathutils import Vector

WHAT, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
MATS = {}


def mat(rgb, glow=0.0, rough=.45):
    k = (rgb, glow, rough)
    if k not in MATS:
        m = bpy.data.materials.new("m")
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        c = [((v / 255) / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4) for v in rgb] + [1]
        b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = c, rough
        b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = c, glow
        MATS[k] = m
    return MATS[k]


def done(o, m, bev=0.0, smooth=False):
    o.data.materials.append(m)
    if bev:
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments, b.limit_method = bev, 3, "ANGLE"
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    return o


def box(at, size, m, bev=.1, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=at, rotation=[math.radians(r) for r in rot])
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return done(o, m, bev)


def cyl(at, r, h, m, rot=(0, 0, 0), bev=.06, n=32):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=at, rotation=[math.radians(x) for x in rot], vertices=n)
    return done(bpy.context.object, m, bev)


def ball(at, r, m, sq=1.0):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=r, location=at)
    o = bpy.context.object
    o.scale = (1, 1, sq)
    return done(o, m, smooth=True)


def poly(pts, depth, at, m, rot=(90, 0, 0), bev=.03):
    me = bpy.data.meshes.new("p")
    n = len(pts)
    me.from_pydata([(x, y, z) for z in (-depth / 2, depth / 2) for x, y in pts], [],
                   [list(range(n))[::-1], [n + i for i in range(n)]] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)])
    o = bpy.data.objects.new("p", me)
    S.collection.objects.link(o)
    o.location, o.rotation_euler = at, [math.radians(r) for r in rot]
    return done(o, m, bev)


def light(rot, energy, col=(1, 1, 1)):
    bpy.ops.object.light_add(type="SUN", rotation=[math.radians(r) for r in rot])
    L = bpy.context.object.data
    L.energy, L.color, L.angle = energy, col, .1


def cam(at, look, lens):
    bpy.ops.object.camera_add(location=at)
    c = bpy.context.object
    c.rotation_euler = (Vector(look) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    c.data.lens = lens
    S.camera = c


def studs(x0, x1, y0, y1, z, m, r=.3):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=.2, vertices=16)
    src = bpy.context.object
    done(src, m, .03)
    for i in range(int(x0), int(x1)):
        for j in range(int(y0), int(y1)):
            o = src.copy()
            o.location = (i + .5, j + .5, z)
            S.collection.objects.link(o)
    src.location = (0, 0, -50)


def player(x, y, z=0, up=False):
    skin, shirt, leg = mat((255, 204, 150)), mat((58, 132, 255)), mat((40, 52, 96))
    box((x, y, z + 3), (2, 1, 2), shirt)
    box((x, y, z + 4.6), (1.2, 1.2, 1.2), skin, .25)
    for s in (-1, 1):
        box((x + s * .52, y, z + 1), (.95, .95, 2), leg)
        if up:
            box((x + s * 1.5, y, z + 4.7), (.9, .9, 2.2), skin)
        else:
            box((x + s * 1.5, y, z + 3), (.9, .9, 2), skin)
        box((x + s * .26, y - .61, z + 4.7), (.13, .05, .28), mat((20, 20, 30)), .02)
        for k, (l, a) in enumerate([(3.4, 34), (2.9, 14), (2.3, -8)]):  # feathers
            poly([(0, -.3), (l * .8, -.42), (l, 0), (l * .8, .42), (0, .3)], .16, (x + s * .5, y + .7, z + 3.7 - .4 * k),
                 mat((120, 214, 255) if k % 2 else (235, 248, 255), .15), rot=(90, -a if s > 0 else a - 180, 0))
    box((x, y - .61, z + 4.32), (.4, .05, .08), mat((20, 20, 30)), .02)


def station(x, h, w, post, trim, glow, cap, t):
    """two posts, one glowing bar to hang from, a round pad: nothing else. It grows and changes material with upgrades."""
    for s in (-1, 1):
        px = x + s * w / 2
        box((px, 0, .35), (1.9 * t, 1.9 * t, .7), trim, .12)
        box((px, 0, h / 2), (1.05 * t, 1.05 * t, h), post, .1)
        for k in range(1, int(h // 2)):
            for f in (-1, 1):
                cyl((px, f * .54 * t, k * 2), .26 * t, .12, post, (90, 0, 0), .03, 16)
        box((px, 0, h), (1.5 * t, 1.5 * t, .6), trim, .1)
        cap(px, h + .3, s)
    cyl((x, 0, h - 1.1), .24 * t, w, glow, (0, 90, 0), .05)
    cyl((x, 0, .12), w * .36, .24, trim)
    cyl((x, 0, .2), w * .3, .24, glow)
    cyl((x + w / 2 + 2.6, -1.8, .15), 1.5, .3, mat((120, 128, 176)))  # the round upgrade pad (TFA-19)
    cyl((x + w / 2 + 2.6, -1.8, .3), 1.22, .3, mat((255, 205, 20), .15))


def star(x, y, z, r, m):
    poly([((r if i % 2 == 0 else r * .46) * math.sin(i * math.pi / 5), (r if i % 2 == 0 else r * .46) * math.cos(i * math.pi / 5)) for i in range(10)], .35, (x, y, z), m)


def workshop():
    g1, g2 = mat((92, 206, 74), 0, .7), mat((112, 224, 90), 0, .7)
    for i in range(-5, 6):
        for j in range(-2, 5):
            box((i * 6, j * 6, -.5), (6, 6, 1), g1 if (i + j) % 2 else g2, 0)
    studs(-28, 28, -11, 12, .05, mat((104, 216, 84), 0, .7))
    white = mat((250, 250, 255))
    wood, woodD = mat((176, 112, 62)), mat((122, 72, 38))
    station(-15.2, 7.2, 6, wood, woodD, mat((255, 196, 70), 1.2), lambda x, z, s: ball((x, 0, z + .35), .5, mat((255, 196, 70), .6)), 1)
    blue, blueL = mat((58, 110, 235)), mat((240, 246, 255))

    def wingcap(x, z, s):
        for k, (l, a) in enumerate([(2.3, 58), (1.8, 30), (1.3, 4)]):
            poly([(0, -.24), (l * .8, -.32), (l, 0), (l * .8, .32), (0, .24)], .3, (x, 0, z + .5 - .15 * k), white, rot=(90, -a if s > 0 else a - 180, 0))
    station(-1.2, 9.2, 7.4, blue, blueL, mat((70, 235, 255), 3), wingcap, 1.15)
    pur, gold = mat((96, 46, 200)), mat((255, 200, 40), .15, .25)

    def top(x, z, s):
        for k, (l, a) in enumerate([(3.4, 62), (2.8, 40), (2.2, 18), (1.5, -4)]):
            poly([(0, -.3), (l * .8, -.4), (l, 0), (l * .8, .4), (0, .3)], .36, (x, 0, z + .6 - .15 * k), gold, rot=(90, -a if s > 0 else a - 180, 0))
        star(x, -.75, z - 1.6, .62, mat((255, 240, 120), 2.5))
    station(14.6, 11.6, 9, pur, gold, mat((255, 96, 220), 3.5), top, 1.35)
    player(-15.2, 0, 1.1, up=True)
    player(-1.2, 0, 2.7, up=True)
    player(14.6, 0, 4.9, up=True)
    light((48, 12, 28), 3.1, (1, .96, .88))
    light((60, 0, -60), .7, (.75, .85, 1))
    cam((2.2, -41, 9.5), (2.2, 0, 6.6), 32)


def monster():
    random.seed(4)
    body, deep, top = mat((64, 34, 140), 0, .8), mat((34, 16, 84), 0, .8), mat((112, 72, 206), 0, .8)
    puffs = [(-3.2, 0, -.2, 1.7), (-2.3, .1, 1.5, 1.8), (-.7, .2, 2.5, 1.9), (1.2, .2, 2.4, 1.85), (2.6, .1, 1.3, 1.75), (3.3, 0, -.3, 1.6),
             (-1.8, -.1, -1.7, 1.8), (.2, 0, -2.1, 1.9), (2.0, -.1, -1.6, 1.75), (0, 0, 0, 2.8)]
    for x, y, z, r in puffs:
        ball((x, y, z), r, body, .92)
        ball((x * 1.02, y + .5, z - .35), r * 1.02, deep, .92)
        if z > .9:
            ball((x * .98, y + .1, z + .32), r * .86, top, .9)
    for i in range(26):
        a = random.uniform(0, math.tau)
        ball((4.3 * math.cos(a), random.uniform(.2, 1), 3.2 * math.sin(a)), random.uniform(.35, .75), body if i % 2 else deep, .9)
    eye, pupil, ink = mat((255, 214, 40), 6), mat((226, 24, 24), 3), mat((14, 5, 36))
    for s in (-1, 1):
        e = [(-.95, .1), (1.05, .85), (1.15, -.1), (.55, -.6), (-.2, -.55)]
        poly([(s * (x * 1.16), y * 1.2) for x, y in e][::s], .3, (s * 1.35, -2.72, .75), ink)
        poly([(s * x, y) for x, y in e][::s], .4, (s * 1.35, -2.8, .75), eye)
        poly([(.3 * math.cos(k * math.tau / 12), .42 * math.sin(k * math.tau / 12)) for k in range(12)], .5, (s * 1.2, -2.86, .62), pupil)
        poly([(s * x, y) for x, y in [(0, 0), (.5, 1.6), (1.15, 1.35), (1.5, 3.4), (2.3, .9), (1.55, 1.0), (1.35, -.2)]][::s], .55, (s * 1.7, -.3, 3.0), mat((255, 220, 40), 3))
        for dx, dy, dz, r in [(0, 0, 0, 1.0), (.75, .1, .1, .8), (-.7, .1, 0, .8), (.1, -.2, .7, .8), (0, 0, -.6, .8)]:  # raised fists
            ball((s * (6.1 + dx * .8), -1.3 + dy, 1.9 + dz), r, body)
        for k in range(4):
            ball((s * (4.0 + k * .5), -.4 - .2 * k, -.8 + .55 * k), .72, deep)
    poly([(-2.3, .35), (0, -.1), (2.3, .35), (1.9, -1.35), (0, -1.9), (-1.9, -1.35)], .4, (0, -2.75, -.75), ink, bev=.1)
    poly([(-1.6, -.1), (1.6, -.1), (1.2, -1.2), (0, -1.5), (-1.2, -1.2)], .3, (0, -2.84, -.75), mat((120, 40, 230), 2.2), bev=.1)
    for i in range(7):
        x = -1.9 + i * 1.9 / 3
        y = .22 - .3 * (1 - abs(x) / 2)
        poly([(-.3, .1), (0, -.75), (.3, .1)], .3, (x, -2.98, -.75 + y), mat((255, 255, 255), .3))
        if 0 < i < 6:
            low = -1.55 + .2 * abs(x)
            poly([(-.26, -.1), (0, .6), (.26, -.1)], .3, (x, -2.98, -.75 + low), mat((255, 255, 255), .3))
    light((40, 10, 30), 2.6, (.8, .86, 1))
    light((-70, 0, 20), 2.2, (.75, .4, 1))
    player(-7.6, -2.0, -6.2)
    cam((-2.4, -24, -3.6), (-.9, 0, .4), 36)


MODELS = "assets/models/"


def glb(name, at, yaw=0, scale=1.0, pitch=0, roll=0):
    old = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=MODELS + name + ".glb")
    e = bpy.data.objects.new("e", None)
    S.collection.objects.link(e)
    new = [o for o in bpy.data.objects if o not in old and o is not e]
    for o in new:
        if o.name.startswith("Lid"):
            o.hide_render = True
        if o.parent is None:
            o.parent = e
    e.location, e.scale, e.rotation_euler = at, (scale,) * 3, [math.radians(v) for v in (pitch, roll, yaw)]
    return e


def key_sky():
    glb("CorridorProps/FirstIsle", (-27, 34, -7), 25, .8)
    glb("CorridorProps/TempleIsle", (-7.5, 78, -3), -14, .6)
    for x, y, z, k in [(-20, 26, -13.5, 1.1), (3, 30, -15.5, 1.5), (25, 24, -13, 1.2), (-36, 60, -9, 1.6), (42, 70, -11, 1.7), (10, 70, -15, 2), (-14, 75, -14, 1.8)]:
        glb("CorridorProps/FlatCumulus", (x, y, z), x * 3, k)
    light((40, 8, 35), 2.8, (1, .95, .84))
    light((70, 0, -120), .6, (.6, .8, 1))
    cam((0, -26, 1), (0, 0, .5), 35)


def flyer(at, k):
    """the stand-in for the player's own avatar, flying at the camera: one fist first, the legs trailing"""
    old = set(bpy.data.objects)
    skin, shirt, leg, ink = mat((255, 200, 140)), mat((40, 116, 255)), mat((36, 46, 92)), mat((24, 20, 34))
    box((0, 0, 0), (2, 1, 2), shirt, .16)
    box((-.55, .25, -1.9), (.95, .95, 2.1), leg, .14, (-16, 0, -3))
    box((.6, .55, -1.75), (.95, .95, 2.1), leg, .14, (-34, 0, 4))
    box((1.45, -.55, 1.55), (.92, .92, 2.3), skin, .16, (24, 14, 0))
    box((-1.7, .15, -.25), (.92, .92, 2.2), skin, .16, (-14, 24, 0))
    head = bpy.data.objects.new("head", None)
    S.collection.objects.link(head)
    parts = [box((0, 0, 0), (1.35, 1.3, 1.3), skin, .3), box((0, .1, .55), (1.5, 1.45, .5), mat((110, 62, 30)), .18), box((0, -.5, .62), (1.5, .4, .35), mat((110, 62, 30)), .12)]
    parts += [box((q * .3, -.66, .06), (.17, .06, .36), ink, .03) for q in (-1, 1)]
    parts += [poly([(-.34, 0), (.34, 0), (.24, -.22), (0, -.3), (-.24, -.22)], .06, (0, -.66, -.22), ink)]
    for o in parts:
        o.parent = head
    head.location, head.rotation_euler = (0, -.15, 1.62), (math.radians(-40), 0, 0)
    e = bpy.data.objects.new("flyer", None)
    S.collection.objects.link(e)
    w = glb("WingTiers/PrismFeathers", (0, .1, -1.2), 0, 1.15)
    for o in [o for o in bpy.data.objects if o not in old and o is not e and o.parent is None]:
        o.parent = e
    e.location, e.rotation_euler, e.scale = at, [math.radians(v) for v in (52, -14, 12)], (k,) * 3


def key_hero():
    flyer((-1.6, 0, -2.6), 1.25)
    glb("SculptPets/SkyUnicorn", (-9.4, -2, -6.4), 38, 1.25, 10, 4)
    glb("SculptPets/SparkWolf", (7.0, -2, -7.0), -34, 1.45, 12, -4)
    glb("SculptPets/BalloonPiglet", (11.2, 3, -3.4), -26, 1.05)
    light((42, 6, 28), 3.0, (1, .95, .86))
    light((75, 0, -150), 2.2, (.5, .8, 1))
    light((20, 0, -40), .5, (1, .7, .9))
    cam((0, -26, 1), (0, 0, .5), 35)


def key_boss():
    monster()
    for o in bpy.data.objects:
        if o.type == "MESH" and o.location.x < -4.6 and o.location.z < -1:
            o.hide_render = True  # no stand-in player in the loading art
    cam((3.5, -46, -3), (0, 0, .8), 40)
    S.camera.data.shift_x, S.camera.data.shift_y = -.27, -.1


W = bpy.data.worlds.new("w")
S.world = W
W.use_nodes = True
globals()[WHAT]()
sky = (.05, .035, .16, 1) if "monster" in WHAT or "boss" in WHAT else (.36, .68, 1, 1)
W.node_tree.nodes["Background"].inputs[0].default_value = sky
W.node_tree.nodes["Background"].inputs[1].default_value = .5 if WHAT.startswith("key") else .9
S.render.engine = "CYCLES"
try:
    pref = bpy.context.preferences.addons["cycles"].preferences
    pref.compute_device_type = "OPTIX"
    pref.get_devices()
    for d in pref.devices:
        d.use = True
    S.cycles.device = "GPU"
except Exception as e:
    print("CPU", e)
S.cycles.samples, S.cycles.use_denoising = 64, True
S.view_settings.view_transform = "Standard"
S.render.film_transparent = WHAT.startswith("key")
S.render.resolution_x, S.render.resolution_y = 1600, 900
S.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("WROTE", OUT)
