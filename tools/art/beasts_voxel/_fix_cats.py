"""_fix_cats: what the audit of 30 December repaired on the cats, dogs, foxes and bears (qa/detail/audit/found_cats.md). ALL = after its things are on, HAIR = whole parts laid by hand, OWN = settings.
The craft is that of the lion (CosmicLion.py) and of the wolf (_manes.py): hard wedges that walk over a body of their own. Coat is that body along any line, so each creature has its own mane."""
import os
import sys

import numpy as np
from mathutils import Vector

import _blocks as K
import _fit
from _voxel import A, blade, curve, sheet, side_tone, tube, turn, unit

K.VOXEL = True                                              # the recipes of these creatures leave away what the steps would break
NOW = dict(air=None, faces=[], sinks=[], own={})                    # the creature that is being built: its parts (they get their last form later, so HAIR finds the finished skin in them), the frames of its new faces


def step():
    return K.main.__globals__                               # _step.py runs as the main file: it cannot be imported


# ------------------------------------------------------------------------------------------------ hair

class Coat:
    """a body for hair along a line: rows = (y, z of its middle, half width, up, down) from the face to the back, in the frame o, R, k (the world if not told)"""
    def __init__(self, rows, seed=1, o=(0, 0, 0), R=None, k=1.0):
        self.m, self.r, self.o, self.R, self.k = A(rows), np.random.default_rng(seed), A(o), np.eye(3) if R is None else R, k
        d = np.gradient(self.m[:, :2], axis=0)
        self.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.m[:, :2], axis=0), axis=1))]
        self.way = d / np.linalg.norm(d, axis=1, keepdims=True)
        self.long = self.s[-1]

    def skin(self, s, g, out=0.0):
        """s = how far along the line, g = the way round it, 0 is up"""
        f = lambda c: np.interp(s, self.s, c)                                                                   # noqa: E731
        y, z, rx, up, down = (f(self.m[:, i]) for i in range(5))
        w = unit(A(f(self.way[:, 0]), f(self.way[:, 1])))
        c, v = np.cos(g), np.sin(g)
        q = down + (up - down) * (.5 + .5 * np.clip(c * 1.6, -1, 1))
        over = A(0, -w[1], w[0])
        return A(0, y, z) + A(v * rx, 0, 0) + over * c * q + unit(A(v / rx, 0, 0) + over * c / q) * out

    def core(self, s0, s1, tone, n=6, sink=.17):
        """the dark ground under the hair"""
        return self.put(sheet([[self.skin(s, g, -sink) for g in 2 * np.pi * np.arange(16) / 16] for s in np.linspace(s0, s1, n)], np.tile(A(tone), (n, 16, 1))))

    def put(self, q):
        q["V"] = q["V"] @ self.R.T * self.k + self.o
        return q

    def lock(self, s, g, long, lift, twist=0.0, fall=(88, 74, 42, 18, 2), more=18, n=7, root=-.16, power=.8):
        """one lock walks over the coat; fall = how steeply it hangs, from the throat over the sides to the crown; more = by how much it falls more towards its point -> places, the way it looks at each"""
        p, ups, e = [], [], 1e-3
        for i in range(n):
            t, q = i / (n - 1), self.skin(s, g)
            S, G = (self.skin(s + e, g) - q) / e, (self.skin(s, g + e) - q) / e
            N = unit(np.cross(S, G))
            N = N if N @ (q - self.skin(s, g, -.1)) > 0 else -N
            p.append(q + N * (root + (lift - root) * t ** power))
            ups.append(N)
            a = np.radians(np.interp(np.cos(g), (-1, -.5, 0, .5, 1), fall) + more * t) + twist
            w = unit(A(0, np.interp(s, self.s, self.way[:, 0]), np.interp(s, self.s, self.way[:, 1])))
            d = w * np.cos(a) + self.R.T @ A(0, 0, -1) * np.sin(a)
            d = unit(d - N * (d @ N)) * long / (n - 1)
            ds, dg = np.linalg.solve(A([(S @ S, S @ G), (S @ G, G @ G)]) + np.eye(2) * 1e-6, A(d @ S, d @ G))
            s, g = float(np.clip(s + ds, -.4, self.long)), g + dg
        return A(p), A(ups)

    def lay(self, p, u, wide, tones, light=1.0, high=.20, thick=.13, tip=None, run=(.70, 1.0, 1.06), shade=(1.0, .80, .52)):
        r, n = self.r, u[len(u) // 2]
        light = light * r.uniform(.93, 1.08) * (.88 + .12 * n[2])
        return self.put(blade(p, wide, u, A(tones) * light, thick, .28 if r.random() < .7 else .72, high, r.uniform(.35, 1) * (1 if r.random() < .75 else -1) if tip is None else tip, shade, run))

    def round(self, s, n, half, long, wide, lift, tones, skip=None, sizes=(.78, 1.0, 1.0, 1.24), shift=0.0, bend=None, **k):
        """one round of locks; skip(angle) = where none stands; bend(p, u, i) = its own form"""
        out, r = [], self.r
        for i in range(n):
            g = np.radians(-half + 2 * half * (i + shift + .25) / n) + r.normal() * .045
            if skip and skip(g):
                continue
            big = r.choice(sizes)
            p, u = self.lock(s + r.normal() * .05, g, long * big * r.uniform(.90, 1.10), lift * r.uniform(.6, 1.6), np.radians(r.normal() * 5), **k)
            a = np.radians(r.normal() * 8)
            u = unit(u * np.cos(a) + np.cross(unit(np.gradient(p, axis=0)), u) * np.sin(a))
            if bend:
                p, u = bend(p, u, i)
            t = tones(i, g) if callable(tones) else tones
            out.append(self.lay(p, u, wide * (.74 + .26 * big) * r.uniform(.90, 1.12), t))
        return out


def brush(line, rounds, seed=3, bend=None, high=.20, thick=.08):
    """a tail: rounds of wedges along a line. rounds = (where on it 0 to 1, how many, length, how far out, half width, colours)"""
    r, out, line = np.random.default_rng(seed), [], curve(A(line), 61)
    for at, n, long, wide_, w, tones in rounds:
        c = int(at * 60)
        way = unit(line[min(60, c + 8)] - line[max(0, min(c, 56))])
        side = unit(np.cross(way, (0, 0, 1.0) if abs(way[2]) < .85 else (0, -1.0, 0)))
        top = np.cross(side, way)
        for i in range(n):
            g = 2 * np.pi * (i + r.normal() * .10) / n + at * 9
            d, S = side * np.cos(g) + top * np.sin(g), long * r.uniform(.86, 1.14)
            f = np.linspace(0, 1, 6)
            run = [line[c] + (line[min(60, c + int(24 * v))] - line[c]) * .7 + way * S * v * .55 for v in f]
            p = A(run) + d * (.06 + wide_ * (.62 * np.sin(np.pi * np.clip(f * .8, 0, 1)) ** .8 + .75 * f ** 1.6))[:, None]
            u = np.tile(d, (6, 1))
            if bend:
                p, u = bend(p, u, i)
            t = tones(i) if callable(tones) else tones
            out.append(blade(p, w * r.uniform(.9, 1.1), u, A(t) * r.uniform(.93, 1.08) * (.88 + .12 * d[2]), thick, .28 if r.random() < .7 else .72, high, r.uniform(.35, 1) * (1 if r.random() < .75 else -1), (1.0, .80, .52), (.74, 1.0, 1.06)))
    return out


def zigzag(size, seed=5):
    """a lock bent like lightning: two hard kinks to the sides"""
    r = np.random.default_rng(seed)

    def bend(p, u, i):
        d = np.gradient(p, axis=0)
        x = unit(np.cross(d, u))
        k = np.interp(np.linspace(0, 1, len(p)), (0, .34, .62, 1), (0, 1, -.75, .55)) * size * np.linalg.norm(p[-1] - p[0]) * (1 if r.random() < .5 else -1) * r.uniform(.7, 1.2)
        return p + x * k[:, None], u
    return bend


# ------------------------------------------------------------------------------------------------ the face

def slab(p, q, up, wide, thick, tone, ends=(1, 1)):
    """a straight bar with hard edges from p to q; up = across it, thick = along the third way; ends = its width at both"""
    p, q = A(p), A(q)
    d = unit(q - p)
    u = unit(A(up) - d * (A(up) @ d))
    n = np.cross(d, u)
    V, F, C = [], [], []
    c = [e + u * a * wide * k + n * b * thick for e, k in ((p, ends[0]), (q, ends[1])) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m = np.mean(c, 0)
    for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        w = A([c[i] for i in f])
        N = unit(np.cross(w[1] - w[0], w[2] - w[0]))
        if N @ (w.mean(0) - m) < 0:
            w, N = w[::-1], -N
        F.append(tuple(range(len(V), len(V) + 4)))
        V += list(w)
        C += [A(tone) * side_tone(N[None])[0]] * 4
    return dict(V=A(V), F=F, C=np.clip(C, 0, 255), U=np.zeros((len(V), 2)), smooth=False, shared=True)


ANGRY, MILD = ((.150, .700, .105), (.640, 1.085, .305)), ((.200, .775, .245), (.600, 1.040, .285))


def measured(a, tones, w=1.0, snout=None):
    """gives a creature whose own kit made its face the measured one too: its old skull goes, what sits on it moves over"""
    f, j = a.b.head, a.b.jaw
    clay = f.clay
    while hasattr(clay, "clay"):
        clay = clay.clay
    f.tags = ("L", "R")
    for m in clay.forms:
        if m["part"] in ("Head", "Jaw"):
            m["lion"] = True
    for n in ("Head", "Jaw", "HeadFace", "JawFace"):
        p = a.parts[n]
        hard = {i for q in a.pieces(n) for i in q[0]} if n == "Head" else set()
        a.out(n, [i for i in range(len(p.faces)) if i not in hard])
    step()["FACES"].append(dict(h=f, j=j, T={n: t if np.ndim(t) == 2 else (t,) * 3 for n, t in tones.items()}, w=w, hinge=(0, -.32, -.2), snout=snout and [(snout,) * 3]))


def faces(a, brow=None, more=None, at=ANGRY, look=None, **own):
    """the measured face of the lion without the plates on its forehead: it had looked like a visor on every head that has no mane over it. brow = the colour of the slanting bar over the eye;
    at = where that bar runs, look = other values for cat_face (rows of the eye, gape), more = what else is put on the face; own = the measures of LIONS in _step.py for this one"""
    g = step()
    pid = sys.argv[sys.argv.index("--") + 1]
    if own:
        g["LIONS"][pid] = own
    NOW["own"] = g["LIONS"][pid]
    here = os.path.dirname(os.path.abspath(__file__))
    for n in ("_kit", "_face"):
        sys.modules.get("voxel" + n) or g["_load"]("voxel" + n, os.path.join(here, n + ".py"))
    m = sys.modules["voxel_face"]
    was = m.cat_face

    def cat_face(an, hinge, more=more, **k):
        h, part = was(an, hinge, **{**k, "crown": False, **(look or {})}), k.get("part", "Head")
        h.ops = [q for q in h.ops if not (q[0] == "box" and not q[5] and q[1][2, 1] > .18 and q[1][1, 0] > .7)]     # pads and bands of the brow
        if brow is not None:
            for s in (1, -1):
                e = A(s, 1, 1)
                an.add(part, slab(h.at(A(at[0]) * e), h.at(A(at[1]) * e), h.R @ A(-.10 * s, .35, 1), .062 * h.k, .050 * h.k, brow, (.86, 1.0)))
        sink = dict(V=A([h.at((0, 1.4, -.1)), h.at((.02, 1.4, -.1)), h.at((0, 1.42, -.1))]), F=[(0, 1, 2)], C=np.full((3, 3), 90.0), U=np.zeros((3, 2)), smooth=False, shared=True)      # hair that turns with the head goes in here later
        chin = {n: v.copy() if hasattr(v, "copy") else v for n, v in sink.items()}
        chin["V"] = A([h.jaw.at(q) for q in ((0, -.6, -.2), (.02, -.6, -.2), (0, -.62, -.2))])
        an.add(part, sink)
        an.add(k.get("jaw", "Jaw"), chin)
        for f, q, tone in ((h, ((0, -.010, -.24), (0, -.010, -.53)), "nose"), (h.jaw, ((0, -1.335, -.06), (0, -1.335, -.27)), "pale")):       # on a large head one looked through the split of lip and chin
            an.add(part if f is h else k.get("jaw", "Jaw"), slab(f.at(q[0]), f.at(q[1]), f.R @ A(1, 0, 0), .024 * h.k, .018 * h.k, an.tones[tone]))
        an.add(k.get("jaw", "Jaw"), slab(h.jaw.at((0, -1.27, -.018)), h.jaw.at((0, -.36, -.018)), h.jaw.R @ A(1, 0, 0), .40 * h.k, .008 * h.k, an.tones["mouth"], (.70, 1)))      # the floor of the mouth: coarser steps had stood through it
        if more:
            more(an, h, part)
        NOW["faces"].append((an, h))
        NOW["sinks"].append((sink, chin))
        return h
    m.cat_face = cat_face


def on_head(pieces, i=0, jaw=False):
    """hair that belongs to a head with a new face, or to its jaw"""
    s, h = NOW["sinks"][i][jaw], NOW["faces"][i][1]
    outwards(pieces)
    for q in pieces:
        bent(h, q, jaw)
        n = len(s["V"])
        s["F"] = s["F"] + [tuple(int(v) + n for v in f) for f in q["F"]]
        for c in "VCU":
            s[c] = np.vstack([s[c], q[c]])


def bent(h, q, jaw=False):
    """the muzzle of a dog is longer and narrower than the lion's (lion_faces in _step.py): what is laid on it in the lion's measures goes along"""
    f, y0, o = (h.jaw, -.33, NOW["own"]) if jaw else (h, .755, NOW["own"])
    v = (A(q["V"]) - f.o) @ f.R / f.k
    v[:, 0] *= 1 - (1 - o.get("nose", 1)) * np.clip((y0 - v[:, 1]) / .8, 0, 1.1)
    v[:, 1] = np.where(v[:, 1] < y0, y0 - (y0 - v[:, 1]) * o.get("long", 1), v[:, 1])
    q["V"] = v @ f.R.T * f.k + f.o
    return q


def tongue(h, light=(255, 255, 255)):
    """a tongue that glows lies just over the painted one"""
    at = lambda x, y, z: h.jaw.at((x, y, z))                                                                    # noqa: E731
    return bent(h, tube([at(0, -.25, .052), at(0, -.45, .052), at(0, -.68, .034), at(0, -.95, .044), at(0, -1.09, .095)], A([(.120, .085), (.130, .089), (.120, .080), (.090, .059), (.030, .036)]) * h.k, light, h.jaw.R @ A(0, 0, 1), 8, 9), True)


def strips(rows, tones, caps=()):
    """hard faces between rings of corners: rows[i][k], tones[k] = the colour of the strip from corner k to k + 1 (one, or one for each row)"""
    V, F, C, m, mid = [], [], [], len(rows[0]), np.mean([q for r in rows for q in r], 0)
    for i in range(len(rows) - 1):
        for k in range(m):
            q = A([rows[i][k], rows[i][(k + 1) % m], rows[i + 1][(k + 1) % m], rows[i + 1][k]])
            N = unit(np.cross(q[2] - q[0], q[3] - q[1]))
            t = tones[k]
            c = [t[i], t[i], t[i + 1], t[i + 1]] if np.ndim(t) > 1 else [t] * 4
            F.append(tuple(range(len(V), len(V) + 4)))
            V += list(q)
            C += [A(x) * side_tone(np.abs(N)[None])[0] for x in c]
    for r, t in caps:
        F.append(tuple(range(len(V), len(V) + len(r))))
        N = unit(np.cross(A(r[1]) - r[0], A(r[2]) - r[0]))
        V += [A(q) for q in r]
        C += [A(t) * side_tone(np.abs(N)[None])[0]] * len(r)
    V = A(V)
    vol = sum(np.dot(V[f[0]] - mid, np.cross(V[f[i]] - mid, V[f[i + 1]] - mid)) for f in F[:(len(rows) - 1) * m] for i in range(1, len(f) - 1))
    if vol < 0:
        F = [f[::-1] for f in F]
    return dict(V=V, F=F, C=np.clip(C, 0, 255), U=np.zeros((len(V), 2)), smooth=False, shared=True)


def ear(root, tip, front, wide, coat, inner, dark=None, bow=(0, 0, 0), torn=None, deep=.42, t=(-.12, .10, .34, .62, .84, 1), w=(.78, .92, 1.0, .74, .42, .03)):
    """a pointed ear in hard facets, a hollow with a rim round it in front, a ridge behind; dark = the colour of its last third, bow = how its middle stands aside, torn = it ends there"""
    root, tip = A(root), A(tip)
    d = unit(tip - root)
    f = unit(A(front) - d * (A(front) @ d))
    x, t, w = np.cross(d, f), A(t), A(w)
    if torn:
        n = int((t < torn).sum()) + 1
        t, w = np.r_[t[:n - 1], torn], np.r_[w[:n - 1], np.interp(torn, t, w)]
    rows = []
    for a, k in zip(t, w):
        c, k = root + (tip - root) * a + A(bow) * 4 * a * (1 - a), k * wide
        rows.append([c - x * k, c - x * k * .70 + f * .03 * wide, c - f * .30 * k, c + x * k * .70 + f * .03 * wide, c + x * k, c - f * deep * k * 1.6])
    if torn:                                                # a ragged edge
        for k, a in enumerate((-.10, .06, -.14, .10, -.06, .02)):
            rows[-1][k] = rows[-1][k] + d * a * wide * 2
    run = lambda c: [A(dark) if dark is not None and a > .66 else A(c) for a in t]                              # noqa: E731
    return strips(rows, [run(coat), run(A(inner) * .92), run(inner), run(coat), run(A(coat) * .92), run(A(coat) * .84)], [(rows[-1], A(inner) * .7)] if torn else [])


def plate(c, out, up, line, steps, tones, cap):
    """a plate or a stone with an outline: line = (across, up) places, steps = (size, height) of its rings from the skin outwards, tones = one for each ring's wall, cap = its face"""
    o = unit(A(out))
    x = unit(np.cross(A(up), o))
    u, line = np.cross(o, x), A(line)
    rows = [[A(c) + x * a * k + u * b * k + o * h for a, b in line] for k, h in steps]
    n = len(line)
    q = strips(rows, [[A(t) for t in [*tones, tones[-1]]]] * n, [(rows[-1], cap)])
    return q


def ngon(n, r, long=1.0, turn_=0.0):
    a = 2 * np.pi * np.arange(n) / n + turn_
    return np.stack([np.sin(a) * r, np.cos(a) * r * long], 1)


def spot(ground, p, out, line, tone, up=(0, 0, 1), high=.014):
    """a mark in the coat: a thin plate that lies on the highest step under it"""
    o = unit(A(out))
    x = unit(np.cross(A(up), o))
    u, line = np.cross(o, x), A(line)
    got = [ground.hit(A(p) + x * a + u * b, o) for a, b in np.vstack([line, line * .5, [(0, 0)]])]
    if any(q is None for q in got):
        return []
    h = A([q @ o for q in got])
    if np.ptp(h) > .16:                                     # it would bridge a whole edge
        return []
    c = A(got[-1]) - o * (got[-1] @ o) + o * h.max()
    return [plate(c, o, up, line, [(1, -np.ptp(h) - .02), (1, high)], [A(tone) * .9], tone)]


def bands(rows, tones):
    """a ring in hard steps: rows[i] = the corners of one round, from the inner edge outside round to the inner edge again, tones[i] = the colour of the wall between round i and i + 1"""
    R, m = A(rows), len(rows[0])
    walls = [[A([R[i - 1][k], R[i - 1][(k + 1) % m], R[i][(k + 1) % m], R[i][k]]) for k in range(m)] for i in range(len(R))]          # the first one shuts the ring, only to tell its inside from its outside
    mid = R.reshape(-1, 3).mean(0)
    vol = sum(np.dot(q[0] - mid, np.cross(q[a] - mid, q[a + 1] - mid)) for w in walls for q in w for a in (1, 2))
    out = []
    for w, t in zip(walls[1:], tones):
        V, C = [], []
        for q in w:
            q = q if vol > 0 else q[::-1]
            V += list(q)
            C += [A(t) * side_tone(np.abs(unit(np.cross(q[2] - q[0], q[3] - q[1])))[None])[0]] * 4
        out.append(dict(V=A(V), F=[tuple(range(4 * k, 4 * k + 4)) for k in range(m)], C=np.clip(C, 0, 255), U=np.zeros((4 * m, 2)), smooth=False, shared=True))
    return out


def cuff(part, at, way, high, metal, strap, near=(), wide=.075, n=16, front=(0, -1, 0), rim=.24, gap=.02, size=1.0):
    """a cuff that is made round the finished limb: at = a place on its middle line, way = down the limb. metal = (dark, middle, light), strap = the colour between its two rims
    -> its pieces, and the place, the way out and the way up at its front, for a stone or a buckle"""
    a, d = NOW["air"], unit(A(way))
    f = unit(A(front) - d * (A(front) @ d))
    u, v, c = np.cross(d, f), f, A(at)
    P = np.vstack([_fit.dense(_fit.skin_faces(a, n_)) for n_ in (part, *near)])
    got = _fit.skin_hull(P, c, d, u, v, high, size)
    assert got is not None, "no limb inside the cuff of " + part
    mid, r = got
    g = np.linspace(-np.pi, np.pi, n, endpoint=False) + np.pi / n
    rad = _fit.wanted(_fit.hull2(np.stack([r * np.cos(_fit.ROUNDS), r * np.sin(_fit.ROUNDS)], -1)), g)
    rad = np.maximum(rad, (np.roll(rad, 1) + np.roll(rad, -1)) / 2) + gap
    o = c + u * mid[0] + v * mid[1]
    row = lambda t, k: [o + d * high * t + (u * np.cos(q) + v * np.sin(q)) * (w + k) for q, w in zip(g, rad)]      # noqa: E731
    h = rim / 2
    prof = [(-.5, -.04), (-.5, wide), (-.5 + h, wide * 1.35), (-.5 + rim, wide), (-.5 + rim, wide * .45), (.5 - rim, wide * .45), (.5 - rim, wide), (.5 - h, wide * 1.35), (.5, wide), (.5, -.04)]
    tones = [metal[0], metal[2], metal[1], metal[0], strap, metal[0], metal[2], metal[1], metal[0]]
    q = np.interp(np.pi / 2, g, rad)
    return bands([row(*w) for w in prof], tones), (o + v * (q + wide * .45), v, -d)


def recuff(tag, k, w, t, high, metal, strap, wide=.07):
    """a new cuff in the place of the kit's, which only fitted the slimmer leg; its buckle and what hangs from it go along to the new front"""
    a, part, k, w = NOW["air"], "Shin" + tag, A(k), A(w)
    p = a.parts[part]
    got = sorted(a.pieces(part), key=lambda q: -max(q[3] - q[2]))
    a.out(part, got[0][0])                                  # the old ring
    q, (front, o, up) = cuff(part, k + (w - k) * t, w - k, high, metal, strap, ("Leg" + tag,), wide)
    rest = a.pieces(part)
    if rest:
        b = max(rest, key=lambda q: q[3][0] - q[2][0])      # the buckle, the widest
        by = front + o * .035 - b[1]
        for i in sorted({i for r in rest for j in r[0] for i in p.faces[j]}):
            p.verts[i] = Vector(A(tuple(p.verts[i])) + by)
    return grow(part, q)


def skirt(part, at, way, n, long, wide, tones, near=(), out=.22, seed=2, arc=(-180, 180), front=(0, -1, 0), size=1.0, high=.2, sag=(0, 0, -1)):
    """locks that hang all round a limb: at = a place on its middle line, way = to where they hang; arc = how far round, seen from the front"""
    a, d, r = NOW["air"], unit(A(way)), np.random.default_rng(seed)
    f = unit(A(front) - d * (A(front) @ d))
    u, v, c = np.cross(d, f), f, A(at)
    P = np.vstack([_fit.dense(_fit.skin_faces(a, n_)) for n_ in (part, *near)])
    mid, rad = _fit.skin_hull(P, c, d, u, v, high, size)
    o, got = c + u * mid[0] + v * mid[1], []
    for i in range(n):
        g = np.radians(90 + arc[0] + (arc[1] - arc[0]) * (i + .5 + r.normal() * .1) / n)
        w = u * np.cos(g) + v * np.sin(g)
        k = np.interp(np.arctan2(np.sin(g), np.cos(g)), np.r_[_fit.ROUNDS, np.pi], np.r_[rad, rad[0]])
        t, L = np.linspace(0, 1, 5)[:, None], long * r.uniform(.82, 1.16)
        go = unit(d + A(sag) * .35)
        p = o + w * (k - .07) + go * L * t + w * out * L * np.sin(np.pi * .7 * t) - d * .06
        got.append(blade(p, wide * r.uniform(.88, 1.12), np.tile(w, (5, 1)), A(tones) * r.uniform(.94, 1.07) * (.9 + .1 * w[2]), .08, .28 if r.random() < .7 else .72, .20, r.uniform(-.9, .9), (1.0, .80, .52), (.74, 1.0, 1.06)))
    return got


def fire(at, up, n, long, wide, spread, tones, seed=1, look=None):
    """a small fire: tongues that stand round one place and lean out of each other's way -> [tongues], [light]"""
    r, d, t = np.random.default_rng(seed), unit(A(up)), np.linspace(0, 1, 6)
    x = unit(np.cross(d, (0, 1.0, 0) if abs(d[1]) < .9 else (1.0, 0, 0)))
    y, got, light = np.cross(d, x), [], []
    for i in range(n):
        g, k = 2 * np.pi * i / n + r.normal() * .2, 0 if i == 0 else 1
        w = x * np.cos(g) + y * np.sin(g)
        L = long * (1.0 if not k else r.uniform(.55, .82))
        p = A(at) + w * (spread * k * (.55 + .75 * np.sin(np.pi * .8 * t)))[:, None] + d * (L * t)[:, None] + (y * np.cos(g) - x * np.sin(g)) * (.08 * L * np.sin(2 * np.pi * t))[:, None]
        got.append(blade(p, wide * (1.1 if not k else .9), np.tile(w if k else y, (6, 1)), A(tones), .06, .4, .24, r.uniform(-.6, .6), (1.0, .93, .80), (.95, 1.0, 1.0)))
        if i % 2:
            q = p + w * .05 + d * .02
            light.append(blade(A(at) + (q - A(at)) * .74, wide * .42, np.tile(w, (6, 1)), (255, 255, 255), .04, .5, .1, 0))
    return got, light


def round_ears(inner, k=.70, at=(.62, 1.46, .37), rot=(-20, 38, 22)):
    """the round ears of the lion, in steps, for a more= of faces()"""
    def more(an, h, part):
        an.tones["ear"] = tuple(inner)
        for tag in "LR":
            an.ear(h, tag, at, k=k, rot=rot)
    return more


def cuffs(legs, metal, strap, wide=.07, plain=None, thick=.5):
    """new cuffs for several legs: legs = {FL: (knee, wrist, where between them, how high), ...}; plain = the metal of those without a strap (the hind ones)"""
    out = {}
    for tag, (k, w, t, high) in legs.items():
        k, w, part = A(k), A(w), "Shin" + tag
        a = NOW["air"]
        a.out(part, [j for q in a.pieces(part) for j in q[0]])
        m, st = (plain, plain[1]) if plain and tag[0] == "H" else (metal, strap)
        q, _ = cuff(part, k + (w - k) * t, w - k, high, m, st, ("Leg" + tag,), wide, size=thick)        # thick = how far the limb reaches: a slanting ring must not take the paw for it
        out.update(grow(part, q))
    return out


def jewel(at, out, up, r, tone, metal, n=8, long=1.25):
    """a cut stone in its setting -> [setting], [stone]"""
    return ([plate(at - A(out) * .03, out, up, ngon(n, r * 1.42, long), [(1, 0), (1, .06), (.82, .10)], [metal[0], metal[2]], metal[1])],
            [plate(at + A(out) * .05, out, up, ngon(n, r, long), [(1, 0), (1, .05), (.55, .10)], [A(tone) * .8, A(tone)], A(tone) * 1.12)])


def lames(part, s, y, z, wide, high, metal, face, n=3, lean=0.0, near=(), step=.80, tight=.92, drop=.50):
    """plates that overlap down a shoulder and lie on it: shields with a rim, bent round the limb. y, z = the middle of the uppermost one's top edge"""
    g, out = Ground(part, *near), []
    for i in range(n)[::-1]:
        k = tight ** i
        w, h = wide * k, high * k
        c = A(0, y + lean * i, z - high * step * i - h * .5)
        line = A([(-1, .92), (-.80, 1.06), (0, 1.12), (.80, 1.06), (1, .92), (1.0, -.30), (.62, -.86), (0, -1.10), (-.62, -.86), (-1.0, -.30)]) * (w / 2, h / 2)
        got = [g.hit(c + A(0, a, b), (s, 0, 0)) for a in np.linspace(-.42, .42, 5) * w for b in np.linspace(-.42, .42, 5) * h]
        got = A([q for q in got if q is not None])
        assert len(got) > 8, "no skin under the plate"
        M = np.stack([np.ones(len(got)), got[:, 1] - c[1], got[:, 2] - c[2], (got[:, 1] - c[1]) ** 2], 1)
        f = np.linalg.lstsq(M, got[:, 0] * s, rcond=None)[0]
        f[3] = np.clip(f[3], -drop, -.12)
        f[0] += np.max(got[:, 0] * s - M @ f)
        o = unit(A(s, -f[1] * s * 0, -f[2] * 1.0))
        lift = .030 * (n - i)

        def ring(q, up_):
            return [A(s * (f[0] + f[1] * a * q + f[2] * b * q + f[3] * (a * q) ** 2 + up_ + lift), c[1] + a * q, c[2] + b * q) for a, b in line]      # noqa: B023
        rows = [ring(1, -.10 - lift), ring(1, .055), ring(.95, .075), ring(.80, .075), ring(.78, .045)]
        q = bands(rows, [metal[0], metal[2], metal[2], metal[0]])
        inner = ring(.79, .046)
        cap = strips([ring(.79, .02), inner], [face] * len(line), [(inner, face)])
        out += q + [cap]
    return out


def put_in(a, part, piece):
    """a piece of _voxel.py goes into a part that hovers: those leave the creature before HAIR is asked"""
    V, C = A(piece["V"]), A(piece["C"])
    for f in piece["F"]:
        for i in range(1, len(f) - 1):
            t = [f[0], f[i], f[i + 1]]
            a.into(part, [([tuple(v) for v in V[t]], C[t], [(0.0, 0.0)] * 3)])


def stripes(ground, s, lines, wide, tone, up=(0, 0, 1), at=(0, 0, 0), size=1.0, thick=.02):
    """painted stripes that run out into points: lines = [[(y, z), ...], ...] seen from the side"""
    out = []
    for q in lines:
        n = len(q)
        k = np.interp(np.linspace(0, 1, n), (0, .4, 1), (.75, 1, .06))
        out += ground.crack(at, (s, 0, 0), up, [[(y * s, z, w) for (y, z), w in zip(q, k)]], wide, tone, size, thick)
    return out


def star4(c, out, up, r, tone, thick=.05, points=4, inner=.28):
    return sys.modules["voxel_kit"].star(A(c), unit(A(out)), A(up), r, thick, tone, points, inner)


def silk(size, seed=7):
    """a long lock swings out once and turns up at its point"""
    r = np.random.default_rng(seed)

    def bend(p, u, i):
        t, L = np.linspace(0, 1, len(p)), np.linalg.norm(p[-1] - p[0])
        x = unit(np.cross(np.gradient(p, axis=0), u))
        g = (1 if r.random() < .5 else -1) * r.uniform(.6, 1.1)
        return p + u * (size * L * (t ** 3 - .25 * np.sin(np.pi * t)))[:, None] + x * (size * .55 * L * np.sin(1.6 * np.pi * t) * g)[:, None], u
    return bend


def puff(c, size, R, head, foot, bevel=.15):
    """one block of a cloud with soft edges, white above and violet below, as the clouds of the game (film_clouds.py)"""
    h, V, F = A(size) / 2, [], []
    b = min(h) * 2 * bevel
    at = {}
    for s in np.ndindex(2, 2, 2):
        g = A([1 if v else -1 for v in s])
        for ax in range(3):
            q = g * h
            q = q - g * b * (np.arange(3) != ax)
            at[(*s, ax)] = len(V)
            V.append(q)
    for ax in range(3):
        u, v = (ax + 1) % 3, (ax + 2) % 3
        for e in (0, 1):
            ring = []
            for a, d in ((0, 0), (1, 0), (1, 1), (0, 1)):
                s = [0, 0, 0]
                s[ax], s[u], s[v] = e, a, d
                ring.append(at[(*s, ax)])
            F.append(ring if e else ring[::-1])
        for a in (0, 1):                                    # the edges that run along ax
            for d in (0, 1):
                s0, s1 = [0, 0, 0], [0, 0, 0]
                s0[ax], s1[ax] = 0, 1
                s0[u] = s1[u] = a
                s0[v] = s1[v] = d
                F.append([at[(*s0, u)], at[(*s1, u)], at[(*s1, v)], at[(*s0, v)]])
    for s in np.ndindex(2, 2, 2):
        F.append([at[(*s, 0)], at[(*s, 1)], at[(*s, 2)]])
    V = A(V)
    for i, f in enumerate(F):
        n = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])
        if n @ V[f].mean(0) < 0:
            F[i] = f[::-1]
    W = V @ A(R).T
    k = np.clip(W[:, 2] / max(W[:, 2].max(), 1e-6) * .5 + .5, 0, 1)[:, None]
    C = A(foot) * (1 - k) + A(head) * k
    return dict(V=W + A(c), F=[tuple(int(v) for v in f) for f in F], C=np.clip(C, 0, 255), U=np.zeros((len(V), 2)), smooth=True, shared=True)


def grow(part, pieces):
    """a part as it is, with something more on it"""
    return {part: step()["pieces_of"](NOW["air"].parts[part]) + pieces}


class Ground:
    """the finished skin of some parts, to lay things on"""
    def __init__(self, *names):
        self.t = _fit.tree(NOW["air"], [n for n in names if n in NOW["air"].parts])

    def hit(self, p, out, far=3.0):
        """where the skin lies under the place p, seen against `out`"""
        o = unit(A(out))
        q, n, *_ = self.t.ray_cast(Vector(A(p) + o * far), Vector(-o), 2 * far)
        return None if q is None else A(tuple(q))

    def crack(self, p, out, up, lines, wide, tone, size=1.0, thick=.035, whole=0):
        """lines of light that lie in the skin: lines = [[(across, up, how wide), ...], ...] in the plane that looks along `out`;
        whole = how wide it looks round for steps: it stays above the highest of them, so that no step cuts it"""
        o = unit(A(out))
        x = unit(np.cross(A(up), o))
        u, got = np.cross(o, x), []
        for line in lines:
            q = A(line)
            t = np.linspace(0, len(q) - 1, 3 * (len(q) - 1) + 1)
            q = np.stack([np.interp(t, np.arange(len(q)), c) for c in q.T], 1)
            w = [self.hit(A(p) + x * a * size + u * b * size, o) for a, b, _ in q]
            if whole:
                at = [A(p) + x * a * size + u * b * size for a, b, _ in q]
                n = len(q)
                near = [[self.hit(m + (x * i + u * j) * whole, o) for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))] for m in at]
                top = A([max([v @ o for v in r if v is not None], default=np.nan) for r in near])
                ok = ~np.isnan(top)
                if ok.mean() < .7:
                    continue
                top = np.interp(np.arange(n), np.flatnonzero(ok), top[ok])
                top = A([top[max(0, i - 1):i + 2].max() for i in range(n)])
                w = [m + o * (t - m @ o) for m, t in zip(at, top)]
            if any(v is None for v in w):
                continue
            h = A([v @ o for v in w])
            h = np.maximum(h, np.maximum(np.r_[h[1:], h[-1]], np.r_[h[0], h[:-1]]))      # over a step it stays on the higher side
            w = A([v + o * (a - v @ o + .012) for v, a in zip(w, h)])
            r = np.c_[q[:, 2] * wide * 1.414, np.full(len(q), thick * 1.414)]
            tt, nn, ss = unit(np.gradient(w, axis=0)), o, None
            ss = unit(np.cross(tt, nn))
            rows = [[v + a * k[0] * .7 - o * k[1] * .7, v - a * k[0] * .7 - o * k[1] * .7, v - a * k[0] * .7 + o * k[1] * .3, v + a * k[0] * .7 + o * k[1] * .3] for v, a, k in zip(w, ss, r)]
            got.append(sheet(rows, np.tile(A(tone), (len(rows), 4, 1)), False))
        return got


def crystal(root, way, long, r, tones, n=6, slant=.35):
    """a prism that grows a little wider and ends in a slanting point; hard facets, tones from foot to point"""
    p, d = A(root), unit(A(way))
    x = unit(np.cross(d, (0, 0, 1.0) if abs(d[2]) < .9 else (0, 1.0, 0)))
    y = np.cross(x, d)
    a = 2 * np.pi * np.arange(n) / n
    ring = lambda t, k, off=0: [p + d * long * t + y * r * off + (x * np.cos(q) + y * np.sin(q)) * r * k for q in a]      # noqa: E731
    rows, at = [ring(-.12, .74), ring(.30, .92), ring(.70, 1.0), ring(1.0, .06, slant)], (0, .45, .75, 1)
    V, F, C = [], [], []
    c = np.stack([np.interp(at, np.linspace(0, 1, len(tones)), q) for q in A(tones).T], 1)
    for i in range(3):
        for k in range(n):
            q = [rows[i][k], rows[i + 1][k], rows[i + 1][(k + 1) % n], rows[i][(k + 1) % n]]
            m = unit(np.cross(q[2] - q[0], q[3] - q[1]))
            F.append(tuple(range(len(V), len(V) + 4)))
            V += q
            light = .88 + .16 * m[2] + (.12 if k % 2 else -.04)
            C += [c[i] * light, c[i + 1] * light, c[i + 1] * light, c[i] * light]
    return dict(V=A(V), F=F, C=np.clip(C, 0, 255), U=np.zeros((len(V), 2)), smooth=False, shared=True)


def hanging(c, rows, tones, bend=None, sway=.16):
    """the ruff on throat and chest hangs in layers to one point: rows = (y, how many, half width, height, length, half width of a lock)"""
    out = []
    for y, n, half, z, long, wide in rows:
        for i in range(n):
            x = half * (-1 + 2 * (i + .5) / n) + c.r.normal() * .02
            o, q = unit(A(x * .55, -1, 0)), np.linspace(0, 1, 6)[:, None]
            p, u = A(x, y, z + .35 * (x / half) ** 2) + unit(A(-x * .10, sway + .05 * c.r.normal(), -1)) * q * long * c.r.uniform(.85, 1.15) * (1 - .4 * abs(x) / half), np.tile(o, (6, 1))
            if bend:
                p, u = bend(p, u, i)
            out.append(c.lay(p + o * .12 * np.sin(np.pi * q * .8), u, wide * c.r.uniform(.9, 1.1), tones(i, x) if callable(tones) else tones))
    return out


# ------------------------------------------------------------------------------------------------ the creatures

def strip(a, *parts):
    """takes the kit's own soft hair and its painted strokes off a part; what the creature wears stays"""
    for n in parts:
        if n in a.parts:
            hard = {j for q in a.pieces(n) for j in q[0]}
            a.out(n, [j for j in range(len(a.parts[n].faces)) if j not in hard])


def ribbon(pts, wide, tone, up, thick=.03, m=None):
    """a flat painted line with a hard edge that lies on the skin"""
    w = np.broadcast_to(A(wide), len(pts))
    return tube(pts, np.c_[w * 1.414, np.full(len(pts), thick * 1.414)], tone, up, n=4, m=m or 2 * len(pts), smooth=False)


SIDE = A([(.56, .27, .01, .43, -.20), (.76, .30, .0, .455, -.20), (.90, .41, .235, .535, -.13), (1.03, .47, .315, .61, -.10), (1.20, .51, .38, .655, -.10), (1.42, .53, .40, .675, -.10), (1.95, .52, .41, .66, -.10)])


def temple(y, z, s=1, out=.0):
    """a place on the side of the new face (its measures: core in _face.py) at the depth y and the height z"""
    xt, zt, xw, zw = (np.interp(y, SIDE[:, 0], SIDE[:, i]) for i in (1, 2, 3, 4))
    return A(((xt + (xw - xt) * np.clip((zt - z) / (zt - zw), 0, 1)) + out) * s, y, z)


def mark(h, line, wide, tone, s=1, thick=.022):
    """a painted stroke that lies flat on the side of the new face: line = (y, z)"""
    n = unit(np.cross(temple(line[1][0], line[1][1] - .1) - temple(line[1][0], line[1][1] + .1), A(0, 1, 0)))
    n = n * np.sign(n[0])
    return ribbon([h.at(temple(y, z, s, .006)) for y, z in line], A(wide) * h.k, tone, h.R @ (n * (s, 1, 1)), thick * h.k)


def gleam(h, tone=(255, 255, 255), long=.36, z=.10):
    """the light that runs back from the corner of each eye lies on the temple"""
    return [mark(h, ((1.10, z), (1.10 + long * .5, z + long * .20), (1.10 + long, z + long * .55)), (.044, .034, .005), tone, s) for s in (1, -1)]


def forelock(h, tones, rows=((1.14, 6, .40, .52), (1.32, 7, .47, .66), (1.54, 7, .52, .78)), seed=2, rise=.30, wide=.084, gap=0.0):
    """short hair that lies back over the crown, row over row, so that no forehead is a bare slab: rows = (where it begins, how many, how far to the sides, how long)"""
    r, out = np.random.default_rng(seed), []
    for j, (y, n, half, long) in enumerate(rows):
        for i in range(n):
            x = half * (-1 + 2 * (i + .5) / n) + r.normal() * .012
            if abs(x) < gap:
                continue
            z = float(np.interp(y, SIDE[:, 0], SIDE[:, 2])) - .05 - .10 * (x / .5) ** 4
            t, L = np.linspace(0, 1, 5), long * r.uniform(.88, 1.12)
            p = np.stack([x + (x * .35 + r.normal() * .02) * t, y + L * t, z + .05 + (rise * L + .05 * j) * np.sin(np.pi / 2 * t ** .8)], 1)
            u = np.tile(unit(A(x * .7, -.35, 1)), (5, 1))
            out.append(blade([h.at(q) for q in p], wide * h.k * r.uniform(.9, 1.12), u @ h.R.T, A(tones[j]) * r.uniform(.94, 1.07), .05, .28 if r.random() < .6 else .72, .20, r.uniform(-.8, .8), (1.0, .82, .55), (.80, 1.0, 1.06)))
    return out


def gem(c, r, high, tone, n=6, turn_=.3):
    """a cut stone with two points -> (stone, the band of light round its middle)"""
    a = 2 * np.pi * np.arange(n) / n + turn_
    ring = lambda k, z: [A(c) + A(np.cos(q) * r * k, np.sin(q) * r * k, z * high) for q in a]                      # noqa: E731
    rows = [ring(.02, -1), ring(.82, -.34), ring(1, 0), ring(.82, .34), ring(.02, 1)]
    V, F, C = [], [], []
    for i in range(4):
        for k in range(n):
            q = [rows[i][k], rows[i][(k + 1) % n], rows[i + 1][(k + 1) % n], rows[i + 1][k]]
            m = unit(np.cross(q[2] - q[0], q[3] - q[1]))
            F.append(tuple(range(len(V), len(V) + 4)))
            V += q
            C += [A(tone) * (.80 + .30 * m[2] + (.14 if k % 2 else 0))] * 4
    return (dict(V=A(V), F=F, C=np.clip(C, 0, 255), U=np.zeros((len(V), 2)), smooth=False, shared=True),
            sheet([ring(1.03, -.07), ring(1.12, -.05), ring(1.12, .05), ring(1.03, .07)], np.full((4, n, 3), 255.0), False, True, (False, False)))


def LunarWolf(a):
    measured(a, dict(light=((240, 244, 255), (214, 220, 244), (150, 152, 212)), coat=(198, 204, 236), nose=(46, 36, 100), pit=(24, 16, 48), gum=(118, 38, 90), tongue=(240, 100, 156), tooth=(252, 248, 238)))
    faces(a, brow=(84, 70, 190), long=1.30, nose=.70, size=.86)
    a.out("Head", list(range(len(a.parts["Head"].faces))))
    a.out("HeadGlow", list(range(len(a.parts["HeadGlow"].faces))))
    a.lift("Crescent", (0, .02, .34), motion="reign")       # clear of ears and forelock, also when it tips
    for n in ("ShinFL", "ShinFR"):                          # rivets beside the greaves, links that hung through the ground
        a.out(n, [j for q in a.pieces(n) if len(q[0]) == 44 or len(q[0]) == 48 and q[1][2] < .3 for j in q[0]])


def lunar_wolf():
    """its mane is the one of _manes.py; here a face as clear as that of its kin: a dark blaze from nose to brow, the moon stone in a setting of silver, a forelock that runs into the crest"""
    h = NOW["faces"][0][1]
    night, violet, lilac, moon, white, iron = A(52, 38, 122), A(98, 78, 186), A(150, 144, 214), A(196, 198, 240), A(244, 246, 255), (A(62, 60, 104), A(120, 118, 176), A(196, 198, 236))
    top = lambda x, y, o=.0: h.at((x, y, np.interp(y, SIDE[:, 0], SIDE[:, 2]) + o))                              # noqa: E731
    c, out, up = top(0, 1.02, .02), h.R @ unit(A(0, -.62, .78)), h.R @ unit(A(0, .78, .62))
    on = [ribbon([h.at(p) for p in ((0, .17, .055), (0, .50, .035), (0, .80, .035))], A(.070, .050, .045) * h.k, violet * .9, h.R @ A(0, 0, 1), .02)]
    on += [plate(c, out, up, ngon(8, .150 * h.k, 1.2, .39), [(1, -.12), (1, .04), (.82, .08)], [iron[0], iron[2]], iron[1])]
    on_head(on + forelock(h, ((lilac, moon), (violet, lilac, moon), (night, violet, lilac)), ((1.24, 6, .42, .48), (1.40, 7, .48, .64), (1.60, 7, .52, .80)), 6, .30, .084))
    stone = plate(c + out * .07, out, up, ngon(8, .105 * h.k, 1.2, .39), [(1, 0), (1, .035), (.6, .08)], [(255, 255, 255)] * 2, (255, 255, 255))
    ears = {n: [ear(h.at((.42 * s, 1.54, .32)), h.at((.78 * s, 2.10, 1.24)), h.R @ A(.4 * s, -1, .3), .23 * h.k, moon, violet)] for n, s in (("EarL", 1), ("EarR", -1))}
    return dict(HeadGlow=[stone] + gleam(h), **ears)


def SparkWolf(a):
    faces(a, brow=(40, 62, 160), long=1.30, nose=.72, size=.86)
    strip(a, "Head", "HeadGlow", "Jaw", "EarL", "EarR")
    a.out("Body", a.pick("Body", (-1, -.2, 3.53), (1, 9, 9), True))     # the kit's hackles lay on the back like a board: the crest runs on instead
    RUNES[:] = [q[1] for q in a.pieces("Runes") if len(q[0]) > 30]                                              # flat discs, which are bars from the side
    for n in ("ShinFL", "ShinFR"):                          # the knee plates were half sunk into the legs, the cuffs stood off them
        a.out(n, [j for q in a.pieces(n) for j in q[0]])


RUNES = []


def spark_wolf():
    """hackles like lightning: stiff locks with hard kinks, night at the root, electric at the point, bolts between them"""
    h = NOW["faces"][0][1]
    night, storm, volt, ice, white, gold = A(20, 28, 88), A(34, 66, 178), A(120, 214, 255), A(168, 196, 236), A(240, 247, 255), A(255, 230, 40)
    c = Coat([(-3.30, 3.30, .70, .70, .80), (-3.00, 3.30, .92, .92, .98), (-2.60, 3.24, 1.10, 1.10, 1.18), (-2.10, 3.16, 1.20, 1.18, 1.30), (-1.55, 3.10, 1.24, 1.14, 1.30), (-.95, 3.06, 1.18, .98, 1.12), (-.30, 3.05, 1.02, .78, .95), (.6, 3.05, .84, .62, .76)], 5)
    hair, bolts, kink, sharp = [c.core(.02, 2.6, night * .8)], [], zigzag(.055), dict(high=.24)
    dark, mid = (night, night * 1.1, storm), (night, storm, volt)
    bare = lambda w: lambda g: abs(g) < w                                                                       # noqa: E731
    for j, (s, n, half, long, wide, lift, tones) in enumerate(((2.15, 13, 118, 1.35, .200, .30, dark), (1.80, 15, 134, 1.65, .205, .36, mid), (1.42, 15, 146, 1.75, .205, .40, mid), (1.06, 15, 150, 1.70, .200, .40, mid), (.72, 14, 150, 1.45, .185, .34, mid))):
        hair += c.round(s, n, half, long, wide, lift, tones, shift=.5 * (j % 2), bend=kink, skip=bare(.60) if j > 3 else None)
    for s, n, half, long, wide, lift in ((.46, 13, 150, 1.30, .170, .26), (.24, 14, 150, 1.05, .150, .20), (.04, 13, 150, .75, .125, .15)):           # the ruff of ice behind the cheeks
        hair += c.round(s, n, half, long, wide, lift, (ice * .8, ice, white), bend=zigzag(.03), skip=bare(1.05))
    t = np.linspace(0, 1, 7)
    for k, y in enumerate(np.linspace(-2.80, 1.62, 21)):    # the crest stands up in bolts, from between the ears down to the loins; every fourth is all light
        for x0 in (0,) if k % 2 else (-.17, .17):
            tall, back = np.interp(y, (-2.8, -2.0, .2, 1.6), (.86, 1.16, .66, .34)) * c.r.uniform(.86, 1.14), np.interp(y, (-2.8, .6, 1.6), (.72, .92, .70)) * c.r.uniform(.9, 1.1)
            o = c.skin(np.interp(y, c.m[:, 0], c.s), x0 * .8) if y < .5 else A(x0, y, 3.52)
            glow = not x0 and k % 4 == 1 and y < .6
            p = o - A(0, 0, .22) + np.stack([x0 * 2.6 * t ** 1.3 + c.r.normal() * .05 * t, back * t ** 1.4, (tall * (1.12 if glow else 1) + .22) * np.sin(np.pi / 2 * t ** .9)], 1)
            p[:, 1] += np.interp(t, (0, .34, .62, 1), (0, .15, -.13, .10)) * tall
            d = np.gradient(p, axis=0)
            u = unit(np.stack([np.full(7, .9 if x0 >= 0 else -.9), -d[:, 2] * .4, d[:, 1] * .4], 1))
            (bolts if glow else hair).append(c.lay(p, u, (.085 if glow else .150) * np.interp(y, (-2.7, .55, 1.6), (1, .85, .6)), (gold,) if glow else (night, storm, volt), 1.04, .30, .05 if glow else .07, .3 if x0 >= 0 else -.3))
    for y, n, half, z, long, wide in ((-1.95, 7, .80, 2.40, 1.15, .20), (-2.30, 6, .74, 2.55, 1.20, .19), (-2.62, 5, .56, 2.66, 1.05, .18), (-2.90, 4, .38, 2.70, .80, .15)):      # throat and chest
        for i in range(n):
            x = half * (-1 + 2 * (i + .5) / n)
            out, q = unit(A(x * .55, -1, 0)), np.linspace(0, 1, 6)[:, None]
            p, u = kink(A(x, y, z + .35 * (x / half) ** 2) + unit(A(-x * .10, .16, -1)) * q * long * c.r.uniform(.85, 1.15) * (1 - .4 * abs(x) / half), np.tile(out, (6, 1)), i)
            hair.append(c.lay(p + out * .12 * np.sin(np.pi * q * .8), u, wide, (ice * .72, ice, white)))
    tail = [tube([(0, 1.85, 3.05), (0, 2.6, 3.10), (0, 3.4, 3.40), (0, 3.95, 4.05), (0, 4.25, 4.8)], [.24, .27, .26, .22, .10], [night] * 5, n=8, m=11)]
    line = [(0, 1.80, 3.10), (0, 2.70, 3.08), (0, 3.55, 3.45), (0, 4.05, 4.20), (0, 4.25, 5.15)]
    tail += brush(line, ((.02, 7, 1.10, .30, .17, dark), (.16, 8, 1.35, .40, .19, dark), (.32, 8, 1.45, .46, .20, mid), (.48, 8, 1.45, .46, .20, mid), (.64, 8, 1.40, .40, .19, mid), (.80, 6, 1.25, .28, .17, (storm, volt * .8, white))), 4, zigzag(.05, 3))
    for p in ([(0, 3.1, 3.3), (.45, 3.9, 3.30), (.75, 4.75, 3.45)], [(0, 3.7, 3.7), (-.45, 4.4, 4.1), (-.70, 5.1, 4.65)]):      # it branches
        tail += brush(p, ((.0, 5, .85, .18, .14, dark), (.35, 5, .80, .16, .13, mid), (.70, 4, .70, .08, .11, (storm, volt, white))), 6, zigzag(.05, 4))
    on_head([ribbon([h.at(p) for p in ((0, .17, .055), (0, .50, .035), (0, .80, .035))], A(.075, .055, .05) * h.k, night * 1.3, h.R @ A(0, 0, 1), .02)] + forelock(h, (ice, (storm, ice * .9), (night, storm, volt))))
    stones = [gem(m, .19, .42, (52, 96, 214)) for m in RUNES]
    ears = {n: [ear(h.at((.42 * s, 1.52, .32)), h.at((.76 * s, 2.24, 1.10)), h.R @ A(.4 * s, -1, .35), .22 * h.k, storm * 1.2, ice * .92, night, torn=q)] for n, s, q in (("EarL", 1, None), ("EarR", -1, .74))}
    silver, legs = (A(112, 124, 168), A(204, 214, 240), A(255, 255, 255)), {}
    for tag, k, w in (("FL", (.90, -1.45, 1.66), (.92, -2.30, .84)), ("FR", (-.90, -.75, 1.64), (-.92, -.82, .74))):
        k, w = A(k), A(w)
        q, (p, o, up) = cuff("Shin" + tag, k + (w - k) * .56, w - k, .38, silver, (44, 48, 104), ("Leg" + tag,), .06)
        set_, stone = jewel(p, o, up, .11, (120, 206, 255), silver)
        legs.update(grow("Shin" + tag, q + set_ + stone))
    return dict(Mane=hair, ManeGlow=bolts, Tail=tail, HeadGlow=gleam(h), **ears, **legs, Runes=[q for q, _ in stones], RunesGlow=[q for _, q in stones])


def RimeWolf(a):
    faces(a, brow=(226, 240, 255), long=1.26, nose=.78, size=.86)
    strip(a, "Head", "HeadGlow", "Jaw")
    a.out("Body", a.pick("Body", (-1, 0, 3.70), (1, 9, 9), True))
    for n in ("LegHL", "LegHR"):                            # the splinters on its haunches lay there like seeds
        a.out(n, [j for j, q in enumerate(a.parts[n].cols) if np.reshape(q, (-1, 3)).mean(0)[1] > 140 and np.reshape(q, (-1, 3)).mean(0)[2] > 190])


def rime_wolf():
    """the mane of the winter: few, broad and heavy locks that hang down like frozen curtains, slate at the root and white with rime at the ends, icicles between them"""
    h = NOW["faces"][0][1]
    slate, steel, frost, rime, ice, cyan = A(28, 38, 82), A(48, 70, 132), A(126, 172, 226), A(244, 250, 255), A(150, 214, 250), A(90, 190, 246)
    c = Coat([(-3.62, 3.80, .84, .74, .84), (-3.30, 3.78, 1.12, 1.02, 1.14), (-2.85, 3.62, 1.36, 1.22, 1.42), (-2.25, 3.40, 1.52, 1.30, 1.62), (-1.60, 3.20, 1.62, 1.30, 1.66), (-.95, 3.08, 1.54, 1.16, 1.46), (-.2, 3.0, 1.32, .92, 1.20), (.8, 2.96, 1.04, .74, .95)], 8)
    heavy = dict(fall=(88, 82, 62, 34, 6), more=22, sizes=(.84, 1.0, 1.0, 1.16))
    bare = lambda w: lambda g: abs(g) < w                                                                      # noqa: E731
    dark, mid, pale = (slate, slate, steel, frost), (slate, steel, frost, rime), (steel, frost, rime, rime)
    hair = [c.core(.02, 3.0, slate * .75)]
    for j, (at, n, half, long, wide, lift, tones) in enumerate(((2.55, 11, 118, 1.70, .270, .30, dark), (2.12, 12, 134, 2.10, .285, .36, mid), (1.66, 12, 146, 2.30, .290, .40, mid), (1.22, 12, 150, 2.20, .280, .38, mid), (.82, 12, 150, 1.80, .255, .32, mid))):
        hair += c.round(at, n, half, long, wide, lift, tones, shift=.5 * (j % 2), skip=bare(.62) if j > 3 else None, **heavy)
    for at, n, long, wide, lift, tones in ((.50, 11, 1.35, .215, .24, pale), (.24, 12, 1.05, .180, .18, pale), (.0, 12, .80, .150, .13, pale)):
        hair += c.round(at, n, 150, long, wide, lift, tones, skip=bare(1.0), **heavy)
    t = np.linspace(0, 1, 6)
    for k, y in enumerate(np.linspace(-2.75, 1.75, 12)):    # over the hump of its shoulders lie the longest ones, plate over plate, down to the tail
        for x0 in (0,) if k % 2 else (-.34, .34):
            f = np.interp(y, (-2.75, -1.4, .3, 1.75), (.95, 1.25, .95, .70))
            o = (c.skin(np.interp(y, c.m[:, 0], c.s), x0 * .75) if y < .6 else A(x0 * .8, y, np.interp(y, (.6, 1.75), (3.72, 3.62)))) - A(0, 0, .14)
            p = o + np.stack([x0 * .55 * t, 1.18 * f * t * c.r.uniform(.92, 1.1), .62 * f * np.sin(np.pi / 2 * t ** .8)], 1)
            d = np.gradient(p, axis=0)
            hair.append(c.lay(p, unit(np.stack([np.full(6, x0 * .9), -d[:, 2], d[:, 1]], 1)), .25 * f, mid, 1.03, .22, .10))
    hair += hanging(c, ((-2.30, 6, 1.10, 2.55, 1.45, .25), (-2.70, 6, 1.02, 2.85, 1.55, .24), (-3.05, 5, .76, 3.02, 1.35, .22), (-3.32, 4, .50, 3.05, 1.0, .19)), mid)
    for x, y, z, long in ((.0, -2.95, 1.75, .62), (.42, -2.75, 1.80, .80), (.86, -2.35, 1.95, .62), (1.32, -1.75, 2.05, .74), (1.50, -1.05, 2.05, .56), (1.38, -.35, 2.15, .66)):
        for s in (1, -1)[:2 if x else 1]:                   # icicles under it
            hair.append(crystal((x * s, y, z), (x * .06 * s, .04, -1), long, .085, (cyan, ice, rime), 5, 0))
    line = [(0, 1.90, 3.05), (.05, 2.70, 2.95), (.25, 3.45, 2.45), (.48, 4.15, 2.12), (.62, 4.95, 2.22)]
    tail = [tube(line, [.28, .34, .32, .24, .10], [slate] * 5, n=8, m=11)]
    tail += brush(line, ((.02, 7, 1.20, .30, .23, dark), (.17, 8, 1.45, .40, .25, dark), (.33, 8, 1.55, .46, .26, mid), (.50, 8, 1.45, .44, .25, mid), (.66, 7, 1.25, .34, .23, pale), (.82, 5, .90, .18, .20, (ice, rime, rime))), 5)
    skin, legs = Ground("LegHL", "LegHR"), {}
    for s, n in ((1, "LegHL"), (-1, "LegHR")):              # ice has grown out of its haunches, one cluster a side
        got = []
        for y, z, way, long, r in ((1.62, 2.80, (.55, .50, .95), .92, .150), (1.38, 2.70, (.75, .05, .85), .66, .120), (1.86, 2.62, (.70, 1.0, .55), .70, .125), (1.58, 2.52, (.95, .55, .20), .46, .100)):
            q = skin.hit((0, y, z), (s, 0, 0))
            if q is not None:
                got.append(crystal(q - A(.06 * s, 0, 0), A(way) * (s, 1, 1), long, r, (cyan * .72, cyan, ice, rime)))
        legs.update(grow(n, got))
    top = lambda x, y: h.at(A(x, y, np.interp(y, SIDE[:, 0], SIDE[:, 2]) + .012))                                # noqa: E731
    paint = [ribbon([h.at(p) for p in ((0, .16, .06), (0, .46, .035), (0, .80, .04))], A(.10, .085, .10) * h.k, rime, h.R @ A(0, 0, 1), .025)]
    for i in range(3):                                      # three claws once met its left brow
        paint.append(ribbon([top(.20 + .11 * i, .93), top(.215 + .11 * i, 1.06), top(.22 + .11 * i, 1.22)], A(.010, .030, .008) * h.k, (255, 150, 168), h.R @ A(0, -.35, 1), .02))
    on_head(paint + forelock(h, ((steel, frost), (slate * 1.2, steel, frost), (slate, steel, frost, rime)), ((1.30, 5, .42, .62), (1.46, 6, .48, .78), (1.64, 6, .53, .92)), 3, .26, .105))
    at = lambda x, y, z: h.at((x, y, z))                                                                        # noqa: E731
    ears = {n: [ear(at(.40 * s, 1.55, .34), at(.72 * s, 2.10, 1.06), h.R @ A(.35 * s, -1, .2), .20 * h.k, steel, frost, None, torn=q)] for n, s, q in (("EarL", 1, .72), ("EarR", -1, None))}
    return dict(Mane=hair, Tail=tail, HeadGlow=gleam(h), **legs, **ears)


def MagmaHound(a):
    faces(a, brow=(40, 28, 44), long=1.18, nose=.84, size=.84, tusk=(1.25, 1.1))
    strip(a, "Head", "HeadGlow", "Jaw")
    for n in ("ShinFL", "ShinFR", "ShinFLGlow", "ShinFRGlow"):           # its cuffs were half in the legs: new ones are made round them
        if n in a.parts:
            a.out(n, [j for q in a.pieces(n) for j in q[0]])


def flames(size=.9, seed=4):
    """a lock becomes a tongue of fire: it rises towards its point and sways once"""
    r = np.random.default_rng(seed)

    def bend(p, u, i):
        t, L = np.linspace(0, 1, len(p)), np.linalg.norm(p[-1] - p[0])
        x = unit(np.cross(np.gradient(p, axis=0), u))
        return p + A(0, 0, 1) * (size * L * r.uniform(.35, .65) * t ** 1.8)[:, None] + x * (.10 * L * np.sin(2 * np.pi * t) * (1 if r.random() < .5 else -1))[:, None], u
    return bend


def magma_hound():
    """its mane is a fire: tongues in rounds that all rise to their points, yellow at the root, red at the end, light between them"""
    h = NOW["faces"][0][1]
    white, gold, amber, red, dark = A(255, 226, 130), A(255, 180, 58), A(255, 118, 26), A(214, 48, 20), A(120, 22, 26)
    coal, lava = A(44, 32, 50), A(255, 122, 30)
    c = Coat([(-2.78, 3.86, .86, .78, .84), (-2.42, 3.84, 1.14, .98, 1.10), (-2.00, 3.74, 1.30, 1.06, 1.20), (-1.50, 3.60, 1.38, 1.02, 1.22), (-.90, 3.44, 1.32, .88, 1.08), (-.20, 3.34, 1.06, .66, .90), (.6, 3.3, .9, .5, .8)], 6)
    fire, lick = dict(fall=(60, 42, 18, 0, -8), more=-6, sizes=(.72, 1.0, 1.0, 1.28)), flames()
    shade = dict(shade=(1.0, .93, .80), run=(.92, 1.0, 1.0))
    lay = c.lay
    c.lay = lambda *a, **k: lay(*a, **{**shade, **k})
    hair, light = [c.core(.02, 2.2, red * .62)], []
    for j, (at, n, half, long, wide, lift, tones) in enumerate(((1.85, 9, 92, 1.25, .230, .30, (amber, red, dark)), (1.48, 11, 100, 1.60, .240, .36, (gold, amber, red, dark)), (1.10, 11, 106, 1.75, .240, .38, (gold, amber, red, dark)),
                                                               (.74, 11, 108, 1.65, .225, .36, (white, gold, amber, red)), (.40, 11, 108, 1.35, .200, .30, (white, gold, amber, red)), (.10, 11, 104, 1.0, .165, .22, (white, gold, amber)))):
        hair += c.round(at, n, half, long, wide, lift, tones, shift=.5 * (j % 2), bend=lick, **fire)
        if j in (1, 2, 3):
            light += c.round(at - .12, 5, half * .72, long * .92, wide * .30, lift * 1.15, (gold,), shift=.3 * j, bend=lick, **fire)
    t = np.linspace(0, 1, 7)
    for k, y in enumerate(np.linspace(-2.62, -.60, 9)):     # the fire on its neck stands highest between the horns
        for x0 in (0,) if k % 2 else (-.26, .26):
            tall = np.interp(y, (-2.6, -1.9, -.6), (1.05, 1.40, .72)) * c.r.uniform(.84, 1.16)
            o = c.skin(np.interp(y, c.m[:, 0], c.s), x0 * .7) - A(0, 0, .18)
            sway = c.r.choice((-1, 1)) * .10 * tall
            p = o + np.stack([x0 * 1.1 * t + sway * np.sin(2 * np.pi * t), .85 * t ** 1.2 * tall, (tall + .18) * t ** .95], 1)
            d = np.gradient(p, axis=0)
            u = unit(np.stack([np.full(7, .8 if x0 >= 0 else -.8), -d[:, 2] * .6, d[:, 1] * .6], 1))
            hair.append(c.lay(p, u, .20, (white, gold, amber, red, dark) if k % 3 else (white, gold, amber, red), 1.04, .24, .10))
            if k % 2:
                light.append(c.lay(p + A(.05, -.06, .0) * t[:, None], u, .11, (gold,), 1, .2, .06))
    # the tail burns at its end
    e, f = A(0, 3.2, 4.10), []
    glow = grow("TailGlow", [])["TailGlow"]
    for n, r0, out_, long, wide, tones in ((7, .22, .34, 1.15, .19, (amber, red, dark)), (7, .18, .20, 1.45, .19, (gold, amber, red, dark)), (5, .10, .10, 1.80, .19, (white, gold, amber, red))):
        for i in range(n):
            g = 2 * np.pi * i / n + n + .4 * out_
            d = A(np.cos(g), np.sin(g), 0)
            L = long * c.r.uniform(.78, 1.18)
            p = e - A(0, 0, .16) + d * (r0 + out_ * np.sin(np.pi * .75 * t) + .10 * t ** 3)[:, None] + np.stack([.07 * np.sin(2 * np.pi * t + i), .30 * t ** 2 + .06 * np.sin(2 * np.pi * t + i), L * t], 1)
            f.append(c.lay(p, np.tile(d, (7, 1)), wide, tones, 1.0, .22, .08))
            if n == 5 and i % 2:
                glow.append(c.lay(p + d * .10, np.tile(d, (7, 1)), wide * .42, (gold,), 1, .1, .04))
    # lava runs in cracks through the stone
    net = [[(-.46, .80, .12), (-.24, .56, .7), (-.30, .34, 1.0), (-.02, .15, 1.2), (-.08, -.10, 1.1), (.20, -.30, .9), (.16, -.54, .7), (.40, -.80, .1)], [(-.02, .15, .8), (.22, .24, .7), (.40, .10, .5), (.60, .16, .1)], [(.20, -.30, .7), (-.02, -.50, .5), (-.02, -.74, .1)]]
    out = {}
    for s, side in ((1, "L"), (-1, "R")):
        flip = [[(a * s, b, w) for a, b, w in q] for q in net]
        for part, light_, p, up, size in (("LegF" + side, "FireF" + side, (0, -1.10, 2.36), (0, .16, 1), .92), ("LegH" + side, "FireH" + side, (0, 1.50, 2.44), (0, -.34, 1), .80), ("Body", "BodyGlow", (0, .02, 2.78), (0, .9, .5), .62)):
            g = Ground(part)
            flip_ = flip if part != "Body" else flip[:1]    # with its branches the short one looked like a little figure
            out.setdefault(light_, []).extend(g.crack(p, (s, 0, 0), up, flip_, .046, lava, size, .035, .12))
            out[part] = out.get(part) or grow(part, [])[part]
            out[part] += g.crack(p, (s, 0, 0), up, flip_, .090, coal, size, .015, .12)        # burnt edges
    chin = lambda x, y, z: h.jaw.at((x, y, z))                                                                  # noqa: E731
    beard = [tube([chin(x, y, -.24), chin(x * 1.05, y - .10, -.24 - .45 * q), chin(x * .9, y - .08, -.24 - q)], [.085 * w, .060 * w, .006], coal, h.jaw.R @ A(0, -1, 0), 6, 7) for x, y, q, w in ((0, -1.20, .52, 1.1), (.17, -1.10, .40, .95), (-.17, -1.10, .40, .95), (.27, -.88, .28, .85), (-.27, -.88, .28, .85))]
    on_head(beard, jaw=True)
    for k in range(9):                                      # the first tongues leap up between the horns
        x = -.36 + .09 * k + c.r.normal() * .01
        L = (1 - 1.1 * abs(x)) * c.r.uniform(.62, .92)
        p = [h.at((x * (1 + .3 * q) + .05 * np.sin(2 * np.pi * q + k), 1.62 + (.10 if k % 2 else 0) + .55 * L * q, .34 + L * q ** .9)) for q in t]
        hair.append(c.lay(A(p), np.tile(h.R @ unit(A(x * .8, -1, .5)), (7, 1)), .105, (white, gold, amber, red), 1, .22, .07))
    nostril = [bent(h, slab(h.at((.075 * s, -.078, -.085)), h.at((.165 * s, -.078, -.060)), h.R @ A(0, 0, 1), .026 * h.k, .012 * h.k, gold)) for s in (1, -1)]
    at = lambda x, y, z: h.at((x, y, z))                                                                        # noqa: E731
    horn = (A(112, 94, 112), A(58, 42, 60), A(38, 26, 44), A(196, 44, 24))
    horns = [tube([at(.42 * s, 1.46, .22), at(.72 * s, 1.52, .66), at(.96 * s, 1.80, 1.06), at(1.02 * s, 2.20, 1.32), at(.94 * s, 2.56, 1.42)], A([(.27, .24), (.235, .215), (.175, .16), (.105, .095), (.012, .012)]) * h.k, [horn[0], horn[0], horn[1], horn[2], horn[3]], h.R @ A(0, -1, .4), 7, 11, False) for s in (1, -1)]
    horns += [tube([at(.58 * s, 1.50, -.22), at(.90 * s, 1.62, -.16), at(1.12 * s, 1.90, -.04), at(1.16 * s, 2.20, .10)], A([(.17, .15), (.14, .125), (.085, .075), (.010, .010)]) * h.k, [horn[1], horn[1], horn[2], horn[3]], h.R @ A(0, 0, 1), 6, 8, False) for s in (1, -1)]
    for s in (1, -1):                                       # two rings on each great horn
        for t in (.34, .60):
            q = A([at(.72 * s, 1.52, .66), at(.96 * s, 1.80, 1.06)])
            c0 = q[0] * (1 - t) + q[1] * t
            horns.append(tube([c0 - (q[1] - q[0]) * .045, c0 + (q[1] - q[0]) * .045], A([(.245 - .07 * t, .225 - .07 * t)] * 2) * h.k, horn[2], h.R @ A(0, -1, .4), 7, 2, False))
    on_head(horns)
    iron = A(62, 70, 100), A(128, 142, 176), A(214, 226, 244)
    for tag, s, k, w in (("FL", 1, (1.20, -1.08, 1.66), (1.22, -1.46, .78)), ("FR", -1, (-1.20, -.86, 1.66), (-1.22, -1.02, .78))):
        k, w = A(k), A(w)
        q, (p, o, up) = cuff("Shin" + tag, k + (w - k) * .52, w - k, .42, iron, (58, 64, 98), ("Leg" + tag,))
        set_, stone = jewel(p, o, up, .13, lava, iron)
        for y in (-.16, .20):                               # two spikes at its outer side
            e = Ground("Shin" + tag).hit(k + (w - k) * .52 + A(0, y, 0), (s, 0, 0))
            if e is not None:
                q.append(tube([e, e + A(.16 * s, 0, .02), e + A(.42 * s, 0, .06)], [.105, .085, .006], iron[2], (0, 0, 1), 6, 5, False))
        out["Shin" + tag] = grow("Shin" + tag, q + set_ + stone)["Shin" + tag]
    return dict(HeadGlow=gleam(h) + nostril, JawGlow=[tongue(h)], ManeFace=hair, ManeGlow=light, TailFace=f, TailGlow=glow, **out)


def CloudPuppy(a):
    faces(a, brow=(30, 44, 110), nose=.90, tusk=(1, 2.0))
    strip(a, "Head", "HeadGlow", "Jaw")
    a.out("Mane", list(range(len(a.parts["Mane"].faces))))                                                     # with the chain, of which only two links looked out of the cloud: the bell hangs in it


def cloud_puppy():
    """its mane is a thundercloud: a heap of soft blocks, large ones on neck and shoulders, small ones round them, white heads and violet feet, lightning out of its belly"""
    h = NOW["faces"][0][1]
    r = np.random.default_rng(12)
    c = Coat([(-2.95, 3.70, .62, .78, .80), (-2.60, 3.62, .98, 1.06, 1.10), (-2.10, 3.46, 1.30, 1.22, 1.45), (-1.45, 3.28, 1.52, 1.26, 1.60), (-.80, 3.16, 1.46, 1.10, 1.30), (-.15, 3.10, 1.24, .86, .95)], 3)
    shine, white, shade, storm = A(255, 255, 255), A(236, 240, 255), A(176, 184, 246), A(112, 116, 206)

    def heap(q, size, low, high, flat=(1, 1, .94)):
        k = float(np.clip((q[2] - low) / (high - low), 0, 1))
        a = r.uniform(-1, 1, 3) * (7, 7, 14)
        return puff(q, size * A(flat) * r.uniform(.90, 1.10, 3), turn(*a), white * (1 - k) + shine * k, storm * (1 - k) + shade * k)
    fur = []
    for s, n, half, size, out in ((.12, 9, 128, .46, .02), (.55, 11, 150, .60, .04), (1.05, 12, 152, .72, .05), (1.62, 11, 128, .74, .02), (2.20, 9, 104, .66, -.02), (2.66, 7, 84, .50, -.04)):
        for i in range(n):
            g = np.radians(-half + 2 * half * (i + .5) / n)
            fur.append(heap(c.skin(s + r.normal() * .05, g, out), size * r.uniform(.86, 1.14) * (1 - .18 * (abs(g) > 1.9)), 1.6, 5.0))
    for s, n, half, size, out in ((.34, 9, 150, .28, .26), (.80, 10, 150, .32, .34), (1.34, 10, 140, .34, .36), (1.92, 9, 116, .32, .32), (2.45, 7, 92, .26, .24)):        # small ones sit in the gaps
        for i in range(n):
            g = np.radians(-half + 2 * half * (i + .5 + r.normal() * .16) / n)
            fur.append(heap(c.skin(s, g, out), size * r.uniform(.8, 1.2), 1.6, 5.0))
    for x, y, z, k in ((0, -2.30, 2.12, .56), (.44, -2.18, 2.16, .50), (-.44, -2.18, 2.16, .50), (.24, -2.46, 1.86, .34), (-.24, -2.46, 1.90, .36), (0, -2.05, 1.72, .44), (.0, -1.25, 4.72, .62), (.30, -.75, 4.42, .50), (-.36, -1.75, 4.66, .48), (.12, -.10, 4.12, .44)):
        fur.append(heap(A(x, y, z), k, 1.6, 5.0))
    # the tail towers up: a cloud of its own
    tail = []
    for (x, y, z), k in (((0, 2.05, 3.15), .52), ((.05, 2.48, 3.42), .60), ((-.04, 2.86, 3.84), .74), ((.04, 3.08, 4.42), .84), ((0, 3.04, 5.00), .70), ((.02, 2.90, 5.46), .46), ((.46, 3.00, 4.16), .46), ((-.48, 3.02, 4.30), .50), ((.50, 3.04, 4.68), .44), ((-.46, 2.98, 4.86), .42),
                         ((.0, 3.52, 4.10), .48), ((.10, 3.50, 4.66), .42), ((.0, 2.62, 4.56), .44), ((-.10, 2.58, 5.06), .38), ((.34, 2.62, 3.70), .36), ((-.36, 2.70, 3.62), .38), ((.30, 3.34, 3.66), .34), ((-.28, 3.36, 3.78), .32), ((.32, 2.94, 5.26), .30), ((-.30, 3.12, 5.34), .30),
                         ((.74, 3.06, 4.42), .26), ((-.74, 3.08, 4.58), .26), ((.24, 2.30, 3.66), .28), ((-.26, 2.26, 3.58), .28)):
        tail.append(heap(A(x, y, z), k, 3.0, 5.4))
    kink, light = zigzag(.20, 4), []

    def bolt(p, q, look, w):
        """lightning: two hard kinks, a fork at the second"""
        p, q, t = A(p), A(q), np.linspace(0, 1, 7)[:, None]
        line, u = kink(p + (q - p) * t, np.tile(unit(A(look)), (7, 1)), 0)
        return [blade(line, w, u, (255, 255, 255), .04, .5, .08, 0), blade(line[3] + (line[-1] - line[0]) * t * .42 + np.cross(unit(q - p), u[0]) * .30 * np.linalg.norm(q - p) * t, w * .6, u, (255, 255, 255), .04, .5, .08, 0)]
    for s in (1, -1):
        light += bolt((1.62 * s, -1.30, 2.60), (1.72 * s, -1.10, 1.30), (s, 0, 0), .075) + bolt((1.34 * s, -.05, 2.95), (1.34 * s, .30, 1.90), (s, 0, 0), .065) + bolt((.62 * s, -2.35, 2.05), (.66 * s, -2.42, 1.10), (.2 * s, -1, 0), .06)
    spark = bolt((.42, 3.16, 3.60), (.52, 3.36, 2.50), (1, .5, 0), .065) + bolt((-.44, 3.16, 3.70), (-.56, 3.40, 2.66), (-1, .5, 0), .06)
    plum, pink = A(74, 54, 78), A(214, 132, 156)
    ears = {n: [ear(h.at((.42 * s, 1.52, .30)), h.at((.98 * s, 1.98, 1.02)), h.R @ A(.35 * s, -1, .1), .30 * h.k, plum, pink, bow=(.05 * s, 0, .06))] for n, s in (("EarL", 1), ("EarR", -1))}
    on_head([puff(h.at((x, y, z)), A(k, k, k * .9) * h.k, h.R @ turn(4 * x, 6 * x, 30 * x), shine, shade) for x, y, z, k in ((0, 1.72, .46, .36), (.24, 1.80, .42, .28), (-.25, 1.78, .43, .30), (.10, 1.52, .43, .22), (-.11, 1.55, .42, .19))])       # the first puffs lie between its ears
    fur.append(heap(A(0, -2.80, 2.96), .42, 1.6, 5.0))
    legs, brass = {}, (A(168, 98, 26), A(246, 178, 48), A(255, 226, 126))
    for tag, k, w in (("FL", (1.18, -1.30, 1.60), (1.20, -1.98, .80)), ("FR", (-1.18, -.92, 1.56), (-1.20, -1.06, .76))):
        legs.update(recuff(tag, k, w, .56, .38, brass, (40, 44, 96), .07))
    return dict(Mane=fur, ManeGlow=light, Tail=tail, TailGlow=spark, HeadGlow=gleam(h), **ears, **legs)


def PrismFox(a):
    faces(a, brow=(84, 32, 76), long=1.24, nose=.58, size=.80)
    strip(a, "Head", "Jaw")
    for n in ("ShinFL", "ShinFR"):
        a.out(n, [j for q in a.pieces(n) for j in q[0]])
    a.move("Body", (-1.2, .2, 1.9), (1.2, .7, 3.2), (0, 0, -.10))                                              # the girth stood off its back
    for n in ("Prism", "PrismGlow"):                        # a stump of light in a ring too wide for it: now a cut prism that hovers in a slender one
        a.out(n, list(range(len(a.parts[n].faces))))
    c, hexa = A(0, -3.20, 4.56), 2 * np.pi * np.arange(6) / 6
    rows = [[c + A(np.cos(q) * k, np.sin(q) * k, z) for q in hexa] for z, k in ((-.42, .01), (-.14, .17), (.16, .19), (.60, .01))]
    put_in(a, "PrismGlow", strips(rows, [(255, 255, 255)] * 6))
    ring = lambda r, z: [c + A(np.cos(q) * r, np.sin(q) * r, z - .02) for q in 2 * np.pi * np.arange(12) / 12]      # noqa: E731
    for q in bands([ring(.25, -.05), ring(.33, -.03), ring(.33, .03), ring(.25, .05), ring(.25, -.05)], [(112, 124, 168), (230, 236, 250), (250, 252, 255), (150, 162, 200)]):
        put_in(a, "Prism", q)
    a.lift("Prism", motion="reign")


def prism_fox():
    """its mane is grown from prisms: rounds of cut crystals from deep water to ice that point back and out, the longest on the nape; white fur on cheeks, throat and breast"""
    h = NOW["faces"][0][1]
    r = np.random.default_rng(21)
    deep, blue, cyan, ice = A(20, 92, 168), A(36, 150, 214), A(110, 222, 246), A(232, 252, 255)
    shade, cream, white, fire, plum = A(196, 178, 196), A(236, 226, 230), A(255, 250, 248), A(240, 110, 70), A(74, 28, 68)
    c = Coat([(-2.62, 2.92, .52, .60, .62), (-2.32, 2.86, .70, .70, .78), (-1.90, 2.68, .82, .66, .88), (-1.40, 2.52, .92, .62, .92), (-.8, 2.42, .96, .58, .9)], 17)
    mane, light = [c.core(.02, 1.5, fire * .82)], []
    for j, (s, n, half, long, rad) in enumerate(((1.42, 8, 100, .98, .150), (1.06, 9, 112, 1.22, .165), (.72, 9, 112, 1.20, .160), (.40, 8, 104, .98, .140), (.14, 7, 92, .70, .115))):
        for i in range(n):
            g = np.radians(-half + 2 * half * (i + .5) / n)
            p = c.skin(s, g)
            o = unit(p - c.skin(s, g, -.3))
            crest = np.clip(np.cos(g), 0, 1)
            way = o * (.52 + .16 * (i % 2)) + A(0, 1, .10 + .34 * crest)
            L = long * (.62 + .52 * crest) * r.uniform(.86, 1.14)
            q = crystal(p - o * .10, way, L, rad * r.uniform(.88, 1.12) * (.86 + .20 * crest), (deep, blue, cyan, ice), 6, r.uniform(.2, .5))
            (light if (i + 2 * j) % 7 == 3 else mane).append(q)
    # the white of cheeks, throat and breast in hard wedges
    b = Coat([(1.22, -.18, .60, .42, .80), (1.62, -.18, .70, .52, .96), (2.2, -.22, .78, .56, .98), (3.1, -.30, .78, .56, .92)], 6, h.o, h.R, h.k)
    cheek = lambda g: abs(g) < 1.80                                                                             # noqa: E731
    fan = dict(fall=(74, 62, 34, 8, 0), more=14, sizes=(.85, 1.0, 1.0, 1.2))
    fur = b.round(.52, 20, 178, 1.15, .115, .26, (shade, cream, white), skip=cheek, **fan) + b.round(.26, 21, 178, .98, .110, .24, (cream, white, white), shift=.5, skip=cheek, **fan) + b.round(.04, 20, 176, .74, .095, .16, (cream, white, white), skip=cheek, **fan)
    chest = hanging(c, ((-1.66, 8, .76, 2.10, 1.15, .16), (-1.94, 8, .74, 2.30, 1.25, .16), (-2.20, 7, .62, 2.46, 1.20, .15), (-2.44, 6, .46, 2.60, 1.0, .14)), (shade, cream, white))
    on_head(fur + forelock(h, ((214, 84, 52), (228, 98, 60), (240, 112, 70)), ((1.22, 5, .36, .40), (1.40, 6, .44, .50), (1.60, 6, .48, .56)), 4, .22, .088))
    ears, glow = {}, {}
    for n, s in (("EarL", 1), ("EarR", -1)):
        root, tip, look = h.at((.42 * s, 1.52, .30)), h.at((.86 * s, 1.72, 1.74)), h.R @ A(.28 * s, -1, .1)
        ears[n] = [ear(root, tip, look, .30 * h.k, fire, plum * 1.25, plum)]
        o = unit(look - unit(tip - root) * (look @ unit(tip - root)))
        glow[n + "Glow"] = [blade([root + (tip - root) * t - o * .02 for t in (.10, .32, .54, .76)], .115 * h.k, np.tile(o, (4, 1)), (255, 255, 255), .03, .5, .10, 0)]
    legs, silver = {}, (A(112, 124, 168), A(204, 214, 240), A(250, 252, 255))
    for tag, k, w in (("FL", (.84, -1.08, 1.32), (.84, -1.72, .62)), ("FR", (-.84, -.66, 1.34), (-.84, -.90, .62))):
        k, w = A(k), A(w)
        q, (p, o, up) = cuff("Shin" + tag, k + (w - k) * .56, w - k, .36, silver, (52, 58, 118), ("Leg" + tag,), .055)
        set_, stone = jewel(p, o, up, .105, (120, 230, 250), silver)
        legs["Shin" + tag] = grow("Shin" + tag, q + set_ + stone)["Shin" + tag]
    for tag, s in (("HL", 1), ("HR", -1)):                  # a cluster has grown out of each haunch
        g, got = Ground("Leg" + tag), []
        for y, z, way, L, rad in ((1.42, 2.40, (.55, .75, .80), .74, .125), (1.24, 2.26, (.80, .20, .55), .48, .095), (1.62, 2.22, (.75, .95, .25), .52, .095)):
            q = g.hit((0, y, z), (s, 0, 0))
            if q is not None:
                got.append(crystal(q - A(.05 * s, 0, 0), A(way) * (s, 1, 1), L, rad, (deep, blue, cyan, ice)))
        legs["Leg" + tag] = grow("Leg" + tag, got)["Leg" + tag]
    vein = [q for s in (1, -1) for q in Ground("Body").crack((0, -.30, 2.36), (s, 0, 0), (0, 0, 1), [[(-.40 * s, .10, .3), (-.14 * s, -.06, 1), (.12 * s, .05, 1), (.40 * s, .0, .2)]], .032, (255, 255, 255), 1, .03)]
    return dict(Mane=mane, ManeGlow=light, BodyGlow=vein, **grow("Body", chest), **ears, **glow, **legs)


def AstroCat(a):
    faces(a, brow=(150, 70, 214), long=1.0, nose=.88, size=.82)
    a.out("Head", [j for q in a.pieces("Head") for j in q[0]])                                                  # white splinters lay across the skull
    a.out("HeadGlow", list(range(len(a.parts["HeadGlow"].faces))))
    strip(a, "Head", "Jaw")
    for n in ("ShinFL", "ShinFR"):
        a.out(n, [j for q in a.pieces(n) for j in q[0]])
    for n in ("LegFL", "LegFR"):                            # the plates stood beside the shoulders; their stars stay
        a.out(n, [j for q in a.pieces(n) if not (len(q[0]) == 16 and q[1][2] < 1.9) for j in q[0]])


def astro_cat():
    """a sleek hunter of the night: a diadem that follows its skull, plates that lie on the shoulders, tufts of nebula at cheeks and elbows as in its tails"""
    h = NOW["faces"][0][1]
    night, indigo, nebula, pink, white = A(46, 32, 110), A(96, 50, 182), A(160, 62, 206), A(244, 130, 226), A(255, 214, 250)
    silver, cyan = (A(150, 146, 206), A(222, 222, 246), A(255, 255, 255)), A(255, 255, 255)
    top = lambda x, y, o=.0: h.at((x, y, np.interp(y, SIDE[:, 0], SIDE[:, 2]) + o - .10 * max(0, abs(x) - .30)))      # noqa: E731
    ruff = Coat([(-3.06, 2.78, .74, .72, .80), (-2.76, 2.72, .92, .86, .98), (-2.40, 2.62, 1.0, .92, 1.02), (-2.0, 2.58, 1.04, .94, 1.0), (-1.4, 2.6, 1.05, .95, 1.0)], 6)
    fan = dict(fall=(84, 66, 38, 14, 2), more=12, sizes=(.85, 1.0, 1.0, 1.2))
    bare = lambda g: abs(g) < .85                                                                               # noqa: E731
    fur = [ruff.core(.02, 1.0, night * .9)] + ruff.round(.62, 18, 176, .92, .135, .16, (night, indigo, nebula), **fan) + ruff.round(.34, 18, 176, .86, .130, .16, (night, indigo, nebula, pink), shift=.5, **fan) + ruff.round(.08, 17, 172, .70, .115, .13, (indigo, nebula, pink), skip=bare, **fan)
    fur += forelock(h, ((92, 72, 190), (84, 64, 178), (78, 58, 168)), ((1.34, 5, .38, .42), (1.50, 6, .46, .48), (1.68, 6, .50, .52)), 4, .16, .090)
    metal = []
    for s in (1, -1):                                       # two blades of silver sweep back over the brows
        for p, w in ((((.07, .93), (.30, 1.10), (.50, 1.42), (.58, 1.86)), .075), (((.05, 1.04), (.18, 1.24), (.30, 1.54), (.36, 1.92)), .055)):
            metal.append(blade([top(x * s, y, .05) for x, y in p], w * h.k, np.tile(h.R @ unit(A(.45 * s, -.25, 1)), (4, 1)), A(silver), .05, .5, .16, 0, (1, .84, .6), (.9, 1, 1.05)))
    out, up = h.R @ unit(A(0, -.70, .70)), h.R @ unit(A(0, .70, .70))
    c = top(0, .99, .06)
    drop_ = A([(0, -.30), (.11, -.06), (.15, .10), (.08, .24), (0, .32), (-.08, .24), (-.15, .10), (-.11, -.06)]) * h.k
    metal.append(plate(c, out, up, drop_, [(1, -.16), (1, .03), (.84, .065)], [silver[0], silver[2]], silver[1]))
    on_head(fur + metal)
    got = {"HeadGlow": [star4(c + out * .10, out, up, .27 * h.k, cyan, .05)]}
    paint = [mark(h, ((.84 + .03 * i, -.24 - .12 * i), (1.06, -.21 - .12 * i), (1.34, -.13 - .12 * i)), (.010, .034, .008), nebula * 1.1, s) for s in (1, -1) for i in range(2)]
    on_head(paint)
    ears = {n: [ear(h.at((.46 * s, 1.50, .24)), h.at((.98 * s, 1.94, .80)), h.R @ A(.18 * s, -1, .35), .27 * h.k, (80, 60, 170), nebula, None, (.03 * s, 0, .05))] for n, s in (("EarL", 1), ("EarR", -1))}
    for tag, s, k, w in (("FL", 1, (1.08, -1.86, 1.42), (1.10, -2.78, .78)), ("FR", -1, (-1.10, -.66, 1.56), (-1.10, -1.06, .70))):
        k, w, part = A(k), A(w), "Shin" + tag
        for q in NOW["air"].parts[part].verts:              # the kit had drawn its claws out to where the nose of its carved twin was
            if q[1] < -4.02 and s > 0:
                q[1] = -4.02 + (q[1] + 4.02) * .25
        q, (p, o, up_) = cuff(part, k + (w - k) * .60, w - k, .36, silver, (66, 48, 144), ("Leg" + tag,), .06)
        set_, stone = jewel(p, o, up_, .11, (90, 240, 255), silver)
        got[part] = grow(part, q + set_ + stone)[part]
        got["Leg" + tag] = grow("Leg" + tag, lames("Leg" + tag, s, -1.42 if s > 0 else -1.28, 3.04, .92, .56, silver, A(196, 194, 236), 3, .02))["Leg" + tag]
    return dict(**got, **ears)


def LaserPanther(a):
    faces(a, brow=(118, 110, 168), long=1.04, nose=.78, size=.82)
    strip(a, "Head", "Jaw")
    a.out("HeadGlow", list(range(len(a.parts["HeadGlow"].faces))))
    a.out("Body", [j for q in a.pieces("Body") for j in q[0]])                                                  # two rings of which only corners looked out of the neck
    a.out("BodyGlow", [j for q in a.pieces("BodyGlow") if len(q[0]) == 64 or q[1][1] < -1.95 for j in q[0]])
    for s, n in ((1, "BladeL"), (-1, "BladeR")):            # the arms of the swords stood on the shoulders like barrels: the blades hover now
        a.out(n, [j for q in a.pieces(n) if abs(q[1][0]) < 1.6 for j in q[0]])
        a.lift(n, (.10 * s, .10, .04), motion="float")


def laser_panther():
    """closed armour with light in its seams: every line lies in the plates and leads the eye, no loose squares"""
    h = NOW["faces"][0][1]
    plate_, dark, steel, light = A(108, 100, 158), A(44, 40, 76), A(206, 202, 234), A(255, 255, 255)
    top = lambda x, y, o=.0: h.at((x, y, np.interp(y, SIDE[:, 0], SIDE[:, 2]) + o - .10 * max(0, abs(x) - .30)))      # noqa: E731
    ridge = [ribbon([top(0, .88, .02), top(0, 1.10, .035), top(0, 1.46, .045), top(0, 1.94, .02)], A(.085, .15, .17, .10) * h.k, plate_, h.R @ A(0, -.2, 1), .045 * h.k)]
    ridge += [ribbon([top(.24 * s, 1.04, .015), top(.33 * s, 1.32, .02), top(.38 * s, 1.88, .01)], A(.030, .085, .070) * h.k, plate_ * .84, h.R @ A(.2 * s, -.2, 1), .035 * h.k) for s in (1, -1)]
    ridge += [mark(h, ((.98, -.26), (1.30, -.28), (1.66, -.18)), (.05, .13, .10), plate_ * .92, s, .035) for s in (1, -1)]
    on_head(ridge)
    glow = [ribbon([top(0, .92, .055), top(0, 1.12, .072), top(0, 1.46, .082), top(0, 1.90, .055)], A(.010, .032, .032, .008) * h.k, light, h.R @ A(0, -.2, 1), .03 * h.k)]
    glow += [mark(h, ((1.02, -.25), (1.30, -.27), (1.62, -.18)), (.008, .030, .008), light, s, .055) for s in (1, -1)]
    got = {"HeadGlow": glow + gleam(h, long=.30), "JawGlow": [tongue(h)]}
    # shoulder and thigh: a cut plate on a bed of light
    shield = [(-.44, .52), (.16, .66), (.50, .30), (.42, -.28), (.04, -.66), (-.40, -.34)]
    haunch = [(-.58, .40), (-.08, .66), (.54, .40), (.52, -.18), (.10, -.62), (-.42, -.30)]
    for tag, s, y, z, line, size, lean in (("FL", 1, -1.40, 2.24, shield, .88, .10), ("FR", -1, -1.16, 2.24, shield, .88, -.06), ("HL", 1, 1.36, 2.58, haunch, .96, -.36), ("HR", -1, 1.50, 2.58, haunch, .96, -.20)):
        part, g = "Leg" + tag, Ground("Leg" + tag)
        x = A([(a * -s, b) for a, b in line]) * size
        rim = [p[0] * s for p in (g.hit((0, y + s * a * .8, z + b * .8), (s, 0, 0)) for a, b in x) if p is not None]
        far, low = max(rim), min(rim)
        c, up = A((far - .05) * s, y, z), (0, lean, 1)
        deep = min(far - low, .26) + .05
        got["Seam" + tag] = [plate(c, (s, 0, .04), up, x, [(1.0, .0), (1.0, .022), (.96, .032)], [light, light], light)]
        got[part] = grow(part, [plate(c, (s, 0, .04), up, x, [(1.03, -deep), (1.03, .004)], [dark], dark), plate(c, (s, 0, .04), up, x, [(.90, -deep), (.90, .055), (.80, .090)], [plate_ * .7, plate_ * 1.18], plate_), plate(c, (s, 0, .04), up, x, [(.52, 0), (.52, .115), (.44, .13)], [dark, dark * 1.3], dark)])[part]
        out_ = plate(c, (s, 0, .04), up, A([(-.02, .36), (.02, .36), (.02, -.36), (-.02, -.36)]) * size, [(1, .10), (1, .145)], [light], light)
        got["Seam" + tag].append(out_)
    g, body = Ground("Body"), grow("BodyGlow", [])["BodyGlow"]
    for s in (1, -1):                                       # three gills of light on the flank, each shorter than the one before
        for i in range(3):
            y, q = -.42 + .34 * i, 1 - .18 * i
            body += g.crack((0, y, 2.62 + .10 * i), (s, 0, 0), (0, 0, 1), [[(.10 * s, .42 * q, .2), (-.02 * s, .12 * q, 1), (-.02 * s, -.12 * q, 1), (.10 * s, -.40 * q, .2)]], .034, light, 1, .03)
    ring, (p, o, up) = cuff("Body", (0, -2.34, 2.80), (0, -1, .10), .40, (dark, steel * .74, steel), (30, 26, 56), (), .06, 18, (0, 0, -1), .30, .02, 1.4)
    shine, _ = cuff("Body", (0, -2.34, 2.80), (0, -1, .10), .10, (light, light, light), light, (), .040, 18, (0, 0, -1), .30, .036, 1.4)
    return dict(**got, **grow("Body", ring), BodyGlow=body + shine)


def VoidKitsune(a):
    faces(a, brow=(128, 68, 238), long=1.28, nose=.60, size=.88)
    a.drop("Head")                                          # the plate on its brow had sunk into the skull
    strip(a, "Head", "Neck", "Jaw", "EarL", "EarR")
    a.out("HeadGlow", list(range(len(a.parts["HeadGlow"].faces))))
    for n in ("EarL", "EarR"):                              # its earrings hung in the hair
        a.out(n, list(range(len(a.parts[n].faces))))
    a.move("Neck", size=1.17)                               # the rope lies round a thicker ruff
    a.lift("Bell", (0, -.20, -.04), motion="sway", parent="Neck")


def void_kitsune():
    """a ruff like the tails behind it: long silken locks, white at the root and violet at the end, in rounds that hang over each other; the same behind its mask"""
    h = NOW["faces"][0][1]
    shade, lilac, white, violet, deep, gold, coat = A(150, 130, 212), A(206, 192, 246), A(250, 248, 255), A(140, 82, 240), A(84, 40, 178), A(246, 190, 64), A(222, 214, 246)
    c = Coat([(-2.42, 6.10, .56, .50, .52), (-2.24, 5.62, .80, .70, .74), (-2.02, 5.05, .98, .84, .94), (-1.80, 4.45, 1.12, .92, 1.02), (-1.50, 3.86, 1.18, .92, 1.08), (-1.0, 3.48, 1.10, .86, 1.0), (-.2, 3.36, .92, .76, .84)], 9)
    hang = dict(fall=(80, 80, 80, 70, 60), more=8, sizes=(.84, 1.0, 1.0, 1.18), power=.7)
    curl, end = silk(.16), (shade, lilac, white, violet)
    neck = [c.core(.02, 3.0, shade * .82)]
    for j, (at, n, long, wide, lift, tones) in enumerate(((1.95, 13, 1.35, .200, .24, (shade, lilac, violet, deep)), (1.52, 14, 1.50, .205, .28, end), (1.10, 14, 1.50, .200, .30, end), (.70, 13, 1.35, .190, .28, (lilac, white, white, violet)), (.34, 12, 1.10, .170, .24, (lilac, white, white, lilac)))):
        neck += c.round(at, n, 180, long, wide, lift, tones, shift=.5 * (j % 2), bend=curl, **hang)
    neck += hanging(c, ((-1.78, 6, .80, 3.10, 1.30, .20), (-2.10, 6, .78, 3.42, 1.45, .20), (-2.36, 5, .60, 3.72, 1.30, .19)), end, curl)
    # behind the mask: a fan of locks, swept back
    b = Coat([(1.40, -.10, .62, .46, .52), (1.80, -.10, .72, .56, .60), (2.30, -.14, .80, .62, .66), (3.2, -.20, .80, .62, .66)], 4, h.o, h.R, h.k)
    fan = dict(fall=(40, 22, 4, -6, -10), more=10, sizes=(.8, 1.0, 1.0, 1.25))
    curl = silk(.08)
    locks = b.round(.62, 13, 156, 1.35, .165, .62, (shade, lilac, white, violet), bend=curl, **fan) + b.round(.34, 14, 156, 1.15, .150, .52, (lilac, white, white, violet), shift=.5, bend=curl, **fan) + b.round(.10, 13, 152, .85, .125, .36, (lilac, white, white, lilac), bend=curl, **fan)
    # the paint of the mask, its golden rim and the flame with the stone on its brow
    top = lambda x, y, o=.010: h.at((x, y, np.interp(y, SIDE[:, 0], SIDE[:, 2]) + o))                            # noqa: E731
    paint = [mark(h, ((.80 + .02 * i, z - .03), (1.02, z), (1.34 - .03 * i, z + .06)), (.010, .034, .008), gold if i == 1 else violet, s) for s in (1, -1) for i, z in enumerate((-.22, -.34, -.46))]
    paint += [ribbon([h.at((.10 * s, .28, .035)), h.at((.13 * s, .48, .022)), h.at((.11 * s, .70, .018))], A(.008, .030, .008) * h.k, violet, h.R @ A(0, 0, 1), .02) for s in (1, -1)]
    rim = [(0, .475), (.30, .465), (.545, .425), (.64, .20), (.70, -.08), (.685, -.36), (.62, -.64)]
    paint += [tube([h.at((x * s, 1.44, z)) for x, z in rim], A([.060] * 6 + [.02]) * h.k, gold, h.R @ A(0, -1, .1), n=4, m=13, smooth=False) for s in (1, -1)]
    o, up = top(0, 1.04, .03), h.R @ unit(A(0, .75, .62))
    out = h.R @ unit(A(0, -.62, .75))
    flame = A([(0, -.40), (.10, -.16), (.20, .02), (.15, .20), (.085, .16), (.05, .40), (0, .27), (-.05, .40), (-.085, .16), (-.15, .20), (-.20, .02), (-.10, -.16)]) * h.k
    paint += [plate(o, out, up, flame, [(1.0, -.12), (1.0, .05), (.86, .085)], [gold * .72, gold], gold * 1.04), plate(o + out * .08, out, up, ngon(8, .115 * h.k, 1.35), [(1, 0), (1, .035), (.82, .06)], [gold * .66, gold * 1.05], gold * .8)]
    stone = plate(o + out * .10, out, up, ngon(8, .088 * h.k, 1.35), [(1, 0), (1, .045), (.55, .085)], [(255, 255, 255)] * 2, (255, 255, 255))
    on_head(locks + paint)
    ears = cuffs({"FR": ((-.74, -1.10, 1.90), (-.72, -1.42, .90), .80, .28), "HL": ((.88, .78, 2.00), (.84, 1.92, 1.20), .80, .28), "HR": ((-.88, 1.05, 2.00), (-.84, 2.26, 1.20), .80, .28)}, (A(168, 98, 26), A(246, 178, 48), A(255, 226, 126)), (48, 32, 98), .06, None, .34)
    for n, s in (("EarL", 1), ("EarR", -1)):
        ears[n] = [ear(h.at((.44 * s, 1.52, .30)), h.at((.98 * s, 1.40, 2.42)), h.R @ A(.26 * s, -1, .1), .34 * h.k, coat, violet, deep * .62, (-.03 * s, .06, 0), t=(-.12, .08, .28, .52, .78, 1), w=(.80, .96, 1.0, .82, .48, .03))]
    return dict(HeadGlow=gleam(h) + [stone], JawGlow=[tongue(h)], **grow("Neck", neck), **ears)


def MarbleCerberus(a):
    faces(a, brow=(46, 66, 144), long=1.26, nose=.74, size=.86)
    strip(a, "Head", "HeadL", "HeadR")
    a.out("HeadGlow", [j for q in a.pieces("HeadGlow") if abs(q[1][0]) > .2 or q[1][2] < 5.6 for j in q[0]])     # the stone of its diadem stays
    a.out("Body", [j for q in a.pieces("Body") if max(q[3] - q[2]) > 1.1 for j in q[0]])                        # of three collars only corners looked out of the necks


def marble_cerberus():
    """three heads with a fire on each neck: cold and blue, white where it is hottest"""
    white, azure, blue, navy, gold, light = A(214, 250, 255), A(86, 190, 255), A(38, 104, 236), A(24, 44, 140), A(246, 182, 50), A(255, 255, 255)
    out, deep = {}, A(30, 42, 104)
    for i, (mark_, seed) in enumerate((("", 3), ("L", 5), ("R", 8))):
        h = NOW["faces"][i][1]
        c = Coat([(1.52, -.12, .60, .46, .52), (1.90, -.14, .74, .58, .64), (2.35, -.20, .84, .66, .72), (2.9, -.30, .84, .64, .70), (3.6, -.42, .7, .5, .6)], seed, h.o, h.R, h.k)
        fire, lick, lay = dict(fall=(50, 34, 12, -6, -14), more=-4, sizes=(.72, 1.0, 1.0, 1.3)), flames(.8 if i else .45, seed), c.lay
        c.lay = lambda *a, _lay=lay, **k: _lay(*a, **{**dict(shade=(1.0, .88, .70), run=(.95, 1.0, 1.0)), **k})
        fur, glow = [c.core(.02, 1.7, blue * .7)], []
        for j, (at, n, half, long, wide, lift, tones) in enumerate(((1.05, 10, 116, 1.15, .185, .34, (azure, blue, navy)), (.74, 12, 126, 1.35, .185, .38, (azure, blue, blue, navy)), (.44, 12, 132, 1.30, .175, .36, (white, azure, blue, navy)), (.16, 12, 132, 1.00, .150, .28, (white, azure, blue)))):
            fur += c.round(at, n, half, long, wide, lift, tones, shift=.5 * (j % 2), bend=lick, **fire)
            if j in (1, 2):
                glow += c.round(at - .08, 5, half * .68, long * .9, wide * .42, lift * 1.15, (light,), shift=.25, bend=lick, **fire)
        t = np.linspace(0, 1, 7)
        for k in range(9):                                  # it leaps up between the ears
            x = -.34 + .085 * k
            L = (1 - 1.0 * abs(x)) * c.r.uniform(.60, .95) * (1 if i else .62)
            p = [h.at((x * (1 + .3 * q) + .04 * np.sin(2 * np.pi * q + k), 1.60 + (.12 if k % 2 else 0) + .75 * L * q, .34 + L * q ** .9)) for q in t]
            fur.append(blade(p, .100 * h.k, np.tile(h.R @ unit(A(x * .8, -1, .5)), (7, 1)), A((white, azure, blue, navy)) * c.r.uniform(.94, 1.06), .07, .3 if k % 2 else .7, .22, c.r.uniform(-.8, .8), (1.0, .88, .70), (.95, 1, 1)))
        out["Mane" + mark_], out["Mane" + mark_ + "Glow"] = fur, glow
        out["Head" + mark_ + "Glow"] = gleam(h) + (grow("HeadGlow", [])["HeadGlow"] if not i else [])
        out["Jaw" + mark_ + "Glow"] = [tongue(h)]
        at = lambda x, y, z, h=h: h.at((x, y, z))                                                               # noqa: E731
        for e, s in (("L", 1), ("R", -1)):
            out["Ear" + mark_ + e] = [ear(at(.42 * s, 1.55, .33), at(.78 * s, 2.02, 1.16), h.R @ A(.35 * s, -1, .2), .20 * h.k, (206, 209, 227), (74, 98, 186), torn=.6 if mark_ + e == "RR" else None)]
        # a crack over one eye, the fire shines out of it
        top = lambda x, y, o=.008, h=h: h.at((x, y, np.interp(y, SIDE[:, 0], SIDE[:, 2]) + o))                    # noqa: E731
        line = [(-.40, 1.42), (-.30, 1.28), (-.36, 1.16), (-.24, 1.02), (-.28, .92)] if i else [(-.46, 1.50), (-.40, 1.34), (-.48, 1.20), (-.40, 1.06)]
        on_head([ribbon([top(*p) for p in line], np.linspace(.5, 1, len(line)) * .040 * h.k, deep, h.R @ A(0, -.2, 1), .012, len(line))], i)
        out["Head" + mark_ + "Glow"].append(ribbon([top(*p, .020) for p in line], np.linspace(.3, 1, len(line)) * .020 * h.k, light, h.R @ A(0, -.2, 1), .012, len(line)))
    # where the stone has burst: a stone of light in a golden rim, seams of gold run out from it
    def wound(part, glow, p, way, r, up=(0, 0, 1), arms=(25, 140, 250)):
        g = Ground(part)
        q = g.hit(p, way)
        if q is None:
            return
        o = unit(A(way))
        out.setdefault(part, grow(part, [])[part])
        out[part].append(plate(q, o, up, ngon(6, r * 1.34, 1.12), [(1, -.20), (1, .05), (.88, .09)], [gold * .72, gold], gold * 1.05))
        out[part].append(plate(q + o * .07, o, up, ngon(6, r, 1.12), [(1, 0), (1, .03)], [deep], deep))
        out.setdefault(glow, []).append(plate(q + o * .09, o, up, ngon(6, r * .86, 1.12), [(1, 0), (1, .03), (.62, .075)], [light, light], light))
        for n, a in enumerate(arms):
            a, L = np.radians(a), r * (2.0 + 1.1 * (n % 2))
            d, e = A(np.sin(a), np.cos(a)), A(np.cos(a), -np.sin(a))
            line = [(*(d * r * 1.2), .9), (*(d * L * .55 + e * r * .30), 1.0), (*(d * L * .78 - e * r * .18), .7), (*(d * L * 1.1 + e * r * .12), .1)]
            out[part] += g.crack(p, way, up, [line], .030 * (r / .3) ** .5, gold, 1, .015)
    wound("Body", "BodyGlow", (0, -1.9, 2.95), (0, -1, .02), .40, arms=(40, 110, 160, 215, 262, 325))
    for s, side in ((1, "L"), (-1, "R")):
        wound("Body", "BodyGlow", (0, .12, 3.30), (s, 0, .05), .20)
        wound("LegF" + side, "LegF" + side + "Glow", (0, -1.12, 2.55), (s, 0, 0), .20)
        wound("LegH" + side, "LegH" + side + "Glow", (0, 1.75, 2.72), (s, 0, 0), .22)
    metal = A(168, 98, 26), A(246, 178, 48), A(255, 230, 134)
    out.update(cuffs({"FL": ((1.62, -1.25, 1.78), (1.62, -1.55, .92), .52, .52), "FR": ((-1.62, -.85, 1.74), (-1.60, -1.00, .92), .52, .52), "HL": ((1.22, 1.32, 1.88), (1.20, 2.46, 1.12), .76, .30), "HR": ((-1.22, 1.52, 1.86), (-1.20, 2.74, 1.14), .76, .30)},
                     metal, (46, 66, 144), .08, metal, .52))
    return out


def SabreCub(a):
    def sabres(an, h, part):
        """the two great teeth of amber: they grow out of the upper lip and curve back to their points, a ring of gold round each"""
        amber, gold = [A(190, 84, 20), A(214, 108, 26), A(236, 140, 34), A(250, 176, 66), A(255, 228, 156)], A(246, 184, 56)
        for s in (1, -1):
            q = [h.at(A(p) * (s, 1, 1)) for p in ((.290, .10, -.52), (.346, .03, -.74), (.348, .02, -1.06), (.336, .08, -1.38), (.322, .20, -1.66))]          # outside of the slender lower jaw (sabre_parts() in _bare_cats.py)
            an.add(part + "Face", tube(q, A([(.085, .100), (.118, .122), (.098, .100), (.064, .066), (.006, .006)]) * h.k, amber, h.R @ A(0, -1, .2), 8, 13, False),
                   tube([h.at(A(.342, .045, -.66) * (s, 1, 1)), h.at(A(.345, .032, -.71) * (s, 1, 1)), h.at(A(.346, .026, -.76) * (s, 1, 1))], A([.128, .150, .128]) * h.k, gold, h.R @ A(0, -1, .2), 8, 3, False))
    a.lo[0], a.hi[0] = -99, 99                              # its paws were drawn out sideways to the width of its carved twin
    faces(a, brow=(110, 48, 30), more=sabres, nose=.92, size=.82, tusk=(.6, .9))
    a.out("HeadFace", list(range(len(a.parts["HeadFace"].faces))))
    a.out("JawFace", list(range(len(a.parts["JawFace"].faces))))
    a.out("Head", list(range(len(a.parts["Head"].faces))))                                                      # mane, whiskers and the thong of which only pieces looked out
    a.out("HeadGlow", list(range(len(a.parts["HeadGlow"].faces))))
    a.out("Jaw", list(range(len(a.parts["Jaw"].faces))))


def sabre_cub():
    """the mane of an old hunter: a bristling crest of dark umber from the brow over the hump, cream on cheeks, throat and breast; amber has grown out of its shoulders"""
    h = NOW["faces"][0][1]
    dark, umber, rust, sand = A(62, 32, 30), A(112, 58, 40), A(178, 98, 50), A(240, 176, 100)
    shade, cream, white = A(206, 176, 146), A(244, 228, 200), A(255, 250, 238)
    amber = A(176, 76, 16), A(232, 128, 30), A(255, 184, 74), A(255, 236, 170)
    c = Coat([(-3.30, 5.50, .96, .92, 1.10), (-2.90, 5.42, 1.30, 1.18, 1.46), (-2.40, 5.16, 1.56, 1.22, 1.70), (-1.75, 4.86, 1.70, 1.12, 1.74), (-1.05, 4.56, 1.62, 1.02, 1.46), (-.30, 4.28, 1.38, .86, 1.12), (.8, 3.9, 1.10, .70, .90)], 31)
    bare = lambda w: lambda g: abs(g) < w                                                                       # noqa: E731
    side = lambda i, g: (dark, umber, rust, sand) if abs(g) < 1.35 else (umber, rust, sand, cream) if abs(g) < 1.9 else (shade, cream, white)      # noqa: E731
    hair = [c.core(.02, 2.7, umber * .72)]
    for j, (at, n, half, long, wide, lift) in enumerate(((2.35, 13, 112, 1.55, .240, .30), (1.92, 15, 134, 1.80, .250, .36), (1.48, 16, 148, 1.95, .250, .38), (1.05, 16, 154, 1.85, .240, .36), (.66, 15, 154, 1.60, .220, .32))):
        hair += c.round(at, n, half, long, wide, lift, side, shift=.5 * (j % 2), skip=bare(.62) if j > 3 else None)
    for at, n, long, wide, lift in ((.36, 14, 1.25, .185, .24), (.08, 14, .92, .155, .18)):
        hair += c.round(at, n, 152, long, wide, lift, (shade, cream, white), skip=bare(1.32))
    t = np.linspace(0, 1, 6)
    crest = []
    for k, y in enumerate(np.linspace(-2.85, 2.35, 21)):    # bristles stand up from between the ears over the hump down to the loins
        for x0 in (0,) if k % 2 else (-.24, .24):
            tall, back = np.interp(y, (-2.85, -1.6, .4, 2.35), (.95, 1.12, .80, .40)) * c.r.uniform(.88, 1.12), np.interp(y, (-2.85, 2.35), (1.0, .85)) * c.r.uniform(.9, 1.1)
            o = c.skin(np.interp(y, c.m[:, 0], c.s), x0 * .6) if y < .5 else A(x0 * .8, y, np.interp(y, (.5, 1.2, 2.35), (4.62, 4.36, 4.18)))
            p = o - A(0, 0, .22) + np.stack([x0 * 1.3 * t + c.r.normal() * .05 * t, back * t ** 1.5, (tall + .22) * np.sin(np.pi / 2 * t ** .85)], 1)
            d = np.gradient(p, axis=0)
            crest.append(c.lay(p, unit(np.stack([np.full(6, x0 * .9 if x0 else .25), -d[:, 2], d[:, 1]], 1)), .215 * np.interp(y, (-2.8, 2.35), (1, .66)), (dark, umber, rust), 1.03, .22, .08))
    hair += hanging(c, ((-2.20, 7, 1.20, 3.70, 1.70, .26), (-2.62, 7, 1.12, 4.00, 1.80, .25), (-3.00, 6, .86, 4.24, 1.55, .23), (-3.32, 4, .54, 4.42, 1.10, .20)), (shade, cream, white))
    r, body = np.random.default_rng(5), []
    for y, x, k in ((-1.25, -1.18, 1.75), (-.80, 1.20, 1.60), (2.10, .52, 1.0), (1.72, -.56, .86)):
        s = 1 if x > 0 else -1
        q = c.skin(np.interp(y, c.m[:, 0], c.s), .86 * s, .22) if y < 0 else A(x, y, 4.02)
        o = unit(A(.62 * s, .10, .80))
        for a, L, w in ((0, 1.0, 1.0), (60, .70, .84), (140, .56, .74), (215, .74, .84), (300, .58, .74)):
            d = A(np.cos(np.radians(a)), np.sin(np.radians(a)), 0) * (a > 0)
            body.append(crystal(q + d * .20 * k - o * .16, o + A(0, .30, .25) + d * .62, L * k * r.uniform(.94, 1.06), .165 * k * w, amber, 6, .4))
    # its stripes: painted, broad at the back and pointed towards the belly
    parts = {"Body": body}
    out = {}
    for s, side_ in ((1, "L"), (-1, "R")):
        g = Ground("Body")
        for i, (y, z) in enumerate(((.78, 4.10), (1.12, 4.04), (1.44, 3.96))):
            parts["Body"] = parts["Body"] + stripes(g, s, [[(0, .0), (.05, -.30), (.02, -.62), (-.10, -1.0 + .10 * i)]], .085, dark * 1.15, at=(0, y, z))
        for i in range(3):                                  # three scars of light on the open flank
            at = (0, -.12 + .21 * i, 3.55)
            line = [[(-.10 * s, .40, .2), (-.02 * s, .10, 1), (.04 * s, -.12, 1), (.12 * s, -.40, .2)]]
            parts["Body"] += g.crack(at, (s, 0, 0), (0, 0, 1), line, .075, dark, 1, .015)
            out.setdefault("BodyGlow", []).extend(g.crack(at, (s, 0, 0), (0, 0, 1), line, .040, (255, 255, 255), .9, .035))
        for tag, y0, z0, lean in (("F", -1.42 if s > 0 else -1.24, 3.30, .10), ("H", 1.82, 3.10, -.30)):
            g2, got = Ground("Leg" + tag + side_), []
            for i in range(4):
                q = .40 * i
                d_, far = (1, 1.0) if i % 2 == 0 else (-1, .80)          # in turns from the back and from the front edge
                got += stripes(g2, s, [[(.58 * d_, .10), (.30 * d_, .06), ((.58 - .72 * far) * d_, -.06)]], .078 - .006 * i, dark * 1.15, at=(0, y0 + lean * q, z0 - q))
            parts["Leg" + tag + side_] = got
    paint = [mark(h, ((.86 + .02 * i, -.20 - .13 * i), (1.10, -.17 - .13 * i), (1.42, -.10 - .12 * i)), (.012, .044, .034), dark * 1.15, s) for s in (1, -1) for i in range(2)]
    top = lambda x, y: h.at((x, y, np.interp(y, SIDE[:, 0], SIDE[:, 2]) + .010))                                  # noqa: E731
    paint += [ribbon([top(x * s, y0), top(x * s * 1.1, y0 + .14), top(x * s * 1.25, y0 + .30)], A(.012, .042, .030) * h.k, dark * 1.15, h.R @ A(0, -.2, 1), .02) for s in (1, -1) for x, y0 in ((.09, .98), (.25, 1.06))]
    on_head(paint + forelock(h, ((umber, rust), (dark, umber, rust), (dark, umber, rust)), ((1.34, 5, .34, .55), (1.50, 6, .42, .72), (1.68, 6, .46, .86)), 3, .34, .100))
    beard = []
    for x, L in ((0, 1.10), (.14, .92), (-.14, .92), (.27, .66), (-.27, .66)):
        o = h.jaw.at((x, -1.10 + .45 * abs(x), -.22))
        beard.append(blade([o, o + A(0, .02, -.45 * L), o + A(-x * .15, .12, -L)], .082 * h.k, np.tile(A(x * .8, -1, 0), (3, 1)), A((shade, cream, white)), .06))
    on_head(beard, jaw=True)
    tail = [tube([(0, 2.62, 3.45), (0, 3.20, 3.52), (.06, 3.70, 3.86), (.10, 3.95, 4.36)], [.28, .32, .32, .14], [umber, umber, dark, dark], n=8, m=9)]
    tail += brush([(0, 2.60, 3.45), (0, 3.25, 3.55), (.08, 3.80, 3.95), (.12, 4.02, 4.60)], ((.02, 7, .95, .28, .17, (umber, rust, sand)), (.22, 8, 1.15, .36, .18, (umber, rust, sand)), (.44, 8, 1.20, .38, .18, (dark, umber, rust)), (.66, 7, 1.10, .30, .17, (dark, umber, rust)), (.84, 5, .85, .16, .15, (dark, dark, umber))), 8)
    got = {n: grow(n, q)[n] for n, q in parts.items()}
    on_head(hair + crest[:14])
    got["Body"] += crest[14:]
    bronze = A(110, 58, 30), A(208, 134, 56), A(246, 190, 96)
    for tag, k, w in (("FL", (1.46, -1.30, 2.25), (1.42, -2.00, 1.05)), ("FR", (-1.46, -.86, 2.25), (-1.42, -1.35, 1.05))):
        got.update(recuff(tag, k, w, .56, .46, bronze, (112, 66, 52), .085))
    return dict(HeadGlow=gleam(h), Tail=tail, **got, **out)


def SnowLeopard(a):
    faces(a, brow=(66, 60, 112), nose=.90, size=.80)
    strip(a, "Head", "Jaw", "WingL", "WingR")
    for n in ("LegFL", "LegFR"):                            # the plates stood beside its shoulders like boards: new ones lie on them
        a.out(n, [j for q in a.pieces(n) for j in q[0]])
    for n in ("Body", "BodyGlow"):                          # its chain hung before its face: a slim torc carries the violet stone over the fur
        a.out(n, [j for q in a.pieces(n) for j in q[0]])


def snow_leopard():
    """the thick winter fur of the high snow round neck and chest, rosettes in the coat, wings of long cut ice"""
    h = NOW["faces"][0][1]
    shade, snow, white, ink, slate = A(128, 122, 182), A(214, 214, 240), A(250, 250, 255), A(66, 60, 112), A(142, 136, 190)
    ice = A(28, 70, 180), A(60, 128, 230), A(130, 200, 250), A(240, 250, 255)
    c = Coat([(-3.02, 3.30, .60, .66, .74), (-2.70, 3.24, .84, .84, .98), (-2.30, 3.08, 1.02, .96, 1.16), (-1.80, 2.86, 1.10, .92, 1.20), (-1.25, 2.68, 1.06, .78, 1.02), (-.5, 2.55, .98, .66, .80)], 13)
    soft = dict(fall=(88, 78, 52, 26, 6), more=16, sizes=(.8, 1.0, 1.0, 1.2))
    fur = [c.core(.02, 1.9, shade * .8)]
    ears_ = lambda w: lambda g: abs(g) < w                                                                     # noqa: E731
    for j, (at, n, half, long, wide, lift, tones) in enumerate(((1.62, 13, 128, .85, .150, .20, (shade, snow, snow)), (1.30, 15, 146, 1.00, .155, .24, (shade, snow, white)), (.98, 16, 156, 1.05, .155, .26, (shade, snow, white)), (.66, 16, 158, 1.00, .150, .26, (shade, snow, white)),
                                                               (.36, 15, 156, .85, .135, .22, (slate, snow, white)), (.10, 14, 150, .65, .115, .16, (slate, snow, white)))):
        fur += c.round(at, n, half, long, wide, lift, tones, shift=.5 * (j % 2), skip=ears_(.9) if j > 4 else None, **soft)
    fur += hanging(c, ((-1.95, 7, .84, 2.05, 1.05, .16), (-2.25, 7, .80, 2.25, 1.10, .16), (-2.52, 6, .62, 2.42, .95, .15), (-2.76, 4, .40, 2.52, .70, .13)), (shade, snow, white))
    silver = A(112, 130, 190), A(204, 218, 246), A(250, 253, 255)
    torc = [(.86, -1.90, 3.00), (.98, -2.22, 2.42), (.84, -2.56, 1.94), (.48, -2.82, 1.60), (0, -2.94, 1.46)]
    torc = torc + [(-x, y, z) for x, y, z in torc[-2::-1]]
    fur.append(tube(torc, [.035, .045, .052, .060, .066, .060, .052, .045, .035], silver[1] * .92, (0, -1, .5), 6, 25, False))
    set_, stone = jewel(A(0, -3.01, 1.40), unit(A(0, -1, .15)), (0, .15, 1), .19, (190, 130, 255), silver, 8, 1.35)
    fur += set_
    # rosettes: broken rings of dark flecks round a grey heart, on flank and haunch; single flecks on the legs
    r = np.random.default_rng(6)

    def rosette(g, y, z, s, size):
        got, a0 = [], r.uniform(0, 6.28)
        got += spot(g, (0, y, z), (s, 0, .02), ngon(7, size * .62, .92, a0), slate * 1.06, high=.006)
        for i, half in enumerate((.86, .74, .58)):          # three thick broken arcs of uneven length
            a = a0 + 2 * np.pi * i / 3 + r.uniform(-.12, .12)
            w = np.linspace(a - half, a + half, 5)
            line = A([(np.sin(q) * size * k, np.cos(q) * size * k * .92) for q, k in zip(w, r.uniform(.94, 1.12, 5))] + [(np.sin(q) * size * .56, np.cos(q) * size * .52) for q in w[::-1]])
            m = line.mean(0)
            got += spot(g, (0, y - s * m[0] * -1.0, z + m[1]), (s, 0, .02), line - m, ink)
        return got
    parts = {"Body": fur}
    for s, side in ((1, "L"), (-1, "R")):
        g = Ground("Body")
        for y, z, k in ((-.30, 2.34, .23), (.12, 2.64, .20), (.16, 2.10, .22), (.56, 2.38, .22), (-.22, 1.84, .16)):
            parts["Body"] = parts["Body"] + rosette(g, y, z, s, k)
        g, parts["LegH" + side] = Ground("LegH" + side), []
        for y, z, k in ((1.44, 2.54, .22), (1.90, 2.68, .20), (1.72, 2.18, .20), (1.26, 2.12, .15)):
            parts["LegH" + side] += rosette(g, y, z, s, k)
        g = Ground("LegF" + side)
        parts["LegF" + side] = [q for y, z, k in (((-1.78, 1.44, .10), (-1.46, 1.26, .08), (-1.98, 1.20, .07)) if s > 0 else ((-.90, 1.42, .10), (-1.20, 1.22, .08), (-.86, 1.10, .07))) for q in spot(g, (0, y, z), (s, 0, 0), ngon(5, k, 1.2, y), ink)] + lames("LegF" + side, s, -1.42, 2.92, .92, .56, (ice[1] * .8, ice[2], ice[3]), A(96, 178, 244), 3, .02)
    # each wing: a strong arm of ice, long blades that fan out, two shorter rows over their roots
    root, wrist, face, wings = A(.62, -.85, 3.15), A(1.55, -.70, 4.35), unit(A(.45, -.62, .55)), []
    arm = wrist - root
    wings += [crystal(root - arm * .16, arm, np.linalg.norm(arm) * 1.18, .30, (ice[0], ice[1], ice[2]), 6, .1), crystal(wrist - A(.10, .06, .22), (.30, -.42, .86), .92, .19, ice[1:], 6, .3), crystal(wrist - A(.0, .0, .12), (.72, -.30, .50), .62, .14, ice[1:], 6, .3),
              crystal(wrist - A(.1, -.02, .16), (-.28, -.45, .76), .60, .14, ice[1:], 6, .3)]
    ends = ((2.75, .10, 6.60), (3.35, .75, 6.25), (3.82, 1.45, 5.65), (3.95, 2.10, 4.95), (3.70, 2.55, 4.28), (3.15, 2.75, 3.72), (2.40, 2.70, 3.30))
    for row, (k0, k1, wide, lift, tones) in enumerate(((0, 1.0, .30, 0, ice), (0, .66, .25, .16, (ice[0] * 1.15, ice[1], ice[2], ice[3])), (0, .40, .22, .30, (ice[1], ice[2], ice[3])))):
        for i, e in enumerate(ends if row == 0 else ends[:-1]):
            q = i / 6 if row == 0 else (i + .5) / 6
            e = A(e) if row == 0 else (A(ends[i]) + A(ends[i + 1])) / 2
            o = wrist * (1 - .90 * q) + root * .90 * q + face * lift
            d = (e - o) * k1
            t = np.linspace(0, 1, 6)[:, None]
            bow = A(.20, -.14, .26 - .22 * q) * np.linalg.norm(d) * .22
            p = o - d * .06 + d * 1.06 * t + bow * np.sin(np.pi * t) + face * (.05 * (i % 2))
            wings.append(blade(p, wide * (1 - .16 * abs(q - .4)), np.tile(face, (6, 1)), A(tones), .07, .30, .22, .55, (1.06, .80, .55), (.85, 1.0, 1.08)))
    lights = {}
    from _voxel import mirror
    for n, s in (("WingL", 1), ("WingR", -1)):
        parts[n] = wings if s > 0 else [mirror(q) for q in wings]
        lights[n + "Glow"] = [star4((A(e) * .62 + wrist * .38 + face * .20 + A(.06, -.04, .10)) * (s, 1, 1), face * (s, 1, 1), (0, 0, 1), k, (255, 255, 255)) for e, k in ((ends[1], .24), (ends[3], .24))]
    # the cat's marks on brow and crown, whiskerless and calm
    top = lambda x, y, o=.0: h.at((x, y, o))                                                                     # noqa: E731
    paint = []
    for s in (1, -1):
        for x, y0, y1, z in ((.20, 1.30, 1.52, 1.18), (.37, 1.40, 1.58, 1.10), (.12, 1.60, 1.84, 1.25), (.32, 1.70, 1.88, 1.10)):
            paint.append(ribbon([top(x * s * q, y, np.interp(y, SIDE[:, 0], SIDE[:, 2]) + .010) for q, y in ((1, y0), ((1 + z) / 2, (y0 + y1) / 2), (z, y1))], A(.014, .042, .014) * h.k, ink, h.R @ A(0, -.1, 1), .02))
        paint.append(mark(h, ((1.12, -.20), (1.28, -.22), (1.46, -.30)), (.010, .030, .008), ink, s))
    on_head(paint)
    ears = {n: grow(n, [])[n] for n in ("EarL", "EarR")}
    got = {}
    for n, q in parts.items():
        got[n] = q if n.startswith("Wing") else grow(n, q)[n]
    return dict(HeadGlow=grow("HeadGlow", [])["HeadGlow"], BodyGlow=stone, **got, **lights, **ears)


def PolarisBear(a):
    measured(a, dict(light=((226, 238, 255), (176, 200, 246), (118, 144, 210)), coat=(62, 92, 204), nose=(30, 36, 84), pit=(14, 16, 44), gum=(150, 40, 76), tongue=(236, 96, 140), tooth=(250, 252, 255)))
    faces(a, brow=(128, 174, 250), more=round_ears((134, 156, 240), .58, (.64, 1.50, .32)), long=1.02, nose=.90, size=.96, tusk=(1.15, 1.1), gape=.70)
    for n in ("EarL", "EarR"):
        a.out(n, list(range(len(a.parts[n].faces))))
    for n in ("ArmL", "ArmR"):                              # under each pauldron two more plates of which only the rims looked out of the arm
        a.out(n, [j for q in a.pieces(n) if len(q[0]) == 56 for j in q[0]])
        s = 1 if n[-1] == "L" else -1
        for m in (n, n + "Glow"):
            a.move(m, by=(.10 * s, -.05, .03), size=1.05, about=(1.85 * s, -.1, 5.6))
    a.move("BodyGlow", (-1, -2, 2), (1, -.5, 3.6), (0, -.20, 0))      # the stars on its belly lie on the fur, the amulet hangs over it
    a.move("BodyGlow", (-.5, -3, 3.7), (.5, -1, 5), (0, -.24, 0))
    a.move("Body", (-.62, -3, 3.2), (.62, -1.08, 4.98), (0, -.24, 0))
    for n, s in (("ShinL", 1), ("ShinR", -1)):              # the greaves stood before its shins like shields
        _fit.wrap(a, n, (-3, -2, .2), (3, 0, 2.5), out=(0, -1, .06), on=[n, "Leg" + n[-1]], gap=.02, bend=.8)


def polaris_bear():
    """a bear of the polar night: a mane of long heavy locks from brow to shoulders, deep blue and white at the ends like snow, the same fur at elbows and hips"""
    h = NOW["faces"][0][1]
    deep, blue, sky, snow = A(26, 40, 118), A(52, 84, 200), A(130, 178, 250), A(240, 247, 255)
    c = Coat([(-1.35, 6.05, .80, .66, .80), (-1.05, 5.98, 1.02, .90, 1.04), (-.70, 5.74, 1.16, 1.06, 1.16), (-.38, 5.34, 1.24, 1.14, 1.16), (-.16, 4.84, 1.28, 1.14, 1.10), (-.04, 4.2, 1.30, 1.12, 1.06)], 14)
    hang = dict(fall=(84, 80, 72, 60, 48), more=10, sizes=(.82, 1.0, 1.0, 1.2))
    bare = lambda w: lambda g: abs(g) < w                                                                       # noqa: E731
    end = (deep, blue, sky, snow)
    mane = [c.core(.02, 1.9, deep * .85)]
    for j, (at, n, half, long, wide, lift, tones) in enumerate(((1.38, 13, 180, 1.05, .240, .24, (deep, blue, sky)), (1.02, 14, 180, 1.35, .245, .30, end), (.68, 14, 178, 1.40, .235, .32, end), (.36, 14, 172, 1.20, .210, .28, end), (.08, 13, 166, .90, .175, .20, (blue, sky, snow)))):
        mane += c.round(at, n, half, long, wide, lift, tones, shift=.5 * (j % 2), skip=bare(.80) if j > 3 else None, **hang)
    on_head(forelock(h, ((blue, sky), (deep, blue, sky), (deep, blue, sky, snow)), ((1.30, 5, .34, .40), (1.46, 6, .40, .48), (1.64, 6, .44, .56)), 3, .10, .100))
    mane += hanging(c, ((-1.06, 7, .86, 5.10, .95, .20), (-1.28, 6, .70, 5.36, .90, .19)), end)
    dark = (deep, deep * 1.15, blue, sky)
    body = skirt("Body", (0, .22, 3.05), (0, 0, -1), 12, 1.05, .25, dark, arc=(48, 312), size=1.9, seed=4) + skirt("Body", (0, .26, 2.05), (0, .05, -1), 15, 1.05, .23, dark, arc=(34, 326), size=1.9, seed=5)
    # breast and belly: five rounds of fur over each other, white as snow round the amulet, night blue where the stars lie
    pale, dusk = (sky, snow, snow, snow), (blue, sky, sky, snow)
    a = NOW["air"]
    near = a.pick("Body", (-1.1, -3, 3.0), (1.1, -.50, 5.3), True)
    name = lambda f: {tuple(np.round(tuple(a.parts["Body"].verts[i]), 3)) for i in a.parts["Body"].faces[f]}      # noqa: E731
    at = {f: name(f) for f in near}
    low = [min(near, key=lambda f: np.mean(list(at[f]), 0) @ A(0, 1, 1.5))]                                     # the lower plate of its amulet: all that hangs together with the lowest face before the breast
    seen, more = set(at[low[0]]), True
    while more:
        more = [f for f in near if f not in low and at[f] & seen]
        low += more
        seen |= {v for f in more for v in at[f]}
    low = [([A(v) + (0, -.16, 0) for v in q], c, u) for q, c, u in a.out("Body", low)]                          # it had sunk into the locks
    amulet = a.out("Body", a.pick("Body", (-.62, -3, 3.2), (.62, -1.17, 4.98), True))                          # the fur is measured on the breast, not on what hangs before it
    body += skirt("Body", (0, .16, 4.88), (0, 0, -1), 8, .74, .235, pale, out=.13, size=1.9, seed=30, arc=(-60, 60))
    for i, (z, mid, rim) in enumerate(((2.98, dark, dark), (3.36, (deep, blue, blue, sky), dark), (3.74, dusk, end), (4.12, pale, end), (4.50, pale, end))):
        for arc, n, tones in (((-48, 48), 7, mid), ((48, 126), 6, rim), ((-126, -48), 6, rim)):
            body += skirt("Body", (0, .16, z), (0, 0, -1), n, .74, .235, tones, out=.13, size=1.9, seed=20 + i, arc=arc)
    a.into("Body", amulet + low)
    out = {"Mane": mane, **grow("Body", body)}
    for part, e, w, side in (("ForeL", (2.90, .20, 5.55), (3.35, -.45, 7.05), (0, 0, -1)), ("ForeR", (-2.75, -.45, 4.10), (-2.75, -1.75, 3.95), (0, .3, -1))):
        e, w = A(e), A(w)
        q = e + (w - e) * .16
        got = []
        if part == "ForeL":
            got = skirt(part, q, e - w, 11, .95, .20, end, seed=6, size=1.0)
        else:                                               # the arm before it: its fur hangs from the forearm
            g = Ground(part)
            for i, y in enumerate(np.linspace(-.55, -1.45, 5)):
                for x in (-.26, .0, .26):
                    z = g.hit((-2.75 + x, y, 3.9), (0, 0, -1))
                    if z is not None:
                        p = z + A(0, 0, .10) + A((x * .3, .16, -1)) * np.linspace(0, 1, 4)[:, None] * (.62 + .10 * (i % 2))
                        got.append(blade(p, .19, np.tile(unit(A(x * .4, -1, 0)), (4, 1)), A(end), .07, .3, .2, .6 if x > 0 else -.6, (1.0, .80, .52), (.74, 1, 1.06)))
        out.update(grow(part, got))
    line = [(0, 1.0, 2.26), (0, 1.42, 2.22), (0, 1.80, 2.00)]
    out["Tail"] = [tube(line, [.24, .28, .12], blue, n=7, m=7)] + brush(line, ((.05, 7, .70, .24, .16, dark), (.40, 7, .72, .26, .16, end), (.72, 6, .60, .16, .14, (blue, sky, snow))), 8)
    return dict(**out)


def BlazePanda(a):
    from _voxel import CALM
    white = (255, 250, 240)
    measured(a, dict(light=white, coat=(232, 104, 48), nose=(34, 20, 28), pit=(34, 10, 18), gum=(134, 32, 44), tongue=(244, 120, 120), tooth=(250, 242, 226)), snout=white)

    def kind(an, h, part):
        """a shut mouth without teeth, calm cheeks, large round ears: a white rim, dark inside, red behind"""
        h.ops = [q for q in h.ops if not (q[0] == "box" and q[1][1, 0] > .80 and .29 < np.abs(q[1][0]).min() < .31)]     # the three bars on the cheek
        h.ops = [q for q in h.ops if not (q[4] == "pale" and np.abs(q[1][0]).max() != .425)]                    # one soft lip on each side, no pads of a lion
        for i, q in enumerate(h.ops):
            if q[4] == "nose":                              # a small nose
                h.ops[i] = (q[0], q[1] * ((1, .74, .74, .80, 1) if q[0] == "slab" else ((.7,), (1,), (1,))), *q[2:])
            elif q[4] == "throat":                          # it had come out under the shut jaw
                h.ops[i] = (q[0], np.maximum(q[1], ((-9, -9), (-9, -9), (-.66, -9))), *q[2:])
        h.jaw.ops = [q for q in h.jaw.ops if q[4] != "pale"]
        h.jaw.box((-.36, .36), (-1.365, -.90), (-.31, -.035), .09, "pale")
        for q in an.parts[part] + an.parts["Jaw"]:         # a dark lip in the red of its mask, not violet
            q["C"] = np.where(np.abs(q["C"] - A(an.tones["lip"])).max(-1, keepdims=True) < 18, A((62., 22, 30)), q["C"])
        an.tones.update(ear=(96, 34, 42), rim=white)
        for tag in "LR":
            e = an.ear(h, tag, (.66, 1.40, .34), k=.84, rot=(-12, 30, 16))
            e.ops = [(*q[:4], "rim", q[5]) if q[4] == "coat" else q for q in e.ops]
            e.ops[2] = ("slab", e.ops[2][1] * (1, 1.17, 1.17, 1, 1) + (0, 0, 0, -.04, .04), e.ops[2][2] * 1.5, *e.ops[2][3:])       # a wide opening, so that the rim is narrow
            e.paint((-.6, .6), (.06, .5), (-.4, .9), "coat")
        an.parts["HeadFace"], an.parts["JawFace"] = [], []
    faces(a, more=kind, look=dict(rows=CALM, gape=-6), long=.50, nose=.56, size=.98, down=4)
    a.out("Head", list(range(len(a.parts["Head"].faces))))
    for n in ("EarL", "EarR", "EarLGlow"):
        a.out(n, list(range(len(a.parts[n].faces))))
    for n in ("ShinFL", "ShinFR"):
        a.out(n, [j for q in a.pieces(n) for j in q[0]])


def blaze_panda():
    """a red panda as heavy as a bear and kind of face: a thick coat in rounds from rust to gold, cream round the face, small living fires on brows, wrists and tail"""
    h = NOW["faces"][0][1]
    rust, red, gold, cream, white, wine = A(150, 46, 34), A(226, 98, 46), A(255, 170, 84), A(244, 214, 178), A(255, 248, 232), A(84, 30, 40)
    hot, amber, flame, tip = A(255, 226, 130), A(255, 180, 58), A(255, 112, 28), A(206, 44, 22)
    c = Coat([(-2.60, 4.20, 1.24, .98, 1.14), (-2.20, 4.14, 1.80, 1.14, 1.50), (-1.60, 3.98, 2.26, 1.26, 1.80), (-.85, 3.76, 2.30, 1.26, 1.80), (-.10, 3.46, 1.98, 1.14, 1.50), (.70, 3.12, 1.66, 1.02, 1.24), (1.40, 2.84, 1.36, .94, 1.04), (1.95, 2.66, 1.02, .78, .8)], 41)
    soft = dict(fall=(88, 78, 58, 30, 8), more=16, sizes=(.84, 1.0, 1.0, 1.18))
    coat, warm = (rust * 1.15, red, red * 1.02, gold), (red * .9, red, gold)
    lay = c.lay
    c.lay = lambda *a, **k: lay(*a, **{**dict(shade=(1.0, .88, .68), run=(.86, 1.0, 1.05)), **k})
    fur = [c.core(.05, 2.2, rust), c.core(3.0, 4.4, rust)]
    for j, (y, n, half, long, wide, lift, tones) in enumerate(((1.78, 12, 104, 1.05, .23, .22, coat), (1.46, 14, 108, 1.10, .24, .24, coat), (1.14, 14, 110, 1.05, .24, .24, warm), (.92, 14, 110, .90, .23, .22, warm),
                                                               (-.62, 17, 114, .95, .25, .22, coat), (-.98, 19, 120, 1.20, .26, .25, coat), (-1.34, 20, 124, 1.35, .26, .26, coat), (-1.70, 20, 126, 1.40, .26, .27, warm), (-2.02, 19, 128, 1.30, .25, .26, coat), (-2.32, 17, 128, 1.05, .23, .22, warm))):
        fur += c.round(float(np.interp(y, c.m[:, 0], c.s)), n, half, long, wide, lift, tones, shift=.5 * (j % 2), **soft)
    # cream round the face, in two rounds that lie back
    b = Coat([(1.00, -.14, .72, .46, .64), (1.35, -.14, .92, .60, .86), (1.9, -.18, 1.08, .72, 1.02), (2.8, -.25, 1.12, .76, 1.06)], 6, h.o, h.R, h.k)
    fan = dict(fall=(66, 46, 24, 6, 0), more=12, sizes=(.88, 1.0, 1.0, 1.14))
    ears = lambda g: abs(g) < 1.10                                                                              # noqa: E731
    lay_ = b.lay
    b.lay = lambda *a, **k: lay_(*a, **{**dict(shade=(1.0, .90, .74), run=(.92, 1.0, 1.02)), **k})
    face = b.round(.62, 24, 178, 1.05, .130, .26, (cream * .86, cream, white), skip=ears, **fan) + b.round(.32, 24, 178, .92, .122, .24, (cream, white, white), shift=.5, skip=ears, **fan) + b.round(.05, 22, 176, .72, .105, .16, (cream, white, white), skip=ears, **fan)
    face += forelock(h, ((red, red * 1.05), (red, gold * .96), (rust * 1.2, red)), ((1.10, 5, .34, .42), (1.28, 6, .42, .50), (1.50, 6, .46, .58)), 5, .18, .100)
    # the mask: white cheeks, a dark red tear from each eye to the corner of the mouth, a white spot over each eye
    def cheek(s, line, tone, high):
        """a patch of the coat that lies on the side of the face: line = (y, z) places round it"""
        ring = lambda k, o: [h.at(temple(m[0] + (y - m[0]) * k, m[1] + (z - m[1]) * k, s, o)) for y, z in line]      # noqa: E731
        m = np.mean(line, 0)
        return strips([ring(1, -.03), ring(1, high), ring(.90, high + .008)], [tone] * len(line), [(ring(.90, high + .008), tone)])
    paint, tear = [], A(128, 30, 34)
    for s in (1, -1):
        paint.append(cheek(s, ((1.05, -.25), (1.22, -.12), (1.46, -.16), (1.56, -.36), (1.44, -.58), (1.16, -.64), (.98, -.56)), white, .010))
        paint.append(cheek(s, ((.80, -.21), (.99, -.23), (1.03, -.42), (1.00, -.62), (.90, -.63), (.86, -.42)), tear, .024))
        q = h.at((.27 * s, .985, float(np.interp(.985, SIDE[:, 0], SIDE[:, 2])) + .004))
        paint.append(plate(q, h.R @ unit(A(.06 * s, -.55, .82)), h.R @ A(-.25 * s, .5, 1), ngon(9, .135 * h.k, .72, .2), [(1, -.10), (1, .030), (.84, .052)], [white * .92, white], white))
    on_head(face + paint)
    out = dict(HeadGlow=[], Brow=[])
    for i, s in enumerate((1, -1)):                         # a small fire burns over each brow
        q, light = fire(h.at((.33 * s, 1.24, .54)), h.R @ A(.16 * s, .20, 1), 6, .66, .095, .11, (hot, amber, flame, tip), 3 + i)
        out["Brow"] += q
        out["HeadGlow"] += light
    q, light = fire(A(.85, 3.55, 5.30), (-.25, -.10, 1), 9, 1.30, .19, .24, (hot, amber, flame, tip), 7)
    out["TailFace"], out["TailGlow"] = q, light
    gold_ = A(186, 112, 34), A(246, 182, 62), A(255, 226, 136)
    for tag, s, k, w in (("FL", 1, (1.80, -1.45, 2.05), (1.80, -1.98, 1.02)), ("FR", -1, (-1.80, -1.05, 2.05), (-1.80, -1.32, 1.02))):
        k, w, part = A(k), A(w), "Shin" + tag
        at = k + (w - k) * .46
        q, (p, o, up) = cuff(part, at, w - k, .52, gold_, (96, 44, 40), ("Leg" + tag,), .09)
        set_, stone = jewel(p, o, up, .19, (255, 84, 32), gold_, 8, 1.1)
        out.update(grow(part, q + set_ + stone))
        out["Fist" + tag], out["Fist" + tag + "Glow"] = [], []
        g = Ground(part, "Leg" + tag)
        for i, (dy, L) in enumerate(((-.42, .80), (.02, 1.12), (.46, .84))):       # fires along the outer side of the cuff
            e = g.hit(at + A(0, dy, -.10), (s, 0, 0))
            if e is not None:
                f, light = fire(e + A(.17 * s, 0, 0), (.24 * s, .10, 1), 5, L, .14, .13, (hot, amber, flame, tip), 11 + i)
                out["Fist" + tag] += f
                out["Fist" + tag + "Glow"] += light
        out.update(grow("Leg" + tag, skirt("Leg" + tag, k + A(0, .10, .70), (0, .1, -1), 16, .74, .22, warm, (part,), .16, 5, size=1.6)))
    # parts that its carved twin has need a surface: a crumb inside the shut mouth, the light of the ring that it no longer wears goes to the fire beside that ear
    return dict(JawGlow=[tongue(h)], EarLGlow=[out["HeadGlow"].pop(0)], HeadFace=[gem(h.at((0, 1.2, -.3)), .03, .03, (190, 90, 100))[0]], JawFace=[gem(h.jaw.at((0, -.5, -.15)), .03, .03, (190, 90, 100))[0]], **out, **grow("Body", fur))


def MechaDog(a):
    measured(a, dict(light=(196, 206, 232), coat=(222, 230, 248), nose=(54, 108, 240), pit=(16, 20, 36), gum=(30, 36, 60), tongue=(60, 230, 255), tooth=(214, 224, 246)))
    faces(a, brow=(54, 108, 240), long=1.32, nose=.62, size=.92, tusk=(1.1, .95), gape=1.0)
    a.out("Head", list(range(len(a.parts["Head"].faces))))
    line = A([(0, -1.40, 4.30), (0, -1.92, 5.02), (0, -2.22, 5.66), (0, -2.56, 6.12)])
    p = a.parts["Neck"]
    V = A([tuple(q) for q in p.verts])
    c = step()["nearest"](line, V)
    for q, v in zip(p.verts, c + (V - c) * (1.34, 1.16, 1.16)):         # its neck was thinner than its thighs
        q[:] = v


def mecha_dog():
    """its face from clean plates: blue fins over the brows, a crest, bars of light in the cheeks, an axle in the jaw; ears like two blades with a line of light"""
    h = NOW["faces"][0][1]
    white, steel, blue, navy, dark, light = A(222, 230, 248), A(176, 191, 224), A(54, 108, 240), A(38, 70, 176), A(48, 56, 86), A(255, 255, 255)
    top = lambda x, y, o=.0: h.at((x, y, np.interp(y, SIDE[:, 0], SIDE[:, 2]) + o - .10 * max(0, abs(x) - .30)))      # noqa: E731
    on = []
    for s in (1, -1):
        fin = [h.at((x * s, y, z)) for x, y, z in ((.12, .80, .16), (.40, .96, .34), (.66, 1.34, .50), (.84, 1.84, .74), (.96, 2.30, 1.06))]
        on.append(tube(fin, A([(.05, .035), (.115, .055), (.130, .060), (.085, .045), (.006, .006)]) * h.k, blue, h.R @ A(.35 * s, -.45, 1), 4, 9, False))
        on.append(mark(h, ((1.02, -.02), (1.30, -.02), (1.70, .04)), (.06, .16, .10), navy, s, .020))
        for z in (-.30, -.42):
            on.append(mark(h, ((.84, z), (1.10, z + .01), (1.42, z + .03)), (.045, .050, .040), dark, s, .018))
        c, o = h.at(temple(1.46, -.46, s, .0)), h.R @ A(s, 0, 0)
        up = h.R @ A(0, 0, 1)
        on += [plate(c, o, up, ngon(8, .24 * h.k, 1, .39), [(1, -.12), (1, .06), (.84, .10)], [dark * .8, dark * 1.5], dark), plate(c + o * .08, o, up, ngon(8, .12 * h.k, 1, .39), [(1, 0), (1, .05), (.8, .08)], [navy, blue], blue * 1.1)]
        on.append(ribbon([top(.30 * s, 1.18, .012), top(.34 * s, 1.44, .014), top(.36 * s, 1.88, .010)], A(.030, .070, .060) * h.k, steel, h.R @ A(.2 * s, -.2, 1), .03 * h.k))
    on.append(tube([top(0, .92, .02), top(0, 1.14, .08), top(0, 1.52, .13), top(0, 1.98, .06), top(0, 2.24, -.02)], A([(.05, .03), (.12, .08), (.14, .10), (.10, .07), (.03, .02)]) * h.k, blue, h.R @ A(0, -.2, 1), 6, 9, False))
    on.append(ribbon([h.at((0, .18, .055)), h.at((0, .46, .030)), h.at((0, .74, .030))], A(.10, .085, .12) * h.k, steel, h.R @ A(0, 0, 1), .025))
    on_head(on)
    on_head([slab(h.jaw.at((-.26, -1.24, -.30)), h.jaw.at((.26, -1.24, -.30)), h.jaw.R @ A(0, 1, .2), .16 * h.k, .05 * h.k, blue)], jaw=True)
    bars = [mark(h, ((.86, z), (1.10, z + .01), (1.38, z + .03)), (.018, .024, .014), light, s, .034) for s in (1, -1) for z in (-.30, -.42)]
    out = dict(HeadGlow=bars + gleam(h, long=.26), JawGlow=[tongue(h)])
    for n, s in (("EarL", 1), ("EarR", -1)):
        root, tip, look = h.at((.44 * s, 1.56, .34)), h.at((.86 * s, 2.02, 2.24)), h.R @ A(.30 * s, -1, .2)
        d = unit(tip - root)
        o = unit(look - d * (look @ d))
        out[n] = [ear(root, tip, look, .30 * h.k, white, navy, steel, (.02 * s, .08, 0)), plate(root + d * .10, d, o, ngon(8, .27 * h.k, .62, .39), [(1.05, -.22), (1.05, .10), (.92, .16)], [dark, dark * 1.4], dark)]
        out[n + "Glow"] = [blade([root + (tip - root) * t - o * .02 for t in (.16, .36, .58, .82)], .060 * h.k, np.tile(o, (4, 1)), light, .03, .5, .10, 0)]
    return out


HAIR = dict(LunarWolf=lunar_wolf, SparkWolf=spark_wolf, RimeWolf=rime_wolf, MagmaHound=magma_hound, CloudPuppy=cloud_puppy, VoidKitsune=void_kitsune, MarbleCerberus=marble_cerberus, SnowLeopard=snow_leopard,
            PrismFox=prism_fox, AstroCat=astro_cat, LaserPanther=laser_panther, SabreCub=sabre_cub, PolarisBear=polaris_bear, BlazePanda=blaze_panda, MechaDog=mecha_dog)
# steps are for thick fur; what is stone, machine or sleek keeps clear cut forms: there the steps had made rows of planks
OWN = dict(SparkWolf=dict(smooth="Ear"), RimeWolf=dict(smooth="Ear"), VoidKitsune=dict(smooth="Body|Leg|Shin"), MarbleCerberus=dict(smooth="Body|Leg|Shin"), LaserPanther=dict(smooth=".", wide=1), PrismFox=dict(smooth="Body|Leg|Shin"), AstroCat=dict(smooth="Body|Leg|Shin"))
_fit.KEEP.update({n: ("ShinFL", "ShinFR") for n in ("SparkWolf", "MagmaHound", "PrismFox", "AstroCat", "SabreCub", "CloudPuppy", "BlazePanda")})             # cuff() makes theirs
_fit.KEEP.update({n: ("ShinFL", "ShinFR", "ShinHL", "ShinHR") for n in ("MarbleCerberus", "VoidKitsune")})


def outwards(pieces):
    """a closed piece that looks inwards is turned round (a lock with hard kinks deceives blade()): the game does not draw such faces, the pictures here do"""
    for q in pieces:
        V = A(q["V"]) - A(q["V"]).mean(0)
        vol = sum(V[f[0]] @ np.cross(V[f[i]], V[f[i + 1]]) for f in q["F"] for i in range(1, len(f) - 1)) / 6
        if len(q["F"]) > 11 and vol < -.08 * np.prod(np.ptp(V, axis=0)):
            q["F"] = [tuple(f)[::-1] for f in q["F"]]


def _begin(f):
    def go(a):
        NOW.update(air=a, faces=[], sinks=[])
        f(a)
    return go


def _end(f):
    def go():
        got = f()
        for pieces in got.values():
            outwards(pieces)
        return got
    return go


ALL = {n: _begin(globals()[n]) for n in HAIR}
HAIR = {n: _end(f) for n, f in HAIR.items()}
