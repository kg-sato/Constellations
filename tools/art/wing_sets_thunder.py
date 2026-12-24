"""The set of the Thunderbolt Wings' film, "The duel" (docs/SET_FILMS.md section 6, src/client/Cine/SetsThunder.luau): a crooked spire of slate slabs
over a black storm sea, iron rods as tall as towers round it, and all the lightning of the film (its thunderheads are the films' own block clouds). Build it with
    "<blender.exe>" -b --factory-startup -t 4 -P tools/art/wing_sets_thunder.py -- [only=ThunderSpire,...] [views]
The set's 0, 0, 0 is the middle of the spire's top; the sea lies 300 studs under it."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import setkit as T  # noqa: E402

S = T.S
STONE = ((.34, .34, .66), (.70, .72, .94))
T.paint("slate", (58, 66, 108), (116, 130, 182), STONE)
T.paint("slate2", (44, 50, 88), (92, 104, 154), STONE)
T.paint("slate3", (84, 94, 140), (150, 164, 212), STONE)
T.paint("iron", (56, 62, 96), (140, 150, 192), STONE)
T.paint("iron2", (104, 112, 152), (206, 214, 240), STONE)
T.paint("copper", (150, 82, 66), (236, 156, 112), S.WARM)
T.paint("brine", (14, 40, 108), (46, 142, 208), STONE)
T.paint("spray", (150, 188, 238), (236, 248, 255), STONE)
T.paint("abyss", (10, 16, 48), (16, 28, 74), STONE)
T.paint("zap", (112, 206, 255), (54, 136, 250), ((.42, .56, .98), (.86, .94, 1)))
T.paint("zap2", (150, 226, 255), (84, 168, 255), ((.42, .56, .98), (.86, .94, 1)))
SEA = -300


def block(size, r, jag=0.0, seed=0, taper=(1, 1)):
    """a stone with its edges cut: 44 triangles that shade like a round one; jag = how far its corners stray, as a share of its size"""
    h, rng = np.array(size, float) / 2, random.Random(seed)
    r = min(r, .45 * h.min())
    v, of = [], {}
    for s in ((x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)):
        off = np.array([rng.uniform(-1, 1) * jag * h[i] * 2 for i in range(3)])
        for a in range(3):
            p = np.array([s[i] * (h[i] - (0 if i == a else r)) for i in range(3)])
            of[s, a] = len(v)
            v.append(p + off)
    f = []
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3

        def at(sa, sb, sc):
            s = [0, 0, 0]
            s[a], s[b], s[c] = sa, sb, sc
            return tuple(s)
        for sa in (-1, 1):
            f.append([of[at(sa, *q), a] for q in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            for sb in (-1, 1):
                f.append([of[at(sa, sb, -1), a], of[at(sa, sb, 1), a], of[at(sa, sb, 1), b], of[at(sa, sb, -1), b]])
    f += [[of[s, a] for a in range(3)] for s in {k[0] for k in of}]
    v = np.array(v)
    if taper != (1, 1):
        u = (v[:, 1] / h[1] + 1) / 2
        v[:, 0] *= 1 + (taper[0] - 1) * u
        v[:, 2] *= 1 + (taper[1] - 1) * u
    out = []
    for q in f:
        p = v[q]
        n = np.cross(p[1] - p[0], p[2] - p[0])
        out.append(q if n @ (p.mean(0) - v.mean(0)) > 0 else q[::-1])
    return S.Solid(v, out, 80)


def stick(a, b, wide, deep=None, over=.5, taper=1.0, jag=0.0, seed=0):
    """a bar from a to b as (solid, dict(at, rot)); it stands over both ends by `over` of its width, so that two of them close a corner"""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    n = np.linalg.norm(d)
    y = d / n
    x = np.cross(y, (0, 0, 1.0))
    x /= np.linalg.norm(x)
    s = block((wide, n + 2 * over * wide, deep or wide), min(wide, deep or wide) * .28, jag, seed, (taper, taper))
    return s, dict(at=(a + b) / 2, rot=np.stack([x, y, np.cross(x, y)], 1))


def post(w0, w1, h, cut=.3, r=.3):
    """an eight-sided post that stands on y = 0, w0 wide at its foot and w1 at its head, its rims cut: 60 triangles"""
    def ring(w, y):
        a, c = w / 2, w * cut
        return [(x, y, -z) for x, z in ((-a + c, -a), (a - c, -a), (a, -a + c), (a, a - c), (a - c, a), (-a + c, a), (-a, a - c), (-a, -a + c))]
    return S.loft([ring(w0 - 2 * r, 0), ring(w0, r), ring(w1, h - r), ring(w1 - 2 * r, h)], 50)


def bar(size):
    """a plain box, 12 triangles: for what glows, which has no shading"""
    x, y, z = np.array(size, float) / 2
    v = np.array([(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)])
    return S.Solid(v, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]], 30)


def bolt(m, pts, wide, no="", thin=.4, deep=.85, seed=0):
    """lightning as a thing one could hold: a chunky zigzag of azure stones, thick at its beginning and a point at its end, and through it runs a paler
    heart that stands out of them a little in front and behind (part GlowCore; the stones are the part Bolt, if there is a number)"""
    pts, n, rng = [np.array(p, float) for p in pts], len(pts) - 1, random.Random(seed)
    for i in range(n):
        a, d = pts[i], pts[i + 1] - pts[i]
        w = wide * (1 + (thin - 1) * i / max(n - 1, 1))
        k, end = 2 if np.linalg.norm(d) > 4.5 * w else 1, i == n - 1
        for j in range(k):
            g = w * rng.uniform(.92, 1.14)
            s, how = stick(a + d * (j / k), a + d * ((j + 1) / k), g, g * deep, .42 if k == 1 else .3, .3 if end and j == k - 1 else thin ** (.5 / n), .035, rng.random())
            m.add(s, ("zap", "zap2")[(i + j) % 2], part="Bolt%s" % no if no else "", **how)
        _, how = stick(a, a + d, 1)
        m.add(bar((w * .36, np.linalg.norm(d) * (.8 if end else 1) + w * .3, w * deep * 1.2)), "glow", part="GlowCore%s" % no, keep=True, at=a + d * (.4 if end else .5), rot=how["rot"])


def cells(outline, seeds, gap):
    """the outline cut into one stone a seed, with a gap between them"""
    def cut(poly, p, n):                                              # what lies on the side n of the line through p
        out = []
        for a, b in zip(poly, poly[1:] + poly[:1]):
            da, db = (np.array(a) - p) @ n, (np.array(b) - p) @ n
            if da >= 0:
                out.append(tuple(a))
            if da * db < 0:
                out.append(tuple(np.array(a) + (np.array(b) - np.array(a)) * da / (da - db)))
        return out
    for i, s in enumerate(seeds):
        s = np.array(s, float)
        poly = list(outline)
        for j, o in enumerate(seeds):
            if i != j:
                d = s - np.array(o, float)
                d /= np.linalg.norm(d)
                poly = cut(poly, (s + np.array(o, float)) / 2 + d * gap / 2, d)
        yield i, poly


# the spire's trunk: height, where its middle is, half its width and depth
TRUNK = [(0, 0, 0, 19, 17), (-10, 1, 0, 16.5, 15.5), (-26, 6, 1, 12, 12), (-52, 14, 3, 10.5, 11), (-84, 19, 5, 13.5, 13), (-125, 14, 3, 20, 19), (-170, 2, 0, 28, 27), (-222, -10, -4, 40, 38), (-275, -17, -6, 57, 54), (-320, -20, -7, 74, 70)]
TOP = [(-19, -10), (-11, -17), (1, -18), (15, -17), (21, -9), (23, 3), (17, 14), (5, 19), (-9, 19), (-19, 13), (-23, 2)]


def trunk(y):
    ys = [t[0] for t in TRUNK][::-1]
    return [float(np.interp(y, ys, [t[i] for t in TRUNK][::-1])) for i in range(1, 5)]


@T.model
def ThunderSpire():
    m, rng = T.Set("ThunderSpire", grow=2.3, reach=30), random.Random(4)
    # the top: ten slabs, and under their joints the light that runs through the rock
    seeds = [(-3, -4), (8, -9), (-13, -8), (12, 5), (1, 8), (-12, 6), (19, -3), (-2, -14), (7, 16), (-6, 16)]
    for i, p in cells(TOP, seeds, .75):
        top = 0 if i < 5 or i == 7 else (-.5, .7, 0, .5, .9)[i - 5]
        pts = S.rounded([(x, -z) for x, z in p], 1.1, 1)
        m.add(S.plate(pts, 8, .75, 1), ("slate", "slate3", "slate2")[i % 3], at=(0, top - 4, 0), rot=(-90, 0, 0))
    m.add(S.plate([(x * .95, -z * .95) for x, z in TOP], .8, .1, 1), "glow", at=(0, -1.25, 0), rot=(-90, 0, 0), part="GlowSeam", keep=True)
    # the teeth of the rim: splinters in groups, sharp at the top
    for x, z, h, w, lean in ((-22, 7, 20, 8, 12), (-23, -3, 11, 7, 12), (19, 11, 15, 8, 13), (13, 17, 9, 6, 8)):  # none behind him as the last picture sees him
        a = math.degrees(math.atan2(x, z))
        for i, (k, da, dl, dd) in enumerate(((1, 0, 0, 0), (.62, 17, 7, 1.5), (.42, -15, 12, 2.5)) if h > 9 else ((1, 0, 0, 0), (.6, 16, 9, 1))):
            t, r = math.radians(a + da), math.hypot(x, z) + dd
            m.add(block((w * (.5 + .5 * k), h * k + 7, w * .72 * (.5 + .5 * k)), .9, .05, int(h * 9 + i), (.3, .34)), "slate3" if h > 12 and i != 1 else "slate",
                  at=(math.sin(t) * r, h * k / 2 - 3, math.cos(t) * r), rot=S.turn(0, a + da * 1.4, 0) @ S.turn(lean + dl, 0, 0))
    # the trunk: a crooked pile of slabs with a glowing heart that shows in the joints between them
    y, k = -8.0, 0
    while y > SEA - 6:
        h = 11 + .1 * -y * rng.uniform(.75, 1.25)
        gap = .9 + .008 * -y
        mid = y - gap - h / 2
        cx, cz, a, b = trunk(mid)
        out = np.array((rng.uniform(-.14, .14) * a, 0, rng.uniform(-.14, .14) * b))
        tone = ("slate2", "slate", "slate2", "slate3")[k % 4]
        m.add(block((a * 1.86, h, b * 1.86), 1.6 + .01 * -y, .06, k, (.94, .94)), tone, at=np.array((cx, mid, cz)) + out, rot=(rng.uniform(-6, 6), k * 27 + rng.uniform(-14, 14), rng.uniform(-6, 6)))
        for j in range(3):                                            # splinters that lean on it, sharp at the top
            t = math.tau * (j / 3 + rng.uniform(-.12, .12)) + k * 1.1
            s = rng.uniform(.7, 1.15)
            m.add(block((a * s, h * rng.uniform(1.1, 2.0), b * .7), 1.4 + .009 * -y, .07, 40 + 9 * k + j, (.62, .55)), ("slate", "slate2", "slate3")[(j + k) % 3],
                  at=(cx + math.sin(t) * a * .86, mid + h * rng.uniform(-.1, .3), cz + math.cos(t) * b * .86), rot=S.turn(0, math.degrees(t), 0) @ S.turn(rng.uniform(4, 15), 0, rng.uniform(-9, 9)))
        cx, cz, a, b = trunk(y - gap / 2)
        m.add(block((a * 1.42, gap + 4, b * 1.42), .4), "glow", at=(cx, y - gap / 2, cz), part="GlowHeart%d" % min(1 + int(-y / 62), 4), keep=True)
        y, k = mid - h / 2, k + 1
    for i in range(7):                                                # and the rocks it stands among
        t = math.tau * (i + rng.uniform(-.2, .2)) / 7
        L, w = rng.uniform(60, 130), rng.uniform(22, 34)
        m.add(block((w, L, w * .8), 3.5, .06, 70 + i, (.34, .4)), ("slate2", "slate")[i % 2], at=(-18 + math.sin(t) * rng.uniform(76, 104), SEA + L * .22, -7 + math.cos(t) * rng.uniform(72, 98)), rot=S.turn(0, math.degrees(t), 0) @ S.turn(rng.uniform(6, 20), 0, rng.uniform(-8, 8)))
    # splinters that stand off under the top, like the claws of a hand that holds it
    for a, yy, L, w in ((-70, -20, 26, 7), (35, -27, 30, 7.5), (120, -22, 24, 7), (195, -30, 32, 8), (-20, -40, 24, 6), (250, -52, 26, 7), (80, -66, 28, 8)):
        cx, cz, ha, hb = trunk(yy)
        t = math.radians(a)
        m.add(block((w, L, w * .75), 1, .05, a, (.3, .4)), "slate" if a % 2 else "slate3", at=(cx + math.sin(t) * (ha + 3.5), yy, cz + math.cos(t) * (hb + 3.5)), rot=S.turn(0, a, 0) @ S.turn(20, 0, 0))
    # the sea breaks on its foot
    for i in range(17):
        t = math.tau * i / 17 + rng.uniform(-.1, .1)
        s = rng.uniform(9, 19)
        m.add(block((s * 1.5, s, s), s * .3, .05, i), "spray", at=(-18 + math.sin(t) * 92, SEA + rng.uniform(-4, 5), -7 + math.cos(t) * 86), rot=(rng.uniform(-20, 20), math.degrees(t) + 90, rng.uniform(-20, 20)))
    return m


@T.model
def ThunderLedge():
    """the stone that breaks away under him; 0, 0, 0 = the middle of its root, at the height of the spire's top"""
    m = T.Set("ThunderLedge", grow=5)
    rows = [((-6.6, .5), (.2, .6), (.6, -8), (-6.2, -8.6)), ((.9, .6), (6.8, .4), (6.6, -7.4), (1.3, -8)), ((-6.1, -9.3), (.7, -8.7), (.2, -17.5), (-4.6, -15.6)), ((1.3, -8.7), (6.5, -8.1), (4.9, -15), (.9, -17.2))]
    for i, p in enumerate(rows):
        m.add(S.plate(S.rounded([(x, -z) for x, z in p], .9, 1), 5 if i > 1 else 7, .7, 1), ("slate3", "slate", "slate", "slate3")[i], at=(0, -2.5 if i > 1 else -3.5, 0), rot=(-90, 0, 0))
    m.add(S.plate([(-5.8, .2), (5.9, .2), (5.6, 8), (4, 14.4), (0, 16.4), (-4, 14.8), (-5.4, 8)], .8, .1, 1), "glow", at=(0, -1.25, 0), rot=(-90, 0, 0), part="GlowSeam", keep=True)
    m.add(block((11, 8, 10), 1.4, .06, 3, (1, 1)), "slate2", at=(0, -8, -4), rot=(14, 4, 0))
    m.add(block((7, 6, 8), 1.2, .06, 5), "slate", at=(.6, -7, -10), rot=(22, -8, 3))
    return m


@T.model
def ThunderPike():
    """the short rod on the spire's top: 0, 0, 0 = its foot"""
    m = T.Set("ThunderPike", grow=6)
    m.add(block((3.6, 1.6, 3.6), .35), "iron", at=(0, .7, 0))
    m.add(S.prism(1.7, 13, 1.7, .45, .12, .72), "iron", at=(0, 7.5, 0))
    for y, w in ((2.4, 2.5), (6.4, 2.2), (10.6, 2.0)):
        m.add(S.prism(w, .9, w, .55, .14), "iron2", at=(0, y, 0))
    for i in range(3):
        m.add(S.prism(2.3 - .2 * i, .55, 2.3 - .2 * i, .6, .16), "copper", at=(0, 12.2 + .85 * i, 0))
    m.add(block((1.0, 2.4, 1.0), .25, taper=(.55, .55)), "glow", at=(0, 15.6, 0), part="GlowTip")
    return m


@T.model
def ThunderRod():
    """an iron rod like a tower, 440 long: 0, 0, 0 = the top of its blunt head, where he can stand; a bar under it to hang from"""
    m = T.Set("ThunderRod", grow=1, least=0)
    m.add(post(6.6, 5.6, 2.6, .28, .5), "iron2", at=(0, -2.6, 0))
    m.add(post(4.8, 4.8, 1.8), "glow", at=(0, -4, 0), part="GlowRing", keep=True)
    m.add(post(4.6, 4.0, 11), "iron", at=(0, -14.4, 0))
    for i in range(4):
        m.add(post(6.2 + .3 * i, 6.2 + .3 * i, 1.15, .28, .35), "copper", at=(0, -5.8 - 1.7 * i, 0))
    m.add(block((23, 1.8, 1.8), .4), "iron2", at=(0, -14.4, 0))
    for s in (-1, 1):
        m.add(block((3, 3, 3), .7), "iron", at=(s * 11.6, -14.4, 0))
        b, how = stick((s * 2.4, -23, 0), (s * 8.4, -14.8, 0), 1.3)
        m.add(b, "iron", **how)
    y, w = -13.0, 5.6
    for i in range(5):
        h = 52 + 18 * i
        m.add(post(w * 1.27, w, h, .29, .3), "iron", at=(0, y - h, 0))
        y, w = y - h, w * 1.27
        m.add(post(w * 1.5, w * 1.36, w * .6, .29, w * .07), "iron2", at=(0, y - w * .3, 0))
        m.add(post(w * 1.26, w * 1.26, 1.8, .29, .2), "glow", at=(0, y - w * .3 - 1.7, 0), part="GlowRing", keep=True)
    return m


def fall(seed, side):
    """the corners of a bolt that falls from (0, 150) to (0, -150): long strokes down and short ones back, small ones at its foot and ever wider ones above,
    so that it is jagged from near too"""
    rng, pts, y, step = random.Random(seed), [(0, -150)], -150.0, 6.6
    while y < 112:
        y += step * rng.uniform(.92, 1.08)
        pts.append((side * .36 * step * rng.uniform(.85, 1.15), y))
        y -= .2 * step
        pts.append((-side * .3 * step * rng.uniform(.8, 1.15), y))
        step = min(step * 1.22, 48)
    return ([*pts, (0, 150)])[::-1]


def arm(p, side, L):
    """a small arm that leaves a corner: down and out, a little back, down and out"""
    return [p, (p[0] + side * .55 * L, p[1] - .75 * L), (p[0] + side * .3 * L, p[1] - .72 * L), (p[0] + side * .8 * L, p[1] - 1.7 * L)]


def strike(i):
    def build():
        m, side = T.Set("ThunderBolt%d" % i, grow=1), 1 if i == 1 else -1
        main = fall(i, side)
        bolt(m, [(x, y, 0) for x, y in main], 6.4, thin=.26, seed=i)
        for j, k in enumerate((-3, -6, -9, -14, -19)):                # arms leave corners, and outwards
            (x, y), far = main[k], (main[k][1] + 150) / 300
            bolt(m, [(a, b, 0) for a, b in arm((x, y), 1 if x > 0 else -1, 3.4 + 30 * far)], .9 + 3 * far, thin=.5, seed=10 * i + j)
        return m
    build.__name__ = "ThunderBolt%d" % i
    return T.model(build)


for _i in (1, 2):
    strike(_i)


@T.model
def ThunderSpear():
    """the bolt he catches: 0, 0, 0 = where he holds it, its point down"""
    m = T.Set("ThunderSpear", grow=1)
    bolt(m, [(1.5, 8.4, 0), (-1.0, 3.0, 0), (1.3, 4.3, 0), (-1.2, -2.9, 0), (1.2, -1.6, 0), (0, -8.8, 0)], 1.35, thin=.72)
    bolt(m, [(-1.0, 3.0, 0), (-2.6, 1.2, 0), (-1.9, 1.2, 0), (-3.1, -.8, 0)], .55, thin=.6, seed=3)
    bolt(m, [(1.2, -1.6, 0), (2.5, -3.2, 0), (2.0, -3.2, 0), (2.9, -5.0, 0)], .5, thin=.6, seed=4)
    return m


DASH = [(0, 0, 0), (-9, 5, -24), (7, -4, -33), (-7, 6, -62), (8, -3, -71), (0, 0, -100)]      # SetsThunder.luau flies him along the same corners


@T.model
def ThunderDash():
    """the way he goes when he is lightning himself, 100 long, from 0, 0, 0 to -Z: one part a stroke, so that it grows behind him"""
    m = T.Set("ThunderDash", grow=1)
    for i, (a, b) in enumerate(zip(DASH, DASH[1:])):
        bolt(m, [a, b], 1.6, str(i + 1), seed=i)
    return m


@T.model
def ThunderSpark():
    """what is left of the lightning, as big as a fist: a prickly little star"""
    m = T.Set("ThunderSpark", grow=1)
    m.add(block((.8, .8, .8), .2), "glow", part="GlowCore", keep=True, rot=(0, 20, 45))
    for i in range(7):
        a = math.tau * i / 7 + .2
        d = np.array((math.cos(a), math.sin(a), .35 * (-1) ** i))
        s, how = stick(d * .3, d * (1.15 if i % 2 else .85), .36, .36, 0, .3)
        m.add(s, "zap2" if i % 2 else "zap", **how)
    return m


# the blades of the Thunderbolt Wings (tools/art/motif_wings.py): root, tip, and where the light in them turns
BLADES = [((3.6, 3.4), (8.9, 7.0)), ((3.6, 3.05), (9.3, 4.7)), ((3.3, 2.65), (8.7, 2.4)), ((3.0, 2.3), (7.3, .2)), ((2.7, 2.0), (5.5, -1.5)), ((1.9, 1.62), (3.84, -1.82)), ((2.2, -1.35), (6.2, -1.7)), ((2.0, -1.65), (5.3, -3.6)), ((1.75, -1.85), (3.4, -4.5))]


@T.model
def ThunderSkyWing():
    """his right wing written into the sky by lightning, 330 studs long; 0, 0, 0 = his shoulder. Bolt1 .. 3 and GlowCore1 .. 3 = the arm, the great
    blades, the lower ones: they strike one after the other"""
    m, k = T.Set("ThunderSkyWing", grow=1), 35.0
    bolt(m, [(x * k, y * k, 0) for x, y in ((.35, -.2), (1.7, 2.1), (2.1, 1.5), (3.5, 3.9), (4.0, 3.3), (8.9, 7.4))], 24, "1", thin=.45)
    for i in (1, 2, 3, 4, 5, 7):
        a, b = np.array(BLADES[i][0]), np.array(BLADES[i][1])
        d = b - a
        n = np.array((-d[1], d[0])) / np.linalg.norm(d) * (1 if i % 2 else -1)
        bolt(m, [(x * k, y * k, 0) for x, y in (a, a + d * .52 + n * .3, a + d * .44 - n * .24, b)], 18 if i < 4 else 14, "2" if i < 4 else "3", thin=.4, seed=i)
    return m


@T.model
def ThunderSea():
    """a piece of the storm sea, 640 x 640: steep crooked waves that lean the way the wind goes (-Z), torn white where they are highest; those called Swell
    rise while the others fall"""
    m, rng = T.Set("ThunderSea", loose=True, grow=1, least=0, reach=40), random.Random(11)
    wide, n = 640, 7
    m.add(block((wide + 20, 12, wide + 20), 3), "abyss", at=(0, -36, 0))
    for i in range(n * n):
        x, z = ((i % n + .5 + rng.uniform(-.3, .3) + (.5 if (i // n) % 2 else 0)) / n - .5) * wide, ((i // n + .5 + rng.uniform(-.28, .28)) / n - .5) * wide
        part = "Swell" if (i + i // n) % 2 else ""
        L, h, d, yaw, lean = rng.uniform(114, 185), rng.uniform(36, 52) if rng.random() < .5 else rng.uniform(60, 88), rng.uniform(96, 126), rng.uniform(-26, 26), rng.uniform(-24, -12)
        R = S.turn(0, yaw, 0) @ S.turn(lean, 0, rng.uniform(-7, 7))
        at = np.array((x, -40, z))
        m.add(block((L, h, d), 6, .06, i, (.3, .12)), "brine", at=at + R @ (0, h / 2, 0), rot=R, part=part)
        if h > 58:                                                    # the crest breaks: a torn white line
            for k in range(2):
                q = rng.uniform(.17, .25) * L
                m.add(block((q, 6, 9), 2, .1, i + 7 * k), "spray", at=at + R @ ((k - .5) * L * .19 + rng.uniform(-3, 3), h * rng.uniform(.95, 1.0), rng.uniform(-3, 1)), rot=R @ S.turn(0, rng.uniform(-14, 14), rng.uniform(-9, 9)), part=part)
    return m


if __name__ == "__main__":
    T.run("Thunder")
