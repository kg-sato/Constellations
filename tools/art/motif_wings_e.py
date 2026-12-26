"""motif_wings_e (2026-12-25): the two late wings that are neither blades nor glass. They use motif_wings.py's tools, as motif_wings_c.py does.

blender.exe -b --factory-startup -P tools/art/motif_wings_e.py -- [Id ...] [norender] [quick] [draft]

T14 World Tree: a luna moth, a broad upper wing and a long curled tail; the leaf only in the green, the gold veins and the lights where they meet.
T16 First Light: a bird of paradise, three layers of plumes from rose to gold, each with the white edge a feather has against the rising sun.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from motif_wings_b import *  # noqa: E402,F403
from motif_wings_b import ww, along, dark, lifted, knob, back, BOTH, BAR, OCT  # noqa: E402

ww.TIERS.clear()                                # the imported wings are other files' work: never built from here


def flatten(path, d):
    return [Vector((p.x, p.y, d)) for p in path]


def closed(W):
    """every segment of this layer as one closed skin (what `one=True` does), but the lights stay set in it like stones: the pockets that `one` cuts
    for them would cost a hundred triangles each"""
    for k, g in W.geos.items():
        if k[0] == W.layer and not k[3]:
            W.geos[k] = fuse(g)


# T14 -----------------------------------------------------------------------------------------------------------------------------------
PIVOT["CanopyWings"] = dict(Top=((0.4, 0.12), (2.4, 2.1)), Bottom=((0.45, -0.75), (1.6, -1.4)))
LEAF = [(0.0, (0, 66, 76)), (0.25, (6, 112, 86)), (0.55, (40, 172, 84)), (0.8, (138, 218, 82)), (1.0, (226, 248, 134))]
FOREST = ((2, 38, 50), (18, 112, 86))
SAP = ((176, 100, 16), (255, 226, 104))


def web(A, B, c0, c1, cells, sc=0.12, dome=0.12, u0=0.05):
    """the skin between the paths A and B that ends in the bow A[-1] c0 c1 B[-1], drawn in a little between the `cells` (the shares where its
    veins run): f(u from the root to the hem, v from A to B) -> point"""
    M, r = bez(A[-1], c0, c1, B[-1], 24), A[0]

    def f(u, v):
        t = u0 + (1 - u0) * u
        i = max(i for i, c in enumerate(cells[:-1]) if v >= c - 1e-6)
        q = sin(pi * min(max((v - cells[i]) / (cells[i + 1] - cells[i]), 0), 1))
        m = at(M, v)
        p = at(A, t).lerp(at(B, t), v) + (m - A[-1].lerp(B[-1], v)) * t ** 1.5 + (r - m).normalized() * sc * q * smooth(0.6, 1, t)
        return Vector((p.x, p.y, p.z + dome * q * sin(pi * min(u, 1)) ** 0.8))
    return f


def ribbon(path, wide):
    """the same for a band along `path`, wide(share) to either side"""
    def f(u, v):
        t = (at(path, u + 0.02) - at(path, u - 0.02)).normalized()
        return at(path, u) + Vector((-t.y, t.x, 0)) * wide(u) * (1 - 2 * v)
    return f


def leaf(W, seg, f, rows, rim, veins, bow=None, th=0.05, edge=(1, 1), hue=lambda u: u, hem=0.9):
    """one closed skin over f with everything that stands on it drawn into the same faces, so nothing overlaps: gold veins = [(where across, share where
    it begins)], a deep green rim (rim, edge: how wide and how thick it is along the first and the last side), a gold line inside it, and at the
    share `bow` a bow of gold between the first and the last vein that begins at 0"""
    cs, long = [(0.0, -1, "rim"), (0.0, -0.45, "rim"), (0.0, 0.3, "")], [v for v, s in veins if s == 0]
    for i, (v, s) in enumerate(veins):
        if s == 0 or i == 0 or veins[i - 1][1] == 0:                                              # the skin's own bulge, where no short vein stands on it
            cs.append(((v + (veins[i - 1][0] if i else 0.0)) / 2, 0, ""))
        cs += [(v, k, s) for k in (-1, 0, 1)]
    cs += [((veins[-1][0] + 1) / 2, 0, ""), (1.0, -0.3, "rim"), (1.0, 0.45, "rim"), (1.0, 1, "")]
    rs = [(u, "") for u in rows] + ([(bow - 0.018, "bow"), (bow, "bow"), (bow + 0.018, "")] if bow else [])
    rs = sorted(rs) + [(hem - 0.02, "line"), (hem, "hem"), (1.0, "")]
    vs, uv, n = [], [], len(cs)
    for side in (1, -1):
        for u, kind in rs:
            for v, k, what in cs:
                p, s = f(u, v), f(u, min(v + 0.02, 1)) - f(u, max(v - 0.02, 0))
                s = Vector((s.x, s.y, 0)).normalized()                                          # along the hem, so what crosses the veins runs on without a step
                z, room = th, (f(u, 1) - f(u, 0)).length / (len(veins) + 1)                       # the veins grow thin where they run together
                if v in (0, 1):
                    p = p + s * k * min(rim[int(v)], room * 0.8)
                    z += 0.17 * edge[int(v)] * (1 - 0.55 * u) * (abs(k) == 0.45)
                elif what != "":
                    p = p + s * k * min(0.085 - 0.035 * u, room * 0.36) * (1 if what < 0.5 else 0.7)
                    z += 0.085 * (k == 0 and u >= what - 1e-6)
                if kind == "bow" and u == bow and long[0] <= v <= long[-1]:
                    z = max(z, th + 0.085)
                if kind == "hem":
                    z = max(z, th + 0.09)
                vs.append((p.x, p.y, p.z + side * z))
                uv.append(hue(u) - 0.07 * (what != "" and v not in (0, 1)) + 0.05 * (k == 0 and what == ""))
    m, half, fs, what = len(rs), len(rs) * n, [], []
    for i in range(m - 1):
        for j in range(n - 1):
            q, (u, kind), c = (i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1), rs[i], cs[j]
            gold = not isinstance(c[2], str) and c[1] < 1 and u >= c[2] - 1e-6 or \
                kind == "bow" and long[0] <= c[0] and cs[j + 1][0] <= long[-1] or kind == "line"
            w = "rim" if kind == "hem" or c[2] == "rim" else "gold" if gold else "skin"
            fs += [q, tuple(half + k for k in reversed(q))]
            what += [w, w]
    ring = [i * n for i in range(m)] + [(m - 1) * n + j for j in range(1, n)] + [i * n + n - 1 for i in range(m - 2, -1, -1)] + list(range(n - 2, 0, -1))
    for a, b in zip(ring, ring[1:] + ring[:1]):
        fs.append((b, a, half + a, half + b))
        what.append("rim")
    g = W.geo(seg, False)
    b, k0 = len(g.v), len(g.f)
    W.put(seg, vs, fs, [WHITE] * len(vs), [w == "skin" for w in what])
    for k, w in enumerate(what):
        g.c[k0 + k] = [mixc(*(FOREST if w == "rim" else SAP), lit(nn)) if w != "skin" else shade(along(LEAF, uv[i - b]), nn, W.tint, 1.0, 0.3)
                       for i, nn in zip(g.f[k0 + k], g.n[k0 + k])]


@ww.tier("CanopyWings", tint=(2, 48, 62), glow={k: (196, 232, 76) for k in BOTH}, extras=back(FOREST, OCT, SAP))
def luna(W):
    (S, J), top = PIVOT["CanopyWings"][W.layer], W.layer == "Top"

    def dew(seg, f, u, v, r=0.13, L=0.3, h=0.26):
        """a light where veins meet, long along the vein"""
        c, t = f(u, v), (f(u + 0.03, v) - f(u - 0.03, v)).normalized()
        W.gem(seg, c - t * L * 0.75, c + t * L, r, WHITE, 4, 0.36, 0.5, 0.9, deep=h / r, turn=0, cls=True)

    def eye(seg, c, t, r):
        """the moth's eye spot: a drop of light in gold and deep green, right through the wing"""
        n = Vector((-t.y, t.x, 0))
        ring = lambda k, z: [c + (t * x * 1.35 + n * y) * r * k + Vector((0, 0, z)) for x, y in ((1.25, 0), (0.6, 0.72), (-0.2, 1), (-0.85, 0.6), (-0.85, -0.6), (-0.2, -1), (0.6, -0.72))]    # noqa: E731
        loft(W, seg, [ring(1.35, -0.16), ring(1.5, -0.06), ring(1.5, 0.06), ring(1.35, 0.16)], SAP, ramp=True)
        loft(W, seg, [ring(1.06, -0.2), ring(1.06, 0.2)], FOREST, ramp=True)
        loft(W, seg, [ring(0.3, -0.3), ring(0.74, -0.24), ring(0.74, 0.24), ring(0.3, 0.3)], WHITE, cls=True)
    if top:
        costa = flatten(bez(J, (3.4, 5.2), (7.4, 9.1), (10.0, 7.0), 14), 0.24)
        low = lifted(bez(J, (3.9, 1.5), (5.4, 0.8), (6.9, 0.5), 12), 0.24, 0.5)
        cells = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
        f = web(costa, low, (8.7, 5.9), (9.3, 2.6), cells)
        leaf(W, "Outer", f, (0, 0.2, 0.64), (0.19, 0.17), [(0.1, 0.64), (0.2, 0), (0.3, 0.64), (0.4, 0.4), (0.5, 0.4), (0.6, 0.4), (0.7, 0.64), (0.8, 0), (0.9, 0.64)], 0.4, edge=(1.5, 0.8))
        for v in cells[1:-1]:
            dew("Outer", f, 0.4, v)
        for v in (0.1, 0.3, 0.7, 0.9):
            dew("Outer", f, 0.65, v, 0.1, 0.24)
        eye("Outer", f(0.41, 0.5), (f(0.5, 0.5) - f(0.4, 0.5)).normalized(), 0.32)
        arm = bez((*S, 0.2), (0.7, 1.1, 0.22), (1.4, 1.7, 0.24), (*J, 0.2), 6)
        a4 = lifted(bez(at(arm, 0.9), (3.4, 1.4), (5.0, 0.6), (6.4, 0.0), 10), -0.12, -0.3)
        a5 = flatten(bez(at(arm, 0.2), (1.2, -0.5), (1.7, -1.3), (2.3, -2.1), 10), -0.12)
        g = web(a4, a5, (6.0, -1.0), (4.1, -2.0), [0.0, 0.25, 0.5, 0.75, 1.0])
        leaf(W, "Inner", g, (0, 0.3, 0.6), (0.16, 0.16), [(0.25, 0), (0.5, 0), (0.75, 0)], edge=(0.6, 0.8))
        for v in (0.25, 0.5, 0.75):
            dew("Inner", g, 0.58, v)
        W.tube("Inner", arm, lambda t: 0.3 + 0.06 * t, FOREST, 0.28, BAR, sm=False, ramp=True)
        knob(W, "Inner", S, 0.36, SAP, 8)
        lathe(W, "Outer", (*J, 0), [(0.36, -0.1), (0.58, 0.06), (0.58, 0.66), (0.46, 0.8)], SAP, 8, sm=False, ramp=True)
        W.ball("Outer", (*J, 0.76), 0.38, WHITE, (1, 1, 0.6), 2, 6, sm=False, cls=True)
    else:
        tail = (bez(J, (1.9, -3.2), (3.2, -3.9), (5.2, -3.75), 9) + bez((5.2, -3.75), (7.9, -3.55), (9.7, -2.5), (9.1, -1.0), 9)[1:] + bez((9.1, -1.0), (8.7, 0.0), (7.0, -0.4), (7.7, -1.7), 7)[1:])
        tail = [Vector((p.x, p.y, 0.42 - 2.0 * smooth(0.3, 1.0, i / (len(tail) - 1)))) for i, p in enumerate(tail)]
        wide = lambda t: 0.12 + 0.3 * smooth(0.02, 0.3, t) - 0.1 * smooth(0.3, 0.45, t) + 0.14 * smooth(0.45, 0.62, t) - 0.41 * smooth(0.64, 1.0, t)       # noqa: E731
        rows = [0, 0.09, 0.2, 0.3, 0.4, 0.5, 0.58, 0.65, 0.71, 0.77, 0.82, 0.87, 0.92]
        leaf(W, "Outer", ribbon(tail, wide), rows, (0.1, 0.1), [(0.5, 0)], edge=(0.7, 0.7), hem=0.975, hue=lambda u: 0.2 + 0.8 * u)
        a = flatten(bez(J, (2.8, -0.6), (4.6, -0.1), (6.3, -0.9), 10), 0.22)
        b = flatten([at(tail, 0.34 * i / 10) for i in range(11)], 0.22)
        f = web(a, b, (6.1, -2.3), (4.7, -3.2), [0.0, 0.25, 0.5, 0.75, 1.0], 0.08)
        leaf(W, "Outer", f, (0, 0.25, 0.5, 0.72), (0.15, 0.05), [(0.125, 0.5), (0.25, 0), (0.375, 0.5), (0.5, 0), (0.625, 0.5), (0.75, 0)], edge=(1, 0))
        for v in (0.125, 0.375, 0.625):
            dew("Outer", f, 0.52, v, 0.1, 0.26)
        W.tube("Inner", bez((*S, 0.2), (0.8, -0.85, 0.2), (1.2, -1.05, 0.2), (*J, 0.2), 4), 0.24, FOREST, 0.22, BAR, sm=False, ramp=True)
        knob(W, "Inner", S, 0.32, SAP, 8)
        lathe(W, "Outer", (*J, 0), [(0.28, -0.06), (0.44, 0.06), (0.44, 0.56), (0.33, 0.68)], SAP, 8, sm=False, ramp=True)
        W.ball("Outer", (*J, 0.64), 0.27, WHITE, (1, 1, 0.6), 2, 6, sm=False, cls=True)
    closed(W)


# T16 -----------------------------------------------------------------------------------------------------------------------------------
PIVOT["FirstLightWings"] = dict(Top=((0.4, 0.12), (2.4, 2.2)), Bottom=((0.45, -0.75), (1.6, -1.4)))
DAWN = [(0.0, (142, 10, 108)), (0.2, (228, 34, 118)), (0.42, (255, 86, 100)), (0.62, (255, 136, 70)), (0.82, (255, 180, 72)), (1.0, (255, 240, 186))]
PLUM = ((58, 14, 86), (178, 66, 150))
ORE = ((206, 92, 40), (255, 222, 120))
FEATHER = [(0.0, 0.2), (0.2, 0.8), (0.42, 1.0), (0.64, 0.7), (0.82, 0.3), (1.0, 0.03)]          # a share of the way, a share of the width
MIDDLE = [(0.0, 0.36), (0.26, 0.9), (0.55, 0.96), (0.8, 0.42), (1.0, 0.03)]
SHORT = [(0.0, 0.4), (0.3, 0.95), (0.62, 0.9), (1.0, 0.04)]


@ww.tier("FirstLightWings", tint=(110, 14, 96), glow={k: (255, 206, 112) for k in BOTH}, extras=back(PLUM, OCT, ORE))
def paradise(W):
    (S, J), top = PIVOT["FirstLightWings"][W.layer], W.layer == "Top"

    def plume(seg, path, w, c0, c1, shape=FEATHER, light=0.0, tilt=0.2, h=0.11):
        """a feather, laid like a shingle: its leading edge lies over the one before it (tilt), so neighbours do not run into each other. A shaft
        stands up in the middle; the colour runs from c0 to c1 (shares of DAWN) and out to an edge that is always lighter: the light comes from
        behind. light: from this share on the leading edge is light itself (0 = nowhere)"""
        path, rings, cs, lit_ = [v3(p) for p in path], [], [], []
        for t, l in shape:
            p, q = at(path, t), (at(path, min(t + 0.03, 1)) - at(path, max(t - 0.03, 0)))
            n = Vector((-q.y, q.x, 0)).normalized() * w * l
            r = [(1, 0.035), (0.55, 0.5 * h), (0, h), (-0.55, 0.5 * h), (-1, 0.035)]
            on = lambda x, z: p + n * x + Vector((0, 0, tilt * w * l * x + z * (0.4 + 0.6 * min(1, 3 * (1 - t)))))             # noqa: E731
            rings.append([on(x, z) for x, z in r] + [on(x, -z) for x, z in reversed(r[::2])])
            if light and t >= light:
                e, u = 0.09 * (0.12 + 0.88 * smooth(light, light + 0.24, t)) * (1 - 0.6 * smooth(0.8, 1, t)), n.normalized()
                lit_.append([on(1, z) + u * 0.004 for z in (-0.05, 0.05)] + [on(1, z) + u * e for z in (0.05, -0.05)])
            for i, (x, _) in enumerate(r + r[::-2]):
                k = c0 + (c1 - c0) * t + (0.4 * abs(x) ** 3 + 0.1 * (x == 0)) * (0.35 + 0.65 * t) - 0.16 * (i > 4)
                cs.append((dark(along(DAWN, max(0, min(k, 1) - 0.22)), 0.96), mixc(along(DAWN, min(1, k)), WHITE, 0.14)))
        n, vs = 8, [p for r in rings for p in r]
        fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rings) - 1) for j in range(n)]
        fs += [tuple(reversed(range(n))), tuple(range(len(vs) - n, len(vs)))]
        W.put(seg, vs, fs, cs, ramp=True)
        if light:
            loft(W, seg, lit_, WHITE, cls=True)

    def arch(a, b, bow, late=0.7):
        """from a to b in a high bow that hangs over at its end"""
        a, b = v3(a), v3(b)
        u = b - a
        n = Vector((-u.y, u.x, 0))
        return bez(a, a + u * 0.3 + n * bow * 0.8, a + u * late + n * bow * 1.3, b, 16)

    def drop(c, turn, r, d0, d1):
        """the stone at the wrist: a long drop of light in a gold frame, its point along the leading edge"""
        u = Vector((cos(rad(turn)), sin(rad(turn)), 0))
        n = Vector((-u.y, u.x, 0))
        ring = lambda k, z: [v3(c) + (u * x + n * y) * r * k + Vector((0, 0, z)) for x, y in ((2.1, 0), (0.9, 0.66), (0, 0.95), (-0.7, 0.66), (-1, 0), (-0.7, -0.66), (0, -0.95), (0.9, -0.66))]     # noqa: E731
        loft(W, "Outer", [ring(1.08, d0), ring(1.12, d1 - 0.1), ring(0.92, d1)], ORE, ramp=True)
        loft(W, "Outer", [ring(0.72, d1 - 0.08), ring(0.72, d1 + 0.05), ring(0.26, d1 + 0.2)], WHITE, cls=True)

    def fan(seg, rows, bow, d, e, *a, **kw):
        for p, q, w in rows:
            plume(seg, lifted(arch(p, q, bow), d, e), w, *a, **kw)
    if top:
        lance = [at(arch((2.4, 2.5), (6.3, 8.4), 0.13), i / 5) for i in range(6)]
        on = lambda t: at(lance, t)[:2]                                                             # noqa: E731
        fan("Outer", ((on(0.6), (8.6, 10.2), 0.74), (on(0.46), (11.0, 7.7), 0.84), (on(0.33), (9.9, 5.4), 0.84), (on(0.21), (11.0, 3.2), 0.88), (on(0.1), (9.2, 1.3), 0.82), ((2.7, 2.1), (8.4, -0.6), 0.78)),
            0.17, 0.1, 0.1, 0.26, 0.92, light=0.42)
        fan("Inner", (((1.9, 1.9), (6.9, -1.2), 0.74), ((1.4, 1.35), (5.2, -2.2), 0.68), ((0.95, 0.8), (3.6, -2.6), 0.56)), 0.15, -0.14, -0.14, 0.2, 0.86)
        fan("Outer", (((3.3, 4.0), (6.7, 7.4), 0.7), ((3.1, 3.4), (7.7, 5.9), 0.78), ((2.9, 2.8), (7.7, 4.0), 0.8), ((2.7, 2.3), (6.9, 2.0), 0.74)), 0.14, 0.42, 0.36, 0.14, 0.62, MIDDLE, 0.55)
        fan("Outer", (((2.6, 2.8), (5.0, 5.2), 0.58), ((2.6, 2.6), (5.4, 4.0), 0.62), ((2.5, 2.4), (5.0, 2.8), 0.58)), 0.1, 0.7, 0.6, 0.0, 0.2, SHORT)
        W.tube("Outer", lifted(lance, 0.3, 0.16), lambda t: 0.36 * (1 - t * t) + 0.03, lambda t, a: tuple(mixc(p, q, smooth(0.1, 0.9, t)) for p, q in zip(PLUM, ORE)), lambda t: 0.4 * (1 - t) + 0.07, BAR, sm=False, ramp=True)
        W.tube("Inner", bez((*S, 0.2), (0.7, 1.1, 0.22), (1.4, 1.8, 0.24), (*J, 0.2), 6), lambda t: 0.32 + 0.08 * t, PLUM, 0.3, BAR, sm=False, ramp=True)
        knob(W, "Inner", S, 0.38, ORE, 8)
        lathe(W, "Outer", (*J, 0), [(0.36, -0.12), (0.54, 0.04), (0.54, 0.8)], ORE, 6, sm=False, ramp=True)
        drop((2.5, 2.4), 60, 0.56, 0.6, 1.06)
    else:
        fan("Outer", (((2.1, -1.2), (6.9, -0.5), 0.58), ((2.0, -1.5), (7.0, -2.0), 0.62)), 0.14, 0.1, 0.1, 0.26, 0.92, light=0.42)
        fan("Outer", (((1.9, -1.2), (4.5, -1.0), 0.42), ((1.8, -1.5), (4.2, -2.3), 0.42)), 0.12, 0.38, 0.34, 0.06, 0.42, SHORT)
        for p, d in ((bez(J, (2.6, -4.3), (6.4, -4.4), (9.6, -2.6), 20), 0.26), (bez(J, (3.6, -3.1), (6.6, -3.3), (9.4, -1.3), 20), 0.34)):          # the two long ones of the tail
            plume("Outer", lifted(p, d, d - 1.7), 0.44, 0.2, 1.0, [(0.0, 0.3), (0.16, 0.86), (0.32, 1.0), (0.48, 0.84), (0.62, 0.6), (0.75, 0.42), (0.88, 0.24), (1.0, 0.04)], light=0.3)
        W.tube("Inner", bez((*S, 0.2), (0.8, -0.85, 0.2), (1.2, -1.05, 0.2), (*J, 0.2), 4), 0.26, PLUM, 0.24, BAR, sm=False, ramp=True)
        knob(W, "Inner", S, 0.33, ORE, 8)
        lathe(W, "Outer", (*J, 0), [(0.28, -0.08), (0.42, 0.04), (0.42, 0.56)], ORE, 8, sm=False, ramp=True)
        drop((1.72, -1.46), -25, 0.4, 0.34, 0.74)
    closed(W)


# the same numbers stand in WingMotion's STYLE
ww.SIZE.update(FirstLightWings=0.94)
ww.LOW.update(CanopyWings=(4, 0.95, 12), FirstLightWings=(4, 0.95, 12))
ww.BEAT.update(CanopyWings=("feather", 34, 26), FirstLightWings=("feather", 36, 28))
ww.STOP.update(CanopyWings=(36, 28), FirstLightWings=(40, 32))
ww.FOLD.update(CanopyWings=28, FirstLightWings=30)
ww.RISE.update(CanopyWings=6, FirstLightWings=6)

if __name__ == "__main__":
    ww.main()
