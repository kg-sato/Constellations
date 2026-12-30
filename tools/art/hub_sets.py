"""hub_sets (2026-12-27, in cubes since 2026-12-28): the models that the films of the gift and of the bundles have beside film_sets.py's, in the look of the
hub (docs/FILM_KIT.md): cubes, steps, white marble, gold and green. Two packs of setkit:
  Heaven  the golden hall of the bundles (Cine/SetsBundle): a round floor, a pillar and an arch that stand ten times round it, a dome with a round window, a
          halo, the stone in the middle. Outside stands the cliff of the first section (ValleyCliff), which the film clones
  Ribbon  the pet gift's ribbon and bow (Cine/SetsGift), and a balloon of its third short film (Cine/GiftWays)
    python tools/art/turn.py tools/art/hub_sets.py <pack> [only=...] [views]
Game axes and studs: +X right, +Y up, -Z front."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import film_kit as F  # noqa: E402
import setkit as T  # noqa: E402

K = T.K
PACK = sys.argv[sys.argv.index("--") + 1]
F.section(1)  # the hub's greens and honey stone; its marble and gold are these
for name, c in {"Marble": (222, 214, 224), "MarbleL": (252, 248, 242), "MarbleD": (196, 188, 208), "Gold": (250, 196, 62), "GoldL": (255, 220, 112), "GoldD": (216, 152, 44),
                "Tile": (172, 164, 188), "TileL": (204, 196, 206), "GoldS": (214, 166, 62)}.items():  # tiles lie flat in the full sun: nothing near white
    F.tone(name, c)


def model(pack):
    return T.model if pack == PACK else lambda fn: fn


# ---------------------------------------------------------------------------------------------------------------- Heaven

BAYS, R = 10, 40
HALF = R * math.sin(math.pi / BAYS)  # half the way from one pillar to the next


@model("Heaven")
def HeavenFloor():
    """the round floor of the hall, 100 across, its top at y 0.3 (his feet): pale marble in squares like the hub's lawn, ten gold rays that run out from
    the stone in the middle, a gold ring before the pillars; outside of them a step down to grass, and honey rock under it"""
    m = F.Set("HeavenFloor", studs=2, reach=24, grow=1.4)
    e = m.cubes(2.5, (-55, -20, -55), (55, -1.25, 55), at=(0, .05, 0))  # the isle it lies on: its top is a step lower, at -1.2
    r = np.hypot(e.X, e.Z)
    F.blocks(e, (r > 38) & (r < 50 + e.Y * .9), ("Rock", "RockL", "RockD"), 7.5, 4)
    e.put("Grass", (r > 38) & (r < 51.5) & (e.Y > -5))
    e.put("GrassL", (r > 38) & (r < 51.5) & (e.Y > -2.5) & ((np.floor(e.X / 5) + np.floor(e.Z / 5)) % 2 == 0))
    e.put("GrassD", (r > 48) & (r < 51.5) & (e.Y < -5) & (e.Y > -5 - 2.5 * np.floor(3 * K.hash3(np.floor(e.X / 5).astype(int), 1, np.floor(e.Z / 5).astype(int), 6))))
    g = m.cubes(2, (-46, -4, -46), (46, 0, 46), at=(0, .3, 0))
    X, Y, Z = g.X, g.Y, g.Z
    r, a = np.hypot(X, Z), np.degrees(np.arctan2(X, Z)) % 360
    on = (r < 45) & ((Y > -2) | (r > 41))
    g.put("Tile", on)
    g.put("TileL", on & ((np.floor(X / 4) + np.floor(Z / 4)) % 2 == 0))
    way = np.abs((a - 18) % 36 - 18)  # degrees from the nearest of ten rays
    g.put("GoldS", on & (r > 16) & (r < 31) & (np.radians(way) * r < 1.3))
    g.put("GoldS", on & (((r > 34.5) & (r < 36.6)) | (r > 43)))
    return m


@model("Heaven")
def HeavenPillar():
    """one of the ten pillars, 28 tall: a plinth in steps, gold bands and a gold head. Origin: the middle of its foot"""
    m = F.Set("HeavenPillar", studs=2, reach=14)
    g = m.cubes(1, (-6, 0, -6), (6, 29, 6))
    F.blocks(g, (np.maximum(abs(g.X), abs(g.Z)) < 3) & (abs(g.X) + abs(g.Z) < 5) & (g.Y < 28), ("Marble", "MarbleL"), 5, 2)
    q = np.maximum(abs(g.X), abs(g.Z))
    for y0, y1, w, k in ((0, 1, 5, "Marble"), (1, 3, 4, "Gold"), (10, 11, 4, "MarbleD"), (18, 19, 4, "MarbleD"), (24, 25, 4, "Gold"), (25, 27, 5, "GoldD"), (27, 28, 4, "Gold")):
        g.put(k, (q < w) & (g.Y > y0) & (g.Y < y1))
    return m


@model("Heaven")
def HeavenArch():
    """what stands on two pillars: a round-headed arch out of steps, a gold keystone with a small pair of wings, a cornice on which the hub's grass grows and
    hangs down. 25 wide, y 28 to 46. Origin: the middle between the pillars' feet"""
    m = F.Set("HeavenArch", studs=2, reach=16)
    g = m.cubes(1, (-14, 26, -5), (14, 49, 5))
    X, Y, Z = g.X, g.Y, g.Z
    r = np.hypot(X, Y - 28)
    wall = (abs(X) < HALF + .6) & (Y > 28) & (Y < 43) & (abs(Z) < 2)
    F.blocks(g, wall & (r > 9.5), ("Marble", "MarbleL"), 5, 1)
    g.put("MarbleL", (Y > 28) & (r > 9) & (r < 12) & (abs(Z) < 3))
    g.put("Gold", (Y > 28) & (r > 9) & (r < 10.2) & (abs(Z) < 3) & (abs(Z) > 2))
    g.put("Gold", (abs(X) < 2) & (Y > 36) & (Y < 42) & (abs(Z) < 4))
    for i, (dy, w) in enumerate(((2.5, 9), (1.5, 8), (.5, 6), (-.5, 4))):  # the wings, on both sides of the wall
        g.put("GoldL" if i % 2 == 0 else "Gold", (abs(Y - 39 - dy) < .6) & (abs(X) < w) & (abs(X) > 1.6) & (abs(Z) < 3))
    top = (abs(X) < HALF + 1) & (abs(Z) < 4)
    g.put("Gold", top & (Y > 43) & (Y < 44))
    g.put("Grass", top & (Y > 44) & (Y < 46))
    hang = np.floor(3.4 * K.hash3(np.floor(X / 2).astype(int), 5, 0, 7))
    g.put("GrassD", top & (abs(Z) > 3) & (Y > 44 - hang) & (Y < 44))
    g.put("GrassL", (abs(X) < HALF + 1) & (abs(Z) < 3) & (Y > 45) & (Y < 46))
    return m


@model("Heaven")
def HeavenDome():
    """the dome over the arches in rings of blocks, each a step further in, open in the middle: a round window with a gold rim, 25 across, at y 75"""
    m = F.Set("HeavenDome", reach=7)
    g = m.cubes(2, (-50, 44, -50), (50, 80, 50))
    r = np.hypot(g.X, g.Z)
    step = np.floor((g.Y - 44) / 4)  # rings four studs high
    inner = 42.5 * np.sqrt(np.maximum(1 - (step * 4 / 34) ** 2, .06))
    inner = np.maximum(inner, 13)
    shell = (r > inner) & (r < inner + 6.5) & (g.Y < 76)
    F.blocks(g, shell, ("MarbleL", "Marble", "MarbleL"), 8, 5)
    g.put("Marble", shell & (r < inner + 2.2) & ((g.Y - 44) % 4 < 2) & (step % 2 == 1))
    g.put("Gold", (r > 12.4) & (r < 17) & (g.Y > 72) & (g.Y < 78))
    g.put("GoldD", (r > 17) & (r < 19) & (g.Y > 74) & (g.Y < 76))
    return m


@model("Heaven")
def HeavenHalo():
    """a ring of gold out of steps, 11 across, upright (its hole looks along z), its edges cut in a step; GlowRim = the light on its inner side,
    in steps from white at its inmost edge to gold where it touches the ring (GlowRim, GlowMid, GlowDeep: the film gives each its tone)"""
    m = F.Set("HeavenHalo", loose=True, reach=6)
    g = m.cubes(.4, (-6, -6, -1.2), (6, 6, 1.2))
    F.ring(g, (0, 0, 0), 5.05, 1.15, .8, ("Gold", "GoldL"), part=16)
    F.ring(g, (0, 0, 0), 5.05, .7, 1.6, ("Gold", "GoldL"), part=16)
    F.ring(g, (0, 0, 0), 5.3, .4, 2, ("GoldD", "Gold"), part=32)
    rim = m.cubes(.2, (-5, -5, -.6), (5, 5, .6))
    for r, thick, deep, key in ((4.42, .24, 1.0, "GlowDeep"), (4.2, .24, .8, "GlowMid"), (3.98, .24, .4, "GlowRim")):
        F.ring(rim, (0, 0, 0), r, thick, deep, (key,))
    return m


@model("Heaven")
def HeavenPerch():
    """the round stone in the middle that the pet comes down on: 22 across, two steps, its top at y 1.6"""
    m = F.Set("HeavenPerch", studs=1.6, reach=10)
    g = m.cubes(.8, (-12, 0, -12), (12, 1.6, 12))
    r = np.hypot(g.X, g.Z)
    g.put("Gold", (r < 10.9) & (g.Y < .8))
    g.put("Tile", r < 9.7)
    g.put("TileL", (r < 9.7) & (g.Y > .8) & ((np.floor(g.X / 3.2) + np.floor(g.Z / 3.2)) % 2 == 0))
    g.put("Gold", (r < 9.7) & (r > 8.7) & (g.Y > .8))
    return m


# ---------------------------------------------------------------------------------------------------------------- Ribbon

HEM, FLAT = .5, .88  # how light the hems and the plain cloth of the bow are; the film gives the colour


def folds(a, v):
    """how light the cloth is at a (across, -6 to 6) and v (along it): the slanting folds of the ribbon he pulls (vfx_ribbon_strip.png), in patches a stud wide"""
    a, v = np.floor(a) + .5, np.floor(v) + .5
    t = (v + 4.4 * np.sin(a / 4) + .3 * a) / 19 % 1  # a fold every 19 studs, bent like an S: dark in its valley, then light, then slowly darker
    return np.where(t < .06, .3, np.where(t < .2, 1, np.where(t < .45, .88, np.where(t < .72, .74, .6))))


def band(g, on, a, out, v):
    """a ribbon of blocks, the same cloth as the one he pulls: 12 wide, a cube thick, slanting folds that stand up a cube, dark hems a step higher and a row
    of light stitches along them. on = where it may lie, a = across it, out = up from what it lies on, v = along it"""
    s, light = g.s, folds(a, v)
    a = abs(a)
    cloth = on & (a < 6) & (out < np.where((light == 1) & (a < 5), 3, 2) * s)
    g.put("TintRib", cloth)
    g.heat(cloth, light)
    hem = on & (a < 6) & (a > 5.5) & (out < 3 * s)
    g.put("TintRib", hem)
    g.heat(hem, .36)
    stitch = on & (a < 5.5) & (a > 5) & (out < 2 * s)
    g.heat(stitch, np.where(np.floor(v / 1.5) % 2 == 0, 1, .55))


@model("Ribbon")
def GiftBandWall():
    """the ribbon down one wall of the gift (film_sets.GiftWall: 44 wide, 36 tall, its outside at z -2); origin as the wall's"""
    m = F.Set("GiftBandWall", reach=1.5)
    g = m.cubes(.5, (-7, 0, -4), (7, 36, -2))
    band(g, True, g.X, -2 - g.Z, g.Y)
    return m


@model("Ribbon")
def GiftBandLid():
    """the ribbon crossed over the lid (film_sets.GiftLid) and down over its rim; origin as the lid's"""
    m = F.Set("GiftBandLid", reach=1.5)
    g = m.cubes(.5, (-28, -4.5, -28), (28, 8, 28))
    for a, b in ((g.X, g.Z), (g.Z, g.X)):
        band(g, (abs(b) < 27) & (g.Y > 6), a, g.Y - 6, b)
        band(g, (abs(b) > 26) & (g.Y < 7), a, abs(b) - 26, g.Y)
    return m


@model("Ribbon")
def GiftBow():
    """the bow, 50 wide, 20 tall, in steps: two plump loops whose backs are closed, a knot, two tails that lie on the lid in front and two behind;
    origin: the bottom of its knot, 5 over the lid's own"""
    m = F.Set("GiftBow", reach=12)
    g = m.cubes(1, (-27, 0, -21), (27, 21, 21))
    X, Y, Z = abs(g.X), g.Y, g.Z
    c, d = math.cos(math.radians(17)), math.sin(math.radians(17))
    x, y = (X - 0) * c + (Y - 5.6) * d - 1.2, (Y - 5.6) * c - X * d  # along a loop and across it
    u = np.clip(x / 23.5, 0, 1)
    fat = lambda k: 8.6 * k * 2 * np.sqrt(np.maximum(u * (1 - u), 0)) * (.34 + .66 * u ** .8)  # noqa: E731
    whole = (x > 0) & (x < 23.5) & (abs(y) < fat(1)) & (abs(Z) < 6)
    hole = (x > 2) & (x < 21) & (abs(y) < fat(1) - 2.2)
    for z0 in (1, -1):  # the tails, cut like a swallow's
        for sx in (1, -1):
            e = np.array((sx * math.sin(math.radians(36)), z0 * math.cos(math.radians(36))))
            far, off = (g.X - sx * 5.6) * e[0] + (Z - z0 * 4) * e[1], (g.X - sx * 5.6) * e[1] - (Z - z0 * 4) * e[0]
            tail = (far > 0) & (far < 15 - 3 * np.clip(1 - abs(off) / 3.2, 0, 1)) & (abs(off) < 3.4) & (Y > 1) & (Y < 3 - (far > 9))
            g.put("TintRib", tail)
            g.heat(tail, np.where(abs(off) > 2.4, HEM, FLAT))
    g.put("TintRib", whole)
    g.heat(whole, np.where(abs(Z) > 5, .6, np.where(y > 0, 1, .8)))
    deep = whole & hole
    g.cut(deep & (abs(Z) > 3))
    g.heat(deep & (abs(Z) < 3), np.where((np.floor(X) % 4 < 2), .12, .24))
    knot = (X < 5) & (Y < 11) & (abs(Z) < 7) & ((X < 4) | (abs(Z) < 6) & (Y > 1) & (Y < 10))
    g.put("TintKnot", knot)
    g.heat(knot, np.where((abs(Z) > 3) & (abs(Z) < 5), HEM, np.where(Y > 9, 1, .85)))
    return m


@model("Ribbon")
def GiftBalloon():
    """a balloon out of steps, 9 across and 11 tall, its colour the film's; origin: its middle"""
    m = F.Set("GiftBalloon", reach=5)
    g = m.cubes(1, (-5, -6, -5), (5, 6, 5))
    q = (g.X ** 2 + g.Z ** 2) / 4.7 ** 2 + (g.Y / np.where(g.Y > 0, 5.2, 5.9)) ** 2
    g.put("TintBall", q < 1)
    g.heat(q < 1, .62 + .38 * np.clip((g.Y + 5) / 9, 0, 1))
    return m


if __name__ == "__main__":
    T.run(PACK)
