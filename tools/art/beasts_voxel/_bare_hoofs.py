"""_bare_hoofs: horses, stags, llamas, goats and rams without fur (see _bare.py). A mane is one clean closed fin, a tail one clean form, wool a few large curls with a spiral on each; the coat is paint.
What the group shares stands first: hoof() (all its feet), skin() and shed() (forms of the animal itself, put in or taken away before the things are laid on), barrel(), band(), ridge(), fields."""
import sys

import numpy as np

import _bare as B
from _bare import A, mix, teeth, unit

BARE, PAINT, HAIR, ALL = {}, {}, {}, {}
V, MAIN = B.V, B.MAIN
NOW = {}                                                    # what a creature's ALL found out for its HAIR and PAINT
MINE = "RadiantLlama AriesRam KrampusRam AuroraStag CapricornSeagoat ZenithGiraffe SkyUnicorn RainbowPegasus TaurusBull".split()
up_ = lambda q, a, z: np.clip((q[:, 2] - a) / (z - a), 0, 1)[:, None]                                           # noqa: E731


# ------------------------------------------------------------------------------------------------ forms

def hoof(x, y, w, l, h, tone, z=0.0, parts=2, yaw=0.0):
    """stands for hoof_pieces of _bare.py in this group: a wall that slants back from a pointed toe and falls off to the heel, a swollen crown over it, a line of growth, a pale worn rim on the ground; a cloven
    one of two claws that part in front, with the two small claws behind them. w, l = half sizes"""
    tone, R, out = B.tone_of(tone), V.turn(z=yaw), []
    half = A([(0, .62), (0, -.62), (.16, -1.0), (.50, -.92), (.86, -.50), (1.0, .10), (.94, .66), (.62, 1.0), (.16, 1.0)])
    if parts == 1:
        r = A([(.34, -1.0), (.74, -.78), (.97, -.28), (1.0, .28), (.84, .74), (.50, 1.0)])
        half = np.vstack([r, (r * (-1, 1))[::-1]])
    rows = ((1.0, 0, mix(tone, B.IVORY, .55)), (1.035, .07, mix(tone, B.IVORY, .42)), (1.0, .13, tone * 1.10), (.945, .44, tone * .98), (.90, .46, tone * .74), (.905, .52, tone * .74), (.915, .54, tone * .94), (.875, .82, tone * .80),
            (.97, .85, tone * .50), (.98, .97, tone * .56), (.84, 1.06, tone * .50))
    for s in ((0,) if parts == 1 else (1, -1)):
        def ring(k, u):
            q = half * 1.0
            i = q[:, 0] if parts == 1 else (q[:, 0] - .5) * 2                                                    # -1 .. 1 over one claw
            j = q[:, 1]
            rise = 1 - .30 * (j + 1) / 2 * min(1, u * 1.6)                                                      # the crown is lower behind
            px = i * k * w if parts == 1 else s * (w * .53 + i * k * w * .47)
            py = j * l * (.55 + .45 * k) + u * l * .32 * (1 - j) / 2
            p = np.c_[px, py, np.full(len(q), 1.0) * u * h * rise]
            if parts == 2:                                  # the two toes stand a little apart in front
                g = np.radians(7) * s
                p[:, 0], p[:, 1] = p[:, 0] * np.cos(g) - (p[:, 1] - l) * np.sin(g) * .6, l + (p[:, 1] - l) * np.cos(g)
            return p @ R.T + A((x, y, z))
        out.append(B.loft([ring(k, u) for k, u, _ in rows], [np.clip(t, 0, 255) for *_, t in rows]))
        if parts == 2:
            c = A((s * w * .42, l * 1.02, h * .98))
            d = unit(A((s * .25, .75, -1.0)))
            e = unit(np.cross(d, (1.0, 0, 0)))
            f = np.cross(d, e)
            g = np.radians(np.arange(6) * 60 + 30)
            r = w * .21
            out.append(B.loft([c + d * t * r * 2.6 + (np.cos(g)[:, None] * f + np.sin(g)[:, None] * e) * r * k for t, k in ((-.5, .7), (0, 1.0), (.55, .85), (1.0, .25))], [tone * .6, tone * .72, tone * .92, tone * 1.05]))
            out[-1]["V"] = out[-1]["V"] @ R.T + A((x, y, z))
    return out


if (getattr(MAIN, "ARGS", None) or [""])[0] in MINE:
    B.hoof_pieces = hoof


def barrel(line, sizes, colour, up=(0, 1, 0), n=10, m=None, power=2.5, caps=(True, True), light=1.0):
    """one clean closed form of flat faces along a line: sizes = (half width across, half width along `up`) at each place, m = how many rings (None = one at each place), colour = one, or a run along it"""
    q = np.c_[A(line), A([s if np.ndim(s) else (s, s) for s in sizes])]
    q = V.curve(q, m) if m else q
    d, nn, s = V.frames(q[:, :3], up)
    g = 2 * np.pi * (np.arange(n) + .5) / n
    c, e = (np.sign(f) * np.abs(f) ** (2 / power) for f in (np.cos(g), np.sin(g)))
    long = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, :3], axis=0), axis=1))]
    ca = np.atleast_2d(A(colour))
    tone = A([np.interp(long / long[-1], np.linspace(0, 1, len(ca)), v) for v in ca.T]).T
    w = np.maximum(q[:, 3:5], .004)
    return dict(B.loft([q[i, :3] + s[i] * (c * w[i, 0])[:, None] + nn[i] * (e * w[i, 1])[:, None] for i in range(len(q))], list(tone), caps, light), skin=True)


def curl(c, out, r, tones=((214, 124, 18), (250, 186, 34), (255, 222, 92)), line=(196, 104, 14), side=1, high=.46, turns=1.7, spin=0.0, up=(0, 0, 1)):
    """wool: a round heap of flat faces with a spiral on it. c = its middle on the skin, out = where it looks, side = which way it winds"""
    c, out = A(c), unit(A(out))
    x = unit(np.cross(up, out)) if abs(out @ unit(A(up))) < .95 else unit(np.cross((0, 1.0, 0), out))
    y, g = np.cross(out, x), 2 * np.pi * (np.arange(14) + .5) / 14
    ring = lambda k, z: c + out * z * r + (x * np.cos(g)[:, None] + y * np.sin(g)[:, None]) * k * r              # noqa: E731
    lo, mid, hi = (A(t) for t in tones)
    q = dict(B.loft([ring(.96, -.45), ring(1.0, -.02), ring(.93, high * .46), ring(.70, high * .80), ring(.36, high * .97), ring(.08, high)], [lo * .8, lo, mix(lo, mid, .75), mid, mix(mid, hi, .6), hi], (False, True)), skin=True)
    n = 24                                                  # the spiral: a low ridge that lies in the faces of the heap, thin at both ends
    t = np.linspace(.16, turns, n)
    a, d = 2 * np.pi * (t + spin) * side, r * .88 * t / turns
    h = np.interp(d / r, (0, .08, .36, .70, .93), (high, high, high * .97, high * .80, high * .46)) * r
    way = x * np.cos(a)[:, None] + y * np.sin(a)[:, None]
    p, w = c + way * d[:, None] + out * h[:, None], r * .075 * np.interp(np.arange(n), (0, 5, n - 6, n - 1), (.35, 1, 1, .15))[:, None]
    tilt = out + way * np.interp(d / r, (0, .3, .7, .93), (0, .25, .7, 1.4))[:, None]
    tilt = unit(tilt)
    across = unit(np.cross(tilt, np.gradient(p, axis=0)))
    rope = B.loft([A([p[i] - across[i] * w[i] - tilt[i] * .04 * r, p[i] + across[i] * w[i] - tilt[i] * .04 * r, p[i] + tilt[i] * .055 * r]) for i in range(n)], [A(line)] * n)
    return [q, dict(rope, skin=True)]


# ------------------------------------------------------------------------------------------------ into the creature, before its things are laid on (a = the Air of _hover.py)

def own(a, part):
    """the faces of the animal itself in a part"""
    return [i for i, u in enumerate(a.parts[part].uvs) if isinstance(u, (list, tuple)) and len(u) and u[0][1] > MAIN.SKIN / 2]


def shed(a, part, ids=None):
    """takes faces away (all of the animal itself), and keeps count of the hard ones"""
    ids = own(a, part) if ids is None else ids
    a.kept[part] = a.kept.get(part, 0) - sum(i < a.kept.get(part, 0) for i in ids)
    return a.out(part, ids)


def skin(a, part, *pieces, own=True):
    """pieces become the animal itself (own=False: something it wears, which paint leaves alone)"""
    faces = []
    for q in pieces:
        P, C, _ = B.Skin._tri(q)
        faces += [([tuple(v) for v in p], c, [(0.0, MAIN.SKIN * own)] * 3) for p, c in zip(P, C)]
    a.into(part, faces)


def points(a, parts, c, near, step=.07):
    import _fit
    p = _fit.dense([A([tuple(a.parts[n].verts[i]) for i in a.parts[n].faces[j]]) for n in parts.split() for j in own(a, n)], step)
    return p[np.linalg.norm(p - A(c), axis=1) < near]


def band(a, part, c, way, wide, cols, on=None, near=1.0, thick=.06, rim=.05):
    """a strap that touches the skin all round. -> at(direction) = (a place on it, the way out)"""
    import _fix_heavy as H
    q, at = H.strap(points(a, on or part, c, near), c, way, wide, cols, thick, rim)
    a.b.put(part, q, studs=False)
    return at


def hoops(a, part, lo=(-99, -99, -99), hi=(99, 99, 99), least=90):
    """the rings a part wears go, to be laid anew"""
    ids = [i for g in a.pieces(part) if len(g[0]) >= least and (g[1] > A(lo)).all() and (g[1] < A(hi)).all() for i in g[0]]
    shed(a, part, ids)
    return len(ids)


def ridge(a, parts, ys, top=16.0, x=.0):
    """places along the back: the skin under the middle line, seen from above"""
    import _fit
    from mathutils import Vector
    t = _fit.tree(a, parts.split())
    got = [t.ray_cast(Vector((x, y, top)), Vector((0, 0, -1)), 30)[0] for y in ys]
    return [A(tuple(p)) for p in got if p is not None]


def ringed(path, r0, r1, colours, n=13, step=.84, sides=8, bend=1.2, up=(1, 0, 0)):
    """a horn with rings of growth in flat faces: each ring is broad at its foot and narrow where the next one begins"""
    P, d = V.curve(A(path), 121), np.linspace(0, 1, 121)
    at = lambda t: A([np.interp(t, d, c) for c in P.T])                                                         # noqa: E731
    ts = [t for i in range(n) for t in (i / n, (i + .94) / n)]
    w = [(r1 + (r0 - r1) * (1 - t ** bend)) * (1 if i % 2 == 0 else step) for i, t in enumerate(ts)]
    c = np.atleast_2d(A(colours))
    tone = lambda t: A([np.interp(t, np.linspace(0, 1, len(c)), v) for v in c.T])                                # noqa: E731
    Q = A([at(t) for t in ts])
    f, nn, s = V.frames(Q, up)
    g = 2 * np.pi * (np.arange(sides) + .5) / sides
    return dict(B.loft([Q[i] + (s[i] * np.cos(g)[:, None] + nn[i] * np.sin(g)[:, None]) * w[i] for i in range(len(ts))], [np.minimum(tone(t) * ((1.0, 1.0, 1.0) if i % 2 == 0 else (.90, .78, .66)), 255) for i, t in enumerate(ts)]), skin=False)


def silence(a, y0):
    """the end of the black line of the mouth came out again behind the cheek"""
    f = NOW["head"]
    for n in ("Head", "Jaw"):
        p = a.parts.get(n)
        ids = [j for j in range(len(p.faces)) if np.max(p.cols[j]) < 45 and ((np.mean([tuple(p.verts[i]) for i in p.faces[j]], 0) - f.o) @ f.R / f.k)[1] > y0] if p else []
        if ids:
            shed(a, n, ids)


# ------------------------------------------------------------------------------------------------ fields and borders

def limb(line):
    """a leg or an arm along its bones -> f(q): (how far from its end, the angle round it), so that a border runs square to the bone"""
    L = V.curve(A(line), 41)
    S = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]

    def f(q):
        best, way, turn = np.full(len(q), 1e9), np.zeros(len(q)), np.zeros(len(q))
        for i, (a, z) in enumerate(zip(L, L[1:])):
            d = z - a
            t = np.clip((q - a) @ d / (d @ d), 0, 1)
            v = q - a - t[:, None] * d
            far = np.linalg.norm(v, axis=1)
            u = unit(d)
            x = unit(A((1.0, 0, 0)) - u * u[0])
            near = far < best
            best, way, turn = np.where(near, far, best), np.where(near, S[-1] - S[i] - t * (S[i + 1] - S[i]), way), np.where(near, np.arctan2(v @ np.cross(u, x), v @ x), turn)
        return way, turn % (2 * np.pi)
    return f


def socks(s, rows, only=None, near=.18):
    """fields round the four legs from the hoof up: rows = [(height, border(angle) -> how much higher it reaches there, tone)]"""
    for t, (h, k, c, foot) in s.o.LEGS.items():
        z = foot[2] if len(foot) > 2 else 0
        f = limb([h, k, c, (foot[0], foot[1] + .15, z + .45)])
        for high, border, tone in rows:
            s.mark(f"Leg{t}|Shin{t}", lambda q, f=f, h=high, b=border: (lambda w, g: h + b(g) - w)(*f(q)), tone, only=only, near=near)


long_short = lambda x, step, high, lean=.5: high * np.maximum(teeth(x, step, 1.0, lean), .6 * teeth(x, step, 1.0, lean, .5))                  # noqa: E731    long and short points by turns


def scallop(y, step, high, phase=0.0):
    """a border in round bumps, as the edge of a cloud"""
    u = ((y / step + phase) % 1) * 2 - 1
    return high * np.sqrt(np.clip(1 - u * u, 0, 1))


def cells(places, gap, mirror=True):
    """the patches of a giraffe: everything nearer to one place than to all others, with a lane of the width 2 gap between them"""
    P = A(places)

    def f(q):
        p = q * (1, 1, 1)
        p[:, 0] = np.abs(p[:, 0]) if mirror else p[:, 0]
        d = np.linalg.norm(p[:, None] - P[None], axis=2)
        i = d.argmin(1)
        d1 = d[np.arange(len(d)), i]
        best = np.full(len(q), 9.0)
        for j in range(len(P)):                             # how far it is to the wall to each neighbour
            e = np.linalg.norm(P[j] - P[i], axis=1)
            best = np.where(j == i, best, np.minimum(best, (d[:, j] ** 2 - d1 ** 2) / np.maximum(2 * e, 1e-6)))
        return best - gap
    return f


def stars(places, axes=(1, 2)):
    """small stars of four points: places = [(a, b, radius), ...] in the two axes"""
    def f(q):
        u, w = q[:, axes[0]], q[:, axes[1]]
        return np.max([r - (np.sqrt(np.abs(u - a)) + np.sqrt(np.abs(w - b))) ** 2 for a, b, r in places], 0)
    return f


def lean(s):
    """_bare.py does it now for every animal, after the plates are lifted: before that it would join them again"""


GOLD, LEATHER = ((255, 200, 62), (226, 150, 36), (255, 232, 138)), (132, 74, 46)

# ---------------------------------------------------------------- RadiantLlama: the dawn. Its mane is one fin that glows at its edge, rays of the sun hang down its flanks
BARE["RadiantLlama"] = {}
WINE, ROSE, BLUSH, CREAM = A(178, 22, 122), A(255, 74, 160), A(255, 170, 208), A(255, 244, 246)


def radiant_llama(a):
    import _fix_heavy as H
    o = H.own()
    for t in o.LEGS:                                        # the clouds it walks on
        x, y = o.LEGS[t][3][:2]
        z = a.b.low
        H.add(a, "Shin" + t, H.puffs([((x + dx, y + dy, z + .28), r) for dx, dy, r in ((0, .06, (.62, .70, .28)), (.10, -.62, (.44, .36, .24)), (-.58, -.06, (.34, .46, .22)), (.60, .06, (.34, .46, .24)), (-.08, .72, (.42, .32, .22)))], .13, (255, 250, 254), (240, 176, 216)))
    for t in "LR":                                          # shoulder and thigh plates are domes that lie round the joint as they are; the shields before the knees lie on it
        H.seat(a, "LegF" + t, (-9, -9, 2.8), (9, 9, 4.0), (0, -1, 0))
    hoops(a, "Neck", least=100)                             # two golden rings that the neck had half swallowed: one that lies on it
    band(a, "Neck", (0, -2.05, 6.98), (0, -.16, 1), .24, (GOLD[1], GOLD[0], GOLD[2]), on="Neck", near=1.4, thick=.05, rim=.04)


ALL["RadiantLlama"] = radiant_llama


def llama_mane(done):
    line = [(0, -2.35, 10.75), (0, -1.90, 10.05), (0, -1.58, 9.0), (0, -1.50, 7.9), (0, -1.15, 6.9), (0, -.35, 6.25)]
    ups, high = [(0, .1, 1), (0, .75, .65), (0, 1, .25), (0, 1, .15), (0, .9, .5), (0, .5, 1)], A((.55, 1.20, 1.55, 1.45, 1.05, .40))
    mane = B.crest(line, ups, high, (WINE, ROSE, BLUSH, CREAM), .30, .78, .42)
    glow = B.crest(line, ups, high * 1.10 + .05, (WINE, ROSE), .07, .78, .42, base=.3)
    tail = B.tail([(0, 2.15, 5.30), (0, 3.05, 5.45), (0, 3.85, 6.10), (0, 4.30, 7.15), (0, 4.45, 8.45)], (.24, .46, .64, .58, .08), (WINE, ROSE, ROSE, BLUSH), [(.40, .52, BLUSH), (.68, 1.0, CREAM)], None, soft=0, m=10)
    out = dict(Mane=[mane], ManeGlow=[dict(glow, skin=False)], Tail=tail)
    for n, s in (("WhiskerL", 1), ("WhiskerR", -1)):        # feelers in one clean sweep
        out[n] = [dict(barrel(A([(.40, -4.72, 9.42), (.95, -4.72, 9.16), (1.55, -4.40, 8.98), (2.05, -3.86, 9.00), (2.42, -3.20, 9.24), (2.66, -2.50, 9.66)]) * (s, 1, 1), (.085, .085, .075, .06, .045, .01), (ROSE, ROSE, BLUSH, CREAM), (0, 0, 1), 6, 13), skin=False)]
    return out


HAIR["RadiantLlama"] = llama_mane


def llama_coat(s):
    white, lilac = A(255, 252, 255), A(212, 190, 244)
    s.ground("Body|Neck|Leg..|Shin..", lambda q, d: mix(lilac, white, np.clip((q[:, 2] - 1.6) / 3.6, 0, 1)[:, None]))
    dawn = lambda q: mix(ROSE, WINE, np.clip((q[:, 2] - 4.9) / 1.3, 0, 1)[:, None])                             # noqa: E731
    ray = lambda y: 1.30 * np.maximum(teeth(y, .74, 1.0, .5), .62 * teeth(y, .74, 1.0, .5, .5)) ** 1.0          # noqa: E731    long and short rays by turns
    s.mark("Body|Leg..", lambda q: q[:, 2] - (5.85 - ray(q[:, 1] + 9)), BLUSH)
    s.mark("Body|Leg..", lambda q: q[:, 2] - (6.05 - ray(q[:, 1] + 9)), dawn)
    axis = lambda z: np.interp(z, (5.7, 6.75, 7.85, 8.95, 9.72), (-1.45, -2.10, -2.28, -2.28, -2.62))           # noqa: E731
    s.mark("Neck", lambda q: q[:, 1] - axis(q[:, 2]) - .34 + teeth(q[:, 2], .62, .34, .5), dawn)
    socks(s, [(1.55, lambda g: long_short(g, np.pi / 3, .62), BLUSH), (1.35, lambda g: long_short(g, np.pi / 3, .62), lambda q: mix(WINE, ROSE, up_(q, .5, 2.0)))])


PAINT["RadiantLlama"] = llama_coat

# ---------------------------------------------------------------- AriesRam: its fleece is a few large curls with a spiral on each, as its horns; the four stars of Aries burn in four of them
BARE["AriesRam"] = dict(cubes=dict(stay={"Head": lambda lo, hi: abs(lo[0] + hi[0]) > .9}))         # its horns, one a side


def aries_ram(a):
    import _fix_heavy as H
    from _kit import star
    o, f = H.own(), a.b.head
    amber, gold = A(206, 116, 16), A(250, 186, 34)
    shed(a, "Body")
    cream = A(255, 246, 222)
    skin(a, "Body", barrel([(0, -2.02, 3.40), (0, -1.70, 3.42), (0, -.90, 3.44), (0, .20, 3.40), (0, 1.30, 3.36), (0, 2.00, 3.36), (0, 2.28, 3.34)], [(.62, .62), (1.06, 1.02), (1.24, 1.16), (1.22, 1.12), (1.20, 1.08), (.98, .92), (.56, .52)], amber, (0, 0, 1), 12))
    skin(a, "Body", barrel([(0, -1.25, 3.95), (0, -1.72, 4.55), (0, -2.02, 5.20)], [(.86, .92), (.70, .78), (.56, .60)], cream, (0, 1, .3), 10))
    # one flank: the middle of each curl, where it looks, how large
    side = [((1.16, -1.22, 3.72), (1, -.18, .12), .74), ((1.22, .02, 3.92), (1, 0, .25), .74), ((1.16, 1.24, 3.70), (1, .10, .15), .74), ((1.06, -.62, 2.86), (1, -.05, -.35), .62), ((1.06, .66, 2.82), (1, .0, -.35), .62), ((1.0, 1.84, 2.98), (1, .55, -.2), .54),
            ((.62, -.62, 4.46), (.62, -.1, 1), .62), ((.60, .66, 4.42), (.62, 0, 1), .62), ((.56, 1.70, 4.10), (.55, .5, 1), .56), ((.62, -1.98, 3.86), (.55, -1, .25), .56), ((.60, -1.90, 3.02), (.6, -1, -.25), .56), ((.46, 2.18, 3.36), (.45, 1, .05), .54), ((.68, -1.30, 4.58), (1, .1, .35), .46)]
    wool = []
    for i, (c, w, r) in enumerate(side):
        for q in curl(c, w, r, side=1 if i % 2 else -1, spin=i * .37):
            wool += [q, B.flip(q)]
    wool += curl((0, .02, 4.50), (0, 0, 1), .56, spin=.2) + curl((0, -.96, 4.86), (0, .9, .8), .46, spin=.5) + curl((0, 1.24, 4.38), (0, .3, 1), .52, spin=.7, side=-1) + curl((0, -2.18, 3.40), (0, -1, 0), .50, spin=.1) + curl((0, 2.10, 2.74), (0, 1, -.35), .46, spin=.4)
    skin(a, "Body", *wool)
    for t, (h, k, *_) in o.LEGS.items():                    # a curl over every shoulder and thigh
        s, h, k = 1 if t[1] == "L" else -1, A(h), A(k)
        q = curl((1.18, h[1] * .6 + k[1] * .4 + (.0 if t[0] == "F" else .22), 2.62), (1, 0, .08), .56, side=1, spin=.25)
        skin(a, "Leg" + t, *(q if s > 0 else [B.flip(p) for p in q]))
    shed(a, "Tail")
    q = curl((.10, 2.66, 3.16), (1, .25, .1), .44, high=.62, spin=.4)
    skin(a, "Tail", *q, *[B.flip(p) for p in q], barrel([(0, 2.05, 3.40), (0, 2.62, 3.18)], [(.22, .22), (.30, .36)], amber, (0, 0, 1), 8))
    skin(a, "Head", *curl(f.at((0, .06, .50)), f.R @ A((0, -.15, 1)), .30 * o.HEAD_K, spin=.3))
    # one clean star in the middle of each horn instead of three that cut through each other
    hub = f.at(o.spiral()[2] + o.spiral()[1] * .46)
    shed(a, "HornGlow", [i for g in a.pieces("HornGlow") if len(g[0]) >= 16 and np.linalg.norm(A((abs(g[1][0]), *g[1][1:])) - hub) < .45 for i in g[0]])
    for s in (1, -1):
        w = unit(f.R @ (o.spiral()[1] * A(s, 1, 1)))
        H.add(a, "HornGlow", star(hub * A(s, 1, 1) + w * .16, w, unit(f.R @ A(0, 0, 1)), .62, .16, o.LIGHT, 8, .42))
    a.lift("Bell", (0, .20, .17))                           # its ring meets the collar
    shed(a, "BodyGlow", range(len(a.parts["BodyGlow"].faces)))
    for i, r in ((0, .27), (1, .33), (2, .29), (5, .24)):   # the stars of Aries, each in the middle of its curl
        c, w, q = side[i]
        for s in (1, -1):
            w_ = unit(A(w)) * (s, 1, 1)
            H.add(a, "BodyGlow", star(A(c) * (s, 1, 1) + w_ * (.46 * q + .02), w_, (0, 0, 1), r, .10, o.LIGHT, 4, .34))
    hoops(a, "Body", least=100)
    band(a, "Body", (0, -1.80, 4.72), (0, -.50, .87), .30, (o.ROSE[1], GOLD[1], GOLD[2]), near=1.15, thick=.05)
    for t in o.LEGS:
        n = "Shin" + t
        shed(a, n, [i for g in a.pieces(n) if .6 < g[1][2] < 1.1 for i in g[0]])
        band(a, n, (o.LEGS[t][3][0], o.LEGS[t][3][1] + (.24 if t[0] == "F" else .20), 1.02), (0, 0, 1), .28, (o.ROSE[1], GOLD[1], GOLD[2]), near=.8, thick=.05, rim=.045)
        if t[0] == "F":
            H.seat(a, n, (-9, -9, 1.3), (9, 9, 9), (0, -1, 0))
    small = [g for g in a.pieces("Star")]                   # cubes of wool circled round it like crumbs: they become the golden settings of the stars that circle with them
    glow = [g[1] for g in a.pieces("StarGlow")]
    shed(a, "Star", [i for g in small for i in g[0]])
    for g in small:
        c = min(glow, key=lambda q: np.linalg.norm(q - g[1]))
        w = unit(c * (1, 1, 0))
        H.add(a, "Star", star(c - w * .05, w, (0, 0, 1), .46, .06, GOLD[0], 4, .36))


ALL["AriesRam"] = aries_ram


def aries_coat(s):
    cream, sand, wine = A(255, 247, 226), A(244, 212, 168), A(92, 24, 36)
    hide = lambda c: c[:, 2] > c[:, 0] * .58                                                                    # noqa: E731    not the wool
    s.ground("Leg..|Shin..", lambda q, d: mix(sand, cream, up_(q, 1.4, 2.6)), only=hide)
    socks(s, [(1.10, lambda g: teeth(g, 2 * np.pi / 5, .42, .5), wine)], hide)


PAINT["AriesRam"] = aries_coat

# ---------------------------------------------------------------- KrampusRam: a smooth beast of the night with snow on its shoulders; the red coat has one clean roll of white fur at neck and hem
BARE["KrampusRam"] = {}
ICE, SNOW = A(150, 190, 240), A(248, 252, 255)


def krampus_ram(a):
    import _fix_heavy as H
    o, f, j = H.own(), a.b.head, a.b.jaw
    u = np.linspace(0, 1, 18)                               # the horns: one coil round each ear, with rings of growth, clear of the shoulders
    phi, q = np.radians(-40 + 425 * u), .66 - .36 * u
    path = np.vstack([(.26, .06, .22), np.c_[.30 + .80 * u ** 1.15, .20 + np.sin(phi) * q, .06 + np.cos(phi) * q]])
    for s in (1, -1):
        H.add(a, "Head", ringed([f.at(p * A(s, 1, 1)) for p in path], .46, .05, [(92, 48, 44), (142, 88, 62), (196, 146, 96), (240, 206, 150), (255, 246, 222)], 13))
    # the beard: one closed piece that runs from snow to ice
    skin(a, "Jaw", barrel([j.at(p) for p in ((0, -.86, -.30), (0, -1.04, -.46))] + [j.at((0, -1.04, -.46)) + A(p) for p in ((0, .02, -.42), (0, .10, -.90), (0, .24, -1.38))], [(.30, .16), (.36, .24), (.33, .24), (.20, .16), (.015, .015)], (SNOW, SNOW, mix(SNOW, ICE, .5), ICE, ICE * .9), (0, -1, 0), 6))
    # the roll of fur round the neck and along the hem of the coat
    at = lambda z, q_: np.interp(z, o.ZS, q_)                                                                    # noqa: E731
    g = np.radians(np.linspace(0, 360, 25))
    ring = [(1.24 * np.sin(t), -.26 - 1.04 * np.cos(t), 5.14 - .20 * np.cos(t)) for t in g]
    H.add(a, "Body", dict(barrel(ring, [((.36, .36), (.29, .28))[i % 2] for i in range(25)], SNOW, (0, 0, 1), 8), skin=False))
    edge, rows = np.radians(np.linspace(-104, 104, 12)), []
    z = 2.02
    mid, wide, deep = at(z, (1.12, 1.02, .78, .46, .12, -.08, -.30)), at(z, (1.52, 1.50, 1.44, 1.54, 1.80, 1.62, .90)) + .15, at(z, (.78, .78, .84, .96, 1.10, 1.02, .70)) + .15
    hem = [(np.sin(t) * wide, mid + np.cos(t) * deep, z) for t in edge]
    H.add(a, "Body", dict(barrel(hem, [((.30, .29), (.25, .24))[i % 2] for i in range(12)], SNOW, (0, 0, 1), 8), skin=False))
    for t, (_, e, w, *_) in o.ARMS.items():
        e, w, n = A(e), A(w), "Fore" + t
        shed(a, n, [i for g_ in a.pieces(n) if len(g_[0]) >= 90 for i in g_[0]])
        band(a, n, e + (w - e) * .74, unit(w - e), .38, (LEATHER, GOLD[0], GOLD[2]), near=.80)
    belt = max(a.pieces("Body"), key=lambda q_: len(q_[0]) if abs(q_[1][2] - 2.6) < .5 and np.ptp((q_[2][0], q_[3][0])) > 1.5 else 0)
    shed(a, "Body", belt[0])
    band(a, "Body", (0, .3, 2.64), (0, .16, 1), .40, (LEATHER, GOLD[0], GOLD[2]), on="Body LegL LegR", near=2.4, thick=.08, rim=.06)
    H.seat(a, "Body", (-.35, -1.2, 2.2), (.35, -.3, 2.9), (0, -1, 0), ["Body"], gap=.14)
    for t, x, y in (("L", 1, -.36), ("R", -1, .30)):        # shanks and hooves
        n = "Shin" + t
        shed(a, n)
        k, w, ft = A(.92 * x, -.42 + y * .7, 1.72), A(.90 * x, .42 + y, .98), A(.96 * x, .10 + y, .48)
        skin(a, n, barrel([k + (0, .04, .22), k, k * .5 + w * .5, w + (0, .02, .06), w * .5 + ft * .5, ft], [(.34, .34), (.40, .42), (.34, .36), (.30, .32), (.27, .30), (.36, .36)], (112, 76, 150), (0, 1, 0), 8))
        H.add(a, n, *hoof(.96 * x, -.02 + y, .52, .58, .54, (70, 78, 128), 0, 2, 5 * x))


ALL["KrampusRam"] = krampus_ram


def krampus_mane(done):
    f = NOW["head"]
    line = [f.at(p) for p in ((0, -.34, .60), (0, -.02, .68), (0, .34, .60), (0, .66, .30), (0, .80, -.20))]
    ups = [f.R @ A(p) for p in ((0, -.2, 1), (0, .1, 1), (0, .5, 1), (0, 1, .6), (0, 1, .1))]
    mane = B.crest(line, ups, (.22, .50, .70, .66, .30), ((52, 28, 84), (104, 66, 150), (160, 126, 206), (214, 200, 244)), .24, .40, .40)
    tail = B.tail([(0, .80, 2.46), (0, 1.16, 2.16), (0, 1.40, 1.72), (0, 1.52, 1.30), (0, 1.56, .98)], (.20, .20, .19, .20, .04), ((66, 44, 128), (84, 60, 152)), [(.55, 1.0, SNOW)], None, soft=.5, m=8)
    out = dict(Mane=[mane], Tail=tail)
    for n, s in (("EarL", 1), ("EarR", -1)):                # one clean ear through the coil of each horn
        out[n] = [barrel([f.at(A(p) * (s, 1, 1)) for p in ((.46, .20, .16), (.78, .22, .14), (1.12, .24, .0), (1.42, .26, -.22))], [(.13, .06), (.25, .08), (.20, .07), (.015, .015)], ((132, 112, 146), (176, 160, 184), (196, 182, 200)), f.R @ A((0, -.5, 1)), 6)]
    return out


HAIR["KrampusRam"] = krampus_mane


def krampus_coat(s):
    night, violet = A(56, 32, 88), A(124, 84, 166)
    dusk = lambda c: c[:, 2] > c[:, 0] * 1.03                                                                    # noqa: E731    the pelt, not the pale skin of breast and belly
    coat = lambda q, d: mix(night, violet, up_(q, .6, 4.8))                                                      # noqa: E731
    s.ground("Body", coat, only=dusk)
    s.ground("Arm.|Fore.|Leg.|Shin.", coat)
    for t, (a, e, w, *_) in s.o.ARMS.items():               # snow has settled on the shoulders and hangs down in points; stripes of dusk round the forearms
        f = limb([A(e) + (A(e) - A(a)) * .2, A(a), A(a) + (A(a) - A(e)) * .8])
        g = lambda q, h, f=f: (lambda way, turn: h + long_short(turn, np.pi / 3, .62) - way)(*f(q))              # noqa: E731
        s.mark("Arm" + t, lambda q, g=g: g(q, 1.62), ICE)
        s.mark("Arm" + t, lambda q, g=g: g(q, 1.44), SNOW)


PAINT["KrampusRam"] = krampus_coat

# ---------------------------------------------------------------- AuroraStag: the northern light streams from its back in one folded band; the same waves run round neck and legs
BARE["AuroraStag"] = {}
TEAL, BLUE, VIOLET, PINK = A(24, 214, 214), A(64, 116, 244), A(132, 62, 236), A(226, 84, 244)


def aurora_stag(a):
    import _blocks as K
    import _fix_heavy as H
    shed(a, "Neck")
    white = A(250, 252, 255)
    skin(a, "Neck", barrel([(0, -1.20, 4.35), (0, -1.75, 5.05), (0, -2.22, 5.85), (0, -2.60, 6.70), (0, -2.98, 7.50)], [(1.16, 1.20), (1.06, 1.18), (.88, 1.02), (.70, .84), (.58, .66)], white, (0, 1, .3), 10))
    # the light: a ribbon folded to and fro, seen from above; it rises over the back and leans with the wind
    n = 57
    t = np.linspace(0, 1, n)
    y, x = -.55 + 4.9 * t + .40 * np.sin(4 * np.pi * 2.25 * t), (.62 + .80 * t) * np.sin(2 * np.pi * 2.25 * t)
    foot = np.c_[x, y, 5.72 + .26 * t + .10 * np.sin(2 * np.pi * 3.1 * t)]
    high = np.interp(t, (0, .10, .35, .70, .92, 1), (1.0, 2.1, 2.9, 2.9, 2.2, 1.2)) * (1 + .16 * np.abs(((t * 11) % 1) * 2 - 1))
    d = unit(np.gradient(foot * (1, 1, 0), axis=0))
    side = np.c_[d[:, 1], -d[:, 0], np.zeros(n)]
    way = unit(A((0, .42, 1.0)))
    wave = lambda k: .06 * np.sin(2 * np.pi * (3.3 * t + k))                                                     # noqa: E731
    levels = [(0, TEAL), (.20, TEAL), (.44, BLUE), (.70, VIOLET), (1.0, PINK)]
    thick = .075 * np.interp(t, (0, .04, .96, 1), (.2, 1, 1, .2))[:, None]

    def strip(lo, hi, clo, chi):
        """a stretch of the ribbon between two shares of its height, closed all round"""
        p, q = foot + way * (high * lo)[:, None], foot + way * (high * hi)[:, None]
        k = .30 if np.ndim(hi) == 0 and hi >= 1 else 1
        rings = [A([p[i] - side[i] * thick[i], p[i] + side[i] * thick[i], q[i] + side[i] * thick[i] * k, q[i] - side[i] * thick[i] * k]) for i in range(n)]
        return dict(B.loft(rings, [A([clo, clo, chi, chi])] * n), skin=False)
    for p in ("Aurora", "AuroraGlow"):
        a.out(p, range(len(a.parts[p].faces)))
    cut = [np.zeros(n) + v + (wave(i * .23) if 0 < i < 4 else 0) for i, (v, _) in enumerate(levels)]
    cut[-1] = 1.0
    for i in range(4):
        skin(a, "Aurora", strip(cut[i], cut[i + 1], levels[i][1], levels[i + 1][1]), own=False)
    H.add(a, "AuroraGlow", barrel(foot, [(.13, .13)] * n, (255, 255, 255), (0, 0, 1), 6))
    a.lift("Aurora", motion="float", parent="Body")
    H.seat(a, "Body", (-.6, -9, 3.2), (.6, -2.6, 4.7), (0, -1, 0), ["Body", "Neck"], turn_=False)
    o = H.own()
    for s in (1, -1):                                       # the plates of ice on the flanks stood off
        a.move("Body", (1.3 if s > 0 else -3, -.4, 2.9), (3 if s > 0 else -1.3, 2.8, 5.2), (-.12 * s, 0, 0))
    for q in o.LEGS:                                        # the silver rings had sunk into the legs
        p, (x, y) = "Shin" + q, o.LEGS[q][3][:2]
        shed(a, p, [i for g in a.pieces(p) if len(g[0]) >= 90 for i in g[0]])
        shed(a, p, [i for g in a.pieces(p) if .5 < g[1][2] < 1.3 for i in g[0]])
        at = band(a, p, (x, y + .22, 1.0), (0, 0, 1), .30, (o.VIOLET[1], o.SILVER[1], o.SILVER[2]), near=.75, thick=.05, rim=.05)
        if q[0] == "F":
            c, w = at((0, -1, 0))
            a.b.put(p, K.stone(c + w * .03, w, .13, o.LIGHT, o.SILVER, 6), studs=False)


ALL["AuroraStag"] = aurora_stag


def stag_tail(done):
    return dict(Tail=B.tail([(0, 2.42, 4.66), (0, 2.92, 4.72), (0, 3.30, 4.46), (0, 3.50, 4.02)], (.20, .30, .28, .05), ((250, 252, 255), (250, 252, 255)), [(.45, .72, TEAL), (.72, 1.0, VIOLET)], None, soft=0, m=7))


HAIR["AuroraStag"] = stag_tail


def stag_coat(s):
    white, mist = A(252, 253, 255), A(182, 200, 250)
    pale = lambda c: c.min(1) > 90                                                                              # noqa: E731
    s.ground("Body|Neck|Leg..|Shin..", lambda q, d: mix(mist, white, up_(q, 2.2, 4.4)), only=pale)
    socks(s, [(2.05 - .38 * i, lambda g, i=i: .13 * np.sin(3 * g + i * .9), c) for i, c in enumerate((TEAL, BLUE, VIOLET))], near=.16)          # waves of the light round the legs
    s.mark("Body", lambda q: 3.28 + .14 * np.sin(q[:, 1] * 2.6) - q[:, 2], A(150, 186, 255), only=pale, near=.2)
    low = lambda q, k: .15 * np.sin(np.arctan2(q[:, 0], -(q[:, 1] + 1.9)) * 5 + k)                                    # noqa: E731
    for i, (z, c) in enumerate(((5.35, TEAL), (5.00, BLUE), (4.62, VIOLET))):                                     # and round the foot of the neck
        s.mark("Neck", lambda q, z=z, i=i: z + .35 * (q[:, 1] + 1.9) + low(q, i * .9) - q[:, 2], c, near=.16)


PAINT["AuroraStag"] = stag_coat

# ---------------------------------------------------------------- CapricornSeagoat: the mane is a fin of the sea like the ones on its arms and tail
BARE["CapricornSeagoat"] = {}


def capricorn_seagoat(a):
    shed(a, "Mane", range(len(a.parts["Mane"].faces)))
    shed(a, "Body", [i for g in a.pieces("Body") if g[1][1] > .6 and g[1][2] > 2.2 and len(g[0]) > 9 for i in g[0]])


ALL["CapricornSeagoat"] = capricorn_seagoat


def seagoat_mane(done):
    f = NOW["head"]
    line = [f.at((0, .10, .56)), f.at((0, .40, .42)), f.at((0, .60, .0)), (0, -.02, 5.20), (0, .22, 4.40), (0, .48, 3.55), (0, .84, 2.70)]
    ups = [(0, .5, 1), (0, .9, .8), (0, 1, .35), (0, 1, .25), (0, 1, .25), (0, 1, .3), (0, 1, .5)]
    return dict(Mane=[B.crest(line, ups, (.50, 1.15, 1.45, 1.45, 1.30, .95, .30), ((0, 84, 104), (18, 158, 160), (88, 78, 226), (176, 132, 255)), .22, .72, .40)])


HAIR["CapricornSeagoat"] = seagoat_mane


def seagoat_coat(s):
    white, mist, aqua, teal = A(252, 254, 255), A(176, 220, 236), A(92, 226, 216), A(20, 168, 168)
    wool = lambda c: c.min(1) > 120                                                                            # noqa: E731
    s.ground("Body|Arm.|Fore.", lambda q, d: mix(mist, white, up_(q, 2.6, 4.6)), only=wool)
    # breakers roll down from the back: two rows of round waves
    back = lambda q: q[:, 1] - np.interp(q[:, 2], (3.2, 4.2, 5.4, 6.2), (.10, -.10, -.28, -.40))                      # noqa: E731
    s.mark("Body", lambda q: np.minimum(back(q) + .34 + scallop(q[:, 2], .56, .30), q[:, 2] - 3.3), aqua, only=wool, near=.14)
    s.mark("Body", lambda q: np.minimum(back(q) + .04 + scallop(q[:, 2], .56, .30), q[:, 2] - 3.3), teal, near=.14)


PAINT["CapricornSeagoat"] = seagoat_coat

# ---------------------------------------------------------------- ZenithGiraffe: patches with straight edges on a smooth coat; no hair on the tower of its neck
BARE["ZenithGiraffe"] = {}


def zenith_giraffe(a):
    axis = lambda z: np.interp(z, (3.9, 5.1, 6.6, 8.1, 9.5, 10.6), (-.9, -1.8, -2.05, -1.38, -1.05, -1.75))     # noqa: E731
    roofs = sorted((g for g in a.pieces("Neck") if len(g[0]) == 96), key=lambda g: g[1][2])
    for g, k in zip([(q[2], q[3], q[1]) for q in roofs], (.50, .54, .56, .58, .62)):                             # the roofs hid neck, breast and legs: eaves as wide as a collar
        lo, hi, mid = g
        a.move("Neck", mid - .02, mid + .02, size=(k, k, .92), about=(0, axis(mid[2]), mid[2]))
    o = NOW["own"]
    for g in [g for g in a.pieces("HeadFace") if g[3][0] - g[2][0] > 1.2 and abs(g[1][0]) > .6]:                          # the feelers were bent like wire
        shed(a, "HeadFace", next(q[0] for q in a.pieces("HeadFace") if np.allclose(q[1], g[1])))
    f = a.b.head
    for s in (1, -1):
        line = [f.at(A(q) * (s, 1, 1)) for q in ((.20, -1.50, .02), (.46, -1.62, -.10), (.78, -1.52, -.20), (1.06, -1.24, -.18), (1.26, -.90, -.04), (1.36, -.58, .18))]
        skin(a, "HeadFace", barrel(line, (.12, .115, .10, .08, .055, .012), ((250, 252, 255), (190, 240, 252), (120, 220, 246)), (0, 0, 1), 6, 13), own=False)
    shed(a, "Neck")                                         # slimmer than the tower: it had swallowed half of the windows
    skin(a, "Neck", barrel([o.AT(t) for t in np.linspace(0, 1, 11)], [(o.FAT(t) * .74, o.FAT(t) * .76) for t in np.linspace(0, 1, 11)], (255, 170, 80), (0, 1, 0), 10))
    for i in sorted({i for j in own(a, "Body") for i in a.parts["Body"].faces[j]}):                                      # and the flanks came through the cloth
        q = a.parts["Body"].verts[i]
        q[0] *= 1 - .13 * float(np.interp(q[1], (-1.0, -.5, .95, 1.4), (0, 1, 1, 0)))
    shed(a, "NeckGlow", [i for g in a.pieces("NeckGlow") if np.hypot(g[1][0], g[1][1] - axis(g[1][2])) > 1.45 or g[4].min() > 300 for i in g[0]])


ALL["ZenithGiraffe"] = zenith_giraffe


def giraffe_tail(done):
    line = [(0, 2.05, 3.90), (.06, 2.62, 4.02), (.20, 3.14, 3.70), (.34, 3.46, 3.05), (.46, 3.66, 2.35), (.54, 3.80, 1.62)]
    return dict(Tail=B.tail(line, (.24, .20, .20, .42, .44, .05), ((236, 128, 44), (236, 128, 44), (252, 254, 255), (236, 250, 255), (120, 222, 248)), [(.10, .20, (176, 58, 22)), (.30, .40, (176, 58, 22)), (.78, 1.0, (96, 214, 246))], None, soft=0, m=12))


HAIR["ZenithGiraffe"] = giraffe_tail


def giraffe_coat(s):
    honey, sun, cream, rust, deep = A(255, 190, 96), A(255, 160, 66), A(255, 236, 200), A(206, 78, 26), A(150, 42, 18)
    warm = lambda c: (c[:, 0] > c[:, 2] * 1.25)                                                                  # noqa: E731    not the cloud below
    coat = lambda q, d: mix(cream, mix(sun, honey, up_(q, 3.0, 8.0)), up_(q, 1.0, 2.8))                            # noqa: E731
    s.ground("Body|Neck", coat)
    s.ground("Leg..|Shin..", coat, only=warm)
    r = np.random.default_rng(11)
    lattice = lambda y0, y1, z0, z1, e: [(1.35 + r.normal() * .05, y + r.uniform(-.16, .16) + (e / 2 if i % 2 else 0), z + r.uniform(-.12, .12)) for i, z in enumerate(np.arange(z0, z1, e * .92)) for y in np.arange(y0, y1, e)]      # noqa: E731
    tone = lambda q: mix(rust, deep, up_(q, 3.0, 10.0))                                                          # noqa: E731
    over = [(0, y, 5.2) for y in np.arange(-1.2, 2.6, .85)] + [(x, -2.35, z) for z, xs in ((2.55, (0, .85)), (3.2, (.42,)), (3.85, (0, .85))) for x in xs]
    over += [(x, 2.75, z) for z, xs in ((2.5, (.42,)), (3.1, (0, .85)), (3.7, (.42,)), (4.2, (0,))) for x in xs]
    body = cells(lattice(-2.6, 3.0, 2.0, 5.2, .80) + over, .085)
    s.mark("Body|Leg..|Shin..", lambda q: np.minimum(body(q), q[:, 2] - 1.95 - .45 * (np.abs(q[:, 0]) < .8)), tone, only=warm, near=.22)
    axis = lambda z: np.interp(z, (3.9, 5.1, 6.6, 8.1, 9.5, 10.6), (-.9, -1.8, -2.05, -1.38, -1.05, -1.75))     # noqa: E731
    neck = cells([(1.0 * np.sin(g + .5 * (i % 2)), axis(z) - 1.0 * np.cos(g + .5 * (i % 2)), z + r.uniform(-.08, .08)) for i, z in enumerate(np.arange(4.4, 10.8, .62)) for g in np.radians((0, 60, 120, 180))], .075)
    s.mark("Neck", neck, tone, only=warm, near=.22)


PAINT["ZenithGiraffe"] = giraffe_coat

# ------------------------------------------------------------------------------------------------ the two horses

def cannon(a, tag, joint, foot, tones, h):
    """the lower leg of a horse: knee, slim cannon, fetlock, pastern, which goes into the crown of the hoof. h = how high that is"""
    k, x, y = A(joint), *foot[:2]
    fet, top = A((x, y + .30, h + .40)), A((x, y + .14, h * .86))
    n = "Shin" + tag
    shed(a, n)
    skin(a, n, barrel([k + (0, .02, .20), k + (0, 0, .02), k - (0, -.02, .24), k * .5 + fet * .5, fet + (0, 0, .10), fet - (0, .01, .08), fet * .45 + top * .55, top], [(.25, .26), (.31, .32), (.245, .26), (.185, .20), (.225, .25), (.235, .26), (.20, .22), (.28, .32)], tones, (0, 1, 0), 8))


# ---------------------------------------------------------------- SkyUnicorn: a shorter face, a mane in one fin, flames that climb up its legs; the banner stands in a socket on its girth
BARE["SkyUnicorn"] = {}


def sky_unicorn(a):
    import _fix_heavy as H
    o, f = H.own(), a.b.head
    wine, rose, pale = A(140, 14, 108), A(244, 50, 168), A(255, 206, 242)
    # "face too long": everything before the eyes is drawn back, but not the horn
    root, way = o.LANCE[0], unit(o.LANCE[1])
    for n in ("Head", "HeadGlow", "HeadFace", "Jaw", "JawFace"):
        if n not in a.parts:
            continue
        for q in a.parts[n].verts:
            v = (A(tuple(q)) - f.o) @ f.R / f.k
            t = (v - root) @ way
            if v[1] > -.74 or n.startswith("Head") and t > .2 and np.linalg.norm(v - root - way * t) < .32 * (1 - .9 * t / 2.2) + .03:
                continue
            v[1] = -.74 + (v[1] + .74) * .62
            q[:] = f.R @ v * f.k + f.o
    h = H.Hair(4)                                           # "tail is fine": as it was
    line = [(0, 1.95, 3.45), (0, 2.60, 4.06), (0, 3.30, 3.92), (0, 3.78, 3.16), (0, 4.02, 2.30)]
    mid = rose * .55 + pale * .45
    h.brush(line, [.20, .34, .38, .34, .22, .08], [(.02, 7, 1.15, .30, .22, (wine, rose, rose)), (.16, 9, 1.35, .42, .235, (wine, rose, rose)), (.32, 9, 1.45, .48, .24, (wine, rose, pale)), (.50, 9, 1.45, .46, .235, (rose, mid, pale)),
                                                   (.68, 8, 1.35, .36, .22, (rose, mid, pale)), (.84, 6, 1.10, .20, .20, (mid, pale, pale))], wine, full=(1.35, 1.35, 1.35))
    H.add(a, "Tail", *h.got)
    for t in o.LEGS:
        cannon(a, t, o.LEGS[t][2], o.LEGS[t][3], (255, 255, 255), .56)
    for s, t in ((1, "L"), (-1, "R")):
        H.seat(a, "LegF" + t, (-9, -9, 0), (9, 9, 9), (s, 0, 0), ["LegF" + t], slope=-.06, level=.5)
        a.drop("LegH" + t, *min(((lo - .01, hi + .01) for _, _, lo, hi, _ in a.pieces("LegH" + t)), key=lambda q: np.ptp(q, 0)[2]))          # the small star was cut in half by the rump
    H.seat(a, "Body", (-.8, -9, 2.2), (.8, -1.9, 3.7), (0, -1, 0), ["Body", "Neck"], slope=True)
    for n in ("Body", "BodyGlow"):
        a.move(n, (-.8, -9, 2.2), (.8, -2.1, 3.7), (0, .17, 0))
    hoops(a, "Body", (-.6, .6, 2.6), (.6, 1.6, 3.8), 100)
    band(a, "Body", (0, .34, 3.05), (0, 1, 0), .56, (o.WINE[1], GOLD[1], GOLD[2]), near=1.6, thick=.06)
    # the banner: straight up from a golden socket on the girth
    a.new.pop("Banner", None)
    p = a.parts["Banner"]
    pole = next(q for q in a.pieces("Banner") if len(q[0]) == 20)
    q = A([tuple(p.verts[i]) for i in sorted({i for j in pole[0] for i in p.faces[j]})])
    low, high = q[q[:, 2] < q[:, 2].mean()].mean(0), q[q[:, 2] > q[:, 2].mean()].mean(0)
    d = unit(high - low)
    want = unit(A((0, .10, 1)))
    c = np.cross(d, want)
    K = A([(0, -c[2], c[1]), (c[2], 0, -c[0]), (-c[1], c[0], 0)])
    R = np.eye(3) + K + K @ K / (1 + d @ want)              # turns the pole upright
    top = ridge(a, "Body", (.34,))[0]
    foot = low + d * ((high - low) @ d) * .22
    for v in p.verts:
        v[:] = R @ (A(tuple(v)) - foot) + top + (0, 0, .62)
    a.pole("Banner", top[2] + .02)
    g = np.radians(np.arange(8) * 45 + 22.5)
    cup = lambda r, z: top + A([(r * np.cos(t), r * np.sin(t), z) for t in g])                                    # noqa: E731
    skin(a, "Body", B.loft([cup(.30, -.10), cup(.30, .10), cup(.17, .16), cup(.15, .34), cup(.20, .38), cup(.20, .46), cup(.10, .47)], [GOLD[1], GOLD[0], GOLD[1], GOLD[0], GOLD[2], GOLD[2], GOLD[1]]), own=False)
    NOW["top"] = [f.at((0, .06, .60)), *ridge(a, "Neck Body", (-2.9, -2.4, -1.9, -1.4, -.9, -.45))]


ALL["SkyUnicorn"] = sky_unicorn


def unicorn_mane(done):
    line = NOW["top"]
    ups = [(0, .1, 1), (0, .4, 1), (0, .6, 1), (0, .8, 1), (0, .9, 1), (0, .8, 1), (0, .6, 1)]
    return dict(Mane=[B.crest(line, ups, (.55, 1.05, 1.35, 1.40, 1.20, .85, .35), ((128, 8, 100), (232, 36, 156), (255, 120, 204), (255, 222, 246)), .24, .62, .40)])


HAIR["SkyUnicorn"] = unicorn_mane


def unicorn_coat(s):
    white, blush, rose, wine = A(255, 253, 255), A(250, 214, 242), A(248, 70, 176), A(166, 16, 124)
    s.ground("Body|Neck|Leg..|Shin..", lambda q, d: mix(blush, white, up_(q, 1.6, 3.2)))
    lick = lambda g, h: long_short(g, np.pi / 2, h, .30)                                                          # noqa: E731    tongues of flame
    socks(s, [(1.12, lambda g: lick(g, .90), A(255, 150, 214)), (.80, lambda g: lick(g, .80), lambda q: mix(wine, rose, up_(q, .4, 1.9)))], near=.12)
    root = B.along(NOW["top"])                              # the fire of the mane licks down the neck
    s.mark("Neck|Body", lambda q: (lambda u, far, long: np.minimum(.34 + teeth(u * long, .62, .46, .7) - far, np.minimum(u - .02, .97 - u) * 9))(*root(q)), rose, near=.10)


PAINT["SkyUnicorn"] = unicorn_coat

# ---------------------------------------------------------------- RainbowPegasus: clouds with round edges on a blue sky, a mane in one fin, a tail in clean bands
BARE["RainbowPegasus"] = {}


def rainbow_pegasus(a):
    import _fix_heavy as H
    from _kit import star
    o, f = H.own(), a.b.head
    c = A(0, -2.86, 8.36)                                   # a ring of light in a hoop of gold, leaning so that one sees it is a ring
    R, t = V.turn(x=24), np.linspace(0, 2 * np.pi, 25)
    a.out("Halo", range(len(a.parts["Halo"].faces)))
    a.out("HaloGlow", range(len(a.parts["HaloGlow"].faces)))
    ring = lambda r, z: [tuple(c + R @ A(r * np.sin(q), -r * np.cos(q), z)) for q in t]                         # noqa: E731
    H.add(a, "HaloGlow", V.tube(ring(.74, 0), [.075] * 25, [A(255, 170, 222)] * 25, up=R @ A(0, 0, 1), n=6, m=25))
    H.add(a, "Halo", V.tube(ring(.88, 0), [.05] * 25, [A(246, 190, 60)] * 25, up=R @ A(0, 0, 1), n=6, m=25))
    for i in range(6):
        g = np.pi * i / 3
        d = R @ A(np.sin(g), -np.cos(g), 0)
        H.add(a, "Halo", star(c + d * .98, R @ A(0, 0, 1), d, .20, .07, (255, 206, 84), 4, .36))
    a.lift("Halo", motion="reign")
    for t in o.LEGS:
        n = "Shin" + t
        cannon(a, t, o.LEGS[t][2], o.LEGS[t][3], (255, 255, 255), .56)
        hoops(a, n, least=90)
        k, x, y = A(o.LEGS[t][2]), *o.LEGS[t][3][:2]
        fet = A((x, y + .30, .96))
        shed(a, n, [i for g in a.pieces(n) if g[1][2] > .75 for i in g[0]])
        at = band(a, n, k * .45 + fet * .55, k - fet, .30, (o.ROYAL[1], GOLD[1], GOLD[2]), near=.7, thick=.05, rim=.045)
        p, out = at((0, -1, 0))
        import _blocks as K
        a.b.put(n, K.stone(p + out * .03, out, .12, o.LIGHT, o.METAL, 6), studs=False)
    silence(a, -.57)
    NOW["top"] = [f.at((0, -.10, .60)), f.at((0, .28, .52)), *ridge(a, "Neck", (-2.0, -1.7, -1.35)), *ridge(a, "Neck Body", (-.95, -.55))]


ALL["RainbowPegasus"] = rainbow_pegasus
MANE4 = ((82, 22, 164), (150, 60, 244), (255, 96, 196), (255, 196, 232))


def pegasus_mane(done):
    line = NOW["top"]
    ups = [(0, .0, 1), (0, .6, 1), *[(0, 1, .6)] * 3, (0, .9, .8), (0, .6, 1)]
    line_t = [(0, 1.95, 3.50), (0, 2.62, 4.02), (0, 3.32, 3.66), (0, 3.72, 2.80), (0, 3.92, 1.90), (0, 4.36, 1.10)]
    tail = B.tail(line_t, (.20, .46, .62, .60, .42, .03), (MANE4[0], MANE4[1]), [(.30, .52, (255, 86, 190)), (.52, .74, (255, 134, 96)), (.74, 1.0, (255, 206, 70))], None, soft=0, m=10)
    return dict(Mane=[B.crest(line, ups, (.30, .80, 1.25, 1.35, 1.20, .90, .35), MANE4, .24, .62, .40)], Tail=tail)


HAIR["RainbowPegasus"] = pegasus_mane


def pegasus_coat(s):
    white, mist, sky, blue, deep = A(255, 255, 255), A(214, 234, 255), A(120, 198, 255), A(48, 132, 250), A(30, 78, 214)
    s.ground("Body|Neck|Leg..|Shin..", lambda q, d: mix(mist, white, up_(q, 2.2, 3.6)))
    socks(s, [(h, lambda g, k=k: -scallop(g, 2 * np.pi / 5, .20, k), c) for h, c, k in ((2.15, sky, 0), (1.72, blue, .5), (.90, deep, 0))], near=.14)          # the sky under the edge of the clouds
    root = B.along(NOW["top"])
    s.mark("Neck|Body", lambda q: (lambda u, far, long: np.minimum(.38 + scallop(u * long, .52, .24) - far, np.minimum(u - .02, .97 - u) * 9))(*root(q)), A(MANE4[1]), near=.14)
    s.mark("Body", lambda q: 2.62 - scallop(q[:, 1] + 9, .52, .20) - q[:, 2], sky, near=.12)


PAINT["RainbowPegasus"] = pegasus_coat

# ---------------------------------------------------------------- TaurusBull: moonlight in front, a night full of stars behind; one fin over the hump, a tail that ends in a drop of night
BARE["TaurusBull"] = {}


def taurus_bull(a):
    import _fix_heavy as H
    o, f = H.own(), a.b.head
    glow = []
    for s in (1, -1):                                       # the lyre: one round sweep
        path = [f.at(A(p) * (s, 1, 1)) for p in o.LYRE]
        r = .38 * o.HEAD_K, .05 * o.HEAD_K
        H.add(a, "Head", ringed(path, *r, [(196, 92, 20), (236, 138, 30), (255, 176, 52), (255, 220, 128), (255, 250, 232)], 12, .92, 10, 1.2, (0, 1, 0)))
        glow.append(H.thread(path, *r, (0, -1, 0), .26, .80, .055))
    a.out("HornGlow", range(len(a.parts["HornGlow"].faces)))
    H.add(a, "HornGlow", *glow)
    for s, t in ((1, "L"), (-1, "R")):                      # knee plates and shields lie on the skin
        k = o.LEGS["F" + t][1]
        H.seat(a, "ShinF" + t, (-9, -9, k[2] - .5), (9, k[1] - .2, k[2] + .5), (0, -1, 0), ["ShinF" + t])
        H.seat(a, "Body", (.9 if s > 0 else -9, -1.9, 2.6), (9 if s > 0 else -.9, -.6, 4.4), (s, 0, 0), ["LegF" + t, "Body"])
    H.seat(a, "Body", (-.8, -9, 1.8), (.8, -2.1, 3.7), (0, -1, 0), ["Body"])
    for t in o.LEGS:
        n, (x, y, *z) = "Shin" + t, o.LEGS[t][3]
        z = z[0] if z else 0
        shed(a, n, [i for g in a.pieces(n) if .5 < g[1][2] - z < 1.05 for i in g[0]])
        band(a, n, (x, y + (.20 if t[0] == "F" else .26), z + .92), (0, 0, 1), .30, (o.NAVY[1], GOLD[1], GOLD[2]), near=.75, thick=.05, rim=.045)
    NOW["top"] = [f.at((0, .10, .66)), *ridge(a, "Head Body", (-2.2, -1.8, -1.3, -.7, -.1, .5, 1.0))]


ALL["TaurusBull"] = taurus_bull
NIGHT, SKY = A(14, 20, 92), A(44, 84, 226)


def bull_mane(done):
    line = NOW["top"]
    ups = [(0, -.2, 1), (0, .0, 1), (0, .1, 1), (0, .2, 1), (0, .3, 1), (0, .4, 1), (0, .4, 1), (0, .3, 1)]
    tail = [barrel([(0, 2.15, 3.50), (.04, 2.82, 3.56), (.20, 3.26, 3.06), (.34, 3.52, 2.44), (.42, 3.66, 2.06)], (.22, .15, .13, .12, .13), (SKY, SKY, NIGHT), (0, 0, 1), 8, 9),
            barrel([(.42, 3.66, 2.10), (.44, 3.70, 1.92), (.48, 3.78, 1.60), (.52, 3.88, 1.24), (.56, 3.98, .86)], (.13, .27, .33, .22, .01), (NIGHT, NIGHT, SKY, (120, 200, 255), (190, 240, 255)), (0, 1, .3), 6)]
    return dict(Body=[*done["Body"], dict(B.crest(line, ups, (.30, .60, .85, 1.05, 1.05, .85, .60, .20), (NIGHT, (26, 48, 176), (70, 130, 250), (170, 226, 255)), .28, .62, .42), skin=False)], Tail=tail)


HAIR["TaurusBull"] = bull_mane


def bull_coat(s):
    white, moon = A(255, 255, 255), A(196, 208, 248)
    pale, dark = (lambda c: c.min(1) > 90), (lambda c: c[:, 2] > c[:, 0] * 1.5)
    s.ground("Body|LegF.|ShinF.", lambda q, d: mix(moon, white, up_(q, 1.6, 3.8)), only=pale)
    night = lambda q: mix(SKY, NIGHT, np.clip((q[:, 1] - .1) / 2.0 + (3.0 - q[:, 2]) * .12, 0, 1)[:, None])       # noqa: E731
    s.ground("Body|LegH.|ShinH.", lambda q, d: night(q), only=dark)
    s.mark("Body", lambda q: q[:, 1] - .05 + np.maximum(teeth(q[:, 2] + 9, .80, .62, .5), .6 * teeth(q[:, 2] + 9, .80, .62, .5, .5)), night, only=pale)
    r = np.random.default_rng(4)
    sky = [(y + r.uniform(-.13, .13), z + r.uniform(-.13, .13), r.choice((.10, .13, .19))) for y in np.arange(.55, 2.9, .47) for z in np.arange(1.35, 3.9, .47)]
    s.mark("Body|LegH.", stars(sky), A(196, 236, 255), only=dark, near=.10, side=lambda n: np.abs(n[:, 0]) > .72)


PAINT["TaurusBull"] = bull_coat


for _n, _f in list(ALL.items()):                            # the frame of the head goes over to what is made after the things have been laid on
    ALL[_n] = lambda a, f=_f: (NOW.update(head=getattr(a.b, "head", None), own=sys.modules["__main__"]), f(a))[1]
for _n, _f in list(PAINT.items()):
    PAINT[_n] = lambda s, f=_f: (f(s), lean(s))[0]
