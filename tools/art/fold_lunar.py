"""T5 Lunar Crystal Wings (LunarShards) on the folding skeleton: a silver bow a side that starts at his back and sweeps up and out as the wing's leading edge, with crystal blades
that fan out of it, the longest at the outside; they swing along it and lie over each other, so that a thin sickle is left. (Until 27 December it was a round moon on a long arm; the owner: "too circlish and too far apart".)
VW_OUT_ROOT=qa/tmp/wings/LunarShards python tools/art/turn.py tools/art/fold_lunar.py LunarShards          (how: docs/WING_RIG.md)"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fold_wings as fw  # noqa: E402
from fold_wings import *  # noqa: E402,F403
from fold_wings import pair, mixc, along_chain, smooth, at, v3, rad, sin, cos, pi, S0, Geo, circle, lathe, WHITE  # noqa: E402

fw.PAIRS.clear()

NIGHT, BLUE, ICE, MOON = (36, 40, 122), (92, 128, 232), (170, 210, 255), (240, 250, 255)
SILVER, STEEL = (206, 216, 234), (108, 118, 156)
UP, LOW = Vector((-0.9, 4.4, 0)), Vector((-0.25, -1.75, 0))                     # the bow's horns, seen from the wrist
LONG = (4.05, 4.15, 3.95, 3.6, 3.1, 2.55, 2.0, 1.45)                              # the crystal blades, from the wing's tip to his back: long outside, short inside
FAN = (76, -44)                                 # where the first and the last of them point when the bow stands upright
PANES = len(LONG)                               # they all fold down along the bow, like a hand fan
LAYER, ORDER = 0.15, (0, 1, 3, 4, 2)            # studs between two panes that come to lie over each other; no more than five ever do


def turn(p, a, o=Vector()):
    p = v3(p) - o
    return o + Vector((p.x * cos(rad(a)) - p.y * sin(rad(a)), p.x * sin(rad(a)) + p.y * cos(rad(a)), p.z))


def arc(a, m, b):
    """the circle through three places -> f(share of the way from a to b)"""
    (ax, ay), (mx, my), (bx, by) = a.xy, m.xy, b.xy
    d = 2 * (ax * (my - by) + mx * (by - ay) + bx * (ay - my))
    c = Vector((((ax * ax + ay * ay) * (my - by) + (mx * mx + my * my) * (by - ay) + (bx * bx + by * by) * (ay - my)) / d, ((ax * ax + ay * ay) * (bx - mx) + (mx * mx + my * my) * (ax - bx) + (bx * bx + by * by) * (mx - ax)) / d, 0))
    r = (a - c).length
    f = lambda p: math.atan2(p.y - c.y, p.x - c.x)                                          # noqa: E731
    a0, a1 = f(a), f(b)
    return lambda t: c + Vector((r * cos(a0 + (a1 - a0) * t), r * sin(a0 + (a1 - a0) * t), 0))


@pair("LunarShards", tier=5, style="owl", tune=dict(Step=0.5, Poses=dict(Run=[14, 0, -14, 0.62, 0.62, 0.7, 0.72, 0, 6, 10, 0, 0.7])), tint=(58, 62, 150), glow=(190, 226, 255))
def lunar(K, W):
    A = K.wing("A", (0.42, 0.12, 0.2), spread=(-3, 0, 0), tuck=(18, 55, -24), gain=0.7)
    K.bone("Arm", A, "Arm", (4, 15, 10), 1.05)       # (that it stands higher when half open is what lifts large wings off the ground: WingRig, `lifted`)
    K.bone("Fore", "Arm", "Elbow", (4, 15, 10), 0.85, slide=(0, -0.6, 0))          # the arm is a rod in a sleeve: shut, the bow comes close to his back
    C = K.by["Fore"]["Tail"].copy()
    C.z = 0.3
    TILT = (-48, -30, -10)                        # how the bow leans: spread it is the leading edge, up and out; tucked it stands along his back
    K.bone("Hand", "Fore", "Wrist", TILT, 0.6)
    inner = arc(UP, Vector((0, 0.15, 0)), LOW)
    lean = lambda p: C + turn(p, TILT[1])                                                    # noqa: E731
    mid = min((t / 200 for t in range(201)), key=lambda t: inner(t).length)                 # the bow's place at the wrist, as a share from the upper horn to the lower
    KNEE = (0.49 * mid, mid + 0.51 * (1 - mid))   # each half of the bow is two links

    def away(t):
        """straight out from the bow, toward the crystals"""
        d = (inner(t - 0.02) - inner(t + 0.02)).normalized()
        return Vector((d.y, -d.x, 0))
    bow = {}
    for n, ts in (("Up", (mid, KNEE[0], 0.0)), ("Low", (mid, KNEE[1], 1.0))):
        q = [inner(t) for t in ts]
        ang = [math.degrees(math.atan2((b - a).y, (b - a).x)) for a, b in zip(q, q[1:])]
        K.finger(n, "Hand", [tuple(a + t for t in TILT) for a in ang], [(b - a).length for a, b in zip(q, q[1:])], 0.0 if n == "Up" else 1.0, at_=lean(q[0]), d=C.z, soft=0.6)
        bow[n] = K.path(n)

    # the panes: a fan of pointed blades when it is open. Each turns round its foot on the bow
    lo, hi, n = 0.1, 0.9, PANES

    def rib(i, share):
        """a place on the middle line of blade i (or of the one that would come before the first or after the last)"""
        t, a, k = lo + (hi - lo) * (i + 0.5) / n, rad(FAN[0] + (FAN[1] - FAN[0]) * i / (n - 1)), min(max(i, 0), n - 1)
        return inner(t) + Vector((cos(a), sin(a), 0)) * (LONG[k] * share)
    for i in range(n):
        a, b = lo + (hi - lo) * i / n, lo + (hi - lo) * (i + 1) / n
        foot, ax = (inner(a) + inner(b)) / 2, FAN[0] + (FAN[1] - FAN[0]) * i / (n - 1)
        q = [inner(a), rib(i, 0.8 if i else 0.6).lerp(rib(i - 1, 0.8 if i else 0.6), 0.53 if i else 0.36), rib(i, 1), rib(i, 0.74).lerp(rib(i + 1, 0.74), 0.53), inner(b)]       # side by side they close the fan; their points stand free
        far = q[2]
        t = (a + b) / 2
        along = inner(t + 0.04) - inner(t - 0.04)
        shut = math.degrees(math.atan2(along.y, along.x)) + 9
        fold = shut - ax
        third = fold / 4
        link = "Up_2" if t < KNEE[0] else "Up_1" if t < mid else "Low_1" if t < KNEE[1] else "Low_2"
        d = C.z - 0.02 - LAYER * ORDER[i % 5]
        P = lean(foot)
        K.finger(f"P{i}", link, [(ax + TILT[0], ax + third + TILT[1], shut + TILT[2])], [(far - foot).length - 0.5], i / (n - 1), at_=Vector((P.x, P.y, d)), d=d, soft=0.7)
        K.by[f"P{i}_1"]["Slide"] = [0, -max(LONG[i] - 3.7, 0), 0]                            # shut, the long ones draw up behind the bow
        W.stiff(f"P{i}_1")
        q[0], q[4] = foot.lerp(q[0], 0.8), foot.lerp(q[4], 0.8)
        pane(W, [turn(p, third, foot) for p in q], lean, d)
        W.stiff(link)                           # the pin it turns on, through the bow
        lathe(W, 0, (P.x, P.y, 0), [(0.06, d - 0.11), (0.1, d - 0.07), (0.1, C.z + 0.1), (0.07, C.z + 0.16)], NIGHT, 5, sm=False)

    # the silver bow, thick at the wrist and running out into the horns
    for nme, sgn in (("Up", 1), ("Low", -1)):
        W.chain(nme)
        ts = [mid + (0.0 - mid) * j / 6 if nme == "Up" else mid + (1.0 - mid) * j / 6 for j in range(7)]
        path = [lean(inner(t)) + Vector((0, 0, 0.26)) for t in ts]
        W.tube(0, path, lambda t: 0.44 * (1 - t) ** 0.7 + 0.03, lambda t, a: mixc(SILVER, STEEL, 0.75 if 0.3 < a < 0.7 else 0.1), lambda t: 0.2 * (1 - 0.7 * t), [(-1, 0), (-0.2, -1), (0.5, -0.8), (1, 0), (0.5, 0.8), (-0.2, 1)], sm=False)
        W.tube(0, [p + Vector((0, 0, 0.0)) for p in path[:6]], lambda t: 0.09 * (1 - 0.6 * t), WHITE, lambda t: 0.235 * (1 - 0.62 * t), 4, sm=False, cls=True)
    def wall(u, v):
        """the bow's inner side: a deep dark cheek that hides the pins; the shut panes lie outside it"""
        t = 0.05 + 0.9 * v
        w = max(1 - abs(t - mid) / (mid if t < mid else 1 - mid), 0)
        o = away(t)
        return lean(inner(t) - o * (0.1 + 0.32 * w ** 0.7)) + Vector((0, 0, 0.26 - (0.12 + 0.88 * min(1, 1.7 * w)) * u))
    chains = {n: [b for b in K.list if b["Name"].rsplit("_", 1)[0] == n] for n in bow}

    def night(u, v):
        """a row of dark crystals along the bow, a point over every pane: it covers their feet, open and shut"""
        t = lo - 0.02 + (hi - lo + 0.04) * v
        j = round(v * 2 * n)
        tip = (1.0 if j % 4 == 1 else 0.74) if j % 2 else 0.36
        x = min(max((t - lo) / (hi - lo), 0), 1) * (n - 1)
        w, ax = 1.35 * (1 - 0.045 * x) * tip, rad(FAN[0] + (FAN[1] - FAN[0]) * x / (n - 1))
        o = (away(t) + 0.7 * Vector((cos(ax), sin(ax), 0))).normalized()
        return lean(inner(t) + o * w * u) + Vector((0, 0, (0.17, 0.27, 0.13)[round(u * 2)]))

    def skin(fn, share, nu, nv, th, col):
        ws, m = [along_chain(chains["Up" if share(j / nv) < mid else "Low"], lean(inner(share(j / nv)))) for i in range(nu + 1) for j in range(nv + 1)], nv + 1
        rim = [i * m for i in range(nu + 1)] + [nu * m + j for j in range(1, m)] + [i * m + nv for i in range(nu - 1, -1, -1)] + list(range(nv - 1, 0, -1))
        W.sheet(0, fn, nu, nv, th, col, sm=False, tie=ws + ws + [ws[i] for i in rim] * 2)
    nv = 2 * n
    skin(wall, lambda v: 0.05 + 0.9 * v, 1, 12, 0.08, lambda u, v: mixc(STEEL, BLUE, 0.15 + 0.35 * u))
    skin(night, lambda v: lo + (hi - lo) * v, 2, nv, 0.07, lambda u, v: mixc(mixc(NIGHT, (24, 24, 84), 0.5), (128, 164, 250), 0.95 * u if round(v * nv) % 2 else 0.15 * u))
    W.stiff("Arm")
    s = K.by["Arm"]["Head"]
    e, up = K.by["Arm"]["Tail"], Vector((0, 0, 0.2))
    u = (e - s).normalized()
    v = Vector((-u.y, u.x, 0))
    CUT = [(-1, 0), (-0.3, -1), (0.5, -0.8), (1, 0), (0.5, 0.8), (-0.3, 1)]
    W.tube(0, [s + up * 0.4, s.lerp(e, 0.5) + up, e + up], lambda t: 0.36 - 0.04 * t, lambda t, a: mixc(SILVER, STEEL, 0.8 if 0.3 < a < 0.7 else 0.15), 0.25, CUT, sm=False)
    W.tube(0, [e + up - u * 0.16, e + up + u * 0.06], 0.42, STEEL, 0.32, CUT, sm=False)
    for a, b, ln, z in ((0.2, 0.3, 0.62, 0.16), (0.55, 0.32, 0.45, 0.2)):                           # two dark crystals grow over the sleeve, toward the wrist
        o = s.lerp(e, a) + up + Vector((0, 0, z))
        W.gem(0, o, o + u * ln + v * b * 0.5, 0.17, lambda p, o=o, ln=ln: mixc(NIGHT, BLUE, min((v3(p) - o).length / ln, 1)), 6, 0.2, 0.6, 0.9)
    W.stiff("Fore")
    W.tube(0, [e + up - u * 0.1, Vector((C.x, C.y, 0.4))], 0.24, STEEL, 0.17, CUT, sm=False)
    W.stiff("Hand")                             # the moonstone in its setting, four claws hold it
    lathe(W, 0, (C.x, C.y, 0), [(0.3, 0.1), (0.56, 0.3), (0.56, 0.62), (0.46, 0.76)], SILVER, 10, sm=False)
    lathe(W, 0, (C.x, C.y, 0), [(0.42, 0.7), (0.42, 0.8), (0.34, 0.84)], NIGHT, 10, sm=False)
    W.ball(0, (C.x, C.y, 0.8), 0.33, WHITE, (1, 1, 0.7), 4, 8, sm=False, cls=True)
    for i in range(4):
        a = rad(45 + 90 * i + TILT[1])
        o = Vector((C.x + 0.5 * cos(a), C.y + 0.5 * sin(a), 0.66))
        W.tube(0, [o, o + Vector((-0.1 * cos(a), -0.1 * sin(a), 0.26)), o + Vector((-0.34 * cos(a), -0.34 * sin(a), 0.36))], lambda t: 0.1 - 0.06 * t, SILVER, sec=4, sm=False, across=(-sin(a), cos(a), 0))
    return back(K.wings[0]["At"])


def pane(W, q, lean, d):
    """one cut crystal: a thin rim, facets up to a table, dark at the foot and light at the moon's edge; q = foot corner, rim corner, middle of the rim, rim corner, foot corner"""
    q = [lean(p) for p in q]
    c = sum(q, Vector()) / 5
    foot, rim = (q[0] + q[4]) / 2, q[2]
    q = [p + (c - p).normalized() * 0.05 for p in q]
    g = [p.lerp(foot.lerp(rim, 0.55), 0.42) for p in q]
    L = (rim - foot).length

    def tone(p, k=0.0):
        t = (p - foot).dot(rim - foot) / L ** 2 + k
        return mixc(mixc(mixc(NIGHT, BLUE, smooth(0.1, 0.55, t)), ICE, smooth(0.5, 0.88, t)), MOON, smooth(0.85, 1.1, t))
    vs, fs, cs = [], [], []

    def face(ps, ks):
        fs.append(tuple(range(len(vs), len(vs) + len(ps))))
        vs.extend(ps)
        cs.extend(ks)
    m = len(q)
    for s in (1, -1):
        A, B = [p + Vector((0, 0, d - p.z + s * 0.035)) for p in q], [p + Vector((0, 0, d - p.z + s * 0.1)) for p in g]
        for j in range(m):
            k = (j + 1) % m
            cut = (0.16, 0.3, -0.05, -0.16, -0.2)[j]
            r = [A[j], A[k], B[k], B[j]]
            face(r if s > 0 else r[::-1], [tone(p, cut) for p in (r if s > 0 else r[::-1])])
        r = B if s > 0 else B[::-1]
        face(r, [mixc(tone(p, 0.08), MOON, 0.12) for p in r])
    for j in range(m):
        k = (j + 1) % m
        r = [q[k] + Vector((0, 0, d - q[k].z + 0.035)), q[j] + Vector((0, 0, d - q[j].z + 0.035)), q[j] + Vector((0, 0, d - q[j].z - 0.035)), q[k] + Vector((0, 0, d - q[k].z - 0.035))]
        face(r, [mixc(tone(p, 0.2), MOON, 0.4) for p in r])
    W.put(0, vs, fs, cs)
    z = lambda p, h=0.0: Vector((p.x, p.y, d + h))                                           # noqa: E731
    W.tube(0, [z(q[1]), z(q[2]), z(q[3])], 0.045, WHITE, 0.06, 4, sm=False, cls=True)        # the moon's lit edge, and a vein of light from the foot into the table
    u = (rim - foot).normalized()
    v = Vector((-u.y, u.x, 0))
    W.plate(0, [foot + u * 0.42, foot + u * 0.3 * L + v * 0.06, foot + u * 0.72 * L, foot + u * 0.3 * L - v * 0.06], d - 0.115, d + 0.115, WHITE, 0, cls=True)


def back(S):
    """a small silver shield with a moonstone; the shoulders turn in two round caps"""
    g = Geo()
    W = fw.ww.Wing("Mount", lambda q: Vector((q[0], q[2], q[1])), {}, (58, 62, 150))
    W.plate(g, [(0.62, 0.35), (0.42, -0.5), (0, -1.05), (-0.42, -0.5), (-0.62, 0.35), (0, 0.62)], -0.3, 0.16, SILVER, 0.1)
    for s in (1, -1):
        lathe(W, g, (s * S.x, S.y, 0), [(0.3, -0.22), (0.42, -0.1), (0.42, S0 + S.z - 0.1), (0.3, S0 + S.z + 0.04)], STEEL, 8, sm=False)
    W.ball(g, (0, -0.25, 0.14), 0.26, MOON, (1, 1, 0.6), 4, 8, sm=False)
    return g


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for tid in [a for a in argv if a in fw.PAIRS] or list(fw.PAIRS):
        fw.build(tid)
