"""wing_sets_jets (2026-12-23): the set of the Aero Jet film, "The launch" (docs/SET_FILMS.md, Cine/SetsJets.luau): a flight deck over the clouds, its
round turntable with three rings of lamps, four robot arms in pieces, blast shield, sled, tower, wind sock, toy jet, cone.
The deck's 0, 0, 0 is the middle of the turntable, the runway goes to -Z. Joints: every piece of an arm turns about its own 0, 0, 0 and reaches to -Z
(upper arm UPPER studs, forearm FORE, the gripper's grasp GRASP); the base's shoulder is SHOULDER studs over the deck.
    "<blender.exe>" -b --factory-startup -t 4 -P tools/art/wing_sets_jets.py -- [only=JetsDeck] [views]"""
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
T.paint("jblue", (70, 112, 204), (118, 168, 244), S.SEA)


def box(w, d, h, r=.16):
    """a slab w (x) by d (z), h high, its foot at 0: 28 triangles"""
    return S.plate([(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)], h, r, 1).at((0, h / 2, 0), (-90, 0, 0))


def flat(pts, h, r=.16, steps=1):
    """an outline (x, forward) as a slab, its foot at 0"""
    return S.plate(pts, h, r, steps).at((0, h / 2, 0), (-90, 0, 0))


def grown(pts, d):
    """an outline (counter-clockwise) moved outward by d"""
    out, n = [], len(pts)
    for i, p in enumerate(pts):
        a, b = pts[i - 1], pts[(i + 1) % n]
        u, v = (p[0] - a[0], p[1] - a[1]), (b[0] - p[0], b[1] - p[1])
        lu, lv = math.hypot(*u), math.hypot(*v)
        nu, nv = (u[1] / lu, -u[0] / lu), (v[1] / lv, -v[0] / lv)
        k = d / (1 + nu[0] * nv[0] + nu[1] * nv[1])
        out.append((p[0] + (nu[0] + nv[0]) * k, p[1] + (nu[1] + nv[1]) * k))
    return out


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


OUT = [(-22, -34), (22, -34), (22, 206), (-22, 206), (-22, 150), (-54, 122), (-54, 48), (-22, 20)]


@T.model
def JetsDeck():
    m = T.Set("JetsDeck", grow=1.9, reach=24)
    o = S.rounded(OUT, 5, 2)
    m.add(flat(o, 3, .5), "jnavy", at=(0, -3.4, 0))                      # its top is what shows between the plates
    m.add(flat(S.rounded(grown(OUT, 1.1), 6, 2), 2.2, .6, 2), "jwhite", at=(0, -3.0, 0))
    m.add(flat(S.rounded(grown(OUT, 1.7), 6, 2), 1.5, .5, 2), "jorange", at=(0, -4.6, 0))
    m.add(flat(S.rounded(grown(OUT, -1.5), 6, 2), 3.4, .6), "jwhite", at=(0, -7.4, 0))
    m.add(flat(S.rounded(grown(OUT, -5), 6, 2), 4, 1.2), "jsteel", at=(0, -11, 0))
    for x, z in ((-13, 14), (13, 14), (-13, -92), (13, -92), (-13, -186), (13, -186), (-40, -86)):    # what holds it up
        m.add(S.lathe([(0, -17), (3.6, -17), (4.6, -15.6), (4.2, -12.6), (5.4, -9.6), (0, -9.6)], 14), "jnavy", at=(x, 0, z))
        m.add(S.lathe([(4.65, -15.9), (4.95, -15.5), (4.75, -14.2), (4.3, -14.2)], 14), "jorange", at=(x, 0, z))
        m.add(S.ball((5.6, 2.2, 5.6), 10, 4), "glow", at=(x, -17, z), part="GlowPod")
    for i in range(11):                                                 # small windows along the hull
        for s in (-1, 1):
            z = -30 - 16 * i if s > 0 or not 40 < 30 + 16 * i < 130 else None
            if z:
                m.add(S.plate([(-1.7, -.65), (1.7, -.65), (1.7, .65), (-1.7, .65)], .6, .2, 1), "glow", at=(s * 20.6, -5.7, z), rot=(0, 90, 0), part="GlowPort")
    # the plates of the runway: white, an orange line, cream at the edge
    rows = 8
    for i in range(rows):
        a = 18.4 + (206 - 18.4 - .8) * i / rows
        d = (206 - 18.4 - .8) / rows - .45
        z = -(a + d / 2)
        for s in (-1, 1):
            last = i == rows - 1
            for j, (x0, x1) in enumerate(((1.75, 7.9), (8.3, 14.5))):
                if last:                                                # the end of the runway: bars
                    for q in range(2):
                        w = (x1 - x0 - .4) / 2
                        m.add(box(w, d, 1), "jorange" if (j * 2 + q) % 2 == 0 else "jwhite", at=(s * (x0 + w / 2 + q * (w + .4)), -1, z))
                else:
                    m.add(box(x1 - x0, d, 1), "jwhite" if (i + j) % 2 else "jcream", at=(s * (x0 + x1) / 2, -1, z))
            m.add(box(2, d, 1.06), "jorange", at=(s * 15.95, -1, z))
            m.add(box(3.9, d, 1), "jcream" if (i + 1) % 2 else "jwhite", at=(s * 19.35, -1, z))
    for i in range(5):                                                  # arrows down the runway
        f = 34 + 31 * i
        for s in (-1, 1):
            p = [(s * 2.2, f + 9), (s * 2.2, f + 4.4), (s * 11.6, f - 2.4), (s * 11.6, f + 2.2)]
            m.add(flat(p if s < 0 else p[::-1], .7, .1), "jorange", at=(0, -.55, 0))
    m.add(box(2.7, 188, 1.1), "jsteel", at=(0, -1, -112.2))             # the catapult's rail and its slot
    m.add(box(1.0, 187.6, .5, .1), "jdark", at=(0, -.33, -112.2))
    # the square round the turntable, in two halves, and the ring in it
    arc = [(-17.5 * math.sin(math.radians(t)), 17.5 * math.cos(math.radians(t))) for t in range(1, 180, 11)]
    half = [(-.2, 18.1), (-21.3, 18.1), (-21.3, -18.1), (-.2, -18.1)] + [(min(x, -.2), y) for x, y in arc[::-1]]
    for s in (1, -1):
        h = flat(half, 1)
        m.add(h if s > 0 else h.mirror(), "jwhite", at=(0, -1, 0))
    m.add(S.hoop([(15.15, -.6), (17.3, -.6), (17.3, .02), (17.1, .2), (15.35, .2), (15.15, .02)], 40).at(rot=(-90, 0, 0)), "jorange")
    for x in (-18, 18):                                                 # behind it, at both sides of the shield's bed
        m.add(box(6.6, 14.4, 1), "jcream", at=(x, -1, 25.8))
    m.add(box(28.4, 1.6, 1.05), "jorange", at=(0, -1, 32.6))
    for x in (-14, 14):
        m.add(box(.8, 12.4, 1.05), "jorange", at=(x, -1, 25.4))
    # the apron at the left for the parked jets
    for i in range(3):
        z = -61 - 25 * i
        m.add(box(14.4, 24.4, 1), "jcream" if i % 2 else "jwhite", at=(-30, -1, z))
        m.add(box(14.4, 24.4, 1), "jwhite" if i % 2 else "jcream", at=(-44.9, -1, z))
        m.add(box(1, 15, .7, .1), "jorange", at=(-38, -.55, z), rot=(0, 52, 0))
    for p in ([(-22.6, 23.6), (-22.6, 47.8), (-51.4, 47.8)], [(-22.6, 146.4), (-51.4, 122.4), (-22.6, 122.4)]):       # its two slanted corners
        m.add(flat(p, 1), "jorange", at=(0, -1, 0))
    # the bridge to the tower
    m.add(box(26, 9, 1.6, .3), "jwhite", at=(33, -2, -127))
    for z in (-131.2, -122.8):
        m.add(box(26, .9, 1.5, .25), "jorange", at=(33, -.6, z))
    # lamps down both sides, ten groups
    for i in range(20):
        z = -(23 + 9.4 * i)
        for x in (-19.4, 19.4):
            m.add(box(1.9, 1.9, .55), "jnavy", at=(x, -.1, z))
            m.add(box(1.25, 1.25, .6, .22), "glow", at=(x, .4, z), part=f"GlowRun{i // 2 + 1}")
    return m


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
def JetsSled():
    m = T.Set("JetsSled", least=500, reach=8)
    m.add(S.rbox((3.4, .8, 3), .26), "jorange", at=(0, .62, .3))
    m.add(S.rbox((3.0, 1.9, .9), .3), "jnavy", at=(0, 1.2, 1.3), rot=(24, 0, 0))
    m.add(S.rbox((1, 1, 1.6), .2), "jdark", at=(0, .2, 0))
    m.add(S.rbox((2.2, .4, .4), .16), "glow", at=(0, 1.0, -1.2), part="Glow")
    return m


@T.model
def JetsShield():
    """lies along +Z from its hinge, 0, 0, 0; its face looks up"""
    m = T.Set("JetsShield", reach=16)
    m.add(box(26.6, 12, .8), "jnavy", at=(0, -1.1, 6))
    for i in range(3):
        x = -8.8 + 8.8 * i
        m.add(box(8.3, 11.4, .8, .2), "jwhite", at=(x, -.62, 6))
        for j in range(2):
            f = -4.4 - 4.6 * j
            for s in (-1, 1):
                p = [(s * .3, f + 1.6), (s * .3, f - .3), (s * 3.6, f - 2.2), (s * 3.6, f - .3)]
                m.add(flat(p if s < 0 else p[::-1], .5, .1), "jorange", at=(x, -.1, 0))
    for x in (-13.2, 13.2):
        m.add(S.rbox((1, 1.5, 12.4), .3), "jorange", at=(x, -.5, 6))
    m.add(S.rbox((27.4, 1.5, 1.1), .3), "jorange", at=(0, -.5, 12))
    for x in (-8.8, 0, 8.8):
        m.add(drum(.75, 3, 12), "jsteel", at=(x, -.7, .1))
    m.add(S.rbox((25, .5, .5), .2), "glow", at=(0, .02, .95), part="Glow")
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


@T.model
def JetsTower():
    m = T.Set("JetsTower", loose=False, reach=20)
    m.add(S.lathe([(0, -60), (7.4, -60), (6.2, -30), (5.2, -4), (4.6, 26), (0, 26)], 20), "jwhite")
    for h, r in ((-8, 5.6), (10, 5.15), (20, 4.95)):
        m.add(S.lathe([(0, h), (r + .2, h), (r + .35, h + .4), (r + .25, h + 2.6), (r, h + 3), (0, h + 3)], 20), "jorange")
    m.add(S.lathe([(0, 24), (4.8, 24), (7.2, 28), (11, 31), (11.6, 32), (11.6, 33.6), (11.2, 34), (0, 34)], 24), "jwhite")
    m.add(S.lathe([(0, 32.1), (11.95, 32.1), (12.05, 32.5), (12.05, 33.1), (11.95, 33.5), (0, 33.5)], 24), "jorange")
    m.add(S.lathe([(0, 33.8), (9.2, 33.8), (10.4, 40.6), (0, 40.6)], 24), "jnavy")
    for i in range(12):                                                 # the windows lean outward
        t = 30 * i + 15
        x, z = math.sin(math.radians(t)), math.cos(math.radians(t))
        m.add(S.plate([(-2.15, -2.3), (2.15, -2.3), (2.15, 2.3), (-2.15, 2.3)], .7, .24, 1), "glow", at=(9.82 * x, 37.2, 9.82 * z), rot=S.turn(0, t, 0) @ S.turn(10, 0, 0), part="GlowWin")
    m.add(S.lathe([(0, 40.4), (11.9, 40.4), (12.3, 41), (12.1, 42), (9, 43.8), (4, 45), (0, 45)], 24), "jorange")
    m.add(S.lathe([(0, 44.8), (4.4, 44.8), (4.2, 46.4), (0, 46.4)], 16), "jwhite")
    m.add(S.tube([(5.6, 43.4, 3), (5.6, 58, 3)], [.42, .3], 8, up=(0, 0, 1)), "jwhite")
    m.add(S.ball((1.9, 1.9, 1.9), 8, 5), "glow", at=(5.6, 58.6, 3), part="GlowTop")
    m.add(S.tube([(0, 46, 0), (0, 49, 0)], [.8, .7], 10, up=(0, 0, 1)), "jnavy", part="Dish")                              # turns about the tower's axis
    m.add(S.rbox((9.6, 3.4, 1.0), .4).bent(lambda v: v + [0, 0, 1] * (v[:, :1] ** 2) * -.05), "jwhite", at=(0, 50.4, -.5), rot=(12, 0, 0), part="Dish")
    m.add(S.rbox((.6, .6, 3), .2), "jorange", at=(0, 50.4, -2.6), part="Dish")
    return m


@T.model
def JetsSock():
    """0, 0, 0 = the head of the pole. S1 to S5: the pieces of the sock, each hangs on its own front ring, 0, 0, 0, and goes 3.1 studs to +Z"""
    m = T.Set("JetsSock", loose=True, grow=1.8, least=200, reach=6)
    m.add(S.tube([(0, -17, 0), (0, -8, 0), (0, .8, 0)], [.5, .42, .36], 10, up=(0, 0, 1)), "jwhite", part="Pole")
    m.add(S.lathe([(0, -17.4), (1.7, -17.4), (1.7, -16.7), (1.3, -16.3), (0, -16.3)], 12), "jnavy", part="Pole")
    m.add(S.ball((1.1, 1.1, 1.1), 8, 5), "jorange", at=(0, 1.2, 0), part="Pole")
    rs = [2.15, 1.95, 1.7, 1.45, 1.2, .95]
    for i in range(5):
        a, b = rs[i], rs[i + 1]
        loop = [(a - .3, 0), (a, 0), (b + .1, 3.25), (b - .2, 3.25)]
        m.add(S.hoop(loop, 14, 50), "jwhite" if i % 2 else "jorange", part=f"S{i + 1}")
    return m


@T.model
def JetsPlane():
    """a toy jet; stands on y = 0, its nose to -Z"""
    m = T.Set("JetsPlane", grow=1.7, reach=10)
    y = 2.9
    m.add(S.tube([(0, y - .1, -5.4), (0, y, -4.2), (0, y + .2, -2), (0, y + .3, 1), (0, y + .3, 4), (0, y + .3, 5.6)], [1.05, 1.45, 1.8, 1.85, 1.55, 1.2], 12, .94, 60, (0, 1, 0), power=2.6), "jwhite")
    m.add(S.tube([(0, y - .3, -7.4), (0, y - .22, -6.6), (0, y - .1, -5.3)], [.25, .75, 1.12], 12, .94, 60, (0, 1, 0), power=2.4), "jorange")
    m.add(S.ball((2.3, 2.2, 4.2), 10, 6, 2.4), "jblue", at=(0, y + 1.5, -2.2))
    m.add(S.tube([(0, y + .3, 1.6), (0, y + .3, 2.8)], [1.95, 1.86], 12, .96, 60, (0, 1, 0), power=2.6), "jorange")
    for s in (-1, 1):
        w = flat(S.rounded([(-1, 1.4), (-6.8, -2.0), (-6.8, -4.0), (-1, -3.6)], .5, 1), .62, .24)
        m.add(w if s < 0 else w.mirror(), "jwhite", at=(0, y - .5, 0))
        t = flat(S.rounded([(-5.4, -1.0), (-7.4, -2.2), (-7.4, -4.3), (-5.4, -4.1)], .4, 1), .72, .26)
        m.add(t if s < 0 else t.mirror(), "jorange", at=(0, y - .55, 0))
        k = flat(S.rounded([(-.8, -3.6), (-3.4, -5.2), (-3.4, -6.4), (-.8, -6.2)], .3, 1), .5, .2)
        m.add(k if s < 0 else k.mirror(), "jorange", at=(0, y + .5, 0))
        m.add(S.lathe([(0, -1.9), (.7, -1.9), (.95, -1.5), (.95, 1.2), (.75, 1.6), (.5, 1.6), (.5, 1.1), (0, 1.1)], 12).at(rot=(90, 0, 0)), "jnavy", at=(s * 2.5, y - 1.0, 1.4))
        m.add(drum(.72, .6, 10), "jdark", at=(s * 1.7, .72, 1.6))
        m.add(S.rbox((.34, 1.8, .4), .1), "jsteel", at=(s * 1.3, 1.6, 1.6))
    m.add(drum(.6, .5, 10), "jdark", at=(0, .6, -3.8))
    m.add(S.rbox((.34, 1.8, .4), .1), "jsteel", at=(0, 1.5, -3.6))
    m.add(S.plate(S.rounded([(-2.2, 0), (1.9, 0), (3.1, 3.3), (1.1, 3.3)], .4, 1), .55, .22, 1).at(rot=(0, -90, 0)), "jorange", at=(0, y + 1.4, 3.4))
    return m


@T.model
def JetsCone():
    m = T.Set("JetsCone", least=300, reach=4)
    m.add(box(1.9, 1.9, .3, .12), "jorange")
    m.add(S.lathe([(0, .2), (.72, .2), (.5, 1.15), (0, 1.15)], 10), "jorange")
    m.add(S.lathe([(0, 1.1), (.56, 1.1), (.42, 1.75), (0, 1.75)], 10), "jwhite")
    m.add(S.lathe([(0, 1.7), (.4, 1.7), (.2, 2.6), (0, 2.68)], 10), "jorange")
    return m


if __name__ == "__main__":
    T.run("Jets")
