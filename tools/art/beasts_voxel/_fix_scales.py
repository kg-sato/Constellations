"""_fix_scales: what the audit of 30 December repaired on the dragons, lizards, snakes and dinosaurs. _step.py loads it (OWN, ALL, HAIR as in _step.py and _hover.py).
What was wrong with nearly all of them: the steps had turned necks into posts, trunks into boxes and thighs into turned crates. Neck, trunk and legs keep the clear cut forms of version B now
(`smooth`), and on dragons lie rows of hard scales (scales(), the lion's craft for animals without hair). Heads without steps lose the square box round the eye: orbit() grows out of the skull."""
import math
import sys

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import _fine
import _fit
import _hover
from _voxel import blade, curve, pit, tube, unit

A = np.array
TRUNK = "Neck|Body|Leg|Shin"
OWN = {}
ALL = {}
HAIR = {}


def own(ids, **k):
    for n in ids.split():
        OWN[n] = {**OWN.get(n, {}), **k}


# ------------------------------------------------------------------------------------------------ eyes of smooth heads

def orbit(step):
    """a head without steps had its drawn eyes in square boxes that looked like goggles. Here the socket sits in a mound with the outline of the eye itself, which grows out of the skull"""
    K, X, EY = step.K, step.X, step.EYE_Y

    def eye_blocks(e, coat, brow, lid, dark, fall=5, slant=0, s=1.0, almond=True):
        H = step.HOW
        s *= H.get("eye", 1)
        if H.get("fierce"):
            slant, fall = min(slant, -14), min(fall, -16)
        if H.get("gentle"):
            slant, fall = 0, 9
        q = dict(e=e, coat=coat, brow=brow, lid=lid, dark=dark, fall=fall, slant=slant, s=s)
        step.EYES.append(q)
        rows, px, z0 = step.drawing(q)
        deep, cell = .17 * len(rows[0]) * px, .030
        q["pit"] = deep, cell
        clay = step.EYES_OF(e.clay)
        rim = pit(rows)[1]
        n = np.roll(rim, -1, 0) - rim
        n = np.stack([n[:, 1], -n[:, 0]], 1) / np.hypot(*n.T)[:, None]
        n = n + np.roll(n, 1, 0)
        edge = rim + n / (n ** 2).sum(1, keepdims=True) * 2 * 1.35 * cell / px          # as funnel() of _voxel.py lays its ring of skin
        mid = (edge.min(0) + edge.max(0)) / 2
        out = H.get("mound", 1.0)

        def ring(y, k, up=0.0):
            p = mid + (edge - mid) * k
            return [e.at(A(((x - len(rows[0]) / 2) * px + .05, y, z0 - z * px + up)) * s) for x, z in p]
        m0 = len(clay.forms)
        e.clay.form(e.part, [ring(.80, 1.30, -.05), ring(.42 * out, 1.62, -.03), ring(.14 * out, 1.36, -.01), ring(EY + .2 * cell, 1.0)], coat, twin=True, solid=False)
        for m in clay.forms[m0:]:
            m["kind"], m["facet"] = "thin", True
        if brow:                                            # one slim bar that rises to the temple, right over the socket
            m0 = len(clay.forms)
            top = lambda x: np.interp(x, *A([(q_[0], q_[1]) for q_ in sorted([((x_ - len(rows[0]) / 2) * px + .05, z0 - z_ * px) for x_, z_ in edge if z_ < mid[1] + .01], key=lambda t: t[0])]).T)      # noqa: E731
            xs = np.linspace(edge[:, 0].min(), edge[:, 0].max(), 5)
            xs = (xs - len(rows[0]) / 2) * px + .05
            if slant < -8:                                  # past its highest place it runs on to the temple, or its end hung down over the corner of the eye
                peak = max(np.linspace(xs[0], xs[-1], 40), key=top)
                rise = lambda x: top(x) if x <= peak else top(peak) + .10 * (x - peak)                         # noqa: E731
            else:
                rise = top
            path = [e.at(A((x, -.080 + .95 * abs(x - .05) ** 2, rise(x) + .050)) * s) for x in xs]          # above the drawing: what covers it would push the eye out of its mound
            e.clay.tube(e.part, path, [(w * e.k * s, t * e.k * s) for w, t in ((.030, .040), (.055, .062), (.062, .066), (.058, .060), (.028, .034))], e.R @ A((0, -.8, .6)), brow, twin=True)
            for m in clay.forms[m0:]:
                m["kind"], m["facet"] = "thin", True
    step.eye_blocks = eye_blocks
    funnel = step.V_.funnel

    def one_colour(rows, at, look, deep, wide, back, top, skin):
        """the rim has the colour of the coat round the whole eye: where a painted stripe passed it, single pieces of the rim had been orange or bright green"""
        low, rim_ = pit(rows)
        c = np.median([skin(at(*(q + (q - rim_.mean(0)) * .25), 0)) for q in rim_], 0)
        return funnel(rows, at, look, deep, wide, back, top, lambda p: c)
    step.V_.funnel = one_colour


def plain(step):
    """locks are hair for _step.py: each is laid as three wedges beside each other. On an animal without hair they are thorns, shields and claws: there each stays the one closed piece that it was, with hard sides"""
    hair, was = tuple(step.HAIR), step.put
    step.HAIR = ()

    def put(self, b, grey=None):
        self.melt()
        for m in self.forms:
            if m.get("maker") in hair:
                m["facet"] = True
        return was(self, b, grey)
    step.put = put


# ------------------------------------------------------------------------------------------------ tools

def recipe():
    """the creature's own file, with its lines and its colours"""
    return sys.modules["__main__"]


def clear(a, part):
    p = a.parts[part]
    p.verts, p.faces, p.cols, p.uvs = [], [], [], []


def under(parts, n, root):
    while n in parts and n != root:
        n = parts[n].parent
    return n == root


def lean(a, k=1.0, side=.10, nose=.14, chin=.14, deep=.10, root="Head", frame=None):
    """a smooth head is drawn in as slim() of _step.py does it with the ones of steps: narrower, most of all at the nose and the jaw, its lower face less deep"""
    f, parts = frame or a.b.head, a.parts
    V = [(p, i) for n, p in parts.items() if p.verts and under(parts, n, root) for i in range(len(p.verts))]
    skull = parts[root]
    ids = {i for j in range(len(skull.faces)) for i in skull.faces[j]}
    S = (A([tuple(skull.verts[i]) for i in ids]) - f.o) @ f.R / f.k
    face = S[(np.abs(S[:, 0]) < 1.1) & (S[:, 2] < .8) & (S[:, 2] > -.6)]
    y0, y1, half = face[:, 1].min(), min(.6, face[:, 1].max()), np.quantile(np.abs(face[:, 0]), .96)
    Q = (A([tuple(p.verts[i]) for p, i in V]) - f.o) @ f.R / f.k
    front, low = np.clip((y1 - Q[:, 1]) / (y1 - y0), 0, 1.1), np.clip((.25 - Q[:, 2]) / .8, 0, 1.4)
    s = 1 - k * (side + nose * front + chin * low)
    x = np.where(np.abs(Q[:, 0]) < half, Q[:, 0] * s, Q[:, 0] - np.sign(Q[:, 0]) * half * (1 - s))
    z = np.where(Q[:, 2] < .1, .1 + (Q[:, 2] - .1) * (1 - k * deep), Q[:, 2])
    W = np.c_[x, Q[:, 1], z] @ f.R.T * f.k + f.o
    for (p, i), w in zip(V, W):
        p.verts[i] = Vector(w)


def rings_right(fit=_fit):
    """snug() of _fit.py: the outer corners of a small ring lie at other angles than its inner ones and were pressed flat onto the skin: a dark hole seemed to open in the front of a bracer"""
    import inspect
    was, new = inspect.getsource(fit.snug), None
    if was.count("(bins - t)))) < .06]") == 1:              # until it is put right there
        new = {}
        exec(compile(was.replace("(bins - t)))) < .06]", "(bins - t)))) < .20]"), fit.__file__, "exec"), fit.__dict__, new)
        fit.snug = new["snug"]


def tris(piece, smooth=False):
    """a piece of _voxel.py as the faces that Air.into() takes"""
    V, C = piece["V"], piece["C"]
    return [([V[f[0]], V[f[i]], V[f[i + 1]]], np.clip(A([C[f[0]], C[f[i]], C[f[i + 1]]]), 0, 255), [(64.0 * smooth, 0.0)] * 3) for f in piece["F"] for i in range(1, len(f) - 1)]


def lit(c, n):
    """how light a face is that looks along n: the game's own light hardly tells the sides apart"""
    return A(c, float) * (.80 + .24 * max(0, n[2]) - .16 * max(0, -n[2]) + .05 * abs(n[1]))


def shield(p, out, flow, wide, long, colours, thick=.07, high=.10, point=1.0, turn=0.0):
    """one hard scale: rooted at p, its free end along `flow`; a ridge down its middle, one half light and one dark, a dark rim. colours = (root, tip)"""
    o = unit(out)
    d = unit(A(flow, float) - o * (A(flow, float) @ o))
    x = np.cross(d, o)
    if turn:
        c, s = math.cos(turn), math.sin(turn)
        d, x = d * c + x * s, x * c - d * s
    at = lambda u, v, w: A(p, float) + x * u * wide + d * v * long + o * w                                       # noqa: E731
    L, R = [at(-.62, 0, 0), at(-1, .46, 0), at(-.52, .84 * point, 0)], [at(.62, 0, 0), at(1, .46, 0), at(.52, .84 * point, 0)]
    M = [at(0, 0, high * .55), at(0, .46, high), at(0, 1.0 * point, high * .30)]
    c0, c1 = A(colours[0], float), A(colours[-1], float)
    mix = lambda v: c0 + (c1 - c0) * np.clip(v, 0, 1)                                                            # noqa: E731
    out_, vs = [], (0, .46, .9)

    def put(q, cs, k=1.0):
        q = [A(v) for v in q]
        n = np.cross(q[1] - q[0], q[2] - q[0])
        if n @ (np.mean(q, 0) - (A(p) + d * long * .5 - o * .5)) < 0:
            q, cs, n = q[::-1], cs[::-1], -n
        n = unit(n)
        for i in range(1, len(q) - 1):
            out_.append(([q[0], q[i], q[i + 1]], np.clip(A([lit(cs[0], n), lit(cs[i], n), lit(cs[i + 1], n)]) * k, 0, 255), [(0.0, 0.0)] * 3))
    for S, k in ((L, 1.10), (R, .84)):
        for i in range(2):
            put([S[i], M[i], M[i + 1], S[i + 1]], [mix(vs[i])] * 2 + [mix(vs[i + 1])] * 2, k)
    put([L[2], M[2], R[2]], [mix(1)] * 3, 1.0)
    rim = [L[0], L[1], L[2], M[2], R[2], R[1], R[0]]
    for a, z in zip(rim, rim[1:]):
        put([a, z, z - o * thick, a - o * thick], [mix(.4)] * 4, .50)
    return out_


def skin_tree(a, names):
    """the skin of these parts, and what they wear"""
    F, V, H, W = [], [], [], []
    for n in names:
        if n not in a.parts:
            continue
        p, hard = a.parts[n], {j for q in a.pieces(n) for j in q[0]}
        for j, f in enumerate(p.faces):
            (FF, VV) = (H, W) if j in hard else (F, V)
            FF.append(tuple(range(len(VV), len(VV) + len(f))))
            VV += [tuple(p.verts[i]) for i in f]
    return BVHTree.FromPolygons(V, F), BVHTree.FromPolygons(W, H) if H else None


def scales(a, part, line, rows, arc, wide, long, tones, up=(0, 0, 1), lift=.10, high=.10, thick=.07, reach=2.4, on=None, gap=1.72, tip=1.16, seed=5, clear=.10, root=.80, point=1.0, side=.5, ground=None, most=1.30):
    """rows of hard scales that lie like roof tiles on a neck, a back, a flank. line = its middle from the head to the tail, arc = degrees from the ridge to which they reach on both sides (one, or
    from row to row), wide, long = half width and length of a scale (one, or from row to row), tones = a run of colours from the first row to the last. What the animal wears keeps its place"""
    r = np.random.default_rng(seed)
    if rows is None:                                        # each row covers the roots of the next
        rows = max(2, round(np.linalg.norm(np.diff(curve(line, 61), axis=0), axis=1).sum() / (np.mean(long) * .56)))
    T, H = skin_tree(a, on or [part])
    limbs = skin_tree(a, [n for n in a.parts if n.startswith(("Leg", "Arm")) and n != part])[0] if any(n.startswith(("Leg", "Arm")) for n in a.parts) else None
    line = A(line, float)
    ups = np.tile(A(up, float), (len(line), 1)) if np.ndim(up) == 1 else A(up, float)
    q_ = curve(np.c_[line, ups], 61)
    c, ups = q_[:, :3], q_[:, 3:]
    t = unit(np.gradient(c, axis=0))
    tones = A(tones, float)
    run = lambda v: A([np.interp(v, np.linspace(0, 1, len(tones)), q) for q in tones.T])                         # noqa: E731
    val = lambda q, v: float(np.interp(v, np.linspace(0, 1, len(np.atleast_1d(q))), np.atleast_1d(q)))           # noqa: E731
    got, n_ = [], 0
    for i in range(rows):
        v = (i + .5) / rows
        k = int(v * 60)
        p, d = c[k], t[k]
        u = unit(ups[k] - d * (ups[k] @ d))
        s = np.cross(d, u)
        w, l, g1 = val(wide, v), val(long, v), val(arc, v)
        far = [T.ray_cast(Vector(p + e_ * reach), Vector(-e_), reach)[0] for e_ in (u * math.cos(g) + s * math.sin(g) for g in np.radians(np.linspace(-g1, g1, 15)))]
        far = [np.linalg.norm(A(tuple(q)) - p) for q in far if q is not None]
        if not far:
            continue
        rad = float(np.median(far))
        step = math.degrees(w * gap / max(rad, .2))
        m = max(1, int(g1 / step))
        for g in [step * (j + (.5 if i % 2 else 0)) for j in range(-m - 1, m + 1)]:
            if abs(g) > g1 + .01:
                continue
            e = u * math.cos(math.radians(g)) + s * math.sin(math.radians(g))
            hit, nn, _, _ = T.ray_cast(Vector(p + e * reach), Vector(-e), reach)
            if hit is None:
                continue
            q, nn = A(tuple(hit)), A(tuple(nn))
            if np.linalg.norm(q - p) > most * rad:          # a thorn of the ridge, another limb
                continue
            nn = nn if nn @ e > 0 else -nn
            if nn @ e < .25:
                continue
            o = unit(e * side + nn * (1 - side))
            f = unit(d - o * (d @ o))
            if H is not None and (H.ray_cast(Vector(p + e * reach), Vector(-e), reach + .1)[0] is not None or H.find_nearest(Vector(q + f * l * .5))[3] < clear + w * .5):
                continue
            if ground is not None and q[2] < ground:
                continue
            q2 = T.ray_cast(Vector(q + f * l * .9 + o * 1.2), Vector(-o), 2.4)[0]                                 # its free end lies on the next one, wherever the skin goes there
            end = A(tuple(q2)) + o * lift if q2 is not None and abs((A(tuple(q2)) - q) @ o) < l * .7 else q + f * l * .9 + o * lift * .6
            if limbs is not None and any(limbs.ray_cast(Vector(k_ + o * 1.4), Vector(-o), 1.4)[0] is not None for k_ in (q, (q + end) / 2, end)):       # under a shoulder: its ends would come out of it
                continue
            z = q - o * .02 - f * l * .12
            f2 = unit(end - z)
            o2 = unit(o - f2 * (o @ f2))
            j_ = r.uniform(.94, 1.07)
            col = run(v) * (1.06 - .16 * abs(g) / 180) * j_
            got += shield(z, o2, f2, w * r.uniform(.94, 1.06), np.linalg.norm(end - z) * r.uniform(.97, 1.08), (col * root, col * tip), thick, high, point, r.normal() * .03)
            n_ += 1
    a.into(part, got)
    print("SCALES", part, n_, "of", len(got), "triangles", flush=True)


def belt(a, part, on, proud=.14, start=1.25, tall=.30, sunk=.07, panels=16, throat=False):
    """every ring of this part lies on the skin all round. Boxes with eight corners lay round these necks: each ring is cut into `panels`, and each of them goes to the skin under it, its two edges by themselves.
    Its outer side stands `proud` of the skin, its inner wall is `sunk` in it, so that nobody looks into it. tall: what sits on the ring and is so much higher goes with it, None = nothing.
    throat: the wall between its rim and the skin has the colour of the skin beside it; in dark gold one took it for the inside of a ring that is too wide"""
    T = skin_tree(a, on)[0]
    coat = [np.mean(np.reshape(a.parts[k].cols[j], (-1, 3)), 0) for k in on if k in a.parts for hard in [{j for q in a.pieces(k) for j in q[0]}] for j in range(len(a.parts[k].faces)) if j not in hard]          # as skin_tree() counts them
    of = lambda: [(q, r) for q, r in ((q, _fit.ring_like(_fit.verts(a, part, q[0]))) for q in a.pieces(part)) if r]      # noqa: E731
    wide = lambda q: np.ptp(_fit.verts(a, part, q[0]), 0).max()                                               # noqa: E731
    most = max(wide(q) for q, _ in of())
    turn, cut = np.linspace(-np.pi, np.pi, 72, endpoint=False), np.linspace(-np.pi, np.pi, panels + 1)
    for c0 in [r[0] for q, r in of() if wide(q) > .6 * most]:           # a stone in its setting is a ring too, but a small one
        q, (c, n, u, v, high) = min(of(), key=lambda t: np.linalg.norm(t[1][0] - c0))
        V = _fit.verts(a, part, q[0]) - c
        rim = _fit.hull2(np.stack([V @ u, V @ v], -1))
        was = lambda x: _fit.reach(rim, np.atleast_1d(x))                                                     # noqa: E731, B023
        depth = (was(np.arctan2(V @ v, V @ u)) - np.hypot(V @ u, V @ v)).max()
        levels, out_, in_, size = A((-.5, 0, .5)) * high, [], [], float(was(turn).max() * start)
        for h in levels:
            got = []
            for x, far in zip(turn, was(turn) * start):
                d = np.cos(x) * u + np.sin(x) * v
                hit = T.ray_cast(Vector(c + n * h + d * far), Vector(-d), float(far))[0]
                got.append(np.nan if hit is None else (A(tuple(hit)) - c) @ d)
            got = A(got)
            if np.isnan(got).sum() > 12:
                continue
            got = np.where(np.isnan(got), np.nanmedian(got), got)
            got = np.median([np.roll(got, k) for k in (-2, -1, 0, 1, 2)], 0)          # a thorn or a fin on the neck does not widen it
            near = np.abs(np.angle(np.exp(1j * (turn[None] - cut[:, None]))))
            out_.append((h, A([got[k < .23].max() for k in near]) / np.cos(np.pi / panels) + proud)), in_.append((h, A([got[k < .30].min() for k in near]) - sunk))
        if not out_:
            print("BELT", part, "no skin inside a ring", flush=True)
            continue

        def on_(x, h, rows):
            """the straight side of the panel in this direction, between the edges of the ring"""
            i = min(max(int(np.searchsorted(cut, x)) - 1, 0), panels - 1)
            f, w = x - cut[i], cut[i + 1] - cut[i]
            return float(np.interp(h, [k for k, _ in rows], [r[i] * r[i + 1] * np.sin(w) / (r[i] * np.sin(f) + r[i + 1] * np.sin(w - f)) for _, r in rows]))
        ring = set(q[0])
        for name in (part, part + "Glow") if tall is not None else ():
            p = a.parts.get(name)
            for g in a.pieces(name) if p else ():
                ids = sorted({i for j in g[0] for i in p.faces[j]})
                W = A([tuple(p.verts[i]) for i in ids]) - c
                X, Y, Z = W @ u, W @ v, W @ n
                m, ga = (Z.min() + Z.max()) / 2, np.arctan2((Y.min() + Y.max()) / 2, (X.min() + X.max()) / 2)
                gr = np.hypot((Y.min() + Y.max()) / 2, (X.min() + X.max()) / 2) - was(ga)[0]
                if name == part and g[0][0] in ring or abs(m) > high * .5 + tall or np.ptp(Z) > high + tall or not -.40 < gr < .60:
                    continue
                k = on_(ga, np.clip(m, -high / 2, high / 2), out_) - was(ga)[0]
                for i, w in zip(ids, W):
                    p.verts[i] = Vector(c + w + (u * np.cos(ga) + v * np.sin(ga)) * k)
        new = []
        for f, col, uv in a.out(part, q[0]):
            one = np.ndim(col) == 1                         # one colour for the face, not one for each corner
            col = [col] * len(f) if one else col
            for i in range(panels):                         # the piece of this face that lies in the panel
                P = [np.r_[A(x, float) - c, A(y, float)] for x, y in zip(f, col)]
                mid = (cut[i] + cut[i + 1]) / 2
                if min(np.cos(mid) * (k[:3] @ u) + np.sin(mid) * (k[:3] @ v) for k in P) < 0 and max(np.cos(mid) * (k[:3] @ u) + np.sin(mid) * (k[:3] @ v) for k in P) < 0:
                    continue
                for x, way in ((cut[i], 1), (cut[i + 1], -1)):
                    side = way * (np.cos(x) * v - np.sin(x) * u)
                    keep = []
                    for k, z in zip(P, P[1:] + P[:1]):
                        dk, dz = k[:3] @ side, z[:3] @ side
                        if dk >= -1e-9:
                            keep.append(k)
                        if (dk > 1e-9) != (dz > 1e-9) and abs(dk - dz) > 1e-9 and dk * dz < 0:
                            keep.append(k + (z - k) * dk / (dk - dz))
                    P = keep
                if len(P) < 3:
                    continue
                out, wall = [], False
                for k in P:
                    x, y, h = k[:3] @ u, k[:3] @ v, k[:3] @ n
                    t, r = np.clip(np.arctan2(y, x) if abs(np.arctan2(y, x) - mid) < 1 else np.arctan2(y, x) + np.sign(mid) * 2 * np.pi, cut[i], cut[i + 1]), np.hypot(x, y)
                    d = was(t)[0] - r
                    r = on_(t, h, out_) - d
                    if d > .5 * depth:
                        r = min(r, on_(t, h, in_))
                    out.append((c + (u * np.cos(t) + v * np.sin(t)) * r + n * h, k[3:]))
                    wall |= d > .5 * depth
                if throat and wall:
                    m, h = np.mean([k for k, _ in out], 0) - c, float(np.mean([k[:3] @ n for k in P]))
                    d = np.cos(mid) * u + np.sin(mid) * v
                    hit = T.ray_cast(Vector(c + n * (h + np.sign(h) * .12) + d * size), Vector(-d), size)
                    if hit[2] is not None:
                        out = [(k, coat[hit[2]]) for k, _ in out]
                for j in range(1, len(out) - 1):
                    t3 = [out[0], out[j], out[j + 1]]
                    if np.linalg.norm(np.cross(t3[1][0] - t3[0][0], t3[2][0] - t3[0][0])) > 1e-6:
                        new.append(([tuple(k) for k, _ in t3], tuple(t3[0][1]) if one else [tuple(k) for _, k in t3], uv if np.ndim(uv) == 0 else [tuple(uv[0])] * 3))
        a.into(part, new)
        print("BELT", part, "ring of %.2f..%.2f now %.2f..%.2f, %d triangles" % (was(turn).min(), was(turn).max(), min(r.min() for _, r in out_), max(r.max() for _, r in out_), len(new)), flush=True)


def lip(a, part="Head", over=.02, deepest=.16):
    """where the steps of the cheek have covered the dark line of the lip it comes out until it lies on them"""
    f, p = a.b.head, a.parts[part]
    V = A([tuple(q) for q in p.verts])
    Q = (V - f.o) @ f.R / f.k
    dark = [j for j, c in enumerate(p.cols) if np.max(np.mean(np.reshape(c, (-1, 3)), 0)) < 40]
    _, at = np.unique(V.round(3), axis=0, return_inverse=True)
    at = at.ravel()
    line = [j for g in _fine.groups_of([[int(at[i]) for i in p.faces[j]] for j in dark]) if np.ptp(Q[[i for k in g for i in p.faces[dark[k]]]], 0).max() > .5 for j in (dark[k] for k in g)]
    ids, own_ = A(sorted({i for j in line for i in p.faces[j]})), set(line)
    T = BVHTree.FromPolygons([tuple(q) for q in Q], [tuple(q) for j, q in enumerate(p.faces) if j not in own_])
    for s in (1, -1):
        mine = ids[Q[ids, 0] * s > .05]
        ys = np.linspace(Q[mine, 1].min() + .05, Q[mine, 1].max() - .02, 40)
        need = []
        for y in ys:
            near = mine[np.argsort(np.abs(Q[mine, 1] - y))[:10]]
            out, z = np.abs(Q[near, 0]).max(), Q[near, 2]
            hits = [T.ray_cast(Vector((2.5 * s, y, h)), Vector((-s, 0, 0)), 2.5)[0] for h in np.linspace(z.min(), z.max(), 5)[1:-1]]
            hits = [abs(h[0]) for h in hits if h is not None]
            need.append(max(0.0, max(hits) + over - out) if hits else 0.0)
        print("LIP", s, " ".join("%.2f" % k for k in need), flush=True)
        end = next((i for i, k in enumerate(need) if k > deepest), len(need))       # its end lies deep in the cheek: it goes further in, or a splinter of it looks out behind the last step
        need = np.max([need, np.r_[need[1:], 0], np.r_[0, need[:-1]]], 0)
        need = np.where(np.arange(len(need)) < end, np.minimum(need, deepest), -.30)
        for i in mine:
            q = Q[i] + (s * float(np.interp(Q[i, 1], ys, need)), 0, 0)
            p.verts[i] = Vector(f.R @ (q * f.k) + f.o)


def shrink(a, root, k, about=None):
    """a limb and everything on it gets smaller round its hinge"""
    o = A(tuple(a.parts[root].pivot)) if about is None else A(about, float)
    for n, p in a.parts.items():
        if under(a.parts, n, root):
            for q in p.verts:
                q[:] = o + (A(tuple(q)) - o) * k
    for e, on in a.b.on.items():
        if on and under(a.parts, on, root):
            a.b.emit[e] = Vector(o + (A(tuple(a.b.emit[e])) - o) * k)


def star(at, look, r, colour, thick=.07, waist=.24):
    """a star with four long points"""
    n = unit(look)
    x = unit(np.cross((0, 0, 1.0), n))
    z = np.cross(n, x)
    rim = [A(at, float) + (x * math.sin(t) + z * math.cos(t)) * r * (1 if k % 2 == 0 else waist) for k, t in enumerate(np.arange(8) * math.pi / 4)]
    out = []
    for s in (1, -1):
        for k in range(8):
            q = [A(at, float) + n * s * thick, rim[k], rim[(k + 1) % 8]]
            m = np.cross(q[1] - q[0], q[2] - q[0])
            q = q if m @ n * s > 0 else q[::-1]
            out.append((q, np.tile(np.clip(lit(colour, unit(np.cross(q[1] - q[0], q[2] - q[0]))), 0, 255), (3, 1)), [(0.0, 0.0)] * 3))
    return out


def gem(at, r, half, colour, low=None, high=None, n=4):
    """a splinter: a pyramid up and one down on n corners; low, high = how deep the lower, how high the upper one is, if not `half`"""
    o, out = A(at, float), []
    rim = [o + A((math.cos(t), math.sin(t), 0)) * r for t in 2 * math.pi * (np.arange(n) + .5) / n]
    for tip in (o + (0, 0, half if high is None else high), o - (0, 0, half if low is None else low)):
        for k in range(n):
            q = [tip, rim[k], rim[(k + 1) % n]]
            m = np.cross(q[1] - q[0], q[2] - q[0])
            q, m = (q, m) if m @ (np.mean(q, 0) - o) > 0 else (q[::-1], -m)
            out.append((q, np.tile(np.clip(lit(colour, unit(m)) * (1.0 if k % 2 else .86), 0, 255), (3, 1)), [(0.0, 0.0)] * 3))
    return out


# ------------------------------------------------------------------------------------------------ settings

BUT_HEAD = "(?!Head|Jaw|Snout)"
# heads in steps, but in larger ones: calm planes, as on the crocodile and the hydra of the reference; everything behind the head in clear cut forms
own("NebulaDragon StormDragon EmberWyrm PlasmaRex FrozenHydra SpectrumGlider DeepjawCroc ZephyrDragonfly", smooth=BUT_HEAD, count=40)
# skin without scales, ice, beaks and casques: no steps at all
own("CircuitCobra GumdropFrog NeonAxolotl SapdropGecko CinderSalamander KaleidoChameleon DialTriceratops SunbaskIguana CrownQuetzal ParadoxPtero AuroraWyrm", smooth=".")
own(" ".join(OWN) + " TeslaEel IcefallKoi SingularitySerpent PendulumAnkylo RelicPlesio PiscesTwins", wide=1, crisp=1)                       # their cuffs and plates were made for the limbs of version B: these keep that size


for n_, k_ in dict(StormDragon=45, PlasmaRex=48, EmberWyrm=48, FrozenHydra=53).items():      # at 40 the end of the snout swallowed their nostrils or cut the line of the lip: the steps nearest to it that leave both whole
    own(n_, count=k_)
for n_, k_ in dict(StormDragon=1.28, EmberWyrm=1.28, PlasmaRex=1.18, ParadoxPtero=1.22, RelicPlesio=1.15, NebulaDragon=1.10, FrozenHydra=1.08, CinderSalamander=1.08).items():     # small under such horns and crests
    own(n_, eye=k_)


# ------------------------------------------------------------------------------------------------ the creatures

for n_ in ("FrozenHydra", "NebulaDragon", "EmberWyrm"):    # their collars and plates had been made larger there for the steps: now they fit as they were made
    _hover.ALL.pop(n_, None)


def noses(a, frames=None, near=.03):
    """nostrils that hang before a snout whose tip the steps have taken off sink until they lie on it"""
    for part, R in (frames or {"Head": a.b.head.R}).items():
        p, way = a.parts[part], unit(A(R)[:, 1])            # into the head
        V = A([tuple(q) for q in p.verts])
        dark = [j for j, c in enumerate(p.cols) if np.max(np.mean(np.reshape(c, (-1, 3)), 0)) < 62]
        _, at = np.unique(V.round(3), axis=0, return_inverse=True)
        at = at.ravel()
        for g in _fine.groups_of([[int(at[i]) for i in p.faces[j]] for j in dark]):
            ids = [dark[i] for i in g]
            q = V[[i for j in ids for i in p.faces[j]]]
            if np.ptp(q, 0).max() > .42 or len(ids) > 40:
                continue
            own_ = set(ids)
            T = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(f) for j, f in enumerate(p.faces) if j not in own_])
            m, front = q.mean(0), (q @ way).min()
            hits = [T.ray_cast(Vector(m + (v - m) * .8 - way * ((v @ way) - front + .6)), Vector(way), 2.0)[0] for v in q]
            hits = [A(tuple(h)) @ way for h in hits if h is not None]
            if len(hits) > 3 and np.median(hits) - front > near + .02:
                by = way * (np.median(hits) - near - front)
                for i in {i for j in ids for i in p.faces[j]}:
                    p.verts[i] = Vector(A(tuple(p.verts[i])) + by)
                print("NOSE", part, round(float(np.median(hits) - front), 3), flush=True)


def gone(a, *names):
    """what hovered beside it for no reason leaves the creature: it was no part of the carved twin"""
    for n in names:
        a.new.pop(n, None)
        for q in [q for q in a.parts if q == n or a.parts[q].parent == n]:
            del a.parts[q]


def NebulaDragon(a):
    """a post for a neck; plates like boards beside the legs. The neck bends now, a mantle of hard scales runs from violet behind the horns into the night of its back"""
    R = recipe()
    noses(a)
    L = curve([*A(R.NECK)[::-1], (0, -1.05, 3.72), (0, -.2, 3.45)], 41)
    scales(a, "Neck", L[2:29], None, (112, 124), (.20, .30), (.52, .82), [(196, 92, 255), (132, 66, 246), (84, 44, 218)], up=(0, 1, .35), root=.52, tip=1.30, side=.75, most=1.22)
    scales(a, "Body", [(0, -1.25, 3.35), (0, 0, 3.25), (0, 1.3, 3.12), (0, 2.3, 3.0)], None, (62, 56), .27, .74, [(84, 44, 218), (72, 38, 206), (84, 44, 218)], root=.52, tip=1.28, side=.8, most=1.22)
    for t in ("FL", "FR", "HL", "HR"):
        _fit.wrap(a, "Leg" + t, (-3, -4, 2), (3, 4, 4), on=["Leg" + t, "Body"], bend=.8)
    for t in ("FL", "FR"):
        _fit.wrap(a, "Shin" + t, (-3, -4, 1), (3, 4, 2.4), on=["Shin" + t, "Leg" + t], bend=.8)


def StormDragon(a):
    """body like planks, wing arms like crates, the breast plate hung before the chest like a bag, a yellow bar in the air (a star seen from its edge)"""
    R = recipe()
    noses(a)
    a.drop("Body", (-1, -3, 1.3), (1, -2, 3))
    belt(a, "Neck", ("Neck",), proud=.12, throat=True), lip(a)
    navy, deep = (14, 84, 160), (18, 112, 186)
    scales(a, "Neck", curve([*A(R.NECK)[::-1], (0, -1.3, 2.86)], 31), None, (92, 100), (.27, .32), (.72, .86), [navy, navy, deep], root=.55, tip=1.34, side=.75, most=1.2)
    scales(a, "Body", [(0, q[0], q[1]) for q in R.TRUNK], None, (76, 70), .32, .84, [navy, deep, deep, navy], root=.55, tip=1.32, side=.8, most=1.22)
    st = [q[1] for q in a.pieces("SparksGlow")]
    clear(a, "SparksGlow")
    for m in st:
        a.into("SparksGlow", gem(m, .17, .30, (255, 236, 80)))


def EmberWyrm(a):
    """all of it one dark mass behind its wings: scales that glow at their ends now part neck, shoulders and tail from the wings; the tablets with signs are splinters of ember"""
    R = recipe()
    ash, ember, fire = (96, 38, 62), (176, 42, 40), (236, 92, 36)
    up = [np.cross(unit(R.NECK[min(i + 1, 8)] - R.NECK[max(i - 1, 0)]), (1.0, 0, 0)) for i in range(9)]
    up = [q if q[1] > 0 else -q for q in up]
    N = A(R.NECK)
    for part, i, j, t in (("Neck2", 8, 4, (ember, ash)), ("Neck", 4, 0, (ash, ash))):
        k = range(i, j - 1, -1)
        scales(a, part, [N[n] for n in k], None, 112, (.25, .28), (.62, .74), t, up=[up[n] for n in k], root=.60, tip=1.62, side=.75, most=1.2)
    C, r = A(R.COIL), R.ROUND
    for part, i, j in (("Coil", 0, 4), ("Coil2", 4, 8), ("Coil3", 8, 12), ("Coil4", 12, 15), ("Coil5", 15, 17)):
        scales(a, part, C[i:j + 1], None, 104, (r[i] * .44, r[j] * .44), (r[i] * 1.1 + .1, r[j] * 1.1 + .1), [(ash, ember, fire)[int(k)] for k in np.linspace(i / 18, j / 18, 3) * 2.4], root=.55, tip=1.5, side=.8, most=1.25)
    at = [q[1] for q in a.pieces("Runes")]
    clear(a, "Runes"), clear(a, "RunesGlow")
    for m in at:
        a.into("Runes", gem(m + (0, 0, .11), .27, .52, (92, 40, 62), low=.02) + gem(m - (0, 0, .11), .27, .52, (92, 40, 62), high=.02))
        a.into("RunesGlow", gem(m, .30, .20, (255, 190, 78)))


def FrozenHydra(a):
    """three necks of plain blocks: they bend now, each with its own mantle of ice scales that grow paler towards the heads; the collars lie on the skin, the spear that hung in the air is gone"""
    R = recipe()
    a.spear("Body", (.4, 0, 3.9), (1.8, .8, 6))
    gone(a, "Spear")
    noses(a, {"Head" + t: q[3] @ q[1].R for t, q in a.b.heads_.items()})
    for n, (line, r0, r1) in R.NECKS.items():
        c = curve(line, 41)[::-1]
        d = unit(np.gradient(c, axis=0))
        back = [unit(q) for q in np.cross(np.cross(d, (0, .75, .66)), d) * -1]
        back = [q if q @ (0, .75, .66) > 0 else -q for q in back]
        scales(a, n, c[3:40], None, 104, (r1 * .40, r0 * .38), (r1 * 1.05, r0 * .98), [(110, 196, 255), (54, 142, 248), (26, 92, 226)], up=back[3:40], root=.55, tip=1.30, side=.75, most=1.22)
    scales(a, "Body", [(0, q[1], q[2]) for q in R.BACK[::-1]], None, (70, 64), .32, .88, [(26, 92, 226), (30, 100, 232), (26, 92, 226)], root=.55, tip=1.30, side=.8, most=1.2)


def PlasmaRex(a):
    """trunk and thighs like turned crates: a rex with hips, calves and a broad breast now; dark scales down its neck and back carry the flames"""
    R = recipe()
    noses(a), fangs(a, back=.10)
    belt(a, "Neck", ("Neck",), proud=.13, tall=.75, throat=True)
    dark, red = (132, 14, 34), (196, 26, 30)
    scales(a, "Neck", [*A(R.NECK)[::-1], (0, -1.0, 4.75)], None, (100, 112), (.26, .30), (.62, .78), [red, dark], up=(0, 1, .8), root=.60, tip=1.40, side=.75, most=1.2)
    scales(a, "Body", A(R.BACK)[::-1], None, (80, 74), .30, .80, [dark, dark, red], root=.60, tip=1.40, side=.8, most=1.22)


def fangs(a, part="HeadFace", frame=None, back=0.0, wide=9.0):
    """the roots of the teeth had pierced the dark line of the lip: they stand a little deeper and further in"""
    f = frame or a.b.head
    p = a.parts.get(part)
    if p is None:
        return
    ids = {i for j, c in enumerate(p.cols) if np.mean(c) > 165 for i in p.faces[j]}
    for i in ids:
        q = (A(tuple(p.verts[i])) - f.o) @ f.R
        if abs(q[0]) > wide * f.k:                          # the pale end of a barbel is no tooth
            continue
        q[0] *= .955
        q[2] -= .045 * f.k
        q[1] += back * f.k
        p.verts[i] = Vector(f.R @ q + f.o)


def rooted(a, part, low, tall, deep=.05):
    """thorns that stand above the skull after lean() has drawn it in sink until their foot is in it. low: they begin above this height of the head, tall: at least so high"""
    f, p = a.b.head, a.parts[part]
    V = A([tuple(q) for q in p.verts])
    Q = (V - f.o) @ f.R / f.k
    _, at = np.unique(V.round(3), axis=0, return_inverse=True)
    at, up = at.ravel(), A(f.R)[:, 2]
    for g in _fine.groups_of([[int(at[i]) for i in face] for face in p.faces]):
        ids, own_ = sorted({i for j in g for i in p.faces[j]}), set(g)
        z = Q[ids, 2]
        if z.min() < low or np.ptp(z) < tall or len(g) > 60:
            continue
        T = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(q) for j, q in enumerate(p.faces) if j not in own_])
        foot = [i for i in ids if Q[i, 2] < z.min() + .12 * np.ptp(z)]
        hits = [T.ray_cast(Vector(V[i] + up * .9 * f.k), Vector(-up), 3.0 * f.k)[0] for i in foot]
        gaps = [(V[i] - A(tuple(h))) @ up for i, h in zip(foot, hits) if h is not None]
        if gaps and max(gaps) > -deep * f.k:
            by = max(gaps) + deep * f.k
            for i in ids:
                p.verts[i] = Vector(V[i] - up * by)
            print("ROOTED", part, round(float(max(gaps)), 3), flush=True)


def GumdropFrog(a):
    """a face of steps and crumbs, a trunk like a crate: a horned toad in clear cut forms now, with thorns on its brow instead of boxes"""
    noses(a), fangs(a), lean(a, .55)
    rooted(a, "Head", .55, .22)


def NeonAxolotl(a):
    """a noisy face, a long thin body, boxes at its gills, half a chain in the air"""
    a.drop("Neck", (.6, -2.6, 1.0), (1.6, -1.6, 2.95))
    noses(a), lean(a, .5)


def SapdropGecko(a):
    """neck and head like stacked blocks"""
    noses(a), fangs(a), lean(a, .8)


def CinderSalamander(a):
    """body and thighs like crates; the diadem stood off its forehead like a visor"""
    noses(a), fangs(a)
    a.take("Crown", "Head", (-1, -4.6, 3.2), (1, -2.9, 4.3), motion="reign")
    lean(a, .8)
    a.lift("Crown", (0, .10, .50), (20, 0, 0), .84)        # as the others: it rests on nothing, so it hovers


def KaleidoChameleon(a):
    """the casque was a block that stood up, the eyes were drawn on nothing: the turrets that carry them are back"""
    noses(a), fangs(a)


def SunbaskIguana(a):
    """neck, trunk and legs like boxes, the plates beside the legs"""
    noses(a), fangs(a), lean(a, .7)
    for t in ("FL", "FR", "HL", "HR"):
        _fit.wrap(a, "Leg" + t, (-4, -6, 1), (4, 6, 5), on=["Leg" + t, "Shin" + t, "Body"], bend=.7)


def CrownQuetzal(a):
    """neck like a plank, a muzzle of white strips, two golden rings of which only halves looked out of the feathers of the coil"""
    noses(a), fangs(a)
    a.drop("Tail3")
    belt(a, "Tail2", ("Tail", "Tail2", "Tail3"), throat=True)


def CircuitCobra(a):
    """the foot of the neck was a box, the muzzle a block; two ends of light were cut off by the rim of the hood"""
    noses(a), fangs(a, back=.09), lean(a, .6)
    p = a.parts["HeadFace"]                                 # the gum round its sabres lay on the lip like a lump of clay
    gum = [j for j, c in enumerate(p.cols) if (lambda m: m[0] > 110 and m[1] < 80 and 80 < m[2] < 170)(np.mean(np.reshape(c, (-1, 3)), 0))]
    for s in (1, -1):
        ids = sorted({i for j in gum for i in p.faces[j] if p.verts[i][0] * s > 0})
        if ids:
            q = A([tuple(p.verts[i]) for i in ids])
            o = (q.min(0) + q.max(0)) / 2
            for i, v in zip(ids, (q - o) * (.80, .80, .62) + o + (-.02 * s, .13, -.05)):
                p.verts[i] = Vector(v)
    for s in (1, -1):
        a.drop("HoodLGlow" if s > 0 else "HoodRGlow", (2.4 if s > 0 else -2.95, -.1, 4.4), (2.95 if s > 0 else -2.4, .7, 5.0))


def ParadoxPtero(a):
    """a bird of planks: neck, breast and beak are clean forms now"""
    noses(a)


def DialTriceratops(a):
    """trunk and legs like crates that had swallowed its saddle cloth"""
    noses(a)


def DeepjawCroc(a):
    noses(a)


def SpectrumGlider(a):
    """the lobes hung before its mouth"""
    noses(a)


def TeslaEel(a):
    """rings that cut into the neck, a spear in the air, shells like crumbs on its coil"""
    R = recipe()
    gone(a, "Spear")
    fangs(a)
    for n in ("Tail", "Tail2"):                             # shells
        ids = [j for q in a.pieces(n) if len(q[0]) == 46 for j in q[0]]
        a.out(n, ids)
    for k, i in enumerate(R.RINGS[:2]):                     # round the neck, clear of it on all sides
        n = "Ring%d" % (k + 1)
        V = np.vstack([[tuple(v) for v in a.parts[q].verts] for q in (n, n + "Glow")]).astype(float)
        o = (V.min(0) + V.max(0)) / 2
        G = np.unique(A([tuple(v) for v in a.parts[n + "Glow"].verts]).round(3), axis=0)
        axis = np.linalg.svd(G - G.mean(0), full_matrices=False)[2][2]
        axis = axis if axis @ R.WAY[i] > 0 else -axis
        turn = Vector(axis).rotation_difference(Vector(R.WAY[i])).to_matrix()
        inner = np.linalg.norm(np.cross(G - o, axis), axis=1).min()
        s = (R.R[i] * 1.12 + .16) / inner
        for q in (n, n + "Glow"):
            for v in a.parts[q].verts:
                v[:] = turn @ (Vector(v) - Vector(o)) * s + Vector(R.LINE[i])


def IcefallKoi(a):
    """a thorn of ice hung behind its cheek without a root, the barbels were bent wire"""
    noses(a), fangs(a)
    h = a.b.head
    clear(a, "Whiskers")
    for s in (1, -1):
        for path, r in ((((.20, -1.42, .10), (.70, -1.70, .16), (1.22, -1.40, -.16), (1.50, -.60, -.44), (2.02, .06, -.10), (2.30, .30, .55)), .085), (((.22, -1.22, -.16), (.50, -1.30, -.56), (.86, -.98, -1.02), (1.22, -.44, -1.20)), .065)):
            a.into("Whiskers", tris(tube([h.at((x * s, y, z)) for x, y, z in path], [r * k for k in np.interp(np.linspace(0, 1, len(path)), (0, .5, 1), (1, .85, .12))], [(255, 206, 60)] * (len(path) - 1) + [(255, 240, 170)], n=5, m=14)))


def SingularitySerpent(a):
    noses(a), fangs(a)


def PendulumAnkylo(a):
    """two ends of chain hung between its legs"""
    noses(a), fangs(a)
    for s in (1, -1):
        a.drop("Body", (2.25 if s > 0 else -3, -1.5, 1.5), (3 if s > 0 else -2.25, .8, 3.0))


def RelicPlesio(a):
    """the golden hoops stood off its neck"""
    fangs(a)
    belt(a, "Neck", ("Neck", "Body"), proud=.12, tall=None)
    _fit.snug(a, "Neck2")


def PiscesTwins(a):
    """of the golden collars only brackets looked out of the skin"""
    for n in ("Body", "Twin"):
        _fit.snug(a, n)
    R = recipe()
    for q in (R.ONE, R.TWO):                                # neither head stands in the middle: each has a frame of its own
        fangs(a, q.head["HeadFace"], type("Frame", (), dict(o=A(q.at, float), R=A(R.K.turn(q.rot), float), k=R.HEAD_K)), wide=.62)


def AuroraWyrm(a):
    """the best prize of the paid egg. Its body was a heap of small bright pieces: now one calm coil, dark ice above and pale ice below, the northern lights as one line along each flank from the tip of
    the tail to the throat; rows of hard scales on its back; the mane is laid like the wolf's, in the colours of the lights; the small fins no longer cover the coil"""
    R = recipe()
    L, W, U = R.LINE, R.WIDE, A(R.UP)
    pale, glass, sea, blue, night = (150, 222, 246), (84, 184, 240), (40, 128, 226), (44, 86, 212), (92, 62, 214)
    for part, i, j, tones in (("Neck", 60, 43, (pale, glass)), ("Chest", 45, 31, (glass, (60, 154, 232))), ("Body", 33, 18, ((60, 154, 232), sea)), ("Tail", 20, 8, (sea, blue)), ("Tail2", 10, 1, (blue, night))):
        k = range(i, j - 1, -1)
        r = [W[n] for n in (i, j)]
        scales(a, part, [L[n] for n in k], None, 88, [q * .42 + .03 for q in r], [q * 1.10 + .10 for q in r], tones, up=[U[n] for n in k], lift=.08, high=.09, thick=.07, root=.50, tip=1.32, gap=1.66, side=.7)
    # the mane: rounds of wedges down the ridge of neck and chest
    g = np.random.default_rng(4)
    run = A([(110, 255, 150), (60, 244, 226), (76, 164, 255), (150, 92, 255), (255, 92, 212)], float)
    at = lambda v: A([np.interp(np.clip(v, 0, 1), np.linspace(0, 1, 5), q) for q in run.T])                      # noqa: E731
    for part, i, j, long0, long1 in (("Mane", 60, 45, 2.5, 2.6), ("Mane2", 45, 32, 2.5, 1.3)):
        clear(a, part)
        got = []
        for n_, n in enumerate(range(i, j, -1)):
            v = (60 - n) / 27
            p, up = L[n], U[n]
            d = unit(L[max(n - 1, 0)] - L[min(n + 1, 60)])   # down the neck
            s = np.cross(d, up)
            for m in ((0, -26, 26, -56, 56) if n_ % 2 else (-13, 13, -40, 40, -70, 70)):
                e = up * math.cos(math.radians(m)) + s * math.sin(math.radians(m))
                size = np.interp(n, (j, i), (long1, long0)) * (1.0 - .34 * abs(m) / 60) * g.uniform(.86, 1.12)
                x = np.linspace(0, 1, 6)[:, None]
                rise = np.interp(abs(m), (0, 60), (.66, .22))
                path = p + e * W[n] * .86 + d * size * x * .95 + e * size * rise * np.sin(np.pi * .60 * x) + s * math.copysign(.10, m or g.normal()) * size * x ** 2
                w = .23 * (size / 2) ** .5 * g.uniform(.92, 1.10)
                c = at(v + g.normal() * .05)
                got.append(blade(path, w, np.tile(e, (6, 1)), A([c * .45 + A((10, 30, 90)) * .35, c, c * .50 + 128]) * g.uniform(.93, 1.05), .12, .28 if g.random() < .5 else .72, .20, g.uniform(-1, 1), (1.0, .80, .52), (.86, 1.0, 1.05)))
        a.into(part, [q for b_ in got for q in tris(b_)])
    st, sg = a.pieces("Stars"), []                          # splinters of ice hung in the air like crumbs: stars of ice, as the others
    clear(a, "Stars")
    for _, mid, *_ in st:
        sg += star(mid, (mid[0], mid[1], 0), .42, (236, 250, 255))
    a.into("Stars", sg)
    for tag in "LR":
        shrink(a, "Fin" + tag, .66)
        sd = 1 if tag == "L" else -1
        h = a.b.head
        clear(a, "Whisker" + tag)
        path = [h.at((x * sd, y, z)) for x, y, z in ((.22, -1.66, .06), (.60, -1.94, .0), (1.02, -1.46, -.40), (1.36, -.66, -.66), (1.95, .20, -.42), (2.62, .92, .10))]
        a.into("Whisker" + tag, tris(tube(path, [.085, .10, .09, .075, .05, .012], [at(q) * .95 for q in (.10, .22, .40, .62, .85, 1)], n=5, m=16)))


ALL.update({n: f for n, f in list(globals().items()) if n[0].isupper() and callable(f) and getattr(f, "__module__", "") == __name__})

_main = sys.modules.get("__main__")
_pid = (getattr(_main, "ARGS", None) or [""])[0]
GROUP = ("ZephyrDragonfly GumdropFrog KaleidoChameleon SpectrumGlider StormDragon TeslaEel NebulaDragon CinderSalamander PlasmaRex EmberWyrm IcefallKoi NeonAxolotl CircuitCobra SingularitySerpent "
         "PendulumAnkylo DialTriceratops ParadoxPtero RelicPlesio SapdropGecko CrownQuetzal DeepjawCroc SunbaskIguana FrozenHydra AuroraWyrm PiscesTwins").split()
if _pid in GROUP and hasattr(_main, "eye_blocks"):
    orbit(_main)
    plain(_main)
    rings_right()
