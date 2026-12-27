"""What the creatures of the World Tree share: leaves with veins of light, blossoms, drops of sap, roots, tree crowns and star signs.
Use: from beasts import _s14_tree as Y
    green, veins = Y.leaf(root, way, up, long, wide, LEAF)              one broad leaf with a folded middle and a toothed edge; veins for a glow part
    petals, heart = Y.blossom(at, look, r, PETAL, HEART)                an open flower of five petals
    Y.drop(at, r, long)                                                 a drop of sap that hangs from `at` -> shape
    wood = Y.root(path, radii, BARK)                                    a gnarled root or branch: a twisted, ridged body
    crown = Y.crown(at, r, LEAF, seed)                                  a clump of leaves cut in planes
    glow = Y.sign("leaf", at, look, up, size, LIGHT)                    a star sign of light that stands free before a surface (names: SIGNS)
    glow = Y.sign("star", at, look, up, size, LIGHT, on=skin)           the same, laid on a skin; look = out of the skin
    stone, glow = Y.stele(at, look, size, "moon", ROCK, LIGHT)          a floating stone with a star sign
Signs come from SIGNS only: our star signs from _gear and the signs of the tree below. No letters of any real alphabet (docs/CREATURE_BRIEF.md, last section).
    python tools/art/turn.py tools/art/beasts/_s14_tree.py              checks that every shape is closed"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import beast_facets as F  # noqa: E402
import _gear as G  # noqa: E402
import _hair as H  # noqa: E402
from mathutils import Vector  # noqa: E402

A, unit = np.array, H.unit
LEAF = [(0, (24, 84, 52)), (.45, (58, 160, 70)), (1, (168, 230, 96))]
MOSS = [(0, (40, 92, 52)), (.5, (96, 158, 62)), (1, (184, 220, 96))]
BARK = [(0, (62, 38, 34)), (.5, (122, 78, 54)), (1, (190, 138, 92))]
# star signs as lines through points, -.4 to .4 across, -.5 to .5 up: those of all creatures, and the signs of the tree
SIGNS = {**G.SIGNS,
         "leaf": [[(0, .5), (.25, .14), (.21, -.16), (0, -.34), (-.21, -.16), (-.25, .14), (0, .5)], [(0, .22), (.01, -.14), (0, -.34), (.09, -.5)]],
         "acorn": [[(-.30, .10), (-.20, .32), (.20, .32), (.30, .10), (-.30, .10)], [(-.22, .10), (-.18, -.24), (0, -.5), (.18, -.24), (.22, .10)], [(0, .32), (.09, .5)]],
         "branch": [[(-.04, -.5), (.03, -.28), (.02, -.02), (0, .12)], [(.03, -.24), (-.20, -.26), (-.40, -.02), (-.14, -.04), (.03, -.24)], [(.02, -.10), (.24, -.14), (.42, .12), (.16, .10), (.02, -.10)],
                    [(0, .10), (-.13, .28), (0, .5), (.13, .28), (0, .10)]],
         "spiral": [[(math.sin(q) * r, math.cos(q) * r) for q, r in zip(np.radians(np.linspace(0, 620, 15)), np.linspace(.05, .44, 15))]],
         "ripple": [[(-.40, .02), (-.24, -.30), (0, -.42), (.24, -.30), (.40, .02)], [(-.21, .06), (0, -.14), (.21, .06)], [(0, .5), (.11, .30), (0, .16), (-.11, .30), (0, .5)]]}

def shade(top, main, low, up=.8, down=.8):
    """a colour function: lighter where it looks up, darker where it turns under"""
    return lambda c, n: F.mix(F.mix(main, top, np.clip(n[:, 2], 0, 1) * up), low, np.clip(-n[:, 2] + .05, 0, 1) * down)


def leaf(root, way, up, long, wide, colours=LEAF, fold=.22, curl=.12, thick=.05, teeth=.12, veins=3, vein=.05, rows=7, shape=(.10, .62, .96, 1.0, .82, .50, .0), stem=0.0, tone=1.0):
    """-> (the leaf, its veins). way = from the root to the tip, up = where its upper side looks, fold = how far its halves rise, curl = the tip bends down (+) or up,
    teeth = notches in its edge, stem = a stalk of this length before the root"""
    way, up = unit(way), A(up, float)
    up = unit(up - way * (up @ way))
    side = np.cross(way, up)
    root = A(root, float)
    s = np.linspace(0, 1, rows)
    w = np.interp(s, np.linspace(0, 1, len(shape)), shape) * wide
    mid = root + np.outer(s, way) * long - np.outer(s ** 2, up) * curl * long
    top, low = [], []
    us = (-1, -.5, 0, .5, 1)
    for i in range(rows - 1):
        n = up + way * 2 * curl * s[i]
        t = teeth * wide * (1 if i % 2 else -.35) if 0 < i else 0
        ring = [mid[i] + side * u * (w[i] + t * (abs(u) == 1)) + n * abs(u) ** 1.4 * fold * w[i] - way * (abs(u) == 1) * t * 1.2 for u in us]
        top.append([p + n * thick * (.4 if abs(u) == 1 else 1) for p, u in zip(ring, us)])
        low.append([p - n * thick * (.4 if abs(u) == 1 else 1) for p, u in zip(ring, us)])
    v = [p for a, b in zip(top, low) for p in a + b[::-1]] + [mid[-1]]
    f, k = [], 10
    for i in range(rows - 2):
        for j in range(k):
            a, b, c, d = i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j
            f += [(a, b, c), (a, c, d)] if j < 2 or 5 <= j < 7 else [(a, b, d), (b, c, d)]
    e = (rows - 2) * k
    f += [(e + j, e + (j + 1) % k, len(v) - 1) for j in range(k)] + [(0, k - 1 - j, k - 2 - j) for j in range(k - 2)]
    q = F.bare([F.closed(v, f)])
    far = A([np.clip(((p.mean(0) - root) @ way) / long, 0, 1) for p in q.q])
    off = A([abs((p.mean(0) - root) @ side) for p in q.q]) / wide
    n = A([F.normal(p) for p in q.q])
    q.c = list(np.clip(F.ramp(colours, np.clip(.15 + .55 * far + .35 * off, 0, 1)) * (tone * (1 + .10 * (n @ up)))[:, None], 0, 255))
    if stem:
        q = H.join([q, F.bare([F.loft([root - way * stem, root + way * long * .10], [vein * 1.5, vein * 1.2], 5, up)]).paint(lambda c, m: np.tile(G.ink(colours, .1), (len(c), 1)))])
    lines = [F.loft(mid[:-1] + up * .0, [(vein * (1 - .7 * x), thick * 1.9) for x in s[:-1]], 4, up, 0)]
    for i in range(veins):
        a = 1 + i * (rows - 3) / max(veins, 1)
        for z in (-1, 1):                                   # the veins of the two halves leave the middle in turns, not in pairs
            v0 = min(a + .45 * (z > 0), rows - 2.2)
            m0 = mid[int(v0)] * (1 - v0 % 1) + mid[int(v0) + 1] * (v0 % 1)
            b = min(v0 + 1.25, rows - 2)
            j, r = int(b), b - int(b)
            half = np.interp(b, range(rows), w) * .84
            m1 = (mid[j] * (1 - r) + mid[min(j + 1, rows - 1)] * r)
            e1 = m1 + side * z * half + up * (half / max(np.interp(b, range(rows), w), 1e-6)) ** 1.4 * fold * np.interp(b, range(rows), w)
            c1 = (m0 + e1) / 2 + up * (.38 ** 1.4 - .5) * fold * half * .9
            lines.append(F.loft([m0, c1, e1], [(vein * .62, thick * 1.7), (vein * .55, thick * 1.8), (vein * .25, thick * 1.0)], 4, up, 0))
    glow = F.bare(lines)
    return q, glow


def blossom(at, look, r, petal, heart, petals=5, cup=.35, roll=0.0, thick=.10):
    """-> (petals, heart): an open flower; petal = a ramp from its middle to its edge, cup = how far it is closed"""
    y = unit(look)
    x = unit(np.cross(y, (0, 0, 1) if abs(y[2]) < .9 else (0, 1, 0)))
    z, at, out = np.cross(x, y), A(at, float), []
    for i in range(petals):
        a = math.radians(roll + i * 360 / petals)
        d = x * math.cos(a) + z * math.sin(a)
        s = np.cross(y, d)
        put = lambda u, v, h: at + d * u * r + s * v * r + y * (h + cup * u * u) * r                           # noqa: E731
        w = math.tan(math.pi / petals) * .80
        p = F.hull([put(.04, 0, -.06), put(.52, w * .70, -.02), put(.52, -w * .70, -.02), put(.88, w * .62, .02), put(.88, -w * .62, .02), put(1.0, 0, -.02),
                    put(.45, 0, thick), put(.86, 0, thick * .6 + .02), put(.5, 0, -.10)])
        out.append(F.bare([p]).paint(lambda c, n, d=d: F.ramp(petal, (c - at) @ d / r) * (1 + .10 * (n @ y))[:, None] * (1 - .07 * (i % 2))))
    h = F.bare([F.gem(at + y * r * .10, y, 5, r * .30, r * .22, r * .22)])
    h.c = [A(heart, float)] * len(h.q)
    return H.join(out), h


def drop(at, r, long, way=(0, 0, -1), n=6):
    """a drop that hangs from `at`: thin above, full below"""
    d = unit(way)
    at = A(at, float)
    return F.loft([at + d * long * t for t in (0, .30, .62, .84, 1.0)], [r * .16, r * .42, r * .95, r * .86, r * .30], n, (0, 1, 0) if abs(d[2]) > .7 else (0, 0, 1))


def root(path, radii, colours=BARK, n=7, m=None, twist=70, knots=.16, seed=1, flat=1.0):
    """a gnarled root, trunk or branch: its ridges wind round it, dark in the furrows. radii = along the path; 0 at the end = a tip"""
    m = m or max(4, 2 * (len(path) - 1))
    c = F.curve(path, m)
    r = np.interp(np.linspace(0, 1, m + 1), np.linspace(0, 1, len(radii)), radii)
    rnd, t, u, s = np.random.default_rng(seed), *G.ways(c, (1, 0, .01) if abs(unit(c[-1] - c[0])[0]) < .8 else (0, 0, 1))
    n2, rows = n * 2, []
    for i in range(m + 1):
        if r[i] < 1e-6:
            rows.append(c[i:i + 1])
            continue
        a = np.arange(n2) * 2 * math.pi / n2 + math.radians(twist) * i / m
        k = r[i] * np.where(np.arange(n2) % 2, 1 + knots * rnd.uniform(.4, 1.3, n2), 1 - knots)
        rows.append(c[i] + u[i] * (np.cos(a) * k)[:, None] + s[i] * (np.sin(a) * k * flat)[:, None])
    skin = G.solid(rows, lambda i, k: G.ink(colours, .30 + .45 * (k % 2) + .15 * (max(i, 0) / m), 1.05 if k % 2 else .9))
    return skin


def crown(at, r, colours=LEAF, seed=1, n=22, flat=(1, 1, .72), jag=.22):
    """a clump of leaves cut in planes: light on top, dark below"""
    rnd, at = np.random.default_rng(seed), A(at, float)
    p = []
    for i in range(n):                                      # an even spread over the ball, then pushed in and out
        z = 1 - 2 * (i + .5) / n
        a = i * 2.39996
        q = math.sqrt(1 - z * z)
        p.append(A((q * math.cos(a), q * math.sin(a), z)) * rnd.uniform(1 - jag, 1 + jag * .4))
    s = F.bare([F.hull([at + x * A(flat) * r for x in p])])
    return s.paint(lambda c, k: F.ramp(colours, np.clip(.45 + .55 * k[:, 2] + .10 * rnd.uniform(-1, 1, len(c)), 0, 1)))


def sign(name, at, look, up, size, light, wide=.050, thick=.045, on=None):
    """a star sign of light -> Skin for a glow part. look = the way it faces, size = its height; on = a skin that it is laid on"""
    look = unit(look)
    u = unit(A(up, float) - look * (A(up, float) @ look))
    s, at, out = np.cross(u, look), A(at, float), []
    comb = None if on is None else H.Comb(on)
    for line in SIGNS[name]:
        q = A(line, float)
        if comb:                                            # more points, each one moved onto the skin
            far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
            many = np.unique(np.r_[far, np.linspace(0, far[-1], max(2, int(far[-1] * size / .32)))])
            q = np.stack([np.interp(many, far, q[:, i]) for i in range(2)], 1)
        p = [at + (s * x + u * y) * size for x, y in q]
        if comb:
            hit = [comb.tree.ray_cast(Vector(tuple(c + look * 2)), Vector(tuple(-look)))[0] for c in p]
            p = [A(tuple(h)) + look * thick * .4 for h in hit if h is not None]
        if len(p) > 1:
            out.append(F.loft(p, [(wide * size, thick)] * len(p), 4, look))
    got = F.bare(out)
    got.c = [A(light, float)] * len(got.q)
    return got


def stele(at, look, size, name, rock, light, up=(0, 0, 1), roll=0.0, seed=1):
    """a stone that stands free: an uneven slab with bevelled edges, its star sign on the face that looks along `look` -> (stone, light)"""
    rnd = np.random.default_rng(seed)
    o = [(-.42, -.92), (.30, -1.0), (.52, -.55), (.46, .62), (.10, 1.02), (-.40, .80), (-.54, -.10)]
    o = [(x * rnd.uniform(.92, 1.08), z * rnd.uniform(.94, 1.06)) for x, z in o]
    s = F.bare([F.hull([(x * k, y, z * k) for k, y in ((1, -.09), (1, .09), (.80, -.20), (.80, .20)) for x, z in o])]).paint(shade(G.ink(rock, 1), G.ink(rock, .5), G.ink(rock, 0)))
    g = H.join([sign(name, (0, y * .20, 0), (0, y, 0), (0, 0, 1), 1.25, light, .046, .05) for y in (1,)])
    return tuple(G.place(q, at, look, up, size, roll) for q in (s, g))


def test():
    red = [(0, (90, 0, 0)), (1, (255, 0, 0))]
    skin = F.bare([F.blob((0, 0, 0), (1, 1, 1))])
    things = {"leaf": leaf((0, 0, 0), (0, 1, .4), (0, 0, 1), 2, .6, stem=.4), "blossom": blossom((0, 0, 0), (0, -1, .3), .5, red, (255, 255, 0)), "drop": (F.bare([drop((0, 0, 0), .3, 1)]),),
              "root": (root([(0, 0, 0), (0, 1, 1), (1, 1, 2)], (.5, .3, .1)), root([(0, 0, 0), (0, 1, 1), (1, 1, 2)], (.5, .3, 0))), "crown": (crown((0, 0, 0), 1),), "stele": stele((0, 0, 0), (0, -1, 0), 1, "acorn", red, (9, 9, 9)), "signs": [sign(n, (0, 0, 0), (0, -1, 0), (0, 0, 1), 1, (9, 9, 9)) for n in SIGNS]}
    for name, skins in things.items():
        for s in skins:
            assert not H.holes(s) and np.isfinite(np.vstack(s.q)).all(), name
        print("%-8s closed, %s triangles" % (name, [H.tris(s) for s in skins]), flush=True)
    assert len(sign("star", (0, -1, 0), (0, -1, 0), (0, 0, 1), .8, (9, 9, 9), on=skin).q) > 30, "a sign found no surface"
    print("TEST OK", flush=True)


if __name__ == "__main__":
    test()
