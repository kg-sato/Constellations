"""_kit: what the creatures of the voxel look are built from (rules: docs/VOXEL_LOOK.md, how to work: docs/VOXEL_KIT.md). A creature's own file names its colours, its trunk, its legs
and its kind of head; this kit cuts them as a few turned boxes with calm faces, whose edges run off in steps.
    a = Animal("LunarWolf", tones)      tones = {"coat": rgb, "pale": .., "under": .., "sock": .., ...}; every step follows from a.step, a 41st of the way from nose to rump
    a.trunk(rows)  a.legs(LEGS)  h = a.head("dog", place)  a.ear(h, ...)  a.leaves(...)  a.add(part, piece, ...)  a.save()
Places are those of the carved builder (tools/art/beasts/<Id>.py); a.hinge[part] gives its hinges."""
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _finish  # noqa: E402
from _voxel import A, BUG, CALM, FIERCE, Block, Socket, along, ball, count, curve, drop, eye, leaf, pieces, sheet, side_tone, tube, turn, unit  # noqa: E402, F401

PLACES = json.load(open(os.path.join(HERE, "places.json")))
MOUTH = dict(lip=(34, 22, 58), mouth=(150, 34, 64), throat=(70, 14, 40), tongue=(232, 74, 100), tooth=(255, 251, 238), nose=(62, 40, 104))


class Animal:
    def __init__(self, pid, tones, step=None, sink=(2.5, .8)):
        """sink = between these heights the coat runs into the tone "under" (towards the ground)"""
        self.pid, self.tones, self.sink = pid, {**MOUTH, **tones}, sink
        p = PLACES[pid]
        self.low, self.top, self.hinge, self.box = A(p["low"]), A(p["top"]), {n: A(q) for n, q in p["hinges"].items()}, {n: A(q) for n, q in p["box"].items()}
        body = np.array([self.box[n] for n in ("Body", "Head") if n in self.box])                               # without tail, wings and antlers
        self.step = step or max(np.ptp(body[:, :, 1]), np.ptp(self.box["Body"][:, 2])) / 41
        self.cells, self.parts, self.on, self.sides, self.reach, self.pits = {}, {}, {}, [], [], []

    def paint(self, tone, V, N):
        """bright and a little warm on top, deeper and cooler at the sides and most below: the game's light does not tell the sides of a creature apart, so the paint does. The coat runs into its
        under tone towards the ground"""
        c = np.tile(A(self.tones[tone]), (len(V), 1))
        k = side_tone(N)
        if tone == "coat" and "under" in self.tones:
            low = np.clip((self.sink[0] - V[:, 2]) / (self.sink[0] - self.sink[1]), 0, 1)[:, None]
            c = c * (1 - .55 * low) + A(self.tones["under"]) * .55 * low
        return np.clip(c * k, 0, 255)

    def block(self, part, o, R=None, fine=1.0, sym=False, k=1.0):
        """a new box of a part, to be filled with slab, box, plate, egg, paint; fine = its step against that of the body"""
        b = Block(o, R, self.step * fine, sym, k)
        self.cells.setdefault(part, []).append(b)
        return b

    def add(self, part, *q):
        self.parts.setdefault(part, []).extend(q)

    # -------------------------------------------------------------------------------------------- trunk and limbs

    def trunk(self, rows, ribs=(), hips=(), ridge=None, belly=None, rc=2.7, part="Body"):
        """rows = (y, half width, lowest, highest) from the chest to the rump; ribs, hips = ((middle), (half sizes)) of the flat plates on both sides (they keep clearly behind the legs); ridge = (from, to, half
        width, height) of the line of the back; belly = (half width, to y, up to z): the pale underside"""
        b = self.block(part, (0, 0, 0), sym=True)
        b.slab(rows, rc * self.step)
        for m, r in (m for m in (ribs, hips) if len(m)):    # laid on at the end, when it is known how far the legs stand out
            self.sides.append((b, m, r))
        if ridge:
            y0, y1, w, z = ridge
            b.box((-w, w), (y0, y1), (z - 3 * self.step, z), .95 * self.step)
        if belly:
            w, y, z = belly
            b.paint((-w, w), (-99, y), (-99, z), "pale")
        return b

    def limb(self, part, a, z, rows, plates=(), fine=.88, before=0.0, tone="coat", rc=1.0, sock=None):
        """a box turned from a to z. rows = (share of the way, inside, outside, front, back) half widths; plates = flat plates on its outer side, one step prouder each: (from, to, how far
        out, front, back); before = it begins so far before a (inside of its neighbour); sock = from this share on it has the tone "sock" """
        s = 1 if a[0] > 0 else -1
        a, z = A(a), A(z)
        a = a - unit(z - a) * before
        L = np.linalg.norm(z - a)
        b = self.block(part, a, along(a, z), fine)
        side = lambda i, o: (-i, o) if s > 0 else (-o, i)                                                       # noqa: E731
        b.slab([(t * L, *side(i, o), -f, k) for t, i, o, f, k in rows], rc * self.step, tone)
        for t0, t1, o, f, k in plates:
            b.plate((.05 * s, o * s), (t0 * L, t1 * L), (-f, k), 2.65 * self.step, tone)
        if part.startswith("Leg") and len(plates):
            self.reach.append((a[1], min(abs(a[0]), abs(z[0])) + max(max(q[2] for q in rows), plates[0][2])))
        if sock is not None:
            b.paint((-9, 9), (sock * L, 99), (-9, 9), "sock")
        return b

    def neck(self, a, z, low, high, part="Body", tone="coat", before=.5):
        """a turned box from the shoulders (a) to the back of the head (z). low, high = (half width, front, back) at both ends"""
        rows = [(t, *(A(low) + (A(high) - A(low)) * t)[[0, 0, 1, 2]]) for t in (0, .5, 1.0)]
        return self.limb(part, a, z, rows, (), .94, before, tone, 1.6)

    def paw(self, part, x, y, k=1.0, yaw=0.0, claw=(246, 180, 52), tone="sock", toes=(-.405, -.137, .137, .405), z=0.0, R=None):
        """a clear box with its toes; the claws are smooth drops that hang over the front"""
        s = 1 if x > 0 else -1
        R = turn(z=yaw * s) if R is None else R
        b = self.block(part, (x, y, z), R, .618)
        wide = max(np.abs(toes)) / .405
        b.slab([(-.34 * k, .53 * k * wide, .02, .46 * k), (.0, .56 * k * wide, .02, .54 * k), (.36 * k, .52 * k * wide, .02, .56 * k), (.66 * k, .42 * k * wide, .02, .48 * k)], .12, tone)
        b.slab([(-.12 * k, .45 * k * wide, .4 * k, .70 * k), (.52 * k, .40 * k * wide, .4 * k, .76 * k)], .12, tone)
        for u in toes:
            back = .07 if abs(u) > .3 else 0
            t = self.block(part, b.at((u * k, (-.44 + back) * k, 0)), R @ turn(z=u * 16), .5)
            for front, high in ((-.36, .34), (-.27, .43), (-.10, .51)):
                t.box((-.13 * k, .13 * k), (front * k, .34 * k), (.0, high * k), 0, tone)
            q = lambda *v: t.at(A(v) * k)                                                                       # noqa: E731, B023
            self.add(part, drop(q(0, -.24, .33), q(0, -.50, .0), .112 * k, .130 * k, R @ A(0, -.8, 1), claw, .28, 5, 8, 1.12))

    def hoof(self, part, x, y, k=1.0, yaw=0.0, split=False, tone="hoof"):
        """a hoof in two layers, wider below; split = of two toes"""
        R = turn(z=yaw * (1 if x > 0 else -1))
        for u in ((-.17, .17) if split else (0,)):
            b = self.block(part, (x, y, 0), R @ turn(z=u * 30), .618)
            w = .145 if split else .30
            b.box(((u - w) * k, (u + w) * k), (-.42 * k, .30 * k), (.0, .20 * k), .06 * k, tone)
            b.box(((u - w * .86) * k, (u + w * .86) * k), (-.34 * k, .26 * k), (.18 * k, .42 * k), .06 * k, tone)

    def legs(self, places, foot="paw", w=1.0, deep=1.0, size=1.0, claw=(246, 180, 52), sock=(.82, .86), yaw=(5, 4)):
        """places = {"FL": (hip, knee, hock, (x, y) of the foot), "FR", "HL", "HR"}. w = how thick, deep = how deep from front to back against the lion's; foot = "paw", "hoof", "cloven",
        "pillar" (an elephant's, with nails)"""
        v = lambda rows: [(t, i * w, o * w, f * w * deep, b * w * deep) for t, i, o, f, b in rows]                      # noqa: E731
        for tag, (h, k, c, f) in places.items():
            h, k, c = A(h), A(k), A(c)
            s, front, up, low = 1 if h[0] > 0 else -1, tag[0] == "F", "Leg" + tag, "Shin" + tag
            if foot == "pillar":
                self.pillar(tag, h, k, f, w, size, claw)
                continue
            if front:
                self.limb(up, h + (.03 * s, .02, .78 * w), k + (0, 0, -.08), v([(0, .34, .36, .52, .58), (.28, .38, .44, .70, .70), (.62, .38, .44, .68, .62), (.88, .35, .40, .54, .52), (1.14, .31, .34, .42, .43)]),
                          v([(-.06, .96, .60, .64, .66), (.06, .74, .74, .46, .50)]), rc=1.18)
                if foot == "paw":
                    self.limb(low, k, c, v([(0, .38, .41, .46, .46), (.35, .38, .42, .48, .44), (.75, .34, .37, .40, .37), (1.14, .32, .34, .35, .35)]), v([(-.04, .50, .55, .40, .40)]), .794, .28 * w, sock=sock[0])
            else:
                self.limb(up, h + (0, .06, .62 * w), k + (0, 0, -.06), v([(0, .34, .36, .60, .66), (.22, .38, .44, .88, .90), (.55, .38, .44, .92, .80), (.82, .35, .40, .72, .58), (1.14, .31, .34, .46, .42)]),
                          v([(-.12, .98, .60, .84, .84), (-.02, .76, .74, .60, .70)]), rc=1.41)
                if foot == "paw":
                    self.limb(low, k, c, v([(0, .34, .36, .40, .42), (.45, .33, .35, .40, .42), (.90, .28, .30, .29, .32), (1.10, .27, .29, .28, .30)]), v([(-.10, .70, .48, .32, .38)]), .794, .24 * w, sock=sock[1])
                    self.limb(low, c + (0, .02, .10), A(f[0], f[1] + .16, .34), v([(0, .28, .30, .28, .31), (.5, .29, .31, .29, .30), (1.1, .32, .33, .32, .31)]), (), .794, .10, tone="sock")
            if foot == "paw":
                self.paw(low, *f, size * (1 if front else .94), yaw[0 if front else 1], claw)
            else:                                           # a slim shank, a joint that stands out, a pastern that leans forward, the hoof
                self.limb(low, k, c, v([(0, .30, .33, .38, .40), (.3, .27, .29, .33, .36), (.75, .21, .22, .23, .25), (1.0, .23, .24, .25, .27), (1.12, .23, .24, .25, .27)]), v([(-.05, .45, .40, .30, .32)]), .706, .20 * w)
                self.limb(low, c, A(f[0], f[1] + .06, .30 * size), v([(0, .22, .23, .25, .27), (.45, .19, .20, .21, .22), (.8, .25, .26, .28, .28), (1.05, .28, .29, .32, .30)]), (), .618, .10 * w, tone="sock")
                self.hoof(low, *f, size, yaw[0 if front else 1], foot == "cloven")

    def pillar(self, tag, hip, knee, f, w, size, nail):
        """an elephant's leg: two thick boxes, a wide sole, blunt nails in front"""
        low = A(f[0], f[1], 0)
        v = lambda rows: [(t, i * w, o * w, a * w, b * w) for t, i, o, a, b in rows]                              # noqa: E731
        self.limb("Leg" + tag, hip + (0, 0, .62 * w), knee + (0, 0, -.10), v([(0, .42, .46, .62, .66), (.35, .46, .52, .74, .72), (.8, .44, .48, .62, .60), (1.15, .40, .44, .52, .52)]), v([(-.05, .86, .66, .58, .58)]), rc=1.4)
        self.limb("Shin" + tag, knee, low + (0, 0, .30 * w), v([(0, .42, .46, .52, .52), (.5, .40, .44, .48, .50), (1.0, .42, .46, .50, .52)]), (), .794, .28 * w)
        q = w * size
        b = self.block("Shin" + tag, low, None, .618)
        b.slab([(-.72 * q, .40 * q, 0, .30 * q), (-.50 * q, .56 * q, 0, .40 * q), (.50 * q, .56 * q, 0, .40 * q), (.62 * q, .46 * q, 0, .32 * q)], .14 * q, "sock")
        for x in (-.28, 0, .28):
            self.add("Shin" + tag, ball(low + A(x * q, -.72 * q, .13 * q), A(.12, .10, .13) * q, nail, 8, 5))

    def talons(self, leg, shin, hip, knee, heel, foot, k=1.0, w=1.0, claw=(40, 34, 48), skin="skin", toes=((-28, .95), (0, 1.1), (28, .95), (180, .55))):
        """a bird's leg: a feathered thigh, a thin stepped shank, toes of two pieces each with a dark smooth claw"""
        hip, knee, heel, f = A(hip), A(knee), A(heel), A(foot[0], foot[1], 0)
        self.limb(leg, hip + (0, 0, .30 * w), knee, [(0, .34 * w, .38 * w, .52 * w, .54 * w), (.5, .32 * w, .36 * w, .46 * w, .46 * w), (1.1, .20 * w, .22 * w, .26 * w, .26 * w)], [(.0, .72, .46 * w, .36 * w, .38 * w)], rc=1.2)
        part = shin or leg
        self.limb(part, knee, heel, [(0, .15 * w, .15 * w, .16 * w, .16 * w), (1.05, .12 * w, .12 * w, .13 * w, .13 * w)], (), .5, .14, skin, rc=.4)
        self.limb(part, heel, f + (0, .02, .10), [(0, .12 * w, .12 * w, .13 * w, .13 * w), (1.0, .14 * w, .14 * w, .15 * w, .15 * w)], (), .5, .10, skin, rc=.4)
        for deg, long in toes:
            R = turn(z=deg)
            b = self.block(part, f, R, .5)
            L = long * .62 * k
            b.box((-.115 * k, .115 * k), (-L, .10 * k), (0, .17 * k), .03, skin)
            b.box((-.095 * k, .095 * k), (-L * .62, .06 * k), (.0, .25 * k), .03, skin)
            self.add(part, drop(b.at((0, -L + .04, .12 * k)), b.at((0, -L - .30 * k, .0)), .080 * k, .095 * k, (0, 0, 1), claw, .30, 5, 7, 1.2))

    # -------------------------------------------------------------------------------------------- heads

    def head(self, kind, o, k=1.0, tilt=4, gape=24, rows=None, light=(120, 236, 255), part="Head", jaw="Jaw", R=None, tags="LR", **own):
        """a head with an open mouth, lips, teeth, tongue, drawn eyes: the lion's, bent to the measures of KIND. o = its place (the lion's lies .46 before the hinge of the carved one),
        k = its size, tilt = degrees that it looks down, gape = how far the mouth stands open (below 8 it is shut: no teeth, no tongue), rows = FIERCE or CALM eyes, own = measures of KIND that
        this creature has otherwise. -> its frame (a Block)"""
        m = {**KIND["cat"], **KIND[kind], **own}
        rows, shut = rows or (CALM if m["calm"] else FIERCE), gape < 8
        R = turn(x=tilt) if R is None else R
        sk, hi, long = m["skull"], m["high"], m["long"]
        f = .541 * m["fine"]
        # the snout, bent: y before -.2 is stretched, widths go from `wide` in front to `root` behind
        y_ = lambda y: y if y > -.2 else -.2 + (y + .2) * long                                                  # noqa: E731
        x_ = lambda x, y: x * (m["wide"] + (m["root"] - m["wide"]) * np.clip((y + .8) / .8, 0, 1))              # noqa: E731
        s_ = lambda rows: [(y_(y), x_(w, y), a * m["deep"], b * m["deep"]) for y, w, a, b in rows]              # noqa: E731
        p_ = lambda x, y, z: (x_(x, y), y_(y), z * m["deep"])                                                   # noqa: E731
        b = self.block(part, o, R, f, True, k)
        b.slab([(-.90, .72 * sk, -.34, .62 * hi), (-.74, .80 * sk, -.40, .80 * hi), (-.20, .88 * sk, -.46, .93 * hi), (.55 * m["back"], .86 * sk, -.42, .92 * hi)], m["round"])
        if m["cheek"]:
            b.box((.5 * sk, .90 * sk * m["cheek"]), (-.52, .10), (-.56, .10), .10, both=True)
        if not shut:
            b.box((.36 * m["root"], .67 * m["root"]), (-.60, .10), (-1.02, -.2), 0, both=True)                  # the flesh behind the corner of the mouth, down to the jaw
        z0 = m["eye"][2] + .14
        for i, (x0, w, y) in enumerate(((.10, .42, -1.02), (.10, .64, -1.06), (-.01, .74, -1.02), (-.01, .66, -.98))[:m["brow"]]):      # the brow: thin plates, low at the nose and high at the sides
            b.box((x0 * sk, w * sk), (y, -.5), (z0 + .092 * i, z0 + .09 + .092 * i), 0, both=True)
        for i in range(4 if m["stair"] else 0):             # a stair of small plates from the eye down to the jaw
            b.box((.6 * sk, .83 * sk), (-.86 + .11 * i, -.62 + .11 * i), (.02 - .19 * i, .22 - .19 * i), 0, both=True)
        if m["brow"]:
            b.box((-.11 * sk, .11 * sk), (-1.0, -.5), (z0 - .06, z0 + .19), 0)                                  # the skin between the brows
        if m["bare"]:                                       # a face without fur
            b.paint((-.66 * sk, .66 * sk), (-2, -.62), (-.4, z0 + .10), "pale")
        if m["eye"][3] > 2:                                 # eyes at the side: a ridge over each instead of plates across the forehead
            y = m["eye"][1]
            b.box((.5 * sk, .88 * sk + .10), (y - .32, y + .26), (z0 + .02, z0 + .13), 0, both=True)
        if "root" in self.tones:
            b.paint((-2, 2), (m["nape"], 2), (-2, .84), "root")
        if not shut:
            b.box((-.52 * m["root"], .52 * m["root"]), (-.40, .06), (-.98, -.2), .1, "throat")
            b.box((-.31 * m["root"], .31 * m["root"]), (-1.0, -.40), (-1.2, -.18), 0, cut=True)
        # ---- the snout is a box of its own that looks down
        q = self.block(part, b.at((0, -.62, m["seat"])), R @ turn(x=m["fall"]), f, True, k)
        tone = "pale" if m["snout"] == "pads" or m["bare"] else "coat"
        q.slab(s_([(-.80, .37, -.30, .04), (-.62, .46, -.34, .08), (-.20, .50, -.34, .08), (.25, .56, -.30, .10)]), .10, "pale" if m["bare"] else "coat")
        q.slab([(y_(y), w * m["bridge"], z0_ * m["deep"], z1 * m["deep"]) for y, w, z0_, z1 in ((-.80, .23, 0, .18), (-.45, .22, 0, .24), (-.12, .20, 0, .42), (.35, .20, 0, m["rise"]))], .04)
        if m["snout"] == "pads":                            # two soft lips and a nose, as beasts with fur have them
            wf = m["wide"]
            y = lambda v: y_(-.80) + (v + .80)                                                                  # noqa: E731    the front keeps its form, only the length behind it grows
            q.box((.045, .52 * wf), (y(-.92), y_(-.30)), (-.46 * m["deep"], -.10), .13 * min(1, wf) * m["soft"], "pale", both=True)
            q.box((.045, .42 * wf), (y(-1.01), y_(-.50)), (-.38 * m["deep"], -.08), .09 * min(1, wf) * m["soft"], "pale", both=True)
            n = m["nose"]
            q.box((-.27 * n, .27 * n), (y(-1.03), y(-.72)), (.0, .20), .04 * m["soft"], "nose")
            q.box((-.17 * n, .17 * n), (y(-1.03), y(-.8)), (-.18, .10), 0, "nose")
        elif m["snout"] == "disc":                          # a pig's
            q.box((-.36 * m["wide"], .36 * m["wide"]), (y_(-.80) - .18, y_(-.80) + .1), (-.30, .16), .13, "nose")
            for s in (1, -1):
                q.box((s * .16 - .055, s * .16 + .055), (y_(-.80) - .3, y_(-.80) - .10), (-.12, .04), 0, cut=True)
        else:                                               # bare: a blunt end with two nostrils that stand up
            for s in (1, -1):
                x = s * .24 * m["wide"]
                q.box((x - .10, x + .10), (y_(-.80) - .02, y_(-.80) + .30), (0, .19 * m["deep"]), .03, tone)
                q.box((x - .05, x + .05), (y_(-.80) - .2, y_(-.80) + .06), (.03 * m["deep"], .13 * m["deep"]), 0, cut=True)
        if not shut:
            q.box((-.31 * m["wide"], .31 * m["wide"]), (y_(-.80) + .0, .6), (-1.0, -.34 * m["deep"]), 0, cut=True)
        q.paint((-.31 * m["wide"], .31 * m["wide"]), (y_(-.80) - .01, .6), (-.36 * m["deep"], -.24 * m["deep"]), "mouth")
        # ---- eyes: each is drawn on a plate of its own that looks outwards as far as the kind has it
        ex, ey, ez, out = m["eye"]
        for s, tag in zip((1, -1), tags):
            n = R @ unit(A(out * s, -1, .02))
            c = b.at((ex * sk * s, ey, ez))
            if out > .5:                                    # it lies on the skin: as far out as the head reaches behind it
                c = seat(b, c, n, .42 * m["see"] * k, .12 * k)
            x = unit(np.cross(R @ A(0, 0, 1.0), n))
            w = m["see"] * k
            # it lies in a hollow of that plate, as on every other creature (_voxel.Socket)
            plate = self.block(part, c, np.stack([x, -n, np.cross(x, -n)], 1), .353 * k).box((-.66 * w, .66 * w), (-.05 * k, .24 * k), (-.56 * w, .46 * w), 0)
            full, o, _ = plate.cells()
            front = -(np.argwhere(full > 0)[:, 1].min() * plate.h + o[1]) * plate.k                              # its cells do not end where it was asked to
            pit = Socket(c + n * front + (0, 0, .03 * k), n, s, w, rows, (0, 0, 1.0), .20 * w, tag)
            self.pits.append((part, pit))
            self.see(part, tag, eye(pit.floor + n * .004, n, s, light, self.tones["coat"], w, rows))
        # ---- lips, teeth
        T, lip = self.tones["tooth"], self.tones["lip"]
        pads = m["snout"] == "pads"
        front = q.R @ A(0, -1, .1)
        for s in (1, -1):
            e = A(s, 1, 1)
            at = lambda *u: [q.at(A(p) * e) for p in u]                                                         # noqa: E731, B023
            line = [(0, -.97, -.32), (.10, -.98, -.42), (.38, -.94, -.46), (.52, -.76, -.46), (.55, -.30, -.42), (.60, .06, -.44)] if pads else [(0, -.83, -.33), (.18, -.83, -.33), (.36, -.80, -.34), (.47, -.62, -.35), (.52, -.30, -.35), (.58, .06, -.38)]
            line = [(x_(x, y), y_(max(y, -.80)) + min(0, y + .80), z * m["deep"]) for x, y, z in line] + ([] if shut else [(x_(.60, .1), .20, -.72), (x_(.54, .1), .14, -1.06)])
            if m["corner"]:                                 # the lip runs up over the cheek and tapers to a point there
                p, r = at(*line[:4]) + [b.at(A(c) * e) for c in m["corner"]], A([.035, .045, .052, .056, .060, .054, .040, .012])[:4 + len(m["corner"])] * k
                self.add(part, tube(p, r, lip, n=6, m=16))
            else:
                self.add(part, tube(at(*line), (A([.035, .045, .05, .05, .05, .055, .055, .04]) * k)[:len(line)], lip, n=6, m=14))
            if m["teeth"] and not shut:
                big, face = m["teeth"], part + "Face"
                r_ = lambda v: v * k                                                                            # noqa: E731
                if big > 0:
                    self.add(face, drop(*at(p_(.35, -.80, -.38), A(p_(.36, -.80, -.38)) + (0, -.12, -.60 * big)), r_(.10), r_(.105), front, T, .10, light=1.0))
                    for x in (.21, .075) if m["snout"] != "disc" else ():
                        self.add(face, drop(*at(A(p_(x, -.80, -.42)) + (0, -.06, 0), A(p_(x, -.80, -.42)) + (0, -.08, -.22)), r_(.062), r_(.05), front, T, .04, 4, 5, 1.0))
                for i in range(m["row"]):
                    y = -.52 + .40 * i / max(1, m["row"] - 1)
                    self.add(face, drop(*at(p_(.42 + .15 * (y + .52), y, -.40), A(p_(.43 + .15 * (y + .52), y, -.40)) + (0, 0, -.24 + .015 * i)), r_(.05), r_(.08), q.R @ e * (1, 0, 0), T, .03, 4, 5, 1.0))
        # ---- the jaw in its own frame at the hinge
        jy = lambda y: y if y > 0 else y * (1 + .60 * (long - 1)) - m["chin"] * (y < -.5)                       # noqa: E731    as long as the snout above it
        if shut:                                            # it lies close under the snout
            j = self.block(jaw, q.at((0, y_(-.80) - jy(-1.05) + .10, -.34 * m["deep"] + .06)), q.R @ turn(x=gape), f, True, k)
        else:
            j = self.block(jaw, b.at((0, -.40, -.34)), R @ turn(x=m["fall"] + gape), f, True, k)
        jx = lambda x, y: x * (m["wide"] + (m["root"] - m["wide"]) * np.clip((y + 1.05) / 1.05, 0, 1))          # noqa: E731
        j.slab([(jy(y), jx(w, y), a * m["under"], c) for y, w, a, c in ((-1.05, .36, -.42, -.05), (-.80, .43, -.48, -.05), (-.30, .52, -.50, -.05), (.12, .56, -.44, -.05))], .12)
        j.box((-.41 * m["wide"], .41 * m["wide"]), (jy(-1.05) - .09, jy(-.60)), (-.52 * m["under"], -.02), .12, tone if not pads else "pale")
        j.box((-.31 * m["wide"], .31 * m["wide"]), (jy(-1.05) - .15, jy(-.72)), (-.42 * m["under"], -.10), .08, tone if not pads else "pale")
        if not shut:
            j.box((-.30 * m["wide"], .30 * m["wide"]), (jy(-1.05) + .10, .3), (-.17, .4), 0, cut=True)
        j.paint((-.30 * m["wide"], .30 * m["wide"]), (jy(-1.05) + .09, .3), (-.17 - 1.01 * j.h, .0 if shut else -.16), "mouth")
        if not shut:                                        # the skin of the cheeks behind the teeth, or one looks through the head from the side; it reaches up into the snout
            up = lambda y: .10 + np.tan(np.radians(gape)) * abs(y) * 1.05                                       # noqa: E731
            rim = [(.28, -.16), (jy(-.82), -.16), (jy(-.82), -.02), (jy(-.50), up(jy(-.50))), (.28, .10)]
            for s in (1, -1):                               # a thin sheet beside the grid: in the grid it would lie in one plane with the head's inner wall
                self.add(jaw, sheet([[j.at((s * x * m["root"], y, z)) for y, z in rim] for x in (.293, .327)], [[self.tones["mouth"]] * 5] * 2, False))
        t = self.tones
        if not shut:
            w = m["wide"]
            self.add(jaw + "Face", tube([j.at((0, jy(y) if y > -.7 else jy(-1.05) + y + 1.05, z)) for y, z in ((.10, -.10), (-.25, .04), (-.62, .02), (-.86, .06), (-1.02, .16))],
                                        A([(.23, .09), (.25, .10), (.23, .08), (.19, .06), (.08, .03)]) * (k * w, k), [t["throat"], A(t["tongue"]) * (.845, .65, .78), t["tongue"], t["tongue"], np.minimum(255, A(t["tongue"]) * (1.06, 1.405, 1.24))], j.R @ A(0, 0, 1), 8, 9))
        for s in (1, -1):
            e = A(s, 1, 1)
            at = lambda *u: [j.at((x * w * s, y, z)) for x, y, z in u]                                          # noqa: E731, B023
            w, y0 = m["wide"], jy(-1.05) + 1.05
            rim = [(0, -1.17 + y0, -.01), (.28, -1.16 + y0, .0), (.42, -1.05 + y0, .0), (.45, jy(-.65), .0), (.55 * m["root"] / w, -.20, .02), (.60 * m["root"] / w, .02, .12)]
            if not shut:
                self.add(jaw, tube(at(*rim), A([.04, .048, .05, .05, .05, .05]) * k, lip, n=6, m=11))
            if m["teeth"] and not shut:
                big = m["teeth"]
                if big > 0:
                    self.add(jaw + "Face", drop(*at((.29, -.99 + y0, -.06), (.30, -1.06 + y0, -.06 + .48 * big)), .09 * k, .095 * k, j.R @ A(0, -1, 0), T, .10, light=1.0))
                    for x in (.15, .05):
                        self.add(jaw + "Face", drop(*at((x, -1.05 + y0, -.06), (x, -1.07 + y0, .11)), .048 * k, .045 * k, j.R @ A(0, -1, 0), T, .04, 4, 5, 1.0))
                for i in range(max(0, m["row"] - 1)):
                    y = -.74 + .22 * i if m["row"] < 4 else -.80 + .60 * i / (m["row"] - 2)
                    self.add(jaw + "Face", drop(*at((.37 + .04 * i * (m["row"] < 4), jy(y), -.06), (.37 + .04 * i * (m["row"] < 4), jy(y), .16)), .05 * k, .075 * k, j.R @ e * (1, 0, 0), T, .03, 4, 5, 1.0))
        b.snout, b.jaw = q, j
        return b

    def bird(self, o, k=1.0, tilt=0, gape=14, beak=((0, 0), (-.50, .03), (-.98, -.12), (-1.20, -.40)), wide=.25, high=.27, rows=FIERCE, light=(120, 236, 255), tones=((255, 206, 96), (240, 166, 48), (150, 92, 30)), out=1.15, see=.50, part="Head",
             jaw="Jaw", brow=2):
        """a bird's head: a round crown in steps, drawn eyes that look sideways and forward, a smooth beak of two halves. beak = (y, z) from its root to its tip, wide, high = half sizes at the root"""
        R = turn(x=tilt)
        b = self.block(part, o, R, .5, True, k)
        b.slab([(-.62, .38, -.40, .46), (-.50, .52, -.52, .66), (-.15, .64, -.62, .86), (.30, .64, -.62, .88), (.62, .48, -.54, .70)], .32)
        for i in range(brow):
            b.box((.14, .58 + .05 * i), (-.70 - .03 * i, -.1), (.36 + .08 * i, .44 + .08 * i), 0, both=True)
        for s, tag in ((1, "L"), (-1, "R")):
            n = R @ unit(A(out * s, -1, .02))
            c = seat(b, b.at((.50 * s, -.40, .16)), n, .42 * see * k, .12 * k)
            x = unit(np.cross(R @ A(0, 0, 1.0), n))
            w = see * k
            self.block(part, c, np.stack([x, -n, np.cross(x, -n)], 1), .30).box((-.48 * w, .48 * w), (-.045 * k, .24 * k), (-.30 * w, .38 * w), 0)
            self.see(part, tag, eye(c + n * .06 * k + (0, 0, .02 * k), n, s, light, self.tones["coat"], w, rows))
        line = A([(0, -.48 + y, .02 + z) for y, z in beak])
        size = np.linspace(1, .06, len(beak))[:, None] ** .8 * A(wide, high) * k
        self.add(part, tube([b.at(p) for p in line], size, [tones[0]] + [tones[1]] * (len(beak) - 2) + [tones[2]], R @ A(0, 0, 1), 10, 10, power=1.7))      # power < 2: a ridge above and an edge at the sides
        j = self.block(jaw, b.at((0, -.36, -.16)), R @ turn(x=gape), .5, True, k)
        j.box((-.24, .24), (-.12, .20), (-.16, .02), .05)
        n = len(beak) - 1
        self.add(jaw, tube([j.at((0, -.08 + .80 * y, -.05)) for y, _ in beak[:-1]] + [j.at((0, -.08 + .72 * beak[-1][0], -.02))], np.linspace(1, .10, n + 1)[:, None] ** .8 * A(wide * .82, high * .42) * k, [tones[1]] * n + [tones[2]], R @ A(0, 0, 1), 8, 8))
        b.jaw = j
        return b

    def see(self, part, tag, got):
        """puts a drawn eye (from eye()) on a head: tag = "L", "R", for further heads "L2", "R2", ..."""
        for name, g in got.items():
            name = part if name == "Head" else name[:3] + tag + name[4:]
            self.add(name, *g)
            if name != part:
                self.on[name] = name[:-4] if name.endswith("Glow") else part

    def mask(self, o, size=(.70, .55, .55), k=1.0, tilt=0, light=(120, 236, 255), rows=CALM, out=.35, see=.42, eye_at=(.36, .08), part="Head", tags="LR"):
        """the head of a machine: one block with a flat face, plates that stand one step proud, drawn eyes. size = its half sizes across, deep, high"""
        R = turn(x=tilt)
        x, y, z = size
        b = self.block(part, o, R, .5, True, k)
        plate = "plate" if "plate" in self.tones else "coat"
        b.box((-x, x), (-y, y), (-z, z), .14)
        b.box((-x * .82, x * .82), (-y * .7, y * .8), (z - .02, z + .07), .06, plate)
        b.box((x * .9, x + .07), (-y * .6, y * .6), (-z * .7, z * .6), 0, plate, both=True)
        self.eyes(b, [((eye_at[0], -y, eye_at[1]), out)], see, light, rows, part, tags)
        return b

    def eyes(self, b, places, wide, light, rows, part="Head", tags="LR", lid="coat"):
        """drawn eyes on a head that is there already, one pair for each place ((across, before, high), how far it looks sideways)"""
        k = b.k
        for i, (c, out) in enumerate(places):
            for s, tag in zip((1, -1), tags):
                n = b.R @ unit(A(out * s, -1, .02))
                c_ = seat(b, b.at(A(c) * (s, 1, 1)), n, .42 * wide * k, .12 * k)
                x = unit(np.cross(b.R @ A(0, 0, 1.0), n))
                w = wide * k
                self.block(part, c_, np.stack([x, -n, np.cross(x, -n)], 1), .30).box((-.5 * w, .5 * w), (-.045 * k, .24 * k), (-.38 * w, .42 * w), 0)
                self.see(part, tag, eye(c_ + n * .06 * k, n, s, light, self.tones[lid], w, rows))

    def insect(self, o, k=1.0, tilt=0, light=(120, 236, 255), jaws=1.0, wide=1.0, long=1.0, see=.62, rows=BUG, out=1.0, horn=None, part="Head", jaw="Jaw", tags="LR"):
        """the mask of an insect: a shield that narrows to the mouth, large round eyes at its corners, two curved mandibles. jaws = their size (0 = none), horn = their colour (light, dark)"""
        R = turn(x=tilt)
        b = self.block(part, o, R, .5, True, k)
        w = wide
        b.slab([(-.62 * long, .34 * w, -.52, .40), (-.44 * long, .56 * w, -.44, .60), (.0, .74 * w, -.34, .70), (.44, .70 * w, -.30, .66), (.60, .52 * w, -.20, .50)], .26)
        plate = "plate" if "plate" in self.tones else "coat"
        b.box((-.30 * w, .30 * w), (-.74 * long, .2), (.20, .74), .10, plate)                                   # the shield of the brow, in two layers, and the lip under it
        b.box((-.20 * w, .20 * w), (-.82 * long, .1), (.34, .82), .06, plate)
        b.box((-.24 * w, .24 * w), (-.76 * long, -.3), (-.54, -.10), .05, plate)
        b.box((-.15 * w, .15 * w), (-.70 * long, -.3), (-.80, -.40), 0, "throat")
        self.eyes(b, [((.50 * w, -.26 * long, .16), out)], see, light, rows, part, tags)
        j = self.block(jaw, b.at((0, -.36 * long, -.46)), R, .5, True, k)
        j.box((-.34 * w, .34 * w), (-.20, .22), (-.16, .10), .05, plate)
        pale, deep = horn or (self.tones["tooth"], A(self.tones["tooth"]) * .7)
        for s in (1, -1) if jaws else ():
            q = lambda *v: j.at(A(v) * (s, 1, 1))                                                               # noqa: E731, B023
            g = jaws
            self.add(jaw, tube([q(.30 * w, -.06, -.04), q(.30 * w + .22 * g, -.34 * g, -.12 * g), q(.24 * w + .16 * g, -.72 * g, -.26 * g), q(.06, -.98 * g, -.36 * g)], A([.15, .14, .10, .012]) * k * (.5 + .5 * g), [deep, pale, pale, deep], R @ A(0, 0, 1), 8, 9))
            self.add(jaw, drop(q(.26 * w + .17 * g, -.52 * g, -.20 * g), q(.12 * w, -.66 * g, -.24 * g), .07 * k * g, .07 * k * g, R @ A(0, 0, 1), pale, .1, 4, 6))
        b.jaw = j
        return b

    def fish(self, kind, o, k=1.0, tilt=0, gape=16, light=(120, 236, 255), rows=None, part="Head", jaw="Jaw", tags="LR", back="coat", belly="pale", **own):
        """a fish's head, in one line with its body: kind = "shark" (a wedge that overhangs the mouth), "round" (a koi: blunt, thick lips), "ray" (flat and wide), "gulper" (a huge mouth).
        o = the middle of its neck, where the body begins; its widths there are (wide, high) of FISH; own = other measures of FISH"""
        m = {**FISH[kind], **own}
        R = turn(x=tilt)
        w, h, d, L = m["wide"], m["high"], m["deep"], m["long"]
        b = self.block(part, o, R, .8 * m["fine"], True, k)
        b.slab([(-L * t, w * x, -d * a, h * c) for t, x, a, c in m["rows"]][::-1], m["round"], back)
        b.paint((-9, 9), (-9, 9), (-9, m["line"]), belly)
        for i in range(m["brow"]):
            b.box((w * .45, w * (.93 - .05 * i)), (-L * (m["eye"][0] + .16) - .03 * i, -L * (m["eye"][0] - .16)), (m["eye"][1] + .24 + .08 * i, m["eye"][1] + .32 + .08 * i), 0, back, both=True)
        y0, y1, jw, jd = m["jaw"]                           # the lower jaw: from (hinge) and to (tip) along the head, how wide, how deep
        b.box((-w * jw * .86, w * jw * .86), (-L * y1 + .06, -L * y0 + .25), (-9, m["mouth"]), 0, cut=True)
        b.paint((-w * jw * .87, w * jw * .87), (-L * y1 + .05, -L * y0 + .33), (m["mouth"] - .01, m["mouth"] + .09), "mouth")
        b.box((-w * .8, w * .8), (-L * y0 + .1, .1), (-d * .9, m["mouth"]), .1, "throat")
        j = self.block(jaw, b.at((0, -L * y0, m["mouth"] - .03)), R @ turn(x=gape), .8 * m["fine"], True, k)
        l = L * (y1 - y0)
        j.slab([(-l, w * jw * .62, -jd * .55, 0), (-l * .75, w * jw * .84, -jd * .85, 0), (-l * .3, w * jw, -jd, 0), (.25, w * jw * 1.04, -jd, 0)], .14, belly)
        j.box((-w * jw * .74, w * jw * .74), (-l + .10, .3), (-.13, .3), 0, cut=True)
        j.paint((-w * jw * .75, w * jw * .75), (-l + .09, .3), (-.25, -.12), "mouth")
        T, lip = self.tones["tooth"], self.tones["lip"]
        rim = lambda f, y: w * jw * (.62 + .38 * np.clip((l + y) / (.7 * l), 0, 1) ** .7) * f                      # noqa: E731    half the width of the jaw at a place along it
        if m["teeth"]:
            n, long = m["teeth"]
            for s in (1, -1):
                for i in range(n):                          # one row round each jaw, triangles that stand close
                    t = (i + .5) / n
                    x, y = (rim(.80, -l), -l + .05) if t < .22 else (rim(.88, -l + l * (t - .22) * .95), -l + l * (t - .22) * .95)
                    x *= t / .22 if t < .22 else 1
                    out = j.R @ (A(0, -1, 0) if t < .22 else A(s, -.2, 0))
                    z = long * (1 - .35 * t)
                    self.add(jaw + "Face", drop(j.at((s * x, y, -.06)), j.at((s * x * .97, y, z)), .085 * k, .045 * k, out, T, .02, 4, 5, 1.0))
                    a = b.at((s * x, y - L * y0, m["mouth"] + .08))
                    self.add(part + "Face", drop(a, b.at((s * x * .97, y - L * y0, m["mouth"] - z)), .09 * k, .045 * k, out, T, .02, 4, 5, 1.0))
        else:                                               # thick lips
            for f, name, z in ((b, part, m["mouth"] + .02), (j, jaw, -.02)):
                y_ = -L * y0 if f is b else 0
                self.add(name, tube([f.at((x, y + y_, z)) for x, y in ((-rim(1, 0), 0), (-rim(1, -l * .7), -l * .7), (0, -l - .05), (rim(1, -l * .7), -l * .7), (rim(1, 0), 0))], [.05 * k, .07 * k, .08 * k, .07 * k, .05 * k], self.tones.get("lips", lip), n=6, m=13))
        self.add(jaw + "Face", tube([j.at((0, y, z)) for y, z in ((.1, -.10), (-.4 * l, -.04), (-.8 * l, -.06))], A([(.5, .06), (.46, .07), (.2, .04)]) * (w * jw * k, k), self.tones["tongue"], j.R @ A(0, 0, 1), 8, 6))
        self.eyes(b, [((w * .5, -L * m["eye"][0], m["eye"][1]), m["eye"][2])], m["see"], light, rows or (CALM if m["calm"] else FIERCE), part, tags, back)
        b.jaw = j
        return b

    def fin(self, part, o, corners, thick=2.5, R=None, tone="coat", edge=None, fine=1.0):
        """a fin or a wing as a plate with a clean stair as its outline: corners = [(y, z), ...] round it in its own frame R at o; thick in steps; edge = (tone, corners) painted on it"""
        b = self.block(part, o, R, fine)
        t = thick * self.step * fine / 2
        b.outline((-t, t), corners, tone)
        if edge:
            b.ops.append(("outline", ([-9, 9], A(edge[1])), 0, 2, edge[0], None))
        return b

    def ear(self, h, tag, at=(.86, -.50, .84), kind="round", k=1.0, rot=(-4, 34, 20), inner="ear"):
        """h = the head; at = its foot in the head's units; kind = "round" (cat, bear), "point" (wolf, fox), "leaf" (deer, horse, cow), "long" (rabbit); rot = degrees back, outwards, turned to the side"""
        s = 1 if tag[-1] == "L" else -1
        name = tag if tag.startswith("Ear") else "Ear" + tag
        x, y, z = rot
        e = self.block(name, h.at(A(at) * (s, 1, 1)), h.R @ turn(z=z * s) @ turn(y=y * s) @ turn(x=x), .459, True, h.k * k)
        if kind == "round":                                 # a circle of steps, hollow, with a round back
            e.slab([(-.14, .39, -.16, .62), (.16, .39, -.16, .62)], .39)
            e.slab([(.14, .31, -.08, .54), (.30, .31, -.08, .54)], .31)
            e.slab([(-.3, .235, .0, .47), (.0, .235, .0, .47)], .235, inner, cut=True)
            e.paint((-.24, .24), (-.0, .08), (-.0, .48), inner)
            return e
        n, wide, long = {"point": (6, .40, .95), "leaf": (7, .27, 1.05), "long": (9, .25, 1.9)}[kind]
        for i in range(n):                                  # a stack of plates that grow narrower to the tip; hollow in front
            t = i / (n - 1)
            w = wide * (1 - .86 * t ** 1.3 if kind == "point" else np.sin(np.pi * (.22 + .72 * t)) ** .7)
            a, c = -.12 + (long + .12) * i / n, -.12 + (long + .12) * (i + 1) / n
            e.box((-w, w), (-.10, .22), (a, c), 0)
            if w > .16 and 0 < i < n - 1:
                e.box((-w + .09, w - .09), (-.3, .0), (a, c), 0, cut=True)
                e.paint((-w + .08, w - .08), (-.0, .09), (a, c), inner)
        return e

    # -------------------------------------------------------------------------------------------- leaves

    def rounds(self, part, mass, rounds, seed=5, core=None, over=None, under=.26):
        """leaves in rounds, the front ones over the roots of those behind. mass = rows (y, z of the middle, half width, height up, depth down) of the body they lie on; rounds = (y, how many, half
        the round in degrees, length, half width, how far off, colours from root to tip), from the back to the front; over = (y, z, x): leaves behind y and below z pass outside of x"""
        r, E = np.random.default_rng(seed), A(mass)

        def egg(y, a, out=0.0):
            """a place on the mass: y = how far back, a = the angle from the top to its left side"""
            z, rx, up, down = (np.interp(y, E[:, 0], E[:, i]) for i in (1, 2, 3, 4))
            c, s = np.cos(a), np.sin(a)
            q = up if c > 0 else down
            return A(s * rx, y, z + c * q) + unit(A(s / rx, 0, c / q)) * out
        if core:
            ys, colour = core
            a = 2 * np.pi * np.arange(10) / 10
            self.add(part, sheet([[egg(y, q, -.09) for q in a] for y in ys], [[A(colour) for _ in a] for _ in ys]))      # the dark mass under the leaves
        for y, n, half, long, wide, off, tones in rounds:
            first = r.uniform(0, 1) if half == 180 else .5
            for i in range(n):
                a = np.radians(-half + 2 * half * (i + first) / n) + r.normal() * .05
                side, below = abs(np.sin(a)), max(0, -np.cos(a))
                L = long * r.uniform(.88, 1.14)
                fall = .62 * side + .15                     # those at the side sink as they run back
                back = np.sqrt(max(.12, 1 - fall ** 2)) * (1 - .62 * below)
                p = []
                for f in (-.12, .25, .65, 1):
                    q = egg(y + f * L * back, a + np.sign(np.sin(a)) * f * L * fall / 1.5 * (1 - below), off + L * (.05 * max(f, 0) + .17 * f ** 2) - .12 * (f < 0))
                    q[2] -= below * max(f, 0) * L * under   # the beard hangs
                    p.append(q)
                if over:
                    low = [over[2] - abs(q[0]) for q in p if q[1] > over[0] and q[2] < over[1] and abs(q[0]) > .7]
                    for q, f in zip(p, (0, .4, .8, 1)):     # they pass over the shoulder, not through it
                        q[0] += np.sign(q[0]) * f * np.clip(max(low, default=0), 0, .45)
                n_ = unit(egg(y + .4 * L * back, a, 1) - egg(y + .4 * L * back, a))
                fine = 6 if y < rounds[-3 % len(rounds)][0] + 1e-6 and len(rounds) > 2 and y <= rounds[-2][0] + 1e-6 else 5 if y < rounds[0][0] - 1e-6 else 4
                self.add(part, leaf(p, wide * r.uniform(.88, 1.12), n_ + A(0, .15, 0), np.clip(A(tones) * r.uniform(.90, 1.12), 0, 255), .06, .32, fine))

    def tuft(self, part, axis, rounds, tones, wide=.24, seed=2, after=0):
        """a brush of leaves round a line: axis(t) = the place after t units of it, rounds = (from t, how many, length, how thick[, colours])"""
        r = np.random.default_rng(seed)
        for at, n, long, out, *own in rounds:
            way = unit(axis(at + .5 * long) - axis(at))
            side = unit(np.cross(way, (0, 1, 0) if abs(way[1]) < .9 else (0, 0, 1.0)))
            top = np.cross(way, side)
            side, top = (A(1.0, 0, 0), A(0, 1.0, 0)) if way[2] > .9 else (side, top)
            for i in range(n):
                a = 2 * np.pi * i / n + at * 5
                d = np.cos(a) * side + np.sin(a) * top
                L = long * r.uniform(.88, 1.12)
                self.add(part, leaf([axis(at) + d * .05, axis(at + .30 * L) + d * out, axis(at + .66 * L) + d * out, axis(at + L) + d * out * .85], wide, d, own[0] if own else tones, .05, .32, 5))

    def feather(self, part, pts, wide, up, tones, thick=.05, heart=(.70, .40), m=6):
        """one broad blade with painted fields: tones = (rim, field, heart) or (rim, field) or (one,); pts from its root to its tip, wide = half its width"""
        up = unit(up)
        for i, c in enumerate(tones):
            s = (1, *heart)[i]
            q = curve(pts, 21)
            q = q[int(20 * (1 - s) * .45):int(21 - 20 * (1 - s) * .30)] + up * (.012 + .30 * wide * (1 - s)) * (i > 0)
            self.add(part, leaf(q[[0, len(q) // 3, 2 * len(q) // 3, -1]], wide * s, up, [A(c) * .88, c, np.minimum(255, A(c) * 1.08)], thick * (.4 if i else 1), .22, m, .55, .42))

    # -------------------------------------------------------------------------------------------- things that sit on limbs

    def ring(self, part, a, z, share, wide, deep, tall, colours=((196, 122, 34), (255, 226, 130), (246, 180, 52), None, None, (246, 180, 52), (255, 226, 130), (196, 122, 34)), band=(58, 42, 146), n=12):
        """a cuff round the line from a to z -> (at(x, y, t) = a place on it, its frame)"""
        a, z = A(a), A(z)
        R = along(a, z)
        o = a + R[:, 1] * np.linalg.norm(z - a) * share
        at = lambda x, y, s: o + R[:, 0] * x + R[:, 2] * y + R[:, 1] * s                                       # noqa: E731
        g = 2 * np.pi * (np.arange(n) + .5) / n
        ca, sa = (np.sign(f) * np.abs(f) ** (1 / 3) for f in (np.cos(g), np.sin(g)))
        rows = [(0, wide - .06, deep - .06), (0, wide + .05, deep + .05), (.07, wide + .05, deep + .05), (.07, wide, deep), (tall - .07, wide, deep), (tall - .07, wide + .05, deep + .05), (tall, wide + .05, deep + .05), (tall, wide - .06, deep - .06)]
        self.add(part, sheet([[at(u * c, v * s, t) for c, s in zip(ca, sa)] for t, u, v in rows], np.clip([[A(band if k is None else k) * (1 + .10 * s) for s in sa] for k in colours], 0, 255), False, True, (False, False)))
        return at, R

    def star(self, part, c, n, up, r, thick, colour, points=4, inner=.30):
        self.add(part, star(c, n, up, r, thick, colour, points, inner))

    def things(self, hair=(), move=None):
        """crown, armour, horns, cloth, glowing signs and whole parts from the version B file, laid on this animal; hair = parts whose locks come along too; move = {part: f(corners) -> corners}
        for things that must sit otherwise on this animal, such as a cloth that has to end before the thigh. Needs Blender (tools/art/turn.py)"""
        import _step
        for name, got in _step.things(self.pid, self.cells, hair).items():
            for q in got:
                if move and name in move:
                    q["V"] = move[name](q["V"])
                q["V"][:, 2] += max(0, -q["V"][:, 2].min())                                                     # a chain lies on the ground, not under it, or it lifts the animal
            self.add(name, *got)

    # -------------------------------------------------------------------------------------------- the end

    def all(self):
        """{part: [pieces]}, with the boxes of each part cut free of what lies inside of a neighbour"""
        for b, m, r in self.sides:                          # two faces that lie nearly in one plane would cut each other into splinters
            x = min([m[0] + r[0]] + [x - 1.5 * self.step for y, x in self.reach if abs(y - m[1]) < r[1] + 6 * self.step])
            b.plate((0, x), (m[1] - r[1], m[1] + r[1]), (m[2] - r[2], m[2] + r[2]), .6 * min(r[1], r[2]), both=True)
        self.sides = []
        out = {n: pieces(bs, self.paint) for n, bs in self.cells.items()}
        for n, pit in self.pits:
            out[n] = [pit.carve(g) for g in out[n]]
        for n, q in self.parts.items():
            out[n] = out.get(n, []) + q
        return out

    def save(self, whole=True):
        """-> assets/models/BeastsVoxel/<Id>.glb, .json; whole = False writes what is there yet to qa/beasts/voxel/tmp, so that no finished model is lost"""
        parts = self.all()
        if getattr(self, "lean", None):
            slim(parts, *self.lean)
        off = A((self.low[0] + self.top[0]) / 2, (self.low[1] + self.top[1]) / 2, self.low[2])
        return _finish.save(self.pid, parts, off, _finish.OUT if whole else os.path.join(_finish.ROOT, "qa", "beasts", "voxel", "tmp"), whole, self.on, getattr(self, "new", None))


def slim(parts, h, k=1.0, side=.16, nose=.17, chin=.15, deep=.15, level=.30, near=.2, far=-1.0, low=-.9, wide=.88):
    """a leaner face, as slim() of _step.py: the finished head is drawn in along its own axes, most at nose and jaw; what stands off the skull only moves in with it. Measures of the head's own frame"""
    for n, q in parts.items():
        for p in q if re.match(r"(Head|Jaw|Eye|Lid|Ear)", n) else ():
            v = (A(p["V"]) - h.o) @ h.R / h.k
            front, down = np.clip((near - v[:, 1]) / (near - far), 0, 1.1), np.clip((level - v[:, 2]) / (level - low), 0, 1.4)
            s = 1 - k * (side + nose * front + chin * down)
            x = np.where(np.abs(v[:, 0]) < wide, v[:, 0] * s, v[:, 0] - np.sign(v[:, 0]) * wide * (1 - s))
            z = np.where(v[:, 2] < level, level + (v[:, 2] - level) * (1 - k * deep), v[:, 2])
            p["V"] = np.c_[x, v[:, 1], z] @ h.R.T * h.k + h.o


def path(pts):
    """a smooth line -> f(t) = the place after t units of it; beyond its end it goes straight on"""
    p = curve(pts, 60)
    long = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]

    def at(t):
        if t > long[-1]:
            return p[-1] + unit(p[-1] - p[-3]) * (t - long[-1])
        return p[0] + unit(p[1] - p[0]) * t if t < 0 else A([np.interp(t, long, c) for c in p.T])
    at.long = long[-1]
    return at


def seat(b, c, n, wide, high):
    """the place on the line from c along n where a flat thing of this half width and height lies on a block without sinking into it"""
    full, o, _ = b.cells()
    P = b.o + ((np.argwhere(full > 0) + .5) * b.h + o) @ b.R.T * b.k
    x = unit(np.cross(b.R @ A(0, 0, 1.0), n))
    near = (np.abs((P - c) @ x) < wide) & (np.abs((P - c) @ np.cross(n, x)) < high)
    return c + n * (((P[near] - c) @ n).max() + .5 * b.h * b.k * np.abs(b.R.T @ n).sum() if near.any() else 0)


def star(c, n, up, r, thick, colour, points=4, inner=.30):
    n, up = unit(n), unit(up)
    x = np.cross(up, n)
    ring = [A(c) + (x * np.sin(t) + up * np.cos(t)) * r * (1 if i % 2 == 0 else inner) for i, t in enumerate(np.pi * np.arange(2 * points) / points)]
    V = [*ring, A(c) + n * thick, A(c) - n * thick]
    m = 2 * points
    F = [(i, (i + 1) % m, m) for i in range(m)] + [((i + 1) % m, i, m + 1) for i in range(m)]
    f = F[0]
    if np.dot(np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]), n) < 0:
        F = [q[::-1] for q in F]
    c_ = np.array([A(colour) * (.88 if i % 2 else 1.0) for i in range(m)] + [np.minimum(255, A(colour) * 1.18)] * 2)
    return dict(V=A(V), F=F, C=np.clip(c_, 0, 255), U=np.zeros((m + 2, 2)), smooth=False, shared=True)


# the measures of a fish's head: rows = (share of its length from the neck to the snout, width, depth below, height above) against wide, deep, high; line = below it the belly's colour; mouth = how
# high it lies; jaw = (hinge, tip) as shares of the length, width, depth; eye = (share of the length, how high, how far it looks sideways); teeth = (how many a side, how long) or None
FISH = {
    "shark": dict(wide=.95, high=1.0, deep=.62, long=1.9, rows=((0, 1, 1, 1), (.35, .92, .92, .92), (.65, .74, .60, .72), (.85, .52, .30, .50), (1, .30, .10, .26)), round=.26, line=.02, mouth=-.16, jaw=(.22, .78, .84, .46),
                  eye=(.42, .20, 2.2), see=.42, calm=False, brow=2, teeth=(7, .20), fine=1),
    "round": dict(wide=.90, high=.95, deep=.80, long=1.15, rows=((0, 1, 1, 1), (.4, 1, .95, .92), (.75, .84, .75, .66), (1, .60, .50, .34)), round=.34, line=-.30, mouth=-.30, jaw=(.45, .98, .62, .34),
                  eye=(.48, .14, 2.4), see=.50, calm=True, brow=0, teeth=None, fine=.9),
    "ray": dict(wide=1.5, high=.50, deep=.36, long=1.2, rows=((0, 1, 1, 1), (.5, .96, .95, .92), (.8, .84, .75, .70), (1, .62, .40, .36)), round=.20, line=-.06, mouth=-.14, jaw=(.35, .90, .56, .26),
                eye=(.72, .16, 1.1), see=.44, calm=False, brow=1, teeth=(6, .12), fine=.9),
    "gulper": dict(wide=.95, high=.60, deep=.40, long=1.7, rows=((0, 1, 1, 1), (.5, .96, .9, .85), (.85, .80, .6, .60), (1, .62, .40, .40)), round=.22, line=-.9, mouth=-.10, jaw=(.10, 1.0, .98, .60),
                   eye=(.70, .20, 1.6), see=.34, calm=False, brow=2, teeth=(8, .30), fine=.9),
}


# the measures of a head against the lion's: skull = width, high = height of the skull, back = how far it reaches back, round = its corners; long = the snout's length, wide, root = its width in
# front and behind, deep = its height, seat = how high it sits, fall = degrees it looks down, bridge, rise = width and height of the bridge of the nose; snout = "pads", "disc", "bare"; nose = its size;
# eye = (across, before, high, how far it looks sideways: above 2 it lies at the side), see = the eye's width, calm = round eyes; brow = how many plates; cheek = how far the cheeks stand out (0 =
# none); stair; bare = a face without fur in the tone "pale"; teeth = size of the fangs (0 = no teeth, -1 = a row without fangs), row = teeth a side; under = depth of the jaw, chin = how far
# it reaches forward; nape = where the skin under a mane begins (tone "root"); fine = its step against the lion's;
# soft = how round the muzzle and the nose are; corner = places on the head where the upper lip tapers off, instead of the lip that hangs down to the jaw
KIND = {
    "cat": dict(skull=1, high=1, back=1, round=.20, long=1, wide=1, root=1, deep=1, seat=.24, fall=16, bridge=1, rise=.66, snout="pads", nose=1, eye=(.465, -.94, .42, .40), see=.60, calm=False, brow=4, cheek=1, stair=True,
                bare=False, teeth=1, row=3, under=1, chin=0, nape=-.44, fine=1, soft=1, corner=()),
    "dog": dict(skull=.90, high=.92, long=1.75, wide=.74, root=.86, deep=.92, seat=.16, fall=11, bridge=.86, rise=.62, nose=.86, eye=(.46, -.92, .40, .55), brow=3, cheek=1.04, stair=False, teeth=.9, row=5, under=.82),
    "fox": dict(skull=.92, high=.86, long=1.55, wide=.52, root=.80, deep=.80, seat=.12, fall=12, bridge=.66, rise=.62, nose=.62, eye=(.48, -.92, .36, .60), brow=2, cheek=1.18, stair=False, teeth=.62, row=4, under=.66),
    "bear": dict(skull=1.06, high=1.04, round=.30, long=1.15, wide=.86, root=.92, deep=1.05, seat=.12, fall=8, bridge=1.05, rise=.50, nose=1.05, eye=(.42, -.94, .40, .45), see=.44, brow=3, cheek=1.06, stair=False, teeth=1, row=3),
    "horse": dict(skull=.70, high=1.0, back=.8, long=2.1, wide=.80, root=.94, deep=1.35, seat=.14, fall=34, bridge=1.15, rise=.30, snout="bare", eye=(.70, -.52, .40, 3), see=.46, calm=True, brow=0, cheek=1.12, stair=False, teeth=-1,
                  row=4, under=.80),
    "deer": dict(skull=.70, high=.92, back=.8, long=1.65, wide=.64, root=.90, deep=1.10, seat=.16, fall=28, bridge=.90, rise=.36, nose=.70, eye=(.70, -.52, .38, 3), see=.48, calm=True, brow=0, cheek=1.0, stair=False, teeth=0, row=0,
                 under=.62),
    "ox": dict(skull=.94, high=.94, long=1.55, wide=1.10, root=.96, deep=1.30, seat=.12, fall=28, bridge=1.45, rise=.30, snout="bare", eye=(.90, -.60, .34, 2.4), see=.46, calm=True, brow=0, cheek=0, stair=False, teeth=-1, row=3,
               under=.80),
    "rodent": dict(skull=1.0, high=1.05, round=.34, long=.75, wide=.62, root=.80, deep=.80, seat=.06, fall=6, bridge=.70, rise=.50, nose=.60, eye=(.58, -.86, .34, .85), see=.46, calm=True, brow=1, cheek=1.10, stair=False, teeth=0,
                   row=0, under=.70),
    "pig": dict(skull=1.02, high=.96, round=.28, long=1.25, wide=.84, root=.92, deep=.95, seat=.02, fall=6, bridge=1.0, rise=.50, snout="disc", eye=(.52, -.88, .36, .60), see=.44, brow=3, cheek=1.05, stair=False, teeth=.9, row=2,
                under=.80),
    "ape": dict(skull=.98, high=1.02, round=.26, long=.72, wide=.92, root=.98, deep=1.12, seat=.02, fall=4, bridge=.60, rise=.40, snout="bare", eye=(.34, -.95, .36, .16), see=.46, brow=3, cheek=.95, stair=False, bare=True, teeth=.7,
                row=3, under=1.05),
    "dragon": dict(skull=.92, high=.84, back=1.1, round=.12, long=1.95, wide=.80, root=.94, deep=1.0, seat=.10, fall=9, bridge=.90, rise=.60, snout="bare", eye=(.50, -.88, .36, .75), see=.56, brow=3, cheek=1.08, stair=True, teeth=.8,
                   row=6, under=.82),
    "lizard": dict(skull=.92, high=.70, back=1.1, round=.16, long=2.6, wide=.74, root=.96, deep=.78, seat=.0, fall=4, bridge=.80, rise=.50, snout="bare", eye=(.52, -.80, .38, .75), see=.46, brow=2, cheek=1.0, stair=False, teeth=.62,
                   row=7, under=.72),
    "snake": dict(skull=1.06, high=.66, round=.24, long=1.35, wide=.86, root=1.08, deep=.74, seat=.0, fall=5, bridge=.90, rise=.42, snout="bare", eye=(.56, -.84, .28, .75), see=.52, brow=2, cheek=1.0, stair=False, teeth=1.25, row=0,
                  under=.60),
}
