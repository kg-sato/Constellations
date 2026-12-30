"""_fit: what a creature wears lies on its skin (the audit of all 141, 30 December: leg rings hung round the legs like hoops, plates stood off shoulders like boards).
_step.py calls auto(a) for every creature after _hover.py; a = the Air of _hover.py. The files _fix_*.py use the same tools for single creatures.
    snug(a, part)                   every ring round a limb is drawn tight over the hull of the limb, with its rims, buckles and stones
    wrap(a, part, lo, hi, out=)     a plate (all hard pieces whose middle lies in the box, with their lights) is bent over the skin under it and lies on it
    ground(a, part, lo, hi)         what is worn sinks along `out` until it touches
    report(a)                       prints what still stands off:   python tools/art/turn.py tools/art/beasts_voxel/_step.py <Id> loose"""
import re

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

A = np.array
LIMB = re.compile(r"(Leg|Shin|Arm|Fore|Thigh|Foot|Paw|Hand|Talon|Ankle)")
GAP = .018


def verts(a, part, ids):
    p = a.parts[part]
    return A([tuple(p.verts[i]) for j in ids for i in p.faces[j]], float).reshape(-1, 3)


def skin_faces(a, part):
    """the faces of the animal itself, without what it wears"""
    if part not in a.parts:
        return []
    hard = {j for q in a.pieces(part) for j in q[0]}
    p = a.parts[part]
    return [A([tuple(p.verts[i]) for i in f], float) for j, f in enumerate(p.faces) if j not in hard]


def dense(faces, step=.10):
    """points all over the faces"""
    out = []
    for q in faces:
        for i in range(1, len(q) - 1):
            o, u, v = q[0], q[i] - q[0], q[i + 1] - q[0]
            n = int(np.clip(np.ceil(max(np.linalg.norm(u), np.linalg.norm(v), np.linalg.norm(u - v)) / step), 1, 12))
            for x in range(n + 1):
                for y in range(n + 1 - x):
                    out.append(o + u * x / n + v * y / n)
    return A(out).reshape(-1, 3)


def hull2(P):
    P = sorted(set(map(tuple, np.round(P, 4))))
    if len(P) < 3:
        return A(P)

    def half(P):
        h = []
        for p in P:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(p)
        return h[:-1]
    return A(half(P) + half(P[::-1]))


def reach(H, ang):
    """how far the hull H (round 0, 0) reaches in the directions ang"""
    d = np.stack([np.cos(ang), np.sin(ang)], -1)
    P, E = H, np.roll(H, -1, 0) - H
    n = np.stack([E[:, 1], -E[:, 0]], -1)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    off = (n * P).sum(1)
    den = d @ n.T
    return np.where(den > 1e-6, off / np.maximum(den, 1e-6), np.inf).min(1)


def wanted(H, ang):
    """radii at the corners ang of a ring so that its straight sides leave no corner of the hull outside"""
    order = np.argsort(ang)
    th = ang[order]
    r = reach(H, th).astype(float)
    ha = np.arctan2(H[:, 1], H[:, 0])
    hr = np.linalg.norm(H, axis=1)
    for _ in range(12):
        worst = 1.0
        for x, R in zip(ha, hr):
            j = np.searchsorted(th, x) % len(th)
            i = j - 1
            p, q = r[i] * A([np.cos(th[i]), np.sin(th[i])]), r[j] * A([np.cos(th[j]), np.sin(th[j])])
            e = q - p
            n = A([e[1], -e[0]])
            L = np.linalg.norm(n)
            if L < 1e-6:
                continue
            n /= L
            have, need = n @ p, R * (n @ A([np.cos(x), np.sin(x)]))
            if have > 1e-6 and need > have * 1.002:
                k = min(need / have, 1.25)
                r[i] *= k
                r[j] *= k
                worst = max(worst, k)
        if worst < 1.004:
            break
    out = np.empty_like(r)
    out[order] = r
    return out


def ring_like(V):
    """-> (middle, axis, across, across, height) of a closed ring, or None"""
    c = (V.min(0) + V.max(0)) / 2
    U = np.unique(V.round(3), axis=0)
    if len(U) < 10:
        return None
    s, vt = np.linalg.svd(U - U.mean(0), full_matrices=False)[1:]
    n, u, v = vt[2], vt[0], vt[1]
    q = U - U.mean(0)
    x, y, h = q @ u, q @ v, q @ n
    r = np.hypot(x, y)
    if r.min() < .34 * r.max() or np.ptp(h) > 1.1 * np.ptp(x):
        return None
    t = np.sort(np.arctan2(y, x))
    if np.diff(np.r_[t, t[0] + 2 * np.pi]).max() > np.radians(100):
        return None
    return U.mean(0), n, u, v, np.ptp(h)


DEBUG = False


def why(V):
    U = np.unique(V.round(3), axis=0)
    q = U - U.mean(0)
    s, vt = np.linalg.svd(q, full_matrices=False)[1:]
    x, y, h = q @ vt[0], q @ vt[1], q @ vt[2]
    r, t = np.hypot(x, y), np.sort(np.arctan2(y, x))
    return "n %s r %.2f..%.2f x %.2f y %.2f h %.2f hole %.0f" % (vt[2].round(2), r.min(), r.max(), np.ptp(x), np.ptp(y), np.ptp(h), np.degrees(np.diff(np.r_[t, t[0] + 2 * np.pi]).max()))


def neighbours(a, part):
    """the skin of a limb goes on in the limb before it and after it"""
    p = a.parts[part]
    near = [part] + [n for n, q in a.parts.items() if q.parent == part and LIMB.match(n)]
    if p.parent and LIMB.match(p.parent):
        near.append(p.parent)
    return near


def through(P, c, n, high, r):
    """does the limb go through the ring? A plate lies on it: there is skin on one side only"""
    q = P - c
    h = q @ n
    near = np.linalg.norm(q - h[:, None] * n, axis=1) < r
    return (near & (h > high * .5) & (h < high * .5 + r)).sum() > 3 and (near & (h < -high * .5) & (h > -high * .5 - r)).sum() > 3


ROUNDS = np.linspace(-np.pi, np.pi, 48, endpoint=False)


def skin_hull(P, c, n, u, v, high, size):
    """the outline of the limb where the ring lies: in every direction the middle one of five thin slices, so that one step or a heel at the edge does not widen it -> (middle, radii along ROUNDS)"""
    q = P - c
    h, x = q @ n, np.stack([q @ u, q @ v], -1)
    near = np.linalg.norm(x, axis=1) < size * 1.5           # the other leg, the trunk beside it
    got = []
    for e in np.linspace(-.4, .4, 5) * high:
        k = near & (np.abs(h - e) < max(high * .12, .05))
        if k.sum() > 7:
            H = hull2(x[k])
            if len(H) > 2:
                got.append(H)
    if not got:
        return None
    mid = np.median([(H.min(0) + H.max(0)) / 2 for H in got], 0)
    r = np.median([np.maximum(reach(H - mid, ROUNDS), .01) for H in got], 0)
    return None if (r <= .03).any() else (mid, r)


def snug(a, part, gap=GAP, most=.55, slide=True, say=True):
    """most: a ring is never drawn in further than to this part of its size"""
    pcs = a.pieces(part)
    rings = [(q, ring_like(verts(a, part, q[0]))) for q in pcs]
    if DEBUG:
        for q, r in rings:
            V = verts(a, part, q[0])
            if np.ptp(V, 0).max() > .7:
                print("DBG", part, len(q[0]), np.ptp(V, 0).round(2), "ring" if r else "no ring", flush=True)
    rings = [(q, r) for q, r in rings if r]
    if not rings:
        return []
    all_ = {n: dense(skin_faces(a, n)) for n in neighbours(a, part)}
    done, out = set(), []
    rings.sort(key=lambda t: -np.ptp(verts(a, part, t[0][0]), 0).max())
    for q, (c, n, u, v, high) in rings:
        if q[0][0] in done:
            continue
        size = np.ptp((verts(a, part, q[0]) - c) @ u) / 2
        P = np.vstack([k for k in all_.values() if len(k)])
        if not through(P, c, n, high, size):
            continue
        n = n if n[2] >= 0 else -n                          # up the limb
        best = None
        for d in np.arange(-.10, .56, .05) * min(1.0, size) if slide else (0.0,):         # just over a hoof or a paw a cuff would have to be as wide as that: it moves up to where the limb is slim
            got = skin_hull(P, c + n * d, n, u, v, high, size)
            if got is None:
                continue
            wide = got[1].mean()
            if best is None or wide + .30 * abs(d) < best[0] - .01:
                best = wide + .30 * abs(d), d, got
        if best is None:
            continue
        slid, (mid, rr) = best[1:]
        H = hull2(np.stack([rr * np.cos(ROUNDS), rr * np.sin(ROUNDS)], -1))
        o = c + u * mid[0] + v * mid[1]
        w = verts(a, part, q[0]) - o
        ang, r = np.arctan2(w @ v, w @ u), np.hypot(w @ u, w @ v)
        # the inner side of the ring in each direction
        bins = np.round(ang, 2)
        at = np.unique(bins)
        inner = A([r[np.abs(np.angle(np.exp(1j * (bins - t)))) < .06].min() for t in at])
        need = np.minimum(wanted(H, at) + gap, inner + .12)          # it hardly ever grows
        loose = float(np.median(inner - need))
        shift = need - inner
        near = lambda t: np.interp(t, np.r_[at[-1] - 2 * np.pi, at, at[0] + 2 * np.pi], np.r_[shift[-1], shift, shift[0]])      # noqa: E731, B023
        inner_ = lambda t: np.interp(t, np.r_[at[-1] - 2 * np.pi, at, at[0] + 2 * np.pi], np.r_[inner[-1], inner, inner[0]])    # noqa: E731, B023
        # everything that sits on this ring goes with it: other rings each point by itself, buckles and stones as a whole
        moved = []
        for n2 in (part, part + "Glow", part + "Face"):
            if n2 not in a.parts:
                continue
            p2 = a.parts[n2]
            for g in a.pieces(n2):
                if n2 == part and g[0][0] in done:
                    continue
                V = verts(a, n2, g[0]) - o
                h = V @ n
                gx, gy = V @ u, V @ v
                gr = np.hypot(gx, gy)
                m = (h.min() + h.max()) / 2
                cx, cy = (gx.min() + gx.max()) / 2, (gy.min() + gy.max()) / 2
                ga = np.arctan2(cy, cx)
                isring = g is q or ring_like(verts(a, n2, g[0])) is not None and np.hypot(cx, cy) < .4 * size
                if abs(m) > high * .5 + .07 or np.ptp(h) > high + .30:
                    continue
                if not isring and not (inner_(ga) - .14 < np.hypot(cx, cy) < inner_(ga) + .32 and np.ptp(h) < high + .12):
                    continue
                ids = sorted({i for j in g[0] for i in p2.faces[j]})
                W = A([tuple(p2.verts[i]) for i in ids]) - o
                X, Y, Z = W @ u, W @ v, W @ n
                if isring:
                    R, T = np.hypot(X, Y), np.arctan2(Y, X)
                    S = near(T)
                    R2 = np.maximum(R + S, .03)
                    X, Y = R2 * np.cos(T), R2 * np.sin(T)
                else:
                    s = float(near(ga))
                    X, Y = X + s * np.cos(ga), Y + s * np.sin(ga)
                for i, k in zip(ids, o + X[:, None] * u + Y[:, None] * v + (Z + slid)[:, None] * n):
                    p2.verts[i] = Vector(k)
                if n2 == part:
                    moved += g[0]
        done.update(moved)
        out.append((part, round(loose, 3)))
        if say:
            print("SNUG", part, "stood off", round(loose, 3), "of", round(size, 2), "slid", round(slid, 2), flush=True)
    return out


def tree(a, names):
    F, V = [], []
    for n in names:
        for q in skin_faces(a, n):
            F.append(tuple(range(len(V), len(V) + len(q))))
            V += [tuple(k) for k in q]
    return BVHTree.FromPolygons(V, F) if F else None


def wrap(a, part, lo, hi, out=None, on=None, gap=.02, bend=1.0, down=(0, 0, -1), reach_=1.6, sink=0.0):
    """on = the parts whose skin it lies on (part, its parent and its children, if not told); bend = how much it follows the skin (0 = stays flat, only turned to it)"""
    p = a.parts[part]
    ids = {n: a.pick(n, lo, hi) for n in (part, part + "Glow", part + "Face") if n in a.parts}
    assert ids.get(part), "no plate in " + part
    V = verts(a, part, ids[part])
    c = (V.min(0) + V.max(0)) / 2
    if out is None:                                         # its flat side, away from the middle of the creature
        w = V - V.mean(0)
        out = np.linalg.svd(w, full_matrices=False)[2][2]
        if out @ (c - A([0, c[1], c[2]])) < 0 or abs(c[0]) < .2 and out[1] > 0:
            out = -out
    out = A(out, float) / np.linalg.norm(out)
    t = A(down, float) - out * (A(down, float) @ out)
    t /= np.linalg.norm(t)
    s = np.cross(t, out)
    if on is None:
        on = [part, p.parent] + [n for n, q in a.parts.items() if q.parent == part]
    T = tree(a, [n for n in on if n])
    assert T, "no skin under the plate of " + part
    q = V - c
    S, D, W = q @ s, q @ t, q @ out
    back, hits = np.quantile(W, .04), []
    for x in np.linspace(S.min(), S.max(), 9):
        for y in np.linspace(D.min(), D.max(), 9):
            e = c + s * x + t * y
            h = T.ray_cast(Vector(e + out * reach_), Vector(-out), reach_ * 2.2)[0]
            if h is not None:
                hits.append((x, y, (A(tuple(h)) - c) @ out))
    assert len(hits) > 8, "the plate of %s hangs beside its creature: %d" % (part, len(hits))
    hits = A(hits)
    top = np.quantile(hits[:, 2], .9)
    hits = hits[hits[:, 2] > top - .9 * max(np.ptp(S), np.ptp(D))]          # what it reaches past
    x, y, z = hits.T
    M = np.stack([np.ones_like(x), x, y, x * x, y * y], -1)
    k = np.linalg.lstsq(M, z, rcond=None)[0]
    k[3:] = np.minimum(k[3:], 0) * bend                     # a plate is never bent inwards
    left = z - M[:, :3] @ k[:3] - M[:, 3:] @ k[3:]
    k[0] += np.quantile(left, .88)                          # it lies on the highest steps
    f = lambda X, Y: k[0] + k[1] * X + k[2] * Y + k[3] * X * X + k[4] * Y * Y                                    # noqa: E731
    n_ = 0
    for n, g in ids.items():
        p2 = a.parts[n]
        for i in sorted({i for j in g for i in p2.faces[j]}):
            w = A(tuple(p2.verts[i])) - c
            X, Y, Z = w @ s, w @ t, w @ out
            p2.verts[i] = Vector(c + s * X + t * Y + out * (f(X, Y) + gap - sink + (Z - back)))
            n_ += 1
    print("WRAP", part, "moved by", round(float(f(0, 0) + gap - back), 3), "bend", k[3:].round(3), flush=True)


def ground(a, part, lo, hi, out, gap=.0, on=None):
    """a thing sinks along -out until it touches the skin"""
    wrap(a, part, lo, hi, out=out, on=on, gap=gap, bend=0)


def report(a):
    """what is worn and stands off the skin, what hangs in the air in a part that does not hover"""
    faces = {n: skin_faces(a, n) for n in a.parts}
    T = tree(a, [n for n in a.parts if not n.startswith("Eye")])
    everything = {}
    for n, p in a.parts.items():
        if p.kind == "lid" or not p.faces:
            continue
        everything[n] = a.pieces(n)
    for n, got in everything.items():
        if n in a.new or a.parts[n].parent in a.new:
            continue
        for ids, mid, lo, hi, _ in got:
            V = verts(a, n, ids)
            U = np.unique(V.round(3), axis=0)
            d = A([T.find_nearest(Vector(v))[3] for v in U])
            r = ring_like(V)
            if r is not None and LIMB.match(n):
                if np.median(d) > .16:
                    print("LOOSE ring  %-8s %.2f" % (n, np.median(d)), lo.round(2), hi.round(2))
            elif d.min() > .10:
                print("LOOSE piece %-8s %.2f" % (n, d.min()), len(ids), lo.round(2), hi.round(2))
            elif np.quantile(d, .5) > .26 and np.ptp(U, 0).max() > .5:
                print("LOOSE stands %-8s %.2f" % (n, np.quantile(d, .5)), len(ids), lo.round(2), hi.round(2))


KEEP = {}                       # {Id: the parts whose rings stay as they are}


def auto(a, pid):
    import sys
    global DEBUG
    DEBUG = "dbg" in sys.argv
    for n in [n for n, p in a.parts.items() if LIMB.match(n) and p.kind == "part" and p.faces]:
        if n not in KEEP.get(pid, ()):
            snug(a, n)
