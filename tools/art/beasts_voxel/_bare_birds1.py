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
import _voxel as V
from _bare import A, mix, teeth, unit

BARE, PAINT, HAIR, ALL = {}, {}, {}, {}
PLATES = dict(cut=r"(Body|Neck|Leg|Shin)[A-Z]*\d*")          # a bird's tail is made of feathers: they stay clean, as those of the wings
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
    for n, i, q in s.pieces(which):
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
        s.parts[n][i] = s._back(q, np.concatenate([P, rest[0]]), np.concatenate([C, rest[1]]))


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
            if not q.get("skin"):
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
BARE["SkyChick"] = dict(cut=PLATES)


def chick_things(a):
    """the cord lies on the skin of the breast"""
    girdle(a, "Body", ["Body"], .11)
    press(a, "Body", (-.7, -9, 3.0), (.7, -1.5, 4.2), (0, 1, .15), sink=.30)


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


PAINT["SkyChick"] = sky_chick


# ---------------------------------------------------------------- GoldenRobin
BARE["GoldenRobin"] = dict(cut=PLATES)
ALL["GoldenRobin"] = lambda a: None                       # the older repair laid feathers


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


def robin_light(done):
    """the crumbs of light on its breast are gone; the part needs a surface, so one stays inside the body"""
    v = np.vstack([q["V"] for q in done["Body"]])
    c = (v.min(0) + v.max(0)) / 2
    return dict(BodyGlow=[dict(V=A([c + A(q) * .02 for q in ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))]), F=[(0, 1, 2), (0, 3, 1), (0, 2, 3), (1, 3, 2)], C=np.full((4, 3), 255.0), U=np.zeros((4, 2)), smooth=False)])


HAIR["GoldenRobin"] = robin_light


# ---------------------------------------------------------------- SnowPenguin
BARE["SnowPenguin"] = dict(cut=dict(cut=r"(Body|Leg|Wing)[A-Z]*"))


def penguin_things(a):
    """the cutting edges of its old scythes and the golden rims that hung in the air go; the belt lies round the whole body"""
    for s, n in ((1, "WingL"), (-1, "WingR")):
        box = lambda lo, hi: ((lo, -9, 0), (hi, 9, 4.40)) if s > 0 else ((-hi, -9, 0), (-lo, 9, 4.40))         # noqa: E731, B023
        a.drop(n, *box(1.5, 9))
        a.drop(n, (1.9 if s > 0 else -2.4, -.5, 3.8), (2.4 if s > 0 else -1.9, .0, 5.0))
        a.new["Banner"].setdefault("spots", {})["Blade" + n[-1]] = A(3.2 * s, -.36, 1.05)                       # the place of the effect goes with the tip of the fin
    a.drop("Body", (-.1, -.5, 4.6), (.1, .1, 5.1))          # a gorget that the neck had swallowed
    for x in (1, -1):
        a.drop("Body", (min(1.1 * x, 1.4 * x), -1.1, 1.3), (max(1.1 * x, 1.4 * x), -.7, 1.7))                      # studs that the belt had swallowed
    girdle(a, "Body", ["Body"], .05)
    for n in ("LegL", "LegR"):                              # room for the plates of the legs under their bands
        a.move(n, size=1.07)
    press(a, "Body", (-1.4, -2, .9), (1.4, -1.2, 4.5), (0, 1, 0), least=44, most=44)                  # the rivets lie on the rim of the breastplate


ALL["SnowPenguin"] = penguin_things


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
BARE["ClockworkCuckoo"] = dict(cut=PLATES)


def cuckoo_things(a):
    """plates that the thighs and the wings had half swallowed go"""
    for s, tag in ((1, "L"), (-1, "R")):
        a.drop("Leg" + tag)
        a.drop("Wing" + tag, (.8 if s > 0 else -1.8, -.6, 4.9), (1.8 if s > 0 else -.8, .6, 5.45))
    press(a, "Body", (-1.2, -2, 3.4), (1.2, -.9, 5.7), (0, 1, 0), least=60, most=60)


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


PAINT["ClockworkCuckoo"] = clockwork_cuckoo


# ---------------------------------------------------------------- NectarHummingbird
BARE["NectarHummingbird"] = dict(cut=dict(PLATES, face=0))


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
BARE["SunrisePeacock"] = dict(cut=PLATES)


def peacock_things(a):
    """the golden feathers of its pectoral lie on the breast"""
    import _fit
    for n in ("Body", "BodyGlow"):
        a.move(n, (-1, -3, 1.9), (1, -1, 3.4), by=(0, 0, .34), about=(0, 0, 0))
    _fit.wrap(a, "Body", (-1, -3, 2.2), (1, -1, 3.8), out=(0, -1, -.25), on=["Body", "Neck"], gap=.0, bend=.6)
    a.lift("Crown", (0, .02, .26))                          # its little suns had touched it
    if "NeckGlow" in a.parts:                               # the plates of light on its hood: eyes are painted there now, each with a drop of light (peacock_light)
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


PAINT["SunrisePeacock"] = sunrise_peacock


def peacock_light(done):
    out = [q for x, z, r in OCELLI for m in (1, -1) for q in spark(done, "Neck", (m * x, -1.2, z), (0, 1, 0), r * .52, 1.5, .10)]
    return dict(NeckGlow=out)


HAIR["SunrisePeacock"] = peacock_light


# ---------------------------------------------------------------- DipperPelican
BARE["DipperPelican"] = dict(cut=PLATES)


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
BARE["SherbetMacaw"] = dict(cut=PLATES)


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
BARE["ThunderOwl"] = dict(cut=PLATES)


def owl_things(a):
    """its leg bands were one broad box round both legs"""
    import _fix_birds
    _fix_birds.ThunderOwl(a)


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


PAINT["ThunderOwl"] = thunder_owl


# ---------------------------------------------------------------- LightningGriffin, VoyagerAlbatross, StarlightPhoenix
# they keep their plumage and are not in BARE; only their shanks were boxes that stood beside the foot: they are smooth now, grow out of the thigh and end in the knuckle of the foot
CLEAN = dict(LightningGriffin="LegF|ShinF", VoyagerAlbatross="Leg", StarlightPhoenix="Leg")
for n_ in CLEAN:
    if n_ in sys.argv and hasattr(MAIN, "HOW"):
        MAIN.HOW["smooth"] = CLEAN[n_]
