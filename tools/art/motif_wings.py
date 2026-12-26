"""motif_wings (2026-12-23, the owner: "its too literal, a rainbow wings literally has rainbows when it works with only motifs"):
a wing first, its theme only in the colours, the material, the cut of the edges and one small accent. No thing you could name
(no rainbow, cloud, bolt, moon, plane, planet, fan, harp).

T1 and T2 since 2026-12-25 (the owner: "Make sure all of the wing models are up to standerds too"): every feather is a closed body of its own, rooted on
the arm, in two or three rows, so that wing_bones.py can move each of them; apart() stops the build when two of them cut each other. T3: few, broad blades.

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


# ---- feathers of their own (2026-12-25): since every feather, flap and shard bends on its own bone, tiers 1, 2, 4 and 5 are no longer fused. Each one
# is a closed body that is rooted in the arm and lies over the next one like a roof tile; what belongs to it (shaft, hem, light) touches only it.
# Its pieces are named "#<number>", and apart() stops the build when two of them run through each other at rest.
ww.PAIR_CAP = 17000


def own(W, tag, draw):
    """runs draw() and gives every piece it drew the name of the feather it belongs to"""
    n = {k: len(g.p) for k, g in W.geos.items()}
    draw()
    for k, g in W.geos.items():
        g.p[n.get(k, 0):] = [(a, b, "#%s" % tag) for a, b, _ in g.p[n.get(k, 0):]]


def skin(W, seg, rings, col, cls=False):
    """a closed piece over rings of equal corner count, whose colours may break at any edge: col(i, j, r, p) = the (shade, light) of the face between the
    rings i, i + 1 and the corners j, j + 1, in its corner on ring r at place p (i = -1 and len - 1: the ends, j = 0)"""
    n, m = len(rings[0]), len(rings)
    fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]
    fs += [tuple(reversed(range(n))), tuple(range((m - 1) * n, m * n))]
    g = W.geo(seg, cls)
    k0, b = len(g.f), len(g.v)
    W.put(seg, [p for r in rings for p in r], fs, WHITE, cls=cls)
    for k in range(len(fs)):
        i, j = divmod(k, n) if k < n * (m - 1) else ((-1, 0) if k == n * (m - 1) else (m - 1, 0))
        g.c[k0 + k] = [mixc(*col(i, j, (v - b) // n, (v - b) % n), lit(g.n[k0 + k][0])) for v in g.f[k0 + k]]


def tile(path, lean):
    """places on a feather that leans: a share t along its shaft, x studs to the left of it, z studs off it. Its right edge comes toward the camera and lies
    over the next feather"""
    path = [v3(p) for p in path]

    def on(t, x, z=0.0):
        q = at(path, min(t + 0.03, 1)) - at(path, max(t - 0.03, 0))
        u = Vector((-q.y, q.x, 0)).normalized()
        return at(path, t) + u * x + Vector((0, 0, z - lean * x))
    return on


def climb(path, d, e, by=0.55):
    """the path from depth d at its root up (or down) to e, which it has reached a share `by` along"""
    n = len(path) - 1
    return [Vector((p.x, p.y, d + (e - d) * smooth(0, by, i / n))) for i, p in enumerate(path)]


def apart(tid, parts, layers, check=ww.check):
    check(tid, parts, layers)
    if not any(n[0] == "#" for p in parts for _, _, n in ww.PIECES[p["name"]]):
        return
    bad, zero = [], Vector()
    for name, bits in ww.bodies(parts).items():
        if name[-1:] == "R":                        # the mirror image
            continue
        own_ = {}
        for x in bits:
            if x.name[0] == "#":
                own_.setdefault(x.name, []).append(x)
        ks = list(own_)
        for i, x in enumerate(ks):
            for y in ks[i + 1:]:
                v = sum(ww.cuts(own_[x], own_[y], None, zero, 0.0).values())
                if v > 0.05:
                    bad.append("%s: %s and %s cut %.2f studs through each other" % (name, x, y, v))
    print("APART", tid, "FAIL" if bad else "PASS", *bad, sep="\n   " if bad else " ")
    assert ww.DRAFT or not bad, (tid, bad)


ww.check = apart


# T2: light through a prism: real feathers, the whole wing one run of the spectrum from its leading edge to the hem
PIVOT["PrismFeathers"] = dict(Top=((0.4, 0.12), (2.3, 2.05)), Bottom=((0.45, -0.75), (1.55, -1.4)))
PEARL = ((166, 160, 220), (255, 250, 255))
HUES = [rgb(h) for h in ("#FF3D74", "#FF7E33", "#FFC928", "#4FD565", "#1FBDEB", "#4C78FF", "#9A55FF", "#EE5ADC")]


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


VANE = [(0.0, 0.14), (0.1, 0.34), (0.3, 0.84), (0.5, 1.0), (0.7, 0.97), (0.84, 0.8), (0.93, 0.56), (1.0, 0.16)]        # half its width along the shaft


def plume(W, seg, a, b, x, w, d, e, sag=0.08, h=0.13, lean=0.22, barbs=8, pale=0.0, light=False):
    """a feather from a to b: d deep at its root, e at its tip; x: its place in the spectrum. A vane in barbs with a painted line between two of them and
    a lighter rim, nicked twice at its rear edge, on a shaft of pearl"""
    path = climb(bent(a, b, sag), d, e)
    on = tile(path, lean)
    long_ = (Vector(b) - Vector(a)).length
    ts, line_ = [0.06], [False]                     # rings along the shaft; line_: the strip that starts here is a painted line
    for i in range(barbs):
        t = 0.06 + 0.94 * (i + 1) / barbs
        ts += [t - 0.15 / barbs, t] if i < barbs - 1 else [t]
        line_ += [True, False] if i < barbs - 1 else [False]
    ACROSS = [(1, 0.34), (0.74, 0.8), (0.0, 1.0), (-0.74, 0.8), (-1, 0.34), (-1, -0.34), (-0.74, -0.8), (0.0, -1.0), (0.74, -0.8), (1, -0.34)]
    rings = []
    for k, t in enumerate(ts):
        r = []
        for s, z in ACROSS:
            q = t + min(0.95 * w / long_, 0.8 * (1 - t)) * abs(s) * smooth(-0.1, 0.25, t)       # the barbs run toward the tip
            wide = next(p[1] + (o[1] - p[1]) * (q - p[0]) / (o[0] - p[0]) for p, o in zip(VANE, VANE[1:]) if q <= o[0] + 1e-9)
            wide *= w * (0.8 if s > 0 else 1.0)
            if s == -1 and line_[k] and k in (2 * barbs - 9, 2 * barbs - 3):
                wide *= 0.82
            r.append(on(q, s * wide, z * h * (1 - 0.55 * t ** 3) * (0.6 + 0.4 * smooth(0, 0.3, t))))
        rings.append(r)

    def col(i, j, r, p):
        t, s = ts[r], ACROSS[p][0]
        c = spectrum(x + 0.13 * (t - 0.35) - 0.05 * s)
        c = mixc(mixc(dark(c, 0.6), (84, 40, 190), 0.3), c, smooth(0.05, 0.5, t))                 # deep under the coverts
        c = mixc(c, WHITE, pale + 0.3 * smooth(0.6, 1.0, t))
        c = mixc(c, mixc(dark(c, 0.66), (70, 40, 170), 0.2), 0.55 * smooth(0.1, 1.0, s) * (1 - smooth(0.55, 0.95, t)))        # the shadow of the feather over it
        if 0 <= i < len(line_) and line_[i]:
            c = mixc(dark(c, 0.74), (90, 50, 190), 0.1)
        elif j in (0, 3, 4, 5, 8, 9):
            c = mixc(c, WHITE, 0.3)
        return pair(c, 0.66, 0.1)
    skin(W, seg, rings, col)
    W.tube(seg, [on(t, 0) for t in (0.0, 0.2, 0.5, 0.97)], lambda t: 0.085 - 0.07 * t, PEARL, lambda t: h * (0.6 + 0.4 * smooth(0, 0.3, t) - 0.5 * t ** 3) + 0.03, BOX, sm=False, ramp=True)
    if light:
        W.tube(seg, [on(t, 0) for t in (0.52, 0.62, 0.74, 0.88)], lambda t: 0.012 + 0.034 * sin(pi * min(1.3 * t, 1)), WHITE, lambda t: h * (0.98 - 0.28 * t) + 0.055, BOX, sm=False, cls=True)


@ww.tier("PrismFeathers", tint=(120, 60, 190), extras=ww.mount(prism_back, one=True),
         glow={(ly, sg): (255, 250, 240) for ly in ("Top", "Bottom") for sg in ("Inner", "Outer")})
def prism(W):
    (S, J), top = PIVOT["PrismFeathers"][W.layer], W.layer == "Top"

    def row(seg, arm, feathers, x0, dx, d, e, dd, tag, **kw):
        """feathers = [(share along the arm, tip, half width)]: the first one d deep at its root and e at its tip, each next one dd less"""
        for k, (t, b, w) in enumerate(feathers):
            own(W, "%s%d" % (tag, k), lambda: plume(W, seg, at(arm, t)[:2], b, x0 + dx * k, w, d - 0.65 * dd * k, e - dd * k, **kw))
    if top:
        arm = bez((*S, 0.2), (0.75, 1.0, 0.2), (1.4, 1.75, 0.22), (*J, 0.2), 6)
        hand = bez((*J, 0.42), (2.75, 2.75, 0.44), (4.0, 4.62, 0.36), (6.1, 6.0, 0.2), 9)
        row("Outer", hand, ((0.6, (8.5, 6.3), 0.8), (0.42, (8.8, 4.3), 0.9), (0.27, (8.2, 2.25), 0.94), (0.14, (6.95, 0.35), 0.9), (0.03, (5.25, -1.15), 0.82)), 0.02, 0.13, 0.36, 0.58, 0.075, "a", light=True)
        row("Outer", hand, ((0.52, (6.75, 5.15), 0.5), (0.35, (6.6, 3.75), 0.56), (0.21, (6.05, 2.3), 0.58), (0.09, (5.15, 0.95), 0.56), (0.0, (4.0, 0.0), 0.5)), 0.05, 0.13, 0.61, 1.14, 0.085, "b", pale=0.12, h=0.1, barbs=6)
        row("Outer", hand, ((0.435, (5.1, 4.35), 0.32), (0.28, (4.75, 3.3), 0.36), (0.15, (4.25, 2.35), 0.38), (0.045, (3.65, 1.45), 0.36)), 0.08, 0.13, 0.69, 1.42, 0.075, "c", pale=0.34, h=0.08, barbs=4)
        row("Inner", arm, ((0.9, (3.8, -1.7), 0.72), (0.5, (2.05, -1.2), 0.56)), 0.7, 0.13, 0.04, -0.3, -0.14, "a", h=0.09, lean=0.05)
        row("Inner", arm, ((0.78, (2.75, -0.1), 0.46), (0.4, (1.75, -0.4), 0.42)), 0.72, 0.13, 0.28, 0.08, -0.08, "b", pale=0.2, h=0.07, barbs=5, lean=0.05)
        W.tube("Inner", arm, lambda t: 0.3 + 0.06 * t, PEARL, 0.26, SOFT, sm=False, ramp=True)
        W.tube("Outer", hand, lambda t: 0.36 - 0.29 * t, PEARL, lambda t: 0.38 - 0.22 * t ** 1.5, SOFT, sm=False, ramp=True)
        lathe(W, "Outer", (*J, 0), [(0.3, -0.1), (0.56, 0.06), (0.56, 0.7), (0.46, 0.84)], PEARL, 8, sm=False, ramp=True)
        gem(W, "Outer", J, 0.4, 0.9, 50, CUT)
        knob(W, "Inner", S, 0.36, PEARL, 8)
    else:
        arm = bez((*S, 0.2), (0.8, -0.85, 0.2), (1.15, -1.1, 0.2), (*J, 0.2), 4)
        hand = [Vector((*J, 0.34)), Vector((1.95, -1.3, 0.34)), Vector((2.6, -1.25, 0.32))]
        row("Outer", hand, ((0.75, (5.7, -1.6), 0.62), (0.4, (5.0, -3.2), 0.68), (0.05, (3.4, -4.2), 0.62)), 0.5, 0.15, 0.37, 0.36, 0.21, "a", light=True, h=0.11)
        row("Outer", hand, ((0.8, (4.1, -1.7), 0.38), (0.32, (3.6, -2.55), 0.42), (0.0, (2.6, -3.0), 0.38)), 0.52, 0.15, 0.585, 0.84, 0.17, "b", pale=0.2, h=0.08, barbs=5)
        row("Inner", arm, ((0.55, (1.8, -3.7), 0.52),), 0.96, 0, 0.1, -0.34, 0, "a", h=0.08)
        W.tube("Inner", arm, 0.24, PEARL, 0.22, SOFT, sm=False, ramp=True)
        W.tube("Outer", hand, lambda t: 0.24 - 0.12 * t, PEARL, lambda t: 0.28 - 0.08 * t, SOFT, sm=False, ramp=True)
        lathe(W, "Outer", (*J, 0), [(0.22, -0.06), (0.38, 0.06), (0.38, 0.54), (0.3, 0.64)], PEARL, 8, sm=False, ramp=True)
        gem(W, "Outer", J, 0.29, 0.68, -30, CUT)
        knob(W, "Inner", S, 0.32, PEARL, 8)


# T1: folded paper: every feather a sheet of its own, folded along its middle and twice more, its hem turned over so that the coloured back shows, with a star
# printed on it. The small feathers over the shoulder show the coloured side, their hems the white one
PIVOT["FeatherStarter"] = dict(Top=((0.4, 0.12), (2.3, 2.05)), Bottom=((0.45, -0.75), (1.55, -1.4)))
SHEET, TURNED = ((138, 152, 206), (255, 252, 242)), ((236, 90, 24), (255, 150, 52))
PAPER = [(0.0, (180, 176, 226)), (0.22, (240, 236, 246)), (0.45, (255, 249, 234)), (0.7, (255, 228, 180)), (0.9, (255, 186, 106))]
COLOURED = [(0.0, (214, 74, 40)), (0.35, (246, 116, 44)), (0.7, (255, 160, 62)), (1.0, (255, 196, 92))]
HEM = [(0.0, (255, 172, 70)), (0.5, (250, 124, 36)), (1.0, (228, 72, 34))]
WHITE_HEM = [(0.0, (255, 226, 178)), (0.5, (255, 246, 228)), (1.0, (255, 255, 250))]


def leaf(W, seg, a, b, w0, w1, d, e, stars=(), lean=0.24, back=False, th=0.13, fold=1.0):
    """a feather of folded paper from a to b, w0 and w1 half as wide at its root and its hem; stars = [(share of the way, size)]"""
    on = tile(climb([v3(a).lerp(v3(b), i / 10) for i in range(11)], d, e), lean)
    XS = (1.0, 0.5, 0.0, -0.5, -1.0)
    UP = {1.0: 0.1, 0.5: 0.0, 0.0: 0.2, -0.5: 0.0, -1.0: 0.1}                                   # how high the sheet stands over its middle plane there
    PINK = {1.0: 0.9, 0.5: 0.935, 0.0: 1.0, -0.5: 0.935, -1.0: 0.9}                             # and how far it reaches
    L = (Vector(b) - Vector(a)).length

    def up(t, x):
        x = max(min(x, 1.0), -1.0)
        k = next(i for i in range(4) if x >= XS[i + 1])
        f = (XS[k] - x) / 0.5
        return fold * (0.25 + 0.75 * t) * (UP[XS[k]] * (1 - f) + UP[XS[k + 1]] * f)
    wide = lambda t: (w0 + (w1 - w0) * t) * (0.86 + 0.14 * t)                                    # noqa: E731

    def sheet(ts, more, grow, col):
        rings = [[on(t * PINK[x], x * (wide(t) + grow) * (1 - 0.34 * smooth(0.86, 1.06, t) if more else 1), up(t, x) + s * (th / 2 + more)) for s, xs in ((1, XS), (-1, XS[::-1])) for x in xs] for t in ts]

        def c(i, j, r, p):
            x = (XS + XS[::-1])[p]
            v = UP[x] * 5 if p < 5 else 1 - UP[x] * 5                                            # 1 on a ridge, 0 in a fold: behind it is the other way round
            q = along(col, (ts[r] - ts[0]) / (ts[-1] - ts[0]) if more else ts[r])
            q = mixc(mixc(dark(q, 0.8), (120, 110, 214), 0.0 if back or more else 0.26), q, smooth(0.0, 0.75, v))      # soft shade in the fold
            return pair(q, 0.74, 0.1, (110, 60, 150))
        skin(W, seg, rings, c)
    sheet((0.0, 0.2, 0.45, 0.68, 0.9), 0.0, 0.0, COLOURED if back else PAPER)
    sheet((0.85, 0.925, 1.0), 0.045, 0.03, WHITE_HEM if back else HEM)
    ink = (pair((255, 238, 200), 0.8, 0.1) if back else pair((250, 132, 50), 0.8, 0.0))
    for t0, r in stars:                             # printed on both sides, its middle on the fold
        pts = [(t0 + q * cos(pi * i / 5) / L, q * sin(pi * i / 5) / wide(t0)) for i, q in ((i, r * (1 if i % 2 == 0 else 0.46)) for i in range(10))]
        vs = [on(t, x * wide(t0), up(t, x) + s * (th / 2 + 0.022)) for s in (1, -1) for t, x in pts]
        half = [(0, 1, 2, 3, 4, 5), (5, 6, 7, 8, 9, 0)]
        fs = half + [tuple(10 + i for i in reversed(f)) for f in half] + [((i + 1) % 10, i, 10 + i, 10 + (i + 1) % 10) for i in range(10)]
        W.put(seg, vs, fs, ink, ramp=True)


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


@ww.tier("FeatherStarter", tint=(90, 100, 170), extras=ww.mount(paper_back, one=True), glow={})
def paper_(W):
    (S, J), top = PIVOT["FeatherStarter"][W.layer], W.layer == "Top"
    SPAR = [(-1, -0.7), (1, -0.7), (0.15, 1)]

    def fan(tag, a0, a1, lengths, r0, grow, d, dd, e, stars, **kw):
        """feathers round the wrist, from the angle a0 to a1"""
        n = len(lengths)
        half = rad(abs(a1 - a0) / n / 2)
        for k, r in enumerate(lengths):
            a = rad(a0 + (a1 - a0) * (k + 0.5) / n)
            u = Vector((cos(a), sin(a)))
            own(W, "%s%d" % (tag, k), lambda: leaf(W, "Outer", Vector(J) + u * r0, Vector(J) + u * r, 0.8 * r0 * math.tan(half), grow * r * math.tan(half), d - dd * k, e - dd * k,
                                                   stars[k % len(stars)], **kw))
    if top:
        fan("a", 40, -78, (6.95, 6.45, 5.7, 5.0, 4.35, 3.7), 0.2, 1.12, 0.55, 0.082, 0.68, stars=([(0.68, 0.36)],))
        fan("b", 30, -72, (3.5, 3.3, 3.05, 2.75, 2.45), 0.2, 1.1, 0.73, 0.09, 1.22, back=True, stars=([(0.62, 0.2)],), th=0.1, fold=0.7)
        for k, (a, b, w) in enumerate((((1.65, 1.66), (3.05, 0.5), 0.5), ((1.3, 1.42), (2.95, -0.55), 0.52), ((0.98, 1.15), (2.45, -1.35), 0.46))):
            own(W, "a%d" % k, lambda: leaf(W, "Inner", a, b, 0.12, w, 0.14 - 0.02 * k, -0.24 - 0.055 * k, [(0.6, 0.2)], th=0.1, fold=0.6))
        W.tube("Inner", [(*S, 0.2), (0.95, 1.2, 0.2), (*J, 0.2)], lambda t: 0.32, SHEET, 0.26, SPAR, sm=False, ramp=True)
        W.tube("Outer", [(*J, 0.42), (4.6, 3.95, 0.45), (6.4, 5.2, 0.45), (7.75, 6.2, 0.42)], lambda t: 0.36 - 0.26 * t ** 2, TURNED, lambda t: 0.4 - 0.26 * t, SPAR, sm=False, ramp=True)
        knob(W, "Inner", S, 0.38, SHEET, 6)
        for t in (0.3, 0.52, 0.74):                 # strips of tape round the spar
            q = [at([Vector((*J, 0.42)), Vector((4.6, 3.95, 0.45)), Vector((6.4, 5.2, 0.45)), Vector((7.75, 6.2, 0.42))], t + k) for k in (-0.022, 0.022)]
            W.tube("Outer", q, 0.4 - 0.26 * t ** 2, SHEET, 0.44 - 0.26 * t, SPAR, sm=False, ramp=True)
        rosette(W, "Outer", J, 0.62, 0.92)
        lathe(W, "Outer", (*J, 0), [(0.4, -0.14), (0.5, -0.04), (0.5, 0.8)], TURNED, 8, sm=False, ramp=True)
    else:
        fan("a", -5, -64, (4.2, 4.05, 3.85, 3.6), 0.16, 1.1, 0.28, 0.085, 0.3, stars=([(0.64, 0.24)],), th=0.11, fold=0.8)
        fan("b", -8, -60, (2.15, 2.05, 1.9), 0.16, 1.08, 0.46, 0.1, 0.76, back=True, stars=([(0.62, 0.15)],), th=0.09, fold=0.6)
        W.tube("Inner", [(*S, 0.2), (0.85, -0.9, 0.2), (*J, 0.2)], 0.25, SHEET, 0.22, SPAR, sm=False, ramp=True)
        W.tube("Outer", [(*J, 0.36), (3.4, -1.55, 0.4), (5.9, -1.95, 0.36)], lambda t: 0.27 - 0.24 * t, TURNED, lambda t: 0.3 - 0.24 * t, SPAR, sm=False, ramp=True)
        knob(W, "Inner", S, 0.33, SHEET, 6)
        rosette(W, "Outer", J, 0.45, 0.64, 7)
        lathe(W, "Outer", (*J, 0), [(0.32, -0.12), (0.38, -0.04), (0.38, 0.5)], TURNED, 8, sm=False, ramp=True)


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
