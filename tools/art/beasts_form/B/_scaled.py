"""_scaled: what the lizards and serpents of version B have in common, few closed pieces laid with the kit _blocks.py. A creature's own file gives the places and sizes from its
carved builder.
lay      the place on the outside of a part, and the way it looks there: whatever lies on the animal is put on with it
pod      one closed piece along a line with a section of its own (oct = cut corners, trap = flat below and narrower above, dia = a blade with a ridge, sq = a tooth)
spine    a neck, a tail or a coil: one closed piece with the belly in its own colour; bands = it is made of broad rings, each with a cut edge over the next. It gives back its stretches,
         and on these lie scales (one large one a stretch in each row) and blade (thorns and fins)
throat   the plates of a throat or a belly in one closed piece;  scale, scute: single large ones;  sheet: a hood, a fin or a sail, closed, its front and its back in two colours;  web: the same between rays
start, face, eye, nose, tongue: a head from the four calls of the kit and what belongs to it;  trunk: hoops along the line of a body
sprawl   the leg of a lizard that lies low;  temple: the skull behind an eye;  horn, teeth: pointed closed pieces;  under: the tones of a skull or a jaw with another colour below or above"""
import math
from collections import namedtuple

import numpy as np

import _blocks as K
from _blocks import A, F, X, Frame, empty

Step = namedtuple("Step", "i part mid way side up wide high long a z")
SHAPE = {"trap": ((-1, -1), (1, -1), (.66, 1), (-.66, 1)), "dia": ((1, 0), (0, 1), (-1, 0), (0, -1)), "sq": ((-1, -1), (1, -1), (1, 1), (-1, 1))}


# heads in the measures of _blocks.HEADS that several of them have, each with its own wide, high, long
HEADS = {
    "lizard": dict(                                         # salamander, gecko, iguana: a broad flat wedge, the mouth as wide as the skull
        skull=[(.56, -.26, .40, .54, .40, .13), (.12, -.31, .53, .84, .54, .19), (-.36, -.27, .50, .80, .48, .17), (-.72, -.18, .38, .69, .40, .12), (-1.02, -.14, .30, .58, .35, .10), (-1.28, -.12, .24, .45, .28, .09),
               (-1.42, -.06, .18, .31, .20, .06)],
        cheek=[(-.82, (.10, .60), -.20, .04, .07), (-.32, (.10, .91), -.30, .12, .12), (.12, (.10, 1.01), -.35, .15, .15), (.50, (.10, .76), -.24, .10, .10)],
        jaw=[(-.02, -.54, -.22, .60, .72, .14), (-.48, -.52, -.23, .56, .70, .12), (-.88, -.47, -.24, .43, .56, .10), (-1.18, -.42, -.24, .30, .41, .07), (-1.34, -.36, -.27, .18, .25, .04)],
        lip=[(-1.41, (.0, .31), -.17, -.03, .045), (-1.16, (.08, .56), -.205, -.01, .065), (-.78, (.10, .74), -.235, -.03, .07), (-.32, (.12, .90), -.27, -.05, .07), (.04, (.14, .96), -.23, -.04, .06)]),
    "serpent": dict(                                        # eel, serpent, wyrm: a long dragon's wedge, broad behind, the jaw as long as the snout
        skull=[(.60, -.20, .40, .40, .30, .12), (.24, -.27, .55, .62, .42, .17), (-.18, -.26, .56, .62, .40, .16), (-.56, -.19, .43, .50, .30, .12), (-.98, -.15, .32, .385, .24, .09), (-1.38, -.13, .27, .33, .22, .08),
               (-1.66, -.07, .22, .25, .17, .06)],
        cheek=[(-.90, (.10, .42), -.18, .02, .06), (-.42, (.10, .68), -.26, .12, .10), (.04, (.10, .82), -.34, .17, .13), (.44, (.10, .62), -.26, .12, .11)],
        jaw=[(-.04, -.50, -.22, .42, .50, .11), (-.48, -.47, -.23, .38, .46, .10), (-1.0, -.42, -.23, .27, .345, .08), (-1.40, -.40, -.21, .21, .27, .06), (-1.58, -.34, -.25, .13, .17, .04)],
        lip=[(-1.65, (.0, .24), -.165, -.01, .04), (-1.38, (.06, .37), -.195, .02, .06), (-.98, (.09, .425), -.19, .0, .055), (-.52, (.11, .60), -.23, -.04, .06), (-.10, (.13, .74), -.21, -.02, .06)]),
}


def measure(b):
    """keeps the box of the carved twin for reach(); before its parts are emptied"""
    v = np.vstack([A([tuple(q) for q in p.verts]) for p in b.pet.parts.values() if p.kind != "lid" and p.verts])
    b.box = v.min(0), v.max(0)


def start(b, clay, P, k, tilt, gape, hinge, eyes, look, s, size, colour, kept=(), take={}):
    """empties the carved parts but for the lids and the parts in `kept`; take = {part: which(middle, colour)}: of these parts the finely cut pieces stay for which it holds. It sets the frames of head and jaw (their place P, size k, how far the nose points down, how far the jaw is open) and the eyes"""
    measure(b)
    b.kept = {}
    for n, p in b.pet.parts.items():
        if n in take:
            for k_ in ("cols", "faces", "uvs"):
                setattr(p, k_, [q for q, u in zip(getattr(p, k_), list(p.uvs)) if not u])
            X.drop(b, n, lambda m, c: not take[n](m, c))                                                         # noqa: B023
            if n in ("Head", "HeadGlow"):                   # the kit empties these two after the eyes: back() brings the pieces again
                b.kept[n] = F.Skin([A([tuple(p.verts[i]) for i in f]).view(X.Kept) for f in p.faces], [A(c, float) for c in p.cols])
                empty(p)
        elif not n.startswith("Lid") and n not in kept:
            empty(p)
    R, J, hinge = K.turn((tilt, 0, 0)), K.turn((tilt + gape, 0, 0)), A(hinge, float)
    b.head = Frame(clay, "Head", P, R=R, k=k)
    b.jaw = Frame(clay, "Jaw", b.head.at(hinge) - J @ hinge * k, R=J, k=k)
    eye_place(b, b.head, eyes, look, s, size, colour)


def back(b):
    """the things of the head that start() took aside; the first line of a gear()"""
    for n, s in b.kept.items():
        b.put(n, s, studs=False)


def reach(b):
    """the last line of a gear() whose creature stays short of the box of its carved twin: the outermost stretch grows evenly until it touches the box. Without it BM.boxed pulls single
    corners there, and a spike stands on a horn or a claw"""
    parts = list(b.pet.parts.values())
    used = [(p.kind, p.verts[i]) for p in parts for i in {i for f in p.faces for i in f}]
    for ax in range(3):
        for edge, s in ((b.box[0][ax], -1), (b.box[1][ax], 1)):
            end = max(q[ax] * s for kind, q in used if kind != "lid")
            short = edge * s - end
            if short > .02:
                for _, q in used:
                    t = (q[ax] * s - end) / (6 * short) + 1  # 0 where the stretch begins, 1 at its end
                    if t > 0:
                        q[ax] += s * short * t


def face(b, rows, coat, light, gum, maw, chin, wide=1.0, high=1.0, long=1.0, cheek=None, crown=None, below=None):
    """the four calls of a head: skull with the palate below, cheeks, lips with the gum, the jaw with its floor and a chin of another colour. rows = a name in HEADS or own sections,
    crown = another colour for the top of the skull, below = for the jaw"""
    q, k = HEADS[rows] if isinstance(rows, str) else rows, dict(wide=wide, high=high, long=long)
    K.skull(b.head, under(len(q["skull"]) - 1, coat, gum, crown), rows=q["skull"], **k)
    K.cheeks(b.head, cheek or coat, rows=q["cheek"], **k)
    if "lip" in q:
        K.lips(b.head, light, rows=q["lip"], gum=gum, **k)
    K.jaw(b.jaw, under(len(q["jaw"]) - 1, below or coat, chin, maw), rows=q["jaw"], **k)
    y, _, z, _, w, _ = zip(*q["jaw"])
    b.jaw.form([(a * long, ((v - .13) * wide, v * wide), t * high - .05, t * high + .045, .02) for a, t, v in ((y[i], z[i], w[i] - .045) for i in range(1, len(y) - 1))], gum)


def eye(b, clay, eyes, look, s, coat, brow, lid, dark, path, tone, fall=-15, slant=-14, wide=.13, thick=.09, temple_=None):
    """the frame of an eye, the skull behind it, and the brow over it in one piece from the bridge of the nose to the temple"""
    f = b.head
    K.eye_blocks(K.eye_frame(clay, f.part, f.at(eyes), f.R @ look, coat), coat, brow, lid, dark, fall=fall, slant=slant, s=s)
    x, y, z = eyes
    r = .36 * s / f.k
    temple(f, coat, temple_ or ((x * .98, y + 1.05 * r, z), (x * .96, y + 2.3 * r, z + .02), (x * .80, y + 3.7 * r, z - .05)), r)
    if path:
        K.brow(f, tone, path, wide, thick)


def glint(b, clay, eyes, look, s, light):
    """a thin line of light along the lower lid of both eyes"""
    e = K.eye_frame(clay, "HeadGlow", b.head.at(eyes), b.head.R @ look, light)
    pod(clay, "HeadGlow", [e.at(A(p) * s) for p in ((-.26, -.10, -.165), (-.10, -.115, -.195), (.10, -.115, -.195), (.26, -.10, -.165))], [(.018 * s, .022 * s)] * 4, e.R @ A((0, -1.0, 0)), light, "sq", twin=True)


def nose(f, y, x, z, tone, dark, r=.11, front=.0):
    """two rims that grow out of the tip of a snout with a dark hole in each: y = the front of the snout, x, z = the middle of the L hole"""
    f.form([(y + 3.0 * r, (x - r * .7, x + r * .7), z - r, z + r * .55, r * .25), (y + 1.4 * r, (x - r * 1.05, x + r * 1.2), z - r * 1.3, z + r * 1.05, r * .5), (y - .1 * r, (x - r * .95, x + r * 1.05), z - r * 1.1, z + r * .85, r * .45)], tone)
    nostril(f, (x + front, y - .1 * r, z - .03 * r), (r * .55, r * .42), dark)


def nostril(f, at, size, dark, look=(0, -1, 0)):
    """a dark hole on both sides that stands .05 in front of the skin and looks straight ahead: nearer to the skin, or turned to the side, half of it flickers in the game"""
    n, up = f.R @ X.unit(look), f.R @ X.unit((0, look[2], -look[1]))
    x, m, (w, h) = np.cross(up, n), f.at(at), [q * np.linalg.norm(f.at((1, 0, 0)) - f.at((0, 0, 0))) for q in size]
    skin = max(lay(f.clay, f.part, m + x * w * a + up * h * c, n)[0] @ n for a in (-1, 1) for c in (-1, 1))
    m = m + n * (skin - m @ n)
    pod(f.clay, f.part, [m - n * .14, m + n * .05], [(w, h)] * 2, up, dark, "sq", twin=True)


def tongue(j, tone, y0, y1, wide, z=-.19, part=None):
    m = (y0 + y1) / 2
    j.form([(y0, z - .07, z - .01, wide * .9, wide * .78, .025), (m, z - .07, z + .05, wide, wide * .8, .05), (m * .35 + y1 * .65, z - .07, z + .045, wide * .8, wide * .62, .045), (y1, z - .06, z, wide * .42, wide * .32, .025)], tone, part=part)


def trunk(clay, part, line, sizes, tones):
    """hoops along the line of a body from the throat to the rump, each across the line; sizes = (half width, up, down) as the carved builder has them; tones = one row from the back round
    to the belly, or one for each hoop"""
    line = [A(q, float) for q in line]
    for i, (q, (w, up, low)) in enumerate(zip(line, sizes)):
        d = X.unit(X.unit(line[min(i + 1, len(line) - 1)] - (q if i < len(line) - 1 else line[i - 1])) + X.unit(line[max(i, 1)] - line[max(i, 1) - 1]))
        g = math.degrees(math.atan2(d[2], d[1]))
        near = min(np.linalg.norm(line[j] - q) for j in (i - 1, i + 1) if 0 <= j < len(line))
        clay.ring(part, q + K.turn((g, 0, 0)) @ A((0, 0, (up - low) / 2)), w, (up + low) / 2, near * .55, tones[i] if isinstance(tones, list) else tones, g)


def lay(clay, part, p, out):
    """-> (place, direction) where a line that comes from outside against `out` through p first meets `part` (one name or several)"""
    clay.melt()
    names = (part,) if isinstance(part, str) else part
    w = X.unit(out)
    o, best, way = A(p, float) + w * 9, np.inf, None
    mine = [q for q in clay.all if q["part"] in names]
    if mine:
        C, H, R = A([q["c"] for q in mine]), A([q["h"] for q in mine]), A([q["R"] for q in mine])
        s, d = np.einsum("nij,ni->nj", R, o - C), np.einsum("nij,i->nj", R, -w)
        d = np.where(abs(d) < 1e-9, 1e-9, d)
        near, far = np.sort(np.stack([(-H - s) / d, (H - s) / d]), 0)
        t = near.max(1)
        t = np.where((t <= far.min(1)) & (t > 0), t, np.inf)
        k = int(np.argmin(t))
        if np.isfinite(t[k]):
            a = int(np.argmax(near[k]))
            best, way = t[k], R[k][:, a] * -np.sign(d[k][a])
    for m in clay.forms:
        if m["part"] in names:
            for q, n, _ in clay.sides(m)[0]:
                for i in range(1, len(q) - 1):              # by triangles: the faces of a bent tube are not flat
                    v = q[[0, i, i + 1]]
                    g = np.cross(v[1] - v[0], v[2] - v[0])
                    if g @ w > 1e-9:
                        t = (o - v[0]) @ g / (g @ w)
                        e = o - w * t
                        if 0 < t < best and all(np.cross(z - a, e - a) @ g >= -1e-9 for a, z in zip(v, np.roll(v, -1, 0))):
                            best, way = t, n
    assert way is not None, f"nothing of {names} lies under {p}"
    return o - w * best, way


def pod(clay, part, line, sizes, up, tones, shape="oct", cut=.36, twin=False):
    """sizes = (half width across, half thickness towards `up`) at each place, tones = one, or one for each stretch; up may be a list too (not for oct)"""
    line = [A(q, float) for q in line]
    if shape == "oct":
        return clay.tube(part, line, sizes, up, tones, cut=cut, twin=twin)
    rings = []
    for i, (q, (w, t)) in enumerate(zip(line, sizes)):
        d = X.unit(X.unit(line[min(i + 1, len(line) - 1)] - (q if i < len(line) - 1 else line[i - 1])) + X.unit(line[max(i, 1)] - line[max(i, 1) - 1]))
        v = A(up[i] if np.ndim(up) == 2 else up, float)
        u = X.unit(v - d * (v @ d))
        x = np.cross(d, u)
        rings.append([q + x * w * a + u * t * b for a, b in SHAPE[shape]])
    clay.form(part, rings, tones, twin=twin, k=len(clay.all) + len(clay.forms))


def spine(clay, part, path, wide, high, tones, up=(0, 0, 1), bands=0, step=.07, cut=.42, ends=(1, 1)):
    """tones = (back, side, belly), or fn(number of the stretch) -> such three; wide, high = half sizes at the places of the path; up = where the back looks at its beginning, it is carried along the line (or one direction
    for each place). part = a name, or
    [(name, from, to), ...]: then every part is a closed piece that reaches a little into the next one. bands = how many stretches one broad ring has, ends = how far the ends close"""
    path, u, axes, got = [A(q, float) for q in path], X.unit(up[0] if np.ndim(up) == 2 else up), [], []
    m = len(path)
    for i, q in enumerate(path):
        d = X.unit(X.unit(path[min(i + 1, m - 1)] - (q if i < m - 1 else path[i - 1])) + X.unit(path[max(i, 1)] - path[max(i, 1) - 1]))
        u = X.unit(A(up[i], float)) if np.ndim(up) == 2 else u
        u = X.unit(u - d * (u @ d))
        axes.append((d, np.cross(d, u), u))

    def ring(i, k=1.0, back=0.0):
        d, x, v = axes[i]
        w, h = wide[i] * k, high[i] * k
        c = cut * min(w, h)
        return A(X.square(path[i] + d * back, x, v, w, h, c))
    dye = tones if callable(tones) else lambda i: tones
    for name, i0, i1 in ([(part, 0, m - 1)] if isinstance(part, str) else part):
        rings, cols = [], []
        a, z = max(i0 - (0 if i0 == 0 else 1), 0), i1
        ln = np.linalg.norm(path[a + 1] - path[a])
        if ends[0] and a == 0:
            rings.append(ring(a, .72, -.10 * ln))
        for i in range(a, z + 1):
            thin = .84 if i < i0 else 1
            if bands and i > a and i < z and (i - i0) % bands == 0:
                rings += [ring(i, thin, -.02), ring(i, thin * (1 - step), .03)]
            else:
                rings.append(ring(i, thin))
        if ends[1]:
            rings.append(ring(z, .72, .12 * np.linalg.norm(path[z] - path[z - 1])))
        n = len(rings[0])
        for r, s in zip(rings, rings[1:]):                  # which way a face looks tells its colour
            mid, row = (r.mean(0) + s.mean(0)) / 2, []
            at = int(np.argmin([np.linalg.norm((q + r_) / 2 - mid) for q, r_ in zip(path, path[1:])]))
            v, (back, side, belly) = X.unit(axes[at][2] + axes[at + 1][2]), dye(at)
            for i in range(n):
                g = X.unit((r[i] + r[(i + 1) % n] + s[i] + s[(i + 1) % n]) / 4 - mid) @ v
                row.append(back if g > .5 else belly if g < -.5 else side)
            cols.append(row)
        clay.form(name, rings, cols)
        for i in range(i0, i1):
            d = X.unit(path[i + 1] - path[i])
            v = X.unit(axes[i][2] + axes[i + 1][2])
            v = X.unit(v - d * (v @ d))
            got.append(Step(i, name, (path[i] + path[i + 1]) / 2, d, np.cross(d, v), v, (wide[i] + wide[i + 1]) / 2, (high[i] + high[i + 1]) / 2, np.linalg.norm(path[i + 1] - path[i]), path[i], path[i + 1]))
    return got


def skin(q, g, cut=.42):
    """the place on a stretch at g degrees from its back, g > 0 to the side `q.side` -> (place, direction)"""
    s, c, e = math.sin(math.radians(g)), math.cos(math.radians(g)), cut * min(q.wide, q.high)
    r = min(q.wide / max(abs(s), 1e-6), q.high / max(abs(c), 1e-6), (q.wide + q.high - e) / max(abs(s) + abs(c), 1e-6))
    return q.mid + (q.side * s + q.up * c) * r, X.unit(q.side * s / q.wide + q.up * c / q.high)


def scale(clay, part, p, out, flow, wide, long, tone, thick=.07, lift=8, twin=False, tip=.55):
    """one large scale, closed: its root lies in the skin, its free end lies over the next one. wide = half its width"""
    o = X.unit(out)
    d = X.unit(A(flow, float) - o * (A(flow, float) @ o))
    a = math.radians(lift)
    d, o = d * math.cos(a) + o * math.sin(a), o * math.cos(a) - d * math.sin(a)
    p = A(p, float) - o * thick * .8
    pod(clay, part, [p, p + d * long * .62, p + d * long], [(wide * .86, thick * .8), (wide, thick), (wide * tip, thick * .62)], o, tone, "trap", twin=twin)


def scales(clay, q, angles, tone, wide=.36, long=1.35, thick=.07, lift=7, way=1, start=-.55, **k):
    """rows of large scales on one stretch, one at each angle (degrees from its back); they point along the line (way = 1) or against it. wide = half width against the half sizes of the
    stretch, long = against its length, start = where they begin (-.5 = at the beginning of the stretch). tone = one, or fn(angle)"""
    for g in angles:
        p, o = skin(q, g)
        scale(clay, q.part, p + q.way * way * q.long * start, o, q.way * way, wide * (q.wide + q.high) / 2, q.long * long, tone(g) if callable(tone) else tone, thick, lift, **k)


def band(clay, part, on, c, way, wide, tone, span=(-180, 180), n=12, thick=.06, up=(0, 0, 1), lift=.02, twin=False):
    """one closed strip that runs round a limb or a body and lies on it: c = a place inside, way = the line of the limb, span = from which to which degree (0 = `up`), wide = half its width"""
    d = X.unit(way)
    u = X.unit(A(up, float) - d * (A(up, float) @ d))
    got = [lay(clay, on, c, u * math.cos(g) + np.cross(d, u) * math.sin(g)) + (u * math.cos(g) + np.cross(d, u) * math.sin(g),) for g in np.radians(np.linspace(*span, n + 1))]
    pod(clay, part, [p + o * lift for p, _, o in got], [(wide, thick)] * (n + 1), [o for *_, o in got], tone, "trap", twin=twin)


def throat(clay, part, places, outs, wide, tones, thick=.12, bury=.10, twin=False):
    """the plates of a throat or a belly in ONE closed piece like a flight of steps: places = on the skin, from the chin to the tail, outs = where they look, wide = half widths.
    Every stretch is one plate, its free end stands out over the next"""
    line, rings, cols = [A(q, float) for q in places], [], []
    for i, (a, z) in enumerate(zip(line, line[1:])):
        d = X.unit(z - a)
        for e, (q, t) in enumerate(((a + d * .01, .42), (z - d * .015, 1))):
            o = X.unit(A(outs[min(i + e, len(outs) - 1)], float))
            x = X.unit(np.cross(d, o))
            w = wide[i + e] * (.96 if e == 0 else 1)
            rings.append([q + x * w * s + o * h for s, h in ((-1, -bury), (1, -bury), (1, thick * t * .45), (.84, thick * t), (-.84, thick * t), (-1, thick * t * .45))])
            cols.append(tones[i % len(tones)])
    clay.form(part, rings, cols[:-1], twin=twin)


def blade(clay, part, p, up, back, high, wide, thick, tones, glow=None, twin=False, lean=.62, tip=.40):
    """a thorn of a crest: a closed blade with a ridge that bends back; glow = the part that gets its tip (tip = which share of it)"""
    p, u = A(p, float), X.unit(up)
    b = X.unit(A(back, float) - u * (A(back, float) @ u))
    c = F.curve([p + (u * z + b * lean * y) * high for z, y in ((-.16, -.12), (.40, .12), (.78, .52), (1.0, 1.0))], 12)
    x, w = np.cross(u, b), lambda t: (wide * np.interp(t, (0, .35, 1), (1, .84, .10)), thick * np.interp(t, (0, .5, 1), (1, .85, .25)))         # noqa: E731
    at = lambda t: A([np.interp(t, np.linspace(0, 1, 13), c[:, i]) for i in range(3)])                         # noqa: E731
    cuts = [0, .40, 1 - tip, 1]
    if glow:
        pod(clay, part, [at(t) for t in cuts[:3]], [w(t) for t in cuts[:3]], x, list(tones[:2]), "dia", twin=twin)
        pod(clay, glow, [at(t) for t in (cuts[2] - .03, .86, 1)], [(a * 1.03, e * 1.05) for a, e in map(w, (cuts[2] - .03, .86, 1))], x, tones[-1], "dia", twin=twin)
    else:
        pod(clay, part, [at(t) for t in (0, .40, .76, 1)], [w(t) for t in (0, .40, .76, 1)], x, [tones[min(i, len(tones) - 1)] for i in range(3)], "dia", twin=twin)


def scute(clay, part, p, out, back, wide, long, tone, high=.13, twin=True, lift=9):
    """a large plate of bone in the hide, closed: low in front, its keel rises to the back. wide, long = half sizes"""
    o = X.unit(out)
    d = X.unit(A(back, float) - o * (A(back, float) @ o))
    a, p = math.radians(lift), A(p, float)
    d, o = d * math.cos(a) + o * math.sin(a), o * math.cos(a) - d * math.sin(a)
    x = np.cross(d, o)
    ring = lambda y, w, h, t: [p + d * long * y + x * w * wide * s + o * z for s, z in ((-1, -.10), (1, -.10), (1, .02), (t, h), (-t, h), (-1, .02))]      # noqa: E731
    clay.form(part, [ring(-1, .86, high * .35, .60), ring(.55, 1, high, .26), ring(1, .80, high * .80, .22)], tone, twin=twin)


def horn(clay, part, path, up, r, tones, tip=.12, m=6, twin=False, cut=.30, flat=1.0):
    """a horn, a tusk or an antler's arm in one closed piece along a bent line, tones from the root to the tip"""
    c, t = F.curve(path, m), np.linspace(0, 1, m + 1)
    pod(clay, part, c, [(r * (1 - (1 - tip) * q ** 1.25), r * flat * (1 - (1 - tip) * q ** 1.25)) for q in t], up, [tones[min(int(q * len(tones)), len(tones) - 1)] for q in t[:-1]], cut=cut, twin=twin)


def sprawl(clay, tag, h, k, w, foot, tones, s=1.0):
    """the parts Leg<tag> and Shin<tag> of a lizard without the paw, two closed pieces, a muscle on the upper one: h, k, w = hip, elbow or knee, wrist. tones = (light, coat, shade, sole)"""
    light, coat, shade, sole = tones
    L, S, h, k, w = "Leg" + tag, "Shin" + tag, *(A(q, float) for q in (h, k, w))
    x, z = 1 if tag[1] == "L" else -1, lambda *q: [(a * s, b * s) for a, b in q]                              # noqa: E731
    out, d, e = A((x, 0, 0)), X.unit(k - h), w - k
    clay.tube(L, [h - d * .45, h + d * .05, h * .45 + k * .55, k + d * .05, k + d * .34 * s], z((.36, .28), (.55, .42), (.47, .38), (.38, .36), (.22, .22)), (0, 0, 1), coat)
    clay.tube(L, [h - d * .10 + (0, 0, .30 * s), h * .60 + k * .40 + (0, 0, .28 * s), h * .22 + k * .78 + (0, 0, .24 * s)], z((.18, .08), (.38, .18), (.16, .08)), (0, 0, 1), light)
    clay.tube(S, [k - X.unit(e) * .26 * s, k + e * .12, k + e * .55, w + (0, 0, .10), w - (0, 0, .10), A((foot[0], foot[1] + .20, .28))],
              z((.28, .26), (.40, .36), (.29, .27), (.31, .28), (.31, .29), (.30, .28)), out, [coat, coat, shade, sole, sole])


def eye_place(b, f, at, look, s, size, colour):
    """K.eye_place for a frame of the size s and eyes of the size `size` (the creature's EYE): never so wide that the dark ground of the fine eye looks out through the side of its frame"""
    K.eye_place(b, f.at(at), f.R @ look, .385 * s / size, .205 * s, colour)


def hand(clay, part, x, y, way, size, tones, claw, toes=(-62, -31, 0, 31, 62), web=None):
    """a flat hand on the ground, every toe one closed piece that ends in a broad pad (gecko, newt, frog-footed ones). way = degrees the middle toe points outwards, tones = (toe, pad)"""
    s = -1 if part.endswith("R") else 1
    o, tips = A((x, y, 0)), []
    pod(clay, part, [o + (0, .30 * size, .16), o + (0, .06, .24), o + (0, -.22 * size, .22)], [(.22 * size, .12), (.36 * size, .20), (.26 * size, .12)], (0, 0, 1), tones[0])
    for i, a in enumerate(toes):
        g = math.radians(a + way * s)
        d, q = A((math.sin(g), -math.cos(g), 0)), size * (1.0 - .05 * abs(i - (len(toes) - 1) / 2))
        at = lambda t, z: o + d * q * t + (0, 0, z)                                                              # noqa: E731, B023
        pod(clay, part, [at(.10, .22), at(.58, .19), at(.72, .15), at(.96, .14), at(1.12, .10)], [(.13 * size, .11), (.115 * size, .10), (.23 * size, .10), (.215 * size, .095), (.11 * size, .06)], (0, 0, 1),
            [tones[0], tones[0], tones[1], tones[1]], "trap")
        pod(clay, part, [at(1.02, .19), at(1.22, .22), at(1.42, .04)], [(.070 * size, .055), (.055 * size, .05), (.012, .012)], (0, 0, 1), claw, "sq")
        tips.append(at(.80, .10))
    if web:
        for a, z in zip(tips, tips[1:]):
            m = (a + z) / 2
            pod(clay, part, [o * .7 + m * .3 + (0, 0, .06), m * .96 + o * .04 + (0, 0, .02)], [(.10, .05), (np.linalg.norm(z - a) * .46, .035)], (0, 0, 1), web, "trap")


def temple(f, tone, path, r):
    """the closed side of a skull behind an eye: it takes up the back of the eye's frame, that nobody looks into it from behind"""
    pod(f.clay, f.part, [f.at(p) for p in path], [(r * k * f.k, r * k * f.k) for k in np.interp(np.linspace(0, 1, len(path)), (0, .5, 1), (1, .98, .55))], f.R @ A((0, 0, 1.0)), tone, twin=True)


def teeth(q, part, rows, tone, way=-1, other=None):
    """rows = (x, y, z, length, half width) of each tooth on the L side; way = -1: they hang, 1: they stand. Every tooth is one pointed piece. other = {number: tone of its twin on the R side}"""
    for i, (x, y, z, long, r) in enumerate(rows):
        for s in (1, -1):
            t, p, tip = (other or {}).get(i, tone) if s < 0 else tone, A((x * s, y, z), float), A((.10 * s * long, -.10 * long, way * long))
            cuts = ((-.12, 1), (.42, .84), (1, .22)) if long > .20 else ((-.12, 1), (1, .34))
            pod(q.clay, part, [q.at(p + tip * A((v, v * v, v))) for v, _ in cuts], [(r * k * q.k, r * k * q.k) for _, k in cuts], q.R @ A((0, -1.0, 0)), t, "sq")


def sheet(clay, part, grid, out, front, back, thick=.12, step=.045, twin=False):
    """a hood, a fin, a sail: grid[i][j] = places on its front, i along the strips, j across them. Every strip between two j is a closed slab, they share their edges, so nothing gapes; every
    second one stands out by `step`. front, back = a tone or fn(i, j)"""
    g = A(grid, float)
    ni, nj = g.shape[:2]
    nor = np.zeros_like(g)
    for i in range(ni):
        for j in range(nj):
            n = np.cross(g[min(i + 1, ni - 1), j] - g[max(i - 1, 0), j], g[i, min(j + 1, nj - 1)] - g[i, max(j - 1, 0)])
            n = n / max(np.linalg.norm(n), 1e-9)
            nor[i, j] = n if n @ A(out, float) > 0 else -n
    tone = lambda t, i, j: t(i, j) if callable(t) else t                                                       # noqa: E731
    for j in range(nj - 1):
        e = step * (j % 2)
        rings = [[g[i, j] + nor[i, j] * e, g[i, j + 1] + nor[i, j + 1] * e, g[i, j + 1] - nor[i, j + 1] * thick, g[i, j] - nor[i, j] * thick] for i in range(ni)]
        clay.form(part, rings, [[tone(front, i, j), tone(front, i, j), tone(back, i, j), tone(back, i, j)] for i in range(ni - 1)], twin=twin)


def web(clay, part, rays, tones, out, thick=.12, dip=.20, start=0.0, twin=False):
    """closed skins between rays of three places, their outer edge hollow; tones = from the root to the edge, three of them"""
    at = lambda q, t: A([np.interp(t, (0, .5, 1), A(q, float)[:, k]) for k in range(3)])                       # noqa: E731
    for a, z in zip(rays, rays[1:]):
        grid = [[at(a, t), (at(a, t - d) + at(z, t - d)) / 2, at(z, t)] for t, d in ((start, 0), (.36, .02), (.68, .07), (.97, dip))]
        sheet(clay, part, grid, out, lambda i, j: tones[i], lambda i, j: tones[i], thick=thick, step=0, twin=twin)


def under(n, coat, below=None, above=None):
    """the tones for the n stretches of a skull or a jaw: below = the colour of its underside (a palate, a pale chin), above = that of its upper side (the floor of a mouth)"""
    lo, up = below or coat, above or coat
    return [[coat, coat, coat, up, coat, coat, coat, lo] for _ in range(n)]
