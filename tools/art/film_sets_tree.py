"""film_sets_tree: the models of the Sky Tree film (docs/FILM_PLAN.md row 13, src/client/Cine/SetsTree.luau): the window's upgrade
tree as a place. A golden heart 44 studs tall on a floating island, five rope boughs that sweep up and out of it like the bones
of a pair of wings, and a gold medal for each. Headless Blender 4.3 only; run and upload like tools/art/film_sets.py:

  "<blender.exe>" -b --factory-startup -P tools/art/film_sets_tree.py -- Tree [views] [only=<Model>]
  python tools/film_sets_swap.py Tree

The boughs follow the window's own layout (src/client/UI/SkyTreeLayout.luau, read through the Luau command line): a window unit is
UNIT studs, the window's heart is HUB, and the picture lies in the plane the lens looks at from +Z (window x runs to +X), swept
forward toward its tips. The code here builds it the other way round, looking toward -Z; Model.build turns every piece half round
at the end. "CURVE" lines print each bough's middle line and where its medal hangs as they stand in the set: SetsTree.luau keeps
those points in CURVES, so run this again and copy them when the layout changes.

The island is made of cubes like every other set; the heart, the ropes and the medals are smooth, because the lens rides along
them a few studs away. Points, faces and one colour a point: see Smooth.
"""
import json
import math
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh  # noqa: E402
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix  # noqa: E402

import artlib as A  # noqa: E402
import film_sets as F  # noqa: E402
import filmkit as K  # noqa: E402

UNIT = 13.0
HUB = np.array([0.0, 31.0, 0.0])
LADDERS = (("Space", "Pens", 1), ("Income", "Pens", 15), ("Training", "Wings", 15), ("Luck", "Pets", 13), ("Bag", "Pets", 5))
MEDAL_AT = {"Space": 7.0, "Income": 12.0, "Training": 11.6, "Luck": 12.0, "Bag": 9.6}  # how far out its medal hangs, in units
ROPE = {"Pens": ((38, 176, 78), (24, 138, 62), (140, 240, 120)), "Wings": ((34, 146, 240), (20, 104, 208), (128, 220, 255)),
        "Pets": ((156, 92, 244), (116, 56, 206), (214, 166, 255))}
GOLD, GOLD_D, GOLD_L = np.array((250, 186, 50.0)), np.array((206, 118, 24.0)), np.array((255, 236, 150.0))


# ---------------------------------------------------------------------------------------------------------------- smooth meshes

def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def mix(a, b, t):
    t = np.clip(np.asarray(t, float), 0, 1)[..., None]
    return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t


FILM = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src", "client", "Cine", "SetsTree.luau")
TURNED = np.array((-1.0, 1, -1, -1, 1, -1, 1))  # the set's axes <-> the axes most of the code here builds in (see Model.build)
_lens = []


def lens():
    """the places where the film's lens stands, what it looks at there and how wide (SetsTree.luau, "the lens": change them together),
    in the set's axes: rows of eye, way, and the cosine of the angle from the way to a phone picture's corner"""
    if not _lens:
        at = [((-150, 96, 760), (0, 50, 0), 26), ((-84, 56, 580), (0, 48, 0), 24), ((-34, 28, 420), (0, 47, 0), 23), ((-20, 20, 260), (0, 46, 0), 22), ((-11, 15, 138), (0, 45, 0), 21),  # over the cloud sea
              ((6.6, 4.4, 23.4), (0, 6, 33), 50), ((5.4, 3.7, 24.8), (0, 7, 33), 58), ((-14, 7.2, 7.4), (-0.5, 8.4, 4), 34), ((-11, 7.4, 2.8), (0, 9, 4), 38), ((-8.6, 8, -0.4), (0, 9, 4.2), 42),  # his hand
              ((6, 2.6, 36), (0, 16, 0), 21), ((9, 3, 55), (0, 3, 60), 24), ((13, 3.5, 81), (0, 2, 90), 27), ((10, 13, 158), (0, 32, -30), 22), ((4, 2.7, 111), (0, 32, -30), 19)]
        for far in (240, 350, 470):
            at += [((7, 10, far), (0, 10 + 0.33 * (far + 30), -30), 17), ((1, 15, far - 32), (0, 19, far - 40), 25), ((0, 15, far - 28), (0, 21, far - 40), 17)]
        for key, _, _ in LADDERS:  # the ride along each bough
            P = line(key)[:int(MEDAL_AT[key] * 10) + 1] * TURNED[:3]
            s = 1 if P[-1][0] < -20 else -1 if P[-1][0] > 20 else 1
            for u in np.linspace(0, 1, 21):
                i = int(u * (len(P) - 1))
                for off in ((11, -5, 36), (11, -5, 46), (13, -5, 56)):
                    at.append((P[i] + np.array(off) * (s, 1, 1), P[min(i + 14, len(P) - 1)], 20))
            at.append((P[-1] + (15 * s, -25, 50), P[-1] + (0, -20, 0), 24))
        _lens.append(np.array([[*e, *unit(np.subtract(w, e)), math.cos(math.atan(29.2 / mm) + 0.06)] for e, w, mm in at], float))
    return _lens[0]


def in_picture(faces, eyes):
    """for each face (its corners, wound outward) whether one of the eyes sees its outer side"""
    C = np.array([np.mean(f, axis=0) for f in faces])
    N = np.array([sum(np.cross(f[i], f[(i + 1) % len(f)]) for i in range(len(f))) for f in faces], float)
    D = eyes[None, :, :3] - C[:, None]
    D /= np.maximum(np.linalg.norm(D, axis=2, keepdims=True), 1e-9)
    return ((np.einsum("feo,fo->fe", D, unit(N)) > -0.03) & (np.einsum("feo,eo->fe", -D, eyes[:, 3:6]) > eyes[:, 6])).any(1)


def only_seen(g, eyes):
    """a voxel grid without the faces that never come into the picture"""
    every = g.quads
    g.quads = lambda pal, ao: {k: [f for f, on in zip(fs, in_picture([np.array(f[0], float) for f in fs], eyes)) if on] for k, fs in every(pal, ao).items() if fs}
    return g


class Smooth:
    """points in Roblox axes, faces wound outward, a colour a point"""

    def __init__(self):
        self.V, self.F, self.C, self.n, self.flat = [], [], [], 0, set()

    def add(self, V, faces, C, flat=False):
        V = np.asarray(V, float)
        self.V.append(V)
        if flat:
            self.flat.update(range(len(self.F), len(self.F) + len(faces)))
        self.F += [tuple(int(i) + self.n for i in f) for f in faces]
        self.C.append(np.broadcast_to(np.asarray(C, float), (len(V), 3)))
        self.n += len(V)
        return self

    def sheet(self, V, C, wrap=False, flip=False):
        """a grid of points V[i][j]: a skin between its rows"""
        V = np.asarray(V, float)
        r, c = V.shape[:2]
        fs = []
        for i in range(r - 1):
            for j in range(c if wrap else c - 1):
                k = (j + 1) % c
                q = (i * c + j, i * c + k, (i + 1) * c + k, (i + 1) * c + j)
                fs.append(q[::-1] if flip else q)
        C = np.broadcast_to(np.asarray(C, float), V.shape)
        return self.add(V.reshape(-1, 3), fs, C.reshape(-1, 3))

    def object(self, name, eyes=None):
        V, C = np.concatenate(self.V), np.concatenate(self.C)
        seen = in_picture([V[list(f)] for f in self.F], eyes) if eyes is not None else np.ones(len(self.F), bool)
        bm = bmesh.new()
        vs = [bm.verts.new((-x, z, y)) for x, y, z in V]
        keep = []
        for j, f in enumerate(self.F):
            if not seen[j] or len({tuple(np.round(V[i], 4)) for i in f}) < 3:
                continue
            try:
                bm.faces.new([vs[i] for i in f]).smooth = j not in self.flat
                keep.append(f)
            except ValueError:
                pass
        for v in [v for v in vs if not v.link_faces]:
            bm.verts.remove(v)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        ca = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
        me.color_attributes.active_color = ca
        lin = np.ones((len(V), 4))
        lin[:, :3] = [A.lin(K._enc(c))[:3] for c in C]
        ca.data.foreach_set("color", lin[[i for f in keep for i in f]].ravel())
        return ob


class Model:
    """smooth pieces by key (as filmkit.Model: "" the body, Glow... neon, Tint... coloured in the game) and maybe a voxel model"""

    def __init__(self, name, voxels=None, cap=20000, eyes=None):
        self.name, self.voxels, self.cap, self.eyes, self.parts = name, voxels, cap, eyes, {}

    def __getitem__(self, key):
        return self.parts.setdefault(key, Smooth())

    def build(self):
        obs, info = self.voxels.build() if self.voxels else ([], {"parts": {}})
        for key, s in sorted(self.parts.items()):
            name = self.name + (("_" + key) if key else "")
            ob = s.object(name, self.eyes)
            ob.data.materials.append(K.material("Glow" if key.startswith("Glow") else "Col"))
            ps = np.array([v.co for v in ob.data.vertices])
            mn, mx = ps.min(0), ps.max(0)
            c, d = (mn + mx) / 2, mx - mn
            info["parts"][name] = {"tris": A.tris_of(ob), "centre": [round(float(-c[0]), 4), round(float(c[2]), 4), round(float(c[1]), 4)],
                                   "size": [round(float(d[0]), 3), round(float(d[2]), 3), round(float(d[1]), 3)], "glow": key.startswith("Glow")}
            assert info["parts"][name]["tris"] <= self.cap, name
            obs.append(ob)
        for ob in obs:  # built looking toward -Z, it stands in the set looking toward +Z: there the sun and the lens are
            ob.data.transform(Matrix.Rotation(math.pi, 4, "Z"))
        for q in info["parts"].values():
            q["centre"] = [-q["centre"][0], q["centre"][1], -q["centre"][2]]
        info["tris"] = sum(p["tris"] for p in info["parts"].values())
        return obs, info


def frames(P):
    """the directions along a line and a pair across it that does not spin"""
    T = unit(np.gradient(P, axis=0))
    N = np.zeros_like(P)
    n = np.cross(T[0], (0, 0, 1.0))
    n = n if np.linalg.norm(n) > 0.1 else np.array((1.0, 0, 0))
    for i, t in enumerate(T):
        n = n - t * (n @ t)
        N[i] = n = n / np.linalg.norm(n)
    return T, N, np.cross(T, N)


def tube(s, P, R, sides, C, squash=None, start=0.0):
    """a round skin along a line; C(row, normals) or a colour; squash = (up, k) flattens it along `up`; its ends are closed"""
    P = np.asarray(P, float)
    R = np.broadcast_to(np.asarray(R, float), len(P))
    T, N, B = frames(P)
    a = start + np.arange(sides) * 2 * math.pi / sides
    n = np.cos(a)[None, :, None] * N[:, None] + np.sin(a)[None, :, None] * B[:, None]
    V = P[:, None] + n * R[:, None, None]
    if squash:
        up = np.asarray(squash[0], float)
        V = V - up * ((V - P[:, None]) @ up)[..., None] * (1 - squash[1])
    col = C(n) if callable(C) else C
    s.sheet(V, col, wrap=True)
    for i, flip in ((0, True), (len(P) - 1, False)):
        ring = V[i]
        cc = np.broadcast_to(np.asarray(col, float), V.shape)[i]
        idx = list(range(sides))
        s.add(ring, [tuple(idx[::-1] if flip else idx)], cc)


def shade(base, n, dark=0.62, light=1.28):
    """a painted ramp: dark from below, light from above, one gloss toward the lens's upper left"""
    base = np.asarray(base, float)
    c = mix(base * dark, np.minimum(base * light + 14, 255), n[..., 1] * 0.5 + 0.5)
    g = np.clip(n @ unit((0.4, 0.62, -0.67)), 0, 1) ** 18
    return mix(c, (255, 255, 255), 0.5 * g)


def gold(n):
    c = mix(GOLD_D, GOLD, np.clip(n[..., 1] * 0.75 + 0.6, 0, 1))
    c = mix(c, GOLD_L, np.clip(n[..., 1] - 0.35, 0, 1) * 0.9)
    return mix(c, (255, 252, 232), 0.9 * np.clip(n @ unit((0.4, 0.62, -0.67)), 0, 1) ** 22)


def ring(s, c, axis, R, r, seg=14, sides=6):
    """a gold ring round c"""
    axis = unit(axis)
    u = unit(np.cross(axis, (0, 1, 0.02) if abs(axis[1]) < 0.9 else (1, 0, 0)))
    w = np.cross(axis, u)
    a, b = np.arange(seg) * 2 * math.pi / seg, np.arange(sides) * 2 * math.pi / sides
    out = np.cos(a)[:, None] * u + np.sin(a)[:, None] * w
    n = np.cos(b)[None, :, None] * out[:, None] + np.sin(b)[None, :, None] * axis
    V = np.asarray(c, float) + out[:, None] * R + n * r
    V, n = np.concatenate([V, V[:1]]), np.concatenate([n, n[:1]])
    s.sheet(V, gold(n), wrap=True, flip=True)


def quill(s, base, way, face, L, w, col, tip=None, bend=(0, 0, 0), st=5):
    """a feather from base along `way`: a blade L long and w wide with a ridge on the side that looks along `face`, its tip pushed
    off by `bend` (shares of L)"""
    way, face = unit(way), np.asarray(face, float)
    face = unit(face - way * (face @ way))
    side = np.cross(way, face)
    t = np.linspace(0, 1, st + 1)
    mid = np.asarray(base, float) + way * (t * L)[:, None] + np.asarray(bend, float) * (L * t ** 2)[:, None]
    half = 0.5 * w * np.interp(t, [0, 0.12, 0.35, 0.7, 0.88, 1], [0.24, 0.5, 0.92, 1, 0.72, 0.06])
    th = 0.05 * w + 0.16 * half
    V = np.stack([mid + side * half[:, None], mid + face * th[:, None], mid - side * half[:, None], mid - face * th[:, None]], 1)
    col = np.asarray(col, float)
    c = mix(col * 0.68, col, t * 1.5)
    c = mix(c, tip if tip is not None else np.minimum(col * 1.2 + 34, 255), np.clip(t * 1.6 - 0.6, 0, 1))
    C = np.stack([c * 0.9, np.minimum(c * 1.16 + 20, 255), c, c * 0.72], 1)
    s.sheet(V, C, wrap=True, flip=True)


# ---------------------------------------------------------------------------------------------------------------- the layout

def layout():
    """the window's tree as SkyTreeLayout places it: bough -> its points in units (y down). The Luau command line is called through
    wing_looks.luau, which needs the desktop's Python (Blender's has no PIL)"""
    tree = ",".join('{Key="%s",Label="%s",Group="%s",Ladder={Costs=table.create(%d,1)}}' % (k, k.upper(), g, n) for k, g, n in LADDERS)
    code = ("local out = {} for k, b in SkyTreeLayout.Layout({%s}).Boughs do local p = {} for i, v in b.P do p[i] = { v.X, v.Y } end out[k] = p end give(out)" % tree)
    out = subprocess.run(["python", "-c", "import sys, json; sys.path.insert(0, sys.argv[1]); import wing_looks; print(json.dumps(wing_looks.luau('SkyTreeLayout', sys.argv[2])))",
                          os.path.dirname(os.path.abspath(__file__)), code], capture_output=True, text=True, encoding="utf-8")
    if out.returncode:
        raise SystemExit(out.stdout + out.stderr)
    return {k: np.array(v, float) for k, v in json.loads(out.stdout).items()}


_lines = {}


def line(key):
    """a bough's middle line in the set, a point every 0.1 unit; it comes out of the heart's back and sweeps toward the lens"""
    if not _lines:
        for k, p in layout().items():
            X, Y = -UNIT * p[:, 0], HUB[1] - UNIT * p[:, 1]
            u = np.arange(len(p)) * 0.1
            Z = 9 - 0.27 * np.abs(X) - 0.075 * np.maximum(Y - 60, 0) + 4 * np.sin(u * 0.55 + len(k))
            Z += 7 * np.exp(-u / 1.6)
            _lines[k] = np.stack([X, Y, Z], 1)
    return _lines[key]


def thick(u, n):
    """a bough's half thickness u units out of n"""
    return 6.6 + (2.3 - 6.6) * (np.asarray(u) / n) ** 0.85


# ---------------------------------------------------------------------------------------------------------------- the models

def heart_outline(a):
    return 16 * np.sin(a) ** 3, 13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)


HK, HD, HP = 44 / 28.95, 13.5, 0.86  # studs a unit of the outline, half its depth, how full it is
_a = np.linspace(-math.pi, math.pi, 721)
_hx, _hy = heart_outline(_a)
_th = np.unwrap(np.arctan2(_hx, _hy))
_hr = np.hypot(_hx, _hy)


def deep(y):
    """half the heart's depth y studs over its middle: it narrows to its foot from the side as it does from the front"""
    return HD * np.interp(y / HK, [-17, -15.5, -12, -7, -1], [0.1, 0.3, 0.62, 0.88, 1])


def heart_front(x, y):
    """the heart's front at (x, y) from its middle: z, in studs"""
    r = np.hypot(x, y) / HK
    q = np.clip(r / np.interp(np.arctan2(x, y), _th, _hr), 0, 0.999)
    return -deep(y) * (1 - q * q) ** (0.5 * HP)


def heart_net():
    """the heart's skin as cut faces. Its foot, where the lens comes near, is cut in rows like a stone's, each with a point on the
    ridge in the middle: that of the fifth row lies under his hand. Above them points spread over it, wider apart toward the
    shoulders, and the triangles between them. Gives points and triangles (wound outward)"""
    rng = np.random.default_rng(5)
    low = _a > 2.3
    rows = []
    for k, y in enumerate((-24.9, -24.1, -23.3, -22.4, -21.6, -20.7, -19.7, -18.6)):
        n, row = 4 + 2 * k, []
        for i in range(n):
            t, y_ = i * 2 * math.pi / n, y
            if i % (n // 2):  # all but the ridge and the back stand a little out of line, or it would look turned on a lathe
                t, y_ = t + rng.uniform(-0.18, 0.18) * 2 * math.pi / n, y + rng.uniform(-0.2, 0.2)
            wide = np.interp(y_ / HK, _hy[low][::-1], _hx[low][::-1]) * HK
            x = wide * math.sin(t)
            row.append((x, y_, math.copysign(abs(heart_front(x, y_)), -math.cos(t)) if abs(math.cos(t)) > 0.05 else 0.0))
        rows.append(row)
    # the upper part: the last row, the notch, its outline (or the silhouette would be ragged), then places all over it
    a = rng.uniform(-math.pi, math.pi, 40000)
    q = np.sqrt(rng.uniform(0, 0.9, len(a)))
    q[::2] = 1 - rng.uniform(0.02, 0.4, len(q[::2])) ** 2  # and on its flanks, which turn away fast
    rim = np.linspace(-math.pi, math.pi, 2400, endpoint=False)
    a, q = np.concatenate([[0.0], rim, a]), np.concatenate([np.ones(1 + len(rim)), q])
    back = np.where(rng.integers(0, 2, len(a)) > 0, 1.0, -1.0)  # -1 = the front
    hx, hy = heart_outline(a)
    P = np.stack([q * hx * HK, q * hy * HK, back * deep(q * hy * HK) * np.maximum(1 - q * q, 0) ** (0.5 * HP)], 1)
    P, sure = np.concatenate([rows[-1], P]), len(rows[-1]) + 1
    gap = np.interp(P[:, 1], [-17, -10, 0, 12], [1.25, 2.1, 3.7, 4.7])
    kept = []
    for i in range(len(P)):
        if i < sure or (P[i, 1] > -17.4 and np.min(np.linalg.norm(P[kept] - P[i], axis=1)) > gap[i] * (0.8 if i < sure + len(rim) else 1)):
            kept.append(i)
    P = P[kept]
    th = np.arctan2(P[:, 0], P[:, 1])
    q = np.minimum(np.hypot(P[:, 0], P[:, 1]) / HK / np.interp(th, _th, _hr), 1)
    ball = np.stack([q * np.sin(th), q * np.cos(th), np.sign(P[:, 2]) * np.sqrt(np.maximum(1 - q * q, 0))], 1)
    # that spreads the heart over a ball by the way from its middle, which mixes up the heights at its foot: there by height and by
    # the way round it instead
    wide = np.interp(P[:, 1] / HK, _hy[low][::-1], _hx[low][::-1]) * HK
    t = np.arctan2(P[:, 0] / wide, -P[:, 2] / np.array([abs(heart_front(0, y)) for y in P[:, 1]]))
    up = np.clip(P[:, 1] / 25.8, -1, 1)
    foot = np.stack([np.sin(t) * np.sqrt(1 - up * up), up, -np.cos(t) * np.sqrt(1 - up * up)], 1)
    k = np.clip((-4 - P[:, 1]) / 10, 0, 1)[:, None]
    ball = unit(ball + (foot - ball) * k * k * (3 - 2 * k))
    bm = bmesh.new()
    for v in ball:
        bm.verts.new(v)
    bm.verts.index_update()
    bmesh.ops.convex_hull(bm, input=list(bm.verts))
    tri = [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    lid = [t for t in tri if max(t) < len(rows[-1])]  # between points of the last row only: the lid over the foot, and maybe a face or two
    tri = [t for t in tri if max(t) >= len(rows[-1])]
    # the foot: row to row, then the tip
    ids, n = [list(range(len(rows[-1])))], len(P)
    for r in rows[-2::-1]:
        ids.append(list(range(n, n + len(r))))
        n += len(r)
    P = np.concatenate([P] + rows[-2::-1] + [[(0, -25.8, 0)]])
    for A_, B_ in zip(ids, ids[1:]):
        i = j = 0
        while i < len(A_) or j < len(B_):
            if j == len(B_) or (i < len(A_) and (i + 1) / len(A_) <= (j + 1) / len(B_)):
                tri.append((A_[i], A_[(i + 1) % len(A_)], B_[j % len(B_)]))
                i += 1
            else:
                tri.append((A_[i % len(A_)], B_[(j + 1) % len(B_)], B_[j]))
                j += 1
    tri += [(ids[-1][i], ids[-1][(i + 1) % len(ids[-1])], n) for i in range(len(ids[-1]))]
    for _ in range(4):  # a face is one that closes a gap
        for t in list(lid):
            uses = [sum(e <= set(o) for o in tri) for e in ({t[0], t[1]}, {t[1], t[2]}, {t[2], t[0]})]
            if max(uses) == 1 and sum(uses) >= 2:
                tri.append(t)
                lid.remove(t)
    tri = np.array(tri)
    mid_ = P[tri].mean(1)
    mid_[:, 1] -= np.clip(mid_[:, 1], -14, 2)  # outward from the line through its middle
    out = np.einsum("ij,ij->i", np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]]), mid_)
    tri[out < 0] = tri[out < 0][:, ::-1]
    return P, tri


@F.model("Tree", views=(0.8,))
def TreeHeart():
    """the golden heart, 44 studs tall, 48 wide, cut like a jewel, its star toward -Z. GlowVein1 .. 4: the light that runs out through
    the cracks between its faces from the place where he presses it in, over the front and round both flanks. Origin: the window's
    heart, 26 studs above the tip."""
    m = Model("TreeHeart", eyes=(lens() - (*HUB, 0, 0, 0, 0)) * TURNED)
    rng = np.random.default_rng(8)
    P, tri = heart_net()
    mid_ = P[tri].mean(1)
    n = unit(np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]]))
    # gold: a deep warm foot, a bright brow, light on whatever looks up or to the lens's upper left; no face quite like the next
    y01 = (mid_[:, 1] / HK + 17) / 29
    lit = 0.55 * n[:, 1] + 0.45 * (n @ unit((0.7, 0.35, -0.45))) + rng.uniform(-0.42, 0.42, len(n))
    c = mix((222, 134, 34), (252, 186, 50), np.clip(1.15 * y01 + 0.34 + 0.55 * lit, 0, 1))
    c = mix(c, (255, 234, 138), np.clip(1.1 * lit + 0.5 * (y01 - 0.5), 0, 0.95))
    c = mix(c, (168, 86, 26), np.clip(-0.9 * lit - 0.1, 0, 0.7))
    for s in (1, -1):
        for dx, dy, r, k in ((8.6, 7.4, 4.2, 0.95), (4.2, 4.6, 2.2, 0.7)):
            d = np.hypot(mid_[:, 0] / HK - s * dx, mid_[:, 1] / HK - dy) / r
            c = mix(c, (255, 252, 230), np.clip(1.5 - 1.3 * d, 0, 1) * (mid_[:, 2] < 0) * k)
    c = c * (1, 0.93, 0.74)  # the daylight and the sky it mirrors take red out of the gold
    m[""].add(P[tri].reshape(-1, 3), np.arange(3 * len(tri)).reshape(-1, 3), np.repeat(c, 3, axis=0), flat=True)
    # its star, raised off the front
    pts = []
    for i in range(10):
        a, r = math.pi / 5 * i, 6.9 if i % 2 == 0 else 3.1
        pts.append((r * math.sin(a), r * math.cos(a) + 1.4))
    S = np.array([(x, y, heart_front(x, y) - 1.5) for x, y in pts])
    base = np.array([(x * 1.1, 1.4 + (y - 1.4) * 1.1, heart_front(x * 1.1, y) + 0.6) for x, y in pts])
    top_ = np.array((0, 1.4, heart_front(0, 1.4) - 2.4))
    for i in range(10):  # each point of it has a light half and a deep one
        m[""].add([S[i], S[(i + 1) % 10], top_], [(0, 1, 2)], [(255, 252, 226), (255, 206, 84)][i % 2], flat=True)
    m[""].sheet(np.stack([base, S]), np.stack([np.tile((196, 104, 20.0), (10, 1)), np.tile((236, 158, 36.0), (10, 1))]), wrap=True, flip=False)
    # the light's veins: the shortest ways along the faces' edges (each edge a little longer or shorter than it is, or they would run
    # straight) from under his hand to places all over the heart. A way that many others share is thick
    edges = {tuple(sorted((int(t[i]), int(t[(i + 1) % 3])))) for t in tri for i in range(3)}
    near = {}
    for i, j in edges:
        w = np.linalg.norm(P[i] - P[j]) * rng.uniform(0.7, 1.9)
        w *= 6 if np.hypot(*(P[[i, j]].mean(0)[:2] - (0, 1.4))) < 7.6 and P[i][2] < 0 else 1  # round the star, not under it
        near.setdefault(i, []).append((j, w))
        near.setdefault(j, []).append((i, w))
    first = int(np.argmin(np.linalg.norm(P - (0, -21.6, heart_front(0, -21.6)), axis=1)))
    dist, came, todo = {first: 0.0}, {}, {first}
    while todo:
        i = min(todo, key=dist.get)
        todo.remove(i)
        for j, w in near[i]:
            if dist[i] + w < dist.get(j, 1e9):
                dist[j], came[j] = dist[i] + w, i
                todo.add(j)
    ends = [(x * k, y, z) for k in (1, -1) for x, y, z in ((16, 11, -9), (8, 13, -11), (20, 2, -7), (12, 2, -12), (13, -4, -11), (9, -11, -9), (5, -14, -8), (21, 5, 0), (23, 12, 3), (24, 8, -4), (15, -8, 0),
                                                          (18, -2, 6), (10, -14, 3), (12, 13, 8), (12, -8, 9), (5, -17, 5), (22, 14, -4), (17, -5, -4), (11, -13, -3), (16, 3, 10), (6, -4, 13),
                                                          (3, -19, -3), (4.5, -18.5, 0), (3, -21, 2), (7, -16, -3), (6, -17, 2), (2, -17, -6), (9, 0, -13), (6, -7, -12), (15, 6, -11), (12, 9, -11), (18, 8, -8))]
    ends += [(k * x, y, z) for k in (1, -1) for x, y, z in ((1.6, -22.4, -0.6), (1.3, -23.3, 0.6), (0.7, -24.4, -0.6), (2.6, -21.6, 0.8), (3.4, -20.7, -1.2), (4.2, -19.7, 0.6), (5.2, -18.6, -1), (3.2, -20.2, 2.4))]
    ends += [(1, -11, -12), (0, 9, -10), (-1, -15, -8)]
    uses = {}
    for e in ends:
        i = int(np.argmin(np.linalg.norm(P - e, axis=1)))
        while i != first:
            uses[(came[i], i)] = uses.get((came[i], i), 0) + 1
            i = came[i]
    far = {first: 0.0}

    def reach(i):
        if i not in far:
            far[i] = reach(came[i]) + float(np.linalg.norm(P[i] - P[came[i]]))
        return far[i]
    top = max(reach(j) for _, j in uses)
    normal = np.zeros_like(P)
    for k in range(3):
        np.add.at(normal, tri[:, k], n)
    normal = unit(normal)
    for (i, j), k in uses.items():
        w0 = (0.1 + 0.2 * (1 - math.exp(-k / 7))) * float(np.interp(P[i, 1], [-22, -6], [0.36, 1]))  # fine where the lens comes near
        A_, B_ = P[i] + normal[i] * 0.03, P[j] + normal[j] * 0.03
        thin = 0.35 if uses.keys().isdisjoint({(j, x) for x, _ in near[j]}) else 1  # the last piece of a way runs out
        tube(m[f"GlowVein{min(int(far[j] / top * 4), 3) + 1}"], np.array([A_, B_]), np.array([w0, w0 * thin]), 4, (255, 255, 255), squash=(unit(normal[i] + normal[j]), 0.6), start=math.pi / 4)
    return m


def bough(key, group):
    P, n = line(key), (len(line(key)) - 1) * 0.1
    cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    m = Model("TreeBough" + key, eyes=lens() * TURNED)
    # rings a third of a turn's eighth apart: the rope's lay gets shorter as it thins
    at, phase, d, ph = [0.0], [0.0], 0.0, 0.0
    while d < cum[-1]:
        R = float(thick(d / UNIT, n))
        step = max(2.7, 0.78 * R) if d < MEDAL_AT[key] * UNIT + 12 else max(3.8, 1.3 * R)  # the lens rides along it as far as its medal
        d += step
        ph += step / (4.6 * R + 8) * 2 * math.pi
        at.append(min(d, cum[-1]))
        phase.append(ph)
    at, phase = np.array(at), np.array(phase)
    C = np.stack([np.interp(at, cum, P[:, i]) for i in range(3)], 1)
    R = thick(at / UNIT, n)
    R[-1] *= 0.55
    T, N, B = frames(C)
    cols = ROPE[group]
    medal = np.array([np.interp(MEDAL_AT[key] * UNIT, cum, P[:, i]) for i in range(3)]) - (0, 20, 0)
    turn = int(np.searchsorted(at, MEDAL_AT[key] * UNIT + 12)) + 1  # beyond this ring the lens only sees it from afar
    for k in range(3):
        th = phase + k * 2 * math.pi / 3
        O = np.cos(th)[:, None] * N + np.sin(th)[:, None] * B
        S = C + O * (0.46 * R)[:, None]
        t = unit(np.gradient(S, axis=0))
        O = unit(O - t * np.sum(O * t, 1, keepdims=True))
        W = np.cross(t, O)
        for rows, strips in ((slice(0, turn), 5), (slice(turn - 1, None), 4)):
            a = np.radians(np.linspace(-112, 112, strips) if strips == 5 else np.linspace(-96, 96, strips))
            nn = np.cos(a)[None, :, None] * O[rows, None] + np.sin(a)[None, :, None] * W[rows, None]
            if len(nn) > 1:
                m[""].sheet(S[rows, None] + nn * (0.6 * R[rows])[:, None, None], shade(cols[k], nn) * (0.52 + 0.48 * np.clip(1.25 * np.cos(a * 0.82), 0, 1))[None, :, None])
    # a thread in the rope's groove, in pieces: the light leaves them burning one after the other
    th = phase + math.pi / 3
    O = np.cos(th)[:, None] * N + np.sin(th)[:, None] * B
    G = C + O * (0.86 * R)[:, None]
    pieces = max(3, round(cum[-1] / 42))
    for k in range(pieces):
        i = np.nonzero((at >= cum[-1] * k / pieces - 0.01) & (at <= cum[-1] * (k + 1) / pieces + 2.5))[0]
        tube(m[f"Glow{k + 1}"], G[i], 0.26 * R[i] + 0.18, 3, (255, 255, 255))
    # gold collars, and feathers in the group's colour that grow off the outer side like a wing's
    d, side = 30.0, 1
    while d < cum[-1] - 10:
        i = int(np.searchsorted(at, d))
        ring(m[""], C[i], T[i], 1.04 * R[i], 0.27 * R[i] + 0.1, *((11, 4) if i < turn else (8, 3)))
        d += 46
    d, k = 22.0, 0
    while d < cum[-1] - 4:
        i = int(np.searchsorted(at, d))
        out = np.cross(T[i], (0, 0, 1.0))  # in the picture's plane, across the bough
        out = out * (1 if k % 2 else -1)
        r, q = R[i], d / cum[-1]
        way = T[i] * 0.9 + unit(out) + np.array((0, 0.1, -0.2))
        L = 15 + 5 * math.sin(q * 3) - 4 * q
        blade = C[i] + unit(out) * r * 0.75 + unit(way) * np.linspace(0, L, 8)[:, None] - medal
        if not ((np.hypot(blade[:, 0], blade[:, 1]) < 18.5) | ((abs(blade[:, 0]) < 31) & (abs(blade[:, 1]) < 11))).any():  # none before its medal, or through it
            quill(m[""], C[i] + unit(out) * r * 0.75, way, (0.12, 0.25, -1), L, 7.4 - 2 * q, cols[2 if k % 3 == 0 else 0], None if k % 3 else (255, 240, 170), unit(T[i]) * 0.22 + np.array((0, -0.05, -0.08)), 4 if i < turn else 3)
        d += 12.5 - 3 * q
        k += 1
    for k in range(5):  # the tip opens like a small wing
        i, f = len(C) - 1, (k - 2) / 2
        out = unit(np.cross(T[i], (0, 0, 1.0)))
        quill(m[""], C[i] - T[i] * 2, T[i] + out * 0.8 * f + np.array((0, 0, -0.1)), (0, 0.2, -1), 21 - 5 * abs(f), 8, cols[2 if k % 2 else 0], (255, 240, 170), unit(out) * 0.16 * f)
    # what the film rides along: eleven points from the heart out to the medal, then the medal's own place
    s1 = MEDAL_AT[key] * UNIT
    pts = [[round(float(np.interp(d, cum, P[:, i]) * (-1, 1, -1)[i]), 1) for i in range(3)] for d in np.linspace(0, s1, 11)]
    g = {"Pens": -1, "Wings": 0, "Pets": 1}[group]
    print("CURVE", key, "length", round(float(cum[-1])), "pieces", pieces, "to the medal", round(s1), "side", g, json.dumps(pts), flush=True)
    return m


for _k, _g, _ in LADDERS:
    def _fn(k=_k, g=_g):
        return bough(k, g)
    _fn.__name__ = "TreeBough" + _k
    F.model("Tree")(_fn)


@F.model("Tree")
def TreeMedal():
    """an upgrade's medal, 30 studs across, its face toward -Z: a gold rim with beads, a pair of small wings at its sides and a
    ring over it. TintFace takes the group's colour; the film lays the icon on it. Origin: where it hangs, 20 studs over its middle and 3.5 behind."""
    far = [(math.sin(a) * math.cos(b), math.sin(b), -math.cos(a) * math.cos(b)) for a in (-1.05, 0, 1.05) for b in (-0.87, 0, 0.87)]
    m = Model("TreeMedal", eyes=np.array([[*(np.array(d) * 900), *(-np.array(d)), 0] for d in far]))
    seg = 24
    c = np.array((0, -20.0, -3.5))  # before the rope it hangs on
    a = np.arange(seg + 1) * 2 * math.pi / seg
    out = np.stack([np.sin(a), np.cos(a), 0 * a], 1)

    def lathe(part, prof, col, flip=False):
        prof = np.array(prof, float)
        V = c + out[:, None] * prof[None, :, :1] + np.array((0, 0, 1.0)) * prof[None, :, 1:]
        t = np.gradient(prof, axis=0)
        nn = unit(np.stack([-t[:, 1], t[:, 0]], 1)) * (-1 if flip else 1)
        n = out[:, None] * nn[None, :, :1] + np.array((0, 0, 1.0)) * nn[None, :, 1:]
        part.sheet(V, col(n) if callable(col) else col, flip=not flip)
    # the rim from its inner front edge round the outside to the inner back edge
    lathe(m[""], [(11.4, -0.9), (11.9, -2.2), (12.9, -2.7), (14.2, -2.1), (15.5, 0), (14.2, 2.1), (12.4, 2.6), (11.4, 0.9)], gold, flip=True)
    lathe(m["TintFace"], [(0.05, -1.9), (6, -1.7), (11.6, -0.8)], lambda n: mix((236, 236, 242), (255, 255, 255), n[..., 1] * 0.5 + 0.6), flip=True)
    lathe(m["TintFace"], [(11.6, 0.8), (0.05, 1.8)], (214, 214, 224), flip=True)
    for i in range(14):  # beads on the rim
        t = 2 * math.pi * i / 14
        p = c + np.array((math.sin(t) * 12.9, math.cos(t) * 12.9, -2.6))
        q = [np.array(v, float) for v in ((0, 0, -1), (1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0))]
        V = np.array([p + v * 0.95 for v in q])
        m[""].add(V, [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1)], np.array([(255, 246, 196), (232, 150, 36), (255, 214, 96), (246, 178, 56), (206, 118, 24)]))
    for s in (1, -1):
        for i, (ang, L) in enumerate(((58, 13), (30, 15.5), (2, 13.5), (-26, 10))):
            t = math.radians(ang)
            quill(m[""], c + np.array((s * 13.4, 4.5 - 3.4 * i, 0.5 - 0.35 * i)), (s * math.cos(t), math.sin(t), 0.1), (0, 0.15, -1), L, 6.2, GOLD, GOLD_L, (0, 0.14, 0), 4)
    ring(m[""], c + np.array((0, 17.6, 0)), (0, 0, 1), 2.6, 0.75, 12, 5)
    ring(m[""], (0, 0.4, 0), (1, 0, 0.25), 2.9, 0.7, 12, 5)
    return m


@F.model("Tree", views=(1.0,))
def TreeIsle():
    """the floating island: a meadow that runs out to a point at the front (-Z), a white path up to the altar the heart stands on
    (two steps, top at y 4, 20 studs out), gold roots that hold the heart, rock below. Origin: the ground (y 0) under the heart."""
    pal = {"Grass": (104, 204, 84), "GrassL": (140, 224, 100), "GrassD": (72, 172, 82), "Dirt": (150, 98, 70), "DirtD": (118, 76, 62), "Rock": (150, 148, 178),
           "RockD": (112, 110, 146), "RockL": (184, 184, 208), "Marble": (212, 216, 236), "MarbleD": (166, 176, 214), "Gold": (236, 174, 58), "Green": (52, 206, 100),
           "Blue": (70, 170, 250), "Violet": (170, 110, 250), "White": (255, 252, 240), "Sun": (255, 206, 80)}
    vox = K.Model("TreeIsle", pal)

    def edge(X, Z, a, r):
        nn = K.noise(np.cos(a) * 2.3 + 5, np.sin(a) * 2.3 + 5, 0.5, 7)
        body = r - (62 + 20 * nn)
        nose = (np.hypot(X / 27, (Z + 62) / 48) - 1) * 27 + 5 * (nn - 0.5)
        return np.minimum(body, nose)
    # the ground in blocks of 4; the path, the altar and the crystals in blocks of 2
    g = vox.grid(4, (-88, -12, -120), (88, 24, 88))
    X, Y, Z = g.X, g.Y, g.Z
    r, a = np.hypot(X, Z), np.arctan2(Z, X)
    e = edge(X, Z, a, r)
    n2 = K.noise(X / 26, 0.5, Z / 26, 12)
    lane = (abs(X) < 8) & (Z < -24) & (Z > -104) & (Y > -4)
    hill = np.clip((r - 44) / 20, 0, 1) * np.clip(-e / 10, 0, 1) * (4 + 13 * n2) * np.clip((abs(X) - 12) / 12, 0, 1) * (Z > -66)
    hill = np.floor(hill / 4) * 4
    g.put("Dirt", (e < 0) & (Y < hill) & (Y > -12 + 5 * n2) & ~lane)
    g.put("DirtD", (Y < -6) & (n2 > 0.5), ["Dirt"])
    g.put("Grass", (e < 2) & (Y < hill) & (Y > hill - 4) & ~lane)
    g.put("GrassL", (np.floor((X + 200) / 16).astype(int) + np.floor((Z + 200) / 16).astype(int)) % 2 == 0, ["Grass"])
    g.put("GrassD", (e > -3) & (Y < hill - 2), ["Grass", "GrassL"])
    g = vox.grid(2, (-86, -4, -118), (86, 22, 86))
    X, Y, Z = g.X, g.Y, g.Z
    r, a = np.hypot(X, Z), np.arctan2(Z, X)
    e = edge(X, Z, a, r)
    # the path: white, with chevrons like the barbs of a feather that point to the heart; its gold kerbs come below
    path = (abs(X) < 7) & (Z < -24) & (Z > -104) & (Y < 0)
    g.put("Grass", (abs(X) < 8) & (Z < -24) & (Z > -104) & (Y < 0))
    g.put("Marble", path)
    g.put("MarbleD", path & ((Z + 200 - abs(X)) % 10 < 4), ["Marble"])
    # boulders round the rim, and crystals between them, each side in its group's colour
    rng = np.random.default_rng(21)
    gems = []
    for i in range(15):
        t = rng.uniform(0, 2 * math.pi)
        x, z = 56 * math.cos(t), 56 * math.sin(t)
        if z < -20 and abs(x) < 34:
            continue
        hue = "Blue" if z > 34 else "Green" if x > 0 else "Violet"
        base = 4 + 4 * rng.uniform()
        for k in range(3):
            q = (x + rng.uniform(-5, 5), base, z + rng.uniform(-5, 5))
            if k == 0:
                g.put("Rock", g.rbox((q[0], base - 1, q[2]), (5, 4, 4.4), (0, rng.uniform(0, 90), 12), rnd=2) & (e < 0))
            else:
                gems.append((q[0], base - 3, q[2], 13 + 9 * rng.uniform(), 2.3 + 0.9 * rng.uniform(), rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), hue))
    low = vox.grid(8.5, (-102, -136, -119), (102, -8.5, 102))  # its top lies inside the earth, never level with the meadow
    X, Y, Z = low.X, low.Y, low.Z
    r, a = np.hypot(X, Z + 6), np.arctan2(Z, X)
    n3 = K.noise(X / 24, Y / 24, Z / 24, 31)
    under = np.interp(Y, [-132, -108, -72, -36, -6], [4, 16, 36, 56, 72])
    nose = (np.hypot(X / 24, (Z + 58) / np.maximum(np.interp(Y, [-70, -40, -6], [4, 26, 46]), 1)) < 1) & (Y > -66)
    body = (r < under * (0.78 + 0.42 * n3)) | (nose & (n3 > 0.22))
    low.put("Rock", body & (edge(X, Z, np.arctan2(Z, X), np.hypot(X, Z)) < -4))
    low.put("RockD", np.floor((Y + 14 * n3) / 18).astype(int) % 2 == 0, ["Rock"])
    low.put("RockL", low.surface() & (n3 > 0.62), ["Rock"])
    for grid in vox.grids:
        only_seen(grid, lens() * TURNED)
    m = Model("TreeIsle", vox, eyes=lens() * TURNED)

    def block(lo, hi, c, part="Altar"):  # a box without its underside
        (x0, y0, z0), (x1, y1, z1) = lo, hi
        c = np.array(c, float)
        for q, k in ((((x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)), 1.1), (((x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)), 0.95), (((x1, y0, z1), (x1, y1, z1), (x0, y1, z1), (x0, y0, z1)), 0.75),
                     (((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)), 0.9), (((x0, y0, z1), (x0, y1, z1), (x0, y1, z0), (x0, y0, z0)), 0.8)):
            m[part].add(q, [(0, 1, 2, 3)], np.minimum(c * k, 255), flat=True)
    for i in range(40):  # the kerbs: a row of gold bars on each side, thin, for the lens runs along right over them
        s, z = (1 if i % 2 else -1), -103.8 + 4 * (i // 2)
        block((6 * s - 0.4, 0, z + 0.15), (6 * s + 0.4, 0.45, z + 3.85), pal["Gold"])
    for i in range(70):  # tufts of grass, three blades each
        s, z = (1 if i % 2 else -1), rng.uniform(-100, -29)
        x = s * rng.uniform(8.6, 15 if z < -84 else 24)
        for k in range(3):
            f, h = rng.uniform(0, math.pi), rng.uniform(1.1, 2.4)
            d, o = np.array((math.cos(f), 0, math.sin(f))) * 0.28, np.array((x + 0.5 * (k - 1), 0, z + 0.4 * (k % 2)))
            q = [o - d, o + d, o + np.array((0.5 * (k - 1), h, 0.2))]
            c = np.array(pal["Grass"] if (i + k) % 3 else pal["GrassL"], float)
            for w in ((0, 1, 2), (2, 1, 0)):
                m["Meadow"].add(q, [w], [c * 0.62, c * 0.62, np.minimum(c * 1.12, 255)], flat=True)
    for i in range(34):  # flowers beside the path, as tall as his shoes and his knees
        s, z = (1 if i % 2 else -1), rng.uniform(-97, -30)
        x = s * rng.uniform(8.5, 13 if z < -84 else 19)
        h, w = rng.uniform(0.9, 2.1), 0.22
        hue = pal[("White", "Green" if s > 0 else "Violet", "Blue")[i % 3] if i % 4 else "White"]
        block((x - w, 0, z - w), (x + w, h, z + w), pal["GrassD"], "Meadow")
        block((x - 0.8, h, z - 0.28), (x + 0.8, h + 0.42, z + 0.28), hue, "Meadow")
        block((x - 0.28, h, z - 0.8), (x + 0.28, h + 0.42, z + 0.8), hue, "Meadow")
        block((x - w, h + 0.42, z - w), (x + w, h + 0.75, z + w), pal["Sun"], "Meadow")
    # the altar: two round steps of marble in sixteen fields, each with a gold edge
    seg = 32
    t = np.arange(seg + 1) * 2 * math.pi / seg
    ways = np.stack([np.sin(t), 0 * t, np.cos(t)], 1)
    white, grey, au, au_d = (214, 218, 238), (172, 180, 216), (244, 186, 66), (196, 128, 38)
    for r0, r1, y0, y1 in ((0, 20, 2, 4), (18, 28, -0.6, 2)):
        for i in range(seg):
            field = white if i // 2 % 2 else grey
            for (ra, ya), (rb, yb), c in (((r0, y1), (r1 - 2.4, y1), field), ((r1 - 2.4, y1), (r1 - 1.9, y1 + 0.35), au_d), ((r1 - 1.9, y1 + 0.35), (r1 - 0.3, y1 + 0.35), au), ((r1 - 0.3, y1 + 0.35), (r1, y1), au), ((r1, y1), (r1, y0), np.array(field) * 0.86)):
                q = [ways[j] * r_ + np.array((0, y_, 0)) for r_, y_, j in ((ra, ya, i), (rb, yb, i), (rb, yb, i + 1), (ra, ya, i + 1))]
                q = [v for k_, v in enumerate(q) if k_ == 0 or np.linalg.norm(v - q[k_ - 1]) > 1e-6]
                m["Altar"].add(q, [tuple(range(len(q)))], c, flat=True)
    # the crystals, cut like the heart: six sides and a point, one light and one dark side
    for x, y, z, h, w, tx, tz, hue in gems:
        base_ = np.array(pal[hue], float)
        up = unit((tx, 1, tz))
        u = unit(np.cross(up, (0.3, 0, 1)))
        v = np.cross(up, u)
        ring_ = [(math.cos(k * math.pi / 3 + x) * u + math.sin(k * math.pi / 3 + x) * v) * w for k in range(6)]
        o = np.array((x, y, z))
        for k in range(6):
            a_, b_ = ring_[k], ring_[(k + 1) % 6]
            n_ = unit(a_ + b_)
            c = mix(base_ * 0.55, np.minimum(base_ * 1.12 + 40, 255), 0.5 + 0.5 * float(n_ @ unit((0.7, 0.5, -0.5))))
            low_, high = o, o + up * h * 0.72
            m["Altar"].add([low_ + a_ * 0.8, high + a_, high + b_, low_ + b_ * 0.8], [(0, 1, 2, 3)], c, flat=True)
            m["Altar"].add([high + a_, o + up * h, high + b_], [(0, 1, 2)], np.minimum(c * 1.15 + 26, 255), flat=True)
    # the roots: gold ropes that come round the heart's foot from behind and run down over the steps into the meadow. The two foremost
    # leave the heart at its sides and only then bend forward: nothing stands between the lens and the place where he lays his hand
    for i, (t, L, bend) in enumerate(((172, 48, 46), (8, 48, -46), (34, 46, 0), (90, 44, 0), (146, 46, 0))):
        u = np.linspace(0, 1, 13)[:, None]
        rad = 3.4 + (L - 3.4) * u ** 1.25
        turn = np.radians(t + bend * np.clip((rad - 17) / 30, 0, 1) ** 1.2)
        d = np.concatenate([np.cos(turn), 0 * turn, np.sin(turn)], 1)
        w = np.cross(d, (0, 1.0, 0))
        hgt = np.interp(rad[:, 0], [0, 5, 9, 15, 20.5, 24, 29, 34, L], [20, 17, 11.5, 6.6, 5.6, 3.4, 2.4, 0.8, -2.6])
        P = d * rad + w * 2.6 * np.sin(u * 7 + i * 1.3) * u + np.stack([0 * hgt, hgt, 0 * hgt], 1)
        for k in range(2):
            T_, N_, B_ = frames(P)
            th = u[:, 0] * 11 + k * math.pi
            rr = np.linspace(1.9, 0.75, 13)
            tube(m["Roots"], P + (np.cos(th)[:, None] * N_ + np.sin(th)[:, None] * B_) * (0.55 * rr)[:, None], rr * 0.8, 5, gold)
    return m


@F.model("Tree")
def TreeIslet():
    """a crumb of the island, 46 studs across, with a round tree of feather leaves: some float round the set for its depth.
    TintLeaf takes a group's colour. Origin: its ground."""
    vox = K.Model("TreeIslet", {"Grass": (104, 204, 84), "GrassL": (140, 224, 100), "Dirt": (150, 98, 70), "Rock": (150, 148, 178), "RockD": (112, 110, 146), "Wood": (206, 150, 84),
                                "TintLeaf": K.neutral()})
    g = only_seen(vox.grid(3.6, (-28.8, -43.2, -28.8), (28.8, 39.6, 28.8)), from_crumbs())
    X, Y, Z = g.X, g.Y, g.Z
    r, a = np.hypot(X, Z), np.arctan2(Z, X)
    n = K.noise(X / 11, Y / 11, Z / 11, 5)
    g.put("Rock", (r < np.interp(Y, [-42, -24, -9, 0], [2, 9, 17, 22]) * (0.75 + 0.5 * n)) & (Y < -3))
    g.put("RockD", np.floor((Y + 8 * n) / 9).astype(int) % 2 == 0, ["Rock"])
    g.put("Dirt", (r < 21 + 3 * n) & (Y < 0) & (Y > -6))
    g.put("Grass", (r < 23 + 3 * n) & (Y < 0) & (Y > -3))
    g.put("GrassL", (np.floor((X + 60) / 9).astype(int) + np.floor((Z + 60) / 9).astype(int)) % 2 == 0, ["Grass"])
    g.put("Wood", (abs(X + 3) < 2.9) & (abs(Z - 1) < 2.9) & (Y > 0) & (Y < 18))
    for x, y, z, q in ((-3, 24, 1, 12), (5, 20, -3, 8), (-11, 21, 3, 8), (-2, 31, 2, 8)):
        g.put("TintLeaf", g.ell((x, y, z), (q, q * 0.86, q)))
    g.cut(g.has("TintLeaf") & g.surface() & (n > 0.7))
    return vox


@F.model("Tree")
def TreeSea():
    """the cloud sea, 4800 studs across: heaps of cloud in steps of 34 round the island, and farther out, where the lens never comes
    near, plain ones in steps of 104, in nine fields: no part of the game is longer than 2048 studs. TintCloud takes the world's colour.
    Origin: the level between the heaps."""
    vox = K.Model("TreeSea", {"TintCloud" + n: K.neutral() for n in ("", *"123456789")}, ao=False)
    eyes = lens() - (0, -196, 0, 0, 0, 0, 0)
    rng = np.random.default_rng(12)
    g = vox.grid(34, (-748, -34, -748), (748, 170, 748))
    g.put("TintCloud", (np.hypot(g.X, g.Z) < 730) & (g.Y < 0))
    for i in range(64):
        t, r = i * 2.399963, 740 * math.sqrt((i + 0.5) / 64)  # a sunflower's seeds: everywhere, and nowhere in rows
        q = rng.uniform(82, 150)
        for k in range(3):  # each heap is a few bubbles
            x, z = r * math.cos(t) + rng.uniform(-0.6, 0.6) * q * (k > 0), r * math.sin(t) + rng.uniform(-0.6, 0.6) * q * (k > 0)
            e = q * (1 if k == 0 else rng.uniform(0.5, 0.75))
            g.put("TintCloud", g.ell((x, rng.uniform(-30, 0), z), (e, e * 0.78, e)) & (g.Y > -34))
    only_seen(g, eyes)
    g = vox.grid(104, (-2392, -114, -2392), (2392, 302, 2392))
    r = np.hypot(g.X, g.Z)
    n = K.noise(g.X / 390, 0.5, g.Z / 390, 3) * 0.7 + K.noise(g.X / 205, 0.5, g.Z / 205, 9) * 0.3 + 0.22 * np.clip((r - 1100) / 1200, 0, 1)
    far = (r > 660) & (g.Y < -10 + 104 * np.floor(np.clip((n - 0.4) * 6.5, 0, 3)))
    field = 3 * np.digitize(g.X, (-832, 832)) + np.digitize(g.Z, (-832, 832)) + 1
    for i in range(1, 10):
        g.put(f"TintCloud{i}", far & (field == i))
    only_seen(g, eyes)
    return vox


@F.model("Tree")
def TreeCloud():
    """a heap of cloud for the distance, 200 studs long. TintCloud takes the world's colour. Origin: its middle."""
    vox = K.Model("TreeCloud", {"TintCloud": K.neutral()}, ao=False)
    g = vox.grid(12, (-120, -48, -60), (120, 60, 60))
    for x, y, z, q in ((-4, 8, 0, 45), (-50, 3, 6, 31), (46, 4, -6, 37), (86, 0, 4, 22), (-86, 0, -4, 20), (18, 32, -6, 31), (-26, 24, -4, 27), (-22, -12, 10, 26), (34, -12, 10, 22)):
        g.put("TintCloud", g.ell((x, y, z), (q, q * 0.76, q * 0.84)))  # bubbles below as well: it is seen from under it
    return vox


# What floats round the island in the worlds of the wings' other looks, in the islets' place once a look has burst open: one crumb
# a world, about 55 studs across. Origin: its ground. They face the lens.
def from_crumbs():
    """the lens as a crumb sees it, from every place one stands at (SetsTree.luau's CRUMBS: x, y, z, size, turn). When the lens stands on
    the path and looks out over the clouds, the island hides them"""
    out, eyes = [], lens()[lens()[:, 5] < 0.3]
    for x, y, z, k, a in json.loads(re.search(r"local CRUMBS = (.+)", open(FILM, encoding="utf-8").read())[1].replace("{", "[").replace("}", "]")):
        back = np.array(((math.cos(a), 0, -math.sin(a)), (0, 1, 0), (math.sin(a), 0, math.cos(a))))
        out.append(np.concatenate([(eyes[:, :3] - (x, y, z)) @ back.T / k, eyes[:, 3:6] @ back.T, eyes[:, 6:]], 1))
    return np.concatenate(out)


def crumb(name, pal, wide=28.8, seed=5):
    vox = K.Model(name, pal)
    g = only_seen(vox.grid(3.6, (-wide, -43.2, -wide), (wide, 50.4, wide)), from_crumbs())
    r = np.hypot(g.X, g.Z)
    n = K.noise(g.X / 11, g.Y / 11, g.Z / 11, seed)
    return vox, g, r, n


def rock(g, r, n, wide=22, low=-43):
    """the hanging stone under a crumb, in two shades"""
    g.put("Rock", (r < np.interp(g.Y, [low, low * 0.55, low * 0.2, 0], [2, wide * 0.42, wide * 0.8, wide]) * (0.75 + 0.5 * n)) & (g.Y < 0))
    g.put("RockD", np.floor((g.Y + 8 * n) / 9).astype(int) % 2 == 0, ["Rock"])


@F.model("Tree")
def TreeCrumb2():
    """the rainbow's: an arch of five colours that stands with both feet in a cloud"""
    vox, g, r, n = crumb("TreeCrumb2", {"Cloud": (255, 250, 255), "CloudD": (226, 206, 246), "A": (255, 120, 170), "B": (255, 190, 90), "C": (255, 240, 130), "D": (130, 230, 170), "E": (130, 180, 255)})
    d = np.hypot(g.X, g.Y)
    for i, key in enumerate("EDCBA"):
        g.put(key, (d > 10.8 + 3.6 * i) & (d <= 14.4 + 3.6 * i) & (abs(g.Z) < 3.6) & (g.Y > -4))
    for x, y, z, q in ((-19, -5, 0, 10), (-9, -9, -4, 9), (19, -5, 0, 10), (9, -10, 3, 9), (0, -12, 0, 10)):
        g.put("Cloud", g.ell((x, y, z), (q, q * 0.72, q)))
    g.put("CloudD", (g.Y < -10), ["Cloud"])
    return vox


@F.model("Tree")
def TreeCrumb3():
    """the northern lights': five glass prisms on a rock of night, one hue each"""
    vox, g, r, n = crumb("TreeCrumb3", {"Rock": (84, 78, 150), "RockD": (58, 52, 116), "A": (255, 130, 210), "B": (120, 230, 255), "C": (255, 226, 120), "D": (170, 140, 255), "E": (130, 255, 200)})
    rock(g, r, n, 20)
    for key, x, z, h, w, tx, tz in (("D", 0, 2, 25, 6.4, 0, 0), ("A", -11, -3, 17, 5, 0, 16), ("B", 11, -2, 19, 5, 0, -14), ("C", -5, -11, 11, 4.4, -12, 8), ("E", 7, -12, 13, 4.4, -14, -10)):
        g.put(key, g.rbox((x, h - 6, z), (w, h, w), (tx, 45, tz), (0.42, 0.42)))
    return vox


@F.model("Tree")
def TreeCrumb4():
    """the storm's: a split crag of slate with the lightning still in it"""
    vox, g, r, n = crumb("TreeCrumb4", {"Rock": (124, 134, 178), "RockD": (90, 98, 142), "RockL": (166, 178, 220)})
    rock(g, r, n, 22)
    for x, z, h, w, tz in ((-9, 2, 25, 9, 7), (10, 1, 19, 8, -9), (0, 9, 15, 9, 0)):
        g.put("Rock", g.rbox((x, h - 5, z), (w, h, w * 0.8), (0, 14, tz), (0.35, 0.4)))
    g.put("RockD", np.floor((g.Y + g.X * 0.5 + 8 * n) / 11).astype(int) % 2 == 0, ["Rock"])
    g.put("RockL", g.top(), ["Rock", "RockD"])
    bolt = g.poly([(0, 46), (6, 46), (3, 28), (9, 28), (-4, -6), (0, 17), (-6, 17)], -11, -6)
    g.put("Glow", bolt)
    return vox


@F.model("Tree")
def TreeCrumb5():
    """the fire's: a small volcano of black glass, full to the brim, its lava running down and off the edge"""
    vox, g, r, n = crumb("TreeCrumb5", {"Rock": (92, 62, 74), "RockD": (58, 38, 52), "RockL": (128, 84, 88)})
    rock(g, r, n, 25)
    a = np.arctan2(g.Z, g.X)
    cone = np.interp(g.Y, [0, 14, 29, 33], [25, 16, 10, 9]) * (0.86 + 0.3 * n)
    g.put("Rock", (r < cone) & (g.Y >= 0) & (g.Y < 33))
    g.put("RockD", np.floor((g.Y + 9 * n) / 8).astype(int) % 2 == 0, ["Rock"])
    runs = np.zeros(g.n, bool)
    for t, low in ((-1.5, -30), (-0.5, -12), (-2.5, -18), (1.4, -14)):
        runs |= (abs((a - t - 0.16 * np.sin(g.Y / 6) + math.pi) % (2 * math.pi) - math.pi) * r < 3.4) & (g.Y > low)
    g.put("Glow", runs & g.surface(sides=True) & (r > 5))
    g.put("Glow", (r < 7.5) & (g.Y > 26) & (g.Y < 35))
    g.heat(np.ones(g.n, bool), np.clip((g.Y + 34) / 60, 0.35, 1))
    return vox


@F.model("Tree")
def TreeCrumb6():
    """the ice's: crystals through a cap of snow, and some that hang below it"""
    vox, g, r, n = crumb("TreeCrumb6", {"Rock": (126, 164, 214), "RockD": (94, 128, 186), "Snow": (246, 252, 255), "A": (120, 206, 255), "B": (176, 228, 255), "C": (92, 168, 246)})
    rock(g, r, n, 21, -30)
    g.put("Snow", (r < 23 + 3 * n) & (g.Y > -4) & (g.Y < 3.6 * (n > 0.5)))
    for key, x, z, h, w, tx, tz in (("A", 1, 3, 24, 6, 0, -4), ("B", -11, 0, 16, 4.8, 0, 20), ("C", 12, 1, 17, 4.8, 0, -18), ("B", 4, -11, 10, 4, -18, -6), ("C", -6, -10, 12, 4, -14, 10)):
        g.put(key, g.rbox((x, h - 6, z), (w, h, w), (tx, 45, tz), (0.42, 0.42)))
    for key, x, z, h in (("A", -8, -8, 13), ("B", 9, -6, 16), ("C", 1, 8, 12)):
        g.put(key, g.rbox((x, -20 - h * 0.4, z), (3.8, h, 3.8), (180, 20, 0), (0.12, 0.12)))
    return vox


@F.model("Tree")
def TreeCrumb7():
    """the galaxy's: a planet with bands of cloud and a ring of gold dust and stones"""
    vox, g, r, n = crumb("TreeCrumb7", {"A": (122, 74, 214), "B": (178, 112, 246), "C": (255, 160, 226), "D": (74, 44, 154), "Ring": (255, 214, 130), "RingD": (232, 146, 190)}, 36)
    x, y, z = g.loc((0, 4, 0), (20, 0, 18))
    d = np.sqrt(x * x + y * y + z * z)
    g.put("A", d < 19)
    for key, lo, hi in (("B", -2, 6), ("C", 6, 10), ("D", -12, -6)):
        g.put(key, (y + 5 * n > lo) & (y + 5 * n < hi), ["A"])
    q = np.hypot(x, z)
    g.put("Ring", (q > 24) & (q < 35) & (abs(y) < 1.9))
    g.put("RingD", (q > 27.5) & (q < 31), ["Ring"])
    return vox


@F.model("Tree")
def TreeCrumb8():
    """Olympus': what is left of a temple, on a cloud: two columns with their beam, a third one broken"""
    vox, g, r, n = crumb("TreeCrumb8", {"Cloud": (255, 248, 232), "CloudD": (240, 214, 184), "Marble": (250, 248, 252), "MarbleD": (214, 210, 232), "Gold": (246, 188, 58)})
    for x, y, z, q in ((-13, -10, 0, 14), (12, -9, 3, 14), (0, -14, -5, 15), (3, -9, 12, 12), (-20, -7, -6, 8)):
        g.put("Cloud", g.ell((x, y, z), (q, q * 0.7, q)))
    g.put("CloudD", (g.Y < -14), ["Cloud"])
    g.put("Marble", g.box((-22, -3, -11), (22, 3.6, 14)))
    for x, z, top in ((-14, 5, 36), (14, 5, 36), (0, -5, 18)):
        g.put("Marble", g.cyl((x, top / 2, z), 4.6, top / 2))
        g.put("MarbleD", (abs(g.X - x) < 1.9), ["Marble"]) if z < 0 else None
        g.put("Gold", g.box((x - 5.5, 3.6, z - 5.5), (x + 5.5, 7.2, z + 5.5)))
        if top > 30:
            g.put("Gold", g.box((x - 5.5, top - 3.6, z - 5.5), (x + 5.5, top, z + 5.5)))
    g.put("Marble", g.box((-21, 36, 0), (21, 43, 10)))
    g.put("Gold", g.box((-21, 43, 0), (21, 46.8, 10)))
    return vox


if __name__ == "__main__":
    F.main()
