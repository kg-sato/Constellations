"""_birds: what the birds that fly have in common in version B, all of it laid from blocks. Places and sizes come from the carved builder of each bird; its own file keeps only
what makes it this bird: head, bulk, stance, kind of feathers, colours, things.
start    empties the carved parts, sets the frames of head and jaw and the place of the eye
beak     a bill along a line of (y, z, half width, half height): blocks, a ridge on top, lit edges, nostrils. path: a lock of feathers or a brow in the head's own space
disc     the round face of an owl: two rounds of rays about each eye
trunk    hoops from the tail up to the throat. cloak: calm rows of broad feathers over back and flanks. breast: rows that hang down in front. ruff: a round of long lance feathers
wing     flight feathers, coverts, the short rows on both sides of the arm, bones and joints, where the carved wing has them. fan: the tail
thigh, shank    a leg with its trousers; the foot is clay.talon
girth    the box round a part between two heights, for bands"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
from _blocks import A, X, Frame, empty  # noqa: E402

LONG3, LONG2 = ((0, .50, 1), (.45, .80, .94), (.76, 1, .56)), ((0, .74, 1), (.68, 1, .60))
ring_of = lambda n, turn=0: np.arange(n) * 360 / n + turn                                                       # noqa: E731
half = lambda n, step, turn=0.0: [(i - (n - 1) / 2 + turn) * step for i in range(n)]                            # noqa: E731


def start(b, clay, m, keep=()):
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


# ------------------------------------------------------------------------------------------------ head

def path(f, pts, up, wide, thick, tones, slim=(1, .72, .42), twin=True, **k):
    """a lock in the space of a head"""
    f.clay.lock(k.pop("part", f.part), [f.at(p) for p in pts], f.R @ A(up, float), wide * f.k, thick * f.k, tones, slim=slim, twin=twin, **k)


def plume(f, p, way, long, wide, tones, up=(0, -.6, 1), shaft=None, thick=.035, steps=((0, .55, 1), (.50, .84, .86), (.80, 1, .52)), **k):
    """one large feather on the head: p, way = in the head's space, long and wide in studs"""
    q = f.at(p)
    f.clay.feather(f.part, q, q + f.R @ X.unit(way) * long, f.R @ A(up, float), wide, thick, tones, steps, shaft, twin=p[0] > 0, **k)


def beak(f, line, skin, ridge, edge, hole=None, bev=.05, crest=(.34, .22)):
    """line = (y, z, half width, half height) from the root to the tip, skin = one tone for each piece, ridge and edge = tones, hole = (x, y, z) of the L nostril and its tone,
    crest = how wide and thick the ridge is against the bill"""
    for i, (p, q) in enumerate(zip(line, line[1:])):
        w, h = (p[2] + q[2]) / 2, (p[3] + q[3]) / 2
        a, z = A((0, *p[:2]), float), A((0, *q[:2]), float)
        cut = (-.12 if i else 0, 1)
        f.bar(a, z, (0, 0, 1), w, h, skin[min(i, len(skin) - 1)], twin=False, bev=bev, cut=cut)
        n = f.R.T @ np.cross((1.0, 0, 0), f.R @ X.unit(z - a))
        n = n if n[2] > 0 else -n
        if ridge:
            f.bar(a + n * h, z + n * h * .98, (0, 0, 1), w * crest[0], h * crest[1], ridge, twin=False, cut=cut)
        if edge:
            f.bar(a + (w * .92, 0, 0) - n * h * .80, z + (w * .90, 0, 0) - n * h * .80, (1, 0, 0), h * .17, w * .16, edge, twin=True, cut=cut)
    if hole:
        f.add(hole[0], (.035, .055, .030), (0, 14, -6), hole[1], twin=True, bev=0)


def disc(f, eye, rounds, turn_out=8):
    """the face of an owl. rounds = (degrees from the side, 0, up to 90 on top; how far from the eye they begin; how long; half width; tones; how far before the skull), the lowest first"""
    for angles, near, long, wide, tones, off in rounds:
        for i, g in enumerate(angles):
            a = math.radians(g)
            d = A((math.cos(a), math.sin(math.radians(turn_out)), math.sin(a)))
            p = A(eye, float) + A((d[0], 0, d[2])) * near + (0, .05 - off - .012 * (i % 2), 0)
            f.clay.feather(f.part, f.at(p), f.at(p + X.unit(d) * long * (1 - .07 * (i % 2))), f.R @ A((.25 * d[0], -1, 0)), wide * f.k, .045, tones, LONG2 if len(tones) < 3 else ((0, .52, .84), (.46, .80, 1), (.74, 1, .74)), twin=True)


# ------------------------------------------------------------------------------------------------ trunk

def trunk(clay, hoops, tones, core=None, **k):
    """hoops = (y, z, half width, half depth, half length, lean), from the rump up; the first of the tones is the breast"""
    if core:
        clay.add("Body", *core, bev=0)
    for y, z, rx, rz, long, lean in hoops:
        clay.ring("Body", (0, y, z), rx, rz, long, tones, lean, **k)


def cloak(clay, rows, part="Body", **k):
    """rows = (y, z, half width, half depth, way, how many, step in degrees, how long, tones), the lowest first; they are counted from the back round to the flanks"""
    for r, (y, z, rx, rz, way, count, step, long, tones) in enumerate(rows):
        clay.shingle(part, (0, y, z), rx, rz, half(count, step), long, tones, way, **k)


def breast(clay, rows, long, tones, y0=-.4, wide=.465, light=None, splay=.60, drop=.20):
    """rows = (height, how many, distance), the lowest first: broad feathers that hang straight down on what is there; light = what shines in the slits between them"""
    for r, (z, count, gap) in enumerate(rows):
        spots = half(count, gap)
        front = [clay.hit("Body", (x, y0, z), (0, -1, 0))[1] for x in spots]
        for i, x in enumerate(spots):
            p, way = A((x, front[i] - .02 - .02 * r, z + drop)), X.unit((x * splay, -1, 0))
            low = A((x, min(clay.hit("Body", (x, y0, z - long * .55), (0, -1, 0))[1], front[i]) - .09, z + drop - long))
            clay.feather("Body", p, low, way, gap * wide, .045, tones[r % len(tones)], ((0, .78, 1), (.73, 1, .66)))
            if light and i < count - 1:
                clay.bar("BodyGlow", p + (gap * .5, .05, -.10), low + (gap * .5, .09, .06), (0, -1, 0), .050, .035, light)


def ruff(clay, c, rx, rz, angles, long, wide, tones, lean=0, flare=(.10, .30, -.05), thick=.06, part="Body", slim=(1, .88, .52), every=.84):
    """a round of long lance feathers that hang from an oval round the neck, each of three pieces. angles = degrees from the breast (0) round to the L side, lean = how much higher the
    oval lies behind, flare = how far each piece stands off, every = the length and width of every second one"""
    T = K.turn((lean, 0, 0))
    down = T @ A((0, 0, -1.0))
    for i, g in enumerate(angles):
        a = math.radians(g)
        o = T @ X.unit((math.sin(a) / rx, -math.cos(a) / rz, 0))
        k = every if i % 2 else 1
        p = [A(c, float) + T @ A((math.sin(a) * rx, -math.cos(a) * rz, 0)) - o * thick * (.8 + .5 * (i % 2))]
        for e, share in zip(flare, (.42, .34, .30)):
            p.append(p[-1] + X.unit(down + o * e) * long * k * share)
        clay.lock(part, p, o, wide * (1 if k == 1 else .9), thick, tones, slim=slim)


# ------------------------------------------------------------------------------------------------ wings and tail

def wing(clay, make, tones, arm=.22, tall=(), steps=LONG3, shaft=None, k=dict(flight=.84, over=.80, under=.80, lead=.80, front=.84), part="WingL", thick=.045):
    """make = the call of the carved wing, tones = {flight, over, lead, under, front, arm}, tall = how much longer the first flight feathers become, arm = how thick the bones are.
    -> what the carved wing gives back (elbow, wrist, tip) and the side that the flight feathers show"""
    w, quills = K.laid(make)
    root, elbow, wrist, tip = (A(q, float) for q in (w["at"] if "at" in w else quills[-1][0], w["elbow"], w["wrist"], w["tip"]))
    rows = {"flight": [], "over": [], "under": [], "lead": []}
    up0, was = next(q[2] for q in quills if q[4] == "feather"), None
    for q in quills:                                        # the carved wing lays them one after the other: a long one, one above, one below, over the bone a short one
        was = "flight" if q[4] == "feather" else "under" if q[2] @ up0 < 0 else "over" if was == "flight" else "lead"
        rows[was].append(q)
    for i, (p, q, up, wide, _) in enumerate(rows["flight"]):
        clay.feather(part, p, p + (q - p) * (tall[i] if i < len(tall) else 1), up, wide * k["flight"], thick, tones["flight"], steps, shaft, lift=.012 * (i % 2), twin=True)
    for name, off in (("over", .03), ("lead", .06), ("under", .03)):
        for i, (p, q, up, wide, _) in enumerate(rows[name]):
            clay.feather(part, p, q, up, wide * k[name], thick, tones[name], LONG2, lift=off + .012 * (i % 2), twin=True)
    if "front" in tones:                                    # the side that looks forward: a short row over the arm, or the wing has nothing between bone and long feathers
        for i, (p, q, up, wide, _) in enumerate(rows["under"]):
            clay.feather(part, p - (q - p) * .24, p + (q - p) * .40, up, wide * k["front"], thick, tones["front"], LONG2, lift=.13 + .012 * (i % 2), twin=True)
    for a, z, r in ((root, elbow, arm * 1.25), (elbow, wrist, arm * .84), (wrist, wrist * .55 + tip * .45, arm * .54)):
        clay.bar(part, a, z, up0, r, r * .85, tones["arm"], twin=True, bev=.04)
    for p, r in ((root, arm * 1.45), (elbow, arm * .80), (wrist, arm * .68)):
        clay.add(part, p, (r, r * .9, r), (20, 45, 10), tones["arm"], twin=True, bev=.04)
    d = X.unit(rows["flight"][-1][1] - rows["flight"][-1][0])  # the first bone is as thick as the shoulder: broad feathers lie over it on both sides
    for side, tone in ((1, tones["lead"]), (-1, tones.get("front", tones["under"]))):
        for i, t in enumerate((.86, .50, .14)):
            p = root + (elbow - root) * t
            clay.feather(part, p - d * arm * 1.5, p + d * arm * 2.6, up0 * side, arm * 1.12, thick, tone, LONG2, lift=arm * 1.10 + .02 + .014 * i, twin=True)
    return dict(root=root, elbow=elbow, wrist=wrist, tip=tip, up=up0)


def fan(clay, make, tones, cover, shaft=None, wide=(.92, .86), part="Tail", steps=((0, .55, .80), (.50, .84, 1), (.80, 1, .60))):
    """the tail where the carved one has its feathers: the middle one on top, short ones over the roots"""
    _, quills = K.laid(make)
    n = sum(q[4] == "feather" for q in quills)
    for i, (p, q, up, w, shape) in enumerate(quills):
        away = abs(i // 2 - (n - 1) / 2)
        if shape == "feather":
            clay.feather(part, p, q, up, w * wide[0], .045, tones, steps, shaft, lift=.05 - .014 * away)
        else:
            clay.feather(part, p, q, up, w * wide[1], .045, cover, ((0, .72, .9), (.66, 1, .58)), lift=.09 - .012 * away)


# ------------------------------------------------------------------------------------------------ legs

def thigh(clay, L, s, hip, knee, size, coat, light, rows, lift=7, n=7):
    """the thigh with its trousers: s = 1 on the L side, size = (half depth, half width) at the hip, rows = (where on the line from hip to knee, half width, how long, tones), the lowest first"""
    hip, knee, out = A(hip, float), A(knee, float), A((s, 0, 0))
    d, w = size
    clay.bar(L, hip + (-.10 * s, .06, .32), knee, out, d, w, coat, bev=.08)
    clay.bar(L, hip + (.16 * s, -.02, .10), knee + (.06 * s, 0, .10), out, d * .79, w * .86, light, bev=.08)
    way = X.unit(knee - hip) * A((1, .75, 1))
    for r, (t, wide, long, tones) in enumerate(rows):
        clay.shingle(L, hip + (knee - hip) * t + (.05 * s, 0, 0), wide, wide * 1.12, ring_of(n, 180 / n * (r % 2)), long, tones, way, lift=lift)


def girth(clay, part, z0, z1):
    """the box round the blocks of a part between two heights -> (x0, y0), (x1, y1)"""
    got = []
    for m in clay.all:
        if m["part"] == part:
            k = A([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in np.linspace(-1, 1, 9)] + [(x, y, z) for x in (-1, 1) for y in np.linspace(-1, 1, 9) for z in (-1, 1)], float) * m["h"]
            w = k @ m["R"].T + m["c"]
            got += [q[:2] for q in w if z0 < q[2] < z1]
    return A(got).min(0), A(got).max(0)
