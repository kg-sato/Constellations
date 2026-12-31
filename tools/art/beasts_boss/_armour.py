"""_armour: what Siren Manatee and Frozen Hydra share, in the way of AuroraWyrm.py: a Boss holds the blocks of its parts; hoop() = a ring of armour between two cuts of a line, wider than deep if one likes;
sheet() = a thick stepped plate or fin; stack() = blocks upon each other along one axis (horns, tusks, spires); save() writes the files as the wyrm does.
x = its left, -y = its front, z = up."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.join(os.path.dirname(HERE), "beasts_voxel")]
import _finish  # noqa: E402
from _voxel import A, curve, pieces, side_tone, turn, unit  # noqa: E402
from AuroraWyrm import Ice, cuboid  # noqa: E402

FOLDER = next((a[4:] for a in sys.argv if a.startswith("out=")), os.path.join(_finish.ROOT, "assets", "models", "BeastsBoss"))


def frame(y, up):
    """a frame whose y runs along y and whose z is as near to `up` as it can be"""
    y = unit(A(y))
    z = unit(A(up) - y * (A(up) @ y))
    return np.stack([np.cross(y, z), y, z], 1)


class Boss:
    def __init__(self, tones, h):
        self.tones, self.h, self.cells, self.parts, self.glow, self.pivot = tones, h, {}, {}, {}, {}

    def plain(self, tone, V, N):
        name = isinstance(tone, str)
        return np.tile(A(self.tones[tone] if name else tone), (len(V), 1)) * (.72 + .28 * side_tone(N) if name and tone == "fang" else side_tone(N))

    def block(self, part, o, R=None, h=None, tint=None, k=1.0):
        b = Ice(o, R, h or self.h, False, k)
        b.tint = tint
        self.cells.setdefault(part, []).append(b)
        return b

    def light(self, part, colour, o, R=None, h=None, k=1.0):
        """a block that glows; a part has one colour"""
        self.glow[part] = tuple(int(v) for v in colour)
        return self.block(part, o, R, h, lambda t, V, N: np.tile(A(colour), (len(V), 1)), k)

    def run(self, tone, light, o, way, a, z, low=.62, high=1.12):
        """a colouring: from dark at a to `light` at z along `way`"""
        o, way = A(o), unit(A(way))

        def tint(t, V, N):
            c = self.plain(t, V, N)
            if t != tone:
                return c
            u = np.clip(((V - o) @ way - a) / (z - a), 0, 1)[:, None]
            return c * (low + (high - low) * u) * (1 - .55 * u ** 2) + self.plain(light, V, N) * .55 * u ** 2
        return tint

    def meshes(self):
        got = {n: pieces(b, self.plain) for n, b in self.cells.items()}
        for n, p in self.parts.items():
            got[n] = got.get(n, []) + p
        for n, c in self.glow.items():
            for p in got.get(n, ()):
                p["C"][:] = A(c)
        return got


class Line:
    """a middle line: rows (x, y, z, half its width, half its depth), and for each row where its belly looks"""
    def __init__(self, rows, belly):
        rows, belly = A(rows), A(belly)
        self.p = curve(np.c_[rows, belly], 40 * (len(rows) - 1) + 1)
        self.long = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.p[:, :3], axis=0), axis=1))]
        self.mark = self.long[[int(np.argmin(np.linalg.norm(self.p[:, :3] - q[:3], axis=1))) for q in rows]]

    def at(self, s):
        """-> its place there, half width, half depth, frame (x to its side, y along the line, z to its back)"""
        g = lambda t: A([np.interp(t, self.long, self.p[:, i]) for i in range(8)])                              # noqa: E731
        q = g(s)
        return q[:3], q[3], q[4], frame(g(s + .4)[:3] - g(s - .4)[:3], -q[5:])


def hoop(w, part, line, s0, s1, light=None, wide=.8, bow=1, band=.5, shell="skin", pale="clear", edge="rim", glow=None, groove=.16, rc=.42, spill=.30, core="deep", patches=0, rng=None, bars=None, h=None):
    """a ring of armour between two places of a line: a dark core, a shell one step proud that grows light towards its front edge, a pale edge beside the belly, on the belly (`wide` of its width) a stepped
    band of light in a painted border. bow = 1: the band stands up in its middle like the line of a shell, -1: it hangs, 0: straight; band = how much of the ring it fills; bars = f(squares to its end, squares to its edge) -> [(x0, x1, y0, y1)] draws
    any other light, a crack for instance. Neighbours meet in the cut"""
    H = h or w.h
    (o0, w0, d0, R0), (o1, w1, d1, R1), (o, rw, rd, R) = line.at(s0), line.at(s1), line.at((s0 + s1) / 2)
    rw, rd, L = max(2, round(rw / H)) * H, max(2, round(rd / H)) * H, (s1 - s0) / 2
    colour = A(glow if glow is not None else light[1] if light else (0, 0, 0))

    def lay(V):
        u = (V[:, 1:2] + L) / (2 * L)
        p, q = (c + V[:, :1] * T[:, 0] * (a / rw) + V[:, 2:3] * T[:, 2] * (b / rd) for c, a, b, T in ((o0, w0, d0, R0), (o1, w1, d1, R1)))
        return p * (1 - u) + q * u

    def tint(tone, v, N):
        if tone == "aura":
            return np.tile(colour * .62, (len(v), 1)) * side_tone(N)
        c = w.plain(tone, v, N)
        if tone in (shell, pale):
            u = np.clip((v[:, 1:2] + L) / (2 * L), 0, 1)
            c = c * (.62 + .38 * u) * (1 - .5 * u ** 2) + w.plain(pale, v, N) * .5 * u ** 2
        near = np.clip(1 - (v[:, 2:3] + rd) / (1.3 * rd), 0, 1) ** 2 * spill * bool(light)
        return c * (1 - near) + colour * near
    b = w.block(part, (0, 0, 0), None, H, tint)
    b.bent = lay, R
    k, e, c = rc * min(rw, rd), max(H, int((L - groove) / H) * H), np.ceil(L / H + .1) * H
    b.slab([(-c, rw - H, H - rd, rd - H), (c, rw - H, H - rd, rd - H)], k, core)
    b.slab([(-e, rw, -rd, rd), (e, rw, -rd, rd)], k, shell)
    for _ in range(patches):                                # clear places, a few squares large
        x, y = rng.uniform(-rw * .7, rw * .4), rng.uniform(-e, e * .3)
        b.paint((x, x + rng.integers(3, 7) * H), (y, y + rng.integers(1, 3) * H), (rd - H, 99), pale)
        y, z, s = rng.uniform(-e, e * .3), rng.uniform(-rd * .3, rd * .5), rng.choice((1, -1))
        b.paint(sorted((s * 99, s * (rw - H))), (y, y + rng.integers(1, 3) * H), (z, z + rng.integers(2, 5) * H), pale)
    if not wide:
        return b
    side = round(rw * wide / H) * H
    b.box((-side, side), (-99, 99), (-rd - 1, H - rd), 0, cut=True).box((-side, side), (-e, e), (-rd, H - rd), 0, "under")
    for x in (1, -1):
        b.paint(sorted((x * side, x * (side + H))), (-99, 99), (-rd - .1, H - rd), edge)
    if not light:
        return b
    q = w.light(light[0], light[1], (.09, .11, -rd + H * .5), None, H)
    q.bent = lay, R
    n, m = int(round(side / H)) - 1, int(e / H)             # squares from its middle to its end, from its middle to its edge
    if bars:
        rows = bars(n, L / H)
    else:
        t = max(1, int(round(m * 2 * band)))                # how thick the band is
        drop = min(2 * m - t - 1, 1 if n < 6 else 2 if n < 11 else 3) if bow else 0                              # how many steps it bends
        if drop < 0:
            drop, t = 0, max(1, 2 * m - 1)
        cuts = [0] + [int(round(n * (1 - .52 ** (i + 1)) if drop > 1 else n * .55)) for i in range(drop)] + [n]
        top = (t + drop) // 2 if bow >= 0 else (t - drop + 1) // 2
        rows = [(*(sorted((s * a, s * z)) if a else (-z, z)), top - i * bow - t, top - i * bow) for i, (a, z) in enumerate(zip(cuts, cuts[1:])) for s in ((1, -1) if a else (0,))]
    for x0, x1, y0, y1 in rows:
        b.paint(((x0 - 1) * H, (x1 + 1) * H), ((y0 - 1) * H, (y1 + 1) * H), (-rd - .1, H - rd), "aura")
        q.box((x0 * H, x1 * H), (y0 * H, y1 * H), (-H, 0))
    return b


def sheet(w, part, o, R, P, layers, stripes=(), h=None, tint=None, faces=(1, -1)):
    """a thick stepped plate. R = (through it, y, z), P = its outline [(y, z)], layers = [(outline or factor, squares it is thick to both sides, tone)] from the widest to the thickest;
    stripes = [(name, colour, [(from, to, half its width there, half its width here)])] of light on its faces, each in a painted border"""
    h, P = h or w.h, A(P)
    own = {n: c for n, c, _ in stripes}
    base = tint or w.plain

    def paint(tone, V, N):
        return np.tile(A(own[tone]) * .5, (len(V), 1)) * side_tone(N) if tone in own else base(tone, V, N)
    b, thick = w.block(part, o, R, h, paint), 0
    for q, t, tone in layers:
        b.outline((-t * h, t * h), P * q if np.isscalar(q) else A(q), tone)
        thick = max(thick, t)

    def bar(a, z, w0, w1, m=0.0):
        d = unit(A(z) - a)
        n = A(-d[1], d[0])
        return A([A(a) - d * m + n * (w0 + m), A(z) + d * m + n * (w1 + m), A(z) + d * m - n * (w1 + m), A(a) - d * m - n * (w0 + m)])
    for name, colour, lines in stripes:
        for q in lines:
            b.ops.append(("outline", ([-99, 99], bar(*q, h * 1.1)), 0, 2.0, name, None))
        for e in faces:
            g = w.light(name, colour, A(o) + R @ A(e * (thick - .5), .07, .09) * h, R, h)
            for q in lines:
                g.outline((0, h) if e > 0 else (-h, 0), bar(*q))
    return b


def stack(w, part, o, R, rows, cell, tones=("plate",), bend=0.0, twist=0.0, tint=None, flat=1.0, lap=.3):
    """blocks upon each other along z, each narrower, each turned a little more: horns, tusks, spires. rows = [(half width, high)] in cells; bend, twist = degrees from one to the next about x and z;
    flat = its depth to its width; tones = one tone for each, the last one goes on"""
    o, T = A(o), R
    for i, (x, n) in enumerate(rows):
        t = tones[min(i, len(tones) - 1)]
        L = n * cell
        p = cuboid(o, T, (-x * cell, -x * cell * flat, -lap * cell if i else 0), (x * cell, x * cell * flat, L))
        N = np.repeat(unit(np.cross(p["V"][1::4] - p["V"][::4], p["V"][2::4] - p["V"][::4])), 4, 0)
        p["C"] = np.clip((tint or w.plain)(t, p["V"], N), 0, 255)
        w.parts.setdefault(part, []).append(p)
        o = o + T @ A(0, 0, L)
        T = T @ turn(x=bend, z=twist)
    return o, T


def speck(o):
    return dict(V=A(o) + A([(0, 0, 0), (.02, 0, 0), (0, .02, 0), (0, 0, .02)]), F=[(0, 2, 1), (0, 1, 3), (0, 3, 2), (1, 2, 3)], C=np.full((4, 3), 60.0), U=np.zeros((4, 2)), smooth=False)


def far(got, part, way):
    V = np.concatenate([p["V"] for p in got[part]])
    return V[np.argmax(V @ A(way))]


def save(w, pid, studs, hidden, new, spots, on=None, middle=None):
    """as AuroraWyrm.save: today's parts, hinges and places by name; what is gone keeps a speck at `hidden`. new = {part: (parent, kind, motion)}, spots = {effect place: where}, on = {eye or lid: its head} of the heads at the side"""
    got = dict(sorted(w.meshes().items(), key=lambda q: q[0].endswith("Glow")))                                 # a light takes its place from the part that comes before it
    twin = json.load(open(os.path.join(_finish.CARVED, pid + ".json"), encoding="utf-8"))
    info = {p["name"]: p for p in twin["parts"]}
    gone = [n for n in info if not got.get(n)]
    for n in gone:
        got[n] = [speck(w.pivot.get(n, A(hidden)))]
    print("only a speck:", *gone)
    parent = {**{n: p["parent"] for n, p in info.items()}, **(on or {}), **{n: q[0] for n, q in new.items()}}

    def joint(n):
        while n not in w.pivot:
            n = parent[n]
        return w.pivot[n]
    for n in got:                                           # an eye turns about its own middle
        if n.startswith("Eye"):
            eye = n[:-4] if n.endswith("Glow") else n
            w.pivot[n] = np.concatenate([p["V"] for p in got[eye + "Glow"]]).mean(0)
    joints = {n: joint(n) for n in info}
    spare = {n: dict(parent=on[n], kind="glow" if n.endswith("Glow") else "lid" if n.startswith("Lid") else "face", motion="glow" if n.endswith("Glow") else "follow", pivot=joint(n)) for n in on or {} if n in got and n not in info}
    more = {**{n: dict(parent=q[0], kind=q[1], motion=q[2], pivot=joint(n)) for n, q in new.items()}, **spare}
    V = np.concatenate([p["V"] for n, q in got.items() if not n.startswith("Lid") for p in q])
    lo, hi = V.min(0), V.max(0)
    k, off = twin["height"] / (hi[2] - lo[2]) / twin["scale_from_design"], A(0, (lo[1] + hi[1]) / 2 if middle is None else middle, lo[2])      # middle = a fixed place along y, for a body whose hinges must not move when it gets longer
    fit = lambda v: (A(v) - off) * k                                                                            # noqa: E731
    for q in got.values():
        for p in q:
            p["V"] = fit(p["V"])
    for p in more.values():
        p["pivot"] = fit(p["pivot"])
    d = _finish.save(pid, got, np.zeros(3), FOLDER, True, on, more, places=({n: fit(v) for n, v in joints.items()}, {n: fit(v) for n, v in spots.items()}, studs / twin["game_height"]))
    d["game_height"] = studs
    for p in d["parts"]:
        if p["name"] in w.glow:
            p["glow_color"] = list(w.glow[p["name"]])
    json.dump(d, open(os.path.join(FOLDER, pid + ".json"), "w"), indent=1)
    print("%s: %d triangles, from %s to %s units; in the game %.1f high, %.1f wide, %.1f long; most in one part: %s" % (
        pid, d["tris"], lo.round(1), hi.round(1), studs, *((hi - lo)[:2] * studs / (hi[2] - lo[2])), sorted((p["tris"], p["name"]) for p in d["parts"])[-4:]))
    return d
