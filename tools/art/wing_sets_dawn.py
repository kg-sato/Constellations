"""The models of the First Light Wings' film, "The last night" (docs/SET_FILMS.md section 6, src/client/Cine/SetsDawn.luau): a plain of cloud that ends
at the edge of the world, three skies that go over into each other, the sun he pulls up, the rope he pulls it with, his old pairs of wings as simple
pieces for the far end of the row, his long shadow. How to build it: setkit.py.

The light is toward -Z, the edge of the world at z = -250. He stands at 0, 0, 0 with the rope over his shoulder and looks toward +Z. Everything near is
painted almost white: the film gives the plain its night and its morning, band after band, so that the dawn can run over it."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import blockkit as B  # noqa: E402
import setkit as T  # noqa: E402

S, P = T.S, T.paint
CLOUD = ((186, 170, 220), (255, 253, 255))                               # foot and head of a block of cloud, under the film's colour
P("cloud", *CLOUD)
P("rope", (214, 124, 30), (255, 206, 96))
P("rope2", (240, 156, 50), (255, 234, 150))


def brick(size, bevel=.2, taper=(1, 1)):
    """a block with soft edges for 44 triangles; bevel = its share of the shortest side, taper = (x, z) of its top against its foot"""
    w, h, d = size
    v, _, f = B._box((w, d, h), bevel * min(size), taper)
    return S.Solid(np.c_[v[:, 0], v[:, 2], -v[:, 1]], f, 50)


def along(a, b, size, taper=(1, 1), z=(0, 0, 1), more=0.0, bevel=.2):
    """a block from a to b: size = (wide, deep)"""
    a, b = np.array(a, float), np.array(b, float)
    y = b - a
    L = np.linalg.norm(y)
    y /= L
    x = np.cross(y, np.array(z, float))
    x /= np.linalg.norm(x)
    return brick((size[0], L + more, size[1]), bevel, taper).at((a + b) / 2, np.stack([x, y, np.cross(x, y)], 1))


# ------------------------------------------------------------------------------------------------ the place

BANDS = (("A", -256, -196), ("B", -196, -128), ("C", -128, -64), ("D", -64, 0), ("E", 0, 64), ("F", 64, 150))   # from the edge toward the lens


@T.model
def DawnPlain():
    """the plain in six bands, each a mesh of its own; along its middle, where the rope lies and he walks, it is flat with its head at 0"""
    r = np.random.default_rng(21)
    m = T.Set("DawnPlain", grow=1.15, reach=30)
    row = 0
    for key, a, b in BANDS:
        near = min(abs(a), abs(b))
        k = 13 + near * .09
        z = a + k * .5
        while z < b + k * .2:
            wide = 78 + abs(z) * .72
            row += 1
            x = -wide + (row % 2) * k * .55 + r.uniform(0, k * .3)
            while x < wide:
                w = k * (1 + abs(x) / 100) * r.uniform(.85, 1.3)
                off = max(abs(x + w * .5) - 5 - w * .72, 0)                 # how far it lies beside his way
                rise = min(off * .16, 1)
                top = -r.uniform(0, .14) if rise == 0 else rise * r.uniform(-1, 1.1) * (1.5 + near * .022) + min(off * .035, 5) * r.uniform(.2, 1)
                h = w * .6
                at = np.array((x + w * .5, top - h / 2, z + r.uniform(-.16, .16) * k))
                turn = r.uniform(-24, 24) * rise + r.uniform(-7, 7)
                fat = 1.36 + .2 * (1 - rise)                                 # his way has shallow seams, the rest are heaps
                m.add(brick((w * fat, h, k * (fat + .1) * r.uniform(.95, 1.1)), .14 + .26 * rise, (.86, .86)), "cloud", at=tuple(at), rot=(0, turn, 0), part="Tint" + key)
                if rise == 1 and r.random() < .4:                           # a smaller one that sits on it
                    q = w * r.uniform(.5, .72)
                    m.add(brick((q * 1.2, q * .8, q), .36, (.84, .84)), "cloud", at=tuple(at + (r.uniform(-.3, .3) * w, h * .5 + q * .1, r.uniform(-.25, .25) * k)), rot=(0, turn + r.uniform(10, 50), 0), part="Tint" + key)
                x += w
            z += k
    # the broken edge: lumps that hang over it
    x = -270.0
    while x < 270:
        w = r.uniform(15, 27)
        top = -.4 if abs(x + w / 2) < 14 else r.uniform(-1.5, 4.5)
        m.add(brick((w * 1.2, 20, 20), .3, (.86, .86)), "cloud", at=(x + w / 2, top - 10, -256 + r.uniform(-3, 3)), rot=(0, r.uniform(-10, 10), 0), part="TintA")
        m.add(brick((w * .9, 22, 16), .3, (1.2, 1.2)), "cloud", at=(x + w / 2, top - 27, -255), rot=(0, r.uniform(-10, 10), 0), part="TintA")
        x += w
    return m


@T.model
def DawnBank():
    """a bank of cloud beside the way, 60 long, out of blocks"""
    r = np.random.default_rng(33)
    m = T.Set("DawnBank", grow=1.3, reach=24)
    for x, y, z, k in ((0, 4, 0, 19), (-15, 3, 2, 16), (15, 3, -2, 17), (-27, 2, 0, 12), (28, 2, 1, 12), (4, 15, -1, 15), (-9, 12, 0, 13), (15, 12, 0, 12), (1, 24, 0, 11), (-20, 9, -2, 9), (25, 9, 0, 8), (9, 21, 1, 8),
                       (-4, 5, 9, 11), (10, 4, 9, 10), (-17, 3, 9, 9), (21, 3, 8, 8), (-6, 19, 3, 8), (-36, 0, 1, 8), (37, 0, 0, 8)):
        m.add(brick((k * 1.15, k * .92, k), .28, (.88, .88)), "cloud", at=(x, y, z), rot=(r.uniform(-7, 7), r.uniform(-20, 20), r.uniform(-7, 7)), part="TintBank")
    return m


def dome(name, R, rows):
    """a sky seen from inside; rows = [(degrees over the horizon, colour)] from its foot to its head"""
    m = T.Set(name, loose=True, grow=1.0, least=0)
    n = 28
    for (a, c), (b, d) in zip(rows, rows[1:]):
        ring = [[(R * math.cos(math.radians(e)) * math.sin(math.tau * i / n), R * math.sin(math.radians(e)), R * math.cos(math.radians(e)) * math.cos(math.tau * i / n)) for i in range(n)] for e in (a, min(b, 89.5))]
        s = S.loft(ring, 90, (False, False))
        out = np.cross(s.v[s.f[0][1]] - s.v[s.f[0][0]], s.v[s.f[0][2]] - s.v[s.f[0][0]]) @ s.v[s.f[0][0]] > 0
        m.add(S.Solid(s.v, [q[::-1] for q in s.f] if out else s.f, 90), "glow", part="GlowSky", keep=True, tone=(c, d))
    return m


@T.model
def DawnNight():
    return dome("DawnNight", 486, [(-50, (6, 7, 22)), (-8, (12, 14, 40)), (3, (34, 40, 92)), (14, (20, 25, 68)), (34, (11, 14, 44)), (62, (6, 8, 28)), (90, (4, 5, 20))])


@T.model
def DawnRose():
    return dome("DawnRose", 478, [(-50, (84, 36, 110)), (-8, (214, 84, 128)), (2, (255, 158, 124)), (9, (248, 116, 138)), (20, (204, 80, 160)), (38, (116, 60, 170)), (62, (58, 42, 134)), (90, (34, 30, 100))])


@T.model
def DawnGold():
    return dome("DawnGold", 470, [(-50, (240, 150, 130)), (-8, (255, 206, 140)), (2, (255, 240, 184)), (9, (255, 214, 140)), (20, (255, 176, 134)), (36, (236, 142, 176)), (58, (142, 134, 226)), (90, (84, 116, 224))])


@T.model
def DawnSun():
    """radius 80, its middle at 0, palest where it looks at us (+Z); round it a crown of rays that the film turns"""
    m = T.Set("DawnSun", loose=True, grow=1.0, least=0)
    m.add(S.lathe([(0, -18), (50, -14), (76, -4), (80, 4), (77, 12), (66, 22), (48, 31), (24, 37), (0, 39)], 40, 60).at(rot=(90, 0, 0)), "glow", part="GlowSun", up=(0, 0, 1), keep=True, tone=((255, 176, 84), (255, 250, 214)))
    r = np.random.default_rng(3)
    for i in range(18):
        a = math.tau * i / 18
        d = np.array((math.sin(a), math.cos(a), 0))
        L = (54, 26)[i % 2] * r.uniform(.9, 1.1)
        w = (17, 11)[i % 2]
        m.add(along(d * 86, d * (86 + L), (w, 7), (.24, .5), (0, 0, 1)), "glow", part="GlowRays", keep=True, up=tuple(d), tone=((255, 232, 160), (255, 196, 110)))
    return m


@T.model
def DawnRope():
    """a length of the rope, 13 long from 0 toward -Z, three strands laid round each other"""
    m = T.Set("DawnRope", loose=True, grow=1.0, least=0, reach=2)
    for k in range(3):
        p = [(.27 * math.cos(math.tau * (k / 3 + i / 9)), .27 * math.sin(math.tau * (k / 3 + i / 9)), .3 - 13.6 * i / 9) for i in range(10)]
        m.add(S.tube(p, .31, 5, soft=60), "rope" if k else "rope2", keep=True)
    return m


@T.model
def DawnShadow():
    """he with his wings as a flat shadow on the ground: his feet at 0, his head 28 toward +Z"""
    m = T.Set("DawnShadow", loose=True, grow=1.0, least=0)
    half = [(.35, 0), (1.5, 0), (1.45, 7.2), (1.75, 10.6), (3.0, 7.0), (6.5, 3.6), (10.4, 2.4), (7.4, 6.4), (11.6, 6.2), (7.9, 9.6), (13.2, 10.8), (8.6, 13.4), (14.6, 16.2), (9.2, 17.6), (15.2, 22.4), (9.6, 21.8), (14.0, 28.4), (8.6, 26.0),
            (10.6, 32.2), (6.2, 28.0), (4.4, 22.4), (3.1, 19.6), (1.5, 20.4), (1.5, 26.0), (0, 26.4)]
    o = half + [(-x, y) for x, y in half[-2::-1]] + [(0, 6.4)]
    m.add(S.plate(o, .08, .02, 1), "tint", rot=(90, 0, 0), part="TintShade", keep=True)
    return m


# ------------------------------------------------------------------------------------------------ the pairs at the far end of the row

def fan(put, paints, rows, deep=.55, taper=(.5, .8), bevel=.3):
    """long blocks out of the shoulder: rows = [(degrees over the side, length, width, start)]"""
    for i, (a, L, w, s) in enumerate(rows):
        d = np.array((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
        c = d * s + (0, 0, .12 * (i % 3))
        put(along(c, c + d * L, (w, deep), taper, (0, 0, 1), 0, bevel), paints[i % len(paints)], tuple(d))


def lobe(put, paint, rim, o, deep=.4):
    """a butterfly's panel in a frame: o = its outline"""
    p = np.array(o, float)
    c = p.mean(0)
    put(S.plate([tuple(q) for q in c + (p - c) * 1.12], deep * .7, .1, 1).at((0, 0, .14)), rim, (1, .4, 0))
    put(S.plate(o, deep, .12, 1, puff=.2).at((0, 0, -.12)), paint, (1, .4, 0))


def pair2(put):                                                          # rainbow feathers, each its own colour
    fan(put, [((244, 70, 130), (255, 170, 206)), ((255, 140, 50), (255, 214, 130)), ((250, 206, 50), (255, 246, 170)), ((60, 200, 130), (176, 250, 200)), ((50, 140, 250), (160, 220, 255)), ((130, 80, 240), (214, 180, 255))],
        [(66, 8.0, 1.8, .8), (49, 9.2, 1.9, .8), (32, 9.0, 1.9, .8), (15, 8.0, 1.8, .8), (-3, 6.6, 1.6, .8), (-22, 5.0, 1.4, .8)], .6, (.7, .7), .4)
    fan(put, [((250, 236, 250), (255, 255, 255))], [(50, 5.4, 1.2, .3)], 1.0, (.6, .7), .35)


def pair3(put):                                                          # thunder: each blade a bolt with a kink in it
    for i, (a, L, w) in enumerate(((62, 8.6, 1.7), (40, 9.8, 1.8), (18, 8.8, 1.7), (-6, 6.8, 1.5))):
        d, q = (np.array((math.cos(math.radians(a + k)), math.sin(math.radians(a + k)), 0)) for k in (14, -16))
        p0, p1 = d * .6, d * (L * .52)
        tone = ((20, 96, 230), (150, 226, 255)) if i % 2 else ((40, 150, 250), (226, 250, 255))
        put(along(p0, p1 + d * .3, (w, .6), (.8, .9), (0, 0, 1), 0, .25), tone, tuple(d))
        put(along(p1 - q * .4 + (d[1] * .5, -d[0] * .5, .05), p1 + q * (L * .5), (w * .95, .6), (.12, .6), (0, 0, 1), 0, .25), tone, tuple(d))


def pair4(put):                                                          # jets: white blades, a round engine that burns blue
    fan(put, [((190, 204, 236), (250, 252, 255)), ((150, 170, 214), (232, 240, 255))], [(38, 7.6, 1.9, 1.2), (20, 7.8, 1.7, 1.2), (2, 6.4, 1.5, 1.4)], .7, (.55, .7))
    put(S.lathe([(.8, -1.8), (1.2, -1.2), (1.2, 1.2), (.7, 1.9)], 8, 40).at((3.2, .6, .6), (0, 0, 28)), ((60, 80, 130), (210, 224, 250)), (0, 1, 0))
    put(S.lathe([(.55, -2.6), (.9, -1.7), (.5, -1.5)], 8, 40).at((3.2, .6, .6), (0, 0, 28)), ((60, 226, 255), (190, 250, 255)), (0, 1, 0))


def pair5(put):                                                          # crystals
    fan(put, [((92, 130, 244), (222, 234, 255)), ((132, 160, 255), (240, 246, 255))], [(64, 7.6, 1.3, .8), (46, 9.2, 1.5, .8), (28, 8.6, 1.4, .8), (10, 7.0, 1.2, .8), (-12, 5.2, 1.0, .8)], .9, (.12, .2), .3)


def pair6(put):                                                          # a violet butterfly with gold stars
    lobe(put, ((96, 34, 190), (196, 104, 255)), ((206, 140, 40), (255, 220, 110)), [(.5, .6), (3.4, 5.4), (7.8, 7.2), (8.8, 4.4), (6.6, 1.0), (2.8, -.3)])
    lobe(put, ((64, 26, 150), (150, 70, 230)), ((206, 140, 40), (255, 220, 110)), [(.5, 0), (4.6, -.6), (6.2, -3.0), (3.8, -4.8), (1.6, -3.0)])
    for x, y in ((6.6, 4.8), (4.2, 2.6), (4.0, -2.6)):
        put(brick((.9, .9, .5), .35).at((x, y, -.4), (0, 0, 45)), ((255, 214, 90), (255, 244, 180)), (0, 1, 0))


def pair7(put):                                                          # magma: black bones, burning skin
    lobe(put, ((214, 56, 14), (255, 176, 50)), ((34, 22, 34), (78, 54, 70)), [(.4, .4), (3.2, 5.0), (8.2, 6.4), (6.8, 3.4), (7.2, .6), (4.8, .8), (4.2, -2.6), (2.4, -.8)])
    fan(put, [((30, 20, 30), (92, 66, 82))], [(57, 6.2, 1.0, .4), (38, 9.6, .7, .8), (6, 6.6, .6, .8), (-30, 4.8, .6, .6)], .8, (.4, .6))


def pair8(put):                                                          # saturn: frosty blades in a ring
    fan(put, [((40, 150, 220), (170, 248, 255)), ((130, 80, 224), (216, 170, 255))], [(56, 8.0, 1.5, 1), (36, 8.8, 1.6, 1), (16, 7.8, 1.5, 1), (-6, 6.0, 1.3, 1)], .6, (.35, .6))
    put(S.hoop([(3.0, -.22), (3.7, -.22), (3.7, .22), (3.0, .22)], 18, 40).at((4.0, 2.6, .3), (0, 24, 30)), ((210, 160, 255), (255, 236, 255)), (0, 1, 0))


def pair9(put):                                                          # cyber: hard plates with green lines
    for x, y, w, h, a in ((2.6, 2.6, 4.2, 2.4, 42), (5.6, 5.2, 4.2, 2.1, 36), (5.2, 1.6, 5.0, 1.9, 12), (3.8, -1.3, 4.4, 1.6, -14)):
        put(brick((w, h, .6), .22, (.8, 1)).at((x, y, .1), (0, 0, a)), ((48, 36, 128), (124, 106, 224)), (0, 1, 0))
        put(brick((w * .82, .42, .3), .3).at((x, y, -.32), (0, 0, a)), ((90, 255, 150), (190, 255, 210)), (0, 1, 0))


def pair10(put):                                                         # horizon: dark blades with a violet edge
    fan(put, [((44, 20, 108), (232, 88, 255)), ((60, 28, 130), (255, 150, 255))], [(70, 7.4, 1.6, .8), (54, 9.0, 1.7, .8), (38, 9.4, 1.7, .8), (22, 8.6, 1.6, .8), (6, 7.0, 1.4, .8), (-12, 5.2, 1.2, .8)], .6, (.3, .6))


def pair11(put):                                                         # olympus: broad white feathers, a gold arm
    fan(put, [((206, 206, 236), (255, 254, 250))], [(66, 8.0, 2.0, 1), (50, 9.2, 2.1, 1), (34, 9.2, 2.1, 1), (18, 8.2, 2.0, 1), (0, 6.6, 1.8, 1), (-18, 5.0, 1.6, 1)], .6, (.75, .7), .4)
    fan(put, [((226, 152, 40), (255, 228, 120))], [(58, 5.6, 1.3, .3), (24, 4.0, 1.1, .3)], 1.1, (.7, .7), .35)


def pair12(put):                                                         # astral: a glass butterfly, rose gold frames
    rim = ((190, 110, 100), (255, 204, 180))
    lobe(put, ((82, 110, 232), (190, 130, 255)), rim, [(.5, .8), (3.2, 5.6), (6.8, 7.0), (8.4, 4.4), (4.0, 2.0)])
    lobe(put, ((214, 92, 200), (255, 158, 226)), rim, [(.6, .4), (4.2, 1.4), (8.2, 3.4), (7.4, .4), (4.4, -1.2)])
    lobe(put, ((70, 196, 196), (160, 244, 232)), rim, [(.4, -.2), (3.8, -1.6), (4.8, -3.8), (2.6, -4.4)])


def pair13(put):                                                         # sandglass: half a gold wheel, teal feathers
    fan(put, [((20, 130, 130), (120, 244, 224)), ((214, 120, 28), (255, 206, 110))], [(60, 7.8, 1.5, 1), (42, 9.0, 1.6, 1), (24, 8.8, 1.6, 1), (6, 7.2, 1.5, 1), (-14, 5.4, 1.3, 1)], .6, (.5, .7))
    put(S.hoop([(1.5, -.4), (2.5, -.4), (2.5, .4), (1.5, .4)], 10, 40).at((3.0, 2.0, -.3)), ((206, 124, 24), (255, 224, 130)), (0, 1, 0))
    for i in range(6):
        a = math.radians(i * 60)
        put(brick((.8, .8, .8), .25).at((3.0 + 2.8 * math.cos(a), 2.0 + 2.8 * math.sin(a), -.3), (0, 0, i * 60)), ((206, 124, 24), (255, 224, 130)), (0, 1, 0))


def pair14(put):                                                         # the world tree: green, gold eyes, long tails
    rim = ((10, 62, 52), (34, 112, 82))
    lobe(put, ((20, 128, 66), (150, 226, 96)), rim, [(.5, .8), (3.6, 5.8), (8.2, 7.6), (7.6, 3.8), (5.4, .6), (2.4, -.2)])
    lobe(put, ((20, 118, 62), (120, 210, 90)), rim, [(.5, 0), (4.4, -.4), (4.8, -3.0), (2.2, -3.4)])
    for a, b in (((2.0, -3.2, 0), (4.8, -5.0, 0)), ((4.8, -5.0, 0), (7.4, -4.2, 0)), ((7.4, -4.2, 0), (8.2, -2.0, 0))):
        put(along(a, b, (.8, .5), (.8, 1), (0, 0, 1), .4), ((24, 130, 66), (130, 216, 92)), (1, 0, 0))
    put(brick((1.4, 1.4, .5), .35).at((5.4, 4.2, -.4), (0, 0, 45)), ((255, 206, 70), (255, 244, 160)), (0, 1, 0))


@T.model
def DawnPairs():
    """the pairs of tiers 2 to 14 out of a few blocks each, a left and a right half with their hinge at 0, from tier 8 on (far off) in one
    piece; they look toward -Z like the real ones"""
    m = T.Set("DawnPairs", loose=True, grow=1.0, least=0, reach=6)
    for tier, fn in ((2, pair2), (3, pair3), (4, pair4), (5, pair5), (6, pair6), (7, pair7), (8, pair8), (9, pair9), (10, pair10), (11, pair11), (12, pair12), (13, pair13), (14, pair14)):
        for key, s in (("R", 1), ("L", -1)):
            def put(solid, tone, up):
                q = solid if s > 0 else solid.mirror()
                m.add(q, "tint", part=f"P{tier}{key if tier < 8 else ''}", up=(up[0] * s, up[1], up[2]), tone=tone, keep=True)
            fn(put)
    return m


if __name__ == "__main__":
    T.run("Dawn")
