"""The pieces that grow out of the top and bottom edge of the screen in the reveal films of the nine rarest tiers (owner, 2026-12-26:
"make sure that if anything covers the screen, it's animated and high quality"). Every piece is a picture of its own, so the code can
sway, spin and lift each one; they replace the painted strips Edge<World>.png of tools/reveal_worlds_art.py.

    python -P tools/art/edge_pieces.py [World ...] [--only piece,piece] [--draft] [--pack]
Blender renders the pieces into qa/tmp/edge_pieces (--draft: quick and noisy; --only: just these; --pack: no rendering), then they are
packed into assets/reveal_worlds/Rim<World>.png, src/client/Pets/RevealWorlds/RareEdgeArt.luau says where each one lies, and
qa/reveal_edges gets pieces.jpg and mock_<World>.jpg to look at. Then upload them:
    python tools/studio_lock.py main -- python tools/reveal_worlds_install.py pictures

foot: the middle of the crop's lower edge is the piece's root. mid: the middle of the crop is the point it turns round."""
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RAW = os.path.join(ROOT, "qa", "tmp", "edge_pieces")
QA = os.path.join(ROOT, "qa", "reveal_edges")
ART = os.path.join(ROOT, "assets", "reveal_worlds")
LUAU = os.path.join(ROOT, "src", "client", "Pets", "RevealWorlds", "RareEdgeArt.luau")
FINE = 2                                          # rendered this many times larger than it is packed

# piece: ( foot or mid, pixels, of its h(eight), w(idth) or the l(onger) of the two )
F, M = "foot", "mid"
PIECES = {
    "Sacred": {**{f"long{i}": (F, 384, "h") for i in (1, 2, 3)}, **{f"short{i}": (F, 240, "h") for i in (1, 2)}, **{f"down{i}": (M, 128, "l") for i in (1, 2)}},
    "Divine": {**{f"flame{i}": (F, 384, "h") for i in (1, 2, 3, 4)}, **{f"low{i}": (F, 200, "h") for i in (1, 2)}, **{f"ember{i}": (M, 64, "l") for i in (1, 2)}},
    "Celestial": {**{f"moon{i}": (M, 256, "l") for i in (1, 2, 3, 4, 5)}, **{f"bank{i}": (F, 420, "w") for i in (1, 2, 3)}, "star1": (M, 96, "l")},
    "Eternal": {"gear1": (M, 384, "l"), "gear2": (M, 300, "l"), "gear3": (M, 220, "l"), "hand1": (F, 300, "h")},
    "Cosmic": {**{f"rock{i}": (M, 256, "l") for i in (1, 2, 3, 4)}, **{f"bit{i}": (M, 110, "l") for i in (1, 2, 3)}, "star1": (M, 96, "l")},
    "Supreme": {f"gem{i + 1}": (F, h, "h") for i, h in enumerate((350, 290, 262, 384, 300, 370, 276, 330))},
    "Secret": {**{f"shard{i + 1}": (F, h, "h") for i, h in enumerate((384, 300, 345, 262, 320))}, **{f"chip{i}": (M, 90, "l") for i in (1, 2)}},
    "Ascended": {**{f"cloud{i}": (F, 420, "w") for i in (1, 2, 3)}, **{f"step{i}": (M, 220, "w") for i in (1, 2)}},
    "Primordial": {**{f"pillar{i + 1}": (F, h, "h") for i, h in enumerate((384, 320, 262, 350, 290))}, "glow1": (M, 256, "l"), "ember1": (M, 64, "l")},
}

try:
    import bpy
    from mathutils import Vector
except ImportError:                               # outside Blender: the packing
    bpy = None
import numpy as np

sys.path.append(HERE)


# ================================================================ inside Blender: front -Y, up +Z, a piece is about 10 units high
def lin(c):
    q = np.asarray(c, float) / 255
    return np.where(q <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4)


def mix(a, b, k):
    return tuple(p + (q - p) * min(max(k, 0), 1) for p, q in zip(a, b))


def ramp(k, stops):
    """a colour for every number of k; stops: (at, colour)"""
    at = [s[0] for s in stops]
    return np.stack([np.interp(k, at, [s[1][i] for s in stops]) for i in range(3)], -1)


def ease(a, b, x):
    k = np.clip((x - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


SUNS = ((3.0, (.5, .6, -1), (1, .98, .95), .5), (.55, (-.6, 1, .1), (.9, .94, 1), .9))     # the big soft key from above left, a weak one from the front


def stage(suns=SUNS, air=(.72, .80, 1), strong=.8, eevee=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT" if eevee else "CYCLES"
    if not eevee:
        try:
            pref = bpy.context.preferences.addons["cycles"].preferences
            pref.compute_device_type = "OPTIX"
            pref.get_devices()
            for d in pref.devices:
                d.use = d.type == "OPTIX"
            sc.cycles.device = "GPU"
        except Exception as ex:                   # no such card: the processor makes the same picture, slower
            print("CPU", ex)
        sc.cycles.samples, sc.cycles.use_denoising = 16 if "--draft" in sys.argv else 128, True
    sc.view_settings.view_transform, sc.render.film_transparent = "Standard", True
    sc.render.image_settings.file_format, sc.render.image_settings.color_mode = "PNG", "RGBA"
    for e, way, tint, soft in suns:
        d = bpy.data.lights.new("sun", "SUN")
        d.energy, d.angle, d.color = e, soft, tint
        o = bpy.data.objects.new("sun", d)
        o.rotation_euler = Vector(way).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(o)
    w = bpy.data.worlds.new("w")
    sc.world, w.use_nodes = w, True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*air, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = strong


def coat(rough=.42, spec=.35, gloss=0.0, metal=0.0):
    """the paint of everything whose colour (and own light) sits in its points"""
    name = f"coat {rough} {spec} {gloss} {metal}"
    m = bpy.data.materials.get(name)
    if not m:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        b, c, g = nt.nodes["Principled BSDF"], nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeAttribute")
        c.attribute_name, g.attribute_name = "Col", "Glow"
        nt.links.new(c.outputs["Color"], b.inputs["Base Color"])
        nt.links.new(c.outputs["Color"], b.inputs["Emission Color"])
        nt.links.new(g.outputs["Fac"], b.inputs["Emission Strength"])
        b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = rough, spec
        b.inputs["Coat Weight"].default_value, b.inputs["Coat Roughness"].default_value, b.inputs["Metallic"].default_value = gloss, .12, metal
    return m


def dress(o, colour, glow=0.0, paint=None):
    """colour: one, or fn(points, normals) for each point; glow: how much it shines by itself, the same way"""
    me = o.data
    n = len(me.vertices)
    P, N = np.empty(n * 3), np.empty(n * 3)
    me.vertices.foreach_get("co", P)
    me.vertices.foreach_get("normal", N)
    P, N = P.reshape(-1, 3), N.reshape(-1, 3)
    c = colour(P, N) if callable(colour) else np.tile(np.asarray(colour, float), (n, 1))
    g = glow(P, N) if callable(glow) else np.full(n, float(glow))
    for name, v in (("Col", lin(c)), ("Glow", np.repeat(np.asarray(g)[:, None], 3, 1))):
        a = me.color_attributes.new(name, "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", np.hstack([v, np.ones((n, 1))]).ravel())
    me.materials.clear()
    me.materials.append(paint or coat())
    return o


def solid(v, f, smooth=True):
    me = bpy.data.meshes.new("m")
    me.from_pydata([tuple(map(float, q)) for q in v], [], [tuple(map(int, q)) for q in f])
    me.validate()
    me.update()
    me.polygons.foreach_set("use_smooth", [smooth] * len(me.polygons))
    o = bpy.data.objects.new("m", me)
    bpy.context.scene.collection.objects.link(o)
    return o


def baked(o):
    """the object with its modifiers and place worked into its mesh"""
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.transform(o.matrix_world)
    me.update()
    q = bpy.data.objects.new("b", me)
    bpy.context.scene.collection.objects.link(q)
    bpy.data.objects.remove(o)
    return q


def soften(o, wide, steps=4, sharp=28):
    b = o.modifiers.new("b", "BEVEL")
    b.width, b.segments, b.limit_method, b.angle_limit = wide, steps, "ANGLE", math.radians(sharp)
    o = baked(o)
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    w = o.modifiers.new("w", "WEIGHTED_NORMAL")   # the flat sides stay flat, only the edges are round
    w.weight = 100
    return o


def sweep(path, r, flat=1.0, n=28):
    """a round bar along points in the picture's plane, r: its radius at each, flat: how deep it is for its width"""
    p = np.asarray(path, float)
    p = p if p.shape[1] == 3 else np.stack([p[:, 0], np.zeros(len(p)), p[:, 1]], 1)
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    side = np.stack([t[:, 2], np.zeros(len(p)), -t[:, 0]], 1)
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    r = np.broadcast_to(r, len(p))
    v = (p[:, None] + side[:, None] * (r[:, None] * np.cos(a))[..., None] + np.array([0, 1, 0]) * (r[:, None] * np.sin(a) * flat)[..., None]).reshape(-1, 3)
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(p) - 1) for j in range(n)]
    k = len(v)
    return solid(np.vstack([v, p[0], p[-1]]), f + [(k, (j + 1) % n, j) for j in range(n)] + [(k + 1, k - n + j, k - n + (j + 1) % n) for j in range(n)])


def fuse(parts, grain=.07, smooth=10):
    """one skin round everything, with soft joints"""
    with bpy.context.temp_override(active_object=parts[0], object=parts[0], selected_objects=parts, selected_editable_objects=parts):
        bpy.ops.object.join()
    o = parts[0]
    r = o.modifiers.new("r", "REMESH")
    r.mode, r.voxel_size, r.use_smooth_shade = "VOXEL", grain, True
    s = o.modifiers.new("s", "SMOOTH")
    s.factor, s.iterations = .5, smooth
    return baked(o)


def cutout(outlines, deep, wide, y=0.0):
    """a flat plate with soft edges; an outline inside another one is a hole"""
    cu = bpy.data.curves.new("c", "CURVE")
    cu.dimensions, cu.fill_mode, cu.extrude, cu.bevel_depth, cu.bevel_resolution = "2D", "BOTH", max(deep / 2 - wide, 0), wide, 4
    cu.offset = -wide
    for pts in outlines:
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for i, (x, z) in enumerate(pts):
            sp.points[i].co = (x, z, 0, 1)
        sp.use_cyclic_u = True
    o = bpy.data.objects.new("c", cu)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler, o.location = (math.pi / 2, 0, 0), (0, y, 0)
    o = baked(o)
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    e = o.modifiers.new("e", "EDGE_SPLIT")
    e.split_angle = math.radians(40)
    return o


def turned(profile, at=(0, 0), n=72):
    """a round thing that faces the viewer, from ( radius, how far it stands out )"""
    v = [(at[0] + r * math.cos(2 * math.pi * j / n), -h, at[1] + r * math.sin(2 * math.pi * j / n)) for r, h in profile for j in range(n)]
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(profile) - 1) for j in range(n)]
    o = solid(v, f)
    e = o.modifiers.new("e", "EDGE_SPLIT")
    e.split_angle = math.radians(50)
    return o


def dome(at, r, high, y, colour, glow=0.0, paint=None):
    a = np.linspace(0, math.pi / 2, 14)
    return dress(turned([(r * math.cos(q), -y + high * math.sin(q)) for q in a], at), colour, glow, paint)


def ball(steps=6):
    import bmesh
    b = bmesh.new()
    bmesh.ops.create_icosphere(b, subdivisions=steps, radius=1)
    b.verts.ensure_lookup_table()
    v, f = np.array([q.co for q in b.verts]), [[q.index for q in p.verts] for p in b.faces]
    b.free()
    return v / np.linalg.norm(v, axis=1)[:, None], f


def craters(d, pits):
    """how far each direction d of a ball sinks in or stands out, and how deep in a crater it lies (0 to 1); pits: (direction, size, depth)"""
    h, inside = np.zeros(len(d)), np.zeros(len(d))
    for way, size, deep in pits:
        w = np.asarray(way, float) / np.linalg.norm(way)
        x = np.arccos(np.clip(d @ w, -1, 1)) / size
        h += deep * (-(1 - ease(.45, 1.02, x)) + .32 * np.exp(-((x - 1.08) / .17) ** 2))
        inside = np.maximum(inside, 1 - ease(.72, .92, x))
    return h, inside


def round_off(pts, turns=2):
    for _ in range(turns):
        pts = [tuple(p[i] * a + q[i] * (1 - a) for i in (0, 1)) for p, q in zip(pts, [*pts[1:], pts[0]]) for a in (.75, .25)]
    return pts


def circle(r, n=96, at=(0, 0)):
    return [(at[0] + r * math.cos(2 * math.pi * k / n), at[1] + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


# ---------------------------------------------------------------- Sacred
def feather(w, bend, whip, tip, cuts, tones, quill, thin=(.66, 1), waves=13, L=10.0, roof=.26, nib=.12, root=.84, barb=.13, point=(2.5, .58)):
    """one feather from its root at 0: a domed vane on each side of a quill, soft waves where the barbs lie, a few cuts between them.
    bend, whip: how far it leans and how its end curls over; tip: where it begins to run out (0 to 1); thin: how wide its left and its
    right side are; point: how round its end is; tones: its colours up the lit side and the shaded one, each at the quill and at the edge"""
    n, m = 420, 29
    t = 1 - 1.25 * (1 - np.linspace(0, 1, n)) ** 1.4                                 # it begins below 0, where the foot is cut
    up = np.maximum(t, 0)
    x = bend * up ** 2 + whip * up ** 5
    z = L * (t - .012 * (bend + whip) ** 2 * up ** 3)
    tx, tz = np.gradient(x, t), np.gradient(z, t)
    q = np.hypot(tx, tz)
    tx, tz = tx / q, tz / q
    run = barb * (1 - up ** 4)                                                       # the barbs run up as they run out
    u = np.clip((t + run - tip) / (1 - tip), 0, 1)
    half = w * (root + (1 - root) * ease(0, .55, t)) * np.clip(1 - u ** point[0], 0, 1) ** point[1]
    T, V = np.meshgrid(t, np.linspace(-1, 1, 2 * m + 1), indexing="ij")
    A = np.abs(V)
    cut = np.ones_like(T)
    for at, side, deep, wide in cuts:
        k = np.clip(np.where(T < at, 1 - (at - T) / wide, 1 - (T - at) / (.35 * wide)), 0, 1)     # its lower lip is round, the upper one hangs over it
        cut -= deep * (1 - (1 - k ** 2) ** .5) * (V * side > 0)
    H = half[:, None] * np.where(V < 0, *thin) * cut
    slant = L * run[:, None] * A * cut
    X = x[:, None] + tz[:, None] * V * H + tx[:, None] * slant
    Z = z[:, None] - tx[:, None] * V * H + tz[:, None] * slant
    rim = (1 - A ** 7) ** .5 * np.minimum(1, H / (.25 * w))
    wave = np.cos(2 * math.pi * waves * T) * np.minimum(1, 2.5 * A) * (1 - A ** 5) * ease(.1, .3, T) * (1 - ease(.86, 1, T))
    front = .13 * w * rim + roof * w * (1 - A ** 1.25) * np.minimum(1, H / (.5 * w)) + .0095 * w * wave
    Y = 1.5 * np.maximum(T, 0) ** 2.2 - front                                                       # the end leans back into the light
    f = [(i * (2 * m + 1) + j, i * (2 * m + 1) + j + 1, (i + 1) * (2 * m + 1) + j + 1, (i + 1) * (2 * m + 1) + j) for i in range(n - 1) for j in range(2 * m)]
    o = solid(np.stack([X, Y, Z], -1).reshape(-1, 3), f)
    out = ease(.05, .95, A)[..., None]
    lit, dim = [ramp(T, a) * (1 - out) + ramp(T, b) * out for a, b in tones]
    k = (.5 + .5 * np.tanh(V * 9))[..., None]
    c = (lit * (1 - k) + dim * k) * (1 - .035 * (1 - wave[..., None]))
    c = c.reshape(-1, 3)
    dress(o, lambda P, N: c, .06, coat(.5, .3))
    e = np.linspace(-.12, .93, 90)
    px, py = np.interp(e, t, x), np.interp(e, t, 1.5 * up ** 2.2 - (.13 + roof) * w * np.minimum(1, half / (.5 * w)))
    line = np.stack([px, py + .02, np.interp(e, t, z)], 1)
    o = sweep(line, nib * (1.15 - .85 * np.linspace(0, 1, 90)))
    dress(o, lambda P, N: ramp(P[:, 2] / L, quill), .12, coat(.28, .5, .5))


IVORY = ((((0, (140, 150, 226)), (.35, (196, 206, 250)), (.7, (226, 230, 254)), (1, (246, 240, 246))), ((0, (170, 180, 242)), (.35, (226, 232, 255)), (.7, (250, 249, 255)), (1, (255, 251, 242)))),
         (((0, (124, 134, 212)), (.35, (164, 176, 236)), (.7, (192, 200, 246)), (1, (222, 220, 246))), ((0, (140, 150, 224)), (.35, (190, 200, 247)), (.7, (216, 220, 252)), (1, (238, 233, 248)))))
CREAM = ((((0, (240, 220, 184)), (.55, (250, 236, 208)), (.78, (253, 226, 170)), (1, (252, 196, 88))), ((0, (248, 232, 202)), (.55, (255, 247, 226)), (.78, (255, 234, 180)), (1, (255, 206, 100)))),
         (((0, (230, 192, 140)), (.55, (244, 216, 170)), (.78, (248, 208, 136)), (1, (244, 176, 64))), ((0, (242, 212, 166)), (.55, (252, 234, 200)), (.78, (253, 220, 154)), (1, (250, 188, 76)))))
QUILL = ((0, (226, 146, 40)), (.5, (250, 190, 74)), (1, (255, 226, 140)))
AMBER = ((0, (222, 134, 36)), (1, (250, 190, 84)))


def sacred(name):
    suns = ((1.88, (.55, .6, -1), (1, .98, .95), .5), (.35, (-.6, 1, .1), (.9, .94, 1), .9))
    stage(suns, *(((.74, .79, 1), .66) if name[0] != "s" else ((1, .91, .80), .62)))
    if name == "long1":
        feather(2.55, 1.1, .5, .56, ((.57, 1, .28, .045),), IVORY, QUILL)
    if name == "long2":
        feather(2.6, -.9, -.5, .60, ((.56, -1, .28, .045),), IVORY, QUILL, thin=(1, .72))
    if name == "long3":
        feather(2.35, 1.7, 1.0, .50, (), IVORY, QUILL, thin=(.70, 1))
    if name == "short1":
        feather(3.8, .5, .2, .42, (), CREAM, AMBER, thin=(.92, 1), waves=8, roof=.17, root=.92, barb=.10, point=(2.2, .56))
    if name == "short2":
        feather(3.7, -.6, -.3, .46, ((.52, -1, .15, .045),), CREAM, AMBER, thin=(1, .92), waves=8, roof=.17, root=.92, barb=.10, point=(2.2, .56))
    if name[:4] == "down":
        down(1 if name == "down1" else -1, 3 if name == "down1" else 8)


def down(way, seed):
    """a tuft of fat soft barbs on a bent stalk"""
    r = np.random.default_rng(seed)
    t = np.linspace(0, 1, 40)
    line = np.stack([way * (2.6 * t ** 2 - 1.1), np.zeros(40), 7.4 * t - 4.4 - .8 * t ** 3], 1)
    parts = []
    for i in range(8):
        k = .20 + .80 * i / 7
        p = np.array([np.interp(k, t, line[:, j]) for j in range(3)])
        lean = math.atan2(way * 5.2 * k, 7.4 - 2.4 * k * k)
        for s in (-1, 1) if i < 7 else (0,):
            a = lean + s * math.radians(66 - 34 * k + r.uniform(-7, 7))
            long = 3.5 * math.sin(math.pi * (.20 + .66 * k)) ** .7 * r.uniform(.86, 1.12)
            q = np.linspace(0, 1, 12)
            bar = np.stack([p[0] + np.sin(a) * long * q - s * np.cos(a) * .35 * q ** 2, -.14 * i - .5 * np.sin(q * 2.6), p[2] + np.cos(a) * long * q + .35 * long * q ** 2], 1)
            parts.append(sweep(bar, .98 * np.sin(math.pi * (.16 + .74 * q)) ** .8, .8, 18))
    o = fuse(parts, .075, 7)
    dress(o, lambda P, N: ramp((P[:, 2] + 4.4) / 9, ((0, (172, 180, 240)), (.4, (226, 230, 255)), (1, (255, 252, 242)))), .06, coat(.55, .25))
    dress(sweep(line[:22] + (0, -1.0, 0), .20 * (1.2 - .7 * t[:22])), (250, 194, 84), .12, coat(.28, .5, .5))


# ---------------------------------------------------------------- Divine
def tongue(x, high, r, s, f, y=0.0, down=1.6):
    """a flame's body: full at the hip, whipped over at the tip"""
    t = np.linspace(0, 1, 60)
    px = x + 1.35 * s * (np.sin(t * 4.4 + f) * t + 1.1 * t ** 3)
    rad = r * (1 - t ** 1.45) ** .80 * (.74 + .30 * np.sin(math.pi * np.minimum(1, t * 1.55)))
    return sweep(np.stack([px, np.full(60, y), -down + (high + down) * t], 1), np.maximum(rad, .03), .62)


FIRE = ((((0, (252, 70, 18)), (.5, (232, 30, 22)), (1, (190, 10, 36))), .24),
        (((0, (255, 158, 30)), (.5, (255, 122, 18)), (1, (246, 74, 14))), .30),
        (((0, (255, 246, 186)), (.45, (255, 230, 104)), (1, (255, 188, 34))), .42))
LOW = ((((0, (255, 150, 26)), (.5, (255, 124, 18)), (1, (246, 84, 14))), .30),
       (((0, (255, 236, 130)), (.5, (255, 216, 66)), (1, (255, 176, 26))), .40))


def fire(rows, tones, high):
    """rows of tongues, one skin each, every row in front of the one before"""
    for i, (tongues, (stops, glow)) in enumerate(zip(rows, tones)):
        top = max(q[1] for q in tongues)
        o = fuse([tongue(*q, y=-3.4 * i) for q in tongues], .06, 8)
        dress(o, lambda P, N: ramp(P[:, 2] / top, stops) * (.74 + .26 * np.clip(-N[:, 1:2], 0, 1) ** .8), glow, coat(.32, .4, .35))     # deeper towards its edge


def divine(name):
    stage(((1.9, (.6, .55, -1), (1, .95, .85), .5), (.4, (-.6, 1, .1), (1, .85, .7), .9)), (1, .70, .56), .50)
    fires = {
        "flame1": (((0, 10, 2.3, 1.2, 0), (-1.7, 6.0, 1.2, -.9, .4), (1.7, 4.6, 1.1, .8, 0)), ((.1, 7.0, 1.55, .9, 0), (-1.1, 4.0, .9, -.6, .4)), ((.1, 4.4, .95, .6, 0),)),
        "flame2": (((0, 10, 2.1, -1.4, .2), (1.6, 7.0, 1.25, 1.0, 0), (-1.8, 4.2, 1.0, -.7, 0)), ((-.1, 6.8, 1.45, -1.0, .2), (1.2, 4.6, .85, .7, 0)), ((0, 4.2, .9, -.6, .2),)),
        "flame3": (((0, 10, 2.5, .8, -.6), (-1.9, 7.2, 1.3, -1.2, 0), (2.0, 6.0, 1.25, 1.0, .3)), ((0, 7.2, 1.7, .7, -.6), (-1.35, 4.8, .9, -.8, 0), (1.4, 3.9, .85, .7, .3)), ((0, 4.7, 1.05, .5, -.6),)),
        "flame4": (((0, 10, 1.9, 1.7, .5), (-1.3, 5.0, 1.1, -.8, 0)), ((0, 7.2, 1.3, 1.2, .5), (-.9, 3.5, .75, -.5, 0)), ((0, 4.5, .85, .8, .5),)),
        "low1": (((-4.4, 5.6, 1.9, -1.0, 0), (-1.6, 8.0, 2.2, .8, .2), (1.6, 10, 2.3, 1.2, 0), (4.6, 6.4, 1.9, 1.0, 0)), ((-3.9, 3.4, 1.2, -.6, 0), (-1.3, 5.2, 1.5, .5, .2), (1.7, 6.6, 1.55, .8, 0), (4.2, 3.9, 1.2, .6, 0))),
        "low2": (((-4.6, 7.4, 1.9, -1.1, .2), (-1.7, 10, 2.2, -1.1, 0), (1.5, 6.6, 2.1, .7, 0), (4.4, 8.2, 1.9, 1.2, .2)), ((-4.1, 4.5, 1.2, -.7, .2), (-1.5, 6.5, 1.5, -.7, 0), (1.4, 4.0, 1.4, .5, 0), (4.0, 5.0, 1.2, .8, .2))),
    }
    if name in fires:
        return fire(fires[name], FIRE if name[0] == "f" else LOW, 10)
    ember(name)


def ember(name):
    """a spark: a small soft drop with a hot heart"""
    lean = {"ember1": .9, "ember2": -1.5}[name]
    for k, y, stops, glow in ((1, 0, ((0, (255, 86, 10)), (1, (255, 140, 26))), .45), (.56, -3, ((0, (255, 246, 180)), (1, (255, 220, 90))), .7)):
        t = np.linspace(0, 1, 60) ** 1.6
        r = 2.7 * k * np.sin(math.pi * t ** .62) ** .9
        o = sweep(np.stack([lean * k * (t - .3) ** 2 * 2, np.full(60, y), (8 * t - 3.6) * k - (1 - k) * .5], 1), np.maximum(r, .04), .8)
        dress(o, lambda P, N: ramp((P[:, 2] / k + 3.6) / 8, stops), glow)


# ---------------------------------------------------------------- Celestial
def moon(light, seed, rim=False):
    d, f = ball(7)
    r = np.random.default_rng(seed)
    pits = [((-.42, -.80, .36), .30, .055), ((.38, -.86, -.20), .36, .06), ((.45, -.74, .48), .19, .045), ((-.30, -.84, -.42), .22, .045), ((.02, -.99, .10), .13, .035), ((-.78, -.60, -.08), .17, .04), ((.80, -.56, .12), .16, .04), ((.10, -.72, -.70), .16, .035)]
    pits = [(np.array(w) + r.uniform(-.09, .09, 3), s * r.uniform(.9, 1.1), q) for w, s, q in pits]
    if seed == 1:                                                                    # a crescent this thin would be eaten by its craters
        pits = [q for q in pits if q[0][0] > -.2]
    h, inside = craters(d, pits)
    L = np.asarray(light, float) / np.linalg.norm(light)

    def colour(P, N):
        k = ease(-.10, .16, (.62 * d + .38 * N) @ L)[:, None]
        lit = ramp(np.clip(d @ L, 0, 1), ((0, (168, 188, 246)), (.30, (220, 231, 255)), (1, (246, 249, 255)))) * (1 - inside[:, None] * np.array([.17, .13, .04]))
        dark = np.array([34, 44, 116.]) + 14 * d[:, 2:3] - inside[:, None] * np.array([12, 14, 30])
        c = dark * (1 - k) + lit * k
        if rim:                                                                      # new moon: only its edge has caught the light
            e = (ease(.62, .22, -d[:, 1]) * ease(-.75, .45, d @ (np.array([-.72, 0, .69]))))[:, None]
            c = c * (1 - e) + np.array([206, 228, 255]) * e
        return c

    def glow(P, N):
        k = ease(-.10, .16, (.62 * d + .38 * N) @ L)
        return .12 + (.40 if seed == 1 else .05) * k + (.6 * ease(.62, .22, -d[:, 1]) * ease(-.75, .45, d @ np.array([-.72, 0, .69])) if rim else 0)
    dress(solid(d * (1 + h[:, None]) * 5, f), colour, glow, coat(.6, .25))


def star(light, foot, core):
    """a plump star with four points"""
    a = np.linspace(0, 2 * math.pi, 240, endpoint=False)
    r = 5 / (np.abs(np.cos(a)) ** .74 + np.abs(np.sin(a)) ** .74) ** (1 / .74)
    r = 4.6 * (r ** 6 + 1.9 ** 6) ** (1 / 6) / 5 + .3
    s = np.sin(np.linspace(0, math.pi / 2, 26))
    v = [(q * k * math.cos(w), -1.7 * (1 - k ** 2.2) ** .5, q * k * math.sin(w)) for k in s for q, w in zip(r, a)]
    f = [(i * 240 + j, i * 240 + (j + 1) % 240, (i + 1) * 240 + (j + 1) % 240, (i + 1) * 240 + j) for i in range(25) for j in range(240)]
    dress(solid(v, f), lambda P, N: ramp(np.hypot(P[:, 0], P[:, 2]) / 4.6, ((0, core), (.42, light), (1, foot))), .42, coat(.5, .25))


def cloud(heap, pal, suns, air, strong, foot=0.0):
    """the block clouds of tools/art/ui_block_clouds.py, their blocks as they lie in each other: each one { x, y, how far up it sits, wide, high, seed }"""
    import film_clouds as C
    stage(suns, air, strong, eevee=True)
    piles = [(np.asarray(v) + (x, y, z - foot), f, c, n) for x, y, z, L, H, seed in heap for v, f, c, n in (C.cumulus(L, 13, H, seed, pal=pal, n=7),)]
    mid = (min(q[0][:, 0].min() for q in piles) + max(q[0][:, 0].max() for q in piles)) / 2
    for v, f, c, n in piles:
        o = solid(v - (mid, 0, 0), f)
        dress(o, lambda P, N: np.asarray(c, float), 0, coat(.9, .1))
        o.data.normals_split_custom_set_from_vertices([tuple(q) for q in n])


NIGHT = ((42, 46, 148), (88, 104, 222), (78, 92, 208), (172, 194, 255))
WHITE = ((158, 174, 244), (218, 228, 255), (228, 235, 255), (255, 255, 255))         # ui_block_clouds' SOFT, its feet a little deeper: they stand larger here
SOFT = ((1.75, (.35, .55, -1), (1, 1, 1), .3), (.55, (-.5, 1, .1), (1, 1, 1), .3))   # and its light
HEAPS = (((-2, 8, 5, 27, 17.5, 5), (-14, 0, .5, 21, 12.5, 6), (12.5, 2, 2, 23, 13.5, 7), (0, 5, -1, 50, 11, 21), (3, -7, -1, 25, 9, 8)),
         ((-9, 8, 3, 26, 15, 9), (10, 6, 5, 26, 17, 11), (0, 5, -1, 50, 11.5, 22), (-17, -2, -1, 18, 10, 10), (1, -6, -1, 25, 9.5, 12), (17, -3, -1, 18, 9, 13)),
         ((-8, 8, 5, 26, 17, 14), (10, 5, 2, 27, 14, 15), (0, 5, -1, 50, 11.5, 23), (17, -3, -1, 19, 9.5, 16), (-3, -7, -1, 26, 9, 18)))


def celestial(name):
    if name[:4] == "bank":
        return cloud(HEAPS[(int(name[4]) + 1) % 3], NIGHT, SOFT, (.8, .84, 1), .74, 2.6)
    stage(((1.9, (.6, .6, -1), (1, 1, 1), .5), (.3, (0, 1, 0), (.9, .94, 1), .9)), (.66, .74, 1), .42)
    if name == "star1":
        return star((255, 246, 190), (255, 206, 96), (255, 255, 246))
    moon(*{"moon1": ((-.66, .62, .42), 1), "moon2": ((-.95, .02, .30), 2), "moon3": ((-.62, -.55, .36), 3), "moon4": ((-.25, -1, .3), 4), "moon5": ((-.3, 3, .3), 5, True)}[name])


# ---------------------------------------------------------------- Eternal. They spin, so their light is the same all the way round
EVEN = dict(suns=[(1.55, (x, .24, z), (1, .95, .86), 1.1) for x, z in ((1, 0), (-1, 0), (0, 1), (0, -1))], air=(1, .82, .66), strong=.55)


def metal(low, high, z0=-1.0, z1=1.0):
    """brighter the further it stands out towards the viewer"""
    return lambda P, N: ramp(np.clip((-P[:, 1] - z0) / (z1 - z0), 0, 1), ((0, low), (1, high)))


BRASS, BRONZE, COPPER = ((150, 66, 8), (244, 166, 44)), ((92, 38, 20), (186, 92, 34)), ((120, 38, 12), (214, 94, 30))


def gear(n, tooth, spokes, body, ring, jewel, rivets, wide=.62):
    """n teeth; the wheel has a window between each two spokes; a raised ring, a hub and what sits in it"""
    pts, step = [], 2 * math.pi / n
    for i in range(n):
        a = i * step
        for da, r in ((-.5, 5 - tooth), (-.29, 5 - tooth), (-.20, 5), (.20, 5), (.29, 5 - tooth)):
            pts.append((r * math.cos(a + da * step), r * math.sin(a + da * step)))
    outer = 5 - tooth
    r1, r0 = outer * .70, outer * .36
    windows = []
    for i in range(spokes):
        a, b = 2 * math.pi * i / spokes, 2 * math.pi * (i + 1) / spokes
        arc = lambda r, u, v, m: [(r * math.cos(u + (v - u) * k / m), r * math.sin(u + (v - u) * k / m)) for k in range(m + 1)]
        g1, g0 = wide / r1 / 1.25, wide / r0 / 1.25
        windows.append(round_off(arc(r1, a + g1, b - g1, 10) + arc(r0, b - g0, a + g0, 5), 2))
    gloss = coat(.30, .5, .5, .25)
    dress(cutout([round_off(pts, 3), *windows], 1.8, .26), metal(*body, -.9, .9), .05, gloss)
    rim = outer * .85
    dress(cutout([circle(rim + outer * .115), circle(rim - outer * .115)], .9, .22, -.95), metal(*ring, .5, 1.4), .06, gloss)
    hub = r0 * .92
    dress(turned([(hub, .6), (hub, 1.35), (hub * .94, 1.55), (hub * .84, 1.62), (hub * .74, 1.55), (hub * .66, 1.3), (0, 1.25)]), metal(*ring, .5, 1.6), .06, gloss)
    if jewel:
        dome((0, 0), hub * .60, .75, -1.3, lambda P, N: ramp(np.hypot(P[:, 0], P[:, 2]) / (hub * .6), ((0, mix(jewel, (255, 255, 255), .55)), (.55, jewel), (1, mix(jewel, (20, 0, 40), .4)))), .45, coat(.7, .1))
    else:
        dome((0, 0), hub * .46, .45, -1.3, body[1], .05, coat(.7, .1))
    for i in range(rivets):
        a = 2 * math.pi * (i + .5) / rivets
        dome((rim * math.cos(a), rim * math.sin(a)), outer * .062, .26, -1.38, (255, 238, 170), .10, coat(.7, .1))


def hand():
    """a clock's hand on its hub: a slim shaft, a ring half way, a spade with a jewel"""
    gloss, gold = coat(.30, .5, .5, .25), metal(*BRASS, -.6, .9)
    dress(cutout([[(-.62, .6), (.62, .6), (.34, 4.6), (-.34, 4.6)]], .8, .16), gold, .06, gloss)
    dress(cutout([circle(.92, at=(0, 4.9)), circle(.42, at=(0, 4.9))], .9, .2, -.1), gold, .06, gloss)
    spade = [(0, 10), (.45, 8.9), (1.25, 7.7), (1.62, 6.8), (1.35, 6.0), (.7, 5.75), (.3, 5.9), (.26, 5.4), (-.26, 5.4), (-.3, 5.9), (-.7, 5.75), (-1.35, 6.0), (-1.62, 6.8), (-1.25, 7.7), (-.45, 8.9)]
    dress(cutout([round_off(spade[::-1], 2)], 1.0, .24), gold, .06, gloss)
    ruby = (240, 34, 78)
    glass = lambda x, z, r: lambda P, N: ramp(np.hypot(P[:, 0] - x, P[:, 2] - z) / r, ((0, mix(ruby, (255, 255, 255), .5)), (.6, ruby), (1, (120, 6, 60))))
    dome((0, 6.95), .72, .5, -.42, glass(0, 6.95, .72), .45, coat(.12, .6, 1))
    dress(turned([(1.5, -.3), (1.5, .5), (1.4, .72), (1.22, .8), (1.04, .72), (.92, .5), (0, .45)], (0, 1.3)), metal(*BRASS, -.3, .8), .06, gloss)
    dome((0, 1.3), .74, .5, -.45, glass(0, 1.3, .74), .45, coat(.12, .6, 1))


def eternal(name):
    if name == "hand1":
        stage(((2.0, (.5, .7, -1), (1, .97, .9), .5), (.5, (-.6, 1, .1), (1, .9, .8), .9)), (1, .84, .70), .45)
        return hand()
    stage(**EVEN)
    if name == "gear1":
        gear(12, .95, 5, BRASS, ((206, 112, 20), (255, 220, 104)), (236, 30, 74), 10, .95)
    if name == "gear2":
        gear(10, 1.05, 4, BRONZE, ((190, 98, 16), (255, 204, 80)), (20, 176, 236), 8, 1.05)
    if name == "gear3":
        gear(8, 1.2, 3, COPPER, ((196, 104, 28), (255, 216, 112)), None, 6, 1.1)


# ---------------------------------------------------------------- Cosmic
def rock(seed, shape=(1, 1, 1), pits=4, steps=6, big=.34):
    """a chunky stone: flat sides with round edges, craters on the front"""
    r = np.random.default_rng(seed)
    d, f = ball(steps)
    k = np.arange(15) + .5
    phi, th = np.arccos(1 - 2 * k / 15), math.pi * (1 + 5 ** .5) * k + r.uniform(0, 6)
    way = np.stack([np.cos(th) * np.sin(phi), np.sin(th) * np.sin(phi), np.cos(phi)], 1) + r.uniform(-.22, .22, (15, 3))
    way /= np.linalg.norm(way, axis=1)[:, None]
    far = r.uniform(.80, 1.02, 15)
    rad = (np.clip(d @ way.T, 0, None) / far) ** 16
    rad = rad.sum(1) ** (-1 / 16)
    spots, tries = [], 0
    while len(spots) < pits and tries < 400:                                         # craters that do not touch
        tries += 1
        w = np.array([r.uniform(-.75, .75), -1, r.uniform(-.7, .75)])
        w /= np.linalg.norm(w)
        s = big * (1 - .16 * len(spots)) * r.uniform(.8, 1.05)
        if all(math.acos(min(1, w @ q[0])) > 1.18 * (s + q[1]) for q in spots):
            spots.append((w, s, .20 * s + .02))
    h, inside = craters(d, spots)
    P = d * (rad + h)[:, None] * np.asarray(shape)

    def colour(Q, N):
        c = ramp(.5 + .5 * N[:, 2] - .25 * N[:, 0], ((0, (84, 48, 172)), (.5, (128, 88, 222)), (1, (190, 156, 255))))
        return c * (1 - inside[:, None] * np.array([.42, .46, .26]))
    dress(solid(P / np.abs(P[:, [0, 2]]).max() * 5, f), colour, .07, coat(.5, .35, .15))


def cosmic(name):
    if name == "star1":
        stage(strong=.6)
        return star((255, 196, 250), (244, 96, 226), (255, 255, 255))
    stage(((2.3, (.5, .7, -1), (1, .97, 1), .4), (7.5, (-1, -.62, .38), (1, .24, .72), .25), (6.0, (1, -.72, .62), (.12, .84, 1), .25)), (.62, .56, 1), .55)
    n = int(name[-1])
    if name[:4] == "rock":
        rock((3, 19, 33, 47)[n - 1], ((1.12, 1, .92), (.95, 1, 1.02), (1.2, 1, .86), (1, 1, 1))[n - 1], (3, 2, 3, 2)[n - 1])
    else:
        rock((52, 63, 77)[n - 1], ((1.1, 1, .9), (.88, 1, 1.05), (1.15, 1, .8))[n - 1], (2, 1, 1)[n - 1], 5, .42)


# ---------------------------------------------------------------- Supreme and Secret
def zpaint(low, high, z0, z1, glow=.3, spot=None, rough=.14, gloss=.8):
    """a flat colour that runs up the piece; spot: a soft light inside it, ( x, z, how far it reaches, colour )"""
    m = bpy.data.materials.new("z")
    m.use_nodes = True
    N, K = m.node_tree.nodes, m.node_tree.links
    b, geo, sep, mr, mx = N["Principled BSDF"], N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeMapRange"), N.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    K.new(geo.outputs["Position"], sep.inputs[0])
    K.new(sep.outputs["Z"], mr.inputs[0])
    mr.inputs[1].default_value, mr.inputs[2].default_value = z0, z1
    K.new(mr.outputs[0], mx.inputs[0])
    mx.inputs[6].default_value, mx.inputs[7].default_value = (*lin(low), 1), (*lin(high), 1)
    out = mx.outputs[2]
    if spot:
        x, z, far, tint = spot
        sc, ds, m2, m3 = N.new("ShaderNodeVectorMath"), N.new("ShaderNodeVectorMath"), N.new("ShaderNodeMapRange"), N.new("ShaderNodeMix")
        sc.operation, ds.operation, m2.interpolation_type, m3.data_type = "MULTIPLY", "DISTANCE", "SMOOTHERSTEP", "RGBA"
        K.new(geo.outputs["Position"], sc.inputs[0])
        sc.inputs[1].default_value = (1.7, 0, 1)
        K.new(sc.outputs[0], ds.inputs[0])
        ds.inputs[1].default_value = (1.7 * x, 0, z)
        K.new(ds.outputs["Value"], m2.inputs[0])
        m2.inputs[1].default_value, m2.inputs[2].default_value, m2.inputs[3].default_value, m2.inputs[4].default_value = 0, far, .9, 0
        K.new(m2.outputs[0], m3.inputs[0])
        K.new(out, m3.inputs[6])
        m3.inputs[7].default_value = (*lin(tint), 1)
        out = m3.outputs[2]
    K.new(out, b.inputs["Base Color"])
    K.new(out, b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value, b.inputs["Roughness"].default_value = glow, rough
    b.inputs["Coat Weight"].default_value, b.inputs["Coat Roughness"].default_value = gloss, .05
    return m


def faceted(v, faces, paints, edge, wide):
    """a body with one paint for each side and another one on its soft edges"""
    o = solid(v, faces, False)
    for m in (*paints, edge):
        o.data.materials.append(m)
    o.data.polygons.foreach_set("material_index", list(range(len(faces))))
    b = o.modifiers.new("b", "BEVEL")
    b.width, b.segments, b.limit_method, b.angle_limit, b.material = wide, 3, "ANGLE", math.radians(4), len(paints)
    return o


def sticker(quad, uv, paint, off=.03):
    """a thin shape on a side of a body: quad is the side (low left, low right, high right, high left), uv the shape on it"""
    q = [np.asarray(p, float) for p in quad]
    n = np.cross(q[1] - q[0], q[3] - q[0])
    n = n / np.linalg.norm(n) * off
    o = solid([q[0] * (1 - u) * (1 - w) + q[1] * u * (1 - w) + q[2] * u * w + q[3] * (1 - u) * w + n for u, w in uv], [tuple(range(len(uv)))], False)
    o.data.materials.append(paint)


def crystal(c, deep, x, y, h, w, lean, tip, top=.66, turn=.0):
    """an upright cut stone: six sides, a point off its middle, light sides to the left, deep ones to the right, a light inside"""
    white = (255, 255, 255)
    a = [math.radians(q + turn) for q in (-150, -112, -52, -28, 30, 150)]
    r = np.random.default_rng(int(h * 100))
    ring = np.array([(math.cos(q), math.sin(q) * .8) for q in a])
    ring /= np.abs(ring[:, 0]).max()
    z1 = h * (top + np.array((.02, -.07, -.045, .03, -.09, -.09)) + r.uniform(-.015, .015, 6))
    low = [(x + w * p * .96, y + w * q * .96, -1.2) for p, q in ring]
    high = [(x + w * p + lean * k / h, y + w * q, k) for (p, q), k in zip(ring, z1)]
    v = low + high + [(x + lean + tip * w, y - .05 * w, h)]
    faces = [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)] + [(6 + i, 6 + (i + 1) % 6, 12) for i in range(6)]
    tint = lambda k: mix(c, white, k) if k > 0 else mix(c, deep, -k)
    side = lambda low, up, spot=None: zpaint(tint(low), tint(up), 0, h * top, .16, spot)
    paints = [side(.05, .40), side(-.35, .06, (x + lean * .3 + .10 * w, h * .30, h * .34, tint(.66))), side(-.85, -.50), side(-1, -.75), side(-1, -1), side(-1, -1),
              side(-.10, .12), side(.02, .20), side(-.30, -.16), side(-.7, -.6), side(-1, -1), side(-1, -1)]
    faceted(v, faces, paints, zpaint(tint(.22), tint(.72), 0, h * .9, .22), .035 + .014 * w)
    quad, shine = (low[0], low[1], high[1], high[0]), zpaint(white, white, 0, 1, .55, None, .3, 0)     # the window it reflects
    sticker(quad, ((.22, .36), (.46, .40), (.46, .86), (.22, .82)), shine, .05)
    sticker(quad, ((.60, .56), (.72, .58), (.72, .88), (.60, .86)), shine, .05)


GEMS = ((255, 48, 78), (255, 136, 24), (255, 214, 24), (44, 214, 92), (24, 214, 240), (44, 116, 255), (150, 76, 255), (255, 78, 200))
DEEP = ((150, 0, 70), (206, 52, 6), (232, 134, 0), (0, 116, 104), (0, 100, 214), (34, 30, 190), (78, 14, 190), (168, 10, 168))      # what each one turns into in the shade


def supreme(name):
    stage(((1.7, (.5, .6, -1), (1, .98, .95), .5), (.7, (-.3, 1, .1), (.96, .97, 1), .9)), (.86, .89, 1), .55)
    i = int(name[3]) - 1
    c = GEMS[i]
    w, lean, tip, top, side = ((2.2, .3, -.12, .66, None), (2.7, -.3, .14, .60, (1, .50)), (3.3, .2, -.10, .56, None), (2.0, -.3, .10, .70, (-1, .46)),
                               (2.8, .4, .12, .60, None), (2.2, .2, -.14, .68, (1, .56)), (3.0, -.2, .10, .57, (-1, .48)), (2.5, -.4, -.10, .63, None))[i]
    crystal(c, DEEP[i], 0, 0, 10, w, lean, tip, top)
    if side:
        s, h = side
        crystal(mix(c, GEMS[(i + s) % 8], .22), DEEP[i], s * (w + .75), -2.2, 10 * h, w * .60, s * .6, -.1 * s, .62, 4 * s)


def shard(edge, heart, foot, rough=1.0):
    """a blade of black glass: edge, its outline from the left foot over the tip to the right foot; heart and foot, the two points where its
    front stands out ( x, z, how far ). The light sits in the thick of the glass and runs along its rim"""
    fat = 1 if edge[0] == edge[-1] else 1.28
    edge = [(x * fat, z) for x, z in edge]
    tip = max(range(len(edge)), key=lambda i: edge[i][1])
    top = edge[tip][1]
    v = [(x, 0, z - (.14 if i == tip else 0)) for i, (x, z) in enumerate(edge)] + [(x * fat, -d, z) for x, z, d in (heart, foot)]
    H, K = len(edge), len(edge) + 1
    black, deep, teal, mid = (3, 10, 18), (6, 40, 54), (8, 84, 98), (24, 150, 158)
    lit = (heart[0] * .5, top * .22, top * .44, (44, 214, 208))
    faces, paints = [], []
    for s, row, tones in ((-1, list(range(tip, -1, -1)), ((deep, teal), (teal, deep), (mid, teal), (deep, teal))), (1, list(range(tip, len(edge))), ((black, black), (deep, black), (black, deep), (black, black)))):
        at, k = H, 0
        for a, b in zip(row, row[1:]):
            if at == H and edge[b][1] < heart[1] - .3:                                # the outline has passed the heart: from here on to the foot
                faces.append((a, K, H) if s < 0 else (a, H, K))
                paints.append(zpaint(*((teal, mid) if s < 0 else (deep, black)), 0, top, .30, lit, .35, .12))
                at = K
            faces.append((a, b, at) if s < 0 else (b, a, at))
            paints.append(zpaint(*tones[k % 4], 0, top, .30, lit if s < 0 else None, .35, .12))
            k += 1
    faceted(v, faces, paints, zpaint((16, 104, 114), (30, 140, 146), 0, top, .25, None, .2, .3), .022 * rough)
    e = [(x, .02, z) for x, z in edge]
    pts = [np.asarray(a) + (np.asarray(b) - np.asarray(a)) * k for a, b in zip(e, e[1:]) for k in (.04, .5, .96)]
    dress(sweep(np.array([e[0], *pts, e[-1]]), .12 * rough, 1, 12), lambda P, N: ramp(P[:, 2] / top, ((0, (30, 190, 196)), (.4, (84, 244, 228)), (1, (190, 255, 246)))), .9)
    d, f = ball(3)
    for x, z in edge[1:-1]:                                                          # round corners on the rim
        dress(solid(d * .12 * rough + (x, .02, z - (.09 * rough if z == top else 0)), f), mix((30, 190, 196), (190, 255, 246), z / top), .9)


def secret(name):
    stage(((2.0, (.5, .6, -1), (.92, 1, 1), .5), (.5, (-.6, 1, .1), (.8, 1, 1), .9)), (.4, .9, 1), .28)
    {"shard1": lambda: shard(((-2.0, -1), (-2.1, 2.2), (-1.35, 3.0), (-1.5, 5.6), (-.3, 10), (.55, 7.2), (1.1, 6.6), (1.3, 3.8), (2.1, 2.9), (2.2, -1)), (-.2, 5.6, 1.3), (.2, -1, 1.5)),
     "shard2": lambda: shard(((-2.5, -1), (-2.6, 3.2), (-1.5, 4.4), (-.9, 7.0), (.9, 10), (1.2, 6.8), (2.3, 5.2), (2.5, -1)), (.2, 5.6, 1.4), (-.2, -1, 1.6)),
     "shard3": lambda: shard(((-1.9, -1), (-2.2, 3.6), (-1.7, 7.0), (-.9, 10), (.1, 7.8), (.25, 5.4), (1.5, 4.4), (1.9, 1.8), (2.2, -1)), (-.6, 5.6, 1.2), (.1, -1, 1.4)),
     "shard4": lambda: shard(((-3.0, -1), (-2.9, 2.6), (-1.8, 5.4), (-1.6, 6.8), (.4, 10), (1.6, 6.0), (2.7, 4.8), (3.0, -1)), (-.2, 5.0, 1.7), (-.3, -1, 1.9), 1.15),
     "shard5": lambda: shard(((-2.2, -1), (-2.3, 1.8), (-1.2, 3.4), (-.6, 6.2), (1.2, 10), (1.7, 7.4), (1.5, 5.0), (2.4, 3.6), (2.4, -1)), (.4, 5.4, 1.3), (.1, -1, 1.5)),
     "chip1": lambda: shard(((-1.4, -4.6), (-2.4, -.6), (-.6, 4.8), (1.6, 1.0), (1.9, -1.6), (-1.4, -4.6)), (-.4, .8, 1.3), (-.2, -1.6, 1.3), 2.4),
     "chip2": lambda: shard(((.6, -4.8), (-2.2, -1.8), (-1.6, 1.4), (1.2, 4.8), (2.4, -.4), (.6, -4.8)), (.2, 1.0, 1.3), (.3, -1.8, 1.3), 2.4)}[name]()


# ---------------------------------------------------------------- Ascended
def ascended(name):
    if name[:5] == "cloud":
        return cloud(HEAPS[int(name[5]) - 1], WHITE, SOFT, (.8, .85, 1), .66, 2.6)
    from tree_icons import block
    stage(((2.3, (.5, .55, -1), (1, .98, .95), .5), (.5, (-.6, 1, .1), (.9, .94, 1), .9)), (.70, .80, 1), .60)
    stone, gold, sky = ((186, 202, 248), (226, 234, 255)), ((236, 150, 20), (255, 220, 96)), ((52, 134, 240), (120, 202, 255))
    long = 10 if name == "step1" else 9.2
    rows = (((0, 0, 1.05), (long, 5.2, 1.7), stone, .42, .02), ((0, 0, .05), (long + .35, 5.55, .62), gold, .24, .06), ((0, 0, -.85), (long * .84, 4.4, 1.35), sky, .4, .16))
    if name == "step2":
        rows += (((-.5, 0, -1.8), (long * .48, 3, 1.0), sky, .36, .2),)
    for at, size, tones, soft, glow in rows:
        o = baked(block(at, size, tones, bevel=soft))
        z = [q.co.z for q in o.data.vertices]
        top = np.array((255, 253, 246)) if tones is stone else np.array(tones[1])
        dress(o, lambda P, N: ramp((P[:, 2] - min(z)) / (max(z) - min(z)), ((0, tones[0]), (1, tones[1]))) * (1 - ease(.2, .6, N[:, 2:])) + top * ease(.2, .6, N[:, 2:]), glow, coat(.3, .4, .4))


# ---------------------------------------------------------------- Primordial
def column(x, y, h, r, turn, seed, crack):
    """a six-sided column of dark stone in drums that sit a little askew, fire in its joints and in the cracks of its front, lit from below"""
    q = np.random.default_rng(seed)
    n = max(2, round(h / 3.0))
    cuts = np.linspace(0, h, n + 1) + np.r_[0, q.uniform(-.35, .35, n - 1), 0]
    hot = lambda z: ease(6.8, -.4, z)
    fire = lambda P, N: ramp(P[:, 2] / 10, ((0, (255, 236, 150)), (.5, (255, 176, 54)), (1, (255, 120, 30))))
    for i in range(n):
        z0, z1 = (-1.2 if i == 0 else cuts[i] + .07), cuts[i + 1] - .07
        a, k, dx = turn + q.uniform(-5, 5), r * q.uniform(.95, 1.05), q.uniform(-.09, .09) * r
        ring = [(x + dx + k * math.cos(math.radians(a + 60 * j)), y + k * math.sin(math.radians(a + 60 * j))) for j in range(6)]
        o = soften(solid([(*p, z0) for p in ring] + [(*p, z1) for p in ring], [tuple(range(5, -1, -1)), tuple(range(6, 12))] + [(j, (j + 1) % 6, 6 + (j + 1) % 6, 6 + j) for j in range(6)], False), .17, 4)
        last = i == n - 1

        def stone(P, N):
            c = ramp(P[:, 2] / 10, ((0, (112, 40, 24)), (.35, (58, 34, 36)), (1, (72, 48, 50))))
            c = c + (np.clip(N[:, 2], 0, 1) * (66 if last else 26))[:, None] * np.array([1.25, .82, .62])
            k = hot(P[:, 2])[:, None] * (.55 + .25 * np.clip(-N[:, 2], 0, 1))[:, None]
            return c * (1 - k) + np.array([255, 104, 30]) * k
        dress(o, stone, lambda P, N: .02 + .42 * hot(P[:, 2]) ** 1.5, coat(.5, .35, .15))
        if i:
            ring = [(x + .90 * r * math.cos(math.radians(turn + 60 * j)), y + .90 * r * math.sin(math.radians(turn + 60 * j))) for j in range(6)]
            dress(solid([(*p, cuts[i] - .3) for p in ring] + [(*p, cuts[i] + .3) for p in ring], [tuple(range(5, -1, -1)), tuple(range(6, 12))] + [(j, (j + 1) % 6, 6 + (j + 1) % 6, 6 + j) for j in range(6)], False), fire, 1.1)
    if not crack:
        return
    # the crack: a zigzag down the side that faces the viewer most
    j = min(range(6), key=lambda j: math.sin(math.radians(turn + 60 * j + 30)))
    p0, p1 = [(x + r * 1.0 * math.cos(math.radians(turn + 60 * (j + s))), y + r * 1.0 * math.sin(math.radians(turn + 60 * (j + s)))) for s in (0, 1)]
    out = np.array([math.cos(math.radians(turn + 60 * j + 30)), math.sin(math.radians(turn + 60 * j + 30)), 0]) * (.055 * r)
    z, side, line = h * q.uniform(.66, .80), 1, []
    u = q.uniform(.42, .58)
    while z > -1:
        line.append(np.array([p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, z]) + out)
        z -= q.uniform(.5, 1.5)
        side = -side if q.random() < .8 else side
        u = .5 + side * q.uniform(.02, .22)
    wide = np.interp(np.arange(len(line)), (0, len(line) - 1), (.05, .19))
    dress(sweep(np.array(line), wide, .5, 10), fire, 1.15)


def primordial(name):
    if name == "ember1":
        stage(((1.7, (.5, .6, -1), (1, .95, .85), .5),), (1, .62, .5), .55)
        return ember(name)
    stage(((2.3, (.5, .6, -1), (1, .92, .86), .5), (3.6, (-.15, .7, 1), (1, .36, .08), .7), (.5, (-.6, 1, .1), (1, .85, .8), .9)), (.90, .66, .60), .46)
    for i, q in enumerate({"pillar1": ((-.5, 0, 10, 1.8, 8, 1), (1.8, -1.4, 5.4, 1.35, 20, 2)),
              "pillar2": ((.5, 0, 10, 2.2, -6, 3), (-2.2, -1.2, 6.2, 1.6, 12, 4)),
              "pillar3": ((0, 0, 10, 3.2, 10, 5),),
              "pillar4": ((.4, 0, 10, 1.9, 14, 6), (-2.0, -.8, 7.4, 1.5, -4, 7), (2.1, -2.1, 4.0, 1.3, 6, 8)),
              "pillar5": ((-.7, 0, 10, 2.5, -10, 9), (2.5, -1.2, 5.2, 1.6, 8, 10))}[name]):
        column(*q, i == 0)


BUILD = {"Sacred": sacred, "Divine": divine, "Celestial": celestial, "Eternal": eternal, "Cosmic": cosmic, "Supreme": supreme, "Secret": secret, "Ascended": ascended, "Primordial": primordial}
ABOVE = {"pillar": 16, "step": 26}                # seen from this many degrees above, else straight from the front


def render(world, names):
    from blockkit import ortho
    for name in names:
        if name == "glow1":                       # only a soft light: made while packing
            continue
        BUILD[world](name)
        sc, (kind, size, by) = bpy.context.scene, PIECES[world][name]
        bpy.context.view_layer.update()
        e = math.radians(ABOVE.get(name[:-1], 0))
        dg = bpy.context.evaluated_depsgraph_get()
        pts = np.vstack([np.array([o.matrix_world @ v.co for v in o.evaluated_get(dg).data.vertices]) for o in sc.objects if o.type == "MESH"])
        up = pts[:, 2] * math.cos(e) + pts[:, 1] * math.sin(e)
        half = np.abs(pts[:, 0]).max()
        low, high = (0, up.max()) if kind == F else (-np.abs(up).max(), np.abs(up).max())
        a = {"h": high - low, "w": np.ptp(pts[:, 0]), "l": max(2 * half, high - low)}[by] / (size * FINE)      # units a pixel
        w, h = 2 * math.ceil(half / a + 8 * FINE), 2 * math.ceil((high - low) / a / 2 + 8 * FINE)
        ortho((0, 0, 0), a * max(w, h), w, h, 0)
        cam, mid = sc.camera, (high + low) / 2
        cam.location = (0, -100 * math.cos(e) - mid * -math.sin(e), 100 * math.sin(e) + mid * math.cos(e))
        cam.rotation_euler = (math.pi / 2 - e, 0, 0)
        sc.render.resolution_percentage = 100
        sc.render.filepath = os.path.join(RAW, f"{world}_{name}.png")
        bpy.ops.render.render(write_still=True)
        print("PIECE", world, name, w, h, flush=True)
        with open(sc.render.filepath[:-3] + "txt", "w") as t:
            t.write(str(round(h / 2 + (mid - low) / a) if kind == F else h // 2))


# ================================================================ outside Blender: cut, pack, look
def cut(world, name):
    """a rendered piece at its packed size, straight RGBA 0 to 1, round its root or its middle, two clear pixels at its edge"""
    from PIL import Image
    kind, size, _ = PIECES[world][name]
    if name == "glow1":
        g = (np.arange(size) + .5) / size * 2 - 1
        r = np.hypot(*np.meshgrid(g, g))
        a = np.clip(1 - r / .985, 0, 1)
        a = a * a * (3 - 2 * a)
        c = np.stack([np.interp(r, (0, .35, 1), q) for q in ((255, 255, 255), (238, 176, 118), (176, 70, 22))], -1) / 255
        return np.dstack([c, a])
    path = os.path.join(RAW, f"{world}_{name}.png")
    p = np.asarray(Image.open(path).convert("RGBA"), np.float32) / 255
    root = int(open(path[:-3] + "txt").read())
    p = np.dstack([p[..., :3] * p[..., 3:], p[..., 3]])
    if kind == F:                                 # the foot is cut straight through the piece
        p = p[:root - root % FINE] if root % FINE == 0 else p[root % FINE:root]
    h, w = [q // FINE for q in p.shape[:2]]
    p = p[:h * FINE, :w * FINE].reshape(h, FINE, w, FINE, 4).mean((1, 3))
    a = p[..., 3]
    ys, xs = np.nonzero(a > .01)
    half = max(w / 2 - xs.min(), xs.max() + 1 - w / 2) + 2
    x0, x1 = int(w / 2 - half), int(w / 2 + half)
    if kind == F:
        y0, y1 = ys.min() - 2, h
        assert a[-1].max() > .9, name + " does not stand on its foot"
    else:
        tall = max(h / 2 - ys.min(), ys.max() + 1 - h / 2) + 2
        y0, y1 = int(h / 2 - tall), int(h / 2 + tall)
    assert min(x0, y0) >= 0 and x1 <= w and y1 <= h, name + " runs out of its picture"
    p = p[y0:y1, x0:x1]
    return np.dstack([p[..., :3] / np.maximum(p[..., 3:], 1e-4), p[..., 3]])


def shelves(sizes, W=1024, free=4):
    """rows of pieces, the tallest first; -> { name: (x, y) }, the height used"""
    at, x, y, row = {}, 0, 0, 0
    left = sorted(sizes, key=lambda n: (-sizes[n][1], -sizes[n][0]))
    while left:
        n = next((q for q in left if x + sizes[q][0] + 2 * free <= W), None)
        if n is None:                             # nothing fits in this row any more
            x, y, row = 0, y + row, 0
            continue
        w, h = sizes[n]
        at[n] = (x + free, y + free)
        x, row = x + w + 2 * free, max(row, h + 2 * free)
        left.remove(n)
    return at, y + row


def pack(world):
    """-> { name: [x, y, w, h] }"""
    from PIL import Image
    from scipy import ndimage
    pics = {n: cut(world, n) for n in PIECES[world]}
    at, used = shelves({n: (p.shape[1], p.shape[0]) for n, p in pics.items()})
    high = next(h for h in (256, 512, 768, 1024) if h >= used)
    sheet, sure = np.zeros((high, 1024, 4), np.float32), np.zeros((high, 1024), bool)
    rects = {}
    for n, p in pics.items():
        (x, y), (h, w) = at[n], p.shape[:2]
        assert not sheet[y - 4:y + h + 4, x - 4:x + w + 4, 3].any(), n + " lies on another piece"
        sheet[y:y + h, x:x + w] = p
        sure[y:y + h, x:x + w] = p[..., 3] > (.004 if n == "glow1" else .5)
        rects[n] = [x, y, w, h]
    near = ndimage.distance_transform_edt(~sure, return_distances=False, return_indices=True)
    sheet[..., :3] = sheet[near[0], near[1], :3]  # the clear pixels take the colour of the piece beside them: no fringe when it is scaled
    path = os.path.join(ART, f"Rim{world}.png")
    im = Image.fromarray((sheet * 255 + .5).clip(0, 255).astype(np.uint8), "RGBA")
    if not (os.path.exists(path) and Image.open(path).tobytes() == im.tobytes()):
        im.save(path, optimize=True)              # an unchanged picture keeps its date, so it is not uploaded again
    print("packed", world, im.size, "used", used)
    return {n: rects[n] for n in PIECES[world]}


def luau(rects):
    out = ["--!strict", "-- Written by tools/art/edge_pieces.py: where each piece lies in assets/reveal_worlds/Rim<World>.png, { x, y, w, h } in pixels. Do not edit.", "return {"]
    for world, pieces in rects.items():
        out += [f"\t{world} = {{"] + [f"\t\t{n} = {{ {', '.join(map(str, r))} }}," for n, r in pieces.items()] + ["\t},"]
    with open(LUAU, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out + ["}", ""]))


# how the mock sets them: back row (names, pixels high, how far apart), front row, and what floats: (name, x, how high above the edge, pixels)
MOCK = {
    "Sacred": ((("long1", "long3", "long2"), 215, 84), (("short1", "short2"), 122, 70), (("down1", 260, 250, 52), ("down2", 820, 262, 44), ("down1", 1330, 244, 48))),
    "Divine": ((("flame1", "flame3", "flame2", "flame4"), 220, 100), (("low1", "low2"), 105, 120), (("ember1", 180, 250, 26), ("ember2", 640, 262, 22), ("ember1", 1010, 240, 20), ("ember2", 1420, 256, 28))),
    "Celestial": ((("bank1", "bank2", "bank3"), 130, 210), (("bank3", "bank1", "bank2"), 84, 190), (("moon1", 150, 190, 120), ("moon2", 470, 200, 120), ("moon3", 800, 206, 128), ("moon4", 1120, 200, 120), ("moon5", 1440, 190, 120), ("star1", 310, 240, 40), ("star1", 640, 120, 30), ("star1", 960, 250, 44), ("star1", 1290, 130, 32))),
    "Eternal": ((("hand1",), 200, 330), ((), 0, 1), (("gear1", 150, 60, 230), ("gear2", 345, 46, 180), ("gear3", 480, 110, 120), ("gear1", 690, 40, 220), ("gear3", 850, 90, 130), ("gear2", 1000, 40, 190), ("gear1", 1220, 70, 230), ("gear3", 1390, 40, 130), ("gear2", 1520, 90, 180))),
    "Cosmic": (((), 0, 1), ((), 0, 1), (*((f"rock{i % 4 + 1}", 90 + 200 * i, 50 + 26 * (i % 3), 170 - 20 * (i % 2)) for i in range(8)), *((f"bit{i % 3 + 1}", 190 + 200 * i, 150 + 40 * (i % 3), 64) for i in range(8)), *(("star1", 140 + 330 * i, 230 - 40 * (i % 2), 40) for i in range(5)))),
    "Supreme": ((("gem6", "gem1", "gem4", "gem8", "gem2"), 215, 104), (("gem3", "gem5", "gem7", "gem2", "gem8", "gem4"), 120, 92), ()),
    "Secret": ((("shard1", "shard3", "shard2", "shard5"), 215, 106), (("shard4", "shard5", "shard2"), 125, 96), (("chip1", 240, 230, 40), ("chip2", 700, 246, 36), ("chip1", 1130, 236, 34), ("chip2", 1480, 226, 40))),
    "Ascended": ((("cloud1", "cloud2", "cloud3"), 165, 230), (("cloud3", "cloud1", "cloud2"), 105, 200), (("step1", 200, 200, 56), ("step2", 420, 236, 56), ("step1", 860, 214, 56), ("step2", 1110, 246, 56), ("step1", 1430, 206, 56))),
    "Primordial": ((("pillar1", "pillar4", "pillar2"), 215, 112), (("pillar3", "pillar5"), 118, 100), (("glow1", 380, 40, 260), ("glow1", 1180, 40, 260), ("ember1", 300, 250, 26), ("ember1", 760, 230, 20), ("ember1", 1240, 256, 26))),
}
SKY = {"Sacred": ((255, 226, 190), (150, 190, 246)), "Divine": ((255, 214, 150), (244, 150, 96)), "Celestial": ((120, 130, 220), (44, 52, 140)), "Eternal": ((255, 232, 190), (214, 170, 130)), "Cosmic": ((130, 90, 200), (50, 36, 120)),
       "Supreme": ((236, 244, 255), (170, 200, 250)), "Secret": ((120, 190, 200), (40, 90, 120)), "Ascended": ((190, 226, 255), (92, 164, 246)), "Primordial": ((210, 150, 130), (110, 70, 90))}


def looks(rects):
    from PIL import Image, ImageDraw
    os.makedirs(QA, exist_ok=True)
    pic = {}
    for world in rects:
        sheet = Image.open(os.path.join(ART, f"Rim{world}.png"))
        for n, (x, y, w, h) in rects[world].items():
            pic[world, n] = sheet.crop((x, y, x + w, y + h)).convert("RGBa")        # colours times alpha, so scaling mixes in nothing

    def scaled(world, n, high):
        p = pic[world, n]
        return p.resize((max(1, round(p.width * high / p.height)), round(high)), Image.BILINEAR, reducing_gap=1.5).convert("RGBA")
    for world in rects:
        lo, hi = (np.array(q, float) for q in SKY[world])
        k = np.abs(np.linspace(-1, 1, 720))[:, None, None] ** 1.3
        im = Image.fromarray(np.broadcast_to(lo * (1 - k) + hi * k, (720, 1600, 3)).astype(np.uint8)).convert("RGBA")
        back, front, loose = MOCK[world]
        half = Image.new("RGBA", (1600, 360))
        mids = [(scaled(world, n, px), x, up) for n, x, up, px in loose]
        if world != "Ascended":                   # its steps hang before the clouds, all else floats behind the rows
            for p, x, up in mids:
                half = Image.alpha_composite(half, on(p, x - p.width // 2, 360 - up - p.height // 2, half.size))
        for (names, px, gap), shift in ((back, 0), (front, .5)):
            for i in range(-1, 1600 // gap + 2) if names else ():
                p = scaled(world, names[i % len(names)], px * (.9 + .2 * ((i * 7) % 5) / 4))
                half = Image.alpha_composite(half, on(p, round((i + shift) * gap - p.width / 2), 360 - round(p.height * .92), half.size))
        for p, x, up in (mids if world == "Ascended" else []):
            half = Image.alpha_composite(half, on(p, x - p.width // 2, 360 - up - p.height // 2, half.size))
        im.alpha_composite(half, (0, 360))
        im.alpha_composite(half.transpose(Image.ROTATE_180), (0, 0))
        im.convert("RGB").save(os.path.join(QA, f"mock_{world}.jpg"), quality=93)
    if len(rects) < len(PIECES):
        return
    rows, y = [], 10
    im = Image.new("RGBA", (2000, 6000), (92, 148, 220, 255))
    d = ImageDraw.Draw(im)
    for world in rects:
        x, tall = 10, 0
        d.text((x, y), world, fill="white")
        for n, (kind, size, _) in PIECES[world].items():
            big, small = pic[world, n].convert("RGBA"), scaled(world, n, pic[world, n].height * .5)
            if x + big.width + small.width + 24 > 2000:
                x, y, tall = 10, y + tall + 24, 0
            im.alpha_composite(big, (x, y + 16))
            im.alpha_composite(small, (x + big.width + 4, y + 16 + big.height - small.height))
            d.text((x + big.width + 4, y + 16), n, fill="white")
            x, tall = x + big.width + small.width + 24, max(tall, big.height)
        y += tall + 40
    im.crop((0, 0, 2000, y)).convert("RGB").save(os.path.join(QA, "pieces.jpg"), quality=92)


def on(p, x, y, size):
    """a picture laid on an empty one, hanging over its edges where it must"""
    from PIL import Image
    out = Image.new("RGBA", size)
    out.paste(p, (int(x), int(y)))
    return out


def main():
    from concurrent.futures import ThreadPoolExecutor
    from tree_icons import BLENDER
    os.makedirs(RAW, exist_ok=True)
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
    worlds = [w for w in PIECES if w in sys.argv] or list(PIECES)
    if only:
        worlds = [w for w in worlds if set(only) & set(PIECES[w])]

    def run(world):
        names = [n for n in PIECES[world] if not only or n in only]
        r = subprocess.run([BLENDER, "-b", "--factory-startup", "-t", "8", "--python-exit-code", "1", "-P", __file__, "--", world, ",".join(names), *(q for q in sys.argv if q == "--draft")], capture_output=True, text=True)
        print(world, "FAILED\n" + (r.stdout + r.stderr)[-2500:] if r.returncode else "rendered", flush=True)
        return r.returncode
    if "--pack" not in sys.argv:
        with ThreadPoolExecutor(2) as two:
            if any(two.map(run, worlds)):
                sys.exit(1)
    done = [w for w in PIECES if all(n == "glow1" or os.path.exists(os.path.join(RAW, f"{w}_{n}.png")) for n in PIECES[w])]
    rects = {w: pack(w) for w in done}
    looks(rects)
    if len(done) == len(PIECES) and "--draft" not in sys.argv:
        luau(rects)


if __name__ == "__main__":
    if bpy:
        world, names = sys.argv[sys.argv.index("--") + 1:][:2]
        render(world, names.split(","))
    else:
        main()
