"""The MIX look (owner, 27 December: "I like the structural look of B better but some of A's accessories / fine details just dont look the best. is there a way to
basically merge the fine details with Bs cube design?"): the finished builders of tools/art/beasts with a body of clean cubes, and everything small in a finer cut
than before, seated in the cubes, with real eyes that can look, blink and shine.
    python tools/art/turn.py tools/art/beast_mix.py <Id> [count=32] [hair=tuft|lock] [noviews]     -> assets/models/BeastsMix/<Id>.glb, .json, qa/beasts/mix/<Id>.jpg
count = cubes along the longer side of the creature; head, jaw and paws get cubes of half that size.
tools/art/beasts_mix/_fine.py has the pieces, tools/art/beasts_mix/<Id>.py (if there is one) what this creature needs besides: TILT, PUPIL, FIERCE, dress(b, M).
All parts, hinges, effect places and the box of the carved twin stay; new are only Eye<L|R> and Eye<L|R>Glow."""
import importlib.util
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "beasts"), os.path.join(HERE, "beasts_mix")]
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import beast_facets as F  # noqa: E402
import beast_hybrid as Y  # noqa: E402
import studlib as S  # noqa: E402
import _fine as X  # noqa: E402

CARVED = F.OUT
A = np.array
MOST, GROW = 15950, 1.03      # triangles of a creature; how many more the light may make of them
UNIT = [1.0]            # the size of the creature against 7 studs of its file, set when it is born


# ------------------------------------------------------------------------------------------------ the builders get finer tools

def solid(self, name, shapes, colour):
    fn = colour if callable(colour) else lambda c, n: np.tile(A(colour, float), (len(c), 1))
    glow = self.pet.parts[name].kind == "glow"
    for s in shapes:
        k = F.bare([s]).paint(fn)
        if glow:
            Y.put(self, name, k, studs=False)
        elif id(s[1]) in X.TINT:
            Y.put(self, name, F.Skin([np.asarray(q).view(X.Kept) for q in k.q], [np.clip(X.lighter(c, t), 0, 255) for c, t in zip(k.c, X.TINT[id(s[1])][1])]), studs=False)
        else:
            Y.put(self, name, X.refine(k, UNIT[0]), studs=False)
    return self.pet.parts[name]


def put(self, name, *skins, studs=True):
    if not studs and self.pet.parts[name].kind != "glow":
        skins = [X.refine(s, UNIT[0]) for s in skins]
    return Y.put(self, name, *skins, studs=studs)


_inlay, _lid = F.Skin.inlay, F.Beast.lid


def inlay(self, windows, colour, *a, **k):
    """remembers how one looks at a patch: the eyes need it"""
    windows = list(windows)
    out = _inlay(self, windows, colour, *a, **k)
    look = [n for _, n in windows[0]][:2]                   # window() begins with the two planes across the look
    ends = [A(p, float) for p, _ in windows[0]][:2]
    out.way = -A(look[0], float), (ends[0] + ends[1]) / 2
    return out


def lid(self, side, eye, colour):
    _lid(self, side, eye, colour)
    if hasattr(eye, "way"):
        m = 1 if (side == "L") == (eye.way[1][0] > 0) else A((-1, 1, 1))
        self.pet.parts["Lid" + side].way = X.unit(eye.way[0] * m), eye.way[1] * m


HINGES = {}             # part -> the middle of the carved one, for the parts whose builder gives no hinge
LOOKS = []              # (place, look) of every patch that the builder has marked: a lid that was made from a closed plate does not say where its eye looks
_window = F.window


def window(at, look, *a, **k):
    LOOKS.append((A(at, float), X.unit(look)))
    return _window(at, look, *a, **k)


def looks(b):
    """gives such lids the look of the patch that lies nearest to them; a .way that is there stays"""
    for n, p in b.pet.parts.items():
        if p.kind != "lid" or n[:4] not in ("LidL", "LidR") or not p.faces or getattr(p, "way", None) is not None:
            continue
        v = A([tuple(q) for q in p.verts])
        m = A([np.cross(v[f[1]] - v[f[0]], v[f[2]] - v[f[0]]) for f in p.faces])
        if np.linalg.norm(m.sum(0)) > .3 * np.linalg.norm(m, axis=1).sum():
            continue
        mid = (v.min(0) + v.max(0)) / 2
        near = [(np.linalg.norm(at * s - mid), i, k) for i, (at, _) in enumerate(LOOKS) for k, s in enumerate((A((1, 1, 1)), A((-1, 1, 1))))]
        far, i, k = min(near, default=(9e9, 0, 0))
        if far < np.ptp(v, 0).max():
            p.way = -LOOKS[i][1] * ((-1, 1, 1) if k else (1, 1, 1)), mid


_born = F.Beast.__init__


def born(self, pid, rarity, size, game):
    _born(self, pid, rarity, size, game)
    UNIT[0] = size / 7
    LOOKS.clear()


def patch(hair):
    F.horn, F.flip, F.Beast.solid, F.Beast.put, F.Beast.__init__ = X.horn, X.flip, solid, put, born
    F.Skin.inlay, F.Beast.lid, F.window = inlay, lid, window
    sys.modules["beast_facets"] = F
    if hair == "tuft":
        import _hair
        from beasts import _hair as twin
        for m in (_hair, twin):
            m.sweep, m.np, m.SIZES = X.tuft, Steady(np), (1.0, .90, .96, .86, 1.0, .92, .88)


class Steady:
    """numpy for the hair file, with a dice that hardly rolls: rows of blocks want to lie in order"""
    def __init__(self, real):
        self.real = real
        self.random = self

    def __getattr__(self, k):
        return getattr(self.real, k)

    def default_rng(self, seed=0):
        dice = self.real.random.default_rng(seed)

        class Dice:
            def uniform(self, a=0, b=1, size=None):
                m = (np.asarray(a) + np.asarray(b)) / 2
                return m + (dice.uniform(a, b, size) - m) * .25

            def __getattr__(self, k):
                return getattr(dice, k)
        return Dice()


# ------------------------------------------------------------------------------------------------ the cubes

def around(a):
    """how many of the 27 cells round each one are full"""
    p = np.pad(a.astype(int), 1)
    for ax in range(3):
        p = p + np.roll(p, 1, ax) + np.roll(p, -1, ax)
    return p[1:-1, 1:-1, 1:-1]


def patches(m):
    """the cells of a flat mask that hang together"""
    left, out = {tuple(c) for c in np.argwhere(m)}, []
    while left:
        run, got = [left.pop()], []
        while run:
            i, j = run.pop()
            got.append((i, j))
            for c in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if c in left:
                    left.discard(c)
                    run.append(c)
        out.append(got)
    return out


def calm(solid, least, rounds=3, pits=True, keep=None):
    """no loose steps: single cubes and tiny terraces go, tiny pits are filled"""
    solid = solid.copy()
    for _ in range(rounds):
        n = 0
        for ax in range(3):
            for way in (1, -1):
                for full in (True, False) if pits else (True,):
                    here = np.pad(solid if full else ~solid, 1, constant_values=not full)
                    core = here[1:-1, 1:-1, 1:-1]
                    open_ = core & ~np.roll(here, -way, ax)[1:-1, 1:-1, 1:-1]
                    if not full:                            # a pit: an empty cell with a full one before it in this direction
                        open_ = core & ~np.roll(here, way, ax)[1:-1, 1:-1, 1:-1]
                    for k in range(solid.shape[ax]):
                        m = np.take(open_, k, ax)
                        if not m.any():
                            continue
                        for g in patches(m):
                            if len(g) >= least:
                                continue
                            for i, j in g:
                                c = [i, j]
                                c.insert(ax, k)
                                if full and keep is not None and keep[tuple(c)]:
                                    continue
                                near = 0
                                for q in range(3):
                                    for s in (1, -1):
                                        d = list(c)
                                        d[q] += s
                                        near += 0 <= d[q] < solid.shape[q] and solid[tuple(d)]
                                if full and near <= 3 or not full and near >= 3:
                                    solid[tuple(c)] = not full
                                    n += 1
        if not n:
            break
    return solid


def whole(solid):
    """only what hangs together by its faces: loose cubes go"""
    left, best = solid.copy(), None
    while left.any():
        run = np.zeros_like(left)
        run[tuple(np.argwhere(left)[0])] = True
        while True:
            more = run.copy()
            for ax in range(3):
                more[tuple(slice(1, None) if a == ax else slice(None) for a in range(3))] |= run[tuple(slice(None, -1) if a == ax else slice(None) for a in range(3))]
                more[tuple(slice(None, -1) if a == ax else slice(None) for a in range(3))] |= run[tuple(slice(1, None) if a == ax else slice(None) for a in range(3))]
            more &= left
            if (more == run).all():
                break
            run = more
        left &= ~run
        if best is None or run.sum() > best.sum():
            best = run
    return best if best is not None else solid


class Block:
    """the cubes of one part: its grid (turned by R round c) and what is full"""
    def __init__(self, R, c, lo, h, solid):
        self.R, self.c, self.lo, self.h, self.solid = R, c, lo, h, solid

    def into(self, v):
        return (A(v, float) - self.c) @ self.R

    def back(self, v):
        return A(v, float) @ self.R.T + self.c

    def cells(self, v):
        return np.floor((self.into(v) - self.lo) / self.h).astype(int)

    def box(self, z0, z1, where=None):
        """-> the corners (in the grid's own space, for an unturned grid the world) of the full cubes between two heights"""
        i = np.argwhere(self.solid)
        p = self.lo + (i + .5) * self.h
        on = (p[:, 2] > z0) & (p[:, 2] < z1)
        if where is not None:
            on &= where(p)
        i = i[on]
        return self.lo + i.min(0) * self.h, self.lo + (i.max(0) + 1) * self.h

    def face(self, at, way):
        """the outermost cube face that a ray from outside against `way` meets: way = out of the creature -> place"""
        w = self.R.T @ X.unit(way)
        p = self.into(at) + w * 40 * self.h
        for _ in range(1600):
            p = p - w * self.h * .1
            c = np.floor((p - self.lo) / self.h).astype(int)
            if (c >= 0).all() and (c < self.solid.shape).all() and self.solid[tuple(c)]:
                return self.back(p + w * self.h * .1)
        q = self.lo + (np.argwhere(self.solid) + .5) * self.h  # it goes past: the cube that lies nearest to the ray, or the piece would hang in the air
        o = q - self.into(at)
        i = int(np.argmin(np.linalg.norm(o - (o @ w)[:, None] * w, axis=1)))
        print("MISS: no cube at", np.round(A(at, float), 2).tolist(), "in the direction", np.round(A(way, float), 2).tolist(), "-> the nearest one is taken")
        return self.back(q[i] + w * self.h * .5)


def muzzle(B, eyes, nosed, bed, tint):
    """builds the snout anew in clean steps, as wide, high and long as the carved one, and gives it what makes a snout out of a box: broken edges, a bridge, a lip that
    grows thicker towards the cheek, nostrils; and a brow that follows each upper lid. No plane of a head may be larger than about three body cubes without such a feature.
    eyes = [(corners of the socket, its middle, its direction), ...] in the grid's space; nosed = it has a nose of its own; bed = cells that calm() leaves;
    tint: 1 = lip, 2 = bridge, 3 = brow"""
    S, h, lo, dims = B.solid, B.h, B.lo, B.solid.shape
    cell = lambda x, a: int(np.floor((x - lo[a]) / h))                                                             # noqa: E731

    def put_(i, j, k, t=0):
        if 0 <= i < dims[0] and 0 <= j < dims[1] and 0 <= k < dims[2]:
            S[i, j, k] = bed[i, j, k] = True
            tint[i, j, k] = t
    je = cell(min(r[:, 1].min() for r, _, _ in eyes), 1)
    back = cell(max(r[:, 1].max() for r, _, _ in eyes), 1)
    rows = B.raw.sum(0)                                     # how wide it is: [along, up]
    wide = rows.max(1)
    on = np.nonzero(wide)[0]
    got = None
    if len(on) and je - on[0] >= 4:
        jf = on[0]
        W = np.array([wide[j] for j in range(jf, je)])
        T = np.array([np.nonzero(rows[j] >= .5 * wide[j])[0][-1] for j in range(jf, je)])
        K = int(np.median([np.nonzero(rows[j] >= .5 * wide[j])[0][0] for j in range(jf, je)]))
        W, T = np.minimum.accumulate(W[::-1])[::-1], np.minimum.accumulate(T[::-1])[::-1]          # it only grows towards the face
        W = np.maximum(2 * np.round(W / 2).astype(int), 4)
        T = np.maximum(T, K + 2)
        inner = min(np.abs(r[:, 0]).min() for r, _, _ in eyes) / h                      # it ends before the eyes: no wider than the gap between them, no higher than their middle
        n_ = len(W) // 2
        W[n_:] = np.minimum(W[n_:], max(4, 2 * int(inner) + 2))
        T = np.minimum(T, max(K + 2, cell(np.mean([m[2] for _, m, _ in eyes]), 2)))
        for m in (W, T):                                    # steps of at least two cubes
            for j in range(0, len(m) - 1, 2):
                m[j + 1] = m[j]
        c = int(round(-lo[0] / h)) if abs(-lo[0] / h - round(-lo[0] / h)) < 1e-6 else dims[0] // 2
        S[:, :back, :K] = False                             # nothing hangs below the lip
        S[:, :je] = False
        half = max(1, int(round(W.min() * .17)))
        small = W[0] < 6
        for n, j in enumerate(range(jf, je)):
            w, t = W[n] // 2, T[n]
            S[c - w:c + w, j, K:t + 1] = bed[c - w:c + w, j, K:t + 1] = True
            if W[n] > 4 and t - K > 1:
                S[c - w, j, t] = S[c + w - 1, j, t] = bed[c - w, j, t] = bed[c + w - 1, j, t] = False
            for i in range(c - half, c + half):             # the bridge
                if n > 1:
                    put_(i, j, t + 1, 2)
            for s in (-1, 1):                               # the lip
                i = c - w - 1 if s < 0 else c + w
                if n and not small:
                    put_(i, j, K, 1)
                tint[i - s, j, K] = 1
                if n > .5 * len(W) and t - K > 2:
                    put_(i, j, K + 1)
        w = W[0] // 2
        if W[0] > 4 and T[0] - K > 2:                       # the front: broken corners
            for m in (S, bed):
                m[c - w, jf], m[c + w - 1, jf] = False, False
                m[c - w:c + w, jf, T[0]] = False
        for i in range(c - w + 1, c + w - 1) if not small else ():
            put_(i, jf - 1, K, 1)
        for i in range(c - half, c + half):
            put_(i, je, T[-1] + 1, 2)
        got = dict(x0=lo[0] + (c - w) * h, x1=lo[0] + (c + w) * h, y0=lo[1] + jf * h, y1=lo[1] + je * h, z0=lo[2] + K * h, z1=lo[2] + (T[0] + 1) * h, top=lo[2] + (T[-1] + 1) * h, wide=W[-1] * h, small=small, nosed=nosed)
    for ring, mid, way in eyes:                             # the brow lies on the upper lid: one step from the nose to the middle of the eye, a thicker one to the temple
        o = np.argsort(ring[:, 0])
        up_ = [i for i in o if ring[i, 2] >= mid[2]]
        out = np.sign(mid[0]) or 1
        cols = np.arange(cell(ring[:, 0].min(), 0), cell(ring[:, 0].max(), 0) + 1)
        x = lo[0] + (cols + .5) * h
        z = (np.interp(x, ring[up_, 0], ring[up_, 2]) - lo[2]) / h
        outer = (x - mid[0]) * out > 0
        for side in (False, True):
            if (outer == side).any():
                k = int(round(np.median(z[outer == side])))
                y = mid[1] - (x[outer == side] - mid[0]) * way[0] / min(way[1], -.25)
                j = cell(np.median(y), 1)
                for i in cols[outer == side]:
                    for d in range(-1, 4):
                        for e in range(2 if side else 1):
                            put_(i, j + d, k + e, 3)
    return got


def chin(B, bed):
    """the lower jaw in clean steps: it only grows wider and deeper towards the hinge, in steps of at least two cubes, with broken corners in front"""
    S, dims = B.solid, B.solid.shape
    rows = B.raw.sum(0)
    wide = rows.max(1)
    on = np.nonzero(wide)[0]
    if len(on) < 5:
        return
    on = np.arange(on[0], on[-1] + 1)
    c = int(round(-B.lo[0] / B.h)) if abs(-B.lo[0] / B.h - round(-B.lo[0] / B.h)) < 1e-6 else dims[0] // 2
    full = [np.nonzero(rows[j] >= .5 * max(1, wide[j]))[0] for j in on]
    top = int(np.median([q[-1] for q in full]))
    W = np.maximum.accumulate(np.maximum(2 * np.round(wide[on] / 2).astype(int), 4))
    K = np.minimum(np.minimum.accumulate([q[0] for q in full]), top - 1)
    for j in range(0, len(on) - 1, 2):
        W[j + 1], K[j + 1] = W[j], K[j]
    W = np.minimum(W, 2 * min(c, dims[0] - c))
    S[:, on[0]:on[-1] + 1] = False
    for n, j in enumerate(on):
        w = W[n] // 2
        S[c - w:c + w, j, K[n]:top + 1] = True
        if W[n] > 5 and top - K[n] > 1:                     # the lower edge is broken all along
            S[c - w, j, K[n]] = S[c + w - 1, j, K[n]] = False
    w = W[0] // 2
    if W[0] > 5:
        S[c - w, on[0]] = S[c + w - 1, on[0]] = False
        if top - K[0] > 1:
            S[c - w:c + w, on[0], K[0]] = False
    bed |= S


def frame(name, parts, tilt):
    """a head's cubes lie as the head does: its cross line comes from its eyes, its nod from TILT"""
    p = parts[name]
    if name in tilt:
        nod = tilt[name]
    elif p.parent in tilt and name.startswith("Jaw"):
        nod = tilt[p.parent]
    else:
        nod = 0
    head = name if name.startswith("Head") else p.parent if (p.parent or "").startswith("Head") else None
    a = A((1.0, 0, 0))
    if head:
        mid = {}
        for n, q in parts.items():
            if q.kind == "lid" and n[:4] in ("LidL", "LidR") and q.parent == head and q.verts:
                mid[n[3]] = np.mean([tuple(v) for v in q.verts], 0)
        if len(mid) == 2:
            a = X.unit(mid["L"] - mid["R"])
    z = X.unit(A((0, 0, 1.0)) - a * a[2])
    y = np.cross(z, a)
    t = math.radians(nod)
    y, z = y * math.cos(t) + z * math.sin(t), z * math.cos(t) - y * math.sin(t)
    return np.stack([a, y, z], 1)


def apart(cubes, low, h):
    """Limbs that overlap (leg and shin, neck and body, two pieces of a tail) lie on lattices with common planes, and there their faces flicker in the game: each part is
    moved by so little that none of its planes comes near one of a part that it meets. cubes = {part: corners of its cubes} -> {part: how far}. What stands on the
    ground stays there"""
    box = {n: (v.min(0), v.max(0)) for n, v in cubes.items()}
    planes = {n: [np.unique(np.round(v[:, a], 4)) for a in range(3)] for n, v in cubes.items()}
    ground = [n for n in cubes if box[n][0][2] < low + h]
    out = {}
    for n in ground + [n for n in cubes if n not in ground]:
        lo, hi = box[n]
        met = [m for m in out if (box[m][0] < hi + h).all() and (box[m][1] > lo - h).all()]
        side = -1 if lo[0] + hi[0] < -h else 1
        out[n] = np.zeros(3)
        for a in range(2 if n in ground else 3):
            near = np.concatenate([planes[m][a] + out[m][a] for m in met]) if met else np.zeros(0)
            free = lambda d: np.abs((planes[n][a] + d)[:, None] - near[None]).min() if len(near) else 9e9     # noqa: E731, B023
            tries = [(side if a == 0 else 1) * s * k * .015 * h for k in range(17) for s in (1, -1)]
            out[n][a] = next((d for d in tries if free(d) > .04 * h), max(tries, key=free))
    return out


def blocks(b, count, tilt, sockets, size={}, bare=(), fine_parts=("Shin", "Fore", "Hand", "Fist", "Paw"), paint=None):
    """size = {part: its cubes against those of the body}, bare = heads that get no muzzle(), paint(part, place, where its square looks, colour) -> colour of one square"""
    parts, M = b.pet.parts, {}
    arr = {n: A([tuple(q) for q in p.verts]).reshape(-1, 3) for n, p in parts.items()}
    v = np.vstack([arr[n] for n in b.pet.order if parts[n].kind != "lid" and len(arr[n])])
    h0 = max(np.ptp(v[:, 1]), np.ptp(v[:, 2])) / count
    low = v.min(0)
    cubes = {}                                              # part -> where its cubes begin among its corners
    for n, p in parts.items():
        own = [i for i, u in enumerate(p.uvs) if u]
        if p.kind != "part" or len(own) < 12:
            continue
        head = n.startswith(("Head", "Jaw"))
        paw = n.startswith(fine_parts) or n.startswith("Leg") and "Shin" + n[3:] not in parts
        V0, faces = arr[n], p.faces
        T = A([faces[i] for i in own])
        area = Y.size(V0, T)
        R = frame(n, parts, tilt) if head else np.eye(3)
        used0 = V0[np.unique(T)]
        c = A((0, 0, low[2]))
        if head:                                            # the front and the underside of the head lie on a border of its grid
            q = used0 @ R
            pair = [np.mean([tuple(x) for x in l.verts], 0) for k, l in parts.items() if l.kind == "lid" and k[:4] in ("LidL", "LidR") and l.verts and l.parent == (n if n.startswith("Head") else p.parent)]
            mid = np.mean(pair, 0) @ R if pair else q.mean(0)
            c = R @ A((mid[0], q[:, 1].min(), q[:, 2].max()))
        V = (V0 - c) @ R
        used = V[np.unique(T)]
        over = BVHTree.FromPolygons([tuple(q) for q in V], [tuple(t) for t in T])
        h = h0 * size.get(n, .5 if head or paw else 1)
        if head and n not in size:                          # a small head gets still smaller cubes: about twenty along the head
            q = used0 @ R
            long = np.ptp(q[:, 1]) if n.startswith("Head") else np.ptp(q[:, 1]) * 1.25
            h = max(h0 * .28, min(h, long / (20 if X.LEAN[0] < 3 else 17)))
        # what lies on this part: painted signs, lights, plates, bands, hair, the sockets of the eyes
        tag, sign = getattr(p, "sign", [False] * len(faces)), []
        for col in {tuple(p.cols[i]) for i in own if tag[i]}:
            for ids in Y.groups(faces, [i for i in own if tag[i] and tuple(p.cols[i]) == col]):
                t = A([faces[i] for i in ids])
                m = V0[np.unique(t)]
                eye = any(np.linalg.norm(m.mean(0) - s[2]) < np.ptp(s[1], 0).max() * .62 for s in sockets if s[0] == n)
                if not head and Y.size(V, t) < 40 * h0 * h0:      # on a head every marking is painted on the cubes: its carved planes would cut through them
                    sign.append((t, col, ids, eye))
        for again in range(6):                              # a thin part gets finer cubes
            lo = np.floor(used.min(0) / h - 2) * h
            dims = tuple(np.ceil((used.max(0) - lo) / h + 2).astype(int))
            votes = Y.winding(V, T, lo, h, dims)
            solid = votes >= 2
            thick = 4 * solid.sum() * h ** 3 / area
            if thick > h * 2.6 or h < h0 * .4:
                break
            h *= .75
        for cell in np.argwhere(votes == 2):
            q = Vector(lo + (cell + .5) * h)
            g = over.find_nearest(q)
            if g[3] > h * .5 and (q - g[0]).dot(g[1]) > 0:
                solid[tuple(cell)] = False
        q = Y.points(V, T, h * .4)
        cell = np.floor((q - lo) / h).astype(int)
        if thick > h * 4:                                   # clean planes
            if abs(used[:, 0].max() + used[:, 0].min()) < .25 * h0 and abs(-lo[0] / h - round(-lo[0] / h)) < 1e-6:      # both sides alike
                e = int(round(-lo[0] / h))
                w = min(e, dims[0] - e)
                half = solid[e - w:e + w]
                half |= half[::-1]
            raw, bed = solid.copy(), np.zeros(dims, bool)
            for _ in range(2 if thick > h * 6 and not head else 1):
                solid = around(solid) >= 14
            solid = calm(solid, 7 if head else 5 if paw else 4, 5 if head else 3)
            # what is rooted in this part (teeth, claws, horns) keeps its bed
            hard = sorted({j for i, f in enumerate(faces) if not p.uvs[i] for j in f})
            roots = [V[hard]] if hard else []
            for m, g in parts.items():
                if g.kind == "face" and g.parent == n and g.verts:
                    roots.append((arr[m] - c) @ R)
            if roots:
                q_ = np.vstack(roots)
                got = [over.find_nearest(Vector(x)) for x in q_]
                q_ = q_[[(Vector(x) - g[0]).dot(g[1]) < 0 for x, g in zip(q_, got)]]
                i = np.floor((q_ - lo) / h).astype(int)[:, None] + Y.NEAR[None]
                i = np.unique(i.reshape(-1, 3), axis=0)
                i = i[(i >= 0).all(1) & (i < dims).all(1)]
                i = i[raw[tuple(i.T)]]
                solid[tuple(i.T)] = bed[tuple(i.T)] = True
                solid = whole(calm(solid, 4, 2, True, bed))
        else:
            near = np.linalg.norm(lo + (cell + .5) * h - q, axis=1) < h * .30
            solid[tuple(cell[near].T)] = True
            for k in range(0, len(q), 20000):
                i, x = cell[k:k + 20000], q[k:k + 20000]
                by = np.clip(i[:, None] + Y.NEAR[None], 0, A(dims) - 1)
                held = (solid[tuple(np.moveaxis(by, 2, 0))] & (np.linalg.norm(lo + (by + .5) * h - x[:, None], axis=2) < h * .9)).any(1)
                solid[tuple(i[~held].T)] = True
            solid = calm(solid, 2, 1) if thick > h * 3 else solid
        if paw and not head and thick > h * 3:              # small cubes only at the paw, larger ones above it
            e = int(round((low[2] + .125 * np.ptp(v[:, 2]) - c[2] - lo[2]) / h))
            o = [int(round(-lo[a] / h)) % 2 for a in range(3)]
            e += (e - o[2]) % 2
            big = solid.copy()
            pad = [(o[a], (dims[a] + o[a]) % 2) for a in range(3)]
            m = np.pad(solid, pad)
            s = m.reshape(m.shape[0] // 2, 2, m.shape[1] // 2, 2, m.shape[2] // 2, 2).sum((1, 3, 5)) >= 4
            m = s.repeat(2, 0).repeat(2, 1).repeat(2, 2)
            big = m[pad[0][0]:pad[0][0] + dims[0], pad[1][0]:pad[1][0] + dims[1], pad[2][0]:pad[2][0] + dims[2]]
            solid[:, :, e:] = big[:, :, e:]
        B = Block(R, c, lo, h, solid)
        tint, B.raw = np.zeros(dims, int), raw if thick > h * 4 else solid.copy()
        if thick <= h * 4:
            bed = np.zeros(dims, bool)
        if n.startswith("Head") and n not in bare:
            eyes = [((r_ - c) @ R, (m - c) @ R, R.T @ w) for q_, r_, m, w in sockets if q_ == n]
            front = used[:, 1].min()
            hard = sorted({j for i, f in enumerate(faces) if not p.uvs[i] for j in f})
            nosed = any(abs(V[j][0]) < .12 * np.ptp(used[:, 0]) and V[j][1] < front + h for j in hard)
            B.snout = muzzle(B, eyes, nosed, bed, tint) if eyes else None
            B.eyes = eyes
            if B.snout:                                     # its colour: the commonest one above the lip
                g = B.snout
                m = [i for i in own if g["y0"] <= V[list(faces[i])].mean(0)[1] < g["y1"] and V[list(faces[i])].mean(0)[2] > g["z0"] + h]
                tons = [tuple(p.cols[i]) for i in m or own]
                g["base"] = max(set(tons), key=tons.count)
        if n.startswith("Jaw") and n not in bare and thick > h * 3:
            chin(B, bed)
        kept = bed.copy() if n.startswith(("Head", "Jaw")) else None
        # the seats: free before a piece, full behind it
        lie, mine = [], set(own)
        for i, f in enumerate(faces):
            if i not in mine:
                a, k, e = V[list(f)]
                m = np.cross(k - a, e - a)
                g = over.find_nearest(Vector((a + k + e) / 3), h * 1.6)
                if g[0] is not None and np.linalg.norm(m) > 1e-12 and A(g[1]) @ m > .55 * np.linalg.norm(m):
                    lie.append(f)
        seats = [(V, t, .55, .48) for t, _, _, eye in sign if not eye]
        for m, g in parts.items():
            if g.kind == "glow" and g.parent == n and g.faces:
                W = (arr[m] - c) @ R
                seats += [(W, A([g.faces[i] for i in ids]), .5, .48) for ids in Y.groups(g.faces, range(len(g.faces)))]
        if lie:
            for ids in Y.groups(lie, range(len(lie))):
                t = A([lie[i] for i in ids])
                seats.append((V, t, .5 if Y.size(V, t) < 40 * h0 * h0 else .45, .40))
        for W, t, side, deep in seats:
            Y.cover(solid, lo, h, W, t, side, over if W is not V else None, deep)
            for a, k, e in W[t][:: max(1, len(t) // 60)]:   # the cube behind it
                m = np.cross(k - a, e - a)
                q_ = (a + k + e) / 3 - m / max(np.linalg.norm(m), 1e-12) * h * 1.05
                g = over.find_nearest(Vector(q_))
                i = np.floor((q_ - lo) / h).astype(int)
                if g[0] is not None and (Vector(q_) - g[0]).dot(g[1]) < h * .1 and (i >= 0).all() and (i < dims).all():
                    solid[tuple(i)] = True
        if kept is not None:                                # no piece may tear a hole into a snout
            solid |= kept
        for hname, ring, mid, way in sockets:               # the eye sits in a flat pit
            if hname == n:
                r_ = ((ring - c) @ R)
                m, w = (mid - c) @ R, R.T @ way
                p_ = lo + (np.argwhere(np.ones(dims, bool)) + .5) * h
                d = p_ - m
                high = d @ w
                flat = d - high[:, None] * w
                far = np.linalg.norm(flat, axis=1)
                e1 = X.unit(np.cross(w, (0, 0, 1.0)))
                e2 = np.cross(e1, w)
                a1, a2 = (r_ - m) @ e1, (r_ - m) @ e2
                o1, o2 = flat @ e1, flat @ e2
                th = np.arctan2(o2, o1)
                ta = np.arctan2(a2, a1)
                o = np.argsort(ta)
                edge = np.interp(th, ta[o], np.hypot(a1, a2)[o], period=2 * math.pi)
                on = far < edge + h * .25
                idx = np.argwhere(np.ones(dims, bool))
                solid[tuple(idx[on & (high > -h * .4) & (high < h * 2.6)].T)] = False
                solid[tuple(idx[(far < edge) & (high <= -h * .4) & (high > -h * 2.4)].T)] = True
        if thick > h * 4:
            solid = calm(solid, 5 if head else 3, 2, False, bed)
        # hollows that nobody can look into are filled
        out = np.ones(tuple(d + 2 for d in dims), bool)
        out[1:-1, 1:-1, 1:-1] = False
        free = ~np.pad(solid, 1)
        while True:
            more = out.copy()
            for ax in range(3):
                for s in (1, -1):
                    more |= np.roll(out, s, ax)
            more &= free
            if (more == out).all():
                break
            out = more
        solid = B.solid = whole(~out[1:-1, 1:-1, 1:-1]) if thick > h * 2 else ~out[1:-1, 1:-1, 1:-1]
        M[n] = B
        # their colours: the nearest facet, in steps, without speckles
        drop = {i for _, _, ids, _ in sign for i in ids}
        plain = [i for i in own if i not in drop] or own
        tree = BVHTree.FromPolygons([tuple(q) for q in V], [faces[i] for i in plain])
        shade = [tuple(Y.tone(p.cols[i])) for i in plain]
        quads = [(q, col) for t, col, _, eye in sign if not eye for q in Y.plate(V, t, h0 * .10, h0 * 1.3)]
        pad = np.pad(solid, 1)
        for ax in range(3):
            u, w = [a for a in range(3) if a != ax]
            for way in (1, -1):
                open_ = solid & ~np.roll(pad, -way, ax)[1:-1, 1:-1, 1:-1]
                for k in range(dims[ax]):
                    col = {}
                    for i, j in np.argwhere(np.take(open_, k, ax)):
                        q = np.zeros(3)
                        q[u], q[w], q[ax] = lo[u] + (i + .5) * h, lo[w] + (j + .5) * h, lo[ax] + (k + .5 + .5 * way) * h
                        by = tree.find_nearest_range(Vector(q), h * 1.7)      # a facet that looks the same way before one that lies nearer
                        best = min(by, key=lambda g: g[3] - .9 * h * g[1][ax] * way)[2] if by else tree.find_nearest(Vector(q))[2]
                        col[int(i), int(j)] = shade[best]
                        at = [int(i), int(j)]
                        at.insert(ax, k)
                        if tint[tuple(at)]:                 # the lip is darker, bridge and brow a little lighter than what is round them
                            col[int(i), int(j)] = tuple(np.clip(X.lighter(shade[best], (-.38, .13, .10)[tint[tuple(at)] - 1]), 0, 255))
                    for _ in range(3):
                        new = {}
                        for (i, j), a in col.items():
                            by = [col[x] for x in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)) if x in col]
                            if by.count(a) <= 1 and len(by) > 1:
                                best = max(set(by), key=by.count)
                                if by.count(best) >= 2:
                                    new[i, j] = best
                        if not new:
                            break
                        col.update(new)
                    if len(col) > 6:                        # no crumbs of colour: a patch of one to three squares takes the colour round it
                        for a in set(col.values()):
                            m = np.zeros((dims[u], dims[w]), bool)
                            for x, q in col.items():
                                m[x] = q == a
                            for g in patches(m):
                                if len(g) < 4:
                                    by = [col[x] for i, j in g for x in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)) if x in col and col[x] != a]
                                    if by:
                                        for x in g:
                                            col[x] = max(set(by), key=by.count)
                    if paint:
                        paint.h = h                         # the size of a cube of this part
                    for i, j in col if paint else ():
                        q, m = np.zeros(3), np.zeros(3)
                        q[u], q[w], q[ax], m[ax] = lo[u] + (i + .5) * h, lo[w] + (j + .5) * h, lo[ax] + (k + .5 + .5 * way) * h, way
                        col[i, j] = tuple(float(x) for x in paint(n, B.back(q), R @ m, col[i, j]))
                    while col:
                        i, j = min(col)
                        a_, a, e = col[i, j], 1, 1
                        while col.get((i, j + e)) == a_:
                            e += 1
                        while all(col.get((i + a, j + x)) == a_ for x in range(e)):
                            a += 1
                        for x in range(a):
                            for y in range(e):
                                del col[i + x, j + y]
                        r = []
                        for x, y in ((i, j), (i + a, j), (i + a, j + e), (i, j + e)):
                            q = np.zeros(3)
                            q[u], q[w], q[ax] = lo[u] + x * h, lo[w] + y * h, lo[ax] + (k + (way > 0)) * h
                            r.append(q)
                        m = np.cross(r[1] - r[0], r[2] - r[0])[ax] * way
                        quads.append((r if m > 0 else r[::-1], a_))
        rest = [i for i in range(len(faces)) if i not in mine]
        cubes[n] = len(p.verts)
        p.faces, p.cols, p.uvs = [faces[i] for i in rest], [p.cols[i] for i in rest], [False] * len(rest)
        p.sign = [False] * len(rest)
        seen = {}
        for r, col in quads:
            ids = []
            for q in r:
                key = tuple(np.round(A(q) / 1e-4).astype(int))
                if key not in seen:
                    seen[key] = len(p.verts)
                    p.verts.append(Vector(B.back(q)))
                ids.append(seen[key])
            for i in range(1, len(ids) - 1):
                p.faces.append((ids[0], ids[i], ids[i + 1]))
                p.cols.append(col)
                p.uvs.append(False)
                p.sign.append(False)
        p.seen = {}
    limbs = {n: A([tuple(q) for q in parts[n].verts[k:]]) for n, k in cubes.items() if not n.startswith(("Head", "Jaw")) and len(parts[n].verts) > k}
    for n, d in apart(limbs, low[2], h0).items():
        M[n].c = M[n].c + d
        for q in parts[n].verts[cubes[n]:]:
            q += Vector(d)
    for p in parts.values():
        p.uvs = [False] * len(p.faces)
    return M


def boxed(b, low, top):
    """the box of the creature stays the box of its carved twin: scale, hinges and effect places are measured from it"""
    parts = b.pet.parts
    body = [p for p in parts.values() if p.kind != "lid"]
    for p in parts.values():
        used = sorted({i for f in p.faces for i in f})
        new = {i: k for k, i in enumerate(used)}
        if getattr(p, "offs", None) and len(p.offs) == len(p.verts):
            p.offs = [p.offs[i] for i in used]
        p.verts, p.faces = [p.verts[i].copy() for i in used], [tuple(new[i] for i in f) for f in p.faces]
    for ax in range(3):
        for e, sg in ((low[ax], -1), (top[ax], 1)):
            for p in body:
                for q in p.verts:
                    if (q[ax] - e) * sg > 0:
                        q[ax] = e
            now = max(q[ax] * sg for p in body for q in p.verts)
            if e * sg - now > 1e-7:
                for p in body:
                    for q in p.verts:
                        if q[ax] * sg > now - 1e-6:
                            q[ax] = e
    for p in parts.values():
        ok = [i for i, f in enumerate(p.faces) if (p.verts[f[1]] - p.verts[f[0]]).cross(p.verts[f[2]] - p.verts[f[0]]).length > 1e-9]
        p.faces, p.cols, p.uvs = ([x[i] for i in ok] for x in (p.faces, p.cols, p.uvs))


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    pid = args[0]
    how = dict(a.split("=") for a in args if "=" in a)
    own = os.path.join(HERE, "beasts_mix", pid + ".py")
    own = load(own, "mix_" + pid) if os.path.exists(own) else None
    get = lambda k, d: getattr(own, k, d)                                                                       # noqa: E731
    F.OUT = os.path.join(F.ROOT, "assets", "models", "BeastsMix")
    os.makedirs(F.OUT, exist_ok=True)
    S.new_scene()                                           # once with the old tools: this box stays, whatever the new pieces do
    was = load(os.path.join(HERE, "beasts", pid + ".py"), pid).build()
    v = np.vstack([A([tuple(q) for q in p.verts]) for p in was.pet.parts.values() if p.kind != "lid" and p.verts])
    box = v.min(0), v.max(0)
    for n, p in was.pet.parts.items():                      # a hinge that comes from the middle of a part stays where the carved twin has it
        if p.kind == "part" and p.pivot is None and p.verts:
            w = A([tuple(q) for q in p.verts])
            HINGES[n] = (w.min(0) + w.max(0)) / 2
    for n, m in list(sys.modules.items()):                  # the files beside the builders took the old tools by name
        if n.split(".")[0] == "beasts" or os.path.dirname(getattr(m, "__file__", None) or "") == os.path.join(HERE, "beasts"):
            del sys.modules[n]
    patch(how.get("hair", get("HAIR", "tuft")))
    X.SLIM.update(get("SLIM", {}))
    heads = []
    for name in ("_head", "beasts._head"):                  # how far a head nods, for the grid of its cubes
        H = importlib.import_module(name)
        was = H.Face.__init__

        def init(self, b, P, K, light, tilt=0, *a, was=was, **k):
            was(self, b, P, K, light, tilt, *a, **k)
            heads.append((tilt, self.gape))
            b.__dict__.setdefault("heads", []).append(self)
        H.Face.__init__ = init
    count = float(how.get("count", get("COUNT", 32)))
    for lean, less in ((0, 0), (1, 0), (1, 2), (2, 2), (2, 4), (3, 4)):      # first the smallest bevels go, then the cubes get a little larger
        if lean < int(how.get("lean", get("LEAN", 0))):
            continue
        X.LEAN[0], how["count"] = lean, max(28, count - less)
        heads.clear()
        b, n = make(pid, own, how, get, heads, box)
        if sum(n.values()) * GROW < MOST:
            break
    path, twin = os.path.join(F.OUT, pid + ".json"), json.load(open(os.path.join(CARVED, pid + ".json")))
    b.game = twin["game_height"]                            # some builders work it out from the corners, which are others here
    d = b.finish(grow=GROW)
    d.update({k: twin[k] for k in ("seat_y", "seat_ahead") if k in twin})
    json.dump(d, open(path, "w"), indent=1)
    if "noviews" not in args:
        F.views(pid, os.path.join(F.QA, "mix", pid + ".jpg"))


def make(pid, own, how, get, heads, box):
    S.new_scene()
    b = load(os.path.join(HERE, "beasts", pid + ".py"), pid).build()
    parts = b.pet.parts
    low, top = box
    v = A(box)
    for n, p in parts.items():
        if p.pivot is None and n in HINGES:
            p.pivot = Vector(HINGES[n])
    tilt = {"Head": heads[0][0], "Jaw": sum(heads[0])} if heads else {}
    tilt.update(get("TILT", {}))
    if hasattr(own, "before"):
        own.before(b)
    looks(b)
    sockets = X.eyes(b, get("EYE", 1.12), get("PUPIL", "slit"), get("FIERCE", 1.0))
    M = blocks(b, float(how.get("count", get("COUNT", 32))), tilt, sockets, get("SIZE", {}), get("BARE", ()), paint=get("PAINT", None))
    X.teeth(b, M, sockets)
    X.snouts(b, M)
    if hasattr(own, "dress"):
        own.dress(b, M)
    boxed(b, low, top)
    n = {k: sum(len(p.faces) for p in parts.values() if p.kind == k) for k in ("part", "face", "glow", "lid")}
    print("MIX", pid, "lean", X.LEAN[0], "cube %.3f" % (max(np.ptp(v[:, 1]), np.ptp(v[:, 2])) / float(how.get("count", get("COUNT", 32)))), n, "sum", sum(n.values()), "tilt", tilt)
    return b, n


if __name__ == "__main__":
    main()
