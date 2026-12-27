"""wing_looks: SkyTreeWings, the pair of wings that opens behind the hub's Sky Tree (Cine/TreeFilm; owner, 2026-12-27: "The 3d model for the wings on the
tree dont look the best"). A broad wing like the game's best pairs (Magma, Astral Glass): an arm and seven long ribs of the tree's bark, between them panes in
three layers with a scalloped edge, violet at the root, then sky blue, then leaf green, which are the tree's own colours; two rows of leaves lie over the arm;
joints and tips are gold. Closed from every side, in soft light (softkit). The painted sheets that stood there before are in git (64740f40).
    blender -b --factory-startup -t 3 -P tools/art/wing_looks.py -- [views] [fast]
writes assets/models/HubSoft/SkyTreeWings.glb, .json, .png; `python tools/soft_swap.py Props SkyTreeWings` installs it. In studs, up +Y, the front looks at -Z;
the origin is the middle between the shoulders. Parts: RArm, LArm, and RRib1 .. 7, LRib1 .. 7 = a rib with the pane that hangs on it down to the next one (the
last has none); the attribute Root of a rib is where it turns, Way the degrees it points up from straight out, RArm's and LArm's Root is the shoulder."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402

import softkit as K  # noqa: E402
from softkit import Model, Solid, ball, blade, lathe, plate, rbox, rounded, tube  # noqa: E402

OUT = os.path.join(K.ROOT, "assets", "models", "HubSoft")
QA = os.path.join(K.ROOT, "qa", "portal1227")
NAME = "SkyTreeWings"
S, ELBOW, W = np.array((1.3, -1.6)), np.array((1.2, 6.4)), np.array((6.8, 9.6))            # shoulder, the pull of the arm's bend, wrist
RIBS = [(1.0, 68, 12.6), (1.0, 47, 14.6), (1.0, 26, 14.8), (.99, 4, 13.8), (.86, -18, 13.2), (.68, -39, 12.0), (.46, -60, 10.2)]     # where on the arm, degrees up from straight out, how long
BARK, PALE = ((112, 70, 50), (182, 124, 82)), ((146, 98, 66), (214, 158, 108))


def ends(seen, near, far):
    """the paint at the root and at the edge of a pane that shows from `seen` of its length on, `near` where it comes out from under the next layer"""
    return tuple(a - (b - a) * seen / (1 - seen) for a, b in zip(near, far)), far


LAYERS = [  # share of the ribs' length, middle in depth, thick, paint, tones from the root out, tones of the light edge
    (1.0, .0, .5, "leaf", ends(.62, (18, 166, 126), (172, 244, 84)), ((186, 250, 150), (236, 255, 196))),
    (.69, -.36, .5, "sky", ends(.5, (40, 96, 236), (84, 222, 246)), ((160, 230, 255), (222, 248, 255))),
    (.40, -.72, .5, "violet", ends(.2, (112, 60, 226), (186, 134, 255)), ((206, 178, 255), (240, 226, 255))),
]


def arm(u):
    return (1 - u) ** 2 * S + 2 * u * (1 - u) * ELBOW + u * u * W


def rib(i, t, more=0.0):
    """a point of rib i, t of its length from its root: it bows upward like a finger"""
    u, a, long = RIBS[i]
    a = math.radians(a)
    d, n = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
    return arm(u) + d * long * t + n * (.34 * long * t * (1 - t) * .5 + more)


def pane(i, share, grow=0.0, inset=0.0):
    """the outline between rib i and the next one, out to `share` of their length; its edge hangs in toward the root between them; inset = how far
    under each rib it ends: another line for every layer, or their sides would lie in one plane"""
    out = [rib(i, t, -inset) for t in np.linspace(.02, share * .97 + grow, 7)]
    a, b = out[-1], rib(i + 1, share * .97 + grow, inset)
    root = (arm(RIBS[i][0]) + arm(RIBS[i + 1][0])) / 2
    pull = (a + b) / 2 + (root - (a + b) / 2) * .30
    out += [(1 - t) ** 2 * a + 2 * t * (1 - t) * pull + t * t * b for t in np.linspace(0, 1, 9)[1:-1]]
    out += [rib(i + 1, t, inset) for t in np.linspace(share * .97 + grow, .02, 7)]
    keep = [out[0]]
    for p in out[1:]:
        if np.linalg.norm(p - keep[-1]) > .12:
            keep.append(p)
    return [tuple(p) for p in keep if np.linalg.norm(p - keep[0]) > .12 or p is keep[0]]


def wings():
    m = Model(NAME, loose=True)

    def both(solid, paint, part, tone=None, up=(0, 1, 0)):
        m.add(solid, paint, part="R" + part, tone=tone, up=up)
        m.add(solid.mirror(), paint, part="L" + part, tone=tone, up=(-up[0], up[1], up[2]))

    for i in range(len(RIBS)):
        part, lay = f"Rib{i + 1}", -.045 * i                              # a hair apart in depth, so that folded panes slide over one another
        a = math.radians(RIBS[i][1])
        if i + 1 < len(RIBS):
            mid = math.radians((RIBS[i][1] + RIBS[i + 1][1]) / 2)
            up = (math.cos(mid), math.sin(mid), 0)
            for n, (share, z, deep, paint, tone, edge) in enumerate(LAYERS):
                both(plate(pane(i, share, .022, .05 + .1 * n), .6 * deep, .1, 1).at((0, 0, z + lay)), paint, part, edge, up)
                both(plate(pane(i, share, 0, .1 * n), deep, .16, 2).at((0, 0, z + lay)), paint, part, tone, up)
            for v in (.27, .5, .73):                                    # the veins of the leaf, over the green
                p = [rib(i, t) * (1 - v) + rib(i + 1, t) * v for t in ((.70, .78, .86) if v == .5 else (.70, .80, .885))]
                both(tube([(*q, lay - .24) for q in p], [.12, .1, .05], 6), "leaf", part, ((196, 250, 150), (226, 255, 180)))
        path = [(*rib(i, t), lay - .42 - .3 * (1 - t)) for t in np.linspace(0, 1, 9)]
        both(tube(path, np.linspace(.66, .3, 9), 8, power=2.6), "bark", part, PALE if i % 2 else BARK, (math.cos(a), math.sin(a), 0))
        for t, r in ((.40, .62), (.69, .52)):                            # a knot of gold where a layer ends
            q, e = rib(i, t), rib(i, t + .02) - rib(i, t - .02)
            both(lathe([(0, -.26), (r * .8, -.26), (r, -.1), (r, .1), (r * .8, .26), (0, .26)], 12, 40).at((*q, lay - .42 - .3 * (1 - t)), (0, 0, math.degrees(math.atan2(e[1], e[0])) - 90)), "gold2", part)
        e = (rib(i, 1) - rib(i, .96)) / np.linalg.norm(rib(i, 1) - rib(i, .96))
        both(tube([(*(rib(i, 1) + e * q), lay - .42) for q in (-.35, .3, .95, 1.6)], [.42, .4, .26, .06], 8), "gold", part)

    line = [(*arm(u), -.75) for u in np.linspace(0, 1, 9)]
    both(tube(line, np.linspace(1.3, .92, 9), 10, power=2.8), "bark", "Arm", BARK)
    r = np.random.default_rng(4)
    for u in np.linspace(.12, .88, 6):                                  # plates of bark
        q, e = arm(u), arm(u + .02) - arm(u - .02)
        both(rbox((1.25, 1.35, .7), .2, 1).at((*q, -1.72 + .3 * u), (r.uniform(-5, 5), 0, math.degrees(math.atan2(e[1], e[0])) - 90 + r.uniform(-7, 7))), "bark", "Arm", PALE)
    for row, (long, wide, z, paint, tones) in enumerate((
            (5.6, 2.3, -1.15, "sky", (((40, 128, 238), (104, 214, 250)), ((28, 176, 150), (136, 238, 150)))),
            (3.6, 1.9, -1.62, "violet", (((120, 72, 232), (182, 146, 255)), ((206, 92, 214), (255, 168, 226)))))):
        n = 8 - row
        for j in range(n):                                              # leaves over the arm, the outer ones first, each a little over the next
            u = .97 - (.86 - .06 * row) * j / (n - 1)
            way = float(np.interp(j / (n - 1), (0, .35, 1), (52, 6, -66)))
            a, q = math.radians(way), arm(u)
            ln = long * float(np.interp(j / (n - 1), (0, .3, 1), (.86, 1, .74)))
            t = q + ln * np.array((math.cos(a), math.sin(a)))
            zz, up = z - .07 * (j % 2) - .027 * j, (math.cos(a), math.sin(a), 0)
            out = blade(*q, *t, wide, .08, tip=.5, n=6)
            both(plate(out, .4, .15, 1).at((0, 0, zz)), paint, "Arm", tones[j % 2], up)
            both(tube([(*(q + (t - q) * v), zz - .2) for v in (.2, .55, .9)], [.12, .1, .05], 6), "cloud", "Arm", ((226, 240, 255), (255, 255, 255)))
    for q, e in ((S, 3.1), (W, 2.7)):                                    # shoulder and wrist: gold with a leaf green stone
        both(ball((e, e, 2.6), 14, 8, 3).at((*q, -.95)), "gold", "Arm")
        both(ball((.56 * e, .56 * e, 1.2), 12, 6).at((*q, -2.15)), "leaf", "Arm", ((40, 190, 110), (170, 250, 130)))
    horn = np.array([W + (0, .6), W + (.1, 2.2), W + (.9, 3.6), W + (2.2, 4.5)])
    both(tube([(*q, -.85) for q in horn], [.85, .68, .42, .08], 8), "gold2", "Arm")
    return m


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    K.scene()
    m = wings()
    for it in m.items:                                                  # nothing inside out
        if K._volume(it["s"]) < 0:
            it["s"] = Solid(it["s"].v, [f[::-1] for f in it["s"].f], it["s"].soft)
    m.objects(margin=.003)
    png = os.path.join(OUT, NAME + ".png")
    K.bake(m, png, faint=.85, way=[(.4, -1, .72), (.3, -1, -.5)], soft=34.0, below=.7, full=.76, size=768 if "fast" in args else 1024, samples=40 if "fast" in args else 512)
    rows = K.split(m, NAME)

    def info(p):
        s = 1 if p[0] == "R" else -1
        u, way, _ = (0, 0, 0) if p[1:] == "Arm" else RIBS[int(p[4:]) - 1]
        return {"RootX": round(s * float(arm(u)[0]), 3), "RootY": round(float(arm(u)[1]), 3), "Way": way}
    K.export(os.path.join(OUT, NAME), [(NAME + p, o, {"kind": "paint", "shadow": False, "attributes": info(p)}) for p, o in rows])
    print("MADE", {p: len(o.data.polygons) for p, o in rows})
    if "views" in args:
        K.scene()
        bpy.ops.import_scene.gltf(filepath=os.path.join(OUT, NAME + ".glb"))
        for o in [o for o in bpy.context.selected_objects if o.type == "MESH"]:
            K.shown(o, png)
        K.studio(front=-1, sky=(.55, .74, .98), sun=1.3)
        K.shoot(os.path.join(QA, "tree_0.jpg"), (0, 7, -46), (0, 7, 0), 42, (1200, 800))
        K.shoot(os.path.join(QA, "tree_1.jpg"), (-14, 5, -24), (8, 8, 0), 46, (1200, 800))


if __name__ == "__main__":
    main()
