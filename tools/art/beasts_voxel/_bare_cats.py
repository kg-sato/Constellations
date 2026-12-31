"""_bare_cats: bears, great cats and the red panda without fur (see _bare.py)"""
import sys

import numpy as np

import _bare as B
import _crest
import _fit
import _fix_cats as C
from _bare import A, mix, unit
from _voxel import blade, curve, mirror, tube

BARE, PAINT, HAIR, ALL = {}, {}, {}, {}
ME = (sys.argv[sys.argv.index("--") + 1:] or [""])[0] if "--" in sys.argv else ""

if ME in ("SabreCub", "SnowLeopard", "LaserPanther", "AstroCat"):        # their kit (_hunters.legs) says claw=..., the shared paw() calls it claw_
    B.paw = lambda self, part, x, y, xs, w, sole, claw, _was=B.paw, **k: _was(self, part, x, y, xs, w, sole, claw, **k)


# ------------------------------------------------------------------------------------------------ tools of this group

def begin(a):
    C.NOW.update(air=a, faces=[], sinks=[])


def face():
    return C.NOW["faces"][0][1]


def calm_cheeks(an, h, part):
    """no small bars under the eye: on a bare painted cheek they look like crumbs"""
    h.ops = [q for q in h.ops if not (q[0] == "box" and q[1][1, 0] > .80 and .29 < np.abs(q[1][0]).min() < .31)]


def things_of(pid, **own):
    """the older repairs of a cat (_fix_cats.py), its face with calm cheeks and other measures"""
    def f(a):
        C.ALL[pid](a)
        C.NOW["own"].update(own)
        m = sys.modules["voxel_face"]

        def cat_face(*q, _was=m.cat_face, **k):
            h = _was(*q, **k)
            calm_cheeks(None, h, None)
            return h
        m.cat_face = cat_face
    return f


def in_head(q):
    """places in the measures of the face (_face.py): x to the side, y to the back from the nose, z up, 1 = the width of the brow"""
    h = face()
    return (q - h.o) @ h.R / h.k


def like(*tones, far=.17):
    """-> only= for the painter: faces that have one of these colours, however light or dark"""
    T = unit_rows([C.step()["full"](A(t)) for t in tones])
    return lambda c: (unit_rows(c) @ T.T).max(1) > np.cos(far)


def unit_rows(c):
    return A(c) / np.maximum(np.linalg.norm(c, axis=1, keepdims=True), 1e-9)


def head_skin(done):
    """the new face counts as skin, so that the coat runs on over it (only= keeps nose, lips and muzzle)"""
    for n in ("Head", "Jaw"):
        for q in done[n]:
            q["skin"] = True
            whole_faces(q)
    j = face().jaw                                          # the end of the dark lip had come out of the cheek again as a black splinter
    for q in done["Jaw"]:
        v = (A(q["V"]) - j.o) @ j.R / j.k
        if A(q["C"]).mean() < 75 and v[:, 2].max() > .22 and np.ptp(v[:, 0]) < .7:
            v[:, 0] *= np.interp(v[:, 2], (.12, .20), (1, .84))
            q["V"] = v @ j.R.T * j.k + j.o


def whole_faces(q):
    """two triangles beside each other that lie in one plane are one face again: a painted border then crosses one face, not two shards"""
    V, F, out = A(q["V"]), [tuple(f) for f in q["F"]], []
    way = lambda f: unit(np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]) + 1e-12)                                 # noqa: E731
    while F:
        a = F.pop(0)
        if F and len(a) == len(F[0]) == 3 and way(a) @ way(F[0]) > .985:
            same = [[np.abs(V[i] - V[j]).max() < 1e-5 for j in a] for i in F[0]]
            lone, own = [k for k in range(3) if not any(same[k])], [k for k in range(3) if not any(r[k] for r in same)]
            if len(lone) == len(own) == 1:                  # the corner of the second one goes in opposite to the first one's own
                k = own[0]
                a = (a[k], a[(k + 1) % 3], F[0][lone[0]], a[(k + 2) % 3])
                F.pop(0)
        out.append(a)
    q["F"] = out


def go(q, k, a, z):
    """0 at a, 1 at z along the axis k"""
    return np.clip((q[:, k] - a) / (z - a), 0, 1)[:, None]


def round_ear(h, s, at, look, r, coat, inner, rim=None, n=10):
    """a round ear in large cuts: its back a bowl, a broad rim, a hollow"""
    f = unit(A(look) * (s, 1, 1))
    x = unit(np.cross((0, 0, 1.0), f))
    u, c = np.cross(f, x), A(at) * (s, 1, 1)
    g = 2 * np.pi * (np.arange(n) + .5) / n
    ring = lambda k, y: A([h.at(c + r * (x * np.cos(t) * k + u * np.sin(t) * k * (1.0 if np.sin(t) > 0 else 1.15) + f * y)) for t in g])      # noqa: E731
    rim = coat if rim is None else rim
    return dict(B.loft([ring(.42, -.62), ring(.84, -.44), ring(1.0, -.08), ring(.98, .12), ring(.76, .16), ring(.60, -.10), ring(.30, -.20)], [A(coat) * .86, coat, coat, rim, rim, A(inner), A(inner) * .82]), skin=True)


def neck(places, sizes, tone=(200, 200, 200), n=10):
    """what the mane had hidden: a neck of large cuts from inside the head into the trunk, so that no throat stands open behind the jaw. sizes = (half width, half height); it gets its colour from the painter"""
    p = A(places)
    d = np.gradient(p, axis=0)
    g = 2 * np.pi * (np.arange(n) + .5) / n
    rings = []
    for c, t, (w, h) in zip(p, d, sizes):
        x = unit(np.cross(t, (0, 0, 1.0)))
        u = unit(np.cross(x, t))
        rings.append(A([c + x * w * np.cos(a) + u * h * np.sin(a) for a in g]))
    return dict(B.loft(rings, [A(tone)] * len(rings)), skin=True)


def scatter(s, which, gap, ok, seed=1, taken=(), tries=5000, flat=0):
    """places spread evenly over the skin: [(place, way out)]. gap(p) = how far they keep from each other, ok(p, n) = where one may lie, flat = so far round it the skin does not bend sharply away"""
    r, P, N = np.random.default_rng(seed), [], []
    for _, _, q in s.pieces(which):
        t, _, n = s._tri(q)
        P.append(t), N.append(n)
    P, N = np.concatenate(P), np.concatenate(N)
    size = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)
    T = np.concatenate([s._tri(q)[0] for _, _, q in s.pieces("Body|Neck|Head|Mane|Leg..|Shin..|Arm.|Fore.")])
    from mathutils.bvhtree import BVHTree
    T = BVHTree.FromPolygons([tuple(q) for q in T.reshape(-1, 3)], [(3 * k, 3 * k + 1, 3 * k + 2) for k in range(len(T))])
    seen = lambda p, n: T.ray_cast(tuple(p + n * .03), tuple(n), 1.2)[0] is None                                 # noqa: E731

    def calm(p, n):
        x = unit(np.cross(n, (0, 0, 1.0) if abs(n[2]) < .9 else (0, 1.0, 0)))
        for a in np.arange(8) * np.pi / 4:
            q = p + (x * np.cos(a) + np.cross(n, x) * np.sin(a)) * flat
            hit, way, *_ = T.ray_cast(tuple(q + n * .4), tuple(-n), .8)
            if hit is None or abs((A(tuple(hit)) - p) @ n) > .8 * flat or abs(A(tuple(way)) @ n) < .55:
                return False
        return True
    out, at = [], [A(p) for p in taken]
    for i in r.choice(len(P), tries, p=size / size.sum()):
        a, b = sorted(r.random(2))
        p = P[i, 0] * a + P[i, 1] * (b - a) + P[i, 2] * (1 - b)
        if ok(p, N[i]) and all(np.linalg.norm(p - q) > gap(p) for q in at) and seen(p, N[i]) and (not flat or calm(p, N[i])):
            at.append(p)
            out.append((p, N[i]))
    return out


def stamp(s, which, shapes, to2, tone, ok=None, only=None, lift=.012):
    """the painter for clean borders with few faces: each outline is cut to the faces of the skin under it and lies on them like a transfer picture, `lift` over them (a second one on it higher).
    shapes = convex outlines in a plane, to2(q) -> (n, 2) = where the skin lies in it (straight lines must stay straight), ok(places, ways out) = which faces it may meet."""
    S = []
    for p in map(A, shapes):
        e = np.roll(p, -1, 0)
        area = (p[:, 0] * e[:, 1] - p[:, 1] * e[:, 0]).sum()
        if abs(area) > 1e-7:
            S.append(p if area > 0 else p[::-1])
    lo, hi = A([p.min(0) for p in S]), A([p.max(0) for p in S])

    def field(q):
        v, best = to2(q), np.full(len(q), -9.0)
        for p in S:
            e = np.roll(p, -1, 0) - p
            best = np.maximum(best, np.min([(e_[0] * (v[:, 1] - x[1]) - e_[1] * (v[:, 0] - x[0])) / max(np.hypot(*e_), 1e-9) for e_, x in zip(e, p)], 0))
        return best
    for n, i_, q in s.pieces(which, False):
        if "steps" in q:                                    # on blocks the outline is laid out in squares
            s.blocks(n, i_, q).mark(field, tone, only, False, None, ok)
            continue
        P, C_, N = s._tri(q)
        flat = P.reshape(-1, 3)
        uv = to2(flat).reshape(-1, 3, 2)
        hit = (uv.min(1)[:, None] < hi).all(2) & (uv.max(1)[:, None] > lo).all(2)
        if ok is not None:
            hit &= ok(P.mean(1), N)[:, None]
        if only is not None:
            hit &= only(C_.mean(1))[:, None]
        if not hit.any():
            continue
        _, at = np.unique(np.round(flat, 3), axis=0, return_inverse=True)                                       # neighbours rise together, so that no line of the coat shows at their edge
        out = np.zeros((at.max() + 1, 3))
        np.add.at(out, at.ravel(), np.repeat(N, 3, 0))
        out = out[at.ravel()].reshape(-1, 3, 3)
        out /= np.maximum(np.linalg.norm(out, axis=2, keepdims=True), 1e-9)
        tri, up, way = [], [], []
        for t, k in zip(*np.nonzero(hit)):
            poly = np.c_[P[t], uv[t], out[t]]
            for x, z in zip(S[k], np.roll(S[k], -1, 0)):
                v = (z[0] - x[0]) * (poly[:, 4] - x[1]) - (z[1] - x[1]) * (poly[:, 3] - x[0])
                if v.min() >= 0:
                    continue
                new = []
                for a, b, i, j in zip(poly, np.roll(poly, -1, 0), v, np.roll(v, -1)):
                    if i >= 0:
                        new.append(a)
                    if i * j < 0:
                        new.append(a + (b - a) * i / (i - j))
                poly = A(new)
                if len(poly) < 3:
                    break
            for a in range(1, len(poly) - 1):
                tri.append(poly[[0, a, a + 1], :3])
                up.append(poly[[0, a, a + 1], 5:])
                way.append(N[t])
        if tri:
            T = A(tri)
            col = np.broadcast_to(A(tone(T.reshape(-1, 3)) if callable(tone) else tone), (3 * len(T), 3)).reshape(-1, 3, 3) * B.light_of(A(way))[:, None]
            V = T + A(up) * lift
            s._parts[n].append(dict(V=V.reshape(-1, 3), F=[(3 * k, 3 * k + 1, 3 * k + 2) for k in range(len(V))], C=np.clip(col, 0, 255).reshape(-1, 3), U=np.zeros((3 * len(V), 2)), smooth=False, glow=True))


def lay(s, which, marks, tone, deep=1.3, **k_):
    """outlines that lie flat on the skin at a place: marks = [(place, way out, size, [convex outline, ...])], across and up as seen from outside"""
    for p, o, k, lines in marks:
        o = unit(A(o))
        x = unit(np.cross((0, 0, 1.0) if abs(o[2]) < .93 else (0, -1.0, 0), o))
        u = np.cross(o, x)
        stamp(s, which, lines, lambda q: np.c_[(q - p) @ x, (q - p) @ u], tone, lambda m, n: (n @ o > .2) & (np.abs((m - p) @ o) < k * deep + .25), **k_)          # noqa: B023


def band(line, wide):
    """a stroke as outlines for stamp(): wide = half its width along it"""
    p = A(line)
    d = np.gradient(p, axis=0)
    x = np.stack([-d[:, 1], d[:, 0]], 1) / np.linalg.norm(d, axis=1, keepdims=True) * A(np.broadcast_to(wide, len(p)))[:, None]
    out = []
    for i in range(len(p) - 1):
        q = [p[i] - x[i], p[i + 1] - x[i + 1], p[i + 1] + x[i + 1], p[i] + x[i]]
        out += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
    return out


def claw_mark(a, z, wide, bow=0.0, n=5):
    """a long painted claw from its broad root a to its point z"""
    a, z, t = A(a), A(z), np.linspace(0, 1, n)[:, None]
    d = z - a
    return band(a + d * t + A(-d[1], d[0]) * bow * np.sin(np.pi * t), wide * np.interp(t[:, 0], (0, .25, .6, 1), (1, .92, .58, .02)))


def over(line, far):
    """all that lies between a line and another one `far` away from it, as outlines"""
    return [[a, z, A(z) + far, A(a) + far] for a, z in zip(map(A, line), map(A, line[1:]))]


def teeth_on(line, step, high, lean=0.0):
    """teeth along a line (from left to right): each begins on it and ends `high` away"""
    p = A(line)
    s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    n = max(1, int(round(s_[-1] / step)))
    at = lambda t: A([np.interp(t * s_[-1], s_, c) for c in p.T])                                              # noqa: E731
    return [[at(i / n), at((i + 1) / n), at((i + .5) / n) + A(lean, high * (1.0 if i % 2 == 0 else .72))] for i in range(n)]


SIDE, FRONT, TOP = (lambda q: q[:, (1, 2)]), (lambda q: q[:, (0, 2)]), (lambda q: q[:, (0, 1)])


def sock(s, which, z, step, high, tone, far=-9, **k):
    """the colour of a foot rises up the leg and ends in teeth, all round"""
    for to2, ok in ((SIDE, lambda m, n: np.abs(n[:, 0]) >= np.abs(n[:, 1])), (FRONT, lambda m, n: np.abs(n[:, 0]) < np.abs(n[:, 1]))):
        lines = [(-9 + .5 * i, z) for i in range(37)]
        stamp(s, which, over(lines, (0, far)) + teeth_on(lines, step, high), to2, tone, ok, **k)


# ------------------------------------------------------------------------------------------------ PolarisBear

BARE["PolarisBear"] = {}


def polaris_things(a):
    begin(a)
    C.measured(a, dict(light=(172, 216, 255), coat=(62, 92, 204), nose=(30, 36, 84), pit=(14, 16, 44), gum=(150, 40, 76), tongue=(236, 96, 140), tooth=(250, 252, 255)))
    C.faces(a, brow=(170, 214, 255), more=calm_cheeks, long=1.0, nose=.90, size=.96, tusk=(1.15, 1.1), gape=.70)
    for n in ("EarL", "EarR"):
        a.out(n, list(range(len(a.parts[n].faces))))
    _fit.wrap(a, "Body", (-1.05, -3, 3.8), (1.05, -.5, 5.0), out=(0, -1, .05), on=["Body"], gap=.03, bend=.7)
    off(a, "BodyGlow", a.pick("BodyGlow", (-1.2, -3, 1.9), (1.2, -.4, 3.7)))                                    # its stars hung before the belly: they are made anew on the skin
    for n, s in (("ShinL", 1), ("ShinR", -1)):
        _fit.wrap(a, n, (-3, -2, .2), (3, 0, 2.5), out=(0, -1, .06), on=[n, "Leg" + n[-1]], gap=.02, bend=.8)
    for n, s in (("ArmL", 1), ("ArmR", -1)):                # under each pauldron two more plates of which only the rims looked out of the arm
        off(a, n, [j for q in a.pieces(n) if len(q[0]) == 56 for j in q[0]])
        push(a, n, (.62 * s, -.50, .55), ("Arm" + n[-1], "Fore" + n[-1]), .11)
    off(a, "Body", [j for q in a.pieces("Body") if len(q[0]) in (192, 40) for j in q[0]])        # the belt and what hung from it lay half in its hips


def off(a, part, ids):
    """takes hard pieces off a part; the count of its first faces, by which _hover.py knows what is worn, goes along"""
    n = a.kept.get(part, 0)
    a.out(part, ids)
    if n:
        a.kept[part] = n - sum(i < n for i in ids)


def push(a, part, out, on, gap):
    """what is worn on a part goes outwards until no skin looks through it; it keeps its form, only bent a little"""
    from mathutils import Vector
    T, o = _fit.tree(a, on), unit(A(out))
    x = unit(np.cross((0, 0, 1.0), o))
    u = np.cross(o, x)
    get = lambda n, ids: A([tuple(a.parts[n].verts[i]) for i in ids])                                           # noqa: E731
    rows = [(n, sorted({i for j in q[0] for i in a.parts[n].faces[j]}), len(q[0])) for n in (part, part + "Glow") for q in a.pieces(n)]
    big = max(rows, key=lambda q: q[2])                     # the plate itself bends, what stands on it moves as a whole
    V = get(big[0], big[1])
    hit = [T.ray_cast(Vector(v + o * 3), Vector(-o), 6)[0] for v in V]
    high = A([-9 if q is None else A(tuple(q)) @ o for q in hit])
    far = np.linalg.norm(np.stack([V @ x, V @ u], 1)[:, None] - np.stack([V @ x, V @ u], 1), axis=2)
    by = np.clip(np.where(far < .45, high + gap, -9).max(1) - np.where(far < .10, V @ o, 9).min(1), 0, .60)
    for n, ids, _ in rows:
        W = get(n, ids)
        near = np.linalg.norm(W[:, None] - V, axis=2).argmin(1)
        k = by[near] if n == big[0] and ids == big[1] else np.full(len(W), np.median(by[near]))
        for i, v, q in zip(ids, W, k):
            a.parts[n].verts[i] = Vector(v + o * q)


ALL["PolarisBear"] = polaris_things
NAVY, ROYAL, SKY, ICE, SNOW = A(18, 30, 132), A(30, 72, 232), A(60, 178, 255), A(150, 232, 255), A(236, 248, 255)


def polar_cape(done):
    """a cloth of ice down its back that lies on shoulders and hips, icicles along its hem, the Great Bear on it"""
    g = C.Ground("Body", "Mane", "LegL", "LegR", "Tail")
    zs, xs = np.linspace(5.30, 3.0, 10), np.linspace(-1, 1, 11)
    wide = np.interp(zs, (3.0, 4.6, 5.30), (1.42, 1.32, 1.05))
    lie = lambda x, z: max([-9.0] + [q[1] for q in (g.hit((x + a, 3, z + b), (0, 1, 0), 4) for a in (-.16, 0, .16) for b in (-.16, 0, .16)) if q is not None])      # noqa: E731
    y = A([[lie(x * w, z) for x in xs] for z, w in zip(zs, wide)])
    y = np.maximum(y, y.max() - .75)
    for _ in range(3):                                      # it spans the hollows
        p = np.pad(y, 1, mode="edge")
        y = np.maximum(y, (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4)
    y += .07 + (.06 + .05 * np.cos(np.arange(11) * np.pi)[None]) * np.linspace(0, 1, 10)[:, None]
    P = np.stack([xs[None] * wide[:, None], y, np.repeat(zs[:, None], 11, 1)], 2)
    ends = P[-1] + A([(0, .05, -.42 if i % 2 else -.12) for i in range(11)])
    ends[:, 1] = np.maximum(ends[:, 1], [lie(x, z) + .10 for x, _, z in ends])
    P = np.concatenate([P, ends[None]])
    tones = A([[np.interp(t, (0, .45, .75, 1), k) for k in A(SKY * (.7, .86, 1), SKY, ICE, SNOW).T] for t in np.linspace(0, 1, 11)])
    rows = [np.concatenate([r, (r - (0, .05, 0))[::-1]]) for r in P]
    cloth = B.loft(rows, list(tones))
    rim = [tube(np.concatenate([P[:-1, k]]), np.full(10, .05), SNOW, (0, 1, 0), 5, 12, False) for k in (0, -1)] + [tube(P[0], np.full(11, .055), SNOW, (0, 0, 1), 5, 14, False)]
    at = lambda x, z: A(x, np.interp(z, zs[::-1], A([np.interp(x, xs * w, r) for r, w in zip(y, wide)])[::-1]) + .05, z)       # noqa: E731
    bear = [(1.12, 4.90, .30), (.62, 4.70, .22), (.27, 4.40, .24), (-.07, 4.06, .22), (-.66, 4.08, .28), (-.78, 3.46, .24), (-.16, 3.38, .24)]
    stars = [C.star4(at(x, z), (0, 1, .1), (0, 0, 1), k, (255, 255, 255), .05) for x, z, k in bear]
    stars += [tube([at(*bear[i][:2]), at(*((A(bear[i]) + A(bear[j])) / 2)[:2]), at(*bear[j][:2])], np.full(3, .035), (255, 255, 255), (0, 1, 0), 4, 5, False) for i, j in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 3))]
    return dict(Cloak=[cloth, *rim], CloakGlow=stars)


def polaris_parts(done):
    h = face()
    head_skin(done)
    line = [(0, .95, 2.26), (0, 1.42, 2.30), (0, 1.85, 2.20), (0, 2.15, 1.98)]
    got = {n: [round_ear(h, s, (.60, 1.50, .52), (.30, -1, .16), .30, ROYAL, SKY)] for n, s in (("EarL", 1), ("EarR", -1))}
    g, stars = C.Ground("Body", "LegL", "LegR"), []
    bear = [(-.64, 3.02, .22), (-.42, 2.80, .15), (-.20, 2.62, .16), (.04, 2.54, .17), (.42, 2.64, .20), (.44, 2.28, .19), (.05, 2.20, .16)]
    at = lambda x, z: g.hit((x, -1.0, z), (0, -1, 0)) + A(0, -.075, 0)                                           # noqa: E731
    for x, z, k in bear:
        d, e = at(x + .06, z) - at(x - .06, z), at(x, z + .06) - at(x, z - .06)
        out = unit(np.cross(d, e))
        stars.append(C.star4(at(x, z) + out * .02, out, e, k, (255, 255, 255), .05))
    for i, j in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 3)):
        stars.append(tube([at(*(A(bear[i][:2]) * (1 - t) + A(bear[j][:2]) * t)) for t in (0, .33, .67, 1)], np.full(4, .026), (255, 255, 255), (0, -1, 0), 4, 7, False))
    throat = neck([h.at((0, 1.10, -.46)), h.at((0, 1.62, -.50)), h.at((0, 2.10, -.76))], ((.74, .96), (.80, 1.02), (.92, .96)))
    return dict(**got, **polar_cape(done), **C.grow("BodyGlow", stars), **C.grow("Mane", [throat]), Tail=B.tail(line, (.24, .34, .32, .12), (NAVY, ROYAL), [(.60, 1.0, ICE)], SNOW, soft=0, m=7))


HAIR["PolarisBear"] = polaris_parts


def polar_night(s):
    """an aurora hangs round it: a bright hem from which rays of light go up and fade; night below, where the stars are"""
    coat = lambda c, like_=like((62, 92, 204)): like_(c) & (c.max(1) > 125)                                      # not the nose      # noqa: E731
    base = lambda q: mix(NAVY, ROYAL, go(q, 2, 1.0, 5.2))                                                        # noqa: E731
    s.ground("Body|Mane|Arm.|Fore.|Leg.|Shin.", lambda q, d: base(q))
    s.ground("Head|Jaw", lambda q, d: mix(ROYAL * .9, ROYAL * 1.1, go(q, 2, 5.2, 7.2)), only=coat)

    def curtain(parts, z, step, high):
        def light(q):
            t = np.clip((q[:, 2] - z) / high, 0, 1)
            return A([np.interp(t, (0, .12, .45, 1), k) for k in A(SNOW, ICE, SKY, ROYAL).T]).T
        sock(s, parts, z, step, .001, NAVY)
        line = [(-6 + .5 * i, z) for i in range(25)]
        for to2, ok in ((SIDE, lambda m, n: np.abs(n[:, 0]) >= np.abs(n[:, 1])), (FRONT, lambda m, n: np.abs(n[:, 0]) < np.abs(n[:, 1]))):
            stamp(s, parts, over(line, (0, .30)) + teeth_on([(a, b + .28) for a, b in line], step, high), to2, light, ok, lift=.018)
    curtain("Body|Mane", 3.20, .40, 1.75)
    curtain("Leg.|Shin.", 1.10, .36, 1.35)
    f = lambda q: in_head(q)[:, (1, 2)]                                                                          # noqa: E731
    stamp(s, "Head", [q for i in range(3) for q in claw_mark((.76, -.28 - .13 * i), (1.72 - .16 * i, -.12 - .20 * i), .062, .06)], f, lambda q: mix(ICE, SKY, np.clip((in_head(q)[:, 1:2] - .8) / .8, 0, 1)), lambda m, n: np.abs(in_head(m)[:, 0]) > .3, coat)


PAINT["PolarisBear"] = polar_night

# ------------------------------------------------------------------------------------------------ SabreCub

BARE["SabreCub"] = {}
ALL["SabreCub"] = things_of("SabreCub")
UMBER, RUST, SAND, GOLD, CREAM = A(84, 34, 24), A(140, 62, 30), A(206, 110, 44), A(246, 168, 84), A(255, 244, 222)


def sabre_parts(done):
    h = face()
    head_skin(done)
    dark = A(62, 32, 30)
    for n in ("Jaw", "JawFace"):                            # "tooth and the mouth overlap a little": its lower jaw is slender in front, so that it passes between the long teeth
        for q in done[n]:
            v = (A(q["V"]) - h.jaw.o) @ h.jaw.R / h.jaw.k
            v[:, 0] *= 1 - .27 * np.clip((-.45 - v[:, 1]) / .40, 0, 1)
            q["V"] = v @ h.jaw.R.T * h.jaw.k + h.jaw.o
    g, body = C.Ground("Body"), []
    glow = []
    for s in (1, -1):
        for i in range(3):                                  # three scars of light on the open flank
            at, line = (0, -.12 + .21 * i, 3.55), [[(-.10 * s, .40, .2), (-.02 * s, .10, 1), (.04 * s, -.12, 1), (.12 * s, -.40, .2)]]
            body += g.crack(at, (s, 0, 0), (0, 0, 1), line, .075, dark, 1, .16)
            glow += g.crack(at, (s, 0, 0), (0, 0, 1), line, .040, (255, 255, 255), .9, .22)
    got = C.grow("Body", body + [neck([h.at((0, 1.12, -.46)), h.at((0, 1.62, -.40)), (0, -2.15, 4.62), (0, -1.55, 4.55)], ((.92, 1.07), (1.06, 1.14), (1.30, 1.24), (1.20, 1.10)))])
    bronze = A(110, 58, 30), A(208, 134, 56), A(246, 190, 96)
    for tag, k, w in (("FL", (1.46, -1.30, 2.25), (1.42, -2.00, 1.05)), ("FR", (-1.46, -.86, 2.25), (-1.42, -1.35, 1.05))):
        got.update(C.recuff(tag, k, w, .56, .46, bronze, (112, 66, 52), .085))
    line = [(0, 2.55, 3.45), (0, 3.15, 3.42), (.06, 3.70, 3.66), (.12, 4.05, 4.10), (.16, 4.15, 4.62)]
    tail = B.tail(line, (.30, .36, .38, .36, .16), (SAND, SAND, GOLD), [(.18, .30, UMBER), (.44, .56, UMBER), (.72, 1.0, UMBER)], UMBER, soft=0, m=8)
    ears = {n: [round_ear(h, s, (.60, 1.50, .50), (.34, -1, .16), .31, GOLD * .94, (150, 74, 74))] for n, s in (("EarL", 1), ("EarR", -1))}
    return dict(HeadGlow=C.gleam(h), BodyGlow=glow, Tail=tail, **ears, **got)


HAIR["SabreCub"] = sabre_parts


def sabre_coat(s):
    """the old hunter's coat: a dark mantle over hump and loins that hangs down in long claws, cream below, bars on the legs"""
    coat = like((236, 180, 106))
    s.ground("Body|Leg..|Shin..", lambda q, d: mix(SAND, GOLD, go(q, 2, 1.4, 4.6)), 1.1)
    s.ground("Head|Jaw", lambda q, d: mix(SAND, GOLD, go(q, 2, 4.4, 6.4)), 1.1, only=coat)
    back = lambda y: float(np.interp(y, (-3.4, -2.2, -1.6, -.9, -.2, .4, 1.44, 2.12, 2.9), (6.1, 5.60, 5.62, 5.55, 5.0, 4.58, 4.28, 4.24, 3.96)))         # noqa: E731
    run = lambda q: mix(RUST, UMBER, np.clip((q[:, 2] - A([back(y) for y in q[:, 1]]) + 1.5) / 1.1, 0, 1)[:, None])               # noqa: E731
    ys = np.arange(-3.4, 3.0, .29)
    mantle = over([(y, back(y) - .42) for y in ys], (0, 9))
    for i, y in enumerate(np.arange(-3.0, 2.7, .58)):       # long and short in turns, all leaning back a little
        high = float(np.interp(y, (-2.4, -1.0, .4, 2.6), (1.9, 2.0, 1.55, 1.05))) * (1, .62)[i % 2] * (.45 if -.6 < y < .5 else 1)          # over the scars they stay short
        mantle += claw_mark((y, back(y) - .36), (y + .26, back(y) - .36 - high), .25, -.10)
    stamp(s, "Body", mantle, SIDE, run)
    low = [(-4.0, 4.9), (-3.0, 4.3), (-2.2, 3.55), (-1.4, 3.05), (0, 2.88), (1.4, 2.86), (3.2, 2.9)]
    stamp(s, "Body", over(low, (0, -9)) + teeth_on(low, .52, .34, .12), SIDE, CREAM, lift=.020)
    for tag, y0, z0, lean in (("FL", -1.42, 3.72, .02), ("FR", -1.20, 3.72, .10), ("HL", 1.95, 3.42, -.20), ("HR", 2.0, 3.42, -.10)):
        bars = []
        for i in range(5):                                  # in turns from the back and from the front edge
            e, y, z = (1, -1)[i % 2], y0 + lean * i, z0 - .38 * i
            bars += claw_mark((y + e * .95, z + .10), (y - e * .12, z - .14), .105, .10 * e)
        stamp(s, "Leg" + tag, bars, SIDE, UMBER)
    f, sand = in_head, like(SAND, GOLD, far=.3)             # on the head: three dark lines from the brow to the nape, three behind each eye
    lines = [q for x, w, y in ((0, .10, 1.0), (.25, .075, 1.08), (-.25, .075, 1.08)) for q in band([(x, y), (x * 1.15, y + .3), (x * 1.3, 1.7), (x * 1.35, 2.3)], (.02, w, w, w))]
    stamp(s, "Head", lines, lambda q: f(q)[:, (0, 1)], UMBER, lambda m, n: f(m)[:, 2] > .20, sand)
    stamp(s, "Head", [q for i in range(3) for q in claw_mark((2.0, .10 - .24 * i), (1.04 + .05 * i, -.20 - .15 * i), .075, .04)], lambda q: f(q)[:, (1, 2)], UMBER, lambda m, n: np.abs(f(m)[:, 0]) > .3, sand)


def sabre_horns(s):
    """its amber stands in horns of plates: two rows over the shoulders that lean out, one row down the loins"""
    c = _crest.Crest(s.parts, s.o.PID, armour=UMBER * .9, foot=(150, 66, 16), mid=(240, 146, 36), gold=(255, 208, 104), tip=(255, 248, 212))
    tones = "foot", "mid", "gold", "tip"
    how = dict(tones=tones, deep=1.0, steps=((.36, 1), (.30, .76), (.22, .52), (.14, .28)))
    for x in (.52, -.52):
        c.horns("Body", [(x, y) for y in (-1.45, -.55)], (1.85, 1.55), .30, 44, 26, lean=6, **how)
    c.horns("Body", [(0, y) for y in (.45, 1.22, 1.92)], (1.40, 1.12, .84), .34, 44, lean=8, **how)
    c.lay()


def sabre_paint(s):
    sabre_coat(s)
    sabre_horns(s)


PAINT["SabreCub"] = sabre_paint

# ------------------------------------------------------------------------------------------------ SnowLeopard

BARE["SnowLeopard"] = dict(wide=1.12, cubes=dict(fine=2, step=.98))
ALL["SnowLeopard"] = things_of("SnowLeopard")
INK, SLATE = A(66, 60, 112), A(142, 136, 190) * 1.06
FLECKS = {}                                                 # the rosettes: {parts: [(place, the way out of the skin, size, its flecks)]}


def rosette(r, size):
    """the rosette that the owner likes: three thick broken arcs of uneven length round a grey heart -> [heart], [arcs], seen from outside"""
    a0, arcs = r.uniform(0, 6.28), []
    for i, half in enumerate((.86, .74, .58)):
        a = a0 + 2 * np.pi * i / 3 + r.uniform(-.12, .12)
        w = np.linspace(a - half, a + half, 5)
        arcs.append(A([(np.sin(q) * size * k, np.cos(q) * size * k * .92) for q, k in zip(w, r.uniform(.94, 1.12, 5))] + [(np.sin(q) * size * .56, np.cos(q) * size * .52) for q in w[::-1]]))
    return C.ngon(7, size * .62, .92, a0), [[a[i], a[i + 1], a[8 - i], a[9 - i]] for a in arcs for i in range(4)]


ICE = []


def leopard_wings(s):
    """wings of thick cut ice: seven long stepped blades, six short ones over their roots, deep blue rims and white ends"""
    c = _crest.Crest(s.parts, s.o.PID, deep=(34, 84, 200), sky=(92, 168, 246), light=(150, 212, 252), snow=(240, 250, 255))
    for e, n in ((1, "WingL"), (-1, "WingR")):
        for p, front, wide, row in ICE:
            c.quill(n, [q * (e, 1, 1) for q in p[::1]], front * (e, 1, 1), wide, ("deep", "sky") if not row else ("deep*1.2", "light"), bands=((.66, .84, "light"), (.84, 1.1, "snow")), thick=(.5, 1.0, 1))
    c.lay()


def leopard_parts(done):
    h = face()
    head_skin(done)
    ice = A(28, 70, 180), A(60, 128, 230), A(130, 200, 250), A(240, 250, 255)
    silver = A(112, 130, 190), A(204, 218, 246), A(250, 253, 255)
    g = C.Ground("Body")
    torc = [(.62, -1.95, 3.35), (.80, -2.05, 2.85), (.72, -2.15, 2.35), (.42, -2.25, 2.0), (0, -2.30, 1.86)]
    torc = curve(torc + [(-x, y, z) for x, y, z in torc[-2::-1]], 21)
    mid = A(0, -1.75, 2.62)
    out = [unit(A(q) - mid) for q in torc]
    torc = A([(g.hit(mid, o) if g.hit(mid, o) is not None else q) + o * .075 for q, o in zip(torc, out)])
    parts = {"Body": [tube(torc, np.full(21, .055), silver[1] * .92, (0, -1, .5), 6, 41, False)]}
    c = torc[10]
    set_, stone = C.jewel(c + A(0, -.03, -.06), unit(A(0, -1, .10)), (0, .10, 1), .21, (190, 130, 255), silver, 8, 1.35)
    parts["Body"] += set_
    for s, side in ((1, "L"), (-1, "R")):
        parts["LegF" + side] = C.lames("LegF" + side, s, -1.42, 2.92, .92, .56, (ice[1] * .8, ice[2], ice[3]), A(96, 178, 244), 3, .02)
    root, wrist, front, wings = A(.62, -.85, 3.15), A(1.55, -.70, 4.35), unit(A(.45, -.62, .55)), []
    arm = wrist - root
    wings += [C.crystal(root - arm * .16, arm, np.linalg.norm(arm) * 1.18, .30, (ice[0], ice[1], ice[2]), 6, .1), C.crystal(wrist - A(.10, .06, .22), (.30, -.42, .86), .92, .19, ice[1:], 6, .3), C.crystal(wrist - A(.0, .0, .12), (.72, -.30, .50), .62, .14, ice[1:], 6, .3),
              C.crystal(wrist - A(.1, -.02, .16), (-.28, -.45, .76), .60, .14, ice[1:], 6, .3)]
    ends = ((2.75, .10, 6.60), (3.35, .75, 6.25), (3.82, 1.45, 5.65), (3.95, 2.10, 4.95), (3.70, 2.55, 4.28), (3.15, 2.75, 3.72), (2.40, 2.70, 3.30))
    ICE.clear()                                             # the lines of its blades: leopard_wings()
    for row, (k1, wide, lift) in enumerate(((1.06, .86, 0), (.62, .66, .16))):
        for i, e in enumerate(ends if row == 0 else ends[:-1]):
            q = i / 6 if row == 0 else (i + .5) / 6
            e = A(e) if row == 0 else (A(ends[i]) + A(ends[i + 1])) / 2
            o = wrist * (1 - .90 * q) + root * .90 * q + front * lift
            d = (e - o) * k1
            t = np.linspace(0, 1, 6)[:, None]
            bow = A(.20, -.14, .26 - .22 * q) * np.linalg.norm(d) * .22
            p = o - d * .06 + d * 1.06 * t + bow * np.sin(np.pi * t) + front * (.05 * (i % 2))
            ICE.append((p, front, wide, row))
    lights = {n: [round_ear(h, s, (.60, 1.52, .46), (.34, -1, .18), .30, (222, 222, 244), (120, 104, 176))] for n, s in (("EarL", 1), ("EarR", -1))}
    for n, s in (("WingL", 1), ("WingR", -1)):
        parts[n] = wings if s > 0 else [mirror(q) for q in wings]
        lights[n + "Glow"] = [C.star4((A(e) * .62 + wrist * .38 + front * .20 + A(.06, -.04, .10)) * (s, 1, 1), front * (s, 1, 1), (0, 0, 1), k, (255, 255, 255)) for e, k in ((ends[1], .24), (ends[3], .24))]
    # where the rosettes lie: those of the flank and the haunch as they always were
    r = np.random.default_rng(6)
    parts["Body"].append(neck([h.at((0, 1.12, -.46)), h.at((0, 1.6, -.40)), (0, -2.10, 2.82), (0, -1.55, 2.60)], ((.60, .71), (.68, .75), (.80, .84), (.78, .80))))
    FLECKS.clear()
    for s, side in ((1, "L"), (-1, "R")):
        for part, row in (("Body", ((-.30, 2.34, .23), (.12, 2.64, .20), (.16, 2.10, .22), (.56, 2.38, .22), (-.22, 1.84, .16))), ("LegH" + side, ((1.44, 2.54, .22), (1.90, 2.68, .20), (1.72, 2.18, .20), (1.26, 2.12, .15)))):
            on = C.Ground(part)
            FLECKS.setdefault(part, []).extend((on.hit((0, y, z), (s, 0, 0)), A(s, 0, .02), k, rosette(r, k)) for y, z, k in row)
    got = {n: q if n.startswith("Wing") else C.grow(n, q)[n] for n, q in parts.items()}
    star = C.grow("HeadGlow", [])["HeadGlow"]               # clear of the plates of its brow
    for q in star:
        q["V"] = A(q["V"]) + h.R @ A(0, -.5, .86) * .035
    return dict(HeadGlow=star, BodyGlow=stone, **got, **lights)


HAIR["SnowLeopard"] = leopard_parts


def leopard_coat(s):
    snow, white, dusk = A(214, 214, 240), A(252, 252, 255), A(150, 146, 206)
    ice = lambda q: (np.abs(q[:, 0]) < .55) & (q[:, 1] > -1.25) & (q[:, 1] < .4) & (q[:, 2] > 3.2)               # the points of ice between its wings       # noqa: E731
    s.ground("Body|Leg..|Shin..", lambda q, d: np.where(ice(q)[:, None], mix((60, 140, 240), (214, 246, 255), go(q, 2, 3.2, 3.8)), mix(mix(dusk, snow, go(q, 2, .2, 1.5)), white, go(q, 2, 1.7, 3.3))), 1.1)
    r = np.random.default_rng(12)
    old = [q[0] for row in FLECKS.values() for q in row]
    # the same rosettes run on over neck, chest, shoulders and loins; on the lower legs single flecks
    for which, wide, ok in (("Body", .56, lambda p, n: n[2] > -.35 and (p[1] < -1.0 or p[2] > 2.78) and not (p[1] > -1.2 and abs(p[0]) < .8 and p[1] < .2)), ("LegF.", .54, lambda p, n: abs(n[2]) < .6 and p[2] < 1.30),
                            ("LegH.", .56, lambda p, n: abs(n[2]) < .7), ("Shin..", .42, lambda p, n: abs(n[2]) < .6 and p[2] > .55)):
        keep = old if which == "Body" else [p for n, row in FLECKS.items() if n.startswith("LegH") for p, *_ in row] if which == "LegH." else []
        row = [(p, n, r.uniform(.17, .22)) for p, n in scatter(s, which, lambda p: wide, ok, 3, keep, flat=.15 if which in ("Body", "LegH.") else 0)]               # noqa: B023
        if which in ("LegF.", "Shin.."):
            lay(s, which, [(p, n, k, [C.ngon(5, k * .42, 1.25, k * 60)]) for p, n, k in row], INK)
            continue
        row = [(p, n, k, rosette(r, k)) for p, n, k in row] + [q for part, was in FLECKS.items() if part.startswith(which[:4]) for q in was]
        lay(s, which, [(p, o, k, [m[0]]) for p, o, k, m in row], SLATE)
        lay(s, which, [(p, o, k, m[1]) for p, o, k, m in row], INK, lift=.017)
    # on the head single spots that grow smaller towards the nose
    h, row = face(), []
    def free(p, n):                                         # neither at the eye and its brow nor under the star
        x, y, z = in_head(p[None])[0]
        return 1.0 < y < 1.85 and z > -.55 and np.linalg.norm((x, y - 1.15, z - .42)) > .3 and np.linalg.norm((abs(x) - .56, y - .95, z - .05)) > .36
    for p, n in scatter(s, "Head", lambda p: .31 * h.k, free, 5):
        k = float(np.interp(in_head(p[None])[0, 1], (1.0, 1.8), (.060, .098))) * h.k
        row.append((p, n, k, [C.ngon(6, k, 1.25, k * 90)]))
    lay(s, "Head", row, INK)


def leopard_paint(s):
    leopard_coat(s)
    leopard_wings(s)


PAINT["SnowLeopard"] = leopard_paint

# ------------------------------------------------------------------------------------------------ AstroCat

BARE["AstroCat"] = {}
ALL["AstroCat"] = things_of("AstroCat", long=.88, nose=.96, size=.84)
NIGHT, INDIGO, NEBULA, PINK, PALE = A(38, 24, 108), A(76, 50, 190), A(150, 50, 206), A(240, 100, 220), A(255, 206, 250)


def astro_parts(done):
    h = face()
    head_skin(done)
    silver, cyan = (A(150, 146, 206), A(222, 222, 246), A(255, 255, 255)), A(255, 255, 255)
    top = lambda x, y, o=.0: h.at((x, y, np.interp(y, C.SIDE[:, 0], C.SIDE[:, 2]) + o - .10 * max(0, abs(x) - .30)))      # noqa: E731
    metal = []
    for s in (1, -1):
        for p, w in ((((.07, .93), (.30, 1.10), (.50, 1.42), (.58, 1.86)), .075), (((.05, 1.04), (.18, 1.24), (.30, 1.54), (.36, 1.92)), .055)):
            metal.append(blade([top(x * s, y, .05) for x, y in p], w * h.k, np.tile(h.R @ unit(A(.45 * s, -.25, 1)), (4, 1)), A(silver), .05, .5, .16, 0, (1, .84, .6), (.9, 1, 1.05)))
    out, up = h.R @ unit(A(0, -.70, .70)), h.R @ unit(A(0, .70, .70))
    c = top(0, .99, .06)
    drop_ = A([(0, -.30), (.11, -.06), (.15, .10), (.08, .24), (0, .32), (-.08, .24), (-.15, .10), (-.11, -.06)]) * h.k
    metal.append(C.plate(c, out, up, drop_, [(1, -.16), (1, .03), (.84, .065)], [silver[0], silver[2]], silver[1]))
    C.on_head(metal)
    got = {"HeadGlow": [C.star4(c + out * .10, out, up, .27 * h.k, cyan, .05)]}
    C.on_head([C.mark(h, ((.84 + .03 * i, -.24 - .12 * i), (1.06, -.21 - .12 * i), (1.34, -.13 - .12 * i)), (.010, .034, .008), NEBULA * 1.1, s) for s in (1, -1) for i in range(2)])
    for n, s in (("EarL", 1), ("EarR", -1)):
        got[n] = [C.ear(h.at((.46 * s, 1.52, .24)), h.at((.92 * s, 1.80, .86)), h.R @ A(.18 * s, -1, .30), .32 * h.k, (80, 60, 170), NEBULA, None, (.03 * s, 0, .05))]
    for tag, s, k, w in (("FL", 1, (1.08, -1.86, 1.42), (1.10, -2.78, .78)), ("FR", -1, (-1.10, -.66, 1.56), (-1.10, -1.06, .70))):
        k, w, part = A(k), A(w), "Shin" + tag
        q, (p, o, up_) = C.cuff(part, k + (w - k) * .60, w - k, .36, silver, (66, 48, 144), ("Leg" + tag,), .06)
        set_, stone = C.jewel(p, o, up_, .11, (90, 240, 255), silver)
        got[part] = C.grow(part, q + set_ + stone)[part]
        got["Leg" + tag] = C.grow("Leg" + tag, C.lames("Leg" + tag, s, -1.42 if s > 0 else -1.28, 3.04, .92, .56, silver, A(196, 194, 236), 3, .02))["Leg" + tag]
    r = np.random.default_rng(3)
    for n, s in (("Tail", 1), ("TailR", -1)):
        got[n + "Glow"] = []
        line = A([(.18, 2.10, 2.94), (.46, 2.80, 2.80), (.90, 3.40, 3.02), (1.28, 3.72, 3.66), (1.50, 3.76, 4.42), (1.72, 3.62, 5.14), (2.02, 3.36, 5.76)]) * (s, 1, 1)
        got[n] = B.tail(line, (.20, .28, .38, .46, .46, .32, .05), (INDIGO, INDIGO, NEBULA, PINK, PALE), [(.18, .26, NIGHT), (.40, .48, NIGHT)], None, m=10, up=(0, -1, .3))
        fat = lambda t: float(np.interp(t, np.linspace(0, 1, 7), (.20, .28, .38, .46, .46, .32, .05)))           # noqa: E731
        c = curve(line, 61)
        for t, side in ((.30, (0, -1, .2)), (.36, (s, .3, .1)), (.44, (.3 * s, 1, .1)), (.52, (.2 * s, -1, .2)), (.60, (s, -.3, 0)), (.66, (0, 1, .1)), (.74, (.2 * s, -1, .2)), (.80, (s, .4, 0))):
            way = unit(c[int(t * 60) + 1] - c[int(t * 60)])
            o = unit(A(side) - way * (A(side) @ way))
            got[n + "Glow"].append(C.star4(c[int(t * 60)] + o * fat(t) * 1.03, o, way, r.uniform(.13, .21), cyan, .05))
    got.update(C.grow("Body", [neck([h.at((0, 1.12, -.46)), h.at((0, 1.6, -.40)), (0, -2.0, 2.56), (0, -1.4, 2.50)], ((.62, .76), (.74, .80), (.86, .86), (.80, .78)))]))
    for n in ("Body", "BodyGlow", *[p + t for p in ("Star", "Leg") for t in ("FL", "FR", "HL", "HR")]):                     # the stars on flank and thighs lie over the plates
        for q in got.get(n, done[n]):
            if not q.get("skin"):
                q["V"] = A(q["V"]) + (.055 * np.sign(A(q["V"])[:, :1])) * (1, 0, 0)
    return got


HAIR["AstroCat"] = astro_parts


def astro_coat(s):
    s.ground("Body|Leg..|Shin..", lambda q, d: mix(NIGHT, INDIGO, go(q, 2, 1.0, 3.6)))
    # a milky way runs from the throat over flank and haunch into the tails
    ys = np.arange(-3.4, 2.7, .17)

    def cloud(k, ph):
        z = np.interp(ys, (-3.4, -2.0, -1.0, .1, 1.1, 2.3), (2.2, 2.35, 2.72, 2.72, 2.98, 2.80))
        w = np.interp(ys, (-3.4, -2.2, -.8, .4, 1.6, 2.4), (.80, .72, .36, .30, .44, .34)) * k
        up, low = z + w * (1 + .20 * np.sin(ys * 5.1 + ph) + .10 * np.sin(ys * 11)), z - w * (1 + .20 * np.sin(ys * 4.3 + 2 + ph) + .10 * np.sin(ys * 9.5))
        return [[(ys[i], low[i]), (ys[i + 1], low[i + 1]), (ys[i + 1], up[i + 1]), (ys[i], up[i])] for i in range(len(ys) - 1)]
    stamp(s, "Body|LegH.", cloud(1.0, 0), SIDE, lambda q: mix(NEBULA, INDIGO * 1.15, go(q, 1, -1.6, 2.6)))
    stamp(s, "Body|LegH.", cloud(.50, 1), SIDE, lambda q: mix(PINK, NEBULA * 1.1, go(q, 1, -2.0, 2.4)), lift=.018)


PAINT["AstroCat"] = astro_coat

# ------------------------------------------------------------------------------------------------ LaserPanther

BARE["LaserPanther"] = {}                                   # it had no fur; without it its claws would be drawn out to where the blades of its carved twin had ended
PANTHER = {}


def panther_things(a):
    """"Looks a little too much like a dog": a short broad muzzle. Its blades grow out of the shoulders again, they no longer hang in the air beside it"""
    things_of("LaserPanther", long=.74, nose=1.02, size=.94)(a)
    g, tips = C.Ground("Body", "LegFL", "LegFR"), {}
    for n, s in (("BladeL", 1), ("BladeR", -1)):
        del a.new[n]
        v = A([tuple(q) for q in a.parts[n].verts])
        used = A([v[i] for f in a.parts[n].faces for i in f])
        root = used[np.abs(used[:, 0]) < np.abs(used[:, 0]).min() + .12].mean(0)
        o = unit(A(.62 * s, .05, .78))
        q = g.hit((.66 * s, -1.02, 2.9), o)
        for m in (n, n + "Glow"):
            for w in a.parts[m].verts:
                w[:] = A(tuple(w)) + q + o * .10 - root
        PANTHER[n] = q, o
        tips[n] = max((A(tuple(w)) for w in a.parts[n + "Glow"].verts), key=lambda w: w[0] * s)                  # noqa: B023
    import _finish                                          # its cuts of light come from the points of the blades: these places go along
    was = _finish.save
    _finish.save = lambda *q, **k: was(*q, **{**k, "spots": {**(k.get("spots") or {}), **tips}})


ALL["LaserPanther"] = panther_things


def cheeks(h, coat, out=.80, top=-.36, low=-.76):
    """the broad cheeks of a cat, from the corner of the mouth back to the jaw"""
    got = []
    for s in (1, -1):
        rows = [(.92, .52, -.46, -.62), (1.10, .70, top - .03, low + .04), (1.40, out, top, low), (1.70, out - .04, top + .02, low + .04), (1.96, .60, top - .04, low + .14)]
        rings = [[h.at((x * s, y, z)) for x, z in ((.40, t), (x_ - .10, t), (x_, t - .10), (x_, b + .12), (x_ - .12, b), (.40, b))] for y, x_, t, b in rows]
        got.append(dict(B.loft(rings, [A(coat)] * 5), skin=True))
    return got


def panther_parts(done):
    h = face()
    coat, plate_, light = C.step()["full"](A(62, 56, 98)), A(108, 100, 158), A(255, 255, 255)
    got = C.laser_panther()                                 # its armour with the light in the seams
    head_skin(done)
    got["Body"] += [neck([h.at((0, 1.12, -.46)), h.at((0, 1.6, -.40)), (0, -2.35, 2.74), (0, -1.9, 2.70)], ((.64, .78), (.74, .82), (.70, .68), (.66, .62)), coat)]
    for n, (q, o) in PANTHER.items():                       # the socket of each blade
        got[n] = C.grow(n, [C.plate(q - o * .02, o, (0, 1, 0), C.ngon(6, .30, 1.25), [(1, -.12), (1, .06), (.80, .12)], [plate_ * .7, plate_ * 1.1], plate_)])[n]
    for n, s in (("EarL", 1), ("EarR", -1)):                # low round ears, light along their rims
        got[n] = [round_ear(h, s, (.56, 1.62, .46), (.34, -1, .20), .27, coat, (84, 40, 160), plate_)]
        f = unit(A(.34 * s, -1, .20))
        x = unit(np.cross((0, 0, 1.0), f))
        u, c, g = np.cross(f, x), A(.56 * s, 1.62, .46), np.radians(np.linspace(-8, 188, 13))
        line = [h.at(c + .27 * (x * np.cos(t) * .90 + u * np.sin(t) * .90 + f * .15)) for t in g]
        got[n + "Glow"] = [tube(line, np.full(13, .030) * h.k, light, h.R @ f, 5, 25, False)]
    C.on_head(cheeks(h, coat))
    return got


HAIR["LaserPanther"] = panther_parts

# ------------------------------------------------------------------------------------------------ BlazePanda

BARE["BlazePanda"] = {}
ALL["BlazePanda"] = C.ALL["BlazePanda"]


WRIST = []                                                  # where its cuffs burn: (leg, side, place, how high)


def blaze_parts(done):
    WRIST.clear()
    h = face()
    head_skin(done)
    white = A(255, 248, 232)
    hot, amber, flame, tip = A(255, 226, 130), A(255, 180, 58), A(255, 112, 28), A(206, 44, 22)

    def cheek(s, line, tone, high):
        ring = lambda k, o: [h.at(C.temple(m[0] + (y - m[0]) * k, m[1] + (z - m[1]) * k, s, o)) for y, z in line]      # noqa: E731
        m = np.mean(line, 0)
        return C.strips([ring(1, -.03), ring(1, high), ring(.90, high + .008)], [tone] * len(line), [(ring(.90, high + .008), tone)])
    paint, tear = [], A(128, 30, 34)
    for s in (1, -1):
        paint.append(cheek(s, ((1.05, -.25), (1.22, -.12), (1.46, -.16), (1.56, -.36), (1.44, -.58), (1.16, -.64), (.98, -.56)), white, .010))
        paint.append(cheek(s, ((.80, -.21), (.99, -.23), (1.03, -.42), (1.00, -.62), (.90, -.63), (.86, -.42)), tear, .024))
        q = h.at((.27 * s, .985, float(np.interp(.985, C.SIDE[:, 0], C.SIDE[:, 2])) + .004))
        paint.append(C.plate(q, h.R @ unit(A(.06 * s, -.55, .82)), h.R @ A(-.25 * s, .5, 1), C.ngon(9, .135 * h.k, .72, .2), [(1, -.10), (1, .030), (.84, .052)], [white * .92, white], white))
        line = [h.at((x * s, y, z)) for x, y, z in ((.52, 1.62, .34), (.66, 1.60, .10), (.70, 1.56, -.18), (.64, 1.48, -.46), (.46, 1.38, -.66))]
        ups = [h.R @ A(x * s, y, z) for x, y, z in ((.8, .5, .45), (1, .5, .1), (1, .5, -.2), (.8, .5, -.6), (.4, .4, -.9))]
        paint.append(B.crest(line, ups, A(.34, .56, .62, .52, .28) * h.k, (A(236, 200, 160), A(255, 240, 214), white), .12 * h.k, .30 * h.k, .42, .60))
    C.on_head(paint)
    out = dict(HeadGlow=[], Brow=[])
    for i, s in enumerate((1, -1)):
        crumb = C.gem(h.at((.33 * s, 1.24, .40)), .03, .03, amber)[0]                                           # blaze_fire()
        out["Brow"].append(crumb)
        out["HeadGlow"].append(crumb)
    out["TailFace"] = out["TailGlow"] = [C.gem(A(.85, 3.55, 5.20), .03, .03, amber)[0]]                       # blaze_fire()
    gold_ = A(186, 112, 34), A(246, 182, 62), A(255, 226, 136)
    for tag, s, k, w in (("FL", 1, (1.80, -1.45, 2.05), (1.80, -1.98, 1.02)), ("FR", -1, (-1.80, -1.05, 2.05), (-1.80, -1.32, 1.02))):
        k, w, part = A(k), A(w), "Shin" + tag
        at = k + (w - k) * .46
        q, (p, o, up) = C.cuff(part, at, w - k, .52, gold_, (96, 44, 40), ("Leg" + tag,), .09)
        set_, stone = C.jewel(p, o, up, .19, (255, 84, 32), gold_, 8, 1.1)
        out.update(C.grow(part, q + set_ + stone))
        out["Fist" + tag], out["Fist" + tag + "Glow"] = [], []
        g = C.Ground(part, "Leg" + tag)
        for i, (dy, L) in enumerate(((-.42, .80), (.02, 1.12), (.46, .84))):
            e = g.hit(at + A(0, dy, -.10), (s, 0, 0))
            if e is not None:
                crumb = C.gem(e, .03, .03, amber)[0]
                out["Fist" + tag].append(crumb)
                out["Fist" + tag + "Glow"].append(crumb)
                WRIST.append((tag, s, e, L))
    return dict(JawGlow=[C.tongue(h)], EarLGlow=[out["HeadGlow"].pop(0)], HeadFace=[C.gem(h.at((0, 1.2, -.3)), .03, .03, (190, 90, 100))[0]], JawFace=[C.gem(h.jaw.at((0, -.5, -.15)), .03, .03, (190, 90, 100))[0]], **out)


HAIR["BlazePanda"] = blaze_parts


def blaze_coat(s):
    """a fire runs down its back: tongues that lie back over the flanks, hottest along the spine"""
    orange = like((232, 104, 48), (250, 150, 70), (164, 54, 38), (196, 44, 12), (236, 92, 20), far=.24)
    red, sun = A(196, 44, 12), A(236, 92, 20)
    s.ground("Body|LegF.", lambda q, d: mix(red, sun, go(q, 2, 1.8, 4.6)), 1.1, only=orange)
    back = lambda y: float(np.interp(y, (-3.2, -2.0, -1.5, -.85, -.10, .65, 1.35, 1.9, 2.4), (5.2, 5.05, 5.28, 5.10, 4.58, 4.08, 3.68, 3.38, 3.1)))         # noqa: E731
    ys = np.arange(-3.2, 2.5, .3)
    # seen from above: a hot line along the spine, its tongues lie outwards and back
    for i_, (w, long, wide, tone) in enumerate(((9, 0, 0, A(255, 128, 16)), (.36, .85, .24, A(255, 184, 44)), (.10, .42, .13, A(255, 226, 110)))):
        shapes = [[(-w, y), (w, y), (w, y + .3), (-w, y + .3)] for y in ys]
        for i, y in enumerate(np.arange(-3.1, 2.2, .52)) if long else ():
            tall = long * (1, .62)[i % 2] * float(np.interp(y, (-2.6, -1.0, 1.6), (.8, 1.0, .75)))
            shapes += [q for s_ in (1, -1) for q in claw_mark((s_ * w * .7, y), (s_ * (w + tall * .72), y + tall * .80), wide, .14 * s_, 6)]
        stamp(s, "Body|LegF.", shapes, TOP, tone, lambda m, n: n[:, 2] > .55, only=orange, lift=.012 + .006 * i_)
    for i_, (deep, high, wide, tone, root) in enumerate(((.60, 1.70, .30, A(255, 128, 16), 0), (.14, 1.00, .20, A(255, 184, 44), .02))):
        shapes = over([(y, back(y) - deep) for y in ys], (0, 9))
        for i, y in enumerate(np.arange(-3.0, 2.0, .62)):   # tongues that lick back and down, a long and a short one in turns
            tall = high * (1, .66)[i % 2] * float(np.interp(y, (-2.6, -1.0, 1.6), (.9, 1.0, .72)))
            shapes += claw_mark((y + root, back(y) - deep + .08), (y + root + .62 * tall, back(y) - deep - tall), wide * (1, .84)[i % 2], .16 * (1, -1)[i % 2], 6)
        lift = .012 + .006 * i_
        stamp(s, "Body|LegF.", shapes, SIDE, tone, lambda m, n: ((np.abs(n[:, 0]) >= np.abs(n[:, 1])) | (m[:, 1] > -1)) & (n[:, 2] <= .55), only=orange, lift=lift)
        line = [(-2.6 + .4 * i, 4.98 - deep) for i in range(14)]
        front = over(line, (0, 9))
        for i, x in enumerate(np.arange(-2.4, 2.5, .40)):
            front += claw_mark((x, 5.06 - deep), (x + .10 * np.sign(x), 4.98 - deep - high * (.95, .58)[i % 2]), wide * .92, .10 * (1, -1)[i % 2], 6)
        stamp(s, "Body|LegF.", front, FRONT, tone, lambda m, n: (np.abs(n[:, 0]) < np.abs(n[:, 1])) & (n[:, 2] <= .55) & (m[:, 1] <= -1), only=orange, lift=lift)


def blaze_fire(s):
    """the fire at its tail's end: one flame round a core of light; two small ones on its brow, three tongues on each cuff"""
    c = _crest.Crest(s.parts, s.o.PID, fresh="TailFace TailGlow Brow FistFL FistFLGlow FistFR FistFRGlow", edge=(214, 58, 18), fire=(255, 128, 24), root=(255, 200, 60))
    c.torch("TailFace", "TailGlow", A(.85, 3.55, 5.20), (-.25, -.10, 1), 1.50, 1.25, h=c.h * .8)
    h = face()
    for x in (1, -1):
        c.torch("Brow", "HeadGlow", h.at((.33 * x, 1.24, .52)), h.R @ A(.16 * x, .20, 1), .74, .52, n=3, h=c.h * .56)
    for i, (tag, x, e, L) in enumerate(WRIST):
        up = unit(A(.34 * x, .10 + .22 * (i % 3 - 1), 1))
        n = A(x, 0, 0)
        n = unit(n - up * (n @ up))
        c.tongue("Fist" + tag, "Fist" + tag + "Glow", e + A(.10 * x, 0, -.16), np.stack([n, np.cross(up, n), up], 1), L * 1.12, .56 * L ** .5, .22 * (i % 3 - 1) * x, lick=0, h=c.h * .72, shape="bud")
    c.lay()


def blaze_paint(s):
    blaze_coat(s)
    blaze_fire(s)


PAINT["BlazePanda"] = blaze_paint

for _n in HAIR:                                             # closed pieces that look inwards are turned round, as in _fix_cats.py
    HAIR[_n] = lambda done, f=HAIR[_n]: (lambda got: [C.outwards(q) for q in got.values()] and got)(f(done))
