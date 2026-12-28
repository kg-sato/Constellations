"""wing_sets_grove (2026-12-25, in cubes since 2026-12-28): the clearing of the World Tree film (docs/SET_FILMS.md "14 World Tree", src/client/Cine/SetsGrove.luau)
in the look of section 14 (tools/art/film_kit.py): moss in studded plates round a pond, mushrooms in steps, the root he drops from, and the flower whose petals
are the great blossom and the small bud. The trunks with their moss, lanterns and mushrooms round it are section 14's own wall (TrunkWall), which the film clones.
    python tools/art/turn.py tools/art/wing_sets_grove.py [only=GroveShroom,...] [views]"""
import json
import math
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import film_kit as F  # noqa: E402
import setkit as T  # noqa: E402

K = T.K
F.section(14)
POND = (0.0, 14.5, 17.5, 11.0)                                           # its middle (x, z) and its half axes


def pond(x, z, more=0.0):
    """under 1 = in the pond, made `more` studs wider"""
    return np.hypot((x - POND[0]) / (POND[2] + more), (z - POND[1]) / (POND[3] + more))


@T.model
def GroveGround():
    """moss in plates of four greens, their tops at y = 0 where he walks, in terraces toward the trunks; a pond with a step round it, stones at its edge"""
    m = F.Set("GroveGround", studs=2, grow=1.5)
    n = 66
    g = m.cubes(1, (-n, -6, -n), (n, 9, n))
    x, z = g.X[:, 0, :], g.Z[:, 0, :]
    row = np.floor((z + n) / 11).astype(int)
    off = 15 * K.hash3(row, 1, 0, 4)
    p = K.hash3(np.floor((x + off) / 15).astype(int), row, 0, 6)
    far = np.hypot(x, z + 4)
    high = np.where(far < 30, -np.floor(1.35 * p), np.floor((far - 30) / 9 + 1.6 * p - .8))
    high = np.where((far < 21) & (z < 5), 0, high)                       # where he touches the bud, stands and leaps: level
    key = np.where(p < .3, "MossD", np.where(p < .62, "Moss", np.where(p < .85, "MossL", "Leaf"))).astype(object)
    q = pond(x, z)
    high[q < 1], key[q < 1] = -4, "Dark"
    edge = (q >= 1) & (pond(x, z, 2.5) < 1)
    high[edge] = -1
    key[edge] = np.where(K.hash3(np.floor(x / 3).astype(int), np.floor(z / 3).astype(int), 0, 8) < .5, "Stem", "CapD")[edge]
    F.land(g, high.astype(float), key)
    r = np.random.default_rng(7)
    for i in range(20):                                                  # stones on the edge of the water, tufts of leaves between the trunks
        a, k = math.tau * (i + r.uniform(-.3, .3)) / 20, int(r.integers(1, 3))
        cx, cz = math.floor(POND[0] + (POND[2] + 2) * math.sin(a)), math.floor(POND[1] + (POND[3] + 2) * math.cos(a))
        g.put(("CapD", "Cap", "Stem")[i % 3], g.box((cx - k, -2, cz - k), (cx + k, k - 1, cz + k)))
    for i in range(34):
        a, far = r.uniform(0, math.tau), r.uniform(34, 60)
        cx, cz, k = math.floor(far * math.sin(a)), math.floor(far * math.cos(a)) - 4, int(r.integers(2, 4))
        y = high[min(cx + n, 2 * n - 1), max(min(cz + n, 2 * n - 1), 0)]
        g.put(("LeafD", "Leaf", "MossD")[i % 3], g.box((cx - k, y, cz - k), (cx + k, y + k, cz + k)))
        g.put(("Leaf", "LeafL", "MossL")[i % 3], g.box((cx - k + 1, y + k, cz - k), (cx + k, y + k + 1, cz + k - 1)))
    return m


@T.model
def GroveWater():
    """the water, in the same steps as its shore; the film gives it its colour"""
    m = F.Set("GroveWater", loose=True, grow=1.0)
    g = m.cubes(1, (-19, -2, 2), (19, 0, 27), at=(0, -.3, 0))
    g.put("TintWater", (pond(g.X, g.Z) < 1) & (g.Y < -1))
    return m


@T.model
def GroveShroom():
    """a drum in steps, 6.4 to the flat of its cap. The cap takes the film's colour; the spots and the gills light up when it is struck"""
    m = F.Set("GroveShroom", loose=True)
    g = m.cubes(.5, (-5, -1, -5), (5, 7, 5), at=(0, -.1, 0))
    x, y, z = np.abs(g.X), g.Y, np.abs(g.Z)
    sq = lambda k: (np.maximum(x, z) < k) & (x + z < 1.6 * k)            # noqa: E731
    g.put("Stem", (y < 4.5) & sq(1.5) | (y < 1) & sq(2) | (y < 0) & sq(2.5))
    g.put("Shelf", (y > 2.5) & (y < 3) & sq(2))
    g.put("GlowGills", (y > 4) & (y < 4.5) & sq(3.5) & ~sq(1.5))
    for lo, hi, k in ((4.5, 5.5, 4.5), (5.5, 6, 4), (6, 6.5, 3)):
        g.put("TintCap", (y > lo) & (y < hi) & sq(k))
    for cx, cz, k in ((-1.5, 1, 1), (1, -1.5, .5), (1.5, 1.5, .5), (3.5, 0, .5), (-3.5, -1, .5), (0, 3.5, .5), (-.5, -3.5, .5)):
        g.put("GlowSpots", g.top() & (y > 4.5) & (np.abs(g.X - cx) < k) & (np.abs(g.Z - cz) < k))
    for ax in (g.X, g.Z):                                                # and on the rim
        for s in (-1, 1):
            g.put("GlowSpots", (y > 4.5) & (y < 5.5) & (ax * s > 4) & (np.abs((g.Z if ax is g.X else g.X) - s) < .5) & g.solid)
    return m


@T.model
def GroveFlower():
    """what a blossom is made of, in units of a petal that is 14 long: the petal stands on 0 along +y, the side it shows when it is open looks to -z; the green foot
    and the heart sit on 0 and look along +y. The film sets six petals round them"""
    m = F.Set("GroveFlower", loose=True)
    g = m.cubes(1, (-7, 0, -2), (7, 14, 2))
    q = (g.X / 6.2) ** 2 + (np.abs(g.Y - 7.6) / 6.8) ** 2.4
    plate = np.where(g.Y < 7, np.abs(g.X) < 2.4 + .56 * g.Y, q < 1) & (np.abs(g.X) < 6)
    g.put("TintPetal", plate & (g.Z > 0) & (g.Z < 1))
    inner = (np.abs(g.X) < 4.2 - .3 * np.maximum(g.Y - 9, 0)) & (g.Y > 1) & (g.Y < 12)
    g.put("TintPetal", plate & inner & (g.Z > -1) & (g.Z < 0))           # a second plate and a rib on it, none of it sunk in: a pit would lie in brown shade
    g.put("TintPetal", (np.abs(g.X) < 1) & (g.Y < 10) & (g.Z < -1))
    g.put("TintPetal", inner & (np.abs(g.X) < 2.2) & (g.Y < 11) & (g.Z > 1))
    f = m.cubes(1, (-7, -5, -7), (7, 1, 7))
    x, z = np.abs(f.X), np.abs(f.Z)
    sq = lambda k: (np.maximum(x, z) < k) & (x + z < 1.5 * k)            # noqa: E731
    for lo, hi, k in ((-1, 1, 5), (-3, -1, 4), (-5, -3, 3)):
        f.put("TintFoot", (f.Y > lo) & (f.Y < hi) & sq(k))
    h = m.cubes(1, (-5, 0, -5), (5, 3, 5))
    x, z = np.abs(h.X), np.abs(h.Z)
    for lo, hi, k in ((0, 2, 4), (2, 3, 2)):
        h.put("TintHeart", (h.Y > lo) & (h.Y < hi) & sq(k))
    return m


def front():
    """how far the front of section 14's wall stands out (z) over x = -130 .. 130 and y = -150 .. 150, in steps of 2.5; 20 where there is nothing"""
    b = open(os.path.join(K.ROOT, "assets", "models", "SectionWalls", "TrunkWall.glb"), "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])

    def read(i, kind):
        a = j["accessors"][i]
        return np.frombuffer(b, kind, a["count"] * (3 if a["type"] == "VEC3" else 1), 28 + n + j["bufferViews"][a["bufferView"]].get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, 3)
    p = j["meshes"][next(q for q in j["nodes"] if q["name"] == "TrunkWall")["mesh"]]["primitives"][0]
    v = read(p["attributes"]["POSITION"], np.float32) * (-1.0, 1.0, -1.0)
    t = read(p["indices"], np.uint16 if j["accessors"][p["indices"]]["componentType"] == 5123 else np.uint32)
    out = np.full((104, 120), 20.0)
    for a in v[t]:
        lo, hi = np.rint((a.min(0)[:2] + (130, 150)) / 2.5).astype(int), np.rint((a.max(0)[:2] + (130, 150)) / 2.5).astype(int)
        if np.ptp(a[:, 2]) < .01:
            q = out[lo[0]:hi[0], lo[1]:hi[1]]
            np.minimum(q, a[0, 2], out=q)
    return out


@T.model
def GroveVeins():
    """the gold that runs up the trunks: six lines of cubes on the front of section 14's wall, with that wall's own origin and size; GlowV1 .. GlowV12 = how high"""
    m = F.Set("GroveVeins", loose=True)
    s, deep = 2.5, front()
    g = m.cubes(s, (-130, -150, -45), (130, 60, 25))
    for x0, wide, turn in ((-75, 7, .4), (-100, 6, 2.1), (-20, 7, 1.2), (30, 7, 3.0), (84, 6, .9), (108, 5, 2.6)):
        for k in range(2, 80):
            y = -150 + s * k
            i = int((x0 + wide * math.sin(y / 23 + turn) + .45 * wide * math.sin(y / 9.5 + 2 * turn) + 130) / s)
            z = min(deep[i, k], 20)
            g.put("GlowV%d" % (k // 7 + 1), g.box((-130 + s * i, y, z - s), (-130 + s * (i + 1), y + s, z)))
    return m


@T.model
def GroveBough():
    """the root he drops from, 44 wide, from side to side, in steps; moss on its back and leaves under it"""
    m = F.Set("GroveBough")
    g = m.cubes(1, (-24, -5, -4), (24, 8, 4))
    mid = np.interp(g.X, (-24, -15, -6, 4, 13, 24), (3.4, 1.4, .3, .2, 1.6, 4.2))
    thick = np.interp(g.X, (-24, -6, 4, 24), (3, 2.2, 2.2, 3))
    y = g.Y - np.floor(mid) - .5
    on = np.maximum(np.abs(y), np.abs(g.Z)) < thick
    F.blocks(g, on, ("Bark", "BarkD", "BarkL"), 5, 3)
    g.put("BarkL", on & (np.abs(g.Z) > thick - 1) & (np.abs(y) < 1))
    for i in range(9):
        x0 = -22 + 5 * i
        g.put(("Moss", "MossL")[i % 2], (g.X > x0) & (g.X < x0 + 4) & (y > thick - .5) & (y < thick + .9) & (np.abs(g.Z) < thick))
        k, deep = 1 + i % 2, 2 + i % 3
        g.put(("Leaf", "LeafL", "LeafD")[i % 3], (np.abs(g.X - x0 - 2) < k) & (np.abs(g.Z) < k) & (y < -thick + .5) & (y > -thick - deep))
    return m


if __name__ == "__main__":
    T.run("Grove")
