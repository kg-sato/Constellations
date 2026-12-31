"""_cubes: the finished body of an animal as blocks (the owner, 30 December: "can we redo this with the blocky style more? i dont really like the brick version").
The clean cut form with everything his notes had repaired stays as it is; here each part of it is laid into the cells of a grid of its own (the trunk upright, a head and a limb turned along themselves),
calmed as the animals of his video are (long flat sides, steps where it rounds) and handed to the painter as squares (_pixel.py). Things it wears, eyes, lips, teeth, horns, feathers and tails stay smooth:
the outer cells give way where one of them lies. cubes() is called by finish() of _bare.py; BARE[Id]["cubes"] = settings of one animal:
    keep = parts that stay smooth, stay = {part: f(from, to) -> does the body in this box stay smooth}, step = size of its blocks (1 = the usual), fine = so many squares of paint on the side of a block, calm = how long the flat sides are, tilt = {part: degrees} of a grid,
    narrow = {part: share of its breadth}, where folded wings or plates on moving legs would meet its blocks"""
import math
import re
import sys

import numpy as np

import _pixel as PX

A, MAIN = PX.A, PX.MAIN
unit = lambda v: A(v) / max(np.linalg.norm(v), 1e-12)                                                           # noqa: E731
WHERE = r"(Body|Belly|Chest|Neck|Mane|Hump|Rump|Coil|Leg|Shin|Thigh|Arm|Fore|Low|Head|Jaw|Snout|Ear)[A-Z]*\d*"
LIMB = r"(Leg|Shin|Thigh|Arm|Fore|Low)"
FACE = r"(Head|Jaw|Snout|Ear)"
SIZE = (("Ear", .50), (FACE, .58), (LIMB, .80), ("Neck|Mane", .90), ("", 1.0))      # the blocks of a part against those of the trunk
THIN = 1.15                                                 # what is thinner than so many blocks of the trunk stays smooth: feathers, leaves, plates


def bodies(q):
    """the closed bodies that a piece is made of -> number of the body for each triangle, the corners, the ways they look, the colours"""
    T = np.array([(f[0], f[i], f[i + 1]) for f in q["F"] for i in range(1, len(f) - 1)])
    who = np.array([j for j, f in enumerate(q["F"]) for _ in range(1, len(f) - 1)])
    P, C = A(q["V"])[T], A(q["C"])[T]
    _, at = np.unique(P.reshape(-1, 3).round(3), axis=0, return_inverse=True)
    at = at.reshape(-1, 3)
    mark = np.arange(at.max() + 1)
    while True:                                             # what hangs together gets one number
        low = mark[at].min(1)
        new = mark.copy()
        np.minimum.at(new, at.ravel(), np.repeat(low, 3))
        if (new == mark).all():
            break
        mark = new
    N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    L = np.linalg.norm(N, axis=1)
    return mark[at[:, 0]], P, N / np.maximum(L, 1e-12)[:, None], C, L / 2, who


def fill(P, lo, h, dims):
    """the cells that lie inside of a body, asked along three ways, two of which have to agree: a face that is missing where another body covers it does no harm"""
    votes = np.zeros(dims, int)
    for ax in range(3):
        u, w = (ax + 1) % 3, (ax + 2) % 3
        D = np.zeros((dims[u], dims[w], dims[ax] + 1))
        for t in P:
            a, b, c = t[:, [u, w]]
            d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if abs(d) < 1e-9:
                continue
            i0, i1 = (int(np.ceil((f(t[:, u]) - lo[u]) / h - .5 - 1.3e-4 + e)) for f, e in ((min, 0), (max, 0)))
            j0, j1 = (int(np.ceil((f(t[:, w]) - lo[w]) / h - .5 - 1.7e-4 + e)) for f, e in ((min, 0), (max, 0)))
            i, j = np.arange(max(i0, 0), min(i1, dims[u])), np.arange(max(j0, 0), min(j1, dims[w]))
            if not len(i) or not len(j):
                continue
            x, y = (lo[u] + (i + .5 + 1.3e-4) * h)[:, None], (lo[w] + (j + .5 + 1.7e-4) * h)[None]
            s, r = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / d, ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / d
            on = (s >= 0) & (r >= 0) & (s + r < 1)
            z = t[0, ax] + s * (t[1, ax] - t[0, ax]) + r * (t[2, ax] - t[0, ax])
            k = np.clip(np.ceil((z - lo[ax]) / h - .5), 0, dims[ax]).astype(int)
            I, J = np.nonzero(on)
            np.add.at(D, (i[I], j[J], k[I, J]), -np.sign(d))
        left = np.cumsum(D, 2)
        votes += np.moveaxis(np.minimum(left, left - left[:, :, -1:])[:, :, :-1] > .5, (0, 1, 2), (u, w, ax))
    return votes >= 2


def flats(solid, ax, most):
    """long calm sides instead of an even staircase: the layers along one way go together in groups as long as their outline has changed by no more than `most` of a step all round, and each group gets the
    outline of its middle layer. So the edge jumps seldom, then by a step or two, and the body grows neither thicker nor thinner"""
    s = np.moveaxis(solid, ax, 0).copy()
    area = s.sum((1, 2))
    if not area.any():
        return solid
    top, new = int(np.argmax(area)), s.copy()
    for way in (1, -1):
        k = top
        while 0 <= k < len(s) and area[k]:
            pad = np.pad(s[k], 1)
            rim = sum((s[k] & ~np.roll(pad, d, a)[1:-1, 1:-1]).sum() for a in (0, 1) for d in (1, -1))
            e = k
            while 0 <= e + way < len(s) and area[e + way] and (s[k] ^ s[e + way]).sum() <= most * rim:
                e += way
            new[min(k, e):max(k, e) + 1] = s[k if k == top else k + (e - k) // 2 if way > 0 else k - (k - e) // 2]
            k = e + way
    return np.moveaxis(new, 0, ax)


def scatter(P, gap):
    """places all over these triangles, no farther than gap from each other"""
    out = []
    for t in P:
        n = int(np.ceil(max(np.linalg.norm(t[1] - t[0]), np.linalg.norm(t[2] - t[0]), np.linalg.norm(t[2] - t[1])) / gap)) or 1
        n = min(n, 120)
        i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1), indexing="ij")
        ok = i + j <= n
        i, j = i[ok] / n, j[ok] / n
        out.append(t[0] + (t[1] - t[0]) * i[:, None] + (t[2] - t[0]) * j[:, None])
    return np.concatenate(out) if out else np.zeros((0, 3))


def frame(n, P, N, S, o):
    """the grid of a part. x stays across the animal: a head is turned until most of its faces lie flat in it, a limb lies along itself"""
    tilt = (o.get("tilt") or {}).get(re.sub(r"[LR]$", "", n))
    if tilt is None and re.match(LIMB, n):
        c = np.average(P.mean(1), axis=0, weights=S)
        a = np.linalg.svd((P.reshape(-1, 3) - c) * np.repeat(S, 3)[:, None] ** .5, full_matrices=False)[2][0]
        a = a * (1 if a[np.abs(a).argmax()] > 0 else -1)
        if abs(a[2]) > .985:
            return np.eye(3)[:, [0, 2, 1]] * (1, 1, -1)
        x = A(1, 0, 0) if abs(a[0]) < .8 else A(0, -1, 0)
        x = unit(x - a * (a @ x))
        return np.stack([x, a, np.cross(x, a)], 1)
    if tilt is None:
        if not re.match(r"(Head|Jaw|Snout|Neck|Mane|Ear)", n):
            return np.eye(3)
        g = np.radians(np.arange(-45, 46, 1.5))
        n_ = np.stack([np.outer(N[:, 1], np.cos(g)) + np.outer(N[:, 2], np.sin(g)), np.outer(N[:, 2], np.cos(g)) - np.outer(N[:, 1], np.sin(g))])
        tilt = math.degrees(g[((np.abs(n_).max(0) ** 6) * S[:, None]).sum(0).argmax()])
        tilt = 0 if abs(tilt) < 5 else tilt
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    return A([(1, 0, 0), (0, c, -s), (0, s, c)])


def tones_of(P, N, C, S, near=30):
    """the colours of a body without their light, in a few kinds -> the kind of each triangle, and for each kind how its colour runs over the body"""
    from _bare import light_of
    c = C.mean(1) / light_of(N)
    mid, kind = [], np.zeros(len(c), int)
    for j in np.argsort(-S):
        d = [np.abs(c[j] - m).max() for m in mid]
        if d and (min(d) < near or len(mid) > 11):
            kind[j] = int(np.argmin(d))
        else:
            kind[j] = len(mid)
            mid.append(c[j])
    runs = []
    for k in range(len(mid)):
        m = kind == k
        p, w = P[m].mean(1), S[m] / S[m].sum()
        p0, c0 = w @ p, w @ c[m]
        X = np.sqrt(w)[:, None] * (p - p0)
        B = np.linalg.solve(X.T @ X + .02 * np.eye(3), X.T @ (np.sqrt(w)[:, None] * (c[m] - c0)))
        runs.append((p0, c0, B, c[m].min(0), c[m].max(0)))
    return kind, runs


def cubes(parts, o):
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    from _bare import light_of
    B = MAIN.BM
    step = MAIN.STEP[0] * o.get("step", 1.0)
    keep = o.get("keep") or "-"
    eyes = [q for n, ps in parts.items() if re.match(r"Eye", n) for q in ps]
    look = []
    for q in eyes:                                          # nothing stands before an eye
        P, N = bodies(q)[1:3]
        S = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)
        for s in (1, -1):
            m = P[:, :, 0].mean(1) * s > 0
            if m.any() and S[m].sum() > 1e-6:
                look.append((P[m], unit((N[m] * S[m][:, None]).sum(0))))
    worn = []                                               # every single thing that an animal wears: its faces, the ways they look, its box and the part it hangs on
    for n, ps in parts.items():
        if n.endswith("Face") or re.match(r"(Eye|Lid|Wing|Tail|Horn|Ear|Crest)", n):
            continue
        for q in ps:
            if q.get("skin"):
                continue
            mark, P, N, *_ = bodies(q)
            for k in np.unique(mark):
                p = P[mark == k]
                worn.append((p, N[mark == k], p.min((0, 1)), np.array([*p.max((0, 1)), re.sub(r"Glow\d*$", "", n)], object)))
    count, middles, smooth, blocks, layers = 0, [], [], [], []
    for n in sorted(parts):
        if n.endswith(("Glow", "Face")) or not re.fullmatch(WHERE, n) or re.match(keep, n):
            continue
        h = step * next(k for w, k in SIZE if re.match(w, n))
        got, rest, narrow = [], [], (o.get("narrow") or {}).get(n, 1)
        skull = 0, 0                                        # the largest body in the middle of a head: how long it is, where it begins
        for q in parts[n] if n.startswith("Head") else ():
            if q.get("skin") and not (q.get("soft") or q.get("smooth")):
                mark, P, *_ = bodies(q)
                for p in (P[mark == k] for k in np.unique(mark)):
                    lo, hi = p.min((0, 1)), p.max((0, 1))
                    if abs(lo[0] + hi[0]) < .1:
                        skull = max(skull, ((hi - lo).max(), lo[1]))
        for q in parts[n]:
            if not q.get("skin") or q.get("soft") or q.get("smooth") or "steps" in q:
                rest.append(q)
                continue
            mark, P, N, C, S, who = bodies(q)
            P = P * (narrow, 1, 1)
            stay = np.zeros(len(P), bool)
            for k in np.unique(mark):
                m = mark == k
                if m.sum() < 3 and S[m].sum() < .02:        # a splinter that lay in the skin
                    who[m] = -1
                    continue
                e = P[m].round(3)
                ends = {}
                for t in e:
                    for a, b in ((0, 1), (1, 2), (2, 0)):
                        a, b = tuple(t[a]), tuple(t[b])
                        ends[a, b] = ends.get((a, b), 0) + 1
                open_ = sum(c for (a, b), c in ends.items() if (b, a) not in ends) / (3 * m.sum())
                vol = abs(np.einsum("ij,ij->i", P[m][:, 0] - P[m].mean((0, 1)), np.cross(P[m][:, 1] - P[m].mean((0, 1)), P[m][:, 2] - P[m].mean((0, 1)))).sum() / 6)
                mine = (o.get("stay") or {}).get(n)
                if "list" in sys.argv:
                    print("BODY %s: %s to %s, %d faces" % (n, P[m].min((0, 1)).round(2), P[m].max((0, 1)).round(2), m.sum()), flush=True)
                a, z = P[m].min((0, 1)), P[m].max((0, 1))
                nose = n.startswith("Head") and abs(a[0] + z[0]) < .1 and (z - a).max() < .45 * skull[0] and a[1] < skull[1] + .14 * skull[0]
                if nose or mine and mine(a, z) or open_ > .30 or 2 * vol / S[m].sum() < THIN * MAIN.STEP[0]:
                    stay |= m
                else:
                    got.append((P[m], N[m], C[m], S[m]))
            smooth.append(P[~stay])
            if stay.any():
                f = stay
                rest.append({**q, "V": P[f].reshape(-1, 3), "C": C[f].reshape(-1, 3), "F": [tuple(t) for t in np.arange(3 * f.sum()).reshape(-1, 3).tolist()], "U": np.zeros((3 * f.sum(), 2)), "smooth": False})
        if not got:
            continue
        P, N, C, S = (np.concatenate(x) for x in zip(*got))
        R = frame(n, P, N, S, o)
        g = MAIN.Grid.__new__(MAIN.Grid)
        middle = not re.search(r"[LR]\d*$", n) and abs(P[:, :, 0].min() + P[:, :, 0].max()) < .25 * np.ptp(P[:, :, 0]) and abs(R[0, 0]) > .999
        at = A(0 if middle else P[:, :, 0].mean(), P[:, :, 1].mean(), P[:, :, 2].mean()) + R @ (A(0 if middle else .17, .21, .23) * ((len(blocks) * .618) % 1 - .5) * 2 * h)       # no layer of one part lies in a layer of another
        g.R, g.o, g.h, g.runs = R, at, h, []
        V = (P - at) @ R
        i0, i1 = np.floor(V.min((0, 1)) / h).astype(int) - 2, np.ceil(V.max((0, 1)) / h).astype(int) + 2
        g.lo, dims = i0 * h, tuple(i1 - i0)
        g.solid = np.zeros(dims, bool)
        for p, *_ in got:
            g.solid |= fill((p - at) @ R, g.lo, h, dims)
        c = -i0[0]
        w = min(c, dims[0] - c)
        a = g.solid[max(0, c - w):c + w]
        g.even = bool(middle and w > 1 and (a ^ a[::-1]).sum() < .08 * max(1, a.sum()))
        g.mid, g.half = c, w
        g.same()
        k = o.get("calm", 1.0) * (.55 if re.match(FACE, n) else 1.0)
        for ax, much in ((0, 1.0), (2, .9), (1, .6)):       # from the thickest place outwards a layer keeps the outline of the one before until it has changed enough: then the edge jumps by a whole step or two
            g.solid = flats(g.solid, ax, much * k)
            g.same()
        if not re.match(FACE, n):
            g.solid = MAIN.tidy(g.solid, 1)
        g.solid = B.calm(g.solid, 3 if re.match(FACE, n) else 4, 3, True)
        g.same()

        def cells(p):
            i = np.floor(((p - at) @ R - g.lo) / h).astype(int)
            i = i[((i >= 0) & (i < g.solid.shape)).all(1)]
            m = np.zeros(g.solid.shape, bool)
            m[tuple(i.T)] = True
            return m
        skin = BVHTree.FromPolygons([tuple(v) for v in P.reshape(-1, 3)], [tuple(t) for t in np.arange(3 * len(P)).reshape(-1, 3).tolist()])
        whole, V_ = g.solid.copy(), (P.min((0, 1)) - h, P.max((0, 1)) + h)
        out_ = []                                           # what lies on the skin is not swallowed: the outer side of each thing, and which way it looks
        for q in [*rest, *parts.get(n + "Glow", [])]:
            _, p, d, *_ = bodies(q)
            w = A([tuple(skin.find_nearest(Vector(v))[1]) for v in p.mean(1)])
            f = (d * w).sum(1) > .25
            out_ += [(p[f], w[f])] if f.any() else []
        for p, d, a, z in worn:                             # so are the things that a neighbour wears and that stand out here, a plate on the shoulder before the flank
            if z[3] == n or (a > V_[1]).any() or (z[:3].astype(float) < V_[0]).any():
                continue
            inside = g.full(scatter(p, h)).mean()
            if 0 < inside < .6:
                w = A([tuple(skin.find_nearest(Vector(v))[1]) for v in p.mean(1)])
                f = (d * w).sum(1) > .25
                out_ += [(p[f], w[f])] if f.any() else []
        for far, gap in ((1.6, .5), (1.0, .5), (.5, .5), (.12, .3), (.12, .3), (0, .2), (-.05, .2)) if out_ else ():     # where a block would hide it, that block gives way, from outside to inside
            m = cells(np.concatenate([scatter(p + w[:, None] * far * h, h * gap) for p, w in out_]))
            s = np.pad(g.solid, 1)
            deep = np.all([np.roll(s, d, a)[1:-1, 1:-1, 1:-1] for a in range(3) for d in (1, -1)], 0)
            m &= g.solid & ~deep
            if re.match(LIMB, n):                           # under a cuff the limb is one block thinner all round, a clean groove instead of a gnawed one
                s = np.pad(g.solid, 1)
                inner = np.all([np.roll(s, d, a)[1:-1, 1:-1, 1:-1] for a in (0, 2) for d in (1, -1)], 0)
                rim = (g.solid & ~inner).sum((0, 2))
                ring = m.sum((0, 2)) > .35 * np.maximum(rim, 1)
                g.solid[:, ring] &= inner[:, ring]
            g.solid &= ~m
        if re.match(LIMB, n) and out_:                      # but no leg gets more than two blocks thinner all round, and a third of it stays: a slender one keeps its size
            core = whole
            for _ in range(2):
                s = np.pad(core, 1)
                less = core & np.all([np.roll(s, d, a)[1:-1, 1:-1, 1:-1] for a in (0, 2) for d in (1, -1)], 0)
                core = np.where((less.sum((0, 2)) >= .33 * whole.sum((0, 2)))[None, :, None], less, core)
            g.solid |= core
        for p, d in look if re.match(r"(Head|Mask|Snout|Body)", n) else ():
            mid = p.mean((0, 1))
            q = scatter(mid + (p - mid) * 1.16, h * .5)
            g.solid &= ~np.any([cells(q + d * t * h) for t in (-.5, 0, .5, 1, 1.5, 2, 2.5, 3)], 0)
        if g.solid.sum() < 8:
            continue
        kind, runs = tones_of(P, N, C, S)
        tree = BVHTree.FromPolygons([tuple(v) for v in P.reshape(-1, 3)], [tuple(t) for t in np.arange(3 * len(P)).reshape(-1, 3).tolist()])

        def tone(q, d):
            out = np.ones(len(q), int)
            for j, v in enumerate(q - d * .3 * h):
                by = tree.find_nearest_range(Vector(v), h * 1.6)
                f = min(by, key=lambda f: f[3] - .8 * h * (f[1] @ Vector(d)) - .9 * ((f[0] - Vector(v)) @ Vector(d)))[2] if by else tree.find_nearest(Vector(v))[2]
                out[j] = kind[f] + 1
            return out
        MAIN.apart(g, n, layers, .10, .5, (1, 2) if middle else (0, 1, 2))
        F = g.faces(tone)
        if not F:
            continue
        Q, D, K, L = A([f[0] for f in F]), A([f[1] for f in F]), np.array([f[2] for f in F]) - 1, A([f[4] for f in F])
        if middle:                                          # nor do the sides of two parts that share the middle of the animal
            x, lo, hi = np.unique(np.abs(Q[np.abs(D[:, 0]) > .9, :, 0]).round(3)), Q.min((0, 1)) - .05, Q.max((0, 1)) + .05
            met = [q for q, a, z in middles if (a < hi).all() and (z > lo).all()]
            far = lambda e: np.abs((x + e)[:, None] - np.concatenate(met)[None]).min() if met and len(x) else 9       # noqa: E731, B023
            by = max(np.arange(0, .08, .004), key=lambda e: min(far(e), .014))
            Q[:, :, 0] += np.sign(Q[:, :, 0].round(4)) * by
            middles.append((x + by, lo, hi))
        col = np.zeros((len(F), 4, 3))
        for k, (p0, c0, slope, lo_, hi_) in enumerate(runs):
            m = K == k
            col[m] = np.clip(c0 + (Q[m] - p0) @ slope, lo_, hi_)
        col *= light_of(D)[:, None] * L[:, :, None]
        size = np.stack([np.linalg.norm(Q[:, 1] - Q[:, 0], axis=1), np.linalg.norm(Q[:, 2] - Q[:, 1], axis=1)], 1)
        num = np.repeat(PX.code(np.maximum(1, np.rint(size / h * o.get("fine", 1))).T), 2)
        T = np.array([0, 1, 2, 0, 2, 3])
        parts[n] = rest + [dict(V=Q[:, T].reshape(-1, 3), F=[tuple(t) for t in np.arange(6 * len(Q)).reshape(-1, 3).tolist()], C=np.clip(col[:, T], 0, 255).reshape(-1, 3), U=np.zeros((6 * len(Q), 2)), smooth=False, skin=True,
                                steps=dict(n=num, amb=L[:, T].reshape(-1, 3)))]
        count += 2 * len(Q)
        blocks.append(Q[:, T].reshape(-1, 3, 3))
        print("CUBES %s: %d faces, blocks of %.3f, turned %.0f" % (n, len(Q), h, math.degrees(math.atan2(R[2, 1], R[1, 1]))), flush=True)
    if blocks:                                              # what had touched the smooth skin with one side touches the blocks too
        tree = lambda P: BVHTree.FromPolygons([tuple(v) for v in P.reshape(-1, 3)], [tuple(t) for t in np.arange(3 * len(P)).reshape(-1, 3).tolist()])      # noqa: E731
        was, now = tree(np.concatenate(smooth)), tree(np.concatenate(blocks))
        for n, ps in parts.items():
            if re.match(r"(Eye|Lid|Wing|Tail|Horn)", n) or re.fullmatch(WHERE, re.sub(r"(Glow|Face)\d*$", "", n)):
                continue
            for q in ps:
                mark, P, *_, who = bodies(q)
                for k in np.unique(mark):
                    v = P[mark == k].reshape(-1, 3)
                    if len(v) > 3000 or min(was.find_nearest(Vector(p))[3] for p in v) > .16:
                        continue
                    hit = min((now.find_nearest(Vector(p)) + (p,) for p in v), key=lambda f: f[3])
                    if hit[3] > .07:
                        at = sorted({i for j in np.unique(who[mark == k]) for i in q["F"][j]})
                        q["V"] = A(q["V"])
                        q["V"][at] += (A(tuple(hit[0])) - hit[4]) * (1 - .01 / hit[3])
    return parts
