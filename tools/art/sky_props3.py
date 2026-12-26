"""sky_props3 (Day 18): stepped stud-voxel corridor props and megas of sections 15 Starsea Lagoon and 16 First Light
(docs/DAY17_SECTIONS_PETS_DESIGN.md 1.8 and 1.9), four props and a mega each. Its own file so sky_props.py can take
sections 13-14 at the same time; the pipeline is sky_props.py's, unchanged. Headless Blender 4.3 only.

  "<blender.exe>" -b --factory-startup -P tools/art/sky_props3.py -- [Name ...] [views]

No names = all ten. Same contract as sky_props.py (its build / check / views): writes
assets/models/CorridorProps/<Name>.glb + .blend (<Name> vertex colour + <Name>Glow Neon mesh), merges the row into
assets/models/CorridorProps/sky_props.json (ring props carry ring_fit), so tools/sky_props_swap.py <Name> installs them
like the section 10-12 props; "views" writes qa/day3_props/<Name>_views.png (the shared sheet.jpg stays sky_props.py's).
sky_props.py writes the JSON without a lock while another run may write it too, so our rows are checked after the run
and merged back if a parallel write dropped them (tools/art/jsonlock).

One Neon colour per prop: the RAINBOW edge lines of section 16 (Corridor.luau RAINBOW) are vertex colour in the main
mesh. TideRing's main mesh is only water and foam (its pearls are the Glow mesh), so the game can set that MeshPart 0.45
transparent as the doc asks. Section 16 is white on white (doc risk 10): every prop there carries gold, a lavender
shadow ramp and spectrum lines.
"""
import json, math, os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
for _try in range(10):  # another worker may be mid-edit on sky_props.py: wait for a version that imports
    try:
        import sky_props as P  # noqa: E402
        break
    except Exception as e:  # noqa: BLE001
        print("sky_props import failed (%r), retrying" % e)
        time.sleep(3)
else:
    raise SystemExit("sky_props.py does not import")
import jsonlock  # noqa: E402
import voxlib as X  # noqa: E402
from mathutils import Vector  # noqa: E402

box, octa, ring, isle, path, clip, merge, disc, spire = P.box, P.octa, P.ring, P.isle, P.path, P.clip, P.merge, P.disc, P.spire
P.REG.clear()
prop = P.prop

RAINBOW = ((157, 47, 121), (167, 131, 51), (23, 133, 82), (13, 96, 172))  # show as Corridor.luau RAINBOW in section 16's light
ACCENTS = ((33, 139, 47), (157, 47, 126), (13, 132, 177), (13, 96, 172), (80, 122, 179), (149, 35, 127),
           (153, 42, 41), (35, 136, 178), (13, 160, 80), (51, 35, 157), (99, 132, 51), (161, 87, 72),
           (13, 138, 120), (166, 131, 56), (155, 46, 52), (187, 185, 184))  # show as ZonesConfig's accents of sections 1-16


def flat(c):
    return [c, c, c, c]


# sections 15 and 16 are the brightest of the sky (LOOK in section_walls.py): colours are deep in the file, or they wash out white
LAGOON = {"Sand": (236, 160, 136), "SandL": (245, 178, 156), "Stone": (206, 122, 110), "StoneD": (160, 94, 98),
          "Reef": (144, 88, 122), "ReefD": (104, 66, 98), "Coral": (245, 90, 84), "CoralL": (245, 134, 120),
          "Lilac": (178, 94, 166), "LilacL": (240, 145, 195), "Yellow": (245, 143, 77), "YellowL": (245, 172, 118),
          "Anem": (206, 60, 107), "AnemL": (245, 127, 167), "AnemD": (144, 52, 80),
          "Shell": (245, 178, 172), "ShellB": (240, 130, 128), "ShellD": (176, 76, 88),
          "Nacre": (245, 148, 178), "NacreD": (198, 88, 120), "Clam": (240, 92, 88), "ClamD": (186, 64, 70),
          "Gold": (245, 150, 82), "Water": (89, 142, 170), "WaterD": (66, 98, 142), "WaterL": (170, 184, 196),
          "Foam": (240, 200, 210), "Pearl": [(128, 82, 118), (176, 118, 150), (240, 164, 184), (245, 196, 204)],
          "Bubble": (196, 180, 200), "Glint": flat((255, 240, 240))}
LAGOON_ISLE = {"GrassA": "Sand", "GrassB": "SandL", "DirtA": "Stone", "DirtB": "Stone", "DirtC": "StoneD",
               "RockA": "Reef", "RockB": "ReefD"}
# section 16: pearl tones on a lavender shadow ramp (dark, underside, sides, top), deep gold, spectrum, accents
FIRST = {"Pearl": [(66, 54, 112), (100, 86, 138), (154, 148, 156), (172, 168, 168)],
         "PearlD": [(56, 44, 100), (84, 72, 126), (118, 104, 146), (150, 142, 160)],
         "Stone": [(70, 58, 104), (104, 86, 128), (156, 138, 144), (172, 164, 162)],
         "StoneM": [(60, 48, 98), (90, 74, 118), (134, 112, 132), (158, 146, 154)],
         "StoneD": [(50, 40, 88), (74, 60, 108), (100, 84, 124), (134, 122, 146)],
         "Gold": [(92, 56, 30), (124, 78, 40), (166, 122, 48), (186, 146, 66)],
         "GoldD": [(80, 46, 28), (106, 62, 36), (136, 88, 42), (160, 112, 50)],
         "Bark": (64, 44, 46),
         "Leaf": [(100, 60, 26), (128, 82, 36), (166, 124, 46), (190, 154, 66)],
         "LeafD": [(88, 50, 26), (112, 68, 34), (142, 94, 42), (166, 120, 52)],
         "LeafL": [(116, 80, 36), (144, 104, 48), (180, 148, 66), (196, 172, 92)],
         **{"R%d" % n: flat(c) for n, c in enumerate(RAINBOW)},
         **{"A%d" % (n + 1): flat(c) for n, c in enumerate(ACCENTS)}}
PEARL = (255, 240, 220)


def col(v, key, x, y, z0, z1):
    """one-cell column through the cell holding (x, y), cell centres z0..z1"""
    s = v.s
    i, j = math.floor(x / s), math.floor(y / s)
    box(v, key, ((i + 0.1) * s, (j + 0.1) * s, z0), ((i + 0.9) * s, (j + 0.9) * s, z1))


def run(v, key, pts, w=2.0):
    """axis-aligned stepped branch of w x w boxes through integer points (stays cheap: no diagonal stairs)"""
    for a, b in zip(pts, pts[1:]):
        box(v, key, [min(a[i], b[i]) - w / 2 for i in range(3)], [max(a[i], b[i]) + w / 2 for i in range(3)])


def tips(v, light, zmin):
    """the top cell of every column above zmin takes its key's lighter tone (coral tips)"""
    top = {}
    for (i, j, k) in v.cells:
        if (i, j) not in top or k > top[(i, j)]:
            top[(i, j)] = k
    for (i, j), k in top.items():
        key = v.cells[(i, j, k)]
        if key in light and (k + 0.5) * v.s > zmin:
            for d in (0, 1):
                if v.cells.get((i, j, k - d)) == key:
                    v.cells[(i, j, k - d)] = light[key]


# ------------------------------------------------------------------------------------------------ section 15: Starsea Lagoon

@prop(15, PEARL)
def ReefIsle():
    """a chunk of pale sand rock (pearl sand top, sandstone body, lilac reef rock underneath) overgrown with stepped
    branching coral in coral-pink, lilac and yellow (lighter tips), two magenta anemones with pale tentacles, and a small
    open clam holding a glowing pearl at the front"""
    p = P.P(LAGOON)
    isl = p.grid(2.0, isle(18, 2.0, 14, seed=61, divots=5, points=5, lobes=3))
    p.rename(isl, LAGOON_ISLE)
    c = p.grid(1.0)  # roots run 2-3 studs into the sand, clipped below so they always meet it
    run(c, "Coral", ((-5, 3, -2), (-5, 3, 12)))
    run(c, "Coral", ((-5, 3, 4), (-9, 3, 4), (-9, 3, 10)))
    run(c, "Coral", ((-5, 3, 4), (-1, 3, 4), (-1, 3, 8)))
    run(c, "Coral", ((-5, 3, 7), (-5, 7, 7), (-5, 7, 10)))
    run(c, "Lilac", ((5, 5, -2), (5, 5, 11)))
    run(c, "Lilac", ((5, 5, 3), (8, 5, 3), (8, 5, 9)))
    run(c, "Lilac", ((5, 5, 4), (2, 5, 4), (2, 5, 9)))
    run(c, "Lilac", ((8, 5, 6), (8, 7, 6), (8, 7, 7)))
    box(c, "Yellow", (4, -9, -2), (10, -4, 1))
    for x, y, h in ((5, -7, 6), (8, -8, 4), (7, -5, 7), (9, -5, 3)):
        run(c, "Yellow", ((x, y, 0), (x, y, h)))
    run(c, "Coral", ((-6, -5, -2), (-6, -5, 6)))
    run(c, "Coral", ((-6, -5, 2), (-8, -5, 2), (-8, -5, 5)))
    run(c, "Coral", ((-6, -5, 3), (-6, -7, 3), (-6, -7, 5)))
    tips(c, {"Coral": "CoralL", "Lilac": "LilacL", "Yellow": "YellowL"}, 3.0)
    for x, y in ((2, -2), (-4, -1)):  # anemones: a stalk, an oral disc and a ring of tentacles of two heights
        disc(c, "Anem", 1.6, -2, 1.6, (x, y))
        disc(c, "AnemD", 2.1, 2, 2.6, (x, y))
        for n in range(8):
            a = math.tau * n / 8 + 0.2
            col(c, "AnemL", x + 2.6 * math.cos(a), y + 2.6 * math.sin(a), 2, 3.6 + n % 2)
    cx, cy = 0, -9  # the clam: a gold-lipped lower valve, an upright nacre valve behind, the pearl between
    c._fill("Clam", (cx - 4, cy - 3, -2), (cx + 4, cy + 3, 1), lambda x, y, z: ((x - cx) / 3.4) ** 2 + ((y - cy) / 2.6) ** 2 <= 1, None)
    c.paint("Gold", lambda x, y, z: z > 0 and ((x - cx) / 3.4) ** 2 + ((y - cy) / 2.6) ** 2 > 0.55, only=["Clam"])
    c._fill("Nacre", (cx - 4, cy + 1, 0), (cx + 4, cy + 3, 5), lambda x, y, z: cy + 1.5 <= y <= cy + 2.5 and
            ((x - cx) / 3.4) ** 2 + (z / 3.8) ** 2 <= 1, None)
    c.ell("Glow", (cx, cy, 2.0), (1.9, 1.9, 1.9), flat=True)
    clip(c, isl)
    p.prune()
    return p


@prop(15, (255, 244, 224), ring=True)
def TideRing():
    """an open ring of water round the front / back axis: deep aqua inner edge, aqua body, a wavy pale crest on the
    outer edge and white foam along its top arc; ten glowing pearls stud each face (the Glow mesh, so the water mesh
    alone can go 0.45 transparent in the game)"""
    p = P.P(LAGOON)
    g = p.grid(1.0)
    for i in range(-24, 24):
        for k in range(-24, 24):
            x, z = i + 0.5, k + 0.5
            r, a = math.hypot(x, z), math.atan2(z, x)
            out = 21.4 + 1.1 * math.sin(12 * a + 0.6)
            if r < 17.6 or r > out:
                continue
            top = z > 0 and abs(a - math.pi / 2) < 0.95
            key = "Foam" if top and r > out - 1.8 else "WaterL" if r > out - 1.2 else "WaterD" if r < 18.6 else "Water"
            for j in range(-2, 2):
                g.cells[(i, j, k)] = key
    for n in range(10):
        a = math.tau * n / 10 + 0.15
        for sy in (-1, 1):
            g.ell("Glow", (19.8 * math.cos(a), sy * 2.6, 19.8 * math.sin(a)), (1.8, 1.5, 1.8), flat=True)
    p.prune()
    return p


@prop(15, PEARL)
def ShellSpire():
    """a giant auger shell standing upright on a small sand rock: octagonal whorls narrowing up a real helix (each whorl
    steps in, the suture drop sits just right of the front so the body whorl is tallest there), whorls alternating
    pearl-white and rose with a dark suture line; a recessed rose mouth on the front of the body whorl with a raised
    gold lip and a glowing pearl in it"""
    p = P.P(LAGOON)
    g = p.grid(1.0, isle(8, 1.0, 4, seed=71, divots=2, points=2, lobes=1, tier=1))
    p.rename(g, LAGOON_ISLE)
    R0, q, Pp, z0, N = 7.2, 0.8, 2.8, 6.0, 7
    tr = -math.pi / 2 + 0.6

    def u(x, y):
        return ((math.atan2(y, x) - tr) % math.tau) / math.tau

    def whorl(x, y, z):  # (index, 0..1 up the whorl); 0 = the body whorl
        f = (z - z0) / Pp - u(x, y)
        return max(0, math.floor(f) + 1), f - math.floor(f)

    def inside(x, y, z):
        w, _ = whorl(x, y, z)
        if z < 0 or w > N:
            return False
        r = R0 * q ** w * ((0.7, 0.88)[int(z)] if w == 0 and z < 2 else 1.0)
        return abs(x) <= r and abs(y) <= r and abs(x) + abs(y) <= r * 1.55
    t = X.Vox(1.0, {})
    t._fill("Shell", (-8, -8, 0), (8, 8, z0 + Pp * (N + 1)), inside, None)
    top = max(k for (i, j, k) in t.cells)
    box(t, "Shell", (-1, -1, top - 3), (1, 1, top + 2.5))  # a 2 x 2 tip over the slanted last whorl
    t.paint("ShellB", lambda x, y, z: whorl(x, y, z)[0] % 2 == 1)
    t.paint("ShellD", lambda x, y, z: whorl(x, y, z)[0] >= 1 and whorl(x, y, z)[1] < 0.36)
    front = {}
    for (i, j, k) in t.cells:
        if (i, k) not in front or j < front[(i, k)]:
            front[(i, k)] = j
    ax, az, aw, ah = 0.0, 4.6, 2.9, 3.4
    for (i, k), j in front.items():
        e = ((i + 0.5 - ax) / aw) ** 2 + ((k + 0.5 - az) / ah) ** 2
        if e < 1:
            for d in (0, 1):
                t.cells.pop((i, j + d, k), None)
            t.cells[(i, j + 2, k)] = "NacreD"
        elif e < 1.75:
            t.cells[(i, j, k)] = "Gold"
            t.cells[(i, j - 1, k)] = "Gold"
    jc = front[(math.floor(ax), math.floor(az))]
    t.ell("Glow", (ax, jc + 1.2, az - 0.3), (2.2, 2.0, 2.2), flat=True)
    merge(g, t, keep=False)
    p.prune()
    return p


@prop(15, (255, 206, 90))
def PearlStar():
    """a puffy five-armed star of pearl (lavender shadow) with gold glow on its centre and in a row of dots down each arm,
    front and back, inside a bubble: a thin pale aqua hoop round it in its plane, white glints upper left and lower right;
    the arm tips reach into the hoop"""
    p = P.P(LAGOON)
    g = p.grid(0.5)
    Ro, Ri = 8.0, 3.4
    pts = [((Ro, Ri)[n % 2] * math.cos(math.pi / 2 + n * math.pi / 5), (Ro, Ri)[n % 2] * math.sin(math.pi / 2 + n * math.pi / 5))
           for n in range(10)]
    g._fill("Pearl", (-Ro, -2.5, -Ro), (Ro, 2.5, Ro), lambda x, y, z: P.pip(x, z, pts) and
            abs(y) <= 0.6 + 1.3 * max(0.0, 1 - math.hypot(x, z) / Ro), None)

    def dots(x, z):
        rho = math.hypot(x, z)
        if rho < 1.6:
            return True
        a = math.atan2(z, x) - math.pi / 2
        da = a - round(a / (math.tau / 5)) * math.tau / 5
        return abs(rho * math.sin(da)) < 0.6 and any(abs(rho - d) < 0.65 for d in (3.2, 5.0, 6.6))
    g.front_paint("Glow", dots)
    g.front_paint("Glow", dots, from_front=False)
    for i in range(-20, 20):
        for k in range(-20, 20):
            x, z = (i + 0.5) * 0.5, (k + 0.5) * 0.5
            if 7.6 <= math.hypot(x, z) <= 8.6:
                a = math.degrees(math.atan2(z, x))
                for j in (-1, 0):
                    g.cells.setdefault((i, j, k), "Glint" if 112 < a < 158 or -66 < a < -46 else "Bubble")
    p.prune()
    return p


@prop("mega", PEARL)
def GreatPearl():
    """a colossal open clam: a solid coral lower valve with a flat nacre top and gold teeth along its wavy lip, the upper
    valve swung open to stand upright behind (a fan of nacre ribbed from the hinge on a coral back, gold rim), a
    moon-sized glowing pearl (the Glow mesh) resting in it, and four streams of water falling upward from the lip with
    foam at their tops"""
    p = P.P(LAGOON)
    g = p.grid(2.0)
    A, B, C, H = 28.0, 22.0, 10.0, 40.0

    def cell(x, y, z):
        e = (x / A) ** 2 + (y / B) ** 2
        if z <= 0 and e + (z / C) ** 2 <= 1:
            return "Nacre" if z > -2 and e < 0.8 else "Clam"
        if 0 < z <= 4.4 * (0.5 + 0.5 * math.cos(10 * math.atan2(B - y, x))) and 0.74 < e <= 1:
            return "Gold"
        f = (x / A) ** 2 + (z / H) ** 2  # the upright upper valve (planar slabs: a dome cost ~1,500 tris)
        if z <= 0 or not B - 4 <= y <= B + 2 or f > 1:
            return None
        rib = math.floor(math.atan2(z, x) * 5 / math.pi) % 2 == 0
        if y < B - 2:
            return None if f > 0.86 else "Nacre" if rib else "NacreD"
        if f > 0.86:
            return "Gold"
        return ("Clam" if rib else "ClamD") if y < B else "Clam" if rib else None  # the back is a fan of raised ribs too
    for i in range(-15, 15):
        for j in range(-12, 13):
            for k in range(-6, 22):
                key = cell((i + 0.5) * 2, (j + 0.5) * 2, (k + 0.5) * 2)
                if key:
                    g.cells[(i, j, k)] = key
    g.ell("Glow", (0, -1, 10), (12, 12, 12), flat=True)
    for th, h, ph in ((-40, 34, 0), (-140, 30, 2), (8, 26, 1), (172, 38, 3)):
        t = math.radians(th)
        x, y = 2 * round(12.5 * math.cos(t)), 2 * round(9.5 * math.sin(t))
        box(g, "Water", (x - 2, y - 2, 0), (x + 2, y + 2, h))
        g.paint("WaterL", lambda px, py, pz, x=x, y=y, ph=ph: abs(px - x) < 2.1 and abs(py - y) < 2.1 and
                math.floor(pz / 6 + ph * 0.5) % 2 == 0, only=["Water"])
        box(g, "Foam", (x - 2, y - 2, h - 3), (x + 2, y + 2, h))
        g.ell("Foam", (x, y, h + 1), (4.2, 4.2, 3.2), flat=True)
    p.prune(12)
    return p


# ------------------------------------------------------------------------------------------------ section 16: First Light

@prop(16, (255, 204, 80))
def DawnShard():
    """a tall pearl-white octagon crystal (two-tone facets, lavender shadow) on a small rounded pearl-stone foot: gold
    collar and gold band, a stepped point with a gold spark, its gold core (Glow) showing through a recessed slot down
    each flat face, the four corner edges carrying one thin RAINBOW line each (pink, yellow, green, blue), and two small
    leaning crystals with gold tips at its foot"""
    p = P.P(FIRST)
    f = p.grid(1.0)
    f.ell("Stone", (0, 0, -1.2), (6.0, 5.4, 2.2), flat=True)
    f.ell("StoneM", (2.6, 1.6, -2.6), (3.4, 3.2, 1.8), flat=True)
    f.ell("StoneD", (-2.2, -1.2, -2.8), (2.8, 2.6, 1.6), flat=True)
    f.carve(lambda x, y, z: z > 0)
    o = p.grid(0.5)
    octa(o, "GoldD", (0, 0), 4.6, -1, 1.0)
    octa(o, "Pearl", (0, 0), 4.0, 1.0, 24, edge="PearlD")
    octa(o, "Gold", (0, 0), 4.3, 24, 25)
    octa(o, "Pearl", (0, 0), 3.2, 25, 27, edge="PearlD")
    octa(o, "Pearl", (0, 0), 2.3, 27, 29, edge="PearlD")
    octa(o, "Pearl", (0, 0), 1.4, 29, 30.5)
    octa(o, "Glow", (0, 0), 0.6, 30.5, 32)
    for ax in (0, 1):
        o.carve(lambda x, y, z, ax=ax: 3 < z < 22 and abs((y, x)[ax]) < 0.5 and abs((x, y)[ax]) > 3.5)
        o.paint("Glow", lambda x, y, z, ax=ax: 3 < z < 22 and abs((y, x)[ax]) < 0.5 and 3.0 < abs((x, y)[ax]) <= 3.5)
    for (i, j, k), key in list(o.cells.items()):
        x, y, z = (i + 0.5) * 0.5, (j + 0.5) * 0.5, (k + 0.5) * 0.5
        if key in ("Pearl", "PearlD") and 1 < z < 29 and abs(abs(x) - abs(y)) < 0.6 and abs(x) > 1.3:
            o.cells[(i, j, k)] = "R%d" % {(1, 1): 0, (-1, 1): 1, (-1, -1): 2, (1, -1): 3}[(1 if x > 0 else -1, 1 if y > 0 else -1)]
    spire(o, "Pearl", "PearlD", 5.0, 1.4, 0, 10, 1.6, (0.5, 0.15), n=3)
    spire(o, "Pearl", "PearlD", -4.6, -1.6, 0, 7, 1.3, (-0.45, -0.2), n=3)
    clip(o, f)
    p.prune()
    return p


@prop(16, (255, 200, 96), ring=True)
def HaloRing():
    """a thin perfect gold ring round the front / back axis (a thin spectrum line on its inner edge, the RAINBOW colours
    in turn) crossed by a fainter white ring of light (the Glow mesh) tilted 28 degrees about the cross axis, a little
    wider, so the two cross at left and right; turns slowly in the game"""
    p = P.P(FIRST)
    g = p.grid(1.0)
    ring(g, "Glow", (0, 0, 0), 21.9, 23.3, 0.72, rot=(118, 0, 0))
    for i in range(-24, 24):
        for k in range(-24, 24):
            x, z = i + 0.5, k + 0.5
            rho = math.hypot(x, z)
            if 19.9 <= rho <= 22.9:
                key = "R%d" % (math.floor(math.atan2(z, x) / (math.pi / 8)) % 4) if rho < 20.9 else "Gold"
                for j in (-1, 0):
                    g.cells[(i, j, k)] = key
    p.prune()
    return p


@prop(16, (255, 214, 120))
def FirstIsle():
    """a smooth pale islet of rounded pearl stones (a flat-topped cap stone over four hanging stones, gold seams where
    they meet, lavender shadows underneath) with a thin spectrum line round the rim of its top, one tiny tree in gold leaf
    and a gold-rimmed pool of light (the Glow mesh) on top"""
    p = P.P(FIRST)
    g = p.grid(2.0)
    own = {}
    for n, (cc, rr, key) in enumerate((((0, 0, -2), (19, 15, 6), "Stone"), ((-7, 2, -8), (10, 9, 6), "StoneM"),
                                       ((7, -2, -7), (9, 8, 5.5), "Stone"), ((1, 5, -12), (7, 6, 5), "StoneD"),
                                       ((-2, -3, -14), (4.5, 4, 4), "StoneM"))):
        t = X.Vox(2.0, {})
        t.ell(key, cc, rr, flat=True)
        for c, k in t.cells.items():
            if c not in g.cells:
                g.cells[c], own[c] = k, n
    g.carve(lambda x, y, z: z > 2)
    for c, n in own.items():  # gold seams: a later stone's cells where they touch an earlier stone
        if c in g.cells and any(own.get((c[0] + d[0], c[1] + d[1], c[2] + d[2]), n) < n for d in P.N6):
            g.cells[c] = "Gold"
    for (i, j, k), key in list(g.cells.items()):
        if k == 0 and any((i + di, j + dj, k) not in g.cells for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            g.cells[(i, j, k)] = "R%d" % (math.floor(math.atan2(j + 0.5, i + 0.5) / (math.pi / 4)) % 4)
    t = p.grid(1.0)
    box(t, "Bark", (5, 2, 2), (7, 4, 7.6))
    t.ell("Leaf", (6, 3, 10), (3.8, 3.4, 2.8), flat=True)
    t.ell("LeafD", (3.8, 2.6, 8.6), (2.4, 2.2, 1.8), flat=True)
    t.ell("LeafD", (8.2, 3.6, 8.8), (2.4, 2.2, 1.8), flat=True)
    t.ell("LeafL", (6.4, 2.2, 11.8), (2.0, 1.8, 1.3), flat=True)
    disc(t, "Gold", 4.6, 2, 2.6, (-5, -2))
    disc(t, "Glow", 3.4, 2, 2.6, (-5, -2))
    p.prune()
    return p


@prop(16, (255, 208, 110))
def LightSeed():
    """a baby star: a small white-gold orb of light (the Glow mesh) with three short tapered gold rays (one up, two down
    and apart in depth so it reads from any side), each tipped with a spectrum colour, and a thin dark-gold ring round
    the orb facing the front"""
    p = P.P(FIRST)
    g = p.grid(0.5)
    dirs = (Vector((0, 0, 1)), Vector((-0.866, -0.35, -0.5)).normalized(), Vector((0.866, 0.35, -0.5)).normalized())
    for n, d in enumerate(dirs):
        g.cap("Gold", d * 2.0, d * 9.0, 2.0, 0.35, flat=True)
        g.cap("R%d" % (0, 2, 3)[n], d * 7.6, d * 9.0, 0.9, 0.35, flat=True)
    ring(g, "GoldD", (0, 0, 0), 3.7, 4.5, 0.3, rot=(90, 0, 0))
    g.ell("Glow", (0, 0, 0), (3.8, 3.8, 3.8), flat=True)
    p.prune()
    return p


@prop("mega", (255, 238, 176))
def NewbornSun():
    """the newborn sun: a white-gold Neon sphere (with its light beam up and down the axis, the Glow mesh) inside three
    thin gold rings in the three planes, which cross each other and the beam; sixteen tiny stars on the rings, one in
    each section's accent colour in ladder order (section 1 green to section 16 white). The soft glow sprite behind it
    is the game's (as the WarnGlow billboard)"""
    p = P.P(FIRST)
    g = p.grid(2.0)
    c0 = Vector((1, 1, 1))  # a cell centre, so each ring is one cell thick in its own plane
    g.ell("Glow", c0, (12.6, 12.6, 12.6), flat=True)
    box(g, "Glow", c0 - Vector((0.9, 0.9, 28.6)), c0 + Vector((0.9, 0.9, 28.6)))
    axes = ((0, 1, 2), (0, 2, 1), (1, 2, 0))  # (in-plane a, in-plane b, normal) of rings A, B, C
    for i in range(-16, 16):
        for j in range(-16, 16):
            for k in range(-16, 16):
                q = Vector(((i + 0.5) * 2, (j + 0.5) * 2, (k + 0.5) * 2)) - c0
                if any(abs(q[n]) < 0.5 and 25.6 <= math.hypot(q[a], q[b]) <= 28.6 for a, b, n in axes):
                    g.cells[(i, j, k)] = "Gold"
    n = 0
    for (a, b, _), angs in zip(axes, ((30, 60, 120, 150, 210, 330), (40, 140, 220, 250, 320), (50, 110, 130, 230, 310))):
        for t in angs:
            n += 1
            pc = list(c0)
            pc[a] += 27.1 * math.cos(math.radians(t))
            pc[b] += 27.1 * math.sin(math.radians(t))
            cc = tuple(math.floor(pc[m] / 2) for m in range(3))
            g.cells[cc] = "A%d" % n
            for d in P.N6:  # a little 3D plus star; the ring cells along it stay gold
                g.cells.setdefault((cc[0] + d[0], cc[1] + d[1], cc[2] + d[2]), "A%d" % n)
    p.prune(12)
    return p


# ------------------------------------------------------------------------------------------------ run

def build(n):
    """sky_props.build; again if it read sky_props.json while another run was writing it"""
    for k in range(5):
        try:
            return P.build(n)
        except json.JSONDecodeError:
            print("sky_props.json mid-write, rebuilding", n)
            time.sleep(2 + k)
    return P.build(n)


def keep(rows):
    """our rows must be in sky_props.json: merge back (locked, atomic) any a parallel unlocked write dropped; returns them"""
    jp = os.path.join(P.OUT, "sky_props.json")
    for k in range(5):
        try:
            with open(jp, encoding="utf-8") as f:
                data = json.load(f)
        except json.JSONDecodeError:
            time.sleep(1 + k)
            continue
        lost = [n for n, row in rows.items() if data.get(n) != row]
        if lost:
            jsonlock.update(jp, lambda d: {**d, **{n: rows[n] for n in lost}}, {})
            print("JSON re-merged", lost)
        return lost
    raise SystemExit("sky_props.json unreadable")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    unknown = [a for a in args if a not in P.REG and a != "views"]
    if unknown:
        raise SystemExit("unknown prop(s) %s; known: %s" % (unknown, list(P.REG)))
    names = [a for a in args if a in P.REG] or list(P.REG)
    os.makedirs(P.OUT, exist_ok=True)
    rows = {n: build(n) for n in names}
    results = {n: P.check(n) for n in names}
    if "views" in args:
        for n in names:
            keep(rows)  # views() reads the row back from the JSON
            P.views(n, P.REG[n]["glow"])
    time.sleep(2)
    lost = keep(rows)
    print("JSON", "OK" if not lost else "RE-MERGED %s" % lost)
    print("SUMMARY", {n: "PASS" if ok else "FAIL" for n, ok in results.items()})
