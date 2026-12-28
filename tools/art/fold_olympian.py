"""Olympian (tier 11) on the folding skeleton of fold_wings.py: the wings of a god's war-drake, tall and upright. A thick arm of dark bronze between
gold rails, with three large cut stones a side, each in a gold setting of its own and clear of the next in every pose (the owner, 27 December); under it hang three terraces of ivory blades with gold rims, each longer than the one above,
the longest ones end like spearheads; wine red between them. The light: thin gold veins from the arm into the blades and the heart of the sun stone at the wrist.
Tucked, the upper half folds down behind the arm. How to build and look: docs/WING_RIG.md.
VW_OUT_ROOT=qa/tmp/wings/OlympianWings python tools/art/turn.py tools/art/fold_olympian.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fold_frost import *  # noqa: E402,F403
from fold_frost import fw, pair, v3, blade, on, along, between, mixc, smooth, at, lathe, Geo, loft, Wing  # noqa: E402

fw.PAIRS.clear()

IVORY = [(0.0, ((46, 10, 26), (96, 28, 42))), (0.2, ((92, 34, 40), (174, 92, 70))), (0.42, ((192, 146, 112), (240, 206, 160))), (0.66, ((210, 180, 150), (248, 234, 206))), (1.0, ((226, 204, 176), (255, 250, 234)))]
BRONZE = ((44, 20, 28), (128, 74, 52))
GILD = ((176, 84, 16), (255, 198, 62))
WINE = ((78, 10, 30), (186, 36, 56))
RIM = ((140, 60, 14), (232, 158, 40))
RUBY = [(44, 0, 18), (112, 4, 30), (186, 14, 42), (240, 58, 70), (255, 196, 184)]      # a stone's facets, from the darkest to the brightest
SUN = [(150, 62, 4), (226, 122, 12), (255, 186, 44), (255, 226, 120), (255, 250, 214)]
HALF = [(-1, 0), (-0.55, -0.9), (0.55, -0.9), (1, 0), (0.55, 0.9), (-0.55, 0.9)]
# outlines (share, front side, trailing side): a long blade that ends in a spearhead, an enamelled shield
SPEAR = [(0.0, 0.3, 0.3), (0.12, 0.62, 0.62), (0.34, 0.9, 0.92), (0.56, 1.0, 1.02), (0.68, 0.9, 0.92), (0.715, 0.8, 0.8), (0.76, 1.02, 1.06), (0.87, 0.68, 0.7), (1.0, 0.03, 0.03)]
ENAMEL = [(0.0, 0.4, 0.4), (0.18, 0.78, 0.8), (0.5, 1.0, 1.02), (0.72, 0.98, 1.02), (0.86, 0.64, 0.68), (1.0, 0.04, 0.04)]


@pair("OlympianWings", tier=11, style="owl", tune=dict(Hz=0.8, Follow=0.6, Step=0.5), tint=(96, 30, 40), glow=(255, 172, 40))
def olympian(K, W):
    A = K.wing("A", (0.42, 0.12, 0.2), spread=(-16, 4, 0), tuck=(8, 36, -26), gain=0.55)
    K.bone("Arm", A, "Arm", (38, 29, 20), 1.7)
    K.bone("Fore", "Arm", "Elbow", (72, 85, 98), 2.5)
    K.bone("Hand", "Fore", "Wrist", (44, -18, -80), 0.5)
    s, E, J = K.wings[0]["At"], K.by["Arm"]["Tail"], K.by["Fore"]["Tail"]
    # the long blades: (what they hang on, where, spread angles, length, half width), from the front one to the one at the body
    spec = [("Hand", J, (76, 56), 5.4, 0.64), ("Hand", J, (49, 32), 5.5, 0.7), ("Hand", J, (23, 7), 5.4, 0.72), ("Hand", J, (-3, -18), 5.2, 0.7),
            ("Fore", E.lerp(J, 0.66), (-27, -40), 4.7, 0.67), ("Fore", E.lerp(J, 0.3), (-48, -59), 4.0, 0.62), ("Arm", s.lerp(E, 0.74), (-68, -76), 3.2, 0.56)]

    def enamel(t, rim, side, r):
        """wine red under the row above, ivory outside, a gold rim; the front half a little warmer, so the ridge shows"""
        if rim:
            return tuple(mixc(x, y, smooth(0.05, 0.3, t)) for x, y in zip(BRONZE, RIM))
        a = along(IVORY, t)
        return a if side < 0 else tuple(mixc(x, y, 0.22) for x, y in zip(a, GILD))
    F = []
    for i, (up, root, sp, L, w) in enumerate(spec):
        name, d = f"B{i}", -0.2 + 0.06 * i
        tk = (-88 - 0.8 * i, -91 - 0.8 * i)
        flat = p = K.finger(name, up, [(a, (a + b) / 2, b) for a, b in zip(sp, tk)], (0.54 * L, 0.46 * L), i / 6, at_=root, d=d, soft=0.9)
        if i > 3:                                   # tucked, the inner ones slide in under the row above: at the take-off they would swing through his back
            K.by[name + "_2"]["Slide"] = [0, -1.0, 0]
        up_ = 0.42 - d                              # every root rises to the arm's underside: in the wrist they are one bunch
        rise = lambda up: [at(flat, k / 12) + Vector((0, 0, up * (1 - smooth(0.25, 1.3, L * k / 12)))) for k in range(13)]     # noqa: E731,B023
        p = rise(up_)
        F.append(rise(0.1 - d))                     # the skin's own path stays under all three rows
        W.chain(name)
        # three terraces: the long blade, and two shorter ones that lie on it and ride on its first link
        u = Vector((cos(rad((sp[0] + tk[0]) / 2)), sin(rad((sp[0] + tk[0]) / 2)), 0))
        base = Vector((*root.xy, d))
        for row, (l, wide, prof, z, crest) in enumerate(((1.0, 1.0, SPEAR, 0, 0.16), (0.63, 0.84, ENAMEL, 0.3 - 0.022 * i, 0.15), (0.38, 0.66, ENAMEL, 0.58 - 0.022 * i, 0.13))):
            q = p if row == 0 else [base + u * (L * l * x) + Vector((0, 0, z + (0.5 - d - z) * (1 - smooth(0.2, 1.2, L * l * x)))) for x in (0, 0.12, 0.24, 0.36, 0.6, 1)]
            pr = [(t, a * w * wide, b * w * wide) for t, a, b in prof]
            if row:
                W.stiff(name + "_1")
            th = 0.04 if row == 0 else 0.028
            blade(W, q, pr, enamel, crest, th, 0.8, 0.0)
            a, b = ((0.62, 0.79), (0.5, 0.84), (0.42, 0.84))[row]                          # the vein: where the row above leaves the blade free
            W.tube(0, [on(q, pr, a + (b - a) * x, 0.0, 1, crest, th) + Vector((0, 0, 0.012)) for x in (0, 0.5, 1)], lambda t: 0.04 - 0.026 * t, WHITE, 0.022, BOX, sm=False, cls=True)     # noqa: B023
    for i in range(6):                              # the deep tone between the ivory: a wine red skin behind the long blades
        between(W, K, F[i], F[i + 1], f"B{i}", f"B{i + 1}", 0.86, lambda u, v: mixc((40, 8, 24), (112, 22, 42), u), nu=6)
    # the arm lies over the blades' roots: dark bronze between two gold rails, a gold hinge at the elbow, and three stones a side
    TOP = 0.94
    e, j = E + Vector((0, 0, TOP - 0.3)), J + Vector((0, 0, TOP - 0.2))
    arm, fore = [s, s.lerp(e, 0.45) + Vector((0, -0.06, 0)), e], [e, e.lerp(j, 0.5) + Vector((0.06, 0, 0.04)), j]
    flat = lambda a, b: Vector((b.x - a.x, b.y - a.y, 0)).normalized()                      # noqa: E731
    # (what it sits on, where on the arm, half as long, half as wide, its colours). Each keeps clear of the next in every pose: they lie on different links, away from the joints
    for name, path, r0, r1, t, a, b in (("Arm", arm, 0.52, 0.54, 0.45, 0.51, 0.47), ("Fore", fore, 0.54, 0.5, 0.45, 0.66, 0.5)):
        W.stiff(name)
        r = lambda t: r0 + (r1 - r0) * t                                                    # noqa: E731,B023
        W.tube(0, [at(path, q / 4) for q in range(5)], r, BRONZE, lambda t: 0.68 * r(t), HALF, sm=False, ramp=True)     # noqa: B023
        u = flat(path[0], path[-1])
        v = Vector((-u.y, u.x, 0))
        for k in (1, -1):                           # the rails
            W.tube(0, [at(path, q / 4) + v * k * r(q / 4) * 0.72 + Vector((0, 0, 0.5 * r(q / 4))) for q in range(5)], 0.085, GILD, 0.085, BOX, sm=False, ramp=True)
        c = at(path, t) + Vector((0, 0, 0.68 * 0.9 * r(t)))
        jewel(W, c, u, a, b, RUBY)
    W.stiff("Fore")
    lathe(W, 0, (*E.xy, 0), [(0.4, TOP - 0.4), (0.42, TOP - 0.02), (0.32, TOP + 0.1), (0.18, TOP + 0.13)], GILD, 8, sm=False, ramp=True)
    # the sun stone at the wrist, in a high setting: the hand turns under it
    lathe(W, 0, (*J.xy, 0), [(0.2, -0.16), (0.36, -0.04), (0.56, TOP - 0.2), (0.56, TOP + 0.2)], BRONZE, 10, sm=False, ramp=True)
    jewel(W, Vector((*J.xy, TOP + 0.24)), flat(E, J), 0.6, 0.6, SUN, 10, heart=True)
    W.stiff("Hand")                                 # no stone on the hand: shut, it lies back along the forearm and would go through the one there
    u = flat(J, K.by["Hand"]["Tail"])
    q = [J + u * x + Vector((0, 0, z)) for x, z in ((0.3, TOP - 0.54), (0.8, TOP - 0.48), (1.5, TOP - 0.5), (2.0, TOP - 0.64))]
    W.tube(0, q, lambda t: 0.44 * (1 - 0.86 * t ** 1.6), lambda t, _: GILD if t > 0.6 else BRONZE, lambda t: 0.25 * (1 - 0.6 * t), HALF, sm=False, ramp=True)
    return gold_plate(s)


def jewel(W, c, u, a, b, tones, n=8, heart=False):
    """a cut stone in a gold setting of its own: c = the middle of its foot, u = its long way, a, b = half as long and as wide with the gold, n corners.
    A stepped gold frame, the stone with a crown of facets under a flat table, four claws; tones = its colours from the darkest facet to the brightest;
    heart: the table is light"""
    u = v3(u)
    v = Vector((-u.y, u.x, 0))
    turn = [2 * pi * (k + 0.5) / n for k in range(n)]
    out = lambda k, h, half=0: [c + u * (a * k * cos(t + half * pi / n)) + v * (b * k * sin(t + half * pi / n)) + Vector((0, 0, h)) for t in turn]     # noqa: E731
    loft(W, 0, [out(0.9, -0.12), out(1.0, 0.0), out(1.0, 0.07), out(0.9, 0.15), out(0.8, 0.16), out(0.78, 0.1)], GILD, ramp=True)
    low, mid, top = out(0.775, 0.135), out(0.67, 0.26, 1), out(0.42, 0.35)
    light = Vector((-0.45, 0.7, 0.55)).normalized()

    def tone(ps, k):
        """how bright a facet is: by how it stands to the light, and every second one a step darker, as in a cut stone"""
        d = (ps[1] - ps[0]).cross(ps[2] - ps[0]).normalized()
        x = min(max(0.5 + 0.62 * d.dot(light) - 0.3 + 0.17 * (-1) ** k, 0), 0.999) * (len(tones) - 1)
        return mixc(tones[int(x)], tones[int(x) + 1], x % 1)
    fs, cs = [], []
    vs = low + mid + top + [p - Vector((0, 0, 0.1)) for p in low]
    for k in range(n):
        m = (k + 1) % n
        for f, dark in (((k, m, n + k), 0), ((m, n + m, n + k), 1), ((n + k, n + m, 2 * n + m), 0), ((n + k, 2 * n + m, 2 * n + k), 1), ((3 * n + k, 3 * n + m, m, k), 0)):
            fs.append(f)
            cs.append(tone([vs[i] for i in f], k + dark))
    fs += [tuple(range(2 * n, 3 * n)), tuple(reversed(range(3 * n, 4 * n)))]
    cs += [tones[-2], tones[0]]
    W.put(0, vs, fs, cs, each=True)
    h = Vector((0, 0, 0.355))
    if heart:                                       # a light in it, itself cut
        W.gem(0, c + h - u * 0.3 * a, c + h + u * 0.3 * a, 0.3 * b, WHITE, n, 0.3, 0.7, 1, turn=0, deep=0.3, cls=True)
    else:                                           # the window's light on the table
        W.plate(0, [c + u * a * x + v * b * y for x, y in ((-0.3, 0.02), (-0.12, 0.27), (0.12, 0.27), (-0.16, -0.12))], c.z + 0.34, c.z + 0.362, tones[-1], 0)
    for k in range(4):                              # the claws
        t = turn[(k * n // 4 + (n // 8)) % n] if n % 4 == 0 else 2 * pi * (k + 0.5) / 4
        o = lambda x, z, t=t: c + u * (a * x * cos(t)) + v * (b * x * sin(t)) + Vector((0, 0, z))     # noqa: E731
        W.tube(0, [o(0.96, 0.06), o(0.87, 0.23), o(0.7, 0.29)], lambda q: 0.07 - 0.035 * q, GILD, sec=4, sm=False, ramp=True)


def gold_plate(S):
    """a gold shield on his back, a boss over each shoulder's root"""
    g = Geo()
    for s in (0, 1, -1):
        W = Wing("Mount", lambda q, k=s or 1: Vector((q[0] * k, q[2], q[1])), {}, (96, 30, 40))
        if s:
            lathe(W, g, (S.x, S.y, 0), [(0.4, -0.22), (0.52, -0.1), (0.52, 0.16), (0.34, 0.3)], GILD, 10, sm=False, ramp=True)
        else:
            ring = lambda k, d: [(0.76 * k * x, -0.36 + 1.05 * k * z, d) for x, z in ((0, 0.72), (0.8, 0.66), (1, 0.0), (0.62, -0.7), (0, -1.15), (-0.62, -0.7), (-1, 0.0), (-0.8, 0.66))]     # noqa: E731
            loft(W, g, [ring(1.0, -0.2), ring(1.0, 0.02), ring(0.8, 0.12)], GILD, ramp=True)
            loft(W, g, [ring(0.7, 0.1), ring(0.7, 0.18), ring(0.5, 0.26)], BRONZE, ramp=True)
    return g


if __name__ == "__main__":
    fw.build("OlympianWings")
