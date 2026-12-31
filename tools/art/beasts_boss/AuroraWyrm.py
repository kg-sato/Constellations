"""AuroraWyrm as a boss (docs/BOSS_REVEALS.md): a colossal serpent of dark clear ice. A pile of coils, a thick column of chest and neck, a long heavy head that looks down at us under a crown of
five blades (tools/art/boss_crown.py), two fins like open gates. Night blue is its armour, the northern light burns in broad stepped bands down its belly, green below, violet at the throat.
    python tools/art/beasts_boss/AuroraWyrm.py [out=<folder>]        writes AuroraWyrm.glb, .json to assets/models/BeastsBoss (no Blender); _shot.py draws it, _check.py checks it
Everything is Blocks of beasts_voxel/_voxel.py, each turned in its own direction. Part names, hinges and effect places are those of the pet; FinL and FinR are the fins behind its jaw now and hang
on the head; Stars and Whiskers are gone (a speck inside of the body keeps their names). x = its left, -y = its front, z = up; one unit is about a 58th of its height."""
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.join(os.path.dirname(HERE), "beasts_voxel")]
import _finish  # noqa: E402
import boss_crown  # noqa: E402
from _voxel import A, Block, along, curve, pieces, side_tone, turn, unit  # noqa: E402

PID = "AuroraWyrm"
OUT = next((a[4:] for a in sys.argv if a.startswith("out=")), os.path.join(_finish.ROOT, "assets", "models", "BeastsBoss"))
STUDS = 26.0                                                # so high it stands in the game (the pet of today: 13)
FOOT, TOP, MIDDLE = -1.1845, 56.0693, -1.7103               # its lowest and highest place and the middle of its length: they fix the size of the file, so that its joints stay where the film has them
H = .5                                                      # its square
TONES = dict(ice=(20, 42, 66), deep=(8, 16, 30), face=(34, 66, 94), clear=(62, 112, 146), rim=(176, 222, 246), under=(6, 13, 26), mouth=(86, 34, 130), rib=(142, 66, 186), fang=(250, 254, 255))
LIGHT = boss_crown.LIGHT
FANG = (172, 220, 222)                                      # the light in its fangs: pale, not white, or it burns out
AURORA = [(0, (28, 170, 116)), (8, (40, 214, 136)), (14, (64, 255, 160)), (18.5, (64, 246, 190)), (22, (66, 190, 240)), (26, (128, 124, 255)), (30, (164, 92, 255))]                 # (height, colour) of the northern light
aurora = lambda z: A([np.interp(z, [h for h, _ in AURORA], [c[i] for _, c in AURORA]) for i in range(3)])         # noqa: E731

# its middle line from the tip of the tail to the back of the head: (x, y, z, half its width)
LINE = A([(-19.4, -10.0, 5.2, 1.0), (-14.6, -10.6, 1.8, 1.6), (-12.2, -2.2, 1.9, 2.0), (-10.4, 6.6, 2.4, 2.3), (-4.0, 10.2, 2.9, 2.85), (3.6, 9.8, 3.3, 3.25), (9.2, 4.8, 3.6, 3.55), (11.2, -1.8, 5.7, 3.5),
          (7.0, -8.6, 4.5, 4.1), (-1.6, -9.0, 3.8, 4.0), (-8.8, -5.4, 7.0, 3.9), (-9.6, 1.8, 8.6, 3.9), (-5.0, 6.8, 9.6, 4.0), (2.0, 7.2, 8.9, 4.2), (6.6, 2.8, 9.0, 4.4), (5.6, -3.4, 10.0, 4.6),
          (1.8, -6.4, 13.2, 4.8), (0, -5.8, 18.2, 4.85), (0, -3.8, 24.0, 4.6), (0, -1.0, 29.8, 4.25), (0, 3.4, 35.4, 3.8), (0, 5.0, 41.2, 3.5), (0, .8, 46.2, 3.3)])          # its neck bends back, so that there is room for the open jaw
DOWN = ((2.5, 14), (4.5, 2.2), (6, 2.2), (7, .9), (8, 1.5), (9, 2.6), (10, 1.3), (11, .8), (12, 1.6), (14, 2.0))                        # (point of the line, how far its belly is turned to the ground there): it lies loosely, not like a ring
# the joints, fixed: the film turns them
PIVOT = {"Tail2": (-10.4, 6.6, 2.4), "Tail": (9.2, 4.8, 3.6), "Body": (-1.579, -9.003, 3.799), "Chest": (6.584, 2.839, 8.995), "Neck": (0, -3.789, 24.026), "Mane": (0, -1.026, 29.741), "Mane2": (1.77, -6.411, 13.247)}
CUTS = (("Tail2", 0, 3), ("Tail", 3, 6), ("Body", 6, 14), ("Chest", 14, 18), ("Neck", 18, 22))                    # which stretch of the line is which part, by its points
HEAD, NOD, GAPE, K = A(0, -5.6, 46.4), 33, 24, 1.36          # the head's hinge, how far it looks down, how far its mouth stands open, how large it is
SIZE, LEAN = 11.53, 5                                      # its crown: how high the middle blade is, how far it leans forward against the head
JAW = A(0, .9, -.9)                                         # the hinge of the jaw in the head's frame


class Ice(Block):
    """a Block with a colouring of its own; bent = (f, R): it is built lying straight, f lays its places along the line of the body, R turns its directions about there"""
    tint = bent = None

    def piece(self, paint):
        paint = self.tint or paint
        if not self.bent:
            return super().piece(paint)
        f, R = self.bent
        q = super().piece(lambda t, V, N: paint(t, V, N @ R.T))
        return dict(q, V=f(q["V"]))

    def cells(self):
        """an outline with cut = None is paint: it colours what is there and adds nothing"""
        ops, self.ops = self.ops, [q for q in self.ops if q[0] != "outline" or q[5] is not None]
        full, o, names = super().cells()
        self.ops = ops
        X, Y, Z = np.meshgrid(*[(np.arange(n) + .5) * self.h + a for n, a in zip(full.shape, o)], indexing="ij")
        for q in ops:
            if q[0] == "outline" and q[5] is None:
                names = names if q[4] in names else [*names, q[4]]
                full[self.inside(q, X, Y, Z, self.h) & (full > 0)] = names.index(q[4])
        return full, o, names

    def holds(self, P):
        return np.zeros(len(P), bool) if self.bent else super().holds(P)


def plain(tone, V, N):
    return np.tile(A(TONES[tone] if isinstance(tone, str) else tone), (len(V), 1)) * (.7 + .3 * side_tone(N) if tone == "fang" else side_tone(N))


class Wyrm:
    def __init__(self):
        self.cells, self.parts, self.glow, self.pivot = {}, {}, {}, {}
        p = curve(LINE, 40 * (len(LINE) - 1) + 1)
        self.p, self.long = p, np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[:, :3], axis=0), axis=1))]
        near = [int(np.argmin(np.linalg.norm(p[:, :3] - q[:3], axis=1))) for q in LINE]
        self.mark = self.long[near]                         # how far along the line its points lie

    def block(self, part, o, R=None, h=H, tint=None, k=1.0):
        b = Ice(o, R, h, False, k)
        b.tint = tint
        self.cells.setdefault(part, []).append(b)
        return b

    def light(self, part, colour, o, R=None, h=H, k=1.0):
        """a block that glows; the part has one colour"""
        self.glow[part] = colour
        return self.block(part, o, R, h, lambda t, V, N: np.tile(A(colour), (len(V), 1)), k)

    def at(self, s):
        """the place at a length along the line, half its width there, the frame there (x to its side, y along the line, z to its back)"""
        q = A([np.interp(s, self.long, self.p[:, i]) for i in range(4)])
        y = unit(A([np.interp(s + .4, self.long, self.p[:, i]) - np.interp(s - .4, self.long, self.p[:, i]) for i in range(3)]))
        out = A(q[0], q[1] - .8, 0) / 5                     # in the coils its belly lies on the ground, more or less, in the column it looks to the front
        up = np.clip((s - self.mark[14]) / (self.mark[16] - self.mark[14]), 0, 1)
        down = np.interp(np.interp(s, self.mark, np.arange(len(self.mark))), *zip(*DOWN))
        belly = unit(out - (0, 0, down)) * (1 - up) + A(0, -1.0, 0) * up
        z = -unit(belly - y * (belly @ y))
        return q[:3], q[3], np.stack([np.cross(y, z), y, z], 1)


# ------------------------------------------------------------------------------------------------ the body

def ring(w, part, a, z, rng, light, shines=True, arc=True):
    """one ring of its armour between two places of its line: a dark core, a shell of ice over back and flanks, one step proud, with a pale edge towards the belly, and on the belly a stepped band of
    light in a painted border. It is built straight and then laid between the two planes that cut the line there: neighbours meet without a gap"""
    (o0, r0, R0), (o1, r1, R1), (o, r, R) = w.at(a), w.at(z), w.at((a + z) / 2)
    r, L = round(r / H) * H, (z - a) / 2
    glow = aurora(o[2])

    def lay(V):
        u = (V[:, 1:2] + L) / (2 * L)
        p, q = (c + (V[:, :1] * T[:, 0] + V[:, 2:3] * T[:, 2]) * (k / r) for c, k, T in ((o0, r0, R0), (o1, r1, R1)))
        return p * (1 - u) + q * u

    def tint(tone, v, N):
        if tone == "aura":
            return np.tile(glow * .66, (len(v), 1)) * side_tone(N)
        c = plain(tone, v, N)
        if tone in ("ice", "clear"):                        # clear ice: deep at the end of a plate, lighter to its front edge; the belly's light lies on what is near it
            u = np.clip((v[:, 1:2] + L) / (2 * L), 0, 1)
            c = c * (.66 + .30 * u) * (1 - .5 * u ** 2) + A(TONES["clear"]) * side_tone(N) * .5 * u ** 2
        near = np.clip(1 - (v[:, 2:3] + r) / (1.5 * r), 0, 1) ** 2 * .30
        return c * (1 - near) + glow * near
    b = w.block(part, (0, 0, 0), None, H, tint)
    b.bent = lay, R
    k, e = min(.42 * r, 1.8), max(H, int((L - .15) / H) * H)                    # e = where its shell ends, a groove before the next one
    if r < 1.2:
        b.slab([(-L, r, -r, r), (L, r, -r, r)], k * .8, "ice")
        return
    c = np.ceil(L / H + .1) * H                             # its core reaches a little into both neighbours, or one could look through between them
    b.slab([(-c, r - H, -r + H, r - H), (c, r - H, -r + H, r - H)], k, "deep")
    b.slab([(-e, r, -r, r), (e, r, -r, r)], k, "ice")
    side = round(r * .80 / H) * H
    b.box((-side, side), (-9, 9), (-r - 1, -r + H), 0, cut=True)                                                # the bed of the belly
    b.box((-side, side), (-e, e), (-r, -r + H), 0, "under")
    for x in (1, -1):                                       # its shell ends in a pale edge on both sides of the belly
        b.paint(sorted((x * side, x * (side + H))), (-9, 9), (-r - .1, -r + H), "rim")
        for _ in range(2 if r > 2 else 1):                  # clear places in the ice, a few squares large
            y, h = rng.uniform(-e, e * .5), rng.uniform(-r * .45, r * .5)
            b.paint(sorted((x * 9, x * (r - H))), (y, y + rng.integers(2, 5) * H), (h, h + rng.integers(1, 3) * H), "clear")
    y, x = rng.uniform(-e, e * .4), rng.uniform(-r * .7, r * .3)
    b.paint((x, x + rng.integers(2, 6) * H), (y, y + rng.integers(1, 4) * H), (r - H, 9), "clear")
    if not shines:                                          # inside of its head
        return
    q = w.light(light[0], light[1], (0, 0, -r + H * .5), None)
    q.bent = lambda V: lay(V), R
    f = int((e - .26) / H)                                  # half as high as there is room for
    x = side - H
    if f < 2 or part == "Body":                             # in the coils only a narrow bar: the armour is what counts there
        bars = [(0, max(H, x - H), -1, 1)]
    elif not arc:                                           # where it turns: a broad bar with stepped ends
        bars = [(0, x - H, -f, f - 1), (x - H, x, 1 - f, f - 2)]
    else:                                                   # a broad bar that hangs in an arc, in steps: low in the middle, higher at both ends
        k, m = round(x * .45 / H) * H, x - H
        bars = [(0, k, -f, f - 1), (k, m, 1 - f, f), (m, x, 2 - f, f)]
    for a, z, y0, y1 in bars:
        for c, grow, how in ((b, H, "aura"), (q, 0, None)):
            for e_ in (1, -1) if a else (0,):
                xs = sorted((e_ * a, e_ * z)) if a else (-z, z)
                if how:
                    b.paint((xs[0] - H, xs[1] + H), (y0 * H - H, y1 * H + H), (-r - .1, -r + H), how)
                else:
                    q.box(xs, (y0 * H, y1 * H), (-H, 0))


def body(w):
    rng = np.random.default_rng(8)
    for part, a, z in CUTS:
        s, end = w.mark[a], w.mark[z]
        n = max(2, int((end - s) / dict(Tail2=2.35, Tail=2.35, Body=3.36).get(part, 3.36)))
        e = np.r_[0, np.cumsum(rng.uniform(.8, 1.25, n) if part == "Body" else np.ones(n))]           # no two rings of the coils are alike
        e = s + (end - s) * e / e[-1]
        rings, seen = list(zip(e, e[1:])), n - 2 if part == "Neck" else n                                       # the last two of the neck lie in its head
        parts = [(part + k + "Glow", rings[a:min(z, seen)]) for k, a, z in dict(Chest=(("", 0, 2), ("Mid", 2, 4), ("High", 4, n)), Neck=(("", 0, 1), ("High", 1, n))).get(part, (("", 0, n),))]
        colour = {}
        for name, own in parts:                             # each light part has one colour: that of the middle of its rings
            w.glow[name] = tuple(int(v) for v in aurora(np.mean([w.at((p + q) / 2)[0][2] for p, q in own])))
            colour.update({p: name for p, _ in own})
        for i, (p, q) in enumerate(rings):
            name = colour.get(p, parts[-1][0])
            ring(w, part, p, q, rng, (name, w.glow[name]), i < seen, max(abs(w.at(p)[2][0, 1]), abs(w.at(q)[2][0, 1])) < .30)
        if part != "Body":                                  # a dark ball in its joint: nothing gapes when it turns
            o, thick, R = w.at(s if part in ("Chest", "Neck") else end)
            w.block(part, o, R).slab([(-1.5, thick - 1.4, 1 - thick, thick - 1.4), (-.5, thick - .9, .8 - thick, thick - .9), (.5, thick - .9, .8 - thick, thick - .9), (1.5, thick - 1.4, 1 - thick, thick - 1.4)], thick * .4, "deep")
    w.block("Body", (0, 1.0, 0), None, 1.0).slab([(-6, 6, 1, 8), (5, 6, 1, 8)], 2, "under")                     # the hollow of its coils is dark
    w.pivot.update({n: A(p) for n, p in PIVOT.items()})


def blade(w, part, rows, o, R, cell, tones=("rim", "ice")):
    """a blade of ice as in its crown: a thin pale outline, a thick dark heart. x = across, y = through it, z = from foot to tip"""
    b, z = w.block(part, o, R, cell), 0
    for x, n in rows:
        b.box((-x * cell, x * cell), (-cell, cell), (z * cell, (z + n) * cell), 0, tones[0])
        if x > 1:
            b.box(((1 - x) * cell, (x - 1) * cell), (-2 * cell, 2 * cell), (z * cell, (z + n - (x == 2)) * cell), 0, tones[1])
        z += n


def crest(w):
    """a row of broad blades down its back"""
    big, mid = ((5, 2), (4, 2), (3, 2), (2, 2), (1, 1)), ((4, 2), (3, 2), (2, 2), (1, 1))
    for part, i, rows, cell in (("Mane2", 16.6, mid, .55), ("Mane2", 17.7, big, .6), ("Mane", 18.8, big, .6), ("Mane", 19.9, big, .55), ("Mane", 20.9, mid, .5)):
        o, r, R = w.at(np.interp(i, range(len(w.mark)), w.mark))
        out = unit(R[:, 2] * .80 + R[:, 1] * .60)           # it leans up along the back
        blade(w, part, rows, o + R[:, 2] * (r - .7), np.stack([np.cross(R[:, 0], out), R[:, 0], out], 1), cell)


# ------------------------------------------------------------------------------------------------ fins

def fin(w, part, o, R, outline, stripes, heart, thick=1.0, h=H, arm=(), veil=None):
    """a fin of ice: a pale plate with a stair as its outline, a dark heart twice as thick a step inside of it, broad stripes of light laid into both sides. R = (through it, outwards, up)"""
    P, own = A(outline), {n: c for n, c, _ in stripes}
    w.block(veil or part + "Veil", o + R @ A(0, -.11, -.13) * h, R, h).outline((-h, h), P, "rim")

    def tint(tone, V, N):                                   # deep at the root, clearer outside
        if tone in own:
            return np.tile(A(own[tone]) * .5, (len(V), 1)) * side_tone(N)
        v = np.linalg.norm((V - o) @ R[:, 1:], axis=1, keepdims=True) / np.abs(P).max()
        return plain(tone, V, N) * (.72 + .55 * v)
    b = w.block(part, o, R, h, tint).outline((-thick, thick), heart, "ice")
    for a, z, w0, w1 in arm:
        d = unit(A(z) - a)
        n = A(-d[1], d[0])
        b.outline((-thick - h, thick + h), [A(a) + n * w0, A(z) + n * w1, A(z) - n * w1, A(a) - n * w0], "ice")
        b.outline((-thick - h, thick + h), [A(a) + n * w0, A(z) + n * w1, A(z) + n * (w1 - h * 1.1), A(a) + n * (w0 - h * 1.1)], "rim" if z[0] > 5 and w0 > 1 else "ice" if w0 > 3 else "clear")
    for name, colour, lines in stripes:
        for a, z, w0, w1 in lines:                          # a painted border, as round the bands of its belly
            d = unit(A(z) - a)
            n, m = A(-d[1], d[0]), h * 1.1
            b.ops.append(("outline", ([-9, 9], A([A(a) - d * m + n * (w0 + m), A(z) + d * m + n * (w1 + m), A(z) + d * m - n * (w1 + m), A(a) - d * m - n * (w0 + m)])), 0, 2.0, name, None))
        for e in (1, -1):
            q = w.light(name, colour, o + R @ A(e * (thick / h - .5), .07, .09) * h, R, h)
            for a, z, w0, w1 in lines:
                d = unit(A(z) - a)
                n = A(-d[1], d[0])
                q.outline((0, h) if e > 0 else (-h, 0), [A(a) + n * w0, A(z) + n * w1, A(z) - n * w1, A(a) - n * w0])


def fan(root, tips, notch, top, bottom):
    """the outline of a fin: from its root over the tips of its rays, with notches between them"""
    P, tips = [top], [A(t) for t in tips]
    for i, t in enumerate(tips):
        P.append(t)
        if i < len(tips) - 1:
            P.append(A(root) + ((t + tips[i + 1]) / 2 - root) * notch)
    return A([*P, bottom])


def wings(w, head):
    G, M, V = aurora(8), A(84, 142, 255), aurora(42)
    # the great fins: (outwards, up) from the shoulder
    root, tips = A(0, 0), [(16.6, 12.4), (16.6, 5.6), (13.8, -.8), (9.6, -5.8), (4.6, -8.6)]
    outline = fan(root, tips, .86, (0, 4.4), (0, -5.6))
    heart = fan(root, [A(t) * .90 for t in tips], .80, (0, 3.8), (0, -5.0))
    lines = [(A(t) * .20 + (.6, -.3), A(t) * .84, .8, w) for t, w in ((A(tips[0]) * .40 + A(tips[1]) * .60, 1.35), (A(tips[1]) * .30 + A(tips[2]) * .70, 1.45), (A(tips[3]) * .75 + A(tips[4]) * .25, 1.35))]
    ribs = [((-.8, .4), (2.4, .4), 3.2, 1.6)] + [((0, -.4), A(t) * .87, .8, .4) for t in (A(tips[1]) * .92 + A(tips[2]) * .08, A(tips[2]) * .55 + A(tips[3]) * .45)]
    for s, tag in ((1, "L"), (-1, "R")):
        u, v = unit(A(s, .22, .10)), A(0, 0, 1.0)
        v = unit(v + A(0, -.16, 0) - u * ((v + A(0, -.16, 0)) @ u))
        o = A(s * 3.7, -4.0, 22.4)
        part = "Wing" + tag
        fin(w, part, o, np.stack([np.cross(u, v), u, v], 1), outline, [(part + n + "Glow", tuple(map(int, c)), [q]) for n, c, q in (("High", V, lines[0]), ("Mid", M, lines[1]), ("", G, lines[2]))], heart,
            arm=[((-.6, 2.4), (9.0, 7.0), 2.2, 1.6), ((8.6, 6.8), (16.0, 11.9), 1.6, .7), *ribs])
        w.pivot[part] = o
    # the fin of its tail stands up beside the coils, striped as the great ones
    tips = [(-7.6, 3.6), (-6.0, 8.6), (0, 11.6), (6.0, 8.6), (7.6, 3.6)]
    outline, heart = fan(root, tips, .80, (-1.8, -1.2), (1.8, -1.2)), fan(root, [A(t) * .92 for t in tips], .76, (-1.4, -1.0), (1.4, -1.0))
    stripe = lambda t, a=.30: (A(t) * a, A(t) * .80, .45, .85)                                                  # noqa: E731
    v, o = unit(A(.10, -.22, 1.0)), LINE[0, :3] + (0, .2, .4)
    u = unit(A(1.0, .25, 0) - v * (A(1.0, .25, 0) @ v))
    fin(w, "Tail2", o, np.stack([np.cross(u, v), u, v], 1), outline, (("Tail2Glow", tuple(map(int, G)), [stripe(tips[0]), stripe(tips[4])]), ("Tail2MidGlow", tuple(map(int, M)), [stripe(tips[1], .36), stripe(tips[3], .36)]),
        ("Tail2HighGlow", tuple(map(int, V)), [stripe(tips[2])])), heart, veil="Tail2")
    # the fins behind its jaw
    tips = [(9.4, 1.0), (8.6, -5.2), (4.4, -9.4)]
    outline, heart = fan(root, tips, .84, (0, 1.8), (0, -4.2)), fan(root, [A(t) * .87 for t in tips], .75, (0, .9), (0, -3.2))
    lines = [(A(t) * .34 + (0, -.5), A(t) * .80, .35, .75) for t in tips]
    for s, tag in ((1, "L"), (-1, "R")):
        u, v = head.R @ unit(A(s, .75, 0)), head.R @ A(0, 0, 1.0)
        o = head.at((s * 3.0, 1.6, -.6))
        fin(w, "Fin" + tag, o, np.stack([np.cross(u, v), u, v], 1), outline, (("Fin" + tag + "Glow", tuple(map(int, V)), lines),), heart, 1.0)
        w.pivot["Fin" + tag] = o


# ------------------------------------------------------------------------------------------------ the head

def cuboid(o, R, a, z):
    """a plain box between two corners in a frame"""
    a, z = A(a), A(z)
    V = np.concatenate([np.stack([np.where(np.arange(3) == ax, [z, a][sg], np.where(np.arange(3) == (ax + 1 + sg) % 3, [a, z][u], [a, z][v])) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]) for ax in range(3) for sg in (0, 1)])
    return dict(V=V @ R.T + o, F=np.arange(24).reshape(-1, 4), C=np.zeros((24, 3)), U=np.zeros((24, 2)), smooth=False)


def fang(w, part, o, R, high, wide, up=False, lean=16, bend=14):
    """a fang of pale ice, bent back towards the throat in steps, each one narrower; light runs down its front and fills its point"""
    o, light = A(o), ("Jaw" if up else "Head") + "FangGlow"
    w.glow[light] = FANG
    for i, (t, k) in enumerate(((.34, 1), (.28, .82), (.22, .62), (.16, .40))):
        T, L, x = R @ turn(x=(lean - bend * i) * (1 if up else -1)), high * K * t, wide * K * k / 2
        e = 1 if up else -1
        a, z = sorted((-.16 * K * e, L * e))
        p = cuboid(o, T, (-x, -x, a), (x, x, z))
        N = np.repeat(unit(np.cross(p["V"][1::4] - p["V"][::4], p["V"][2::4] - p["V"][::4])), 4, 0)
        p["C"] = np.clip(plain("fang", p["V"], N), 0, 255)
        w.parts.setdefault(light if i == 3 else part, []).append(p)
        if i < 3:
            w.parts.setdefault(light, []).append(cuboid(o, T, (-x * .5, -x - .05, min(0, L * e) + .02), (x * .5, -x * .6, max(0, L * e) - .02)))
        o = o + T @ A(0, 0, L * e)


def skull(w):
    R, h = turn(x=NOD), .4 * K
    violet = aurora(33)

    def tint(tone, V, N):
        tone = "face" if tone == "ice" else tone          # its face stands out from its body
        if tone == "aura":
            return np.tile(violet * .72, (len(V), 1)) * side_tone(N)
        v = (V - HEAD) @ R
        return plain(tone, V, N) * (.84 + .06 * np.clip(v[:, 2:3], -2, 4) + .02 * np.clip(-v[:, 1:2], 0, 8))
    b = w.block("Head", HEAD, R, h, tint, K)
    b.slab([(-2.4, 2.6, -.8, 2.0), (-1.2, 3.0, -.8, 2.8), (2.4, 3.0, -.8, 2.8), (3.6, 2.4, -.8, 2.0)], .8, "ice")
    # the snout: three blocks, each narrower and lower than the one behind it, so that from its feet one looks over it at the crown; a ridge runs down its middle
    b.box((-2.8, 2.8), (-5.2, -1.6), (-.8, 1.6), .5, "ice").box((-2.4, 2.4), (-7.6, -4.8), (-.8, .8), .4, "ice").box((-1.6, 1.6), (-9.6, -7.2), (-1.2, 0), .2, "ice")
    b.box((-.4, .4), (-9.2, -7.2), (0, .4), 0, "clear").box((-.8, .8), (-7.6, -4.8), (.8, 1.2), 0, "clear").box((-.8, .8), (-5.2, -2.0), (1.6, 2.0), 0, "clear")
    b.box((-2.0, 2.0), (-4.0, -1.2), (1.6, 2.8), .4, "ice")                                                      # the shelf of its brow carries the crown
    b.box((1.2, 2.0), (-9.2, -7.2), (-.8, .4), 0, "ice", both=True).box((1.6, 2.4), (-8.8, -8.0), (-.4, 0), 0, cut=True, both=True)      # its nostrils are cut into the sides
    b.box((2.0, 3.6), (-.8, 2.8), (-2.8, 1.2), .4, "ice", both=True)                                             # the great hinges of the jaw
    b.box((3.6, 4.0), (0, 2.0), (-2.0, .4), 0, "clear", both=True)
    b.box((1.6, 4.4), (-1.6, 2.0), (1.2, 3.2), .4, "ice", both=True)                                             # the temples carry the crown
    b.box((-2.0, 2.0), (-4.8, .4), (-9, .4), 0, cut=True).box((-1.6, 1.6), (-7.2, -4.8), (-9, 0), 0, cut=True).box((-1.2, 1.2), (-8.8, -7.2), (-9, -.8), 0, cut=True)                                                        # the roof of its mouth
    b.box((-2.0, 2.0), (-4.8, 2.0), (.4, .8), 0, "mouth").box((-1.6, 1.6), (-7.2, -4.8), (0, .4), 0, "mouth").box((-1.2, 1.2), (-8.8, -7.2), (-.8, -.4), 0, "mouth")
    for y, z in ((-6.8, -.4), (-5.6, -.4), (-4.0, 0), (-2.4, 0)):
        b.box((-1.2, 1.2), (y, y + .4), (z, z + .4), 0, "rib")
    b.box((-2.0, 2.0), (.4, 3.0), (-2.6, .6), 0, "under")
    b.paint((-1.7, 1.7), (-9.7, -8.8), (-1.3, -.8), "rim")
    for s in (1, -1):                                       # the edge of its lip is pale
        b.paint((s * 1.9, s * 9), (-9.7, -1.0), (-.9, -.4), "rim")
        for x0, x1, y0, y1, z in ((1.2, 2.6, -9.2, -7.4, -1.6), (1.6, 3.0, -6.4, -4.8, -1.2)):                                  # plates of its upper lip lie over the roots of the fangs
            b.box(sorted((s * x0, s * x1)), (y0, y1), (z, z + .8), 0, "ice")
            b.paint(sorted((s * x0, s * x1)), (y0, y1), (z - .1, z + .4), "rim")
        for y, z, a, c in ((-7.0, .4, 3, 1), (-6.2, -.4, 2, 2), (-4.6, 1.2, 3, 1), (.4, -.4, 3, 2), (1.6, -1.6, 2, 3)):       # clear places in the ice
            b.paint((s * 2.1, s * 9), (y, y + a * .4), (z, z + c * .4), "clear")
        tag = "L" if s > 0 else "R"                         # its eye: a slit that is nothing but light, between a brow like a beam and the edge of the cheek
        n, o = R @ turn(z=s * 55) @ turn(y=-s * 24), b.at((s * 2.9, -2.95, .85))
        x = lambda a, z: sorted((a * s, z * s))                                                                 # noqa: E731, B023    from the nose to the temple
        w.light("Eye" + tag + "Glow", (150, 255, 200), o, n, .2 * K, K).box(x(-1.6, 1.8), (-.6, 0), (-.6, .4)).box(x(-.4, 1.8), (-.6, 0), (-.6, .8))
        w.block("Eye" + tag, o, n, .2 * K, None, K).box((-.4, .4), (-.4, -.2), (-.2, .2), 0, "rim")
        w.block("Lid" + tag, o, n, .2 * K, tint, K).box((-1.8, 1.8), (-.8, .4), (-.8, 1.0), 0, "ice")
        q = w.block("Head", o, n, h / 2, tint, K)
        q.box(x(-2.6, 2.6), (-1.0, 1.4), (.8, 1.6), 0, "ice").box(x(-1.2, 3.2), (-.6, 1.4), (1.6, 2.2), 0, "clear").box(x(-1.8, 1.8), (0, 1.4), (-1.4, -.6), 0, "ice")
        for x, y, high, wide in ((2.05, -8.3, 4.9, 1.15), (2.45, -5.6, 2.5, .95)):
            fang(w, "HeadFace", b.at((s * x, y, -1.2 if y < -7 else -.9)), R, high, wide)
    # the jaw
    J = R @ turn(x=GAPE)
    j = w.block("Jaw", b.at(JAW), J, h, tint, K)
    j.box((-2.8, 2.8), (-3.6, .4), (-2.0, -.4), .4, "ice").box((-2.4, 2.4), (-6.8, -3.2), (-1.6, -.4), .4, "ice").box((-1.6, 1.6), (-9.2, -6.4), (-1.6, -.4), .3, "ice")
    j.box((-1.2, 1.2), (-9.6, -7.6), (-2.0, -.8), .3, "ice")                                                   # a heavy chin
    j.box((-1.6, 1.6), (-6.4, 1.0), (-.8, 1), 0, cut=True).box((-1.2, 1.2), (-8.8, -6.4), (-.8, 1), 0, cut=True)
    j.box((-1.6, 1.6), (-6.4, .6), (-1.2, -.8), 0, "mouth").box((-1.2, 1.2), (-8.8, -6.4), (-1.2, -.8), 0, "mouth")
    for y in (-7.0, -4.4, -1.8):                            # the bands of its belly run on under the chin
        for x, k in ((1.6, .4), (1.2, .8)):
            j.paint((-x, x), (y - k, y + k), (-2.9, -1.5), "aura")
    for s in (1, -1):
        j.paint((s * 1.2, s * 9), (-10.5, -1.0), (-.8, 0), "rim")
        for y, z, a, c in ((-7.6, -2.0, 3, 1), (-4.4, -1.6, 2, 2)):
            j.paint((s * 2.3, s * 9), (y, y + a * .4), (z, z + c * .4), "clear")
        for x, y, high, wide in ((.95, -8.3, 3.0, .9), (2.03, -4.6, 1.7, .8)):
            fang(w, "JawFace", j.at((s * x, y, -.53)), J, high, wide, True, 10, 12)
    t = w.light("JawGlow", tuple(LIGHT), j.at((.07, .1, -.71)), J, h, K)                                               # light deep in its throat
    t.box((-1.2, 1.2), (-.4, 1.2), (0, .4)).box((-.8, .8), (-.8, 1.2), (0, .4))
    j.box((-.8, .8), (-7.6, .4), (-.8, -.4), 0, "rib").box((-1.2, 1.2), (-6.0, .4), (-.8, -.4), 0, "rib")
    for y in (-5.2, -3.6, -2.0):
        j.paint((-1.3, 1.3), (y, y + .4), (-.8, -.3), "mouth")
    w.pivot.update(Head=HEAD, Jaw=b.at(JAW))
    b.jaw = j
    # the crown
    size, C = SIZE, R @ turn(x=LEAN)
    o = b.at((0, -4.0, 2.9))
    for name, got in boss_crown.crown(size).items():
        for p in got:
            p["V"] = p["V"] @ C.T + o
        w.parts.setdefault({"Ice": "Head", "Light": "HeadGlow"}[name], []).extend(got)
    w.glow["HeadGlow"] = LIGHT
    for s in (1, -1):                                       # its outer blades stand on two horns that grow out of the temples
        T = C @ turn(z=30 * s)
        for x0, x1, low in ((.36, .64, .125), (.46, .76, .095)):
            p = cuboid(o + C @ A(s * .385, .06, 0) * size, T, A(min(s * (x0 - .385), s * (x1 - .385)), 0, -low) * size, A(max(s * (x0 - .385), s * (x1 - .385)), .14 - .03 * (low < .1), -.055) * size)
            N = np.repeat(unit(np.cross(p["V"][1::4] - p["V"][::4], p["V"][2::4] - p["V"][::4])), 4, 0)
            p["C"] = np.clip(tint("ice", p["V"], N), 0, 255)
            w.parts["Head"].append(p)
    b.crown = o + C @ A(0, .5, size * 1.0)
    return b


# ------------------------------------------------------------------------------------------------ all together

def build():
    w = Wyrm()
    body(w)
    crest(w)
    head = skull(w)
    wings(w, head)
    got = {n: pieces(b, plain) for n, b in w.cells.items()}
    for n, p in w.parts.items():
        got[n] = got.get(n, []) + p
    for n, c in w.glow.items():
        for p in got.get(n, ()):
            p["C"][:] = A(c)
    return w, head, dict(sorted(got.items(), key=lambda q: q[0].endswith("Glow")))                              # a light takes its place from the part that comes before it


def save():
    w, head, got = build()
    twin = json.load(open(os.path.join(_finish.CARVED, PID + ".json"), encoding="utf-8"))
    info = {p["name"]: p for p in twin["parts"]}
    speck = lambda o: dict(V=o + A([(0, 0, 0), (.02, 0, 0), (0, .02, 0), (0, 0, .02)]), F=[(0, 2, 1), (0, 1, 3), (0, 3, 2), (1, 2, 3)], C=np.full((4, 3), 60.0), U=np.zeros((4, 2)), smooth=False)      # noqa: E731
    for n in info:                                          # what this one has no more
        if not got.get(n):
            print("only a speck:", n)
            got[n] = [speck(w.at(w.mark[10])[0])]
    new = {t + "Glow": dict(parent=re.sub("High|Mid", "", t), kind="glow", motion="glow", pivot=w.pivot[re.sub("High|Mid", "", t)]) for t in ("ChestMid", "ChestHigh", "NeckHigh", "Tail2Mid", "Tail2High", "WingLHigh", "WingRHigh", "WingLMid", "WingRMid")}
    new.update({t + "FangGlow": dict(parent=t, kind="glow", motion="glow", pivot=w.pivot[t]) for t in ("Head", "Jaw")})
    new.update({"Fin" + t: dict(parent="Head", kind="part", motion="flap", pivot=w.pivot["Fin" + t]) for t in "LR"})
    # joints: what lights or follows has that of its parent
    joint = {}
    for n, p in info.items():
        q = n
        while q not in w.pivot and q in info:
            q = "Head" if q[:3] in ("Eye", "Lid") else info[q]["parent"]
        joint[n] = w.pivot[q]
    for s, t in ((1, "L"), (-1, "R")):
        joint["Eye" + t] = joint["Eye" + t + "Glow"] = np.concatenate([p["V"] for p in got["Eye" + t + "Glow"]]).mean(0)
    far = lambda part, way: (lambda V: V[np.argmax(V @ A(way))])(np.concatenate([p["V"] for p in got[part]]))     # noqa: E731
    spots = {"WingTipL": far("WingL", (1, 0, .5)), "WingTipR": far("WingR", (-1, 0, .5)), "FinTipL": far("FinL", (1, 0, .2)), "FinTipR": far("FinR", (-1, 0, .2)), "Mouth": head.jaw.at((0, -6, 1.2)),
             "Crown": head.crown, "Body": w.at(w.mark[9])[0], "TailTip": w.at(0)[0]}
    everything = np.concatenate([p["V"] for q in got.values() for p in q])
    lo, hi = everything.min(0), everything.max(0)
    assert abs(lo[2] - FOOT) < .15 and abs(hi[2] - TOP) < .05, "it reaches from %.3f to %.3f: set LEAN or LINE" % (lo[2], hi[2])
    k = twin["height"] / (TOP - FOOT) / twin["scale_from_design"]                                                # the file is as high as those of the others; how large it is in the game says game_height
    off = A(0, MIDDLE, FOOT)
    fit = lambda v: (A(v) - off) * k                                                                            # noqa: E731
    for q in got.values():
        for p in q:
            p["V"] = fit(p["V"])
    for p in new.values():
        p["pivot"] = fit(p["pivot"])
    d = _finish.save(PID, got, np.zeros(3), OUT, True, None, new, places=({n: fit(v) for n, v in joint.items()}, {n: fit(v) for n, v in spots.items()}, STUDS / twin["game_height"]))
    d["game_height"] = STUDS
    file = os.path.join(OUT, PID + ".json")
    for p in d["parts"]:
        if p["name"] in w.glow:
            p["glow_color"] = [int(v) for v in w.glow[p["name"]]]
    json.dump(d, open(file, "w"), indent=1)
    C = np.concatenate([p["V"] for p in boss_crown.crown(1.0)["Ice"]])
    print("its height %.1f units, the crown's middle blade %.1f; in the game %.1f studs, the crown %.1f; most triangles in one part: %s" % (
        hi[2] - lo[2], SIZE, d["game_height"], SIZE * np.ptp(C[:, 2]) / (hi[2] - lo[2]) * d["game_height"], max((p["tris"], p["name"]) for p in d["parts"])))


if __name__ == "__main__":
    save()
