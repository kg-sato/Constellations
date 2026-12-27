"""wing_bones (2026-12-25, the owner: "increase how animated our wings look"): puts bones into a finished pair of wings, one chain a feather, shard,
blade or rib, so that Flight/WingMotion can move each of them.

python tools/art/wing_bones.py [Id ...] [force]          about 10 s a pair; no Blender: the bytes of the source stay as they are, so nothing can shift

Reads assets/models/VoxelWings/<Id>.glb + .json as the motif_*.py scripts write them and writes boned/<Id>.glb + .json. A pair whose boned files are
newer than its own is left alone (`force`: not). Only skins and bones are added, in the shape Blender's exporter gives them (what Studio's import was
proven with, qa/tmp/bones); check() reads the file back and compares every corner (place, normal, uv, colour) and the pose at rest with the source.

How the feathers are found (nothing is said by hand but which wings are HARD): a piece and its lights are drawn flat; the distance from the wrist (or the
arm) through that flat shape has a peak at every tip, and a peak that stands out is a feather. Where a rim is smooth (a membrane, a paper fan) ribs are
put in between. Then every loose part, and in a fused skin every patch between creases, goes to the feather it carries, lies on or hangs from; what
touches the shoulder, the arm or the wrist stays still; a sheet over several ribs is weighted between the two ribs beside each corner.

Bones: "<Piece>_<feather>_<link>"; feather 0 = the still one at the pivot, the others count from the front edge to the rear. In its own space a bone's Y
runs to the tip, Z stands on the wing's face (up in flight) and X lies in it, so +X lifts the feather on both sides; round Z it spreads and round Y it
turns its front edge up, both with the sign FRONT of its side. A piece and its lights share one skin.

The limits (degrees, for the whole feather: its links share the turn): lift / spread = how far it may stand off the feather before it (the first one: off
the arm) before CUT of the smaller one's skin more than at rest lies in the other; free = how far it may lift from what stands still;
follow = its lift that keeps it as high as the feather before it, where the two lie on each other, per degree of that one's."""
import heapq, json, os, pathlib, struct, sys
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
DIR = ROOT / "assets" / "models" / "VoxelWings"
OUT = DIR / "boned"
IDS = ["FeatherStarter", "PrismFeathers", "ThunderWings", "AeroJets", "LunarShards", "GalaxyWings", "MagmaWings", "SaturnWings", "CyberWings",
       "HorizonWings", "OlympianWings", "AstralWings", "ChronoWings", "CanopyWings", "TideWings", "FirstLightWings"]
HARD = {"AeroJets", "LunarShards", "MagmaWings", "CyberWings", "AstralWings", "ChronoWings"}     # crystal, metal, glass, rock: a piece turns, it never bends
SKIN = {"FeatherStarter", "MagmaWings", "CyberWings", "AstralWings", "CanopyWings", "TideWings"}              # one sheet over ribs (a paper fan, a dragon, glass, a moth, a fin), not feathers
TORSO = np.array([-1.0, 1.0, -1.0])             # glTF -> torso axes (x right, y up, z back)
UP = np.array([0, 0.574, 0.819])                # up in flight, in torso axes (WingMotion's STROKE)
H = 0.07                                        # studs a pixel of the flat shape
STAND = 0.3                                     # how far a tip stands out of the rim, in studs
GAP = 1.9                                       # studs between two ribs in a rim without tips
CUT = 0.025                                     # share of a feather's skin
SHOULDER = np.array([0.36, 0.1, 0.4])           # where a wing begins (torso axes, right side)
FRONT = {"R": 1, "L": -1}                       # a turn by +1 round a bone's Z brings the tip to the front on the right side, to the rear on the left
TYPES = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def read(path):
    """{mesh name: V (torso axes), N, UV, C, F, and J (bone names), W when it is skinned}, {bone name: 4x4 rest place in torso axes}"""
    b = pathlib.Path(path).read_bytes()
    n = struct.unpack_from("<I", b, 12)[0]
    j, data = json.loads(b[20:20 + n]), b[28 + n:]

    def acc(i):
        a = j["accessors"][i]
        w, k = j["bufferViews"][a["bufferView"]], WIDTH[a["type"]]
        return np.frombuffer(data, TYPES[a["componentType"]], a["count"] * k, w.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
    nodes, place = j["nodes"], {}

    def walk(i, M):
        nd = nodes[i]
        x, y, z, w = nd.get("rotation", (0, 0, 0, 1))
        L = np.eye(4)
        L[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                              [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * nd.get("scale", (1, 1, 1))
        L[:3, 3] = nd.get("translation", (0, 0, 0))
        place[i] = M @ L
        for c in nd.get("children", ()):
            walk(c, place[i])
    for r in j["scenes"][0]["nodes"]:
        walk(r, np.eye(4))
    T = np.diag([*TORSO, 1.0])
    out, bones = {}, {}
    for i, nd in enumerate(nodes):
        if "mesh" not in nd:
            continue
        p = j["meshes"][nd["mesh"]]["primitives"][0]
        a = {k: acc(v) for k, v in p["attributes"].items()}
        M = np.eye(4) if "skin" in nd else place[i]
        m = dict(V=(a["POSITION"] @ M[:3, :3].T + M[:3, 3]) * TORSO, N=a["NORMAL"] @ M[:3, :3].T * TORSO, UV=a["TEXCOORD_0"], C=a["COLOR_0"][:, :3].astype(float),
                 F=acc(p["indices"]).reshape(-1, 3).astype(int))
        if "skin" in nd:
            js = j["skins"][nd["skin"]]["joints"]
            for q in js:
                bones[nodes[q]["name"]] = T @ place[q]
            m["J"], m["W"] = np.array([nodes[q]["name"] for q in js])[a["JOINTS_0"]], a["WEIGHTS_0"].astype(float)
        out[nd["name"]] = m
    return out, bones


# ------------------------------------------------------------------------------------------------ shapes
def groups(n, pairs):
    p = list(range(n))

    def root(i):
        while p[i] != i:
            p[i] = p[p[i]]
            i = p[i]
        return i
    for a, b in pairs:
        p[root(a)] = root(b)
    return np.unique([root(i) for i in range(n)], return_inverse=True)[1].ravel()


def smooth(x, a, b):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def nearest(P, X):
    """for points P (n,3) and triangles X (m,3,3): distance to and index of the nearest triangle, and the point on it"""
    a, ab, ac = X[:, 0], X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]
    d00, d01, d11 = (ab * ab).sum(1), (ab * ac).sum(1), (ac * ac).sum(1)
    den = np.maximum(d00 * d11 - d01 * d01, 1e-12)
    ap = P[:, None] - a
    d1, d2 = np.einsum("nmk,mk->nm", ap, ab), np.einsum("nmk,mk->nm", ap, ac)
    v, w = (d11 * d1 - d01 * d2) / den, (d00 * d2 - d01 * d1) / den
    best = np.full(v.shape, 9e9)
    Q = np.zeros((*v.shape, 3))
    on = (v >= 0) & (w >= 0) & (v + w <= 1)
    q = a + v[..., None] * ab + w[..., None] * ac
    best[on], Q[on] = ((q - P[:, None]) ** 2).sum(2)[on], q[on]
    for s, e in ((a, ab), (a, ac), (X[:, 1], ac - ab)):
        t = np.clip(np.einsum("nmk,mk->nm", P[:, None] - s, e) / np.maximum((e * e).sum(1), 1e-12), 0, 1)
        q = s + t[..., None] * e
        d = ((q - P[:, None]) ** 2).sum(2)
        less = d < best
        best[less], Q[less] = d[less], q[less]
    k, r = best.argmin(1), np.arange(len(P))
    return np.sqrt(best[r, k]), k, Q[r, k]


def inside(P, X):
    """which points P the skin X (triangles) goes round (their solid angles seen from the point make a whole turn)"""
    out = np.zeros(len(P), bool)
    k = np.flatnonzero(np.all((P > X.min((0, 1))) & (P < X.max((0, 1))), axis=1)) if len(X) else []
    for c in np.array_split(k, len(k) // 64 + 1):
        a, b, e = (X[None, :, i] - P[c][:, None] for i in range(3))
        la, lb, le = (np.linalg.norm(v, axis=2) for v in (a, b, e))
        out[c] = np.arctan2((a * np.cross(b, e)).sum(2), la * lb * le + (a * b).sum(2) * le + (b * e).sum(2) * la + (e * a).sum(2) * lb).sum(1) > np.pi
    return out


def crossed(A, B):
    """studs of the skins A and B (triangles) that lie inside the other one"""
    mix = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4]]) / np.array([[3], [6], [6], [6]])
    return sum(float(np.linalg.norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), axis=1) / 8 @ inside(np.einsum("qi,nij->nqj", mix, X).reshape(-1, 3), Y).reshape(-1, 4).sum(1))
               for X, Y in ((A, B), (B, A)) if len(X) and len(Y))


class Flat:
    """a piece and its lights in their own plane: faces, loose parts, creases, the distance field and its peaks"""
    def __init__(self, meshes, names):
        b, V, F, own = 0, [], [], []
        for n in names:
            V.append(meshes[n]["V"])
            F.append(meshes[n]["F"] + b)
            own += [n] * len(meshes[n]["V"])
            b += len(meshes[n]["V"])
        self.V, self.F, self.own = np.concatenate(V), np.concatenate(F), np.array(own)
        self.mesh = np.unique(self.own, return_inverse=True)[1].ravel()
        key = np.c_[np.round(self.V, 3), self.mesh]
        self.weld = np.unique(key, axis=0, return_inverse=True)[1].ravel()
        self.nw = self.weld.max() + 1
        self.W = np.zeros((self.nw, 3))
        self.W[self.weld] = self.V
        self.T = self.weld[self.F]
        X = self.X = self.V[self.F]
        n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])
        self.A = np.linalg.norm(n, axis=1) / 2
        self.N = n / np.maximum(2 * self.A, 1e-12)[:, None]
        self.c = X.mean(1)
        # the plane: what it stands on is the thinnest way through the piece
        self.m = m = (self.c * self.A[:, None]).sum(0) / self.A.sum()
        z = np.linalg.eigh(np.einsum("i,ij,ik", self.A, self.c - m, self.c - m))[1][:, 0]
        self.z = z = z * np.sign(z @ UP)
        x = np.cross([0, 1, 0], z)
        self.x = x = x / np.linalg.norm(x)
        self.y = np.cross(z, x)
        self.Q = self.flat(self.W)
        self.qc = self.flat(self.c)
        self.edges()
        self.part = groups(len(self.T), [(a, b) for a, b, _ in self.adj])

    def flat(self, P):
        P = np.asarray(P) - self.m
        return np.stack([P @ self.x, P @ self.y], -1)

    def edges(self):
        """neighbouring faces and how sharp a crease (degrees, hollow ones only) lies between them"""
        E = {}
        for i, t in enumerate(self.T.tolist()):
            for p, q in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                if p != q:
                    E.setdefault((min(p, q), max(p, q)), []).append(i)
        self.adj = []
        for fs in E.values():
            for b in fs[1:]:
                a = fs[0]
                na, nb = self.N[a], self.N[b]
                hollow = (self.c[b] - self.c[a]) @ (na - nb) > 0 and min(self.A[a], self.A[b]) > 1e-6
                self.adj.append((a, b, np.degrees(np.arctan2(np.linalg.norm(np.cross(na, nb)), na @ nb)) if hollow else 0.0))

    def raster(self):
        self.lo = self.Q.min(0) - 2 * H
        M = np.zeros(tuple(((self.Q.max(0) - self.lo) / H).astype(int) + 3), bool)
        for t in self.T:
            p = (self.Q[t] - self.lo) / H
            a = np.linspace(0, 1, int(np.ceil(1.5 * max(np.linalg.norm(p - np.roll(p, 1, 0), axis=1).max(), 1))) + 1)
            u, v = (g[np.add.outer(a, a) <= 1.0001] for g in np.meshgrid(a, a))
            q = (p[0] + np.outer(u, p[1] - p[0]) + np.outer(v, p[2] - p[0])).astype(int)
            M[q[:, 0], q[:, 1]] = True
        self.M, self.px = M, np.argwhere(M)
        self.pq = self.lo + (self.px + 0.5) * H

    def pixel(self, q):
        return tuple(np.clip(((np.asarray(q) - self.lo) / H).astype(int), 0, np.array(self.M.shape) - 1))

    def field(self, src):
        """studs from the pixels src through the shape; what does not hang together with them begins at the gap's width. loose: those islands"""
        M, D = self.M, np.full(self.M.shape, np.inf)
        self.isle = np.zeros(M.shape, int)
        heap = [(0.0, i, j) for i, j in src]
        for _, i, j in heap:
            D[i, j] = 0
        steps, n = [(a, b, H * np.hypot(a, b)) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b], 0
        while True:
            heapq.heapify(heap)
            while heap:
                d, i, j = heapq.heappop(heap)
                if d > D[i, j]:
                    continue
                self.isle[i, j] = n
                for a, b, w in steps:
                    p, q = i + a, j + b
                    if 0 <= p < M.shape[0] and 0 <= q < M.shape[1] and M[p, q] and d + w < D[p, q] - 1e-9:
                        D[p, q] = d + w
                        heapq.heappush(heap, (d + w, p, q))
            left, have = np.argwhere(M & ~np.isfinite(D)), np.argwhere(np.isfinite(D))
            if not len(left):
                break
            e = np.array([((have - q) ** 2).sum(1).min() for q in left])
            k, n = e.argmin(), n + 1
            i, j = left[k]
            D[i, j] = D[tuple(have[((have - left[k]) ** 2).sum(1).argmin()])] + H * e[k] ** 0.5
            heap = [(D[i, j], i, j)]
        self.D = D

    def peaks(self):
        """[(how far it stands out, pixel, the distance where it leaves its neighbour)], the highest first"""
        D, P = self.D, self.px[np.argsort(-self.D[self.px[:, 0], self.px[:, 1]], kind="stable")]
        num, up, top, out = -np.ones(D.shape, int), [], {}, []

        def root(k):
            while up[k] != k:
                up[k] = up[up[k]]
                k = up[k]
            return k
        for n, (i, j) in enumerate(P):
            near = {root(k) for k in num[max(i - 1, 0):i + 2, max(j - 1, 0):j + 2].ravel() if k >= 0}
            num[i, j] = n
            up.append(n)
            if not near:
                top[n] = (i, j)
                continue
            near = sorted(near, key=lambda k: -D[top[k]])
            up[n] = near[0]
            for k in near[1:]:
                out.append((D[top[k]] - D[i, j], top[k], D[i, j]))
                up[k] = near[0]
        out += [(D[top[k]], top[k], 0.0) for k in {root(k) for k in top}]
        return sorted(out, reverse=True)

    def way(self, px):
        """the shortest way from a pixel back to where the field begins, tip first (flat points)"""
        D, p, out = self.D, tuple(px), []
        while True:
            out.append(self.lo + (np.array(p) + 0.5) * H)
            lo = np.maximum(np.array(p) - 1, 0)
            box = D[lo[0]:p[0] + 2, lo[1]:p[1] + 2]
            k = np.unravel_index(np.argmin(box), box.shape)
            q = (lo[0] + k[0], lo[1] + k[1])
            if D[q] >= D[p]:
                break
            p = q
        k, line = 0, [out[0]]                                                    # pulled tight: from point to farthest point in sight
        while k < len(out) - 1:
            n = next((n for n in range(len(out) - 1, k + 1, -1) if self.sight(out[k], out[n])), k + 1)
            line.append(out[n])
            k = n
        return np.array(line)

    def sight(self, a, b):
        q = ((a + np.linspace(0, 1, int(np.linalg.norm(b - a) / H) + 2)[:, None] * (b - a) - self.lo) / H).astype(int)
        return self.M[q[:, 0], q[:, 1]].mean() > 0.97


class Line:
    """an axis: points from the root to the tip, flat"""
    pull = 1                                                                     # under 1: a tail, whose ribbon is its own although ribs pass near it
    def __init__(self, pts):
        self.p = np.asarray(pts, float)
        self.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.p, axis=0), axis=1))]
        self.len = max(self.s[-1], 1e-6)

    def at(self, t):
        return np.stack([np.interp(np.asarray(t) * self.len, self.s, self.p[:, k]) for k in range(self.p.shape[1])], -1)

    def near(self, P):
        """distance, share of the length (under 0 / over 1 past the ends), + = to the front (left of the way out on the right wing)"""
        a, e = self.p[:-1], np.diff(self.p, axis=0)
        L2 = np.maximum((e * e).sum(1), 1e-12)
        t = np.einsum("nmk,mk->nm", P[:, None] - a, e) / L2
        lo, hi = np.zeros(len(e)), np.ones(len(e))
        lo[0], hi[-1] = -np.inf, np.inf
        t = np.clip(t, lo, hi)
        v = P[:, None] - (a + t[..., None] * e)
        d = np.linalg.norm(v, axis=2)
        # past an end the line goes on, but going on is not being near: half of the way counts
        d = d + 0.5 * np.sqrt(L2) * (np.maximum(-t, 0) + np.maximum(t - 1, 0))
        k = d.argmin(1)
        r = np.arange(len(P))
        side = np.sign(e[k, 0] * v[r, k, 1] - e[k, 1] * v[r, k, 0])
        return d[r, k], (self.s[k] + t[r, k] * np.sqrt(L2[k])) / self.len, side


def between(lines, P):
    """for flat points: the nearest rib i, the one on the other side j (or i), j's share 0..0.5"""
    d = np.stack([ln.near(P)[0] * ln.pull for ln in lines])
    s = np.stack([ln.near(P)[2] for ln in lines])
    i, r = d.argmin(0), np.arange(len(P))
    j = np.clip(i + np.where(s[i, r] > 0, -1, 1), 0, len(lines) - 1)
    a, b = d[i, r], d[j, r]
    return i, j, np.where(i == j, 0, a / np.maximum(a + b, 1e-9))


# ------------------------------------------------------------------------------------------------ the feathers of one piece
class Piece:
    """names: the segment first, then its lights. All in the frame of the right wing: a left one is turned over by its caller"""
    def __init__(self, meshes, names, pivot, wrist, hard, skin):
        self.hard, self.skin = hard, skin
        self.f = f = Flat(meshes, names)
        f.raster()
        self.piv = f.flat(pivot)
        self.source(None if wrist is None else f.flat(wrist))
        f.field([tuple(p) for p in self.src])
        self.far = far = f.D[f.isle == 0][np.isfinite(f.D[f.isle == 0])].max()
        self.tips, seen = [], set()
        for out, p, _ in f.peaks():
            isle, D = int(f.isle[p]), f.D[p]
            if isle in seen and out < 1 or isle and not hard or D < 0.28 * far or D < 0.9:
                continue                                                         # (a loose splinter on a soft wing goes with the feather it stands before)
            if isle or out > (0.9 if skin else 0.15 if hard and (self.inner or D > 0.5 * far) else STAND if D > 0.5 * far else 1.5 * STAND):
                self.tips.append(dict(px=p, isle=isle, D=D, line=Line(self.even(f.way(p)[::-1]))))
                seen |= {isle} - {0}
        if self.inner and not skin and not hard:                                 # feathers side by side on the arm hide each other's tips: a long loose part has one
            for p in range(f.part.max() + 1):
                fs = np.flatnonzero(f.part == p)
                cs = np.unique(f.T[fs])
                at = [self.nearest_px(q) for q in f.Q[cs]]
                D = np.array([f.D[q] for q in at])
                k = int(D.argmax())
                if f.A[fs].sum() > 0.05 * f.A.sum() and D[k] > 0.55 * far and not f.isle[at[k]] and all(np.linalg.norm(t["line"].p[-1] - f.Q[cs[k]]) > 0.8 for t in self.tips):
                    self.tips.append(dict(px=at[k], isle=0, D=D[k], line=Line(self.even(f.way(at[k])[::-1]))))
        self.order()
        while not skin and len(self.tips) > 1 and self.tips[0]["D"] < max(0.68 * self.tips[1]["D"], 0.5 * far):
            self.tips.pop(0)                                                     # a horn or a thumb on the front edge
        if skin:
            self.ribs()
        while True:
            self.assign()
            area = np.array([f.A[self.lab == k].sum() for k in range(len(self.tips))]) / f.A.sum()
            weak = [] if skin else [k for k, t in enumerate(self.tips) if area[k] < (0.004 if t["isle"] else 0.02)]
            if not weak:
                break
            self.tips = [t for k, t in enumerate(self.tips) if k not in weak]
        self.refine()
        if self.tips and not skin:                                               # once more, now that it is known how each one lies
            for t, ln in zip(self.tips, self.lines):
                t["line"] = ln
            self.assign()
            self.refine()

    @staticmethod
    def even(p, n=9):
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        return np.stack([np.interp(np.linspace(0, max(s[-1], 1e-6), n), s, p[:, k]) for k in range(2)], -1) if len(p) > 1 else np.repeat(p, 2, 0) + [[0, 0], [1e-3, 0]]

    def source(self, wrist):
        """the pixels the feathers grow from: round the wrist, or the front edge from the shoulder to the wrist"""
        f, c = self.f, self.f.pq
        r = np.linalg.norm(c - self.piv, axis=1)
        on, self.inner = r < 0.5, wrist is not None and np.linalg.norm(wrist - self.piv) > 0.3
        if self.inner:
            d = wrist - self.piv
            L = np.linalg.norm(d)
            d /= L
            s, h = (c - self.piv) @ d, (c - self.piv) @ np.array([-d[1], d[0]])
            h = h if h.mean() < 0 else -h
            for k in np.arange(-0.3, L + 0.3, H):
                row = (s >= k) & (s < k + H)
                if row.any() and h[row].max() > -1:                               # (past the wrist only a feather's end may be left of the row)
                    on |= row & (h > h[row].max() - 0.45)
            on |= np.linalg.norm(c - wrist, axis=1) < 0.5
            self.s, self.h = s, h
        self.src = f.px[on if on.any() else r == r.min()]
        self.wrist = wrist

    def outline(self, tails):
        """the way round the outside from the front to the rear: x, y, reach; without the tails"""
        c, rim = self.f.pq, []
        use = np.ones(len(c), bool)
        for t in tails:
            d, u, _ = t["line"].near(c)
            use &= (d > 1.2) | (u < 0.12)
        if self.inner:
            s, h = self.s, self.h
            rows = [(use & (s > k - H) & (s <= k), -h) for k in np.arange(s.max(), s.min(), -H)]
        else:
            turn, r = self.turn(c), np.linalg.norm(c - self.piv, axis=1)
            rows = [(use & (turn >= k) & (turn < k + np.radians(2)) & (r > 0.6), r) for k in np.arange(turn.min(), turn.max(), np.radians(2))]
        for row, reach in rows:
            if row.any():
                n = np.flatnonzero(row)[reach[row].argmax()]
                rim.append((*c[n], reach[n]))
        return np.array(rim) if rim else np.zeros((0, 3))

    def turn(self, q):
        """round the pivot from the front to the rear: clockwise from half past nine (nothing grows there)"""
        v = np.asarray(q) - self.piv
        return (np.arctan2(v[..., 0], v[..., 1]) + np.radians(75)) % (2 * np.pi)

    def order(self):
        self.tips.sort(key=lambda t: self.turn(t["line"].at(0.6)))

    def ribs(self):
        """a rim without tips gets ribs of its own: one at each end of it, and more where two are far apart"""
        f, add = self.f, []
        tails = [t for t in self.tips if t["line"].len > 1.15 * np.linalg.norm(t["line"].p[-1] - t["line"].p[0]) and not self.inner]
        for t in tails:
            t["line"] = Line(self.even(f.way(t["px"])[::-1], 25))
            t["line"].pull = 0.4
        rim = self.outline(tails)
        if not len(rim):
            return
        far = rim[:, 2].max()
        self.tips = [t for t in self.tips if any(t is q for q in tails) or t["D"] > 0.5 * far]
        at_ = sorted({int(np.linalg.norm(rim[:, :2] - t["line"].p[-1], axis=1).argmin()) for t in self.tips if not any(t is q for q in tails)} or {int(rim[:, 2].argmax())})
        ends = []
        for i, step, least in ((at_[0], -1, 0.85), (at_[-1], 1, 0.5)):           # as far as the shape goes on beside the first and the last tip
            k = i
            while 0 <= k + step < len(rim) and rim[k + step, 2] > least * rim[i, 2] and np.linalg.norm(rim[k + step, :2] - rim[k, :2]) < 1.6:
                k += step
            ends.append(k)
        marks = [(ends[0], False)] + [(i, True) for i in at_ if len(self.tips) > len(tails)] + [(ends[1], False)]
        for (i, ti), (j, tj) in zip(marks, marks[1:]):
            n = int(np.linalg.norm(np.diff(rim[np.r_[np.arange(i, j, 8), j], :2], axis=0), axis=1).sum() / min(GAP, 0.4 * far) + (0.5 if ti and tj else 0.25 if ti or tj else 1))
            for k in range(1 if ti else 0, n + (0 if tj else 1) if n else 0):
                q = rim[int(round(i + (j - i) * k / n)), :2]
                ln = f.way(self.nearest_px(q))[::-1] if self.inner else np.array([self.piv + (q - self.piv) * min(0.4 / np.linalg.norm(q - self.piv), 0.5), q])
                if len(ln) > 1 and np.linalg.norm(ln[-1] - ln[0]) > 1:
                    add.append(dict(px=self.nearest_px(q), isle=0, line=Line(self.even(ln))))
        self.tips += add
        self.order()

    def nearest_px(self, q):
        return tuple(self.f.px[np.linalg.norm(self.f.pq - q, axis=1).argmin()])

    # ------------------------------------------------ which face goes with which feather: lab >= 0, -1 still, -2 a sheet
    def assign(self):
        f, n = self.f, len(self.tips)
        nf = len(f.T)
        self.lab = lab = np.full(nf, -1)
        self.ride, self.rider = np.full(nf, -1), {}
        if not n:
            return
        self.ln = lines = [t["line"] for t in self.tips]
        band = np.zeros(f.M.shape, bool)
        band[tuple(self.src.T)] = True
        pix = np.clip(((f.qc - f.lo) / H).astype(int), 0, np.array(f.M.shape) - 1).T
        self.band, self.D = band[tuple(pix)], f.D[tuple(pix)]
        self.isle = isle = f.isle[tuple(pix)]
        self.rp = rp = np.linalg.norm(f.Q - self.piv, axis=1)
        q = [t["line"].p[-1] for t in self.tips]
        seeds = [(np.linalg.norm(f.Q - p, axis=1) < 0.22)[f.T].any(1) & (isle == t["isle"]) for t, p in zip(self.tips, q)]
        i, j, u = between(lines, f.Q)
        self.pos = i + (j - i) * u                                               # a corner's place among the ribs, 0 .. n - 1
        self.near = i, j, u = between(lines, f.qc)
        self.posc = i + (j - i) * u
        self.tc = np.stack([ln.near(f.qc)[1] for ln in lines])
        if self.skin:
            return self.sheet()
        nb = [[] for _ in range(nf)]
        for a, b, h in f.adj:
            w = np.linalg.norm(f.c[a] - f.c[b]) + min(0.15 * h, 4)
            nb[a].append((b, w))
            nb[b].append((a, w))
        crease = groups(nf, [(a, b) for a, b, h in f.adj if h < 5 or min(f.A[a], f.A[b]) < 1e-5])
        still = (rp[f.T].max(1) < 0.6) | (self.band if self.inner else False)
        rest = []
        for p in range(f.part.max() + 1):
            fs = np.flatnonzero(f.part == p)
            hit = [k for k in range(n) if seeds[k][fs].any()]
            if not hit:
                d = [np.linalg.norm(f.Q[f.T[fs]] - p, axis=2).min(1) for p in q]
                hit = [k for k in range(n) if d[k].min() < 0.9 and isle[fs[d[k].argmin()]] == self.tips[k]["isle"]]
                if not hit or f.A[fs].sum() < 0.03 * f.A.sum():
                    rest.append(fs)
                    continue
                for k in hit:
                    seeds[k][fs[d[k] < d[k].min() + 0.05]] = True
            if len(hit) == 1 and (self.hard or self.rp[f.T[fs]].min() > 0.3 or not (still[fs].any() and f.A[fs].sum() > 0.2 * f.A.sum())):
                lab[fs] = hit[0]
                continue
            # one skin over several feathers: from every tip and from the arm inward, creases are walls
            heap, own = [], {}
            for i in fs[still[fs]]:
                heap.append((0.0, int(i), -1))
            for i in fs:
                c = [k for k in hit if seeds[k][i]]
                if c:
                    heap.append((0.0, int(i), min(c, key=lambda k: np.linalg.norm(f.qc[i] - q[k]))))
            heapq.heapify(heap)
            while heap:
                d, i, k = heapq.heappop(heap)
                if i not in own:
                    own[i] = k
                    for b, w in nb[i]:
                        if b not in own:
                            heapq.heappush(heap, (d + w, b, k))
            lab[fs] = [own[int(i)] for i in fs]
            for c in np.unique(crease[fs]):                                      # a patch without a tip of its own goes whole
                g = fs[crease[fs] == c]
                if not any(seeds[k][g].any() for k in hit):
                    lab[g] = np.bincount(lab[g] + 1, f.A[g], n + 1).argmax() - 1
                    if lab[g[0]] == -1 or self.inner and f.A[g[self.band[g]]].sum() > 0.4 * f.A[g].sum():
                        self.settle(g)
        rest.sort(key=lambda fs: -f.A[fs].sum())
        done = np.zeros(nf, bool)
        done[np.concatenate([np.flatnonzero(np.isin(f.part, f.part[lab != -1]))]) if (lab != -1).any() else []] = True
        for fs in rest:
            if not self.sits(fs, np.flatnonzero(done)):
                self.settle(fs)
            done[fs] = True

    def wide(self, fs):
        P = self.f.Q[np.unique(self.f.T[fs])]
        return self.f.A[fs].sum() / 2 / max(np.linalg.norm(P.max(0) - P.min(0)), 1e-6)

    def sits(self, fs, host):
        """a part that lies on or in another one goes with it"""
        f = self.f
        if not len(host):
            return False
        cs = np.unique(f.T[fs])
        P = np.vstack([f.W[cs[::max(len(cs) // 40, 1)]], f.c[fs[::max(len(fs) // 30, 1)]]])
        d, k, _ = nearest(P, f.X[host])
        size = np.linalg.norm(np.ptp(f.Q[cs], axis=0))
        on = d < (0.13 if size > 0.9 else 0.3)
        if on.mean() < 0.6:
            return False
        v, w = np.unique(self.lab[host[k[on]]], return_counts=True)
        if w.max() < 0.6 * w.sum() and size > 0.9:
            return False
        self.lab[fs] = v[w.argmax()]
        return True

    def sheet(self):
        """a membrane: every corner by its place between two ribs, so what lies on it moves with it; a small or hard part as a whole"""
        f = self.f
        for p in range(f.part.max() + 1):
            fs = np.flatnonzero(f.part == p)
            cs = np.unique(f.T[fs])
            size = np.linalg.norm(np.ptp(f.Q[cs], axis=0))
            arm = self.inner and (self.band[fs] * f.A[fs]).sum() > 0.6 * f.A[fs].sum() and (self.wide(fs) < 0.5 or size < 1.6)
            if self.rp[cs].max() < 1.0 or arm:
                continue
            self.lab[fs] = -2
            if size < (1.5 if self.hard else 0.5):
                self.ride[fs], self.rider[int(fs[0])] = fs[0], (f.c[fs] * f.A[fs, None]).sum(0) / f.A[fs].sum()

    def settle(self, fs):
        """a part or patch without a tip: still, or whole with a feather"""
        f, lab, cs = self.f, self.lab, np.unique(self.f.T[fs])
        A, P = f.A[fs] + 1e-12, f.Q[cs]
        lab[fs] = -1
        rp = self.rp[cs]
        if rp.max() < 1.0 or (self.band[fs] * A).sum() > 0.5 * A.sum() or self.wrist is not None and np.linalg.norm(P - self.wrist, axis=1).max() < 0.8:
            return
        thin = (A * abs(f.N[fs] @ f.z)).sum() / 2 / np.linalg.norm(np.ptp(P, axis=0)) < 0.7
        front = self.ln[0].near(P)
        if rp.min() < 0.3 and (self.inner or self.hard or thin and front[2].mean() > 0.5) or self.hard and rp.min() < 0.8 and front[2].mean() > 0:       # an arm
            return
        k = int(round(float(np.average(self.pos[cs], weights=np.where(rp > np.quantile(rp, 0.7), 1, 1e-6)))))      # by its outer end
        if k == 0 and thin:                                                      # a horn or a thumb on the front edge
            m = P.mean(0)
            d, _, side = front
            U = np.linalg.eigh(np.cov((P - m).T) + 1e-9 * np.eye(2))[1][:, 1]
            way = self.ln[0].p[-1] - self.ln[0].p[0]
            if d.mean() > 0.35 and side.mean() > 0.7 and (abs(U @ way) < 0.93 * np.linalg.norm(way) or d.mean() > 1):
                return
        lab[fs] = k

    # ------------------------------------------------ the axes as the feathers really lie, and in space
    def refine(self):
        f = self.f
        self.axes = []
        for k, t in enumerate(self.tips):
            if self.skin:                                                        # a rib: its flat line, laid into the sheet
                P = t["line"].p
                w = np.exp(-((P[:, None] - f.qc) ** 2).sum(2) / 0.1) * f.A + 1e-30
                deep = np.polyval(np.polyfit(t["line"].s, (w @ ((f.c - f.m) @ f.z)) / w.sum(1), 3), t["line"].s)
                self.axes.append(Line(f.m + P[:, :1] * f.x + P[:, 1:] * f.y + deep[:, None] * f.z))
                continue
            own = np.flatnonzero((self.lab == k) & (self.isle == t["isle"]))
            cs = np.unique(f.T[own])
            A, c = f.A[own], f.c[own]
            tv = t["line"].near(f.Q[cs])[1]
            tip = f.W[cs[tv.argmax()]]
            if t["isle"] and self.hard:                                          # it floats: it turns round its own middle
                mid = (c * A[:, None]).sum(0) / A.sum()
                t["float"] = True
                self.axes.append(Line(np.array([mid, mid * 0.5 + tip * 0.5, tip])))
                continue
            X = np.concatenate([np.einsum("nij,i->nj", f.X[own], np.array(w)) for w in ((0.6, 0.2, 0.2), (0.2, 0.6, 0.2), (0.2, 0.2, 0.6))])
            tx, a, b = t["line"].near(f.flat(X))[1], np.quantile(tv, 0.02), tv.max()
            a = max(a, 0.05)
            fit = [np.polyfit(tx, X[:, i], 2, w=np.sqrt(np.tile(A, 3)) + 1e-9) for i in range(3)]
            ts = np.linspace(a, b, 7)
            pts = np.stack([np.polyval(p, ts) for p in fit], -1)
            pts += (tip - pts[-1]) * (np.linspace(0, 1, 7)[:, None] ** 2)
            if Line(pts).len > 1.15 * np.linalg.norm(pts[-1] - pts[0]) * t["line"].len / np.linalg.norm(t["line"].p[-1] - t["line"].p[0]):
                pts = pts[:1] + (pts[-1] - pts[0]) * np.linspace(0, 1, 7)[:, None]          # two feathers in one: straight through both
            self.axes.append(Line(pts))
        self.lines = [Line(f.flat(a.p)) for a in self.axes]
        for t, ln in zip(self.tips, self.lines):
            ln.pull = t["line"].pull

    # ------------------------------------------------ bones and weights
    def weigh(self, links):
        """links a feather -> per corner (4 bones, 4 weights); bones are (feather + 1, link), (0, 0) the still one"""
        f, n = self.f, len(self.tips)
        first = np.r_[1, 1 + np.cumsum(links)].astype(int)
        nb = first[-1]
        want = np.zeros((f.nw, nb))
        count = np.zeros(f.nw)
        t = np.stack([ln.near(f.Q)[1] for ln in self.lines]) if n else None

        def chain(k, tv, rigid=None):
            """weights of one feather's bones at the shares tv; rigid: a hard part all goes with the bone at its middle"""
            K, w = links[k], np.zeros((len(tv), nb))
            if rigid is not None:
                w[:, first[k] + min(int(np.clip(rigid, 0, 0.999) * K), K - 1)] = 1
                return w
            soft = 0.0 if self.tips[k].get("float") else 1.0
            root = np.maximum(smooth(tv, -0.02, 0.1), 1 - soft)
            left = root
            for c in range(K):
                on = smooth(tv, (c + 1) / K - 0.2, (c + 1) / K + 0.2) if c + 1 < K else np.zeros(len(tv))
                w[:, first[k] + c] = left * (1 - on)
                left = left * on
            w[:, 0] += 1 - root
            return w
        parts = f.part
        for lb in np.unique(self.lab):
            fs = np.flatnonzero(self.lab == lb)
            if lb == -2:
                cs = np.unique(f.T[fs])
                P = f.Q[cs].copy()
                T2 = {}
                for g in np.unique(self.ride[fs]):
                    if g >= 0:
                        T2.update({int(v): f.flat(self.rider[g]) for v in np.unique(f.T[fs[self.ride[fs] == g]])})
                for r, v in enumerate(cs):
                    if int(v) in T2:
                        P[r] = T2[int(v)]
                i, j, u = between(self.lines, P)
                w = np.zeros((len(cs), nb))
                for k in range(n):
                    tv = self.lines[k].near(P)[1]
                    c = chain(k, tv)
                    w += c * np.where(i == k, 1 - u, 0)[:, None] + c * np.where((j == k) & (i != k), u, 0)[:, None]
                if self.inner:                                                   # the skin hangs on the whole arm, not only where the ribs begin
                    pix = np.clip(((P - f.lo) / H).astype(int), 0, np.array(f.M.shape) - 1).T
                    w *= smooth(f.D[tuple(pix)], 0, 0.6)[:, None]
                    w[:, 0] += 1 - w.sum(1)
                want[cs] += w
                count[cs] += 1
                continue
            if lb == -1:
                cs = np.unique(f.T[fs])
                want[cs, 0] += 1
                count[cs] += 1
                continue
            for p in np.unique(parts[fs]):
                g = fs[parts[fs] == p]
                cs = np.unique(f.T[g])
                mid = np.average(self.lines[lb].near(f.qc[g])[1], weights=f.A[g] + 1e-9) if self.hard else None
                want[cs] += chain(lb, t[lb][cs], mid)
                count[cs] += 1
        want[count == 0, 0] = 1
        want /= np.maximum(count, 1)[:, None]
        J = np.argsort(-want, axis=1, kind="stable")[:, :4] if nb >= 4 else np.tile(np.arange(nb), (f.nw, 1))
        W = np.take_along_axis(want, J, 1)
        W[W < 0.004] = 0
        W /= W.sum(1)[:, None]
        self.J, self.Wt, self.first, self.links = J, W, first, links
        return J[f.weld], W[f.weld]


def plan(tid, src=DIR):
    """every piece of a pair: its feathers, bones and weights"""
    meshes, _ = read(src / f"{tid}.glb")
    info = json.loads((src / f"{tid}.json").read_text(encoding="utf-8"))
    parts = {p["name"]: p for p in info["parts"]}
    tier, hard, out = IDS.index(tid) + 1, tid in HARD, {}
    for n, p in parts.items():
        if p["kind"] != "segment":
            continue
        names = [n] + [k for k, q in parts.items() if q["kind"] == "glow" and q["parent"] == n]
        turn = np.array([-1.0 if p["side"] == "L" else 1.0, 1, 1])
        ms = {k: dict(V=meshes[k]["V"] * turn, F=meshes[k]["F"][:, ::int(turn[0])]) for k in names}
        child = [q for q in parts.values() if q["kind"] == "segment" and q["parent"] == n]
        pc = Piece(ms, names, p["pivot_torso"] * turn, child[0]["pivot_torso"] * turn if child else None, hard, tid in SKIN)
        pc.names, pc.turn, pc.info, pc.meshes = names, turn, p, meshes
        out[n] = pc
    # two bones a feather, one for what is hard or short; the longest get a third while there is room
    cap, still = 90 if tier > 6 else 60, len(out)
    seg = {(n, k): (pc.axes[k].len, len(np.unique(pc.f.part[pc.lab == k]))) for n, pc in out.items() for k in range(len(pc.tips))}
    links = {q: (2 if tid in SKIN and L > 2.5 else 1) if hard else (2 if L > 1.1 else 1) for q, (L, s) in seg.items()}
    used = still + sum(links.values())
    tails = {q for q in seg if q[0].startswith("Bottom") and seg[q][0] > 6.5}
    for q in sorted(seg, key=lambda q: (q not in tails, -round(seg[q][0], 1), q[0][:-1], q[1], q[0])):
        more = 2 if q in tails else 1
        if not hard and used + more <= cap and seg[q][0] > 3.2 and links[q] == 2:
            links[q], used = 2 + more, used + more
    for q in sorted(seg, key=lambda q: (round(seg[q][0], 1), q[0][:-1], q[1], q[0])):
        if used > cap + 4 and links[q] > 1:
            links[q], used = links[q] - 1, used - 1
    span = max(np.linalg.norm(a.p[-1] - SHOULDER) for pc in out.values() for a in pc.axes)
    for n, pc in out.items():
        pc.span = span
        pc.weigh([links[n, k] for k in range(len(pc.tips))])
    return info, out


# ------------------------------------------------------------------------------------------------ bones in space, their limits
def chain_of(pc):
    """[(feather, link, head, tail, 3x3 axes as columns)] in the frame of the right wing, the still bone (0, 1) first"""
    f = pc.f
    X0 = pc.info["pivot_torso"] * pc.turn
    out = [(0, 1, X0, X0 + 0.4 * f.y, np.stack([f.x, f.y, f.z], 1))]
    for k, (ax, K) in enumerate(zip(pc.axes, pc.links)):
        q = ax.at(np.linspace(0, 1, K + 1))
        for c in range(K):
            y = (q[c + 1] - q[c]) / np.linalg.norm(q[c + 1] - q[c])
            z = f.z - (f.z @ y) * y
            z /= np.linalg.norm(z)
            out.append((k + 1, c + 1, q[c], q[c + 1], np.stack([np.cross(y, z), y, z], 1)))
    return out


def turned(lift, spread, twist=0.0):
    """Rz(spread) Rx(lift) Ry(twist), degrees: what WingMotion gives a bone"""
    (a, b, c), (x, y, z) = np.cos(np.radians([lift, twist, spread])), np.sin(np.radians([lift, twist, spread]))
    return np.array([[c, -z, 0], [z, c, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, a, -x], [0, x, a]]) @ np.array([[b, 0, y], [0, 1, 0], [-y, 0, b]])


def posed(P, J, W, chain, turns):
    """corners P with bones J, weights W; turns: {bone number: 3x3 in its own space}"""
    G, A, t = [], [], []
    for n, (k, c, p, _, R) in enumerate(chain):
        up = 0 if k == 0 or c == 1 else n - 1
        rot, at = G[up] if n else (np.eye(3), np.zeros(3))
        at = at + rot @ p
        rot = rot @ R @ turns.get(n, np.eye(3)) @ R.T
        G.append((rot, at - rot @ p))
        A.append(rot)
        t.append(G[-1][1])
    A, t = np.array(A), np.array(t)
    return np.einsum("nk,nkij,nj->ni", W, A[J], P) + np.einsum("nk,nki->ni", W, t[J])


def limits(pc):
    """per feather: lift and spread (lo, hi) against the feather before it, free (lo, hi) against what stands still, and follow"""
    f, n, first = pc.f, len(pc.tips), pc.first
    chain, steps = chain_of(pc), (3, 6, 9, 12, 16, 20, 25, 30)
    share = np.zeros((f.nw, n + 1))                                              # of the still bone and of every feather
    who = np.r_[0, np.repeat(np.arange(1, n + 1), pc.links)]
    np.add.at(share, (np.arange(f.nw)[:, None], who[pc.J]), pc.Wt)
    face = share[f.T].min(1)
    X, out = f.W[f.T], []

    def reach(k, axis, own, against, most, shut=0.0):
        """shut: a lift must also fit while the feather is folded that far over the one before it"""
        res = []
        most_in = crossed(X[own], X[against]) + CUT * min(f.A[own].sum(), f.A[against].sum())
        for sign in (-1, 1):
            good = 0.0
            for d in steps:
                if d > most:
                    break
                K = pc.links[k]
                turns = [turned(0, sign * d / K)] if axis else [turned(sign * d / K, q / K) for q in ((0, shut) if shut > 1.5 else (0,))]
                Y = [posed(f.W, pc.J, pc.Wt, chain, {int(first[k]) + c: T for c in range(K)})[f.T] for T in turns]
                if any(crossed(y[own], y[against]) > most_in for y in Y):
                    break
                good = d
            res.append(sign * float(good if good or most < 1 else 1.5))
        return res

    def of(k):
        return np.flatnonzero(face[:, k] > (0.5 if pc.skin and k else 0.85))
    still = of(0)
    for k in range(n):
        own = of(k + 1)
        if pc.skin:                                                              # a skin stretches between two ribs: glass and rock little, cloth more
            a, b = (6, 3) if pc.hard else (16, 7)
            row = dict(lift=[-a, a], spread=[-b, b])
        else:
            other = of(k) if k else still
            spread = reach(k, 1, own, other, 20)
            row = dict(lift=reach(k, 0, own, other, 30, spread[1]), spread=spread)
            both = (share[:, k + 1] > 0.1) & (share[:, k] > 0.1) if k else np.zeros(f.nw, bool)
            if both.any():                                                       # grown together: only as far as the seam gives
                cap = np.degrees(0.5 / max(np.linalg.norm(f.W[both] - pc.axes[k].p[0], axis=1).max(), 1))
                row = {q: [max(v[0], -cap), min(v[1], cap)] for q, v in row.items()}
        row["free"] = reach(k, 0, own, still, 30) if len(still) else [-30.0, 30.0]
        out.append({q: [round(float(x), 1) for x in v] for q, v in row.items()} | dict(follow=1.0))
        if k and not pc.skin and len(own) and len(other):
            d = np.linalg.norm(f.c[own][:, None] - f.c[other], axis=2).min(1)
            if d.min() < 0.5:                                                    # their roots stand apart on the arm: the way from each root to where they lie on each other
                at = np.average(f.c[own], axis=0, weights=f.A[own] * (d < 0.5))
                a, b = ((at - x.p[0]) @ (x.p[-1] - x.p[0]) / np.linalg.norm(x.p[-1] - x.p[0]) for x in (pc.axes[k - 1], pc.axes[k]))
                out[-1]["follow"] = round(float(np.clip(a / max(b, 0.1), 0.5, 1.2)), 2)
    return out


# ------------------------------------------------------------------------------------------------ the files
def write(tid, info, pieces, glb):
    """the source's bytes with a skin a piece; returns the json with its bones"""
    b = glb.read_bytes()
    n = struct.unpack_from("<I", b, 12)[0]
    j, data = json.loads(b[20:20 + n]), bytearray(b[28 + n:])
    names = {nd["name"]: nd for nd in j["nodes"]}
    T = np.diag(TORSO)
    j["skins"], bones, top = [], [], []

    def put(arr, kind, comp, target=None, **more):
        while len(data) % 4:
            data.append(0)
        view = dict(buffer=0, byteLength=arr.nbytes, byteOffset=len(data))
        if target:
            view["target"] = target
        data.extend(arr.tobytes())
        j["bufferViews"].append(view)
        j["accessors"].append(dict(bufferView=len(j["bufferViews"]) - 1, componentType=comp, count=len(arr), type=kind, **more))
        return len(j["accessors"]) - 1

    def quat(R):
        w = np.array([1 + R[0, 0] + R[1, 1] + R[2, 2], 1 + R[0, 0] - R[1, 1] - R[2, 2], 1 - R[0, 0] + R[1, 1] - R[2, 2], 1 - R[0, 0] - R[1, 1] + R[2, 2]])
        i = int(w.argmax())
        s = 2 * np.sqrt(w[i])
        a, b_, c = R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]
        d, e, g = R[0, 1] + R[1, 0], R[0, 2] + R[2, 0], R[1, 2] + R[2, 1]
        q = [(a / s, b_ / s, c / s, s / 4), (s / 4, d / s, e / s, a / s), (d / s, s / 4, g / s, b_ / s), (e / s, g / s, s / 4, c / s)][i]
        return [float(x) for x in np.array(q) / np.linalg.norm(q)]

    done = {}
    for name, pc in pieces.items():
        chain, M = chain_of(pc), np.diag(pc.turn)
        twin = pieces.get(name[:-1] + "R")                                       # the left one is the right one's mirror image
        one = twin if twin and twin.links == pc.links else pc
        if id(one) not in done:
            done[id(one)] = limits(one)
        pc.limits = done[id(one)]
        base, joints, W4 = len(j["nodes"]), [], []
        reach = np.linalg.norm(pc.info["bbox_size_torso"])
        for i, (k, c, p, q, R) in enumerate(chain):
            Rt = M @ R @ np.diag([-1.0 if pc.turn[0] < 0 else 1.0, 1, 1])        # turned over, X = Y x Z holds again
            G = np.eye(4)
            G[:3, :3], G[:3, 3] = T @ Rt, T @ M @ p
            W4.append(G)
            up = None if i == 0 else 0 if c == 1 else i - 1
            L = G if up is None else np.linalg.inv(W4[up]) @ G
            bone = f"{name}_{k}_{c}"
            j["nodes"].append(dict(name=bone, rotation=quat(L[:3, :3]), translation=[float(x) for x in L[:3, 3]]))
            if up is not None:
                j["nodes"][base + up].setdefault("children", []).append(base + i)
            joints.append(base + i)
            row = dict(name=bone, piece=name, parent=None if up is None else f"{name}_{chain[up][0]}_{chain[up][1]}", feather=k, link=c, links=1 if k == 0 else pc.links[k - 1])
            row.update(head=(M @ p).round(4).tolist(), tail=(M @ q).round(4).tolist(), lift_axis=Rt[:, 0].round(5).tolist(), spread_axis=(Rt[:, 2] * FRONT[pc.info["side"]]).round(5).tolist())
            if k:
                ax = pc.axes[k - 1]
                row.update(along=round(float(min(np.linalg.norm(ax.p[-1] - SHOULDER) / pc.span, 1)), 3), length=round(float(ax.len), 2), hard=pc.hard,
                           float=bool(pc.tips[k - 1].get("float")), **pc.limits[k - 1])
            bones.append(row)
        ibm = np.array([np.linalg.inv(G).T for G in W4], np.float32).reshape(-1, 16)
        j["skins"].append(dict(inverseBindMatrices=put(ibm, "MAT4", 5126), joints=joints, name="A_" + name))
        J, W = pc.J[pc.f.weld], pc.Wt[pc.f.weld].astype(np.float32)
        J, W = np.pad(J, ((0, 0), (0, 4 - J.shape[1]))), np.pad(W, ((0, 0), (0, 4 - W.shape[1])))
        J[W == 0] = 0
        for m in pc.names:
            nd, on = names[m], pc.f.own == m
            assert not nd.get("rotation") and not nd.get("scale"), f"{m}: a turned node"
            at = j["meshes"][nd["mesh"]]["primitives"][0]["attributes"]
            a = j["accessors"][at["POSITION"]]
            v = j["bufferViews"][a["bufferView"]]
            o = v.get("byteOffset", 0) + a.get("byteOffset", 0)
            V = np.frombuffer(data, np.float32, a["count"] * 3, o).reshape(-1, 3) + np.float32(nd.pop("translation", (0, 0, 0)))
            data[o:o + V.nbytes] = V.astype(np.float32).tobytes()
            a["min"], a["max"] = V.min(0).tolist(), V.max(0).tolist()
            at["JOINTS_0"] = put(J[on].astype(np.uint8), "VEC4", 5121, 34962)
            at["WEIGHTS_0"] = put(W[on] / W[on].sum(1)[:, None], "VEC4", 5126, 34962)
            nd["skin"] = len(j["skins"]) - 1
        kids = [k for k, nd in enumerate(j["nodes"]) if nd["name"] in pc.names]
        j["nodes"].append(dict(name="A_" + name, children=kids + [base]))
        top.append((len(j["nodes"]) - 1, kids))
    used = {k for _, kids in top for k in kids}
    j["scenes"][0]["nodes"] = [k for k in j["scenes"][0]["nodes"] if k not in used] + [k for k, _ in top]
    while len(data) % 4:
        data.append(0)
    j["buffers"][0]["byteLength"] = len(data)
    text = json.dumps(j, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    OUT.mkdir(exist_ok=True)
    (OUT / f"{tid}.glb").write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(text) + len(data)) + struct.pack("<I4s", len(text), b"JSON") + text
                                     + struct.pack("<I4s", len(data), b"BIN\0") + data)
    info = dict(info, bones=bones)
    (OUT / f"{tid}.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    return info


def rows(info, piece):
    """a piece's feathers as the attribute "Feathers" WingMotion reads: links,along,floats,lift lo,hi,spread lo,hi,free lo,hi,follow; one after the other by ;"""
    return ";".join(",".join(f"{v:g}" for v in (b["links"], b["along"], int(b["float"]), *b["lift"], *b["spread"], *b["free"], b["follow"]))
                    for b in info["bones"] if b["piece"] == piece and b["feather"] and b["link"] == 1)


def check(tid, info):
    """the written file against its source: worst distance of a corner at rest, and everything else exactly"""
    a, _ = read(DIR / f"{tid}.glb")
    b, rest = read(OUT / f"{tid}.glb")
    assert list(a) == list(b), "names"
    seen = [x["name"] for x in info["bones"]]
    assert len(set(seen)) == len(seen) and set(seen) == set(rest), "bones"
    worst = 0.0
    for n, m in a.items():
        q = b[n]
        assert all(np.array_equal(m[k], q[k]) for k in ("N", "UV", "C", "F")), n
        worst = max(worst, abs(m["V"] - q["V"]).max())
        if "W" in q:
            assert abs(q["W"].sum(1) - 1).max() < 1e-5 and all(x.startswith(n.split("Glow")[0] + "_") for x in np.unique(q["J"])), n
            worst = max(worst, abs(skinned(tid, n, q) - m["V"]).max())
    for x in info["bones"]:
        worst = max(worst, abs(rest[x["name"]][:3, 3] - x["head"]).max(), abs(rest[x["name"]][:3, 0] - x["lift_axis"]).max())
    assert worst < 0.001, f"{tid}: {worst:.4f} studs off"
    return worst


def skinned(tid, name, m):
    """the corners as the file's own bind matrices put them at rest"""
    b = (OUT / f"{tid}.glb").read_bytes()
    n = struct.unpack_from("<I", b, 12)[0]
    j = json.loads(b[20:20 + n])
    skin = j["skins"][next(nd["skin"] for nd in j["nodes"] if nd["name"] == name)]
    a = j["accessors"][skin["inverseBindMatrices"]]
    I = np.frombuffer(b, np.float32, a["count"] * 16, 28 + n + j["bufferViews"][a["bufferView"]]["byteOffset"]).reshape(-1, 4, 4).transpose(0, 2, 1)
    _, rest = read(OUT / f"{tid}.glb")
    T = np.diag([*TORSO, 1.0])
    at = {j["nodes"][k]["name"]: rest[j["nodes"][k]["name"]] @ I[i] @ T for i, k in enumerate(skin["joints"])}
    V = np.c_[m["V"], np.ones(len(m["V"]))]
    M = np.array([[at[x] for x in row] for row in m["J"]])
    return np.einsum("nk,nkij,nj->ni", m["W"], M, V)[:, :3]


if __name__ == "__main__":
    for t in [a for a in sys.argv[1:] if a in IDS] or IDS:
        if json.loads((DIR / f"{t}.json").read_text(encoding="utf-8")).get("rig") == "Fold":        # its bones are its builder's (fold_wings.py)
            print(f"{t:16s} folds")
            continue
        src, out = [DIR / f"{t}{e}" for e in (".glb", ".json")], [OUT / f"{t}{e}" for e in (".glb", ".json")]
        if "force" not in sys.argv and all(o.exists() and o.stat().st_mtime > max(s.stat().st_mtime for s in src) for o in out):
            print(f"{t:16s} as it was")
            continue
        info, ps = plan(t)
        got = write(t, info, ps, src[0])
        off = check(t, got)
        print(f"{t:16s} {len(got['bones']):3d} bones, {off:.5f} studs off  " + "  ".join(f"{n[:-1]} {''.join(map(str, p.links)) or '-'}" for n, p in ps.items() if n.endswith("R")), flush=True)
