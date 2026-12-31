"""_birdkit: wings, tail fans, crests and beaks of real blocks for the birds of _bare_birds1.py and _bare_birds2.py, on top of _crest.py (31 December).
    HAIR: K.bald(done, "WingL WingR Tail", beak=(y, f), jaw=True, ..)    the old parts go before the blocks of the body are laid
    PAINT, at its end:  b = K.Bird(s, "WingL WingR Tail Jaw", tones)     a Crest with
        b.wing("WingL", quills, n, wide, tones, bands)                   broad blades where the recipe lays its feathers (K.places), a second row over them on both sides
        b.arm("WingL", points, radii, tones)                             the bones as few plates
        b.fan("Tail", root, tips, ..)   b.crest("Head", rows, ..)        cards of a tail, blades of a crest
        b.beak("Head", f, line, tones)                                   a beak in steps from the line of the recipe: (y, z, half height, half width) in the measures of its head
        b.lay("WingL WingR")                                             lays all of it; the parts named in pairs are twins of what was built on the left
"""
import os
import sys

import numpy as np

import _bare as B
import _crest
import _plates as P
import _voxel as V
from _crest import A, turn, unit

_crest.SHAPES.update(wing=((0, .26, .68, .86, 1), (.62, .92, 1, .62, .06)),          # a broad blade with a point
                     board=((0, .06, .84, .93, 1), (.70, .92, 1, .84, .44)),         # a stiff board of enamel
                     card=((0, .10, .52, .74, .86, 1), (.16, .24, .74, 1, .74, .05)),         # a card of a fan: slim at its foot, broad where it shows, a point
                     spear=((0, .10, .48, .66, .80, 1), (.16, .24, .76, 1, .74, .03)))        # the same with a long point
STONE = np.array([(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)], float)


class Head:
    """the frame of a head or a jaw as the recipe has it"""
    def __init__(self, o, R, k):
        self.o, self.R, self.k = A(o), R, k

    def at(self, p):
        return self.o + self.R @ A(p) * self.k


def heads(o, hinge=None, gape=None, tilt=None):
    """head and jaw of a recipe: its P, HEAD_K, TILT, HINGE, GAPE"""
    R = turn(x=getattr(o, "TILT", 0) if tilt is None else tilt)
    f = Head(o.P, R, o.HEAD_K)
    hinge, gape = getattr(o, "HINGE", None) if hinge is None else hinge, getattr(o, "GAPE", None) if gape is None else gape
    if gape is None:
        return f, None
    J = R @ turn(x=gape)
    return f, Head(f.at(hinge) - J @ A(hinge) * f.k, J, f.k)


def places(make):
    """what the recipe's own call lays: -> (the bones of the wing, [(root, tip, the side it shows), ...] from the tip of the wing to the body)"""
    import _blocks
    w, q = _blocks.laid(make)
    return w, [(A(p), A(z), A(u)) for p, z, u, _, shape in q if shape == "feather"]


ONE = [(0, (255, 255, 255)), (1, (255, 255, 255))]


def spray(o, way, side, angles, longs, start=.15):
    """places of a fan for blades(): from o, each turned by so many degrees from `way` to `side`"""
    o, way, side = A(o), unit(way), unit(side)
    n = np.cross(side, way)
    out = []
    for g, long in zip(np.radians(angles), _crest.spread(longs, len(angles))):
        d = way * np.cos(g) + side * np.sin(g)
        out.append((o + d * start, o + d * long, n))
    return out


def circle(r, n=28, long=1.0):
    g = 2 * np.pi * (np.arange(n) + .5) / n
    return np.c_[np.cos(g) * r, np.sin(g) * r * long]


def crumb(at):
    return [dict(V=A(at) + STONE * .02, F=[(0, 1, 2), (0, 3, 1), (0, 2, 3), (1, 3, 2)], C=np.full((4, 3), 90.0), U=np.zeros((4, 2)), smooth=False)]


def shed(pieces, test):
    """the pieces without the loose bodies that test(skin?, number of faces, lower corner, upper corner, colour) names, whether the animal or what it wears"""
    import _bare_birds2 as R
    out = []
    for q in pieces:
        got = R.without([dict(q, skin=True)], lambda n, lo, hi, c: test(bool(q.get("skin")), n, lo, hi, c))                # noqa: B023
        out += [dict(g, skin=q.get("skin")) for g in got]
    return out


def show(done, parts):
    """BIRD=Head,Body in the environment: names every loose body of these parts"""
    import _bare_birds2 as R
    for n in parts:
        for k, g, lo, hi, c in sorted(R.bodies(done.get(n, [])), key=lambda r: -len(r[1])):
            q = done[n][k]
            print("BODY", n, len(g), "skin" if q.get("skin") else "gear", "round" if q.get("smooth") else "flat", lo.round(2), hi.round(2), c.round(0), flush=True)


def bald(done, gone, inside=(0, 0, 3.5), shed_=None):
    """gone = the parts that are made anew, shed_ = {part: test of shed()}"""
    if os.environ.get("BIRD"):
        show(done, os.environ["BIRD"].split(","))
    got = {n: crumb(A(inside) + (.03 * i, .02 * i, 0)) for i, n in enumerate(gone.split())}
    for n, test in (shed_ or {}).items():
        got[n] = shed(done.get(n, []), test)
    return got


def flip(ps):
    return [B.flip(dict(q, F=[tuple(int(i) for i in f) for f in q["F"]])) for q in ps]


class Bird(_crest.Crest):
    def __init__(self, s, fresh, h=None, **tones):
        super().__init__(s.parts, s.o.PID, h, fresh, **tones)
        self.was = {}                                       # where the old parts lie: (lower corner, upper corner)
        for n in self.fresh:
            if s.parts.get(n):
                v = np.concatenate([A(q["V"]) for q in s.parts[n]])
                self.was[n] = v.min(0), v.max(0)

    def middle(self, part):
        return sum(self.was[part]) / 2

    # ---- small things

    def bars(self, part, points, wide, tones, thick=None, up=(0, 0, 1), lap=.12, light=None):
        """a branch, a brow, a rib: a box for each stretch of a line, each a little narrower. wide, thick = half sizes along it, tones = one or a few from its root to its end"""
        pts = [A(p) for p in points]
        n = len(pts) - 1
        w, t = _crest.spread(wide, n), _crest.spread(wide if thick is None else thick, n)
        for i, (a, z) in enumerate(zip(pts, pts[1:])):
            d = unit(z - a)
            u = A(up) - d * (A(up) @ d)
            u = unit(u) if np.linalg.norm(u) > .1 else unit(np.cross(d, (1, 0, 0)))
            R, L = np.stack([np.cross(d, u), d, u], 1), np.linalg.norm(z - a)
            self.cuboid(part, a, R, (-w[i], -L * lap - w[i] * .3, -t[i]), (w[i], L + w[i] * .3, t[i]), tones if isinstance(tones, str) else tones[min(i * len(tones) // n, len(tones) - 1)], light)

    def sheet(self, part, o, R, layers, h=None, light=None):
        """a stepped plate of any outline: layers = ((from, to) through it in squares, corners, tone), ... from the outside in; R = (through it, across, up)"""
        b = self.light(*self.lit(light), o, R, h) if light else self.block(part, o, R, h)
        for (a, z), corners, tone in layers:
            b.outline((a * b.h, z * b.h), A(corners), tone)
        return b

    def strokes(self, b, lines, thick, less=0.0, tone="heart"):
        """broad lines in a sheet that run out narrow: lines = [[(across, up, half its width), ...], ...], less = drawn in by so much on both sides"""
        for L in lines:
            L = A(L)
            d = unit(np.gradient(L[:, :2], axis=0))
            n = np.stack([-d[:, 1], d[:, 0]], 1) * np.maximum(L[:, 2:] - less, .02)
            for i in range(len(L) - 1):
                b.outline((-thick * b.h, thick * b.h), np.concatenate([L[i:i + 2, :2] + n[i:i + 2], (L[i:i + 2, :2] - n[i:i + 2])[::-1]]), tone)
        return b

    def hoop(self, part, o, R, r, inner, thick, tone, h=None, light=None):
        """a flat stepped ring"""
        b = self.sheet(part, o, R, [((-thick, thick), circle(r), tone)], h, light)
        b.ops.append(("outline", ((-99, 99), circle(inner)), 0, 2.0, "cut", True))
        return b

    def cog(self, part, o, look, r, tones=("edge", "heart"), light=None, teeth=8, up=(0, 0, 1), thick=(1, 2), h=None):
        """a wheel of a clock: a stepped disc with square teeth, a paler one on it, a square of light in its middle"""
        n = unit(look)
        u = unit(A(up) - n * (A(up) @ n))
        R = np.stack([n, np.cross(u, n), u], 1)
        b = self.sheet(part, o, R, [((-thick[0], thick[0]), circle(r * .80), tones[0])], h)
        w = r * np.pi / teeth * .46
        for g in np.arange(teeth) * 2 * np.pi / teeth:
            d, e = A(np.cos(g), np.sin(g)), A(-np.sin(g), np.cos(g))
            b.outline((-thick[0] * b.h, thick[0] * b.h), A([d * r * .6 - e * w, d * r - e * w, d * r + e * w, d * r * .6 + e * w]), tones[0])
        b.outline((-thick[1] * b.h, thick[1] * b.h), circle(r * .62), tones[1])
        if light:
            self.sheet(part, o, R, [((-thick[1] - .8, thick[1] + .8), circle(r * .30, 12), "light")], h, light)
        return R

    # ---- wings and fans

    def row(self, quills, n, long=1.0, lift=0.0, side=1, ends=(0, 1)):
        """n feathers spread over the places of a row: from the tip of the wing to the body; lift = how far off, long = a share of their length, ends = which stretch of the row"""
        m, out = len(quills) - 1, []
        for t in np.linspace(ends[0] * m, ends[1] * m, n):
            j = min(int(t), m - 1)
            p, q, u = (quills[j][c] * (1 - t + j) + quills[j + 1][c] * (t - j) for c in range(3))
            u = unit(u) * side
            out.append((p + u * lift, p + (q - p) * long + u * lift, u))
        return out

    def blades(self, part, row, wide, tones, step=.055, bend=0.0, roll=0, shape="wing", back=.12, **how):
        """broad blades side by side; each second one lies a step higher, so that they cover each other cleanly. wide = one width or a few that are spread over the row"""
        for i, ((p, q, u), w) in enumerate(zip(row, _crest.spread(wide, len(row)))):
            d = q - p
            u = unit(u - unit(d) * (u @ unit(d)))
            x = np.cross(unit(d), u)
            u = unit(u + x * np.tan(np.radians(roll + 2.5 * (-1) ** i)))           # no two of them in one plane
            o = u * step * (i % 2 - .5)
            self.plume(shape, part, [p - d * back + o, p + d * .5 + o + u * bend * np.linalg.norm(d) * .4, q + o + u * bend * np.linalg.norm(d)], u, w, tones, **how)

    def plume(self, shape, part, points, up, wide, tones, inner=(), **how):
        """a leaf() with a flat heart; inner = bands on its heart alone: the edge keeps its colour there"""
        b = self.leaf(shape, part, points, up, wide, tones, **{"thick": (.6, 1.6, 2.6), **how})
        long = np.linalg.norm(np.diff(V.curve(A(points), 41), axis=0), axis=1).sum()
        at, w = _crest.SHAPES[shape]
        for a, e, tone in inner:
            u = np.linspace(a, min(e, .999), 12)
            half = np.maximum(np.interp(u, at, w) * wide / 2 - max(1.05 * b.h, .14 * wide), 0)
            b.stripe((-9, 9), np.r_[np.c_[u * long, half], np.c_[u * long, -half][::-1]], tone)
        return b

    def wing(self, part, quills, n=(6, 5), wide=.9, long=.52, lift=.16, tones=("rim", "deep", "mid"), over=("rim", "mid"), bands=(), over_bands=(), both=True, over_wide=None, over_ends=(.02, .98), under=None, over_inner=(), **how):
        """a row of n[0] long blades, on both sides of them n[1] shorter ones that hide their roots"""
        self.blades(part, self.row(quills, n[0]), wide, tones, bands=bands, **how)
        for s in (1, -1) if both else (1,):
            self.blades(part, self.row(quills, n[1], long, lift, s, over_ends), over_wide or np.multiply(wide, 1.06), (under or over) if s < 0 else over, bands=over_bands, **{**how, "bend": 0, "inner": over_inner})

    def tuft(self, part, f, rows, wide, tones, look=(1, 0, 0), bow=.08, shape="wing", **how):
        """a crest of few strong blades: rows = [(foot, way, length), ...] in the frame f, look = where their broad side looks, bow = how far they bend up"""
        for (p, d, long), w in zip(rows, _crest.spread(wide, len(rows))):
            p, d = A(p), unit(d)
            self.plume(shape, part, [f.at(p - d * .12), f.at(p + d * long * .5 + A(0, 0, bow * long)), f.at(p + d * long)], f.R @ A(look), w, tones, **how)

    def arm(self, part, points, radii, tones=("mid", "rim"), up=(0, 0, 1), flat=1.0, gap=.10):
        """bones as plates: one for each stretch between the points, each with a paler rim at its outer end"""
        pts = [A(p) for p in points]
        for i, (a, z) in enumerate(zip(pts, pts[1:])):
            d = unit(z - a)
            y = unit(A(up) - d * (A(up) @ d))
            R, L = np.stack([np.cross(d, y), d, y], 1), np.linalg.norm(z - a)
            r, e = (radii[i] + radii[i + 1]) / 2, gap * L
            self.cuboid(part, a, R, (-r, -r * .35, -r * flat), (r, L + r * .20, r * flat), tones[0])
            if len(tones) > 1:
                self.cuboid(part, z, R, (-r * 1.16, -.22 * r - e, -r * flat * 1.16), (r * 1.16, .10 * r, r * flat * 1.16), tones[1])

    # ---- a beak

    def beak(self, part, f, line, tones, h=None, power=2.6, grain=1, tip=.5, hole=None):
        """a voxel beak: sheets in the plane of its profile, the middle one as high as the line says, the outer ones lower and shorter. line = (y, z, half height, half width) in the frame f,
        tones = ((up to this share of its length, colour), ...), hole = (y, z) of the nostrils; a flat top and sides, all steps whole"""
        b = self.block(part, f.o, f.R, h, k=f.k)
        L = V.curve(A(line), 61)
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L[:, :2], axis=0), axis=1))]
        s, d = s / s[-1], unit(np.gradient(L[:, :2], axis=0))
        n, e = np.stack([-d[:, 1], d[:, 0]], 1), b.h
        for j in reversed(range(int(np.ceil(L[:, 3].max() / e / grain)))):
            w = (j * grain + tip) * e
            k = L[:, 3] > w
            if k.sum() < 3:
                continue
            u = np.clip(w / np.maximum(L[:, 3], 1e-6), 0, 1)
            high = np.maximum(L[:, 2] * (1 - u ** power) ** (1 / power), .55 * e)[:, None]
            q = L[k, :2]
            b.outline((-(j + 1) * grain * e, (j + 1) * grain * e), np.concatenate([q + n[k] * high[k], (q - n[k] * high[k])[::-1]]), tones[0][1])
        for (a, _), (z, tone) in zip(tones, tones[1:]):
            k = np.flatnonzero((s >= a) & (s <= z + 1e-6))
            q, o = L[k, :2], n[k] * (L[k, 2:3] * 1.5 + e)
            b.stripe((-9, 9), np.concatenate([q + o, (q - o)[::-1]]), tone)
        if hole:
            b.paint((-9, 9), (hole[0] - 1.6 * e, hole[0] + 1.6 * e), (hole[1] - .6 * e, hole[1] + .6 * e), "dark")
        return b

    def mouth(self, j, line, tone, inside=(-.30, -.98, .15, -.16), h=None, tones=("mouth", "tongue")):
        """the lower beak with a dark floor and a tongue: inside = (from, to, half its width, how high) in the frame of the jaw"""
        self.beak("Jaw", j, line, ((1.1, tone),), h)
        y0, y1, w, z = inside
        self.cuboid("Jaw", j.o, j.R, A(-w, y1, z - .05) * j.k, A(w, y0, z + .03) * j.k, tones[0])
        self.cuboid("Jaw", j.o, j.R, A(-w * .6, y1 + .06, z) * j.k, A(w * .6, y0 - .04, z + .08) * j.k, tones[1])

    # ---- into the creature

    def twin(self, left, right):
        """what was built on the left stands on the right too"""
        for a, z in ((left, right), (left + "Glow", right + "Glow")):
            q = (P.pieces(self.cells.pop(a), self.plain) if a in self.cells else []) + self.parts.pop(a, [])
            if q:
                self.parts[a], self.parts[z] = q, flip(q)
                if a in self.glow:
                    self.glow[z] = self.glow[a]

    def lay(self, pairs=""):
        q = pairs.split()
        for a, z in zip(q[::2], q[1::2]):
            self.twin(a, z)
        super().lay()
