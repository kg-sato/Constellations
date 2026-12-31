"""_bare_dogs: wolves, dogs, foxes without fur (see _bare.py). One clean closed trunk with its neck (TRUNK, the recipes ask trunk() for it), a coat that is painted, a full tail of rings.
Each has a pattern of its own: hanging moons (lunar), lightning (spark), icicles (rime), fox fire (void), split light (prism), rain (cloud), lava (magma), veins of gold (marble)."""
import inspect
import math
import re
import sys

import numpy as np

import _bare as B
import _crest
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
    LunarWolf=([(-3.10, 4.78, .64, .36, .74), (-2.66, 4.56, .92, .68, 1.22), (-2.05, 4.16, 1.04, .88, 1.26), (-1.35, 3.74, 1.06, 1.24, 1.36), (-.60, 3.50, .98, 1.02, 1.16), (.25, 3.46, .80, .54, .76), (1.00, 3.50, .74, .60, .56),
                (1.66, 3.46, .80, .80, .54), (2.30, 3.36, .52, .50, .40)], 2, "Mane"),
    SparkWolf=([(-2.95, 3.66, .52, .30, .66), (-2.52, 3.50, .74, .54, 1.00), (-1.95, 3.30, .86, .76, 1.08), (-1.30, 3.08, .92, 1.10, 1.06), (-.58, 2.98, .84, .86, .92), (.22, 2.98, .68, .44, .62), (.92, 3.01, .62, .50, .46), (1.55, 2.97, .70, .72, .48),
                (2.12, 2.88, .46, .44, .36)], 2, "Mane"),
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


SLIM = dict(PrismFox=.84, VoidKitsune=.90)              # finer legs than the kit makes them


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
            sizes = [(w * 1.06 * SLIM.get(pid, 1), t * 1.24 * SLIM.get(pid, 1)) for w, t in sizes]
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


def gum(s, tone, i=0):
    """a jaw that is drawn less open pushes the back of its gum through the cheek: there it has the colour of the coat"""
    s.mark("Jaw", local(head(i), lambda v: np.minimum(v[:, 1] - .80, v[:, 2] + .50)), tone, only=faced("throat", "mouth", i=i), side=lambda N: (np.abs(N[:, 0]) > .2) | (N[:, 1] > -.2) | (N[:, 2] > .2))


def throat(s, tone, i=0, part="Head|Jaw"):
    """behind the corner of the mouth one looked at the dark of the throat from outside"""
    s.mark(part, local(head(i), lambda v: np.minimum(v[:, 1] - 1.02, -.36 - v[:, 2])), tone, only=faced("throat", "mouth", i=i), side=lambda N: (np.abs(N[:, 0]) > .2) | (N[:, 1] > -.2))


# ------------------------------------------------------------------------------------------------ LunarWolf: the night hangs over its back in moons

PALE, SILVER, VIOLET, NIGHT, MOON = A(238, 242, 255), A(180, 188, 236), A(112, 92, 220), A(40, 28, 120), A(255, 226, 112)


@things("LunarWolf")
def _(a):
    C.LunarWolf(a)
    C.NOW["own"].update(size=.90, wide=1.16, nose=.80, long=1.20, gape=.70)          # the moves open the jaw
    a.lift("Crescent", (0, .16, -.52), size=.54, motion="reign")       # "moon is too big"
    for n in ("ShinFL", "ShinHR"):                          # the broken shackles hung on its feet like boards
        a.out(n, [j for q in a.pieces(n) if q[1][2] < (.98 if n == "ShinFL" else 9) for j in q[0]])


def lunar_wolf(done):
    old = shorn("LunarWolf")
    h = head()
    coat_of(done)
    line = [(0, 1.90, 3.42), (.06, 2.65, 3.50), (.30, 3.45, 3.30), (.62, 4.22, 3.26), (.90, 4.96, 3.62), (.98, 5.62, 4.30)]
    import _mold as M
    m = M.Mold(.10, silver=SILVER, coat=PALE, violet=VIOLET, night=NIGHT * 1.35, heart=VIOLET)
    m.plume("Tail", line, (.30, .50, .74, .80, .56, .06), ["silver"] * 2 + ["violet"] * 2 + ["coat"] * 2 + ["violet"] * 2 + ["coat"] * 2 + ["night"] * 4, (0, .09, .18, .27, .36, .45, .54, .62, .69, .76, .82, .87, .92, .965, 1), rc=.95, h=.105)
    for n, s in (("EarL", 1), ("EarR", -1)):
        m.ear(n, h.at((.44 * s, 1.50, .24)), h.at((.86 * s, 1.92, 1.40)), h.R @ A(.4 * s, -1, .2), .34 * h.k, .12 * h.k, "night", "heart")
    return M.own(dict(HeadGlow=widened(old["HeadGlow"])), m)


HAIR["LunarWolf"] = lunar_wolf


def lunar_coat(s):
    h = head()
    s.ground("Body|Mane|Leg..|Shin..", lambda q, d: run(q[:, 2], (1.6, 3.2, 4.4), (SILVER, PALE, SILVER)))
    s.ground("Head|Jaw", lambda q, d: run(q[:, 2], (2.4, 4.2, 5.2), (SILVER, PALE, PALE)), only=faced())
    throat(s, SILVER)
    gum(s, SILVER)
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
    import _mold                                            # its mane: the night of the coat, moonlight only at the tips; high over the shoulders, down to the cloth
    _mold.wolfmane(s, [("Body", -1.00, 1.22, 1.06, .11, .23, (0, 42, -42, 82, -82)), ("Body", -1.72, 1.40, 1.12, .34, .26, (21, -21, 64, -64)), ("Mane", -2.48, 1.44, 1.04, .16, .24, (0, 42, -42, 80, -80))],
                   dict(edge=tuple(NIGHT * .82), fire=tuple(NIGHT * 1.45), root=tuple(NIGHT * 1.9)), "238,242,255", "255,240,176", axis=((-2.6, 4.45), (-2.05, 4.05), (-1.35, 3.74), (-.60, 3.50), (.4, 3.46)))


PAINT["LunarWolf"] = painted(lunar_coat)


# ------------------------------------------------------------------------------------------------ SparkWolf: a storm on its back, lightning along the border

BLUE, SKY, STORM, DEEP, ICE, GOLD = A(20, 112, 250), A(90, 190, 255), A(16, 44, 190), A(12, 20, 110), A(226, 238, 255), A(255, 226, 40)


@things("SparkWolf")
def _(a):
    C.SparkWolf(a)
    bare_of(a, "ShinHL", "ShinHR")
    C.NOW["own"].update(wide=1.10, gape=.70)


def spark_wolf(done):
    old = shorn("SparkWolf")
    h = head()
    coat_of(done)
    got = {n: old[n] for n in old if n not in ("Mane", "ManeGlow", "Tail", "EarL", "EarR")}
    widened(got["HeadGlow"])
    import _mold as M
    for n in ("Runes", "RunesGlow"):                        # they circle over the fur that stands up now, not through it
        got[n] = [dict(q, V=A(q["V"]) + (0, 0, .84)) for q in got[n]]
    M.SPOTS["Runes"] = A(tuple(C.NOW["air"].b.emit["Runes"])) + (0, 0, .84)
    m = M.Mold(.10, deep_=DEEP, storm=STORM, blue=BLUE, sky=SKY, gold=GOLD, amber=GOLD * (1, .74, .4), heart=SKY)
    m.zigzag("Tail", [(1.80, 2.96), (3.50, 2.72), (3.08, 3.80), (4.46, 3.82), (4.20, 4.76), (4.74, 5.76)], (.32, .50, .54, .54, .50, .1), (("storm", "blue"), ("storm", "blue"), ("storm", "sky"), ("storm", "sky"), ("amber", "gold")), (3, 4), tip=.6)
    g = C.Ground("Mane", "Body")
    bolt = [(-.44, .34, .3), (-.10, .10, 1.0), (-.22, -.06, 1.0), (.20, -.20, .9), (.06, -.32, .7), (.36, -.56, .05)]
    got["ManeGlow"] = [q for s in (1, -1) for q in g.crack((0, -2.06, 3.50), (s, 0, 0), (0, 0, 1), [[(a * -s, b, w) for a, b, w in bolt]], .050, (255, 255, 255), .72, .03)] or crumb((0, -2, 3.3))
    for n, s in (("EarL", 1), ("EarR", -1)):
        m.ear(n, h.at((.42 * s, 1.50, .26)), h.at((.84 * s, 2.02, 1.40)), h.R @ A(.4 * s, -1, .2), .32 * h.k, .12 * h.k, "storm", "heart", "deep_")
    return M.own(got, m)


HAIR["SparkWolf"] = spark_wolf


def spark_coat(s):
    h = head()
    s.ground("Body|Mane|Leg..|Shin..", lambda q, d: run(q[:, 2], (1.0, 2.6, 3.4), (BLUE * .86, BLUE, SKY * .92)))
    s.ground("Head|Jaw", lambda q, d: run(q[:, 2], (1.4, 3.2), (ICE * .92, ICE)), only=faced())
    throat(s, ICE * .92)
    gum(s, ICE * .92)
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
    import _mold                                            # the same mane as the moon's wolf, charged: wedges of light at its tips
    _mold.wolfmane(s, [("Body", -.92, 1.12, .96, .08, .24, (0, 42, -42, 82, -82)), ("Body", -1.58, 1.28, 1.00, .30, .30, (21, -21, 64, -64)), ("Mane", -2.32, 1.32, .92, .14, .28, (0, 42, -42, 80, -80))],
                   dict(edge=tuple(DEEP * .85), fire=tuple(STORM * .72), root=tuple(STORM)), "255,226,40", axis=((-2.5, 3.40), (-1.95, 3.22), (-1.30, 3.08), (-.58, 2.98), (.3, 2.98)), long_tip=1.45, broad=.86)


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


def rime_ridge(s):
    """a ridge of great ice crystals over withers and back, two lower rows lean out over the shoulders; the thin splinters in the air are gone"""
    c = _crest.Crest(s.parts, s.o.PID, fresh="Needles NeedlesGlow", mid=A(64, 160, 246), tip=SNOW, armour=SLATE * 1.5, deep=SLATE)
    light = "BodyGlow", (150, 242, 255)
    for x, ys, high, out in ((0, (-1.95, -1.25, -.45, .35, 1.10), (1.35, 1.68, 1.62, 1.38, 1.0), 0), (.62, (-1.50, -.70), (1.45, 1.20), 30), (-.62, (-1.50, -.70), (1.45, 1.20), 30)):
        for y, z in zip(ys, high):
            up = V.turn(y=out * np.sign(x)) @ V.turn(x=-14 - 5 * (y + 1.2)) @ A(0, 0, 1)
            w = unit(A(0, 1, 0) - up * up[1])
            c.shard("Body", light, c.top(x, y) - up * .10, np.stack([np.cross(w, up), w, up], 1), z, z * .47)
    c.lay()


def rime_paint(s):
    rime_coat(s)
    rime_ridge(s)


PAINT["RimeWolf"] = painted(rime_paint)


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


def void_kitsune(done):
    import _mold as M
    old = shorn("VoidKitsune")
    got = {n: old[n] for n in old if n.startswith(("Shin", "Leg"))}
    got["Neck"] = [q for q in done["Neck"]] + C.NOW["air"].rope
    got["BodyGlow"], got["JawGlow"] = crumb((0, 0, 3.4)), crumb((0, -2.6, 5.9))
    m = M.Mold(.095, coat=PORCELAIN, white=PORCELAIN, nose=VOID, brow=FLAME, heart=FLAME, tip=VOID, lip=DARK, flame=FLAME, pale=(196, 150, 255), dark_=DARK, lilac=LILAC, gold=(255, 190, 52), brass=(214, 132, 34), mouth=(120, 40, 170))
    f = M.Frame((0, -2.52, 6.42), 20, 1.10)
    M.SPOTS["Mouth"] = f.at((0, -1.95, -.22))
    b, c, j, cheeks = M.fox(m, f, 1.22, (150, 84, 255), M.SLY, .72, ("flame", 13, .60, .10, .33), stripe=None, at=(.56, -.62, .12), look=(.62, -1, .05), ear_at=((.54, .30, .48), (1.06, .50, 2.05)), ear_wide=.46, lid=None)
    e = m.h / f.k
    for s in (1, -1):                                       # two strokes of paint on the nose, two on each cheek and one of gold
        c.paint(sorted((.09 * s, .20 * s)), (-1.02, -.66), (.05, 9), "flame")
        for q, tone in ((0, "flame"), (1, "gold"), (2, "flame")):
            cheeks[(1 - s) // 2].paint((-9, 9), (.28 + .12 * q, .72 + .08 * q), (-.12 - 2 * e * q, -.12 + 1.05 * e - 2 * e * q), tone)
    # the diadem: a band over the brow, a plate with a stone
    m.boxes("Head", f, [(.84, (-.16, .02), (-.04, .66)), (.70, (-.16, .02), (0, .78))], "gold*.92")
    m.boxes("Head", f, [(.17, (-.72, -.40), (.36, .84)), (.10, (-.72, -.40), (.24, 1.0))], "gold")
    m.light("HeadGlow", (132, 72, 255), f.o, f.R, k=f.k).box((-.085, .085), (-.78, -.60), (.44, .74))
    root = A(0, 1.95, 3.62)
    for i in range(9):                                      # nine tails in one even fan, all in one bow: a slim foot, a full plume, a violet end with a light in it
        q = i - 4
        name = "Tail" if q == 0 else "Tail%d%s" % (abs(q), "L" if q > 0 else "R")
        a = np.radians(q * 21.5)
        d = A(np.sin(a), 0, np.cos(a))
        long = (7.2, 7.0, 6.65, 6.2, 5.7)[abs(q)]
        o = root + (.13 * q, 0, -.10 * abs(q))
        line = [o + d * long * t + (0, y, 0) for t, y in ((0, 0), (.14, .55), (.34, 1.02), (.56, 1.20), (.78, 1.02), (1.0, .50))]
        w = 1.66 * (1 - .05 * abs(q))
        b = m.leaf("plume", name, line, (0, -1, 0), w, ("lilac", "coat"), thick=(1.5, 3), h=.115)
        L = np.linalg.norm(np.diff(V.curve(A(line), 41), axis=0), axis=1).sum()
        for a0, tone in ((.68, "flame"), (.88, "dark_")):   # both begin in a point
            b.stripe((-9, 9), [(a0 * L, 0), ((a0 + .09) * L, w * .55), (9, w * .55), (9, -w * .55), ((a0 + .09) * L, -w * .55)], tone)
        ln = V.curve(A(line), 41)
        M.SPOTS["Tip%d" % (i + 1)] = ln[-1]
        c_, d_ = ln[33], unit(ln[35] - ln[31])
        n = unit(A(0, -1, 0) - d_ * -d_[1])
        m.light(name + "Glow", (132, 72, 255), c_, np.stack([np.cross(d_, n), d_, n], 1), .115).box((-w * .055, w * .055), (-.42, .52), (-.40, .40))
    return M.own(got, m)


HAIR["VoidKitsune"] = void_kitsune


def fire(u, step=.46, heights=(.95, .50, .74, .40), phase=0.0):
    """tongues that lean over to one side"""
    return jag(u, step, heights, .74, 1.25, phase)


def void_coat(s):
    h, sp = head(), spine("VoidKitsune")
    s.ground("Body|Neck|Leg..|Shin..", lambda q, d: run(q[:, 2], (1.2, 2.6, 3.6), (LILAC, A(232, 224, 255), PORCELAIN)))


    def mantle(w):
        def f(q):
            u, up = sp(q)
            return up - np.interp(u, (0, 1.4, 2.6, 3.6, 5.0, 6.6), (.10, .30, .46, .62, .66, .66)) + fire(u, .84, (.72, .40)) * np.interp(u, (0, 4.2, 6.2), (1, .9, .6)) + w
        return f
    s.mark("Body|Neck", mantle(.09), A(190, 130, 255))
    s.mark("Body|Neck", mantle(0), lambda q: run(sp(q)[0], (0, 2.4, 6), (DARK, FLAME, DARK)))
    socks(s, dict(FL=1.05, FR=.95, HL=.95, HR=.95), full((38, 24, 80)), lambda u: jag(u, .50, (.66, .34, .52), .70, 1.15), FLAME, .11)
    import _mold
    _mold.worn_off(s)


PAINT["VoidKitsune"] = painted(void_coat)


# ------------------------------------------------------------------------------------------------ PrismFox: a fox whose tail breaks the light

ORANGE, RUST, WHITE, PLUM = A(255, 112, 22), A(206, 56, 18), A(255, 250, 246), A(58, 10, 66)


@things("PrismFox")
def _(a):
    C.PrismFox(a)
    C.NOW["own"].update(size=.80, nose=.54, long=1.30, wide=1.04)
    a.move("Body", (-1.2, .1, 1.4), (1.2, .8, 3.4), (0, 0, .10))                        # the older repair had let the bag down
    a.out("Body", [j for q in a.pieces("Body") if q[3][0] - q[2][0] > 1.0 for j in q[0]])                      # its girth goes all round this trunk now, see below
    a.lift("Prism", (0, .30, 1.34), size=.92, motion="reign")


def prism_fox(done):
    import _mold as M
    old = shorn("PrismFox")
    got = {n: old[n] for n in old if n.startswith(("Leg", "Shin")) and n not in ("LegHL", "LegHR")}
    girth, _ = C.cuff("Body", (0, .43, 2.58), (0, 1, 0), .26, (A(150, 160, 200), A(204, 214, 240), A(250, 252, 255)), A(112, 60, 40), (), .035, 18, (0, 0, 1), .20, .012, 1.3)
    got["Body"] = done["Body"] + girth
    got["ManeGlow"], got["BodyGlow"] = crumb((0, -1.6, 3.2)), crumb((0, 0, 2.6))
    m = M.Mold(.085, coat=ORANGE, white=WHITE, nose=PLUM * .8, brow=PLUM, heart=PLUM * 1.5, tip=PLUM, lip=PLUM * .7, ice=(236, 254, 255))
    f = M.Frame((0, -2.62, 4.02), 14, 1.04)
    M.fox(m, f, 1.0, (47, 224, 239), M.CAT, .56, None, glow=(120, 244, 255), at=(.50, -.60, .16), look=(.50, -1, .04))
    m.speck("JawGlow") if "JawGlow" in done else None
    line = [(0, 1.60, 2.52), (0, 2.20, 2.40), (0, 2.95, 2.40), (0, 3.65, 2.72), (0, 4.10, 3.36), (0, 4.24, 4.06), (0, 4.16, 4.76), (0, 3.98, 5.42)]
    m.plume("Tail", line, (.24, .44, .70, .86, .88, .74, .48, .14), ["206,56,18"] + ["coat"] * 4 + ["255,52,116", "150,60,244", "28,112,250", "50,214,252", "ice"], (0, .10, .22, .35, .48, .60, .69, .78, .86, .93, 1), rc=.45)
    got["TailGlow"] = crumb((0, 3.6, 2.8))
    return M.own(got, m)


HAIR["PrismFox"] = prism_fox


def prism_coat(s):
    h, sp = head(), spine("PrismFox")
    fur = lambda q, d: run(q[:, 2], (1.2, 2.5, 3.3), (ORANGE, ORANGE, RUST))                                      # noqa: E731
    s.ground("Body|Leg..|Shin..", fur)
    s.ground("Mane", lambda q, d: run(sp(q)[1], (-.2, .5), (ORANGE, RUST)))

    def bib(q):                                             # throat, breast and belly are white, the border runs back in long points
        u, up = sp(q)
        return np.interp(u, (0, .8, 1.8, 2.8, 4.2, 5.6), (.10, -.02, -.16, -.40, -.30, -.26)) - up + jag(u, .52, (.34, .16, .24), .78)
    s.mark("Mane|Body", bib, lambda q: run(q[:, 2], (1.8, 2.8), (A(238, 228, 240), WHITE)))

    socks(s, dict(FL=1.42, FR=1.42, HL=.96, HR=.96), full((66, 24, 62)), lambda u: jag(u, .40, (.52, .26, .40), .5))
    import _mold
    _mold.worn_off(s)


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
    widened(got["HeadGlow"])
    for n in ("LegFL", "LegFR", "LegHL", "LegHR"):          # the cracks, and their burnt edges
        raised(got["Fire" + n[-2:]], n)
        raised(got[n][len(done[n]):], n, .054)
    for n in ("ManeFace", "ManeGlow", "TailFace"):          # its fires and horns are laid on the finished blocks: magma_crest()
        got[n] = crumb((0, 0, 3))
    got["TailGlow"] = old["TailGlow"]
    body = list(done["Body"])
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


def magma_crest(s):
    """one row of fire from the horns over the shoulders in a crack of lava, then plate horns down to the hips; a torch at the tail's end"""
    c = _crest.Crest(s.parts, s.o.PID, fresh="ManeFace ManeGlow TailFace", edge=(176, 26, 14), fire=(255, 104, 14), root=(255, 184, 40), armour=COAL * 1.5, foot=COAL * 1.25, mid=ASH, tip=(255, 150, 60))
    skull = lambda x, y, z: head().at((x, y, z))                                                                # noqa: E731
    row = [skull(0, 1.70, .20), *[c.top(0, y) for y in (-1.90, -1.25, -.62, -.05)]]
    c.fires("ManeFace", "ManeGlow", row, (1.00, 1.50, 1.62, 1.40, 1.05), .62, .62)
    for x in (1, -1):                                       # lower ones on both sides lean out
        c.fires("ManeFace", "ManeGlow", [(.64 * x, -1.55), (.74 * x, -.72)], (1.20, 1.10), .66, .60, 38, lick=0)
    c.seam("Body", "BodyGlow", [c.top(0, y) for y in (-1.95, -1.30, -.65, 0, .42)], .44, high=1.5)
    c.horns("Body", [(0, y) for y in (.58, 1.24, 1.82)], (1.30, 1.08, .82), .50, 40, lean=14)
    c.torch("TailFace", ("TailGlow", (255, 206, 80)), (0, 3.20, 4.08), (0, .06, 1), 1.90, 1.30)
    c.lay()


def magma_paint(s):
    magma_coat(s)
    magma_crest(s)


PAINT["MagmaHound"] = painted(magma_paint)


# ------------------------------------------------------------------------------------------------ CloudPuppy: a few clean clouds, rain on its flanks

SKYB, STORMB, LIGHTB, CLOUD = A(26, 124, 250), A(14, 62, 196), A(206, 230, 255), A(255, 255, 255)


@things("CloudPuppy")
def _(a):
    C.CloudPuppy(a)
    C.NOW["own"].update(tusk=(.85, .80), wide=1.04)        # "bottom teeth too sharp"


def cloud_puppy(done):
    import _mold as M
    old = shorn("CloudPuppy")
    got = {n: old[n] for n in old if n.startswith(("Shin", "LegF", "Bell"))}
    m = M.Mold(.097, coat=SKYB, white=(226, 240, 255), nose=(40, 26, 58), dark_=STORMB, brow=STORMB, ear=STORMB, heart=(240, 120, 168), cloud=CLOUD, mist=(168, 190, 246), lip=(40, 26, 58))
    f = M.Frame((0, -2.86, 4.20), 12, 1.193)
    M.dog(m, f, (47, 201, 239))
    m.cloud("Mane", [((0, -1.36, 4.72), (1.0, .82, .78)), ((0, -.20, 4.08), (.92, .80, .66)), *[((x * s, y, z), r) for s in (1, -1) for x, y, z, r in ((1.06, -1.62, 3.92, (.66, .70, .80)), (1.10, -.42, 3.70, (.60, .72, .62)))], ((0, -2.20, 2.86), (.74, .50, .56))], .2)
    m.cloud("Tail", [((0, 2.34, 3.12), (.46, .50, .44)), ((0, 3.02, 3.62), (.66, .62, .56)), ((0, 3.36, 4.56), (.92, .84, .80)), ((0, 3.24, 5.50), (.60, .56, .54))], .2)
    for s in (1, -1):                                       # one flash of lightning under each side of the cloud and under the tail, in three thick steps
        zap(m, "ManeGlow", (1.24 * s, -.24, 2.96), (s, 0, 0), .42, (110, 226, 255))
    zap(m, "TailGlow", (0, 3.62, 3.76), (0, 1, 0), .55, (110, 226, 255))
    m.speck("HeadGlow", (0, -2.8, 4.2))
    return M.own(got, m)


def zap(m, part, o, look, k, colour):
    """a flash of lightning in steps, hanging down from o"""
    import _mold as M
    n = unit(A(look))
    x = np.cross((0, 0, 1.0), n)
    m.light(part, colour, o, np.stack([n, x, A(0, 0, 1)], 1), .10).outline((-.10, .10), A([(-.10, .3), (.75, .3), (.35, -.75), (.95, -.75), (-.25, -2.7), (.10, -1.35), (-.55, -1.35)]) * k)


HAIR["CloudPuppy"] = cloud_puppy


def cloud_coat(s):
    sp = spine("CloudPuppy")
    s.ground("Body|Leg..|Shin..", lambda q, d: run(q[:, 2], (.8, 2.2, 3.6), (SKYB, SKYB, STORMB)))
    belly = lambda q: np.interp(sp(q)[0], (0, 2, 4, 6), (-.50, -.62, -.42, -.30)) - sp(q)[1] + arcs(sp(q)[0], .62, .20)           # noqa: E731
    s.mark("Body", belly, LIGHTB)
    socks(s, .72, full((58, 42, 60)), lambda u: arcs(u, .46, .13))
    import _mold
    _mold.worn_off(s)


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
    got["Chain"] = crumb((0, 0, 3.2))                        # its torn end hung in the air beside its breast
    for i, m in enumerate(("", "L", "R")):
        h = head(i)
        got["Mane" + m] = got["Mane" + m + "Glow"] = crumb((0, 0, 3.2))                                         # the fires stand on the finished blocks: marble_fire()
        for e, s in (("L", 1), ("R", -1)):
            got["Ear" + m + e] = [C.ear(h.at((.42 * s, 1.52, .30)), h.at((.82 * s, 2.04, 1.12)), h.R @ A(.35 * s, -1, .2), .27 * h.k, MARBLE, ROYAL, deep=.55)]
    got["Fire"] = got["FireGlow"] = crumb((0, 0, 3.2))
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


def marble_fire(s):
    """blue-white fire: three tall tongues on each neck, and one row that comes out of a gilded crack along the whole back"""
    c = _crest.Crest(s.parts, s.o.PID, h=.108, fresh="Mane ManeL ManeR ManeGlow ManeLGlow ManeRGlow Fire FireGlow Chain", edge=(20, 70, 226), fire=(44, 148, 255), root=(140, 230, 255), armour=GILT)
    ice = 226, 250, 255
    for i, m in enumerate(("", "L", "R")):                  # a crumb that kept the place for hair inside of each head
        for q in s.parts["Head" + m]:
            q["F"] = [f for f in q["F"] if np.abs(A(q["V"])[list(f)] - head(i).at((0, 1.4, -.1))).max() > .08] or q["F"]
    for i, m in enumerate(("", "L", "R")):
        h, x = head(i), (0, 1, -1)[i]
        for (y, z, up, y2), high in zip(((1.66, .18, 0, 1), (2.10, .0, .25, 1), (2.66, -.38, .5, 1)), (.95, 1.35, 1.40)):
            u = h.R @ unit(A(0, up, 1))
            w = unit(h.R @ A(0, 1, 0) - u * (h.R @ A(0, 1, 0) @ u))
            c.tongue("Mane" + m, ("Mane%sGlow" % m, ice), h.at((0, y, z)), np.stack([np.cross(w, u), w, u], 1), high * (1 if i else .76), high * .70, .66)
    row = [(0, y) for y in (-.45, .38, 1.16, 1.90)]
    c.fires("Fire", ("FireGlow", ice), row, (1.25, 1.50, 1.30, 1.0), .62, .66)
    c.seam("Body", None, [c.top(*p) for p in [(0, -.95), *row, (0, 2.40)]], .52, high=1.1)
    c.crumb("Chain", c.top(*row[1]) + (0, 0, .10))          # inside of a tongue
    c.lay()


def marble_paint(s):
    marble_coat(s)
    marble_fire(s)


PAINT["MarbleCerberus"] = painted(marble_paint)
