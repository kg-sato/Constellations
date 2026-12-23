"""sky_clouds (owner, 2026-12-22: "I just dont really like the looks of the clouds in the reveal"): the clouds in the reveals' painted
skies, photographed all round from the films' own heaps of blocks, on nothing; tools/section_sky.py photo() lays them over a painted
sky (reveal_worlds_art.py: Dawn, Night, StormPane; section_sky.py: the others). Since that evening ("Make sure that the artstyle for
everything is the same") the flight sections' too, there with everything solid the painted skies showed: planets, islands, rocks, ships
and the ground down to the player's feet (Thunder and ThunderEye together make section 3: its clouds, and the whirl overhead).
    blender -b --factory-startup -t 4 -P tools/art/sky_clouds.py -- [name ...]
writes assets/sky_events/raw/Clouds<Name>.webp: azimuth -180..180 across (StormPane -118..118), elevation top to bottom as in VIEW,
ROUND or WHOLE;
SolarFloor looks straight down.
Blender studs, the lens at 0: azimuth 0 = +Y (the game's -Z), right = +X, up +Z."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Euler, Matrix, Vector  # noqa: E402

from film_clouds import Pile, air, head  # noqa: E402

sys.modules.setdefault("PIL", type(sys)("PIL")).Image = None                            # Blender has none; the painters' noise does without it
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from event_sky import fbm, lattice, smooth  # noqa: E402

RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "sky_events", "raw")
VIEW = {"StormPane": (118, -9, 78, 1678), "Storm": (180, -62, 90, 4096)}   # reach to either side, lowest and highest elevation, pixels across
ROUND = (180, -62, 48, 4096)
WHOLE = (180, -90, 90, 4096)            # down to the floor under the lens
NADIR = ((-84, 26),)
FULL = {"SolarSky", "StormSky", "EclipseSky", "Breeze", "Rainbow", "Thunder", "ThunderEye", "Orbit", "Lunar", "Zodiac", "Mars", "Saturn", "Cyber", "Horizon", "Olympus", "Pantheon"}      # these are WHOLE
MATT = {"Orbit", "Lunar", "Mars", "Horizon", "Olympus", "Pantheon"}               # no shine on ground seen against the light


def at(az, el, r):
    a, e = math.radians(az), math.radians(el)
    return np.array((r * math.sin(a) * math.cos(e), r * math.cos(a) * math.cos(e), r * math.sin(e)))


def tower(p, az, top, w, r=900, foot=0):
    """a heap of cumulus seen from the middle, `w` wide at its foot: one column up to elevation `top`, two lower ones leaning on it"""
    H = r * math.tan(math.radians(top)) - foot
    side, to = at(az + 90, 0, 1), -at(az, 0, 1)
    turn = p.r.choice((-1, 1))
    for x, high, wide in ((0, 1, 1), (.55 * turn, .66, .82), (-.62 * turn, .42, .8)):
        z = foot
        while z < foot + H * high:
            u = (z - foot) / (H * high)
            size = w * wide * (.78 - .36 * u) * p.r.uniform(.92, 1.08)
            c = at(az, 0, r) + side * (x * w * (1 - .25 * u) + p.r.uniform(-.1, .1) * w) + to * (.25 * w * (1 - high)) + np.array((0, 0, z))
            head(p, c, size, to + side * x + np.array((0, 0, .5)), (6, 0), (.42, .62))
            z += size * .62


# billows of a cloud { x, z, size } in a box about 100 wide, its foot at -30: one body and what grows out of it
DOME = ((0, -4, 44), (-6, 18, 33), (17, 9, 31), (-25, 1, 31), (-41, -17, 22), (38, -14, 26), (14, -19, 30), (-15, -19, 31))
BANK = ((-3, -10, 33), (-26, -15, 27), (22, -13, 29), (-45, -22, 17), (43, -21, 20), (10, 4, 21), (-14, 3, 20))
STACK = ((0, -8, 48), (-15, 13, 37), (14, 15, 38), (-2, 35, 31), (-31, -14, 31), (31, -13, 33), (-48, -22, 19), (47, -21, 22))
WISP = ((-2, -16, 28), (20, -19, 23), (-24, -20, 22), (38, -23, 16), (-41, -24, 14), (7, -3, 18))        # one of its own, high up


def cloud(p, az, el, wide, crowd=DOME, r=1500):
    """a cumulus with its foot at elevation `el`, `wide` degrees across"""
    k = 2 * r * math.tan(math.radians(wide / 2)) / 100
    side, to = at(az + 90, 0, 1), -at(az, 0, 1)
    foot = at(az, 0, r) + np.array((0, 0, r * math.tan(math.radians(el)) + 30 * k))
    turn = p.r.choice((-1, 1))
    for i, (x, z, s) in enumerate(crowd):
        x *= turn
        c = foot + side * x * k + np.array((0, 0, z * k)) + to * 3 * (i % 3) * k
        head(p, c, s * .9 * k, to + side * x / 30 + np.array((0, 0, .5 + z / 60)), (2, 0) if s < 17 or crowd is WISP else (5, 1) if s > 30 else (4, 0), (.46, .6))


FLOOR = ((-1.6, 2.6), (-3.6, 3.6), (-6.5, 5.0), (-10.5, 7.0), (-16, 9.5), (-23, 12.5), (-32, 16), (-46, 20), (-66, 24))     # elevation, size


def sea(p, depth=130, rings=FLOOR, under=()):
    """a floor of cloud all round, `depth` studs below the lens, out to the horizon; `under`: more rings, for a sky seen straight down"""
    for el, r in (*rings, *under):
        far = depth / math.sin(math.radians(-el))
        n = max(4, int(360 * math.cos(math.radians(el)) / (r * 1.45)))
        off = p.r.uniform(0, 360)
        for k in range(n):
            q = at(off + k * 360 / n + p.r.uniform(-.25, .25) * r, el + p.r.uniform(-.16, .16) * r, far)
            head(p, q, 2 * far * math.radians(r) * p.r.uniform(.8, 1.1), (*(-q[:2] / np.linalg.norm(q[:2])), 1.3), (5, 0), (.42, .62), sq=(1.2, 1.2, .8))


def pile(tones, H, base, up, seed):
    return Pile(air(tones, H, base, up), seed, tilt=13, bevel=.17)


def StormPane():
    """the storm that breaks in the Secret reveal: a ring of towers, a sea before them, a roof; the first crack is the light"""
    crack = (14, 34)
    p = pile(((20, 28, 116), (30, 56, 168), (34, 74, 190), (96, 186, 246)), 900, 0, 1.0, 4)
    for q in ((-116, 60, 330), (-84, 40, 230), (-58, 53, 270), (-28, 27, 190), (-6, 17, 150), (38, 20, 170), (60, 48, 260), (88, 37, 230), (116, 58, 330)):
        tower(p, *q)
    s = pile(((18, 44, 134), (30, 84, 182), (40, 110, 206), (120, 206, 244)), 150, -190, 1.1, 5)
    for r, el, size, step in ((760, 3, 150, 11), (520, -4, 120, 13), (360, -13, 110, 17)):
        for az in np.arange(-130, 131, step):
            head(s, at(az + s.r.uniform(-2, 2), el + s.r.uniform(-1.2, 1.2), r), size * s.r.uniform(.8, 1.25), (*(-at(az, 0, 1)[:2]), 1.2), (4, 0), (.45, .62), sq=(1.25, 1.1, .9))
    t = pile(((14, 18, 84), (22, 34, 124), (26, 40, 140), (48, 84, 196)), 900, 380, .8, 6)
    for r, el, size, step in ((900, 84, 330, 40), (900, 72, 300, 24), (900, 62, 230, 17)):
        for az in np.arange(-132, 133, step):
            if el == 62 and abs(az - crack[0]) < 26:                 # the eye of the storm stays open round the crack
                continue
            low = 9 * math.cos(math.radians(az * 2.6 + 30)) if el == 62 else 0
            head(t, at(az + t.r.uniform(-3, 3), min(el + low + t.r.uniform(-2, 2), 88), r), size * t.r.uniform(.85, 1.15), -at(az, el, 1), (6, 0), (.42, .62))
    return [p, s, t], [("POINT", at(*crack, 560), 1.5e7, (.6, .88, 1), 60), ("SUN", at(-30, 62, 100), 1.1, (.55, .72, 1), .1)], (.1, .2, .6), .7


def Storm():
    """the villain's own weather, all round the fall film and every reveal's storm plain: his violet, lit cold from behind by the
    lightning in its three gaps, the widest of them up the way he stands (azimuth 0)"""
    gaps = ((0, 13), (128, 15), (-118, 12))
    p = pile(((22, 18, 84), (52, 44, 146), (70, 60, 176), (134, 150, 244)), 700, -100, 1.0, 14)
    for az, w, top in ((-20, 8, 26), (22, 9, 31), (-42, 11, 42), (47, 11, 38), (-70, 12, 34), (74, 13, 46), (-94, 10, 29), (101, 10, 30), (-140, 11, 33), (154, 12, 40), (180, 13, 34), (-162, 11, 45)):
        tower(p, az, top, 1500 * 1.5 * math.tan(math.radians(w)), 1500, -90)
    s = pile(((16, 13, 62), (36, 30, 108), (48, 42, 134), (104, 110, 214)), 160, -190, 1.1, 15)
    sea(s)
    t = pile(((14, 12, 60), (30, 26, 104), (40, 34, 130), (66, 62, 184)), 900, 380, .8, 16)
    head(t, at(0, 90, 900), 380, (0, .1, -1), (6, 0), (.42, .62))
    for el, size, step in ((77, 330, 45), (65, 300, 27.7), (54, 250, 20)):
        for az in np.arange(-180, 179, step):
            near = min(abs((az - g + 180) % 360 - 180) for g, _ in gaps)
            if el == 54 and near < 20:                               # the roof stays open over a gap: the light comes out there
                continue
            low = 6 * math.cos(math.radians(az * 3 + 40)) if el == 54 else 0
            head(t, at(az + t.r.uniform(-3, 3), el + low + t.r.uniform(-2, 2), 900), size * t.r.uniform(.9, 1.15), -at(az, el, 1), (6, 0), (.42, .62))
    return [p, s, t], [("POINT", at(az, el, 1750), 5e7, (.45, .84, 1), 90) for az, el in gaps] + [("SUN", at(180, 60, 100), .6, (.66, .56, 1), .1)], (.22, .16, .6), .45


def Morning():
    """the Common reveal: a blue day, white heaps either side of the open middle"""
    p = pile(((160, 182, 240), (222, 234, 255), (238, 245, 255), (255, 255, 255)), 700, -100, 1.3, 24)
    for az, w, top in ((-76, 14, 38), (-50, 9, 22), (-106, 12, 29), (54, 10, 25), (84, 14, 40), (114, 12, 30), (150, 13, 34), (-146, 13, 31), (182, 11, 24), (-30, 5, 9), (32, 6, 11)):
        tower(p, az, top, 1500 * 1.5 * math.tan(math.radians(w)), 1500, -90)
    s = pile(((120, 158, 232), (178, 208, 250), (200, 224, 253), (246, 251, 255)), 160, -190, 1.2, 25)
    sea(s)
    return [p, s], [("SUN", at(40, 30, 100), 1.1, (1, .97, .9), .05), ("SUN", at(180, 40, 100), 1.0, (.94, .97, 1), .1)], (.56, .76, 1), .4


def frame(az, el):
    """the picture's right, away and up at a place in the sky, as the columns of a turn"""
    side, away = at(az + 90, 0, 1), at(az, el, 1)
    return Matrix((Vector(side), Vector(away), Vector(np.cross(side, away)))).transposed()


def isle(p, water, az, el, wide, r=1250):
    """an island in the sky, seen a little from above: grass on top, its rock in steps down to a point, a waterfall over its near edge"""
    u, M = 2 * r * math.tan(math.radians(wide / 2)) / 6.6, frame(az, el) @ Matrix.Rotation(math.radians(15), 3, "X")
    g, turn = p.r, p.r.choice((-1, 1))

    def put(q, x, y, z, size, tone):
        q.h.add(at(az, el, r) + np.array(M @ Vector((turn * x, y, z))) * u, [s * u * g.uniform(.94, 1.1) for s in size], turned(M @ Euler([math.radians(a) for a in g.uniform(-6, 6, 3)]).to_matrix()), tone)
    for far, z, high, tone in ((3.2, 0, .8, GRASS), (3.1, -.7, .9, SOIL), (2.6, -1.5, 1.1, ROCK), (1.9, -2.4, 1.1, ROCK), (1.3, -3.3, 1.1, ROCK), (.6, -4.2, 1.2, ROCK)):
        for x, y in np.ndindex(7, 7):
            x, y = x - 3, y - 3
            if math.hypot(x, 1.25 * y) <= far:
                put(p, x, y, z + g.uniform(-.12, .12), (1.06, 1.06, high), tone)
    for x, y, s in ((-1.6, .4, 1.5), (-.4, 1, 1.1), (1.9, .8, 1.2), (-2.4, -.6, .8)):                      # hummocks
        put(p, x, y, .3 + .3 * s, (s, s, s), GRASS)
    for x, y, z, s in ((-3.6, -.4, -2.6, .7), (3.3, .2, -3.4, .55), (-2.5, 0, -4.4, .45)):                 # loose stones under it
        put(p, x, y, z, (s, s, s), ROCK)
    for i in range(10):                                                                                 # the water, thinner as it falls, a little spray at the end
        put(water, .9 + .05 * i, -2.75 - .03 * i, .25 - .8 * i, (1.0 - .055 * i, .6, 1.0), WATER)
    for x, z, s in ((.7, -7.8, .9), (1.9, -8.1, .7), (1.2, -8.6, .8), (0, -8.4, .6), (2.4, -7.5, .45)):
        put(water, x, -2.9, z, (s, s, s), WATER)


def Breeze():
    """the hub and flight section 1 (owner, 2026-12-22: "the artstyle for everything is the same"): a bright morning between mountains of cloud,
    cream where the sun lies on them, lilac in the shade, clouds drawn out across the top, islands with waterfalls, a turquoise sea; low up the
    flight path (azimuth 0), so the gates stand before open sky"""
    p = Pile(air(((122, 144, 234), (216, 206, 238), (255, 232, 196), (255, 242, 200)), 760, -60, 1.6), 131, tilt=9, bevel=.17)
    for az, el, wide, crowd in ((-36, -4, 22, BANK), (-60, -4, 34, DOME), (-88, -4, 44, STACK), (-72, 11, 27, BANK), (-98, 17, 34, DOME), (-84, 29, 25, DOME), (-101, 40, 20, BANK), (-122, -4, 36, DOME), (-117, 12, 24, BANK), (-150, -4, 28, BANK),
                                (34, -4, 20, BANK), (57, -4, 33, DOME), (86, -4, 46, STACK), (71, 12, 26, DOME), (99, 16, 35, STACK), (85, 30, 25, DOME), (102, 41, 20, BANK), (121, -4, 35, DOME), (116, 13, 25, BANK), (149, -4, 29, BANK),
                                (-147, 8, 30, DOME), (148, 9, 28, STACK), (-165, 4, 22, BANK), (164, 5, 23, DOME),
                                (-62, 51, 20, WISP), (64, 53, 20, WISP), (-144, 41, 16, WISP), (144, 44, 16, WISP)):
        cloud(p, az, el, wide, crowd)
    m = Pile(((186, 190, 250), (255, 244, 222)), 137, bevel=.17)
    for az, el, long, way in ((-46, 53, 36, -18), (-21, 44, 12, -12), (47, 54, 38, 16), (24, 46, 17, 12), (-16, 8, 18, -4), (17, 10, 20, 4),
                              (201, 24, 28, 7), (-203, 27, 30, -7), (207, 42, 30, 10), (-207, 45, 30, -10), (188, 35, 13, 6)):          # past 180 the tail runs back to the middle
        streak(m, az, el, long, way)
    q = Pile(air(((110, 160, 244), (190, 214, 255), (226, 232, 255), (255, 248, 232)), 900, -100, 1.6), 134, tilt=9, bevel=.17)
    for az, wide, crowd in ((-13, 13, BANK), (15, 14, BANK), (-26, 17, DOME), (25, 16, DOME), (-46, 26, STACK), (45, 25, STACK), (-138, 26, STACK), (136, 27, DOME), (-168, 17, BANK), (165, 18, DOME), (180, 12, BANK)):
        cloud(q, az, -2, wide, crowd, 2500)
    i, water = Pile(None, 135, bevel=.15), Pile(None, 136, bevel=.18)
    p.glow, i.glow, water.glow, m.glow = .18, .24, .5, .42
    for az, el, wide in ((-41, 35, 11), (40, 33, 10), (-29, 24, 4.4), (51, 43, 4.8), (-52, 47, 4), (138, 35, 11), (-141, 34, 10.5), (152, 25, 4.4), (-129, 44, 4.6), (127, 47, 4)):
        isle(i, water, az, el, wide)
    foam = air(((112, 150, 240), (176, 204, 254), (214, 226, 255), (255, 250, 236)), 160, -190, 1.3)
    s = Pile(lambda c, z0, z1: foam(c, z0, z1) if lands(c, 1.9) > .16 else ((26, 172, 218), (120, 240, 240)), 132, tilt=11, bevel=.17)
    sea(s, under=NADIR)
    return [p, q, m, i, water, s], [("SUN", at(12, 60, 100), 1.9, (1, .89, .66), .05), ("SUN", at(118, 40, 100), 1.35, (1, .88, .66), .1), ("SUN", at(-122, 38, 100), 1.35, (1, .88, .66), .1), ("SUN", at(180, 30, 100), .6, (1, .93, .8), .1)], (.62, .7, 1), .42


GRASS, SOIL, ROCK, WATER = ((44, 146, 84), (146, 232, 98)), ((150, 104, 84), (226, 176, 120)), ((96, 70, 104), (184, 138, 122)), ((122, 208, 250), (240, 253, 255))


def turned(m):
    return tuple(math.degrees(a) for a in m.to_euler())


def ball(p, az, el, wide, cells, skin, lean=(0, 0, 0), r=1500):
    """a globe of cubes on a grid that leans, `cells` cubes and `wide` degrees across; skin(x, y, z), a place on the globe, gives a cube's
    colours { foot, head } and whether it is dug out; there the cubes a step deeper show, so no sky shines through"""
    G = Euler([math.radians(a) for a in lean]).to_matrix()
    c0, R = at(az, el, r), r * math.tan(math.radians(wide / 2))
    s, h = 2 * R / cells, (cells - 1) / 2
    for i in np.ndindex(cells, cells, cells):
        q = np.array(i) - h
        m = np.linalg.norm(q)
        if h - 1.9 < m <= h + .4 and np.array(G @ Vector(q / m)) @ c0 < .3 * r:         # the side that faces the lens
            tone, dug = skin(*(q / m))
            if not dug or m <= h - .8:
                p.h.add(c0 + np.array(G @ Vector(q)) * s, (1.02 * s,) * 3, turned(G), tone)
    return G, c0, R, s


def ring(p, world, rows):
    """rings round a ball() { how far out, in its radii; how broad; colours }, each of flat blocks end to end"""
    G, c0, R, s = world
    for far, broad, tone in rows:
        n = int(math.tau * far * R / (1.5 * s))
        for i in range(n):
            M = G @ Matrix.Rotation(i / n * math.tau, 3, "Z")
            p.h.add(c0 + np.array(M @ Vector((far * R, 0, 0))), (broad * R, math.tau * far * R / n * .97, .34 * s), turned(M), tone)


def patches(x, y, z=0.0, k=1.0):
    """slow waves, -1 .. 1: where land lies, where the ground is dark"""
    x, y, z = x * k, y * k, z * k
    return (math.sin(1.3 * x + 1.7 * math.sin(.9 * y + .5) + z) + math.sin(1.1 * y + 1.5 * math.sin(1.2 * x + 2.1) - 1.3 * z) + .6 * math.sin(2.3 * (x + z) - 1.9 * y)) / 2.6


def lands(c, k):
    """patches() on the ground under the lens, as wide near the horizon as they are close by"""
    d = math.hypot(c[0], c[1]) + 1e-6
    u = k * math.log(1 + d / 60) / d
    return patches(c[0] * u, c[1] * u)


def moon(light, dark, pits, seed=0):
    """the skin of a moon: pits { a place on it, how wide } with a pale rim and a dark floor"""
    pits = [(np.array(n, float) / np.linalg.norm(n), w) for n, w in pits]

    def skin(x, y, z):
        n = np.array((x, y, z))
        for c, w in pits:
            a = math.degrees(math.acos(max(-1, min(1, n @ c))))
            if a < w:
                return dark, True
            if a < w + 9:
                return tuple(tuple(min(255, 1.08 * c + 12) for c in t) for t in light), False
        return (light if patches(x + seed, y, z, 2.6) > -.25 else tuple(tuple(.55 * a + .45 * b for a, b in zip(u, v)) for u, v in zip(light, dark))), False
    return skin


def sky(az, el):
    """a direction as section_sky.py has it: right, up, back"""
    x, y, z = at(az, el, 1)
    return np.array((x, z, -y))


def wash(d, seed, scale, warp=.6, octaves=5):
    """section_sky.py's smoke, so that the blocks of a nebula lie in the light painted there"""
    t = lattice(seed)
    w = np.stack([fbm(d * scale * .7 + k * 11.3, t, 3) for k in range(3)], -1) - .5
    return fbm(d * scale + w * warp * 4 + 5.7, t, octaves)


def drift(field, rows, seed, step=2.3, r=2900, low=-3):
    """a nebula in blocks: over an even net all round, one where field(d) is above 0 (d as in section_sky.py: right, up, back), the denser the
    bigger. rows: its colours and how much they shine, from the faintest to the brightest -> a pile for each"""
    piles = [Pile((foot, top), seed, tilt=22, bevel=.17) for foot, top, _ in rows]
    for p, (_, _, glow) in zip(piles, rows):
        p.glow = glow
    n, u = int(41253 / step ** 2), r * math.radians(step)
    z, a = 1 - 2 * (np.arange(n) + .5) / n, np.arange(n) * 2.399963
    b = np.stack([np.sqrt(1 - z * z) * np.sin(a), np.sqrt(1 - z * z) * np.cos(a), z], -1)[z > math.sin(math.radians(low))]
    v = field(np.stack([b[:, 0], b[:, 2], -b[:, 1]], -1))
    g = piles[0].r
    for c, k in zip(b[v > 0], v[v > 0]):
        p, q = piles[min(len(rows) - 1, int(k * len(rows)))], c * (r - 420 * k) + g.uniform(-.35, .35, 3) * u
        if k > .5:
            head(p, q, u * (.62 + .75 * k), -c, (3, 0), (.42, .62))
        else:
            p.put(*q, u * (.78 + .6 * k))
    return piles


def lean(p, deg):
    """the whole heap tipped, so that its far side rises"""
    T = Matrix.Rotation(math.radians(deg), 3, "X")
    p.h.blocks = [(T @ c, size, T @ R, *rest) for c, size, R, *rest in p.h.blocks]


def band(d, n, seeds, wide, sway):
    """how near d lies to the river of light along the great circle about n (section_sky.py), 0 .. 1, and the smoke in it"""
    smoke = wash(d, *seeds)
    return np.exp(-((np.degrees(np.arcsin(np.clip(d @ n, -1, 1))) + sway * (smoke - .5)) / wide) ** 2), smoke


def Orbit():
    """flight section 4, high above the Earth: a ringed giant up the flight path (12 right, 37 up) and its moons before the river of stars, the
    round of the world ahead, all of blocks; the sun low on the left"""
    n = np.cross(sky(-64, 2), sky(34, 58))
    n /= np.linalg.norm(n)

    def milky(d):                                                                       # as in section_sky.orbit()
        b, smoke = band(d, n, (43, 2.6, .7), 14, 16)
        v = smooth(.18, 1, b * (.2 + .75 * smoke + .75 * wash(d, 45, 6.0, .8)))
        return (v - .36 - .3 * smooth(.5, .62, wash(d, 44, 4.2, .8))) / .64                # dark lanes run through it
    p = drift(milky, (((50, 40, 156), (84, 68, 200), .42), ((84, 54, 184), (138, 94, 222), .42), ((136, 78, 200), (198, 134, 232), .42), ((196, 116, 206), (246, 180, 228), .46), ((236, 168, 208), (255, 230, 220), .55)), 141, 1.9)
    w = Pile(None, 142, bevel=.16)
    bands = (((206, 92, 140), (250, 140, 140)), ((244, 146, 108), (255, 194, 134)), ((250, 200, 140), (255, 234, 180)), ((250, 224, 190), (255, 248, 224)))
    giant = ball(w, 12, 37, 20, 17, lambda x, y, z: (bands[(3, 1, 2, 0, 1, 3, 2, 1, 0, 2, 3)[min(10, int((z + 1) * 5.5))]], False), (45, -20, 0), 1500)
    ring(w, giant, ((1.42, .2, ((150, 104, 190), (206, 150, 214))), (1.68, .24, ((232, 176, 140), (255, 226, 176))), (1.94, .18, ((200, 130, 196), (244, 180, 218))), (2.16, .15, ((120, 104, 200), (168, 152, 236)))))
    grey, shade = ((134, 142, 200), (222, 228, 252)), ((74, 78, 150), (124, 132, 194))
    ball(w, -14, 28, 5.6, 9, moon(grey, shade, (((.3, -1, .4), 20), ((-.6, -.8, -.3), 16))), (12, 20, 8), 1400)
    ball(w, 31, 54, 3.8, 7, moon(((110, 150, 220), (196, 230, 255)), ((60, 90, 170), (110, 160, 220)), (((0, -1, .2), 22),)), (30, 0, 20), 1400)
    ball(w, -26, 50, 2.8, 6, moon(((206, 150, 190), (250, 214, 234)), ((150, 100, 160), (206, 156, 200)), (((.3, -1, .1), 20),)), (10, 30, 0), 1400)

    def ground(c, z0, z1):
        v = lands(c, 1.5)
        if v < .16:
            k = 1 if v < -.35 else 1.18                                                 # deep sea, then shallow
            return (16 * k, 62 * k, 172), (min(255, 44 * k), min(255, 138 * k), 246)
        return ((150, 128, 84), (240, 216, 150)) if v < .22 else ((34, 118, 92), (112, 214, 116))
    e = Pile(ground, 143, tilt=10, bevel=.16)
    sea(e, 190, rings=((-9, 2.1), (-11.6, 2.5), (-14.6, 3.1), (-18.4, 3.9), (-23, 4.9), (-29, 6.2), (-37, 8), (-47, 10.5), (-60, 13.5), (-76, 18), (-88, 14)))
    f = Pile(((176, 198, 250), (255, 255, 255)), 144, tilt=11, bevel=.17)
    for az, el, wide in ((-26, -13, 22), (12, -16, 25), (40, -11, 18), (-8, -10, 14), (-58, -18, 27), (74, -20, 30), (112, -14, 24), (-104, -15, 26), (150, -19, 28), (-150, -14, 26), (178, -26, 32), (0, -34, 36), (-40, -40, 38), (56, -44, 38), (-120, -46, 40), (118, -50, 40)):
        far = 168 / math.sin(math.radians(-el))
        k = 2 * far * math.tan(math.radians(wide / 2)) / 100
        for x, z, s in BANK:
            if z > -20:
                head(f, at(az, el, far) + at(az + 90, 0, 1) * x * k + np.array((0, 0, (.22 * (z + 14) + 13) * k)), s * .9 * k, (*(-at(az, 0, 1)[:2]), 1.2), (4, 0), (.42, .58), sq=(1.2, 1.2, .7))
    lean(e, 14)
    lean(f, 14)
    return [*p, w, e, f], [("SUN", at(-42, 24, 100), 2.5, (1, .93, .86), .06), ("SUN", at(170, 50, 100), .5, (.6, .7, 1), .1)], (.42, .46, 1), .34


def Lunar():
    """flight section 5, on the moon: the great pale sister moon ahead (azimuth 0, 36 up) before a river of blue light, the Earth on the right,
    craters and ring walls of grey blocks"""
    n = np.array((.42, .74, .52)) / np.linalg.norm((.42, .74, .52))

    def blue(d):                                                                        # as in section_sky.lunar()
        b, smoke = band(d, n, (53, 2.4, .8), 17, 18)
        return (smooth(.25, 1, b * (.3 + 1.2 * smoke)) - .38) / .62
    p = drift(blue, (((26, 54, 150), (48, 98, 196), .42), ((36, 84, 176), (76, 144, 220), .42), ((66, 130, 204), (130, 194, 240), .42), ((124, 188, 230), (210, 240, 252), .5)), 151, 1.9)
    w = Pile(None, 152, bevel=.16)
    w.glow = .42
    pale, floor = ((136, 150, 214), (222, 230, 252)), ((92, 106, 184), (150, 168, 224))
    pits = ((-.5, -.8, .42, 21), (.42, -.95, .1, 17), (-.18, -1, -.3, 15), (.7, -.62, .52, 13), (.5, -.72, -.55, 16), (-.75, -.62, -.2, 13), (-.55, -.62, -.72, 14), (.05, -.9, .62, 11))
    ball(w, 0, 36, 29, 23, moon(pale, floor, [(q[:3], q[3]) for q in pits]), (8, 14, 6), 1500)

    def skin(x, y, z):
        v = patches(x + 2, y, z + 1, 2.3)
        return (((228, 236, 250), (255, 255, 255)) if patches(x - 1, z * 2, y, 3.1) > .5 else ((36, 128, 96), (120, 220, 120)) if v > .16 else ((20, 76, 186), (60, 160, 250))), False
    ball(w, 74, 19, 18, 13, skin, (14, -18, 30), 1500)
    m = pile(((70, 80, 152), (126, 140, 206), (146, 160, 220), (226, 234, 255)), 420, -120, 1.2, 154)
    r = m.r
    pits = [(far * math.sin(a), far * math.cos(a), r.uniform(.12, .24) * far) for far, a in ((150 * 1.3 ** (i % 8), i * 2.4 + .3) for i in range(40))]

    def dust(c, z0, z1):
        far = min(math.hypot(c[0] - x, c[1] - y) / k for x, y, k in pits)
        return ((46, 56, 128), (92, 108, 184)) if far < .95 else ((72, 82, 154), (150, 162, 218)) if lands(c, 1.7) < .1 else ((80, 90, 162), (170, 182, 230))
    g, rim = Pile(dust, 153, bevel=.2), Pile(((112, 122, 190), (238, 243, 255)), 155, tilt=14, bevel=.17)
    plates(g, 138, .004, .42, rough=6)
    for x, y, k in pits:                                                                 # the craters: a wall of blocks round a dark floor
        g.h.add((x, y, -128), (1.5 * k, 1.5 * k, 8), (0, 0, 30), ((70, 84, 160), (108, 124, 196)))
        g.h.add((x, y, -128), (1.5 * k, 1.5 * k, 8), (0, 0, 75), ((70, 84, 160), (108, 124, 196)))
        for i in range(15):
            a = i / 15 * math.tau
            rim.put(x + k * math.sin(a), y + k * math.cos(a), -124 + .05 * k, .42 * k, (1, 1, .6))
    for az, w_, top in ((-30, 8, 9), (-46, 10, 13), (28, 8, 8), (47, 11, 12), (-72, 12, 10), (72, 10, 8), (96, 13, 14), (-104, 12, 15), (126, 12, 10), (-134, 13, 11), (156, 13, 14), (-166, 12, 9)):
        tower(m, az, top, 1500 * 1.5 * math.tan(math.radians(w_)), 1500, -90)
    return [*p, w, g, rim, m], [("SUN", at(-112, 44, 100), 1.9, (1, .98, .94), .05), ("SUN", at(-144, 11, 100), 2.0, (1, .98, .95), .05)], (.4, .5, 1), .3


# one of the star's wings, its feathers from the lowest up { degrees above level, length and half width in degrees }
PLUMES = ((-42, 15, 3.2), (-32, 20, 3.5), (-22, 25, 3.8), (-12, 30, 4.0), (-2, 35, 4.2), (8, 39, 4.3), (17, 42, 4.2), (26, 43, 4.0), (34, 41, 3.7), (41, 34, 3.3))


def Zodiac():
    """flight section 6: a newborn star with a pair of great wings (azimuth 0, 35 up), a nebula all round it, a low canyon of rose cloud, lit from it"""
    def rose(d):                                                                        # as in section_sky.nebula()
        away = np.degrees(np.arccos(np.clip(d @ sky(0, 35), -1, 1)))
        return (smooth(.36, .78, wash(d, 61, 2.3, .9) + .1 * np.exp(-away / 40)) - .52 - .6 * smooth(46, 36, away)) / .48

    def teal(d):
        return (smooth(.52, .74, wash(d + 3, 63, 1.7, .8)) - .55 - .6 * smooth(46, 36, np.degrees(np.arccos(np.clip(d @ sky(0, 35), -1, 1))))) / .45
    n = drift(rose, (((72, 26, 150), (118, 50, 196), .4), ((110, 36, 170), (172, 74, 212), .4), ((160, 54, 178), (226, 110, 212), .42), ((208, 84, 178), (255, 164, 214), .46)), 164, 2.1)
    n += drift(teal, (((30, 62, 160), (54, 112, 206), .4), ((40, 100, 184), (92, 168, 230), .42)), 165, 2.1)
    p = pile(((62, 22, 132), (132, 44, 182), (176, 62, 196), (255, 150, 206)), 1100, -120, 1.1, 161)
    for az, w, top in ((-34, 8, 12), (36, 9, 14), (-58, 12, 20), (58, 11, 18), (-92, 12, 15), (96, 12, 14), (122, 12, 24), (-116, 12, 23), (152, 12, 16), (-150, 13, 20), (180, 12, 25)):
        tower(p, az, top, 1500 * 1.5 * math.tan(math.radians(w)), 1500, -90)
    s = pile(((26, 20, 112), (56, 42, 166), (76, 56, 192), (150, 108, 226)), 160, -190, 1.1, 162)
    sea(s, under=NADIR)
    v = Pile(None, 163, bevel=.2)
    v.glow = .34
    M, r = frame(0, 35), 1500
    glow = (((255, 226, 176), (255, 250, 230)), ((255, 178, 150), (255, 222, 196)), ((250, 112, 160), (255, 176, 204)), ((214, 72, 186), (250, 142, 220)), ((158, 66, 220), (212, 122, 248)), ((108, 78, 240), (160, 148, 255)))
    for turn in (-1, 1):
        for i, (way, long, half) in enumerate(PLUMES):                                      # a feather: blocks in a row, a round tip; each lies over the one above it
            u = .07
            while u < 1:
                size = 2 * half * min(1, math.sqrt(u) * 1.25) * (1 - .55 * max(0, (u - .74) / .26) ** 2)
                a = math.radians(way + 9 * (u * long / 40) ** 2)                            # they bend up towards their ends
                x, z, step = u * long * math.cos(a), u * long * math.sin(a), size * .74
                k = 1.17 * math.radians(r)
                T = M @ Matrix.Rotation(-a if turn > 0 else a - math.pi, 3, "Y") @ Matrix.Rotation(math.radians(v.r.uniform(-3, 3)), 3, "X")
                tone = glow[min(5, int(u * 6))]
                v.h.add(at(0, 35, r) + np.array(M @ Vector((turn * x, -(9 - i) * 1.1 + 3 * u, z))) * k, (step * 1.3 * k, 2.4 * k, size * k), turned(T), tone if (i + int(u * 9)) % 2 else [[min(255, c * 1.06) for c in t] for t in tone])
                u += step / long
    return [*n, p, s, v], [("POINT", at(0, 35, 1050), 1.7e7, (1, .72, .74), 80), ("SUN", at(180, 40, 100), 1.0, (.8, .7, 1), .1)], (.55, .34, .95), .4


LAND = ((-1.4, 2.4), (-3.4, 3.2), (-6, 4.4), (-9.8, 6.0), (-15, 8.2), (-22, 11), (-31, 14.5), (-44, 18.5), (-62, 23), (-84, 26))      # sea()'s rings for solid ground


def mountain(p, hot, az, top, wide, r=1500):
    """a volcano in steps, `top` degrees high and `wide` across its foot; lava stands in its broken mouth and runs down in two or three streams"""
    H, W = r * math.tan(math.radians(top)) + 60, 2 * r * math.tan(math.radians(wide / 2))
    side, to, steps = at(az + 90, 0, 1), -at(az, 0, 1), max(4, round(top / 2.2))
    s = H / (steps - .7)

    def half(z):                                                                        # how far its flank reaches out at a height, 0 the foot .. 1 the mouth
        return W / 2 * (.2 + .8 * (1 - z) ** 1.7)
    for i in range(steps):
        h = half(i / (steps - 1))
        n = max(3, round(2 * h / (1.05 * s)))
        for k in range(n):
            u = -1 + 2 * (k + .5) / n
            edge = i == steps - 1 and .35 * (abs(u) > .5)                                # the mouth: its rim stands higher at both ends
            p.put(*(at(az, 0, r) + side * (h * u + p.r.uniform(-.12, .12) * s) + to * s * (.9 * (1 - abs(u)) - i * .12) + np.array((0, 0, (i + edge) * s * .95 - 40))), s * p.r.uniform(1.12, 1.35))
    for u, long in ((p.r.uniform(-.2, .2), 1), (-.62, p.r.uniform(.35, .6)), (.6, p.r.uniform(.3, .7))):
        x = u * half(1)
        for i in range(round(long * steps * 1.7)):
            z = 1 - i / (steps * 1.7)
            x += p.r.uniform(-.16, .16) * s + u * (half(z) - half(z + 1 / (steps * 1.7)))
            hot.put(*(at(az, 0, r) + side * x + to * s * (1.42 - .12 * z * steps) + np.array((0, 0, H * z - 50 - s * .3))), s * (.6 if u in (-.62, .6) else .74), (1, 1, 1.3))
    hot.put(*(at(az, 0, r) + to * s * .3 + np.array((0, 0, H - 56))), s * .9, (1.6, 1, .7))


def plates(p, depth, gap=.05, grain=.95, turn=28, rough=1.5):
    """a floor of slabs with cracks between them, for a glow under them to show through: one great square cut up again and again, finer close by;
    rough: how far one stands above the next"""
    g, todo = p.r, [(0, 0, 12000, 12000)]
    T = Matrix.Rotation(math.radians(turn), 3, "Z")
    while todo:
        x, y, w, h = todo.pop()
        far = math.hypot(max(abs(x) - w / 2, 0), max(abs(y) - h / 2, 0))
        if max(w, h) > grain * (depth + .35 * far) * g.uniform(.8, 1.25):
            k = g.uniform(.38, .62)
            todo += [(x - w * (1 - k) / 2, y, w * k, h), (x + w * k / 2, y, w * (1 - k), h)] if w > h else [(x, y - h * (1 - k) / 2, w, h * k), (x, y + h * k / 2, w, h * (1 - k))]
        else:
            c = gap * (depth + .25 * far)
            p.h.add(T @ Vector((x, y, -depth - 9 + g.uniform(-rough, rough))), (w - c, h - c, 18 + 2 * rough), (0, 0, turn))


def hoops(p, depth, rings, gap=.05):
    """a floor of dark slabs in circles round the player, long cracks between them"""
    out = [depth / math.tan(math.radians(el)) for el in rings]
    for far, near in zip(out, out[1:]):
        n, off, wave, broken = 36, p.r.uniform(0, 1), p.r.uniform(0, math.tau), p.r.uniform(0, 1, 36) < .2
        for k in range(n):
            a = (k + off) / n * math.tau
            sway = 1 + .05 * math.sin(3 * a + wave) + .03 * math.sin(7 * a + 2 * wave)
            lo, hi = near * sway + gap * near / 2, far * sway - gap * near / 2
            chord = 2 * math.tan(math.pi / n) * lo * (.9 if broken[k] else 1.04)
            T = Matrix.Rotation(-a, 3, "Z") @ Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))
            p.h.add(((lo + hi) / 2 * math.sin(a), (lo + hi) / 2 * math.cos(a), -depth - 9 + 2 * math.sin(wave)), (chord, 18, hi - lo), turned(T), taper=(hi / lo, 1))


def glowing(depth, tone, glow):
    """what shines up through the cracks of plates()"""
    q = Pile(tone, 0, bevel=0)
    q.glow = glow
    q.h.add((0, 0, -depth - 5), (16000, 16000, 2), bevel=0)
    return q


def boulder(m, hot, az, el, wide, r=1200):
    """a lump of dark rock adrift, fire in its cracks; `wide`: half of it, in degrees"""
    c, t = at(az, el, r), r * math.tan(math.radians(wide))
    head(m, c, 1.15 * t, -at(az, el, 1), (7, 0), (.5, .74))
    M = frame(az, el)
    for i in range(5):
        a = i * 2.4 + az
        hot.put(*(c + np.array(M @ Vector((.5 * math.cos(a), -.56, .5 * math.sin(a)))) * t), .5 * t, (1, 1, 1))


def Mars():
    """flight section 7: volcanoes round a plain of dark slabs over lava, burning rocks adrift; the sun up the flight path (azimuth 0, 36 up)"""
    p = pile(((190, 56, 62), (248, 124, 78), (255, 158, 98), (255, 226, 168)), 1300, 300, 1.1, 171)
    p.glow = .3
    for az, el, wide, crowd in ((-40, 24, 24, BANK), (-7, 15, 22, WISP), (38, 22, 24, BANK), (-68, 38, 26, WISP), (66, 33, 28, WISP), (98, 24, 30, BANK), (134, 34, 28, WISP), (-108, 28, 30, BANK), (-142, 24, 28, WISP), (172, 31, 30, BANK)):
        cloud(p, az, el, wide, crowd, 2400)
    n = drift(lambda d: (smooth(.36, .8, wash(d, 78, 2.0, .85)) - .6) / .4 - .06, (((150, 36, 48), (196, 62, 56), .42), ((190, 66, 54), (238, 110, 72), .42), ((230, 112, 66), (255, 178, 112), .46)), 177, 1.9, low=6)
    g = Pile(lambda c, z0, z1: ((56, 20, 38), (128, 48, 54)) if lands(c, 2.4) < 0 else ((76, 26, 42), (160, 62, 56)), 172, bevel=.3)
    plates(g, 130, .06, .6)
    m, hot = pile(((54, 20, 42), (98, 34, 50), (112, 40, 54), (190, 74, 58)), 420, -120, 1.2, 173), Pile(LAVA, 174, tilt=8, bevel=.18)
    hot.glow = .75
    for az, top, wide in ((-34, 13, 34), (33, 9, 26), (-13, 4, 15), (-70, 9, 27), (62, 16, 40), (101, 10, 30), (-104, 15, 40), (138, 13, 36), (-146, 10, 30), (176, 14, 38)):
        mountain(m, hot, az, top, wide)
    rock = Pile(((66, 26, 44), (164, 74, 66)), 175, tilt=20, bevel=.16)
    for q in ((-26, 24, 3.6), (24, 46, 3.2), (34, 18, 2.6), (-44, 44, 2.3), (-12, 54, 1.7), (14, 22, 1.5), (58, 30, 3.0), (-70, 20, 3.2), (96, 26, 2.5), (-104, 36, 2.8), (136, 22, 3.6), (-144, 28, 2.6), (176, 40, 2.1), (-8, 13, 1.3), (44, 62, 1.7), (-52, 66, 1.4), (80, 50, 1.3), (-86, 54, 1.5)):
        boulder(rock, hot, *q)
    return [p, *n, g, glowing(130, ((255, 132, 36), (255, 178, 62)), .95), m, hot, rock], [("SUN", at(0, 36, 100), 2.2, (1, .8, .56), .08), ("SUN", at(180, 34, 100), 1.7, (1, .76, .56), .1)], (.8, .3, .32), .4


LAVA = ((226, 74, 18), (255, 186, 64))


def gem(p, az, el, size, tone, r=1300, cap=None):
    """a crystal adrift, `size` its half height in degrees: two points, base to base; cap: the points' own pile"""
    c, t, M = at(az, el, r), r * math.tan(math.radians(size)), frame(az, el) @ Euler((p.r.uniform(-.3, .3), p.r.uniform(-.55, .55), p.r.uniform(0, 1.5))).to_matrix()
    for up in (1, -1):
        T = M if up > 0 else M @ Matrix.Rotation(math.pi, 3, "X")
        p.h.add(c + np.array(T @ Vector((0, 0, .5 * t))), (.78 * t, .78 * t, 1.02 * t), turned(T), tone, taper=(.3, .3))
        if cap:
            cap.h.add(c + np.array(T @ Vector((0, 0, .96 * t))), (.34 * t, .34 * t, .3 * t), turned(T), taper=(.4, .4))


def comet(p, az, el, long, way, r=1300):
    """a frozen comet: a bright head, its tail in smaller and smaller blocks towards `way`, degrees in the picture"""
    M, k = frame(az, el), r * math.radians(1)
    d, u, i = np.array(M @ Vector((math.cos(math.radians(way)), 0, math.sin(math.radians(way))))), 0, 0
    head(p, at(az, el, r), 1.5 * k, -at(az, el, 1), (4, 0), (.42, .6))
    while u < long * .92:
        s = 1.35 * (1 - u / long) + .22
        u, i = u + s * .92, i + 1
        p.put(*(at(az, el, r) + d * u * k + p.r.uniform(-.1, .1, 3) * s * k), s * k)


def Saturn():
    """flight section 8: an ice giant (4 right, 35 up) in rings of ice blocks, its moons, comets and crystals, a road of ice over the sky between
    two gold lines, a plain of broken ice with white crags"""
    p = drift(lambda d: (smooth(.36, .8, wash(d, 84, 1.9, .85)) - .62) / .38, (((32, 92, 190), (64, 142, 222), .42), ((66, 138, 216), (126, 196, 244), .42), ((136, 204, 242), (222, 248, 255), .46)), 181, 1.9, low=8)
    w = Pile(None, 182, bevel=.16)
    w.glow = .3
    bands = (((74, 150, 226), (130, 200, 250)), ((150, 210, 246), (214, 242, 255)), ((226, 214, 176), (255, 246, 216)), ((190, 226, 246), (244, 254, 255)))
    giant = ball(w, 4, 35, 23, 17, lambda x, y, z: (bands[(0, 1, 3, 2, 1, 0, 1, 2, 3, 1, 0)[min(10, int((z + 1) * 5.5))]], False), (40, -20, 0), 1500)
    ring(w, giant, ((1.36, .16, ((130, 190, 236), (190, 230, 252))), (1.62, .26, ((190, 226, 248), (250, 255, 255))), (1.86, .12, ((236, 190, 90), (255, 230, 150))), (2.08, .22, ((140, 200, 244), (206, 240, 255))), (2.34, .1, ((236, 190, 90), (255, 230, 150))), (2.52, .16, ((190, 226, 248), (250, 255, 255)))))
    ball(w, -58, 24, 7.5, 9, moon(((170, 200, 236), (240, 250, 255)), ((96, 140, 204), (150, 190, 236)), (((.5, -1, .4), 20), ((.9, -.6, -.4), 16))), (12, 20, 8), 1400)
    ball(w, 52, 54, 4.2, 7, moon(((230, 196, 130), (255, 236, 186)), ((190, 150, 96), (226, 190, 130)), (((-.4, -1, -.3), 20),)), (30, 0, 20), 1400)
    ball(w, -30, 58, 2.6, 6, moon(((140, 190, 236), (206, 238, 255)), ((90, 140, 200), (150, 200, 240)), (((.2, -1, .1), 20),)), (20, 10, 0), 1400)
    n = np.array((.1, -math.sin(math.radians(58)), math.cos(math.radians(58))))            # the road: a great circle, 58 degrees up ahead
    n /= np.linalg.norm(n)
    e1 = np.cross(n, (1, 0, 0)) / np.linalg.norm(np.cross(n, (1, 0, 0)))
    e2, r, k = np.cross(n, e1), 2300, 2300 * math.radians(1)
    for i in range(300):
        c = math.cos(i / 300 * math.tau) * e1 + math.sin(i / 300 * math.tau) * e2
        T = turned(Matrix((Vector(np.cross(n, c)), Vector(c), Vector(n))).transposed())
        if c[2] > -.02:
            for off in (-3.3, 3.3):
                w.h.add(c * r + n * off * k, (1.18 * k, .5 * k, .5 * k), T, ((236, 178, 76), (255, 230, 146)))
            for _ in range(3):
                w.h.add(c * r + n * w.r.uniform(-2.5, 2.5) * k + np.cross(n, c) * w.r.uniform(-.5, .5) * k, (k * w.r.uniform(.3, 1) ** 1.6,) * 3, w.r.uniform(0, 90, 3), ((120, 186, 236), (232, 250, 255)))
    q = Pile(((130, 206, 250), (244, 254, 255)), 185, tilt=30, bevel=.18)
    q.glow = .6
    for one in ((-34, 30, 14, 200), (38, 22, 11, -20), (-88, 44, 12, 210), (100, 30, 16, 190), (150, 48, 10, -30), (-140, 24, 13, 200), (18, 62, 9, 230)):
        comet(q, *one)
    for i in range(16):
        gem(q, q.r.uniform(-180, 180), q.r.uniform(8, 70), q.r.uniform(1.1, 2.1), ((96, 186, 246), (224, 250, 255)))
    ice = Pile(lambda c, z0, z1: ((26, 84, 178), (70, 150, 226)) if lands(c, 2.2) < -.1 else ((120, 178, 232), (222, 244, 255)) if lands(c, 2.2) < .4 else ((160, 200, 240), (250, 255, 255)), 183, tilt=9, bevel=.16)
    sea(ice, 130, rings=LAND)
    m = pile(((74, 146, 230), (140, 204, 252), (170, 220, 255), (246, 254, 255)), 420, -120, 1.2, 184)
    m.glow = .3
    for az, w_, top in ((-29, 6, 9), (-44, 9, 14), (30, 6, 8), (49, 9, 13), (-78, 11, 11), (80, 10, 9), (104, 12, 14), (-108, 11, 13), (134, 11, 10), (-140, 12, 11), (162, 12, 14), (-170, 11, 9)):
        tower(m, az, top, 1500 * 1.5 * math.tan(math.radians(w_)), 1500, -90)
    return [*p, w, q, ice, m], [("SUN", at(-112, 44, 100), 2.0, (1, .98, .94), .05), ("SUN", at(-144, 11, 100), 1.8, (.94, .98, 1), .05)], (.4, .62, 1), .34


def Cyber():
    """flight section 9: a mothership of blocks up the flight path (azimuth 0, 31 up), its small ones and rings of light about it, over a floor of
    square slabs with lines of light between them"""
    p = pile(((56, 20, 124), (104, 46, 182), (126, 60, 200), (206, 128, 250)), 1500, -200, 1.2, 191)
    for az, el, wide, crowd in ((-52, 22, 26, BANK), (47, 27, 24, WISP), (-28, 54, 22, WISP), (74, 17, 28, BANK), (102, 36, 26, WISP), (138, 18, 28, BANK), (-84, 34, 26, WISP), (-122, 17, 28, BANK), (166, 32, 26, WISP), (-162, 24, 26, BANK)):
        cloud(p, az, el, wide, crowd, 2600)
    n = drift(lambda d: (smooth(.36, .8, wash(d, 94, 2.0, .85)) - .62) / .38, (((92, 30, 160), (146, 58, 208), .42), ((160, 50, 194), (222, 106, 236), .42), ((70, 164, 182), (150, 244, 232), .46)), 196, 1.9, low=6)
    MINT, ROSE, HULL, DARK = ((60, 220, 150), (170, 255, 214)), ((150, 80, 250), (206, 160, 255)), ((92, 78, 160), (176, 160, 232)), ((50, 38, 104), (96, 78, 168))
    w, on = Pile(None, 192, bevel=.18), Pile(None, 193, bevel=.18)
    on.glow = 1.1
    R, c0 = 1400 * math.tan(math.radians(19)), at(0, 32, 1400)
    G = Matrix.Rotation(math.radians(24), 3, "X")                                          # its top leans to the player, so one sees more than its belly
    for far, z, broad, tall, tone, to in ((.16, -.2, .34, .1, MINT, on), (.42, -.15, .28, .16, DARK, w), (.68, -.09, .3, .18, HULL, w), (.9, 0, .24, .17, DARK, w), (.72, .11, .34, .16, HULL, w), (.44, .2, .32, .16, DARK, w)):
        n_ = max(6, round(math.tau * far / .19))
        for i in range(n_):
            M = G @ Matrix.Rotation(i / n_ * math.tau, 3, "Z")
            to.h.add(c0 + np.array(M @ Vector((far, 0, z))) * R, (broad * R, math.tau * far * R / n_ * 1.12, tall * R), turned(M), tone)
            if far == .9:
                on.h.add(c0 + np.array(M @ Vector((1.02, 0, 0))) * R, (.07 * R, .09 * R, .08 * R), turned(M), MINT if i % 2 else ROSE)
    ball(w, 0, 32, 1, 3, lambda x, y, z: (HULL, False))                                     # keeps the lens' line to the dome closed
    for i in range(9):
        for j in range(9):
            for k in range(5):
                q = np.array((i - 4, j - 4, k + .3))
                if 3.1 < np.linalg.norm(q) < 4.4:
                    w.h.add(c0 + np.array(G @ Vector((*(q[:2] * .085), .27 + q[2] * .07))) * R, (.088 * R, .088 * R, .073 * R), turned(G), ((120, 84, 226), (206, 180, 255)))
    for az, el, s in ((-48, 40, 2.6), (44, 28, 2.3), (-92, 16, 2.4), (86, 46, 2.1), (136, 16, 2.8), (-136, 42, 2.3), (180, 26, 2)):      # the small ships
        c, t, M = at(az, el, 1300), 1300 * math.tan(math.radians(s)), frame(az, el) @ Matrix.Rotation(math.radians(20), 3, "X")
        for i in range(8):
            T = M @ Matrix.Rotation(i / 8 * math.tau, 3, "Z")
            w.h.add(c + np.array(T @ Vector((.62, 0, 0))) * t, (.72 * t, .56 * t, .26 * t), turned(T), HULL if i % 2 else DARK)
            on.h.add(c + np.array(T @ Vector((1.0, 0, -.02))) * t, (.1 * t, .2 * t, .13 * t), turned(T), MINT)
        w.h.add(c + np.array(M @ Vector((0, 0, .2))) * t, (.78 * t, .78 * t, .5 * t), turned(M), ((130, 86, 232), (206, 176, 255)))
        on.h.add(c + np.array(M @ Vector((0, 0, -.16))) * t, (.5 * t, .5 * t, .16 * t), turned(M), MINT)
    for az, el, far, roll, flat in ((-30, 18, 4.5, 10, .32), (28, 14, 3.6, -14, .3), (-64, 34, 3.2, 20, .4), (60, 38, 3.8, -8, .36), (110, 22, 4.2, 6, .3), (-112, 26, 4, -12, .34), (160, 34, 3.6, 16, .38), (-160, 18, 3.4, -6, .3), (14, 56, 2.6, 4, .45), (-18, 46, 2.2, -10, .4)):
        M, k = frame(az, el) @ Matrix.Rotation(math.radians(roll), 3, "Y") @ Matrix.Rotation(math.asin(flat), 3, "X"), 1300 * math.radians(1)
        for i in range(26):                                                                 # a ring of light
            T = M @ Matrix.Rotation(i / 26 * math.tau, 3, "Z")
            on.h.add(at(az, el, 1300) + np.array(T @ Vector((far * k, 0, 0))), (.55 * k, math.tau * far * k / 26 * .84, .55 * k), turned(T), ROSE if i % 13 == 0 else MINT)
    net = Pile(None, 197)
    net.glow = .8
    g, a = Pile(lambda c, z0, z1: ((44, 20, 96), (84, 44, 156)) if patches(c[0] / 90, c[1] / 90) > .1 else ((36, 16, 82), (68, 34, 134)), 195, tilt=0, bevel=.12), 72
    for i, j in np.ndindex(44, 44):
        g.h.add(((i - 21.5) * a, (j - 21.5) * a, -138), (.93 * a, .93 * a, 16))
    g.h.add((0, 0, -146), (16000, 16000, 8), bevel=0)
    for i in range(-40, 41):                                                                # lines of light in the joints
        net.h.add((i * a, 0, -130), (2.8, 80 * a, 1), (0, 0, 0), ((150, 80, 250), (176, 104, 255)), 0)
        net.h.add((0, i * a, -130), (80 * a, 2.8, 1), (0, 0, 0), ((60, 230, 140), (96, 255, 166)), 0)
    return [p, *n, w, on, g, net], [("SUN", at(-126, 40, 100), 1.7, (.86, .8, 1), .06), ("SUN", at(30, 24, 100), .7, (1, .6, .94), .1), ("POINT", at(0, 12, 900), 1.6e7, (.5, 1, .76), 60)], (.5, .3, 1), .4


def Horizon():
    """flight section 10: a black hole (15 right, 35 up) in a wheel of burning blocks, boulders falling in, dust of violet and amber, a dark plain
    with light in its cracks"""
    n = drift(lambda d: (smooth(.36, .8, wash(d, 104, 2.2, .85)) - .5 - .7 * smooth(34, 24, np.degrees(np.arccos(np.clip(d @ sky(15, 35), -1, 1))))) / .5,
              (((56, 26, 120), (92, 52, 172), .4), ((98, 42, 146), (152, 76, 196), .4), ((160, 66, 142), (222, 122, 162), .42), ((214, 116, 92), (255, 196, 130), .46)), 201, 1.9)
    k, w = Pile(None, 202, bevel=.16), Pile(None, 203, bevel=.18)
    k.glow, w.glow = 0, .5
    G, c0, R, s = ball(k, 15, 35, 13, 13, lambda x, y, z: (((4, 2, 10), (14, 8, 28)), False), (43, -14, 0), 1500)
    FIRE = ((255, 236, 170), (255, 252, 232)), ((255, 190, 84), (255, 232, 150)), ((250, 124, 50), (255, 186, 96)), ((206, 62, 86), (248, 118, 110)), ((120, 42, 142), (182, 84, 190))
    ring(w, (G, c0, R, s), ((1.72, .22, FIRE[0]), (1.98, .26, FIRE[1]), (2.26, .32, FIRE[2]), (2.64, .34, FIRE[3]), (3.04, .36, FIRE[4]), (3.42, .3, ((78, 34, 132), (128, 66, 184)))))
    view = Vector(at(15, 35, 1)).to_track_quat("Z", "Y").to_matrix()                        # the light bent round it, seen from everywhere as a circle
    ring(w, (view, c0, R, s), ((1.15, .15, FIRE[0]), (1.33, .19, FIRE[1]), (1.51, .15, FIRE[2])))
    m, hot = Pile(((44, 28, 80), (124, 88, 176)), 204, tilt=13, bevel=.17), Pile(EMBER, 205, bevel=.16)
    hot.glow = .6
    for az, el, size in ((-22, 26, 2.8), (-6, 50, 2.4), (44, 20, 2.7), (56, 50, 2.3), (-40, 44, 2.4), (30, 64, 2), (-56, 18, 2.8), (76, 34, 2.6), (-12, 13, 2.2), (110, 20, 2.8), (-100, 30, 3), (150, 40, 2.6), (-150, 22, 2.8)):
        c, t = at(az, el, 1200), 1200 * math.tan(math.radians(size))
        to = c0 / np.linalg.norm(c0) - c / np.linalg.norm(c)
        to = to / np.linalg.norm(to)
        head(m, c, 1.05 * t, -at(az, el, 1), (5, 0), (.5, .7))
        for i, (far, b) in enumerate(((.75, .72), (1.3, .54), (1.75, .38), (2.1, .25))):        # drawn out towards the hole, burning
            (hot if i % 2 else m).put(*(c + to * far * t), b * t)
        hot.put(*(c + (to * .35 - at(az, el, 1) * .62) * t), .46 * t)
    g = Pile(lambda c, z0, z1: ((26, 12, 54), (66, 36, 112)) if lands(c, 2.6) < .1 else ((40, 18, 74), (92, 50, 144)), 206, bevel=.08)
    hoops(g, 130, (1, 1.7, 2.7, 4, 5.8, 8.2, 11.4, 15.6, 21, 28, 37, 49, 65, 85))
    return [*n, k, w, m, hot, g, glowing(130, ((255, 150, 58), (255, 190, 92)), .85)], [("POINT", at(15, 35, 1050), 1.5e7, (1, .62, .36), 90), ("SUN", at(180, 40, 100), .9, (.74, .6, 1), .1), ("SUN", at(-60, 60, 100), .5, (.7, .6, 1), .1)], (.46, .3, .9), .42


EMBER = ((206, 74, 30), (255, 164, 70))


def Pantheon():
    """flight section 12: the zodiac wheel in rose gold round the pole star (azimuth 0, 35 up), a ring of columns in teal mist, circles of rose gold
    on the floor, crystals and dust in the night"""
    n = drift(lambda d: (smooth(.36, .8, wash(d, 124, 2.0, .85)) - .6 - .7 * smooth(30, 22, np.degrees(np.arccos(np.clip(d @ sky(0, 35), -1, 1))))) / .45,
              (((14, 78, 116), (30, 122, 152), .4), ((30, 122, 146), (66, 180, 190), .42), ((104, 178, 164), (206, 236, 206), .46)), 221, 1.9, low=15)
    w = Pile(((214, 116, 96), (255, 206, 176)), 222, bevel=.2)
    w.glow = .4
    c0, R = at(0, 35, 1500), 1500 * math.tan(math.radians(18.5))
    view = Vector(at(0, 35, 1)).to_track_quat("Z", "Y").to_matrix()
    world = (view, c0, R, .1 * R)
    ring(w, world, ((1, .085, None), (.41, .07, None)))
    ring(w, (view, c0, R, .055 * R), ((1.12, .035, None),))
    for i in range(12):
        M = view @ Matrix.Rotation(i / 12 * math.tau, 3, "Z")
        for far, long, thick in ((.7, .56, .034), (1.09, .1, .1)):                          # a spoke, and a stud on the rim
            w.h.add(c0 + np.array(M @ Vector((far * R, 0, 0))), (long * R, thick * R, thick * R), turned(M))
    m, gold = Pile(((84, 172, 182), (220, 250, 246)), 223, tilt=2, bevel=.14), Pile(((224, 124, 100), (255, 212, 182)), 224, tilt=0, bevel=.16)
    m.glow, gold.glow = .2, .4
    for i in range(48):
        az, r, u = i * 7.5 + 3.75, 1000, 1000 * math.tan(math.radians(1))
        for z, wide, high in ((-3.4, 3.1, 3.4), (-.4, 2.1, 3.2), (2.6, 2.0, 3.2), (5.6, 2.1, 3.2), (8.4, 2.0, 2.8)):   # a column: its foot and four drums
            m.put(*(at(az, 0, r) + np.array((0, 0, z * u))), u, (wide, wide, high))
        gold.h.add(at(az, 0, r) + np.array((0, 0, 10.5 * u)), (3.2 * u, 3.2 * u, 1.7 * u), (0, 0, -az))
        for k in range(2):                                                                  # the beam over them, a rose-gold edge on it
            a = az + 1.9 + 3.75 * k
            m.h.add(at(a, 0, r) + np.array((0, 0, (12.5 + .25 * (k % 2)) * u)), (4.0 * u, 3.4 * u, 2.4 * u), (0, 0, -a))
            gold.h.add(at(a, 0, r) + np.array((0, 0, 14.1 * u)), (3.9 * u, 4.0 * u, .8 * u), (0, 0, -a))
    for i in range(1, 7):                                                                   # circles and spokes on the floor, round a point ahead
        r = 150 * i
        for k in range(round(math.tau * r / 26)):
            a = k / round(math.tau * r / 26) * math.tau
            gold.h.add((r * math.sin(a), 750 + r * math.cos(a), -135), (23, 8, 9), (0, 0, -math.degrees(a)))
    for i in range(12):
        a = i / 12 * math.tau
        for k in range(5, 32):
            m.h.add((30 * k * math.sin(a), 750 + 30 * k * math.cos(a), -135.5), (5, 25, 7), (0, 0, -math.degrees(a)))
    s = Pile(lambda c, z0, z1: ((8, 50, 78), (20, 88, 112)) if patches(c[0] / 170, c[1] / 170) > 0 else ((10, 60, 88), (28, 106, 128)), 225, bevel=.2)
    plates(s, 138, .006, .7, 0)
    mist = pile(((76, 188, 190), (136, 226, 218), (160, 238, 228), (236, 255, 250)), 120, -90, 1.2, 226)
    mist.glow = .34
    for az, wide, crowd in ((-24, 34, BANK), (27, 32, BANK), (-54, 38, WISP), (60, 36, BANK), (-88, 36, BANK), (92, 40, WISP), (124, 34, BANK), (-122, 38, BANK), (156, 36, WISP), (-156, 34, BANK), (184, 32, BANK)):
        cloud(mist, az, -5.5, wide * .8, crowd, 900)
    q = Pile(((92, 200, 204), (226, 255, 250)), 227, tilt=30, bevel=.16)
    q.glow = .5
    for i in range(16):
        az, el = q.r.uniform(-180, 180), q.r.uniform(18, 70)
        if np.linalg.norm(at(az, el, 1) - at(0, 35, 1)) > .5:
            gem(q, az, el, q.r.uniform(1.4, 2.4), None, cap=gold)
    return [*n, w, m, gold, s, mist, q], [("SUN", at(-122, 42, 100), 2.0, (1, .96, .9), .06), ("SUN", at(-150, 12, 100), 1.2, (.9, 1, .98), .06), ("SUN", at(60, 40, 100), .5, (.8, 1, 1), .1)], (.4, .8, .92), .45


def ThunderEye():
    """the storm's eye (azimuth 0, 37 up): the three arms section_sky.thunder() paints, in blocks, white at the heart, blue at the rim"""
    eye, up = sky(0, 37), np.array((0, 1, 0))
    e1 = np.cross(eye, up) / np.linalg.norm(np.cross(eye, up))

    def arms(d):
        z = d @ eye
        wob = fbm(d * 5 + 3, lattice(77), 4) - .5
        a = np.degrees(np.arccos(np.clip(z, -1, 1))) + 5 * wob
        lum = (.5 + .5 * np.sin(3 * (np.arctan2(d @ np.cross(e1, eye), d @ e1) + .5 * wob) + np.log(a.clip(0) + 2.5) * 6.2)) * smooth(40, 8, a)
        return np.where(z > 0, lum + .16 * smooth(30, 10, a) - .2, -1) / .84
    return drift(arms, WHIRL, 36, 1.7, 2600), [("SUN", at(-50, 70, 100), 1.1, (.86, .96, 1), .1)], (.4, .6, 1), .45


WHIRL = (((30, 66, 170), (48, 104, 210), .4), ((38, 100, 206), (72, 152, 236), .42), ((58, 156, 232), (112, 206, 248), .45), ((112, 206, 246), (184, 240, 255), .48), ((178, 232, 252), (240, 254, 255), .52))


def needle(p, hot, az, top, wide, r=2600):
    """a pillar of rock far off, a glowing crystal on it"""
    H, side = r * math.tan(math.radians(top)) + 160, at(az + 90, 0, 1)
    z, u = 0, 0
    while u < 1:
        s = 2 * r * math.tan(math.radians(wide / 2)) * (1 - .72 * u)
        p.put(*(at(az, 0, r) + side * p.r.uniform(-.08, .08) * s + np.array((0, 0, z + s * .6 - 160))), s, (1, 1, 1.2))
        z += s * .95
        u = z / H
    gem(hot, az, top + 2.6, 3.4, None, r)


def Thunder():
    """Epic's sky and flight section 3: thunderheads under the storm's eye (azimuth 0, 37 up), which lights them from behind"""
    p = pile(((22, 30, 104), (48, 74, 176), (64, 98, 206), (140, 214, 255)), 700, -100, 1.1, 34)
    for az, w, top in ((-23, 7, 16), (24, 8, 19), (-46, 11, 30), (50, 12, 33), (-78, 13, 36), (82, 11, 26), (112, 13, 35), (-112, 11, 27), (146, 12, 31), (-146, 13, 37), (180, 12, 28)):
        tower(p, az, top, 1500 * 1.5 * math.tan(math.radians(w)), 1500, -90)
    s = pile(((20, 26, 92), (36, 54, 140), (48, 74, 168), (118, 178, 248)), 160, -190, 1.1, 35)
    sea(s, under=NADIR)
    n, hot = pile(((24, 32, 92), (40, 58, 136), (48, 72, 156), (96, 150, 224)), 1300, -160, 1, 37), Pile(((90, 220, 255), (206, 252, 255)), 38, bevel=.16)
    hot.glow = .8
    for az, top, wide in ((36, 28, 4.8), (103, 24, 4.4), (-164, 26, 4.6)):                    # in the gaps between the heaps
        needle(n, hot, az, top, wide)
    return [p, s, n, hot], [("POINT", at(0, 37, 1300), 4e7, (.5, .86, 1), 90), ("SUN", at(180, 34, 100), .6, (.7, .74, 1), .1)], (.3, .36, .9), .4


def Gold():
    """the golden hour before the storm (the fall film) and the Solar event: heaps lit from behind by a low sun (azimuth 0, 25 up)"""
    p = pile(((136, 62, 66), (222, 132, 88), (242, 162, 104), (255, 226, 150)), 700, -100, 1.1, 44)
    for az, w, top in ((-34, 8, 17), (33, 9, 20), (-60, 12, 33), (64, 13, 36), (-94, 12, 28), (98, 11, 26), (130, 13, 34), (-130, 13, 36), (164, 12, 27), (-164, 11, 25)):
        tower(p, az, top, 1500 * 1.5 * math.tan(math.radians(w)), 1500, -90)
    s = pile(((150, 74, 66), (232, 146, 92), (248, 178, 112), (255, 232, 166)), 160, -190, 1.2, 45)
    sea(s)
    return [p, s], [("SUN", at(0, 25, 100), 1.9, (1, .82, .5), .05), ("SUN", at(180, 48, 100), 1.0, (1, .8, .68), .1)], (1, .66, .5), .4


def SolarFloor():
    """Divine's one shot straight down (reveal_worlds_art.py fire_floor): five arms of burning cloud wind round the plain, lit from the
    sun's side. A picture as the engine shows a Dn face: right = +Y, down = +X, 45 degrees to its edges"""
    p = pile(((112, 34, 36), (206, 84, 40), (240, 132, 60), (255, 226, 150)), 150, -470, 1.2, 46)
    for arm in range(5):
        s = math.log(.09)
        while s < math.log(1.9):
            d = math.exp(s)
            size = 400 * (.03 + .15 * d) * p.r.uniform(.8, 1.15)
            a = arm / 5 * math.tau + 1.9 * s + p.r.uniform(-.07, .07)
            head(p, (400 * d * math.cos(a), -400 * d * math.sin(a), -420), size, (0, 0, 1), (6, 0), (.42, .62))
            s += .62 * size / (400 * d) / math.hypot(1, 1.9)
    return [p], [("SUN", at(0, 32, 100), 2.4, (1, .84, .56), .05), ("SUN", (0, 0, 100), .7, (1, .74, .6), .1)], (1, .6, .45), .35


def Candy():
    """the gift film and the Sky Tree's rainbow world: pastel heaps either side of two rainbows (azimuth 0 and 180)"""
    p = pile(((206, 140, 200), (250, 192, 214), (255, 216, 224), (255, 250, 244)), 700, -100, 1.3, 64)
    for az, w, top in ((-92, 16, 42), (-64, 11, 27), (-122, 12, 30), (-44, 7, 13), (90, 15, 38), (62, 12, 31), (118, 13, 34), (42, 7, 15), (-146, 8, 15), (144, 8, 17)):
        tower(p, az, top, 1500 * 1.5 * math.tan(math.radians(w)), 1500, -90)
    s = pile(((196, 128, 198), (242, 168, 202), (250, 192, 212), (255, 240, 236)), 160, -190, 1.2, 65)
    sea(s)
    return [p, s], [("SUN", at(30, 34, 100), 1.2, (1, .9, .8), .05), ("SUN", at(180, 42, 100), 1.0, (1, .88, .98), .1)], (.92, .72, .96), .42


def castle(p, az, top, wide, r=1500):
    """a castle of cloud: a keep and a lower tower beside it, in storeys, pillars before their walls, a broad ledge with cloud on one end over each,
    a round head on top"""
    k = 2 * r * math.tan(math.radians(wide / 2)) / 10
    side, to, turn = at(az + 90, 0, 1), -at(az, 0, 1), 1 if az < 0 else -1
    H = r * math.tan(math.radians(top)) / k

    def put(x, y, z, size):
        p.h.add(at(az, 0, r) + side * turn * x * k + to * y * k + np.array((0, 0, z * k)), [s * k * p.r.uniform(.96, 1.04) for s in size], (0, 0, -az + p.r.uniform(-3, 3)))

    def billow(x, y, z, size, n):
        head(p, at(az, 0, r) + side * turn * x * k + to * y * k + np.array((0, 0, z * k)), size * k, to + side * turn * .2 * x + np.array((0, 0, .6)), n, (.42, .6))
    for x, high, w, n in ((-1.5, 1, 4.6, 4), (2.7, .62, 4.0, 2)):
        crown = w * .76
        tall = (H * high - crown * .8) / n
        for i in range(n):
            a, z, way = w * (1 - .1 * i), i * tall, 1 if i % 2 else -1
            put(x, 0, z + tall * .45, (a, a, tall))
            for j in (-1.5, -.5, .5, 1.5):                            # pillars, the shade between them
                put(x + j * a * .27, a * .52, z + tall * .42, (a * .15, a * .2, tall * .86))
            put(x + .14 * way * a, .2, z + tall * .92, (a * 1.5, a * 1.4, tall * .17))
            billow(x + .56 * way * a, a * .45, z + tall * 1.08, a * .42, (5, 0))
            for j in range(4):
                q = a * p.r.uniform(.2, .32)
                put(x + way * (.24 - .3 * j) * a, a * .62, z + tall + q * .3, (q * 1.2, q, q))
        billow(x, 0, H * high - crown * .3, crown, (7, 1))


def streak(p, az, el, long, way, r=2700):
    """a cloud drawn out by the wind, `long` degrees: a flat bank with heads on it, running out in single blocks at its tail; `way` tilts it"""
    M, k, a, turn, u = frame(az, el), math.radians(r), math.radians(way), 1 if az < 0 else -1, .05

    def put(x, y, z, size):
        x = (x - .5) * long * turn
        q = M @ Vector((x * math.cos(a) - z * math.sin(a), y, x * math.sin(a) + z * math.cos(a)))
        p.h.add(at(az, el, r) + np.array(q) * k, [c * k * p.r.uniform(.94, 1.06) for c in size], turned(M @ Euler([math.radians(b) for b in p.r.uniform(-3, 3, 3) - (0, way, 0)]).to_matrix()))
    while u < .74:
        s = long * .165 * (min(1, u / .22) ** .5) * (1 - max(0, u - .3) * 1.35)
        put(u, 0, s * .1, (s * 1.6, s * 1.15, s * .46))
        for i in range(2 if s > .1 * long else 1):
            t = s * (.66, .48)[i] * p.r.uniform(.85, 1.15)
            put(u + (-.02, .055)[i], (-.2, -.38)[i] * s, s * .22 + t * .34, (t * 1.15, t, t * .88))
        u += s * .8 / long
    for x, t in ((.84, .05), (.91, .036), (.97, .024)):
        put(x, 0, long * .012 * p.r.uniform(-1, 1), (long * t * 1.3, long * t, long * t * .8))


def Rainbow():
    """flight section 2 (owner, 2026-12-22: "the artstyle for everything is the same"): a kingdom of cloud castles under two rainbows (azimuth 0 and
    180), cream where the sun lies on them, lilac in the shade, rose clouds drawn out across the top of the sky, a pink sea"""
    p = Pile(air(((164, 148, 244), (244, 200, 238), (255, 222, 214), (255, 246, 214)), 700, -60, 1.6), 171, tilt=9, bevel=.17)
    for az, top, wide in ((-74, 53, 38), (74, 51, 38), (155, 43, 30), (-152, 45, 30)):
        castle(p, az, top, wide)
    for az, el, wide, crowd in ((-49, -4, 24, DOME), (-74, -4, 44, BANK), (-103, -4, 40, STACK), (-128, -4, 34, DOME), (-152, -4, 34, BANK), (-112, 17, 24, DOME),
                                (49, -4, 24, DOME), (74, -4, 44, BANK), (102, -4, 42, STACK), (127, -4, 34, DOME), (154, -4, 34, BANK), (110, 19, 25, DOME)):
        cloud(p, az, el, wide, crowd)
    f = Pile(air(((190, 160, 232), (246, 206, 222), (255, 228, 206), (255, 250, 230)), 900, -100, 1.6), 172, tilt=9, bevel=.17)
    for az, el, wide, crowd in ((-34, -2, 19, BANK), (35, -2, 20, BANK), (-25, 7, 13, WISP), (-13, -1, 13, WISP), (3, -1, 7, WISP), (17, -1, 14, BANK), (22, 20, 13, WISP), (-168, -2, 16, BANK), (167, -2, 17, BANK), (180, 5, 12, WISP)):
        cloud(f, az, el, wide, crowd, 2500)
    m = Pile(((226, 158, 218), (255, 212, 226)), 173, bevel=.17)
    for az, el, long, way in ((-43, 52, 40, -20), (-17, 47, 18, -13), (-7, 42, 9, -8), (40, 53, 46, 16), (47, 33, 32, 12), (-47, 30, 28, -12), (100, 60, 40, 10), (-104, 60, 40, -14), (124, 34, 32, 10), (-126, 36, 32, -10), (150, 57, 36, 14), (-150, 58, 36, -14), (178, 50, 34, 8)):
        streak(m, az, el, long, way)
    s = pile(((190, 92, 168), (218, 128, 184), (228, 150, 194), (244, 190, 210)), 160, -190, 1.2, 174)
    sea(s, under=NADIR)
    p.glow, f.glow, m.glow = .2, .26, .3
    return [p, f, m, s], [("SUN", at(-14, 58, 100), 1.7, (1, .92, .76), .05), ("SUN", at(118, 40, 100), 1.35, (1, .91, .76), .1), ("SUN", at(-122, 38, 100), 1.35, (1, .91, .76), .1), ("SUN", at(180, 34, 100), .6, (1, .92, .9), .1)], (.74, .7, 1), .54


def Eclipse():
    """the Eclipse event: violet heaps round a black sun (azimuth 0, 25 up) whose corona lights their edges"""
    p = pile(((56, 32, 108), (112, 66, 172), (138, 86, 198), (250, 190, 244)), 700, -100, 1.1, 54)
    for az, w, top in ((-32, 8, 16), (35, 9, 21), (-62, 13, 36), (62, 12, 32), (-96, 11, 27), (100, 13, 34), (134, 12, 30), (-132, 13, 37), (168, 12, 27), (-168, 11, 24)):
        tower(p, az, top, 1500 * 1.5 * math.tan(math.radians(w)), 1500, -90)
    s = pile(((52, 30, 104), (94, 58, 160), (118, 76, 188), (226, 160, 240)), 160, -190, 1.1, 55)
    sea(s)
    return [p, s], [("SUN", at(0, 25, 100), 2.0, (1, .56, .92), .1), ("SUN", at(180, 48, 100), .8, (.8, .66, 1), .1)], (.5, .3, .9), .42


def Dawn():
    """Sacred: morning above the clouds, the sun behind the stage"""
    p = pile(((206, 150, 190), (248, 198, 184), (252, 210, 192), (255, 244, 224)), 700, -100, 1.3, 41)
    for az, w, top in ((172, 16, 28), (-150, 12, 24), (124, 14, 34), (-116, 13, 30), (-82, 11, 36), (84, 12, 34), (-56, 9, 25), (57, 9, 28)):
        tower(p, az, top, 1500 * 1.5 * math.tan(math.radians(w)), 1500, -90)
    s = pile(((190, 138, 180), (244, 184, 168), (250, 200, 176), (255, 240, 214)), 160, -190, 1.2, 42)
    sea(s)
    return [p, s], [("SUN", at(0, 24, 100), 1.3, (1, .86, .66), .05), ("SUN", at(180, 46, 100), 1.4, (1, .88, .9), .1)], (.86, .7, .92), .42


def Night():
    """Celestial: the still night over a sea of cloud, the light of its stars from above"""
    s = pile(((26, 42, 108), (54, 90, 170), (74, 118, 196), (176, 214, 250)), 160, -190, 1.2, 86)
    sea(s)
    return [s], [("SUN", at(-40, 48, 100), 1.7, (.74, .86, 1), .05)], (.34, .46, .95), .45


MARBLE, GOLD = ((236, 206, 204), (255, 250, 242)), ((242, 176, 66), (255, 228, 130))


def shrine(p, az, el, wide, r=2400):
    """a small marble isle in the sky: its rock in steps down to a point, a cypress, pillars under a gold roof"""
    u, M = 2 * r * math.tan(math.radians(wide / 2)) / 5, frame(az, el) @ Matrix.Rotation(math.radians(12), 3, "X")
    turn = p.r.choice((-1, 1))

    def put(x, y, z, size, tone):
        p.h.add(at(az, el, r) + np.array(M @ Vector((turn * x, y, z))) * u, [s * u for s in size], turned(M), tone)
    for w, z, high, tone in ((5, 0, .5, MARBLE), (4.2, -.7, 1, ROCK2), (3, -1.6, 1, ROCK2), (1.7, -2.5, 1, ROCK2), (.8, -3.3, .9, ROCK2)):
        for x in np.arange(-w / 2 + .5, w / 2, 1):
            put(x, 0, z + p.r.uniform(-.1, .1) * (z < 0), (1.05, w * .7, high), tone)
    for x in (-.9, -.1, .7, 1.5):
        put(x, -.6, 1.0, (.32, .32, 1.6), MARBLE)
    put(.3, 0, 1.0, (2.2, .8, 1.5), ((196, 160, 170), (232, 206, 204)))
    for w, z in ((3.2, 1.95), (2.3, 2.35), (1.2, 2.75)):
        put(.3, -.1, z, (w, w * .7, .44), GOLD)
    for z, s in ((.8, .7), (1.4, .55), (1.9, .35)):
        put(-1.9, -.2, z, (s, s, .8), CYPRESS)


ROCK2, CYPRESS = ((206, 166, 170), (246, 218, 206)), ((74, 108, 70), (142, 172, 98))


def Olympus():
    """flight section 11: the marble mountain of the gods (azimuth 0) in terraces, a round temple with a gold dome on top, the sun behind it; towers
    of cream cumulus either side, small isles with shrines, a golden sea"""
    p = pile(((246, 180, 154), (255, 222, 188), (255, 238, 210), (255, 252, 240)), 700, -100, 1.3, 115)
    for az, w, top in ((166, 15, 26), (-152, 11, 22), (118, 13, 30), (-110, 12, 28), (-70, 8, 24), (74, 8, 28), (-41, 10, 38), (43, 11, 44)):
        tower(p, az, top, 1500 * 1.5 * math.tan(math.radians(w)), 1500, -90)
    for az, el, wide in ((-26, 55, 15), (24, 60, 13), (-72, 48, 19), (68, 54, 17), (-118, 52, 18), (112, 47, 20), (156, 55, 17), (-164, 49, 19)):
        cloud(p, az, el, wide, WISP)
    for az, wide in ((-29, 13), (-16, 8), (-5, 10), (8, 8), (19, 11), (31, 13)):                             # the mountain rises out of cloud
        cloud(p, az, -2.6, wide, BANK, 1500)
    s = pile(((236, 158, 128), (250, 200, 154), (255, 218, 176), (255, 244, 220)), 160, -190, 1.2, 116)
    sea(s, under=NADIR)
    m = Pile(None, 117, bevel=.13)
    r, rad = 2600, 2600 * math.radians(1)
    steps = (0, 3.5, 6.7, 9.6, 12.2, 14.6, 16.8, 18.9, 20.9, 22.8, 24.6, 26.3)          # the terraces, lower and lower
    for n in range(11):                                               # a wall of blocks round the front of each, spurs in it, a gold edge on the upper ones
        el, tall = (steps[n] + steps[n + 1]) / 2, steps[n + 1] - steps[n]
        w, z = 4.4 + 33 * (1 - (steps[n] / 26.3) ** (1 / 1.75)), r * math.tan(math.radians(el))
        high = tall * rad / math.cos(math.radians(el)) ** 2
        for k, t in enumerate(np.arange(-90, 90.1, 54 * tall / w)):
            side, away = math.sin(math.radians(t)), math.cos(math.radians(t))
            spur = math.cos(math.radians(5.2 * t + 14 * n / 10)) * (1 - .8 * n / 10)
            c = np.array((side * w * rad, r - away * w * rad * .5, z)) + np.array((side, -away, 0)) * (.1 * w * spur + m.r.uniform(-.3, .3)) * rad
            lit = (.9 + .1 * spur) * (.9 + .1 * n / 10) * m.r.uniform(.96, 1)
            m.h.add(c, (tall * 1.05 * rad, tall * 1.3 * rad, high * m.r.uniform(1.0, 1.14)), (0, 0, t + m.r.uniform(-8, 8)), [[q * lit for q in half] for half in MARBLE])
            if m.r.random() < .3 and n < 8:                           # a boulder of the slope
                m.h.add(c + np.array((side, -away, 0)) * tall * .62 * rad + np.array((0, 0, -.2 * high)), [tall * rad * m.r.uniform(.45, .7)] * 3, tuple(m.r.uniform(-14, 14, 3)), [[q * lit for q in half] for half in MARBLE])
            if n > 5:
                m.h.add(c + np.array((0, -.3 * rad, high * .54)), (tall * 1.1 * rad, tall * 1.35 * rad, .24 * rad), (0, 0, t), GOLD)
                if (k + n) % 3:                                       # a colonnade before the wall
                    for q in (-.3, 0, .3):
                        m.h.add(c + np.array((away * q * tall * rad, (side * q - .72) * tall * rad, -.1 * high)), (.13 * tall * rad, .15 * tall * rad, high * .8), (0, 0, t), ((240, 220, 212), (255, 252, 246)))
            elif spur < .3 and m.r.random() < .34:                    # cypresses on the ledges between the spurs
                q = m.r.uniform(.8, 1.15)
                for up, wide in ((.45, .8), (1.15, .66), (1.8, .4)):
                    m.h.add(c + np.array((0, -.5 * tall * rad, high * .5 + up * q * rad)), (wide * q * rad, wide * q * rad, .85 * q * rad), (0, 0, m.r.uniform(0, 45)), CYPRESS)
    temple = Pile(None, 121, bevel=.13)                                   # the temple, darker than the sun behind it
    top = r * math.tan(math.radians(26.6))
    up = rad / math.cos(math.radians(28)) ** 2
    for i in range(3):
        temple.h.add((0, r - 40, top + i * .5 * up), ((9.6 - 1.1 * i) * rad, (7 - i) * rad, .56 * up), (0, 0, 0), ((224, 186, 170), (255, 240, 220)))
    temple.h.add((0, r - 20, top + 2.9 * up), (4.4 * rad, 3 * rad, 3.6 * up), (0, 0, 0), ((150, 104, 116), (186, 134, 130)))
    for i in range(9):
        t = math.radians(-84 + 21 * i)
        temple.h.add((3.1 * rad * math.sin(t), r - 40 - 2.6 * rad * math.cos(t), top + 2.9 * up), (.5 * rad, .5 * rad, 3.4 * up), (0, 0, math.degrees(t)), ((230, 188, 164), (255, 236, 210)))
    temple.h.add((0, r - 40, top + 4.9 * up), (7.6 * rad, 6.4 * rad, .7 * up), (0, 0, 0), ((224, 180, 158), (255, 234, 206)))
    g = Pile(None, 118, bevel=.2)
    g.glow = .2
    for w, z, high in ((6.7, 5.55, .8), (5.7, 6.3, 1.0), (4.3, 7.1, .9), (2.5, 7.8, .8), (.7, 8.5, 1.0)):
        g.h.add((0, r - 40, top + z * up), (w * rad, w * rad * .85, high * up), (0, 0, 0), GOLD)
    f = Pile(None, 119, bevel=.2)
    f.glow = 1
    for x, z, w in ((0, 9.5, .95), (-.35, 10.0, .55), (.3, 10.3, .5), (0, 10.8, .36)):
        f.h.add((x * rad, r - 40, top + z * up), (w * rad, w * rad, w * up), (0, 45, 0), ((255, 150, 40), (255, 236, 150)))
    q = Pile(None, 120, bevel=.14)
    for az, el, wide in ((-26, 40, 6), (-88, 26, 8), (56, 34, 7), (97, 15, 10), (134, 26, 8), (-132, 20, 9), (150, 38, 6), (-178, 21, 10), (22, 43, 6.5), (-60, 50, 6)):
        shrine(q, az, el, wide)
    p.glow, s.glow, m.glow, q.glow = .24, .15, .36, .3
    return [p, s, m, temple, g, f, q], [("SUN", at(0, 31, 100), 1.1, (1, .9, .66), .05), ("SUN", at(156, 42, 100), 1.66, (1, .95, .84), .1), ("SUN", at(-100, 26, 100), .5, (1, .88, .86), .1)], (1, .88, .82), .47


def banks(p, rows, r=1500):
    for row in rows:
        cloud(p, *row, r)


def SolarSky():
    """the Solar event: the golden hour as it was painted, in blocks: burnt heaps with gold on every edge that sees the sun (azimuth 0, 25 up), red
    and gold clouds drawn out over the top, a golden sea"""
    p = Pile(air(((92, 30, 40), (156, 62, 46), (206, 108, 54), (255, 212, 110)), 760, -60, 1.35), 181, tilt=9, bevel=.17)
    banks(p, ((-29, -4, 20, BANK), (-47, -4, 32, DOME), (-78, -4, 44, STACK), (-60, 15, 25, DOME), (-88, 20, 32, DOME), (-114, -4, 36, DOME), (-148, -4, 30, BANK),
              (28, -4, 20, BANK), (46, -4, 34, DOME), (78, -4, 46, STACK), (59, 16, 26, DOME), (91, 19, 34, STACK), (117, -4, 36, DOME), (150, -4, 30, BANK), (180, -4, 26, DOME)))
    f = Pile(air(((150, 58, 46), (214, 110, 56), (240, 152, 72), (255, 224, 130)), 900, -100, 1.6), 182, tilt=9, bevel=.17)
    banks(f, ((-18, -1, 13, BANK), (19, -1, 14, BANK), (-8, -1, 8, WISP), (10, -1, 7, WISP), (-24, 8, 11, WISP), (25, 7, 12, WISP), (165, 6, 12, WISP), (-166, 5, 12, WISP)), 2500)
    m = Pile(((196, 78, 50), (255, 190, 96)), 183, bevel=.17)
    for az, el, long, way in ((-31, 45, 34, -17), (-13, 40, 16, -11), (30, 46, 36, 16), (13, 42, 14, 9), (-60, 57, 34, -12), (64, 58, 36, 10), (-104, 48, 34, -10), (108, 46, 34, 10), (150, 40, 30, 8), (-148, 42, 32, -8), (0, 66, 24, 4)):
        streak(m, az, el, long, way)
    s = pile(((132, 62, 44), (180, 100, 52), (204, 130, 64), (246, 200, 118)), 160, -190, 1.2, 184)
    sea(s, under=NADIR)
    p.glow, f.glow, m.glow, s.glow = .1, .2, .2, .1
    return [p, f, m, s], [("SUN", at(0, 25, 100), 2.0, (1, .8, .44), .05), ("POINT", at(0, 26, 1000), 5e7, (1, .76, .4), 60), ("SUN", at(180, 44, 100), .6, (1, .7, .56), .1)], (1, .54, .44), .3


def StormSky():
    """Zeus Storm: thunderheads as they were painted, in blocks: violet heads with cold light behind them, brightest up the flight path (azimuth 0),
    a ring of dark cloud overhead with the night in it"""
    p = Pile(air(((34, 26, 98), (74, 56, 160), (112, 84, 200), (196, 156, 246)), 760, -60, 1.5), 191, tilt=9, bevel=.17)
    banks(p, ((-31, -4, 24, STACK), (-66, -4, 32, DOME), (-78, 14, 28, STACK), (-92, -4, 34, DOME), (-128, -4, 34, STACK), (-146, 13, 26, DOME), (-152, -4, 28, DOME),
              (31, -4, 25, STACK), (67, -4, 32, DOME), (77, 15, 29, STACK), (91, -4, 34, DOME), (128, -4, 34, STACK), (147, 14, 26, DOME), (152, -4, 28, DOME)))
    f = Pile(air(((36, 60, 150), (58, 124, 212), (92, 190, 240), (206, 252, 255)), 700, -100, 1.6), 192, tilt=9, bevel=.17)
    banks(f, ((-14, -2, 17, DOME), (15, -2, 18, DOME), (0, -2, 13, BANK), (-7, 9, 8, WISP), (9, 13, 9, WISP), (-48, -2, 26, DOME), (48, -2, 26, DOME), (-51, 13, 15, WISP), (50, 14, 15, WISP), (-109, -2, 26, DOME), (109, -2, 26, DOME), (174, -2, 28, DOME), (-172, 11, 14, WISP)), 2500)
    s = pile(((28, 22, 90), (52, 44, 142), (70, 60, 170), (136, 130, 230)), 160, -190, 1.1, 193)
    sea(s, under=NADIR)
    t = pile(((28, 20, 86), (58, 42, 134), (74, 54, 160), (128, 92, 208)), 900, 380, .8, 194)
    hole = at(0, 62, 1)
    e1, e2 = at(90, 0, 1), at(180, 28, 1)
    for off, size, n in ((26, 130, 19), (37, 200, 18), (52, 270, 17)):         # rings round the hole that looks into the night, thinner to its edge
        for i in range(n):
            a, o = math.tau * (i + t.r.uniform(-.2, .2)) / n, math.radians(off + t.r.uniform(-2, 2))
            q = hole * math.cos(o) + (e1 * math.cos(a) + e2 * math.sin(a)) * math.sin(o)
            if off < 30 or q[2] > (.66 if off > 50 else .6):        # the outer ones not in front, where the light is
                head(t, q * 900, size * t.r.uniform(.9, 1.15), -q, (6, 0), (.42, .62))
    p.glow, f.glow, t.glow = .2, .4, .2
    glows = ((0, 14, 1.4), (50, 15, 1), (-50, 15, 1), (109, 14, .9), (-109, 14, .9), (180, 12, .9))
    return [p, f, s, t], [("POINT", at(az, el, 2000), 6e7 * k, (.4, .92, 1), 70) for az, el, k in glows] + [("POINT", at(az, el + 8, 1000), 1e7 * k, (.36, .86, 1), 50) for az, el, k in glows] + [("SUN", at(180, 56, 100), 1.0, (.9, .66, 1), .1)], (.34, .24, .74), .42


def EclipseSky():
    """the Eclipse event: dusk round the black sun (azimuth 0, 25 up) as it was painted, in blocks: plum and violet heaps, rose light on every edge
    that sees the corona, thin clouds drawn out beside it, a violet sea"""
    p = Pile(air(((52, 24, 98), (104, 44, 142), (148, 74, 178), (255, 196, 238)), 760, -60, 1.45), 201, tilt=9, bevel=.17)
    banks(p, ((-31, -4, 22, BANK), (-52, -4, 34, DOME), (-82, -4, 44, STACK), (-64, 15, 27, DOME), (-91, 21, 32, DOME), (-118, -4, 36, DOME), (-150, -4, 30, BANK),
              (32, -4, 22, BANK), (51, -4, 34, DOME), (81, -4, 46, STACK), (63, 16, 27, DOME), (93, 20, 34, STACK), (119, -4, 36, DOME), (151, -4, 30, BANK), (180, -4, 26, DOME)))
    f = Pile(air(((110, 58, 170), (196, 96, 206), (240, 144, 222), (255, 220, 244)), 900, -100, 1.6), 202, tilt=9, bevel=.17)
    banks(f, ((-19, -1, 15, BANK), (20, -1, 16, BANK), (-8, -1, 8, WISP), (9, 1, 8, WISP), (164, 6, 12, WISP), (-165, 5, 13, WISP)), 2500)
    m = Pile(((118, 62, 176), (248, 170, 236)), 203, bevel=.17)
    for az, el, long, way in ((-28, 39, 23, -15), (30, 38, 25, 14), (-108, 46, 32, -10), (112, 45, 32, 10), (152, 38, 28, 8), (-150, 40, 30, -8), (-52, 53, 26, -12), (56, 54, 28, 10)):
        streak(m, az, el, long, way)
    s = pile(((56, 32, 118), (96, 58, 168), (118, 78, 190), (196, 142, 238)), 160, -190, 1.1, 204)
    sea(s, under=NADIR)
    p.glow, f.glow, m.glow = .16, .32, .28
    return [p, f, m, s], [("SUN", at(0, 25, 100), 3.4, (1, .62, .9), .05), ("POINT", at(0, 26, 1000), 9e7, (1, .56, .86), 60), ("SUN", at(180, 46, 100), .6, (.86, .66, 1), .1)], (.56, .32, .92), .34


def show(name):
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    piles, lights, air_, dim = globals()[name]()
    mat = bpy.data.materials.new("cloud")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf, vc = nt.nodes["Principled BSDF"], nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    for to in ("Base Color", "Emission Color"):
        nt.links.new(vc.outputs[0], bsdf.inputs[to])
    bsdf.inputs["Roughness"].default_value = .6
    bsdf.inputs["Specular IOR Level"].default_value = 0 if name in MATT else .2
    for i, p in enumerate(piles):                  # a picture needs no fused skin: the blocks as they stand, coloured and shaded like Heap.mesh
        info, col, nor = [], [], []
        me = p.h._body(p.h.blocks, info, "c%d" % i)[0].data
        for _, w, n, z0, z1, lo, hi, _ in info:
            k = np.clip((w[:, 2:3] - z0) / max(z1 - z0, 1e-6), 0, 1)
            c = (lo * (1 - k) + hi * k) / 255
            col.append(np.concatenate([np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4), np.ones((len(c), 1))], 1))
            nor.append(n / np.linalg.norm(n, axis=1)[:, None])
        me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER").data.foreach_set("color", np.concatenate(col).ravel())
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.normals_split_custom_set([tuple(q) for q in np.concatenate(nor)])
        own = mat.copy()
        own.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = getattr(p, "glow", .16)
        me.materials.append(own)
        print(name, i, len(p.h.blocks), "blocks", flush=True)
    sc = bpy.context.scene
    for kind, where, power, color, size in lights:
        d = bpy.data.lights.new("l", kind)
        d.energy, d.color = power, color
        setattr(d, "angle" if kind == "SUN" else "shadow_soft_size", size)
        o = bpy.data.objects.new("l", d)
        o.location, o.rotation_euler = where, (-Vector(where)).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(o)
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    back = sc.world.node_tree.nodes["Background"].inputs
    back[0].default_value, back[1].default_value = (*air_, 1), dim
    wide, low, high, px = VIEW.get(name, WHOLE if name in FULL else ROUND)
    cam = bpy.data.cameras.new("c")
    cam.type, cam.clip_end = "PANO", 9000
    pano = cam if hasattr(cam, "panorama_type") else cam.cycles
    pano.panorama_type = "EQUIRECTANGULAR"
    pano.latitude_min, pano.latitude_max = math.radians(low), math.radians(high)
    pano.longitude_min, pano.longitude_max = math.radians(-wide), math.radians(wide)
    down = name == "SolarFloor"
    if down:
        cam.type, cam.angle = "PERSP", math.pi / 2
    sc.camera = bpy.data.objects.new("c", cam)
    sc.camera.rotation_euler = (0, 0, math.pi / 2) if down else (math.pi / 2, 0, 0)
    sc.collection.objects.link(sc.camera)
    sc.render.engine, sc.cycles.device = "CYCLES", "CPU"
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = 40 if name == "StormPane" else 14, True, 2
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x = px
    sc.render.resolution_y = 983 if name == "StormPane" else round(px * (high - low) / 360)
    if down:
        sc.render.resolution_x = sc.render.resolution_y = 1024
    sc.render.resolution_percentage = int(os.environ.get("PERCENT", 100))
    st = sc.render.image_settings
    st.file_format, st.color_mode, st.quality = "WEBP", "RGBA", 93
    sc.render.filepath = os.path.abspath(os.path.join(RAW, "Clouds%s.webp" % (name + os.environ.get("TAG", ""))))
    bpy.ops.render.render(write_still=True)


for one in [a for a in sys.argv[sys.argv.index("--") + 1:]] if "--" in sys.argv else ("StormPane", "Dawn", "Night", "Olympus"):
    show(one)
