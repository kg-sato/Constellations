"""film_figures (2026-12-28): the characters that we designed for the films, in the MIX look (docs/MIX_LOOK.md; the owner: "If any of the cutscenes has a character you
have designed, make sure its in our new cube like artstyle"): bodies of clean cubes, heads and hands in cubes of half that size, real eyes, stepped tufts and feathers,
finely cut metal. Each one keeps the size, the origin, the names of its parts and the hinges that its film knows, so the films run as they are.

The packs take them from here (setkit's way of building a pack stays):
    import film_figures as FF
    FF.into(T.MODELS, "ForgeSmith", "ForgeArm", "ForgeHammer")
To look at some without building a pack, four views each, qa/film_sets/figures/<Name>.jpg:
    python tools/art/turn.py tools/art/film_figures.py ForgeSmith [PhoenixBird ...]

How one is built: a figure is drawn about 8 high in the creatures' own space (front -Y, up +Z, +X = its left, which is the game's -x), because the pieces of the kit
(beasts_mix/_fine.py) are made for that size, and written k times as large. cubes() = sculpt.py's shapes on a lattice; put() = pieces of the kit; eye() = the real eye of
the creatures; what lies in a part whose name begins with Glow leaves white, the film gives it its colour."""
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "beasts"), os.path.join(HERE, "beasts_mix")]
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import _fine as X  # noqa: E402
import beast_facets as F  # noqa: E402
import blockkit as B  # noqa: E402
import petlight as G  # noqa: E402
import sculpt as V  # noqa: E402
import studlib as L  # noqa: E402

A = np.array
TO = A(((-1, 0, 0), (0, 0, 1), (0, 1, 0)), float)                       # the game's axes <-> these: the same both ways
FIGURES = {}
MOST = 19500                                                            # triangles a mesh may have (Roblox takes 20,000)


def turn(rx=0, ry=0, rz=0):
    return F.turn((rx, ry, rz))


def flat(skin):
    """pieces of the kit as (corners, triangles, colours 0..1, directions), a corner of its own for every face"""
    v, f, c, n = [], [], [], []
    for q, col in zip(skin.q, skin.c):
        q = np.asarray(q, float)
        m = F.normal(q)
        for i in range(1, len(q) - 1):
            if np.linalg.norm(np.cross(q[i] - q[0], q[i + 1] - q[0])) > 1e-9:
                f.append((len(v), len(v) + i, len(v) + i + 1))
        v += list(q)
        c += [np.clip(A(col, float), 0, 255) / 255] * len(q)
        n += [m] * len(q)
    return A(v, float).reshape(-1, 3), A(f, int).reshape(-1, 3), A(c, float).reshape(-1, 3), A(n, float).reshape(-1, 3)


class Figure:
    def __init__(self, name, k, cell, pal, together=True, grow=1.25):
        """k = studs to one unit here; cell = the edge of a body's cube, in units; together = its parts shade each other"""
        self.name, self.k, self.cell, self.pal, self.together, self.grow, self.parts = name, k, cell, pal, together, grow, {}

    def add(self, part, mesh, rot=None, to=(0, 0, 0), size=1.0, flip=False):
        v, f, c, n = mesh
        v, n = v * size, n
        if flip:
            v, n, f = v * (-1, 1, 1), n * (-1, 1, 1), f[:, ::-1]
        if rot is not None:
            v, n = v @ rot.T, n @ rot.T
        self.parts.setdefault(part, []).append((v + to, f, c, n))
        return self

    def put(self, part, *skins, **k):
        for s in skins:
            if len(s.q):
                self.add(part, flat(s), **k)
        return self

    def solid(self, part, shapes, colour, **k):
        """hard pieces of beast_facets (horn, hull, loft, gem) in one colour, or colour = fn(places, directions)"""
        fn = colour if callable(colour) else lambda c, n: np.tile(A(colour, float), (len(c), 1))
        for s in shapes:
            q = F.bare([s]).paint(fn)
            if id(s[1]) in X.TINT:
                q = F.Skin([np.asarray(p).view(X.Kept) for p in q.q], [np.clip(X.lighter(c, t), 0, 255) for c, t in zip(q.c, X.TINT[id(s[1])][1])])
            self.put(part, X.refine(q, 1.0), **k)
        return self

    def cubes(self, draw, cell=None, bound=(5, 5, 7), low=4):
        """draw(h, p) shapes one body with sculpt.py (h.box, h.cap, h.ell, h.cut, h.paint; for s in p.sides(): both sides) -> its mesh"""
        cell = cell or self.cell
        V.BOUND, V.ZLOW = bound, low
        p = L.Pet(self.name, "", 1, {k: V.rich_ramp(c) if not isinstance(c, list) else c for k, c in self.pal.items()})
        p.pitch = p.pitch0 = cell
        p.keep_covered = True
        h = V.sculpt(p, p.part("Body"))
        draw(h, p)
        V.emit_all(p)
        q = p.parts["Body"]
        v = A([tuple(x) for x in q.verts], float)
        return flat(F.Skin([v[list(f)] for f in q.faces], [A(c[:3], float) for c in q.cols]))

    def eye(self, part, glow, mid, look, wide, high, lid, light, pupil="round", fierce=.6, size=1.0, both=True, slant=0.0, moving=None, burn=False):
        """the creatures' real eye (rim, ball, iris, pupil, points of light, two lids) at `mid`, looking along `look`, on both sides. glow = the part its iris goes
        to (None: painted in `light` into part); moving = the part for iris and pupil, when the film moves them; burn = the whole ball glows round the pupil, for eyes that have to be seen from far away"""
        b = F.Beast(self.name, "", 7, 7)
        b.part("Head", None)
        out = X.unit(look)
        r = X.unit(np.cross((0, 0, 1.0), out)) * (1 if np.cross((0, 0, 1.0), out)[0] > 0 else -1)
        u = np.cross(out, r)
        u = u if u[2] > 0 else -u
        a = 2 * math.pi * np.arange(10) / 10
        ring = [A(mid, float) + r * math.cos(t) * wide + u * (math.sin(t) * high + slant * math.cos(t) * wide) for t in a]
        for s, m in (("L", 1), ("R", -1)) if both else (("L" if mid[0] >= 0 else "R", 1),):
            p = b.part("Lid" + s, "Head", "lid")
            q = A(ring) * (m, 1, 1)
            b.put("Lid" + s, F.Skin([q if m > 0 else q[::-1]], [A(lid, float)]))
            p.way = out * (m, 1, 1), A(mid, float) * (m, 1, 1)
        g = b.part("HeadGlow", "Head", "glow", glow=light)
        g.glow = light
        got = X.eyes(b, size, pupil, fierce)
        for _, ring_, at, n in got if burn else ():
            row = lambda q, z, ring_=ring_, at=at, n=n: at + (ring_ - at) * q + n * z * wide                    # noqa: E731
            self.put(glow or part, X.rings([row(.76, -.10), row(.76, .11), row(.60, .16)], [light]))
        for n in b.pet.order:
            q = b.pet.parts[n]
            if q.kind == "lid" or not q.faces:
                continue
            v = A([tuple(x) for x in q.verts], float)
            shine = q.kind == "glow"
            col = [light if shine and not glow else c for c in q.cols]
            to = glow if shine and glow else moving if moving and n.startswith("Eye") else part
            self.put(to, F.Skin([v[list(f)] for f in q.faces], [A(c, float) for c in col]))
        return self

    def hit(self, part, at, way):
        """where a ray from outside against `way` (out of the body) first meets what the part has by now -> (place, direction), None if nowhere"""
        rows = self.parts[part]
        n = np.cumsum([0] + [len(r[0]) for r in rows])
        tree = BVHTree.FromPolygons([tuple(q) for r in rows for q in r[0]], [tuple(int(i) + k for i in t) for r, k in zip(rows, n) for t in r[1]])
        w = X.unit(way)
        p, m, _, _ = tree.ray_cast(Vector(A(at, float) + w * 20), Vector(-w))
        return (A(p), w) if p is not None else None

    def built(self):
        """[[mesh name, corners, triangles, colours, directions]] in the game's axes and studs, with the creatures' soft light"""
        whole = {}
        for part, rows in self.parts.items():
            v, c, n = (np.concatenate([r[i] for r in rows]) for i in (0, 2, 3))
            at = np.cumsum([0] + [len(r[0]) for r in rows])
            f = np.concatenate([r[1] + a for r, a in zip(rows, at)])
            whole[part] = v, f, c, n
        lit = [p for p in whole if not p.startswith("Glow")]
        for group in [lit] if self.together else [[p] for p in lit]:
            if not group:
                continue
            size = np.ptp(np.vstack([whole[p][0] for p in group]), axis=0).max()
            old, most = sum(len(whole[p][1]) for p in group), size / 30
            while True:
                fine = [B.split(whole[p], most) for p in group] if old < 5000 else [whole[p] for p in group]         # fine layers have corners enough for the light
                if old >= 5000:
                    break
                if sum(len(m[1]) for m in fine) <= old * self.grow and max(len(m[1]) for m in fine) <= MOST or most > size:
                    break
                most *= 1.1
            for p, (v, f, c, n), how in zip(group, fine, G.forms(fine, [], size, 1.0)):
                whole[p] = v, f, np.clip(G.paint(c, how), 0, 1), n
        out = []
        for part, (v, f, c, n) in whole.items():
            if part.startswith("Glow"):
                c = np.ones_like(c)
            rows = np.round(np.hstack([v, n, c]), 5)[f.reshape(-1)]
            two, at = np.unique(rows, axis=0, return_inverse=True)
            assert len(f) <= MOST, f"{self.name} {part}: {len(f)} triangles"
            out.append([self.name + ("_" + part if part else ""), two[:, :3] @ TO * self.k, at.reshape(-1, 3), two[:, 6:], two[:, 3:6] @ TO])
        return out


def figure(fn):
    FIGURES[fn.__name__] = fn
    return fn


def smooth():
    """the smooth figures (docs/FORM_LOOK.md) take the place of the cube ones: film_smooth_birds, _men and _sea.py hold def register(FF), which puts them into
    FF.FIGURES by their old names"""
    me = sys.modules[__name__]
    __import__("film_layers").start()
    for m in ("birds", "men", "sea"):
        if os.path.exists(os.path.join(HERE, f"film_smooth_{m}.py")):
            __import__(f"film_smooth_{m}").register(me)


def into(models, *names):
    """puts figures into a pack of setkit"""
    smooth()
    for n in names:
        models[n] = FIGURES[n]


def mirrored(s):
    return X.mirror(s)


# ------------------------------------------------------------------------------------------------ film 7: the smith

LEATHER, HOT = ((74, 26, 30), (138, 62, 44), (206, 118, 72)), (255, 150, 60)
IRON = ((38, 30, 48), (92, 80, 108), (176, 160, 184))
FORGE = dict(skin=(100, 134, 140), skin2=(74, 103, 112), skin3=(128, 166, 172), iron=(74, 62, 88), dark=(40, 28, 44), apron=(126, 56, 42), glove=(100, 46, 40))
SMITH = 12.0                                                            # studs to a unit; his cubes are 3 studs


def upper(f):
    """an upper arm of stone from its joint down, 1.5 long: a gold ring, a crack of fire in it"""
    def draw(h, p):
        h.box((0, 0, -.78), (.52, .52, .98), "skin", rnd=.14, taper=(1.16, 1.16))
        h.box((.5, 0, -.30), (.13, .38, .38), "skin3")
        h.box((0, -.5, -.30), (.38, .13, .38), "skin3")
    return f.cubes(draw)


def fore(f):
    """a forearm from the elbow down, 1.58 to the middle of the fist"""
    def draw(h, p):
        h.box((0, 0, 0), (.55, .55, .52), "skin2", rnd=.2)
        h.box((0, 0, -.75), (.47, .47, .72), "skin", taper=(1.2, 1.2))
    return f.cubes(draw)


def fist(f):
    def draw(h, p):
        h.box((0, 0, 0), (.50, .50, .46), "skin2", rnd=.10)
        for i in range(4):
            h.box((-.375 + .25 * i, -.53, .02 - .03 * (i % 2)), (.12, .14, .36), "skin3")
        h.box((.53, -.22, .06), (.12, .30, .18), "skin3")
    return f.cubes(draw, f.cell / 2)


def bracer(f, part, z, hx, **k):
    f.put(part, X.cuff((-hx, -hx, z - .30), (hx, hx, z + .30), IRON, "gold", .10, .075, stitches=False, buckle=False), **k)
    set_, stone = X.jewel((0, -hx - .12, z), (0, -1, 0), .15, HOT, "gold", 8, long=1.3)
    f.put(part, set_, stone, **k)
    for s in (1, -1):
        set_, stone = X.jewel((s * (hx + .12), 0, z), (s, 0, 0), .12, HOT, "gold", 8)
        f.put(part, set_, stone, **k)


def limb(a, b):
    """the turn that lays an arm, which hangs along -Z, from a to b, its front towards -Y"""
    z = X.unit(A(a, float) - A(b, float))
    x = X.unit(np.cross((0, 1.0, 0), z))
    return np.stack([x, np.cross(z, x), z], 1)


@figure
def ForgeSmith():
    """from the hips up, 60 studs high over the anvil's face, 60 from shoulder to shoulder; a furnace burns in his chest. The right arm is ForgeArm"""
    f = Figure("ForgeSmith", SMITH, .25, FORGE, grow=1.12)

    def body(h, p):
        h.box((0, .05, 1.45), (1.30, .88, 1.62), "skin", rnd=.25, taper=(1.38, 1.22))
        for s in p.sides():
            h.box((.72, -1.02, 2.05), (.62, .25, .50), "skin3", rnd=.12)                   # the chest in two plates
            h.box((.50, -.92, .72), (.37, .14, .25), "skin3")                              # his belly in plates
            h.box((.42, -.90, .22), (.31, .14, .20), "skin2")
            h.box((1.80, 0, 2.38), (.75, .78, .72), "skin", rnd=.25)                       # shoulders
            h.box((1.18, .92, 1.9), (.45, .2, .7), "skin2")                                # and back
        h.cut(V.s_box((0, -1.2, 1.72), (.62, .5, .62)))
        h.paint(V.s_box((0, -.9, 1.72), (.8, .5, .8)), "dark")
        h.box((0, 0, 3.05), (.95, .75, .25), "skin2", rnd=.1)

    def hips(h, p):
        h.box((0, 0, -1.2), (1.25, .86, .92), "apron", taper=(1.06, 1.0))
        for s in p.sides():
            h.box((1.06, -.2, -1.2), (.28, .75, .92), "glove")
    f.add("", f.cubes(body)).add("", f.cubes(hips))
    # the apron: a leather plate with rivets before the hips, two flaps beside it; the belt and its buckle
    f.put("", X.plate((0, -1.02, -.12), (0, -1, 0), (0, 0, -1), .82, 1.95, LEATHER, .11, 0, ridge=False))
    for s in (1, -1):
        f.put("", X.plate((s * 1.42, -.15, -.12), (s, -.1, 0), (0, 0, -1), .60, 1.7, LEATHER, .10, 0, ridge=False))
    f.put("", X.cuff((-1.34, -.92, -.36), (1.34, .92, .12), LEATHER, "gold", .14, .07, stitches=False, buckle=True))
    for s in (1, -1):
        f.put("", X.stud((s * .85, -1.10, -.12), (0, -1, 0), .11, "gold", 8), X.stud((s * 1.12, -1.10, -.12), (0, -1, 0), .11, "gold", 8))
    # the furnace: a round mouth with a heavy rim, bars, fire behind them
    at, out = A((0, -1.10, 1.72)), (0, -1, 0)
    rows, cols = X.turned(at, out, [(-.25, .64), (-.25, .92), (.02, .96), (.10, .88), (.10, .80), (.18, .76), (.18, .66), (.02, .60)], [X.tones(IRON)[0], X.tones(IRON)[1], X.tones("gold")[2], X.tones("gold")[1], X.tones(IRON)[1], X.tones("gold")[2], X.tones("gold")[1], X.tones("gold")[0]], 12)
    f.put("", X.rings(rows, cols, loop=True))
    for i in range(8):
        t = math.pi / 4 * i + math.pi / 8
        f.put("", X.stud(at + (.85 * math.cos(t), -.10, .85 * math.sin(t)), out, .07, "gold", 6))
    for x in (-.32, 0, .32):
        hz = math.sqrt(.64 ** 2 - x * x)
        f.put("", X.beam((x, -1.10, 1.72 - hz), (x, -1.10, 1.72 + hz), (0, -1, 0), (1, 0, 0), .10, .12, X.tones(IRON)[1]))
    f.put("GlowFire", X.rings(*X.turned(at + (0, .16, 0), out, [(0, .62), (.08, .62), (.14, .40)], [(255, 255, 255)] * 2, 12)))
    for s in (1, -1):                                                   # fire in his seams: between the plates of the belly, under the chest, at the shoulders
        for a, z, w in (((.12, -.86, .47), (.86, -.88, .47), .045), ((.2, -.92, 1.02), (1.05, -.98, 1.06), .05), ((1.36, -.98, 1.62), (1.36, -1.02, 2.42), .05), ((1.34, -.62, .5), (1.40, -.70, 1.45), .04)):
            f.put("GlowFire", X.beam(A(a) * (s, 1, 1), A(z) * (s, 1, 1), (0, -1, 0), (0, 0, 1) if abs(a[2] - z[2]) < .2 else (1, 0, 0), .09, 2 * w, (255, 255, 255)))
    # the shoulders: three plates of iron over each other with a gold rim, a boss on top
    for s in (1, -1):
        r = turn(0, s * 14, 0)
        for i, (w, z) in enumerate(((.98, 0), (.86, .17), (.68, .33))):
            f.put("", X.cuff((-w, -w * .98, -.10), (w, w * .98, .10), IRON, "gold" if i != 1 else IRON, .02, .035, stitches=False, buckle=False, rivets=i == 0), rot=r, to=(s * 1.86, 0, 2.86 + z))
            f.put("", X.rings([X.square(A((0, 0, q)), *np.eye(3)[:2], w * e, w * .98 * e, .3 * w) for q, e in ((-.06, 1), (.10, 1), (.16, .92))], [X.tones(IRON)[1], X.tones(IRON)[2]]), rot=r, to=(s * 1.86, 0, 2.86 + z))
        f.put("", *X.jewel((0, 0, .1), (0, 0, 1), .22, HOT, "gold", 8, up=(0, 1, 0)), rot=r, to=(s * 1.92, 0, 3.32))
    f.put("", X.cuff((-1.0, -.86, 2.92), (1.0, .74, 3.24), IRON, "gold", .10, .07, stitches=False, buckle=False))
    # his left arm lies on the anvil
    a, e, w = A((1.95, 0, 2.12)), A((2.46, -.80, .72)), A((1.22, -2.25, .46))
    r = limb(a, e)
    f.add("", upper(f), rot=r, to=a)
    f.put("", X.cuff((-.56, -.56, -.82), (.56, .56, -.52), IRON, "gold", .06, .05, stitches=False, buckle=False), rot=r, to=a)
    r = limb(e, w)
    f.add("", fore(f), rot=r, to=e).add("", fist(f), rot=r, to=e + r @ A((0, 0, -1.72)))
    bracer(f, "", -.86, .50, rot=r, to=e)

    # his head in cubes of half the size: heavy brow, broad nose, cheekbones
    P = A((0, -.25, 4.10))

    def head(h, p):
        h.box((0, -.10, 4.05), (.80, .74, .82), "skin", rnd=.12)
        h.box((0, -.84, 3.92), (.62, .12, .60), "skin")
        for s in p.sides():
            h.box((.62, -.90, 3.86), (.20, .16, .16), "skin3")                              # cheekbones
            h.box((.42, -1.00, 4.52), (.42, .22, .13), "skin2")                             # the brow
            h.box((.13, -1.06, 4.40), (.10, .18, .10), "skin2")
            h.cut(V.s_box((.44, -1.02, 4.19), (.31, .20, .25)))
            h.box((.22, -1.12, 3.86), (.12, .20, .13), "skin3")                             # the wings of his nose
        h.box((0, -1.10, 4.14), (.13, .24, .32), "skin3")
        h.box((0, -1.26, 3.88), (.18, .24, .16), "skin3")
        h.box((0, 0, 3.25), (.62, .55, .3), "skin2")
    f.add("", f.cubes(head, .125))
    f.eye("", "GlowEye", (.44, -.96, 4.19), (.16, -1, -.05), .28, .235, FORGE["skin2"], HOT, "round", .75, burn=True)      # the film lights them: the moment he wakes
    # the helm: iron with bands and rivets, a comb on top, plates over his ears
    f.put("", X.cuff((-.88, -.86, 4.62), (.88, .66, 4.86), IRON, "gold", .09, .06, stitches=False, buckle=False, rivets=False))
    zed = lambda z, q, g=0: X.square(A((0, -.10, z)), *np.eye(3)[:2], .90 * q, .80 * q, .26)                   # noqa: E731
    f.put("", X.rings([zed(4.70, 1), zed(5.02, 1.0), zed(5.30, .86), zed(5.46, .60)], [X.tones(IRON)[1], X.lighter(X.tones(IRON)[1], .12), X.lighter(X.tones(IRON)[1], .25)]))
    for s in (1, -1):
        for y in (-.62, -.1, .42):
            f.put("", X.stud((s * .99, y, 4.74), (s, 0, 0), .07, "gold"))
        f.put("", X.stud((s * .34, -.96 - .05, 4.74), (0, -1, 0), .07, "gold"), X.stud((s * .70, -1.01, 4.74), (0, -1, 0), .07, "gold"))
        f.put("", X.plate((s * .90, -.12, 4.66), (s, 0, 0), (0, 0, -1), .34, .98, IRON, .10, .12))
    comb = [(-.98, 4.86), (-.98, 5.14), (-.70, 5.52), (-.20, 5.72), (.36, 5.66), (.74, 5.30), (.76, 4.90)]
    f.put("", X.rings([[(x * w, y, z) for y, z in A(comb) * (g, 1) + (0, d)] for x, w, g, d in ((-1, .13, 1, 0), (-1, .06, 1.02, .05), (1, .06, 1.02, .05), (1, .13, 1, 0))], [X.tones("gold")[1], X.tones("gold")[2], X.tones("gold")[1]]))
    f.put("", *X.jewel((0, -1.06, 4.92), (0, -1, .1), .15, HOT, "gold", 8, long=1.3))
    # moustache and beard: stepped locks in four rows, gold rings round the two long ones
    grey = [(0, (80, 108, 116)), (.4, (146, 180, 186)), (1, (216, 244, 244))]       # greener than it should look: the light of the film is violet

    def lock(a, b, w, high, tone=1.0, shape="flame"):
        path = F.curve([a, (A(a, float) + b) / 2 + (0, -.10, 0), b], 8)
        f.put("", X.tuft(path, np.tile((0, -1.0, .1), (len(path), 1)), w, high, shape, grey, tone))
    for row, (z, n, w, y, long) in enumerate(((3.30, 4, .40, -.90, 1.60), (3.36, 5, .36, -1.04, 1.22), (3.62, 6, .31, -1.20, .98))):
        for i in range(n):                                              # from below: every row hangs over the one under it, so that all tips are to be seen
            x, odd = (i - (n - 1) / 2) * w, (i + row) % 2
            lock((x, y + .16 * x * x - .08 * odd, z + .10 * abs(x)), (x * .82, y - .10 + .12 * x * x - .08 * odd, z - long + .40 * abs(x) + .10 * odd), w * .60, .24, 1.04 - .14 * odd)
    for s in (1, -1):
        lock((s * .06, -1.44, 3.70), (s * .98, -1.24, 3.12), .23, .28, 1.08)                # the moustache
        lock((s * .80, -.66, 4.02), (s * .82, -.94, 2.86), .24, .28, .92)                   # sideburns
        lock((s * .14, -1.24, 4.52), (s * .98, -.98, 4.78), .15, .22, 1.0)                 # and brows
        f.put("", X.plate((s * .52, 1.00, 3.0), (0, 1, .06), (0, 0, -1), .17, 2.9, LEATHER, .07, 0, ridge=False))                  # the straps of the apron
        f.put("", X.rings(*X.turned((s * .18, -1.06, 2.14), (0, .1, 1), [(-.08, .10), (-.08, .16), (0, .19), (.08, .16), (.08, .10)], [X.tones("gold")[i] for i in (1, 2, 2, 1, 0)], 8), loop=True))
    return f


@figure
def ForgeArm():
    """his right arm in two pieces, each from its joint down: Upper 18 long, Fore 19 to the middle of the fist"""
    f = Figure("ForgeArm", SMITH, .25, FORGE, together=False, grow=1.3)
    f.add("Upper", upper(f))
    f.put("Upper", X.cuff((-.56, -.56, -.82), (.56, .56, -.52), IRON, "gold", .06, .05, stitches=False, buckle=False))
    f.add("Fore", fore(f)).add("Fore", fist(f), to=(0, 0, -1.62))
    bracer(f, "Fore", -.86, .50)
    return f


@figure
def ForgeHammer():
    """its 0 is where the fist holds it; the handle goes up, the head lies along y round (0, 0, 23 studs), 21 long: it strikes with its front"""
    f = Figure("ForgeHammer", SMITH, .25, FORGE, grow=1.4)
    d, m, l = X.tones(LEATHER)
    eight = lambda z, r: X.square(A((0, 0, z)), *np.eye(3)[:2], r, r, r * .55)                                # noqa: E731
    f.put("", X.rings([eight(-.98, .17), eight(1.4, .19)], [m]))
    for i in range(9):                                                  # the grip is wound with leather
        z = -.70 + .17 * i
        f.put("", X.rings([eight(z - .075, .18), eight(z - .05, .22), eight(z + .05, .22), eight(z + .075, .18)], [d, m if i % 2 else l, d]))
    for z in (-.98, 1.05):
        f.put("", X.rings([eight(z - .12, .20), eight(z - .10, .29), eight(z + .10, .29), eight(z + .12, .20)], [X.tones("gold")[0], X.tones("gold")[2], X.tones("gold")[1]]))
    c = A((0, 0, 1.92))
    ex, ez = A((1.0, 0, 0)), A((0, 0, 1.0))
    ring = lambda y, r: X.square(c + (0, y, 0), ex, ez, r, r, .18)                                            # noqa: E731
    di, mi, li = X.tones(IRON)
    f.put("", X.rings([ring(-.50, .56), ring(.50, .56)], [mi]))
    steel = (222, 206, 214)
    for s in (1, -1):
        f.put("", X.rings([ring(s * .34, .50), ring(s * .36, .67), ring(s * .54, .67), ring(s * .56, .50)], [X.tones("gold")[1], X.tones("gold")[2], X.tones("gold")[1]]))
        f.put("", X.rings([ring(s * .54, .55), ring(s * .80, .62), ring(s * .87, .56), ring(s * .89, .50)], [X.lighter(steel, -.22), X.lighter(steel, .3), steel]))
        frame, light = X.panel(c + (s * .56, 0, 0), (s, 0, 0), .27, (255, 255, 255), IRON, "gold", 3)
        f.put("", frame).put("GlowGem", light)
        # the face he strikes with: a gold rim, a sunk plate of dark iron, on it a rune that glows (GlowGem): the core, four rays and four corners, the same
        # from every side, since he holds the hammer now head down, now head up
        f.put("", X.rings([ring(s * .87, .45), ring(s * .93, .43), ring(s * .93, .37), ring(s * .87, .35)], [X.tones("gold")[1], X.tones("gold")[2], X.tones("gold")[1], X.tones("gold")[0]], loop=True))
        f.put("", X.rings([ring(s * .87, .37), ring(s * .90, .37)], [mi]))
        for i in range(-4, 5):
            far = [sorted((abs(i), abs(j))) for j in range(-4, 5)]
            row = [q <= 1 or p == 0 and q > 2 or p > 1 and q == 3 for p, q in far] + [False]
            for a in range(9):
                if row[a] and not (a and row[a - 1]):
                    b = row.index(False, a)
                    f.put("GlowGem", X.rings([[c + (x * .068, s * y, z * .068) for x, z in ((a - 4.5, i - .5), (b - 4.5, i - .5), (b - 4.5, i + .5), (a - 4.5, i + .5))] for y in (.89, .925)], [(255, 255, 255)]))
        for y in (-.42, .42):
            for z in (-.42, .42):
                f.put("", X.stud(c + (s * .67, y * 1.05, z), (s, 0, 0), .07, "gold"))
    f.put("", *X.jewel(c + (0, 0, .58), (0, 0, 1), .22, HOT, "gold", 8, up=(0, 1, 0)))
    return f


# ------------------------------------------------------------------------------------------------ film 8: the phoenix of ice

def tube(rings, p=3.4):
    """a body along y for h.add(): rings = [(y, x, z, wide, high)] (whole widths), its section a square with round corners"""
    q = A(sorted(rings), float)
    top = q[:, 3:].max() / 2 + np.abs(q[:, 1:3]).max() + .1

    def fn(gx, gy, gz):
        at = [np.interp(gy, q[:, 0], q[:, i]) for i in range(1, 5)]
        return (np.abs((gx - at[0]) / at[2] * 2) ** p + np.abs((gz - at[1]) / at[3] * 2) ** p <= 1) & (gy >= q[0, 0]) & (gy <= q[-1, 0])
    return V.s_fn((-top, q[0, 0], -top), (top, q[-1, 0], top), fn)


def hide(rings, y, t, p=3.4):
    """a point on the skin of a tube at y, t = the angle round it (0 = its left, 90 = on top) -> (place, direction)"""
    q = A(sorted(rings), float)
    x, z, w, d = (np.interp(y, q[:, 0], q[:, i]) for i in range(1, 5))
    c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
    r = (abs(c) ** p + abs(s) ** p) ** (-1 / p)
    n = X.unit((np.sign(c) * abs(r * c) ** (p - 1) / w, 0, np.sign(s) * abs(r * s) ** (p - 1) / d))
    return A((x + w / 2 * r * c, y, z + d / 2 * r * s)), X.unit(n + .6 * X.unit((c, 0, s)))


def plume(f, part, at, way, out, long, wide, colours, high=.16, shape="covert", lift=.16, bend=0.0, tone=1.0):
    """one stepped feather that lies on a skin: from `at` along `way`, its free end stands off by lift"""
    at, way, out = A(at, float), X.unit(way), X.unit(out)
    b = at + way * long + out * lift * long
    path = F.curve([at - way * .08 * long, (at + b) / 2 + out * bend * long, b], 6)
    f.put(part, X.tuft(path, np.tile(out, (len(path), 1)), wide, high, shape, colours, tone))


def coat(f, part, rings, step, count, long, wide, colours, high=.16, only=None, first=.4, p=3.4):
    """rows of feathers round a tube, their free ends to the back, like shingles: from the tail to the head, so each row lies over the one behind it"""
    y0, y1 = min(r[0] for r in rings), max(r[0] for r in rings)
    q = A(sorted(rings), float)
    for i, y in enumerate(np.arange(y0 + first * step, y1 - .3 * step, step)):
        n = max(5, int(round(count * np.interp(y, q[:, 0], q[:, 3] + q[:, 4]) / (q[:, 3] + q[:, 4]).max())))
        for k in range(n):
            t = 360 * (k + .5 * (i % 2)) / n
            at, out = hide(rings, y, t, p)
            if only is None or only(at, out):
                c = colours(out)
                plume(f, part, at, (0, 1, 0), out, long, wide, c[0], high, tone=c[1] * (1 - .05 * ((k + i) % 3)))


SKYB, FROSTW, LILAC = [(0, (30, 92, 200)), (.5, (60, 146, 232)), (1, (150, 224, 252))], [(0, (92, 152, 232)), (.5, (158, 206, 250)), (1, (216, 238, 255))], [(0, (128, 116, 226)), (.5, (176, 164, 246)), (1, (232, 224, 255))]
ICEM = ((60, 116, 212), (126, 186, 246), (212, 238, 255))
BIRD = dict(down=(150, 198, 248), blue=(74, 150, 232), pale=(190, 222, 253), lilac=(178, 166, 244), dark=(26, 44, 120))
PHX = 3.2                                                               # studs to a unit


def plumage(out):
    return (SKYB, 1.0) if out[2] > .42 else (LILAC, 1.0) if out[2] < -.80 else (FROSTW, 1.0)


@figure
def PhoenixBird():
    """0 = the middle of its back; it flies towards its front. Neck1..3 and Tail1..4 have their joint at 0 of their own, the head too: the film puts one on the end of
    the other"""
    f = Figure("PhoenixBird", PHX, .3125, BIRD, together=False, grow=1.1)
    k = 1 / PHX
    body = [(-13.5 * k, 0, .7 * k, 5.6 * k, 5.8 * k), (-10 * k, 0, .1 * k, 9 * k, 9.2 * k), (-4.5 * k, 0, -.5 * k, 11.6 * k, 11.4 * k), (1.5 * k, 0, -.5 * k, 11.4 * k, 10.8 * k), (7.5 * k, 0, .1 * k, 8.6 * k, 8 * k), (13 * k, 0, .8 * k, 5 * k, 4.4 * k)]

    def trunk(h, p):
        h.add(tube(body), "down")
        h.paint(V.s_box((0, 0, 3), (4, 4.3, 2.2)), "blue")
        for s in p.sides():
            h.box((.86, 1.0, -1.75), (.42, .52, .62), "pale", rnd=.1)                       # thighs
    f.add("Body", f.cubes(trunk))
    coat(f, "Body", body, .74, 13, 1.12, .46, plumage, only=lambda at, out: out[2] > -.45 or at[1] > -.5)      # the breastplate lies on the bare skin
    for s in (1, -1):                                                   # its feet, drawn in: scales, four toes, claws
        for i in range(3):
            f.put("Body", X.rings(*X.turned((s * .88, 1.3 + .34 * i, -2.36 - .02 * i), (0, 1, .05), [(-.17, .15), (-.15, .23), (.12, .20), (.17, .15)], [(214, 120, 36), (255, 190, 80), (240, 156, 54)], 7)))
        for a, long in ((-26, 1.0), (0, 1.15), (26, 1.0)):
            d = A((s * math.sin(math.radians(a)), math.cos(math.radians(a)), -.12))
            c = A((s * .88, 2.2, -2.42))
            for i in range(2):
                f.put("Body", X.rings(*X.turned(c + d * (.22 + .34 * i), d, [(-.19, .12), (-.16, .17), (.12, .15), (.18, .10)], [(214, 120, 36), (255, 190, 80), (240, 156, 54)], 6)))
            f.solid("Body", [X.horn([c + d * .72, c + d * (.72 + .34 * long), c + d * (.76 + .5 * long) + (0, 0, -.34)], .12)], (72, 58, 120))
    # the breastplate: scales of silver ice in rows, a rim of gold, a stone
    for row, (y, n, w) in enumerate(((-1.0, 5, .46), (-1.75, 5, .46), (-2.5, 4, .44), (-3.2, 3, .42))):
        for i in range(n):
            t = -90 + (i - (n - 1) / 2) * 30
            at, out = hide(body, y, t)
            f.put("Body", X.scale(at + out * .08 + (0, -.1, 0), out + (0, -.10, 0), (0, 1, 0), 1.05, w, ICEM if (i + row) % 2 else ((96, 88, 200), (160, 154, 240), (224, 218, 255)), .10))
    # the neck in three pieces
    for i, (long, w0, w1) in enumerate(((6.6, 7.4, 6.2), (6.2, 6.2, 5.2), (5.8, 5.2, 4.8))):
        part = f"Neck{i + 1}"
        ring = [(-z * k, 0, 0, w * k, w * k) for z, w in ((-2.2, w0 * .72), (0, w0), (long * .55, (w0 + w1) / 2), (long, w1), (long + 1.4, w1 * .8))]
        f.add(part, f.cubes(lambda h, p, r=ring: h.add(tube(r, 3), "down"), .22))
        coat(f, part, ring, .56, 11 - i, .92, .38 - .03 * i, plumage, .14, first=.9, p=3, only=(lambda at, out: out[2] > -.5) if i < 2 else None)
        for s in (34, -34, 0) if i < 2 else (0,):                       # the plate runs up its throat
            for j, y in enumerate((-.05, -.66, -1.27, -1.88)[: 4 - (s != 0)]):
                at, out = hide(ring, y, -90 + s)
                f.put(part, X.scale(at + out * (.08 if i < 2 else .18) + (0, -.1, 0), out, (0, 1, 0), .92, .47 - .06 * i, ICEM if (j + (s != 0)) % 2 == 0 else ((96, 88, 200), (160, 154, 240), (224, 218, 255)), .09))
        if i == 0:
            at, out = hide(ring, -1.35, -90)
            f.put(part, *X.jewel(at + out * .34, out, .30, (255, 176, 60), "gold", 8, up=(0, 1, 0), long=1.4))
    # the head in half cubes: its eyes are pieces of the film's own at 2.18, 1.75, -4.5, round, 1.18 wide, looking 52 degrees outwards
    skull = [(-7.8 * k, 0, 1.5 * k, 3.4 * k, 3.2 * k), (-6.2 * k, 0, 1.5 * k, 4.6 * k, 4.8 * k), (-4.0 * k, 0, 1.4 * k, 5.6 * k, 5.8 * k), (-1.6 * k, 0, 1.0 * k, 5.8 * k, 5.8 * k), (1.4 * k, 0, .3 * k, 4.4 * k, 4.4 * k)]
    look = A((math.sin(math.radians(52)), -math.cos(math.radians(52)), 0))
    spot = A((2.18, -4.5, 1.75)) * k

    def head(h, p):
        h.add(tube(skull, 3), "pale")
        h.paint(V.s_box((0, 0, 1.6), (3, 4, .52)), "blue")
        for s in p.sides():
            h.box((.64, -.72, .18), (.22, .46, .17), "down")                                # cheeks
            h.box((.40, -1.66, .98), (.36, .36, .10), "blue")
            h.cut(V.s_ell(tuple(spot + look * .12), .47))
    f.add("Head", f.cubes(head, .157))
    r, u = A((look[1], -look[0], 0)) * -1, A((0, 0, 1.0))
    for s in (1, -1):
        m = lambda q: q if s > 0 else mirrored(q)                                                               # noqa: E731, B023
        ro = lambda q, z: X.ring_of(12, spot + look * z, r, u, q)                                              # noqa: E731
        f.put("Head", m(X.rings([ro(.40, -.16), ro(.60, -.16), ro(.60, .02), ro(.54, .10), ro(.47, .08), ro(.44, -.02)], [(18, 30, 90), (70, 132, 224), (150, 214, 252), (40, 70, 160), (18, 30, 90), (18, 30, 90)], loop=True)))
        # a stern brow in three stepped feathers, a plate of gold over it, two rows behind the cheek
        for i, (a, z, w) in enumerate((((.30, -1.98, .92), (1.02, -.92, 1.26), .17), ((.50, -1.60, 1.08), (1.16, -.40, 1.40), .19))):
            path = F.curve([A(a), (A(a) + z) / 2 + (.10, -.04, .06), A(z)], 6)
            f.put("Head", m(X.tuft(path, np.tile((.5, -.2, .9), (len(path), 1)), w, .22, "flame", SKYB, 1 + .1 * i)))
        for i, (a, z, w, c) in enumerate((((.78, -.95, .62), (1.34, .82, .95), .26, SKYB), ((.86, -.90, .22), (1.42, .72, .36), .26, LILAC), ((.80, -.85, -.16), (1.22, .55, -.28), .26, FROSTW), ((.62, -.6, -.42), (.90, .55, -.72), .24, FROSTW))):
            path = F.curve([A(a), (A(a) + z) / 2 + (.08, 0, 0), A(z)], 6)
            f.put("Head", m(X.tuft(path, np.tile((1, -.1, .1), (len(path), 1)), w, .20, "flame", c)))
    # the beak: horn of gold in steps, a cere with nostrils at its root, a worn edge
    sect = lambda y, z, w, d: [A((x * w / 2, y, z + q * d / 2)) * k for x, q in ((-1, -.72), (-.7, -1), (.7, -1), (1, -.72), (1, .25), (.42, 1), (-.42, 1), (-1, .25))]          # noqa: E731
    gold = [(246, 150, 44), (255, 186, 70), (255, 208, 96), (255, 226, 130), (255, 240, 180)]
    f.put("Head", X.rings([sect(-7.0, 1.75, 3.2, 2.9), sect(-7.5, 1.78, 3.5, 3.1), sect(-8.3, 1.84, 3.3, 2.9), sect(-8.5, 1.84, 2.8, 2.5)], [(196, 120, 60), (232, 156, 74), (180, 104, 50)]))
    f.put("Head", X.rings([sect(-8.2, 1.86, 2.75, 2.45), sect(-9.6, 1.86, 2.4, 2.25), sect(-11.2, 1.5, 1.6, 1.85), sect(-12.6, .72, .95, 1.4), sect(-13.25, -.35, .34, .7), sect(-13.3, -.85, .12, .3)], gold))
    for s in (1, -1):
        f.put("Head", X.hole(A((s * 1.62, -7.9, 2.3)) * k, (s, -.1, .25), .10, (226, 150, 74)))
    low = lambda y, z, w, d: [A((x * w / 2, y, z + q * d / 2)) * k for x, q in ((-1, 1), (-.8, -.4), (-.4, -1), (.4, -1), (.8, -.4), (1, 1))]                                    # noqa: E731
    f.put("Jaw", X.rings([low(-6.0, 0, 2.4, 1.5), low(-7.8, -.05, 2.6, 1.5), low(-9.8, 0, 1.8, 1.1), low(-11.3, .12, .7, .55)], [(214, 118, 36), (240, 156, 54), (255, 196, 84)]))
    f.put("Jaw", X.rings([[A((x * w, y, z)) * k for x, z in ((-1, .55), (1, .55), (.8, .95), (-.8, .95))] for y, w in ((-6.4, .8), (-9.0, .7), (-10.2, .25))], [(200, 70, 100), (250, 130, 146)]))
    # a diadem of silver ice with a stone; the crest behind it: five stepped feathers, a set stone of light near the end of each
    f.put("Head", X.plate(A((0, -5.9, 4.15)) * k, (0, -.55, 1), (0, -1, -.45), .30, .62, ICEM, .07, .5, ridge=False))
    f.put("Head", *X.jewel(A((0, -6.75, 4.15)) * k, (0, -.6, 1), .13, (255, 176, 60), "gold", 8, long=1.4))
    deep = [(0, (36, 84, 206)), (.45, (64, 160, 236)), (.8, (136, 226, 252)), (1, (226, 252, 255))]
    for x, long, w, up in ((0, 13.5, 1.25, 8.2), (-1.1, 11.4, 1.1, 6.2), (1.1, 11.4, 1.1, 6.2), (-1.9, 8.6, .95, 3.6), (1.9, 8.6, .95, 3.6)):
        a, z = A((x, -3.4, 3.1)) * k, A((x * 2.7, -3.4 + long, 3.1 + up)) * k
        out = X.unit(np.cross(z - a, (1.0, 0, 0)) * -1)
        out = out if out[1] < 0 or out[2] > 0 else -out
        path = F.curve([a, a + (z - a) * .5 + out * .16, z], 8)
        f.put("Crest", X.tuft(path, np.tile(out + (x * .12, 0, 0), (len(path), 1)), w * k, .22, "feather", deep))
        at = a + (z - a) * .84 + out * .15
        set_, stone = X.jewel(at, out, .15 if x == 0 else .125, (255, 255, 255), "gold", 8, up=z - a, long=1.7)
        f.put("Crest", set_).put("GlowCrest", stone)
    # the tail: a fan, then three pieces of long plumes
    def quill(part, x0, y0, z0, x1, y1, z1, w, colours, light=None, tone=1.0):
        a, z = A((x0, y0, z0)) * k, A((x1, y1, z1)) * k
        tilt = A((-.10 * x1, 0, 1.0))
        path = F.curve([a, (a + z) / 2 + (0, 0, .05), z], 8)
        f.put(part, X.tuft(path, np.tile(tilt, (len(path), 1)), w * k / 2, .24, "feather", colours, tone))
        if light:
            set_, stone = X.jewel(a + (z - a) * .84 + A((0, 0, .17)), tilt, w * k * .17, (255, 255, 255), ((44, 38, 120), (88, 78, 190), (170, 170, 255)), 8, up=(0, 1, 0), long=1.7)
            f.put(part, set_).put(light, stone)
    for x, long, w in ((-8.2, 12, 3.6), (8.2, 12, 3.6), (-4.4, 15.4, 3.9), (4.4, 15.4, 3.9), (0, 17.6, 4.2)):
        quill("Tail1", x * .22, -1.5, -.03 * abs(x), x, long, -.10 * abs(x), w, deep, tone=.92)
    for x, long, w in ((-3.4, 8.6, 3.3), (3.4, 8.6, 3.3), (0, 10.2, 3.7)):
        quill("Tail1", x * .3, -2, .85, x, long, .85, w, LILAC)
    flow = [[(0, (74, 74, 196)), (1, (60, 146, 230))], [(0, (56, 128, 224)), (1, (76, 200, 242))], [(0, (64, 176, 236)), (.6, (130, 232, 250)), (1, (236, 254, 255))]]
    for n, (part, long, wide, w) in enumerate((("Tail2", 20, 6.2, 3.7), ("Tail3", 20, 5.4, 3.2), ("Tail4", 19, 4.7, 3.2))):
        for x, more, slim in ((-.52, -2, .66), (.52, -2, .66)):
            quill(part, x * wide * .9, -5.5, -.45, x * wide, long + more, -.45, w * slim, LILAC)
        for x, more in ((-1, 0), (1, 0), (0, 2.5)):
            quill(part, x * wide * .9, -5.5, .06, x * wide, long + more, .06, w * (1.12 if x == 0 else 1), flow[n], "Glow" + part if n else None)
    return f


WRIST, WK = (19, 11), 6.4                                               # from the shoulder, in studs; the film knows it too


@figure
def PhoenixWings():
    """raised like a fan in the plane of x and z, their front to the viewer; 0 is the middle between the shoulders. In turns about (3, 0), Out about (22, 11)"""
    f = Figure("PhoenixWings", WK, .25, BIRD, together=False, grow=1.15)
    k = 1 / WK
    far = [(0, (30, 62, 186)), (.4, (44, 122, 226)), (.8, (92, 206, 248)), (1, (206, 246, 255))]
    near = [(0, (64, 132, 230)), (.5, (140, 210, 252)), (1, (240, 252, 255))]
    for s, side in ((-1, "R"), (1, "L")):                               # +x here is the game's -x: the left wing
        a, b = "In" + side, "Out" + side

        def fan(part, x, z, deg, long, w, y, colours, tip=False, s=s, b=b, tone=1.0):
            c = A((math.cos(math.radians(deg)), math.sin(math.radians(deg))))
            p0, p1 = A((s * (3 + x), y, z)) * k, A((s * (3 + x + c[0] * long), y, z + c[1] * long)) * k
            path = F.curve([p0, (p0 + p1) / 2 + (0, -.05, 0), p1], 8)
            f.put(part, X.tuft(path, np.tile((0, -1.0, 0), (len(path), 1)), w * k / 2, .30, "feather", colours, tone))
            if tip:                                                     # a drop of light in a gold setting near the end of every long feather
                set_, stone = X.jewel(p0 + (p1 - p0) * .84 + (0, -.18, 0), (0, -1, 0), .20, (255, 255, 255), "gold", 8, up=p1 - p0, long=1.8)
                f.put(part, set_).put("Glow" + b, stone)
        for i, (deg, long) in enumerate(((54, 27), (41, 34), (28, 39), (15, 40), (2, 36), (-12, 30))):          # the hand: six long feathers
            fan(b, *WRIST, deg, long, 8.6, 1.1 * i + 1.6, far, True, tone=1 - .06 * (i % 2))
        for i, (deg, long) in enumerate(((46, 15), (31, 18.5), (16, 19.5), (1, 18), (-16, 15))):
            fan(b, *WRIST, deg, long, 6.9, .7 * i - 1.8, near, tone=1 - .05 * (i % 2))
        for i, (deg, long) in enumerate(((50, 8), (30, 9.5), (9, 9.5), (-12, 8))):
            fan(b, *WRIST, deg, long, 5.8, .5 * i - 3.6, LILAC)
        for i, (u, deg, long) in enumerate(((.86, -22, 25), (.66, -34, 23), (.46, -46, 20), (.26, -58, 17), (.08, -70, 14))):   # the arm: they hang down from it
            fan(a, WRIST[0] * u, WRIST[1] * u, deg, long, 7.8, 1.0 * i + 2.0, far, tone=1 - .06 * (i % 2))
            fan(a, WRIST[0] * u, WRIST[1] * u, deg + 3, long * .56, 6.6, .7 * i - 1.6, near, tone=1 - .05 * (i % 2))
            fan(a, WRIST[0] * u, WRIST[1] * u, deg + 6, long * .30, 5.6, .5 * i - 3.2, LILAC)
        # the arm: turned blocks, plates of silver ice over them, gold cuffs, a stone on the wrist
        p0, p1 = A((s * 2.4, 0, -.4)) * k, A((s * (3 + WRIST[0]), 0, WRIST[1])) * k
        r, long = limb(p1, p0), float(np.linalg.norm(p1 - p0))
        f.add(a, f.cubes(lambda h, p, q=long: h.box((0, 0, -q / 2), (.40, .38, q / 2 + .12), "blue", rnd=.1), .2), rot=r, to=p1)
        for i in range(5):
            z = -long * (.96 - .185 * i)
            f.put(a, X.scale((0, -.42, z + .36), (0, -1, -.10), (0, 0, -1), .80, .40 - .015 * i, ICEM, .12), rot=r, to=p1)
        for z in (-long * .94, -.42):
            f.put(a, X.cuff((-.40, -.38, z - .14), (.40, .38, z + .14), ((60, 50, 150), (96, 84, 200), (190, 180, 255)), "gold", .14, .06, stitches=False, buckle=False), rot=r, to=p1)
        f.add(b, f.cubes(lambda h, p: h.box((0, 0, 0), (.50, .45, .50), "down", rnd=.14), .2), to=p1)
        f.put(b, *X.jewel(p1 + (0, -.50, 0), (0, -1, 0), .26, (255, 176, 60), "gold", 8))
        c = p1 + A((s * 6.4, 0, 10.4)) * k
        r2, long2 = limb(c, p1), float(np.linalg.norm(c - p1))
        f.add(b, f.cubes(lambda h, p, q=long2: h.box((0, 0, -q / 2), (.26, .30, q / 2 + .1), "down", rnd=.08, taper=(.7, .8)), .15), rot=r2, to=c)
        f.solid(b, [X.horn([c - (0, 0, .1), c + A((s * .16, -.10, .34)), c + A((s * .10, -.34, .74))], .17)], (188, 224, 252))
    return f


def ball(polar, turned_, r, look=(0, -1, 0)):
    """places on a ball: polar = the angle off the look, turned_ = round it"""
    a, b = np.radians(polar), np.radians(turned_)
    return np.stack([r * np.sin(a) * np.cos(b), -r * np.cos(a), r * np.sin(a) * np.sin(b)], -1)


def eyeball(f, part, glow, at, rot, r, ball_, iris, pupil, ring_=(255, 196, 84), slim=.26, tall=.74, n=24):
    """a round eye that looks along rot's front: a dark ball, a rim, an iris with a star in it, a tall pupil with a thin gold edge. glow = the part of the iris"""
    t = 360 * (np.arange(n) + .5) / n
    at_ = lambda a, q, k=t: ball(np.full(len(k), a) if np.isscalar(a) else a, k, q)                           # noqa: E731
    dark = X.lighter(ball_, -.4)
    how = dict(rot=rot, to=at, size=r)
    f.put(part, X.rings([at_(a, .985) for a in (174, 150, 125, 100, 76, 62)], [ball_]), **how)
    f.put(part, X.rings([at_(66, .97), at_(66, 1.0), at_(62, 1.03), at_(58, 1.012), at_(58, .97)], [ball_, dark, X.lighter(ball_, .35), dark, dark], loop=True), **how)
    f.put(glow or part, X.rings([at_(59, .98), at_(59, 1.0), at_(38, 1.015), at_(20, 1.02), at_(6, 1.02)], [X.lighter(iris, -.25), iris, X.lighter(iris, .35)]), **how)
    star = A([50 if i % 2 else 35 for i in range(n)], float)
    f.put(part, X.rings([at_(star, .98), at_(star, 1.028), at_(20, 1.034), at_(6, 1.034)], [X.lighter(iris, -.45), X.lighter(iris, -.30)]), **how)
    slit = np.degrees(np.arctan(1 / np.sqrt((np.cos(np.radians(t)) / slim) ** 2 + (np.sin(np.radians(t)) / tall) ** 2)))
    f.put(part, X.rings([at_(slit * 1.2, 1.0), at_(slit * 1.2, 1.042), at_(slit * .5, 1.042), at_(slit * .15, 1.042)], [ring_]), **how)
    f.put(part, X.rings([at_(slit, 1.0), at_(slit, 1.054), at_(slit * .5, 1.058), at_(slit * .15, 1.058)], [pupil]), **how)


def sparks(f, part, at, rot, r, spots=((-.30, .40, .19), (.27, -.30, .09))):
    """the points of light on an eyeball()"""
    for x, z, s in spots:
        d = X.unit((x, -math.sqrt(1 - x * x - z * z), z))
        q = X.unit(np.cross((0, 0, 1.0), d))
        f.put(part, X.rings([X.ring_of(8, d * e, q, np.cross(d, q), s * k) for e, k in ((1.0, 1), (1.065, 1), (1.08, .7))], [(255, 255, 255)]), rot=rot, to=at, size=r)


def eyelid(f, part, at, rot, r, colours, start=0, radii=((1.05, 1.10), (1.06, 1.13), (1.07, 1.16))):
    """a lid of three plates over each other round an eyeball(), like the armour of a beetle; its edge has a dark lash. It turns about rot's x; start = where it begins,
    in degrees: 0 = above, 90 = before the ball"""
    hinge = lambda a, b, q: A((q * math.cos(b), -q * math.sin(b) * math.sin(a), q * math.sin(b) * math.cos(a)))          # noqa: E731
    for i, ((a0, a1), (r0, r1)) in enumerate(zip(((0, 66), (52, 124), (112, 180)), radii)):
        a0, a1 = a0 + start, a1 + start
        bs = np.radians(np.linspace(2, 178, 13))
        rows = [[hinge(math.radians(a), b, q) for b in bs] for a, q in ((a0, r0), (a0, r1 - .012), (a0 + 5, r1), (a0 + (a1 - a0) / 3, r1), (a0 + (a1 - a0) * 2 / 3, r1), (a1 - 5, r1), (a1, r1 - .012), (a1, r0), (a0 + (a1 - a0) * 2 / 3, r0), (a0 + (a1 - a0) / 3, r0))]
        q = [A([rows[j][m], rows[j][m + 1], rows[(j + 1) % 10][m + 1], rows[(j + 1) % 10][m]]) for j in range(10) for m in range(12)] + [A([w[0] for w in rows]), A([w[-1] for w in rows][::-1])]
        if sum(np.dot(p[0], np.cross(p[e], p[e + 1])) for p in q for e in range(1, len(p) - 1)) < 0:
            q = [p[::-1] for p in q]
        c = A(colours[i], float)
        tone = [-.3, .3, 0, 0, 0, 0, .3 if i < 2 else -.7, -.75 if i > 1 else -.3, -.5, -.5]
        f.put(part, F.Skin(q, [X.lighter(c, tone[j]) for j in range(10) for _ in range(12)] + [c, c]), rot=rot, to=at, size=r)


@figure
def PhoenixEye():
    """an eye of radius 1 that looks to its front; its lid turns about x: 0 = shut, 158 = open and out of sight in the head"""
    f = Figure("PhoenixEye", 1, .1, BIRD, together=False, grow=1.0)
    eyeball(f, "", None, (0, 0, 0), None, 1, (24, 40, 116), (72, 210, 255), (8, 10, 34))
    sparks(f, "GlowSpark", (0, 0, 0), None, 1)
    eyelid(f, "Lid", (0, 0, 0), None, 1, ((70, 128, 222), (104, 166, 240), (150, 206, 252)))
    return f


# ------------------------------------------------------------------------------------------------ film 15: the giant of the reef

HIDE_, HIDE2, PEARL_ = ((14, 30, 96), (40, 84, 184), (110, 172, 244)), ((22, 54, 140), (66, 126, 218), (150, 208, 252)), ((120, 150, 206), (224, 234, 248), (255, 255, 255))
SEA = dict(hide=(44, 92, 194), hide2=(70, 128, 222), belly=(186, 220, 240), fold=(140, 184, 224), dark=(22, 42, 116), pearl=(236, 242, 250), violet=(138, 92, 222))
GIANT = 12.0


def barnacle(f, part, at, out, r, seed=0):
    """a small volcano of shell with a dark mouth"""
    d = np.random.default_rng(seed)
    col = A((226, 214, 206), float)
    w = X.unit(A(out, float) + d.uniform(-.2, .2, 3))
    f.put(part, X.rings(*X.turned(at, w, [(-r * .5, r * 1.15), (0, r * 1.05), (r * .45, r * .85), (r * .95, r * .55), (r * .90, r * .36), (r * .30, r * .26)], [col * .72, col * .9, col, (255, 250, 240), (120, 92, 110), (56, 38, 70)], 7)))


def branch(f, part, at, out, high, colours, seed=0, n=5):
    """a coral of stepped twigs"""
    d = np.random.default_rng(seed)
    out = X.unit(out)
    side = X.unit(np.cross(out, (0, 1.0, .3)))
    for i in range(n):
        a = (i - (n - 1) / 2) * 24 + d.uniform(-5, 5)
        way = out * math.cos(math.radians(a)) + side * math.sin(math.radians(a)) + A((0, d.uniform(-.25, .25), 0))
        b = A(at, float) + way * high * (1 - .1 * abs(i - (n - 1) / 2) - .08 * (i % 2))
        path = F.curve([A(at, float) - out * .1, (A(at, float) + b) / 2, b], 5)
        up = np.cross(way, side)
        f.put(part, X.tuft(path, np.tile(X.unit(up if np.linalg.norm(up) > .1 else (0, -1, 0)), (len(path), 1)), .13 * high + .02, .16 * high + .03, "slab", colours, 1 - .06 * (i % 2)))


def pipes(f, part, at, out, high, colour, seed=0, n=5):
    """a coral of pipes with dark mouths"""
    d = np.random.default_rng(seed)
    x = X.unit(np.cross(out, (0, 1.0, .2)))
    y = np.cross(X.unit(out), x)
    for i in range(n):
        t = 2 * math.pi * i / max(n - 1, 1)
        p = A(at, float) + (x * math.cos(t) + y * math.sin(t)) * (.20 * high if i else 0)
        w = X.unit(A(out, float) + (x * math.cos(t) + y * math.sin(t)) * (.30 if i else 0))
        g = high * (1.0 if i == 0 else d.uniform(.55, .85))
        r = .11 * high + .02
        c = A(colour, float)
        f.put(part, X.rings(*X.turned(p, w, [(-.1, r * .8), (g * .82, r), (g * .84, r * 1.3), (g, r * 1.3), (g, r * .75), (g * .7, r * .6)], [c * .8, c, X.lighter(c, .25), X.lighter(c, .5), c * .45, c * .3], 7)))


@figure
def LagoonGiant():
    """a sleeper as large as a house, its nose at 36 studs before its middle. Its fins stand like wings in the plane of x and z: In turns about (19, 0, 2), Out about the
    end of In. The lids are domes over the eyes, open as they are here"""
    f = Figure("LagoonGiant", GIANT, .25, SEA, together=False, grow=1.12)
    k = 1 / GIANT
    back = [(-3.0, 0, 0, 1.5, .84), (-2.75, 0, .04, 2.5, 1.42), (-2.17, 0, .125, 3.34, 2.0), (-1.0, 0, .21, 3.84, 2.5), (.5, 0, .21, 3.5, 2.5), (2.17, 0, .125, 2.5, 1.84), (3.67, 0, .04, 1.34, 1.08), (4.67, 0, 0, .76, .68)]
    jaw = [(-2.92, 0, -.37, 1.34, .68), (-2.58, 0, -.42, 2.4, 1.24), (-1.83, 0, -.5, 3.16, 1.68), (-.67, 0, -.54, 3.44, 2.0), (.83, 0, -.5, 3.06, 2.0), (2.5, 0, -.33, 1.84, 1.34), (3.83, 0, -.17, .94, .76)]
    eye_ = A((17, -25, 2.6)) * k

    def cut(lo, hi, cell):
        def draw(h, p):
            part = lambda r: V.s_all(tube(r, 2.9), V.s_box((0, (lo + hi) / 2, 0), (4, (hi - lo) / 2, 4)))      # noqa: E731
            h.add(part(jaw), "belly")
            h.add(part(back), "hide")
            for x in (0, .5, 1.0):                                      # the folds of its throat
                for s in p.sides() if x else (1,):
                    h.paint(V.s_box((x, (lo + hi) / 2, -1.2), (.13, (hi - lo) / 2, .86)), "fold", only="belly")
            if lo > -2:
                return
            for s in p.sides():                                         # the face: a brow over each eye, a cheek, a lip that ends in a smile
                h.box((1.62, -1.70, -.44), (.20, .62, .13), "hide2")
                h.box((.56, -2.96, -.10), (.56, .16, .11), "hide2")                         # the upper lip, a dark line under it, the lower lip
                h.box((1.16, -2.68, -.10), (.22, .34, .11), "hide2")
                h.paint(V.s_box((.7, -2.7, -.28), (.9, .6, .07)), "dark")
                h.box((.50, -2.98, -.46), (.50, .12, .10), "belly")
                h.box((1.04, -2.72, -.46), (.18, .26, .10), "belly")
                h.cut(V.s_ell(tuple(eye_), .70))
            h.box((0, -2.92, .36), (.44, .22, .20), "hide2", rnd=.05)
        return draw
    f.add("Body", f.cubes(cut(-1.5, 4.7, .25), .25, (4.5, 5.5, 4), 4))
    f.add("Body", f.cubes(cut(-3.25, -1.5, .125), .125, (4.5, 5.5, 4), 4))
    for s in (1, -1):                                                   # nostrils, feelers at the chin
        f.put("Body", X.hole((s * .23, -3.17, .36), (s * .2, -1, .1), .085, SEA["hide2"], turn=25 * s))
        for i, (x, y, long) in enumerate(((.42, -2.72, .85), (.78, -2.52, .62))):
            path = F.curve([(s * x, y, -.86), (s * x * 1.05, y - .16, -.86 - long * .5), (s * x * .9, y + .10, -.86 - long)], 6)
            f.put("Body", X.tuft(path, np.tile((0, -1.0, 0), (len(path), 1)), .085, .12, "flame", [(0, (40, 96, 196)), (1, (120, 244, 236))]))
    # the armour of its back: pearl shells along the middle, rows of scales beside them, each row over the one behind it
    f.put("Body", X.plate((0, -2.56, .92), (0, -.75, 1), (0, -1, -.6), .40, .50, PEARL_, .09, .25))
    for i, y in enumerate((3.3, 2.75, 2.2, 1.6, 1.0, .4, -.2, -.8, -1.4, -1.95, -2.45)):
        w = .46 - .035 * max(0, (y + .4)) if y > -1.9 else .38
        for t, metal in ((90, PEARL_), (62, HIDE2), (118, HIDE2), (36, HIDE_ if i % 2 else HIDE2), (144, HIDE_ if i % 2 else HIDE2), (12, HIDE_), (168, HIDE_)):
            if y < -1.7 and t not in (90, 62, 118) or y < -2.2 and t != 90:
                continue
            at, out = hide(back, y, t, 2.9)
            f.put("Body", X.scale(at + out * .07 + (0, -.36, 0), out + A((0, -.16, 0)), (0, 1, 0), .82 if t == 90 else .74, w * (1.0 if t == 90 else .86), metal, .12))
    for x, z, w, metal in ((.74, .66, .24, HIDE2), (.98, .34, .22, HIDE_), (.60, 1.00, .22, HIDE_), (.98, .92, .22, HIDE2), (.84, .06, .18, HIDE2)):          # and on its face, beside the nose
        for s in (1, -1):
            got = f.hit("Body", (s * x, 0, z), (0, -1, 0))
            if got:
                f.put("Body", X.scale(got[0] + (0, -.04, .22), (s * .25, -1, .10), (s * .12, 0, -1), .44, w, metal, .09))
                f.solid("GlowSkin", [F.gem(got[0] + (s * .02, -.15, .02), (0, -1, 0), 4, .045, .03, .05)], (255, 255, 255))
    # what has settled on it while it slept
    for i, (y, t, r) in enumerate(((-1.6, 100, .11), (-1.45, 108, .08), (-1.72, 112, .07), (-.5, 40, .12), (-.35, 47, .08), (-.62, 49, .07), (.7, 132, .12), (.86, 140, .08), (1.8, 76, .10), (1.95, 70, .07), (-2.3, 74, .07), (2.6, 104, .09))):
        at, out = hide(back, y, t, 2.9)
        barnacle(f, "Body", at + out * .13, out, r, i)
    pink, orange, violet = [(0, (196, 50, 104)), (1, (255, 160, 170))], (255, 158, 74), [(0, (104, 62, 200)), (1, (214, 170, 255))]
    for y, t, kind, high in ((-.35, 66, "pink", .62), (.45, 114, "pipes", .56), (.75, 72, "violet", .48), (-.75, 120, "violet", .5), (1.55, 100, "pink", .42), (2.3, 60, "pipes", .34)):
        at, out = hide(back, y, t, 2.9)
        at, out = at + out * .12, X.unit(out + A((0, 0, .7)))
        if kind == "pipes":
            pipes(f, "Body", at, out, high, orange, int(y * 10) + 20)
        else:
            branch(f, "Body", at, out, high, pink if kind == "pink" else violet, int(y * 10) + 30)
    # two lobes before its mouth, as a manta has them, in turned blocks with a pearl end
    for s in (1, -1):
        for a, z, w, d, key in (((13.4, -30, -1.6), (14.6, -40, -4.6), .21, .15, "hide2"), ((14.6, -39.4, -4.4), (11.4, -45, -6.9), .17, .12, "pearl")):
            a, z = A(a) * k * (s, 1, 1), A(z) * k * (s, 1, 1)
            r, long = limb(z, a), float(np.linalg.norm(z - a))
            f.add("Body", f.cubes(lambda h, p, q=long, w=w, d=d, key=key: h.box((0, 0, -q / 2), (w, d, q / 2 + .08), key, rnd=.05), .125), rot=r, to=z)
        # the eye; over it a heavy brow of two turned blocks with a shell on each
        turn_ = turn(0, 0, 42 * s)
        for at, half, rot in (((1.36, -2.42, .98), (.52, .30, .14), turn(8, s * 16, s * 34)), ((1.86, -1.72, .90), (.30, .34, .13), turn(4, s * 24, s * 52))):
            at = A(at) * (s, 1, 1)
            f.add("Body", f.cubes(lambda h, p, q=half: h.box((0, 0, 0), q, "hide2", rnd=.05), .125), rot=rot, to=at)
            f.put("Body", X.plate((0, half[1] * .86, half[2] + .04), (0, 0, 1), (0, -1, 0), half[0] * .84, half[1] * 1.72, PEARL_, .08, .0, ridge=False), rot=rot, to=at)
        side, at = "L" if s > 0 else "R", eye_ * (s, 1, 1)
        eyeball(f, "Body", "GlowEye" + side, at, turn_, .567, (16, 22, 66), (255, 190, 70), (10, 10, 34), slim=.30, tall=.80)
        sparks(f, "Body", at, turn_, .567)
        eyelid(f, "Lid" + side, at, turn_, .567, (SEA["hide"], SEA["hide2"], (104, 164, 240)), -90, ((1.12, 1.17), (1.13, 1.20), (1.14, 1.23)))
        ro = lambda q, y: A([(q * math.cos(t), y, q * math.sin(t)) for t in 2 * math.pi * (np.arange(14) + .5) / 14])          # noqa: E731
        f.put("Body", X.rings([ro(.74, .30), ro(.90, .24), ro(.90, -.02), ro(.84, -.12), ro(.76, -.10), ro(.72, .02)], [PEARL_[0], PEARL_[1], PEARL_[2], PEARL_[1], PEARL_[0], PEARL_[0]], loop=True), rot=turn_, to=at)
        for t in (150, 185, 330, 355):
            q = A((.92 * math.cos(math.radians(t)), .06, .92 * math.sin(math.radians(t))))
            barnacle(f, "Body", at + turn_ @ q, turn_ @ X.unit(q + (0, -.5, 0)), .07, t)
        # the fins: a strong bone, five broad fingers in steps, a knee in each; windows of light in them
        def finger(part, p0, p1, w0, w1, colours, shape, y, tone, s=s):
            path = F.curve([p0, (p0 + p1) / 2 + (0, -.05, 0), p1], 8)
            f.put(part, X.tuft(path, np.tile((0, -1.0, 0), (len(path), 1)), w0, .22, shape, colours, tone))
        for i, (deg, far) in enumerate(((32, 46), (18, 44), (4, 38), (-10, 32), (-25, 24))):
            a, b = math.radians(deg), math.radians(deg + (8 if i == 0 else 3))
            p0 = A((s * 17, 1.1 * i, 7 - 3.6 * i)) * k
            p1 = p0 + 30 * k * A((s * math.cos(a), 0, math.sin(a)))
            p2 = p1 + far * k * A((s * math.cos(b), 0, math.sin(b)))
            dir_, dir2 = X.unit(p1 - p0), X.unit(p2 - p1)
            deep, light = ([(0, (22, 44, 134)), (1, (44, 118, 208))], [(0, (44, 118, 208)), (.6, (76, 200, 226)), (1, (170, 255, 240))]) if i % 2 == 0 else ([(0, (40, 40, 146)), (1, (76, 84, 216))], [(0, (76, 84, 216)), (.6, (136, 132, 246)), (1, (214, 208, 255))])
            finger("In" + side, p0 - dir_ * .12, p1 + dir_ * .16, .50 if i else .55, .4, deep, ((0, .8, .9), (.5, .92, 1), (1, 1, 1)), 0, 1.0)
            finger("Out" + side, p1 - dir2 * .14, p2 + dir2 * .06, .66 if i else .50, .3, light, ((0, .74, 1), (.4, .92, .9), (.74, .86, .7), (1, .42, .4)), 0, 1.0)
            for part, p, q in (("In", p0 + (p1 - p0) * .70, .21), ("Out", p1 + (p2 - p1) * .30, .22), ("Out", p1 + (p2 - p1) * .66, .17)):
                frame, glow = X.panel(p + (0, -.42 if part == "In" else -.37, 0), (0, -1, 0), q, (255, 255, 255), "night", ((40, 100, 170), (110, 220, 230), (210, 255, 250)), i + 3, up=dir_, long=1.5)
                f.put(part + side, frame).put("Glow" + part + side, glow)
        for part, a, z, w in (("In", (15, -1.6, 10), (43.4, -1.6, 28.2), .25), ("Out", (43.4, -1.6, 28.2), (76, -1.6, 56.6), .25)):
            a, z = A(a) * k * (s, 1, 1), A(z) * k * (s, 1, 1)
            r, long = limb(z, a), float(np.linalg.norm(z - a))
            f.add(part + side, f.cubes(lambda h, p, q=long, w=w, o=part == "Out": h.box((0, 0, -q / 2), (w, w, q / 2 + .1), "hide2", rnd=.06, taper=(.55, .55) if o else (.9, .9)), .125), rot=r, to=z)
            for i in range(5 if part == "In" else 6):
                u = (i + .5) / (5 if part == "In" else 6)
                g = w * (1 - .4 * u if part == "Out" else 1)
                f.put(part + side, X.plate((0, -g - .04, -long * (1 - u) + long * .10), (0, -1, 0), (0, 0, -1), g * 1.05, long * .21, PEARL_ if i % 2 else HIDE2, .07, .14, rivets=False), rot=r, to=z)
        at = A((43.4 * s, -1.6, 28.2)) * k
        f.put("In" + side, *X.jewel(at + (0, -.30, 0), (0, -1, 0), .15, (120, 250, 240), "gold", 8))
        d = np.random.default_rng(15 + s)
        for i in range(10):                                             # stars on its skin
            y, t = d.uniform(-2.1, 1.0), d.uniform(16, 74)
            p, out = hide(back, y, t, 2.9)
            f.solid("GlowSkin", [F.gem((p + out * .24) * (s, 1, 1), out * (s, 1, 1), 4, d.choice([.05, .07, .10]), .03, .05)], (255, 255, 255))
    # its tail: broad stepped blades
    for a, far, w in ((90, 1.0, .46), (62, 1.06, .42), (118, 1.06, .42), (-90, .8, .40), (-60, .84, .38), (-120, .84, .38)):
        t = math.radians(a)
        p0, p1 = A((0, 4.3, 0)), A((2.17 * math.cos(t) * far, 6.2, 2.0 * math.sin(t) * far))
        path = F.curve([p0, (p0 + p1) / 2 + A((math.cos(t), 0, math.sin(t))) * -.12, p1], 8)
        f.put("Body", X.tuft(path, np.tile((-math.sin(t), 0, math.cos(t)), (len(path), 1)), w, .20, "feather", [(0, (30, 66, 170)), (.6, (62, 160, 224)), (1, (160, 252, 240))]))
    return f


def finger_wing(f, part, s, joint, bones, rows, thick, far, near):
    """a wing that lies flat, its front edge towards the front: rows = [(root along the arm 0..1, degrees back from straight out, length, half width, colours, height)]"""
    j = A(joint) * (s, 1, 1)
    e = j + A(bones) * (s, 1, 1)
    for u, deg, long, wide, colours, z in rows:
        c = A((s * math.cos(math.radians(deg)), math.sin(math.radians(deg)), 0))
        p0 = j + (e - j) * u + (0, 0, z)
        p1 = p0 + c * long + (0, 0, -.10 * long * abs(c[0]))
        path = F.curve([p0, (p0 + p1) / 2 + (0, 0, .03 * long), p1], 6)
        f.put(part, X.tuft(path, np.tile((0, 0, 1.0), (len(path), 1)), wide, thick, "feather", colours))
    return j, e


# ------------------------------------------------------------------------------------------------ film 10: the ravens

INK = [(0, (30, 24, 50)), (.6, (54, 44, 84)), (1, (112, 94, 160))]
INK2 = [(0, (44, 36, 72)), (.6, (78, 64, 118)), (1, (156, 134, 206))]
RAVEN = dict(coal=(52, 44, 80), sheen=(74, 62, 112), dark=(26, 20, 40), beak=(112, 100, 142))
BEAK_ = [(84, 74, 112), (112, 102, 146), (150, 140, 186), (190, 182, 218)]
RVK = .5


def raven_body(f, fine):
    """the trunk of a raven in cubes, feathers in rows, a fan of a tail, 1 unit = half a stud"""
    k = 1 / RVK
    rings = [(-1.10 * k, 0, .13 * k, .50 * k, .50 * k), (-.62 * k, 0, .06 * k, .76 * k, .74 * k), (0, 0, -.03 * k, .92 * k, .84 * k), (.52 * k, 0, .0, .76 * k, .66 * k), (1.0 * k, 0, .06 * k, .40 * k, .34 * k)]
    f.add("", f.cubes(lambda h, p: h.add(tube(rings, 3), "coal"), .28 if not fine else .20))
    if fine:
        coat(f, "", rings, .66, 7, .96, .40, lambda out: (INK if out[2] > .1 else INK2, 1.0), .13, only=lambda at, out: at[1] > -1.4)
        for i in range(3):                                              # the ruffled breast
            for x in (-.34, .34) if i % 2 else (-.6, 0, .6):
                plume(f, "", (x, -1.05 + .36 * i, -.62 - .10 * i), (0, .55, -.8), (0, -.8, -.5), .72, .24, INK2, .14, "tuft", .12)
    for i, a in enumerate((-24, 24, -12, 12, 0) if fine else (-18, 18, 0)):
        t = math.radians(a)
        p0, p1 = A((.10 * math.sin(t), .74 * k, .06 * k + .03 * i)), A((1.28 * k * math.sin(t), .74 * k + 1.28 * k * math.cos(t), -.02 * k + .04 * i))
        path = F.curve([p0, (p0 + p1) / 2, p1], 6)
        f.put("", X.tuft(path, np.tile((-.2 * math.sin(t), 0, 1), (len(path), 1)), .24 if fine else .30, .13, "feather", INK if i % 2 else INK2))


def beak_(f, part, at, long, w, high):
    """a strong black beak in two halves, bristles at its root"""
    at = A(at, float)
    sect = lambda y, z, a, b: [at + (x * a / 2, y, z + q * b / 2) for x, q in ((-1, -1), (1, -1), (1, .1), (.45, 1), (-.45, 1), (-1, .1))]          # noqa: E731
    f.put(part, X.rings([sect(.12, .02, w * 1.12, high * 1.05), sect(-.05 * long, .02, w * 1.12, high * 1.05), sect(-.12 * long, .02, w * .96, high * .92), sect(-.60 * long, .0, w * .66, high * .78), sect(-.90 * long, -high * .22, w * .30, high * .50), sect(-long, -high * .52, w * .10, high * .20)],
                        [BEAK_[0], BEAK_[1], BEAK_[1], BEAK_[2], BEAK_[3]]))
    f.put(part, X.rings([sect(.10, -high * .72, w * .84, high * .40), sect(-.45 * long, -high * .70, w * .66, high * .34), sect(-.80 * long, -high * .62, w * .22, high * .16)], [BEAK_[0], BEAK_[1]]))


@figure
def RavensRaven():
    """one of the flock: 3.6 long, 6.4 from tip to tip; the shoulders of its wings at .28, .16, -.05"""
    f = Figure("RavensRaven", RVK, .23, RAVEN, together=False, grow=1.0)
    raven_body(f, False)
    X.LEAN[0] = 2

    def head(h, p):
        h.box((0, -2.18, .32), (.40, .46, .38), "sheen", rnd=.05)
    f.add("", f.cubes(head, .2))
    beak_(f, "", (0, -2.60, .26), 1.55, .42, .42)
    for s in (1, -1):
        f.put("GlowEye", X.rings([X.ring_of(6, A((s * q, -2.40, .46)), A((0, 1.0, 0)), A((0, 0, 1.0)), r * 1.1, r) for q, r in ((.40, .17), (.50, .17), (.53, .11))], [(255, 255, 255)]))
        part = "WingL" if s > 0 else "WingR"
        finger_wing(f, part, s, (.50, -.10, .32), (2.3, -.75, .06), [(1.0, 4, 3.1, .34, INK2, 0), (.96, 22, 3.0, .34, INK, .05), (.86, 42, 2.7, .38, INK2, .10), (.56, 62, 2.3, .44, INK, .14), (.18, 82, 1.9, .48, INK2, .18), (.0, -14, 2.7, .30, INK, .28)], .15, INK, INK2)
    X.LEAN[0] = 0
    return f


@figure
def RavensThief():
    """the one with the tuft, for close by: its head turns by itself about (0, .1, -.62), its wings have three rows of feathers"""
    f = Figure("RavensThief", RVK, .16, RAVEN, together=False, grow=1.1)
    X.LEAN[0] = 1                                                       # 42 ravens fly beside it
    raven_body(f, True)

    def head(h, p):
        h.box((0, -2.04, .50), (.46, .60, .48), "sheen", rnd=.10)
        h.box((0, -2.0, .92), (.30, .44, .10), "coal")
        h.box((0, -1.5, .30), (.44, .30, .44), "coal")
        for s in p.sides():
            h.cut(V.s_box((.52, -2.42, .70), (.10, .28, .20)))
    f.add("Head", f.cubes(head, .15))
    beak_(f, "Head", (0, -2.60, .38), 1.86, .56, .58)
    for s in (1, -1):
        f.put("Head", X.hole((s * .26, -2.86, .50), (s, -.3, .3), .07, BEAK_[1]))
        for i in range(3):                                              # bristles over the root of the beak
            plume(f, "Head", (s * (.10 + .13 * i), -2.48, .74 - .10 * i), (s * .2, -1, -.10), (s * .3, 0, 1), .62, .09, INK2, .09, "flame", .10)
        for i, (y, z, long, w) in enumerate(((-1.72, .20, 1.0, .24), (-1.90, -.02, .95, .24), (-1.55, .52, .95, .24), (-1.70, -.24, .85, .24))):   # its throat and nape
            plume(f, "Head", (s * .42, y, z), (s * .15, 1, -.35), (s, 0, .1), long, w, INK if i % 2 else INK2, .13, "tuft", .10)
    f.eye("Head", "GlowEye", (.475, -2.42, .70), (1, -.42, .04), .20, .185, RAVEN["sheen"], (240, 96, 255), "round", .35)
    for i, (x, long, up) in enumerate(((-.24, 1.35, .95), (.24, 1.35, .95), (-.12, 1.6, 1.25), (.12, 1.6, 1.25), (0, 1.75, 1.55))):          # the tuft
        a, z = A((x, -1.95 + .04 * i, .96)), A((x * 2.6, -1.95 + long * .72, .96 + up))
        out = X.unit(np.cross(z - a, (1.0, 0, 0)))
        out = -out if out[1] > 0 else out
        path = F.curve([a, (a + z) / 2 + out * .12, z], 6)
        f.put("Head", X.tuft(path, np.tile(out, (len(path), 1)), .13, .14, "flame", INK2 if i % 2 else INK))
    f.put("Head", X.jewel((0, -2.30, 1.02), (0, -.5, 1), .10, (214, 80, 240), "silver", 8, up=(0, 1, 0))[0], X.jewel((0, -2.30, 1.02), (0, -.5, 1), .10, (214, 80, 240), "silver", 8, up=(0, 1, 0))[1])
    for s in (1, -1):
        part = "WingL" if s > 0 else "WingR"
        far = [(1.0, 2, 3.45, .36, INK2, 0), (.97, 16, 3.45, .36, INK, .05), (.94, 30, 3.2, .36, INK2, .10), (.86, 46, 2.8, .38, INK, .14), (.68, 60, 2.4, .40, INK2, .18), (.46, 74, 2.2, .42, INK, .21), (.24, 86, 2.05, .42, INK2, .24), (.05, 94, 1.9, .42, INK, .27)]
        near = [(.98, 8, 1.7, .30, INK, .26), (.90, 28, 1.6, .32, INK2, .29), (.74, 48, 1.4, .34, INK, .32), (.52, 66, 1.25, .36, INK2, .34), (.28, 80, 1.15, .36, INK, .36), (.06, 92, 1.05, .36, INK2, .38)]
        j, e = finger_wing(f, part, s, (.60, -.10, .40), (2.5, -.80, .06), far + near, .13, INK, INK2)
        r = limb(e, j)
        long = float(np.linalg.norm(e - j))
        f.add(part, f.cubes(lambda h, p, q=long: h.box((0, 0, -q / 2), (.20, .20, q / 2 + .1), "sheen", rnd=.04, taper=(.7, .7)), .1), rot=r, to=e + (0, 0, .36))
        for i in range(2):                                              # its thin legs: scales, a spur, three toes with claws
            f.put("Legs", X.rings(*X.turned((s * .43, .20 + .03 * i, -.98 - .36 * i), (0, 0, 1), [(-.18, .07), (-.15, .11), (.13, .10), (.18, .07)], [BEAK_[0], BEAK_[2], BEAK_[1]], 5)))
        for a in (-28, 0, 28, 180):
            d = A((s * math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
            c = A((s * .43, .16, -1.66))
            f.put("Legs", X.rings(*X.turned(c + d * .24, d, [(-.24, .08), (.16, .075)], [BEAK_[2]], 5)))
            f.solid("Legs", [X.horn([c + d * .38, c + d * .54 + (0, 0, .01), c + d * .64 + (0, 0, -.09)], .06)], (40, 34, 62))
    X.LEAN[0] = 0
    return f


@figure
def RavensEyes():
    """a pair of eyes in the dark that look to their front; the film opens them by their height"""
    f = Figure("RavensEyes", 1, .1, RAVEN, together=False, grow=1.0)
    t = 2 * math.pi * np.arange(14) / 14
    for s in (1, -1):
        ring = lambda k, y, w=.62, h=.40, dx=0.0: A([(s * (.92 + dx + w * k * math.cos(a)), y, h * k * math.sin(a) * (1 - .30 * math.cos(a) ** 2) + .13 * math.cos(a) * k) for a in t])      # noqa: E731, B023
        f.put("GlowEyes", X.rings([ring(1, .05), ring(1, -.03), ring(.90, -.05), ring(.72, -.05), ring(.66, -.02), ring(.66, .05)], [(255, 255, 255)], loop=True))
        iris = [A((s * (.92 + .30 * q * math.cos(a)), y, .30 * q * math.sin(a))) for y, q in ((.05, 1), (-.05, 1), (-.05, .52), (.05, .52)) for a in t]
        f.put("GlowEyes", X.rings([iris[i:i + 14] for i in range(0, 56, 14)], [(255, 255, 255)], loop=True))
    return f


# ------------------------------------------------------------------------------------------------ the small ones: the fish of film 15, the birds of CALL THEM BACK

@figure
def LagoonFry():
    """a small fish, 4 long: orange with white bands, fins in steps"""
    f = Figure("LagoonFry", .55, .23, dict(fish=(255, 150, 62), light=(255, 206, 110), white=(248, 250, 255), dark=(70, 36, 72)), grow=1.05)
    rings = [(-2.5, 0, .05, 1.1, 1.2), (-2.1, 0, .05, 1.9, 2.3), (-1.0, 0, 0, 2.6, 3.5), (.4, 0, 0, 2.4, 3.3), (1.6, 0, 0, 1.5, 2.1), (2.4, 0, 0, .8, 1.3)]

    def body(h, p):
        h.add(tube(rings, 4), "fish")
        h.paint(V.s_box((0, -.2, -1.5), (2, 2.9, .75)), "light")
        for y, w in ((-.75, .23), (1.15, .2)):
            h.paint(V.s_box((0, y, 0), (2, w, 3)), "white")
            for e in (-1, 1):
                h.paint(V.s_box((0, y + e * (w + .10), 0), (2, .08, 3)), "dark")
        h.box((0, -2.55, -.18), (.34, .16, .12), "light")
        h.box((0, -2.50, -.44), (.28, .14, .10), "fish")
        for s in p.sides():
            h.cut(V.s_box((1.42, -1.5, .46), (.36, .56, .60)))
    f.add("", f.cubes(body, .27, (4, 5, 4), 4))
    fin = [(0, (214, 60, 60)), (.6, (246, 104, 84)), (1, (255, 214, 170))]
    for a, long, w in ((62, 1.7, .34), (36, 1.9, .36), (0, 1.5, .34), (-36, 1.9, .36), (-62, 1.7, .34)):
        plume(f, "", (0, 2.2, .1 * np.sign(a)), (0, math.cos(math.radians(a)), math.sin(math.radians(a))), (1, 0, 0), long, w, fin, .16, "feather", 0)
    for i, (y, z, a, long) in enumerate(((-.7, 1.6, 66, 1.2), (-.2, 1.7, 52, 1.3), (.35, 1.6, 38, 1.2), (.8, 1.35, 26, 1.0))):
        plume(f, "", (0, y, z - .1), (0, math.cos(math.radians(a)), math.sin(math.radians(a))), (1, 0, 0), long, .28, fin, .16, "feather", 0)
    for s in (1, -1):
        for i, a in enumerate((-8, -34, -60)):
            plume(f, "", (s * 1.2, -.35 + .12 * i, -.5 - .16 * i), (s * .75, .7, math.sin(math.radians(a))), (s * .4, -.7, .3), 1.15, .24, fin, .13, "feather", 0)
        plume(f, "", (s * .3, .2, -1.6), (s * .2, .7, -1), (s, 0, 0), .9, .22, fin, .13, "feather", 0)
    f.eye("", None, (1.17, -1.50, .46), (1, -.42, .06), .40, .40, (255, 170, 84), (74, 196, 232), "round", .15)
    return f


@figure
def HomeBird():
    """a white bird, 5 across: its wings are parts of their own, L on its left and R on its right, and turn about its middle"""
    f = Figure("HomeBird", .5, .23, dict(white=(250, 250, 252), grey=(196, 210, 232), pale=(232, 238, 248)), together=False, grow=1.05)
    white, grey = [(0, (206, 218, 238)), (.5, (238, 243, 252)), (1, (255, 255, 255))], [(0, (150, 172, 210)), (.6, (190, 206, 234)), (1, (70, 78, 112))]
    rings = [(-1.7, 0, .30, 1.0, 1.0), (-.9, 0, .06, 1.7, 1.6), (.4, 0, -.05, 1.8, 1.6), (1.6, 0, .10, 1.2, 1.0), (2.3, 0, .16, .7, .5)]

    def body(h, p):
        h.add(tube(rings, 3), "white")
        h.paint(V.s_box((0, .4, 1.0), (.7, 1.4, .55)), "grey")
        h.box((0, -2.05, .98), (.62, .66, .62), "white", rnd=.12)
        h.box((0, -1.6, .5), (.52, .4, .4), "white")
        h.paint(V.s_box((0, -1.7, 1.55), (.5, .5, .2)), "pale")
    f.add("", f.cubes(body, .2))
    gold = [(236, 140, 40), (255, 186, 66), (255, 216, 120), (232, 90, 60)]
    sect = lambda y, z, a, b: [A((x * a / 2, y, z + q * b / 2)) for x, q in ((-1, -1), (1, -1), (1, .2), (.4, 1), (-.4, 1), (-1, .2))]          # noqa: E731
    f.put("", X.rings([sect(-2.6, .86, .56, .46), sect(-2.8, .86, .56, .46), sect(-3.3, .84, .36, .36), sect(-3.62, .72, .14, .26), sect(-3.70, .62, .06, .10)], gold[:3] + gold[3:]))
    f.eye("", None, (.625, -2.28, 1.12), (1, -.45, .02), .20, .19, (214, 224, 242), (84, 150, 240), "round", .2)
    for i, a in enumerate((-22, 22, -10, 10, 0)):
        t = math.radians(a)
        plume(f, "", (.12 * np.sign(a), 1.9, .16 + .04 * i), (math.sin(t), math.cos(t), -.05), (0, 0, 1), 1.55, .27, white if i % 2 else grey, .13, "feather", .02)
    for s in (1, -1):                                                   # its feet, drawn in
        f.put("", X.rings(*X.turned((s * .36, .7, -.92), (0, 1, .1), [(-.34, .07), (-.30, .11), (.24, .10), (.34, .07)], gold[:3], 6)))
        plume(f, "", (s * .36, .9, -.94), (0, 1, .02), (0, 0, -1), .62, .20, [(0, gold[0]), (1, gold[1])], .10, "covert", 0)
        part = "R" if s > 0 else "L"                                    # L is the one at the game's +x
        far = [(1.0, 6, 1.9, .30, grey, 0), (.96, 24, 1.9, .30, grey, .05), (.86, 42, 1.75, .32, grey, .09), (.64, 60, 1.6, .34, white, .13), (.40, 76, 1.5, .36, white, .16), (.14, 88, 1.4, .36, white, .19)]
        near = [(.96, 16, 1.05, .28, white, .22), (.72, 44, .95, .30, white, .25), (.42, 68, .9, .32, white, .28), (.12, 84, .85, .32, white, .31)]
        j, e = finger_wing(f, part, s, (.72, -.30, .22), (2.2, -.35, .05), far + near, .12, grey, white)
        r, long = limb(e, j), float(np.linalg.norm(e - j))
        f.add(part, f.cubes(lambda h, p, q=long: h.box((0, 0, -q / 2), (.19, .19, q / 2 + .1), "white", rnd=.04, taper=(.7, .7)), .1), rot=r, to=e + (0, 0, .26))
    return f


# ------------------------------------------------------------------------------------------------ film 6: the small star and the stars of the drawing

def star_body(f, colours, core, fine=True):
    """2 studs wide, front and back alike: five stepped arms round a cut heart"""
    k = 4.0
    X.LEAN[0] = 0 if fine else 2
    for i in range(5):
        t = 2 * math.pi * i / 5
        d = A((math.sin(t), 0, math.cos(t)))
        for s in (-1, 1):                                               # two halves, so that it is as thick behind as before
            path = F.curve([d * .10 * k, d * .55 * k, d * 1.0 * k], 6)
            arm = X.tuft(path, np.tile((0, float(s), 0), (len(path), 1)), .40 * k, .27 * k / 1.35, ((0, .92, 1), (.35, .86, .92), (.6, .60, .66), (.8, .40, .48), (1, .2, .3)), colours)
            for q in arm.q:                                             # tuft() bends a lock outwards: straight again, and flat where the halves meet
                q[:, 1] -= s * .09 * k * np.sin(math.pi * np.clip((q @ d / k - .10) / .90, 0, 1))
                q[:, 1] = s * np.maximum(s * q[:, 1], -.02)
            f.put("", arm)
    X.LEAN[0] = 0
    t = 2 * math.pi * (np.arange(10)) / 10
    ro = lambda q, y: A([(math.sin(a) * k * q, y * k, math.cos(a) * k * q) for j, a in enumerate(t)])          # noqa: E731
    f.put("", X.rings([ro(.34, .46), ro(.46, .34), ro(.51, .10), ro(.51, -.10), ro(.46, -.34), ro(.34, -.46)], [X.lighter(core, .15), core, core, core, X.lighter(core, .15)]))


GOLDEN = [(0, (244, 160, 36)), (.5, (255, 200, 62)), (1, (255, 240, 160))]


@figure
def StarsStar():
    """a star he has touched"""
    f = Figure("StarsStar", .25, .2, {}, grow=1.0)
    star_body(f, GOLDEN, (255, 206, 72), False)
    return f


@figure
def StarsStarDim():
    """a star he has not touched yet"""
    f = Figure("StarsStarDim", .25, .2, {}, grow=1.0)
    star_body(f, [(0, (44, 40, 108)), (.5, (66, 60, 146)), (1, (112, 104, 206))], (70, 64, 152), False)
    return f


@figure
def StarsGuide():
    """the small star he runs after, 2 studs wide; its face looks to its front. The film shows Eyes, or Shut when it laughs"""
    f = Figure("StarsGuide", .25, .2, {}, together=False, grow=1.2)
    star_body(f, GOLDEN, (255, 206, 72))
    y = -.46 * 4
    ro = lambda x, z, q, w, h, n=12: A([(x + w * math.cos(a), q, z + h * math.sin(a)) for a in 2 * math.pi * (np.arange(n) + .5) / n])          # noqa: E731
    dark, blue = (44, 26, 74), (74, 120, 240)
    for s in (1, -1):
        x, z = s * .84, .34
        f.put("", X.rings([ro(x, z, y + .06, .62, .78), ro(x, z, y - .03, .62, .78), ro(x, z, y - .06, .55, .71), ro(x, z, y - .02, .52, .68)], [(255, 226, 120), (255, 240, 176), (214, 130, 30)]))      # the bed both kinds of eyes lie in
        f.put("Eyes", X.rings([ro(x, z, y, .50, .66), ro(x, z, y - .12, .50, .66), ro(x, z, y - .16, .44, .60)], [dark]))
        f.put("Eyes", X.rings([ro(x, z - .10, y - .12, .38, .44), ro(x, z - .10, y - .19, .36, .42)], [blue, (110, 170, 255)]))
        f.put("Eyes", X.rings([ro(x, z - .04, y - .15, .20, .26, 8), ro(x, z - .04, y - .22, .18, .24, 8)], [dark]))
        for dx, dz, r in ((.17, .26, .155), (-.16, -.30, .08)):
            f.put("Eyes", X.rings([ro(x + dx, z + dz, y - .14, r, r, 8), ro(x + dx, z + dz, y - .25, r * .8, r * .8, 8)], [(255, 255, 255)]))
        arc = [(x + .42 * q, z - .10 + .30 * (1 - q * q)) for q in np.linspace(-1, 1, 6)]
        for (x0, z0), (x1, z1) in zip(arc, arc[1:]):
            f.put("Shut", X.beam((x0, y - .06, z0), (x1, y - .06, z1), (0, -1, 0), (z0 - z1, 0, x1 - x0), .09, .15, dark))
        f.put("", X.rings([ro(s * 1.52, -.36, -1.36, .27, .19, 8), ro(s * 1.52, -.36, -1.66, .24, .16, 8)], [(255, 130, 130), (255, 164, 150)]))
    arc = [(.46 * q, -.50 - .28 * (1 - q * q)) for q in np.linspace(-1, 1, 7)]
    for (x0, z0), (x1, z1) in zip(arc, arc[1:]):
        f.put("", X.beam((x0, y - .02, z0), (x1, y - .02, z1), (0, -1, 0), (z0 - z1, 0, x1 - x0), .08, .13, dark))
    return f


# ------------------------------------------------------------------------------------------------ Frostfall: Boreas, and what a player gets of him

BK = 3.0                                                                # studs to a unit; his cubes are .7 studs, his head's .35
WIND = dict(skin=(72, 160, 250), skin2=(52, 132, 232), pale=(204, 232, 255), cloud=(242, 248, 255), frost=(150, 210, 255), red=(226, 38, 56), red2=(184, 20, 44), rose=(255, 140, 156), nose=(255, 150, 150))
CLOUDY = [(0, (120, 176, 244)), (.35, (206, 228, 255)), (1, (255, 255, 255))]
ICY = [(0, (74, 146, 240)), (.5, (142, 206, 255)), (1, (232, 248, 255))]
REDS = ((150, 10, 36), (228, 40, 58), (255, 116, 116))
INKY = (24, 28, 72)


def slab_(f, part, outline, y0, y1, colour, edge=.03, light=.2):
    """a flat piece on a face: outline = [(x, z), ...] from y0 out to y1 (y1 before y0), with a cut edge"""
    p = A(outline, float)
    mid = p.mean(0)
    row = lambda y, q: A([(x, y, z) for x, z in mid + (p - mid) * q])                                          # noqa: E731
    q = 1 - edge / max(np.ptp(p, axis=0).min(), 1e-6) * 2
    f.put(part, X.rings([row(y0, 1), row(y1 + edge * .6, 1), row(y1, q)], [colour, X.lighter(colour, light), colour]))


def oval(x, z, w, h, n=12, turn_=.5):
    return [(x + w * math.cos(a), z + h * math.sin(a)) for a in 2 * math.pi * (np.arange(n) + turn_) / n]


def swirl(f, part, at, r, deep, high, n, colours, lean=.18, start=0.0, way=1):
    """a ring of stepped blocks that chase each other round: the wind he stands on"""
    at = A(at, float)
    for i in range(n):
        a, b = 2 * math.pi * (i + start) / n, 2 * math.pi * (i + start + 1.75 * way) / n
        rr = lambda t, k, z: at + A((r * k * math.cos(t), deep * k * math.sin(t), z))                          # noqa: E731
        m = (a + b) / 2
        path = F.curve([rr(a, .86, 0), rr(m, 1.02, lean * .5), rr(b, 1.12, lean)], 6)
        out = np.stack([X.unit((math.cos(t), math.sin(t), .25)) for t in np.linspace(a, b, len(path))])
        f.put(part, X.tuft(path, out, high * .62, high * .9, "slab", colours, 1 - .06 * (i % 2)))


def knit(f, part, at, rx, ry, z, thick, high, n, metal, tilt=0.0):
    """a ring of a scarf out of ribs"""
    d, m, l = X.tones(metal)
    for i in range(n):
        a0, a1 = 2 * math.pi * (i + .03) / n, 2 * math.pi * (i + .97) / n
        sec = ((-.4, -1), (.55, -1), (1, -.55), (1, .55), (.55, 1), (-.4, 1))
        row = lambda t, k: [A(at, float) + A(((rx + thick * x * k) * np.sign(math.cos(t)) * abs(math.cos(t)) ** .7, (ry + thick * x * k) * np.sign(math.sin(t)) * abs(math.sin(t)) ** .7, z + high * q * k + tilt * math.sin(t))) for x, q in sec]     # noqa: E731, B023
        f.put(part, X.rings([row(a0, .9), row(a0 * .8 + a1 * .2, 1), row(a0 * .2 + a1 * .8, 1), row(a1, .9)], [X.lighter(m, -.12), m if i % 2 else X.lighter(m, .10), X.lighter(m, -.12)]))


def scarf_end(f, part, at, way, out, long, wide, metal, thick=.16, stripes=(.62, .80), fringe=True):
    """a hanging end: ribs, two white stripes, a fringe of cut threads"""
    at, w, o = A(at, float), X.unit(way), X.unit(out)
    x = np.cross(w, o)
    d, m, l = X.tones(metal)
    n = max(3, int(round(long / .28)))
    for i in range(n):
        u0, u1 = i / n + .02 / n, (i + 1) / n - .02 / n
        white = any(abs((i + .5) / n - s) < .5 / n for s in stripes)
        c = A((248, 250, 255)) if white else m if i % 2 else X.lighter(m, .10)
        row = lambda u, k: [at + w * u * long + x * a * wide * k + o * b * thick * k for a, b in ((-1, -.6), (1, -.6), (1, .5), (.85, 1), (-.85, 1), (-1, .5))]          # noqa: E731
        f.put(part, X.rings([row(u0, .94), row(u0 * .75 + u1 * .25, 1), row(u0 * .25 + u1 * .75, 1), row(u1, .94)], [X.lighter(c, -.12), c, X.lighter(c, -.12)]))
    if fringe:
        for i in range(5):
            p = at + w * long * .97 + x * wide * (-.8 + .4 * i)
            q = lambda u, k: [p + w * u + x * a * wide * .15 * k + o * b * thick * .55 * k for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]                                 # noqa: E731, B023
            f.put(part, X.rings([q(0, 1), q(.20, 1), q(.34, .5)], [m, l]))


@figure
def Boreas():
    """the mighty north wind, 24 high, 0 = his middle: a broad chest over a whirlwind, a beard and a crest of stepped cloud, a square face with a kind grin, great wings,
    the gold laurel, red mittens and the red scarf. Flight/EventArrival has the joints and swaps Eyes with Happy and Smile with Laugh and Oh"""
    f = Figure("Boreas", BK, .235, WIND, together=False, grow=1.15)
    FACE = -1.66

    def head(h, p):
        h.box((0, -.10, 1.82), (1.60, 1.50, 1.50), "skin", rnd=.35)
        h.box((0, -1.56, 1.60), (1.28, .10, 1.10), "pale", rnd=.06)
        for s in p.sides():
            h.box((1.62, .10, 1.62), (.16, .34, .40), "skin2", rnd=.06)                     # ears
            h.box((1.26, -1.40, 1.02), (.26, .20, .24), "pale", rnd=.06)
            h.box((.72, -1.60, 2.34), (.58, .14, .13), "skin2")                             # the ridge under his brows
        h.box((0, -1.78, 1.40), (.29, .24, .19), "nose", rnd=.08)
        h.box((0, -1.72, 1.60), (.18, .20, .12), "nose", rnd=.04)
        h.box((0, -1.62, 1.78), (.13, .14, .30), "pale")
    f.add("Head", f.cubes(head, .1175))
    for s in (1, -1):                                                   # the beds of his eyes: a rim, a lid behind them for the moment they shut
        f.put("Head", X.rings([[(x, y, z) for x, z in oval(s * .73, 1.86, w, h, 14)] for y, w, h in ((FACE + .1, .47, .52), (FACE - .06, .47, .52), (FACE - .08, .43, .48), (FACE - .03, .40, .45))], [WIND["skin2"], (150, 200, 250), (40, 90, 190), (120, 180, 244)]))
        for a, z, w, t in (((.20, -1.84, 2.52), (1.50, -1.54, 2.64), .18, 1.0), ((.52, -1.80, 2.66), (1.66, -1.30, 2.86), .15, .94)):
            path = F.curve([A(a) * (s, 1, 1), (A(a) + z) / 2 * (s, 1, 1) + (0, -.12, .04), A(z) * (s, 1, 1)], 6)
            f.put("Head", X.tuft(path, np.tile((0, -1, .35), (len(path), 1)), w, .24, "flame", CLOUDY, t))
    # the beard: three rows of locks, each over the one under it; it comes down before his ears
    def lock(a, b, w, high, colours=CLOUDY, tone=1.0, out=(0, -1, .1), part="Head", shape="flame"):
        path = F.curve([a, (A(a, float) + b) / 2 + X.unit(out) * .10, b], 8)
        f.put(part, X.tuft(path, np.tile(X.unit(out), (len(path), 1)), w, high, shape, colours, tone))
    for row, (z, n, w, y, long) in enumerate(((.20, 5, .50, -1.62, 2.0), (.24, 6, .46, -1.68, 1.45), (.34, 7, .40, -1.70, .86))):
        for i in range(n):
            x, odd = (i - (n - 1) / 2) * w, (i + row) % 2
            lock((x, y + .20 * x * x - .08 * odd, z + .16 * abs(x)), (x * .84, y - .60 + .14 * x * x - .08 * odd, z - long + .55 * abs(x) + .12 * odd), w * .60, .28, CLOUDY if not odd else ICY if row < 2 and i % 3 == 0 else CLOUDY, 1.02 - .10 * odd)
    for s in (1, -1):
        for i, (y, z, long) in enumerate(((-1.12, 1.30, 1.15), (-.70, 1.20, 1.2), (-.28, 1.05, 1.2))):
            lock((s * 1.62, y, z), (s * 1.72, y - .22, z - long), .25, .24, CLOUDY, 1 - .06 * (i % 2), (s, -.25, .1))
        # the crest: great locks blown back from his brow
        for a, b, w, c in (((.60, -1.35, 3.10), (1.0, 1.45, 4.40), .38, CLOUDY), ((1.16, -.90, 2.94), (1.62, 1.75, 3.42), .34, ICY), ((1.44, -.40, 2.55), (1.86, 1.95, 2.60), .34, CLOUDY), ((1.36, .55, 1.95), (1.62, 2.20, 1.55), .36, ICY), ((.80, 1.10, 1.30), (.98, 2.20, .50), .38, CLOUDY)):
            lock(A(a) * (s, 1, 1), A(b) * (s, 1, 1), w, .34, c, 1.0, (s * .5, -.1, 1))
    for a, b, w, c in (((0, -1.45, 3.16), (0, 1.25, 4.80), .42, ICY), ((0, -.4, 3.2), (0, 2.45, 3.80), .44, CLOUDY), ((0, .8, 2.7), (0, 2.7, 2.65), .44, ICY), ((0, 1.2, 1.9), (0, 2.45, 1.45), .44, CLOUDY)):
        lock(a, b, w, .38, c, 1.0, (0, -.2, 1))
    # the laurel: a round stem, leaves in pairs that meet over his brow, berries, a little crooked
    tip = turn(5, 5, 0)
    for i in range(12):
        t0, t1 = 2 * math.pi * i / 12, 2 * math.pi * (i + 1) / 12
        g = lambda t: A((1.76 * np.sign(math.cos(t)) * abs(math.cos(t)) ** .75, 1.66 * np.sign(math.sin(t)) * abs(math.sin(t)) ** .75, 0))                                  # noqa: E731
        f.put("Head", X.beam(g(t0), g(t1), X.unit(g((t0 + t1) / 2)), (0, 0, 1), .10, .16, (222, 146, 30)), rot=tip, to=(.05, -.1, 2.94))
    for s in (1, -1):
        for i in range(7):
            t = math.radians(-90 + s * (10 + 23 * i))
            c = A((1.80 * np.sign(math.cos(t)) * abs(math.cos(t)) ** .75, 1.70 * np.sign(math.sin(t)) * abs(math.sin(t)) ** .75, 0))
            out = X.unit((math.cos(t), math.sin(t), 0))
            side = A((-out[1], out[0], 0)) * -s
            for up, k in ((.9, 1.0), (-.32, .8)):
                f.put("Head", X.scale(c + out * .06 - side * .06, out + A((0, 0, .2 * up)), A((0, 0, 1.0)) * up + side * .55, .74 * k, .20 * k, "gold", .06), rot=tip, to=(.05, -.1, 2.94))
            if i % 2:
                f.put("Head", X.stud(c + out * .10 + (0, 0, .02), out, .09, ((190, 24, 48), (236, 60, 76), (255, 150, 150)), 7), rot=tip, to=(.05, -.1, 2.94))
    # what takes turns in his face
    for s in (1, -1):
        x, z = s * .73, 1.86
        slab_(f, "Eyes", oval(x, z, .37, .42), FACE + .02, FACE - .07, (250, 252, 255), .02)
        slab_(f, "Eyes", oval(x - s * .03, z - .03, .27, .32), FACE - .06, FACE - .105, INKY, .02)
        slab_(f, "Eyes", oval(x - s * .03, z - .03, .235, .28), FACE - .10, FACE - .125, (58, 142, 248), .02, .3)
        star = [(x - s * .03 + (.22 if i % 2 == 0 else .15) * math.cos(a), z - .03 + (.26 if i % 2 == 0 else .17) * math.sin(a)) for i, a in enumerate(2 * math.pi * np.arange(16) / 16)]
        slab_(f, "Eyes", star, FACE - .12, FACE - .135, (30, 96, 214), .01)
        slab_(f, "Eyes", oval(x - s * .03, z - .03, .125, .15, 10), FACE - .13, FACE - .15, INKY, .01)
        for dx, dz, r in ((-.09, .14, .085), (.10, -.14, .045)):
            slab_(f, "Eyes", oval(x - s * .03 + dx, z - .03 + dz, r, r, 8), FACE - .14, FACE - .17, (255, 255, 255), .01)
        arc = [(x + .36 * q, z - .14 + .30 * (1 - q * q)) for q in np.linspace(-1, 1, 7)]
        for (x0, z0), (x1, z1) in zip(arc, arc[1:]):
            f.put("Happy", X.beam((x0, FACE - .07, z0), (x1, FACE - .07, z1), (0, -1, 0), (z0 - z1, 0, x1 - x0), .08, .12, INKY))
        slab_(f, "Cheeks", oval(s * 1.06, 1.12, .20, .14, 8), FACE + .06, FACE - .07, WIND["rose"], .03)
    arc = [(.62 * q, .74 + .20 * q * q) for q in np.linspace(-1, 1, 9)]
    for (x0, z0), (x1, z1) in zip(arc, arc[1:]):
        f.put("Smile", X.beam((x0, FACE - .03, z0), (x1, FACE - .03, z1), (0, -1, 0), (z0 - z1, 0, x1 - x0), .07, .10, INKY))
    for s in (1, -1):
        f.put("Smile", X.beam((s * .56, FACE - .03, .96), (s * .72, FACE - .03, .90), (0, -1, 0), (0, 0, 1), .07, .08, INKY))
    laugh = [(-.62, 1.16), (-.50, 1.22), (.50, 1.22), (.62, 1.16), (.60, .92), (.42, .62), (.20, .52), (-.20, .52), (-.42, .62), (-.60, .92)]
    slab_(f, "Laugh", laugh, FACE + .04, FACE - .08, INKY, .03)
    slab_(f, "Laugh", [(x * .88, .87 + (z - .87) * .84) for x, z in laugh], FACE - .06, FACE - .10, (112, 24, 66), .01)
    slab_(f, "Laugh", [(-.50, 1.15), (.50, 1.15), (.46, 1.01), (-.46, 1.01)], FACE - .09, FACE - .14, (252, 253, 255), .02)
    slab_(f, "Laugh", oval(0, .66, .26, .10, 8), FACE - .09, FACE - .13, (255, 116, 136), .02)
    slab_(f, "Oh", oval(0, .87, .36, .29), FACE + .04, FACE - .08, INKY, .03)
    slab_(f, "Oh", oval(0, .87, .29, .22), FACE - .06, FACE - .10, (112, 24, 66), .01)
    slab_(f, "Oh", oval(0, .76, .18, .08, 8), FACE - .09, FACE - .12, (255, 116, 136), .02)

    def puff(h, p):                                                     # his cheeks full of air; small they are inside his head
        for s in p.sides():
            h.ell((1.02, -1.38, .87), (.78, .74, .64), "pale")
            h.box((1.10, -2.06, .92), (.26, .14, .18), "rose")
    f.add("Puff", f.cubes(puff, .1175))

    # ---- his chest over the whirlwind
    def body(h, p):
        h.box((0, .03, -.95), (1.40, 1.20, 1.50), "skin", rnd=.25, taper=(1.35, 1.15))
        for s in p.sides():
            h.box((.88, -1.32, -.44), (.78, .20, .46), "skin", rnd=.1)
            h.box((.44, -1.26, -1.30), (.40, .16, .24), "pale")
            h.box((.40, -1.18, -1.86), (.36, .16, .22), "pale")
    f.add("Body", f.cubes(body))
    f.put("Body", X.cuff((-1.36, -1.16, -2.36), (1.36, 1.22, -2.10), ((176, 108, 24), (246, 184, 56), (255, 230, 140)), "gold", .14, .07, stitches=False, buckle=False))
    f.put("Body", *X.jewel((0, -1.42, -2.22), (0, -1, 0), .22, (90, 214, 255), "gold", 8, long=1.1))
    for z, r, x, c, n, way in ((-2.55, 1.62, 0, CLOUDY, 11, 1), (-2.92, 1.34, .10, ICY, 9, -1), (-3.28, 1.02, -.06, CLOUDY, 7, 1), (-3.52, .60, .06, ICY, 5, -1)):
        f.solid("Body", [F.loft([(x, 0, z - .22), (x, 0, z + .22)], [(r * .80, r * .68), (r * .92, r * .78)], 10)], c[1][1])
        swirl(f, "Body", (x, 0, z), r, r * .86, .36, n, c, start=z, way=way)

    # ---- the scarf: two rings out of ribs and an end over his chest
    knit(f, "Scarf", (0, .10, 0), 1.90, 1.52, .20, .36, .22, 22, REDS, .06)
    knit(f, "Scarf", (0, .10, 0), 2.04, 1.60, -.26, .38, .23, 22, ((140, 8, 32), (204, 28, 48), (246, 96, 100)), -.08)
    scarf_end(f, "Scarf", (-1.42, -1.98, -.10), (.04, -.08, -1), (0, -1, 0), 1.85, .46, REDS, .16)
    f.put("Scarf", X.rings(*X.turned((-1.42, -1.98, -.02), (0, -1, 0), [(-.2, .40), (.10, .46), (.24, .34)], [REDS[0], REDS[1], REDS[2]], 8)))

    # ---- arms, small whirls, wings
    SH, HIP_, WI = A((5.2, -.3, -.4)) / BK, A((2.5, -.4, -8.4)) / BK, A((3, 3.6, .4)) / BK      # his joints: outward, back, up
    for s, n in ((1, "L"), (-1, "R")):                                  # +x here is his left, the game's -x
        m = A((s, 1, 1))
        a, w = (SH + (.30, 0, .02)) * m, (SH + (1.42, -.26, -.86)) * m
        r, long = limb(a, w), float(np.linalg.norm(w - a))
        f.add("Arm" + n, f.cubes(lambda h, p, q=long: h.box((0, 0, -q / 2), (.56, .56, q / 2 + .16), "skin", rnd=.12, taper=(1.1, 1.1))), rot=r, to=a)
        for i, (dx, dy, dz, tx, ty, tz, wd, c) in enumerate(((.1, -.55, .35, .95, -.80, .20, .36, CLOUDY), (.1, .10, .50, 1.25, .20, .74, .40, CLOUDY), (.1, .62, .30, 1.10, .98, .30, .36, ICY), (.35, -.2, .30, 1.42, -.25, .30, .34, ICY))):
            lock((SH + (dx, dy, dz)) * m, (SH + (tx, ty, tz)) * m, wd, .32, c, 1.0, (s * .3, -.1, 1), "Arm" + n, "tuft")          # a cloud on each shoulder
        for i in range(9):                                              # fur round his wrist
            t = 2 * math.pi * i / 9
            q = A((.50 * math.cos(t), .50 * math.sin(t), 0))
            p0, p1 = w + r @ (q * .8 + (0, 0, .30)), w + r @ (q * 1.42 + (0, 0, .02))
            path = F.curve([p0, (p0 + p1) / 2 + r @ (q * .16), p1], 5)
            f.put("Arm" + n, X.tuft(path, np.tile(r @ X.unit(q), (len(path), 1)), .22, .20, "tuft", CLOUDY, 1 - .05 * (i % 2)))
        c = A((SH[0] + 1.56, SH[1] - .36, SH[2] - 1.55)) * m

        def mitten(h, p):
            h.box((0, 0, 0), (.66, .66, .58), "red", rnd=.2)
            h.box((-.70, -.36, .06), (.24, .40, .32), "red2", rnd=.08)
            for x in (-.235, .235):
                h.paint(V.s_box((x, -.5, -.40), (.05, .5, .34)), "red2")
        f.add("Arm" + n, f.cubes(mitten, .1175), to=c, flip=s < 0)
        f.put("Arm" + n, X.stud(c + (0, -.67, .28), (0, -1, 0), .12, "gold", 8))
        # a small whirl beside the great one
        for z, rr, cc, num, way in ((-.12, .72, CLOUDY, 6, s), (-.46, .50, ICY, 5, -s), (-.74, .26, CLOUDY, 4, s)):
            at = (HIP_ + (.92, -.06, z)) * m
            f.solid("Foot" + n, [F.loft([at + (0, 0, -.16), at + (0, 0, .16)], [rr * .72, rr * .86], 8)], cc[1][1])
            swirl(f, "Foot" + n, at, rr * .86, rr * .80, .27, num, cc, .10, z, way)
        # the wing: three rows of stepped feathers, a turned bone with silver scales
        j = WI * m

        def feather(deg, a0, a1, wide, back, colours, tone=1.0, s=s, n=n, j=j):
            d = A((s * math.cos(math.radians(deg)), 0, math.sin(math.radians(deg))))
            p0, p1 = j + d * a0 / BK + (0, back / BK, 0), j + d * a1 / BK + (0, back / BK, 0)
            path = F.curve([p0, (p0 + p1) / 2 + (0, -.04, 0), p1], 8)
            f.put("Wing" + n, X.tuft(path, np.tile((0, -1.0, 0), (len(path), 1)), wide / BK / 2, .24, "feather", colours, tone))
        tipped = [(0, (150, 190, 240)), (.4, (238, 246, 255)), (.70, (250, 252, 255)), (.76, (96, 176, 250)), (1, (40, 120, 236))]
        for i, (deg, far, wide) in enumerate(((80, 13.6, 3.2), (62, 15.0, 3.5), (44, 14.8, 3.6), (26, 13.2, 3.5), (8, 10.8, 3.4), (-10, 8.2, 3.0))):
            feather(deg, 1.0, far, wide, 1.0 - .22 * i, tipped, 1 - .04 * (i % 2))
        for i, (deg, far) in enumerate(((71, 9.4), (53, 9.8), (35, 9.4), (17, 8.2), (-1, 6.6))):
            feather(deg, .8, far, 3.0, -.35 - .16 * i, ICY, 1 - .05 * (i % 2))
        for i, (deg, far) in enumerate(((66, 5.8), (44, 6.0), (22, 5.6), (0, 4.6))):
            feather(deg, .4, far, 2.9, -1.35 - .14 * i, CLOUDY, 1 - .05 * (i % 2))
        f.add("Wing" + n, f.cubes(lambda h, p: h.box((0, 0, 0), (.42, .36, .42), "cloud", rnd=.1), .1175), rot=turn(0, 45, 0), to=j + A((s * .13, -.30, .13)))
        f.put("Wing" + n, *X.jewel(j + A((s * .13, -.70, .13)), (0, -1, 0), .24, (90, 214, 255), "gold", 8))
    for i in range(3):                                                  # the scarf's other end flies in three pieces, like a flag
        x0 = -(5.2 + 3.1 * i) / BK + .10
        at = A((x0, 2.2 / BK, .7 / BK))
        scarf_end(f, "Tail%d" % (i + 1), at, (-1, 0, 0), (0, -1, 0), 3.1 / BK + .16, .55 + .06 * i, REDS, .20 - .015 * i, (.45, .82) if i == 2 else (), i == 2)
    return f


FROSTY = dict(snow=(216, 230, 250), snow2=(180, 206, 244), ice=(160, 214, 255))            # not white: the light of the films burns it out


@figure
def FrostMan():
    """what sticks to a player when he breaks out of the heap: a belly round his hips, a chest with three coals, a cap that leaves the face free, two mittens. Each is
    built round its own 0 for a player 5 studs high"""
    f = Figure("FrostMan", .6, .5, FROSTY, together=False, grow=1.6)
    coal = ((22, 24, 44), (52, 56, 88), (120, 126, 170))

    def lumps(half, spots, rnd):
        def draw(h, p):
            h.box((0, 0, 0), half, "snow", rnd=rnd)
            for (x, y, z), r in spots:                                  # flat lumps that stick to it
                h.box((x * half[0], y * half[1], z * half[2]), (r, r, r * .8), "snow", rnd=.1)
            h.paint(V.s_box((0, 0, -half[2] * .9), (4.6, 4.6, half[2] * .4)), "snow2")
        return f.cubes(draw, .29, (5, 5, 5), 5)
    f.add("Belly", lumps((3.7, 3.35, 2.6), (((.86, -.2, .3), .95), ((-.8, -.5, -.45), 1.0), ((-.6, .8, .2), .95), ((.3, .85, -.4), 1.0), ((.2, -.86, .55), .7)), 1.0))
    f.add("Chest", lumps((2.85, 2.5, 2.05), (((.84, -.3, .3), .75), ((-.84, .2, -.3), .8), ((-.3, .86, .3), .75)), .8))
    for i, z in enumerate((1.22, .02, -1.18)):
        x = ((-.05, .06, -.03)[i])
        r = lambda q, y, k=9: X.ring_of(k, A((x, y, z)), A((1.0, 0, 0)), A((0, 0, 1.0)), .42 * q)              # noqa: E731, B023
        f.put("Chest", X.rings([r(1, -2.35), r(1.05, -2.62), r(.75, -2.86), r(.3, -2.92)], [coal[0], coal[1], coal[2]]))
    # the cap: snow in steps that has slipped to one side, icicles over the brow
    def cap(h, p):
        h.box((0, .35, 1.35), (1.75, 1.55, .72), "snow", rnd=.3)
        h.box((.12, .30, 2.15), (1.25, 1.10, .50), "snow", rnd=.25)
        h.box((-.15, .20, 2.80), (.75, .70, .38), "snow", rnd=.2)
        h.box((0, 1.45, .35), (1.55, .60, 1.0), "snow", rnd=.25)
        for s in p.sides():
            h.box((1.55, .75, .35), (.34, .95, .9), "snow2", rnd=.15)
        h.box((-1.0, -1.15, 1.55), (.55, .30, .35), "snow", rnd=.1)
        h.box((.75, -1.20, 1.45), (.70, .25, .28), "snow2", rnd=.1)
    f.add("Cap", f.cubes(cap, .29, (5, 5, 5), 5))
    for x, long, r in ((-1.35, .55, .16), (-.95, .85, .20), (-.45, .50, .15), (.35, .60, .17), (.80, .95, .21), (1.30, .55, .16)):
        f.solid("Cap", [F.loft([(x, -1.28, 1.35), (x, -1.32, 1.20), (x, -1.34, 1.2 - long * .5), (x, -1.33, 1.2 - long)], [r, r * 1.1, r * .62, .02], 6)], lambda c, n: F.ramp([(0, (232, 248, 255)), (1, (120, 196, 255))], np.clip((1.3 - c[:, 2]) / 1.0, 0, 1)))
    for s, n in ((1, "HandL"), (-1, "HandR")):
        def mitt(h, p, s=s):
            h.box((0, 0, 0), (1.12, 1.12, 1.05), "snow", rnd=.35)
            h.box((-.95 * s, -.55, .25), (.38, .55, .45), "snow2", rnd=.15)
        f.add(n, f.cubes(mitt, .235, (3, 3, 3), 3))
        f.put(n, X.cuff((-.98, -.98, .72), (.98, .98, 1.10), ((120, 176, 236), (176, 216, 252), (240, 250, 255)), ((120, 176, 236), (200, 230, 255), (255, 255, 255)), .16, .10, stitches=False, buckle=False, rivets=False))
    return f


@figure
def FrostScarf():
    """a scarf like his for a player 5 studs high, 0 = the top of the chest"""
    f = Figure("FrostScarf", .3, .2, WIND, grow=1.2)
    knit(f, "Scarf", (0, 0, 0), 2.65, 2.45, .85, .62, .42, 20, REDS, .10)
    knit(f, "Scarf", (0, 0, 0), 2.75, 2.55, -.05, .66, .44, 20, ((140, 8, 32), (204, 28, 48), (246, 96, 100)), -.14)
    f.put("Scarf", X.rings(*X.turned((-1.15, -2.75, .05), (0, -1, 0), [(-.2, .66), (.30, .74), (.58, .52)], REDS, 8)))
    scarf_end(f, "Scarf", (-1.35, -2.72, -.30), (-.14, -.10, -1), (0, -1, 0), 2.75, .68, REDS, .24)
    scarf_end(f, "Scarf", (-.75, -2.58, -.30), (.26, -.05, -1), (0, -1, 0), 2.3, .62, ((140, 8, 32), (204, 28, 48), (246, 96, 100)), .22)
    return f


@figure
def FrostMerchant():
    """the snowman on the coach box of Boreas' sleigh (frost_props.py takes him, FrostIntro shows him): 0 = the middle of his foot, 3.4 high. Arm is the waving one, it
    turns about (.92, -.2, 1.25) of this space"""
    f = Figure("FrostMerchant", .5, .29, dict(snow=(247, 250, 255), snow2=(206, 226, 250), rose=(240, 78, 112), rose2=(206, 48, 88)), together=False, grow=1.0)
    rosy, coal = ((176, 30, 72), (240, 78, 112), (255, 168, 190)), ((22, 24, 44), (44, 50, 88), (112, 120, 170))

    def body(h, p):
        h.box((0, 0, 1.72), (2.05, 1.92, 1.70), "snow", rnd=.6)
        h.paint(V.s_box((0, 0, .4), (3, 3, .55)), "snow2")
        for (x, y, z), r in (((1.75, -.9, 1.0), .45), ((-1.80, .4, 2.0), .5), ((.9, 1.7, 1.2), .5)):
            h.box((x, y, z), (r, r, r * .8), "snow")
    f.add("", f.cubes(body, .29, (5, 5, 8), 1))

    def head(h, p):
        h.box((0, -.04, 4.62), (1.66, 1.54, 1.40), "snow", rnd=.45)
        for s in p.sides():
            h.box((.98, -1.50, 4.10), (.38, .20, .30), "snow", rnd=.08)
            h.box((.66, -1.56, 5.44), (.46, .16, .12), "snow2")
    f.add("", f.cubes(head, .1475, (3, 3, 7), 1))
    f.eye("", None, (.68, -1.60, 4.92), (.10, -1, 0), .30, .33, (226, 238, 255), (70, 150, 250), "round", .1)
    for s in (1, -1):
        slab_(f, "", oval(s * 1.02, 4.10, .24, .16, 8), -1.66, -1.84, (255, 160, 184), .03)
        for x, z in ((.34, 3.76), (.66, 3.92)):
            f.put("", X.stud((s * x, -1.66, z), (0, -1, 0), .13, coal, 7))
        for i, (a, z) in enumerate((((.24, -1.74, 5.66), (1.20, -1.58, 5.50)),)):
            path = F.curve([A(a) * (s, 1, 1), (A(a) + z) / 2 * (s, 1, 1) + (0, -.08, .03), A(z) * (s, 1, 1)], 6)
            f.put("", X.tuft(path, np.tile((0, -1, .3), (len(path), 1)), .12, .18, "flame", CLOUDY))
        for i, (deg, long) in enumerate(((60, 1.9), (32, 2.2), (4, 1.8))):  # his own small wings, behind him
            c = A((s * math.cos(math.radians(deg)), 0, math.sin(math.radians(deg))))
            p0 = A((s * 1.55, 1.75 - .16 * i, 2.7))
            path = F.curve([p0, p0 + c * long * .5 + (0, .1, 0), p0 + c * long], 6)
            f.put("", X.tuft(path, np.tile((0, -1.0, 0), (len(path), 1)), .46, .20, "feather", CLOUDY if i % 2 else ICY))
        for i in range(6):                                              # the gold laurel, open over the brow
            t = math.radians(-90 + s * (16 + 25 * i))
            c = A((1.76 * np.sign(math.cos(t)) * abs(math.cos(t)) ** .8, 1.64 * np.sign(math.sin(t)) * abs(math.sin(t)) ** .8, 5.98 + .02 * i))
            out = X.unit((math.cos(t), math.sin(t), 0))
            side = A((-out[1], out[0], 0)) * -s
            for up, k in ((.9, 1.0), (-.32, .8)):
                f.put("", X.scale(c - side * .06 - out * .04, out + A((0, 0, .2 * up)), A((0, 0, 1.0)) * up + side * .55, .66 * k, .19 * k, "gold", .06))
    f.put("", X.stud((0, -1.66, 3.70), (0, -1, 0), .13, coal, 7))
    carrot = [(.30, -1.50), (.30, -1.70), (.24, -1.74), (.19, -2.25), (.13, -2.29), (.08, -2.78), (.02, -2.90)]                # his nose, a carrot in steps
    f.put("", X.rings([X.ring_of(7, A((.02 * i, y, 4.50 - .012 * i * i)), A((1.0, 0, 0)), A((0, 0, 1.0)), r) for i, (r, y) in enumerate(carrot)], [(226, 104, 30), (255, 176, 84), (246, 128, 40), (255, 190, 100), (250, 138, 46), (255, 210, 130)]))
    for i in range(3):
        set_, stone = X.jewel((0, -2.06, 2.62 - .74 * i), (0, -1, 0), .18, (90, 206, 255), "gold", 8)
        f.put("", set_, stone)
    knit(f, "", (0, -.04, 0), 1.70, 1.60, 3.44, .34, .24, 14, rosy, .04)
    f.put("", X.rings(*X.turned((1.0, -1.86, 3.36), (0, -1, 0), [(-.2, .34), (.18, .40), (.34, .28)], rosy, 8)))
    scarf_end(f, "", (1.10, -2.06, 3.14), (.10, -.03, -1), (0, -1, 0), 1.75, .38, rosy, .15, (.72,))

    def twig(part, a, z):
        d = X.unit(A(z) - a)
        f.put(part, X.rings(*X.turned(a, d, [(0, .19), (np.linalg.norm(A(z) - a) * .5, .17), (np.linalg.norm(A(z) - a) * .52, .21), (np.linalg.norm(A(z) - a) * .60, .16), (np.linalg.norm(A(z) - a), .14)], [(134, 84, 56), (178, 122, 82), (150, 98, 66), (134, 84, 56)], 6)))

    def mitten(part, c, turn_):
        def draw(h, p):
            h.box((0, 0, .1), (.50, .42, .52), "rose", rnd=.14)
            h.box((-.60, -.04, .02), (.18, .24, .32), "rose2", rnd=.05)
        f.add(part, f.cubes(draw, .1475, (2, 2, 2), 2), rot=turn_, to=c)
        for i in range(8):                                              # fur round the wrist
            t = 2 * math.pi * i / 8
            q = A((.40 * math.cos(t), .34 * math.sin(t), 0))
            p0, p1 = A(c) + turn_ @ (q + (0, 0, -.24)), A(c) + turn_ @ (q * 1.4 + (0, 0, -.58))
            f.put(part, X.tuft(F.curve([p0, (p0 + p1) / 2 + turn_ @ (q * .2), p1], 4), np.tile(turn_ @ X.unit(q), (5, 1)), .17, .15, "covert", CLOUDY))
    twig("", (-1.80, -.80, 2.3), (-3.1, -.92, 2.15))
    mitten("", (-3.44, -.96, 2.40), turn(0, -70, 0))
    twig("Arm", (1.84, -.4, 2.5), (2.94, -.4, 4.75))
    mitten("Arm", (3.12, -.4, 5.16), turn(0, 18, 0))
    return f


# ------------------------------------------------------------------------------------------------ to look at

def place(meshes, rows):
    """rows = [(name of the part or None for all, turn, place, size)] in the game's axes -> the meshes standing there"""
    out = []
    for part, r, to, k in rows:
        for m in meshes:
            tail = m[0].split("_", 1)[1] if "_" in m[0] else ""
            if part is None or tail in (part if isinstance(part, tuple) else (part,)):
                out.append([m[0], m[1] * k @ A(r).T + to, m[2], m[3], m[4] @ A(r).T])
    return out


def show(name, meshes, views, glow=(255, 120, 24), size=(620, 620)):
    """views = [(yaw, elevation, room, point or None)] -> one picture"""
    import bpy
    import filmkit as K
    from setkit import FFMPEG
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    K._mats.clear()
    for part, v, f, c, n in meshes:
        me = bpy.data.meshes.new(part)
        me.from_pydata([(-x, z, y) for x, y, z in v], [], f.tolist())
        shine = "Glow" in part
        c = c * (A(glow) / 255) if shine else c
        a = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
        a.data.foreach_set("color", np.hstack([np.clip(c[f.reshape(-1)], 0, 1), np.ones((f.size, 1))]).ravel())
        m = K.material("Col" if not shine else "Plain")
        if shine:
            q = m.node_tree.nodes["Principled BSDF"]
            q.inputs["Emission Color"].default_value, q.inputs["Emission Strength"].default_value = (*((A(glow) / 255) ** 2.2), 1), 1.0
        me.materials.append(m)
        bpy.context.scene.collection.objects.link(bpy.data.objects.new(part, me))
    v = np.vstack([m[1] for m in meshes])
    lo, hi = v.min(0), v.max(0)
    K.stage()
    files = []
    for i, (yaw, elev, room, at) in enumerate(views):
        t, e = math.radians(yaw), math.radians(elev)
        d = A((-math.sin(t) * math.cos(e), math.sin(e), -math.cos(t) * math.cos(e)))
        c = (lo + hi) / 2 if at is None else A(at, float)
        files.append(os.path.join(K.QA, "tmp", f"fig_{name}_{i}.jpg"))
        K.shoot(files[-1], c + d * float(np.linalg.norm(hi - lo)) * 1.55 * room, c, 45, size)
    out = os.path.join(K.QA, "figures", name + ".jpg")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", *[a for x in files for a in ("-i", x)], "-filter_complex", "hstack=inputs=%d" % len(files), "-q:v", "3", out], check=False)
    print("VIEW", out, flush=True)


def pose(name):
    """what stands together in a picture of a figure -> (meshes, views, colour of its lights)"""
    if name == "ForgeSmith":
        rx = lambda t: A(((1, 0, 0), (0, math.cos(t), -math.sin(t)), (0, math.sin(t), math.cos(t))))          # noqa: E731
        arm, up_ = FIGURES["ForgeArm"]().built(), A((21, 27, 0))
        u, w = rx(.35), rx(1.25)
        elbow = up_ + u @ A((0, -18, 0))
        fist_ = elbow + w @ A((0, -19, 0))
        return FIGURES[name]().built() + place(arm, [("Upper", u, up_, 1), ("Fore", w, elbow, 1)]) + place(FIGURES["ForgeHammer"]().built(), [(None, rx(-.2), fist_, 1)]), \
            [(20, 8, 1.0, None), (0, 6, .42, (0, 48, -8)), (62, 14, 1.0, None), (180, 14, 1.0, None)], (255, 120, 24)
    if name == "PhoenixBird":                                           # as it looks into the lens at the end of its film (SetsPhoenix, bird())
        m, wings, eye_ = FIGURES[name]().built(), FIGURES["PhoenixWings"]().built(), FIGURES["PhoenixEye"]().built()

        def cf(rx=0.0, ry=0.0, rz=0.0, to=(0, 0, 0)):
            import filmkit as K
            t = np.eye(4)
            t[:3, :3], t[:3, 3] = K.angles(rx, ry, rz), to
            return t
        out = []

        def stand(meshes, part, t, k):
            out.extend(place(meshes, [(part, t[:3, :3], t[:3, 3], k)]))
        at = cf(34)
        stand(m, "Body", at, 1)
        j = at @ cf(to=(0, 1.6, -11.6))
        for i, (bend, long) in enumerate(zip((20, -10, -34), (4.6, 4.2, 3.6))):
            j = j @ cf(bend)
            stand(m, f"Neck{i + 1}", j, 1)
            j = j @ cf(to=(0, 0, -long))
        h = j @ cf(-33) @ cf(to=(0, 0, -.6)) @ cf(-7)
        stand(m, ("Head", "Jaw", "Crest", "GlowCrest"), h, 1.35)
        for way in (-1, 1):
            e = h @ cf(to=A((way * 2.18, 1.75, -4.5)) * 1.35) @ cf(ry=-way * 52)
            stand(eye_, ("", "GlowSpark"), e, 1.18 * 1.35)
            stand(eye_, "Lid", e @ cf(96), 1.18 * 1.35)
        j = at @ cf(to=(0, 1, 11))
        for i, droop in enumerate((-4, -10, -12, -12)):
            j = j @ cf(droop)
            stand(m, (f"Tail{i + 1}", f"GlowTail{i + 1}"), j, 1)
            j = j @ cf(to=(0, 0, 14 if i == 0 else 18))
        stand(wings, None, cf(16) @ cf(to=(0, 6, -2)), 1.07)
        at_ = tuple(h[:3, 3] + (0, 3, -4))
        return out, [(14, -4, .72, None), (30, -4, .24, at_), (0, -12, .24, at_), (75, 0, .3, tuple(h[:3, 3] + (0, -4, 6)))], (255, 176, 50)
    if name == "LagoonGiant":
        return FIGURES[name]().built(), [(26, 12, .62, None), (-38, 4, .16, (-14, 2, -30)), (0, 2, .24, (0, 0, -30)), (150, 34, .7, None)], (90, 226, 255)
    if name == "Boreas":
        m = [q for q in FIGURES[name]().built() if q[0].split("_")[1] not in ("Laugh", "Oh", "Happy", "Puff")]
        return m, [(24, 6, .95, None), (0, 2, .36, (0, 4.5, -4)), (90, 6, .95, None), (205, 18, .95, None)], (120, 220, 255)
    if name == "FrostMan":
        m = FIGURES[name]().built()
        rows = {"Belly": (0, 0, 0), "Chest": (0, 2.6, 0), "Cap": (0, 4.6, 0), "HandL": (-3.2, 1.2, 0), "HandR": (3.2, 1.2, 0)}
        return [q for n, to in rows.items() for q in place(m, [(n, np.eye(3), to, 1)])], [(24, 6, .95, None), (0, 2, .9, None), (90, 6, .95, None), (205, 18, .95, None)], (120, 220, 255)
    if name == "PhoenixEye":
        m = FIGURES[name]().built()
        import filmkit as K
        return place(m, [(("", "GlowSpark"), np.eye(3), (0, 0, 0), 1), ("Lid", K.angles(100, 0, 0), (0, 0, 0), 1)]) + place(m, [(None, np.eye(3), (2.6, 0, 0), 1)]), [(20, 8, 1.0, None), (0, 0, 1.0, None), (90, 6, 1.0, None)], (255, 255, 255)
    return FIGURES[name]().built(), [(32, 14, 1.0, None), (0, 6, .9, None), (90, 6, .9, None), (205, 22, 1.0, None)], (120, 220, 255)


if __name__ == "__main__":
    smooth()
    for name_ in sys.argv[sys.argv.index("--") + 1:]:
        got = pose(name_)
        print("FIGURE", name_, {m[0]: len(m[2]) for m in got[0]}, "sum", sum(len(m[2]) for m in got[0]), flush=True)
        show(name_, *got)
