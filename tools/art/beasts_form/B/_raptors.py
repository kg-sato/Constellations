"""_raptors: what the walking birds, wyverns and drakes of version B have in common, built with the kit _blocks.py: few closed pieces with wide cut edges. A creature's own file
gives the places (from its carved builder), sizes and tones, and adds only what makes it that creature.
all      start: empties the carved parts, sets the frames of head and jaw and the eyelids. trunk: hoops along any line, standing or lying. plume: one feather or scale in one piece.
         rows: calm rows of them round a trunk. spike: a horn, a thorn, a claw in one piece
birds    beak: a beak in one piece along a line. breast: broad feathers that hang down in front. bird_leg: thigh, trousers, shank, talons. fan: the tail
drakes   spine: a neck or a tail in one piece with a belly of its own colour and thorns. teeth: a row and two fangs. skin: the sheet between two fingers or spines with a clean edge.
         skin_wing: arm, fingers, claws, skins
light    bolt: a zigzag of light over a skin or a flank"""
import math

import numpy as np

import _blocks as K
from _blocks import A, F, X, Frame, empty

SIDE = A((1.0, 0, 0))


def start(b, clay, place, size, tilt, hinge, gape, eyes, look, wide, high, lid, keep=()):
    """place, size, tilt = of the head; hinge, gape = of the jaw; eyes, look = middle of the L eye in the head and where it looks; wide, high = half sizes of its outline;
    keep = parts that stay as they were carved because they are things"""
    for n, p in b.pet.parts.items():
        if not n.startswith("Lid") and n not in keep:
            empty(p)
    clay.shins = any(n.startswith("Shin") for n in b.pet.parts)
    R, J = K.turn((tilt, 0, 0)), K.turn((tilt + gape, 0, 0))
    b.head = Frame(clay, "Head", place, R=R, k=size)
    b.jaw = Frame(clay, "Jaw", b.head.at(hinge) - J @ A(hinge, float) * size, R=J, k=size)
    K.eye_place(b, b.head.at(eyes), R @ look, wide, high, lid)


def eye(clay, f, at, look, coat, lid, pit, shine=None, s=.95, fall=-17, slant=-16, brow=None):
    """an eye in its closed frame; s = its size, not multiplied by that of the head (about .70 of it); shine = a thin line of light at the lower lid, for a creature whose head has no other light"""
    e = K.eye_frame(clay, "Head", f.at(at), f.R @ look, coat)
    K.eye_blocks(e, coat, brow or coat, lid, pit, fall=fall, slant=slant, s=s)
    if shine:
        e.add(A((0, .02, -.135)) * s, A((.22, .05, .022)) * s, (0, slant * .5, 0), (shine,) * 3, part="HeadGlow", bev=0)


def skin_of(clay, part, count=None):
    """the closed pieces of a part as one Skin, for the carved helpers that lay a belt, a strap or a shell on a body: count = only the largest ones"""
    clay.melt()
    m = sorted((m for m in clay.forms if m["part"] == part and m["solid"]), key=lambda m: -np.ptp(np.vstack(m["rings"]), axis=0).prod())[:count]
    q = [p for m in m for p, _, _ in clay.sides(m)[0]]
    return F.Skin(q, [A((255, 255, 255), float)] * len(q))


def way(stations, i):
    """which way the line of the stations runs at one of them"""
    p, q = stations[max(i - 1, 0)], stations[min(i + 1, len(stations) - 1)]
    return X.unit((0, q[0] - p[0], q[1] - p[1]))


def trunk(clay, stations, tones, part="Body"):
    """hoops across a line, they melt into one piece: stations = [(y, z, half its width, half its height), ...]. A bird's line runs from the tail up to the throat, then the first
    tone is the breast; a drake's line runs from the breast to the rump, then the first tone is the back. tones = one set for all hoops, or a list with one for each"""
    for i, (y, z, rx, rz) in enumerate(stations):
        d = way(stations, i)
        long = .5 * max(math.dist((y, z), s[:2]) for s in stations[max(i - 1, 0):i + 2])
        clay.ring(part, (0, y, z), rx, rz, long, tones[i] if isinstance(tones, list) else tones, math.degrees(math.atan2(d[2], d[1])))


def plume(clay, part, p, q, up, wide, tones, thick=.05, bend=0.0, tilt=0.0, full=.62, tip=.52, root=.62, twin=False):
    """a feather or a broad scale in one closed piece from its root p to its tip q: narrow at the root, broadest at `full` of its length, cut off at the tip. tones = root, middle,
    tip (two are enough); bend = how far its middle stands off towards `up`; tilt = degrees about its own quill: one edge of it lies over its neighbour"""
    p, q = A(p, float), A(q, float)
    d = X.unit(q - p)
    u = X.unit(A(up, float) - d * (A(up, float) @ d))
    if tilt:
        u = u * math.cos(math.radians(tilt)) + np.cross(d, u) * math.sin(math.radians(tilt))
    long = np.linalg.norm(q - p)
    steps = ((0, root), (full * .55, .94), (full, 1), (.86, .84), (1, tip)) if len(tones) > 2 else ((0, root), (full, 1), (.84, .86), (1, tip))
    line = [p + (q - p) * t + u * bend * long * math.sin(math.pi * t) for t, _ in steps]
    clay.tube(part, line, [(wide * w, thick * (.6 + .4 * w)) for _, w in steps], u, [tones[0], tones[0], tones[1], tones[2]] if len(tones) > 2 else [tones[0], tones[0], tones[1]], twin=twin, n=4)


def rows(clay, stations, which, count, only, long, tones, back=-1, part="Body", lift=6, off=.0, tip=.55, thick=.05):
    """calm rows of broad feathers or scales over a trunk: which = the stations that get one, the lowest row first; count = how many would go all round; only = (from, to) degrees
    counted from the back to both sides; back = 1: they point along the line of the stations, -1: against it; tones = those of plume() for one row after the other"""
    step = 360 / count
    for r, i in enumerate(which):
        y, z, rx, rz = stations[i]
        d = way(stations, i) * back
        x = X.unit(np.cross(d, (0, 0, 1.0)))
        u = np.cross(x, d)
        for a in np.arange(-180 + step / 2 * (r % 2), 180, step):
            if not only[0] <= abs(a) <= only[1]:
                continue
            g = math.radians(a)
            o = X.unit(x * math.sin(g) / rx + u * math.cos(g) / rz)
            wide = math.radians(step) * math.hypot(rx * math.cos(g), rz * math.sin(g)) / 2 * 1.06
            p = A((0, y, z)) + x * math.sin(g) * (rx + off) + u * math.cos(g) * (rz + off) - d * long * .4 - o * thick
            e = d * math.cos(math.radians(lift)) + o * math.sin(math.radians(lift))
            plume(clay, part, p, p + e * long, o, wide, tones[r % len(tones)], thick, tip=tip, root=.86, tilt=5 if a > 0 else -5)


def hackle(clay, part, c, r, angles, long, wide, tones, out=.20, down=(0, 0, -1), **k):
    """a round of long feathers that fall from a neck: c, r = the middle and the half sizes (across, along) of the round, angles = degrees from the back to the sides, out = how far
    they stand off"""
    for a in angles:
        g = math.radians(a)
        o = A((math.sin(g), math.cos(g), 0))
        p = A(c, float) + o * (r[0], r[1], 0)
        s = (a + 180) % 360 - 180
        plume(clay, part, p, p + X.unit(A(down, float) + o * out) * long, o, wide, tones, **dict(dict(root=.8, tilt=6 if s > .1 else -6 if s < -.1 else 0), **k))


def spike(clay, part, path, r, tones, up=SIDE, slim=None, twin=False, n=4):
    """a horn, a thorn or a claw in one closed piece that runs out thin; n = 8: with cut edges, for the great ones"""
    m = len(path)
    slim = slim or [1 - .80 * (i / (m - 1)) ** 1.25 for i in range(m)]
    clay.tube(part, path, [(r * s, r * s) for s in slim], up, [tones[min(i * len(tones) // (m - 1), len(tones) - 1)] for i in range(m - 1)], twin=twin, n=n)


# ------------------------------------------------------------------------------------------------ birds

def beak(q, line, tones, cut=.36, up=(0, -.4, 1), holes=None):
    """a beak in one piece in the frame q: line = [(y, z, half its width, half its height), ...] from the root to the tip; tones = one for each stretch, or one for all;
    holes = (y, z, half length, half height, tone) of the nostrils: they lie along the side of the beak and stand .04 before it, or they would flicker"""
    n = len(line) - 1
    q.clay.tube(q.part, [q.at((0, y, z)) for y, z, _, _ in line], [(w * q.k, h * q.k) for _, _, w, h in line], q.R @ A(up, float),
                [tones[min(i, len(tones) - 1)] for i in range(n)] if isinstance(tones, list) else tones, cut=cut)
    if holes:
        y, z, long, high, tone = holes
        x = lambda y: np.interp(-y, [-p[0] for p in line], [p[2] for p in line]) - .02                        # noqa: E731
        q.bar((x(y + long), y + long, z), (x(y - long), y - long, z), SIDE, high, .02 + .04 / q.k, tone, twin=True)


def breast(clay, lines, gap, tones, light=None, part="Body", long=.80, tip=.52):
    """a breast of broad feathers that hang straight down, the upper row on the lower one: lines = [(height of the roots, how many), ...], the lowest first, gap = from one to the
    next, tones = those of plume() for one row after the other, light = the tone of the slits between them"""
    for r, (z, count) in enumerate(lines):
        spots = [(i - (count - 1) / 2) * gap for i in range(count)]
        front = lambda x, h: clay.hit(part, (x, -.4, h), (0, -1, 0))[1]                                       # noqa: E731
        ends = [(front(x, z), min(front(x, z - long * .75), front(x, z) + .1)) for x in spots]
        for i, (x, (y0, y1)) in enumerate(zip(spots, ends)):
            p, q = A((x, y0 + .03, z + .06)), A((x, y1 - .07, z - long))
            plume(clay, part, p, q, X.unit((x * .60, -1, 0)), gap * .54, tones[r % len(tones)], .055, tip=tip, root=.86, tilt=-5 if x > 0 else 5 if x < 0 else 0)
            if light and i < count - 1:
                clay.bar(part + "Glow", p + (gap * .5, .05, -.16), q + (gap * .5, .09, .10), (0, -1, 0), .045, .035, light)


def bird_leg(clay, tag, hip, knee, heel, foot, cloth, skin, claw, s=1.0, long=1.02, w=.155, high=.32, count=7, spur=True, shank=.17, fall=.62, lift=0.0, bare=False):
    """a bird's leg in the part Leg<tag>, below the knee in Shin<tag> when the creature has one: cloth = (thigh, feather, its tip), skin = (shade, itself, light), s = how thick the
    thigh is against the hawk's, long, w, high = of the toes, shank = half the width of the shank, fall = how long the trousers are, lift = how
    high the foot hangs above the ground, bare = without trousers"""
    L, side = "Leg" + tag, 1 if tag[-1] == "L" else -1
    S = "Shin" + tag if clay.shins else L
    hip, knee, heel, foot = (A(q, float) for q in (hip, knee, heel, (*foot[:2], lift)))
    out, d = A((side, 0, 0)), knee - hip
    clay.tube(L, [hip + A((-.12 * side, .10, .52)) * s, hip + A((0, .04, .14)) * s, hip + d * .45, knee, knee + d * .12], [(.34 * s, .20 * s), (.60 * s, .44 * s), (.54 * s, .42 * s), (.34 * s, .30 * s), (.24 * s, .20 * s)], out, cloth[0])
    down = X.unit(d) * A((1, .75, 1))
    x = X.unit(np.cross(down, (0, 0, 1.0)))
    x, u = x, np.cross(x, down)
    for r, (t, wide, n) in enumerate(() if bare else ((.66, .40, count), (.20, .56, count))):
        for i in range(n):
            g = 2 * math.pi * (i + .5 * r) / n
            o = X.unit(x * math.sin(g) + u * math.cos(g))
            p = hip + d * t + (x * math.sin(g) * .92 + u * math.cos(g) * 1.06) * wide * s
            plume(clay, L, p, p + (X.unit(down) + o * (.16 if r == 0 else .10)) * fall * s * (1 if r == 0 else 1.12), o, math.pi / n * wide * s * 1.22, cloth[1:], .05, root=.8)
    # the shank in one piece: knee, heel, the scaled front of it as a lighter stripe, the ankle
    clay.tube(S, [knee + (0, 0, .10), knee * .55 + heel * .45, heel + (0, .02, .06), heel * .55 + foot * .45 + (0, 0, .10), foot + (0, .04, .26)],
              [(shank * 1.45, shank * 1.35), (shank * 1.30, shank * 1.20), (shank * 1.35, shank * 1.30), (shank, shank * .98), (shank * 1.10, shank * 1.05)], (0, -1, .2), [skin[0], skin[0], skin[1], skin[1]])
    spike(clay, S, [heel * .80 + foot * .20 + (0, -shank * .55, 0), heel * .5 + foot * .5 + (0, -shank * .90, .05), foot + (0, -shank * .8, .36)], shank * .72, (skin[2],), (0, -1, 0), (.7, 1, .8))
    if spur:
        spike(clay, S, [heel + (0, .10, .02), heel + (0, .40, .05), heel + (0, .60, .28)], .095, (claw,))
    n, m = len(clay.all), len(clay.forms)
    clay.talon(S, foot[0], foot[1], skin[1], claw, long=long, w=w, high=high)
    for q in clay.all[n:]:
        q["c"] = q["c"] + (0, 0, lift)
    for q in clay.forms[m:]:
        q["rings"] = [r + (0, 0, lift) for r in q["rings"]]


def wing(clay, laid, flight, over, lead, under, hide, r=1.0, part="WingL", count=(10, 8, 7, 8), wide=.66):
    """a feathered wing where K.laid has found the long feathers of the carved one: three clear rows behind, one in front, the arm in one piece. flight, over, lead, under = tones
    (most of a feather, its end) of each row, count = how many broad feathers it has, hide = the tone of the arm, r = how thick it is"""
    w, quills = laid
    long_ = [q[:4] for q in quills if q[4] == "feather"]
    K.plumage(clay, part, long_, count[0], flight, wide)
    K.plumage(clay, part, long_, count[1], over, wide, .60, .12 * r, thick=.035)
    K.plumage(clay, part, long_, count[2], lead, wide, .34, .22 * r, thick=.035)
    K.plumage(clay, part, [(p, q, -A(o)) for p, q, o, _ in long_], count[3], under, wide, .52, .11 * r, thick=.03)
    at, elbow, wrist, tip = w["at"], *(A(w[k], float) for k in ("elbow", "wrist", "tip"))
    d = X.unit(elbow - at)
    clay.tube(part, [at - d * .16, at + d * .10, elbow, wrist, wrist * .55 + tip * .45], [(k * r, k * r * .9) for k in (.24, .29, .23, .20, .07)], long_[len(long_) // 2][2], hide, twin=True)


def lay_wing(at, *a, **k):
    """what wing() needs: the carved wing of _hair.wing with these arguments, only its places"""
    one = [(0, (255, 255, 255)), (1, (255, 255, 255))]
    got = K.laid(lambda H: H.wing(at, a[0], one, one, under=one, **k))
    got[0]["at"] = A(at, float)
    return got


def cut(frame, *shapes):
    """finely cut things in the measures of a head: the facet shapes of a carved builder, placed by a Frame"""
    return [(A(q[0], float) @ frame.R.T * frame.k + frame.o, q[1]) for q in shapes]


def fan(clay, spots, tones, short, part="Tail", wide=.96):
    """the tail feathers where K.laid has found those of the carved tail: long ones, the middle one on top, short ones over their roots"""
    mid = len([1 for q in spots if q[4] == "feather"]) // 2
    for i, (p, q, up, w, shape) in enumerate(spots):
        off = i // 2 - mid
        up = X.unit(up)
        if shape == "feather":
            plume(clay, part, p + up * (.05 - .02 * abs(off)), q + up * (.05 - .02 * abs(off)), up, w * wide, tones, .05, tilt=-5 * np.sign(off), full=.72)
        else:
            plume(clay, part, p + up * (.09 - .016 * abs(off)), q + up * (.09 - .016 * abs(off)), up, w * wide, short, .05, tilt=-5 * np.sign(off))


# ------------------------------------------------------------------------------------------------ drakes and wyverns

def spine(clay, part, line, radii, hide, ridge, belly, back=1, flat=.92, thorn=None, skip=0, bands=None):
    """a neck or a tail in one piece along a line: hide, ridge, belly = the tones of its sides, its back and below; back = 1 when the line runs away from the head (a tail), -1 when
    it runs to the head (a neck); flat = its width against its height; bands = a second tone below, in turn with the first; thorn = (height, half its width, tones) for one on
    every stretch, skip = the first stretches without one"""
    line = [A(q, float) for q in line]
    tones = []
    for i in range(len(line) - 1):
        low = bands if bands and i % 2 else belly
        a, z = (low, ridge) if back > 0 else (ridge, low)
        tones.append([a, a if back > 0 else hide, hide, z if back < 0 else hide, z, z if back < 0 else hide, hide, a if back > 0 else hide])
    clay.tube(part, line, [(r, r * flat) for r in radii], SIDE, tones, cut=.50)
    for i, (a, z) in enumerate(zip(line, line[1:])):
        if thorn and i >= skip:
            d, m, r = X.unit(z - a), (a + z) / 2, (radii[i] + radii[i + 1]) / 2
            up = -np.cross(d, X.unit(SIDE - d * d[0])) * back
            q = thorn[0] * (.45 + .55 * r / max(radii))
            clay.tube(part, [m + up * r * .7, m + up * (r + .45 * q) + d * back * .22 * q, m + up * (r + q) + d * back * .66 * q], [(thorn[1], .07), (thorn[1] * .72, .06), (thorn[1] * .18, .03)], np.cross(up, d), list(thorn[2]), n=4)


def drake_leg(clay, tag, h, k, w, foot, tones, s=1.0):
    """the leg of a wyvern on two feet, in the parts Leg<L|R> and Shin<L|R>: the kit's hind leg under another name"""
    n, m = len(clay.all), len(clay.forms)
    clay.leg("H" + tag, h, k, w, foot, tones, s=s, tuft=False)
    for q in clay.all[n:] + clay.forms[m:]:
        q["part"] = q["part"].replace("H" + tag, tag)


def teeth(clay, q, part, line, count, bone, size=.085, fang=.42, down=-1, first=.10, start_=.26):
    """the teeth of one jaw in the frame q along the edge of a lip, on both sides: line = places from the front to the corner; down = -1 for the upper row, 1 for the lower one"""
    line = A(line, float)
    on = lambda t: A([np.interp(t, np.linspace(0, 1, len(line)), line[:, i]) for i in range(3)])                # noqa: E731
    p, k = on(first), q.k
    if fang:
        spike(clay, part, [q.at(p - (0, 0, .05 * down)), q.at(p + (.0, -.04, fang * .5 * down)), q.at(p + (-.015, -.01, fang * down))], .070 * k, (bone,), q.R @ A((0, -1.0, 0)), (1, .74, .18), True)
    for i in range(count):
        t = start_ + (.94 - start_) * i / max(count - 1, 1)
        h = size * (1 - .06 * i)
        spike(clay, part, [q.at(on(t) - (0, 0, .03 * down)), q.at(on(t) + (0, 0, h * 1.9 * down))], .042 * k, (bone,), q.R @ A((0, -1.0, 0)), (1, .42), True)


def skin(clay, part, one, two, up, tones, edge=((0, 1), (.5, .80), (1, 1)), thick=.03, billow=.10, twin=True):
    """the skin between two fingers or spines (lines of places from the hand outwards) in closed sheets, so that its outline is clean: edge = (place between the two, how far the skin
    reaches there); tones = from the hand to the edge, one for each band"""
    n = len(tones)
    along = lambda line, t: A([np.interp(t, np.linspace(0, 1, len(line)), A(line, float)[:, i]) for i in range(3)])       # noqa: E731

    def at(t, u):
        p, q = along(one, t), along(two, t)
        w = X.unit(np.cross(q - p, along(one, .9) + along(two, .9) - along(one, 0) - along(two, 0)))
        w = w if w @ A(up, float) > 0 else -w
        return p + (q - p) * u + w * billow * np.linalg.norm(q - p) * math.sin(math.pi * u) * math.sin(math.pi * min(t, .8)), w
    ts = [.02 + .98 * i / n for i in range(n + 1)]
    for (u0, r0), (u1, r1) in zip(edge, edge[1:]):
        rings = []
        for t in ts:
            (a, v), (c, w) = at(t * r0, u0), at(t * r1, u1)
            rings.append([a + v * thick, c + w * thick, c - w * thick, a - v * thick])
        clay.form(part, rings, list(tones), twin=twin)


def on_skin(one, two, t, u, up, billow=.10):
    """a place on the skin that skin() lays between two fingers, and the way it looks there"""
    along = lambda line, q: A([np.interp(q, np.linspace(0, 1, len(line)), A(line, float)[:, i]) for i in range(3)])       # noqa: E731
    p, q = along(one, t), along(two, t)
    n = X.unit(np.cross(q - p, along(one, .9) + along(two, .9) - along(one, 0) - along(two, 0)))
    n = n if n @ A(up, float) > 0 else -n
    return p + (q - p) * u + n * billow * np.linalg.norm(q - p) * math.sin(math.pi * min(t, .8)) * (1 - abs(2 * u - 1)), n


def bolt(clay, part, pts, n, wide, thick, shine, twin=True):
    """a zigzag of light in one piece, thinner to its end"""
    m = len(pts)
    clay.tube(part, pts, [(wide * q, thick) for q in np.linspace(1, .35, m)], n, shine, twin=twin, n=4)


def skin_wing(clay, root, elbow, wrist, tips, inner, side, tones, hide, claw, r=1.0, edge=((0, 1), (.5, .80), (1, 1)), part="WingL", billow=.10, last=None, nail=.50):
    """a wing of skin; its joints are measured by tools/creature_bones.py, so the places stay those of the carved one. tips = the lines of the fingers from the wrist, inner, side =
    the last two edges of the skin; tones = of the skin from the hand to the edge, hide = (light, coat, shade), claw = tones of a claw from its root, r = how thick the arm is,
    edge, last = the edge of the skins and of the innermost one, nail = how long the claws of the fingers are. Gives back the skins and the way they look"""
    root, elbow, wrist = (A(q, float) for q in (root, elbow, wrist))
    out = X.unit(np.cross(A(tips[1][-1]) - wrist, A(tips[-1][-1]) - wrist))
    skins = [*zip(tips, tips[1:]), (tips[-1], [wrist, *inner]), (inner, side)]
    for i, (a, c) in enumerate(skins):
        skin(clay, part, a, c, out, tones if i < len(skins) - 1 else tones[len(tones) // 3:], (last or edge) if i == len(skins) - 1 else edge, billow=billow)
    d, e = X.unit(elbow - root), X.unit(wrist - elbow)      # upper and lower arm, each with its muscle, one piece from the shoulder to the wrist
    line = [root - d * .20, root + (elbow - root) * .35, elbow - d * .22, elbow + e * .16, elbow + (wrist - elbow) * .40, wrist - e * .10, wrist + e * .22]
    clay.tube(part, line, [(w * r, w * r) for w in (.34, .37, .27, .29, .28, .21, .16)], (0, 1, 0), [hide[2], hide[1], hide[2], hide[1], hide[1], hide[0]], twin=True)
    for t in tips:
        c = F.curve(t, 4)
        clay.tube(part, c, [(w * r, w * r * 1.15) for w in (.135, .115, .10, .075, .05)], out, [hide[0], hide[1], hide[1], hide[1]], twin=True, n=4)
        d = X.unit(c[4] - c[3])
        spike(clay, part, [c[4] - d * .10, c[4] + d * .44 * nail, c[4] + d * nail + (0, 0, -.06)], .085 * r, claw, out, twin=True)
    return skins, out
