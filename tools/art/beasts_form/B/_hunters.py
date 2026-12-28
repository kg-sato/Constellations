"""_hunters: what the dogs and the cats of version B have in common, on top of the kit _blocks.py. A creature's own file holds what makes it this creature.
Head         a Frame for a head that may be turned to a side, or be one of several: twin=True gives the other half of this head, a part may be a pair ("EarL", "EarR")
heads        sets a Head and its jaw in place, and the places of its two eyes. tags = the names of its eyes, ("L2", "R2") for a second head
cat_face     skull, broad muzzle with whisker pads, nose, cheeks, jaw of a great cat; dog_face: the same of a hound with a long square snout and hanging lips
eyes         sockets, lids and brows of both eyes, gleam: light that runs out of their corners. ear_point, ear_round, mouth (fangs, front teeth, tongue), row (small teeth)
trunk, legs, rope    hoops and what fills them; four legs with paws and muscles; a neck or a tail along a line
flame, crystal, bolt, cloud    a tongue of fire, a prism, a forked lightning, heaps of cloud, all from blocks. charge: the tips of some locks shine
plain_eyes   takes the faces of the fine eyes away that look into the head. spark: a light in each eye. band: a ring of metal round a shin, buckle: what closes it"""
import numpy as np

import _blocks as K
from _blocks import A, F, X, Frame


class Head(Frame):
    """twin=True gives the other half of this head, not the other side of the creature"""
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.half = Frame(self.clay, self.part, self.o, R=self.R @ K.FLIP, k=self.k)

    def _both(self, what, twin, part, a, q):
        one, two = part if isinstance(part, tuple) else (part, part)
        n = len(self.clay.all)
        getattr(Frame, what)(self, *a, twin=False, part=one, **q)
        if twin:
            m = len(self.clay.all)
            getattr(self.half, what)(*a, twin=False, part=two, **q)
            for i in range(n, m):                           # both halves have the same shade
                self.clay.all[m + i - n]["k"] = self.clay.all[i]["k"]

    def add(self, c, h, rot=(0, 0, 0), tone=None, twin=False, part=None, **q):
        self._both("add", twin, part, (c, h, rot, tone), q)

    def bar(self, a, z, up, wide, thick, tone=None, twin=False, part=None, **q):
        self._both("bar", twin, part, (a, z, up, wide, thick, tone), q)

    def coat(self, p, out, flow, cols, rows, wide, long, tones, twin=False, part=None, **q):
        self._both("coat", twin, part, (p, out, flow, cols, rows, wide, long, tones), q)

    def lock(self, path, up, wide, thick, tones, slim=(1, .72, .42), twin=False, part=None, **q):
        """Clay.lock in the places of the head"""
        for f, p in zip((self, self.half)[:2 if twin else 1], part if isinstance(part, tuple) else (part, part)):
            f.clay.lock(p or f.part, [f.at(v) for v in path], f.R @ A(up, float), wide * f.k, thick * f.k, tones, slim=slim, **q)

    def seat(self, skin):
        """a fine piece that was made in the places of the head"""
        return F.Skin([(np.asarray(q) @ self.R.T * self.k + self.o).view(X.Kept) for q in skin.q], list(skin.c))


def heads(b, clay, part, o, k, hinge, gape, eye, look, lid, rot=(0, 0, 0), tags=("L", "R"), wide=.27, high=.15):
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


def eyes(h, coat, brow, lid, dark, fall=-17, slant=-13, s=.72, almond=True):
    """the blocks of both eyes, s = their size in the places of the head. The dark lid lies only over the eye, below it the skin goes on"""
    x = X.unit(np.cross((0, 0, 1.0), h.look))
    x = x if x[1] > 0 else -x
    R = np.stack([x, -h.look, np.cross(x, -h.look)], 1)
    R[:, 2] *= np.sign(R[2, 2])
    x_, n = R[:, 0], len(h.clay.all)
    for f in (h, h.half):
        m = len(h.clay.all)
        K.eye_blocks(Frame(h.clay, h.part, f.at(h.eye), R=f.R @ R, k=h.k), coat, brow, lid, dark, fall, slant, s, almond)
    for i in range(n, m):
        one, two = h.clay.all[i], h.clay.all[m + i - n]
        two["k"] = one["k"]
        if one["tone"] is lid and (one["c"] - h.at(h.eye)) @ (h.R @ R[:, 2]) < 0:
            one["tone"] = two["tone"] = coat
            one["ghost"] = two["ghost"] = (one["c"] - h.at(h.eye)) @ (h.R @ x_) > .2 * s * h.k      # the outer lower corner would come out of the cheek as a splinter


def gleam(h, tone, long=.34, w=.030):
    """a short line of light that runs from the outer corner of each eye to the temple"""
    x = X.unit(np.cross((0, 0, 1.0), h.look))
    x = x if x[1] > 0 else -x
    a = h.eye + x * .26 + h.look * .015 + (0, 0, .045)
    for t0, t1, k in ((0, .55, 1), (.45, 1, .6)):
        h.bar(a + (x + (0, 0, .30)) * long * t0, a + (x + (0, 0, .30)) * long * t1, h.look, w * k, .05, tone, twin=True, part=part_of(h, "Glow"), bev=0)


def part_of(q, end):
    """the part of a head or a jaw that belongs to it: HeadL, "Face" -> HeadLFace"""
    return q.part + end


def muzzle(h, w, long):
    """-> (place, add, bar): the places and the blocks of a muzzle that is w times as wide and long times as long"""
    fit = lambda p: A((p[0] * w, p[1] if p[1] > -.45 else -.45 + (p[1] + .45) * long, p[2]), float)            # noqa: E731
    add = lambda c, s, rot=(0, 0, 0), tone=None, **k: h.add(fit(c), A(s, float) * (w, long, 1), rot, tone, **k)  # noqa: E731
    bar = lambda a, z, up, wd, t, tone=None, **k: h.bar(fit(a), fit(z), up, wd, t, tone, twin=True, **dict(dict(bev=.022), **k))     # noqa: E731
    return fit, add, bar


def cat_face(h, j, T, w=1.0, long=1.0, folds=2):
    """T = tones: light, coat, shade, dark (lids), nose, pit, gum, tongue, tooth. The nose ends at y = -1.5 for long = 1"""
    light, coat, shade, dark, nose, pit, gum = (T[k] for k in ("light", "coat", "shade", "dark", "nose", "pit", "gum"))
    fit, muz, bar = muzzle(h, w, long)
    # masses: a broad flat skull, a short deep muzzle, the roof of the mouth
    h.add((0, .04, .24), (.54, .44, .40), tone=coat)
    muz((0, -.88, .13), (.29, .44, .20), tone=coat)
    muz((0, -.86, -.045), (.37, .46, .09), tone=shade)
    muz((0, -.90, -.145), (.28, .46, .02), tone=gum, bev=0)
    # one line from the forehead to the nose, nearly straight: that is what makes it a lion and no house cat
    h.add((.19, -.20, .64), (.17, .34, .07), (10, 9, 0), light, twin=True)
    h.add((0, -.26, .62), (.085, .34, .055), (12, 0, 0), coat)
    muz((0, -.66, .475), (.20, .28, .10), (19, 0, 0), light, bev=.04)
    muz((0, -1.08, .335), (.195, .26, .08), (12, 0, 0), light, bev=.04)
    # the nose: broad, a ledge over two holes, narrow below, the split of the lip
    muz((0, -1.45, .235), (.17, .07, .065), tone=nose, bev=.03)
    muz((0, -1.36, .305), (.185, .13, .035), (9, 0, 0), nose)
    muz((0, -1.45, .135), (.095, .06, .06), tone=nose, bev=.03)
    muz((.10, -1.515, .225), (.045, .02, .028), (0, -26, 14), pit, twin=True, bev=0)
    muz((0, -1.45, .02), (.018, .035, .09), tone=nose, bev=0)
    # whisker pads: the soft double front of every cat, in two steps, with three dots a side
    muz((.185, -1.18, .035), (.185, .24, .165), (0, 0, -10), light, twin=True, bev=.07)
    muz((.170, -1.385, .0), (.145, .08, .115), (0, 0, -14), light, twin=True, bev=.05)
    for i, (y, z) in enumerate(((-1.36, .06), (-1.24, -.01), (-1.12, .07))):
        muz((.335 + .038 * i, y, z), (.02, .026, .024), (0, 0, -10), dark, twin=True, bev=0)
    # the lip is drawn up over the fang; folds of a snarl climb beside the bridge
    bar((.12, -1.42, -.125), (.355, -1.14, -.10), (1, -.6, 0), .055, .055, light)
    bar((.36, -1.18, -.10), (.45, -.50, -.17), (1, 0, 0), .065, .055, coat)
    bar((.31, -1.12, -.17), (.43, -.46, -.245), (1, 0, 0), .025, .04, gum, bev=0)
    for i in range(folds):
        bar((.385 + .010 * i, -1.13 + .13 * i, .05), (.245, -1.09 + .13 * i, .285 + .015 * i), (1, -.2, .6), .044, .032, light if i % 2 == 0 else coat, bev=0)
    # cheek bone, cheek, the muscle that shuts the jaw, temple
    bar((.40, -.90, .04), (.70, -.24, .17), (.8, -.5, .2), .125, .10, light)
    bar((.42, -.80, -.07), (.68, -.08, -.05), (1, -.3, 0), .13, .11, coat)
    h.add((.56, -.08, -.22), (.12, .28, .18), (16, 0, 0), shade, twin=True)
    h.add((.51, .0, .34), (.12, .34, .22), (0, 0, -6), shade, twin=True)
    # the jaw: two sides, a strong square chin in two steps, lips, gums
    fit, low, _ = muzzle(j, w, long)
    low((0, -.72, -.345), (.25, .44, .10), tone=shade)
    j.add((0, -.34, -.34), (.38, .24, .13), tone=shade)
    low((0, -1.12, -.345), (.215, .17, .145), tone=light, bev=.06)
    low((0, -1.26, -.375), (.150, .07, .105), tone=light, bev=.04)
    low((.262, -.76, -.27), (.055, .42, .08), (0, 0, -10), coat, twin=True)
    low((0, -.74, -.235), (.215, .44, .02), tone=gum, bev=0)
    mouth(h, j, T, [(.215, -1.30, -.10), (.222, -1.36, -.54)], [(.155, -1.15, -.22), (.165, -1.20, .14)], .078, fit)
    row(h, fit((.31, -1.06, -.20)), fit((.38, -.70, -.23)), 3, (.030, .056, .075), T["tooth"])
    row(j, fit((.225, -.98, -.195)), fit((.30, -.62, -.195)), 3, (.028, .056, .070), T["tooth"])


def dog_face(h, j, T, w=1.0, long=1.0, folds=3, bev=.022, teeth=4, bite=None):
    """the same for a hound: a long square snout, a furrow between the brows, lips that hang. The nose ends at y = -1.8 for long = 1. bev = 0 for the second and third head.
    T["snout"] = (light, coat, shade) of a snout in another colour, bite = ((from, to, thick) of the upper fangs, the same of the lower ones), in the places of head and jaw"""
    light, coat, shade, dark, nose, pit, gum = (T[k] for k in ("light", "coat", "shade", "dark", "nose", "pit", "gum"))
    top, side, under = T.get("snout", (light, coat, shade))
    fit, muz, bar = muzzle(h, w, long)
    h.add((0, .04, .20), (.50, .46, .38), tone=coat, bev=bev)
    muz((0, -.94, .15), (.235, .62, .175), tone=side, bev=bev)
    muz((0, -.98, -.03), (.30, .58, .10), tone=under, bev=bev)
    muz((0, -1.52, .05), (.245, .20, .155), tone=side, bev=.05)
    muz((0, -.94, -.135), (.24, .62, .02), tone=gum, bev=0)
    # forehead in two halves with a furrow, the step between the eyes, the bridge
    h.add((.165, -.14, .59), (.145, .34, .07), (9, 8, 0), light, twin=True, bev=bev)
    muz((0, -.50, .48), (.14, .22, .07), (25, 0, 0), dark, bev=bev)
    muz((0, -.88, .355), (.155, .30, .055), (10, 0, 0), top)
    muz((0, -1.32, .265), (.140, .26, .050), (9, 0, 0), top)
    # the nose
    muz((0, -1.76, .12), (.155, .07, .10), tone=nose, bev=.035)
    muz((0, -1.68, .225), (.135, .12, .035), (9, 0, 0), nose, bev=bev)
    muz((.085, -1.825, .12), (.035, .02, .036), (0, -20, 12), pit, twin=True, bev=0)
    # lips: they rise over the fang and hang behind it; folds of a snarl
    bar((.16, -1.70, .0), (.265, -1.38, .04), (1, -.2, 0), .080, .055, top, bev=.03 if bev else 0)
    bar((.27, -1.42, -.02), (.33, -.62, -.10), (1, 0, 0), .080, .055, side, bev=bev)
    bar((.25, -1.50, -.08), (.325, -.52, -.17), (1, 0, 0), .025, .04, gum, bev=0)
    for i in range(folds):
        bar((.245 + .012 * i, -1.36 + .20 * i, .05), (.165, -1.22 + .20 * i, .30 + .02 * i), (1, 0, .3), .048, .038, top if i % 2 == 0 else side, bev=0)
    bar((.30, -1.02, .05), (.68, -.22, .14), (.8, -.5, .2), .090, .10, light, bev=bev)
    bar((.34, -.86, -.08), (.66, -.06, -.06), (1, -.3, 0), .13, .11, coat, bev=bev)
    h.add((.53, -.08, -.22), (.12, .30, .17), (18, 0, 0), shade, twin=True, bev=bev)
    h.add((.51, -.10, .30), (.12, .32, .20), (0, 0, -6), shade, twin=True, bev=bev)
    # the jaw
    fit, low, _ = muzzle(j, w, long)
    low((0, -.84, -.335), (.215, .58, .09), tone=shade, bev=bev)
    j.add((0, -.36, -.34), (.36, .26, .13), tone=shade, bev=bev)
    low((0, -1.44, -.33), (.185, .15, .125), tone=light, bev=.05)
    low((.232, -.90, -.27), (.052, .52, .08), (0, 0, -7), coat, twin=True, bev=bev)
    low((0, -.88, -.235), (.195, .54, .02), tone=gum, bev=0)
    if bite:
        for q, (a, z, r) in zip((h, j), bite):
            a, z = A(a, float), A(z, float)
            q.lock([a, a * .52 + z * .48 + (.03, 0, 0), a * .20 + z * .80 + (.01, 0, 0), z], (0, -1, 0), r, r, (T["tooth"],), slim=(1, .70, .36), twin=True, part=part_of(q, "Face"))
    mouth(h, j, T, [(.185, -1.60, -.05), (.188, -1.66, -.52)], [(.135, -1.46, -.24), (.143, -1.50, .12)], .074, fit, tongue=(.135, -.74, .40, -1.20, .16), fangs=not bite)
    row(h, fit((.255, -1.36, -.165)), fit((.315, -.76, -.20)), teeth, (.030, .064, .080), T["tooth"])
    row(j, fit((.195, -1.26, -.195)), fit((.265, -.72, -.195)), teeth, (.028, .056, .070), T["tooth"])


def mouth(h, j, T, up, low, r, fit, tongue=(.145, -.62, .34, -1.00, .13), fangs=True):
    """four fangs of three pieces, front teeth between them, the tongue; T["glow"] = its tongue shines"""
    for q, (a, z), s in ((h, up, 1), (j, low, .86)) if fangs else ():
        a, z = fit(a), fit(z)
        q.lock([a, a * .52 + z * .48 + (.012, 0, 0), a * .20 + z * .80, z], (0, -1, 0), r * s, r * s, (T["tooth"],), slim=(1, .66, .32), twin=True, part=part_of(q, "Face"))
    for q, (a, _), z in ((h, up, -.045), (j, low, .035)):
        for x in (.28, .74):
            q.add(fit((a[0] * x, a[1] - .045, a[2] + z)), (.034, .026, .058), tone=T["tooth"], twin=True, part=part_of(q, "Face"), bev=0)
    w, y, l, y2, l2 = tongue
    part = part_of(j, "Glow" if T.get("glow") else "Face")
    j.add(fit((0, y, -.175)), (w, l, .035), (-4, 0, 0), T["tongue"], part=part, bev=0)
    j.add(fit((0, y2, -.165)), (w * .80, l2, .033), (10, 0, 0), T["tongue"], part=part, bev=0)


def row(q, a, z, n, size, tone):
    """n small teeth between two places, each a little smaller than the one before"""
    for t in np.linspace(0, 1, n):
        q.add(a + (z - a) * t, A(size) * (1, 1, 1 - .35 * t), (0, 0, -7), tone, twin=True, part=part_of(q, "Face"), bev=0)


def ear_point(h, parts, a, z, up, tones, w=.185, twin=True, cut=1.0):
    """a pointed ear in three steps with a rim on both sides of a dark inside, on the L side; parts = the two ears, cut = how much of it is there. tones = (coat, tip, inside)"""
    a, z = A(a, float), A(z, float)
    up = X.unit(up)
    k = dict(part=parts, twin=twin, bev=0)
    for c, s, t, tone in (((0, .46), 1, .055, 0), ((.40, .76), .73, .050, 0), ((.70, 1.0), .40, .045, 1)):
        if c[0] < cut:
            h.bar(a, z, up, w * s, t, tones[tone], cut=(c[0], min(c[1], cut)), **k)
    s = np.cross(X.unit(z - a), up)
    for e in (-1, 1):
        h.bar(a + s * w * .84 * e, a + (z - a) * min(cut, .80) + s * w * (.30 + .54 * (1 - cut)) * e, up, .040, .060, tones[1], lift=.05, **k)
    h.bar(a, z, up, w * .66, .03, tones[2], cut=(.05, min(cut, .72)), lift=.035, **k)


def ear_round(h, parts, a, z, up, tones, w=.23):
    """the round ear of a great cat: a broad base, a narrower top, a thick rim round a dark inside. tones = (coat, rim, inside)"""
    a, z = A(a, float), A(z, float)
    up = X.unit(up)
    k = dict(part=parts, twin=True)
    h.bar(a, z, up, w, .075, tones[0], cut=(0, .74), bev=.04, **k)
    h.bar(a, z, up, w * .70, .070, tones[0], cut=(.62, 1), bev=.04, **k)
    s = np.cross(X.unit(z - a), up)
    for e in (-1, 1):
        h.bar(a + s * w * .88 * e + (z - a) * .05, a + (z - a) * .72 + s * w * .88 * e, up, .040, .045, tones[1], lift=.075, bev=0, **k)
        h.bar(a + (z - a) * .66 + s * w * .88 * e, a + (z - a) * .96 + s * w * .40 * e, up, .040, .045, tones[1], lift=.075, bev=0, **k)
    h.bar(a, z, up, w * .76, .03, tones[2], cut=(.05, .86), lift=.065, bev=0, **k)
    for e, t in ((-.38, .52), (.10, .66)):                  # two tufts of hair before the hollow
        h.bar(a + s * w * e, a + (z - a) * t + s * w * e * .6, up, w * .20, .03, tones[1], lift=.095, bev=0, **k)


def trunk(clay, rows, fill, thick=.15, n=10, part="Body", bev=.022):
    """rows = (y, z, rx, rz, half its length, tilt, tones) of every hoop, fill = the tone of what lies inside"""
    for (y0, z0, a, c, *_), (y1, z1, d, e, *_) in zip(rows, rows[1:]):
        clay.bar(part, (0, y0, z0), (0, y1, z1), (0, 0, 1), min(a, d) * .72, min(c, e) * .80, fill, cut=(-.2, 1.2))
    for y, z, rx, rz, long, tilt, tones in rows:
        clay.ring(part, (0, y, z), rx, rz, long, tones, tilt, thick=thick, n=n, bev=bev)


def thigh(clay, tag, h, k, tones, s, e):
    """a thigh with a round top: two blocks turned against each other over the hip, three long muscles that run together at the knee, the knee cap"""
    light, coat, shade, joint, _ = tones
    L, out = "Leg" + tag, A((e, 0, 0))
    clay.add(L, h + (.02 * e, .02, .0), A((.24, .43, .43)) * s, (-20, 0, 0), coat, bev=.07)
    clay.add(L, h + (.05 * e, .02, .0), A((.24, .42, .42)) * s, (25, 0, 0), coat, bev=.07)
    clay.bar(L, h, k, out, .40 * s, .25 * s, shade, bev=.05)
    for (y, z), y1, w, t, tone, b in (((.38, .10), .30, .19, .15, shade, 0), ((-.32, .16), -.17, .20, .15, coat, .05), ((.03, .34), .05, .22, .18, light, .05)):
        clay.bar(L, h + A((.14 * e, y, z)) * s, k + A((.10 * e, y1, .14)) * s, out, w * s, t * s, tone, bev=b)
    clay.add(L, k + (0, .02, .02), A((.29, .33, .30)) * s, (30, 0, 0), shade, bev=.05)


def legs(clay, places, tones, s, claw, gum, toes=(-.345, -.115, .115, .345), w=.104, plain=False, **paw):
    """four legs of an animal with short hair: Clay.leg, the muscles on it, a paw. tones as in Clay.leg, plain = no broken edges on the toes, that saves 60 triangles a toe"""
    light, coat, shade, joint, sole = tones
    for tag, (h, k, r, (x, y)) in places.items():
        h, k, r = (A(q, float) for q in (h, k, r))
        e = 1 if tag[1] == "L" else -1
        out = A((e, 0, 0))
        if tag[0] == "F":                                   # the muscle behind the upper arm, the one on the outside of the lower arm
            clay.leg(tag, h, k, r, (x, y), tones, s=s, tuft=False)
            clay.bar("Leg" + tag, h + (.12 * e * s, .34 * s, .10), k + (.10 * e * s, .30 * s, .22), out, .15 * s, .17 * s, shade, bev=.04)
            clay.bar("Shin" + tag, k + (.19 * e * s, -.10 * s, -.06), k + (r - k) * .62 + (.14 * e * s, -.10 * s, 0), out, .13 * s, .09 * s, light, bev=0)
        else:
            thigh(clay, tag, h, k, tones, s, e)
            d = X.unit(r - k)                               # lower leg: a strong upper end, a thin shaft, the sinew, the calf, the joint, the way down
            for a, z, w1, t, tone, b in ((k - d * .10, r, .235, .20, shade, .04), (k - d * .12, k + (r - k) * .52, .31, .26, coat, .05), (k + (r - k) * .35 + (0, .16 * s, .06), r + (0, .14 * s, .05), .09, .10, joint, 0),
                                         (k + (.10 * e * s, .20 * s, .0), k + (r - k) * .66 + (.08 * e * s, .12 * s, .05), .13, .14, light, 0)):
                clay.bar("Shin" + tag, a, z, out, w1 * s, t * s, tone, bev=b)
            clay.add("Shin" + tag, r, A((.25, .27, .20)) * s, tone=sole[0], bev=.05)
            clay.bar("Shin" + tag, r, (x, y + .16, .30), out, .24 * s, .22 * s, sole[1], bev=.03)
        n = len(clay.all)
        clay.paw("Shin" + tag, x, y, toes, w, sole[1], claw, gum, **paw)
        for q in clay.all[n + 3:] if plain else ():
            q["bev"] = 0


def rope(clay, part, line, r, tones, flat=.92, cross=True, up=(0, 0, 1), bev=.03):
    """a neck or a tail: a turned block for each stretch of a line, with a second one across it that breaks its corners; r = half its width along the way, tones one after the other"""
    r = np.interp(np.linspace(0, 1, len(line) - 1), np.linspace(0, 1, len(r)), r)
    for i, (a, z) in enumerate(zip(line, line[1:])):
        clay.bar(part, a, z, up, r[i] * (.80 if cross else 1), r[i] * flat, tones[i % len(tones)], cut=(-.10, 1.10), bev=bev)
        if cross:
            clay.bar(part, a, z, up, r[i], r[i] * flat * .74, tones[(i + 1) % len(tones)], cut=(-.04, 1.04), bev=0)


def flame(put, p, d, up, long, wide, tones, side, lift=(.05, .30, .62), thick=.085):
    """a tongue of fire of three bars that bends upwards: put(path, up, wide, thick, tones, slim) lays it, side = across it, lift = how much of `up` each bar takes"""
    d, up = X.unit(d), A(up, float)
    q = [A(p, float)]
    for k, share in zip(lift, (.42, .34, .30)):
        q.append(q[-1] + X.unit(d + up * k) * long * share)
    put(q, np.cross(d, side), wide, thick, tones, (.92, 1, .52))


def crystal(clay, part, root, way, long, r, tones):
    """a prism of three blocks: a square one, a second one turned by half a corner that is longer, a thin point; tones = from foot to point"""
    p, d = A(root, float), X.unit(way)
    x = X.unit(np.cross(d, (0, 0, 1.0) if abs(d[2]) < .9 else (0, 1.0, 0)))
    y = np.cross(x, d)
    for a, z, up, w, tone in ((-.12, .64, y, .80, tones[0]), (0, .84, X.unit(x + y), .68, tones[1]), (.60, 1, y, .38, tones[2])):
        clay.bar(part, p + d * long * a, p + d * long * z, up, r * w, r * w, tone)


def bolt(clay, part, a, z, look, w, tone, arms=2, spread=42, seed=1):
    """lightning that forks like a root (the plan of beasts/_bolt.py, never an S), broad side to `look`"""
    from beasts._bolt import root
    a, d = A(a, float), A(z, float) - A(a, float)
    side = X.unit(np.cross(d, look)) * np.linalg.norm(d)
    for p, r in root(arms, spread, seed):
        q = [a + d * s + side * t for s, t in p]
        for i in range(len(q) - 1):
            k = max(.36, (r[i] + r[i + 1]) / 2)
            clay.bar(part, q[i], q[i + 1], look, w * k, w * .6 * k, tone, cut=(-.08, 1.06))


def cloud(clay, part, places, tones, twin=True):
    """heaps of cloud: places = (middle, half sizes, turn); what stands beside the middle comes on both sides. Their edges are broken so far that they look like the clouds of the game"""
    for c, s, rot in places:
        clay.add(part, c, s, rot, tones, twin=twin and abs(c[0]) > .3, bev=.42 * min(s))


def charge(clay, part, n, tone, every=3, bars=3):
    """the last bar of every third lock that was laid since block n goes into a part that shines"""
    for q in clay.all[n + bars - 1::bars * every]:
        q["part"], q["tone"] = part, tone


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
    b.put("Shin" + tag, K.sleeve(c - d * half, c + d * half, (0, -1, 0), .265 * s, .295 * s, cols, steps), studs=False)
    return c, d


def buckle(b, part, at, out, up, size, cols):
    """a square buckle with its pin, on a strap: cols = (dark, metal, light)"""
    o = X.unit(out)
    u = X.unit(A(up, float) - o * (A(up, float) @ o))
    x = np.cross(u, o)
    ro = lambda k, z: [A(at, float) + (x * s * 1.1 + u * t) * size * k + o * z for s, t in ((-1, -.7), (-.7, -1), (.7, -1), (1, -.7), (1, .7), (.7, 1), (-.7, 1), (-1, .7))]      # noqa: E731
    b.put(part, X.rings([ro(1, -.03), ro(1, .06), ro(.82, .08), ro(.60, .05), ro(.60, -.03)], [cols[0], cols[2], cols[1], cols[0], cols[0]], loop=True),
          X.rings([[A(at, float) + x * a * size + u * s * size * .14 + o * z for s, z in ((-1, .0), (1, .0), (1, h), (-1, h))] for a, h in ((-.95, .10), (.55, .09))], [cols[2]]), studs=False)
