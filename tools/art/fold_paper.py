"""T1 Paper Wings (FeatherStarter) on the folding skeleton: one pleated sheet a side, cut like a paper dart, that closes like a paper fan. The smallest pair.
VW_OUT_ROOT=qa/tmp/wings/FeatherStarter python tools/art/turn.py tools/art/fold_paper.py FeatherStarter          (how: docs/WING_RIG.md)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fold_wings as fw  # noqa: E402
from fold_wings import *  # noqa: E402,F403
from fold_wings import pair, mix, mixc, smooth, at, along_chain, v3, rad, sin, cos, pi, S0, Geo  # noqa: E402

fw.PAIRS.clear()

PAPER, SHADOW, CREAM = (255, 251, 240), (172, 170, 226), (255, 232, 196)
ORANGE, DEEP, GOLD = (252, 134, 44), (222, 66, 34), (255, 184, 84)
TAPE, TAPE2 = (92, 176, 236), (214, 240, 255)
N = 7                                           # ridges of the sheet; between two of them lies a valley
CURL = dict(a=0, b=3, c=8, d=13)                # degrees out of the sheet at each of a rib's four joints when the fan is shut
PARTS = "abcd"                                  # a rib is four bones, each a chain of its own: so every one gives as far as the style lets it, and the paper bends and creases in four places
SPAR = [(-1, -0.7), (1, -0.7), (0.15, 1)]


# (the owner, 27 December, about the hummingbird's beat it had: "a little too twitchy". Now two or three slow, soft beats and a long glide on open paper; stiff
# ribs, so that the tips do not whip. The small acts on the ground are still the hummingbird's)
@pair("FeatherStarter", tier=1, style="moth", tune=dict(Step=3, Hz=0.95, Amp=0.6, Work=0.25, Bob=0.35, Give=dict(W=14, Z=0.8, Lag=0.012, Most=7), Belly=[0.04, 0.1],
      Glide=dict(Beats=[2, 3], Secs=[1.7, 2.6], Pose=[6, 0, 0, 0, 0, 0, 0, 0, 2, 4, 0, 0]), Acts=["Shake", "Flick", "Shake", "Resettle"], Pace=0.45), tint=(96, 96, 178), glow=(255, 190, 90))
def paper(K, W):
    A = K.wing("A", (0.42, 0.12, 0.2), spread=(-6, -7, 0), tuck=(-2, 36, -14), gain=0.75)
    K.bone("Arm", A, "Fan", (16, 38, 80), 1.15)   # "Fan": it opens with the pleats. An "Arm" is what the driver lets down to keep large wings off the ground, and this one would sink
    J = K.by["Arm"]["Tail"]
    front, last = Vector((cos(rad(27)), sin(rad(27)))) * 4.7, Vector((cos(rad(-72)), sin(rad(-72)))) * 2.6
    f, F = [], []
    for i in range(N):
        q = i / (N - 1)
        a = 27 - 99 * q
        u, e = Vector((cos(rad(a)), sin(rad(a)))), last - front       # the hem is one straight line from the tip to the body: a dart
        L = (front.x * e.y - front.y * e.x) / (u.x * e.y - u.y * e.x) * (1 + 0.05 * sin(pi * q))
        ribs = []
        if i % 2 == 0:                          # every second ridge has bones, the ones between go with their neighbours
            for k, c in enumerate(PARTS):       # shut, the fan stays a quarter open, and the long ribs hang down in a curve
                K.finger(f"F{i}{c}", ribs[-1]["Name"] if ribs else "Arm", [(48 - 132 * q, a, -50 - 42 * q - 11 * k * (1 - q))], [L / len(PARTS) - (0.5 if c == PARTS[-1] else 0)], q, at_=None if ribs else J, d=None if ribs else 0.3)
                ribs.append(K.by[f"F{i}{c}_1"])
                ribs[-1]["Tuck"][0] = -CURL[c]      # shut, the tips curl away from him
        F.append(ribs)
        o = Vector((J.x, J.y, 0.3))
        f.append([o, o + Vector((u.x, u.y, 0)) * L])
    size = [(p[-1] - p[0]).length for p in f]

    def rib(i, p):
        """the bones that carry a place on ridge i"""
        r = (p - f[i][0]).length / size[i]
        w = lambda n: along_chain(F[n], f[n][0].lerp(f[n][1], r), 0.5)                       # noqa: E731
        return w(i) if i % 2 == 0 else mix((0.5, w(i - 1)), (0.5, w(i + 1)))

    def corner(t, k, up=0.0):
        """the sheet at a share t of the way to its hem, on the fold k (even = a ridge on a rib, odd = the valley behind it) -> place, bones"""
        i = k // 2
        if k % 2 == 0:
            p, r = at(f[i], t), t * size[i]
            w = rib(i, p)
        else:
            t *= 0.93 if k != 5 or t < 0.9 else 0.84          # a small tear in the hem; the tape over it holds the sheet together
            a, b, r = at(f[i], t), at(f[i + 1], t), t * (size[i] + size[i + 1]) / 2
            p, w = (a + b) / 2, mix((0.5, rib(i, a)), (0.5, rib(i + 1, b)))
        return p + Vector((0, 0, up + (1 if k % 2 == 0 else -1) * (0.03 + 0.045 * r))), w

    def on(t, k, up=0.0):
        """the same at any place between two folds"""
        i = min(int(k), 2 * N - 3)
        (p, v), (q, w) = corner(t, i, up), corner(t, i + 1, up)
        return p.lerp(q, k - i), mix((1 - k + i, v), (k - i, w))

    def sheet(t0, t1, nu, th, up, col):
        """a pleated sheet between two shares of the way; col = f(share, 1 on a ridge or 0 in a valley)"""
        ks = list(range(2 * N - 1))
        skin([[(t0 + (t1 - t0) * i / nu, k) for k in ks] for i in range(nu + 1)], th, up, lambda u, v: col(u, 1 - round(v * (len(ks) - 1)) % 2))

    def skin(grid, th, up, col):
        nu, nv = len(grid) - 1, len(grid[0]) - 1
        q = [[on(*c, up) for c in row] for row in grid]
        ws = [c[1] for row in q for c in row]
        m = nv + 1
        rim = [i * m for i in range(nu + 1)] + [nu * m + j for j in range(1, m)] + [i * m + nv for i in range(nu - 1, -1, -1)] + list(range(nv - 1, 0, -1))
        W.sheet(0, lambda u, v: q[round(u * nu)][round(v * nv)][0], nu, nv, th, col, sm=False, tie=ws + ws + [ws[i] for i in rim] * 2)

    def star(t0, i, R):
        """printed on both sides of the sheet, in the middle of the slope behind ridge i"""
        w = (on(t0, 2 * i + 1)[0] - on(t0, 2 * i)[0]).length
        q = [on(t0 + r * cos(pi * j / 5) / size[i], 2 * i + 0.5 + r * sin(pi * j / 5) / w) for j, r in ((j, R * (1 if j % 2 == 0 else 0.46)) for j in range(10))]
        half = [(0, 1, 2, 3, 4, 5), (5, 6, 7, 8, 9, 0)]
        W.put(0, [p + Vector((0, 0, s * 0.055)) for s in (1, -1) for p, _ in q], half + [tuple(10 + j for j in reversed(h)) for h in half] + [((j + 1) % 10, j, 10 + j, 10 + (j + 1) % 10) for j in range(10)],
              DEEP, tie=[w for _, w in q] * 2)

    sheet(0.06, 0.86, 5, 0.05, 0.0, lambda u, r: mixc(mixc(SHADOW, PAPER, smooth(0.1, 0.6, u)), CREAM, 0.7 * smooth(0.7, 1, u)) if r else mixc(SHADOW, PAPER, 0.3 + 0.5 * u))
    sheet(0.82, 1.0, 1, 0.13, 0.0, lambda u, r: mixc(mixc(GOLD, DEEP, u), DEEP, 0 if r else 0.3))
    sheet(0.05, 0.42, 2, 0.05, 0.2, lambda u, r: mixc(mixc(DEEP, ORANGE, smooth(0, 0.8, u)), DEEP, 0 if r else 0.3))
    sheet(0.38, 0.48, 1, 0.11, 0.2, lambda u, r: mixc(PAPER, SHADOW, 0 if r else 0.3))
    for t, i, R in ((0.72, 0, 0.3), (0.7, 1, 0.26), (0.69, 4, 0.21), (0.7, 5, 0.19)):
        star(t, i, R)
    skin([[(t, k) for k in range(2 * N - 1)] for t in (0.565, 0.59)], 0.075, 0.0, lambda u, v: ORANGE)       # a printed line
    jag = lambda i: 0.09 * (-1) ** i                                                         # noqa: E731
    skin([[(0.58 + 0.055 * i, k) for k in (4.25 + jag(i), 5, 6, 7, 7.7 + jag(i))] for i in range(5)], 0.12, 0.0, lambda u, v: mixc(TAPE, TAPE2, 0.35 * (round(v * 4) in (0, 4))))      # one patch of tape over the middle folds

    W.bind = lambda q: rib(0, q - Vector((0, 0, 0.08)))                       # the front edge: the paper turned over twice
    p0 = [p + Vector((0, 0, 0.08)) for p in f[0]]
    W.tube(0, [at(p0, t) for t in (0.0, 0.25, 0.5, 0.75, 1.0)], lambda t: 0.2 - 0.14 * t, lambda t, a: mixc(PAPER if a > 0.5 else ORANGE, DEEP, smooth(0.6, 1.0, t)), lambda t: 0.24 - 0.13 * t, SPAR, sm=False)
    W.stiff("Arm")
    s = K.by["Arm"]["Head"]
    W.tube(0, [s + Vector((0, 0, 0.1)), J + Vector((0, 0, 0.14))], lambda t: 0.36 - 0.08 * t, PAPER, 0.24, SPAR, sm=False)
    W.tube(0, [s.lerp(J, 0.12) + Vector((0, 0, 0.12)), s.lerp(J, 0.34) + Vector((0, 0, 0.12))], 0.4, ORANGE, 0.28, SPAR, sm=False)
    rosette(W, 0, (J.x, J.y, 0.66), 0.42)
    return back(K.wings[0]["At"])


def back(S):
    """the plate on his back: a folded white square, an orange one laid over it, and a paper box round each shoulder"""
    g = Geo()
    W = fw.ww.Wing("Mount", lambda q: Vector((q[0], q[2], q[1])), {}, (96, 96, 178))
    def square(k, c, d0, d1, col, turn=45):
        pts = [(c[0] + k * 1.414 * cos(rad(turn + 90 * i)), c[1] + k * 1.414 * sin(rad(turn + 90 * i))) for i in range(4)]
        W.plate(g, pts, d0, d1, col, 0.06)
    square(0.56, (0, -0.3), -0.3, 0.12, PAPER)
    square(0.42, (0, -0.3), 0.0, 0.2, ORANGE, 0)
    for i in range(4):                              # its four corners folded to the middle
        a, b = rad(90 * i), rad(90 * i + 90)
        r, o = 0.56, Vector((0, -0.3, 0))
        P, Q = o + Vector((r * cos(a), r * sin(a), 0)), o + Vector((r * cos(b), r * sin(b), 0))
        W.put(g, [P + Vector((0, 0, 0.17)), Q + Vector((0, 0, 0.17)), o + Vector((0, 0, 0.36)), o + Vector((0, 0, 0.17))], [(0, 1, 2), (0, 2, 3), (1, 3, 2), (0, 3, 1)], ORANGE if i % 2 else GOLD)
    for s in (1, -1):
        W.plate(g, [(s * S.x + 0.34 * cos(rad(22.5 + 45 * i)), S.y + 0.34 * sin(rad(22.5 + 45 * i))) for i in range(8)], -0.24, S0 + S.z + 0.02, PAPER, 0.07)
    return g


def rosette(W, seg, c, r, n=9):
    """the pin that holds the pleats: a small paper rosette"""
    c, vs = Vector(c), []
    for i in range(2 * n):
        a = pi * i / n
        k = r * (1 if i % 2 else 0.9)
        vs += [c + Vector((k * cos(a), k * sin(a), 0.12 if i % 2 else 0.0)), c + Vector((k * cos(a), k * sin(a), -0.3))]
    vs += [c + Vector((0, 0, 0.24)), c - Vector((0, 0, 0.3))]
    m, fs = 4 * n, []
    for i in range(2 * n):
        j = (i + 1) % (2 * n)
        fs += [(2 * i, 2 * j, m), (2 * j + 1, 2 * i + 1, m + 1), (2 * i, 2 * i + 1, 2 * j + 1, 2 * j)]
    W.put(seg, vs, fs, ORANGE)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for tid in [a for a in argv if a in fw.PAIRS] or list(fw.PAIRS):
        fw.build(tid)
