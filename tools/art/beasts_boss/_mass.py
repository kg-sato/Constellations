"""_mass: what Blizzard Titan and Angel Capybara share: great masses cut out of blocks (glacier, marble) with grooves and cracks in which light lies. It stands on _armour.py (Boss, save).
    Mass    a Block that also takes free shapes: cells(f) adds, cut(f) takes away, tint_at(f, tone) paints; f(X, Y, Z) says which squares
    Statue  a Boss whose blocks are masses: stone() = one plate with its own run of colour, limb() = plates round a limb, crack() = a groove full of light
x = its left, -y = its front, z = up. A frame made by _voxel.along(a, b) has y along the limb, z to the front when the limb stands upright."""
import numpy as np

from AuroraWyrm import Ice
from _armour import A, Boss, side_tone, unit
from _voxel import along

FAR = 999


def seam(points, axes=(0, 1)):
    """-> f(grow)(X, Y, Z): the squares near a broken line [(u, v, half its width), ...] in two of the three axes; grow = so much wider"""
    P = A(points)

    def wide(grow=0.0):
        def f(*xyz):
            u, v = (xyz[a] for a in axes)
            on = np.zeros(np.broadcast(*xyz).shape, bool)
            for (u0, v0, w0), (u1, v1, w1) in zip(P, P[1:]):
                d = A(u1 - u0, v1 - v0)
                t = np.clip(((u - u0) * d[0] + (v - v0) * d[1]) / (d @ d), 0, 1)
                on |= np.hypot(u - u0 - t * d[0], v - v0 - t * d[1]) < w0 + (w1 - w0) * t + grow
            return on
        return f
    return wide


class Mass(Ice):
    @staticmethod
    def inside(op, X, Y, Z, snap=None):
        if callable(op[3]):
            q = op[1]
            return op[3](X, Y, Z) & np.logical_and.reduce([(g > a) & (g < b) for g, (a, b) in zip((X, Y, Z), q)])
        return Ice.inside(op, X, Y, Z, snap)

    def cells_at(self, x, y, z, f, tone):
        self.ops.append(("box", A([x, y, z]), 0, f, tone, False))
        return self

    def cut_at(self, x, y, z, f):
        self.ops.append(("box", A([x, y, z]), 0, f, "-", True))
        return self

    def tint_at(self, x, y, z, f, tone):
        self.ops.append(("paint", A([x, y, z]), 0, f, tone, None))
        return self


class Statue(Boss):
    k = 1.0                                                 # how large the units are in which the next blocks are written (a head)

    def block(self, part, o, R=None, h=None, tint=None, k=None):
        k = k or self.k
        b = Mass(o, R, (h or self.h) * k, False, k)
        b.tint = tint
        self.cells.setdefault(part, []).append(b)
        return b

    def shade(self, o, way, a, z, low, high, tones=("ice",), aura=None):
        """a colouring: `tones` run from the colour low at a to high at z along `way`; the squares round a crack ("aura") take the colour of its light"""
        o, way, low, high = A(o), unit(A(way)), *(A(self.tones[t] if isinstance(t, str) else t) for t in (low, high))

        def tint(t, V, N):
            if t == "aura":
                return np.tile(A(aura) * .60, (len(V), 1)) * side_tone(N)
            if t not in tones:
                return self.plain(t, V, N)
            u = np.clip(((V - o) @ way - a) / (z - a), 0, 1)[:, None]
            return (low * (1 - u) + high * u) * side_tone(N)
        return tint

    def stone(self, part, o, R, x, y, z, low, high, rc=.8, way=None, rim=None, aura=None, h=None):
        """one plate: from .. to in its frame; it runs from the colour low to high along `way` (a column of its frame, 1 = along the limb); rim = (axis, 1 or -1): the row of squares there is a pale edge"""
        way = 1 if way is None else way
        a, b_ = (x, y, z)[way]
        b = self.block(part, o, R, h)
        b.tint = self.shade(b.o, b.R[:, way], a * b.k, b_ * b.k, low, high, aura=aura)
        b.box(x, y, z, rc, "ice")
        if rim:
            ax, s = rim
            q = [[-FAR, FAR] for _ in range(3)]
            edge = (x, y, z)[ax][s > 0]
            q[ax] = sorted((edge + s, edge - s * b.h * 1.02))
            b.paint(*q, "rim")
        return b

    def limb(self, part, a, b, side, rows, cuts, low, high, core="deep", rc=1.0, groove=.5, rim=1, lap=(.6, .6), aura=None, h=None):
        """plates round a limb from a to b: rows = [(place along it, half width, half depth)], cuts = where the plates part; every plate is one step wider at its front edge and pale there"""
        R, L, rows = along(a, b, side), np.linalg.norm(A(b) - a), A(rows)
        at = lambda y: (np.interp(y, rows[:, 0], rows[:, 1]), np.interp(y, rows[:, 0], rows[:, 2]))            # noqa: E731
        c = self.block(part, a, R, h)
        s = c.h
        c.slab([(y, at(y)[0] - s, s - at(y)[1], at(y)[1] - s) for y in np.linspace(-lap[0], L + lap[1], 5)], rc, core)
        out = []
        for y0, y1 in zip(cuts, cuts[1:]):
            p = self.block(part, a, R, h)
            p.tint = self.shade(a, R[:, 1], y0, y1, *((low, high) if rim > 0 else (high, low)), aura=aura)
            ys = (y0 + groove / 2, y1 - groove / 2)
            p.slab([(y, at(y)[0], -at(y)[1], at(y)[1]) for y in ys], rc, "ice")
            e = ys[1] if rim > 0 else ys[0]
            lip = sorted((e, e - rim * 2 * s))
            p.slab([(y, at(y)[0] + s, -at(y)[1] - s, at(y)[1] + s) for y in lip], rc, "ice")
            p.paint((-FAR, FAR), sorted((e + rim, e - rim * 1.02 * s)), (-FAR, FAR), "rim")
            x, z = (q - 1.6 * s for q in at(e))             # only its edge is pale, not the whole end
            p.paint((-x, x), sorted((e + rim, e - rim * 1.02 * s)), (-z, z), core)
            out.append(p)
        return R, out

    def crack(self, b, glow, colour, points, top, deep=1, axes=(0, 1), sign=1, border=1.0, within=((-FAR, FAR),) * 3):
        """a groove in the mass b, along a broken line on its side `sign` of the third axis, whose face lies at `top`: light on its floor, a painted border round it"""
        f, ax, s = seam(points, axes), 3 - sum(axes), b.h
        way = lambda a, z: [sorted((sign * a, sign * z)) if i == ax else within[i] for i in range(3)]           # noqa: E731
        b.tint_at(*way(top - (deep + .6) * s, FAR), f(border * s), "aura")
        b.cut_at(*way(top - deep * s, FAR), f())
        g = self.light(glow, colour, b.o + (b.R[:, ax] * sign * .37 + b.R[:, axes[0]] * .06) * s * b.k, b.R, s, b.k)
        lo, hi = A(points)[:, :2].min(0) - A(points)[:, 2].max() - s, A(points)[:, :2].max(0) + A(points)[:, 2].max() + s
        q = way(top - (deep + 1) * s, top - deep * s)
        for i, a in enumerate(axes):
            q[a] = max(lo[i], within[a][0]), min(hi[i], within[a][1])
        g.cells_at(*q, f(), "light")
        return g
