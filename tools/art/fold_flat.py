"""Draws a folding wing in its OPEN pose instead of the half folded one (used by fold_aerojets.py, fold_cyber.py and fold_tide.py; the builder is fold_wings.py).
The outline that counts is the open one, so a pair can be drawn where it is judged. Every corner is then moved to the place it must have in the drawn pose, so that
the game's own bones bring it back to exactly the point where it was drawn. Shades are worked out in the open pose too.
Make all bones first, then draw. W.loc(bone, s, t, h) = the point s studs along a bone, t toward the front edge, h toward the camera; W.S = the open bones.
coil() makes a chain that rolls up out of the plane, which Skel.bone() alone cannot draw."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fold_wings as fw  # noqa: E402
from fold_wings import *  # noqa: E402,F403
from fold_wings import along_chain, mix, v3, at, mixc, smooth, rad, lathe, ww, vw, Geo, WHITE  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

fw.PAIRS.clear()


def turned(l, t, z):
    """a bone's own turn, in the driver's order: lift, twist, turn (degrees)"""
    return Matrix.Rotation(rad(z), 4, "Z") @ Matrix.Rotation(rad(l), 4, "X") @ Matrix.Rotation(rad(t), 4, "Y")


def frame(head, tail):
    """a bone as the builder lays it: Y along it, Z as near to the camera as it can be"""
    y = (tail - head).normalized()
    z = (Vector((0, 0, 1)) - y * y.z).normalized()
    return Matrix.Translation(head) @ Matrix((y.cross(z), y, z)).transposed().to_4x4()


def opened(skel):
    """{bone: its place in the open wing}, before the shoulder turns it"""
    S, D = {}, {b["Name"]: frame(b["Head"], b["Tail"]) for b in skel.list}
    for b in skel.list:
        up, d = b["Parent"], D[b["Name"]]
        S[b["Name"]] = (S[up] @ D[up].inverted() @ d if up else d) @ turned(*b["Spread"])
    return S, D


def coil(K, parent, links, name=None):
    """a chain that rolls up toward the camera: links = (name, joint, angle in the plane, length, roll drawn, roll tucked[, order[, turn tucked]]); the angle is the open one"""
    up = K.by.get(parent)
    at_ = up["Tail"] if up else next(w for w in K.wings if w["Id"] == parent)["At"]
    F = [Matrix(), Matrix(), Matrix()]                       # open, drawn, tucked: the frames without the builder's own choice of roll
    own, a0, last = Matrix(), None, parent
    for i, (n, ch, a, l, rd, rt, *more) in enumerate(links):
        z = a - 90 if a0 is None else a - a0                 # (Y runs along a bone: "straight out" is a quarter turn to the right)
        F = [f @ turned(r, 0, z + e) for f, r, e in zip(F, (0, rd, rt), (0, 0, more[1] if len(more) > 1 else 0))]
        b = K.bone(n, last, ch, (a, a, a), l, None, order=more[0] if more else 0.5)
        b["Head"] = at_.copy()
        b["Tail"] = at_ + F[1].to_3x3() @ Vector((0, l, 0))
        d = frame(b["Head"], b["Tail"]).to_3x3()
        mine = F[1].to_3x3().inverted() @ d                  # the builder's roll round the bone
        rest = own.to_3x3().inverted() @ d if i else d
        for key, k in (("Spread", 0), ("Tuck", 2)):
            W1 = F[k].to_3x3() @ mine
            rel = (keep[k].inverted() @ W1) if i else W1
            e = (rest.inverted() @ rel).to_euler("YXZ")
            b[key] = [math.degrees(e.x), math.degrees(e.y), math.degrees(e.z)]
        keep = [f.to_3x3() @ mine for f in F]
        own, a0, last, at_ = d.to_4x4(), a, n, b["Tail"]
    chain = [K.by[q[0]] for q in links if q[1] == "Fan"]
    for i, b in enumerate(chain):
        b["Link"], b["Links"] = i + 1, len(chain)


class Flat(fw.Skin):
    S = None

    def ready(self):
        self.S, D = opened(self.skel)
        self.M = {n: s @ D[n].inverted() for n, s in self.S.items()}
        self.M["0_1"] = Matrix()
        self.links_ = {b["Name"]: dict(Name=b["Name"], Head=self.S[b["Name"]].translation.copy(), Tail=self.S[b["Name"]] @ Vector((0, b["Len"], 0))) for b in self.skel.list}
        self.known = {}

    def loc(self, name, s, t=0.0, h=0.0):
        if not self.S:
            self.ready()
        return self.S[name] @ Vector((-t, s, h))

    def way(self, name, s, t=0.0, h=0.0):
        """a direction in a bone's own axes"""
        return self.loc(name, s, t, h) - self.loc(name, 0)

    def links(self, name):
        if not self.S:
            self.ready()
        return [q for n, q in self.links_.items() if n == name or n.rsplit("_", 1)[0] == name]

    def chain(self, name, soft=0.35):
        ls = self.links(name)
        self.bind = lambda q: along_chain(ls, q, soft)

    def home(self, q, w):
        """where a corner of the open wing lies in the drawn one"""
        key = tuple(sorted(w.items()))
        if key not in self.known:
            A = Matrix(((0,) * 4,) * 4)
            for b, x in w.items():
                A += self.M[b] * x
            self.known[key] = A.inverted()
        return self.known[key] @ v3(q)

    def put(self, seg, vs, fs, cols, *a, tie=None, **kw):
        if not self.S:
            self.ready()
        cls = a[1] if len(a) > 1 else kw.get("cls", False)
        g = self.geo("Body", cls)
        n0, ws = len(g.v), tie or [self.bind(v3(q)) for q in vs]
        super().put(seg, vs, fs, cols, *a, tie=ws, **kw)
        for i, (q, w) in enumerate(zip(vs, ws)):
            g.v[n0 + i] = self.pose(self.home(q, w))

    # pieces that hang on several bones ---------------------------------------------------------
    def cord(self, pts, ties, r, col, h=None, sec=ww.BOX, **kw):
        """a tube with its own tie at every point of its path"""
        m = sec if isinstance(sec, int) else len(sec)
        self.tube(0, pts, r, col, h, sec, sm=kw.pop("sm", False), tie=[t for t in ties for _ in range(m)] + [ties[k] for k in (0, -1) for _ in range(m)], **kw)

    def cloth(self, fn, tie, nu, nv, th, col, **kw):
        """a sheet with a tie for every corner: fn, tie, col = f(u, v)"""
        ws = [tie(i / nu, j / nv) for i in range(nu + 1) for j in range(nv + 1)]
        m = nv + 1
        rim = [i * m for i in range(nu + 1)] + [nu * m + j for j in range(1, m)] + [i * m + nv for i in range(nu - 1, -1, -1)] + list(range(nv - 1, 0, -1))
        self.sheet(0, fn, nu, nv, th, col, tie=ws + ws + [ws[i] for i in rim] * 2, **kw)

    def slab(self, name, pts, h0, h1, col, ch=0.04, **kw):
        """a hard plate on one bone: its outline (s, t) in the bone's own axes, from h0 to h1; col a colour, a pair or f(s, t)"""
        self.stiff(name)
        q = [self.loc(name, *p) for p in pts]
        back = self.S[name].inverted()

        def f(x, y):
            p = back @ Vector((x, y, 0))
            return col(p.y, -p.x)
        z = self.S[name].translation.z
        self.plate(0, [(p.x, p.y) for p in q], z + h0, z + h1, f if callable(col) else col, ch, **kw)


def flat_span(skel):
    S, _ = opened(skel)
    pts = []
    for b in skel.list:
        w = next(w for w in skel.wings if w["Id"] == b["Wing"])
        p = S[b["Name"]] @ Vector((0, b["Len"], 0)) - w["At"]
        for f in (-6, 14, 34):
            a = rad(w["Spread"][0] + f * w["Gain"])
            pts.append(w["At"] + Vector((p.x * cos(a) - p.y * sin(a), p.x * sin(a) + p.y * cos(a), 0)))
    return dict(Wide=round(2 * max(p.x for p in pts) + 0.4, 2), Low=round(min(p.y for p in pts) - 0.2, 2), High=round(max(p.y for p in pts) + 0.2, 2))


fw.Skin, fw.spread = Flat, flat_span


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for tid in [a for a in argv if a in fw.PAIRS] or list(fw.PAIRS):
        fw.build(tid)
