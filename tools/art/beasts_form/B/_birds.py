"""_birds: what the birds that fly have in common in version B, all of it from few closed pieces. Places and sizes come from the carved builder of each bird; its own file keeps
only what makes it this bird: skull, beak, bulk, stance, kind of feathers, colours, things.
start     empties the carved parts, sets the frames of head and jaw and the place of the eye
eye       the closed frame of an eye for a bird with a heavy brow. bill: a beak in one piece along a line in the middle plane, straight, bent or hooked. mouth: the lower beak with its floor and tongue. plume: a feather on the head. dish: the face of an owl
trunk     hoops from the rump up to the throat, each with its own tones. neck: a long neck in one piece
quill     one feather in one piece. row: a calm row of broad ones round an oval. breast: rows that hang down in front. ruff: long lances round a neck. streamer: a long tail feather
wing      flight feathers, coverts, the short rows on both sides of the arm and the arm itself, where the carved wing has them. fan: the tail. board: a stiff feather of enamel in bands
thigh, shank, foot    a leg with the feathers of its trousers; foot = the foot in the air or on the ground
girth     the box round a part between two heights, band: a collar or a belt of metal round an oval"""
import math
import os
import sys
import types

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
from _blocks import A, X, Frame, empty  # noqa: E402

ONE = [(0, (255, 255, 255)), (1, (255, 255, 255))]          # a colour for the carved helpers of which only the places are used
ring_of = lambda n, turn=0: np.arange(n) * 360 / n + turn                                                       # noqa: E731
half = lambda n, step, turn=0.0: [(i - (n - 1) / 2 + turn) * step for i in range(n)]                            # noqa: E731


def start(b, clay, m, keep=(), parent="Head"):
    """m = the bird's module with P, HEAD_K, TILT (place, size and lean of the head), EYES, LOOK, LID = (half width, half height, colour); HINGE and GAPE when it has a jaw.
    keep = the carved parts that are things and stay as they are"""
    for n, p in b.pet.parts.items():
        if not n.startswith("Lid") and n not in keep:
            empty(p)
    R = K.turn((m.TILT, 0, 0))
    b.head = Frame(clay, "Head", m.P, R=R, k=m.HEAD_K)
    if hasattr(m, "GAPE"):
        J = R @ K.turn((m.GAPE, 0, 0))
        b.jaw = Frame(clay, "Jaw", b.head.at(m.HINGE) - J @ A(m.HINGE, float) * m.HEAD_K, R=J, k=m.HEAD_K)
    K.eye_place(b, b.head.at(m.EYES), R @ m.LOOK, *m.LID)


# ------------------------------------------------------------------------------------------------ one feather

def quill(clay, part, p, q, up, wide, tones, thick=.05, lift=0, roll=0, bend=0, twin=False, shape=(.50, .86, 1, .94, .38), at=(.22, .55, .80)):
    """clay.vane for the birds: one broad feather in one piece from its root p to its tip q, with a soft ridge and thin edges. tones = (most of it, its end), or (root, middle, end),
    or one for each of its four stretches; bend = how far the tip rises towards `up`, shape = its width at root, `at` and tip"""
    p, q = A(p, float), A(q, float)
    d = X.unit(q - p)
    x = X.unit(np.cross(d, up))
    n, a = np.cross(x, d), math.radians(roll)
    x, n = x * math.cos(a) - n * math.sin(a), n * math.cos(a) + x * math.sin(a)
    rings = []
    for t, w in zip((0, *at, 1), shape):
        c, h = p + (q - p) * t + n * (lift + bend * t * t), thick * (1 - .45 * t)
        rings.append([c - x * wide * w, c + n * h, c + x * wide * w, c - n * h * .6])
    clay.form(part, rings, [tones[i] for i in {1: (0, 0, 0, 0), 2: (0, 0, 0, 1), 3: (0, 1, 1, 2), 4: (0, 1, 2, 3)}[len(tones)]], twin=twin, k=len(clay.all) + len(clay.forms))


def touch(clay, part, p, way, far=2.4, near=.6):
    """clay.hit in one step: where a line that comes from outside against `way` through p meets what is already there of a part; where nothing
    is down to `near` below p it stays p"""
    w, p = X.unit(way), A(p, float)
    pts = p + w * np.arange(far, -near, -.02)[:, None]
    hid = clay.covered(pts, part)
    for m in clay.all:
        if m["part"] == part:
            hid |= (np.abs((pts - m["c"]) @ m["R"]) < m["h"]).all(1)
    return pts[int(np.argmax(hid))] if hid.any() else p


def lay(clay, part, p, q, out, clear=.035):
    """a feather from p to q laid on the skin: its root in it, its tip swung out just so far that it dives into nothing on its way -> (root, tip)"""
    o = X.unit(out)
    p, q = touch(clay, part, p, o) - o * .03, touch(clay, part, q, o) + o * .06
    need = [(((touch(clay, part, p + (q - p) * t, o) - (p + (q - p) * t)) @ o) + clear) / t for t in (.40, .60, .80)]
    return p, q + o * max(0, *need)


def row(clay, part, c, rx, rz, angles, long, tones, way=(0, 1, 0), lift=0, thick=.055, over=1.08, hug=True, **k):
    """a calm row of broad feathers round an oval, as clay.shingle, laid on the skin: c = its middle, rx, rz = about half the sizes of the body there, angles from the top (or, on what
    hangs down, from the back) round to the sides, lift = degrees that they stand off, hug = off for what hangs down free, as the feathers of trousers"""
    c, way = A(c, float), X.unit(way)
    x = X.unit(np.cross(way, (0, 0, 1.0)))
    u = np.cross(x, way)
    step = math.radians(abs(angles[1] - angles[0]))
    laid = []
    for i, g in enumerate(angles):
        a = math.radians(g)
        o = X.unit(x * math.sin(a) / rx + u * math.cos(a) / rz)
        q = c + x * math.sin(a) * rx + u * math.cos(a) * rz
        p, q = lay(clay, part, q, q + way * long, o) if hug else (q - o * thick, q + way * long)
        laid.append((p + o * .012 * (i % 2), q + o * (.012 * (i % 2) + long * math.sin(math.radians(lift))), o, step * math.hypot(rx * math.cos(a), rz * math.sin(a)) / 2 * over))
    for p, q, o, wide in laid:                              # only now: a feather lies on the row below, not on its neighbour
        quill(clay, part, p, q, o, wide, tones, thick, **k)


# ------------------------------------------------------------------------------------------------ head

def eye(f, m, coat, lid, dark, slant=-14, s=1.1):
    """K.eye_blocks without the brow of its own, for a bird whose K.brow lies over the eye: one brow, not two slabs. m = the bird's module"""
    K.eye_blocks(K.eye_frame(f.clay, f.part, f.at(m.EYES), f.R @ m.LOOK, coat), coat, coat, lid, dark, slant=slant, s=s)
    del f.clay.all[-2:]


def path(f, pts, up, wide, thick, tones, slim=(1, .72, .42), twin=True, **k):
    """a lock in the space of a head"""
    f.clay.lock(k.pop("part", f.part), [f.at(p) for p in pts], f.R @ A(up, float), wide * f.k, thick * f.k, tones, slim=slim, twin=twin, **k)


def plume(f, p, way, long, wide, tones, up=(0, -.6, 1), thick=.055, part=None, **k):
    """one large feather on the head: p, way = in the head's space, long and wide in studs"""
    q = f.at(p)
    quill(f.clay, part or f.part, q, q + f.R @ X.unit(way) * long, f.R @ A(up, float), wide, tones, thick, twin=abs(p[0]) > .001, **k)


def bill(f, line, tones, cut=.34, part=None, hole=None):
    """a beak in one closed piece: line = (y, z, half height, half width) from the root to the tip, tones = one for each stretch, hole = about where the L nostril is, and its
    tone: it is laid on the side of the beak and stands .05 out of it"""
    f.clay.tube(part or f.part, [f.at((0, y, z)) for y, z, *_ in line], [(h * f.k, w * f.k) for *_, h, w in line], f.R @ A((1.0, 0, 0)), list(tones), cut=cut)
    if hole:
        side, p = f.R @ A((1.0, 0, 0)), f.at(hole[0])
        out = float((touch(f.clay, part or f.part, p, side, .5 * f.k, .3 * f.k) - p) @ side) + .05
        f.add(hole[0] + A((out / f.k - .03, 0, 0)), (.030, .060, .030), (0, 10, -5), hole[1], twin=True, bev=0)


def mouth(j, rows, tone, floor, tongue, long=(.30, .19)):
    """the lower beak in its own frame, a dark floor and a tongue in it. rows as in K.HEADS, long = half length of floor and tongue"""
    K.jaw(j, tone, rows=rows)
    y0, top, w = rows[0][0] - .16, max(r[2] for r in rows), min(r[4] for r in rows[:2])
    j.add((0, y0 - long[0], top + .004), (w * .72, long[0], .018), tone=floor, bev=0)
    j.add((0, y0 - long[1] - .02, top + .035), (w * .46, long[1], .032), (-3, 0, 0), tongue, bev=.02)


def dish(f, c, rings, tones, n=14, inner=-.025, top=9.0):
    """one half of an owl's face: a shallow bowl round the eye. c = its middle (x, z), rings = (radius, y) from the back edge over the rim to the eye; both halves meet in the middle,
    top = how high it may reach"""
    g = 2 * math.pi * (np.arange(n) + .5) / n
    f.clay.form(f.part, [[f.at((max(c[0] + r * math.cos(a), inner), y + .10 * max(0, c[0] + r * math.cos(a) - .55), min(top, c[1] + r * math.sin(a)))) for a in g] for r, y in rings], list(tones), twin=True)


# ------------------------------------------------------------------------------------------------ trunk

def trunk(clay, hoops, tones, part="Body"):
    """hoops = (y, z, half width, half depth, half length, lean[, own tones]), from the rump up to the throat; the first of the tones is the breast, the last the back"""
    for y, z, rx, rz, long, lean, *own in hoops:
        clay.ring(part, (0, y, z), rx, rz, long, own[0] if own else tones, lean)


def neck(clay, part, line, sizes, tones, **k):
    """a neck along a line in the middle plane, sizes = (half depth, half width)"""
    clay.tube(part, line, sizes, (1, 0, 0), tones, **k)


def breast(clay, rows, long, tones, y0=-.4, wide=.54, light=None, splay=.60, drop=.20, part="Body"):
    """rows = (height, how many, distance), the lowest first: broad feathers that hang straight down on what is there; light = what shines in the slits between them"""
    for r, (z, count, gap) in enumerate(rows):
        laid = [(lay(clay, part, (x, y0, z + drop), (x, y0, z + drop - long), (0, -1, 0)), x) for x in half(count, gap)]
        for i, ((p, low), x) in enumerate(laid):
            o = A((0, -.012 * (i % 2), 0))
            quill(clay, part, p + o, low + o, X.unit((x * splay, -1, 0)), gap * wide, tones[r % len(tones)], .055)
            if light and i < count - 1:
                clay.bar(part + "Glow", p + (gap * .5, .05, -.10), low + (gap * .5, .09, .06), (0, -1, 0), .050, .035, light)


def ruff(clay, c, rx, rz, angles, long, wide, tones, lean=0, flare=(.10, .30, -.05), thick=.07, part="Body", slim=(1, .92, .60), every=.88):
    """a round of long lance feathers that hang from an oval round the neck, each in one piece. angles = degrees from the breast (0) round to the L side, lean = how much higher
    the oval lies behind, flare = how far each stretch stands off, every = the length of every second one"""
    T = K.turn((lean, 0, 0))
    down = T @ A((0, 0, -1.0))
    for i, g in enumerate(angles):
        a = math.radians(g)
        o = T @ X.unit((math.sin(a) / rx, -math.cos(a) / rz, 0))
        k = every if i % 2 else 1
        p = [A(c, float) + T @ A((math.sin(a) * rx, -math.cos(a) * rz, 0)) - o * thick * (.8 + .5 * (i % 2))]
        for e, share in zip(flare, (.42, .34, .30)):
            p.append(p[-1] + X.unit(down + o * e) * long * k * share)
        clay.lock(part, p, o, wide, thick, tones, slim=slim)


def streamer(clay, part, line, wide, tones, up, leaf=1.5, twin=True):
    """a long tail feather along a line that ends in a broad leaf"""
    n = len(line)
    s = np.interp(np.linspace(0, 1, n), (0, .55, .82, 1), (.62, .72, leaf, .34))
    clay.tube(part, line, [(wide * q, .055) for q in s], up, tones, twin=twin, n=4)


# ------------------------------------------------------------------------------------------------ wings and tail

def plumage(clay, part, quills, n, tones, shape=(.50, .86, 1, .94, .38), **k):
    """K.plumage with feathers of as many tones as one likes and of any shape"""
    K.plumage(types.SimpleNamespace(vane=lambda part, p, q, up, wide, thick, tones, lift, roll, twin: quill(clay, part, p, q, up, wide, tones, thick, lift, roll, twin=twin, shape=shape)), part, quills, n, tones, **k)


def wing(clay, make, tones, arm=.22, tall=(), n=(11, 9, 7, 9, 7), part="WingL", twin=True, thick=.055, shoulder=True, shape=(.50, .86, 1, .94, .38), wide=.66):
    """a wing in clear rows of broad feathers. make = the call of the carved wing, tones = {flight, over, lead: the side the flight feathers show; under, front: the other side; arm}, a
    row without tones is left out; the short rows have one tone each (coloured ends look like scales). n = how many feathers these rows have, tall = how much longer the first flight feathers become, shape, wide = of the long feathers
    (pointed for a falcon, blunt and broad for a round wing), arm = how thick the bones are
    -> shoulder, elbow, wrist, tip of the carved wing, its long feathers and the side that they show"""
    w, quills = K.laid(make)
    long_ = [(p, q, up) for p, q, up, _, shape in quills if shape == "feather"]
    long_ = [(p, p + (q - p) * (tall[i] if i < len(tall) else 1), up) for i, (p, q, up) in enumerate(long_)]
    root, elbow, wrist, tip, up0 = *(A(q, float) for q in (long_[-1][0], w["elbow"], w["wrist"], w["tip"])), long_[0][2]
    turned = [(p, q, -up) for p, q, up in long_]
    for (name, row_, long, lift), m in zip((("flight", long_, 1, 0), ("over", long_, .60, .12), ("lead", long_, .34, .23), ("under", turned, .54, .12), ("front", turned, .30, .23)), n):
        if name in tones:
            plumage(clay, part, row_, m, tones[name], long=long, lift=lift, thick=thick * (.6 if lift else 1), twin=twin, **({} if lift else dict(shape=shape, wide=wide)))
    clay.tube(part, [root - (elbow - root) * .16, root * .75 + elbow * .25, elbow, wrist, wrist * .5 + tip * .5], [(arm * 1.1, arm), (arm * 1.4, arm * 1.2), (arm * 1.05, arm * .95), (arm * .85, arm * .8), (arm * .3, arm * .3)], up0, tones["arm"], twin=twin)
    d = X.unit(long_[-1][1] - long_[-1][0])                 # broad feathers lie over the thick first bone on both sides
    for side, tone in ((1, tones.get("lead", tones.get("over"))), (-1, tones.get("front", tones.get("under")))):
        for i, t in enumerate((.88, .46) if tone and shoulder else ()):
            p = root + (elbow - root) * t
            quill(clay, part, p - d * arm * 1.4, p + d * arm * 3.4, up0 * side, arm * 1.5, tone, thick, arm * 1.05 + .03 + .02 * i, twin=twin)
    return dict(root=root, elbow=elbow, wrist=wrist, tip=tip, long=long_, up=up0)


def fan(clay, make, tones, cover=None, wide=(1.0, .95), part="Tail", thick=.055, **k):
    """the tail where the carved one has its feathers: the middle one on top, short ones over the roots"""
    _, quills = K.laid(make)
    n = sum(q[4] == "feather" for q in quills)
    for i, (p, q, up, w, shape) in enumerate(quills):
        away = abs(i // 2 - (n - 1) / 2)
        if shape == "feather":
            quill(clay, part, p, q, up, w * wide[0], tones, thick, .06 - .022 * away, **k)
        elif cover:
            quill(clay, part, p, q, up, w * wide[1], cover, thick, .13 - .022 * away)


def board(clay, part, p, q, up, wide, bands, thick=.06, frame=None, point=.5, twin=False):
    """a stiff feather of enamel or a strip of stiff cloth from p to q in one piece with bands of colour. wide = half its width at p and at q, bands = (how far along, tone), the last one
    ends at 1, point = its width at the very end, frame = the tone of a thinner plate behind it that shows as a rim"""
    p, q = A(p, float), A(q, float)
    ts, tones = [0.0], []
    for t, tone in bands:
        if t > .86 and ts[-1] < .84:                        # the end narrows
            ts.append(.86)
            tones.append(tone)
        ts.append(t)
        tones.append(tone)
    w = lambda t: np.interp(t, (0, 1), wide) * np.interp(t, (0, .86, 1), (1, 1, point))                         # noqa: E731
    k = .82 if frame else 1
    clay.tube(part, [p + (q - p) * (.02 + .955 * t if frame else t) for t in ts], [(w(t) * k, thick) for t in ts], up, tones, twin=twin, n=8 if not frame else 4)
    if frame:
        clay.tube(part, [p + (q - p) * t for t in (0, .86, 1)], [(w(t), thick * .55) for t in (0, .86, 1)], up, frame, twin=twin, n=8)


# ------------------------------------------------------------------------------------------------ legs

def thigh(clay, L, s, hip, knee, size, coat, rows=(), lift=4, n=6):
    """the thigh in one piece with its trousers: s = 1 on the L side, size = (half depth, half width) at its thickest, rows = (where on the line from hip to knee, half width, how long, tones)"""
    hip, knee = A(hip, float), A(knee, float)
    d, w = size
    e = knee - hip
    clay.tube(L, [hip - e * .34 + (-.12 * s, .10, 0), hip - e * .06, hip + e * .42, knee, knee + e * .16], [(d * .62, w * .55), (d, w), (d * .96, w * .94), (d * .66, w * .68), (d * .44, w * .46)], (s, 0, 0), coat)
    way = X.unit(e) * A((1, .75, 1))
    for r, (t, wide, long, tones) in enumerate(rows):
        row(clay, L, hip + e * t, wide, wide * 1.12, ring_of(n, 180 / n * (r % 2)), long, tones, way, lift=lift, hug=False)


def shank(clay, L, s, line, r, tones, scales=None, count=4):
    """the bare leg below the trousers in one piece, line = knee, heel, foot; scales = the tone of broad scales down its front"""
    k, h, f = (A(q, float) for q in line)
    clay.tube(L, [k, h - (h - k) * .18, h + (f - h) * .14, h + (f - h) * .60, f], [(r * 1.25, r * 1.15), (r * 1.2, r * 1.1), (r * 1.15, r * 1.1), (r * .92, r * .90), (r * 1.15, r * 1.1)], (s, 0, 0), tones)
    if scales:
        front = X.unit(np.cross((1.0, 0, 0), f - h))
        front = front if front[1] < 0 else -front
        for i in range(count):
            p = h + (f - h) * (.16 + .74 * i / count) + front * r * .86
            quill(clay, L, p, p + X.unit(f - h) * r * 1.9, front, r * .86, (scales,), .05, .012 * (count - i))


def foot(clay, part, at, skin, claw, rot=(0, 0, 0), long=1.0, w=.15, high=.30, toes=((-30, .92), (0, 1), (30, .92), (180, .58)), hook=1.0, web=None):
    """a bird's foot at any place, turned as a whole: a pad, every toe in one piece with its knuckle, a claw that hooks into the ground. hook = how large the claws are, web = the tone of
    a skin between the front toes"""
    R, o = K.turn(rot), A(at, float)
    put = lambda p: R @ A(p, float) + o                                                                         # noqa: E731
    clay.tube(part, [put((0, w * .8, high * 1.5)), put((0, w * .3, high * .95)), put((0, -w * .6, high * .50))], [(w * 1.25, w * 1.2), (w * 1.7, w * 1.6), (w * 1.5, w * 1.1)], R @ A((0, -.6, 1.0)), skin)
    for i, (a, q) in enumerate(toes):                       # every toe rises a little less than the one before: tops in one plane would flicker
        d, l = A((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)), long * q
        to = lambda t, z: put(d * l * t + (0, 0, z * high))                                                     # noqa: E731, B023
        clay.tube(part, [to(.0, .80 - .07 * i), to(.30, .78 - .07 * i), to(.50, .66), to(.68, .46), to(.86, .44)], [(w, high * .44), (w * 1.02, high * .46), (w * 1.12, high * .50), (w, high * .42), (w * .86, high * .36)], R @ A((0, 0, 1.0)), skin)
        clay.lock(part, [to(.78, .52), to(.78 + .18 * hook, .72), to(.78 + .32 * hook, .46), to(.78 + .38 * hook, .05)], R @ A((0, 0, 1.0)), w * .72 * hook ** .5, high * .28 * hook ** .5, (claw,), slim=(1, .80, .50))
    if web:
        front = [d for a, _ in toes if abs(a) < 90 for d in [A((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))]]
        for a, z in zip(front, front[1:]):
            quill(clay, part, put((0, 0, high * .42)), put((a + z) / 2 * long * .74 + (0, 0, high * .22)), R @ A((0, 0, 1.0)), float(np.linalg.norm(a - z)) * long * .40, (web,), .05, shape=(.20, .45, .85, 1, .80))


# ------------------------------------------------------------------------------------------------ for the things

def girth(clay, part, z0, z1):
    """the box round a part between two heights -> (x0, y0), (x1, y1)"""
    clay.melt()
    got = []
    for m in clay.all:
        if m["part"] == part:
            k = A([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in np.linspace(-1, 1, 9)] + [(x, y, z) for x in (-1, 1) for y in np.linspace(-1, 1, 9) for z in (-1, 1)], float) * m["h"]
            got += [q[:2] for q in k @ m["R"].T + m["c"] if z0 < q[2] < z1]
    for m in clay.forms:
        if m["part"] == part:
            for a, z in zip(m["rings"], m["rings"][1:]):
                got += [q[:2] for t in np.linspace(0, 1, 9) for q in a * (1 - t) + z * t if z0 < q[2] < z1]
    return A(got).min(0), A(got).max(0)


def band(c, rx, ry, lean, high, body, trim, thick=.08, n=12):
    """a collar or a belt round an oval that lies level, tipped by `lean` degrees (its back higher): a strap with a rim above and below -> Skin. body, trim = names or tones of _fine.METAL"""
    T = K.turn((lean, 0, 0))
    d, m, _ = X.tones(body)
    dt, mt, lt = X.tones(trim)
    ro = lambda g, z: [A(c, float) + T @ A((q[0], q[1], z)) for q in X.ring_of(n, A((0, 0, 0.0)), A((1.0, 0, 0)), A((0, 1.0, 0)), rx + g, ry + g)]        # noqa: E731
    h, r, t = high / 2, high * .20, thick
    return X.rings([ro(-.06, -h), ro(t * 1.4, -h), ro(t * 1.4, -h + r), ro(t, -h + r), ro(t, h - r), ro(t * 1.4, h - r), ro(t * 1.4, h), ro(-.06, h)], [dt, mt, lt, m, lt, mt, lt, d], loop=True)


def hoop(at, way, r, high, thick, metal="gold", n=10):
    """a plain ring of metal round a neck or a shank -> Skin"""
    d, m, l = X.tones(metal)
    return X.rings(*X.turned(at, way, [(-high, r - .05), (-high, r + thick * .7), (-high * .5, r + thick), (high * .5, r + thick), (high, r + thick * .7), (high, r - .05)], [d, l, m, l, d, d], n), loop=True)


def lit(b, f, m, light, size=(1.10, 1.24)):
    """a thin ring of light round each iris, in HeadGlow"""
    n = f.R @ m.LOOK
    for s in (1, -1):
        o, q = f.at(m.EYES) * (s, 1, 1), n * (s, 1, 1)
        x = X.unit(np.cross((0, 0, 1.0), q))
        u, r = np.cross(q, x), m.LID[1] * .82
        b.put("HeadGlow", X.rings([X.ring_of(8, o + q * d, x, u, r * k) for k, d in ((size[0], -.04), (size[0], .030), (size[1], .022), (size[1], -.04))], [light], loop=True), studs=False)
