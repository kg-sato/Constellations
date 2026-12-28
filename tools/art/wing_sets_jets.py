"""wing_sets_jets (2026-12-23, trimmed 2026-12-28): the set of the Aero Jet film (docs/SET_FILMS.md, Cine/SetsJets.luau): a round turntable with three
rings of lamps, which is the film's deck and its lift, and a robot arm in pieces.
The table's 0, 0, 0 is its middle, its rail goes to -Z. Joints: every piece of an arm turns about its own 0, 0, 0 and reaches to -Z
(upper arm UPPER studs, forearm FORE, the gripper's grasp GRASP); the base's shoulder is SHOULDER studs over the deck.
    "<blender.exe>" -b --factory-startup -t 4 -P tools/art/wing_sets_jets.py -- [only=JetsTable] [views]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import setkit as T  # noqa: E402

S = T.S
SHOULDER, UPPER, FORE, GRASP = 5.0, 11.0, 10.0, 2.7
SUN = ((.52, .42, .74), (.86, .80, .92))                                # shade on what is white here: violet, not grey
T.paint("jwhite", (236, 232, 238), (255, 252, 244), SUN)
T.paint("jcream", (232, 218, 206), (250, 236, 218), SUN)
T.paint("jorange", (226, 84, 16), (255, 146, 40), S.WARM)
T.paint("jnavy", (36, 42, 92), (66, 80, 150), S.SEA)
T.paint("jdark", (30, 30, 58), (54, 56, 96), S.SEA)
T.paint("jsteel", (132, 146, 188), (206, 218, 240), S.COOL)


def box(w, d, h, r=.16):
    """a slab w (x) by d (z), h high, its foot at 0: 28 triangles"""
    return S.plate([(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)], h, r, 1).at((0, h / 2, 0), (-90, 0, 0))


def flat(pts, h, r=.16, steps=1):
    """an outline (x, forward) as a slab, its foot at 0"""
    return S.plate(pts, h, r, steps).at((0, h / 2, 0), (-90, 0, 0))


def sector(r0, r1, a, b, n=3):
    """a piece of a ring from angle a to b (degrees, 0 = forward)"""
    def at(r, t):
        return r * math.sin(math.radians(t)), r * math.cos(math.radians(t))
    ts = [a + (b - a) * i / (n - 1) for i in range(n)]
    return [at(r1, t) for t in ts[::-1]] + [at(r0, t) for t in ts]


def drum(r, w, n=16, edge=.14):
    """a wheel that turns about the x axis"""
    return S.lathe([(0, -w / 2), (r - edge, -w / 2), (r, -w / 2 + edge), (r, w / 2 - edge), (r - edge, w / 2), (0, w / 2)], n, 40).at(rot=(0, 0, 90))


def cheek(length, r0, r1, thick):
    """a side plate of a joint: from its foot (half as wide as r0) to a round end r1 about 0, 0; lies in the plane of y and z, its foot at z = +length"""
    arc = [(r1 * math.cos(math.radians(t)), r1 * math.sin(math.radians(t))) for t in range(0, 181, 30)]
    return S.plate(arc + [(-r0, -length), (r0, -length)], thick, .12, 1).at(rot=(-90, 0, 90))


@T.model
def JetsTable():
    m = T.Set("JetsTable", grow=2, reach=14)
    m.add(S.lathe([(0, -1.6), (14.9, -1.6), (14.9, -.42), (14.75, -.3), (0, -.3)], 40), "jnavy")
    m.add(S.lathe([(0, -1), (3.5, -1), (3.5, -.14), (3.36, 0), (0, 0)], 20), "jwhite")
    m.add(S.hoop([(2.3, -.3), (2.9, -.3), (2.9, .06), (2.3, .06)], 20).at(rot=(-90, 0, 0)), "jorange")
    for i in range(8):
        a = 45 * i + 22.5
        m.add(flat(sector(6.1, 8.8, a - 21.4, a + 21.4, 4), 1), "jcream" if i % 2 else "jwhite", at=(0, -1, 0))
    for i in range(16):
        a = 22.5 * i + 11.25
        m.add(flat(sector(10.9, 12.8, a - 10.4, a + 10.4, 3), 1), "jorange" if i % 2 else "jwhite", at=(0, -1, 0))
    for k, (r, n, w) in enumerate(((4.8, 8, 1.5), (9.85, 16, 1.6), (13.8, 24, 1.6))):
        for i in range(n):
            t = 360 * (i + .5) / n
            x, z = r * math.sin(math.radians(t)), -r * math.cos(math.radians(t))
            m.add(box(w, .95, .5, .2), "glow", at=(x, -.36, z), rot=(0, -t, 0), part=f"Glow{k + 1}")
    m.add(box(2.7, 11.2, .5), "jsteel", at=(0, -.4, -9.1))               # its piece of the rail: in line with the deck's when the table has turned
    m.add(box(1.0, 11.0, .3, .08), "jdark", at=(0, -.13, -9.1))
    return m


@T.model
def JetsArmBase():
    m = T.Set("JetsArmBase", grow=1.6, least=900, reach=8)
    m.add(S.lathe([(0, 0), (3.5, 0), (3.5, .6), (3.1, 1.0), (2.7, 1.0), (2.5, 1.7), (0, 1.7)], 20), "jnavy")
    for i in range(6):
        t = math.radians(60 * i + 30)
        m.add(S.lathe([(0, 0), (.36, 0), (.36, .32), (.2, .45), (0, .45)], 6), "jsteel", at=(3.05 * math.sin(t), .85, 3.05 * math.cos(t)))
    m.add(S.lathe([(0, 1.6), (2.35, 1.6), (2.35, 2.5), (1.9, 3.1), (0, 3.1)], 20), "jorange")
    m.add(S.lathe([(0, 1.62), (2.5, 1.62), (2.5, 2.0), (0, 2.0)], 20), "jwhite")
    for x in (-1.62, 1.62):
        m.add(cheek(3.2, 1.9, 1.65, .75), "jorange", at=(x, SHOULDER, 0), rot=(90, 0, 0))
        m.add(drum(1.0, .5, 14), "jwhite", at=(x * 1.27, SHOULDER, 0))
        m.add(drum(.45, .4, 8), "jnavy", at=(x * 1.45, SHOULDER, 0))
    m.add(S.rbox((2.4, 1.6, 1.8), .4), "jnavy", at=(0, 3.4, 1.7))
    return m


@T.model
def JetsArmUpper():
    m = T.Set("JetsArmUpper", grow=1.6, least=900, reach=8)
    m.add(drum(1.5, 2.4, 18), "jnavy")
    end = -(UPPER - 1.9)
    m.add(S.tube([(0, 0, -.7), (0, .05, -2.2), (0, .05, -5.5), (0, 0, end)], [1.25, 1.2, 1.05, .95], 12, 1.08, 45, (0, 1, 0), power=4), "jorange")
    m.add(S.tube([(0, .05, -3.6), (0, .05, -5.0)], [1.28, 1.22], 12, 1.08, 45, (0, 1, 0), power=4), "jwhite")
    m.add(S.tube([(0, .05, -5.35), (0, .04, -5.8)], [1.2, 1.18], 12, 1.08, 45, (0, 1, 0), power=4), "jnavy")
    m.add(S.tube([(0, 1.75, -.9), (0, 1.62, -4.6)], [.42, .42], 8), "jnavy")       # the piston on its back
    m.add(S.tube([(0, 1.62, -4.4), (0, 1.36, -8.0)], [.24, .24], 8), "jsteel")
    m.add(S.rbox((.9, .9, .9), .2), "jnavy", at=(0, 1.2, -8.1))
    for x in (-1.18, 1.18):
        m.add(cheek(3.0, .95, 1.28, .56), "jorange", at=(x, 0, -UPPER))
        m.add(drum(.82, .42, 14), "jwhite", at=(x * 1.27, 0, -UPPER))
        m.add(drum(.36, .34, 8), "jnavy", at=(x * 1.43, 0, -UPPER))
    return m


@T.model
def JetsArmFore():
    m = T.Set("JetsArmFore", grow=1.6, least=800, reach=8)
    m.add(drum(1.14, 1.76, 16), "jnavy")
    m.add(S.tube([(0, 0, -.6), (0, .1, -2.4), (0, .1, -5), (0, 0, -(FORE - .7))], [1.0, 1.0, .82, .66], 12, 1.0, 45, (0, 1, 0), power=4), "jwhite")
    m.add(S.tube([(0, .1, -2.2), (0, .1, -3.4)], [1.12, 1.08], 12, 1.0, 45, (0, 1, 0), power=4), "jorange")
    m.add(S.tube([(0, .02, -7.2), (0, 0, -7.7)], [.82, .8], 12, 1.0, 45, (0, 1, 0), power=4), "jorange")
    m.add(S.tube([(.1, .9, .5), (.1, 1.9, -1.4), (.1, 1.95, -4), (.1, 1.4, -6.6), (.1, .5, -8.4)], .22, 6), "jdark")      # its cable
    m.add(drum(.86, 1.5, 14), "jnavy", at=(0, 0, -FORE))
    return m


@T.model
def JetsArmGrip():
    m = T.Set("JetsArmGrip", loose=True, grow=1.5, least=260, reach=6)
    m.add(S.ball((1.7, 1.7, 1.7), 12, 6, 2.6), "jnavy")
    m.add(S.lathe([(0, .5), (.72, .5), (.8, .7), (.8, 1.0), (0, 1.0)], 14).at(rot=(-90, 0, 0)), "jsteel")
    m.add(S.rbox((2.5, 1.6, .95), .32), "jorange", at=(0, 0, -1.3))
    m.add(S.lathe([(0, 0), (.42, 0), (.42, .2), (0, .2)], 10), "glow", at=(0, .78, -1.3), part="GlowEye")
    for s, name in ((-1, "FingerL"), (1, "FingerR")):                   # its hinge is at (s * .95, 0, -1.55)
        p = [(s * .55, 1.35), (s * 1.35, 1.35), (s * 2.0, 2.3), (s * 1.75, 3.3), (s * .95, 4.1), (s * .5, 4.0), (s * .78, 3.2), (s * 1.0, 2.4)]
        p = S.rounded(p if s < 0 else p[::-1], .16, 1)
        m.add(flat(p, 1.2, .16).at((0, -.6, 0)), "jorange", part=name)
        m.add(drum(.42, 1.45, 10).at(rot=(0, 0, 90)), "jnavy", at=(s * .95, 0, -1.55), part=name)
        q = [(s * .42, 3.95), (s * .86, 2.7), (s * .7, 2.55), (s * .3, 3.75)]
        m.add(flat(q if s < 0 else q[::-1], .95, .08).at((0, -.475, 0)), "jdark", part=name)
    return m


if __name__ == "__main__":
    T.run("Jets")
