"""block_puffs (owner, 2026-12-22: "Make sure that the artstyle for everything is the same, The blocky cartoon one of the clouds looks
pretty good for now"): the painted clouds and puffs as heaps of the films' own blocks (film_clouds.py, blockkit.py). They replaced the
faceted clouds of the loading screen and the soft round smoke, under the same names and sizes, so no script had to change. Fire
and gas keep their soft light, and the blocks stand in it ("bring it back", the owner on light that a helper had taken off).
    blender -b --factory-startup -t 4 -P tools/art/block_puffs.py -- [name ...]        the pictures of PUFFS, into their folders
    blender -b --factory-startup -t 4 -P tools/art/block_puffs.py -- load <folder>     cloud_*.png for tools/loading_art.py
Then upload: tools/vfx_upload.py <name ...>, tools/ui_upload.py ui_puff load_mid ..."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

from blockkit import ortho  # noqa: E402
from film_clouds import Pile, air, head  # noqa: E402
import studlib as S  # noqa: E402

sys.modules.setdefault("PIL", type(sys)("PIL")).Image = None                            # Blender has none; the painters' noise does without it
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from event_sky import fbm, lattice, smooth  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VFX, UI = os.path.join(ROOT, "assets", "textures", "vfx"), os.path.join(ROOT, "assets", "ui")
DAY = ((148, 178, 250), (212, 227, 255), (240, 245, 255), (255, 255, 250))       # a cloud's foot low and high, its head low and high


def stage(lights, world):
    S.new_scene()
    sc = bpy.context.scene
    for energy, way, tint in lights:
        d = bpy.data.lights.new("sun", "SUN")
        d.energy, d.angle, d.color = energy, .25, tint
        o = bpy.data.objects.new("sun", d)
        o.rotation_euler = Vector(way).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(o)
    back = sc.world.node_tree.nodes["Background"].inputs
    back[0].default_value, back[1].default_value = (*world[:3], 1), world[3]


def show(pile, at=(0, 0, 0)):
    """a pile's blocks as they stand: a picture needs no fused skin"""
    info, col, nor = [], [], []
    o = pile.h._body(pile.h.blocks, info, "puff")[0]
    for _, w, n, z0, z1, lo, hi, _ in info:
        k = np.clip((w[:, 2:3] - z0) / max(z1 - z0, 1e-6), 0, 1)
        c = (lo * (1 - k) + hi * k) / 255
        col.append(np.concatenate([np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4), np.ones((len(c), 1))], 1))
        nor.append(n / np.linalg.norm(n, axis=1)[:, None])
    me = o.data
    me.materials.clear()
    me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER").data.foreach_set("color", np.concatenate(col).ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.normals_split_custom_set([tuple(q) for q in np.concatenate(nor)])
    m = bpy.data.materials.get("puff") or bpy.data.materials.new("puff")
    if not m.use_nodes or "Col" not in m.node_tree.nodes:
        m.use_nodes = True
        b, vc = m.node_tree.nodes["Principled BSDF"], m.node_tree.nodes.new("ShaderNodeVertexColor")
        vc.name = vc.layer_name = "Col"
        m.node_tree.links.new(vc.outputs[0], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = .9, .1
    me.materials.append(m)
    o.location = at
    return o


def bounds():
    bpy.context.view_layer.update()
    v = np.concatenate([[o.matrix_world @ q.co for q in o.data.vertices] for o in bpy.context.scene.objects if o.type == "MESH"])
    return v.min(0), v.max(0)


def shot(path, w, h, centre, wide, elev=0):
    ortho(centre, wide, width=w, height=h, elev=elev)
    r = bpy.context.scene.render
    r.resolution_percentage, r.filepath = 100, os.path.abspath(path)
    bpy.ops.render.render(write_still=True)


def frame(px, z, wide, elev=18):
    """what the camera sees, as rows of rgba 0 .. 1 from the top"""
    path = os.path.join(bpy.app.tempdir, "frame.png")
    shot(path, px, px, (0, 0, z), wide, elev)
    im = bpy.data.images.load(path)
    a = np.array(im.pixels[:], np.float32).reshape(px, px, 4)[::-1]
    bpy.data.images.remove(im)
    return a


def over(top, lum, alpha):
    """the blocks of a frame laid over their light { brightness, alpha }, which fades to nothing before the frame's edge"""
    n = top.shape[0]
    rim = np.clip(np.minimum(np.arange(n), np.arange(n)[::-1]) / (.09 * n), 0, 1)
    k, under = top[..., 3], np.clip(alpha, 0, 1) * np.minimum.outer(rim, rim) * (1 - top[..., 3])
    out = np.empty_like(top)
    out[..., 3] = k + under
    out[..., :3] = (top[..., :3] * k[..., None] + (np.zeros_like(k) + lum)[..., None] * under[..., None]) / np.maximum(out[..., 3:], 1e-4)
    return out


def glow(a, wide, much):
    """the light round a burning heap, as the soft pictures had it: the blocks' own shape, blurred, behind them"""
    n = a.shape[0]
    k = np.exp(-.5 * (np.arange(-3 * wide, 3 * wide + 1) / wide) ** 2)
    soft = a[..., 3]
    for _ in 0, 1:
        soft = np.array([np.convolve(row, k / k.sum())[3 * wide:3 * wide + n] for row in soft]).T
    return over(a, 1, much * soft)


def grid(n):
    q = (np.arange(n) + .5) / n * 2 - 1
    return np.meshgrid(q, -q)


def save(folder, name, frames):
    """one picture, or sixteen in a 4 x 4 book; under the clear pixels lies the cloud's own light tone, so no dark rim shows"""
    g = 4 if len(frames) == 16 else 1
    a = np.concatenate([np.concatenate(frames[i * g:i * g + g], 1) for i in range(g)], 0)
    solid = a[..., 3] > .5
    a[..., :3] = np.where(a[..., 3:] < 1 / 255, a[solid][:, :3].mean(0), a[..., :3])
    im = bpy.data.images.new(name, a.shape[1], a.shape[0], alpha=True)
    im.pixels.foreach_set(a[::-1].ravel())
    im.filepath_raw, im.file_format = os.path.join(folder, name + ".png"), "PNG"
    im.save()
    print("wrote", im.filepath_raw, a.shape[:2], "border alpha", float(max(max(f[0, :, 3].max(), f[-1, :, 3].max(), f[:, 0, 3].max(), f[:, -1, 3].max()) for f in frames)), flush=True)


# ---------------------------------------------------------------------------------------------- the loading screen
# picture size, seed, then a cloud's steps from left to right { x, size }, about 100 wide
CLOUDS = {
    "mid": (900, 233, 4, ((-45.5, 6), (-37.5, 9.5), (-26.5, 12), (-13.5, 14.5), (1.5, 17.5), (16, 14), (27.5, 11), (37, 9), (45, 6))),
    "big": (1024, 328, 7, ((-45, 7.5), (-36, 11.5), (-24, 15.5), (-7.5, 22), (11, 18.5), (26, 14), (37, 11), (45.5, 7))),
    "small": (900, 191, 2, ((-45.5, 6), (-37, 9), (-26, 12), (-13.5, 11), (0, 13), (14, 15.5), (27, 11), (37, 8.5), (45, 6))),
    "bank": (2048, 290, 5, tuple(zip(np.linspace(-46, 46, 14), (6.5, 9, 7.8, 6.2, 8.4, 10, 7.8, 6.2, 7.6, 9.6, 8.4, 6.4, 8.2, 7)))),
}


def steps(seed, crowd):
    """a cloud on a flat foot: a big block a step, smaller ones on its head, and a row of low ones before the joints"""
    top = max(s for _, s in crowd)
    p = Pile(air(DAY, 1.45 * top, 0, 1.4), seed, tilt=9, bevel=.17)
    r = p.r
    for i, (x, s) in enumerate(crowd):
        p.put(x, 0, s * .48, s, (1.1, 1, 1))
        side = (-1) ** (i + seed)
        if s > .45 * top:
            t = s * r.uniform(.52, .66)
            p.put(x + side * .16 * s, .05 * s, s * .96 + t * .2, t, (1.08, 1, 1))
        if s > .8 * top:
            t = s * r.uniform(.34, .42)
            p.put(x - side * .36 * s, -.1 * s, s * .96 + t * .12, t)
        if i:
            w, z = crowd[i - 1]
            t = min(s, z) * r.uniform(.5, .66)
            p.put((x + w) / 2 + r.uniform(-.12, .12) * s, -max(s, z) * .5, t * .47, t, (1.12, 1, 1))
    return p


def load(out):
    for name in ARGS[2:] or CLOUDS:
        w, h, seed, crowd = CLOUDS[name]
        stage(((2.5, (.34, .62, -1), (1, .97, .9)), (.66, (-.5, 1, .15), (.92, .95, 1))), (.7, .8, 1, .86))
        o = show(steps(seed, crowd))
        lo, hi = bounds()
        o.scale = (1, 1, (hi[0] - lo[0]) * h / w / (hi[2] - lo[2]))        # the picture keeps its own shape: the screen and the tier cards count on it
        print(name, "stretched", round(o.scale[2], 3), len(o.data.polygons) // 26, "blocks")
        lo, hi = bounds()
        shot(os.path.join(out, f"cloud_{name}.png"), w, h, ((lo[0] + hi[0]) / 2, 0, (lo[2] + hi[2]) / 2), hi[0] - lo[0])


# ------------------------------------------------------------------------------------------------------ smoke and dust
GREY = ((112, 120, 168), (176, 186, 224), (206, 214, 240), (255, 255, 255))          # nearly without a colour: each effect tints its own


def ease(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def burst_of(seed, n, spread, big):
    """the blocks of one puff { angle, distance, height, size, when it goes, spin }: the big ones in the middle, small ones out"""
    r = np.random.default_rng(seed)
    out = []
    for i in range(n):
        d = ((i + .4) / n) ** .6
        out.append((i * 2.39996 + r.uniform(-.3, .3), d * spread, r.uniform(-.3, .42) * (1 - .3 * d), big * (1 - .55 * d) * r.uniform(.85, 1.15), .3 * (1 - d) + r.uniform(0, .1), r.uniform(-1, 1, 3)))
    return out


def puff(lumps, t, rise=.3):
    """a puff at the moment t of its life, 0 .. 1: it bursts, swells, then each block shrinks away in its own time, crisp to the end"""
    p = Pile(air(GREY, .95, -.55, 1.1), 1, tilt=0, bevel=.17)
    for a, d, z, s, late, spin in lumps:
        k = s * (.45 + .55 * ease((t + .06) / .3)) * (1 + .22 * t) * (1 - ease((t - .3 - late) / .4))
        if k > .035:
            q = d * (.4 + .75 * min(1, t / .55) ** .6)
            p.h.add((q * math.cos(a + .5 * t), q * math.sin(a + .5 * t) * .6, z * (.65 + .5 * t) + rise * t), (k * 1.08, k, k), tuple(spin * (9 + 40 * t)))
    return p


SOFT_SUN = (((2.5, (.42, .5, -1), (1, .985, .95)), (.4, (-.5, 1, .15), (.94, .96, 1))), (.74, .82, 1, .62))


def book(lumps, wide, rise=.3):
    out = []
    for i in range(16):
        stage(*SOFT_SUN)
        p = puff(lumps, i / 16, rise)
        if p.h.blocks:
            show(p)
        out.append(frame(256, .1, wide))
    return out


def one(pile, wide, px, z=0, elev=18):
    stage(*SOFT_SUN)
    show(pile)
    return [frame(px, z, wide, elev)]


def smoke():
    return book(burst_of(5, 22, .95, .74), 3.2)


def aura():
    """the puff at a Common pet's feet: lower and wider than the smoke"""
    return book(burst_of(12, 20, 1.15, .7), 3.4, .16)


def dust():
    return one(puff(burst_of(21, 20, 1.0, .66), .3), 2.6, 256, .06)


def nebula():
    """a bank of coloured gas, soft as it always was, with blocks in its bright heart and crumbs round it; each effect gives it its colour"""
    X, Y = grid(512)
    P, far = np.stack([X, Y, 0 * X], -1), np.stack([np.cos(np.arctan2(Y, X)), np.sin(np.arctan2(Y, X)), 0 * X], -1)
    bend = np.stack([fbm(P * 1.4 + 1, lattice(71), 4), fbm(P * 1.4 + 5, lattice(71), 4), 0 * X], -1)
    n = fbm(P * 2.2 + 2.5 * bend, lattice(72), 6)
    fall = smooth(1.05, .15, np.hypot(X, Y) / (.74 * (.78 + .4 * fbm(far * 1.2 + 3, lattice(73), 3))) + .35 * (bend[..., 0] - .5))
    r = np.random.default_rng(3)
    p = Pile(air(((164, 162, 180), (218, 217, 230), (234, 234, 243), (255, 255, 255)), .5, -.5, 1.0), 3, tilt=16, bevel=.17)
    for i in range(13):
        u, a = ((i + .5) / 13) ** .6, i * 2.39996
        p.put(.62 * u * math.cos(a), r.uniform(-.2, .2), .46 * u * math.sin(a) + .06, .5 * (1 - .5 * u) * r.uniform(.85, 1.15), (1.15, 1, 1))
    for i in range(12):
        a, d = i * 2.39996 + .5, r.uniform(.62, 1.05)
        p.put(1.3 * d * math.cos(a), 0, 1.1 * d * math.sin(a), r.uniform(.06, .17))
    return [over(f, .5 + .5 * smooth(.3, .7, n), .92 * smooth(.12, .9, fall * (.25 + 1.3 * n))) for f in one(p, 3.9, 512)]


def badge():
    """the burst of cloud behind the icon on the boost's hover card (HUDController), four crumbs flying off"""
    p = Pile(air(((150, 184, 250), (206, 224, 255), (228, 238, 255), (255, 255, 255)), 1, -1, 1.2), 6, tilt=12, bevel=.17)
    for x, z, k in ((-.22, .16, .82), (.3, .1, .74), (.02, -.3, .78)):
        p.put(x, -.1, z, k)
    for i in range(10):
        a = i / 10 * 2 * math.pi + .2
        p.put(.8 * math.cos(a), .1 * math.sin(i * 2.4), .74 * math.sin(a), (.56, .66, .48, .6)[i % 4])
    for x, z, k in ((-1.12, .62, .17), (1.1, -.5, .19), (.92, 1.02, .16), (-.86, -1.06, .15)):
        p.put(x, 0, z, k)
    return one(p, 2.5, 256, elev=10)


def fire():
    """a ball of light that swells and burns out, as it always did, and bright blocks thrown out of it, smaller and smaller: never dark ones, for
    the films show it as light, as high as the screen; each effect gives it its colours"""
    r, out = np.random.default_rng(17), []
    lumps = [(i * 2.39996 + r.uniform(-.3, .3), ((i + .5) / 30) ** .55, r.uniform(.17, .3), r.uniform(0, .16), r.uniform(-1, 1, 3)) for i in range(30)]
    X, Y = grid(256)
    for i in range(16):
        t = i / 16
        e = 1 - (1 - t) ** 2.4
        stage(((2.0, (.42, .5, -1), (1, 1, 1)),), (1, 1, 1, .62))
        p = Pile(None, 1, tilt=0, bevel=.17)
        for a, d, s, late, spin in lumps:
            k = 1.12 * s * (.5 + .5 * ease((t + .1) / .2)) * (1 - ease((t - .3 - late) / .5))
            if k > .035:
                q = d * (.32 + 1.05 * e)
                low = 205 + 30 * (1 - ease(1.6 * t))
                p.h.add((q * math.cos(a), q * math.sin(a) * .4, q * math.sin(a) * .92 + .1 * t), (k, k, k), tuple(spin * (14 + 90 * t)), ((low,) * 3, (255,) * 3))
        if p.h.blocks:
            show(p)
        # the light stays inside the blocks thrown out of it, and round: wider, it hid their edges and filled the picture's square
        far = np.hypot(X, Y)
        R = far / (.26 + .68 * e)
        out.append(over(frame(256, .06, 3.2, 10), 1, smooth(.98, .5, far) * (1 - t) ** 1.05 * (1.25 * np.exp(-(1.5 * R) ** 2) + .5 * np.exp(-(1.15 * R) ** 4))))
    return out


def flame():
    """a lick of flame that burns on and on: blocks rise out of its pointed foot and shrink to its tip, white-hot ones before the darker ones, the
    light of the fire round them; after sixteen frames every block is back where it was. As high and as wide as the drawn one was"""
    r, out = np.random.default_rng(6), []
    sway = [(r.uniform(0, 1), r.uniform(-1, 1, 3)) for _ in range(24)]
    for f in range(16):
        t = f / 16
        stage(((1.5, (.42, .5, -1), (1, 1, 1)),), (1, 1, 1, .85))
        p = Pile(None, 1, tilt=0, bevel=.17)
        beat = 1 + .05 * math.sin(math.tau * t)
        p.h.add((0, 0, -.6), (.66 * beat, .6, .66 * beat), (0, 45, 0), ((132,) * 3, (180,) * 3))
        p.h.add((0, -.45, -.64), (.4 / beat, .3, .4 / beat), (0, 45, 0), ((255,) * 3, (255,) * 3))
        for n, y, high, big, tones in ((14, 0, 1.95, .62, ((136, 184), (112, 150))), (9, -.45, 1.15, .36, ((252, 255), (222, 242)))):
            for i in range(n):
                u = (i / n + t) % 1
                k = big * (1 - u) ** .9 * ease((u + .06) / .2) * (1 - ease((u - .86) / .14))
                if k < .04:
                    continue
                side, spin = sway[i + (y != 0) * 14]
                x = (.27 if y == 0 else .1) * (1 - u) ** 1.4 * math.sin(math.tau * side) + .1 * u * math.sin(math.tau * (u + side))
                low, top = (tuple(tones[0][j] * (1 - u) + tones[1][j] * u for j in (0, 1)))
                p.h.add((x, y, -.62 + high * u), (k, k * .8, k * 1.2), tuple(spin * (10 + 40 * u)), ((low,) * 3, (top,) * 3))
        show(p)
        out.append(glow(frame(256, .04, 2.9, 8), 11, .85))
    return out


PUFFS = {"vfx_flame_fb": (VFX, flame), "vfx_smoke_fb": (VFX, smoke), "aura_puff_fb": (VFX, aura), "vfx_burst_fb": (VFX, fire), "vfx_dust": (VFX, dust), "vfx_nebula": (VFX, nebula), "ui_puff": (UI, badge)}
if ARGS[:1] == ["load"]:
    load(ARGS[1])
else:
    for name in ARGS or PUFFS:
        save(PUFFS[name][0], name, PUFFS[name][1]())
