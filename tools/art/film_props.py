"""film_props (owner, 2026-12-22: "Remake the asteroid falling animation ... of higher quality, Also increase the quality of the cutscene
backgrounds"): what the crash film burns, throws and stands on, in the clouds' style: soft-edged blocks fused into closed skins (blockkit).
    blender -b --factory-startup -t 4 -P tools/art/film_props.py -- [name ...]        no name = all, and the export
writes assets/models/Cutscene/FilmProps.glb + .json (with names: Try.glb, for a look); `python tools/cutscene_swap.py FilmProps` installs it.
    Boom1..3       a puff of fire, smoke or dust, 2 studs, white: explosions and tails are made of many of them (Pets/BlockFx)
    Bit            one soft block, 1 stud: sparks, crumbs, drops
    Core, Burst    a body of light, 2 studs; the star of a blow, 10 studs, flat to the front. For Neon
    Rock1 + Magma1, Rock2 + Magma2, RockBig + MagmaBig   burning rocks of 8 and 24 studs: dark blocks, and the heart that glows in the
                   cracks between them (for Neon)
    Hail, Shard, Star, Moon, Ruin, Drum, Zig, Cube + CubeGlow   what the storm of each section throws (Pets/FallLooks), 4 to 7 studs
    Cracks         the burst ground round the crater, on y 0; for Neon
    Clod1, Clod2   ground thrown up: its top white (Part.Color = the ground's), its underside dark
    Hill1, Hill2   low hills for the middle distance, 170 and 120 studs wide, standing on y 0
    Tuft1, Tuft2   grass, 5 studs wide, on y 0
    Lump1, Lump2   a crumb of smoke or dust, 2 studs
    Arch, ArchBroken   gates of the old sky temple across the cloud canyon, their origin on its sea
    Wall1..10, Sea1..12, Head1   film_clouds' towers, seas and thunderhead as Pets/FallStage stands them up, without the faces no lens of
                   the crash film ever sees (film_set.json): the same picture with two thirds of the triangles
Blender studs: front -Y, up +Z."""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

import film_clouds  # noqa: E402
from blockkit import Heap, export, join  # noqa: E402
from storm_blocks import mix  # noqa: E402


def glow(c):
    """what to give Neon for a colour to show: Studio pushes it up a steep curve, each channel by itself (swatches measured in the edit
    view, 2026-12-22); over 150 it only blooms"""
    return tuple(float(v) for v in np.interp(c, (0, 10, 15, 43, 99, 165, 215, 249, 255), (0, 21, 42, 63, 84, 105, 126, 147, 162)))


def ramp(pal, u):
    x = min(max(u, 0), .999) * (len(pal) - 1)
    return mix(pal[int(x)], pal[int(x) + 1], x - int(x))


def ball(n, seed=0):
    """n directions spread evenly over a ball"""
    for i in range(n):
        y = 1 - 2 * (i + .5) / n
        a, q = i * 2.39996 + seed, math.sqrt(1 - y * y)
        yield np.array([q * math.cos(a), q * math.sin(a), y])


def fit(mesh, wide):
    """the mesh made `wide` studs in its widest direction, its middle on 0"""
    v, f, c, n = mesh
    v = np.asarray(v, float)
    lo, hi = v.min(0), v.max(0)
    return (v - (lo + hi) / 2) * wide / (hi - lo).max(), f, c, n


PUFF = ((168, 168, 172), (255, 255, 255))       # Part.Color makes it fire, smoke or dust


def boom(seed):
    """a puff of an explosion, 2 studs: a heart and five blocks that swell out of it, each turned its own way"""
    r = np.random.default_rng(seed)
    h = Heap(PUFF, bevel=.2)
    h.add((0, 0, 0), (1.25, 1.2, 1.2), tuple(r.uniform(-30, 30, 3)))
    for d in ball(5, seed):
        s = r.uniform(.78, 1.04)
        h.add(tuple(.55 * d), (s, s * r.uniform(.86, 1.08), s * r.uniform(.82, 1)), tuple(r.uniform(-34, 34, 3)))
    return fit(h.mesh(), 2)


def bit():
    """one soft block, 1 stud: sparks, crumbs, drops, far smoke"""
    h = Heap(PUFF, bevel=.2)
    h.add((0, 0, 0), (1, .94, .9), (10, -8, 14))
    return fit(h.mesh(), 1)


def core():
    """a body of light, 2 studs: three blocks through one another, so it is no ball and no box from any side"""
    h = Heap(((226,) * 3, (255,) * 3), bevel=0)
    for rot in ((0, 0, 0), (45, 0, 45), (0, 45, 45)):
        h.add((0, 0, 0), (1.42, 1.42, 1.42), rot)
    return fit(h.mesh(), 2)


STAR = ((255, 255, 246), (255, 246, 190), (255, 214, 84), (255, 158, 36))


def burst():
    """the star of a blow, 10 studs across, flat to the front (-Y): long and short spikes round a block, white in the middle, orange at the tips"""
    r = np.random.default_rng(5)
    h = Heap(((255,) * 3, (255,) * 3), bevel=0)
    h.add((0, 0, 0), (2.7, 1.1, 2.7), (0, 20, 0))
    h.add((0, 0, 0), (2.7, 1.0, 2.7), (0, 65, 0))
    for i in range(11):
        a = math.tau * (i + r.uniform(-.16, .16)) / 11
        L = (5.0 if i % 2 == 0 else 3.3) * r.uniform(.88, 1.08)
        w = (1.5 if i % 2 == 0 else 1.15) * r.uniform(.9, 1.1)
        h.add((.5 * L * math.sin(a), 0, .5 * L * math.cos(a)), (w, .8, L), (0, math.degrees(a), 0), taper=(.1, .5))
    v, f, _, n = h.mesh()
    v = np.asarray(v)
    col = np.array([glow(ramp(STAR, math.hypot(p[0], p[2]) / 4.9)) for p in v])
    return v, f, col, n


def flat(h, one=True):
    v, f, c, n = h.mesh(one)
    return v, f, np.full((len(v), 3), 255.0), n


CHAR = ((34, 22, 46), (104, 80, 118))
HOT = ((255, 250, 214), (255, 214, 84), (255, 140, 34), (226, 70, 28))


def heart(rad):
    """what glows between the blocks of a burning rock"""
    h = Heap(((255,) * 3, (255,) * 3), bevel=0)
    for rot in ((0, 0, 0), (45, 0, 45), (0, 45, 45)):
        h.add((0, 0, 0), (1.2 * rad,) * 3, rot)                     # its corners end at rad: nothing of it stands out of the shell
    v, f, _, n = h.mesh()
    v = np.asarray(v)
    return v, f, np.array([glow(ramp(HOT, .2 + .62 * (np.linalg.norm(p) / rad - .66) / .34)) for p in v]), n


def rock(seed, n=15, rad=3.2, big=2.35, tone=CHAR):
    """a burning rock, 8 studs: dark blocks that no longer meet, and in the wide cracks between them the glow of its heart"""
    r = np.random.default_rng(seed)
    h = Heap(tone, bevel=.16)
    for d in ball(n, seed):
        s = big * r.uniform(.84, 1.14)
        e = Vector(d).to_track_quat("Z", "Y").to_euler()
        h.add(tuple(rad * .84 * d), (s, s * r.uniform(.86, 1.06), rad * .8), tuple(math.degrees(q) for q in e), taper=(.86, .86))
        if r.random() < .6:                                         # a knob on it
            o = d + r.uniform(-.3, .3, 3)
            h.add(tuple(rad * 1.18 * o / np.linalg.norm(o)), (s * .5, s * .46, s * .42), tuple(r.uniform(-30, 30, 3)))
    return h.mesh(one=False), heart(rad * 1.02)


def bigrock():
    """the huge one that passes the lens, 24 studs: plates over plates, long cracks, torn edges"""
    r = np.random.default_rng(9)
    h = Heap(CHAR, bevel=.13)
    for i, d in enumerate(ball(30, 1)):
        s = 4.5 * r.uniform(.8, 1.2)
        e = Vector(d).to_track_quat("Z", "Y").to_euler()
        R = 9.4 * r.uniform(.93, 1.05)
        h.add(tuple(R * d), (s, s * r.uniform(.8, 1.05), 4.4), tuple(math.degrees(q) for q in e), taper=(.88, .88))
        for j in range(2):
            o = d + r.uniform(-.24, .24, 3)
            o /= np.linalg.norm(o)
            q = s * r.uniform(.24, .44)
            h.add(tuple((R + 2.2) * o), (q, q * r.uniform(.8, 1.1), q), tuple(r.uniform(-28, 28, 3)))
    return h.mesh(one=False), heart(10.2)


# ---- what each section's storm throws (owner, 2026-12-22: "Add some variation for the reveal / fight scene as the player progresses")

def hail():
    """a chunk of ice, 4 studs"""
    r = np.random.default_rng(3)
    h = Heap(((120, 176, 232), (238, 251, 255)), bevel=.13)
    h.add((0, 0, 0), (2.5, 2.3, 2.7), (14, 10, 20), taper=(.8, .8))
    for d in ball(6, 2):
        s = r.uniform(1.1, 1.7)
        e = Vector(d).to_track_quat("Z", "Y").to_euler()
        h.add(tuple(1.05 * d), (s, s, 1.9), tuple(math.degrees(q) for q in e), taper=(.5, .5))
    return fit(h.mesh(), 4)


def shard():
    """a splinter of crystal, 6 studs long: a tall one with a point at both ends, two small ones at its waist"""
    h = Heap(((150, 150, 160), (255, 255, 255)), bevel=.1)
    for x, y, z, w, L, lean in ((0, 0, 0, 1.75, 5.6, 0), (.95, .15, -.5, 1.05, 3.1, 24), (-.85, -.3, .45, 1.0, 2.8, -21)):
        d = Vector((math.sin(math.radians(lean)), 0, math.cos(math.radians(lean))))
        for s, k in ((1, .62), (-1, .44)):                          # up from its waist and down from it
            e = (d * s).to_track_quat("Z", "Y").to_euler()
            h.add(tuple(Vector((x, y, z)) + d * s * (.5 * k * L - .03)), (w, w, k * L), tuple(math.degrees(q) for q in e), taper=(.1, .1), bevel=.05)
    return fit(h.mesh(), 6)


def star():
    """a fallen star, 5 studs: five blunt points round a thick heart"""
    h = Heap(((214, 150, 40), (255, 238, 150)), bevel=.14)
    h.add((0, 0, 0), (2.3, 1.9, 2.3), (0, 36, 0))
    h.add((0, 0, 0), (2.3, 1.8, 2.3), (0, 0, 0))
    for i in range(5):
        a = math.tau * i / 5
        h.add((1.75 * math.sin(a), 0, 1.75 * math.cos(a)), (1.75, 1.4, 2.3), (0, math.degrees(a), 0), taper=(.3, .62))
    return fit(h.mesh(), 5)


def moon():
    """a piece of the moon, 5 studs: grey blocks with square craters in them"""
    r = np.random.default_rng(11)
    h = Heap(((104, 106, 132), (226, 230, 244)), bevel=.15)
    h.add((0, 0, 0), (3.3, 3.2, 3.1), (12, -9, 16))
    for d in ball(8, 4):
        s = r.uniform(1.5, 2.1)
        h.add(tuple(1.35 * d), (s, s, s * .9), tuple(r.uniform(-24, 24, 3)))
    for d in ball(6, 1.2):
        e = Vector(d).to_track_quat("Z", "Y").to_euler()
        h.cut(tuple(2.35 * d), (1.15, 1.15, 1.0), tuple(math.degrees(q) for q in e), tone=((74, 76, 102), (112, 114, 142)), bevel=.14)
    return fit(h.mesh(), 5)


def ruin():
    """a broken piece of the zodiac's wheel, 7 studs: a bow of violet stone with a gold rail and a gold sign"""
    h = Heap(((70, 42, 128), (164, 128, 226)), bevel=.12)
    gold = ((206, 136, 34), (255, 220, 104))
    for i, k in enumerate((1, 1.06, .96, .8)):
        a = math.radians(-50 + 31 * i)
        c = (5.2 * math.sin(a), 0, 5.2 * math.cos(a) - 4.3)
        h.add(c, (3.3, 1.7 * k, 2.4 * k), (4 * (i % 2), math.degrees(a), 2 * i))
        h.add((6.4 * math.sin(a), 0, 6.4 * math.cos(a) - 4.3), (3.75, 2.0, .66), (0, math.degrees(a), 0), tone=gold)
    for y in (-.95, .95):                                           # a sign on both faces
        h.add((.1, y, .95), (1.25, .5, 1.25), (0, 45, 0), tone=gold)
        h.add((-2.2, y, .15), (.8, .5, .8), (0, 20, 0), tone=gold)
    return fit(h.mesh(), 7)


def drum():
    """a drum of a broken marble column, 5 studs: eight sides, a gold band, one end torn off"""
    h = Heap(MARBLE, bevel=.08)
    for rot in (0, 45):
        h.add((0, 0, 0), (2.9, 2.9, 3.4), (0, 0, rot))
        h.add((0, 0, -1.75), (3.5, 3.5, .8), (0, 0, rot))
        h.add((0, 0, .55), (3.15, 3.15, .55), (0, 0, rot), tone=TRIM)
    for x, y, t in ((-.75, .5, 1.5), (.7, -.4, 1.0), (.4, .85, .7), (-.6, -.75, .6)):
        h.add((x, y, 1.6 + t / 2), (1.3, 1.3, t), (3, -4, 12 * x))
    return fit(h.mesh(), 5)


def cube():
    """a cube out of the mothership, 4 studs, and the light in its grooves"""
    h, g = Heap(((26, 24, 48), (86, 82, 130)), bevel=.1), Heap(((255,) * 3, (255,) * 3), bevel=0)
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (-1, 1):
                h.add((1.06 * x, 1.06 * y, 1.06 * z), (1.86, 1.86, 1.86))
    for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
        for s in (1, -1):
            h.add(tuple(1.72 * s * q for q in d), tuple(.62 if q else 1.15 for q in d), tone=((60, 56, 100), (128, 122, 180)))
    g.add((0, 0, 0), (3.5, 3.5, 3.5))
    v, f, c, n = g.mesh()
    return h.mesh(one=False), (v, f, np.full((len(v), 3), 255.0), n)


def zig():
    """a bolt, 7 studs: three blocks in a zigzag like his horns, for Neon"""
    h = Heap(((214,) * 3, (255,) * 3), bevel=.1)
    h.add((-.9, 0, 2.1), (1.25, 1.1, 3.2), (0, 20, 0), taper=(1.2, 1))
    h.add((0, 0, .2), (2.9, 1.1, 1.15), (0, 16, 0))
    h.add((.9, 0, -2.1), (1.35, 1.1, 3.6), (180, 20, 0), taper=(.12, .5))
    return fit(h.mesh(), 7)


def cracks():
    """the burst ground round the crater: cracks that run out from its rim and fork, lying on z 0; for Neon"""
    r = np.random.default_rng(8)
    h = Heap(((255,) * 3, (255,) * 3), bevel=0)

    def line(p, a, w, n, L):
        for i in range(n):
            b = a + r.uniform(-.42, .42)
            l = L * r.uniform(.75, 1.2)
            q = p + l * np.array([math.cos(b), math.sin(b)])
            m, k = (p + q) / 2, w * (1 - i / n)
            h.add((m[0], m[1], 0), (l + .5 * k, max(k, .3), .3), (0, 0, math.degrees(b)))
            if i == 1 and w > 1.2:
                line(q, b + r.choice((-1, 1)) * .75, .55 * w, 2, .66 * L)
            p = q
    for i in range(13):
        a = math.tau * (i + r.uniform(-.2, .2)) / 13
        line(np.array([22.5 * math.cos(a), 20.5 * math.sin(a)]), a, r.uniform(1.1, 1.9), 3 if i % 2 else 4, r.uniform(4.6, 7))
    v, f, c, n = h.mesh(one=False)
    return v, f, np.full((len(v), 3), 255.0), n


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


PAIRS = {"Rock1": ("Magma1", lambda: rock(4)), "Rock2": ("Magma2", lambda: rock(7, 13, 3.2, 2.55)), "RockBig": ("MagmaBig", bigrock), "Cube": ("CubeGlow", cube)}    # a body and what glows in it
MAKE = {"Boom1": lambda: boom(3), "Boom2": lambda: boom(8), "Boom3": lambda: boom(15), "Bit": bit, "Core": core, "Burst": burst, "Cracks": cracks,
        "Hail": hail, "Shard": shard, "Star": star, "Moon": moon, "Ruin": ruin, "Drum": drum, "Zig": zig,
        "Clod1": lambda: clod(2, 5.4, 4.2), "Clod2": lambda: clod(5, 4.0, 3.6), "Hill1": lambda: hill(3, 170, 62, 40), "Hill2": lambda: hill(7, 120, 56, 46),
        "Tuft1": lambda: tuft(1, 5), "Tuft2": lambda: tuft(6, 4), "Lump1": lambda: lump(3), "Lump2": lambda: lump(8), "Arch": lambda: arch(0), "ArchBroken": lambda: arch(1)}


def trimmed(names):
    """the set's pieces without their unseen faces. film_set.json has for each: the piece it is made of, its size in the film, and a few places
    of the lens (Roblox axes, from the piece's middle) that together see all that is ever seen of it. 10 studs are left for a shaking lens"""
    out, full = {}, {}
    for p in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "film_set.json"), encoding="utf-8")):
        if p["name"] not in names:
            continue
        if p["of"] not in full:
            full[p["of"]] = film_clouds.MAKE[p["of"]]()
        v, f, *look = full[p["of"]]
        v, f = np.asarray(v, float), np.asarray(f, int)
        lo, hi = v.min(0), v.max(0)
        w = ((v - (lo + hi) / 2) / (hi - lo))[:, (0, 2, 1)] * (-1, 1, 1) * p["size"]
        a, b, c = w[f[:, 0]], w[f[:, 1]], w[f[:, 2]]
        n = np.cross(b - a, c - a)
        far = np.linalg.norm(n, axis=1)
        seen = np.any([((np.array(e) - a) * n).sum(1) > -10 * far for e in p["eyes"]], axis=0) & (far > 1e-7)
        used, g = np.unique(f[seen], return_inverse=True)
        assert p["name"][:4] != "Wall" or abs(w[used][:, 2].min() - w[:, 2].min()) < .01, p["name"]        # FallStage sets a wall up by its front
        out[p["name"]] = (v[used], g.reshape(-1, 3), *(np.asarray(q)[used] for q in look))
    return out


SET = ["Wall%d" % i for i in range(1, 11)] + ["Sea%d" % i for i in range(1, 13)] + ["Head1"]


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    bpy.ops.wm.read_factory_settings(use_empty=True)
    meshes = {n: MAKE[n]() for n in args or MAKE if n in MAKE}
    for n in args or PAIRS:
        if n in PAIRS:
            meshes[n], meshes[PAIRS[n][0]] = PAIRS[n][1]()
    meshes |= trimmed(args or SET)
    export("FilmProps" if not args else "Try", [{"name": n, "mesh": m} for n, m in meshes.items()])


if __name__ == "__main__":
    main()
