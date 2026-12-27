"""Rough models without polish that prove the other four ways to fold on the skeleton of fold_wings.py (Magma Core is the umbrella). Never installed; a start for the next pairs.
python tools/art/turn.py tools/art/fold_demo.py [DemoFan DemoPetals DemoElbow DemoPlumes]      (set VW_OUT_ROOT to a scratch folder)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fold_wings as fw  # noqa: E402
from fold_wings import *  # noqa: E402,F403
from fold_wings import pair, mixc, smooth, at, boulder  # noqa: E402

fw.PAIRS.clear()


def leaf(W, path, name, w, c0, c1, th=0.07, wide=0.55, tip=0.05, cls=False):
    """one blade: a flat leaf along its chain, widest at the share `wide`"""
    W.chain(name)
    fat = lambda t: w * (0.25 + 0.75 * smooth(0, wide, t)) * (1 - smooth(wide, 1.02, t)) + tip * (1 - t) + 0.02                      # noqa: E731
    W.tube(0, [at(path, i / 10) for i in range(11)], fat, lambda t, a: mixc(c0, c1, t), lambda t: th * (1 - 0.6 * t), fw.ww.BAND, sm=False, cls=cls)


@pair("DemoFan", style="falcon", glow=(255, 255, 255))
def fan(K, W):
    """swept blades round one point: they slide over each other like a hand fan, each on its own depth"""
    A = K.wing("A", (0.42, 0.12, 0.2), spread=(-18, 4, 0), tuck=(6, 40, -20))
    for i in range(5):
        s = 42 - 27 * i
        p = K.finger(f"F{i}", A, [(s, s * 0.45 - 42, -72 - 3 * i), (s - 9, s * 0.45 - 51, -78 - 3 * i), (s - 20, s * 0.45 - 62, -86 - 3 * i)], [(2.9, 2.7, 2.2), (2.7, 2.5, 2.0), (2.2, 2.0, 1.6), (1.6, 1.5, 1.2), (1.1, 1.0, 0.9)][i], i / 4, d=0.1 + 0.13 * i)
        leaf(W, p, f"F{i}", 0.62 - 0.05 * i, (52, 30, 120), (150, 96, 255))
    W.stiff("0_1")
    boulder(W, 0, (0.42, 0.12, 0.3), 0.42, 3, col=(40, 26, 80))


@pair("DemoPetals", style="moth", glow=(255, 255, 255))
def petals(K, W):
    """two wings a side, each one glossy petal: they turn up and meet behind the back like a butterfly's"""
    A = K.wing("A", (0.42, 0.12, 0.2), spread=(-20, 0, 0), tuck=(0, 78, 0))
    B = K.wing("B", (0.42, -0.55, 0.12), spread=(8, 0, 0), tuck=(0, 74, 0), lag=0.09, gain=0.7)
    for n, w, a, ln, wd in (("P", A, [(38, 46, 62), (28, 38, 56)], (3.6, 3.2), 1.5), ("Q", B, [(-34, -26, -14), (-46, -36, -22)], (2.4, 2.1), 1.1)):
        p = K.finger(n, w, a, ln, 0.3)
        W.chain(n)                                  # panes of glass need a frame: the solid part of the wing is what the game hangs up
        W.tube(0, p, 0.09, (30, 70, 130), sec=6, sm=False)
        leaf(W, p, n, wd, (24, 96, 168), (150, 232, 255), 0.1, 0.6, cls="Glass")
    W.stiff("0_1")
    boulder(W, 0, (0.42, -0.2, 0.2), 0.4, 3, col=(30, 70, 130))


@pair("DemoElbow", style="glider", glow=(255, 255, 255))
def elbow(K, W):
    """a long level arm that folds at the elbow and the wrist; the blades hang along it and lie down on each other"""
    A = K.wing("A", (0.42, 0.12, 0.2), spread=(-3, 0, 0), tuck=(12, 46, -22))
    K.bone("Arm", A, "Arm", (14, -16, -38), 2.3)
    K.bone("Fore", "Arm", "Elbow", (4, 62, 116), 2.9)
    K.bone("Hand", "Fore", "Wrist", (-4, -62, -86), 2.6)
    n = 0
    for up, k, lens in (("Arm", 3, (1.7, 1.9, 2.0)), ("Fore", 4, (2.0, 2.0, 1.95, 1.9)), ("Hand", 4, (1.85, 1.8, 1.8, 1.9))):
        b = K.by[up]
        for i in range(k):
            t = (i + 0.5) / k
            sp, rs, tk = {"Arm": (-84, -84, -86), "Fore": (-80 + 8 * i, -86, -90), "Hand": (-66 + 17 * i, -80 + 5 * i, -90 + i)}[up]
            p = K.finger(f"B{n}", up, [(sp, rs, tk), (sp + 3, rs, tk)], (lens[i] * 0.5, lens[i] * 0.5), n / 10, at_=t, d=0.08 + 0.035 * (n % 4))
            leaf(W, p, f"B{n}", 0.56, (206, 150, 232), (250, 226, 255), 0.05, 0.6, 0.2)
            n += 1
    for up, r in (("Arm", 0.24), ("Fore", 0.2), ("Hand", 0.15)):
        W.stiff(up)
        W.tube(0, [K.by[up]["Head"] + Vector((0, 0, 0.12)), K.by[up]["Tail"] + Vector((0, 0, 0.12))], r, (98, 70, 140), sec=6, sm=False)
        boulder(W, 0, (*K.by[up]["Head"].xy, 0.3), r * 1.4, 4, col=(98, 70, 140))


@pair("DemoPlumes", style="owl", glow=(255, 255, 255))
def plumes(K, W):
    """a bare arm with plumes round its hand: they lie down along the arm"""
    A = K.wing("A", (0.42, 0.12, 0.2), spread=(-16, 2, 0), tuck=(10, 48, -20))
    K.bone("Arm", A, "Arm", (28, 0, -24), 1.6)
    K.bone("Fore", "Arm", "Elbow", (58, 84, 110), 2.3)
    J = K.by["Fore"]["Tail"]
    for i in range(7):
        s = 66 - 25 * i
        p = K.finger(f"F{i}", "Fore", [(s, -20 - 10 * i, -78 - 3 * i), (s - 8, -28 - 10 * i, -84 - 3 * i)], (1.9 - 0.1 * i, 1.8 - 0.1 * i), i / 6, at_=J, d=0.04 + 0.09 * i)
        leaf(W, p, f"F{i}", 0.42, (120, 60, 190), (232, 196, 255), 0.06, 0.65)
    for up, r in (("Arm", 0.22), ("Fore", 0.18)):
        W.stiff(up)
        W.tube(0, [K.by[up]["Head"] + Vector((0, 0, 0.1)), K.by[up]["Tail"] + Vector((0, 0, 0.1))], r, (72, 52, 100), sec=6, sm=False)
        boulder(W, 0, (*K.by[up]["Tail"].xy, 0.3), r * 1.5, 4, col=(72, 52, 100))


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for tid in [a for a in argv if a in fw.PAIRS] or list(fw.PAIRS):
        fw.build(tid)
