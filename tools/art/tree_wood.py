"""The Sky Tree behind its own levels (owner, 2026-12-26: "The actual tree for the skill tree doesnt take enough of the UI's width and isnt
good enough"): one grand tree of soft-edged blocks in the look of the block clouds. Its wood is carved along the curves the levels lie on
(src/client/UI/SkyTreeLayout.luau, read through tree_layout.py), so a change there means carving it again.

    python -P tools/art/tree_wood.py [trunk] [leaves] [wide] [tall] [<shape>_<Key> ...] [--draft] [--pack]
Blender renders the pieces into qa/tree/raw (--pack: only what stands there is packed again), then they are packed into assets/ui:
    tree_trunk.png              the trunk: great limbs that twist round each other and round the heart's hollow, and its roots; under it an
                                island of cloud for them to hold, a loose tuft of leaves, pale (the game tints it), and a firefly
    tree_wide_1, _2 / tree_tall_1 .. _3   the five boughs of either shape
    tree_leaves.png             the crowns: three heaps of leaves across in cells of LEAF px, a row a colour (green, teal, blue, violet, pink)
and src/client/UI/SkyTreeArt.luau gets where each piece lies on its sheet and on the tree (units).
then python tools/ui_upload.py tree_trunk tree_leaves tree_wide_1 tree_wide_2 tree_tall_1 tree_tall_2 tree_tall_3"""
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RAW = os.path.join(ROOT, "qa", "tree", "raw")
BLENDER = r"C:\Users\kgsat\Documents\Scheduler\build\tools\blender-4.3.2-windows-x64\blender.exe"
KEYS = ("Income", "Luck", "Training", "Bag", "Space")
SHEETS = {"wide": (("Income", "Luck"), ("Training", "Bag", "Space")), "tall": (("Income", "Space"), ("Luck", "Bag"), ("Training",))}    # which boughs share one
SIDE = 1024                                      # a sheet's most
TRUNK = (-11.9, -5.4, 11.9, 6.8)                 # the trunk's picture: left, top, right, foot (units, y down, the heart at 0, 0)
ISLE = (-5.6, -1.2, 5.6, 5.2)                    # an island of cloud, round its own middle
LEAF, PETAL = (340, 204), 128                    # a heap's cell; the loose tuft and the firefly
G = 10.0                                         # studs a unit
FINE = 10 if "--draft" in sys.argv else 72

try:
    import bpy
except ImportError:
    bpy = None

# foot low, foot high, head low, head high
BARK = ((74, 40, 58), (122, 70, 66), (164, 102, 74), (222, 160, 108))
VINE = ((112, 66, 68), (160, 100, 72), (214, 150, 92), (252, 214, 146))
DEEP = ((62, 28, 58), (84, 40, 62), (104, 54, 64), (132, 74, 70))            # the hollow behind the heart
CLOUD = ((92, 108, 214), (150, 170, 246), (172, 190, 246), (232, 238, 255))
PALS = (
    ((16, 118, 84), (66, 184, 92), (112, 214, 100), (226, 255, 158)),        # green
    ((8, 112, 134), (40, 178, 184), (92, 220, 206), (212, 255, 240)),        # teal
    ((36, 84, 214), (66, 142, 250), (112, 184, 255), (222, 246, 255)),       # blue
    ((92, 58, 200), (146, 104, 246), (188, 150, 255), (244, 226, 255)),      # violet
    ((196, 52, 142), (246, 110, 182), (255, 160, 208), (255, 234, 244)),     # pink
)


def frame(L, key):
    """a bough's picture: the box round its curve (units), room for its thickness and its twigs"""
    P = L["Boughs"][key]["P"]
    xs, ys = [p[0] for p in P], [p[1] for p in P]
    return min(xs) - 1.5, min(ys) - 1.5, max(xs) + 1.5, max(ys) + 1.5


# ---------------------------------------------------------------- the pieces (inside Blender): front -Y, up +Z
def stage(samples):
    from mathutils import Vector
    import studlib as S
    sc = S.new_scene()
    for e, dv in ((2.9, (.34, .5, -1)), (.5, (-.6, 1, .15))):
        d = bpy.data.lights.new("sun", "SUN")
        d.energy, d.angle = e, .3
        o = bpy.data.objects.new("sun", d)
        o.rotation_euler = Vector(dv).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(o)
    w = sc.world.node_tree.nodes["Background"]
    w.inputs[0].default_value, w.inputs[1].default_value = (.82, .88, 1, 1), .75
    sc.render.engine = "CYCLES"
    sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = "CPU", samples, True, 3
    return sc


def put(heap, at=(0, 0, 0), glow=0.0):
    """a heap's blocks as they lie in each other, soft-edged, each from its foot's colour to its head's (as blockkit's skins)"""
    import numpy as np
    name = "glow" if glow else "wood"
    mat = bpy.data.materials.get(name)
    if not mat:
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        vc, b = nt.nodes.new("ShaderNodeVertexColor"), nt.nodes["Principled BSDF"]
        vc.layer_name = "Col"
        nt.links.new(vc.outputs[0], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = .6, .2
        if glow:
            nt.links.new(vc.outputs[0], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = glow
    info, col, nor = [], [], []
    o = heap._body(heap.blocks, info, "heap")[0]
    for _, w, n, z0, z1, lo, hi, _ in info:
        k = np.clip((w[:, 2:3] - z0) / max(z1 - z0, 1e-6), 0, 1)
        c = np.clip((lo * (1 - k) + hi * k) / 255, 0, 1)
        col.append(np.concatenate([np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4), np.ones((len(c), 1))], 1))
        nor.append(n / np.linalg.norm(n, axis=1)[:, None])
    me = o.data
    me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER").data.foreach_set("color", np.concatenate(col).ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.normals_split_custom_set([tuple(q) for q in np.concatenate(nor)])
    me.materials.append(mat)
    o.location = at


def shoot(name, box, w):
    """the picture of a box of the tree (units), w px wide"""
    from blockkit import ortho
    x0, y0, x1, y1 = box
    h = round(w * (y1 - y0) / (x1 - x0))
    cam = ortho(((x0 + x1) / 2 * G, 0, -(y0 + y1) / 2 * G), (x1 - x0) * G if w >= h else (y1 - y0) * G, w, h, 0)
    sc = bpy.context.scene
    sc.render.film_transparent, sc.render.resolution_percentage = True, 100
    sc.render.filepath = os.path.join(RAW, name + ".png")
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)


def smooth(pts, step=.1):
    """a soft curve through a few points { x, y, depth } (units, y down; depth: toward us), a point every step"""
    import numpy as np
    P = [np.array(p, float) for p in pts]
    P = [2 * P[0] - P[1], *P, 2 * P[-1] - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        z, a, b, c = P[i - 1:i + 3]
        n = max(2, int(np.linalg.norm(b - a) / step))
        out += [.5 * (2 * a + (b - z) * f + (2 * z - 5 * a + 4 * b - c) * f * f + (3 * a - z - 3 * b + c) * f ** 3) for f in np.arange(n) / n]
    return np.array(out + [P[-2]])


def tones(pal, y0, y1):
    """a block's foot and head colours by how high it lies (units, y0 the lowest), each a little of its own"""
    from film_clouds import mix

    def f(y, r):
        k, m = (y0 - y) / max(y0 - y1, 1e-6), r.uniform(.93, 1.06)
        warm = r.uniform(-5, 5)
        return tuple(tuple(min(255, max(0, c * m + warm * s)) for c, s in zip(q, (1, 0, -1))) for q in (mix(pal[0], pal[1], k), mix(pal[2], pal[3], k)))
    return f


def limb(heap, path, r0, r1, tone, r, long=1.5, twist=26.0, power=1.0, over=1.42, bevel=.2):
    """blocks one after another along a path (units), each longer than its step so that it lies in the one before, each turned a little
    further round the limb; r0, r1: its half width at either end"""
    import numpy as np
    from mathutils import Matrix
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    s, roll, total = 0.0, r.uniform(0, 90), d[-1]
    while s < total:
        w = r0 + (r1 - r0) * (s / total) ** power
        step = max(long * w * r.uniform(.85, 1.15), .16)
        e = min(s + step, total + .3 * w)
        i, j = (min(int(np.searchsorted(d, q)), len(path) - 1) for q in (s, e))
        i = min(i, j - 1) if j else 0
        a, b = path[max(i, 0)], path[max(j, 1)]
        t = b - a
        t = np.array((t[0], -t[2], -t[1])) / max(np.linalg.norm(t), 1e-9)          # (x, y down, toward us) -> Blender's
        ref = np.array((0, -1, 0.0))
        u = np.cross(ref, t)
        u /= max(np.linalg.norm(u), 1e-9)
        v = np.cross(t, u)
        q = math.radians(roll)
        x, y = u * math.cos(q) + v * math.sin(q), v * math.cos(q) - u * math.sin(q)
        m = (a + b) / 2
        w2 = r0 + (r1 - r0) * min(1, e / total) ** power
        j1, j2 = r.uniform(.94, 1.08, 2)
        size = (2 * w * j1 * G, 2 * w * j2 * G, step * over * G)
        rot = [math.degrees(k) for k in Matrix([[x[k], y[k], t[k]] for k in range(3)]).to_euler()]
        heap.add((m[0] * G, -m[2] * G, -m[1] * G), size, rot, tone(m[1], r), min(bevel * min(size), .9 * w * G), (w2 / w * .97,) * 2)
        roll += twist + r.uniform(-8, 8)
        s += step


def wind(path, r0, r1, turns, start, off=.78, power=1.0):
    """the way of a thinner limb that winds round a path whose half width goes from r0 to r1"""
    import numpy as np
    n = len(path)
    t = np.gradient(path, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    side = np.stack([-t[:, 1], t[:, 0], np.zeros(n)], 1)
    side /= np.maximum(np.linalg.norm(side, axis=1), 1e-9)[:, None]
    k = np.arange(n) / (n - 1)
    w = (r0 + (r1 - r0) * k ** power) * off
    a = math.radians(start) + 2 * math.pi * turns * k
    return path + side * (w * np.cos(a))[:, None] + np.array((0, 0, 1.0)) * (w * np.sin(a))[:, None]


def bough(shape, key):
    """a thick limb along the levels' curve, two thinner ones that wind round it, and a twig under every small level"""
    import numpy as np
    from blockkit import Heap
    from tree_layout import read
    L = read(shape)
    B, box = L["Boughs"][key], frame(L, key)
    P = np.array([(*p, 0.0) for p in B["P"]])
    r = np.random.default_rng(sum(map(ord, shape + key)))
    length = len(P) * L["U"]["DS"]
    r0, r1 = 1.25 if key == "Training" else min(.62 + .024 * length, 1.05), .2
    P[:, 2] = .35 * np.sin(np.arange(len(P)) * .1 / 2.6 + len(key))                 # it bends a little toward us and away
    ys = P[:, 1]
    tone, vine = tones(BARK, ys.max() + 1, ys.min() - 1), tones(VINE, ys.max() + 1, ys.min() - 1)
    h = Heap()
    limb(h, P, r0, r1, tone, r, 1.45, 24, .8)
    for start, turns, k in ((40, .11, .4), (215, .13, .34)):
        limb(h, wind(P, r0, r1, turns * length, start, .86, .8), r0 * k, r1 * .55, vine, r, 2.1, 10, .8)
    for nd in L["Nodes"][key]:
        if nd.get("Big"):
            continue
        i = max(nd["I"] - 6, 0)
        out, d = np.array(nd["Out"]), np.array(nd["Dir"])
        w = max((r0 + (r1 - r0) * (i / len(P)) ** .8) * .42, .15)
        a = P[i, :2]
        e = a + (out + d * .7) * 1.0
        limb(h, smooth(((*a, .1), (*e, .15))), w, w * .55, tone, r, 2.2, 20)
    stage(FINE)
    put(h)
    shoot("%s_%s" % (shape, key), box, round((box[2] - box[0]) * PX[shape]))


def trunk():
    import numpy as np
    from blockkit import Heap
    from film_clouds import Pile, air
    from tree_layout import read
    r = np.random.default_rng(12)
    L = read("wide")
    tone, vine, deep = tones(BARK, 6.5, -5), tones(VINE, 6.5, -5), tones(DEEP, 4, -4)
    h, back = Heap(), Heap()
    # the hollow the heart sits in, dark, and light that comes out of it
    for x, y, w, q in ((0, 2.7, 4.6, 3.4), (.1, .4, 4.9, 4.6), (0, -2.0, 3.6, 3.2)):
        back.add((x * G, 13, -y * G), (w * G, 12 + abs(y), q * G), (0, 0, 0), deep(y, r), 3)
    # the great limbs: from a root each up round the hollow, over each other in the neck; { way, half width at the foot, at the head }
    ways = (
        (((-7.0, 5.4, .8), (-4.6, 4.0, 1.0), (-3.2, 2.0, .8), (-3.0, -.2, .6), (-2.3, -2.2, .8), (-.8, -3.5, 1.1), (.3, -4.8, .6)), 1.02, .46),
        (((-4.2, 5.8, 1.7), (-3.2, 3.9, 1.7), (-2.35, 2.0, 1.2), (-2.5, .2, 1.0), (-2.0, -1.8, 1.3), (-.4, -3.0, 1.6), (.9, -4.3, .9)), .62, .4),
        (((7.0, 5.6, .6), (4.7, 4.1, .9), (3.3, 1.9, .7), (3.05, -.4, .5), (2.3, -2.4, .4), (.8, -3.6, .3), (-.2, -4.8, .2)), 1.04, .46),
        (((4.4, 5.9, 1.5), (3.3, 3.9, 1.6), (2.4, 1.9, 1.1), (2.5, 0, .9), (2.0, -1.9, 1.0), (.5, -3.1, 1.2), (-.7, -4.2, .6)), .58, .4),
        (((-2.4, 6.6, 1.9), (-1.7, 4.7, 2.0), (0, 3.3, 1.7), (1.9, 2.6, 1.2), (3.0, 1.4, .6), (4.6, .9, .2)), .92, .6),
        (((2.6, 6.8, 1.6), (2.0, 5.1, 1.5), (.5, 3.8, 1.1), (-1.5, 2.8, .8), (-3.0, 1.6, .4), (-4.6, .9, .1)), .9, .6),
        (((.2, 6.8, 1.6), (.1, 5.4, 1.7), (-.5, 4.3, 1.5), (-2.0, 3.4, 1.4), (-3.3, 1.7, 1.3), (-3.2, .2, 1.1)), .6, .36),
    )
    for w, a, b in ways:
        limb(h, smooth(w), a, b, tone, r, 1.9, 13)
    for i, (w, a, b) in enumerate(ways[:6]):                                          # thin ones that wind over them
        for start in (30 + 70 * i, 210 + 70 * i):
            limb(h, wind(smooth(w), a, b, 1.0, start, .9), a * .36, b * .34, vine, r, 2.6, 8)
    for key in ("Income", "Luck", "Space", "Bag"):                                    # the shoulders their boughs come out of
        P = np.array([(*p, .45) for p in L["Boughs"][key]["P"][8:44]])
        limb(h, P, 1.12, .72, tone, r, 1.6, 15)
        limb(h, wind(P, 1.12, .72, .6, 80, .9), .4, .3, vine, r, 2.4, 9)
        limb(h, wind(P, 1.12, .72, .6, 260, .9), .4, .3, vine, r, 2.4, 9)
    # the roots, out over the islands and down their sides
    for w, a in ((((-4.0, 4.4, 1.2), (-6.4, 3.7, 1.9), (-8.6, 3.2, 2.0), (-10.3, 3.9, 1.8), (-11.1, 5.6, 1.4)), .74),
                 (((-3.4, 4.9, 2.0), (-5.6, 4.5, 2.8), (-7.6, 4.4, 2.9), (-8.8, 5.5, 2.7), (-9.0, 6.8, 2.2)), .62),
                 (((4.0, 4.5, 1.1), (6.3, 3.6, 1.8), (8.4, 3.4, 2.0), (10.1, 4.0, 1.8), (11.0, 5.8, 1.4)), .74),
                 (((3.6, 5.0, 1.9), (5.7, 4.6, 2.7), (7.4, 4.7, 2.9), (8.4, 5.9, 2.6), (8.5, 7.0, 2.2)), .62),
                 (((-.6, 5.0, 2.0), (-1.2, 5.7, 2.9), (-2.8, 6.0, 3.1), (-3.7, 7.2, 2.8)), .6),
                 (((.8, 5.2, 1.8), (1.4, 5.9, 2.8), (3.0, 6.1, 3.0), (3.7, 7.3, 2.7)), .6)):
        P = smooth(w)
        limb(h, P, a, .2, tone, r, 2.0, 16, 1.2)
        limb(h, wind(P, a, .2, 1.1, 60, .9, 1.2), a * .4, .1, vine, r, 2.6, 8, 1.2)
    stage(FINE)
    put(h)
    put(back)
    d = bpy.data.lights.new("in", "POINT")
    d.energy, d.color, d.shadow_soft_size = 9e4, (1, .74, .34), 8
    o = bpy.data.objects.new("in", d)
    o.location = (0, -6, 2)
    bpy.context.scene.collection.objects.link(o)
    shoot("trunk", TRUNK, SIDE - 4)
    # an island its roots hold: a heap of the block clouds
    p = Pile(air(CLOUD, 34, -46, 1.2), 31, tilt=9, bevel=.2)
    for x, y, s in ((0, 1.5, 2.9), (-1.9, 1.7, 2.3), (1.9, 1.6, 2.4), (-3.4, 2.0, 1.7), (3.4, 2.1, 1.7), (-.9, 3.0, 2.0), (1.1, 3.1, 2.0), (.1, 4.1, 1.3), (-2.4, 3.0, 1.2),
                    (2.6, 3.0, 1.2), (-1.0, .4, 1.6), (.9, .2, 1.9), (2.6, .7, 1.3), (-2.6, .6, 1.4), (-4.5, 1.7, 1.0), (4.5, 1.6, 1.0), (-3.6, 1.0, .9), (3.8, 1.0, .8)):
        p.put(x * G, r.uniform(-5, 5), -y * G, s * G, (1.08, .9, .92))
    stage(FINE)
    put(p.h)
    shoot("isle", ISLE, round((SIDE - 4) * (ISLE[2] - ISLE[0]) / (TRUNK[2] - TRUNK[0])))
    stage(FINE)
    p = Pile(((190, 194, 208), (250, 250, 255)), 80, tilt=9, bevel=.19)
    for x, y, z, s in ((-2.4, 0, .2, 11.5), (2.6, 2, 5, 8), (5.8, -3, -2.6, 8)):
        p.put(x, y, z, s, (1.08, 1, .94))
    put(p.h)
    shoot("petal", (-1.1, -1.1, 1.1, 1.1), PETAL)
    stage(FINE)
    h = Heap()
    h.add((0, 0, 0), (7.4, 7.4, 7.4), (26, 10, 32), ((255, 158, 24), (255, 226, 96)), .8)
    put(h, glow=.25)
    shoot("firefly", (-1.1, -1.1, 1.1, 1.1), PETAL)


def leaves():
    """a crown's heaps: a dome of leaf blocks, big and dark in its depth, small and light on its head, a few hanging under it"""
    import numpy as np
    from film_clouds import Pile, air
    wide = 44.0                                                 # studs across a cell
    for row, pal in enumerate(PALS):
        stage(FINE)
        for col, lobes in enumerate((((-8.5, -1, 8.4), (1.5, 2.6, 10.2), (10.2, -1.4, 7.4)), ((-9.8, -1.6, 7.2), (-1.6, 2.2, 10.4), (8.6, -.4, 8.6)), ((-7.6, .8, 9.4), (3.6, 1.6, 9.8), (11.4, -2.2, 6.4)))):
            r = np.random.default_rng(300 + col)
            p = Pile(air(pal, 21, -10, 1.0), 60 + col, tilt=24, bevel=.24)
            x0 = (col - 1) * wide
            for cx, cz, R in lobes:
                p.put(x0 + cx, 6, cz - 1, R * 1.4, (1.05, .8, .95))               # its heart, dark: seen between the leaves
                for n, out, size, deep in ((int(R * .95), .82, .86, .5), (int(R * .8), 1.0, .46, .8)):   # big leaves, and small ones on them
                    for i in range(n):                                          # evenly spread over the side that is turned to us
                        a, rad = i * 2.39996 + r.uniform(-.2, .2) + size * 9, math.sqrt((i + .5) / n)
                        dy = -math.sqrt(max(0, 1 - rad ** 2)) * deep
                        s = R * size * r.uniform(.8, 1.15)
                        p.put(x0 + cx + rad * math.cos(a) * R * out, 5 + dy * R - (2 if size < .5 else 0), cz + rad * math.sin(a) * R * .86 * out, s, (1.15, .8, .9))
            for i in range(5):                                                  # a few blossoms
                cx, cz, R = lobes[i % 3]
                a = i * 2.4 + col
                p.put(x0 + cx + math.cos(a) * R * .6, 5 - R * .95, cz + math.sin(a) * R * .5, 1.7, (1, 1, 1), ((255, 226, 150), (255, 252, 226)))
            put(p.h)
        w, h = LEAF
        shoot("leaves_%d" % row, (-1.5 * wide / G, -.12 - wide / G * h / w / 2, 1.5 * wide / G, -.12 + wide / G * h / w / 2), 3 * w)


# ---------------------------------------------------------------- the sheets (outside Blender)
def sizes():
    """the boughs of a shape as big as its fuller sheet allows: px a unit"""
    from tree_layout import read
    out = {}
    for shape in ("wide", "tall"):
        L, px = read(shape), 70.0
        while any(layout(L, keys, px) is None for keys in SHEETS[shape]):
            px -= .5
        out[shape] = px
    return out


def layout(L, keys, px):
    """where a sheet's boughs lie, one row after another: { key: (x, y, w, h) }, or None if they do not fit"""
    cells, x, y, high = {}, 0, 0, 0
    for key in keys:
        b = frame(L, key)
        w = round((b[2] - b[0]) * px)
        h = round(w * (b[3] - b[1]) / (b[2] - b[0]))
        if x and x + w > SIDE:
            x, y, high = 0, y + high + 4, 0
        cells[key] = (x, y, w, h)
        x, high = x + w + 4, max(high, h)
        if x - 4 > SIDE or y + h > SIDE:
            return None
    return cells


def pack():
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    from tree_layout import read
    raw = lambda n: Image.open(os.path.join(RAW, n + ".png")).convert("RGBA")
    have = lambda n: os.path.exists(os.path.join(RAW, n + ".png"))

    def save(name, parts, size):
        out = Image.new("RGBA", size)
        for im, at in parts:
            out.paste(im, at)
        a = np.asarray(out).copy()                              # empty pixels take their neighbours' colour: scaled down, an edge mixes with them
        near = ndimage.distance_transform_edt(a[..., 3] == 0, return_distances=False, return_indices=True)
        a[..., :3] = a[..., :3][near[0], near[1]]
        Image.fromarray(a).save(os.path.join(ROOT, "assets", "ui", name + ".png"), optimize=True)
        print("wrote", name, size, "%.0f px a unit" % PX[name[5:9]] if name[5:9] in PX else "")

    row = lambda sheet, at, box: "{ Sheet = \"%s\", Rect = { %d, %d, %d, %d }, Box = { %.3f, %.3f, %.3f, %.3f } }" % (sheet, *at, *box)
    lines = ["--!strict", "-- Written by tools/art/tree_wood.py: where the Sky Tree's pieces lie on their sheets, Rect = { left, top, width, height } in pixels, and on the",
             "-- tree, Box = { left, top, right, foot } in its units. Do not edit.", "return {"]
    t, isle, fly = raw("trunk"), raw("isle"), raw("firefly")
    d = np.hypot(*(np.mgrid[:PETAL, :PETAL] + .5 - PETAL / 2)) / (PETAL / 2)       # its light round it
    halo = np.dstack([np.full((PETAL, PETAL), c) for c in (255, 224, 96)] + [np.clip(1 - d, 0, 1) ** 1.6 * 200])
    fly = Image.alpha_composite(Image.fromarray(halo.astype(np.uint8)), fly)
    x, y = isle.width + 4, t.height + 4
    save("tree_trunk", ((t, (0, 0)), (isle, (0, y)), (raw("petal"), (x, y)), (fly, (x + PETAL + 4, y))), (t.width, y + isle.height))
    lines += ["\ttrunk = %s," % row("tree_trunk", (0, 0, *t.size), TRUNK), "\tisle = %s," % row("tree_trunk", (0, y, *isle.size), ISLE),
              "\tpetal = { %d, %d, %d, %d }," % (x, y, PETAL, PETAL), "\tfirefly = { %d, %d, %d, %d }," % (x + PETAL + 4, y, PETAL, PETAL)]
    save("tree_leaves", [(raw("leaves_%d" % i), (0, i * LEAF[1])) for i in range(len(PALS))], (3 * LEAF[0], len(PALS) * LEAF[1]))
    for shape, px in PX.items():
        L = read(shape)
        lines.append("\t%s = {" % shape)
        for n, keys in enumerate(SHEETS[shape], 1):
            cells = layout(L, keys, px)
            name = "tree_%s_%d" % (shape, n)
            save(name, [(raw("%s_%s" % (shape, k)), c[:2]) for k, c in cells.items() if have("%s_%s" % (shape, k))], (SIDE, max(c[1] + c[3] for c in cells.values())))
            lines += ["\t\t%s = %s," % (k, row(name, c, frame(L, k))) for k, c in cells.items()]
        lines.append("\t},")
    with open(os.path.join(ROOT, "src", "client", "UI", "SkyTreeArt.luau"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join([*lines, "}", ""]))


sys.path.insert(0, HERE)
PX = sizes()                                     # a shape's px a unit
if __name__ == "__main__":
    every = ["trunk", "leaves", *("%s_%s" % (s, k) for s in ("wide", "tall") for k in KEYS)]
    want = [a for a in sys.argv[1:] if not a.startswith("-")] or every
    names = [n for n in every if n in want or n.split("_")[0] in want]
    if bpy:
        sys.argv = [sys.argv[0], "--"]                          # (the kits read what stands behind the dashes)
        os.makedirs(RAW, exist_ok=True)
        for n in names:
            bough(*n.split("_")) if "_" in n else globals()[n]()
    else:
        if "--pack" not in sys.argv:
            r = subprocess.run([BLENDER, "-b", "--factory-startup", "-t", "4", "--python-exit-code", "1", "-P", __file__, "--", *names, *(q for q in sys.argv if q == "--draft")], capture_output=True, text=True)
            if r.returncode:
                sys.exit((r.stdout + r.stderr)[-3000:])
        pack()
