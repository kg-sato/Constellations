"""Void Raven (tier 10) on the folding skeleton: a ragged raven cloak. The wrists stand like high hooked shoulders over the head, long torn strips
hang from them to the calves, and violet light shows in the tears and between the strips. It drops shut like a cloak.
python tools/art/turn.py tools/art/fold_raven.py HorizonWings        (docs/WING_RIG.md; always with VW_OUT_ROOT)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fold_firstlight import *  # noqa: E402,F403
from fold_firstlight import fw, pair, links, grade, pane, streak, lames, shell, heart, back_plate, at, bez, smooth, mixc, ww  # noqa: E402

fw.PAIRS.clear()
NIGHT = ((12, 7, 28), (80, 58, 142))
EDGE = ((50, 22, 104), (170, 104, 250))
CLOAK = [(0.0, (92, 42, 168)), (0.25, (108, 48, 196)), (0.5, (66, 28, 132)), (0.75, (32, 15, 72)), (1.0, (20, 10, 46))]
UNDER = [(0.0, (110, 44, 180)), (0.35, (206, 88, 250)), (0.62, (250, 164, 255))]
RAGGED = [(0, 1), (0.1, 0.95), (0.2, 0.74), (0.3, 0.8), (0.42, 0.52), (0.5, 0.45), (0.6, 0.6), (0.7, 0.76), (0.8, 0.7), (0.9, 0.96), (1, 1)]


@pair("HorizonWings", tier=10, style="dragon", tune=dict(Act=dict(Shrug=0.6)), tint=(30, 10, 70), glow=(240, 96, 255))
def raven(K, W):
    A = K.wing("A", (0.42, 0.2, 0.2), spread=(-14, 6, 0), tuck=(5, 38, -29))
    K.bone("Arm", A, "Arm", (41, 17, -10), 1.5)
    K.bone("Fore", "Arm", "Elbow", (62, 82, 99), 2.8)
    K.bone("Hand", "Fore", "Wrist", (4, -36, -86), 0.5)
    W.lift = 0.12                                   # black stays black in the light
    J, E, S = K.by["Hand"]["Head"], K.by["Fore"]["Head"], K.wings[0]["At"]
    f = [K.finger("F1", "Hand", [(18, -22, -78), (2, -36, -84), (-20, -54, -92)], (2.3, 2.0, 1.7), 0.0, at_=J, d=0.06, soft=1.35),
         K.finger("F2", "Hand", [(-10, -40, -82), (-24, -52, -88), (-44, -68, -93)], (2.3, 1.95, 1.65), 0.25, at_=J, d=0.03, soft=1.35),
         K.finger("F3", "Hand", [(-36, -58, -87), (-48, -68, -92), (-64, -78, -94)], (2.2, 1.9, 1.6), 0.5, at_=J, d=0.0, soft=1.35),
         K.finger("F4", "Hand", [(-60, -75, -92), (-70, -83, -96), (-82, -87, -92)], (2.2, 1.85, 1.5), 0.75, at_=J, d=-0.03, soft=1.35),
         K.finger("F5", "Fore", [(-74, -82, -90), (-86, -90, -94)], (1.5, 1.4), 1.0, at_=0.0, d=0.0),
         K.finger("Hem", A, [(-82, -88, -90), (-92, -92, -90)], (1.5, 1.5), 1.0, ch="Hem", d=0.02)]
    names = ["F1", "F2", "F3", "F4", "F5", "Hem"]
    F = [links(K, n) for n in names]
    for i in (1, 2, 3):
        K.web(f"Web{i}", "Hand", f"F{i}_1", f"F{i + 1}_1", slide=(0, 0, -0.25))
    cut = lambda v: grade(RAGGED, v)                                                       # noqa: E731
    back = Vector((0, 0, -0.13))
    for i in range(5):
        web, root = f"Web{i + 1}" if i < 3 else None, (None, None, None, "Fore", "Arm")[i]
        fn, tie = pane(W, f[i], f[i + 1], F[i], F[i + 1], cut, lambda q, u, v: grade(CLOAK, q), 6 if i < 4 else 5, 10, web, sag=0.14, root=root)
        pane(W, [p + back for p in f[i]], [p + back for p in f[i + 1]], F[i], F[i + 1], lambda v: 0.44 + 0.2 * sin(pi * v) + 0.07 * (-1) ** round(6 * v), lambda q, u, v: grade(UNDER, q), 3, 6, web, sag=0.14, th=0.05, root=root)
        for v, a, b in ((0.14, 0.34, 0.76), (0.87, 0.24, 0.5))[:2 - i % 2]:                 # tears: slits full of light
            streak(W, fn, tie, [((a + (b - a) * q) / cut(v), v + 0.05 * sin(5 * q + i)) for q in (0, 0.3, 0.65, 1)], lambda q: 0.16 * sin(pi * min(q * 0.9 + 0.06, 1)) + 0.01)
    arm, fore = [S, E], [E, J]
    for i, n in enumerate(names):
        W.chain(n)
        W.tube(0, [at(f[i], t / 4) for t in range(5)], lambda t: 0.13 * (1 - 0.8 * t), NIGHT, sec=4, sm=False, ramp=True)
    lames(W, arm, "Arm", 0.42, 0.34, 3, NIGHT, EDGE, d=0.1)
    lames(W, fore, "Fore", 0.36, 0.32, 5, NIGHT, EDGE, d=0.14)
    # the mantle: broad black plates over the roots of the strips, one row at the wrist, one down the forearm
    for i, (a, l, w) in enumerate(((-14, 2.3, 0.46), (-36, 2.5, 0.52), (-58, 2.4, 0.5), (-78, 2.0, 0.36))):
        W.stiff(("F1_1", "F2_1", "F3_1", "F4_1")[i])
        c = Vector((cos(rad(a)), sin(rad(a)), 0))
        shell(W, J + c * 0.1 + Vector((0, 0, 0.3 - 0.05 * i)), J + c * l + Vector((0, 0, 0.18 - 0.05 * i)), w, 0.15, NIGHT, EDGE, 0.05)
    W.stiff("Fore")
    for i, q in enumerate((0.62, 0.3)):
        p = E.lerp(J, q) + Vector((0, 0, 0.12 - 0.05 * i))
        shell(W, p, p + Vector((0.62, -1.75 + 0.2 * i, -0.06)), 0.42, 0.14, NIGHT, EDGE, 0.05)
    # the hooked shoulder: a beak of black horn that bends outward over the strips
    path = [J + Vector((u, v, 0.14)) for u, v in ((-0.04, -0.25), (-0.06, 0.45), (0.16, 1.02), (0.6, 1.32), (1.16, 1.2), (1.54, 0.78))]
    W.tube(0, path, lambda t: grade([(0, 0.42), (0.3, 0.4), (0.6, 0.29), (1, 0.015)], t), lambda t, a: EDGE if t > 0.72 else NIGHT, lambda t: grade([(0, 0.4), (0.3, 0.36), (0.6, 0.24), (1, 0.015)], t), 6, sm=False, ramp=True)
    W.gem(0, J + Vector((-0.06, 0.02, 0.5)), J + Vector((0.12, 0.9, 0.5)), 0.15, WHITE, 4, 0.35, 0.5, 0.9, turn=0, deep=0.8, cls=True)
    heart(W, 0.46, (0.3, -0.2, -0.95), 0.24, 0.52)
    return back_plate([S], NIGHT, EDGE, (222, 110, 255))


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for tid in [a for a in argv if a in fw.PAIRS] or list(fw.PAIRS):
        fw.build(tid)
