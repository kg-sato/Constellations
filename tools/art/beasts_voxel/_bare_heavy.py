"""_bare_heavy: the heavy animals without fur (see _bare.py)"""
import sys

import numpy as np

import _bare as B
import _bare_hoofs
import _crest
import _voxel as V
from _bare import A, mix, teeth, unit

BARE, PAINT, HAIR, ALL = {}, {}, {}, {}
BROWN, GOLD, GILT = (104, 46, 60), (240, 178, 50), (255, 228, 130)
if (getattr(sys.modules["__main__"], "ARGS", None) or [""])[0] in ("BalloonPiglet", "GlacierOx", "BeamCow", "HopliteBoar"):
    B.hoof_pieces = _bare_hoofs.hoof                        # the finer hoof of the hoofed animals
up_ = lambda q, a, z: np.clip((q[:, 2] - a) / (z - a), 0, 1)[:, None]                                          # noqa: E731


def H():
    """the tools of _fix_heavy.py; asked for only while a creature is built"""
    import _fix_heavy
    return _fix_heavy


# ------------------------------------------------------------------------------------------------ tools of this file

def cuff(a, part, o, way, wide, cols, near=1.1, thick=.06, rim=.05, on=None):
    """a band round the clean skin of a limb where a cut at o across `way` meets it; it touches all round. -> at(direction) = (a place on it, the way out)"""
    import _fit
    pts = np.vstack([_fit.dense(_fit.skin_faces(a, n)) for n in (on or [part])])
    q, at = H().strap(pts[np.linalg.norm(pts - A(o), axis=1) < near], o, way, wide, cols, thick, rim)
    a.b.put(part, q, studs=False)
    return at


def bare_part(a, part):
    """takes off all that a part wears"""
    for n in (part, part + "Glow"):
        if n in a.parts:
            a.out(n, [j for g in a.pieces(n) for j in g[0]])


def shift(a, part, lo, hi, about, by, size):
    """as Air.move(), but in place: Air.out() does not count down `kept`, so after a move faces of the skin pass for pieces of the gear"""
    from mathutils import Vector
    p = a.parts[part]
    for i in {i for j in a.pick(part, lo, hi) for i in p.faces[j]}:
        p.verts[i] = Vector((A(tuple(p.verts[i])) - about) * size + about + by)


def hug(a, part, out, lo=(-9, -9, -9), hi=(9, 9, 9), on=None, **k):
    """a plate is bent over the skin under it, so that its edges touch too"""
    import _fit
    _fit.wrap(a, part, lo, hi, A(out), on, **k)


def fan(root, tips, tones, out, thick=.10, fold=.5, dip=.30, m=5, bend=0.0):
    """a fin in one closed piece, folded like a paper fan: rays run from `root` to `tips`, between them the edge draws back by the share `dip`. root = one place, or one for each tip; tones = from root to edge;
    out = the way its broad side looks, fold = how much less thick it is between two rays, bend = how far its rays arch along `out`"""
    tips, out = A(tips), unit(out)
    n = len(tips)
    root = np.tile(A(root), (n, 1)) if np.ndim(root) == 1 else A(root)
    R, T, k = [], [], []
    for i in range(n):
        R.append(root[i]), T.append(tips[i]), k.append(1)
        if i < n - 1:
            r, t = (root[i] + root[i + 1]) / 2, (tips[i] + tips[i + 1]) / 2
            R.append(r), T.append(t + (r - t) * dip), k.append(fold)
    R, T, k = A(R), A(T), A(k)
    c = np.atleast_2d(A(tones))
    rings, cols = [], []
    for u in np.linspace(0, 1, m):
        p = R + (T - R) * u + out * (bend * np.sin(np.pi * u))
        w = (thick * k * (1 - u) ** .8 + .012)[:, None] * out
        tone = A([np.interp(u, np.linspace(0, 1, len(c)), v) for v in c.T])
        rings.append(np.vstack([p + w, (p - w)[::-1]]))
        cols.append(np.vstack([tone * (.66 + .42 * k[:, None]), (tone * (.66 + .42 * k[:, None]))[::-1]]))
    return dict(B.loft(rings, cols), skin=True)


def round_(q):
    """a way round the trunk for borders: along the flank it is y, before the breast and behind the rump it runs across, so that teeth go on there"""
    return q[:, 1] - .95 * np.abs(q[:, 0]) * np.clip(q[:, 1], -1, 1)


def drops(u, step, long, seed=3, gap=.0):
    """icicles: how far a border hangs down at the places u; every one has a length of its own"""
    n = np.random.default_rng(seed).uniform(.35, 1, 64)
    i = np.floor(u / step)
    f = np.abs(u / step - i - .5) * 2
    return long * n[i.astype(int) % 64] * np.clip(1 - f - gap, 0, 1)


# ---------------------------------------------------------------- BalloonPiglet
BARE["BalloonPiglet"] = {}
SACS = (((0, .95, 6.05), 1.0, (30, 120, 255)), ((1.02, .55, 5.20), .78, (255, 48, 72)), ((-1.02, .55, 5.20), .78, (255, 206, 40)), ((.62, 1.90, 5.05), .74, (150, 70, 246)), ((-.62, 1.90, 5.05), .74, (52, 206, 120)))
KNOT = A((0, 1.00, 3.86))                                  # where the strings are tied: the ring on its harness


def balloon(c, r, tone):
    """a toy balloon: round above, drawn in to its knot, a string to the harness. -> (its pieces, the lights that shine on it)"""
    c, tone = A(c), A(tone)
    way = unit(c - KNOT)                                    # it pulls at its string
    x = unit(np.cross((0, 1.0, 0), way))
    y = np.cross(way, x)
    prof = ((-1.20, .07), (-1.12, .16), (-.92, .40), (-.62, .70), (-.25, .92), (.12, 1.0), (.46, .90), (.74, .67), (.92, .37), (.985, .13))
    n = 14
    g = 2 * np.pi * np.arange(n) / n
    at = lambda z, q, t, k=1.0: c + r * k * (way * z + x * np.cos(t) * q + y * np.sin(t) * q)                  # noqa: E731
    ring = [[at(z, q, t) for t in g] for z, q in prof]
    cols = [np.tile(mix(tone * .70, np.minimum(tone * .98 + 8, 255), np.clip((z + 1.2) / 2.2, 0, 1)), (n, 1)) for z, _ in prof]
    body = V.sheet(ring, np.vstack(cols), True)
    knot = B.loft([[at(z, q, t) for t in g[::2]] for z, q in ((-1.16, .06), (-1.26, .10), (-1.42, .20), (-1.44, .12))], [tone * .55, tone * .75, tone * .95, tone * .5])
    a = at(-1.30, 0, 0)
    m = (a + KNOT) / 2 + x * .10 * r + A((0, 0, -.08))
    string = V.tube([a, m, KNOT], [.032] * 3, (255, 244, 226), up=(0, 1, 0), n=5, m=7)
    shine = []
    side = -1 if c[0] < 0 else 1
    for t0, z0, wide, high in ((-np.pi / 2 + .72 * side, .40, .25, .33), (-np.pi / 2 + .60 * side, -.12, .11, .10)):                 # a pane of light and a small one below it, as on a wet sweet
        rows = []
        for v in np.linspace(-1, 1, 5):
            z = z0 + v * high
            q = np.interp(z, *zip(*prof))
            w = wide * np.sqrt(max(1 - (v * .97) ** 2, 0)) + .02
            rows.append([at(z, q, t0 + e * w / max(q, .3), 1.018) for e in np.linspace(-1, 1, 5)])
        P = A(rows)
        F_ = [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for i in range(4) for j in range(4)]
        q = P.reshape(-1, 3)
        if np.dot(np.cross(q[1] - q[0], q[5] - q[0]), q[0] - c) < 0:
            F_ = [f[::-1] for f in F_]
        shine.append(dict(V=q, F=F_, C=np.tile(A((255.0, 255, 255)), (25, 1)), U=np.zeros((25, 2)), smooth=True, shared=True))
    return [body, knot, string], shine


def piglet_parts(done):
    deep = A(20, 78, 214)
    grain = lambda: [dict(V=A([(0, 0, 3), (.02, 0, 3), (0, .02, 3), (0, 0, 3.02)]), F=[(0, 2, 1), (0, 1, 3), (0, 3, 2), (1, 2, 3)], C=np.tile(deep, (4, 1)), U=np.zeros((4, 2)), smooth=False)]      # noqa: E731      sail and wings: piglet_sails()
    bags, lights = zip(*[balloon(*s) for s in SACS])
    end = [(0, 2.15, 2.78), (.10, 2.80, 2.72), (.34, 3.25, 2.35), (.42, 3.62, 2.60), (.30, 3.80, 3.0)]
    tail = B.tail(end, (.24, .19, .15, .13, .12), ((232, 96, 170), (232, 96, 170)), soft=0, m=8)
    return dict(Sail=grain(), WingL=grain(), WingR=grain(), Balloons=[q for b in bags for q in b], BalloonsGlow=[q for b in lights for q in b], Tail=tail)


HAIR["BalloonPiglet"] = piglet_parts


def balloon_piglet(a):
    h, o = H(), H().own()
    cols = (BROWN, GOLD, GILT)
    for q in [g for g in a.pieces("Body") if np.ptp((g[2][0], g[3][0])) > 1.9]:
        a.out("Body", next(g for g in a.pieces("Body") if np.ptp((g[2][0], g[3][0])) > 1.9)[0])
    for y in (.32, 1.18):
        cuff(a, "Body", (0, y, 2.8), (0, 1, 0), .24, cols, 3.0, .05, .04)
    for t, s in (("L", 1), ("R", -1)):
        hug(a, "LegF" + t, (s, 0, 0))
        h.seat(a, "LegH" + t, (-9, -9, 0), (9, 9, 9), (s, 0, 0), slope=True)
        h.seat(a, "Body", (.9 if s > 0 else -9, -.2, 2.4), (9 if s > 0 else -.9, 1.7, 3.6), (s, 0, 0), ["Body"], turn_=False)
    for t, (_, k, w, f) in o.LEGS.items():
        bare_part(a, "Shin" + t)
        k, w = A(k), A(w)
        cuff(a, "Shin" + t, k * .30 + w * .70, w - k, .26, cols, .8)
    f = a.b.head
    h.seat(a, "Head", f.at((0, -.42, .70)) - A(.7, .75, .75), f.at((0, -.42, .70)) + A(.7, .75, .75), f.R @ unit(A(0, -.62, 1.0)), turn_=False)
    j = a.b.jaw                                             # its tusks: one pair that grows out of the corners of the lower jaw
    q = B.claw([j.at(p) for p in ((.32, -1.02, -.34), (.68, -1.32, -.36), (.98, -1.46, -.04), (1.0, -1.42, .42), (.88, -1.22, .80))], .175 * j.k, (246, 232, 214), (236, 110, 170), j.R @ A((-1.0, 0, .3)), True, 9)
    h.add(a, "Jaw", *q, *[B.flip(p) for p in q])


ALL["BalloonPiglet"] = balloon_piglet


def piglet_coat(s):
    blush, pink, rose, plum = A(255, 178, 212), A(255, 120, 184), A(236, 52, 146), A(170, 18, 116)
    skin = lambda c: (c[:, 1] > .40 * c[:, 0]) & (c[:, 1] < .78 * c[:, 0])                                     # noqa: E731   not its brows, its hooves, its nose
    s.ground("Body|Leg..|Shin..|Head|Jaw", lambda q, d: mix(blush, pink, up_(q, 1.0, 2.9)), only=skin)
    cloud = lambda q: q[:, 2] - 3.42 + .42 * np.abs(np.sin(round_(q) * np.pi / .92)) ** .7                    # noqa: E731   the hem of its mantle: a bank of clouds with a white rim
    s.mark("Body|Leg..", lambda q: cloud(q) + .15, (255, 226, 240), .17, only=skin)
    s.mark("Body|Leg..", cloud, lambda q: mix(rose, plum, up_(q, 3.0, 4.2)), .17)


def piglet_sails(s):
    """the sail on its neck in four blades, each wing in four long blades and three short ones over their roots, three blades at the tail's end"""
    c = _crest.Crest(s.parts, s.o.PID, fresh="Sail WingL WingR", rim=(30, 104, 236), deep=(24, 92, 226), sky=(52, 156, 255), light=(112, 198, 255), pale=(190, 238, 255))
    c.fires("Sail", None, [(0, y) for y in (-2.05, -1.55, -1.00, -.45)], (.80, 1.12, 1.16, .88), .74, .58, tones=("rim", "pale", "sky"), shine=False, lick=0)
    r = A(1.12, -.55, 3.66)
    for e, n in ((1, "WingL"), (-1, "WingR")):
        k, up = A(e, 1, 1), unit(A(.35 * e, -.55, .75))
        far = [A(q) for q in ((2.95, -.30, 5.35), (3.35, .75, 4.75), (3.05, 1.60, 3.95), (2.15, 1.95, 3.30))]
        for i, (tip, long, wide, lift) in enumerate([*((q, 1.04, 1.24, 0) for q in far), *(((q + v) / 2, .60, .90, .09) for q, v in zip(far, far[1:]))]):
            o = r + (.02, -.10 + .12 * (i % 4), .08 - .10 * (i % 4))
            d = (tip - o) * long
            c.quill(n, [(o + d * u) * k + up * (lift + .16 * np.sin(np.pi * u)) for u in (-.06, .35, .70, 1)], up, wide, ("deep", "sky") if not lift else ("sky", "light"), bands=((.60, .80, "light"), (.80, 1.1, "pale")), thick=(.5, 1.0, 1))
    for tip in ((.30, 3.62, 3.70), (.30, 4.14, 3.66), (.30, 4.38, 3.18)):
        a = A(.30, 3.74, 2.84)
        c.feather("Tail", [a, (a + tip) / 2, A(tip)], (1, 0, 0), .40, ("deep", "sky"), bands=((.70, 1.1, "pale"),), thick=(.5, 1.0, 1))
    c.lay()


def piglet_paint(s):
    piglet_coat(s)
    piglet_sails(s)


PAINT["BalloonPiglet"] = piglet_paint


# ---------------------------------------------------------------- GlacierOx
BARE["GlacierOx"] = dict(wide=1.12)


def glacier_ox(a):
    h, o, f = H(), H().own(), a.b.head
    for g in a.pieces("Body"):                              # the belt hung stiff before the breast: a collar behind the head, the bell at the throat
        if np.ptp(A((g[2], g[3])), 0)[0] > 2.3 and np.ptp(A((g[2], g[3])), 0)[2] > 2.0 and g[4][0] > 1.5 * g[4][2]:
            a.out("Body", g[0])
            break
    a.move("Body", (-.6, -3.6, .5), (.6, -2.3, 2.0), (0, .66, .60), size=.94)
    cuff(a, "Body", (0, -2.10, 3.1), (0, -1, .04), .30, (o.NAVY, o.METAL[1], o.METAL[2]), 3.0, .07, .05)
    a.out("Head", [i for g in a.pieces("Head") for i in g[0] if len(g[0]) in (44, 92)])                         # ropes and ribbons of the old horns
    blue = [(20, 70, 200), (26, 104, 232), (60, 160, 255), (150, 220, 255), (246, 253, 255)]
    k = o.HEAD_K
    for s in (1, -1):                                       # the horns: one sweep of glacier ice in clean rings, thickest beside the brow
        path = [f.at(A(p) * (s, 1, 1)) for p in ((.12, -.02, .52), (.55, .10, .60), (1.20, .18, .62), (1.88, -.06, .74), (2.36, -.62, 1.10), (2.40, -1.26, 1.90))]
        h.add(a, "Head", *B.tail(path, [t * k for t in (.22, .33, .34, .28, .18, .02)], blue, n=8, m=15, up=(0, 1, 0)), *h.ropes(path, .335 * k, .335 * k, (.36,), .075, (226, 190, 132)), *h.ropes(path, .235 * k, .235 * k, (.66,), .065, (226, 190, 132)))
    h.plug(a, o.CREAM)


ALL["GlacierOx"] = glacier_ox


def ox_coat(s):
    earth, rust, sand = A(98, 32, 22), A(186, 80, 34), A(236, 150, 78)
    deep, ice, frost = A(46, 128, 236), A(142, 212, 255), A(244, 252, 255)
    brown = lambda c: c[:, 0] > 1.5 * c[:, 2]                                                                    # noqa: E731
    s.ground("Body", lambda q, d: mix(earth, rust, up_(q, 1.7, 3.3)))
    s.ground("Leg..", lambda q, d: mix(earth, rust, up_(q, 1.0, 2.6)), only=brown)
    hem = lambda q: 3.62 - .10 * q[:, 1] - drops(round_(q), .64, 1.45)                                  # noqa: E731   the glacier melts down its flanks and freezes to icicles
    s.mark("Body|Leg..", lambda q: q[:, 2] - hem(q) + .10, frost, .13)
    s.mark("Body|Leg..", lambda q: q[:, 2] - hem(q) - .06, lambda q: mix(ice, deep, up_(q, 2.7, 4.1)), .13)


PAINT["GlacierOx"] = ox_coat


def ox_tail(done):
    line = [(0, 2.45, 3.10), (0, 2.90, 3.00), (0, 3.14, 2.55), (0, 3.20, 1.95), (0, 3.22, 1.35), (0, 3.26, .95)]
    return dict(Tail=B.tail(line, (.24, .20, .18, .26, .32, .10), ((120, 44, 24), (186, 80, 34), (120, 44, 24)), [(.62, 1.0, (142, 212, 255))], (244, 252, 255), soft=0, m=10))


HAIR["GlacierOx"] = ox_tail


# ---------------------------------------------------------------- the mammoths
BARE["EpochMammoth"] = dict(wide=1.10, cubes=dict(step=.97))
BARE["FrostMammoth"] = dict(wide=1.10)


def epoch_mammoth(a):
    h, o = H(), H().own()
    a.out("Body", [i for g in a.pieces("Body") if g[4].max() < 40 for i in g[0]])                              # a dark band that lay between the locks like a hole
    for t in "LR":
        k = o.LEGS["F" + t]
        for n in ("ShinF" + t, "GlowShinF" + t):             # the greave ends above the anklet
            shift(a, n, (-9, -9, k[4] + 1.0), (9, 9, k[4] + 3.0), A((k[2][0], k[2][1] - .8, k[4] + 1.45)), A((0, 0, .42)), .74)
        box = (-9, -9, k[4] + 1.0), (9, 9, k[4] + 3.5)
        mid = lambda: np.mean([tuple(a.parts["ShinF" + t].verts[i]) for j in a.pick("ShinF" + t, *box) for i in a.parts["ShinF" + t].faces[j]], 0)         # noqa: E731, B023
        was = mid()
        h.seat(a, "ShinF" + t, *box, (0, -1, 0), slope=True)
        shift(a, "GlowShinF" + t, *box, was, mid() - was, 1.0)
        for q in a.parts["Ear" + t].verts:                  # the smooth ears lay over the plates of the shoulders
            q[0], q[2] = q[0] - (.22 if t == "L" else -.22), q[2] + .20
    for n in ("BannerL", "BannerR"):                        # the banners stood in its back on the foot of their poles
        a.drop(n, (-9, 2, 4.2), (9, 3, 4.6))
        a.pole(n, 5.02)
        a.lift(n, (.12 if n[-1] == "L" else -.12, .40, -.10), motion="reign")
    a.out("Body", a.pick("Body", (-1, -1.5, 5.6), (1, -.8, 6.4)))                                                # two prongs of the hourglass came through its neck as splinters


ALL["EpochMammoth"] = epoch_mammoth


def epoch_coat(s):
    night, violet, lilac, amber = A(38, 24, 82), A(84, 58, 160), A(132, 100, 206), A(255, 188, 66)
    purple = lambda c: (c[:, 2] > c[:, 0]) & (c[:, 0] > .95 * c[:, 1]) & (c[:, 2] > 45)                           # noqa: E731
    s.ground("Head|Jaw|Trunk.?|Ear.", lambda q, d: mix(violet, lilac, up_(q, 2.6, 6.6)), only=purple)
    s.ground("Body", lambda q, d: mix(night, violet * .8, up_(q, 2.6, 3.6)))
    s.ground("Leg..|Shin..", lambda q, d: mix(night, violet * .8, up_(q, .3, 3.6)), only=purple)
    low = lambda q: q[:, 2] - 3.72 + .05 * q[:, 1]                                                               # noqa: E731   the hem of its coat: a line of gold ...
    s.mark("Body|Leg..", lambda q: low(q) + .06, amber, .5)
    s.mark("Body|Leg..", lambda q: low(q) - .06, lambda q: mix(violet, lilac, up_(q, 3.4, 5.6)), .5)

    def glasses(q):                                         # ... and under it a row of hourglasses, as on its saddle cloth
        u, t = np.abs(q[:, 1, None] - (-.52, .28, 1.08, 1.88)).min(1), np.abs(low(q) + .52)
        return np.minimum(.28 - t, t * .74 + .03 - u)
    s.mark("Body|Leg..", glasses, amber, .11, side=lambda n: np.abs(n[:, 0]) > .5)


PAINT["EpochMammoth"] = epoch_coat


def epoch_tail(done):
    line = [(0, 2.60, 3.80), (0, 3.20, 3.78), (0, 3.62, 3.30), (0, 3.78, 2.60), (0, 3.92, 2.02)]
    return dict(Tail=B.tail(line, (.30, .28, .26, .34, .12), ((92, 58, 168), (92, 58, 168), (40, 24, 84)), [(.58, .66, (255, 184, 62)), (.76, 1.0, (255, 184, 62))], (255, 226, 140), soft=0, m=9))


HAIR["EpochMammoth"] = epoch_tail


def frost_mammoth(a):
    o = H().own()
    for t, (_, k, (x, y), r) in o.LEGS.items():             # the anklets were made for thinner legs
        bare_part(a, "Shin" + t)
        p = A((x, y, 0)) * .55 + A(k) * .45
        at = cuff(a, "Shin" + t, (p[0], p[1], 1.0), (0, 0, 1), .38, (o.ROYAL[1], o.METAL[1], o.METAL[2]), 1.2, .07, .06)
        if t[0] == "F":
            q, out = at((0, -1, 0))
            a.b.put("Shin" + t, o.K.stone(q + out * .06, out, .19, o.LIGHT, o.METAL), studs=False)


ALL["FrostMammoth"] = frost_mammoth


def frost_coat(s):
    snow, mist, deep, blue, pale = A(255, 253, 250), A(214, 222, 252), A(26, 62, 176), A(48, 122, 240), A(112, 186, 255)
    s.ground("Body", lambda q, d: mix(mist, snow, up_(q, 2.4, 4.4)))
    s.ground("Leg..", lambda q, d: mix(mist, snow, up_(q, 1.4, 3.4)), only=lambda c: c.min(1) > .55 * c.max(1))
    peak = lambda q, step, high, p: teeth(round_(q), step, high, .5, p)                                           # noqa: E731   a range of mountains under its white coat, a paler one behind
    s.mark("Body|Leg..", lambda q: 2.75 + peak(q, 1.15, 1.15, .30) - q[:, 2], pale, .2)
    s.mark("Body|Leg..", lambda q: 2.2 + peak(q, .86, 1.05, .0) - q[:, 2], lambda q: mix(deep, blue, up_(q, 1.4, 3.0)), .2)
    s.mark("Head", lambda q: q[:, 2] - 6.05 - .30 * np.abs(q[:, 0]) + teeth(np.abs(q[:, 0]) * .9 + q[:, 1] * .75, .52, .55, .5), snow, .14, only=lambda c: (c[:, 2] > 1.6 * c[:, 0]) & (c[:, 1] > 1.15 * c[:, 0]))      # snow lies on its crown


PAINT["FrostMammoth"] = frost_coat


def frost_tail(done):
    line = [(0, 2.30, 3.60), (0, 2.88, 3.58), (0, 3.22, 3.10), (0, 3.36, 2.44), (0, 3.50, 1.90)]
    return dict(Tail=B.tail(line, (.28, .27, .25, .33, .12), ((255, 253, 250), (255, 253, 250), (214, 222, 252)), [(.62, 1.0, (48, 122, 240))], (150, 210, 255), soft=0, m=9))


HAIR["FrostMammoth"] = frost_tail


# ---------------------------------------------------------------- DuneCamel
BARE["DuneCamel"] = dict(nails=1)


def dune_camel(a):
    h, o = H(), H().own()
    h.plug(a, o.SAND)
    for t, (_, k, w, foot) in o.LEGS.items():
        s = 1 if t[1] == "L" else -1
        a.out("Shin" + t, a.pick("Shin" + t, (-9, -9, .8), (9, 9, 1.45)))
        k, w = A(k), A(w)
        at = cuff(a, "Shin" + t, k * .28 + w * .72, w - k, .42, (o.LEATHER, o.BRONZE[1], o.BRONZE[2]), 1.0, .07, .05)
        if t[0] == "F":
            h.seat(a, "Shin" + t, (-9, -9, 1.5), (9, 9, 9), (0, -1, 0), gap=.09)
        hug(a, "Leg" + t, (s, 0, 0))


ALL["DuneCamel"] = dune_camel


def camel_coat(s):
    light, sand, clay, rust, red = A(250, 200, 134), A(238, 168, 98), A(214, 118, 56), A(158, 72, 42), A(226, 36, 40)
    own = lambda c: (c[:, 0] > 1.4 * c[:, 2]) & (c[:, 1] > .5 * c[:, 0])                                          # noqa: E731   not the rock, the lava
    s.ground("Body|Neck|Leg..|Shin..", lambda q, d: mix(sand, light, up_(q, 2.6, 5.2)), only=own)
    wave = lambda q, k, p: .22 * np.sin(round_(q) * 2.1 + p) + .10 * np.sin(round_(q) * 4.7 + 2 * p) + k             # noqa: E731   dunes, one behind the other
    for k, p, c in ((3.72, 0.0, mix(sand, clay, .55)), (3.22, 1.7, clay), (2.68, 3.1, rust)):
        s.mark("Body|Leg..", lambda q: wave(q, k, p) - q[:, 2], c, .3, only=own)                                 # noqa: B023
    way = B.along(H().own().NECK)                            # a ring of war paint round its neck
    s.mark("Neck", lambda q: (.036 - np.abs(way(q)[0] - .60)) * 4.6, red, .13, only=own)


PAINT["DuneCamel"] = camel_coat


# ---------------------------------------------------------------- HopliteBoar
BARE["HopliteBoar"] = {}
JAVELINS = (.42, .74, 1.04)                                # how far from the ridge they lie


def hoplite_boar(a):
    import _fit
    from mathutils import Vector
    h, o = H(), H().own()
    for g in sorted(a.pieces("Body"), key=lambda g: -len(g[0]))[:2]:                                           # both belts, tight on the trunk
        a.out("Body", g[0])
    a.out("Body", [i for g in a.pieces("Body") if abs(g[1][0]) > 1.1 and g[1][1] > -.1 and g[1][2] < 3.0 for i in g[0]])        # the leather skirt hung beside it like a torn rag
    cuff(a, "Body", (0, .44, 3.0), (0, 1, 0), .36, (o.PLATE[1], o.PLATE[0], o.PLATE[2]), 3.0, .07, .05)
    cuff(a, "Body", (0, -.32, 3.2), (0, 1, 0), .24, ((140, 62, 52), (84, 38, 40), (170, 92, 72)), 3.0, .05, .03)
    h.seat(a, "Body", (-9, -2.2, 1.8), (-1.6, -.2, 4.4), (-1, 0, 0), ["LegFR", "Body"], gap=-.10, level=.45, slope=True)
    for t in "LR":
        bare_part(a, "ShinH" + t)
        k, w = (A(q) for q in o.LEGS["H" + t][1:3])
        cuff(a, "ShinH" + t, k * .42 + w * .58, w - k, .26, (o.PLATE[1], o.PLATE[0], o.PLATE[2]), .8)
        h.seat(a, "ShinF" + t, (-9, -9, 0), (9, 9, 9), (0, -1, 0), slope=True)
    a.lift("Shield", (-.26, 0, 0))
    # its six javelins lie side by side along its back behind the shield, three on each side, held by a clasp of bronze
    way = unit(A(0, -.90, .44))
    for s, n in ((1, "SpearsL"), (-1, "SpearsR")):
        shafts = sorted([g for g in a.pieces(n + "Glow") if len(g[0]) == 16], key=lambda g: abs(g[1][0]))
        tree = _fit.tree(a, ["Body"])
        sets = []
        for g in shafts:              # what belongs to one javelin: all pieces along the line of its shaft
            V_ = _fit.verts(a, n + "Glow", g[0])
            c = V_.mean(0)
            d = np.linalg.svd(V_ - c, full_matrices=False)[2][0]
            d = d if d[1] < 0 else -d
            ids = {m: [i for p in a.pieces(m) if np.linalg.norm(np.cross(p[1] - c, d)) < .16 for i in p[0]] for m in (n, n + "Glow")}
            sets.append((c, d, ids))
        for x, (c, d, ids) in zip(JAVELINS, sets):
            hit = {y: tree.ray_cast(Vector((x * s, y, 9)), Vector((0, 0, -1)), 20)[0] for y in (.7, 1.0, 1.3, 1.6, 1.9)}
            top = max(p.z + (y - 1.0) * way[2] / -way[1] for y, p in hit.items() if p)
            R = A(Vector(d).rotation_difference(Vector(way)).to_matrix())
            at = A((x * s, 1.55, top + .20 - .55 * way[2] / -way[1]))
            for m, f_ in ids.items():
                p = a.parts[m]
                for i in {i for j in f_ for i in p.faces[j]}:
                    p.verts[i] = Vector(R @ (A(tuple(p.verts[i])) - c) * .80 + at)
        a.lift(n)                                           # it stays a part of its own that the move can throw


ALL["HopliteBoar"] = hoplite_boar


def boar_parts(done):
    night, plum, copper, gold = A(40, 24, 50), A(92, 50, 84), A(232, 118, 52), A(255, 206, 120)
    line = [(0, -1.05, 4.72), (0, -.45, 4.78), (0, .30, 4.36), (0, 1.10, 3.82), (0, 1.90, 3.52), (0, 2.45, 3.20)]
    ridge = B.crest(line, [(0, .2, 1), (0, .35, 1), (0, .6, 1), (0, .6, 1), (0, .7, 1), (0, 1, .8)], (.45, .72, .66, .56, .44, .20), (night, plum, copper, gold), .17, .50, .50, .70)
    tail = B.tail([(0, 2.35, 2.90), (.05, 2.86, 3.14), (.15, 3.10, 3.66), (.10, 3.02, 4.16), (.02, 2.90, 4.60)], (.22, .17, .14, .24, .05), ((92, 62, 98), (92, 62, 98), (40, 24, 50)), [(.60, 1.0, (44, 112, 240))], (190, 226, 255), soft=0, m=9)
    return dict(Body=done["Body"] + [dict(ridge, skin=False)], Tail=tail)


HAIR["HopliteBoar"] = boar_parts


def boar_coat(s):
    night, plum, mauve, copper = A(50, 34, 52), A(104, 76, 100), A(150, 92, 96), A(240, 144, 78)
    own = lambda c: (c[:, 2] > .8 * c[:, 0]) & (c.max(1) < 190)                                                   # noqa: E731
    s.ground("Body|Leg..|Shin..|Head|Jaw", lambda q, d: mix(night, plum, up_(q, .6, 3.6)), only=own)

    def stripes(q):                                         # the stripes of a young wild boar run along its flank and out into points
        got = np.full(len(q), -9.0)
        for y0, y1, z0, w in ((.0, 2.0, 3.95, .16), (.15, 2.2, 3.42, .18), (.0, 2.0, 2.92, .17)):
            t = (q[:, 1] - y0) / (y1 - y0)
            got = np.maximum(got, w * np.minimum(np.minimum(t / .12, (1 - t) / .62), 1) - np.abs(q[:, 2] - z0 + .40 * (q[:, 1] - y0)))
        return got
    s.mark("Body|LegH.", stripes, lambda q: mix(copper, mauve, np.clip(q[:, 1] * .45, 0, 1)[:, None]), .14, only=own)


PAINT["HopliteBoar"] = boar_coat


# ---------------------------------------------------------------- BeamCow
BARE["BeamCow"] = {}


def beam_cow(a):
    h, o = H(), H().own()
    h.plug(a, o.GREY)
    bell = a.out("Ring", a.pick("Ring", (-.5, -4, .5), (.5, -2.5, 1.45)))                                       # the bell hung from the great ring; it is hers: it hangs from a collar at her throat
    v = np.vstack([q for q, *_ in bell])
    c, by = (v.min(0) + v.max(0)) / 2, A(0, -2.92, 2.14)
    a.into("Body", [([tuple((A(p) - c) * .92 + by) for p in q], *k) for q, *k in bell])
    cuff(a, "Body", (0, -2.30, 3.45), (0, -.97, .24), .26, ((66, 62, 140), (246, 184, 60), (255, 230, 136)), 3.0, .07, .05)
    for g in [g for g in a.pieces("Body") if np.ptp((g[2][0], g[3][0])) > 2.3 and abs(g[1][1] + .05) < .2]:
        a.out("Body", g[0])
        cuff(a, "Body", (0, -.05, 3.36), (0, 1, 0), .40, (o.FIELD[1], o.METAL[1], o.METAL[2]), 3.0, .08, .06)
        break
    for t in "LR":
        a.out("ShinF" + t, [i for g in a.pieces("ShinF" + t) if len(g[0]) == 64 for i in g[0]])
        cuff(a, "ShinF" + t, A(o.LEGS["F" + t][2]) + (0, -.02, -.10), (0, 0, 1), .24, ((246, 184, 60), (168, 98, 26), (255, 230, 136)), .8, .05, .03)
    for n in ("Body", "BodyGlow"):                          # the thin cooling plates on her spine: cow_plates()
        a.out(n, a.pick(n, (-.7, .7, 4.36), (.7, 3.2, 5.6)))
    a.lift("Ring", (0, 3.0, 2.15), (-68, 0, 0), .60, "spin")            # the ring of the beam lies in the air over her back, under the saucers that draw it
    for t, s in (("L", 1), ("R", -1)):
        hug(a, "LegF" + t, (s, 0, 0), gap=.05, bend=.3)


ALL["BeamCow"] = beam_cow


def cow_coat(s):
    white, shade, navy, ink = A(255, 255, 255), A(214, 216, 246), A(58, 50, 168), A(34, 30, 104)
    coat = lambda c: (c[:, 2] >= c[:, 0] * .98) & (c.max(1) > 40)                                                 # noqa: E731
    s.ground("Body", lambda q, d: mix(shade, white, up_(q, 2.2, 3.8)), only=coat)
    s.ground("LegF.", lambda q, d: mix(shade, white, up_(q, 1.6, 3.4)), only=coat)
    s.mark("Body|LegF.", s.spots([(-2.05, 4.35, .62, 1.3), (-1.05, 3.05, .50, 1.35), (-.70, 4.60, .58, 1.2), (-1.95, 2.75, .34, 1.2), (.32, 3.55, .46, 1.0), (-.35, 2.45, .36, 1.4)], (1, 2), .26, 6), lambda q: mix(ink, navy, up_(q, 2.2, 4.6)), .24, only=coat)


def cow_plates(s):
    """a mane of four blades on her neck, four cooling plates with a green heart on the machine behind"""
    c = _crest.Crest(s.parts, s.o.PID, ink=(34, 32, 104), violet=(66, 58, 184), lilac=(140, 128, 246), navy=(28, 28, 84), steel=(78, 78, 176))
    c.fires("Body", None, [(0, y) for y in (-2.12, -1.62, -1.08, -.55)], (.84, 1.06, 1.04, .84), .70, .60, tones=("ink*1.5", "lilac", "violet*1.25"), shine=False, lick=0)
    c.fires("Body", "BodyGlow", [(0, y, 4.20) for y in (.92, 1.40, 1.88, 2.32)], (1.12, 1.30, 1.06, .82), .52, .50, tones=("navy*1.4", "steel*1.3", "steel"), shine=False, lick=0)
    c.lay()


def cow_paint(s):
    cow_coat(s)
    cow_plates(s)


PAINT["BeamCow"] = cow_paint


# ---------------------------------------------------------------- DustArmadillo
BARE["DustArmadillo"] = {}


def dust_armadillo(a):
    H().ALL["DustArmadillo"](a)
    for t, s in (("L", 1), ("R", -1)):
        for n in ("LegF", "LegH"):
            hug(a, n + t, (s, 0, 0))


ALL["DustArmadillo"] = dust_armadillo


def armadillo_coat(s):
    purple = lambda c: (c[:, 2] > 1.1 * c[:, 0]) & (c[:, 0] > c[:, 1])                                            # noqa: E731
    s.ground("Body|Head|Jaw|Leg..|Shin..", lambda q, d: mix(A(74, 48, 104), A(128, 96, 168), up_(q, .3, 3.4)), only=purple)


PAINT["DustArmadillo"] = armadillo_coat


# ---------------------------------------------------------------- TempestRhino: its look stays, only the ring moves
def tempest_rhino(a):
    H().ALL["TempestRhino"](a)
    ring = [g for g in a.pieces("Head") if len(g[0]) == 48]
    a.out("Head", ring[0][0])
    o, way = A((0, -4.74, 4.09)), unit(A((0, -.24, .55)))
    at = cuff(a, "Head", o, way, .17, ((150, 160, 206), (226, 232, 250), (252, 253, 255)), .62, .07, .04)
    p, out = at((0, -1, 0))
    c, tilt = A((0, -5.70, 1.84)), np.degrees(np.arctan2(-out[2], -out[1]))
    for n in ("Head", "HeadGlow"):                          # the storm stone goes along: from the ring in its nose, where it hung before the mouth, to a ring on its middle horn
        a.move(n, (-.2, -5.9, 1.4), (.2, -5.6, 2.2), p + out * .05 - c, (tilt, 0, 0), .9)


ALL["TempestRhino"] = tempest_rhino


# ---------------------------------------------------------------- QuasarPangolin
BARE["QuasarPangolin"] = {}


def quasar_pangolin(a):
    H().ALL["QuasarPangolin"](a)
    for n in ("Pearls", "PearlsGlow"):                      # its necklace stood off the throat
        for q in a.parts[n].verts:
            q[0], q[1] = q[0] * .86, (q[1] + 1.0) * .86 - 1.0
    for part, _, d, palm, tip, q in a.b.claws:              # claws of an anteater, half as long as before: a bed, a ridge, one hook to the ground side
        L = .86 * q
        path = [tip - d * .06, tip + d * L * .40 - palm * L * .10, tip + d * L * .82 + palm * L * .10, tip + d * L * 1.02 + palm * L * .52]
        H().add(a, part, *B.claw(path, .155, (176, 208, 255), (70, 98, 228), -palm, True, 8))


ALL["QuasarPangolin"] = quasar_pangolin


def pangolin_coat(s):
    cream, sand = A(255, 224, 178), A(232, 164, 118)
    skin = lambda c: (c[:, 0] > 1.15 * c[:, 2]) & (c[:, 1] > .62 * c[:, 0])                                       # noqa: E731
    s.ground("Body|Leg.|Shin.|Arm.|Fore.|Head|Jaw|Tail2?", lambda q, d: mix(sand, cream, np.clip(.62 + .5 * d[:, 2] - .12 * q[:, 1], 0, 1)[:, None]), only=skin)


PAINT["QuasarPangolin"] = pangolin_coat


# ---------------------------------------------------------------- LavaTortoise
BARE["LavaTortoise"] = {}


def tortoise_coat(s):
    ember, orange, rust, coal = A(255, 184, 92), A(226, 122, 56), A(158, 66, 38), A(74, 50, 56)
    skin = lambda c: (c[:, 0] > 1.6 * c[:, 2]) & (c[:, 1] > .38 * c[:, 0]) & (c[:, 1] < .74 * c[:, 0])             # noqa: E731
    def under(q, d):                                        # dark on its back, glowing at its throat and belly
        k = (d[:, 2] * .8 + d[:, 1] * .5)[:, None]
        return np.where(k > 0, mix(orange, rust, np.clip(k, 0, 1)), mix(orange, ember, np.clip(-k, 0, 1)))
    s.ground("Neck|Head|Jaw|Leg..|Shin..|Tail", under, only=skin)
    s.mark("Leg..|Shin..", lambda q: 1.05 + teeth(np.arctan2(q[:, 1] - np.where(q[:, 1] > 0, 1.7, -1.6), np.abs(q[:, 0]) - 2.0), .785, .75, .5) - q[:, 2], coal, .26, only=skin)


PAINT["LavaTortoise"] = tortoise_coat


# ---------------------------------------------------------------- GravitonHippo
BARE["GravitonHippo"] = {}


def graviton_hippo(a):
    for t, s in (("L", 1), ("R", -1)):
        for n in ("LegF", "LegH"):
            hug(a, n + t, (s, 0, 0))


ALL["GravitonHippo"] = graviton_hippo


def hippo_coat(s):
    pale, blue, indigo = A(158, 176, 242), A(124, 144, 222), A(82, 88, 184)
    skin = lambda c: (c[:, 2] > 1.25 * c[:, 0]) & (c[:, 1] > c[:, 0]) & (c.max(1) > 90)                             # noqa: E731
    s.ground("Body|Leg..|Shin..|Head|Jaw|Neck|Tail", lambda q, d: mix(pale, blue, up_(q, 1.2, 3.0)), only=skin)
    s.mark("Body|Leg..|Neck", lambda q: q[:, 2] - 3.30 + .30 * np.cos(round_(q) * 2.6), lambda q: mix(blue, indigo, up_(q, 3.2, 4.4)), .16, only=skin)


PAINT["GravitonHippo"] = hippo_coat
