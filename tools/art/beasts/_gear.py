"""Horns, spines, crystals, armour and accessories for the creatures (owner, 2026-12-27: "some of these animals have spikes that seem like
low quality / lazy generation ... high details and vfx aswell as accessories").

Why the old spikes look lazy, and what this file does about it:
- They are round cones. Here every horn has a keel (a ridge line) on the outside of its bend, and every spine is a blade with two different faces.
- They stand on the skin like nails. Here each one has a root: a socket, a collar of scales or a bed.
- They all have one length and one distance. Here they follow the rhythm large, middle, small, and the middle of a row is higher than its ends.
- They have one colour with a cut. Here the root is dark, growth rings throw shadows, the tip is worn and light, and bands are chevrons.
- Nothing is made by hands. Straps, saddles, cloths and plates are laid round the body as if pulled tight, so they fit any creature.

    import _gear as G          (the folder of the creature files is on the path once this line stands above: sys.path.insert(0, os.path.dirname(__file__)))

Everything gives back one Skin (closed solids with their colours): b.put("Head", G.horn(...), studs=False). H.mirror(skin) makes the other side.
Colours are one colour, or a ramp from root to tip: [(0, DARK), (.5, MAIN), (1, LIGHT)].
Light: pass light=LIGHT (the glow colour of the creature); then    solid, glow = G.split(skin, LIGHT)    and glow goes on a glow part.
Loose pieces (brow, chest, crown, bell, lantern ...) are made round (0, 0, 0), look to -Y and stand up in +Z. G.place(piece, at, look, up, size) sets
them on the creature. at, out = G.spot(body, middle, axis, angle) finds the place on the body (0 = the top, 90 = its L flank, 180 = the belly).

    python tools/art/turn.py tools/art/beasts/_gear.py test          every piece is closed, no two faces lie in one plane; its triangles
    python tools/art/turn.py tools/art/beasts/_gear.py sheet         a picture of every piece: qa/beasts/gear_sheet.jpg
    python tools/art/turn.py tools/art/beasts/_gear.py try <Id>      _try_<Id>.py beside the finished creature (or the one in before=<folder>): qa/beasts/gear_<Id>.jpg"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _hair as H  # noqa: E402
import beast_facets as F  # noqa: E402
from _hair import holes, join, mirror, spaced, tris, unit  # noqa: E402,F401

A = np.array
GOLD = [(0, (176, 104, 30)), (.5, (250, 186, 52)), (1, (255, 232, 138))]
IRON = [(0, (58, 64, 88)), (.5, (128, 140, 170)), (1, (216, 226, 242))]
LEATHER = [(0, (74, 42, 36)), (.5, (132, 78, 52)), (1, (188, 124, 78))]
WOOD = [(0, (84, 52, 40)), (.5, (142, 94, 60)), (1, (198, 146, 92))]


# ------------------------------------------------------------------------------------------------ the few tools under all pieces

def ink(colours, t=.5, k=1.0):
    """a colour out of a ramp (or the one colour), k = lighter or darker"""
    return np.clip((A(colours, float) if np.isscalar(colours[0]) else A(F.ramp(colours, float(np.clip(t, 0, 1))))) * k, 0, 255)


def solid(rows, paint, loop=False):
    """a closed solid through rows of places, every row the same number of them or 1 (a point). loop = the last row joins the first.
    paint = one flat colour (use this for lights), or fn(step, side) -> colour; step -1 and the last one are the two ends"""
    rows = [A(r, float).reshape(-1, 3) for r in rows]
    q, own = [], []
    for i in range(len(rows) - (not loop)):
        a, b = rows[i], rows[(i + 1) % len(rows)]
        n = max(len(a), len(b))
        for k in range(n):
            j = (k + 1) % n
            q.append(A([a[k % len(a)]] + ([a[j]] if len(a) > 1 else []) + ([b[j]] if len(b) > 1 else []) + [b[k % len(b)]]))
            own.append((i, k))
    if not loop:
        for i, r, e in ((-1, rows[0][::-1], 0), (len(rows) - 1, rows[-1], 0)):
            if len(r) > 1:
                q.append(r)
                own.append((i, e))
    vol = sum(np.dot(p[0], np.cross(p[i], p[i + 1])) for p in q for i in range(1, len(p) - 1))
    q = q if vol > 0 else [p[::-1] for p in q]
    if not callable(paint):
        return F.Skin(q, [A(paint, float)] * len(q))
    return F.Skin(q, [np.clip(A(paint(*o), float) * (1 + .06 * F.normal(p)[2]), 0, 255) for o, p in zip(own, q)])


def split(skin, light):
    """-> (what is solid, what glows): the pieces in exactly the colour `light` are taken out for a glow part"""
    on = [np.allclose(c, light) for c in skin.c]
    return tuple(F.Skin([q for q, o in zip(skin.q, on) if o == w], [c for c, o in zip(skin.c, on) if o == w]) for w in (False, True))


def place(skin, at=(0, 0, 0), look=(0, -1, 0), up=(0, 0, 1), size=1.0, roll=0.0):
    """sets a loose piece on the creature: its front looks along `look`, its top along `up`.   G.place(G.jewel(.2, BLUE), at, out)"""
    y = -unit(look)
    z = A(up, float) if np.linalg.norm(np.cross(up, y)) > .05 else A((0, 1.0, 0))
    z = unit(z - y * (z @ y))
    x = np.cross(y, z)
    a = math.radians(roll)
    m = A([x * math.cos(a) + z * math.sin(a), y, z * math.cos(a) - x * math.sin(a)]) * size
    return F.Skin([A(at, float) + q @ m for q in skin.q], list(skin.c))


def ways(path, up):
    """-> (direction, up, side) at every point of a path, without a twist"""
    t = np.gradient(path, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    n = [unit(A(up, float) - t[0] * (A(up, float) @ t[0]))]
    for d in t[1:]:
        n.append(unit(n[-1] - d * (n[-1] @ d)))
    return t, A(n), np.cross(t, n)


class Stem:
    """the inner line of a horn: gives a ring of places at any share of its length. keel = how far the ridge on the outside of the bend stands out"""
    def __init__(self, path, r, up=None, keel=.30, flat=.86, n=6, power=2.1):
        self.c, self.s, self.r, self.keel, self.flat, self.n, self.power = F.curve(path, 32), np.linspace(0, 1, 33), r, keel, flat, n, power
        self.long = np.linalg.norm(np.diff(self.c, axis=0), axis=1).sum()
        if up is None:                                      # away from the hollow of the bend
            up = self.c[16] - (self.c[0] + self.c[-1]) / 2
            up = up if np.linalg.norm(up) > .02 * self.long else A((0, -1.0, .01))
        self.t, self.up, self.side = ways(self.c, up)

    def at(self, s):
        return tuple(A([np.interp(s, self.s, m[:, i]) for i in range(3)]) for m in (self.c, self.t, self.up, self.side))

    def wide(self, s):
        return self.r * (1 - s ** self.power)

    def row(self, s, k=1.0, lean=None, wide=None):
        p, t, u, d = self.at(s)
        a = np.arange(self.n) * 2 * math.pi / self.n
        c = np.cos(a)
        w = (self.wide(s) if wide is None else wide) * k * (1 + self.keel * np.clip(c, 0, 1) ** 3 - .10 * np.clip(-c, 0, 1))
        q = p + u * (c * w)[:, None] + d * (np.sin(a) * w * self.flat)[:, None]
        return q if lean is None else q + t * (A(lean, float) * self.long)[:, None]


# ------------------------------------------------------------------------------------------------ horns

def horn(path, r, colours, rings=0, up=None, keel=.30, flat=.86, bump=.24, upto=.66, socket=None, broken=None, n=6, light=None):
    """a horn with a ridge line, growth rings that get closer to each other, a smooth lighter tip and a socket at its root (70 to 160 triangles).
    rings = 0 smooth, 3 to 5 bull or rhino, 6 to 8 ram. socket = the colour of the collar it grows out of. broken = the colour of the core: its tip is snapped off.
    light = the grooves between the rings glow (20 triangles a groove)
        bull    G.horn([(.5, -3, 5), (1.3, -3, 5.2), (1.7, -3.2, 6)], .24, [(0, DARK), (.7, HORN), (1, PALE)], 4, socket=HIDE)
        dragon  G.horn([(.4, -3, 5), (.7, -2.4, 5.6), (.8, -1.4, 5.8)], .2, RAMP, 0, keel=.6, socket=HIDE)"""
    e = Stem(path, r, up, keel, flat, n)
    end = .72 if broken is not None else 1.0
    st = []
    for j in range(rings):
        a, b = (upto * (q / rings) ** .86 for q in (j, j + 1))
        st += [(a, 1.0), (a + .20 * (b - a), 1 + bump * (1 - .5 * j / rings))]
    st += [(upto, 1.0), (.86, 1.0)] if rings else [(0, 1.0), (.20, 1.03), (.40, 1.02), (.60, 1.0), (.80, 1.0)]
    st = [q for q in st if q[0] < end - .03] + ([(end, 1.0)] if broken is not None else [])
    rows = [e.row(s, k) for s, k in st]
    if broken is None:
        rows.append(e.c[-1:])
    else:
        jag = A([.05, -.035, .02, -.05, .035, -.02, .04, -.03][:n])
        rows[-1] = e.row(end, 1.0, jag)
        rows.append(e.row(end - .05, .15)[:1])
    s = [q[0] for q in st] + [1.0]

    def paint(i, k):
        if i < 0:
            return ink(colours, 0, .7)
        if broken is not None and i >= len(st) - 1:
            return ink(broken, .5, 1 - .10 * (k % 2))
        groove = rings and i < 2 * rings and i % 2 == 0
        return ink(colours, (s[i] + s[min(i + 1, len(s) - 1)]) / 2, (.70 if groove else 1.03) * (1.10 if k == 0 else .90 if k == n - 1 else 1.0 - .05 * (k % 2)))
    out = [solid(rows, paint)]
    for j in range(1, rings if light is not None else 0):
        a, h = st[2 * j][0], (st[2 * j + 1][0] - st[2 * j][0]) * .62
        out.append(solid([e.row(a - h, 1.05), e.row(a + h, 1.13)], light))
    if socket is not None:
        out.append(collar_ring(e, socket))
    return join(out)


def collar_ring(e, colour, s=.05):
    """the swollen, scalloped skin round the root of a horn (36 triangles)"""
    n, e2 = 6, e.n
    e.n = n
    k = 1 + .14 * (np.arange(n) % 2)[:, None]
    mid = lambda q: q.mean(0) + (q - q.mean(0)) * k                                 # noqa: E731
    rows = [e.row(0, 1.30, [-.10 * e.r / e.long] * n), mid(e.row(0, 1.46)), mid(e.row(s, 1.34)), e.at(s + .4 * e.r / e.long)[0][None]]
    e.n = e2
    return solid(rows, lambda i, k: ink(colour, .3 + .3 * i, (.74, .74, 1.0, 1.14)[i + 1] * (1 - .06 * (k % 2))))


def ram(at, size, out=.9, turns=1.1, start=60):
    """the path of a ram's horn on the L side: from its root up, back, down and forward round the ear, and outward. For the other side: H.mirror
        G.horn(G.ram((.5, -3, 5), .8), .3, RAMP, 7, up=(0, -.5, 1), upto=.8, socket=HIDE)"""
    a = np.radians(start - 360 * turns * np.linspace(0, 1, 11))
    r = size * np.linspace(1, .42, 11)
    p = np.stack([size * out * np.linspace(0, 1, 11) ** 1.2, -np.cos(a) * r, np.sin(a) * r], 1)
    return A(at, float) + p - p[0]


def antler(path, r, colours, tines=((.22, 60, .45), (.45, -48, .55), (.68, 50, .42)), up=None, burr=None):
    """a forked antler: a beam with a ridge, tines that grow out of it in turns, a knotted burr at its root (about 150 triangles).
    tines = (share of the beam, degrees away from it, length against the beam)
        G.antler([(.4, -3, 5), (1.2, -2.8, 6), (1.3, -3, 7.2)], .13, [(0, BARK), (1, PALE)], burr=BARK)"""
    e = Stem(path, r, up, .2, .8, 5, 1.7)
    out = [solid([e.row(0), e.row(.3, 1.04), e.row(.62), e.c[-1:]], lambda i, k: ink(colours, (0, .15, .45, .85)[i + 1], 1.08 if k == 0 else .92 + .05 * (k % 2)))]
    for s, turn, long in tines:
        p, t, u, d = e.at(s)
        a = math.radians(turn)
        w = t * math.cos(a) + u * math.sin(a) + d * .25 * np.sign(turn)
        ln, q = long * e.long, e.wide(s) * .80
        g = Stem([p, p + w * ln * .5, p + w * ln * .85 + t * ln * .22], q, w - t, .25, .8, 4, 1.8)
        out.append(solid([g.row(0, .9), g.row(.5), g.c[-1:]], lambda i, k: ink(colours, (s, s + .1, .92)[i + 1], 1.06 if k in (0, 3) else .90)))
    if burr is not None:
        out.append(collar_ring(e, burr, .03))
    return join(out)


def cuffs(path, r, at=(.22, .34), wide=.07, colours=GOLD, up=None, keel=.30, flat=.86, n=6, light=None):
    """metal bands that sit tight round a horn or tusk (48 triangles each); give the same path, r and keel as the horn. light = a gem on each
        G.cuffs(path, .2, (.2, .32), keel=.12)"""
    e, out = Stem(path, r, up, keel, flat, n), []
    for s in at:
        a, b = s - wide / 2, s + wide / 2
        k = e.wide(a) / max(e.wide(b), 1e-6)
        out.append(solid([e.row(a, 1.02), e.row(a, 1.26), e.row(s, 1.34), e.row(b, 1.26 * k), e.row(b, 1.0)], lambda i, q: ink(colours, (.1, .1, .85, .45, .1, .1)[i + 1], 1.1 if q == 0 else 1 - .06 * (q % 2))))
        if light is not None:
            p, t, u, _ = e.at(s)
            out.append(place(stone(e.wide(s) * .42, light), p + u * e.wide(s) * (1.30 + keel), u, t))
    return join(out)


def tusk(path, r, colours, gold=GOLD, at=(.20, .32), up=None, light=None, socket=None):
    """a smooth ivory tusk with a soft ridge and rings of gold (about 160 triangles with two rings).   G.tusk(path, .19, IVORY)"""
    return join([horn(path, r, colours, 0, up, .12, .9, socket=socket)] + ([cuffs(path, r, at, .06, gold, up, .12, .9, light=light)] if gold is not None else []))


def claw(path, r, colours, cuff=None, up=None):
    """a hooked claw with a sharp back, and a cuff at its root (26 triangles, with the cuff 66).   G.claw([a, b, c], .1, HORN, cuff=GOLD)"""
    e = Stem(path, r, up, .55, .72, 4, 2.6)
    out = [solid([e.row(0), e.row(.36, 1.06), e.row(.72), e.c[-1:]], lambda i, k: ink(colours, (0, .15, .5, .95)[i + 1], 1.1 if k in (0, 3) else .86))]
    return join(out + ([cuffs(path, r, (.08,), .14, cuff, up, .55, .72, 5)] if cuff is not None else []))


# ------------------------------------------------------------------------------------------------ spines and blades

# how a blade is cut: share of its length, its front edge and its back edge (against half its width), its thickness. The last ring is the point
FINS = {
    "plate": ((0, -.85, 1.0, 1), (.24, -1.0, 1.08, .95), (.50, -.66, 1.06, .74), (.57, -.55, .60, .66), (.80, .04, .82, .40), (1, 1.12, 1.12, 0)),    # a dragon's: a notch in its back edge
    "blade": ((0, -.70, .80, 1), (.32, -1.0, .92, .9), (.68, -.34, .98, .55), (1, 1.25, 1.25, 0)),
    "leaf": ((0, -.45, .45, .7), (.36, -1, 1, 1), (.72, -.66, .66, .7), (1, 0, 0, 0)),
    "quill": ((0, -.62, .62, .8), (.40, -1, 1, 1), (.74, -.70, .70, .8), (1, 0, 0, 0)),
    "scale": ((0, -.80, .80, .9), (.52, -1, 1, 1), (1, 0, 0, 0)),
    "crescent": ((0, -.50, .60, 1), (.30, -1.0, .30, 1), (.62, -.80, .02, .8), (.86, -.05, .42, .5), (1, 1.0, 1.0, 0)),
}


def fin(at, way, back, long, wide, colours, shape="plate", thick=.28, chevron=0.0, edge=None, light=None, bend=0.0):
    """one blade with a ridge on both sides: its two halves catch the light differently (22 to 40 triangles). back = where its back edge lies,
    wide = half its width, chevron = its colours meet in a V, edge = a second colour along its front edge, light = its point is a light, bend = it curls to its side
        G.fin((0, 0, 5), (0, .5, 1), (0, 1, 0), 1.2, .4, [(0, DARK), (.6, MAIN), (1, PALE)], edge=GOLD)"""
    d = unit(way)
    b = unit(A(back, float) - d * (A(back, float) @ d))
    s = np.cross(d, b)
    rings, rows, m = (FINS[shape] if isinstance(shape, str) else shape), [], []
    for t, f, e, h in rings:
        p = A(at, float) + d * t * long + s * bend * long * t * t
        if h == 0:
            rows.append([p + b * f * wide])
            continue
        g, v = f * .58 + e * .42, d * chevron * wide * (t > 0)
        half = s * h * thick * wide
        r = [p + b * f * wide, p + b * g * wide + v + half, p + b * e * wide, p + b * g * wide + v - half]
        if edge is not None:                                # a strip along the front edge
            x = f + .30 * (e - f) * .58
            r = [r[0], p + b * x * wide + v * .5 + half * .66, r[1], r[2], r[3], p + b * x * wide + v * .5 - half * .66]
        rows.append(r)
        m.append(t)
    m, w = [0] + [(a[0] + z[0]) / 2 for a, z in zip(rings, rings[1:])], len(rows[0])

    def paint(i, k):
        if edge is not None and k in (0, 5):
            return ink(edge, m[i + 1], 1.05)
        return ink(colours, m[i + 1], 1.08 if k in ((0, 3) if w == 4 else (1, 4)) else .84)
    if light is None:
        return solid(rows, paint)
    # the point is a piece of its own that grips the rest
    return join([solid(rows[:-1], paint), solid([A(rows[-2]) * .985 + A(rows[-2]).mean(0) * .015 - d * .02 * long, rows[-1]], light)])


def crest(skin, line, count, big, colours, shape="plate", rhythm=(1, .66, .44), wide=.42, lean=.55, rise=(.66, 1.0, .55), edge=None, light=None, thick=.28, chevron=0.0, side=0.0):
    """a row of blades along a back, in the rhythm large, middle, small, high in the middle and low at the ends (40 triangles a blade).
    line = where it runs (it is laid on the skin), lean = how far they lie back, side = degrees they fall to the L side (for two rows: H.mirror)
        G.crest(body, [(0, -2, 4), (0, 0, 4.4), (0, 3, 3)], 11, 1.5, [(0, DARK), (.55, MAIN), (1, PALE)], edge=GOLD)"""
    comb = skin if isinstance(skin, H.Comb) else H.Comb(skin)
    c = F.curve(line, 40)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    size, u = A([rhythm[i % len(rhythm)] for i in range(count)], float), np.linspace(0, 1, count)
    for _ in range(3):                                      # their distances follow their sizes
        s = size * np.interp(u, (0, .4, 1), rise)
        step = np.r_[0, np.cumsum((s[1:] + s[:-1]) / 2 + .10)]
        u = step / step[-1]
    out = []
    for q, h in zip(u, s):
        p = A([np.interp(q * d[-1], d, c[:, i]) for i in range(3)])
        t = unit(A([np.interp(min(q + .03, 1) * d[-1], d, c[:, i]) - np.interp(max(q - .03, 0) * d[-1], d, c[:, i]) for i in range(3)]))
        p, n = comb.near(p)
        a = math.radians(side)
        n = unit(n - t * (n @ t))
        n = n * math.cos(a) + unit(np.cross(t, n)) * math.sin(a)
        out.append(fin(p - n * .14 * big * h, n + t * lean, t, big * h * 1.12, big * h * wide, colours, shape, thick, chevron, edge, light if h > .55 else None))
    return join(out)


def quills(skin, lines, flow, long, count, colours, wide=.11, stand=(52, 24), sizes=(1, .66, .86, .52), shape="quill", chevron=.8, thick=.5, light=None, every=3, seed=1, tips=None, both=False, ends=1.0):
    """overlapping fans of broad banded quills that sweep back over the skin (22 triangles each, with a light point 26). lines = one row of roots each, from the
    front to the back; count, long = per row or one number; stand = degrees off the skin in the first and the last row, ends = how long the outer ones of a row are;
    colours change at .40 and .74 of the length
        G.quills(body, rows, (0, 1, .2), 1.8, 7, [(0, NIGHT), (.3, NIGHT), (.31, VIOLET), (.74, VIOLET), (.75, YELLOW)], light=LIGHT)"""
    comb, rnd, out = skin if isinstance(skin, H.Comb) else H.Comb(skin), np.random.default_rng(seed), []
    for i, ln in enumerate(lines):
        c, g = (q if np.isscalar(q) else q[i] for q in (count, long))
        lift = np.interp(i, (0, max(len(lines) - 1, 1)), stand)
        for j, r in enumerate(spaced(ln, c)[0]):
            p, n = comb.near(r)
            f = A(flow(p, n) if callable(flow) else flow, float)
            n = unit(n - unit(f) * min(n @ unit(f), 0) * .85)       # at the front of a body they still sweep back
            f = unit(f - n * (f @ n))
            k = sizes[(i * 2 + j) % len(sizes)] * (1 - (1 - ends) * (2 * j / max(c - 1, 1) - 1) ** 2)
            a = math.radians(lift + (1 - k) * 22 + rnd.uniform(-4, 4))
            q = g * k * rnd.uniform(.94, 1.06)
            w = f * math.cos(a) + n * math.sin(a) + np.cross(n, f) * rnd.uniform(-.07, .07)
            o = p - unit(w) * q * .12
            on = light is not None and (i + 2 * j) % every == 0
            out.append(fin(o, w, np.cross(w, n), q * 1.12, g * wide * (.55 + .45 * k), colours, shape, thick, chevron, light=light if on else None, bend=.10))
            if tips is not None:
                tips.append(o + unit(w) * q * 1.12)
    return join(out + [mirror(q) for q in out]) if both else join(out)


def quill_fan(at, way, up, long, colours, count=7, spread=110, wide=.085, shoe=None, light=None, shape="quill", chevron=.8, thick=.5, cup=14, sizes=(1, .80), bend=.12):
    """one fan of quills out of one root, the middle one longest, large and small in turns: set several behind each other, the low ones in front
    (22 triangles a quill, with a light point 26). way = where its middle points, up = where its broad side looks, shoe = the colour of a scale over the root,
    cup = degrees its outer quills bend back      G.quill_fan((0, -.5, 3.4), (0, .7, 1), (0, -1, .7), 2.4, BANDS, 7, light=LIGHT)"""
    d = unit(way)
    n = unit(A(up, float) - d * (A(up, float) @ d))
    side, out, mid = np.cross(d, n), [], (count - 1) / 2
    for i in range(count):
        q = (i - mid) / max(mid, 1)
        a, c = math.radians(q * spread / 2), math.radians(cup) * q * q
        w = d * math.cos(a) + side * math.sin(a)
        w = w * math.cos(c) - n * math.sin(c)
        big = int(abs(i - mid)) % 2 == 0
        k = sizes[0 if big else 1] * (1 - .30 * q * q)
        o = A(at, float) + side * q * long * .10 - d * long * .10 - n * (0 if big else .05 * long)
        out.append(fin(o, w, np.cross(w, n), long * k * 1.1, long * wide * (.6 + .4 * k), colours, shape, thick, chevron, light=light if big else None, bend=bend))
    if shoe is not None:
        for q in (-1, 1, 0):
            w = unit(d + side * q * .75)
            out.append(fin(A(at, float) + n * long * (.05 + .02 * (q == 0)) - d * long * .08, unit(w + n * .12), np.cross(w, n), long * (.36 if q == 0 else .30), long * .12, shoe, "scale", .5))
    return join(out)


def thorn(at, way, long, r, colours, scale=None, count=5, bend=(0, 0, 0), light=None):
    """a bone thorn that breaks out of the hide between a ring of scales (90 triangles).   G.thorn((0, 0, 3), (0, .4, 1), 1.0, .16, BONE, scale=HIDE)"""
    p, d = A(at, float), unit(way)
    x = unit(np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0)))
    y = np.cross(d, x)
    e = Stem([p - d * long * .10, p + d * long * .5, p + d * long + A(bend, float) * long], r, None if any(bend) else y, .4, .85, 5, 1.7)
    out = [solid([e.row(0), e.row(.30), e.row(.66), e.c[-1:]], lambda i, k: ink(colours, (0, .2, .55, .95)[i + 1], 1.1 if k in (0, 4) else .88))]
    if scale is not None:
        for i in range(count):
            a = 2 * math.pi * (i + .5) / count
            o = x * math.cos(a) + y * math.sin(a)
            out.append(fin(p + o * r * .80 - d * r * .5, d + o * .62, np.cross(d, o), r * (2.1 if i % 2 else 1.7), r * .86, scale, "scale", .42))
    return join(out)


def sail(roots, tips, r, skin, bone, sag=.26, dots=None, over=1.12):
    """a sail: curved bones with a skin between them whose free edge hangs in (90 triangles a panel). skin, bone = ramps from the back to the edge,
    over = how far the bones reach out of it, dots = a colour for every second panel
        G.sail([(0, y, 3) for y in (-1, 0, 1)], [(0, -.8, 4.6), (0, .5, 5), (0, 1.8, 4.4)], .08, MEMBRANE, BONE)"""
    out, lines = [], []
    for a, b in zip(A(roots, float), A(tips, float)):
        m = (a + b) / 2 + (0, -.10 * np.linalg.norm(b - a), 0)
        lines.append([a, m, b])
        g = [a - (b - a) * .06, m, b + (b - m) * (over - 1) * 2]
        out.append(horn(g, r, bone, 0, (0, -1, .01), .35, .9, n=4))
    for i, (a, b) in enumerate(zip(lines, lines[1:])):
        e = unit(b[1] - a[1]) * r * .3                      # its edges end inside the bones
        s = F.bare([F.web([q + e for q in a], [q - e for q in b], sag, .06, 3, r * .5)[0]])
        root, top = (a[0] + b[0]) / 2, (a[2] + b[2]) / 2
        w = unit(top - root)
        cols = dots if dots is not None and i % 2 else skin
        s.c = [ink(cols, (q.mean(0) - root) @ w / np.linalg.norm(top - root), 1 + .06 * (j % 2)) for j, q in enumerate(s.q)]
        out.append(s)
    return join(out)


def scales(skin, lines, flow, long, count, colours, wide=.58, lift=9, seed=1, both=False):
    """rows of keeled scales that lie over each other like slates (14 triangles each): the first line is the lowest row, the next one covers its roots
        G.scales(neck, [[(-.6, -2, 3), (.6, -2, 3)], [(-.6, -1.7, 3.3), (.6, -1.7, 3.3)]], (0, -1, -1), .5, 5, [(0, DARK), (1, LIGHT)])"""
    comb, rnd, out = skin if isinstance(skin, H.Comb) else H.Comb(skin), np.random.default_rng(seed), []
    for i, ln in enumerate(lines):
        for r in spaced(ln, max(1, (count if np.isscalar(count) else count[i]) - (i % 2 if np.isscalar(count) else 0)))[0]:
            p, n = comb.near(r)
            f = A(flow, float)
            f = unit(f - n * (f @ n))
            a = math.radians(lift + rnd.uniform(-2, 2))
            w = f * math.cos(a) + n * math.sin(a)
            out.append(fin(p - f * long * .1 + n * .01, w, np.cross(w, n), long * rnd.uniform(.96, 1.06), long * wide, colours, "scale", .30))
    return join(out + [mirror(q) for q in out]) if both else join(out)


# ------------------------------------------------------------------------------------------------ crystals

def crystals(at, up, big, colours, count=6, spread=46, bed=None, light=None, wide=.17, seed=1):
    """a cluster that grows out of one bed: six-sided shafts with cut tips, different heights and leanings, shards at the foot, a lighter core in the
    two largest (count 6: about 230 triangles). colours = from the dark foot to the bright cut; light = the core glows
        G.crystals((0, 0, 4), (0, .3, 1), 1.6, [(0, DEEP), (.5, PINK), (1, PALE)], bed=ROCK)"""
    rnd, z = np.random.default_rng(seed), unit(up)
    x = unit(np.cross(z, (0, 1, 0) if abs(z[1]) < .9 else (1, 0, 0)))
    y, o, out = np.cross(z, x), A(at, float), []
    for i in range(count):
        a = 2.4 * i + rnd.uniform(-.3, .3)                  # the golden angle: no two stand in one line
        d = x * math.cos(a) + y * math.sin(a)
        size = (1, .78, .64, .52, .44, .36, .30, .26)[min(i, 7)] * rnd.uniform(.94, 1.06)
        lean = math.radians(5 if i == 0 else spread * (.36 + .64 * i / max(count - 1, 1)))
        w = z * math.cos(lean) + d * math.sin(lean)
        long, r = big * size, big * wide * (.42 + .58 * size)
        root = o + d * big * wide * (0 if i == 0 else 1.0 + .13 * i) - w * long * .10
        s = unit(np.cross(w, d))
        t, n = np.cross(s, w), 6 if i < 3 else 5
        q = np.arange(n) * 2 * math.pi / n + rnd.uniform(0, 1)
        ring = lambda h, k, cut, off=0: root + (s * (np.cos(q) * r * k)[:, None] + t * (np.sin(q) * r * k + r * off)[:, None]) + w * (long * 1.1 * h + np.sin(q + i) * r * cut)[:, None]     # noqa: E731,B023
        if i < 3:                                           # a shaft with a foot, a shoulder and a small slanted cut on top
            rows, lev = [ring(0, .74, 0), ring(.26, .92, 0), ring(.76, 1, .38), ring(1, .34, .22, .30)], (.0, .10, .45, .80, 1)
        else:
            rows, lev = [ring(0, .80, 0), ring(.68, 1, .4), ring(1, 0, 0, .3)[:1]], (.05, .35, .9)
        out.append(solid(rows, lambda j, k: ink(colours, lev[j + 1], (1.12, .92, 1.02, .82, .98, .88)[k % 6])))          # noqa: B023
        if i < 2:                                           # the core: a lighter slab that shows in two of its sides
            for k in (0, 3):
                f = A([rows[1][k], rows[1][(k + 1) % 6], rows[2][(k + 1) % 6], rows[2][k]])
                c, m = f.mean(0), F.normal(f)
                m = m if m @ (c - root - w * ((c - root) @ w)) > 0 else -m
                f = c + (f - c) * A([[.52], [.52], [.66], [.66]])
                out.append(solid([f - m * r * .10, f + m * r * .05], light if light is not None else (lambda j, _: ink(colours, .92, 1.06))))
    if bed is not None:
        q = np.arange(7) * 2 * math.pi / 7
        k = A([1, .80, .96, .84, 1.06, .78, .92]) * big * wide * (1.5 + .16 * count)
        rim = lambda s, h: o + x * (np.cos(q) * k * s)[:, None] + y * (np.sin(q) * k * s)[:, None] + z * (h * big * wide * (1 + .5 * np.cos(q * 3)))[:, None]     # noqa: E731
        out.append(solid([rim(1, -.9), rim(1.04, .02), rim(.62, .62), [o + z * big * wide * .9]], lambda i, j: ink(bed, .35 + .2 * i, (.7, .8, 1.0, 1.12)[min(i + 1, 3)] * (1 - .08 * (j % 2)))))
    return join(out)


# ------------------------------------------------------------------------------------------------ metal and stones, made round (0, 0, 0), look to -Y

def plaque(outline, trim, body, margin=.08, thick=.10, dome=.10, sink=.035, bend=0.0, peak=None):
    """a plate with a raised trim line round a sunk, domed field (8 triangles for each corner). outline = [(right, up), ...] in one round,
    bend = how far its sides wrap back round the body, peak = the highest place of the field
        G.plaque([(-.5, .5), (.5, .5), (.6, -.2), (0, -.7), (-.6, -.2)], GOLD, RED, bend=.4)"""
    p = A(outline, float)
    if sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p))) < 0:
        p = p[::-1]
    peak = p.mean(0) if peak is None else A(peak, float)
    e = np.roll(p, -1, 0) - p
    n = np.stack([-e[:, 1], e[:, 0]], 1) / np.linalg.norm(e, axis=1)[:, None]                # inward
    q = n + np.roll(n, 1, 0)
    q = p + q / np.maximum((q * n).sum(1), .45)[:, None] * margin
    at = lambda k, h: np.c_[k[:, 0], np.abs(k[:, 0]) ** 1.6 * bend - h, k[:, 1]]                # noqa: E731
    rows = [at(peak[None], -.02), at(p, 0), at(p, thick), at(q, thick * 1.15), at(q, thick * 1.15 - sink), at(peak[None], thick + dome)]
    return solid(rows, lambda i, k: ink(body, .45 + .5 * (k % 2) * .4, .96 + .10 * (k % 2)) if i == 4 else ink(trim, (.2, .3, .9, .1)[min(i, 3)], 1 - .05 * (k % 2)))


def stone(r, colour, n=6, high=.62):
    """a cut gem without its setting (32 triangles, with n=4 only 12): one flat colour, so that it can be a light"""
    q = np.arange(n) * 2 * math.pi / n
    ring = lambda k, h, a: np.c_[np.sin(q + a) * r * k, np.full(n, -h * r), np.cos(q + a) * r * k]                # noqa: E731
    return solid([ring(1, -.3, 0), ring(1, .12, 0), ring(.55, high, math.pi / n)] if n > 4 else [ring(1, -.3, 0), ring(.5, high, math.pi / n)], colour)


def jewel(r, colour, setting=GOLD, light=None, n=6):
    """a cut gem in its setting (64 triangles).   G.place(G.jewel(.2, (60, 130, 255)), at, out)"""
    q = np.arange(n) * 2 * math.pi / n
    ring = lambda k, h: np.c_[np.sin(q) * r * k, np.full(n, -h * r), np.cos(q) * r * k]        # noqa: E731
    gem = stone(r, light if light is not None else (0, 0, 0), n)
    if light is None:
        gem.c = [ink(colour, .5, 1.30 if F.normal(p)[1] < -.95 else 1 + .22 * F.normal(p)[2] - .12 * F.normal(p)[0]) for p in gem.q]
    return join([solid([ring(1.15, -.45), ring(1.42, .10), ring(1.18, .42)], lambda i, k: ink(setting, (.1, .3, .9, .1)[i + 1], 1 - .06 * (k % 2))), gem])


def rivet(r=.05, colours=GOLD):
    """a nail head (14 triangles)"""
    q = np.arange(4) * math.pi / 2 + .4
    ring = lambda k, h: np.c_[np.sin(q) * r * k, np.full(4, -h * r), np.cos(q) * r * k]        # noqa: E731
    return solid([ring(1, -.6), ring(1, .25), ring(.5, .9)], lambda i, k: ink(colours, (.1, .4, .95, 1)[i + 1]))


def brow(size, trim=GOLD, body=IRON, gem=(60, 130, 255), light=None, bend=.35):
    """a brow plate: a guard over the nose, two wings over the brows, a gem in the middle (170 triangles). size = half its width
        G.place(G.brow(.6, GOLD, NAVY), (0, -3.6, 5), (0, -1, .5))"""
    half = [(.24, .40), (.92, .74), (1.0, .42), (.42, .0), (.17, -.34)]
    s = size
    out = [plaque([(x * s, z * s) for x, z in [(0, .98), *half, (0, -.95), *[(-x, z) for x, z in half[::-1]]]], trim, body, .075 * s, .12 * s, .10 * s, .05 * s, bend / s ** .6, (0, .16 * s)),
           place(jewel(.17 * s, gem, trim, light), (0, -.20 * s, .22 * s))]
    return join(out)


def pauldron(size, trim=GOLD, body=IRON, lames=3, gem=None, light=None, spike=None):
    """a shoulder guard: a domed cap over plates that slide under each other (70 triangles a plate). spike = the colours of a thorn on it
        G.place(G.pauldron(.8, GOLD, NAVY, spike=BONE), shoulder, (1, -.2, .3))"""
    s, out = size, []
    for i in range(lames - 1, 0, -1):
        w, z = 1.0 - .13 * i, -.30 * i
        lame = plaque([(-.86 * w, z + .22), (.86 * w, z + .22), (.92 * w, z - .16), (.46 * w, z - .42), (0, z - .54), (-.46 * w, z - .42), (-.92 * w, z - .16)], trim, body, .07, .10, .06, .04, .46)
        out.append(place(lame, (0, .05 * s * i, 0), size=s))
    cap = plaque([(-.98, .0), (-.80, .52), (-.34, .84), (.34, .84), (.80, .52), (.98, .0), (.52, -.34), (0, -.48), (-.52, -.34)], trim, body, .09, .12, .34, .05, .46, (0, .20))
    out.append(place(cap, (0, -.04 * s, 0), size=s))
    if spike is not None:
        out.append(thorn((0, -.40 * s, .20 * s), (0, -1, .25), .9 * s, .17 * s, spike, trim, 5, (0, 0, .28)))
    elif gem is not None or light is not None:
        out.append(place(jewel(.19 * s, gem, trim, light), (0, -.46 * s, .20 * s), (0, -1, .1)))
    return join(out)


def chest(size, trim=GOLD, body=IRON, gem=(60, 130, 255), light=None, bend=.42):
    """a chest plate: a shield with a second smaller one on it, a set gem and four rivets (250 triangles). size = half its width
        at, out = G.spot(body, (0, -1.6, 3), (0, 1, 0), 180);  G.place(G.chest(.7), (0, -2.2, 2.9), (0, -1, -.2))"""
    s = size
    big = [(0, .60), (.46, .84), (.98, .56), (.90, -.10), (.52, -.72), (0, -1.10)]
    low = [(0, .40), (.40, .50), (.52, .10), (.30, -.42), (0, -.74)]
    ring = lambda h, k: [(x * s * k, z * s * k) for x, z in h + [(-x, z) for x, z in h[-2:0:-1]]]        # noqa: E731
    out = [plaque(ring(big, 1), trim, body, .09 * s, .13 * s, .10 * s, .05 * s, bend / s ** .6),
           place(plaque(ring(low, .92), trim, ink(body, .3, .80), .07 * s, .12 * s, .10 * s, .04 * s, bend / s ** .6), (0, -.13 * s, 0))]
    out.append(place(jewel(.21 * s, gem, trim, light), (0, -.33 * s, -.04 * s)))
    for x, z in ((.74, .46), (.68, -.16)):
        for k in (1, -1):
            out.append(place(rivet(.065 * s, trim), (x * s * k, (x * s) ** 1.6 * bend / s ** .6 - .13 * s, z * s), (.35 * k, -1, 0)))
    return join(out)


def greave(size, trim=GOLD, body=IRON, bend=1.0, gem=None, light=None):
    """a shin guard with a pointed knee and a cross bar (190 triangles). size = half its height
        at, out = G.spot(shin_skin, middle, knee - hock, 180);  G.place(G.greave(.6), at + out * .05, out, knee - hock)"""
    s = size
    q = plaque([(0, 1.12), (.40, .74), (.46, .10), (.36, -.70), (.56, -1.0), (0, -.86), (-.56, -1.0), (-.36, -.70), (-.46, .10), (-.40, .74)], trim, body, .07, .10, .12, .04, bend, (0, .1))
    bar = plaque([(-.50, .10), (0, .22), (.50, .10), (.50, -.10), (0, .02), (-.50, -.10)], trim, trim, .05, .08, .02, .01, bend)
    out = [place(q, size=s), place(bar, (0, -.13 * s, -.34 * s), size=s * 1.04)]
    out.append(place(jewel(.12 * s, gem, trim, light), (0, -.20 * s, .52 * s)) if gem is not None or light is not None else place(rivet(.12 * s, trim), (0, -.16 * s, .56 * s)))
    return join(out)


def tail_blade(at, way, up, size, colours, trim=GOLD, light=None):
    """a double axe at the end of a tail: two crescents, a point between them and a ringed cuff (180 triangles)
        G.tail_blade(tip, (0, 1, .2), (0, 0, 1), 1.0, STEEL)"""
    p, d, u = A(at, float), unit(way), unit(up)
    out = [fin(p + d * size * .28 + u * k * size * .06, u * k + d * .30, d * -1, size * .92, size * .40, colours, "crescent", .22, edge=trim) for k in (1, -1)]
    out.append(fin(p, d, u, size * 1.25, size * .16, colours, "leaf", .8, light=light))
    path = [p - d * size * .22, p + d * size * .15, p + d * size * .52]
    out.append(cuffs(path, size * .15, (.16, .52, .88), .20, trim, u, .1, 1.0))
    return join(out)


def crown(r, high, colours=GOLD, gem=(230, 40, 70), points=5, light=None, tilt=0):
    """a crown: a rim, tall and short points out of one piece, gems on the rim and balls on the tall points (240 triangles). r = its half width
        G.place(G.crown(.5, .5), (0, -3, 5.6), (0, -1, .1))"""
    n = points * 2
    q = np.arange(n) * 2 * math.pi / n
    top = A([1.0 if k % 2 == 0 else .42 for k in range(n)])
    ring = lambda k, z: np.c_[np.sin(q) * r * k, -np.cos(q) * r * k, z * np.ones(n)]            # noqa: E731
    rows = [ring(1.10, 0), ring(1.10, .26 * high), ring(1.0, .30 * high), ring(1.0 + .16 * top, top * high), ring(.90 + .16 * top, top * high * .97), ring(.86, 0)]
    out = [solid(rows, lambda i, k: ink(colours, (.85, .95, .55, 1, .15, .1)[i], 1 - .08 * (k % 2)), loop=True)]
    for k in range(n):
        d = A((math.sin(q[k]), -math.cos(q[k]), 0))
        if k % 2 == 0:
            out.append(place(stone(.09 * r + .05 * high, ink(colours, 1), 4), d * r * 1.14 + (0, 0, high * 1.02), d))
            out.append(place(stone(.13 * r, light if light is not None else gem, 4), d * r * 1.08 + (0, 0, .15 * high), d))
    out = join(out)
    return place(out, look=(0, -math.cos(math.radians(tilt)), math.sin(math.radians(tilt)))) if tilt else out


def halo(r, colours=GOLD, rays=8, light=None, wide=.13, flat=False):
    """a ring of light behind a head, or flat over it (flat=True): a bevelled ring with long and short rays (96 triangles and 14 a ray)
        G.place(G.halo(1.1, light=LIGHT), (0, -2.4, 5.4), (0, -1, .1))"""
    n = 12
    q = np.arange(n) * 2 * math.pi / n
    ring = lambda k, y: np.c_[np.sin(q) * r * k, np.full(n, y * r), np.cos(q) * r * k]            # noqa: E731
    out = [solid([ring(1 - wide, 0), ring(1, -wide * .7), ring(1 + wide, 0), ring(1, wide * .7)], light if light is not None else (lambda i, k: ink(colours, (.95, .5, .2, .4)[i], 1 - .06 * (k % 2))), loop=True)]
    for i in range(rays):
        a = 2 * math.pi * i / rays
        d = A((math.sin(a), 0, math.cos(a)))
        out.append(fin(d * r * (1 + wide * .7), d, np.cross(d, (0, 1, 0)), r * (.52 if i % 2 == 0 else .30), r * .10, colours, "scale", .7))
    out = join(out)
    return place(out, look=(0, 0, 1), up=(0, 1, 0)) if flat else out


# ------------------------------------------------------------------------------------------------ what is laid round a body

def girth(skin, mid, axis=(0, 1, 0), wide=.4):
    """a tight string round the body: -> fn(angle) -> (place, the way out). mid must lie inside the body, axis = along the body;
    angle: 0 = the top, 90 = the creature's L flank, 180 = below. Round something upright (a neck, a leg) 0 = behind and 180 = in front"""
    a, m = unit(axis), A(mid, float)
    u = A((0, 0, 1.0)) if abs(a[2]) < .8 else A((0, 1.0, 0))
    u = unit(u - a * (u @ a))
    s = np.cross(a, u)
    s = s if s[0] > 0 else -s
    cut = [c for c in (F.clip(q, [(m + a * wide / 2, a), (m - a * wide / 2, -a)])[0] for q in skin.q) if c is not None]
    assert cut, "no body at this place"
    p = np.unique(np.round(np.stack([(np.vstack(cut) - m) @ s, (np.vstack(cut) - m) @ u], 1), 5), axis=0)
    hull = []
    for way in (p, p[::-1]):                                # the convex line round all places
        h = []
        for c in way:
            while len(h) > 1 and np.cross(h[-1] - h[-2], c - h[-1]) <= 1e-12:
                h.pop()
            h.append(c)
        hull += h[:-1]
    hull = A(hull)
    e = np.roll(hull, -1, 0) - hull
    n = np.stack([e[:, 1], -e[:, 0]], 1) / np.linalg.norm(e, axis=1)[:, None]
    far = (n * hull).sum(1)
    assert far.min() > 0, "the middle lies outside the body"

    def on(angle):
        d = A((math.sin(math.radians(angle)), math.cos(math.radians(angle))))
        k = n @ d
        t = np.where(k > 1e-9, far / np.maximum(k, 1e-9), np.inf)
        o = s * d[0] + u * d[1]
        near = unit(sum(n[i] * w for i, w in enumerate(np.exp(-(t - t.min()) / (.12 * t.min()))) if np.isfinite(t[i])))
        return m + o * t.min(), s * near[0] + u * near[1]
    return on


def spot(skin, mid, axis=(0, 1, 0), angle=0, wide=.4):
    """-> (place, the way out) on the body, where a gem, a bell or a bag sits"""
    return girth(skin, mid, axis, wide)(angle)


def strap(skin, mid, axis=(0, 1, 0), wide=.3, colours=LEATHER, trim=None, thick=.07, k=14, round_=False):
    """a belt pulled tight round a body, neck, leg or tail (112 triangles, with trim 168). trim = the colour of both its edges
        G.strap(body, (0, .4, 2.4), (0, 1, 0), .4, LEATHER, GOLD)          axis = along the body part"""
    on, a = girth(skin, mid, axis, wide * 1.05), unit(axis)
    sec = [(-.5, -.04), (-.5, 1), (.5, 1), (.5, -.04)] if trim is None else [(-.5, -.04), (-.5, 1.25), (-.30, 1.0), (.30, 1.0), (.5, 1.25), (.5, -.04)]
    if round_:
        sec = [(-.5, -.04), (-.22, 1.2), (.22, 1.2), (.5, -.04)]
    rows = []
    for i in range(k):
        p, _ = on(i * 360 / k)
        o = unit(p - A(mid, float))
        over = 1 / math.cos(math.pi / k)                    # the straight pieces between the corners must not cut into the body
        c = A(mid, float) + (p - A(mid, float)) * over
        rows.append([c + a * x * wide + o * (h * thick if h > 0 else h) for x, h in sec])
    n = len(sec)

    def paint(i, j):
        if round_:
            return ink(colours, (.3, .95, .45, .1)[j], 1 - .06 * (i % 2))
        if trim is not None and j in (0, 1, 3, 4):
            return ink(trim, (.35, .9, 0, .8, .35)[j], 1 - .06 * (i % 2))
        return ink(colours, .5 if j < n - 1 else .1, 1 - .10 * (i % 2))
    return solid(rows, paint, loop=True)


def lames(skin, line, count, half, colours, trim=GOLD, thick=.12, rivets=True, k=6):
    """segmented plates over a back or a tail: each slides under the one before it and ends in a raised trim line, a rivet at both ends (108 triangles each).
    line = two places inside the body, front and back; half = degrees they reach down on each side      G.lames(body, [(0, -1.5, 2.6), (0, 1.8, 2.4)], 5, 80, STEEL)"""
    a, b, out = A(line[0], float), A(line[-1], float), []
    x, long = unit(b - a), np.linalg.norm(b - a) / count
    over = 1 / math.cos(math.radians(half / k))
    for i in range(count):
        m = a + x * long * (i + .5)
        on, rows = girth(skin, m, x, long * 1.2), []
        for q in np.linspace(-half, half, k + 1) * (1 - .05 * (i % 2)):       # in turns, so that no two ends lie in one plane
            p = m + (on(q)[0] - m) * over
            o = unit(p - m)
            rows.append([p + x * long * u + o * (h * thick if h > 0 else h) for u, h in ((-.55, -.05), (-.55, .30), (.28, 1.0), (.36, 1.35), (.55, 1.25), (.55, -.05))])
        out.append(solid(rows, lambda j, e: ink(trim, .5 + .2 * (e == 3), 1 - .06 * (j % 2)) if e in (2, 3, 4) else ink(colours, .55 if e < 2 else .1, 1.05 - .10 * (j % 2))))
        for q in (-half * .86, half * .86) if rivets else ():
            p, o = on(q)
            out.append(place(rivet(long * .09, trim), m + (p - m) * over + o * thick * .75 - x * long * .05, o, x))
    return join(out)


def belt(skin, mid, axis=(0, 1, 0), wide=.32, colours=LEATHER, trim=GOLD, gem=None, light=None, jewels=(90, -90), buckle=180):
    """a strap with a buckle and set jewels (about 330 triangles).   G.belt(body, (0, .4, 2.4), gem=BLUE, jewels=(60, 120, -60, -120))"""
    out, on = [strap(skin, mid, axis, wide, colours, trim)], girth(skin, mid, axis, wide)
    for q in jewels if gem is not None or light is not None else ():
        p, o = on(q)
        out.append(place(jewel(wide * .34, gem, trim or GOLD, light), p + o * .08, o, axis))
    if buckle is not None:
        p, o = on(buckle)
        w = wide * .62
        out.append(place(plaque([(-w, w), (w, w), (w * 1.2, 0), (w, -w), (-w, -w), (-w * 1.2, 0)], trim or GOLD, colours, w * .30, .13, .02, .05), p, o, axis))
    return join(out)


def neck_rings(skin, line, count=3, wide=.2, colours=GOLD, thick=.10, light=None):
    """a stack of heavy rings round a neck, a leg or a trunk, along a line inside it (112 triangles each).   G.neck_rings(neck, [(0, -2, 3), (0, -2.6, 3.8)], 3)"""
    c, out = A(line, float), []
    d = unit(c[-1] - c[0])
    for i in range(count):
        m = c[0] + (c[-1] - c[0]) * i / max(count - 1, 1)
        out.append(strap(skin, m, d, wide, colours, None, thick * (1.2 if i % 2 == 0 else .8), round_=True))
        if light is not None and i % 2 == 0:
            p, o = spot(skin, m, d, 180, wide)
            out.append(place(stone(wide * .34, light), p + o * thick * 1.1, o, d))
    return join(out)


def cloth(skin, line, half, colours, trim=GOLD, point=.16, lift=.05, stripe=None, steps=9):
    """a cloth that lies over a back and hangs down on both sides, with a sewn border (176 triangles). line = two places inside the body, front
    and back; half = degrees it reaches down on each side (or (L, R)); point = how far its hem hangs in a tip; stripe = a second colour in its middle
        G.cloth(body, [(0, -.8, 2.6), (0, 1, 2.6)], 96, RED, GOLD)"""
    a, b = A(line[0], float), A(line[-1], float)
    v = A([0, .11, .5, .89, 1])
    span = np.linalg.norm(b - a)
    ons = [girth(skin, a + (b - a) * q, b - a, span * .30) for q in v]
    u = np.r_[-1, np.linspace(-.9, .9, steps - 2), 1]
    over = 1 / math.cos(math.radians(half * .9 / (steps - 3)))       # the straight pieces between the corners must not cut into the back
    rows = []
    for q in u:
        ring, under = [], []
        for on, w, m in zip(ons, v, (a + (b - a) * t for t in v)):
            ang = half * q * (1 + point * (1 - abs(2 * w - 1)) * abs(q) ** 3)
            p, _ = on(ang)
            o = unit(p - m)
            p = m + (p - m) * over
            fold = .035 * span * math.sin(w * 3 * math.pi) * abs(q) ** 2
            ring.append(p + o * (lift + max(fold, 0)))
            under.append(p - o * .03)
        rows.append(ring + under[::-1])

    def paint(i, k):
        if i < 0 or i >= len(u) - 1 or k in (0, 3, 4, 9) or i in (0, len(u) - 2):
            return ink(trim, .55, 1.0 - .08 * (i % 2))
        if k > 4:
            return ink(colours, .1, .7)
        return ink(stripe if stripe is not None and abs(u[i] + u[i + 1]) < .35 else colours, .5, 1.0 - .09 * ((i + k) % 2))
    return solid(rows, paint)


def tassel(size, colours, metal=GOLD):
    """a tassel that hangs down from (0, 0, 0) (28 triangles)"""
    q = np.arange(4) * math.pi / 2
    ring = lambda k, z: np.c_[np.sin(q) * size * k, -np.cos(q) * size * k, np.full(4, z * size)]                # noqa: E731
    return solid([ring(.14, .08), ring(.18, -.22), ring(.24, -.62), ring(.15, -1.0)], lambda i, k: ink(metal, .7, 1 - .1 * (k % 2)) if i < 1 else ink(colours, .45, 1.1 - .22 * (k % 2)))


def seat(size, leather=LEATHER, trim=GOLD, gem=None, light=None):
    """the seat of a saddle, front to -Y, its foot at z = 0 (150 triangles): a horn in front, a hollow, a high back with a trim, a rolled blanket behind it"""
    prof = ((-.62, .20, .34), (-.52, .30, .50), (-.24, .40, .20), (.16, .46, .20), (.42, .44, .46), (.58, .36, .66), (.66, .30, .60))      # along, half width, height
    ring = lambda y, w, h, k=1.0, b=-.12: A([(-w * 1.15 * k, y, b), (-w * k, y, h * .62), (-w * .50 * k, y, h), (w * .50 * k, y, h), (w * k, y, h * .62), (w * 1.15 * k, y, b)]) * size      # noqa: E731
    out = [solid([ring(*p) for p in prof], lambda i, k: ink(leather, (.3, .35, .75, .8, .6, .9, .3, .2)[i + 1], 1.08 if k == 2 else .92))]
    y, w, h = prof[5]
    out.append(solid([ring(y - .05, w, h, 1.10, .1), ring(y - .02, w, h * 1.09, 1.14, .1), ring(y + .11, w, h * 1.05, 1.12, .1)], lambda i, k: ink(trim, .5 + .2 * i, 1 - .06 * (k % 2))))
    out.append(claw(A([(0, -.52, .40), (0, -.66, .66), (0, -.60, .86)]) * size, .12 * size, trim))
    if gem is not None or light is not None:
        out.append(place(jewel(.11 * size, gem, trim, light), A((0, -.66, .30)) * size, (0, -1, .2)))
    q = np.arange(6) * math.pi / 3
    roll = lambda x, k: np.c_[np.full(6, x), .88 + np.sin(q) * .15 * k, .17 + np.cos(q) * .15 * k] * size          # noqa: E731
    out.append(solid([roll(-.62, .55), roll(-.60, 1), roll(.60, 1), roll(.62, .55)], lambda i, k: ink(trim if i in (-1, 3) else (222, 206, 176), .3, 1.04 - .12 * (k % 2))))
    for x in (-.34, .34):
        out.append(solid([roll(x - .05, 1.14), roll(x + .05, 1.14)], lambda i, k: ink(leather, .3)))
    return join(out)


def saddle(skin, mid, long=1.6, size=.8, half=92, colours=(150, 34, 60), trim=GOLD, leather=LEATHER, gem=(60, 130, 255), light=None, stripe=None, tassels=True, seat_=True):
    """a cloth, a belt under the belly, a seat with a rolled blanket, jewels and tassels at the corners (about 700 triangles; tassels=False: 590, and seat_=False: 370).
    mid = inside the body below the seat, long = the cloth from front to back, size = the seat
        G.saddle(body, (0, .3, 2.6), 1.8, .8, colours=ROYAL)"""
    m, a = A(mid, float), A((0, 1.0, 0))
    out = [cloth(skin, [m - a * long / 2, m + a * long / 2], half, colours, trim, stripe=stripe), strap(skin, m, a, .22 * size + .06, leather, None, .11)]
    for q in (1, -1):
        p, o = spot(skin, m, a, q * half * .74, long * .4)
        out.append(place(jewel(.15 * size + .04, gem, trim, light), p + o * .10, o))
        if tassels:
            for y in (-.44, .44):
                p, o = spot(skin, m + a * y * long, a, q * half * .98, long * .2)
                out.append(place(tassel(.42 * size, colours, trim), p + o * .12))
    if seat_:
        p, _ = spot(skin, m, a, 0, long * .5)
        out.append(place(seat(size, leather, trim), p + (0, 0, .10)))
    return join(out)


# ------------------------------------------------------------------------------------------------ things that tell a story

def chain(path, link=.26, colours=IRON, wide=.62, thick=.17):
    """a hanging chain: links that go through each other (36 triangles each).   G.chain([(1, 0, 3), (1.2, 0, 2.4), (1.1, 0, 1.8)], .3)"""
    c = F.curve(path, 40)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    n = max(2, int(round(d[-1] / (link * .68))))
    t, up, side = ways(c, (0, -1, .01) if abs(unit(c[1] - c[0])[1]) < .9 else (0, 0, 1))
    out = []
    for i in range(n):
        s = (i + .5) / n * d[-1]
        p, w, u, v = (unit(q) if j else q for j, q in enumerate(A([np.interp(s, d, m[:, k]) for k in range(3)]) for m in (c, t, up, side)))
        a, b = (u, v) if i % 2 else (v, u)                  # a = the broad side of this link
        r, h = link * .5, link * thick
        ring = [(math.cos(q) * r * (1.0 if abs(math.cos(q)) > .9 else .92), math.sin(q) * r * wide) for q in np.arange(6) * math.pi / 3]
        rows = [[p + (w * x + a * y) * (1 - .34), p + w * x + a * y + b * h * .55, p + w * x + a * y - b * h * .55] for x, y in ring]
        out.append(solid(rows, lambda j, k: ink(colours, (.75, .35, .15)[k], 1 - .10 * (j % 2)), loop=True))
    return join(out)


def bell(size, colours=GOLD, slit=(60, 34, 30)):
    """a round bell that hangs down from (0, 0, 0) (90 triangles).   G.place(G.bell(.4), p, (0, -1, 0))"""
    q = np.arange(8) * math.pi / 4 + math.pi / 8
    ring = lambda k, z: np.c_[np.sin(q) * size * k, -np.cos(q) * size * k, np.full(8, z * size)]        # noqa: E731
    out = [solid([ring(.13, .10), ring(.16, -.10), ring(.46, -.34), ring(.52, -.62), ring(.44, -.92), ring(.16, -1.08)], lambda i, k: ink(colours, (.2, .4, .95, .6, .45, .3, .2)[i + 1], 1 - .06 * (k % 2))),
           solid([ring(.555, -.56), ring(.575, -.62), ring(.545, -.69)], lambda i, k: ink(colours, .1, 1.1 - .1 * (k % 2)))]
    out.append(solid([[(x * size, -y * size, z * size) for x, z in ((-.05, -.72), (.05, -.72), (.10, -.86), (0, -.94), (-.10, -.86))] for y in (.3, .535)], lambda i, k: A(slit, float)))
    return join(out)


def tag(size, colours=GOLD, gem=None, light=None):
    """a pendant that hangs down from (0, 0, 0): a pointed plate with a stone (90 triangles)"""
    s = size
    q = plaque([(0, .0), (.34, -.16), (.42, -.52), (0, -1.0), (-.42, -.52), (-.34, -.16)], colours, colours, .07, .10, .03, .03)
    return join([place(q, size=s), place(jewel(.15 * s, gem if gem is not None else (60, 130, 255), colours, light), (0, -.14 * s, -.46 * s))])


def collar(skin, mid, axis, wide=.34, leather=LEATHER, metal=GOLD, hang="bell", size=.5, studs=6, gem=None, light=None, front=180, spikes=False):
    """a collar with studs (or spikes) and a bell or pendant that hangs from it (about 340 triangles). axis = along the neck, front = the angle of its throat
        G.collar(neck, (0, -2.2, 3.4), (0, -.6, .8), hang="tag", light=LIGHT)"""
    on, out = girth(skin, mid, axis, wide), [strap(skin, mid, axis, wide, leather, metal, .09)]
    for i in range(studs):
        p, o = on(front + 360 * (i + 1) / (studs + 1))
        out.append(thorn(p + o * .07, o, wide * 1.1, wide * .20, metal, None) if spikes else place(rivet(wide * .20, metal), p + o * .11, o, axis))
    p, o = on(front)
    k = unit(A((o[0], o[1], min(o[2], 0) * .3)))
    if hang:
        thing = bell(size, metal) if hang == "bell" else tag(size, metal, gem, light)
        out += [place(plaque([(-.16, .16), (.16, .16), (.16, -.16), (-.16, -.16)], metal, metal, .05, .10, .02, .02), p + o * .03, o, axis, wide * 2.2),
                place(thing, p + k * (.16 + (.30 * size if hang == "bell" else .02)) - A((0, 0, wide * (.55 if hang == "bell" else .25))), k)]
        if hang == "bell":
            out.append(chain([p + o * .12, p + k * (.14 + .15 * size) - A((0, 0, wide * .22)), p + k * (.16 + .30 * size) - A((0, 0, wide * .62))], .30 * size, metal, .7, .22))
    return join(out)


def banner(high=3.0, wide=1.1, long=1.6, cloth_=(150, 34, 60), trim=GOLD, wood=WOOD, metal=GOLD, sign=None, light=None):
    """a war banner on a pole that stands on (0, 0, 0): a bound pole, a cross bar, a cloth that waves and ends in two tails (about 260 triangles).
    sign = the colour of a star on it.   G.place(G.banner(3, sign=PALE), top_of_the_back, (0, -1, 0), (0, .25, 1))"""
    q = np.arange(6) * math.pi / 3
    ring = lambda z, r, x=0.0: np.c_[x + np.sin(q) * r, np.cos(q) * r, np.full(6, z)]                        # noqa: E731
    r = .045 * high ** .5
    out = [solid([ring(-.2, r), ring(high, r * .85)], lambda i, k: ink(wood, .3 + .2 * (k % 3)))]
    out += [solid([ring(z * high, r * 1.1), ring(z * high + .02, r * 1.5), ring(z * high + .10, r * 1.1)], lambda i, k: ink(metal, .5 + .2 * i, 1 - .08 * (k % 2))) for z in (.08, .46, .86)]
    out.append(fin((0, 0, high - .02), (0, 0, 1), (1, 0, 0), .16 * high, .055 * high, metal, "leaf", .5))
    bar = high * .93
    out.append(solid([np.c_[np.full(5, x), -r * 1.6 + np.sin(np.arange(5) * 1.2566) * r * .75, bar + np.cos(np.arange(5) * 1.2566) * r * .75] for x in (-wide * .60, wide * .60)], lambda i, k: ink(wood, .6 - .1 * (k % 2))))
    x, z = A([-.5, -.42, 0, .42, .5]) * wide, A([0, .10, .40, .72, 1.0])
    rows = []
    for t in z:                                             # rows from the bar down; the last one is cut into two tails
        drop = A([1, .93, .72, .93, 1]) if t == 1 else np.ones(5)
        wave = -r * 1.6 - .10 * long * math.sin(t * 5.2) * t
        top = np.c_[x * (1 - .06 * t), np.full(5, wave) + .03 * long * np.cos(x / wide * 6) * t, bar - r * .3 - t * drop * long]
        rows.append(np.vstack([top - (0, .025, 0), (top + (0, .025, 0))[::-1]]))
    out.append(solid(rows, lambda i, k: ink(trim, .5 + .1 * (k % 2)) if k in (0, 3, 4, 5, 8, 9) or i in (-1, 0, 4) else ink(cloth_, .5, 1.06 - .13 * ((i + k) % 2))))
    if sign is not None or light is not None:
        t = .52
        s = F.bare([F.gem((0, -r * 1.6 - .10 * long * math.sin(t * 5.2) * t - .03 * long * t - .02, bar - t * long * .92), (0, -1, 0), 4, wide * .27, wide * .085, .06)])
        s.c = [ink(light if light is not None else sign, .5)] * len(s.q)
        out.append(s)
    return join(out)


def satchel(size, colours=LEATHER, metal=GOLD, scroll=(236, 220, 184)):
    """a bag that hangs flat on a flank, its flap closed with a buckle, a scroll under it (150 triangles).   p, o = G.spot(body, mid, angle=80); G.place(G.satchel(.6), p, o)"""
    s = size
    box = lambda pts, y0, y1, k: [A([(x, -y0, z) for x, z in pts]) * s, A([(x, -y1, z) for x, z in pts]) * s, A([(x * k, -y1 - .06, z * k) for x, z in pts]) * s]        # noqa: E731
    out = [solid(box([(-.5, .34), (.5, .34), (.56, -.30), (.40, -.48), (-.40, -.48), (-.56, -.30)], -.06, .24, .84), lambda i, k: ink(colours, .35 + .12 * i, 1 - .06 * (k % 2))),
           solid(box([(-.55, .42), (.55, .42), (.57, .06), (0, -.24), (-.57, .06)], -.02, .34, .86), lambda i, k: ink(colours, .8, 1 - .08 * (k % 2))),
           place(plaque([(-.12, .12), (.12, .12), (.12, -.14), (-.12, -.14)], metal, colours, .04, .08, .01, .03), A((0, -.36, -.12)) * s, size=s)]
    q = np.arange(6) * math.pi / 3
    roll = lambda x, k: np.c_[np.full(6, x), -.15 + np.sin(q) * .12 * k, .50 + np.cos(q) * .12 * k] * s          # noqa: E731
    out.append(solid([roll(-.62, 1), roll(.62, 1)], lambda i, k: ink(scroll, .5, 1.02 - .10 * (k % 2) - .2 * (i != 0))))
    out += [solid([roll(x - .04, 1.16), roll(x + .04, 1.16)], lambda i, k: ink(metal, .5)) for x in (-.36, .36)]
    return join(out)


def laurel(r, colours=((0, (60, 120, 60)), (1, (168, 222, 96))), berries=GOLD, leaves=6, gap=36):
    """a laurel wreath that lies round a head, open in front (480 triangles).   G.place(G.laurel(.6), top_of_the_head, (0, -1, 0))"""
    out = []
    colours = list(colours)
    for s in (1, -1):
        for i in range(leaves):
            a = math.radians(180 - (180 - gap) * (i + .2) / leaves)                 # from the back to the brow
            p = A((math.sin(a) * s, -math.cos(a), 0)) * r
            t = A((-math.cos(a) * s, -math.sin(a), 0)) * -1
            t = t if t[1] < 0 or i < 2 else -t
            o = unit(p)
            for k in (1, -1):
                out.append(fin(p, t + o * .42 * (k > 0) + A((0, 0, .55 * k)), o * k + A((0, 0, .8)), r * .46, r * .15, colours, "scale", .35))
            if i % 2 and berries is not None:
                out.append(place(stone(r * .06, ink(berries, .7), 4), p + o * r * .09, o))
        rod = [A((math.sin(a) * s, -math.cos(a), 0)) * r for a in np.radians(np.linspace(184, gap * .8, 5))]
        out.append(solid([[p + unit(p) * r * .025, p + (0, 0, r * .03), p - unit(p) * r * .025, p - (0, 0, r * .03)] for p in rod], lambda i, k: ink(colours, 0)))
    return join(out)


def earring(size, metal=GOLD, gem=(230, 40, 70), light=None):
    """a ring with a drop stone that hangs from (0, 0, 0) (90 triangles).   G.place(G.earring(.3), tip_of_the_ear, (0, -1, 0))"""
    q = np.arange(8) * math.pi / 4
    ring = lambda k, y: np.c_[np.sin(q) * k, np.full(8, y), np.cos(q) * k - .30] * size                    # noqa: E731
    p = np.arange(5) * 2 * math.pi / 5
    drop = lambda k, z: np.c_[np.sin(p) * k, -np.cos(p) * k, np.full(5, z)] * size                        # noqa: E731
    return join([solid([ring(.26, 0), ring(.32, -.07), ring(.38, 0), ring(.32, .07)], lambda i, k: ink(metal, (.8, .6, .3, .3)[i]), loop=True),
                 solid([drop(.05, -.62), drop(.12, -.70), drop(.05, -.80)], lambda i, k: ink(metal, .6)),
                 solid([A((0, 0, -.74 * size)), drop(.19, -1.02), A((0, 0, -1.34 * size))], light if light is not None else (lambda i, k: ink(gem, .5, 1.25 - .35 * i - .12 * (k % 2))))])


def ribbon(path, wide, colours, up=(0, 0, 1), curl=70, tail=True, steps=7):
    """a band of cloth that turns as it flies, its end cut into a V (70 triangles).   G.ribbon([(0, 2, 3), (.3, 3, 3.4), (0, 4, 3)], .16, RED)"""
    c = F.curve(path, steps)
    t, n, s = ways(c, up)
    rows = []
    for i, p in enumerate(c):
        a = math.radians(curl * math.sin(i / steps * 2 * math.pi))
        b, h = s[i] * math.cos(a) + n[i] * math.sin(a), n[i] * math.cos(a) - s[i] * math.sin(a)
        w = wide * (.55 + .45 * min(1, 2.2 * i / steps))
        back = t[i] * wide * 1.1 if i == steps and tail else 0
        rows.append([p + b * w + h * wide * .05, p - back + h * wide * .20, p - b * w + h * wide * .05, p - b * w - h * wide * .12, p - back - h * wide * .02, p + b * w - h * wide * .12])
    return solid(rows, lambda i, k: ink(colours, i / steps, (1.08, .92, .8, .80, .92, .8)[k]))


def bow(size, colours, knot=None):
    """a tied bow with two tails, for a neck or a horn (170 triangles).   G.place(G.bow(.5, RED, GOLD), p, o)"""
    s, out = size, []
    for k in (1, -1):
        loop = [(k * x, -y, z) for x, y, z in ((.05, .10, 0), (.40, .24, .26), (.72, .14, .10), (.40, .06, -.12), (.02, .08, 0))]
        c = F.curve(A(loop) * s, 6)
        out.append(solid([[p + (0, -.16 * s * w, .02 * s), p + (0, .10 * s * w, .05 * s), p + (0, .10 * s * w, -.05 * s)] for p, w in zip(c, (.4, .9, 1.1, 1.2, 1.1, .9, .4))], lambda i, j: ink(colours, .3 + .1 * i, 1 - .12 * j)))
        out.append(ribbon(A([(k * .04, -.08, -.02), (k * .22, -.20, -.40), (k * .30, -.10, -.86)]) * s, .16 * s, colours, (0, -1, .1), 20, steps=4))
    out.append(place(rivet(.17 * s, knot if knot is not None else colours), (0, -.12 * s, .02 * s)))
    return join(out)


# our own star signs as lines through points, all inside -.4 to .4 across and -.5 to .5 up; never letters of a real runic alphabet (some are hate symbols)
SIGNS = {"star": [[(0, .5), (.12, .12), (.38, 0), (.12, -.12), (0, -.5), (-.12, -.12), (-.38, 0), (-.12, .12), (0, .5)]],
         "moon": [[(.20, .48), (-.14, .34), (-.30, 0), (-.14, -.34), (.20, -.48)], [(.20, .48), (.02, .24), (-.04, 0), (.02, -.24), (.20, -.48)]],
         "dipper": [[(-.34, .48), (-.14, .32), (-.04, .08), (.02, -.14)], [(.02, -.14), (-.08, -.42), (.26, -.48), (.34, -.12), (.02, -.14)]],
         "drop": [[(0, .5), (.24, -.06), (.16, -.36), (0, -.48), (-.16, -.36), (-.24, -.06), (0, .5)]],
         "eye": [[(-.38, 0), (-.20, .17), (0, .23), (.20, .17), (.38, 0), (.20, -.17), (0, -.23), (-.20, -.17), (-.38, 0)], [(-.07, 0), (.07, 0)]]}      # round: a diamond would be a rune


def band(line, w, high, light):
    """a line of a sign as one closed band with mitred corners, w = half its width, high = (its top, its bottom) along y; first point = last point: a ring"""
    p = A(line, float)
    ring = np.linalg.norm(p[0] - p[-1]) < 1e-9
    p = p[:-1] if ring else p
    d = np.diff(np.vstack([p, p[:1]]) if ring else p, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    n, rows = np.c_[-d[:, 1], d[:, 0]], []
    for i, q in enumerate(p):
        a, b = (n[i - 1], n[i]) if ring else (n[max(i - 1, 0)], n[min(i, len(n) - 1)])
        m = unit(a + b) * w / max(unit(a + b) @ a, .34)     # no corner longer than three times the width
        rows.append([(q[0] + s * m[0], y, q[1] + s * m[1]) for s, y in ((-1, high[1]), (-1, high[0]), (1, high[0]), (1, high[1]))])
    return solid(rows, light, loop=ring)


def runes(mid, r, count, size, rock, light, up=.0, seed=1, both=False):
    """standing stones that float in a ring round the creature, each with one of our star signs (90 to 110 triangles a stone); put them on a "float" part
        stone, glow = G.split(G.runes((0, 0, 4), 2.6, 5, .5, ROCK, LIGHT), LIGHT)"""
    rnd, out = np.random.default_rng(seed), []
    signs = [[np.multiply(line, (.78, .88)) for line in q] for q in SIGNS.values()]
    for i in range(count):
        a = 2 * math.pi * (i + .5) / count
        d = A((math.sin(a), -math.cos(a), 0))
        k = size * (1, .74, .88)[i % 3]
        out_ = [(-.36, .62), (.10, .80), (.40, .50), (.42, -.46), (.06, -.78), (-.40, -.52)]
        ring = lambda q, y: [(x * q, y, z * q) for x, z in out_]                                        # noqa: E731
        s = [solid([ring(.80, .20), ring(1, .10), ring(1, -.10), ring(.80, -.22)], lambda j, q: ink(rock, .4 + .12 * j, 1 - .10 * (q % 2)))]
        for j, line in enumerate(signs[i % len(signs)]):
            s.append(band(line, .036, (-.255 - .008 * j, -.185 + .006 * j), light))
        out.append(place(join(s), A(mid, float) + d * r + (0, 0, up * (i % 2) + rnd.uniform(-.12, .12) * size), d, (rnd.uniform(-.2, .2), rnd.uniform(-.2, .2), 1), k))
    return join(out)


def lantern(size, metal=IRON, light=(255, 214, 90)):
    """a lantern that hangs from (0, 0, 0): a hook, a pointed roof, four bars round a light (150 triangles)
        body, glow = G.split(G.lantern(.6, light=LIGHT), LIGHT)"""
    s = size
    sq = lambda k, z: A([(-k, -k, z), (k, -k, z), (k, k, z), (-k, k, z)]) * s                            # noqa: E731
    q = np.arange(6) * math.pi / 3
    ring = lambda k, y: np.c_[np.sin(q) * k, np.full(6, y), np.cos(q) * k - .10] * s                    # noqa: E731
    out = [solid([ring(.07, 0), ring(.10, -.035), ring(.13, 0), ring(.10, .035)], lambda i, k: ink(metal, .6), loop=True),
           solid([sq(.07, -.20), sq(.13, -.26), sq(.36, -.44), sq(.36, -.52), sq(.24, -.53)], lambda i, k: ink(metal, (.3, .4, .7, .9, .2, .1)[i + 1], 1 - .08 * (k % 2))),
           solid([sq(.24, -1.05), sq(.34, -1.06), sq(.34, -1.14), sq(.20, -1.22)], lambda i, k: ink(metal, (.2, .9, .6, .3, .2)[i + 1], 1 - .08 * (k % 2))),
           solid([sq(.13, -.50), sq(.20, -.70), sq(.20, -.90), sq(.13, -1.08)], light)]
    for x in (-1, 1):
        for y in (-1, 1):
            c = A((x * .27, y * .27, 0))
            out.append(solid([[A((c[0] + a * .035, c[1] + b * .035, z)) * s for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (-.50, -1.08)], lambda i, k: ink(metal, .45 + .2 * (k % 2))))
    return join(out)


def arrow(at, way, long=1.2, shaft=WOOD, feathers=(214, 52, 60), deep=.18, broken=False):
    """an arrow that sticks in the creature (60 triangles). way = the way it flew; broken = its end is snapped off.   G.arrow((.9, .4, 3.6), (-.6, .1, -.8))"""
    d = unit(way)
    x = unit(np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0)))
    y, p = np.cross(d, x), A(at, float)
    r = long * .026
    ring = lambda s, k: [p - d * s + (x * a + y * b) * r * k for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))]            # noqa: E731
    end = long * (.62 if broken else 1)
    out = [solid([ring(-deep, 1), ring(end, 1)] if not broken else [ring(-deep, 1), ring(end, 1), [p - d * (end + .10 * long) + x * r * .7]], lambda i, k: ink(shaft, .5 + .2 * (k % 2)))]
    if not broken:
        for a in (90, 210, 330):
            o = x * math.cos(math.radians(a)) + y * math.sin(math.radians(a))
            rows = [[p - d * s + o * h + np.cross(d, o) * r * e for h, e in ((r * .3, .35), (w, .2), (w, -.2), (r * .3, -.35))] for s, w in ((long * .70, r * 1.4), (long * .78, r * 4.4), (long * 1.03, r * 4.8))]
            out.append(solid(rows, lambda i, k: ink(feathers, .5, 1.05 - .12 * (i % 2))))
    return join(out)


def spear(at, way, long=2.2, shaft=WOOD, wrap=(150, 34, 60), metal=IRON, deep=.3):
    """a broken spear that has been in the shell for a hundred years: a splintered end, a wrapped grip, a torn ribbon (120 triangles)
        G.spear((.8, .5, 4), (-.4, -.1, -.9))"""
    d = unit(way)
    x = unit(np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0)))
    y, p = np.cross(d, x), A(at, float)
    r, q = long * .030, np.arange(6) * math.pi / 3
    ring = lambda s, k, jag=0: [p - d * (s + jag * r * (2.6 if i % 2 else .4)) + (x * math.cos(a) + y * math.sin(a)) * r * k for i, a in enumerate(q)]        # noqa: E731
    out = [solid([ring(-deep, 1), ring(long * .92, 1.05, 1), [p - d * long * .90]], lambda i, k: ink(shaft, .3 + .2 * i + .15 * (k % 2), 1.25 if i == 1 else 1)),
           solid([ring(-.04, 1.2), ring(0, 1.9), ring(long * .07, 1.7), ring(long * .09, 1.1)], lambda i, k: ink(metal, .4 + .2 * i, 1 - .08 * (k % 2))),
           solid([ring(long * .50, 1.05), ring(long * .51, 1.5), ring(long * .70, 1.5), ring(long * .71, 1.05)], lambda i, k: ink(wrap, .5, 1 - .12 * (k % 2)))]
    g = p - d * long * .69
    out.append(ribbon([g + x * r, g + x * long * .16 - (0, 0, long * .04), g + x * long * .30 - (0, 0, long * .20)], long * .055, wrap, d, 40, steps=4))
    return join(out)


def tuft(skin, at, size, colours, seed=1, flat=.42):
    """one flat, uneven cushion that lies on the skin: moss, snow, a patch of dust (30 triangles)"""
    comb = skin if isinstance(skin, H.Comb) else H.Comb(skin)
    rnd = np.random.default_rng(seed)
    p, n = comb.near(at)
    x = unit(np.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0)))
    y, q = np.cross(n, x), np.arange(7) * 2 * math.pi / 7
    k = size * rnd.uniform(.72, 1.15, 7)
    ring = lambda s, h: [comb.near(p + (x * math.cos(a) + y * math.sin(a)) * w * s)[0] + n * h * size for a, w in zip(q, k)]        # noqa: E731
    return solid([ring(.92, -.10), ring(1, .16), ring(.62, flat), [p + n * size * flat * 1.12]], lambda i, j: ink(colours, .1 + .33 * i, 1 - .10 * (j % 2)))


def moss(skin, places, size, colours=((0, (46, 92, 52)), (.5, (92, 150, 58)), (1, (172, 210, 88))), seed=1):
    """old moss: a big cushion and two small ones at each place, and a drip that hangs over the edge (100 triangles a place).   G.moss(shell, [(0, 0, 6), (1, .5, 5)], .5)"""
    comb, rnd, out = skin if isinstance(skin, H.Comb) else H.Comb(skin), np.random.default_rng(seed), []
    colours = list(colours)
    for i, p in enumerate(A(places, float)):
        out.append(tuft(comb, p, size, colours, seed + i))
        for j in range(2):
            out.append(tuft(comb, p + rnd.uniform(-1, 1, 3) * size * 1.3, size * rnd.uniform(.36, .56), colours, seed + 9 * i + j))
        q, n = comb.near(p)
        f = unit(A((0, 0, -1.0)) - n * -n[2]) if abs(n[2]) < .97 else unit(A((1.0, 0, 0)))
        out.append(fin(q + f * size * .55 + n * size * .10, f + n * .05, np.cross(f, n), size * 1.1, size * .30, colours, "leaf", .5))
    return join(out)


def vine(skin, line, r=.05, colours=((0, (52, 96, 50)), (1, (150, 206, 84))), leaves=8, flowers=None, seed=1, wind=.12):
    """a vine that creeps over the skin along a line, with leaves in turns and now and then a flower (about 230 triangles)
        G.vine(shell, [(-1.5, -1, 3), (0, 0, 5.6), (1.6, 1, 3)], flowers=PINK)"""
    comb, rnd = skin if isinstance(skin, H.Comb) else H.Comb(skin), np.random.default_rng(seed)
    colours = list(colours)
    c, long = F.curve(line, 14), np.linalg.norm(np.diff(F.curve(line, 14), axis=0), axis=1).sum()
    got = [comb.near(p) for p in c]
    ns = A([n for _, n in got])
    t = np.gradient(A([p for p, _ in got]), axis=0)
    side = A([unit(np.cross(a, b)) for a, b in zip(t, ns)])
    p = A([q for q, _ in got]) + ns * r * .5 + side * (np.sin(np.linspace(0, 9, 15)) * wind * long * .22)[:, None]
    rows = [[q + n * r * 1.1 * k, q + s * r * k, q - n * r * k, q - s * r * k] for q, n, s, k in zip(p, ns, side, np.linspace(1.2, .5, 15))]
    out = [solid(rows, lambda i, k: ink(colours, .05 + .2 * (k == 0)))]
    for i in range(leaves):
        j = 1 + int(i * 12 / max(leaves - 1, 1))
        s = (1 if i % 2 else -1) * rnd.uniform(.8, 1.1)
        w = unit(side[j] * s + unit(t[j]) * .6 + ns[j] * .45)
        q = long * .075 * rnd.uniform(.8, 1.25)
        out.append(fin(p[j], w, np.cross(w, ns[j]), q, q * .42, colours, "scale", .28))
        if flowers is not None and i % 3 == 1:
            g = F.bare([F.gem(p[j] + ns[j] * r * 1.6, ns[j], 5, q * .52, q * .26, q * .12)])
            g.c = [ink(flowers, .5, 1 + .12 * (e % 2)) for e in range(len(g.q))]
            out += [g, place(stone(q * .13, ink(GOLD, .8), 4), p[j] + ns[j] * (r * 1.6 + q * .10), ns[j])]
    return join(out)


def barnacles(skin, places, size, colours=((0, (120, 116, 128)), (1, (236, 230, 218))), hole=(52, 44, 66), seed=1):
    """barnacles in groups of three sizes: ribbed cones with an open mouth (36 triangles each, three at a place).   G.barnacles(hide, [(1, -1, 2)], .2)"""
    comb, rnd, out = skin if isinstance(skin, H.Comb) else H.Comb(skin), np.random.default_rng(seed), []
    colours = list(colours)
    for p in A(places, float):
        a0 = rnd.uniform(0, 6)
        for j, k in enumerate((1, .68, .46)):
            q, n = comb.near(p)
            x = unit(np.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0)))
            y, s = np.cross(n, x), size * k
            if j:
                a = a0 + j * 2.2
                q, n = comb.near(q + (x * math.cos(a) + y * math.sin(a)) * size * (.95 + .4 * k))
            g = np.arange(6) * math.pi / 3
            ring = lambda w, h: [q + n * h * s + (x * math.cos(b) + y * math.sin(b)) * s * w * (1 if e % 2 else .88) for e, b in enumerate(g)]        # noqa: E731,B023
            out.append(solid([ring(.90, -.25), ring(.95, .05), ring(.50, .90), ring(.32, .92), [q + n * s * .50]], lambda i, e: ink(hole, .5, 1 + .2 * (e % 2)) if i == 3 else ink(colours, (.1, .1, .6, 1)[min(i + 1, 3)], 1 - .14 * (e % 2))))
    return join(out)


def coral(at, up, size, colours, arms=5, seed=1, tips=None):
    """a branched coral with thick, blunt arms (about 46 triangles an arm or twig).   G.coral((0, 0, 4), (0, 0, 1), 1.0, [(0, RED), (1, PINK)], tips=PALE)"""
    rnd, z = np.random.default_rng(seed), unit(up)
    x = unit(np.cross(z, (0, 1, 0) if abs(z[1]) < .9 else (1, 0, 0)))
    y, o, out = np.cross(z, x), A(at, float), []

    def arm(p, w, long, r):
        e = Stem([p, p + w * long * .5 + z * long * .04, p + w * long * .85 + z * long * .25], r, x + y * .3, .1, 1, 5, 3.5)
        rows = [e.row(0, wide=r * 1.25), e.row(.45, wide=r * .82), e.row(.82, wide=r * .92), e.row(.90, wide=r * 1.22), e.row(1, wide=r * .70)]
        out.append(solid(rows, lambda i, k: ink(tips, .5) if tips is not None and i >= 2 else ink(colours, (0, .2, .6, .9, 1, 1)[i + 1], 1.06 - .14 * (k % 2))))
        return e.at(.5)[0]
    for i in range(arms):
        a = 2.4 * i
        d = x * math.cos(a) + y * math.sin(a)
        w = unit(z + d * (0 if i == 0 else .75))
        k = size * (1, .8, .66, .74, .55, .6)[i % 6]
        m = arm(o - z * size * .06 + d * size * .05 * (i > 0), w, k, size * .085)
        if i < 4:
            arm(m, unit(w + np.cross(w, d if i else x) * (1 if i % 2 else -1) * 1.5), k * .52, size * .066)
    return join(out)


# ------------------------------------------------------------------------------------------------ checks and pictures

def pieces():
    """one example of everything, for the check and for the sheet: name -> fn() -> Skin"""
    red, blue, bone = [(0, (96, 18, 40)), (.5, (206, 44, 62)), (1, (255, 150, 110))], (52, 128, 255), [(0, (120, 84, 70)), (.45, (206, 168, 128)), (1, (255, 246, 222))]
    dark = [(0, (44, 38, 62)), (.5, (92, 84, 120)), (1, (226, 222, 238))]
    pink, hide, navy = [(0, (110, 20, 86)), (.45, (236, 70, 150)), (1, (255, 206, 232))], [(0, (44, 82, 74)), (.5, (72, 146, 112)), (1, (150, 214, 150))], [(0, (24, 28, 66)), (.5, (48, 62, 132)), (1, (92, 116, 196))]
    glow = (90, 236, 255)
    body = H.volume([(0, -2, 0), (0, -1.2, .1), (0, 0, .15), (0, 1.2, .1), (0, 2, 0)], [(.7, .7), (1.1, 1.05), (1.2, 1.15), (1.1, 1.0), (.7, .65)], (120, 132, 170))
    neck = H.volume([(0, .1, -1), (0, 0, 0), (0, -.1, 1)], [(.7, .62), (.6, .54), (.52, .48)], (120, 132, 170), 10)
    bull, back = [(0, 0, 0), (.9, 0, .15), (1.35, -.1, 1.1)], [(0, -1.7, .8), (0, 0, 1.4), (0, 1.7, .8)]
    rows = [[(-1, y, .5), (-.6, y, 1.0), (0, y, 1.3), (.6, y, 1.0), (1, y, .5)] for y in (-1.3, -.7, -.1, .5, 1.1)]
    bands = [(0, (38, 34, 62)), (.30, (38, 34, 62)), (.31, (122, 112, 196)), (.74, (122, 112, 196)), (.75, (255, 206, 34)), (1, (255, 206, 34))]
    on = lambda *s: join([body, *s])                                                                # noqa: E731
    return {
        "horn: bull": lambda: horn(bull, .3, bone, 4, socket=hide),
        "horn: ram": lambda: horn(ram((0, 0, 0), .8), .30, bone, 7, up=(0, -.5, 1), upto=.82, socket=hide),
        "horn: rhino": lambda: horn([(0, 0, 0), (0, -.5, .8), (0, -.3, 1.9)], .38, dark, 5, socket=navy),
        "horn: dragon": lambda: horn([(0, 0, 0), (.2, .7, .7), (.3, 1.9, .9)], .24, dark, 0, keel=.6, socket=red),
        "horn: broken": lambda: horn(bull, .32, dark, 4, socket=hide, broken=(255, 232, 190)),
        "antler": lambda: antler([(0, 0, 0), (.9, 0, .9), (.9, -.2, 2.2)], .15, bone, burr=(120, 84, 70)),
        "tusk": lambda: tusk([(0, 0, 0), (.5, -.9, -.4), (.3, -1.8, .2)], .22, bone, light=glow, up=(0, 0, -1)),
        "claw": lambda: claw([(0, 0, 0), (0, -.5, .2), (0, -.9, -.4)], .2, dark, cuff=GOLD),
        "crest: plates": lambda: on(crest(body, back, 9, 1.1, red, edge=GOLD)),
        "crest: blades": lambda: on(crest(body, back, 8, 1.2, navy, "blade", light=glow)),
        "quills": lambda: on(quills(body, rows, (0, 1, .2), 1.5, 6, bands, .13)),
        "quill_fan": lambda: on(*[quill_fan((0, y, z), (0, w, 1), (0, -1, w), q, bands, 7, shoe=(74, 66, 112)) for y, z, w, q in ((-1.1, 1.0, .25, 1.1), (-.3, 1.2, .55, 1.6), (.6, 1.1, 1.1, 1.6))]),
        "thorn": lambda: on(*[thorn(p, w, .9, .16, bone, hide, bend=(0, .25, 0)) for p, w in (((0, -.9, 1.1), (0, .3, 1)), ((.8, 0, .9), (1, .3, .8)), ((-.8, 0, .9), (-1, .3, .8)), ((0, .7, 1.2), (0, .6, 1)))]),
        "sail": lambda: sail([(0, y, 0) for y in (-1.2, -.6, 0, .6, 1.2)], [(0, -1.1, 1.0), (0, -.3, 1.7), (0, .6, 1.9), (0, 1.4, 1.5), (0, 2.0, .8)], .08, [(0, (90, 24, 110)), (.6, (240, 90, 70)), (1, (255, 200, 90))], dark),
        "scales": lambda: on(scales(body, [[(-1, y, .5), (0, y, 1.2), (1, y, .5)] for y in (1.3, .9, .5, .1, -.3, -.7, -1.1)], (0, 1, 0), .62, 6, hide)),
        "crystals": lambda: crystals((0, 0, 0), (0, 0, 1), 1.8, pink, 6, bed=(86, 74, 104)),
        "crystals: light": lambda: crystals((0, 0, 0), (0, 0, 1), 1.8, navy, 7, bed=(70, 76, 104), light=glow, seed=4),
        "brow": lambda: brow(1, GOLD, navy, blue),
        "pauldron": lambda: pauldron(1, GOLD, navy, spike=bone),
        "chest": lambda: chest(1, GOLD, red, blue),
        "greave": lambda: greave(1, GOLD, navy, gem=(230, 40, 70)),
        "tail_blade": lambda: tail_blade((0, 0, 0), (0, 1, 0), (0, 0, 1), 1, IRON),
        "neck_rings": lambda: join([neck, neck_rings(neck, [(0, 0, -.5), (0, 0, .5)], 4, .24, light=glow)]),
        "crown": lambda: crown(.8, .8),
        "halo": lambda: halo(1, light=(255, 232, 120)),
        "saddle": lambda: on(saddle(body, (0, 0, .1), 1.7, .8)),
        "lames": lambda: on(lames(body, [(0, -1.4, .1), (0, 1.5, .1)], 5, 84, navy)),
        "belt": lambda: on(belt(body, (0, 0, .1), gem=blue, jewels=(30, 90, -30, -90), buckle=60)),
        "collar: bell": lambda: join([neck, collar(neck, (0, 0, 0), (0, 0, 1), .3, red, front=180, size=.55)]),
        "collar: tag": lambda: join([neck, collar(neck, (0, 0, 0), (0, 0, 1), .3, IRON, front=180, hang="tag", size=.8, spikes=True, light=glow)]),
        "chain": lambda: chain([(-1, 0, .6), (0, 0, -.5), (1, 0, .6)], .36),
        "banner": lambda: banner(3, sign=(255, 236, 170)),
        "satchel": lambda: satchel(1),
        "laurel": lambda: laurel(1),
        "earring": lambda: earring(1),
        "ribbon and bow": lambda: join([bow(1, red, GOLD), ribbon([(-1, .3, -1.3), (-.3, .1, -1.0), (.4, .3, -1.4), (1.1, .1, -1.1)], .16, red, (0, 0, 1))]),
        "runes": lambda: runes((0, 0, 0), 1.6, 5, .7, (92, 98, 130), glow, .4),
        "lantern": lambda: lantern(1),
        "arrows and spear": lambda: on(arrow((.5, -.7, 1.0), (-.3, .3, -1)), arrow((.8, -.3, .8), (-.7, .1, -.8), broken=True), spear((-.3, .4, 1.2), (.3, -.2, -1))),
        "moss and vine": lambda: on(moss(body, [(.3, -.8, 1.2), (-.6, .8, .9)], .34), vine(body, [(-1.1, -1, .2), (0, 0, 1.3), (1.0, 1.2, .3)], flowers=(255, 160, 200))),
        "barnacles": lambda: on(barnacles(body, [(.5, -.9, .9), (-.5, .1, 1.0), (.7, .8, .8)], .26)),
        "coral": lambda: coral((0, 0, 0), (0, 0, 1), 1.5, [(0, (190, 40, 70)), (1, (255, 130, 120))], tips=(255, 226, 210)),
    }


def test():
    from hub_decor import coplanar_overlaps
    for name, make in pieces().items():
        s = make()
        assert np.isfinite(np.vstack(s.q)).all() and not holes(s), name
        o = F.mesh_object([(q, [tuple(range(len(q)))]) for q in s.q])
        same = coplanar_overlaps([o])
        assert not same[0], (name, "faces in one plane", same)
        print("%-18s closed, %d triangles" % (name, tris(s)), flush=True)
    a, b = split(jewel(1, (1, 2, 3), light=(9, 9, 9)), (9, 9, 9))
    assert tris(a) and tris(b) and not holes(a) and not holes(b)
    print("TEST OK", flush=True)


def shown(name, skin, light=((90, 236, 255), (255, 232, 120), (255, 214, 90))):
    """a piece as a finished creature, with the light of the kit"""
    b = F.Beast(name, "Common", 4, 4)
    b.part("Body", None, "part", None, (0, 0, 0))
    for i, c in enumerate(light):
        skin, glow = split(skin, c)
        if glow.q:
            b.part("Glow%d" % i, "Body", "glow", glow=c)
            b.put("Glow%d" % i, glow, studs=False)
    b.put("Body", skin, studs=False)
    b.finish()


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    was = next((a[7:] for a in args if a.startswith("before=")), F.OUT)
    F.OUT = os.path.join(F.ROOT, "qa", "tmp", "gear")          # nothing of this file goes to the finished models
    os.makedirs(F.OUT, exist_ok=True)
    if args[0] == "test":
        test()
    elif args[0] == "sheet":
        cells, all_ = [], {k: v for k, v in pieces().items() if len(args) < 2 or any(a in k for a in args[1:])}
        for i, (name, make) in enumerate(all_.items()):
            F.S.new_scene()
            shown("gear%d" % i, make())
            F.stage()
            _, obs, _ = F.load("gear%d" % i)
            t = F.S.text(name, (0, 0, 0), .5)
            F.fit(obs, 14, 66 if any(a in name for a in ("ram", "tusk", "crest", "sail", "scales", "saddle", "lames", "belt", "quills", "claw", "bell")) else 28, 400, 360, room=1.22)
            label(t)
            cells.append(F.shoot())
        w = min(7, len(cells))
        cells += [np.full_like(cells[0], .8)] * (-len(cells) % w)
        F.save(np.vstack([np.hstack(cells[i:i + w]) for i in range(0, len(cells), w)][::-1]), os.path.join(F.QA, "gear_sheet.jpg"))
    elif args[0] == "try":
        import importlib
        for pid in [a for a in args[1:] if "=" not in a]:
            F.S.new_scene()
            mod = importlib.import_module("_try_" + pid)
            mod.build().finish()
            shots = []
            for where in (was, F.OUT):
                old, F.OUT = F.OUT, where
                F.stage()
                _, obs, _ = F.load(pid)
                F.OUT = old
                shots.append([F.fit(obs, e, y, 800, 720) for y, e in ((38, 12), (0, 6), (90, 6))])
            F.save(np.vstack([np.hstack(shots[1]), np.hstack(shots[0])]), os.path.join(F.QA, "gear_%s.jpg" % pid))


def label(t):
    """puts the name of a piece at the lower edge of the picture, in front of the camera"""
    import bpy
    cam = bpy.context.scene.camera
    t.parent = cam
    t.rotation_euler, k = (0, 0, 0), 2.0 * 18 / cam.data.lens
    t.location, t.scale = (0, -.80 * k, -2.0), (.17 * k,) * 3


if __name__ == "__main__":
    sys.modules["_gear"] = sys.modules["__main__"]
    main()
