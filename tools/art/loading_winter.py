"""loading_winter (owner, 2026-12-31: "remove the capybara and maybe make a festive themed version"): what the loading screen wears while
Frostfall runs. The looks of the big games' Christmas (Bubble Gum Simulator INFINITY: northern lights; Pet Simulator 99: violet night, white
hills with pines, a red hat, snow on the letters) in the game's own blocks. The clouds are the day's (loading_scene.py), turned to snow.
    python tools/art/loading_winter.py sky                                          -> load_wsky (1024 x 576, opaque), load_aurora (1024 x 512)
    python tools/art/loading_winter.py clouds                                       -> load_wfar, load_wsea, load_wheaps (sizes as by day)
    blender -b --factory-startup -t 4 -P tools/art/loading_winter.py -- <folder>    -> <folder>/pine.png, pine2.png, gifts.png, cane.png, bulb.png
    python tools/art/loading_winter.py cut <folder>                                 -> load_pines (1024 x 256, wraps), load_props (1024 x 512)
    python tools/art/loading_winter.py name <winter.png of logo_v6.py>              -> load_wtext, and its place for LOGO_WTEXT
then python tools/ui_upload.py load_wsky load_aurora load_wfar load_wsea load_wheaps load_pines load_props load_wtext, and the ids go into src/first/LoadingScreen.client.luau"""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
UI = os.path.join(ROOT, "assets", "ui")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
try:
    import bpy
except ImportError:
    bpy = None


def models(out):
    """soft blocks with snow on them: two pines hung with lights, a pile of presents, a candy cane, one bulb of the string"""
    from mathutils import Euler, Vector

    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = 40, True, 4
    sc.view_settings.view_transform, sc.render.film_transparent = "Standard", True
    w = sc.world = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value, w.node_tree.nodes["Background"].inputs[1].default_value = (.42, .5, 1, 1), .75
    for way, power, colour in (((.45, .7, -1), 3.2, (1, .97, .95)), ((-.8, .25, -.25), 1.5, (1, .62, .72))):  # the moon from the upper left, and the horizon's pink
        ld = bpy.data.lights.new("sun", "SUN")
        ld.energy, ld.color, ld.angle = power, colour, .3
        o = bpy.data.objects.new("sun", ld)
        o.rotation_euler = Vector(way).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(o)
    lens = bpy.data.objects.new("lens", bpy.data.cameras.new("lens"))
    lens.data.type = "ORTHO"
    sc.collection.objects.link(lens)
    sc.camera = lens
    mats = {}

    def mat(rgb, glow=0.0, rough=.55):
        key = (rgb, glow)
        if key not in mats:
            m = bpy.data.materials.new("m")
            m.use_nodes = True
            b = m.node_tree.nodes["Principled BSDF"]
            c = (*[(v / 255) ** 2.2 for v in rgb], 1)
            b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = c, rough
            b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = c, glow
            mats[key] = m
        return mats[key]

    def block(size, at, turn=(0, 0, 0), rgb=(255, 255, 255), glow=0.0, bev=.16):
        bpy.ops.mesh.primitive_cube_add(size=1, location=at, rotation=[math.radians(a) for a in turn])
        o = bpy.context.object
        o.scale = size
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        m = o.modifiers.new("b", "BEVEL")
        m.width, m.segments = bev * min(size) * 1.6, 4
        for p in o.data.polygons:
            p.use_smooth = True
        o.modifiers.new("n", "WEIGHTED_NORMAL")
        o.data.materials.append(mat(rgb, glow))
        return o

    SNOW, LIGHTS = (250, 252, 255), ((255, 70, 84), (255, 206, 60), (84, 200, 255), (120, 240, 110), (255, 120, 210))

    def pine(seed, tiers, wide, star):
        rnd = random.Random(seed)
        block((.9, .9, 1.4), (0, 0, .6), rgb=(132, 84, 62))
        z, turn, n = 1.2, rnd.uniform(0, 40), 0
        for i in range(tiers):
            s = wide * (1 - i / (tiers + .35))
            h = 1.15 - .06 * i
            g = (30 + 9 * i, 140 + 12 * i, 112 + 7 * i)
            block((s, s, h), (0, 0, z + h / 2), (0, 0, turn), g, bev=.14)
            for k in range(4):                       # the boughs: a smaller block on each side, lower
                a = math.radians(turn + 90 * k)
                block((s * .5, s * .5, h * .8), (s * .42 * math.cos(a), s * .42 * math.sin(a), z + h * .3), (0, 0, turn + rnd.uniform(-8, 8)), g, bev=.16)
                block((s * .5, s * .5, .26), (s * .43 * math.cos(a), s * .43 * math.sin(a), z + h * .74), (0, 0, turn + rnd.uniform(-9, 9)), SNOW, bev=.28)
            block((s * .86, s * .86, .34), (0, 0, z + h + .02), (0, 0, turn + 6), SNOW, bev=.26)
            for k in range(5 if i < tiers - 1 else 3):  # the lights, on the sides we see
                a = math.radians(-165 + 150 * (k + .5 * (i % 2)) / 4)
                r = s * (.6 + .06 * abs(math.sin(2 * (a - math.radians(turn)))))
                block((.3, .3, .34), (r * math.cos(a), r * math.sin(a), z + .3 - .1 * math.sin(k * 1.7)), (0, 0, math.degrees(a)), LIGHTS[n % 5], 1.3, .3)
                n += 1
            z += h * .86
            turn += 45
        if star:
            z += .75
            for k in range(5):
                a = math.radians(90 + 72 * k)
                block((.44, .36, .8), (.36 * math.cos(a), 0, z + .36 * math.sin(a)), (0, -math.degrees(a) + 90, 0), (255, 208, 60), .9, .2)
            block((.62, .5, .62), (0, 0, z), (0, 45, 0), (255, 226, 110), .9, .2)

    def gift(at, s, turn, box, band, lid=1.0):
        x, y, z = at
        block((s, s, s * .8), (x, y, z + s * .4), (0, 0, turn), box, bev=.09)
        block((s * 1.1, s * 1.1, s * .24), (x, y, z + s * .88), (0, 0, turn), tuple(min(255, v + 18) for v in box), bev=.16)
        for q in (0, 90):
            block((s * .24, s * 1.03, s * .82), (x, y, z + s * .4), (0, 0, turn + q), band, bev=.06)
            block((s * .24, s * 1.13, s * .26), (x, y, z + s * .88), (0, 0, turn + q), band, bev=.08)
        for e in (-1, 1):
            c, k = math.cos(math.radians(turn)), math.sin(math.radians(turn))
            block((s * .46, s * .22, s * .3), (x + e * .24 * s * c, y + e * .24 * s * k, z + s * 1.14), (0, -28 * e, turn), band, bev=.28)
        block((s * .22, s * .22, s * .2), (x, y, z + s * 1.1), (0, 0, turn), band, bev=.25)

    def gifts():
        gift((-1.35, .1, 0), 2.0, 24, (226, 44, 62), (255, 214, 74))
        gift((1.25, .25, 0), 1.7, -20, (44, 150, 236), (255, 255, 255))
        gift((.1, -1.5, 0), 1.25, 8, (60, 190, 104), (255, 92, 110))
        for x, y, s in ((-2.5, -.9, 1.1), (2.35, -.8, 1.0), (1.3, -1.5, .9), (-1.1, -1.9, .95), (.1, .9, 1.6), (-.1, -2.4, .8)):  # the snow they lie in
            block((s * 1.3, s, s * .7), (x, y, s * .1), (0, 0, x * 11), SNOW, bev=.26)

    def cane():
        n, sides, pts = 420, 96, []
        for i in range(n + 1):                          # up, and over to the left
            u = i / n * (4 + math.pi * 1.1)
            a = max(0, u - 4)
            pts.append((-1 + math.cos(a), min(u, 4) + math.sin(a), a, u))
        vs = [(x + .36 * math.cos(g) * math.cos(a), .36 * math.sin(g), z + .36 * math.cos(g) * math.sin(a)) for x, z, a, _ in pts for g in [2 * math.pi * j / sides for j in range(sides)]]
        me = bpy.data.meshes.new("cane")
        me.from_pydata(vs, [], [(i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j) for i in range(n) for j in range(sides)])
        me.materials.append(mat((228, 34, 54), 0, .25)), me.materials.append(mat((255, 255, 255), 0, .25))
        for p in me.polygons:                           # the stripes wind round it
            p.use_smooth, p.material_index = True, int((pts[p.index // sides][3] / .92 + (p.index % sides) / sides) % 1 < .5)
        sc.collection.objects.link(bpy.data.objects.new("cane", me))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.36, location=(pts[-1][0], 0, pts[-1][1]))
        bpy.context.object.data.materials.append(mat((255, 255, 255), 0, .25))
        block((1.9, 1.2, .8), (0, -.1, .1), (0, 0, 8), SNOW, bev=.26)
        block((.9, .8, .6), (-.9, -.5, 0), (0, 0, -12), SNOW, bev=.26)

    def bulb():                                         # white: the script gives each its colour
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1, location=(0, 0, -1.5))
        o = bpy.context.object
        for v in o.data.vertices:
            v.co.z *= 1.28
            k = 1 - .3 * max(0, -v.co.z / 1.28)
            v.co.x, v.co.y = v.co.x * k, v.co.y * k
        for p in o.data.polygons:
            p.use_smooth = True
        o.data.materials.append(mat((236, 236, 236), .25, .12))
        block((.8, .8, .62), (0, 0, -.2), rgb=(70, 70, 84), bev=.16)

    for name, fn, wide, tall, at in (("pine", lambda: pine(3, 6, 3.7, True), 512, 768, 4.3), ("pine2", lambda: pine(9, 5, 3.2, False), 512, 768, 3.4), ("gifts", gifts, 512, 384, 1.1), ("cane", cane, 384, 512, 2.4), ("bulb", bulb, 192, 256, -1.5)):
        if len(ARGS) > 1 and name not in ARGS[1:]:
            continue
        for o in [o for o in sc.objects if o.type == "MESH"]:
            bpy.data.objects.remove(o)
        fn()
        mid = Vector((0, 0, at))
        lens.location = mid + Vector((0, -30, 30 * math.tan(math.radians(14 if name != "bulb" else 0))))
        lens.rotation_euler = (mid - lens.location).to_track_quat("-Z", "Y").to_euler()
        lens.data.ortho_scale = {"pine": 11, "pine2": 9.4, "gifts": 7.4, "cane": 6.9, "bulb": 3.2}[name]
        sc.render.resolution_x, sc.render.resolution_y = wide, tall
        sc.render.filepath = os.path.join(out, name + ".png")
        bpy.ops.render.render(write_still=True)
        print("WROTE", name)


if bpy:
    models(os.path.abspath(ARGS[0]))
    sys.exit()

import numpy as np  # noqa: E402
from PIL import Image, ImageFilter  # noqa: E402

sys.path.insert(0, os.path.join(ROOT, "tools"))


def note(name, im, use):
    im.save(os.path.join(UI, name + ".png"), optimize=True)
    path = os.path.join(UI, "manifest.json")
    man = json.load(open(path, encoding="utf-8"))
    if name not in {e["name"] for e in man}:
        man.append({"file": name + ".png", "name": name, "use": use})
        open(path, "w", encoding="utf-8", newline="\n").write(json.dumps(man, indent=1, ensure_ascii=False) + "\n")
    print(name, im.size)


def stops(y, rows):
    at = [r[0] for r in rows]
    return np.dstack([np.interp(y, at, [r[1][k] for r in rows]) for k in range(3)])


def waves(x, seed, parts=5, low=1):
    """a soft line that wraps over x = 0 to 1"""
    r = np.random.default_rng(seed)
    return sum(np.sin(2 * np.pi * (low + k) * x + r.uniform(0, 6.3)) * r.uniform(.5, 1) / (k + 1) for k in range(parts))


def sky(w=1024, h=576):
    y, x = np.mgrid[0:h, 0:w]
    y, x = (y + .5) / h, (x + .5) / w
    a = stops(y, ((0, (20, 14, 84)), (.25, (38, 32, 142)), (.45, (74, 62, 198)), (.58, (142, 98, 226)), (.68, (232, 142, 214)), (.75, (255, 186, 196)), (.86, (128, 106, 226)), (1, (54, 50, 168))))
    dx, dy = (x - .5) * w / h, y - .7
    k = np.exp(-(np.hypot(dx * .5, dy * 1.8) / .3) ** 1.8)[..., None]               # the light on the horizon, behind the hills
    a = a + (np.array((255, 214, 190.)) - a) * .7 * k
    r = np.random.default_rng(12)
    stars = np.zeros((h, w))
    for i in range(210):
        sx, sy = r.uniform(0, w), r.uniform(0, 1) ** 1.3 * h * .58
        s = r.choice((.7, .9, 1.3), p=(.6, .3, .1))
        x0, x1, y0, y1 = int(max(sx - 6, 0)), int(min(sx + 7, w)), int(max(sy - 6, 0)), int(min(sy + 7, h))
        yy, xx = np.mgrid[y0:y1, x0:x1]
        d = np.hypot(xx - sx, yy - sy)
        stars[y0:y1, x0:x1] += r.uniform(.45, 1) * np.exp(-(d / s) ** 2) * (1 - sy / h / .62)
    a = a + (255 - a) * np.clip(stars, 0, 1)[..., None]
    note("load_wsky", Image.fromarray(np.clip(a, 0, 255).astype("uint8")), "Loading screen sky while Frostfall runs: violet night with stars.")


def aurora(w=1024, h=512):
    """curtains of northern light: bright at their foot, streaked upward, gone at the picture's sides"""
    y, x = np.mgrid[0:h, 0:w]
    y, x = (y + .5) / h, (x + .5) / w
    rgb, al = np.zeros((h, w, 3)), np.zeros((h, w))
    for i, (foot, tall, seed, low, high, power) in enumerate(((.60, .5, 1, (70, 255, 190), (90, 120, 255), .85), (.82, .55, 2, (110, 255, 214), (196, 96, 255), .95))):
        line = foot + .085 * waves(x, seed, 4)
        u = (line - y) / tall                                                       # 0 at the foot, 1 at the top
        streak = .72 + .28 * np.clip(waves(x, seed + 10, 16, 5) * .55 + .35 * waves(x, seed + 20, 24, 17), -1, 1)
        fold = .55 + .45 * np.clip(waves(x, seed + 30, 4), -1, 1)
        k = np.where(u >= 0, np.exp(-(np.maximum(u, 0) / .42) ** 1.25), np.exp(-(u / .05) ** 2)) * streak * fold * power
        k *= np.clip(y / .12, 0, 1) * np.clip(np.minimum(x, 1 - x) / .16, 0, 1) ** 1.5
        c = np.array(low, float) + (np.array(high, float) - low) * np.clip(u * 1.5, 0, 1)[..., None]
        rgb = (rgb * al[..., None] * (1 - k[..., None]) + c * k[..., None]) / np.maximum(al * (1 - k) + k, 1e-4)[..., None]
        al = al * (1 - k) + k
    im = Image.fromarray(np.dstack([rgb, np.clip(al, 0, 1) * 255]).astype("uint8"), "RGBA")
    note("load_aurora", im, "Loading screen northern lights while Frostfall runs.")


def clouds():
    """the day's clouds as snow by night: the same blocks, white on top, their depth violet, and the gold at their rims rosy"""
    for n, deep in (("far", .3), ("sea", 0), ("heaps", 0)):
        a = np.asarray(Image.open(os.path.join(UI, f"load_{n}.png")).convert("RGBA")).astype(float)
        r, b = a[..., 0], a[..., 2]
        lum = (a[..., :3] * (.5, .35, .15)).sum(2) / 255                             # the red says most: blue is full everywhere
        lo, hi = np.percentile(lum[a[..., 3] > 200], (2, 97))
        k = np.clip((lum - lo) / (hi - lo), 0, 1)
        c = stops(k, ((0, (72, 66, 190)), (.3, (122, 116, 236)), (.58, (182, 180, 255)), (.8, (228, 226, 255)), (1, (255, 255, 255))))
        gold = np.clip((r - b + 10) / 70, 0, 1)[..., None]
        c = c + (np.array((255, 226, 236.)) - c) * gold
        c = c + (np.array((176, 150, 244.)) - c) * deep                               # far off in the violet air
        note("load_w" + n, Image.fromarray(np.dstack([c, a[..., 3]]).astype("uint8"), "RGBA"), f"Loading screen clouds as snow while Frostfall runs: load_{n} in the colours of its night.")


def trim(im):
    return im.crop(im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox())


def cut(folder):
    art = {n: trim(Image.open(os.path.join(folder, n + ".png")).convert("RGBA")) for n in ("pine", "pine2", "gifts", "cane", "bulb")}
    w, h, r = 1024, 256, random.Random(5)
    strip = Image.new("RGBA", (w, h))
    for far, count, size, air in ((0, 15, (78, 120), .58), (1, 9, (120, 176), .3)):    # the woods on the hills behind, two rows deep
        for i in range(count):
            t = round(r.uniform(*size))
            im = art["pine" if far and i in (1, 5) else "pine2"]                     # two with a star are enough
            im = im.resize((max(1, round(im.width * t / im.height)), t), Image.LANCZOS)
            if r.random() < .5:
                im = im.transpose(Image.FLIP_LEFT_RIGHT)
            a = np.asarray(im).astype(float)
            a[..., :3] += (np.array((150, 122, 236)) - a[..., :3]) * air                 # the night's violet air before them
            im = Image.fromarray(a.astype("uint8"), "RGBA")
            x = round((i + r.uniform(.1, .9)) * w / count)
            y = h - t - r.randint(0, 8) + 6
            for k in (-w, 0, w):
                layer = Image.new("RGBA", (w, h))
                layer.paste(im, (x + k - im.width // 2, y))
                strip = Image.alpha_composite(strip, layer)
    note("load_pines", strip, "Loading screen snowy pines on the far hills while Frostfall runs; wraps left to right.")
    sheet, at = Image.new("RGBA", (1024, 512)), {}
    for n, x, y, t in (("pine", 2, 2, 508), ("gifts", 380, 2, 250), ("cane", 380, 258, 250), ("bulb", 640, 300, 128)):
        im = art[n].resize((round(art[n].width * t / art[n].height), t), Image.LANCZOS)
        assert not sheet.crop((x, y, x + im.width, y + t)).getbbox() and x + im.width <= 1024, n
        sheet.paste(im, (x, y))
        at[n] = (x, y, im.width, im.height)
    note("load_props", sheet, "Loading screen winter things while Frostfall runs: pine with lights, presents, candy cane, a white bulb for the string of lights.")
    print("PROPS", at)


def name(path):
    import importlib.util
    spec = importlib.util.spec_from_file_location("lb", os.path.join(ROOT, "tools", "loading_board.py"))
    src = open(spec.origin, encoding="utf-8").read()
    g = {"np": np, "Image": Image, "ImageFilter": ImageFilter}
    exec("from scipy.ndimage import distance_transform_edt\n" + src[src.index("INK"):src.index("\n", src.index("INK"))] + "\n" + src[src.index("def box("):src.index("def logo(")], g)
    im = Image.open(path).convert("RGBA")
    b = g["box"](im)
    pic, pad = g["outlined"](im.crop(b), 11)
    print("LOGO_WTEXT", [b[0] - pad - 960, b[1] - pad, pic.width, pic.height])
    k = 1024 / max(pic.size)
    note("load_wtext", pic.resize((round(pic.width * k), round(pic.height * k)), Image.LANCZOS), "Loading screen name while Frostfall runs: snow on its letters and a red hat (logo_v6.py winter).")


if __name__ == "__main__":
    if ARGS[0] == "sky":
        sky(), aurora()
    elif ARGS[0] == "clouds":
        clouds()
    else:
        {"cut": cut, "name": name}[ARGS[0]](ARGS[1])
