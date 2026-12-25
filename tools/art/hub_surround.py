"""hub_surround (Day 12, owner: "Have something covering the starting / main base so that its not just the edge of the
world at certain points. Choose between a island or a cave" -> an island, Decided by Claude: the hub already floats in
the sky; rebuilt 2026-12-25, owner: "make it so that the areas around the cutscenes / detail of the map and quality
checking of them is much higher"). Headless Blender 4.3 only:

  "<blender.exe>" -b --factory-startup -t 4 -P tools/art/hub_surround.py -- [views [name ...] | only-views [name ...]]

The hub floor (247.2 x 158.52, WorldConfig.Hub) is the raised plateau in the middle of a big island of chunky blocks with
soft edges: grass-topped cliffs in wide terraces round the half ring of pens, waterfalls that come down them, groves with
clearings, a round temple on the hill the spawn looks at, a winged statue, broken columns; floating islets further out.
The north side, where flights leave, stays low (channel_cap). Where the terraces step up is written down in STEPS, by
heading as seen from the launch pad (0 = south, + = east) and studs outward from the pens' ring.
The land is one closed skin (blockkit's Heap, one wedge after the other, cut along the same planes), so nothing sticks
through and no two faces share a plane. The light is baked into the vertex colours as tools/art/relight.py does it.

Writes assets/models/HubProps/HubSurround.glb (land, islets, falls, ruins) and HubSurroundTrees.glb (five kinds of tree, once
each, standing on the origin), and hub_surround.json with a row for each (the hub_props_swap row format: objects, centres,
tris, stud flags). HubSurroundTrees also has "places": [object, x, y, z, yaw in degrees, scale], one a tree, in the frame of
HubSurround; a tree's MeshPart then sits at
CFrame.new(x, y, z) * CFrame.Angles(0, math.rad(yaw), 0) * CFrame.new(centre * scale), its Size times scale.
Both files are marked as lit: tools/world_light.py leaves them alone.
The script asserts: nothing above the floor top on the floor a player can reach, no tree within 8 studs of it, nothing in the
launch channel, no two objects with faces in one plane, every marble solid closed, every object under TRI_CAP and all of it under BUDGET. "views" puts it into the hub of hub_pens.py, in the
game's light, qa/hub_surround/<name>.jpg.
Frame: origin = the hub floor centre at the floor top (Roblox (0, 2, -30.74)); Roblox +X east, +Y up, +Z south; Blender
(x, y, z) = Roblox (-x, z, y), 1 m = 1 stud."""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import blockkit as BK  # noqa: E402
import hub_pens as H  # noqa: E402  (its marble, leaves and flowers, and the hub for the pictures)
import relight as R  # noqa: E402
import softkit as K  # noqa: E402

ROOT = K.ROOT
OUT = os.path.join(ROOT, "assets", "models", "HubProps")
QA = os.path.join(ROOT, "qa", "hub_surround")
JSON = os.path.join(OUT, "hub_surround.json")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

HX, HZ = 123.6, 79.26       # hub floor half extents round the origin (WorldConfig.Hub.FloorSize / 2; Day 20: 247.2 x 158.52)
FLOOR_WZ = -30.74           # world z of the floor centre (WorldConfig.Hub.FloorCenter): local z + FLOOR_WZ = world z
PADZ = -44.26               # launch pad centre (local x 0)
RING = 126.5                # floor farther than this from the pad and south of DEAD_Z is dead ground (behind the pens)
DEAD_Z = -21.7
TRI_CAP, BUDGET = 18000, 150000
LAND_TRIS = 74000           # the light's corners are spread until the land has about this many
TREE_COUNT = 92
RNG = np.random.default_rng(25)


# --------------------------------------------------------------------------------------------- noise (deterministic)

def _h(ix, iz, seed):
    n = (ix * 374761393 + iz * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def vnoise(x, z, seed=1):
    ix, iz = math.floor(x), math.floor(z)
    fx, fz = x - ix, z - iz
    sx, sz = fx * fx * (3 - 2 * fx), fz * fz * (3 - 2 * fz)
    a, b = _h(ix, iz, seed), _h(ix + 1, iz, seed)
    c, d = _h(ix, iz + 1, seed), _h(ix + 1, iz + 1, seed)
    return (a + (b - a) * sx) + ((c + (d - c) * sx) - (a + (b - a) * sx)) * sz


def mix(a, b, u):
    return tuple(p + (q - p) * u for p, q in zip(a, b))


# ------------------------------------------------------------------------------------------------- the shape rules

def channel_cap(x, z):
    """highest allowed top (local) under the flight window, or None outside it. CorridorMath: ORIGIN (0, 12, -90), 20
    degree climb toward -Z, HALF_WIDTH 100, HALF_HEIGHT 42, so the window's floor is world y = -27.5 + 0.364 * (-104 - zw)
    (zw = world z = local z + FLOOR_WZ); land stays 6 studs under it, 15 studs past the window's sides"""
    if z >= -HZ or abs(x) > 115.0:
        return None
    return (-27.5 + 0.364 * max(0.0, -104.0 - (z + FLOOR_WZ))) - 2.0 - 6.0


def reachable(x, z):
    """a floor point a player can reach: inside the rectangle and not in a dead corner behind the pen ring"""
    return abs(x) < HX and abs(z) < HZ and not (math.hypot(x, z - PADZ) > RING and z > DEAD_Z)


# ------------------------------------------------------------------------------------------------- where the terraces are

SHELF, LEDGE = -12.0, -3.4  # the meadow in the north; the first ring there ends 0.6 over the floor slab's bottom: no slot under the slab
TOPS = (4.0, 14.0, 26.0, 39.0, 52.0)
NO = 999.0
# heading: studs outside the ring where the land steps up to 4, 14, 26, 39, 52. Two steps at one place = one tall cliff
STEPS = {
    -150: (NO, NO, NO, NO, NO), -135: (62, 84, 108, NO, NO), -120: (40, 58, 80, 104, NO), -107: (22, 40, 60, 84, NO), -97: (0, 14, 36, 62, NO), -88: (0, 9, 36, 36, 84),
    -82: (0, 9, 34, 50, NO), -74: (0, 21, 21, 50, NO), -68: (0, 9, 34, 34, 66), -56: (0, 9, 34, 34, 66), -50: (0, 21, 21, 66, 66), -44: (0, 9, 20, 66, NO), -32: (0, 9, 20, 84, NO), -28: (0, 9, 34, 50, NO),
    -20: (0, 9, 34, 66, NO), -16: (0, 21, 34, NO, NO), -11: (0, 9, 34, NO, NO), 3: (0, 9, 34, NO, NO), 8: (0, 21, 21, NO, NO), 15: (0, 21, 21, 50, NO), 20: (0, 9, 34, 34, 66), 32: (0, 9, 34, 34, 66),
    37: (0, 21, 21, 50, 50), 42: (0, 9, 34, 50, NO), 50: (0, 9, 34, 50, NO), 55: (0, 21, 34, 66, NO), 62: (0, 21, 21, 66, NO), 66: (0, 9, 34, 34, 84), 76: (0, 9, 34, 34, 84), 82: (0, 21, 21, 50, 84),
    88: (0, 9, 36, 50, NO), 97: (0, 14, 36, 62, NO), 107: (22, 40, 60, 84, NO), 120: (40, 58, 80, 104, NO), 135: (62, 84, 108, NO, NO), 150: (NO, NO, NO, NO, NO)}
_KEYS = sorted(STEPS)
ROWS = (1.6, 8.5, 21, 34, 50, 66, 84, 104, 127, 152, 176)
FALLS = (26, -62, 71)       # headings of the waterfalls
TEMPLE, STATUE = (-5, 51), (-38, 31)
RUINS = ((46, 15), (-24, 16), (-80, 16), (58, 42), (91, 26))   # heading, studs outside the ring


def frame(x, z):
    """(studs outside the ring, heading): a circle round the pad in the south, straight sides along the floor, round corners in the north"""
    s = math.copysign(1.0, x)
    if z >= PADZ:
        return math.hypot(x, z - PADZ) - RING, math.degrees(math.atan2(x, z - PADZ))
    if z >= -HZ:
        return abs(x) - RING, s * (90 + (PADZ - z) * .5)
    dx, dz = abs(x) - RING, -HZ - z
    if dx > 0:
        return math.hypot(dx, dz), s * (107.5 + 42.5 * math.atan2(dz, dx) / (math.pi / 2))
    return dz, s * (150 + 30 * (1 - abs(x) / RING))


def ring(d):
    """the line d studs outside the ring in pieces [(length, way along it -> (x, z, outward x, outward z))], from the north's middle over the west, the south and the east"""
    r, turned, side = RING + d, math.pi / 2 * d, PADZ + HZ
    sin, cos = math.sin, math.cos
    return ((RING, lambda q: (-q, -HZ - d, 0, -1)), (turned, lambda q: (-RING - d * sin(q / d), -HZ - d * cos(q / d), -sin(q / d), -cos(q / d))),
            (side, lambda q: (-r, -HZ + q, -1, 0)), (math.pi * r, lambda q: (-r * cos(q / r), PADZ + r * sin(q / r), -cos(q / r), sin(q / r))),
            (side, lambda q: (r, PADZ - q, 1, 0)), (turned, lambda q: (RING + d * cos(q / d), -HZ - d * sin(q / d), cos(q / d), -sin(q / d))),
            (RING, lambda q: (RING - q, -HZ - d, 0, -1)))


def around(d, s):
    for long, at in ring(d):
        if s <= long:
            return at(s)
        s -= long
    return at(long)


def along(d, heading):
    """how far along the line d the south's heading lies"""
    return RING + math.pi / 2 * d + PADZ + HZ + (RING + d) * math.radians(heading + 90)


def site(heading, d):
    a = math.radians(heading)
    return (RING + d) * math.sin(a), PADZ + (RING + d) * math.cos(a), math.sin(a), math.cos(a)


def spot(heading, d):
    return site(heading, d)[:2]


def rim(a):
    """how far out the island ends at a heading"""
    r = float(np.interp(abs(a), (0, 110, 135, 150, 180), (140, 140, 126, 86, 72)))
    return r + (34 if abs(a) < 130 else 8) * (vnoise(a / 22.0 + 40, 3.3, 7) - .4)


def ground(x, z):
    """the terrace's height at a point outside the floor, or None beyond the island's edge"""
    d, a = frame(x, z)
    left = rim(a) - d
    if left < 0:
        return None
    wob = 3.0 * (2 * vnoise(a / 9.0 + 60, 1.7, 5) - 1)
    top = LEDGE if d < 5 else SHELF
    for i, h in enumerate(TOPS):
        if d - (wob if i > 1 else 0) >= float(np.interp(a, _KEYS, [STEPS[k][i] for k in _KEYS])):
            top = h
    if top > 4:                                                         # no terrace runs level all round; the ones people built on do
        calm = min([1.0] + [max(0.0, (abs(a - h) - 13) / 6) for h in (TEMPLE[0], STATUE[0])])
        top += calm * 1.5 * round(2.4 * (2 * vnoise(a / 10.0 + 80, 6.1 + top / 9, 13) - 1))
    for i, (near_, h) in enumerate(((60, 26.0), (42, 14.0), (26, 4.0), (11, -7.0))):    # down again to the outer edge
        if left < near_ * (.55 + .9 * vnoise(a / 13.0 + 30, 2.0 + 5 * i, 19)):
            top = min(top, h)
    return top


# ------------------------------------------------------------------------------------------------- the land's blocks

GRASS = [((104, 158, 62), (90, 144, 54)), ((110, 164, 64), (96, 151, 57)), ((98, 151, 60), (84, 137, 52))]    # the sun doubles what lies flat, so what hangs over the edge starts lighter
STONE = [((198, 160, 126), (255, 226, 184)), ((192, 156, 142), (248, 212, 188)), ((170, 164, 196), (222, 218, 238))]    # warm sand, rose, the hub's lilac
UNDER = ((104, 98, 134), (150, 138, 156))
LEAF = H.LEAF
WATER = [((126, 204, 250), (150, 216, 255)), ((176, 226, 255), (204, 238, 255)), ((236, 246, 255), (250, 253, 255))]
FOAM = ((214, 230, 252), (246, 250, 255))
FLOWERS = ((248, 206, 104), (186, 162, 244), (244, 150, 196), (246, 242, 250))
GOLD = ((206, 150, 50), (246, 202, 98))


def bl(x, y, z):
    return (-x, z, y)


class Land:
    """boxes in Blender's axes, each in the frame of a place on the island: u = to the side, v = outward, y = up"""

    def __init__(self):
        self.rows = []

    def box(self, at, u, v, y0, y1, w, d, tone, bevel=.9, spin=0.0, tilt=0.0, taper=(1, 1)):
        x, z, nx, nz = at
        cx, cz = x + u * nz + v * nx, z - u * nx + v * nz
        a = math.degrees(math.atan2(nz, -nx)) - 90
        self.rows.append((bl(cx, (y0 + y1) / 2, cz), (w, d, y1 - y0), (tilt, 0, a + spin), tone, bevel, taper))

    def puff(self, at, u, v, y, size, tone, spin=0.0, k=.24):
        w, h, d = size
        self.box(at, u, v, y - h / 2, y + h / 2, w, d, tone, k * min(size), spin)


def leafy(u):
    return mix(LEAF["foot"][0], LEAF["head"][0], u), mix(LEAF["foot"][1], LEAF["head"][1], u)


def stone(i, seen, y0, y1):
    """a rock's tones so that its colour runs from foot to head over the part that is seen, however deep it goes into the ground"""
    foot, head = STONE[i]
    k = (y1 - y0) / max(y1 - seen, 2.0)
    return tuple(h - (h - f) * k for f, h in zip(foot, head)), head


def bush(L, at, u, v, y, k, g):
    tone = float(g.uniform(0, .35))
    for du, dv, dy, w, h, t in ((0, 0, 1.1, 4.4, 3.4, 0), (2.5, .3, .8, 2.9, 2.5, .15), (-2.3, -.2, .7, 2.7, 2.3, .1), (.4, .1, 2.8, 2.5, 1.7, .45)):
        L.puff(at, u + du * k, v + dv * k, y + dy * k, (w * k, h * k, w * k * .9), leafy(tone + t), float(g.uniform(-14, 14)))


def boulder(L, at, u, v, y, k, g):
    i = int(g.integers(3))
    L.box(at, u, v, y - 1.2, y + 2.6 * k, 4.2 * k, 3.6 * k, STONE[i], .7 * k, float(g.uniform(-30, 30)), float(g.uniform(-5, 5)), (.86, .86))
    s = float(g.choice((-1, 1)))
    L.box(at, u + s * 2.7 * k, v - .5 * k, y - 1.2, y + 1.4 * k, 2.6 * k, 2.4 * k, STONE[i], .5 * k, float(g.uniform(-30, 30)), 0, (.86, .86))


def flowers(L, at, u, v, y, g):
    c = FLOWERS[g.integers(4)]
    L.box(at, u, v, y - 1, y + 1.1, 7.4, 4.0, leafy(.15), .6, float(g.uniform(-8, 8)))
    for i in range(7):
        a, r = i * 2.4 + g.uniform(-.2, .2), .5 + .52 * i
        e, q = float(g.uniform(1.0, 1.45)), y + float(g.uniform(1.6, 3.0))
        L.box(at, u + r * math.cos(a), v + r * .5 * math.sin(a), y + .3, q, e, e, (mix(c, (110, 90, 170), .25), c), 0, float(g.uniform(0, 45)))


def cells():
    """the island cut into blocks: rows along the ring, each cut into pieces of many widths; the falls' beds are straight and all in one line"""
    out = []
    for r, (a, b) in enumerate(zip(ROWS, ROWS[1:])):
        mid, dep = (a + b) / 2, b - a
        total = sum(q for q, _ in ring(mid))
        beds = [(along(mid, h) - 7.5, along(mid, h) + 7.5) for h in sorted(FALLS)]
        cuts, s = [], 0.0
        for lo, hi in beds + [(total, total)]:
            n = max(1, round((lo - s) / (18.5 if r < 6 else 25)))
            w = RNG.uniform(.62, 1.45, n)
            e = s + np.concatenate([[0], np.cumsum(w / w.sum())]) * (lo - s)
            cuts += [(p, q, False) for p, q in zip(e, e[1:])] + ([(lo, hi, True)] if hi > lo else [])
            s = hi
        for p, q, bed in cuts:
            at = around(mid, (p + q) / 2)
            top = ground(*at[:2])
            if top is None:
                continue
            wide = q - p                                                # as wide as the row's outer side needs it
            if at[1] > PADZ:
                wide *= (RING + b) / (RING + mid)
            elif at[1] < -HZ and abs(at[0]) > RING:
                wide *= 1 + dep / 2 / max(mid, 8)
            half = math.hypot(wide, dep) / 2 + 3
            if at[1] - half < -HZ and abs(at[0]) - half < 115:
                x = max(-114.0, min(114.0, at[0]))
                top = min(top, math.floor(channel_cap(x, min(-HZ - .01, at[1] + dep / 2 + 3))) - 1.0)
            out.append(dict(at=at, w=wide, d=dep, top=top, row=r, bed=bed, a=frame(*at[:2])[1]))
    return out


def near(at, u, v):
    x, z, nx, nz = at
    q = ground(x + u * nz + v * nx, z - u * nx + v * nz)
    return -30.0 if q is None else q


def build_land():
    L, falls, g = Land(), {h: [] for h in FALLS}, RNG
    taken = [spot(*TEMPLE) + (19,), spot(*STATUE) + (9,), spot(TEMPLE[0], 27) + (10,)] + [spot(h, d) + (9,) for h, d in RUINS]
    for c in cells():
        at, w, d, r = c["at"], c["w"], c["d"], c["row"]
        flat = c["bed"] or any(math.hypot(at[0] - x, at[1] - z) < e + 6 for x, z, e in taken)
        top = c["top"] + (0 if flat or r == 0 else float(g.choice((0, .45, .9))))
        front = 0.0 if r == 0 else 1.4 if flat else float(g.uniform(0, 3.2))
        back = 2.6
        spin = 0.0 if flat or r == 0 else float(g.uniform(-3.5, 3.5))
        c.update(top=top, front=-d / 2 - front)
        inner = near(at, 0, -d / 2 - 5) if r else (4.0 if abs(c["a"]) < 97 else LEDGE)
        low = min(inner, near(at, 0, d / 2 + 6), near(at, w / 2 + 5, 0), near(at, -w / 2 - 5, 0))
        i = int(np.searchsorted((.44, .74), vnoise(at[0] / 30.0 + 9, at[1] / 30.0 + 4, 77) + g.uniform(-.12, .12)))
        foot = min(-24.0, top - 14) - float(g.uniform(0, 7))
        if low > top - 3:
            low = top - 12
        deep, v = d + front + back, (back - front) / 2
        if r == 0 and top < 0:                                          # the ring that meets the floor slab reaches under it
            L.box(at, 0, -3, foot, top - 1.5, w + 1, d + 9, stone(i, foot, foot, top), 1.0)
            L.box(at, 0, -3, top - 2.6, top, w + 2, d + 10, GRASS[g.integers(3)], .7)
            continue
        L.box(at, 0, v, foot, top - 1.5, w + 1.2, deep, stone(i, max(low, foot), foot, top - 1.5), 1.2, spin)
        lip = .95
        L.box(at, 0, v, top - 2.9, top, w + 1.2 + 2 * lip, deep + 2 * lip, GRASS[g.integers(3)], .85, spin)
        if c["bed"]:
            falls[min(FALLS, key=lambda h: abs(h - c["a"]))].append(c)
        drop, edge = top - inner, -d / 2 - front
        if abs(c["a"]) > 118 or r > 7 or r == 0:
            continue
        if drop >= 6 and not c["bed"]:                                  # a cliff that looks at the hub
            n = max(1, round(w / 10))
            for k in range(n):                                          # turf that hangs over the edge, now a wide apron, now a tongue
                u = -w / 2 + w * (k + .5) / n + float(g.uniform(-2.4, 2.4))
                tw, th = (float(g.uniform(5.5, 8.5)), float(g.uniform(.5, 1.5))) if g.random() < .5 else (float(g.uniform(2.2, 4)), float(g.uniform(1.6, 4.6)))
                L.box(at, u, edge + .45, top - 2.4 - th, top - 1.2, tw, 2.5, GRASS[g.integers(3)], .55, spin)
            if flat:
                continue
            for k in range(1 + int(w > 15) + 2 * int(drop > 16)):                            # slabs of other tones that stand out of the wall
                u, sw = float(g.uniform(-.36, .36)) * w, float(g.uniform(4, 8.5))
                h = float(g.uniform(.45, .8)) * drop
                j = int(g.integers(3))
                L.box(at, u, edge + .5, inner - 2, inner + h, sw, 3.0 + float(g.uniform(0, 1.8)), stone(j, inner, inner - 2, inner + h), .8, spin + float(g.uniform(-5, 5)))
            if drop > 9 and g.random() < .3:                            # a ledge with its own turf
                u, sw, far = float(g.choice((-1, 1))) * w * .25, float(g.uniform(6.5, 10)), float(g.uniform(3.4, 5))
                y = inner + drop * float(g.uniform(.35, .6))
                L.box(at, u, edge - far / 2 + 1.5, inner - 2, y - 1.2, sw, far + 3, stone(i, inner, inner - 2, y), .9, spin)
                L.box(at, u, edge - far / 2 + 1.5, y - 2, y, sw + 1.3, far + 4.3, GRASS[g.integers(3)], .6, spin)
                if g.random() < .5:
                    bush(L, at, u, edge - far / 2 + .6, y, .62, g)
        if flat:
            continue
        u, q = float(g.uniform(-.3, .3)) * w, g.random()
        if drop >= 6:                                                   # what stands on an edge is what one sees from below
            if q < .42:
                bush(L, at, u, edge + 3.0, top, float(g.uniform(.8, 1.2)), g)
            elif q < .62:
                flowers(L, at, u, edge + 2.6, top, g)
            elif q < .74:
                boulder(L, at, u, edge + 3.2, top, float(g.uniform(.8, 1.2)), g)
        elif q < .1:
            boulder(L, at, u, 0, top, float(g.uniform(.9, 1.5)), g)
        elif q < .2:
            flowers(L, at, u, 0, top, g)
        elif q < .3:
            bush(L, at, u, 0, top, float(g.uniform(.9, 1.3)), g)
    L.box(site(*TEMPLE), 0, 0, 10, 26.2, 31, 30, stone(0, 14, 10, 26.2), 1.4)       # the hill the temple stands on, and the statue's
    L.box(site(*TEMPLE), 0, 0, 24.4, 27.6, 33, 32, GRASS[1], .95)
    L.box(site(*STATUE), 0, -1, 10, 26.0, 13.5, 14, stone(2, 14, 10, 26), 1.2)
    L.box(site(*STATUE), 0, -1, 24.4, 27.4, 15.4, 16, GRASS[1], .9)
    g = np.random.default_rng(8)                                        # the rock below, in big pieces that get narrower
    for x in np.arange(-272, 273, 34.0):
        for z in np.arange(-190, 250, 34.0):
            x1, z1 = x + float(g.uniform(-6, 6)), z + float(g.uniform(-6, 6))
            if ground(x1, z1) is None or abs(x1) < HX - 6 and abs(z1) < HZ - 6:
                continue
            d, a = frame(x1, z1)
            left = min(rim(a) - d, d + 40) / 90
            top = -21.0 - (18 if channel_cap(x1, z1) is not None else 0)
            deep = float(g.uniform(12, 24)) + 44 * max(min(left, 1), 0) ** .8
            s = float(g.uniform(27, 34)) * .62
            L.box((x1, z1, 0, 1), 0, 0, top - deep, top, s, s, UNDER, 2.2, float(g.uniform(-20, 20)), 0, (1.6, 1.6))
    for rows in falls.values():
        rows.sort(key=lambda c: c["row"])
        frame_fall(L, rows)
    return L, falls


def frame_fall(L, rows):
    """boulders and bushes left and right of a waterfall, at its foot and at its head"""
    g = np.random.default_rng(int(abs(rows[0]["at"][0])) + 500)
    for lo, c in zip(rows, rows[1:]):
        if c["top"] - lo["top"] > 5:
            for s in (-1, 1):
                boulder(L, c["at"], s * 6.6, c["front"] - 2.0, lo["top"], float(g.uniform(1.1, 1.5)), g)
                (boulder if g.random() < .5 else bush)(L, c["at"], s * 7.0, c["front"] + 2.6, c["top"], 1.0, g)
    top = max(c["top"] for c in rows)
    last = next(c for c in rows if c["top"] == top)
    for u, k in ((-3.6, 1.5), (0.4, 2.1), (4.4, 1.6)):                 # the spring comes out from under these
        boulder(L, last["at"], u, last["d"] / 2 - 2.4, top, k, g)


def heap(rows):
    h = BK.Heap()
    for q in rows:
        h.add(*q)
    return h


def build_falls(falls):
    """the water: a bed on every terrace, a curtain of planks down every cliff, foam at its foot"""
    out = []
    for rows in falls.values():
        W, g = Land(), np.random.default_rng(int(abs(rows[0]["at"][0])) + 3000)
        top = max(c["top"] for c in rows)
        rows = rows[:next(i for i, c in enumerate(rows) if c["top"] == top) + 1]
        for lo, c in zip([None] + rows, rows):
            at, f, y = c["at"], c["front"] - .95, c["top"]
            fall = lo is not None and y - lo["top"] > 3
            a = f + 2.6 if lo is None else f + .2 if fall else -c["d"] / 2 - 1
            b = c["d"] / 2 + (2 if c is not rows[-1] else -3)
            W.box(at, 0, (a + b) / 2, y - 1.4, y + .34 + .012 * c["row"], 8.0, b - a, (WATER[0][0], WATER[1][0]), .3)
            if not fall:
                continue
            u = -4.4
            for k, w in enumerate((1.7, 2.1, 1.3, 2.3, 1.4)):
                o = (0, .34, -.1, .26, .05)[k]
                W.box(at, u + w / 2, f - .35 - o, lo["top"] - .8, y + .55 + .3 * o, w + .24, 2.3, WATER[(0, 1, 0, 1, 0)[k]], .32)
                u += w
            for u, w, head, down in ((-1.9, .7, .10, .62), (1.5, .9, .0, .45), (3.3, .6, .3, .85)):   # white runs in it, none alike
                h = y - lo["top"]
                W.box(at, u, f - 1.05, y + .6 - down * h, y + .6 - head * h, w, 1.7, WATER[2], .25)
            for u, e in ((-3.4, 1.7), (-1.3, 2.2), (1.2, 1.8), (3.3, 2.1)):            # foam where it tips over
                W.puff(at, u, f - .5, y + .35, (e * 1.25, e * .8, e * 1.3), FOAM, float(g.uniform(-15, 15)), .28)
            for u, v, e in ((-3.8, -2.4, 3.0), (-1.2, -3.1, 3.7), (1.7, -2.7, 3.2), (4.1, -2.2, 2.8), (.3, -5.0, 2.2), (-3.0, -4.6, 1.9), (3.2, -4.8, 2.0), (-5.6, -2.9, 2.4), (5.8, -3.0, 2.5)):
                e *= float(g.uniform(1.15, 1.4))
                W.puff(at, u, f + v * (1 if lo["row"] else .55), lo["top"] + .28 * e, (e * 1.15, e * .85, e), FOAM, float(g.uniform(-20, 20)), .28)
        out.append(heap(W.rows).mesh(one=False))
    return BK.join(*out)


# ------------------------------------------------------------------------------------------------- one skin, cut into wedges round the pad

WEDGES = (-128, -92, -66, -42, -14, 14, 42, 66, 92, 128, 232)  # headings; the last wedge = the north


def clip(m, n):
    """the part of a mesh on the side of the upright plane through the pad that n points to"""
    v, f, c, w = m
    base = np.hstack([v, c, w])
    s = (v[:, :2] - np.array((0, PADZ))) @ np.array(n)
    keep = s[f] >= 0
    k = keep.sum(1)
    tris, more, at = [f[k == 3]], [], {}

    def cut(i, j):
        i, j = min(i, j), max(i, j)
        if (i, j) not in at:
            at[i, j] = len(base) + len(more)
            more.append(base[i] + (base[j] - base[i]) * (s[i] / (s[i] - s[j])))
        return at[i, j]
    for q, on in zip(f[(k == 1) | (k == 2)], keep[(k == 1) | (k == 2)]):
        poly = []
        for i in range(3):
            j = (i + 1) % 3
            if on[i]:
                poly.append(q[i])
            if on[i] != on[j]:
                poly.append(cut(q[i], q[j]))
        tris.append(np.array([(poly[0], poly[i], poly[i + 1]) for i in range(1, len(poly) - 1)]))
    base, f = np.vstack([base] + ([np.array(more)] if more else [])), np.concatenate(tris)
    p = base[f][:, :, :3]
    f = f[np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) > 1e-6]
    used, f = np.unique(f, return_inverse=True)
    return base[used, :3], f.reshape(-1, 3), base[used, 3:6], base[used, 6:]


def wedge(rows, a, b):
    """the land between two headings, and of how many blocks it is made"""
    na = np.array((-math.cos(math.radians(a)), -math.sin(math.radians(a))))         # across the heading a, to the side of b (Blender's x, y)
    nb = np.array((math.cos(math.radians(b)), math.sin(math.radians(b))))
    keep = []
    for q in rows:
        p, e = np.array((q[0][0], q[0][1] - PADZ)), math.hypot(q[1][0] * max(1, q[5][0]), q[1][1] * max(1, q[5][1])) / 2 + 1
        if p @ na > -e and p @ nb > -e:
            keep.append(q)
    return clip(clip(heap(keep).mesh(one=False), na), nb), len(keep)


# ------------------------------------------------------------------------------------------------- marble: a temple, a winged statue, what is left of others

def disc(r, y0, y1, n=12, e=.25):
    return K.lathe([(0, y0), (r, y0), (r, y1 - e), (r - e, y1), (0, y1)], n, 40, 180 / n)


class Marble:
    def __init__(self):
        self.m = K.Model("ruins")

    def add(self, s, paint, place, y, p=(0, 0, 0), rot=(0, 0, 0), tone=None):
        """place = (heading, studs outside the ring); p in its frame: x to the side, z outward"""
        x, z = spot(*place)
        self.m.add(s.at(p, rot), paint, (x, y, z), (0, place[0], 0), tone=tone)

    def mesh(self):
        out = []
        for i, it in enumerate(self.m.items):
            e = [(a, b) for f in it["s"].f for a, b in zip(f, f[1:] + f[:1])]
            assert len(set(e)) == len(e) and set(e) == {(b, a) for a, b in e} and K._volume(it["s"]) > 0, "solid %d (%s) is open or inside out" % (i, it["paint"])
        for v, t, n, it in self.m.tris():
            if not len(t):
                continue
            u = (v[:, 1] - v[:, 1].min()) / max(np.ptp(v[:, 1]), 1e-6)
            foot, head = it["tone"] or (K.PAINT[it["paint"]]["foot"], K.PAINT[it["paint"]]["head"])
            c = np.array(foot, float) + (np.array(head, float) - np.array(foot, float)) * u[:, None]
            i = t.reshape(-1)
            _, first, inv = np.unique(np.round(np.hstack([v[i], n.reshape(-1, 3)]), 4), axis=0, return_index=True, return_inverse=True)
            out.append((v[i][first] @ K.B.T, inv.reshape(-1, 3), c[i][first], n.reshape(-1, 3)[first] @ K.B.T))
        return BK.join(*out)


def temple(M):
    add = lambda s, paint, p=(0, 0, 0), rot=(0, 0, 0), tone=None, y=27.6: M.add(s, paint, TEMPLE, y, p, rot, tone)  # noqa: E731
    for r, a, b in ((14.2, -1, 1.2), (12.9, 1.0, 2.3), (11.6, 2.1, 3.4)):
        add(disc(r, a, b, 16), "cap")
    for i in range(8):
        t = math.tau * (i + .5) / 8
        x, z, turned = 9.4 * math.sin(t), 9.4 * math.cos(t), (0, math.degrees(t), 0)
        add(K.lathe([(0, 3.9), (1.12, 3.9), (.9, 14.8), (0, 14.8)], 8, 60, 22.5), "cap", (x, 0, z))
        add(H.cbox((3.0, .9, 3.0), .2), "wall", (x, 3.7, z), turned)
        add(H.cbox((2.9, 1.0, 2.9), .2), "gold", (x, 15.1, z), turned, GOLD)
    add(disc(11.2, 15.4, 17.3, 16), "wall")
    add(disc(12.1, 17.1, 18.2, 16), "cap")
    add(K.lathe([(0, 18), (10.4, 18), (10.4, 19.2), (9.5, 21.8), (7.4, 24.2), (4.2, 25.9), (1.4, 26.5), (0, 26.5)], 16, 50, 11.25), "sky", tone=((74, 122, 196), (112, 168, 232)))
    add(K.lathe([(0, 26.2), (1.5, 26.2), (1.2, 27.2), (.5, 27.6), (1.3, 28.6), (.9, 29.8), (0, 30.8)], 8, 60), "gold", tone=GOLD)
    n, f = 9, 34 - 1.4 - TEMPLE[1]                                      # the steps up to it, from the terrace at 14
    for i in range(n):
        top = 27.75 - (i + 1) * (27.75 - 14.9) / n
        add(H.cbox((10.5, top - 13, 2.7), .24), "cap" if i % 2 else "wall", (0, (top + 13) / 2, f - .95 - 1.8 * i), y=0)
    for s in (-1, 1):
        for z, foot, top in ((f - 1.2, 13, 28.4), (f - 1.8 * n - .6, 13, 18.0)):
            add(H.cbox((2.6, top - foot, 2.6), .25), "wall", (s * 6.7, (top + foot) / 2, z), y=0)
            add(H.cbox((3.3, .8, 3.3), .22), "cap", (s * 6.7, top + .2, z), y=0)


def statue(M):
    add = lambda s, paint, p=(0, 0, 0), rot=(0, 0, 0), tone=None: M.add(s, paint, (STATUE[0], STATUE[1] - 1), 27.4, p, rot, tone)  # noqa: E731
    add(H.cbox((9, 2, 8), .35), "wall", (0, .6, 0))
    add(H.cbox((7, 4.2, 6.2), .35), "wall", (0, 3.4, 0))
    add(H.cbox((8, 1.1, 7.2), .3), "cap", (0, 5.8, 0))
    add(H.cbox((5.4, 8.4, 4.2), .6, (.6, .66)), "cap", (0, 10.2, 0))    # a long robe, a body, a head with a wreath
    add(H.cbox((4.2, 4.0, 3.0), .6, (1.1, 1)), "cap", (0, 15.6, 0))
    add(H.cbox((3.6, .8, 3.2), .2), "gold", (0, 13.8, 0), tone=GOLD)
    add(H.cbox((3.5, 3.6, 3.3), .75), "cap", (0, 19.6, -.2))
    add(H.cbox((3.8, .5, 3.6), .15), "gold", (0, 20.5, -.2), tone=GOLD)
    add(H.cbox((3.3, 1.7, 3.1), .6), "cap", (0, 21.4, 0))
    add(H.cbox((1.4, 6.4, 1.4), .3), "cap", (3.6, 19.2, -.6), (0, 0, -22))              # one arm holds a star up, the other rests
    add(H.cbox((1.4, 5.0, 1.4), .3), "cap", (-2.9, 14.9, -.5), (0, 0, -14))
    r = lambda i: 2.6 if i % 2 == 0 else 1.25  # noqa: E731
    add(K.plate([(r(i) * math.sin(i * math.pi / 5), r(i) * math.cos(i * math.pi / 5)) for i in range(10)], 1.3, .25, 1), "gold", (5.0, 24.2, -.6), tone=GOLD)
    p = [K.bezier(((.045, -.10), (-.03, .22), (.02, .56), (.20, .585), (.50, .66)), t) for t in np.linspace(0, 1, 6)]      # the arm as hub_pens.feathers draws it: the kit's own folds over itself at the joint
    d = [np.array((-(b - a)[1], (b - a)[0])) / np.linalg.norm(b - a) * w * .55 for a, b, w in zip([p[0]] + p[:-1], p[1:] + [p[-1]], (.09, .18, .21, .20, .15, .07))]
    arm = K.plate([tuple((a - b) * 15) for a, b in zip(p, d)] + [tuple((a + b) * 15) for a, b in zip(p[::-1], d[::-1])], .19 * 15, .05 * 15, 1).at(rot=(0, 0, -16))
    for q, paint in K.wing(15, ("cap",), "cap", None, (5, 4), wide=1.14, tilt=7, lean=16, edge=.035, fine=2, thick=(.1, .15, 0)) + [(arm, "cap")]:
        for s in (1, -1):
            add(q if s > 0 else q.mirror(), paint, (s * 1.2, 13.4, 2.1), (0, -s * 12, 0))


def shaft(M, place, y, u, v, r, tall, whole=False):
    """a column on its square foot; not whole = broken off aslant"""
    M.add(H.cbox((r * 3.1, 1.6, r * 3.1), .22), "wall", place, y, (u, .2, v))
    s = K.lathe([(0, .7), (r * 1.25, .7), (r * 1.25, 1.4), (r, 1.9), (r * .88, tall), (0, tall)], 8, 60, 22.5)
    if not whole:
        s = s.bent(lambda p: np.c_[p[:, 0], p[:, 1] + (p[:, 1] > tall - .01) * (p[:, 0] * .55 + p[:, 2] * .3), p[:, 2]])
    M.add(s, "cap", place, y, (u, 0, v))
    if whole:
        M.add(H.cbox((r * 3.0, 1.1, r * 3.0), .22), "wall", place, y, (u, tall + .4, v))


def ruins(M, height):
    """what is left of older temples: standing columns, two with their beam, a drum that rolled away"""
    for i, place in enumerate(RUINS):
        y, beam = height(*spot(*place)), i in (1, 4)
        if beam:
            for u in (-4.6, 4.6):
                shaft(M, place, y, u, 0, 1.25, 11.5, True)
            M.add(H.cbox((14.6, 2.1, 3.3), .35), "cap", place, y, (.4, 13.8, 0))
            M.add(H.cbox((9.6, 1.3, 2.7), .3), "wall", place, y, (-1.6, 15.3, 0))
            shaft(M, place, y, 10.4, -.6, 1.25, 5.4)
        else:
            for u, v, t in ((-6.2, .5, 10.5), (-.6, 0, 7.2), (5.0, .6, 3.6)):
                shaft(M, place, y, u, v, 1.3, t)
        M.add(K.lathe([(0, -2), (1.3, -2), (1.3, 2), (0, 2)], 8, 60, 22.5), "cap", place, y, (-9.8 if beam else 9.4, 1.15, -1.0), (0, 24, 90))


# ------------------------------------------------------------------------------------------------- trees

PINE = ((52, 122, 84), (84, 160, 98)), ((68, 142, 92), (118, 188, 110))
PINK = ((196, 104, 156), (226, 146, 190)), ((220, 136, 182), (248, 190, 218))
OLIVE = ((92, 124, 84), (132, 160, 108)), ((116, 146, 98), (168, 190, 134))
POPLAR = ((52, 126, 62), (88, 166, 74)), ((88, 164, 70), (140, 206, 92))
BARK, PALE = ((112, 72, 56), (152, 106, 78)), ((128, 104, 92), (176, 152, 130))


def crown(h, g, rows, tones, k=.22, tilt=6):
    low, high = min(r[2] for r in rows), max(r[2] for r in rows)
    for x, y, z, e in rows:
        u = (z - low) / max(high - low, 1e-6)
        size = tuple(q * float(g.uniform(.95, 1.06)) for q in e)
        h.add((x, y, z), size, tuple(float(q) for q in g.uniform(-tilt, tilt, 3)), (mix(tones[0][0], tones[1][0], u), mix(tones[0][1], tones[1][1], u)), k * min(size))


def tree_round():
    h, g = BK.Heap(), np.random.default_rng(8)
    h.add((0, 0, 3.4), (2.9, 2.9, 11), (0, 0, 20), BARK, .45, (.7, .7))
    crown(h, g, [(0, 0, 11.6, (12, 11, 7)), (-4.6, 2.6, 9.6, (7, 6.6, 5.6)), (4.8, 1.4, 10.4, (7, 7, 6)), (.8, -5, 10, (8.2, 6, 5.6)), (.6, -.4, 15.8, (8, 7.6, 5.4))], (LEAF["foot"], LEAF["head"]))
    return h


def tree_tall():
    h, g = BK.Heap(), np.random.default_rng(3)
    h.add((0, 0, 4.4), (2.5, 2.5, 13), (0, 0, 10), BARK, .4, (.7, .7))
    crown(h, g, [(0, 0, 10.4, (8.4, 8, 6.2)), (.5, .4, 15.2, (9.2, 8.6, 6.4)), (-3.2, -2.4, 12.8, (5.2, 5, 5.4)), (-.3, 0, 20.2, (7.2, 7, 6)), (2.8, -2.2, 17.8, (4.6, 4.6, 4.8)), (.2, .1, 24.4, (4.4, 4.4, 4.6))], POPLAR)
    return h


def tree_pine():
    h, g = BK.Heap(), np.random.default_rng(4)
    h.add((0, 0, 2.4), (2.3, 2.3, 9), (0, 0, 15), BARK, .4, (.85, .85))
    for i, (z, w, t) in enumerate(((7.0, 12.4, 5.2), (11.2, 10.2, 5.2), (15.2, 7.8, 5.0), (19.2, 5.2, 5.2))):
        tone = mix(PINE[0][0], PINE[1][0], i / 3), mix(PINE[0][1], PINE[1][1], i / 3)
        h.add((float(g.uniform(-.3, .3)), float(g.uniform(-.3, .3)), z), (w, w, t), (float(g.uniform(-3, 3)), float(g.uniform(-3, 3)), 17 + 31 * i), tone, 1.05, (.56, .56) if i < 3 else (.3, .3))
    return h


def tree_blossom():
    h, g = BK.Heap(), np.random.default_rng(12)
    h.add((0, 0, 2.2), (2.7, 2.7, 8), (0, 0, 25), PALE, .4, (.75, .75))
    h.add((-2.0, .3, 7.4), (1.7, 1.7, 7.4), (0, -34, 0), PALE, .3)
    h.add((2.1, -.4, 7.6), (1.7, 1.7, 7.6), (0, 34, 0), PALE, .3)
    crown(h, g, [(-4.8, .4, 11.4, (8.2, 8.4, 5.2)), (5.0, -.8, 12.2, (8.4, 8, 5.4)), (.2, 3.6, 12.6, (8.0, 6.4, 5)), (-.4, -3.8, 11.8, (7, 6, 4.6)), (.2, .2, 15.4, (8.8, 8.2, 4.8))], PINK)
    return h


def tree_olive():
    h, g = BK.Heap(), np.random.default_rng(6)
    h.add((-.3, 0, 1.6), (3.1, 2.8, 6.6), (0, 8, 15), PALE, .45, (.72, .72))
    h.add((1.6, .2, 5.6), (1.8, 1.8, 6.2), (0, 40, 10), PALE, .32)
    h.add((-1.8, -.2, 6.0), (1.7, 1.7, 6.0), (0, -34, -10), PALE, .32)
    crown(h, g, [(4.7, .4, 8.4, (7.8, 7.4, 3.9)), (-3.9, -.6, 9.4, (8.2, 7.6, 4.1)), (.4, 2.8, 10.4, (6.6, 5.8, 3.6)), (.6, -2.0, 11.4, (6.8, 6.2, 3.6))], OLIVE, tilt=5)
    return h


TREES = {"HubTreeRound": (tree_round, 7.0), "HubTreeTall": (tree_tall, 7.0), "HubTreePine": (tree_pine, 4.4), "HubTreeBlossom": (tree_blossom, 8.6), "HubTreeOlive": (tree_olive, 6.4)}    # and how high its crown begins


def tree_meshes():
    out = {}
    lawn = np.array([(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)], float), np.array([(0, 1, 2), (0, 2, 3)]), np.zeros((4, 3)), np.tile((0, 0, 1.0), (4, 1))
    for n, (make, _) in TREES.items():
        v, f, c, w = m = make().mesh()
        out[n] = (v, f, np.clip(c * R.light([m, lawn], 14.0)[0], 0, 255), w)
    return out


def plant(tree, kinds, isles):
    """places for the trees: groves with clearings, each with one kind that leads; tree = the land as it stands, to stand on and to keep out of"""
    g = np.random.default_rng(77)
    form = {n: (float(np.hypot(*m[0][m[0][:, 2] > TREES[n][1], :2].T).max()), TREES[n][1]) for n, m in kinds.items()}

    def floor(x, z):
        h = tree.ray_cast(Vector(bl(x, 300, z)), Vector((0, 0, -1)))
        return -99.0 if h[0] is None else h[0].z
    keep = [spot(*TEMPLE) + (18,), spot(TEMPLE[0], 24) + (13,), spot(TEMPLE[0], 12) + (9,), spot(*STATUE) + (15,), spot(STATUE[0], 16) + (10,)] + [spot(h, d) + (13,) for h, d in RUINS]
    keep += [spot(h, d) + (10,) for h in FALLS for d in range(0, 100, 8)] + [spot(h, d) + (7,) for h, e in RUINS for d in range(4, e, 5)]     # a free look at them from the hub
    tries = [(cx + float(g.uniform(-.5, .5)) * r, cz + float(g.uniform(-.5, .5)) * r, i) for i, (cx, cz, r) in enumerate(isles) for _ in range(14)]
    for _ in range(5200):
        a, d = float(g.uniform(-133, 133)), float(g.uniform(9, 122 if g.random() < .45 else 72))
        tries.append(((math.copysign(RING + d, a), PADZ - (abs(a) - 90) * 2.4) if abs(a) > 90 else spot(a, d)) + (None,))
    names, places, on = list(kinds), [], {}
    for x, z, isle in tries:
        lead = min(int(np.searchsorted((.30, .47, .62, .74), vnoise(x / 52.0 + 3, z / 52.0 + 8, 91))), 4)
        kind = names[lead if g.random() < .72 else int(g.integers(5))]
        s, spin, (r, low), y = float(g.uniform(.72, 1.22)), float(g.uniform(0, 360)), form[kind], floor(x, z)
        if isle is None:
            if len(places) - sum(on.values()) >= TREE_COUNT:
                break
            if y < -20 or channel_cap(x, z) is not None or vnoise(x / 38.0 + 11, z / 38.0 + 5, 57) < .5 or any(math.hypot(x - p, z - q) < e for p, q, e in keep):
                continue
        else:
            if on.get(isle, 0) > isle % 2:
                continue
            s *= .72
        r, low, t = r * s, low * s, np.arange(12) * math.pi / 6
        if any(math.hypot(x - p[1], z - p[3]) < (r + form[p[0]][0] * p[5]) * .93 for p in places):
            continue
        feet = [y] + [floor(x + 2.3 * s * math.cos(q), z + 2.3 * s * math.sin(q)) for q in t]
        if max(feet) - min(feet) > 1.05 or any(floor(x + k * r * math.cos(q), z + k * r * math.sin(q)) > y + low - .4 for q in t for k in (.55, 1.0)):
            continue
        if any(reachable(x + (r + 8) * math.cos(q), z + (r + 8) * math.sin(q)) for q in t):
            continue
        places.append((kind, round(x, 2), round(min(feet) - .05, 2), round(z, 2), round(spin, 1), round(s, 3)))
        if isle is not None:
            on[isle] = on.get(isle, 0) + 1
    return places


def placed(kinds, p):
    """a tree's mesh where it stands"""
    v, f, c, w = kinds[p[0]]
    T = K.B @ K.turn(y=p[4]) @ K.B.T
    return v @ T.T * p[5] + np.array(bl(*p[1:4])), f, c, w @ T.T


# ------------------------------------------------------------------------------------------------- floating islets

ISLETS = [(330, 30, -8, 38), (300, 75, 10, 30), (360, 112, -20, 44), (320, 150, 4, 32), (350, 200, -14, 40), (300, 235, 16, 28), (390, 255, -30, 36), (420, 285, -40, 30), (300, 300, 6, 26)]


def islets():
    """[mesh], [(x, z, radius)]: two of them stand either side of the launch channel"""
    out, at = [], []
    for k, (dist, deg, y, rad) in enumerate(ISLETS):
        x, z = dist * math.cos(math.radians(deg)), dist * math.sin(math.radians(deg))
        x, z = x + math.copysign(50.0, x), z - math.copysign(10.0, z)   # the list was laid out round a smaller island
        L, g, n = Land(), np.random.default_rng(900 + k), 6
        for i in range(n + 1):                                          # six blocks round a big one
            t, e = math.tau * i / n + .4 * k, 0 if i == n else rad * .56
            c = (x + e * math.cos(t), z + e * math.sin(t), math.cos(t), math.sin(t))
            w, d = (rad * .95, rad * .95) if i == n else (rad * float(g.uniform(.6, .78)), rad * float(g.uniform(.5, .66)))
            top = y + (4.6 if i == n and rad > 29 else float(g.choice((0, .5, 2.2))))
            deep, j = rad * (.95 if i == n else float(g.uniform(.4, .62))), int(g.integers(3))
            L.box(c, 0, 0, top - 8, top - 1.3, w, d, stone(j, top - 8, top - 8, top), 1.1)
            L.box(c, 0, 0, top - 2.6, top, w + 1.7, d + 1.7, GRASS[g.integers(3)], .8)
            L.box(c, 0, -rad * .06, top - 7 - deep, top - 6, w * .5, d * .5, UNDER, 1.6, float(g.uniform(-15, 15)), 0, (1.7, 1.7))
        bush(L, (x, z, 0, 1), rad * .3, -rad * .52, y + 1.2, .9, g)
        out.append(heap(L.rows).mesh())
        at.append((x, z, rad))
    return out, at


# ------------------------------------------------------------------------------------------------- checks and files

def tree_of(m):
    return BVHTree.FromPolygons([tuple(p) for p in m[0]], [tuple(map(int, t)) for t in m[1]])


def check(whole):
    """nothing above the floor on reachable floor, nothing in the launch channel"""
    tree, n, bad = tree_of(whole), 0, 0
    for x in np.arange(-HX + .25, HX, 1.0):
        for z in np.arange(-HZ + .25, HZ, 1.0):
            if reachable(x, z):
                h = tree.ray_cast(Vector(bl(x, 300, z)), Vector((0, 0, -1)))
                n, bad = n + 1, bad + (h[0] is not None and h[0].z > 0)
    high = sum(1 for x, z, y in np.c_[-whole[0][:, 0], whole[0][:, 1], whole[0][:, 2]] if channel_cap(x, z) is not None and y > channel_cap(x, z) + 2)
    print("SURROUND check %s: %d floor samples, %d with land over them; %d corners in the launch channel" % ("FAIL" if bad or high else "PASS", n, bad, high))
    assert n > 0 and not bad and not high, "the island is where it must not be"


def light(meshes, others, reach=30.0):
    """relight.light for faces with few corners: a corner is asked a third of the way into its own faces, or a wall whose corners all lie in seams is dark all over"""
    whole = BK.join(*[m[:4] for m in (*meshes, *others)])
    tree, out = tree_of(whole), []
    i = np.arange(R.RAYS) + .5
    r, a = np.sqrt(i / R.RAYS), i * 2.399963
    dome = np.c_[r * np.cos(a), r * np.sin(a), np.sqrt(1 - i / R.RAYS)]
    for v, f, _, n in meshes:
        p = v[f]
        area = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1)
        mid, big = np.zeros_like(v), np.full(len(v), 1e-9)
        for k in range(3):
            np.add.at(mid, f[:, k], p.mean(1) * area[:, None])
            np.add.at(big, f[:, k], area)
        q = v + .36 * (mid / big[:, None] - v) + n * .15
        x = np.cross(n, np.where(np.abs(n[:, 2:]) < .9, (0, 0, 1.0), (1.0, 0, 0)))
        x /= np.linalg.norm(x, axis=1)[:, None]
        y, open_ = np.cross(n, x), np.zeros(len(v))
        for k in range(len(v)):
            at = Vector(q[k])
            for d in dome @ np.array([x[k], y[k], n[k]]):
                h = tree.ray_cast(at, Vector(d), reach)
                open_[k] += 1 if h[0] is None else h[3] / reach
        out.append(R.SEAM + (1 - R.SEAM) * (open_ / R.RAYS)[:, None] ** .85)
    return out


def flicker(rows):
    """faces of different objects that lie in one plane on top of each other"""
    spots = H.flicker([(n, K.rbx(v), f) for n, v, f in rows])
    pairs = {}
    for a, b, q in spots:
        pairs.setdefault((a, b), []).append(tuple(map(float, q)))
    print("SURROUND flicker %s: %s" % ("FAIL" if pairs else "PASS", {k: (len(q), q[:3]) for k, q in pairs.items()}))
    assert not pairs


def export(path, meshes):
    """{name: (corners, triangles, colours, normals)} -> <path> with COLOR_0, marked as lit"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat = bpy.data.materials.new("vc")
    mat.use_nodes = True
    vc = mat.node_tree.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    mat.node_tree.links.new(vc.outputs["Color"], mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    for name, (v, f, c, n) in meshes.items():
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(p) for p in v], [], [tuple(map(int, q)) for q in f])
        me.update()
        me.polygons.foreach_set("use_smooth", [True] * len(f))
        ca = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
        me.color_attributes.active_color = ca
        me.color_attributes.render_color_index = 0
        rgb = np.clip(np.asarray(c, float) / 255, 0, 1)[np.asarray(f).reshape(-1)]
        ca.data.foreach_set("color", np.c_[rgb, np.ones(len(rgb))].ravel())
        me.materials.append(mat)
        me.normals_split_custom_set_from_vertices([tuple(q) for q in n])
        bpy.context.scene.collection.objects.link(bpy.data.objects.new(name, me))
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True, export_apply=True, export_normals=True,
                              export_texcoords=False, export_materials="EXPORT", export_vertex_color="ACTIVE")
    R.mark(path)


def row(meshes, **more):
    box = {n: (K.rbx(m[0]).min(0), K.rbx(m[0]).max(0)) for n, m in meshes.items()}
    lo, hi = np.min([b[0] for b in box.values()], 0), np.max([b[1] for b in box.values()], 0)
    r = lambda v, k=4: [round(float(q), k) for q in v]  # noqa: E731
    return {"objects": list(meshes), "tris": sum(len(m[1]) for m in meshes.values()), "tris_per_object": {n: len(m[1]) for n, m in meshes.items()},
            "centres": {n: r((a + b) / 2) for n, (a, b) in box.items()}, "stud": {n: False for n in meshes}, "glow_color": None,
            "origin": "the hub floor centre at the floor top: Roblox (0, 2, -30.74); front -Z", "uv": "none (vertex colours, lit)",
            "size": r(hi - lo, 2), "bbox_min": r(lo, 2), "bbox_max": r(hi, 2), **more}


def main():
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    L, falls = build_land()
    land = {}
    for i, (a, b) in enumerate(zip(WEDGES, WEDGES[1:])):
        name = "HubSurroundN" if b > 180 else "HubSurround%d" % (i + 1)
        land[name], n = wedge(L.rows, a, b)
        print("LAND %s: %d of %d blocks, %d triangles" % (name, n, len(L.rows), len(land[name][1])), flush=True)
    water = build_falls(falls)
    isles, isle_at = islets()
    kinds = tree_meshes()
    whole = BK.join(*land.values())
    stand = tree_of(whole)
    M = Marble()
    temple(M)
    statue(M)
    ruins(M, lambda x, z: stand.ray_cast(Vector(bl(x, 300, z)), Vector((0, 0, -1)))[0].z)
    marble = M.mesh()
    solid = BK.join(whole, water, marble, *isles)
    places = plant(tree_of(solid), kinds, isle_at)
    shade = [placed(kinds, p) for p in places]
    check(BK.join(solid, *shade))
    flicker([("land", *whole[:2]), ("falls", *water[:2])] + [("%s%d" % (it["paint"], i), v @ K.B.T, t) for i, (v, t, _, it) in enumerate(M.m.tris()) if len(t)]
            + [("islet%d" % i, *m[:2]) for i, m in enumerate(isles)] + [("%s%d" % (p[0], i), *m[:2]) for i, (p, m) in enumerate(zip(places, shade))])
    parts = {**land, "HubSurroundFar": BK.join(*isles), "HubSurroundFalls": water, "HubSurroundRuins": marble}
    most, had = 11.0, sum(len(m[1]) for m in land.values())
    while True:
        fine = {n: BK.split(m, most) if n in land else m for n, m in parts.items()}
        if sum(len(fine[n][1]) for n in land) <= max(LAND_TRIS, 1.02 * had) and max(len(m[1]) for m in fine.values()) < TRI_CAP:
            break
        most *= 1.12
        assert most < 400, {n: len(m[1]) for n, m in fine.items()}
    how = light(list(fine.values()), shade)
    done = {n: (v, f, np.clip(np.maximum(c, 60) * q, 0, 255), w) for (n, (v, f, c, w)), q in zip(fine.items(), how)}
    grown = sum(len(kinds[p[0]][1]) for p in places)
    total = sum(len(m[1]) for m in done.values()) + grown
    for n, m in [*done.items(), *kinds.items()]:
        print("   %-18s %6d tris" % (n, len(m[1])))
    print("SURROUND %d triangles: %d of land, falls and ruins (land %d before the light, edges up to %.0f), %d trees with %d; %d meshes, %d parts" % (
        total, total - grown, had, most, len(places), grown, len(done) + len(kinds), len(done) + len(places)))
    assert max(len(m[1]) for m in [*done.values(), *kinds.values()]) < TRI_CAP and total <= BUDGET, total
    export(os.path.join(OUT, "HubSurround.glb"), done)
    export(os.path.join(OUT, "HubSurroundTrees.glb"), kinds)
    with open(JSON, "w", encoding="utf-8") as f:
        json.dump({"HubSurround": row(done), "HubSurroundTrees": row(kinds, places=[list(p) for p in places])}, f, indent=1)


# ------------------------------------------------------------------------------------------------- pictures

LENS = {"launch": ((0, 11, -30), (0, 14, -200), 60), "spawn_back": ((0, 10.5, -40), (0, 6, 60), 44), "train_plot1": ((-22, 8, -2), (-31, 6, 20), 44), "from_plot8": ((112, 9, -60.5), (0, 5, -75), 44), "from_plot7": ((-108, 9, -48), (0, 8, -60), 50),
        "overview": ((0, 120, 140), (0, 0, -40), 44), "pad_east": ((0, 9, -70), (100, 12, -20), 50), "pad_west": ((0, 9, -70), (-100, 12, -20), 50), "above": ((0, 230, 330), (0, -10, -20), 50),
        "temple": ((-8, 14, 0), (-14, 36, 110), 36), "fall": ((30, 14, 0), (66, 32, 95), 40), "statue": ((-30, 14, -10), (-85, 32, 60), 34), "outside": ((330, 40, 330), (0, -10, 0), 50)}


def views(names, glb=None, folder=None, samples=24, size=(1280, 504)):
    """the hub of hub_pens.py as the game lights it, by the processor: the graphics card is Studio's; glb = another island without these trees"""
    real, folder = H.Hub.put, folder or QA
    rows = json.load(open(JSON, encoding="utf-8")) if glb is None else {}

    def put(self, path, pos, *a, **k):
        if "SculptPets" in path:
            return
        if not path.endswith("HubSurround.glb"):
            return real(self, path, pos, *a, **k)
        real(self, glb or os.path.join(OUT, "HubSurround.glb"), pos, *a, **k)
        for n, x, y, z, yaw, s in rows["HubSurroundTrees"]["places"] if rows else ():
            self.kept[n] = [o for o in self.load(os.path.join(OUT, "HubSurroundTrees.glb")) if o.name.split(".")[0] == n]
            real(self, n, (pos[0] + x, pos[1] + y, pos[2] + z), yaw, s)
    H.Hub.put = put
    H.hub(["PlotFence"] * 8, ["Workshop"] * 8, True, folder)
    sc = bpy.context.scene
    sc.cycles.device, sc.cycles.samples = "CPU", samples
    for n in names or LENS:
        eye, at, fov = LENS[n]
        K.shoot(os.path.join(folder, n + ".jpg"), eye, at, fov, size)


if __name__ == "__main__":
    if "only-views" not in ARGS:
        main()
    if "views" in ARGS or "only-views" in ARGS:
        views([a for a in ARGS if a in LENS])
