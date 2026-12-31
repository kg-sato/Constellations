"""The Sky Tree's pictures (owner, 2026-12-23: "I still dont like the wing icon and golden outlines for the skill tree icons"):
the yellow arm of Wing Power is one full wing of thick feathers now, and money, clover, pillar, paws, star and the heart in the
tree's middle are built and lit the same way, the way of the block clouds the owner likes: soft-edged pieces, light heads, a shaded
foot, one light from above. The names are the old ones, so every place that shows one of them changes with it.

    python -P tools/art/tree_icons.py [names...] [--draft]
Blender renders them into qa/tree/raw, then they are cut to the icons' common size (256 x 256, with a dark edge and the soft shadow of
the others, tools/ui_ai_icons.py) and written to assets/ui. --draft: small and quick, into qa/tree/cut.
then python tools/ui_upload.py icon_wingpower icon_cash icon_luck icon_pedestal icon_pets icon_paw icon_star
tree_heart is no icon of its own: tools/art/tree_nodes.py parts puts it into tree_parts."""
import glob
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RAW = os.path.join(ROOT, "qa", "tree", "raw")
BLENDER = r"C:\Users\kgsat\Documents\Scheduler\build\tools\blender-4.3.2-windows-x64\blender.exe"
FONT = next(iter(glob.glob(os.path.expanduser("~/AppData/Local/Roblox/Versions/*/content/fonts/FredokaOne-Regular.ttf"))), "")
SIZE, FINE = (512, 20) if "--draft" in sys.argv else (1024, 48)
INK = (16, 26, 92)        # UITheme's text ink, the one edge colour of the UI
EDGE, INNER = .030, .017  # the dark edge round a picture and round a part that lies in front of another, as shares of the picture

try:
    import bpy
    from mathutils import Euler, Matrix, Vector
except ImportError:       # outside Blender: the cut
    bpy = None
    import numpy as np
    from PIL import Image, ImageFilter
    from scipy import ndimage
    sys.path.insert(0, os.path.dirname(HERE))
    import ui_ai_icons as A


# ---------------------------------------------------------------- the models (inside Blender): front -Y, up +Z, about 10 units high
WHITE, WHITE_FOOT = (255, 255, 255), (196, 216, 255)


def finish(me, at, turn, colours, bevel, part="", root=None, paint=None, smooth=False):
    """puts a mesh in its place with soft edges and a colour that runs from its foot (over its middle) to its head; paint: a colour
    by the place in the piece itself instead (x and z, -1 to 1)"""
    o = bpy.data.objects.new("piece", me)
    bpy.context.scene.collection.objects.link(o)
    o["part"] = part
    o.matrix_world = (root or Matrix()) @ Matrix.LocRotScale(Vector(at), Euler(turn), None)
    if bevel:
        m = o.modifiers.new("b", "BEVEL")
        m.width, m.segments, m.limit_method, m.angle_limit = bevel, 4, "ANGLE", math.radians(28)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear()
    o.data = me
    me.polygons.foreach_set("use_smooth", [smooth or bevel > 0] * len(me.polygons))
    lin = lambda c: [(q / 255 / 12.92 if q <= 10.3 else ((q / 255 + .055) / 1.055) ** 2.4) for q in c]
    high = [(o.matrix_world @ v.co).z for v in me.vertices]
    z0, z1 = min(high), max(high)
    far = [max(abs(v.co[k]) for v in me.vertices) or 1 for k in range(3)]
    ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    for i, v in enumerate(me.vertices):
        k = (high[i] - z0) / max(z1 - z0, 1e-6)
        c = paint(v.co.x / far[0], v.co.z / far[2]) if paint else mix(*colours, k) if len(colours) == 2 else mix(*colours[:2], k * 2) if k < .5 else mix(*colours[1:], k * 2 - 1)
        ca.data[i].color = lin(c) + [1]
    m = bpy.data.materials.get("block")
    if not m:
        m = bpy.data.materials.new("block")
        m.use_nodes = True
        nt = m.node_tree
        vc, b = nt.nodes.new("ShaderNodeVertexColor"), nt.nodes["Principled BSDF"]
        vc.layer_name = "Col"
        nt.links.new(vc.outputs[0], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = .42, .35
    me.materials.clear()
    me.materials.append(m)
    return o


def block(at, size, colours, turn=(0, 0, 0), bevel=.3, part="", root=None):
    """a box; turn in degrees, bevel in units; part: its name when it lies in front and needs a dark edge of its own; root: turns
    a whole group"""
    h = [q / 2 for q in size]
    v = [(x * h[0], y * h[1], k * h[2]) for x in (-1, 1) for y in (-1, 1) for k in (-1, 1)]
    me = bpy.data.meshes.new("block")
    me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    return finish(me, at, [math.radians(q) for q in turn], colours, min(bevel, .48 * min(size)), part, root)


def disc(at, r, deep, colours, turn=(0, 0, 0), bevel=.3, wide=1.0, part="", root=None, sides=40):
    """a round piece that faces the front; wide: how much wider than high"""
    pts = [(math.cos(2 * math.pi * k / sides) * r * wide, math.sin(2 * math.pi * k / sides) * r) for k in range(sides)]
    v = [(x, s * deep / 2, y) for s in (-1, 1) for x, y in pts]
    me = bpy.data.meshes.new("disc")
    me.from_pydata(v, [], [tuple(range(sides)), tuple(range(2 * sides - 1, sides - 1, -1))] + [((k + 1) % sides, k, sides + k, sides + (k + 1) % sides) for k in range(sides)])
    return finish(me, at, [math.radians(q) for q in turn], colours, bevel, part, root)


def plate(at, outline, deep, colours, turn=0, bevel=.3, part="", root=None, paint=None):
    """a flat piece cut along an outline { x, z } (against the clock), turned in the picture's plane"""
    n = len(outline)
    v = [(x, y * deep / 2, q) for y in (-1, 1) for x, q in outline]
    me = bpy.data.meshes.new("plate")
    me.from_pydata(v, [], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [((k + 1) % n, k, n + k, n + (k + 1) % n) for k in range(n)])
    return finish(me, at, (0, -math.radians(turn), 0), colours, bevel, part, root, paint)


def pillow(at, outline, deep, colours, turn=0, soft=2.5, root=None):
    """a plump piece: its outline is where it is widest, and it bulges to the front and the back. soft: 2 is a ball, more a block"""
    n, m = len(outline), 12
    rings = [math.sin(math.pi / 2 * k / m) for k in range(1, m + 1)]
    v, f = [], []
    for side in (-1, 1):
        base = len(v)
        for s in rings:
            v += [(x * s, side * deep / 2 * max(1 - s ** soft, 0) ** (1 / soft), z * s) for x, z in outline]
        v.append((0, side * deep / 2, 0))
        for k in range(n):
            q = (k + 1) % n
            f.append((len(v) - 1, base + k, base + q)[::-side])
            f += [(base + j * n + k, base + j * n + n + k, base + j * n + n + q, base + j * n + q)[::-side] for j in range(m - 1)]
    me = bpy.data.meshes.new("pillow")
    me.from_pydata(v, [], f)
    me.validate()
    return finish(me, at, (0, -math.radians(turn), 0), colours, 0, root=root, smooth=True)


def sign(text, at, high, deep, colours, part="", root=None):
    """a letter that stands out of a face"""
    c = bpy.data.curves.new("sign", "FONT")
    c.body, c.extrude, c.offset, c.font = text, deep / 2 / high, .012, bpy.data.fonts.load(FONT)
    o = bpy.data.objects.new("sign", c)
    bpy.context.scene.collection.objects.link(o)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    xs, ys = [v.co.x for v in me.vertices], [v.co.y for v in me.vertices]
    k, mx, my = high / (max(ys) - min(ys)), (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    for v in me.vertices:
        v.co = ((v.co.x - mx) * k, -v.co.z * k, (v.co.y - my) * k)
    return finish(me, at, (0, 0, 0), colours, 0, part, root)


def mix(a, b, k):
    k = min(max(k, 0), 1)
    return [a[i] + (b[i] - a[i]) * k for i in range(3)]


def wing():
    """one wing: a bent arm of thick blocks from the shoulder (lower left) over the wrist to the tip, six long feathers that hang
    from it and a row of short white ones on their roots, the highest in front, so each lies in the soft shade of the one above it"""
    arm = ((-6.6, -5.4), (-6.2, 1.6), (-1.6, 5.6), (4.6, 6.6))

    def on(t):                                                  # a point of the arm and the way it runs there (degrees)
        a, b = (sum(k * p[q] for k, p in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), arm)) for q in (0, 1))
        u, v = (sum(k * (arm[n + 1][q] - arm[n][q]) for n, k in enumerate(((1 - t) ** 2, 2 * t * (1 - t), t * t))) for q in (0, 1))
        return a, b, math.degrees(math.atan2(v, u))

    def feather(x, y, z, to, w, bend, tip, body):
        L, a = math.hypot(to[0] - x, to[1] - z), math.degrees(math.atan2(to[1] - z, to[0] - x))
        half = ((0, .30), (.28, .45), (.58, .50), (.80, .45), (.93, .32), (1, .14))
        pts = [(u, -v) for u, v in half] + [(u, v) for u, v in reversed(half)]
        plate((x, y, z), rounded([(u * L, v * w + bend * u * (1 - u) * 4) for u, v in pts], 2), 1.7, None, a, .42, paint=lambda u, v: mix(body, tip, .05 + .95 * max(u, 0) ** 1.3))
    tips = ((10.2, 9.0), (10.4, 4.9), (9.0, 1.0), (6.2, -2.4), (2.7, -5.0), (-1.2, -6.9))
    for i, to in enumerate(tips):
        k = i / (len(tips) - 1)
        x, z, _ = on(.82 - .70 * k)
        feather(x, .85 * i, z, to, 3.8 - .5 * abs(k - .4), .45, mix((140, 200, 255), (48, 116, 246), k), mix(WHITE, (170, 206, 255), k))
        x, z, _ = on(.90 - .76 * k)
        feather(x, -5.2 + .75 * i, z, (x + (to[0] - x) * .48, z + (to[1] - z) * .48), 3.1, .2, mix((236, 246, 255), (184, 214, 255), k), WHITE)
    for t, long, high in ((.05, 3.4, 2.9), (.24, 4.0, 3.3), (.45, 4.2, 3.4), (.67, 4.0, 3.0), (.89, 3.6, 2.4)):
        x, z, a = on(t)
        block((x, -7.6 + t, z), (long, 2.6, high), ((206, 222, 255), WHITE), (0, -a, 0), .75)


def cash():
    """a bundle of notes with a paper band, and a thick coin that leans on its front"""
    green, root = ((16, 132, 52), (110, 236, 96)), Matrix.Rotation(math.radians(-13), 4, "Z")
    for i, (dx, dt) in enumerate(((.2, 3), (-.15, -2), (.12, 2), (0, 0))):
        block((dx, 0, .78 * i), (9.2, 5.6, .74), green, (0, 0, dt), .22, root=root)
    block((0, 0, 2.62), (8.2, 4.6, .5), ((60, 190, 74), (142, 246, 112)), (0, 0, 0), .16, root=root)
    disc((-3.1, 0, 2.95), .85, .4, ((20, 136, 54), (44, 170, 70)), (90, 0, 0), .12, root=root)
    block((-.9, 0, 1.25), (1.9, 5.9, 3.9), ((232, 200, 146), (255, 248, 222)), (0, 0, 0), .28, root=root)
    coin = Matrix.Translation((2.5, -4.9, .55)) @ Matrix.Rotation(math.radians(-24), 4, "X") @ Matrix.Rotation(math.radians(8), 4, "Z")
    disc((0, 0, 0), 3.25, 1.2, ((4, 120, 48), (112, 244, 104)), (0, 0, 0), .3, part="coin", root=coin)
    disc((0, -.52, 0), 2.6, .5, ((30, 172, 66), (124, 240, 110)), (0, 0, 0), .18, part="coin", root=coin)
    sign("$", (0, -1.0, 0), 4.0, .7, ((222, 240, 255), WHITE), part="coin", root=coin)


def rounded(pts, turns=3):
    """an outline with its corners cut off again and again (Chaikin), which makes them round"""
    for _ in range(turns):
        pts = [tuple(p[i] * a + q[i] * (1 - a) for i in (0, 1)) for p, q in zip(pts, [*pts[1:], pts[0]]) for a in (.75, .25)]
    return pts


def leaf_outline(size):
    """a plump heart, its lobes up"""
    pts = []
    for k in range(44):
        t = 2 * math.pi * (k + .5) / 44
        pts.append((size * .56 * math.sin(t) ** 3, size * .5 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 15.2))
    return pts[::-1]


def clover():
    """four leaves, each a thick heart with its point at the middle, and a bent stalk"""
    root = Matrix.Rotation(math.radians(8), 4, "Y")
    line = [((1 - t) ** 2 * .2 + 2 * t * (1 - t) * .9 - t * t * 1.5, -1 - 5.4 * t + .3 * t * t, .5 + .22 * t) for t in (k / 10 for k in range(11))]
    plate((0, 1.0, 0), [(x + w, z) for x, z, w in line[::-1]] + [(x - w, z - .12) for x, z, w in line], 1.5, ((10, 150, 36), (96, 226, 60)), 0, .4, root=root)
    for sx in (-1, 1):
        for sz in (-1, 1):
            pillow((sx * 2.05, .3 * sz, sz * 2.05), leaf_outline(5.1), 3.0, ((0, 124, 30), (44, 204, 40), (190, 255, 110)), {(1, 1): -45, (-1, 1): 45, (-1, -1): 135, (1, -1): -135}[(sx, sz)], root=root)


def pillar():
    """a short round column of white stone, shaded blue; no gold on it (owner, 2026-12-23)"""
    stone, shade = ((158, 178, 246), WHITE), ((122, 146, 234), (228, 236, 255))
    drum = lambda z, r, high, colours, soft: disc((0, 0, z), r, high, colours, (90, 0, 0), soft)
    drum(3.7, 4.5, 1.9, stone, .55)
    drum(2.4, 3.7, 1.1, shade, .34)
    drum(0, 2.6, 4.6, ((96, 120, 216), (160, 180, 244)), .1)
    for k in range(9):
        a = math.radians(-180 + 180 * k / 8)
        disc((2.75 * math.cos(a), 2.75 * math.sin(a), 0), .56, 4.4, stone, (90, 0, 0), .2)
    drum(-2.4, 3.7, 1.1, shade, .34)
    drum(-3.7, 4.6, 1.9, stone, .55)


def paw(colours=((224, 30, 6), (255, 104, 34), (255, 206, 140))):
    pad = ((-3.5, -2.9), (-2.3, -3.4), (0, -3.0), (2.3, -3.4), (3.5, -2.9), (4.0, -1.5), (3.2, .2), (2.0, 1.6), (.9, 2.3), (-.9, 2.3), (-2.0, 1.6), (-3.2, .2), (-4.0, -1.5))
    pillow((0, 0, -1.3), rounded([(x * 1.14, z * 1.12) for x, z in pad]), 3.6, colours)
    for s in (-1, 1):
        block((s * 4.55, 0, 1.55), (2.6, 2.6, 3.2), colours, (0, s * 16, 0), 1.12)
        block((s * 1.72, 0, 4.0), (2.8, 2.8, 3.6), colours, (0, s * 5, 0), 1.22)


def paw_green():
    paw(((0, 122, 24), (52, 206, 40), (196, 255, 124)))


def star():
    """the star in the tree's heart, with its studs and its face"""
    pts = []
    for k in range(5):
        a = math.radians(90 + 72 * k)
        for d, r in ((-11, 5.7), (11, 5.7), (36, 3.55)):
            pts.append((r * math.cos(a + math.radians(d)), r * math.sin(a + math.radians(d))))
    pillow((0, 0, 0), rounded(pts), 3.6, ((255, 140, 0), (255, 206, 16), (255, 250, 140)))
    for k in range(5):
        a = math.radians(90 + 72 * k)
        disc((4.0 * math.cos(a), -1.62, 4.0 * math.sin(a)), .68, .5, ((255, 172, 10), (255, 246, 130)), (0, 0, 0), .18)
    dark = ((30, 14, 34), (60, 34, 56))
    for s in (-1, 1):
        disc((s * 1.35, -1.7, .4), .95, .5, dark, (0, 0, 0), .14, wide=.7)
        disc((s * 1.35 - .16, -2.0, .8), .28, .2, (WHITE, WHITE), (0, 0, 0), .04)
    for k in range(31):                                         # the smile
        t = -1 + k / 15
        disc((t * .74, -1.7, -.62 - .38 * (1 - t * t)), .19, .5, dark, (0, 0, 0), .05)


def friends():
    """two block friends side by side who smile at you, the one in front with an arm round the other (the friend boost, 2026-12-25)"""
    dark, skin = ((30, 14, 34), (60, 34, 56)), ((255, 176, 20), (255, 214, 60), (255, 246, 160))
    for x, y, z, tilt, shirt, part in ((-2.5, 1.9, .5, -5, ((206, 20, 110), (255, 96, 176)), ""), (2.1, -1.2, -.5, 6, ((0, 84, 226), (64, 184, 255)), "front")):
        root = Matrix.LocRotScale(Vector((x, y, z)), Euler((0, math.radians(tilt), 0)), None)
        block((0, 0, -3.3), (5.6, 2.6, 3.8), shirt, bevel=.8, part=part, root=root)
        for s in (-1, 1):
            block((s * 3.35, 0, -3.5), (1.7, 2.3, 3.5), shirt, (0, -s * 9, 0), .7, part, root)
        block((0, 0, 1.4), (5.4, 3.4, 5.0), skin, bevel=1.35, part=part, root=root)
        for s in (-1, 1):
            disc((s * 1.15, -1.72, 1.9), .72, .3, dark, (0, 0, 0), .1, wide=.72, part=part, root=root)
            disc((s * 1.15 - .14, -1.9, 2.2), .22, .16, (WHITE, WHITE), (0, 0, 0), .04, part=part, root=root)
        for k in range(31):
            t = -1 + k / 15
            disc((t * 1.05, -1.72, .55 - .6 * (1 - t * t)), .2, .3, dark, (0, 0, 0), .05, part=part, root=root)


def thumb():
    """a thumbs up in the white glove of the QTE's hand, its gold cuff at the left (like the game, 2026-12-31)"""
    glove, gold = ((176, 204, 255), (240, 246, 255), WHITE), ((232, 120, 0), (255, 196, 20), (255, 240, 130))
    block((-3.7, .1, -1.7), (1.9, 3.6, 5.6), gold, bevel=.7)                                       # the cuff
    block((-.6, .2, -1.6), (4.9, 3.2, 5.2), glove, bevel=1.2)                                      # the back of the hand
    block((-.35, -.1, 2.1), (2.5, 2.7, 5.6), glove, (0, math.radians(9), 0), 1.2)                  # the thumb
    for k in range(4):                                                                             # four fingers, folded towards us
        block((1.5 - .12 * abs(k - 1), -1.0, .55 - 1.42 * k), (4.6 - .25 * k, 2.4, 1.5), glove, (0, 0, 0), .68, "finger%d" % k)


def airship():
    """the pet airship from its side: a chunky boat with a wing in front, under a cloud (2026-12-25; the model: airship.py)"""
    wood, gold, cloud = ((150, 78, 30), (226, 142, 70)), ((255, 146, 0), (255, 214, 50)), ((186, 206, 255), WHITE)
    for s in (-1, 1):
        block((s * 2.6, 0, 1.6), (.7, .7, 5.0), wood, (0, 0, 0), .2)
    for x, z, w, h in ((0, 4.9, 6.0, 3.8), (-4.6, 4.7, 4.2, 3.0), (4.6, 4.7, 4.2, 3.0), (-2.4, 6.4, 3.8, 2.4), (1.6, 6.7, 4.2, 2.8)):
        block((x, -.5 if z > 6 else 0, z), (w, 4.4, h), cloud, (0, 2 * x, 0), 1.15)
    hull = [(-6.6, .9), (-5.8, -2.6), (-4.0, -4.4), (2.6, -4.4), (5.6, -2.8), (7.4, .3), (8.0, 2.4), (5.6, .5)]
    plate((0, 0, 0), rounded(hull, 1), 4.6, wood, 0, .45)
    plate((0, -.4, 0), rounded([(-6.2, -1.2), (-5.7, -2.4), (5.4, -2.4), (6.3, -1.2)], 1), 4.6, ((0, 110, 236), (74, 186, 255)), 0, .3)
    plate((0, -.4, 0), rounded([(-6.9, .1), (5.4, .1), (7.0, 1.0), (8.3, 3.0), (7.4, 3.3), (5.6, 1.3), (-6.9, 1.2)], 1), 4.8, gold, 0, .35)                 # the rail, up to the prow
    block((-5.7, 0, 1.9), (1.9, 4.0, 1.9), wood, (0, 0, 0), .4)
    for i, (a, long) in enumerate(((140, 6.4), (162, 6.2), (186, 5.3), (212, 4.0))):                    # the wing: broad feathers from the shoulder back
        half = ((0, .34), (.3, .47), (.62, .5), (.84, .42), (1, .16))
        pts = [(u * long, -v * 2.2) for u, v in half] + [(u * long, v * 2.2) for u, v in reversed(half)]
        plate((2.4, -4.8 + .55 * i, -1.5), rounded(pts, 2), 1.3, None, a, .4, part="wing", paint=lambda u, v: mix(WHITE, (104, 182, 255), max(u, 0) ** 1.5))
    block((2.5, -5.6, -1.5), (2.4, 1.7, 2.6), ((206, 222, 255), WHITE), (0, 30, 0), .7, part="wing")


def crate(boards=(((186, 104, 40), (244, 168, 90)), ((166, 88, 32), (226, 146, 72)), ((202, 120, 52), (252, 184, 108))), dark=((84, 40, 24), (130, 72, 44)),
          iron=((24, 34, 92), (84, 104, 176)), gold=((255, 146, 0), (255, 214, 50)), lock=((255, 170, 0), (255, 220, 40), (255, 250, 150)), lid=None):
    """the crate the airship brings (2026-12-28, after airship.py's AirshipCrate, in its measures): walls of three planks, dark blue corner irons on gold feet, two gold
    straps over the lid and down the front, and the lock between them. lid: the colours of a lid without straps, from left to right; the better crates: ship_icons.py"""
    root, k = Matrix.Rotation(math.radians(-24), 4, "Z"), 3.1
    put = lambda at, size, col, turn=0, part="", bevel=.3: block((at[0] * k, at[2] * k, (at[1] - 1.6) * k), (size[0] * k, size[2] * k, size[1] * k), col, bevel=bevel, part=part,
                                                                 root=root @ Matrix.Rotation(math.radians(turn), 4, "Z"))
    put((0, 1.25, 0), (2.5, 2.1, 2.5), dark)
    put((0, .2, 0), (2.8, .4, 2.8), dark)
    for a in (0, 90, 180, 270):
        for i in range(3):
            put((0, .75 + .7 * i, -1.28), (2.36, .66, .22), boards[i], a)
        put((1.22, 1.3, -1.22), (.56, 2.3, .56), iron, a, bevel=.35)
        put((1.22, .3, -1.22), (.78, .56, .78), gold, a, bevel=.4)
        put((1.26, 2.62, -1.26), (.66, .68, .66), iron, a, "lid", .35)
    put((0, 2.6, 0), (3.0, .5, 3.0), dark, 0, "lid")
    if lid:
        for i, c in enumerate(lid):
            w = 2.9 / len(lid)
            put((w * (i + .5) - 1.45, 2.86, 0), (w + .02, .5, 3.16), c, 0, "lid", .35)
    else:
        for i in range(4):
            put((0, 2.95, .73 * (i - 1.5)), (2.9, .26, .71), boards[i % 3], 0, "lid")
        for x in (-.72, .72):
            put((x, 3.08, 0), (.46, .26, 3.1), gold, 0, "lid")
            put((x, 2.66, -1.56), (.46, .72, .22), gold, 0, "lid")
    for x in (-.72, .72):
        put((x, 1.25, -1.44), (.42, 1.9, .2), gold)
    put((0, 1.5, -1.54), (1.02, 1.02, .34), lock, 0, "lock", .35)
    put((0, 1.44, -1.74), (.32, .42, .1), dark, 0, "lock", .1)


def heart():
    """the tree's middle: one plump heart, without the gold frame it had. Its outline is the farthest a ray gets in two fat drops,
    which run from the lobes to the tip"""
    drops = [(s * 2.45 * (1 - t ** 1.35), 1.7 - 5.7 * t, 2.8 - 1.95 * t) for s in (-1, 1) for t in (k / 24 for k in range(25))]
    pts = []
    for k in range(160):
        c, s = math.cos(math.pi * k / 80), math.sin(math.pi * k / 80)
        far = lambda x, z, r: x * c + z * s + math.sqrt(max(r * r - (x * s - z * c) ** 2, 0)) if abs(x * s - z * c) < r else 0
        r = max(far(*d) for d in drops)
        pts.append((r * c, r * s))
    pillow((0, 0, 0), pts, 6.4, ((255, 104, 0), (255, 176, 8), (255, 250, 176)), soft=2.2)


BUILD = {"icon_wingpower": wing, "icon_cash": cash, "icon_luck": clover, "icon_pedestal": pillar, "icon_pets": paw, "icon_paw": paw_green, "icon_star": star, "icon_friends": friends, "icon_like": thumb, "icon_airship": airship, "icon_crate": crate, "tree_heart": heart}
VIEW = {"icon_cash": 34, "icon_pedestal": 24, "icon_crate": 26, "icon_airship": 8}  # how far from above it is seen (degrees), else 0
AIR = {"icon_like": (2.6, (.5, .68, 1, 1), .72), "icon_wingpower": (2.5, (.5, .68, 1, 1), .72), "icon_pedestal": (2.6, (.42, .58, 1, 1), .52), "icon_cash": (2.6, (1, .95, .97, 1), .6), "tree_heart": (3.1, (1, .9, .72, 1), .78)}  # the key light, the light all round: blue on white things


def stage(name):
    import studlib as S
    sc = S.new_scene()
    key, air, strong = AIR.get(name, (2.9, (1, .95, .97, 1), .86))
    for e, dv in ((key, (.32, .55, -1)), (.5, (-.5, 1, .1))):   # from above and a weak one from the front, as ui_block_clouds' BOLD
        d = bpy.data.lights.new("sun", "SUN")
        d.energy, d.angle = e, .35
        o = bpy.data.objects.new("sun", d)
        o.rotation_euler = Vector(dv).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(o)
    w = sc.world.node_tree.nodes["Background"]
    w.inputs[0].default_value, w.inputs[1].default_value = air, strong
    sc.render.engine = "CYCLES"                                 # its soft shade between the blocks; a few seconds a picture
    sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising = "CPU", FINE, True
    return sc


def render(names):
    sys.path.insert(0, HERE)
    from blockkit import ortho
    os.makedirs(RAW, exist_ok=True)
    for name in names:
        sc = stage(name)
        BUILD[name]()
        bpy.context.view_layer.update()
        obs = [o for o in sc.objects if o.type == "MESH"]
        e = math.radians(VIEW.get(name, 0))
        pts = [o.matrix_world @ v.co for o in obs for v in o.data.vertices]
        up = lambda p: p.z * math.cos(e) + p.y * math.sin(e)     # where a point lies in the picture
        x0, x1, y0, y1 = min(p.x for p in pts), max(p.x for p in pts), min(map(up, pts)), max(map(up, pts))
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        ortho((cx, 0, cy / math.cos(e)), 1.04 * max(x1 - x0, y1 - y0), SIZE, SIZE, VIEW.get(name, 0))
        parts = sorted({o["part"] for o in obs} - {""})
        for part in [None] + parts:                             # the picture, then each front part alone for its edge
            for o in obs:
                o.hide_render = part is not None and o["part"] != part
            sc.cycles.samples = FINE if part is None else 4
            sc.render.filepath = os.path.join(RAW, name + ("" if part is None else "_" + part) + ".png")
            bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------- the cut (outside Blender)
def run(names):
    r = subprocess.run([BLENDER, "-b", "--factory-startup", "-t", "6", "--python-exit-code", "1", "-P", __file__, "--", *names, *(q for q in sys.argv if q == "--draft")], capture_output=True, text=True)
    if r.returncode:
        sys.exit((r.stdout + r.stderr)[-3000:])


def art(name, edge=EDGE):
    """a rendered picture with its dark edge, cropped to it"""
    read = lambda f: np.asarray(Image.open(f).convert("RGBA"), np.float32) / 255
    pic, ink = read(os.path.join(RAW, name + ".png")), np.array(INK, np.float32) / 255
    wide = max(np.ptp(q) for q in np.nonzero(pic[..., 3] > .5))
    line = lambda mask, share: np.clip(share * wide / A.FIT - ndimage.distance_transform_edt(mask < .5) + .5, 0, 1) * (1 - mask)
    for f in glob.glob(os.path.join(RAW, name + "_*.png")):     # a dark line round a part that lies in front
        q = line(read(f)[..., 3], INNER)[..., None]
        pic[..., :3] = pic[..., :3] * (1 - q) + ink * q
    pic = np.pad(pic, ((60, 60), (60, 60), (0, 0)))
    a = pic[..., 3]
    q = line(a, edge)
    al = a + q
    pic = np.dstack([(pic[..., :3] * a[..., None] + ink * q[..., None]) / np.maximum(al, 1e-4)[..., None], al])
    ys, xs = np.nonzero(al > .05)
    return pic[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def cut(name):
    """fit, shadow and size as tools/ui_figma_icons.cut"""
    pic = art(name)
    h, w = pic.shape[:2]
    s = A.FIT * A.N / max(w, h)
    nw, nh = round(w * s), round(h * s)
    canvas = np.zeros((A.N, A.N, 4), np.float32)
    x0, y0 = (A.N - nw) // 2, round((A.N - nh) / 2 + A.YSHIFT * A.N / 2)
    canvas[y0:y0 + nh, x0:x0 + nw] = A._resize(pic, (nw, nh))
    a = canvas[..., 3]
    soft = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(A.SH_BLUR))
    sh = np.roll(np.asarray(soft, np.float32) / 255, A.SH_DY, 0) * A.SH_A * (1 - a)
    al = a + sh
    rgb = (canvas[..., :3] * a[..., None] + np.array(A.SH_RGB, np.float32) / 255 * sh[..., None]) / np.maximum(al, 1e-4)[..., None]
    out = (A._resize(np.dstack([rgb, al]), (256, 256)) * 255 + .5).clip(0, 255).astype(np.uint8)
    al = out[..., 3]
    assert al[:3].max() == 0 and al[:, :3].max() == 0 and al[:, -3:].max() == 0, name + " touches the edge"
    return Image.fromarray(out, "RGBA")


if __name__ == "__main__":
    names = [n for n in sys.argv if n in BUILD] or list(BUILD)
    if bpy:
        render(names)
    else:
        out = os.path.join(ROOT, "qa", "tree", "cut") if "--draft" in sys.argv else os.path.join(ROOT, "assets", "ui")
        os.makedirs(out, exist_ok=True)
        run(names)
        for n in names:
            if n != "tree_heart" or "--draft" in sys.argv:
                cut(n).save(os.path.join(out, n + ".png"))
                print("wrote", os.path.join(out, n + ".png"))
