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

S, K = T.S, T.K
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
    g.put("StemG", (y > 3) & (y < 4.5) & sq(1.5))                        # the light of the gills on it
    g.put("Shelf", (y > 2.5) & (y < 3) & sq(2))
    gills(m, (0, 4.4, 0), 1.5, 3.5, 1, .32, 4)
    for lo, hi, k in ((4.5, 5.5, 4.5), (5.5, 6, 4), (6, 6.5, 3)):
        g.put("TintCap", (y > lo) & (y < hi) & sq(k))
    for cx, cz, k in ((-1.5, 1, 1), (1, -1.5, .5), (1.5, 1.5, .5), (3.5, 0, .5), (-3.5, -1, .5), (0, 3.5, .5), (-.5, -3.5, .5)):
        g.put("GlowSpots", g.top() & (y > 4.5) & (np.abs(g.X - cx) < k) & (np.abs(g.Z - cz) < k))
    for ax in (g.X, g.Z):                                                # and on the rim
        for s in (-1, 1):
            g.put("GlowSpots", (y > 4.5) & (y < 5.5) & (ax * s > 4) & (np.abs((g.Z if ax is g.X else g.X) - s) < .5) & g.solid)
    return m


for name, c in (("PetalD", (226, 98, 58)), ("PetalE", (240, 134, 56)), ("PetalM", (252, 172, 74)), ("PetalL", (255, 208, 112)), ("PetalT", (255, 238, 184)), ("BackD", (128, 172, 74)), ("BackL", (236, 206, 116)), ("Heart", (214, 150, 48)),
                ("HeartL", (248, 206, 92)), ("Thread", (255, 226, 150)), ("Stalk", (112, 158, 74)), ("StalkL", (164, 206, 96)), ("StemG", (255, 246, 186)), ("Blade", (86, 176, 70)), ("BladeL", (158, 226, 96))):
    F.tone(name, c)


@T.model
def GroveFlower():
    """what a blossom is made of, in units of a petal that is 14 long: the petal stands on 0 along +y, the side it shows when it is open looks to -z: orange at its
    foot, pale at its tip, with a rib, veins and an edge that curls back in steps; the green foot and the heart with its stamens sit on 0 and look along +y. The film
    sets six petals round them"""
    m = F.Set("GroveFlower", loose=True, grow=1.2)
    s = .5
    g = m.cubes(s, (-7, 0, -2), (7, 14.5, 3), "Petal")
    x, y, col = np.abs(g.X), g.Y, np.floor(np.abs(g.X))
    row = np.floor(y)
    wide = np.where(y < 7, 3 + .43 * row, 6.2 * np.sqrt(np.clip(1 - (np.maximum(row - 7, 0) / 7.6) ** 2.6, 0, 1)))
    back = s * ((x > wide - 1.1).astype(int) + (y > 12.4) + (y > 13.4))      # how far a place lies back: its edge and its tip curl away in steps
    on = (x < wide) & (g.Z > back - .5) & (g.Z < back + .5)
    d = y + .55 * col + 1.5 * (K.hash3(col.astype(int), np.where(g.X > 0, 1, 0), 0, 5) - .5)
    tones = ("PetalD", "PetalE", "PetalM", "PetalL", "PetalT")
    ends = (0, 3.6, 6.4, 9.6, 12.8, 99)
    for i, key in enumerate(tones):
        g.put(key, on & (d >= ends[i]) & (d < ends[i + 1]))
        g.put(tones[max(i - 1, 0)], on & (d >= ends[i]) & (d < ends[i + 1]) & (x > wide - .6) & (y > 3))      # its rim a tone darker
    for i in range(1, 5):                                                # veins: they climb outward in steps
        for y0, key in ((2.4 + 1.5 * i, "PetalE"), (5.6 + 1.5 * i, "PetalM")):
            g.put(key, on & (x > i) & (x < i + .5) & (y > y0) & (y < y0 + 2) & (x < wide - 1.1))
    rib = (x < np.where(y < 4.5, 1.5, np.where(y < 8.5, 1, .5))) & (g.Z < 0) & (g.Z > -1)      # the rib, in three steps
    for y0, y1, key in ((0, 3, "PetalD"), (3, 6, "PetalE"), (6, 9, "PetalM"), (9, 12, "PetalL")):
        g.put(key, rib & (y > y0) & (y < y1))
    skin = on & ~np.roll(on, -1, 2)                                      # what a bud shows: green at its foot
    g.put("BackL", skin)
    g.put("BackD", skin & (y < 5 + 2 * (col % 2) + 4 * (col < 1)))
    f = m.cubes(1, (-7, -5, -7), (7, 1, 7))
    x, z = np.abs(f.X), np.abs(f.Z)
    sq = lambda k: (np.maximum(x, z) < k) & (x + z < 1.5 * k)            # noqa: E731
    for lo, hi, k in ((-1, 1, 5), (-3, -1, 4), (-5, -3, 3)):
        f.put("TintFoot", (f.Y > lo) & (f.Y < hi) & sq(k))
    h = m.cubes(s, (-6, 0, -6), (6, 7, 6), "Heart")
    x, z = np.abs(h.X), np.abs(h.Z)
    seed = K.hash3(np.floor(h.X / 1).astype(int), np.floor(h.Z / 1).astype(int), 0, 6)
    for lo, hi, k in ((0, 1.5, 3.5), (1.5, 2.5, 2.5), (2.5, 3, 1.5)):
        dome = (h.Y > lo) & (h.Y < hi) & (np.maximum(x, z) < k) & (x + z < 1.5 * k)
        h.put("Heart", dome)
        h.put("HeartL", dome & (seed > .55))
    for i in range(9):                                                   # the stamens: threads that lean out, a grain of light on each
        a, out, high = math.tau * i / 9 + .3 * (i % 2), (3.4, 2.4, 4)[i % 3], (5.2, 6.2, 4.4)[i % 3]
        c, e = math.sin(a), math.cos(a)
        h.put("Thread", h.cap((c * 1.4, 1.5, e * 1.4), (c * out, high, e * out), .36), None)
        tip = h.box((c * out - .5, high - .5, e * out - .5), (c * out + .5, high + .6, e * out + .5))
        h.put("GlowGrain", tip)
    return m


@T.model
def GroveStalk():
    """the stalk of the small bud, 3.3 high and bent, thinner toward its head; two leaves folded along their middle vein"""
    m = F.Set("GroveStalk", grow=1.4)
    s = .11
    g = m.cubes(s, (-1.7, 0, -.8), (1.7, 3.4, .8))
    way = [np.array(p) for p in ((-.34, 0, .1), (-.2, .55, .06), (.02, 1.2, 0), (.12, 1.9, -.04), (.08, 2.6, -.02), (0, 3.3, 0))]
    thick = (.27, .2, .17, .15, .13, .12)
    for i, (a, b) in enumerate(zip(way, way[1:])):
        g.put("Stalk", g.cap(a, b, thick[i], thick[i + 1]))
    g.put("StalkL", g.has("Stalk") & (g.X - np.interp(g.Y, [p[1] for p in way], [p[0] for p in way]) < -.04))
    g.put("Moss", (np.hypot(g.X + .34, g.Z - .1) < .55 - .9 * g.Y))      # where it comes out of the moss
    for side, y0, long, key, light in ((1, 1.15, 1.25, "Blade", "BladeL"), (-1, 1.75, 1.05, "Blade", "BladeL")):
        x0 = np.interp(y0, [p[1] for p in way], [p[0] for p in way])
        u = side * (g.X - x0) / long
        half = .4 * np.sin(np.clip(u, 0, 1) ** .7 * math.pi) + .06
        rise = np.floor((y0 + long * (.6 * u - .46 * u ** 2.2)) / s) * s + s * np.floor(np.abs(g.Z) / s / 1.6)      # its two halves stand up from the vein
        on = (u > 0) & (u < 1) & (np.abs(g.Z) < half) & (g.Y > rise) & (g.Y < rise + 1.5 * s)
        g.put(key, on)
        g.put(light, on & (np.abs(g.Z) < s))
    return m


def gills(m, at, r0, r1, deep, wide, n):
    """the underside of a cap: plates that run from the stem to the rim, hanging lowest at the stem, bright there and darker outward; behind them a dark ground.
    at = the middle of the cap's underside, r0 and r1 = half the stem and half the cap, n = plates a side"""
    at = np.array(at, float)

    def add(rings, way, tone):
        q = S.loft(rings, 30)
        m.add(q if S._volume(q) > 0 else S.Solid(q.v, [k[::-1] for k in q.f], 30), "glow", part="GlowGills", up=tuple(way), tone=tone)
    for turn in range(4):
        out, side = np.array(((0, 0, 1), (1, 0, 0), (0, 0, -1), (-1, 0, 0))[turn], float), np.array(((1, 0, 0), (0, 0, -1), (-1, 0, 0), (0, 0, 1))[turn], float)
        add([[at + out * r + side * w * r - (0, h, 0) for w, h in ((-1, 0), (1, 0), (1, .16 * deep), (-1, .16 * deep))] for r in (r0 * .8, r1)], out, ((150,) * 3, (52,) * 3))
        ways = [(out, side * (-1 + (2 * i + 1) / n) * r0, side * (-1 + (2 * i + 1) / n) * (r1 - wide)) for i in range(n)]
        ways.append(((out + side) / math.sqrt(2), side * 0, side * 0))
        for i, (way, a, b) in enumerate(ways):
            far = r1 * (1.28 if i == n else .97)
            across = np.cross(way, (0, 1.0, 0)) * wide / 2
            add([[at + way * r + c + across * w - (0, h, 0) for w, h in ((-1, .1 * deep), (1, .1 * deep), (1, d), (-1, d))] for r, c, d in ((r0 * .9, a, deep), (far, b, deep * .3))], way, ((255,) * 3, (84,) * 3))


@T.model
def GroveGills():
    """the same for the large mushrooms of section 14's wall, whose own light is one flat square: this closes round it. In that wall's own frame; its places are those
    of TrunkWall in section_walls.py, whose x runs the other way"""
    m = F.Set("GroveGills", loose=True)
    for x, d, z, r, h in ((-105, 50, 122.5, 17.5, 30), (-15, 60, 87.5, 12.5, 20), (32.5, 57.5, 175, 15, 25), (110, 50, 132.5, 12.5, 20), (-42.5, 62.5, 15, 20, 35), (62.5, 67.5, 15, 10, 15)):
        gills(m, (-x, z + h - 150 - 1.9, 40 - d), 5, r - 3.4, 4.6, 1.5, 4)
        for s in (-1, 1):                                                # the sides of that square
            for size, at in (((.8, 2.2, 2 * r - 7), (s * (r - 3.8), 0, 0)), ((2 * r - 7, 2.2, .8), (0, 0, s * (r - 3.8)))):
                w, k, l = np.array(size) / 2
                m.add(S.loft([[(w, y, l), (w, y, -l), (-w, y, -l), (-w, y, l)] for y in (-k, k)], 30), "glow", at=(-x + at[0], z + h - 150 - 1, 40 - d + at[2]), part="GlowGills", tone=((60,) * 3, (60,) * 3))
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
