"""_bare_scales: dragons, lizards, snakes and dinosaurs after the owner's grades of 30 December (see _bare.py). Their scales are painted now, in rows like roof tiles, rhombs or frost; what was laid on
them in leaves looked like fur. Helpers of this file: Coil (where a place lies on a snake: how far along, how far round), crumb, fin (a crest whose colour runs along the back)"""
import math
import re
import sys

import numpy as np

import _bare as B
import _fix_scales as X
import _hover
import _voxel as V
from _bare import mix, teeth, unit

A = np.array
BARE, PAINT, HAIR, ALL = {}, {}, {}, {}


# ------------------------------------------------------------------------------------------------ helpers

class Coil:
    """a body along a line: at a place q how far along it lies (t = 0 .. 1), how many half widths from the beginning (u: scales get smaller with the body), how many degrees from the back (g, right or left alike),
    and how wide the body is there (w)"""

    def __init__(self, line, ups, wide, m=4):
        n = len(line)
        c = V.curve(np.c_[A(line, float), A(ups, float), A(wide, float)], (n - 1) * m + 1)
        self.p, self.w = c[:, :3], c[:, 6]
        self.d = unit(np.gradient(self.p, axis=0))
        self.up = unit(c[:, 3:6] - self.d * (c[:, 3:6] * self.d).sum(1, keepdims=True))
        step = np.linalg.norm(np.diff(self.p, axis=0), axis=1)
        self.u = np.r_[0, np.cumsum(step / ((self.w[1:] + self.w[:-1]) / 2))]

    def __call__(self, q):
        out, m = [], len(self.p) - 1
        for a in range(0, len(q), 20000):
            v = q[a:a + 20000]
            i = np.clip((((v[:, None] - self.p[None]) ** 2).sum(2) / self.w ** 2).argmin(1), 0, m)
            on = ((v - self.p[i]) * self.d[i]).sum(1)       # it lies between two places of the line: the frame there is a mixture of both
            j = np.clip(i + np.where(on > 0, 1, -1), 0, m)
            k = np.clip(np.abs(on) / np.maximum(np.linalg.norm(self.p[j] - self.p[i], axis=1), 1e-9), 0, 1)
            at = lambda x: x[i] * (1 - k if x.ndim == 1 else (1 - k)[:, None]) + x[j] * (k if x.ndim == 1 else k[:, None])      # noqa: E731, B023
            r, d, up = v - at(self.p), unit(at(self.d)), at(self.up)
            up = unit(up - d * (up * d).sum(1, keepdims=True))
            self.r = np.r_[self.r, np.linalg.norm(r - d * (r * d).sum(1, keepdims=True), axis=1)] if a else np.linalg.norm(r - d * (r * d).sum(1, keepdims=True), axis=1)
            out.append(np.stack([(i + np.sign(j - i) * k) / m, at(self.u), np.degrees(np.abs(np.arctan2((r * np.cross(d, up)).sum(1), (r * up).sum(1)))), at(self.w)], 1))
        return np.concatenate(out).T

    def hull(self, q, k=1.25):
        """a field: the body itself, not what stands off it (fins, limbs)"""
        w = self(q)[3]
        return k * w - self.r

    def scales(self, edge, step, deep, phase=0.0, round_=2.2):
        """a field: the back as far down as `edge` degrees, its border one row of scales: each `step` half widths long, hanging `deep` half widths down"""
        def f(q):
            t, u, g, w = self(q)
            x = np.abs(((u / step + phase) % 1) * 2 - 1)
            return (math.radians(edge) + deep * (1 - x ** round_) - np.radians(g)) * w
        return f


def spine(line, wide):
    """the Coil of an animal whose middle line lies in its plane of symmetry, from the head to the tail"""
    d = np.gradient(A(line, float), axis=0)
    return Coil(line, np.cross((1.0, 0, 0), unit(d)), wide)


def frost(C, edge, step, long, lens=(1.0, .55, .82, .42, .92, .62, .74)):
    """a field: the back as far as `edge` degrees, from its border hang points of ice, no two neighbours alike"""
    def f(q):
        t, u, g, w = C(q)
        i = np.floor(u / step).astype(int)
        x = np.abs((u / step - i) * 2 - 1)
        return (math.radians(edge) + long * A(lens)[i % len(lens)] * (1 - x) ** 1.15 - np.radians(g)) * w
    return f


def tooth(C, edge, step, deep, lean=.5, phase=0.0):
    """a field: the back as far as `edge` degrees, its border in points"""
    def f(q):
        t, u, g, w = C(q)
        return (math.radians(edge) + teeth(u, step, deep, lean, phase) - np.radians(g)) * w
    return f


def drips(C, edge, step, lens, wide=.30):
    """a field: the back as far as `edge` degrees; from it run drops of sap of different length (lens, in half widths), each with a round end"""
    def f(q):
        t, u, g, w = C(q)
        i = np.floor(u / step).astype(int)
        x, down = (u / step - i - .5) * step, np.radians(g) - math.radians(edge)
        L = A(lens)[i % len(lens)]
        r = wide * np.interp(down / np.maximum(L, .1), (0, .25, .75, 1), (1.25, .72, .80, 1.05))
        return np.maximum(-down, np.where(down < L, r - np.abs(x), r - np.hypot(x, down - L))) * w
    return f


def patches(C, places, wob=.10):
    """a field: flat stains with a soft uneven edge, places = [(u, g, half length, half height in half widths)]"""
    def f(q):
        t, u, g, w = C(q)
        best = np.full(len(q), -9.0)
        for n, (a, b, l, h) in enumerate(places):
            x, y = (u - a) / l, np.radians(g - b) / h
            k = np.arctan2(y, x)
            best = np.maximum(best, (1 + wob * np.sin(3 * k + n) + wob * .6 * np.sin(5 * k + 2 * n) - np.hypot(x, y)) * min(l, h))
        return best * w
    return f


def flame(at, up, back, high, wide, thick, tones, bend=.42):
    """one tongue of fire in one closed piece: it leans forward a little at its foot and bends back to its point, a ridge on both sides. wide = half of it along `back`, thick = half of it across"""
    at, u = A(at, float), unit(A(up, float))
    d = unit(A(back, float) - u * (A(back, float) @ u))
    x, t = np.cross(u, d), A((-.12, .10, .30, .52, .76, 1.0))
    c = at + u * high * t[:, None] + d * high * (bend * np.abs(t) ** 2.1 - .10 * np.sin(np.pi * np.clip(t, 0, 1)))[:, None]
    w, k = wide * A((.90, 1.05, .98, .72, .38, .02)), thick * A((1.0, 1.0, .88, .66, .38, .04))
    e = unit(np.gradient(c, axis=0))
    s = np.cross(x, e)
    s = s * np.sign((s * d).sum(1, keepdims=True))
    rings = [[c[i] + s[i] * w[i] * a + x * k[i] * b for a, b in ((-1, 0), (-.42, 1), (.42, 1), (1, 0), (.42, -1), (-.42, -1))] for i in range(6)]
    return B.loft(rings, ramp(np.linspace(0, 1, len(tones)), tones)(np.clip(t, 0, 1)))


def hand(clay, part, x, y, way, size, tones, nails, toes=(-62, -31, 0, 31, 62), web=None):
    """the flat hand of a gecko or a newt, made as the feet of _bare.py are: a palm, toes that swell to a pad, on each a claw in its bed"""
    s, up, X_ = -1 if part.endswith("R") else 1, A((0, 0, 1.0)), A((1.0, 0, 0))
    skin, pad, tone = B.tone_of(tones[0]), B.tone_of(tones[1]), B.tone_of(nails)
    o = A((x, y, 0.0))
    out = [B.loft([B.section(o + (0, dy * size, 0), X_, up, .36 * size * k, 0, z * size, .42, .1) for dy, k, z in ((.42, .56, .30), (.20, .90, .46), (-.06, 1.04, .42), (-.26, .84, .30))], [skin * k for k in (.86, .96, 1.0, .94)])]
    for i, a in enumerate(toes):
        g = math.radians(a + way * s)
        d, side = A((math.sin(g), -math.cos(g), 0)), A((math.cos(g), math.sin(g), 0))
        L = size * (1.02 - .05 * abs(i - (len(toes) - 1) / 2))
        rows = ((.12, .135, .32, 0), (.36, .13, .30, 0), (.56, .115, .22, .3), (.72, .19, .25, .8), (.90, .20, .21, 1), (1.04, .13, .13, 1))
        out.append(B.loft([B.section(o + d * L * t, side, up, w * size, 0, h * size, .44, .12) for t, w, h, _ in rows], [mix(skin, pad, m) for *_, m in rows]))
        r = o + d * L * .98 + up * .11 * size
        out += B.claw([r, r + d * .13 * size + up * .06 * size, r + d * .27 * size + up * .01, A((*(o + d * L * .98 + d * .37 * size)[:2], .012))], .075 * size, tone, pad)
    B.put(clay, part, out)


def webbed(clay, part, x, y, w, l, h, tones, nails, web=None, toes=3, spread=27, turn=0, claws=1.0):
    """the long foot of the toad: toes that swell to a round end, a claw in its bed on each, skin between them"""
    skin, tone, up = B.tone_of(tones[1]), B.tone_of(nails), A((0, 0, 1.0))
    R = V.turn(z=math.radians(turn))
    X_, o = R @ A((1.0, 0, 0)), A((x, y, 0.0))
    at = lambda dy: o + R @ A((0, dy * l, 0))                                                                  # noqa: E731
    out = [B.loft([B.section(at(dy), X_, up, w * k, 0, h * z, .42, .1) for dy, k, z in ((.52, .19, .60), (.34, .28, .96), (.06, .36, 1.08), (-.16, .37, .82))], [skin * k for k in (.84, .94, 1.0, .96)])]
    ends = []
    for i in range(toes):
        t = i - (toes - 1) / 2
        g = math.radians(spread * t + turn)
        d, side = A((math.sin(g), -math.cos(g), 0)), A((math.cos(g), math.sin(g), 0))
        q = o + R @ A((t * w * .29, -.04 * l, 0))
        rows = ((-.08, .11, .92), (.14, .13, .98), (.32, .115, .72), (.44, .165, .78), (.53, .15, .60), (.57, .10, .40))
        out.append(B.loft([B.section(q + d * l * s_, side, up, w * k, 0, h * z, .44, .12) for s_, k, z in rows], [skin * k for k in (.92, 1.0, .96, 1.06, 1.04, .96)]))
        r = q + d * l * .52 + up * h * .40
        out += B.claw([r, r + d * l * .10 + up * h * .14, r + d * l * .20 + up * h * .02, A((*(r + d * l * .27)[:2], .012))], w * .088, tone, skin)
        ends.append((q, d))
    for (a, d0), (z, d1) in zip(ends, ends[1:]) if web else ():
        tri = lambda e: A([(a + z) / 2, a + d0 * l * .40, (a + z) / 2 + (d0 + d1) * l * .16, z + d1 * l * .40]) + up * e      # noqa: E731, B023
        out.append(B.loft([tri(.02), tri(h * .30)], [skin * .62, skin * .74]))
    B.put(clay, part, out)


def dark_feet(k=1.35):
    """_bare.py lights the toes of a dark foot with a brown or blue tint: here they keep the colour of the leg and only get lighter"""
    was = B.paw_pieces

    def pieces(x, y, xs, w, sole, nails, *a, **kw):
        skin = B.tone_of(sole)
        up = max(1.0, 84 / (skin @ (.3, .59, .11)))
        out = was(x, y, xs, w, tuple(skin * up), nails, *a, **kw)
        for q in out:
            if max(len(f) for f in q["F"]) == 8:            # a toe or the foot, no claw
                q["C"] = q["C"] / up * k
        return out
    B.paw_pieces = pieces


def feet_of_mine():
    """the hands of the newt and the gecko and the toes of the tyrant came from kits that _bare.py does not know"""
    pid = (getattr(recipe(), "ARGS", None) or [""])[0]
    if pid in ("NeonAxolotl", "SapdropGecko"):
        import _scaled
        _scaled.hand = hand
    if pid == "GumdropFrog":
        import _hoofs
        _hoofs.webfoot = webbed
    if pid == "CinderSalamander":
        dark_feet()
    if pid == "PlasmaRex":
        import _heavy
        _heavy.toes = lambda clay, part, x, y, angles, long, w, high, skin, nails, hook=1.0, **k: B.put(clay, part, B.bird_foot((x, y, 0), np.eye(3), skin, nails, long * .92, w * .92, high * .80, angles, 1.25))


def crumb(at, tone=(90, 90, 90), r=.02):
    """a part of the carved twin that is no longer wanted: every part needs a surface, so a crumb lies inside the body (as finish() of _bare.py does it)"""
    return [dict(V=A(at, float) + A(((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)), float) * r, F=[(0, 1, 2), (0, 3, 1), (0, 2, 3), (1, 3, 2)], C=np.full((4, 3), 1.0) * A(tone), U=np.zeros((4, 2)), smooth=False)]


def fin(line, ups, high, colour, **k):
    """crest() of _bare.py with a colour of its own at every place: colour(q) -> (n, 3)"""
    q = B.crest(line, ups, high, ((100, 100, 100),) * 2, **k)
    return {**q, "C": np.clip(q["C"] / 100 * colour(q["V"]), 0, 255)}


def ramp(at, tones):
    """a run of colour over a number: f(x) -> colours"""
    t = A(tones, float)
    return lambda x: np.stack([np.interp(x, at, c) for c in t.T], -1)


def recipe():
    return sys.modules["__main__"]


feet_of_mine()


# ------------------------------------------------------------------------------------------------ KaleidoChameleon: "Too much going on"
# one idea: its colour changes from the nose to the tip of the tail, and in the panes of its sail once more

_hover.ALL.pop("KaleidoChameleon", None)                    # its rosettes are gone
BARE["KaleidoChameleon"] = dict(eye=.95)
HUES = ramp((-3.2, -1.3, .1, 1.3, 2.5), [(150, 236, 52), (44, 206, 84), (16, 194, 186), (30, 128, 244), (96, 66, 232)])


def kaleido_things(a):
    X.KaleidoChameleon(a)


ALL["KaleidoChameleon"] = kaleido_things


def kaleido_parts(done):
    gone = {n: crumb((0, 0, 3.2)) for n in done if n.startswith("Tiles")}
    ring = {}                                               # the ring round the eye is a turret of turquoise again
    for n in ("EyeLFace", "EyeRFace"):
        c = [A(q["C"]) @ (.3, .59, .11) for q in done[n]]
        ring[n] = [{**q, "C": np.where((k > 60)[:, None], A((78, 236, 200)), np.where((k > 36)[:, None], A((22, 150, 140)), q["C"]))} for q, k in zip(done[n], c)]
    return {**gone, **ring, "BodyGlow": crumb((0, 0, 3.2), (255, 236, 96)), "HeadGlow": crumb((0, -2.2, 4.0), (255, 236, 96))}


HAIR["KaleidoChameleon"] = kaleido_parts


def kaleido(s):
    R = s.o
    green = lambda c: (c[:, 1] > c[:, 0] * 1.05) & (c.max(1) > 70)                                              # noqa: E731
    skin = "Body|Leg..|Shin.."
    s.ground(skin, lambda q, d: HUES(q[:, 1]), size=.5)
    belly = lambda q: np.interp(q[:, 1], (-2.4, -1.4, 0, 1.6, 2.4), (3.05, 2.72, 2.62, 2.50, 2.3)) - q[:, 2]    # noqa: E731
    s.mark("Body", belly, (255, 240, 186), near=.4)
    bars = [([(y, z), (y + .12, z - .75), (y + .02, z - 1.35)], .19) for y, z in ((-1.15, 4.25), (-.45, 4.5), (.25, 4.5), (.95, 4.15))]
    s.mark("Body", s.strokes(bars), lambda q: HUES(q[:, 1] + .9) * .62)
    # the sail: from pane to pane the colour runs ahead of the body's, paler to the edge; its rays are dark
    foot, tip = A(R.FEET, float)[:, 1:], A(R.TIPS, float)[:, 1:]

    def sail(q):
        """how far up in the sail (0 .. 1), how far from the nearest ray"""
        p, high, far = q[:, 1:], np.zeros(len(q)), np.full(len(q), 9.0)
        for a, z in zip(foot, tip):
            m = (a + z) / 2 + (.10, 0)
            for i, (o, d) in enumerate(((a, m - a), (m, z - m))):
                t = np.clip((p - o) @ d / (d @ d), 0, 1.1)
                f = np.linalg.norm(p - o - t[:, None] * d, axis=1)
                high, far = np.where(f < far, (i + t) / 2, high), np.minimum(f, far)
        return high, far
    over = lambda q: np.minimum(q[:, 2] - np.interp(q[:, 1], (-1.3, -.88, -.4, .18, .8, 1.38, 1.9, 2.4), (4.4, 4.36, 4.62, 4.62, 4.34, 3.90, 3.42, 2.9)), .24 - np.abs(q[:, 0]))      # noqa: E731
    s.mark("Body", over, lambda q: mix(HUES(q[:, 1] * 1.1 + .5), (214, 255, 250), np.clip(sail(q)[0] - .25, 0, 1)[:, None] * .75), near=.5)
    s.mark("Body", lambda q: np.minimum(over(q), .17 * (1 - .8 * sail(q)[0]) + .02 - sail(q)[1]), lambda q: HUES(q[:, 1] + 1.4) * .55, near=.3)
    C = Coil(R.TAIL, [(1.0, 0, 0)] * len(R.TAIL), R.THICK, 3)
    end = ramp((0, .35, 1), [(58, 96, 242), (104, 66, 234), (226, 62, 222)])
    s.ground("Tail", lambda q, d: end(C(q)[0]), size=.6)
    s.mark("Tail", lambda q: (lambda t, u, g, w: np.minimum(.62 - np.abs((u + .3) % 2.6 - 1.3), u - 2.0) * w)(*C(q)), lambda q: end(C(q)[0]) * .62, near=.4)       # the bars of the body go on as rings
    up = lambda q: q[:, 2] + .35 * q[:, 1]                                                                       # noqa: E731
    s.ground("Head|Jaw", lambda q, d: HUES(q[:, 1] - .3 + 1.9 * np.clip(up(q) - 3.7, 0, 1.2)), size=.5, only=green)


PAINT["KaleidoChameleon"] = kaleido


# ------------------------------------------------------------------------------------------------ AuroraWyrm: "fur"
# an eastern dragon: clean rings, scales painted in rows, and instead of the mane one fin along its whole back in the colours of the lights

BARE["AuroraWyrm"] = dict(cubes=dict(keep="Body|Coil|Tail"))            # a serpent coils in one smooth tube, only its head and neck are blocks
LIGHTS = ramp((0, .16, .34, .55, .78, 1), [(96, 255, 150), (40, 240, 214), (56, 160, 255), (120, 92, 255), (214, 70, 246), (255, 110, 210)])


def aurora_things(a):
    R, h = recipe(), a.b.head
    st, sg = a.pieces("Stars"), []
    X.clear(a, "Stars")
    for _, mid, *_ in st:
        sg += X.star(mid, (mid[0], mid[1], 0), .42, (236, 250, 255))
    a.into("Stars", sg)
    for tag, sd in (("L", 1), ("R", -1)):
        X.clear(a, "Whisker" + tag)
        path = [h.at((x * sd, y, z)) for x, y, z in ((.22, -1.66, .06), (.60, -1.94, .0), (1.02, -1.46, -.40), (1.36, -.66, -.66), (1.95, .20, -.42), (2.62, .92, .10))]
        a.into("Whisker" + tag, X.tris(V.tube(path, [.085, .10, .09, .075, .05, .012], [LIGHTS(q) * .95 for q in (.02, .10, .24, .45, .70, .9)], n=5, m=16)))


ALL["AuroraWyrm"] = aurora_things


def aurora_coil(R):
    k = range(60, -1, -1)
    return Coil([R.LINE[i] for i in k], [R.UP[i] for i in k], [R.WIDE[i] for i in k])


def aurora_fin(done):
    R = recipe()
    out, C = {n: crumb(R.LINE[34]) for n in done if n.startswith("Fin")}, aurora_coil(R)       # the two small fins had stuck in the coil
    for part, i, j in (("Mane", 60, 45), ("Mane2", 46, 32), ("Body", 33, 18), ("Tail", 19, 8), ("Tail2", 9, 1)):
        k = list(range(i, j - 1, -1))
        high = [np.interp(n, (0, 8, 32, 45, 56, 60), (.35, .62, 1.10, 1.45, 1.55, 1.2)) for n in k]
        ln = sum(np.linalg.norm(R.LINE[a] - R.LINE[b]) for a, b in zip(k, k[1:]))
        ln = sum(np.linalg.norm(R.LINE[a] - R.LINE[b]) for a, b in zip(k, k[1:]))
        q = fin([R.LINE[n] + A(R.UP[n]) * R.WIDE[n] * .80 for n in k], [R.UP[n] for n in k], [h + R.WIDE[n] * .2 for h, n in zip(high, k)], lambda v: LIGHTS(C(v)[0]), thick=.15, step=float(np.interp(i, (9, 60), (.75, 1.25))), deep=.42)
        q["skin"] = False                                   # its colours are finished: the painter leaves it alone
        out[part] = [q] if part.startswith("Mane") else done[part] + [q]
    return out


HAIR["AuroraWyrm"] = aurora_fin


def aurora(s):
    C = aurora_coil(s.o)
    body = "Neck|Chest|Body|Tail|Tail2"
    run = ramp((0, .25, .5, .75, 1), [(112, 214, 250), (60, 172, 244), (36, 128, 236), (52, 88, 226), (112, 66, 226)])
    ice = lambda c: c[:, 2] > 60                                                                               # noqa: E731
    s.ground(body, lambda q, d: run(C(q)[0]), size=1.0, only=ice)
    s.mark(body, lambda q: (np.radians(C(q)[2]) - math.radians(112)) * C(q)[3], (222, 248, 255), near=.4, only=ice)
    s.mark(body, lambda q: (lambda t, u, g, w: np.minimum(np.radians(g - 114), .09 - np.abs((u / 1.25) % 1 - .5) * 1.25) * w)(*C(q)), (124, 196, 244), near=.5, only=ice)       # plates of the belly
    F = s.o.K.turn((s.o.TILT, 0, 0))
    low = lambda q: (q - A(s.o.P)) @ F / s.o.HEAD_K                                                              # noqa: E731
    pale = lambda c: (c[:, 2] > 150) & (c[:, 1] > 130) & (c[:, 0] > 70)                                         # noqa: E731
    s.mark("Head|Jaw", lambda q: .66 - low(q)[:, 2], lambda q: ramp((-1.7, -.9, -.1, .6), [(222, 248, 255), (156, 230, 252), (78, 184, 246), (40, 138, 234)])(low(q)[:, 1] + .35 * low(q)[:, 2]), near=1.2, only=pale)      # not its antlers
    for edge, ph, k in ((74, .5, (.80, .84, .96)), (47, 0, (.58, .66, .88)), (20, .5, (.36, .44, .76))):        # three rows of scales like roof tiles, darker to the back
        s.mark(body, C.scales(edge, 1.10, .46, ph), lambda q, k=k: run(C(q)[0]) * k, near=.40, only=ice)


PAINT["AuroraWyrm"] = aurora


# ------------------------------------------------------------------------------------------------ CrownQuetzal: feathers on wings, crest and the end of the tail only

BARE["CrownQuetzal"] = {}


def quetzal_things(a):
    X.noses(a), X.fangs(a)
    X.belt(a, "Tail2", ("Tail", "Tail2", "Tail3"), throat=True)


ALL["CrownQuetzal"] = quetzal_things
HAIR["CrownQuetzal"] = lambda done: {"Feathers": crumb((0, 1.0, 6.4))}


def quetzal(s):
    R = s.o
    C = Coil(R.LINE, R.BACK, R.FAT)
    body = "Neck|Body|Tail|Tail2|Tail3|Tail4"
    green = lambda c: c[:, 1] > c[:, 0] * 1.3                                                                   # noqa: E731
    run = ramp((0, .5, 1), [(30, 206, 122), (14, 172, 112), (10, 120, 112)])
    s.ground(body, lambda q, d: run(C(q)[0]), size=1.0, only=green)

    def rhombs(k, step=1.9):
        def f(q):
            t, u, g, w = C(q)
            x = np.abs(((u / step) % 1) * 2 - 1)
            return (k - x - np.radians(g) / 1.20) * w * .6
        return f
    ok = lambda c: c[:, 1] > c[:, 0] * .9                                                                       # noqa: E731
    s.mark(body, rhombs(1.04), (160, 248, 140), near=.3, only=green)
    s.mark(body, rhombs(.86), lambda q: run(C(q)[0]) * .42, near=.3, only=ok)
    s.mark(body, rhombs(.42), (255, 190, 50), near=.3, only=ok)


PAINT["CrownQuetzal"] = quetzal


# ------------------------------------------------------------------------------------------------ SpectrumGlider: "Wings could look better"
# its wings are built like its crown now: rays, clean skins, the three lights side by side along their edge (the recipe); the skins run from night to rose without a step

BARE["SpectrumGlider"] = dict(eye=1.1)


def glider_things(a):
    X.noses(a), X.lean(a, .8)


ALL["SpectrumGlider"] = glider_things


def glider(s):
    R = s.o
    F_ = R.FRONT
    front = B.along(F_)
    night, violet, hot, rose, pale = (44, 20, 150), (104, 52, 236), (206, 40, 214), (255, 74, 190), (255, 178, 226)
    run = ramp((0, .30, .58, .82, 1), [night, violet, hot, rose, pale])
    long = lambda q: np.interp(front(q)[0], (0, .25, .5, .75, 1), (3.9, 4.6, 4.7, 3.4, 1.4))                     # noqa: E731
    skin = lambda c: (c[:, 0] > 95) | (c[:, 2] > 190)                                                          # noqa: E731
    for n in ("WingL", "WingR"):
        side = 1 if n[-1] == "L" else -1
        s.ground(n, lambda q, d, side=side: run(np.clip(front(q * (side, 1, 1))[1] / long(q * (side, 1, 1)), 0, 1)), size=.8, only=skin)


    C = spine([*A(R.NECK, float)[::-1], *[(0, y, z) for y, z, *_ in R.TRUNK[1:]]], [*R.THICK[::-1], *[q[2] for q in R.TRUNK[1:]]])
    hide = lambda c: (c[:, 2] > 120) & (c[:, 0] < 150) & (c[:, 1] < 118)                                        # noqa: E731
    s.ground("Neck|Body", lambda q, d: mix((132, 84, 250), (92, 44, 226), np.clip(C(q)[2] / 90, 0, 1)[:, None]), size=.9, only=hide)
    s.mark("Neck|Body", tooth(C, 38, .95, .62, .5), night, near=.35, only=hide)                                 # the back in long points of night
    s.mark("Neck|Body", tooth(C, 8, .95, .50, .5), (206, 40, 214), near=.35, only=lambda c: (c[:, 2] > 60) & (c[:, 0] < 150) & (c[:, 1] < 118))


PAINT["SpectrumGlider"] = glider


# ------------------------------------------------------------------------------------------------ FrozenHydra: heads and necks were blocks, the scales looked like leaves
# clean cut heads and necks; frost lies on every ridge, points of ice hang from it over midnight blue

BARE["FrozenHydra"] = dict(eye=1.10)


class Place:
    """the frame of a head that was built round the middle and then set on its neck"""

    def __init__(self, f, R, at):
        self.o, self.R, self.k = A(R) @ A(f.o) + A(at), A(R) @ A(f.R), f.k


def hydra_things(a):
    a.spear("Body", (.4, 0, 3.9), (1.8, .8, 6))
    X.gone(a, "Spear")
    X.noses(a, {"Head" + t: q[3] @ q[1].R for t, q in a.b.heads_.items()})
    for t, q in a.b.heads_.items():
        X.lean(a, .75, root="Head" + t, frame=Place(q[1], q[3], q[4]))


ALL["FrozenHydra"] = hydra_things


def hydra(s):
    R = s.o
    ice, blue, deep, night = (232, 250, 255), (36, 112, 242), (18, 70, 214), (12, 40, 158)
    hide = lambda c: (c[:, 2] > c[:, 0] * 1.75) & (c[:, 1] < 175)                                              # noqa: E731
    body = spine([(0, y, z) for _, y, z in R.BACK[::-1]] + [tuple(q) for q in R.TAIL[1:]], [q[1] for q in R.ROUND[::-1]] + list(R.THICK[1:]))
    s.ground("Body|Tail|Tail2|Leg..|Shin..", lambda q, d: mix(night, blue, np.clip((q[:, 2] - .6) / 2.8, 0, 1)[:, None]), size=.9, only=hide)
    s.mark("Body|Tail|Tail2", frost(body, 34, .62, .85), lambda q: mix((120, 206, 255), ice, np.clip(1.2 - body(q)[2] / 60, 0, 1)[:, None]), near=.35, only=hide)
    s.mark("Body", lambda q: 2.55 - q[:, 2], deep, near=.6, only=lambda c: c[:, 1] > 150)                        # the end of the pale breast looked out below
    for n, (line, r0, r1) in R.NECKS.items():
        c = V.curve(A(line, float), 25)[::-1]
        d = unit(np.gradient(c, axis=0))
        up = np.cross(np.cross(d, (0, .75, .66)), d)
        up = unit(up * np.sign((up * A((0, .75, .66))).sum(1, keepdims=True)))
        C = Coil(c, up, np.linspace(r1, r0, 25), 2)
        s.ground(n, lambda q, d, C=C: mix((64, 156, 255), deep, C(q)[0][:, None]), size=.9, only=hide)
        s.mark(n, frost(C, 40, .66, 1.0), lambda q, C=C: mix((120, 206, 255), ice, np.clip(1.2 - C(q)[2] / 60, 0, 1)[:, None]), near=.35, only=hide)


PAINT["FrozenHydra"] = hydra


# ------------------------------------------------------------------------------------------------ PlasmaRex: "The fire looks off"
# one wall of flames from the skull to the end of the tail, every tongue with a red edge and a burning core; the fire in its mouth is made the same way

FIRE = ((255, 176, 40), (255, 120, 26), (240, 58, 24), (168, 14, 34))


def rex_things(a):
    X.noses(a), X.fangs(a, back=.10)
    X.belt(a, "Neck", ("Neck",), proud=.13, tall=.75, throat=True)
    X.lip(a)


ALL["PlasmaRex"] = rex_things


def rex_ridge(R):
    """its ridge from the skull to the end of the tail: middle line, half height above it, whose part"""
    N, T, K_, t = A(R.NECK, float), A(R.TAIL, float), A(R.BACK, float), R.THICK
    line = [*N[:0:-1], *[q for q in K_[::-1] if q[1] > -1.45], *T[2:]]
    high = [*t[:0:-1], *[r[1] for q, r in zip(K_[::-1], R.ROUND[::-1]) if q[1] > -1.45], *list(R.THIN)[2:]]
    return A(line), A(high)


def rex_fire(done):
    R = recipe()
    line, high = rex_ridge(R)
    C = spine(line, high)
    s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C.p, axis=0), axis=1))]
    out = {n + "Sail" + g: [] for n in ("Neck", "Body", "Tail", "Tail2") for g in ("", "Glow")}
    at, i = .25, 0
    while at < s_[-1] - .25:
        k = int(np.argmin(np.abs(s_ - at)))
        share = at / s_[-1]
        h = float(np.interp(share, (0, .16, .30, .46, .62, .85, 1), (1.1, 1.85, 2.45, 1.95, 1.50, 1.10, .90))) * (1.0, .64)[i % 2]
        w = .35 * h ** .5 + .05
        p, u, d = C.p[k] + C.up[k] * C.w[k] * .86, C.up[k], C.d[k]
        y = p[1]
        part = "Neck" if y < -1.70 else "Body" if y < 1.95 else "Tail" if y < R.TAIL[6][1] else "Tail2"
        flat = .15 if i % 2 else .125                       # neighbours that cover each other must not share a plane
        out[part + "Sail"].append(flame(p, u, d, h + .12, w, flat, FIRE))
        out[part + "SailGlow"].append(flame(p + d * .02, u, d, h * .72, w * .52, flat + .055, ((255, 240, 120),) * 2))
        at += (w * 1.18 if i % 2 else w * 1.02)
        i += 1
    e, way = A(R.TAIL[-1], float), unit(A(R.TAIL[-1], float) - A(R.TAIL[-2], float))
    up = np.cross((1.0, 0, 0), way)
    for v, b, h in ((way, up, 1.65), (way + up * .75, -way, 1.0), (way - up * .75, -way, .9)):      # the end of the tail burns
        out["Tail2Sail"].append(flame(e - way * .1, v, b, h, .30 * h ** .5, .17, FIRE, .22))
        out["Tail2SailGlow"].append(flame(e - way * .1, v, b, h * .62, .17 * h ** .5, .22, ((255, 240, 120),) * 2, .22))
    k, F, J = R.HEAD_K, R.K.turn((R.TILT, 0, 0)), R.K.turn((R.TILT + R.GAPE, 0, 0))
    hinge = A(R.P, float) + F @ A(R.HINGE, float) * k
    on = lambda *p: hinge + J @ (A(p, float) - A(R.HINGE, float)) * k                                            # noqa: E731      a place in its jaw
    up, front = R.K.turn((R.TILT + R.GAPE * .45, 0, 0)) @ A((0, 0, 1.0)), J @ A((0, -1.0, 0))
    fire = []                                               # the fire burns on its tongue: tongues of flame that lean out between the teeth, with an orange edge and a yellow heart
    heart = []
    for i, (y, h, w) in enumerate(((-.56, .80, .36), (-.88, 1.10, .38), (-1.18, 1.25, .34))):
        fire.append(flame(on(0, y, -.17), up, front, h - .08, w, .18 - .02 * i, ((255, 200, 60), (255, 160, 34), (255, 100, 20)), .40))
        heart.append(flame(on(0, y, -.13), up, front, h * .70, w * .66, .27 - .03 * i, ((255, 240, 120),) * 2, .40))
    out["JawGlow"] = done["JawGlow"] + heart
    out["JawFace"] = done["JawFace"] + fire
    out["Plasma"] = [V.ball(on(0, -.40, -.16), .24, (255, 240, 120), n=8, m=5)]
    return out


HAIR["PlasmaRex"] = rex_fire


def rex(s):
    C = spine(*rex_ridge(s.o))
    red = lambda c: (c[:, 0] > 60) & (c[:, 1] < c[:, 0] * .42)                                                   # noqa: E731
    s.mark("Neck|Body", tooth(C, 44, .52, .46, .3), lambda q: mix((96, 8, 34), (150, 16, 34), np.clip(C(q)[2] / 60, 0, 1)[:, None]), near=.3, only=red)


PAINT["PlasmaRex"] = rex


# ------------------------------------------------------------------------------------------------ NeonAxolotl: gills in clean fins, calm neon

BARE["NeonAxolotl"] = dict(eye=1.05, mound=.6)


def axolotl_things(a):
    a.drop("Neck", (.6, -2.6, 1.0), (1.6, -1.6, 2.95))
    X.noses(a), X.lean(a, .5)


ALL["NeonAxolotl"] = axolotl_things


def axolotl_gills(done):
    out = []
    for c, way, size in recipe().LINES:
        c = V.curve(A(c), 13)
        stem = lambda v, c=c: np.sqrt(((v[:, None] - c[None]) ** 2).sum(2)).min(1)                                # noqa: E731
        for sd in (1, -1):
            high = A((.10, .34, .52, .62, .60, .46, .16)) * 1.28 * size + .16
            out.append(fin(c[2:], way * sd, high, lambda v, st=stem, size=size: ramp((.15, .45, .80), [(92, 26, 170), (240, 44, 190), (255, 176, 232)])(st(v) / size), thick=.085, step=.42 * size, deep=.38, lean=.72))
    out = [dict(q, skin=False) for q in out]
    keep = lambda n: done[n]                                                                                    # noqa: E731
    return {"EarL": keep("EarL") + out, "EarR": keep("EarR") + [B.flip(q) for q in out]}


HAIR["NeonAxolotl"] = axolotl_gills


def axolotl(s):
    R = s.o
    line = [*A(R.NECK, float)[::-1][:-1], *A(R.LINE, float)[1:], *A(R.TAIL, float)[1:]]
    C = spine(line, [*(.66, .68, .72), *[q[1] for q in R.SIZE[1:]], *list(R.R)[1:]])
    pink = lambda c: (c[:, 0] > 110) & (c[:, 1] < 170) & (c[:, 0] > c[:, 2] * .95)                               # noqa: E731
    any_ = lambda c: (c[:, 2] > 60) & (c[:, 1] < 170)                                                          # noqa: E731
    s.ground("Neck|Body", lambda q, d: ramp((0, 60, 110, 150), [(255, 92, 206), (252, 60, 184), (255, 120, 206), (255, 206, 232)])(C(q)[2]), size=.8, only=lambda c: any_(c) & (c[:, 1] < 150))
    s.mark("Neck|Body", C.scales(34, 1.05, .62, .25), lambda q: mix((86, 24, 176), (128, 30, 196), np.clip(C(q)[2] / 60, 0, 1)[:, None]), near=.35, only=any_)


PAINT["NeonAxolotl"] = axolotl


# ------------------------------------------------------------------------------------------------ ParadoxPtero: a calm body under its six wings

BARE["ParadoxPtero"] = dict(eye=1.18)


def ptero_things(a):
    X.noses(a)
    X._fit.wrap(a, "Body", (-1.2, -3.2, 3.6), (1.2, -1.4, 6.2), on=["Body", "Neck"], bend=.9)


ALL["ParadoxPtero"] = ptero_things
HAIR["ParadoxPtero"] = lambda done: {n: crumb((0, .2, 4.6), (150, 255, 96)) for n in done if n.startswith("Planet")}


def ptero(s):
    R = s.o
    line = [*A(R.NECK, float)[::-1], *[(0, y, z) for y, z, *_ in R.TRUNK[2:]], *A(R.TAIL, float)[1:]]
    C = spine(line, [*np.linspace(.60, .86, len(R.NECK)), *[q[3] for q in R.TRUNK[2:]], *np.linspace(.36, .11, 7)])
    hide = lambda c: (c[:, 0] > 70) & (c[:, 1] < c[:, 0] * .78) & (c[:, 2] < c[:, 0] * .55)                     # noqa: E731
    s.ground("Neck|Body|Tail|Leg.", lambda q, d: ramp((3.0, 4.6, 6.4), [(214, 74, 26), (246, 116, 28), (255, 150, 44)])(q[:, 2]), size=.9, only=hide)

    plum = lambda q: mix((96, 14, 66), (142, 26, 74), np.clip(C(q)[2] / 70, 0, 1)[:, None])                      # noqa: E731
    back = lambda q: np.minimum(tooth(C, 34, .56, .34)(q), np.where(C(q)[0] > .955, -1, 1) * C.hull(q, 1.5))     # noqa: E731
    s.mark("Neck|Body|Tail", back, plum, near=.3, only=hide)
    dial = [([(y, z), (y + .05, z - long * .5), (y + .02, z - long)], .13) for y, z, long in ((-1.05, 5.55, 1.15), (-.55, 5.40, .70), (-.05, 5.20, 1.25), (.42, 4.95, .70), (.88, 4.78, 1.15), (1.32, 4.55, .60))]
    s.mark("Body", s.strokes(dial), plum, near=.22, only=hide)                                                 # the strokes of a dial over its flanks, a long one and a short one by turns


PAINT["ParadoxPtero"] = ptero


# ------------------------------------------------------------------------------------------------ the nines: what lay on them in plates and boxes is painted now

def gecko(s):
    R = s.o
    C = Coil(R.LINE, spine(R.LINE, R.UP).up[::4], (R.UP + R.SIDE) / 2)
    T = spine(R.TAIL, R.THICK)
    hide = lambda c: (c[:, 2] > 110) & (c[:, 2] > c[:, 0] * 1.5)                                                # noqa: E731
    sap = lambda D: lambda q: ramp((0, 40, 110), [(196, 96, 14), (255, 168, 26), (255, 214, 84)])(D(q)[2])     # noqa: E731
    run = drips(C, 30, .90, (.95, .40, .75, .25, 1.05, .55), .30)
    s.mark("Body", lambda q: np.minimum(run(q), C.hull(q, 1.22)), sap(C), near=.22, only=hide)                   # amber runs down from its ridge
    s.mark("Tail", lambda q: np.minimum(math.radians(30) - np.radians(T(q)[2]), T.hull(q, 1.3) / .5), sap(T), near=.4, only=hide)


PAINT["SapdropGecko"] = gecko


def koi(s):
    R = s.o
    C = Coil(R.LINE, R.UP, R.THICK * .97)
    skin = lambda c: ((c.min(1) > 105) | (c[:, 0] > 90) & (c[:, 1] < c[:, 0] * .58)) & (c[:, 2] < c[:, 0] * 1.35)       # noqa: E731      not its ice, not its gold
    on = lambda q: np.minimum((.985 - C(q)[0]) * 9, C.hull(q, 1.16))                                                                          # noqa: E731
    s.mark("Body|Tail|Tail2", on, lambda q: mix((255, 255, 255), (222, 226, 246), np.clip((C(q)[2] - 70) / 60, 0, 1)[:, None]), near=.7, only=skin)
    red = lambda q: mix((232, 44, 14), (255, 104, 30), np.clip(C(q)[2] / 100, 0, 1)[:, None])                    # noqa: E731
    stains = patches(C, ((1.2, 20, .95, 1.15), (3.55, 62, 1.0, .85), (5.2, 0, 1.1, .80), (6.9, 70, 1.15, .95), (9.0, 12, 1.15, 1.15), (11.3, 66, 1.15, .95), (13.4, 0, 1.3, 1.35), (16.2, 40, 1.3, 1.2)))
    s.mark("Body|Tail|Tail2", lambda q: np.minimum(stains(q), on(q)), red, near=.3, only=skin)
    s.mark("Body|Tail|Tail2", lambda q: (lambda t, u, g, w: np.minimum((np.radians(g) - math.radians(133) + .34 * (1 - np.abs((u / .74 % 1) * 2 - 1) ** 2.2)) * w, on(q)))(*C(q)), (255, 186, 44), near=.3, only=skin)       # one row of golden scales along its belly


PAINT["IcefallKoi"] = koi


def salamander_things(a):
    X.noses(a), X.fangs(a), X.lean(a, .8)
    X._fit.wrap(a, "Head", (-1.1, -4.8, 3.0), (1.1, -2.7, 4.6), on=["Head"], bend=1.0)                           # its diadem lies on the brow


ALL["CinderSalamander"] = salamander_things


def salamander(s):
    R = s.o
    C = spine(R.LINE, [(q[0] + q[1]) / 2 for q in R.SIZE])
    gold = lambda c: (c[:, 0] > 90) & (c[:, 2] < c[:, 0] * .45)                                                 # noqa: E731
    s.ground("Body|Leg..", lambda q, d: ramp((.8, 1.5, 2.6), [(232, 112, 14), (252, 168, 24), (255, 196, 44)])(q[:, 2]), size=.9, only=gold)

    def coal(edge):                                         # cooled crust that has cracked into tongues; no two alike
        def f(q):
            t, u, g, w = C(q)
            i = np.floor(u / .80).astype(int)
            x = u / .80 - i
            L = A((1.0, .52, .82, .40, .92, .60))[i % 6]
            return (math.radians(edge) + L * np.clip(1 - np.abs(x - .42) / np.where(x < .42, .42, .58), 0, 1) ** .8 - np.radians(g)) * w
        return f
    s.mark("Body", coal(38), (255, 92, 16), near=.3, only=gold)
    s.mark("Body", coal(30), lambda q: mix((38, 26, 44), (70, 44, 58), np.clip(C(q)[2] / 60, 0, 1)[:, None]), near=.3, only=lambda c: c[:, 0] > 70)


PAINT["CinderSalamander"] = salamander
HAIR["CinderSalamander"] = lambda done: {"BodyGlow": crumb((0, 0, 1.6), (255, 170, 60))} if "BodyGlow" in done else {}


def eel_things(a):
    X.TeslaEel(a)
    a.drop("Tail", (1.0, 1.2, 1.4), (2.1, 2.1, 2.4))        # the grip of the spear had stayed in its coil when the spear went


ALL["TeslaEel"] = eel_things
