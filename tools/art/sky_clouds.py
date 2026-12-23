"""sky_clouds (owner, 2026-12-22: "I just dont really like the looks of the clouds in the reveal"): the clouds in the reveals' painted
skies, photographed all round from the films' own heaps of blocks. Clouds only, on nothing; tools/section_sky.py photo() lays them
over a painted sky (reveal_worlds_art.py: Dawn, Night, StormPane; section_sky.py: the others).
    blender -b --factory-startup -t 4 -P tools/art/sky_clouds.py -- [name ...]
writes assets/sky_events/raw/Clouds<Name>.webp: azimuth -180..180 across (StormPane -118..118), elevation top to bottom as in VIEW;
SolarFloor looks straight down.
Blender studs, the lens at 0: azimuth 0 = +Y (the game's -Z), right = +X, up +Z."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

from film_clouds import Pile, air, head  # noqa: E402

RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "sky_events", "raw")
VIEW = {"StormPane": (118, -9, 78, 1678), "Storm": (180, -62, 90, 4096)}   # reach to either side, lowest and highest elevation, pixels across
ROUND = (180, -62, 48, 4096)


def at(az, el, r):
    a, e = math.radians(az), math.radians(el)
    return np.array((r * math.sin(a) * math.cos(e), r * math.cos(a) * math.cos(e), r * math.sin(e)))


def tower(p, az, top, w, r=900, foot=0):
    """a heap of cumulus seen from the middle, `w` wide at its foot: one column up to elevation `top`, two lower ones leaning on it"""
    H = r * math.tan(math.radians(top)) - foot
    side, to = at(az + 90, 0, 1), -at(az, 0, 1)
    turn = p.r.choice((-1, 1))
    for x, high, wide in ((0, 1, 1), (.55 * turn, .66, .82), (-.62 * turn, .42, .8)):
        z = foot
        while z < foot + H * high:
            u = (z - foot) / (H * high)
            size = w * wide * (.78 - .36 * u) * p.r.uniform(.92, 1.08)
            c = at(az, 0, r) + side * (x * w * (1 - .25 * u) + p.r.uniform(-.1, .1) * w) + to * (.25 * w * (1 - high)) + np.array((0, 0, z))
            head(p, c, size, to + side * x + np.array((0, 0, .5)), (6, 0), (.42, .62))
            z += size * .62


def sea(p, depth=130):
    """a floor of cloud all round, `depth` studs below the lens, out to the horizon"""
    for el, r in ((-1.6, 2.6), (-3.6, 3.6), (-6.5, 5.0), (-10.5, 7.0), (-16, 9.5), (-23, 12.5), (-32, 16), (-46, 20), (-66, 24)):
        far = depth / math.sin(math.radians(-el))
        n = max(4, int(360 * math.cos(math.radians(el)) / (r * 1.45)))
        off = p.r.uniform(0, 360)
        for k in range(n):
            q = at(off + k * 360 / n + p.r.uniform(-.25, .25) * r, el + p.r.uniform(-.16, .16) * r, far)
            head(p, q, 2 * far * math.radians(r) * p.r.uniform(.8, 1.1), (*(-q[:2] / np.linalg.norm(q[:2])), 1.3), (5, 0), (.42, .62), sq=(1.2, 1.2, .8))


def pile(tones, H, base, up, seed):
    return Pile(air(tones, H, base, up), seed, tilt=13, bevel=.17)


def StormPane():
    """the storm that breaks in the Secret reveal: a ring of towers, a sea before them, a roof; the first crack is the light"""
    crack = (14, 34)
    p = pile(((20, 28, 116), (30, 56, 168), (34, 74, 190), (96, 186, 246)), 900, 0, 1.0, 4)
    for q in ((-116, 60, 330), (-84, 40, 230), (-58, 53, 270), (-28, 27, 190), (-6, 17, 150), (38, 20, 170), (60, 48, 260), (88, 37, 230), (116, 58, 330)):
        tower(p, *q)
    s = pile(((18, 44, 134), (30, 84, 182), (40, 110, 206), (120, 206, 244)), 150, -190, 1.1, 5)
    for r, el, size, step in ((760, 3, 150, 11), (520, -4, 120, 13), (360, -13, 110, 17)):
        for az in np.arange(-130, 131, step):
            head(s, at(az + s.r.uniform(-2, 2), el + s.r.uniform(-1.2, 1.2), r), size * s.r.uniform(.8, 1.25), (*(-at(az, 0, 1)[:2]), 1.2), (4, 0), (.45, .62), sq=(1.25, 1.1, .9))
    t = pile(((14, 18, 84), (22, 34, 124), (26, 40, 140), (48, 84, 196)), 900, 380, .8, 6)
    for r, el, size, step in ((900, 84, 330, 40), (900, 72, 300, 24), (900, 62, 230, 17)):
        for az in np.arange(-132, 133, step):
            if el == 62 and abs(az - crack[0]) < 26:                 # the eye of the storm stays open round the crack
                continue
            low = 9 * math.cos(math.radians(az * 2.6 + 30)) if el == 62 else 0
            head(t, at(az + t.r.uniform(-3, 3), min(el + low + t.r.uniform(-2, 2), 88), r), size * t.r.uniform(.85, 1.15), -at(az, el, 1), (6, 0), (.42, .62))
    return [p, s, t], [("POINT", at(*crack, 560), 1.5e7, (.6, .88, 1), 60), ("SUN", at(-30, 62, 100), 1.1, (.55, .72, 1), .1)], (.1, .2, .6), .7


def Storm():
    """the villain's own weather, all round the fall film and every reveal's storm plain: his violet, lit cold from behind by the
    lightning in its three gaps, the widest of them up the way he stands (azimuth 0)"""
    gaps = ((0, 13), (128, 15), (-118, 12))
    p = pile(((22, 18, 84), (52, 44, 146), (70, 60, 176), (134, 150, 244)), 700, -100, 1.0, 14)
    for az, w, top in ((-20, 8, 26), (22, 9, 31), (-42, 11, 42), (47, 11, 38), (-70, 12, 34), (74, 13, 46), (-94, 10, 29), (101, 10, 30), (-140, 11, 33), (154, 12, 40), (180, 13, 34), (-162, 11, 45)):
        tower(p, az, top, 1500 * 1.5 * math.tan(math.radians(w)), 1500, -90)
    s = pile(((16, 13, 62), (36, 30, 108), (48, 42, 134), (104, 110, 214)), 160, -190, 1.1, 15)
    sea(s)
    t = pile(((14, 12, 60), (30, 26, 104), (40, 34, 130), (66, 62, 184)), 900, 380, .8, 16)
    head(t, at(0, 90, 900), 380, (0, .1, -1), (6, 0), (.42, .62))
    for el, size, step in ((77, 330, 45), (65, 300, 27.7), (54, 250, 20)):
        for az in np.arange(-180, 179, step):
            near = min(abs((az - g + 180) % 360 - 180) for g, _ in gaps)
            if el == 54 and near < 20:                               # the roof stays open over a gap: the light comes out there
                continue
            low = 6 * math.cos(math.radians(az * 3 + 40)) if el == 54 else 0
            head(t, at(az + t.r.uniform(-3, 3), el + low + t.r.uniform(-2, 2), 900), size * t.r.uniform(.9, 1.15), -at(az, el, 1), (6, 0), (.42, .62))
    return [p, s, t], [("POINT", at(az, el, 1750), 5e7, (.45, .84, 1), 90) for az, el in gaps] + [("SUN", at(180, 60, 100), .6, (.66, .56, 1), .1)], (.22, .16, .6), .45


def Morning():
    """the Common reveal: a blue day, white heaps either side of the open middle"""
    p = pile(((160, 182, 240), (222, 234, 255), (238, 245, 255), (255, 255, 255)), 700, -100, 1.3, 24)
    for az, w, top in ((-76, 14, 38), (-50, 9, 22), (-106, 12, 29), (54, 10, 25), (84, 14, 40), (114, 12, 30), (150, 13, 34), (-146, 13, 31), (182, 11, 24), (-30, 5, 9), (32, 6, 11)):
        tower(p, az, top, 1500 * 1.5 * math.tan(math.radians(w)), 1500, -90)
    s = pile(((120, 158, 232), (178, 208, 250), (200, 224, 253), (246, 251, 255)), 160, -190, 1.2, 25)
    sea(s)
    return [p, s], [("SUN", at(40, 30, 100), 1.1, (1, .97, .9), .05), ("SUN", at(180, 40, 100), 1.0, (.94, .97, 1), .1)], (.56, .76, 1), .4


def Thunder():
    """Epic's sky and flight section 3: thunderheads under the storm's eye (azimuth 0, 37 up), which lights them from behind"""
    p = pile(((22, 30, 104), (48, 74, 176), (64, 98, 206), (140, 214, 255)), 700, -100, 1.1, 34)
    for az, w, top in ((-23, 7, 16), (24, 8, 19), (-46, 11, 30), (50, 12, 33), (-78, 13, 36), (82, 11, 26), (112, 13, 35), (-112, 11, 27), (146, 12, 31), (-146, 13, 37), (180, 12, 28)):
        tower(p, az, top, 1500 * 1.5 * math.tan(math.radians(w)), 1500, -90)
    s = pile(((20, 26, 92), (36, 54, 140), (48, 74, 168), (118, 178, 248)), 160, -190, 1.1, 35)
    sea(s)
    return [p, s], [("POINT", at(0, 37, 1300), 4e7, (.5, .86, 1), 90), ("SUN", at(180, 34, 100), .6, (.7, .74, 1), .1)], (.3, .36, .9), .4


def Gold():
    """the golden hour before the storm (the fall film) and the Solar event: heaps lit from behind by a low sun (azimuth 0, 25 up)"""
    p = pile(((136, 62, 66), (222, 132, 88), (242, 162, 104), (255, 226, 150)), 700, -100, 1.1, 44)
    for az, w, top in ((-34, 8, 17), (33, 9, 20), (-60, 12, 33), (64, 13, 36), (-94, 12, 28), (98, 11, 26), (130, 13, 34), (-130, 13, 36), (164, 12, 27), (-164, 11, 25)):
        tower(p, az, top, 1500 * 1.5 * math.tan(math.radians(w)), 1500, -90)
    s = pile(((150, 74, 66), (232, 146, 92), (248, 178, 112), (255, 232, 166)), 160, -190, 1.2, 45)
    sea(s)
    return [p, s], [("SUN", at(0, 25, 100), 1.9, (1, .82, .5), .05), ("SUN", at(180, 48, 100), 1.0, (1, .8, .68), .1)], (1, .66, .5), .4


def SolarFloor():
    """Divine's one shot straight down (reveal_worlds_art.py fire_floor): five arms of burning cloud wind round the plain, lit from the
    sun's side. A picture as the engine shows a Dn face: right = +Y, down = +X, 45 degrees to its edges"""
    p = pile(((112, 34, 36), (206, 84, 40), (240, 132, 60), (255, 226, 150)), 150, -470, 1.2, 46)
    for arm in range(5):
        s = math.log(.09)
        while s < math.log(1.9):
            d = math.exp(s)
            size = 400 * (.03 + .15 * d) * p.r.uniform(.8, 1.15)
            a = arm / 5 * math.tau + 1.9 * s + p.r.uniform(-.07, .07)
            head(p, (400 * d * math.cos(a), -400 * d * math.sin(a), -420), size, (0, 0, 1), (6, 0), (.42, .62))
            s += .62 * size / (400 * d) / math.hypot(1, 1.9)
    return [p], [("SUN", at(0, 32, 100), 2.4, (1, .84, .56), .05), ("SUN", (0, 0, 100), .7, (1, .74, .6), .1)], (1, .6, .45), .35


def Candy():
    """the gift film and the Sky Tree's rainbow world: pastel heaps either side of two rainbows (azimuth 0 and 180)"""
    p = pile(((206, 140, 200), (250, 192, 214), (255, 216, 224), (255, 250, 244)), 700, -100, 1.3, 64)
    for az, w, top in ((-92, 16, 42), (-64, 11, 27), (-122, 12, 30), (-44, 7, 13), (90, 15, 38), (62, 12, 31), (118, 13, 34), (42, 7, 15), (-146, 8, 15), (144, 8, 17)):
        tower(p, az, top, 1500 * 1.5 * math.tan(math.radians(w)), 1500, -90)
    s = pile(((196, 128, 198), (242, 168, 202), (250, 192, 212), (255, 240, 236)), 160, -190, 1.2, 65)
    sea(s)
    return [p, s], [("SUN", at(30, 34, 100), 1.2, (1, .9, .8), .05), ("SUN", at(180, 42, 100), 1.0, (1, .88, .98), .1)], (.92, .72, .96), .42


def Eclipse():
    """the Eclipse event: violet heaps round a black sun (azimuth 0, 25 up) whose corona lights their edges"""
    p = pile(((56, 32, 108), (112, 66, 172), (138, 86, 198), (250, 190, 244)), 700, -100, 1.1, 54)
    for az, w, top in ((-32, 8, 16), (35, 9, 21), (-62, 13, 36), (62, 12, 32), (-96, 11, 27), (100, 13, 34), (134, 12, 30), (-132, 13, 37), (168, 12, 27), (-168, 11, 24)):
        tower(p, az, top, 1500 * 1.5 * math.tan(math.radians(w)), 1500, -90)
    s = pile(((52, 30, 104), (94, 58, 160), (118, 76, 188), (226, 160, 240)), 160, -190, 1.1, 55)
    sea(s)
    return [p, s], [("SUN", at(0, 25, 100), 2.0, (1, .56, .92), .1), ("SUN", at(180, 48, 100), .8, (.8, .66, 1), .1)], (.5, .3, .9), .42


def Dawn():
    """Sacred: morning above the clouds, the sun behind the stage"""
    p = pile(((206, 150, 190), (248, 198, 184), (252, 210, 192), (255, 244, 224)), 700, -100, 1.3, 41)
    for az, w, top in ((172, 16, 28), (-150, 12, 24), (124, 14, 34), (-116, 13, 30), (-82, 11, 36), (84, 12, 34), (-56, 9, 25), (57, 9, 28)):
        tower(p, az, top, 1500 * 1.5 * math.tan(math.radians(w)), 1500, -90)
    s = pile(((190, 138, 180), (244, 184, 168), (250, 200, 176), (255, 240, 214)), 160, -190, 1.2, 42)
    sea(s)
    return [p, s], [("SUN", at(0, 24, 100), 1.3, (1, .86, .66), .05), ("SUN", at(180, 46, 100), 1.4, (1, .88, .9), .1)], (.86, .7, .92), .42


def Night():
    """Celestial: the still night over a sea of cloud, the light of its stars from above"""
    s = pile(((26, 42, 108), (54, 90, 170), (74, 118, 196), (176, 214, 250)), 160, -190, 1.2, 86)
    sea(s)
    return [s], [("SUN", at(-40, 48, 100), 1.7, (.74, .86, 1), .05)], (.34, .46, .95), .45


def Olympus():
    """gold cumulus framing the mountain (azimuth 0) and a golden sea"""
    p = pile(((240, 186, 146), (252, 218, 172), (254, 226, 186), (255, 250, 236)), 700, -100, 1.3, 115)
    for az, w, top in ((166, 15, 26), (-152, 11, 22), (118, 13, 30), (-110, 12, 28), (-70, 8, 24), (74, 8, 28), (-41, 10, 38), (43, 11, 44)):
        tower(p, az, top, 1500 * 1.5 * math.tan(math.radians(w)), 1500, -90)
    s = pile(((222, 156, 124), (246, 196, 146), (252, 212, 166), (255, 246, 226)), 160, -190, 1.2, 116)
    sea(s)
    return [p, s], [("SUN", at(0, 31, 100), 1.2, (1, .92, .72), .05), ("SUN", at(180, 46, 100), 1.5, (1, .94, .84), .1)], (1, .84, .7), .42


def show(name):
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    piles, lights, air_, dim = globals()[name]()
    mat = bpy.data.materials.new("cloud")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf, vc = nt.nodes["Principled BSDF"], nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    for to in ("Base Color", "Emission Color"):
        nt.links.new(vc.outputs[0], bsdf.inputs[to])
    bsdf.inputs["Emission Strength"].default_value = .16
    bsdf.inputs["Roughness"].default_value = .6
    bsdf.inputs["Specular IOR Level"].default_value = .2
    for i, p in enumerate(piles):                  # a picture needs no fused skin: the blocks as they stand, coloured and shaded like Heap.mesh
        info, col, nor = [], [], []
        me = p.h._body(p.h.blocks, info, "c%d" % i)[0].data
        for _, w, n, z0, z1, lo, hi, _ in info:
            k = np.clip((w[:, 2:3] - z0) / max(z1 - z0, 1e-6), 0, 1)
            c = (lo * (1 - k) + hi * k) / 255
            col.append(np.concatenate([np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4), np.ones((len(c), 1))], 1))
            nor.append(n / np.linalg.norm(n, axis=1)[:, None])
        me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER").data.foreach_set("color", np.concatenate(col).ravel())
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.normals_split_custom_set([tuple(q) for q in np.concatenate(nor)])
        me.materials.append(mat)
        print(name, i, len(p.h.blocks), "blocks", flush=True)
    sc = bpy.context.scene
    for kind, where, power, color, size in lights:
        d = bpy.data.lights.new("l", kind)
        d.energy, d.color = power, color
        setattr(d, "angle" if kind == "SUN" else "shadow_soft_size", size)
        o = bpy.data.objects.new("l", d)
        o.location, o.rotation_euler = where, (-Vector(where)).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(o)
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    back = sc.world.node_tree.nodes["Background"].inputs
    back[0].default_value, back[1].default_value = (*air_, 1), dim
    wide, low, high, px = VIEW.get(name, ROUND)
    cam = bpy.data.cameras.new("c")
    cam.type, cam.clip_end = "PANO", 9000
    pano = cam if hasattr(cam, "panorama_type") else cam.cycles
    pano.panorama_type = "EQUIRECTANGULAR"
    pano.latitude_min, pano.latitude_max = math.radians(low), math.radians(high)
    pano.longitude_min, pano.longitude_max = math.radians(-wide), math.radians(wide)
    down = name == "SolarFloor"
    if down:
        cam.type, cam.angle = "PERSP", math.pi / 2
    sc.camera = bpy.data.objects.new("c", cam)
    sc.camera.rotation_euler = (0, 0, math.pi / 2) if down else (math.pi / 2, 0, 0)
    sc.collection.objects.link(sc.camera)
    sc.render.engine, sc.cycles.device = "CYCLES", "CPU"
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = 40 if name == "StormPane" else 14, True, 2
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x = px
    sc.render.resolution_y = 983 if name == "StormPane" else round(px * (high - low) / 360)
    if down:
        sc.render.resolution_x = sc.render.resolution_y = 1024
    sc.render.resolution_percentage = int(os.environ.get("PERCENT", 100))
    st = sc.render.image_settings
    st.file_format, st.color_mode, st.quality = "WEBP", "RGBA", 93
    sc.render.filepath = os.path.abspath(os.path.join(RAW, "Clouds%s.webp" % (name + os.environ.get("TAG", ""))))
    bpy.ops.render.render(write_still=True)


for one in [a for a in sys.argv[sys.argv.index("--") + 1:]] if "--" in sys.argv else ("StormPane", "Dawn", "Night", "Olympus"):
    show(one)
