"""Astral Glass Wings (tier 12) on the folding skeleton of fold_wings.py: a stained-glass butterfly, two large pointed lobes a side, panes of cut glass in
dark leads with a line of rose gold on them, a star of light on every crossing and a small rose window on each wrist. Every lead is a hinge: the upper
lobe shuts along its leads, the lower one lays itself behind it.
python tools/art/turn.py tools/art/fold_astral.py AstralWings      (docs/WING_RIG.md; set VW_OUT_ROOT to a scratch folder)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fold_prism import *  # noqa: E402,F403
from fold_prism import fw, Fan, back_plate, cut_out, pair, mixc, smooth, at, lathe, v3, S0, WHITE  # noqa: E402

fw.PAIRS.clear()
ROSE, ROSE2, LEAD, LEAD2 = (255, 190, 150), (212, 122, 104), (104, 48, 72), (62, 28, 58)
PANES = [(20, 206, 206), (24, 130, 248), (66, 70, 244), (148, 52, 244), (244, 52, 176), (255, 104, 92), (255, 184, 50)]


@pair("AstralWings", tier=12, style="moth", tune=dict(Hz=1.4, Follow=1.2, Step=0.5), tint=(40, 40, 150), glow=(255, 248, 232))
def cathedral(K, W):
    A = K.wing("A", (0.42, 0.12, 0.2), spread=(-14, 9, -7), tuck=(20, 48, -26), gain=0.8)
    B = K.wing("B", (0.42, -0.5, 0.0), spread=(8, 20, -22), tuck=(4, 69, 0), lag=0.08, gain=0.5)
    K.bone("Arm", A, "Arm", (47, 29, 10), 1.3)
    K.bone("Fore", "Arm", "Elbow", (56, 78, 98), 2.0)
    E, J = K.by["Fore"]["Head"], K.by["Fore"]["Tail"]
    K.bone("Hand", "Fore", "Wrist", (8, -40, -84), 0.45)
    K.finger("L1", "Hand", [(58, -4, -62), (45, -14, -72), (28, -26, -80)], (1.9, 1.9, 1.7), 0.0, at_=J, d=0.1)
    K.finger("L2", "Hand", [(23, -26, -74), (16, -32, -80)], (2.6, 2.5), 0.25, at_=J, d=0.07)
    K.finger("L3", "Hand", [(-5, -45, -85), (-12, -51, -89)], (2.5, 2.3), 0.5, at_=J, d=0.04)
    K.finger("L4", "Hand", [(-36, -64, -92), (-43, -69, -95)], (2.0, 1.8), 0.75, at_=J, d=0.01)
    K.finger("L5", "Arm", [(-30, -58, -86), (-35, -62, -89)], (1.25, 1.15), 0.9, at_=E, d=0.04)
    K.finger("L6", A, [(-26, -53, -81)], (1.4,), 1.0, d=0.12)
    K.finger("M1", B, [(-8, -17, -26), (-17, -25, -32)], (2.0, 1.9), 0.0, d=-0.02)
    K.finger("M2", B, [(-40, -35, -29), (-50, -42, -33)], (2.5, 2.2), 0.5, d=-0.02)
    K.finger("M3", B, [(-70, -55, -39), (-74, -58, -41)], (1.5, 1.4), 1.0, d=-0.02)
    up = Fan(K, ("L1", "L2", "L3", "L4", "L5", "L6"), None, -0.05, arms=[None, None, None, "Fore", "Arm"])
    low = Fan(K, ("M1", "M2", "M3"), None, -0.05)
    _, hem = cut_out(K, up, [(7.5, 3.85), (7.9, 2.9), (8.1, 1.8), (7.75, 0.6), (6.9, -0.4), (5.7, -1.0), (4.4, -1.2), (3.0, -1.1), (2.0, -0.95)], -14)
    _, hem2 = cut_out(K, low, [(4.5, -1.7), (4.75, -2.4), (4.5, -3.05), (4.0, -3.5), (3.85, -4.1), (3.85, -4.12), (3.2, -3.7), (2.4, -3.4), (1.55, -3.4)], -2, K.wings[1]["At"])

    CAME = [(-1, 0), (-0.55, 0.8), (-0.24, 1), (0.24, 1), (0.55, 0.8), (1, 0)]            # a lead seen from its end: dark slopes, a narrow back of rose gold

    def gilt(t, a):
        return ROSE if round(a * 6) in (2, 3) else LEAD if round(a * 6) in (1, 4) else LEAD2

    def windows(fan, hem, cells, hue):
        """the panes between two leads, from the root to the edge: cells = for each gap the shares of the hem at which a bar crosses"""
        for i, cuts in enumerate(cells):
            cross = lambda f, v: f * (1 + 0.1 * sin(pi * v) * (0 < f < 1))                  # noqa: E731
            for k, (f0, f1) in enumerate(zip(cuts, cuts[1:])):
                c0, c1 = PANES[(hue + i + k) % 7], PANES[(hue + i + k + 1) % 7]
                place = lambda x, v, i=i, f0=f0, f1=f1: ((cross(f0, v) + (cross(f1, v) - cross(f0, v)) * x) * hem(i + v), min(i + v, fan.n - 1e-6))      # noqa: E731
                X, Y = (0, 0.2, 0.8, 1), (0, 0.17, 0.5, 0.83, 1)                            # cut glass: a slope all round, then the face
                rim = lambda x, v: min(1, 6 * min(x, 1 - x, v, 1 - v))                      # noqa: E731

                def col(u, v, c0=c0, c1=c1):
                    x, y = X[round(u * 3)], Y[round(v * 4)]
                    c = mixc(c0, c1, 0.15 + 0.7 * x)
                    return mixc(mixc(c, LEAD2, 0.5), mixc(c, WHITE, 0.34 * smooth(0.6, 0.1, abs(x - 0.75) + abs(y - 0.3))), rim(x, y))
                ties = [fan.tie(*place(x, y)) for x in X for y in Y]
                edge = [5 * a for a in range(4)] + [15 + b for b in range(1, 5)] + [5 * a + 4 for a in (2, 1, 0)] + [3, 2, 1]
                W.sheet(0, lambda u, v: fan(*place(X[round(u * 3)], Y[round(v * 4)]), 0.1 * rim(X[round(u * 3)], Y[round(v * 4)])), 3, 4, 0.06, col, sm=False, cls="Glass",
                        tie=ties + ties + [ties[e] for e in edge] * 2)
                if k:
                    fan.line(W, [place(0, y / 4) for y in range(5)], 0.085, gilt, 0.23, d=-0.07, sec=CAME)

    windows(up, hem, [(0.05, 0.38, 0.7, 1), (0.05, 0.38, 0.7, 1), (0.05, 0.4, 0.72, 1), (0.04, 0.5, 1), (0.04, 1)], 0)
    windows(low, hem2, [(0.05, 0.36, 0.68, 1), (0.05, 0.4, 0.72, 1)], 5)
    for fan, edge, names, thick, stars in ((up, hem, ("L1", "L2", "L3", "L4", "L5", "L6"), (0.19, 0.12, 0.12, 0.11, 0.1, 0.09), ((), (0.4, 0.73), (0.4, 0.73), (0.42, 0.74), (0.5,), ())),
                                           (low, hem2, ("M1", "M2", "M3"), (0.13, 0.12, 0.1), ((), (0.38, 0.71), ()))):
        k = 6 * fan.n
        fan.line(W, [(edge(fan.n * i / k), min(fan.n * i / k, fan.n - 1e-6)) for i in range(k + 1)], 0.12, gilt, 0.25, d=-0.085, sec=CAME)
        for i, (name, r) in enumerate(zip(names, thick)):
            s = min(i, fan.n - 1e-6)
            fan.line(W, [(edge(s) * j / 8, s) for j in range(9)][::1 if i == 0 else 2], lambda t, r=r: 0.03 + r * (1 - 0.35 * t), gilt, lambda t, r=r: 0.2 + r * (1 - 0.35 * t), d=-0.1, sec=CAME)
            for f in stars[i]:
                W.bind = lambda q, t=fan.tie(f * edge(s), s): t
                W.star(0, fan(f * edge(s), s, 0.14), 0.22, WHITE, 0.4, 0.3, 90, 4, cls=True)
            e, t = fan(edge(s), s), (fan(edge(s), s) - fan(edge(s) - 0.1, s)).normalized()
            big = {"L1": 0.62, "M2": 0.55, "L2": 0.36, "L3": 0.36, "L4": 0.3, "M1": 0.3}.get(name)
            if big:
                W.bind = lambda q, t=fan.tie(1, s): t
                W.gem(0, e - t * 0.12, e + t * big, 0.11 + 0.08 * (big > 0.5), WHITE, 5, 0.3, 0.6, 0.9, cls=True)

    up_ = Vector((0, 0, 0.12))
    for name, r0, r1 in (("Arm", 0.27, 0.23), ("Fore", 0.23, 0.2)):
        W.stiff(name)
        p = [K.by[name]["Head"] + up_, K.by[name]["Tail"] + up_]
        W.tube(0, [at(p, i / 2) for i in range(3)], lambda t, r0=r0, r1=r1: r0 + (r1 - r0) * t, lambda t, a: mixc(ROSE2, ROSE, 0.5 + 0.5 * sin(2 * pi * a)), sec=8)
    W.stiff("Arm")
    W.ball(0, E + up_, 0.3, ROSE2, rows=5, cols=9)
    W.stiff("Fore")

    def rose(M, g, c, R, n, glass, light=None):
        """a small rose window: a ring, petals of glass round a star"""
        c = v3(c)
        lathe(M, g, c, [(R * 0.9, -0.14), (R + 0.1, -0.08), (R + 0.1, 0.1), (R - 0.02, 0.14), (R - 0.06, 0.02)], [LEAD, LEAD, ROSE, ROSE, LEAD2], 12, sm=False)
        for i in range(n):
            a, b = 2 * pi * i / n, 2 * pi / n
            o = lambda r, w: (c.x + r * cos(a + w * b), c.y + r * sin(a + w * b))           # noqa: E731,B023
            M.plate(g, [o(0.36 * R, -0.3), o(0.68 * R, -0.42), o(0.9 * R, -0.26), o(0.95 * R, 0), o(0.9 * R, 0.26), o(0.68 * R, 0.42), o(0.36 * R, 0.3)], c.z + 0.0, c.z + 0.09, glass[i % len(glass)], 0.03)
        M.star(g if light is None else light, c + Vector((0, 0, 0.06)), 0.4 * R, ROSE if light is None else WHITE, 0.5, 0.24, 90, 8, cls=light is not None)
    rose(W, 0, J + up_ + Vector((0, 0, 0.12)), 0.46, 6, PANES, 0)
    u = (J - E).normalized()                        # a spire of crystal over it
    W.gem(0, J + up_ + u * 0.4, J + up_ + u * 1.35, 0.2, lambda v: mixc(PANES[4], (255, 214, 240), smooth(J.y + 0.5, J.y + 1.2, v.y)), 6, 0.25, 0.55, 0.85)

    def plate(M, g, s):
        if s:
            M.ball(g, (0.42, 0.12, S0 + 0.14), 0.31, ROSE2, (1, 1, 0.9), 4, 8)
            M.ball(g, (0.42, -0.5, S0 - 0.02), 0.26, ROSE2, (1, 1, 0.9), 4, 8)
        else:
            rose(M, g, (0, -0.22, -0.06), 0.84, 8, PANES)
    return back_plate((40, 40, 150), plate)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for tid in [a for a in argv if a in fw.PAIRS] or list(fw.PAIRS):
        fw.build(tid)
