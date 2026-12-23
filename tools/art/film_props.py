"""film_props (owner, 2026-12-22: "Remake the asteroid falling animation ... of higher quality, Also increase the quality of the cutscene
backgrounds"): what the crash film burns, throws and stands on, in the clouds' style: soft-edged blocks fused into closed skins (blockkit).
    blender -b --factory-startup -t 4 -P tools/art/film_props.py -- [name ...]        no name = all, and the export
writes assets/models/Cutscene/FilmProps.glb + .json; `python tools/cutscene_swap.py FilmProps` installs it.
    Fire1, Fire2   a burning body's flame, gold; Hexf1, Hexf2 the same in the storm's violet. It streams from 0 up +Y (Roblox), 16 studs
                   long, off a body 3 studs wide whose front stays bare: its foot closes round the body from 1.7 below 0. For Neon; two of
                   each, to flicker between; FireS1, FireS2 lighter ones
    Blast1..3      the crash's ball of fire, 16 studs wide and 14 high on y 0: one shape in three colours, white hot, burning, burnt out.
                   For Neon
    Rock, Magma    a burning lump, 8 studs, and the glow in its cracks
    Clod1, Clod2   ground thrown up: its top white (Part.Color = the ground's), its underside dark
    Hill1, Hill2   low hills for the middle distance, 170 and 120 studs wide, standing on y 0
    Tuft1, Tuft2   grass, 5 studs wide, on y 0
    Lump1, Lump2   a crumb of smoke or dust, 2 studs
    Arch, ArchBroken   gates of the old sky temple across the cloud canyon, their origin on its sea
Blender studs: front -Y, up +Z."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

from blockkit import Heap, export, join  # noqa: E402
from storm_blocks import mix  # noqa: E402


# a flame's colours from its hot foot to its cold tips, as they should look; glow() turns them into what Neon needs for that
GOLD = ((255, 244, 190), (255, 214, 84), (255, 158, 36), (240, 88, 30), (178, 34, 44), (96, 22, 56))
VIOLET = ((250, 222, 255), (232, 160, 255), (186, 96, 255), (126, 56, 236), (78, 32, 178), (44, 20, 112))


def glow(c):
    """what to give Neon for a colour to show: Studio pushes it up a steep curve, each channel by itself (swatches measured in the edit
    view, 2026-12-22); over 150 it only blooms"""
    return tuple(float(v) for v in np.interp(c, (0, 10, 15, 43, 99, 165, 215, 249, 255), (0, 21, 42, 63, 84, 105, 126, 147, 162)))


def ramp(pal, u):
    x = min(max(u, 0), .999) * (len(pal) - 1)
    return mix(pal[int(x)], pal[int(x) + 1], x - int(x))


def fire(seed, pal, small=False):
    """one burning body's flame: it streams from 0 up +Z (Roblox +Y), 16 studs long, off a body 3 studs wide whose front stays bare. A
    hot heart, round it four rings of tongues, each ring farther back, colder and closer to the axis than the last; crumbs at the end.
    Every side of every block has a shade of its own, so the blocks read though the whole thing glows"""
    r = np.random.default_rng(seed)
    h = Heap(((255,) * 3, (255,) * 3), bevel=0)
    h.add((0, 0, 3.4), (3.7, 3.7, 6.4), (0, 0, 20), taper=(.7, .7))
    h.add((0, 0, 7.6), (2.7, 2.7, 5), (0, 0, 52), taper=(.5, .5))
    for j in range(4 if small else 6):       # the foot closes round the body
        a = math.tau * (j + .5) / (4 if small else 6)
        e = Vector((-.62 * math.cos(a), -.62 * math.sin(a), -1)).to_track_quat("Z", "Y").to_euler()
        h.add((1.12 * math.cos(a), 1.12 * math.sin(a), -.5), (1.75, 1.6, 2.5), tuple(math.degrees(q) for q in e), taper=(.5, .5))
    rings = ((5, .1, 2.0, 7, 2.3), (4, 4.6, 1.8, 9, 2.2)) if small else ((7, .1, 2.05, 5.6, 1.9), (7, 2.7, 2.5, 6.6, 2.1), (6, 5.9, 2.0, 6.8, 1.9), (4, 9.3, 1.15, 6.2, 1.5))
    for ring, (n, z, rad, long, wide) in enumerate(rings):
        for j in range(n):
            a = 2 * math.pi * (j + .5 * (ring % 2) + r.uniform(-.14, .14)) / n
            wild = (j + ring) % 3 == 0       # one in three licks out into the wind
            L = long * r.uniform(.72, 1.1) * (1.2 if wild else 1)
            turn = r.uniform(.12, .3)

            def at(t):                       # out off the body, then in to the axis, winding round it a little
                q = rad * (.82 + (.85 * t - .3 * t * t if wild else .7 * t - .95 * t * t))
                return np.array([q * math.cos(a + turn * t), q * math.sin(a + turn * t), z + L * t])
            for t, w, k in ((.2, 1, .5), (.62, .68, .5), (.95, .36, .42)):
                d = at(t + .1) - at(t - .1)
                q = w * wide * r.uniform(.9, 1.12)
                e = Vector(d).to_track_quat("Z", "Y").to_euler()
                h.add(tuple(at(t)), (q, q * .9, k * L), tuple(math.degrees(v) for v in e), taper=(.66, .66) if t < .9 else (.24, .24))
    for j in range(2 if small else 5):
        a, q = 2.4 * j + seed, r.uniform(.45, .85)
        h.add((1.1 * math.cos(a), 1.1 * math.sin(a), r.uniform(13.4, 17.2)), (q, q, 1.7 * q), tuple(r.uniform(-20, 20, 3)), taper=(.6, .6))
    v, f, _, n = h.mesh(False)
    # hot near the foot and near the axis, cold at the tips; a side turned back is a shade lighter
    return burnt(v, f, pal, lambda c, m: (c[2] + .6) / 16.5 + .05 * (math.hypot(c[0], c[1]) - 1.8) + .07 * math.sin(3 * math.atan2(m[1], m[0]) + 1.1) - .1 * m[2])


def burnt(v, f, pal, cold):
    """the skin painted for Neon, every side by itself; cold(corner, the side's normal) = how far down the palette"""
    V, F, C, N = [], [], [], []
    for q in f:
        p = np.array([v[i] for i in q], float)
        m = np.cross(p[1] - p[0], p[2] - p[0])
        m /= max(np.linalg.norm(m), 1e-9)
        for c in p:
            F.append(len(V))
            V.append(tuple(c))
            N.append(tuple(m))
            C.append(glow(ramp(pal, cold(c, m))))
    return V, [tuple(F[i:i + 3]) for i in range(0, len(F), 3)], np.array(C), np.array(N)


BLAST = (((255, 252, 224), (255, 236, 140), (255, 196, 60), (255, 140, 34), (244, 92, 30)),
         ((255, 236, 140), (255, 178, 50), (246, 104, 30), (196, 50, 38), (124, 30, 54)),
         ((255, 170, 60), (222, 74, 36), (132, 40, 58), (84, 44, 82), (70, 52, 94)))


def blast(stage):
    """a ball of fire on the ground: a hot heart, three rings of blocks round it, smaller ones crowded on their upper sides. The seams between
    the blocks glow, their outer sides cool first"""
    r = np.random.default_rng(31)
    h = Heap(((255,) * 3, (255,) * 3), bevel=.17)
    h.add((0, 0, 4.6), (8.4, 8.4, 8.6), (0, 0, 20))
    for ring, (n, z, rad, s) in enumerate(((8, 2.0, 5.7, 4.5), (7, 6.0, 5.3, 4.8), (5, 9.7, 3.3, 4.7), (1, 12.2, 0, 4.4))):
        for j in range(n):
            a = math.tau * (j + .5 * (ring % 2) + r.uniform(-.12, .12)) / n
            q = s * r.uniform(.84, 1.14)
            c = np.array([rad * math.cos(a), rad * math.sin(a), z + r.uniform(-.4, .4)])
            h.add(tuple(c), (q, q * r.uniform(.86, 1.08), q * r.uniform(.84, 1.02)), tuple(r.uniform(-24, 24, 3)))
            if ring < 3 and j % 2 == ring % 2:
                o = np.array([math.cos(a + .5), math.sin(a + .5), .9])
                h.add(tuple(c + o * q * .44), (q * .5, q * .46, q * .48), tuple(r.uniform(-30, 30, 3)))
    v, f, _, n = h.mesh()
    return burnt(v, f, BLAST[stage], lambda c, m: (math.sqrt((c[0] ** 2 + c[1] ** 2) / 60 + ((c[2] - 5.6) / 8.4) ** 2) - .66) / .42 + .1 * c[2] / 14 - .1 * m[2]
                 + .06 * math.sin(3 * math.atan2(m[1], m[0])))


def flat(h, one=True):
    v, f, c, n = h.mesh(one)
    return v, f, np.full((len(v), 3), 255.0), n


CHAR = ((30, 20, 46), (92, 70, 118))


def rock():
    r = np.random.default_rng(4)
    h, g = Heap(CHAR, bevel=.16), Heap(((255,) * 3, (255,) * 3), bevel=.12)
    g.add((0, 0, 0), (5.6, 5.4, 5.2), (12, 8, 20))
    h.add((0, 0, 0), (4.6, 4.6, 4.4), (0, 0, 0))
    for i in range(15):                                             # even over the ball, each turned its own way
        y = 1 - 2 * (i + .5) / 15
        a, q = i * 2.39996, math.sqrt(1 - y * y)
        s = r.uniform(2.75, 3.4)
        h.add((2.65 * q * math.cos(a), 2.65 * q * math.sin(a), 2.6 * y), (s, s * r.uniform(.8, 1.1), s * r.uniform(.75, 1)),
              tuple(r.uniform(-35, 35, 3)))
    return h.mesh(), flat(g)


def clod(seed, L, D):
    r = np.random.default_rng(seed)
    top = ((206, 206, 206), (255, 255, 255))
    dirt = ((66, 62, 74), (138, 130, 132))
    h = Heap(dirt, bevel=.14)
    h.add((0, 0, .9), (L, D, 1.3), (0, 0, 0), tone=top, bevel=.22)
    h.add((.24 * L, -.2 * D, 1.35), (.42 * L, .5 * D, 1.1), (0, 0, 9), tone=top, bevel=.2)
    for i in range(5):
        a = i * 2.4
        h.add((.27 * L * math.cos(a), .27 * D * math.sin(a), -.5 - r.uniform(0, .9)), (r.uniform(.34, .5) * L, r.uniform(.36, .55) * D, r.uniform(1.8, 2.8)),
              tuple(r.uniform(-18, 18, 3)))
    return h.mesh()


def hill(seed, W, D, H):
    """three rows of broad blocks, the low ones in front, the high ones behind the middle"""
    r = np.random.default_rng(seed)

    def tone(c, z0, z1):
        k = min(max(z1 / H, 0), 1)
        return mix((128, 128, 138), (184, 184, 190), k), mix((204, 204, 208), (255, 255, 255), k)
    h = Heap(tone, bevel=.2)
    for y, tall, n, wide in ((.24, 1, 3, .62), (0, .66, 5, .86), (-.26, .34, 6, 1)):
        for i in range(n):
            u = -1 + 2 * (i + .5) / n
            t = H * tall * (1 - .42 * u * u) * r.uniform(.84, 1.12)
            s = W * wide / n * r.uniform(1.1, 1.32)
            h.add((u * W * wide / 2 + r.uniform(-.1, .1) * s, y * D + r.uniform(-.04, .04) * D, t / 2 - 3), (s, D * r.uniform(.42, .54), t + 6), (0, 0, r.uniform(-11, 11)))
    return h.mesh()


def tuft(seed, n):
    """n clumps, each a few blades from one root"""
    r = np.random.default_rng(seed)
    out = []
    for i in range(n):
        a, q = i * 2.4 + seed, 1.9 * math.sqrt((i + .2) / n)
        x, y = q * math.cos(a), q * math.sin(a)
        for j in range(4):
            b = j * 1.57 + r.uniform(-.4, .4)
            h = Heap(((150, 150, 150), (255, 255, 255)), bevel=0)
            t = r.uniform(.9, 1.5) * (1.45 if j == 0 else 1)
            lean = 4 if j == 0 else r.uniform(20, 32)
            h.add((x + .5 * (.1 if j == 0 else 1) * math.cos(b) * .8, y + .5 * (.1 if j == 0 else 1) * math.sin(b) * .8, t / 2 - .12), (.42, .42, t),
                  (-lean * math.sin(b), lean * math.cos(b), 30 * j), taper=(.25, .25))
            out.append(h.mesh())
    return join(*out)


def lump(seed):
    """a crumb of smoke or dust, 2 studs: three blocks, light enough for sixty at once"""
    r = np.random.default_rng(seed)
    h = Heap(((150, 140, 176), (255, 252, 255)), bevel=.16)
    for c, s in (((0, 0, 0), 1.5), ((-.62, .2, -.16), 1.05), ((.6, -.24, .2), 1.15)):
        h.add(c, tuple(s * r.uniform(.86, 1.14, 3)), tuple(r.uniform(-24, 24, 3)))
    return h.mesh()


MARBLE, TRIM = ((170, 160, 190), (255, 251, 244)), ((206, 136, 34), (255, 220, 104))


def arch(broken):
    """a gate of the old sky temple across the canyon: its opening 104 wide, its crown 128 over the flyer's sea; broken = the crown is gone"""
    r = np.random.default_rng(12 + broken)
    h = Heap(MARBLE, bevel=.09)
    out = []
    for sx in (-1, 1):
        for i, (z, w, t) in enumerate(((-44, 40, 44), (-4, 34, 40), (34, 32, 40))):
            h.add((sx * 70 + r.uniform(-1, 1), r.uniform(-1, 1), z), (w, w * .98, t), (0, 0, r.uniform(-3, 3)))
        h.add((sx * 69, 0, 57), (41, 40, 9), (0, 0, 0), tone=TRIM)
        h.add((sx * 69, 0, 67), (36, 36, 14), (0, 0, r.uniform(-2, 2)))
    n = 11
    for i in range(n):
        a = math.pi * (i + .5) / n
        if broken and 3 < i < 9:
            continue
        x, z = 68 * math.cos(a), 72 + 54 * math.sin(a)
        key = i == n // 2
        h.add((x, r.uniform(-.8, .8), z), (28 if not key else 33, 32 if not key else 38, 25 if not key else 24), (0, 90 - math.degrees(math.atan2(54 * math.sin(a) * 1.26, 68 * math.cos(a))), 0),
              tone=TRIM if key else None, taper=(1, 1))
    out.append(h.mesh(one=False))
    return out[0]


def make(name):
    if name[:4] in ("Fire", "Hexf"):
        return fire(int(name[-1]) * 7, GOLD if name[:4] == "Fire" else VIOLET, name[4] == "S")
    if name[:5] == "Blast":
        return blast(int(name[5]) - 1)
    return {"Clod1": lambda: clod(2, 5.4, 4.2), "Clod2": lambda: clod(5, 4.0, 3.6), "Hill1": lambda: hill(3, 170, 62, 40), "Hill2": lambda: hill(7, 120, 56, 46),
            "Lump1": lambda: lump(3), "Lump2": lambda: lump(8), "Arch": lambda: arch(0), "ArchBroken": lambda: arch(1),
            "Tuft1": lambda: tuft(1, 5), "Tuft2": lambda: tuft(6, 4)}[name]()


NAMES = ["Fire1", "Fire2", "FireS1", "FireS2", "Hexf1", "Hexf2", "Blast1", "Blast2", "Blast3", "Clod1", "Clod2", "Hill1", "Hill2", "Tuft1", "Tuft2", "Lump1", "Lump2", "Arch", "ArchBroken"]


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    bpy.ops.wm.read_factory_settings(use_empty=True)
    meshes = {n: make(n) for n in args or NAMES if n in NAMES}
    if not args:
        meshes["Rock"], meshes["Magma"] = rock()
        export("FilmProps", [{"name": n, "mesh": m} for n, m in meshes.items()])


if __name__ == "__main__":
    main()
