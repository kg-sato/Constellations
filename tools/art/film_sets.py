"""film_sets: the models of the four hub films (docs/FILM_PLAN.md rows 3 to 6): the Sky Forge, the Fusion sky, the Hall of
Wings, the Gift sky and the clouds they share. Headless Blender 4.3 only; the builder is filmkit.py (Roblox axes, studs).

  "<blender.exe>" -b --factory-startup -P tools/art/film_sets.py -- <pack ...> [views] [only=<Model>]

Packs: Forge, Fusion, Hall, Gift, Sky (none = all). Writes assets/models/FilmSets/Set<Pack>.glb + .json; "views" also renders
qa/film_sets/tmp/<Model>_<0..2>.jpg (front three-quarter, side, back) with a 5-stud figure for scale. tools/film_sets_swap.py uploads a
pack and builds ReplicatedStorage.Assets.FilmSets.<Model>; src/client/Cine/Sets.luau clones them.

Every model stands at its own origin, named in its docstring: the game moves it by that point.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402

import artlib as A  # noqa: E402
import filmkit as K  # noqa: E402

REG = {}


def model(pack, views=(1.0,)):
    def deco(fn):
        REG[fn.__name__] = dict(pack=pack, build=fn, zoom=views[0])
        return fn
    return deco


STONE = {"Stone": (176, 178, 196), "StoneD": (128, 130, 156), "StoneL": (206, 208, 220), "Dark": (74, 74, 102), "Gold": (246, 190, 58),
         "GoldD": (204, 140, 40)}
BASALT = {"Rock": (88, 74, 98), "RockD": (62, 52, 76), "RockL": (118, 100, 122), "Ash": (150, 134, 148), "Red": (142, 66, 52)}


# ---------------------------------------------------------------------------------------------------------------- Forge

@model("Forge")
def ForgeColossus():
    """a winged stone giant, 180 studs to the crest: feet at y 0 on a plinth, both fists before the chest round a chain.
    Origin: the ground under the middle of the plinth. The chain hangs from (0, 106, -52)."""
    m = K.Model("ForgeColossus", STONE, stud=(4, 4))
    g = m.grid(4, (-128, 0, -68), (128, 208, 60))
    X, Y, Z = g.X, g.Y, g.Z
    # wings first, so the body stands in front of them: flat layers (long feathers behind, coverts before), each feather
    # one cell behind the next, so every edge throws a line
    sh, wr = np.array((14.0, 130.0)), np.array((60.0, 180.0))

    def fan(root, deg, L, w, z, key):
        t = math.radians(deg)
        g.put(key, g.feather((root[0], root[1], z), (root[0] + L * math.cos(t), root[1] + L * math.sin(t), z), w, 7.6))
    long = [(0.0, 16, 58), (0.02, 0, 66), (0.05, -17, 76), (0.1, -33, 88), (0.16, -48, 98), (0.24, -61, 104), (0.36, -72, 102), (0.5, -80, 94), (0.66, -86, 82), (0.84, -90, 68)]
    for i, (u, deg, L) in enumerate(long):
        fan(wr + (sh - wr) * u, deg, L, 20, 34 if i % 2 else 30, "StoneD" if i % 2 else "Stone")
    for i, (u, deg, L) in enumerate(long):
        fan(wr + (sh - wr) * u, deg + 3, L * 0.56, 19, 22 if i % 2 else 26, "Stone" if i % 2 else "StoneL")
    g.put("StoneL", g.cap((sh[0], sh[1], 20), (wr[0], wr[1], 21), 9, 7))
    g.put("Gold", g.cap((wr[0], wr[1], 20), (wr[0] + 3, wr[1] + 5, 18), 8.5))
    g.put("Gold", g.cap((36, 154, 18), (39, 157.5, 18), 9.5))
    # plinth
    g.put("StoneD", g.box((0, 0, -36), (45, 9, 36)))
    g.put("Stone", g.box((0, 9, -30), (39, 15, 30)))
    g.put("Gold", g.box((0, 15, -30), (39, 18, 30)) & ~g.box((-1, 15, -27), (36, 18, 27)))
    g.put("StoneD", g.box((0, 15, -27), (36, 18, 27)))
    # legs: feet, greaves, knees, thighs
    g.put("StoneD", g.rbox((16, 23, -5), (9, 6, 16), (0, -8, 0), rnd=3))
    g.put("Stone", g.cap((16, 26, 2), (14, 56, 0), 10, 9))
    g.put("Gold", g.rbox((16, 42, -7), (7.5, 15, 5), (0, -6, 0), taper=(1.1, 1), rnd=2))
    g.put("GoldD", g.ell((15, 60, -5), (8, 7, 8)))
    g.put("Stone", g.cap((14, 62, 1), (12, 88, 2), 10.5, 13))
    # skirt of straps
    skirt = g.cyl((0, 84, 2), 33, 14, r2=23, sides=0) & (abs(X) <= 40)
    g.put("StoneD", skirt)
    straps = skirt & (np.floor((np.arctan2(X, -(Z - 2)) + 10) / 0.30).astype(int) % 2 == 0)
    g.put("Stone", straps)
    g.put("Gold", straps & (Y < 75))
    g.put("Gold", g.cyl((0, 99, 2), 24, 4))
    g.put("GoldD", g.ell((0, 99, -22), (8, 8, 5)))
    # torso: waist, chest plate with its middle line
    g.put("Stone", g.rbox((0, 122, 2), (20, 22, 14), taper=(1.55, 1.2), rnd=5))
    g.put("StoneD", g.rbox((0, 118, -12), (1.6, 18, 5)))
    for y, w in ((112, 13), (120, 15)):
        g.put("StoneD", (abs(Y - y) < 1.6) & (X < w) & (Z < -10) & g.solid, ["Stone"])
    g.put("StoneL", g.ell((13, 133, -13), (13, 9, 7)))
    g.put("Glow", g.ell((0, 134, -19), (6, 9, 4)))
    g.put("Gold", g.ell((0, 134, -18), (9, 12, 3)) & ~g.has("Glow"))
    # shoulders and arms: elbows out, forearms in to the chain
    g.put("Stone", g.cap((35, 138, 3), (46, 112, -6), 10, 9))
    g.put("Stone", g.cap((46, 111, -7), (15, 106, -44), 9, 7.5))
    g.put("Gold", g.cap((38, 109.5, -17), (25, 107.5, -32), 10.5, 9.5))
    g.put("GoldD", g.cap((33, 109, -23), (30, 108.5, -26), 11.5))
    g.put("StoneD", g.rbox((8, 106, -51), (8, 11, 9), rnd=3))  # the fists, one over the other
    for y in (99, 105, 111):
        g.put("Stone", g.rbox((7.5, y + 1, -58), (8, 2.2, 3.4)))
    for r, y, k in ((17, 143, "StoneL"), (15, 137, "Gold"), (14, 133, "Stone")):  # shoulder plates
        g.put(k, g.ell((37, y, 3), (r, 9, r)) & (Y > y - 4) & ~g.cap((0, 120, 0), (0, 150, 0), 20))
    # neck, head, helmet, crest
    g.put("StoneD", g.cap((0, 142, 1), (0, 154, 0), 9))
    g.put("StoneL", g.rbox((0, 164, -2), (11, 13, 11), rnd=5))
    g.put("Gold", g.rbox((0, 168, 0), (14, 13, 14), rnd=6) & ~(g.box((-9, 148, -20), (9, 170, -8))))
    g.put("StoneL", g.rbox((0, 162, -5), (8.5, 12, 9)) & ~g.has("Gold"))
    g.put("Dark", g.box((-9, 163, -17), (9, 170, -9)) & g.solid & ~g.has("Gold"))
    g.put("Glow", g.box((3, 164, -14), (9, 168, -9)))
    g.put("Gold", g.box((-1.6, 156, -18), (1.6, 176, -10)))
    g.put("StoneD", g.rbox((0, 152, -11), (6, 2, 4)))
    crest = g.poly([(-20, 172), (-17, 190), (-4, 200), (12, 198), (22, 184), (24, 160), (17, 158), (12, 176), (0, 182), (-12, 180)], -4.5, 4.5, axis=0)
    g.put("GoldD", crest)
    g.put("Gold", crest & (np.floor((Y + Z) / 6).astype(int) % 2 == 0))
    g.mirror()
    g.put("Gold", g.box((-4.5, 150, -20), (4.5, 153, -16)) & g.solid)
    return m


@model("Forge")
def ForgeAltar():
    """the hanging platform, 116 studs across, its top at y 0. Eight channels run from the anvil's foot (0, 0, -14) to the rim.
    Origin: the middle of the top. Chain rings at 58 studs toward (-0.846, 0, -0.533), (0.846, 0, -0.533) and (0, 0, 1)."""
    m = K.Model("ForgeAltar", {**STONE, "Slab": (112, 106, 134), "SlabD": (90, 84, 114), "SlabL": (140, 134, 160)}, stud=(4, 4))
    g = m.grid(2, (-68, -52, -68), (68, 10, 68))
    X, Y, Z = g.X, g.Y, g.Z

    def octa(r):
        return (np.maximum(abs(X), abs(Z)) <= r) & (abs(X) + abs(Z) <= r * 1.42)
    for y0, y1, r, k in ((-8, 0, 58, "Slab"), (-14, -8, 52, "SlabD"), (-22, -14, 42, "Slab"), (-32, -22, 30, "SlabD"), (-42, -32, 18, "Slab"), (-52, -42, 8, "Gold")):
        g.put(k, octa(r) & (Y > y0) & (Y < y1))
    g.put("Gold", octa(58) & ~octa(54) & (Y > -4) & (Y < 2))
    g.put("GoldD", octa(52.1) & ~octa(49) & (Y > -14) & (Y < -10))
    top = (Y > -2) & (Y < 0)
    rr = np.maximum(np.maximum(abs(X), abs(Z)), (abs(X) + abs(Z)) / 1.42)
    ang = np.arctan2(Z + 14, X)
    tile = (np.floor(rr / 11).astype(int) + np.floor((np.arctan2(Z, X) + math.pi) / (math.pi / 8)).astype(int)) % 2 == 0
    g.put("SlabL", octa(54) & top & tile & g.solid)
    g.put("SlabD", octa(54) & top & (np.abs(rr % 11) < 1.0) & g.solid)
    # the channels: straight grooves with fire in them
    for i in range(8):
        a = math.radians(22.5 + 45 * i)
        d = X * math.cos(a) + (Z + 14) * math.sin(a)
        w = abs(-X * math.sin(a) + (Z + 14) * math.cos(a))
        line = (d > 20) & octa(56) & top
        g.put("Dark", line & (w < 4.0) & g.solid)
        g.put("Glow%d" % (1 + i % 2), line & (w < 2.0) & g.solid)
        g.heat(line & (w < 2.0), 1.05 - 0.75 * (d - 20) / 38 + 0.3 * (K.noise(X / 9, 0.5, Z / 9, 31) - 0.5), 4)
    del ang
    # the three chain rings on stone brackets
    for dx, dz in ((-0.846, -0.533), (0.846, -0.533), (0.0, 1.0)):
        c = np.array((dx * 58, 0, dz * 58))
        yaw = math.degrees(math.atan2(-dx, -dz))
        g.put("StoneD", g.rbox(c + (0, -5, 0), (9, 7, 7), (0, yaw, 0)))
        g.put("Gold", g.rbox(c + (0, 1, 0), (10, 1.5, 8), (0, yaw, 0)))
        lx, ly, lz = g.loc(c + (0, 4, 0), (0, yaw, 0))
        q = np.hypot(lz, ly)
        g.put("Dark", (q < 7) & (q > 3.6) & (abs(lx) < 2.6) & (Y < 12))
    return m


@model("Forge")
def ForgeAnvil():
    """the great anvil: its face, 72 x 32 studs, at y 24, standing on y 0. Origin: the middle of its foot."""
    m = K.Model("ForgeAnvil", {"Iron": (84, 88, 112), "IronD": (58, 60, 84), "IronL": (120, 126, 152), "Gold": (246, 190, 58), "GoldD": (204, 140, 40)}, stud=(2, 2))
    g = m.grid(2, (-66, 0, -20), (44, 26, 20))
    X, Y, Z = g.X, g.Y, g.Z
    for y0, y1, hx, hz, k in ((0, 4, 34, 18, "IronD"), (4, 6, 30, 16, "Gold"), (6, 8, 24, 12, "Iron"), (8, 14, 17, 8, "IronD"), (14, 16, 23, 11, "Iron")):
        g.put(k, g.box((-hx, y0, -hz), (hx, y1, hz)))
    g.put("Iron", g.box((-34, 16, -16), (38, 24, 16)))
    g.put("IronL", g.box((-34, 22, -16), (38, 24, 16)))
    g.put("Gold", g.box((-34, 18, -16), (38, 20, 16)) & g.surface(True))
    horn = (X < -34) & (X > -64) & (Y > 14) & (Y < 24)
    k = np.clip((X + 64) / 30, 0, 1)
    g.put("Iron", horn & (abs(Z) < 13 * np.sqrt(k)) & (Y > 24 - 9 * np.clip(k * 1.3, 0.3, 1)))
    g.put("IronL", horn & g.solid & (Y > 22))
    # a pair of wings in relief on each long side, and the fire in the waist
    for i, (y, x1) in enumerate(((21, 26), (17, 20))):
        g.put("GoldD" if i else "Gold", (abs(X - 2) > 4) & (abs(X - 2) < x1) & (abs(Y - y) < 1.1) & (abs(Z) > 15.9) & (abs(Z) < 18))
    g.put("Gold", (abs(X - 2) < 3.1) & (Y > 16) & (Y < 24) & (abs(Z) > 15.9) & (abs(Z) < 18))
    g.put("Glow", (abs(X) < 13) & (abs(Y - 11) < 1.1) & (abs(Z) < 8) & (abs(Z) > 6))
    return m


@model("Forge")
def ForgeHand():
    """the colossal hand and forearm. Origin: the elbow; the forearm runs along -Z to the fist, whose grip is a line along Y
    through (0, 0, -128). Seams glow."""
    m = K.Model("ForgeHand", {**STONE, **BASALT}, stud=(3, 3))
    g = m.grid(3, (-33, -33, -156), (33, 33, 48))
    X, Y, Z = g.X, g.Y, g.Z
    ell = np.hypot(X * 0.94, Y)
    fore = np.interp(Z, [-126, -100, -60, -20, 48], [14, 14.5, 20, 25, 26])
    g.put("Stone", (ell < fore) & (Z > -122) & (Z < 45))
    g.put("StoneD", g.solid & (noise_seams(g, 15, 5)))
    # the bracer: three gold bands and a plate with a wing on its back
    a = np.arctan2(Y, X) + 7
    g.put("Gold", (ell < fore + 5) & (abs(Z + 84) < 4.6))
    g.put("Gold", (ell < fore + 5) & (abs(Z + 30) < 4.6))
    g.put("GoldD", (ell < fore + 2.6) & (Z > -80) & (Z < -34))
    g.put("StoneD", (ell < fore + 2.6) & (Z > -78) & (Z < -36) & (np.floor(a / 0.52).astype(int) % 2 == 0))
    g.put("Glow", (ell < fore + 2.6) & (ell > fore - 1) & (np.floor(a / 0.52) % 4 == 0) & (abs(Z + 57) < 14))
    # palm, fingers round the grip, thumb
    g.put("Stone", g.rbox((2, 0, -119), (18, 23, 15), rnd=6))
    for i, y in enumerate((-16.5, -5.5, 5.5, 16.5)):
        L = (0, 2, 2, 0)[i]
        g.put("StoneL" if i % 2 else "Stone", g.rbox((4, y, -139), (15, 4.8, 9), rnd=3))
        g.put("StoneD", g.rbox((-13, y, -134 - L), (7, 4.8, 13), rnd=3))
        g.put("StoneD", g.rbox((-13, y, -118), (8, 4.8, 6), rnd=2))
        g.put("Dark", (abs(Y - y - 5.5) < 1.6) & (Z < -126) & g.surface() & (i < 3))
    g.put("StoneL", g.cap((14, 20, -118), (4, 27, -140), 7.5, 6.5))
    g.put("Gold", g.cyl((4, -5.5, -139), 9, 3.4, axis=0))
    # broken upper end: the arm goes on into the smoke
    g.cut((Z > 24) & (K.noise(X / 12, Y / 12, Z / 12, 4) > 0.9 - (Z - 24) / 40))
    # cracks of fire
    c = K.noise(X / 17, Y / 17, Z / 24, 11)
    g.put("Glow", (abs(c - 0.5) < 0.028) & g.surface(), ["Stone", "StoneD"])
    g.patches("StoneL", "Stone", 6, 0.66, 2)
    return m


def noise_seams(g, scale, seed):
    s = g.s * scale / 3
    return K.noise(g.X / s, g.Y / s, g.Z / s, seed) > 0.62


@model("Forge")
def ForgeHammer():
    """the hammer. Origin: the grip; the handle runs along Y from -24 to 84, the head lies along Z round (0, 84, 0): its
    striking face is at z -31."""
    m = K.Model("ForgeHammer", {"Iron": (96, 100, 126), "IronD": (64, 66, 92), "IronL": (134, 140, 166), "Wood": (128, 76, 52), "WoodD": (98, 56, 42),
                                "Gold": (246, 190, 58), "GoldD": (204, 140, 40)})
    g = m.grid(3, (-33, -30, -33), (33, 111, 33))
    X, Y, Z = g.X, g.Y, g.Z
    shaft = (abs(X) < 6) & (abs(Z) < 6) & (Y > -24) & (Y < 90)
    g.put("Wood", shaft)
    g.put("WoodD", shaft & (np.floor((Y + X + Z) / 9).astype(int) % 2 == 0))
    g.put("Gold", (abs(X) < 9) & (abs(Z) < 9) & (Y > -30) & (Y < -21))
    g.put("Gold", (abs(X) < 7.6) & (abs(Z) < 7.6) & (abs(Y - 57) < 5))
    head = g.rbox((0, 84, 0), (18, 18, 31))
    g.put("Iron", head)
    g.put("IronD", g.rbox((0, 84, 0), (15, 21, 15)) & ~head)
    g.put("IronD", g.rbox((0, 84, 0), (21, 15, 15)) & ~head)
    bev = (abs(X) + abs(Y - 84) > 31)
    g.cut(head & bev)
    g.put("Gold", head & ~bev & (abs(abs(Z) - 22.5) < 3.1))
    g.put("IronL", head & ~bev & (abs(Z) > 27))
    # a wing on each side of the head
    for i, (dy, dz) in enumerate(((9, 17), (3, 20), (-4, 18), (-10, 13))):
        g.put("Gold" if i % 2 == 0 else "GoldD", (abs(X) > 18) & (abs(X) < 24) & (abs(Y - 84 - dy) < 3.2) & (Z > -dz) & (Z < dz * 0.7))
    g.put("Glow", (abs(X) < 12) & (abs(Y - 84) > 17) & (abs(Y - 84) < 22) & (abs(Z) < 12) & ((abs(abs(X) - abs(Z)) < 3) | (np.hypot(X, Z) < 4)))
    g.put("Gold", (abs(X) < 6) & (Y > 102) & (Y < 109) & (abs(Z) < 6))
    return m


@model("Forge")
def ForgeChain():
    """four links hanging down from the origin to y -72."""
    m = K.Model("ForgeChain", {"Iron": (104, 106, 134), "IronD": (72, 74, 102), "Gold": (246, 190, 58)})
    g = m.grid(2, (-10, -78, -10), (10, 2, 10))
    for i in range(4):
        cy = -11 - 18 * i
        u = g.X if i % 2 == 0 else g.Z
        w = g.Z if i % 2 == 0 else g.X
        dy = np.maximum(abs(g.Y - cy) - 5, 0)
        q = np.hypot(u, dy)
        g.put("Gold" if i == 3 else "Iron" if i % 2 == 0 else "IronD", (q < 8) & (q > 4) & (abs(w) < 2.2))
    return m


@model("Forge")
def ForgeMountain():
    """the floating mountain the forge stands on: a ring of peaks, 640 studs across, round a crater open from 150 studs out,
    the lake of fire at y -86, its foot at y -330. Ledges at y -12 carry the colossi at (-190, -120), (190, -120), (0, 226).
    Origin: the middle of the crater, y 0 = the altar's top."""
    m = K.Model("ForgeMountain", {**BASALT, "Gold": (246, 190, 58)}, stud=(7, 7))
    g = m.grid(14, (-336, -336, -336), (336, 112, 336))
    X, Y, Z = g.X, g.Y, g.Z
    r, a = np.hypot(X, Z), np.arctan2(Z, X)
    n1 = K.noise(np.cos(a) * 2.6 + 9, np.sin(a) * 2.6 + 9, Y / 90 + 5, 3)
    n2 = K.noise(X / 46, Y / 46, Z / 46, 8)
    # outside: widest at y -30, stepping in toward the foot and a little toward the rim
    out = np.interp(Y, [-336, -300, -220, -140, -70, -20, 40, 108], [10, 40, 130, 215, 268, 292, 268, 214]) * (0.86 + 0.26 * n1) + (n2 - 0.5) * 34
    rim = -8 + 104 * K.noise(np.cos(a) * 2.2 + 3, np.sin(a) * 2.2 + 3, 0.5, 21) ** 1.6 + 26 * (n2 - 0.5)
    inner = np.interp(Y, [-120, -86, -20, 40, 108], [120, 146, 158, 176, 196]) + (n2 - 0.5) * 22
    ring = (r < out) & (Y < rim)
    bowl = (r < inner) & (Y > -96)
    g.put("Rock", ring & ~bowl)
    ledges = np.zeros(g.n, bool)
    for cx, cz in ((-190, -120), (190, -120), (0, 226)):
        d = np.maximum(abs(X - cx), abs(Z - cz))
        g.put("RockL", (d < 58) & (Y < -12) & (Y > -70))
        g.cut((d < 66) & (Y > -12))
        ledges |= (d < 58) & (Y < -12) & (Y > -36)
    # strata, light tops, red where the heat is
    g.put("RockD", (np.floor((Y + 10 * n2) / 26).astype(int) % 3 == 0) & g.solid, ["Rock"])
    g.put("RockL", (np.floor((Y + 10 * n2) / 26).astype(int) % 3 == 1) & (n2 > 0.55), ["Rock"])
    g.put("Red", (r < inner + 26) & (Y < -40) & (Y > -110) & g.surface(True), ["Rock", "RockD", "RockL"])
    g.put("Ash", g.top() & (Y > -20) & ~ledges, ["Rock", "RockD", "RockL"])
    # the channels: down the inner wall into the lake and over the outer wall into the clouds, in three groups
    for i, deg in enumerate((-62, -118, -90, 28, 152, 62, 118, -20, 200)):
        t = math.radians(deg)
        w = abs(((a - t + math.pi) % (2 * math.pi)) - math.pi) * r + 9 * (n2 - 0.5)
        g.put("Glow%d" % (1 + i % 3), (w < 11) & (r < inner + 16) & (Y < 200) & g.surface(True) & (Y > -100))
        g.put("Glow%d" % (1 + i % 3), (w < 11) & (r < inner + 70) & (r > inner - 10) & g.top() & (Y > -70) & ~ledges)
    for i, deg in enumerate((38, 142, 90, -45, 225, 0, 180)):
        t = math.radians(deg)
        w = abs(((a - t + math.pi) % (2 * math.pi)) - math.pi) * r
        g.put("Glow%d" % (1 + i % 3), (w < 14) & (r > inner + 40) & g.surface(True) & (Y < 40) & (Y > -190 - 40 * (i % 3)))
    # inside they are hottest at the lake, outside at the rim, and patchy all the way: a crust that breaks up
    flow = 0.55 * (K.noise(X / 30, Y / 44, Z / 30, 33) - 0.5)
    g.heat(r < inner + 24, 0.95 - 0.55 * np.clip((Y + 90) / 150, 0, 1) + flow, 4)
    g.heat(r >= inner + 24, 0.8 - 0.6 * np.clip((40 - Y) / 230, 0, 1) + flow, 4)
    return m


@model("Forge")
def ForgeLake():
    """the lake of fire: 300 studs across, its face at y 0, with plates of dark crust. Origin: its middle."""
    m = K.Model("ForgeLake", BASALT, ao=False)
    g = m.grid(12, (-168, -12, -168), (168, 12, 168))
    r = np.hypot(g.X, g.Z)
    g.put("Glow", (r < 164) & (g.Y < 0))
    n = K.noise(g.X / 30, 0.5, g.Z / 30, 6)
    g.put("RockD", (r < 160) & (n > 0.7) & (abs(g.Y - 6) < 6))
    g.put("Red", (r < 160) & (n > 0.62) & (n <= 0.7) & (abs(g.Y - 6) < 6))
    veins = np.clip(1 - 5.5 * abs(K.noise(g.X / 44, 0.5, g.Z / 44, 35) - 0.5), 0, 1)  # bright cracks between darker skins
    g.heat(g.Y < 0, 0.12 + 0.88 * veins * np.clip((0.7 - n) / 0.3, 0.2, 1), 5)
    return m


@model("Forge")
def ForgePeak():
    """the furnace mountain behind the forge, 620 studs wide, 560 tall, with a gate of fire 190 studs tall in its front
    (-Z). Origin: the middle of the gate's sill."""
    m = K.Model("ForgePeak", {**BASALT, **STONE}, stud=(7, 7))
    g = m.grid(14, (-322, -238, -14), (322, 378, 322))
    X, Y, Z = g.X, g.Y, g.Z
    r, a = np.hypot(X, Z - 130), np.arctan2(Z - 130, X)
    n1 = K.noise(np.cos(a) * 2.4 + 4, np.sin(a) * 2.4 + 4, Y / 110 + 2, 5)
    n2 = K.noise(X / 52, Y / 52, Z / 52, 18)
    R = np.interp(Y, [-238, -160, -60, 40, 160, 270, 340, 378], [70, 190, 280, 240, 158, 96, 66, 54]) * (0.84 + 0.3 * n1) + (n2 - 0.5) * 40
    g.put("Rock", (r < R) & ~((r < 40) & (Y > 320)))
    g.put("RockD", (np.floor((Y + 14 * n2) / 36).astype(int) % 3 == 0), ["Rock"])
    g.put("RockL", (np.floor((Y + 14 * n2) / 36).astype(int) % 3 == 1) & (n2 > 0.5), ["Rock"])
    g.put("Ash", g.top() & (Y > 20), ["Rock", "RockD", "RockL"])
    g.put("Glow", (r < 44) & (Y > 300) & (Y < 324))
    for i, deg in enumerate((-90, -58, -128, -20, 205)):  # fire down the flanks from the crater
        t = math.radians(deg)
        w = abs(((a - t + math.pi) % (2 * math.pi)) - math.pi) * r + 16 * (n2 - 0.5)
        g.put("Glow%d" % (1 + i % 3), (w < 12) & g.surface(True) & (Y > (206 if i == 0 else 40)))
    g.heat(Y > 40, 0.15 + 0.8 * np.clip((Y - 40) / 260, 0, 1) + 0.5 * (n2 - 0.5), 4)  # brightest at the crater
    # the gate: a stone front with stepped jambs, a round arch, a winged keystone
    front = Z < 28
    g.put("StoneD", (abs(X) < 126) & (Y > -14) & (Y < 236) & (Z > -14) & (Z < 98) & (np.hypot(X, np.maximum(Y - 126, 0)) < 128))
    g.put("Stone", (abs(X) < 112) & (Y > -14) & front & (np.hypot(X, np.maximum(Y - 126, 0)) < 112))
    g.put("Gold", (abs(X) < 98) & (Y > -14) & front & (np.hypot(X, np.maximum(Y - 126, 0)) < 98))
    hole = (abs(X) < 84) & (Y > 0) & (Z < 84) & (np.hypot(X, np.maximum(Y - 118, 0)) < 84)
    g.cut(hole)
    g.put("Glow", hole & (Z > 56))
    # the fire stands in the gate: white-hot at the sill, tongues that break up toward the arch
    tongue = K.noise(X / 26, Y / 70, 0.5, 37)
    g.heat(hole & (Z > 56), 1.15 - (Y / 150) * (0.55 + 0.9 * tongue), 6)
    for s in (1, -1):  # the teeth of the gate
        for k in (28, 56):
            g.put("Dark", (abs(X - s * k) < 7) & hole & (Z > 14) & (Z < 28))
    g.put("Dark", hole & (Z > 14) & (Z < 28) & (abs(Y - 78) < 7))
    for s in (1, -1):
        for i in range(4):
            g.put("Gold" if i % 2 == 0 else "Stone", (X * s > 14) & (X * s < 126 - 22 * i) & (abs(Y - (268 - 14 * i)) < 7.1) & (Z > -14) & (Z < 14))
    g.put("Gold", (abs(X) < 22) & (Y > 206) & (Y < 280) & (Z > -14) & (Z < 28))
    g.put("Glow", (abs(X) < 8) & (Y > 226) & (Y < 262) & (Z < 0))
    g.put("StoneD", (abs(X) < 140) & (Y < 0) & (Y > -42) & (Z < 60) & (Z > -14 + (Y + 42) * 0))
    return m


# ---------------------------------------------------------------------------------------------------------------- Fusion

MARBLE = {"Marble": (212, 210, 224), "MarbleD": (176, 174, 198), "MarbleL": (234, 232, 240), "Gold": (246, 190, 58), "GoldD": (204, 140, 40), "Dark": (92, 84, 130)}


def eye_ring(name, s, r0, r1, y0, y1, seed):
    """one turning ring of the storm's wall: cloud combed into spiral arms, higher toward its outside. Origin: the eye, y 0 =
    the dais."""
    m = K.Model(name, {"TintCloud": K.neutral()}, cap=9000)
    R = r1 * 1.12
    g = m.grid(s, (-R - s, y0 - s, -R - s), (R + s, y1 + s * 3, R + s))
    X, Y, Z = g.X, g.Y, g.Z
    r = np.hypot(X, Z) + 1e-3
    a = np.arctan2(Z, X) + 2.1 * np.log(r / r0)
    k = np.clip((r - r0) / (r1 - r0), 0, 1)
    n = K.noise(np.cos(a) * 3.2 + 7, np.sin(a) * 3.2 + 7, k * 2.4 + seed, seed)
    n2 = K.noise(X / (s * 3.1), Y / (s * 3.1), Z / (s * 3.1), seed + 5)
    top = y0 + (y1 - y0) * (0.34 + 0.66 * k ** 1.2) * (0.42 + 0.95 * n) + (n2 - 0.5) * s * 2.4
    wob = (n - 0.5) * (r1 - r0) * 0.34
    g.put("TintCloud", (r > r0 + abs(wob) * 0.4) & (r < np.minimum(r1 + wob * 0.5 - s, R)) & (Y < top) & (Y > y0 + (n2 - 0.4) * s * 3))
    return m


@model("Fusion")
def FusionEyeA():
    return eye_ring("FusionEyeA", 15, 120, 245, -130, -8, 3)


@model("Fusion")
def FusionEyeB():
    return eye_ring("FusionEyeB", 25, 235, 470, -130, 110, 11)


@model("Fusion")
def FusionEyeC():
    return eye_ring("FusionEyeC", 40, 460, 860, -140, 300, 23)


def dais(name, pal):
    """a small floating altar of marble, 52 studs across, top at y 0; three stone feathers rise from its rim at 90, 210 and
    330 degrees (first one at +Z) with a gem each: Glow1, Glow2, Glow3. GlowR = the ring inlaid in its floor. Origin: the
    middle of the top."""
    m = K.Model(name, pal, stud=(1.5, 1.5))
    g = m.grid(1.5, (-39, -36, -39), (39, 36, 39))
    X, Y, Z = g.X, g.Y, g.Z
    r = np.hypot(X, Z)
    for y0, y1, R, k in ((-3, 0, 26, "Marble"), (-6, -3, 24, "Gold"), (-12, -6, 21, "MarbleD"), (-19.5, -12, 15, "Marble"), (-27, -19.5, 9, "MarbleD"), (-34.5, -27, 4, "Gold")):
        g.put(k, (r < R) & (Y > y0) & (Y < y1))
    top = (Y > -1.5) & (Y < 0)
    a = np.arctan2(Z, X)
    g.put("MarbleD", (r < 24) & top & ((np.floor(r / 5).astype(int) + np.floor((a + math.pi) / (math.pi / 6)).astype(int)) % 2 == 0))
    g.put("Gold", (r < 26) & (r > 23.6) & top)
    g.put("GlowR", (r < 14.4) & (r > 12) & top)
    for i, deg in enumerate((90, 210, 330)):
        t = math.radians(deg)
        c, n = np.array((math.cos(t), 0, math.sin(t))), np.array((-math.sin(t), 0, math.cos(t)))
        base = c * 27
        g.put("MarbleD", g.rbox(base + (0, -1.5, 0), (4.5, 4.5, 5.5), (0, math.degrees(math.atan2(-c[0], -c[2])), 0)))
        for k, (lean, L, off) in enumerate(((0.16, 33, 0), (0.30, 26, 4.2), (0.30, 26, -4.2))):
            tip = base + c * L * lean + np.array((0, L, 0)) * math.cos(lean) + n * off * 1.9
            g.put("MarbleL" if k == 0 else "Marble", g.feather(base + n * off * 0.6 + np.array((0, 1, 0)), tip, 7.5, 3, tuple(c)))
        g.put("Gold", g.ell(base + np.array((0, 6, 0)), (4.2, 5.2, 4.2)))
        at = base + np.array((0, 7, 0)) - c * 2.2
        gx, gy, gz = g.loc(at)
        gem = g.ell(at, (3.1, 4.2, 3.1))
        g.put("Glow%d" % (i + 1), gem)
        g.heat(gem, 0.95 - 0.7 * ((gx / 3.1) ** 2 + (gy / 4.2) ** 2 + (gz / 3.1) ** 2) + 0.3 * gy / 4.2, 5)  # a stone lit from inside, not a disc
    return m


@model("Fusion")
def FusionDais():
    return dais("FusionDais", MARBLE)


@model("Fusion")
def FusionDaisDusk():
    """the same altar in shade, without its gems and its ring: it takes the other's place when the light draws in to the comets.
    A mesh with a picture on it cannot be shaded by the game, and in the morning light the pale one burnt out to white."""
    shade = {k: tuple(v * t for v, t in zip(c, (0.78, 0.74, 0.7) if k.startswith("Gold") else (0.54, 0.53, 0.67))) for k, c in MARBLE.items()}
    m = dais("FusionDaisDusk", shade)
    m.leave = ("GlowR", "Glow1", "Glow2", "Glow3")
    return m


# ---------------------------------------------------------------------------------------------------------------- Hall

BAY = 84


@model("Hall")
def HallBay():
    """one bay of the colonnade, 84 studs long (z -42 to 42), floor top at y 0, 186-stud columns at x +-126, wide enough for
    the giants to stand inside it. TintRun is the runner down the middle. Origin: the middle of the floor."""
    m = K.Model("HallBay", MARBLE, stud=(3, 3))
    g = m.grid(3, (-147, -30, -42), (147, 282, 42))
    X, Y, Z = g.X, g.Y, g.Z
    g.put("MarbleD", (abs(X) < 144) & (Y < 0) & (Y > -9))
    g.put("Gold", (abs(X) < 147) & (Y < -9) & (Y > -12))
    g.put("Marble", (abs(X) < 138) & (Y < -12) & (Y > -21))
    g.put("MarbleD", (abs(X) < 120) & (Y < -21))
    top = (Y > -3) & (Y < 0)
    g.put("MarbleL", top & g.solid & ((np.floor((X + 144) / 24).astype(int) + np.floor((Z + 42) / 21).astype(int)) % 2 == 0))
    g.put("Gold", top & (abs(X) < 30) & (abs(X) > 24))
    run = top & (abs(X) < 24)
    g.put("TintRun", run)
    # woven as one long feather: a light shaft, slanting barbs, a dark hem. In one shade it was a flat strip under every flight
    barb = np.floor((Z + 42 + abs(X)) / 3).astype(int) % 4 == 0
    g.heat(run, np.where(abs(X) < 3, 1.0, np.where(abs(X) > 21, 0.35, np.where(barb, 0.5, 0.8))))
    for s in (1, -1):
        x = X - s * 126
        r, a = np.hypot(x, Z), np.arctan2(Z, x)
        g.put("Marble", (abs(x) < 18) & (abs(Z) < 18) & (Y > 0) & (Y < 6))
        g.put("Gold", (r < 17.5) & (Y > 6) & (Y < 12))
        flute = np.cos(a * 8) > 0.35
        g.put("Marble", (r < 13.6) & (Y > 12) & (Y < 168))
        g.cut((r > 11.4) & (r < 13.8) & ~flute & (Y > 15) & (Y < 165))
        g.put("MarbleD", (r <= 11.5) & (Y > 15) & (Y < 165))
        g.put("Gold", (r < 16) & (Y > 165) & (Y < 171))
        g.put("MarbleL", (abs(x) < 17) & (abs(Z) < 17) & (Y > 171) & (Y < 177))
        for q in (1, -1):  # little wings for a capital
            g.put("Gold", (abs(Y - 177 - 0.32 * abs(Z)) < 4) & (Z * q > 6) & (Z * q < 30) & (abs(x) < 8))
        g.put("Marble", (abs(x) < 15) & (Y > 186) & (Y < 198))
        g.put("Gold", (abs(x) < 18) & (Y > 198) & (Y < 204))
        g.put("MarbleD", (abs(x) < 15) & (Y > 189) & (Y < 195) & (np.floor((Z + 42) / 12).astype(int) % 2 == 0))
    # the rib over the hall: a gilded arch from beam to beam
    e = np.hypot(X / 126, np.maximum(Y - 201, 0) / 66)
    rib = (Y > 200) & (abs(Z) < 9)
    g.put("Marble", rib & (e < 1.06) & (e > 0.92))
    g.put("Gold", (Y > 200) & (abs(Z) < 5) & (e < 0.94) & (e > 0.88))
    g.put("Gold", (abs(X) < 11) & (Y > 252) & (Y < 276) & (abs(Z) < 12))
    return m


@model("Hall")
def HallPlinth():
    """a statue's plinth, 36 studs tall, 62 wide (x), 108 long (z), its front at -Z. GlowTrim lights with the statue.
    Origin: the middle of its top."""
    m = K.Model("HallPlinth", MARBLE, stud=(3, 3))
    g = m.grid(3, (-36, -57, -60), (36, 0, 60))
    X, Y, Z = g.X, g.Y, g.Z
    for y0, y1, hx, hz, k in ((-57, -36, 24, 45, "MarbleD"), (-36, -30, 33, 57, "MarbleD"), (-30, -9, 27, 51, "Marble"), (-9, -6, 30, 54, "Gold"), (-6, 0, 33, 57, "MarbleL")):
        g.put(k, (abs(X) < hx) & (abs(Z) < hz) & (Y > y0) & (Y < y1))
    # its sides are panelled between pilasters and its top is laid in tiles with a gold frame: both fill the picture as he flies by
    along = np.floor((Z + 51) / 3).astype(int) % 6
    panel = (along > 0) & (along < 5) & (abs(Z) < 48) & (Y > -27) & (Y < -12)
    g.cut((abs(X) > 24) & (abs(X) < 27) & panel)
    g.put("Dark", (abs(X) > 21) & (abs(X) < 24) & panel)
    across = np.floor((X + 27) / 3).astype(int) % 6  # and its back, which passes the lens as well
    panel = (across > 0) & (across < 5) & (abs(X) < 27) & (Y > -27) & (Y < -12)
    g.cut((Z > 48) & (Z < 51) & panel)
    g.put("Dark", (Z > 45) & (Z < 48) & panel)
    top = (Y > -3) & (Y < 0)
    g.put("MarbleD", top & (abs(X) < 24) & (abs(Z) < 48) & ((np.floor((X + 24) / 12).astype(int) + np.floor((Z + 48) / 12).astype(int)) % 2 == 0))
    g.put("Gold", top & (abs(X) < 27) & (abs(Z) < 51) & ~((abs(X) < 24) & (abs(Z) < 48)))
    g.put("GlowTrim", (Y > -12) & (Y < -9) & (abs(X) < 30) & (abs(Z) < 54) & ~((abs(X) < 27) & (abs(Z) < 51)))
    # wings in relief on the front
    for i, (y, w) in enumerate(((-15, 23), (-19.5, 18), (-24, 13))):
        g.put("Gold" if i % 2 == 0 else "GoldD", (Z < -51) & (Z > -54) & (abs(X) > 4) & (abs(X) < w) & (abs(Y - y) < 1.6))
    g.put("Gold", (Z < -51) & (Z > -54) & (abs(X) < 4) & (Y < -12) & (Y > -27))
    return m


@model("Hall")
def HallGate():
    """the gate of the hall, 300 studs tall: two pylons with folded gold wings that meet over the opening (108 wide, 196
    tall). Origin: the middle of the sill."""
    m = K.Model("HallGate", {**MARBLE, "MarbleD": (188, 186, 210)}, stud=(6, 6))
    g = m.grid(6, (-156, -36, -36), (156, 306, 36))
    X, Y, Z = g.X, g.Y, g.Z
    A_ = abs(X)
    g.put("MarbleD", (A_ < 150) & (Y < 0) & (abs(Z) < 36))
    g.put("Marble", (A_ > 60) & (A_ < 126) & (Y < 228) & (Y > 0) & (abs(Z) < 24))
    g.put("MarbleD", (A_ > 54) & (A_ < 132) & (Y < 24) & (Y > 0) & (abs(Z) < 30))
    g.put("Gold", (A_ > 54) & (A_ < 132) & (Y < 30) & (Y > 24) & (abs(Z) < 30))
    g.put("MarbleD", (A_ > 72) & (A_ < 114) & (Y > 42) & (Y < 200) & (abs(Z) > 18) & (abs(Z) < 24))
    e = np.hypot(X / 60, np.maximum(Y - 138, 0) / 60)
    g.put("Marble", (A_ < 72) & (Y > 138) & (Y < 228) & (e > 1) & (abs(Z) < 24))
    g.put("Gold", (Y > 0) & (e > 1) & (e < 1.14) & (abs(Z) < 30) & (Y < 228) & (A_ < 72))
    g.put("MarbleL", (A_ < 138) & (Y > 228) & (Y < 240) & (abs(Z) < 30))
    g.put("Gold", (A_ < 144) & (Y > 240) & (Y < 246) & (abs(Z) < 36))
    # the crest: a sun with wings that sweep out along the top
    for i in range(5):
        y0 = 294 - 11 * i
        g.put("Gold" if i % 2 == 0 else "GoldD", (A_ > 12) & (A_ < 138 - 21 * i) & (abs(Y - y0 + 0.0009 * (A_ - 70) ** 2 * 6) < 6) & (abs(Z) < 12) & (Y > 246))
    g.put("Gold", (np.hypot(X, Y - 270) < 27) & (abs(Z) < 18))
    g.put("Glow", (np.hypot(X, Y - 270) < 17) & (abs(Z) < 24))
    # a folded wing down the front of each pylon
    for i in range(5):
        x0 = 66 + 12 * i
        g.put("Gold" if i % 2 == 0 else "GoldD", (A_ > x0) & (A_ < x0 + 12) & (Y > 60 + 17 * abs(i - 1)) & (Y < 176 - 9 * i) & (abs(Z) > 23) & (abs(Z) < 30))
    return m


@model("Hall")
def HallColumn():
    """a column of the round temple, 162 studs, fluted as those of the hall. Origin: the middle of its foot."""
    m = K.Model("HallColumn", MARBLE, stud=(3, 3))
    g = m.grid(3, (-18, 0, -18), (18, 162, 18))
    X, Y, Z = g.X, g.Y, g.Z
    r, flute = np.hypot(X, Z), np.cos(np.arctan2(Z, X) * 8) > 0.35
    g.put("Marble", (abs(X) < 16) & (abs(Z) < 16) & (Y < 6))
    g.put("Gold", (r < 16) & (Y > 6) & (Y < 12))
    g.put("Marble", (r < 13.6) & (Y > 12) & (Y < 150))
    g.cut((r > 11.4) & (r < 13.8) & ~flute & (Y > 15) & (Y < 147))
    g.put("MarbleD", (r <= 11.5) & (Y > 15) & (Y < 147))
    g.put("Gold", (r < 16) & (Y > 147) & (Y < 153))
    g.put("MarbleL", (abs(X) < 17) & (abs(Z) < 17) & (Y > 153))
    return m


@model("Hall")
def HallRotunda():
    """the round temple at the end of the hall: three steps to a dais (top at y 18), an open ring at y 162 that ten HallColumn
    carry (118 studs out, the first at 18 degrees). GlowRing is inlaid in the dais. Origin: the middle, y 0 = the hall's floor."""
    m = K.Model("HallRotunda", MARBLE, stud=(3, 3))
    g = m.grid(6, (-150, -60, -150), (150, 216, 150))
    X, Y, Z = g.X, g.Y, g.Z
    r, a = np.hypot(X, Z), np.arctan2(Z, X)
    for y0, y1, R, k in ((-60, -44, 60, "Gold"), (-44, -28, 96, "MarbleD"), (-28, -12, 128, "Marble"), (-12, 0, 146, "MarbleD"), (0, 6, 92, "Marble"), (6, 12, 80, "MarbleD"), (12, 18, 68, "Marble")):
        g.put(k, (r < R) & (Y > y0) & (Y < y1))
    for y, R in ((-3, 146), (3, 92), (9, 80), (15, 68)):  # inlaid blocks of gold: a whole rim was one flat yellow slab before the lens
        n = round(2 * math.pi * R / 36) * 3
        k = np.floor((a + math.pi) / (2 * math.pi) * n).astype(int) % 3
        rim = (r < R) & (r > R - 7) & (abs(Y - y) < 3)
        g.put("MarbleL", rim)
        g.put("Gold", rim & (k == 0))
    g.put("GlowRing", (r < 57) & (r > 49) & (Y > 12) & (Y < 18))
    g.put("MarbleL", (r < 139) & (r > 92) & (Y > -6) & (Y < 0) & (np.floor((a + math.pi) / (math.pi / 10)).astype(int) % 2 == 0))
    # a dark ring with gold studs laid into the floor he lands on
    g.put("Dark", (abs(r - 122) < 5) & (Y > -6) & (Y < 0))
    g.put("Gold", (abs(r - 122) < 5) & (Y > -6) & (Y < 0) & (np.floor((a + math.pi) / (math.pi / 20)).astype(int) % 4 == 0))
    for i in range(10):
        t = math.radians(18 + 36 * i)
        for k in range(3):  # a gilded pair of wings over each column
            u = abs(-X * math.sin(t) + Z * math.cos(t))
            g.put("Gold" if k % 2 == 0 else "GoldD", (abs(r - 119) < 6) & (X * math.cos(t) + Z * math.sin(t) > 90) & (u < 30 - 9 * k) & (abs(Y - 201 + 6 * k + 0.012 * u * u) < 3.1))
    g.put("Marble", (r < 132) & (r > 106) & (Y > 162) & (Y < 174))
    g.put("Gold", (r < 134) & (r > 104) & (Y > 174) & (Y < 180))
    return m


# ---------------------------------------------------------------------------------------------------------------- Gift

GIFT = {"Gold": (250, 200, 70), "GoldD": (212, 150, 44), "TintWrap": K.neutral(), "TintRib": K.neutral(), "TintWrapIn": K.neutral(0.5), "TintWrapMid": K.neutral(0.72)}


def lining(g, face, u, v):
    """the inside of the box, which fills whole pictures once it lies open: quilted in two darker shades with gold buttons"""
    g.put("TintWrapIn", face)
    g.put("TintWrapMid", face & ((np.floor((u + v) / 12) + np.floor((u - v) / 12)).astype(int) % 2 == 0))
    g.put("Gold", face & (np.mod(u + v, 12) < 2.1) & (np.mod(u - v, 12) < 2.1))


@model("Gift")
def GiftWall():
    """one side of the great gift: 44 wide, 36 tall, 2 thick, its outside at -Z. TintWrap = paper, TintRib = ribbon.
    Origin: the middle of its bottom edge (the hinge)."""
    m = K.Model("GiftWall", GIFT, stud=(2, 2), studs=("", "TintWrap"))
    g = m.grid(2, (-22, 0, -4), (22, 36, 2))
    X, Y, Z = g.X, g.Y, g.Z
    g.put("TintWrap", Z > -2)
    lining(g, (Z > 0) & (abs(X) < 20) & (Y > 2) & (Y < 34), X, Y - 6)
    g.put("Gold", (abs(X) < 8) & (abs(X) > 6) & (Z > -4) & (Z < -0))
    # its upper edge lies right before the lens once the wall is down: a crenellated gold rim (closed, the lid covers it)
    teeth = np.floor((X + 22) / 4).astype(int) % 2 == 0
    g.put("Gold", (Y > 34) & (Z > -2) & (abs(X) > 6))
    g.put("GoldD", (Y > 34) & (Z > 0) & teeth & (abs(X) > 6))
    g.cut((Y > 34) & (Z > -2) & (Z < 0) & teeth & (abs(X) > 8))
    # the ribbon hangs in folds with their own light and shade, so it never is one flat band
    f = m.grid(1, (-6, 0, -5), (6, 36, 0))
    fold = np.cos((f.X + 0.7 * np.sin(f.Y / 8)) * math.pi / 2.4) * 0.8 + 0.2 * np.sin(f.X * 0.6 - f.Y / 9)
    f.put("TintRib", f.Z > np.minimum(-2.9, -3.4 - 1.1 * fold))
    f.heat(f.solid, 0.55 + 0.45 * fold)
    g.put("Gold", (Y < 2) & (Z > -4) & (Z < 0) & (abs(X) > 8))
    for cx, cy in ((-15, 10), (15, 10), (-15, 26), (15, 26)):  # a small pair of wings on each field of the paper
        for i, (dy, w) in enumerate(((3, 6.4), (1, 5.2), (-1, 3.4))):
            g.put("Gold", (Z < -2) & (abs(X - cx) < w) & (abs(X - cx) > (1 if i else 2)) & (abs(Y - cy - dy) < 1.1))
        g.put("Gold", (Z < -2) & (abs(X - cx) < 1.2) & (Y > cy - 4) & (Y < cy + 2))
    return m


@model("Gift")
def GiftLid():
    """the lid: 50 square, 9 tall. Origin: the middle of its underside."""
    m = K.Model("GiftLid", GIFT, stud=(2, 2), studs=("", "TintWrap"))
    g = m.grid(2, (-26, -4, -26), (26, 8, 26))
    X, Y, Z = g.X, g.Y, g.Z
    q = np.maximum(abs(X), abs(Z))
    g.put("TintWrap", (q < 24) & (Y > 0) & (Y < 6))
    g.put("TintWrap", (q < 24) & (q > 22) & (Y < 6))
    g.put("Gold", (q < 26) & (q > 22) & (Y > 4) & (Y < 6))
    g.put("Gold", (q < 26) & (q > 24) & (Y > -4) & (Y < -2))
    lining(g, (Y > 0) & (Y < 2) & (q < 22), X, Z)
    rib = (np.minimum(abs(X), abs(Z)) < 6)
    g.put("TintRib", rib & (q < 26) & (Y > 4) & (Y < 8))
    g.put("TintRib", rib & (q < 26) & (q > 24) & (Y < 6))
    return m


@model("Gift")
def GiftBow():
    """the bow: 44 wide, 24 tall, four loops and two tails. Origin: the bottom of its knot."""
    m = K.Model("GiftBow", {"TintRib": K.neutral(), "TintKnot": K.neutral()})
    g = m.grid(1.5, (-27, 0, -21), (27, 27, 21))
    X, Y, Z = g.X, g.Y, g.Z

    def loop(yaw, tilt, L, h, w):
        x, y, z = g.loc((0, 5, 0), (0, yaw, tilt))
        u = x / L
        half = h * np.sqrt(np.clip(1 - (2 * u - 1) ** 2, 0, 1)) * (0.45 + 0.75 * u)
        return (u > 0) & (u < 1) & (abs(y) < half) & (abs(y) > half - 3.2) & (abs(z) < w * (0.55 + 0.6 * u))
    for yaw in (0, 180):
        g.put("TintRib", loop(yaw, 26, 26, 8.5, 6.5))
    for yaw in (90, 270):
        g.put("TintRib", loop(yaw, 38, 21, 7, 5.5))
    g.put("TintKnot", g.rbox((0, 5, 0), (5, 5, 5), rnd=2))
    return m


@model("Gift")
def GiftChute():
    """a ribbon parachute: a canopy 46 studs across in eight gores, four ribbons down to the origin (the knot)."""
    m = K.Model("GiftChute", {"TintWrap": K.neutral(), "TintRib": K.neutral(), "Gold": (250, 200, 70)})
    g = m.grid(2, (-26, 0, -26), (26, 60, 26))
    X, Y, Z = g.X, g.Y, g.Z
    r, a = np.hypot(X, Z), np.arctan2(Z, X)
    gore = np.floor((a + math.pi) / (math.pi / 4)).astype(int) % 2 == 0
    scal = 2.5 * np.abs(np.cos(a * 4))
    d = (r / 23.5) ** 2 + ((Y - 36) / 19) ** 2
    dome = (d < 1) & (d > 0.80) & (Y > 35 + scal)
    g.put("TintWrap", dome & gore)
    g.put("TintRib", dome & ~gore)
    g.put("Gold", (r < 4) & (Y > 52) & (Y < 58))
    for i in range(4):
        t = math.radians(45 + 90 * i)
        g.put("TintRib", g.cap((0, 0, 0), (22 * math.cos(t), 37, 22 * math.sin(t)), 1.1))
    return m


def tree(g, x, z, y, h, leaf, r, seed):
    """a tree in blocks half as big as the isle's own (some stand close to a lens): roots, bark in two browns, and a crown of
    steps in three shades, dark below and light on top, with tufts that stick out. leaf = the first letters of its three keys"""
    X, Y, Z = g.X, g.Y, g.Z
    rng = np.random.default_rng(seed)
    ax, az = abs(X - x), abs(Z - z)
    g.put("Wood", (np.maximum(ax, az) < 4) & (Y > y - 8) & (Y < y + h + r * 0.4))
    g.put("Wood", (np.minimum(ax, az) < 4) & (np.maximum(ax, az) < 8) & (Y > y - 8) & (Y < y + 4))
    g.put("WoodD", np.floor((X * 1.7 + Y * 0.6 + Z * 2.3) / 7).astype(int) % 3 == 0, ["Wood"])
    base = y + h - 4
    steps = ((0.62, 1), (1.0, 2), (0.9, 1), (0.7, 1), (0.42, 1))  # how wide each step of the crown is, and how many blocks tall
    lean = rng.uniform(-3, 3, (len(steps), 2))
    y0 = base
    for k, (w, tall) in enumerate(steps):
        y1 = y0 + 4 * tall * r / 20
        dx, dz = abs(X - x - lean[k][0]), abs(Z - z - lean[k][1])
        R = w * r
        slab = (np.maximum(dx, dz) < R) & (dx + dz < 1.45 * R) & (Y > y0) & (Y < y1)
        g.put(leaf + "D" if k == 0 else leaf, slab)
        g.put(leaf + "L", slab & (Y > y1 - 4) & (np.maximum(dx, dz) > R - 5) & (np.sin(X * 0.31 + seed) + np.sin(Z * 0.37 + k) > 0.2))
        for _ in range(5):  # tufts on the rim of the step
            a = rng.uniform(0, 6.28)
            tx, tz = x + lean[k][0] + R * 0.92 * math.cos(a), z + lean[k][1] + R * 0.92 * math.sin(a)
            g.put(leaf + "L" if k else leaf, (abs(X - tx) < 4) & (abs(Z - tz) < 4) & (Y > y1 - 6) & (Y < y1 + 2))
        y0 = y1


@model("Gift")
def GiftIsle():
    """a floating meadow, 300 studs across, flat (top at y 0) out to 74 studs, with trees and hills round its rim and rock
    below. Origin: the middle of the meadow."""
    m = K.Model("GiftIsle", {"Grass": (112, 206, 78), "GrassL": (150, 226, 96), "GrassD": (78, 172, 74), "Dirt": (160, 104, 66), "DirtD": (128, 80, 58),
                             "Rock": (150, 146, 166), "RockD": (116, 112, 140), "Wood": (150, 100, 68), "WoodD": (122, 80, 60), "Leaf": (84, 186, 84), "LeafL": (140, 220, 96), "LeafD": (54, 150, 88),
                             "Pink": (248, 158, 200), "PinkL": (255, 206, 228), "PinkD": (222, 118, 180), "Path": (238, 220, 178), "Water": (90, 200, 246)}, stud=(4, 2))
    g = m.grid(8, (-168, -168, -168), (168, 88, 168))
    X, Y, Z = g.X, g.Y, g.Z
    r, a = np.hypot(X, Z), np.arctan2(Z, X)
    n = K.noise(np.cos(a) * 2.4 + 5, np.sin(a) * 2.4 + 5, 0.5, 7)
    n2 = K.noise(X / 30, Y / 30, Z / 30, 12)
    edge = 122 + 42 * n
    hill = np.clip((r - 82) / 34, 0, 1) * (10 + 34 * K.noise(np.cos(a) * 3 + 1, np.sin(a) * 3 + 1, 0.5, 31))
    hill = np.floor(hill / 8) * 8
    under = np.interp(Y, [-168, -130, -80, -30, 0], [6, 34, 74, 112, 150])
    g.put("Rock", (r < np.minimum(edge, under * (0.82 + 0.34 * n2))) & (Y < 0))
    g.put("RockD", (np.floor((Y + 12 * n2) / 22).astype(int) % 2 == 0), ["Rock"])
    g.put("Dirt", (r < edge) & (Y > -24) & (Y < hill))
    g.put("DirtD", (Y < -12) & (n2 > 0.5), ["Dirt"])
    g.put("Grass", (r < edge + 3) & (Y > hill - 8) & (Y < hill))
    g.put("GrassL", (np.floor((X + 200) / 24).astype(int) + np.floor((Z + 200) / 24).astype(int)) % 2 == 0, ["Grass"])
    wood = m.grid(4, (-168, -16, -168), (168, 116, 168))
    for x, z, y, h, rr, pink in ((-104, -52, 24, 24, 22, 0), (-88, -92, 24, 20, 20, 1), (104, -48, 24, 26, 24, 0), (92, 74, 24, 22, 20, 1), (-100, 60, 24, 26, 24, 0),
                                 (-44, 112, 24, 22, 20, 1), (36, 116, 24, 26, 24, 0), (40, -116, 16, 20, 18, 1)):
        x0, z0 = int(x / 8) * 8 + 4, int(z / 8) * 8 + 4
        i = tuple(int(v) for v in ((x0 / 8 - g.i0[0]), 0, (z0 / 8 - g.i0[2])))
        col = np.nonzero(g.a[i[0], :, i[2]])[0]
        yb = (col.max() + 1 + g.i0[1]) * 8 if len(col) else 0
        tree(wood, x0, z0, yb, h, "Pink" if pink else "Leaf", rr, int(x0) % 97)
    return m


@model("Gift")
def GiftFlowers():
    """what grows on the meadow round the place where he waits: tufts of grass and flowers, none where he stands, where a
    camera goes, or where the front wall of the gift comes down. Origin: the middle of the meadow."""
    m = K.Model("GiftFlowers", {"Stem": (78, 172, 74), "StemL": (120, 206, 84), "Pink": (255, 140, 196), "White": (255, 250, 240), "Violet": (176, 134, 255),
                                "Sun": (255, 204, 72)}, ao=False, stud=(0.75, 0.75))
    g = m.grid(0.75, (-60, 0, -48), (57, 6, 81))
    X, Y, Z = g.X, g.Y, g.Z
    rng = np.random.default_rng(12)
    keep = [(-5, 44, 7), (-19, 52, 5), (-12.5, 48.5, 5.5), (2, 46, 8)]
    spots = []
    while len(spots) < 46:
        x, z = rng.uniform(-56, 52), rng.uniform(-44, 77)
        if math.hypot(x, z) > 72 or z < 20 and abs(x) < 40 or z < 41 and abs(x) < 25 or z > 50 and -17 < x < 13:
            continue
        if any(math.hypot(x - a, z - b) < c for a, b, c in keep) or any(math.hypot(x - a, z - b) < 6 for a, b in spots):
            continue
        spots.append((x, z))
    for i, (x, z) in enumerate(spots):
        for k in range(4):  # blades of grass
            a, h = rng.uniform(0, 6.28), 0.75 * rng.integers(1, 4)
            bx, bz = x + 1.5 * math.cos(a), z + 1.5 * math.sin(a)
            g.put("StemL" if k % 2 else "Stem", (abs(X - bx) < 0.4) & (abs(Z - bz) < 0.4) & (Y < h))
        for k in range(1 + i % 3):  # flowers: a stem, four petals, a heart
            a, h = rng.uniform(0, 6.28), 0.75 * rng.integers(2, 5)
            fx, fz = (math.floor((x + 1.1 * k * math.cos(a)) / 0.75) + 0.5) * 0.75, (math.floor((z + 1.1 * k * math.sin(a)) / 0.75) + 0.5) * 0.75
            g.put("Stem", (abs(X - fx) < 0.4) & (abs(Z - fz) < 0.4) & (Y < h))
            top = (Y > h) & (Y < h + 0.75)
            g.put(("Pink", "White", "Violet", "Sun")[(i + k) % 4], top & (abs(X - fx) + abs(Z - fz) < 1.1))
            g.put("Sun" if (i + k) % 4 != 3 else "White", (abs(X - fx) < 0.4) & (abs(Z - fz) < 0.4) & (Y > h) & (Y < h + 1.5))
    return m


@model("Gift")
def GiftTuft():
    """a bed of tall flowers, 13 x 5 x 6: the film stands a few of them close to its last lens, so the meadow has a front.
    Origin: the middle of its foot."""
    m = K.Model("GiftTuft", {"Stem": (66, 160, 70), "StemL": (112, 200, 84), "Pink": (255, 132, 190), "White": (255, 250, 240), "Violet": (168, 124, 255),
                             "Sun": (255, 200, 64), "Rose": (255, 104, 128)}, ao=False, stud=(0.5, 0.5))
    g = m.grid(0.5, (-7, 0, -3.5), (7, 5.5, 3.5))
    X, Y, Z = g.X, g.Y, g.Z
    rng = np.random.default_rng(5)
    cell = lambda v: (math.floor(v / 0.5) + 0.5) * 0.5
    for i in range(44):  # grass, taller in the middle of the bed
        x, z = cell(rng.uniform(-6.4, 6.4)), cell(rng.uniform(-2.8, 2.8))
        h = 0.5 * rng.integers(2, 5) * (1.25 - 0.09 * abs(x))
        g.put("StemL" if i % 3 else "Stem", (abs(X - x) < 0.3) & (abs(Z - z) < 0.3) & (Y < h))
        if i % 4 == 0:  # it bends over
            g.put("StemL", (abs(X - x - 0.5) < 0.3) & (abs(Z - z) < 0.3) & (Y < h + 0.5) & (Y > h - 0.5))
    spots = []
    while len(spots) < 15:
        x, z = rng.uniform(-5.8, 5.8), rng.uniform(-2.4, 2.4)
        if all(math.hypot(x - a, 1.3 * (z - b)) > 1.6 for a, b in spots):
            spots.append((x, z))
    for i, (x, z) in enumerate(spots):  # seen from the side and from low down: cups, daisies that face the lens, spikes of bells
        x, z, h = cell(x), cell(z), 0.5 * (3 + rng.integers(0, 4))
        dx, dy, dz = abs(X - x), Y - h, abs(Z - z)
        g.put("Stem", (dx < 0.3) & (dz < 0.3) & (dy < 0))
        s = 1 if i % 2 else -1
        g.put("StemL", (abs(X - x - 0.5 * s) < 0.55) & (dz < 0.3) & (abs(Y - 0.5 * h) < 0.3))  # a leaf
        if i % 3 == 0:  # a tulip: a bud that opens in four tips
            hue = ("Rose", "Sun", "Pink")[i // 3 % 3]
            g.put(hue, (dy > 0) & (dy < 1.5) & (dx < 0.8) & (dz < 0.8) & (dx + dz < 1.1))
            g.put(hue, (dy > 0.5) & (dy < 2) & (dx > 0.3) & (dx < 0.8) & (dz > 0.3) & (dz < 0.8))
        elif i % 3 == 1:  # a daisy, eight petals round its heart
            hue, up = ("White", "Pink")[i // 3 % 2], dy - 1.25
            g.put(hue, (dz < 0.3) & (((dx < 0.3) & (abs(up) < 1.3)) | ((abs(up) < 0.3) & (dx < 1.3)) | ((abs(dx - abs(up)) < 0.2) & (dx < 0.8))))
            g.put("Sun", (dz < 0.8) & (dx < 0.3) & (abs(up) < 0.3))
        else:  # a spike of violet bells
            k = np.floor((dy + 1.5) / 0.5)
            g.put("Violet", (dy > -1.5) & (dy < 1.5) & (((dx < 0.8) & (dz < 0.3) & (k % 2 == 0)) | ((dz < 0.8) & (dx < 0.3) & (k % 2 == 1))))
            g.put("White", (dx < 0.3) & (dz < 0.3) & (dy > 1.5) & (dy < 2))
    return m


# ---------------------------------------------------------------------------------------------------------------- Sky

def cloud(name, s, blobs, seed):
    m = K.Model(name, {"TintCloud": K.neutral()}, cap=6000)
    ext = [max(abs(b[i]) + b[i + 3] for b in blobs) for i in range(3)]
    ext = [math.ceil(e / s + 1) * s for e in ext]
    g = m.grid(s, (-ext[0], -ext[1], -ext[2]), ext)
    for x, y, z, rx, ry, rz in blobs:
        g.put("TintCloud", g.ell((x, y, z), (rx, ry, rz)) & (g.Y > -s * 1.01 - 0.35 * ry))
    n = K.noise(g.X / (s * 2.4), g.Y / (s * 2.4), g.Z / (s * 2.4), seed)
    g.cut(g.surface() & (n > 0.66))
    return m


@model("Sky")
def SkyCloudA():
    """a heaped cloud, 170 x 60 x 90. Origin: its middle. Coloured by the game."""
    return cloud("SkyCloudA", 7, [(0, 6, 0, 46, 34, 34), (-42, -2, 6, 38, 24, 28), (44, -3, -4, 40, 23, 27), (18, 16, 6, 30, 28, 24), (-20, 14, -10, 28, 25, 22), (74, -8, 4, 22, 14, 17), (-72, -8, -2, 21, 13, 16)], 4)


@model("Sky")
def SkyCloudB():
    """a long flat cloud, 230 x 40 x 90."""
    return cloud("SkyCloudB", 8, [(0, 0, 0, 70, 22, 40), (-62, -3, 8, 52, 17, 32), (64, -2, -6, 54, 18, 32), (24, 9, 6, 38, 20, 26), (-36, 8, -8, 36, 18, 24)], 9)


@model("Sky")
def SkyCloudC():
    """a round puff, 74 across: the ones that rush past the lens."""
    return cloud("SkyCloudC", 5, [(0, 3, 0, 27, 24, 25), (-19, -3, 6, 19, 16, 18), (20, -2, -5, 20, 17, 17), (4, 14, -6, 17, 16, 16), (2, -4, 18, 18, 14, 14)], 15)


@model("Sky")
def SkySea():
    """a piece of the cloud sea, 760 across, heaped to 60 studs at its middle, thin at the rim: laid overlapping. Origin: the
    waterline."""
    m = K.Model("SkySea", {"TintCloud": K.neutral()}, cap=9000)
    g = m.grid(26, (-390, -26, -390), (390, 104, 390))
    r = np.hypot(g.X, g.Z)
    n = K.noise(g.X / 88, 0.5, g.Z / 88, 2)
    n2 = K.noise(g.X / 41, 0.5, g.Z / 41, 14)
    h = (92 * n ** 1.5 + 40 * (n2 - 0.35)) * np.clip((400 - r) / 170, 0, 1) - 8
    g.put("TintCloud", (g.Y < h) & (r < 384))
    return m


# ---------------------------------------------------------------------------------------------------------------- run

def figure(at):
    """a 5-stud figure, for scale in the renders"""
    m = K.Model("Figure", {"Suit": (24, 24, 34), "Skin": (240, 236, 226)}, ao=False)
    g = m.grid(0.5, (-2, 0, -1), (2, 5.5, 1))
    g.put("Suit", g.box((-1, 0, -0.5), (1, 4, 0.5)))
    g.put("Suit", g.box((-2, 2, -0.5), (2, 4, 0.5)))
    g.put("Skin", g.box((-0.6, 4, -0.6), (0.6, 5.5, 0.6)))
    for o in m.build()[0]:
        o.location = K.rb(at)


def views(name, info, zoom):
    """three looks at one model, stitched by the caller"""
    parts = info["parts"].values()
    lo = [min(p["centre"][a] - p["size"][a] / 2 for p in parts) for a in range(3)]
    hi = [max(p["centre"][a] + p["size"][a] / 2 for p in parts) for a in range(3)]
    c = [(lo[a] + hi[a]) / 2 for a in range(3)]
    R = max(hi[a] - lo[a] for a in range(3))
    K.stage()
    figure((c[0], max(lo[1], min(0, hi[1])), lo[2] - 4))
    out = []
    for i, (x, y, z) in enumerate(((-0.62, 0.42, -1.25), (1.3, 0.2, -0.35), (0.55, 0.9, 1.05))):
        p = os.path.join(K.QA, "tmp", f"{name}_{i}.jpg")
        K.shoot(p, [c[0] + x * R * 1.18 / zoom, c[1] + y * R * 1.18 / zoom, c[2] + z * R * 1.18 / zoom], c, 30, (720, 720))
        out.append(p)
    return out


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    only = [a[5:] for a in args if a.startswith("only=")]
    packs = [a for a in args if a in {r["pack"] for r in REG.values()}] or sorted({r["pack"] for r in REG.values()})
    for pack in packs:
        names = [n for n, r in REG.items() if r["pack"] == pack and (not only or n in only)]
        if "views" in args:
            for n in names:
                A.begin()
                K._mats.clear()
                _, info = REG[n]["build"]().build()
                print("MODEL", n, info["tris"], {k: v["tris"] for k, v in info["parts"].items()}, flush=True)
                views(n, info, REG[n]["zoom"])
        if not only:
            A.begin()
            K._mats.clear()
            obs, infos = [], {}
            for n in names:
                o, info = REG[n]["build"]().build()
                obs += o
                infos[n] = info
            K.export("Set" + pack, obs, infos)


if __name__ == "__main__":
    main()
