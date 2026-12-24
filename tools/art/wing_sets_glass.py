"""wing_sets_glass (2026-12-23): the hall of Astral Glass's film "The frozen second" (docs/SET_FILMS.md section 6, src/client/Cine/SetsGlass.luau): a rose window
90 studs wide whose 57 panes are loose pieces, its frame, the ribs and the inlaid floor of the hall, the light it throws, splinters, feathers and a drop. The
leads are the wings' own rose gold (tools/art/wild_wings.py, AstralWings). A pane = its lead (painted) and its glass (TintPane, see-through, coloured by the film);
its 0, 0, 0 is the middle of its outline, +Y points away from the middle of the window, front and back are the same.
    "<blender.exe>" -b --factory-startup -t 4 -P tools/art/wing_sets_glass.py -- [only=GlassPetal,...] [views]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import setkit as T  # noqa: E402

S = T.S
WHITE = np.array((255, 255, 255.0))
T.paint("rose", (222, 124, 104), (255, 202, 164), S.ROSE)
T.paint("opal", (150, 178, 226), (240, 246, 255))
T.paint("cream", (246, 214, 190), (255, 250, 238), S.ROSE)
T.paint("quill", (240, 176, 96), (255, 255, 255))
T.paint("dew", (150, 214, 255), (240, 252, 255))
AQUA, SKY, PERI, LILAC, PINK, CORAL, GOLD, CREAM = [np.array(c, float) for c in ((96, 232, 226), (84, 190, 255), (122, 134, 255), (190, 118, 255), (255, 124, 212), (255, 150, 136), (255, 214, 120), (255, 242, 220))]
FALL = (GOLD, CORAL, PINK, LILAC, PERI, SKY, AQUA)                       # from the top of the window down both its sides: a sunrise over the sea


def mix(a, b, k):
    return np.asarray(a, float) * (1 - k) + np.asarray(b, float) * k


def hue(deg):
    """the colour of the window that far from its top, 0..180"""
    u = min(abs(deg), 180) / 180 * (len(FALL) - 1)
    i = min(int(u), len(FALL) - 2)
    return mix(FALL[i], FALL[i + 1], u - i)


def grown(poly, r):
    """a convex outline moved out by r on every side (in for r < 0)"""
    p = np.array(poly, float)
    s = 1 if S._area([tuple(q) for q in p]) > 0 else -1
    u = np.roll(p, -1, 0) - p
    u /= np.linalg.norm(u, axis=1)[:, None]
    n = np.stack([u[:, 1], -u[:, 0]], 1) * s
    k = n + np.roll(n, 1, 0)
    k /= np.linalg.norm(k, axis=1)[:, None]
    return p + k * (r / np.maximum((k * n).sum(1), .45))[:, None]


def clip(poly, at, n):
    """what of a convex outline lies on the side of the line through `at` that n does not point to"""
    out, d = [], [(q - at) @ n for q in poly]
    for i, q in enumerate(poly):
        j = (i + 1) % len(poly)
        if d[i] <= 0:
            out.append(q)
        if d[i] * d[j] < 0:
            out.append(q + (poly[j] - q) * (d[i] / (d[i] - d[j])))
    return out


class Cut(T.Set):
    """a Set that also takes flat faces with a colour in every corner"""

    def __init__(self, name, **kw):
        super().__init__(name, **{"grow": 1.0, "least": 0, **kw})
        self.flat = {}

    def face(self, pts, cols, inside, part=""):
        """a convex face; inside = a point of the solid behind it"""
        p, c = np.array(pts, float), np.clip(np.array(cols, float) / 255, 0, 1)
        n = sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1))
        if n @ (p.mean(0) - np.array(inside, float)) < 0:
            p, c, n = p[::-1], c[::-1], -n
        n /= max(np.linalg.norm(n), 1e-9)
        for i in range(1, len(p) - 1):
            self.flat.setdefault(part, []).append((p[[0, i, i + 1]], c[[0, i, i + 1]], np.tile(n, (3, 1))))

    def meshes(self):
        out = super().meshes()
        for part, rows in self.flat.items():
            v, c, n = (np.concatenate([r[i] for r in rows]) for i in range(3))
            f = np.arange(len(v)).reshape(-1, 3)
            old = [m for m in out if m[0] == part]
            if old:
                m = old[0]
                m[1:] = [np.vstack([m[1], v]), np.vstack([m[2], f + len(m[1])]), np.vstack([m[3], c]), np.vstack([m[4], n])]
            else:
                out.append([part, v, f, c, n])
        return out


# ------------------------------------------------------------------------------------------------ the window

RIM = 44.5
P = lambda r, deg: (r * math.sin(math.radians(deg)), r * math.cos(math.radians(deg)))      # noqa: E731  deg from the top, clockwise
H8, H16 = 22.5, 11.25
# one of each kind, its own axis upright: an eight-pointed star round the heart, long shields between its points, kites, and two rows of arch panes
CELLS = dict(
    Heart=[P(5.5, a) for a in range(0, 360, 15)],
    Petal=[P(5.5, -H8), P(5.5, 0), P(5.5, H8), P(11.5, H8), P(17, 0), P(11.5, -H8)],
    Shield=[P(11.5, 0), P(17, H8), P(26, H8), P(32, H16), P(38, 0), P(32, -H16), P(26, -H8), P(17, -H8)],
    Dart=[P(26, 0), P(32, H16), P(38, 0), P(32, -H16)],
    Arch=[P(32, 0), P(38, -H16), P(RIM, -H16), P(RIM, -H16 / 2), P(RIM, 0)])


def ccw(p):
    p = np.array(p, float)
    return p if S._area([tuple(q) for q in p]) > 0 else p[::-1]


def middle(p):
    """the middle of an outline's box: a mesh part's own place in the game"""
    p = np.array(p, float)
    return (p.min(0) + p.max(0)) / 2


HOME = {k: middle(v) for k, v in CELLS.items()}                          # each kind's middle in the window, its axis upright; SetsGlass.luau has the same numbers


def cells():
    """[(kind, degrees of its axis from the top, its outline in the window)]: all 57"""
    turn = lambda p, a, flip=1: [np.array((x * flip * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * flip * math.sin(a))) for x, y in p]     # noqa: E731
    out = [("Heart", 0, turn(CELLS["Heart"], 0))]
    for k in range(8):
        for kind, off in (("Petal", 0), ("Shield", H8), ("Dart", 0)):
            out.append((kind, 45 * k + off, turn(CELLS[kind], math.radians(45 * k + off))))
    for k in range(16):
        for flip in (1, -1):
            a = 22.5 * k + H16
            out.append(("Arch", a - flip * H16 / 2, turn(CELLS["Arch"], math.radians(a), flip)))
    return out


def outline(kind, gap=.14, r=.9, steps=2):
    p = grown(ccw(np.array(CELLS[kind]) - HOME[kind]), -gap)
    return np.array(S.rounded([tuple(q) for q in p], r, steps)) if r else p


def lead(m, loop, w, t, n=8, paint="rose", closed=True, at=(0, 0, 0)):
    m.add(S.tube([(x, y, 0) for x, y in loop], w / 2, n, t / w, 70, closed=closed, power=3.4), paint, at=at, keep=True)


def bar(m, a, b, w, t):
    """a thin lead between two others; a corner near each end, else the dark inside them would run along all of it"""
    a, b = np.array(a, float), np.array(b, float)
    lead(m, [a, a + (b - a) * .2, a + (b - a) * .8, b], w, t, 6, closed=False)


def chip(size, b):
    """a box with its edges cut, 44 triangles, drawn round by its light: for what is there many times"""
    h = np.array(size, float) / 2
    v, at = [], {}
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (-1, 1):
                for ax in range(3):
                    p = np.array((x, y, z)) * (h - b)
                    p[ax] += (x, y, z)[ax] * b
                    at[(x, y, z, ax)] = len(v)
                    v.append(p)
    f = []
    for ax in range(3):
        for s in (-1, 1):
            f.append([at[tuple(np.insert((i, j), ax, s)) + (ax,)] for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            for t in (-1, 1):                                            # the edge along ax between the other two sides
                p, q = [k for k in range(3) if k != ax]
                key = lambda e, k: at[tuple(np.insert((s, t), ax, e)) + (k,)]                       # noqa: E731,B023
                f.append([key(-1, p), key(1, p), key(1, q), key(-1, q)])
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (-1, 1):
                f.append([at[(x, y, z, k)] for k in range(3)])
    v = np.array(v)
    for i, q in enumerate(f):
        n = np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]])
        if n @ v[q].mean(0) < 0:
            f[i] = q[::-1]
    return S.Solid(v, f, 80)


def glass(m, loop, belly, edge=.3, foot=(1.0, .74, 1.0), rim=.84):
    """a pane that rises in the middle: clear and light there, deeper at its rim, and from its foot to its head a shade that turns gold to coral, coral to pink, aqua to blue"""
    p = np.array(loop, float)
    lo, hi = p[:, 1].min(), p[:, 1].max()
    c = p.mean(0)
    tone = lambda q, k: mix(np.array(foot) * 255, WHITE, ((q[1] - lo) / (hi - lo)) ** .8) * k       # noqa: E731
    rows = [(p, edge, rim), (c + (p - c) * .72, edge + (belly - edge) * .72, .95), (c + (p - c) * .36, belly, 1.0)]
    for z in (1, -1):
        for (a, za, ka), (b, zb, kb) in zip(rows, rows[1:]):
            for i in range(len(p)):
                j = (i + 1) % len(p)
                m.face(((*a[i], z * za), (*a[j], z * za), (*b[j], z * zb), (*b[i], z * zb)), (tone(a[i], ka), tone(a[j], ka), tone(b[j], kb), tone(b[i], kb)), (*c, 0), "TintPane")
        q = rows[-1][0]
        for i in range(1, len(q) - 1):
            m.face([(*q[k], z * belly) for k in (0, i, i + 1)], [tone(q[k], 1) for k in (0, i, i + 1)], (*c, 0), "TintPane")


def shine(m, at, long, z, w=.34, lean=-34):
    """two strokes of light on both faces of a pane, as glass is drawn"""
    for s in (1, -1):
        for d, k in ((0, 1), (.95, .5)):
            a = math.radians(lean)
            x, y = at[0] + d * math.cos(a) - .4 * d * math.sin(a), at[1] + d * math.sin(a) - .4 * d * math.cos(a)
            u, r = np.array((-math.sin(a), math.cos(a))) * long * k / 2, np.array((math.cos(a), math.sin(a))) * w / 2
            m.face([(*(np.array((x, y)) + q), s * z) for q in (u - r, u + r, r - u, -u - r)], (WHITE,) * 4, (x, y, 0))


def star(r, inner=.3, n=4, spin=0.0):
    return [(math.sin(a) * q, math.cos(a) * q) for i in range(2 * n) for a, q in ((math.pi * i / n + spin, r if i % 2 == 0 else r * inner),)]


@T.model
def GlassPetal():
    """one of the eight round the heart: he steps on them, and they become his wings"""
    m = Cut("GlassPetal", loose=True)
    o = outline("Petal")
    lead(m, grown(o, -.42), .84, 1.36)
    glass(m, grown(o, -.5), .56)
    bar(m, (0, -5.0), (0, -.6), .4, 1.24)
    m.add(S.plate(star(1.25, .36), 1.5, .16, 1), "cream", at=(0, -.2, 0), keep=True)
    shine(m, (-1.9, .9), 2.5, .6)
    return m


@T.model
def GlassShield():
    """the largest, 20 x 26: one of them is the mirror"""
    m = Cut("GlassShield", loose=True)
    o = outline("Shield", r=1.6, steps=2)
    lead(m, grown(o, -.55), 1.1, 1.7)
    glass(m, grown(o, -.7), .62, .34)
    i = grown(o, -2.7)
    lead(m, i, .42, 1.3, 6)
    for k in range(0, len(o), 3):
        a, b = grown(o, -.8)[k], i[k]
        bar(m, a, b, .36, 1.24)
    for y in (o[:, 1].max() - 1.5, o[:, 1].min() + 1.4):
        m.add(S.plate(star(1.6, .4), 2.1, .2, 1), "cream", at=(0, y, 0), keep=True)
    shine(m, (-4.6, 5.4), 4.4, .6, .5)
    return m


@T.model
def GlassDart():
    """a kite with a star in it; three of them bring the numbers"""
    m = Cut("GlassDart", loose=True)
    o = outline("Dart")
    lead(m, grown(o, -.45), .9, 1.44)
    glass(m, grown(o, -.55), .56)
    d = o.max(0)
    for a in ((0, d[1] - .6), (0, .6 - d[1]), (d[0] - .6, 0), (.6 - d[0], 0)):
        bar(m, a, (a[0] * .2, a[1] * .2), .36, 1.2)
    m.add(S.plate(star(1.9, .36), 1.6, .18, 1), "cream", keep=True)
    shine(m, (-2.0, 2.0), 1.9, .5)
    return m


@T.model
def GlassArch():
    """the outer rows, 32 times: a slanted pane and its mirror image, which is the same one turned round"""
    m = Cut("GlassArch", loose=True)
    o = outline("Arch", r=.8, steps=1)
    lead(m, grown(o, -.42), .84, 1.36, 6)
    glass(m, grown(o, -.5), .5)
    shine(m, (-.9, 2.8), 2.0, .5)
    return m


@T.model
def GlassHeart():
    """the round pane in the middle, every colour once round its rim, clear where he hits it"""
    m = Cut("GlassHeart", loose=True)
    o = grown(np.array([P(5.5, a) for a in range(0, 360, 15)]), -.14)[::-1]
    lead(m, grown(o, -.45), .9, 1.5)
    rows = [(4.75, .32, 0), (3.5, .42, .5), (1.8, .5, .86)]
    tone = lambda a, k: mix(hue(a % 360 if a % 360 <= 180 else 360 - a % 360), WHITE, k)            # noqa: E731
    for z in (1, -1):
        for a in range(0, 360, 15):
            for (r0, h0, k0), (r1, h1, k1) in zip(rows, rows[1:]):
                m.face([(*P(r0, a), z * h0), (*P(r0, a + 15), z * h0), (*P(r1, a + 15), z * h1), (*P(r1, a), z * h1)], (tone(a, k0), tone(a + 15, k0), tone(a + 15, k1), tone(a, k1)), (0, 0, 0), "TintPane")
            m.face([(*P(1.8, a), z * .5), (*P(1.8, a + 15), z * .5), (0, 0, z * .52)], (tone(a, .86), tone(a + 15, .86), WHITE), (0, 0, 0), "TintPane")
    shine(m, (-2.6, 1.9), 2.3, .56)
    return m


@T.model
def GlassCrack():
    """what his nose does to it: the middle of the web is 0, 0, 0, which is 1.7 above the pane's own"""
    m = Cut("GlassCrack")
    g = np.random.default_rng(5)
    rays = []
    for k in range(11):
        a = 360 / 11 * k + g.uniform(-9, 9)
        q, r = [np.array(P(.9, a))], .9                                   # round his face, which stays clear
        while len(q) < 5:
            r += g.uniform(1.0, 1.7)
            v = np.array(P(r, a + g.uniform(-9, 9)))
            far = np.linalg.norm(v + (0, 1.7))
            if far > 4.5:
                q.append(q[-1] + (v - q[-1]) * .5)
                break
            q.append(v)
        rays.append(q)
    lines = [(u, v, .075 * (1 - i / 6), .075 * (1 - (i + 1) / 6)) for q in rays for i, (u, v) in enumerate(zip(q, q[1:]))]
    for n, skip in ((0, 9), (1, 3), (2, 2)):                              # the ring round his face and two broken ones
        for k in range(11):
            u, v = rays[k], rays[(k + 1) % 11]
            if (n == 0 or k % skip) and len(u) > n and len(v) > n:
                lines.append((u[n], v[n], .045, .045))
    for z in (1, -1):
        for u, v, w0, w1 in lines:
            d = (v - u) / np.linalg.norm(v - u)
            n = np.array((-d[1], d[0]))
            m.face([(*(u - n * w0), z * .6), (*(u + n * w0), z * .6), (*(v + n * w1), z * .6), (*(v - n * w1), z * .6)], (WHITE,) * 4, (0, 0, 0), "GlowCrack")
    return m


@T.model
def GlassFrame():
    """the round of blocks the window sits in, with a light on every second one"""
    m = T.Set("GlassFrame", grow=1.0, least=0)
    m.add(S.hoop([(44.4, -1.4), (45.2, -2.5), (46.6, -2.5), (46.6, 2.5), (45.2, 2.5), (44.4, 1.4)], 64, 30), "rose", up=(0, 1, 0))
    for k in range(32):
        a = 11.25 * k
        x, y = P(48.7, a)
        m.add(chip((8.7, 4.9, 6.4), .8), "opal", at=(x, y, 0), rot=(0, 0, -a))
        x, y = P(48.6, a + H16 / 2)
        m.add(chip((1.5, 5.6, 7.2), .4), "rose", at=(x, y, 0), rot=(0, 0, -a - H16 / 2))
        if k % 2 == 0:
            x, y = P(48.7, a)
            for z in (1, -1):
                m.add(S.plate(star(1.7, .34), .5, .1, 1), "glow", at=(x, y, 3.3 * z), rot=(0, 0, -a), part="GlowStars")
    return m


# ------------------------------------------------------------------------------------------------ the hall

DISC = 58.0


@T.model
def GlassFloor():
    """the floor, the window's own pattern laid in stone, its edge a round of blocks. Its 0, 0, 0 is the middle of the hall, on the floor"""
    m = Cut("GlassFloor", grow=1.5, reach=12)
    k = DISC / RIM
    tones = dict(Heart=(255, 244, 232), Petal=(176, 226, 240), Shield=(170, 186, 242), Dart=(240, 200, 234), Arch=(146, 170, 234))
    flat = lambda q, y: (q[0] * k, y, q[1] * k)                              # noqa: E731
    for kind, a, p in cells():
        q = grown(ccw(p), -.2)
        c, own = q.mean(0), np.array(tones[kind], float)
        r = np.linalg.norm(c)
        own = own * (1.04 - .0035 * r)
        for i in range(len(q)):
            j = (i + 1) % len(q)
            u, v = c + (q[i] - c) * .55, c + (q[j] - c) * .55
            m.face((flat(q[i], 0), flat(q[j], 0), flat(v, 0), flat(u, 0)), (own * .86, own * .86, own, own), (*flat(c, -5),))
            m.face((flat(u, 0), flat(v, 0), flat(c, 0)), (own, own, mix(own, WHITE, .3)), (*flat(c, -5),))
        n = len(q)
        w = grown(q, .24)
        for i in range(n):                                               # the leads, a little higher than the stones
            j = (i + 1) % n
            m.face((flat(q[i], .07), flat(q[j], .07), flat(w[j], .07), flat(w[i], .07)), ((255, 204, 170), (255, 204, 170), (232, 150, 124), (232, 150, 124)), (*flat(c, -5),))
    m.add(S.lathe([(DISC - 6, -7), (DISC + 1.4, -2), (DISC + 1.4, -.3), (DISC - .4, -.3)], n=48), "opal", tone=((92, 104, 180), (150, 168, 226)))
    for i in range(44):
        a = 360 * i / 44
        x, z = P(DISC + 2.0, a)
        m.add(chip((8.0, 3.0, 4.6), .6), "opal", at=(x, .1, z), rot=(0, a, 0))
    return m


@T.model
def GlassRib():
    """one rib of the hall, from its foot at 62 studs from the middle up to the crown, 84 high: pale blocks, rose gold between them, a gem in each. Stands at -Z, bends to +Z"""
    m = T.Set("GlassRib", grow=1.0, least=0)
    at = lambda u: np.array((0, 84 * math.sin(u) - 2, -62 * math.cos(u) ** .85))                    # noqa: E731
    n, top = 7, math.radians(77)
    us = np.linspace(0, top, 200)
    path = np.array([at(u) for u in us])
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    way = lambda d: np.array([np.interp(d, far, path[:, i]) for i in range(3)])                     # noqa: E731
    gems = (AQUA, SKY, PERI, LILAC, PINK, CORAL, GOLD)
    for i in range(n):
        a, b = far[-1] * (i / n) ** .94, far[-1] * ((i + 1) / n) ** .94
        p, q = way(a), way(b)
        d = q - p
        L, lean = np.linalg.norm(d), math.degrees(math.atan2(d[2], d[1]))
        w = 7.6 - 3.6 * i / n
        m.add(chip((w, L - .6, w * 1.15), .9), "opal", at=(p + q) / 2, rot=(lean, 0, 0), tone=(mix((132, 160, 220), (190, 196, 240), i / n), mix((216, 236, 255), (255, 246, 250), i / n)))
        m.add(chip((w + 1.5, 2.3, w * 1.15 + 1.5), .5), "rose", at=q - d / L * .2, rot=(lean, 0, 0))
        R = S.turn(lean, 0, 0)
        m.add(S.ball((w * .5, L * .42, 1.3), 8, 6), "glow", at=(p + q) / 2 + R @ np.array((0, 0, w * .56)), rot=(lean, 0, 0), tone=(gems[i] * .86, mix(gems[i], WHITE, .4)))
        m.add(S.plate(star(1.15, .36), .5, .1, 1), "glow", at=q + R @ np.array((0, -.2, w * .575 + .75)), rot=(lean, 0, 0), part="GlowStars")
    return m


@T.model
def GlassLight():
    """what the sun paints on the floor through the window: every pane drawn out long. Its 0, 0, 0 is the hall's, a hand above the floor"""
    m = Cut("GlassLight")
    run = lambda q: np.array((q[0] * 1.02, -1.42 * (q[1] + 10) + 64))        # noqa: E731  the window stands 64 before the hall's middle, its own middle 10 high
    ring = [np.array(P(DISC - 1.6, a)) for a in range(0, 360, 12)]
    for kind, a, p in cells():
        q = clip([np.array(v) for v in ccw(p)], np.array((0, -9.0)), np.array((0, -1.0)))
        if len(q) < 3:
            continue
        q = [run(v) for v in grown(q, -.45)]
        for i, c in enumerate(ring):
            d = ring[(i + 1) % len(ring)] - c
            out = np.array((d[1], -d[0]))
            q = clip(q, c, out if out @ c > 0 else -out) if len(q) > 2 else q
        if len(q) < 3:
            continue
        c = np.mean(q, 0)
        own = mix(CREAM, WHITE, .4) if kind in ("Heart", "Petal") else hue(a if a <= 180 else 360 - a)
        for i in range(len(q)):
            j = (i + 1) % len(q)
            m.face([(v[0], .16, v[1]) for v in (q[i], q[j], c)], (own, own, mix(own, WHITE, .35)), (c[0], -5, c[1]), "Light")
    return m


@T.model
def GlassDeep():
    """what lies behind the glass of the mirror: a pale light far away in a deep blue. The film keeps it just as large as the pane's opening"""
    m = Cut("GlassDeep")
    o = grown(outline("Shield", r=1.6, steps=2), -.5)
    c = np.array((0, 1.0))
    rows = [(1, (66, 60, 150)), (.8, (74, 84, 184)), (.56, (104, 140, 222)), (.3, (170, 212, 246)), (0, (232, 246, 255))]
    for (a, ca), (b, cb) in zip(rows, rows[1:]):
        for i in range(len(o)):
            j = (i + 1) % len(o)
            q = [c + (o[i] - c) * a, c + (o[j] - c) * a, c + (o[j] - c) * b, c + (o[i] - c) * b]
            m.face([(*v, 0) for v in (q if b else q[:3])], (ca, ca, cb, cb) if b else (ca, ca, cb), (0, 0, 5))
    g = np.random.default_rng(12)
    for _ in range(26):
        v = o[g.integers(len(o))] * g.uniform(.45, .92)
        s = g.uniform(.16, .5)
        m.face([(v[0] + x * s, v[1] + y * s, -.05) for x, y in star(1, .3)], (WHITE,) * 8, (0, 0, 5))
    return m


# ------------------------------------------------------------------------------------------------ what flies about

@T.model
def GlassSplinterA():
    m = T.Set("GlassSplinterA", grow=1, least=0)
    return m.add(S.plate([(-.1, -1.7), (.62, -.2), (.12, 1.9), (-.5, .4)], .34, .13, 1), "tint", part="TintPane", tone=((214, 176, 226), (255, 255, 255)))


@T.model
def GlassSplinterB():
    m = T.Set("GlassSplinterB", grow=1, least=0)
    return m.add(S.plate([(-.9, -.6), (.95, -.35), (.1, .95)], .32, .13, 1), "tint", part="TintPane", tone=((214, 176, 226), (255, 255, 255)))


@T.model
def GlassFeather():
    """of the pair that did not outlive the crash"""
    m = T.Set("GlassFeather", grow=1, least=0)
    m.add(S.plate(S.blade(0, 0, .5, 4.2, 1.25, .1, n=3), .2, .07, 1), "ivory", at=(0, -1.9, 0), tone=((255, 226, 170), (255, 255, 255)))
    return m.add(S.tube([(0, -2.6, 0), (.02, -1.2, 0), (.2, .6, 0)], (.1, .1, .05), 5), "gold", keep=True)


@T.model
def GlassDrop():
    """of sweat, or of dew"""
    m = T.Set("GlassDrop", grow=1, least=0)
    m.add(S.lathe([(0, -.62), (.3, -.52), (.46, -.2), (.42, .1), (.2, .5), (0, .95)], n=10, soft=80), "dew")
    return m.add(S.ball((.16, .3, .1), 6, 4), "glow", at=(-.16, .02, .36), keep=True)


if __name__ == "__main__":
    T.run("Glass")
