"""_stone: what the Sun Scarab and the Radiant Llama share: a kit over the blocks of beasts_voxel/_voxel.py for bodies of large armour plates.
    Kit(id, tones)      collects blocks and pieces for each part, its lights and its joints; save() writes assets/models/BeastsBoss/<id>.glb, .json
    armour(...)         one plate between four corners of a curved body: a dark bed, a shell one step proud, dark behind and light at its front, a thin pale edge, a groove round it that may burn
    limb(...)           a turned box along a line, tapering in steps       sheet(...)  a thick stepped sheet (wing, ray)       ray(...)  a blade that narrows in steps
Units are studs of the game. x = its left, -y = its front, z = up."""
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.join(os.path.dirname(HERE), "beasts_voxel")]
import _finish  # noqa: E402
from AuroraWyrm import Ice, cuboid  # noqa: E402
from _voxel import A, along, curve, pieces, side_tone, turn, unit  # noqa: E402, F401

H = .3                                                      # its square


class Stone(Ice):
    """remembers its cells: every other block of its part asks for them; carve(full, X, Y, Z) may take some away"""
    kept = carve = None

    def cells(self):
        if self.kept is None or self.kept[0] != len(self.ops):
            full, o, names = super().cells()
            if self.carve:
                self.carve(full, *np.meshgrid(*[(np.arange(n) + .5) * self.h + a for n, a in zip(full.shape, o)], indexing="ij"))
            self.kept = len(self.ops), (full, o, names)
        return self.kept[1]


class Kit:
    def __init__(self, pid, tones, out=None):
        self.pid, self.tones = pid, {"coat": tones["stone"], **tones}
        self.cells, self.parts, self.glow, self.pivot, self.fresh = {}, {}, {}, {}, {}
        self.rng = np.random.default_rng(5)
        self.out = out or next((a[4:] for a in sys.argv if a.startswith("out=")), os.path.join(_finish.ROOT, "assets", "models", "BeastsBoss"))

    def plain(self, tone, V, N):
        return np.tile(A(self.tones[tone] if isinstance(tone, str) else tone), (len(V), 1)) * side_tone(N)

    def block(self, part, o=(0, 0, 0), R=None, h=H, tint=None, k=1.0):
        b = Stone(o, R, h, False, k)
        b.tint = tint
        self.cells.setdefault(part, []).append(b)
        return b

    def light(self, part, colour, o=(0, 0, 0), R=None, h=H, k=1.0):
        """a block that glows; a part has one colour"""
        self.glow[part] = tuple(int(v) for v in colour)
        b = self.block(part, o, R, h, lambda t, V, N: np.tile(A(colour), (len(V), 1)), k)
        b.ledge = False                                     # no shade on it: fewer faces
        return b

    def add(self, part, pieces_, colour=None):
        self.parts.setdefault(part, []).extend(pieces_)
        if colour is not None:
            self.glow[part] = tuple(int(v) for v in colour)

    def box(self, part, o, R, a, z, tone, colour=None):
        """a plain box between two corners in a frame"""
        p = cuboid(A(o), R, a, z)
        N = np.repeat(unit(np.cross(p["V"][1::4] - p["V"][::4], p["V"][2::4] - p["V"][::4])), 4, 0)
        p["C"] = np.clip(self.plain(tone, p["V"], N), 0, 255) if colour is None else np.tile(A(colour), (24, 1))
        self.add(part, [p], colour)

    # -------------------------------------------------------------------------------- the plates

    def armour(self, part, P, N, thick=.6, tones=("stone", "deep", "rim", "clear"), light=None, groove=.16, depth=.45, edge=("front",), bits=2, shape=None, h=H, fade=(.52, 1.12), near=None):
        """P = its corners (back right, back left ... as [[x0y0, x1y0], [x0y1, x1y1]] with y1 = its front), N = the ways out there. light = (part, colour): the groove round it burns.
        edge = which sides have the pale edge; shape(block, X, Y) cuts or adds; near = (colour, share) of the light that falls on its bed"""
        P, N = A(P), A(N)
        X, Y = (max(4, round(np.linalg.norm(d, axis=-1).mean() / h)) * h for d in (P[:, 1] - P[:, 0], P[1] - P[0]))
        mid = lambda M, u, v: (M[0, 0] * (1 - u) + M[0, 1] * u) * (1 - v) + (M[1, 0] * (1 - u) + M[1, 1] * u) * v         # noqa: E731
        ex = unit(P[:, 1].mean(0) - P[:, 0].mean(0))
        ez = unit(N.mean((0, 1)) - ex * (N.mean((0, 1)) @ ex))
        R = np.stack([ex, np.cross(ez, ex), ez], 1)
        turned = np.dot(R[:, 1], P[1].mean(0) - P[0].mean(0)) < 0                                               # its frame must be a right-handed one
        if turned:
            R = R * (-1, -1, 1)
            P, N = P[:, ::-1], N[:, ::-1]

        def lay(V, s=0.0):
            """the groove is taken off at its sides, so that it is as wide everywhere"""
            fx, fy = (groove - s) / X, (groove - s) / Y
            u, v = fx + V[:, :1] / X * (1 - 2 * fx), fy + V[:, 1:2] / Y * (1 - 2 * fy)
            return mid(P[..., None, :], u, v) + mid(N[..., None, :], u, v) * (V[:, 2:3])

        def tint(tone, v, n):
            c = self.plain(tone, v, n)
            y = np.clip(v[:, 1:2] / Y, 0, 1)
            if tone in tones[:1] + tones[3:]:
                c = c * (fade[0] + (fade[1] - fade[0]) * y ** 1.4)
            if near and tone == tones[1]:                   # its bed lies nearest to the fire
                c = c * (1 - near[1]) + A(near[0]) * near[1]
            return c
        b = self.block(part, h=h, tint=tint)
        b.bent = lay, R
        t = round(thick / h) * h
        b.box((0, X), (0, Y), (-max(h, round(depth / h) * h), 0), 0, tones[1])
        b.box((h, X - h), (h, Y - h), (0, t), 0, tones[0])
        for x in (0, X):                                    # its corners go in by a step
            for y in (0, Y):
                b.box((x - 2 * h, x + 2 * h), (y - h * 1.5, y + h * 1.5), (0, 9), 0, cut=True)
                b.box((x - h * 1.5, x + h * 1.5), (y - 2 * h, y + 2 * h), (0, 9), 0, cut=True)
        for e in edge:
            lo, hi = {"front": ((-9, 99), (Y - 2 * h, 99)), "back": ((-9, 99), (-9, 2 * h)), "x0": ((-9, 2 * h), (-9, 99)), "x1": ((X - 2 * h, 99), (-9, 99))}[{"x0": "x1", "x1": "x0"}.get(e, e) if turned else e]
            b.paint(lo, hi, (t - h, 9), tones[2])
        for _ in range(bits):                               # clear places, a few squares large
            w, d = self.rng.integers(2, 5) * h, self.rng.integers(1, 3) * h
            if X > w + 5 * h and Y > d + 6 * h:
                x, y = 2 * h + self.rng.integers(0, int((X - w - 4 * h) / h)) * h, 2 * h + self.rng.integers(0, int((Y - d - 5 * h) / h)) * h
                b.paint((x, x + w), (y, y + d), (t - h, 9), tones[3])
        if shape:
            shape(b, X, Y, t)
        q = lay(A([(0, 0, 0), (X, 0, 0), (X, Y, 0), (0, Y, 0)]), groove) - ez * (depth * .55)                       # the floor of the groove
        floor = dict(V=q, F=np.arange(4)[None], C=np.tile(A(light[1] if light else self.tones[tones[1]]), (4, 1)), U=np.zeros((4, 2)), smooth=False)
        if np.cross(q[1] - q[0], q[2] - q[0]) @ ez < 0:
            floor["F"] = floor["F"][:, ::-1]
        self.add(light[0] if light else part, [floor], light[1] if light else None)
        return b

    def limb(self, part, a, z, rows, side=(1, 0, 0), h=H, tint=None, rc=.3, tone="stone"):
        """a turned box from a to z; rows = (share of the way, half width, half height below, above); it narrows in steps"""
        L = np.linalg.norm(A(z) - a)
        b = self.block(part, a, along(a, z, side), h, tint)
        rows = [(q[0] * L, q[1], -q[2], q[3]) for q in rows]
        for p, q in zip(rows, rows[1:]):
            b.slab([p, (q[0], *p[1:])], rc, tone)
        b.long = L
        return b

    def ray(self, part, o, R, rows, h, tones, core=2, glow=None, vein=None):
        """a blade that narrows in steps, x = across, y = through, z = to its tip; rows = (half width in squares, how many squares high); a thin pale outline, a thick heart; glow = (part, colour) of a vein"""
        b, z = self.block(part, o, R, h), 0
        for w, n in rows:
            b.box((-w * h, w * h), (-h, h), (z * h, (z + n) * h), 0, tones[0])
            if w > 1:
                b.box(((1 - w) * h, (w - 1) * h), (-core * h, core * h), (z * h, (z + n - (w == 2)) * h), 0, tones[1])
            z += n
        if glow:
            a, e, w = vein
            self.box(glow[0], o, R, (-w * h, -(core + .4) * h, a * h), (w * h, (core + .4) * h, e * h), None, glow[1])
        return b

    def sheet(self, part, o, R, outline, heart, stripes=(), arms=(), thick=1, h=H, tones=("rim", "stone", "aura"), shade=(.7, 1.3)):
        """a thick stepped sheet: a pale stair as its outline, a dark heart a step inside of it, stripes of light in a painted border on both sides. R = (through it, outwards, up)"""
        P = A(outline)

        def tint(tone, V, N):
            v = np.linalg.norm((V - o) @ R[:, 1:], axis=1, keepdims=True) / np.abs(P).max()
            return self.plain(tone, V, N) * (shade[0] + (shade[1] - shade[0]) * v if tone == tones[1] else 1)
        self.block(part, A(o) + R @ A(0, -.11, -.13) * h, R, h).outline((-h, h), P, tones[0])
        t = (thick + 1) * h
        b = self.block(part, o, R, h, tint).outline((-t, t), heart, tones[1])
        for a, z, w0, w1, tone, more in arms:
            n = unit(A(z) - a)
            n = A(-n[1], n[0])
            b.outline((-t - more * h, t + more * h), [A(a) + n * w0, A(z) + n * w1, A(z) - n * w1, A(a) - n * w0], tone)
        for name, colour, lines in stripes:
            for a, z, w0, w1 in lines:
                d = unit(A(z) - a)
                n, m = A(-d[1], d[0]), h * 1.1
                b.ops.append(("outline", ([-9, 9], A([A(a) - d * m + n * (w0 + m), A(z) + d * m + n * (w1 + m), A(z) + d * m - n * (w1 + m), A(a) - d * m - n * (w0 + m)])), 0, 2.0, tones[2], None))
            for e in (1, -1):
                q = self.light(name, colour, A(o) + R @ A(e * (t / h - .5), .07, .09) * h, R, h)
                for a, z, w0, w1 in lines:
                    d = unit(A(z) - a)
                    n = A(-d[1], d[0])
                    q.outline((0, h) if e > 0 else (-h, 0), [A(a) + n * w0, A(z) + n * w1, A(z) - n * w1, A(a) - n * w0])
        return b

    # -------------------------------------------------------------------------------- the file

    def build(self):
        got = {n: pieces(b, self.plain) for n, b in self.cells.items()}
        for n, p in self.parts.items():
            got[n] = got.get(n, []) + p
        for n, c in self.glow.items():
            for p in got.get(n, ()):
                p["C"][:] = A(c)
        return dict(sorted(got.items(), key=lambda q: q[0].endswith("Glow")))

    def save(self, studs, spots, inside, middle=0.0):
        """studs = how high it stands in the game; spots = its effect places; inside = a place in its body for what this one has no more; middle = the y of the middle of its feet"""
        got = self.build()
        twin = json.load(open(os.path.join(_finish.CARVED, self.pid + ".json"), encoding="utf-8"))
        info = {p["name"]: p for p in twin["parts"]}
        speck = lambda o: dict(V=A(o) + A([(0, 0, 0), (.02, 0, 0), (0, .02, 0), (0, 0, .02)]), F=[(0, 2, 1), (0, 1, 3), (0, 3, 2), (1, 2, 3)], C=np.full((4, 3), 60.0), U=np.zeros((4, 2)), smooth=False)  # noqa: E731
        gone = [n for n in info if not got.get(n)]
        for n in gone:
            got[n] = [speck(inside)]
        joint = {}
        for n in info:
            q = n
            while q not in self.pivot and q in info:
                q = info[q]["parent"]
            joint[n] = self.pivot[q] if q in self.pivot else A(inside)
        for t in "LR":
            joint["Eye" + t] = joint["Eye" + t + "Glow"] = np.concatenate([p["V"] for p in got["Eye" + t + "Glow"]]).mean(0)
        new = {}
        for n in got:
            if n not in info and n[:3] != "Eye":
                p = dict(self.fresh.get(n) or dict(parent=re.sub("(High|Mid|Maw)?Glow$", "", n), kind="glow", motion="glow"))
                q = p["parent"] if n not in self.pivot else n
                new[n] = dict(p, pivot=self.pivot[q])
        every = np.concatenate([p["V"] for q in got.values() for p in q])
        lo, hi = every.min(0), every.max(0)
        assert abs(lo[2]) < .02, "its lowest place is %.3f, not the ground" % lo[2]
        k = twin["height"] / hi[2] / twin["scale_from_design"]                                                   # the file is as high as those of the others; how large it is in the game says game_height
        fit = lambda v: (A(v) - (0, middle, 0)) * k                                                             # noqa: E731
        for q in got.values():
            for p in q:
                p["V"] = fit(p["V"])
        for p in new.values():
            p["pivot"] = fit(p["pivot"])
        d = _finish.save(self.pid, got, np.zeros(3), self.out, True, None, new, places=({n: fit(v) for n, v in joint.items()}, {n: fit(v) for n, v in spots.items()}, studs / twin["game_height"]))
        d["game_height"] = studs
        for p in d["parts"]:
            if p["name"] in self.glow:
                p["glow_color"] = list(self.glow[p["name"]])
        json.dump(d, open(os.path.join(self.out, self.pid + ".json"), "w"), indent=1)
        print("only a speck: %s\nin the game %.1f studs high, %.1f wide, %.1f long (drawn %.2f high); most triangles in one part: %s" % (
            " ".join(gone), studs, *((hi - lo)[:2] * studs / hi[2]), hi[2], max((p["tris"], p["name"]) for p in d["parts"])))
        return d
