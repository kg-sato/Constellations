"""First Light (tier 16), the last pair of the game, on the folding skeleton: a seraph dragon with three real wings a side. Each wing is a sweep of
white-gold armour with a skin that runs from white-hot to violet, and every finger ends in a carved sabre with a burning edge. Tucked, the three lie over each other
like a shield; the fingers slide together like the plates of a glove, so that so long a wing can hang.
python tools/art/turn.py tools/art/fold_firstlight.py FirstLightWings        (docs/WING_RIG.md; always with VW_OUT_ROOT)
The small tools at the top (pane, streak, lames, shell, horn, back_plate ...) also draw fold_raven.py and fold_canopy.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fold_wings as fw  # noqa: E402
from fold_wings import *  # noqa: E402,F403
from fold_wings import pair, mix, along_chain, mixc, smooth, at, bez, v3, hsh, vnoise, lathe, ww, vw, Geo  # noqa: E402

fw.PAIRS.clear()
HOT = ((255, 206, 120), (255, 255, 232))         # a claw's bevel; and its flank on the spine's side, from the root to the point: the skin's own colours
FLANK = [((170, 82, 18), (255, 218, 100)), ((214, 96, 24), (255, 176, 70)), ((196, 28, 60), (255, 92, 96)), ((130, 14, 112), (214, 48, 150)), ((70, 10, 110), (150, 40, 176))]
DIAMOND = [(-1, 0), (0, -1), (1, 0), (0, 1)]
SHELL = [(-1, 0), (0, -0.7), (1, 0), (0.62, 0.9), (0, 1.3), (-0.62, 0.9)]


def links(K, n):
    return [b for b in K.list if b["Name"].rsplit("_", 1)[0] == n or b["Name"] == n]


def grade(stops, t):
    """a value out of [(share, colour or number)]"""
    for (a, x), (b, y) in zip(stops, stops[1:]):
        if t <= b:
            k = max(t - a, 0) / max(b - a, 1e-6)
            return x + (y - x) * k if isinstance(x, (int, float)) else mixc(x, y, k)
    return stops[-1][1]


def shut(K, name, *studs):
    """how far each link of a finger slides back into the one before it when the wing is tucked"""
    for b, s in zip(links(K, name), studs):
        b["Slide"] = [0, -s, 0]


def pane(W, a, b, sa, sb, cut, col, nu, nv, web=None, belly=0.6, sag=0.16, q0=0.05, th=0.07, root=None):
    """a skin between two chains, from the root outward: a, b = their paths, sa, sb = their links, cut(v) = how far out it reaches between them (v = 0 at a),
    col(q, u, v) = its colour (q = the share of the finger), root = the bone that holds its upper edge. Returns fn, tie, so that light can lie on it"""
    way = lambda u, v: q0 + (1 - q0) * u * cut(v)                                           # noqa: E731

    def fn(u, v):
        q = way(u, v)
        return at(a, q).lerp(at(b, q), v) + Vector((0, 0, -sag * sin(pi * v) * u))

    def tie(u, v):
        q = way(u, v)
        k = belly * sin(pi * v) * sin(pi * min(q * 0.85, 1)) ** 0.7 if web else 0
        r = (1 - smooth(0.02, 0.3, q)) * min(1, 6 * v * (1 - v)) if root else 0
        return mix(((1 - r) * (1 - k) * (1 - v), along_chain(sa, at(a, q))), ((1 - r) * (1 - k) * v, along_chain(sb, at(b, q))), ((1 - r) * k, {web: 1.0} if web else {}), (r, {root: 1.0} if root else {}))
    sheet(W, fn, tie, nu, nv, th, lambda u, v: col(way(u, v), u, v))
    return fn, tie


def sheet(W, fn, tie, nu, nv, th, col):
    ws = [tie(i / nu, j / nv) for i in range(nu + 1) for j in range(nv + 1)]
    m = nv + 1
    rim = [i * m for i in range(nu + 1)] + [nu * m + j for j in range(1, m)] + [i * m + nv for i in range(nu - 1, -1, -1)] + list(range(nv - 1, 0, -1))
    W.sheet(0, fn, nu, nv, th, col, tie=ws + ws + [ws[i] for i in rim] * 2)


def streak(W, fn, tie, pts, w, th=0.045, cls=True, col=WHITE, sec=ww.BOX, h=None, **kw):
    """a line on a skin, seen on both faces: pts = its corners as (u, v), w(q) = half its width, th = half its depth"""
    t = [tie(u, v) for u, v in pts]
    n = len(sec)
    W.tube(0, [v3(fn(u, v)) for u, v in pts], w, col, h or th, sec, sm=False, cls=cls, tie=[x for x in t for _ in range(n)] + [t[k] for k in (0, -1) for _ in range(n)], **kw)


def lames(W, path, name, r0, r1, n, body, rim, h=1.0, sec=6, d=0.0):
    """armour round a limb: n long plates that lie over each other, each with a raised rim at its far end; each stays with one bone"""
    ls = links(W.skel, name)
    path = [p + Vector((0, 0, d)) for p in path]
    rows = [(0.0, 0.82, body), (0.5, 1.06, body), (0.86, 1.2, rim), (1.0, 1.02, rim)]
    for i in range(n):
        a, b = (i - 0.05) / n, (i + 1.02) / n
        k = r0 + (r1 - r0) * (i + 0.5) / n
        w = along_chain(ls, at(path, (a + b) / 2), 0.0)
        W.bind = lambda q, w=w: w
        fat = lambda t, k=k: k * grade([(q[0], q[1]) for q in rows], t)                      # noqa: E731
        W.tube(0, [at(path, max(a + (b - a) * q[0], 0)) for q in rows], fat, lambda t, _: grade_pair([(q[0], q[2]) for q in rows], t), lambda t: h * fat(t), circle(sec, 0.5), sm=False, ramp=True)


def grade_pair(stops, t):
    """like grade() for pairs (in the shade, in the light); no run between them, so an edge stays crisp"""
    return min(stops, key=lambda q: abs(q[0] - t))[1]


def shell(W, a, b, w, th, body, rim, bow=0.0, prof=((0, 0.5), (0.22, 0.92), (0.55, 1), (0.82, 0.66), (1, 0.04))):
    """a broad carved plate from a to b with a ridge down its middle and a lighter rim"""
    a, b = v3(a), v3(b)
    n = Vector((-(b - a).y, (b - a).x, 0)) * bow
    path = [a.lerp(b, t) + n * sin(pi * t) for t, _ in prof]
    W.tube(0, path, lambda t: w * grade(list(prof), t), lambda t, s: rim if s in (0, 2 / 6) or t > 0.95 else body, lambda t: th * (1 - 0.45 * t), SHELL, sm=False, ramp=True)


def horn(W, e, t, length, r, col, turn=1, curl=0.42, sec=6, **kw):
    """a hooked claw from e along t"""
    s = Vector((t.y, -t.x, 0)) * turn
    pts = [e - t * 0.16, e + t * length * 0.36 + s * 0.02 * length, e + t * length * 0.7 + s * 0.14 * length, e + t * length * 0.92 + s * 0.3 * length, e + t * length + s * curl * length]
    W.tube(0, pts, lambda q: r * (1 - q ** 1.3) + 0.012, col, sec=sec, sm=False, **kw)


def heart(W, wide, vs, d0, d1):
    """the light on his back: each side draws its half of one long cut stone; vs = its upper end, its middle, its lower end, d0, d1 = its foot and its face"""
    W.stiff("0_1")
    a, b, c = vs
    W.put(0, [(0, a, d0), (wide * 0.5, b, d0), (0, c, d0), (0, b, d1), (wide * 0.22, b, d1 - 0.05)], [(0, 1, 4), (0, 4, 3), (1, 2, 4), (4, 2, 3), (0, 3, 2), (0, 2, 1)], WHITE, cls=True)


def back_plate(shoulders, body, rim, core, r=0.4):
    """what carries the wings: three plates down his spine on a core of light, and a cup round every shoulder"""
    g = Geo()
    S0 = fw.S0
    for k in (0, 1, -1):
        W = ww.Wing("Mount", lambda q, k=k or 1: Vector((q[0] * k, q[2], q[1])), {}, (60, 40, 80))
        if k:
            for i, s in enumerate(shoulders):
                q = r * (1 - 0.14 * i)
                lathe(W, g, (s.x, s.y, 0), [(q * 1.15, -0.1), (q * 1.15, S0 + s.z - 0.42), (q * 0.8, S0 + s.z - 0.3)], body, 6, sm=False, ramp=True)
        else:
            low = min(s.y for s in shoulders)
            W.ball(g, (0, (0.3 + low) / 2 - 0.25, -0.02), 0.62, core, (0.8, 1.0, 0.32), 5, 8, sm=False)
            for i, (z, w) in enumerate(((0.42, 0.56), (-0.12, 0.5), (-0.66, 0.4))):
                rows = [(z, w * 0.5, 0.1), (z - 0.16, w, 0.2), (z - 0.5, w * 0.86, 0.24), (z - 0.78, w * 0.16, 0.2)]
                vs = [(x * b, y, e) for y, b, d in rows for x, e in ((-1, 0.02), (0, -0.08), (1, 0.02), (0.55, d + 0.02 * i), (0, d + 0.1 + 0.02 * i), (-0.55, d + 0.02 * i))]
                fs = [(j * 6 + c, j * 6 + (c + 1) % 6, j * 6 + 6 + (c + 1) % 6, j * 6 + 6 + c) for j in range(3) for c in range(6)] + [(5, 4, 3, 2, 1, 0), (18, 19, 20, 21, 22, 23)]
                W.put(g, vs, fs, [rim if j in (0, 3) or c in (0, 2) else body for j in range(4) for c in range(6)], ramp=True)
    for v in g.v:                                   # above the shoulders it stays behind the back: nothing shows beside the neck from in front
        if v.z > vw.UT.z + 0.78 and v.y < -0.11:
            v.y = 0.1 * v.y - 0.1
    return g


# ------------------------------------------------------------------------------------------------ T16
DAWN = [(0.0, (255, 246, 214)), (0.16, (255, 220, 116)), (0.34, (255, 150, 52)), (0.5, (246, 52, 92)), (0.7, (176, 22, 146)), (0.88, (76, 14, 128)), (1.0, (44, 10, 96))]
PEARL = ((226, 168, 112), (255, 252, 240))
ORE = ((170, 82, 18), (255, 218, 100))

# every wing: name, shoulder, Spread, Tuck, lag, gain, arm [(joint, angles, length)], fingers [(angles of each link, lengths, how far they slide shut)], size of
# its parts, corners of its skins, plates [arm ..., front finger], shells over the roots of the skins [(angle when drawn, length)]
SERAPH = [
    ("A", (0.42, 0.24, 0.2), (-11, 6, 0), (3, 22, -10), 0.0, 0.9, [("Arm", (40, 16, -8), 1.6), ("Elbow", (58, 81, 104), 2.6), ("Wrist", (34, -18, -72), 0.4)],
     [([(44, -14, -62), (30, -27, -80), (12, -42, -98)], (2.3, 2.0, 1.7), (0.1, 1.35, 1.4)), ([(13, -37, -78), (0, -47, -91), (-14, -58, -104)], (2.2, 1.9, 1.6), (0, 1.62, 1.52)),
      ([(-19, -60, -95), (-32, -68, -98)], (2.3, 2.1), (0, 1.3))], 1.0, (7, 6), (3, 4, 5), ((-22, 2.3), (-44, 2.3), (-68, 2.0))),
    ("B", (0.42, -0.2, 0.42), (0, 4, 0), (3, 20, -10), 0.055, 0.75, [("Wrist", (10, 38, 67), 1.5)],
     [([(22, -16, -64), (11, -28, -78), (-3, -40, -91)], (1.6, 1.4, 1.2), (0.1, 0.95, 0.95)), ([(-6, -40, -80), (-19, -50, -91)], (1.8, 1.6), (0, 1.15)), ([(-30, -59, -84), (-40, -66, -86)], (1.5, 1.3), (0, 0.6))], 0.8, (5, 5), (2, 4),
     ((-36, 1.8), (-58, 1.6))),
    ("C", (0.42, -0.62, 0.58), (10, 2, 0), (0, 16, -12), 0.11, 0.6, [("Wrist", (0, 42, 80), 0.95)],
     [([(-26, -44, -71), (-38, -54, -86)], (1.4, 1.25), (0, 0.95)), ([(-54, -65, -79), (-66, -72, -81)], (1.05, 0.9), (0, 0.4))], 0.56, (5, 5), (2, 3), ((-58, 1.35),)),
]


def sabre(W, e, t, s, L, k):
    """a carved claw from e along t, bent to the side s (the owner, 27 December, about the plain cones that were here: "add more details"): a stepped gold root with
    two prongs, a blade with a bevel, a ridge and a gold spine, a barb where it leaves the root, a burning edge and a vein of light in its broad side"""
    mid = lambda q: e + t * (L * q) + s * (0.24 * L * q * q)                               # noqa: E731
    side = lambda q: Vector((-(t + s * 0.48 * q).y, (t + s * 0.48 * q).x, 0)).normalized() * (1 if Vector((-t.y, t.x, 0)).dot(s) < 0 else -1)     # away from the bend: there it cuts      # noqa: E731
    up = Vector((0, 0, 1))
    # the way along it, the half width on the edge's side, on the spine's side, the height of the ridge
    rows = [(0.05, 0.17, 0.15, 0.13), (0.13, 0.22, 0.2, 0.17), (0.18, 0.5, 0.27, 0.19), (0.42, 0.42, 0.28, 0.17), (0.72, 0.29, 0.21, 0.12), (1.0, 0.012, 0.012, 0.012)]
    vs, fs, cs = [], [], []
    for q, a, b, h in rows:
        o, n = mid(q), side(q)
        vs += [o + n * (x * k) + up * (z * k) for x, z in ((a, 0), (0.42 * a, 0.6 * h), (-0.2 * b, h), (-b, 0.4 * h), (-b, -0.4 * h), (-0.2 * b, -h), (0.42 * a, -0.6 * h))]
    m = 7
    for i in range(len(rows) - 1):
        for j in range(m):
            fs.append((i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j))
            cs.append((HOT, PEARL, FLANK[i], ORE, FLANK[i], PEARL, HOT)[j])
    fs += [tuple(reversed(range(m))), tuple(range(len(vs) - m, len(vs)))]
    cs += [ORE, HOT]
    W.put(0, vs, fs, cs, ramp=True, each=True)
    edge = [(q, a) for q, a, b, h in rows[2:]]
    W.tube(0, [mid(q) + side(q) * (a * k) for q, a in edge], lambda q: k * 0.06 * (1 - 0.8 * q), WHITE, lambda q: k * 0.05 * (1 - 0.8 * q), DIAMOND, sm=False, cls=True)
    W.tube(0, [mid(q) + side(q) * ((0.21 * a - 0.1 * b) * k) + up * ((0.82 * h + 0.012) * k) for q, a, b, h in ((0.24, 0.48, 0.27, 0.185), *rows[3:5])], lambda q: k * 0.06 * (1 - 0.8 * q), WHITE, k * 0.03, DIAMOND, sm=False, cls=True)
    W.tube(0, [e + t * (x * k) for x in (-0.3, -0.06, 0.1, 0.16, 0.34)], lambda q: k * grade([(0, 0.1), (0.37, 0.25), (0.62, 0.27), (0.72, 0.2), (1, 0.22)], q), ORE, None, 6, sm=False, ramp=True)
    for x in (1, -1) if k == 1 else ():             # the prongs hold the blade at its shoulders (on the great wing: on the others nobody sees them)
        n = side(0) * x
        W.gem(0, e + t * (0.04 * k) + n * (0.2 * k), e + t * (0.8 * k) + n * ((0.36 if x > 0 else 0.22) * k), 0.09 * k, ORE, 4, 0.35, 0.6, 0.8, turn=0, deep=1.6, ramp=True)


@pair("FirstLightWings", tier=16, style="seraph", tune=dict(Each=0.06, Act=dict(Flick=0.45)), tint=(110, 14, 96), glow=(255, 200, 96))
def seraph(K, W):
    skin = lambda q, u, v: grade(DAWN, q * 0.9 + 0.1 * u + 0.03)                              # noqa: E731
    for wid, at_, spread, tuck, lag, gain, arm, fingers, k, (nu, nv), count, cover in SERAPH:
        S = K.wing(wid, at_, spread, tuck, lag, gain)
        up, n = S, len(fingers)
        for ch, a, l in arm:
            up = K.bone(wid + ch, up, ch, a, l)["Name"]
        J = K.by[up]["Head"] if wid == "A" else K.by[up]["Tail"]
        f = [K.finger(f"{wid}{i}", up, a, l, i / (n - 1), at_=J, d=J.z - 0.03 * i) for i, (a, l, _) in enumerate(fingers)]
        F = [links(K, f"{wid}{i}") for i in range(n)]
        for i, (_, _, s) in enumerate(fingers):
            shut(K, f"{wid}{i}", *s)
        cut = lambda v: 1 - 0.27 * sin(pi * v ** 0.85) ** 0.9                                  # noqa: E731
        for i in range(n - 1):
            web = K.web(f"{wid}Web{i}", up, f"{wid}{i}_1", f"{wid}{i + 1}_1", slide=(0, 0, -0.2))["Name"] if wid == "A" else None
            fn, tie = pane(W, f[i], f[i + 1], F[i], F[i + 1], cut, skin, nu, nv, web)
            hem = [(1.0, j / nv) for j in range(nv + 1)]                                     # the hem burns: one line of light from claw to claw
            streak(W, fn, tie, hem, lambda q: 0.075 * k, sec=DIAMOND, h=lambda q: 0.075)
            for v in (0.3, 0.68) if wid == "A" else (0.5,):     # rays of the rising sun, out of the root
                streak(W, fn, tie, [(0.1, 0.5 + 0.5 * (v - 0.5)), (0.45, v), (0.88, v)], lambda q: k * 0.14 * (1 - q) + 0.012, th=0.05)
        b = K.by[wid + arm[min(1, len(arm) - 1)][0]]                                           # the heel: from the last finger to the arm
        pane(W, f[-1], [J, b["Head"]], F[-1], [b], lambda v: 1 - 0.4 * sin(pi * v), lambda q, u, v: grade(DAWN, q * 0.8 + 0.06), 4, 4, q0=0.08)
        for i in range(n):
            r = k * (0.32, 0.16, 0.15)[i]
            if i == 0:                              # the front finger wears the armour
                lames(W, f[0], f"{wid}0", r, r * 0.55, count[-1], PEARL, ORE, 0.85, 5)
            else:
                W.chain(f"{wid}{i}")
                W.tube(0, [at(f[i], t / 4) for t in range(5)], lambda t: r * (1 - 0.5 * t), PEARL, sec=5, sm=False, ramp=True)
            W.stiff(F[i][-1]["Name"])               # the claw: a carved sabre in a gold root
            e, t = f[i][-1], (f[i][-1] - f[i][-2]).normalized()
            s = Vector((t.y, -t.x, 0))
            sabre(W, e, t, s, (2.5, 2.15, 1.75)[i] * k, k)
        for (ch, a, l), m in zip(arm[:2], count):
            q = K.by[wid + ch]
            lames(W, [q["Head"], q["Tail"]], wid + ch, 0.38 * k, 0.3 * k, m, PEARL, ORE, d=0.1)
        for i, (a, l) in enumerate(cover):          # broad plates of white gold over the roots of the skins
            W.stiff(F[min(i, n - 1)][0]["Name"])
            c = Vector((cos(rad(a)), sin(rad(a)), 0))
            shell(W, J + c * 0.1 + Vector((0, 0, 0.24 - 0.04 * i)), J + c * l + Vector((0, 0, 0.16 - 0.04 * i)), 0.56 * k, 0.17, PEARL, ORE, 0.04)
        W.stiff(b["Name"])                          # the wrist: a crest of white gold round a drop of light
        t = (b["Tail"] - b["Head"]).normalized()
        if wid == "A":                              # (a horn on the smaller ones would stick into the wing that lies over them)
            horn(W, J + Vector((0, 0, 0.12)), t, 1.6 * k, 0.36 * k, lambda q, _: ORE if q > 0.7 else PEARL, 1, 0.55, ramp=True)
        lathe(W, 0, (*J.xy, J.z), [(0.3 * k, -0.2), (0.48 * k, 0.0), (0.48 * k, 0.3), (0.28 * k, 0.42)], ORE, 6, sm=False, ramp=True)
        W.gem(0, J + Vector((0, 0, 0.42 * k + 0.04)) - t * 0.42 * k, J + Vector((0, 0, 0.42 * k + 0.04)) + t * 0.6 * k, 0.22 * k, WHITE, 4, 0.4, 0.5, 0.98, turn=0, deep=0.8, cls=True)
    heart(W, 0.7, (0.4, -0.25, -1.2), 0.24, 0.62)
    return back_plate([w["At"] for w in K.wings], PEARL, ORE, (255, 214, 120))


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for tid in [a for a in argv if a in fw.PAIRS] or list(fw.PAIRS):
        fw.build(tid)
