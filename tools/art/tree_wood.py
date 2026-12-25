"""The Sky Tree behind its own levels (owner, 2026-12-24: "Its better to try and improve the Look of the background wing in that menu,
it doesnt really match whats happening, maybe change it so something else is in the background instead"): the tree of the hub as the
levels' own wood, in the look of the block clouds: soft-edged blocks, light heads, a shaded foot, one light from above.

    python -P tools/art/tree_wood.py [tree_bark] [tree_trunk] [tree_leaves] [--draft]
Blender renders the pieces into qa/tree/raw, then they are packed and written to assets/ui, drawn by src/client/UI/SkyTreeScreen.luau
(its WOOD holds the same cells):
    tree_bark.png     1020 x 1020: the beams a bough is laid of, COLS shapes across, ROWS headings down (level at the top, upright at
                      the foot), each lit from above for that heading. They lie along the picture, their root on the left
    tree_trunk.png    1024 x 1016: the trunk with its roots, PX px a unit, FRAME units round the heart; under it a loose tuft of leaves (PETAL)
    tree_leaves.png   1020 x 1020: a level's leaves, three heaps across in cells of LEAF px, a row a colour (green, teal, blue, violet, pink)
Bark, trunk and loose tuft are pale: the game gives them the colour of wood, of gold under the mouse, or of their bough (ImageColor3).
then python tools/ui_upload.py tree_bark tree_trunk tree_leaves"""
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RAW = os.environ.get("TREE_RAW") or os.path.join(ROOT, "qa", "tree", "raw")
BLENDER = r"C:\Users\kgsat\Documents\Scheduler\build\tools\blender-4.3.2-windows-x64\blender.exe"
NAMES = ("tree_bark", "tree_trunk", "tree_leaves")
COLS, ROWS, BEAM = 3, 6, (340, 170)              # the beams' cells
THICK, LONG = 118, 2.35                          # a beam's thickness in its cell (px), its length in thicknesses
PX, FRAME = 64, (-8.0, -7.4, 8.0, 5.8)           # the trunk's picture: px a unit; left, top, right, foot (units, y down, the heart at 0, 0)
LEAF, PETAL = (340, 204), (0, 888, 128)           # a heap's cell; the loose tuft's place and size on the trunk's sheet
G = 10.0                                         # studs a unit
FINE = 12 if "--draft" in sys.argv else 64

try:
    import bpy
except ImportError:
    bpy = None

BARK = ((120, 92, 138), (238, 222, 214))         # pale: foot and head of a block, before the game's tint
STEM = ((158, 128, 152), (240, 224, 214))        # the trunk's blocks are tall: their feet no darker than a beam's middle
PALS = (                                         # foot low, foot high, head low, head high
    ((52, 158, 112), (120, 212, 120), (166, 236, 134), (232, 255, 184)),    # green
    ((30, 142, 158), (92, 206, 204), (142, 234, 220), (222, 255, 248)),     # teal
    ((64, 120, 228), (116, 176, 255), (160, 206, 255), (238, 248, 255)),    # blue
    ((122, 94, 218), (180, 150, 248), (212, 188, 255), (248, 238, 255)),    # violet
    ((216, 92, 166), (250, 160, 208), (255, 198, 226), (255, 242, 248)),    # pink
)


# ---------------------------------------------------------------- the pieces (inside Blender): front -Y, up +Z
def stage(samples):
    from mathutils import Vector
    import studlib as S
    sc = S.new_scene()
    for e, dv in ((2.7, (.3, .55, -1)), (.45, (-.5, 1, .1))):
        d = bpy.data.lights.new("sun", "SUN")
        d.energy, d.angle = e, .35
        o = bpy.data.objects.new("sun", d)
        o.rotation_euler = Vector(dv).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(o)
    w = sc.world.node_tree.nodes["Background"]
    w.inputs[0].default_value, w.inputs[1].default_value = (.86, .9, 1, 1), .8
    sc.render.engine = "CYCLES"
    sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = "CPU", samples, True, 2
    return sc


def put(heap, at, seen=True):
    """a heap's blocks as they lie in each other, soft-edged, each from its foot's colour to its head's (as blockkit's skins); seen=False:
    only their shade is in the picture"""
    import numpy as np
    mat = bpy.data.materials.get("wood")
    if not mat:
        mat = bpy.data.materials.new("wood")
        mat.use_nodes = True
        nt = mat.node_tree
        vc, b = nt.nodes.new("ShaderNodeVertexColor"), nt.nodes["Principled BSDF"]
        vc.layer_name = "Col"
        nt.links.new(vc.outputs[0], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = .7, .15
    info, col, nor = [], [], []
    o = heap._body(heap.blocks, info, "heap")[0]
    for _, w, n, z0, z1, lo, hi, _ in info:
        k = np.clip((w[:, 2:3] - z0) / max(z1 - z0, 1e-6), 0, 1)
        c = (lo * (1 - k) + hi * k) / 255
        col.append(np.concatenate([np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4), np.ones((len(c), 1))], 1))
        nor.append(n / np.linalg.norm(n, axis=1)[:, None])
    me = o.data
    me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER").data.foreach_set("color", np.concatenate(col).ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.normals_split_custom_set([tuple(q) for q in np.concatenate(nor)])
    me.materials.append(mat)
    o.location, o.visible_camera = at, seen


def shoot(name, centre, wide, w, h, roll=0.0):
    from blockkit import ortho
    cam = ortho(centre, wide, w, h, 0)
    cam.rotation_euler = (math.pi / 2, roll, 0)
    cam.rotation_mode = "XYZ"
    sc = bpy.context.scene
    sc.render.film_transparent = True
    sc.render.resolution_percentage = 100
    sc.render.filepath = os.path.join(RAW, name + ".png")
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)


def tree_bark():
    """a beam: long blocks in line, thinner toward its tip, with a knot or a stub; each in every heading, so its light falls from above"""
    import numpy as np
    from film_clouds import Pile
    k = G / THICK                                               # studs a pixel
    for row in range(ROWS):
        th = math.radians(90 * row / (ROWS - 1))
        a, up = np.array((math.cos(th), 0, math.sin(th))), np.array((-math.sin(th), 0, math.cos(th)))
        sc = stage(FINE)
        for col in range(COLS):
            turn = lambda q=0.0: (0, -math.degrees(th) + q, 0)
            home = a * (col - (COLS - 1) / 2) * BEAM[0] * k + np.array((0, 300.0 * col, 0))
            p = Pile(BARK, 40 + col, bevel=.17)
            add = lambda x, y, size, q=0.0, tone=None, taper=(1, 1), z=0.0: p.h.add(a * x * G + up * y * G + np.array((0, z * G, 0)), [s * G for s in size], turn(q), tone)
            L = LONG
            if col == 0:
                add(-.42, 0, (1.5, 1, 1), -1.5)
                add(.5, .0, (1.32, .9, .88), 2)
            elif col == 1:
                add(-.5, 0, (1.32, .98, 1.0), 1.5)
                add(.36, -.02, (1.6, .9, .9), -1.5)
                add(.18, .42, (.42, .5, .42), 38, None, (1, 1), -.12)      # a stub on its upper side
            else:
                add(-.28, .0, (1.78, 1, .98), .8)
                add(.72, .02, (.9, .88, .86), -3)
                add(-.1, -.36, (.62, .42, .4), -6, None, (1, 1), -.34)     # a knot on its front
            put(p.h, home)
            g = Pile(BARK, 90 + col, bevel=.17)                 # the end of the beam before it: its shade falls on this one's root
            g.h.add(-a * 1.52 * G, (1.2 * G, 1.12 * G, 1.12 * G), turn())
            put(g.h, home, False)
        bpy.context.view_layer.update()
        shoot("bark_%d" % row, (0, 0, 0), COLS * BEAM[0] * k, COLS * BEAM[0], BEAM[1], -th)


def tree_trunk():
    from film_clouds import Pile
    p = Pile(STEM, 7)
    r = p.r
    at = lambda x, y, w, h, d, turn=0.0, z=0.0, top=(1, 1), bevel=.13: p.h.add((x * G, z * G, -y * G), (w * G, d * G, h * G), (0, turn + r.uniform(-1.5, 1.5), r.uniform(-5, 5)), None, bevel * min(w, h, d) * G, top)
    # the stem: tall blocks that run into each other, the last one the neck the middle bough comes out of
    for x, y, w, h, d, top in ((0, 3.3, 6.1, 7.6, 5.0, .82), (.06, -1.9, 4.8, 6.2, 4.1, .76), (-.12, -5.1, 3.3, 4.2, 2.9, .72)):
        at(x, y, w, h, d, 0, 0, (top, .9), .1)
    # bark that stands out of its front in low, broad plates, and the shoulders the side boughs come out of
    for x, y, w, h, t, z in ((-1.75, 3.6, 2.2, 3.4, 4, -2.05), (1.9, 1.9, 1.8, 3.0, -4, -1.86), (-1.5, -1.2, 1.4, 2.6, 5, -1.62), (1.15, -3.6, 1.3, 2.2, -5, -1.3)):
        at(x, y, w, h, 1.0, t, z)
    for s in (-1, 1):
        at(s * 2.1, -1.1, 3.0, 2.1, 2.4, s * 30, .1)
        # roots: three big blocks a side, out and down into the clouds, and one to the front
        for x, y, w, h, t, z in ((2.9, 3.4, 2.2, 4.4, 24, -.3), (4.6, 4.8, 2.1, 3.6, 50, -.5), (6.4, 5.7, 1.8, 3.0, 68, -.3), (1.7, 5.4, 2.0, 3.0, 12, -2.6)):
            at(s * (x + r.uniform(-.2, .2)), y, w, h, w, -s * t, z, (.86, .9))
    stage(FINE)
    put(p.h, (0, 0, 0))
    bpy.context.view_layer.update()
    x0, y0, x1, y1 = FRAME
    shoot("trunk", ((x0 + x1) / 2 * G, 0, -(y0 + y1) / 2 * G), (x1 - x0) * G, round((x1 - x0) * PX), round((y1 - y0) * PX))
    stage(FINE)
    p = Pile(((190, 194, 208), (250, 250, 255)), 80, tilt=9, bevel=.19)
    for x, y, z, s in ((-2.4, 0, .2, 11.5), (2.6, 2, 5, 8), (5.8, -3, -2.6, 8)):
        p.put(x, y, z, s, (1.08, 1, .94))
    put(p.h, (0, 0, 0))
    bpy.context.view_layer.update()
    shoot("petal", (0, 0, 0), 22.0, PETAL[2], PETAL[2])


def tree_leaves():
    from film_clouds import Pile, air
    # { across, deep, up, size } of a heap's blocks, big ones first
    shapes = (((0, 0, 0, 16), (-9.5, 1, -1.5, 11.5), (9.5, 0, -1.8, 12), (2.5, 2, 7, 11.5), (-5.5, 2, 6, 8.5), (-14, 2, 1.5, 6), (13.5, 2, 4, 6.5), (-3.5, -7, -4.5, 6.5), (6, -6, 2.2, 6)),
              ((-3.5, 0, .5, 15.5), (8, -1, -1, 13), (4, 2, 7.5, 10), (-12, 1, -2, 9), (-9, 3, 7, 7), (14, 2, 3.5, 6), (12.5, 1, -6, 5.5), (-1, -7, -4.8, 6), (2, -6, 4, 6)),
              ((4, 0, .5, 15.5), (-7.5, -1, -.8, 13.5), (-2, 2, 7.8, 10.5), (12.5, 1, -2.5, 8.5), (9.5, 3, 7, 7), (-14, 2, 3.8, 6), (-12.5, 1, -6, 5), (1.5, -7, -4.6, 6.5), (-3.5, -7, 3, 5.5)))
    SPAN = 37.0                                                 # studs across a cell
    for row, pal in enumerate(PALS):
        stage(FINE)
        for col, heads in enumerate(shapes):
            p = Pile(air(pal, 22, -11, 1.05), 60 + col, tilt=9, bevel=.19)
            for x, y, z, s in heads:
                p.put(x, y, z, s, (1.08, 1, .94))
            put(p.h, ((col - 1) * SPAN, 300.0 * col, 0))
        bpy.context.view_layer.update()
        shoot("leaves_%d" % row, (0, 0, 1.9), len(shapes) * SPAN, len(shapes) * LEAF[0], LEAF[1])


# ---------------------------------------------------------------- the sheets (outside Blender)
def pack(name):
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    raw = lambda n: Image.open(os.path.join(RAW, n + ".png")).convert("RGBA")
    if name == "tree_bark":
        out = Image.new("RGBA", (COLS * BEAM[0], ROWS * BEAM[1]))
        for row in range(ROWS):
            out.paste(raw("bark_%d" % row), (0, row * BEAM[1]))
        a = np.asarray(out).copy()                              # the root lies inside the beam before it: black there, and a corner may show
        a[..., :3] = np.maximum(a[..., :3], (104, 82, 118))
        out = Image.fromarray(a)
    elif name == "tree_trunk":
        out = Image.new("RGBA", (raw("trunk").width, PETAL[1] + PETAL[2]))
        out.paste(raw("trunk"), (0, 0))
        out.paste(raw("petal"), PETAL[:2])
    else:
        out = Image.new("RGBA", (3 * LEAF[0], len(PALS) * LEAF[1]))
        for row in range(len(PALS)):
            out.paste(raw("leaves_%d" % row), (0, row * LEAF[1]))
    a = np.asarray(out).copy()                                  # empty pixels take their neighbours' colour: scaled down, an edge mixes with them
    near = ndimage.distance_transform_edt(a[..., 3] == 0, return_distances=False, return_indices=True)
    a[..., :3] = a[..., :3][near[0], near[1]]
    return Image.fromarray(a)


if __name__ == "__main__":
    names = [n for n in NAMES if n in sys.argv] or list(NAMES)
    if bpy:
        sys.argv = [sys.argv[0], "--"]                          # (the kits read what stands behind the dashes)
        sys.path.insert(0, HERE)
        os.makedirs(RAW, exist_ok=True)
        for n in names:
            globals()[n]()
    else:
        r = subprocess.run([BLENDER, "-b", "--factory-startup", "-t", "4", "--python-exit-code", "1", "-P", __file__, "--", *names, *(q for q in sys.argv if q == "--draft")], capture_output=True, text=True)
        if r.returncode:
            sys.exit((r.stdout + r.stderr)[-3000:])
        out = os.environ.get("TREE_OUT") or os.path.join(ROOT, "assets", "ui")
        for n in names:
            pack(n).save(os.path.join(out, n + ".png"), optimize=True)
            print("wrote", os.path.join(out, n + ".png"))
