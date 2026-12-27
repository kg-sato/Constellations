"""hub_workshop: WorkshopGround, the lawn that breaks when a training gate grows (Cine/WorkshopFilm; owner, 2026-12-27: "Models for these look wierd,
especially the ground, worm and cracks ... not as well made as the map"). The hub's own lawn and slopes in pieces: a slab of grass with its studs, whose edge
hangs down in tabs, on steps of rounded earth with pale stones in them, closed from every side, in soft light (softkit).
    blender -b --factory-startup -t 3 -P tools/art/hub_workshop.py -- [views] [fast]
writes assets/models/HubSoft/WorkshopGround.glb, .json, .png; `python tools/soft_swap.py Props WorkshopGround` installs it. Its parts, each on its own origin,
in studs, up = +Y:
ClodA, B, C = what is thrown up, about 2 across, origin = its middle. StoneA, B = loose stones. PlateA, B, C = a piece of the lawn about 4.4 wide (x) and 3 deep (z) that
stands up round the hole, origin = the middle of its top, its broken edge at -Z. Bed = the bare earth round the gate's foot, on the lawn. Pit = the hole
from inside, origin = the middle of its floor, its rim PIT studs up."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402

import softkit as K  # noqa: E402
from softkit import Model, lathe, plate, rbox  # noqa: E402

OUT = os.path.join(K.ROOT, "assets", "models", "HubSoft")
QA = os.path.join(K.ROOT, "qa", "portal1227")
NAME = "WorkshopGround"
PIT = 3.4
GRASS = ((92, 176, 44), (150, 224, 70))                             # the lawn's green, as the game's sun shows it
EARTH = [((166, 112, 74), (200, 146, 98)), ((134, 88, 66), (168, 116, 82)), ((104, 68, 66), (138, 92, 78))]     # from under the grass down
AWAY = {p: (40.0 * (i % 4), 0.0, 40.0 * (i // 4)) for i, p in enumerate(("ClodA", "ClodB", "ClodC", "StoneA", "StoneB", "PlateA", "PlateB", "PlateC", "Bed", "Pit"))}


def tabs(m, part, r, at, half, top, n, side, size=.42):
    """grass that hangs down over the edge of a slab: blocks of uneven length side by side; side = (dx, dz) out of the slab"""
    w = 2 * half / n
    for i in range(n):
        drop, x = size * r.uniform(.55, 1.6), -half + w * (i + .5)
        c = (at[0] + (x if side[1] else side[0] * .02), top - drop / 2 + .02, at[2] + (x if side[0] else side[1] * .02))
        m.add(rbox((w * 1.04 if side[1] else .3, drop, .3 if side[1] else w * 1.04), .1, 1), "grass", c, (0, r.uniform(-4, 4), 0), part=part, tone=((78, 158, 38), (132, 210, 62)))


def lawn(m, part, r, w, d, thick, top, at, studs=(), cut=None):
    """a slab of the lawn, its edges hanging; cut = the side where it broke: no grass hangs there"""
    m.add(rbox((w, thick, d), .3 * thick, 2), "grass", (at[0], top - thick / 2, at[2]), part=part, tone=GRASS)
    for x, z in studs:
        m.add(lathe([(0, -.1), (.34, -.1), (.34, .07), (.27, .13), (0, .13)], 16, 40), "grass", (at[0] + x, top, at[2] + z), part=part, tone=((112, 196, 50), (164, 236, 84)))
    for s in (1, -1):
        tabs(m, part, r, (at[0] + s * w / 2, 0, at[2]), .43 * d, top - .3 * thick, max(2, round(d / .62)), (s, 0))
        if s != cut:
            tabs(m, part, r, (at[0], 0, at[2] + s * d / 2), .45 * w, top - .3 * thick, max(2, round(w / .62)), (0, s))


def soil(m, part, r, at, rows):
    """steps of earth: rows = [(half width, half depth, top, foot, across, deep, tone)], rounded blocks of uneven size beside one another"""
    for hw, hd, top, foot, nx, nz, tone in rows:
        for i in range(nx):
            for j in range(nz):
                e = r.uniform(.94, 1.16, 3)
                x, z = -hw + 2 * hw * (i + .5) / nx, -hd + 2 * hd * (j + .5) / nz
                size = (2 * hw / nx * 1.12 * e[0], (top - foot) * e[1], 2 * hd / nz * 1.12 * e[2])
                m.add(rbox(size, .22 * min(size), 1), "bark", (at[0] + x, (top + foot) / 2 + r.uniform(-.07, .07), at[2] + z), tuple(r.uniform(-5, 5, 3)), part=part, tone=EARTH[tone])


def stone(m, part, r, at, e):
    size = np.array((e, .74 * e, .84 * e)) * r.uniform(.86, 1.14, 3)
    m.add(rbox(size, .26 * float(size.min()), 1), "rock", at, tuple(r.uniform(-24, 24, 3)), part=part, tone=((176, 172, 192), (232, 228, 226)))


def blades(m, part, r, at, h=.55):
    for a in (-24, 2, 26):
        m.add(plate([(-.09, -.12), (.09, -.12), (.07, .5 * h), (0, h * r.uniform(.8, 1.25))], .09, .03, 1).at(rot=(0, 0, a)), "leaf", at, (0, r.uniform(-60, 60), 0), part=part, tone=((78, 160, 40), (160, 226, 74)))


def ground():
    m = Model(NAME, loose=True)
    for k, (part, w, d, studs) in enumerate((("ClodA", 2.0, 1.7, ((-.42, .1), (.45, -.2))), ("ClodB", 1.6, 1.9, ((.1, .3),)), ("ClodC", 1.35, 1.25, ((0, 0),)))):
        r, at = np.random.default_rng(5 + k), AWAY[part]
        lawn(m, part, r, w, d, .42, .8, at, studs)
        soil(m, part, r, at, ((.44 * w, .44 * d, .5, -.2, 2, 2, 0), (.31 * w, .32 * d, -.1, -.68, 2, 1, 1), (.16 * w, .17 * d, -.55, -1.05, 1, 1, 2)))
        stone(m, part, r, (at[0] + .42 * w, .1, at[2] - .2 * d), .46)
        stone(m, part, r, (at[0] - .25 * w, -.4, at[2] + .28 * d), .36)
        blades(m, part, r, (at[0] - .3 * w, .8, at[2] - .24 * d))
    for k, part in enumerate(("StoneA", "StoneB")):
        r, at = np.random.default_rng(30 + k), AWAY[part]
        stone(m, part, r, at, 1.0)
        stone(m, part, r, (at[0] + .36, -.16, at[2] + .2), .6)
    for k, (part, w, d) in enumerate((("PlateA", 4.4, 3.0), ("PlateB", 3.7, 3.3), ("PlateC", 4.0, 2.5))):
        r, at = np.random.default_rng(50 + k), AWAY[part]
        half = w / 2                                                # two slabs a little apart in height: no straight edge where it broke
        for s, q in ((-1, .56), (1, .44)):
            x = -half + w * q / 2 if s < 0 else half - w * q / 2
            lift, back = (0, .3) if s < 0 else (-.13, -.1)
            lawn(m, part, r, w * q + .12, d - .3 + back, .56, lift, (at[0] + x, 0, at[2] + .15 - back / 2), ((-.2, .4), (.25, -.5)) if s < 0 else ((0, .1),), cut=-1)
        soil(m, part, r, at, ((.46 * w, .42 * d, -.36, -1.15, 4, 2, 0), (.38 * w, .33 * d, -.95, -1.8, 3, 2, 1), (.24 * w, .22 * d, -1.6, -2.4, 2, 1, 2)))
        for x, y, z, e in ((-.33, -.75, -.47, .62), (.22, -.6, -.46, .46), (.02, -1.3, -.38, .5), (.44, -.9, .1, .5)):
            stone(m, part, r, (at[0] + x * w, y, at[2] + z * d), e)
        blades(m, part, r, (at[0] - .38 * w, 0, at[2] - .3 * d), .8)
        blades(m, part, r, (at[0] + .36 * w, -.12, at[2] + .2 * d), .7)
    r, at = np.random.default_rng(80), AWAY["Bed"]                  # round the gate's foot, 12 x 6, and under it: uneven rings of flat lumps, the outer one lower and lighter
    for ring, (ax, az, n, top, e, tone) in enumerate(((7.9, 5.1, 26, .17, 2.0, 0), (6.7, 4.1, 24, .4, 1.9, 1), (5.5, 2.9, 20, .3, 1.9, 2), (3.9, 1.5, 13, .24, 2.0, 2), (1.7, .3, 5, .2, 2.0, 2))):
        for i in range(n):
            t = math.tau * (i + .5 * (ring % 2)) / n
            q = r.uniform(.93, 1.07)
            size = (e * r.uniform(.9, 1.2), .5 + top + r.uniform(-.05, .1), e * r.uniform(.8, 1.1))
            m.add(rbox(size, .16, 1), "bark", (at[0] + ax * q * math.sin(t), top - size[1] / 2 + r.uniform(0, .08), at[2] - .5 + az * q * math.cos(t)), (r.uniform(-3, 3), math.degrees(t) + r.uniform(-14, 14), r.uniform(-3, 3)), part="Bed", tone=EARTH[tone])
        for i in range(5):
            t = math.tau * (i + r.uniform(0, 1)) / 5
            stone(m, "Bed", r, (at[0] + ax * math.sin(t), top + .06, at[2] - .5 + az * math.cos(t)), r.uniform(.5, .85))
    r, at = np.random.default_rng(90), AWAY["Pit"]                  # seen from its floor: three steps of earth, each farther out, and the lawn's edge that hangs in over them
    for rad, foot, top, n, deep, tone in ((2.55, -.5, 1.05, 9, 1.5, 2), (2.95, .8, 2.0, 10, 1.6, 1), (3.35, 1.8, 2.95, 11, 1.7, 0)):
        for i in range(n):
            t = math.tau * (i + r.uniform(-.12, .12)) / n
            q = rad + deep / 2 + r.uniform(-.14, .14)
            m.add(rbox((math.tau * (rad + .4) / n * 1.2, (top - foot) * r.uniform(1, 1.12), deep), .24, 1), "bark", (at[0] + q * math.sin(t), (top + foot) / 2, at[2] + q * math.cos(t)),
                  (r.uniform(-5, 5), math.degrees(t) + r.uniform(-7, 7), r.uniform(-4, 4)), part="Pit", tone=EARTH[tone])
            if i % 3 == 0:
                stone(m, "Pit", r, (at[0] + (rad + .02) * math.sin(t + .3), top - .35, at[2] + (rad + .02) * math.cos(t + .3)), r.uniform(.4, .62))
    n = 12
    for i in range(n):
        t = math.tau * i / n
        c, a = 3.12 + .95 + r.uniform(-.12, .12), math.degrees(t) + r.uniform(-3, 3)
        m.add(rbox((math.tau * 3.5 / n * 1.16, .55, 1.9), .17, 2), "grass", (at[0] + c * math.sin(t), PIT - .275 + r.uniform(-.05, 0), at[2] + c * math.cos(t)), (0, a, 0), part="Pit", tone=GRASS)
        for j in (-1, 0, 1):
            drop, u = r.uniform(.4, .95), t + j * .155
            m.add(rbox((.54, drop, .3), .1, 1), "grass", (at[0] + (c - .9) * math.sin(u), PIT - .2 - drop / 2, at[2] + (c - .9) * math.cos(u)), (0, math.degrees(u), 0), part="Pit", tone=((78, 158, 38), (132, 210, 62)))
        if i % 2:
            blades(m, "Pit", r, (at[0] + (c - .6) * math.sin(t), PIT - .04, at[2] + (c - .6) * math.cos(t)), .8)
    return m


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    K.scene()
    m = ground()
    m.objects(margin=.003)
    png = os.path.join(OUT, NAME + ".png")
    K.bake(m, png, faint=.9, way=[(.4, -1, .72), (.4, -1, -.62)], soft=34.0, below=.72, full=.74, size=512 if "fast" in args else 1024, samples=40 if "fast" in args else 512)
    rows = K.split(m, NAME)
    for p, o in rows:
        o.data.transform(K.Matrix.Translation(K.B @ -np.array(AWAY[p], float)))
    K.export(os.path.join(OUT, NAME), [(NAME + p, o, {"kind": "paint", "shadow": False}) for p, o in rows], attributes={"Pit": PIT}, apart=True)  # apart: tools/map_check.py looks at each part alone, they all stand on one origin
    print("MADE", {p: len(o.data.polygons) for p, o in rows})
    if "views" in args:
        K.scene()
        bpy.ops.import_scene.gltf(filepath=os.path.join(OUT, NAME + ".glb"))
        put = {"ClodA": (-5, 3, -6), "ClodB": (-2, 3, -6), "ClodC": (.5, 3, -6), "StoneA": (2.5, 3, -6), "StoneB": (4.5, 3, -6), "PlateA": (-10, 1.4, 0), "PlateB": (-10, 1.4, 6), "PlateC": (10, 1.4, 0), "Bed": (0, 0, 3), "Pit": (30, 0, 0)}
        for o in [o for o in bpy.context.selected_objects if o.type == "MESH"]:
            K.shown(o, png)
            o.matrix_world.translation = o.matrix_world.translation + K.Vector(K.B @ np.array(put[o.name.split(".")[0][len(NAME):]], float))
        g = Model("lawn")
        g.add(rbox((200, 1, 200), .1), "grass", (0, -.5, 0), tone=((132, 196, 84), (132, 196, 84)))
        ob = g.objects(uv=False)
        mat = bpy.data.materials.new("lawn")
        mat.use_nodes = True
        a = mat.node_tree.nodes.new("ShaderNodeVertexColor")
        a.layer_name = "Col"
        mat.node_tree.links.new(a.outputs[0], mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
        ob.data.materials.clear()
        ob.data.materials.append(mat)
        K.studio(front=-1, sky=(.55, .74, .98), sun=1.3)
        K.shoot(os.path.join(QA, "ground_0.jpg"), (0, 9, -24), (0, 1.6, 0), 46, (1300, 700))
        K.shoot(os.path.join(QA, "ground_1.jpg"), (30.3, .4, -.7), (30, 6, 1.7), 60, (1300, 731))


if __name__ == "__main__":
    main()
