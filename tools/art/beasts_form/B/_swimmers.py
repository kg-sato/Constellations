"""_swimmers: what the fish and whales of version B share, all from few closed pieces: a trunk of long hoops that may bend to the side, broad fins of one blade with a strong front
edge, rows of teeth. Everything takes the lines and sizes of the carved builder (tools/art/beasts/<Id>.py) as they stand there: a loft becomes a Hull, a _fins.fin or an _ice.blade
becomes a fin. All lines of a body run from the front to the back.
Hull     the surface of a body: at(t, a), out(t, a); t = 0 in front to 1 behind, a = degrees from the back round to its left side (180 = belly)
trunk    makes one closed piece of a Hull; lay puts a muscle, a pleat or a strip of light on it
limb     one closed piece along a winding line, joint = its round end; Aside = a head that does not stand in the middle
fin      a fin along its span; fan = a fin of spines with skin between them; lips = the upper lip with its gum; band = a hoop of metal; tube = a closed piece in a Frame, mark = a stripe on its skin; spike = a horn, a claw, a tusk; teeth = both sides of a jaw
jawed    the tones of a skull or a jaw whose mouth has a colour of its own; touch = where a line from outside meets the surface; comb = that surface, for barnacles"""
import math

import numpy as np

import _blocks as K
from _blocks import A, F, X


def start(b, clay, P, k, tilt, hinge, gape, eyes, look, lid, wide=.40, high=.22, keep=()):
    """what every prepare() does: empties the carved parts but those whose names begin with one of `keep`, sets the frames of head and jaw (b.head, b.jaw) and the places of the eyes"""
    for n, p in b.pet.parts.items():
        if not n.startswith(("Lid", *keep)):
            K.empty(p)
    R, J = K.turn((tilt, 0, 0)), K.turn((tilt + gape, 0, 0))
    b.head = K.Frame(clay, "Head", P, R=R, k=k)
    b.jaw = K.Frame(clay, "Jaw", b.head.at(hinge) - J @ A(hinge, float) * k, R=J, k=k)
    K.eye_place(b, b.head.at(eyes), R @ look, wide, high, lid)


class Hull:
    def __init__(self, line, radii, square=.9, m=24):
        """line and radii = as in F.loft: (side, up) or (side, up, down) at each place"""
        self.c, self.r, self.m, self.square = F.curve(line, m), F.curve([(*r, r[-1])[:3] for r in radii], m), m, square

    def _on(self, rows, t):
        return A([np.interp(t * self.m, np.arange(self.m + 1), rows[:, i]) for i in range(3)])

    def way(self, t):
        return X.unit(self._on(self.c, min(1, t + .03)) - self._on(self.c, max(0, t - .03)))

    def mid(self, t):
        return self._on(self.c, t)

    def at(self, t, a, lift=0.0, k=1.0):
        d, r, a = self.way(t), self._on(self.r, t) * k, math.radians(a)
        s = X.unit(np.cross(d, (0, 0, 1.0)))
        c, q = (math.copysign(abs(k) ** self.square, k) for k in (math.cos(a), math.sin(a)))
        p = self.mid(t) + s * q * r[0] + np.cross(s, d) * c * (r[1] if c > 0 else r[2])
        return p + self.out(t, math.degrees(a)) * lift if lift else p

    def out(self, t, a):
        u, w = self.at(t, a + 4) - self.at(t, a - 4), self.at(min(1, t + .03), a) - self.at(max(0, t - .03), a)
        n = X.unit(np.cross(u, w))
        return n if n @ (self.at(t, a) - self.mid(t)) > 0 else -n


def trunk(clay, part, hull, cuts, tone, n=12, ends=(.80, .80)):
    """one closed piece round a Hull. cuts = the places (t) of its hoops, tone = fn(t, a) with a = 0 at the back to 180 at the belly, n = its sides (a flat one on top and below),
    ends = how far it narrows in front and behind"""
    step = 360 / n
    ring = lambda t, k=1.0, e=0.0: [hull.at(t, step * (i - .5), k=k / math.cos(math.pi / n)) + hull.way(t) * e for i in range(n)]              # noqa: E731
    e = [.10 * np.linalg.norm(hull.mid(1) - hull.mid(0)) / len(cuts) * 2] * 2
    rings = [ring(cuts[0], ends[0], -e[0]), *(ring(t) for t in cuts), ring(cuts[-1], ends[1], e[1])]
    mids = [cuts[0], *((a + z) / 2 for a, z in zip(cuts, cuts[1:])), cuts[-1]]
    clay.form(part, rings, [[tone(t, abs((step * i + 180) % 360 - 180)) for i in range(n)] for t in mids])


def limb(clay, part, line, ups, sizes, tone, n=10):
    """one closed piece along a line that winds: a long neck, a serpent's body. ups = where its back looks at every place, sizes = (half its width, half its height),
    tone = fn(i, a) for the stretch after place i, a = 0 at the back to 180 at the belly"""
    line, rings, step = A(line, float), [], 360 / n
    way = np.gradient(line, axis=0)
    for p, d, u, (w, h) in zip(line, way, ups, sizes):
        d = X.unit(d)
        u = X.unit(A(u, float) - d * (A(u, float) @ d))
        s = np.cross(d, u)
        rings.append([p + (s * math.sin(a) * w + u * math.cos(a) * h) / math.cos(math.pi / n) for a in np.radians(step * (np.arange(n) - .5))])
    clay.form(part, rings, [[tone(i, abs((step * k + 180) % 360 - 180)) for k in range(n)] for i in range(len(line) - 1)], k=len(clay.forms))


def joint(clay, part, p, d, up, size, tone, n=10):
    """the round end of a limb inside the one before it, in the colours of both, so that a bend opens no gap. d = the way along the limb there"""
    d = X.unit(d)
    limb(clay, part, [A(p, float) + d * z * max(size) for z in (-.92, -.58, 0, .58, .92)], [up] * 5, [(size[0] * q, size[1] * q) for q in (.48, .82, .985, .82, .48)], tone, n=n)


class Aside:
    """a head that does not stand in the middle of the creature: it is built round (0, 0, 0) in a clay of its own (self.clay), so that `twin` finds its other side, then set() turns
    it by m and sets it at `at`. tags = the names of its two eyes behind Lid and Eye"""
    def __init__(self, clay, m, at, tags=("L", "R")):
        self.to, self.clay, self.m, self.o, self.tags = clay, K.Clay(), m, A(at, float), tags

    def at(self, p):
        return self.m @ A(p, float) + self.o

    def lids(self, b, mid, n, wide, high, colour):
        for s, tag in zip((1, -1), self.tags):              # as K.eye_place
            p, q, c = b.pet.parts["Lid" + tag], self.m @ (A(n) * (s, 1, 1)), self.at(A(mid) * (s, 1, 1))
            r = X.unit(np.cross((0, 0, 1.0), q))
            K.empty(p)
            b.put("Lid" + tag, F.Skin([A([c + r * math.cos(t) * wide + np.cross(q, r) * math.sin(t) * high for t in np.arange(10) * math.pi / 5])], [A(colour, float)]), studs=False)
            p.offs, p.way, p.pivot = [tuple(q)] * len(p.verts), (q, c), None

    def spark(self, b, mid, n, r):
        for s, tag in zip((1, -1), self.tags):              # as K.spark
            q, o = self.m @ (A(n) * (s, 1, 1)), self.at(A(mid) * (s, 1, 1))
            x = X.unit(np.cross((0, 0, 1.0), q))
            u = np.cross(q, x)
            for a, c, k in ((.95, 1.15, 1), (-.95, .10, .68)):
                b.put("Eye" + tag, X.rings([X.ring_of(6, o + x * r * a + u * r * c + q * d, x, u, r * k) for d in (.05, .078)], [(255, 255, 255)]), studs=False)

    def set(self, names=None):
        """names = {part in its own clay: part of the creature}"""
        name = lambda p: (names or {}).get(p, p)                                                                # noqa: E731
        self.clay.melt()
        for q in self.clay.all:
            self.to.all.append(dict(q, part=name(q["part"]), c=self.at(q["c"]), R=self.m @ q["R"]))
        for q in self.clay.forms:
            self.to.forms.append(dict(part=name(q["part"]), rings=[r @ self.m.T + self.o for r in q["rings"]], tones=q["tones"], k=q["k"], solid=q["solid"]))


def lay(clay, part, hull, path, sizes, tones, lift=0.0, both=True, n=8):
    """a closed piece that lies along the body: path = [(t, a), ...], sizes = (half width, half thickness) at each place, thin at both ends if it shall grow out of the body"""
    for s in (1, -1)[:1 + both]:
        p = [hull.at(t, a * s, lift) for t, a in path]
        t, a = path[len(path) // 2]
        clay.tube(part, p, sizes, hull.out(t, a * s), tones, n=n)


def _along(path, chords, up, back, blunt):
    c = F.curve(path, 30)
    w = np.interp(np.linspace(0, 1, 31), np.linspace(0, 1, len(chords)), chords) / 2
    w = np.maximum(w, blunt * w.max())
    on = lambda rows, t: A([np.interp(t * 30, np.arange(31), rows[:, i]) for i in range(rows.shape[1])])         # noqa: E731

    def frame(t):
        d = X.unit(on(c, min(1, t + .04)) - on(c, max(0, t - .04)))
        e = X.unit(np.cross(d, A(up, float)))
        e = e if e @ A(back, float) > 0 else -e
        o = np.cross(d, e)
        return on(c, t), d, e, o if o @ A(up, float) > 0 else -o, on(w[:, None], t)[0]
    return frame, w.max()


def fin(clay, part, path, chords, up, tones, m=5, thick=.17, back=(0, 1, 0), lead=None, rays=(), ray=None, glow=None, rim=.20, twin=False, slim=.62, blunt=.08, under=None):
    """a fin along its span in one closed blade: a strong front edge with a wide cut, its highest line behind that, thin towards the hind edge.
    path, chords, up, thick = as in _fins.fin, back = where its hind edge lies, tones = from the root to the tip, lead = tones of the front edge, rays = where bones show as
    low ridges: (place at the root, place at the end, how far out), -1 = front edge, 1 = hind edge; ray = their tones, under = tones of the side that looks away from `up`, glow = the tone of a hind edge of light in the part's
    Glow, rim = how far that stands out
    -> edge(t, s) = a place on its front edge (s = -1) or hind edge (1), frame(t) = its middle there, the ways along, to the hind edge and out of the flat side, half its depth"""
    frame, most = _along(path, chords, up, back, blunt)
    edge = lambda t, s: frame(t)[0] + frame(t)[2] * frame(t)[4] * s                                             # noqa: E731
    deep = lambda t: most * thick * (1 - slim * t)                                                              # noqa: E731
    tone = lambda row, t: row[min(len(row) - 1, int(t * len(row)))]                                             # noqa: E731
    at = np.linspace(0, 1, m + 1)

    def ring(t, places):
        p, _, e, o, q = frame(t)
        return [p + e * q * x + o * deep(t) * z for x, z in places]
    cut = ((-1, -.34), (-1, .34), (-.74, 1), (.10, .86), (1, .22), (1, -.22), (.10, -.86), (-.74, -1))
    mids = (at[1:] + at[:-1]) / 2
    clay.form(part, [ring(t, cut) for t in at], [[tone(lead if lead and i in (0, 1, 7) else under if under and i in (5, 6, 7) else tones, t) for i in range(8)] for t in mids], twin=twin, k=len(clay.forms))
    for a, z, far in rays:
        ts = [t for t in at if t <= far + .01]              # the same places as the blade, or the ridge would dip under it
        clay.tube(part, [edge(t, a + (z - a) * t / far) for t in ts], [(most * .10 * (1 - .60 * t / far), deep(t) * (1.24 if t < ts[-1] else .70)) for t in ts], frame(far / 2)[3],
                  [tone(ray or tones, (t + u) / 2) for t, u in zip(ts, ts[1:])], twin=twin)
    if glow:
        lit = part if part.endswith("Glow") else part + "Glow"
        rows = []
        for t in at:
            p, _, e, o, q = frame(t)
            z, r = max(.024, deep(t) * .40), rim * min(1, .35 + t)
            rows.append([p + e * (q + x) + o * y for x, y in ((-.05, -z), (-.05, z), (r * .55, z), (r, 0), (r * .55, -z))])
        clay.form(lit, rows, glow, twin=twin)
    return edge, frame


def fan(clay, part, bones, up, tones, thick=.05, spine=None, wide=.07, sag=.12, over=.12, twin=False, glow=None, slim=.70):
    """a fin of spines: bones = the lines of the spines in their order, each from root to tip, skin between every two of them in one closed piece whose edge hangs in by `sag`.
    tones = the skin from the root outwards, spine = tones of the spines, wide = half the width of one at its root, slim = how much of that it has lost at its end, over = how far
    it stands out of the skin, glow = the tone of small lights at the tips"""
    bones = [[A(p, float) for p in q] for q in bones]
    on = lambda q, t: A([np.interp(t * (len(q) - 1), np.arange(len(q)), A(q)[:, i]) for i in range(3)])         # noqa: E731
    n = max(len(tones), max(len(q) for q in bones) - 1)
    for a, b in zip(bones, bones[1:]):
        o = X.unit(np.cross(a[-1] + b[-1] - a[0] - b[0], b[len(b) // 2] - a[len(a) // 2]))
        o = o if o @ A(up, float) > 0 else -o
        rows = []
        for t in np.linspace(0, 1, n + 1):
            p, q = on(a, t), on(b, t)
            m = (p + q) / 2 - ((a[-1] + b[-1]) / 2 - (a[0] + b[0]) / 2) * sag * t
            z = thick * (1 - .55 * t)
            rows.append([p + o * z, m + o * z, q + o * z, q - o * z, m - o * z, p - o * z])
        clay.form(part, rows, [tones[min(len(tones) - 1, i * len(tones) // n)] for i in range(n)], twin=twin, k=len(clay.forms))
    for a in bones if spine else ():
        d = X.unit(a[-1] - a[-2])
        o = X.unit(np.cross(d, np.cross(A(up, float), d)))
        q = a[:-1] + ([(a[0] + a[-1]) / 2] if len(a) == 2 else []) + [a[-1] + d * over * np.linalg.norm(a[-1] - a[0])]
        clay.tube(part, q, [(wide * (1 - slim * i / (len(q) - 1)),) * 2 for i in range(len(q))], o, [spine[min(len(spine) - 1, i * len(spine) // (len(q) - 1))] for i in range(len(q) - 1)] if isinstance(spine, list) else spine, twin=twin)
        if glow:
            spark(clay, part if part.endswith("Glow") else part + "Glow", q[-1] + d * wide, d, o, wide * 1.5, glow, twin)


def spark(clay, part, p, d, o, r, tone, twin=False):
    """a small light in the shape of a drop at the end of a spine"""
    clay.tube(part, [p - d * r * 1.3, p, p + d * r * 1.7], [(r * .5, r * .5), (r, r), (r * .15, r * .15)], o, tone, twin=twin)


def tube(f, line, sizes, up, tones, part=None, twin=True, n=8, cut=.32):
    """clay.tube with places, sizes and directions of a Frame"""
    f.clay.tube(part or f.part, [f.at(p) for p in line], [(a * f.k, b * f.k) for a, b in sizes], f.R @ A(up, float), tones, twin=twin, n=n, cut=cut)


def spike(clay, part, path, up, r, tones, twin=False, tip=.16, m=None, full=1.3, flat=1.0):
    """a horn, a claw, a tusk or a thorn in one closed piece along a path, thin at its tip"""
    c = F.curve(path, m) if m else [A(p, float) for p in path]
    t = np.linspace(0, 1, len(c))
    clay.tube(part, c, [(r * max(tip, 1 - q ** full * (1 - tip)), r * flat * max(tip, 1 - q ** full * (1 - tip))) for q in t], up, tones if not isinstance(tones, list) else
              [tones[min(len(tones) - 1, int(i * len(tones) / (len(c) - 1)))] for i in range(len(c) - 1)], twin=twin)


def spot(clay, part, p, out, r, tone, thick=.03, high=1.0, twin=False, up=(0, 0, 1)):
    """a flat eight-sided mark that lies on the surface next to p: a lamp, an eye spot, a nostril. It stands .035 out at least, or it would flicker in the game"""
    o = X.unit(out)
    p, thick = touch(clay, part, p, o), max(thick, .035)
    clay.tube(part, [p - o * (.05 + .10 * r), p + o * thick], [(r, r * high), (r * .90, r * .90 * high)], up, tone, twin=twin)


def mark(f, path, sizes, out, tone, part=None, twin=True, n=8, lift=.04):
    """a stripe that lies on the skin of a Frame's part: every place of the path is brought to the surface along `out`, the stripe stands `lift` out of it; three pieces to a stretch, or it would dip under a bulge"""
    o, s = X.unit(f.R @ A(out, float)), np.linspace(0, len(path) - 1, 3 * len(path) - 2)
    path, sizes = (A([np.interp(s, np.arange(len(path)), A(q, float)[:, i]) for i in range(len(q[0]))]).T for q in (path, sizes))
    tone = [q for q in tone for _ in range(3)] if isinstance(tone, list) else tone
    sizes = [(w * f.k, t * f.k) for w, t in sizes]
    f.clay.tube(part or f.part, [touch(f.clay, f.part, f.at(p), o) + o * (lift - t) for p, (_, t) in zip(path, sizes)], sizes, o, tone, twin=twin, n=n)


def lips(f, tone, gum, rows):
    """K.lips with its gum, but no inner wall lies in one plane with that of the cheek or of the gum: in an open mouth one looks at them"""
    K.lips(f, tone, rows=[(y, (x0 + .016 * (x0 > 0), x1), *q) for y, (x0, x1), *q in rows])
    f.form([(y, (x0 + .034 * (x0 > 0), x1 - .065), z0 - .035, z0 + .03, .01) for y, (x0, x1), z0, _, _ in rows[1:-1]], gum)


def band(p, d, up, size, cols, steps, n=10):
    """a hoop of metal round a limb or a trunk with the same corners as it: p = its middle, d = the way along, size = (half width, half height) there,
    steps = (how far along, how far it stands off), cols = one for each step"""
    d = X.unit(d)
    u = X.unit(A(up, float) - d * (A(up, float) @ d))
    s, a = np.cross(d, u), np.radians(360 / n * (np.arange(n) - .5))
    return X.rings([[A(p, float) + d * t + (s * math.sin(q) * (size[0] + g) + u * math.cos(q) * (size[1] + g)) / math.cos(math.pi / n) for q in a] for t, g in steps], cols, loop=True)


def teeth(f, part, line, count, wide, long, tone, down=(0, 0, -1), out=(1, -.6, 0), flat=.60, lean=0.0, grow=(.62, 1), hook=.10):
    """broad pointed teeth on both sides of a jaw in a Frame, each one closed piece: line = from the corner of the mouth to its middle in front, wide = half the width of the largest,
    grow = the size of the first and the last one, lean = how far they lean outwards, hook = how far the tip bends in"""
    c = F.curve(line, 40)
    far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    for i in range(count):
        at = lambda e: A([np.interp((i + .5 + e) / count * far[-1], far, c[:, j]) for j in range(3)])           # noqa: E731, B023
        p, o = at(0), X.unit(np.cross(at(.4) - at(-.4), (0, 0, 1.0)))
        o = o if o @ A(out, float) > 0 else -o
        k = grow[0] + (grow[1] - grow[0]) * i / max(1, count - 1)
        d, l, w = X.unit(A(down, float) + o * lean), long * k, wide * k
        tube(f, [p - d * .06, p + d * l * .45 + o * hook * .3 * l, p + d * l - o * hook * l], [(w, w * flat), (w * .72, w * flat * .84), (w * .15, w * flat * .22)], o, tone, part=part, n=4)


def jawed(hide, mouth, gum=None, under=None, rows=1, low=None, tip=2, top=None):
    """tones for K.skull (its underside is the roof of the mouth) or K.jaw (its top is the floor): hide = the tone outside, gum = the cut edge at the mouth, under = the side that looks
    down (jaw), low = the lower cut edge, rows = stretches, tip = how many of them stand out before the mouth of a skull, top = the crown and the ridge of a skull"""
    skull = under is None
    q = [gum or hide, hide, top or hide, top or hide, top or hide, hide, gum or hide, mouth] if skull else [low or under, hide, gum or hide, mouth, gum or hide, hide, low or under, under]
    return [q] * (rows - tip) + [[*q[:7], hide]] * tip if skull else [q] * rows


def touch(clay, part, p, way):
    """where a line that comes from outside against `way` through p meets the surface of a part (clay.hit in one step, for the many places on a trunk)"""
    clay.melt()
    p, w, best = A(p, float), X.unit(way), -99.0
    for q in clay.all:
        if q["part"] == part and not q["ghost"]:
            o, d = (p - q["c"]) @ q["R"], w @ q["R"]
            d = np.where(np.abs(d) < 1e-9, 1e-9, d)
            lo, hi = np.minimum((-q["h"] - o) / d, (q["h"] - o) / d).max(), np.maximum((-q["h"] - o) / d, (q["h"] - o) / d).min()
            best = max(best, hi) if hi > lo else best
    for m in clay.forms:
        if m["part"] == part and m["solid"]:
            box = np.vstack(m["rings"])                     # a very short stretch has slanting ends that reach beyond it
            for N, D in clay.sides(m)[1]:
                d, o = N @ w, D - N @ p
                hi = min([a / b for a, b in zip(o, d) if b > 1e-9], default=99)
                lo = max([a / b for a, b in zip(o, d) if b < -1e-9], default=-99)
                if hi > lo and (p + w * hi > box.min(0) - .02).all() and (p + w * hi < box.max(0) + .02).all() and not any(abs(b) <= 1e-9 and a < 0 for a, b in zip(o, d)):
                    best = max(best, hi)
    return p + w * (best if best > -99 else 0)


def comb(clay, part):
    clay.melt()
    return F.Skin([p for q in clay.all if q["part"] == part and q["h"].min() > .06 for p, _, _ in clay.polys(q)] + [p for m in clay.forms if m["part"] == part for p, _, _ in clay.sides(m)[0]])
