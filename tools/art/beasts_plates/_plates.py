"""_plates: a kit for pets in the style of the Aurora Wyrm (docs/VOXEL_LOOK.md, 8h): armour plates of real blocks, each turned in its own direction, few calm masses, fins as thick sheets.
A pet is one short file (HerculesBeetle.py shows all of it):
    p = Pet("HerculesBeetle", TONES, h=.11)       its joints and effect places are those of the pet of today; all places are studs of its file: x = its left, -y = its front, z = up
    p.ring / p.rings / p.limb / p.joint           plates along a line: bodies, tails, necks, legs          p.shell   half a ring, hollow: wing cases
    p.horn, p.blade, p.fang, p.fin                a horn in one mass, a flat blade, a tooth, a fin with rim, heart and stripes
    p.block(part, o, R, h)                        anything else: .box .slab .outline .paint of beasts_voxel/_voxel.py, with .hole (a cut by a box that is turned otherwise)
    p.eye(head, at, look, wide)                   a socket with the game's pixel eye, its lid and a brow
    p.fade[tone] = other, a, z                    a colour that runs into another one between two places          p.speck(part)   a part that the new form does without
    p.save()                                      writes assets/models/BeastsPlates/<Id>.glb, .json and says what is wrong (missing parts, faces in one plane, its height)
Colours are names of TONES, "r,g,b", or either with a factor: "gold*.6". The file of a pet also holds VIEW, HEAD and POSES for _look.py. glow = a part <name>Glow; it has one colour. Runs in the system Python; _look.py draws, _check.py checks."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.join(os.path.dirname(HERE), "beasts_voxel"), os.path.dirname(os.path.dirname(HERE))]
import _finish  # noqa: E402
import hybrid_check  # noqa: E402
from _voxel import A, CALM, FIERCE, INK, Block, along, curve, eye, pieces, side_tone, turn, unit  # noqa: E402, F401

OLD, OUT = _finish.OUT, os.path.join(_finish.ROOT, "assets", "models", "BeastsPlates")
back = lambda v: A(-v[0], v[2], v[1])                       # noqa: E731    a place of the game -> of the builder


class Plate(Block):
    """a Block with a colouring of its own (tint), one that can be bent (it is built straight, `bent` lays its places), with holes and with paint in any outline"""
    tint = bent = part = None

    def piece(self, paint):
        assert self.cells()[0].any(), "a block of %s at %s is thinner than its square of %.3f, or cut away" % (self.part, self.o.round(2), self.h)
        q = super().piece(self.tint or paint)
        return dict(q, V=self.bent((q["V"] - self.o) @ self.R)) if self.bent else q

    def hole(self, o, R, x, y, z):
        """cuts away what lies in a box with another frame, for an eye or a mouth"""
        self.ops.append(("hole", (R.T @ self.R * self.k, R.T @ (self.o - A(o)), A([x, y, z])), 0, 2.0, "cut", True))
        return self

    def stripe(self, x, corners, tone):
        """colours what lies in an outline: x = (from, to), corners = [(y, z), ...]"""
        self.ops.append(("outline", (sorted(x), A(corners)), 0, 2.0, tone, None))
        return self

    @staticmethod
    def inside(op, X, Y, Z, snap=None):
        if op[0] != "hole":
            return Block.inside(op, X, Y, Z, snap)
        M, t, q = op[1]
        return np.logical_and.reduce([(a <= M[i, 0] * X + M[i, 1] * Y + M[i, 2] * Z + t[i]) & (M[i, 0] * X + M[i, 1] * Y + M[i, 2] * Z + t[i] <= z) for i, (a, z) in enumerate(q)])

    def cells(self):
        """an outline with cut = None is paint; paint and cuts come in the order in which they were given"""
        paint, ops = lambda q: q[0] == "outline" and q[5] is None, self.ops                                     # noqa: E731
        stripes, self.ops = [q for q in ops if paint(q)], [q for q in ops if not paint(q)]
        full, o, names = super().cells()
        self.ops = ops
        if stripes:
            X, Y, Z = np.meshgrid(*[(np.arange(n) + .5) * self.h + a for n, a in zip(full.shape, o)], indexing="ij")
            for q in stripes:
                names = names if q[4] in names else [*names, q[4]]
                full[self.inside(q, X, Y, Z, self.h) & (full > 0)] = names.index(q[4])
        return full, o, names

    def holds(self, P):
        return np.zeros(len(P), bool) if self.bent else super().holds(P)


class Line:
    """a smooth line through points (x, y, z, half its width[, half its height]), from the tail to the head; at(0..1) = (place, frame, half width, half height), the frame: x to its side,
    y along the line, z to its back. up = where its back looks: a direction, or a function of how far along"""
    def __init__(self, points, up=(0, 0, 1)):
        q = A(points)
        q = np.c_[q, q[:, 3]] if q.shape[1] == 4 else q
        self.p, self.up = curve(q, 400), up if callable(up) else lambda s: up
        self.long = np.linalg.norm(np.diff(self.p[:, :3], axis=0), axis=1).sum()
        self.mark = [float(np.argmin(np.linalg.norm(self.p[:, :3] - c[:3], axis=1))) / 399 for c in q]                   # where its points lie on it

    def at(self, s):
        q = lambda e: A([np.interp(e, np.linspace(0, 1, 400), c) for c in self.p.T])                            # noqa: E731
        c, y = q(s), unit(q(min(1, s + .01))[:3] - q(max(0, s - .01))[:3])
        up = A(self.up(s))
        z = unit(up - y * (up @ y))
        return c[:3], np.stack([np.cross(y, z), y, z], 1), c[3], c[4]


AHEAD = A([(-1, 0, 0), (0, -1, 0), (0, 0, 1)])                # the frame of a trunk that lies straight, from behind to the front (its x is the creature's right)


def frame(z, y):
    """a frame whose third axis is z and whose second is as near to y as it can be: frame(up, through) for a blade, frame(-down, back) for a fang or a claw"""
    z = unit(z)
    y = unit(A(y) - z * (A(y) @ z))
    return np.stack([np.cross(y, z), y, z], 1)


def fan(root, tips, notch, top, bottom):
    """the outline of a fin: from its root over the tips of its rays, with notches between them (notch = how far they reach from the root, 1 = none)"""
    P, tips = [A(top)], [A(t) for t in tips]
    for i, t in enumerate(tips):
        P.append(t)
        if i < len(tips) - 1:
            P.append(A(root) + ((t + tips[i + 1]) / 2 - root) * notch)
    return A([*P, A(bottom)])


def inner(P, k, root=(0, 0)):
    """the same outline drawn in towards its root, for the heart of a fin"""
    return A(root) + (A(P) - root) * k


class Pet:
    def __init__(self, pid, tones, h=.11):
        self.id, self.h, self.old = pid, h, json.load(open(os.path.join(OLD, pid + ".json"), encoding="utf-8"))
        self.tones = dict(dict(deep=(22, 20, 44), rim=(236, 240, 250), fang=(250, 250, 244), mouth=(120, 24, 62), dark=INK), **tones)
        self.info = {q["name"]: q for q in self.old["parts"]}
        self.hinge = {n: back(q["pivot_roblox"]) for n, q in self.info.items()}
        self.spot = {n: back(q) for n, q in self.old["emit"].items()}
        self.mid = self.hinge["Body"][0]                    # the plane that halves it
        self.cells, self.parts, self.glow, self.count, self.dice = {}, {}, {}, 0, np.random.default_rng(8)
        self.fade = {}                                      # {tone: (other, a, z)}: between the places a and z it runs into the other one

    # ---- colours

    def hue(self, tone):
        name, _, k = tone.partition("*")
        return A(self.tones[name] if name in self.tones else [float(v) for v in name.split(",")]) * float(k or 1)

    def plain(self, tone, V, N):
        c = np.tile(self.hue(tone), (len(V), 1))
        name = tone.partition("*")[0]
        if name in self.fade:
            other, a, z = self.fade[name]
            u = np.clip((V - A(a)) @ (A(z) - a) / ((A(z) - a) @ (A(z) - a)), 0, 1)[:, None]
            c = c * (1 - u) + self.hue(other + tone[len(name):]) * u
        return c * (.72 + .28 * side_tone(N) if tone == "fang" else side_tone(N))

    def run(self, o, R):
        """the colouring of a free block: a little darker behind and below, lighter in front and on top"""
        def tint(tone, V, N):
            v = (V - o) @ R
            lo, hi = v.min(0), v.max(0)
            u = (v - lo) / np.maximum(hi - lo, 1e-6)
            return self.plain(tone, V, N) * (.86 + .12 * u[:, 2:3] + .10 * (1 - u[:, 1:2]))
        return tint

    # ---- blocks

    def nudge(self):
        """every block stands a hair beside the grid, each its own way: no two faces in one plane"""
        self.count += 1
        return ((self.count * A(.6180, .7549, .5698)) % 1 - .5) * .020

    def block(self, part, o, R=None, h=None, tint=None, k=1.0):
        R = np.eye(3) if R is None else R
        b = Plate(A(o) + self.nudge(), R, h or self.h, False, k)
        b.tint, b.part = tint or self.run(b.o, R), part
        self.cells.setdefault(part, []).append(b)
        return b

    def light(self, part, colour, o, R=None, h=None, k=1.0):
        """a block that glows; its part has one colour"""
        assert (part.endswith("Glow") or self.info[part]["kind"] == "glow") and self.glow.setdefault(part, tuple(colour)) == tuple(colour), part + " glows in two colours"
        return self.block(part, o, R, h, lambda t, V, N: np.tile(A(colour), (len(V), 1)), k)

    def cuboid(self, part, o, R, a, z, tone, colour=None):
        """a plain box between two corners of a frame: 12 triangles. colour = it glows"""
        a, z, o = np.minimum(a, z), np.maximum(a, z), A(o) + self.nudge()
        V = np.concatenate([np.stack([np.where(np.arange(3) == ax, [z, a][sg], np.where(np.arange(3) == (ax + 1 + sg) % 3, [a, z][u], [a, z][v])) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]) for ax in range(3) for sg in (0, 1)])
        V = V @ R.T + o
        N = np.repeat(unit(np.cross(V[1::4] - V[::4], V[2::4] - V[::4])), 4, 0)
        if colour:
            self.glow[part] = tuple(colour)
        self.parts.setdefault(part, []).append(dict(V=V, F=np.arange(24).reshape(-1, 4), C=np.clip(self.plain(tone, V, N), 0, 255), U=np.zeros((24, 2)), smooth=False))

    def speck(self, part, at=None):
        """a part that the new form does without: a crumb keeps its name and effect places for the game. at = a place inside of the body, if its hinge does not lie there"""
        o, C = self.hinge[part] if at is None else A(at), np.full((4, 3), 60.0)
        self.parts[part] = [dict(V=o + A([(0, 0, 0), (.02, 0, 0), (0, .02, 0), (0, 0, .02)]), F=[(0, 2, 1), (0, 1, 3), (0, 3, 2), (1, 2, 3)], C=C, U=np.zeros((4, 2)), smooth=False)]

    # ---- plates

    def section(self, stations):
        """the squares across a row of plates: so large that it is about seven of them thick, then its corners have two or three calm steps"""
        return float(np.clip(np.mean([min(q[2], np.mean(q[3])) for q in stations]) / 7, .8 * self.h, 2 * self.h))

    def ring(self, part, a, z, tone, band=(), edge="rim", core="deep", rc=.5, h=None, dull=.70, shine=.30, gap=1, flecks=0, by=()):
        """one plate between two places (o, R, half width, half height) of a line, a = behind, z = in front: a dark core that shows in the groove behind it, a shell one step proud of it, dark at
        its back end and lighter to its front, with a thin pale edge there. half height may be (below, above). rc = how round its corners are, gap = how
        many squares wide the groove is (0: none, for horns). core = a tone, or (part, colour): then light shines out of the groove. by = ((how far along 0..1, half width, half height), ...): the
        outline may swell on the way. flecks = so many lighter squares on it.
        band = broad stepped bands, each dict(on="below" | "above" | "sides", wide=.6, tone=, [at=0], [long=1], [border=], [glow=(part, colour)], [ends=1]): wide and at (its middle) in shares of
        that side, long = its share of the plate's length, "sides" with only=(1,) = the side of the frame's x alone; painted on the shell, or a block that glows.
        -> the shell (for more .paint, .box, cuts)"""
        (o0, R0, w0, t0), (o1, R1, w1, t1), band = a, z, [band] if isinstance(band, dict) else band
        h, sides = h or self.section([a, z]), lambda w, t: (w, *(t if np.ndim(t) else (t, t)))                  # noqa: E731
        n = max(3, round(np.linalg.norm(o1 - o0) / self.h))                                                     # along the line it has the fine squares of the pet, across it larger ones
        snap = lambda v: max(h, round(v / h) * h)                                                               # noqa: E731
        (w0, b0, t0), (w1, b1, t1) = [[snap(v) for v in sides(w, t)] for w, t in ((w0, t0), (w1, t1))]
        R, half, k = unit(R0.T + R1.T).T, n * h / 2, rc * min(w0, w1, (b0 + t0) / 2, (b1 + t1) / 2)

        def lay(V):
            u = V[:, 1:2] / (n * h) + .5
            p, q = (o + V[:, :1] * T[:, 0] + V[:, 2:3] * T[:, 2] for o, T in ((o0, R0), (o1, R1)))
            return p * (1 - u) + q * u

        def tint(name, V, N):
            c = self.plain(name, lay(V @ R), N)
            if name in (tone, tone + "*1.22", *[b["tone"] for b in band]) and dull < 1:
                u = np.clip((V @ R)[:, 1:2] / (n * h) + .5, 0, 1)
                c = c * (dull + (1 - dull) * u) * (1 + shine * u ** 3)
            return c

        def bent(name, colour=None, fine=1):
            b = self.block(name, (0, 0, 0), R, h / fine, tint) if not colour else self.light(name, colour, (0, 0, 0), R, h / fine)
            off = self.nudge()
            b.o, b.bent = np.zeros(3), lambda V: lay(V) + off
            return b
        if core and gap:                                    # it reaches into both neighbours, or one could look through between them
            c = bent(part) if isinstance(core, str) else bent(*core)
            x, lo, hi = (max(min(v, snap(v + (z_ - v) * 2.5 / n)) - h, .6 * h) for v, z_ in ((w0, w1), (b0, b1), (t0, t1)))
            c.slab([(-half - h, x, -lo, hi), (-half + 2 * h, x, -lo, hi)], max(k - h * .5, .01), core if isinstance(core, str) else tone)
        swell = [(-half + 2 * half * u, w, -low, high) for u, w, low, high in ((u, *sides(w, t)) for u, w, t in by)]
        b = bent(part).slab([(-half + gap * h, w0, -b0, t0), *swell, (half, w1, -b1, t1)], k, tone)
        if edge:                                            # only its rim is pale: its front face is dark
            b.paint((-9, 9), (half - h, half + h), (-9, 9), edge)
            if min(w1, b1 + t1) > 2.5 * h:
                b.slab([(half - h, w1 - h, h - b1, t1 - h), (half, w1 - h, h - b1, t1 - h)], max(k - h * .5, .01), tone + "*.62")
        for i in range(flecks if min(w0, w1) > 3 * h and n > 5 else 0):                                         # a few lighter squares: calm faces are not empty
            x, y, u = self.dice.integers((0, 1, -3), (4, n - 3, 4))
            e, x = 1 - 2 * (i % 2), x * h
            y, long = -half + (y + 1) * h, self.dice.integers(2, 4) * h
            if i % 3 < 2:
                b.paint(sorted((e * (min(w0, w1) - k - h), e * 99)), (y, y + long), (u * h, (u + self.dice.integers(1, 3)) * h), tone + "*1.22")
            b.paint(sorted((e * x, e * (x + 2 * h))), (y, y + long), (min(t0, t1) - k, 99), tone + "*1.22")
        for q in band:
            self.band(b, bent, q, h, n, gap, k, (w0, w1), (b0, b1), (t0, t1))
        return b

    def band(self, b, bent, q, h, n, gap, k, w, low, high):
        """one stepped band of ring(): on the shell b, or (glow) as a block of its own that bent() makes. w, low, high = (behind, in front) of its half width, its depth and its height"""
        side, half = q["on"] == "sides", n * h / 2
        wide = (sum(low) + sum(high)) / 4 if side else sum(w) / 2
        m = round(q.get("at", 0) * wide / h) * h + ((sum(high) - sum(low)) / 4 if side else 0)                  # its middle, half its width and the step at its ends, all in whole squares
        x = max(h, round(q.get("wide", .6) * wide / h) * h)
        s, r = min(q.get("ends", 1) * h, x - h), q.get("long", 1) * half
        ends = (-half, half) if not gap else (h - r, r - h) if q.get("long") else (-half + 2 * h, half - 2 * h) if n > 4 else (-half + h, half - h)         # without grooves the bands of a row run on into each other
        y0, y1 = (round(v / h - n / 2) * h + half for v in ends)
        bars = [(-x + s, x - s, y0, y1)]
        if s and y1 - y0 > 2.5 * h:
            bars += [(x - s, x, y0 + h, y1 - h), (-x, -x + s, y0 + h, y1 - h)]
        glow = bent(*q["glow"], 2) if q.get("glow") else None
        for grow, tone in ((h, q.get("border") or q["tone"] + "*.5"), (0, q["tone"])):                          # first its border, one square larger
            for x0, x1, y0, y1 in bars:
                u, y = (m + x0 - grow, m + x1 + grow), (y0 - grow, min(y1 + grow, half - h * gap))
                for e in q.get("only", (1, -1)) if side else (-1,) if q["on"] == "below" else (1,):
                    f = w if side else low if e < 0 else high
                    put = lambda d0, d1, y: (sorted((e * d0, e * d1)), y, u) if side else (u, y, sorted((e * d0, e * d1)))                   # noqa: E731, B023
                    if grow or not glow:
                        b.paint(*put(f[0] - k - h, 9, y), tone)
                        continue
                    c = np.arange(round(y[0] / h * 2), round(y[1] / h * 2)) / 2 * h                             # it follows the stairs of the shell: one box for each stretch of one height
                    f = np.round((f[0] + (f[1] - f[0]) * (c + h / 4 + half) / (2 * half)) / h) * h
                    for part in np.split(np.arange(len(c)), np.flatnonzero(np.diff(f)) + 1):
                        glow.box(*put(f[part[0]] - h, f[part[0]] + h / 2, (c[part[0]], c[part[-1]] + h / 2)))

    def rings(self, part, line, s, tone, **how):
        """plates between the places s = (0..1, ...) of a Line; tone and any of ring()'s words may be a function of the number of the plate"""
        return self.row(part, [line.at(u) for u in s], tone, **how)

    def row(self, part, stations, tone, **how):
        """the same between places (o, R, half width, half height) of your own, from behind to the front; tone and all words may be functions of the number of the plate"""
        of, h = lambda v, i: v(i) if callable(v) else v, how.pop("h", None) or self.section(stations)          # noqa: E731
        return [self.ring(part, a, z, of(tone, i), h=h, **{k: of(v, i) for k, v in how.items()}) for i, (a, z) in enumerate(zip(stations, stations[1:]))]

    def limb(self, part, a, b, wa, wb, tone, n=2, side=(1, 0, 0), ball=True, **how):
        """a limb from its joint a to b, half as wide as wa and wb there (a number, or (half width, half depth)): n plates, and a dark ball in the joint, so that nothing gapes when it turns"""
        R, q = along(a, b, side), [np.array(np.broadcast_to(w, 2), float) for w in (wa, wb)]
        st = [(A(a) * (1 - u) + A(b) * u, R, *(q[0] * (1 - u) + q[1] * u)) for u in np.linspace(0, 1, n + 1)]
        if ball:
            self.joint(part, a, min(q[0]) * 1.02, R)
        return self.row(part, st, tone, **{"gap": lambda i: int(i > 0), **how})

    def joint(self, part, o, r, R=None, tone="deep", long=1.0):
        """a dark ball of blocks; long = its length along the limb: a short one does not poke out of a line that bends"""
        h = r / 5
        self.block(part, o, R, h).slab([(-r * long, r * .6, -r * .6, r * .6), (-r * .6 * long, r, -r, r), (r * .6 * long, r, -r, r), (r * long, r * .6, -r * .6, r * .6)], r * .5, tone)

    def shell(self, part, stations, side, tone, thick=1, low=0.0, gap=.0, **how):
        """a wing case: plates over half of a body, hollow, open to the middle and below. stations = [(o, R, half width, half height), ...] of the whole body from behind to the front, side = 1 (its left) or -1"""
        h, side = self.section(stations), side * np.sign(stations[0][1][0, 0])
        if isinstance(how.get("band"), dict):               # on this half only
            how["band"] = {**how["band"], "only": (side,), "at": how["band"].get("at", 0) * (side if how["band"]["on"] == "above" else 1)}
        for b, a, z in zip(self.row(part, stations, tone, core=None, **how), stations, stations[1:]):
            w, t = (min(a[j], z[j]) if not np.ndim(a[j]) else min(a[j][1], z[j][1]) for j in (2, 3))
            q = how.get("rc", .5)
            b.box(sorted((side * gap, -side * 99)), (-99, 99), (-99, 99), 0, cut=True).box((-99, 99), (-99, 99), (-99, low), 0, cut=True)
            b.slab([(-99, w - thick * h, -t, t - thick * h), (99, w - thick * h, -t, t - thick * h)], max(.01, q * min(w, t) - thick * h * .5), "cut", True)

    # ---- fins, horns, teeth

    def blade(self, part, rows, o, R, cell, tones=("rim", "armour"), vein=None, thick=(1, 2)):
        """a flat blade: rows = ((half width in cells, cells high), ...) from foot to tip. A thin pale outline, a thicker dark heart a step inside; vein = (part, colour, from, to in cells) of light.
        R = (across, through it, from foot to tip)"""
        b, z = self.block(part, o, R, cell), 0
        for x, n in rows:
            b.box((-x * cell, x * cell), (-thick[0] * cell, thick[0] * cell), (z * cell, (z + n) * cell), 0, tones[0])
            if x > 1:
                b.box(((1 - x) * cell, (x - 1) * cell), (-thick[1] * cell, thick[1] * cell), (z * cell, (z + n - (x == 2)) * cell), 0, tones[1])
            z += n
        if vein:
            self.light(vein[0], vein[1], o, R, cell / 2).box((-cell / 2, cell / 2), (-(thick[1] + .5) * cell, (thick[1] + .5) * cell), (vein[2] * cell, vein[3] * cell))
        return b

    def fin(self, part, o, R, outline, heart, stripes=(), rim="rim", tone="armour", thick=(1, 2), h=None, ribs=()):
        """a fin: a thin sheet with a stair as its outline in the tone of the rim, a dark heart on it a step inside, broad stripes. R = (through it, outwards, up), outlines = [(outwards, up), ...].
        stripes = (from, to, half width there, half width here, tone or (part, colour) of a light); ribs = the same without a light, one step higher"""
        h, P = h or self.h, A(outline)
        self.block(part, A(o) + R @ A(0, -.17, -.23) * h, R, h).outline((-thick[0] * h, thick[0] * h), P, rim)
        far = np.abs(P).max()

        def tint(name, V, N):                               # deep at the root, clearer outside
            v = np.linalg.norm((V - o) @ R[:, 1:], axis=1, keepdims=True) / far
            return self.plain(name, V, N) * (.72 + .45 * v)
        b = self.block(part, o, R, h, tint).outline((-thick[1] * h, thick[1] * h), heart, tone)

        def bar(a, z, w0, w1, m=0.0):
            d = unit(A(z) - a)
            n = A(-d[1], d[0])
            return [A(a) - d * m + n * (w0 + m), A(z) + d * m + n * (w1 + m), A(z) + d * m - n * (w1 + m), A(a) - d * m - n * (w0 + m)]
        for a, z, w0, w1, name in ribs:
            b.outline((-(thick[1] + 1) * h, (thick[1] + 1) * h), bar(a, z, w0, w1), name)
        for a, z, w0, w1, name in stripes:
            lit = not isinstance(name, str)
            b.stripe((-9, 9), bar(a, z, w0, w1, h * 1.05), tone + "*.42")
            if not lit:
                b.stripe((-9, 9), bar(a, z, w0, w1), name)
                continue
            for e in (1, -1):
                q = self.light(name[0], name[1], o + R @ A(e * (thick[1] - .5), .07, .09) * h, R, h)
                q.outline((0, h) if e > 0 else (-h, 0), bar(a, z, w0, w1))
        return b

    def horn(self, part, line, n, tones, tip=.5, bend=0, **how):
        """a horn along a Line from its foot to its tip, one mass in n steps without grooves: tones = the colours it runs through, or a function of the number of the step (few broad bands); tip = how long its blunt point is, bend = how far that turns on (degrees)"""
        s, stops = np.linspace(0, 1, n + 1), None if callable(tones) else A([self.hue(t) for t in tones])
        how.setdefault("h", self.section([line.at(u) for u in s]))
        for i in range(n):
            c = tones(i) if callable(tones) else ",".join("%d" % np.interp(i / n, np.linspace(0, 1, len(stops)), q) for q in stops.T)
            a, z = line.at(s[i]), line.at(s[i + 1])
            self.ring(part, a, (*z[:2], *(.5 * np.array((a[2] + z[2], a[3] + z[3])))), c, **{**dict(gap=0, edge=c + "*1.3", rc=.35, dull=.86, shine=.1), **{k: v(i) if callable(v) else v for k, v in how.items()}})
        o, R, w, t = line.at(1)
        self.fang(part, o, np.stack([R[:, 0], R[:, 2], -R[:, 1]], 1), tip, (2 * w, 2 * t), lean=0, bend=bend, tones=(tones(n) if callable(tones) else tones[-1],), steps=((.40, .92), (.34, .66), (.26, .40)))

    def fang(self, part, o, R, high, wide, up=False, lean=14, bend=12, tones=("fang",) * 4, steps=((.34, 1), (.28, .82), (.22, .62), (.16, .40))):
        """a tooth or a claw: blunt boxes, each narrower and bent further back. R = (to its side, back, up), it hangs down, or stands up. wide = its width, or (across, front to back)"""
        o, wide, e = A(o), np.broadcast_to(wide, 2) / 2, 1 if up else -1
        for i, (t, k) in enumerate(steps):
            T, x, y = R @ turn(x=(lean - bend * i) * e), *(wide * k)
            self.cuboid(part, o, T, A(-x, -y, -.10 * high * e), A(x, y, high * t * e), tones[min(i, len(tones) - 1)])
            o = o + T @ A(0, 0, high * t * e)

    # ---- the eye

    def eye(self, head, at, look, wide, colour=(255, 214, 40), up=(0, 0, 1), rows=FIERCE, tones=("face", "brow", "face*1.25"), slant=21, brow=2.4, beam=3, part="Head", face="HeadFace", lid=None, proud=1, deep=2):
        """a real socket with the drawn eye of the game on its floor, its lid, and a brow like a beam over it, low at the nose. head = the blocks that it is cut into, at = its middle on the skin of the creature's
        left side, look = where it looks; it makes the right one too. wide = the width of the drawing; tones = (the frame, the brow, the lower lid); in pixels of the drawing (a 14th of its width): brow = how high the
        brow lies over its middle, beam = how high it is, proud = how far the frame stands out, deep = how far the eye lies in it"""
        px, W, H = wide / len(rows[0]), len(rows[0]) / 2, len(rows) / 2
        for s in (1, -1):
            o, n = A(at) - (self.mid, 0, 0), unit(look)
            o, n, u = A(o[0] * s + self.mid, *o[1:]), n * (s, 1, 1), A(up) * (s, 1, 1)
            x = unit(np.cross(u, n)) * s                    # from the nose to the temple
            E = np.stack([x * s, -n, np.cross(x * s, -n)], 1)
            q = lambda a, z: sorted((a * s * px, z * s * px))                                                   # noqa: E731, B023
            for b in head if isinstance(head, list) else [head]:
                b.hole(o, E, q(-W - 1, W + 1), (-99, (deep + 1) * px), (-(H + 1) * px, (H + 1) * px))
                b.hole(o, E, q(-W - 2, W + 3), (-99, 0), (-(H + 3) * px, (H + 2) * px))                          # and nothing of the head stands before the frame
            f = self.block(part, o, E, px)                  # its frame: a floor in the dark, a bar at the nose and at the temple, the lower lid pale
            f.box(q(-W - 2, W + 3), (-proud * px, (deep + 3) * px), (-(H + 3) * px, (H + 2) * px), 0, tones[0])
            f.paint(q(-W - 2, W + 3), (-9, 9), (-(H + 3) * px, -(H + 1) * px), tones[2])
            f.box(q(-W, W), (-9, deep * px), (-H * px, H * px), 0, cut=True).paint(q(-W - .5, W + .5), ((deep - .5) * px, 9), (-H * px, H * px), "dark")
            r = self.block(part, o + E @ A(0, 0, brow * px), E @ turn(y=-slant * s), px)
            r.box(q(-W - 3, W + 3), (-(proud + 3) * px, (deep + 2) * px), (0, beam * px), 0, tones[1]).box(q(-W, W + 5), (-(proud + 2) * px, (deep + 2) * px), (beam * px, (beam + 2) * px), 0, tones[1] + "*1.15")
            r.paint(q(-W - 4, W + 5), (-9, 9), (0, px), tones[1] + "*.6")
            tag = "LR"[s < 0]
            for name, got in eye(o - n * deep * px + n * .022, n, s, colour, self.hue(lid or tones[0]), wide, rows, up=u).items():
                if not name.startswith("Lid"):
                    self.parts.setdefault(face if name == "Head" else name, []).extend(got)
            y, x = deep * px - .075, W * px * .99           # the lid fills the whole socket, a dark line at its lower edge
            self.cuboid("Lid" + tag, o, E, (-x, y, -H * px * .99), (x, y + .02, H * px * .99), lid or tones[0] + "*.9")
            self.cuboid("Lid" + tag, o, E, (-x, y - .03, -H * px * .99), (x, y + .01, -(H - .8) * px), "dark")
            self.glow["Eye%sGlow" % tag] = tuple(colour)

    # ---- the file

    def save(self, spots=None):
        """spots = effect places that moved with their part"""
        got = {n: pieces(b, self.plain) for n, b in self.cells.items()}
        for n, q in self.parts.items():
            got[n] = got.get(n, []) + q
        for n, c in self.glow.items():
            for q in got.get(n, ()):
                q["C"][:] = A(c)
        extra, gone = set(got) - set(self.info), set(self.info) - set(got)
        assert not extra and not gone, "%s: parts that the pet of today has not: %s; still to build: %s" % (self.id, sorted(extra), sorted(gone))
        k, spot = self.old["scale_from_design"], {**self.spot, **(spots or {})}
        for _ in range(20):                                 # pieces that still share a plane by chance are pushed a hair aside, each time another way
            flicker = self.flicker(got)
            if not flicker:
                break
            for pair, _s in flicker:
                part, i = pair.split(" - ")[1].split("/")
                got[part][int(i)]["V"] = A(got[part][int(i)]["V"]) + self.nudge()
        for q in {id(q): q for v in got.values() for q in v}.values():
            q["V"] = A(q["V"]) / k
        got = dict(sorted(got.items(), key=lambda q: q[0].endswith("Glow")))                                    # a light takes its place from the part that comes before it
        carved = {q["name"]: q for q in json.load(open(os.path.join(_finish.CARVED, self.id + ".json"), encoding="utf-8"))["parts"]}     # _finish starts from the first form of the pet: what is otherwise today (its hinges, what hangs on what) is told to it
        told, ours = ("parent", "kind", "motion"), {n: q for n, q in self.info.items() if q["kind"] in ("part", "glow") and not n.startswith("Eye")}
        new = {n: {**{w: q.get(w) for w in told}, "pivot": self.hinge[n] / k} for n, q in ours.items() if n not in carved or any(q.get(w) != carved[n].get(w) for w in told)}
        moved = {n: self.hinge[n] / k for n, q in ours.items() if n not in new and np.abs(A(q["pivot_roblox"]) - carved[n]["pivot_roblox"]).max() > .02}
        d = _finish.save(self.id, got, np.zeros(3), OUT, True, {n: q["parent"] for n, q in self.info.items()}, new or None, places=(moved, {n: v / k for n, v in spot.items()}, 1))
        d.update(game_height=self.old["game_height"], seat_y=self.old["seat_y"])
        for q in d["parts"]:
            if q["name"] in self.glow:
                q["glow_color"] = [int(v) for v in self.glow[q["name"]]]
        json.dump(d, open(os.path.join(OUT, self.id + ".json"), "w"), indent=1)
        print("   today: %d triangles, height %.2f length %.2f width %.2f" % tuple(self.old[n] for n in ("tris", "height", "length", "width")))
        print("  ", " ".join("%s %d" % (q["name"], q["tris"]) for q in sorted(d["parts"], key=lambda q: -q["tris"])[:12]))
        for n, s in flicker:
            print("   IN ONE PLANE %s %.3f" % (n, s))
        if abs(d["height"] / self.old["height"] - 1) > .03:
            print("   HEIGHT: build it %.2f high" % self.old["height"])
        return d

    def flicker(self, got):
        """faces of two pieces, also of one part, that lie in one plane and cover each other"""
        def solid(*_):
            for n, v in got.items():
                for i, q in enumerate(v):
                    if not n.startswith(("Lid", "Eye")):
                        F = np.array([(f[0], f[j], f[j + 1]) for f in q["F"] for j in range(1, len(f) - 1)])
                        yield "%s/%d" % (n, i), A(q["V"]), F
        was, hybrid_check.solid = hybrid_check.solid, solid
        try:
            r = hybrid_check.flicker(None, None, self.old["game_height"] / self.old["height"])
        finally:
            hybrid_check.solid = was
        return sorted(((" - ".join(n), s) for n, s in r.items() if s > .01), key=lambda q: -q[1])
