"""loading_pets (owner, 2026-12-26: "Rework the loading screen"): the pets that fly along with the player on the loading screen, and those that
peek out of its clouds: the game's own models in the light of tools/art/loading_scene.py (the golden sun on the right), with the dark edge
the player's figure has there.
    blender -b --factory-startup -t 4 -P tools/art/loading_pets.py -- <work folder> [name ...]      one picture a pose
    python tools/art/loading_pets.py <work folder> [out folder]                                      the pictures of assets/ui
load_dragon, load_pegasus, load_phoenix: nine poses of one wing beat, 3 x 3, as far apart in time each; load_peek: a puppy, a bunny and a chick,
eyes open and shut, 3 x 2; load_tips: the pictures of the tips, 4 x 4 (TIPS below is their order in src/first/LoadingScreen.client.luau).
Then python tools/ui_upload.py load_dragon load_pegasus load_phoenix load_peek load_tips, and their ids go into the loading screen."""
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PETS = os.path.join(ROOT, "assets", "models", "SculptPets")
FRAMES, DOWN = 9, .4  # poses of a beat, and the share of it the wings go down
# model, picture, how far the wings go up and down (degrees), how far the body leans back, how far the legs trail,
# the lens round it (0 = from its side, 90 = into its face)
FLYERS = (("NebulaDragon", "load_dragon", 34, -34, 14, 38, 34), ("RainbowPegasus", "load_pegasus", 36, -34, 12, 38, 34), ("StarlightPhoenix", "load_phoenix", 36, -36, -14, 50, 34))
PEEKS = ("CloudPuppy", "WindBunny", "SkyChick")
STILLS = ("StormDragon",)  # for the tips, from the front
CELL, BIG = 341, 512  # a pose in its picture, and as it is rendered


def wings_at(i):
    """1 = up, -1 = down, with the start of a beat at the top"""
    p = i / FRAMES
    return math.cos(math.pi * p / DOWN) if p < DOWN else -math.cos(math.pi * (p - DOWN) / (1 - DOWN))


def render(folder, names):
    quick = "quick" in names  # small and rough, for a look at the poses
    names = [n for n in names if n != "quick"]
    import bpy
    from mathutils import Euler, Matrix, Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = 6 if quick else 32, True, 2
    sc.view_settings.view_transform, sc.render.film_transparent = "Standard", True
    sc.render.resolution_x = sc.render.resolution_y = 200 if quick else BIG
    world = sc.world = bpy.data.worlds.new("air")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (.56, .70, 1, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = .68
    for way, power, colour in (((-.5, -.62, -.72), 2.5, (1, .95, .86)), ((.7, -.62, -.2), 2.4, (1, .78, .42))):  # on the side we see, and the low sun from behind
        ld = bpy.data.lights.new("sun", "SUN")
        ld.energy, ld.color, ld.angle = power, colour, math.radians(12)
        o = bpy.data.objects.new("sun", ld)
        o.rotation_euler = Vector(way).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(o)
    lens = bpy.data.objects.new("lens", bpy.data.cameras.new("lens"))
    lens.data.type = "ORTHO"
    sc.collection.objects.link(lens)
    sc.camera = lens

    def paint(attribute, glow, plain=None):
        """the models' colours are what the screen shows (sRGB numbers); a glowing part is one colour and shines; plain = one colour, lit"""
        m = bpy.data.materials.new("paint")
        m.use_nodes = True
        t, out = m.node_tree, m.node_tree.nodes["Material Output"]
        t.nodes.remove(t.nodes["Principled BSDF"])
        if glow:
            s = t.nodes.new("ShaderNodeEmission")
            s.inputs[0].default_value = (*[(v / 255) ** 2.2 for v in glow], 1)
        else:
            s, c, g = (t.nodes.new(k) for k in ("ShaderNodeBsdfDiffuse", "ShaderNodeVertexColor", "ShaderNodeGamma"))
            c.layer_name, g.inputs[1].default_value = attribute, 2.2
            t.links.new(c.outputs[0], g.inputs[0])
            if plain:
                t.links.clear()
                g.inputs[0].default_value = (*[v / 255 for v in plain], 1)
            t.links.new(g.outputs[0], s.inputs[0])
            own, both, lit = t.nodes.new("ShaderNodeEmission"), t.nodes.new("ShaderNodeAddShader"), s  # a little light of its own: no black in the gaps at the joints
            own.inputs[1].default_value = .2
            t.links.new(g.outputs[0], own.inputs[0])
            t.links.new(lit.outputs[0], both.inputs[0])
            t.links.new(own.outputs[0], both.inputs[1])
            s = both
        t.links.new(s.outputs[0], out.inputs[0])
        return m

    def load(pid):
        for o in [o for o in sc.objects if o.type in ("MESH", "EMPTY")]:
            bpy.data.objects.remove(o)
        bpy.ops.import_scene.gltf(filepath=os.path.join(PETS, pid + ".glb"))
        bpy.context.view_layer.update()
        rows = json.load(open(os.path.join(PETS, pid + ".json"), encoding="utf-8"))["parts"]
        by = {o.name.split(".")[0]: o for o in sc.objects if o.type == "MESH"}
        rest = {n: o.matrix_world.copy() for n, o in by.items()}
        glow = {r["name"]: r.get("glow_color") for r in rows}
        for n, o in by.items():
            o.parent = None
            o.matrix_world = rest[n]
            o.data.materials.clear()
            o.data.materials.append(paint(o.data.color_attributes[0].name, glow.get(n)))

        def pose(turns, whole):
            """turns: part -> (x, y, z) degrees about its joint, in the pet's own axes; whole: the same for all of it"""
            now = {}
            for r in rows:  # a parent always stands before its children
                n = r["name"]
                if n not in by:
                    continue
                m = rest[n]
                if n in turns:
                    a = m.translation
                    m = Matrix.Translation(a) @ Euler([math.radians(v) for v in turns[n]]).to_matrix().to_4x4() @ Matrix.Translation(-a) @ m
                up = r["parent"]
                now[n] = m if up is None else now[up] @ rest[up].inverted() @ m
            w = Matrix.Rotation(math.pi, 4, "Z") @ Euler([math.radians(v) for v in whole]).to_matrix().to_4x4()  # the files look to -Y
            for n, m in now.items():
                by[n].matrix_world = w @ m
            bpy.context.view_layer.update()
        return by, pose

    def box(by):
        """the seen corners of the pet, in the lens' own right and up"""
        r, u = lens.matrix_world.col[0].xyz, lens.matrix_world.col[1].xyz
        pts = [o.matrix_world @ v.co for n, o in by.items() if not o.hide_render for v in o.data.vertices]
        a, b = [p.dot(r) for p in pts], [p.dot(u) for p in pts]
        return min(a), max(a), min(b), max(b)

    def aim(yaw, high):
        """the lens stands to the pet's right; yaw turns it toward its face, which looks to +Y"""
        a, e = math.radians(yaw), math.radians(high)
        way = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        lens.rotation_euler = (-way).to_track_quat("-Z", "Y").to_euler()
        bpy.context.view_layer.update()
        return way

    def shoot(name, middle, wide, way):
        r, u = lens.matrix_world.col[0].xyz, lens.matrix_world.col[1].xyz
        lens.location = r * middle[0] + u * middle[1] + way * 40
        lens.data.ortho_scale = wide
        sc.render.filepath = os.path.join(folder, name + ".png")
        bpy.ops.render.render(write_still=True)

    def lids(by, shut):
        for n, o in by.items():
            if n.startswith("Lid"):
                o.hide_render = not shut

    def legs(by, k):
        """k = degrees the hind ones trail; the fore ones less"""
        return {n: (k * (1 if "H" in n or n in ("LegL", "LegR") else .62) if n.startswith("Leg") else k * .58, 0, 0) for n in by if n.startswith(("Leg", "Shin"))}
    for pid, pic, up, down, pitch, trail, yaw in FLYERS:
        if names and pid not in names:
            continue
        by, pose = load(pid)
        lids(by, False)
        way, seen = aim(yaw, 8), []
        poses = []
        for i in range(FRAMES):
            w = wings_at(i)
            a = down + (up - down) * (w + 1) / 2
            t = legs(by, trail)
            for n, s in (("WingL", 1), ("WingR", -1)):
                t[n] = (0, -a * s, 0)
            t["Head"] = (pitch * .7 - 2 * w, 0, 0)
            t["Tail"] = (4 * w, 0, 0)
            poses.append((t, (-pitch, 0, 0)))
            pose(*poses[-1])
            seen.append(box(by))
        x0, x1, y0, y1 = min(s[0] for s in seen), max(s[1] for s in seen), min(s[2] for s in seen), max(s[3] for s in seen)
        wide = max(x1 - x0, y1 - y0) * 1.05
        for i, p in enumerate(poses):
            pose(*p)
            shoot("%s_%d" % (pic, i), ((x0 + x1) / 2, (y0 + y1) / 2), wide, way)
        print(pid, "studs across a picture", round(wide, 2))
    for pid in dict.fromkeys(PEEKS + STILLS):
        if names and pid not in names:
            continue
        by, pose = load(pid)
        front = 66 if pid in PEEKS else 60
        way = aim(front, 8)
        wing = {n: (0, -14 * s, 0) for n, s in (("WingL", 1), ("WingR", -1)) if n in by}
        pose(wing, (0, 0, 0))
        for shut in (False, True) if pid in PEEKS else (False,):
            lids(by, shut)
            x0, x1, y0, y1 = box(by)
            shoot("%s_%s" % (pid, "shut" if shut else "open"), ((x0 + x1) / 2, (y0 + y1) / 2), max(x1 - x0, y1 - y0) * 1.05, way)
    # what no icon of the game shows: its Sky Tree and one of the golden rings
    for name, yaw, high in (("HubSkyTree", 90, 6), ("Ring", 28, 14)):
        if names and name not in names:
            continue
        for o in [o for o in sc.objects if o.type in ("MESH", "EMPTY")]:
            bpy.data.objects.remove(o)
        if name == "Ring":
            bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=.17, major_segments=72, minor_segments=24, rotation=(0, math.pi / 2, 0))
            bpy.ops.object.shade_smooth()
            bpy.context.object.data.materials.append(paint("", None, (255, 190, 30)))
        else:
            bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, "assets", "models", "HubProps", name + ".glb"))
            bpy.context.view_layer.update()
            for o in [o for o in sc.objects if o.type == "MESH"]:
                o.data.materials.clear()
                o.data.materials.append(paint(o.data.color_attributes[0].name, (255, 226, 120) if o.name.endswith("Glow") else None))
        by = {o.name: o for o in sc.objects if o.type == "MESH"}
        way = aim(yaw, high)
        x0, x1, y0, y1 = box(by)
        shoot(name, ((x0 + x1) / 2, (y0 + y1) / 2), max(x1 - x0, y1 - y0) * 1.05, way)


if "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]
    render(os.path.abspath(a[0]), a[1:])
    sys.exit()

import numpy as np  # noqa: E402
from PIL import Image, ImageChops, ImageDraw, ImageFilter  # noqa: E402

UI = os.path.join(ROOT, "assets", "ui")
INK = (14, 28, 96)
TIPS = ("ring", "wings", "stamina", "launch", "dragon", "puppy", "merge", "shiny", "pen", "away", "tree", "train", "gift", "daily", "star", "index")


def edged(im, size, px):
    """im as large as it fits into a square, with a dark edge px wide round it"""
    im = im.crop(im.getchannel("A").point(lambda v: 255 * (v > 8)).getbbox())
    k = (size - 2 * px - 2) / max(im.size)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    o = Image.new("RGBA", (size, size))
    o.paste(im, ((size - im.width) // 2, (size - im.height) // 2))
    return rim(o, px)


def rim(o, px):
    a = o.getchannel("A")
    big = a.resize((a.width * 2, a.height * 2), Image.LANCZOS)
    for _ in range(px):  # a disc: a square and a cross by turns
        big = big.filter(ImageFilter.MaxFilter(3)) if _ % 2 else ImageChops.lighter(big.filter(ImageFilter.MaxFilter(3)), big)
        big = big.filter(ImageFilter.MaxFilter(3))
    big = big.filter(ImageFilter.GaussianBlur(1)).resize(a.size, Image.LANCZOS)
    e = Image.new("RGBA", o.size, INK + (0,))
    e.putalpha(big)
    e.alpha_composite(o)
    return e


def grid(cells, across, size, name, out):
    o = Image.new("RGBA", (1024, max(1, -(-len(cells) // across)) * size if across * size == 1024 else 1024))
    for i, c in enumerate(cells):
        o.paste(c, (i % across * size, i // across * size))
    a = np.array(o)
    a[a[..., 3] == 0, :3] = INK  # what is clear has the edge's colour, or it would show light at the rim
    Image.fromarray(a).save(os.path.join(out, name + ".png"), optimize=True)
    print("wrote", name, o.size)


def shiny(im, hues):
    """a pet in one rich colour as the game's Golden and Rainbow ones are: its light and shade stay, and its eyes"""
    a = np.array(im.convert("RGBA")).astype(float)
    light = a[..., :3].max(2) / 255
    y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    at = ((x + y) / (a.shape[0] + a.shape[1])) if len(hues) > 1 else np.zeros(x.shape)
    col = np.dstack([np.interp(at, np.linspace(.15, .85, len(hues)), [h[k] for h in hues]) for k in range(3)])
    grey = a[..., :3].mean(2) / 255
    k = np.clip((light - .3) / .2, 0, 1)[..., None]
    a[..., :3] = a[..., :3] * (1 - k) + np.clip(col * (.62 + .5 * grey[..., None]) + 90 * np.clip(grey - .85, 0, 1)[..., None], 0, 255) * k
    return Image.fromarray(a.astype(np.uint8))


def launch():
    """the launch bar with its marker in the green"""
    W, H = 560, 230
    run = ((0, (255, 84, 92)), (.3, (255, 158, 48)), (.55, (255, 212, 48)), (.72, (74, 232, 96)), (1, (40, 222, 110)))
    x = np.linspace(0, 1, W)
    c = np.dstack([np.tile(np.interp(x, [r[0] for r in run], [r[1][k] for r in run]), (H, 1)) for k in range(3)])
    c *= np.interp(np.linspace(0, 1, H), (0, .5, 1), (1.08, 1, .74))[:, None, None]
    m = Image.new("L", (W, H))
    ImageDraw.Draw(m).rounded_rectangle((8, 8, W - 9, H - 9), 52, fill=255)
    o = Image.new("RGBA", (W, H + 90))
    o.paste(Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)), (0, 45), m)
    d = ImageDraw.Draw(o)
    d.rounded_rectangle((44, 66, W - 45, 88), 11, fill=(255, 255, 255, 120))
    d.rounded_rectangle((395, 4, 475, H + 86), 40, fill=INK + (255,))
    d.rounded_rectangle((411, 20, 459, H + 70), 24, fill=(236, 255, 236, 255))
    return o.rotate(14, Image.BICUBIC, expand=True)


def pictures(folder, out):
    shot = lambda n: Image.open(os.path.join(folder, n + ".png")).convert("RGBA")  # noqa: E731
    icon = lambda n: Image.open(os.path.join(UI, n + ".png")).convert("RGBA")  # noqa: E731

    def group(*rows):
        """pictures over each other on a 512 square: (picture, middle x, middle y, size)"""
        o = Image.new("RGBA", (512, 512))
        for im, x, y, s in rows:
            im = edged(im, s, 5) if im.width != s else im
            o.alpha_composite(im, (round(x - s / 2), round(y - s / 2)))
        return o

    def fit(im, size=256):
        im = im.crop(im.getchannel("A").getbbox())
        k = (size - 4) / max(im.size)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        o = Image.new("RGBA", (size, size))
        o.paste(im, ((size - im.width) // 2, (size - im.height) // 2))
        return o
    for _, name, *_ in FLYERS:
        cells = []
        for i in range(FRAMES):  # all in one frame, so the body stays where it is
            im = shot("%s_%d" % (name, i)).resize((CELL - 8, CELL - 8), Image.LANCZOS)
            o = Image.new("RGBA", (CELL, CELL))
            o.paste(im, (4, 4))
            cells.append(rim(o, 3))
        grid(cells, 3, CELL, name, out)
    grid([edged(shot("%s_%s" % (p, k)), CELL, 4) for k in ("open", "shut") for p in PEEKS], 3, CELL, "load_peek", out)
    puppy, bunny, chick = (shot(p + "_open") for p in PEEKS)
    gold, rainbow = shiny(chick, ((255, 196, 40),)), shiny(chick, ((255, 80, 90), (255, 170, 40), (250, 230, 60), (80, 220, 110), (60, 170, 255), (190, 90, 255)))
    tip = {
        "ring": group((shot("Ring"), 256, 256, 500), (icon("rew_coin"), 262, 262, 230)), "launch": rim(fit(launch(), 512), 6),
        "dragon": group((shot("StormDragon_open"), 256, 256, 508)), "puppy": group((puppy, 256, 256, 508)),
        "merge": group((bunny, 138, 200, 262), (bunny, 374, 200, 262), (bunny, 256, 330, 350)),
        "shiny": group((rainbow, 344, 214, 330), (gold, 176, 300, 380)), "pen": group((chick, 196, 226, 390), (icon("icon_cash_stack"), 366, 370, 270)),
        "away": icon("icon_afk"), "tree": group((shot("HubSkyTree"), 256, 256, 508)), "wings": icon("icon_wings"), "stamina": icon("icon_stamina"),
        "train": icon("icon_wingpower"), "gift": icon("icon_gift"), "daily": icon("icon_daily"), "star": icon("icon_star"), "index": icon("icon_index"),
    }
    grid([fit(tip[n]) for n in TIPS], 4, 256, "load_tips", out)


if __name__ == "__main__":
    pictures(os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else UI)
    if len(sys.argv) < 3:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import jsonlock
        uses = {n: "Loading screen: a pet that flies along, nine poses of a wing beat, 3 x 3 (tools/art/loading_pets.py)." for _, n, *_ in FLYERS}
        uses["load_peek"] = "Loading screen: the pets that peek out of the clouds, eyes open and shut, 3 x 2."
        uses["load_tips"] = "Loading screen: the pictures of the tips, 4 x 4."

        def rows(all_):
            return [r for r in all_ if r["name"] not in uses] + [{"file": n + ".png", "name": n, "use": u} for n, u in uses.items()]
        jsonlock.update(os.path.join(UI, "manifest.json"), rows, [])
