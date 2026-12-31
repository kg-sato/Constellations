"""_bare_birds1: birds with a clean painted body; feathers only on wings, tail and crest (see _bare.py). Every bird has a pattern of its own from its own theme.
round_(line)    where a place lies on a trunk or a neck: how far along its line, at which angle from the breast
rows(...)       the plumage as paint: rows of pointed crescents, clean marks that run out at both ends
mark(...)       Skin.mark with straight borders and fewer triangles; cull(...) takes away what nobody sees before the painting
thigh, leg      the coat of a thigh, its hem in points, and the bare leg from the knee down
press, girdle   what it wears lies on the skin
frame           the socket of the eye in a head without steps"""
import re
import sys

import numpy as np

import _bare as B
import _birdkit as K
import _voxel as V
from _bare import A, mix, teeth, unit
from _voxel import turn

BARE, PAINT, HAIR, ALL = {}, {}, {}, {}
run = lambda a, b, lo, hi, ax=2: lambda q, d=None: mix(a, b, np.clip((q[:, ax] - lo) / (hi - lo), 0, 1)[:, None])      # noqa: E731    a run of colour from lo to hi


def round_(line):
    """line = [(y, z), ...] in the middle plane, from the throat to the rump -> f(q): (how far along, the angle from the breast: 0 in front, + to its left, pi on the back, how far from the line)"""
    L = V.curve(A([(0, *p) for p in line]), 61)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]
    D = unit(np.gradient(L, axis=0))
    at = lambda x, t: np.stack([np.interp(t, s, c) for c in x.T], 1)                                             # noqa: E731

    def f(q):
        t = s[np.linalg.norm(q[:, None] - L[None], axis=2).argmin(1)]
        for _ in range(3):                                  # its foot on the line, without steps from one place of the line to the next
            d = unit(at(D, t))
            t = np.clip(t + ((q - at(L, t)) * d).sum(1), 0, s[-1])
        d = unit(at(D, t))
        w = q - at(L, t)
        more = (w * d).sum(1)
        w = w - d * more[:, None]
        return t + more, np.arctan2(w[:, 0], (w * np.cross(d, (1.0, 0, 0))).sum(1)), np.linalg.norm(w, axis=1)
    return f


def rows(at, first, step, count, n, long=.5, fat=.55, keep=None, sharp=1.0):
    """at(q) -> (along, angle, ...). count rows, each `step` below the other, with n crescents all round, every second row moved by half a one; long = how far a crescent hangs down, fat = how thick it is
    at its point, both shares of step; keep(row, angle) = where they are (positive inside), sharp = 1: a point, below 1 rounder"""
    def f(q):
        s, g = at(q)[:2]
        best = np.full(len(q), -9.0)
        for k in range(count):
            u = np.abs(((g / (2 * np.pi) * n + .5 * (k % 2)) % 1) - .5) * 2             # 1 in the middle of a crescent, 0 where two meet
            u = u ** sharp
            low = first + k * step + step * long * u
            v = np.minimum(low - s, s - (low - step * fat * (u - .12)))
            if keep is not None:
                v = np.minimum(v, keep(k, g))
            best = np.maximum(best, v)
        return best
    return f


def star(places, axes=(0, 2), r2=.36):
    """stars with four points, seen along the third axis: places = [(a, b, size[, height against width]), ...]"""
    def f(q):
        best = np.full(len(q), -9.0)
        for a, b, r, *k in places:
            x, y = np.abs(q[:, axes[0]] - a), np.abs(q[:, axes[1]] - b) / (k[0] if k else 1)
            m = r * r2 / (1 + r2)                           # the sides of a star run from (r, 0) over (m, m) to (0, r)
            hi, lo = np.maximum(x, y), np.minimum(x, y)
            best = np.maximum(best, (r - hi) * m / (r - m) - lo)
        return best
    return f


def press(a, part, lo, hi, way, onto=None, sink=.35, least=0, most=999, far=1.6):
    """every small hard piece of a part whose middle lies in the box is moved along `way` (into the creature) until it sits on what is there: rivets, stones and studs that hung before their plate.
    onto = the parts it may sit on, sink = how much of its thickness goes in, least, most = how many faces such a piece has"""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    way = unit(A(way))
    mine = [q for q in a.pieces(part) if least <= len(q[0]) <= most and (q[1] > A(lo)).all() and (q[1] < A(hi)).all()]
    assert mine, "nothing to press in " + part
    skip = {j for q in mine for j in q[0]}
    vs, fs = [], []
    for n in onto or [part]:
        p = a.parts[n]
        for j, f in enumerate(p.faces):
            if n != part or j not in skip:
                fs.append(tuple(range(len(vs), len(vs) + len(f))))
                vs += [tuple(p.verts[i]) for i in f]
    tree, p = BVHTree.FromPolygons(vs, fs), a.parts[part]
    for ids, mid, *_ in mine:
        at = sorted({i for j in ids for i in p.faces[j]})
        q = A([tuple(p.verts[i]) for i in at])
        hit = tree.ray_cast(Vector(mid - way * far), Vector(way), far * 2)[0]
        if hit is None:
            continue
        x = (q - A(tuple(hit))) @ way                       # its inner side lies `sink` of its thickness deep
        for i in at:
            p.verts[i] = p.verts[i] + Vector(way * (np.ptp(x) * sink - x.max()))


def mark(s, which, f, tone, only=None, side=None, eps=.036, coarse=.5, least=.09):
    """Skin.mark, but the skin is cut finer only where the border bends, not all along it: straight sides of teeth stay straight and points stay points, with a fraction of the triangles"""
    f_ = lambda P: f(P.reshape(-1, 3)).reshape(P.shape[:-1])                                                    # noqa: E731
    for n, i, q in s.pieces(which, False):
        if "steps" in q:
            s.blocks(n, i, q).mark(f, tone, only, False, side)
            continue
        P, C, N = s._tri(q)
        ok = np.ones(len(P), bool)
        if side is not None:
            ok &= side(N)
        if only is not None:
            ok &= only(C.mean(1))
        rest = P[~ok], C[~ok]
        P, C, N = P[ok], C[ok], N[ok]
        if not len(P):
            continue
        for _ in range(16):
            v = f_(P)
            M = (P + np.roll(P, -1, 1)) / 2
            m = f_(M)
            L = np.linalg.norm(P - np.roll(P, -1, 1), axis=2).max(1)
            low, off = np.minimum(np.abs(v).min(1), np.abs(m).min(1)), np.abs(m - (v + np.roll(v, -1, 1)) / 2).max(1)
            both = (np.c_[v, m] > 0).any(1) & (np.c_[v, m] < 0).any(1)                                           # the border runs through it
            pick = (L > coarse) & (low < L) | (off > eps) & (L > least) & (both | (low < 1.2 * off))
            if not pick.any() or len(P) > 40000:
                break
            P, C, N = s._halve(P, C, N, pick)
        v = f_(P)
        v = np.where(np.abs(v) < 1e-6, 1e-6, v)
        inside, outside = (v > 0).all(1), (v < 0).all(1)
        Ps, Cs, Ns, In = [P[inside], P[outside]], [C[inside], C[outside]], [N[inside], N[outside]], [np.ones(inside.sum(), bool), np.zeros(outside.sum(), bool)]
        cut = ~(inside | outside)
        if cut.any():
            p, c, w, d = P[cut], C[cut], v[cut], N[cut]
            pos = w > 0
            lone = np.where(pos.sum(1) == 1, pos.argmax(1), (~pos).argmax(1))
            k = np.arange(len(p))
            a, b, z = (p[k, (lone + j) % 3] for j in range(3))
            ca, cb, cz = (c[k, (lone + j) % 3] for j in range(3))
            wa, wb, wz = (w[k, (lone + j) % 3] for j in range(3))
            t, u = (wa / (wa - wb))[:, None], (wa / (wa - wz))[:, None]
            ab, az, cab, caz = a + (b - a) * t, a + (z - a) * u, ca + (cb - ca) * t, ca + (cz - ca) * u
            Ps += [np.stack([a, ab, az], 1), np.stack([ab, b, z], 1), np.stack([ab, z, az], 1)]
            Cs += [np.stack([ca, cab, caz], 1), np.stack([cab, cb, cz], 1), np.stack([cab, cz, caz], 1)]
            Ns += [d] * 3
            In += [wa > 0, wa < 0, wa < 0]
        P, C, N, In = np.concatenate(Ps), np.concatenate(Cs), np.concatenate(Ns), np.concatenate(In)
        if In.any():
            flat = P[In].reshape(-1, 3)
            d = np.repeat(N[In][:, None], 3, 1).reshape(-1, 3)
            C[In] = (np.broadcast_to(A(tone(flat) if callable(tone) else tone), (len(flat), 3)) * B.light_of(d)).reshape(-1, 3, 3)
        s._parts[n][i] = s._back(q, np.concatenate([P, rest[0]]), np.concatenate([C, rest[1]]))


def tongues(u, step, high, sizes=(1, .55, .82, .40), lean=.42):
    """flames: teeth of several sizes"""
    k = np.floor(u / step).astype(int) % len(sizes)
    return teeth(u, step, high, lean) * A(sizes)[k]


def drips(u, step, high, sizes=(1, .5, .8, .35, .65)):
    """what runs down from the edge of an ice: round drops of several lengths"""
    k = np.floor(u / step).astype(int) % len(sizes)
    x = np.abs((u / step) % 1 - .5) * 2
    return high * A(sizes)[k] * np.sqrt(np.clip(1 - x ** 2.6, 0, 1))


def bolt(points, wide, axes=(0, 2)):
    """a zigzag with hard corners that runs out thin: points = [(a, b), ...]"""
    p = A(points)
    w = wide * np.r_[np.linspace(1, .55, len(p) - 1), 0]
    L = np.linalg.norm(np.diff(p, axis=0), axis=1)

    def f(q):
        x = q[:, axes] if isinstance(axes, tuple) else axes(q)
        best = np.full(len(q), -9.0)
        for a, z, wa, wz, l in zip(p, p[1:], w, w[1:], L):
            d = (z - a) / l
            t = np.clip((x - a) @ d / l, 0, 1)
            best = np.maximum(best, wa + (wz - wa) * t - np.linalg.norm(x - a - (t * l)[:, None] * d, axis=1))
        return best
    return f


def spark(done, part, p, way, r, long=1.0, thick=.10, turn=0.0):
    """a flat drop of light with cut edges that sits on the skin of a finished part: way = from outside to the skin, long = its height against its width"""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    vs, fs = [], []
    for q in done[part]:
        if q.get("skin"):
            fs += [tuple(i + len(vs) for i in f) for f in q["F"]]
            vs += [tuple(v) for v in q["V"]]
    way = unit(A(way))
    hit, n, *_ = BVHTree.FromPolygons(vs, fs).ray_cast(Vector(A(p) - way * 3), Vector(way), 6)
    if hit is None:
        return []
    n, c = A(tuple(n)), A(tuple(hit))
    n = n if n @ way < 0 else -n
    up = unit(A(0, 0, 1) - n * n[2])
    x = np.cross(up, n)
    up, x = up * np.cos(turn) + x * np.sin(turn), x * np.cos(turn) - up * np.sin(turn)
    ring = lambda k, h: A([c + n * h + (x * u * r + up * w * r * long) * k for u, w in ((0, -1), (.62, -.30), (.62, .24), (0, 1), (-.62, .24), (-.62, -.30))])      # noqa: E731
    return [B.loft([ring(1, -.04), ring(1, thick * .5), ring(.6, thick)], [(255, 255, 255)] * 3)]


def thigh(hip, knee, low=.40, wide=1.15):
    """-> f(q): positive on the thigh, negative on the shank that hangs from it and on everything else; and how far above the knee a place lies, along the bone"""
    hip, knee = A(hip), A(knee)
    e = unit(knee - hip)
    up = lambda q: (knee - q) @ e                                                                               # noqa: E731

    def f(q):
        h = up(q)
        d = np.linalg.norm(q - knee + h[:, None] * e, axis=1)
        return np.minimum(h - .02, low + (wide - low) * np.clip(h / .45, 0, 1) - d)
    front = unit(A(0, -1.0, 0) - e * -e[1])
    out = np.cross(front, e) * np.sign(knee[0])

    def g(q):                                               # the angle round the bone: 0 in front, growing to the outside
        w = q - knee
        return np.arctan2(w @ out * (1 if out[0] * knee[0] > 0 else -1), w @ front)
    return f, up, g


def leg(s, n, bone, coat, bare, *hems):
    """a leg of two colours: coat on the thigh, bare from the knee down (the end of the thigh that looks out below the knee too); hems = (how high above the knee, how long its points, how broad, colour)"""
    f, up, g = bone
    mark(s, n, lambda q: -f(q), MAIN.full(A(bare)))         # as full in its colour as the foot is
    mark(s, n, f, coat)
    for z, h, step, tone in hems:
        mark(s, n, lambda q: np.minimum(f(q) + .05, z + teeth(g(q) + 9, step, h, .5) - up(q)), tone, eps=.022, least=.06)                  # noqa: B023


def cull(s, which, size=.9):
    """faces that lie inside of the other pieces of their own part, where nobody ever sees them, go before the painting: else every border would be cut into them too"""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    s.fine(which, size)
    u = np.linspace(.06, .97, 24)
    g = np.arange(24) * 2.39996
    dome = np.stack([np.sqrt(1 - u * u) * np.cos(g), np.sqrt(1 - u * u) * np.sin(g), u], 1)
    for n in s.names(which):
        vs, fs = [], []
        for q in s.parts[n]:
            fs += [tuple(i + len(vs) for i in f) for f in q["F"]]
            vs += [tuple(v) for v in q["V"]]
        tree = BVHTree.FromPolygons(vs, fs)
        for i, q in enumerate(s.parts[n]):
            if not q.get("skin") or "steps" in q:
                continue
            P, C, N = s._tri(q)
            keep = np.ones(len(P), bool)
            for j, (p, d) in enumerate(zip(P, N)):
                x = unit(np.cross(d, (0, 0, 1.0) if abs(d[2]) < .9 else (1.0, 0, 0)))
                rays = dome @ np.stack([x, np.cross(d, x), d])
                m = p.mean(0)
                keep[j] = any(tree.ray_cast(Vector(o), Vector(r))[0] is None for o in (m + d * .004, *(m + (p - m) * .93 + d * .004)) for r in rays)
            s.parts[n][i] = s._back(q, P[keep], C[keep])


def girdle(a, part, onto, gap=.02):
    """belts and collars of the trunk are drawn tight as the rings of the limbs are"""
    import _fit
    was = _fit.neighbours
    _fit.neighbours = lambda a, p: [n for n in onto if n in a.parts]
    try:
        return _fit.snug(a, part, gap, slide=False)
    finally:
        _fit.neighbours = was


def like(tone, k=.985):
    """for only=: the faces that have about this colour, however light or dark"""
    t = unit(A(tone))
    return lambda c: (c @ t) / np.maximum(np.linalg.norm(c, axis=1), 1e-6) > k


# ------------------------------------------------------------------------------------------------ the eyes of a smooth head

MAIN = sys.modules["__main__"]
ROUND_EYES = "SnowPenguin ClockworkCuckoo NectarHummingbird SkyChick SunrisePeacock DipperPelican HeraldRooster GoldenRobin SherbetMacaw".split()
ME = next((n for n in ROUND_EYES if n in sys.argv), None)
RIM = {}                                                    # {Id: (width of the rim, how much the frame widens behind it, how far back it reaches)} in the size of the eye


def frame(rows_, at, look, deep, wide, back, top, skin):
    """stands for V.funnel: a socket in a head without steps. The hollow of the eye, a clean rim round it and a bevelled frame that runs back into the skull, all of flat faces that follow the outline of
    the eye; the frame of blocks that the head had for it is gone (its steps crumbled where the head is turned)"""
    low, rim = V.pit(rows_)
    px = np.linalg.norm(at(1, 0, 0) - at(0, 0, 0)) / np.linalg.norm(at(0, 0, 1) - at(0, 0, 0))
    w, more, far = RIM.get(ME, (.052, .055, .62))
    e = np.roll(rim, -1, 0) - rim
    n = np.stack([e[:, 1], -e[:, 0]], 1) / np.hypot(*e.T)[:, None]
    n = n + np.roll(n, 1, 0)
    ring = lambda k: rim + n / (n ** 2).sum(1, keepdims=True) * 2 * k / px                                       # noqa: E731
    rings = [(low, -deep, 1), (rim, .012, 1), (ring(w), .0, 1), (ring(w + more), -.085, 1), (ring(w + more * 1.25), -far, 1)]
    c, out = skin(at(*rim.mean(0), 0)), []
    for i, ((p, a, _), (q, b, _)) in enumerate(zip(rings, rings[1:])):
        for j in range(len(rim)):
            k = (j + 1) % len(rim)
            f = [at(*p[j], a), at(*p[k], a), at(*q[k], b), at(*q[j], b)]
            if i == 0:                                      # the walls of the hollow: dark above, light below as a lower lid
                way = (low[j] + low[k]) / 2 - (rim[j] + rim[k]) / 2
                up = -way[1] / np.hypot(*way)
                out.append((f, c * (1.04 if up > .35 else .55 if up < -.35 else .74), 0))
            else:
                out.append((f, c * (1.0, 1.06, .98, .92)[i], 0, np.ones(4)))
    out.append(([at(*p, -deep - .004) for p in low], c * .5, 0))
    q = A(out[-1][0])
    if np.cross(q[1] - q[0], q[2] - q[1]) @ look < 0:
        out = [(p[::-1], *k) for p, *k in out]
    m = A(out[len(rim)][0])                                 # the rim looks to the front
    if np.cross(m[1] - m[0], m[2] - m[1]) @ look < 0:
        out = [(p[::-1], *k) if 1 * len(rim) <= i < 4 * len(rim) else (p, *k) for i, (p, *k) in enumerate(out)]
    return out


def no_steps(was):
    def call(o, clay, b, grey):
        was(o, clay, b, grey)
        s, p = clay.steps_.get("Head", []), b.pet.parts["Head"]
        gone = {j for x, z in zip(s[::2], s[1::2]) for j in range(x, z)}
        for w in ("faces", "cols", "uvs"):
            setattr(p, w, [q for j, q in enumerate(getattr(p, w)) if j not in gone])
        clay.steps_["Head"] = []
    return call


if ME and hasattr(MAIN, "draw_eyes") and "asis" not in sys.argv:
    V.funnel = frame                                        # _fix_birds gives it the colour of the coat
    import _fix_birds as FB
    FB.EXTRA[ME] = no_steps(FB.EXTRA.get(ME, lambda *a: None))


# ---------------------------------------------------------------- SkyChick
BARE["SkyChick"] = {}


def chick_things(a):
    """the cord with its claws and the leather ring with a feather are gone: the wings are what one looks at"""
    a.drop("Body")
    a.drop("LegR")


ALL["SkyChick"] = chick_things


def sky_chick(s):
    """morning on its back: orange above, gold below, cream in front, and pieces of the sky on flanks and thighs as on the ends of its feathers"""
    rust, orange, gold, cream, sky, blue = A(214, 92, 12), A(246, 138, 20), A(244, 164, 30), A(255, 246, 214), A(64, 188, 255), A(24, 96, 232)
    at = round_([(-1.44, 4.62), (-1.28, 4.02), (-.94, 3.46), (-.40, 2.98), (.36, 2.72), (1.10, 2.62), (1.66, 2.62)])
    cull(s, "Body|Leg.")
    s.ground("Body", lambda q, d: mix(gold, orange, np.clip((np.abs(at(q)[1]) - 1.2) / 1.2, 0, 1)[:, None]))
    wide = lambda q: np.interp(at(q)[0], (0, .6, 1.5, 2.6, 3.6), (.55, .84, .96, .78, .48))                       # noqa: E731
    ray = lambda k, h: lambda q: .95 * (wide(q) + k - np.abs(at(q)[1])) + teeth(at(q)[0], .66, h, .72)          # noqa: E731    the rays of a sun that comes up behind the belly
    mark(s, "Body", ray(.12, .62), run(rust, orange, 2.2, 3.6))
    mark(s, "Body", ray(-.02, .40), run(A(255, 232, 186), cream, 2.0, 3.2))
    # a mantle that runs out in long rays over the flanks
    mark(s, "Body", lambda q: .95 * (np.abs(at(q)[1]) - 2.30) + teeth(at(q)[0] + .2, .74, .62, .8), run(orange, rust, 2.6, 4.4))
    for x, dy in ((1, -.16), (-1, .16)):
        bone = thigh((.64 * x, .10, 2.45), (.76 * x, -.32 + dy, 1.73))
        n = "LegL" if x > 0 else "LegR"
        leg(s, n, bone, run(orange, gold, 1.6, 2.5), A(250, 146, 40), (.36, .40, .785, sky), (.18, .40, .785, blue))      # noqa: B023


def chick_parts(done):
    """what is built anew of blocks: wings, tail, crest, beak"""
    return K.bald(done, "WingL WingR Tail Jaw", (0, 0, 3), dict(Head=lambda skin, n, lo, hi, c: lo[1] < -2.4 or n in (102, 78, 54)))


def chick_plumes(s):
    import _raptors
    b = K.Bird(s, "WingL WingR Tail Jaw", rim=(255, 176, 34), gold=(250, 146, 20), deep=(196, 84, 12), dark=(150, 58, 12), sky=(84, 200, 255), blue=(24, 104, 238), beak=(255, 150, 34), iron=(74, 34, 34), mouth=(150, 30, 36), tongue=(250, 104, 112))
    f, j = K.heads(s.o, (0, -.36, -.16), 24, 0)
    w, q = K.places(lambda H: H.wing((.62, -.45, 3.45), 4.4, K.ONE, K.ONE, under=K.ONE, fold=.30, lift=30, pitch=48, size=0))
    b.wing("WingL", q, (6, 5), (.98, 1.04, 1.0, .92), .50, tones=("rim", "deep"), over=("rim", "gold"), bands=((.66, 1.1, "sky"),), inner=((.76, 1.1, "blue"),))
    b.arm("WingL", [(.42, -.45, 3.45), w["elbow"], w["wrist"], w["wrist"] * .5 + w["tip"] * .5], (.30, .26, .22, .14), ("gold", "rim"), q[4][2])
    _, t = K.places(lambda H: H.fan((0, 1.40, 2.66), (0, 1, .26), 1.9, 5, K.ONE, 74))
    b.blades("Tail", t, .74, ("rim", "deep"), bands=((.62, 1.1, "sky"),), inner=((.72, 1.1, "blue"),))
    b.tuft("Head", f, [((0, .06, .46), (0, 1, .56), 1.50), ((.26, .10, .38), (.36, 1, .28), 1.40), ((-.26, .10, .38), (-.36, 1, .28), 1.40)], .62, ("rim", "deep"), bands=((.60, 1.1, "sky"),), inner=((.72, 1.1, "blue"),))
    b.beak("Head", f, [(-.36, .10, .33, .32), (-.78, .15, .31, .29), (-1.12, .10, .27, .245), (-1.38, -.05, .205, .18), (-1.51, -.28, .135, .12), (-1.49, -.58, .045, .045)], ((.64, "beak"), (1.1, "iron")), h=b.h * .86)
    b.mouth(j, [(-.10, -.27, .11, .27), (-.72, -.25, .10, .22), (-1.06, -.23, .08, .15), (-1.28, -.23, .05, .08)], "beak")
    b.lay("WingL WingR")


def chick_paint(s):
    sky_chick(s)
    chick_plumes(s)


HAIR["SkyChick"], PAINT["SkyChick"] = chick_parts, chick_paint


# ---------------------------------------------------------------- GoldenRobin
BARE["GoldenRobin"] = {}


def robin_things(a):
    """the shackles and what was left of the chain are gone"""
    a.drop("LegL")
    a.drop("LegR")


ALL["GoldenRobin"] = robin_things


def golden_robin(s):
    """its breast burns: from a golden throat down tongues of fire lick into each other, the back is dark wine with embers"""
    wine, red, flame, orange, gold, light = A(118, 12, 24), A(212, 34, 20), A(246, 84, 18), A(248, 98, 10), A(255, 146, 18), A(255, 176, 40)
    at = round_([(-.55, 5.5), (-.50, 5.0), (-.38, 4.5), (-.14, 3.96), (.18, 3.40), (.58, 2.90), (1.02, 2.54), (1.4, 2.3)])
    cull(s, "Body|Leg.")
    s.ground("Body", lambda q, d: mix(red, wine, np.clip((np.abs(at(q)[1]) - .9) / 1.5, 0, 1)[:, None]))
    wide = lambda q: np.interp(at(q)[0], (0, .6, 1.4, 2.2, 3.0, 3.6), (.95, 1.18, 1.22, 1.0, .62, .2))            # noqa: E731
    breast = lambda k: lambda q: 1.05 * (wide(q) + k - np.abs(at(q)[1])) + tongues(at(q)[0] + 4, .62, .44, (1, .6), .74)                # noqa: E731
    u = lambda q: at(q)[1] / (2 * np.pi) * 17 + 34.5                                                            # noqa: E731
    low = lambda t, h, p: lambda q: t + tongues(u(q) + p, 1, h, (1, .55, .8), .5) - at(q)[0]                    # noqa: E731
    mark(s, "Body", breast(.13), flame)
    mark(s, "Body", breast(0), run(orange, gold, 2.6, 3.6))
    both = lambda f, g: lambda q: np.minimum(f(q), g(q))                                                        # noqa: E731
    mark(s, "Body", both(breast(-.08), low(1.28, .95, 0)), run(gold, light, 3.2, 4.6))
    mark(s, "Body", both(breast(-.10), lambda q: at(q)[0] - 2.42 + tongues(u(q) + .5, 1, .85, (1, .55, .8), .5)), run(red, flame, 2.2, 3.4))
    for x, dy in ((1, -.30), (-1, .14)):
        bone = thigh((.60 * x, .30, 2.75), (.94 * x, -.10 + dy, 1.83))
        n = "LegL" if x > 0 else "LegR"
        leg(s, n, bone, run(red, wine, 2.0, 3.0), A(255, 186, 46), (.46, .50, .785, flame), (.26, .42, .785, gold))        # noqa: B023


PAINT["GoldenRobin"] = golden_robin


def robin_parts(done):
    return K.bald(done, "WingL WingR BladesL BladesR BladesLGlow BladesRGlow Tail Jaw HeadGlow BodyGlow", (0, .2, 3.6), dict(Head=lambda skin, n, lo, hi, c: n in (101, 102, 78, 54)))


def robin_plumes(s):
    """wings and tail of fire: gold edges round a heart of ember; the three long blades before the tip of the wing carry light, so does the crest"""
    b = K.Bird(s, "WingL WingR BladesL BladesR BladesLGlow BladesRGlow Tail Jaw HeadGlow BodyGlow", rim=(255, 180, 36), gold=(250, 156, 22), ember=(226, 62, 18), wine=(140, 18, 26), flame=(250, 104, 20), iron=(62, 24, 34), mouth=(120, 20, 34), tongue=(246, 100, 96))
    f, j = K.heads(s.o)
    w, q = K.places(lambda H: H.wing((.66, .02, 4.45), 4.7, K.ONE, K.ONE, fold=.30, lift=44, pitch=62, sweep_=8, size=1, under=K.ONE))
    b.wing("WingL", q, (6, 5), (.96, 1.04, 1.0, .92), .50, tones=("rim", "ember"), over=("rim", "flame"), h=b.h * 1.1)
    b.arm("WingL", [(.46, .02, 4.45), w["elbow"], w["wrist"], w["wrist"] * .55 + w["tip"] * .45], (.32, .28, .24, .16), ("gold", "rim"), q[len(q) // 2][2])
    elbow, wrist, tip = (A(w[k]) for k in ("elbow", "wrist", "tip"))
    out = tip - wrist
    n = unit(np.cross(out, elbow - wrist))
    n = n if n[1] < 0 else -n
    for i, (g, long) in enumerate(((-4, 1.0), (-19, .92), (-34, .84))):
        g = np.radians(g)
        d = unit(out * np.cos(g) + np.cross(n, out) * np.sin(g)) * np.linalg.norm(out)
        o = wrist + n * (.24 + .05 * (i % 2))
        b.leaf("wing", "BladesL", [o + d * .40, o + d * 1.0, o + d * (1.0 + .50 * long)], n, .86, ("rim", "ember", "wine"), thick=(.6, 1.6, 2.6), glow="BladesLGlow", ridge=.80)
    _, t = K.places(lambda H: H.fan((0, 1.10, 2.55), (0, 1, -.80), 3.3, 7, K.ONE, 84, bend=.14))
    b.blades("Tail", t, 1.06, ("rim", "ember"), inner=((.62, .74, "gold"),), h=b.h * 1.2)
    b.tuft("Head", f, [((0, .10, .46), (0, 1, .74), 1.62), *[((x * m, .16 + .2 * x, .44 - .25 * x), (x * 1.1 * m, 1, .60 - .55 * x), long) for x, long in ((.26, 1.50), (.46, 1.24)) for m in (1, -1)]], .60, ("rim", "ember"))
    for m in (1, -1):                                       # the edge of a helmet over each eye
        b.bars("Head", [f.at(A(x * m, y, z)) for x, y, z in ((.05, -.94, .33), (.44, -.56, .50), (.72, -.04, .68), (.92, .44, .86))], (.19, .17, .13), ("gold", "rim", "rim"), .075, f.R @ A(.10 * m, -.45, 1))
    b.beak("Head", f, [(-.36, .13, .31, .31), (-.80, .15, .28, .265), (-1.12, .10, .235, .215), (-1.38, -.02, .19, .175), (-1.53, -.25, .145, .135), (-1.51, -.48, .10, .09), (-1.42, -.70, .045, .04)], ((.54, "rim"), (1.1, "iron")), h=b.h * .86)
    b.mouth(j, [(-.10, -.29, .11, .27), (-.60, -.27, .10, .21), (-.96, -.24, .08, .14), (-1.18, -.23, .05, .07)], "rim", (-.30, -.90, .14, -.17))
    b.lay("WingL WingR BladesL BladesR")


HAIR["GoldenRobin"] = robin_parts
PAINT["GoldenRobin"] = lambda s: (golden_robin(s), robin_plumes(s))


# ---------------------------------------------------------------- SnowPenguin
BARE["SnowPenguin"] = {}


def penguin_things(a):
    """the cutting edges of its old scythes and the golden rims that hung in the air go; the belt lies round the whole body"""
    for s, n in ((1, "WingL"), (-1, "WingR")):
        box = lambda lo, hi: ((lo, -9, 0), (hi, 9, 4.40)) if s > 0 else ((-hi, -9, 0), (-lo, 9, 4.40))         # noqa: E731, B023
        a.drop(n, *box(1.5, 9))
        a.drop(n, (1.9 if s > 0 else -2.4, -.5, 3.8), (2.4 if s > 0 else -1.9, .0, 5.0))
        a.new["Banner"].setdefault("spots", {})["Blade" + n[-1]] = A(1.98 * s, .04, 1.60)                       # the place of the effect goes with the tip of the fin
    a.drop("Body", (-.1, -.5, 4.6), (.1, .1, 5.1))          # a gorget that the neck had swallowed
    for x in (1, -1):
        a.drop("Body", (min(1.1 * x, 1.4 * x), -1.1, 1.3), (max(1.1 * x, 1.4 * x), -.7, 1.7))                      # studs that the belt had swallowed
    girdle(a, "Body", ["Body"], .05)
    for n in ("LegL", "LegR"):                              # room for the plates of the legs under their bands
        a.move(n, size=1.07)
    press(a, "Body", (-1.4, -2, .9), (1.4, -1.2, 4.5), (0, 1, 0), least=44, most=44)                  # the rivets lie on the rim of the breastplate


ALL["SnowPenguin"] = penguin_things


def penguin_flippers(done):
    """narrow flippers that begin at the sloping shoulder and lie close at the body; the crystals that made its shoulders broad are gone (the owner: "make the arms tight / normal positioning for a penguin")"""
    import _mold as M
    m = M.Mold(.11, night=(22, 44, 150), royal=(36, 84, 226), sky=(70, 170, 250), ice=(196, 240, 255))
    for s, n in ((1, "WingL"), (-1, "WingR")):
        line = [(1.02 * s, -.12, 4.78), (1.44 * s, -.10, 4.26), (1.74 * s, -.06, 3.40), (1.90 * s, -.02, 2.50), (1.96 * s, .04, 1.66)]
        m.leaf("flipper", n, line, (s, 0, .25), .98, ("sky", "night"), thick=(1, 2), bands=((.88, 1, "ice"),))
    return M.own({}, m)


HAIR["SnowPenguin"] = penguin_flippers


def snow_penguin(s):
    night, royal, sky, ice, snow, gold = A(12, 20, 78), A(36, 84, 226), A(70, 170, 250), A(176, 232, 255), A(250, 253, 255), A(255, 178, 36)
    at = round_([(-.42, 5.5), (-.30, 4.8), (-.12, 3.9), (-.02, 3.0), (.06, 2.1), (.17, 1.2), (.24, .7)])
    cull(s, "Body")
    s.ground("Body", lambda q, d: mix(royal, night, np.clip((np.abs(at(q)[1]) - .9) / 1.5, 0, 1)[:, None]))
    wide = lambda q: np.interp(q[:, 2], (.8, 1.6, 3.0, 4.2, 4.9, 5.3), (1.05, 1.16, 1.12, .96, .62, .30))          # noqa: E731    how far the white reaches round
    edge = lambda k, h: lambda q: 1.7 * (wide(q) + k - np.abs(at(q)[1])) + teeth(q[:, 2] + 9, .74, 1.7 * h, .78)              # noqa: E731
    mark(s, "Body", edge(.10, .34), sky)
    mark(s, "Body", edge(-.02, .26), run(ice, snow, 1.0, 3.2))
    # the golden patch at the throat, as emperors have it
    mark(s, "Body", lambda q: np.minimum(.42 - .9 * np.abs(np.abs(at(q)[1]) - .82), q[:, 2] - 4.28 - .8 * np.abs(np.abs(at(q)[1]) - .82)), run(A(255, 226, 120), gold, 4.3, 4.9))
    # a glacier climbs its back
    g = lambda q: np.pi - np.abs(at(q)[1])                                                                      # noqa: E731
    peak = lambda z, h, w, k: lambda q: np.minimum(z + h * (.55 + .45 * np.cos(g(q) * 5 + k)) - teeth(g(q) + .1, w, h, .5) - q[:, 2], 1.7 * (1.55 - g(q)))       # noqa: E731
    mark(s, "Body", peak(3.5, 1.1, .62, 0), run(royal, sky, 1.2, 3.8))
    mark(s, "Body", peak(2.6, .9, .44, 2), run(sky, ice, .9, 2.6))
    # the flippers: a dark back, a white lining, ice along the hind edge and at the tip
    s.ground("Wing.", lambda q, d: mix(royal, night, np.clip((4.6 - q[:, 2]) / 3.0, 0, 1)[:, None]))
    mark(s, "Wing.", lambda q: q[:, 1] - np.interp(q[:, 2], (1.0, 1.55, 2.3, 3.15, 4.0, 4.6), (-.42, .0, .30, .46, .50, .60)) + teeth(q[:, 2] + 9, .52, .30, .3) - .10, sky)
    mark(s, "Wing.", lambda q: q[:, 1] - np.interp(q[:, 2], (1.0, 1.55, 2.3, 3.15, 4.0, 4.6), (-.42, .0, .30, .46, .50, .60)) + teeth(q[:, 2] + 9, .52, .30, .3) - .26, ice)
    mark(s, "Wing.", lambda q: 1.62 + teeth(q[:, 1] + 9, .34, .26, .5) - q[:, 2], run(snow, ice, 1.0, 1.9))
    for n, x in (("WingL", -1), ("WingR", 1)):
        mark(s, n, lambda q: 4.0 - q[:, 2], run(ice, snow, 1.0, 3.0), side=lambda d: d[:, 0] * x > .25)          # noqa: B023


PAINT["SnowPenguin"] = snow_penguin


# ---------------------------------------------------------------- ClockworkCuckoo
BARE["ClockworkCuckoo"] = {}


def cuckoo_things(a):
    """its smooth plates, rivets, hooks and small wheels go: dial, wheels, key and roof are built anew of blocks"""
    for n in ("Body", "BodyGlow", "Head", "LegL", "LegR", "ShinL", "ShinR"):
        a.drop(n)


ALL["ClockworkCuckoo"] = cuckoo_things


def clockwork_cuckoo(s):
    """barred as a cuckoo is: ivory flanks with teal bars that run out to the back; the clock sits in the middle of them in a dark ring, the back in the blue of its roof"""
    night, deep, teal, aqua, ivory, brass = A(0, 84, 100), A(0, 124, 140), A(8, 172, 190), A(64, 224, 226), A(255, 248, 226), A(242, 162, 28)
    at = round_([(-.40, 6.8), (-.05, 6.0), (.10, 5.2), (.14, 4.3), (.16, 3.4), (.14, 2.6), (.14, 2.2)])
    cull(s, "Body|Leg.")
    s.ground("Body", lambda q, d: mix(mix(deep, teal, np.clip((q[:, 2] - 2.6) / 1.6, 0, 1)[:, None]), aqua, np.clip((q[:, 2] - 4.8) / 1.6, 0, 1)[:, None]))
    front = lambda k: lambda q: np.minimum(1.25 * (1.86 + k - np.abs(at(q)[1])) + .30 * np.clip(5 * (.25 - np.abs(((q[:, 2] / .92) % 1) - .5)), 0, 1), 5.42 + k - q[:, 2] - .25 * np.abs(q[:, 0]))      # noqa: E731    its border has the cogs of a wheel
    mark(s, "Body", front(.10), brass)
    mark(s, "Body", front(0), run(A(232, 220, 196), ivory, 2.6, 4.2))
    bar = lambda q: .125 - np.abs((q[:, 2] - .20 * np.abs(at(q)[1]) + 9.05) % .52 - .26)                         # noqa: E731
    mark(s, "Body", lambda q: np.minimum(bar(q), front(-.07)(q)), run(night, deep, 2.6, 4.6))
    mark(s, "Body", lambda q: 1.33 - np.hypot(1.22 * at(q)[1], q[:, 2] - 4.55), night, coarse=.3)                # a dark ring sets the clock off
    for x, dy in ((1, -.30), (-1, .22)):
        bone = thigh((.72 * x, .12, 3.05), (.98 * x, -.30 + dy, 2.27))
        n = "LegL" if x > 0 else "LegR"
        leg(s, n, bone, run(deep, teal, 2.2, 3.2), A(226, 164, 74))
        mark(s, n, lambda q: np.minimum(.12 - np.abs(bone[1](q) % .46 - .23), bone[0](q)), ivory)                           # noqa: B023


THINGS = "WheelL WheelR Wheel2L Wheel2R Gable GableGlow Pendulum PendulumGlow Weights"


def cuckoo_parts(done):
    return K.bald(done, "WingL WingR WingLGlow WingRGlow Tail Jaw JawGlow HeadGlow BodyGlow", (0, .2, 4.2), dict(Head=lambda skin, n, lo, hi, c: skin and (n == 84 or n == 66)))


def cuckoo_plumes(s):
    """a clock that is a bird: a dial with four strokes and wheels behind it, a roof of broad shingles, wings of teal with ivory ends and a hand of brass in each"""
    o = s.o
    b = K.Bird(s, "WingL WingR WingLGlow WingRGlow Tail Jaw JawGlow HeadGlow BodyGlow " + THINGS, rim=(70, 214, 220), teal=(18, 160, 180), deep=(0, 104, 124), ivory=(255, 248, 226), brass=(196, 118, 30), gold=(250, 182, 52), edge=(180, 104, 26), heart=(250, 182, 52),
               dark=(16, 40, 60), wood=(120, 66, 34), bark=(82, 42, 26), mouth=(90, 30, 30), tongue=(255, 236, 170))
    f, j = K.heads(o)
    face = np.array([(0, 1, 0), (-1, 0, 0), (0, 0, 1)], float)                                                  # looks to the front, across, up
    # the wings
    at, arm, R = o.spread()
    fore = R @ A(0, -1.0, 0)
    quills = [(p + fore * .02, p + d * long, fore) for p, d, side, long in at]
    b.wing("WingL", quills, (6, 5), (1.10, 1.16, 1.12, 1.0), .50, tones=("rim", "deep"), over=("rim", "teal"), bands=((.70, 1.1, "ivory"),), inner=((.70, .84, "deep"),), h=b.h * 1.15)
    b.arm("WingL", [arm[0] - (arm[1] - arm[0]) * .1, arm[1], arm[2], arm[3]], (.36, .32, .26, .16), ("teal", "gold"), fore)
    for i, r in ((1, .50), (2, .42)):
        b.cog("WingL", arm[i] + fore * .36, fore, r, ("brass", "gold"), "WingLGlow")
    # the tail: five broad cards
    n = unit(A(0, .34, 1))
    way = unit(A(0, 1, -.34))
    b.blades("Tail", K.spray((0, .86, 3.45), way, (1, 0, 0), (-46, -23, 0, 23, 46), (2.55, 2.85, 3.0, 2.85, 2.55)), .98, ("rim", "deep"), bands=((.70, 1.1, "ivory"),), inner=((.70, .84, "deep"),), h=b.h * 1.15)
    # the head
    b.tuft("Head", f, [((0, .10, .46), (0, 1, .95), 1.12), ((.26, .14, .38), (.55, 1, .55), 1.0), ((-.26, .14, .38), (-.55, 1, .55), 1.0)], (.50, .46), ("brass", "gold"), bands=((.70, 1.1, "ivory"),))
    b.beak("Head", f, [(-.36, .13, .36, .33), (-.78, .15, .33, .29), (-1.12, .11, .275, .235), (-1.42, .0, .205, .18), (-1.59, -.22, .14, .13), (-1.58, -.56, .05, .05)], ((.60, "gold"), (1.1, "ivory")), h=b.h * .86)
    b.beak("Jaw", j, [(-.10, -.32, .13, .29), (-.62, -.30, .11, .23), (-1.02, -.26, .09, .15), (-1.28, -.24, .05, .07)], ((1.1, "gold"),))
    b.cuboid("Jaw", j.o, j.R, A(-.18, -1.02, -.24) * j.k, A(.18, -.30, -.16) * j.k, "mouth")
    b.cuboid("JawGlow", j.o, j.R, A(-.11, -.94, -.17) * j.k, A(.11, -.34, -.11) * j.k, "tongue", b.lit("JawGlow")[1])
    for m in (1, -1):
        b.cog("Head", f.at((.60 * m, .16, .0)), (m, -.1, .1), .36, ("brass", "gold"), "HeadGlow")
    # the clock: a stepped dial round a light, four strokes, the wheels before it
    c = A(0, min(b.hit((x, 0, z), (0, -1, 0))[1] for x, z in ((-1.0, 4.55), (1.0, 4.55), (0, 3.55), (-.7, 3.85), (.7, 3.85))), 4.55)
    h = b.h * 1.1
    b.hoop("Body", c - (0, .12, 0), face, 1.24, .84, 2, "brass", h)
    b.hoop("Body", c - (0, .16, 0), face, 1.13, .95, 3, "gold", h)
    b.sheet("BodyGlow", c - (0, .02, 0), face, [((-1, 1), K.circle(.88), "light")], h, "BodyGlow")
    for g in range(4):
        d = A(np.sin(g * np.pi / 2), 0, np.cos(g * np.pi / 2))
        b.cuboid("Body", c + d * 1.04 - (0, .16, 0), np.stack([np.cross(d, (0, -1.0, 0)), (0, -1.0, 0), d], 1), (-.10, .10, -.17), (.10, .22 + 3 * h - .10, .17), "dark")
    for n_, k in (("WheelL", 1), ("WheelR", 1), ("Wheel2L", 1), ("Wheel2R", 1)):
        lo, hi = b.was[n_]
        b.cog(n_, (*((lo + hi) / 2)[[0]], c[1] - (.16 if n_[5] != "2" else .30), ((lo + hi) / 2)[2]), (0, -1, 0), (hi - lo)[2] / 2, ("brass", "gold") if n_[5] != "2" else ("bark", "brass"), None, 8 if n_[5] != "2" else 6, h=b.h * .8)
    # the key in its back
    p = b.hit((0, 0, 5.0), (0, 1, 0))
    b.cuboid("Body", p, np.eye(3), (-.13, -.1, -.13), (.13, .62, .13), "brass")
    b.sheet("Body", p + (0, .80, 0), np.array([(0, 1, 0), (-1, 0, 0), (0, 0, 1)], float), [((-1, 1), [(-.74, -.30), (-.60, -.42), (-.34, -.42), (-.12, -.16), (.12, -.16), (.34, -.42), (.60, -.42), (.74, -.30), (.74, .30), (.60, .42), (.34, .42), (.12, .16), (-.12, .16), (-.34, .42), (-.60, .42), (-.74, .30)], "brass"),
                                          ((-2, 2), [(-.62, -.20), (-.34, -.28), (-.10, -.08), (.10, -.08), (.34, -.28), (.62, -.20), (.62, .20), (.34, .28), (.10, .08), (-.10, .08), (-.34, .28), (-.62, .20)], "gold")])
    # the roof: on each side three broad shingles, one over the other, on a board of wood; a wheel in the gable
    lo, hi = b.was["Gable"]
    y0, y1, top, foot, half = lo[1] - .06, hi[1] + .06, hi[2] - .52, lo[2] + .30, (hi[0] - lo[0]) / 2
    for m in (1, -1):
        d = unit(A(half * m, 0, foot - top))
        u = unit(np.cross(d, (0, m, 0)))
        u = u if u[2] > 0 else -u
        T = np.stack([d, (0, 1.0, 0), u], 1)
        if np.linalg.det(T) < 0:
            T[:, 1] *= -1
        L = np.linalg.norm(A(half * m, 0, foot - top))
        a = A(0, (y0 + y1) / 2, top)
        w = (y1 - y0) / 2
        b.cuboid("Gable", a, T, (-.05, -w * .84, -.24), (L * .97, w * .84, -.02), "wood")
        for i in range(4):                                  # from the eaves up: each lies a step higher
            x1 = L * (1.02 - .25 * i)
            b.cuboid("Gable", a, T @ turn(y=4), (x1 - L * .30, -w, -.04 + .035 * i), (x1, w, .15 + .040 * i), ("teal", "rim")[i % 2])
            b.cuboid("Gable", a, T @ turn(y=4), (x1 - .13, -w * (1.02 + .01 * i), -.06 + .037 * i), (x1 + .03, w * (1.02 + .01 * i), .19 + .043 * i), "ivory" if i == 0 else ("deep", "teal")[i % 2])
        b.cuboid("Gable", a + d * L * .97, T, (-.10, -w * .9, -.36), (.16, w * .9, -.06), "bark")
    b.cuboid("Gable", (0, (y0 + y1) / 2, top), np.eye(3), (-.24, -(y1 - y0) / 2 * 1.06, -.02), (.24, (y1 - y0) / 2 * 1.06, .30), "gold")
    b.cuboid("Gable", (0, (y0 + y1) / 2, top), np.eye(3), (-.13, -.13, .2), (.13, .13, .46), "brass")
    b.cuboid("Gable", (0, (y0 + y1) / 2, top), np.eye(3), (-.20, -.20, .40), (.20, .20, .62), "gold")
    b.cog("Gable", (0, y0 - .02, top - .62), (0, -1, 0), .46, ("brass", "gold"), "GableGlow")
    # the pendulum
    lo, hi = b.was["Pendulum"]
    m = (lo + hi) / 2
    r = (hi[0] - lo[0]) / 2
    b.cuboid("Pendulum", m, np.eye(3), (-.08, -.07, r - (hi - lo)[2] / 2), (.08, .07, (hi - lo)[2] / 2), "brass")
    b.sheet("Pendulum", (m[0], m[1], lo[2] + r), face, [((-1, 1), K.circle(r), "brass"), ((-2, 2), K.circle(r * .76), "gold")])
    b.sheet("PendulumGlow", (m[0], m[1], lo[2] + r), face, [((-2.7, 2.7), K.circle(r * .36, 12), "light")], None, "PendulumGlow")
    b.lay("WingL WingR")


HAIR["ClockworkCuckoo"] = cuckoo_parts
PAINT["ClockworkCuckoo"] = lambda s: (clockwork_cuckoo(s), cuckoo_plumes(s))


# ---------------------------------------------------------------- NectarHummingbird
BARE["NectarHummingbird"] = {}


def hummingbird_things(a):
    """the belt lies tight on the body"""
    girdle(a, "Body", ["Body"], .05)
    for n in ("Head", "HeadGlow"):                          # the stone lies on its brow, setting and light together
        a.move(n, (-.3, -1.85, 7.5), (.3, -1.3, 8.0), by=(0, .07, -.07), about=(0, 0, 0))


ALL["NectarHummingbird"] = hummingbird_things


def nectar_hummingbird(s):
    """the throat of a hummingbird: scales of violet and magenta that shine, on its back the green of leaves; below the belt a skirt of petals"""
    plum, violet, magenta, lilac = A(58, 14, 128), A(122, 34, 224), A(232, 60, 236), A(246, 170, 255)
    forest, emerald, mint, pearl = A(0, 92, 84), A(8, 178, 120), A(96, 248, 190), A(240, 252, 255)
    at = round_([(-.54, 6.98), (-.30, 6.18), (-.12, 5.64), (.12, 5.06), (.42, 4.48), (.74, 3.92), (1.08, 3.40), (1.38, 2.94), (1.55, 2.6)])
    skin = lambda c: ~like((250, 190, 62), .985)(c) & ~like((235, 0, 150), .97)(c)                              # noqa: E731    not the golden legs and not the thighs, which the recipe marks
    cull(s, "Body")
    s.ground("Body", lambda q, d: mix(emerald, forest, np.clip((np.abs(at(q)[1]) - 1.3) / 1.6 + .35 * (at(q)[0] - 2) / 2, 0, 1)[:, None]), only=skin)
    mark(s, "Body", rows(at, 1.0, .62, 5, 9, long=.8, fat=.55, keep=lambda k, g: .9 * (np.abs(g) - 1.45)), mint, only=skin, coarse=.22, eps=.022, least=.06)
    wide = lambda q: np.interp(at(q)[0], (0, .5, 1.4, 2.4, 2.9), (.70, .98, 1.18, 1.10, .9))                     # noqa: E731
    breast = lambda k, h: lambda q: np.minimum(wide(q) + k - np.abs(at(q)[1]) + teeth(at(q)[0], .46, h, .8), 2.75 - at(q)[0])       # noqa: E731
    mark(s, "Body", breast(.10, .24), plum, only=skin)
    mark(s, "Body", breast(0, .20), run(plum, violet, 4.2, 5.8), only=skin)
    mark(s, "Body", rows(at, .46, .50, 5, 13, long=.80, fat=.62, keep=lambda k, g: 1.0 * (1.02 - np.abs(g))), run(magenta, lilac, 4.4, 6.6), only=skin, coarse=.22, eps=.022, least=.06)
    # below the belt: a white belly and one round of petals under the gold
    mark(s, "Body", lambda q: np.minimum(at(q)[0] - 2.75, 1.25 - np.abs(at(q)[1])), pearl, only=skin)
    mark(s, "Body", lambda q: np.minimum(at(q)[0] - 2.75, 3.16 + teeth(at(q)[1] / (2 * np.pi) * 10 + .5, 1, .40, .5) - at(q)[0]), run(violet, magenta, 3.2, 4.2), only=skin)
    for n, i, q in s.pieces("Head"):                        # splinters of its green skull that looked into the sockets
        P, C, N = s._tri(q)
        m = P.mean(1)
        gone = (np.linalg.norm(m - A(.645, -1.24, 7.27) * np.c_[np.sign(m[:, 0]), np.ones((len(m), 2))], axis=1) < .46) & like(emerald, .96)(C.mean(1))
        s.parts[n][i] = s._back(q, P[~gone], C[~gone])
    s.ground("Body", run(emerald, mint, 3.0, 3.9), only=like((235, 0, 150), .97))


PAINT["NectarHummingbird"] = nectar_hummingbird


# ---------------------------------------------------------------- SunrisePeacock
BARE["SunrisePeacock"] = {}


def peacock_things(a):
    """the pectoral that hung before its breast, the small suns and the old lights of the hood are gone"""
    for n in ("Body", "BodyGlow"):
        a.drop(n)
    a.lift("Crown", (0, .02, .26))
    if "NeckGlow" in a.parts:
        a.out("NeckGlow", range(len(a.parts["NeckGlow"].faces)))


ALL["SunrisePeacock"] = peacock_things
OCELLI = ((.74, 5.86, .185), (.88, 5.28, .235), (.70, 4.72, .165))                                                 # on the hood: x, z, how large


def sunrise_peacock(s):
    """the sun comes up over a white body: rays of gold and teal run down from the neck; the hood has the eyes of its tail"""
    deep, sea, sky, gold, ember, rose = A(0, 92, 138), A(14, 150, 184), A(84, 232, 238), A(242, 162, 28), A(255, 92, 48), A(206, 22, 62)
    snow, lilac = A(255, 253, 244), A(196, 184, 226)
    teal = like((20, 150, 180), .93)
    cull(s, "Body|Neck|Leg.")
    s.ground("Neck", run(deep, sea, 3.6, 5.2), only=teal)
    mark(s, "Neck", lambda q: np.abs(q[:, 0]) - .62 + teeth(q[:, 2], .60, .34, .5) * 1, run(sea, sky, 4.0, 6.0), only=teal)
    rim = lambda q: np.interp(q[:, 2] - .10 * np.clip(np.abs(q[:, 0]), 0, 1), (4.12, 4.66, 5.30, 5.92, 6.34), (.48, 1.02, 1.30, 1.08, .52))                  # noqa: E731
    mark(s, "Neck", lambda q: np.minimum(np.abs(q[:, 0]) - rim(q) + .11, np.abs(q[:, 0]) - .5), gold, only=teal)
    eyes = lambda k: s.spots([(m * x, z, r * k) for x, z, r in OCELLI for m in (1, -1)], (0, 2), 0, 6)           # noqa: E731
    for k, tone in ((1.30, ember), (.82, rose)):
        mark(s, "Neck", eyes(k), tone, only=teal if k > 1 else None, side=lambda n: np.abs(n[:, 1]) > .3, coarse=.12, eps=.012, least=.03)
    # the body
    at = round_([(-1.10, 3.75), (-.98, 3.24), (-.45, 2.90), (.25, 2.75), (.95, 2.75), (1.42, 2.72), (1.8, 2.7)])
    s.ground("Body", lambda q, d: mix(lilac, snow, np.clip((q[:, 2] - 1.9) / 1.2, 0, 1)[:, None]))
    u = lambda q: at(q)[1] / (2 * np.pi) * 7 + .5                                                              # noqa: E731
    ray = lambda k, h: lambda q: .46 + k + tongues(u(q) + 14, 1, h, (1, .72), .5) - at(q)[0]                    # noqa: E731
    mark(s, "Body", ray(.20, 1.10), gold)
    mark(s, "Body", ray(0, .92), run(deep, sea, 2.4, 3.6))
    for x, dy in ((1, -.36), (-1, .20)):
        bone = thigh((.62 * x, .25, 2.70), (.80 * x, -.19 + dy, 1.86))
        n = "LegL" if x > 0 else "LegR"
        leg(s, n, bone, run(lilac, snow, 1.7, 2.8), A(32, 152, 180), (.22, .44, .785, gold))                                               # noqa: B023


def peacock_parts(done):
    return K.bald(done, "WingL WingR FinL FinR FinLGlow FinRGlow Tail TailGlow Jaw NeckGlow BodyGlow", (0, .2, 2.8), dict(Head=lambda skin, n, lo, hi, c: n in (84, 66), Neck=lambda skin, n, lo, hi, c: n in (28, 18)))


def peacock_plumes(s):
    """nine broad cards with an eye each before the sky, a short row of teal before them; the hood of a cobra is a stepped shield with two eyes on each side"""
    o = s.o
    b = K.Bird(s, "WingL WingR FinL FinR FinLGlow FinRGlow Tail TailGlow Jaw NeckGlow BodyGlow Crown CrownGlow Suns SunsGlow", gold=(255, 176, 30), rim=(255, 176, 30), teal=(18, 160, 196), deep=(0, 96, 146), sky=(80, 226, 238), ember=(255, 84, 44), rose=(176, 14, 58), white=(255, 252, 242), pearl=(206, 196, 232),
               iron=(66, 38, 74), mouth=(140, 26, 70), tongue=(255, 84, 120))
    f, j = K.heads(o, (0, -.34, -.16), 24)
    root, front = A(o.ROOT), A(0, -1, .30)
    h = b.h * 1.25
    for a in (0, 19, 38, 57, 76):
        part, g = "Tail" if a == 0 else "FinL", np.radians(a)
        d = unit(A(np.sin(g), o.BACK, np.cos(g)))
        n = unit(front - d * (front @ d))
        long = 6.15 - .22 * (a / 38) ** 2
        p = root + n * (.075 * ((a // 19) % 2))
        b.plume("spear", part, [p + d * .1, p + d * long * .5, p + d * long], n, 2.0, ("gold", "teal"), inner=((.52, .82, "ember"), (.82, 1.1, "gold")), h=h)
        R, m = np.stack([n, np.cross(d, n), d], 1), p + d * (.1 + (long - .1) * .655)                           # the eye: a dark round, a drop of light in it
        b.sheet(part, m, R, [((-2.6, 2.6), K.circle(.46, 20, 1.22), "rose")], h)
        b.sheet(part + "Glow", m, R, [((-3.6, 3.6), K.circle(.24, 16, 1.35), "light")], h, part + "Glow")
    for a, long in ((14, 2.95), (43, 2.85), (72, 2.65)):
        g = np.radians(a)
        d = unit(A(np.sin(g), o.BACK * .8, np.cos(g)))
        n = unit(front - d * (front @ d))
        p = root + n * (.24 + .06 * (a == 43))
        b.plume("card", "FinL", [p + d * .1, p + d * long * .5, p + d * long], n, 1.56, ("sky", "deep"), h=h)
    b.cuboid("Tail", root, np.eye(3), (-.36, -.26, -.20), (.36, .30, .44), "teal")
    # short wings, folded over the flank
    for i, (z, long, wide, tones) in enumerate(((2.62, 2.0, .80, ("sky", "deep")), (2.98, 1.75, .84, ("sky", "teal")), (3.32, 1.45, .80, ("gold", "white")))):
        p = A(1.02 + .05 * i, -.42 + .06 * i, z)
        b.plume("wing", "WingL", [p, p + A(.10, .5 * long, -.10), p + A(.06, long, -.34 + .10 * i)], (1, 0, .25), wide, tones)
    # the hood
    lo, hi = A(0, -1.42, 4.10), A(0, -1.02, 6.36)
    u = unit(hi - lo)
    R = np.stack([-np.cross(u, (1.0, 0, 0)) * (1 if np.cross(u, (1.0, 0, 0))[1] > 0 else -1), (1.0, 0, 0), u], 1)
    R[:, 0] = np.cross(R[:, 1], R[:, 2])
    L = np.linalg.norm(hi - lo)
    edge = lambda k: [(m * w * k, L * t) for m, q in ((1, HOODY), (-1, HOODY[::-1])) for t, w in q]             # noqa: E731
    c = lo + A(0, .20, 0)
    b.sheet("Neck", c, R, [((-1, 1), edge(1.0), "gold"), ((-2, 2), [(x * .89, L * .5 + (z - L * .5) * .93) for x, z in edge(1.0)], "teal"), ((-2.4, 2.4), [(x * .52, z) for x, z in edge(1.0)], "deep")], h)
    for m in (1, -1):
        for t, x, r in ((.70, .86, .27), (.40, .84, .24)):
            q = c + R @ A(0, x * m, L * t)
            b.sheet("Neck", q, R, [((-3.2, 3.2), K.circle(r, 16, 1.12), "ember")], b.h)
            b.sheet("NeckGlow", q, R, [((-3.9, 3.9), K.circle(r * .50, 12, 1.2), "light")], b.h, "NeckGlow")
    for i, (t, high) in enumerate(((2, .58), (3, .66), (4, .66), (5, .60), (6, .50))):                            # a ridge of gold down its nape
        d = unit(o.NECK[t + 1] - o.NECK[t - 1])
        n = np.cross((1.0, 0, 0), d)
        n = n if n[1] > 0 else -n
        b.spike("Neck", o.NECK[t] + n * .36, np.stack([(1.0, 0, 0), np.cross(n, (1.0, 0, 0)), n], 1), high, .30, 24, ("gold*.8", "gold", "gold*1.1"), None)
    # the head
    b.beak("Head", f, [(-.36, .11, .31, .31), (-.84, .16, .275, .27), (-1.20, .11, .225, .215), (-1.48, -.03, .17, .155), (-1.63, -.28, .115, .105), (-1.58, -.60, .045, .04)], ((.64, "gold"), (1.1, "iron")), h=b.h * .86)
    b.mouth(j, [(-.10, -.28, .11, .27), (-.72, -.26, .10, .21), (-1.10, -.23, .08, .14), (-1.34, -.23, .05, .07)], "gold")
    b.bars("Jaw", [j.at(q) for q in ((0, -.80, -.09), (0, -1.40, -.02))], .055, "tongue", .035)
    for m in (1, -1):
        b.bars("Jaw", [j.at(q) for q in ((.02 * m, -1.38, -.02), (.13 * m, -1.72, .02))], .035, "tongue", .03)
    # the crown hovers: a band, five points, a stone of light in each second one
    lo, hi = b.was["Crown"]
    c, r = A(0, (lo[1] + hi[1]) / 2, lo[2]), (hi[0] - lo[0]) / 2 * .80
    flat = np.array([(0, 1, 0), (0, 0, 1), (1, 0, 0)], float)
    b.hoop("Crown", c + (0, 0, .17), flat, r, r - .20, 2, "gold*.86")
    b.hoop("Crown", c + (0, 0, .17), flat, r + .06, r - .14, 1, "gold*1.08")
    for i, g in enumerate(np.radians((0, 72, 144, 216, 288))):
        d = A(np.sin(g), -np.cos(g), 0)
        T = np.stack([np.cross(d, (0, 0, 1.0)), d, (0, 0, 1.0)], 1) @ turn(x=-10)
        T = T if np.linalg.det(T) > 0 else T * (-1, 1, 1)
        q, z = c + d * (r - .06), (hi - lo)[2] * (1.0 if i == 0 else .86)
        for k, a, e in ((.29, .10, .40), (.20, .34, .60), (.12, .54, .80), (.055, .74, 1.0)):
            b.cuboid("Crown", q, T, (-k, -.07 - .14 * k, z * a), (k, .07 + .14 * k, z * e), "gold" if k > .13 else "gold*1.15")
        if i in (0, 1, 4):
            b.cuboid("CrownGlow", q, T, (-.09, -.17, z * .22), (.09, .17, z * .46), "gold", b.lit("CrownGlow")[1])
    b.lay("WingL WingR FinL FinR")


HOODY = ((.0, .30), (.10, .62), (.26, 1.08), (.54, 1.30), (.80, 1.12), (.93, .72), (1.0, .36))                      # how broad the hood is on its way up
HAIR["SunrisePeacock"] = peacock_parts


def peacock_paint(s):
    sunrise_peacock(s)
    s.mark("Body", lambda q: np.minimum(np.minimum(.62 - np.abs(q[:, 0]), -.55 - q[:, 1]), 3.05 - q[:, 2]), run(A(0, 92, 138), A(14, 150, 184), 2.0, 3.2), near=.3)               # where the pectoral hung the rays had left two loose squares
    peacock_plumes(s)


PAINT["SunrisePeacock"] = peacock_paint


# ---------------------------------------------------------------- DipperPelican
BARE["DipperPelican"] = {}


def pelican_things(a):
    """the belt lies tight round the body, the bag leans against the belly"""
    import _fit
    a.move("Bag", (-.6, -1.35, 1.8), (.6, -.3, 2.95), (0, -.92, .42), (-40, 0, 0))           # _hover.py had taken the front plate off the bag: without its feathers the bird is slimmer
    girdle(a, "Bag", ["Body"], .12)
    _fit.ground(a, "Bag", (-.6, -9, 2.2), (.6, -1.1, 3.5), (0, -.90, -.44), gap=-.14, on=["Body"])


ALL["DipperPelican"] = pelican_things


def dipper_pelican(s):
    """white below, a night sky with stars on its back; round the foot of the neck hang long violet points in the colour of its pouch"""
    night, dusk, violet, white, lilac, star_ = A(34, 14, 104), A(66, 30, 170), A(128, 72, 244), A(255, 254, 255), A(178, 166, 226), A(255, 240, 150)
    at = round_([(-.62, 4.6), (-.62, 4.16), (-.42, 3.74), (.0, 3.34), (.58, 3.08), (1.20, 2.90), (1.76, 2.80), (2.1, 2.75)])
    cull(s, "Body|Neck|Leg.", 1.2)
    s.ground("Body|Neck", lambda q, d: mix(lilac, white, np.clip((q[:, 2] - 2.2) / 1.6, 0, 1)[:, None]))
    g = lambda q: np.abs(at(q)[1])                                                                              # noqa: E731
    cape = lambda k: lambda q: 1.05 * (g(q) - np.interp(at(q)[0], (0, 1.2, 2.0, 3.6), (2.5, 2.35, 2.3, 2.4)) + k) + teeth(at(q)[0] + .1, .78, .56, .75)                               # noqa: E731
    u = lambda q: np.arctan2(q[:, 0], -(q[:, 1] + .30)) / (2 * np.pi) * 13 + 26.5                               # noqa: E731
    ruff = lambda k, h: lambda q: np.minimum(5.02 - k * .5 - q[:, 2], q[:, 2] - (4.60 + k - tongues(u(q), 1, h, (1, .62), .5)))                                                    # noqa: E731
    mark(s, "Body|Neck", ruff(0, 1.05), violet, eps=.045, least=.12)
    mark(s, "Body|Neck", ruff(.16, .92), run(dusk, night, 3.8, 4.9), eps=.045, least=.12)
    mark(s, "Body", cape(0), lambda q: mix(violet, night, np.clip((g(q) - 1.7) / 1.2, 0, 1)[:, None]))
    sky = lambda q: np.c_[(np.pi - g(q)) * 1.05, at(q)[0], at(q)[0]]                                            # noqa: E731    from the spine to each side
    seven = star([(.45, .95, .17), (.98, 1.55, .15), (.30, 1.85, .13), (.80, 2.45, .18), (.28, 3.0, .15)], (0, 1))
    mark(s, "Body", lambda q: seven(sky(q)), star_, coarse=.12)
    for x, dy in ((1, -.30), (-1, .22)):
        bone = thigh((.66 * x, .35, 2.75), (.80 * x, -.05 + dy, 2.05))
        leg(s, "LegL" if x > 0 else "LegR", bone, run(lilac, white, 1.7, 2.9), A(250, 156, 50), (.26, .46, .785, violet))      # noqa: B023


PAINT["DipperPelican"] = dipper_pelican


# ---------------------------------------------------------------- HeraldRooster
BARE["HeraldRooster"] = {}


def rooster_things(a):
    """the sun lies on its breast, the guards on the shanks"""
    import _fit
    _fit.wrap(a, "Body", (-1.1, -3, 2.4), (1.1, -1.5, 5.0), out=(0, -1, -.05), on=["Body"], gap=.0)
    a.move("JawGlow", by=(0, -.01, .05))                    # its tongue of light lies clear of the floor of the mouth
    for n in ("LegL", "LegR"):
        a.move(n, (-2, -2, .2), (2, 2, 1.4), by=(0, -.01, .02))


ALL["HeraldRooster"] = rooster_things


def herald_rooster(s):
    """round the golden sun on its breast the coat is a dark one with painted rays of fire, so that the gold stands out; hackles of gold fall from the head, embers on the thighs"""
    wine, red, flame, orange, gold, sun = A(112, 8, 26), A(206, 26, 20), A(250, 84, 20), A(255, 140, 26), A(242, 162, 28), A(255, 206, 84)
    at = round_([(-.80, 6.2), (-.78, 5.56), (-.72, 4.92), (-.76, 4.15), (-.42, 3.45), (.32, 3.05), (1.10, 2.90), (1.68, 2.86), (2.1, 2.9)])
    cull(s, "Body|Leg.")
    s.ground("Body", lambda q, d: mix(red, wine, np.clip((np.abs(at(q)[1]) - 1.0) / 1.8, 0, 1)[:, None]))
    # rays of fire round the sun
    x, z = lambda q: 1.05 * at(q)[1], lambda q: q[:, 2] - 3.68                                                   # noqa: E731
    r, w = lambda q: np.hypot(x(q), z(q)), lambda q: np.arctan2(x(q), z(q)) / (2 * np.pi) * 12 + 12.5            # noqa: E731
    burst = lambda r0, h: lambda q: np.minimum(r0 + tongues(w(q), 1, h, (1, .55), .5) - r(q), 1.6 - np.abs(at(q)[1]) * .8)                                   # noqa: E731
    mark(s, "Body", burst(1.12, 1.10), lambda q: mix(flame, gold, np.clip((r(q) - 1.1) / 1.0, 0, 1)[:, None]))
    mark(s, "Body", burst(.98, .74), lambda q: mix(wine, red, np.clip((r(q) - .9) / .9, 0, 1)[:, None]))
    # the hackles
    u = lambda q: at(q)[1] / (2 * np.pi) * 9 + 18.5                                                            # noqa: E731
    fall = lambda k, h: lambda q: .92 + k + .34 * np.clip(np.abs(at(q)[1]) / np.pi, 0, 1) + tongues(u(q), 1, h, (1, .62, .85), .5) - at(q)[0]                # noqa: E731
    mark(s, "Body", fall(.14, 1.08), flame)
    mark(s, "Body", fall(0, .92), run(orange, sun, 4.2, 6.0))
    for x_, dy in ((1, -.30), (-1, .25)):
        bone = thigh((.66 * x_, .15, 2.75), (.84 * x_, -.27 + dy, 2.03))
        leg(s, "LegL" if x_ > 0 else "LegR", bone, run(red, wine, 2.0, 3.1), A(255, 196, 66), (.40, .54, .785, flame), (.20, .46, .785, gold))      # noqa: B023


PAINT["HeraldRooster"] = herald_rooster


def rooster_tail(done):
    """the ridge of its tail: one clean flame instead of loose plates"""
    line = [(0, 1.45, 3.36), (0, 2.45, 2.96), (0, 3.32, 2.90), (.08, 4.00, 3.42), (.14, 4.22, 4.34), (.12, 4.06, 5.02)]
    ups = [(0, -.1, 1), (0, -.05, 1), (0, -.35, 1), (0, -.85, .55), (0, -1, 0), (0, -1, -.25)]
    comb = B.crest(line, ups, (.35, .62, .72, .66, .55, .25), ((180, 16, 20), (240, 70, 20), (255, 150, 30), (255, 220, 90)), .13, .62, .50, .66)
    return dict(Tail=done["Tail"] + [comb])


HAIR["HeraldRooster"] = rooster_tail


# ---------------------------------------------------------------- SherbetMacaw
BARE["SherbetMacaw"] = {}


def macaw_things(a):
    """the collar lies tight on the neck, its stone on the collar"""
    girdle(a, "Body", ["Body"], .02)


ALL["SherbetMacaw"] = macaw_things


def sherbet_macaw(s):
    """scoops of sherbet: cherry runs over orange, orange over lemon, lemon over blueberry, each in round drops"""
    wine, red, orange, lemon, blue, navy, cherry = A(150, 8, 24), A(228, 24, 24), A(255, 130, 20), A(255, 214, 50), A(30, 130, 255), A(18, 44, 176), A(255, 72, 56)
    at = round_([(-1.12, 5.56), (-.98, 4.96), (-.76, 4.46), (-.46, 3.94), (-.08, 3.46), (.42, 3.04), (.94, 2.72), (1.44, 2.46), (1.8, 2.3)])
    along_ = lambda q: at(q)[0] - .95 * (1 - np.cos(at(q)[1])) / 2                                               # noqa: E731    on the back every scoop reaches further
    u = lambda q: at(q)[1] / (2 * np.pi)                                                                         # noqa: E731
    cull(s, "Body|Leg.")
    s.ground("Body", run(navy, blue, 2.2, 3.4))
    run_ = lambda t, n, h, p=0.0: lambda q: t + drips(u(q) * n + 20 + p, 1, h) - along_(q)                       # noqa: E731
    mark(s, "Body", run_(2.62, 8, .62, .3), run(A(255, 170, 30), lemon, 2.6, 3.6), eps=.02, least=.06)
    mark(s, "Body", run_(2.10, 9, .60), run(A(246, 90, 16), orange, 3.0, 4.0), eps=.02, least=.06)
    mark(s, "Body", run_(1.46, 8, .70, .6), lambda q: mix(red, wine, np.clip((np.abs(at(q)[1]) - 1.2) / 1.8, 0, 1)[:, None]), eps=.02, least=.06)
    mark(s, "Body", lambda q: np.minimum(.80 + drips(u(q) * 9 + 20.2, 1, .44) - along_(q), 1 * (2.4 - np.abs(at(q)[1]))), cherry)
    mark(s, "Head", lambda q: np.minimum(5.85 - q[:, 2], -1.35 - q[:, 1]), A(250, 240, 220), only=like((236, 60, 50), .93))       # a splinter of the red cap that looked out below the eye
    for x, dy, dz in ((1, 0, 0), (-1, .22, -.28)):
        hip = A((.52 * x, .15, 2.75))
        bone = thigh(hip, hip + (.18 * x, -.80 + dy, -.42 + dz * .5))
        f, up, g = bone
        n = "LegL" if x > 0 else "LegR"
        leg(s, n, bone, lambda q: mix(red, wine, np.clip(up(q) / .9, 0, 1)[:, None]), A(52, 56, 98))       # noqa: B023
        mark(s, n, lambda q: np.minimum(f(q) + .05, .36 + drips(g(q) / (2 * np.pi) * 7 + 14, 1, .30) - up(q)), lemon, eps=.02, least=.06)                         # noqa: B023
        mark(s, n, lambda q: np.minimum(f(q) + .05, .14 + drips(g(q) / (2 * np.pi) * 7 + 14.4, 1, .24) - up(q)), blue, eps=.02, least=.06)                     # noqa: B023


PAINT["SherbetMacaw"] = sherbet_macaw


# ---------------------------------------------------------------- ThunderOwl
BARE["ThunderOwl"] = {}


def owl_things(a):
    """the chain of office, the stone before its brow and the bands on its legs are gone"""
    a.drop("Body")
    a.drop("LegL")
    a.drop("LegR")
    a.drop("Head", (-.3, -9, 5.6), (.3, -2.1, 6.5))


ALL["ThunderOwl"] = owl_things


def thunder_owl(s):
    """a storm by night: the cream of the breast ends in lightning, arrows of sand on it as the bars of an owl, two bolts strike down its back"""
    night, royal, azure, cream, sand, volt = A(8, 18, 92), A(28, 62, 226), A(60, 150, 255), A(255, 246, 220), A(240, 176, 84), A(255, 226, 40)
    at = round_([(-.18, 5.2), (-.24, 4.54), (-.30, 4.0), (-.20, 3.42), (.16, 2.80), (.46, 2.20), (.72, 1.72), (.85, 1.4)])
    cull(s, "Body|Leg.")
    s.ground("Body", lambda q, d: mix(mix(royal, night, np.clip((np.abs(at(q)[1]) - 1.2) / 1.6, 0, 1)[:, None]), azure, .55 * np.clip((q[:, 2] - 4.2) / .9, 0, 1)[:, None]))
    zig = lambda q: np.interp(at(q)[0] % 1.02, (0, .52, .60, 1.02), (0, .48, .04, 0))                            # noqa: E731    the long and the short stroke of a bolt
    wide = lambda q: np.interp(at(q)[0], (0, .6, 1.6, 2.6, 3.4, 3.9), (.42, .74, .86, .80, .60, .30))              # noqa: E731
    shield = lambda k: lambda q: 1.25 * (wide(q) + k - np.abs(at(q)[1])) + zig(q)                               # noqa: E731
    mark(s, "Body", shield(.17), volt)
    mark(s, "Body", shield(0), cream)
    bar = lambda q: .095 * np.clip((.98 - np.abs(q[:, 0])) / .45, 0, 1) - np.abs((q[:, 2] + .42 * np.abs(q[:, 0]) + 9.02) % .50 - .25)                                        # noqa: E731
    mark(s, "Body", lambda q: np.minimum(bar(q), shield(-.08)(q)), sand)
    back = lambda q: np.c_[np.where(at(q)[1] > 0, np.pi - at(q)[1], np.pi + at(q)[1]) * 1.25, at(q)[0]]          # noqa: E731    from the spine to each side, along the back
    strike = bolt([(.62, .5), (.98, 1.30), (.60, 1.38), (1.10, 2.30), (.70, 2.36), (.86, 3.5)], .13, back)
    mark(s, "Body", lambda q: strike(q) + .09, azure, coarse=.2, eps=.015, least=.045)
    mark(s, "Body", strike, volt, coarse=.18, eps=.015, least=.045)
    for x, dy in ((1, -.18), (-1, .10)):
        n = "LegL" if x > 0 else "LegR"
        s.ground(n, run(night, royal, .6, 2.4))
        g = lambda q: np.arctan2((q[:, 0] - .84 * x) * x, -(q[:, 1] - dy * .6))                                                               # noqa: E731, B023
        coat = lambda q: np.c_[g(q) * .62, q[:, 2]]                                                             # noqa: E731, B023
        b = bolt([(.98, 2.35), (.62, 1.86), (1.02, 1.80), (.74, 1.12)], .10, coat)
        mark(s, n, lambda q: b(q) + .08, azure, coarse=.16, eps=.015, least=.045)                                                                 # noqa: B023
        mark(s, n, b, volt, coarse=.14, eps=.015, least=.045)


def owl_parts(done):
    return K.bald(done, "WingL WingR Tail HeadGlow BodyGlow", (0, .3, 3.2), dict(Head=lambda skin, n, lo, hi, c: skin and (n in (92, 44, 42, 66) or n == 76 and hi[0] < .4)))


def owl_plumes(s):
    """two horns like bolts of lightning, a gold plate with a core of light; wings of night with a golden bar over them and ends of ice"""
    b = K.Bird(s, "WingL WingR Tail HeadGlow BodyGlow Orb OrbGlow OrbRing", rim=(40, 122, 246), ice=(88, 208, 255), heart=(24, 52, 206), deep=(16, 30, 132), foam=(150, 236, 255), gold=(246, 156, 20), brass=(178, 94, 14), iron=(40, 40, 96), night=(20, 38, 160))
    f, _ = K.heads(s.o)
    w, q = K.places(lambda H: H.wing((.98, .05, 4.65), 7.0, K.ONE, K.ONE, under=K.ONE, fold=.64, lift=34, pitch=80, size=1, seed=3, lead=K.ONE))
    b.wing("WingL", q, (6, 5), (1.12, 1.24, 1.20, 1.04), .52, tones=("rim", "deep"), over=("rim", "heart"), bands=((.76, 1.1, "ice"),), over_bands=((.62, .78, "gold"),), h=b.h * 1.3)
    b.arm("WingL", [(.80, .05, 4.65), w["elbow"], w["wrist"], w["wrist"] * .5 + w["tip"] * .5], (.36, .32, .26, .16), ("heart", "gold"), q[len(q) // 2][2])
    _, t = K.places(lambda H: H.fan((0, 1.04, 2.02), (0, .52, -.86), 1.86, 5, K.ONE, 66, up=(0, 1, .6)))
    b.blades("Tail", t, .82, ("rim", "deep"), bands=((.74, 1.1, "ice"),), h=b.h * 1.3)
    # the horns
    lines = [[(.0, -.30, .44), (.50, .56, .42), (.20, .96, .38), (.92, 1.86, .30), (.70, 2.08, .26), (1.08, 2.70, .04)], [(.44, .46, .36), (1.34, .82, .28), (1.66, 1.70, .04)]]
    for m in (1, -1):
        n = unit(f.R @ A(.15 * m, -1, .1))
        u = f.R @ A(0, .12, 1)
        u = unit(u - n * (u @ n))
        R, L, h = np.stack([n, np.cross(u, n), u], 1), [A(q) * (m, 1, 1) for q in lines], b.h * 1.45
        o = f.at((.50 * m, -.40, .50))
        p = b.strokes(b.block("Head", o, R, h), L, 1, 0, "brass")
        b.strokes(p, L, 2, .10, "gold")
        b.strokes(b.light(*b.lit("HeadGlow"), o, R, h), L, 2.6, .24, "light")
        b.bars("Head", [f.at(A(x * m, y, z)) for x, y, z in ((.04, -1.05, .15), (.30, -.96, .33), (.58, -.60, .53))], (.24, .27), ("gold", "gold*1.06"), (.20, .22), f.R @ A(0, -1, .5))
    b.cuboid("Head", f.at((0, -1.02, .17)), f.R @ turn(x=30), (-.22, -.26, -.36), (.22, .26, .30), "gold*1.1")
    b.beak("Head", f, [(-.60, .05, .17, .17), (-.92, .05, .18, .165), (-1.09, -.05, .15, .13), (-1.15, -.20, .10, .09), (-1.08, -.37, .04, .035)], ((.62, "brass*1.2"), (1.1, "iron")), h=b.h * .8)
    # the charge between them: a ball in a flat ring
    c = b.middle("OrbGlow")
    b.light(*b.lit("OrbGlow"), c, None, b.h).egg((0, 0, 0), .36, "light")
    for z in (1, -1):
        b.cuboid("Orb", c, turn(z=45), (-.11, -.11, .28 * z), (.11, .11, .52 * z), "gold")
        b.cuboid("Orb", c, turn(z=45), (-.06, -.06, .50 * z), (.06, .06, .74 * z), "gold*1.1")
    b.hoop("OrbRing", c, np.array([(0, 1, 0), (0, 0, 1), (1, 0, 0)], float), .98, .74, 1, "gold")
    b.lay("WingL WingR")


def owl_paint(s):
    thunder_owl(s)
    for n in ("LegL", "LegR"):
        s.mark(n, lambda q: .11 - np.abs(q[:, 2] - .92), A(255, 186, 34), near=.3)
    owl_plumes(s)


HAIR["ThunderOwl"], PAINT["ThunderOwl"] = owl_parts, owl_paint


# ---------------------------------------------------------------- LightningGriffin, VoyagerAlbatross, StarlightPhoenix
# they keep their plumage and are not in BARE; only their shanks were boxes that stood beside the foot: they are smooth now, grow out of the thigh and end in the knuckle of the foot
CLEAN = dict(LightningGriffin="LegF|ShinF", VoyagerAlbatross="Leg", StarlightPhoenix="Leg")
for n_ in CLEAN:
    if n_ in sys.argv and hasattr(MAIN, "HOW"):
        MAIN.HOW["smooth"] = CLEAN[n_]
