"""ui_block_clouds (owner, 2026-12-22: "I just dont really like the looks of the clouds in the reveal / captured too, can we remake those"):
the painted clouds of the wipes, covers and windows, taken from the films' own block clouds (film_clouds.cumulus), so a wipe and the
sky behind it are one weather. White, so that ImageColor3 can turn them into a storm. They replaced the round ones of 2026-12-07.
    blender -b --factory-startup -t 4 -P tools/art/ui_block_clouds.py -- [folder]      default: assets/ui
    ui_cloud_a.png, ui_cloud_b.png   single clouds, 512 x 256
    ui_cloud_bank.png                a sea of cloud, 1024 x 256, solid at its foot; wraps left to right so it tiles
then python tools/ui_upload.py ui_cloud_a ui_cloud_b ui_cloud_bank
    ... -- cover [folder]            the clouds that close over the whole screen (src/client/UI/CloudCover, owner 2026-12-22: "isnt animated
                                     enough for my liking"), default: assets/ui
    cover_wall.png                   a wall of heaps without a gap, 1024 x 1024, opaque; wraps both ways
    cover_tear_l.png, cover_tear_r.png   the wall's last tile with its torn edge, for the half on the left and the half on the right; wrap upward
    cover_a.png, cover_b.png, cover_c.png   big heaps closed all round: a dome 1024 x 768, a tower 768 x 1024, a long bank 1024 x 512
    cover_mid.png                    two heaps for the middle distance, 512 x 512 each
    cover_bits.png                   left: one block tumbling, 4 x 4 pictures of a quarter turn, which looks like all of it; right: 2 x 2 scraps
    cover_shade.png                  soft white shadows, 4 x 2: a falcon and a winged flyer, four pictures of a wing beat each
then python tools/ui_upload.py cover_wall cover_tear_l cover_tear_r cover_a cover_b cover_c cover_mid cover_bits cover_shade
    ... -- storm [folder]            default: assets/textures/vfx
    sky_storm_a.png, sky_storm_b.png the thunderheads that close the sky over the Zeus Storm (Flight/EventArrival BANK, TOWER, ROLL, SHELF),
                                     lit from their right by the strike; then python tools/vfx_upload.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Euler, Matrix, Vector  # noqa: E402

from blockkit import _box, ortho  # noqa: E402
import film_clouds as C  # noqa: E402
import studlib as S  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
STORM, COVER = "storm" in ARGS, "cover" in ARGS
OUT = next((a for a in ARGS if a not in ("storm", "cover")), os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets", *(("textures", "vfx") if STORM else ("ui",))))
SOFT = ((178, 190, 246), (222, 231, 255), (232, 238, 255), (255, 255, 255))
FAR = ((150, 170, 240), (184, 204, 250), (196, 214, 252), (226, 236, 255))      # the row behind
SEED = [int(q) for q in os.environ.get("SEEDS", "5,9").split(",")]
W = 102.4                                                                        # studs in the bank's 1024 pixels


def show(mesh, at):
    v, f, c, n = mesh
    me = bpy.data.meshes.new("cloud")
    me.from_pydata([tuple(q) for q in v], [], [list(map(int, q)) for q in f])
    me.update()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    rgb = np.clip(np.asarray(c, float) / 255, 0, 1)
    lin = np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055) ** 2.4)
    ca.data.foreach_set("color", np.hstack([lin, np.ones((len(lin), 1))]).ravel())
    me.normals_split_custom_set_from_vertices([tuple(q) for q in n])
    m = bpy.data.materials.get("cloud") or bpy.data.materials.new("cloud")
    m.use_nodes = True
    nt = m.node_tree
    if "Col" not in nt.nodes:
        vc, b = nt.nodes.new("ShaderNodeVertexColor"), nt.nodes["Principled BSDF"]
        vc.name = vc.layer_name = "Col"
        nt.links.new(vc.outputs[0], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = .9, .1
    me.materials.append(m)
    o = bpy.data.objects.new("cloud", me)
    o.location = at
    bpy.context.scene.collection.objects.link(o)
    return o


def stage(lights=(("key", 1.75, (.35, .55, -1), (1, 1, 1)), ("fill", .55, (-.5, 1, .1), (1, 1, 1))), air=(.8, .85, 1, .62)):
    S.new_scene()
    for nm, e, dv, tint in lights:                               # from above: every block a white head and a shaded front
        d = bpy.data.lights.new(nm, "SUN")
        d.energy, d.angle, d.color = e, .3, tint
        q = bpy.data.objects.new(nm, d)
        q.rotation_euler = Vector(dv).to_track_quat("-Z", "Y").to_euler()
        bpy.context.scene.collection.objects.link(q)
    w = bpy.context.scene.world.node_tree.nodes["Background"]
    w.inputs[0].default_value, w.inputs[1].default_value = (*air[:3], 1), air[3]


def shot(name, centre, wide, w, h):
    ortho(centre, wide, width=w, height=h, elev=0)
    sc = bpy.context.scene
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("wrote", sc.render.filepath)


def thunderheads():
    """each cloud is a crowd of columns { x, y, wide, high } and fills its box { x, y, wide, high } of the sheet, ten pixels a stud"""
    dark = ((26, 22, 104), (54, 52, 164), (72, 78, 200), (160, 206, 255))
    for name, w, h, clouds in (
        ("sky_storm_a", 1024, 1024, (((8, 8, 820, 416), ((0, 0, 30, 36), (-20, -2, 26, 22), (21, -2, 26, 25), (-34, -3, 18, 11), (35, -3, 18, 12), (-9, -9, 20, 12), (11, -9, 20, 14))),
                                     ((8, 440, 533, 484), ((0, 0, 30, 46), (-12, -2, 24, 28), (13, -2, 24, 31), (-2, -10, 24, 17), (-21, -3, 14, 11), (22, -3, 14, 13))))),
        ("sky_storm_b", 1024, 512, (((8, 8, 718, 275), ((-22, 0, 22, 20), (0, 0, 24, 23), (22, 0, 20, 17), (-34, -2, 14, 9), (34, -2, 13, 8), (-10, -7, 18, 11), (12, -7, 18, 11))),
                                    ((8, 300, 749, 178), [(x, -3 * (k % 2), 15, 8 + 4 * (k % 3)) for k, x in enumerate(range(-32, 33, 8))])))):
        stage((("key", 9, (-1, .12, -.5), (.6, .92, 1)), ("fill", .35, (.35, 1, -.2), (.6, .5, 1))), (.3, .28, .9, .42))
        for seed, ((bx, by, bw, bh), crowd) in enumerate(clouds):
            p = C.Pile(C.air(dark, max(q[3] for q in crowd), 0, 1.1), 50 + seed, tilt=13, bevel=.17)
            for x, y, wide, high in crowd:
                z = 0
                while z < high:
                    size = wide * (.78 - .36 * z / high) * p.r.uniform(.92, 1.08)
                    C.head(p, (x + p.r.uniform(-.08, .08) * wide, y, z), size, (.12 * x / 30, -1, .5), (6, 0))
                    z += size * .62
            o = show(p.mesh(), (0, 0, 0))
            v = np.array([q.co for q in o.data.vertices])
            lo, hi = v.min(0), v.max(0)
            k = np.array((bw / 10 / (hi[0] - lo[0]), 1, bh / 10 / (hi[2] - lo[2])))
            o.scale, o.location = k, -lo * k + np.array((bx / 10, 400 * seed, -(by + bh) / 10))  # far behind the other: it throws no shadow on it
        shot(name, (w / 20, 0, -h / 20), w / 10, w, h)


def loose(heap):
    """the blocks of a heap as they lie in each other: only a picture is taken of them, so they need not be fused"""
    V, F, K, N = [], [], [], []
    for c, size, R, bev, tone, taper in heap.blocks:
        v, n, f = _box(size, bev, taper)
        w = np.array([R @ Vector(q) + c for q in v])
        z0, z1 = w[:, 2].min(), w[:, 2].max()
        tone = tone or heap.tone
        lo, hi = [np.array(q, float) for q in (tone(c, z0, z1) if callable(tone) else tone)]
        F += [[k + len(V) for k in q] for q in f]
        V += list(w)
        K += [lo + (hi - lo) * (q[2] - z0) / (z1 - z0) for q in w]
        N += [R @ Vector(q) for q in n]
    return np.array(V), F, np.array(K), np.array(N)


def pixels(name, fn):
    """rewrites a finished picture: fn takes and gives rows of straight RGBA, 0 to 1, the first row at the bottom"""
    im = bpy.data.images.load(os.path.join(OUT, name + ".png"), check_existing=False)
    im.alpha_mode = "CHANNEL_PACKED"
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    im.pixels.foreach_set(np.clip(fn(a.reshape(h, w, 4)), 0, 1).astype(np.float32).ravel())
    im.filepath_raw, im.file_format = os.path.join(OUT, name + ".png"), "PNG"
    im.save()


def blur(a, r):
    """three box blurs of a plane, which add up to a round one"""
    for _ in range(3):
        for ax in (0, 1):
            c = np.cumsum(np.concatenate([np.zeros_like(a.take([0], ax)), np.pad(a, [(r, r) if k == ax else (0, 0) for k in (0, 1)])], ax), ax, np.float64)
            n = a.shape[ax]
            a = (c.take(range(2 * r + 1, n + 2 * r + 1), ax) - c.take(range(n), ax)) / (2 * r + 1)
    return a


def shadowed(a):
    """a soft shade behind a heap: white clouds before white clouds were one white field without it"""
    w = a.shape[1]
    s = blur(np.roll(a[..., 3], -w // 60, 0), w // 45) * .5
    al = a[..., 3] + s * (1 - a[..., 3])
    rgb = (a[..., :3] * a[..., 3:] + np.array((.36, .42, .78)) * (s * (1 - a[..., 3]))[..., None]) / np.maximum(al, 1e-4)[..., None]
    return np.dstack([rgb, al])


def billow(p, x, y, z, s, out, front=4, crumbs=3):
    """a big block with others nearly as big sunk into its sides, so they are one stepped mass as in our cumulus, and crumbs at its edge"""
    r = p.r
    p.put(x, y, z, s)
    turn = r.uniform(0, 7)
    for i in range(front):
        a, k = turn + i * 6.283 / front + r.uniform(-.3, .3), r.uniform(.6, .76)
        dx, dz = np.cos(a), np.sin(a)
        m = s * .5 * r.uniform(.72, .9) / max(abs(dx), abs(dz))
        p.put(x + dx * m + out[0] * s * .08, y - s * r.uniform(.02, .3), z + dz * m + out[1] * s * .08, s * k)
    for i in range(crumbs):
        a, k = turn + 1 + i * 2.39996, r.uniform(.24, .36)
        dx, dz = np.cos(a), np.sin(a)
        m = s * r.uniform(.5, .58) / max(abs(dx), abs(dz))
        p.put(x + dx * m, y - s * r.uniform(-.1, .34), z + dz * m, s * k)


BOLD = (("key", 2.3, (.3, .5, -1), (1, 1, 1)), ("fill", .4, (-.5, 1, .1), (1, 1, 1)))      # large on the screen, they need more light and shade than a small cloud


def cover():
    C.Pile.mesh = lambda self: loose(self.h)
    # ---- the wall: billows as thick as they come, none on another; what crosses an edge comes in again on the other side
    r = np.random.default_rng(12)
    spots = []
    for size in (31, 31, 30, 25, 25, 24, 24, 19, 19, 18, 18, 18, 15, 15, 15, 15, 15):
        best, far = None, -1
        for _ in range(400):                                     # the freest of many places
            q = r.uniform(0, W, 2)
            d = min([np.hypot(*((q - o[:2] + W / 2) % W - W / 2)) - .5 * (o[2] + size) for o in spots] or [0])
            if d > far:
                best, far = q, d
        spots.append((*best, size))
    heaps = []                                                   # { its middle, its size, its mesh }, those behind come last
    for i, (x, z, size) in enumerate(spots):
        p = C.Pile(C.air(SOFT, size * 1.7, z - size * .9, 1.3), 200 + i, tilt=7, bevel=.17)
        billow(p, x, (9 if size > 28 else 2 if size > 20 else -5) + r.uniform(-3, 3), z, size, (r.uniform(-.5, .5), .5), 5, 2)
        heaps.append((x, size, p.mesh()))
    for k in range(4):
        for j in range(4):
            p = C.Pile(((150, 166, 236), (188, 204, 250)), 300 + k + 4 * j, tilt=9, bevel=.17)
            p.put((k + .5) * W / 4, 34, (j + .5) * W / 4, 29)
            heaps.append(((k + .5) * W / 4, 29, p.mesh()))
    edge = []                                                    # the billows that make the torn edge: { how far out, how high, size }
    for i, (out, size) in enumerate(((.27, 21), (.2, 26), (.31, 17), (.22, 24), (.3, 19), (.19, 25), (.28, 20))):
        p = C.Pile(C.air(SOFT, size * 1.7, -size * .9, 1.3), 260 + i, tilt=8, bevel=.17)
        billow(p, 0, 12 - i % 3 * 6, 0, size, (0, .5), 5, 3)
        edge.append((out * W, (i + .3) * W / 7, p.mesh()))
    # whole; and its last tile to the left and to the right: the heaps that reach no further than the tear, and the edge over them
    for name, side in (("cover_wall", 0), ("cover_tear_l", 1), ("cover_tear_r", -1)):
        stage(BOLD, (.72, .8, 1, .56))
        for x, size, mesh in heaps:
            for k in range(-1, 2):
                reach = side * (x + k * W - W / 2) + size * .75  # how far it stands out past the middle of the picture
                for j in range(-1, 2):
                    if not side or reach < W * (.4 if size == 29 else .3):      # the blocks behind stand further out: no hole up to there
                        show(mesh, (k * W, 0, j * W))
        for out, z, mesh in edge if side else ():
            for j in range(-1, 2):
                show(mesh, (W / 2 + side * out, 0, z + j * W))
        shot(name, (W / 2, 0, W / 2), W, 1024, 1024)
        if not side:
            pixels(name, lambda a: np.dstack([a[..., :3] * a[..., 3:] + np.array((.62, .69, .95)) * (1 - a[..., 3:]), np.ones(a.shape[:2])]))
    # ---- the big heaps, closed all round: { x, z, size }, the first ones behind
    for name, w, h, seed, crowd in (
        ("cover_a", 1024, 768, 21, ((2, 20, 30), (-20, 11, 27), (23, 9, 28), (0, -2, 34), (-38, -5, 19), (41, -7, 17), (-21, -13, 26), (22, -14, 25))),
        ("cover_b", 768, 1024, 34, ((3, 34, 24), (-6, 17, 29), (14, 14, 22), (4, -3, 33), (-18, -8, 20), (22, -12, 20), (-8, -26, 30), (15, -30, 27))),
        ("cover_c", 1024, 512, 47, ((8, 9, 23), (-14, 8, 21), (-3, -2, 28), (25, 0, 24), (-28, -1, 22), (42, -5, 16), (-44, -4, 15), (12, -8, 19)))):
        stage(BOLD, (.72, .8, 1, .56))
        lo, hi = min(q[1] - q[2] * .7 for q in crowd), max(q[1] + q[2] * .7 for q in crowd)
        p = C.Pile(C.air(SOFT, hi - lo, lo, 1.3), seed, tilt=7, bevel=.17)
        for i, (x, z, s) in enumerate(crowd):
            billow(p, x, -4 * i, z, s, (x / 26, .35 + z / 40), 4, 4 if s < 25 else 2)
        show(p.mesh(), (0, 0, 0))
        fit(name, w, h)
    # ---- the middle distance
    stage(BOLD, (.72, .8, 1, .56))
    for i, crowd in enumerate((((3, 9, 15), (0, -2, 20), (-12, -5, 13), (12, -7, 13)), ((-9, 4, 15), (4, 1, 20), (-6, -8, 14), (15, -5, 12)))):
        p = C.Pile(C.air(SOFT, 36, -17, 1.3), 60 + i, tilt=7, bevel=.17)
        for k, (x, z, s) in enumerate(crowd):
            billow(p, x, -3 * k, z, s, (x / 14, .4 + z / 20), 4, 3)
        show(p.mesh(), (W / 4 + i * W / 2, 400 * i, 0))
    shot("cover_mid", (W / 2, 0, 0), W * 1.06, 1024, 512)
    pixels("cover_mid", shadowed)
    # ---- one block tumbling, and scraps
    stage(BOLD, (.72, .8, 1, .56))
    tilt = Euler((np.radians(24), np.radians(31), 0)).to_matrix()
    for k in range(16):
        p = C.Pile(((176, 188, 244), (255, 255, 255)), 1, bevel=.17)
        p.h.add((0, 0, 0), (7.4, 7.4, 7.4), [np.degrees(q) for q in (tilt @ Euler((0, 0, np.radians(90 * k / 16))).to_matrix()).to_euler()])
        show(p.mesh(), (12.8 * (k % 4 + .5), 60 * k, 25.6 - 12.8 * (k // 4 + .5)))
    for k in range(4):
        p = C.Pile(C.air(SOFT, 20, -9, 1.4), 80 + k, tilt=22, bevel=.17)
        for i in range(8):
            a, far = i * 2.4 + k, (2.6 * i ** .62)
            p.put(far * np.cos(a) * 1.25, far * np.sin(a) * .5, far * np.sin(a) * .8, (8.5, 6.4, 6, 5, 4.2, 3, 2.3, 1.8)[i])
        show(p.mesh(), (51.2 + 25.6 * (k % 2 + .5), 1200 + 60 * k, 25.6 - 25.6 * (k // 2 + .5)))
    shot("cover_bits", (W / 2, 0, 0), W, 1024, 512)
    shades()


def fit(name, w, h):
    """a picture round everything in the scene, with room for the shade behind it"""
    v = np.concatenate([[o.matrix_world @ q.co for q in o.data.vertices] for o in bpy.context.scene.objects if o.type == "MESH"])
    lo, hi = v.min(0), v.max(0)
    a = 1.1 * max((hi[0] - lo[0]) / w, (hi[2] - lo[2]) / h)       # studs a pixel
    shot(name, ((lo[0] + hi[0]) / 2, 0, (lo[2] + hi[2]) / 2), a * max(w, h), w, h)
    pixels(name, shadowed)


def shades():
    """who flies past behind the wall, seen from behind: a falcon and a flyer of blocks with the first wings"""
    stage()
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    for k in range(8):
        have = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(root, "assets", "models", *(("SculptPets", "DawnFalcon.glb") if k < 4 else ("VoxelWings", "FeatherStarter.glb"))))
        new = [o for o in bpy.data.objects if o not in have]
        if k >= 4:
            p = C.Pile(((0, 0, 0), (0, 0, 0)), 1, tilt=0, bevel=.17)
            for c, size in (((0, 0, 3.1), (1.35, 1.2, 1.35)), ((0, 0, 1.2), (2, 1, 2.1)), ((-1.45, 0, 2.6), (.85, 1, 2.5)), ((1.45, 0, 2.6), (.85, 1, 2.5)), ((-.52, 0, -.95), (.9, 1, 2.2)), ((.52, 0, -.75), (.9, 1, 1.8))):
                p.h.add(c, size)
            new.append(show(p.mesh(), (0, 0, 0)))
        at = bpy.data.objects.new("at", None)
        bpy.context.scene.collection.objects.link(at)
        turn = np.radians(((78, 38, -2, 38) if k < 4 else (30, 4, -26, 4))[k % 4])   # up, coming down, down, going up
        for o in new:
            n, side = o.name.split(".")[0], 0
            if k < 4:
                side = 0 if o.parent in new and o.parent.name.startswith("Wing") else 1 if n == "WingL" else -1 if n == "WingR" else 0
            else:
                side = 1 if n.endswith("L") else -1 if n.endswith("R") else 0
            if side:
                o.matrix_world = Matrix.Rotation(-side * turn * (1.35 if "Outer" in n else 1), 4, "Y") @ o.matrix_world if k >= 4 else o.matrix_world @ Matrix.Rotation(-side * turn, 4, "Y")
        bpy.context.view_layer.update()
        for o in new:
            if o.parent not in new:
                m = o.matrix_world.copy()
                o.parent = at
                o.matrix_world = m
        at.location = (25.6 * (k % 4 + .5), 80 * k, 12.8 - 25.6 * (k // 4) - (7 if k < 4 else 1))
        at.scale = (2.3, 2.3, 2.3) if k < 4 else (1.9, 1.9, 1.9)
    shot("cover_shade", (W / 2, 0, 0), W, 512, 256)
    pixels("cover_shade", lambda a: np.dstack([np.ones(a.shape[:2] + (3,)), blur(a[..., 3], 2)]))


if STORM:
    thunderheads()
    raise SystemExit
if COVER:
    cover()
    raise SystemExit

# one tall cloud with a lower one leaning on each side: broad at its foot, nothing hanging loose at its ends
for name, heap in (("ui_cloud_a", ((1, 0, 27, 17.5, SEED[0]), (-10.5, -3, 19, 9.5, SEED[0] + 1), (11.5, -2, 17, 8, SEED[0] + 2))),
                   ("ui_cloud_b", ((-2, 0, 27, 14.5, SEED[1]), (-13, -2, 16, 7, SEED[1] + 1), (10.5, -3, 21, 9.5, SEED[1] + 2)))):
    stage()
    lo, hi = [], []
    for x, y, L, H, seed in heap:
        o = show(C.cumulus(L, 13, H, seed, pal=SOFT, n=7), (x, y, 0))
        v = np.array([o.matrix_world @ q.co for q in o.data.vertices]) + (x, y, 0)
        lo.append(v.min(0)), hi.append(v.max(0))
    lo, hi = np.min(lo, 0), np.max(hi, 0)
    shot(name, ((lo[0] + hi[0]) / 2, 0, (lo[2] + hi[2]) / 2), max((hi[0] - lo[0]) * 1.04, (hi[2] - lo[2]) * 2.1), 512, 256)

stage()
for z, y, pal, row in ((-11.5, 40, FAR, ((0, 38, 19, 5), (27, 34, 16, 8), (50, 40, 20, 14), (79, 36, 17.5, 21))),
                       (-16, 0, SOFT, ((12, 32, 17, 2), (35, 36, 18.5, 9), (60, 33, 16, 17), (84, 36, 19, 25)))):
    for x, L, H, seed in row:
        m = C.cumulus(L, 15, H, seed, pal=pal, n=7)
        for k in (-1, 0, 1):                                     # the same cloud a picture further on both sides: the tile has no seam
            show(m, (x + k * W, y, z))
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, y + 9, -30))      # nothing shows through below the heads
    b = bpy.context.object
    b.dimensions = (4 * W, 6, 52 if y else 44)
    b.data.materials.append(bpy.data.materials["cloud"])
    ca = b.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    ca.data.foreach_set("color", [q for _ in ca.data for q in (.55, .66, .97, 1)])
shot("ui_cloud_bank", (W / 2, 0, 0), W, 1024, 256)
