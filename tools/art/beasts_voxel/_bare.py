"""_bare: no fur and no body feathers any more (the owner, 30 December, after he graded all 141: "The fur you made in alot of these doesnt look good, especially in land mammals ... the bugs and
sea creatures look amazing ... my suggestion is to remove it for both birds and land animals, look at how you did the shading for the snow leopards tail aswell as spots on his body, that didnt need
any fur but still looked much better than the mane. And also, your skipping alot of details on how the claws look and they dont really encorporate into the rest of the game").
An animal in BARE has the clean cut forms that the sea creatures have, and its coat is painted on them:
    Skin        the painter: grounds that run from back to belly, bands as on the leopard's tail, clean borders in teeth, spots, stripes. Colours meet in a cut of the surface itself, nothing lies on it
    paw, foot   feet with toes, knuckles, a bed for every claw and claws that run from the colour of the foot to a pale point. Every animal of the game gets them, not only the bare ones
    tail        a clean tail of rings, as thick as one likes, painted like the skin
What single creatures get stands in _bare_<group>.py: BARE = {Id: settings for HOW}, PAINT = {Id: function(s)}, s = the Skin of the finished creature, in the units of its recipe
(x to its left, -y to the front, z up)."""
import glob
import importlib
import math
import os
import re
import sys

import numpy as np

import _voxel as V

A, unit = V.A, V.unit
HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = sys.modules["__main__"]
mix = lambda a, b, t: A(a) + (A(b) - A(a)) * t                                                                 # noqa: E731
IVORY = A(255, 248, 232)


def files():
    return [importlib.import_module(os.path.basename(f)[:-3]) for f in sorted(glob.glob(os.path.join(HERE, "_bare_*.py"))) if "." not in os.path.basename(f)[:-3]]


def of(pid, name="BARE"):
    """what the group files say of this creature"""
    return next((getattr(m, name)[pid] for m in files() if pid in getattr(m, name, {})), None)


# ------------------------------------------------------------------------------------------------ forms

def light_of(n):
    """the light that is painted on a flat face: as on the thin forms of the kit, a little softer than on the steps"""
    return V.side_tone(np.atleast_2d(n))


def loft(rings, tones, caps=(True, True), light=1.0):
    """flat faces over rings with the same number of corners; tones = a colour for each ring, or for each corner of each ring"""
    R = [A(r) for r in rings]
    m = len(R[0])
    T = [np.tile(A(t), (m, 1)) if np.ndim(t) == 1 else A(t) for t in tones]
    polys = [([R[i][k], R[i][(k + 1) % m], R[i + 1][(k + 1) % m], R[i + 1][k]], [T[i][k], T[i][(k + 1) % m], T[i + 1][(k + 1) % m], T[i + 1][k]]) for i in range(len(R) - 1) for k in range(m)]
    polys += [(list(R[0][::-1]), list(T[0][::-1]))] * caps[0] + [(list(R[-1]), list(T[-1]))] * caps[1]
    mid = np.vstack(R).mean(0)
    vol = sum(np.dot(A(q[0]) - mid, np.cross(A(q[i]) - mid, A(q[i + 1]) - mid)) for q, _ in polys for i in range(1, len(q) - 1))
    if vol < 0:
        polys = [(q[::-1], c[::-1]) for q, c in polys]
    VV, F, C, n = [], [], [], 0
    for q, c in polys:
        q, c = A(q), A(c)
        d = np.cross(q[2] - q[0], q[-1] - q[1]) if len(q) > 3 else np.cross(q[1] - q[0], q[2] - q[0])
        if np.linalg.norm(d) < 1e-9:
            continue
        VV.append(q)
        C.append(np.clip(c * light_of(unit(d))[0] * light, 0, 255))
        F.append(tuple(range(n, n + len(q))))
        n += len(q)
    return dict(V=np.vstack(VV), F=F, C=np.vstack(C), U=np.zeros((n, 2)), smooth=False, shared=True, lit=True)


def section(c, side, up, w, lo, hi, top=.36, foot=.14):
    """a ring of eight corners: a box with broad upper and small lower corners. c = its middle on the ground line, w = half its width, lo, hi = from where to where along `up`"""
    t, b = min(top * (hi - lo), .55 * w), min(foot * (hi - lo), .3 * w)
    return A([A(c) + A(side) * x + A(up) * z for x, z in ((-w + b, lo), (w - b, lo), (w, lo + b), (w, hi - t), (w - t, hi), (-w + t, hi), (-w, hi - t), (-w, lo + b))])


def flip(q):
    """the twin on the other side of the creature"""
    return {**q, "V": q["V"] * (-1, 1, 1), "F": [tuple(f)[::-1] for f in q["F"]]}


def claw(path, r, tone, skin, up=(0, 0, 1), bed=True, m=6, tip=.62):
    """a claw: a ridge along its back, thick at its bed, one curve to a sharp end. It begins in the dark of the foot and gets pale to its point. path = from the bed to the end -> [pieces]"""
    tone, skin = A(tone), A(skin)
    p = V.curve(path, m)
    d, n, s = V.frames(p, up)
    x = np.linspace(0, 1, m)
    w = r * np.interp(x, (0, .22, .5, .8, 1), (1.04, 1.10, .90, .54, .03))
    root = mix(skin * .70, tone * .62, .30)
    cols = [np.interp(t, (0, .34, .66, 1), (0, 1, 2, 3)) for t in x]
    ramp = A([root, tone * .90, tone * 1.06, mix(tone, IVORY, tip)])
    cols = [ramp[int(min(c, 2.999))] * (1 - c % 1 if c < 3 else 0) + ramp[min(3, int(min(c, 2.999)) + 1)] * (c % 1 if c < 3 else 1) for c in cols]
    shape = ((0, 1.16), (.80, .42), (.70, -.52), (0, -.86), (-.70, -.52), (-.80, .42))                          # the ridge on top, a flat side below
    rings = [p[i] + s[i] * (a * w[i])[..., None] + n[i] * (b * w[i])[..., None] for i in range(m) for a, b in (A(shape).T,)]
    out = [loft(rings, [np.clip(c, 0, 255) for c in cols], (False, True))]
    if bed:
        c, t = p[0], unit(p[1] - p[0])
        ring = lambda q, k: A([c + t * q * r + s[0] * a * k * r + n[0] * b * k * r for a, b in shape])            # noqa: E731
        dark = skin * .70
        out.append(loft([ring(-.55, 1.02), ring(-.05, 1.34), ring(.34, 1.26), ring(.52, 1.0)], [dark * 1.12, dark * 1.12, dark, dark * .8], (True, False)))
    return out


def nail(c, d, w, z, tone, skin):
    """the short broad nail of a gentle animal, or of a heavy one: a rounded plate before the toe, standing on the ground. c = the middle of the front of the toe on the ground, d = where the toe points, w = half its width, z = its height"""
    side, up, tone = np.cross(d, (0, 0, 1.0)), A(0, 0, 1), A(tone)
    c = A(c)
    r = [section(c + A(d) * t, side, up, w * k, 0, z * h, .5, .02) for t, k, h in ((-.5 * w, .96, .98), (.22 * w, 1.0, 1.0), (.55 * w, .88, .80))]
    return [loft(r, [mix(tone, skin, .30) * .86, tone * .98, mix(tone, IVORY, .35)], (False, True))]


# ------------------------------------------------------------------------------------------------ feet

def tone_of(t):
    """the plain colour of a tone of the kits, or a colour as it is"""
    t = t[0] if isinstance(t, list) else t
    return A(t) if len(t) == 3 and np.isscalar(t[0]) else A(MAIN.flat(t))


def deep_of(skin):
    """the grooves between the toes"""
    return A(skin) * (.62, .62, .70)


def paw_pieces(x, y, xs, w, sole, nails, wide=.41, long=1.0, high=1.0, hook=1.0, blunt=False, yaw=0.0):
    """the paw of a beast: a wedge from the heel over the instep to the knuckles, separate toes that arch and come down, a claw in its bed on each. The arguments are those of Clay.paw"""
    skin, tone = tone_of(sole), tone_of(nails)
    dark = skin @ A(.3, .59, .11) < 80                      # on a night-coloured foot the toes need more light to be seen
    lit_ = lambda c: mix(skin * c, skin / max(skin.max(), 1) * 215, max(0, c - .9) * 1.1) if dark else skin * c          # noqa: E731
    up, X_, Y = A(0, 0, 1), A(1, 0, 0), A(0, 1, 0)
    xs = [t * .84 for t in sorted(xs)]
    n = len(xs)
    gap = (xs[-1] - xs[0]) / max(n - 1, 1) if n > 1 else 2 * w
    half, h = max(abs(t) for t in xs) + gap * .46, .50 * high
    row = lambda dy, k, z, t: (section((x, y + dy * long, 0), X_, up, half * k, 0, h * z, .42, .10), lit_(t))     # noqa: E731
    body = [row(.50, .56, .46, .80), row(.40, .74, .78, .90), row(.14, .86, 1.10, .98), row(-.12, .96, 1.06, 1.02), row(-.30, .98, .84, .96), row(-.40, .94, .58, .84)]
    out = [loft([r for r, _ in body], [t for _, t in body])]
    front = -.40
    for i, t in enumerate(xs):
        q = (i - (n - 1) / 2) / max((n - 1) / 2, .5)
        g = math.radians(13 * q)
        d = A(math.sin(g), -math.cos(g), 0)
        side = A(math.cos(g), math.sin(g), 0)
        o = A(x + t * .97, y + (-.16 + .03 * q * q) * long, 0)
        reach = (.50 - .05 * q * q) * long
        e = gap * .475
        rows = ((-.10, .92, .02, .92, .86), (.20, 1.0, 0, 1.06, 1.06), (.44, 1.04, 0, 1.00, 1.10), (.72, 1.0, 0, .74, 1.02), (.94, .88, 0, .50, .92), (1.0, .70, .02, .36, .80))
        out.append(loft([section(o + d * reach * a, side, up, e * k, h * lo, h * hi, .44, .16) for a, k, lo, hi, _ in rows], [lit_(c) for *_, c in rows]))
        if i:                                               # the dark groove between two toes
            m = A((x + (t + xs[i - 1]) / 2 * .97, y - .16 * long, 0))
            out.append(loft([section(m + A(0, -1, 0) * reach * a, X_, up, gap * .13, 0, h * z, .3, .1) for a, z in ((-.1, .80), (.40, .74), (.70, .44))], [deep_of(skin)] * 3))
        tip = o + d * reach
        if blunt:
            out += nail(tip - d * .02, d, e * .72, h * .40, tone, skin)
            continue
        L, r = (.20 + .13 * hook) * long ** .5, min(e * .66, h * .24) * (.86 + .14 * hook)
        root = tip - d * .10 * long + up * h * .46
        out += claw([root, root + d * L * .42 + up * h * .10, root + d * L * .88 - up * h * .12, A((*(root + d * L * 1.14)[:2], .012))], r, tone, skin)
    if yaw:
        R = V.turn(z=yaw)
        for q in out:
            q["V"] = (q["V"] - (x, y, 0)) @ R.T + (x, y, 0)
    return out


def put(clay, part, pieces, twin=False):
    """pieces go straight to a part of the creature, beside the clay"""
    store = clay.__dict__.setdefault("claws", [])
    other = sys.modules["_blocks"].other
    for q in pieces:
        store.append((part, q))
        if twin:
            store.append((other(part), flip(q)))


def paw(self, part, x, y, xs, w, sole, claw, web=None, wide=.41, long=1.0, high=1.0, hook=1.0, **k):
    """stands for Clay.paw"""
    put(self, part, paw_pieces(x, y, xs, w, sole, claw, wide, long, high, hook, bool(MAIN.HOW.get("gentle") or MAIN.HOW.get("nails"))), k.get("twin", False))


def bird_foot(at, R, skin, nails, long=1.0, w=.15, high=.30, toes=((-30, .92), (0, 1), (30, .92), (180, .58)), hook=1.0, web=None, top=None):
    """a bird's foot at any place, turned as a whole (R): a knuckle on which the shank stands, toes of two members with a scale on each, a hooked talon in its bed. top = how high the knuckle reaches"""
    skin, tone, up = tone_of(skin), tone_of(nails), A(0, 0, 1)
    X_ = A(1, 0, 0)
    light = np.minimum(mix(skin, (255, 255, 255), .16), 255)
    top = top or high * 1.9
    rows = ((w * .55, 1.02, top, .92), (w * .30, 1.34, top * .72, 1.0), (-w * .15, 1.62, high * 1.0, 1.04), (-w * .9, 1.36, high * .74, .96), (-w * 1.5, .90, high * .5, .86))
    out = [loft([section((0, y, 0), X_, up, w * k, high * .04, z, .40, .16) for y, k, z, _ in ((w * 1.35, .80, high * .62, 0), *rows)], [skin * .84] + [skin * c for *_, c in rows])]
    ends = []
    for a, q in toes:
        g = math.radians(a)
        d, side, L = A(math.sin(g), -math.cos(g), 0), A(math.cos(g), math.sin(g), 0), long * q
        mem = ((.06, .98, 0, .86, .88), (.24, 1.06, 0, .92, 1.0), (.40, .92, 0, .66, .94), (.52, 1.02, 0, .74, 1.02), (.66, .90, 0, .54, .96), (.76, .66, .02, .40, .84))
        out.append(loft([section(d * L * t, side, up, w * k, high * lo, high * hi, .42, .16) for t, k, lo, hi, _ in mem], [skin * c for *_, c in mem]))
        for t0, t1, k0, k1, z0, z1 in ((.14, .33, .62, .74, .90, .93), (.45, .60, .60, .66, .74, .70)):           # a scale on each member
            r = [A([d * L * t + side * w * e + up * z * high for e, z in ((-k, z_), (k, z_), (k * .7, z_ + .16), (-k * .7, z_ + .16))]) for t, k, z_ in ((t0, k0, z0 - .06), (t1, k1, z1 - .10))]
            out.append(loft(r, [light * .94, light]))
        root = d * L * .68 + up * high * .40
        C = (.24 + .16 * hook) * long ** .5
        out += claw([root, root + d * C * .40 + up * high * .26, root + d * C * .84 + up * high * .04, d * (L * .68 + C * 1.04) + up * .012], min(w * .62, high * .34) * (.84 + .16 * hook), tone, skin)
        ends.append((a, d * L * .60))
    if web:
        f = [e for a, e in ends if abs(a) < 90]
        for a, z in zip(f, f[1:]):
            m = (a + z) / 2
            tri = lambda h: A([(0, -w * .4, 0), a * .98, m * .90, z * .98]) + up * h                              # noqa: E731, B023
            out.append(loft([tri(.02), tri(high * .34)], [tone_of(web) * .8, tone_of(web)]))
    for q in out:
        q["V"] = q["V"] @ A(R).T + A(at)
    return out


def hoof_pieces(x, y, w, l, h, tone, z=0.0, parts=2, yaw=0.0):
    """a hoof: a dark crown band, a wall that widens to the ground with a pale rim below, its front leaning; a cloven one of two halves with a groove. w, l = half sizes"""
    tone, up, out = tone_of(tone), A(0, 0, 1), []
    R = V.turn(z=yaw)
    for s in ((0,) if parts == 1 else (1, -1)):
        a, c = (w, .36) if parts == 1 else (w * .475, .24)

        def ring(q, long, back, u):
            pts = ((-1, -1 + c), (-1 + c, -1), (1 - c, -1), (1, -1 + c), (1.0, .2), (1 - c * .5, 1), (-1 + c * .5, 1), (-1.0, .2))
            return A([R @ A(s * w * .515 * q + a * q * i, back + l * long * j, u) + A(x, y, z) for i, j in pts])
        rows = ((1.0, 1.0, 0, 0, mix(tone, IVORY, .34)), (1.03, 1.02, 0, .10, mix(tone, IVORY, .30)), (1.0, .985, .010 * l, .16, tone * .98), (.90, .85, .10 * l, .66, tone * 1.05), (.86, .80, .13 * l, .78, tone * .92),
                (.95, .88, .13 * l, .82, tone * .66), (.93, .86, .14 * l, 1.0, tone * .72), (.74, .66, .15 * l, 1.06, tone * .6))
        out.append(loft([ring(q, lo, b, h * u) for q, lo, b, u, _ in rows], [t for *_, t in rows]))
    return out


# ------------------------------------------------------------------------------------------------ the kits listen

def listen():
    """every foot and every claw of the kits is made here"""
    K = sys.modules["_blocks"]
    K.Clay.paw = paw
    B, R_, U, C_, H, Z = (importlib.import_module(n) for n in ("_birds", "_raptors", "_brutes", "_scaled", "_hoofs", "_heavy"))
    who = lambda clay: getattr(getattr(clay, "clay", clay), "clay", getattr(clay, "clay", clay))                  # noqa: E731

    def foot(clay, part, at, skin, nails, rot=(0, 0, 0), long=1.0, w=.15, high=.30, toes=((-30, .92), (0, 1), (30, .92), (180, .58)), hook=1.0, web=None):
        put(who(clay), part, bird_foot(at, K.turn(rot), skin, nails, long, w, high, toes, hook, web))

    def talon(self, part, x, y, skin, nails, long=1.0, w=.15, high=.30, toes=((-30, .92), (0, 1), (30, .92), (180, .58)), **k):
        put(self, part, bird_foot((x, y, 0), np.eye(3), skin, nails, long, w, high, toes), k.get("twin", False))
    B.foot, K.Clay.talon = foot, talon

    def thigh(clay, L, s, hip, knee, size, coat, *a, **k):
        """a drumstick that gets thin before the knee, so that the shank grows out of it"""
        hip, knee, (d, w) = A(hip), A(knee), size
        e = knee - hip
        clay.tube(L, [hip - e * .34 + (-.12 * s, .10, 0), hip - e * .06, hip + e * .40, hip + e * .78, knee + e * .08, knee + e * .24], [(d * .62, w * .55), (d, w), (d * 1.0, w * .98), (d * .72, w * .72), (d * .44, w * .46), (d * .28, w * .30)], (s, 0, 0), coat)

    def shank(clay, L, s, line, r, tones, scales=None, count=5):
        """the bare leg: a knob at the heel, a slim shaft with shields down its front, a knob on the foot"""
        k, h, f = (A(q) for q in line)
        u, v = unit(h - k), unit(f - h)
        at = [k - u * r * 1.2, k * .5 + h * .5, h - u * r * .9, h + v * r * .25, h + v * r * 1.5, h * .35 + f * .65, f]
        clay.tube(L, at, [(r * 1.12, r * 1.06), (r * 1.06, r * 1.0), (r * 1.16, r * 1.10), (r * 1.34, r * 1.26), (r * 1.02, r * .98), (r * .90, r * .88), (r * 1.16, r * 1.12)], (s, 0, 0), tones)
        skin = tone_of(scales or tones)
        light, x = np.minimum(mix(skin, (255, 255, 255), 0 if scales else .18), 255), A(1, 0, 0)
        front = unit(np.cross(x, v))
        front = front if front[1] < 0 else -front
        a, z, n = h + v * r * 1.3, f + v * r * .1, max(3, int(np.linalg.norm(f - h) / (r * 1.5)))
        for i in range(n):                                  # shields that lie over each other
            p, q = a + (z - a) * i / n, a + (z - a) * (i + 1.12) / n
            row = lambda c, w, g: A([c + x * m * w + front * (r * .72 + t) for m, t in ((-1, -r * .16), (-.62, g), (.62, g), (1, -r * .16))])         # noqa: E731
            put(who(clay), L, [loft([row(p, r * .62, r * .16), row(p + (q - p) * .55, r * .78, r * .26), row(q, r * .66, r * .34), row(q, r * .60, r * .10)], [light * .92, light, light * 1.04, light * .7])])

    def bird_leg(clay, tag, hip, knee, heel, foot_, cloth, skin, nails, s=1.0, long=1.02, w=.155, high=.32, count=7, spur=True, shank=.17, fall=.62, lift=0.0, bare=False):
        L, side = "Leg" + tag, 1 if tag[-1] == "L" else -1
        S_ = "Shin" + tag if clay.shins else L
        hip, knee, heel, at = (A(q) for q in (hip, knee, heel, (*foot_[:2], lift)))
        thigh(clay, L, side, hip + A(0, .04, .10) * s, knee, (.60 * s, .46 * s), cloth[0])
        bones(clay, S_, side, (knee, heel, at + (0, .04, high * 1.2)), shank, skin[1])
        if spur:
            d = A(0, 1, 0)
            put(who(clay), S_, claw([heel + d * shank * .8, heel + d * (shank + .16) + (0, 0, .02), heel + d * (shank + .30) + (0, 0, .14)], shank * .52, tone_of(nails), tone_of(skin[1])))
        put(who(clay), S_, bird_foot(at, np.eye(3), skin[1], nails, long, w, high))
    bones = shank
    B.thigh, B.shank = thigh, shank
    R_.bird_leg = bird_leg

    def one(clay, part, path, up, r, tones, **k):
        """a single claw at the end of a finger"""
        put(who(clay), part, claw(path, r * 1.08, tone_of(tones[len(tones) // 2]), tone_of(tones[0]) * .8, up, bed=True), k.get("twin", False))
    U.claw = one

    def brute(clay, part, x, y, xs, w, skin, nails, wide=.5, long=1.0, high=1.0, hook=1.0, light=None):
        put(who(clay), part, paw_pieces(x, y, xs, w, skin, nails[len(nails) // 2] if not np.isscalar(nails[0][0]) else nails, wide, long * 1.05, high * .78, hook, bool(MAIN.HOW.get("gentle") or MAIN.HOW.get("nails"))))
    U.foot = brute
    toad = importlib.import_module("_bare_scales")
    C_.hand, H.webfoot = toad.hand, toad.webbed              # the flat hands of geckos and newts, the long feet of toads and hoppers
    H.whole = lambda clay, part, x, y, w, l, h, tone: put(who(clay), part, hoof_pieces(x, y, w * .5, l * .5, h, tone, 0, 1))
    H.cloven = lambda clay, part, x, y, w, l, h, tone, z=0: put(who(clay), part, hoof_pieces(x, y, w * .5, l * .5, h, tone, z, 2))


# ------------------------------------------------------------------------------------------------ the painter

def teeth(y, step, high, lean=.35, phase=0.0):
    """a border in teeth: at the place y along it, how far it hangs down (0 .. high). lean = where in each tooth its point lies (0 .. 1)"""
    u = ((y / step + phase) % 1)
    return high * np.where(u < lean, u / lean, (1 - u) / (1 - lean))


class Skin:
    """the coat of the finished creature. parts = {name: [piece, ...]} as they go into the file; only faces of the animal itself (piece["skin"]) are painted, never what it wears.
    A place is q = (n, 3), a direction d = (n, 3)."""

    def __init__(self, parts, recipe):
        self.parts, self.o = parts, recipe

    def names(self, which):
        return [n for n in self.parts if re.fullmatch(which, n) and not n.endswith("Glow")]

    def pieces(self, which):
        return [(n, i, q) for n in self.names(which) for i, q in enumerate(self.parts[n]) if q.get("skin")]

    def box(self, which):
        v = np.vstack([q["V"] for _, _, q in self.pieces(which)])
        return v.min(0), v.max(0)

    @staticmethod
    def _tri(q):
        """a piece as loose triangles with a colour at each corner"""
        T = np.array([(f[0], f[i], f[i + 1]) for f in q["F"] for i in range(1, len(f) - 1)])
        P, C = A(q["V"])[T], A(q["C"])[T]
        n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
        L = np.linalg.norm(n, axis=1)
        ok = L > 1e-10
        return P[ok], C[ok], n[ok] / L[ok, None]

    @staticmethod
    def _back(q, P, C):
        n = len(P)
        return {**q, "V": P.reshape(-1, 3), "C": np.clip(C, 0, 255).reshape(-1, 3), "F": [tuple(t) for t in np.arange(3 * n).reshape(-1, 3).tolist()], "U": np.zeros((3 * n, 2)), "smooth": False}

    @staticmethod
    def _halve(P, C, N, pick):
        """cuts the picked triangles through the middle of their longest side"""
        a = P[pick]
        L = np.stack([np.linalg.norm(a[:, (k + 1) % 3] - a[:, k], axis=1) for k in range(3)], 1).argmax(1)
        i = np.arange(len(a))
        c = C[pick]
        A0, B0, C0 = a[i, L], a[i, (L + 1) % 3], a[i, (L + 2) % 3]
        A1, B1, C1 = c[i, L], c[i, (L + 1) % 3], c[i, (L + 2) % 3]
        M0, M1 = (A0 + B0) / 2, (A1 + B1) / 2
        return (np.concatenate([P[~pick], np.stack([A0, M0, C0], 1), np.stack([M0, B0, C0], 1)]), np.concatenate([C[~pick], np.stack([A1, M1, C1], 1), np.stack([M1, B1, C1], 1)]),
                np.concatenate([N[~pick], N[pick], N[pick]]))

    def fine(self, which, size):
        """no side of a painted face is longer than size, so that a run of colour is smooth"""
        for n, i, q in self.pieces(which):
            P, C, N = self._tri(q)
            for _ in range(12):
                long = np.linalg.norm(P - np.roll(P, 1, 1), axis=2).max(1) > size
                if not long.any():
                    break
                P, C, N = self._halve(P, C, N, long)
            self.parts[n][i] = self._back(q, P, C)

    def ground(self, which, f, size=.8, light=1.0, only=None):
        """the coat: f(q, d) -> colour at each place. Light and dark of the faces are painted anew. only(c) = which faces, by their old colour"""
        self.fine(which, size)
        for n, i, q in self.pieces(which):
            P, C, N = self._tri(q)
            d = np.repeat(N[:, None], 3, 1).reshape(-1, 3)
            new = np.broadcast_to(A(f(P.reshape(-1, 3), d)), (len(P) * 3, 3)) * light_of(d) * light
            new = new.reshape(-1, 3, 3)
            if only is not None:
                new = np.where(only(C.mean(1))[:, None, None], new, C)
            self.parts[n][i] = self._back(q, P, new)

    def mark(self, which, f, tone, near=.18, only=None, keep=False, side=None):
        """a clean painted field: where f(q) > 0 the skin gets the colour tone (one, or tone(q)). The faces are cut along its border. near = how fine the border is followed.
        side(d) = which faces by the way they look, keep = the light and dark that is there stays (else painted anew)"""
        for n, i, q in self.pieces(which):
            P, C, N = self._tri(q)
            ok = np.ones(len(P), bool)
            if side is not None:
                ok &= side(N)
            if only is not None:
                ok &= only(C.mean(1))
            rest = P[~ok], C[~ok]
            P, C, N = P[ok], C[ok], N[ok]
            if not len(P):
                continue
            for _ in range(14):                             # finer near the border
                v = f(P.reshape(-1, 3)).reshape(-1, 3)
                L = np.linalg.norm(P - np.roll(P, 1, 1), axis=2).max(1)
                pick = (L > near) & (np.abs(v).min(1) < L * 1.05)
                if not pick.any() or len(P) > 60000:
                    break
                P, C, N = self._halve(P, C, N, pick)
            v = f(P.reshape(-1, 3)).reshape(-1, 3)
            v = np.where(np.abs(v) < 1e-6, 1e-6, v)
            inside, outside = (v > 0).all(1), (v < 0).all(1)
            Ps, Cs, Ns, In = [P[inside], P[outside]], [C[inside], C[outside]], [N[inside], N[outside]], [np.ones(inside.sum(), bool), np.zeros(outside.sum(), bool)]
            cut = ~(inside | outside)
            if cut.any():
                p, c, w, m = P[cut], C[cut], v[cut], N[cut]
                pos = w > 0
                lone = np.where(pos.sum(1) == 1, pos.argmax(1), (~pos).argmax(1))      # the corner that is alone on its side
                k = np.arange(len(p))
                a, b, z = (p[k, (lone + j) % 3] for j in range(3))
                ca, cb, cz = (c[k, (lone + j) % 3] for j in range(3))
                wa, wb, wz = (w[k, (lone + j) % 3] for j in range(3))
                t, u = (wa / (wa - wb))[:, None], (wa / (wa - wz))[:, None]
                ab, az, cab, caz = a + (b - a) * t, a + (z - a) * u, ca + (cb - ca) * t, ca + (cz - ca) * u
                Ps += [np.stack([a, ab, az], 1), np.stack([ab, b, z], 1), np.stack([ab, z, az], 1)]
                Cs += [np.stack([ca, cab, caz], 1), np.stack([cab, cb, cz], 1), np.stack([cab, cz, caz], 1)]
                Ns += [m] * 3
                In += [wa > 0, wa < 0, wa < 0]
            P, C, N, In = np.concatenate(Ps), np.concatenate(Cs), np.concatenate(Ns), np.concatenate(In)
            if In.any():
                flat = P[In].reshape(-1, 3)
                new = np.broadcast_to(A(tone(flat) if callable(tone) else tone), (len(flat), 3))
                d = np.repeat(N[In][:, None], 3, 1).reshape(-1, 3)
                if keep:
                    old = C[In].reshape(-1, 3) @ (.3, .59, .11)
                    new = new * np.clip(old / max(np.median(old), 1), .7, 1.25)[:, None]
                else:
                    new = new * light_of(d)
                C[In] = new.reshape(-1, 3, 3)
            self.parts[n][i] = self._back(q, np.concatenate([P, rest[0]]), np.concatenate([C, rest[1]]))

    def shade(self, which, f, only=None):
        """makes what is there darker or lighter: f(q) -> a factor, or three"""
        for n, i, q in self.pieces(which):
            k = A(f(A(q["V"])))
            self.parts[n][i] = {**q, "C": np.clip(A(q["C"]) * (k[:, None] if k.ndim == 1 else k), 0, 255)}

    # ---- fields for mark()
    @staticmethod
    def spots(places, axes=(1, 2), wob=.12, sides=5):
        """broken rounds: places = [(a, b, radius[, stretch along a]), ...] in the two axes, seen from there. A spot has a few flat sides, no two alike"""
        def f(q):
            u, w = q[:, axes[0]], q[:, axes[1]]
            best = np.full(len(q), -9.0)
            for i, (a, b, r, *s) in enumerate(places):
                x, y = (u - a) / (s[0] if s else 1), w - b
                g = np.arctan2(y, x) + i * 1.3
                k = np.pi / sides
                rim = r * (1 + wob * np.sin(2 * g + i)) * np.cos(k) / np.cos((g % (2 * k)) - k)
                best = np.maximum(best, rim - np.hypot(x, y))
            return best
        return f

    @staticmethod
    def rosettes(places, axes=(1, 2), thick=.36, gaps=3):
        """the leopard's broken rings"""
        def f(q):
            u, w = q[:, axes[0]], q[:, axes[1]]
            best = np.full(len(q), -9.0)
            for i, (a, b, r) in enumerate(places):
                x, y = u - a, w - b
                g, d = np.arctan2(y, x) + i * 2.1, np.hypot(x, y)
                k = np.pi / 7
                d = d / (np.cos(k) / np.cos((g % (2 * k)) - k))
                ring = np.minimum(r - d, d - r * (1 - thick))
                arc = r * .55 * (np.abs((g * gaps / (2 * np.pi)) % 1 - .5) * -1 + .40) * 2 * np.pi / gaps
                best = np.maximum(best, np.minimum(ring, arc))
            return best
        return f

    @staticmethod
    def strokes(lines, axes=(1, 2)):
        """stripes that run out into points: lines = [([(a, b), ...], half width), ...], broadest a third along"""
        def f(q):
            p = q[:, axes]
            best = np.full(len(q), -9.0)
            for line, wide in lines:
                L = V.curve(np.c_[A(line), np.zeros(len(line))], 13)[:, :2]
                t = np.linspace(0, 1, 13)
                w = wide * np.interp(t, (0, .33, 1), (.35, 1, 0))
                for a, z, wa, wz in zip(L, L[1:], w, w[1:]):
                    d = z - a
                    s = np.clip((p - a) @ d / max(d @ d, 1e-9), 0, 1)
                    best = np.maximum(best, wa + (wz - wa) * s - np.linalg.norm(p - a - s[:, None] * d, axis=1))
            return best
        return f


def along(line):
    """-> f(q): (share of the way along a line of places, how far from it, its length)"""
    L = V.curve(A(line), 61)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]

    def f(q):
        best, at = np.full(len(q), 1e9), np.zeros(len(q))
        for i, (a, z) in enumerate(zip(L, L[1:])):
            d = z - a
            t = np.clip((q - a) @ d / max(d @ d, 1e-12), 0, 1)
            far = np.linalg.norm(q - a - t[:, None] * d, axis=1)
            near = far < best
            best, at = np.where(near, far, best), np.where(near, s[i] + t * (s[i + 1] - s[i]), at)
        return at / s[-1], best, s[-1]
    return f


def tail(line, radii, colour, bands=(), end=None, n=8, m=13, flat=1.0, up=(0, 0, 1), soft=.55):
    """the tail that the owner likes (the snow leopard's): clean rings of eight sides along a line, each stretch with a run of light and dark. radii = half widths along it, colour = one or several from root
    to tip, bands = [(from, to, colour)] shares of the way: clean where a band begins, a soft run of the share `soft` where it ends (0 = clean too), end = the colour of a blunt cap"""
    base = V.curve(np.c_[A(line), np.interp(np.linspace(0, 1, len(line)), np.linspace(0, 1, len(radii)), radii)], 121)
    ts = sorted({*np.linspace(0, 1, m).round(4).tolist(), *[t for a, z, _ in bands for t in ((a, z) if not soft else (a, a + (z - a) * (1 - soft), z))]})
    ts = [t for i, t in enumerate(ts) if not i or t - ts[i - 1] > .012]
    at = lambda t: A([np.interp(t, np.linspace(0, 1, 121), c) for c in base.T])                                  # noqa: E731
    P = A([at(t) for t in ts])
    d, nn, s = V.frames(P[:, :3], up)
    ca = np.atleast_2d(A(colour))
    run = lambda t: A([np.interp(t, np.linspace(0, 1, len(ca)), c) for c in ca.T])                                # noqa: E731

    def tone(t, after):
        c = run(t)
        for a, z, k in bands:
            if (a <= t < z - 1e-9 if after else a < t <= z + 1e-9):
                f = 1 if not soft else np.clip((z - t) / max((z - a) * soft, 1e-6), 0, 1)
                c = mix(c, k, f)
        return c
    g = 2 * np.pi * (np.arange(n) + .5) / n
    ring = lambda i: P[i, :3] + s[i] * (np.cos(g) * P[i, 3])[:, None] + nn[i] * (np.sin(g) * P[i, 3] * flat)[:, None]      # noqa: E731
    out = []
    for i in range(len(ts) - 1):
        k = 1 + .035 * (-1) ** i                            # each stretch catches the light a little otherwise
        out.append(loft([ring(i), ring(i + 1)], [tone(ts[i], True) * k, tone(ts[i + 1], False) * k], (i == 0, i == len(ts) - 2)))
    if end is not None:
        c = P[-1, :3]
        out.append(loft([ring(len(ts) - 1) * .999 + c * .001, c + d[-1] * P[-1, 3] * .55 + (ring(len(ts) - 1) - c) * .62], [A(end), A(end) * 1.05]))
    return [dict(q, skin=True) for q in out]


def crest(line, ups, high, tones, thick=.16, step=.5, deep=.45, lean=.62, m=None, mid=.55, base=.85):
    """a mane, a mohawk, a comb in one clean closed piece, as the fins of the dragons are: a wall along `line`, thick at its root and sharp above, its upper edge in teeth. ups = the way it stands (one, or one
    for each place), high = how high along the line, tones = from root to edge, step = how long a tooth is, deep = how deep the cuts between them (share of the height), lean = where in a tooth its point
    lies (above .5 = they point on along the line)"""
    n = len(line)
    base_ = V.curve(np.c_[A(line), np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(high)), high), A(ups) if np.ndim(ups) > 1 else np.tile(A(ups), (n, 1))], 121)
    s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(base_[:, :3], axis=0), axis=1))]
    teeth_ = max(2, int(round(s_[-1] / step)))
    ts = sorted({0.0, 1.0, *[(i + k) / teeth_ for i in range(teeth_) for k in (0, lean * .55, lean) if (i + k) / teeth_ < 1]})
    P = A([[np.interp(t, s_ / s_[-1], c) for c in base_.T] for t in ts])
    k = A([1 - deep * (1 - u / lean if u < lean else (u - lean) / (1 - lean)) for u in [(t * teeth_) % 1 for t in ts]])
    k[0] = k[-1] = 1 - deep
    d = unit(np.gradient(P[:, :3], axis=0))
    up = unit(P[:, 4:7] - d * (P[:, 4:7] * d).sum(1, keepdims=True))
    x = np.cross(d, up)
    ends = np.interp(ts, (0, .06, .94, 1), (.35, 1, 1, .35))
    c = np.atleast_2d(A(tones))
    tone = lambda q: A([np.interp(q, np.linspace(0, 1, len(c)), v) for v in c.T])                                # noqa: E731
    rings, cols = [], []
    for i in range(len(ts)):
        h, t = P[i, 3] * k[i], thick * ends[i]
        b = P[i, :3]
        lean_ = d[i] * step * .55 * (k[i] - (1 - deep)) / max(deep, 1e-6)                                         # the points of the teeth lie on along the line
        rings.append(A([b - up[i] * thick * .6 - x[i] * t * base, b - up[i] * thick * .6 + x[i] * t * base, b + up[i] * h * mid * .5 + x[i] * t, b + up[i] * h * mid + x[i] * t * .66 + lean_ * .4, b + up[i] * h + lean_,
                        b + up[i] * h * mid - x[i] * t * .66 + lean_ * .4, b + up[i] * h * mid * .5 - x[i] * t]))
        cols.append(A([tone(0), tone(0), tone(mid * .4), tone(mid * .8), tone(1), tone(mid * .8), tone(mid * .4)]))
    return dict(loft(rings, cols), skin=True)


GONE = ("Spear", "Spears", "Arrows", "Harpoon")             # "tiny accessories like the arrows ... look wierd, incorporate better or remove": no animal carries weapons in the air beside it any more


# ------------------------------------------------------------------------------------------------ the chisel

CUT = r"(Body|Belly|Chest|Neck|Mane|Hump|Leg|Shin|Thigh|Arm|Fore|Coil|Tail|Rump)[A-Z]*\d*"      # the parts that are cut like stone; ears, wings and what is thin stay clean
FACE = r"(Head|Jaw|Snout)[A-Z]?\d*"                          # and these finer: a face stays calm
SUN = unit(A(-.15, -.45, .88))                               # where the light on an edge comes from


def facets(q):
    """the faces of a piece before it is painted: a face of the kit is a fan of triangles that follow each other -> [(corners, numbers of its triangles)]"""
    V_, out, poly, ids = A(q["V"]), [], None, []
    for j, f in enumerate(q["F"]):
        p = V_[list(f)]
        if poly is not None and len(f) == 3 and len(poly) < 6 and np.abs(p[0] - poly[0]).max() < 1e-6 and np.abs(p[1] - poly[-1]).max() < 1e-6:
            a, b = np.cross(poly[-2] - poly[0], poly[-1] - poly[0]), np.cross(p[1] - p[0], p[2] - p[0])
            if a @ b > .82 * np.linalg.norm(a) * np.linalg.norm(b):
                poly.append(p[2])
                ids.append(j)
                continue
        if poly is not None:
            out.append((A(poly), ids))
        poly, ids = list(p), [j]
    return out + ([(A(poly), ids)] if poly is not None else [])


def chisel(parts, wide=.095, high=.055, rim=.30, own=.085, run=.18, face=.55, most=360, cut=CUT):
    """"they look a little too smooth now" (the owner, 30 December, on the first bodies without fur): every flat face of the body is a plate. It stands `high` proud with a slanting edge `wide` round it, the edges
    that look to the light are pale, the others dark; each plate has a light of its own (`own`) and runs from light in front to dark behind (`run`), as the rings of the leopard's tail do. Here the faces are only
    divided, so that the paint lies as on a smooth skin; relief() lifts them after it -> what relief() needs. face = how fine the plates of a head are, most = so many of the largest become plates, the
    small ones stay flat"""
    r, out = np.random.default_rng(12), dict(known={n: len(ps) for n, ps in parts.items()})
    cells = {(n, i): facets(q) for n, ps in parts.items() if not n.endswith("Glow") and (re.fullmatch(cut, n) or face > 0 and re.fullmatch(FACE, n)) for i, q in enumerate(ps) if q.get("skin") and not q.get("smooth")}
    size = lambda p: np.linalg.norm(sum(np.cross(p[k] - p[0], p[k + 1] - p[0]) for k in range(1, len(p) - 1)))      # noqa: E731
    sizes = sorted((size(p) for fs in cells.values() for p, _ in fs), reverse=True)
    least = sizes[most] if len(sizes) > most else 0
    for n, ps in parts.items():
        head = bool(re.fullmatch(FACE, n)) and face > 0
        if n.endswith("Glow") or not head and not re.fullmatch(cut, n):
            continue
        fw, fh, fr = (wide * face, high * face, rim * .62) if head else (wide, high, rim)
        for i, q in enumerate(ps):
            if not q.get("skin") or q.get("smooth"):
                continue
            C, P_, C_, K_, D_ = A(q["C"]), [], [], [], []
            for p, ids in cells[n, i]:
                m = len(p)
                c = np.vstack([C[list(q["F"][ids[0]])], *[C[q["F"][j][-1]][None] for j in ids[1:]]])
                d = sum(np.cross(p[k] - p[0], p[k + 1] - p[0]) for k in range(1, m - 1))
                if np.linalg.norm(d) < 1e-6:
                    continue
                d, e = unit(d), np.roll(p, -1, 0) - p
                L = np.linalg.norm(e, axis=1)
                tone = 1 + own * (2 * r.random() - 1)
                y = p[:, 1] - .5 * p[:, 2]
                k = tone * (1 + run * (.5 - (y - y.min()) / max(np.ptp(y), .2)) * min(1, np.ptp(y) / .5))
                mid = p.mean(0)
                inwards = np.cross(d, e / np.maximum(L, 1e-9)[:, None])
                deep = ((mid - p) * inwards).sum(1).min() if L.min() > 1e-4 else 0
                w = min(fw, .36 * deep)
                if m > 5 or w < .024 or head and deep < .10 or size(p) < least:                        # a cap, a sliver
                    for a, b in zip(range(1, m - 1), range(2, m)):
                        P_.append(p[[0, a, b]])
                        C_.append(c[[0, a, b]])
                        K_.append(k[[0, a, b]])
                        D_.append(np.zeros((3, 3)))
                    continue
                before, after = -np.roll(e, 1, 0) / np.roll(L, 1)[:, None], e / L[:, None]
                half = np.arccos(np.clip((before * after).sum(1), -1, 1)) / 2
                bis = unit(before + after + 1e-9)
                step = np.minimum(w / np.maximum(np.sin(half), .3), .45 * np.linalg.norm(mid - p, axis=1))
                u = p + bis * step[:, None]
                up = d * fh * min(1, w / fw)
                for a, b in zip(range(1, m - 1), range(2, m)):
                    P_.append(u[[0, a, b]])
                    C_.append(c[[0, a, b]])
                    K_.append(k[[0, a, b]])
                    D_.append(np.tile(up, (3, 1)))
                for a in range(m):
                    b = (a + 1) % m
                    g = float(np.clip(-(inwards[a] @ SUN) * 1.1 + .25 * (d @ SUN), -1, 1))
                    g = tone * (1 + fr * (g if g > 0 else 1.25 * g))
                    P_ += [A([p[a], p[b], u[b]]), A([p[a], u[b], u[a]])]
                    C_ += [c[[a, b, b]], c[[a, b, a]]]
                    K_ += [A([g, g, g])] * 2
                    D_ += [A([0 * up, 0 * up, up]), A([0 * up, up, up])]
            if not P_:
                continue
            P, K, D = A(P_), A(K_), A(D_)
            N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
            L = np.linalg.norm(N, axis=1)
            ok = L > 1e-9
            ps[i] = Skin._back(q, P[ok], A(C_)[ok])
            out[n, i] = P[ok], N[ok] / L[ok, None], K[ok], D[ok]
    return out


def plate_under(P, N, S, Ns, K, D, turn=.995, off_=4e-3, near=.03):
    """for each triangle the plate in which its middle lies -> the light and the way out at its corners"""
    off = (S[:, 0] * Ns).sum(1)
    e0, e1 = S[:, 1] - S[:, 0], S[:, 2] - S[:, 0]
    a, b, c = (e0 * e0).sum(1), (e0 * e1).sum(1), (e1 * e1).sum(1)
    det = np.maximum(a * c - b * b, 1e-14)
    F, M = np.ones((len(P), 3)), np.zeros_like(P)
    for j in range(0, len(P), 400):
        p, m = P[j:j + 400], P[j:j + 400].mean(1)
        gap = np.abs(m @ Ns.T - off)
        v = m[:, None] - S[None, :, 0]
        x, z = np.einsum("pse,se->ps", v, e0), np.einsum("pse,se->ps", v, e1)
        s, t = (c * x - b * z) / det, (a * z - b * x) / det
        far = np.maximum(np.maximum(-s, -t), s + t - 1) + 9 * ((N[j:j + 400] @ Ns.T < turn) | (gap > off_)) + gap * (off_ > .01)
        who = far.argmin(1)
        ok = far[np.arange(len(p)), who] < near
        v = p - S[who][:, None, 0]
        x, z = (v * e0[who][:, None]).sum(2), (v * e1[who][:, None]).sum(2)
        s = np.clip((c[who][:, None] * x - b[who][:, None] * z) / det[who][:, None], 0, 1)
        t = np.clip((a[who][:, None] * z - b[who][:, None] * x) / det[who][:, None], 0, 1)
        k, h = K[who], D[who]
        F[j:j + 400] = np.where(ok[:, None], k[:, :1] * (1 - s - t) + k[:, 1:2] * s + k[:, 2:] * t, 1)
        M[j:j + 400] = ok[:, None, None] * (h[:, :1] * (1 - s - t)[:, :, None] + h[:, 1:2] * s[:, :, None] + h[:, 2:] * t[:, :, None])
    return F, M


def relief(parts, cuts):
    """after the paint: each painted triangle finds the plate it lies in and gets its light and its height; what the paint has laid on the skin as a piece of its own rides along"""
    known = cuts.pop("known")
    for n in {n for n, _ in cuts}:
        mine = {i: q for (m, i), q in cuts.items() if m == n}
        if n not in parts or any(i >= len(parts[n]) or not parts[n][i].get("skin") for i in mine):              # the whole part was laid by hand
            continue
        for i, plates in mine.items():
            q = parts[n][i]
            P, C, N = Skin._tri(q)
            F, M = plate_under(P, N, *plates)
            parts[n][i] = Skin._back(q, P + M, C * F[:, :, None])
        whole = [np.concatenate(v) for v in zip(*mine.values())]
        for i in range(known.get(n, 0), len(parts[n])):
            q = parts[n][i]
            if q.get("smooth") or q.get("glow"):
                continue
            P, C, N = Skin._tri(q)
            F, M = plate_under(P, N, *whole, turn=.9, off_=.05, near=.10)
            parts[n][i] = Skin._back(q, P + M, C * F[:, :, None])
        S, Ns, K, D = whole                                 # lines of light that lie on the skin would be buried by the plates: they go up with them, level over the seams
        tall = np.linalg.norm(D, axis=2).max()
        for i, q in enumerate(parts.get(n + "Glow", [])):
            x, at = np.unique(A(q["V"]).round(4), axis=0, return_inverse=True)       # corner by corner, so that nothing tears
            go = np.zeros_like(x)
            for j in range(0, len(x), 400):
                v = x[j:j + 400, None] - S[None, :, 0]
                gap = np.abs(np.einsum("pse,se->ps", v, Ns))
                e0, e1 = S[:, 1] - S[:, 0], S[:, 2] - S[:, 0]
                a, b, c = (e0 * e0).sum(1), (e0 * e1).sum(1), (e1 * e1).sum(1)
                det = np.maximum(a * c - b * b, 1e-14)
                u, w = np.einsum("pse,se->ps", v, e0), np.einsum("pse,se->ps", v, e1)
                k, t = (c * u - b * w) / det, (a * w - b * u) / det
                far = gap + .2 * np.maximum(np.maximum(np.maximum(-k, -t), k + t - 1), 0)
                who = far.argmin(1)
                go[j:j + 400] = Ns[who] * (tall * (far[np.arange(len(who)), who] < .10))[:, None]
            q["V"] = A(q["V"]) + go[at.ravel()]


def lean(s):
    """the painter cuts faces along every border and in between: faces of one plane whose colours run on into each other become one again, with as few triangles as their outline needs"""
    import bmesh
    for n, i, q in s.pieces(".*"):
        if q.get("smooth"):
            continue
        P, C, N = s._tri(q)
        K, at = np.unique(P.reshape(-1, 3).round(4), axis=0, return_inverse=True)
        T = at.reshape(-1, 3)
        ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])
        T, C, N = T[ok], C[ok], N[ok]
        root = list(range(len(T)))

        def find(j):
            while root[j] != j:
                root[j] = root[root[j]]
                j = root[j]
            return j
        edges = {}
        for j, t in enumerate(T.tolist()):
            for k in range(3):
                u, w = t[k], t[(k + 1) % 3]
                e = (u, w, C[j, k], C[j, (k + 1) % 3]) if u < w else (w, u, C[j, (k + 1) % 3], C[j, k])
                edges.setdefault(e[:2], []).append((j, e[2], e[3]))
        for got in edges.values():
            for (j, cu, cw), (j2, du, dw) in zip(got, got[1:]):
                if N[j] @ N[j2] > .99995 and np.abs(cu - du).max() < 2 and np.abs(cw - dw).max() < 2:
                    root[find(j)] = find(j2)
        names = {r: m for m, r in enumerate(sorted({find(j) for j in range(len(T))}))}
        area = [names[find(j)] for j in range(len(T))]
        colour = {(area[j], v): C[j, k] for j, t in enumerate(T.tolist()) for k, v in enumerate(t)}
        bm = bmesh.new()
        tag = bm.verts.layers.int.new("at")
        V_ = [bm.verts.new(v) for v in K]
        for j, v in enumerate(V_):
            v[tag] = j
        rest = []
        for j, t in enumerate(T.tolist()):
            try:
                f = bm.faces.new([V_[v] for v in t])
                f.material_index = area[j]
            except ValueError:                              # two faces on the same corners
                rest.append(j)
        bm.normal_update()
        bmesh.ops.dissolve_limit(bm, angle_limit=.012, use_dissolve_boundaries=False, verts=bm.verts, edges=bm.edges, delimit={"MATERIAL"})
        bmesh.ops.triangulate(bm, faces=bm.faces)
        new = [(f.material_index, [v[tag] for v in f.verts]) for f in bm.faces]
        bm.free()
        Q = [K[t] for _, t in new] + [K[T[j]] for j in rest]
        D = [[colour[m, v] for v in t] for m, t in new] + [C[j] for j in rest]
        if len(Q) < len(P):
            s.parts[n][i] = s._back(q, A(Q), A(D))


def finish(pid, parts, recipe, new=None, carved=()):
    """the last word on the finished creature, before it is written. new = what _finish.py is told of the things that hover, carved = the parts of its carved twin"""
    keep = of(pid, "KEEP") or ()
    for n in [n for n in parts if re.sub("Glow$", "", n) in GONE and re.sub("Glow$", "", n) not in keep]:
        if n in carved:                                     # its twin has the part: a crumb of it stays inside the body
            v = parts["Body"][0]["V"]
            c = (v.min(0) + v.max(0)) / 2
            parts[n] = [dict(V=A([c + A(q) * .02 for q in ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))]), F=[(0, 1, 2), (0, 3, 1), (0, 2, 3), (1, 3, 2)], C=np.full((4, 3), 90.0), U=np.zeros((4, 2)), smooth=False)]
        else:
            del parts[n]
        if new and n in new and n not in carved:
            del new[n]
    o = of(pid)
    cuts = chisel(parts, **(o.get("cut") or {})) if o is not None and o.get("chisel", 1) else None
    f = of(pid, "PAINT")
    if f:
        f(Skin(parts, recipe))
    if cuts:
        relief(parts, cuts)
    if o is not None:
        lean(Skin(parts, recipe))
    return parts
