"""_heavy: what the heavy beasts and saurians of version B share, from few closed pieces of the kit _blocks.py. All places and sizes come from the creature's carved builder.
horn     a horn, a tooth or a thorn in the frame of a head            line     a neck or a tail, one closed piece for each of its parts
barrel   the trunk along the line of a back, with stripes             bellows  the trunk of a mammoth: closed rings with wide edges
pelt     long hair in calm rows that hang down                        fringe   single locks at given places
pillar   the leg of an elephant with its nails                        strider  the leg of a two-legged saurian              arm      its small arm
elephant skull, cheeks, sockets of the tusks, brow, jaw, ears         tyrant   skull, cheeks, lips, brow, nostrils, open jaw
wing     arm, fingers and skin in closed panes                        crystal  a piece of ice                               blade    a plate of a sail with light in it
round8   the tones of a limb by place: back, sides, belly             surface  where a cloth lies on a body              teeth    a row of teeth
clear    empties the carved parts but for things that stay            frames   the frames of head and jaw                back     the things of the head return
spine    one quill            trotter  a leg with hooves            girdle   a band round a body            dye      a new colour for a part
charged  a horn with light between its pieces                          beak     the horny beak of a ceratops
moved    a head that was built in the middle comes to its own neck"""
import math

import numpy as np

import _blocks as K
from _blocks import A, F, X, Frame


def three(c, up=.18, down=-.30):
    """a colour as the three tones top, side, below"""
    return tuple(tuple(np.clip(X.lighter(A(c, float), t), 0, 255)) for t in (up, 0, down))


def round8(top, side, belly):
    """the tones of the eight sides of a clay.tube whose `up` looks to the back of the animal"""
    return [side, top, top, top, side, side, belly, side]


def clear(b, keep=None, whole=()):
    """empties the carved parts. whole = names of parts that stay as they are, keep = {part: which(middle, colour)}: the hard pieces of a part that stay. What stays on a head waits in
    b.later until back(b), because the step that builds the eyes empties the head"""
    for n, p in b.pet.parts.items():
        if n.startswith("Lid") or n in whole:
            continue
        which = (keep or {}).get(n)
        K.empty(p, which is not None)
        if which:
            X.drop(b, n, lambda m, c: not which(m, c))      # noqa: B023
    b.later = []
    for n in keep or {}:
        p = b.pet.parts[n]
        if n.startswith("Head"):
            b.later.append((n, p.verts, p.faces, p.cols, p.uvs))
            p.verts, p.faces, p.cols, p.uvs, p.seen = [], [], [], [], {}


def back(b):
    for n, verts, faces, cols, uvs in b.later:
        p = b.pet.parts[n]
        k = len(p.verts)
        p.verts, p.faces, p.cols, p.uvs = p.verts + verts, p.faces + [tuple(i + k for i in q) for q in faces], p.cols + cols, p.uvs + uvs


def dye(clay, part, tones):
    """new tones for the closed pieces of a part, one for each stretch from its beginning (the last one for the rest)"""
    for m in clay.forms:
        if m["part"] == part:
            m["tones"] = [tones[min(i, len(tones) - 1)] for i in range(len(m["tones"]))]


def spine(clay, part, p, way, side, long, r, tones, tip=None, light=None):
    """one quill in one closed piece: it swells above its root and ends in a point. tip = the part of its glowing point, light = the colour of that"""
    p, d = A(p, float), X.unit(way)
    at, size = [p, p + d * long * .30, p + d * long * .72, p + d * long], [(r * .80, r * .70), (r, r * .85), (r * .74, r * .62), (r * .06, r * .06)]
    if tip:
        clay.tube(tip, [p + d * long * .70, p + d * long * .76, at[3]], [(r * .70, r * .60), (r * .78, r * .66), size[3]], side, (light,) * 3, cut=.5)
    n = 3 if tip else 4
    clay.tube(part, at[:n], size[:n], side, list(tones[:n - 1]), cut=.5)


def trotter(clay, tag, hip, knee, hock, foot, r, tones, hoof, size=1.0):
    """the leg of a boar: one closed piece with its muscle to the knee, one to the pastern, two halves of a hoof. foot = (x, y, how high it is lifted), r = half size at the hip to the
    side and to the front, at the knee, at the hock; tones = (light, coat, shade), hoof = its tones"""
    light, coat, shade = tones
    L, S, s = "Leg" + tag, "Shin" + tag, 1 if tag[1] == "L" else -1
    h, k, w, f, out = A(hip, float), A(knee, float), A(hock, float), A(foot, float), A((s, 0, 0))
    (a, d), rk, rh = r
    clay.tube(L, [h + (-.12 * s, .10, d * .80), h + (0, .05, d * .10), h * .5 + k * .5, k + (0, 0, rk * .1), k + X.unit(k - h) * rk * .5], [(d * .56, a * .44), (d * 1.02, a), (d * .78, a * .90), (rk * .98, rk * .92), (rk * .66, rk * .62)], out, coat)
    clay.tube(L, [h + (a * .60 * s, .05, d * .52), h + (a * .78 * s, .02, 0), h * .4 + k * .6 + (a * .60 * s, 0, 0), k + (rk * .50 * s, 0, .05)], [(d * .30, a * .10), (d * .68, a * .30), (d * .50, a * .32), (rk * .36, rk * .18)], out, light)
    e, z = w - k, f + (0, .10, .50 * size)
    clay.tube(S, [k - X.unit(e) * rk * .40, k + e * .22, k + e * .72, w, w * .35 + z * .65, z], [(rk * .66, rk * .62), (rk * .92, rk * .86), (rh * 1.02, rh * .98), (rh * 1.12, rh * 1.06), (rh * .86, rh * .84), (rh * 1.10, rh * 1.10)], out,
              [coat, coat, shade, shade, shade])
    for q in (-1, 1):
        clay.tube(S, [f + (q * .17 * size, .10, .58 * size), f + (q * .20 * size, .02, .34 * size), f + (q * .22 * size, -.12 * size, .02)], [(.17 * size, .22 * size), (.19 * size, .28 * size), (.215 * size, .40 * size)], (0, -1, .3), hoof, cut=.4)


def moved(clay, small, R, at, names):
    """what was built in the clay `small` round the middle (a head that is the same on both sides) is turned by R, set at `at` and goes to the parts in names = {part there: part here}"""
    small.melt()
    for m in small.all:
        clay.all.append(dict(m, part=names[m["part"]], c=R @ m["c"] + at, R=R @ m["R"], k=m["k"] + len(clay.all)))
    for m in small.forms:
        clay.forms.append(dict(part=names[m["part"]], rings=[q @ R.T + at for q in m["rings"]], tones=m["tones"], k=m["k"] + len(clay.forms), solid=m["solid"]))
    for rings, n in small.windows:                          # the windows of the eyes, for the shut lids: here both sides, there one is mirrored
        for f in (np.eye(3), K.FLIP):
            clay.windows.append(([A(q, float) @ f @ R.T + at for q in rings], R @ (f @ n)))


def eyeline(b, f, eyes, sight, wide, high, light, part="HeadGlow", R=np.eye(3), at=(0, 0, 0)):
    """a thin line of light between the lids and the eyeball, in the glow part of the head. R, at = as in moved"""
    for s in (1, -1):
        n, m = R @ (f.R @ A(sight, float) * (s, 1, 1)), R @ (f.at(eyes) * (s, 1, 1)) + at
        r = X.unit(np.cross((0, 0, 1.0), n))
        ro = lambda k, z: X.ring_of(10, m + n * z, r, np.cross(n, r), wide * k, high * k)                        # noqa: E731, B023
        b.put(part, X.rings([ro(1.06, -.05), ro(1.06, .03), ro(.96, .03), ro(.96, -.05)], [light], loop=True), studs=False)


def bare(clay, part):
    """the same part without hair, thorns and all that is small: for a band or a cloth that lies on the body itself"""
    clay.melt()
    small = K.Clay()
    small.forms = [m for m in clay.forms if m["part"] == part and m["solid"] and np.ptp(np.vstack(m["rings"]), axis=0).min() > .7]
    return small


def girdle(clay, y, half, cols, thick=.10, off=.03, n=14, z=None, part="Body"):
    """a band laid round the trunk at y, half = half its width, cols = (edge, rim, band): it lies on the farthest places under it -> (Skin, the places on its outside)"""
    clay = bare(clay, part)
    pts, z = [], z if z is not None else np.mean([q[1] for q in clay.edges(part, y - .1, y + .1)])
    for i in range(n):
        d = A((math.sin(2 * math.pi * (i + .5) / n), 0, math.cos(2 * math.pi * (i + .5) / n)))
        pts.append((max((clay.hit(part, (0, y + e, z), d) for e in (-half, half)), key=lambda q: q @ d) * (1, 0, 1) + A((0, y, 0)) + d * off, d))      # noqa: B023
    row = lambda e, g: [p + d * g + (0, e, 0) for p, d in pts]                                                   # noqa: E731
    edge, rim, band = cols
    return X.rings([row(-half, -.12), row(-half, thick), row(-half * .82, thick * 1.5), row(-half * .62, thick * .8), row(half * .62, thick * .8), row(half * .82, thick * 1.5), row(half, thick), row(half, -.12)],
                   [edge, rim, rim, band, rim, rim, edge, edge], loop=True), [(p + d * thick, d) for p, d in pts]


def frames(b, clay, at, k, tilt, hinge, gape, tag=""):
    """the frames of a carved head (its place, size and lean) and of its open jaw"""
    R, J = K.turn((tilt, 0, 0)), K.turn((tilt + gape, 0, 0))
    f = Frame(clay, "Head" + tag, at, R=R, k=k)
    return f, Frame(clay, "Jaw" + tag, f.at(hinge) - J @ A(hinge, float) * k, R=J, k=k)


def teeth(q, part, a, z, n, long, r, tone, up=-1, lean=.0):
    """n teeth from a to z on both sides, long and short ones by turns. up = -1 for the upper jaw, 1 for the lower"""
    a, z = A(a, float), A(z, float)
    for i in range(n):
        p = a + (z - a) * i / max(1, n - 1)
        l = long * (1, .62)[i % 2] * up
        horn(q, (p - (0, 0, .04 * up), p + (.006, -lean, l * .55), p + (0, 0, l)), (0, -1, 0), r, (tone,), part, slim=(1, .78, .14), n=4)


def tools(q, coat):
    """the short hands for a frame: one block in the middle, one on both sides"""
    one = lambda c, h, rot=(0, 0, 0), tone=coat, **k: q.add(c, h, rot, tone, twin=False, **k)                    # noqa: E731
    two = lambda c, h, rot=(0, 0, 0), tone=coat, **k: q.add(c, h, rot, tone, twin=True, **k)                     # noqa: E731
    return one, two


def horn(q, pts, up, r, tones, part=None, twin=True, slim=(1, .86, .66, .42, .14), n=8):
    """one closed piece that gets thinner along pts, in the frame of a head. slim = its size at every place, tones = one for each stretch; n = 4 for teeth and small thorns"""
    s = np.interp(np.linspace(0, 1, len(pts)), np.linspace(0, 1, len(slim)), slim)
    m = len(pts) - 1
    q.clay.tube(part or q.part, [q.at(p) for p in pts], [(r * q.k * w, r * q.k * w) for w in s], q.R @ A(up, float), [tones[min(i * len(tones) // m, len(tones) - 1)] for i in range(m)], twin=twin, n=n)


def line(clay, parts, pts, r, tones, up=(0, 0, 1), wide=1.0, over=.5):
    """a neck or a tail along pts, r = its half size at every place. parts = [(name, first place, last place), ...]: each one closed piece that begins inside the one before,
    tones = one for each stretch (or round8 of them). -> [(middle, along, up, side, half size), ...] of the stretches"""
    pts, got = [A(p, float) for p in pts], []
    for name, i, j in parts:
        p, s, t = pts[i:j + 1], [(r[k] * wide, r[k]) for k in range(i, j + 1)], tones[i:j]
        if i:
            p, s, t = [p[0] - X.unit(p[1] - p[0]) * r[i] * over, *p], [(s[0][0] * .88, s[0][1] * .88), *s], [t[0], *t]
        clay.tube(name, p, s, up, t)
    for k, (a, z) in enumerate(zip(pts, pts[1:])):
        d = X.unit(z - a)
        u = X.unit(A(up, float) - d * (A(up, float) @ d))
        got.append(((a + z) / 2, d, u, np.cross(d, u), (r[k] + r[k + 1]) / 2))
    return got


def barrel(clay, back, radii, tones, stripe=None, broad=.36, part="Body"):
    """a trunk along the line of a back that runs from the hips to the neck, one closed piece. radii = (to the side, up, down), tones = from the ridge round to the belly (six),
    stripe = the tones of the narrow bands between, broad = how much of the way they take. -> [(middle, along, up, wide, high), ...] at the places of the line"""
    got, n = [], len(back)
    back, radii = A(back, float), A(radii, float)
    for i in range(n):
        d = X.unit(back[min(i + 1, n - 1)] - back[max(i - 1, 0)])
        u = np.cross(d, (1.0, 0, 0))
        got.append((back[i] + (u if u[2] > 0 else -u) * (radii[i][1] - radii[i][2]) / 2, d, u if u[2] > 0 else -u, radii[i][0], (radii[i][1] + radii[i][2]) / 2))
    c, d, _, w, h = got[0]                                  # the rump closes in a smaller hoop, not in a wall
    clay.ring(part, c - d * .26 * w, w * .64, h * .64, .16, [tones[2]] * len(tones), -math.degrees(math.atan2(d[2], -d[1])))
    for i in range(n):
        for t, tone in ((0, tones), (1 - broad, stripe))[:2 if stripe and i < n - 1 else 1]:
            c, d, _, w, h = (a * (1 - t) + b * t for a, b in zip(got[i], got[min(i + 1, n - 1)]))
            gap = np.linalg.norm(got[min(i + 1, n - 1)][0] - got[max(i - 1, 0)][0]) / 2
            clay.ring(part, c, w, h, max(.2, gap * .5), tone, -math.degrees(math.atan2(d[2], -d[1])))
    return got


def places(row, ts):
    p = A(row, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    at = lambda t: A([np.interp(np.clip(t, 0, 1) * s[-1], s, p[:, k]) for k in range(3)])                        # noqa: E731
    return s[-1], [(at(t), X.unit(at(t + .04) - at(t - .04))) for t in ts]


def bellows(clay, parts, pts, r, tones, below, wide=.92):
    """the trunk of a mammoth: for each part one closed piece with swellings that have broad edges, no slits between them. parts = [(name, first place, last place, swellings), ...]
    from the root to the tip, r = half size at every place of pts, tones = (upper side, flanks), below = its under side"""
    top, flank = tones
    s = np.linspace(0, 1, len(pts))
    at = lambda t: A([np.interp(t, s, A(pts, float)[:, k]) for k in range(3)])                                  # noqa: E731
    tone = [top, flank, flank, flank, below, flank, flank, flank]
    for name, i0, i1, rings in parts:
        p, w = [], []
        t0, t1 = i0 / (len(pts) - 1), i1 / (len(pts) - 1)
        if i0:
            p, w = [at(t0 - .03)], [np.interp(t0, s, r) * .80]
        for j in range(rings):
            for q, k in ((.0, .90), (.22, 1.05), (.78, 1.05)):
                t = t0 + (t1 - t0) * (j + q) / rings
                p.append(at(t))
                w.append(np.interp(t, s, r) * k)
        t = t1
        p.append(at(t))
        w.append(np.interp(t, s, r) * .90)
        clay.tube(name, p, [(q, q * wide) for q in w], (1, 0, 0), [tone] * (len(p) - 1))


def fringe(clay, part, p, out, long, wide, tones, thick=.075, flow=(0, 0, -1), lift=.10, pieces=3, twin=True, slim=(1, .82, .50)):
    """one lock that hangs from p along `flow` and lies on what is below it"""
    if twin and p[0] < wide * 1.05:                         # the two of a pair meet in the middle: one lies a little higher, or they share a plane and flicker
        m = A((-1.0, 1, 1))
        fringe(clay, part, A(p, float) * m + X.unit(out) * m * .035, X.unit(out) * m, long * .97, wide, tones, thick, A(flow, float) * m, lift, pieces, False, slim)
        twin = False
    o, d = X.unit(out), X.unit(flow)
    share = {3: (0, .42, .76, 1), 2: (0, .60, 1)}[pieces]
    clay.lock(part, [A(p, float) - o * thick + d * long * t + o * lift * math.sin(math.pi * min(.5, t * .8)) for t in share], o, wide, thick, tones[-pieces:],
              slim=slim if pieces == 3 else (slim[0], slim[1] * .84), twin=twin)


def pelt(clay, part, rows, counts, tones, drop, over=.42, thick=.075, lift=.10, pieces=(3, 2), bare=None, back=.10, twin=True, broad=1.12):
    """a coat of long hair. rows = places on the L side where the rows begin, the lowest row first, each from the middle in front to the middle behind; every row falls to the one below
    and `over` past it, the lowest one hangs `drop` (a number, or a number for each place) down. Neighbours overlap and all point one way. counts = locks a row,
    pieces = for the lowest row and for the others, bare(place) = here something lies on the hair and it is not built, back = how much the hair is combed to the tail.
    tones = the locks by turns, as a list: one such set for each row"""
    for r, (row, n) in enumerate(zip(rows, counts)):
        closed = abs(row[0][0]) < .03 and abs(row[-1][0]) < .03
        ts = [(i + .5) / n for i in range(n)] if r % 2 == 0 or not closed else [i / n for i in range(n + 1)]
        whole, spots = places(row, ts)
        below = places(rows[r - 1], ts)[1] if r else None
        for i, (p, t) in enumerate(spots):
            if bare and bare(p):
                continue
            f = (below[i][0] - p) if r else A((0, 0, -1.0)) * (drop(p) if callable(drop) else drop)
            side = X.unit((t[1], -t[0], 0))
            o = X.unit(np.cross(np.cross(f, side), f)) if np.linalg.norm(np.cross(f, side)) > .05 else side
            o = o if o @ side >= 0 else -o
            long = np.linalg.norm(f) + (over if r else 0)
            f = X.unit(f) + A((0, back, 0)) * abs(o[0]) + (A((0, 0, -.22)) if r else 0)
            fringe(clay, part, p + o * .02 * ((i + r) % 2), o, long * (1 + .08 * math.sin(i * 2.4 + r)), whole / n / 2 * broad, (tones[r] if isinstance(tones, list) else tones)[(i + r) % len(tones[r] if isinstance(tones, list) else tones)], thick, f, lift, pieces[min(r, 1)],
                   twin=twin and p[0] > .02)


def pillar(clay, tag, hip, knee, foot, r, tones, nail, angles=(-54, -18, 18, 54), nails=1.0, hairy=None, deep=1.0, lift=0.0):
    """the leg of an elephant, a rhino or a hippo: one closed piece from the shoulder or haunch to the knee with its muscle, one from the knee to the foot, which gets broader to the
    ground, a round of nails. foot = (x, y), tones = (light, coat, shade, sole), hairy = the tone of long hair that hides the upper leg, deep = how far it reaches from front to back,
    lift = how high a raised foot is"""
    light, coat, shade, sole = tones
    L, S, s = "Leg" + tag, "Shin" + tag, 1 if tag[1] == "L" else -1
    h, k, f, out = A(hip, float), A(knee, float), A((*foot, lift), float), A((s, 0, 0))
    z = lambda *q: [(a * r * deep, b * r) for a, b in q]                                                        # noqa: E731
    if hairy:
        clay.tube(L, [h + (-.12 * s, 0, r * .9), h + (-.06 * s, 0, 0), h * .45 + k * .55, k, k - (0, 0, r * .36)], z((.60, .44), (.96, .80), (.90, .82), (.84, .80), (.62, .60)), out, hairy)
    else:
        clay.tube(L, [h + (-.14 * s, .10 * r, r * 1.15), h + (-.05 * s, .04, r * .25), h * .5 + k * .5, k + (0, 0, r * .1), k - (0, 0, r * .4)],
                  z((.62, .40), (1.30, .92), (1.10, .98), (.94, .88), (.70, .68)), out, coat)
        clay.tube(L, [h + (r * .52 * s, .04, r * .75), h + (r * .70 * s, 0, r * .10), h * .42 + k * .58 + (r * .62 * s, 0, 0), k + (r * .56 * s, 0, r * .12)], z((.36, .12), (.86, .34), (.76, .36), (.36, .16)), out, light)
    clay.tube(S, [k + (0, 0, r * .30), k - (0, .02, r * .16), k * .5 + f * .5 + (0, 0, .15), f + (0, 0, .62), f + (0, -.02, .34), f + (0, -.04, .02)],
              z((.66, .64), (.94, .90), (.86, .84), (.92, .90), (1.10, 1.06), (1.16, 1.12)), out, [coat, coat, coat, shade, sole], cut=.42)
    for a in angles:
        d = A((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
        u, v, m = abs(d[0]), abs(d[1]), .42 * r * min(1.12, 1.16 * deep)
        c = f + (0, -.04, 0) + d * (min(1.12 * r / max(u, 1e-6), 1.16 * r * deep / max(v, 1e-6), (1.12 * r + 1.16 * r * deep - m) / (u + v)) - .05)        # on the outline of the foot
        clay.add(S, c + (0, 0, .16), (r * .25 * nails, r * .17, .16 * nails), (-10, 0, a), nail, bev=.05)


def toes(clay, part, x, y, angles, long, w, high, skin, claw, hook=1.0, **k):
    """the toes of a saurian: each one closed piece that swells before its claw, the claw another"""
    for a, q in angles:
        d = A((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
        at = lambda t, z: A((x, y, 0)) + d * long * q * t + (0, 0, z * high)                                     # noqa: E731, B023
        clay.tube(part, [at(-.10, .62), at(.22, .60), at(.52, .44), at(.74, .42), at(.86, .34)], [(w, high * .56), (w * 1.04, high * .56), (w * .90, high * .40), (w * .98, high * .40), (w * .70, high * .28)], (0, 0, 1), skin, **k)
        clay.tube(part, [at(.76, .44), at(.76 + .20 * hook, .56), at(.76 + .36 * hook, .34), at(.76 + .42 * hook, .03)], [(w * .56, high * .24), (w * .50, high * .22), (w * .32, high * .14), (w * .10, high * .04)], (0, 0, 1), claw, n=4, **k)


def strider(clay, tag, hip, knee, hock, foot, r, tones, claw, long=1.5, toe=.21, shield=None):
    """the leg of a saurian that walks on two feet: a thigh like a ham with one great muscle on it, one closed piece from the knee over the calf and the heel to the foot, three toes.
    r = half sizes of the thigh (to the side, to the front), tones = (light, coat, shade, foot), shield = the colour of the front of the shin"""
    light, coat, shade, sole = tones
    L, S, s = "Leg" + tag, "Shin" + tag, 1 if tag[-1] == "L" else -1
    h, k, w, out = A(hip, float), A(knee, float), A(hock, float), A((s, 0, 0))
    rx, ry = r
    d = X.unit(k - h)
    clay.tube(L, [h + (-.10 * s, .14, ry * .72), h + (0, .10, ry * .12), h * .52 + k * .48, k - d * .10, k + d * rx * .42], [(ry * .50, rx * .44), (ry * .98, rx * .90), (ry * .80, rx * .92), (ry * .50, rx * .74), (ry * .34, rx * .52)], out, coat)
    clay.tube(L, [h + (rx * .56 * s, .12, ry * .42), h + (rx * .74 * s, .08, 0), h * .45 + k * .55 + (rx * .70 * s, 0, 0), k + (rx * .56 * s, 0, .02)], [(ry * .30, rx * .12), (ry * .64, rx * .30), (ry * .50, rx * .32), (ry * .22, rx * .16)], out, light)
    e, f = w - k, A((*foot, 0), float)
    n = X.unit(np.cross(out, e))
    n = n if n[1] > 0 else -n                               # to the calf
    tone = [coat, coat, shade, sole, sole]
    if shield:                                              # cross(along, out) looks to the front on one side and to the back on the other
        q = 0 if np.cross(X.unit(e), out) @ n < 0 else 4
        tone = [[shield if i == q else t for i in range(8)] if j in (1, 2) else t for j, t in enumerate(tone)]
    clay.tube(S, [k - X.unit(e) * rx * .34, k + e * .10 + n * rx * .10, k + e * .52 + n * rx * .10, w, w * .45 + f * .55 + (0, .10, .22), f + (0, .06, .26)],
              [(rx * .50, rx * .46), (rx * .74, rx * .64), (rx * .60, rx * .56), (rx * .54, rx * .52), (rx * .48, rx * .50), (rx * .50, rx * .56)], out, tone)
    toes(clay, S, foot[0], foot[1], ((-27, .92), (0, 1), (27, .92)), long, toe, toe * 1.9, sole, claw)
    clay.tube(S, [f + (0, -.16, .20), f + (0, .24, .22), f + (0, .52, .16)], [(toe * 1.5, .20), (toe * 1.5, .20), (toe * .9, .13)], (0, 0, 1), sole)


def arm(clay, part, shoulder, elbow, hand, r, tones, claw, spread=.17, long=.60):
    """the small arm of a tyrant with three long claws, on the L side, with its twin"""
    light, coat, shade = tones
    s, e, w = A(shoulder, float), A(elbow, float), A(hand, float)
    d = X.unit(w - e)
    clay.tube(part, [s + (-.10, .10, r * .9), s, s * .4 + e * .6, e - (0, 0, r * .42)], [(r * .60, r * .50), (r * 1.10, r * .95), (r * .86, r * .82), (r * .60, r * .60)], (1, 0, 0), coat, twin=True)
    clay.tube(part, [e - d * r * .5, e + d * r * .2, w - d * .05, w + d * .16], [(r * .58, r * .56), (r * .72, r * .70), (r * .54, r * .50), (r * .50, r * .74)], (1, 0, 0), [coat, coat, shade], twin=True)
    for i in (-1, 0, 1):
        q = w + d * .08 + (spread * i, 0, 0)
        clay.tube(part, [q, q + d * .24 + (.04 * i, 0, .02), q + d * .36 + (.06 * i, 0, 0)], [(r * .24, r * .30), (r * .25, r * .30), (r * .20, r * .24)], (0, 0, 1), coat, twin=True)
        clay.tube(part, [q + d * .30 + (.05 * i, 0, 0), q + d * (.22 + long * .48) + (.10 * i, 0, .03), q + d * (.22 + long * .82) + (.12 * i, 0, -.12), q + d * (.22 + long * .90) + (.09 * i, 0, -.34)],
                  [(r * .22, r * .20), (r * .20, r * .18), (r * .14, r * .12), (r * .04, r * .04)], (0, 0, 1), claw, twin=True, n=4)


def ear(clay, part, f, root, out, outline, tones, thick=.05, tilt=0):
    """a flap in one closed piece with its hollow laid in: outline = (along the flap, up) in the measures of the head, convex, out = where the hollow looks. It is on the L side, with its twin"""
    coat, inner = tones
    o = X.unit(out)
    x = X.unit(np.cross((0, 0, 1.0), o))
    g = Frame(clay, part, f.at(root), R=f.R @ np.stack([x, -o, np.cross(x, -o)], 1) @ K.turn((0, tilt, 0)), twin=True, k=f.k)
    q = A(outline, float)
    m = q.mean(0)
    row = lambda k, y: [g.at((*(m + (p - m) * k)[:1], y, (m + (p - m) * k)[1])) for p in q]                      # noqa: E731
    clay.form(part, [row(.90, thick * 1.5), row(1, thick * .6), row(1, -thick * .6), row(.88, -thick * 1.5)], coat, twin=True)
    clay.form(part, [row(.74, -thick * .8), row(.72, -thick * 2.0)], inner, twin=True)
    return g


MAMMOTH = dict(                                             # sections as in K.HEADS
    skull=[(.52, -.28, .60, .44, .28, .12), (.28, -.44, .94, .56, .36, .17), (-.06, -.48, 1.08, .60, .38, .19), (-.34, -.46, .98, .58, .35, .17), (-.58, -.38, .64, .47, .31, .13), (-.80, -.30, .34, .37, .28, .11),
           (-.94, -.26, .18, .34, .27, .10)],
    cheek=[(-.74, (.14, .43), -.40, -.06, .06), (-.52, (.16, .60), -.46, .02, .09), (-.18, (.16, .70), -.50, .06, .12), (.14, (.16, .70), -.48, .06, .12), (.40, (.16, .56), -.36, .02, .08)],
    jaw=[(-.02, -.70, -.36, .38, .40, .10), (-.48, -.70, -.40, .31, .33, .09), (-.88, -.73, -.48, .18, .20, .06), (-1.10, -.69, -.53, .09, .10, .03)])
TYRANT = dict(
    skull=[(.52, -.22, .50, .42, .34, .12), (.16, -.30, .67, .56, .42, .15), (-.32, -.28, .67, .54, .38, .14), (-.70, -.20, .57, .43, .28, .11), (-1.10, -.17, .47, .35, .23, .09), (-1.50, -.16, .41, .33, .21, .09),
           (-1.76, -.10, .33, .28, .17, .07)],
    cheek=[(-1.06, (.10, .32), -.18, .04, .05), (-.70, (.10, .57), -.28, .14, .09), (-.20, (.12, .76), -.44, .20, .12), (.16, (.12, .78), -.48, .20, .13), (.46, (.12, .60), -.36, .12, .10)],
    lip=[(-1.77, (.05, .225), -.14, .035, .04), (-1.44, (.08, .355), -.165, .06, .06), (-1.04, (.10, .41), -.21, .02, .07), (-.64, (.10, .51), -.27, -.05, .07), (-.38, (.10, .55), -.31, -.12, .05)],
    jaw=[(-.02, -.68, -.24, .45, .43, .11), (-.50, -.63, -.29, .39, .35, .10), (-1.06, -.57, -.29, .30, .28, .08), (-1.46, -.60, -.25, .25, .23, .08), (-1.63, -.52, -.30, .17, .17, .05)])


def elephant(clay, f, eyes, sight, tones, dark, s=1.10, fall=-18, slant=-16, rows=MAMMOTH):
    """the head of a mammoth: a high dome that falls to the root of the trunk, cheeks, a sheath for each tusk, one brow a side, the pointed jaw in the same frame, two ears.
    eyes, sight = place of the L eye and the way it looks, tones = (light, coat, inside of the ear)"""
    light, coat, inner = tones
    K.skull(f, coat, rows=rows["skull"])
    K.cheeks(f, coat, rows=rows["cheek"])
    clay.tube(f.part, [f.at(p) for p in ((.36, -.26, .0), (.44, -.52, -.24), (.53, -.76, -.50))], [(.17 * f.k, .15 * f.k), (.20 * f.k, .19 * f.k), (.175 * f.k, .175 * f.k)], f.R @ A((1, -.5, .3)), coat, twin=True)
    K.eye_blocks(K.eye_frame(clay, f.part, f.at(eyes), f.R @ sight, coat), coat, light, coat, dark, fall=fall, slant=slant, s=s)
    K.brow(f, light, ((.05, -.90, .27), (.22, -.86, .32), (.50, -.72, .43), (.78, -.34, .54)), .135, .10)
    j = Frame(clay, "Jaw", f.o, R=f.R, k=f.k)
    K.jaw(j, coat, rows=rows["jaw"])
    ear(clay, "EarL", f, (.52, .16, .10), (.52, -.86, .05), ((-.02, .44), (.44, .62), (.86, .40), (.96, -.06), (.76, -.52), (.42, -.76), (.06, -.46)), (coat, inner))
    return j


def tyrant(clay, f, j, eyes, sight, tones, gum, pit, light, s=1.15, fall=-18, slant=-16, rows=TYRANT, long=1.0):
    """the head of a tyrant in two frames, skull and open jaw: the four calls with a deep blunt snout, one heavy brow a side, two nostrils, gums and a tongue of light.
    tones = (light, coat, lids), long = how long the snout is: all of it has to stay in the box of the carved twin, or its front is pressed into one plane"""
    top, coat, lids = tones
    one, two = tools(f, coat)
    K.skull(f, coat, rows=rows["skull"], long=long)
    K.cheeks(f, coat, rows=rows["cheek"])
    K.lips(f, top, rows=rows["lip"], gum=gum, long=long)
    K.jaw(j, coat, rows=rows["jaw"], long=long)
    one((0, -.96 * long, -.172), (.24, .66 * long, .02), (0, 0, 0), gum, bev=0)
    two((.120, -1.785 * long, .165), (.052, .035, .060), (0, 0, 0), pit, bev=0)          # the nostrils, a rim over each
    clay.tube(f.part, [f.at(p) for p in ((.03, -1.69 * long, .315), (.12, -1.750 * long, .275), (.245, -1.69 * long, .235))], [(.06 * f.k, .03 * f.k), (.085 * f.k, .045 * f.k), (.05 * f.k, .03 * f.k)], f.R @ A((0, -.3, 1)), top, twin=True)
    K.eye_blocks(K.eye_frame(clay, f.part, f.at(eyes), f.R @ sight, coat), coat, top, lids, pit, fall=fall, slant=slant, s=s)
    K.brow(f, top, ((.04, -1.20, .44), (.22, -1.00, .50), (.52, -.66, .64), (.80, -.14, .76)), .145, .11)
    j.add((0, -.88 * long, -.285), (.24, .56 * long, .02), tone=gum, bev=0)
    j.add((0, -.66, -.235), (.185, .40, .040), (-3, 0, 0), light, part="JawGlow", bev=0)
    j.add((0, -1.18, -.235), (.135, .18, .035), (7, 0, 0), light, part="JawGlow", bev=0)


def charged(q, path, r, m, gaps, tones, light, twin=False, glow="HeadGlow", grow=2.2, up=(1, 0, 0)):
    """a horn of closed pieces between which light shows: m = into how many stretches the path is cut, gaps = at which of them the light sits, tones = one for each stretch"""
    c = F.curve(path, m)
    w = [r * (1 - (i / m) ** grow) for i in range(m)] + [r * .05]
    cuts = [0, *gaps, m]
    for i, (a, z) in enumerate(zip(cuts, cuts[1:])):
        p, s = [c[k] for k in range(a, z + 1)], [w[k] for k in range(a, z + 1)]
        if i:
            p[0], s[0] = c[a] + (c[a + 1] - c[a]) * .16, w[a]
        for k in range(1 if len(p) == 2 else 0):            # one stretch alone: a middle, so that it does not look like a cone
            p.insert(1, (p[0] + p[1]) / 2)
            s.insert(1, (s[0] + s[1]) / 2 + .04 * r)
        horn(q, p, up, 1.0, [tones[min(a + k, len(tones) - 1)] for k in range(len(p) - 1)], twin=twin, slim=s)
        if i:
            horn(q, [c[a] - (c[a] - c[a - 1]) * .10, c[a] + (c[a + 1] - c[a]) * .24], up, w[a] * .84, ((light,) * 3,), glow, twin=twin, slim=(1, 1))


CERATOPS = dict(
    skull=[(.46, -.32, .46, .50, .38, .12), (.12, -.40, .54, .64, .46, .15), (-.30, -.38, .54, .63, .42, .15), (-.62, -.28, .47, .49, .31, .11), (-.92, -.19, .38, .38, .24, .09), (-1.04, -.15, .32, .33, .20, .07)],
    lip=[(-1.02, (.05, .32), -.24, .0, .05), (-.86, (.08, .40), -.26, .02, .06), (-.62, (.10, .50), -.30, -.04, .07), (-.38, (.12, .56), -.36, -.12, .06)],
    jaw=[(-.08, -.60, -.29, .42, .44, .09), (-.46, -.57, -.29, .39, .41, .08), (-.82, -.53, -.29, .33, .34, .07), (-.96, -.48, -.29, .27, .28, .05)])


def beak(f, j, tones, pit, wide=1.0):
    """the horny beak of a ceratops or an ankylosaur: the upper half in one piece that hooks down over the lower one, a nostril on each side"""
    w = lambda rows: [(y, z0, z1, a * wide, c * wide, k) for y, z0, z1, a, c, k in rows]                         # noqa: E731
    f.form(w([(-.84, -.20, .42, .40, .25, .09), (-1.08, -.22, .36, .36, .22, .09), (-1.30, -.27, .22, .25, .16, .06), (-1.46, -.35, .05, .13, .09, .03), (-1.52, -.42, -.10, .05, .04, .01)]), tones)
    j.form(w([(-.74, -.60, -.26, .37, .37, .08), (-1.02, -.57, -.23, .29, .28, .08), (-1.22, -.47, -.16, .15, .14, .05), (-1.32, -.36, -.12, .06, .06, .02)]), tones)
    side = lambda y, z: wide * float(np.interp(z, (np.interp(-y, (1.08, 1.30), (-.13, -.21)), np.interp(-y, (1.08, 1.30), (.27, .16))), (np.interp(-y, (1.08, 1.30), (.36, .25)), np.interp(-y, (1.08, 1.30), (.22, .16)))))      # noqa: E731
    hole = [(-1.10, .12), (-1.24, .08), (-1.23, .155), (-1.10, .215)]
    f.clay.form(f.part, [[f.at((side(y, z) + h, y, z)) for y, z in hole] for h in (-.04, .028)], pit, twin=True)


def pane(clay, part, one, two, up, tones, thick=.03, billow=.10, hollow=.80, twin=True):
    """the skin of a wing between two fingers (lines of places from the hand outwards) in two closed panes that bulge to the middle; the middle ends at `hollow` of the way, that
    makes the curved edge. tones = from the hand to the edge, one for each stretch"""
    along = lambda p, t: A([np.interp(t, np.linspace(0, 1, len(p)), A(p, float)[:, i]) for i in range(3)])      # noqa: E731
    n = len(tones)
    ts = np.linspace(.02, .97, n + 1)
    a, c = [along(one, t) for t in ts], [along(two, t) for t in ts]
    o = X.unit(np.cross(c[-1] - a[-1], along(one, 1) - along(one, 0) + along(two, 1) - along(two, 0)))
    o = o if o @ A(up, float) > 0 else -o
    m = []
    for t in ts:
        p, q = along(one, t * hollow), along(two, t * hollow)
        m.append((p + q) / 2 + o * billow * np.linalg.norm(q - p))
    for q in (a, c):
        clay.form(part, [[p + o * thick, w + o * thick, w - o * thick, p - o * thick] for p, w in zip(q, m)], list(tones), twin=twin)


def wing(clay, root, elbow, wrist, tips, inner, side, skin, bone, arm=.32, finger=.15, part="WingL", billow=.10):
    """a wing with a skin: two closed pieces for the arm, one for each finger (tips = lines from the wrist outwards), panes between them.
    inner, side = the last two edges, from the elbow and from the shoulder; skin = colours from the hand to the edge, bone = (light, coat, shade). -> the way its upper side looks"""
    light, coat, shade = bone
    root, elbow, wrist = (A(q, float) for q in (root, elbow, wrist))
    out = X.unit(np.cross(A(tips[0][-1], float) - wrist, A(tips[-1][-1], float) - wrist))
    webs = [*zip(tips, tips[1:]), (tips[-1], [wrist, *inner]), (inner, side)]
    for a, c in webs:
        pane(clay, part, a, c, out, skin, billow=billow)
    for a, z, r, tone in ((root, elbow, arm, [shade, coat, coat]), (elbow, wrist, arm * .80, [coat, coat, light])):
        d = X.unit(z - a)
        clay.tube(part, [a - d * r * .5, a + (z - a) * .30, a + (z - a) * .75, z + d * r * .5], [(r * .86, r * .86), (r * 1.10, r * 1.05), (r * .86, r * .84), (r * .78, r * .78)], (0, 1, 0), tone, twin=True)
    clay.tube(part, [elbow - (0, 0, arm), elbow + (.02, .02, 0), elbow + (0, 0, arm)], [(arm * .62, arm * .62), (arm * 1.05, arm * 1.05), (arm * .60, arm * .60)], (0, 1, 0), shade, twin=True)
    for t in tips:
        c = F.curve(t, 4)
        clay.tube(part, c, [(finger * w, finger * w * 1.1) for w in (1, .88, .72, .54, .34)], out, [coat, coat, light, light], twin=True)
    return out


def crystal(clay, part, a, z, r, tones, twin=True):
    """a piece of ice that grows from a to z, in one piece: a shaft that swells and a point"""
    a, z = A(a, float), A(z, float)
    d = X.unit(z - a)
    clay.tube(part, [a, a * .55 + z * .45, a * .28 + z * .72, z], [(r * .78, r * .70), (r, r * .90), (r * .78, r * .70), (r * .10, r * .10)], (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0), list(tones), twin=twin)


def blade(clay, part, glow, p, up, back, long, tones, light, wide=.21, thick=.085, step=True):
    """one plate of a sail in one closed piece that bends to the back, a lower one behind it, a heart of light in it. p = its place on the ridge, step = with the lower one"""
    p, u, t = A(p, float), X.unit(up), X.unit(back)
    s = np.cross(u, t)
    q = [p - u * .14, p + u * long * .30, p + u * long * .60 + t * long * .10, p + u * long * .84 + t * long * .24, p + u * long + t * long * .46]
    size = [(long * wide * w, thick * h) for w, h in ((1.0, 1), (1.0, .9), (.76, .78), (.46, .62), (.10, .3))]
    clay.tube(part, q, size, s, list(tones), cut=.6)
    if step:
        e = p + t * long * wide * .95
        clay.tube(part, [e - u * .18, e + u * long * .22, e + u * long * .40 + t * long * .10, e + u * long * .52 + t * long * .24], [(long * wide * w, thick * h * .84) for w, h in ((.60, 1), (.56, .9), (.36, .7), (.08, .3))], s, list(tones[1:]), cut=.6)
    if glow:
        clay.tube(glow, [p - u * .06, p + u * long * .30, p + u * long * .52 + t * long * .06, p + u * long * .68 + t * long * .15], [(long * wide * w, thick * h) for w, h in ((.42, 1.5), (.46, 1.42), (.30, 1.3), (.05, .9))], s, light, cut=.5)


def surface(clay, part, y0, y1, low, off=.0, apart=.42):
    """(x, z) of the outline of a part between two places along the body, `off` further out: for a cloth that lies on its hair. Its corners are at least `apart` from each other"""
    got = [(abs(x) + off * abs(x) / max(.3, math.hypot(x, .8)), z + off) for x, z in clay.edges(part, y0, y1) if z > low]
    side, row = max(x for x, _ in got), []
    for x, z in sorted(got):                                # from the ridge to the flank: what is on the outline of one half
        while len(row) > 1 and (row[-1][0] - row[-2][0]) * (z - row[-2][1]) - (row[-1][1] - row[-2][1]) * (x - row[-2][0]) >= 0:
            row.pop()
        while row and x - row[0][0] < .2 and z > row[0][1]:
            row = []
        row.append((x, z))
    keep = [row[0]]
    for q in row[1:]:
        if math.dist(q, keep[-1]) > apart and q[0] < side - .1:
            keep.append(q)
    keep.append((side, max(z for x, z in got if x > side - .16)))
    return [(x * s, z) for x, z in keep for s in (1, -1)]


def belt(pts, y0, y1, low, off, colour, thick=.06):
    """a strap over a cloth (or a back): pts as from surface, it goes down to `low` on both sides"""
    half = sorted((x, z) for x, z in pts if x > 0)
    half = [(0, half[0][1]), *half, (half[-1][0], low)]
    way = []
    for i, q in enumerate(half):
        a, c = half[max(i - 1, 0)], half[min(i + 1, len(half) - 1)]
        d = X.unit((c[0] - a[0], 0, c[1] - a[1]))
        way.append((-d[2], d[0]))
    row = lambda i, s, t: A((s * (half[i][0] + way[i][0] * t), 0, half[i][1] + (way[i][1] * t if i < len(half) - 1 else 0)))        # noqa: E731
    n = len(half)
    path = [(i, -1) for i in range(n - 1, 0, -1)] + [(i, 1) for i in range(n)]
    return X.rings([[row(i, s, off) + (0, y1, 0), row(i, s, off) + (0, y0, 0), row(i, s, off + thick) + (0, y0, 0), row(i, s, off + thick) + (0, y1, 0)] for i, s in path], [colour])
