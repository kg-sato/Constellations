"""Thunderbolt (tier 3) on the folding skeleton of fold_wings.py: four swept-back blades a side round one hub, their trailing edges stepped like
a bolt, a dark skin between their roots only. It folds like a hand fan and flies like a falcon. How to build and look: docs/WING_RIG.md.
VW_OUT_ROOT=qa/tmp/wings/ThunderWings python tools/art/turn.py tools/art/fold_thunder.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fold_wings as fw  # noqa: E402
from fold_wings import *  # noqa: E402,F403
from fold_wings import pair, mix, along_chain, mixc, smooth, at, lathe, Geo, vw  # noqa: E402
from wild_wings import loft, lit, Wing  # noqa: E402

fw.PAIRS.clear()


def along(stops, t):
    """the pair of colours (in the shade, in the light) a share t along [(share, (shade, light))]"""
    for (a, p), (b, q) in zip(stops, stops[1:]):
        if t <= b:
            k = smooth(a, b, t)
            return mixc(p[0], q[0], k), mixc(p[1], q[1], k)
    return stops[-1][1]


def width(prof, t):
    """how far a blade reaches at the share t: (on the front side, on the trailing side)"""
    for (a, *p), (b, *q) in zip(prof, prof[1:]):
        if t <= b:
            k = (t - a) / max(b - a, 1e-6)
            return [x + (y - x) * k for x, y in zip(p, q)]
    return prof[-1][1:]


def on(path, prof, t, x, k=0, crest=0.12, th=0.05, keel=0.0, valley=True):
    """a point of a blade: share t along it, x = 1 its front edge, -1 its trailing one; k = 0 in the middle of its thickness, 1 on its face, -1 on its back"""
    path = [v3(p) for p in path]
    q, (l, r) = at(path, min(t + 0.03, 1)) - at(path, max(t - 0.03, 0)), width(prof, t)
    fat = min(1, (l + r) / 0.5)                                                            # a narrow end is thin as well
    mid = 1 - abs(x - keel) / (1 + abs(keel))
    up, h = crest * fat * mid, k * th * fat * (1 + 0.3 * (mid > 0.99))
    return at(path, t) + Vector((-q.y, q.x, 0)).normalized() * (x * (l if x > 0 else r)) + Vector((0, 0, (up if k >= 0 or valley else -up) + h))


def blade(W, path, prof, col, crest=0.12, th=0.05, bev=0.8, keel=0.0, valley=True):
    """a broad blade along `path`: a roof with a ridge, a bevel all round. prof = [(share, studs on the front side, on the trailing side)], one row a ring;
    crest = how high the ridge stands over the edges, th = half its thickness, keel = the ridge out of the middle (-1 .. 1). valley: hollow behind, so
    that blades lying on each other nest. col(share, on the bevel?, 1 = the front half, -1 = the trailing one, which ring) -> (shade, light)"""
    sec = ((1, 0), (bev, 1), (keel, 1), (-bev, 1), (-1, 0), (-bev, -1), (keel, -1), (bev, -1))
    vs = [on(path, prof, row[0], x, k, crest, th, keel, valley) for row in prof for x, k in sec]
    n, m = len(sec), len(prof)
    fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]
    fs += [tuple(reversed(range(n))), tuple(range(len(vs) - n, len(vs)))]
    g = W.geo("Body", False)
    k0, b = len(g.f), len(g.v)
    W.put(0, vs, fs, (WHITE, WHITE), ramp=True)
    for k in range(len(fs)):
        rim, side = k >= n * (m - 1) or k % n in (0, 3, 4, 7), 1 if k % n in (0, 1, 6, 7) else -1
        g.c[k0 + k] = [mixc(*col(prof[(v - b) // n][0], rim, side, k // n), lit(g.n[k0 + k][0])) for v in g.f[k0 + k]]


# ------------------------------------------------------------------------------------------------ T3
STORM = [(0.0, ((12, 10, 48), (36, 36, 116))), (0.34, ((14, 22, 104), (34, 62, 206))), (0.66, ((10, 62, 188), (28, 128, 255))), (0.88, ((30, 150, 236), (108, 214, 255))), (1.0, ((130, 226, 250), (226, 250, 255)))]
IRON = ((16, 16, 44), (84, 92, 160))
STEEL = ((60, 74, 150), (170, 196, 250))


def storm_plate(S):
    """an iron shield on his back, a boss over each shoulder's root"""
    g = Geo()
    for s in (0, 1, -1):
        W = Wing("Mount", lambda q, k=s or 1: Vector((q[0] * k, q[2], q[1])), {}, (28, 25, 68))
        if s:
            lathe(W, g, (S.x, S.y, 0), [(0.36, -0.22), (0.46, -0.1), (0.46, 0.14), (0.3, 0.26)], IRON, 6, sm=False, ramp=True)
        else:
            ring = lambda k, d: [(0.72 * k * x, -0.34 + 0.95 * k * z, d) for x, z in ((0, 0.8), (0.9, 0.62), (1, -0.1), (0.45, -0.7), (0, -1.15), (-0.45, -0.7), (-1, -0.1), (-0.9, 0.62))]     # noqa: E731
            loft(W, g, [ring(1.0, -0.2), ring(1.0, 0.02), ring(0.66, 0.2)], IRON, ramp=True)
    return g


@pair("ThunderWings", tier=3, style="falcon", tune=dict(Step=0.8), tint=(28, 25, 68), glow=(255, 204, 56))
def thunder(K, W):
    A = K.wing("A", (0.42, 0.12, 0.2), spread=(-11, 4, 0), tuck=(16, 60, -23))
    K.bone("Arm", A, "Arm", (54, 57, 60), 2.3)
    J = K.by["Arm"]["Tail"]
    spec = [((36, 20, -2), (-79, -84, -88), (2.0, 1.75, 1.3), 0.94), ((8, -9, -30), (-81, -85, -88), (1.9, 1.65, 1.25), 0.96),
            ((-22, -39, -60), (-82, -86, -89), (1.65, 1.45, 1.15), 0.88), ((-54, -70, -88), (-83, -87, -90), (1.3, 1.15, 0.9), 0.72)]
    F = []

    def steel(t, rim, side, i):
        """night blue at the root, electric at the tip; the front half is the dark one, the bevel the bright one"""
        a, b = along(STORM, min(1, t * 0.98 + (0.26 if rim else 0) + (0.0 if side > 0 else 0.06)))
        return (mixc(a, (14, 12, 62), 0.4), mixc(b, (40, 44, 150), 0.4)) if side > 0 and not rim else (a, b)
    for i, (sp, tk, ln, w) in enumerate(spec):
        d = -0.14 + 0.13 * i
        p = K.finger(f"F{i}", "Arm", [(s, (s + t) / 2, t) for s, t in zip(sp, tk)], ln, i / 3, at_=J, d=d, soft=(0.8, 0.9, 1, 1.1)[i])
        p = [q + Vector((0, 0, (0.05 - d) * (1 - smooth(0, 0.2, t)))) for t in [k / 12 for k in range(13)] for q in [at(p, t)]]      # all grow out of one place
        # the front edge is one clean sweep, the trailing one jumps back twice, like a bolt
        prof = [(0.0, 0.14 * w, 0.16 * w), (0.18, 0.5 * w, 0.66 * w), (0.4, 0.66 * w, 1.5 * w), (0.435, 0.66 * w, 0.5 * w), (0.68, 0.54 * w, 1.12 * w), (0.71, 0.52 * w, 0.3 * w), (0.88, 0.28 * w, 0.4 * w), (1.0, 0.02, 0.02)]
        F.append(p)
        W.chain(f"F{i}")
        blade(W, p, prof, steel, keel=0.1)
        # the light: one calm line on the smooth front edge. Never on the stepped one, there it would be a drawn bolt (the owner: "just thunderbolt THEMED not actual thunder")
        W.tube(0, [on(p, prof, t, 1) for t in (0.6, 0.72, 0.86, 0.985)], lambda t: 0.01 + 0.028 * sin(pi * min(1, 0.2 + 0.8 * t)), WHITE, 0.04, BOX, sm=False, cls=True)
        ridge = lambda t: at(p, t) + Vector((0, 0, 0.16 * min(1, (1.2 - t) * 2)))               # noqa: E731,B023
        W.tube(0, [ridge(t) for t in (0.1, 0.3, 0.5, 0.7, 0.86)], lambda t: 0.1 - 0.075 * t, IRON, lambda t: 0.09 - 0.05 * t, [(-1, 0), (0, -1), (1, 0), (0, 1)], sm=False, ramp=True)     # its bone, near black
        W.stiff(f"F{i}_1")                          # an iron sheath round its root
        blade(W, [at(p, 0.02) + Vector((0, 0, 0.07)), at(p, 0.13) + Vector((0, 0, 0.1)), at(p, 0.3) + Vector((0, 0, 0.07))],
              [(0, 0.2 * w, 0.2 * w), (0.55, 0.42 * w, 0.52 * w), (1, 0.02, 0.04)], lambda t, rim, side, i: STEEL if rim else IRON, 0.1, 0.06, 0.74, 0.1)
    for i in range(3):                              # the skin between two roots, torn in one step
        a, b = F[i], F[i + 1]
        sa, sb = ([q for q in K.list if q["Name"].startswith(f"F{k}_")] for k in (i, i + 1))
        k = sum(spec[i][2]) / sum(spec[i + 1][2]) * 0.86
        cut = lambda v: 0.5 - 0.16 * sin(pi * v) - (0.1 if 0.4 < v < 0.7 else 0)            # noqa: E731

        def fn(u, v, a=a, b=b, k=k):
            q = 0.04 + 0.96 * u * cut(v)
            return at(a, q).lerp(at(b, q * k), v) + Vector((0, 0, 0.02 - 0.1 * sin(pi * v) * u))

        def tie(u, v, a=a, b=b, sa=sa, sb=sb, k=k):
            q = 0.04 + 0.96 * u * cut(v)
            return mix((1 - v, along_chain(sa, at(a, q))), (v, along_chain(sb, at(b, q * k))))
        skin(W, fn, tie, 3, 4, 0.05, lambda u, v: mixc((20, 18, 58), (58, 44, 168), u))
    CUT = [(-1, 0), (-0.55, -0.9), (0.55, -0.9), (1, 0), (0.55, 0.9), (-0.55, 0.9)]
    s = K.wings[0]["At"]
    W.stiff("Arm")
    u = (J - s).normalized()
    n = Vector((-u.y, u.x, 0))
    W.tube(0, [s, s.lerp(J, 0.5) + n * 0.12 + Vector((0, 0, 0.1)), J + Vector((0, 0, 0.12))], lambda t: 0.34 + 0.04 * t, IRON, 0.28, CUT, sm=False, ramp=True)
    lathe(W, 0, (J.x, J.y, 0), [(0.2, -0.24), (0.32, -0.16), (0.34, 0.2), (0.24, 0.36)], IRON, 6, sm=False, ramp=True)
    # the wrist's guard: one swept shell of iron over the hub, its point high when the wings are tucked
    q = [J - u * 0.62 - n * 0.1, J - u * 0.1 + n * 0.02, J + u * 0.45 + n * 0.16, J + u * 1.08 + n * 0.06]
    blade(W, [Vector((p.x, p.y, 0.3)) for p in q], [(0, 0.2, 0.2), (0.16, 0.46, 0.46), (0.42, 0.56, 0.52), (0.68, 0.34, 0.3), (1, 0.03, 0.03)], lambda t, rim, side, i: STEEL if rim else IRON, 0.2, 0.1, 0.8, 0.12, False)
    return storm_plate(s)


def skin(W, fn, tie, nu, nv, th, col, **kw):
    """W.sheet with a tie for each of its corners"""
    ws, m = [tie(i / nu, j / nv) for i in range(nu + 1) for j in range(nv + 1)], nv + 1
    rim = [i * m for i in range(nu + 1)] + [nu * m + j for j in range(1, m)] + [i * m + nv for i in range(nu - 1, -1, -1)] + list(range(nv - 1, 0, -1))
    W.sheet(0, fn, nu, nv, th, col, tie=ws + ws + [ws[i] for i in rim] * 2, **kw)


if __name__ == "__main__":
    fw.build("ThunderWings")
