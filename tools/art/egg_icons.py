"""The pictures on the Winter Egg's three offers (src/client/UI/EggCard.luau): one egg, a nest of three, a basket of ten. Our own egg (WinterEgg.glb), lit and cut
the way of tools/art/tree_icons.py; every egg gets a dark edge where it is seen.
    python -P tools/art/egg_icons.py [names...] [--draft]     icon_eggs_1, icon_eggs_3, icon_eggs_10 -> assets/ui (--draft: small and quick, into qa/tree/cut)
then python tools/ui_upload.py <names>"""
import glob
import json
import math
import os
import subprocess
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import tree_icons as T
from tree_icons import block, bpy, disc
if bpy:
    from tree_icons import Matrix, Vector

T.RAW = os.path.join(T.ROOT, "qa", "tree", "raw_eggs")
EGGS = os.path.join(T.ROOT, "assets", "models", "Beasts")
STRAW = (((176, 98, 20), (238, 168, 58)), ((206, 126, 28), (255, 206, 98)), ((150, 78, 18), (214, 138, 44)))
WICKER, RIM = ((150, 74, 24), (232, 146, 66)), ((112, 52, 16), (190, 108, 44))
RIBBON = ((214, 16, 84), (255, 92, 146), (255, 170, 196))


def paint(name, light):
    """the game's own colours: the numbers lie in the mesh as sRGB; light = what glows by itself"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b, vc, g = nt.nodes["Principled BSDF"], nt.nodes.new("ShaderNodeVertexColor"), nt.nodes.new("ShaderNodeGamma")
    g.inputs[1].default_value = 2.2
    nt.links.new(vc.outputs[0], g.inputs[0])
    if light:
        b.inputs["Base Color"].default_value = b.inputs["Emission Color"].default_value = [(q / 255) ** 2.2 for q in light] + [1]
        b.inputs["Emission Strength"].default_value = .55
    else:
        nt.links.new(g.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = .42, .35
    return m


def eggs(name, places):
    """copies of the egg; a place: x, y (into the picture), z, lean to the side (degrees), turn, part"""
    data = json.load(open(os.path.join(EGGS, name + ".json")))
    bpy.ops.import_scene.gltf(filepath=os.path.join(EGGS, name + ".glb"))
    glow = {q["name"]: q.get("glow_color") for q in data["parts"]}
    made = []
    for o in [o for o in bpy.context.scene.objects if "part" not in o]:
        if o.type == "MESH" and o.name in glow:                  # not the grey twins
            made.append(o)
            o.data.materials.clear()
            o.data.materials.append(paint(o.name, glow[o.name]))
        elif o.type in ("MESH", "EMPTY"):
            bpy.data.objects.remove(o)
    for n, (x, y, z, lean, turn, part) in enumerate(places):
        at = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(-lean), 4, "Y") @ Matrix.Rotation(math.radians(180 + turn), 4, "Z")
        for o in made:
            c = bpy.data.objects.new(o.name, o.data)
            c["part"] = part
            c.matrix_world = at @ o.matrix_world
            bpy.context.scene.collection.objects.link(c)
    for o in made:
        bpy.data.objects.remove(o)


def one():
    eggs("WinterEgg", [(0, 0, 0, 0, 0, "")])


def nest():
    """three in a nest of straw"""
    eggs("WinterEggSmall", [(-3.0, 1.2, .5, -13, 40, "a"), (3.0, 1.2, .5, 13, 200, "b"), (0, -1.5, .1, 0, 0, "c")])
    for row, (r, z) in enumerate(((5.0, -.9), (5.7, .1), (5.5, 1.1))):
        n = 15
        for k in range(n):
            a = 2 * math.pi * (k + .5 * row) / n
            lean = (9 if k % 2 else -8) + 5 * row
            root = Matrix.Translation((r * math.cos(a), r * .82 * math.sin(a), z)) @ Matrix.Rotation(a + math.pi / 2, 4, "Z") @ Matrix.Rotation(math.radians(lean), 4, "Y")
            block((0, 0, 0), (3.4, 1.35, 1.25), STRAW[(k + row) % 3], bevel=.3, part="nest", root=root)


def basket():
    """ten in a basket: four, three, two and one"""
    places = []
    for row in range(4):
        n = 4 - row
        for k in range(n):
            x = (k - (n - 1) / 2) * 4.35
            places.append((x, -1.6 + 1.5 * row, 1.6 + 4.2 * row, 2.0 * x, 73 * (k + 3 * row), "e%d%d" % (row, k)))
    eggs("WinterEggSmall", places)
    wide, deep = 9.7, 5.6
    for row in range(2):                                         # its woven wall, wider at the top
        z, k = .9 + 1.75 * row, .9 + .07 * row
        n = 22
        for i in range(n):
            a = 2 * math.pi * (i + .5 * (row % 2)) / n
            root = Matrix.Translation((wide * k * math.cos(a), deep * k * math.sin(a), z)) @ Matrix.Rotation(math.atan2(deep * math.cos(a), -wide * math.sin(a)), 4, "Z")
            block((0, 0, 0), (2.8, 1.3, 1.7), WICKER if (i + row) % 2 else (RIM[1], WICKER[1]), bevel=.35, part="wall", root=root)
    for i in range(26):
        a = 2 * math.pi * i / 26
        root = Matrix.Translation((wide * 1.04 * math.cos(a), deep * 1.04 * math.sin(a), 4.2)) @ Matrix.Rotation(math.atan2(deep * math.cos(a), -wide * math.sin(a)), 4, "Z")
        block((0, 0, 0), (2.9, 1.7, 1.2), RIM, bevel=.35, part="wall", root=root)
    y = -deep * 1.04 - 1.2                                        # a ribbon on its front
    for s in (-1, 1):
        block((s * 2.2, y, 3.0), (3.2, 1.2, 2.6), RIBBON, (0, s * 18, 0), .5, part="bow")
        block((s * 1.3, y + .1, .9), (1.5, .9, 3.0), RIBBON, (0, s * 20, 0), .35, part="bow")
    block((0, y - .4, 2.8), (1.7, 1.5, 1.8), RIBBON, bevel=.45, part="bow")


T.BUILD.clear()
T.BUILD.update({"icon_eggs_1": one, "icon_eggs_3": nest, "icon_eggs_10": basket})
VIEW = {"icon_eggs_1": 8, "icon_eggs_3": 20, "icon_eggs_10": 14}


def render(names):
    """as tree_icons.render, but a part's own picture is what is seen of it: the others hide it as they do in the picture"""
    sys.path.insert(0, T.HERE)
    from blockkit import ortho
    os.makedirs(T.RAW, exist_ok=True)
    for name in names:
        sc = T.stage(name)
        T.BUILD[name]()
        bpy.context.view_layer.update()
        obs = [o for o in sc.objects if o.type == "MESH"]
        e = math.radians(VIEW[name])
        pts = [o.matrix_world @ v.co for o in obs for v in o.data.vertices]
        up = lambda p: p.z * math.cos(e) + p.y * math.sin(e)
        x0, x1, y0, y1 = min(p.x for p in pts), max(p.x for p in pts), min(map(up, pts)), max(map(up, pts))
        ortho(((x0 + x1) / 2, 0, (y0 + y1) / 2 / math.cos(e)), 1.04 * max(x1 - x0, y1 - y0), T.SIZE, T.SIZE, VIEW[name])
        for part in [None] + sorted({o["part"] for o in obs} - {""}):
            for o in obs:
                o.is_holdout = part is not None and o["part"] != part
            sc.cycles.samples = T.FINE if part is None else 4
            sc.render.filepath = os.path.join(T.RAW, name + ("" if part is None else "_" + part) + ".png")
            bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    names = [n for n in sys.argv if n in T.BUILD] or list(T.BUILD)
    if bpy:
        render(names)
    else:
        draft = ["--draft"] * ("--draft" in sys.argv)
        for n in names:
            for f in glob.glob(os.path.join(T.RAW, n + ".png")) + glob.glob(os.path.join(T.RAW, n + "_*.png")):
                os.remove(f)
        r = subprocess.run([sys.executable, os.path.join(T.HERE, "turn.py"), os.path.abspath(__file__), *names, *draft], capture_output=True, text=True)
        if r.returncode or not all(os.path.exists(os.path.join(T.RAW, n + ".png")) for n in names):
            sys.exit((r.stdout + r.stderr)[-3000:])
        T.INNER = .010                                           # both sides of a seam between two eggs draw it
        out = os.path.join(T.ROOT, "qa", "tree", "cut") if draft else os.path.join(T.ROOT, "assets", "ui")
        os.makedirs(out, exist_ok=True)
        for n in names:
            T.cut(n).save(os.path.join(out, n + ".png"))
            print("wrote", os.path.join(out, n + ".png"))
