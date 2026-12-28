"""_smooth: takes the cracks out of a head that was laid from blocks. One step after the build, for every creature the same, no handwork:
    1. all skin blocks of a part become one distance field; what is narrow and deep is filled (grow by R, shrink by R), what is thinner than an edge goes (a soft blur of the field)
    2. the field becomes one closed body again, reduced to few broad faces: quadric collapse keeps the large planes and lets the small steps go
    3. colour by place: one run from light above to dark below; soft normals and soft colour over the broken edges, hard ones where two planes really meet
Teeth, claws, nose, gums, eyes, glow and gear are not touched. Needs pyopenvdb, which Blender brings along."""
import numpy as np

import _blocks as K
from _blocks import A, F, X

H, R, BLUR = .030, .10, 1.25                                # a cell of the field, the radius that is filled, the blur in cells
SOFT = 40                                                   # degrees: a flatter edge than this is shaded round


def field(blocks, lo, shape, far):
    """distance to the nearest of the turned blocks, negative inside, `far` where nothing is near"""
    d = np.full(shape, far, np.float32)
    for q in blocks:
        c, Rm, h, e = q["c"], q["R"], q["h"], min(q["bev"], .3 * q["h"].min())
        reach = np.abs(Rm) @ h + far
        a = np.maximum(((c - reach - lo) / H).astype(int), 0)
        z = np.minimum(((c + reach - lo) / H).astype(int) + 2, shape)
        g = np.stack(np.meshgrid(*[lo[i] + np.arange(a[i], z[i]) * H for i in range(3)], indexing="ij"), -1) - c
        p = np.abs(g @ Rm) - (h - e)
        s = np.linalg.norm(np.maximum(p, 0), axis=-1) + np.minimum(p.max(-1), 0) - e
        w = d[a[0]:z[0], a[1]:z[1], a[2]:z[2]]
        np.minimum(w, s, out=w)
    return d


def ball(d, r, pick):
    """the largest (np.maximum) or smallest value of the field in a ball of radius r round every cell"""
    n = int(r / H) + 1
    out = d.copy()
    pad = np.pad(d, n, mode="edge")
    X_, Y_, Z_ = d.shape
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            for k in range(-n, n + 1):
                l = np.sqrt(i * i + j * j + k * k) * H
                if 0 < l <= r + .5 * H:                     # on the rim of the ball the value is taken back to the exact radius
                    w = pad[n + i:n + i + X_, n + j:n + j + Y_, n + k:n + k + Z_]
                    pick(out, w if l <= r else w + (r - l if pick is np.maximum else l - r), out=out)
    return out


def blur(d, s):
    n = int(3 * s) + 1
    w = np.exp(-.5 * (np.arange(-n, n + 1) / s) ** 2)
    w /= w.sum()
    for ax in range(3):
        d = np.moveaxis(d, ax, 0)
        p = np.pad(d, ((n, n), (0, 0), (0, 0)), mode="edge")
        d = np.moveaxis(sum(w[i] * p[i:i + d.shape[0]] for i in range(2 * n + 1)), 0, ax)
    return d


def surface(d, lo, tris, planar=6.0):
    """the zero surface of a field -> (corners, triangles) with at most `tris` triangles"""
    import bmesh
    import bpy
    import pyopenvdb as vdb
    g = vdb.FloatGrid(float(d.max()))
    g.copyFromArray(np.ascontiguousarray(d, np.float32))
    p, t, q = g.convertToPolygons(isovalue=0.0, adaptivity=0.0)
    p = p * H + lo
    me = bpy.data.meshes.new("smooth")
    me.from_pydata(p.tolist(), [], q.tolist() + t.tolist())
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=H * .05)
    seen, best = set(), []                                  # only the largest shell: crumbs and hollows go
    for f in bm.faces:
        if f in seen:
            continue
        shell, todo = [], [f]
        seen.add(f)
        while todo:
            x = todo.pop()
            shell.append(x)
            for e in x.edges:
                for y in e.link_faces:
                    if y not in seen:
                        seen.add(y)
                        todo.append(y)
        best.append(shell)
    big = max(len(s) for s in best)
    bmesh.ops.delete(bm, geom=[f for s in best if len(s) < .15 * big for f in s], context="FACES")
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(f.calc_center_median().dot(f.normal) * f.calc_area() for f in bm.faces) < 0 and bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    n = len(bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("smooth", me)
    bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new("d", "DECIMATE")
    m.ratio, m.use_collapse_triangulate = min(1, tris / n), True
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    v = A([tuple(x.co) for x in e.vertices])
    f = A([tuple(x.vertices) for x in e.polygons if len(x.vertices) == 3], int)
    bpy.data.objects.remove(o)
    bpy.data.meshes.remove(me)
    print("SMOOTH cells", d.shape, "faces", n, "->", len(f))
    return v, f


def skin(q):
    return len(q["tone"]) == 5 and not q["ghost"]


def smooth(b, clay, part, tris, groups=(skin,), grey=False, colour=None):
    """joins the skin of a part: groups = which blocks make one body each, tris = triangles for all of it"""
    mine = [q for q in clay.all if q["part"] == part]
    for which in groups:
        own = [q for q in mine if which(q)]
        far = R + 4 * H
        lo = np.min([q["c"] - np.abs(q["R"]) @ q["h"] for q in own], 0) - far
        hi = np.max([q["c"] + np.abs(q["R"]) @ q["h"] for q in own], 0) + far
        d = field(own, lo, tuple(((hi - lo) / H).astype(int) + 1), far)
        d = ball(d - R, R, np.maximum)
        v, f = surface(blur(d, BLUR), lo, tris)
        z0, z1 = np.percentile(v[:, 2], (4, 96))
        fur = own[0]["tone"]
        cols = []
        for t in f:
            c = v[t]
            n = F.normal(c)
            s = -.62 + 1.12 * np.clip((c[:, 2].mean() - z0) / (z1 - z0), 0, 1) + .22 * n[2]
            cols.append(A((172, 172, 176.0)) if grey else F.ramp(list(zip((-1.2, -.6, 0, 1), fur[3::-1])), float(np.clip(s, -1.2, 1))))
        b.put(part, F.Skin([v[t].view(X.Kept) for t in f], cols), studs=False)
        for q in own:
            q["ghost"] = True


def soften(path, parts):
    """soft normals and soft colours in the finished file: every corner takes the mean of the faces round it that are turned by less than SOFT, weighted by their size"""
    import relight as RL
    j, blob = RL.read(path)
    for m in j["meshes"]:
        name = m["name"].replace("Grey_", "")
        if name not in parts:
            continue
        for q in m["primitives"]:
            at = q["attributes"]
            v, c, f = (RL.get(j, blob, i) for i in (at["POSITION"], at["COLOR_0"], q["indices"]))
            uv = RL.get(j, blob, at["TEXCOORD_0"]) if "TEXCOORD_0" in at else None
            f = f.astype(int).reshape(-1, 3)
            n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
            size = np.linalg.norm(n, axis=1)
            unit = n / np.maximum(size, 1e-12)[:, None]
            _, spot = np.unique(np.round(v / 2e-4).astype(int), axis=0, return_inverse=True)
            spot = spot.reshape(-1)[f]
            round_ = {}
            for i, t in enumerate(spot):
                for k in range(3):
                    round_.setdefault(t[k], []).append((i, k))
            V, N, C, U = [], [], [], []
            lim = np.cos(np.radians(SOFT))
            for i, t in enumerate(spot):
                for k in range(3):
                    near = [(g, w) for g, w in round_[t[k]] if unit[g] @ unit[i] > lim]
                    s = A([size[g] for g, _ in near])
                    nn = (A([unit[g] for g, _ in near]) * s[:, None]).sum(0)
                    cc = A([c[f[g, w]] for g, w in near])
                    ok = np.abs(cc - c[f[i, k]]).max(1) < .22
                    V.append(v[f[i, k]])
                    N.append(nn / max(np.linalg.norm(nn), 1e-9))
                    C.append((cc[ok] * s[ok, None]).sum(0) / s[ok].sum())
                    if uv is not None:
                        U.append(uv[f[i, k]])
            at["POSITION"], at["NORMAL"], at["COLOR_0"] = RL.put(j, blob, A(V), 5126, "VEC3", 34962), RL.put(j, blob, A(N), 5126, "VEC3", 34962), RL.put(j, blob, A(C)[:, :3], 5126, "VEC3", 34962)
            if uv is not None:
                at["TEXCOORD_0"] = RL.put(j, blob, A(U), 5126, "VEC2", 34962)
            q["indices"] = RL.put(j, blob, np.arange(len(V)).reshape(-1, 1), 5125, "SCALAR", 34963)
    RL.write(path, j, RL.pack(j, blob))
