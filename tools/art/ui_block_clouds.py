"""ui_block_clouds (owner, 2026-12-22: "I just dont really like the looks of the clouds in the reveal / captured too, can we remake those"):
the painted clouds of the wipes, covers and windows, taken from the films' own block clouds (film_clouds.cumulus), so a wipe and the
sky behind it are one weather. White, so that ImageColor3 can turn them into a storm. They replaced the round ones of 2026-12-07.
    blender -b --factory-startup -t 4 -P tools/art/ui_block_clouds.py -- [folder]      default: assets/ui
    ui_cloud_a.png, ui_cloud_b.png   single clouds, 512 x 256
    ui_cloud_bank.png                a sea of cloud, 1024 x 256, solid at its foot; wraps left to right so it tiles
then python tools/ui_upload.py ui_cloud_a ui_cloud_b ui_cloud_bank
    ... -- storm [folder]            default: assets/textures/vfx
    sky_storm_a.png, sky_storm_b.png the thunderheads that close the sky over the Zeus Storm (Flight/EventArrival BANK, TOWER, ROLL, SHELF),
                                     lit from their right by the strike; then python tools/vfx_upload.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

from blockkit import ortho  # noqa: E402
import film_clouds as C  # noqa: E402
import studlib as S  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
STORM = "storm" in ARGS
OUT = next((a for a in ARGS if a != "storm"), os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets", *(("textures", "vfx") if STORM else ("ui",))))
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


if STORM:
    thunderheads()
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
