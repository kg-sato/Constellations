"""motif_wings_d (2026-12-25): the wings of sections 13 and 15. A real wing first, the theme only in colour, material, edge and light; the bar is
Magma (7) and Astral (12) in wild_wings.py, whose tools and checks these use.

blender.exe -b --factory-startup -P tools/art/motif_wings_d.py -- [Id ...] [norender] [quick] [draft]

T13 Sandglass: a falcon's long sharp wing. Blades of amber glass, dark bronze at the root, laid like tiles; a thread of sand runs out of each shaft and
widens into the glowing tip. Copper arm and shafts, a line of turquoise light along every blade. T15 Starsea: the fin of a flying fish. Long bent rays of pearl, a
clear membrane from deep teal to foam, its rear edge in round lobes with a rolled white hem, ripples of light in it and a pearl where two lobes meet.
Each has a jewel on the spine that turns slowly. The blades and panes only lie on or in each other, so nothing here is fused (as Magma and Astral).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from motif_wings_b import *  # noqa: E402,F403
from motif_wings_b import ww, along, bent, lifted, knob, cups, BOTH, BAR  # noqa: E402

# "Glass" in a class name: its colours are painted on and it keeps out of WingMotion's run of light. Panes that lie over each other
# are clear only in the painting, because the game draws overlapping see-through pieces in the wrong order; only the great fin before the sky is see-through
ww.LOOKS.update(GlassAmber=dict(material="SmoothPlastic", transparency=0, vertex_colors=True, reflectance=0.1),
                GlassSand=dict(material="Neon", transparency=0, vertex_colors=True),
                GlassSea=dict(material="SmoothPlastic", transparency=0.16, vertex_colors=True, reflectance=0.08),
                GlassDeep=dict(material="SmoothPlastic", transparency=0, vertex_colors=True, reflectance=0.08),
                GlassPearl=dict(material="SmoothPlastic", transparency=0, vertex_colors=True, reflectance=0.16))
KITE = [(-1, 0), (0, -1), (1, 0), (0, 1)]


def way(path, t):
    """the point a share t along the path and the direction to its left there"""
    q = at(path, min(t + 0.02, 1)) - at(path, max(t - 0.02, 0))
    return at(path, t), Vector((-q.y, q.x, 0)).normalized()


def strip(W, seg, rings, cols, **kw):
    """a closed piece over rings of four points"""
    m = len(rings)
    fs = [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(m - 1) for j in range(4)] + [(3, 2, 1, 0), tuple(range(4 * m - 4, 4 * m))]
    W.put(seg, [p for r in rings for p in r], fs, [c for c in cols for _ in range(4)], **kw)


# T13 -----------------------------------------------------------------------------------------------------------------------------------
PIVOT["ChronoWings"] = dict(Top=((0.4, 0.12), (2.5, 2.3)), Bottom=((0.45, -0.75), (1.6, -1.4)))
AMBER = [(0.0, ((50, 14, 26), (104, 36, 34))), (0.18, ((110, 36, 14), (190, 76, 18))), (0.36, ((198, 86, 6), (250, 146, 20))), (0.6, ((236, 134, 14), (255, 188, 44))), (0.8, ((246, 170, 50), (255, 214, 104))), (1.0, ((250, 200, 120), (255, 240, 186)))]
BRONZE = [(0.0, ((34, 10, 28), (78, 28, 40))), (0.45, ((74, 20, 24), (148, 50, 34))), (0.8, ((150, 54, 14), (232, 118, 34))), (1.1, ((226, 122, 30), (255, 190, 90))), (1.3, ((240, 160, 70), (255, 218, 140)))]
SAND = [(0.0, (212, 84, 6)), (0.5, (236, 128, 30)), (1.0, (252, 188, 108))]
COPPER = ((78, 20, 34), (232, 116, 74))
TILT = 0.24                                     # how much a blade leans, studs a stud: its rear edge lies over the next one


def sun(W, g, gg):
    """T13's jewel: a cut amber stone in a copper ring with twelve small lights"""
    c = Vector((0, -0.3, 1.02))
    W.ring(g, c, 0.66, 0.1, 0.12, COPPER, n=24, sec=SOFT, sm=False, ramp=True)
    ring = lambda r, z, n=8, a=0.0: [c + Vector((r * cos(2 * pi * i / n + a), r * sin(2 * pi * i / n + a), z)) for i in range(n)]       # noqa: E731
    loft(W, g, [ring(0.6, -0.12), ring(0.6, 0.0)], COPPER, ramp=True)
    loft(W, g, [ring(0.5, -0.04), ring(0.5, 0.06), ring(0.24, 0.24)], [AMBER[2][1], AMBER[2][1], AMBER[3][1]], ramp=True)
    loft(W, gg, [ring(0.2, 0.1, 6), ring(0.2, 0.26, 6)], WHITE, cls=True)
    for i in range(12):
        a = pi * i / 6
        W.gem(gg, c + Vector((0.6 * cos(a), 0.6 * sin(a), 0.1)), c + Vector((0.74 * cos(a), 0.74 * sin(a), 0.1)), 0.045, WHITE, 4, cls=True)


def plate_back(col, col2):
    """the plate on the back, the four shoulders and the axle of the jewel"""
    def draw(W, g, s, top, low):
        if s:
            return cups(W, g, top, low, col)
        ring = lambda k, d: [(0.62 * k * x, -0.32 + 0.94 * k * z, d) for x, z in ((0, 1.05), (0.72, 0.8), (1, 0.2), (0.62, -0.5), (0, -1.15), (-0.62, -0.5), (-1, 0.2), (-0.72, 0.8))]     # noqa: E731
        loft(W, g, [ring(1.0, -0.36), ring(1.0, 0.02), ring(0.8, 0.16)], col, ramp=True)
        lathe(W, g, (0, -0.3, 0), [(0.26, 0.05), (0.17, 0.3), (0.17, 1.08)], col2, 8, sm=False, ramp=True)
    return draw


@ww.tier("ChronoWings", tint=(70, 26, 40), glow={k: (28, 204, 184) for k in BOTH},
         extras=ww.mount(plate_back(COPPER, COPPER), ww.hub("Sunstone", (0, -0.3, 1.02), sun, 0.35, (28, 204, 184))))
def falcon(W):
    (S, J), top = PIVOT["ChronoWings"][W.layer], W.layer == "Top"

    def glass(seg, a, b, w, d, sag=0.13, h=0.12, hue=AMBER, sand=True):
        path = [v3(p) for p in lifted(bent(a, b, sag), d)]

        def on(t, x, z):                            # x studs before the shaft, z off the leaning blade
            p, u = way(path, t)
            return p + u * x + Vector((0, 0, z - TILT * x))
        prof, vs, cs = [(0.0, 0.3, 0.4, 1.0), (0.2, 0.44, 0.84, 1.0), (0.5, 0.5, 1.1, 1.0), (0.75, 0.46, 0.96, 0.9), (0.91, 0.3, 0.52, 0.7), (1.0, 0.05, 0.05, 0.4)], [], []
        for t, l, r, z in prof:                     # a narrow facet before the shaft, a broad one behind it, a cut rim
            for x, y, s in ((l, -0.05, 0.3), (l, 0.05, 0.3), (0.08, h, 0.04), (-0.66 * r, 0.7 * h, -0.04), (-r, 0.045, 0.3), (-r, -0.045, 0.3), (-0.66 * r, -0.7 * h, -0.04), (0.08, -h, 0.04)):
                vs.append(on(t, x * w, y * z))
                cs.append(along(hue, 0.94 * t + s))
        n, m = 8, len(prof)
        fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]
        W.put(seg, vs, fs + [tuple(reversed(range(n))), tuple(range(len(vs) - n, len(vs)))], cs, ramp=True, cls="GlassAmber")
        W.tube(seg, [on(t, 0, 0) for t in ((0.0, 0.3, 0.56) if sand else (0.0, 0.4, 0.8))], lambda t: w * (0.13 - 0.09 * t), COPPER, h + 0.04, BOX, sm=False, ramp=True)       # the shaft
        if sand:                                    # a thread out of the end of the shaft that widens into the tip, and light on the edge that lies over the next blade
            strip(W, seg, [[on(t, x, z) for x, z in ((w * l, -q), (w * l, q), (-w * r, q), (-w * r, -q))] for t, l, r, q in
                           ((0.46, 0.04, 0.04, h + 0.02), (0.64, 0.05, 0.12, h + 0.02), (0.79, 0.19, 0.54, h), (0.89, 0.16, 0.34, h * 0.86), (0.97, 0.02, 0.02, h * 0.55))], [along(SAND, i / 4) for i in range(5)], cls="GlassSand", soft=0)
            W.tube(seg, [on(t, -w * r, 0) for t, r in ((0.26, 0.92), (0.5, 1.1), (0.74, 0.94), (0.89, 0.5))], lambda t: 0.055 - 0.03 * t, WHITE, 0.075, BOX, sm=False, cls=True)

    def arm(seg, path, w0, w1, n, k):
        """copper drawn in at n waists, with a thin line of light round each"""
        path = [v3(p) for p in path]
        f = lambda t: (w0 + (w1 - w0) * t) * (0.88 + 0.18 * cos(2 * pi * n * t))                                                                     # noqa: E731
        W.tube(seg, [at(path, i / (k * n)) for i in range(k * n + 1)], f, COPPER, None, BAR, sm=False, ramp=True)
        for i in range(n):
            t = (i + 0.5) / n
            W.tube(seg, [at(path, t - 0.016), at(path, t + 0.016)], f(t) + 0.045, WHITE, f(t) + 0.045, BAR, sm=False, cls=True)
    if top:
        hand = bez((*J, 0.3), (3.1, 3.5, 0.34), (4.4, 5.0, 0.32), (6.8, 6.6, 0.2), 10)
        for k, (b, w) in enumerate((((10.3, 7.2), 0.84), ((9.95, 5.4), 0.92), ((9.0, 3.8), 0.94), ((7.95, 2.55), 0.92), ((6.9, 1.5), 0.88), ((5.85, 0.6), 0.84))):
            a = at(hand, 0.6 - 0.1 * k)
            glass("Outer", (a.x, a.y), b, w, 0.16 - 0.02 * k, h=0.17 - 0.01 * k)
        upper = bez((*S, 0.2), (0.7, 1.1, 0.22), (1.5, 1.9, 0.24), (*J, 0.2), 8)
        for k, (b, w) in enumerate((((4.85, -0.45), 0.8), ((3.8, -1.25), 0.76), ((2.75, -1.75), 0.66))):
            a = at(upper, 0.84 - 0.24 * k)
            glass("Inner", (a.x, a.y), b, w, -0.03 + 0.02 * k, h=0.1)
        for k, (b, w) in enumerate((((6.9, 5.9), 0.52), ((6.2, 4.35), 0.6), ((5.5, 3.0), 0.62), ((4.7, 1.75), 0.6))):
            a = at(hand, 0.52 - 0.12 * k)
            glass("Outer", (a.x, a.y), b, w, 0.52 - 0.02 * k, hue=BRONZE, sand=False)
        glass("Outer", (2.6, 2.5), (3.0, 5.3), 0.36, 0.42, -0.14, 0.16, BRONZE, False)                              # the thumb
        arm("Inner", upper, 0.36, 0.36, 1, 6)
        arm("Outer", hand, 0.46, 0.12, 2, 5)
        knob(W, "Inner", S, 0.4, COPPER, 8)
        lathe(W, "Outer", (*J, 0), [(0.42, -0.24), (0.66, -0.06), (0.66, 0.8), (0.5, 0.98)], COPPER, 8, sm=False, ramp=True)
        W.ball("Outer", (*J, 0.96), 0.42, WHITE, (1, 1, 0.6), 2, 6, sm=False, cls=True)
    else:
        for k, (a, b, w) in enumerate((((2.0, -1.2), (6.5, -1.9), 0.66), ((1.9, -1.5), (5.6, -3.5), 0.7), ((1.7, -1.7), (4.1, -4.6), 0.66))):
            glass("Outer", a, b, w, 0.14 - 0.02 * k, h=0.11)
        for k, (a, b, w) in enumerate((((1.8, -1.25), (4.2, -1.6), 0.46), ((1.7, -1.5), (3.7, -2.7), 0.46))):
            glass("Outer", a, b, w, 0.46 - 0.03 * k, hue=BRONZE, sand=False)
        arm("Inner", bez((*S, 0.2), (0.8, -0.85, 0.2), (1.2, -1.05, 0.2), (*J, 0.2), 6), 0.28, 0.26, 1, 4)
        knob(W, "Inner", S, 0.33, COPPER, 8)
        lathe(W, "Outer", (*J, 0), [(0.32, -0.16), (0.48, -0.02), (0.48, 0.62), (0.36, 0.74)], COPPER, 8, sm=False, ramp=True)
        W.ball("Outer", (*J, 0.72), 0.28, WHITE, (1, 1, 0.6), 2, 6, sm=False, cls=True)


# T15 -----------------------------------------------------------------------------------------------------------------------------------
PIVOT["TideWings"] = dict(Top=((0.4, 0.12), (2.4, 2.2)), Bottom=((0.45, -0.75), (1.6, -1.45)))
SEA = [(0.0, ((2, 24, 74), (8, 62, 124))), (0.3, ((0, 60, 118), (0, 114, 172))), (0.58, ((0, 124, 168), (14, 190, 214))), (0.82, ((44, 200, 212), (112, 246, 234))), (0.93, ((160, 236, 244), (232, 255, 250))), (1.0, ((206, 244, 252), (255, 255, 255)))]
MANTLE = [(0.0, ((4, 26, 74), (14, 66, 130))), (0.5, ((0, 82, 136), (10, 140, 186))), (1.0, ((120, 226, 238), (220, 255, 250)))]
FOAM = ((196, 238, 250), (255, 255, 255))
NACRE = ((182, 160, 214), (255, 246, 236))
DEEP = [(0.0, ((8, 30, 72), (34, 110, 156))), (0.6, ((0, 70, 112), (38, 168, 190))), (1.0, ((120, 206, 220), (244, 255, 252)))]
GILT = ((176, 104, 48), (255, 232, 150))


def pearl(W, seg, c, r, rows=4, cols=6, cls="GlassPearl"):
    """nacre: rose below, cream above, a breath of aqua on one side"""
    c = v3(c)
    W.ball(seg, c, r, lambda v: mixc(mixc((238, 168, 206), (255, 251, 242), smooth(-0.8, 0.4, (v.y - c.y) / r)), (150, 226, 240), smooth(0.2, 1.0, (c.x - v.x) / r) * 0.5), rows=rows, cols=cols, cls=cls, soft=0.5)


def moon(W, g, gg):
    """T15's jewel: a great pearl in a gold ring of small ones"""
    c = Vector((0, -0.3, 1.02))
    W.ring(g, c, 0.62, 0.08, 0.1, GILT, n=20, sec=SOFT, sm=False, ramp=True)
    lathe(W, g, (c.x, c.y, 0), [(0.58, c.z - 0.08), (0.58, c.z + 0.02)], DEEP[1][1], 20, sm=False, ramp=True)
    pearl(W, g, c + Vector((0, 0, 0.06)), 0.4, 7, 12, False)
    for i in range(8):
        a = pi * i / 4
        pearl(W, g, c + Vector((0.64 * cos(a), 0.64 * sin(a), 0.08)), 0.12, 4, 6, False)
        W.gem(gg, c + Vector((0.53 * cos(a + pi / 8), 0.53 * sin(a + pi / 8), 0.09)), c + Vector((0.74 * cos(a + pi / 8), 0.74 * sin(a + pi / 8), 0.09)), 0.06, WHITE, 4, cls=True)


@ww.tier("TideWings", tint=(20, 60, 120), glow={k: (96, 232, 226) for k in BOTH},
         extras=ww.mount(plate_back(DEEP[1][1], GILT), ww.hub("Pearl", (0, -0.3, 1.02), moon, 0.25, (96, 232, 226))))
def fin(W):
    (S, J), top = PIVOT["TideWings"][W.layer], W.layer == "Top"

    def web(seg, A, B, over, sag=0.24, ripples=(0.6, 0.8), seed=0, nu=4, nv=4):
        """the membrane between two rays: it billows, ends in a round lobe `over` beyond them, has a rolled hem of foam and crescents of light in it"""
        out = ((at(A, 1) - at(A, 0.9)).normalized() + (at(B, 1) - at(B, 0.9)).normalized()).normalized()

        def fn(u, v):
            p = at(A, 0.05 + 0.95 * u).lerp(at(B, 0.05 + 0.95 * u), v)
            return p + out * over * (4 * v * (1 - v)) ** 0.7 * u ** 3 + Vector((0, 0, -sag * sin(pi * v) * u))
        us = [0, 0.34, 0.64, 0.86, 1.0]
        W.sheet(seg, lambda u, v: fn(us[round(u * nu)], v), nu, nv, 0.08, lambda u, v: along(SEA, us[round(u * nu)] + 0.12 * (vnoise(u * 4, v * 3 + seed, seed) - 0.5) * (u < 1) + 0.05 * sin(pi * v)), cls="GlassSea" if top and seg == "Outer" else "GlassDeep", ramp=True)
        W.tube(seg, [v3(fn(1.0, i / 6)) for i in range(7)], lambda t: 0.08 + 0.08 * sin(pi * t), FOAM, None, KITE, sm=False, ramp=True)
        for j, u in enumerate(ripples):
            a, b = ((0.16, 0.74), (0.3, 0.86))[(j + seed) % 2]
            W.tube(seg, [v3(fn(u, a + (b - a) * i / 3)) for i in range(4)], lambda t: 0.014 + 0.05 * sin(pi * t), WHITE, 0.085, KITE, sm=False, cls=True)

    def ray(seg, path, r0, r1, end=0.24):
        W.tube(seg, [at(path, i / 6) for i in range(7)], lambda t: r0 + (r1 - r0) * t, NACRE, None, KITE, sm=False, ramp=True)
        pearl(W, seg, path[-1], end)

    def limb(seg, path, w0, w1, n, k, rings=()):
        """the deep blue limb that carries the rays, paler to its end, with gold bands"""
        f = lambda t: w0 + (w1 - w0) * t                                                                         # noqa: E731
        W.tube(seg, [at(path, i / n) for i in range(n + 1)], f, lambda t, a: along(DEEP, k * t), None, BAR, sm=False, ramp=True)
        for t in rings:
            W.tube(seg, [at(path, t - 0.02), at(path, t + 0.02)], f(t) + 0.05, GILT, f(t) + 0.05, BAR, sm=False, ramp=True)

    def mantle(R, share, over, d, nv):
        """a shorter, darker web over the roots, with a hem of its own"""
        n = len(R) - 1

        def fn(u, v):
            k = min(int(v * n), n - 1)
            f, q = v * n - k, 0.08 + (share - 0.08) * u
            A, B = at(R[k], q), at(R[k + 1], q)
            return A.lerp(B, f) + (A - at(R[k], q * 0.8)).normalized() * over * (4 * f * (1 - f)) ** 0.7 * u ** 2 + Vector((0, 0, d))
        W.sheet("Outer", fn, 2, nv, 0.09, lambda u, v: along(MANTLE, u), ramp=True)
        W.tube("Outer", [v3(fn(1, i / nv)) for i in range(nv + 1)], 0.075, FOAM, None, KITE, sm=False, ramp=True)
    if top:
        arm = bez((*S, 0.2), (0.8, 1.1, 0.2), (1.5, 1.9, 0.2), (*J, 0.2), 8)
        R = [rise(bez(J, b, c, e, 12), 0.36 - 0.03 * k) for k, (b, c, e) in enumerate((((3.4, 5.0), (6.5, 8.0), (10.5, 8.0)), ((4.2, 4.4), (7.0, 6.1), (9.5, 5.0)), ((4.4, 3.6), (7.0, 4.3), (8.9, 3.0)),
                                                                                       ((4.4, 2.7), (6.6, 2.5), (7.9, 1.1)), ((4.1, 1.9), (5.8, 1.0), (6.7, -0.5)), ((3.6, 1.2), (4.7, 0.0), (5.3, -1.6))))]
        I = [rise(bez(at(arm, 0.92), (3.4, 1.25), (4.6, -0.1), (4.85, -2.15), 10), -0.26), rise(bez(at(arm, 0.55), (2.3, 0.5), (3.2, -0.7), (3.6, -2.2), 10), -0.16), rise(bez(at(arm, 0.2), (1.3, 0.1), (2.2, -0.7), (2.75, -1.7), 10), -0.02)]
        for k in range(5):
            web("Outer", R[k], R[k + 1], (0.16, 0.45, 0.55, 0.55, 0.55)[k], (0.24, 0.24, 0.2, 0.08, -0.08)[k], ripples=(0.6, 0.8) if k < 4 else (0.74,), seed=k)
        for k in range(2):
            web("Inner", I[k], I[k + 1], 0.45, 0.14, (0.74,), seed=5 + k)
        mantle([R[0], R[2], R[3], R[5]], 0.42, 0.45, 0.3, 12)
        limb("Outer", R[0], 0.36, 0.08, 7, 1.0, (0.3, 0.56))
        pearl(W, "Outer", R[0][-1], 0.24)
        for p in R[1:]:
            ray("Outer", p, 0.15, 0.06)
        for p in I:
            ray("Inner", p, 0.13, 0.06, 0.2)
        limb("Inner", arm, 0.33, 0.33, 5, 0.3)
        knob(W, "Inner", S, 0.38, DEEP[0][1], 8)
        lathe(W, "Outer", (*J, 0), [(0.42, -0.22), (0.64, -0.04), (0.64, 0.74), (0.5, 0.88)], GILT, 8, sm=False, ramp=True)
        pearl(W, "Outer", (*J, 0.86), 0.46, 5, 8)
    else:
        arm = bez((*S, 0.2), (0.8, -0.9, 0.2), (1.2, -1.15, 0.2), (*J, 0.2), 5)
        R = [rise(bez(J, b, c, e, 10), 0.3 - 0.03 * k) for k, (b, c, e) in enumerate((((3.0, -0.9), (4.8, -1.0), (6.4, -2.0)), ((2.7, -1.7), (4.1, -2.2), (5.2, -3.4)), ((2.3, -2.1), (3.0, -3.0), (3.6, -4.3))))]
        for k in range(2):
            web("Outer", R[k], R[k + 1], 0.45, 0.16, seed=9 + k)
        mantle(R, 0.42, 0.3, 0.22, 8)
        for k in range(3):
            ray("Outer", R[k], 0.14, 0.05, 0.2)
        limb("Inner", arm, 0.27, 0.27, 5, 0.3)
        knob(W, "Inner", S, 0.33, DEEP[0][1], 8)
        lathe(W, "Outer", (*J, 0), [(0.32, -0.16), (0.48, -0.02), (0.48, 0.58), (0.38, 0.68)], GILT, 10, sm=False, ramp=True)
        pearl(W, "Outer", (*J, 0.68), 0.33, 5, 9)


# the same numbers stand in WingMotion's STYLE
ww.SIZE.update(ChronoWings=0.95, TideWings=0.96)
ww.LOW.update(ChronoWings=(4, 0.9, 12), TideWings=(4, 0.9, 12))
ww.BEAT.update(ChronoWings=("feather", 32, 24), TideWings=("feather", 38, 28))
ww.STOP.update(ChronoWings=(34, 24), TideWings=(34, 26))
ww.FOLD.update(ChronoWings=30, TideWings=30)
ww.RISE.update(ChronoWings=8, TideWings=6)

if __name__ == "__main__":
    if not {"ChronoWings", "TideWings"} & set(sys.argv):
        sys.argv += (["--"] if "--" not in sys.argv else []) + ["ChronoWings", "TideWings"]
    ww.main()
