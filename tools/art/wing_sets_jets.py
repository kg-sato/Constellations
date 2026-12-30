"""wing_sets_jets (2026-12-23, in the look of section 4 since 2026-12-28, docs/FILM_KIT.md): the set of the Aero Jet film (docs/SET_FILMS.md,
Cine/SetsJets.luau): the round deck of a station out of hull plates with studs, rings of lamps and blue cells; the lift; the button; a robot arm in pieces.
The walls of the station round it are section 4's own (OrbitHull), which the film clones.
The deck's 0, 0, 0 is its middle, its top is y = 0, the way goes to +Z. Joints: every piece of an arm turns about its own 0, 0, 0 and reaches to -Z
(upper arm UPPER studs, forearm FORE, the gripper's grasp GRASP); the base's shoulder is SHOULDER studs over the deck.
    python tools/art/turn.py tools/art/wing_sets_jets.py [only=JetsTable] [views]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import film_kit as F  # noqa: E402
import setkit as T  # noqa: E402

S, K = T.S, T.K
SHOULDER, UPPER, FORE, GRASP = 5.0, 11.0, 10.0, 2.7
F.section(4, jwhite="Hull", jorange="Orange", jnavy="Dark", jdark="Dark", jsteel="HullD")
for n, v in (("LitC", 255), ("LitM", 214), ("LitE", 142)):               # a lamp: bright in its middle; the film gives it its colour
    F.tone(n, [(v * k,) * 3 for k in (.78, .84, .94, 1)])
for n, c in (("Red", (214, 34, 38)), ("RedD", (142, 18, 34)), ("RedL", (255, 122, 108)), ("Sign", (255, 240, 226))):
    F.tone(n, c)


@T.model
def JetsTable():
    """the deck, 95 across: rings of plates round a white hub, two of them sunk with lamps in them (Glow1, Glow2), blue cells, orange plates, a rim with the
    outer lamps (Glow3), and the way from the lift to the hub, all level"""
    s = 1.25
    m = F.Set("JetsTable", studs=2.5, grow=1.4)
    g = m.cubes(s, (-50, -15, -50), (50, 3.75, 50))
    x, y, z = g.X, g.Y, g.Z
    r, a = np.hypot(x, z), np.degrees(np.arctan2(x, z)) % 360
    way = (np.abs(x) < 5) & (z > 8) & (z < 40) | (np.maximum(np.abs(x), np.abs(z - 29)) < 7.6)
    low, up = y < 0, y < s
    for lo, hi, key in ((0, 11, "Hull"), (11, 13.75, "Orange"), (13.75, 17.5, "Dark"), (17.5, 29.5, "Hull"), (29.5, 34, "Dark"), (34, 41.5, "Hull"), (41.5, 48, "HullD")):
        on = (r >= lo) & (r < hi)
        g.put(key, on & (low if key != "Dark" else y < -s))
    part = np.floor(a / 22.5).astype(int)
    g.put("HullD", (r >= 17.5) & (r < 29.5) & (part % 2 == 0) & low & (y > -s))
    out = (r >= 34) & (r < 41.5) & ~way
    g.put("Orange", out & (part % 2 == 1) & up)
    g.put("Hull", out & (part % 2 == 0) & up)
    seam = np.abs((a + 11.25) % 22.5 - 11.25) * math.pi / 180 * r < .7
    g.put("Dark", seam & (r > 17.5) & (r < 41.5) & ~way & (y > -s) & up)
    for b in (68, 112, 248, 292, 158, 202):                              # solar cells, let into the plates
        u = np.abs((a - b + 180) % 360 - 180) * math.pi / 180 * r
        cell = (r > 19) & (r < 28) & (u < 3.8)
        g.put("Cell", cell & low & (y > -s))
        g.put("CellL", cell & low & (y > -s) & ((np.floor(x / s).astype(int) + np.floor(z / s).astype(int)) % 4 == 0))
    rim = (r >= 45) & (r < 48)
    g.put("Hull", rim & (y < 2 * s) & ~((np.abs(x) < 9) & (z > 0)))
    g.put("Orange", rim & (y < 2 * s) & (y > s) & (part % 4 < 2) & ~((np.abs(x) < 9) & (z > 0)))
    g.put("HullD", way & low)
    g.put("Dark", way & low & (y > -s) & (np.abs(np.abs(x) - 4.4) < .7) & (np.abs(z - 29) > 7.6))
    for k, (q, n, w) in enumerate(((15.6, 8, 2.6), (31.8, 16, 2.6), (43.2, 24, 2.6))):    # the lamps
        b = 360 / n
        u = np.abs((a + (0 if k == 2 else b / 2)) % b - b / 2) * math.pi / 180 * r
        g.put("Glow%d" % (k + 1), (np.abs(r - q) < 1.3) & (u < w / 2 + .3) & (y < 0) & (y > -s) & ~(way & (np.abs(x) < 4)))
    g.cut(np.hypot(x, z - 29) < 6.3)                                     # the round hole of the lift; JetsHatch lines it
    for i in range(4):                                                   # its hull goes in in steps
        g.cut((y < -5 - 2.5 * i) & (r > 45 - 5 * i))
    g.put("Orange", (y < -3.75) & (y > -5) & (r > 46) & (r < 48))
    return m


@T.model
def JetsLift():
    """the plate he comes up on, 10.8 across, its top y = 0"""
    s = .6
    m = F.Set("JetsLift", studs=1.2, grow=1.4)
    g = m.cubes(s, (-6, -1.8, -6), (6, 0, 6))
    r, a = np.hypot(g.X, g.Z), np.degrees(np.arctan2(g.X, g.Z)) % 45
    for lo, hi, key in ((0, 2.2, "Orange"), (2.2, 4, "Hull"), (4, 4.7, "Dark"), (4.7, 5.5, "Hull")):
        g.put(key, (r >= lo) & (r < hi))
    g.put("Glow", (np.abs(r - 4.35) < .4) & (a > 12) & (a < 33) & (g.Y > -s))
    return m


@T.model
def JetsHatch():
    """the hole he comes up out of, its middle at 0, the deck at y = 0: a raised rim with lamps in it, a dark shaft with a ring of light (GlowRim), two half doors
    (DoorL, DoorR) that slide away to both sides under the deck"""
    s = .5
    m = F.Set("JetsHatch", loose=True, grow=1.2)
    lo, hi = (-8, -12, -8), (8, 1, 8)
    g, h = m.cubes(s, lo, hi), m.cubes(s, lo, hi, part="GlowRim")
    r, a, y = np.hypot(g.X, g.Z), np.degrees(np.arctan2(g.X, g.Z)) % 30, g.Y
    g.put("Dark", (r > 5.7) & (r < 6.4) & (y < 0))
    g.put("HullD", (r > 5.7) & (r < 7.8) & (y > 0) & (y < s))
    g.put("Hull", (r > 5.7) & (r < 7) & (y > s))
    g.put("Orange", (r > 5.7) & (r < 7) & (y > s) & ((a < 3) | (a > 27)))
    lamp = (r > 6.2) & (r < 7) & (y > s) & (a > 8) & (a < 22) | (r > 5.7) & (r < 6.2) & (y > -2) & (y < -1.5)
    g.cut(lamp)
    h.put("LitM", lamp)
    for side, name in ((-1, "DoorL"), (1, "DoorR")):
        d = m.cubes(s, (-6, -1, -6), (6, -.5, 6), part=name)
        half = (np.hypot(d.X, d.Z) < 5.7) & (d.X * side > 0)
        d.put("HullD", half)
        d.put("Orange", half & (np.abs(d.X) < 1.5) & (np.floor((d.Z + 60) / 1.5) % 2 == 0))
        d.put("Dark", half & (np.hypot(d.X, d.Z) > 5))
    return m


@T.model
def JetsLine():
    """the line of lamps from the lift to the button, sunk in metal frames; its 0 is the deck's. GlowL1 .. GlowL6 = pair by pair, the first beside the lift"""
    s = .25
    m = F.Set("JetsLine", grow=1)
    lo, hi = (-8, 0, 1.5), (8, .5, 28)
    g = m.cubes(s, lo, hi)
    x, y = np.abs(np.abs(g.X) - 6), g.Y
    for i, z in enumerate((26, 22.5, 19, 10.5, 7, 3.5)):
        u = np.abs(g.Z - z)
        a = np.maximum(x, u)
        g.put("Dark", (a < 1.5) & (y < s))
        g.put("Panel", a < 1.25)
        g.cut(a < .75)
        h = m.cubes(s, lo, hi, part="GlowL%d" % (i + 1))
        for key, k in (("LitE", .75), ("LitM", .5), ("LitC", .25)):
            h.put(key, (np.maximum(np.abs(np.abs(h.X) - 6), np.abs(h.Z - z)) < k) & (h.Y < s))
    return m


@T.model
def JetsButton():
    """the large red button, 3.1 high, and its foot. Cap goes down when he presses it: a dome in steps with a light side and a white power sign; round it a ring of
    light (GlowRing), whose colour the film gives"""
    s = .3
    m = F.Set("JetsButton", loose=True, grow=1.4)
    g = m.cubes(s, (-2.4, 0, -2.4), (2.4, 3.3, 2.4))
    r, y = np.hypot(g.X, g.Z), g.Y
    for lo, hi, q, key in ((0, .6, 2.35, "Dark"), (.6, 1.8, 1.75, "Hull"), (1.8, 2.25, 2.05, "Orange")):
        g.put(key, (r < q) & (y > lo) & (y < hi))
    g.put("Dark", (r < 1.75) & (r > 1.5) & (y > .6) & (y < 1.8) & (np.floor(np.degrees(np.arctan2(g.X, g.Z)) / 30) % 3 == 0))
    s = .15
    lo, hi = (-2.1, 2.1, -2.1), (2.1, 3.3, 2.1)
    h = m.cubes(s, lo, hi, part="GlowRing")
    q = np.hypot(h.X, h.Z)
    h.put("LitC", (q > 1.6) & (q < 1.95) & (h.Y < 2.4) & (h.Y > 2.25))
    c = m.cubes(s, lo, hi, part="Cap")
    x, y, z = c.X, c.Y, c.Z
    r, a = np.hypot(x, z), np.degrees(np.arctan2(x, z))                  # the lens of the touch looks from -Z, a little from -X
    for top, q, key in ((2.4, 1.6, "RedD"), (2.7, 1.6, "Red"), (2.85, 1.42, "Red"), (3.0, 1.2, "Red"), (3.15, .98, "Red")):
        c.put(key, (r < q) & (y < top) & (y > top - .32))
    up = c.top()
    c.put("RedL", up & (r > 1.0) & (r < 1.45) & (a < -20) & (a > -150))
    c.put("Sign", up & (r > .42) & (r < .72) & ~((np.abs(x) < .3) & (z > 0)))
    c.put("Sign", up & (np.abs(x) < .15) & (z > .1) & (z < .85))
    return m


def disc(g, x0, x1, y, z, r, key):
    """a joint's plate on both cheeks: a square with cut corners, from x0 to x1 off the middle"""
    u, v, x = np.abs(g.Y - y), np.abs(g.Z - z), np.abs(g.X)
    g.put(key, (x > x0) & (x < x1) & (np.maximum(u, v) < r) & (u + v < 1.6 * r))


@T.model
def JetsArmBase():
    """the foot: a plinth in steps with bolts, a turning head with two cheeks, the shoulder's joint between them"""
    m = F.Set("JetsArmBase", grow=1.4)
    g = m.cubes(.5, (-4, 0, -4), (4, 7, 4))
    x, y, z = np.abs(g.X), g.Y, np.abs(g.Z)
    sq = lambda r, k=1.5: (np.maximum(x, z) < r) & (x + z < k * r)         # noqa: E731
    for lo, hi, r, key in ((0, 1, 3.5, "Dark"), (1, 1.5, 3, "HullD"), (1.5, 3, 2.5, "Orange"), (2, 2.5, 3, "Hull")):
        g.put(key, sq(r) & (y > lo) & (y < hi))
    g.put("HullD", (np.abs(x - 2.75) < .5) & (np.abs(z - 1) < .5) & (y > 1) & (y < 1.5) | (np.abs(z - 2.75) < .5) & (np.abs(x - 1) < .5) & (y > 1) & (y < 1.5))
    g.put("Orange", (x > 1.25) & (x < 2.5) & (z < 1.5) & (y > 3) & (y < 6.5) & (z + y < 7.3))
    g.put("Dark", (x < 1.25) & (g.Z > 1) & (g.Z < 3) & (y > 2.5) & (y < 4.5))                    # what holds the balance
    disc(g, 2.5, 3, SHOULDER, 0, 1.25, "Hull")
    disc(g, 3, 3.5, SHOULDER, 0, .75, "Dark")
    return m


@T.model
def JetsArmUpper():
    """the upper arm: a beam with a white panel round it, a piston on its back, two cheeks at the elbow"""
    m = F.Set("JetsArmUpper", grow=1.4)
    g = m.cubes(.5, (-2.5, -2, -13), (2.5, 2.5, 2))
    x, y, z = np.abs(g.X), g.Y, g.Z
    disc(g, 0, 1.25, 0, 0, 1.5, "Dark")
    beam = lambda a, b, r: (np.maximum(x, np.abs(y)) < r) & (z < a) & (z > b)      # noqa: E731
    g.put("Orange", beam(-1, -9.5, 1))
    g.put("Hull", beam(-3, -5.5, 1.5) & (x + np.abs(y) < 2.6))
    g.put("Dark", beam(-5.5, -6, 1.5) & (x + np.abs(y) < 2.6))
    g.put("Dark", (x < .5) & (y > 1) & (y < 2) & (z < -1) & (z > -5))
    g.put("HullD", (x < .5) & (y > 1) & (y < 1.5) & (z < -5) & (z > -8.5))
    g.put("Orange", (x > 1) & (x < 2) & (np.abs(y) < 1.5) & (z < -8) & (z > -12.5) & (np.abs(y) - z < 13.3))
    g.put("Orange", beam(-7.5, -9, 1.5))
    disc(g, 2, 2.5, 0, -UPPER, 1, "Hull")
    disc(g, 2, 2.5, 0, -UPPER, .5, "Dark")
    return m


@T.model
def JetsArmFore():
    """the forearm: white, two orange collars, a cable along its back, the wrist"""
    m = F.Set("JetsArmFore", grow=1.4)
    g = m.cubes(.5, (-1.5, -1.5, -11.5), (1.5, 2, 1.5))
    x, y, z = np.abs(g.X), g.Y, g.Z
    disc(g, 0, 1, 0, 0, 1.25, "Dark")
    beam = lambda a, b, r: (np.maximum(x, np.abs(y)) < r) & (z < a) & (z > b)      # noqa: E731
    g.put("Hull", beam(-1, -9.2, 1))
    g.put("HullD", beam(-5, -5.5, 1))
    g.put("Orange", beam(-2, -3.5, 1.5) & (x + np.abs(y) < 2.1))
    g.put("Orange", beam(-7, -8, 1.5) & (x + np.abs(y) < 2.1))
    g.put("Dark", (x < .5) & (y > 1) & (y < 2) & (z < -3.5) & (z > -7) | (x < .5) & (y > .9) & (y < 1.5) & (z < -.5) & (z > -9))
    disc(g, 0, 1, 0, -FORE, 1, "Dark")
    return m


@T.model
def JetsArmGrip():
    """the hand: a palm with an eye (GlowEye) and two fingers, FingerL and FingerR, that turn about (-+.95, 0, -1.55)"""
    s = .3
    m = F.Set("JetsArmGrip", loose=True, grow=1.4)
    g = m.cubes(s, (-1.5, -1.2, -2.4), (1.5, 1.2, 1.2))
    x, y, z = np.abs(g.X), np.abs(g.Y), g.Z
    g.put("Dark", (np.maximum(x, y) < .9) & (z < .9) & (z > -.6))
    g.put("HullD", (np.maximum(x, y) < .6) & (z < -.6) & (z > -.9))
    g.put("Orange", (x < 1.2) & (y < .9) & (z < -.9) & (z > -1.8))
    g.put("GlowEye", (x < .45) & (g.Y > .6) & (g.Y < 1.2) & (z < -1) & (z > -1.7))
    for side, name in ((-1, "FingerL"), (1, "FingerR")):
        g = m.cubes(s, (-2.4 if side < 0 else 0, -.9, -4.5), (0 if side < 0 else 2.4, .9, -.9), part=name)
        u, f = g.X * side, -g.Z
        on = np.zeros(g.n, bool)
        for a, b, c, d in ((.6, 1.5, 1.2, 2.1), (1.2, 2.1, 1.8, 3.3), (.9, 1.8, 3.0, 3.6), (.6, 1.5, 3.6, 4.2)):
            on |= (u > a) & (u < b) & (f > c) & (f < d)
        g.put("Orange", on & (np.abs(g.Y) < .6))
        g.put("Dark", on & (np.abs(g.Y) < .6) & (np.hypot(u - .95, f - 1.55) < .5) | on & (np.abs(g.Y) < .6) & (f > 2.4) & (u < 1.2))
        g.put("Hull", (np.abs(g.Y) < .9) & (u > 1.5) & (u < 2.1) & (f > 2.1) & (f < 3))
    return m


if __name__ == "__main__":
    T.run("Jets")
