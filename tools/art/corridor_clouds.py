"""corridor_clouds (owner, 2026-12-22: "Make sure that the artstyle for everything is the same, The blocky cartoon one of the
clouds looks pretty good for now"): the clouds of the flight corridor and the hub's sky, heaps of soft-edged blocks fused into
closed skins (blockkit) under the names and sizes of the stair-stepped ones, so the builders need no change. With the light of the
clouds between two places baked in since 2026-12-23 (blockkit.lit).
    blender -b --factory-startup -t 4 -P tools/art/corridor_clouds.py -- [Name ...] [render <png>]
writes assets/models/Vox/corridor/<Name>.glb and its rows in build_info.json and sky_props.json; tools/world_light.py (bake
Vox/corridor/<Name>, put) installs them. Near white: the builders tint them. Front -Y, up +Z."""
import json
import math
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402

import blockkit as K  # noqa: E402
import studlib as S  # noqa: E402
from film_clouds import air  # noqa: E402
from relight import mark  # noqa: E402

VOX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets", "models", "Vox")
WHITE = ((178, 190, 236), (222, 230, 250), (214, 224, 250), (255, 254, 250))    # foot low, foot high, head low, head high
STORM = ((48, 46, 88), (84, 84, 138), (96, 96, 150), (168, 170, 212))
SEAM = ((60, 200, 250), (120, 236, 255))
CREAM = ((228, 178, 124), (250, 216, 168), (250, 220, 176), (255, 246, 220))
LEAF, LEAF_D, GOLD = ((96, 148, 52), (180, 222, 84)), ((62, 112, 48), (120, 172, 62)), ((206, 130, 34), (255, 216, 86))


def wreath(z, r):
    """two branches of laurel, open at the top, round the height z: leaves outside and inside, a gold knot with its ribbon at the foot"""
    out = []
    for side in (-1, 1):
        for i, a in enumerate(math.radians(-68 + 37 * i) for i in range(4)):
            for k, (o, t, ln, wide) in enumerate(((.5, .87, 4.4, 2.8), (-.5, .87, 3.8, 2.3))):    # out, in; how far along the branch
                x, y = side * (o * math.cos(a) - t * math.sin(a)), o * math.sin(a) + t * math.cos(a)
                out.append((side * r * math.cos(a) + x * ln * .32, (.12, -.12)[k], z + r * math.sin(a) + y * ln * .32, wide, 1.5 - .2 * k, ln,
                            (0, math.degrees(math.atan2(x, y)), 0), (LEAF, LEAF_D)[(i + k) % 2], (.42, .7)))
    return (*out, (0, 0, z - r, 2.6, 2.2, 2.2, 0, GOLD), (-1.7, -.5, z - r - 1.5, 1.2, 1, 2.6, (0, 34, 0), GOLD), (1.8, -.4, z - r - 1.6, 1.2, 1, 2.8, (0, -36, 0), GOLD))


# name { width, depth, height; triangles at most (a fifth over the old ones); tones; blocks { middle x y z, size x y z, turn, own tone, taper }, the cloud's own height }
SHAPES = {
    "FlatCumulus": ((21.6, 10.8, 8.4), 559, WHITE, (
        (0, 0, .9, 17, 7, 1.8, 3), (1.4, .2, 3.6, 7, 6.8, 6, -6), (-4.6, .5, 2.9, 5.6, 5.8, 5.2, 9), (6.6, .2, 2.5, 5, 5.6, 4.6, 7),
        (-8.8, -.2, 1.5, 4, 4.4, 3, -8), (.6, .4, 6.9, 3.9, 3.8, 3, 12), (-1.8, -3.5, 1.8, 4.6, 3.6, 3.6, 5), (4, -3.4, 1.5, 3.8, 3.4, 3, -9), (1.6, 3.6, 1.8, 6, 3.4, 3.6, -4))),
    "LayeredDeck": ((35.2, 16.0, 8.0), 432, WHITE, (
        (-12.6, -.6, 1.7, 9.4, 9.6, 3.4, 7), (-5, 1, 2.1, 10.8, 13, 4.2, -5), (3.8, -.6, 2.5, 11.6, 13.8, 5, 4), (12.8, .6, 1.8, 9.8, 10.8, 3.6, -8),
        (-7, .8, 4.6, 6.6, 7, 3.8, 9), (3.4, .6, 6, 7.6, 7.8, 4, -7), (10.9, .2, 4, 5, 5.8, 3.2, 10), (-1, -6.2, 1.5, 6.4, 4.4, 3, -6))),
    "WispyRibbon": ((33.0, 7.7, 4.4), 300, WHITE, (
        (-12.4, .9, .9, 8.4, 3.4, 1.8, 7), (-6, .2, 1.4, 7.6, 5, 2.8, -6), (1.2, -.3, 2, 8.8, 6.4, 4.4, 5), (8.2, .4, 1.4, 7.6, 4.6, 2.8, -7), (13.6, 1, .8, 6.4, 3, 1.6, 6))),
    "StormAnvil": ((25.6, 16.0, 17.6), 751, STORM, (
        (0, .4, 7.4, 8.8, 8, 9, 4), (-5.4, -.8, 3, 8, 8, 6, -8), (4.8, -1.4, 3.3, 8.6, 8.4, 6.6, 7), (.2, 3.6, 2.8, 8, 7, 5.6, 3),
        (-8.4, .4, 13, 9, 10, 4.2, 6), (0, -.4, 13.4, 11.4, 14.6, 5.4, -4), (8.4, .6, 12.8, 9, 10.6, 4, -7), (-4.6, .8, 15.4, 6.4, 7.4, 3.6, 9), (3.8, -.2, 16, 7.6, 7.8, 4, -6),
        (-5.4, -3.4, 10.7, 3.2, 3.2, 1.8, 6, SEAM), (4.6, -4, 10.6, 3.6, 2.8, 1.8, -5, SEAM), (6.6, 2.8, 10.7, 3, 3.6, 1.8, 9, SEAM))),
    "LaurelCloud": ((26.0, 12.0, 21.5), 2049, CREAM, (
        (0, 0, 1.1, 20, 8.4, 2.2, 3), (.4, .3, 4.6, 8.6, 8.4, 7.4, -6), (-6.4, .4, 3.5, 7, 7.2, 6, 9), (7, .1, 3.2, 6.4, 7, 5.4, 7), (-10.6, -.2, 1.9, 4.6, 5.2, 3.6, -8),
        (10.8, .3, 1.8, 4.4, 4.8, 3.4, 10), (-2.6, -4.1, 2.3, 5.6, 4.2, 4.4, 5), (4.4, -4, 2, 4.8, 4, 3.8, -9), (2, 4.2, 2.3, 7.2, 4.2, 4.4, -4), *wreath(14.2, 5)), 8.4),
}


def build(name):
    size, most, pal, blocks, *high = SHAPES[name]
    h, r = K.Heap(air(pal, *high or size[2:], 0, 1.35), bevel=.17), np.random.default_rng(4)

    def put(x, y, z, sx, sy, sz, turn, tone=None, taper=(1, 1)):
        h.add((x, y, z), (sx, sy, sz), turn if isinstance(turn, tuple) else (*r.uniform(-4, 4, 2), turn), tone, taper=taper)
    for b in blocks:
        put(*b)
    v, f, col, nor = h.mesh()
    lo, hi = v.min(0), v.max(0)
    v = (v - (lo + hi) / 2) * (np.array(size) / (hi - lo))                       # the builders fit it by its box, and it turns about the middle
    assert len(f) <= most, (name, len(f), most)
    return K.lit([(v, f, col, nor)], most=max(size) / 7, reach=max(size), gain=1.5)[0]    # the game shades the open sides once more: bright here, or they turn blue there


def write(name, mesh):
    K.OUT = tempfile.mkdtemp()
    K.export(name, [{"name": name, "mesh": mesh}])
    shutil.copy(os.path.join(K.OUT, name + ".glb"), os.path.join(VOX, "corridor", name + ".glb"))
    mark(os.path.join(VOX, "corridor", name + ".glb"))
    shutil.rmtree(K.OUT)
    x, y, z = SHAPES[name][0]
    for path in (os.path.join(VOX, "build_info.json"), os.path.join(VOX, "corridor", "sky_props.json")):
        rows = json.load(open(path, encoding="utf-8"))
        rows.setdefault(name, {}).update(tris=len(mesh[1]), size=[x, z, y])
        json.dump(rows, open(path, "w", encoding="utf-8"), indent=1)


def render(names, path):
    """each cloud from the front, from the side a little above, and from below"""
    S.lights()
    objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    for i, o in enumerate(objs):
        for j, (turn, tip) in enumerate(((0, 0), (70, -25), (20, 50))):
            c = o.copy()
            c.location, c.rotation_euler = (j * 38, 0, -i * 24), (np.radians(tip), 0, np.radians(turn))
            bpy.context.scene.collection.objects.link(c)
        bpy.data.objects.remove(o)
    K.ortho((38, 0, -12 * (len(objs) - 1)), 116, 1740, 360 * len(objs))
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    png = args[args.index("render") + 1] if "render" in args else None
    names = [a for a in args if a in SHAPES] or list(SHAPES)
    S.new_scene()
    for n in names:
        write(n, build(n))
    if png:
        render(names, os.path.abspath(png))
