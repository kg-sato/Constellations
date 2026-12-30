"""_fix_furry: what the audit of all 141 (30 December) repaired on the furry ones: hares, hedgehog, hamster, otter, koala, sloth, monkey, kangaroo, capybaras, squirrel, beaver, platypus, yeti, seal.
_step.py loads it by itself: OWN = settings, ALL = one function for each creature (a = the Air of _hover.py; it runs after _hover.py and after the leg rings are drawn tight).
Their coats had been a few soft leaves in one tone. Here they are laid as the mane of the new LunarWolf: hard wedges in rounds, dark at the root and light at the tip, over a surface that is
measured on the finished body:
    Coat(a, parts, line)                    the smooth outside of these parts round a line through their middle (u = the way along it, 0 to 1; g = the way round it, 0 = back or top, + = its left)
    fur(a, part, coat, rounds, tones, flow) rounds = [(u, how many, degrees to each side or (from, to), length, half width, how far the points stand off), ...], flow = which way the hair falls
    tuft(a, part, roots, path, up, ...)     single wedges side by side"""
import sys

import numpy as np
from mathutils import Vector

import _fit as T
from _voxel import A, ball, blade, curve, drop, sheet, tube, turn, unit

ROUND = 64.0                                                # as in _step.py: faces that shall look round


def add(a, part, *pieces, glow=False):
    """pieces of _voxel.py go into a part of the creature"""
    out = []
    for q in pieces:
        V, C = np.asarray(q["V"], float), np.asarray(q["C"], float)
        for f in q["F"]:
            for i in range(1, len(f) - 1):
                t = [f[0], f[i], f[i + 1]]
                if np.linalg.norm(np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]])) > 1e-7:
                    out.append(([tuple(v) for v in V[t]], C[t], [(ROUND * bool(q["smooth"]), 0.0)] * 3))
    a.into(part, out)


class Coat:
    def __init__(self, a, parts, line, m=18, k=32, up=None, far=6.0, most=9.0, soft=2, hard=False, grow=False):
        """grow = it lies on the highest steps; most = nothing further out than this counts; soft = how often it is smoothed; hard = what it wears counts too"""
        self.P = curve(A(line), m)
        self.T = unit(np.gradient(self.P, axis=0))
        self.long = np.linalg.norm(np.diff(self.P, axis=0), axis=1).sum()
        up = up if up is not None else (0, 1, 0) if abs(self.T[:, 2]).mean() > .7 else (0, 0, 1)
        self.N = unit(A(up) - self.T * (self.T @ A(up))[:, None])
        self.S = np.cross(self.T, self.N)
        self.k, self.m = k, m
        faces = [q for n in parts for q in ([A([tuple(a.parts[n].verts[i]) for i in f]) for f in a.parts[n].faces] if hard else T.skin_faces(a, n))]
        V, F = [], []
        for q in faces:
            F.append(tuple(range(len(V), len(V) + len(q))))
            V += [tuple(v) for v in q]
        tree = T.BVHTree.FromPolygons(V, F)
        g = 2 * np.pi * np.arange(k) / k
        R = np.full((m, k), np.nan)
        for i in range(m):
            for j in range(k):
                d = self.N[i] * np.cos(g[j]) + self.S[i] * np.sin(g[j])
                o, left = self.P[i] + d * min(far, most), min(far, most)
                h = tree.ray_cast(Vector(o), Vector(-d), left)
                if h[0] is not None:
                    R[i, j] = left - h[3]
        if np.isnan(R).all():
            raise AssertionError("no skin round this line")
        ok = ~np.isnan(R)
        for i in range(m):                                  # where nothing was hit: as in the nearest round that has something there
            for j in range(k):
                if not ok[i, j]:
                    near = np.flatnonzero(ok[:, j])
                    R[i, j] = R[near[np.argmin(abs(near - i))], j] if len(near) else np.nanmedian(R)
        if grow:
            Q = np.vstack([R[:1], R, R[-1:]])
            R = np.max([np.roll(q, j, 1) for q in (Q[:-2], R, Q[2:]) for j in (-1, 0, 1)], 0)
        for _ in range(soft):
            R = (np.roll(R, 1, 1) + 2 * R + np.roll(R, -1, 1)) / 4
            Q = np.vstack([R[:1], R, R[-1:]])
            R = (Q[:-2] + 2 * R + Q[2:]) / 4
        self.R = R

    def at(self, u, g, out=0.0):
        x = np.clip(u, 0, 1) * (self.m - 1)
        i = min(int(x), self.m - 2)
        f, y = x - i, (g / (2 * np.pi) % 1) * self.k
        j = int(y) % self.k
        h, j2 = y - int(y), (j + 1) % self.k
        mix = lambda q: q[i] * (1 - f) + q[i + 1] * f                                                           # noqa: E731
        r = (self.R[i, j] * (1 - h) + self.R[i, j2] * h) * (1 - f) + (self.R[i + 1, j] * (1 - h) + self.R[i + 1, j2] * h) * f
        d = unit(mix(self.N) * np.cos(g) + mix(self.S) * np.sin(g))
        return mix(self.P) + mix(self.T) * (u - np.clip(u, 0, 1)) * self.long + d * (r + out)

    def lock(self, u, g, long, lift, flow, sink=.12, n=7):
        """one lock walks over the coat -> its places, the way in which it looks at each"""
        p, ups, e = [], [], 2e-2
        for i in range(n):
            t, q = i / (n - 1), self.at(u, g)
            U, G = (self.at(u + e, g) - self.at(u - e, g)) / (2 * e), (self.at(u, g + e) - self.at(u, g - e)) / (2 * e)
            N, x = unit(np.cross(U, G)), np.clip(u, 0, 1) * (self.m - 1)
            j = min(int(round(x)), self.m - 1)
            N = N if N @ (self.N[j] * np.cos(g) + self.S[j] * np.sin(g)) > 0 else -N
            p.append(q + N * (-sink + (lift + sink) * t ** .8))
            ups.append(N)
            d = A(flow(u, g, t) if callable(flow) else flow)
            d = unit(d - N * (d @ N)) * long / (n - 1)
            M = A([(U @ U, U @ G), (U @ G, G @ G)])
            if abs(np.linalg.det(M)) < 1e-9:
                break
            du, dg = np.linalg.solve(M, A(d @ U, d @ G))
            u, g = u + np.clip(du, -.3, .3), g + np.clip(dg, -.5, .5)
        return A(p), A(ups)


def lay(a, part, p, u, wide, tones, r, light=1.0, high=.20, thick=.11, calm=.0, soft=0.0):
    """one hard wedge with two planes and a ridge, dark side walls and a one-sided point"""
    n = u[len(u) // 2]
    light *= r.uniform(.93, 1.07) * (.88 + .12 * n[2])
    pale = np.interp(np.mean(tones[len(tones) // 2]), (120, 225), (soft, 1))                                  # white hair with black sides looks dirty; soft = the same for a gentle animal
    add(a, part, blade(p, wide, u, np.clip(A(tones) * light, 0, 255), thick, .28 if r.random() < .7 else .72, high, r.uniform(.35, 1) * (1 if r.random() < .75 else -1) * (1 - calm),
                       (1.0, .76 + .11 * pale, .46 + .28 * pale), (.72 + .10 * pale, 1.0, 1.06)))


def fur(a, part, coat, rounds, tones, flow, seed=5, skip=None, light=None, sink=.12, thick=.11, mess=5.0, calm=0.0, soft=0.0):
    """tones = (root, middle, tip), or a function of (u, g in degrees) that gives them; skip(u, g in degrees) = no hair there"""
    r = np.random.default_rng(seed)
    for j, (u0, n, half, long, wide, lift) in enumerate(rounds):
        lo, hi = half if isinstance(half, tuple) else (-half, half)
        for i in range(n):
            deg = lo + (hi - lo) * (i + .5 * (j % 2) + .25) / n + r.normal() * 1.6
            if skip and skip(u0, (deg + 180) % 360 - 180):
                continue
            big = r.choice((.80, 1.0, 1.0, 1.22))
            turn = np.radians(r.normal() * mess)

            def way(u, g, t, turn=turn):
                d = A(flow(u, g, t) if callable(flow) else flow)
                q = coat.at(u, g) - coat.at(u, g, -1)       # turned a little about the way it looks
                return d * np.cos(turn) + np.cross(unit(q), d) * np.sin(turn)
            p, up = coat.lock(u0 + r.normal() * .010, np.radians(deg), long * big * r.uniform(.90, 1.10), lift * r.uniform(.6, 1.5), way, sink)
            if len(p) < 4:
                continue
            roll = np.radians(r.normal() * 8)
            up = unit(up * np.cos(roll) + np.cross(unit(np.gradient(p, axis=0)), up) * np.sin(roll))
            c = tones(u0, (deg + 180) % 360 - 180) if callable(tones) else tones
            lay(a, part, p, up, wide * (.76 + .24 * big) * r.uniform(.90, 1.12), c, r, (light(u0, deg) if light else 1.0), .20, thick, calm, soft)


def tuft(a, part, roots, path, up, wide, tones, seed=3, long=1.0, thick=.10, high=.20, light=1.0, twin=False):
    """wedges side by side: roots = where they begin, path = the way from there (a list, or a function of the root's number), up = where their back looks (one, or a function of the number)"""
    r = np.random.default_rng(seed)
    for i, o in enumerate(roots):
        way = path(i) if callable(path) else path
        k = long * r.uniform(.88, 1.12)
        p = curve(A([A(o)] + [A(o) + A(q) * k for q in way]), 7)
        d = A(up(i) if callable(up) else up)
        w = wide * r.uniform(.9, 1.1)
        for s in (1, -1) if twin else (1,):
            f = A(s, 1, 1)
            lay(a, part, p * f, np.tile(unit(d * f), (7, 1)), w, tones, np.random.default_rng(seed * 100 + i), light, high, thick)


def sleeve(a, part, line, rounds, tones, flow, seed=5, most=1.4, up=None, on=None, **k):
    """fur round one limb"""
    fur(a, part, Coat(a, on or [part], line, up=up, most=most), rounds, tones, flow, seed, **k)


def fringe(a, part, o, R, r0, angles, long, back, wide, tones, up, seed=7, high=1.0, **k):
    """wedges that stand out of a ring like rays: o = its middle, R = its frame (x, z = the plane of the ring, y = to its back), r0 = where they begin, angles in degrees (0 = its left, 90 = above),
    back = how far their points lie behind, up = how much they look to the front (-1) or the back (1)"""
    for i, g in enumerate(np.radians(angles)):
        v = A(np.cos(g), 0, np.sin(g) * high)
        tuft(a, part, [o + R @ (v * r0)], [R @ (v * long * .45 + A(0, back * .18, 0)), R @ (v * long * .80 + A(0, back * .55, 0)), R @ (v * long + A(0, back, 0))], R @ (v * .45 + A(0, up, 0)), wide, tones, seed * 50 + i, **k)


def puff(a, part, o, back, r0, long, wide, tones, n=26, seed=9, reach=.05, **k):
    """a round tail: wedges that stand out of one middle to all sides but the one it grows from; back = the way out of the body"""
    back = unit(A(back))
    for i in range(n):
        z, g = 1 - 2 * (i + .5) / n, i * 2.39996
        d = A(np.sqrt(1 - z * z) * np.cos(g), np.sqrt(1 - z * z) * np.sin(g), z)
        if d @ back < -.35:
            continue
        w = unit(np.cross(d, np.cross(back + (0, 0, .5), d)))                                                   # their points bend after it
        tuft(a, part, [o + d * reach], [d * r0, d * (r0 + long * .55) + w * long * .12, d * (r0 + long * .9) + w * long * .45], w * -1 + d * .4, wide, tones, seed * 50 + i, **k)


def whole(p):
    """the skin of a part, face by face of its steps (each is two or more triangles that begin at one corner) -> [(numbers of the triangles, middle)]"""
    got = {}
    for j, f in enumerate(p.faces):
        if isinstance(p.uvs[j], (list, tuple)):
            v = A([tuple(p.verts[i]) for i in f])
            got.setdefault((*np.round(v[0], 4), *np.round(unit(np.cross(v[1] - v[0], v[2] - v[0])), 2) + 0.0), []).append((j, v))
    return [([j for j, _ in q], np.vstack([v for _, v in q]).mean(0)) for q in got.values()]


def stripe(a, part, path, r, colour, least=0):
    """the skin whose middle lies nearer than r to the way through these places gets another tone, always a whole face of a step (half a one was a pale sliver); r = one, or one a place; what is darker than `least` stays: a nose, an eye"""
    p, (q, w) = a.parts[part], (lambda c: (c[:, :3], c[:, 3]))(curve(np.c_[A(path), np.broadcast_to(A(r), len(path))], 40))
    for ids, m in whole(p):
        if (np.linalg.norm(q - m, axis=1) < w).any():
            for j in (j for j in ids if np.mean(p.cols[j]) >= least):
                c = np.broadcast_to(np.asarray(p.cols[j], float), (3, 3))
                p.cols[j] = np.clip(A(colour) * (c.mean(1, keepdims=True) / 215 * .5 + .5), 0, 255)


def round_eye(eye, look, a, c, out=.03):
    """an ellipsoid (half width a, half height c, its middle at x = 0) that touches the plane of the eye, `out` before it: -> middle, radii"""
    eye = eye + look * out
    s = (eye[0] / a ** 2) / look[0]
    dz = -look[2] * s * c ** 2
    rest = 1 - (eye[0] / a) ** 2 - (dz / c) ** 2
    dy = rest / (look[1] * s)
    return A(0, eye[1] - dy, eye[2] + dz), A(a, np.sqrt(dy / (look[1] * s)), c)


def smoothhead(a, f, forms, lid, part="Head", swell=1.75):
    """a head without steps (docs/VOXEL_LOOK.md 8d): the skin goes, only the sockets of the eyes and what the creature wears stay; round clear cut forms take its place, open where an eye lies.
    forms = [(middle, radii, colour or a function of the place in the head that gives it, how many round, how many up), ...]; lid = the colour round the eyes and of the walls of the sockets, swell = how far round them"""
    import types

    import _blocks
    S, p, holes = types.SimpleNamespace(**_blocks.main.__globals__), a.parts[part], []                          # _step.py itself, which put its own main() there
    for e in S.eyes_of(part):
        rows, px, z0 = S.drawing(e)
        deep, cell = e["src"]["pit"]
        rim = A([((x - len(rows[0]) / 2) * px + .05, z0 - y * px) for x, y in S.V_.pit(rows)[1]])
        near = min((n for n in a.parts if n in ("EyeL", "EyeR")), key=lambda n: np.linalg.norm(np.mean([tuple(v) for v in a.parts[n].verts], 0) - e["o"]))
        y = ((A([tuple(v) for v in a.parts[near].verts]) - e["o"]) @ e["R"] / e["k"])[:, 1].max()
        o = e["o"] + e["R"] @ A(0, y - (S.EYE_Y + deep - .020), 0) * e["k"]                                     # an eye that had to come out lies a little before its place
        if np.sum(rim[:, 0] * np.roll(rim[:, 1], -1) - rim[:, 1] * np.roll(rim[:, 0], -1)) < 0:
            rim = rim[::-1]
        holes.append((o, e["R"], e["k"], rim, deep, cell))
    off = lambda q, rim: np.max([((b[1] - c[1]) * (q[:, 0] - c[0]) - (b[0] - c[0]) * (q[:, 1] - c[1])) / np.hypot(*(b - c)) for c, b in zip(rim, np.roll(rim, -1, 0))], 0)       # noqa: E731      how far outside of the edge
    hard, stay = {j for q in a.pieces(part) for j in q[0]}, []
    for j, t in enumerate(p.faces):
        v = A([tuple(p.verts[i]) for i in t])
        ok = j in hard
        for o, R, k, rim, deep, cell in holes:
            q = (v - o) @ R / k
            ok = ok or (off(q[:, (0, 2)], rim) < .30 * cell).all() and (q[:, 1] > S.EYE_Y - .05).all() and (q[:, 1] < S.EYE_Y + deep + .16).all()
        if ok:
            stay.append(j)
    for j in stay:
        if j not in hard:
            c = np.broadcast_to(np.asarray(p.cols[j], float), (3, 3))
            p.cols[j] = A(lid) * np.clip(c.mean(1, keepdims=True) / max(np.mean(p.cols[i]) for i in stay if i not in hard), .45, 1)
    a.kept[part] = sum(j < a.kept.get(part, 0) for j in stay)
    for w in ("faces", "cols", "uvs"):
        setattr(p, w, [getattr(p, w)[j] for j in stay])

    def half(poly, c, b, side):
        """the corners of a polygon on one side of an edge of the hollow"""
        d = ((b[1] - c[1]) * (poly[:, 0] - c[0]) - (b[0] - c[0]) * (poly[:, 2] - c[1])) * side
        got = []
        for i in range(len(poly)):
            j = (i + 1) % len(poly)
            if d[i] >= 0:
                got.append(poly[i])
            if d[i] * d[j] < 0:
                got.append(poly[i] + (poly[j] - poly[i]) * d[i] / (d[i] - d[j]))
        return A(got) if len(got) > 2 else None
    todo_ = [(f.at(c), A(r) * f.k, f.R, colour, n, m) for c, r, colour, n, m in forms]
    for o, R, k, rim, deep, cell in holes:                  # a round swelling of the skin that the eye lies in: without it the rim stood off the skull like spectacles
        w, h = np.ptp(rim, 0) / 2
        x, z = (rim.min(0) + rim.max(0)) / 2
        R_ = R * (np.sign(np.linalg.det(R)), 1, 1)
        todo_.append((o + R @ A(x, S.EYE_Y + .80 * max(w, h) - .015, z) * k, A(swell * w, max(w, h), swell * h) * k, R_, lid, 22, 14))
    for c, r, R0, colour, n, m in todo_:
        q = ball(c, r, (255, 255, 255), n, m, R0)
        out = []
        for g in q["F"]:
            v = q["V"][list(g)]
            mid = f.R.T @ (v.mean(0) - f.o) / f.k
            tone = A(colour(mid) if callable(colour) else colour) * (1 + .10 * unit(v.mean(0) - c)[2])
            todo = [v]
            for o, R, k, rim, deep, cell in holes:
                more = []
                for w in todo:
                    l = (w - o) @ R / k
                    if off(l[:, (0, 2)], rim).min() > .25 or l[:, 1].min() > S.EYE_Y + deep + .02 or np.cross(l[1] - l[0], l[2] - l[0])[1] * np.linalg.det(R) > 0:
                        more.append(w)
                        continue
                    left = l
                    for u in range(len(rim)):
                        x = half(left, rim[u], rim[(u + 1) % len(rim)], 1)
                        if x is not None:
                            more.append(x * k @ R.T + o)
                        left = half(left, rim[u], rim[(u + 1) % len(rim)], -1)
                        if left is None:
                            break
                todo = more
            out += [(w, tone) for w in todo]
        V, F_, C, at = [], [], [], 0
        for w, tone in out:
            V.append(w), F_.append(tuple(range(at, at + len(w)))), C.append(np.tile(tone, (len(w), 1)))
            at += len(w)
        add(a, part, dict(V=np.vstack(V), F=F_, C=np.clip(np.vstack(C), 0, 255), smooth=False))
    for o, R, k, rim, deep, cell in holes:                  # a round rim closes the seam between skin and socket
        n = np.roll(rim, -1, 0) - np.roll(rim, 1, 0)
        n = np.stack([n[:, 1], -n[:, 0]], 1) / np.hypot(*n.T)[:, None]
        rows = [[o + R @ A(q[0] + (.022 + w * np.cos(g)) * m[0], S.EYE_Y + .012 - w * np.sin(g), q[1] + (.022 + w * np.cos(g)) * m[1]) * k for g in np.arange(6) * np.pi / 3 for w in (.026,)] for q, m in zip(rim, n)]
        add(a, part, sheet(rows + rows[:1], np.tile(A(lid), (len(rim) + 1, 6, 1)), False, True, (False, False)))


def onskin(a, f, part="Head"):
    """-> a function: the place on the front of the head at x, z (in its measures), lifted by d"""
    tree = T.tree(a, [part])

    def at(x, z, d=.012):
        h = tree.ray_cast(Vector(f.at((x, -3.0, z))), Vector(f.R @ A(0, 1, 0)))[0]
        return A(tuple(h)) - f.R @ A(0, d * f.k, 0) if h is not None else f.at((x, -.5, z))
    return at


def disc(a, part, o, R, radii, thick, colour, bulge=.30):
    """a flat round thing, an ear: radii = how far its edge lies from the middle, one for each direction, so that it may have a tear"""
    n = len(radii)
    g = 2 * np.pi * np.arange(n) / n
    ring_ = lambda k, y: [A(o) + R @ A(np.cos(q) * r * k, y, np.sin(q) * r * k) for q, r in zip(g, radii)]     # noqa: E731
    rows = [ring_(.02, -thick * (1 - bulge)), ring_(.72, -thick), ring_(1, -thick * .45), ring_(1, thick * .45), ring_(.72, thick), ring_(.02, thick * (1 - bulge))]
    add(a, part, sheet(rows, np.tile(A(colour), (6, n, 1)) * A(.92, 1.0, 1.06, 1.0, .9, .85)[:, None, None], False))


def seat(a, part, lo, hi, out=(0, -1, 0), gap=.02, each=False, on=None):
    """what a creature wears is laid on the skin under it, as a whole or piece by piece"""
    boxes = [(q[1] - .02, q[1] + .02) for q in a.pieces(part) if (q[1] > A(lo)).all() and (q[1] < A(hi)).all()] if each else [(lo, hi)]
    for b0, b1 in boxes:
        try:
            T.wrap(a, part, b0, b1, out=out, gap=gap, bend=0, on=on)
        except AssertionError as e:                         # nothing under it there: it stays
            print("SEAT", part, e)


def cuff(a, part, line, u0, u1, band, metal, out=.06, up=None, most=1.2, n=14, on=None, grow=False):
    """a ring that follows the limb it lies on, with two rims of metal"""
    c = Coat(a, on or [part], line, up=up, most=most, soft=2 if grow else 4, grow=grow)
    g = 2 * np.pi * np.arange(n) / n
    ring_ = lambda u, o: [c.at(u, q, o) for q in g]                                                             # noqa: E731
    e = (u1 - u0) * .22
    rows = [ring_(u0, -.06), ring_(u0, out * 1.6), ring_(u0 + e, out * 1.6), ring_(u0 + e, out), ring_(u1 - e, out), ring_(u1 - e, out * 1.6), ring_(u1, out * 1.6), ring_(u1, -.06)]
    for i, k in enumerate((.8, 1.08, .8, 1.0, .8, 1.08, .8)):
        tone = A(band if i == 3 else metal) * k
        add(a, part, sheet(rows[i:i + 2], np.clip(np.tile(tone, (2, n, 1)), 0, 255), False, True, (False, False)))


def coatof(a, part, lift=.42, root=.62):
    """root, middle and tip of its hair in the colour that the skin of this part has"""
    p, hard = a.parts[part], {j for q in a.pieces(part) for j in q[0]}
    c = A([np.reshape(p.cols[j], (-1, 3)).mean(0) for j in range(len(p.faces)) if j not in hard])
    lum = c.mean(1)
    mid = np.median(c[lum >= np.median(lum)], 0)
    return mid * A(1, .94, .86) * root, mid, np.clip(mid * A(1 + .5 * lift, 1 + .8 * lift, 1 + .7 * lift) + A(10, 16, 8), 0, 255)


def newcuffs(a, part, line, u0, u1, band, metal, look=(0, -1, 0), keep=(76, 80, 20, 44, 32), **k):
    """rings that stood off or were torn go, one that follows the limb comes; a jewel or a buckle (pieces with so many faces) is laid on it"""
    for q in a.pieces(part):
        if len(q[0]) not in keep or np.ptp(A([q[2], q[3]]), 0)[:2].min() > .8:
            a.drop(part, q[1] - .001, q[1] + .001)
    cuff(a, part, line, u0, u1, band, metal, **k)
    if a.pieces(part):
        seat(a, part, (-99, -99, -99), (99, 99, 99), look, .0, on=[part])


def ringmark(a, part, o, d, r, wide, colour, n=20, on=None):
    """a painted ring on the skin: o = a place outside, d = the way to the skin"""
    tree, d = T.tree(a, on or [part]), unit(A(d))
    x = unit(np.cross(d, (0, 0, 1.0)))
    y = np.cross(x, d)
    rows = []
    for k in (r - wide, r + wide):
        row = []
        for g in 2 * np.pi * np.arange(n) / n:
            h = tree.ray_cast(Vector(A(o) + (x * np.cos(g) * 1.15 + y * np.sin(g)) * k), Vector(d))
            if h[0] is None:
                return
            row.append(A(tuple(h[0])) - d * .035)
        rows.append(row)
    q = sheet(rows, np.tile(A(colour), (2, n, 1)), False, True, (False, False))
    V = q["V"]
    f = q["F"][0]
    if np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]) @ d > 0:
        q["F"] = [f[::-1] for f in q["F"]]
    add(a, part, q)


def bend(a, part, tilt, by=(0, 0, 0)):
    """a forearm with all it wears turns about its own hinge (degrees about x, y, z)"""
    M, names = turn(*tilt), [part]
    for n, p in a.parts.items():
        if p.parent in names and n not in names:
            names.append(n)
    o = A(tuple(a.parts[part].pivot))
    for n in names:
        for q in a.parts[n].verts:
            q[:] = M @ (A(tuple(q)) - o) + o + by
    for e, on in a.b.on.items():                            # the places of its effects go along; they only count for a creature with MOVED in its recipe
        if on in names:
            a.b.emit[e] = Vector(M @ (A(tuple(a.b.emit[e])) - o) + o + by)


def quill(a, part, p, d, long, r, tones, up=(0, 0, 1), glow=None, light=None, n=5):
    """one hard spine that swells above its root; glow = the part of its shining point"""
    d = unit(A(d))
    at = lambda t: A(p) + d * long * t                                                                         # noqa: E731
    up = up if abs(d @ unit(A(up))) < .95 else (0, 1, .1)
    k = .74 if glow else 1.0
    c = [A(tones[0]), A(tones[1]), A(tones[1]) * .72 + A(tones[2]) * .28, A(tones[2])]
    add(a, part, tube([at(0), at(.32), at(.74), at(1.0 if not glow else .78)], [r * .82, r, r * .62, r * (.03 if not glow else .50)], c, up, n, 4, False))
    if glow:
        add(a, glow, tube([at(.72), at(.77), at(1.0)], [r * .60, r * .70, r * .03], light, up, n, 3, False))


def pauldron(a, part, c, out, r, tones, metal, lames=((-12, 44), (36, 74), (66, 102)), spread=66, thick=.05, w=(0, 1, 0), studs=0):
    """shoulder armour: curved plates that lie over each other down the arm, each with a golden rim. c = the middle of the shoulder, out = to which side, r = (front to back, sideways, up)"""
    out, w = unit(A(out)), unit(A(w))
    up = unit(np.cross(w, out))
    up = up if up[2] > 0 else -up
    at = lambda f, s, k: A(c) + (up * np.cos(f) * r[2] + out * np.sin(f) * r[1]) * np.cos(s) * k + w * np.sin(s) * r[0] * k    # noqa: E731
    for i, (f0, f1) in enumerate(lames):
        k0, k1 = 1.0 - .035 * i, 1.05 - .035 * i            # the lower edge of each stands over the next one
        F, S = np.radians(np.linspace(f0, f1, 5)), np.radians(np.linspace(-spread, spread, 9) * (1 - .05 * i))
        rows, cols = [], []
        for j, f in enumerate(F):
            k = k0 + (k1 - k0) * j / 4
            rows.append([at(f, s, k) for s in S] + [at(f, s, k - thick) for s in S[::-1]])
            tone = A(tones[1]) + (A(tones[2]) - A(tones[1])) * (1 - j / 4) * (1 - i / 3)
            cols.append([tone * (.86 + .14 * np.cos(s * 1.2)) for s in S] + [A(tones[0])] * len(S))
        add(a, part, sheet(rows, np.clip(cols, 0, 255), False))
        edge = [at(F[-1], s, k1 - thick * .4) for s in np.radians(np.linspace(-spread, spread, 9) * (1 - .05 * i))]
        add(a, part, tube(edge, [.065] * 9, metal, up, 6, 13))
        for s in (S[0], S[-1]):
            add(a, part, tube([at(f, s, k0 + (k1 - k0) * j / 4 - thick * .4) for j, f in enumerate(F)], [.05] * 5, metal, w, 5, 5))
        if studs and i == 0:
            for s in np.radians(np.linspace(-spread * .6, spread * .6, studs)):
                q = at(F[3], s, k1 + .01)
                add(a, part, ball(q, .085, metal, 6, 4))


def paint(a, part, lo, hi, colour, k=1.0, grown=True):
    """another tone for the faces whose middle lies in the box; k = how much of it"""
    p = a.parts[part]
    for j in a.pick(part, lo, hi, grown):
        c = np.reshape(np.broadcast_to(np.asarray(p.cols[j], float), (3, 3)), (3, 3))
        p.cols[j] = c * (1 - k) + A(colour) * (c.mean() / max(np.mean(colour), 1)) * k


GROUP = ("WindBunny MoonRabbit StaticHedgehog StarHamster PlanetOtter SlumberKoala BlossomSloth SunfurMonkey StarhopKangaroo DewdropCapybara AngelCapybara RunetailSquirrel EarthdiverBeaver TidepoolPlatypus "
         "FrostYeti RingletSeal").split()


def _exact():
    """Air counts the hard pieces of a part as its first `kept` faces, but that number stayed when pieces were taken out or moved: skin then counted as hard (and hair found no skin to lie on). Only for the
    creatures of this file, the shared one is as it was"""
    import _hover as V
    was_out, was_move = V.Air.out, V.Air.move

    def out(self, part, ids):
        k = self.kept.get(part, 0)
        self.kept[part] = k - sum(j < k for j in set(ids))
        return was_out(self, part, ids)

    def move(self, part, *a, **k):
        n = len(self.parts[part].faces)
        got = was_move(self, part, *a, **k)
        p, m = self.parts[part], n - self.moved_
        for w in ("faces", "cols", "uvs"):                  # what was moved lies at the end now: it goes back to the hard ones
            q = getattr(p, w)
            setattr(p, w, q[len(q) - m:] + q[:len(q) - m])
        self.kept[part] = self.kept.get(part, 0) + m
        return got

    def out_(self, part, ids):
        got = out(self, part, ids)
        self.moved_ = len(self.parts[part].faces)
        return got
    V.Air.out, V.Air.move = out_, move


if set(GROUP) & set(sys.argv):
    _exact()
OWN, ALL, HAIR = {}, {}, {}


def fix(f):
    ALL[f.__name__] = f
    return f


# ------------------------------------------------------------------------------------------------ the creatures



ANGEL = (150, 78, 34), (204, 114, 52), (240, 160, 92)


@fix
def AngelCapybara(a):
    """the owner's favourite: only its shoulder plates, which stood off like boards, the shield, and the saw-teeth under the belly"""
    for tag, x in (("FL", 1), ("FR", -1)):
        T.wrap(a, "Leg" + tag, (-3, -3, 1.5), (3, 3, 4), out=(x, 0, .08), on=["Leg" + tag, "Body"], gap=.0, sink=.04, bend=1.2)
    for n in ("Body", "BodyGlow"):                         # the shield lies on the full of the breast, a little smaller: before, its foot hung free
        a.move(n, (-.7, -3, 1.5), (.7, -2.3, 3.4), by=(0, 0, .16), size=.80, about=(0, -2.55, 2.40))
    T.wrap(a, "Body", (-.7, -3.2, 1.5), (.7, -2.0, 3.4), out=(0, -1, 0), gap=.06, bend=.25)
    body = Coat(a, ["Body"], [(0, -2.12, 3.84), (0, -1.60, 3.18), (0, -.50, 3.0), (0, 1.12, 2.96), (0, 2.24, 2.76), (0, 2.60, 2.66)], most=2.2)
    way = (0, .85, -.70)
    fur(a, "Body", body, [(.86, 13, 118, .80, .18, .14)], ANGEL, way, 5, soft=.6)
    rump = Coat(a, ["Body"], [(0, 1.60, 4.0), (0, 1.75, 2.9), (0, 1.70, 1.80)], up=(0, 1, 0), most=1.6)
    fur(a, "Body", rump, [(.62, 10, 80, .74, .18, .13), (.42, 11, 84, .82, .18, .16), (.22, 10, 80, .82, .18, .17)], ANGEL, (0, .25, -1), 8, soft=.6)
    fur(a, "Body", body, [(.13, 14, 118, .66, .175, .11), (.065, 15, 124, .78, .18, .14), (.0, 15, 130, .82, .175, .17)], ANGEL, way, 6, soft=.6)
    for s in (1, -1):                                       # a short fringe under the cloth
        fur(a, "Body", body, [(.44, 3, (118, 142) if s > 0 else (-142, -118), .50, .17, .14), (.55, 3, (118, 142) if s > 0 else (-142, -118), .50, .17, .14), (.66, 3, (118, 142) if s > 0 else (-142, -118), .50, .17, .14)], ANGEL, (0, .8, -.6), 7, soft=.6)


SLOTH = (14, 84, 46), (62, 172, 66), (196, 240, 112)
SLOTH_PALE = (214, 170, 116), (255, 232, 184), (255, 250, 226)
OWN["BlossomSloth"] = dict(wide=1)


@fix
def BlossomSloth(a):
    """soft leaves in one neon green, the skull bare behind, the face lost under black crumbs: a coat of hard wedges, deep moss at the root and lime at the tip, a pale face with the two dark stripes of a sloth"""
    body = Coat(a, ["Body"], [(0, -1.10, 5.70), (0, -.60, 5.20), (0, .10, 4.30), (0, .62, 3.30), (0, .90, 2.52), (0, 1.05, 1.60)], most=2.4)
    way = lambda u, g, t: (np.sin(g) * .10, .26, -1)                                                          # noqa: E731
    fur(a, "Body", body, [(.82, 13, 128, 1.15, .24, .26), (.67, 14, 126, 1.45, .25, .32), (.51, 14, 122, 1.60, .26, .34), (.35, 14, 120, 1.65, .26, .36), (.19, 13, 118, 1.60, .26, .36), (.04, 12, 112, 1.45, .25, .32)], SLOTH, way, 5)
    fur(a, "Body", body, [(.44, 5, (150, 210), 1.00, .21, .16), (.30, 6, (140, 220), 1.10, .21, .22), (.15, 7, (130, 230), 1.15, .20, .26)], SLOTH_PALE, (0, -.02, -1), 8)
    for tag, s, e, w in (("L", (1.50, -.32, 5.05), (3.05, -.60, 5.15), (4.45, -.95, 5.95)), ("R", (-1.50, -.32, 5.05), (-2.75, -.20, 3.95), (-2.75, -1.10, 2.62))):
        s, e, w = A(s), A(e), A(w)
        u, d = unit(e - s), unit(w - e)
        fall = (0, .05, -.55 if tag == "L" else -.35)
        sleeve(a, "Arm" + tag, [s - u * .60, s, e, e + u * .2], [(.72, 10, 180, .95, .21, .22), (.48, 10, 180, 1.15, .22, .28), (.24, 10, 180, 1.20, .22, .30), (.02, 8, 180, 1.10, .22, .24)], SLOTH, u + fall, 11, most=1.4)
        sleeve(a, "Fore" + tag, [e - d * .3, e, w - d * .2], [(.52, 10, 180, .60, .19, .16), (.28, 10, 180, .80, .20, .22), (.04, 9, 180, .95, .20, .26)], SLOTH, d + fall, 13, most=1.2, up=(0, .4, 1))
        for part, p, z, n in (("Arm" + tag, s, e, 5), ("Fore" + tag, e, w - d * .35, 5)):                    # a curtain of moss hangs from the arm
            t = unit(z - p)
            under = unit(A(0, 0, -1) + t * t[2]) if tag == "L" else unit(A(0, 1, 0) - t * t[1])
            for q in (-1, 1):
                side = np.cross(t, under) * q
                tuft(a, part, [p + (z - p) * v + under * .34 + side * .16 for v in np.linspace(.12 + .06 * q, .94, n)], [under * .35 + (t * .10) + (0, 0, -.18), under * .55 + t * .25 + (0, 0, -.85)], side + under * .2, .19, SLOTH, 31 + q, long=1.0)
    for tag, x, y in (("L", 1, -.10), ("R", -1, .22)):
        h, k, w = A(.88 * x, .82, 1.90), A(1.22 * x, .30 + y, 1.25), A(1.22 * x, .58 + y, .58)
        sleeve(a, "Leg" + tag, [h + (0, 0, .3), h, k], [(.55, 9, 180, .70, .20, .18), (.20, 9, 180, .85, .21, .22)], SLOTH, (.10 * x, -.15, -1), 17, most=1.3)
        sleeve(a, "Shin" + tag, [k + (0, 0, .15), k * .5 + w * .5, w], [(.50, 9, 180, .50, .18, .16), (.10, 9, 180, .72, .19, .22)], SLOTH, (.04 * x, .05, -1), 19, most=1.1)
    # the head: moss from the brow over the crown and the nape, long locks that hang beside the face and leave it free
    f = a.b.head
    p, k, mask = a.parts["Head"], f.k, (74, 48, 60)
    for ids, m in whole(p):                                 # the back of the skull is moss too
        x, y, z = f.R.T @ (m - f.o) / k
        for j in ids if y > .02 or y > -.20 and z > .34 else ():
            if np.mean(p.cols[j]) > 120:
                p.cols[j] = A(46, 140, 62) * np.broadcast_to(np.asarray(p.cols[j], float), (3, 3)).mean(1, keepdims=True) / 225
    for s in (1, -1):                                       # the dark stripe of a sloth: round the eye and down the cheek
        stripe(a, "Head", [f.at(q * A(s, 1, 1)) for q in ((.24, -.86, .24), (.40, -.78, .15), (.58, -.60, .04), (.70, -.36, -.12), (.74, -.10, -.32))], [.12 * k, .20 * k, .19 * k, .15 * k, .06 * k], mask)
    for ids, m in whole(p):                                 # narrow pale faces beside the eye belong to the stripe
        x, y, z = f.R.T @ (m - f.o) / k
        v = A([tuple(p.verts[i]) for j in ids for i in p.faces[j]]) @ f.R / k
        if abs(x) > .40 and y < -.22 and .0 < z < .33 and np.sort(np.ptp(v, 0))[1] < .10:
            for j in ids:
                p.cols[j] = np.clip(A(mask) * (np.broadcast_to(np.asarray(p.cols[j], float), (3, 3)).mean(1, keepdims=True) / 215 * .5 + .5), 0, 255) if np.mean(p.cols[j]) > 120 else p.cols[j]
    old = []                                                # the two slanting bars of the old brow: their ends were the slivers
    for j, q in enumerate(p.faces):
        v = (A([tuple(p.verts[i]) for i in q]) - f.o) @ f.R / k
        x, y, z = v.mean(0)
        if abs(x) < .78 and y < -.55 and .22 < z < .60 and np.mean(p.cols[j]) > 120 and np.subtract(*np.reshape(p.cols[j], (-1, 3)).mean(0)[1:]) > 4 and np.abs(unit(np.cross(v[1] - v[0], v[2] - v[0]))).max() < .998:
            old.append(j)
    a.out("Head", old)
    for s in (1, -1):                                       # one calm ridge from the brow to the temple lies over the crumbs of the steps
        add(a, "Head", tube([f.at((x * s, y, z)) for x, y, z in ((.12, -.86, .41), (.32, -.845, .43), (.56, -.775, .40), (.68, -.54, .335), (.71, -.14, .29))],
                            [(.05 * k, .05 * k), (.09 * k, .08 * k), (.12 * k, .12 * k), (.125 * k, .125 * k), (.08 * k, .08 * k)], (238, 230, 212), f.R @ A(.3 * s, 0, 1), 8, 12, False))
    crown = Coat(a, ["Head"], [f.at(q) for q in ((0, -.75, .10), (0, -.30, .10), (0, .20, .08), (0, .55, -.05))], most=1.6)
    fur(a, "Head", crown, [(1.0, 10, 130, 1.05, .22, .28), (.76, 10, 112, 1.15, .22, .28), (.52, 9, 84, 1.15, .22, .28), (.32, 7, 58, 1.05, .21, .28)], SLOTH, (0, .8, -.55), 21)
    for s in (1, -1):
        for i, (y, z, long) in enumerate(((.10, .34, .86), (.02, .20, .92), (-.08, .30, .70), (.12, .04, .84), (.0, -.10, .74), (.12, -.24, .66))):
            tuft(a, "Head", [f.at((.58 * s, y, z))], [f.R @ A(.20 * s, .0, -.04) * f.k, f.R @ A(.30 * s, .02, -.42 * long) * f.k, f.R @ A(.24 * s, .06, -long) * f.k], f.R @ A(s, -.6, .2), .125 * f.k, SLOTH, 41 + i)


CAPY = (146, 76, 30), (208, 126, 60), (246, 184, 112)
OWN["DewdropCapybara"] = dict(smooth="Body|Leg")


@fix
def DewdropCapybara(a):
    """plates like cupboards beside the legs, a barrel without form: the plates lie round the legs, coarse hair on neck, shoulders, flanks and rump"""
    for tag, x in (("FL", 1), ("FR", -1), ("HL", 1), ("HR", -1)):
        T.wrap(a, "Leg" + tag, (-3, -3, 1.3), (3, 3, 4), out=(x, 0, .12), on=["Leg" + tag, "Body"], gap=.03, sink=.0, bend=1.0)
    for tag, x, y0, y1 in (("FL", 1.50, -1.45, -1.76), ("FR", -1.50, -1.10, -1.20), ("HL", 1.455, 1.55, 1.90), ("HR", -1.455, 1.35, 1.54)):
        newcuffs(a, "Shin" + tag, [(x, y0, 1.70), (x, y0 * .5 + y1 * .5, 1.05), (x, y1, .40)], .24, .56, (18, 84, 96), (120, 226, 204), keep=(80, 20), on=["Shin" + tag, "Leg" + tag], most=1.1, out=.10, grow=True)
    f = a.b.head
    body = Coat(a, ["Body"], [(0, -2.55, 3.55), (0, -1.90, 3.34), (0, -1.10, 3.15), (0, 0, 3.05), (0, 1.25, 3.0), (0, 2.30, 2.90), (0, 2.85, 2.75)], most=2.4)
    way = (0, .80, -.85)
    fur(a, "Body", body, [(.80, 6, (64, 132), 1.10, .27, .26), (.80, 6, (-132, -64), 1.10, .27, .26), (.66, 5, (76, 130), .95, .25, .22), (.66, 5, (-130, -76), .95, .25, .22)], CAPY, way, 5, soft=.5)
    fur(a, "Body", body, [(.36, 5, (72, 130), .70, .23, .20), (.36, 5, (-130, -72), .70, .23, .20), (.24, 13, 128, .95, .25, .26), (.12, 13, 130, 1.05, .25, .30), (.0, 13, 134, 1.05, .24, .32)], CAPY, way, 6, soft=.5, skip=lambda u, g: u > .3 and abs(g) < 60)
    rump = Coat(a, ["Body"], [(0, 1.75, 4.10), (0, 1.95, 3.0), (0, 1.90, 1.80)], up=(0, 1, 0), most=1.8)
    fur(a, "Body", rump, [(.60, 9, 84, .85, .24, .22), (.40, 9, 84, .95, .25, .26), (.20, 8, 78, .95, .25, .28)], CAPY, (0, .25, -1), 7, soft=.5)
    tuft(a, "Body", [(x, 2.70, 3.05 - .4 * abs(x)) for x in (-.24, -.08, .08, .24)], [(0, .36, -.06), (0, .62, -.55), (0, .66, -1.05)], (0, .7, 1), .17, CAPY, 9)
    for s in (1, -1):
        for i, (y, z, long) in enumerate(((.10, .28, .52), (.02, .12, .58), (.12, -.02, .62), (.02, -.16, .60), (.12, -.30, .52))):
            tuft(a, "Head", [f.at((.66 * s, y, z))], [f.R @ A(.12 * s, .20, -.02) * f.k, f.R @ A(.16 * s, .50 * long, -.14 * long) * f.k, f.R @ A(.12 * s, .80 * long, -.36 * long) * f.k], f.R @ A(s, -.3, .2), .10 * f.k, CAPY, 41 + i)


BEAVER = (150, 60, 20), (220, 106, 36), (255, 178, 96)
BEAVER_PALE = (214, 168, 118), (255, 236, 198), (255, 252, 236)
OWN["EarthdiverBeaver"] = dict(smooth="Body|Leg|Tail$")


def blossoms(a, part, places, seed, dark=(206, 64, 132), mid=(246, 134, 188), pale=(255, 218, 236)):
    """the crown of a tree in bloom: clear cut clumps, deep pink below and nearly white above"""
    r = np.random.default_rng(seed)
    for (x, y, z), (rx, ry, rz) in places:
        q = ball((0, 0, 0), (1, 1, 1), (255, 255, 255), 9, 6, turn(0, 0, r.uniform(0, 90)))
        V = q["V"] * r.uniform(.90, 1.10, (len(q["V"]), 1))
        V[:, 2] = np.where(V[:, 2] < 0, V[:, 2] * .72, V[:, 2])
        k = np.clip(.5 + .5 * V[:, 2], 0, 1)[:, None]
        C = np.where(k < .45, A(dark) + (A(mid) - A(dark)) * k / .45, A(mid) + (A(pale) - A(mid)) * (k - .45) / .55)
        add(a, part, {**q, "V": V * (rx, ry, rz) + (x, y, z), "C": C, "smooth": False})


@fix
def EarthdiverBeaver(a):
    """boxes for the crown of its tree, a coat of a few thin leaves, crumbs before the breast: clumps of blossom, hard wedges in five rows, a bib"""
    blossoms(a, "Tree", (((.25, .75, 8.45), (1.45, 1.36, .84)), ((1.55, .60, 8.10), (.96, .94, .60)), ((-1.10, 1.25, 7.95), (1.02, .98, .62)), ((.10, -.20, 8.02), (.92, .86, .54)), ((.40, 1.80, 8.08), (.94, .90, .56)), ((.55, .72, 9.05), (.92, .88, .52)),
                         ((-.72, .30, 8.60), (.78, .78, .54)), ((1.10, 1.40, 8.62), (.78, .74, .52))), 4)
    f = a.b.head
    for tag, (k, w) in dict(FL=((1.85, -1.10, 1.75), (1.72, -1.72, .95)), FR=((-1.85, -.80, 1.75), (-1.72, -1.15, .95)), HL=((1.90, .95, 1.75), (1.72, 1.95, 1.0)), HR=((-1.90, 1.25, 1.75), (-1.72, 2.45, 1.0))).items():
        newcuffs(a, "Shin" + tag, [A(k), A(w), A(w) * 1.25 - A(k) * .25], .52, .86, (122, 50, 110), (240, 186, 64), on=["Shin" + tag, "Leg" + tag], most=.9, up=(0, -.6, 1))
    body = Coat(a, ["Body"], [(0, -2.20, 3.05), (0, -1.50, 3.05), (0, -.45, 3.10), (0, .75, 3.0), (0, 1.70, 2.80), (0, 2.75, 2.50)], most=2.6)
    girth = lambda u, g: .24 < u < .36                                                                          # noqa: E731
    fur(a, "Body", body, [(.92, 11, 128, 1.05, .27, .28), (.76, 6, (52, 128), 1.25, .29, .32), (.76, 6, (-128, -52), 1.25, .29, .32), (.60, 6, (52, 130), 1.35, .29, .34), (.60, 6, (-130, -52), 1.35, .29, .34),
                          (.45, 6, (52, 130), 1.35, .29, .34), (.45, 6, (-130, -52), 1.35, .29, .34), (.38, 6, (50, 128), 1.05, .27, .30), (.38, 6, (-128, -50), 1.05, .27, .30)], BEAVER, (0, .70, -1), 5, soft=.45, skip=girth)
    fur(a, "Body", body, [(.10, 6, (56, 128), 1.00, .25, .28), (.10, 6, (-128, -56), 1.00, .25, .28), (.0, 13, 128, 1.05, .25, .32)], BEAVER, (0, .75, -.8), 6, soft=.45)
    chest = Coat(a, ["Body"], [(0, -1.35, 4.15), (0, -1.35, 3.0), (0, -1.20, 1.70)], up=(0, 1, 0), most=1.8)
    fur(a, "Body", chest, [(.56, 5, (150, 210), .80, .22, .18), (.36, 6, (138, 222), .95, .23, .22), (.16, 7, (128, 232), 1.0, .23, .24)], BEAVER_PALE, (0, -.02, -1), 8)
    for s in (1, -1):
        for i, (y, z, long) in enumerate(((.10, .28, .60), (.02, .12, .66), (.12, -.02, .74), (.02, -.16, .76), (.14, -.30, .72), (.04, -.42, .60))):
            tuft(a, "Head", [f.at((.62 * s, y, z))], [f.R @ A(.18 * s, .16, -.04) * f.k, f.R @ A(.26 * s, .40 * long, -.20 * long) * f.k, f.R @ A(.22 * s, .66 * long, -.52 * long) * f.k], f.R @ A(s, -.3, .2), .105 * f.k, BEAVER, 41 + i)
    for tag, x in (("FL", 1), ("FR", -1), ("HL", 1), ("HR", -1)):
        h, k = dict(F=((1.45, -1.40, 2.75), (1.85, -1.10 if x > 0 else -.80, 1.75)), H=((1.38, 1.55, 2.50), (1.90, .95 if x > 0 else 1.25, 1.75)))[tag[0]]
        h, k = A(h) * (x, 1, 1), A(k) * (x, 1, 1)
        sleeve(a, "Leg" + tag, [h + (0, 0, .5), h, k, k + (0, 0, -.3)], [(.70, 6, (20, 160) if x > 0 else (-160, -20), .62, .20, .18), (.42, 6, (20, 160) if x > 0 else (-160, -20), .75, .21, .22)], BEAVER, (.05 * x, .30, -1), 17, most=1.5, soft=.45)


YETI = (92, 128, 216), (198, 218, 252), (254, 255, 255)
OWN["FrostYeti"] = dict(wide=1, smooth="Body")
T.KEEP["FrostYeti"] = ("ForeL", "ForeR")                    # drawn tighter, the fur cut through its shackles and the lock lost its keyhole


@fix
def FrostYeti(a):
    """its coat had been pale strips in one tone: rounds of hard wedges, ice blue at the root and white at the tip, from the brow to the tail"""
    arms = {"L": ((1.85, -.40, 4.75), (2.85, .10, 3.60), (2.72, -.85, 2.22)), "R": ((-1.85, -.40, 4.75), (-3.05, -.35, 3.75), (-3.10, -2.05, 4.55))}
    body = Coat(a, ["Body"], [(0, -1.0, 5.50), (0, -.70, 4.90), (0, -.20, 4.05), (0, .36, 3.14), (0, .72, 2.50), (0, 1.02, 1.60)], most=2.6)
    way = lambda u, g, t: (np.sin(g) * .12, .45, -1)                                                          # noqa: E731
    fur(a, "Body", body, [(.80, 11, 150, 1.30, .30, .30), (.64, 11, 122, 1.60, .32, .34), (.46, 11, 112, 1.80, .33, .36), (.28, 11, 108, 1.85, .33, .38), (.10, 10, 104, 1.70, .31, .36), (-.02, 8, 90, 1.40, .29, .32)], YETI, way, 5)
    fur(a, "Body", body, [(.72, 7, (128, 232), .95, .22, .22)], YETI, (0, -.05, -1), 9)              # a girdle of fur over the hips in front
    fur(a, "Body", body, [(.09, 8, (120, 240), .66, .24, .26), (.0, 9, (108, 252), .80, .25, .34)], YETI, (0, -.12, -1), 10)            # a collar that parts the blue face from the blue breast
    for tag, (s, e, w) in arms.items():
        s, e, w = A(s), A(e), A(w)
        u, d = unit(e - s), unit(w - e)
        sleeve(a, "Arm" + tag, [s - u * .60, s, e, e + u * .4], [(.60, 8, 180, 1.20, .28, .26), (.34, 8, 180, 1.45, .30, .34), (.08, 8, 180, 1.45, .30, .32)], YETI, u + (0, .10, -.30), 11, up=(0, 1, 0), most=1.6)
        sleeve(a, "Fore" + tag, [e - d * .4, e, w - d * .10], [(.48, 9, 180, .80, .24, .22), (.18, 9, 180, 1.10, .26, .32)], YETI, d + (0, .05, -.25), 13, up=(0, .4, 1), most=1.4)
        for i in range(4):                                  # a beard at the elbow
            g = A(((i - .6) * (.40 if s[0] > 0 else -.34), .80 - .16 * i, 0))
            tuft(a, "Fore" + tag, [e + g * .45], [g * .5 + (0, 0, -.10), g * .75 + (0, 0, -.85)], g + (0, 0, .4), .20, YETI, 31 + i)
    for tag, x, dy in (("L", 1, -.30), ("R", -1, .25)):
        sleeve(a, "Leg" + tag, [(.82 * x, .68, 2.20), (1.0 * x, .30 + dy * .6, 1.40), (1.05 * x, .34 + dy, .75)], [(.74, 9, 180, .62, .24, .16), (.46, 9, 180, .85, .27, .22), (.12, 9, 180, 1.0, .27, .26)], YETI, (.04 * x, .02, -1), 17, most=1.3)
    sleeve(a, "Tail", [(0, 1.42, 2.28), (0, 1.86, 2.20), (0, 2.16, 1.90)], [(.75, 7, 180, .70, .15, .20), (.40, 7, 180, .85, .16, .24), (.05, 7, 180, .80, .16, .24)], YETI, (0, .8, -.5), 19, most=.6, up=(0, 0, 1))
    # the hair of the head: from the brow back over the crown, down the nape; whiskers that spread to the shoulders; the beard
    f = a.b.head
    crown = Coat(a, ["Head"], [f.at(q) for q in ((0, -.75, .10), (0, -.30, .10), (0, .20, .08), (0, .48, -.02))], most=1.35)
    fur(a, "Head", crown, [(.90, 8, 92, 1.10, .20, .28), (.66, 8, 70, 1.15, .20, .30), (.44, 7, 54, 1.10, .19, .32), (.26, 6, 44, .95, .17, .36)], YETI, (0, 1, .10), 21)
    fringe(a, "Head", f.at((0, .16, .06)), f.R, .50 * f.k, [*np.arange(-62, 30, 15), *np.arange(150, 243, 15)], .74 * f.k, .10 * f.k, .135 * f.k, YETI, -1.0, 7)
    fringe(a, "Head", f.at((0, .06, .02)), f.R, .48 * f.k, [*np.arange(-56, 24, 15), *np.arange(156, 237, 15)], .52 * f.k, .02 * f.k, .115 * f.k, YETI, -1.0, 8)
    for s in (1, -1):
        for i, (y, z, long) in enumerate(((.08, .30, .86), (.0, .14, .96), (-.12, .22, .78), (-.14, .02, .90), (.06, -.10, .92), (-.10, -.20, .80), (.02, -.34, .74))):
            tuft(a, "Head", [f.at((.56 * s, y, z))], [f.R @ A(.24 * s, -.04, -.06) * f.k, f.R @ A(.36 * s, -.02, -.42 * long) * f.k, f.R @ A(.34 * s, .04, -long) * f.k], f.R @ A(s, -.8, .2), .125 * f.k, YETI, 41 + i)
    j = a.b.jaw
    for y, z, n, long in ((-.66, -.58, 5, .62), (-.94, -.56, 6, .72)):
        for i in range(n):
            x = (i - (n - 1) / 2) * .14
            q = long * (1 - .9 * abs(x))
            tuft(a, "Jaw", [j.at((x, y + .3 * x * x, z + .06))], [(x * .2, -.04, -q * .55 * j.k), (0, .06, -q * j.k)], (.5 * x, -1, 0), .075 * j.k, YETI, 81 + i)


HARE = (132, 146, 214), (226, 232, 254), (255, 255, 255)
STEEL, GILT = ((20, 30, 96), (44, 84, 214), (112, 176, 255)), (244, 178, 44)
OWN["MoonRabbit"] = dict(smooth="Body|Leg|Shin|Arm|Fore|Tail", wide=1)


@fix
def MoonRabbit(a):
    """its armour was a jumble: shoulder plates that cut through each other, a golden beam under the chin, skirt and greaves half sunk in the legs; its hair thin"""
    for tag, x in (("L", 1), ("R", -1)):
        a.drop("Arm" + tag)                                 # new shoulders in one piece of work
        pauldron(a, "Arm" + tag, (1.52 * x, -.10, 4.72), (x, 0, -.10), (.98, 1.14, 1.02), STEEL, GILT, studs=3)
    a.drop("Body", (-1.2, -1.2, 5.0), (1.2, -.2, 5.3))
    legs = ["Body", "LegL", "LegR"]
    for lo, hi in (((.6, -1.6, 2), (1.5, -.7, 3.2)), ((-1.5, -1.6, 2), (-.6, -.7, 3.2)), ((1.5, -.4, 2), (2, .6, 3.2)), ((-2, -.4, 2), (-1.5, .6, 3.2)), ((.4, .7, 2), (1.2, 1.4, 3.2)), ((-1.4, .7, 2), (-.5, 1.6, 3.2))):
        T.wrap(a, "Body", lo, hi, on=legs, gap=.04)
    for tag in "LR":                                        # the greaves follow the shin
        T.wrap(a, "Shin" + tag, (-3, -3, .72), (3, 3, 3), out=(0, -.86, -.50), down=(0, .50, -.86), on=["Shin" + tag], gap=.03)
    p = a.parts["Head"]                                     # the face as light as the coat
    for j in range(len(p.faces)):
        if isinstance(p.uvs[j], (list, tuple)) and np.mean(p.cols[j]) > 120:
            p.cols[j] = np.clip(np.asarray(p.cols[j], float) * 1.13, 0, 255)
    f = a.b.head
    body = Coat(a, ["Body"], [(0, -.34, 5.36), (0, -.20, 4.80), (0, -.06, 4.20), (0, .06, 3.40)], most=1.9)
    fur(a, "Body", body, [(.13, 16, 180, .78, .19, .34), (-.02, 17, 180, .92, .20, .44)], HARE, lambda u, g, t: (np.sin(g) * .5, np.cos(g) * .3, -1), 5, skip=lambda u, g: abs(g) > 134)
    fur(a, "Body", body, [(-.02, 7, (128, 232), .50, .16, .26)], HARE, (0, -.2, -1), 6)
    puff(a, "Tail", A(0, 1.16, 3.26), (0, .8, .6), .30, .62, .19, ((190, 200, 240), (238, 242, 255), (255, 255, 255)), 30, light=1.16)
    crown = Coat(a, ["Head"], [f.at(q) for q in ((0, -.75, .15), (0, -.30, .15), (0, .20, .12), (0, .55, .0))], most=1.3)
    fur(a, "Head", crown, [(.92, 11, 150, .80, .17, .26), (.72, 9, (40, 150), .75, .16, .24), (.72, 9, (-150, -40), .75, .16, .24)], HARE, (0, 1, -.35), 21)
    for tag, (h, k, c) in dict(L=((.66, .12, 2.72), (1.08, -.856, 1.98), (1.12, .14, 1.12)), R=((-.66, .12, 2.72), (-1.08, -.20, 1.98), (-1.12, .96, 1.12))).items():
        x = 1 if tag == "L" else -1
        c = A(c)
        tuft(a, "Shin" + tag, [c + (dx, .22, dz) for dx, dz in ((-.18, .16), (0, .26), (.18, .16), (-.09, -.04), (.09, -.04))], [(0, .30, -.02), (0, .62, -.02)], (0, .3, 1), .14, HARE, 15)
    for tag, (s, e, w) in dict(L=((1.46, -.12, 4.80), (2.42, .26, 3.92), (2.10, -1.14, 3.84)), R=((-1.46, -.12, 4.80), (-2.56, .30, 4.02), (-3.02, -.42, 2.96))).items():
        e, d = A(e), unit(A(e) - A(w))
        tuft(a, "Fore" + tag, [e + q for q in A([(0, 0, .22), (.14, 0, .06), (-.14, 0, .06), (0, 0, -.12)])], [d * .40 + (0, .05, -.05), d * .82 + (0, .05, -.18)], (0, .1, 1), .17, HARE, 17)


OTTER = (10, 52, 140), (30, 128, 226), (126, 214, 255)
OTTER_PALE = (206, 176, 148), (252, 240, 214), (255, 255, 248)
OWN["PlanetOtter"] = dict(wide=1, smooth="Body|Leg|Arm|Ear")


@fix
def PlanetOtter(a):
    """whiskers like white boards, crumbs of a bib, arms of planks, a bare back: fine whiskers, a full bib, hard wedges on cheeks, crown, flanks, thighs and arms"""
    f = a.b.head
    for s in (1, -1):
        for i, (z, rise, fall) in enumerate(((.02, .16, .06), (-.07, .02, -.10), (-.16, -.12, -.26))):
            p = [f.at(q) for q in ((.40 * s, -.94, z), (.76 * s, -.92, z + rise), (1.10 * s, -.72, z + rise * .8 + fall * .4), (1.36 * s, -.42, z + fall))]
            add(a, "HeadFace", tube(p, [.038, .034, .024, .006], (255, 252, 244), (0, 0, 1), 5, 7))
    tree = T.tree(a, ["Head"])                               # its mouth: a small smile under the nose
    on = lambda x, z: A(tuple(tree.ray_cast(Vector(f.at((x, -2.5, z))), Vector(f.R @ A(0, 1, 0)))[0])) + f.R @ A(0, -.012, 0)     # noqa: E731
    dark = (24, 22, 48)
    for s in (1, -1):
        add(a, "Head", tube([on(.0, -.155), on(.10 * s, -.205), on(.21 * s, -.21), on(.31 * s, -.16), on(.37 * s, -.09)], [.030, .034, .034, .030, .012], dark, f.R @ A(0, -1, 0), 6, 9))
    add(a, "Head", tube([on(0, -.02), on(0, -.09), on(0, -.16)], [.026] * 3, dark, f.R @ A(0, -1, 0), 6, 4))
    crown = Coat(a, ["Head"], [f.at(q) for q in ((0, -.70, .05), (0, -.30, .05), (0, .20, .05), (0, .55, -.05))], most=1.35)
    fur(a, "Head", crown, [(.92, 11, 150, .55, .16, .16), (.72, 9, 76, .62, .16, .18), (.54, 8, 52, .62, .15, .18), (.38, 6, 40, .55, .14, .18)], OTTER, (0, .8, -.8), 21)
    for s in (1, -1):
        for i, (y, z, long) in enumerate(((.0, .10, .62), (-.06, -.04, .70), (.06, -.12, .72), (-.04, -.22, .66), (.06, -.32, .58))):
            tuft(a, "Head", [f.at((.60 * s, y, z))], [f.R @ A(.18 * s, .10, -.08) * f.k, f.R @ A(.28 * s, .30 * long, -.34 * long) * f.k, f.R @ A(.24 * s, .46 * long, -.74 * long) * f.k], f.R @ A(s, -.4, .2), .11 * f.k, OTTER, 41 + i)
    body = Coat(a, ["Body"], [(0, -.98, 5.72), (0, -.60, 5.0), (0, -.30, 4.0), (0, .08, 3.02), (0, .56, 2.16), (0, 1.16, 1.60)], most=1.6)
    fur(a, "Body", body, [(.17, 7, (128, 232), .72, .18, .22), (.10, 7, (124, 236), .72, .17, .24), (.04, 7, (122, 238), .62, .16, .24)], OTTER_PALE, (0, -.06, -1), 8)
    for lo, hi in (((-.7, -2.2, 3.3), (.7, -1, 4.0)),):
        seat(a, "Body", lo, hi, (0, -1, .1), .04)
    for tag, s, dy in (("L", 1, -.14), ("R", -1, .14)):   # the bronze rings had missed the ankle
        a.drop("Leg" + tag, (-3, -3, .3), (3, 3, .95))
        cuff(a, "Leg" + tag, [(1.11 * s, .50 + dy, 1.02), (1.12 * s, .86 + dy, .70), (1.13 * s, 1.02 + dy, .52)], .30, .72, (120, 92, 70), (232, 200, 140), .05, up=(0, .6, 1), most=.7)
    side = lambda u, g: abs(g) < 24                                                                             # noqa: E731      the plates of the back stay free
    fur(a, "Body", body, [(.92, 10, 104, .85, .20, .20), (.80, 12, 112, .95, .20, .24), (.46, 12, 118, .95, .19, .22), (.34, 12, 118, .95, .19, .24), (.22, 12, 116, .95, .19, .26), (.11, 11, 112, .85, .18, .24)], OTTER, (0, .55, -1), 5, skip=side)
    for tag, s, dy in (("L", 1, -.14), ("R", -1, .14)):
        sleeve(a, "Arm" + tag, [(.50 * s, -.34, 4.30), (.84 * s, -.42, 4.30), (1.42 * s, -.62, 4.06), (1.40 * s, -1.0, 4.20)], [(.62, 8, 180, .62, .15, .18), (.40, 9, 180, .72, .16, .22)], OTTER, (.30 * s, .1, -.9), 11, up=(0, 0, 1), most=.9)
        sleeve(a, "Leg" + tag, [(.66 * s, 1.10, 2.30), (.86 * s, .92, 1.80), (1.05 * s, .60 + dy, 1.20)], [(.62, 5, (0, 64) if s > 0 else (-64, 0), .60, .16, .18), (.30, 5, (0, 60) if s > 0 else (-60, 0), .66, .16, .20)], OTTER, (.1 * s, .5, -1), 17, most=1.2)


OWN["RingletSeal"] = dict(smooth=".", wide=1)


@fix
def RingletSeal(a):
    """eyes in boxes on stalks, the rings that give it its name lost as crumbs in the skin: a smooth head of one tone with sockets, full whisker pads, pale rings on the dark coat"""
    a.drop("Body", (1.1, -.3, 1), (1.7, 2.6, 2.4))
    a.drop("Body", (-1.7, -.3, 1), (-1.0, 2.6, 2.4))
    f = a.b.head
    k, cream, dark = f.k, (240, 216, 172), (96, 56, 56)
    flat = lambda q: {**q, "smooth": False}                                                                     # noqa: E731
    front = round_eye(A(.50, -.62, .26), unit(A(.52, -.85, .08)), .76, .46)
    smoothhead(a, f, [(*front, cream, 24, 14), ((0, -.02, .02), (.76, .62, .50), cream, 20, 12), *[((.42 * s, -.30, -.20), (.36, .46, .32), cream, 14, 9) for s in (1, -1)]], cream)
    for s in (1, -1):
        add(a, "Head", flat(ball(f.at((.29 * s, -1.26, -.15)), A(.41, .44, .35) * k, cream, 12, 8, f.R)))
    add(a, "Head", flat(ball(f.at((0, -1.02, .02)), A(.40, .50, .24) * k, cream, 12, 7, f.R)), flat(ball(f.at((0, -1.16, -.44)), A(.32, .36, .17) * k, cream, 10, 6, f.R)))
    add(a, "Head", flat(ball(f.at((0, -1.60, .15)), A(.24, .19, .16) * k, dark, 10, 7, f.R)))
    for s in (1, -1):
        add(a, "Head", ball(f.at((.095 * s, -1.765, .14)), A(.050, .035, .045) * k, (26, 14, 20), 8, 5, f.R))
    tree = T.tree(a, ["Head"])
    for s in (1, -1):
        for x, z in ((.20, -.05), (.38, -.02), (.54, -.10), (.26, -.21), (.46, -.25)):
            h = tree.ray_cast(Vector(f.at((x * s, -3.0, z))), Vector(f.R @ A(0, 1, 0)))
            if h[0] is not None:
                add(a, "Head", ball(A(tuple(h[0])), A(.036, .022, .036) * k, dark, 7, 5, f.R))
        for (y, z), r in (((-.10, 2.75), .30), ((.62, 2.36), .23), ((.45, 1.62), .33), ((1.30, 1.86), .27), ((1.55, 1.20), .22), ((2.10, 1.50), .18), ((-.62, 3.45), .20), ((2.45, .98), .15)):
            ringmark(a, "Body", (3.4 * s, y, z + .5), (-s, 0, -.18), r, .055, (250, 214, 160))


SQUIRREL = (120, 28, 14), (228, 88, 26), (255, 176, 84)
SQUIRREL_PALE = (222, 178, 130), (255, 240, 208), (255, 254, 242)
OWN["RunetailSquirrel"] = dict(smooth="Body|Leg|Neck", wide=1)


@fix
def RunetailSquirrel(a):
    """a small body of planks under a huge tail with green splashes: the tail is smaller, the body has muscles, a ruff, a white breast and fur on the haunches"""
    SQUIRREL = coatof(a, "Body", .36, .66)
    neck = Coat(a, ["Neck", "Body"], [(0, -2.98, 3.62), (0, -2.40, 3.24), (0, -1.85, 2.80)], up=(0, 0, 1), most=1.3)
    fur(a, "Neck", neck, [(.10, 10, 112, .85, .19, .30)], SQUIRREL, (0, .9, -.5), 5, soft=.4)
    body = Coat(a, ["Body"], [(0, -1.92, 2.76), (0, -.80, 2.62), (0, .48, 3.04), (0, 1.72, 3.24), (0, 2.20, 3.10)], most=1.6)
    fur(a, "Body", body, [(.32, 12, 116, .85, .20, .20), (.20, 12, 122, .95, .21, .26), (.07, 12, 126, 1.0, .21, .30)], SQUIRREL, (0, .85, -.7), 6, soft=.4)
    chest = Coat(a, ["Body", "Neck"], [(0, -1.45, 3.35), (0, -1.35, 2.6), (0, -1.10, 1.80)], up=(0, 1, 0), most=1.3)
    fur(a, "Body", chest, [(.52, 5, (148, 212), .62, .18, .18), (.32, 6, (136, 224), .74, .18, .22), (.12, 7, (126, 234), .80, .18, .26)], SQUIRREL_PALE, (0, .04, -1), 8)
    fur(a, "Body", body, [(.94, 9, 120, .70, .19, .24), (.80, 9, 100, .75, .19, .20)], SQUIRREL, (0, .85, -.7), 9, soft=.4)
    for tag, x, h, k in (("HL", 1, (.78, 1.60, 2.95), (1.20, .75, 1.85)), ("HR", -1, (-.78, 1.60, 2.95), (-1.20, 1.30, 1.75))):
        h, k = A(h), A(k)
        sleeve(a, "Leg" + tag, [h + (0, .1, .7), h + (0, .25, 0), k + (0, .5, 0)], [(.62, 6, 74, .72, .19, .20), (.38, 6, 76, .80, .20, .24), (.14, 5, 66, .80, .20, .24)], SQUIRREL, (.05 * x, .5, -1), 13, most=1.6)
    for tag, x, e in (("FL", 1, (1.16, -1.55, 1.55)), ("FR", -1, (-1.16, -.55, 1.52))):
        e = A(e)
        tuft(a, "Leg" + tag, [e + q for q in A([(0, .16, .30), (.14, .14, .12), (-.14, .14, .12), (0, .16, -.06)])], [(0, .30, -.10), (0, .56, -.38)], (0, 1, .4), .14, SQUIRREL, 17)


KOALA = (62, 42, 140), (128, 100, 218), (206, 190, 255)
KOALA_PALE = (176, 164, 226), (234, 230, 252), (255, 253, 255)
OWN["SlumberKoala"] = dict(wide=1)


@fix
def SlumberKoala(a):
    """its fur had been soft leaves in one lilac, the ears wider than the face: a cape of hard wedges, dark at the root, a white bib, tufts in the ears"""
    down = (0, .16, -1)
    body = Coat(a, ["Body"], [(0, -.34, 4.80), (0, -.10, 4.20), (0, .14, 3.40), (0, .36, 2.60), (0, .50, 1.60)], most=2.4)
    fur(a, "Body", body, [(.72, 13, 122, 1.45, .23, .30), (.54, 13, 118, 1.55, .24, .32), (.36, 13, 114, 1.60, .24, .34), (.18, 12, 110, 1.60, .24, .34), (.02, 11, 104, 1.45, .22, .30), (-.10, 8, 80, 1.10, .22, .26)], KOALA, down, 5)
    fur(a, "Body", body, [(.34, 6, (138, 222), 1.00, .20, .20), (.20, 7, (128, 232), 1.10, .20, .24), (.06, 8, (118, 242), 1.10, .19, .26)], KOALA_PALE, (0, -.10, -1), 8)
    for tag, s, e, w in (("L", (1.78, -.06, 4.12), (2.34, .30, 2.95), (2.42, -.62, 1.92)), ("R", (-1.78, -.06, 4.12), (-2.36, -.02, 3.10), (-2.12, -1.50, 2.86))):
        s, e, w = A(s), A(e), A(w)
        u, d = unit(e - s), unit(w - e)
        sleeve(a, "Arm" + tag, [s - u * .55, s, e, e + u * .3], [(.55, 9, 180, 1.10, .20, .24), (.32, 9, 180, 1.20, .21, .28), (.10, 9, 180, 1.20, .22, .28), (-.06, 7, 180, 1.0, .22, .22)], KOALA, u + (0, 0, -.35), 11, up=(0, 1, 0))
        sleeve(a, "Fore" + tag, [e - d * .3, e, w], [(.48, 9, 180, .85, .18, .22), (.22, 9, 180, 1.05, .19, .28)], KOALA, d + (0, 0, -.30), 13, up=(0, .3, 1), most=1.2)
    for tag, x, y in (("L", 1, -.18), ("R", -1, .16)):
        sleeve(a, "Leg" + tag, [(.76 * x, .34, 2.10), (.96 * x, .12 + y * .5, 1.50), (1.10 * x, -.02 + y, 1.0)], [(.62, 9, 180, .60, .17, .16), (.35, 9, 180, .72, .18, .20), (.10, 8, 180, .80, .18, .20)], KOALA, (.05 * x, -.05, -1), 17, most=1.1)
    f = a.b.head                                            # the ears: a fringe round the rim, white tufts out of the bowl
    for s, n in ((1, "EarL"), (-1, "EarR")):
        o, R = f.at(A(1.12 * s, .06, .40)), f.R @ np.diag((s, 1.0, 1.0))
        fringe(a, n, o, R, .46 * f.k, np.linspace(120, -112, 13), .44 * f.k, .06 * f.k, .12 * f.k, KOALA, -1.0, 7)
        fringe(a, n, o + R @ A(0, .10 * f.k, 0), R, .42 * f.k, np.linspace(126, -118, 13), .46 * f.k, .10 * f.k, .13 * f.k, KOALA, 1.0, 8)
        for i, (x, z, long) in enumerate(((.90, .60, .46), (1.02, .50, .56), (.94, .36, .52), (1.12, .34, .44))):
            tuft(a, n, [f.at((x * s, -.10 - .02 * i, z))], [f.R @ A(.10 * s, -.06, -.16) * f.k, f.R @ A(.20 * s, -.04, -long) * f.k], f.R @ A(.2 * s, -1, .1), .10 * f.k, KOALA_PALE, 61 + i, light=1.1)
    # the face stands out: lighter round the eyes and on the cheeks, a full muzzle and a chin nearly white, a mouth that one sees
    for s in (1, -1):
        stripe(a, "Head", [f.at(q * A(s, 1, 1)) for q in ((.20, -.92, .30), (.42, -.84, .30), (.60, -.66, .12), (.60, -.60, -.12), (.42, -.78, -.16))], .20 * f.k, (178, 160, 244), 125)
        add(a, "Head", {**ball(f.at((.47 * s, -.36, -.12)), A(.29, .46, .30) * f.k, (150, 130, 238), 16, 10, f.R), "smooth": False})                # a calm cheek over the crumbs of the steps
        add(a, "Head", {**ball(f.at((.27 * s, -.86, -.16)), A(.29, .27, .21) * f.k, (238, 234, 252), 14, 9, f.R), "smooth": False})
    add(a, "Jaw", {**ball(f.at((0, -.74, -.43)), A(.33, .34, .17) * f.k, (238, 234, 252), 14, 8, f.R), "smooth": False})
    on = onskin(a, f)
    for s in (1, -1):
        add(a, "Head", tube([on(.02 * s, -.24), on(.14 * s, -.30), on(.28 * s, -.31), on(.42 * s, -.25), on(.50 * s, -.17)], [.034, .042, .042, .036, .014], (38, 26, 88), f.R @ A(0, -1, 0), 6, 9))
    # over the crown back to the nape, a forelock that parts in the middle, cheeks that frame the face and leave it free
    crown = Coat(a, ["Head"], [f.at(q) for q in ((0, -.75, .10), (0, -.30, .10), (0, .20, .08), (0, .48, -.02))], most=1.6)
    fur(a, "Head", crown, [(.86, 9, 100, .95, .20, .26), (.62, 9, 96, .95, .20, .24), (.40, 7, 66, .90, .19, .24)], KOALA, (0, .7, -.7), 21, skip=lambda u, g: abs(g) > 44 and u < .7)
    for s in (1, -1):
        tuft(a, "Head", [f.at((x * s, -.16 + .2 * x, .48)) for x in (.06, .20, .34)], [f.R @ A(.12 * s, -.06, .15) * f.k, f.R @ A(.32 * s, -.12, .16) * f.k, f.R @ A(.52 * s, -.10, .0) * f.k], f.R @ A(.2 * s, -.4, 1), .105 * f.k, ((104, 78, 200), (150, 124, 234), (214, 200, 255)), 25)
    for s in (1, -1):
        for i, (y, z, long) in enumerate(((.10, .10, .56), (.04, -.06, .66), (.12, -.12, .74), (.04, -.26, .66), (.14, -.30, .70))):
            tuft(a, "Head", [f.at((.60 * s, y, z))], [f.R @ A(.26 * s, .02, -.12) * f.k * long / .7, f.R @ A(.44 * s, .06, -long * .92) * f.k], f.R @ A(s, -.7, .2), .115 * f.k, KOALA_PALE, 71 + i)


HAMSTER = (150, 46, 14), (244, 116, 26), (255, 184, 88)
HAMSTER_PALE = (214, 164, 112), (255, 238, 204), (255, 253, 242)
OWN["StarHamster"] = dict(wide=1, smooth="Body|Leg|Arm|Fore|Tail|Head|Jaw")


@fix
def StarHamster(a):
    """its raised fist hid the face, the hair was flat leaves, suit and arms rows of planks: the fist is held before the hip, hard wedges on cheeks, crown, arms and under the belt"""
    bend(a, "ForeR", (66, 0, -10))
    f = a.b.head
    fur_, cream, mask, nose = A(240, 118, 34), A(255, 236, 204), A(104, 44, 32), (120, 54, 58)

    def tint(q):                                            # a pale blaze between the eyes, pale from the lip down
        x, y, z = abs(q[0]), q[1], q[2]
        if y < -.30 and x < .125 - .10 * (z - .1) and z > -.05 or z < -.16 and y < .25:
            return cream
        return fur_
    front = round_eye(A(.45, -.74, .24), unit(A(.42, -.90, .06)), .76, .60)
    smoothhead(a, f, [(*front, tint, 28, 18), ((0, .02, .10), (.80, .62, .60), tint, 20, 12),                     # skull; the pouches of a hamster; a small muzzle, the palate behind it
                      *[((.52 * s, -.44, -.21), (.38, .43, .33), cream, 14, 9) for s in (1, -1)], *[((.15 * s, -.86, -.10), (.21, .20, .16), cream, 12, 8) for s in (1, -1)], ((0, -.52, -.28), (.34, .34, .10), (150, 38, 58), 10, 6)], mask)
    add(a, "Head", {**ball(f.at((0, -1.05, .035)), A(.095, .070, .070) * f.k, nose, 10, 6, f.R), "smooth": False})
    for s in (1, -1):
        add(a, "Head", ball(f.at((.036 * s, -1.115, .030)), A(.018, .012, .018) * f.k, (40, 16, 22), 6, 4, f.R))
        x0, x1 = .008 * s, .098 * s                         # the two front teeth, the right one broken
        low = -.50 if s > 0 else -.42
        q = [[f.at((x, y, z)) for x, y in ((x0, -.99), (x1, -.965), (x1, -.90), (x0, -.90))] for z in (-.18, low)]
        add(a, "HeadFace", sheet(q, np.tile(A(252, 246, 226), (2, 4, 1)), False))
        on = onskin(a, f)
        add(a, "Head", tube([on(x * s, z, .03) for x, z in ((.14, .40), (.30, .455), (.46, .51), (.57, .53))], [(.030 * f.k, .030 * f.k), (.062 * f.k, .045 * f.k), (.056 * f.k, .042 * f.k), (.018 * f.k, .018 * f.k)], (188, 72, 22), f.R @ A(0, -1, .3), 6, 8, False))
        add(a, "Head", tube([on(0, -.10, .006), on(.07 * s, -.165, .006), on(.16 * s, -.175, .006), on(.25 * s, -.13, .006)], [.020, .026, .026, .010], (66, 24, 32), f.R @ A(0, -1, 0), 6, 8))
        n = "EarL" if s > 0 else "EarR"                     # small round ears, the right one torn
        R, c = f.R @ np.diag((s, 1.0, 1.0)) @ turn(-8, 0, -22), f.at((.60 * s, .0, .60))
        torn = A([1, 1, 1, .62, .95, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]) if s < 0 else np.ones(16)
        disc(a, n, c, R, .27 * f.k * torn, .055 * f.k, (232, 104, 30))
        disc(a, n, c + R @ A(0, -.045 * f.k, -.01), R, .18 * f.k * np.minimum(torn * 1.05, 1), .020 * f.k, (244, 168, 148))
    a.b.emit["Mouth"] = Vector(f.at((0, -1.10, -.18)))
    crown = Coat(a, ["Head"], [f.at(q) for q in ((0, -.70, .05), (0, -.30, .05), (0, .20, .05), (0, .55, -.05))], most=1.35)
    fur(a, "Head", crown, [(.96, 9, 84, .80, .18, .22), (.74, 8, 60, .80, .18, .24), (.52, 7, 40, .74, .17, .26)], HAMSTER, (0, 1, .05), 21)
    for s in (1, -1):                                       # the pouches end in pale fur
        for i, (y, z, long) in enumerate(((.02, .16, .66), (-.02, .02, .78), (.10, -.06, .74), (-.04, -.16, .82), (.10, -.24, .72), (.0, -.34, .64))):
            tuft(a, "Head", [f.at((.70 * s, y + .02, z - .10))], [f.R @ A(.20 * s, .16, -.04) * f.k, f.R @ A(.28 * s, .38 * long, -.14) * f.k, f.R @ A(.28 * s, .66 * long, -.32 * long) * f.k], f.R @ A(s, -.5, .25), .125 * f.k, HAMSTER_PALE, 41 + i)
    body = Coat(a, ["Body"], [(0, -.20, 4.4), (0, .10, 3.2), (0, .30, 2.2), (0, .36, 1.55)], most=1.8)
    fur(a, "Body", body, [(.80, 15, 180, .72, .19, .20), (.72, 14, 180, .82, .19, .26)], HAMSTER, (0, .05, -1), 7)
    for tag, (s, e, w) in dict(L=((1.60, -.14, 4.42), (2.30, .30, 3.20), (2.16, -.50, 2.18)), R=((-1.60, -.14, 4.42), (-2.62, -.02, 3.88), (-2.58, -.86, 4.72))).items():
        s, e, w = A(s), A(e), A(w)
        if tag == "R":
            w = turn(66, 0, -10) @ (w - e) + e
        u, d = unit(e - s), unit(w - e)
        sleeve(a, "Arm" + tag, [s, s * .5 + e * .5, e, e + u * .3], [(.52, 9, 180, .62, .17, .18), (.36, 9, 180, .72, .18, .22)], HAMSTER, u + (0, .05, -.15), 11, up=(0, 1, 0), most=1.1)
        sleeve(a, "Fore" + tag, [e - d * .3, e, w], [(.30, 9, 180, .62, .17, .20), (.08, 9, 180, .78, .18, .26)], HAMSTER, d + (0, .05, -.12), 13, up=(0, .4, 1), most=1.0)
        tuft(a, "Fore" + tag, [e - d * .10 + q for q in A([(.16, .10, 0), (-.16, .10, 0), (0, .16, .10), (0, .10, -.14)])], [-d * .30 + (0, .10, -.12), -d * .52 + (0, .16, -.42)], (0, 1, .4), .16, HAMSTER, 15)
    for tag, x, dy in (("L", 1, -.20), ("R", -1, .16)):
        sleeve(a, "Leg" + tag, [(.66 * x, .24, 2.34), (.80 * x, .16, 1.92), (.98 * x, -.02 + dy, 1.20)], [(.60, 9, 180, .55, .17, .16), (.30, 9, 180, .70, .18, .20)], HAMSTER, (.05 * x, -.05, -1), 17, most=1.1)
    sleeve(a, "Tail", [(0, 1.0, 1.98), (0, 1.46, 1.72), (0, 1.90, 1.82)], [(.80, 7, 180, .55, .15, .22), (.45, 8, 180, .75, .16, .28), (.05, 8, 180, .75, .16, .26)], HAMSTER, (0, 1, .10), 19, most=.6, up=(0, 0, 1))


ROO = (14, 112, 142), (52, 214, 206), (190, 255, 240)
ROO_PALE = (226, 196, 168), (255, 244, 220), (255, 255, 250)
OWN["StarhopKangaroo"] = dict(smooth="Body|Leg|Shin|Arm|Fore|Tail", wide=1)


@fix
def StarhopKangaroo(a):
    """the gloves with their flames hid face and breast, the body was a wall of planks: the guard is held lower and wider, a breast of wool, a mane down the neck"""
    bend(a, "ForeL", (4, 0, 34))
    bend(a, "ForeR", (44, 0, -24))
    for tag, x in (("L", 1), ("R", -1)):                   # new shoulders in one piece of work, the stones of light on them
        a.drop("Arm" + tag, (-3, -3, 5), (3, 3, 7.45))
        c = A(1.86 * x, -.18, 6.78)
        pauldron(a, "Arm" + tag, c, (x, 0, .05), (1.10, 1.16, 1.12), ((44, 26, 104), (98, 58, 208), (156, 112, 255)), (246, 184, 52), ((-18, 40), (32, 68), (60, 94)))
        for n in ("Arm" + tag, "Arm" + tag + "Glow"):
            if n in a.parts and a.pick(n, (-4, -.6, 7.2), (4, .1, 7.9)):
                a.move(n, (-4, -.6, 7.2), (4, .1, 7.9), (.26 * x, .06, .06))
    f = a.b.head
    body = Coat(a, ["Body"], [(0, -1.10, 8.35), (0, -.75, 7.75), (0, -.35, 7.05), (0, -.15, 6.30), (0, .15, 5.35), (0, .55, 4.35)], most=2.6)
    fur(a, "Body", body, [(.40, 6, (146, 214), 1.15, .26, .24), (.30, 8, (134, 226), 1.25, .27, .32), (.20, 9, (124, 236), 1.25, .27, .38), (.10, 9, (116, 244), 1.15, .26, .40)], ROO_PALE, (0, -.06, -1), 8)
    fur(a, "Body", body, [(.62, 9, 66, 1.35, .29, .32), (.48, 10, 74, 1.55, .30, .38), (.34, 11, 86, 1.60, .30, .40), (.20, 10, 84, 1.50, .29, .38), (.07, 8, 70, 1.30, .27, .34)], ROO, (0, .42, -1), 5)
    crown = Coat(a, ["Head"], [f.at(q) for q in ((0, -.70, .15), (0, -.30, .15), (0, .20, .12), (0, .55, .0))], most=1.3)
    fur(a, "Head", crown, [(.98, 10, 118, 1.05, .22, .30)], ROO, (0, .8, -.6), 21)
    for n in ("Tail", "Tail2"):                             # the skin of the tail had come through its bands
        p = a.parts[n]
        for ids, mid, lo, hi, col in a.pieces(n):
            if len(ids) == 16:
                for i in {i for j in ids for i in p.faces[j]}:
                    p.verts[i][:] = mid + (A(tuple(p.verts[i])) - mid) * 1.05 + (0, 0, .05)
    for tag, (k, c) in dict(L=((1.72, -.95, 2.75), (1.46, 1.35, 1.32)), R=((-1.72, -.65, 2.70), (-1.46, 1.75, 1.32))).items():
        x, c = 1 if tag == "L" else -1, A(c)
        sleeve(a, "Leg" + tag, [(1.45 * x, .75, 4.75), (1.62 * x, .90, 3.60), (1.62 * x, 1.05, 2.50)], [(.66, 6, 72, .95, .24, .22), (.44, 7, 78, 1.05, .25, .28), (.22, 6, 70, 1.05, .25, .26)], ROO, (0, .5, -1), 13, most=2.0)
        tuft(a, "Shin" + tag, [c + (dx, .30, dz) for dx, dz in ((-.24, .16), (0, .30), (.24, .16), (-.12, -.10), (.12, -.10))], [(0, .42, .02), (0, .92, .06)], (0, .3, 1), .19, ROO, 15)


OWN["StaticHedgehog"] = dict(smooth="Body|Leg", wide=1)
QUILLS = (40, 32, 100), (112, 96, 222), (255, 200, 50)


@fix
def StaticHedgehog(a):
    """forty thick carrots with the bare back between them, a pale lid on the head, ears like boards: a dense coat of slim quills from the brow to the tail, round ears"""
    r = np.random.default_rng(6)
    YS, ZS, WIDE, HIGH = (-1.9, -1.2, -.3, .8, 1.8, 2.5), (1.95, 2.2, 2.32, 2.15, 1.85, 1.6), (.84, 1.24, 1.45, 1.38, 1.08, .55), (.72, 1.04, 1.2, 1.08, .85, .45)
    every = []
    rows = np.linspace(-1.70, 2.62, 13)
    for i, y in enumerate(rows):
        w, h, z = (float(np.interp(y, YS, q)) for q in (WIDE, HIGH, ZS))
        n, stand = int(round(6 + 7 * w / 1.45)), np.radians(80 - 58 * (i / 12) ** .9)
        for q in range(n):
            g = np.radians(-100 + 200 * (q + .5 * (i % 2) + .25) / n)
            lie = stand * (1 - .30 * (g / 1.75) ** 2)
            o = unit(A(np.sin(g) / w, 0, np.cos(g) / h))
            d = unit(o * np.sin(lie) + A(0, 1, .08) * np.cos(lie) + r.normal(size=3) * .05)
            long = np.interp(y, (-1.7, -.6, .8, 2.6), (1.25, 2.05, 2.05, 1.35)) * (1 - .22 * (g / 1.75) ** 2) * r.uniform(.86, 1.14)
            every.append([A(w * np.sin(g), y, z + h * np.cos(g)) - o * .14, d, long, .105 * r.uniform(.9, 1.15), len(every) % 6 == 0])
    for name in ("QuillFront", "QuillTop", "QuillBack", "QuillL", "QuillR"):               # sparks leave these points: the nearest quill reaches exactly there
        aim = A(tuple(a.b.emit[name]))
        q = min((q for q in every if len(q) == 5), key=lambda q: np.linalg.norm(q[0] + q[1] * q[2] - aim))
        q[1], q[2], q[4] = unit(aim - q[0]), np.linalg.norm(aim - q[0]) + .05, True
        q.append(True)
    for p, d, long, w, tip, *_ in every:
        quill(a, "Mane", p, d, long, w, np.clip(A(QUILLS) * r.uniform(.90, 1.10), 0, 255), glow="ManeGlow" if tip else None, light=(255, 232, 60))
    f = a.b.head
    p = a.parts["Head"]
    for j, q in enumerate(p.faces):                         # the crown is dark: the quills begin over the brow
        m = f.R.T @ (np.mean([tuple(p.verts[i]) for i in q], 0) - f.o) / f.k
        if isinstance(p.uvs[j], (list, tuple)) and np.mean(p.cols[j]) > 110 and (m[2] > .36 and m[1] > -.80 or m[1] > .10 and m[2] > -.05):
            p.cols[j] = A(78, 70, 150) * np.broadcast_to(np.asarray(p.cols[j], float), (3, 3)).mean(1, keepdims=True) / 215
    for i, (y, n, half, stand, long) in enumerate(((-.40, 6, .40, 62, .52), (-.18, 7, .52, 56, .66), (.06, 8, .60, 50, .80), (.30, 7, .58, 44, .90))):
        for x in np.linspace(-half, half, n) + .04 * (i % 2):
            o = unit(A(x * 1.1, 0, 1))
            d = o * np.sin(np.radians(stand)) + A(0, 1, 0) * np.cos(np.radians(stand)) + r.normal(size=3) * .05
            c = T.tree(a, ["Head"]).ray_cast(Vector(f.at((x, y, 2.0))), Vector(f.R @ A(0, 0, -1)))[0]
            if c is not None:
                quill(a, "Head", A(tuple(c)) - f.R @ A(0, 0, .08), f.R @ d, long * r.uniform(.88, 1.12) * f.k * .8, .085, A(QUILLS) * r.uniform(.92, 1.08))
    for s in (1, -1):                                       # small round ears before the quills
        R = f.R @ np.diag((s, 1.0, 1.0)) @ turn(0, 24, -20)
        c = f.at((.66 * s, -.12, .60))
        add(a, "Head", ball(c, A(.24, .10, .26) * f.k, (74, 64, 142), 12, 7, R), ball(c + R @ A(0, -.075, -.01) * f.k, A(.155, .055, .17) * f.k, (240, 178, 168), 10, 6, R))
        add(a, "Head", ball(f.at((.42 * s, -.08, .20)), A(.17, .34, .19) * f.k, (62, 54, 128), 10, 6, f.R))     # the temple between the eye and the skull
        add(a, "Head", ball(f.at((.61 * s, -.20, .20)), A(.10, .30, .20) * f.k, (62, 54, 128), 10, 6, f.R))
    a.move("HeadGlow", by=f.R @ A(0, .5, -.1))              # the line of light under the carved eye lies in the skull now


SUNFUR = (176, 54, 14), (246, 126, 20), (255, 204, 74)
OWN["SunfurMonkey"] = dict(wide=1, smooth="Mane|Body|Arm|Leg")


@fix
def SunfurMonkey(a):
    """the mane was soft orange leaves behind a wall of planks: a corona of hard wedges, rust at the root and sunlight at the tip"""
    seat(a, "Body", (-.7, -4, 2.2), (.7, -1.2, 3.75), (0, -1, -.15), .03)     # the medal, then its chain link by link
    for lo, hi in (((.24, -4, 3.0), (1.6, -1, 4.6)), ((-1.6, -4, 3.0), (-.24, -1, 4.6))):
        seat(a, "Body", lo, hi, (0, -1, .1), .0, True)
    f = a.b.head
    o, k = f.at((0, 0, .08)), f.k
    fringe(a, "Mane", o + f.R @ A(0, .56 * k, 0), f.R, .98 * k, np.arange(-90, 270, 20) + 8, 1.05 * k, .72 * k, .20 * k, ((132, 34, 14), (206, 78, 18), (248, 146, 34)), -.9, 7)
    fringe(a, "Mane", o + f.R @ A(0, .26 * k, 0), f.R, .92 * k, np.arange(-90, 270, 20), 1.00 * k, .44 * k, .19 * k, ((154, 44, 14), (232, 106, 20), (255, 176, 52)), -1.0, 8)
    fringe(a, "Mane", o + f.R @ A(0, -.17 * k, 0), f.R, .58 * k, [g for g in np.arange(-90, 270, 18) + 6 if abs(g - 270) > 26 and abs(g + 90) > 26 and not (-42 < g < 16 or 164 < g < 222)], .92 * k, .22 * k, .165 * k, SUNFUR, -1.0, 9)
    m = Coat(a, ["Mane"], [f.at((0, .10, .08)), f.at((0, .62, .08)), f.at((0, 1.02, 0))], most=2.4)
    fur(a, "Mane", m, [(.98, 12, 180, 1.45, .25, .30), (.66, 13, 180, 1.60, .26, .36), (.34, 14, 180, 1.60, .26, .40)], ((154, 44, 14), (232, 106, 20), (255, 176, 52)), (0, 1, -.18), 11)
    way = lambda u, g, t: (np.sin(g) * .10, .86, -.52)                                                        # noqa: E731
    body = Coat(a, ["Body"], [(0, -1.10, 4.40), (0, -.52, 3.80), (0, .16, 3.16), (0, .92, 2.56), (0, 1.62, 2.12), (0, 2.10, 1.86)], most=2.0)
    fur(a, "Body", body, [(.86, 9, 120, .95, .20, .24), (.68, 11, 116, 1.25, .22, .30), (.50, 12, 112, 1.40, .23, .32), (.32, 12, 108, 1.45, .23, .34), (.14, 11, 104, 1.40, .23, .32)], SUNFUR, way, 5)
    for tag, x, e, w in (("L", 1, (2.75, .05, 3.75), (3.65, -.95, 2.95)), ("R", -1, (-2.30, -1.10, 2.55), (-2.0, -2.15, 1.18))):
        s, e, w = A(1.42 * x, -.75, 4.10), A(e), A(w)
        u, d = unit(e - s), unit(w - e)
        sleeve(a, "Arm" + tag, [s - u * .5, s, e, e + u * .3], [(.70, 9, 180, .90, .20, .22), (.46, 9, 180, 1.05, .21, .28), (.22, 9, 180, 1.05, .21, .28), (.02, 8, 180, .90, .21, .22)], SUNFUR, u + (0, .20, -.20), 13, up=(0, 1, 0), most=1.3)
        sleeve(a, "Fore" + tag, [e - d * .3, e, w - d * .1], [(.42, 9, 180, .62, .18, .18), (.14, 9, 180, .85, .19, .26)], SUNFUR, d + (0, .15, -.10), 15, up=(0, .3, 1), most=1.1)
    for tag, h, kn, w in (("L", (.80, 1.25, 2.10), (2.05, .20, 2.25), (1.95, .95, .74)), ("R", (-.80, 1.25, 2.10), (-1.85, .15, 1.40), (-1.65, 1.62, .78))):
        h, kn, w = A(h), A(kn), A(w)
        d = unit(kn - h)
        sleeve(a, "Leg" + tag, [h - d * .3, h, kn], [(.66, 9, 180, .75, .20, .20), (.34, 9, 180, .95, .21, .26)], SUNFUR, d + (0, .15, -.35), 17, most=1.2, up=(0, 0, 1))
        d = unit(w - kn)
        sleeve(a, "Shin" + tag, [kn - d * .2, kn, w], [(.55, 8, 180, .50, .16, .16), (.20, 8, 180, .65, .17, .20)], SUNFUR, d, 19, most=.9, up=(0, 1, 0))
    j = a.b.jaw
    for i in range(6):                                      # the beard
        x = (i - 2.5) * .125
        tuft(a, "Jaw", [j.at((x, -.98 + .4 * x * x, -.48))], [(x * .2, -.10, -.22 * j.k), (x * .1, -.06, -(.40 - .3 * abs(x)) * j.k)], (.5 * x, -1, 0), .085 * j.k, SUNFUR, 81 + i)
    end = A(np.max([tuple(v) for v in a.parts["Tail"].verts], 0))                                             # the brush at the end of the tail: a flame
    V = A([tuple(v) for v in a.parts["Tail"].verts])
    e = V[V[:, 2].argmax()]
    for i, g in enumerate(np.radians(np.arange(9) * 40)):
        v = A(np.cos(g), np.sin(g), 0)
        tuft(a, "Tail", [e + v * .10 + (0, 0, -.30)], [v * .34 + (.10, 0, .40), v * .30 + (.30, 0, 1.0), v * .04 + (.55, 0, 1.55 - .3 * (i % 2))], v, .16, SUNFUR, 51 + i)


TIDE = (12, 58, 146), (44, 146, 230), (150, 230, 255)
TIDE_PALE = (214, 184, 134), (255, 242, 206), (255, 254, 240)
OWN["TidepoolPlatypus"] = dict(smooth="Body|Leg")


@fix
def TidepoolPlatypus(a):
    """white slugs on the flanks, loose leaves for a coat: the light lies in the pool, wedges of wet fur from the face to the tail"""
    n = 14                                                  # the water of the tide pool shines
    g = 2 * np.pi * np.arange(n) / n
    top, low = [(.86 * np.sin(q), .30 + 1.02 * np.cos(q), 4.10) for q in g], [(.80 * np.sin(q), .30 + .96 * np.cos(q), 3.92) for q in g]
    add(a, "BodyGlow", sheet([low, top], np.tile(A(255, 236, 130), (2, n, 1)), False))
    f = a.b.head
    body = Coat(a, ["Body"], [(0, -2.0, 2.72), (0, -1.35, 2.68), (0, -.5, 2.86), (0, .4, 3.0), (0, 1.3, 2.84), (0, 2.05, 2.55), (0, 2.5, 2.42)], most=2.0)
    way, pool = (0, .90, -.70), (lambda u, g: .22 < u < .80 and abs(g) < 62)
    fur(a, "Body", body, [(.93, 11, 130, .85, .20, .22), (.80, 12, 126, 1.0, .22, .26), (.65, 13, 126, 1.05, .22, .26), (.49, 13, 126, 1.05, .22, .26), (.33, 13, 126, 1.0, .22, .26), (.18, 12, 128, .95, .21, .28), (.05, 12, 132, .95, .20, .30)], TIDE, way, 5, skip=pool)
    chest = Coat(a, ["Body"], [(0, -1.45, 3.45), (0, -1.40, 2.6), (0, -1.15, 1.75)], up=(0, 1, 0), most=1.4)
    fur(a, "Body", chest, [(.52, 5, (148, 212), .60, .19, .16), (.32, 6, (136, 224), .72, .19, .20), (.12, 7, (126, 234), .78, .19, .22)], TIDE_PALE, (0, .02, -1), 8)
    for tag, x, y in (("L", 1, 1.90), ("R", -1, 2.10)):      # the spur on the heel: one clean horn
        q = curve([A(1.45 * x, y, .88) + v for v in A([(.10 * x, .10, .04), (.58 * x, .54, .16), (.82 * x, 1.08, .54), (.75 * x, 1.36, .92)])], 5)
        add(a, "ShinH" + tag, tube(q, [.20, .17, .13, .09, .06], [(236, 132, 34), (246, 170, 70), (255, 214, 140), (255, 240, 206), (255, 252, 236)], (0, 0, 1), 7, 9, False))
    fringe(a, "Head", f.at((0, .22, .05)), f.R, .60 * f.k, [*np.arange(-48, 230, 18)], .62 * f.k, .50 * f.k, .135 * f.k, TIDE, -.8, 7, high=.70)
    crown = Coat(a, ["Head"], [f.at(q) for q in ((0, -.45, .10), (0, .10, .10), (0, .60, .05))], most=1.4)
    fur(a, "Head", crown, [(.75, 9, 88, .80, .19, .26), (.45, 8, 60, .80, .18, .24)], TIDE, (0, 1, -.15), 21)
    for tag, x, h, k in (("FL", 1, (1.02, -1.25, 2.55), (1.55, -1.15, 1.62)), ("FR", -1, (-1.02, -1.25, 2.55), (-1.55, -.70, 1.62)), ("HL", 1, (.98, 1.45, 2.50), (1.50, .95, 1.55)), ("HR", -1, (-.98, 1.45, 2.50), (-1.50, 1.10, 1.55))):
        h, k = A(h), A(k)
        sleeve(a, "Leg" + tag, [h + (0, 0, .4), h, k], [(.72, 6, (10, 150) if x > 0 else (-150, -10), .55, .17, .16), (.40, 6, (10, 150) if x > 0 else (-150, -10), .68, .18, .20)], TIDE, (.05 * x, .35, -1), 17, most=1.4)


SNOWY = (92, 168, 196), (224, 246, 246), (255, 255, 255)
STORMY = (10, 40, 78), (20, 92, 134), (84, 214, 204)
MINTY = (18, 128, 130), (62, 214, 184), (178, 255, 226)
OWN["WindBunny"] = dict()


@fix
def WindBunny(a):
    """grey lumps before the breast, a thin tail, white slugs and black splinters on the legs: a ruff and a scut of hard wedges, the storm-blue stripe as a crest from the nape to the tail"""
    body = Coat(a, ["Body"], [(0, -1.30, 4.30), (0, -.90, 3.78), (0, -.45, 3.40), (0, .10, 3.0), (0, .65, 2.60), (0, 1.20, 2.10), (0, 1.60, 1.80)], most=1.8)
    fur(a, "Body", body, [(.44, 6, (146, 214), .85, .18, .22), (.33, 8, (130, 230), .90, .19, .34), (.22, 9, (120, 240), .90, .19, .42), (.11, 10, (110, 250), .85, .18, .46)], SNOWY, (0, -.10, -1), 8, mess=9)
    fur(a, "Body", body, [(.72, 5, 30, .70, .18, .30), (.58, 5, 32, .90, .20, .36), (.44, 5, 32, 1.0, .20, .36), (.28, 5, 34, .95, .20, .34)], STORMY, (0, 1, -.42), 5)
    fur(a, "Body", body, [(.40, 6, (40, 112), .80, .18, .18), (.40, 6, (-112, -40), .80, .18, .18), (.24, 6, (42, 112), .85, .18, .22), (.24, 6, (-112, -42), .85, .18, .22)], MINTY, (0, .75, -.75), 6)
    puff(a, "Tail", A(0, 1.98, 2.34), (0, .8, .6), .32, .74, .21, ((168, 210, 222), (236, 250, 250), (255, 255, 255)), 34, light=1.16)
    for tag, x in (("HL", 1), ("HR", -1)):                  # behind the haunch and at the heel
        h, k, c = A(.86 * x, 1.0, 2.10), A(1.36 * x, -.42 if x > 0 else -.26, 1.70), A(1.34 * x, 1.18 if x > 0 else 1.34, .90)
        sleeve(a, "Leg" + tag, [(1.0 * x, .55, 2.95), (1.05 * x, .75, 2.10), (1.15 * x, .90, 1.10)], [(.66, 6, 78, .70, .18, .20), (.46, 7, 84, .80, .19, .24), (.27, 6, 66, .80, .19, .22)], MINTY, (0, .45, -1), 13, most=1.7)
        tuft(a, "Shin" + tag, [c + (dx, .20, dz) for dx, dz in ((-.18, .10), (.0, .20), (.18, .10), (-.08, -.10), (.10, -.12))], [(0, .36, .04), (0, .74, .22)], (0, .3, 1), .14, STORMY, 15)
