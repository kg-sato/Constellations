"""wing_sets_arcade (2026-12-23, in cubes since 2026-12-28): the set of the Cyber Mecha film, "The level" (docs/SET_FILMS.md, Cine/SetsArcade.luau), in the
look of section 9 (tools/art/film_kit.py): the floating blocks of an old jumping game with studs on them, the hexagon that is the prize, the pipe and the
gate, the six-sided deck, and three towers of the mothership's hull with buttresses, ledges, bands of windows and lit seams. The rows of the town behind
them are section 9's own walls (MothershipHull), which the film clones.
A platform's top is y = 0; a tower stands on y = 0, its windows are two sets of Glow: the film switches the town on with them.
    python tools/art/turn.py tools/art/wing_sets_arcade.py [only=ArcadeTowerA] [views]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import film_kit as F  # noqa: E402
import setkit as T  # noqa: E402

K = T.K
F.section(9)
for n, c in dict(PrizeC=(172, 172, 172), PrizeM=(118, 172, 140), PrizeE=(76, 150, 116), OuterC=(130, 172, 148), OuterM=(86, 156, 122), OuterE=(52, 112, 98), LampC=(172, 138, 152), LampM=(168, 84, 126)).items():                          # what glows: from its core to its edge
    F.tone(n, [tuple(v * k for v in c) for k in (.80, .86, .95, 1)])
F.tone("Lit", [(255, 255, 255)] * 4)
F.tone("Joint", (34, 112, 122))
F.tone("RoofA", (104, 88, 164))                                          # the town far below, darker the deeper
F.tone("RoofB", (82, 72, 140))
F.tone("RoofC", (130, 104, 184))
F.tone("Road", (40, 32, 84))


def six(a, b):
    """how far a point lies from the middle of a six-sided thing with a corner on the b axis, measured to its sides"""
    return np.maximum(np.abs(a), np.abs(a) / 2 + np.abs(b) * .866)


# ------------------------------------------------------------------------------------------------ the level

@T.model
def ArcadeGround():
    """a piece of the way, 12 wide, 10.5 deep; pieces stand side by side"""
    m = F.Set("ArcadeGround", studs=1.5)
    g = m.cubes(.75, (-6, -13.5, -6), (6, 0, 6))
    x, y, z = np.abs(g.X), g.Y, np.abs(g.Z)
    F.blocks(g, (x < 5.25) & (z < 4.5) & (y > -9.75), ("Slate", "SlateD", "Violet"), 3, 2)
    g.put("Deck", (x > 3.75) & (x < 6) & (z < 5.25) & (y > -8.25))       # buttresses at the corners, a panel between them
    g.put("PlumD", (x < 3) & (z < 4.5) & (z > 3.75) & (y > -7.5) & (y < -3.75))
    g.put("GlowLine", (x < .75) & (z < 4.5) & (z > 3.75) & (y > -6.75) & (y < -4.5))
    g.put("Plate", (x < 6) & (z < 5.25) & (y > -2.25))
    g.put("GlowLine", (x < 5.25) & (z < 5.25) & (z > 4.5) & (y > -1.5) & (y < -.75))
    g.put("DeckD", (x < 3.75) & (z < 3) & (y > -11.25) & (y < -9.75))
    g.put("SlateD", (x < 1.5) & (z < 1.5) & (y < -11.25))
    return m


@T.model
def ArcadeStep():
    """a moving step, 7 wide"""
    m = F.Set("ArcadeStep", studs=1.5)
    g = m.cubes(.5, (-3.5, -3.5, -3.5), (3.5, 0, 3.5))
    y, far, near = g.Y, np.maximum(np.abs(g.X), np.abs(g.Z)), np.minimum(np.abs(g.X), np.abs(g.Z))
    g.put("Plate", y > -1.5)
    g.put("GlowLine", (y > -1) & (y < -.5) & (far > 3) & (near < 3))
    g.put("Violet", (y > -2.5) & (y < -1.5) & (far < 3))
    g.put("SlateD", (y > -3) & (y < -2.5) & (far < 2))
    g.put("GlowJet", (y < -3) & (far < 1.5))
    return m


def hex_ring(g):
    """the six-sided ring with its line of light and its pane, without the boxes at its corners"""
    q, z = six(g.X, g.Y), np.abs(g.Z)
    part = np.floor((np.arctan2(g.Y, g.X) / math.tau + .5) * 24).astype(int) % 2
    g.put("Plate", (q > 2.7) & (q < 3.45) & (z < .75))
    g.put("Slate", (q > 2.7) & (q < 3.2) & (z < 1) & (part == 0))
    g.put("SlateD", (q > 2.45) & (q < 2.7) & (z < .5))
    g.put("GlowRing", (q > 2.45) & (q < 2.7) & (z > .5) & (z < .75))    # one cube wide and only on the two fronts: deeper, its inner side was a wall of light
    g.put("TintPane", (q < 2.45) & (z < .25))


@T.model
def ArcadeHex():
    """a prize's frame (and, much bigger, the gate); its middle at 0, it faces +Z and -Z"""
    m = F.Set("ArcadeHex", loose=True)
    g = m.cubes(.25, (-4.5, -4.5, -1.25), (4.5, 4.5, 1.25))
    z = np.abs(g.Z)
    hex_ring(g)
    for i in range(6):
        t = math.radians(60 * i)
        a = np.maximum(np.abs(g.X - 3.62 * math.sin(t)), np.abs(g.Y - 3.62 * math.cos(t)))
        g.put("Violet", (a < .8) & (z < 1))
        g.put("SlateD", (a < .55) & (z < 1.25))
        g.put("GlowRing", (a < .17) & (z > 1) & (z < 1.25))
    return m


@T.model
def ArcadeGate():
    """the frame of an ArcadeHex as the great gate shows it, many times as large: its corner boxes have a raised rim, four plates with bolts, and between them lines of light
    that meet in a lamp. Details only on the side that looks at us, +Z"""
    m = F.Set("ArcadeGate", loose=True)
    g = m.cubes(.25, (-4.5, -4.5, -1.25), (4.5, 4.5, 1.25))
    hex_ring(g)
    for i in range(6):
        t = math.radians(60 * i)
        g.cut(np.maximum(np.abs(g.X - 3.62 * math.sin(t)), np.abs(g.Y - 3.62 * math.cos(t))) < .8)
    lo, hi = (-4.5, -4.5, -1), (4.5, 4.5, 1.25)
    g, h = m.cubes(.125, lo, hi), m.cubes(.125, lo, hi, part="GlowRing")
    for i in range(6):
        t = math.radians(60 * i)
        u, v, z = np.abs(g.X - round(28.96 * math.sin(t)) / 8), np.abs(g.Y - round(28.96 * math.cos(t)) / 8), g.Z
        a, b = np.maximum(u, v), np.minimum(u, v)
        body = (a < .875) & (u + v < 1.6)
        g.put("Violet", body & (z < .75))
        g.put("PlumD", body & (a < .75) & (z > .5) & (z < .75))
        g.put("Violet", body & (a > .75) & (z > .75) & (z < 1.125))
        g.put("SlateD", (a < .625) & (b > .125) & (z > .75) & (z < 1))
        g.put("Slate", (a < .5) & (b > .25) & (z > .75) & (z < 1))
        g.put("Plate", (np.abs(u - .4375) < .07) & (np.abs(v - .4375) < .07) & (z > 1) & (z < 1.125))
        g.put("Deck", (a < .375) & (z > .75) & (z < 1.125))
        line = (b < .125) & (a > .375) & (a < .75) & (z > .625) & (z < .875) | (a < .25) & (a > .125) & (z > .75) & (z < 1.25)
        g.put("Plate", (a < .125) & (z > .75) & (z < 1.25))
        g.cut(line)
        h.put("Lit", line)
    return m


@T.model
def ArcadePrize():
    """the pane of the prize (it stands in the frame of an ArcadeHex, in its measures): seven hexagons with dark joints, each brighter to its middle, the one in the middle
    (GlowA) most of all; the six round it are GlowB, so that a knock can run outward through them"""
    m = F.Set("ArcadePrize", loose=True)
    lo, hi = (-2.6, -2.8, -.4), (2.6, 2.8, .4)
    g = m.cubes(.2, lo, hi)
    x, y, z = g.X, g.Y, np.abs(g.Z)
    pane = six(x, y) < 2.45
    g.put("Joint", pane & (z < .2))
    for part, at in (("GlowA", [(0, 0)]), ("GlowB", [(1.633 * math.cos(math.radians(60 * i)), 1.633 * math.sin(math.radians(60 * i))) for i in range(6)])):
        q = np.min([six(x - a, y - b) for a, b in at], 0)
        on = pane & (q < .72)
        g.cut(on)
        h = m.cubes(.2, lo, hi, part=part)
        for key, k, high in (("E", .72, .2), ("M", .56, .4), ("C", .32, .4)):
            h.put(("Prize" if part == "GlowA" else "Outer") + key, on & (q < k) & (z < high))
    return m


# ------------------------------------------------------------------------------------------------ the deck before the gate

@T.model
def ArcadePlaza():
    """six-sided, 34 from the middle to a corner (two of them on the z axis); its top is y = -1.6. Plates with a joint of light between them, a rim, six posts"""
    m = F.Set("ArcadePlaza", studs=2)
    g = m.cubes(1, (-34, -16, -36), (34, 3, 36), at=(0, -.6, 0))
    x, y, z = g.X, g.Y, g.Z
    q, r = six(x, z), np.hypot(x, z)
    turn = (np.arctan2(x, z) / math.tau * 6) % 6
    near = np.abs((turn + .5) % 1 - .5) * r * math.tau / 6               # how far from a joint: they run to the corners
    for k, (lo, hi, w, keys) in enumerate(((-3, -1, 29.4, ("Plate", "PlateD")), (-6, -3, 28, ("Slate", "SlateD", "Violet")), (-9, -6, 23, ("DeckD", "Deck")),
                                           (-12, -9, 16, ("Plum", "PlumD")), (-16, -12, 9, ("SlateD", "Slate")))):
        F.blocks(g, (q < w) & (y > lo) & (y < hi), keys, 5 if k else 8, k)
    top = (y > -2) & (y < -1)
    g.put("Violet", top & (q < 27) & (np.floor(turn).astype(int) % 2 == 0))
    g.put("GlowJoint", top & (near < .75) & (q > 9) & (q < 27))
    g.put("GlowJoint", top & (q > 8.4) & (q < 9.4))
    g.put("Slate", top & (q < 8.4))
    g.put("Deck", (q > 27.4) & (q < 29.4) & (y > -1) & (y < 0) & (near > 5))              # a parapet with gaps
    g.put("GlowJoint", (q > 27) & (q < 28) & (y > -5) & (y < -4) & (near % 6 < 3))         # lamps under the edge
    for i in range(6):
        t = math.radians(60 * i)
        a = np.maximum(np.abs(x - 30.9 * math.sin(t)), np.abs(z - 30.9 * math.cos(t)))
        g.put("SlateD", (a < 2) & (y > -2) & (y < 1))
        g.put("Plate", (a < 2.6) & (y > -1) & (y < 0))
    # the lamps on them: a foot, four corner posts and a cap, in it a light that is nearly white in its middle (GlowPost)
    lo, hi = (-34, 0, -36), (34, 5, 36)
    g, h = m.cubes(.5, lo, hi, at=(0, -.6, 0)), m.cubes(.5, lo, hi, part="GlowPost", at=(0, -.6, 0))
    for i in range(6):
        t = math.radians(60 * i)
        u, v, y = np.abs(g.X - round(61.8 * math.sin(t)) / 2), np.abs(g.Z - round(61.8 * math.cos(t)) / 2), g.Y
        a = np.maximum(u, v)
        g.put("Deck", (a < 1.5) & (y > 1) & (y < 1.5))
        g.put("SlateD", (np.minimum(u, v) > 1) & (a < 1.5) & (y > 1.5) & (y < 3))
        g.put("Plate", (a < 1.5) & (y > 3) & (y < 3.5))
        g.put("PlateD", (a < 1) & (y > 3.5) & (y < 4))
        h.put("LampM", (a < 1) & (y > 1.5) & (y < 3))
        h.put("LampC", (a < 1) & (y > 2) & (y < 2.5))
    return m


# ------------------------------------------------------------------------------------------------ the town

@T.model
def ArcadeStreets():
    """the streets far below the level: roofs in steps, between them dark roads with rows of lamps (GlowRoadA the long ones, GlowRoadB the cross ones and some windows). Its 0 is
    the road; the roofs at its rim rise as high as the feet of the walls that stand round the town"""
    s, wide = 4, 24
    m = F.Set("ArcadeStreets", grow=1)
    g = m.cubes(s, (-96, -4, -172), (96, 28, 156))
    x, y, z = g.X, g.Y, g.Z
    i, k = np.floor(x / wide).astype(int), np.floor((z + 12) / wide).astype(int)
    u, v = x % wide, (z + 12) % wide
    dice = K.hash3(i, 0, k, 9)
    rim = (np.abs(x) > 72) | (z > 132) | (z < -148)
    high = s * (1 + np.floor(dice * 3) + 3 * rim)
    house = (u > s) & (u < wide - s) & (v > s) & (v < wide - s)
    g.put("Road", y < 0)
    for n, key in enumerate(("RoofB", "RoofA", "RoofC")):
        g.put(key, house & (y > 0) & (y < high) & (np.floor(dice * 3) == n))
        g.put(key, (u > 2 * s) & (u < wide - 2 * s) & (v > 2 * s) & (v < wide - 2 * s) & (y > 0) & (y < high + s) & (np.floor(dice * 3) == n) & (K.hash3(i, 1, k, 4) > .35))      # a second step
    lamp = (y > 0) & (y < s) & ~rim
    odd = (np.floor(x / s).astype(int) + np.floor(z / s).astype(int)) % 3 == 0
    g.put("GlowRoadA", lamp & (u < s) & (v > s) & odd)
    g.put("GlowRoadB", lamp & (v < s) & (u > s) & odd)
    g.put("GlowRoadB", house & (y > s) & (y < 2 * s) & (y < high) & (K.hash3(np.floor(x / s).astype(int), 2, np.floor(z / s).astype(int), 7) > .9))
    return m


def hull(m, y0, w, h, d, tones, seed, floor=12, seams=True):
    """a block of the mothership's hull in cubes of two: courses of plates, a buttress at every corner, a ledge over every floor (every second one is wide),
    a band of windows set back between dark frames, a lit seam that climbs the middle of every side, a pipe. tones = plate, plate, buttress, ledge, ledge"""
    s = 2
    g = m.cubes(s, (-w / 2 - 2 * s, y0, -d / 2 - 2 * s), (w / 2 + 2 * s, y0 + h + s, d / 2 + 2 * s))
    y = g.Y - y0
    F.blocks(g, (np.abs(g.X) < w / 2) & (np.abs(g.Z) < d / 2) & (y < h), tones[:2], 3 * s, seed)
    v, no = y % floor, np.floor(y / floor).astype(int)
    for k, (a, b, wide, deep) in enumerate(((g.X, g.Z, w, d), (g.Z, g.X, d, w))):
        n = np.floor(a / s).astype(int)
        band = (np.abs(a) < wide / 2 - s) & (y < h) & (v > s) & (v < 3 * s)
        g.cut(band & (np.abs(b) > deep / 2 - s) & (np.abs(b) < deep / 2 + s))
        back = band & (np.abs(b) > deep / 2 - 2 * s) & (np.abs(b) < deep / 2 - s)
        g.put("Glass", back)
        p = K.hash3(n, no, (b > 0).astype(int) + 2 * k, seed)
        g.put("GlowWinA", back & (n % 2 == 0) & (p < .55))
        g.put("GlowWinB", back & (n % 2 == 0) & (p > .75))
        g.put(tones[2], (np.abs(a) > wide / 2 - s) & (np.abs(a) < wide / 2 + s) & (np.abs(b) > deep / 2 - s) & (np.abs(b) < deep / 2 + s) & (y < h))
        if seams:
            g.put(tones[2], (np.abs(a) < 2 * s) & (np.abs(b) > deep / 2 - 2 * s) & (np.abs(b) < deep / 2 + s) & (y < h))
            g.put("GlowWinA", (n == 0) & (np.abs(b) > deep / 2) & (np.abs(b) < deep / 2 + s) & (v > s) & (v < floor - 2 * s) & (y < h))
            g.put("Pipe", (n == int(wide / 2 / s) - 3) & (b > deep / 2 - s) & (b < deep / 2 + s) & (y < h - floor * .5))
    out = np.where(no % 2 == 1, 2, 1) * s
    g.put(tones[4], (np.abs(g.X) < w / 2 + out) & (np.abs(g.Z) < d / 2 + out) & (v > floor - s) & (y < h - s))
    g.put(tones[3], (np.abs(g.X) < w / 2 + 2 * s) & (np.abs(g.Z) < d / 2 + 2 * s) & (y > h - s) & (y < h))


def mast(m, y0, h):
    """an aerial with short arms and a lamp"""
    g = m.cubes(2, (-6, y0, -2), (6, y0 + h + 2, 2), at=(1, 0, 1))
    x, y, z = np.abs(g.X + 1), g.Y - y0, np.abs(g.Z + 1)
    g.put("DeckD", (x < 1) & (z < 1) & (y < h))
    g.put("Deck", (z < 1) & (x < 3) & (np.floor(y / 2).astype(int) % 3 == 1) & (y < h * .7))
    g.put("GlowWinB", (x < 1) & (z < 1) & (y > h) & (y < h + 2))


@T.model
def ArcadeTowerA():
    """three blocks on one another, 84 high"""
    m = F.Set("ArcadeTowerA")
    hull(m, 0, 28, 48, 28, ("Slate", "SlateD", "Deck", "Plate", "PlateD"), 3)
    hull(m, 48, 20, 24, 20, ("Violet", "Plum", "PlumD", "Plate", "Deck"), 4)
    hull(m, 72, 12, 12, 12, ("Teal", "Slate", "Deck", "Plate", "PlateD"), 5, seams=False)
    return m


@T.model
def ArcadeTowerB():
    """a broad house with a second one on it, 70 high"""
    m = F.Set("ArcadeTowerB")
    hull(m, 0, 36, 36, 28, ("Plum", "PlumD", "DeckD", "Plate", "Deck"), 8)
    hull(m, 36, 24, 24, 20, ("Violet", "Plum", "Deck", "Plate", "PlateD"), 9)
    hull(m, 60, 12, 10, 12, ("Teal", "Slate", "Deck", "Plate", "PlateD"), 10, 10, False)
    return m


@T.model
def ArcadeTowerC():
    """a slim one with collars and a mast, 126 high"""
    m = F.Set("ArcadeTowerC")
    hull(m, 0, 16, 96, 16, ("Teal", "Slate", "Deck", "Plate", "PlateD"), 5)
    hull(m, 96, 12, 12, 12, ("Slate", "SlateD", "Deck", "Plate", "PlateD"), 6, seams=False)
    mast(m, 108, 16)
    return m


if __name__ == "__main__":
    T.run("Arcade")
