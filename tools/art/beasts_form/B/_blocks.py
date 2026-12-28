"""_blocks: the kit of version B of the form brief: an animal in a blocky look made of FEW CLOSED PIECES with wide cut edges; small blocks stand only for what sticks out, and only its
accessories are finely cut. How: docs/FORM_LOOK.md
skull, cheeks, lips, jaw   the four calls of a head, for the usual kinds in HEADS (snout, cat, heavy, beak, flat, mask); brow; eye_blocks: the closed frame of an eye with its lids
Clay    ring: hoops of a trunk, they melt into one closed piece. tube: a limb, a muscle, a finger, a neck along a line. form: any closed piece from rings. leg, paw, talon, horn.
        strands, lock, coat, hair, shingle, feather, web: hair, feathers, scales, skin wings. add, bar: single blocks. put: gives all to the creature without hidden faces
Frame   a place of its own for a head, a jaw, an ear: what is added through it turns (and grows, k) with it. eye_frame: the one of an eye
main()  takes parts, hinges, effect places and the box from the carved builder, empties the parts and lets the creature's own file fill them
    python tools/art/turn.py tools/art/beasts_form/B/<Id>.py out=<scratch folder>              the model, the grey one, all pictures into the scratch folder, B_<Id>.jpg into qa
    python tools/art/turn.py tools/art/beasts_form/B/<Id>.py out=<scratch folder> grey         only the grey one, quicker: for the first rounds
    python tools/art/beasts_form/B/_check.py <Id>                                              the project's check, without Blender"""
import json
import math
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [ART, os.path.join(ART, "beasts"), os.path.join(ART, "beasts_mix")]
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

import beast_facets as F  # noqa: E402
import beast_mix as BM  # noqa: E402
import studlib as S  # noqa: E402
import _fine as X  # noqa: E402

A = np.array


def turn(rot):
    """about x first, then y, then z. x > 0: the back end goes up; y > 0: the L side goes down; z > 0: the front end goes to the L side"""
    a, b, c = np.radians(rot)
    rx = A([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    ry = A([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    rz = A([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return rz @ ry @ rx


def other(part):
    """the part of the other side: LegFL -> LegFR, WingLGlow -> WingRGlow, a part without a side stays itself"""
    return re.sub(r"(?<=[a-zFHM])L(?=$|Glow|Face|[\d_])", "R", part)


FLIP = np.diag((-1.0, 1, 1))


def calm(part):
    """how quiet a part is kept: 1 = a face (one closed form, colour by place, wide broken edges), .7 = body, limbs, hair"""
    return 1.0 if re.match(r"(Head|Jaw|Snout)\d*$", part) else .7


class Clay:
    def __init__(self, middle=3.0, rise=.24):
        self.all, self.forms, self.hoops, self.windows, self.middle, self.rise = [], [], [], [], middle, rise

    def add(self, part, c, h, rot=(0, 0, 0), tone=None, twin=False, bev=.022, R=None, shift=(0, 0, 0), ghost=False):
        """ghost = it is there for what lies on it (a cloth), but nobody can see it and it is not built. shift = how far the twin stands off the mirrored place (a walking animal is not the same on both sides)"""
        R = turn(rot) if R is None else R
        if bev == .022 and calm(part) == 1 and min(h) > .06:     # light rolls over the edges of a face
            bev = max(.031, min(.10, .30 * min(h)))
        k = len(self.all)
        c, h = A(c, float), A(h, float) * (1 + .004 * math.sin(k * 7.3)) + .0016 * (k % 5)        # no two faces in one plane
        self.all.append(dict(part=part, c=c, R=R, h=h, tone=tone, bev=self.edge(bev, h), k=k, ghost=ghost))
        if twin:
            self.all.append(dict(part=other(part), c=FLIP @ c + A(shift, float) + (.0011, 0, .0007), R=FLIP @ R @ FLIP, h=h * 1.001, tone=tone, bev=self.edge(bev, h), k=k, ghost=ghost))

    def hair(self, part, p, out, flow, wide, long, tone, lift=9, thick=.05, twin=True):
        """one bar of hair: rooted at p on a surface that looks along `out`, it lies along `flow`, its end a little off the skin"""
        o = X.unit(out)
        d = X.unit(A(flow, float) - o * (A(flow, float) @ o))
        a = math.radians(lift)
        d, o = d * math.cos(a) + o * math.sin(a), o * math.cos(a) - d * math.sin(a)
        self.add(part, A(p, float) + d * long * .42, (wide / 2, long / 2, thick), tone=tone, twin=twin, bev=0, R=np.stack([np.cross(d, o), d, o], 1))

    def bar(self, part, a, z, up, wide, thick, tone, twin=False, bev=0, cut=(0, 1), lift=0, **k):
        """a block along the line from a to z: wide, thick = half sizes across it, up = where its flat side looks, cut = which piece of the line"""
        a, z = A(a, float), A(z, float)
        d = X.unit(z - a)
        u = X.unit(A(up, float) - d * (A(up, float) @ d))
        self.add(part, a + (z - a) * (cut[0] + cut[1]) / 2 + u * lift, (wide, np.linalg.norm(z - a) * (cut[1] - cut[0]) / 2, thick), tone=tone, twin=twin, bev=bev,
                 R=np.stack([np.cross(d, u), d, u], 1), **k)

    def lock(self, part, path, up, wide, thick, tones, slim=(1, .72, .42), **k):
        """a lock of hair, a feather, a brow, a fin along a path of two or more places: ONE closed piece that gets narrower, with a broad back and slanting sides, cut off at its
        end. tones = one for each stretch, slim = its width there"""
        n = len(path) - 1
        w = [slim[min(i, len(slim) - 1)] for i in range(n)]
        size = [w[0]] + [(w[i] + w[i + 1]) / 2 for i in range(n - 1)] + [w[-1] * .62]
        self.tube(part, path, [(wide * q, thick * (.55 + .45 * q)) for q in size], up, [tones[min(i, len(tones) - 1)] for i in range(n)], twin=k.get("twin", False), n=4)

    def shingle(self, part, c, rx, rz, angles, long, tones, way=(0, 1, 0), lift=5, thick=.045, tip=.70, **k):
        """one calm row of broad feathers, hair or scales round an oval, for breast, back and thighs: the edges of neighbours nearly touch, all point the same way, and the row lies
        close on the one below. Lay the lowest row first and put the next one two thirds of `long` higher, turned by half a step. c, rx, rz, angles as in strands,
        way = where they point, tones = (feather, its tip)"""
        c, way = A(c, float), X.unit(way)
        x = X.unit(np.cross(way, (0, 0, 1.0)))
        u = np.cross(x, way)
        step = math.radians(abs(angles[1] - angles[0]))
        for g in angles:
            a = math.radians(g)
            o = X.unit(x * math.sin(a) / rx + u * math.cos(a) / rz)
            wide = step * math.hypot(rx * math.cos(a), rz * math.sin(a)) / 2 * .97
            q = c + x * math.sin(a) * rx + u * math.cos(a) * rz - o * thick
            d = way * math.cos(math.radians(lift)) + o * math.sin(math.radians(lift))
            self.feather(part, q, q + d * long, o, wide, thick, tones, ((0, .80, 1), (.76, 1, tip)), **k)

    def horn(self, part, path, up, r, tones, slim=(1, .84, .66, .46, .24), **k):
        """a horn, a thorn or a claw: square pieces along a path, each thinner than the last and turned to the next, tones from the root to the tip"""
        path = [A(p, float) for p in path]
        for i, (a, z) in enumerate(zip(path, path[1:])):
            w = r * slim[min(i, len(slim) - 1)]
            self.bar(part, a, z, up, w, w, tones[min(i, len(tones) - 1)], cut=(-.10 if i else 0, 1), bev=.022, **k)

    def leg(self, tag, h, k, w, foot, tones, s=1.0, tuft=True):
        """an animal's leg in the parts Leg<tag> and Shin<tag>: h, k, w = hip, knee, wrist or hock (as the carved leg has them), foot = (x, y) on the ground, tones = (light, coat,
        shade, joint, foot), s = how thick against a wolf. Every joint gets a block that covers it, so that none opens in the walk. The paw is not in it"""
        light, coat, shade, joint, sole = tones
        L, S, h, k, w = "Leg" + tag, "Shin" + tag, *(A(q, float) for q in (h, k, w))
        x, front = 1 if tag[1] == "L" else -1, tag[0] == "F"
        out, z = A((x, 0, 0)), lambda *q: [(a * s, b * s) for a, b in q]                                         # noqa: E731
        if front:                                           # one piece from the shoulder blade to the elbow, its muscle on it
            self.tube(L, [h + A((-.10 * x, .30, .74)) * s, h + A((-.02 * x, .10, .30)) * s, h * .55 + k * .45, k + (0, 0, .10), k - (0, .03, .16)],
                      z((.26, .12), (.45, .25), (.42, .30), (.34, .28), (.24, .22)), out, coat)
            self.tube(L, [h + A((.10 * x, .10, .46)) * s, h + A((.16 * x, .02, .10)) * s, h * .40 + k * .60 + (.13 * x * s, 0, 0), k + (.10 * x * s, 0, .08)],
                      z((.10, .06), (.30, .16), (.26, .15), (.10, .07)), out, light)
            if tuft:
                self.coat(L, k + (.04 * x, .26 * s, .42), (0, 1, .2), (0, .45, -1), 3, 1, .17, .52, (shade,), twin=False)
        else:                                               # haunch and thigh in one, the big muscle on it, the hair of the hind edge
            self.tube(L, [h + A((.0, .22, .50)) * s, h + A((.03 * x, .12, .08)) * s, h * .60 + k * .40, k + (0, .02, .14), k - (0, 0, .16)],
                      z((.34, .14), (.62, .26), (.52, .29), (.35, .28), (.24, .22)), out, coat)
            self.tube(L, [h + A((.14 * x, .16, .34)) * s, h + A((.18 * x, .10, .02)) * s, h * .45 + k * .55 + (.15 * x * s, .02, 0), k + (.10 * x * s, .02, .16)],
                      z((.14, .06), (.40, .15), (.32, .15), (.12, .07)), out, light)
            if tuft:
                self.coat(L, h + (.10 * x, .50 * s, -.22), (.35 * x, 1, .2), (0, .25, -1), 3, 2, .20, .58, (coat, shade), twin=False)
        # lower leg in one piece: a strong upper end, the thin shaft, the joint, the way down to the foot
        e = w - k
        self.tube(S, [k - X.unit(e) * .16 * s, k + e * .14, k + e * .58, w + (0, 0, .10), w - (0, 0, .10), A((foot[0], foot[1] + .16, .30))],
                  z((.25, .22), (.32, .27), (.25, .215), (.265, .23), (.26, .23), (.255, .235)), out, [coat, coat, shade, sole[0], sole[1]])
        if not front:                                       # the sinew behind the shaft
            self.tube(S, [k + e * .20 + (0, .12 * s, 0), k + e * .60 + (0, .16 * s, .03), w + (0, .15 * s, .02)], z((.07, .06), (.10, .10), (.08, .08)), out, shade)

    def web(self, part, one, two, up, tones, thick=.028, billow=.10, twin=True):
        """the skin of a wing between two fingers (lines of places from the hand outwards): overlapping planks in bands across it, each band in two halves that bulge. The outer bands
        do not reach the middle, that makes the hollow edge of the skin in steps. tones = from the hand to the edge"""
        along = lambda line, t: A([np.interp(t, np.linspace(0, 1, len(line)), A(line, float)[:, i]) for i in range(3)])      # noqa: E731
        bands = ((.0, .20, 1), (.17, .37, 1), (.34, .53, 1), (.50, .67, 1), (.64, .80, 1), (.78, .90, .20))
        for i, (t0, t1, reach) in enumerate(bands):
            t = (t0 + t1) / 2
            a, c, d = along(one, t), along(two, t), X.unit(along(one, t1) - along(one, t0) + along(two, t1) - along(two, t0))
            n = X.unit(np.cross(c - a, d))
            n = n if n @ A(up, float) > 0 else -n
            m = (a + c) / 2 + n * billow * np.linalg.norm(c - a) * math.sin(math.pi * min(t, .8))
            wide = (np.linalg.norm(along(one, t1) - along(one, t0)) + np.linalg.norm(along(two, t1) - along(two, t0))) / 4
            for q in (a, c):
                self.bar(part, q, q + (m - q) * (1.03 if reach == 1 else reach), n, wide, thick, tones[min(i, len(tones) - 1)], lift=-.012 * i, twin=twin)

    def feather(self, part, p, q, up, wide, thick, tones, steps=((0, .74, 1), (.70, .89, .86), (.86, 1, .52)), shaft=None, lift=0, **k):
        """a flat feather from its root p to its tip q in pieces that get narrower: steps = (from, to, width), tones = one for each piece, shaft = the tone of its rib"""
        for i, (a, z, w) in enumerate(steps):
            self.bar(part, p, q, up, wide * w, thick * (1 - .10 * i), tones[min(i, len(tones) - 1)], cut=(a, z), lift=lift, **k)
        if shaft:
            self.bar(part, p, q, up, max(.022, wide * .11), thick * 1.35, shaft, cut=(.25, .82), lift=lift, **k)

    def vane(self, part, p, q, up, wide, thick, tones, lift=0.0, roll=0.0, twin=False):
        """one broad feather in one closed piece from its root p to its tip q: narrow at the root, a soft ridge along its middle, thin edges, a blunt point. up = the side it
        shows, tones = (most of it, its end) or one more between them, roll = degrees it is turned about its own length, so that it lies with one edge under its neighbour"""
        p, q = A(p, float), A(q, float)
        d = X.unit(q - p)
        x = X.unit(np.cross(d, up))
        n, a = np.cross(x, d), math.radians(roll)
        x, n = x * math.cos(a) - n * math.sin(a), n * math.cos(a) + x * math.sin(a)
        rings = []
        for t, w in ((0, .50), (.22, .86), (.55, 1.0), (.80, .94), (1.0, .38)):
            c = p + (q - p) * t + n * lift
            rings.append([c - x * wide * w, c + n * thick * (1 - .45 * t), c + x * wide * w, c - n * thick * .6 * (1 - .45 * t)])
        self.form(part, rings, [tones[0]] * (5 - len(tones)) + list(tones[1:]), twin=twin, k=len(self.all) + len(self.forms))

    def spike(self, part, path, up, r, tones, slim=(1, .60, .18), twin=False):
        """a horn, a thorn, a claw, a tooth in one closed piece along a path; r = half as thick as its root, slim = how thick it is from the root to the tip"""
        w = np.interp(np.linspace(0, 1, len(path)), np.linspace(0, 1, len(slim)), slim) * r
        self.tube(part, path, [(q, q) for q in w], up, [tones[min(i, len(tones) - 1)] for i in range(len(path) - 1)], twin=twin, n=8 if r > .15 else 4)

    def skin(self, part, one, two, up, tones, sag=.20, billow=.10, thick=.03, twin=True):
        """the skin of a wing between two fingers (lines of places from the hand outwards) in one closed piece: it bulges, its outer edge is drawn in between the fingers. tones = from
        the hand to the edge -> at(t, u): the place on it t of the way out and u of the way across, and its direction"""
        along = lambda line, t: A([np.interp(t, np.linspace(0, 1, len(line)), A(line, float)[:, i]) for i in range(3)])      # noqa: E731

        def at(t, u):
            a, c = along(one, t), along(two, t)
            n = X.unit(np.cross(c - a, a - along(one, 0) + c - along(two, 0)))
            n, arch = n if n @ A(up, float) > 0 else -n, 4 * u * (1 - u)
            k = t - sag * arch * t ** 3
            return along(one, k) * (1 - u) + along(two, k) * u + n * billow * np.linalg.norm(c - a) * math.sin(math.pi * min(t, .8)) * arch, n
        rings, across = [], (0, .25, .5, .75, 1)
        for t in np.linspace(.05, 1, len(tones) + 1):
            top = [at(t, u) for u in across]
            h = thick if t < 1 else 0
            rings.append([p + n * h for p, n in top] + [p - n * h for p, n in top[::-1]])
        self.form(part, rings, list(tones), twin=twin, solid=False, k=len(self.all) + len(self.forms))
        return at

    def talon(self, part, x, y, skin, claw, long=1.0, w=.15, high=.30, toes=((-30, .92), (0, 1), (30, .92), (180, .58)), **k):
        """a bird's foot: every toe has two members with a scale over the joint and a claw of three pieces that hooks into the ground"""
        self.add(part, (x, y, high * .95), (w * 1.6, w * 1.8, high * .62), tone=skin, bev=.05, **k)
        for a, q in toes:
            d = A((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
            o, l = A((x, y, 0)), long * q
            at = lambda t, z: o + d * l * t + (0, 0, z)                                                          # noqa: E731, B023
            self.bar(part, at(.0, high), at(.50, high * .74), (0, 0, 1), w, high * .40, skin, bev=.022, **k)
            self.bar(part, at(.44, high * .56), at(.80, high * .50), (0, 0, 1), w * .92, high * .44, skin, bev=.022, **k)
            self.bar(part, at(.36, high * 1.10), at(.60, high * .95), (0, 0, 1), w * .74, high * .16, skin, **k)
            self.lock(part, [at(.74, high * .62), at(.95, high * .74), at(1.10, high * .46), at(1.16, .02)], (0, 0, 1), w * .62, high * .22, (claw,), slim=(1, .74, .42), **k)

    def strands(self, part, c, rx, rz, angles, long, wide, tones, back=(0, 1, 0), curl=((.50, .02, .38), (.22, .22, .34), (.34, .40, .28)), thick=.055, slim=(1, .74, .36)):
        """a round of long locks on an oval: c = its middle, rx, rz = half sizes, angles = degrees from the top round to the sides
        (for hair that hangs down: from the back round to the breast), back = the way the hair grows, tones = the
        colours of a lock from root to tip, one lock after the other. curl = for each bar how far it lifts off the skin, how far it falls, which share of the length it has"""
        c, back = A(c, float), X.unit(back)
        x = X.unit(np.cross(back, (0, 0, 1.0)))
        u = np.cross(x, back)
        for i, g in enumerate(angles):
            a = math.radians(g)
            o = X.unit(x * math.sin(a) / rx + u * math.cos(a) / rz)
            p = [c + x * math.sin(a) * rx * .93 + u * math.cos(a) * rz * .93 + back * .04 * math.sin(i * 1.9)]
            for rise, fall, share in curl:
                p.append(p[-1] + X.unit(back + o * rise - A((0, 0, fall))) * long * (1 + .12 * math.sin(i * 2.3 + rx * 9)) * share)
            self.lock(part, p, o, wide * (1 - .10 * (i % 2)), thick, tones[i % len(tones)], slim=slim)

    def paw(self, part, x, y, xs, w, sole, claw, web=None, wide=.41, long=1.0, high=1.0, hook=1.0, **k):
        """a paw on the ground: back of the hand, knuckles, toes in two steps, webs, claws of two blocks in their beds, a pad behind. xs = where the toes stand, w = half
        the width of one, long and high = how far it reaches forward and up, hook = how large the claws are"""
        g = lambda c, h, rot=(0, 0, 0), tone=sole, **q: self.add(part, c, h, rot, tone, **q, **k)                    # noqa: E731
        g((x, y, .33 * high), (wide, .42 * long, .16 * high), (7, 0, 0))
        g((x, y - .20 * long, .45 * high), (wide * .85, .20, .08), (15, 0, 0))
        g((x, y + .36 * long, .13), (wide * .73, .17, .125))
        for i, t in enumerate(xs):
            yaw = 34 * t * (.41 / wide)
            d = A((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0))
            q = A((x + t, y - .30 * long, 0))
            g(q + d * .16 + (0, 0, .235 * high), (w, .22, .12 * high), (12, 0, yaw))
            g(q + d * .36 + (0, 0, .30 * high), (w * .92, .09, .05), (16, 0, yaw))
            g(q + d * .42 + (0, 0, .13), (w * .94, .13, .115), (0, 0, yaw))
            g(q + d * (.51 + .05 * hook) + (0, 0, .13), (w * .56, .04 + .05 * hook, .055 * hook ** .5), (10, 0, yaw), claw)
            g(q + d * (.53 + .13 * hook) + (0, 0, .085), (w * .36, .055 * hook, .035 * hook ** .5), (24, 0, yaw), claw, bev=0)
            if i and web:
                g((x + (t + xs[i - 1]) / 2, y - .30 * long - .18, .12), (.05, .17, .05), (6, 0, yaw / 2), web, bev=0)

    def coat(self, part, p, out, flow, cols, rows, wide, long, tones, lift=11, thick=.04, step=.60, twin=True):
        """a bunch of hair: rows of bars that all lie one way, each row over the roots of the next like shingles, every second row half a bar to the side.
        p = the middle of the first row, out = away from the skin, flow = the way the hair grows, tones = from the first row to the last. The roots lie in the skin"""
        o = X.unit(out)
        d = X.unit(A(flow, float) - o * (A(flow, float) @ o))
        s = np.cross(d, o)
        for r in range(rows):
            for c in range(cols - r % 2):
                k = r * 5 + c * 3
                q = A(p, float) - o * thick * 1.7 + d * long * step * r + s * wide * 1.06 * (c - (cols - 1 - r % 2) / 2) + d * long * .10 * math.sin(k * 2.1)
                self.hair(part, q, o, d, wide * (1 - .10 * (k % 3 == 1)), long * (1 + .26 * math.sin(k * 1.7 + 1)), tones[min(r + (k % 3 == 2), len(tones) - 1)], lift, thick, twin)

    def ring(self, part, c, rx, rz, long, tones, tilt=0, thick=.17, n=10, bev=.022, under=()):
        """one hoop of a trunk round a line that runs along the body; hoops that stand one behind the other melt into one closed piece. rx, rz = how wide and high its outside
        is, long = half its length, tones = from the top round to the belly, n = its sides, tilt = degrees it leans"""
        T = turn((tilt, 0, 0))
        self.hoops.append(dict(part=part, c=A(c, float), rx=rx, rz=rz, long=long, tones=list(tones), T=T, d=T @ A((0, 1.0, 0)), n=n))

    def form(self, part, rings, tones, twin=False, solid=True, k=0):
        """one closed piece from rings of places that lie one behind the other (each with the same number of corners): a skull with its snout, a cheek, a jaw. tones = one
        tone, or one for each span between two rings. solid = what lies inside it is hidden (not for a frame with a window)"""
        rings = [A(q, float) for q in rings]
        tones = list(tones) if isinstance(tones, list) else [tones] * (len(rings) - 1)
        for flip in (False, True) if twin else (False,):
            q = [r @ FLIP + (.0011, 0, .0007) for r in rings] if flip else rings
            self.forms.append(dict(part=other(part) if flip else part, rings=q, tones=tones, k=k + len(self.forms), solid=solid))

    @staticmethod
    def sides(m):
        """the faces of a form -> [(corners, direction, tone)], and for each stretch the planes that bound it"""
        q, n, faces, cells = m["rings"], len(m["rings"][0]), [], []
        for a, z, tone in zip(q, q[1:], m["tones"]):
            mid, planes = (a.mean(0) + z.mean(0)) / 2, []
            for i in range(n):
                t = tone[i] if isinstance(tone, list) else tone
                p = A([a[i], a[(i + 1) % n], z[(i + 1) % n], z[i]])
                d = np.cross(p[2] - p[0], p[3] - p[1])
                if np.linalg.norm(d) < 1e-9:
                    continue
                d = X.unit(d)
                if m["solid"] and d @ (p.mean(0) - mid) < 0:
                    p, d = p[::-1], -d
                faces.append((p, d, t))
                planes.append((d, p.mean(0)))
            if m["solid"]:
                w = X.unit(z.mean(0) - a.mean(0))
                planes += [(-w, a.mean(0) - w * .002), (w, z.mean(0) + w * .002)]
                cells.append((A([d for d, _ in planes]), A([d @ p for d, p in planes])))
        if m["solid"]:
            for p, w, tone in ((q[0], X.unit(q[0].mean(0) - q[1].mean(0)), m["tones"][0]), (q[-1], X.unit(q[-1].mean(0) - q[-2].mean(0)), m["tones"][-1])):
                d = sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1))
                faces.append((p if d @ w > 0 else p[::-1], w, tone[0] if isinstance(tone, list) else tone))
        else:                                               # a frame: its first ring tells what is outside
            v = sum(np.dot(p[0], np.cross(p[i], p[i + 1])) for p, _, _ in faces for i in (1, 2))
            c = np.vstack(q).mean(0)
            v = sum(np.dot(p[0] - c, np.cross(p[i] - c, p[i + 1] - c)) for p, _, _ in faces for i in (1, 2))
            faces = [(p, d, t) if v > 0 else (p[::-1], -d, t) for p, d, t in faces]
        return faces, cells

    def covered(self, pts, part, but=None):
        """which of these places lie inside a form of the part"""
        self.melt()
        got = np.zeros(len(pts), bool)
        lo, hi = pts.min(0), pts.max(0)
        for m in self.forms:
            if m["part"] == part and m is not but and m["solid"]:
                if "box" not in m:
                    q = np.vstack(m["rings"])
                    m["box"], m["cells"] = (q.min(0), q.max(0)), self.sides(m)[1]
                if (m["box"][0] < hi).all() and (m["box"][1] > lo).all():
                    for N, D in m["cells"]:
                        got |= (pts @ N.T < D - .001).all(1)
        return got

    def tube(self, part, line, sizes, up, tones, cut=.32, twin=False, n=8):
        """one closed piece along a line: a limb, a finger, a tail, a muscle. sizes = (half width across, half thickness towards `up`) at every place of the line, tones = one tone
        or one for each stretch, cut = how far the corners are cut (against the smaller size)"""
        line, rings = [A(q, float) for q in line], []
        for i, (q, (w, t)) in enumerate(zip(line, sizes)):
            d = X.unit(X.unit(line[min(i + 1, len(line) - 1)] - q if i < len(line) - 1 else q - line[i - 1]) + X.unit(q - line[i - 1] if i else line[1] - q))
            u = X.unit(A(up, float) - d * (A(up, float) @ d))
            x, c = np.cross(d, u), cut * min(w, t)
            rings.append(X.square(q, x, u, w, t, c) if n == 8 else [q + x * w * a + u * t * b for a, b in ((-1, -1), (1, -1), (.62, 1), (-.62, 1))])
        self.form(part, rings, tones, twin=twin, k=len(self.all) + len(self.forms))

    def melt(self):
        """hoops (ring) of one trunk that stand one behind the other become one closed piece"""
        if not self.hoops:
            return
        chain, chains = [], []
        for h in self.hoops:
            if chain:
                a = chain[-1]
                if not (a["part"] == h["part"] and a["n"] == h["n"] and np.linalg.norm(h["c"] - a["c"]) < 1.7 * (a["long"] + h["long"]) and a["d"] @ h["d"] > .5):
                    chains.append(chain)
                    chain = []
            chain.append(h)
        chains.append(chain)
        self.hoops = []
        for chain in chains:
            nodes = [(h["c"], h["T"], h["rx"], h["rz"], h) for h in chain]
            way = X.unit(chain[-1]["c"] - chain[0]["c"]) if len(chain) > 1 else chain[0]["d"]
            for h, e in ((chain[0], -1), (chain[-1], 1)):   # both ends close in a cut edge
                d = h["d"] * (1 if h["d"] @ way > 0 else -1) * e
                ends = [(h["c"] + d * h["long"] * f, h["T"], h["rx"] * q, h["rz"] * q, h) for f, q in ((.80, 1.0), (1.05, .84))]
                nodes = ends[::-1] + nodes if e < 0 else nodes + ends
            n = chain[0]["n"]
            rings, tones = [], []
            for c, T, rx, rz, h in nodes:
                g = 2 * math.pi * (np.arange(n) - .5) / n
                rings.append([c + T @ A((math.sin(t) * rx, 0, math.cos(t) * rz)) / math.cos(math.pi / n) for t in g])
                tones.append([h["tones"][min(min(i, n - i), len(h["tones"]) - 1)] for i in range(n)])
            self.forms.append(dict(part=chain[0]["part"], rings=[A(q) for q in rings], tones=tones[:-1], k=len(self.all), solid=True))

    def hit(self, part, p, way):
        """where a line that comes from outside against `way` through p meets the blocks of a part"""
        self.melt()
        mine = [q for q in self.all if q["part"] == part]
        w = X.unit(way)
        for t in np.arange(6, -6, -.01):
            q = A(p, float) + w * t
            if any((np.abs((q - m["c"]) @ m["R"]) < m["h"]).all() for m in mine) or self.forms and self.covered(q[None], part)[0]:
                return q
        return A(p, float)

    def edges(self, part, y0, y1):
        """(x, z) of points on the blocks of a part between two places along the body; hair does not count"""
        got = []
        for m in self.all:
            if m["part"] == part and m["h"].min() > .10:
                k = A([(x, y, z) for x in (-1, 1) for y in np.linspace(-1, 1, 9) for z in (-1, 1)], float) * m["h"]
                w = k @ m["R"].T + m["c"]
                got += [(q[0], q[2]) for q in w if y0 < q[1] < y1]
        self.melt()
        for m in self.forms:
            if m["part"] == part and m["solid"] and np.ptp(np.vstack(m["rings"]), axis=0).min() > .5:
                for a, z in zip(m["rings"], m["rings"][1:]):
                    got += [(q[0], q[2]) for t in np.linspace(0, 1, 7) for q in a * (1 - t) + z * t if y0 < q[1] < y1]
        return got

    @staticmethod
    def edge(bev, h):
        """broken edges only where a block is large enough to show them, the broader the larger it is; bev above .03 = a soft block (lips, rump)"""
        if bev > .03:
            return min(bev, .48 * h.min())
        return min(max(bev, .10 * h.min()), .045) if bev and h.min() > .070 and np.sort(h)[1] > .125 else 0

    def polys(self, q):
        """the faces of one block: [(corners, how much lighter)]"""
        h, b, out = q["h"], q["bev"], []
        s3 = [A(s, float) for s in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
        for n in s3:
            a = int(np.argmax(np.abs(n)))
            u, v = [i for i in range(3) if i != a]
            pts = []
            for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                p = n * h
                p[u], p[v] = su * (h[u] - b), sv * (h[v] - b)
                pts.append(p)
            out.append((A(pts), n, 0))
        if b > .004:
            for a in range(3):                              # the twelve edges
                u, v = [i for i in range(3) if i != a]
                for su in (-1, 1):
                    for sv in (-1, 1):
                        pts = []
                        for sa, (hu, hv) in ((-1, (h[u], h[v] - b)), (1, (h[u], h[v] - b)), (1, (h[u] - b, h[v])), (-1, (h[u] - b, h[v]))):
                            p = np.zeros(3)
                            p[a], p[u], p[v] = sa * (h[a] - b), su * hu, sv * hv
                            pts.append(p)
                        n = np.zeros(3)
                        n[u], n[v] = su, sv
                        out.append((A(pts), n / math.sqrt(2), 1))
            for sx in (-1, 1):                              # the eight corners
                for sy in (-1, 1):
                    for sz in (-1, 1):
                        s = A((sx, sy, sz), float)
                        out.append((A([s * (h - b * A(e)) for e in ((0, 1, 1), (1, 0, 1), (1, 1, 0))]), s / math.sqrt(3), 1))
        got, turned = [], np.linalg.det(q["R"]) < 0
        for p, n, edge in out:
            if (np.cross(p[1] - p[0], p[2] - p[0]) @ n < 0) != turned:
                p = p[::-1]
            got.append((p @ q["R"].T + q["c"], q["R"] @ n, edge))
        return got

    def put(self, b, grey=None):
        """-> triangles per part"""
        count = {}
        self.melt()
        for part in {q["part"] for q in self.all + self.forms}:
            mine = [q for q in self.all if q["part"] == part and not q["ghost"]]
            polys, cols, plan = [], [], []
            if mine:
                C, H, Rs = A([q["c"] for q in mine]), A([q["h"] - .35 * q["bev"] for q in mine]), A([q["R"] for q in mine])
                reach = np.linalg.norm(H, axis=1)
            for i, q in enumerate(mine):
                near = [j for j in range(len(mine)) if j != i and np.linalg.norm(C[j] - C[i]) < reach[i] + reach[j]]
                plan += [(p, n, edge, q["tone"], q["k"], near, None) for p, n, edge in self.polys(q)]
            for m in self.forms:
                if m["part"] == part:
                    plan += [(p, n, 0, tone, m["k"], list(range(len(mine))), m) for p, n, tone in self.sides(m)[0]]
            cells = [c for m in self.forms if m["part"] == part and m["solid"] for c in self.sides(m)[1]]
            z = np.concatenate([p[:, 2] for p, *_ in plan])
            self.span = (z.min() + z.max()) / 2, max(1e-6, np.ptp(z) / 2)
            for p, n, edge, tone, k, near, form in plan:
                if near or cells:
                    if len(p) == 4:
                        t, w = np.linspace(.02, .98, 7), np.linspace(.05, .95, 2 if edge else 7)
                        pts = A([p[0] * (1 - s) * (1 - r) + p[1] * s * (1 - r) + p[2] * s * r + p[3] * (1 - s) * r for s in t for r in w])
                    else:
                        pts = np.vstack([p, p.mean(0)])
                    pts = pts + n * .003
                    hid = np.zeros(len(pts), bool)
                    if near:
                        hid |= (np.abs(np.einsum("nij,pni->pnj", Rs[near], pts[:, None] - C[near][None])) < H[near][None]).all(2).any(1)
                    if form is None:
                        for N, D in cells:
                            hid |= (pts @ N.T < D - .001).all(1)
                    else:
                        hid |= self.covered(pts, part, form)
                    if hid.all():
                        continue
                polys.append(p.view(X.Kept))
                cols.append(self.colour(tone, k, n, edge, p[:, 2].mean(), calm(part)) if grey is None else A(grey, float))
            b.put(part, F.Skin(polys, cols), studs=False)
            count[part] = sum(len(p) - 2 for p in polys)
        return count

    def colour(self, tone, k, n, edge, z, quiet=0.0):
        """three tones: light on top, the tone itself on the sides, dark below. fur(): lighter towards the back, darker towards the ground too. quiet = how far the colour
        follows only the place: then no block has a light and a dark side of its own, and the whole face runs softly from light to shade"""
        w, side = math.sin(k * 12.9898) * (1 - quiet), 1 - .75 * quiet
        if len(tone) == 5:
            t = tone[4] * (1 - .55 * quiet) + n[2] * (.34 if n[2] > 0 else .45) * side + self.rise * (z - self.middle) + .07 * w + .10 * edge * (1 - quiet)
            t += .24 * quiet * (z - self.span[0]) / self.span[1]
            return F.ramp(list(zip((-1.2, -.6, 0, 1), tone[3::-1])), float(np.clip(t, -1.2, 1)))
        top, mid, low = (A(c, float) for c in tone)
        c = mid + (top - mid) * min(1, max(0, n[2]) * 1.25) * side if n[2] >= 0 else mid + (low - mid) * min(1, -n[2] * 1.25) * side
        c = c * (1 + .035 * w)
        return np.clip(X.lighter(c, .10 * (1 - quiet)) if edge else c, 0, 255)


def fur(light, coat, dark, seam):
    """the four tones of a coat -> a function that gives a tone for blocks: 0 = the coat itself, .3 = lighter, -.5 = in the shade"""
    return lambda step=0.0: (light, coat, dark, seam, step)


def light():
    """(from version A) petlight lights a face by its corners, and a corner that lies inside a neighbour made the whole face dark. Here the light of a corner is the best of
    three places on its way to the middle of the face. Only in this Blender, the shared file stays as it is"""
    import types

    import petlight as L
    text, was = open(L.__file__, encoding="utf-8").read(), "np.minimum(long * .3, size * .006)"
    assert text.count(was) == 1, "tools/art/petlight.py has changed: light() no longer finds its line"
    ways = []
    for q in (.10, .35, .60):
        m = types.ModuleType("petlight")
        m.__file__ = L.__file__
        exec(compile(text.replace(was, f"np.minimum(long * {q}, size * .09)"), L.__file__, "exec"), m.__dict__)
        ways.append(m.forms)
    soft = lambda v: np.where(v < 0, v * .55, v)            # shade stays soft: a groove between two blocks is no abyss      # noqa: E731
    L.forms = lambda *a: [soft(np.max(k, 0)) for k in zip(*[f(*a) for f in ways])]


class Frame:
    def __init__(self, clay, part, o, rot=(0, 0, 0), R=None, twin=False, tone=None, k=1.0):
        self.clay, self.part, self.o, self.R, self.twin, self.tone, self.k = clay, part, A(o, float), turn(rot) if R is None else R, twin, tone, k

    def at(self, p):
        return self.R @ A(p, float) * self.k + self.o

    def _own(self, tone, twin, part, q):
        return dict(q, part=part or self.part, tone=tone or self.tone, twin=self.twin if twin is None else twin)

    def add(self, c, h, rot=(0, 0, 0), tone=None, twin=None, part=None, bev=.022, **q):
        self.clay.add(c=self.at(c), h=A(h, float) * self.k, bev=bev, R=self.R @ turn(rot), **self._own(tone, twin, part, q))

    def bar(self, a, z, up, wide, thick, tone=None, twin=None, part=None, **q):
        self.clay.bar(a=self.at(a), z=self.at(z), up=self.R @ A(up, float), wide=wide * self.k, thick=thick * self.k, **self._own(tone, twin, part, q))

    def form(self, sections, tones, twin=None, part=None):
        """a closed form along y. A section of a skull, a snout, a jaw = (y, bottom, top, half width below, half width above, how far the corners are cut); of a cheek
        = (y, (inside, outside), bottom, top, cut), it comes on both sides"""
        rings, side = [], isinstance(sections[0][1], tuple)
        for q in sections:
            if side:
                y, (x0, x1), z0, z1, c = q
                o = [(x1 - c, z0), (x1, z0 + c), (x1, z1 - c), (x1 - 1.3 * c, z1), (x0, z1), (x0, z0)]
            else:
                y, z0, z1, w0, w1, c = q
                o = [(w0 - c, z0), (w0, z0 + c), (w1, z1 - c), (w1 - c, z1), (c - w1, z1), (-w1, z1 - c), (-w0, z0 + c), (c - w0, z0)]
            rings.append([self.at((x, y, z)) for x, z in o])
        self.clay.form(part or self.part, rings, tones, twin=side if twin is None else twin)

    def coat(self, p, out, flow, cols, rows, wide, long, tones, twin=True, part=None, **q):
        self.clay.coat(part or self.part, self.at(p), self.R @ A(out, float), self.R @ A(flow, float), cols, rows, wide * self.k, long * self.k, tones, twin=twin, **q)


# the usual heads, in the measures of a carved head (skull about .5 to each side, y to the front is minus). skull, jaw = (y, bottom, top, half width below, half width above,
# cut); cheek, lip = (y, (inside, outside), bottom, top, cut)
HEADS = {
    "snout": dict(                                          # wolf, fox, dragon, horse
        skull=[(.44, -.12, .56, .44, .36, .12), (.10, -.20, .635, .52, .40, .14), (-.34, -.20, .61, .50, .34, .12), (-.66, -.17, .45, .37, .20, .09), (-1.08, -.145, .335, .285, .150, .07),
               (-1.50, -.125, .25, .235, .125, .06), (-1.66, -.06, .215, .19, .115, .05)],
        cheek=[(-1.04, (.10, .262), -.145, .0, .05), (-.68, (.10, .47), -.20, .10, .07), (-.16, (.10, .64), -.34, .17, .10), (.16, (.10, .66), -.38, .17, .10), (.40, (.10, .52), -.30, .10, .08)],
        jaw=[(-.06, -.50, -.20, .36, .34, .08), (-.50, -.47, -.235, .31, .27, .07), (-1.05, -.43, -.235, .225, .205, .05), (-1.40, -.43, -.20, .17, .155, .05), (-1.50, -.38, -.24, .12, .12, .03)],
        lip=[(-1.62, (.05, .165), -.09, .03, .03), (-1.42, (.08, .278), -.105, .045, .05), (-1.02, (.10, .335), -.150, .010, .055), (-.62, (.10, .430), -.215, -.050, .055), (-.40, (.10, .47), -.24, -.11, .04)]),
    "cat": dict(                                            # lion, leopard, owl-like masks with a short muzzle
        skull=[(.44, -.22, .54, .46, .38, .14), (.08, -.34, .63, .58, .44, .17), (-.32, -.34, .57, .56, .38, .15), (-.58, -.24, .39, .40, .27, .11), (-.82, -.13, .25, .29, .19, .07),
               (-1.02, -.09, .19, .23, .15, .06), (-1.12, -.05, .15, .18, .12, .04)],
        cheek=[(-.84, (.10, .29), -.23, -.01, .06), (-.48, (.10, .54), -.34, .06, .10), (.0, (.10, .70), -.40, .10, .13), (.32, (.10, .60), -.34, .06, .11)],
        jaw=[(-.02, -.54, -.24, .38, .36, .10), (-.42, -.51, -.26, .33, .29, .08), (-.80, -.47, -.26, .24, .22, .06), (-.98, -.44, -.23, .18, .16, .05), (-1.05, -.39, -.26, .13, .13, .03)],
        lip=[(-1.13, (.020, .20), -.19, -.01, .05), (-.96, (.020, .315), -.23, .02, .07), (-.72, (.04, .42), -.28, -.03, .08), (-.46, (.08, .52), -.33, -.12, .07)]),
    "heavy": dict(                                          # capybara, bear, mammoth, rhino, tortoise: deep and blunt, a flat line from crown to nose
        skull=[(.46, -.34, .38, .50, .42, .11), (.25, -.43, .455, .61, .48, .13), (-.26, -.455, .478, .64, .48, .13), (-.52, -.46, .43, .585, .39, .11), (-.86, -.22, .38, .50, .34, .09),
               (-1.21, -.11, .335, .45, .30, .08), (-1.40, -.06, .30, .40, .27, .07)],
        cheek=[(-.84, (.16, .48), -.30, .02, .05), (-.60, (.16, .60), -.34, .065, .07), (-.25, (.16, .73), -.43, .09, .10), (.09, (.16, .735), -.42, .085, .10), (.34, (.16, .60), -.32, .065, .07)],
        jaw=[(-.10, -.60, -.31, .44, .46, .09), (-.60, -.56, -.31, .41, .44, .08), (-1.12, -.50, -.31, .36, .40, .07), (-1.38, -.45, -.31, .29, .33, .05), (-1.44, -.41, -.34, .22, .25, .03)],
        lip=[(-1.38, (.022, .34), -.265, .0, .06), (-1.16, (.022, .485), -.280, .02, .08), (-.84, (.12, .55), -.300, -.03, .08), (-.56, (.14, .60), -.38, -.12, .06)]),
    "beak": dict(                                           # birds: the skull is round, lip = the edge of the upper beak, which is a form of its own
        skull=[(.54, -.24, .40, .36, .30, .12), (.24, -.36, .56, .50, .38, .16), (-.18, -.36, .56, .50, .36, .16), (-.46, -.27, .44, .36, .25, .12), (-.60, -.17, .35, .26, .18, .08)],
        cheek=[(-.56, (.08, .26), -.24, .0, .06), (-.24, (.10, .50), -.36, .06, .10), (.14, (.10, .56), -.36, .06, .11), (.40, (.10, .46), -.26, .04, .09)],
        jaw=[(-.20, -.40, -.17, .28, .26, .07), (-.56, -.34, -.18, .20, .19, .05), (-.92, -.29, -.18, .12, .115, .03), (-1.14, -.25, -.185, .05, .05, .015)],
        lip=[(-.46, (.0, .25), -.09, .37, .07), (-.80, (.0, .205), -.10, .33, .06), (-1.10, (.0, .150), -.09, .26, .05), (-1.24, (.0, .10), -.06, .19, .035)]),
    "flat": dict(                                           # frog, fish, shark, snake: low and wide, the mouth runs far back
        skull=[(.50, -.30, .34, .64, .50, .13), (.08, -.36, .44, .82, .60, .17), (-.44, -.35, .37, .80, .54, .16), (-.86, -.30, .24, .62, .40, .12), (-1.06, -.22, .14, .44, .29, .08)],
        cheek=[(-.74, (.16, .64), -.32, -.08, .07), (-.28, (.16, .86), -.38, -.04, .09), (.18, (.16, .88), -.38, -.02, .10), (.46, (.16, .72), -.32, -.02, .08)],
        jaw=[(.04, -.62, -.36, .72, .72, .10), (-.46, -.58, -.37, .70, .72, .09), (-.86, -.53, -.35, .54, .57, .07), (-1.02, -.48, -.36, .38, .41, .05)],
        lip=[(-1.05, (.0, .41), -.29, -.15, .04), (-.86, (.10, .645), -.34, -.18, .05), (-.44, (.14, .83), -.40, -.22, .05), (.04, (.16, .87), -.42, -.24, .05)]),
    "mask": dict(                                           # insects: a shield that gets narrow below, no lips
        skull=[(.30, -.26, .40, .32, .40, .11), (-.06, -.46, .52, .34, .54, .14), (-.40, -.60, .46, .27, .48, .12), (-.60, -.58, .33, .19, .35, .09), (-.68, -.50, .22, .13, .24, .06)],
        cheek=[(-.50, (.06, .30), -.44, -.10, .06), (-.16, (.08, .50), -.46, .02, .09), (.16, (.08, .46), -.36, .06, .09)],
        jaw=[(-.10, -.74, -.52, .22, .24, .06), (-.42, -.76, -.56, .17, .19, .05), (-.62, -.72, -.56, .11, .13, .03)],
        lip=[(-.66, (.0, .14), -.58, -.50, .02), (-.44, (.04, .24), -.60, -.50, .03), (-.10, (.06, .30), -.56, -.46, .03)]),
}


def _sized(rows, wide, high, long):
    return [(y * (long if y < 0 else 1), *([tuple(x * wide for x in q[0]), q[1] * high, q[2] * high, q[3]] if isinstance(q[0], tuple) else [q[0] * high, q[1] * high, q[2] * wide, q[3] * wide, q[4]]))
            for y, *q in rows]


def skull(f, tone, kind="snout", wide=1.0, high=1.0, long=1.0, rows=None):
    """call 1 of 4: skull and snout in one closed piece. f = the Frame of the head, kind = one of HEADS, wide, high, long = against it, rows = own sections instead"""
    f.form(_sized(rows or HEADS[kind]["skull"], wide, high, long), tone)


def cheeks(f, tone, kind="snout", wide=1.0, high=1.0, long=1.0, rows=None):
    """call 2: a cheek on each side, from the lip under the eye to the corner of the jaw"""
    f.form(_sized(rows or HEADS[kind]["cheek"], wide, high, long), tone)


def jaw(j, tone, kind="snout", wide=1.0, high=1.0, long=1.0, rows=None):
    """call 3: the lower jaw, j = its own Frame (it hangs open)"""
    j.form(_sized(rows or HEADS[kind]["jaw"], wide, high, long), tone)


def lips(f, tone, kind="snout", gum=None, wide=1.0, high=1.0, long=1.0, rows=None):
    """call 4: the upper lip (or the beak) in one piece a side; it grows out of the snout in front and sinks into the cheek behind. gum = the tone of a thin line below it"""
    q = _sized(rows or HEADS[kind]["lip"], wide, high, long)
    q = [(y, (x0 + .013 * (x0 > .04), x1), *z) for y, (x0, x1), *z in q]        # its inner side may not lie in one plane with that of the cheek
    f.form(q, tone)
    if gum:
        f.form([(y, (x0 + .025, x1 - .065), z0 - .035, z0 + .03, .01) for y, (x0, x1), z0, _, _ in q[1:-1]], gum)


def brow(f, tone, path, wide=.12, thick=.09):
    """a heavy brow from the root of the nose over the eye to the temple: it grows out of the bridge and runs out thin, so that no bump stands at its ends"""
    n = len(path)
    f.clay.tube(f.part, [f.at(p) for p in path], [(wide * f.k * q, thick * f.k * q) for q in (np.interp(np.linspace(0, 1, n), (0, .35, .7, 1), (.38, 1, .95, .42)))], f.R @ A((.1, -.45, 1.0)), tone, twin=True)


def eye_frame(clay, part, mid, n, tone):
    """the place of the L eye, its blocks come on both sides: x runs along the eye to the back of the head, y into the head, z up; n = the way the eye looks"""
    x = X.unit(np.cross((0, 0, 1.0), n))
    x = x if x[1] > 0 else -x
    z = np.cross(x, -A(n))
    return Frame(clay, part, mid, R=np.stack([x, -A(n), z if z[2] > 0 else -z], 1), twin=True, tone=tone)


def eye_place(b, mid, n, wide, high, colour):
    """gives both eyelids the outline and the direction from which X.eyes builds the fine eyes. mid, n = middle of the L eye and the way it looks"""
    for s, tag in ((1, "L"), (-1, "R")):
        p, q, m = b.pet.parts["Lid" + tag], A(n) * (s, 1, 1), A(mid) * (s, 1, 1)
        r = X.unit(np.cross((0, 0, 1.0), q))
        ring = [m + r * math.cos(t) * wide + np.cross(q, r) * math.sin(t) * high for t in np.arange(10) * math.pi / 5]
        empty(p)
        b.put("Lid" + tag, F.Skin([A(ring)], [A(colour, float)]), studs=False)
        p.offs, p.way, p.pivot = [tuple(q)] * len(p.verts), (q, m), None


def eye_blocks(e, coat, brow, lid, dark, fall=5, slant=0, s=1.0, almond=True):
    """what holds an eye: one closed frame with an almond window (outside the coat, its inner rim the lids), the dark floor behind it, one brow. fall = degrees that the brow
    falls to the outside: 5 looks kind, -20 fierce; slant = the same for the lids. The opening is .30 * s high"""
    def ring(y, hx, z0, z1, c, tilt=0.0, dx=0.0):
        m, h = (z0 + z1) / 2, (z1 - z0) / 2
        o = [(hx, -h + c), (hx, h - c), (hx - c, h), (c - hx, h), (-hx, h - c), (-hx, c - h), (c - hx, -h), (hx - c, -h)]
        return [e.at(A((x + dx, y, m + z - x * math.tan(math.radians(tilt)))) * s) for x, z in o]
    c, top = .11 if almond else .03, .075 if slant < -5 else .130      # the upper lid of a fierce eye cuts a fifth of it
    e.clay.form(e.part, [ring(.72, .46, -.52, .46, .12, 0, -.12), ring(.16, .50, -.47, .42, .11, 0, -.02), ring(.0, .46, -.41, .37, .10), ring(-.085, .39, -.30, .29, .09, slant * .6), ring(-.115, .355, -.215, .205, .11, slant),
                         ring(-.100, .315, -.155, top, c, slant), ring(.05, .30, -.150, top - .005, c, slant)], [coat, coat, coat, coat, lid, lid], twin=True, solid=False)
    e.clay.windows.append(([ring(-.02, .320, -.160, top + .005, c, slant), ring(-.106, .320, -.160, top + .005, c, slant), ring(-.114, .235, -.110, top - .042, c * .7, slant)], -e.R[:, 1]))
    e.add(A((0, .12, 0)) * s, A((.36, .03, .24)) * s, (0, 0, 0), dark, bev=0)
    e.add(A((.04, .02, .315)) * s, A((.42, .17, .080)) * s, (0, fall, 0), brow, bev=.05 * s)


def shut(b, clay):
    """the shut lids get the size of the window that eye_blocks left open and lie just behind the front edge of its frame, a hair wider than it, or the iris shines through; their names, colours and hinges stay"""
    for rings, n in clay.windows:
        for flip in (False, True):
            q, w = [A(r, float) @ FLIP if flip else A(r, float) for r in rings], FLIP @ n if flip else n
            for name, p in b.pet.parts.items():
                if re.match(r"Lid[LR]", name) and p.kind == "lid" and p.verts and np.linalg.norm(np.mean([tuple(v) for v in p.verts], 0) - np.vstack(q).mean(0)) < .35:
                    colour = A(p.cols[0], float)
                    p.verts, p.faces, p.cols, p.uvs = [], [], [], []
                    p.__dict__["seen"] = {}
                    b.put(name, X.rings(q, [colour, X.lighter(colour, .10), X.lighter(colour, .16)]), studs=False)
                    p.offs = [tuple(w)] * len(p.verts)
                    break


def spark(b, mid, n, r=.045, pupil=None):
    """two clear points of light in each eye; pupil = half the width of a large calm round pupil"""
    for s, tag in ((1, "L"), (-1, "R")):
        q, o = A(n) * (s, 1, 1), A(mid) * (s, 1, 1)
        x = X.unit(np.cross((0, 0, 1.0), q))
        u = np.cross(q, x)
        if pupil:
            b.put("Eye" + tag, X.rings([X.ring_of(10, o + q * d, x, u, w) for d, w in ((.040, pupil), (.066, pupil * .92))], [(24, 16, 26)]), studs=False)
        for a, c, k in ((.95, 1.15, 1), (-.95, .10, .68)):
            b.put("Eye" + tag, X.rings([X.ring_of(6, o + x * r * a + u * r * c + q * d, x, u, r * k) for d in (.05, .078)], [(255, 255, 255)]), studs=False)


def sleeve(a, z, up, wide, deep, cols, steps=((0, -.05), (0, .05), (.2, .10), (.8, .10), (1, .05), (1, -.05)), cut=.3):
    """a cuff, a greave or a collar round the line from a to z: wide, deep = half sizes of what it goes round, steps = (place on the line, how far it stands off)"""
    a, z = A(a, float), A(z, float)
    d = X.unit(z - a)
    u = X.unit(A(up, float) - d * (A(up, float) @ d))
    s = np.cross(d, u)
    return X.rings([X.square(a + (z - a) * t, s, u, wide + g, deep + g, cut * min(wide, deep)) for t, g in steps], cols, loop=True)


def laid(make):
    """where a carved helper (_hair.wing, _hair.fan ...) lays its feathers -> what it gives back, [(root, tip, the side it shows, half its width, "feather" or "covert"), ...]"""
    from beasts import _hair as H
    got, old = [], H.feather

    def note(root, way, long, half, colours, up=(0, 0, 1), *a, shape="feather", **k):
        shape = a[-1] if a and isinstance(a[-1], str) else shape
        got.append((A(root, float), A(root, float) + X.unit(way) * long, X.unit(up), float(half), shape))
        return F.Skin([], [])
    H.feather = note
    try:
        return make(H), got
    finally:
        H.feather = old


def plumage(clay, part, quills, n, tones, wide=.66, long=1.0, lift=0.0, roll=7, thick=.05, clear=None, twin=True):
    """one clear row of a wing or a tail: the LONG feathers that the carved one has (root, tip, the side it shows), in order from the wing tip to the body, laid anew as n broad ones,
    each a closed piece, each with one edge under the next. A whole wing is four calls with the same quills: the long row, over it two shorter ones (long = .58, .34) that lie a
    clear step higher (lift = .13, .25), and one of .5 on the side that looks forward (up turned round). wide = half a feather against the way to its neighbour (.5 = they just
    touch), clear(p, q) -> a tip that keeps free of a cloth"""
    m, got = len(quills) - 1, []
    for i in range(n):
        j = min(int(m * i / (n - 1)), m - 1)
        t = m * i / (n - 1) - j
        p, q, o = (A(quills[j][c], float) * (1 - t) + A(quills[j + 1][c], float) * t for c in range(3))
        q = p + (q - p) * long
        got.append((p, clear(p, q) if clear else q, X.unit(o)))
    mid = [p + (q - p) * .6 for p, q, _ in got]
    for i, (p, q, o) in enumerate(got):
        x = X.unit(np.cross(X.unit(q - p), o))
        way = [(mid[j] - mid[i]) @ x * (j - i) for j in (i - 1, i + 1) if 0 <= j < n]
        clay.vane(part, p, q, o, wide * max(abs(w) for w in way), thick, tones, lift, roll * (1 if sum(way) > 0 else -1), twin)


def around(c, rx, rz, angles, long, way, lift=6):
    """a round of feathers on an oval (back, thigh, neck) as plumage wants them. c, rx, rz, angles as in Clay.strands, way = where they point, lift = degrees they stand off"""
    c, way, g = A(c, float), X.unit(way), math.radians(lift)
    x = X.unit(np.cross(way, (0, 0, 1.0)))
    u, got = np.cross(x, way), []
    for a in np.radians(list(angles)):
        o = X.unit(x * math.sin(a) / rx + u * math.cos(a) / rz)
        p = c + x * math.sin(a) * rx + u * math.cos(a) * rz - o * .05
        got.append((p, p + (way * math.cos(g) + o * math.sin(g)) * long, o))
    return got


def drape(pts, y0, y1, low, peak, thick, inner, border=None, rim=.13):
    """a cloth that lies over a back from flank to flank, closed on all sides: pts = (x, z) of what it lies on, low = the height of its lower edge in front and behind,
    peak = in its middle"""
    over = []
    for q in sorted({(round(x, 3), round(z, 3)) for x, z in pts if z > low - .3}):
        while len(over) > 1 and (over[-1][0] - over[-2][0]) * (q[1] - over[-2][1]) - (over[-1][1] - over[-2][1]) * (q[0] - over[-2][0]) >= 0:
            over.pop()
        over.append(q)
    side = max(x for x, _ in over) + .03
    over = [q for i, q in enumerate(over) if i in (0, len(over) - 1) or all(math.hypot(q[0] - w[0], q[1] - w[1]) > .10 for w in over[:i])]
    line = [(-side, None), (-side, rim)] + [(x, z + .03) for x, z in over if abs(x) < side - .05 or z > low + .4] + [(side, rim), (side, None)]
    high = max(z for x, z in pts if x > side - .16) + .03   # where the flank ends and the back begins to round
    if abs(line[2][0]) < side - .06:
        line[2:2], line[-2:-2] = [(-side, high)], [(side, high)]
    else:
        line[2], line[-3] = (-side, line[2][1]), (side, line[-3][1])
    ys = [y0, y0 + rim, (y0 + y1) / 2, y1 - rim, y1]
    edge = [low, low - (low - peak) * 2 * rim / (y1 - y0), peak, low - (low - peak) * 2 * rim / (y1 - y0), low]
    way = [A((-1.0, 0)), A((-1.0, 0))]
    flat = A([(x, 0 if z is None or z == rim else z) for x, z in line])
    for i in range(2, len(line) - 2):
        a, c = (X.unit(A((-(q[1] - p[1]), q[0] - p[0]))) for p, q in (((flat[i - 1][0], peak) if i == 2 else flat[i - 1], flat[i]), (flat[i], (flat[i + 1][0], peak) if i == len(line) - 3 else flat[i + 1])))
        way.append(X.unit(a + c) / max(.6, X.unit(a + c) @ a))
    way += [A((1.0, 0)), A((1.0, 0))]
    at = lambda r, k, t: A((line[k][0] + way[k][0] * t, ys[r], (edge[r] if line[k][1] is None else edge[r] + rim if line[k][1] == rim else line[k][1]) + way[k][1] * t))      # noqa: E731
    m, n, q, col = len(ys), len(line), [], []
    for r in range(m - 1):
        for k in range(n - 1):
            gold = border is not None and (r in (0, m - 2) or k in (0, n - 2))
            q += [[at(r, k, thick), at(r + 1, k, thick), at(r + 1, k + 1, thick), at(r, k + 1, thick)], [at(r, k, 0), at(r, k + 1, 0), at(r + 1, k + 1, 0), at(r + 1, k, 0)]]
            col += [border if gold else inner] * 2
    ring = [(0, k) for k in range(n)] + [(r, n - 1) for r in range(1, m)] + [(m - 1, k) for k in range(n - 2, -1, -1)] + [(r, 0) for r in range(m - 2, 0, -1)]
    for a, c in zip(ring, ring[1:] + ring[:1]):
        q.append([at(*a, thick), at(*c, thick), at(*c, 0), at(*a, 0)])
        col.append(border if border is not None else inner)
    if sum(np.dot(p[0], np.cross(p[i], p[i + 1])) for p in q for i in (1, 2)) < 0:
        q = [p[::-1] for p in q]
    return F.Skin([A(p).view(X.Kept) for p in q], [A(c, float) for c in col]), side


def blade(o, way, up, long, wide, cols, thick=.05, cuts=((0, .75), (.6, 1.0), (1, .5))):
    """a small cut feather, for things that are made and not grown"""
    d = X.unit(way)
    u = X.unit(A(up, float) - d * (A(up, float) @ d))
    s = np.cross(d, u)
    return X.rings([[A(o, float) + d * long * t + s * x * wide * k + u * y * thick for x, y in ((1, -.4), (.86, .85), (-.86, .85), (-1, -.4))] for t, k in cuts], cols)


def leaf(at, out, way, long, wide, thick, cols, cuts=((0, .55), (.42, 1.0), (1, .06))):
    """a leaf or a plate of metal with a ridge along its middle, one half light, the other half darker: cols = under it, the darker half, the light half"""
    d = X.unit(way)
    o = X.unit(A(out, float) - d * (A(out, float) @ d))
    s = np.cross(d, o)
    q = X.rings([[A(at, float) + d * long * t + s * x * wide * k + o * y * thick for x, y in ((-1, 0), (0, -.6), (1, 0), (0, .35 + .65 * k))] for t, k in cuts], [cols[1]])
    q.c = [A(cols[0] if n @ o < .05 else cols[2] if n @ s > 0 else cols[1], float) for n in (F.normal(p) for p in q.q)]
    return q


def stone(at, out, r, light, cols, n=8):
    """a round stone in a ring of metal, in one piece -> Skin"""
    o = X.unit(out)
    x = X.unit(np.cross((0, 0, 1.0), o))
    y = np.cross(o, x)
    return X.rings([X.ring_of(n, A(at, float) + o * z * r, x, y, r * k) for k, z in ((1.30, -.6), (1.36, .12), (1.12, .34), (.98, .20), (.62, .52))],
                   [cols[0], cols[2], cols[1], light])


def empty(p, hard=False):
    keep = [i for i, u in enumerate(p.uvs) if hard and not u]
    for k in ("faces", "cols", "uvs"):
        setattr(p, k, [getattr(p, k)[i] for i in keep])
    if not hard:
        p.verts, p.seen = [], {}


def shots(pid, folder, looks, grey=False, pose=None):
    """pictures of a finished model: looks = (yaw, elevation) for the whole of it, or (part, width, elevation, yaw) for a close one"""
    import bpy
    F.OUT = folder
    F.stage()
    root, obs, d = F.load(pid, pose)
    if grey:                                                # a second, soft light from the other side: the form has to be judged on both flanks
        sun = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "SUN"))
        sun.data.energy, sun.data.use_shadow = 1.7, False
        sun.rotation_euler = Vector((-.80, .45, -.55)).to_track_quat("-Z", "Y").to_euler()
        bpy.context.scene.collection.objects.link(sun)
    bpy.context.view_layer.update()
    got = []
    for v in looks:
        if isinstance(v[0], str):
            p = np.vstack([A([tuple(o.matrix_world @ x.co) for x in o.data.vertices]) for o in obs if o.name.split(".")[0] == v[0]])
            F.camera(tuple((p.min(0) + p.max(0)) / 2 + A(v[4] if len(v) > 4 else (0, 0, 0))), v[1], v[2], v[3], 800, 720)
            got.append(F.shoot())
        else:
            got.append(F.fit(obs, v[1], v[0], 800, 720))
    return got


def sheet(pics, path):
    while len(pics) % 2:
        pics.append(np.zeros_like(pics[0]))
    F.save(np.vstack([np.hstack(pics[i:i + 2]) for i in range(0, len(pics), 2)][::-1]), path)


def twin_light(new, old, over=3, most=2.1, foot=.60):
    """the last step of a build: gives a finished model the light of its carved twin (new, old = their .glb), which looks right in the light of the game. One curve for the whole
    creature, c ** power for each colour channel: middle tones get darker and richer, white stays white, and below `foot` the power fades to 1, so that dark colours do not turn to
    mud. The power is the one with which the mean lands `over` points (of 100) above the twin, `most` is its limit; a creature that is not lighter than that stays as it is.
    Its grey twins (Grey_<part>, the rare colours are laid over them) get the mean and the contrast of the carved ones, along the ramp from which petlight made them"""
    import pathlib
    sys.path.insert(0, os.path.dirname(ART))
    import creature_bones as B
    luma = A((.299, .587, .114))

    def load(path, front):
        """-> which colours belong to the parts whose names begin with `front`, and for each of their triangles its share of the skin and its three colours"""
        kind = {p["name"]: p["kind"] for p in json.loads(path.with_suffix(".json").read_text(encoding="utf8"))["parts"]}
        j, blob = B.read(path)
        size, tone, own = [], [], set()
        for m in j["meshes"]:
            what = kind.get(m["name"][len(front):]) if m["name"].startswith(front) else None
            for q in m["primitives"] if what in ("part", "lid") else ():
                own.add(q["attributes"]["COLOR_0"])
                if what == "part":
                    t = B.get(j, blob, q["indices"]).reshape(-1, 3).astype(int)
                    v = B.get(j, blob, q["attributes"]["POSITION"]).astype(float)[t]
                    size.append(np.linalg.norm(np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]), axis=1))
                    tone.append(B.get(j, blob, q["attributes"]["COLOR_0"]).astype(float)[t].reshape(-1, 9))
        size = np.concatenate(size)
        return own, size / size.sum(), np.concatenate(tone).reshape(-1, 3, 3)

    def stand(size, tone):
        """mean light and contrast, of 100"""
        q = tone @ luma
        m = float(size @ q.mean(1))
        return 100 * m, 100 * math.sqrt(size @ ((q - m) ** 2).mean(1))

    def solve(change, size, tone, goal, lo, hi):
        """the number between lo and hi with which change(tone, number), darker the larger it is, comes to the light `goal`"""
        for _ in range(18):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if stand(size, change(tone, mid))[0] > goal else (lo, mid)
        return (lo + hi) / 2
    new, old = pathlib.Path(new), pathlib.Path(old)
    j, blob = B.read(new)
    bend = lambda c, power: c ** (1 + (power - 1) * np.minimum(1, c @ luma / foot))[..., None]                    # noqa: E731
    ramp = A([q[1] for q in F.L.GREY], float)
    for front in ("", "Grey_"):
        own, size, tone = load(new, front)
        twin, was = stand(*load(old, front)[1:]), stand(size, tone)
        if front:
            wide = float(np.clip(twin[1] / max(was[1], 1e-6), 1, 1.8))

            def change(c, less):
                x = np.clip(was[0] / 100 + (c @ luma - was[0] / 100) * wide - less, 0, 1)      # noqa: B023
                return np.stack([np.interp(x, ramp @ luma, ramp[:, i]) for i in range(3)], -1)
            far = solve(change, size, tone, twin[0] + 1, -.4, .6)
        elif was[0] > twin[0] + over:
            change, far = bend, solve(bend, size, tone, twin[0] + over, 1.0, most)
        else:
            change, far = lambda c, _: c, 1.0
        for i in own:
            c = B.get(j, blob, i)
            c[:] = np.clip(change(c.astype(float), far), 0, 1)
        print("LIGHT %s%.0f, contrast %.0f; carved %.0f, %.0f; now %.0f, %.0f (%.2f)%s" % (front, *was, *twin, *stand(size, change(tone, far)), far, "" if front or far < most - .01 else " THE LIMIT"))
    B.write(new, j, blob)


def draw_in(b, low, top, keep=.8):
    """what reaches past the box of the carved twin (low, top) is drawn in evenly, before BM.boxed would press it flat onto the side of the box: a nose and its nostrils in one plane
    flicker in the game. Of each side just so long a stretch shrinks to `keep` of its length that its outermost point comes to lie on the box; two depths stay two depths"""
    parts = list(b.pet.parts.values())
    used = [(p.kind, p.verts[i]) for p in parts for i in {i for f in p.faces for i in f}]
    for ax in range(3):
        for edge, sg in ((low[ax], -1), (top[ax], 1)):
            over = max(q[ax] * sg for kind, q in used if kind != "lid") - edge * sg
            if over > 1e-6:
                start = edge * sg - over * keep / (1 - keep)
                for _, q in used:
                    if q[ax] * sg > start:
                        q[ax] = sg * (start + (q[ax] * sg - start) * keep)
                if over > .05:
                    print("DRAWN IN %s%s by %.2f, from a stretch of %.2f" % ("-" if sg < 0 else "+", "xyz"[ax], over, over / (1 - keep)))


def run(pid, own, grey, folder):
    """builds one model: own = the module of the creature with prepare(b, clay), sculpt(b, clay), gear(b, clay)"""
    carved = os.path.join(F.ROOT, "assets", "models", "Beasts")
    F.OUT = folder if grey else os.path.join(F.ROOT, "assets", "models", "BeastsForm", "B")
    os.makedirs(F.OUT, exist_ok=True)
    S.new_scene()
    b = BM.load(os.path.join(ART, "beasts", pid + ".py"), pid).build()
    parts = b.pet.parts
    v = np.vstack([A([tuple(q) for q in p.verts]) for p in parts.values() if p.kind != "lid" and p.verts])
    low, top = v.min(0), v.max(0)
    for p in parts.values():
        if p.kind == "part" and p.pivot is None and p.verts:
            w = A([tuple(q) for q in p.verts])
            p.pivot = Vector((w.min(0) + w.max(0)) / 2)
    clay = Clay(own.MIDDLE, getattr(own, "RISE", .24))
    own.prepare(b, clay)
    if grey:                                                # nothing but the animal
        for p in parts.values():
            if p.kind != "lid":
                empty(p)
    else:
        X.LEAN[0] = 2
        X.eyes(b, own.EYE, own.PUPIL, own.FIERCE)
        X.LEAN[0] = 0
        for n in parts:                                     # the round rims that X.eyes gives every eye: here blocks hold it
            if n.startswith("Head") and parts[n].kind in ("part", "glow"):
                empty(parts[n])
    own.sculpt(b, clay)
    if not grey:
        shut(b, clay)
    if grey:
        for p in parts.values():
            if p.kind in ("glow", "face"):
                empty(p)
    n = clay.put(b, (172, 172, 176) if grey else None)
    print("BLOCKS", len(clay.all), "triangles", sum(n.values()), dict(sorted(n.items())))
    if not grey:
        own.gear(b, clay)
    w = np.vstack([A([tuple(p.verts[i]) for f in p.faces for i in f]) for p in parts.values() if p.kind != "lid" and p.faces])
    print("BOX carved", low.round(2), top.round(2), "mine", w.min(0).round(2), w.max(0).round(2))
    if not grey:
        draw_in(b, low, top)
        BM.boxed(b, low, top)
    if grey:
        b.finish(grow=1.03, k=own.SHADE)
        return
    out, F.OUT = F.OUT, tempfile.mkdtemp(prefix="form_")    # both files come together or none: a build that breaks off leaves the old pair
    d = b.finish(grow=1.03, k=own.SHADE)
    path, twin = os.path.join(F.OUT, pid + ".json"), json.load(open(os.path.join(carved, pid + ".json")))
    d.update({k: twin[k] for k in ("seat_y", "seat_ahead") if k in twin})
    with open(path, "w") as f:
        json.dump(d, f, indent=1)
    twin_light(path[:-4] + "glb", os.path.join(carved, pid + ".glb"))
    for end in (".glb", ".json"):
        os.replace(os.path.join(F.OUT, pid + end), os.path.join(out, pid + end))
    shutil.rmtree(F.OUT, ignore_errors=True)
    F.OUT = out



WHOLE = [(0, 6), (38, 12), (90, 6), (180, 12)]


def main(own):
    """own.FACE = how wide the picture of the face is, own.CLOSE = more close views, own.POSE = a pose of the walk or the wings that shows open joints"""
    args = sys.argv[sys.argv.index("--") + 1:]
    folder = next(a[4:] for a in args if a.startswith("out="))
    pid, face = own.PID, [("Head", own.FACE, 4, 0), ("Head", own.FACE, 8, 38)]
    light()
    run(pid, own, True, folder)
    grey = shots(pid, folder, WHOLE + face + [("Head", own.FACE, 4, 90)], True)
    sheet(list(grey), os.path.join(folder, pid + "_grey.jpg"))
    if "grey" in args:
        return
    run(pid, own, False, folder)
    out = F.OUT
    pics = shots(pid, out, WHOLE + face)
    sheet(pics + [grey[1], grey[5]], os.path.join(F.QA, "form", "B_" + pid + ".jpg"))
    sheet(shots(pid, out, [("Head", own.FACE, 4, 90), *own.CLOSE]), os.path.join(folder, pid + "_close.jpg"))
    d = json.load(open(os.path.join(out, pid + ".json")))   # eyes shut, and a pose
    for p in d["parts"]:
        p["kind"] = "part" if p["name"] in ("LidL", "LidR") else p["kind"]
    shutil.copy(os.path.join(out, pid + ".glb"), folder)
    json.dump(d, open(os.path.join(folder, pid + ".json"), "w"))
    test = shots(pid, folder, [("Head", own.FACE * .8, 6, 38)]) + shots(pid, out, [(90, 6), (38, 12), (150, 14)], pose=own.POSE)
    sheet(test, os.path.join(folder, pid + "_test.jpg"))
