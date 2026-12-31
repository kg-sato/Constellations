"""_pixel: the coat of a body of blocks (the owner, 30 December, on the bodies cut into plates: "can we redo this with the blocky style more? i dont really like the brick version").
A block has its colours in squares of its own grid, as the leopard of his video: every border is a stair of whole squares, nothing slants. Skin of _bare.py asks here for all pieces that carry
"steps" (put() of _step.py marks them); ground, mark and shade stay what they are for whoever paints. Nothing is cut before bake(): there each layer is covered with as few rectangles as its pattern
needs, and a run of colour goes on through them corner by corner."""
import sys

import numpy as np

A = lambda *x: np.array(x if len(x) > 1 else x[0], float)                                                       # noqa: E731
MAIN = sys.modules["__main__"]
LAP = .003
AT = ((.5, .5), (.2, .2), (.8, .2), (.2, .8), (.8, .8))     # where a square asks a field


def code(n):
    """how many squares a rectangle has along its two sides, as one number"""
    return n[0] + 1000.0 * n[1]


def lay(Q, u, w):
    """places on rectangles: Q = (m, 4, 3) corners, u, w = shares along the first and the second side"""
    u, w = u[:, None], w[:, None]
    return Q[:, 0] * (1 - u) * (1 - w) + Q[:, 1] * u * (1 - w) + Q[:, 2] * u * w + Q[:, 3] * (1 - u) * w


class Pix:
    def __init__(self, q, light_of):
        """takes the rectangles out of a piece; self.rest = what is no whole rectangle any more (next to an eye), or None"""
        T, n = np.array(q["F"]), q["steps"]["n"]
        P, C, a = A(q["V"])[T], A(q["C"])[T], q["steps"]["amb"]
        same = lambda x, y: np.abs(x - y).max(1) < 1e-6                                                          # noqa: E731
        two = same(P[:-1, 0], P[1:, 0]) & same(P[:-1, 2], P[1:, 1]) & (n[:-1] == n[1:])
        first, j = [], 0
        lone = np.ones(len(T), bool)
        while j < len(T) - 1:
            if two[j]:
                first.append(j)
                lone[j:j + 2] = False
                j += 2
            else:
                j += 1
        i = np.array(first, int)
        self.q, self.light = q, light_of
        self.Q, col, self.amb = (np.concatenate([x[i], x[i + 1][:, 2:]], 1) for x in (P, C, a))
        self.n = np.stack([n[i] % 1000, n[i] // 1000], 1).astype(int)
        N = np.cross(self.Q[:, 1] - self.Q[:, 0], self.Q[:, 2] - self.Q[:, 0])
        self.N = N / np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
        self.rest = None
        if lone.any():
            self.rest = {k: v for k, v in q.items() if k != "steps"} | dict(V=P[lone].reshape(-1, 3), C=C[lone].reshape(-1, 3), F=[tuple(t) for t in np.arange(3 * lone.sum()).reshape(-1, 3).tolist()], U=np.zeros((3 * lone.sum(), 2)))
        self.col = col / self.amb[:, :, None]
        self.who = np.repeat(np.arange(len(self.n)), self.n.prod(1))
        k = np.arange(len(self.who)) - np.repeat(np.r_[0, np.cumsum(self.n.prod(1))[:-1]], self.n.prod(1))
        self.i, self.j = k // self.n[self.who, 1], k % self.n[self.who, 1]
        self.at = [lay(self.Q[self.who], (self.i + u) / self.n[self.who, 0], (self.j + w) / self.n[self.who, 1]) for u, w in AT]
        self.d = self.N[self.who]
        self.now = lay(self.col[self.who], (self.i + .5) / self.n[self.who, 0], (self.j + .5) / self.n[self.who, 1])
        self.ops = []

    def do(self, mask, how):
        """how(places, directions, colours) -> new colours, for the squares of the mask"""
        if mask.any():
            self.now[mask] = how(self.at[0][mask], self.d[mask], self.now[mask])
            self.ops.append((mask, how))

    def ground(self, f, light, only):
        m = np.ones(len(self.who), bool) if only is None else np.broadcast_to(only(self.now), len(self.who)).copy()
        self.do(m, lambda p, d, c: np.broadcast_to(A(f(p, d)), (len(p), 3)) * self.light(d) * light)

    def mark(self, f, tone, only, keep, side, ok=None):
        """a square belongs to the field when two of its five places do; ok(places, directions) = where it may lie at all"""
        m = np.sum([f(p) > 0 for p in self.at], 0) >= 2
        if ok is not None:
            m &= ok(self.at[0], self.d)
        if side is not None:
            m &= side(self.d)
        if only is not None:
            m &= only(self.now)
        if not m.any():
            return
        mid = max(np.median(self.now[m] @ (.3, .59, .11)), 1)

        def how(p, d, c):
            new = np.broadcast_to(A(tone(p) if callable(tone) else tone), (len(p), 3))
            return new * (np.clip(c @ (.3, .59, .11) / mid, .7, 1.25)[:, None] if keep else self.light(d))
        self.do(m, how)

    def shade(self, f):
        def how(p, d, c):
            k = A(f(p))
            return c * (k[:, None] if k.ndim == 1 else k)
        self.do(np.ones(len(self.who), bool), how)

    def bake(self):
        """-> the piece with its paint"""
        if len(self.who) == 0:
            return None
        M = np.array([m for m, _ in self.ops], bool).T if self.ops else np.zeros((len(self.who), 0), bool)
        kinds, ids = np.unique(M, axis=0, return_inverse=True)
        ids = ids.ravel()
        ends = np.r_[0, np.cumsum(self.n.prod(1))]
        R = []                                              # which rectangle, its squares, its pattern
        for r, (nu, nw) in enumerate(self.n):
            t = ids[ends[r]:ends[r + 1]]
            if (t == t[0]).all():
                R.append((r, 0, 0, nu, nw, t[0]))
            else:
                t = t.reshape(nu, nw) + 1
                R += [(r, *x[:4], x[4] - 1) for x in MAIN.rectangles(t, np.zeros_like(t, bool))]
        R = np.array(R, int)

        def colours(R, u, w):
            r = R[:, 0]
            s, t = (R[:, 1] + (R[:, 3] - R[:, 1]) * u) / self.n[r, 0], (R[:, 2] + (R[:, 4] - R[:, 2]) * w) / self.n[r, 1]
            p, d, c = lay(self.Q[r], s, t), self.N[r], lay(self.col[r], s, t)
            for k, (_, how) in enumerate(self.ops):
                m = kinds[R[:, 5], k]
                if m.any():
                    c[m] = how(p[m], d[m], c[m])
            return c
        for _ in range(7):                                  # a long face whose colour does not run evenly is cut in two
            four = np.stack([colours(R, u, w) for u, w in ((.03, .03), (.97, .03), (.97, .97), (.03, .97))], 1)
            long = R[:, 3:5] - R[:, 1:3]
            cut = (np.abs(colours(R, .5, .5) - four.mean(1)).max(1) > 6) & (long.max(1) > 1)
            if not cut.any():
                break
            a, b = R[cut].copy(), R[cut].copy()
            ax = long[cut].argmax(1)
            k = np.arange(len(a))
            half = (a[k, 1 + ax] + a[k, 3 + ax]) // 2
            a[k, 3 + ax] = b[k, 1 + ax] = half
            R = np.concatenate([R[~cut], a, b])
        four = np.stack([colours(R, u, w) for u, w in ((.03, .03), (.97, .03), (.97, .97), (.03, .97))], 1)
        r = R[:, 0]
        size = np.stack([np.linalg.norm(self.Q[r, 1] - self.Q[r, 0], axis=1), np.linalg.norm(self.Q[r, 3] - self.Q[r, 0], axis=1)], 1)
        lap = LAP / np.maximum(size, 1e-6)
        lo, hi = R[:, 1:3] / self.n[r], R[:, 3:5] / self.n[r]
        lo, hi = np.where(R[:, 1:3] > 0, lo - lap, 0), np.where(R[:, 3:5] < self.n[r], hi + lap, 1)
        S = [(lo[:, 0], lo[:, 1]), (hi[:, 0], lo[:, 1]), (hi[:, 0], hi[:, 1]), (lo[:, 0], hi[:, 1])]
        P = np.stack([lay(self.Q[r], u, w) for u, w in S], 1)
        a = np.stack([lay(self.amb[r][:, :, None], u, w)[:, 0] for u, w in S], 1)
        C = np.clip(four * a[:, :, None], 0, 255)
        T = np.array([0, 1, 2, 0, 2, 3])
        n = np.repeat(code((R[:, 3] - R[:, 1], R[:, 4] - R[:, 2])), 2)
        return {**self.q, "V": P[:, T].reshape(-1, 3), "C": C[:, T].reshape(-1, 3), "F": [tuple(t) for t in np.arange(6 * len(R)).reshape(-1, 3).tolist()], "U": np.zeros((6 * len(R), 2)),
                "smooth": False, "steps": dict(n=n, amb=a[:, T].reshape(-1, 3))}
