"""Cyber Mecha (tier 9) on the folding skeleton: a machine arm on pistons that carries three great panels of energy cells, like a fighter that transforms.
python tools/art/turn.py tools/art/fold_cyber.py        (docs/WING_RIG.md; always with VW_OUT_ROOT; drawn in the open pose: fold_flat.py)
Each panel is two plates: the outer one runs out of the inner one like a drawer. They fold one after another, because each hangs on a joint of its own (Arm, Elbow, Wrist)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fold_flat import *  # noqa: E402,F403
from fold_flat import main, mix, mixc, smooth, lathe, ww, Geo, WHITE, fw, rad  # noqa: E402
from fold_wings import pair, hsh  # noqa: E402

DARK, STEEL, PLATE = ((16, 12, 44), (62, 50, 128)), ((34, 26, 84), (110, 94, 206)), ((92, 72, 180), (204, 186, 255))
RIM, BOLT = ((118, 88, 232), (226, 210, 255)), ((120, 112, 190), (242, 240, 255))
CELLS = [((8, 34, 60), (20, 66, 92)), ((4, 74, 84), (18, 120, 112)), ((10, 140, 98), (60, 214, 140))]                      # out, waking, lit; full power is neon


LA, LF = 1.8, 2.05


def inside(p, poly, margin):
    """how far p lies in the outline, at least `margin`"""
    hit, near = False, 9.0
    for a, b in zip(poly, poly[1:] + poly[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]:
            hit = not hit
        d, q = Vector((b[0] - a[0], b[1] - a[1])), Vector((p[0] - a[0], p[1] - a[1]))
        near = min(near, (q - d * min(max(q.dot(d) / d.length_squared, 0), 1)).length)
    return hit and near > margin


@pair("CyberWings", tier=9, style="thrust", tune=dict(Step=0.5), jets=[("Arm", (1.14, 2.08, 0.74), 0.7)], tint=(34, 20, 84), glow=(64, 235, 112))
def mecha(K, W):
    A = K.wing("A", (0.42, 0.12, 0.2), spread=(-8, -14, 0), tuck=(8, 42, -14), gain=0.86)
    K.bone("Arm", A, "Arm", (28, 24, -5), LA)
    K.bone("Fore", "Arm", "Elbow", (50, 82, 102), LF)
    for n, up, at_, ch, a, l1, l2, out in (("P1", "Arm", 0.6, "Arm", (-53, -66, -88), 2.3, 1.7, 1.5), ("P2", "Fore", 0.36, "Elbow", (-22, -48, -87), 2.8, 2.0, 1.85), ("P3", "Fore", 1.0, "Wrist", (10, -39, -87), 3.2, 1.7, 1.75)):
        K.bone(n + "_1", up, ch, a, l1, at_)
        K.bone(n + "_2", n + "_1", ch, (a[0], a[1], a[2] + 3), l2, link=2, links=2, slide=(0, -out, 0))
    K.finger("Tip", "P3_2", [(15, -34, -90)], (1.0,), 0.0)
    L = W.loc

    def bar(name, pts, r, col, h=None, sec=ww.SOFT, **kw):
        W.stiff(name)
        W.tube(0, [L(name, *p) for p in pts], r, col, h, sec, sm=False, **kw)

    def cells(name, poly, r, h0, h1, power, seed, margin):
        """a comb of energy cells let into a plate: power(s, t) 0..1 says how far the current has come"""
        W.stiff(name)
        dx, dy = r * 1.5, r * sqrt3
        for i in range(-2, 16):
            for j in range(-5, 6):
                c = (i * dx, j * dy + (dy / 2 if i % 2 else 0))
                if not inside(c, poly, margin):
                    continue
                q = power(*c) + 0.34 * (hsh(i, j, seed) - 0.5)
                pts = [(c[0] + 0.86 * r * cos(rad(60 * k)), c[1] + 0.86 * r * sin(rad(60 * k))) for k in range(6)]
                if q > 0.62:
                    W.slab(name, pts, h0, h1, WHITE, 0, cls=True)
                else:
                    W.slab(name, pts, h0, h1, CELLS[0 if q < 0.2 else 1 if q < 0.42 else 2], 0.03, ramp=True)

    def panel(n, h, k, L1, base, ext, edge, seed):
        """two plates one over the other; base, ext = outlines in the panel's own axes"""
        a, b = n + "_1", n + "_2"
        ext_ = [(s - L1, t) for s, t in ext]
        W.slab(b, ext_, h, h + 0.11, STEEL, 0.04, ramp=True)
        bar(b, [(s - L1, t, h + 0.055) for s, t in edge], 0.06, WHITE, 0.075, ww.BOX, cls=True)
        W.slab(a, base, h + 0.13, h + 0.26, PLATE, 0.045, ramp=True)
        W.slab(a, [(s * 0.93 + 0.035 * L1, t * 0.84) for s, t in base], h + 0.115, h + 0.275, DARK, 0.02, ramp=True)
        bar(b, [(s - L1, t - 0.1, h + 0.055) for s, t in (ext[0], ext[1])], lambda t: 0.09 - 0.05 * t, RIM, 0.095, ramp=True)      # the keel of the drawer
        W.stiff(a)
        for s, t in (base[1], base[2], base[5], base[6]):
            c = L(a, s * 0.95 + 0.02 * L1, t * 0.9, 0)
            lathe(W, 0, c, [(0.075, h + 0.1), (0.075, h + 0.29), (0.045, h + 0.31)], BOLT, 6, sm=False, ramp=True)
        cells(a, base, 0.33 * k, h + 0.1, h + 0.3, lambda s, t: 1.05 - 0.5 * s / L1, seed, 0.36 * k)
        cells(b, ext_, 0.25 * k, h - 0.02, h + 0.13, lambda s, t: 0.6 - 0.28 * s / L1, seed + 3, 0.27 * k)

    P3 = dict(base=[(-0.3, 0.36), (0.15, 0.74), (2.75, 0.82), (3.3, 0.34), (3.0, -0.6), (2.6, -1.24), (1.05, -1.36), (0.4, -0.82), (-0.3, -0.38)],
              ext=[(1.8, 0.66), (4.9, 0.62), (5.1, 0.1), (4.35, -0.72), (4.2, -0.52), (3.35, -1.3), (1.8, -1.2)], edge=((5.06, 0.02), (4.4, -0.71), (4.2, -0.56), (3.4, -1.28)))
    P2 = dict(base=[(-0.3, 0.38), (0.2, 0.76), (2.35, 0.84), (2.85, 0.38), (2.6, -0.5), (2.2, -1.06), (0.9, -1.18), (0.35, -0.74), (-0.3, -0.38)],
              ext=[(1.6, 0.68), (4.3, 0.74), (5.5, 0.5), (4.1, -0.5), (3.95, -0.3), (2.95, -1.12), (1.6, -1.06)], edge=((5.4, 0.42), (4.13, -0.49), (3.95, -0.33), (3.0, -1.1)))
    P1 = dict(base=[(-0.3, 0.38), (0.2, 0.7), (1.9, 0.78), (2.35, 0.36), (2.15, -0.44), (1.8, -0.94), (0.75, -1.04), (0.25, -0.66), (-0.3, -0.36)],
              ext=[(1.3, 0.62), (3.4, 0.66), (4.5, 0.44), (3.35, -0.42), (3.2, -0.24), (2.4, -0.94), (1.3, -0.9)], edge=((4.42, 0.37), (3.38, -0.41), (3.2, -0.27), (2.45, -0.92)))
    panel("P3", -0.38, 1.0, 3.2, seed=1, **P3)
    panel("P2", -0.07, 0.94, 2.8, seed=2, **P2)
    panel("P1", 0.24, 0.86, 2.3, seed=5, **P1)
    # the machine arm
    H, H0 = 0.74, 0.4                               # (at the shoulder it starts lower: tucked, the two arms must not meet)
    for n, l, r in (("Arm", LA, 0.25), ("Fore", LF, 0.22)):
        bar(n, [(0, 0, H0 if n == "Arm" else H), (0.3, 0, H0 + 0.1 if n == "Arm" else H), (l * 0.5, 0, H), (l - 0.3, 0, H), (l, 0, H)], lambda t, r=r: r * (0.8 + 0.4 * sin(pi * t)), STEEL, lambda t: 0.17, ramp=True)
        W.slab(n, [(0.55, 0.32), (l - 0.5, 0.36), (l - 0.28, 0.0), (l - 0.55, -0.32), (0.6, -0.28)], H + 0.13, H + 0.3, PLATE, 0.05, ramp=True)
        bar(n, [(0.75, 0.02, H + 0.3), (l - 0.65, 0.02, H + 0.3)], 0.06, WHITE, 0.04, ww.BOX, cls=True)
    # pistons, each end on its own bone
    for a, b in ((("Arm", 0.35, 0.44), ("Fore", 0.85, 0.4)), (("Arm", 0.7, -0.38), ("Fore", 0.45, -0.36))):
        p, q = L(*a, H), L(*b, H)
        W.cord([p, p.lerp(q, 0.55)], [{a[0]: 1.0}, {a[0]: 0.45, b[0]: 0.55}], 0.14, STEEL, None, 6, ramp=True)
        W.cord([p.lerp(q, 0.5), q], [{a[0]: 0.5, b[0]: 0.5}, {b[0]: 1.0}], 0.08, BOLT, None, 6, ramp=True)
    for n, r, d0, d1, lit_ in (("Arm", 0.44, -0.24, 0.52, 0), ("Fore", 0.42, 0.1, 1.06, 0.5), ("P3_1", 0.62, -0.46, 1.12, 1)):
        W.stiff(n)
        c = L(n, 0)
        lathe(W, 0, c, [(r * 0.7, d0), (r * 0.8, d0 + 0.08), (r * 0.8, d1 - 0.4), (r, d1 - 0.3), (r, d1 - 0.1), (r * 0.78, d1)], DARK, 8, sm=False, ramp=True)
        if lit_:
            lathe(W, 0, c, [(r * 0.98, d1 - 0.12), (r * 1.1, d1 - 0.04), (r * 0.9, d1 + 0.08), (r * 0.62, d1 + 0.08), (r * 0.6, d1)], RIM, 8, sm=False, ramp=True)
            lathe(W, 0, c, [(r * 0.56, d1 - 0.02), (r * 0.56, d1 + 0.06), (r * 0.3, d1 + 0.14)], WHITE if lit_ == 1 else PLATE, 8, sm=False, **(dict(cls=True) if lit_ == 1 else dict(ramp=True)))
        else:
            lathe(W, 0, c, [(r * 0.86, d1 - 0.06), (r * 0.8, d1 + 0.1), (r * 0.4, d1 + 0.14)], PLATE, 6, sm=False, ramp=True)
    # the exhaust under the elbow
    W.stiff("Arm")
    c, ax = L("Arm", LA - 0.12, -0.36, H), W.way("Arm", 0.35, -1)
    lathe(W, 0, c, [(0.2, -0.1), (0.24, 0.1), (0.19, 0.42), (0.27, 0.86), (0.2, 0.86), (0.17, 0.62)], STEEL, 8, ax, sm=False, ramp=True)
    lathe(W, 0, c, [(0.21, 0.36), (0.235, 0.5), (0.235, 0.58), (0.2, 0.62)], RIM, 8, ax, sm=False, ramp=True)
    lathe(W, 0, c, [(0.165, 0.6), (0.165, 0.84), (0.07, 1.0)], WHITE, 8, ax, sm=False, cls=True)
    # the last blade, the one that steers
    W.slab("Tip_1", [(-0.9, 0.5), (0.1, 0.56), (1.25, 0.36), (0.0, -0.4), (-0.4, -0.5), (-0.9, -0.5)], -0.51, -0.4, RIM, 0.045, ramp=True)
    return core(K.wings[0]["At"])


sqrt3 = 3 ** 0.5


def core(S):
    g = Geo()
    W = ww.Wing("Mount", lambda q: Vector((q[0], q[2], q[1])), {}, (34, 20, 84))
    ring = lambda k, d: [(0.62 * k * x, -0.3 + 0.8 * k * z, d) for x, z in ((-0.55, 1), (0.55, 1), (1, 0.3), (0.62, -0.62), (0, -1.05), (-0.62, -0.62), (-1, 0.3))]          # noqa: E731
    ww.loft(W, g, [ring(1, -0.36), ring(1, 0.02), ring(0.84, 0.16)], STEEL, ramp=True)
    ww.loft(W, g, [ring(0.6, 0.1), ring(0.6, 0.26), ring(0.46, 0.34)], PLATE, ramp=True)
    ww.loft(W, g, [ring(0.34, 0.3), ring(0.34, 0.4), ring(0.22, 0.44)], (120, 255, 170))
    for s in (1, -1):
        lathe(W, g, (s * S.x, S.y, 0), [(0.44, -0.34), (0.52, -0.2), (0.44, 0.0)], DARK, 8, sm=False, ramp=True)
    return g


if __name__ == "__main__":
    main()
