"""loading_scene (owner, 2026-12-23: "Also rework the loading screen" and "I really liked that look of the clouds, for other parts pf
the game"): the world behind the loading screen, in the look of the clouds that close over the screen (ui_block_clouds.py cover):
the same heaps of blocks, but with a golden sun low behind them and blue depth between them.
    blender -b --factory-startup -t 4 -P tools/art/loading_scene.py -- [folder] [sky|far|sea|heaps ...]      default: assets/ui, all
    load_sky.png   the sky: deep blue, the sun low on the right; opaque, 1024 x 576
    load_far.png     the sea of cloud far off, in the air's blue; wraps left to right, 1024 x 256
    load_sea.png     the sea nearer by, big blocks; wraps left to right, 1024 x 352
    load_heaps.png   two heaps closed all round, 512 x 512 each: they come out of the light and pass
then python tools/ui_upload.py load_sky load_far load_sea load_heaps, and their ids go into src/first/LoadingScreen.client.luau"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
# that script paints as soon as it runs: only its functions are taken
exec(compile(open(os.path.join(HERE, "ui_block_clouds.py"), encoding="utf-8").read().split("\nif STORM:")[0], "ui_block_clouds.py", "exec"))

WHAT = [a for a in ARGS if a in ("sky", "far", "sea", "heaps")] or ["sky", "far", "sea", "heaps"]
OUT = next((os.path.abspath(a) for a in ARGS if a not in ("sky", "far", "sea", "heaps")), os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "ui"))
C.Pile.mesh = lambda self: loose(self.h)
SUN = (.68, .64)                                                                 # where it stands on the screen
# three lights, each in a colour of its own, so that paint() can give each its own tints: red = the golden sun behind the clouds, green = the
# cover's key light from above with its soft shadows, blue = the light on the fronts. As coloured lamps they made brown where they met
LIGHT = (("sun", 4.2, (-.55, -.42, -.72), (1, 0, 0)), ("key", 3.5, (-.3, .5, -1), (0, 1, 0)), ("front", 2.2, (.2, 1, .1), (0, 0, 1)))
AIR = (0, .12, .3, 1)
LIT = ((176, 176, 176), (226, 226, 226), (236, 236, 236), (255, 255, 255))       # foot low, foot high, head low, head high
SHADE = ((0, (30, 72, 204)), (.2, (70, 118, 240)), (.45, (128, 166, 252)), (.75, (190, 212, 255)), (1, (228, 238, 255)))
GILT = ((0, (246, 206, 214)), (.3, (255, 208, 138)), (.6, (255, 234, 184)), (1, (255, 252, 242)))
DOWN = 16                                                                        # degrees the camera looks down, so the golden tops show


def shot(name, centre, wide, w, h):
    bpy.data.lights["front"].use_shadow = False                  # the row before must not darken the one behind it
    bpy.context.scene.eevee.taa_render_samples = 128
    ortho(centre, wide, width=w, height=h, elev=DOWN)
    bpy.context.scene.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("wrote", bpy.context.scene.render.filepath)


def stops(y, rows):
    at = [r[0] for r in rows]
    return np.dstack([np.interp(y, at, [r[1][k] for r in rows]) for k in range(3)])


def paint(a, sun=1):
    """the three lights of a finished picture in their own tints: blue to white by the key and the front, and gold where the sun falls;
    sun = how much of it gets there, per row (gold on sunken blue is grey)"""
    m = np.clip(a[..., :3], 0, 1) ** 2.2
    lit = stops(np.clip(.8 * m[..., 1] + .34 * m[..., 2], 0, 1), SHADE)
    k = np.clip((m[..., 0] - .1) / .28, 0, 1)                    # none where only a little of it leaks in: gold on blue is brown there
    k = (k * k * (3 - 2 * k))[..., None] * .92 * sun
    return np.dstack([(lit + (stops(np.clip(m[..., 0], 0, 1), GILT) - lit) * k) / 255, a[..., 3]])


def sky(w=1024, h=576):
    y, x = np.mgrid[0:h, 0:w]
    y, x = (y + .5) / h, (x + .5) / w
    a = stops(y, ((0, (6, 50, 188)), (.24, (12, 84, 230)), (.46, (32, 130, 255)), (.6, (96, 188, 255)), (.71, (170, 226, 255)), (.84, (74, 142, 246)), (1, (26, 76, 204))))
    dx, dy = (x - SUN[0]) * w / h, y - SUN[1]
    d = np.hypot(dx, dy)

    def over(a, col, k):
        return a + (np.array(col, float) - a) * np.clip(k, 0, 1)[..., None]
    low = np.hypot(dx * .62, dy * 1.5)                                                               # the glow lies along the horizon
    a = over(a, (255, 236, 222), .72 * np.exp(-(low / .3) ** 1.7))                                     # by way of a pale peach: blue straight into gold is olive
    a = over(a, (255, 208, 124), .9 * np.exp(-(low / .17) ** 1.7))
    a = over(a, (255, 240, 190), .95 * np.exp(-(d / .13) ** 1.6))
    a = over(a, (255, 255, 246), 1.3 * np.exp(-(d / .062) ** 2.4))
    edge = np.hypot((x - .5) * 1.1, (y - .52) * 1.05)
    a = over(a, (6, 34, 140), .62 * np.clip((edge - .38) / .42, 0, 1) ** 1.5)                          # the corners sink into blue
    im = bpy.data.images.new("sky", w, h)
    im.pixels.foreach_set(np.dstack([a[::-1] / 255, np.ones((h, w))]).astype(np.float32).ravel())
    im.filepath_raw, im.file_format = os.path.join(OUT, "load_sky.png"), "PNG"
    im.save()


def sea(name, h, rows, foot, haze):
    """rows of billows from the back to the front: { how deep, how high, size, how many, seed }; foot = the blue that everything sinks
    into toward the picture's foot, haze = how much of it lies over the heads"""
    stage(LIGHT, AIR)
    top = h / 1024 * W
    for depth, up, size, n, seed in rows:
        z = (up - top / 2 - depth * np.sin(np.radians(DOWN))) / np.cos(np.radians(DOWN))
        r = np.random.default_rng(seed)
        for i in range(n):
            s = size * r.uniform(.62, 1.36)
            x, h1 = (i + .5 + r.uniform(-.28, .28)) * W / n, z + size * r.uniform(-.3, .4)
            p = C.Pile(C.air(LIT, size * 1.7, z - size * .9, 1.3), seed * 40 + i, tilt=13, bevel=.17)
            billow(p, x, depth, h1, s, (r.uniform(-.6, .6), .6), 6, 6)
            for k in range(1, 4):                                # its own column below it, so nothing shows through
                p.put(x + r.uniform(-.1, .1) * s, depth + 2, h1 - s * .8 * k, s * 1.1)
            m = p.mesh()
            for k in (-1, 0, 1):                                 # what crosses the edge comes in again on the other side
                show(m, (k * W, 0, 0))
    shot(name, (W / 2, 0, 0), W, 1024, h)

    def sink(a):
        u = np.linspace(0, 1, a.shape[0])[:, None, None]         # the first row is the foot
        k = haze + (1 - haze) * np.clip(1 - u / .85, 0, 1) ** 1.5
        a = paint(a, np.clip(1.25 - 2.9 * k, 0, 1) if haze < .2 else 1 - k)
        solid = np.maximum(a[..., 3:], np.clip((.55 - u) / .1, 0, 1))                                  # no slit between two columns
        return np.dstack([(a[..., :3] * a[..., 3:] + np.array(foot) / 255 * (solid - a[..., 3:])) / np.maximum(solid, 1e-4) * (1 - k) + np.array(foot) / 255 * k, solid])
    pixels(name, sink)


def heaps():
    stage(LIGHT, AIR)
    wide = W * 1.16
    for i, crowd in enumerate((((0, 3, 15), (-10, -3, 13), (10, -5, 13), (4, 14, 11), (-7, 11, 9), (17, 4, 8), (-19, -8, 8), (1, -11, 12), (18, -12, 8)),
                               ((-3, 1, 15), (9, 4, 14), (-13, 5, 11), (2, 14, 10), (-9, -9, 12), (6, -10, 12), (18, -5, 10), (-20, -3, 7), (15, 13, 8)))):
        p = C.Pile(C.air(LIT, 36, -17, 1.3), 160 + i, tilt=11, bevel=.17)
        for k, (x, z, s) in enumerate(crowd):
            billow(p, x, 2 * (k % 3) - 4 * (z < 0), z, s, (x / 14, .4 + z / 20), 5, 4)
        show(p.mesh(), (W / 2 + (i - .5) * wide / 2, 0, 0))
    shot("load_heaps", (W / 2, 0, 0), wide, 1024, 512)

    def close(a):
        assert not a[:, [0, 511, 512, 1023], 3].any() and not a[[0, 511], :, 3].any(), "a heap is cut off at the edge of its picture"
        k = np.clip(1 - np.linspace(-.12, 1.05, 512) / .7, 0, 1)[:, None, None] ** 1.3                 # their feet sink into the blue
        a = paint(a, 1 - k)
        return np.dstack([a[..., :3] * (1 - .8 * k) + np.array((34, 84, 226)) / 255 * .8 * k, a[..., 3]])
    pixels("load_heaps", close)


if "sky" in WHAT:
    sky()
if "far" in WHAT:
    sea("load_far", 256, ((60, 14, 6, 13, 1), (40, 9, 7, 11, 2), (20, 3, 8, 9, 3)), (132, 184, 255), .26)
if "sea" in WHAT:
    sea("load_sea", 352, ((75, 20, 8, 11, 4), (50, 15, 9.5, 10, 5), (25, 9, 10.5, 9, 7), (0, 1, 12, 8, 8)), (22, 70, 206), .04)
if "heaps" in WHAT:
    heaps()
