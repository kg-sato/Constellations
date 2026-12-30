"""home_set (2026-12-28): the place of CALL THEM BACK! (Cine/SetsCallBack), one pack of setkit. The owner: "The map / setting looks really
weak and undetailed." Homecoming Hill: a shepherd's isle one flight from the hub, late in the afternoon. Since 28 December ("i dont want the looks to be
different") every model goes through film_kit: sharp cubes, steps and studs in the tones of section 1, the hub's own valley.
  HomeCourt  the round paved court he stands on, with its parapet, the pets' baskets, a bench
  HomeTree   the Bell Tree, the one big thing: two trunks grown into an arch that holds the bell, a door in its foot, lanterns in its crown
  HomeBell   the great bell; its origin is the point it hangs from
  HomeFar    the pasture they ran away to: gate, fence, pond and fall
  HomeWayA, HomeWayB  the four small isles, their bridges and the stair up to the court
  HomeLamps  the lantern row along the way; each lantern is a part of its own (Glow1 .. Glow5), so the film lights them one by one
  HomeSideA, HomeSideB, HomeSideC  three side isles the film sets several times, turned and scaled (SIDES); HomeHaze  a plain far isle (HAZE)
  HomeBird   a white bird with two wings that turn
The court, the tree, the pasture, the way and the lamps have the set's own 0, 0, 0 as their origin; `scene` shows all as the film sets them.
    "<blender.exe>" -b --factory-startup -t 3 -P tools/art/home_set.py -- [only=HomeCourt,...] [views] [scene]
scene = pictures from the film's own cameras, qa/lab/models/Home_scene_<n>.jpg (reads the last build).
Game axes and studs: +X right, +Y up, -Z front. The heights of the way are those of BANKS in the film."""
import math
import os
import pickle
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402

import blockkit as B  # noqa: E402
import film_figures as FF  # noqa: E402
import film_kit as F  # noqa: E402
import setkit as T  # noqa: E402

S, K = T.S, T.K
# the tones of section 1, whose valley is the hub's own land (docs/FILM_KIT.md): every model below comes out in cubes of them
F.section(1, turf=("GrassD", "Grass"), turf2=("Grass", "GrassL"), earth=("RockD", "Rock"), crag=("RockD", "Rock"), sand=("RockD", "Rock"), sand2=("RockD", "RockD"), cream=("Rock", "Cream"),
          water=("Water", "WaterL"), foam=("WaterL", "Foam"), crown=("GrassD", "Leaf"), crown2=("Leaf", "LeafL"), crown3=("LeafL", "LeafL"), coral="Coral")
for name, c in (("Bark", (126, 74, 50)), ("Wood", (172, 102, 64)), ("Hay", (240, 196, 110))):
    F.tone(name, c)
T.paint("timber", F.C["Bark"][1], F.C["Wood"][2])
T.paint("bole", F.C["Bark"][1], F.C["Wood"][2])
T.paint("boleS", *(tuple(.66 * v for v in F.C[k][i]) for k, i in (("Bark", 1), ("Wood", 2))))  # the trunk the evening sun lies on: in the other's tone it came out bleached
T.paint("hay", F.C["Hay"][1], F.C["Yellow"][2])
STEPS = 3  # in how many tones cubed() takes a paint from its foot to its head


def lawn(fn):
    """over a cubed model: the top of its turf in the hub's two greens, in squares of 4 studs"""
    def build():
        m = fn()
        foot, head = S.PAINT["turf"]["foot"], S.PAINT["turf"]["head"]
        turf = {"c%d_%d_%d" % tuple(int(a + (b - a) * (q + .5) / STEPS) for a, b in zip(foot, head)) for q in range(STEPS)}
        for c, _ in m.grids:
            g = c.g
            on = np.isin(g.a, [i for i, k in enumerate(g.keys) if k in turf])
            on[:, :-1] &= g.a[:, 1:] == 0
            check = (np.floor(g.X / 4) + np.floor(g.Z / 4)) % 2 == 0
            g.put("Grass", on & check)
            g.put("GrassL", on & ~check)
        return m
    build.__name__ = fn.__name__
    return build


BANKS = ((-150, -3, 17), (-111, -1, 9), (-83, 2, 9), (-55, -1, 9), (-27, 2, 9), (22, 0, 24, 7))  # as in the film: middle z, height, half length, the hump of the bridge to it
HUMP = 17  # a bridge rises by a quarter of its hump, as their leap did


def block(size, r=.24, taper=(1, 1)):
    return S.rbox(size, r * min(size), 1, taper)


def brick(size, bevel=.24, taper=(1, 1)):
    """the same for 44 triangles, for what there are many of"""
    w, h, d = size
    v, _, f = B._box((w, d, h), bevel * min(size), taper)
    return S.Solid(np.c_[v[:, 0], v[:, 2], -v[:, 1]], f, 50)


def slab(pts, thick, r=.4, steps=1, corner=1.6, fine=1):
    """an outline (x, z) lying flat, `thick` high about y 0"""
    return S.plate(S.rounded([(x, -z) for x, z in pts], corner, fine), thick, r, steps).at(rot=(-90, 0, 0))


def blob(cx, cz, rx, rz, seed, n=11, rough=.13):
    rnd = np.random.default_rng(abs(int(seed)))
    return [(cx + rx * k * math.cos(a), cz + rz * k * math.sin(a)) for a, k in ((math.tau * i / n + rnd.uniform(-.1, .1), 1 + rnd.uniform(-rough, rough)) for i in range(n))]


def rocks(m, cx, cz, wide, deep, tall, seed, top, levels=4):
    """the crag under an isle: rings of blocks that grow narrower downwards"""
    rnd = np.random.default_rng(abs(int(seed)))
    for k in range(levels):
        u = k / levels
        rx, rz, h = wide / 2 * (1 - u) ** .8, deep / 2 * (1 - u) ** .8, tall / levels
        n = max(3, round(6 * (1 - u) + 2))
        for i in range(n):
            a = math.tau * (i + .5 * (k % 2)) / n
            w = min(1.15 * max(rx, rz) * math.sin(math.pi / n) * 2, max(rx, rz)) * rnd.uniform(.95, 1.15)
            m.add(brick((w, h * 1.35, w * .9), .2, (1.16, 1.16)), "crag", at=(cx + math.cos(a) * max(rx - w * .42, 0), top - h * (k + .55), cz + math.sin(a) * max(rz - w * .42, 0)),
                  rot=(rnd.uniform(-5, 5), -math.degrees(a) + 90 + rnd.uniform(-9, 9), rnd.uniform(-5, 5)))
        m.add(brick((max(1.5 * rx, 2), h * 1.3, max(1.5 * rz, 2)), .2), "crag", at=(cx, top - h * (k + .6), cz))


def isle(m, cx, y, cz, rx, rz, seed, tall, levels=3, lumps=6, rough=.13, clear=False):
    """turf with a ragged edge that hangs over, a band of earth, the crag, and a stone or two that float beside it; its top at y"""
    rnd = np.random.default_rng(seed + 7)
    pts = blob(cx, cz, rx, rz, seed, rough=rough)
    m.add(slab(pts, 3.2, .9, 2), "turf", at=(0, y - 1.6, 0))
    m.add(slab([(cx + (x - cx) * .93, cz + (z - cz) * .93) for x, z in pts], 2.8, .5), "earth", at=(0, y - 4.3, 0))
    for i in range(lumps):
        a = math.tau * (i + rnd.uniform(-.3, .3)) / lumps
        w = rnd.uniform(.2, .34) * min(rx, rz)
        if clear and math.cos(a) < -.2:  # nothing on the lens's side
            continue
        m.add(brick((w, w * .8, w * .9), .26), "turf", at=(cx + rx * .95 * math.cos(a), y - .3 - rnd.uniform(0, .5) - w * .4, cz + rz * .95 * math.sin(a)), rot=(rnd.uniform(-6, 6), -math.degrees(a), rnd.uniform(-6, 6)))
    rocks(m, cx, cz, 1.75 * rx, 1.75 * rz, tall, seed, y - 5.4, levels)
    for i in range(2):
        a, w = rnd.uniform(0, math.tau), rnd.uniform(.1, .18) * rx
        m.add(brick((w, w * 1.3, w), .22, (1.2, 1.2)), "crag", at=(cx + rx * 1.12 * math.cos(a), y - tall * rnd.uniform(.3, .7), cz + rz * 1.12 * math.sin(a)), rot=(rnd.uniform(-12, 12), rnd.uniform(0, 90), 8))


def flowers(m, spots, seed, n=3):
    rnd = np.random.default_rng(abs(int(seed)))
    for x, y, z in spots:
        for j in range(n):
            dx, dz, h = rnd.uniform(-1.3, 1.3), rnd.uniform(-1.3, 1.3), rnd.uniform(.8, 1.7)
            m.add(brick((.3, h, .3), .1), "turf2", at=(x + dx, y + h / 2 - .1, z + dz))
            m.add(brick((1.1, .7, 1.1), .3), ("coral", "gold2", "cream")[(j + int(abs(x * 3))) % 3], at=(x + dx, y + h + .1, z + dz), rot=(rnd.uniform(-10, 10), rnd.uniform(0, 90), 0))


def tree(m, x, y, z, h, seed, lean=0.0, fine=False):
    """a trunk with a bend and a crown of blocks in three sizes; h = its height"""
    rnd = np.random.default_rng(abs(int(seed)))
    top = (x + lean, y + h * .66, z + lean * .4)
    m.add(S.tube([(x, y - .6, z), (x + lean * .25, y + h * .3, z), top], [h * .085, h * .065, h * .045], 7, power=3), "bole")
    c = np.array(top) + (0, h * .12, 0)
    for i, (dx, dy, dz, w, p) in enumerate(((0, 0, 0, .5, "crown"), (-.24, -.05, .1, .34, "crown2"), (.25, .02, -.08, .36, "crown"), (.03, .06, .26, .3, "crown"), (-.04, .04, -.26, .3, "crown2"), (-.06, .27, 0, .3, "crown2"),
                                         (-.2, .3, -.12, .15, "crown3"), (-.36, .1, -.1, .13, "crown3"), (.1, .42, .05, .12, "crown3"))):
        if i < 6 or fine:
            w *= h * rnd.uniform(.92, 1.1)
            (m.add(block((w, w * .74, w), .26), p, at=c + np.array((dx, dy, dz)) * h, rot=(rnd.uniform(-7, 7), rnd.uniform(0, 90), rnd.uniform(-7, 7))) if i < 6 and fine
             else m.add(brick((w, w * .74, w), .26), p, at=c + np.array((dx, dy, dz)) * h, rot=(rnd.uniform(-7, 7), rnd.uniform(0, 90), rnd.uniform(-7, 7))))


class Small:
    """a model whose additions go into its part Small: the small things, which come out in finer cubes (fine= of F.cubed)"""

    def __init__(self, m):
        self.m = m

    def add(self, solid, paint, *a, **k):
        k.setdefault("part", "Small")
        return self.m.add(solid, paint, *a, **k)


def fence(m, pts, y):
    """posts and two rails along (x, z) points"""
    for i, (x, z) in enumerate(pts):
        m.add(brick((.8, 3.1, .8), .2, (.8, .8)), "timber", at=(x, y + 1.4, z), rot=(0, 20 * i, 3))
        if i:
            a, b = np.array((pts[i - 1][0], 0, pts[i - 1][1])), np.array((x, 0, z))
            for h, lift in ((1.1, .12), (2.15, -.1)):
                m.add(S.tube([a + (0, y + h, 0), b + (0, y + h + lift, 0)], .2, 4, power=4), "timber")


def haystack(m, x, y, z, k=1.0):
    m.add(S.lathe([(0, 0), (2.6, 0), (2.9, .5), (2.7, 2), (1.9, 3.4), (.8, 4.2), (0, 4.4)], n=9), "hay", at=(x, y - .2, z), k=k)
    m.add(S.lathe([(0, 0), (2.2, 0), (2.3, .3), (0, .5)], n=9), "gold2", at=(x, y + 2.1 * k, z), k=k * 1.12)
    m.add(brick((.3, 1.5, .3), .2), "timber", at=(x, y + 4.7 * k, z), rot=(6, 0, 8), k=k)


def hut(m, x, y, z, turn, k=1.0, glow="GlowWin"):
    """a shepherd's hut: cream walls, a coral roof with a wide brim, a lit window"""
    R, o = S.turn(0, turn, 0), np.array((x, y, z))
    m.add(brick((5.4 * k, 3.6 * k, 4.6 * k), .1), "cream", at=o + (0, 1.7 * k, 0), rot=(0, turn, 0))
    m.add(brick((5.9 * k, .8 * k, 5.1 * k), .2), "sand2", at=o + (0, .2 * k, 0), rot=(0, turn, 0))
    gable = S.plate(S.rounded([(-3.6, 0), (3.6, 0), (.5, 3.3), (-.5, 3.3)], .3, 1), 6.2, .3, 1)
    m.add(gable.at(k=k), "coral", at=o + (0, 3.4 * k, 0), rot=(0, turn + 90, 0))
    m.add(brick((.9 * k, 1.9 * k, .9 * k), .2), "sand2", at=o + R @ (1.4 * k, 6 * k, -1 * k), rot=(0, turn, 0))
    m.add(brick((1.5 * k, 2.5 * k, .4 * k), .2), "timber", at=o + R @ (-1.1 * k, 1.5 * k, -2.3 * k), rot=(0, turn, 0))
    m.add(brick((1.3 * k, 1.2 * k, .4 * k), .2), "glow", at=o + R @ (1.3 * k, 2.2 * k, -2.25 * k), rot=(0, turn, 0), part=glow)


def fall(m, x, y, z, turn, wide, drop, seed):
    """water that comes over an edge at x, y, z and falls `drop`; turn = the way it runs out, 0 = to +Z"""
    rnd, R, o = np.random.default_rng(abs(int(seed))), S.turn(0, turn, 0), np.array((x, y, z))
    n = max(2, round(wide / 1.9))
    for i in range(n):
        dx, w = (i - (n - 1) / 2) * wide / n, rnd.uniform(.8, 1.0) * wide / n * .62
        path = [o + R @ p for p in ((dx, -.25, -4.5), (dx, .25, .2), (dx, -1.2, 2.3), (dx, -6, 3.2), (dx, -drop - .3 * i, 4))]
        m.add(S.tube(path, [w * .8, w, w, w * 1.05, w * 1.5], 6, .7, 70, up=tuple(R @ (0, 1, .4))), "foam" if i % 2 else "water")
    for i in range(3):
        m.add(S.ball((wide * .55, wide * .45, wide * .55), 8, 4, 2.4), "foam", at=o + R @ ((i - 1) * wide * .34, -drop + .4 * i, 4 + (i % 2) * wide * .2))


def lantern(m, at, glow, k=1.0):
    """a lantern that hangs with its ring at `at`: gold cap and foot, a core of light"""
    at = np.array(at, float)
    m.add(brick((1.5 * k, .5 * k, 1.5 * k), .3, (.7, .7)), "gold", at=at - (0, .45 * k, 0))
    m.add(S.rbox((1.15 * k, 1.5 * k, 1.15 * k), .3 * k), "glow", at=at - (0, 1.4 * k, 0), part=glow)
    m.add(brick((1.3 * k, .36 * k, 1.3 * k), .3), "gold", at=at - (0, 2.3 * k, 0))
    m.add(brick((.36 * k, .4 * k, .36 * k), .3), "gold2", at=at - (0, 2.65 * k, 0))


def way(z):
    """the height of the way at z, as the film's step(): flat on a bank, a hump between two"""
    for i, b in enumerate(BANKS):
        if z <= b[0] + b[2]:
            if z >= b[0] - b[2] or not i:
                return b[1]
            last = BANKS[i - 1]
            start = last[0] + last[2]
            u = (z - start) / (b[0] - b[2] - start)
            return last[1] + (b[1] - last[1]) * u + (b[3] if len(b) > 3 else HUMP) * u * (1 - u)
    return 0


def bridge(m, gap, kind, wide=13.0):
    """over the gap after bank number `gap`: its deck is the line their feet take. kind: plank, stone or stair"""
    a, b = BANKS[gap - 1], BANKS[gap]
    z0, z1 = a[0] + a[2], b[0] - b[2]
    zs = np.linspace(z0 - 1.2, z1 + 1.2, 13)
    top = [(z, way(min(max(z, z0), z1)) - (0 if z0 <= z <= z1 else .35)) for z in zs]  # its ends lie under the turf, not in its plane
    low = [(z, min(a[1], b[1]) - 2.6 + (b[3] if len(b) > 3 else HUMP) * .78 * u * (1 - u)) for z, u in ((z, (z - zs[0]) / (zs[-1] - zs[0])) for z in zs)]
    side = lambda pts, deep: S.plate([(-z, y) for z, y in pts], deep, .25, 1).at(rot=(0, 90, 0))  # noqa: E731  an outline (z, y) as a wall across x
    if kind == "plank":
        m = Small(m)
        for s in (-1, 1):
            m.add(side([(z, y - .5) for z, y in top] + [(z, y - 1.5) for z, y in top[::-1]], .9), "bole", at=(s * (wide / 2 - 1.6), 0, 0))
        n = 13
        for i in range(n):
            z = z0 + (z1 - z0) * (i + .5) / n
            slope = (way(z + .3) - way(z - .3)) / .6
            m.add(brick((wide + (.5 if i % 3 == 0 else 0), .5, (z1 - z0) / n * .86), .2), "timber" if i % 2 else "bole", at=(.15 * math.sin(i * 2.4), way(z) - .25, z), rot=(-math.degrees(math.atan(slope)), 1.5 * math.sin(i * 1.7), 0))
        for s in (-1, 1):
            for z in (z0 - .6, z1 + .6):
                m.add(brick((1.1, 2.6, 1.1), .2, (.8, .8)), "bole", at=(s * (wide / 2 + .3), way(z) + .5, z), rot=(0, 0, -4 * s))
                m.add(brick((1.3, .4, 1.3), .3), "gold", at=(s * (wide / 2 + .36), way(z) + 1.9, z))
        return
    m.add(side(top + low[::-1], wide - 1.2), "sand" if kind == "stone" else "sand2")
    for s in (-1, 1) if kind == "stone" else ():  # a kerb each side, and the stones of the arch that stand out of its face; none on the stair: in cubes they stood before the pets in the last picture
        m.add(side([(z, y + .55) for z, y in top] + [(z, y - 1.0) for z, y in top[::-1]], 1.0), "sand2" if kind == "stone" else "sand", at=(s * (wide / 2 - .5), 0, 0))
        for i in range(1, 12, 2):
            z, y = low[i]
            m.add(brick((.7, 1.5, 1.7), .2), "cream" if i == 5 else "sand2", at=(s * (wide / 2 - .25), y + .55, z), rot=(-math.degrees(math.atan((low[i + 1][1] - low[i - 1][1]) / (low[i + 1][0] - low[i - 1][0]))), 0, 0))
        for z in (z0 - .4, z1 + .4)[:0 if kind == "stair" else 2]:  # none on the stair: they stood before the pets' feet in the last picture
            m.add(brick((1.7, 2.4, 1.7), .16), "sand", at=(s * (wide / 2 - .5), way(z) + .7, z))
            m.add(brick((2.0, .5, 2.0), .3), "gold", at=(s * (wide / 2 - .5), way(z) + 2.1, z))
    if kind == "stair":
        n = 12
        for i in range(n):
            z = z0 + (z1 - z0) * (i + .5) / n
            m.add(brick((wide - 2.2, .7, (z1 - z0) / n * 1.02), .14), "cream" if i % 2 else "sand", at=(0, way(z) - .33, z))


# ---------------------------------------------------------------------------------------------------------------- the court

CZ, CR = 22.0, 25.0  # the court's middle and its radius; he stands at 0, 0, 0 on its brink
LINE = ((-23.4, 9.6, 16.4), (-21.9, 10.6, 25.8))  # the washing line, as in the film


def ring(t, r):
    """a place on a circle round the court's middle; t in degrees, 0 = behind him (+Z), 180 = the brink before him"""
    return r * math.sin(math.radians(t)), CZ + r * math.cos(math.radians(t))


@T.model
@F.cubed(1, fine={"Small": .5}, keep=("Sway",), studs=4, grow=1.0)
def HomeCourt():
    m = T.Set("HomeCourt", grow=1.06, reach=22)
    rnd = np.random.default_rng(11)
    c = (0, 0, CZ)
    m.add(S.lathe([(0, -5), (24.2, -5), (25, -4.4), (25, -.9), (24.5, -.42), (0, -.42)], n=40), "sand2", at=c)
    m.add(S.lathe([(0, -9), (22.6, -9), (23.3, -8.4), (23.3, -4.6), (0, -4.6)], n=32), "earth", at=c)
    for i in range(32):  # the kerb: single stones, none as high as the next
        t = 360 * (i + .5) / 32
        x, z = ring(t, 23.85)
        m.add(brick((4.4, 1.0, 2.2), .2), "cream", at=(x, -.5 - rnd.uniform(0, .1), z), rot=(0, t, 0))
    gone = ()
    for k, (r0, r1, n) in enumerate(((5.7, 11.0, 9), (11.3, 16.8, 14), (17.1, 22.6, 20))):
        for i in range(n):
            a0, a1 = 360 * i / n + 20 * k, 360 * (i + 1) / n + 20 * k
            gap = math.degrees(.16 / r0)
            am = (a0 + a1) / 2
            x, z = ring(am, (r0 + r1) / 2)
            if (k, i) in gone:
                m.add(brick((r1 - r0 - .6, .6, r1 - r0 - .8), .3), "turf", at=(x, -.36, z), rot=(0, am, 0))
                continue
            pts = [ring(a0 + gap, r0), ring(a1 - gap, r0), ring(a1 - gap * r0 / r1, r1), ring(am, r1), ring(a0 + gap * r0 / r1, r1)]
            m.add(slab(pts, .5, .12, 1, .3), "sand", at=(0, -.25 - rnd.uniform(0, .13), 0))
    m.add(S.lathe([(0, -.5), (5.3, -.5), (5.3, -.3), (5.15, -.2), (0, -.2)], n=28), "cream", at=c)
    m.add(S.lathe([(0, -.6), (4.2, -.6), (4.2, -.2), (4.05, -.14), (0, -.14)], n=28), "gold", at=c)
    m.add(S.lathe([(0, -.7), (3.6, -.7), (3.6, -.14), (3.5, -.08), (0, -.08)], n=28), "sand", at=c)
    m.add(S.lathe([(0, -.8), (1.3, -.8), (1.3, -.08), (1.15, -.02), (0, -.02)], n=14), "gold2", at=c)
    for i in range(24):  # the parapet behind him, a post every third stone
        t = -103.5 + 9 * i
        x, z = ring(t, 24.1)
        if i % 3 == 0:
            m.add(brick((1.9, 3.2, 1.9), .14), "sand", at=(x, 1.3, z), rot=(0, t, 0))
            m.add(brick((2.3, .6, 2.3), .3), "cream", at=(x, 3.1, z), rot=(0, t, 0))
            m.add(brick((1.0, .7, 1.0), .3), "gold", at=(x, 3.7, z), rot=(0, t, 0))
        else:
            m.add(brick((3.5, 1.5 + .12 * (i % 2), 1.3), .14), "sand2" if i % 2 else "sand", at=(x, .6, z), rot=(0, t, 0))
            m.add(brick((3.8, .45, 1.7), .3), "cream", at=(x, 1.58 + .12 * (i % 2), z), rot=(0, t, 0))
    rocks(m, 0, CZ, 43, 43, 38, 3, -8.6, 3)
    for t, w in ((-80, 6.5), (75, 6), (20, 7), (-25, 5.5)):  # turf hangs over the rim behind him
        x, z = ring(t, 25.3)
        m.add(brick((w, 2.2, w * .7), .3), "turf", at=(x, -1.9, z), rot=(4, t, 0))
        m.add(brick((w * .5, 1.6, w * .4), .3), "turf", at=(ring(t + 7, 25.6)[0], -3.4, ring(t + 7, 25.6)[1]), rot=(0, t, 6))
    for i, (t, long) in enumerate(((-160, 9), (165, 7), (-100, 11), (95, 8), (40, 10), (-35, 7))):  # roots hang from under it
        x, z = ring(t, 20)
        m.add(S.tube([(x, -8, z), (x * 1.04, -8 - long * .5, z + 1), (x * 1.0, -8 - long, z - .6)], [.7, .5, .2], 5), "bole")
    fall(m, *ring(118, 23.6)[:1], -3.2, ring(118, 23.6)[1], 118, 3.4, 62, 5)
    m.add(brick((4.6, 1.4, 2.4), .2), "sand", at=(ring(118, 24.4)[0], -2.4, ring(118, 24.4)[1]), rot=(0, 118, 0))
    # a washing line from a parapet post to the trunk; its cloths are a part of their own (Sway), which the film swings about the line
    m.add(brick((.6, 6.4, .6), .2, (.8, .8)), "timber", at=(LINE[0][0], 6.6, LINE[0][2]))
    m.add(S.tube([LINE[0], LINE[1]], .12, 4), "cream")
    for i, (u, w, h, p) in enumerate(((.16, 2.0, 3.0, "cream"), (.36, 1.7, 2.3, "coral"), (.56, 2.2, 3.3, "cream"), (.78, 1.6, 2.5, "gold2"))):
        at = np.array(LINE[0]) + (np.array(LINE[1]) - LINE[0]) * u
        m.add(brick((.22, h, w), .2), p, at=at - (0, h / 2 + .05, 0), rot=(0, -8, 0), part="Sway", keep=True)
    # under the tree: a basket for each of the three, a bench
    d = Small(m)
    for x, z, p in ((-7.2, 40.6, "coral"), (0, 42.6, "cream"), (7.2, 40.6, "coral")):
        d.add(S.lathe([(0, 0), (1.9, 0), (2.4, .5), (2.5, 1.3), (2.2, 1.5), (1.9, 1.0), (0, .8)], n=10), "hay", at=(x, -.05, z))
        d.add(S.lathe([(0, .6), (1.8, .7), (1.7, 1.15), (0, 1.35)], n=10), p, at=(x, 0, z))
        d.add(S.lathe([(0, 0), (.6, 0), (.8, .45), (0, .35)], n=8), "gold", at=(x + 2.9, -.02, z - 1.5))
    for x in (-15.6, -12):
        d.add(brick((.7, 1.5, 2.0), .2), "timber", at=(x, .7, 37.2), rot=(0, 28, 0))
    d.add(brick((5.6, .5, 2.3), .25), "bole", at=(-13.8, 1.65, 37.2), rot=(0, 28, 0))
    return m


# ---------------------------------------------------------------------------------------------------------------- the Bell Tree

TZ = 30.0  # where the tree stands and the bell hangs


@T.model
@F.cubed(1.5, fine={"Small": .5}, grow=1.0)
def HomeTree():
    m = T.Set("HomeTree", grow=1.1, reach=30)
    rnd = np.random.default_rng(23)
    for s in (1, -1):
        path = [S.bezier(((19 * s, -1.5, TZ), (24 * s, 16, TZ + 1), (20 * s, 34, TZ), (2 * s, 44, TZ)), t) for t in np.linspace(0, 1, 9)]
        m.add(S.tube(path, [5.0, 4.5, 4.2, 3.9, 3.7, 3.6, 3.6, 3.7, 3.9], 10, power=3), "bole" if s > 0 else "boleS")
        for i, (dx, dz, long, r) in enumerate(((-3, -9, 11, 1.7), (5, -6, 9, 1.4), (6, 5, 10, 1.6), (-5, 7, 8, 1.3))):  # roots over the floor
            x0 = 19 * s
            m.add(S.tube([(x0 + s * dx * .3, 2.2, TZ + dz * .3), (x0 + s * dx * .8, .7, TZ + dz * .75), (x0 + s * dx * 1.5, .2, TZ + dz * 1.3), (x0 + s * dx * (1.5 + long * .1), -.5, TZ + dz * (1.3 + long * .06))],
                         [r, r * .8, r * .55, r * .25], 6, power=3), "bole" if s > 0 else "boleS")
    m.add(S.tube([(0, 42, TZ), (-1.5, 50, TZ + 1), (1, 58, TZ)], [5.2, 4.2, 3.2], 10, power=3), "bole")
    # the beam the bell hangs from, through both trunks
    m.add(block((44, 2.7, 3.1), .2), "timber", at=(0, 32.7, TZ))
    for s in (1, -1):
        m.add(block((1.6, 3.5, 3.9), .22), "gold", at=(22.4 * s, 32.7, TZ))
        m.add(brick((1.0, 3.1, 3.5), .22), "gold2", at=(6.5 * s, 32.7, TZ))
        m.add(S.tube([(3 * s, 31.6, TZ), (9 * s, 27.6, TZ), (15.5 * s, 31.8, TZ)], .28, 5), "cream")  # a rope swag under the beam
    m.add(block((4.4, 3.5, 4.2), .2), "gold", at=(0, 32.7, TZ))
    # branches and the crown: large, middle and small blocks
    ends = ((-27, 55, TZ - 3), (27, 54, TZ + 2), (-15, 65, TZ + 6), (15, 66, TZ - 5), (0, 70, TZ + 3), (-34, 47, TZ + 5), (34, 47, TZ - 4))
    for x, y, z in ends:
        m.add(S.tube([(0, 52 if abs(x) > 20 else 57, TZ), (x * .55, y - 3, (z + TZ) / 2), (x, y, z)], [2.6, 1.8, 1.0], 7, power=3), "bole")
    big = [(-27, 58, TZ - 3, 19), (27, 57, TZ + 2, 20), (-13, 68, TZ + 6, 21), (14, 69, TZ - 4, 20), (0, 75, TZ + 2, 18), (-37, 50, TZ + 5, 15), (37, 50, TZ - 3, 15), (0, 61, TZ - 9, 17), (-2, 60, TZ + 12, 17),
           (-22, 63, TZ + 13, 15), (23, 62, TZ - 13, 15), (-20, 52, TZ - 12, 13), (21, 52, TZ + 13, 13)]
    for i, (x, y, z, w) in enumerate(big):
        m.add(block((w, w * .7, w * .92), .26), "crown" if i % 3 else "crown2", at=(x, y, z), rot=(rnd.uniform(-6, 6), rnd.uniform(0, 90), rnd.uniform(-6, 6)))
    for i in range(30):  # the leaves on them: the sun's side (-X, -Z) is the light one
        x, y, z, w = big[i % len(big)]
        d = np.array((rnd.uniform(-1, .7), rnd.uniform(-.1, 1), rnd.uniform(-1, .7)))
        d /= np.linalg.norm(d)
        k = rnd.uniform(3.4, 5.4) if i % 2 else rnd.uniform(6.5, 9)
        sunny = d[0] + d[2] < -.5 or d[1] > .8
        m.add(brick((k, k * .72, k), .28), "crown3" if sunny and i % 2 else "crown2" if sunny or i % 3 == 0 else "crown", at=np.array((x, y, z)) + d * w * np.array((.52, .4, .5)), rot=(rnd.uniform(-9, 9), rnd.uniform(0, 90), rnd.uniform(-9, 9)))
    # lanterns hang in it
    for i, (x, top, low, z) in enumerate(((-30, 46, 30, TZ - 5), (-23.5, 50, 36, TZ - 9), (-12, 54, 39, TZ - 8), (12, 54, 40, TZ - 9), (24, 50, 35, TZ - 8), (31, 46, 29, TZ - 3), (-29, 45, 27, TZ + 8), (28, 45, 31, TZ + 9),
                                           (-10.5, 31.5, 26.5, TZ), (10.5, 31.5, 26.5, TZ))):
        m.add(brick((.2, top - low, .2), .2), "cream", at=(x, (top + low) / 2, z))
        lantern(Small(m), (x, low, z), "GlowLamps", 1.25 if top > 40 else 1.0)
    # the door in its foot, and the window over it: somebody lives here
    d, dx, dz = Small(m), -20.4, TZ - 4.75
    d.add(S.plate(S.rounded([(-1.5, 0), (1.5, 0), (1.5, 3.2), (0, 4.6), (-1.5, 3.2)], .5, 2), .8, .2, 1), "coral", at=(dx, 0, dz), rot=(-6, 6, 0))
    d.add(S.plate(S.rounded([(-1.9, 0), (1.9, 0), (1.9, 3.4), (0, 5.1), (-1.9, 3.4)], .5, 2), .5, .2, 1), "cream", at=(dx, 0, dz + .3), rot=(-6, 6, 0))
    d.add(brick((.4, .4, .4), .3), "gold", at=(dx - .8, 2.1, dz - .55))
    d.add(brick((4.6, .5, 2.2), .25), "sand", at=(dx, .15, dz - .9), rot=(0, 6, 0))
    d.add(brick((3.2, .45, 1.6), .25), "cream", at=(dx, .5, dz - .5), rot=(0, 6, 0))
    d.add(S.lathe([(0, -.3), (1.15, -.3), (1.15, .3), (0, .3)], n=10).at(rot=(90, 0, 0)), "cream", at=(dx + .9, 8.6, dz + .35), rot=(-12, 8, 0))
    d.add(S.lathe([(0, -.3), (.8, -.3), (.8, .3), (0, .3)], n=10).at(rot=(90, 0, 0)), "glow", at=(dx + .9, 8.6, dz + .1), rot=(-12, 8, 0), part="GlowLamps")
    d.add(brick((3.4, .4, 1.5), .3), "coral", at=(dx, 5.6, dz - .6), rot=(-20, 6, 0))
    return m


@T.model
@F.cubed(.4, grow=1.0)
def HomeBell():
    """the great bell; origin: the point it hangs from, so that it swings about it"""
    m = T.Set("HomeBell", grow=1.5, reach=10)
    # one smooth curve from a wide rim over the waist to a round shoulder, so that fine steps read as a bell; one band, a round clapper
    m.add(S.lathe([(0, -14.8), (7.2, -14.8), (7.8, -14.4), (7.6, -13.6), (6.5, -12.2), (5.8, -10), (5.4, -7.6), (4.9, -5.6), (3.9, -4.1), (2.4, -3.3), (0, -3)], n=24), "gold")
    m.add(S.lathe([(0, -14.8), (8.2, -14.8), (8.2, -13.9), (0, -13.9)], n=24), "gold2")
    m.add(S.lathe([(0, -9.6), (6.1, -9.6), (6.1, -8.6), (0, -8.6)], n=24), "amber")
    m.add(S.rbox((2.8, 2.6, 2.8), .4), "gold2", at=(0, -2.2, 0))
    m.add(brick((1.2, 2.4, 1.2), .2), "amber", at=(0, -.2, 0))
    m.add(S.ball((3.2, 3.2, 3.2), 10, 6), "amber", at=(0, -15.9, 0))
    return m


# ---------------------------------------------------------------------------------------------------------------- the way

@T.model
@lawn
@F.cubed(1, fine={"Small": .5}, studs=4, grow=1.0)
def HomeFar():
    """the pasture they ran away to: its middle at 0, -3, -150. The gate out, a fence, a great tree, a pond that runs over the near edge"""
    m = T.Set("HomeFar", grow=1.06, reach=24)
    y, z0 = -3.0, -150.0
    isle(m, 0, y, z0, 31, 23.5, 21, 44, 3, 9, .1)
    d = Small(m)
    for s in (1, -1):  # the gate: stone posts, a timber head, both leaves open
        x = 8.5 * s
        d.add(brick((4.6, 1.6, 4.6), .2), "sand2", at=(x, y + .6, z0 - 14))
        for k in range(4):
            d.add(brick((3.5 - .15 * k, 3.4, 3.5 - .15 * k), .14), "sand" if k % 2 == 0 else "cream", at=(x, y + 3 + 3.3 * k, z0 - 14), rot=(0, 5 * k * s, 0))
        d.add(brick((4.2, .9, 4.2), .3), "gold", at=(x, y + 14.9, z0 - 14))
        d.add(brick((2.6, 1.8, 2.6), .3, (.6, .6)), "cream", at=(x, y + 16.2, z0 - 14))
        leaf = S.plate(S.rounded([(0, 0), (6.6, 0), (6.6, 7.4), (0, 9.4)], .4, 1), .6, .2, 1)
        leaf = leaf if s > 0 else leaf.mirror()
        d.add(leaf, "timber", at=(x - 1.2 * s, y + .5, z0 - 15.6), rot=(0, 112 * s, 0))
        for h in (2.2, 6.2):
            d.add(brick((6.2, .8, .9), .25), "bole", at=(x - 1.2 * s - 3.3 * s * math.cos(math.radians(112)), y + .5 + h, z0 - 15.6 - 3.3 * math.sin(math.radians(112)) - .1), rot=(0, 112 * s, 0))
    xs = np.linspace(-13, 13, 9)
    d.add(S.plate([(x, 14.2 + .012 * x * x) for x in xs] + [(x * 1.03, 16.6 + .016 * x * x) for x in xs[::-1]], 3.2, .5, 1), "timber", at=(0, y, z0 - 14))
    lantern(Small(m), (0, y + 14.3, z0 - 14), "GlowGate", 1.3)
    fence(Small(m), [(10.6, z0 - 14.5), (15, z0 - 15.6), (19.6, z0 - 14.6), (23.6, z0 - 11.6), (26.6, z0 - 7.4), (28.2, z0 - 2.6)], y)
    fence(Small(m), [(-10.6, z0 - 14.5), (-15, z0 - 16), (-19.8, z0 - 15.2), (-24, z0 - 12.2), (-27, z0 - 7.6), (-28.6, z0 - 2.4), (-28.4, z0 + 3)], y)
    rnd = np.random.default_rng(5)
    for i in range(9):  # the worn path to the gate
        z = z0 + 16 - 3.4 * i
        m.add(slab(blob(rnd.uniform(-1.2, 1.2), z, rnd.uniform(1.6, 2.3), 1.35, i, 6, .1), .5, .15, 1, .5), "sand", at=(0, y - .1, 0))
    tree(m, -19.5, y, z0 - 4, 24, 4, 2.5, True)
    tree(m, 22, y, z0 - 8.5, 13, 9, -1)
    # the pond, stones round it, and the fall over the near edge
    m.add(slab(blob(17.5, z0 + 12, 7.4, 6.2, 2, 9, .1), .6, .2, 1, 1.5), "water", at=(0, y - .12, 0))
    m.add(slab(blob(16.6, z0 + 11.4, 4.6, 3.6, 3, 8, .1), .6, .2, 1, 1.2), "foam", at=(0, y - .04, 0))
    fall(m, 18, y - .5, z0 + 20.6, 0, 8, 58, 6)
    haystack(Small(m), -11, y, z0 + 9.5, 1.25)
    flowers(m, [(7.6, y, z0 + 14.4), (9.6, y, z0 + 16.2), (6, y, z0 + 17)], 9)  # the one group of flowers, by the pond
    return m


def small(m, n, seed):
    """one of the four small isles of the way: wide to +X, where the lantern stands; low on the lens's side"""
    z, y, _ = BANKS[n]
    isle(m, 3.5, y, z, 18.5, 12.6, seed, 24, 2, 6, .08, True)
    return y, z


@T.model
@lawn
@F.cubed(1, fine={"Small": .5}, studs=4, grow=1.0)
def HomeWayA():
    m = T.Set("HomeWayA", grow=1.06, reach=18)
    y, z = small(m, 1, 31)
    tree(m, 16.6, y, z + 6.5, 12, 6, 1.2)
    y, z = small(m, 2, 32)
    bridge(m, 1, "plank")
    bridge(m, 2, "stone")
    bridge(m, 3, "stone")
    return m


@T.model
@lawn
@F.cubed(1, fine={"Small": .5}, studs=4, grow=1.0)
def HomeWayB():
    m = T.Set("HomeWayB", grow=1.06, reach=18)
    y, z = small(m, 3, 33)
    haystack(Small(m), 14.4, y, z + 6.8, 1.0)
    tree(m, 18.4, y, z - 6.6, 10, 7, -.8)
    y, z = small(m, 4, 34)
    # a well under its own small roof
    d = Small(m)
    d.add(S.lathe([(0, 0), (2.5, 0), (2.7, .4), (2.7, 2.2), (2.3, 2.4), (1.9, 1.5), (0, 1.4)], n=10), "sand", at=(15, y - .1, z + 5.6))
    d.add(S.lathe([(0, 1.2), (1.9, 1.2), (1.9, 1.7), (0, 1.7)], n=10), "water", at=(15, y, z + 5.6))
    for s in (-1, 1):
        d.add(brick((.6, 5.6, .6), .2), "timber", at=(15 + 2.3 * s, y + 2.8, z + 5.6))
    d.add(S.plate(S.rounded([(-3.6, 0), (3.6, 0), (.4, 2.4), (-.4, 2.4)], .3, 1), 4.4, .3, 1), "coral", at=(15, y + 5.4, z + 5.6))
    d.add(brick((.3, 2.2, .3), .2), "cream", at=(15, y + 4.4, z + 5.6))
    d.add(S.lathe([(0, 0), (.55, 0), (.7, .9), (0, .9)], n=8), "timber", at=(15, y + 2.6, z + 5.6))
    bridge(m, 4, "stone")
    bridge(m, 5, "stair", 15.0)
    return m


LAMPS = [(11.5, -3, -136.5)] + [(17.2, BANKS[i][1], BANKS[i][0] + (2.5 if i % 2 else -1.5)) for i in (1, 2, 3, 4)]  # where a crook post stands


@T.model
@F.cubed(.4, grow=1.0)
def HomeLamps():
    """the lantern row: five crook posts, all on the far side of the way from the lens"""
    m = T.Set("HomeLamps", loose=True, grow=1.3, reach=8)
    for i, (x, y, z) in enumerate(LAMPS):
        h = 9.5 + .8 * (i % 2)
        m.add(S.tube([(x, y - .6, z), (x + .2, y + h * .55, z), (x - .3, y + h, z), (x - 1.6, y + h + 1.0, z), (x - 2.9, y + h + .3, z), (x - 3.1, y + h - .5, z)], [.42, .36, .3, .27, .24, .22], 6), "timber")
        m.add(brick((1.7, .9, 1.7), .25), "sand2", at=(x, y + .25, z))
        m.add(S.hoop([(.38, -.25), (.62, -.25), (.62, .25), (.38, .25)], 8).at(rot=(90, 0, 0)), "gold", at=(x + .15, y + 4.2, z))
        lantern(m, (x - 3.1, y + h - .5, z), f"Glow{i + 1}", 1.15)
    return m


# ---------------------------------------------------------------------------------------------------------------- the isles round it

R0 = 22.0  # a side isle's half width; its fall, if it has one, runs out over the edge at +Z
FALL = (3.0, -.6, R0 * .6)


def side_isle(name, seed):
    m = T.Set(name, grow=1.05, reach=16)
    isle(m, 0, 0, 0, R0, R0 * .76, seed, R0 * 1.6, 2, 5)
    return m


@T.model
@lawn
@F.cubed(2, fine={"Small": .75}, studs=4, grow=1.0)
def HomeSideA():
    """a side isle: a great tree, a hut with a lit window and a smoking chimney (its top: 10.96, 9.8, -5.4), a fall"""
    m = side_isle("HomeSideA", 61)
    tree(m, -7, 0, -1, 25, 3, 1.5)
    hut(Small(m), 9, 0, -4, 0, 1.4)
    fall(m, *FALL, 0, 6, 55, 4)
    return m


@T.model
@lawn
@F.cubed(2, fine={"Small": .75}, studs=4, grow=1.0)
def HomeSideB():
    """a side isle: two trees, hay"""
    m = side_isle("HomeSideB", 62)
    tree(m, 9, 0, -6, 15, 5, -1)
    tree(m, -14, 0, -6, 10, 6, .6)
    haystack(Small(m), 7, 0, 7, 1.3)
    return m


@T.model
@lawn
@F.cubed(2, fine={"Small": .75}, studs=4, grow=1.0)
def HomeSideC():
    """a side isle: a larger hut, a tree, a fence, a fall"""
    m = side_isle("HomeSideC", 63)
    hut(Small(m), -7, 0, -1, 20, 1.7)
    tree(m, 10, 0, -5, 17, 8, -1.4)
    fall(m, *FALL, 0, 6, 55, 9)
    return m


@T.model
def HomeHaze():
    """an isle of the far distance, in the film's two colours of haze: TintHaze = its rock, in broken steps that go dark and narrow to the foot,
    TintTop = its meadow with a lit edge, and three trees"""
    m = F.Set("HomeHaze", grow=1.0, reach=12)
    g = m.cubes(2, (-36, -50, -28), (36, 26, 28))
    X, Y, Z = g.X, g.Y, g.Z
    lump = K.hash3(np.floor(X / 6).astype(int), np.floor(Y / 6).astype(int), np.floor(Z / 6).astype(int), 3)
    q = np.hypot(X / 31, Z / 23) + .1 * (lump - .5)
    down = np.floor(-Y / 6)
    rock = (Y < 0) & (q < 1.02 - .13 * down - .1 * (down > 2))
    g.put("TintHaze", rock)
    g.heat(rock, np.round(3 * (.95 - .075 * down + .22 * (lump - .5))) / 3)
    top = (Y > -4 - 4 * (lump > .6)) & (Y < 2) & (q < 1.06)
    g.put("TintTop", top)
    g.heat(top, np.where(Y > 0, 1, .7))
    for x, z, h in ((-13, 3, 22), (9, -7, 15), (18, 7, 11)):
        ax, az = abs(X - x), abs(Z - z)
        g.put("TintHaze", (np.maximum(ax, az) < 1.6) & (Y > 0) & (Y < h * .6))
        for y0, y1, w, v in ((.42, .62, .36, .55), (.62, .84, .29, .8), (.84, 1, .16, 1)):
            crown = (np.maximum(ax, az) < h * w) & (ax + az < 1.5 * h * w) & (Y > h * y0) & (Y < h * y1)
            g.put("TintTop", crown)
            g.heat(crown, v)
    return m


@T.model
def HomeSun():
    """the low sun beside the tree: a round disc of blocks, 62 across, in three steps towards us: GlowRim, GlowSun, GlowCore; the film gives each its gold"""
    m = F.Set("HomeSun", grow=1.0, reach=4)
    g = m.cubes(2, (-32, -32, -6), (32, 32, 2))
    r = np.hypot(g.X, g.Y)
    for key, far, front in (("GlowRim", 31, -2), ("GlowSun", 25.5, -4), ("GlowCore", 16, -6)):
        g.put(key, (r < far) & (g.Z > front))
    return m


SUN = (300, 95, 300)  # where the film hangs the sun
SIDES = [  # the side isles as the film sets them (the same rows are in Cine/SetsCallBack): model, x, y, z, turned by degrees, scale
    ("HomeSideA", 64, -10, -132, -60, 1.3), ("HomeSideC", 94, 8, -92, -80, 1.7), ("HomeSideB", 60, -16, -56, 200, 1.1), ("HomeSideA", 102, 0, -24, -90, 1.8), ("HomeSideC", 70, 6, 16, -120, 1.2),
    ("HomeSideB", -62, 14, 88, 150, 1.5), ("HomeSideC", 66, 10, 98, 190, 1.4), ("HomeSideA", -50, 2, -216, 20, 1.5), ("HomeSideB", 46, -10, -224, 0, 1.3), ("HomeSideC", 86, -6, -186, -30, 1.2),
    ("HomeSideC", -106, 12, 8, 90, 1.3), ("HomeSideA", -98, -12, -82, 70, 1.4),
]
HAZE = [(300, 10, -200, 30, 3.5), (360, -20, 60, 120, 4), (430, 10, 200, 200, 3.5), (-60, 40, 400, 80, 4.5), (-320, 0, 220, 300, 4), (-380, 20, -80, 10, 4), (-260, -10, -330, 150, 3.5), (40, 30, -430, 60, 4.5),
        (220, -20, -380, 250, 3.2)]


# ---------------------------------------------------------------------------------------------------------------- pictures

CAMS = [  # the film's own cameras for pets of the usual size: eye, look, lens (Cine/SetsCallBack)
    ((-14.5, 8, -24), (1, 11.5, 6), 23), ((-11, 5.6, -14.5), (1.4, 7.4, 2), 26),
    ((-17, 8.5, -98), (1, 3.4, -150), 34),
    ((-27, 6.5, -121), (0, 4, -137), 25), ((-25.5, 5.7, -57), (0, 4, -70), 25),
    ((-19.5, 3.6, 1), (-1, 4.6, -15), 25), ((-18.7, 3.4, -1.5), (0, 4.6, 0), 25),
    ((-2.5, 6.5, -18), (0, 5, 7), 34),
    ((-150, 70, -230), (0, 0, -60), 30),  # and one of all of it, which no film shows
]


def scene():
    """the last build, all models at the set's 0, 0, 0, with him and three pets as plain blocks"""
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    K._mats.clear()
    done = pickle.load(open(os.path.join(T.TMP, "Home.pkl"), "rb"))
    dolls = T.Set("Dolls")
    for at, size, paint in (((0, 2.6, 0), (2, 5.2, 1.2), "navy"), ((-5, 3.5, 10), (5, 7, 6), "sky"), ((4, 3.7, -64), (5, 7.4, 7), "red"), ((-4, 1.5, -76), (5, 7.4, 7), "violet"), ((4, 0.7, -146), (5, 7.4, 7), "red")):
        dolls.add(S.rbox(size, .6), paint, at=at)
    put = [(n, np.eye(3), 1, np.array((0, 30.6, TZ)) if n == "HomeBell" else np.zeros(3)) for n in done if n[:8] not in ("HomeSide", "HomeHaze", "HomeBird") and n != "HomeSun"]
    put.append(("HomeSun", S.turn(0, 25, 0), 1, np.array(SUN)))
    put += [(n, S.turn(0, a, 0), k, np.array((x, y, z))) for n, x, y, z, a, k in SIDES] + [("HomeHaze", S.turn(0, a, 0), k, np.array((x, y, z))) for x, y, z, a, k in HAZE]
    put += [("HomeBird", np.eye(3), 1, np.array((x, 34.5, TZ))) for x in (-16, -12, -9, 9.5, 13, 17)]
    done["Dolls"] = dolls.built()
    for name, R, k, hang in put + [("Dolls", np.eye(3), 1, np.zeros(3))]:
        for part, v, f, c, n, *_ in done[name]:
            v, n = v * k @ R.T + hang, n @ R.T
            me = bpy.data.meshes.new(part)
            me.from_pydata([(-x, z, y) for x, y, z in v], [], f.tolist())
            me.polygons.foreach_set("use_smooth", [True] * len(f))
            glow = "_Glow" in part
            if glow or "_Tint" in part:
                c = c * (np.array((255, 196, 70) if glow else (176, 172, 204)) / 255)
            a = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
            a.data.foreach_set("color", np.hstack([np.clip(c[f.reshape(-1)], 0, 1), np.ones((f.size, 1))]).ravel())
            me.normals_split_custom_set([(-n[i][0], n[i][2], n[i][1]) for i in f.reshape(-1)])
            mat = K.material("PlainGlow" if glow else "Col")
            if glow:
                b = mat.node_tree.nodes["Principled BSDF"]
                b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (1, .56, .1, 1), 2.0
            me.materials.append(mat)
            bpy.context.scene.collection.objects.link(bpy.data.objects.new(part, me))
    K.stage(sky=(.50, .70, .98), sun=(62, 140), power=2.6)
    for i, (eye, look, mm) in enumerate(CAMS):
        K.shoot(os.path.join(T.VIEWS, f"Home_scene_{i + 1}.jpg"), eye, look, mm)
        print("VIEW", i + 1, flush=True)


# the birds on the bell's beam: film_figures.py
FF.into(T.MODELS, "HomeBird")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    if [a for a in args if a != "scene"] or not os.path.exists(os.path.join(T.TMP, "Home.pkl")) or "scene" not in args:
        sys.argv = sys.argv[:sys.argv.index("--") + 1] + [a for a in args if a != "scene"]
        T.run("Home")
    if "scene" in args:
        scene()
