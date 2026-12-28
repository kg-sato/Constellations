"""_swimmers: what the fish and whales of version B share: a trunk of long planks laid along the body like the hull of a boat, fins of overlapping planks behind a beam,
rows of teeth, lips and gums along a line. Everything takes the lines and sizes of the carved builder (tools/art/beasts/<Id>.py) as they stand there: a loft becomes a Hull,
a _fins.fin or an _ice.blade becomes a fin. All lines of a body run from the front to the back.
Hull     the surface of a body: at(t, a), out(t, a); t = 0 in front to 1 behind, a = degrees from the back round to its left side (180 = belly)
planks   covers a Hull; lay puts one bar on it, or a pair on both sides
fin      a fin along its span; rail = bars along a line; teeth = a row along half a jaw; touch = where a line from outside meets the blocks of a part; comb = the blocks
         of a part as one surface, for the carved things that sit on a skin (barnacles)"""
import math

import numpy as np

from _blocks import A, F, X


class Hull:
    def __init__(self, line, radii, square=.9, m=24):
        """line and radii = as in F.loft: (side, up) or (side, up, down) at each place"""
        self.c, self.r, self.m, self.square = F.curve(line, m), F.curve([(*r, r[-1])[:3] for r in radii], m), m, square

    def _on(self, rows, t):
        return A([np.interp(t * self.m, np.arange(self.m + 1), rows[:, i]) for i in range(3)])

    def way(self, t):
        return X.unit(self._on(self.c, min(1, t + .03)) - self._on(self.c, max(0, t - .03)))

    def mid(self, t):
        return self._on(self.c, t)

    def at(self, t, a, lift=0.0):
        d, r, a = self.way(t), self._on(self.r, t), math.radians(a)
        s = X.unit(np.cross(d, (0, 0, 1.0)))
        c, q = (math.copysign(abs(k) ** self.square, k) for k in (math.cos(a), math.sin(a)))
        p = self.mid(t) + s * q * r[0] + np.cross(s, d) * c * (r[1] if c > 0 else r[2])
        return p + self.out(t, math.degrees(a)) * lift if lift else p

    def out(self, t, a):
        u, w = self.at(t, a + 4) - self.at(t, a - 4), self.at(min(1, t + .03), a) - self.at(max(0, t - .03), a)
        n = X.unit(np.cross(u, w))
        return n if n @ (self.at(t, a) - self.mid(t)) > 0 else -n


def planks(clay, part, hull, n, m, tone, thick=.17, dip=.04, bev=.022, core=None, off=0.0, span=(0, 1), skip=None):
    """n rows of long planks round the body, m to a row, every second row half a plank further back; the front end of each lies `dip` under the end of the one before it.
    tone = fn(t, a, i) with a from -180 to 180, core = the tone of what is seen between them, skip = fn(t, a): places that stay free"""
    if core:
        for j in range(m):
            t0, t1 = (span[0] + (span[1] - span[0]) * (j + e) / m for e in (0, 1))
            r, d = hull._on(hull.r, (t0 + t1) / 2), hull.way((t0 + t1) / 2)
            u = np.cross(X.unit(np.cross(d, (0, 0, 1.0))), d)
            o = u * (r[1] - r[2]) / 2
            clay.bar(part, hull.mid(t0) + o, hull.mid(t1) + o, u, r[0] * .62, (r[1] + r[2]) / 2 * .62, core)
    for k in range(n):
        a = (360 * k / n + off + 180) % 360 - 180
        cut = [j / m for j in range(m + 1)] if k % 2 == 0 else [0, *((j + .5) / m for j in range(m)), 1]
        for i, (t0, t1) in enumerate(zip(cut, cut[1:])):
            t0, t1 = (span[0] + (span[1] - span[0]) * t for t in (t0, t1))
            t = (t0 + t1) / 2
            if skip and skip(t, a):
                continue
            wide = np.linalg.norm(hull.at(t, a + 180 / n) - hull.at(t, a - 180 / n)) / 2 * 1.05
            o = hull.out(t, a)
            clay.bar(part, hull.at(t0, a) - o * (thick + dip), hull.at(t1, a) - o * thick, o, wide, thick, tone(t, a, i), cut=(-.05, 1.05), bev=bev)


def lay(clay, part, hull, one, two, wide, thick, tone, lift=0.0, both=True, **k):
    """a bar on the body from one = (t, a) to two; both = the same on the other side"""
    for s in (1, -1)[:1 + both]:
        p, q = (hull.at(t, a * s) for t, a in (one, two))
        o = hull.out((one[0] + two[0]) / 2, (one[1] + two[1]) / 2 * s)
        clay.bar(part, p, q, o, wide, thick, tone, lift=lift, **k)


def fin(clay, part, path, chords, up, tones, n=7, thick=.15, back=(0, 1, 0), lead=None, rib=None, glow=None, rim=.20, twin=False, start=0.0, bev=.022, slim=.60):
    """a fin along its span: n planks that lie across it from the front edge to the hind edge, each thinner than the one before it, a strong half in front and a thin one behind.
    path, chords, up, thick = as in _fins.fin, back = where its hind edge lies, tones = from the root to the tip, lead = tones of the beam along the front edge, rib = tones of
    a second beam in the middle, glow = the tone of a hind edge of light in the part's Glow, rim = how far that stands out, start = where the planks begin (the root in the body)
    -> edge(t, s) = a place on its front edge (s = -1) or hind edge (1), frame(t) = its middle there, the ways along, to the hind edge and out of the flat side, half its depth"""
    c = F.curve(path, 30)
    w = np.interp(np.linspace(0, 1, 31), np.linspace(0, 1, len(chords)), chords) / 2
    w, most = np.maximum(w, .07 * w.max()), w.max()
    on = lambda rows, t: A([np.interp(t * 30, np.arange(31), rows[:, i]) for i in range(rows.shape[1])])         # noqa: E731

    def frame(t):
        d = X.unit(on(c, min(1, t + .04)) - on(c, max(0, t - .04)))
        e = X.unit(np.cross(d, A(up, float)))
        e = e if e @ A(back, float) > 0 else -e
        return on(c, t), d, e, np.cross(d, e), on(w[:, None], t)[0]
    edge = lambda t, s: frame(t)[0] + frame(t)[2] * frame(t)[4] * s                                             # noqa: E731
    deep = lambda t: most * thick * (1 - slim * t)                                                              # noqa: E731
    tone = lambda row, t: row[min(len(row) - 1, int(t * len(row)))]                                             # noqa: E731
    lit = part if part.endswith("Glow") else part + "Glow"
    for i in range(n):
        t0, t1 = (start + (1 - start) * ((i + e) / n) ** .92 for e in (0, 1))
        t = (t0 + t1) / 2
        p, d, e, o, q = frame(t)
        half = max(np.linalg.norm(edge(t1, s) - edge(t0, s)) for s in (-1, 1)) / 2 * 1.10
        q = q * (1 + .05 * (-1) ** i)
        clay.bar(part, p - e * q, p + e * q * .35, o, half, deep(t), tone(tones, t), twin=twin, bev=bev)
        clay.bar(part, p + e * q * .10, p + e * q, o, half * .97, deep(t) * .55, tone(tones, min(.999, t + .5 / n)), twin=twin, bev=0)
        if glow and t > .08:
            clay.bar(lit, p + e * (q - .06), p + e * (q + rim * min(1, .45 + t)), o, half * .94, deep(t) * .76, glow, twin=twin, bev=0)
    for row, s, r, end, high in ((lead, -.92, .11, 1.0, 1.30), (rib, .02, .07, .74, 1.28)):
        if row:
            m = max(3, round(n * .7 * end))
            for i in range(m):
                t0, t1 = (end * (i + e) / m for e in (0, 1))
                t = (t0 + t1) / 2
                clay.bar(part, edge(t0, s), edge(t1, s), frame(t)[3], most * r * (1 - .62 * t / end), deep(t) * high, tone(row, t / end), twin=twin, bev=bev, cut=(-.06, 1.06))
    return edge, frame


def rail(f, line, up, wide, thick, tones, part=None, twin=True, m=None, **k):
    """bars one after the other along a line in a Frame; up = the way their flat side looks, or fn(middle)"""
    c = F.curve(line, m) if m else A(line, float)
    for i, (a, z) in enumerate(zip(c, c[1:])):
        f.bar(a, z, up((a + z) / 2) if callable(up) else up, wide, thick, tones[i % len(tones)], part=part, twin=twin, cut=(-.07, 1.07), **k)


def teeth(f, part, line, count, wide, long, tone, down=(0, 0, -1), out=(1, -.6, 0), flat=.62, lean=0.0, steps=3, grow=(.62, 1), each=1, hook=.10):
    """broad pointed teeth on both sides of a jaw in a Frame: line = from the corner of the mouth to its middle in front, wide = half the width of the largest, grow = the
    size of the first and the last one, steps = pieces of a tooth, each = only every so many of them, lean = how far they lean outwards, hook = how far the tip bends in"""
    c = F.curve(line, 40)
    far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    for i in range(0, count, each):
        at = lambda e: A([np.interp((i + .5 + e) / count * far[-1], far, c[:, j]) for j in range(3)])           # noqa: E731, B023
        p, o = at(0), X.unit(np.cross(at(.4) - at(-.4), (0, 0, 1.0)))
        o = o if o @ A(out, float) > 0 else -o
        k = grow[0] + (grow[1] - grow[0]) * i / max(1, count - 1)
        d, l = X.unit(A(down, float) + o * lean), long * k
        path = [p - d * .05, p + d * l * .42 + o * hook * .3 * l, p + d * l * .76 + o * hook * .3 * l, p + d * l - o * hook * l] if steps == 3 else [p - d * .05, p + d * l * .55, p + d * l - o * hook * l]
        for j, (a, z) in enumerate(zip(path, path[1:])):
            w = wide * k * ((1, .68, .34) if steps == 3 else (1, .52))[j]
            f.bar(a, z, o, w, wide * k * flat * (1 - .22 * j), tone, part=part, twin=True, cut=(-.08 if j else 0, 1), bev=0)


def touch(clay, part, p, way):
    """where a line that comes from outside against `way` through p meets the blocks of a part (clay.hit in one step, for the many places on a trunk)"""
    w, best = X.unit(way), -9.0
    for q in clay.all:
        if q["part"] == part and not q["ghost"]:
            o, d = (A(p, float) - q["c"]) @ q["R"], w @ q["R"]
            d = np.where(np.abs(d) < 1e-9, 1e-9, d)
            lo, hi = np.minimum((-q["h"] - o) / d, (q["h"] - o) / d).max(), np.maximum((-q["h"] - o) / d, (q["h"] - o) / d).min()
            best = max(best, hi) if hi > lo else best
    return A(p, float) + w * (best if best > -9 else 0)


def comb(clay, part):
    return F.Skin([p for q in clay.all if q["part"] == part and q["h"].min() > .06 for p, _, _ in clay.polys(q)])
