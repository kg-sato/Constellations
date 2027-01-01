"""The Sky Tree behind its eight star fruits (2027-01-01, owner: "is tehre a way to differentiate them so that theyre both unique?"): one trunk of
soft-edged blocks in the look of the block clouds that winds up through the sky. It is carved along the curve the fruits hang on
(src/client/UI/SkyTreeLayout.luau, which this reads through the Luau command line), so a change there means carving it again.

    python -P tools/art/tree_wood.py [trunk] [leaves] [--draft] [--pack]
Blender renders the pieces into qa/tree/raw (--pack: only what stands there is packed again), then they are packed into assets/ui:
    tree_trunk.png    the trunk with its roots (SkyTreeLayout.Box, WOOD_PX wide)
    tree_leaves.png   three heaps of leaves across in cells of LEAF px
then python tools/ui_upload.py tree_trunk tree_leaves"""
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RAW = os.path.join(ROOT, "qa", "tree", "raw")
BLENDER = r"C:\Users\kgsat\Documents\Scheduler\build\tools\blender-4.3.2-windows-x64\blender.exe"
WOOD_PX = 1020                                   # the trunk's picture is so wide
LEAF = (340, 204)                                # a heap's cell
G = 10.0                                         # studs a unit
FINE = 10 if "--draft" in sys.argv else 72

try:
    import bpy
except ImportError:
    bpy = None

# foot low, foot high, head low, head high
BARK = ((74, 40, 58), (122, 70, 66), (164, 102, 74), (222, 160, 108))
VINE = ((112, 66, 68), (160, 100, 72), (214, 150, 92), (252, 214, 146))
PALS = (
    ((92, 58, 200), (146, 104, 246), (188, 150, 255), (244, 226, 255)),      # violet
)
PRE = """
local M = {}
local function new(x, y) return setmetatable({ X = x, Y = y }, M) end
M.__index = function(a, k)
	if k == "Magnitude" then return math.sqrt(a.X * a.X + a.Y * a.Y) end
	if k == "Unit" then local m = math.max(math.sqrt(a.X * a.X + a.Y * a.Y), 1e-9) return new(a.X / m, a.Y / m) end
end
M.__add = function(a, b) return new(a.X + b.X, a.Y + b.Y) end
M.__sub = function(a, b) return new(a.X - b.X, a.Y - b.Y) end
M.__mul = function(a, b) if type(a) == "number" then a, b = b, a end return new(a.X * b, a.Y * b) end
local Vector2 = { new = new }
local Layout = (function()
"""
POST = """
end)()
local out = {}
for i, p in Layout.Path do out[i] = string.format("[%.4f,%.4f]", p.X, p.Y) end
print("[[" .. table.concat(Layout.Box, ",") .. "],[" .. table.concat(out, ",") .. "]]")
"""


def read():
    """-> the picture's box (units) and the trunk's points"""
    code = open(os.path.join(ROOT, "src", "client", "UI", "SkyTreeLayout.luau"), encoding="utf-8").read().replace("--!nocheck", "")
    f = os.path.join(RAW, "layout.luau")
    with open(f, "w", encoding="utf-8") as o:
        o.write(PRE + code + POST)
    r = subprocess.run([os.path.join(ROOT, "..", "..", "Vendor", "luau", "luau.exe"), f], capture_output=True, text=True)
    if r.returncode or not r.stdout.startswith("["):
        raise SystemExit((r.stdout + r.stderr)[-900:])
    return json.loads(r.stdout)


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


def put(heap):
    """a heap's blocks as they lie in each other, soft-edged, each from its foot's colour to its head's (as blockkit's skins)"""
    import numpy as np
    mat = bpy.data.materials.get("wood")
    if not mat:
        mat = bpy.data.materials.new("wood")
        mat.use_nodes = True
        nt = mat.node_tree
        vc, b = nt.nodes.new("ShaderNodeVertexColor"), nt.nodes["Principled BSDF"]
        vc.layer_name = "Col"
        nt.links.new(vc.outputs[0], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = .6, .2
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


def trunk():
    """the trunk along the fruits' curve with three thinner limbs that wind round it, and the roots it stands on"""
    import numpy as np
    from blockkit import Heap
    box, path = read()
    P = np.array([(*p, 0.0) for p in path])
    n = len(P)
    r = np.random.default_rng(12)
    r0, r1 = 1.12, .2
    P[:, 2] = .3 * np.sin(np.arange(n) * .1 / 2.6)                  # it bends a little toward us and away
    tone, vine = tones(BARK, 2.5, -8), tones(VINE, 2.5, -8)
    h = Heap()
    limb(h, P, r0, r1, tone, r, 1.45, 22, .85)
    for start, turns, k in ((40, 3.4, .42), (215, 3.9, .34), (130, 2.6, .26)):
        limb(h, wind(P, r0, r1, turns, start, .88, .85), r0 * k, r1 * .55, vine, r, 2.1, 10, .85)
    for w, a in ((((-.6, .9, .5), (-2.0, 1.1, .9), (-3.6, 1.2, 1.0), (-5.0, 2.3, .8)), .62), (((-.2, .8, .4), (1.6, 1.0, .8), (3.2, 1.3, .9), (4.4, 2.5, .7)), .6),
                 (((-.7, 1.2, 1.1), (-1.6, 1.7, 1.8), (-2.7, 2.7, 1.8)), .55), (((-.2, 1.2, 1.1), (.9, 1.7, 1.7), (1.9, 2.8, 1.6)), .52)):
        q = smooth(w)
        limb(h, q, a, .22, tone, r, 2.0, 16, 1.2)
        limb(h, wind(q, a, .22, 1.0, 60, .9, 1.2), a * .4, .1, vine, r, 2.6, 8, 1.2)
    stage(FINE)
    put(h)
    shoot("trunk", box, WOOD_PX)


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
def pack():
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    raw = lambda n: Image.open(os.path.join(RAW, n + ".png")).convert("RGBA")

    def save(name, parts, size):
        out = Image.new("RGBA", size)
        for im, at in parts:
            out.paste(im, at)
        a = np.asarray(out).copy()                              # empty pixels take their neighbours' colour: scaled down, an edge mixes with them
        near = ndimage.distance_transform_edt(a[..., 3] == 0, return_distances=False, return_indices=True)
        a[..., :3] = a[..., :3][near[0], near[1]]
        Image.fromarray(a).save(os.path.join(ROOT, "assets", "ui", name + ".png"), optimize=True)
        print("wrote", name, size)

    t = raw("trunk")
    save("tree_trunk", ((t, (0, 0)),), t.size)
    if os.path.exists(os.path.join(RAW, "leaves_0.png")):
        save("tree_leaves", [(raw("leaves_%d" % i), (0, i * LEAF[1])) for i in range(len(PALS))], (3 * LEAF[0], len(PALS) * LEAF[1]))


sys.path.insert(0, HERE)
if __name__ == "__main__":
    names = [n for n in ("trunk", "leaves") if n in sys.argv] or ["trunk", "leaves"]
    os.makedirs(RAW, exist_ok=True)
    if bpy:
        sys.argv = [sys.argv[0], "--"]                          # (the kits read what stands behind the dashes)
        for n in names:
            globals()[n]()
    else:
        if "--pack" not in sys.argv:
            r = subprocess.run([BLENDER, "-b", "--factory-startup", "-t", "6", "--python-exit-code", "1", "-P", __file__, "--", *names, *(q for q in sys.argv if q == "--draft")], capture_output=True, text=True)
            if r.returncode:
                sys.exit((r.stdout + r.stderr)[-3000:])
        pack()
