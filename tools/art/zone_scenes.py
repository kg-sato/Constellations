"""zone_scenes (owner, 2026-12-23: "I really liked that look of the clouds, for other parts pf the game, even if its not clouds, is
there a way to implement a similar look?"): every section's world for the cards and windows, photographed from the same blocks as its
sky (sky_clouds.py), one picture for each depth, so WindowScene can move the near things faster than the far ones.
    blender -b --factory-startup -t 4 -P tools/art/zone_scenes.py -- [name ...]           writes qa/scenes/zones/<Name>_<layer>.png
    ... -- piles [name ...]                                                               one small picture for each heap, to pick from
    ... -- Pets | Index | Road | Gifts | Forge                                            what stands behind those windows (Road: Wings)
then python tools/art/ui_scenes.py zones (or: pets, index, road, forge, gifts)"""
import math
import os
import sys

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
sys.argv = ["zone_scenes", "--"]                 # sky_clouds photographs what stands behind the dashes: nothing
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

import sky_clouds as K  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "qa", "scenes", "zones")
NAMES = ("Breeze", "Rainbow", "Thunder", "Orbit", "Lunar", "Zodiac", "Mars", "Saturn", "Cyber", "Horizon", "Olympus", "Pantheon", "Chrono", "Tree", "Lagoon", "First")
WIDE, HIGH, LOOK = 1024, 440, (62, 24)           # pixels; the lens: degrees from top to bottom, degrees up


def stage(lights, air_, dim):
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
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
    cam = bpy.data.cameras.new("c")
    cam.clip_end, cam.sensor_fit, cam.angle = 9000, "VERTICAL", math.radians(LOOK[0])
    sc.camera = bpy.data.objects.new("c", cam)
    sc.camera.rotation_euler = (math.pi / 2 + math.radians(LOOK[1]), 0, 0)
    sc.collection.objects.link(sc.camera)
    sc.render.engine, sc.cycles.device = "CYCLES", "CPU"
    sc.cycles.use_denoising, sc.cycles.max_bounces = True, 2
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.file_format, sc.render.image_settings.color_mode = "PNG", "RGBA"


def material(name):
    mat = bpy.data.materials.new("cloud")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf, vc = nt.nodes["Principled BSDF"], nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    for to in ("Base Color", "Emission Color"):
        nt.links.new(vc.outputs[0], bsdf.inputs[to])
    bsdf.inputs["Roughness"].default_value = .6
    bsdf.inputs["Specular IOR Level"].default_value = 0 if name in K.MATT else .2
    return mat


def solid(heap, blocks, mat, glow, name, rough=None):
    """the blocks as they stand, coloured and shaded like sky_clouds.show"""
    info, col, nor = [], [], []
    o = heap._body(blocks, info, name)[0]
    me = o.data
    for _, w, n, z0, z1, lo, hi, _ in info:
        k = np.clip((w[:, 2:3] - z0) / max(z1 - z0, 1e-6), 0, 1)
        c = (lo * (1 - k) + hi * k) / 255
        col.append(np.concatenate([np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4), np.ones((len(c), 1))], 1))
        nor.append(n / np.linalg.norm(n, axis=1)[:, None])
    me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER").data.foreach_set("color", np.concatenate(col).ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.normals_split_custom_set([tuple(q) for q in np.concatenate(nor)])
    own = mat.copy()
    of = own.node_tree.nodes["Principled BSDF"].inputs
    of["Emission Strength"].default_value = glow
    if rough:
        of["Roughness"].default_value, of["Specular IOR Level"].default_value = rough, .5
    me.materials.append(own)
    return o


def shoot(path, w, h, samples):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y, sc.cycles.samples = w, h, samples
    sc.render.filepath = os.path.abspath(path)
    bpy.ops.render.render(write_still=True)


def seen(b, wide=72):
    """whether the lens can see a block"""
    x, y, z = b[0]
    return y > 0 and abs(math.degrees(math.atan2(x, y))) < wide


def turn(b):
    """where the lens sees a block, in degrees right and up"""
    x, y, z = b[0]
    return math.degrees(math.atan2(x, y)), math.degrees(math.atan2(z, math.hypot(x, y)))


def by(az, el, r, *of):
    """the heaps `of`, `r` degrees about a point"""
    q = K.at(az, el, 1)
    return lambda i, b: i in of and math.degrees(math.acos(min(1, float(q @ np.array(b[0])) / math.dist((0, 0, 0), b[0])))) < r


def heaps(*of, out=0):
    """whole heaps, but for what lies nearer than `out` degrees to the middle"""
    return lambda i, b: i in of and abs(turn(b)[0]) > out


# What stands in front of each sky, by the number of its heap in sky_clouds.py: "near" is the bank on either side, cut in the middle; the
# others float. A block belongs to the first that wants it, "gone" to none (a copy of the picture stands there), and the rest is the sky's.
CUTS = {
    "Breeze": (("isle", lambda i, b: by(-41, 34, 12.6, 3)(i, b) or i == 4 and -47 < turn(b)[0] < -34 and turn(b)[1] < 36), ("gone", heaps(3, 4)), ("near", heaps(0))),
    "Rainbow": (("puff", by(22, 21, 9, 1)), ("near", heaps(0))),
    "Thunder": (("near", heaps(0, out=33)),),
    "Orbit": (("moon", by(-14, 28, 4.5, 5)), ("near", heaps(7))),
    "Lunar": (("near", heaps(7)),),
    "Zodiac": (("wing", lambda i, b: i == 8 and b[0][0] < 0), ("gone", heaps(8)), ("near", heaps(6))),
    "Mars": (("rock", by(-26, 24, 6, 7, 8)), ("rock2", by(24, 46, 5.5, 7, 8)), ("gone", lambda i, b: i == 8 or i == 7 and any(by(*q, 7)(i, b) for q in ((34, 18, 5), (-44, 44, 4), (-12, 54, 4), (14, 22, 3), (58, 30, 5), (-8, 13, 2.6), (44, 62, 4), (-52, 66, 4)))), ("puff", by(-7, 17, 14, 0)), ("near", heaps(6, 7))),
    "Saturn": (("near", heaps(6)),),
    "Cyber": (("ring", by(-30, 18, 6, 5)), ("gone", lambda i, b: any(by(*q, 5, 5)(i, b) for q in ((28, 14), (-64, 34), (60, 38), (14, 56), (-18, 46)))), ("near", heaps(0))),
    "Horizon": (("rock", by(-22, 26, 8, 6, 7)), ("gone", heaps(6, 7)), ("near", lambda i, b: i < 4 and abs(turn(b)[0]) > 32 and turn(b)[1] < 16)),
    "Olympus": (("shrine", by(-26, 40, 6, 6)), ("gone", heaps(6)), ("near", heaps(0, out=14))),
    "Pantheon": (("near", heaps(7)),),
    "Chrono": (("gear", by(24.4, 38.6, 4.2, 3, 4)), ("gone", lambda i, b: any(by(*q, 3, 4)(i, b) for q in ((-31, 45, 8), (33, 47, 9), (-60, 58, 9)))), ("near", heaps(1))),
    "Tree": (("near", lambda i, b: i in (0, 1, 2, 3, 6, 7) and math.hypot(b[0][0], b[0][1]) < 1000 and (i != 3 or turn(b)[1] > 0)),),
    "Lagoon": (("pearl", by(24, 34, 4, 7)), ("gone", lambda i, b: i == 7 and not by(0, 32.5, 8, 7)(i, b)), ("near", lambda i, b: i == 3 or i == 2 and abs(turn(b)[0]) > 22 and turn(b)[1] < 34)),
    "First": (("near", lambda i, b: i in (2, 3) and math.hypot(b[0][0], b[0][1]) < 1800 or i == 4 and turn(b)[1] < 36),),
}
# the heap whose colours the lowest clouds have, which drive by in front of all
DRIVE = {"Orbit": 7, "Lunar": 7, "Zodiac": 6, "Saturn": 6, "Horizon": 2, "Pantheon": 7, "Chrono": 8, "Tree": 10, "Lagoon": 2, "First": 4}
MORE = 1.32                                      # the banks are photographed this much wider and higher, so their cut ends never come into view


def layers(name, wide=WIDE * 3 // 2, samples=20):
    heaps_, lights, air_, dim = getattr(K, name)()
    front = heaps_[DRIVE.get(name, 0)]
    stood = len(front.h.blocks)
    for az, el, broad, crowd in ((-23, -5, 26, K.BANK), (0, -4, 30, K.BANK), (24, -6, 28, K.WISP)):
        K.cloud(front, az, el, broad, crowd)
    drive = front.h.blocks[stood:]
    del front.h.blocks[stood:]
    stage(lights, air_, dim)
    cam, mat, lens = bpy.context.scene.camera.data, material(name), math.tan(math.radians(LOOK[0] / 2))
    parts = {}
    for i, p in enumerate(heaps_):
        for b in p.h.blocks:
            if seen(b):
                parts.setdefault(next((k for k, want in CUTS[name] if want(i, b)), "sky"), {}).setdefault(i, []).append(b)
    parts["drive"] = {DRIVE.get(name, 0): drive}
    only = os.environ.get("ONLY")
    for k, of in parts.items():
        if only and k not in only.split(","):
            continue
        if k == "gone":
            continue
        made = [solid(heaps_[i].h, blocks, mat, getattr(heaps_[i], "glow", .16), "%s%d" % (k, i)) for i, blocks in of.items()]
        more = MORE if k == "near" else 1
        cam.angle = 2 * math.atan(lens * more)
        shoot(os.path.join(OUT, "%s_%s.png" % (name, k)), round(wide * more), round(wide * HIGH / WIDE * more), samples)
        print("LAYER", name, k, sum(map(len, of.values())), "blocks", flush=True)
        for o in made:
            bpy.data.objects.remove(o)


def piles(name):
    heaps, lights, air_, dim = getattr(K, name)()
    stage(lights, air_, dim)
    mat = material(name)
    for i, p in enumerate(heaps):
        blocks = [b for b in p.h.blocks if seen(b)]
        far = sorted(math.dist((0, 0, 0), b[0]) for b in blocks)
        print("PILE", name, i, len(p.h.blocks), "blocks,", len(blocks), "in sight, distance", [round(far[int(q * (len(far) - 1))]) for q in (0, .5, 1)] if far else "-", "glow", getattr(p, "glow", .16), flush=True)
        if blocks:
            o = solid(p.h, blocks, mat, getattr(p, "glow", .16), "c%d" % i)
            shoot(os.path.join(OUT, "pile_%s_%d.png" % (name, i)), 512, 220, 6)
            o.hide_render = True


# ---------------------------------------------------------------------------------------------------- the pasture behind the Pets window
MIST = ((-1.6, 2.4), (-3.4, 2.9), (-5.7, 3.4), (-8.4, 3.9), (-11.5, 4.4), (-15, 5))     # K.sea()'s rings, small enough for these lenses
LEAF = ((38, 128, 96), (104, 204, 96), (150, 228, 100), (232, 252, 140))
BARK, FENCE = ((112, 66, 72), (198, 132, 92)), ((190, 202, 242), (255, 252, 240))
PETAL, HEART = (((236, 110, 168), (255, 186, 214)), ((214, 216, 246), (255, 255, 255))), ((232, 160, 40), (255, 222, 92))


def Pets():
    """a meadow in the sky with a fence, flowers and two trees, islands with temples over a sea of cloud (the scene the window had, in blocks)"""
    P = K.Pile
    snow = K.air(((126, 150, 238), (206, 212, 252), (246, 240, 240), (255, 250, 228)), 420, -160, 1.6)
    s, far = P(snow, 301, tilt=11, bevel=.17), P(snow, 302, tilt=9, bevel=.17)
    K.sea(s, 150, MIST)                        # no nearer: it lies behind the meadow
    for az, el, wide, crowd, r in ((-24, -7, 20, K.DOME, 1500), (-11, -7, 15, K.BANK, 1900), (2, -6, 12, K.WISP, 2300), (13, -7, 16, K.BANK, 1900), (27, -7, 21, K.STACK, 1500), (-34, -5, 18, K.STACK, 1300), (36, -5, 18, K.DOME, 1300),
                                (-8, -8, 11, K.BANK, 1000), (5, -8.4, 13, K.BANK, 900), (15, -8, 10, K.DOME, 1000), (-2, -12, 15, K.BANK, 600), (9, -12, 13, K.WISP, 600), (-13, -11.6, 13, K.DOME, 640), (20, -10.4, 13, K.BANK, 700)):
        K.cloud(far, az, el, wide, crowd, r)
    land, water = P(None, 303, bevel=.15), P(None, 304, bevel=.18)
    for az, el, wide, r in ((-20.5, 4.5, 7.5, 1500), (-15.2, 6.2, 2.9, 1900), (12.8, 1.6, 5, 1600), (19.8, 5.6, 8, 1500)):
        K.isle(land, water, az, el, wide, r)
        temple(land, az, el, wide, r)
    m = P(None, 305, tilt=7, bevel=.17)
    g = m.r

    def rim(az):                                       # how high the meadow's edge stands before the clouds
        return -9.2 + 3.4 * (abs(az + 1) / 30) ** 1.5 - 1.0 * math.cos(math.radians(az * 9))

    def ground(az, k):                                 # k: 0 at the edge .. 1 under the lens
        return K.at(az, rim(az) - 24 * k ** 1.25, 330 - 250 * k)
    for i, k in enumerate(np.linspace(0, 1, 15)):
        r = 330 - 250 * k
        step = 5.2 - 1.2 * k if k < .5 else 5.4
        for az in np.arange(-44, 44.1, step):
            az += g.uniform(-.2, .2) * step + (i % 2) * step / 2
            size = r * math.radians(step) * 1.24
            c = ground(az, k) - np.array((0, 0, size * .5))
            q = g.uniform(-14, 14)
            m.h.add(c, (size * g.uniform(.95, 1.2), size * g.uniform(.95, 1.2), size * g.uniform(.86, 1.12)), (g.uniform(-7, 7), g.uniform(-7, 7), q),
                    ((52 + q, 158 + q, 92), (158 + q, 236, 104 + q / 2)))
    b = P(K.air(LEAF, 60, -60, 1.3), 306, tilt=12, bevel=.17)
    for az, k, size in ((-25, .02, 22), (-21, .0, 15), (24, .02, 20), (20, 0, 14), (28.5, .05, 24), (-29.5, .06, 24)):
        K.head(b, ground(az, k) + np.array((0, 0, size * .3)), size, (0, -1, .7), (6, 1), (.44, .6))
    f = P(None, 307, bevel=.2)

    def rail(a, b_):                                   # two bars and a post at its left end
        a, b_ = ground(a, .06), ground(b_, .06)
        long, turn = np.linalg.norm(b_ - a), math.degrees(math.atan2(b_[1] - a[1], b_[0] - a[0]))
        rise = math.degrees(math.asin((b_[2] - a[2]) / long))
        f.h.add(a + np.array((0, 0, 6)), (4.6, 4.6, 19), (0, 0, turn), FENCE)
        f.h.add(a + np.array((0, 0, 16.4)), (6, 6, 2.6), (0, 0, turn), FENCE)
        for z in (4.6, 10.6):
            f.h.add((a + b_) / 2 + np.array((0, 0, z)), (long, 2, 2.8), (0, -rise, turn), FENCE)
    for side in (-1, 1):
        posts = [side * v for v in (35, 30, 25, 20, 15, 10.4)]
        for a, b_ in zip(posts, posts[1:]):
            rail(a, b_)
        last = ground(posts[-1], .06)
        f.h.add(last + np.array((0, 0, 6)), (4.6, 4.6, 19), (0, 0, 0), FENCE)
        f.h.add(last + np.array((0, 0, 16.4)), (6, 6, 2.6), (0, 0, 0), FENCE)
    w = P(None, 308, bevel=.24)
    for i in range(22):
        az = -29 + 58 * ((i * .618) % 1)
        k = .2 + .42 * g.uniform(0, 1)
        if abs(az) < 7 and k < .3:
            continue
        c, z = ground(az, k), .019 * (330 - 250 * k) * g.uniform(.8, 1.2)
        c = c + np.array((0, 0, 1.5 * z))
        G = K.frame(az, -8) @ K.Euler((math.radians(-28), 0, g.uniform(-.4, .4))).to_matrix()
        for x, zz, tone in ((0, 0, HEART), *((math.cos(t) * .92, math.sin(t) * .92, PETAL[i % 2]) for t in np.arange(5) * math.tau / 5 + math.pi / 2)):
            e = .82 if tone is HEART else .98
            w.h.add(c + np.array(G @ Vector((x, -.25 if tone is HEART else 0, zz))) * z, (e * z, .5 * z, e * z), K.turned(G), tone)
        w.h.add(c - np.array((0, 0, 1.3 * z)), (.3 * z, .3 * z, 2 * z), (0, 0, 0), ((40, 130, 84), (110, 200, 96)))

    def tree(seed, az, r, side):
        top, wood = P(K.air(LEAF, 95, -8, 1.25), seed, tilt=12, bevel=.17), P(None, seed + 50, tilt=9, bevel=.17)
        foot = K.at(az, rim(az) - 1.4, r)
        for i in range(7):
            u = i / 6
            wood.put(foot[0] + side * (5 * u * u), foot[1], foot[2] - 6 + 58 * u, 21 - 8 * u, (1, 1, 1.15), BARK)
        for x, z in ((-13, 47), (15, 50)):
            wood.put(foot[0] + x, foot[1], foot[2] + z, 10, (1.5, 1, 1), BARK)
        for x, y, z, e in ((0, 4, 84, 46), (-28, 0, 66, 34), (27, -4, 68, 35), (-15, -6, 98, 33), (17, 0, 104, 32), (2, 0, 118, 29), (-38, 4, 84, 25), (39, 2, 86, 25), (0, -16, 68, 31)):
            K.head(top, foot + np.array((side * x, y, z)), e, (side * x / 40, -1, .5 + z / 160), (6, 1), (.4, .56))
        return [wood, top]
    for q in (s, far, m, b, w):
        q.glow = .16
    land.glow, water.glow, f.glow = .3, .55, .3
    puff = P(K.air(((126, 150, 238), (206, 212, 252), (246, 240, 240), (255, 250, 228)), 150, 0, 1.6), 312, tilt=9, bevel=.17)
    K.cloud(puff, 0, 2, 16, K.DOME, 900)
    home, falls = P(None, 316, bevel=.15), P(None, 317, bevel=.18)
    K.isle(home, falls, 0, 7, 13, 900)
    temple(home, 0, 7, 13, 900)
    wild, spray = P(None, 318, bevel=.15), P(None, 319, bevel=.18)
    K.isle(wild, spray, 0, 7, 13, 900)
    u = 2 * 900 * math.tan(math.radians(6.5)) / 6.6
    crown = P(K.air(LEAF, 5 * u, 900 * math.tan(math.radians(7)) + 2 * u, 1.2), 320, tilt=12, bevel=.17)
    stem = K.at(0, 7, 900) + np.array((-.4 * u, 0, .8 * u))
    for i in range(3):
        wild.h.add(stem + np.array((0, 0, i * .8 * u)), (.8 * u, .8 * u, 1.0 * u), (0, 0, 8 * i), BARK)
    for x, z, e in ((0, 2.9, 2.3), (-1.4, 2.3, 1.7), (1.4, 2.4, 1.7), (.2, 4.2, 1.6)):
        K.head(crown, stem + np.array((x * u, -.2 * u, z * u)), e * u, (x / 2, -1, .6), (6, 0), (.42, .58))
    home.glow = wild.glow = .3
    falls.glow = spray.glow = .55
    suns = [("SUN", K.at(56, 56, 100), 1.7, (1, .91, .7), .05), ("SUN", K.at(124, 40, 100), 1.15, (1, .9, .7), .1), ("SUN", K.at(-122, 38, 100), .75, (.94, .92, 1), .1), ("SUN", K.at(180, 30, 100), .65, (1, .94, .84), .1)]
    return {"sky": [s, far, land, water, m, b, f, w], "treel": tree(310, -29.5, 250, 1), "treer": tree(311, 30.5, 270, -1), "puff": [puff], "home": [home, falls], "wild": [wild, spray, crown]}, suns, (.56, .72, 1), .4


def temple(p, az, el, wide, r):
    """pillars under a roof on one of K.isle()'s islands"""
    u, M = 2 * r * math.tan(math.radians(wide / 2)) / 6.6, K.frame(az, el) @ K.Matrix.Rotation(math.radians(15), 3, "X")

    def put(x, y, z, size, tone=K.MARBLE):
        p.h.add(K.at(az, el, r) + np.array(M @ Vector((x, y, z))) * u, [v * u for v in size], K.turned(M), tone)
    put(.2, .2, .65, (3.5, 2.4, .5))
    for x in (-1.1, -.25, .6, 1.45):
        put(x, -.6, 1.7, (.42, .42, 1.8))
    put(.2, .5, 1.7, (2.7, 1.1, 1.7), ((150, 160, 214), (206, 212, 244)))
    for w, z in ((3.3, 2.8), (2.3, 3.25), (1.1, 3.6)):
        put(.2, .1, z, (w, 2.2, .5), K.GOLD if z > 3 else K.MARBLE)


# ---------------------------------------------------------------------------------------------------- the library behind the Index window
WOOD = (74, 42, 96), (150, 98, 128)
BOOKS = ((48, 66, 190), (102, 140, 246)), ((84, 54, 190), (142, 108, 246)), ((36, 104, 186), (88, 178, 236)), ((122, 58, 182), (186, 116, 240)), ((50, 50, 156), (92, 104, 224))
PAPER, FLAME = ((214, 190, 214), (255, 244, 232)), ((255, 176, 70), (255, 236, 160))
TRIM = (148, 92, 96), (220, 160, 112)            # the edge of a shelf: gold in the shade
LOW = -6.6                                       # the library's floor, under the lens


def lamps():
    """where the library's lamps hang: (x, y, z, size)"""
    return [(s * x, y, z, k) for s in (-1, 1) for x, y, z, k in ((9.15, 26.9, 2.3, 1), (9.9, 35.4, 2.0, 1), (10.6, 45.4, 1.6, 1.1))]


def Index():
    """the library above the clouds at night (the scene the window had, in blocks): shelves on either side, marble pillars with lamps, a stone
    floor that ends in the clouds"""
    P, g = K.Pile, np.random.default_rng(411)
    wood, books, gold, stone, tile, lamp = P(None, 411, bevel=.14), P(None, 412, bevel=.2), P(None, 413, bevel=.2), P(None, 414, bevel=.16), P(None, 415, bevel=.1), P(None, 416, bevel=.3)

    def wall(a, b, rows, foot=LOW):
        """a case of books from the floor up along the line a-b, its open side to the room"""
        a, b = np.array((*a, 0.0)), np.array((*b, 0.0))
        long, way = np.linalg.norm(b - a), (b - a) / np.linalg.norm(b - a)
        inn, turn = np.array((-way[1], way[0], 0)), math.degrees(math.atan2(way[1], way[0]))
        inn *= 1 if inn @ -a > 0 else -1                # to the lens

        def put(p, along, deep, z, size, tone, lean=0):
            p.h.add(a + way * along + inn * deep + np.array((0, 0, z)), size, (0, lean, turn), tone)
        high = 2.36
        put(wood, long / 2, -1.5, foot + rows * high / 2, (long + .5, .5, rows * high + 1), ((44, 26, 76), (84, 54, 122)))
        for x in (0, long):
            put(wood, x, -.4, foot + rows * high / 2, (.7, 2.5, rows * high + 1), WOOD)
        for i in range(rows + 1):
            z = foot + .35 + i * high
            put(wood, long / 2, -.35, z, (long + .2, 2.4, .46), WOOD)
            put(gold, long / 2, .92, z, (long + .2, .22, .3), TRIM)
            x = .5
            while i < rows and x < long - 1.1:
                kind = g.uniform(0, 1)
                if kind < .1 and x < long - 3.2:            # scrolls, or books that lie
                    for q, (w, tone) in enumerate(((2.4, PAPER), (2.1, BOOKS[g.integers(5)]), (1.8, PAPER))[:2 + int(kind < .05)]):
                        put(books, x + 1.3, -.2, z + .52 + q * .5, (w, 1.5, .48), tone)
                    x += 2.75
                    continue
                w, h = g.uniform(.62, 1.02), g.uniform(1.42, 1.86)
                tone, d = BOOKS[g.integers(5)], g.uniform(-.12, .12)
                put(books, x + w / 2, -.2 + d, z + .23 + h / 2, (w, 1.5, h), tone)
                if w > .74:
                    for q in (.22, .8):
                        put(gold, x + w / 2, -.17 + d, z + .23 + h * q, (w * 1.02, 1.5, .13), TRIM)
                x += w + .03

    def pillar(x, y, k=1.0, top=8.2):
        for z, w, h, p, tone in ((0, 3.0, .9, stone, K.MARBLE), (.8, 2.5, .7, stone, K.MARBLE), (1.35, 2.3, .4, gold, K.GOLD), (top - LOW - .3, 2.2, .4, gold, K.GOLD), (top - LOW + .25, 2.6, .75, gold, K.GOLD), (top - LOW + .95, 3.1, .7, gold, K.GOLD), (top - LOW + 1.6, 3.4, .7, stone, K.MARBLE)):
            p.h.add((x, y, LOW + z + .35), (w * k, w * k, h), (0, 0, 0), tone)
        n = 6
        tall = (top - LOW - 1.9) / n
        for i in range(n):
            stone.h.add((x, y, LOW + 1.75 + (i + .5) * tall), (1.86 * k, 1.86 * k, tall * 1.02), (0, 0, g.uniform(-3, 3)), K.MARBLE)

    def arch(y, half, foot, rise, k):
        for i in range(17):
            t = math.pi * (i + .5) / 17
            x, z = half * math.cos(t), foot + rise * math.sin(t)
            tilt = math.degrees(math.atan2(rise * math.cos(t), -half * math.sin(t)))
            step = math.pi / 17 * math.hypot(half * math.sin(t), rise * math.cos(t))
            stone.h.add((x, y, z), (step * 1.04, 2.2 * k, 1.5 * k), (0, -tilt, 0), ((120, 122, 214), (196, 200, 252)))
            gold.h.add((x * (1 - .85 * k / half), y - .3, z - .85 * k * math.sin(t)), (step, 1.9 * k, .3), (0, -tilt, 0), K.GOLD)
    for s in (-1, 1):
        wall((s * 14.6, 16.2), (s * 10.6, 27.4), 7)
        wall((s * 11.4, 30.6), (s * 10.9, 34.6), 6)
        wall((s * 12.0, 39.6), (s * 11.6, 44.4), 6)
        pillar(s * 9.8, 28.6)
        pillar(s * 10.5, 37.2)
        pillar(s * 11.2, 47.4)
    arch(28.6, 9.8, 10.0, 4.4, 1)
    arch(37.2, 10.5, 10.0, 5.6, 1)
    for x, y, z, k in lamps():
        for dz, w, h, p, tone in ((1.05, .5, .5, gold, K.GOLD), (.72, 1.25, .3, gold, K.GOLD), (0, .95, 1.15, lamp, FLAME), (-.72, 1.15, .3, gold, K.GOLD), (-1.05, .5, .4, gold, K.GOLD)):
            p.h.add((x, y, z + dz * k), (w * k, w * k, h * k), (0, 0, 0), tone)
        gold.h.add((x + math.copysign(.5, x), y + .5, z + 1.2 * k), (.35 * k, 1.6 * k, .3 * k), (0, 0, 0), K.GOLD)
    for i in range(-7, 8):                             # the floor, round at its far end
        for j in range(16):
            x, y = (i + (j % 2) / 2) * 3, 4 + j * 2.6
            if math.hypot(x, y - 14) < 24.5 or abs(x) > 8 and y < 50:
                q = g.uniform(-10, 10)
                tile.h.add((x, y, LOW - .3 + g.uniform(-.05, .05)), (2.96, 2.56, .7), (0, 0, 0), ((40 + q, 40 + q, 132 + q), (84 + q, 92 + q, 208 + q)))
    for i in range(40):                                # and its golden rim
        t = math.radians(20 + 140 * (i + .5) / 40)
        if abs(24.9 * math.cos(t)) < 9:
            gold.h.add((24.9 * math.cos(t), 14 + 24.9 * math.sin(t), LOW - .15), (24.9 * math.radians(3.5) * 1.04, .8, .7), (0, 0, math.degrees(t) + 90), K.GOLD)
    dusk = ((58, 42, 176), (104, 80, 222), (176, 146, 250), (244, 218, 255))
    near, far = P(K.air(dusk, 150, -170, 1.6), 421, tilt=11, bevel=.17), P(K.air(dusk, 360, -170, 1.6), 422, tilt=10, bevel=.17)
    K.sea(far, 170, MIST)
    for az, el, wide, crowd, r in ((-13, -4, 13, K.STACK, 1500), (14, -5, 14, K.STACK, 1500), (-5, -7, 11, K.BANK, 1700), (5, -7, 12, K.DOME, 1800), (18, 1, 12, K.STACK, 1900), (-19, 0, 12, K.DOME, 1900)):
        K.cloud(far, az, el, wide, crowd, r)
    for az, el, wide, crowd in ((-14, -12, 17, K.DOME), (14, -12.4, 18, K.DOME), (-4, -14, 17, K.BANK), (7, -14.4, 17, K.BANK)):
        K.cloud(near, az, el, wide, crowd, 800)
    wood.glow, books.glow, gold.glow, stone.glow, tile.glow, lamp.glow = .16, .2, .26, .2, .16, 1.2
    near.glow = far.glow = .3
    tile.rough = .22                                   # it mirrors the lamps a little

    def book(lift):                                    # open, seen from the front and a little above: its covers beat
        c, b, w = K.at(0, 0, 30), P(None, 431, bevel=.22), P(None, 432, bevel=.16)
        for s in (-1, 1):
            a = math.radians(lift)
            for out, up, p, size, tone in ((1.55, 0, b, (3.0, 3.9, .3), BOOKS[1]), (1.42, .34, w, (2.6, 3.5, .5), PAPER)):
                x, z = out * math.cos(a) - up * math.sin(a), out * math.sin(a) + up * math.cos(a)
                q = K.Euler((math.radians(24), 0, 0)).to_matrix() @ K.Matrix.Rotation(-s * a, 3, "Y")
                m = K.Euler((math.radians(24), 0, 0)).to_matrix() @ Vector((s * x, 0, z))
                p.h.add(c + np.array(m), size, K.turned(q), tone)
        q = K.Euler((math.radians(24), 0, 0)).to_matrix()
        b.h.add(c + np.array(q @ Vector((0, 0, -.1))), (.5, 3.9, .4), K.turned(q), K.GOLD)
        b.glow = w.glow = .34
        return [b, w]
    side, leaves = P(None, 433, bevel=.22), P(None, 434, bevel=.14)
    c, q = K.at(0, 0, 30), K.Euler((math.radians(12), math.radians(-14), math.radians(24))).to_matrix()
    for x, y, z, size, p, tone in ((0, -.62, 0, (3.2, .32, 4.2), side, BOOKS[3]), (0, .62, 0, (3.2, .32, 4.2), side, BOOKS[3]), (-1.5, 0, 0, (.34, 1.5, 4.2), side, BOOKS[3]), (.1, 0, 0, (2.8, .95, 3.8), leaves, PAPER), (0, -.66, 1.3, (3.24, .34, .34), side, K.GOLD), (0, -.66, -1.3, (3.24, .34, .34), side, K.GOLD), (.1, -.72, 0, (1.0, .34, 1.0), side, K.GOLD)):
        p.h.add(c + np.array(q @ Vector((x, y, z))), size, K.turned(q), tone)
    page = P(None, 435, bevel=.12)
    q = K.Euler((math.radians(52), math.radians(10), math.radians(18))).to_matrix()
    for i, (y, z, a) in enumerate(((-1.35, .22, 14), (-.45, .02, 4), (.45, .02, -5), (1.35, .26, -15))):
        page.h.add(c + np.array(q @ Vector((0, y, z))), (2.7, 1.0, .16), K.turned(q @ K.Matrix.Rotation(math.radians(-a), 3, "X")), PAPER)
    scroll = P(None, 436, bevel=.3)
    q = K.Euler((0, math.radians(-24), math.radians(16))).to_matrix()
    for x, w, h, tone in ((0, 4.4, 1.2, PAPER), (0, .7, 1.34, ((190, 60, 130), (250, 130, 180))), (-2.45, .4, .8, K.GOLD), (2.45, .4, .8, K.GOLD), (-2.8, .4, .44, K.GOLD), (2.8, .4, .44, K.GOLD)):
        scroll.h.add(c + np.array(q @ Vector((x, 0, 0))), (w, h, h), K.turned(q), tone)
    side.glow = leaves.glow = page.glow = scroll.glow = .34
    puff = P(K.air(dusk, 34, -20, 1.4), 437, tilt=9, bevel=.17)
    K.cloud(puff, 0, 0, 20, K.BANK, 200)
    puff.glow = .34
    lit = [("SUN", K.at(-128, 46, 100), 1.0, (.86, .88, 1), .06), ("SUN", K.at(60, 60, 100), .8, (.8, .74, 1), .1), ("SUN", K.at(180, 20, 100), .42, (.8, .84, 1), .1)]
    lit += [("POINT", (x - math.copysign(1.1, x), y - 1.0, z), 260 * k, (1, .66, .3), .5) for x, y, z, k in lamps()]
    return {"sky": [far, near, wood, books, gold, stone, tile, lamp], "book0": book(34), "book1": book(-16), "side": [side, leaves], "page": [page], "scroll": [scroll], "puff": [puff]}, lit, (.5, .52, 1), .34


def Road():
    """low over a sea of cloud, straight at the sun (the scene the Wings window had, in blocks): two banks with a lane between them"""
    P = K.Pile
    snow = ((86, 128, 240), (158, 192, 255), (226, 234, 255), (255, 250, 240))
    s, bank = P(K.air(((58, 124, 236), (104, 172, 252), (158, 206, 255), (214, 234, 255)), 20, -205, 1.3), 501, tilt=11, bevel=.17), P(K.air(snow, 10, -165, 1.5), 502, tilt=11, bevel=.17)
    K.sea(s, 190, (*MIST, (-19, 4.6), (-23.5, 5), (-28.5, 5.6)))
    g = bank.r
    for side in (-1, 1):
        for lane, (x, y, wide) in enumerate(((104, 215, 128), (250, 300, 170), (460, 420, 230), (800, 900, 330))):
            while y < 3400:
                far = math.hypot(x, y)
                K.cloud(bank, side * math.degrees(math.atan2(x * g.uniform(.94, 1.1), y)), math.degrees(math.atan2(-176 + 22 * lane, far)), 2 * math.degrees(math.atan(wide * g.uniform(.86, 1.1) / 2 / far)), (K.BANK, K.DOME, K.BANK, K.STACK)[(lane + int(g.integers(3))) % 4], far)
                y = y * 1.12 + wide * .62
    land, water, thin = P(None, 503, bevel=.15), P(None, 504, bevel=.18), P(((186, 200, 250), (255, 246, 226)), 505, bevel=.17)
    for az, el, wide, r in ((-17.5, 4.6, 8, 1500), (17.8, 3.6, 6.2, 1700), (-24.4, 3.2, 2.6, 2100), (25, 3.4, 2.4, 2100), (-11.6, 2.4, 1.8, 2300)):
        K.isle(land, water, az, el, wide, r)
        temple(land, az, el, wide, r)
    for az, el, long in ((-20, 13.4, 15), (22, 12.4, 17), (-9.6, 14.4, 8), (10.6, 15, 9), (-31, 9.6, 12), (31, 8, 11)):       # drawn out from the sun
        K.streak(thin, az, el, long, math.copysign(math.degrees(math.atan2(el, abs(az))), az))
    s.glow = bank.glow = .16
    land.glow, water.glow, thin.glow = .3, .55, .42
    puff = P(K.air(((150, 182, 252), (212, 226, 255), (244, 246, 255), (255, 250, 240)), 150, 0, 1.6), 506, tilt=9, bevel=.17)
    K.cloud(puff, 0, 2, 16, K.DOME, 900)
    puff.glow = .3
    suns = [("SUN", K.at(20, 46, 100), 2.0, (1, .93, .8), .05), ("SUN", K.at(-60, 42, 100), .7, (1, .93, .82), .1), ("SUN", K.at(176, 30, 100), .75, (.78, .88, 1), .1)]
    return {"sky": [s, bank, land, water, thin], "puff": [puff]}, suns, (.6, .76, 1), .42


BRASS, STONE, IRON, COPPER = ((176, 92, 40), (255, 196, 96)), ((112, 56, 50), (214, 132, 84)), ((78, 70, 104), (164, 160, 196)), ((150, 58, 40), (246, 138, 84))


def Forge():
    """the wing maker's forge behind an upgrade (the scene it had, in blocks): a stone arch, a pit of coals, bellows, a copper pipe, an anvil, wings of brass on chains"""
    P, g = K.Pile, np.random.default_rng(701)
    wall, stone, brass, iron, wood, coal, fire, pipe = (P(None, 701 + i, bevel=b) for i, b in enumerate((.12, .17, .24, .2, .16, .22, .25, .26)))

    def put(p, x, y, z, size, tone, turn=(0, 0, 0)):
        p.h.add((x, y, z), size, turn, tone)
    for j in range(12):                                # the back wall, and the floor
        for i in range(-10, 11):
            q = g.uniform(-6, 6)
            put(wall, (i + (j % 2) / 2) * 3.3, 36 + g.uniform(-.25, .25), -9.5 + j * 2.1, (3.24, 2, 2.04), ((52 + q, 22 + q / 2, 48 + q), (104 + q, 46 + q / 2, 70 + q)))
    for j in range(12):
        for i in range(-8, 9):
            q = g.uniform(-6, 6)
            put(wall, (i + (j % 2) / 2) * 3.2, 8 + j * 2.4, -8.6 + g.uniform(-.06, .06), (3.14, 2.34, .8), ((66 + q, 30 + q / 2, 48 + q), (132 + q, 66 + q / 2, 72 + q)))
    for s in (-1, 1):                                  # the arch: its pillars and its stones
        for i in range(8):
            put(stone, s * 9.6, 27, -7.6 + i * 2.05, (2.7 + .7 * (i == 0), 2.7 + .7 * (i == 0), 2.0), STONE, (0, 0, g.uniform(-3, 3)))
        put(brass, s * 9.6, 27, 8.9, (3.5, 3.5, .7), BRASS)
        put(brass, s * 9.6, 27, -5.6, (3.1, 3.1, .4), BRASS)
    for i in range(13):
        t = math.pi * (i + .5) / 13
        put(stone, 9.6 * math.cos(t), 27, 9.6 + 4.4 * math.sin(t), (2.5, 2.7, 2.1), STONE, (0, -math.degrees(math.atan2(4.4 * math.cos(t), -9.6 * math.sin(t))), 0))
    for i in range(22):                                # the pit
        t = math.tau * (i + .5) / 22
        put(stone, 7.2 * math.cos(t), 21 + 5.2 * math.sin(t), -7.3 + .12 * math.sin(i * 2.2), (2.3, 2.1, 2.2), STONE, (0, 0, math.degrees(math.atan2(5.2 * math.cos(t), -7.2 * math.sin(t)))))
    for i in range(70):
        t, r = i * 2.4, math.sqrt((i + .5) / 70)
        hot = i % 2 == 0
        e = g.uniform(1.0, 1.6)
        put(fire if hot else coal, 5.9 * r * math.cos(t), 21 + 4.1 * r * math.sin(t), -7.0 + .9 * (1 - r * r) + g.uniform(-.2, .2), (e, e, e * .9), ((236, 78, 20), (255, 178, 74)) if hot else ((64, 22, 34), (150, 58, 44)), tuple(g.uniform(-22, 22, 3)))

    for i in range(9):                                 # small flames
        t, r, h = 2.1 * i + .4, .3 + .55 * (i % 3) / 2, .75 + .2 * ((i * 5) % 4)
        x, y, lean = 5.6 * r * math.cos(t), 21.6 + 3.4 * r * math.sin(t), g.uniform(-.22, .22)
        for j, (w, tone) in enumerate(((1.9, ((255, 178, 60), (255, 224, 116))), (1.5, ((255, 140, 40), (255, 196, 78))), (1.0, ((248, 96, 30), (255, 156, 50))), (.6, ((222, 62, 30), (248, 116, 40))))):
            put(fire, x + lean * j * .8, y, -6.2 + h * j * .78, (w, w * .8, h), tone, (0, g.uniform(-9, 9), 30 * j))

    def chain(x, y, z0, z1):
        z, i = z0, 0
        while z > z1:
            put(iron, x, y, z, (.62, .24, .8) if i % 2 else (.24, .62, .8), IRON)
            z, i = z - .62, i + 1

    def wing(x, y, z, k, side):                        # a wing of brass: long feathers that narrow in steps, short ones over them, its arm on top
        for row, n, span, deep, wide in ((0, 7, 5.2, 0, .98), (1, 5, 4.2, .55, 1.16)):
            for i in range(n):
                u = i / (n - 1)
                long = ((3.4 + 3.6 * u) if row == 0 else (2.0 + .9 * u)) * k
                a = math.radians(side * (-10 + 30 * u))
                down = np.array((math.sin(a), 0, -math.cos(a)))
                q = np.array((x + side * (-2.2 + span * u) * k, y - (deep + .1 * i) * k, z + (.9 + 1.3 * math.sin(math.pi * (.1 + .75 * u))) * k))
                tone = ((196, 104, 44), (255, 206, 112)) if row == 0 else ((226, 140, 62), (255, 232, 158))
                for part, w in ((.5, 1), (.32, .8), (.18, .46)) if row == 0 else ((.74, 1), (.26, .66)):
                    put(brass, *(q + down * long * part / 2), (wide * w * k, .42 * k, long * part * 1.06), tone, (0, -math.degrees(a), 0))
                    q = q + down * long * part
        for i in range(6):
            u = i / 5
            put(brass, x + side * (-2.5 + 5.6 * u) * k, y - .5 * k, z + (1.15 + 1.4 * math.sin(math.pi * (.1 + .75 * u))) * k, (1.35 * k, 1.0 * k, (1.1 - .4 * u) * k), BRASS, (0, side * (-36 + 74 * u), 0))
    for x, y, z, k, side in ((-11.9, 24, 4.6, .8, -1), (12.0, 23.4, 4.4, .82, 1), (14.9, 27, .2, .74, 1)):
        wing(x, y, z, k, side)
        for q in (-1.4, 1.6):
            chain(x + side * q * k, y, 13.5, z + 2.9 * k)
    x, y = -8.0, 21.6                                  # the bellows, over the pit
    chain(x, y, 13.5, 4.1)
    put(wood, x, y, 3.4, (3.3, 2.2, .8), WOOD)
    for i in range(5):
        w = (3.0, 3.5, 3.4, 2.9, 2.2)[i]
        put(wood, x, y, 2.55 - i * .98, (w, w * .68, .82), ((120, 44, 40), (226, 104, 74)))
        put(wood, x, y, 2.06 - i * .98, (w * .78, w * .5, .3), ((84, 30, 36), (160, 70, 58)))
    for i, w in enumerate((1.7, 1.2, .8)):
        put(brass, x, y, -2.35 - i * .8, (w, w * .8, .84), BRASS)
    x, y = 8.7, 24.7                                   # a copper pipe down the other pillar, and away behind the barrels
    for i in range(7):
        put(pipe, x, y, 11.6 - i * 2.0, (1.15, 1.15, 1.98), COPPER)
        if i % 2 == 0:
            put(pipe, x, y, 11.6 - i * 2.0, (1.6, 1.5, .55), COPPER)
    put(pipe, x + .45, y, -2.1, (1.2, 1.15, 1.7), COPPER, (0, -45, 0))
    for i in range(3):
        put(pipe, x + 1.9 + i * 1.9, y, -2.75, (1.88, 1.15, 1.15), COPPER)
    put(pipe, x + 2.9, y, -2.75, (.55, 1.5, 1.6), COPPER)
    x, y, k = -9.7, 19.2, .86                          # the anvil on its block, the hammer on it
    put(wood, x, y, -7.3, (3.4, 2.8, 2.6), WOOD)
    for dx, z, size in ((0, .35, (2.9, 2.0, .7)), (0, 1.2, (1.7, 1.5, 1.2)), (-.2, 2.3, (4.2, 2.0, 1.2)), (2.3, 2.45, (1.5, 1.5, .85)), (3.3, 2.6, (.9, .9, .5))):
        put(iron, x + dx * k, y, -6.0 + z * k, tuple(v * k for v in size), IRON)
    put(iron, x - 1.2, y - .2, -3.0, (1.1, 1.7, 1.0), IRON, (0, 0, 14))
    put(wood, x + .5, y + .2, -2.95, (2.9, .42, .42), ((130, 74, 60), (226, 150, 100)), (0, 0, 14))
    for x, y, k in ((11.6, 19, 1), (14.4, 21.6, 1.25), (-14.6, 22.5, 1.1)):      # barrels of rods
        for i in range(10):
            t = math.tau * i / 10
            put(wood, x + 1.25 * k * math.cos(t), y + 1.25 * k * math.sin(t), -8.2 + 1.7 * k, (.86 * k, .5 * k, 3.4 * k), ((104, 52, 56), (196, 116, 84)), (0, 0, math.degrees(t) + 90))
            for z in (.7, 2.6):
                put(iron, x + 1.45 * k * math.cos(t), y + 1.45 * k * math.sin(t), -8.2 + z * k, (.98 * k, .26 * k, .34 * k), IRON, (0, 0, math.degrees(t) + 90))
        for i in range(4):
            put(brass if i % 2 else iron, x + .5 * k * math.cos(i * 1.7), y + .5 * k * math.sin(i * 1.7), -8.2 + 4.0 * k, (.4 * k, .4 * k, 3.2 * k), BRASS if i % 2 else IRON, (g.uniform(-9, 9), g.uniform(-9, 9), 0))
    wall.glow, stone.glow, brass.glow, iron.glow, wood.glow, coal.glow, fire.glow, pipe.glow = .14, .16, .24, .16, .18, .2, 1.05, .2

    def gear(n):                                       # n teeth of one size: its pitch radius is n / 2
        w = P(None, 710 + n, bevel=.24)
        for i in range(n):
            for r, size in ((n / 2, (1.38, .9, 1.4)), (n / 2 - 1.25, (math.tau * (n / 2 - 1.25) / n * 1.12, 1.15, 1.5))):
                t = math.tau * i / n
                w.h.add(K.at(0, 0, 44) + np.array((r * math.sin(t), 0, r * math.cos(t))), size, (0, math.degrees(t), 0), BRASS)
        for i in range(3):
            w.h.add(K.at(0, 0, 44), (n - 3, .7, 1.25), (0, 60 * i, 0), ((150, 78, 40), (232, 164, 84)))
        w.h.add(K.at(0, 0, 44) - np.array((0, .5, 0)), (2.6, 1.2, 2.6), (0, 0, 0), BRASS)
        w.h.add(K.at(0, 0, 44) - np.array((0, 1.0, 0)), (1.3, .8, 1.3), (0, 45, 0), IRON)
        w.glow = .3
        return [w]
    lit = [("POINT", (0, 21, -4.4), 1300, (1, .5, .2), 2.2), ("POINT", (0, 15, -2), 420, (1, .56, .28), 3), ("POINT", (0, 32.5, -4.5), 520, (1, .4, .2), 3), ("SUN", K.at(-140, 52, 100), .95, (1, .82, .74), .08), ("SUN", K.at(150, 40, 100), .4, (.86, .72, 1), .1)]
    return {"sky": [wall, stone, brass, iron, wood, coal, fire, pipe], "gear0": gear(12), "gear1": gear(10)}, lit, (.62, .44, .62), .3


def Gifts():
    """the sunset over the cloud sea behind the Gifts window (the scene it had, in blocks): gold where the sun stands on the left, violet to
    the right and to the foot, where the tiles lie"""
    P = K.Pile
    deep = ((42, 26, 118), (74, 48, 172), (122, 80, 214), (222, 150, 238))
    fire = ((198, 66, 150), (250, 116, 128), (255, 182, 108), (255, 234, 160))
    s, bank = P(K.air(deep, 20, -200, 1.4), 601, tilt=11, bevel=.17), P(K.air(deep, 90, -190, 1.6), 602, tilt=11, bevel=.17)
    K.sea(s, 190, (*MIST, (-19, 4.6), (-23.5, 5), (-28.5, 5.6)))
    for az, el, wide, crowd, r in ((-33, -14, 21, K.DOME, 600), (-13, -15, 19, K.BANK, 640), (6, -12, 17, K.DOME, 760), (27, -15, 22, K.DOME, 580), (41, -9, 22, K.STACK, 700), (-45, -8, 20, K.STACK, 760), (17, -7.6, 13, K.BANK, 1100), (-22, -8, 14, K.BANK, 1100), (-2, -6.6, 11, K.BANK, 1300),
                                   (33, -6, 14, K.DOME, 1300), (9, -4.6, 9, K.WISP, 1700), (24, -4.4, 10, K.BANK, 1800), (-24, -24, 26, K.BANK, 420), (4, -24, 26, K.DOME, 430), (32, -25, 28, K.BANK, 420), (47, -4, 15, K.STACK, 1500), (38, -4, 9, K.DOME, 1900)):
        K.cloud(bank, az, el, wide, crowd, r)
    warm = P(K.air(fire, 420, -90, 1.4), 603, tilt=9, bevel=.17)
    for az, el, wide, crowd, r in ((-44, -2, 20, K.STACK, 1700), (-35, -3, 15, K.DOME, 1800), (-12, -3, 15, K.DOME, 1800), (-4, -1.5, 13, K.STACK, 1900), (4, -3, 13, K.BANK, 1900), (-27, -4, 12, K.BANK, 2000), (-18, -4, 12, K.BANK, 2000), (12, -3.6, 10, K.BANK, 2100)):
        K.cloud(warm, az, el, wide, crowd, r)
    thin = P(((214, 78, 160), (255, 190, 130)), 604, bevel=.17)
    for az, el, long, way in ((7, 12, 22, 14), (-9, 8, 9, 5)):
        K.streak(thin, az, el, long, way)
    land, water = P(None, 605, bevel=.15), P(None, 606, bevel=.18)
    for az, el, wide, r in ((33, 5.4, 6, 1500), (25, 5.6, 2.6, 2000)):
        K.isle(land, water, az, el, wide, r)
        temple(land, az, el, wide, r)
    s.glow = bank.glow = .2
    warm.glow, thin.glow, land.glow, water.glow = .34, .4, .24, .5
    suns = [("SUN", K.at(-23, 15, 100), 3.4, (1, .5, .46), .05), ("SUN", K.at(50, 58, 100), .8, (.84, .7, 1), .1), ("SUN", K.at(178, 30, 100), .5, (.74, .7, 1), .1)]
    return {"sky": [s, bank, warm, thin, land, water]}, suns, (.6, .5, 1), .4


# each window's painting: its size, its lens (degrees from top to bottom, degrees up)
VIEWS = {"Pets": (Pets, 1024, 683, 44, 7), "Index": (Index, 1024, 683, 44, 0), "Road": (Road, 1024, 683, 44, -3.5), "Gifts": (Gifts, 1584, 862, 44, -5), "Forge": (Forge, 1024, 683, 44, 0)}


def window(which):
    global LOOK
    make, w, h, *look = VIEWS[which]
    LOOK = look
    parts, lights, air_, dim = make()
    stage(lights, air_, dim)
    mat, only, draft = material(which), os.environ.get("ONLY"), os.environ.get("DRAFT")
    k = .75 if draft else 1.5 if w < 1200 else 1.2
    for name, ps in parts.items():
        if only and name not in only.split(","):
            continue
        made = [solid(p.h, [b for b in p.h.blocks if seen(b, 60)], mat, getattr(p, "glow", .16), "%s%d" % (name, i), getattr(p, "rough", None)) for i, p in enumerate(ps)]
        shoot(os.path.join(OUT, "%s_%s.png" % (which, name)), round(w * k), round(h * k), 8 if draft else 24)
        print("LAYER", which, name, sum(len(p.h.blocks) for p in ps), "blocks", flush=True)
        for o in made:
            bpy.data.objects.remove(o)
    if which == "Index":                             # WindowScene's LAMP: middle in the painting (across, down, in its width), size
        t = 2 * math.tan(math.radians(look[0] / 2)) * w / h
        print("LAMPS", [(round(.5 + x / y / t, 4), round(h / w / 2 - z / y / t, 4), round(3.4 * q / y, 3)) for x, y, z, q in lamps()])


os.makedirs(OUT, exist_ok=True)
if ARGS[:1] and ARGS[0] in VIEWS:
    window(ARGS[0])
elif ARGS[:1] == ["piles"]:
    for one in ARGS[1:] or NAMES:
        piles(one)
else:
    for one in ARGS or NAMES:
        layers(one)
