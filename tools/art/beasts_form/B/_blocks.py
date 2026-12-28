"""_blocks: version B of the form brief (28 December): an animal modelled from free, turned blocks of many sizes, only its accessories are finely cut.
Clay    the blocks: add(part, middle, half sizes, turn in degrees about x, y, z, three tones, twin=True for the other side); put() gives them to the creature and
        leaves out every face that lies wholly inside other blocks of the same part
Frame   a place of its own for a head, an eye, an ear: what is added through it turns with it
run()   takes parts, hinges, effect places and the box from the carved builder, empties the parts and lets the creature's own file fill them
    python tools/art/turn.py tools/art/beasts_form/B/<Id>.py [grey]        grey = only the blocks, in one grey, without eyes and gear -> scratch model and picture"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [ART, os.path.join(ART, "beasts"), os.path.join(ART, "beasts_mix")]
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

import beast_facets as F  # noqa: E402
import beast_mix as BM  # noqa: E402
import studlib as S  # noqa: E402
import _fine as X  # noqa: E402

A = np.array


def turn(rot):
    """about x first, then y, then z. x > 0: the back end goes up; y > 0: the L side goes down; z > 0: the front end goes to the L side"""
    a, b, c = np.radians(rot)
    rx = A([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    ry = A([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    rz = A([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return rz @ ry @ rx


def other(part):
    """the part of the other side"""
    for a, b in (("FL", "FR"), ("HL", "HR"), ("WingL", "WingR"), ("EarL", "EarR")):
        if a in part:
            return part.replace(a, b)
    return part


FLIP = np.diag((-1.0, 1, 1))


class Clay:
    def __init__(self):
        self.all = []

    def add(self, part, c, h, rot=(0, 0, 0), tone=None, twin=False, bev=.022, R=None, shift=(0, 0, 0), ghost=False):
        """ghost = it is there for what lies on it (a cloth), but nobody can see it and it is not built. shift = how far the twin stands off the mirrored place (a walking animal is not the same on both sides)"""
        R = turn(rot) if R is None else R
        k = len(self.all)
        c, h = A(c, float), A(h, float) * (1 + .004 * math.sin(k * 7.3)) + .0016 * (k % 5)        # no two faces in one plane
        self.all.append(dict(part=part, c=c, R=R, h=h, tone=tone, bev=self.edge(bev, h), k=k, ghost=ghost))
        if twin:
            self.all.append(dict(part=other(part), c=FLIP @ c + A(shift, float) + (.0011, 0, .0007), R=FLIP @ R @ FLIP, h=h * 1.001, tone=tone, bev=self.edge(bev, h), k=k, ghost=ghost))

    def hair(self, part, p, out, flow, wide, long, tone, lift=9, thick=.05, twin=True):
        """one bar of hair: rooted at p on a surface that looks along `out`, it lies along `flow`, its end a little off the skin"""
        o = X.unit(out)
        d = X.unit(A(flow, float) - o * (A(flow, float) @ o))
        a = math.radians(lift)
        d, o = d * math.cos(a) + o * math.sin(a), o * math.cos(a) - d * math.sin(a)
        self.add(part, A(p, float) + d * long * .42, (wide / 2, long / 2, thick), tone=tone, twin=twin, bev=0, R=np.stack([np.cross(d, o), d, o], 1))

    def coat(self, part, p, out, flow, cols, rows, wide, long, tones, lift=11, thick=.04, step=.60, twin=True):
        """a bunch of hair: rows of bars that all lie one way, each row over the roots of the next like shingles, every second row half a bar to the side.
        p = the middle of the first row, out = away from the skin, flow = the way the hair grows, tones = from the first row to the last. The roots lie in the skin"""
        o = X.unit(out)
        d = X.unit(A(flow, float) - o * (A(flow, float) @ o))
        s = np.cross(d, o)
        for r in range(rows):
            for c in range(cols - r % 2):
                k = r * 5 + c * 3
                q = A(p, float) - o * thick * 1.7 + d * long * step * r + s * wide * 1.06 * (c - (cols - 1 - r % 2) / 2) + d * long * .10 * math.sin(k * 2.1)
                self.hair(part, q, o, d, wide * (1 - .10 * (k % 3 == 1)), long * (1 + .26 * math.sin(k * 1.7 + 1)), tones[min(r + (k % 3 == 2), len(tones) - 1)], lift, thick, twin)

    def ring(self, part, c, rx, rz, long, tones, tilt=0, thick=.17, n=10, bev=.022, under=()):
        """a barrel hoop of n turned blocks round a line that runs along the body: rx, rz = how wide and high its outside is, long = half its length,
        tones = from the block on top round to the one below, under = which of them, counted from the top, lie under something else"""
        T = turn((tilt, 0, 0))
        for k in range(n // 2 + 1):
            a = 2 * math.pi * k / n
            o = X.unit((math.sin(a) / rx, 0, math.cos(a) / rz))
            p = A((math.sin(a) * rx, 0, math.cos(a) * rz)) - o * thick
            w = math.pi / n * math.hypot(rx * math.cos(a), rz * math.sin(a)) * 1.03
            R = np.stack([A((o[2], 0, -o[0])), A((0, 1.0, 0)), o], 1)
            self.add(part, A(c, float) + T @ p, (w, long, thick), tone=tones[min(k, len(tones) - 1)], twin=0 < k < n / 2, bev=bev if k < n / 2 - 1 else 0, R=T @ R, ghost=k in under)

    def hit(self, part, p, way):
        """where a line that comes from outside against `way` through p meets the blocks of a part"""
        mine = [q for q in self.all if q["part"] == part]
        w = X.unit(way)
        for t in np.arange(6, -6, -.01):
            q = A(p, float) + w * t
            if any((np.abs((q - m["c"]) @ m["R"]) < m["h"]).all() for m in mine):
                return q
        return A(p, float)

    def edges(self, part, y0, y1):
        """(x, z) of points on the blocks of a part between two places along the body"""
        got = []
        for m in self.all:
            if m["part"] == part:
                k = A([(x, y, z) for x in (-1, 1) for y in np.linspace(-1, 1, 9) for z in (-1, 1)], float) * m["h"]
                w = k @ m["R"].T + m["c"]
                got += [(q[0], q[2]) for q in w if y0 < q[1] < y1]
        return got

    @staticmethod
    def edge(bev, h):
        """broken edges only where a block is large enough to show them, the broader the larger it is; bev above .03 = a soft block (lips, rump)"""
        if bev > .03:
            return min(bev, .48 * h.min())
        return min(max(bev, .10 * h.min()), .045) if bev and h.min() > .070 and np.sort(h)[1] > .125 else 0

    def polys(self, q):
        """the faces of one block: [(corners, how much lighter)]"""
        h, b, out = q["h"], q["bev"], []
        s3 = [A(s, float) for s in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
        for n in s3:
            a = int(np.argmax(np.abs(n)))
            u, v = [i for i in range(3) if i != a]
            pts = []
            for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                p = n * h
                p[u], p[v] = su * (h[u] - b), sv * (h[v] - b)
                pts.append(p)
            out.append((A(pts), n, 0))
        if b > .004:
            for a in range(3):                              # the twelve edges
                u, v = [i for i in range(3) if i != a]
                for su in (-1, 1):
                    for sv in (-1, 1):
                        pts = []
                        for sa, (hu, hv) in ((-1, (h[u], h[v] - b)), (1, (h[u], h[v] - b)), (1, (h[u] - b, h[v])), (-1, (h[u] - b, h[v]))):
                            p = np.zeros(3)
                            p[a], p[u], p[v] = sa * (h[a] - b), su * hu, sv * hv
                            pts.append(p)
                        n = np.zeros(3)
                        n[u], n[v] = su, sv
                        out.append((A(pts), n / math.sqrt(2), 1))
            for sx in (-1, 1):                              # the eight corners
                for sy in (-1, 1):
                    for sz in (-1, 1):
                        s = A((sx, sy, sz), float)
                        out.append((A([s * (h - b * A(e)) for e in ((0, 1, 1), (1, 0, 1), (1, 1, 0))]), s / math.sqrt(3), 1))
        got, turned = [], np.linalg.det(q["R"]) < 0
        for p, n, edge in out:
            if (np.cross(p[1] - p[0], p[2] - p[0]) @ n < 0) != turned:
                p = p[::-1]
            got.append((p @ q["R"].T + q["c"], q["R"] @ n, edge))
        return got

    def put(self, b, grey=None):
        """-> triangles per part"""
        count = {}
        for part in {q["part"] for q in self.all}:
            mine = [q for q in self.all if q["part"] == part and not q["ghost"]]
            C, H, Rs = A([q["c"] for q in mine]), A([q["h"] - .35 * q["bev"] for q in mine]), A([q["R"] for q in mine])
            reach = np.linalg.norm(H, axis=1)
            polys, cols = [], []
            for i, q in enumerate(mine):
                near = [j for j in range(len(mine)) if j != i and np.linalg.norm(C[j] - C[i]) < reach[i] + reach[j]]
                for p, n, edge in self.polys(q):
                    if near:
                        if len(p) == 4:
                            m = 2 if edge else 7
                            t = np.linspace(.02, .98, 7)
                            w = np.linspace(.05, .95, m)
                            pts = A([p[0] * (1 - s) * (1 - r) + p[1] * s * (1 - r) + p[2] * s * r + p[3] * (1 - s) * r for s in t for r in w])
                        else:
                            pts = np.vstack([p, p.mean(0)])
                        pts = pts + n * .003
                        loc = np.einsum("nij,pni->pnj", Rs[near], pts[:, None] - C[near][None])
                        if (np.abs(loc) < H[near][None]).all(2).any(1).all():
                            continue
                    polys.append(p.view(X.Kept))
                    cols.append(self.colour(q, n, edge) if grey is None else A(grey, float))
            b.put(part, F.Skin(polys, cols), studs=False)
            count[part] = sum(len(p) - 2 for p in polys)
        return count

    @staticmethod
    def colour(q, n, edge):
        """light on top, the tone itself on the sides, dark below; every block a hair of its own"""
        top, mid, low = (A(c, float) for c in q["tone"])
        z = n[2]
        c = mid + (top - mid) * min(1, max(0, z) * 1.25) if z >= 0 else mid + (low - mid) * min(1, -z * 1.25)
        c = c * (1 + .035 * math.sin(q["k"] * 12.9898))
        return np.clip(X.lighter(c, .10) if edge else c, 0, 255)


class Frame:
    def __init__(self, clay, part, o, rot=(0, 0, 0), R=None, twin=False, tone=None):
        self.tone = tone
        self.clay, self.part, self.o, self.R, self.twin = clay, part, A(o, float), turn(rot) if R is None else R, twin

    def at(self, p):
        return self.R @ A(p, float) + self.o

    def add(self, c, h, rot=(0, 0, 0), tone=None, twin=None, part=None, bev=.022):
        self.clay.add(part or self.part, self.at(c), h, tone=tone or self.tone, twin=self.twin if twin is None else twin, bev=bev, R=self.R @ turn(rot))


def drape(pts, y0, y1, low, peak, thick, inner, border=None, rim=.13):
    """a cloth that lies over a back from flank to flank, closed on all sides: pts = (x, z) of what it lies on, low = the height of its lower edge in front and behind,
    peak = in its middle"""
    over = []
    for q in sorted({(round(x, 3), round(z, 3)) for x, z in pts if z > low - .3}):
        while len(over) > 1 and (over[-1][0] - over[-2][0]) * (q[1] - over[-2][1]) - (over[-1][1] - over[-2][1]) * (q[0] - over[-2][0]) >= 0:
            over.pop()
        over.append(q)
    side = max(x for x, _ in over) + .03
    over = [q for i, q in enumerate(over) if i in (0, len(over) - 1) or all(math.hypot(q[0] - w[0], q[1] - w[1]) > .10 for w in over[:i])]
    line = [(-side, None), (-side, rim)] + [(x, z + .03) for x, z in over if abs(x) < side - .05 or z > low + .4] + [(side, rim), (side, None)]
    high = max(z for x, z in pts if x > side - .16) + .03   # where the flank ends and the back begins to round
    if abs(line[2][0]) < side - .06:
        line[2:2], line[-2:-2] = [(-side, high)], [(side, high)]
    else:
        line[2], line[-3] = (-side, line[2][1]), (side, line[-3][1])
    ys = [y0, y0 + rim, (y0 + y1) / 2, y1 - rim, y1]
    edge = [low, low - (low - peak) * 2 * rim / (y1 - y0), peak, low - (low - peak) * 2 * rim / (y1 - y0), low]
    way = [A((-1.0, 0)), A((-1.0, 0))]
    flat = A([(x, 0 if z is None or z == rim else z) for x, z in line])
    for i in range(2, len(line) - 2):
        a, c = (X.unit(A((-(q[1] - p[1]), q[0] - p[0]))) for p, q in (((flat[i - 1][0], peak) if i == 2 else flat[i - 1], flat[i]), (flat[i], (flat[i + 1][0], peak) if i == len(line) - 3 else flat[i + 1])))
        way.append(X.unit(a + c) / max(.6, X.unit(a + c) @ a))
    way += [A((1.0, 0)), A((1.0, 0))]
    at = lambda r, k, t: A((line[k][0] + way[k][0] * t, ys[r], (edge[r] if line[k][1] is None else edge[r] + rim if line[k][1] == rim else line[k][1]) + way[k][1] * t))      # noqa: E731
    m, n, q, col = len(ys), len(line), [], []
    for r in range(m - 1):
        for k in range(n - 1):
            gold = border is not None and (r in (0, m - 2) or k in (0, n - 2))
            q += [[at(r, k, thick), at(r + 1, k, thick), at(r + 1, k + 1, thick), at(r, k + 1, thick)], [at(r, k, 0), at(r, k + 1, 0), at(r + 1, k + 1, 0), at(r + 1, k, 0)]]
            col += [border if gold else inner] * 2
    ring = [(0, k) for k in range(n)] + [(r, n - 1) for r in range(1, m)] + [(m - 1, k) for k in range(n - 2, -1, -1)] + [(r, 0) for r in range(m - 2, 0, -1)]
    for a, c in zip(ring, ring[1:] + ring[:1]):
        q.append([at(*a, thick), at(*c, thick), at(*c, 0), at(*a, 0)])
        col.append(border if border is not None else inner)
    if sum(np.dot(p[0], np.cross(p[i], p[i + 1])) for p in q for i in (1, 2)) < 0:
        q = [p[::-1] for p in q]
    return F.Skin([A(p).view(X.Kept) for p in q], [A(c, float) for c in col]), side


def blade(o, way, up, long, wide, cols, thick=.05, cuts=((0, .75), (.6, 1.0), (1, .5))):
    """a small cut feather, for things that are made and not grown"""
    d = X.unit(way)
    u = X.unit(A(up, float) - d * (A(up, float) @ d))
    s = np.cross(d, u)
    return X.rings([[A(o, float) + d * long * t + s * x * wide * k + u * y * thick for x, y in ((1, -.4), (.86, .85), (-.86, .85), (-1, -.4))] for t, k in cuts], cols)


def leaf(at, out, way, long, wide, thick, cols, cuts=((0, .55), (.42, 1.0), (1, .06))):
    """a leaf or a plate of metal with a ridge along its middle, one half light, the other half darker: cols = under it, the darker half, the light half"""
    d = X.unit(way)
    o = X.unit(A(out, float) - d * (A(out, float) @ d))
    s = np.cross(d, o)
    q = X.rings([[A(at, float) + d * long * t + s * x * wide * k + o * y * thick for x, y in ((-1, 0), (0, -.6), (1, 0), (0, .35 + .65 * k))] for t, k in cuts], [cols[1]])
    q.c = [A(cols[0] if n @ o < .05 else cols[2] if n @ s > 0 else cols[1], float) for n in (F.normal(p) for p in q.q)]
    return q


def stone(at, out, r, light, cols, n=8):
    """a round stone in a ring of metal, in one piece -> Skin"""
    o = X.unit(out)
    x = X.unit(np.cross((0, 0, 1.0), o))
    y = np.cross(o, x)
    return X.rings([X.ring_of(n, A(at, float) + o * z * r, x, y, r * k) for k, z in ((1.30, -.6), (1.36, .12), (1.12, .34), (.98, .20), (.62, .52))],
                   [cols[0], cols[2], cols[1], light])


def empty(p, hard=False):
    keep = [i for i, u in enumerate(p.uvs) if hard and not u]
    for k in ("faces", "cols", "uvs"):
        setattr(p, k, [getattr(p, k)[i] for i in keep])
    if not hard:
        p.verts, p.seen = [], {}


def shots(pid, folder, looks, grey=False):
    """pictures of a finished model: looks = (yaw, elevation) for the whole of it, or (part, width, elevation, yaw) for a close one"""
    import bpy
    F.OUT = folder
    F.stage()
    root, obs, d = F.load(pid)
    if grey:                                                # a second, soft light from the other side: the form has to be judged on both flanks
        sun = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "SUN"))
        sun.data.energy, sun.data.use_shadow = 1.7, False
        sun.rotation_euler = Vector((-.80, .45, -.55)).to_track_quat("-Z", "Y").to_euler()
        bpy.context.scene.collection.objects.link(sun)
    bpy.context.view_layer.update()
    got = []
    for v in looks:
        if isinstance(v[0], str):
            p = np.vstack([A([tuple(o.matrix_world @ x.co) for x in o.data.vertices]) for o in obs if o.name.split(".")[0] == v[0]])
            F.camera(tuple((p.min(0) + p.max(0)) / 2 + A(v[4] if len(v) > 4 else (0, 0, 0))), v[1], v[2], v[3], 800, 720)
            got.append(F.shoot())
        else:
            got.append(F.fit(obs, v[1], v[0], 800, 720))
    return got


def sheet(pics, path):
    while len(pics) % 2:
        pics.append(np.zeros_like(pics[0]))
    F.save(np.vstack([np.hstack(pics[i:i + 2]) for i in range(0, len(pics), 2)][::-1]), path)


def run(pid, own):
    """own = the module of the creature: prepare(b), sculpt(clay, b), gear(b, clay)"""
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    grey = "grey" in args
    scratch = next((a[4:] for a in args if a.startswith("out=")), None)
    carved, out = F.OUT, os.path.join(F.ROOT, "assets", "models", "BeastsForm", "B")
    F.OUT = scratch if grey else out
    os.makedirs(F.OUT, exist_ok=True)
    S.new_scene()
    b = BM.load(os.path.join(ART, "beasts", pid + ".py"), pid).build()
    parts = b.pet.parts
    v = np.vstack([A([tuple(q) for q in p.verts]) for p in parts.values() if p.kind != "lid" and p.verts])
    low, top = v.min(0), v.max(0)
    for p in parts.values():
        if p.kind == "part" and p.pivot is None and p.verts:
            w = A([tuple(q) for q in p.verts])
            p.pivot = Vector((w.min(0) + w.max(0)) / 2)
    clay = Clay()
    own.prepare(b, clay)
    if grey:                                                # nothing but the animal
        for n, p in parts.items():
            if p.kind != "lid":
                empty(p)
    X.LEAN[0] = 2
    if not grey:
        X.eyes(b, own.EYE, own.PUPIL, own.FIERCE)
    X.LEAN[0] = 0
    own.sculpt(b, clay)
    if grey:
        for p in parts.values():
            if p.kind in ("glow", "face"):
                empty(p)
    n = clay.put(b, (172, 172, 176) if grey else None)
    print("BLOCKS", len(clay.all), "triangles", sum(n.values()), n)
    if not grey:
        own.gear(b, clay)
    w = np.vstack([A([tuple(p.verts[i]) for f in p.faces for i in f]) for p in parts.values() if p.kind != "lid" and p.faces])
    print("BOX carved", low.round(2), top.round(2), "mine", w.min(0).round(2), w.max(0).round(2))
    if not grey:
        BM.boxed(b, low, top)
    d = b.finish(grow=1.03, k=own.SHADE)
    print("SUM", d["tris"])
    if not grey:
        path, twin = os.path.join(F.OUT, pid + ".json"), json.load(open(os.path.join(carved, pid + ".json")))
        d.update({k: twin[k] for k in ("seat_y", "seat_ahead") if k in twin})
        json.dump(d, open(path, "w"), indent=1)
    return clay
