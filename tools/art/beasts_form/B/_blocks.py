"""_blocks: the kit of version B of the form brief: an animal modelled from free, turned blocks of many sizes; only its accessories are finely cut. How: docs/FORM_LOOK.md
Clay    the blocks. add: one block by middle, half sizes, turn. bar: a block along a line, for bones, brows, feathers. lock: a hair or a feather of two or three bars that
        get narrower. coat: rows of short hair. strands: a round of long locks. ring: a barrel hoop. paw: a paw with toes. put: gives them to the creature without the faces that lie inside other blocks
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


class Clay:
    def __init__(self, middle=3.0, rise=.24):
        self.all, self.middle, self.rise = [], middle, rise

    def add(self, part, c, h, rot=(0, 0, 0), tone=None, twin=False, bev=.022, R=None, shift=(0, 0, 0), ghost=False):
        """ghost = it is there for what lies on it (a cloth), but nobody can see it and it is not built. shift = how far the twin stands off the mirrored place (a walking animal is not the same on both sides)"""
        R = turn(rot) if R is None else R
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
        """a lock of hair or a feather along a path of two or more places: one bar a piece, each narrower than the last, their ends one in the other"""
        path = [A(p, float) for p in path]
        for i, (a, z) in enumerate(zip(path, path[1:])):
            self.bar(part, a, z, up, wide * slim[min(i, len(slim) - 1)], thick * (1 - .10 * i), tones[min(i, len(tones) - 1)], cut=(-.12 if i else 0, 1), lift=.004 * (i % 2), **k)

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
        out = A((x, 0, 0))
        if front:                                           # shoulder blade, upper arm with its muscle, elbow with a tuft
            self.bar(L, h + (-.10 * x, .30 * s, .72 * s), h + (0, -.10, -.10), out, .42 * s, .20 * s, coat, bev=.06)
            self.bar(L, h + (.02 * x, -.06, .12), k, out, .40 * s, .28 * s, coat, bev=.05)
            self.bar(L, h + (.20 * x * s, -.02, .20), k + (.14 * x * s, 0, .20), out, .28 * s, .14 * s, light, bev=.05)
            self.add(L, k + (0, .04, .0), A((.29, .33, .30)) * s, (20, 0, 0), shade, bev=.05)
            if tuft:
                self.coat(L, k + (.04 * x, .26 * s, .42), (0, 1, .2), (0, .45, -1), 3, 2, .17, .44, (shade, joint), twin=False)
        else:                                               # haunch, thigh, knee cap, the hair of the hind edge
            self.add(L, h + (.04 * x, -.06, -.12), A((.26, .62, .56)) * s, (-10, 0, 0), coat, bev=.08)
            self.bar(L, h + (.05 * x, -.02, -.10), k, out, .48 * s, .27 * s, coat, bev=.05)
            self.bar(L, h + (.27 * x * s, .02, .05), k + (.12 * x * s, .06, .34), out, .36 * s, .12 * s, light, bev=.05)
            self.add(L, k + (0, .02, .02), A((.29, .33, .30)) * s, (30, 0, 0), shade, bev=.05)
            if tuft:
                self.coat(L, h + (.10 * x, .50 * s, -.22), (.35 * x, 1, .2), (0, .25, -1), 3, 3, .20, .50, (coat, shade, joint), twin=False)
        # lower leg: a strong upper end, a thin shaft with the sinew behind it, the joint, the way down to the foot
        e = X.unit(w - k)
        self.bar(S, k - e * .10, w, out, .235 * s, .20 * s, shade, bev=.04)
        self.bar(S, k - e * .12, k + (w - k) * .52, out, .31 * s, .26 * s, coat, bev=.05)
        if not front:
            self.bar(S, k + (w - k) * .35 + (0, .16 * s, .06), w + (0, .14 * s, .05), out, .09 * s, .10 * s, joint)
        self.add(S, w, A((.25, .27, .20)) * s, (0, 0, 0), sole[0], bev=.05)
        self.bar(S, w, (foot[0], foot[1] + .16, .30), out, .24 * s, .22 * s, sole[1], bev=.03)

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
            p = [c + x * math.sin(a) * rx * .95 + u * math.cos(a) * rz * .95 + back * .10 * math.sin(i * 1.9)]
            for rise, fall, share in curl:
                p.append(p[-1] + X.unit(back + o * rise - A((0, 0, fall))) * long * (1 + .18 * math.sin(i * 2.3 + rx * 9)) * share)
            self.lock(part, p, o, wide * (1 - .30 * (i % 2)), thick, tones[i % len(tones)], slim=slim)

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
        """a barrel hoop of n turned blocks round a line that runs along the body: rx, rz = how wide and high its outside is, long = half its length,
        tones = from the block on top round to the one below, under = which of them, counted from the top, lie under something else"""
        T = turn((tilt, 0, 0))
        for k in range(n // 2 + 1):
            a = 2 * math.pi * k / n
            o = X.unit((math.sin(a) / rx, 0, math.cos(a) / rz))
            p = A((math.sin(a) * rx, 0, math.cos(a) * rz)) - o * thick
            w = math.pi / n * math.hypot(rx * math.cos(a), rz * math.sin(a)) * 1.03
            R = np.stack([A((o[2], 0, -o[0])), A((0, 1.0, 0)), o], 1)
            self.add(part, A(c, float) + T @ p, (w, long, thick), tone=tones[min(k, len(tones) - 1)], twin=0 < k < n / 2, bev=bev if k < n / 2 - 1 else 0, R=T @ R, ghost=k in under)

    def hit(self, part, p, way):
        """where a line that comes from outside against `way` through p meets the blocks of a part"""
        mine = [q for q in self.all if q["part"] == part]
        w = X.unit(way)
        for t in np.arange(6, -6, -.01):
            q = A(p, float) + w * t
            if any((np.abs((q - m["c"]) @ m["R"]) < m["h"]).all() for m in mine):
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
        for part in {q["part"] for q in self.all}:
            mine = [q for q in self.all if q["part"] == part and not q["ghost"]]
            C, H, Rs = A([q["c"] for q in mine]), A([q["h"] - .35 * q["bev"] for q in mine]), A([q["R"] for q in mine])
            reach = np.linalg.norm(H, axis=1)
            polys, cols = [], []
            for i, q in enumerate(mine):
                near = [j for j in range(len(mine)) if j != i and np.linalg.norm(C[j] - C[i]) < reach[i] + reach[j]]
                for p, n, edge in self.polys(q):
                    if near:
                        if len(p) == 4:
                            m = 2 if edge else 7
                            t = np.linspace(.02, .98, 7)
                            w = np.linspace(.05, .95, m)
                            pts = A([p[0] * (1 - s) * (1 - r) + p[1] * s * (1 - r) + p[2] * s * r + p[3] * (1 - s) * r for s in t for r in w])
                        else:
                            pts = np.vstack([p, p.mean(0)])
                        pts = pts + n * .003
                        loc = np.einsum("nij,pni->pnj", Rs[near], pts[:, None] - C[near][None])
                        if (np.abs(loc) < H[near][None]).all(2).any(1).all():
                            continue
                    polys.append(p.view(X.Kept))
                    cols.append(self.colour(q, n, edge, p[:, 2].mean()) if grey is None else A(grey, float))
            b.put(part, F.Skin(polys, cols), studs=False)
            count[part] = sum(len(p) - 2 for p in polys)
        return count

    def colour(self, q, n, edge, z):
        """three tones: light on top, the tone itself on the sides, dark below. fur(): lighter towards the back, darker towards the ground too. Every block a hair of its own"""
        w = math.sin(q["k"] * 12.9898)
        if len(q["tone"]) == 5:
            t = q["tone"][4] + n[2] * (.34 if n[2] > 0 else .45) + self.rise * (z - self.middle) + .07 * w + .10 * edge
            return F.ramp(list(zip((-1.2, -.6, 0, 1), q["tone"][3::-1])), float(np.clip(t, -1.2, 1)))
        top, mid, low = (A(c, float) for c in q["tone"])
        c = mid + (top - mid) * min(1, max(0, n[2]) * 1.25) if n[2] >= 0 else mid + (low - mid) * min(1, -n[2] * 1.25)
        c = c * (1 + .035 * w)
        return np.clip(X.lighter(c, .10) if edge else c, 0, 255)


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
    L.forms = lambda *a: [np.max(k, 0) for k in zip(*[f(*a) for f in ways])]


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

    def coat(self, p, out, flow, cols, rows, wide, long, tones, twin=True, part=None, **q):
        self.clay.coat(part or self.part, self.at(p), self.R @ A(out, float), self.R @ A(flow, float), cols, rows, wide * self.k, long * self.k, tones, twin=twin, **q)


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
    """all blocks round one eye (sizes from version A): what holds it, the dark floor, brow, two lids, the bone under it, the sides, and four small corner blocks that make an almond of
    the window. fall = degrees that the brow falls to the outside: 5 looks kind, -20 fierce; slant = the same for the lids. The opening is .30 * s high"""
    g = lambda c, h, rot, tone, **k: e.add(A(c) * s, A(h) * s, (0, rot, 0), tone, **k)                           # noqa: E731
    up = lambda x, a: -x * math.tan(math.radians(a))                                                            # noqa: E731
    g((.02, .36, 0), (.42, .22, .37), 0, coat)
    g((0, .12, 0), (.36, .03, .24), 0, dark, bev=0)
    g((.05, .08, .315), (.43, .22, .075), fall, brow)
    g((.01, .06, .190), (.32, .16, .055), slant or 3, lid)
    g((.0, .07, -.210), (.30, .15, .045), slant * .5, lid)
    if almond:
        for x in (1, -1):
            g((.262 * x, .065, .115 + up(.262 * x, slant)), (.10, .15, .05), 34 * x + slant, lid, bev=0)
            g((.270 * x, .075, -.145 + up(.270 * x, slant * .5)), (.08, .14, .045), -36 * x + slant, lid, bev=0)
    g((-.06, .11, -.345), (.29, .22, .10), 4, brow)          # it ends inside the side of the head, or it stands out like a bar from the front
    g((-.355, .15, -.01), (.07, .17, .21), 0, coat)
    g((.385, .11, -.01), (.08, .17, .22), 0, coat)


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
        BM.boxed(b, low, top)
    d = b.finish(grow=1.03, k=own.SHADE)
    if not grey:
        path, twin = os.path.join(F.OUT, pid + ".json"), json.load(open(os.path.join(carved, pid + ".json")))
        d.update({k: twin[k] for k in ("seat_y", "seat_ahead") if k in twin})
        json.dump(d, open(path, "w"), indent=1)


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
