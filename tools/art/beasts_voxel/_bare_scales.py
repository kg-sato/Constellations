"""_bare_scales: dragons, lizards, snakes and dinosaurs after the owner's grades of 30 December (see _bare.py). Their scales are painted now, in rows like roof tiles, rhombs or frost; what was laid on
them in leaves looked like fur. Helpers of this file: Coil (where a place lies on a snake: how far along, how far round), crumb, fin (a crest whose colour runs along the back)"""
import math
import re
import sys

import numpy as np

import _bare as B
import _crest
import _fix_scales as X
import _hover
import _voxel as V
from _bare import mix, teeth, unit
from _crest import frame
from _voxel import turn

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
    old = _crest.bald(done, "Tail", Head=lambda a, z, c: c[0] > 150 and c[2] < 60 and c[1] > 100, Body=lambda a, z, c: (z - a)[0] < .35)
    return {**old, **gone, **ring, "BodyGlow": crumb((0, 0, 3.2), (255, 236, 96)), "HeadGlow": crumb((0, -2.2, 4.0), (255, 236, 96))}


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
    up = lambda q: q[:, 2] + .35 * q[:, 1]                                                                       # noqa: E731
    s.ground("Head|Jaw", lambda q, d: HUES(q[:, 1] - .3 + 1.9 * np.clip(up(q) - 3.7, 0, 1.2)), size=.5, only=green)


def chameleon_crest(s):
    """horns, sail and tail of plates; the colour runs on through all of them"""
    c = _crest.Crest(s.parts, s.o.PID, fresh="Tail", h=.11, ember=(196, 84, 20), honey=(255, 176, 44), pale=(255, 236, 170), armour=(20, 110, 84), dark=(24, 40, 110), front=(70, 240, 210), rear=(140, 110, 255), ink=(22, 34, 120), edge=(34, 74, 214))
    tones = lambda i, n: "ember" if i < n * .36 else "honey*.9" if i < n * .72 else "honey*1.1"                    # noqa: E731
    for x in (1, -1):
        L = _crest.Line([(.52 * x, -2.75, 4.66, .34), (.62 * x, -3.50, 4.98, .30), (.72 * x, -4.25, 5.22, .23), (.74 * x, -4.92, 5.62, .15)], (0, .3, 1))
        c.horn("Head", L, 6, lambda i: tones(i, 6), .42, core=None)
    c.horn("Head", _crest.Line([(0, -3.62, 4.02, .28), (0, -4.35, 4.14, .24), (0, -5.05, 4.36, .15)], (0, .3, 1)), 5, lambda i: tones(i, 5), .42, core=None)
    c.fade["front"] = "rear", (0, -.8, 5.4), (0, 2.3, 4.4)
    F, T = V.curve(V.A(s.o.FEET), 21), V.curve(V.A(s.o.TIPS), 21)                      # the sail: five broad blades, each in the colour that comes next
    for i, (k, w, edge, heart, mid) in enumerate(((1, .74, (12, 108, 150), (30, 214, 200), (170, 255, 236)), (6, .84, (18, 84, 176), (36, 176, 236), (160, 240, 255)), (11, .86, (26, 60, 190), (56, 134, 250), (170, 220, 255)),
                                                   (16, .78, (44, 40, 180), (92, 104, 250), (190, 200, 255)), (20, .62, (66, 34, 170), (130, 88, 246), (216, 196, 255)))):
        d = unit(T[k] - F[k])
        x = .05 * (-1) ** i
        c.quill("Body", [F[k] - d * .42 + (x, 0, 0), (F[k] + T[k]) / 2 + (x, .10, 0), T[k] + d * .02 + (x, .06, 0)], (1, 0, 0), w, [",".join(map(str, q)) for q in (edge, heart, mid)], h=.12)
    end = lambda u: ",".join("%d" % np.interp(u, (0, .35, 1), q) for q in ((58, 104, 226), (96, 66, 62), (242, 234, 222)))      # noqa: E731
    L = _crest.Line(np.c_[s.o.TAIL, s.o.THICK, s.o.THICK], (1, 0, 0))
    at = np.linspace(0, 1, 18) ** .92
    for i, (a, z) in enumerate(zip(at, at[1:])):
        c.rings("Tail", L, (a, z), end(a) + ("*.70" if i % 3 == 2 else ""), core="dark", edge=None, dull=.86, shine=.10)
    q, R, w, t = L.at(1)
    c.fang("Tail", q, np.stack([R[:, 0], R[:, 2], -R[:, 1]], 1), .3, (2 * w, 2 * t), lean=0, bend=0, tones=(end(1),))
    c.lay()


PAINT["KaleidoChameleon"] = lambda s: (kaleido(s), chameleon_crest(s))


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


MAW = {}


def rex_fire(done):
    R = recipe()
    line, high = rex_ridge(R)
    out = {n + "Sail" + g: crumb((0, 0, 4.2)) for n in ("Neck", "Body", "Tail", "Tail2") for g in ("", "Glow")}         # rex_ridge_fire() lays them on the finished blocks
    k, F, J = R.HEAD_K, R.K.turn((R.TILT, 0, 0)), R.K.turn((R.TILT + R.GAPE, 0, 0))
    hinge = A(R.P, float) + F @ A(R.HINGE, float) * k
    on = lambda *p: hinge + J @ (A(p, float) - A(R.HINGE, float)) * k                                            # noqa: E731      a place in its jaw
    up, front = R.K.turn((R.TILT + R.GAPE * .45, 0, 0)) @ A((0, 0, 1.0)), J @ A((0, -1.0, 0))
    MAW.update(on=on, up=up, front=front)                   # the fire on its tongue: rex_ridge_fire()
    out["Plasma"] = [V.ball(on(0, -.40, -.16), .24, (255, 240, 120), n=8, m=5)]
    return out


HAIR["PlasmaRex"] = rex_fire


def rex(s):
    C = spine(*rex_ridge(s.o))
    red = lambda c: (c[:, 0] > 60) & (c[:, 1] < c[:, 0] * .42)                                                   # noqa: E731
    s.mark("Neck|Body", tooth(C, 44, .52, .46, .3), lambda q: mix((96, 8, 34), (150, 16, 34), np.clip(C(q)[2] / 60, 0, 1)[:, None]), near=.3, only=red)
    rex_ridge_fire(s, C)


def rex_ridge_fire(s, C):
    """one row of ten tongues out of a burning crack from the skull to the tail, the largest over the shoulders; the end of the tail is a torch"""
    R, names = s.o, ("Neck", "Body", "Tail", "Tail2")
    c = _crest.Crest(s.parts, R.PID, fresh=" ".join(n + "Sail" + g for n in names for g in ("", "Glow")), edge=(150, 14, 30), fire=(255, 84, 16), root=(255, 190, 44), armour=(96, 8, 34))
    s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C.p, axis=0), axis=1))]
    at = lambda v: int(np.argmin(np.abs(s_ - v)))                                                                # noqa: E731
    part = lambda y: names[0] if y < -1.70 else names[1] if y < 1.95 else names[2] if y < R.TAIL[6][1] else names[3]          # noqa: E731
    hot, v, i, was = (255, 244, 170), .55, 0, None
    while v < s_[-1] - .5:
        k, h = at(v), float(np.interp(v / s_[-1], (0, .14, .30, .50, .75, 1), (1.2, 2.0, 2.75, 2.25, 1.65, 1.15)))
        up, n = unit(C.up[k] + (0, 0, .8)), part(C.p[k][1])                                                    # along the hollow of the neck they would lean into one another
        p = c.hit(C.p[k], C.up[k], "Neck|Body|Tail|Tail2")
        p = C.p[k] + C.up[k] * C.w[k] if p is None else p
        e = 9 if i % 2 else -9
        y = turn(z=e) @ C.d[k]
        y = unit(y - up * (y @ up))
        c.tongue(n + "Sail", (n + "SailGlow", hot), p - up * c.h, np.stack([np.cross(y, up), y, up], 1), h, h * .54, .62, lick=0)
        if was is not None:
            c.seam(n + "Sail", (n + "SailGlow", hot), [was, p], .22 * h ** .5 + .16, high=.9)
        v, i, was = v + h * .56, i + 1, p
    e = A(R.TAIL[-1], float)
    way = unit(e - A(R.TAIL[-2], float))
    c.torch("Tail2Sail", ("Tail2SailGlow", hot), e - way * .22, way + (0, 0, 1.9), 2.0, 1.25)
    y = unit(MAW["front"] - MAW["up"] * (MAW["front"] @ MAW["up"]))                         # tongues of flame that lean out between its teeth
    for v, h in ((-.62, .95), (-1.10, 1.30)):
        c.tongue("JawFace", "JawGlow", MAW["on"](0, v, -.20), np.stack([np.cross(y, MAW["up"]), y, MAW["up"]], 1), h, .72, .5, lick=0, h=c.h * .85, tones=("255,96,16", "255,150,30", "root"))
    c.lay()


PAINT["PlasmaRex"] = rex


# ------------------------------------------------------------------------------------------------ NeonAxolotl: gills in clean fins, calm neon

BARE["NeonAxolotl"] = dict(eye=1.05, mound=.6)


def axolotl_things(a):
    a.drop("Neck", (.6, -2.6, 1.0), (1.6, -1.6, 2.95))
    X.noses(a), X.lean(a, .5)


ALL["NeonAxolotl"] = axolotl_things


def axolotl(s):
    R = s.o
    line = [*A(R.NECK, float)[::-1][:-1], *A(R.LINE, float)[1:], *A(R.TAIL, float)[1:]]
    C = spine(line, [*(.66, .68, .72), *[q[1] for q in R.SIZE[1:]], *list(R.R)[1:]])
    pink = lambda c: (c[:, 0] > 110) & (c[:, 1] < 170) & (c[:, 0] > c[:, 2] * .95)                               # noqa: E731
    any_ = lambda c: (c[:, 2] > 60) & (c[:, 1] < 170)                                                          # noqa: E731
    s.ground("Neck|Body", lambda q, d: ramp((0, 60, 110, 150), [(255, 92, 206), (252, 60, 184), (255, 120, 206), (255, 206, 232)])(C(q)[2]), size=.8, only=lambda c: any_(c) & (c[:, 1] < 150))
    s.mark("Neck|Body", C.scales(34, 1.05, .62, .25), lambda q: mix((86, 24, 176), (128, 30, 196), np.clip(C(q)[2] / 60, 0, 1)[:, None]), near=.35, only=any_)


HAIR["NeonAxolotl"] = lambda done: _crest.bald(done, "EarL EarLGlow EarR EarRGlow Tail TailGlow Tail2 Tail2Glow")


def axolotl_crest(s):
    """six thick gills in steps with a core of light, a tail of plates with a stepped fin"""
    c = _crest.Crest(s.parts, s.o.PID, fresh="EarL EarLGlow EarR EarRGlow Tail TailGlow Tail2 Tail2Glow", h=.10, hide=(255, 84, 200), pale=(255, 176, 230), plum=(98, 28, 184), night=(62, 18, 130), rose=(255, 60, 176))
    neon = (120, 255, 170)
    P = [(0, .16), (.18, .24), (.30, .52), (.36, .52), (.36, .34), (.52, .64), (.58, .64), (.58, .40), (.72, .60), (.78, .60), (.78, .34), (.90, .34), (.94, .16), (1.0, .16)]
    for line, way, size in s.o.LINES:
        q, k = V.A(line), 1.04 * size
        q = q + (q - q[0]) * .07
        both = lambda P, w=1.0, less=0.0: [(u, y * w - less) for u, y in P] + [(u, -(y * w - less)) for u, y in P[::-1]]                # noqa: E731
        core = [(.10, .11), (.78, .11), (.78, .06), (.86, .06)]
        c.drape("EarL", q[::2], (0, -1, .15), [(1.1, both(P, k), "rose"), (2.1, both([(u * .94, y) for u, y in P], k, .13), "plum"), (3.0, both(core, 1.0), ("EarLGlow", neon))], h=.105)
    T, r = V.A(s.o.TAIL), V.A(s.o.R)
    L = _crest.Line(np.c_[T, r * 1.04, r * 1.18])
    at = (0, 2, 4, 6, 8, 10, 12)
    for a, z in zip(at, at[1:]):
        n = "Tail" if z <= 6 else "Tail2"
        c.rings(n, L, (a / 12, z / 12), "hide", core=(n + "Glow", neon), edge=None, dull=.86, shine=.08, band=dict(on="above", wide=.8, tone="plum", border="plum", long=1.2))
    q, R, w, t = L.at(1)
    c.fang("Tail2", q, np.stack([R[:, 0], R[:, 2], -R[:, 1]], 1), .45, (2 * w, 2 * t), lean=0, bend=0, tones=("plum",))
    d = unit(np.gradient(T, axis=0))
    side = unit(V.A(1, 0, 0) - d * d[:, :1])
    up = np.cross(side, d)

    def fin(part, a, z, e, high, n):
        """a fin along the tail between two of its places, in n broad steps"""
        i = np.arange(a, z + 1)
        g = np.linspace(0, 1, n + 1)
        P = [(0, -.1)]
        for u0, u1 in zip(g, g[1:]):
            y = np.interp(u1, np.linspace(0, 1, len(high)), high)
            P += [(u0 + .02, y * .72), (u1 - .03, y), (u1, y * .74)]
        P += [(1, -.1)]
        P, inner_ = V.A(P), V.A([(.04 + u * .92, y * .78 if y > 0 else y) for u, y in P])
        c.drape(part, T[i] + up[i] * (r[i] * .95 * e)[:, None], side[i], [(1.1, P * (1, e), "plum"), (1.9, inner_ * (1, e), "pale")], h=.105)
    fin("Tail", 1, 6, 1, (.55, 1.20, 1.55), 3)
    fin("Tail2", 6, 12, 1, (1.55, 1.60, .95), 4)
    fin("Tail2", 7, 12, -1, (.45, .95, .70), 3)
    c.lay()
    c.twins("EarL", "EarLGlow")


PAINT["NeonAxolotl"] = lambda s: (axolotl(s), axolotl_crest(s))


# ------------------------------------------------------------------------------------------------ ParadoxPtero: a calm body under its six wings

BARE["ParadoxPtero"] = dict(eye=1.18)


def ptero_things(a):
    X.noses(a)
    X._fit.wrap(a, "Body", (-1.2, -3.2, 3.6), (1.2, -1.4, 6.2), on=["Body", "Neck"], bend=.9)


ALL["ParadoxPtero"] = ptero_things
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


WINGS = "WingL WingLGlow EchoL EchoLGlow Echo2L Echo2LGlow WingR WingRGlow EchoR EchoRGlow Echo2R Echo2RGlow"
HAIR["ParadoxPtero"] = lambda done: {**{n: crumb((0, .2, 4.6), (150, 255, 96)) for n in done if n.startswith("Planet")}, **_crest.bald(done, WINGS + " HeadGlow Tail",
                                                             Head=lambda a, z, c: z[2] > 8.5 and (z - a)[0] < .5, Neck=lambda a, z, c: (z - a)[0] < .3, Body=lambda a, z, c: (z - a)[0] < .5 and a[2] > 4 and a[1] > -1)}


def ptero_crest(s):
    """wings of thick stepped sheets with one zigzag of light, their echoes paler and smaller, a crest and a tail of plates"""
    c = _crest.Crest(s.parts, s.o.PID, fresh=WINGS + " HeadGlow Tail", h=.13, amber=(250, 132, 32), rust=(206, 66, 26), skin=(240, 92, 34), sun=(255, 184, 60), plum=(110, 20, 70), bone=(255, 240, 214), bed=(70, 14, 52), mint=(168, 250, 130), leaf=(70, 196, 74), deepleaf=(26, 120, 60), armour=(110, 20, 70))
    lime = (150, 255, 96)
    root, elbow, wrist = V.A(.45, -.55, 5.05), V.A(2.05, .10, 5.55), V.A(3.0, -.75, 7.05)
    tips = [V.A(6.95, 1.05, 8.60), V.A(6.15, 2.15, 6.65), V.A(4.90, 2.75, 4.95), V.A(2.50, 2.65, 3.70)]
    n = -unit(V.A(-.45, .59, .67))
    y = unit(V.A(1, 0, 0) - n * n[0])
    R = np.stack([n, y, np.cross(n, y)], 1)

    def wing(o, R, k):
        """-> its outline, its heart, places on its rays: in the plane of the wing"""
        q = lambda p: ((V.A(p) - root) @ R0[:, 1:]) * k                                                            # noqa: E731
        w, r, e = q(wrist), q(root), q(elbow)
        t = [q(p) for p in tips]
        knots = [w + ((a + z) / 2 - w) * f for (a, z), f in zip(zip(t, t[1:]), (.78, .78, .72))]
        rear = q((.75, 1.55, 4.1))
        P = [r, w + (-.12, .10), t[0], knots[0], t[1], knots[1], t[2], knots[2], t[3], (t[3] + rear) / 2 + (0, .28), rear]
        m = np.mean(P, 0)
        return V.A(P), [m + (p - m) * .86 for p in V.A(P)], w, r, e, t, knots
    R0 = R
    P, H, w, r, e, t, kn = wing(root, R, 1.0)
    zig = [w + (t[0] - w) * .84 + (-.04, -.36), w + (kn[0] - w) * .56, w + (t[1] - w) * .80, w + (kn[1] - w) * .56, w + (t[2] - w) * .80, w + (kn[2] - w) * .62, w + (t[3] - w) * .84]
    c.fin("WingL", root, R, P, H, [(a, z, .10, .10, "skin") for a, z in zip(zig, zig[1:])], "sun", "skin", (1.1, 1.6), .12,
          [(r, e, .15, .13, "amber"), (e, w, .13, .13, "amber")])
    g = c.light("WingLGlow", lime, root, R, .12)            # all of the zigzag in one block, through the sheet
    for a, z in zip(zig, zig[1:]):
        d = unit(z - a) * .10
        k = V.A(-d[1], d[0])
        g.outline((-.35, .35), [a - d + k, z + d + k, z + d - k, a - d - k])
    W = root + R @ V.A(0, *w)
    c.spike("WingL", W - R[:, 0] * .1, frame((-.1, -.6, 1), (0, 1, 0)), .85, .34, -20, ("amber", "sun", "bone", "bone"), None, .9)
    for q in t[:3]:
        c.fang("WingL", root + R @ V.A(0, *(q * .985)), np.stack([R[:, 0], np.cross(-unit(R[:, 1:] @ (q - w)), R[:, 0]), -unit(R[:, 1:] @ (q - w))], 1), .36, (.30, .30), lean=0, bend=0, tones=("bone",))
    for k, (name, g, size) in enumerate((("EchoL", 25, .96), ("Echo2L", 46, .84))):
        T = turn(y=-g) @ R
        P, H, w, r, e, t, kn = wing(root, R, size)
        o = root + (0, .60 + .55 * k, .12)
        c.fin(name, o, T, P, H, [(w + (t[0] - w) * .12, w + (t[0] - w) * .86, .14, .07, (name + "Glow", lime)), (r + (w - r) * .15, r + (w - r) * .92, .12, .14, (name + "Glow", lime))], "mint", "leaf" if not k else "mint*.86", (1.0, 1.6), .12)
    for g, l_, w in ((30, 2.2, .86), (54, 2.9, 1.0), (77, 3.54, 1.06), (102, 1.7, .80)):               # the crest: four blades from one root, a core of light in each
        d, x = V.A(0, np.cos(np.radians(g)), np.sin(np.radians(g))), .06 * (1 if g in (30, 77) else -1)
        q = V.A(x, -2.55, 8.10)
        c.quill("Head", [q - d * .25, q + d * l_ * .5 + (0, .06, 0), q + d * l_ + (0, .22, 0)], (1, 0, 0), w, ("rust", "amber"), glow=("HeadGlow", lime), bands=((0, .16, "plum"), (.80, 1.1, "sun")), h=.115, ridge=.58)
    c.horns("Body", [(0, y) for y in (-.62, .02, .66, 1.30, 1.88)], (1.05, 1.15, .98, .80, .60), .46, 34, lean=20, tones=("plum", "plum*1.2", "rust", "amber", "sun"))
    for z, hi in ((6.05, .80), (6.85, .70)):
        p = c.hit((0, -3, z), (0, 1, .25), "Neck")
        c.spike("Neck", p - V.A(0, .06, 0), frame((0, .85, .75), (0, .6, -1)), hi, hi * .46, 20, ("plum", "plum*1.2", "rust", "amber", "sun"))
    B = V.A(s.o.TAIL)
    L = _crest.Line(np.c_[B, np.linspace(.44, .17, len(B))])
    c.rings("Tail", L, np.linspace(0, 1, 7), lambda i: "amber" if i % 2 else "plum", core="bed", edge=None, dull=.84, shine=.1)
    d = unit(B[-1] - B[-2])
    c.quill("Tail", [B[-1] - d * .2, B[-1] + d * .7, B[-1] + d * 1.55], (1, 0, 0), .95, ("sun", "rust", "amber"), h=.12)
    c.lay()
    c.twins("WingL", "WingLGlow", "EchoL", "EchoLGlow", "Echo2L", "Echo2LGlow")


PAINT["ParadoxPtero"] = lambda s: (ptero(s), ptero_crest(s))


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


    salamander_crest(s, C)


def salamander_crest(s, C):
    """plates of coal with a glowing heart along its back, a frill of five great tongues between six horns of coal, a torch at the tail's end"""
    R = s.o
    c = _crest.Crest(s.parts, R.PID, fresh="Frill FrillGlow TailFace TailGlow BodyGlow", edge=(168, 26, 18), fire=(255, 104, 16), root=(255, 188, 44), coal=(44, 30, 50), ash=(98, 66, 82), armour=(58, 40, 60),
                     foot=(44, 30, 50), mid=(84, 56, 72), tip=(255, 150, 54))
    ember = 255, 160, 60
    for y, q in zip((-1.62, -.98, -.30, .40, 1.08, 1.72), (.95, 1.25, 1.35, 1.20, .98, .74)):
        p = c.top(0, y)
        c.fires("Body", ("BodyGlow", ember), [p], q * 1.12, .74, .72, lick=0, tones=("coal", "ash", "ash*.8"), shine=False)
    F, o, k = R.K.turn((R.TILT, 0, 0)), A(R.P, float), R.HEAD_K
    at = lambda v: o + F @ A(v, float) * k                                                                       # noqa: E731
    way = lambda g: A((math.sin(math.radians(g)), 0, math.cos(math.radians(g))))                                # noqa: E731
    for g, long, wide in ((0, 1.85, 1.45), (46, 1.75, 1.35), (-46, 1.75, 1.35), (92, 1.45, 1.20), (-92, 1.45, 1.20)):          # the tongues look to the front
        d = way(g)
        a, up = at(A((0, .36, .06)) + d * (.50, 1, .34)), F @ unit(d + (0, .42, 0))
        x = F @ A((0, -1.0, 0))
        x = unit(x - up * (x @ up))
        c.tongue("Frill", ("FrillGlow", ember), a, np.stack([x, np.cross(up, x), up], 1), long * 1.18, wide * 1.12, .10 * np.sign(g), lick=0, shape="bud")
    for g, long in ((23, 2.15), (-23, 2.15), (69, 1.95), (-69, 1.95), (114, 1.5), (-114, 1.5)):
        d = way(g)
        up = F @ unit(d + (0, .22, 0))
        y = F @ A((0, 1.0, 0))
        y = unit(y - up * (y @ up))
        c.spike("Frill", at(A((0, .30, .06)) + d * (.52, 1, .36)), np.stack([np.cross(y, up), y, up], 1), long * 1.12, .46, 34, collar=None)
    e, d = A(R.TAIL[13], float), unit(A(R.TAIL[13], float) - A(R.TAIL[12], float))
    c.torch("TailFace", ("TailGlow", (255, 214, 96)), e + d * .16, d, 1.85, 1.30)
    c.lay()


PAINT["CinderSalamander"] = salamander
HAIR["CinderSalamander"] = lambda done: {n: crumb((0, 0, 1.6), (255, 170, 60)) for n in ("BodyGlow", "Frill", "FrillGlow", "TailFace", "TailGlow")}


def eel_things(a):
    X.TeslaEel(a)
    a.drop("Tail", (1.0, 1.2, 1.4), (2.1, 2.1, 2.4))        # the grip of the spear had stayed in its coil when the spear went


ALL["TeslaEel"] = eel_things
