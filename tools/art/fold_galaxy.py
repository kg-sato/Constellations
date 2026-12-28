"""Galaxy Starlight Wings (tier 6) on the folding skeleton of fold_wings.py: a cloak of night sky, round and full, with one round golden edge on which small planets and a comet sit, and a galaxy
in it: two arms of stars and nebula puffs that wind out of a bright heart. It shuts like an umbrella and lies round his shoulders like a cape.
python tools/art/turn.py tools/art/fold_galaxy.py GalaxyWings      (docs/WING_RIG.md; set VW_OUT_ROOT to a scratch folder)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fold_prism import *  # noqa: E402,F403
from fold_prism import fw, Fan, back_plate, cut_out, run, pair, mixc, smooth, at, lathe, S0, WHITE  # noqa: E402

fw.PAIRS.clear()
DARK, NIGHT, VIOLET, EDGE = (10, 4, 34), (30, 8, 88), (74, 24, 172), (158, 62, 246)         # the sky from his arm to the edge
VIOLET2, MAGENTA, ROSE = (150, 70, 246), (224, 58, 220), (255, 176, 240)
GOLD, GOLD2, GOLD3 = (255, 206, 84), (222, 150, 40), (138, 78, 30)


def bones(K):
    A = K.wing("A", (0.42, 0.12, 0.2), spread=(-8, 12, -6), tuck=(14, 34, -26), gain=0.9)
    K.bone("Arm", A, "Arm", (44, 22, 4), 1.35)
    K.bone("Fore", "Arm", "Elbow", (58, 76, 93), 1.95)
    K.bone("Hand", "Fore", "Wrist", (20, -32, -84), 0.45)
    J, E = K.by["Hand"]["Head"], K.by["Fore"]["Head"]
    K.finger("F1", "Hand", [(36, -14, -64), (2, -36, -75), (-42, -65, -88)], (2.0, 1.8, 1.6), 0.0, at_=J, d=0.06)
    K.finger("F2", "Hand", [(-22, -49, -76), (-30, -57, -83)], (2.7, 2.4), 0.25, at_=J, d=0.03)
    K.finger("F3", "Hand", [(-50, -68, -86), (-56, -73, -90)], (2.7, 2.45), 0.5, at_=J, d=0.0)
    K.finger("F4", "Hand", [(-76, -85, -94), (-79, -87, -95)], (2.55, 2.4), 0.75, at_=J, d=-0.03)
    K.finger("F5", "Arm", [(-84, -86, -90), (-87, -88, -91)], (2.0, 1.9), 1.0, at_=E, d=0.02)
    K.finger("Hem", A, [(-80, -84, -88), (-90, -90, -90)], (1.5, 1.6), 1.0, ch="Hem", d=0.1)
    for i, a in ((1, 8), (2, 7), (3, 6), (4, 4)):     # shut, the galaxy's folds hang clear of the dark one next to him: at every step it came through them (the owner, 27 December)
        K.by[f"F{i}_1"]["Tuck"][0] = a
    for i in (1, 2, 3):
        K.web(f"Web{i}", "Hand", f"F{i}_1", f"F{i + 1}_1")
    K.web("Web4", "Fore", "F4_1", "F5_1")
    return Fan(K, ("F1", "F2", "F3", "F4", "F5", "Hem"), ("Web1", "Web2", "Web3", "Web4", None), 0.2, arms=[None, None, None, "Fore", "Arm"])


# a glider whose cloak swings: nearly three times the glider's own beat, and the wave gets to the edge about a third of a beat after the shoulder
@pair("GalaxyWings", tier=6, style="glider", tune=dict(Step=0.8, Hz=0.58, Amp=2.7, Wave=[10, 0.4], Follow=1.6, Belly=[0.3, 0.7], Bob=0.55), tint=(40, 14, 120), glow=(250, 230, 255))
def galaxy(K, W):
    sky = bones(K)
    n = sky.n
    far, hem = cut_out(K, sky, [(7.62, 1.3), (7.35, -0.4), (6.2, -1.85), (4.6, -2.6), (2.9, -2.9), (1.6, -3.0)])

    round_, wave = hem, lambda s: (0.5 - 0.5 * cos(2 * pi * 3 * (s - 1.4) / (n - 1.4))) ** 1.4 if s > 1.4 else 0.0    # three soft waves along the lower edge      # noqa: E731
    hem = lambda s: round_(s) * (1 - 0.08 * wave(s))                                       # noqa: E731

    C, tilt = Vector((4.75, 0.55, 0)), rad(-10)

    def polar(p):
        """a place in the open wing as seen from the galaxy's heart: how far, and how far from the nearest arm (0 on it, 1 between two)"""
        x, y = p.x - C.x, p.y - C.y
        x, y = (x * cos(tilt) + y * sin(tilt)) / 1.2, (-x * sin(tilt) + y * cos(tilt)) / 0.86
        r = max((x * x + y * y) ** 0.5, 1e-3)
        return r, 0.5 - 0.5 * cos(2 * (atan2(y, x) - WIND * math.log(max(r, 0.2) / 0.35)))

    def place(r, arm):
        """the place on arm 0 or 1 of the galaxy at the distance r, in the open wing"""
        w = WIND * math.log(r / 0.35) + pi * arm
        x, y = r * cos(w) * 1.2, r * sin(w) * 0.86
        return C + Vector((x * cos(tilt) - y * sin(tilt), x * sin(tilt) + y * cos(tilt), 0))

    grid = [(q, s, far(q, s)) for q in (i / 60 for i in range(2, 60)) for s in (j / 14 for j in range(14 * n + 1))]

    def find(p):
        """(q, s) of a place in the open wing, or None where there is no skin"""
        q, s, g = min(grid, key=lambda t: (t[2] - p).xy.length)
        far_, step = (g - p).xy.length, 0.5
        while step > 0.02:                          # the grid is coarse: the last bit in smaller and smaller steps
            q1, s1 = min(((q + a * step / 60, s + b * step / 14) for a in (-1, 0, 1) for b in (-1, 0, 1)), key=lambda t: (far(max(t[0], 0.02), min(max(t[1], 0), n - 1e-6)) - p).xy.length)
            q, s, step = max(q1, 0.02), min(max(s1, 0), n - 1e-6), step / (2 if (q1, s1) == (q, s) else 1.3)
        return (q, s) if far_ < 0.3 and q < hem(s) - 0.06 else None

    def col(u, s):
        r, between = polar(far(0.04 + (hem(s) - 0.04) * u, s))
        c = run([DARK, DARK, NIGHT, VIOLET, VIOLET, EDGE], u)
        c = mixc(c, mixc(MAGENTA, VIOLET2, smooth(0.6, 3.0, r)), 0.85 * (1 - between) ** 1.6 * smooth(3.3, 2.0, r))      # a haze of light along both arms
        return mixc(c, ROSE, 0.9 * smooth(0.95, 0.1, r))
    sky.skin(W, hem, 11, 6 * n, col, 0.08, 0.03)
    k = 6 * n
    gold = lambda t, a: mixc(GOLD3, GOLD, smooth(-0.6, 0.5, sin(2 * pi * a)))               # noqa: E731
    sky.line(W, [(hem(n * i / k), n * i / k) for i in range(k + 1)], 0.06, GOLD, 0.075, sec=4)

    def star(p, r):
        got = find(p)
        if got:
            W.bind = lambda q, t=sky.tie(*got): t
            W.star(0, sky(*got, 0.13), r, WHITE, 0.4 if r < 0.15 else 0.34, 0.14, 90, 2 if r < 0.15 else 4, cls=True)

    def tuft(p, u, a, b, c):
        """a puff of nebula, not wider than a fold and tied corner by corner like the skin under it: bright in the middle, the sky's own colour at its rim"""
        mid, ring = find(p), [find(p + u * a * k * cos(w) + Vector((-u.y, u.x, 0)) * b * k * sin(w)) for w, k in ((2 * pi * i / 9, (1.0, 0.9)[i % 2]) for i in range(9))]
        if mid is None or None in ring:
            return
        rim = mixc(col((mid[0] - 0.04) / (hem(mid[1]) - 0.04), mid[1]), c, 0.45)
        half = [tuple((x + y) / 2 for x, y in zip(g, mid)) for g in ring]                   # a ring half way in lies on the curved skin too
        ds = [(g, 0.055) for g in ring] + [(g, 0.12) for g in half] + [(mid, 0.15), (mid, 0.0)]
        fs = [(i, (i + 1) % 9, 9 + (i + 1) % 9, 9 + i) for i in range(9)] + [(9 + i, 9 + (i + 1) % 9, 18) for i in range(9)] + [((i + 1) % 9, i, 19) for i in range(9)]
        W.put(0, [sky(*g, d) for g, d in ds], fs, [rim] * 9 + [c] * 9 + [mixc(c, WHITE, 0.4), c], True, tie=[sky.tie(*g) for g, _ in ds])

    for arm in (0, 1):                              # the two arms: puffs of three sizes, large ones near the heart, with stars of three sizes on and between them
        for i in range(9):
            r = 0.72 * 1.165 ** i
            p, u = place(r, arm), (place(r * 1.05, arm) - place(r * 0.95, arm)).normalized()
            big = (1.0, 0.7, 0.85)[i % 3] * (1.0 - 0.035 * i)
            tuft(p, u, 0.56 * big, 0.32 * big, run([ROSE, MAGENTA, MAGENTA, VIOLET2], i / 8))
        for i in range(14):
            r = 0.7 * 1.112 ** i
            u = (place(r * 1.05, arm) - place(r * 0.95, arm)).normalized()
            star(place(r, arm) + Vector((-u.y, u.x, 0)) * 0.24 * (-1) ** i * hsh(i, arm, 5), (0.26, 0.11, 0.17, 0.11)[i % 4] * (1.12 - 0.03 * i))
    for x, y, r in ((7.0, 1.9, 0.18), (2.6, 1.5, 0.12), (1.3, -1.1, 0.22), (2.2, -2.0, 0.12), (2.1, 0.0, 0.17), (3.9, 3.2, 0.13), (5.6, 3.3, 0.13), (3.5, -2.2, 0.18), (2.9, -0.9, 0.12)):
        star(Vector((x, y, 0)), r)                  # and a few alone in the dark
    W.bind = lambda q, t=sky.tie(*find(C)): t
    W.ball(0, sky(*find(C), 0.05), 0.31, WHITE, (1, 1, 0.45), 4, 10, cls=True)
    W.star(0, sky(*find(C), 0.08), 0.6, WHITE, 0.4, 0.24, 90, 4, cls=True)

    for s, r, c0, c1, ring in ((0.55, 0.23, (60, 150, 255), (190, 240, 255), True), (2.45, 0.17, (255, 120, 90), (255, 214, 150), False), (3.9, 0.2, MAGENTA, ROSE, True)):      # small planets sit on the edge
        o = sky(hem(s), s, 0.05)
        W.bind = lambda q, t=sky.tie(hem(s), s): t
        W.ball(0, o, r, lambda v, o=o, r=r, c0=c0, c1=c1: mixc(c0, c1, smooth(-r, r, v.y - o.y + 0.4 * (v.x - o.x))), rows=4, cols=7)
        if ring:
            W.ring(0, o, r * 1.5, r * 0.3, 0.03, GOLD, n=9, tilt=(-28, 58), sec=BOX, sm=False)
    s0 = 1.3                                        # and a comet runs along it, its tail behind it
    sky.line(W, [(hem(s0 - 0.5 * i / 5), s0 - 0.5 * i / 5) for i in range(6)], lambda t: 0.13 * (1 - t) + 0.05, lambda t, a: mixc(WHITE, MAGENTA, smooth(0, 0.8, t)), None, d=0.02, sec=5)
    W.bind = lambda q, t=sky.tie(hem(s0), s0): t
    W.ball(0, sky(hem(s0), s0, 0.02), 0.17, WHITE, rows=4, cols=7, cls=True)

    for i in range(n):                              # the folds of the cloak, on the side toward him
        s = min(i + 1, n - 1e-6)
        sky.line(W, [(0.04 + (hem(s) - 0.04) * j / 4, s) for j in range(5)], lambda t: 0.09 - 0.04 * t, lambda t, a: mixc(NIGHT, VIOLET, t), d=-0.125, sec=4)
    up = Vector((0, 0, 0.1))
    for name, r0, r1, m in (("Arm", 0.27, 0.24, 4), ("Fore", 0.24, 0.2, 4), ("F1", 0.18, 0.06, 9)):
        W.chain(name)
        p = sky.paths[0] if name == "F1" else [K.by[name]["Head"], K.by[name]["Tail"]]
        thick = lambda t, r0=r0, r1=r1: r0 + (r1 - r0) * t                                  # noqa: E731
        W.tube(0, [at(p, i / m) + up for i in range(m + 1)], thick, gold, sec=7)
        if name != "F1":                            # a strip of night in the gold, between two rings
            W.tube(0, [at(p, t) + up + Vector((0, 0, thick(t))) for t in (0.24, 0.76)], 0.1, NIGHT, 0.045, BOX, sm=False)
            for t in (0.2, 0.8):
                W.tube(0, [at(p, t - 0.05) + up, at(p, t + 0.05) + up], thick(t) + 0.06, GOLD, sec=7, sm=False)
    E, J = K.by["Fore"]["Head"], K.by["Hand"]["Head"]
    W.stiff("Arm")
    W.ball(0, E + up, 0.31, GOLD2, rows=5, cols=9)
    W.stiff("Fore")                                 # a planet on the wrist, with its ring
    o = J + up + Vector((0.02, 0.1, 0.04))
    W.ball(0, o, 0.44, lambda v: mixc(VIOLET2, ROSE, smooth(-0.35, 0.4, v.y - o.y + 0.3 * (v.x - o.x))), rows=6, cols=10)
    W.ring(0, o, 0.64, 0.12, 0.045, gold, n=16, tilt=(24, 62), sec=BOX, sm=False)

    def clasp(M, g, s):
        if s:
            M.ball(g, (0.42, 0.12, S0 + 0.12), 0.34, GOLD2, (1, 1, 0.9), 5, 8, sm=False)
        else:
            lathe(M, g, (0, -0.18, 0), [(0.62, -0.36), (0.7, -0.3), (0.7, -0.04), (0.6, 0.04), (0.5, 0.0)], [GOLD3, GOLD2, GOLD, GOLD, NIGHT], 14, sm=False)
            M.star(g, (0, -0.18, 0.02), 0.5, GOLD, 0.42, 0.3, 90, 4)
    return back_plate((40, 14, 120), clasp)


WIND = 2.9                                      # how tightly the galaxy's arms wind


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for tid in [a for a in argv if a in fw.PAIRS] or list(fw.PAIRS):
        fw.build(tid)
