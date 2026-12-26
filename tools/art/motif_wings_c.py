"""motif_wings_c (2026-12-23, the owner of tiers 8 to 11: "They dont look the best, either change the theme or remake it"): four new wings, each one
full surface with its own outline, light against dark. Learned from the best-selling wings of the catalogue (scratch sheets) and from
References/B_Hub_Wings_Props/REF-038, 041, 046, 049.

blender.exe -b --factory-startup -P tools/art/motif_wings_c.py -- [Id ...] [norender] [quick] [draft]

T8 Frost Phoenix: long plumes that curl up at the end, night violet at the root, ice at the edge, frost on the tip, a drop of light in each. T9 Cyber
Mecha: a dark steel arm, a reactor at the wrist, panes of green energy in two layers behind steel spines on hinges. T10 Void Raven: jagged black
feathers that glow at the root, amethyst along the arm, splinters coming off. T11 Olympian: white feathers dipped in gold under two rows of coverts,
gold armour and laurel leaves on the arm, a cyan stone at the wrist.

T8, T9 and T11 since 2026-12-25 (the owner: "Make sure all of the wing models are up to standerds too"; his bar is Magma and Astral): every feather and
pane is a closed solid of its own (own(), so it can get a bone of its own) that touches no other one (clean() stops the build), all rooted on the arm.
They lie like shingles: each one a step nearer to the camera than the one before it and rolled, so its leading edge lies over that one's hem.
"""
import os, sys
from contextlib import contextmanager
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from motif_wings_b import *  # noqa: E402,F403
from motif_wings_b import ww, along, blade, slab_, crystal, bent, lifted, knob, cups, back, line, BOTH, BAR, HEX6, OCT  # noqa: E402

NEW = dict(Top=((0.4, 0.12), (2.3, 2.2)), Bottom=((0.45, -0.75), (1.6, -1.4)))


def fan(rows):
    """rows = [(root, tip, half width)], from the leading edge down"""
    return list(enumerate(rows))


# feathers of their own --------------------------------------------------------------------------------------------------------------------

@contextmanager
def own(W, name):
    """what is drawn inside belongs to one feather: its blade, shaft, trim and light"""
    n = {k: len(g.p) for k, g in W.geos.items()}
    yield
    for k, g in W.geos.items():
        i = n.get(k, 0)
        g.p[i:] = [(a, b, "~" + name) for a, b, _ in g.p[i:]]


def clean(tid, B):
    """how far two feathers of a side cut through each other at rest, but for their roots inside the arm: [(studs, one, the other, where: x, z)]"""
    bits = [b for n, q in B.items() if n[-1:] != "R" for b in q]
    mine, arms, out = [b for b in bits if b.name[0] == "~"], [b for b in bits if b.name[0] != "~"], {}
    for i, a in enumerate(mine):
        for b in mine[i + 1:]:
            if a.name != b.name and np.all(a.lo < b.hi) and np.all(b.lo < a.hi):
                hit = [(m, q) for m, q in ww.crossing(a, a.V, a.tree, b) if not any(np.all(np.array(m) > c.lo) and np.all(np.array(m) < c.hi) and c.inside(m) for c in arms)]
                v = sum(q for _, q in hit)
                if v > 0.02 and v > out.get((a.name, b.name), (0,))[0]:
                    out[a.name, b.name] = v, [round(sum(m[i] * q for m, q in hit) / v, 1) for i in (0, 2)]
    return sorted(((v, *k, o) for k, (v, o) in out.items()), reverse=True)


OWNED, check_ = ("SaturnWings", "CyberWings", "OlympianWings"), ww.check


def check(tid, parts, layers):
    check_(tid, parts, layers)
    if tid not in OWNED:
        return
    bad, big = clean(tid, ww.bodies(parts)), {p["name"]: ww.vw.tris(p["ob"]) for p in parts}
    print("CLEAN %s: %s (%d pairs of feathers cut), the biggest part %d triangles" % (tid, "FAIL" if bad else "PASS", len(bad), max(big.values())))
    for k in bad[:16]:
        print("CLEAN   %.2f studs: %s | %s at %s" % k)
    assert ww.DRAFT or not bad and max(big.values()) < 9000, (tid, "feathers cut through each other or a part is too big")


ww.check, ww.PAIR_CAP = check, 24000                # both wings of a layer; the owner's round of 2026-12-25 allows about 35,000 a pair of wings


def cut_at(prof, t):
    """the numbers of an outline [(share, ...)] a share t along"""
    for p, q in zip(prof, prof[1:]):
        if t <= q[0]:
            k = max(t - p[0], 0) / max(q[0] - p[0], 1e-6)
            return [a + (b - a) * k for a, b in zip(p[1:], q[1:])]
    return prof[-1][1:]


def dip(path, d, d1, within=0.35):
    """the path at depth d at its root and d1 from the share `within` on"""
    n = len(path) - 1
    return [Vector((p.x, p.y, d + (d1 - d) * smooth(0, within, i / n))) for i, p in enumerate(path)]


def vane(W, seg, path, prof, col, ts, vee=0.06, roll=0.13, c=0.1, bev=0.84, shaft=None, scol=None):
    """one feather: a ridge, two vanes and a bevel all round. prof = [(share, half width left, right, half depth at the ridge, at the bevel)]; ts: the
    shares where its barbs run across, the middle `vee` behind the edges; col = f(share, across -1..1, which barb, on the bevel?) -> (shade, light);
    roll: how much the left edge is lifted a stud; shaft = (half width, end) of the rib on both faces, in the colours scol"""
    path, sec = [v3(p) for p in path], ((1, 0), (bev, 1), (c, 2), (-bev, 1), (-1, 0), (-bev, -1), (c, -2), (bev, -1))

    def place(t, x, k):
        l, r, h, e = cut_at(prof, t)
        p, q = at(path, t), at(path, min(t + 0.02, 1)) - at(path, max(t - 0.02, 0))
        y = (l + r) * (x + 1) / 2 - r
        return p + Vector((-q.y, q.x, 0)).normalized() * y + Vector((0, 0, roll * y + (0, e, h, -h, -e)[k]))
    vs, tx = [], []
    for te in ts:
        tc = te - vee * smooth(0, 0.3, te) * smooth(1, 0.9, te)
        for x, k in sec:
            t = tc + (te - tc) * abs(x - c) / (1 - c if x > c else 1 + c)
            vs.append(place(t, x, k))
            tx.append((t, x))
    n, m = 8, len(ts)
    fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]
    fs += [tuple(reversed(range(n))), tuple(range(len(vs) - n, len(vs)))]
    g = W.geo(seg, False)
    k0, b = len(g.f), len(g.v)
    W.put(seg, vs, fs, (WHITE, WHITE), ramp=True)
    for k in range(len(fs)):
        f = k0 + k
        i, rim = min(k // n, m - 2), k >= n * (m - 1) or k % n in (0, 3, 4, 7)
        g.c[f] = [mixc(*col(*tx[v - b], i, rim), lit(g.n[f][0])) for v in g.f[f]]
    if shaft:
        w, end = shaft
        W.tube(seg, [place(end * i / 6, c, 0) for i in range(7)], lambda t: w * (1 - 0.75 * t), scol, lambda t: cut_at(prof, end * t)[2] + 0.032, [(-1, 0), (0, -1), (1, 0), (0, 1)], sm=False, ramp=True)


def shown(p, k):
    """a pair of colours k times as light"""
    return tuple(tuple(min(255, v * k) for v in c) for c in p)


def sunk(a, b, k=0.28):
    """the root a of a feather that points at b, k studs deeper in the arm"""
    a, b = v3(a), v3(b)
    return a - (b - a).normalized() * k


def toward(p, c, k):
    """a pair of colours a share k of the way to the pair c"""
    return tuple(mixc(a, b, k) for a, b in zip(p, c))


# T8 ------------------------------------------------------------------------------------------------------------------------------------
PIVOT["SaturnWings"] = dict(NEW)
TEAL = [(0.0, ((24, 10, 92), (62, 30, 164))), (0.26, ((22, 34, 146), (40, 84, 226))), (0.52, ((4, 112, 190), (30, 184, 250))), (0.78, ((24, 184, 214), (104, 240, 246))), (1.0, ((132, 226, 236), (226, 255, 252)))]
LILAC = [(0.0, ((62, 20, 138), (118, 58, 226))), (0.45, ((126, 54, 208), (198, 118, 255))), (1.0, ((206, 130, 244), (255, 222, 255)))]
SNOWY = [(0.0, ((66, 60, 176), (122, 128, 240))), (0.5, ((104, 134, 232), (186, 218, 255))), (1.0, ((170, 206, 250), (250, 255, 255)))]
FROST = ((124, 146, 226), (246, 252, 255))
ICE = ((150, 206, 246), (248, 255, 255))
RIME = [(0.0, FROST), (0.5, ((104, 160, 250), (238, 252, 255))), (1.0, ((70, 214, 240), (220, 255, 252)))]
FLAME = [(0.0, 0.18, 0.18, 0.5, 0.045), (0.1, 0.32, 0.34, 0.56, 0.05), (0.26, 0.64, 0.7, 0.74, 0.065), (0.6, 1.0, 1.0, 0.95, 0.08), (0.8, 0.76, 0.8, 0.76, 0.07), (0.91, 0.42, 0.46, 0.5, 0.06), (1.0, 0.03, 0.02, 0.12, 0.03)]
DROP = [(0, 1.55), (0.84, 0.1), (0.56, -0.8), (-0.56, -0.8), (-0.84, 0.1)]


def swoop(a, b, sag=0.2, late=0.82):
    """from a to b, hanging to the right of the way and coming up at the end"""
    a, b = v3(a), v3(b)
    u = b - a
    n = Vector((u.y, -u.x, 0)) * sag
    return bez(a, a + u * 0.36 + n * 0.75, a + u * late + n * 1.35, b, 16)


@ww.tier("SaturnWings", tint=(44, 30, 130), one=False, glow={k: (96, 214, 232) for k in BOTH}, extras=back(FROST, OCT, ((70, 30, 150), (160, 100, 255))))
def phoenix(W):
    (S, J), top = PIVOT["SaturnWings"][W.layer], W.layer == "Top"

    def plume(name, seg, a, b, w, d, hue=TEAL, sag=0.2, late=0.82, h=0.17, eye=0.0, d1=None, cold=0, shards=0, vee=0.07):
        """cold: how many of its last barbs are white with frost; shards: crystals of ice that grow out of its end"""
        path = dip(swoop(sunk(a, b), b, sag, late), d, d if d1 is None else d1)
        ts = (0, 0.1, 0.24, 0.37, 0.49, 0.6, 0.7, 0.8, 0.88, 0.94, 1.0) if cold else (0, 0.12, 0.3, 0.48, 0.64, 0.79, 0.9, 1.0)

        def col(t, x, i, rim):
            p = along(hue, t)
            if cold and i >= len(ts) - 1 - cold:
                return ICE if i % 2 else toward(ICE, p, 0.16)
            p = shown(p, (1.05, 0.88)[i % 2] * (1 - 0.3 * smooth(0.1, -1, x) * smooth(0.95, 0.5, t)))       # under the next one it is darker
            return toward(p, ICE, 0.62 * smooth(0.1, 0.5, t)) if rim else p
        prof = [(t, w * l, w * r, h * z, e) for t, l, r, z, e in FLAME]
        with own(W, name):
            vane(W, seg, path, prof, col, ts, vee, bev=0.8, shaft=(0.075 * (w / 0.75) ** 0.5, 0.86), scol=toward(along(hue, 0.7), ICE, 0.5))
            if eye:                                 # a drop of light in a dark bezel, right through the plume
                t = 0.6
                c, u = at(path, t), (at(path, t + 0.04) - at(path, t - 0.04)).normalized()
                n = Vector((-u.y, u.x, 0))
                ring = lambda k, z: [c + (n * x + u * y) * eye * k + Vector((0, 0, z + 0.13 * x * eye * k)) for x, y in DROP]             # noqa: E731
                loft(W, seg, [ring(1.5, -h - 0.06), ring(1.62, -h * 0.5), ring(1.62, h * 0.5), ring(1.5, h + 0.06)], ((34, 14, 112), (92, 58, 214)), ramp=True)
                loft(W, seg, [ring(0.96, -h - 0.12), ring(0.96, h + 0.12)], WHITE, cls=True)
            for k in range(shards):
                t, side = (0.9, 0.84)[k], (-1, 1)[k]
                l, r, _, _ = cut_at(prof, t)
                u = (at(path, t + 0.03) - at(path, t - 0.03)).normalized()
                n = Vector((-u.y, u.x, 0)) * side
                y = 0.72 * (l if side > 0 else r)
                c = at(path, t) + n * y + Vector((0, 0, 0.13 * y * side))
                out = (u + n * 0.2).normalized() * w
                crystal(W, seg, [c - out * 0.5, c, c + out * 0.52], [(0.0, 0.06 * w, 0.07), (0.5, 0.2 * w, 0.15), (1.0, 0.015, 0.015)], lambda t: ICE)
    if top:
        for k, (a, b, w) in fan([((3.3, 3.6), (6.6, 8.9), 0.68), ((3.1, 3.2), (8.6, 7.4), 0.78), ((3.0, 2.9), (9.6, 5.2), 0.84), ((2.8, 2.5), (9.2, 2.9), 0.84), ((2.5, 1.95), (7.9, 0.9), 0.78)]):
            plume("primary %d" % k, "Outer", a, b, w, -0.16 + 0.09 * k, eye=0.27, cold=2, shards=2)
        for k, (a, b, w) in fan([((1.95, 1.82), (6.1, -0.5), 0.74), ((1.28, 1.2), (4.3, -1.6), 0.68), ((0.8, 0.66), (3.0, -1.9), 0.54)]):
            plume("secondary %d" % k, "Inner", a, b, w, -0.12, d1=-0.38 + 0.14 * k, h=0.14, cold=2, shards=2)
        for k, (a, b, w) in fan([((2.9, 3.0), (6.2, 5.9), 0.5), ((2.7, 2.7), (6.5, 4.4), 0.52), ((2.5, 2.3), (6.0, 2.9), 0.5), ((2.4, 2.1), (4.9, 1.5), 0.44)]):
            plume("covert %d" % k, "Outer", a, b, w, 0.34 + 0.09 * k, LILAC, h=0.12)
        for k, (a, b, w) in fan([((2.6, 2.75), (4.75, 4.75), 0.34), ((2.55, 2.5), (4.75, 3.65), 0.36), ((2.45, 2.25), (4.25, 2.65), 0.34)]):
            plume("small covert %d" % k, "Outer", a, b, w, 0.98 + 0.13 * k, SNOWY, h=0.09)
        for k, (a, b, w) in fan([((1.5, 1.45), (3.2, -0.05), 0.4), ((1.0, 0.95), (2.35, -0.55), 0.38)]):
            plume("inner covert %d" % k, "Inner", a, b, w, 0.12 + 0.09 * k, LILAC, h=0.11)
        W.tube("Inner", bez((*S, 0.1), (0.7, 1.1, 0.1), (1.4, 1.8, 0.1), (*J, 0.1), 6), lambda t: 0.32 + 0.08 * t, FROST, 0.36, BAR, sm=False, ramp=True)
        W.tube("Outer", [(*J, 0.24), (2.9, 3.0, 0.24), (3.65, 4.2, 0.16)], lambda t: 0.42 - 0.16 * t, FROST, lambda t: 0.46 - 0.14 * t, BAR, sm=False, ramp=True)
        plume("edge", "Outer", (2.0, 1.9), (5.3, 7.5), 0.46, 0.8, RIME, sag=0.1, h=0.16, d1=0.66)                          # the leading edge
        knob(W, "Inner", S, 0.38, FROST, 8)
        lathe(W, "Outer", (*J, 0), [(0.36, -0.2), (0.6, -0.04), (0.6, 1.24), (0.46, 1.38)], FROST, 8, sm=False, ramp=True)
        W.ball("Outer", (*J, 1.36), 0.38, WHITE, (1, 1, 0.6), 2, 6, sm=False, cls=True)
    else:
        for k, (a, b, w) in fan([((1.9, -1.24), (6.3, -1.7), 0.6), ((1.9, -1.5), (5.5, -3.8), 0.64), ((1.7, -1.7), (3.6, -4.8), 0.58)]):
            plume("low primary %d" % k, "Outer", a, b, w, 0.0 + 0.09 * k, h=0.14, eye=0.21, cold=2, shards=2)
        for k, (a, b, w) in fan([((1.8, -1.3), (4.2, -1.8), 0.36), ((1.7, -1.5), (3.6, -2.9), 0.36)]):
            plume("low covert %d" % k, "Outer", a, b, w, 0.42 + 0.09 * k, LILAC, h=0.1)
        W.tube("Inner", bez((*S, 0.2), (0.8, -0.85, 0.2), (1.2, -1.05, 0.2), (*J, 0.2), 4), 0.26, FROST, 0.24, BAR, sm=False, ramp=True)
        W.tube("Outer", [(*J, 0.2), (2.2, -1.6, 0.2)], lambda t: 0.32 - 0.08 * t, FROST, lambda t: 0.34 - 0.08 * t, BAR, sm=False, ramp=True)
        knob(W, "Inner", S, 0.33, FROST, 8)
        lathe(W, "Outer", (*J, 0), [(0.28, -0.14), (0.48, 0.0), (0.48, 0.62), (0.34, 0.76)], FROST, 8, sm=False, ramp=True)


# T9 ------------------------------------------------------------------------------------------------------------------------------------
PIVOT["CyberWings"] = dict(NEW)
STEEL = ((22, 16, 58), (88, 74, 176))
PLATE = ((92, 72, 172), (206, 190, 255))
BOLT = ((120, 112, 190), (240, 238, 255))
ENERGY = [(0.0, ((4, 26, 74), (10, 52, 112))), (0.3, ((0, 66, 108), (4, 116, 142))), (0.55, ((0, 106, 108), (2, 158, 136))), (0.78, ((2, 180, 110), (14, 236, 138))), (1.0, ((8, 236, 104), (56, 255, 128)))]
ww.LOOKS["GlassDeep"] = dict(ww.LOOKS["Glass"], transparency=0.1)            # these panes stand before the hub's light sky: at Astral's 0.3 they were gone


@ww.tier("CyberWings", tint=(34, 20, 84), one=False, glow={k: (64, 220, 104) for k in BOTH} | {"GlassDeep": WHITE}, extras=back(STEEL, HEX6, PLATE, 6))
def mecha(W):
    (S, J), top = PIVOT["CyberWings"][W.layer], W.layer == "Top"
    LIT = ((120, 255, 150), (200, 255, 200))

    def bolt(seg, c, d0, d1, r=0.1, col=BOLT, n=6):
        lathe(W, seg, (c[0], c[1], 0), [(r * 0.7, d0), (r, d0 + 0.04), (r, d1 - 0.04), (r * 0.7, d1)], col, n, sm=False, ramp=True)

    def energy(name, seg, a, b, w, d, d1=None, w0=0.3, second=0.46, deep=0.42):
        """one blade of the machine: a steel spine on a hinge, a pane of energy in three cells that hooks under the next spine, a shorter pane over it"""
        a, b, d1 = sunk(a, b), v3(b), d if d1 is None else d1
        L = (b - a).length
        u = (b - a) / L
        n = Vector((u.y, -u.x, 0))
        base = lambda s: d + (d1 - d) * smooth(0, 0.3, s)                                                           # noqa: E731
        P = lambda s, q, z=0.0: a + u * s * L + n * q + Vector((0, 0, base(s) + z))                                  # noqa: E731
        lift = lambda p: W.pose((p[0], p[1], p[2] + base((v3(p) - a).dot(u) / L)))                                   # noqa: E731
        lamp = True if seg == "Outer" else "GlassDeep"                                                              # the Inner has no part that glows: there the lines are bright glass

        def light(pts, r, h):
            W.tube(seg, pts, r, WHITE if lamp is True else LIT, h, BOX, sm=False, cls=lamp, ramp=lamp is not True)

        def pane(out, s0, s1, z, th, hue, cells, trim):
            """out = [(share, s, q)], its far edge; -> f(u, v), the point on it"""
            def f(x, v, dz=0.0):
                s, q = cut_at(out, x)
                s, q = (s0 + (s1 - s0) * x) * (1 - v) + s * v, 0.1 * (1 - v) + q * v
                return P(s, q, z - deep * smooth(0.05, 0.3 + 0.45 * smooth(0.05, 0.35, s), q) + dz)          # near the root the next spine is near too
            for x0, x1 in zip(cells, cells[1:]):
                def col(p, v, x0=x0, x1=x1):
                    t = hue + (1 - hue) * (x0 + (x1 - x0) * p)
                    return shown(along(ENERGY, min(1, t * 0.84 + 0.24 * v * p)), 0.84 + 0.28 * p)                 # each cell starts dark and ends bright
                W.sheet(seg, lambda p, v, x0=x0, x1=x1: f(x0 + (x1 - x0) * p, v), 2, 2, th, col, sm=False, cls="GlassDeep", ramp=True)
            for x in cells[1:-1]:
                W.tube(seg, [f(x, v) for v in (0, 0.5, 1)], 0.055, PLATE, th / 2 + 0.06, BAND, sm=False, ramp=True)
            hem = [f(1, 0), f(1, 0.5), f(1, 1)] + [f(x, 1) for x in (0.6, 0.3, 0)]
            W.tube(seg, hem, trim, STEEL if z else PLATE, th / 2 + 0.05, BAND, sm=False, ramp=True)
            light([hem[0].lerp(hem[1], 0.08), *hem[1:4 if z else 5]], trim * 0.42, th / 2 + 0.085)
            return f
        with own(W, name):
            f = pane([(0, 0.1, w * 0.2), (0.16, 0.2, w * 0.5), (0.34, 0.32, w * 0.84), (0.6, 0.52, w), (1, 0.76, w)], 0.05, 0.97, 0.0, 0.09, 0.12, (0, 0.36, 0.68, 1), 0.075)
            for way in (((0.44, 0.3), (0.58, 0.3), (0.66, 0.46), (0.86, 0.46)), ((0.5, 0.78), (0.7, 0.78), (0.78, 0.66), (0.9, 0.66))):              # circuits
                pts = [f(*p) for p in way]
                light(pts, 0.028, 0.063)
                for q in (pts[0], pts[-1]):
                    lathe(W, seg, q, [(0.085, -0.07), (0.085, 0.07)], WHITE if lamp is True else LIT, 6, sm=False, cls=lamp, ramp=lamp is not True)
            if second:                              # the shorter pane, nearer to the camera
                pane([(0, 0.12, w * second * 0.3), (0.3, 0.27, w * second * 0.76), (0.6, 0.42, w * second), (1, 0.56, w * second)], 0.08, 0.7, 0.23, 0.08, 0.0, (0, 0.5, 1), 0.06)
            W.plate(seg, [tuple((a + u * s * L + n * q)[:2]) for s, q in ((-0.03, -0.12), (0.07, -0.14), (0.14, -w0), (0.32, -w0 * 1.04), (0.8, -w0 * 0.62), (1.05, -0.04), (0.98, 0.15), (0.3, 0.2), (0.14, 0.2), (0.07, 0.13), (-0.03, 0.12))],
                    -0.2, 0.2, lambda x, z: shown(STEEL, 0.8 + 0.5 * ((x - a.x) * u.x + (z - a.y) * u.y) / L), 0.09, ramp=True, pose=lift)
            W.plate(seg, [tuple((a + u * s * L + n * q)[:2]) for s, q in ((0.16, -w0 * 0.8), (0.32, -w0 * 0.84), (0.78, -w0 * 0.4), (0.9, -0.01), (0.34, 0.07), (0.16, 0.07))],
                    -0.25, 0.25, PLATE, 0.05, ramp=True, pose=lift)                                                    # the rail on it, in the second tone
            light([P(s, q) for s, q in ((0.44, -w0 * 0.3), (0.82, -w0 * 0.14))], 0.032, 0.278)
            for s in (0.21, 0.36):
                p = P(s, -w0 * 0.32)
                bolt(seg, p, p.z - 0.3, p.z + 0.31)
            p = P(0.33 / L, 0)
            bolt(seg, p, p.z - 0.24, p.z + 0.27, 0.22, PLATE, 8)                                                       # the hinge
            bolt(seg, p, p.z - 0.29, p.z + 0.33, 0.1, STEEL)

    def lames(seg, way, d, rows, tilt=0.24, th=0.13):
        """plates that slide over each other along `way`: rows = [(share, half length, half width there, at its end)]; each lies on the one after it"""
        way = [v3(p) for p in way]
        for k, (t, h, w, w1, *lamp) in enumerate(rows):
            c, u = at(way, t), (at(way, min(t + 0.05, 1)) - at(way, max(t - 0.05, 0))).normalized()
            u = Vector((u.x, u.y, 0)).normalized()
            n = Vector((-u.y, u.x, 0))
            up = lambda q, c=c, u=u: W.pose((q[0], q[1], q[2] + tilt * (v3((q[0], q[1])) - Vector((c.x, c.y, 0))).dot(u)))              # noqa: E731
            pts = [tuple((c + u * x * h + n * y)[:2]) for x, y in ((-1, -w * 0.8), (-0.6, -w), (0.6, -w1), (1.25, 0), (0.6, w1), (-0.6, w), (-1, w * 0.8))]
            W.plate(seg, pts, d - th / 2, d + th / 2, shown(PLATE, 1 - 0.07 * (k % 2)), 0.05, ramp=True, pose=up)
            W.plate(seg, [tuple(Vector(p).lerp(Vector((c.x, c.y)), 0.4)) for p in pts], d - th / 2 - 0.02, d + th / 2 + 0.045, STEEL, 0.03, ramp=True, pose=up)
            if lamp:                                # a seam of light let into it
                e = [c + u * x * h + Vector((0, 0, d + tilt * x * h)) for x in (-0.42, 0.55)]
                W.tube(seg, e, 0.045, WHITE, th / 2 + 0.07, BOX, sm=False, cls=True)

    def reactor(r, d0, d1):
        """the drum on the wrist: two steps of steel, bolts round the rim, the light in its middle"""
        lathe(W, "Outer", (*J, 0), [(r * 0.62, d0), (r * 1.06, d0 + 0.2), (r * 1.06, d1 - 0.3), (r * 0.9, d1 - 0.16)], STEEL, 10, sm=False, ramp=True)
        lathe(W, "Outer", (*J, 0), [(r * 0.8, d1 - 0.3), (r * 0.8, d1 - 0.06), (r * 0.7, d1), (r * 0.58, d1), (r * 0.55, d1 - 0.12)], PLATE, 10, sm=False, ramp=True)
        for i in range(6):
            e = Vector((*J, 0)) + Vector((cos(rad(60 * i + 18)), sin(rad(60 * i + 18)), 0)) * r * 0.93
            bolt("Outer", e, d1 - 0.36, d1 - 0.1, 0.075)
        lathe(W, "Outer", (*J, 0), [(r * 0.54, d1 - 0.22), (r * 0.54, d1 - 0.06), (r * 0.3, d1 + 0.07)], WHITE, 8, sm=False, cls=True)
    if top:
        for k, (a, b, w) in fan([((2.8, 3.0), (7.2, 9.0), 2.0), ((2.9, 2.6), (9.5, 6.3), 2.1), ((2.8, 2.1), (9.7, 3.1), 2.0), ((2.5, 1.7), (8.3, 0.3), 1.8)]):
            energy("blade %d" % k, "Outer", a, b, w, -0.02 + 0.06 * k, deep=0.42 if k < 3 else 0.16)
        for k, (a, b, w) in fan([((1.55, 1.45), (5.0, -1.7), 1.5), ((0.95, 0.85), (3.3, -2.5), 0.95)]):
            energy("inner blade %d" % k, "Inner", a, b, w, 0.14 * k, -0.44 + 0.37 * k, w0=0.24, second=0.36 * (k == 0), deep=0.08)              # not deeper: his arms hang there
        arm = [(*S, 0.1), (0.95, 1.15, 0.1), (1.5, 1.7, 0.1), (*J, 0.1)]
        W.tube("Inner", arm, lambda t: 0.36 + 0.08 * t, STEEL, 0.42, SOFT, sm=False, ramp=True)
        lames("Inner", arm, 0.56, [(0.2, 0.3, 0.4, 0.42), (0.38, 0.3, 0.43, 0.45), (0.56, 0.3, 0.46, 0.48), (0.74, 0.3, 0.48, 0.5)])
        for e, rows in (((5.4, 5.8), [(0.32, 0.66, 0.6, 0.74, 1), (0.52, 0.64, 0.66, 0.6, 1), (0.72, 0.72, 0.54, 0.36, 1)]), ((5.0, 2.4), [(0.42, 0.56, 0.42, 0.5, 1), (0.7, 0.62, 0.42, 0.28, 1)])):          # the hand: plates over the roots
            W.tube("Outer", [(*J, 0.58), (*Vector(J).lerp(Vector(e), 0.8), 0.58)], lambda t: 0.2 - 0.08 * t, STEEL, 0.13, SOFT, sm=False, ramp=True)
            lames("Outer", [(*J, 0), (*e, 0)], 0.72, rows)
        knob(W, "Inner", S, 0.42, STEEL, 8)
        reactor(0.8, -0.34, 1.12)
        W.plate("Outer", [J] + [(J[0] + 1.5 * cos(rad(g)), J[1] + 1.5 * sin(rad(g))) for g in range(-34, 71, 13)], -0.4, -0.2, STEEL, 0.06, ramp=True)          # behind the roots, or the sky shows between them
    else:
        for k, (a, b, w) in fan([((2.1, -1.1), (6.7, -1.0), 1.5), ((1.9, -1.6), (5.3, -4.0), 1.4)]):
            energy("low blade %d" % k, "Outer", a, b, w, 0.06 + 0.06 * k, w0=0.26, second=0.42, deep=0.36)
        W.tube("Inner", [(*S, 0.2), (0.9, -0.95, 0.2), (*J, 0.2)], 0.29, STEEL, 0.26, SOFT, sm=False, ramp=True)
        W.tube("Outer", [(*J, 0.56), (3.4, -1.55, 0.56)], lambda t: 0.17 - 0.07 * t, STEEL, 0.12, SOFT, sm=False, ramp=True)
        lames("Outer", [(*J, 0), (3.7, -1.58, 0)], 0.68, [(0.42, 0.44, 0.38, 0.46, 1), (0.7, 0.5, 0.38, 0.24, 1)])
        knob(W, "Inner", S, 0.34, STEEL, 8)
        reactor(0.54, -0.2, 0.9)


# T10 -----------------------------------------------------------------------------------------------------------------------------------
PIVOT["HorizonWings"] = dict(NEW)
VOID = [(0.0, ((160, 22, 176), (255, 104, 246))), (0.2, ((92, 18, 138), (186, 66, 240))), (0.46, ((28, 14, 64), (80, 50, 156))), (0.8, ((14, 9, 34), (48, 34, 102))), (1.0, ((52, 24, 116), (142, 98, 246)))]
DUSK_ = [(0.0, ((150, 22, 172), (255, 120, 250))), (0.4, ((62, 26, 126), (142, 82, 232))), (1.0, ((86, 44, 166), (190, 138, 255)))]
NIGHT = ((16, 11, 38), (78, 60, 144))
AMETHYST = [(0.0, ((78, 22, 140), (160, 76, 238))), (1.0, ((220, 96, 244), (255, 204, 255)))]


@ww.tier("HorizonWings", tint=(26, 12, 64), one=True, floats=True, glow={k: (226, 84, 232) for k in BOTH}, extras=back(NIGHT, OCT, ((120, 30, 160), (240, 110, 255))))
def raven(W):
    (S, J), top = PIVOT["HorizonWings"][W.layer], W.layer == "Top"

    def quillk(seg, a, b, w, d, notch=(), h=0.26, sag=0.07, hue=VOID):
        """a black feather with a barb where its lower edge breaks: notch = shares of the way"""
        prof, cut_ = [(0.0, 0.5, 0.5), (0.22, 0.86, 0.86)], 1.0
        for t in notch:
            prof += [(t, 1.0 - 0.3 * max(0, t - 0.5), 1.04 * cut_), (t + 0.035, 0.99 - 0.3 * max(0, t - 0.5), 0.66 * cut_)]
            cut_ *= 0.94
        prof += [(0.86, 0.68, 0.56), (1.0, 0.04, 0.0)]
        blade(W, seg, lifted(bent(a, b, sag), d), [(t, w * l, w * r, h * min(1, 1.9 * (1.02 - t)), 0.1 if t < 0.8 else 0.07 if t < 1 else 0.03) for t, l, r in prof], lambda t, s: along(hue, t), 0.64)

    def spike(seg, a, b, w, d, h=0.2):
        crystal(W, seg, lifted([v3(a), v3(a).lerp(v3(b), 0.5), v3(b)], d), [(0.0, w * 0.7, h * 0.8), (0.55, w, h), (1.0, 0.02, 0.02)], lambda t: along(AMETHYST, t))

    def splinter(seg, c, r, turn, d):
        u = Vector((cos(rad(turn)), sin(rad(turn)), 0))
        c = Vector((*c, d))
        crystal(W, seg, [c - u * r, c, c + u * r * 1.2], [(0.0, 0.02, 0.02), (0.45, r * 0.42, r * 0.3), (1.0, 0.02, 0.02)], lambda t: along(AMETHYST, 0.3 + 0.7 * t))
    if top:
        for k, (a, b, w, n) in enumerate((((3.6, 3.8), (7.2, 8.8), 0.76, (0.62,)), ((3.4, 3.4), (8.9, 7.2), 0.86, (0.5, 0.72)), ((3.2, 3.0), (9.7, 5.2), 0.92, (0.66,)), ((3.0, 2.6), (9.5, 3.2), 0.92, (0.46, 0.7)),
                                          ((2.7, 2.3), (8.5, 1.3), 0.88, (0.6,)), ((2.5, 2.0), (7.1, -0.2), 0.82, (0.54,)))):
            quillk("Outer", a, b, w, 0.12 - 0.05 * k, n)
        for k, (a, b, w, n) in enumerate((((1.85, 1.8), (5.6, -1.2), 0.8, (0.62,)), ((1.38, 1.3), (4.2, -2.0), 0.74, (0.52,)), ((0.95, 0.78), (3.25, -2.15), 0.58, (0.6,)))):
            quillk("Inner", a, b, w, -0.08 - 0.05 * k, n, 0.22)
        for k, (a, b, w) in fan([((3.0, 3.2), (6.0, 6.5), 0.5), ((2.9, 2.9), (6.7, 5.0), 0.56), ((2.7, 2.5), (6.5, 3.4), 0.56), ((2.5, 2.2), (5.7, 1.9), 0.52)]):
            quillk("Outer", a, b, w, 0.42 - 0.03 * k, (0.56 + 0.05 * (k % 2),), 0.18, hue=DUSK_)
        W.tube("Inner", bez((*S, 0.2), (0.7, 1.1, 0.22), (1.4, 1.8, 0.24), (*J, 0.2), 6), lambda t: 0.32 + 0.08 * t, NIGHT, 0.3, BAR, sm=False, ramp=True)
        W.tube("Outer", bez((*J, 0.4), (2.8, 3.1, 0.5), (3.6, 4.1, 0.5), (4.9, 5.9, 0.34), 7), lambda t: 0.46 - 0.42 * t, NIGHT, lambda t: 0.38 - 0.3 * t, BAR, sm=False, ramp=True)
        for a, b, w in (((2.2, 2.4), (1.85, 4.4), 0.26), ((2.5, 2.7), (2.6, 5.4), 0.32), ((3.0, 3.4), (3.8, 6.3), 0.28), ((3.6, 4.1), (5.0, 6.9), 0.22)):
            spike("Outer", a, b, w, 0.46)
        spike("Inner", (1.0, 1.3), (1.12, 2.7), 0.22, 0.22)
        for c, r, t in (((9.6, 6.35), 0.62, 34), ((9.9, 4.2), 0.5, 8), ((9.1, 2.1), 0.58, -18)):
            splinter("Outer", c, r, t, 0.0)
        knob(W, "Inner", S, 0.38, NIGHT, 8)
        lathe(W, "Outer", (*J, 0), [(0.36, -0.1), (0.64, 0.06), (0.64, 0.7), (0.5, 0.86)], NIGHT, 8, sm=False, ramp=True)
        W.ball("Outer", (*J, 0.84), 0.44, WHITE, (1, 1, 0.7), 2, 4, sm=False, cls=True)
    else:
        for k, (a, b, w, n) in enumerate((((2.1, -1.2), (6.4, -1.2), 0.64, (0.6,)), ((2.0, -1.5), (5.9, -3.0), 0.68, (0.5, 0.72)), ((1.7, -1.8), (4.4, -4.5), 0.64, (0.62,)))):
            quillk("Outer", a, b, w, 0.12 - 0.05 * k, n, 0.22)
        for k, (a, b, w) in fan([((1.9, -1.2), (4.3, -1.5), 0.4), ((1.8, -1.5), (3.9, -2.8), 0.42)]):
            quillk("Outer", a, b, w, 0.38 - 0.03 * k, (0.6,), 0.16, hue=DUSK_)
        W.tube("Inner", bez((*S, 0.2), (0.8, -0.85, 0.2), (1.2, -1.05, 0.2), (*J, 0.2), 4), 0.26, NIGHT, 0.24, BAR, sm=False, ramp=True)
        spike("Outer", (1.8, -1.2), (2.5, 0.0), 0.2, 0.36)
        knob(W, "Inner", S, 0.33, NIGHT, 8)
        lathe(W, "Outer", (*J, 0), [(0.28, -0.06), (0.46, 0.06), (0.46, 0.56), (0.36, 0.68)], NIGHT, 8, sm=False, ramp=True)
        W.ball("Outer", (*J, 0.64), 0.28, WHITE, (1, 1, 0.7), 2, 4, sm=False, cls=True)


# T11 -----------------------------------------------------------------------------------------------------------------------------------
PIVOT["OlympianWings"] = dict(NEW)
SNOW = [(0.0, ((158, 78, 44), (244, 160, 88))), (0.36, ((214, 136, 100), (255, 208, 150))), (0.52, ((226, 178, 176), (255, 234, 208))), (0.68, ((232, 222, 238), (255, 252, 250))), (0.84, ((226, 230, 255), (255, 255, 255))), (1.0, ((230, 206, 250), (255, 246, 255)))]
SHADOW = ((136, 128, 200), (204, 202, 242))
GILD = ((192, 100, 16), (255, 214, 80))
BRIGHT = ((222, 142, 30), (255, 244, 170))
DOWN = [(0.0, 0.16, 0.16, 0.5, 0.045), (0.1, 0.3, 0.32, 0.55, 0.05), (0.24, 0.68, 0.72, 0.72, 0.06), (0.5, 1.0, 1.0, 1.0, 0.075), (0.62, 1.0, 1.02, 0.96, 0.08), (0.65, 1.0, 0.86, 0.95, 0.08), (0.74, 0.99, 0.96, 0.88, 0.08), (0.88, 0.84, 0.62, 0.6, 0.07), (1.0, 0.3, -0.2, 0.12, 0.03)]
LEAF = [(0.0, 0.16, 0.16, 0.5, 0.04), (0.24, 0.3, 0.3, 0.7, 0.05), (0.48, 1.0, 1.0, 1.0, 0.07), (0.72, 0.82, 0.78, 0.8, 0.06), (1.0, 0.06, 0.0, 0.2, 0.03)]


@ww.tier("OlympianWings", tint=(120, 96, 150), one=False, glow={k: (96, 220, 255) for k in BOTH},
         extras=back(GILD, [(-0.62, 1), (0.62, 1), (1, 0.5), (0.72, -0.4), (0, -1.1), (-0.72, -0.4), (-1, 0.5)], ((60, 130, 210), (170, 240, 255)), 10))
def seraph(W):
    (S, J), top = PIVOT["OlympianWings"][W.layer], W.layer == "Top"

    def down(name, seg, a, b, w, d, k, h=0.15, sag=0.09, d1=None, gold=0, small=False):
        """k: its place in the row, every second one is a shade cooler; gold: how many of its last barbs are dipped in gold"""
        ts = (0, 0.14, 0.32, 0.5, 0.66, 0.79, 0.9, 1.0) if small else (0, 0.1, 0.22, 0.34, 0.44, 0.53, 0.62, 0.65, 0.74, 0.82, 0.88, 0.94, 1.0)

        def col(t, x, i, rim):
            if gold and i >= len(ts) - 1 - gold:
                return BRIGHT if rim else toward(GILD, BRIGHT, 0.55 * smooth(0.98, 0.84, t))
            p = toward(along(SNOW, t * (0.88 if small else 1)), SHADOW, 0.12 * (k % 2) + 0.5 * smooth(-0.05, -1, x) * smooth(1.0, 0.6, t))         # darker under the next one
            return toward(toward(p, SHADOW, 0.16 * (i % 2)), (WHITE, WHITE), 0.4 * rim * smooth(0.2, 0.5, t) * (x > 0))
        with own(W, name):
            vane(W, seg, dip(bent(sunk(a, b), b, sag), d, d if d1 is None else d1), [(t, w * l, w * r, h * z, e) for t, l, r, z, e in DOWN], col, ts, 0.075,
                 roll=0.15, shaft=(0.075 * (w / 0.9) ** 0.5, 0.88), scol=GILD)

    def gilt(name, seg, a, b, w, d, sag=0.09, h=0.13, d1=None):
        with own(W, name):
            vane(W, seg, lifted(bent(a, b, sag), d, d1), [(t, w * l, w * r, h * z, e) for t, l, r, z, e in LEAF],
                 lambda t, x, i, rim: BRIGHT if rim else shown(GILD, (0.86, 1.0)[i % 2] + 0.1 * t), (0, 0.24, 0.42, 0.58, 0.74, 0.88, 1.0), 0.08, bev=0.76, shaft=(0.055, 0.86), scol=BRIGHT)

    def laurel(seg, path, d, rows, size):
        """leaves in pairs along an arm: rows = shares of the way; d = depth of their roots on the arm"""
        path = [v3(p) for p in path]
        for t in rows:
            c, u = at(path, t), (at(path, min(t + 0.04, 1)) - at(path, max(t - 0.04, 0))).normalized()
            n = Vector((-u.y, u.x, 0))
            for s in (1, -1):
                e = (u * 0.78 + n * s * 0.62) * size
                p = c + n * s * 0.06
                blade(W, seg, [(p.x, p.y, d), ((p + e * 0.5).x, (p + e * 0.5).y, d + 0.06), ((p + e).x, (p + e).y, d)],
                      [(0.0, 0.06, 0.06, 0.09, 0.03), (0.4, size * 0.24, size * 0.24, 0.1, 0.05), (0.75, size * 0.17, size * 0.17, 0.08, 0.04), (1.0, 0.015, 0.015, 0.03, 0.015)],
                      lambda t, x: GILD if x else ((236, 150, 34), (255, 238, 140)), 0.86)
    if top:
        for k, (a, b, w) in fan([((3.6, 4.0), (6.8, 9.3), 0.84), ((3.5, 3.6), (8.7, 7.9), 0.92), ((3.33, 3.15), (9.6, 5.9), 0.96), ((2.95, 2.66), (9.5, 3.7), 0.96), ((2.76, 2.34), (8.6, 1.7), 0.92), ((2.5, 2.1), (7.2, 0.1), 0.86)]):
            down("primary %d" % k, "Outer", a, b, w, -0.2 + 0.1 * k, k, 0.14, gold=2)
        for k, (a, b, w) in fan([((1.9, 1.85), (5.8, -1.1), 0.84), ((1.42, 1.35), (4.4, -1.9), 0.78), ((0.92, 0.8), (3.0, -2.3), 0.66)]):
            down("secondary %d" % k, "Inner", a, b, w, -0.14, k, h=0.13, d1=-0.34 + 0.09 * k, gold=2)
        for k, (a, b, w) in fan([((3.2, 3.7), (6.0, 7.2), 0.6), ((3.1, 3.3), (6.9, 5.9), 0.66), ((2.9, 2.9), (7.1, 4.3), 0.66), ((2.7, 2.5), (6.6, 2.7), 0.64), ((2.5, 2.2), (5.6, 1.3), 0.58)]):
            down("covert %d" % k, "Outer", a, b, w, 0.34 + 0.09 * k, k + 1, 0.1, small=True)
        for k, (a, b, w) in fan([((2.8, 3.05), (5.0, 5.75), 0.42), ((2.72, 2.78), (5.35, 4.75), 0.46), ((2.62, 2.52), (5.3, 3.65), 0.46), ((2.5, 2.3), (4.7, 2.55), 0.42)]):
            down("small covert %d" % k, "Outer", a, b, w, 0.7 + 0.13 * k, k, 0.09, small=True, gold=2)
        for k, (a, b, w) in fan([((1.62, 1.6), (3.9, 0.0), 0.5), ((1.2, 1.15), (3.0, -0.75), 0.48), ((0.8, 0.66), (1.8, -0.65), 0.38)]):
            down("inner covert %d" % k, "Inner", a, b, w, 0.0, k + 1, 0.11, small=True, d1=0.1 + 0.09 * k)
        arm = bez((*S, 0.1), (0.7, 1.1, 0.1), (1.4, 1.8, 0.1), (*J, 0.1), 6)
        W.tube("Inner", arm, lambda t: 0.34 + 0.08 * t, GILD, 0.42, BAR, sm=False, ramp=True)
        W.tube("Outer", [(*J, 0.25), (3.0, 3.2, 0.2), (3.95, 4.6, 0.08)], lambda t: 0.44 - 0.16 * t, GILD, lambda t: 0.52 - 0.16 * t, BAR, sm=False, ramp=True)
        for k, (b, w) in enumerate((((4.5, 4.35), 0.36), ((4.35, 3.35), 0.34), ((3.9, 2.55), 0.3))):              # the armour: a short row of gold over the roots
            gilt("gilt %d" % k, "Outer", J, b, w, 1.23 + 0.13 * k)
        gilt("edge", "Outer", (2.1, 2.1), (4.9, 7.5), 0.44, 1.08, 0.03, 0.15, 1.02)                                                       # and the leading edge
        gilt("thumb", "Outer", (2.2, 2.2), (2.5, 5.0), 0.34, 0.48, -0.16, d1=0.24)
        gilt("shoulder", "Inner", (0.95, 1.2), (1.25, 2.9), 0.32, 0.16, -0.16)
        laurel("Inner", arm, 0.5, (0.1, 0.26, 0.42, 0.57), 0.76)
        knob(W, "Inner", S, 0.4, GILD, 10)
        lathe(W, "Outer", (*J, 0), [(0.4, -0.22), (0.7, -0.06), (0.7, 1.22), (0.62, 1.34)], GILD, 10, sm=False, ramp=True)
        lathe(W, "Outer", (*J, 0), [(0.62, 1.26), (0.62, 1.4), (0.52, 1.46), (0.42, 1.38)], BRIGHT, 10, sm=False, ramp=True)
        W.ball("Outer", (*J, 1.4), 0.46, WHITE, (1, 1, 0.6), 2, 6, sm=False, cls=True)
    else:
        for k, (a, b, w) in fan([((1.9, -1.25), (6.4, -1.1), 0.64), ((2.0, -1.5), (6.0, -2.9), 0.68), ((1.7, -1.8), (4.5, -4.4), 0.64)]):
            down("low primary %d" % k, "Outer", a, b, w, 0.0 + 0.09 * k, k, 0.12, gold=2)
        for k, (a, b, w) in fan([((2.0, -1.2), (4.7, -1.4), 0.46), ((1.9, -1.5), (4.2, -2.8), 0.46), ((1.65, -1.65), (3.1, -3.3), 0.4)]):
            down("low covert %d" % k, "Outer", a, b, w, 0.4 + 0.09 * k, k + 1, 0.1, small=True)
        arm = bez((*S, 0.2), (0.8, -0.85, 0.2), (1.2, -1.05, 0.2), (*J, 0.2), 4)
        W.tube("Inner", arm, 0.27, GILD, 0.25, BAR, sm=False, ramp=True)
        W.tube("Outer", [(*J, 0.2), (2.3, -1.55, 0.2)], lambda t: 0.34 - 0.1 * t, GILD, lambda t: 0.36 - 0.08 * t, BAR, sm=False, ramp=True)
        gilt("low gilt 0", "Outer", (1.7, -1.35), (3.5, -0.95), 0.3, 0.7, h=0.11)
        gilt("low gilt 1", "Outer", (1.7, -1.5), (3.3, -2.1), 0.28, 0.79, h=0.11)
        knob(W, "Inner", S, 0.33, GILD, 10)
        lathe(W, "Outer", (*J, 0), [(0.3, -0.16), (0.5, -0.02), (0.5, 0.74), (0.36, 0.88)], GILD, 10, sm=False, ramp=True)


# the same numbers stand in WingMotion's STYLE; the glow colours above are darker than they look: the hub's bloom turns a light one white
# drawn 17.8 to 19.4 studs wide, built smaller, both pairs alike: no wings are wider than Astral's (16.4), the last ones
ww.SIZE.update(SaturnWings=0.849, CyberWings=0.82, HorizonWings=0.8, OlympianWings=0.896)
ww.LOW.update({k: (4, 0.95 * ww.SIZE[k], 12) for k in ("SaturnWings", "CyberWings", "HorizonWings", "OlympianWings")})
ww.BEAT.update(SaturnWings=("feather", 34, 25), HorizonWings=("feather", 33, 25))
ww.STOP.update(SaturnWings=(34, 21), CyberWings=(34, 29), HorizonWings=(38, 34), OlympianWings=(43, 34))
ww.FOLD.update(SaturnWings=32, CyberWings=32, HorizonWings=32, OlympianWings=32)
ww.RISE.update(SaturnWings=16, HorizonWings=8, OlympianWings=4)              # higher, and the two sides meet over the head in a climb

if __name__ == "__main__":
    ww.main()
