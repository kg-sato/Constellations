"""Rainbow Wings (tier 2) on the folding skeleton of fold_wings.py: a fairy butterfly, two large round lobes a side with a soft
scalloped hem, each lobe a rainbow of three thick shells, on strong arms of pearl that end in a curl. They fold like petals: each lobe shuts along its
ribs and turns back behind him.
python tools/art/turn.py tools/art/fold_prism.py PrismFeathers      (docs/WING_RIG.md; set VW_OUT_ROOT to a scratch folder)
Fan, cut_out, strip and back_plate are also used by fold_galaxy.py and fold_astral.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fold_wings as fw  # noqa: E402
from fold_wings import *  # noqa: E402,F403
from fold_wings import pair, mix, mixc, smooth, at, along_chain, lathe, v3, Geo, ww, vw, S0  # noqa: E402
from math import atan2  # noqa: E402

fw.PAIRS.clear()
WHITE = (255, 255, 255)


def ext(path, q):
    """a point a share q along a path, straight on past its end"""
    return at(path, q) if q <= 1 else path[-1] + (path[-1] - path[-2]).normalized() * (q - 1) * sum((b - a).length for a, b in zip(path, path[1:]))


def run(stops, t):
    """a colour a share t along a row of colours"""
    t = min(max(t, 0), 1) * (len(stops) - 1)
    i = min(int(t), len(stops) - 2)
    return mixc(stops[i], stops[i + 1], t - i)


def bow(path, times=2):
    """a path with its corners rounded off; both ends stay"""
    for _ in range(times):
        path = [path[0]] + [a.lerp(b, k) for a, b in zip(path, path[1:]) for k in (0.25, 0.75)][1:-1] + [path[-1]] if len(path) > 2 else path
    return path


class Fan:
    """the skin over a fan of ribs. s = which rib (1.5 = half way between the second and the third), q = the share along them, 1 at their ends.
    arms: for each gap the bone its inner edge lies on, where two ribs do not begin in one point (None = they do)"""
    def __init__(self, K, ribs, webs, belly=0.15, puff=0.6, d=0.0, arms=None):
        self.webs, self.belly, self.puff, self.d = webs, belly, puff, d
        self.paths = [bow(K.path(n)) for n in ribs]
        self.links = [[b for b in K.list if b["Name"].rsplit("_", 1)[0] == n] for n in ribs]
        self.n = len(ribs) - 1
        self.arms = arms or [None] * self.n

    def cell(self, s):
        i = min(max(int(s), 0), self.n - 1)
        return i, s - i

    def __call__(self, q, s, d=0.0):
        i, v = self.cell(s)
        A, B = self.paths[i], self.paths[i + 1]
        a, b = ext(A, q) - A[0], ext(B, q) - B[0]
        ra, rb = a.xy.length, b.xy.length
        if min(ra, rb) < 0.05:
            p = a.lerp(b, v)
        else:                                       # round, not straight, from rib to rib
            w, r = atan2(a.y, a.x) * (1 - v) + atan2(b.y, b.x) * v, ra + (rb - ra) * v
            p = Vector((r * cos(w), r * sin(w), a.z + (b.z - a.z) * v))
        return A[0].lerp(B[0], v) + p + Vector((0, 0, self.d + d - self.belly * sin(pi * v) * min(q, 1)))

    def tie(self, q, s):
        i, v = self.cell(s)
        web = self.webs and self.webs[i]
        k = self.puff * sin(pi * v) * sin(pi * min(q * 0.8, 1)) ** 0.7 if web else 0
        root = (1 - smooth(0.0, 0.3, q)) * sin(pi * v) ** 0.5 if self.arms[i] else 0
        return mix(((1 - k) * (1 - root) * (1 - v), along_chain(self.links[i], ext(self.paths[i], min(q, 1)))), ((1 - k) * (1 - root) * v, along_chain(self.links[i + 1], ext(self.paths[i + 1], min(q, 1)))),
                   *([(k * (1 - root), {web: 1.0})] if k else []), *([(root, {self.arms[i]: 1.0})] if root else []))

    def skin(self, W, edge, nu, nv, col, th=0.07, q0=0.04, d=0.0, **kw):
        """a sheet from q0 to the hem edge(s), over all ribs; col(u, s)"""
        S = lambda v: self.n * v                                                            # noqa: E731
        Q = lambda u, v: q0 + (edge(S(v)) - q0) * u                                         # noqa: E731
        ws = [self.tie(Q(i / nu, j / nv), S(j / nv)) for i in range(nu + 1) for j in range(nv + 1)]
        m = nv + 1
        rim = [i * m for i in range(nu + 1)] + [nu * m + j for j in range(1, m)] + [i * m + nv for i in range(nu - 1, -1, -1)] + list(range(nv - 1, 0, -1))
        W.sheet(0, lambda u, v: self(Q(u, v), S(v), d), nu, nv, th, lambda u, v: col(u, S(v)), tie=ws + ws + [ws[i] for i in rim] * 2, **kw)

    def line(self, W, qs, w, col, h=None, d=0.0, sec=6, **kw):
        """a cord on the skin through the places [(q, s)]"""
        strip(W, [self(q, s, d) for q, s in qs], [self.tie(q, s) for q, s in qs], w, col, h, sec, **kw)


def opened(K):
    """f(point, {bone: weight}) -> where that corner lies in the open wing (without the shoulder's own turn): what has to look right there is drawn with it"""
    at_, turn = {}, {}
    R = lambda v, a: Vector((v.x * cos(a) - v.y * sin(a), v.x * sin(a) + v.y * cos(a), v.z))                 # noqa: E731
    for b in K.list:
        up = K.by.get(b["Parent"])
        at_[b["Name"]] = at_[b["Parent"]] + R(b["Head"] - up["Head"], turn[b["Parent"]]) if up else b["Head"]
        turn[b["Name"]] = rad(b["A"][0] - b["A"][1])
    return lambda p, tie: sum((x * (at_[b] + R(p - K.by[b]["Head"], turn[b])) for b, x in tie.items()), Vector())


def cut_out(K, fan, points, flap=0.0, shoulder=None):
    """the skin's edge drawn as one line for the OPEN wing: points = its way from the end of the first rib to the end of the last one (flap: they are
    given as they lie with the shoulder's own flap). -> far(q, s) = a place of the skin in the open wing; hem(s) = the share q at which it meets that line"""
    there, S = opened(K), shoulder or K.wings[0]["At"]
    far = lambda q, s: there(fan(q, s), fan.tie(q, s))                                      # noqa: E731
    c, d = cos(rad(-flap)), sin(rad(-flap))
    ring = [Vector((S.x + (x - S.x) * c - (y - S.y) * d, S.y + (x - S.x) * d + (y - S.y) * c, 0)) for x, y in points]
    side = lambda s: [far(i / 12, s) for i in range(13)]                                    # noqa: E731
    shape = [p.xy for p in side(0) + bow([far(1, 0)] + ring + [far(1, fan.n)], 3) + side(fan.n)[::-1]]

    def inside(p):
        hit = False
        for a, b in zip(shape, shape[1:] + shape[:1]):
            if (a.y > p.y) != (b.y > p.y) and p.x < a.x + (b.x - a.x) * (p.y - a.y) / (b.y - a.y):
                hit = not hit
        return hit

    def edge(s):
        lo, hi = 0.6, 1.5
        for _ in range(14):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if inside(far(m, s)) else (lo, m)
        return lo
    N = 12 * fan.n
    table = [1.0] + [edge(i / 12) for i in range(1, N)] + [1.0]

    def hem(s):
        i = min(int(s * 12), N - 1)
        return table[i] + (table[i + 1] - table[i]) * (s * 12 - i)
    return far, hem


def strip(W, pts, ties, w, col, h=None, sec=6, **kw):
    """a tube whose every ring has bones of its own"""
    m = sec if isinstance(sec, int) else len(sec)
    W.tube(0, pts, w, col, h, sec, tie=[t for t in ties for _ in range(m)] + [t for t in (ties[0], ties[-1]) for _ in range(m)], **kw)


def curl(e, t, r, turns=1.15, n=10):
    """the way of a soft curl that leaves e in the direction t and rolls in, r = its size"""
    pts, a, p = [], atan2(t.y, t.x), Vector(e)
    for i in range(n + 1):
        pts.append(p.copy())
        k = i / n
        a += 2 * pi * turns / n * (0.35 + 1.3 * k)
        p = p + Vector((cos(a), sin(a), 0)) * 2 * pi * turns * r * (1.15 - k) / n
    return pts


def back_plate(tint, draw):
    """the still plate on his back: draw(W, geo, s) for the middle (s 0) and mirrored for each side (1, -1), in points (u, v, depth behind the Root; his skin is at -0.12)"""
    g = Geo()
    for s in (0, 1, -1):
        draw(ww.Wing("Mount", lambda q, k=s or 1: Vector((q[0] * k, q[2], q[1])), {}, tint), g, s)
    for v in g.v:                                   # above the shoulders it stays behind the back: nothing shows beside the neck from in front
        if v.z > vw.UT.z + 0.78 and v.y < -0.11:
            v.y = 0.1 * v.y - 0.1
    return g


PINK, ORANGE, YELLOW, GREEN, CYAN, BLUE, VIOLET = (246, 34, 128), (255, 124, 40), (255, 206, 40), (34, 200, 116), (24, 178, 250), (62, 84, 246), (122, 32, 214)
PEARL, PEARL2, DEEP = (238, 222, 250), (178, 142, 236), (52, 12, 124)


@pair("PrismFeathers", tier=2, style="moth", tune=dict(Hz=2.0, Amp=0.9, Step=2, Act=0.6), tint=(90, 30, 170), glow=(255, 236, 252))
def prism(K, W):
    """few, large and strong (the owner, on the old pair: "The feathers look to weak ... go for something more abstract"): each lobe is a rainbow, three thick
    shells one on the other, pink outside and violet at the heart, on one strong arm"""
    A = K.wing("A", (0.42, 0.12, 0.2), spread=(-18, 3, 0), tuck=(42, 48, -20), gain=0.8)       # it rests like a butterfly: held up and half open behind his back, so that its colours show in the hub
    B = K.wing("B", (0.42, -0.5, 0.0), spread=(6, 16, -18), tuck=(16, 44, -20), lag=0.08, gain=0.5)
    K.finger("F1", A, [(68, 27, 27), (48, 13, 13)], (2.5, 2.1), 0.0, d=0.2)
    K.finger("F2", A, [(29, 1, 1), (22, -5, -5)], (2.7, 2.5), 0.5, d=0.16)
    K.finger("F3", A, [(-8, -23, -23), (-13, -27, -27)], (1.95, 1.75), 1.0, d=0.12)
    K.finger("G1", B, [(-22, -27, -27), (-28, -31, -31)], (1.7, 1.5), 0.0, d=-0.02)
    K.finger("G2", B, [(-68, -54, -54), (-70, -56, -56)], (1.7, 1.5), 1.0, d=-0.04)
    K.web("WebA1", "F2_1", "F1_1", "F2_1")
    K.web("WebA2", "F2_1", "F2_1", "F3_1")
    K.web("WebB1", "G1_1", "G1_1", "G2_1")
    up, low = Fan(K, ("F1", "F2", "F3"), ("WebA1", "WebA2"), 0.12), Fan(K, ("G1", "G2"), ("WebB1",), 0.12)
    _, round_ = cut_out(K, up, [(3.4, 4.2), (4.6, 4.25), (5.6, 3.5), (6.15, 2.25), (6.15, 0.85), (5.5, -0.35), (4.5, -0.9)], -10)
    _, round2 = cut_out(K, low, [(3.7, -2.15), (3.65, -3.1), (3.0, -3.85), (2.1, -3.95)], 0, K.wings[1]["At"])
    for fan, edge, waves, dots in ((low, round2, 2, 0.13), (up, round_, 3, 0.17)):
        n, nv = fan.n, 6 * waves
        hem = lambda s, edge=edge, n=n, waves=waves: edge(s) * (0.93 + 0.1 * abs(sin(pi * waves * s / n)) ** 0.75)      # large soft waves, the same number in every shell      # noqa: E731
        for q0, q1, d, w, cs in ((0.6, 1.0, 0.0, 0.1, ((255, 150, 40), mixc(ORANGE, PINK, 0.45), PINK)), (0.33, 0.7, 0.16, 0.065, (GREEN, mixc(GREEN, YELLOW, 0.5), YELLOW)), (0.04, 0.42, 0.32, 0.065, (DEEP, VIOLET, BLUE, CYAN))):
            fan.skin(W, lambda s, k=q1: hem(s) * k, len(cs) - 1, nv, lambda u, s, cs=cs: run(cs, u), 0.15, q0, d=d)
            way = [(hem(n * i / nv) * q1, n * i / nv) for i in range(nv + 1)]
            way += [(hem(n) * (q1 + (max(q0, 0.12) - q1) * i / 3), n) for i in (1, 2, 3)]        # and back along the lobe's lower side
            fan.line(W, way, lambda t, w=w: w * 1.15 * min(1, 0.25 + 9 * t, 0.25 + 9 * (1 - t)), PEARL, None, d=d, sec=4)
        for i in range(waves):                      # one drop of light in every wave
            s0 = n * (i + 0.5) / waves
            fan.line(W, [(0.84 * hem(s0) + 0.09 * x, s0) for x in (-1.15, -0.75, -0.3, 0.15, 0.55, 0.85, 1)], lambda t, r=dots: 0.012 + r * sin(pi * t ** 1.35) ** 0.75, WHITE, 0.06, d=0.09, sec=4, cls=True)

    for name, fan, i, r0, r1 in (("F1", up, 0, 0.36, 0.14), ("G1", low, 0, 0.24, 0.1)):
        W.chain(name)
        p = [q + Vector((0, 0, 0.12)) for q in fan.paths[i]]
        W.tube(0, [at(p, j / 7) for j in range(8)], lambda t, r0=r0, r1=r1: r0 + (r1 - r0) * t, lambda t, a: mixc(PEARL2, PEARL, smooth(-0.5, 0.5, sin(2 * pi * a))), sec=7)
        u = (p[-1] - p[-2]).normalized()            # each arm ends in a curl of pearl
        W.tube(0, [p[-1] - u * 0.2] + curl(p[-1], u, r1 * 3.2), lambda t, r1=r1: r1 * (1.05 - 0.45 * t), PEARL, sec=5)

    def shell(M, g, s):
        if s:
            M.ball(g, (0.42, 0.12, S0 + 0.16), 0.38, PEARL2, (1, 1, 0.9), 5, 9)
            M.ball(g, (0.42, -0.5, S0 - 0.02), 0.28, PEARL2, (1, 1, 0.9), 5, 9)
        else:
            M.ball(g, (0, -0.2, -0.06), 0.62, PEARL, (0.95, 1.1, 0.34), 5, 12)
            M.gem(g, (0, -0.62, 0.17), (0, 0.24, 0.17), 0.24, lambda v: run([VIOLET, CYAN, GREEN, YELLOW, PINK], (v.y + 0.6) / 0.85), 6, 0.4, 0.75, 0.6)
    return back_plate((90, 30, 170), shell)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for tid in [a for a in argv if a in fw.PAIRS] or list(fw.PAIRS):
        fw.build(tid)
