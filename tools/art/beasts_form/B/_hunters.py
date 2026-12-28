"""_hunters: what the dogs and the cats of version B have in common, on top of the kit _blocks.py. A creature's own file holds what makes it this creature.
Head         a Frame for a head that may be turned to a side, or be one of several on one body: twin=True gives the other half of this head, a part may be a pair ("EarL", "EarR")
heads        sets a Head and its jaw in place, and the places of its two eyes. tags = the names of its eyes, ("L2", "R2") for a second head
face         the four calls of the kit (skull, cheeks, lips, jaw) with nose, gums, teeth and tongue that belong to them, for the kinds in MOUTH
eyes, brow, stroke, follow, gleam       the closed frame of both eyes, a brow that runs out thin, a painted stroke or a scar that follows the skin, light that runs out of their corners. ear_point, ear_round: closed ears with a hollow
trunk, muscle, legs, tail    hoops, a muscle that grows out of the body, four legs with paws, a limb along a line
flame, crystal, shard, bolt, cloud, wound, badge, slab    a tongue of fire, a prism, a splinter of ice, a forked lightning, heaps of cloud, a burst place with light in it, a sign of light in a rim, a plate of stone on a bed of light. charge: the tips of some locks shine
plain_eyes   takes away what nobody sees of the fine eyes. lay: where a plate or a sign lies whole and free. spark: a light in each eye. star: a small star on the skin. band: a ring of metal round a shin, buckle: what closes it"""
import numpy as np

import _blocks as K
from _blocks import A, F, X, Frame


class OneSide:
    """a Clay that never makes the other side by itself"""
    def __init__(self, clay):
        self.clay = clay

    def form(self, *a, twin=False, **k):
        self.clay.form(*a, twin=False, **k)

    def __getattr__(self, name):
        return getattr(self.clay, name)


class Half(Frame):
    """one half of a head: tube and lock of Clay in its places"""
    def tube(self, line, sizes, up, tones, part=None, twin=False, **q):
        self.clay.tube(part or self.part, [self.at(v) for v in line], [(w * self.k, t * self.k) for w, t in sizes], self.R @ A(up, float), tones, **q)

    def lock(self, path, up, wide, thick, tones, slim=(1, .72, .42), part=None, twin=False):
        self.clay.lock(part or self.part, [self.at(v) for v in path], self.R @ A(up, float), wide * self.k, thick * self.k, tones, slim=slim)


class Head(Half):
    """twin=True gives the other half of this head, not the other side of the creature"""
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.half = Half(self.clay, self.part, self.o, R=self.R @ K.FLIP, k=self.k)

    def _both(self, what, twin, part, a, q):
        for f, p in zip((self, self.half)[:2 if twin else 1], part if isinstance(part, tuple) else (part, part)):
            getattr(Half, what)(f, *a, twin=False, part=p, **q)

    def add(self, c, h, rot=(0, 0, 0), tone=None, twin=False, part=None, **q):
        self._both("add", twin, part, (c, h, rot, tone), q)

    def bar(self, a, z, up, wide, thick, tone=None, twin=False, part=None, **q):
        self._both("bar", twin, part, (a, z, up, wide, thick, tone), q)

    def coat(self, p, out, flow, cols, rows, wide, long, tones, twin=False, part=None, **q):
        self._both("coat", twin, part, (p, out, flow, cols, rows, wide, long, tones), q)

    def form(self, sections, tones, twin=None, part=None):
        self._both("form", isinstance(sections[0][1], tuple) if twin is None else twin, part, (sections, tones), {})

    def tube(self, line, sizes, up, tones, twin=False, part=None, **q):
        self._both("tube", twin, part, (line, sizes, up, tones), q)

    def lock(self, path, up, wide, thick, tones, slim=(1, .72, .42), twin=False, part=None):
        self._both("lock", twin, part, (path, up, wide, thick, tones), dict(slim=slim))

    def seat(self, skin):
        """a fine piece that was made in the places of the head"""
        return F.Skin([(np.asarray(q) @ self.R.T * self.k + self.o).view(X.Kept) for q in skin.q], list(skin.c))


def heads(b, clay, part, o, k, hinge, gape, eye, look, lid, rot=(0, 0, 0), tags=("L", "R"), wide=.265, high=.147):
    """-> (head, jaw). hinge, eye, look in the places of the head; wide, high = half the opening of an eye"""
    h = Head(clay, part, o, rot, k=k)
    J = h.R @ K.turn((gape, 0, 0))
    j = Head(clay, part.replace("Head", "Jaw"), h.at(hinge) - J @ A(hinge, float) * k, R=J, k=k)
    look = X.unit(look)
    h.eye, h.look, h.tags = A(eye, float), look, tags
    x = X.unit(np.cross((0, 0, 1.0), look))
    u = np.cross(look, x)
    for f, tag in zip((h, h.half), tags):
        p = b.pet.parts["Lid" + tag]
        K.empty(p)
        ring = [f.at(h.eye + x * np.cos(t) * wide + u * np.sin(t) * high) for t in np.arange(10) * np.pi / 5]
        b.put("Lid" + tag, F.Skin([A(ring)], [A(lid, float)]), studs=False)
        n = f.R @ look
        p.offs, p.way, p.pivot = [tuple(n)] * len(p.verts), (n, f.at(h.eye)), None
    return h, j


def plain_eyes(b, floor=True):
    """takes away what nobody sees of the fine eyes: their backs, and the inside of the ring round the iris. floor=False: also their dark floors, where the block behind does the same"""
    for name, p in list(b.pet.parts.items()):
        if p.kind != "lid" or "Eye" + name[3:] not in b.pet.parts:      # the grey model has no eyes
            continue
        n = A(p.offs[0])
        ball = A([tuple(v) for v in b.pet.parts["Eye" + name[3:]].verts])
        mid = (ball.min(0) + ball.max(0)) / 2
        far = lambda c: np.linalg.norm(c - mid - n * ((c - mid) @ n))                                            # noqa: E731, B023
        big = max(far(v) for v in ball)
        if not floor:
            K.empty(b.pet.parts[p.parent + "Face"])
        for part in (name, "Eye" + name[3:], "Eye" + name[3:] + "Glow"):
            q, keep = b.pet.parts[part], []
            for i, f in enumerate(q.faces):
                v = A([tuple(q.verts[k]) for k in f])
                m, c = F.normal(v), v.mean(0)
                if m @ n > -.5 and not (part[0] == "E" and .70 * big < far(c) < .9 * big and m @ (c - mid) < -.5 * far(c)):
                    keep.append(i)
            q.faces, q.cols, q.uvs = ([w[i] for i in keep] for w in (q.faces, q.cols, q.uvs))


def eyes(h, coat, brow, lid, dark, fall=-17, slant=-16, s=.72, almond=True):
    """the closed frames of both eyes, s = their size in the places of the head"""
    x = X.unit(np.cross((0, 0, 1.0), h.look))
    x = x if x[1] > 0 else -x
    R = np.stack([x, -h.look, np.cross(x, -h.look)], 1)
    R[:, 2] *= np.sign(R[2, 2])
    for f in (h, h.half):
        K.eye_blocks(Frame(OneSide(h.clay), h.part, f.at(h.eye), R=f.R @ R, k=h.k), coat, brow, lid, dark, fall, slant, s, almond)


def brow(h, tone, path, wide=.12, thick=.085, ends=(.38, 1, .95, .42)):
    """K.brow for a Head: it grows out of the bridge and runs out thin at the temple; ends = its size at the root, over the eye, behind it, at its end"""
    n = np.interp(np.linspace(0, 1, len(path)), (0, .35, .7, 1), ends)
    h.tube(path, [(wide * q, thick * q) for q in n], (.1, -.45, 1.0), tone, twin=True)


def reach(clay, part, pts, out):
    """how far along `out` from each place the skin of a part lies (nan = there is none)"""
    o, t = X.unit(out), np.arange(2.5, -2.5, -.01)
    q = (A(pts, float)[:, None] + o * t[None, :, None]).reshape(-1, 3)
    got = clay.covered(q, part)
    for m in clay.forms:                                    # the frame of an eye is hollow for the kit; a stroke has to go over its rim
        if m["part"] == part and not m["solid"]:
            for N, D in clay.sides(dict(m, solid=True, rings=m["rings"][:5], tones=m["tones"][:4]))[1]:
                got |= (q @ N.T < D - .001).all(1)
    for m in clay.all:
        if m["part"] == part and not m["ghost"]:
            got |= (np.abs((q - m["c"]) @ m["R"]) < m["h"]).all(1)
    got = got.reshape(len(pts), -1)
    return np.where(got.any(1), t[got.argmax(1)], np.nan)


def follow(clay, skin, line, out, w, tone, part=None, ends=(.40, .40), thick=.04, lift=.012, n=6, free=False):
    """a painted stroke, a stripe or a scar that follows the skin from end to end, so that no piece of it sinks in. line = world places, out = where the skin looks there,
    skin = the part it lies on, part = the one it belongs to. free = leave it away where something else covers a piece of it -> False"""
    line, o = A(line, float), X.unit(out)
    t = np.linspace(0, len(line) - 1, n)
    line = np.stack([np.interp(t, np.arange(len(line)), line[:, i]) for i in range(3)], 1)
    r = reach(clay, skin, line, o)
    if free and np.isnan(r).any():
        return False
    line = line + o * (np.where(np.isnan(r), 0, r) + lift)[:, None]
    if free and any(clay.covered(np.vstack([line + o * d for d in (.05, .15, .35, .70, 1.2)]), q).any() for q in {m["part"] for m in clay.forms}):
        return False
    k = np.interp(np.linspace(0, 1, n), (0, .45, 1), (ends[0], 1, ends[1]))
    clay.tube(part or skin, line, [(w * e, thick) for e in k], o, tone, n=4)
    return True


def stroke(h, line, w, out, tone, twin=False, part=None, ends=(.40, .40), thick=.034, lift=.012, n=6):
    """follow() in the places of a head"""
    for f in (h, h.half)[:2 if twin else 1]:
        follow(h.clay, h.part, [f.at(p) for p in line], f.R @ A(out, float), w * f.k, tone, part, ends, thick * f.k, lift, n)


def gleam(h, tone, long=.34, w=.030):
    """a short line of light that runs from the outer corner of each eye to the temple"""
    x = X.unit(np.cross((0, 0, 1.0), h.look))
    x = x if x[1] > 0 else -x
    a, d = h.eye + x * .315 + h.look * .02 + (0, 0, .05), X.unit(x * .42 + (0, .9, .30))                          # along the side of the head
    h.lock([a, a + d * long * .5, a + d * long + (0, 0, .03)], h.look, w, .06, (tone,), slim=(1, .6), twin=True, part=part_of(h, "Glow"))


def part_of(q, end):
    """the part of a head or a jaw that belongs to it: HeadL, "Face" -> HeadLFace"""
    return q.part + end


# where nose, gums, teeth and tongue lie in the heads of the kit: nose, ledge = (y, z, half width, half height or length), pad = the soft front of the lip (middle, half sizes),
# palate, floor = (y, z, half width, half length), up, low = fangs (from, to, how thick), rows = small teeth of the upper and the lower jaw (first, last)
MOUTH = {
    "snout": dict(nose=(-1.72, .10, .135, .095), ledge=(-1.66, .20, .115, .110), hole=(.075, -1.785, .10), split=(-1.705, -.03, .06), pad=((0, -1.56, -.015), (.205, .13, .105)), palate=(-.92, -.150, .21, .60),
                  floor=(-.84, -.228, .185, .50), up=((.165, -1.55, -.04), (.165, -1.60, -.46), .066), low=((.120, -1.40, -.24), (.128, -1.44, .10), .056), front=(-1.665, -.12), tongue=(.125, -.72, .36, -1.14, .14),
                  rows=(((.235, -1.32, -.155), (.286, -.75, -.170)), ((.185, -1.22, -.195), (.236, -.71, -.195)))),
    "cat": dict(nose=(-1.130, .080, .145, .080), ledge=(-1.060, .160, .140, .120), hole=(.080, -1.195, .080), split=(-1.142, -.065, .080), pad=None, palate=(-.74, -.205, .24, .36),
                floor=(-.56, -.252, .215, .40), up=((.185, -1.045, -.175), (.190, -1.095, -.62), .072), low=((.130, -.935, -.25), (.142, -.975, .10), .062), front=(-1.110, -.225), tongue=(.150, -.50, .30, -.83, .12),
                rows=(((.265, -.90, -.235), (.335, -.60, -.300)), ((.205, -.77, -.215), (.270, -.44, -.215)))),
}


def face(h, j, T, kind="snout", w=1.0, high=1.0, long=1.0, rows=None, snout=None, bite=None, teeth=4, fangs=True):
    """T = tones: light (lips), coat, nose, pit, gum, tongue, tooth, if they differ also cheek, jaw; T["glow"] = its tongue shines. w, high, long = against the kind. rows = own sections
    {"skull": ...} of the kit's kind, snout = the tones of the skull span for span (a mask), bite = {"up": (from, to, thick), "low": ...} for other fangs, fangs=False: none"""
    own, m = rows or {}, dict(MOUTH[kind], **(bite or {}))
    fit = lambda p: A((p[0] * w, p[1] * (long if p[1] < 0 else 1), p[2] * high), float)                         # noqa: E731
    size = dict(wide=w, high=high, long=long)
    K.skull(h, snout or T["coat"], kind, rows=own.get("skull"), **size)
    inner = [(y, (x0 + .02, x1), *q) for y, (x0, x1), *q in own.get("cheek") or K.HEADS[kind]["cheek"]]          # their inner side not in the plane of the lip
    K.cheeks(h, T.get("cheek", T["coat"]), kind, rows=inner, **size)
    K.lips(h, T["light"], kind, gum=T["gum"], rows=own.get("lip"), **size)
    K.jaw(j, T.get("jaw", T["coat"]), kind, rows=own.get("jaw"), **size)
    for q, (y, z, x, l) in ((h, m["palate"]), (j, m["floor"])):
        q.add(fit((0, y, z)), (x * w, l * long, .02), tone=T["gum"], bev=0)
    # the nose: a pad with its own step, two nostrils, the split under it; the soft front of the lip
    if m["pad"]:
        c, s = m["pad"]
        h.add(fit(c), A(s) * (w, long, high), tone=T["light"], bev=.08)
    (y, z, x, t), (y2, z2, x2, l) = m["nose"], m["ledge"]
    h.add(fit((0, y, z)), (x * w, .07, t), tone=T["nose"], bev=.05)
    h.add(fit((0, y2, z2)), (x2 * w, l, .035), (10, 0, 0), T["nose"])
    a = fit(m["hole"])
    a[1] = fit((0, y, z))[1] - .070 - .028                  # its front stands .04 before the pad: closer it tears in the game
    h.add(a, (.036 * w ** .5, .02, .036), (0, -20, 12), T["pit"], twin=True, bev=0)
    y, z, t = m["split"]
    h.add(fit((0, y, z)), (.020, .03, t), tone=T["nose"], bev=0)
    # teeth: four fangs in one piece each, front teeth between them, a row of small ones a side; the tongue
    for q, (a, z, r) in ((h, m["up"]), (j, m["low"])) if fangs else ():
        a, z = fit(a), fit(z)
        q.lock([a, a * .55 + z * .45 + (.008, 0, 0), a * .20 + z * .80, z], (0, -1, 0), r, r, (T["tooth"],), slim=(1, .66, .30), twin=True, part=part_of(q, "Face"))
    y, z = m["front"]
    for x in (.30, .78):
        h.add(fit((m["up"][0][0] * x, y, z)), (.034, .026, .055), tone=T["tooth"], twin=True, part=part_of(h, "Face"), bev=0)
    for q, (a, z), s in ((h, m["rows"][0], (.029, .058, .072)), (j, m["rows"][1], (.027, .052, .064))):
        a, z = fit(a), fit(z)
        for t in np.linspace(0, 1, teeth):
            q.add(a + (z - a) * t, A(s) * (1, 1, 1 - .33 * t), (0, 0, -7), T["tooth"], twin=True, part=part_of(q, "Face"), bev=0)
    x, y, l, y2, l2 = m["tongue"]
    part = part_of(j, "Glow" if T.get("glow") else "Face")
    j.add(fit((0, y, -.175)), (x * w, l * long, .035), (-4, 0, 0), T["tongue"], part=part, bev=0 if T.get("glow") else .022)
    j.add(fit((0, y2, -.165)), (x * .82 * w, l2 * long, .033), (10, 0, 0), T["tongue"], part=part, bev=0 if T.get("glow") else .022)


def ear_point(h, parts, a, z, up, tones, w=.20, cut=1.0, twin=True, bend=(0, 0, 0)):
    """a pointed ear: one closed shell that gets narrow, a hollow in it. parts = the two ears, cut = how much of it is there, bend = how far its middle stands aside. tones = (coat, hollow)"""
    a, z, up = A(a, float), A(z, float), X.unit(up)
    at = lambda t: a + (z - a) * t + A(bend, float) * (4 * t * (1 - t))                                          # noqa: E731
    wide = lambda t: w * float(np.interp(t, (0, .22, .55, 1), (.86, 1, .74, .10)))                              # noqa: E731
    t = np.linspace(-.12, cut, 5)
    h.tube([at(q) for q in t], [(max(.03, wide(max(q, 0))), .075 - .030 * max(q, 0)) for q in t], up, tones[0], twin=twin, part=parts)
    t = np.linspace(.06, min(cut, .80), 4)
    h.tube([at(q) + up * .055 for q in t], [(max(.02, wide(q) - .062), .030) for q in t], up, tones[1], twin=twin, part=parts, n=4)


def ear_round(h, parts, a, z, up, tones, w=.23):
    """the round ear of a great cat: one closed shell, a hollow with a tuft of hair before it. tones = (coat, hollow, tuft)"""
    a, z, up = A(a, float), A(z, float), X.unit(up)
    at = lambda t: a + (z - a) * t                                                                              # noqa: E731
    h.tube([at(q) for q in (-.15, .25, .62, .88, 1)], [(w * .84, .085), (w, .090), (w * .94, .085), (w * .66, .075), (w * .34, .05)], up, tones[0], twin=True, part=parts)
    h.tube([at(q) + up * .065 for q in (.08, .32, .62, .84)], [(w * .56, .03), (w * .72, .03), (w * .66, .03), (w * .34, .03)], up, tones[1], twin=True, part=parts, n=4)
    s = np.cross(X.unit(z - a), up)
    h.lock([at(.0) - s * w * .34 + up * .085, at(.34) - s * w * .26 + up * .10, at(.62) - s * w * .10 + up * .09], up, w * .26, .035, (tones[2],), slim=(1, .7), twin=True, part=parts)


def trunk(clay, rows, part="Body", n=10):
    """rows = (y, z, rx, rz, half its length, tilt, tones from the back to the belly) of every hoop, from the throat to the rump: they melt into one piece"""
    for y, z, rx, rz, long, tilt, tones in rows:
        clay.ring(part, (0, y, z), rx, rz, long, tones, tilt, n=n)


def muscle(clay, part, line, w, t, out, tone, twin=True, ends=(.30, .35)):
    """a muscle that grows out of the body: broad in its middle, thin at both ends"""
    n = len(line)
    k = np.interp(np.linspace(0, 1, n), (0, .5, 1), (ends[0], 1, ends[1]))
    clay.tube(part, line, [(w * q, t * q) for q in k], out, tone, twin=twin)


def legs(clay, places, tones, s, claw, gum, toes=(-.345, -.115, .115, .345), w=.104, plain=True, hind=None, back=None, **paw):
    """four legs of the kit with their paws; hind = how thick the hind legs are, if not as the front ones; plain = no broken edges on the toes; back = what is different in the hind paws"""
    for tag, (h, k, r, (x, y)) in places.items():
        clay.leg(tag, h, k, r, (x, y), tones, s=s if tag[0] == "F" or hind is None else hind, tuft=False)
        n = len(clay.all)
        q = dict(dict(xs=toes, w=w, **paw), **(back if back and tag[0] == "H" else {}))
        clay.paw("Shin" + tag, x, y, sole=tones[4][1], claw=claw, web=gum, **q)
        for q in clay.all[n + 3:] if plain else ():
            q["bev"] = 0


def tail(clay, part, line, r, tones, up=(0, 0, 1), flat=.94, **k):
    """a tail or a neck in one closed piece; r = half its width along the way"""
    r = np.interp(np.linspace(0, 1, len(line)), np.linspace(0, 1, len(r)), r)
    clay.tube(part, line, [(q, q * flat) for q in r], up, tones, **k)


def flame(put, p, d, up, long, wide, tones, side, lift=(.05, .30, .62), thick=.085):
    """a tongue of fire that bends upwards: put(path, up, wide, thick, tones, slim) lays it, side = across it, lift = how much of `up` each stretch takes"""
    d, up = X.unit(d), A(up, float)
    q = [A(p, float)]
    for k, share in zip(lift, (.42, .34, .30)):
        q.append(q[-1] + X.unit(d + up * k) * long * share)
    put(q, np.cross(d, side), wide, thick, tones, (.92, 1, .52))


def crystal(clay, part, root, way, long, r, tones):
    """a prism in one closed piece: it grows a little wider and ends in a slanting point; tones = from foot to point"""
    p, d = A(root, float), X.unit(way)
    x = X.unit(np.cross(d, (0, 0, 1.0) if abs(d[2]) < .9 else (0, 1.0, 0)))
    y = np.cross(x, d)
    clay.tube(part, [p - d * long * .12, p + d * long * .30, p + d * long * .72, p + d * long + y * r * .3], [(r * .78, r * .78), (r * .92, r * .92), (r, r), (r * .22, r * .22)], y, list(tones), cut=.55)


def shard(clay, part, root, way, long, r, tones, foot=.80):
    """a splinter of ice, one closed piece: thickest in its lower third, then drawn to a point; foot = how thick it is at its root"""
    p, d = A(root, float), X.unit(way)
    x = X.unit(np.cross(d, (0, 0, 1.0) if abs(d[2]) < .9 else (0, 1.0, 0)))
    clay.tube(part, [p - d * long * .06, p + d * long * .26, p + d * long * .64, p + d * long], [(r * k, r * k) for k in (foot, 1, .60, .06)], np.cross(x, d), list(tones), cut=.50)


def bolt(clay, part, a, z, look, w, tone, arms=2, spread=42, seed=1):
    """lightning that forks like a root (the plan of beasts/_bolt.py, never an S), broad side to `look`"""
    from beasts._bolt import root
    a, d = A(a, float), A(z, float) - A(a, float)
    side = X.unit(np.cross(d, look)) * np.linalg.norm(d)
    for p, r in root(arms, spread, seed):
        clay.tube(part, [a + d * s + side * t for s, t in p], [(w * max(q, .16), w * .6 * max(q, .16)) for q in r], look, tone, n=4)


def cloud(clay, part, places, tones, twin=True):
    """heaps of cloud: places = (middle, half sizes, turn); what stands beside the middle comes on both sides. Their edges are broken so far that they look like the clouds of the game"""
    for c, s, rot in places:
        clay.add(part, c, s, rot, tones, twin=twin and abs(c[0]) > .3, bev=.42 * min(s))


def lay(clay, part, p, out, rim, step=.32):
    """a plate or a sign must lie whole and free on the skin: half of a rim reads as a hook or a letter. rim = its outline in the plane through p -> (how far it is lifted, how thick it
    must be to rest on the skin everywhere), or None where the skin falls away under it by more than `step` or something else covers a piece of it"""
    o, rim = X.unit(out), A(rim, float)
    t = np.arange(2.5, -2.5, -.01)
    inside = clay.covered((rim[:, None] + o * t[None, :, None]).reshape(-1, 3), part).reshape(len(rim), -1)
    if not inside.any(1).all():
        return None
    high = t[inside.argmax(1)]
    lift, deep = high.max(), np.ptp(high)
    if deep > step:
        return None
    over = np.vstack([rim + o * (lift + d) for d in (.03, .12, .25, .45, .80, 1.3)])
    if any(clay.covered(over, q).any() for q in {m["part"] for m in clay.forms}):
        return None
    return lift, deep + .06


def plate(clay, part, glow, p, out, x, u, line, steps, light, metal, glow_steps, skin=None, step=.32, heart=None):
    """lays a plate and its light: line = (across, up) places, steps = (size, height) of its rings, a height below 0 is its foot, heart = steps of a second plate on the light.
    All of it stays flat: a high middle would hide half of the rim from the side. -> False if it had to be left away"""
    o, line = X.unit(out), A(line, float)
    big = max(k for k, _ in (*steps, *glow_steps))
    rim = np.vstack([line * big, (line + np.roll(line, -1, 0)) / 2 * big, line * big * .5])
    got = lay(clay, skin or part, p, o, A(p, float) + rim[:, :1] * x + rim[:, 1:] * u, step)
    if got is None:
        print("LEFT AWAY: a sign on", skin or part, np.round(A(p, float), 2))
        return False
    lift, deep = got
    ring = lambda k, z: A(p, float) + line[:, :1] * k * x + line[:, 1:] * k * u + o * (lift + (z if z >= 0 else -deep))               # noqa: E731
    clay.form(part, [ring(*s) for s in steps], metal)
    clay.form(glow, [ring(*s) for s in glow_steps], light)
    if heart:
        clay.form(part, [ring(*s) for s in heart], metal)
    return True


def across(out, up=(0, 0, 1)):
    """-> (to the side, upwards) in the plane that looks along `out`"""
    o = X.unit(out)
    x = X.unit(np.cross(up, o)) if abs(X.unit(up) @ o) < .95 else A((1.0, 0, 0))
    return x, np.cross(o, x)


def ragged(sides, r, seed, long=1.0, turn=.20, size=(.88, 1.12)):
    """the outline of a broken plate"""
    dice = np.random.default_rng(seed)
    a = 2 * np.pi * (np.arange(sides) + dice.uniform(-turn, turn, sides) + seed * .37) / sides
    k = dice.uniform(*size, sides) * r
    return np.c_[np.cos(a) * k, np.sin(a) * k * long]


def wound(clay, part, p, out, r, seed, rim, light, sides=6, long=1.0, heart="Glow", high=1.0, step=.32):
    """a place where the skin has burst: a cut plate with a rim (metal, dark stone) and a plate of light in it. heart="" : the inner plate stays in the same part, a spot in the coat"""
    return plate(clay, part, part + heart, p, out, *across(out), ragged(sides, r, seed, long), [(1.24, -1), (1.24, .035 * high), (1.10, .075 * high)], light, rim,
                 [(.86, .0), (.86, .085 * high), (.72, .105 * high)], step=step)


def badge(clay, part, glow, p, out, up, line, size, rim, light, step=.32):
    """a sign of light in a rim of metal on a flank: line = its outline as (across, up) places round its middle"""
    return plate(clay, part, glow, p, out, *across(out, up), A(line, float) * size, [(1.18, -1), (1.18, .030), (1.06, .065)], light, rim, [(.86, .0), (.86, .075), (.70, .095)], step=step)


def slab(clay, part, glow, p, out, r, seed, rock, light, sides=5, long=1.0, line=None, up=(0, 0, 1), step=.32):
    """a plate of stone with a whole seam of light in it. line = its outline as (across, up) places, up = its upper side; else it is broken by chance"""
    line = ragged(sides, r, seed, long, .26, (.84, 1.20)) if line is None else A(line, float) * r
    return plate(clay, part, glow, p, out, *across(out, up), line, [(1.28, -1), (1.28, .015), (1.20, .030)], light, rock, [(1.17, .0), (1.17, .046), (1.08, .054)], step=step,
                 heart=[(.99, .0), (.99, .052), (.90, .062)])


def star(b, clay, part, p, out, r, colour, skin=None):
    """a small star with four points that lies whole on the skin, or is left away; part = where it belongs, skin = on which part it lies"""
    x, u = across(out)
    q = np.arange(8) * np.pi / 4
    k = np.where(np.arange(8) % 2, r * .28, r)
    got = lay(clay, skin or part.replace("Glow", ""), p, out, A(p, float) + (np.sin(q) * k)[:, None] * x + (np.cos(q) * k)[:, None] * u, .22)
    if got:
        b.solid(part, [F.gem(A(p, float) + X.unit(out) * (got[0] + .015), out, 4, r, r * .28, .05)], colour)


def charge(clay, part, n, tone, every=2):
    """the end of a lock shines: a small piece in the part `part` over its last stretch, for every second lock since form n whose end lies free"""
    for m in clay.forms[n:len(clay.forms)][::every]:
        a, z = m["rings"][-2], m["rings"][-1]
        ca, cz = a.mean(0), z.mean(0)
        rings = [ca + (cz - ca) * .35 + (a * .65 + z * .35 - ca * .65 - cz * .35) * 1.24, cz + (cz - ca) * .09 + (z - cz) * 1.30]
        pts = np.vstack([rings[0] * (1 - t) + rings[1] * t for t in (0, .5, 1)])
        out = np.vstack([pts, pts + (pts - (ca + cz) / 2) * .4])
        if not clay.covered(out, m["part"], m).any():
            clay.form(part, rings, tone)


def spark(b, h, r=.036):
    """a clear point of light in each eye"""
    for f, tag in zip((h, h.half), h.tags):
        n, o = f.R @ h.look, f.at(h.eye)
        x = X.unit(np.cross((0, 0, 1.0), n))
        u = np.cross(n, x)
        b.put("Eye" + tag, X.rings([X.ring_of(6, o + (x * .95 + u * 1.15) * r + n * d, x, u, r) for d in (.05, .078)], [(255, 255, 255)]), studs=False)


def band(b, tag, leg, at, half, s, cols, steps, off=(0, 0, 0)):
    """a cuff or a greave round the lower leg that legs() made with the same s: at = its middle between knee (0) and wrist (1), half = half its height -> (its middle, the way down)"""
    k, w = A(leg[1], float), A(leg[2], float)
    d = X.unit(w - k)
    c = k + (w - k) * at + A(off, float)
    b.put("Shin" + tag, K.sleeve(c - d * half, c + d * half, (0, -1, 0), .255 * s, .290 * s, cols, steps), studs=False)
    return c, d


def buckle(b, part, at, out, up, size, cols):
    """a square buckle with its pin, on a strap: cols = (dark, metal, light)"""
    o = X.unit(out)
    u = X.unit(A(up, float) - o * (A(up, float) @ o))
    x = np.cross(u, o)
    ro = lambda k, z: [A(at, float) + (x * s * 1.1 + u * t) * size * k + o * z for s, t in ((-1, -.7), (-.7, -1), (.7, -1), (1, -.7), (1, .7), (.7, 1), (-.7, 1), (-1, .7))]      # noqa: E731
    b.put(part, X.rings([ro(1, -.03), ro(1, .06), ro(.82, .08), ro(.60, .05), ro(.60, -.03)], [cols[0], cols[2], cols[1], cols[0], cols[0]], loop=True),
          X.rings([[A(at, float) + x * a * size + u * s * size * .14 + o * z for s, z in ((-1, .0), (1, .0), (1, h), (-1, h))] for a, h in ((-.95, .10), (.55, .09))], [cols[2]]), studs=False)


# the steps and colours of a cuff with two metal rims round a strap: K.sleeve(..., rims(METAL, strap), RIMS)
RIMS = ((0, -.16), (0, .10), (.22, .06), (.78, .06), (1, .10), (1, -.16))


def rims(metal, strap):
    return [metal[0], metal[2], strap[1], metal[1], metal[0], strap[2]]
