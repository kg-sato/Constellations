"""A body shaped from blocks: free, turned blocks of different sizes, laid on and into each other. Nothing is voxelised here.
    P = Pile(tones)                 tones = (deep, dark, middle, light): the colours of a coat from its seams to its back
    P.mass(part, rows, cut)         a large form: a chain of cross-sections (y, half width, z below, z above) with broken corners
    P.block(part, at, size, ...)    one block; pair=True lays its mirror image on the other side
    P.fur(part, spots, ...)         a row of small blocks that hang from a line and overlap
    P.lay(b)                        drops every face that lies inside another block of the same part and puts the rest on the creature"""
import numpy as np

import _fine as X
import beast_facets as F

A = np.array
AXES = {"x": (1, 2, 0), "y": (2, 0, 1), "z": (0, 1, 2)}      # the way a block looks out -> its two sides, that way


def frame(along, out):
    """a turned block: its x along, its y out, its z across"""
    y = X.unit(A(out, float))
    x = X.unit(A(along, float) - y * (A(along, float) @ y))
    return np.stack([x, y, np.cross(x, y)], 1)


class Pile:
    def __init__(self, tones, grey=None, middle=2.8, rise=.24):
        self.middle, self.rise = middle, rise
        self.tones, self.grey, self.got, self.dice = [A(c, float) for c in tones], grey, [], np.random.default_rng(3)

    def shade(self, t):
        """-1 = in the seams, 0 = the coat, 1 = the light on the back"""
        return F.ramp(list(zip((-1.2, -.6, 0, 1), self.tones)), float(np.clip(t, -1.2, 1)))

    def add(self, part, rows, tone, colour, flip=False):
        rows = [A(r, float) * ((-1, 1, 1) if flip else (1, 1, 1)) for r in rows]
        s = X.rings(rows, [(200, 200, 200)])
        n = A([F.normal(q) for q in s.q])
        t = tone + self.dice.uniform(-.07, .07)
        if self.grey is not None:
            s.c = [A(self.grey, float)] * len(s.q)
        elif colour is None:
            t += self.rise * (np.mean([q.mean(0)[2] for q in s.q]) - self.middle)      # lighter towards the back, darker towards the ground
            s.c = [self.shade(t + (.34 if z > .5 else -.45 if z < -.5 else 0)) for z in n[:, 2]]
        else:
            s.c = [np.clip(X.lighter(A(colour, float), .13 * z + .5 * (t - tone)), 0, 255) for z in n[:, 2]]
        self.got.append((part, s, n, A([q[0] @ m for q, m in zip(s.q, n)])))

    def mass(self, part, rows, cut=.15, tone=0.0, colour=None):
        out = []
        for y, w, lo, hi in rows:
            c = min(cut, w * .6, (hi - lo) * .4)
            out.append([(w - c, y, lo), (w, y, lo + c), (w, y, hi - c), (w - c, y, hi), (c - w, y, hi), (-w, y, hi - c), (-w, y, lo + c), (c - w, y, lo)])
        self.add(part, out, tone, colour)

    def block(self, part, at, size, turn=(0, 0, 0), tone=0.0, cut=.05, out="z", tip=(1, 1), pair=False, colour=None, side=1, whole=False):
        """at = its middle, size = (x, y, z), turn = degrees about x, y, z or a matrix, cut = how far its outer edges are broken, out = the way it looks ("-y" too),
        tip = how wide its outer end is against its foot, whole = the edges of its foot are broken as well"""
        h = A(size, float) / 2 * (1 + self.dice.uniform(-.006, .006, 3))         # no two blocks share a plane by chance
        R = F.turn(turn) if np.ndim(turn) == 1 else A(turn, float)
        i, j, k = AXES[out[-1]]
        e = -1 if out[0] == "-" else 1
        c = min(cut, .42 * h.min() * 2)

        def ring(t, less):
            m = A(tip) * (t + 1) / 2 + (1 - t) / 2
            q = np.zeros((4, 3))
            q[:, i], q[:, j], q[:, k] = A((1, 1, -1, -1)) * (h[i] * m[0] - less), A((-1, 1, 1, -1)) * (h[j] * m[1] - less), e * h[k] * t
            return q
        t = 1 - c / h[k]
        rows = ([ring(-1, c), ring(-t, 0)] if whole and c else [ring(-1, 0)]) + ([ring(t, 0), ring(1, c)] if c else [ring(1, 0)])
        for s in (1, -1) if pair else (side,):
            self.add(part, [r @ R.T + A(at, float) for r in rows], tone, colour, s < 0)

    def hit(self, part, start, way):
        """where a ray from inside leaves the outermost block of a part -> (place, where the surface looks)"""
        o, v, best = A(start, float), X.unit(A(way, float)), (0.0, None)
        for g in self.got:
            if g[0] != part:
                continue
            up, gap = g[2] @ v, g[3] - g[2] @ o
            go = up > 1e-9
            far = (gap[go] / up[go]).min()
            near = (gap[~go & (up < -1e-9)] / up[~go & (up < -1e-9)]).max(initial=-9)
            if near < far and far > best[0] and (gap[np.abs(up) <= 1e-9] >= 0).all():
                best = far, g[2][go][int(np.argmin(gap[go] / up[go]))]
        assert best[1] is not None, ("no block of", part, "in the way", start, way)
        return o + v * best[0], best[1]

    def fur(self, part, rays, way, long=.36, wide=.26, thick=.11, tone=0.0, flat=.12, pair=True, colour=None):
        """a row of small blocks that lie on the surface like shingles: rays = [(start inside, direction), ...], way = how they hang (or a function of the place),
        flat = how much they follow the surface under them (1) and how much the ray (0)"""
        got = [self.hit(part, o, v) + (v,) for o, v in rays]
        for i, (at, n, v) in enumerate(got):
            out = X.unit(n * flat + X.unit(A(v, float)) * (1 - flat))
            R = frame(way(at) if callable(way) else way, out)
            m = long * (1, .86, .96, .80, 1.04)[i % 5]
            self.block(part, at + R[:, 0] * m * .40 + out * thick * .12, (m, thick, wide), R, tone + (.10, -.08, .04)[i % 3], .03, "x", (.62, .74), pair, colour)

    def lay(self, b):
        n0 = n1 = 0
        for part in dict.fromkeys(g[0] for g in self.got):
            own = [g for g in self.got if g[0] == part]
            q, c = [], []
            for i, (_, s, _, _) in enumerate(own):
                for f, col in zip(s.q, s.c):
                    n0 += 1
                    if any(j != i and (f @ g[2].T <= g[3] + 1e-4).all() for j, g in enumerate(own)):
                        continue
                    n1 += 1
                    q.append(f)
                    c.append(col)
            b.put(part, F.Skin(q, c), studs=False)
        print("PILE", len(self.got), "blocks,", n0, "faces,", n1, "of them to be seen")
