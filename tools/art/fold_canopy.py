"""World Tree (tier 14) on the folding skeleton: the forest's elder dragon, wood first. A massive arm of ironwood with bark plates, knots and an antler on the
wrist; four thick forked boughs are its fingers. The skins between them are single giant leaves with a toothed, torn hem: almost black at the wood, emerald,
gold-green at the edge. Sap light runs out of the wrist into the cracks of the bark and the veins. Tucked, every leaf shuts along its middle rib.
python tools/art/turn.py tools/art/fold_canopy.py CanopyWings        (docs/WING_RIG.md; always with VW_OUT_ROOT)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fold_firstlight import *  # noqa: E402,F403
from fold_firstlight import fw, pair, links, grade, shut, v3, pane, streak, horn, heart, back_plate, along_chain, at, bez, smooth, mixc, lathe, ww, hsh, DIAMOND  # noqa: E402

fw.PAIRS.clear()
WOOD = ((28, 15, 18), (118, 76, 54))                # the wood, the bark plates on it, the grooves between them, worn tips
PLATE = ((46, 27, 26), (166, 114, 80))
GROOVE = ((14, 7, 11), (58, 35, 30))
WORN = ((150, 84, 26), (255, 216, 116))
MOSS = ((16, 54, 32), (84, 148, 62))
YOUNG = ((4, 70, 46), (126, 190, 70))
LEAF = [(0.0, (3, 16, 20)), (0.3, (2, 36, 34)), (0.56, (2, 104, 62)), (0.78, (52, 156, 58)), (0.92, (190, 196, 66)), (1.0, (255, 216, 84))]


def turned(v, a):
    c, s = cos(rad(a)), sin(rad(a))
    return Vector((v.x * c - v.y * s, v.x * s + v.y * c, v.z))


def ring(path, t):
    """a point of a limb, the way it runs there, and the two directions across it (in the plane, toward the camera)"""
    u = (at(path, min(t + 0.04, 1)) - at(path, max(t - 0.04, 0))).normalized()
    x = Vector((-u.y, u.x, 0)).normalized()
    return at(path, t), u, x, x.cross(u) * -1


def bough(W, path, r, n, seed, sec=8, knots=(), tip=False):
    """gnarled wood: ridges and grooves that wind round it, thicker where a knot sits; tip: worn golden at its end"""
    vs, cs = [], []
    for i in range(n + 1):
        t = i / n
        p, u, x, y = ring(path, t)
        k = r(t) * (0.9 + 0.22 * hsh(i, seed, 3)) * (1 + sum(0.4 * max(0, 1 - abs(t - q) * n / 1.5) for q in knots))
        for j in range(sec):
            a = 2 * pi * j / sec + 0.3 * t * n / 3
            vs.append(p + (x * cos(a) + y * sin(a)) * k * (0.8 if j % 2 else 1.08))
            cs.append(WORN if tip and i == n else GROOVE if j % 2 else WOOD)
    fs = [(i * sec + j, i * sec + (j + 1) % sec, (i + 1) * sec + (j + 1) % sec, (i + 1) * sec + j) for i in range(n) for j in range(sec)] + [tuple(range(sec))[::-1], tuple(range(n * sec, (n + 1) * sec))]
    W.put(0, vs, fs, cs, ramp=True)


def bark(W, path, r, spots, seed):
    """plates of bark that stand off the wood: spots = (share of the way, where round the limb in degrees: 90 = the camera's side, -90 = his side)"""
    for i, (t, a) in enumerate(spots):
        p, u, x, y = ring(path, t)
        a = rad(a)
        out, along = x * cos(a) + y * sin(a), y * cos(a) - x * sin(a)
        L, w = 0.44 + 0.2 * hsh(i, seed, 1), 0.27 + 0.09 * hsh(i, seed, 2)
        o = p + out * r(t) * 0.98
        W.tube(0, [o - u * L, o - u * L * 0.55, o + u * L * 0.5, o + u * L * 1.05 + out * 0.07], lambda q: w * grade([(0, 0.35), (0.22, 1), (0.75, 0.9), (1, 0.12)], q), lambda q, s: PLATE if 0.1 < q < 0.9 else WOOD,
               lambda q: grade([(0, 0.05), (0.22, 0.14), (0.75, 0.15), (1, 0.03)], q), ww.BAND, sm=False, ramp=True, frame=lambda i, t, along=along, out=out: (along, out))


def sprig(W, o, t, n, size, seed, spread_=48, up=0.16):
    """a tuft of small leaves that grows out of the wood at o along t"""
    for i in range(n):
        a = spread_ * (2 * (i + 0.5) / n - 1) + 10 * (hsh(i, seed, 5) - 0.5)
        d, L = turned(t, a), size * (0.8 + 0.4 * hsh(i, seed, 6))
        path = [o, o + d * L * 0.42 + Vector((0, 0, up)), o + d * L + Vector((0, 0, up * 0.4))]
        W.tube(0, path, lambda q: L * grade([(0, 0.07), (0.42, 0.25), (1, 0.01)], q), lambda q, s: (mixc((2, 50, 40), YOUNG[0], q), mixc((20, 124, 62), (232, 216, 96), q ** 1.6)), lambda q: 0.07 * (1 - 0.7 * q), DIAMOND, sm=False, ramp=True)


@pair("CanopyWings", tier=14, style="dragon", tune=dict(Hz=0.92, Act=dict(Shake=0.7)), tint=(2, 40, 50), glow=(206, 240, 84))
def canopy(K, W):
    A = K.wing("A", (0.42, 0.15, 0.2), spread=(-18, 6, 0), tuck=(6, 42, -26))
    K.bone("Arm", A, "Arm", (34, 8, -12), 1.7)
    K.bone("Fore", "Arm", "Elbow", (54, 78, 100), 2.9)
    K.bone("Hand", "Fore", "Wrist", (8, -38, -86), 0.5)
    S, E, J = K.wings[0]["At"], K.by["Fore"]["Head"], K.by["Fore"]["Tail"]
    f = [K.finger("F1", "Hand", [(32, -18, -76), (18, -30, -83), (0, -46, -92)], (2.6, 2.2, 1.8), 0.0, at_=J, d=0.12),
         K.finger("F2", "Hand", [(2, -36, -82), (-9, -46, -88), (-24, -58, -95)], (2.5, 2.1, 1.7), 0.33, at_=J, d=0.08),
         K.finger("F3", "Hand", [(-28, -54, -88), (-38, -62, -92), (-52, -72, -92)], (2.3, 1.9, 1.5), 0.67, at_=J, d=0.04),
         K.finger("F4", "Hand", [(-58, -73, -89), (-68, -79, -90), (-80, -87, -92)], (2.1, 1.7, 1.3), 1.0, at_=J, d=0.0),
         K.finger("F5", "Fore", [(-72, -82, -90), (-86, -90, -94)], (1.5, 1.3), 1.0, at_=0.0, d=0.18),
         K.finger("Hem", A, [(-78, -86, -90), (-92, -92, -90)], (1.25, 1.2), 1.0, ch="Hem", d=0.16)]
    shut(K, "F1", 0, 0.35, 0.45)
    shut(K, "F2", 0, 0.2, 0.3)
    for n in ("F4_3", "F5_2"):                    # the driver keeps the roots off the grass too, not only the boughs
        K.by[n]["Len"] += 0.35
    names = ["F1", "F2", "F3", "F4", "F5", "Hem"]
    F = [links(K, n) for n in names]
    for i in (1, 2, 3):
        K.web(f"Web{i}", "Hand", f"F{i}_1", f"F{i + 1}_1", slide=(0, 0, 0.12))
    W.lift = 0.14                                   # so that the dark green stays dark in the light

    # the skins: each one a giant leaf, its point between two boughs, teeth and one tear in its hem
    def hem(v, n, seed, depth):
        j = round(v * n)
        return 1 - depth + (depth + 0.06) * sin(pi * v) ** 0.75 + (0 if j in (0, n) else 0.05 if j % 2 else -0.05) - (0.17 if j == (3, 7, 3, 5, 3)[seed] else 0)
    for i, (nu, nv, depth) in enumerate(((7, 10, 0.3), (7, 10, 0.28), (7, 10, 0.26), (6, 8, 0.2), (5, 6, 0.16))):
        web, root = f"Web{i + 1}" if i < 3 else None, (None, None, None, "Fore", "Arm")[i]
        cut = lambda v, n=nv, s=i, d=depth: hem(v, n, s, d)                                    # noqa: E731
        fn, tie = pane(W, f[i], f[i + 1], F[i], F[i + 1], cut, lambda q, u, v: grade(LEAF, u ** 1.1 * (0.6 + 0.4 * sin(pi * v))), nu, nv, web, sag=0.34 if i < 3 else 0.2, th=0.09, root=root)
        streak(W, fn, tie, [(u, 0.5) for u in (0.04, 0.3, 0.6, 0.9)], lambda q: 0.075 * (1 - 0.8 * q) * (1 if i < 3 else 0.7), th=0.075)
        for u in (0.22, 0.46) if i < 4 else (0.3,):
            for s in (1, -1):
                streak(W, fn, tie, [(u, 0.5), (u + 0.14, 0.5 + 0.17 * s), (u + 0.3, 0.5 + 0.3 * s)], lambda q: 0.042 * (1 - 0.75 * q), th=0.065)
        if i > 1:                                   # roots and vines hang from the lower hem
            for v in ((0.62,), (0.36, 0.74), (0.3, 0.7))[i - 2]:
                p, w = v3(fn(0.94, v)), tie(1.0, v)
                W.bind = lambda q, w=w: w
                L = (0.8, 0.6, 0.4)[i - 2] + (0.5, 0.5, 0.3)[i - 2] * hsh(i, int(v * 10), 2)
                W.tube(0, [p, p + Vector((0.07, -0.35 * L, 0.05)), p + Vector((-0.06, -0.72 * L, 0)), p + Vector((0.05, -L, 0.03))], lambda q: 0.075 * (1 - 0.75 * q), PLATE, sec=4, sm=False, ramp=True)
                if v > 0.5:
                    sprig(W, p + Vector((-0.02, -0.6 * L, 0)), Vector((0.5, -0.86, 0)), 1, 0.6, i, 40, 0.05)
    # the fingers: thick boughs that fork, light in a crack along each
    for i, (r, n) in enumerate(((0.36, 9), (0.33, 8), (0.31, 8), (0.29, 7), (0.24, 5))):
        W.chain(names[i])
        path = [p + Vector((0, 0, 0.05)) for p in f[i]]
        bough(W, path, lambda t: r * (1 - 0.68 * t), n, 3 + i, 6, (0.36, 0.7), True)
        if i > 3:
            continue
        W.tube(0, [ring(path, 0.05 + 0.5 * k / 4)[0] + Vector((0, 0.05 * (-1) ** k, 0)) for k in range(5)], lambda t: 0.05 * (1 - 0.7 * t), WHITE, lambda t: 0.02 + r * 1.06 * (1 - 0.34 * t), ww.BOX, sm=False, cls=True)
        for t, a, L, k in ((0.5, 40, 1.6, 0.6), (0.76, -36, 1.3, 0.46)):                    # its forks
            p, u, _, _ = ring(path, t)
            W.bind = lambda q, w=along_chain(F[i], p, 0.0): w
            horn(W, p, turned(u, a), L, r * k, lambda q, _: WORN if q > 0.8 else WOOD, 1 if a > 0 else -1, 0.24, 5, ramp=True)
        W.stiff(F[i][-1]["Name"])
        e, u, _, _ = ring(path, 0.9)
        sprig(W, e, u, 2, 0.8, i, 66, 0.16)
    # the arm
    for name, a, b, r0, r1, n, d, knots, spots in (
            ("Arm", S, E, 0.62, 0.58, 5, 0.2, (0.5,), ((0.22, 60), (0.56, 118), (0.62, 20), (0.5, -70))),
            ("Fore", E, J, 0.58, 0.46, 9, 0.16, (0.3, 0.66), ((0.14, 124), (0.26, 50), (0.45, 96), (0.6, 24), (0.7, 140), (0.84, 70), (0.3, -60), (0.55, -110), (0.78, -70)))):
        W.stiff(name)
        path = [a + Vector((0, 0, d)), b + Vector((0, 0, 0.16))]
        r = lambda t, r0=r0, r1=r1: (r0 + (r1 - r0) * t) * (1 if name == "Fore" else 0.72 + 0.28 * smooth(0.1, 0.5, t))                                         # noqa: E731
        bough(W, path, r, n, n, 8, knots)
        bark(W, path, r, spots, n)
        x = ring(path, 0.5)[2]
        for off, lo, hi in ((0.02, 0.04, 0.96), (0.3, 0.42, 0.98)) if name == "Fore" else ((0.05, 0.3, 0.98),):            # sap in the cracks, wider toward the wrist
            W.tube(0, [at(path, lo + (hi - lo) * k / 5) + x * (off + 0.07 * (-1) ** k) for k in range(6)], lambda t: 0.03 + 0.035 * t, WHITE, lambda t: r(t) * (1.12 if off < 0.2 else 0.98), ww.BOX, sm=False, cls=True)
    for p, name, r in ((J + Vector((0, 0, 0.04)), "Fore", 0.6), (E + Vector((0, 0, 0.16)), "Arm", 0.52)):       # knots like fists, the light of the sap in them
        W.stiff(name)
        lathe(W, 0, tuple(p), [(r * 0.7, -0.5), (r * 1.18, -0.16), (r * 1.2, 0.3), (r * 0.86, 0.56)], WOOD, 7, sm=False, ramp=True)
        W.ball(0, (p.x, p.y, p.z + 0.62), r * 0.62, WHITE, (1, 1, 0.62), 3, 6, sm=False, cls=True)
    # one antler on the wrist, a thorn on the elbow, moss and tufts
    W.stiff("Fore")
    u = turned((J - E).normalized(), -10)
    o, worn = J + Vector((0, 0, 0.14)), lambda q, _: WORN if q > 0.72 else WOOD               # noqa: E731
    beam = bez(o - u * 0.2, o + u * 1.0, o + u * 1.7 + turned(u, -90) * 0.25, o + u * 2.2 + turned(u, -90) * 1.05, 6)
    W.tube(0, beam, lambda t: 0.4 * (1 - 0.9 * t ** 1.2) + 0.01, worn, None, 6, sm=False, ramp=True)
    for t, a, L, r in ((0.3, 34, 0.95, 0.2), (0.52, -52, 1.05, 0.2), (0.74, 40, 0.8, 0.14)):
        p, v, _, _ = ring(beam, t)
        horn(W, p, turned(v, a), L, r, worn, 1 if a < 0 else -1, 0.3, 5, ramp=True)
    horn(W, E + Vector((0, 0, 0.14)), (Vector((0.6, 0, 0)) - (J - E).normalized()).normalized(), 1.1, 0.34, worn, -1, ramp=True)
    sprig(W, J + turned(u, -100) * 0.4 + Vector((0, 0, 0.3)), turned(u, -112), 3, 1.15, 7, 56)
    W.stiff("Arm")
    sprig(W, E + Vector((0.28, -0.2, 0.36)), Vector((0.75, -0.66, 0)), 3, 1.05, 9, 56)
    for q, a, b, name, w in ((0.36, S, E, "Arm", 0.34), (0.42, E, J, "Fore", 0.3)):
        W.stiff(name)
        p, u = a.lerp(b, q) + Vector((0, 0, 0.2)), (b - a).normalized()
        p = p + Vector((-u.y, u.x, 0)) * 0.42 + Vector((0, 0, 0.36))
        W.tube(0, [p - u * 0.46, p - u * 0.2, p + u * 0.24, p + u * 0.5], lambda k: w * (0.4 + 0.6 * sin(pi * min(1, k * 0.9 + 0.1))), MOSS, 0.14, ww.BAND, sm=False, ramp=True)
    heart(W, 0.55, (0.3, -0.2, -0.95), 0.24, 0.56)
    return back_plate([S], WOOD, PLATE, (190, 230, 90), 0.46)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for tid in [a for a in argv if a in fw.PAIRS] or list(fw.PAIRS):
        fw.build(tid)
