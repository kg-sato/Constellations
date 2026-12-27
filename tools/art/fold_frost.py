"""Frost Phoenix (tier 8) on the folding skeleton of fold_wings.py: a bare frosted arm carries a fan of broad ice blades; the last three are very long
and end in a drop of cold light, like the tail of a phoenix. They lie down one over the other. How to build and look: docs/WING_RIG.md.
VW_OUT_ROOT=qa/tmp/wings/SaturnWings python tools/art/turn.py tools/art/fold_frost.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fold_thunder import *  # noqa: E402,F403
from fold_thunder import fw, pair, blade, on, along, skin, mix, along_chain, mixc, smooth, at, hsh, lathe, Geo, loft, Wing  # noqa: E402

fw.PAIRS.clear()

ICE = [(0.0, ((16, 10, 74), (42, 32, 140))), (0.26, ((24, 26, 124), (52, 66, 200))), (0.5, ((6, 104, 164), (24, 170, 220))), (0.76, ((26, 178, 200), (110, 236, 236))), (1.0, ((160, 226, 240), (244, 255, 255)))]
LILAC = [(0.0, ((54, 20, 128), (108, 56, 214))), (0.5, ((128, 62, 208), (200, 124, 255))), (1.0, ((206, 150, 246), (252, 228, 255)))]
SNOW = [(0.0, ((92, 92, 196), (150, 160, 246))), (0.5, ((138, 168, 236), (212, 232, 255))), (1.0, ((190, 216, 250), (252, 255, 255)))]
FROST = ((112, 138, 220), (244, 251, 255))
DEEP = ((26, 24, 104), (72, 78, 190))
HALF = [(-1, 0), (-0.55, -0.9), (0.55, -0.9), (1, 0), (0.55, 0.9), (-0.55, 0.9)]
# outlines (share, front side, trailing side): a pane of ice with chips out of its edge and a cut tip; a tail plume with a broad head
PANE = [(0.0, 0.2, 0.2), (0.12, 0.42, 0.42), (0.3, 0.66, 0.74), (0.46, 0.84, 0.98), (0.485, 0.84, 0.84), (0.64, 1.0, 1.1), (0.76, 0.98, 1.02), (0.785, 0.84, 1.02), (0.88, 0.62, 0.86), (0.93, 0.4, 0.42), (1.0, 0.04, 0.04)]
PLUME = [(0.0, 0.2, 0.2), (0.1, 0.36, 0.36), (0.44, 0.5, 0.62), (0.465, 0.5, 0.48), (0.6, 0.56, 0.62), (0.7, 0.86, 0.94), (0.79, 1.08, 1.14), (0.87, 0.94, 0.96), (0.9, 0.7, 0.86), (0.95, 0.4, 0.44), (1.0, 0.03, 0.03)]


@pair("SaturnWings", tier=8, style="phoenix", tune=dict(Step=0.8), tint=(44, 30, 130), glow=(96, 214, 232))
def frost(K, W):
    A = K.wing("A", (0.42, 0.12, 0.2), spread=(-19, 4, 0), tuck=(12, 43, -18), gain=0.88)
    K.bone("Arm", A, "Arm", (42, 31, 20), 1.4)
    K.bone("Fore", "Arm", "Elbow", (62, 78, 94), 1.9)
    K.bone("Hand", "Fore", "Wrist", (30, -28, -86), 0.4)
    J, E = K.by["Fore"]["Tail"], K.by["Arm"]["Tail"]
    spec = [((78, 62), 3.95, 0.72), ((52, 36), 4.7, 0.79), ((26, 10), 5.15, 0.82), ((2, -14), 5.0, 0.79), ((-19, -30, -24), 7.3, 0.74), ((-39, -48, -40), 6.6, 0.72), ((-59, -66, -56), 5.8, 0.67)]
    F, TOP = [], 0.14 + 0.105 * 6

    def rooted(p, d):
        """the blades grow out of one place in the wrist and take their own depth on the way"""
        return [q + Vector((0, 0, (0.42 - d) * (1 - smooth(0, 0.2, t)))) for t in [k / 12 for k in range(13)] for q in [at(p, t)]]
    for i, (sp, L, w) in enumerate(spec):
        n, long, d = len(sp), len(sp) == 3, 0.14 + 0.105 * i
        tk = [-80 - 1.2 * i - 4 * k for k in range(n)]
        share = (0.36, 0.34, 0.3) if long else (0.54, 0.46)
        flat = K.finger(f"B{i}", "Hand", [(s, (s + t) / 2, t) for s, t in zip(sp, tk)], [L * k for k in share], i / 6, at_=J, d=d, soft=1.35 if long else 1.0)
        p = rooted(flat, d)
        if long:                                    # tucked, a tail blade slides in under the violet ones: as long as it is, it would stand in the ground
            K.by[f"B{i}_2"]["Slide"] = [0, -1.8, 0]
        prof = [(t, l * w, r * w) for t, l, r in (PLUME if long else PANE)]
        F.append(flat)
        W.chain(f"B{i}")

        def col(t, rim, side, k, i=i):
            """dark at the root, white with frost at the edge; the front half has the violet of thick ice, and every facet its own shade"""
            q = min(1, max(0, t * 0.8 + 0.2 * smooth(0.84, 1, t) + (0.4 * smooth(0.1, 0.45, t) if rim else 0) + 0.22 * (hsh(k, side, i) - 0.5)))
            a = along(ICE, q)
            return a if rim or side < 0 else tuple(mixc(x, y, 0.45) for x, y in zip(a, along(LILAC, q * 0.42)))
        blade(W, p, prof, col, 0.13, 0.045, 0.84, 0.08)
        f = lambda t, x: on(p, prof, t, x, 1, 0.13, 0.045, 0.08) + Vector((0, 0, 0.012))                                                  # noqa: E731,B023
        if long:                                    # the cold light: it runs down the shaft into a drop in the plume's head
            W.tube(0, [f(t, 0.08) for t in (0.22, 0.44, 0.56, 0.67)], lambda t: 0.032 + 0.034 * t, WHITE, 0.03, BOX, sm=False, cls=True)
            c, u = f(0.785, 0.08), (at(p, 0.84) - at(p, 0.74)).normalized()
            nn = Vector((-u.y, u.x, 0))
            ring = lambda k, z: [c + (nn * x + u * y) * k * w + Vector((0, 0, z)) for x, y in ((0, -1.35), (0.5, -0.35), (0.56, 0.22), (0.3, 0.62), (0, 0.74), (-0.3, 0.62), (-0.56, 0.22), (-0.5, -0.35))]     # noqa: E731,B023
            loft(W, 0, [ring(0.8, -0.09), ring(0.98, 0.0), ring(0.8, 0.05)], DEEP, ramp=True)
            loft(W, 0, [ring(0.6, 0.02), ring(0.6, 0.06), ring(0.3, 0.09)], WHITE, cls=True)
        else:                                       # the ridge of the pane, white with frost
            W.tube(0, [f(t, 0.08) for t in (0.3, 0.48, 0.66, 0.82, 0.96)], lambda t: 0.012 + 0.05 * sin(pi * min(1, t * 1.1)), FROST, 0.028, [(-1, 0), (0, 1), (1, 0)], sm=False, ramp=True)
    for i in range(6):                              # the depth between the blades: a dark blue skin behind them, from root to a little over the half
        between(W, K, F[i], F[i + 1], f"B{i}", f"B{i + 1}", 0.88 if i < 3 else 0.56, lambda u, v: mixc((10, 8, 58), (20, 36, 138), u))
    # shorter blades over the roots, dark violet with a pale edge: each goes with the blade below it
    for k, (i, L, w) in enumerate(((1, 2.4, 0.48), (2, 3.0, 0.55), (3, 2.7, 0.53), (4, 2.3, 0.5), (6, 1.8, 0.43))):
        b = K.by[f"B{i}_1"]
        u = (b["Tail"] - b["Head"]).normalized()
        p = [Vector((*(J + u * L * q).xy, 0.46 + (TOP + 0.1 + 0.07 * k - 0.46) * smooth(0, 0.35, q))) for q in (0, 0.12, 0.24, 0.36, 0.6, 0.8, 1)]
        W.stiff(b["Name"])
        blade(W, p, [(t, l * w, r * w) for t, l, r in PANE[::2]], lambda t, rim, side, r: along(LILAC, min(1, 0.44 * t + (0.5 * smooth(0.15, 0.6, t) if rim else 0) - 0.1 * (side > 0))), 0.11, 0.03, 0.82, 0.08)
    # the arm: a frosted bone with plates of ice along its front edge; a crest of cut crystals on the wrist
    s = K.wings[0]["At"]
    e, j = E + Vector((0, 0, -0.34)), J + Vector((0, 0, -0.14))
    arm, fore = [s, s.lerp(e, 0.5) + Vector((0, -0.1, 0)), e], [e, e.lerp(j, 0.5) + Vector((0.1, 0, -0.06)), j]
    for name, path, r0, r1, m in (("Arm", arm, 0.42, 0.33, 2), ("Fore", fore, 0.35, 0.29, 3)):
        W.stiff(name)
        W.tube(0, [at(path, q / 4) for q in range(5)], lambda t: r0 + (r1 - r0) * t - 0.05 * sin(pi * t), FROST, lambda t: 0.9 * (r0 + (r1 - r0) * t), HALF, sm=False, ramp=True)     # noqa: B023
        u = (path[-1] - path[0]).normalized()
        o = Vector((-u.y, u.x, 0))
        for k in range(m):
            c = at(path, (k + 0.35) / m) + o * 0.1
            q = [c - u * 0.3 + Vector((0, 0, 0.16)), c + u * 0.25 + o * 0.14 + Vector((0, 0, 0.26)), c + u * 0.85 + o * 0.34 + Vector((0, 0, 0.2))]
            blade(W, q, [(0, 0.16, 0.2), (0.4, 0.3, 0.36), (0.75, 0.24, 0.2), (1, 0.05, 0.05)], lambda t, rim, side, r, k=k: along(SNOW if k % 2 else ICE, min(1, 0.2 + 0.45 * t + (0.4 if rim else 0))), 0.12, 0.05, 0.76, 0.0, False)
    W.stiff("Fore")
    u = (J - E).normalized()
    o = Vector((-u.y, u.x, 0))
    lathe(W, 0, (J.x, J.y, 0), [(0.22, -0.36), (0.38, -0.2), (0.45, 0.16), (0.36, 0.56), (0.2, 0.74)], DEEP, 7, sm=False, ramp=True)
    for a, L, r, z in ((6, 0.85, 0.32, 0.22), (46, 0.6, 0.28, 0.4), (-32, 0.5, 0.25, 0.1)):
        q = u * cos(rad(a)) + o * sin(rad(a))
        W.gem(0, J + q * 0.1 + Vector((0, 0, z)), J + q * (0.3 + L) + Vector((0, 0, z)), r, SNOW[1][1] if a > 10 else SNOW[2][1], 6, 0.2, 0.72, 0.8, 0.3, 0.8, sm=False, ramp=True)
    W.gem(0, J - u * 0.34 + Vector((0, 0, 0.7)), J + u * 0.3 + Vector((0, 0, 0.7)), 0.2, WHITE, 6, 0.4, 0.62, 1.0, 0.3, 0.8, sm=False, cls=True)
    return ice_plate(s)


def between(W, K, a, b, na, nb, reach, col, deep=0.15, nu=3, nv=3):
    """a skin behind two neighbouring blades with the paths a and b on the chains na and nb: from their roots out to the share `reach` of each, cut in"""
    sa, sb = ([q for q in K.list if q["Name"].rsplit("_", 1)[0] == n] for n in (na, nb))
    q_ = lambda u, v: 0.03 + (reach - 0.03) * u * (1 - 0.22 * sin(pi * v))                 # noqa: E731
    skin(W, lambda u, v: at(a, q_(u, v)).lerp(at(b, q_(u, v)), v) - Vector((0, 0, deep)),
         lambda u, v: mix((1 - v, along_chain(sa, at(a, q_(u, v)))), (v, along_chain(sb, at(b, q_(u, v))))), nu, nv, 0.03, col)


def ice_plate(S):
    """a shield of ice on his back, a boss over each shoulder's root"""
    g = Geo()
    for s in (0, 1, -1):
        W = Wing("Mount", lambda q, k=s or 1: Vector((q[0] * k, q[2], q[1])), {}, (44, 30, 130))
        if s:
            lathe(W, g, (S.x, S.y, 0), [(0.38, -0.22), (0.47, -0.1), (0.47, 0.14), (0.3, 0.26)], FROST, 7, sm=False, ramp=True)
        else:
            ring = lambda k, d: [(0.7 * k * x, -0.36 + 1.0 * k * z, d) for x, z in ((0, 0.7), (0.8, 0.66), (1, 0.0), (0.5, -0.75), (0, -1.2), (-0.5, -0.75), (-1, 0.0), (-0.8, 0.66))]     # noqa: E731
            loft(W, g, [ring(1.0, -0.2), ring(1.0, 0.02), ring(0.62, 0.22)], DEEP, ramp=True)
    return g


if __name__ == "__main__":
    fw.build("SaturnWings")
