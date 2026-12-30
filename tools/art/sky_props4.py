"""sky_props4 (2026-12-26): the frames round the tunnel of sections 7 Mars Magma Core, 8 Saturnian Ice Rings and 9 Cyber
Mothership (Corridor.luau buildBeats), instead of the gold armillary ring all three shared with section 6. None is gold and
none is a thin circle, so nobody takes them for the rings to collect. Pipeline of sky_props.py, as sky_props3.py uses it.
Headless Blender 4.3 only.

  "<blender.exe>" -b --factory-startup -P tools/art/sky_props4.py -- [Name ...] [views]

No names = all three. Writes assets/models/CorridorProps/<Name>.glb + .blend and the row in sky_props.json ("ring" =
RING_FIT and RING_AXIS of Corridor.luau), then bakes the clouds' soft light into the .glb (relight.py), so
tools/sky_props_swap.py <Name> uploads the finished model; "views" writes qa/day3_props/<Name>_views.png.
"""
import json, math, os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import relight  # noqa: E402
import sky_props3 as Q  # noqa: E402  (build and keep: safe beside another run that writes sky_props.json)

P, box = Q.P, Q.box
P.REG.clear()
prop = P.prop

# colours are chosen for the light of their section (LOOK in section_walls.py)
BASALT = {"Basalt": (44, 74, 92), "BasaltL": (84, 108, 118), "BasaltD": (22, 46, 62), "Ash": (150, 160, 156)}
ICE = {"Snow": (250, 250, 248), "Ice": (206, 226, 238), "IceL": (232, 242, 248), "IceD": (150, 178, 210), "Deep": (84, 128, 190), "Frost": (240, 248, 252)}
GATE = {"Hull": (244, 246, 226), "HullM": (196, 214, 196), "Dark": (96, 104, 124), "Violet": (229, 198, 214)}


@prop(7, (220, 80, 35), ring=True)
def DragonRibs():
    """the ribs of a stone dragon: two arches of black basalt on one spine, open below, thick at the top and pointed
    at the ends, a knuckle at every joint and lava in the joints; horns along the spine and at the shoulders"""
    p = P.P(BASALT)
    g = p.grid(1.0)
    for y0, reach, thick, n in ((-3, 140, 6.6, 6), (5, 112, 4.6, 5)):
        for i in range(-31, 31):
            for k in range(-26, 31):
                x, z = i + 0.5, k + 0.5
                r, f = math.hypot(x, z), abs(math.degrees(math.atan2(x, z))) / reach
                if f > 1 or r < 22:
                    continue
                joint = f * n % 1
                lava, knuckle = joint > 0.88 and f < 0.95, joint < 0.3 and f > 0.05
                if r > 22 + thick * (1 - 0.8 * f * f) + (1.2 if knuckle else -1.0 if lava else 0):
                    continue
                half = 2 if f < 0.7 else 1
                for j in range(y0 - half, y0 + half):
                    g.cells[(i, j, k)] = "Glow" if lava else "BasaltL" if knuckle else "Basalt"
    box(g, "BasaltD", (-2, -7, 24), (2, 9, 28))
    for y, h in ((-4, 9), (5, 6)):  # horns on the spine, stepped, leaning back
        for q, (w, a, b) in enumerate(((2, 0, 0.45), (1, 0.45, 1))):
            box(g, "BasaltL" if q < 1 else "Ash", (-w, y - w + q, 28 + round(h * a)), (w, y + w + q, 28 + round(h * b)))
    for s in (-1, 1):  # and one at each shoulder of the bigger rib
        for q, w in enumerate((2, 1)):
            box(g, "BasaltL" if q < 1 else "Ash", (min(s * (24 + 3 * q), s * (28 + 3 * q)), -3 - w, 12 + 3 * q - w), (max(s * (24 + 3 * q), s * (28 + 3 * q)), -3 + w, 13 + 3 * q + w))
    p.prune()
    return p


def cube(g, key, x, y, z, h, d):
    """a block with its edges cut, as the blocks of the clouds"""
    for a, b, c in ((h, d - 1, h - 1), (h - 1, d, h - 1), (h - 1, d - 1, h)):
        box(g, key, (x - a, y - b, z - c), (x + a, y + b, z + c))


@prop(8, (120, 210, 245), ring=True)
def IceBlockRing():
    """a broken ring of deep blue ice with great pale blocks frozen onto it, large and small, snow on their tops, two gaps
    where pieces are missing; frost spikes stand on the upper blocks, icicles hang from the lower ones, a few lit from inside"""
    p = P.P(ICE)
    g = p.grid(1.0)
    row = ((97, 5), (76, 4), (56, 5), (34, 3), (14, 4), (-8, 5), (-34, 4), (-84, 4), (-105, 5), (-128, 4), (-150, 3), (-171, 5), (164, 4), (142, 4))
    for i in range(-30, 30):
        for k in range(-30, 30):
            a = math.degrees(math.atan2(k + 0.5, i + 0.5))
            if 25 <= math.hypot(i + 0.5, k + 0.5) < 28.4 and not -80 < a < -38 and not 101 < a < 138:
                for j in range(-2, 2):
                    g.cells[(i, j, k)] = "Deep"
    at = []
    for a, h in row:  # each as near as the flight window lets it
        u, w, far = math.cos(math.radians(a)), math.sin(math.radians(a)), 24
        while math.hypot(max(abs(round(far * u)) - h, 0), max(abs(round(far * w)) - h, 0)) < 24:
            far += 0.5
        at.append((round(far * u), round(far * w), h))
    for n, (x, z, h) in enumerate(at):
        up = 1 if z > -6 else -1
        for q, (dx, tall) in enumerate(((0, 7), (-3, 4))[:2 if h > 4 else 1 if n % 2 else 0]):
            tall, y = tall + round(3 * P.hsh(n, q, 71)) - 1, (0, -1)[q]
            for w, a, b in ((2, 0, 0.5), (1, 0.5, 1)):
                z0, z1 = z + up * (h - 1 + round(tall * a)), z + up * (h - 1 + round(tall * b))
                box(g, "Glow" if n in (3, 8, 13) else "Frost", (x + dx - w, y - w, min(z0, z1)), (x + dx + w, y + w, max(z0, z1)))
        cube(g, ("Ice", "IceL", "IceD", "IceL")[n % 4], x, (n * 5) % 3 - 1, z, h, h - 1)
    for (i, j, k), key in list(g.cells.items()):
        if key in ("Ice", "IceL", "IceD") and (i, j, k + 1) not in g.cells:
            for q in (0, 1):
                if g.cells.get((i, j, k - q)) == key:
                    g.cells[(i, j, k - q)] = "Snow"
    p.prune()
    return p


@prop(9, (40, 150, 118), ring=True)
def HullGate():
    """a gate of the mothership's hull: an eight-sided dark frame under pale armour plates with gaps between them, a strip of
    teal light sunk in each plate, two engine blocks at the sides and a bridge with aerials on top"""
    p = P.P(GATE)
    g = p.grid(1.0)

    def far(x, z):
        return max(abs(x), abs(z), (abs(x) + abs(z)) * 0.7071)
    for i in range(-27, 27):
        for k in range(-27, 27):
            x, z = i + 0.5, k + 0.5
            o = far(x, z)
            if not 22 <= o < 26.4:
                continue
            gap = abs((math.degrees(math.atan2(z, x)) + 22.5) % 45 - 22.5) > 20  # the corners lie between two plates
            d = 1 if gap else 3
            for j in range(-d, d):
                g.cells[(i, j, k)] = "Dark" if gap else "HullM" if o >= 25 else "Glow" if j in (-3, 2) and 23.2 <= o < 24.4 else "Hull"
                if o < 23.4 and not gap and min(abs(x), abs(z)) < 9:                                      # the side he flies past at arm's length (2026-12-29: it was a bare board)
                    a = min(abs(x), abs(z))
                    if o < 22.8 and int(a) == 7:
                        g.cells[(i, j, k)] = "HullM"                          # a frame
                    elif a < 4 and j in (-1, 0):                            # a vent: dark slots between slats, sunk in, and a lamp at each of its ends
                        if int(a) % 2 == 0 or o < 22.8:
                            g.cells[(i, j, k)] = "Dark"
                        if int(a) == 3:
                            g.cells[(i, j, k)] = "Glow"
                        elif o < 22.8 and int(a) % 2 == 0:
                            del g.cells[(i, j, k)]
                    elif a < 6.5 and j in (-2, 1):
                        g.cells[(i, j, k)] = "Violet"
    for s in (-1, 1):
        box(g, "HullM", (min(s * 25, s * 30), -4, -6), (max(s * 25, s * 30), 4, 6))
        for z in (-4, 0, 4):
            box(g, "Violet", (min(s * 27, s * 32), -3, z - 1), (max(s * 27, s * 32), 3, z + 1))
    box(g, "HullM", (-7, -4, 25), (7, 4, 29))
    box(g, "Violet", (-5, -3, 29), (5, 3, 31))
    for x, h in ((-6, 36), (6, 33)):
        box(g, "Dark", (x - 1, -1, 29), (x + 1, 1, h))
        box(g, "Glow", (x - 1, -1, h), (x + 1, 1, h + 2))
    box(g, "HullM", (-7, -4, -29), (7, 4, -25))
    p.prune()
    return p


def bake(name, row):
    """the clouds' soft light, as the props of sections 7 to 16 have it"""
    f = os.path.join(P.OUT, name + ".glb")
    relight.relight(f, f, 2.5)
    j = relight.read(f)[0]
    row["tris"] = sum(j["accessors"][q["indices"]]["count"] // 3 for m in j["meshes"] for q in m["primitives"])


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    unknown = [a for a in args if a not in P.REG and a != "views"]
    if unknown:
        raise SystemExit("unknown prop(s) %s; known: %s" % (unknown, list(P.REG)))
    names = [a for a in args if a in P.REG] or list(P.REG)
    os.makedirs(P.OUT, exist_ok=True)
    rows = {n: Q.build(n) for n in names}
    results = {n: P.check(n) for n in names}
    for n in names:
        bake(n, rows[n])
    Q.keep(rows)
    if "views" in args:
        for n in names:
            P.views(n, P.REG[n]["glow"])
    time.sleep(2)
    Q.keep(rows)
    print("SUMMARY", {n: "PASS" if ok else "FAIL" for n, ok in results.items()}, {n: r["tris"] for n, r in rows.items()})
    if not all(results.values()):
        raise SystemExit(1)
