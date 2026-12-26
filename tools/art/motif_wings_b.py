"""motif_wings_b (2026-12-23): two more wings that carry their theme only as a motif. See motif_wings.py, whose tools these use.

blender.exe -b --factory-startup -P tools/art/motif_wings_b.py -- [Id ...] [norender] [quick] [draft]

T4 Aero Jet: a little jet, every slat a hull with three hinged flaps behind a gap of cyan light. T6 Galaxy: night-sky blades with flecks of light on a gold arm.
T8 to T11 are in motif_wings_c.py.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from motif_wings import *  # noqa: E402,F403
from motif_wings import ww, along, blade, slab_, bent, lifted, knob, cups, own, skin, pair, dark  # noqa: E402

BOTH = [(ly, sg) for ly in ("Top", "Bottom") for sg in ("Inner", "Outer")]
OCT = [(cos(pi / 8 + pi * i / 4), sin(pi / 8 + pi * i / 4)) for i in range(8)]
HEX6 = [(0, 1), (0.87, 0.5), (0.87, -0.5), (0, -1), (-0.87, -0.5), (-0.87, 0.5)]
CUT = [(-1, -0.4), (-0.5, -1), (0.5, -1), (1, -0.4), (1, 0.4), (0.5, 1), (-0.5, 1), (-1, 0.4)]
BAR = [(-1, 0), (-0.6, -0.85), (0.4, -1), (1, -0.35), (1, 0.35), (0.4, 1), (-0.6, 0.85)]


def back(col, pts, accent=None, n=8, w=0.7, h=0.92):
    """the plate on the back: an outline (x, z in -1..1), a lower step in `accent`, and the cups of the four shoulders"""
    def draw(W, g, s, top, low):
        if s:
            return cups(W, g, top, low, col, n=n)
        ring = lambda k, d: [(w * k * x, -0.3 + h * k * z, d) for x, z in pts]        # noqa: E731
        loft(W, g, [ring(1.0, -0.36), ring(1.0, 0.04), ring(0.82, 0.18)], col, ramp=True)
        if accent:
            loft(W, g, [ring(0.52, 0.1), ring(0.52, 0.26), ring(0.3, 0.36)], accent, ramp=True)
    return ww.mount(draw, one=True)


def line(W, seg, a, b, w, h, w1=None):
    """a straight strip of light seen on both faces"""
    W.tube(seg, [a, b], lambda t: w + ((w if w1 is None else w1) - w) * t, WHITE, h, BOX, sm=False, cls=True)


# T4 ------------------------------------------------------------------------------------------------------------------------------------
# A fast little jet. Every slat is a wing of its own: a hull with panel lines and a painted livery, behind a gap with light in it three flaps on hinges, each
# a little longer toward the tip, like feathers. A steel spar carries it from the wrist.
PIVOT["AeroJets"] = dict(Top=((0.4, 0.12), (2.35, 2.0)), Bottom=((0.45, -0.75), (1.6, -1.45)))
HULL, STEEL = ((132, 148, 204), (250, 252, 255)), ((44, 56, 104), (122, 144, 208))
LIVERY = [(0.0, (206, 222, 250)), (0.14, (248, 251, 255)), (0.4, (255, 255, 255)), (0.62, (132, 204, 255)), (0.8, (40, 126, 252)), (1.0, (26, 62, 208))]
CORAL, SEAM, NAVY = (255, 92, 62), (66, 82, 140), (40, 56, 128)


def cores(cfg, rmps, extras):
    """the hexagon at each wrist: a still part of its own, for the jet's flame comes out of it"""
    dirs = {}
    for ly, r in (("Top", 0.82), ("Bottom", 0.6)):
        W, (x, z) = Wing(ly, POSES[ly], {}, cfg["tint"], cfg.get("lift", 0.45)), PIVOT["AeroJets"][ly][1]

        def draw(W, g, gg, x=x, z=z, r=r):
            lathe(W, g, (x, z, 0), [(r * 0.7, 0.47), (r, 0.6), (r, 0.78), (r * 0.8, 0.94), (r * 0.62, 0.94), (r * 0.6, 0.84)], STEEL, 6, sm=False, ramp=True)
            lathe(W, gg, (x, z, 0), [(r * 0.56, 0.8), (r * 0.56, 0.9), (r * 0.3, 1.02)], WHITE, 6, sm=False, cls=True)
        spinner(W, "Core" + ly, (x, z, 0.62), ly + "Outer", draw, extras, dirs, speed=0.0, glow=(110, 236, 255), jet=True)
    return dirs


@ww.tier("AeroJets", tint=(46, 66, 120), glow={k: (70, 230, 255) for k in BOTH}, extras=None)
def aero(W):
    (S, J), top = PIVOT["AeroJets"][W.layer], W.layer == "Top"

    def slat(tag, seg, lead, trail, d, th, spar=None, lean=0.0, flaps=3, split=0.6, lines=(0.24, 0.42), stripe=(0.5, 0.58), light=True, tail=None):
        """lead, trail: its front and its rear edge from the root out; d: its depth at x = 2, lean: how much nearer to the camera it lies a stud further out;
        split: where the hull ends and the flaps begin"""
        lead, trail = [v3(p) for p in lead], [v3(p) for p in trail]
        chord = lambda t: (at(lead, t) - at(trail, t)).length                                     # noqa: E731

        def on(t, s, z):                            # t along the slat, s from the front edge (0) to the rear one (1), z off its middle
            p = at(lead, t).lerp(at(trail, t), s)
            return p + Vector((0, 0, d + z + lean * (p.x - 2)))

        def board(ts, s0, s1, thick, col, drop=0.0):
            """a plate with bevelled edges over the shares ts; the narrow strips of ts are sunk lines"""
            rings = []
            for t, sunk in ts:
                a, b = s0(t) if callable(s0) else s0, s1(t) if callable(s1) else s1
                e = min(0.13 / max(chord(t), 0.2), 0.3 * (b - a))
                q = [(a, 0.35), (a + e, 1.0), ((a + b) / 2, 1.06), (b - e, 1.0), (b, 0.35)]
                h = thick(t)
                r = [on(t, s, z * (h - (0.035 if sunk and z >= 1.0 else 0)) - drop * (s - a)) for s, z in q]
                r += [on(t, s, -z * (h - (0.035 if sunk and z >= 1.0 else 0)) - drop * (s - a)) for s, z in reversed(q)]
                across = [s for s, _ in q] + [s for s, _ in reversed(q)]
                rings.append(r)
            w = len(across) // 2

            def paint(i, j, r, p):
                k = j if j < w else 2 * w - 2 - j                       # the strip across, the same on both faces
                return col(ts[r][0], (ts[max(i, 0)][0] + ts[min(i + 1, len(ts) - 1)][0]) / 2, (across[p] - across[0]) / (across[w - 1] - across[0]), 0 <= i < len(ts) - 1 and ts[i][1] and ts[i + 1][1], k if 0 <= k < w - 1 else -1)
            skin(W, seg, rings, paint)

        def hull(t, tm, s, line_, k):                   # tm: the middle of the face, for what has a sharp edge
            c = along(LIVERY, t)
            c = mixc(c, NAVY, 0.16 * smooth(0.35, 1.0, s))                                        # darker toward the gap
            if stripe and stripe[0] < tm < stripe[1]:
                c = mixc(CORAL, (255, 142, 78), 1 - s)
            if k == 0:                                                                            # the front edge
                c = CORAL if tm < (stripe or (0.6,))[0] else mixc(NAVY, c, 0.3)
            return pair(mixc(dark(c, 0.5), SEAM, 0.6) if line_ else c, 0.72, 0.12, (40, 60, 170))

        def flap(t, tm, s, line_, k):
            c = mixc(along(LIVERY, min(t + 0.16, 1)), (190, 210, 246), 0.3 * (1 - smooth(0.0, 0.5, s)))
            return pair(mixc(c, along([(0, (90, 170, 255)), (1, (30, 80, 220))], t), 0.7 * smooth(0.6, 1.0, s)), 0.7, 0.1, (40, 60, 170))

        def draw():
            ts = [(0.0, False), (0.12, False)]
            for q in sorted([*lines, *(stripe or ())]):
                ts += [(q, False)] if q in (stripe or ()) else [(q - 0.012, False), (q - 0.006, True), (q + 0.006, True), (q + 0.012, False)]
            ts = sorted(ts + [(0.8, False), (0.93, False), (1.0, False)])
            thick = lambda t: th / 2 * (1 - 0.45 * t ** 2)                                        # noqa: E731
            board(ts, 0.0, split, thick, hull)
            gap_ = lambda t: 0.065 / max(chord(t), 0.3)                                           # noqa: E731
            n, a0, a1 = flaps, 0.05, 0.99
            for i in range(n):
                a, b = a0 + (a1 - a0) * i / n + 0.012, a0 + (a1 - a0) * (i + 1) / n - 0.012
                end = lambda t, a=a, b=b: 0.94 + 0.16 * smooth(a, b, t)                            # noqa: E731
                board([(a, False), ((a + b) / 2, False), (b, False)], lambda t: split + gap_(t), end, lambda t: 0.68 * thick(t), flap, drop=0.1)
                t = (a + b) / 2                                                                   # its hinge
                k = 0.2 / max(chord(t), 0.4)
                W.tube(seg, [on(t, split - 0.6 * k, 0), on(t, split + gap_(t) + k, -0.01)], 0.1, STEEL, thick(t) * 0.8 + 0.04, CUT, sm=False, ramp=True)
            if light:                                                                             # the light in the gap
                W.tube(seg, [on(t, split + gap_(t) / 2, 0) for t in (0.08, 0.3, 0.55, 0.8, 0.96)], 0.05, WHITE, lambda t: 0.4 * thick(t), BOX, sm=False, cls=True)
            if spar:
                m = on(0.2, 0.36, 0)
                W.tube(seg, [spar, m.lerp(v3(spar), 0.5), m], lambda t: 0.15 + 0.03 * sin(pi * t), STEEL, lambda t: 0.72 * th / 2, CUT, sm=False, ramp=True)
        own(W, tag, draw)
        return on

    def pod(seg, on, t, s0, s1, r, d):
        """a small engine on a slat: coral lip, dark mouth, light in the nozzle"""
        a, b = on(t, s0, d), on(t, s1, d)
        u, c, L = (b - a).normalized(), (a + b) / 2, (b - a).length / 2
        col = lambda x: pair(x, 0.6, 0.12, (40, 60, 170))                                         # noqa: E731
        prof = [(0.5 * r, -0.62 * L, NAVY), (0.72 * r, -0.98 * L, NAVY), (0.86 * r, -1.0 * L, CORAL), (1.0 * r, -0.8 * L, CORAL), (1.04 * r, -0.62 * L, (250, 252, 255)), (1.0 * r, 0.2 * L, (236, 244, 255)),
                (0.82 * r, 0.7 * L, (96, 170, 255)), (0.7 * r, 0.72 * L, NAVY), (0.66 * r, 1.0 * L, NAVY), (0.5 * r, 0.98 * L, NAVY), (0.46 * r, 0.8 * L, NAVY)]
        lathe(W, seg, c, [(x, y) for x, y, _ in prof], [col(q) for *_, q in prof], 8, axis=u, sm=False, ramp=True)
        lathe(W, seg, c, [(0.44 * r, 0.7 * L), (0.44 * r, 0.92 * L), (0.2 * r, 1.12 * L)], WHITE, 8, axis=u, sm=False, cls=True)
        m = on(t, (s0 + s1) / 2, d - 0.75 * r)
        W.tube(seg, [m - u * 0.55 * L, m + u * 0.4 * L], 0.4 * r, STEEL, 0.5 * r, CUT, sm=False, ramp=True)       # its foot
    if top:
        w = lambda a, r=0.5, d=0.4: (J[0] + r * cos(rad(a)), J[1] + r * sin(rad(a)), d)            # noqa: E731
        on = slat("a0", "Outer", [(2.75, 2.75), (3.7, 3.85), (8.6, 7.1)], [(3.2, 2.05), (4.7, 2.95), (7.5, 4.95), (9.2, 6.7)], 0.36, 0.5, w(48))
        own(W, "a0", lambda: pod("Outer", on, 0.27, 0.0, 0.92, 0.3, 0.46))
        slat("a1", "Outer", [(3.0, 1.75), (4.8, 2.7), (8.0, 4.85)], [(3.1, 0.95), (4.8, 1.3), (6.8, 2.6), (8.6, 4.4)], 0.37, 0.44, w(-10))
        slat("a2", "Outer", [(2.7, 0.65), (4.7, 1.05), (6.9, 2.25)], [(2.9, -0.35), (4.2, -0.65), (5.6, 0.1), (7.3, 1.75)], 0.38, 0.38, w(-72))
        slat("a0", "Inner", [(0.75, 0.55), (1.1, 1.6), (2.0, 2.3)], [(1.4, -0.1), (2.3, 0.6), (2.7, 1.7)], -0.04, 0.28, flaps=2, stripe=None, light=False)
        slat("a1", "Inner", [(2.6, 0.3), (3.0, -0.9), (2.5, -1.85)], [(1.8, 0.05), (2.15, -1.1), (2.4, -1.85)], -0.02, 0.24, lean=-0.08, flaps=2, stripe=None)
        W.tube("Inner", [(1.6, 1.4, -0.06), (2.0, 0.4, -0.04), (2.25, -0.5, -0.04)], lambda t: 0.26 - 0.08 * t, STEEL, 0.17, CUT, sm=False, ramp=True)
        W.tube("Inner", [(*S, 0.2), (1.0, 1.25, 0.1), (1.6, 1.585, -0.1), (*J, 0.0)], 0.36, STEEL, 0.24, CUT, sm=False, ramp=True)
        lathe(W, "Inner", (*J, 0), [(0.34, -0.36), (0.46, -0.26), (0.46, 0.3)], STEEL, 6, sm=False, ramp=True)       # the pin the wrist turns on
        knob(W, "Inner", S, 0.38, STEEL, 8)
        lathe(W, "Outer", (*J, 0), [(0.36, 0.18), (0.88, 0.54), (0.88, 0.62), (0.78, 0.7)], HULL, 6, sm=False, ramp=True)
    else:
        w = lambda a, r=0.36, d=0.33: (J[0] + r * cos(rad(a)), J[1] + r * sin(rad(a)), d)          # noqa: E731
        on = slat("a0", "Outer", [(1.95, -0.95), (3.2, -0.8), (6.1, -1.25)], [(1.95, -1.9), (2.6, -2.4), (4.6, -2.5), (6.5, -1.7)], 0.3, 0.4, w(5))
        own(W, "a0", lambda: pod("Outer", on, 0.34, 0.02, 0.9, 0.22, 0.34))
        slat("a1", "Outer", [(1.75, -2.0), (2.7, -2.6), (4.9, -3.1)], [(1.5, -2.6), (2.2, -3.5), (3.6, -4.1), (5.1, -3.6)], 0.32, 0.34, w(-80))
        W.tube("Inner", [(*S, 0.2), (0.95, -0.85, 0.0), (*J, 0.02)], 0.28, STEEL, 0.18, CUT, sm=False, ramp=True)
        lathe(W, "Inner", (*J, 0), [(0.26, -0.18), (0.34, -0.12), (0.34, 0.24)], STEEL, 6, sm=False, ramp=True)
        knob(W, "Inner", S, 0.32, STEEL, 8)
        lathe(W, "Outer", (*J, 0), [(0.28, 0.16), (0.66, 0.42), (0.66, 0.5), (0.55, 0.58)], HULL, 6, sm=False, ramp=True)


ww.TIERS["AeroJets"]["extra"] = (lambda m: lambda cfg, rmps, extras: {**m(cfg, rmps, extras), **cores(cfg, rmps, extras)})(back(HULL, OCT, STEEL))

ww.SIZE["AeroJets"], ww.LOW["AeroJets"] = 0.955, (4, 0.95, 14)


# T6 ------------------------------------------------------------------------------------------------------------------------------------
PIVOT["GalaxyWings"] = dict(Top=((0.4, 0.12), (2.35, 2.15)), Bottom=((0.45, -0.75), (1.6, -1.45)))
NEBULA = [(0.0, ((16, 12, 64), (56, 44, 156))), (0.4, ((46, 20, 128), (112, 66, 236))), (0.76, ((112, 30, 168), (196, 92, 255))), (1.0, ((206, 60, 176), (255, 158, 240)))]
OLD_GOLD = ((168, 92, 20), (255, 216, 96))
FLECKS = [(0.3, 0.42, 0.13), (0.42, -0.44, 0.2), (0.55, 0.36, 0.1), (0.64, -0.4, 0.13), (0.74, 0.46, 0.19), (0.84, -0.3, 0.1)]      # share of the blade, across it, size


@ww.tier("GalaxyWings", tint=(64, 22, 122), one=True, glow={k: (125, 100, 255) for k in BOTH}, extras=back(OLD_GOLD, HEX6, ((60, 20, 130), (170, 96, 255))))
def night(W):
    (S, J), top = PIVOT["GalaxyWings"][W.layer], W.layer == "Top"

    def sky(seg, a, b, w, d, k, h, flecks, e=None):
        path = [v3(p) for p in lifted(bent(a, b, 0.05), d, e)]
        prof = [(0.0, w * 0.45, w * 0.45, h * 0.8, 0.08), (0.18, w * 0.84, w * 0.84, h, 0.1), (0.68, w, w, h * 0.92, 0.1), (0.85, w * 0.92, w * 0.42, h * 0.7, 0.08), (1.0, w * 0.3, w * -0.18, 0.06, 0.03)]
        blade(W, seg, path, prof, lambda t, s: along(NEBULA, 0.08 * k + t * (0.86 - 0.05 * k) + 0.06 * s), 0.72)
        for i in range(flecks):
            t, x, r = FLECKS[(i + 2 * k) % 6]
            q = at(path, t + 0.03) - at(path, t - 0.03)
            c, u = at(path, t) + Vector((-q.y, q.x, 0)).normalized() * x * w, h - (h - 0.1) * abs(x) + 0.045
            W.plate(seg, [(c.x, c.y + 1.5 * r), (c.x + r, c.y), (c.x, c.y - 1.5 * r), (c.x - r, c.y)], c.z - u, c.z + u, WHITE, 0, cls=True)

    def flame(seg, a, b, w, d, sag):
        blade(W, seg, lifted(bent(a, b, sag), d), [(0.0, w, w, 0.2, 0.08), (0.4, w * 0.9, w * 0.8, 0.18, 0.07), (1.0, 0.03, 0.02, 0.04, 0.02)], lambda t, s: OLD_GOLD, 0.8)
    if top:
        for k, (a, b, w) in enumerate((((3.9, 3.7), (8.5, 7.1), 0.74), ((3.55, 3.2), (9.1, 4.7), 0.82), ((3.2, 2.7), (8.6, 2.2), 0.84), ((2.9, 2.2), (7.2, 0.0), 0.8), ((2.6, 1.8), (5.4, -1.6), 0.72))):
            sky("Outer", a, b, w, 0.06 + 0.055 * k, k, 0.26 - 0.02 * k, (5, 4, 4, 3, 3)[k])
        for k, (a, b, w) in enumerate((((1.92, 1.62), (3.96, -1.8), 0.58), ((1.15, 1.0), (2.0, -1.32), 0.48))):
            sky("Inner", a, b, w, -0.09 + 0.09 * k, 3 + k, 0.14 - 0.02 * k, 2, -0.31 + 0.36 * k)
        W.tube("Inner", bez((*S, 0.2), (0.7, 1.1, 0.22), (1.5, 1.6, 0.24), (*J, 0.2), 6), lambda t: 0.3 + 0.08 * t, OLD_GOLD, 0.28, BAR, sm=False, ramp=True)
        W.tube("Outer", bez((*J, 0.4), (2.9, 3.3, 0.46), (4.1, 4.0, 0.46), (5.7, 5.5, 0.36), 8), lambda t: 0.4 - 0.36 * t ** 1.4, OLD_GOLD, lambda t: 0.36 - 0.28 * t, BAR, sm=False, ramp=True)
        flame("Outer", (2.35, 2.5), (2.35, 4.05), 0.24, 0.42, -0.1)
        flame("Outer", (3.05, 3.3), (3.0, 4.9), 0.22, 0.44, -0.16)
        flame("Outer", (3.95, 4.05), (4.3, 5.5), 0.19, 0.42, -0.16)
        flame("Inner", (1.1, 1.3), (1.2, 2.42), 0.18, 0.22, -0.16)
        knob(W, "Inner", S, 0.38, OLD_GOLD, 8)
        lathe(W, "Outer", (*J, 0), [(0.36, -0.1), (0.62, 0.06), (0.62, 0.66), (0.5, 0.8)], OLD_GOLD, 8, sm=False, ramp=True)
        W.ball("Outer", (*J, 0.76), 0.42, WHITE, (1, 1, 0.7), 2, 4, sm=False, cls=True)
    else:
        for k, (a, b, w) in enumerate((((2.2, -1.3), (6.1, -1.5), 0.62), ((2.0, -1.6), (5.4, -3.4), 0.66), ((1.7, -1.8), (3.6, -4.4), 0.58))):
            sky("Outer", a, b, w, 0.14 - 0.05 * k, k + 2, 0.23, 3)
        W.tube("Inner", bez((*S, 0.2), (0.8, -0.85, 0.2), (1.2, -1.05, 0.2), (*J, 0.2), 4), 0.25, OLD_GOLD, 0.22, BAR, sm=False, ramp=True)
        W.tube("Outer", bez((*J, 0.38), (2.0, -1.0, 0.42), (2.8, -0.85, 0.42), (3.9, -1.05, 0.34), 6), lambda t: 0.29 - 0.25 * t, OLD_GOLD, lambda t: 0.28 - 0.2 * t, BAR, sm=False, ramp=True)
        flame("Outer", (2.2, -1.0), (2.5, -0.1), 0.16, 0.38, 0.12)
        knob(W, "Inner", S, 0.33, OLD_GOLD, 8)
        lathe(W, "Outer", (*J, 0), [(0.28, -0.06), (0.46, 0.06), (0.46, 0.56), (0.36, 0.68)], OLD_GOLD, 8, sm=False, ramp=True)
        W.ball("Outer", (*J, 0.64), 0.3, WHITE, (1, 1, 0.7), 2, 4, sm=False, cls=True)


ww.SIZE["GalaxyWings"], ww.LOW["GalaxyWings"] = 0.96, (4, 0.95, 14)


if __name__ == "__main__":
    ww.main()
