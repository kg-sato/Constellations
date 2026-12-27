"""Olympian (tier 11) on the folding skeleton of fold_wings.py: the wings of a god's war-drake, tall and upright. A thick arm of dark bronze under a row of
large round-topped gold shields that shift over each other; under it hang three terraces of ivory blades with gold rims, each longer than the one above,
the longest ones end like spearheads; wine red between them. The light: thin gold veins from the arm into the blades and one sun stone at the wrist.
Tucked, the upper half folds down behind the arm. How to build and look: docs/WING_RIG.md.
VW_OUT_ROOT=qa/tmp/wings/OlympianWings python tools/art/turn.py tools/art/fold_olympian.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fold_frost import *  # noqa: E402,F403
from fold_frost import fw, pair, blade, on, along, between, mixc, smooth, at, lathe, Geo, loft, Wing  # noqa: E402

fw.PAIRS.clear()

IVORY = [(0.0, ((46, 10, 26), (96, 28, 42))), (0.2, ((92, 34, 40), (174, 92, 70))), (0.42, ((192, 146, 112), (240, 206, 160))), (0.66, ((210, 180, 150), (248, 234, 206))), (1.0, ((226, 204, 176), (255, 250, 234)))]
BRONZE = ((44, 20, 28), (128, 74, 52))
GILD = ((176, 84, 16), (255, 198, 62))
WINE = ((78, 10, 30), (186, 36, 56))
RIM = ((140, 60, 14), (232, 158, 40))
BRIGHT = ((224, 142, 34), (255, 236, 150))
HALF = [(-1, 0), (-0.55, -0.9), (0.55, -0.9), (1, 0), (0.55, 0.9), (-0.55, 0.9)]
# outlines (share, front side, trailing side): a long blade that ends in a spearhead, an enamelled shield, a gold shield with a round top
SPEAR = [(0.0, 0.3, 0.3), (0.12, 0.62, 0.62), (0.34, 0.9, 0.92), (0.56, 1.0, 1.02), (0.68, 0.9, 0.92), (0.715, 0.8, 0.8), (0.76, 1.02, 1.06), (0.87, 0.68, 0.7), (1.0, 0.03, 0.03)]
ENAMEL = [(0.0, 0.4, 0.4), (0.18, 0.78, 0.8), (0.5, 1.0, 1.02), (0.72, 0.98, 1.02), (0.86, 0.64, 0.68), (1.0, 0.04, 0.04)]
ROUND = [(0.0, 0.46, 0.46), (0.07, 0.78, 0.78), (0.2, 1.0, 1.0), (0.58, 1.0, 1.0), (0.82, 0.74, 0.74), (0.95, 0.4, 0.4), (1.0, 0.2, 0.2)]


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
    # the arm lies over the blades' roots: dark bronze, thick, gold shields in a row, each half under the next
    TOP = 0.94

    def shield(c, u, k, w):
        """one gold shield round c, its round top at the front edge, pointing along u; a drop of red enamel in it"""
        up = lambda x, z: c + u * (x * k) + Vector((0, 0, z))                               # noqa: E731
        q = [up(-0.3, -0.05), up(0.0, 0.03), up(0.5, 0.03), up(1.1, -0.06)]
        blade(W, q, [(x, a * w, b * w) for x, a, b in ROUND], lambda t, rim, side, r: BRONZE if rim else GILD, 0.07, 0.07, 0.84, 0.0, False)
        q = [up(0.02, 0.15), up(0.4, 0.17), up(0.92, 0.1)]
        blade(W, q, [(0, 0.1 * w, 0.1 * w), (0.3, 0.46 * w, 0.46 * w), (0.48, 0.5 * w, 0.5 * w), (1, 0.02, 0.02)], lambda t, rim, side, r: BRIGHT if rim else WINE, 0.06, 0.05, 0.7, 0.0, False)
    e, j = E + Vector((0, 0, TOP - 0.3)), J + Vector((0, 0, TOP - 0.2))
    arm, fore = [s, s.lerp(e, 0.45) + Vector((0, -0.06, 0)), e], [e, e.lerp(j, 0.5) + Vector((0.06, 0, 0.04)), j]
    for name, path, r0, r1, ts in (("Arm", arm, 0.46, 0.44, (0.34, 0.76)), ("Fore", fore, 0.44, 0.4, (0.12, 0.44, 0.76))):
        W.stiff(name)
        W.tube(0, [at(path, q / 4) for q in range(5)], lambda t: r0 + (r1 - r0) * t, BRONZE, lambda t: 0.75 * (r0 + (r1 - r0) * t), HALF, sm=False, ramp=True)     # noqa: B023
        u = (path[-1] - path[0]).normalized()
        u = Vector((u.x, u.y, 0)).normalized()
        down = Vector((u.y, -u.x, 0)) * cos(rad(16)) + u * sin(rad(16))                    # toward the blades, leaning to the tip
        for k, t in enumerate(ts):
            shield(at(path, t) + Vector((0, 0, 0.27 + 0.05 * k)), down, 1.0, 0.64)
    W.stiff("Hand")                                 # the last shield turns with the hand
    shield(J + Vector((0, 0, TOP + 0.27)), (K.by["Hand"]["Tail"] - J).normalized().xy.to_3d(), 1.25, 0.62)
    W.stiff("Fore")                                 # the sun stone
    lathe(W, 0, (J.x, J.y, 0), [(0.2, -0.16), (0.36, -0.04), (0.6, TOP - 0.2), (0.62, TOP + 0.48), (0.46, TOP + 0.6)], BRONZE, 10, sm=False, ramp=True)
    lathe(W, 0, (J.x, J.y, 0), [(0.54, TOP + 0.5), (0.54, TOP + 0.64), (0.4, TOP + 0.68)], GILD, 10, sm=False, ramp=True)
    W.ball(0, (*J.xy, TOP + 0.64), 0.38, WHITE, (1, 1, 0.6), 4, 8, sm=False, cls=True)
    return gold_plate(s)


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
