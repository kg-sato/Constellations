"""_bare_dogs: wolves, dogs, foxes without fur (see _bare.py). One clean closed trunk with its neck (TRUNK, the recipes ask trunk() for it), a coat that is painted, a full tail of rings.
Each has a pattern of its own: hanging moons (lunar), lightning (spark), icicles (rime), fox fire (void), split light (prism), rain (cloud), lava (magma), veins of gold (marble)."""
import inspect
import math
import re
import sys

import numpy as np

import _bare as B
import _fit
import _fix_cats as C
import _voxel as V
from _bare import A, mix, teeth, unit

BARE, PAINT, HAIR, ALL = {}, {}, {}, {}
MINE = "VoidKitsune LunarWolf CloudPuppy PrismFox MagmaHound MarbleCerberus RimeWolf SparkWolf MechaDog".split()
if set(MINE) & set(sys.argv) and "claw" not in inspect.signature(B.paw).parameters:         # _hunters.legs() says claw=, paw() of _bare.py calls it claw_
    _paw = B.paw
    B.paw = lambda *a, claw=None, **k: _paw(*a, **({"claw_": claw} if claw is not None else {}), **k)
for _n in MINE[:-1]:
    BARE[_n] = {}
BARE["LunarWolf"] = dict(cubes=dict(fine=2))               # its moons and stars want finer squares
BARE["MarbleCerberus"] = dict(cubes=dict(step=1.4))     # three heads: larger blocks, or it has too many triangles
full = lambda c: A(B.MAIN.full(c))                          # noqa: E731      a colour as the paws and the head have it


# ------------------------------------------------------------------------------------------------ forms

# rows from the skull to the rump: y, z of the middle, half the width, how far up and how far down (across the way the line runs); then how many of them belong to the neck, and its part
TRUNK = dict(
    LunarWolf=([(-3.10, 4.78, .64, .36, .74), (-2.66, 4.56, .92, .68, 1.22), (-2.05, 4.16, 1.04, .88, 1.26), (-1.35, 3.74, 1.08, .94, 1.36), (-.55, 3.50, 1.00, .84, 1.16), (.30, 3.48, .82, .70, .78), (1.10, 3.52, .76, .62, .58),
                (1.80, 3.48, .78, .60, .56), (2.32, 3.38, .52, .42, .42)], 2, "Mane"),
    SparkWolf=([(-2.95, 3.66, .52, .30, .66), (-2.52, 3.50, .74, .54, 1.00), (-1.95, 3.30, .86, .76, 1.08), (-1.30, 3.08, .92, .84, 1.06), (-.55, 2.98, .86, .74, .92), (.25, 2.99, .70, .58, .64), (1.00, 3.03, .62, .50, .48), (1.65, 2.99, .66, .52, .50),
                (2.12, 2.90, .44, .36, .38)], 2, "Mane"),
    RimeWolf=([(-3.30, 4.10, .68, .36, .82), (-2.78, 3.92, .94, .66, 1.26), (-2.10, 3.68, 1.08, .96, 1.36), (-1.35, 3.36, 1.14, 1.04, 1.34), (-.55, 3.12, 1.04, .90, 1.12), (.25, 3.00, .88, .72, .82), (1.00, 2.98, .80, .62, .62), (1.70, 2.94, .82, .60, .60),
               (2.25, 2.84, .56, .44, .48)], 2, "Mane"),
    VoidKitsune=([(-2.34, 6.72, .42, .28, .28), (-2.08, 6.16, .60, .46, .50), (-1.92, 5.46, .62, .54, .58), (-1.74, 4.76, .68, .60, .70), (-1.40, 4.14, .80, .72, .92), (-.86, 3.68, .88, .76, 1.04), (-.25, 3.46, .84, .68, .92), (.45, 3.44, .74, .58, .68), (1.10, 3.46, .70, .56, .54),
                  (1.70, 3.46, .70, .56, .52), (2.10, 3.40, .50, .40, .40)], 4, "Neck"),
    CloudPuppy=([(-2.62, 4.28, .60, .38, .50), (-2.20, 4.02, .88, .68, .88), (-1.60, 3.54, 1.10, .96, 1.22), (-.92, 3.04, 1.22, 1.00, 1.18), (-.20, 2.82, 1.16, .92, 1.00), (.50, 2.80, 1.02, .80, .82), (1.20, 2.84, .96, .72, .68), (1.80, 2.80, .94, .70, .66),
                 (2.26, 2.72, .62, .48, .50)], 0, None),
    PrismFox=([(-2.62, 4.22, .40, .28, .34), (-2.24, 3.90, .56, .44, .56), (-1.78, 3.44, .62, .58, .74), (-1.24, 2.98, .70, .68, .88), (-.55, 2.70, .68, .62, .80), (.20, 2.60, .60, .54, .58), (.95, 2.60, .56, .48, .46), (1.55, 2.56, .60, .48, .46), (2.02, 2.48, .42, .34, .36)], 2, "Mane"),
    MagmaHound=([(-2.60, 4.40, .56, .36, .50), (-2.20, 4.18, .86, .68, .88), (-1.60, 3.72, 1.08, .92, 1.18), (-.92, 3.20, 1.20, 1.00, 1.20), (-.20, 2.90, 1.14, .92, 1.02), (.50, 2.84, 1.00, .78, .82), (1.20, 2.84, .92, .70, .68), (1.86, 2.80, .90, .68, .64),
                 (2.32, 2.70, .58, .46, .48)], 0, None),
    MarbleCerberus=([(-2.32, 3.02, .92, .84, .70), (-1.86, 3.12, 1.44, 1.06, .98), (-1.20, 3.16, 1.62, 1.18, 1.18), (-.50, 3.18, 1.52, 1.08, 1.12), (.20, 3.24, 1.26, .92, .94), (.90, 3.28, 1.06, .78, .78), (1.60, 3.28, 1.06, .76, .72),
                     (2.20, 3.22, 1.00, .72, .68), (2.66, 3.12, .66, .48, .50)], 0, None))


def rings(rows, n=12, power=2.5):
    """rounds of a trunk, each across the way its line runs: broad planes above, below and at the sides"""
    P, out = A(rows)[:, :2], []
    for i, (y, z, w, up, dn) in enumerate(rows):
        d = unit(unit(P[min(i + 1, len(P) - 1)] - P[i] + 1e-9) + unit(P[i] - P[max(i - 1, 0)] + 1e-9)) if 0 < i < len(P) - 1 else unit(P[1] - P[0] if i == 0 else P[-1] - P[-2])
        g = 2 * np.pi * (np.arange(n) + .5) / n
        s, c = np.sin(g), np.cos(g)
        r = (np.abs(s) ** power + np.abs(c) ** power) ** (-1 / power)
        h = c * r * np.where(c > 0, up, dn)
        out.append(np.stack([w * s * r, y - d[1] * h, z + d[0] * h], 1))
    return out


def plate_mid(pid, i, k):
    """the middle of a plate of the trunk: between the rounds i and i + 1, the k-th from the top down -> its place on the side (y, z)"""
    a, z = rings(TRUNK[pid][0])[i:i + 2]
    return np.mean([a[k], a[k + 1], z[k], z[k + 1]], 0)[1:]


def raised(pieces, part, by=.060):
    """lines of light on a part of another name would be buried by the blocks under them: their outer side goes up, their root stays in the skin, so that they do not stand off like wires"""
    g = C.Ground(part)
    for q in pieces:
        V_ = A(q["V"])
        s = np.sign(V_[:, 0].mean())
        skin = [g.hit((0, y, z), (s, 0, 0)) for _, y, z in V_]
        up = np.array([k is None or v * s > k[0] * s for v, k in zip(V_[:, 0], skin)])
        q["V"] = V_ + np.outer(up, (s * by, 0, 0))
    return pieces


def trunk(clay, pid, tone):
    """called by the recipes"""
    rows, k, neck = TRUNK[pid]
    R = rings(rows)
    if k:
        clay.form(neck, R[:k + 1], tone)
        c = R[k - 1] * .4 + R[k] * .6
        R = [c.mean(0) + (c - c.mean(0)) * .86] + R[k:]      # the trunk goes on inside the neck, which nods with the head
    clay.form("Body", R, tone)
    was, laid = clay.tube, []                               # a leg is one mass: the kit's second muscle lay almost in the plane of the first, and both tore each other

    def tube(part, line, sizes, *a, **k):
        laid.append(part)
        if part.startswith("Leg"):
            if laid.count(part) > 1:
                return None
            sizes = [(w * 1.06, t * 1.24) for w, t in sizes]
        return was(part, line, sizes, *a, **k)
    clay.tube = tube


def pipe(line, radii, tones, n=8, flat=1.0, up=(0, 0, 1), caps=(True, True), turn_=.5):
    """a closed form along hard corners: rings at the places of the line, tones = (from, to) for each stretch"""
    P, out = A(line), []
    d = [unit(P[1] - P[0])] + [unit(unit(P[i + 1] - P[i]) + unit(P[i] - P[i - 1])) for i in range(1, len(P) - 1)] + [unit(P[-1] - P[-2])]
    x = unit(np.cross(A(up), d[0])) if abs(A(up) @ d[0]) < .95 else A(1, 0, 0)
    R = []
    for p, r, w in zip(P, radii, d):
        x = unit(x - w * (x @ w))
        y = np.cross(w, x)
        g = 2 * np.pi * (np.arange(n) + turn_) / n
        r = r if np.ndim(r) else (r, r * flat)
        R.append(p + np.outer(np.cos(g) * r[0], x) + np.outer(np.sin(g) * r[1], y))
    for i, (a, z) in enumerate(tones):
        out.append(B.loft([R[i], R[i + 1]], [A(a), A(z)], (i == 0 and caps[0], i == len(tones) - 1 and caps[1])))
    return out


def crumb(at):
    """a part of the carved twin that is not needed any more still wants a surface: it lies inside the body"""
    return [dict(V=A([A(at) + A(q) * .02 for q in ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))]), F=[(0, 1, 2), (0, 3, 1), (0, 2, 3), (1, 3, 2)], C=np.full((4, 3), 200.0), U=np.zeros((4, 2)), smooth=False)]


def shorn(name):
    """what the older hand work puts on a creature (face, ears, stones, cuffs), without any of its hair"""
    keep = {(o, n): getattr(o, n) for o, n in ((C, "forelock"), (C, "brush"), (C, "hanging"), (C, "skirt"), (C.Coat, "round"), (C.Coat, "core"), (C.Coat, "lay"))}
    for o, n in keep:
        setattr(o, n, (lambda *a, **k: crumb((0, 0, 3))[0]) if n in ("core", "lay") else (lambda *a, **k: []))
    crack = C.Ground.crack
    keep[C.Ground, "crack"] = crack
    C.Ground.crack = lambda self, *a, **k: crack(self, *a[:8], *[.015 for _ in a[8:]], **k)          # it had stood above the highest step in .12 round it: there are no steps any more
    try:
        return C.HAIR[name]()
    finally:
        for (o, n), f in keep.items():
            setattr(o, n, f)


BROW = (.150, .700, .105), (.585, 1.085, .245)                 # the bar over the eye lies on the brow to its end: it had stood off the temple like a plank


def things(pid):
    """the older repairs of what it wears run first (seated gear, the measured face); f(a) is what is different now"""
    def add(f):
        def go(a):
            C.NOW.update(air=a, faces=[], sinks=[])
            was, C.faces = C.faces, lambda *q, **k: was(*q, **{"at": BROW, **k})
            f(a)
            C.faces = was
        ALL[pid] = go
        return f
    return add


def bare_of(a, *parts):
    """all the hard pieces that lie on these parts go"""
    for n in parts:
        if n in a.parts:
            a.out(n, [j for q in a.pieces(n) for j in q[0]])


def spine(pid):
    """-> f(q): how far along the line from the skull to the rump a place lies, and how far above that line (below = less than 0)"""
    P = A(TRUNK[pid][0])[:, :2]
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]

    def f(q):
        p, best, at, up = q[:, 1:], np.full(len(q), 1e9), np.zeros(len(q)), np.zeros(len(q))
        for i, (a, z) in enumerate(zip(P, P[1:])):
            d = (z - a) / (L[i + 1] - L[i])
            t = (p - a) @ d
            t = np.clip(t, -9 if i == 0 else 0, 9 if i == len(P) - 2 else L[i + 1] - L[i])
            r = p - a - t[:, None] * d
            far = np.linalg.norm(r, axis=1)
            near = far < best
            best, at, up = np.where(near, far, best), np.where(near, L[i] + t, at), np.where(near, r @ A(-d[1], d[0]), up)
        return at, up
    return f


def head(i=0):
    return C.NOW["faces"][i][1]


def widened(pieces, i=0):
    """what shines on the temples lies on the broader face"""
    h, w = head(i), C.NOW["own"].get("wide", 1)
    for q in pieces:
        v = (A(q["V"]) - h.o) @ h.R / h.k
        v[:, 0] *= np.where(np.abs(v[:, 0]) > .3, w, 1)
        q["V"] = v @ h.R.T * h.k + h.o
    return pieces


def coat_of(done, *names):
    """the smooth planes of the face and its blocks may be painted too, not what lies on them"""
    laid = [id(q) for s in C.NOW["sinks"] for q in s]
    for n in names or ("Head", "Jaw"):
        for q in done.get(n, ()):
            if not q["smooth"] and id(q) not in laid and len(q["F"]) > 6:
                q["skin"] = True


# ------------------------------------------------------------------------------------------------ painting

_GRID = {}


def _grid(n):
    """a triangle cut into n * n small ones -> the shares of its three corners at each place, the small triangles"""
    if n not in _GRID:
        at = {(i, j): k for k, (i, j) in enumerate((i, j) for i in range(n + 1) for j in range(n + 1 - i))}
        w = A([(n - i - j, i, j) for i, j in at]) / n
        t = [(at[i, j], at[i + 1, j], at[i, j + 1]) for i, j in at if i + j < n] + [(at[i + 1, j], at[i + 1, j + 1], at[i, j + 1]) for i, j in at if i + j < n - 1]
        _GRID[n] = w, np.array(t)
    return _GRID[n]


def _calm(L, tol):
    """a line with only the corners it needs"""
    if len(L) < 3:
        return L
    a, d = L[0], L[-1] - L[0]
    r = L - a
    far = np.linalg.norm(r, axis=1) if d @ d < 1e-12 else np.abs(r[:, 0] * d[1] - r[:, 1] * d[0]) / np.linalg.norm(d)
    k = int(far.argmax())
    return A([L[0], L[-1]]) if far[k] <= tol else np.vstack([_calm(L[:k + 1], tol)[:-1], _calm(L[k:], tol)])


def mark(s, which, f, tone, near=.05, only=None, side=None, tol=.005):
    """stands for Skin.mark(): the border is followed on a fine grid, but only the corners it needs stay, and each face is laid anew round them. So a coat with many points costs a fifth of the triangles"""
    from mathutils.geometry import delaunay_2d_cdt
    for n, i, q in s.pieces(which, False):
        if "steps" in q:
            s.blocks(n, i, q).mark(f, tone, only, False, side)
            continue
        P, C_, N = s._tri(q)
        ok = np.ones(len(P), bool)
        if side is not None:
            ok &= side(N)
        if only is not None:
            ok &= only(C_.mean(1))
        Po, Co, No, In = [P[~ok]], [C_[~ok]], [N[~ok]], [np.zeros((~ok).sum(), bool)]
        P, C_, N = P[ok], C_[ok], N[ok]
        if not len(P):
            continue
        cuts = np.clip(np.ceil(np.linalg.norm(P - np.roll(P, 1, 1), axis=2).max(1) / near), 1, 28).astype(int)
        for m in np.unique(cuts):
            ids = np.flatnonzero(cuts == m)
            w, cells = _grid(m)
            v = f(np.einsum("ka,tad->tkd", w, P[ids]).reshape(-1, 3)).reshape(len(ids), -1)
            v = np.where(np.abs(v) < 1e-7, 1e-7, v)
            full_, none = (v > 0).all(1), (v < 0).all(1)
            for pick, yes in ((full_, True), (none, False)):
                Po.append(P[ids[pick]]), Co.append(C_[ids[pick]]), No.append(N[ids[pick]]), In.append(np.full(pick.sum(), yes))
            for t in np.flatnonzero(~(full_ | none)):
                p, c, u, at, links = P[ids[t]], C_[ids[t]], v[t], {}, {}
                for cell in cells[np.ptp((u[cells] > 0).astype(int), axis=1) > 0]:
                    ends = []
                    for a, z in ((0, 1), (1, 2), (2, 0)):
                        a, z = sorted((int(cell[a]), int(cell[z])))
                        if (u[a] > 0) != (u[z] > 0):
                            at[a, z] = w[a] + (w[z] - w[a]) * u[a] / (u[a] - u[z])
                            ends.append((a, z))
                    links.setdefault(ends[0], []).append(ends[1])
                    links.setdefault(ends[1], []).append(ends[0])
                x = unit(p[1] - p[0])
                M = np.stack([x, np.cross(N[ids[t]], x)], 1)
                flat = (p - p[0]) @ M
                pts, edges, left = [*flat], [], set(links)
                for start in sorted(links, key=lambda e: len(links[e])):              # open lines first, then the closed ones
                    if start not in left:
                        continue
                    way = [start]
                    left.discard(start)
                    while True:
                        go = [e for e in links[way[-1]] if e in left]
                        if not go:
                            break
                        way.append(go[0])
                        left.discard(go[0])
                    if len(way) > 2 and way[0] in links[way[-1]]:
                        way.append(way[0])
                    L = A([at[e] for e in way]) @ flat
                    if np.ptp(L, axis=0).max() < (.02 if way[0] == way[-1] else 1e-4):         # a short line may cut a long thin face
                        continue
                    k = len(L) // 2
                    L = _calm(L, tol) if way[0] != way[-1] else np.vstack([_calm(L[:k + 1], tol)[:-1], _calm(L[k:], tol)])
                    e = range(len(pts), len(pts) + len(L) - 1)
                    pts += [*L]
                    edges += [(j, j + 1) for j in e]
                got = delaunay_2d_cdt([tuple(e) for e in pts], edges, [], 0, 1e-5)
                U = A([tuple(e) for e in got[0]])
                T = np.array([t_ for t_ in got[2] if len(t_) == 3]).reshape(-1, 3)
                a, d = U[T[:, 1]] - U[T[:, 0]], U[T[:, 2]] - U[T[:, 0]]
                area = a[:, 0] * d[:, 1] - a[:, 1] * d[:, 0]
                T = T[np.abs(area) > 1e-6]
                if not len(T):
                    continue
                T = np.where((area[np.abs(area) > 1e-6] < 0)[:, None], T[:, ::-1], T)
                share = np.linalg.solve(np.vstack([flat.T, np.ones(3)]), np.vstack([U.T, np.ones(len(U))])).T
                Pn = (share @ p)[T]
                Po.append(Pn), Co.append((share @ c)[T]), No.append(np.tile(N[ids[t]], (len(T), 1))), In.append(f(Pn.mean(1)) > 0)
        P, C_, N, In = np.concatenate(Po), np.concatenate(Co), np.concatenate(No), np.concatenate(In)
        size = lambda p: np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1).sum()            # noqa: E731
        assert abs(size(P) / size(s._tri(q)[0]) - 1) < .005, "the painter has torn a hole into " + n
        if In.any():
            flat = P[In].reshape(-1, 3)
            new = np.broadcast_to(A(tone(flat) if callable(tone) else tone), (len(flat), 3))
            C_[In] = (new * B.light_of(np.repeat(N[In][:, None], 3, 1).reshape(-1, 3))).reshape(-1, 3, 3)
        s._parts[n][i] = s._back(q, P, C_)


def painted(f):
    def go(s):
        s.mark = lambda *a, **k: mark(s, *a, **k)
        f(s)
    return go


def like(*cols, tol=.17):
    """which faces have a colour of this kind, light or dark"""
    K = [A(c) / max(A(c)) for c in cols]
    return lambda c: np.min([np.linalg.norm(c / np.maximum(c.max(1, keepdims=True), 1) - k, axis=1) for k in K], 0) < tol


def run(v, at, cols):
    """a run of colour along the numbers v"""
    c = A(cols)
    return np.stack([np.interp(v, at, c[:, i]) for i in range(3)], 1)


def jag(u, step, heights, lean=.5, power=1.0, phase=0.0):
    """a border whose points are not alike: how far it hangs at the place u. power above 1 = thin points (icicles), below 1 = round ones"""
    w = u / step + phase
    i = np.floor(w).astype(int)
    t = w - i
    return A(heights)[i % len(heights)] * np.where(t < lean, t / lean, (1 - t) / (1 - lean)) ** power


def arcs(u, step, high, phase=0.0):
    t = (u / step + phase) % 1
    return high * np.sqrt(np.clip(1 - (2 * t - 1) ** 2, 0, 1))


def cracks(lines, axes=(1, 2)):
    """strokes with hard corners: lines = [([(a, b, half width), ...]), ...]"""
    def f(q):
        p, best = q[:, axes], np.full(len(q), -9.0)
        for line in lines:
            L = A(line)
            for a, z in zip(L, L[1:]):
                d = z[:-1] - a[:-1]
                s = np.clip((p - a[:-1]) @ d / max(d @ d, 1e-9), 0, 1)
                best = np.maximum(best, a[-1] + (z[-1] - a[-1]) * s - np.linalg.norm(p - a[:-1] - s[:, None] * d, axis=1))
        return best
    return f


def moved(field, y=0.0, z=0.0, size=1.0, turn_=0.0):
    """the same field at another place of the side"""
    c, s = math.cos(math.radians(turn_)), math.sin(math.radians(turn_))

    def f(q):
        a, b = (q[:, 1] - y) / size, (q[:, 2] - z) / size
        return field(np.stack([q[:, 0], a * c + b * s, b * c - a * s], 1)) * size
    return f


def shape(*pts):
    """a closed outline (y, z), its corners in order: positive inside"""
    P = A(pts)

    def f(q):
        p, near, odd = q[:, 1:], np.full(len(q), 9.0), np.zeros(len(q), bool)
        for a, z in zip(P, np.roll(P, -1, 0)):
            d = z - a
            t = np.clip((p - a) @ d / (d @ d), 0, 1)
            near = np.minimum(near, np.linalg.norm(p - a - t[:, None] * d, axis=1))
            hit = (a[1] > p[:, 1]) != (z[1] > p[:, 1])
            with np.errstate(divide="ignore", invalid="ignore"):
                odd ^= hit & (p[:, 0] < a[0] + (p[:, 1] - a[1]) * d[0] / d[1])
        return np.where(odd, near, -near)
    return f


def any_of(*fs):
    return lambda q: np.max([f(q) for f in fs], 0)


OUT = lambda N: np.abs(N[:, 0]) > .28                      # noqa: E731      the outer and inner sides


def flank(s, sg):
    """only the faces that look away from the creature on the side sg"""
    return lambda N: N[:, 0] * sg > .25


def outer(s, which, field, tone, **k):
    """a mark on the outer side of the limbs and the trunk, left and right alike"""
    for sg in (1, -1):
        for n in s.names(which):
            if n[-1] in "LR" and n.startswith(("Leg", "Shin")) and (n[-1] == "L") != (sg > 0):
                continue
            s.mark(n, field, tone, side=flank(s, sg), **k)


def cap(h, line, peak=1.02, spread=.5, hang=None):
    """the dark of the back runs over the crown to a point between the eyes. line = (y, z) along the side of the face, in the measures of the head"""
    y_, z_ = zip(*line)

    def f(q):
        v = (q - h.o) @ h.R / h.k
        side = v[:, 2] - np.interp(v[:, 1], y_, z_)
        if hang:
            side = side + hang(v[:, 1])
        return np.minimum(side, v[:, 1] - peak - spread * np.abs(v[:, 0])) * h.k
    return f


def local(h, f):
    """a field in the measures of the head"""
    return lambda q: f((q - h.o) @ h.R / h.k) * h.k


def limb(s, tag):
    """-> f(q): how far a place of a leg lies above the ground along the leg, and how far round it"""
    h, k, w, (x, y) = s.o.LEGS[tag]
    P = A([(x, y, 0), (x, y + .12, .34), w, k, h, A(h) + (0, 0, .6)])
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]

    def f(q):
        best, at, turn_ = np.full(len(q), 1e9), np.zeros(len(q)), np.zeros(len(q))
        for i, (a, z) in enumerate(zip(P, P[1:])):
            d = (z - a) / (L[i + 1] - L[i])
            t = np.clip((q - a) @ d, 0, L[i + 1] - L[i])
            r = q - a - t[:, None] * d
            far = np.linalg.norm(r, axis=1)
            near = far < best
            best, at, turn_ = np.where(near, far, best), np.where(near, L[i] + t, at), np.where(near, np.arctan2(r[:, 0] * (1 if tag[1] == "L" else -1), -r[:, 1]), turn_)
        return at, turn_ * .32
    return f


def socks(s, high, tone, teeth_, rim=None, wide=.10, which="Shin{0}|Leg{0}"):
    """dark feet with a border: high = {FL: how far up the leg, ...} or one, teeth_(u) = the points that stand up from it"""
    for tag in ("FL", "FR", "HL", "HR"):
        g, z = limb(s, tag), high[tag] if isinstance(high, dict) else high

        def f(q, w=0.0):
            t, u = g(q)
            return z + w + teeth_(u) - t                    # noqa: B023
        if rim is not None:
            s.mark(which.format(tag), lambda q: f(q, wide), rim)         # noqa: B023
        s.mark(which.format(tag), f, tone)


def faced(*names, i=0):
    """which faces of the head have one of these tones of its own (coat and pale, if not told), in whatever light"""
    t = C.NOW["faces"][i][0].tones
    K, want = A([t[n] for n in t]), [n in (names or ("coat", "pale")) for n in t]

    def f(c):
        k = np.clip((c @ K.T) / (K * K).sum(1), .55, 1.2)
        return np.array(want)[np.linalg.norm(c[:, None] - k[..., None] * K[None], axis=2).argmin(1)]
    return f


def throat(s, tone, i=0, part="Head|Jaw"):
    """behind the corner of the mouth one looked at the dark of the throat from outside"""
    s.mark(part, local(head(i), lambda v: np.minimum(v[:, 1] - 1.02, -.36 - v[:, 2])), tone, only=faced("throat", "mouth", i=i), side=lambda N: (np.abs(N[:, 0]) > .2) | (N[:, 1] > -.2))


# ------------------------------------------------------------------------------------------------ LunarWolf: the night hangs over its back in moons

PALE, SILVER, VIOLET, NIGHT, MOON = A(238, 242, 255), A(180, 188, 236), A(112, 92, 220), A(40, 28, 120), A(255, 226, 112)


@things("LunarWolf")
def _(a):
    C.LunarWolf(a)
    C.NOW["own"].update(size=.90, wide=1.16, nose=.80, long=1.20)
    a.lift("Crescent", (0, .16, -.52), size=.54, motion="reign")       # "moon is too big"
    for n in ("ShinFL", "ShinHR"):                          # the broken shackles hung on its feet like boards
        a.out(n, [j for q in a.pieces(n) if q[1][2] < (.98 if n == "ShinFL" else 9) for j in q[0]])


def lunar_wolf(done):
    old = shorn("LunarWolf")
    h = head()
    coat_of(done)
    line = [(0, 1.90, 3.42), (.06, 2.65, 3.50), (.30, 3.50, 3.30), (.66, 4.35, 3.30), (.92, 5.10, 3.70), (.98, 5.62, 4.28)]
    ears = {n: [C.ear(h.at((.44 * s, 1.50, .28)), h.at((.80 * s, 2.02, 1.22)), h.R @ A(.4 * s, -1, .3), .30 * h.k, NIGHT * 1.35, VIOLET, deep=.55)] for n, s in (("EarL", 1), ("EarR", -1))}
    return dict(HeadGlow=widened(old["HeadGlow"]), **ears, Tail=B.tail(line, (.30, .44, .58, .62, .48, .10), (SILVER, SILVER, PALE, PALE), [(.20, .38, VIOLET), (.46, .62, VIOLET), (.72, 1.0, NIGHT)], None, m=13))


HAIR["LunarWolf"] = lunar_wolf


def lunar_coat(s):
    h = head()
    s.ground("Body|Mane|Leg..|Shin..", lambda q, d: run(q[:, 2], (1.6, 3.2, 4.4), (SILVER, PALE, SILVER)))
    s.ground("Head|Jaw", lambda q, d: run(q[:, 2], (2.4, 4.2, 5.2), (SILVER, PALE, PALE)), only=faced())
    throat(s, SILVER)
    line = lambda y: np.interp(y, (-3.1, -2.3, -1.4, -.4, .7, 1.6, 2.4), (4.30, 3.96, 3.62, 3.50, 3.62, 3.62, 3.50))            # noqa: E731
    back = lambda w: lambda q: q[:, 2] - line(q[:, 1]) + arcs(q[:, 1], .74, .46, .1) + w                                       # noqa: E731
    s.mark("Body|Mane|Leg..", back(.13), A(176, 164, 250))
    s.mark("Body|Mane|Leg..", back(0), lambda q: run(q[:, 2], (3.2, 3.9, 4.6), (VIOLET, NIGHT * 1.25, NIGHT)))
    s.mark("Head", cap(h, ((.9, .42), (1.1, .27), (1.45, .06), (1.95, -.20)), 1.06, .55, lambda y: arcs(y, .29, .12)), lambda q: run(q[:, 2], (4.2, 5.4), (NIGHT * 1.3, NIGHT)), only=like(PALE, SILVER))
    # the moon on its way: from the new one to the half
    star = shape(*[(math.sin(t) * r, math.cos(t) * r) for t, r in zip(np.arange(8) * np.pi / 4, (1, .40) * 4)])
    outer(s, "Body|Mane", any_of(*[moved(star, *plate_mid("LunarWolf", i, k), r) for i, k, r in ((1, 1, .19), (2, 0, .15), (2, 1, .21), (3, 1, .16), (4, 0, .17), (6, 1, .17), (7, 0, .13))]), PALE, near=.03)          # each star in the middle of a plate
    moon = lambda y, z, r, k: lambda q: np.minimum(r - np.hypot(q[:, 1] - y, q[:, 2] - z), np.hypot(q[:, 1] - y - r * k, q[:, 2] - z - r * k * .4) - r * .92)          # noqa: E731
    outer(s, "Leg.L|Leg.R|Body", any_of(moon(1.52, 2.66, .40, .50), moon(-1.34, 2.60, .32, .50)), VIOLET)
    socks(s, dict(FL=1.05, FR=1.05, HL=.84, HR=.84), full((46, 36, 100)), lambda u: arcs(u, .50, .26), A(176, 164, 250), .09)


PAINT["LunarWolf"] = painted(lunar_coat)


# ------------------------------------------------------------------------------------------------ SparkWolf: a storm on its back, lightning along the border

BLUE, SKY, STORM, DEEP, ICE, GOLD = A(20, 112, 250), A(90, 190, 255), A(16, 44, 190), A(12, 20, 110), A(226, 238, 255), A(255, 226, 40)


@things("SparkWolf")
def _(a):
    C.SparkWolf(a)
    bare_of(a, "ShinHL", "ShinHR")
    C.NOW["own"].update(wide=1.10)


def spark_wolf(done):
    old = shorn("SparkWolf")
    h = head()
    coat_of(done)
    got = {n: old[n] for n in old if n not in ("Mane", "ManeGlow", "Tail", "EarL", "EarR")}
    widened(got["HeadGlow"])
    line = [(0, 1.80, 2.94), (0, 2.45, 3.00), (0, 3.45, 3.02), (0, 3.02, 3.98), (0, 4.10, 4.24), (0, 4.02, 5.30), (0, 4.62, 6.05)]
    got["Tail"] = [dict(q, skin=True) for q in pipe(line, (.26, .36, .50, .56, .54, .38, .02), [(DEEP, STORM), (STORM, BLUE), (BLUE, STORM), (STORM, BLUE), (GOLD, GOLD * (1, .80, .5)), (A(255, 246, 150), GOLD)], up=(1, 0, 0))]
    g = C.Ground("Mane", "Body")
    bolt = [(-.44, .34, .3), (-.10, .10, 1.0), (-.22, -.06, 1.0), (.20, -.20, .9), (.06, -.32, .7), (.36, -.56, .05)]
    got["ManeGlow"] = [q for s in (1, -1) for q in g.crack((0, -2.06, 3.50), (s, 0, 0), (0, 0, 1), [[(a * -s, b, w) for a, b, w in bolt]], .050, (255, 255, 255), .72, .03)] or crumb((0, -2, 3.3))
    for n, s in (("EarL", 1), ("EarR", -1)):
        got[n] = [C.ear(h.at((.42 * s, 1.50, .30)), h.at((.78 * s, 2.16, 1.20)), h.R @ A(.4 * s, -1, .35), .27 * h.k, STORM, SKY, DEEP, deep=.55)]
    return got


HAIR["SparkWolf"] = spark_wolf


def spark_coat(s):
    h = head()
    s.ground("Body|Mane|Leg..|Shin..", lambda q, d: run(q[:, 2], (1.0, 2.6, 3.4), (BLUE * .86, BLUE, SKY * .92)))
    s.ground("Head|Jaw", lambda q, d: run(q[:, 2], (1.4, 3.2), (ICE * .92, ICE)), only=faced())
    throat(s, ICE * .92)
    zig = lambda y: jag(y, 1.02, (.78, .50, .66), .18)                                                          # noqa: E731
    line = lambda y: np.interp(y, (-3, -2.2, -1.2, -.2, .8, 1.5, 2.2), (3.42, 3.22, 3.02, 3.06, 3.16, 3.08, 3.02))            # noqa: E731
    back = lambda w: lambda q: q[:, 2] - line(q[:, 1]) + zig(q[:, 1]) + w                                       # noqa: E731
    low = lambda q: np.interp(q[:, 1], (-3, -2.2, -1.3, -.3, .8, 2.2), (2.90, 2.56, 2.26, 2.26, 2.58, 2.58)) - q[:, 2]                 # noqa: E731
    s.mark("Body|Mane", low, lambda q: run(q[:, 2], (1.9, 2.7), (ICE * .92, ICE)))
    s.mark("Body|Mane|Leg..", back(.15), GOLD)
    s.mark("Body|Mane|Leg..", back(0), lambda q: run(q[:, 2], (2.7, 3.3, 3.9), (STORM, STORM * .8 + DEEP * .2, DEEP)))
    s.mark("Head", cap(h, ((.9, .42), (1.1, .27), (1.45, .06), (1.95, -.16)), 1.04, .55, lambda y: jag(y, .30, (.20, .12), .2)), lambda q: run(q[:, 2], (3.2, 4.2), (STORM, DEEP)), only=like(ICE))
    bolt = cracks([[(-.40, .52, .02), (-.02, .16, .085), (-.16, .02, .075), (.18, -.22, .07), (.04, -.34, .055), (.30, -.74, .0)], [(.18, -.22, .05), (.46, -.34, .035), (.50, -.52, 0)]])
    outer(s, "LegH.|ShinH.", moved(bolt, 1.42, 2.36, .92), GOLD)
    socks(s, dict(FL=.92, FR=.92, HL=.78, HR=.78), full((32, 46, 116)), lambda u: jag(u, .67, (.34, .22), .18))


PAINT["SparkWolf"] = painted(spark_coat)


# ------------------------------------------------------------------------------------------------ RimeWolf: snow on its back that hangs down in icicles

SLATE, STEEL, FROST, SNOW, CYAN = A(24, 38, 116), A(44, 74, 178), A(140, 206, 250), A(246, 252, 255), A(60, 170, 246)


@things("RimeWolf")
def _(a):
    C.RimeWolf(a)
    C.NOW["own"].update(wide=1.06)
    bare_of(a, "ShinFL", "ShinFR")                          # a lock with a stiff chain on one leg, a sleeve of ice on the other: now both wear ice


def rime_wolf(done):
    old = shorn("RimeWolf")
    h = head()
    coat_of(done)
    got = {n: old[n] for n in old if n not in ("Mane", "Tail", "EarL", "EarR", "LegHL", "LegHR")}
    widened(got["HeadGlow"])
    ice = (A(40, 120, 220), A(150, 222, 255), SNOW)
    got.update(C.cuffs({"FL": ((1.14, -1.38, 1.62), (1.10, -2.24, .80), .50, .40), "FR": ((-1.14, -.70, 1.60), (-1.08, -.86, .80), .50, .40)}, ice, CYAN, .07))
    line = [(0, 1.85, 2.92), (.05, 2.60, 2.84), (.24, 3.40, 2.42), (.48, 4.15, 2.10), (.64, 4.90, 2.24), (.70, 5.45, 2.72)]
    got["Tail"] = B.tail(line, (.32, .50, .66, .68, .50, .08), (SLATE, STEEL, STEEL, FROST), [(.22, .36, SNOW), (.44, .58, SNOW), (.70, 1.0, SNOW)], None, m=13)
    for n, s in (("EarL", 1), ("EarR", -1)):
        got[n] = [C.ear(h.at((.42 * s, 1.52, .30)), h.at((.76 * s, 2.06, 1.06)), h.R @ A(.35 * s, -1, .2), .27 * h.k, STEEL, FROST, SLATE, deep=.55)]
    return got


HAIR["RimeWolf"] = rime_wolf


def rime_coat(s):
    h, sp = head(), spine("RimeWolf")
    s.ground("Body|Mane|Leg..|Shin..", lambda q, d: run(q[:, 2], (.8, 2.4, 3.6), (SLATE, STEEL * .92, STEEL)))

    def snow(w):
        def f(q):
            u, up = sp(q)
            return up - np.interp(u, (0, 1.2, 2.2, 3.2, 4.4, 6), (.14, .22, .34, .30, .22, .10)) + jag(u, .40, (1.05, .42, .74, .30, .90, .52), .5, 1.6, .2) + w
        return f
    s.ground("Head|Jaw", lambda q, d: run(q[:, 2], (1.6, 3.4, 4.6), (SLATE * 1.2, STEEL * .95, STEEL)), only=faced("coat"))
    s.ground("Head|Jaw", lambda q, d: run(q[:, 2], (1.6, 3.4), (STEEL, A(78, 126, 224))), only=faced("pale"))
    throat(s, SLATE * 1.2)
    s.mark("Body|Mane|Leg..", snow(.10), CYAN)
    s.mark("Body|Mane|Leg..", snow(0), lambda q: run(sp(q)[1], (-.75, -.1, .45), (FROST, A(206, 236, 255), SNOW)))
    s.mark("Head", cap(h, ((.9, .42), (1.1, .28), (1.45, .08), (1.95, -.10)), 1.02, .42, lambda y: jag(y, .24, (.34, .14, .24), .5, 1.6)), SNOW, only=like(STEEL, SLATE))
    socks(s, dict(FL=.80, FR=.80, HL=.74, HR=.74), full((222, 238, 254)), lambda u: jag(u, .40, (.70, .34, .54), .5, 1.5), CYAN, .08)


PAINT["RimeWolf"] = painted(rime_coat)


# ------------------------------------------------------------------------------------------------ VoidKitsune: white as porcelain, fox fire climbs up from its paws and down from its crown

PORCELAIN, LILAC, FLAME, DARK, VOID = A(252, 248, 255), A(206, 192, 252), A(142, 66, 255), A(74, 26, 190), A(34, 16, 104)


def rope(part, near, at, way, high, r, tones, turns=9, gap=.0, size=1.0):
    """a rope of two strands that lies round a finished neck -> its pieces, its foremost place"""
    a, d, c = C.NOW["air"], unit(A(way)), A(at)
    f = unit(A(0, -1, 0) - d * (A(0, -1, 0) @ d))
    u, v = np.cross(d, f), f
    mid, rad = _fit.skin_hull(np.vstack([_fit.dense(_fit.skin_faces(a, n)) for n in (part, *near)]), c, d, u, v, high, size)
    o, g, out = c + u * mid[0] + v * mid[1], np.linspace(-np.pi, np.pi, 57), []
    R = np.interp(g, np.r_[_fit.ROUNDS, np.pi], np.r_[rad, rad[0]]) + gap
    for ph, t in zip((0, np.pi), tones):
        w = g * turns + ph
        p = o + (u * np.cos(g)[:, None] + v * np.sin(g)[:, None]) * (R + r * .9 + r * .72 * np.cos(w))[:, None] + d * (r * .80 * np.sin(w))[:, None]
        out.append(V.tube(p, np.full((len(p), 2), r), t, d, n=5, m=len(p), smooth=False))
    k = np.interp(np.pi / 2, g, R)
    return out, o + v * (k + r * 1.7)


@things("VoidKitsune")
def _(a):
    was, C.strip = C.strip, lambda a, *n: was(a, *[k for k in n if k != "Neck"])
    C.VoidKitsune(a)
    C.strip = was
    bare_of(a, "Neck")
    got, front = rope("Neck", ("Body",), (0, -1.62, 4.52), (0, .42, -.92), .22, .105, (A(246, 178, 48), A(255, 214, 96)), size=1.1)
    a.rope = got
    V_ = np.vstack([A([tuple(a.parts["Bell"].verts[i]) for i in f]) for f in a.parts["Bell"].faces])
    top = V_[np.abs(V_[:, 0]) < .3]
    top = A(0, top[top[:, 2] > top[:, 2].max() - .1][:, 1].mean(), top[:, 2].max())
    a.lift("Bell", front - top + (0, -.04, -.02), motion="sway", parent="Neck")


TAILS = {}


def void_kitsune(done):
    old = shorn("VoidKitsune")
    h = head()
    coat_of(done)
    got = {n: old[n] for n in old if n not in ("Neck", "EarL", "EarR")}
    got["Neck"] = [q for q in done["Neck"]] + C.NOW["air"].rope
    got["BodyGlow"] = crumb((0, 0, 3.4))                    # three strokes on the flank: the fire on its back tells it now
    for n, s in (("EarL", 1), ("EarR", -1)):
        got[n] = [C.ear(h.at((.46 * s, 1.52, .28)), h.at((.98 * s, 2.30, 1.62)), h.R @ A(.26 * s, -1, .1), .40 * h.k, PORCELAIN, FLAME, VOID, bow=(.02 * s, .05, 0), t=(-.12, .08, .28, .52, .78, 1), w=(.80, .96, 1.0, .82, .48, .03), deep=.5)]
    root = A(0, 1.95, 3.62)
    for i in range(9):                                      # nine tails in a wheel: clean, full, each with two rings and a flame at its end
        q = i - 4
        name = "Tail" if q == 0 else "Tail%d%s" % (abs(q), "L" if q > 0 else "R")
        a = np.radians(q * 20.5)
        d, side = A(np.sin(a), 0, np.cos(a)), A(np.cos(a), 0, -np.sin(a)) * (1 if q >= 0 else -1)
        long, back = (6.3, 6.0, 5.9, 5.5, 5.0)[abs(q)], .35 * (i % 2)
        o = root + (.13 * q, -.05 * abs(q), -.12 * abs(q))
        line = V.curve(A([o, o + d * long * .20 + (0, .55 + back, -.15), o + d * long * .45 + side * .32 + (0, .95 + back * 1.6, 0), o + d * long * .72 - side * .10 + (0, .85 + back * 1.6, 0), o + d * long * .90 - side * .25 + (0, .45 + back * 1.4, 0)]), 13)
        k = 1 - .04 * abs(q)
        got[name] = B.tail(line, A(.14, .36, .56, .68, .66, .50, .30) * k, (LILAC, PORCELAIN, PORCELAIN, PORCELAIN), [(.46, .56, LILAC), (.64, .74, FLAME), (.80, 1.0, FLAME)], None, n=8, m=10, flat=.86, up=(0, -1, 0), soft=.5)
        e, w = line[-1], unit(line[-1] - line[-2])
        at = lambda t, x=0.0: e + w * t + side * x                                                              # noqa: E731, B023
        got[name] += [dict(p, skin=True) for p in pipe([at(-.30), at(.05, .05), at(.55, .02), at(1.05, -.06), at(1.46, .05)], [(r * k, r * k * .8) for r in (.24, .47, .43, .21, .02)], [(DARK, DARK), (DARK, FLAME), (FLAME, FLAME), (FLAME, A(214, 176, 255))], up=(0, -1, 0))]
        for p in got[name]:                                 # all nine are clean rings
            p["skin"] = False
    return got


HAIR["VoidKitsune"] = void_kitsune


def fire(u, step=.46, heights=(.95, .50, .74, .40), phase=0.0):
    """tongues that lean over to one side"""
    return jag(u, step, heights, .74, 1.25, phase)


def void_coat(s):
    h, sp = head(), spine("VoidKitsune")
    s.ground("Body|Neck|Leg..|Shin..", lambda q, d: run(q[:, 2], (1.2, 2.6, 3.6), (LILAC, A(232, 224, 255), PORCELAIN)))

    s.ground("Head|Jaw", lambda q, d: run(q[:, 2], (4.0, 5.4), (A(232, 224, 255), PORCELAIN)), only=faced())
    throat(s, LILAC)

    def mantle(w):
        def f(q):
            u, up = sp(q)
            return up - np.interp(u, (0, 1.4, 2.6, 3.6, 5.0, 6.6), (.10, .30, .46, .62, .66, .66)) + fire(u, .84, (.72, .40)) * np.interp(u, (0, 4.2, 6.2), (1, .9, .6)) + w
        return f
    s.mark("Body|Neck", mantle(.09), A(190, 130, 255))
    s.mark("Body|Neck", mantle(0), lambda q: run(sp(q)[0], (0, 2.4, 6), (DARK, FLAME, DARK)))
    s.mark("Head", cap(h, ((.9, .44), (1.1, .33), (1.5, .16), (1.95, -.05)), 1.30, .30, lambda y: fire(y, .30, (.26, .14, .20))), lambda q: run(q[:, 2], (6.2, 7.2), (FLAME, DARK)), only=like(PORCELAIN, tol=.14))
    socks(s, dict(FL=1.05, FR=.95, HL=.95, HR=.95), full((38, 24, 80)), lambda u: jag(u, .50, (.66, .34, .52), .70, 1.15), FLAME, .11)


PAINT["VoidKitsune"] = painted(void_coat)


# ------------------------------------------------------------------------------------------------ PrismFox: a fox whose tail breaks the light

ORANGE, RUST, WHITE, PLUM, AQUA = A(255, 112, 22), A(206, 56, 18), A(255, 250, 246), A(58, 10, 66), A(130, 246, 255)
SPLIT = (A(255, 52, 116), A(150, 60, 244), A(28, 112, 250), A(50, 214, 252))


@things("PrismFox")
def _(a):
    C.PrismFox(a)
    C.NOW["own"].update(size=.80, nose=.54, long=1.30, wide=1.04)
    a.move("Body", (-1.2, .1, 1.4), (1.2, .8, 3.4), (0, 0, .10))                        # the older repair had let the bag down
    a.out("Body", [j for q in a.pieces("Body") if q[3][0] - q[2][0] > 1.0 for j in q[0]])                      # its girth goes all round this trunk now, see below
    a.lift("Prism", (0, .30, 1.34), size=.92, motion="reign")


def _facets(tris, tone):
    """loose flat faces of one colour, looking away from the tail"""
    F = [tuple(range(3 * i, 3 * i + 3)) for i in range(len(tris))]
    P = A(tris)
    n = unit(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]))
    mid = A(0, 4.45, 4.7)
    P = A([q if (q.mean(0) - mid) @ k > 0 else q[::-1] for q, k in zip(P, n)])
    n = unit(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]))
    return dict(V=P.reshape(-1, 3), F=F, C=np.clip(np.repeat(A(tone) * B.light_of(n), 3, 0), 0, 255), U=np.zeros((3 * len(F), 2)), smooth=False)


def prism_fox(done):
    old = shorn("PrismFox")
    h = head()
    coat_of(done)
    got = {n: old[n] for n in old if n not in ("Mane", "ManeGlow", "BodyGlow", "LegHL", "LegHR", "Body")}
    girth, _ = C.cuff("Body", (0, .43, 2.58), (0, 1, 0), .26, (A(150, 160, 200), A(204, 214, 240), A(250, 252, 255)), A(112, 60, 40), (), .035, 18, (0, 0, 1), .20, .012, 1.3)
    got["Body"] = done["Body"] + girth
    got["ManeGlow"], got["BodyGlow"] = crumb((0, -1.6, 3.2)), crumb((0, 0, 2.6))
    for n, s in (("EarL", 1), ("EarR", -1)):                # large ears: that is a fox
        root, tip, look = h.at((.44 * s, 1.50, .28)), h.at((.98 * s, 1.98, 1.66)), h.R @ A(.30 * s, -1, .15)
        got[n] = [C.ear(root, tip, look, .42 * h.k, ORANGE, PLUM * 1.5, PLUM, deep=.5)]
        o = unit(look - unit(tip - root) * (look @ unit(tip - root)))
        got[n + "Glow"] = [V.blade([root + (tip - root) * t - o * .03 for t in (.10, .32, .54, .74)], .17 * h.k, np.tile(o, (4, 1)), (255, 255, 255), .03, .5, .10, 0)]
    line = [(0, 1.60, 2.52), (0, 2.25, 2.40), (0, 3.05, 2.42), (0, 3.80, 2.80), (0, 4.34, 3.50), (0, 4.52, 4.26)]
    rows = [(.66, .745, SPLIT[0]), (.745, .83, SPLIT[1]), (.83, .915, SPLIT[2]), (.915, 1.0, SPLIT[3])]
    got["Tail"] = B.tail(line, (.20, .44, .70, .80, .72, .56), (RUST, ORANGE, ORANGE), rows, None, m=7, soft=0)
    for q in got["Tail"][-4:]:                              # the four bands of the split light are too narrow for the painter
        q["skin"] = False
    L = V.curve(A(line), 121)
    c, d = L[-1], unit(L[-1] - L[-6])
    x, y = A(1, 0, 0), np.cross(d, (1, 0, 0))
    ring = lambda r, t, off=0.0: c + d * t + y * off + r * A([x * np.cos(g) + y * np.sin(g) for g in 2 * np.pi * (np.arange(8) + .5) / 8])       # noqa: E731
    ice = A(250, 254, 255), A(132, 226, 250)                 # the white tip of a fox is a cut crystal here, its sides light and dark in turns
    p, q, e = ring(.565, 0), ring(.61, .34), c + d * 1.70 - y * .12
    for j in range(8):
        k = (j + 1) % 8
        got["Tail"] += [_facets([(p[j], p[k], q[k]), (p[j], q[k], q[j])], ice[1 - j % 2] * .97), _facets([(q[j], q[k], e)], ice[j % 2])]
    got["TailGlow"] = [V.sheet([ring(.54, -.045), ring(.592, -.03), ring(.588, .03), ring(.53, .045)], np.full((4, 8, 3), 255.0), False, True, (False, False))]          # a line of light where the crystal begins
    return got


HAIR["PrismFox"] = prism_fox


def prism_coat(s):
    h, sp = head(), spine("PrismFox")
    fur = lambda q, d: run(q[:, 2], (1.2, 2.5, 3.3), (ORANGE, ORANGE, RUST))                                      # noqa: E731
    s.ground("Body|Leg..|Shin..", fur)
    s.ground("Mane", lambda q, d: run(sp(q)[1], (-.2, .5), (ORANGE, RUST)))
    s.ground("Head|Jaw", lambda q, d: run(((q - h.o) @ h.R / h.k)[:, 2], (-.2, .40), (ORANGE, A(236, 84, 16))), only=faced())
    throat(s, WHITE * .94)

    def bib(q):                                             # throat, breast and belly are white, the border runs back in long points
        u, up = sp(q)
        return np.interp(u, (0, .8, 1.8, 2.8, 4.2, 5.6), (.10, -.02, -.16, -.40, -.30, -.26)) - up + jag(u, .52, (.34, .16, .24), .78)
    s.mark("Mane|Body", bib, lambda q: run(q[:, 2], (1.8, 2.8), (A(238, 228, 240), WHITE)))

    def cheek(v):                                           # white from the lip to the cheeks; the bridge of the nose stays orange up to its end
        x, y, z = np.abs(v[:, 0]), v[:, 1], v[:, 2]
        low = np.interp(y, (0, .5, .75, .9, 1.25, 1.5, 1.95), (.02, .02, .02, -.08, -.14, -.10, .06)) - z + jag(y, .36, (.20, .10), .8) * (y > .8)
        return np.minimum(low, np.maximum(x - np.interp(y, (0, .4, .8, 1.0), (.06, .13, .22, .30)), -.10 - z))
    s.mark("Head", local(h, cheek), WHITE, only=like(ORANGE, A(236, 84, 16), WHITE))
    s.mark("Jaw", lambda q: q[:, 0] * 0 + 1, WHITE, only=like(ORANGE, A(236, 84, 16), WHITE))
    socks(s, dict(FL=1.42, FR=1.42, HL=.96, HR=.96), full((66, 24, 62)), lambda u: jag(u, .40, (.52, .26, .40), .5))


PAINT["PrismFox"] = painted(prism_coat)


# ------------------------------------------------------------------------------------------------ MagmaHound: basalt that lies on lava, one fire on its neck

STONE, ASH, EMBER, LAVA, HOT, COAL = A(116, 98, 124), A(78, 62, 90), A(196, 34, 18), A(255, 112, 20), A(255, 206, 64), A(30, 20, 40)


@things("MagmaHound")
def _(a):
    C.MagmaHound(a)
    C.NOW["own"].update(wide=1.04)
    bare_of(a, "Body")                                      # the collar was half in its chest, the spikes beside it: it gets a new one


def inner(line):
    """the light in a crest begins and ends inside it"""
    P = A(line)
    return [P[0] + unit(P[1] - P[0]) * .09 - (0, 0, .03), *(P[1:-1] - (0, 0, .03)), P[-1] - unit(P[-1] - P[-2]) * .09 - (0, 0, .03)]


def flame(line, radii, up=(0, -1, 0), tones=(HOT, A(255, 160, 30), LAVA, EMBER), n=6):
    """a tongue of fire: a closed form that runs out into a point"""
    c = [run(A([t]), np.linspace(0, 1, len(tones)), tones)[0] for t in np.linspace(0, 1, len(line))]
    return pipe(line, radii, list(zip(c, c[1:])), n, .8, up)


def magma_hound(done):
    was, C.on_head = C.on_head, lambda p, i=0, jaw=False: None if jaw else was(p, i, jaw)          # no beard
    old = shorn("MagmaHound")
    C.on_head = was
    h = head()
    coat_of(done)
    got = {n: old[n] for n in old if n not in ("ManeFace", "ManeGlow", "TailFace")}
    g = C.Ground("Body")
    top = lambda x, y: g.hit((x, y, 3), (0, 0, 1))                                                             # noqa: E731
    skull = lambda x, y, z: h.at((x, y, z))                                                                    # noqa: E731
    mid = [skull(0, 1.42, .30), skull(0, 1.98, .26), *[top(0, y) - (0, 0, .10) for y in (-1.95, -1.35, -.70, -.05)]]
    fire_ = (HOT, A(255, 170, 36), LAVA, EMBER)
    widened(got["HeadGlow"])
    for n in ("LegFL", "LegFR", "LegHL", "LegHR"):          # the cracks, and their burnt edges
        raised(got["Fire" + n[-2:]], n)
        raised(got[n][len(done[n]):], n, .054)
    comb = [B.crest(mid, [(0, -.2, 1), (0, .1, 1), (0, .3, 1), (0, .2, 1), (0, .1, 1), (0, 0, 1)], (.70, 1.15, 1.30, 1.20, .95, .45), fire_, .30, .80, .58, .84)]
    for s in (1, -1):                                       # a lower one on each side leans out
        side = [skull(.40 * s, 1.92, .16), *[A(x * s, y, 0) + (0, 0, (top(x * s, y))[2] - .14) for x, y in ((.60, -1.95), (.72, -1.35), (.70, -.72))]]
        comb.append(B.crest(side, [(.55 * s, 0, 1), (.7 * s, .2, 1), (.8 * s, .2, 1), (.8 * s, .1, 1)], (.60, .95, .90, .45), fire_, .24, .80, .58, .84))
    got["ManeFace"] = comb
    got["ManeGlow"] = [B.crest(inner(mid), [(0, -.2, 1), (0, .1, 1), (0, .3, 1), (0, .2, 1), (0, .1, 1), (0, 0, 1)], (.30, .52, .60, .55, .42, .20), (A(255, 255, 255),) * 2, .335, .80, .58, .84)]
    e = A(0, 3.20, 4.05)
    tip = flame([e, e + (0, .02, .22), e + (0, .02, .62), e + (0, .16, 1.10), e + (0, .10, 1.55), e + (0, .30, 2.05)], (.16, .40, .46, .34, .18, .01))
    for x, y, k in ((.30, .05, .74), (-.30, .05, .74), (0, .34, .62), (0, -.28, .56)):
        tip += flame([e + (x * .3, y * .3, .06), e + (x * 1.1, y * 1.1, .42), e + (x * 1.35, y * 1.35 + .04, .82 * k + .20), e + (x * 1.2, y * 1.3 + .16, 1.45 * k + .24)], (.18, .25, .18, .01), tones=(A(255, 160, 30), LAVA, EMBER))
    got["TailFace"] = tip
    got["TailGlow"] = old["TailGlow"]
    body = list(done["Body"])
    for y, k in ((.28, 1.0), (.88, .86), (1.44, .70), (1.92, .54)):               # thorns of obsidian go on behind the fire
        p = top(0, y) - (0, 0, .10)
        body += pipe([p, p + A(0, .10, .30) * k, p + A(0, .32, .66) * k, p + A(0, .64, .92) * k], [(.17 * k, .30 * k), (.13 * k, .22 * k), (.07 * k, .12 * k), .008], [(ASH, COAL), (COAL, COAL), (COAL, EMBER)], 6, up=(1, 0, 0))
    for b in old.get("Body", [])[len(done["Body"]):]:
        body.append(b)
    iron = A(62, 70, 100), A(128, 142, 176), A(214, 226, 244)
    at, way = A(0, -2.02, 4.02), unit(A(0, .62, -.78))
    ring, (p, o, up) = C.cuff("Body", at, way, .42, iron, (54, 60, 98), (), .07, 20, (0, -1, 0), .24, .02, 1.5)
    body += ring
    for t in (-64, -32, 0, 32, 64):
        t = math.radians(t)
        x = A(1, 0, 0)
        out = unit(o * math.cos(t) + x * math.sin(t))
        q = g.hit(at, out)
        if q is not None:
            body.append(V.tube([q + out * .04, q + out * .16, q + out * .46], [.115, .095, .006], iron[2], (0, 0, 1), 6, 5, False))
    got["Body"] = body
    return got


HAIR["MagmaHound"] = magma_hound


def magma_coat(s):
    h, sp = head(), spine("MagmaHound")
    rock = lambda q, d: run(q[:, 2], (.8, 2.2, 3.8), (ASH, STONE, ASH))                                          # noqa: E731
    s.ground("Body|Leg..|Shin..", rock, only=lambda c: c.max(1) < 175)
    s.ground("Head|Jaw", lambda q, d: run(q[:, 2], (2.0, 3.8, 4.8), (ASH, STONE, ASH)), only=faced("coat"))
    s.ground("Head|Jaw", lambda q, d: run(q[:, 2], (2.0, 3.8), (STONE, A(146, 128, 160))), only=faced("pale"))
    throat(s, ASH)

    def crust(w):                                           # cold and black where the fire stands, in broken plates too
        def f(q):
            u, up = sp(q)
            return up - np.interp(u, (0, 1.2, 2.4, 3.4, 4.6, 5.8), (.10, .16, .30, .34, .34, .20)) + jag(u, .74, (.46, .20, .34), .30) + w
        return f
    s.mark("Body|Leg..", crust(.05), EMBER, only=lambda c: c.max(1) < 175)
    s.mark("Body|Leg..", crust(0), COAL * 1.35, only=lambda c: (c.max(1) < 175) | like(EMBER)(c))

    def melt(w):                                            # its belly glows: the stone ends there in broken plates
        def f(q):
            u, up = sp(q)
            return np.interp(u, (0, 1.2, 2.4, 3.4, 4.6, 5.8), (-.70, -.72, -.74, -.62, -.36, -.34)) - up + jag(u, .66, (.40, .16, .30), .34) + w
        return f
    s.mark("Body", melt(.09), COAL)
    s.mark("Body", melt(0), lambda q: run(sp(q)[1], (-1.15, -.75, -.40), (HOT, LAVA, EMBER)))
    socks(s, .80, full((28, 18, 32)), lambda u: jag(u, .44, (.34, .14, .26), .34), LAVA, .06)


PAINT["MagmaHound"] = painted(magma_coat)


# ------------------------------------------------------------------------------------------------ CloudPuppy: a few clean clouds, rain on its flanks

SKYB, STORMB, LIGHTB, CLOUD, FOOT, RAIN = A(26, 124, 250), A(14, 62, 196), A(120, 206, 255), A(255, 255, 255), A(116, 142, 244), A(214, 242, 255)


def cloud(c, r, seed=0):
    """one block of a cloud with broad soft edges, white above and blue below, as the clouds of the game are"""
    a = np.random.default_rng(int(abs(A(c) @ (7, 13, 29)) * 100) + seed).uniform(-1, 1, 3) * (5, 5, 16)
    return _puff(c, 2 * (A(r) if np.ndim(r) else A(r, r, r)), V.turn(*a), CLOUD, FOOT, .24)


_puff = C.puff


def bolt(p, q, look, w):
    """a flash of lightning in its plain form: two blades that meet in a step. From p to q, looking to `look`, w = how broad against its length"""
    p, d, o = A(p), A(q) - A(p), unit(A(look))
    x = np.cross(unit(d), o) * np.linalg.norm(d) * w
    out = []
    for blade in (((-.30, 0), (.55, 0), (.20, .46), (-.62, .60)), ((-.26, .40), (.62, .40), (.02, 1.0), (-.10, .98))):
        r = A([p + d * t + x * a for a, t in blade])
        out.append(B.loft([r - o * .035, r + o * .035], [A(255, 255, 255)] * 2))
    return out


@things("CloudPuppy")
def _(a):
    C.CloudPuppy(a)
    C.NOW["own"].update(tusk=(.85, .80), wide=1.04)        # "bottom teeth too sharp"


def cloud_puppy(done):
    C.puff = lambda c, size, *k: cloud(c, A(size) * .60)
    old = shorn("CloudPuppy")
    C.puff = _puff
    coat_of(done)
    got = {n: old[n] for n in old if n not in ("Mane", "Tail", "ManeGlow", "TailGlow")}
    widened(got["HeadGlow"])
    ball = []
    for x, y, z, r in ((0, -1.62, 4.92, (.84, .72, .62)), (0, -.62, 4.40, (.92, .78, .60)), (0, .30, 3.84, (.66, .58, .42)), (0, -2.44, 3.02, (.62, .44, .44))):
        ball.append(cloud((x, y, z), r))
    for s in (1, -1):
        for x, y, z, r in ((.92, -1.80, 4.34, (.62, .64, .66)), (1.08, -.84, 3.86, (.68, .76, .68)), (.84, .10, 3.66, (.50, .52, .42)), (.98, -2.06, 3.34, (.60, .58, .72))):
            ball.append(cloud((x * s, y, z), r))
    got["Mane"] = ball
    tail = [((0, 2.20, 3.04), .44), ((0, 2.82, 3.44), (.62, .58, .54)), ((0, 3.30, 4.22), (.84, .74, .76)), ((0, 3.22, 5.10), (.62, .56, .58)), ((0, 3.00, 5.68), (.36, .34, .36))]
    got["Tail"] = [cloud(c, r) for c, r in tail]
    g = C.Ground("LegFL")
    out = max(q[0] for q in (g.hit((0, y, z), (1, 0, 0)) for y in (-1.35, -1.1, -.85) for z in (1.7, 2.1, 2.5, 2.9)) if q is not None) + .10
    got["ManeGlow"] = [b for s in (1, -1) for b in bolt((out * s, -1.16, 3.00), (out * s, -1.02, 1.62), (s, 0, 0), .20) + bolt((.90 * s, -2.42, 2.72), (.98 * s, -2.50, 1.78), (.4 * s, -1, 0), .20)]
    got["TailGlow"] = bolt((.30, 3.50, 3.52), (.34, 3.66, 2.44), (1, .4, 0), .20) + bolt((-.30, 3.50, 3.52), (-.34, 3.66, 2.44), (-1, .4, 0), .20)
    h, plum, pink = head(), A(60, 28, 70), A(240, 120, 168)
    line = A([(0, .52), (.13, .18), (.21, -.06), (.14, -.27), (-.14, -.27), (-.21, -.06), (-.13, .18)])
    for s, n in ((1, "LegHL"), (-1, "LegHR")):              # drops of rain on its haunches, each whole on the skin
        g, got[n] = C.Ground(n), list(done[n])
        for y, z, k in ((1.02, 2.62, .72), (1.46, 2.86, .95), (1.86, 2.58, .72)):
            q = g.hit((0, y, z), (s, 0, 0))
            if q is not None:
                got[n].append(C.plate(q + A(.050 * s, 0, 0), (s, 0, .10), (0, -.22, 1), line * k, [(1.0, -.10), (1.0, .020), (.80, .050)], [RAIN * .80, RAIN], RAIN))
    for n, s in (("EarL", 1), ("EarR", -1)):
        got[n] = [C.ear(h.at((.44 * s, 1.50, .28)), h.at((1.00 * s, 1.98, 1.02)), h.R @ A(.35 * s, -1, .1), .34 * h.k, plum, pink, bow=(.05 * s, 0, .06))]
    return got


HAIR["CloudPuppy"] = cloud_puppy


def cloud_coat(s):
    sp = spine("CloudPuppy")
    s.ground("Body|Leg..|Shin..", lambda q, d: run(q[:, 2], (.8, 2.2, 3.6), (SKYB, SKYB, STORMB)))
    s.ground("Head|Jaw", lambda q, d: run(q[:, 2], (2.4, 4.0, 4.9), (SKYB, SKYB, A(48, 146, 255))), only=faced("coat"))
    throat(s, SKYB)
    belly = lambda q: np.interp(sp(q)[0], (0, 2, 4, 6), (-.50, -.62, -.42, -.30)) - sp(q)[1] + arcs(sp(q)[0], .62, .20)           # noqa: E731
    s.mark("Body", belly, LIGHTB)
    socks(s, .72, full((58, 42, 60)), lambda u: arcs(u, .46, .13))


PAINT["CloudPuppy"] = painted(cloud_coat)


# ------------------------------------------------------------------------------------------------ MarbleCerberus: veins in the marble, seams of gold, one blue fire on each neck

MARBLE, SHADE, VEIN, GILT, AZURE, ROYAL, NAVY = A(250, 251, 255), A(206, 214, 244), A(150, 166, 220), A(250, 184, 40), A(70, 190, 255), A(24, 92, 240), A(18, 34, 140)


@things("MarbleCerberus")
def _(a):
    C.MarbleCerberus(a)


def marble_cerberus(done):
    old = shorn("MarbleCerberus")
    coat_of(done, "Head", "Jaw", "HeadL", "JawL", "HeadR", "JawR")
    got = dict(old)
    blue, g = (A(214, 250, 255), AZURE, ROYAL, NAVY), C.Ground("Body")
    got["Chain"] = crumb((0, 0, 3.2))                        # its torn end hung in the air beside its breast
    for i, m in enumerate(("", "L", "R")):
        h = head(i)
        x = (0, 1, -1)[i]
        neck = [(1.14 * x, -1.38, 3.82), (.80 * x, -1.0, 3.55)] if i else [(0, -1.60, 4.30), (0, -1.05, 3.70)]
        ups = [h.R @ A(0, -.1, 1), h.R @ A(0, .1, 1), unit(A(.25 * x, .35, 1)), unit(A(.15 * x, .4, 1))]
        line = [h.at((0, 1.42, .32)), h.at((0, 1.92, .30)), *[g.hit(p, u) - u * .10 for p, u in zip(neck, ups[2:])]]
        high = A(.66, 1.08, 1.05, .50) * h.k * (1 if i else .92)
        got["Mane" + m] = [B.crest(line, ups, high, blue, .27 * h.k, .72 * h.k, .58, .84)]
        got["Mane" + m + "Glow"] = [B.crest(inner(line), ups, high * .24, (A(255, 255, 255),) * 2, .295 * h.k, .72 * h.k, .58, .84)]
        for e, s in (("L", 1), ("R", -1)):
            got["Ear" + m + e] = [C.ear(h.at((.42 * s, 1.52, .30)), h.at((.82 * s, 2.04, 1.12)), h.R @ A(.35 * s, -1, .2), .27 * h.k, MARBLE, ROYAL, deep=.55)]
    back = [g.hit((0, y, 3.4), (0, 0, 1)) - (0, 0, .08) for y in (-.55, .10, .80, 1.50, 2.25)]
    got["Fire"] = [B.crest(back, (0, .1, 1), (.40, .62, .66, .56, .30), blue, .20, .62, .60, .84)]
    got["FireGlow"] = [B.crest(inner(back), (0, .1, 1), A(.40, .62, .66, .56, .30) * .24, (A(255, 255, 255),) * 2, .215, .62, .60, .84)]
    return got


HAIR["MarbleCerberus"] = marble_cerberus


def veins(seed, way, gap, wide, stir=1.0):
    """lines that wander through the stone in space and go on from one part to the next: where a wave that is stirred crosses nought. gap = how far apart, wide = half their width at the broadest -> field"""
    r = np.random.default_rng(seed)
    K, ph = r.normal(size=(5, 3)) * A(.9, 1.3, 1.8, 2.6, 3.8)[:, None], r.random(5) * 6.28
    way, M, mh = unit(A(way)) * np.pi / gap, r.normal(size=(3, 3)) * 1.1, r.random(3) * 6.28

    def wave(q):
        return q @ way + stir * np.sin(q @ K.T + ph) @ A(1.0, .75, .50, .26, .14)

    def f(q):
        w = wave(q)
        e = 1e-3
        g = np.sqrt(sum(((wave(q + d) - w) / e) ** 2 for d in np.eye(3) * e))
        thick = wide * np.clip(.35 + .9 * np.sin(q @ M.T + mh).mean(1) * 1.5, -.4, 1)               # it swells, gets thin and ends
        return thick - np.abs(np.sin(w)) / np.maximum(g, 2.0)
    return f


def marble_coat(s):
    s.ground("Body|Leg..|Shin..", lambda q, d: run(q[:, 2], (.6, 2.2, 3.6), (SHADE, MARBLE * .97, MARBLE)), size=1.6, only=lambda c: np.ptp(c, axis=1) < 70)
    for i, m in enumerate(("", "L", "R")):
        s.ground("Head%s|Jaw%s" % (m, m), lambda q, d: MARBLE, size=9, only=faced(i=i))
        throat(s, SHADE, i, "Head%s|Jaw%s" % (m, m))
    stone = like(MARBLE, SHADE, tol=.12)
    grey, gold = veins(5, (.3, 1, .7), 1.25, .060), veins(11, (-.2, .8, -.9), 2.3, .050, .95)
    s.mark("Body|Leg..", grey, VEIN, near=.12, only=stone, tol=.045)
    for i, m in enumerate(("", "L", "R")):                  # the muzzles stay clean
        h = head(i)
        s.mark("Head%s|Jaw%s" % (m, m), lambda q: np.minimum(grey(q), ((q - h.o) @ h.R / h.k)[:, 1] - 1.0), VEIN, near=.12, only=stone, tol=.045)          # noqa: B023
    s.mark("Body|Leg..|Shin..", gold, GILT, near=.12, only=stone, tol=.045)


PAINT["MarbleCerberus"] = painted(marble_coat)
