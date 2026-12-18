"""sky_props2 (Day 9 art pass): stepped voxel versions of the corridor props that were still smooth or faceted, under the
same asset names, sizes and front, so the builders need no change. Headless Blender 4.3 only.

  "<blender.exe>" -b --factory-startup -P tools/art/sky_props2.py -- [Name ...] [views]

No names = all. Built, checked and exported by sky_props.py (same GLB contract, one mesh each, no Glow mesh: the builders
tint or light these themselves). Writes assets/models/Vox/corridor/<Name>.glb + .blend (the smooth GLBs stay in
assets/models/CorridorProps) and the triangle counts into assets/models/Vox/build_info.json for tools/vox_swap.py.
Blender axes: front -Y, so Roblox (x, y, z) = (-x, z, y)."""
import json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sky_props as P  # noqa: E402
from mathutils import Vector  # noqa: E402

box, octa, ring, spire, isle, hsh = P.box, P.octa, P.ring, P.spire, P.isle, P.hsh
P.OUT = os.path.join(P.ROOT, "assets", "models", "Vox", "corridor")
P.QA = os.path.join(P.ROOT, "qa", "d9_props")
P.REG.clear()
prop = P.prop
# near-white ramps (dark, underside, sides, top): the builders multiply them with a section tint
CLOUD = {"Hi": [(170, 182, 222), (206, 214, 240), (240, 245, 254), (255, 255, 255)],
         "Lo": [(150, 162, 208), (176, 188, 226), (214, 222, 244), (244, 248, 255)]}


def cloud(s, puffs, pal=None, low=0.0, top=None):
    """flat-based cluster of stepped puffs: the bottom layer (below `low`) takes the cooler tone"""
    p = P.P(pal or CLOUD)
    g = p.grid(s)
    for x, y, z, rx, ry, rz in puffs:
        g.ell("Hi", (x, y, z), (rx, ry, rz), flat=True)
    g.carve(lambda x, y, z: z < 0 or (top is not None and z > top))
    g.paint("Lo", lambda x, y, z: z < low)
    return p


@prop(1, None)
def FlatCumulus():
    return cloud(1.2, [(-6, 0, 0, 4.6, 4, 4.2), (-2, 1, 3, 4.4, 4, 4.4), (2.4, -0.4, 3, 4.6, 4.4, 5.8), (7, 0.4, 0, 3.6, 3.8, 4.6),
                       (0, 0, 0, 8.6, 5.2, 2.6), (-3.6, -2.6, 1, 3, 2.8, 3.4), (4.6, -3, 0.6, 3, 2.6, 3.4)], low=1.2)


@prop(1, None)
def LayeredDeck():
    return cloud(1.6, [(-11, 0, 0, 7.4, 6, 2.6), (3, 1, 0, 15, 8, 2.4), (-4, -3, 0, 8, 6, 2.4), (-8, 0, 2, 4.8, 4.4, 4), (-2, 2, 2, 5, 4.6, 3.4),
                       (4, 0, 2, 5.6, 5, 6), (11.6, 0.6, 1.6, 4.4, 4.2, 3.6)], low=1.6)


@prop(1, None)
def WispyRibbon():
    return cloud(1.1, [(-12, 1.6, 0, 5.2, 2, 1.5), (-5, 0.4, 0, 6.2, 3.4, 2.4), (3, -1, 0, 7, 3.8, 2.6), (11, 0.8, 0, 6, 2.6, 1.5),
                       (-3, 0, 1.2, 3, 2.2, 2.2), (4, -0.8, 1.2, 3.4, 2.4, 2.9)], low=1.1)


@prop(3, None)
def StormAnvil():
    """dark cumulonimbus: stepped base, a column, a wide flat anvil; a cyan seam of charged cells under the anvil"""
    p = cloud(1.6, [(-6, 0, 2, 6.4, 5.6, 4.6), (5.4, -1.6, 2, 6.4, 5.6, 5), (0, 3, 2, 5.6, 5, 4.4), (0, 0, 6, 5.6, 4.8, 6), (0, 0, 12.4, 12.8, 8, 2.6),
                    (-7, 1, 13, 5, 5, 3.2), (0, -1, 13.4, 5.4, 6, 4.2), (7, 0.6, 13, 5, 5.4, 3.4), (-2, 5, 12.6, 4, 3.6, 2.6)], low=4.0,
              pal={"Hi": [(64, 62, 106), (84, 82, 134), (120, 120, 170), (158, 160, 202)],
                   "Lo": [(44, 42, 80), (58, 56, 100), (88, 88, 140), (120, 122, 172)],
                   "Charge": [(60, 200, 250)] + [(110, 230, 255)] * 3})
    g = p.grids[0]
    g.paint("Charge", lambda x, y, z: 9.6 < z < 11.2 and hsh(int(x / 1.6 + 60), int(y / 1.6 + 60)) < 0.4)
    return p


@prop(2, None)
def RainbowArch():
    """stair-stepped rainbow (inner edge 97.5, outer 126, as the builder expects) with stepped cloud feet"""
    cols = ((255, 92, 92), (255, 160, 64), (255, 224, 84), (104, 222, 120), (84, 176, 255), (170, 122, 255))
    p = P.P({**{"B%d" % i: c for i, c in enumerate(cols)}, **CLOUD})
    s = 4.75
    g = p.grid(s)

    def band(x, y, z):
        return min(5, max(0, int((126 - math.hypot(x, z)) / s)))
    g._fill("B0", (-126, -4, 0), (126, 4, 126), lambda x, y, z: z > 0 and abs(y) < s and 97.5 <= math.hypot(x, z) <= 126, None)
    for c in list(g.cells):
        g.cells[c] = "B%d" % band(*[(a + 0.5) * s for a in c])
    f = p.grid(s)
    for sx in (-1, 1):
        for x, y, z, rx, ry, rz in ((111, 0, 0, 16, 14, 9), (104, -4, 3, 10, 9, 10), (119, 3, 0, 9, 9, 8)):
            f.ell("Hi", (sx * x, y, z), (rx, ry, rz), flat=True)
    f.carve(lambda x, y, z: z < -7)
    f.paint("Lo", lambda x, y, z: z < 0)
    for c in f.cells:
        g.cells.pop(c, None)
    return p


@prop(1, None)
def StarRing():
    """the ring the player flies through: a stepped gold hoop, inner opening 10, six bright star blocks"""
    p = P.P({"Gold": (250, 200, 70), "Rim": (220, 150, 44), "In": (255, 236, 150), "Star": [(240, 236, 210)] + [(255, 255, 244)] * 3})
    s = 1.24
    g = p.grid(s)
    g._fill("Gold", (-12.4, -s, -12.4), (12.4, s, 12.4), lambda x, y, z: abs(y) < s and 10 <= math.hypot(x, z) <= 12.5, None)
    g.paint("In", lambda x, y, z: math.hypot(x, z) < 10.9)
    for k in range(6):
        a = math.radians(30 + 60 * k)
        cx, cz = 11.2 * math.cos(a), 11.2 * math.sin(a)
        g.paint("Star", lambda x, y, z, cx=cx, cz=cz: abs(x - cx) < s * 0.95 and abs(z - cz) < s * 0.95)
    return p


ICE = {"Ice": (120, 214, 252), "IceD": (84, 164, 236), "Glow": [(150, 224, 255), (190, 240, 255), (226, 250, 255), (255, 255, 255)]}


class Px(P.P):
    """a P whose "Glow" cells stay in the one mesh as their own bright tone (no Neon mesh to wire up)"""
    def faces(self):
        for v in self.grids:
            self.rename(v, {"Glow": "Tip"})
        self.pal["Tip"] = self.pal.get("Glow") or self.pal["Tip"]
        return super().faces()


@prop(5, None)
def LunarAsteroid():
    p = Px({"Rock": (158, 160, 182), "RockD": (118, 120, 146), **ICE})
    g = p.grid(1.5)
    g.ell("Rock", (0, 0, 0), (6.2, 4.8, 5.2), flat=True)
    g.ell("Rock", (7.4, 1, -3), (3.6, 3.2, 3.2), flat=True)
    g.ell("Rock", (-6.4, -1, 3), (3.4, 3, 2.8), flat=True)
    g.paint("RockD", lambda x, y, z: hsh(int(x / 3 + 40), int(y / 3 + 40), int(z / 3 + 40)) < 0.28)
    c = p.grid(0.75)
    spire(c, "Ice", "IceD", 0.4, -0.8, 4, 4.5, 1.6, (0.3, -0.2), n=3)
    spire(c, "Ice", "IceD", -3, 0.6, 3, 3, 1.2, (-0.4, 0), n=2)
    return p


@prop(6, None)
def RuinPillar():
    """a fluted stud column, snapped at the top, on a stepped violet rock with a fallen drum"""
    p = P.P({"Marble": (242, 238, 252), "MarbleD": (206, 198, 232), "Gold": (250, 204, 84), "Rock": (124, 96, 174), "RockD": (98, 74, 146)})
    r = p.grid(1.5)
    r.ell("Rock", (0, 0, -1), (5.8, 4.8, 3.6), flat=True)
    r.ell("RockD", (0.6, 0, -3), (3.2, 2.8, 3), flat=True)
    r.carve(lambda x, y, z: z > 0)
    c = p.grid(0.75)
    box(c, "Gold", (-3, -3, 0), (3, 3, 1.5))
    octa(c, "Marble", (0, 0), 2.25, 1.5, 19.5, edge="MarbleD")
    for z in (3.75, 15):
        octa(c, "Gold", (0, 0), 3, z, z + 0.75)
    octa(c, "Marble", (0, 0), 2.25, 19.5, 24, edge="MarbleD")
    c.carve(lambda x, y, z: z > 19.5 and x + y * 0.6 < (z - 21) * 1.2)  # the snapped top
    octa(c, "MarbleD", (4.5, 1.5), 1.5, -1.5, 1.5)
    octa(c, "MarbleD", (4.5, 1.5), 1.5, 0, 2.25)
    return p


@prop(5, None)
def MoonTempleArch():
    p = Px({"Stone": (220, 224, 242), "StoneD": (166, 172, 202), "Rock": (136, 140, 170), "RockD": (112, 116, 146), **ICE})
    r = p.grid(2.0)
    r.ell("Rock", (0, 0, -1), (12.4, 7, 4.4), flat=True)
    r.ell("RockD", (-1, 0, -4), (6, 4, 4), flat=True)
    r.carve(lambda x, y, z: z > 0)
    c = p.grid(1.0)
    for x, h in ((-8, 27), (8, 18)):
        box(c, "StoneD", (x - 3, -3, 0), (x + 3, 3, 2))
        octa(c, "Stone", (x, 0), 2, 2, h, edge="StoneD")
        c.paint("Ice", lambda a, b, z, x=x, h=h: abs(a - x) < 3 and h * 0.5 < z < h * 0.5 + 1, only=["Stone", "StoneD"])
    box(c, "StoneD", (-11, -3, 27), (-5, 3, 29))
    box(c, "Stone", (-12, -2, 29), (4, 2, 32))
    c.carve(lambda x, y, z: z > 28.9 and x > 1 and z - 29 > 4 - x)
    c.paint("Ice", lambda x, y, z: y < -1 and 30 < z < 31 and -9 < x < 0 and int(x + 20) % 2 == 0, only=["Stone"])
    return p


@prop(6, None)
def CrystalComet():
    """head at -Y (Roblox -Z, up the climb), a stepped tail rising behind it"""
    p = P.P({"Head": [(206, 178, 250), (226, 206, 255), (244, 234, 255), (255, 255, 255)], "T0": (214, 160, 255), "T1": (170, 108, 244),
             "T2": (124, 70, 212), "T3": (92, 46, 176)})
    g = p.grid(1.1)
    g.ell("Head", (0, -1, 0), (2.5, 3.2, 2.5), flat=True)
    for i in range(10):
        y, r = 2 + 2.4 * i, 2.3 - 0.15 * i
        g.ell("T%d" % min(3, i // 2), (0, y, 0.06 * i * i), (r, 2.4, r), flat=True)
    return p


@prop(2, None)
def CrystalPagoda():
    p = Px({"W0": (255, 206, 234), "W1": (206, 216, 255), "W2": (206, 252, 230), "R0": (242, 126, 206), "R1": (154, 146, 255),
            "R2": (112, 212, 204), "Cloud": CLOUD["Hi"], "CloudD": CLOUD["Lo"], **ICE})
    b = p.grid(2.0)
    b.ell("Cloud", (0, 0, 0), (11, 11, 4), flat=True)
    b.ell("CloudD", (0, 0, -3), (6.4, 6.4, 4), flat=True)
    b.carve(lambda x, y, z: z > 0)
    g = p.grid(1.0)
    z = 0
    for i, (r, h) in enumerate(((7, 6), (5, 6), (3, 5))):
        octa(g, "W%d" % i, (0, 0), r, z, z + h)
        g.paint("R%d" % i, lambda x, y, zz, r=r, z=z, h=h: zz > z + 1 and zz < z + h - 1 and max(abs(x), abs(y)) > r - 1
                and min(abs(x), abs(y)) < 1, only=["W%d" % i])
        octa(g, "R%d" % i, (0, 0), r + 3, z + h, z + h + 1)
        octa(g, "R%d" % i, (0, 0), r + 1, z + h + 1, z + h + 2)
        z += h + 2
    spire(g, "Ice", "IceD", 0, 0, z, 8, 2, n=3)
    return p


@prop(3, None)
def BasaltSpire():
    p = Px({"Basalt": (92, 100, 136), "BasaltD": (66, 72, 106), "Glow": [(70, 200, 240), (96, 224, 255), (120, 236, 255), (190, 250, 255)]})
    g = p.grid(1.0)
    for x, y, r, h in ((0, 0, 3, 35), (5, 1, 2, 25), (-5, -1, 2, 28), (2, -4, 2, 18), (-2, 4, 2, 15)):
        octa(g, "Basalt", (x, y), r, -3, h, edge="BasaltD")
        octa(g, "BasaltD", (x, y), r - 1, h, h + 2)
        g.paint("Glow", lambda a, b, z, x=x, y=y, r=r, h=h: abs(a - x) < r and abs(b - y) < r and (
            h * 0.6 < z < h * 0.6 + 1 or h * 0.72 < z < h * 0.72 + 2))
    r = p.grid(2.0)
    r.ell("BasaltD", (0, 0, -3), (8, 6.6, 5), flat=True)
    r.ell("Basalt", (0, 0, -5), (4.4, 4.4, 4), flat=True)
    r.carve(lambda x, y, z: z > -2)
    return p


@prop(1, None)
def TieredIsle():
    """two grass islands, a waterfall, three stepped trees (the hub's grass and dirt colours)"""
    p = P.P({**P.GREEN, "Leaf": (84, 188, 78), "LeafL": (118, 214, 92), "Trunk": (150, 98, 60), "Water": (90, 186, 250), "Foam": (222, 240, 255)})
    a = p.grid(2.0, isle(12, 2.0, 13, seed=21, divots=5, points=3, lobes=1))
    p.rename(a, {"DirtC": "DirtA"})
    b = isle(7, 2.0, 8, seed=33, divots=3, points=2, lobes=0)
    for (i, j, k), key in b.cells.items():
        a.cells.setdefault((i + 9, j + 1, k - 3), {"DirtC": "DirtA"}.get(key, key))
    a.carve(lambda x, y, z: x > 24)
    t = p.grid(1.0)
    for x, y, z, h in ((-4, 3, 0, 4), (3, 5, 0, 3), (18, 3, -6, 3)):
        box(t, "Trunk", (x - 1, y - 1, z), (x + 1, y + 1, z + h))
        box(t, "Leaf", (x - 3, y - 3, z + h), (x + 3, y + 3, z + h + 3))
        box(t, "LeafL", (x - 2, y - 2, z + h + 3), (x + 2, y + 2, z + h + 5))
    tops = P.top_cells(a)
    col = [j for (i, j) in tops if i == 1]
    y0 = min(col) * 2.0
    box(t, "Water", (2, y0 - 1, -13), (4, y0, 0))
    box(t, "Foam", (1, y0 - 2, -15), (5, y0 + 1, -13))
    return p


@prop(5, None)
def CryoShard():
    """the section 5 hazard: a dark stepped rock bristling with ice"""
    p = Px({"Rock": (96, 106, 150), "RockD": (66, 74, 114), **ICE})
    g = p.grid(1.0)
    g.ell("Rock", (0, 0, 0), (4.6, 4.2, 4), flat=True)
    g.paint("RockD", lambda x, y, z: hsh(int(x / 2 + 40), int(y / 2 + 40), int(z / 2 + 40)) < 0.35)
    for (dx, dy, dz), n in (((0.2, -0.2, 1), 9), ((1, -0.1, 0.4), 8), ((-1, -0.3, 0.5), 8), ((0.6, 0.8, -0.2), 7), ((-0.7, 0.6, -0.3), 7),
                            ((0.1, -1, -0.1), 7), ((0.3, 0, -1), 7)):
        d = Vector((dx, dy, dz)).normalized()
        g.cap("Ice", d * 3, d * n, 1.5, 0.7, flat=True)
        g.cap("Glow", d * (n - 1), d * n, 0.8, 0.8, flat=True)
    return p


@prop(4, None)
def PlasmaMine():
    """the section 4 hazard: a stepped steel core, a magenta belt, six spikes with bright cyan tips"""
    p = Px({"Core": (74, 84, 142), "CoreD": (48, 54, 100), "Band": [(200, 50, 180), (230, 70, 210), (255, 96, 232), (255, 150, 244)],
            "Spike": (126, 140, 196), "Glow": [(90, 220, 250), (120, 236, 255), (160, 246, 255), (220, 255, 255)]})
    g = p.grid(0.7)
    g.ell("Core", (0, 0, 0), (3.3, 3.3, 3.3), flat=True)
    g.paint("CoreD", lambda x, y, z: abs(z) > 2)
    g._fill("Band", (-4, -4, -0.7), (4, 4, 0.7), lambda x, y, z: abs(z) < 0.7 and 2.8 < math.hypot(x, y) < 3.9, None)
    for a in range(3):
        for sg in (-1, 1):
            d = [0, 0, 0]
            d[a] = sg
            for lo, hi, w, key in ((3, 4.2, 1.4, "Spike"), (4.2, 5.6, 0.7, "Glow")):
                o = [d[i] * lo for i in range(3)], [d[i] * hi for i in range(3)]
                box(g, key, [min(o[0][i], o[1][i]) - (0 if i == a else w) for i in range(3)],
                    [max(o[0][i], o[1][i]) + (0 if i == a else w) for i in range(3)])
    return p


@prop(6, None)
def ArmillaryRing():
    """section 6 astrolabe: a stepped pale gold hoop (Neon in game) round the whole tunnel with twelve studs"""
    p = P.P({"Gold": (255, 226, 128), "Deep": (244, 194, 88), "Stud": [(240, 236, 214)] + [(255, 250, 232)] * 3})
    s = 2.5  # a thin hoop: at 8 studs wide the glow of the row of rings hid the section behind it
    g = p.grid(s)
    g._fill("Gold", (-101, -s, -101), (101, s, 101), lambda x, y, z: abs(y) < s and 97.6 <= math.hypot(x, z) <= 101, None)
    for k in range(12):
        a = math.radians(30 * k + 15)
        cx, cz = (round(98 * f(a) / s) * s for f in (math.cos, math.sin))
        box(g, "Stud", (cx - 5, -s, cz - 5), (cx + 5, s, cz + 5))
    return p


@prop(4, None)
def TrussRing():
    """section 4 station ring: two stepped hull arcs, open top and bottom, with solar panels and end lamps"""
    p = P.P({"Hull": P.HULL, "HullD": (150, 160, 190), "Cell": (64, 116, 232), "Lamp": [(90, 210, 240)] + [(130, 244, 255)] * 3})
    s = 4.0
    g = p.grid(s)

    def arc(x, z):
        return abs(math.degrees(math.atan2(z, abs(x))))
    g._fill("Hull", (-106, -s, -90), (106, s, 90), lambda x, y, z: abs(y) < s and 96 <= math.hypot(x, z) <= 105 and arc(x, z) < 55, None)
    g.paint("HullD", lambda x, y, z: int(arc(x, z) / 5.5) % 3 == 1)
    g.paint("Lamp", lambda x, y, z: arc(x, z) > 51.5)
    for sx in (-1, 1):
        for z in (-40, -12, 12, 40):
            x = math.sqrt(104 ** 2 - z * z) - 3
            x0, x1 = sorted((sx * x, sx * (x + 12)))
            box(g, "Cell", (x0, -s, z - 4), (x1, 0, z + 4))
    return p


def sprite(rows, pal, size, depth=1, glow=()):
    """a pixel sprite `size` studs tall, `depth` cells thick: the pickups, readable from both sides"""
    p = P.P(pal)
    s = size / len(rows)
    g = p.grid(s)
    w = max(len(r) for r in rows)
    for k, r in enumerate(reversed(rows)):
        for i, ch in enumerate(r.ljust(w)):
            if ch != " ":
                for j in range(-(depth // 2), depth - depth // 2):
                    g.cells[(i - w // 2, j, k)] = ch
                if ch in glow:  # raised one cell on both faces
                    g.cells[(i - w // 2, -(depth // 2) - 1, k)] = ch
                    g.cells[(i - w // 2, depth - depth // 2, k)] = ch
    return p


@prop(1, None)
def Pickup_GoldenFeather():
    return sprite(["       GG ", "     GGGL ", "    GGGLG ", "   GGGLGG ", "   GGLGGD ", "  GGGLGD  ", "  GGLGGG  ", "  GGLGD   ", "  DLGGG   ",
                   "  DLGD    ", "   LD     ", "  LL      ", " L        "],
                  {"G": (252, 206, 56), "D": (222, 156, 36), "L": (255, 240, 150)}, 7.2, glow="L")


@prop(2, None)
def Pickup_PrismStar():
    return sprite(["     R     ", "    RRR    ", "    OOO    ", "OOOOOOOOOOO", " YYYWWWYYY ", "  YYWWWYY  ", "  GGGGGGG  ", "  BBBBBBB  ",
                   " BBB   BBB ", " PP     PP "],
                  {"R": (255, 100, 110), "O": (255, 170, 70), "Y": (255, 228, 90), "G": (110, 224, 130), "B": (90, 180, 255), "P": (180, 130, 255),
                   "W": [(220, 224, 240)] + [(255, 255, 255)] * 3}, 6.4, depth=2, glow="W")


@prop(3, None)
def Pickup_SparkOrb():
    p = Px({"Core": (70, 150, 250), "CoreD": (44, 92, 210), **ICE})
    g = p.grid(0.8)
    g.ell("Core", (0, 0, 0), (3, 3, 3), flat=True)
    g.paint("CoreD", lambda x, y, z: z < -1.6)
    bolt = {(0, 2), (1, 2), (0, 1), (-1, 0), (0, 0), (1, 0), (0, -1), (-1, -2), (0, -2)}  # (x, z) cells
    for front in (True, False):
        g.front_paint("Glow", lambda x, z: (math.floor(x / 0.8) if front else -1 - math.floor(x / 0.8), math.floor(z / 0.8)) in bolt, from_front=front)
    return p


@prop(4, None)
def Pickup_SolarCell():
    return sprite(["  SSS  ", " OOOOO ", " HCCCH ", " HCCCH ", " HLLLH ", " HCCCH ", " HCCCH ", " HLLLH ", " HCCCH ", " OOOOO "],
                  {"S": (190, 200, 222), "O": (255, 146, 50), "H": P.HULL, "C": (60, 220, 250), "L": (190, 250, 255)}, 5.6, depth=4)


@prop(5, None)
def Pickup_Moonstone():
    return sprite(["  LLLL   ", " LLMMM   ", "LLMM     ", "LMM      ", "LMM      ", "LMM    L ", "LMMM  LM ", " MMMMMMD ", "  DDDDD  "],
                  {"L": (244, 248, 255), "M": (206, 214, 246), "D": (160, 172, 222)}, 5.8, depth=2)


@prop(6, None)
def Pickup_FallenStar():
    return sprite(["         V", "        VP", "   Y   VP ", "   Y  PP  ", "  YYYPP   ", "YYYWYYY   ", " YYWYY    ", "  YYYY    ", " YY  YY   ", " Y    Y   "],
                  {"Y": (255, 222, 84), "P": (236, 130, 255), "V": (150, 90, 240), "W": [(236, 232, 210)] + [(255, 255, 240)] * 3}, 6.6, depth=2, glow="W")


@prop(7, None)
def Pickup_MagmaGem():
    """a cut magma gem: an orange crown with a bright table, a glowing girdle, a long crimson pavilion, darker corner facets"""
    p = P.P({"R": (214, 48, 36), "RD": (150, 28, 34), "O": (255, 120, 40), "OD": (222, 80, 34), "Top": (255, 160, 60),
             "Seam": [(246, 150, 44), (255, 188, 62), (255, 208, 84), (255, 226, 116)]})
    s = 0.5
    g = p.grid(s)
    octa(g, "Seam", (0, 0), 3.0, -0.5, 0)
    for k, r in enumerate((2.75, 2.25, 1.75)):
        octa(g, "O", (0, 0), r, 0.5 * k, 0.5 * (k + 1), edge="OD")
    g.paint("Top", lambda x, y, z: z > 1.0 and max(abs(x), abs(y)) < 1.5)
    for i, r in enumerate((2.75, 2.25, 1.9, 1.5, 1.1, 0.75, 0.5)):
        octa(g, "R", (0, 0), r, -0.5 * (i + 2), -0.5 * (i + 1), edge="RD")
    return p


@prop(8, None)
def Pickup_IceComet():
    """a frozen comet: a stepped ice head with a frosty cap, a three-strand tail streaming up and back, pale cyan to gold
    tips"""
    p = P.P({"Ice": (140, 222, 255), "IceD": (86, 166, 238), "Frost": [(220, 240, 255)] + [(255, 255, 255)] * 3,
             "T0": (206, 242, 255), "T1": (110, 214, 255), "T2": (255, 214, 110)})
    s = 0.55
    g = p.grid(s)
    hx, hz = 1.3, -1.3
    for (ex, ez, r0) in ((-3.2, 3.2, 1.2), (-1.4, 3.6, 0.8), (-3.6, 1.2, 0.8)):
        g.cap("T0", (hx, 0, hz), (ex, 0, ez), r0 + 0.6, 0.45, flat=True)

    def along(x, z):
        return ((hx - x) + (z - hz)) / 6.4
    g.paint("T1", lambda x, y, z: along(x, z) > 0.4)
    g.paint("T2", lambda x, y, z: along(x, z) > 0.8)
    g.ell("Ice", (hx, 0, hz), (2.1, 2.1, 2.1), flat=True)
    g.paint("IceD", lambda x, y, z: z < hz - 1.0, only=["Ice"])
    g.paint("Frost", lambda x, y, z: (x - hx) - (z - hz) < -1.6, only=["Ice"])
    return p


@prop(9, None)
def Pickup_PowerCell():
    """sci-fi power cell: violet end caps, a neon green core in three charge bars between violet corner posts, a silver
    terminal"""
    p = P.P({"Vio": (140, 90, 240), "VioD": (92, 58, 178), "Rib": (36, 100, 74), "Silver": (210, 214, 234),
             "Cell": [(60, 220, 120), (84, 245, 144), (110, 255, 160), (196, 255, 214)]})
    s = 0.5
    g = p.grid(s)
    octa(g, "VioD", (0, 0), 2.25, -3.0, -2.0)
    octa(g, "Vio", (0, 0), 2.25, 2.0, 3.0)
    octa(g, "Cell", (0, 0), 1.75, -2.0, 2.0, edge="Vio")
    g.carve(lambda x, y, z: abs(abs(z) - 0.75) < 0.1 and max(abs(x), abs(y)) > 1.25 and not (abs(x) > 1 and abs(y) > 1))
    g.paint("Rib", lambda x, y, z: abs(abs(z) - 0.75) < 0.1, only=["Cell"])
    octa(g, "Silver", (0, 0), 0.75, 3.0, 3.5)
    return p


@prop(10, None)
def Pickup_GravitonCore():
    """a small black ball with a faint ultraviolet glint, inside a tilted gold ring (a dim amber inner band joins it to the
    ball, so the pickup stays one piece)"""
    p = P.P({"Core": (30, 22, 50), "Glint": (120, 80, 220), "Disc": (214, 124, 52),
             "Gold": [(236, 162, 52), (255, 196, 80), (255, 214, 110), (255, 238, 160)]})
    s = 0.5
    g = p.grid(s)
    g.ell("Core", (0, 0, 0), (2.3, 2.3, 2.3), flat=True)
    g.paint("Glint", lambda x, y, z: x - z < -2.4 and y < 0)  # upper-left rim toward the flyer
    ring(g, "Disc", (0, 0, 0), 2.0, 3.6, 0.45, rot=(22, -28, 0))
    g.paint("Gold", lambda x, y, z: math.hypot(x, y, z) > 2.55, only=["Disc"])
    return p


@prop(11, None)
def Pickup_AmbrosiaCup():
    """a small gold two-handled cup (kantharos) on a stepped foot, a laurel band round the bowl and a brimming surface of
    glowing nectar"""
    p = P.P({"Gold": (255, 200, 70), "GoldD": (222, 150, 46), "Laurel": (190, 220, 90),
             "Nectar": [(255, 196, 70), (255, 220, 100), (255, 232, 130), (255, 246, 176)]})
    s = 0.5
    g = p.grid(s)
    octa(g, "GoldD", (0, 0), 2.0, -3.25, -2.75)
    octa(g, "Gold", (0, 0), 1.5, -2.75, -2.25)
    octa(g, "Gold", (0, 0), 0.5, -2.25, -0.75)
    octa(g, "GoldD", (0, 0), 1.0, -1.75, -1.25)  # knop on the stem
    for r, z0, z1 in ((1.5, -0.75, -0.25), (2.0, -0.25, 0.25), (2.5, 0.25, 0.75), (2.75, 0.75, 1.75), (3.0, 1.75, 2.25)):
        octa(g, "Gold", (0, 0), r, z0, z1, edge="GoldD")
    g.paint("Laurel", lambda x, y, z: 1.0 < z < 1.5 and (math.floor(x / s) + math.floor(y / s)) % 2 == 0, only=["Gold", "GoldD"])
    g.paint("Nectar", lambda x, y, z: z > 1.75 and max(abs(x), abs(y)) < 2.4)
    octa(g, "Nectar", (0, 0), 1.5, 2.25, 2.75)  # brimming over the rim
    for sx in (-1, 1):  # handles: a loop each side from the bowl's belly up to the rim
        for x0, z0, z1 in ((2.5, 0.0, 0.5), (3.0, 0.0, 2.0), (2.75, 1.5, 2.0)):
            a, b = sorted((sx * x0, sx * 3.5))
            box(g, "Gold", (a, -0.25, z0), (b, 0.25, z1))
    return p


SEAL_STAR = ["    #    ", "    #    ", "   ###   ", "  #####  ", "#########", "  #####  ", "   ###   ", "    #    ", "    #    "]


@prop(12, None)
def Pickup_ZodiacSeal():
    """a rose-gold coin facing the flyer: a raised rim, a darker field, a four-point white star in the middle and the
    twelve signs as twelve white studs round it, raised on both faces"""
    p = P.P({"Rose": (255, 176, 146), "Field": (200, 112, 104), "White": [(226, 232, 238)] + [(255, 255, 255)] * 3})
    s = 0.4
    g = p.grid(s)
    R = 3.3
    g._fill("Field", (-R, -1, -R), (R, 1, R), lambda x, y, z: math.hypot(x, z) <= R and abs(y) < 0.4, None)
    g._fill("Rose", (-R, -1, -R), (R, 1, R), lambda x, y, z: 2.75 < math.hypot(x, z) <= R and abs(y) < 0.8, None)
    star = {(i - 4, 4 - k) for k, r in enumerate(SEAL_STAR) for i, ch in enumerate(r) if ch == "#"}
    for k in range(12):
        a = math.radians(30 * k)
        star.add((math.floor(2.3 * math.cos(a) / s), math.floor(2.3 * math.sin(a) / s)))
    for (i, k) in star:
        for j in (-2, -1, 0, 1):
            g.cells[(i, j, k)] = "White"
    return p


@prop(13, None)
def Pickup_SandOfTime():
    """a tiny brass hourglass: two stepped brass plates with a verdigris inlay band, four corner posts and pale glass
    bulbs that show the glowing gold sand (a heap in the lower bulb, a little left in the upper, a stream in the neck)"""
    p = P.P({"Brass": (206, 146, 60), "BrassD": (136, 88, 40), "Verd": (64, 224, 200), "Glass": (206, 236, 236),
             "Sand": [(240, 170, 50), (255, 200, 72), (255, 222, 110), (255, 240, 170)]})
    s = 0.4
    g = p.grid(s)
    for sz in (-1, 1):
        g.ell("Glass", (0, 0, sz * 1.35), (1.75, 1.75, 1.2), flat=True)
    box(g, "Sand", (-0.4, -0.4, -0.4), (0.4, 0.4, 0.4))  # the neck: the falling stream
    g.paint("Sand", lambda x, y, z: z < -1.1 + 0.5 * (1 - math.hypot(x, y) / 1.75) or 0.2 < z < 0.9)
    for z0 in (-3.6, 2.4):
        octa(g, "Brass", (0, 0), 2.4, z0, z0 + 1.2, edge="BrassD")
    g.paint("Verd", lambda x, y, z: abs(abs(z) - 3.0) < 0.1 and max(abs(x), abs(y)) > 1.9, only=["Brass", "BrassD"])
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(g, "BrassD", (sx * 1.8 - 0.15, sy * 1.8 - 0.15, -2.4), (sx * 1.8 + 0.15, sy * 1.8 + 0.15, 2.4))
    return p


@prop(14, None)
def Pickup_WorldSeed():
    """a glowing gold-green acorn under a banded bark cap, a short stem and one oak leaf with a pale vein"""
    p = P.P({"Nut": [(150, 196, 60), (186, 224, 78), (212, 240, 108), (240, 255, 160)], "Cap": (122, 80, 46), "CapL": (170, 118, 62),
             "Leaf": (62, 156, 66), "Vein": (150, 230, 110), "Stem": (96, 62, 36)})
    s = 0.4
    g = p.grid(s)
    g.ell("Nut", (0, 0, -0.8), (1.8, 1.8, 2.0), flat=True)
    g.cap("Nut", (0, 0, -2.2), (0, 0, -3.1), 0.8, 0.3, flat=True)  # the point
    cup = P.X.Vox(s, {})
    cup.ell("Cap", (0, 0, 0.7), (2.2, 2.2, 1.3), flat=True)
    cup.carve(lambda x, y, z: z < 0.2)
    P.merge(g, cup, keep=False)
    g.paint("CapL", lambda x, y, z: math.floor(z / s) % 2 == 0, only=["Cap"])  # rings of scales
    g.cap("Stem", (0, 0, 1.8), (0.4, 0, 2.8), 0.35, 0.3, flat=True)
    d = (math.cos(math.radians(28)), math.sin(math.radians(28)))
    c = (0.4 + 1.3 * d[0], 2.4 + 1.3 * d[1])

    def leaf(x, y, z):
        u, v = (x - c[0]) * d[0] + (z - c[1]) * d[1], -(x - c[0]) * d[1] + (z - c[1]) * d[0]
        return abs(y) < 0.25 and (u / 1.4) ** 2 + (v / (0.7 + 0.2 * math.cos(u * 5))) ** 2 <= 1  # lobed edge
    g._fill("Leaf", (c[0] - 2, -0.5, c[1] - 2), (c[0] + 2, 0.5, c[1] + 2), leaf, None)
    g.paint("Vein", lambda x, y, z: abs(-(x - c[0]) * d[1] + (z - c[1]) * d[0]) < 0.22, only=["Leaf"])
    return p


@prop(15, None)
def Pickup_StarPearl():
    """a glowing pearl in an open scallop: a ribbed coral-pink lower valve cupping it, the upper valve standing open behind
    it as a fan, both with a gold rim"""
    p = P.P({"Shell": (250, 150, 150), "ShellD": (214, 104, 118), "In": (255, 214, 214), "Gold": (255, 206, 80),
             "Pearl": [(226, 214, 236), (242, 236, 250), (252, 250, 255), (255, 255, 255)]})
    s = 0.4
    g = p.grid(s)
    hy = 2.2  # hinge line at the back

    def q(x, y, z):
        return (x / 3.0) ** 2 + ((y - 0.2) / 2.4) ** 2 + ((z + 0.6) / 1.5) ** 2
    g._fill("Shell", (-3.2, -2.4, -2.2), (3.2, 2.8, 0), lambda x, y, z: z < -0.4 and q(x, y, z) <= 1 and not (q(x, y, z) < 0.55 and z > -1.1), None)
    g.paint("In", lambda x, y, z: q(x, y, z) < 0.8 and z > -1.4)

    def fan(x, y, z):
        r = math.hypot(x, z + 0.6)
        return hy - 0.6 <= y <= hy + 0.2 and z >= -0.6 and r <= 3.1 + 0.18 * math.cos(9 * math.atan2(z + 0.6, x))
    g._fill("Shell", (-3.4, hy - 0.8, -0.8), (3.4, hy + 0.4, 2.8), fan, None)

    def rib(x, y, z):  # nine ribs fanning from the hinge, on both valves
        a = math.atan2(z + 0.6, x) if y > hy - 0.8 else math.atan2(hy - y, x)
        return math.floor(a / (math.pi / 9)) % 2 == 0
    g.paint("ShellD", rib, only=["Shell"])
    g.paint("Gold", lambda x, y, z: (y <= hy - 0.8 and q(x, y, z) > 0.72 and z > -0.8) or (y > hy - 0.8 and math.hypot(x, z + 0.6) > 2.7),
            only=["Shell", "ShellD"])
    box(g, "ShellD", (-1.2, hy - 0.6, -1.4), (1.2, hy + 0.2, -0.6))  # the hinge ears
    g.ell("Pearl", (0, -0.1, 0.35), (1.45, 1.45, 1.45), flat=True)
    return p


SPECTRUM = ((255, 76, 90), (255, 150, 50), (255, 220, 60), (90, 210, 110), (70, 150, 255), (160, 100, 240))


@prop(16, None)
def Pickup_FirstSpark():
    """a white-gold four-point star, thick at the heart and stepped thin toward its points, with a deep-gold outline (it
    sits in a white sky), joined at its four tips to a thin ring in six spectrum colours"""
    p = P.P({"Core": [(236, 232, 214), (250, 248, 236), (255, 255, 248), (255, 255, 255)], "Gold": (255, 204, 70), "GoldD": (214, 140, 36),
             **{"S%d" % i: c for i, c in enumerate(SPECTRUM)}})
    s = 0.4
    g = p.grid(s)
    R = 3.2

    def q(x, z):  # 0 at the heart, 1 on the star's edge (concave sides, sharp points)
        return (abs(x) ** 0.55 + abs(z) ** 0.55) / R ** 0.55
    g._fill("Core", (-R, -1.2, -R), (R, 1.2, R), lambda x, y, z: q(x, z) <= 1 and abs(y) < 0.25 + 0.8 * max(0, 1 - q(x, z) * 1.15), None)
    g.paint("Gold", lambda x, y, z: q(x, z) > 0.8)
    g.paint("GoldD", lambda x, y, z: q(x, z) > 0.93)
    f = p.grid(s / 2)  # the four tips run on to the ring as thin half-cell rays, so the star is not a loose piece
    f._fill("GoldD", (-3.0, -0.5, -3.0), (3.0, 0.5, 3.0), lambda x, y, z: abs(y) < 0.2 and min(abs(x), abs(z)) < 0.2 and 2.0 < max(abs(x), abs(z)) < 2.8,
            None)
    g._fill("S0", (-3.6, -0.5, -3.6), (3.6, 0.5, 3.6), lambda x, y, z: abs(y) < 0.25 and 2.8 <= math.hypot(x, z) <= 3.45, None)
    for c in list(g.cells):
        if g.cells[c] == "S0":
            a = math.atan2((c[2] + 0.5) * s, (c[0] + 0.5) * s)
            g.cells[c] = "S%d" % (int(((math.pi / 2 - a) % math.tau) / (math.tau / 6)))  # red at the top, clockwise
    return p


@prop(6, None)
def VoidRift():
    """the section 6 hazard: four stepped spiral arms funnelling back (+Y, away from the flyer) into a black core"""
    p = P.P({"A0": (70, 24, 130), "A1": (120, 40, 190), "A2": (190, 70, 220), "A3": (255, 124, 234), "Core": [(6, 2, 14), (10, 4, 22), (12, 6, 28), (24, 12, 48)]})
    s = 1.0
    g = p.grid(s)

    def arm(x, y, z):
        r = math.hypot(x, z)
        if not 2 < r < 10.5 or abs(y - 3.4 * max(0, 1 - r / 10.5) ** 1.5) > 1.0:
            return False
        t = (math.atan2(z, x) - (r - 1.8) / 8.6 * 0.85 * math.pi) % (math.tau / 4)
        return min(t, math.tau / 4 - t) * r < 2.1 - 0.09 * r
    g._fill("A0", (-11, -2, -11), (11, 6, 11), arm, None)
    for i, r0 in enumerate((4.5, 6.6, 8.6)):
        g.paint("A%d" % (i + 1), lambda x, y, z, r0=r0: math.hypot(x, z) > r0)
    g._fill("Core", (-3, 2, -3), (3, 4, 3), lambda x, y, z: 2 < y < 4 and math.hypot(x, z) < 2.8, None)
    return p


def rrect(x, z, hw, hh, r):
    """signed distance to a rounded rectangle (negative inside)"""
    qx, qz = abs(x) - hw + r, abs(z) - hh + r
    return math.hypot(max(qx, 0), max(qz, 0)) + min(max(qx, qz), 0) - r


def stamp(g, key, cx, cz, rows, d=1):
    """pixel art in the x-z plane on grid g, centred on (cx, cz), d cells either side of y = 0"""
    s, w = g.s, max(len(r) for r in rows)
    i0, k0 = round(cx / s) - w // 2, round(cz / s) - len(rows) // 2
    for k, r in enumerate(reversed(rows)):
        for i, ch in enumerate(r):
            if ch != " ":
                for j in range(-d, d):
                    g.cells[(i0 + i, j, k0 + k)] = key


STAR = ["   #   ", "  ###  ", "#######", " ##### ", "  ###  ", " ## ## ", " #   # "]
STAR_S = ["  #  ", "#####", " ### ", " # # "]


@prop(2, None)
def ArchGate_2():
    """Rainbow Cloudlands gate (opening 144 x 84): six stepped rainbow bands, a crystal crest, cloud feet"""
    cols = ((255, 246, 252), (170, 122, 255), (84, 176, 255), (104, 222, 120), (255, 224, 84), (255, 160, 64), (255, 100, 110))
    p = Px({**{"B%d" % i: c for i, c in enumerate(cols)}, **CLOUD, "C0": (255, 170, 220), "C1": (170, 232, 200), "C2": (190, 180, 255),
            "Glow": [(226, 224, 250), (244, 240, 255), (255, 252, 255), (255, 255, 255)]})
    s = 4.0
    g = p.grid(s)
    g._fill("B0", (-104, -s, -74), (104, s, 74), lambda x, y, z: abs(y) < s and 0 <= rrect(x, z, 72, 42, 24) < 7 * s, None)
    for c in list(g.cells):
        g.cells[c] = "B%d" % min(6, int(rrect((c[0] + 0.5) * s, (c[2] + 0.5) * s, 72, 42, 24) / s))
    c = p.grid(2.0)
    for x, h, r, key in ((0, 24, 6, "C2"), (-22, 14, 4, "C0"), (22, 14, 4, "C1"), (-58, 20, 6, "C0"), (58, 20, 6, "C1"), (-42, 10, 4, "C2"), (42, 10, 4, "C2")):
        spire(c, key, key, x, 0, 70, h, r, n=3)
    f = p.grid(s)
    for sx in (-1, 1):
        for x, y, z, rx, ry, rz in ((64, 0, -80, 34, 14, 13), (50, -2, -72, 16, 12, 12), (78, 2, -74, 15, 11, 10)):
            f.ell("Hi", (sx * x, y, z), (rx, ry, rz), flat=True)
    f.paint("Lo", lambda x, y, z: z < -84)
    for k in f.cells:
        g.cells.pop(k, None)
    return p


@prop(3, None)
def ArchGate_3():
    """Thunder Spire gate: two stepped copper Tesla towers with gold coils, a blocky bolt across the top, a storm rail"""
    p = Px({"Cop": (214, 112, 58), "CopD": (176, 84, 44), "Gold": (250, 196, 70), "Dark": (70, 78, 112), "DarkD": (50, 56, 88),
            "Glow": [(60, 200, 240), (84, 220, 255), (110, 232, 255), (190, 250, 255)]})
    s = 4.0
    g = p.grid(s)
    for sx in (-1, 1):
        x = sx * 88
        octa(g, "DarkD", (x, 0), 16, -92, -84)
        octa(g, "Glow", (x, 0), 16, -84, -80)
        octa(g, "Dark", (x, 0), 16, -80, -72)
        octa(g, "Gold", (x, 0), 12, -72, -64)
        octa(g, "Cop", (x, 0), 8, -64, 56, edge="CopD")
        for z in (24, 32, 40, 48):
            octa(g, "Gold", (x, 0), 12, z, z + 4)
        octa(g, "Cop", (x, 0), 12, 56, 64, edge="CopD")
        octa(g, "Cop", (x, 0), 8, 64, 68)
    box(g, "Dark", (-80, -s, -56), (80, s, -48))
    box(g, "Glow", (-76, -2 * s, -52), (76, 2 * s, -48))
    pts = ((-84, 64), (-60, 84), (-40, 68), (-16, 92), (0, 76), (20, 92), (40, 68), (60, 84), (84, 64))
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        n = int(max(abs(x1 - x0), abs(z1 - z0)) / s)
        for i in range(n + 1):
            x, z = x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n
            i0, k0 = math.floor(x / s), math.floor(z / s)
            for j in (-1, 0):
                g.cells[(i0, j, k0)] = g.cells[(i0, j, k0 - 1)] = "Glow"
    return p


@prop(4, None)
def ArchGate_4():
    """Starlight Orbit gate: a stepped white hull portal with chamfered corners, a cyan lining, light slits, four thrusters"""
    p = Px({"Hull": P.HULL, "HullD": (150, 162, 194), "Orange": (255, 146, 50), "Glow": [(50, 200, 240), (70, 226, 255), (96, 238, 255), (190, 250, 255)]})
    s = 4.0
    g = p.grid(s)

    def d(x, z):
        return max(abs(x) - 72, abs(z) - 42, (abs(x) + abs(z) - 92) * 0.75)
    g._fill("Hull", (-96, -8, -64), (96, 8, 64), lambda x, y, z: abs(y) < 8 and 0 < d(x, z) < 20, None)
    g.paint("Glow", lambda x, y, z: d(x, z) < 4 or (4 < abs(y) and 10 < d(x, z) < 14 and (abs(x) < 36 or abs(z) < 14)))
    g.paint("HullD", lambda x, y, z: d(x, z) > 16 and abs(y) < 4, only=["Hull"])
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * 84, sz * 56
            octa(g, "Hull", (x, z), 12, -16, 16, axis="y")
            octa(g, "Orange", (x, z), 12, -12, -8, axis="y")
            octa(g, "Orange", (x, z), 12, 8, 12, axis="y")
            for y0 in (-20, 16):
                octa(g, "Glow", (x, z), 8, y0, y0 + 4, axis="y")
    return p


@prop(5, None)
def ArchGate_5():
    """Lunar Crater gate: a stepped silver ring with a bright lining, a crescent moon and stars on top, moon rocks below"""
    p = Px({"Sil": (186, 196, 226), "SilD": (134, 146, 190), "Gold": (255, 212, 92), "Rock": (176, 178, 202), "RockD": (136, 138, 166),
            "Glow": [(170, 216, 250), (200, 234, 255), (222, 244, 255), (255, 255, 255)]})
    s = 4.0
    g = p.grid(s)
    g._fill("Sil", (-96, -8, -66), (96, 8, 66), lambda x, y, z: abs(y) < 8 and 0 <= rrect(x, z, 72, 42, 36) < 20, None)
    g.paint("Glow", lambda x, y, z: rrect(x, z, 72, 42, 36) < 4)
    g.paint("SilD", lambda x, y, z: rrect(x, z, 72, 42, 36) > 13)
    g._fill("Gold", (-24, -4, 62), (24, 4, 108), lambda x, y, z: abs(y) < 4 and math.hypot(x, z - 82) < 21 and math.hypot(x - 9, z - 88) > 16, None)
    for sx in (-1, 1):
        stamp(g, "Gold", sx * 46, 76, STAR)
        stamp(g, "Gold", sx * 80, 66, STAR_S)
    r = p.grid(s)
    for x, z, q in ((0, -86, 15), (-40, -80, 9), (40, -80, 9)):
        r.ell("Rock", (x, 0, z), (q, q * 0.8, q * 0.9), flat=True)
    r.paint("RockD", lambda x, y, z: hsh(int(x / 8 + 40), int(y / 8 + 40), int(z / 8 + 40)) < 0.3)
    r.carve(lambda x, y, z: z < -104)
    return p


@prop(6, None)
def ArchGate_6():
    """Zodiac Nebula gate: a gold-edged magenta arch with white star blocks on two white pillars, a big star on top"""
    p = P.P({"Gold": (255, 206, 84), "Mag": (206, 62, 196), "MagD": (140, 44, 186), "White": (246, 242, 252),
             "Star": [(240, 236, 250)] + [(255, 255, 255)] * 3})
    s = 4.0
    g = p.grid(s)

    def d(x, z):
        return rrect(x, z, 72, 42, 36 if z > 0 else 12)
    g._fill("Mag", (-96, -8, -66), (96, 8, 66), lambda x, y, z: abs(y) < 8 and 0 <= d(x, z) < 20, None)
    g.paint("MagD", lambda x, y, z: d(x, z) > 10)
    g.paint("Gold", lambda x, y, z: d(x, z) < 4 or d(x, z) >= 16)
    for k in range(9):
        a = math.radians(20 + 17.5 * k)
        cx, cz = 86 * math.cos(a), 14 + 42 * math.sin(a)
        g.paint("Star", lambda x, y, z, cx=cx, cz=cz: abs(x - cx) < 3 and abs(z - cz) < 3, only=["Mag", "MagD"])
    for sx in (-1, 1):
        x = sx * 84
        box(g, "White", (x - 12, -12, -60), (x + 12, 12, 16))
        box(g, "MagD", (x - 4, -12, -48), (x + 4, 12, 4))
        for z0, z1, w in ((-72, -60, 16), (16, 24, 16)):
            box(g, "Gold", (x - w, -w, z0), (x + w, w, z1))
    box(g, "Gold", (-8, -4, 62), (8, 4, 70))
    stamp(g, "Gold", 0, 84, STAR)
    box(g, "Gold", (-2, -4, -80), (2, 4, -60))
    stamp(g, "Gold", 0, -88, STAR_S)
    return p


def stadium_pt(u, d, hw, hh):
    """point (x, z) on the stadium rrect(x, z, hw, hh, hh) pushed d outward, u in [0, 1) once round the loop"""
    a, r = hw - hh, hh + d
    p = (u % 1) * (4 * a + 2 * math.pi * r)
    for x0, z0, sx, t0 in ((-a, r, 1, None), (a, 0, 0, math.pi / 2), (a, -r, -1, None), (-a, 0, 0, -math.pi / 2)):
        run = 2 * a if t0 is None else math.pi * r
        if p < run:
            return (x0 + sx * p, z0) if t0 is None else (x0 + r * math.cos(t0 - p / r), r * math.sin(t0 - p / r))
        p -= run
    return (-a, r)


def dspire(v, key, edge, x, y, z0, h, r, lean=(0.0, 0.0), n=3):
    """sky_props.spire hanging down from z0: n octagon tiers narrowing from r, the last tier and a pointed tip glow"""
    for i in range(n):
        octa(v, "Glow" if i == n - 1 else key, (x + lean[0] * i, y + lean[1] * i), r * (1 - 0.62 * i / n), z0 - h * (i + 1) / n,
             z0 - h * i / n, edge=None if i == n - 1 else edge)
    octa(v, "Glow", (x + lean[0] * n, y + lean[1] * n), max(v.s, r * 0.2), z0 - h * (1 + 0.6 / n), z0 - h)


@prop(7, None)
def ArchGate_7():
    """Mars Magma Core gate (REF-199): a stadium ring of chunky basalt plates in two courses split by sunken glowing lava
    cracks, a lava lining round the opening (144 x 84) and sixteen leaning solar-flare tongues round the rim"""
    p = P.P({"Rock": (118, 52, 46), "RockD": (80, 38, 42), "Lava": (255, 116, 40),
             "Core": [(255, 160, 50), (255, 196, 72), (255, 218, 96), (255, 240, 150)],
             "Flare": (255, 206, 76), "FlareO": (255, 128, 36), "FlareR": (240, 72, 32)})
    s, hw, hh, t = 4.0, 72, 42, 20
    g = p.grid(s)
    seeds = [stadium_pt((k + 0.5 * hsh(k, 7)) / 9, 6 + 3 * hsh(k, 3), hw, hh) for k in range(9)]
    seeds += [stadium_pt((k + 0.5 + 0.5 * hsh(k, 9)) / 11, 15 + 3 * hsh(k, 4), hw, hh) for k in range(11)]

    def plate(x, z):
        """(nearest seed, distance gap to the second nearest): a gap under 3.2 is a crack"""
        (d0, i), (d1, _) = sorted((math.hypot(x - a, z - b), i) for i, (a, b) in enumerate(seeds))[:2]
        return i, d1 - d0

    def d(x, z):
        return rrect(x, z, hw, hh, hh)

    def body(x, y, z):
        e = d(x, z)
        if not 0 <= e < t:
            return False
        if e < 4:
            return abs(y) < 8
        i, gap = plate(x, z)
        return abs(y) < (4 if gap < 3.2 else 12 if hsh(i, 11) < 0.4 else 8)
    g._fill("Rock", (-hw - t, -12, -hh - t), (hw + t, 12, hh + t), body, None)
    g.paint("Core", lambda x, y, z: d(x, z) >= 4 and plate(x, z)[1] < 3.2)
    g.paint("Lava", lambda x, y, z: d(x, z) < 4)
    g.paint("RockD", lambda x, y, z: hsh(plate(x, z)[0], 5) < 0.45, only=["Rock"])
    a, r = hw - hh, hh + t
    w = (a + math.pi * r / 2) / 8  # folded quarter loop: four tongues a quarter, mirrored both ways

    def flame(x, y, z):
        e = d(x, z) - t
        if e < 0 or abs(y) >= 4:
            return False
        q = (abs(x) if abs(x) <= a else a + r * (math.pi / 2 - math.atan2(abs(z), abs(x) - a))) - 0.6 * e  # leaning tongues
        return any(e < h * (1 - abs(q - (k + 0.5) * 2 * w) / w) for k, h in enumerate((22, 14, 16, 8)))
    g._fill("FlareR", (-hw - t - 24, -4, -hh - t - 24), (hw + t + 24, 4, hh + t + 24), flame, None)
    g.paint("FlareO", lambda x, y, z: d(x, z) < t + 12, only=["FlareR"])
    g.paint("Flare", lambda x, y, z: d(x, z) < t + 4, only=["FlareO"])
    return p


@prop(8, None)
def ArchGate_8():
    """Saturnian Ice Rings gate (REF-201/202): a frosted ice-crystal arch on two pillars (opening 144 wide, open below),
    a raised gold ring band all round it, a crystal crown on top and crystal clusters on and under the feet"""
    p = Px({"Ice": (150, 222, 252), "IceD": (98, 176, 238), "Frost": (232, 248, 255), "Gold": (255, 210, 90), "GoldD": (232, 172, 64),
            "Glow": [(176, 232, 255), (206, 242, 255), (232, 250, 255), (255, 255, 255)]})
    s, t = 4.0, 20
    g = p.grid(s)

    def d(x, z):  # distance out from the arch's inner edge: straight pillars below z = 0, a rounded top above
        return rrect(x, z, 72, 42, 40) if z > 0 else abs(x) - 72

    def band(x, z):
        return 8 <= d(x, z) < 12
    g._fill("Ice", (-94, -12, -62), (94, 12, 64), lambda x, y, z: z > -62 and 0 <= d(x, z) < t and (abs(y) < 8 or (abs(y) < 12 and band(x, z))), None)
    g.paint("IceD", lambda x, y, z: d(x, z) >= 16 or hsh(int(x // 8 + 40), int(z // 8 + 40)) < 0.25)
    g.paint("Frost", lambda x, y, z: d(x, z) < 4)
    g.paint("Gold", lambda x, y, z: band(x, z) and abs(y) > 8)
    g.paint("GoldD", lambda x, y, z: band(x, z) and abs(y) < 8)
    spire(g, "Ice", "IceD", 0, 0, 56, 36, 14, n=3)
    for sx in (-1, 1):
        spire(g, "Ice", "IceD", sx * 26, 0, 54, 24, 9, n=3)
        spire(g, "Ice", "IceD", sx * 62, 0, 44, 18, 7, lean=(sx * 2, 0), n=2)
        g.ell("Frost", (sx * 82, 0, -64), (18, 12, 8), flat=True)
        spire(g, "Ice", "IceD", sx * 92, 0, -62, 16, 6, n=2)
        dspire(g, "Ice", "IceD", sx * 84, 0, -68, 24, 12, n=3)
        dspire(g, "Ice", "IceD", sx * 70, 0, -66, 14, 6, lean=(-sx * 2, 0), n=2)
    return p


@prop(9, None)
def ArchGate_9():
    """Cyber Mothership gate (REF-204/205): a violet tech portal (opening 144 x 84, chamfered top corners) with a neon
    tractor-beam lining and circuit groove, neon beam rings round both posts, a UFO docked on the header, flared feet"""
    p = P.P({"Vio": (132, 84, 230), "VioD": (84, 54, 168), "Plate": (60, 44, 118), "Hull": (200, 192, 238), "Dome": (228, 190, 255),
             "Neon": [(60, 220, 120), (84, 245, 144), (110, 255, 160), (196, 255, 214)]})
    s, t = 4.0, 16
    g = p.grid(s)

    def d(x, z):
        e = max(abs(x) - 72, abs(z) - 42)
        return max(e, (abs(x) + z - 92) * 0.7071) if z > 0 else e
    g._fill("Vio", (-88, -8, -58), (88, 8, 58), lambda x, y, z: abs(y) < 8 and 0 <= d(x, z) < t, None)
    g.carve(lambda x, y, z: 8 <= d(x, z) < 12 and abs(y) > 4)  # the circuit groove, front and back
    g.paint("Neon", lambda x, y, z: d(x, z) < 4 or 8 <= d(x, z) < 12)
    g.paint("VioD", lambda x, y, z: d(x, z) >= 12)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 72, sx * 92))
        for z0 in (-28, 16):  # beam rings: neon, dark plate, neon
            box(g, "Neon", (x0, -16, z0), (x1, 16, z0 + 12))
            box(g, "Plate", (x0, -16, z0 + 4), (x1, 16, z0 + 8))
        x0, x1 = sorted((sx * 60, sx * 96))
        box(g, "VioD", (x0, -12, -84), (x1, 12, -56))
        box(g, "Neon", (x0, -12, -76), (x1, 12, -72))
        x0, x1 = sorted((sx * 68, sx * 88))
        box(g, "Neon", (x0, -8, -88), (x1, 8, -84))
    box(g, "Vio", (-28, -12, 52), (28, 12, 68))
    box(g, "Plate", (-28, -12, 52), (28, 12, 56))
    stamp(g, "Neon", 0, 62, ["######", " #### ", "  ##  "], d=4)
    box(g, "Neon", (-8, -8, 68), (8, 8, 72))
    g.cyl("VioD", (0, 0), 16, 72, 76, flat=True)
    g.cyl("Hull", (0, 0), 26, 76, 80, flat=True)
    g.paint("Neon", lambda x, y, z: 76 < z < 80 and math.hypot(x, y) > 21 and int((math.atan2(y, x) + math.pi) / (math.tau / 12)) % 2 == 0)
    g.cyl("Vio", (0, 0), 16, 80, 84, flat=True)
    g.cyl("Dome", (0, 0), 9, 84, 92, flat=True)
    return p


LENS_N = 2.6  # superellipse power: an oval whose flanks hold the window's corners (an ellipse that does is nearly round)


def lens_q(x, z, a, b):
    return (abs(x / a) ** LENS_N + abs(z / b) ** LENS_N) ** (1 / LENS_N)


def lens(x, z, a, b, cz=0.0):
    """distance out from the oval |x/a|^n + |(z - cz)/b|^n = 1, along the ray from its centre (< 0 inside)"""
    z -= cz
    q = lens_q(x, z, a, b)
    return math.hypot(x, z) * (1 - 1 / q) if q > 1e-9 else -1e9


@prop(10, None)
def ArchGate_10():
    """Event Horizon gate (REF-208 without the clocks, which moved to section 13): one thick gold ring drawn into an oval
    (opening 172 x 124, a pale lip where the light bends), a thinner ultraviolet lensed copy behind it, lifted so its
    arc shows over the top, and dark violet rubble with amber sparks caught on its rim, drawn out along it as if
    orbiting. No pillars"""
    p = P.P({"Gold": (255, 190, 70), "GoldD": (226, 146, 48), "Lip": [(255, 214, 120), (255, 232, 160), (255, 242, 190), (255, 250, 222)],
             "Echo": (150, 100, 230), "Rock": (62, 44, 94), "RockD": (40, 28, 64),
             "Ember": [(236, 140, 50), (255, 172, 70), (255, 192, 92), (255, 214, 130)]})
    s, a, b, th = 4.0, 86, 62, 14
    g = p.grid(s)
    g._fill("Gold", (-a - th, -8, -b - th), (a + th, 8, b + th), lambda x, y, z: abs(y) < 8 and 0 <= lens(x, z, a, b) < th, None)
    g.paint("Lip", lambda x, y, z: lens(x, z, a, b) < 4)
    g.paint("GoldD", lambda x, y, z: lens(x, z, a, b) >= 10)
    g._fill("Echo", (-a - 24, 8, -b - 30), (a + 24, 16, b + 40), lambda x, y, z: 8 < y < 16 and 0 <= lens(x, z, a + 8, b + 10, 10) < 6, None)
    for n, (deg, r) in enumerate(((28, 9), (52, 7), (78, 11), (104, 8), (134, 10), (152, 6), (206, 10), (232, 7), (258, 11),
                                  (284, 8), (312, 10), (334, 6))):
        c, sn = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        rho = 1 / lens_q(c, sn, a, b) + th - 2  # centred just inside the outer edge: caught on the rim
        t = P.X.Vox(s, {})
        cx, cz = rho * c, rho * sn
        t._fill("Rock" if n % 3 else "RockD", (cx - 2 * r, -12, cz - 2 * r), (cx + 2 * r, 4, cz + 2 * r),
                lambda x, y, z, cx=cx, cz=cz, c=c, sn=sn, r=r: (((x - cx) * c + (z - cz) * sn) / (0.8 * r)) ** 2 +
                (((z - cz) * c - (x - cx) * sn) / (1.7 * r)) ** 2 + ((y + 4) / 8) ** 2 <= 1, None)
        P.merge(g, t)
    g.paint("Ember", lambda x, y, z: hsh(math.floor(x / s) + 99, math.floor(y / s) + 99, math.floor(z / s) + 99) < 0.2, only=["Rock", "RockD"])
    return p


@prop(11, None)
def ArchGate_11():
    """Mount Olympus gate (REF-211): a marble temple front, four fluted columns with gold bases and capitals each side of
    the opening (153 x 72) on three steps, an entablature with a gold triglyph frieze, a low pediment with Zeus's gold
    thunderbolt in relief across it and gold acroteria on its three corners, the front standing on a golden cumulus bank
    (it balances the pediment, so the opening sits on the flight line)"""
    p = P.P({"Marble": (244, 240, 230), "MarbleD": (212, 204, 192), "Tymp": (222, 212, 198), "Gold": (255, 206, 70), "GoldD": (226, 160, 50),
             "Bolt": [(232, 150, 20), (255, 186, 30), (255, 214, 40), (255, 240, 120)],
             "Hi": [(220, 176, 112), (240, 200, 140), (255, 228, 170), (255, 248, 224)],
             "Lo": [(196, 150, 96), (220, 172, 112), (246, 204, 140), (255, 226, 176)]})
    c0, X0 = 80, 104  # inner column centre; half-width of the steps, entablature and pediment
    st = p.grid(2.0)
    for k, (z0, y0, y1) in enumerate(((-48, -14, 12), (-44, -10, 10), (-40, -6, 8))):
        box(st, "Marble" if k % 2 else "MarbleD", (-X0, y0, z0), (X0, y1, z0 + 4))
    box(st, "Marble", (-X0, -4, 36), (X0, 4, 42))  # architrave
    box(st, "Gold", (-X0, -4, 42), (X0, 4, 46))  # frieze
    st.paint("GoldD", lambda x, y, z: abs(y) > 2 and math.floor((x + X0) / 8) % 2 == 0, only=["Gold"])  # triglyphs
    box(st, "Marble", (-X0, -6, 46), (X0, 6, 50))  # cornice

    def rake(x):
        return 50 + 24 * (1 - abs(x) / X0)
    st._fill("Tymp", (-X0, -4, 50), (X0, 4, 76), lambda x, y, z: abs(y) < 4 and 50 <= z <= rake(x), None)
    st._fill("Marble", (-X0, -6, 50), (X0, 6, 76), lambda x, y, z: abs(y) < 6 and abs(x) <= X0 and 50 <= z and rake(x) - 5 < z <= rake(x), None)
    pts = ((-46, 58), (-6, 53), (-10, 61), (46, 54))  # a Z-shaped thunderbolt lying in the tympanum, raised on both faces
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        for i in range(25):
            x, z = x0 + (x1 - x0) * i / 24, z0 + (z1 - z0) * i / 24
            box(st, "Bolt", (x - 2, -6, z - 2), (x + 2, 6, z + 2))
    for lo, hi in (((-6, -4, 74), (6, 4, 78)), ((-4, -4, 78), (4, 4, 82)), ((-2, -2, 82), (2, 2, 84))):  # acroteria
        box(st, "Gold", lo, hi)
    for sx in (-1, 1):
        for lo, hi in (((92, -4, 50), (X0, 4, 54)), ((96, -2, 54), (102, 2, 58))):
            box(st, "Gold", (min(sx * lo[0], sx * hi[0]), lo[1], lo[2]), (max(sx * lo[0], sx * hi[0]), hi[1], hi[2]))
    cg = p.grid(1.0)
    for sx in (-1, 1):
        for i in range(4):
            cx = sx * (c0 + 7 * i)
            octa(cg, "Gold", (cx, 0), 3, -36, -34)
            octa(cg, "Marble", (cx, 0), 2, -34, 32, edge="MarbleD")
            octa(cg, "Gold", (cx, 0), 3, 32, 34)
            octa(cg, "Marble", (cx, 0), 3, 34, 36)
    cl = p.grid(6.0)  # 4-stud cells cost 1,400 tris here
    for n, (x, z, rx, rz) in enumerate(((-76, -58, 30, 18), (-30, -62, 30, 22), (18, -60, 30, 20), (68, -58, 34, 18), (-4, -74, 26, 12))):
        cl.ell("Hi", (x, (hsh(n, 3) - 0.5) * 6, z), (rx, 16, rz), flat=True)
    cl.carve(lambda x, y, z: z > -46 or z < -84 or abs(x) > X0)
    cl.paint("Lo", lambda x, y, z: z < -72)
    return p


@prop(12, None)
def ArchGate_12():
    """Astral Pantheon gate (REF-214): a rose-gold crown ring round the whole tunnel with twelve frosted-glass points, each
    tipped by a white star. Built at stud size to spin on the flight line
    (Util.SpinBlades, as the armillary ring): its inner radius 114 clears the window's corner (108.5 from the axis) at
    every turn, and at about 326 wide Util.FitWidth keeps it as it is"""
    p = P.P({"Rose": (255, 170, 140), "Glass": (196, 236, 236), "Star": [(226, 240, 244)] + [(255, 255, 255)] * 3})
    g = p.grid(4.0)
    g._fill("Rose", (-134, -8, -134), (134, 8, 134), lambda x, y, z: abs(y) < 8 and 114 <= math.hypot(x, z) <= 130, None)
    st = p.grid(2.0)
    for k in range(12):
        ca, sa = math.cos(math.radians(30 * k)), math.sin(math.radians(30 * k))

        def uv(x, z, ca=ca, sa=sa):
            return x * ca + z * sa, -x * sa + z * ca

        def point(x, y, z):
            u, v = uv(x, z)
            return abs(y) < 4 and 128 <= u <= 152 and abs(v) <= 2 + 18 * (152 - u) / 24

        def star(x, y, z):
            u, v = uv(x, z)
            return abs(y) < 4 and abs(u - 156) ** 0.8 + abs(v) ** 0.8 <= 9 ** 0.8
        lo, hi = (140 * ca - 30, -4, 140 * sa - 30), (140 * ca + 30, 4, 140 * sa + 30)
        g._fill("Glass", lo, hi, point, None)
        st._fill("Star", (156 * ca - 10, -4, 156 * sa - 10), (156 * ca + 10, 4, 156 * sa + 10), star, None)
    return p


def tusk_line(sx):
    """ArchGate_13 tusk centreline, root to tip as (x, z) points (sx = 1 the right tusk): the heading turns 110 degrees,
    faster toward the tip, so the tusk bows out round the flight window and crosses its twin over the middle"""
    x, z, out = 108.0, -140.0, [(108.0, -140.0)]
    for i in range(40):
        th = math.radians(70 + 110 * ((i + 0.5) / 40) ** 1.4)
        x, z = x + math.cos(th) * 9.5, z + math.sin(th) * 9.5
        out.append((x, z))
    return [(sx * a, b) for a, b in out]


def near(pts, x, z):
    """(u 0..1 along the polyline, distance, nearest point) for the point (x, z)"""
    best, n = (1e9, 0.0, pts[0]), len(pts) - 1
    for i in range(n):
        (ax, az), (bx, bz) = pts[i], pts[i + 1]
        dx, dz = bx - ax, bz - az
        t = max(0.0, min(1.0, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz)))
        d = math.hypot(x - ax - t * dx, z - az - t * dz)
        if d < best[0]:
            best = (d, (i + t) / n, (ax + t * dx, az + t * dz))
    return best[1], best[0], best[2]


def watch(v, key, dial, cx, y0, cz, R, gap, hands=True):
    """a broken pocket-watch face (REF-208) on grid v, facing the flyer: a gold rim, a cream dial with two dark hands and
    a wedge of the face knocked out (gap = (from, to) degrees clockwise from 12)"""
    def inside(x, y, z):
        a = math.degrees(math.atan2(x - cx, z - cz)) % 360
        return abs(y - y0) < 2.5 and math.hypot(x - cx, z - cz) <= R and not gap[0] <= a <= gap[1]
    v._fill(key, (cx - R, y0 - 3, cz - R), (cx + R, y0 + 3, cz + R), inside, None)
    v.paint(dial, lambda x, y, z: math.hypot(x - cx, z - cz) < R - 2.5, only=[key])
    if hands:
        v.paint("Ink", lambda x, y, z: (abs(x - cx) < 1.2 and 0 <= z - cz < R * 0.6) or (abs(z - cz) < 1.2 and 0 <= x - cx < R * 0.45), only=[dial])


@prop(13, None)
def ArchGate_13():
    """Chrono Sanctum gate (REF-208's clocks): two giant ivory tusks bowing out round the opening (a gently pointed arch)
    and crossing at the apex in a brass binding, a brass collar and two brass bands on each and a shaded outer side; a brass clock face hung from the crossing (bronze chapter ring, ivory hour marks, verdigris hands
    at ten past ten); broken pocket-watch faces and gold shards floating round the two feet. Flat 2.5D slabs on
    5-stud cells, like ArchGate_10, to stay in the triangle budget"""
    p = P.P({"Ivory": (242, 230, 200), "IvoryD": (184, 160, 126), "Brass": (206, 146, 60),
             "BrassD": (130, 84, 40), "Face": (236, 190, 100), "Chapter": (120, 76, 40), "Mark": (250, 240, 214),
             "Hand": [(30, 170, 150), (50, 206, 184), (64, 224, 200), (150, 250, 232)], "Dial": (250, 242, 220), "Ink": (70, 50, 46),
             "Gold": (255, 200, 80)})
    s = 5.0
    g = p.grid(s)
    lines = [tusk_line(sx) for sx in (1, -1)]
    n = len(lines[0]) - 1

    def band(u):  # root collar and two bands
        return u < 0.06 or 0.3 < u < 0.34 or 0.56 < u < 0.6

    def r(u):
        return 17 - 14 * u ** 0.9 + (3 if band(u) else 0)
    for i in range(-36, 36):
        for k in range(-36, 36):
            x, z = (i + 0.5) * s, (k + 0.5) * s
            hit = [t for t in (near(pts, x, z) for pts in lines) if t[1] <= r(t[0])]
            if not hit:
                continue
            u, d, q = min(hit, key=lambda t: t[1])
            key = "Brass" if band(u) else "IvoryD" if math.hypot(x, z) > math.hypot(*q) + 5 else "Ivory"
            for j in range(-2, 2):
                g.cells[(i, j, k)] = key
    za = next(z for (x0, z), (x1, _) in zip(lines[0], lines[0][1:]) if x0 > 0 >= x1)  # the crossing
    box(g, "Brass", (-10, -15, za - 10), (10, 15, za + 10))
    c = p.grid(3.0)
    R, cy = 30, za - 46
    box(c, "BrassD", (-1.5, -1.5, cy + R - 3), (1.5, 1.5, za - 9))  # the hanger
    c._fill("Brass", (-R, -6, cy - R), (R, 6, cy + R),
            lambda x, y, z: math.hypot(x, z - cy) <= R and abs(y) < (6 if math.hypot(x, z - cy) > R - 4 else 3), None)
    c.paint("Face", lambda x, y, z: math.hypot(x, z - cy) <= R - 13)
    c.paint("Chapter", lambda x, y, z: R - 13 < math.hypot(x, z - cy) <= R - 4)
    for h in range(12):
        a = math.radians(30 * h)
        mx, mz = (R - 8.5) * math.sin(a), cy + (R - 8.5) * math.cos(a)
        c._fill("Mark", (mx - 4, -6, mz - 4), (mx + 4, 6, mz + 4), lambda x, y, z, mx=mx, mz=mz: abs(y) < 6 and math.hypot(x - mx, z - mz) < 2.6, None)
    for deg, L in ((-60, 13), (60, 21)):  # hour hand on ten, minute hand on two
        a = math.radians(deg)
        c._fill("Hand", (-R, -6, cy - R), (R, 6, cy + R), lambda x, y, z, a=a, L=L: abs(y) < 6 and P.seg_d(x, z - cy, (0, 0),
                (L * math.sin(a), L * math.cos(a))) < 2.2, None)
    box(c, "BrassD", (-3, -7, cy - 3), (3, 7, cy + 3))  # the hub
    f = p.grid(2.5)
    for sx in (1, -1):
        for cx, y0, cz, R2, gap in ((146, -5, -112, 12, (100, 150)), (76, 5, -148, 7, (200, 260))):
            watch(f, "Gold", "Dial", sx * cx, y0, cz, R2, gap if sx > 0 else (360 - gap[1], 360 - gap[0]))
        box(f, "Gold", (sx * 160 - 2.5, -2.5, -136), (sx * 160 + 2.5, 2.5, -131))
    return p


@prop(14, None)
def ArchGate_14():
    """World Tree gate: two bark branches grow in from the sides and braid round the tunnel into a round wreath (inner
    radius 116): two strands in two barks swapping between its inner and outer edge, the one on top changing at each of
    sixteen crossings; leaves with glowing lime tips round its rim, pink and white flowers, and three large lantern-fruits
    (gold glow, bark cap and leaves, a short line of white stars) hanging from its top above the window. Flat 2.5D on
    5-stud cells, like ArchGate_12"""
    p = P.P({"Bark": (112, 72, 44), "BarkL": (170, 116, 70), "Leaf": (50, 134, 64),
             "LeafL": [(110, 200, 80), (140, 228, 96), (170, 255, 120), (210, 255, 170)], "Pink": (255, 136, 186), "White": (255, 246, 226),
             "Vine": (44, 104, 54), "Cap": (104, 66, 38), "Lamp": [(240, 166, 48), (255, 196, 76), (255, 220, 118), (255, 242, 176)],
             "Dot": [(240, 240, 230)] + [(255, 255, 250)] * 3})
    s, Rc, W, k = 5.0, 129, 13, 8
    g = p.grid(s)

    def strand(x, z):
        a = math.atan2(z, x) * k
        rho, ra = (math.hypot(x, z) - Rc) / W, 0.5 * math.sin(a)
        ina, inb = abs(rho - ra) < 0.55, abs(rho + ra) < 0.55
        return "Bark" if ina and (math.cos(a) > 0 or not inb) else "BarkL"
    g._fill("Bark", (-150, -8, -150), (150, 8, 150), lambda x, y, z: abs(y) < 8 and abs(math.hypot(x, z) - Rc) <= W, None)
    for c in g.cells:
        g.cells[c] = strand((c[0] + 0.5) * s, (c[2] + 0.5) * s)
    for sx, key in ((1, "BarkL"), (-1, "Bark")):  # the branches coming in from the sides
        g._fill(key, (sx * 146 - 30, -8, -50), (sx * 146 + 30, 8, 0),
                lambda x, y, z, sx=sx: abs(y) < 8 and P.seg_d(x, z, (sx * 136, -12), (sx * 152, -26)) <= 10, None)
    for i in range(12):
        a = math.radians(15 + 30 * i)
        ca, sa = math.cos(a), math.sin(a)
        cx, cz = (Rc + W - 1) * ca, (Rc + W - 1) * sa

        def leaf(x, y, z, cx=cx, cz=cz, ca=ca, sa=sa):
            t, rr = (x - cx) * -sa + (z - cz) * ca, (x - cx) * ca + (z - cz) * sa  # along the rim, outward
            return abs(y) < 13 and (t / 10) ** 2 + (rr / 6) ** 2 <= 1
        g._fill("Leaf", (cx - 12, -13, cz - 12), (cx + 12, 13, cz + 12), leaf, None)
        g.paint("LeafL", lambda x, y, z, cx=cx, cz=cz, ca=ca, sa=sa: (x - cx) * -sa + (z - cz) * ca > 3, only=["Leaf"])
        if i % 2 == 0:
            fx, fz = cx - 6 * sa - 4 * ca, cz + 6 * ca - 4 * sa
            box(g, "Pink" if i % 4 == 0 else "White", (fx - 2.5, -17.5, fz - 2.5), (fx + 2.5, 17.5, fz + 2.5))
    lg = p.grid(4.0)
    for x, R, zc in ((-46, 10, 76), (0, 13, 74), (46, 10, 76)):
        top = math.sqrt((Rc - W) ** 2 - x * x)
        box(lg, "Vine", (x - 2, -2, zc + R), (x + 1.9, 1.9, top + 4))
        lg.ell("Lamp", (x, 0, zc), (R, R, R * 1.15), flat=True)
        box(lg, "Cap", (x - R * 0.5, -R * 0.5, zc + R * 0.85), (x + R * 0.5, R * 0.5, zc + R * 1.25))
        for sx in (-1, 1):
            box(lg, "Leaf", (x + sx * R * 0.5 - 3, -2, zc + R * 0.95), (x + sx * R * 0.5 + 3, 1.9, zc + R * 1.3))
        ic, kc = math.floor(x / 4), math.floor(zc / 4)
        for front in (True, False):
            lg.front_paint("Dot", lambda px, pz, ic=ic, kc=kc: (math.floor(px / 4) - ic, math.floor(pz / 4) - kc) in {(0, 0), (1, 1), (-1, -1)},
                           from_front=front)
    return p


@prop(15, None)
def ArchGate_15():
    """Starsea Lagoon gate: a ring of deep lagoon water round the tunnel (inner radius 116) with a pale inner lip and a
    white foam crest on top, four pearls raised on both faces, branching coral (coral-pink, lilac, yellow) over its top,
    and two giant ribbed clam shells, gold-rimmed, hinged at its lower corners with the ring's rim held between their
    valves. Flat 2.5D on 5-stud cells"""
    p = P.P({"Water": (36, 140, 200), "WaterL": [(90, 196, 218), (120, 222, 228), (150, 238, 234), (196, 252, 246)],
             "Foam": [(214, 236, 240), (236, 248, 250), (248, 255, 255), (255, 255, 255)],
             "Pearl": [(214, 200, 222), (236, 226, 242), (248, 244, 252), (255, 255, 255)], "Shell": (252, 218, 206), "ShellD": (222, 144, 146),
             "Rim": (255, 206, 90), "C0": (255, 118, 108), "C1": (186, 134, 230), "C2": (255, 206, 84)})
    s = 5.0
    g = p.grid(s)
    g._fill("Water", (-145, -8, -145), (145, 8, 145), lambda x, y, z: abs(y) < 8 and 116 <= math.hypot(x, z) <= 140, None)
    g.paint("WaterL", lambda x, y, z: math.hypot(x, z) < 122)
    g.paint("Foam", lambda x, y, z: math.hypot(x, z) > 134 and z > 90)
    for sx in (1, -1):  # the clams: two flat ribbed valves either side of the ring, hinged at the lower corner
        hx, hz = sx * 130, -150
        da = math.atan2(-hz, -hx)

        def fan(x, z, hx=hx, hz=hz, da=da):
            return math.hypot(x - hx, z - hz) <= 70 and abs((math.atan2(z - hz, x - hx) - da + math.pi) % math.tau - math.pi) <= math.radians(50)
        g._fill("Shell", (hx - 72, -18, hz - 72), (hx + 72, 18, hz + 72), lambda x, y, z, fan=fan: 8 < abs(y) < 18 and fan(x, z), None)
        g.paint("ShellD", lambda x, y, z, hx=hx, hz=hz, sx=sx: sx * x > 0 and math.floor(math.atan2(z - hz, x - hx) / (math.pi / 10)) % 2 == 0,
                only=["Shell"])
        g.paint("Rim", lambda x, y, z, hx=hx, hz=hz, sx=sx: sx * x > 0 and math.hypot(x - hx, z - hz) > 62, only=["Shell", "ShellD"])
        box(g, "ShellD", (hx - 10, -18, hz - 12), (hx + 10, 18, hz + 6))  # the hinge
    for i, a in enumerate((58, 74, 90, 106, 122)):  # coral over the top
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        segs = [((136 * ca, 136 * sa), (156 * ca, 156 * sa), 4)]
        for t in (-1, 1):
            e = math.radians(a + 13 * t)
            segs.append(((146 * ca, 146 * sa), (158 * math.cos(e), 158 * math.sin(e)), 3))
        g._fill("C%d" % (i % 3), (-170, -5, 120), (170, 5, 170),
                lambda x, y, z, segs=segs: abs(y) < 5 and any(P.seg_d(x, z, a0, b0) <= w for a0, b0, w in segs), None)
    for a in (0, 180, 255, 285):  # pearls along it, raised on both faces
        cx, cz = 128 * math.cos(math.radians(a)), 128 * math.sin(math.radians(a))
        g._fill("Pearl", (cx - 8, -13, cz - 8), (cx + 8, 13, cz + 8), lambda x, y, z, cx=cx, cz=cz: abs(y) < 13 and math.hypot(x - cx, z - cz) < 6.5, None)
    return p


SECTION_ACCENTS = ((120, 230, 70), (255, 120, 210), (60, 220, 255), (70, 200, 255), (170, 210, 255), (255, 90, 220), (255, 110, 40),
                   (120, 225, 255), (90, 255, 150), (150, 90, 255), (190, 220, 90), (255, 170, 140), (64, 224, 200), (255, 214, 110),
                   (255, 120, 110), (255, 255, 250))  # ZonesConfig accents of sections 1-16 (13-16: the Day 17 design)


@prop(16, None)
def ArchGate_16():
    """First Light gate: a sunburst, a gold ring round the tunnel (inner radius 116, a deep-gold inner lip) with sixteen
    pearl-crystal rays, long and short in turn, each a two-tone blade with a gold collar and a tip in one section's accent:
    section 1's green just right of the top running clockwise to section 16's white on top. Lilac shadow halves and
    deep gold keep it readable on the white sky (risk 10). Flat 2.5D on 5-stud cells"""
    p = P.P({"Gold": (255, 204, 84), "GoldD": (204, 136, 44), "Pearl": [(206, 196, 228), (226, 220, 240), (242, 238, 250), (252, 250, 255)],
             "PearlD": (176, 160, 214), **{"T%d" % i: c for i, c in enumerate(SECTION_ACCENTS)}})
    s = 5.0
    g = p.grid(s)
    g._fill("Gold", (-135, -8, -135), (135, 8, 135), lambda x, y, z: abs(y) < 8 and 116 <= math.hypot(x, z) <= 128, None)
    g.paint("GoldD", lambda x, y, z: math.hypot(x, z) < 121)
    for k in range(16):
        a = math.radians(90 - 22.5 * (k + 1))
        ca, sa = math.cos(a), math.sin(a)
        L = 164 if k % 2 else 150  # even sections long

        def uv(x, z, ca=ca, sa=sa):
            return x * ca + z * sa, -x * sa + z * ca

        def ray(x, y, z, L=L, uv=uv):
            u, v = uv(x, z)
            return abs(y) < 5 and 129 <= u <= L and abs(v) <= 1.5 + 8.5 * min(1, (L - u) / (L - 136)) * min(1, (u - 126) / 8)
        g._fill("Pearl", (146 * ca - 40, -5, 146 * sa - 40), (146 * ca + 40, 5, 146 * sa + 40), ray, None)
        g.paint("PearlD", lambda x, y, z, uv=uv: uv(x, z)[1] > 0, only=["Pearl"])
        g.paint("Gold", lambda x, y, z, uv=uv, L=L: L - 17 <= uv(x, z)[0] < L - 12, only=["Pearl", "PearlD"])
        g.paint("T%d" % k, lambda x, y, z, uv=uv, L=L: uv(x, z)[0] >= L - 12, only=["Pearl", "PearlD"])
    return p


SPIN_GATES = {"ArchGate_12"}  # turned about the flight line in game


def window(name):
    """the exported ArchGate fitted as Corridor.buildGate fits it (Util.FitWidth: a width outside 260..340 scales to 278)
    and pivoted on the flight line must leave the flight window open (CorridorMath HALF_WIDTH 100 x HALF_HEIGHT 42); a
    spinning gate must clear the window's corner circle. Voxel faces are axis-aligned rectangles, so their x-z bounds
    are exact. Prints the clearance in game studs"""
    P.A.begin()
    obs = P._load(name)
    P.bpy.context.view_layer.update()
    rects = []
    for o in obs:
        for poly in o.data.polygons:
            vs = [o.matrix_world @ o.data.vertices[i].co for i in poly.vertices]
            rects.append((min(v.x for v in vs), max(v.x for v in vs), min(v.z for v in vs), max(v.z for v in vs)))
    W = max(r[1] for r in rects) - min(r[0] for r in rects)
    f = 1.0 if 260 <= W <= 340 else 278 / W
    if name in SPIN_GATES:
        gap = min(math.hypot(max(x0, -x1, 0), max(z0, -z1, 0)) for x0, x1, z0, z1 in rects) * f - math.hypot(100, 42)
    else:
        gap = min(max(x0 * f - 100, -100 - x1 * f, z0 * f - 42, -42 - z1 * f) for x0, x1, z0, z1 in rects)
    print("WINDOW %s %s width %.1f scale %.3f clearance %.2f studs%s" % (name, "PASS" if gap > 0 else "FAIL", W, f, gap,
                                                                       " (spin)" if name in SPIN_GATES else ""))
    return gap > 0


@prop(3, None)
def TeslaCoil():
    """floating Tesla coil: a dark stepped rock, a silver column, copper coil plates, a wide silver crown"""
    p = P.P({"Cop": (236, 140, 70), "CopL": (255, 190, 110), "Dark": (74, 82, 116), "DarkD": (54, 60, 92), "Silver": (206, 214, 232)})
    g = p.grid(0.8)
    g.ell("Dark", (0, 0, 0), (5.2, 5.2, 4), flat=True)
    g.ell("DarkD", (0, 0, -3), (3, 3, 4), flat=True)
    octa(g, "Silver", (0, 0), 1.6, 2.4, 27.2)
    for i in range(6):
        octa(g, "CopL" if i % 2 else "Cop", (0, 0), 3.2, 7.2 + 2.4 * i, 8.8 + 2.4 * i)
    octa(g, "Silver", (0, 0), 5.6, 26.4, 28.8)
    return p


WHITE4 = [(176, 182, 206), (212, 216, 232), (240, 242, 250), (255, 255, 255)]


@prop("primitive", None)
def VoxBall():
    """stands in for every decor Ball part (WorldBuilder/Util.Part): a stepped ball, tinted by the part's colour"""
    p = P.P({"W": WHITE4})
    p.grid(1.0).ell("W", (0.5, 0.5, 0.5), (4.6, 4.6, 4.6), flat=True)
    return p


@prop("primitive", None)
def VoxDisc():
    """stands in for every decor Cylinder part: a stepped disc, axis on local X like the part it replaces"""
    p = P.P({"W": [WHITE4[1], WHITE4[2], WHITE4[2], WHITE4[3]]})
    g = p.grid(1.0)
    g._fill("W", (0, -6, -6), (1, 6, 6), lambda x, y, z: 0 < x < 1 and math.hypot(y, z) <= 5.75, None)
    return p


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    names = [a for a in args if a != "views"] or list(P.REG)
    os.makedirs(P.OUT, exist_ok=True)
    info_path = os.path.join(P.ROOT, "assets", "models", "Vox", "build_info.json")
    ok = {}
    for n in names:
        row = P.build(n)
        ok[n] = P.check(n)
        if n.startswith("ArchGate_"):
            ok[n] = window(n) and ok[n]
        info = json.load(open(info_path, encoding="utf-8"))
        info[n] = {"tris": row["tris"], "size": row["size"]}
        json.dump(info, open(info_path, "w", encoding="utf-8"), indent=1)
        if "views" in args:
            P.views(n, (255, 255, 255))
    print("ALL PASS" if all(ok.values()) else "FAILED %s" % [n for n in ok if not ok[n]])
