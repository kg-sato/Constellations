"""motif_wings (2026-12-23, the owner: "its too literal, a rainbow wings literally has rainbows when it works with only motifs"):
a wing first, its theme only in the colours, the material, the cut of the edges and one small accent. No thing you could name
(no rainbow, cloud, bolt, moon, plane, planet, fan, harp) and no accurate feathers either: few, broad, thick blades.

blender.exe -b --factory-startup -P tools/art/motif_wings.py -- [Id ...] [norender] [quick] [draft]

Same contract, tools and checks as wild_wings.py, which builds these; Magma and Astral stay as they are there.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wild_wings as ww  # noqa: E402
from wild_wings import *  # noqa: E402,F403


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def dark(c, k):
    return tuple(v * k for v in c)


def pair(c, k=0.62, lift=0.2, tint=(60, 40, 140)):
    """a colour as (in the shade, in the light)"""
    return mixc(dark(c, k), tint, 0.18), mixc(c, WHITE, lift)


def along(stops, t):
    """the colour (or pair of colours) a share t along stops = [(share, colour)]"""
    for (a, p), (b, q) in zip(stops, stops[1:]):
        if t <= b:
            k = min(max((t - a) / max(b - a, 1e-6), 0), 1)
            return mixc(p, q, k) if isinstance(p[0], (int, float)) else tuple(mixc(x, y, k) for x, y in zip(p, q))
    return stops[-1][1]


def blade(W, seg, path, prof, col, off=0.88, cls=False):
    """one cut blade along `path`: prof = [(share of the way, half width to its left, to its right, height of the ridge, of the rim)], a negative
    half width puts that edge past the middle; col = f(share, across -1..1) -> (shade, light). The facet on the right is `off` times as light."""
    path, rings, cs = [v3(p) for p in path], [], []
    for t, l, r, h, e in prof:
        p, q = at(path, t), (at(path, min(t + 0.02, 1)) - at(path, max(t - 0.02, 0)))
        n = Vector((-q.y, q.x, 0)).normalized()
        a, b = p + n * l, p - n * r
        m, z = a.lerp(b, 0.5), Vector((0, 0, 1))
        rings.append([a - z * e, a + z * e, m + z * h, b + z * e, b - z * e, m - z * h])
        cs += [col(t, s) for s in (1, 1, 0, -1, -1, 0)]
    n, vs = 6, [p for r in rings for p in r]
    fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rings) - 1) for j in range(n)]
    fs += [tuple(reversed(range(n))), tuple(range(len(vs) - n, len(vs)))]
    g = seg if isinstance(seg, Geo) else W.geo(seg, cls)
    k0 = len(g.f)
    W.put(seg, vs, fs, cs, ramp=True, cls=cls)
    for k in range(len(fs) - 2):
        if k % n in (2, 3, 4):
            g.c[k0 + k] = [dark(c, off) for c in g.c[k0 + k]]


def slab_(W, seg, path, prof, col, bev=0.2, off=1.0, cls=False):
    """a broad slab along `path` with a bevel all round: prof = [(share, half width left, right, half thickness)]; col = f(share, across) -> pair"""
    path, vs, cs = [v3(p) for p in path], [], []
    for t, l, r, h in prof:
        p, q = at(path, t), (at(path, min(t + 0.02, 1)) - at(path, max(t - 0.02, 0)))
        n = Vector((-q.y, q.x, 0)).normalized()
        b = min(bev, 0.42 * (l + r))
        for x, z, a in ((l, -0.35, 1), (l, 0.35, 1), (l - b, 1, 0.8), (b - r, 1, -0.8), (-r, 0.35, -1), (-r, -0.35, -1), (b - r, -1, -0.8), (l - b, -1, 0.8)):
            vs.append(p + n * x + Vector((0, 0, z * h)))
            cs.append(col(t, a))
    n, m = 8, len(prof)
    fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]
    fs += [tuple(reversed(range(n))), tuple(range(len(vs) - n, len(vs)))]
    W.put(seg, vs, fs, cs, ramp=True, cls=cls)


def vein(W, seg, path, kinks, w, h, w1=0.02, cls=True):
    """light in a blade, seen on both faces: kinks = [(share of the way, studs to the left)], from w wide to w1"""
    path, pts = [v3(p) for p in path], []
    for t, x in kinks:
        p, q = at(path, t), (at(path, min(t + 0.02, 1)) - at(path, max(t - 0.02, 0)))
        pts.append(p + Vector((-q.y, q.x, 0)).normalized() * x)
    W.tube(seg, pts, lambda t: w + (w1 - w) * t, WHITE, h, BOX, sm=False, cls=cls)


def crystal(W, seg, path, prof, col, table=0.42, off=(1.12, 1.0, 0.74), cls=False):
    """a long cut stone along `path`: prof = [(share, half width, half thickness)]; on each side a flat table between two bevels, which are `off` as light"""
    path, vs, cs = [v3(p) for p in path], [], []
    for t, w, h in prof:
        p, q = at(path, t), (at(path, min(t + 0.02, 1)) - at(path, max(t - 0.02, 0)))
        n = Vector((-q.y, q.x, 0)).normalized()
        for x, z in ((1, 0), (table, 1), (-table, 1), (-1, 0), (-table, -1), (table, -1)):
            vs.append(p + n * x * w + Vector((0, 0, z * h)))
            cs.append(col(t))
    n, m = 6, len(prof)
    fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]
    fs += [tuple(reversed(range(n))), tuple(range(len(vs) - n, len(vs)))]
    g = W.geo(seg, cls)
    k0 = len(g.f)
    W.put(seg, vs, fs, cs, ramp=True, cls=cls)
    for k in range(len(fs) - 2):
        f = off[(0, 1, 2, 2, 1, 0)[k % n]]
        g.c[k0 + k] = [tuple(min(255, v * f) for v in c) for c in g.c[k0 + k]]


def knob(W, seg, c, r, col, n=8, d=0.2):
    """the round end of an arm: it sits on the pivot, so the joint holds at any angle"""
    lathe(W, seg, (c[0], c[1], d), [(r * a, r * b) for a, b in ((0.35, -0.94), (0.8, -0.6), (1.0, -0.12), (1.0, 0.12), (0.8, 0.6), (0.35, 0.94))], col, n, sm=False, ramp=True)


def cups(W, g, top, low, col, r=0.36, r2=0.32, n=8):
    """the back's half of both shoulders"""
    for p, q in ((top, r), (low, r2)):
        lathe(W, g, p, [(q * 0.8, -0.1 - p.z), (q * 1.22, -q * 0.95), (q * 1.28, -q * 0.35), (q * 1.02, -q * 0.12)], col, n, sm=False, ramp=True)


def quill(w, h=0.24, e=0.09, tip=0.55, root=0.5, slim=0.86):
    """the outline of a broad blade: narrow at the root, widest past the middle, cut to a point that lies toward its leading edge"""
    return [(0.0, w * root, w * root, h * 0.8, e), (0.16, w * 0.8, w * 0.8, h, e), (0.42, w * 0.98, w * 0.98, h, e), (0.68, w, w, h * 0.95, e),
            (0.86, w * 0.94, w * slim * 0.7, h * 0.7, e * 0.9), (1.0, w * tip, w * (0.06 - tip), h * 0.16, e * 0.3)]


def bent(a, b, sag):
    """a gentle bow from a to b; sag > 0: it hangs to the right of the way"""
    a, b = v3(a), v3(b)
    u = b - a
    n = Vector((u.y, -u.x, 0)) * sag
    return bez(a, a + u * 0.33 - n * 0.9, a + u * 0.7 - n * 0.7, b, 14)


def gem(W, seg, c, r, d, turn, cols, light=0.22, long=1.3):
    """a cut stone on the pivot c, `r` wide, its long way along `turn` degrees, from depth d up: every facet of its crown has a colour of `cols`; the
    table on top is light, and small: in the game it blooms"""
    u = Vector((cos(rad(turn)), sin(rad(turn)), 0))
    n, c, up = Vector((-u.y, u.x, 0)), Vector((c[0], c[1], 0)), Vector((0, 0, 1))
    ring = lambda k, z: [c + (u * a * long + n * b) * r * k + up * (d + z * r) for a, b in circle(len(cols))]     # noqa: E731
    rings = [ring(0.86, -0.5), ring(1.0, 0.0), ring(light + 0.06, 0.5)]
    m, vs = len(cols), [p for q in rings for p in q]
    fs = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in (0, 1) for j in range(m)]
    W.put(seg, vs, fs + [tuple(reversed(range(m))), tuple(range(2 * m, 3 * m))], [*cols, *cols, cols[0], cols[0]], ramp=True, each=True)
    loft(W, seg, [ring(light, 0.4), ring(light, 0.56)], WHITE, cls=True)


def lifted(path, d, e=None):
    return [Vector((p.x, p.y, d + ((e if e is not None else d) - d) * i / (len(path) - 1))) for i, p in enumerate(path)]


# T2: light through a prism: broad cut blades, the whole wing one run of the spectrum from its leading edge to the hem
PIVOT["PrismFeathers"] = dict(Top=((0.4, 0.12), (2.3, 2.05)), Bottom=((0.45, -0.75), (1.55, -1.4)))
PEARL = ((166, 160, 220), (255, 250, 255))
HUES = [rgb(h) for h in ("#FF4D7E", "#FF8A3C", "#FFD23F", "#5FDB6E", "#2FC6EE", "#5B86FF", "#A063FF", "#F06BE0")]


def spectrum(x):
    """0 = the leading edge, 1 = the last blade"""
    x = min(max(x, 0), 0.9999) * (len(HUES) - 1)
    return mixc(HUES[int(x)], HUES[int(x) + 1], x - int(x))


CUT = [pair(mixc(spectrum(x), WHITE, 0.18), 0.7, 0.3) for x in (0.0, 0.2, 0.42, 0.58, 0.74, 0.9)]


def prism_back(W, g, s, top, low):
    if s:
        cups(W, g, top, low, PEARL)
    else:
        ring = lambda k, d: [(0.7 * k * x, -0.3 + 0.86 * k * z, d) for x, z in ((-0.5, 1), (0.5, 1), (1, 0.4), (1, -0.4), (0.5, -1), (-0.5, -1), (-1, -0.4), (-1, 0.4))]     # noqa: E731
        loft(W, g, [ring(1.0, -0.36), ring(1.0, 0.06), ring(0.8, 0.22)], PEARL, ramp=True)


@ww.tier("PrismFeathers", tint=(120, 60, 190), one=True, extras=ww.mount(prism_back, one=True),
         glow={(ly, sg): (255, 250, 240) for ly in ("Top", "Bottom") for sg in ("Inner", "Outer")})
def prism(W):
    (S, J), top = PIVOT["PrismFeathers"][W.layer], W.layer == "Top"

    def feather(seg, a, b, x, w, d, sag=0.07, fade=0.5, h=0.2, span=0.12, e=None):
        """x: its place in the spectrum; the colour runs on by `span` toward the tip and pales toward the root"""
        def col(t, s):
            return pair(mixc(spectrum(x + span * (t - 0.4) - s * 0.03), WHITE, fade * smooth(0.62, 0.02, t)))
        slab_(W, seg, lifted(bent(a, b, sag), d, e), [(0, w * 0.5, w * 0.5, h * 0.8), (0.2, w * 0.84, w * 0.84, h), (0.52, w, w, h), (0.74, w * 0.96, w * 0.9, h * 0.92), (0.88, w * 0.8, w * 0.42, h * 0.75), (1.0, w * 0.42, -w * 0.26, h * 0.45)], col)
    if top:
        for k, (a, b, w) in enumerate((((3.75, 3.25), (8.5, 6.3), 0.78), ((3.45, 2.95), (8.8, 4.25), 0.86), ((3.15, 2.6), (8.2, 2.2), 0.88), ((2.9, 2.2), (6.9, 0.3), 0.84), ((2.6, 1.9), (5.2, -1.15), 0.76))):
            feather("Outer", a, b, 0.02 + 0.13 * k, w, 0.06 + 0.036 * k, h=0.2 - 0.012 * k)
        for k, (a, b, w) in enumerate((((1.98, 1.72), (3.78, -1.68), 0.7), ((1.2, 1.05), (2.0, -1.12), 0.56))):
            feather("Inner", a, b, 0.7 + 0.13 * k, w, -0.245 + 0.14 * k, h=0.1 + 0.02 * k)
        for k, (a, b, w) in enumerate((((3.6, 3.4), (6.1, 4.85), 0.52), ((3.2, 2.95), (6.0, 3.35), 0.58), ((2.85, 2.45), (5.4, 1.9), 0.56), ((2.55, 2.05), (4.4, 0.7), 0.5))):
            feather("Outer", a, b, 0.05 + 0.13 * k, w, 0.38 + 0.03 * k, fade=0.72, h=0.15)
        for k, (a, b, w) in enumerate((((1.75, 1.75), (2.85, 0.05), 0.46), ((1.15, 1.2), (1.8, -0.35), 0.42))):
            feather("Inner", a, b, 0.72 + 0.13 * k, w, -0.13 + 0.2 * k, fade=0.72, h=0.09 + 0.02 * k)
        W.tube("Inner", bez((*S, 0.2), (0.75, 1.0, 0.2), (1.4, 1.75, 0.22), (*J, 0.2), 6), lambda t: 0.3 + 0.06 * t, PEARL, 0.26, SOFT, sm=False, ramp=True)
        W.tube("Outer", bez((*J, 0.42), (2.75, 2.75, 0.44), (4.0, 4.62, 0.36), (6.1, 6.0, 0.2), 9), lambda t: 0.36 - 0.29 * t, PEARL, lambda t: 0.3 - 0.18 * t, SOFT, sm=False, ramp=True)
        lathe(W, "Outer", (*J, 0), [(0.3, -0.1), (0.56, 0.06), (0.56, 0.6), (0.46, 0.72)], PEARL, 8, sm=False, ramp=True)
        gem(W, "Outer", J, 0.4, 0.78, 50, CUT)
        knob(W, "Inner", S, 0.36, PEARL, 8)
    else:
        for k, (a, b, w) in enumerate((((2.1, -1.3), (5.7, -1.6), 0.62), ((1.95, -1.55), (5.0, -3.2), 0.66), ((1.7, -1.75), (3.4, -4.2), 0.6))):
            feather("Outer", a, b, 0.5 + 0.15 * k, w, 0.12 + 0.03 * k, h=0.17)
        feather("Inner", (1.0, -1.1), (1.8, -3.7), 0.96, 0.5, -0.06, h=0.1, e=-0.38)
        for k, (a, b, w) in enumerate((((1.9, -1.35), (3.7, -1.65), 0.32), ((1.7, -1.55), (3.1, -2.45), 0.32))):
            feather("Outer", a, b, 0.52 + 0.15 * k, w, 0.4 - 0.04 * k, fade=0.72, h=0.14)
        W.tube("Inner", bez((*S, 0.2), (0.8, -0.85, 0.2), (1.15, -1.1, 0.2), (*J, 0.2), 4), 0.24, PEARL, 0.22, SOFT, sm=False, ramp=True)
        lathe(W, "Outer", (*J, 0), [(0.22, -0.06), (0.38, 0.06), (0.38, 0.54), (0.3, 0.64)], PEARL, 8, sm=False, ramp=True)
        gem(W, "Outer", J, 0.29, 0.68, -30, CUT)
        knob(W, "Inner", S, 0.32, PEARL, 8)


# T1: one sheet folded back and forth: a pleated wing on a folded spar, its hem turned over so that the coloured back shows
PIVOT["FeatherStarter"] = dict(Top=((0.4, 0.12), (2.3, 2.05)), Bottom=((0.45, -0.75), (1.55, -1.4)))
SHEET, TURNED = ((138, 152, 206), (255, 252, 242)), ((236, 90, 24), (255, 150, 52))


def pleated(W, seg, c, rays, d, th=0.13, hem=0.86, fold=0.05):
    """a thick sheet folded along rays = [(degrees, length, way out of the plane at the hem)] from c; past `hem` it is turned over: double, in colour"""
    c = Vector((c[0], c[1], d))
    way = [Vector((cos(rad(a)), sin(rad(a)), 0)) for a, _, _ in rays]
    n = len(rays)
    for (k0, k1, t, col) in ((0.03, hem + 0.03, th, SHEET), (hem, 1.0, th + fold, TURNED)):
        vs, fs = [], []
        for z in (1, -1):
            for k in (k0, k1):
                vs += [c + u * r * k + Vector((0, 0, q * k + z * t)) for u, (_, r, q) in zip(way, rays)]
        F = lambda s, k, i: (0 if s > 0 else 2 * n) + k * n + i                                # noqa: E731
        for i in range(n - 1):
            fs += [(F(1, 0, i), F(1, 1, i), F(1, 1, i + 1), F(1, 0, i + 1)), (F(-1, 0, i + 1), F(-1, 1, i + 1), F(-1, 1, i), F(-1, 0, i)),
                   (F(1, 1, i), F(-1, 1, i), F(-1, 1, i + 1), F(1, 1, i + 1)), (F(1, 0, i + 1), F(-1, 0, i + 1), F(-1, 0, i), F(1, 0, i))]
        fs += [(F(1, 0, 0), F(-1, 0, 0), F(-1, 1, 0), F(1, 1, 0)), (F(1, 1, n - 1), F(-1, 1, n - 1), F(-1, 0, n - 1), F(1, 0, n - 1))]
        W.put(seg, vs, fs, col, ramp=True)


def folds(a0, a1, n, length, amp):
    """n pleats between two angles: 2 n + 1 rays, every second one a valley, a little shorter; length = f(share)"""
    return [(a0 + (a1 - a0) * i / (2 * n), length(i / (2 * n)) * (0.93 if i % 2 else 1.0), amp * (-1 if i % 2 else 1)) for i in range(2 * n + 1)]


def rosette(W, seg, c, r, d, n=9):
    """the pin: a paper rosette"""
    c, vs = Vector((c[0], c[1], d)), []
    for i in range(2 * n):
        a = pi * i / n
        k = r * (1 if i % 2 else 0.92)
        vs += [c + Vector((k * cos(a), k * sin(a), 0.16 if i % 2 else 0.02)), c + Vector((k * cos(a), k * sin(a), -0.22))]
    vs += [c + Vector((0, 0, 0.3)), c - Vector((0, 0, 0.22))]
    m, fs = 4 * n, []
    for i in range(2 * n):
        j = (i + 1) % (2 * n)
        fs += [(2 * i, 2 * j, m), (2 * j + 1, 2 * i + 1, m + 1), (2 * i, 2 * i + 1, 2 * j + 1, 2 * j)]
    W.put(seg, vs, fs, TURNED, ramp=True)


def paper_back(W, g, s, top, low):
    if s:
        cups(W, g, top, low, SHEET)
    else:
        sq = lambda k, d: [(0.46 * k * x, -0.32 + 0.46 * k * z, d) for x, z in ((0, 1), (1, 0), (0, -1), (-1, 0))]     # noqa: E731
        ring = lambda k, d: [(0.66 * k * x, -0.3 + 0.86 * k * z, d) for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))]     # noqa: E731
        loft(W, g, [ring(1.0, -0.36), ring(1.0, 0.08)], SHEET, ramp=True)
        loft(W, g, [sq(0.45, 0.0), sq(0.45, 0.62)], TURNED, ramp=True)       # one small folded square holds the four arms
        loft(W, g, [sq(1.0, 0.61), sq(1.0, 0.7), sq(0.04, 0.86)], TURNED, ramp=True)


@ww.tier("FeatherStarter", tint=(90, 100, 170), one=True, extras=ww.mount(paper_back, one=True), glow={})
def paper_(W):
    (S, J), top = PIVOT["FeatherStarter"][W.layer], W.layer == "Top"
    SPAR = [(-1, -0.7), (1, -0.7), (0.15, 1)]
    if top:
        ends = [(0, 6.6), (0.18, 6.7), (0.4, 5.9), (0.65, 4.7), (0.85, 3.9), (1, 3.5)]
        size = lambda t: next(a[1] + (b[1] - a[1]) * (t - a[0]) / (b[0] - a[0]) for a, b in zip(ends, ends[1:]) if t <= b[0])      # noqa: E731
        pleated(W, "Outer", J, folds(37, -76, 6, size, 0.16), 0.42, 0.12)
        pleated(W, "Inner", (0.9, 0.75), [(a, r, q - 0.26) for a, r, q in folds(26, -56, 3, lambda t: 1.6 + 1.1 * t, 0.08)], -0.03, 0.08)
        W.tube("Inner", [(*S, 0.2), (0.95, 1.2, 0.2), (*J, 0.2)], lambda t: 0.32, SHEET, 0.26, SPAR, sm=False, ramp=True)
        W.tube("Outer", [(*J, 0.42), (4.6, 3.95, 0.45), (6.4, 5.2, 0.45), (7.75, 6.2, 0.42)], lambda t: 0.36 - 0.26 * t ** 2, TURNED, lambda t: 0.4 - 0.26 * t, SPAR, sm=False, ramp=True)
        knob(W, "Inner", S, 0.38, SHEET, 6)
        rosette(W, "Outer", J, 0.62, 0.72)
        lathe(W, "Outer", (*J, 0), [(0.3, -0.1), (0.34, 0.0), (0.34, 0.6)], TURNED, 8, sm=False, ramp=True)
    else:
        pleated(W, "Outer", J, folds(-7, -62, 4, lambda t: 4.2 - 0.6 * t, 0.16), 0.32, 0.12)
        W.tube("Inner", [(*S, 0.2), (0.85, -0.9, 0.2), (*J, 0.2)], 0.25, SHEET, 0.22, SPAR, sm=False, ramp=True)
        W.tube("Outer", [(*J, 0.36), (3.4, -1.55, 0.4), (5.9, -1.95, 0.36)], lambda t: 0.27 - 0.24 * t, TURNED, lambda t: 0.3 - 0.24 * t, SPAR, sm=False, ramp=True)
        knob(W, "Inner", S, 0.33, SHEET, 6)
        rosette(W, "Outer", J, 0.45, 0.64, 7)
        lathe(W, "Outer", (*J, 0), [(0.24, -0.06), (0.27, 0.0), (0.27, 0.5)], TURNED, 8, sm=False, ramp=True)


# T3: a storm at night: swept blades, dark at the root and electric at the tip, cut with one hard step; the light runs in them as jagged veins
PIVOT["ThunderWings"] = dict(Top=((0.4, 0.12), (2.45, 2.3)), Bottom=((0.45, -0.75), (1.6, -1.45)))
STORM = [(0.0, ((14, 14, 46), (54, 60, 138))), (0.45, ((18, 40, 140), (48, 104, 240))), (0.78, ((16, 110, 220), (64, 196, 255))), (1.0, ((84, 224, 252), (200, 252, 255)))]
IRON = ((16, 16, 44), (92, 100, 168))


def storm_back(W, g, s, top, low):
    if s:
        cups(W, g, top, low, IRON, n=6)
    else:
        ring = lambda k, d: [(0.72 * k * x, -0.3 + 0.95 * k * z, d) for x, z in ((0, 1.05), (0.9, 0.62), (1, -0.1), (0.45, -0.7), (0, -1.15), (-0.45, -0.7), (-1, -0.1), (-0.9, 0.62))]     # noqa: E731
        loft(W, g, [ring(1.0, -0.36), ring(1.0, 0.04), ring(0.7, 0.26)], IRON, ramp=True)


@ww.tier("ThunderWings", tint=(28, 25, 68), one=True, extras=ww.mount(storm_back, one=True),
         glow={(ly, sg): (150, 244, 255) for ly in ("Top", "Bottom") for sg in ("Inner", "Outer")})
def thunder_(W):
    (S, J), top = PIVOT["ThunderWings"][W.layer], W.layer == "Top"

    def cutter(seg, a, b, w, d, h, light, e=None):
        path = lifted(bent(a, b, 0.02), d, e)
        prof = [(0.0, w * 0.55, w * 0.6, h * 0.9, 0.08), (0.46, w * 0.86, w * 1.45, h, 0.08), (0.53, w * 0.82, w * 0.5, h * 0.95, 0.08),
                (0.75, w * 0.56, w * 0.98, h * 0.8, 0.07), (0.81, w * 0.48, w * 0.3, h * 0.75, 0.07), (1.0, w * 0.1, w * -0.06, 0.05, 0.02)]
        blade(W, seg, path, prof, lambda t, s: along(STORM, t), 0.8)
        if light:                                   # one thin short crack (the owner, 2026-12-23: "Thunderbolt needs less effects like that")
            vein(W, seg, path, [(0.34, 0.1 * w), (0.47, 0.22 * w), (0.52, -0.12 * w), (0.68, 0.04 * w)], 0.055, h + 0.04)
    CUT = [(-1, 0), (-0.55, -0.9), (0.55, -0.9), (1, 0), (0.55, 0.9), (-0.55, 0.9)]
    if top:
        for k, (a, b, w) in enumerate((((4.0, 3.6), (8.9, 7.0), 0.62), ((3.6, 3.05), (9.3, 4.7), 0.68), ((3.3, 2.65), (8.7, 2.4), 0.7), ((3.0, 2.3), (7.3, 0.2), 0.66), ((2.7, 2.0), (5.5, -1.5), 0.6))):
            cutter("Outer", a, b, w, 0.06 + 0.03 * k, 0.26 - 0.015 * k, k < 4)
        for k, (a, b, w) in enumerate((((1.9, 1.62), (3.84, -1.82), 0.5), ((1.15, 0.95), (2.02, -1.3), 0.46))):
            cutter("Inner", a, b, w, -0.1 + 0.12 * k, 0.14 - 0.02 * k, False, e=-0.27 + 0.3 * k)
        W.tube("Inner", [(*S, 0.2), (1.02, 1.42, 0.22), (1.62, 1.32, 0.24), (*J, 0.2)], 0.34, IRON, 0.3, CUT, sm=False, ramp=True)
        knob(W, "Inner", S, 0.4, IRON, 6)
        W.tube("Outer", [(*J, 0.42), (3.15, 3.85, 0.5), (4.05, 3.7, 0.5), (5.9, 5.75, 0.36)], lambda t: 0.42 - 0.38 * t, IRON, lambda t: 0.36 - 0.28 * t, CUT, sm=False, ramp=True)
        lathe(W, "Outer", (*J, 0), [(0.34, -0.1), (0.56, 0.06), (0.56, 0.6), (0.3, 0.84)], IRON, 6, sm=False, ramp=True)
    else:
        for k, (a, b, w) in enumerate((((2.2, -1.35), (6.2, -1.7), 0.52), ((2.0, -1.65), (5.3, -3.6), 0.52), ((1.75, -1.85), (3.4, -4.5), 0.46))):
            cutter("Outer", a, b, w, 0.08 + 0.03 * k, 0.22, False)
        W.tube("Inner", [(*S, 0.2), (0.85, -0.7, 0.2), (1.05, -1.2, 0.2), (*J, 0.2)], 0.27, IRON, 0.24, CUT, sm=False, ramp=True)
        knob(W, "Inner", S, 0.33, IRON, 6)
        lathe(W, "Outer", (*J, 0), [(0.26, -0.06), (0.42, 0.06), (0.42, 0.52), (0.22, 0.7)], IRON, 6, sm=False, ramp=True)


ww.SIZE.update(PrismFeathers=0.99, ThunderWings=0.938)
ww.LOW.update(PrismFeathers=(4, 0.95, 14), FeatherStarter=(4, 0.95, 17), ThunderWings=(4, 0.92, 14))

if __name__ == "__main__":
    ww.main()
