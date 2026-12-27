"""Starsea (tier 15) on the folding skeleton: a sea leviathan with the sweep of a manta ray. Two rows of chiselled shell with pearl rims and three back fins on one long
scimitar edge, dark ribs with light in them, a night skin with stars that ends in breaking waves of turquoise, and a second, violet skin behind it.
python tools/art/turn.py tools/art/fold_tide.py        (docs/WING_RIG.md; always with VW_OUT_ROOT; drawn in the open pose: fold_flat.py)
It does not fold in its plane: it rolls in from the tip like a wave, toward the camera, link by link (coil() in fold_flat.py)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fold_flat import *  # noqa: E402,F403
from fold_flat import main, coil, mix, mixc, smooth, lathe, at, ww, Geo, WHITE, fw, rad  # noqa: E402
from fold_wings import pair, hsh, vnoise  # noqa: E402

SEA = [(0.0, (10, 8, 46)), (0.5, (24, 24, 104)), (0.68, (8, 74, 168)), (0.84, (14, 160, 210)), (0.94, (92, 230, 230)), (1.0, (232, 255, 250))]
VEIL = [(0.0, (44, 20, 116)), (0.45, (92, 44, 196)), (0.8, (150, 92, 248)), (1.0, (230, 196, 255))]
SHELL, SCALE, NACRE, GILT = ((6, 8, 44), (40, 66, 156)), ((6, 40, 104), (36, 166, 214)), ((176, 160, 222), (255, 248, 240)), ((176, 104, 48), (255, 232, 150))
# the edge, link by link: joint, angle in the open wing, length, how far it rolls on when tucked (the spiral that comes out is 1.5 studs across and two turns deep)
EDGE = (("Arm", "Arm", 44, 1.25, 0), ("E1", "Elbow", 36, 1.15, 34), ("E2", "Elbow", 24, 1.1, 74), ("W1", "Wrist", 12, 1.05, 80), ("W2", "Wrist", 2, 1.0, 84), ("W3", "Wrist", -6, 0.95, 88),
        ("F_1", "Fan", -13, 0.9, 98), ("F_2", "Fan", -20, 0.85, 104), ("F_3", "Fan", -27, 0.9, 108), ("F_4", "Fan", -38, 1.05, 112))
LOBES = 5
WAVE = [(0, 0.0), (0.28, 0.1), (0.54, 0.38), (0.76, 0.78), (0.94, 1.04), (1.08, 1.0), (1.08, 0.66), (0.99, 0.24)]      # a breaking wave: slow rise, a crest that leans over, a steep fall


def grade(stops, t):
    for (a, x), (b, y) in zip(stops, stops[1:]):
        if t <= b:
            return mixc(x, y, max(t - a, 0) / (b - a))
    return stops[-1][1]


@pair("TideWings", tier=15, style="manta", tune=dict(Step=2), tint=(20, 40, 110), glow=(96, 232, 226))
def manta(K, W):
    A = K.wing("A", (0.42, 0.12, 0.2), spread=(-3, 0, 0), tuck=(4, 6, -13), gain=0.92)
    links, flat = [], 90
    for i, (n, ch, a, l, roll) in enumerate(EDGE):  # tucked, the edge lies level, so that the roll stands upright
        level = 42 if i == 0 else 0
        was = flat
        flat = level
        rel = a - (EDGE[i - 1][2] if i else 90)
        links.append((n, ch, a, l, 0 if i == 0 else 8, roll, 0.5, (level - was) - rel))
    coil(K, A, links)
    K.finger("Hem", A, [(-86, -86, -86), (-90, -90, -90)], (1.0, 1.1), 1.0, ch="Hem")
    S, _ = opened(K)
    names = [n[0] for n in EDGE]
    J = [S[n].translation.copy() for n in names] + [S[names[-1]] @ Vector((0, EDGE[-1][3], 0))]
    ls = [0.0]
    for a, b in zip(J, J[1:]):
        ls.append(ls[-1] + (b - a).length)
    soft = [at(J, i / 40) for i in range(41)]        # the edge as one smooth sweep through the joints
    for _ in range(3):
        soft = [soft[0]] + [(a + b * 2 + c) / 4 for a, b, c in zip(soft, soft[1:], soft[2:])] + [soft[-1]]
    low = [Vector((x, y, 0.2)) for x, y in ((0.5, -1.95), (1.7, -1.8), (3.0, -1.15), (4.4, -0.3), (5.8, 0.28), (7.1, 0.56), (8.3, 0.56), (9.32, 0.42))]
    lead, trail = lambda s: at(soft, s), lambda s: at(low, s)                                                # noqa: E731

    def along(s):
        """which links carry the wing at the share s of its edge"""
        d = s * ls[-1]
        i = next((i for i in range(len(names)) if d <= ls[i + 1]), len(names) - 1)
        x = (d - ls[i]) / (ls[i + 1] - ls[i])
        for on, j, k in ((x > 0.65 and i + 1 < len(names), i + 1, 0.5 * smooth(0.65, 1.0, x)), (x < 0.35 and i > 0, i - 1, 0.5 * (1 - smooth(0.0, 0.35, x)))):
            if on:
                return {names[i]: 1 - k, names[j]: k}
        return {names[i]: 1.0}

    def tie(s, u):
        k = (1 - smooth(0.02, 0.17, s)) * min(1, u * 1.6)         # at the body the skin keeps to his side
        root = {"0_1": 1.0} if u < 0.15 else {"Hem_1": 1.0} if u < 0.6 else {"Hem_2": 1.0}
        return mix((k, root), (1 - k, along(s))) if k > 0 else along(s)

    def hem(v, shift=0.0, size=(0.84, 1.24, 0.86, 0.98, 0.2)):
        """the torn edge at the share v: (share along the wing, how far it stands out over the trailing line)"""
        x = v * LOBES
        i = min(int(x), LOBES - 1)
        j = min((x - i) * 7, 6.9999)
        (a, b), (c, d) = WAVE[int(j)], WAVE[int(j) + 1]
        a, b = a + (c - a) * (j % 1), b + (d - b) * (j % 1)
        return min(1, max(0, (i + a + shift) / LOBES * 0.985 + 0.004)), b * size[i]

    def skin(u0, u1, reach, d, shift, nu, th, col, puff, **kw):
        nv = LOBES * 7
        way = lambda u, v: v * (1 - smooth(0.35, 1, u)) + hem(v, shift, **kw)[0] * smooth(0.35, 1, u)                # noqa: E731

        def fn(u, v):
            s = way(u, v)
            p, q, w = lead(s), trail(s), u0 + (u1 - u0) * u
            out = (q - p).normalized() if (q - p).length > 0.3 else Vector((0.6, -0.8, 0))
            return p.lerp(q, w) + out * hem(v, shift, **kw)[1] * reach * u ** 3 + Vector((0.18, 0, 0)) * u ** 3 + Vector((0, 0, d * (0.6 + 0.9 * w) + puff * sin(pi * w) * sin(pi * min(1, s * 1.2)) - 0.1 * u ** 3 * sin(2 * pi * v * LOBES) + 0.3 * u * u * smooth(0.45, 0.9, s)))      # (toward the tip the hem leans inward, so that the roll closes)
        t = lambda u, v: tie(way(u, v), min(1, u0 + (u1 - u0) * u))                                            # noqa: E731
        W.cloth(fn, t, nu, nv, th, col)
        return fn, t

    def blue(u, v):
        return grade(SEA, min(1, u ** 1.1 + 0.1 * (vnoise(u * 5, v * 14, 3) - 0.5) * (u < 0.95)))
    top, tied = skin(0.0, 1.0, 0.9, 0.0, 0.0, 5, 0.09, blue, 0.22)
    under, hung = skin(0.06, 1.12, 0.95, -0.28, 0.4, 3, 0.06, lambda u, v: grade(VEIL, u), 0.12, size=(0.8, 1.15, 1.35, 1.25, 0.35))

    def line(top, tied, pts, r, h=0.075, sec=ww.BOX, ends=0.12):
        """a line of light in the skin, seen on both faces; it swells in its middle"""
        W.cord([top(u, v) for u, v in pts], [tied(u, v) for u, v in pts], lambda t: 0.012 + r * sin(pi * min(1, ends + (1 - ends) * t)), WHITE, h, sec, cls=True)
    n = LOBES * 7
    line(top, tied, [(0.965, i / n) for i in range(n + 1)], 0.055, 0.085, KEEL)
    line(under, hung, [(0.93, i / n) for i in range(n + 1)], 0.045, 0.07, KEEL)
    for i in range(LOBES):                          # a dark rib into every crest, with light in its marrow
        v = (i + 0.66) / LOBES
        way = [(0.2, v - 0.15), (0.38, v - 0.14), (0.58, v - 0.105), (0.78, v - 0.045), (0.97, v + 0.014)]
        k = 1 - 0.12 * i
        W.cord([top(*q) for q in way], [tied(*q) for q in way], lambda t, k=k: k * (0.25 - 0.18 * t), SHELL, lambda t, k=k: k * (0.2 - 0.12 * t), KEEL2, ramp=True)
        W.cord([top(*q) + Vector((0, 0, k * (0.15 - 0.07 * j / 4))) for j, q in enumerate(way)], [tied(*q) for q in way], lambda t, k=k: k * (0.115 - 0.085 * t), WHITE, lambda t, k=k: k * (0.09 - 0.04 * t), KEEL2, cls=True)
    for f, t, spots in ((top, tied, ((0.42, 0.17, 0.27), (0.6, 0.32, 0.22), (0.44, 0.4, 0.2), (0.58, 0.54, 0.16), (0.44, 0.62, 0.17), (0.56, 0.84, 0.12))),
                        (under, hung, ((0.42, 0.1, 0.2), (0.6, 0.2, 0.3), (0.4, 0.27, 0.22), (0.62, 0.4, 0.2), (0.45, 0.52, 0.22), (0.5, 0.75, 0.15)))):
        for u, v, r in spots:                       # its stars
            w = t(u, v)
            W.bind = lambda q, w=w: w
            W.star(0, f(u, v), r, WHITE, 0.3, 0.2, 90, 4, cls=True)
    shells(W, K, lead, names, ls)
    return shell_plate(K.wings[0]["At"])


def shells(W, K, lead, names, ls):
    """two rows of chiselled plates along the edge, great ones at the shoulder and small ones at the tip, each over the next, with rims of pearl; three back fins"""
    L = W.loc
    for i, n in enumerate(names):
        l, k = EDGE[i][3], 1 - 0.066 * i
        W.stiff(n)
        w, z = 0.8 * k, 0.36 * k                     # how far it hangs over the skin, half its thickness
        if i < 8:                                   # the lower row, on the side that the camera sees
            low = [(0.0, -0.3 * k), (1.12 * l, -0.3 * k), (1.2 * l, -0.8 * k), (1.02 * l, -1.42 * k), (0.72 * l, -1.7 * k), (0.4 * l, -1.3 * k), (0.02, -0.86 * k)]
            W.slab(n, low, 0.0, 0.34 * k, lambda s, t, k=k: blend(SHELL, SCALE, smooth(-0.62 * k, -1.35 * k, t)), 0.16 * k, ramp=True)
        shape = [(-0.1, 0.24 * k), (0.42 * l, 0.42 * k), (0.95 * l, 0.36 * k), (1.22 * l, 0.06), (1.14 * l, -0.42 * w), (0.84 * l, -w), (0.46 * l, -0.66 * w), (0.06 * l, -0.42 * w), (-0.14, -0.1)]
        mid = (0.52 * l, -0.12 * w)
        W.slab(n, [((s - mid[0]) * 1.12 + mid[0], (t - mid[1]) * 1.17 + mid[1]) for s, t in shape], -z * 0.55, z * 0.55, NACRE, 0, ramp=True)
        W.slab(n, shape, -z, z, SHELL, 0.2 * k, ramp=True)
        if i in (2, 4, 6):                          # a back fin that leans outward
            q = (0.95, 0, 0.74, 0, 0.56)[i - 2]
            W.slab(n, [(-0.05, 0.2), (0.12, 0.3 * k + 0.45 * q), (0.55 * q + 0.2, 0.3 * k + 0.95 * q), (1.05 * q + 0.25, 0.3 * k + 1.12 * q), (0.8 * q + 0.2, 0.3 * k + 0.5 * q), (0.95 * l, 0.2)], -0.1 * k, 0.1 * k, lambda s, t, k=k, q=q: blend(SHELL, NACRE, smooth(0.3 * k, 0.3 * k + 0.7 * q, t)), 0.05, ramp=True)
    W.stiff("E2")
    c = L("E2", 0.5, -0.02)
    for d in (1, -1):                               # the great pearl in its ring of gold
        lathe(W, 0, c, [(0.4, d * 0.2), (0.44, d * 0.36), (0.36, d * 0.46), (0.29, d * 0.38)], GILT, 8, sm=False, ramp=True)
        W.ball(0, c + Vector((0, 0, d * 0.38)), 0.32, lambda v: mixc((226, 190, 240), (255, 252, 246), smooth(-0.32, 0.2, v.y - c.y)), (1, 1, 0.75), 4, 8)


def blend(a, b, t):
    return mixc(a[0], b[0], t), mixc(a[1], b[1], t)


KEEL, KEEL2 = [(-1, 0), (0, -1), (1, 0), (0, 1)], [(-1, -0.3), (0, -1), (1, -0.3), (0, 1)]


def shell_plate(S):
    g = Geo()
    W = ww.Wing("Mount", lambda q: Vector((q[0], q[2], q[1])), {}, (20, 40, 110))
    ring = lambda k, d: [(0.66 * k * x, -0.3 + 0.85 * k * z, d) for x, z in ((-0.5, 0.95), (0.5, 0.95), (0.95, 0.5), (0.9, -0.1), (0.45, -0.75), (0, -1.05), (-0.45, -0.75), (-0.9, -0.1), (-0.95, 0.5))]     # noqa: E731
    ww.loft(W, g, [ring(1, -0.36), ring(1, 0.0), ring(0.8, 0.16)], SHELL, ramp=True)
    lathe(W, g, (0, -0.25, 0), [(0.44, 0.08), (0.46, 0.2), (0.36, 0.3), (0.3, 0.2)], GILT, 12, sm=False, ramp=True)
    W.ball(g, (0, -0.25, 0.24), 0.3, lambda v: mixc((226, 196, 240), (255, 252, 246), smooth(-0.2, 0.25, v.y + 0.25)), rows=5, cols=8)
    for s in (1, -1):
        lathe(W, g, (s * S.x, S.y, 0), [(0.42, -0.34), (0.5, -0.2), (0.42, 0.0)], SHELL, 8, sm=False, ramp=True)
    return g


if __name__ == "__main__":
    main()
