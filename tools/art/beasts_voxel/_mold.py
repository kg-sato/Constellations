"""_mold: heads, ears, locks, plumes, clouds of real blocks for the animals of _bare_*.py, made with the kit of the pets of plates (beasts_plates/_plates.py), in the units of the recipe.
    m = Mold(.10, coat=(..), ..)        a sheet to build on: all of Pet's block, light, cuboid, row, fin, blade, eye; .pieces() -> {part: pieces} for a HAIR function
    fox, dog, horse                     a whole head with its jaw, its eyes in sockets, its ears
    m.lock, m.plume, m.cloud, m.ear     a heavy lock in steps, one swelling tail, a heap of cloud, a pointed ear
Heads are written in units of their own: x to its left, -y to the nose, z up, the cheeks one unit from the middle; Frame(o, tilt, k) lays them into the creature."""
import collections
import os
import sys

import numpy as np

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import _crest  # noqa: E402
import _voxel as V  # noqa: E402

P, A, turn, unit = _crest.P, V.A, V.turn, V.unit
# outlines of our own for leaf(): a tail, a lock of a mane, a flipper
_crest.SHAPES.update(plume=((0, .14, .32, .48, .62, .76, .90, 1), (.26, .32, .66, .95, 1, .80, .40, .06)), flipper=((0, .10, .40, .70, .90, 1), (.56, .82, 1, .84, .52, .16)), mane=((0, .22, .60, .84, 1), (.80, 1, .92, .58, .10)),
                      wolf=((0, .22, .58, .82, 1), (.82, 1, .95, .74, .42)))


SPOTS = {}                                                  # effect places that a HAIR function moves along with what it makes anew, in the units of the recipe: _step.py asks for them


class Frame:
    """a head: o = its middle, tilt = how many degrees its nose looks down, k = its size"""
    def __init__(self, o, tilt=0.0, k=1.0, yaw=0.0):
        self.o, self.R, self.k = A(o), turn(z=yaw) @ turn(x=tilt), k

    def at(self, p):
        return self.o + self.R @ A(p) * self.k


class Mold(_crest.Crest):
    def __init__(self, h=.10, seed=8, **tones):
        self.id, self.h, self.mid = "mold", h, 0.0
        self.tones = dict(dict(deep=(22, 20, 44), rim=(236, 240, 250), fang=(250, 250, 244), mouth=(150, 24, 70), tongue=(250, 110, 150), dark=P.INK), **tones)
        self.info = collections.defaultdict(lambda: dict(kind="part"))
        self.cells, self.parts, self.glow, self.fade, self.count, self.dice = {}, {}, {}, {}, 0, np.random.default_rng(seed)

    def pieces(self):
        got = {n: V.pieces(b, self.plain) for n, b in self.cells.items()}
        for n, q in self.parts.items():
            got[n] = got.get(n, []) + q
        for n, c in self.glow.items():
            for q in got.get(n, ()):
                q["C"] = np.tile(A(c), (len(q["V"]), 1))
        for _ in range(20):
            bad = self.flicker_(got)
            if not bad:
                break
            for pair, _s in bad:
                part, i = pair.split(" - ")[1].split("/")
                got[part][int(i)]["V"] = A(got[part][int(i)]["V"]) + self.nudge()
        return {n: [dict(q, F=[tuple(int(i) for i in f) for f in q["F"]]) for q in v] for n, v in got.items() if v}

    def flicker_(self, got):
        self.old = dict(game_height=1.25, height=1.0)
        return self.flicker(got)

    # ---- single things

    def boxes(self, part, f, rows, tone=None, h=None, rc=0.0):
        """one block of a head: rows = ((x half, or (from, to)), (y from, to), (z from, to)[, tone]), ..."""
        b = self.block(part, f.o, f.R, h, k=f.k)
        for x, y, z, *t in rows:
            b.box((-x, x) if not np.ndim(x) else sorted(x), y, z, rc, t[0] if t else tone)
        return b

    def lock(self, part, path, wide, thick, tones, up=(0, 0, 1), n=5, shape=((0, .74), (.25, 1.0), (.5, .92), (.75, .66), (1, .30)), lap=.18):
        """a heavy lock in steps: n boxes along a line, each narrower than the one before it, the last a blunt point. wide, thick = half sizes, up = the side that it shows, tones = from its root to its tip"""
        q, tones = V.curve(A(path), 2 * n + 1), [tones] if isinstance(tones, str) else tones
        for i in range(n):
            a, c, z = q[2 * i], q[2 * i + 1], q[2 * i + 2]
            d = unit(z - a)
            u = unit(A(up) - d * (A(up) @ d))
            R, L = np.stack([np.cross(d, u), d, u], 1), np.linalg.norm(z - a) / 2
            k = np.interp((i + .5) / n, *zip(*shape))
            t = tones[min(len(tones) - 1, int(i * len(tones) / n))]
            self.cuboid(part, c, R, (-wide * k, -L * (1 + 2 * lap), -thick * k ** .7), (wide * k, L, thick * k ** .7), t)

    def zigzag(self, part, line, wide, tones, thick=(2, 3), h=None, inner=.52, tip=1.0):
        """a tail like a flash of lightning: one thick sheet that breaks its way from corner to corner, a lighter heart a step prouder on both sides. line = (y, z) of its corners, wide = half widths there,
        tones = (rim, heart) for each stretch, tip = how long its point is"""
        h, L, w = h or self.h, A(line), A(wide)
        b = self.block(part, (0, *L[0]), None, h)
        for k, layer in ((1.0, 0), (inner, 1)):
            for i, (a, z) in enumerate(zip(L, L[1:])):
                d = unit(z - a)
                n, end = A(-d[1], d[0]), i == len(L) - 2
                a0, z0 = a - d * w[i] * .8 * k * (i > 0), z + d * w[i + 1] * (.8 if i < len(L) - 3 else .1) * k * (not end)
                P_ = [a0 + n * w[i] * k, *([z0 + n * w[i + 1] * k, z0 - n * w[i + 1] * k] if not end else [a + (z - a) * .35 + n * w[i] * 1.25 * k, z + d * tip * k * .5, a + (z - a) * .35 - n * w[i] * 1.25 * k]), a0 - n * w[i] * k]
                b.outline((-thick[layer] * h, thick[layer] * h), A(P_) - L[0], tones[i][layer])

    def ear(self, part, root, tip, look, wide, thick, coat, heart, end=None, h=None, shape=((0, .72), (.18, 1.0), (.45, .84), (.72, .50), (1, .06)), rim=.30, deep=1, tipped=.70, glow=None):
        """a pointed ear: a thick sheet with a stair as its outline, its heart hollow by `deep` squares. root, tip = places, look = where its hollow looks; end = the tone of its tip from the share `tipped` on;
        glow = (part, colour): the heart shines"""
        h, root, d = h or self.h, A(root), A(tip) - root
        long, up = np.linalg.norm(d), unit(d)
        n = unit(A(look) - up * (A(look) @ up))
        R = np.stack([n, np.cross(up, n), up], 1)           # through it (to the front), across, up
        line = lambda k, a, z: [(s * wide * w * k, a + (z - a) * t) for s, q in ((1, shape), (-1, shape[::-1])) for t, w in q]         # noqa: E731
        b = self.block(part, root, R, h).outline((-thick, thick), line(1, 0, long), coat)
        b.ops.append(("outline", ((thick - deep * h, 9), A(line(1 - rim, long * .10, long * (1 - rim * .8)))), 0, 2.0, "cut", True))
        b.stripe((thick - (deep + 1.01) * h, thick - deep * h + .001), line(1 - rim, long * .10, long * (1 - rim * .8)), heart)
        if glow:
            self.light(glow[0], glow[1], root, R, h).outline((thick - (deep + 1) * h, thick - deep * h + .02), line(1 - rim * 1.5, long * .12, long * (1 - rim)))
        if end:
            b.stripe((-9, 9), [(-9, long * tipped), (9, long * tipped), (9, 99), (-9, 99)], end)
        return b

    def plume(self, part, path, sizes, tones, s=None, up=None, flat=.8, h=None, rc=.55, **how):
        """one swelling tail or lock: rings that keep their size, so that it goes from ring to ring in one clear step. path = places, sizes = half widths along it, tones = one for each ring, s = where along it they
        begin and end (0..1), or evenly. up = its flat side; None: it bends up and down only"""
        line = P.Line([(*p, r, r * flat) for p, r in zip(path, sizes)], up or (0, 0, 1))
        if up is None:
            line.up = lambda u: np.cross((1, 0, 0), np.diff([[np.interp(e, np.linspace(0, 1, 400), c) for c in line.p.T[:3]] for e in (max(0, u - .01), min(1, u + .01))], axis=0)[0])
        s = np.linspace(0, 1, len(tones) + 1) if s is None else s
        q = [line.at(u) for u in s]
        h = h or self.section(q)
        self.line, out = line, []
        for i, (a, z, u, v) in enumerate(zip(q, q[1:], s, s[1:])):
            w, t = line.at((u + v) / 2)[2:]
            out.append(self.ring(part, (*a[:2], w, t), (*z[:2], w, t), tones[i], h=h, **{**dict(gap=0, edge=None, core=None, rc=rc, dull=.88, shine=.10), **{k: x(i) if callable(x) else x for k, x in how.items()}}))
        return out

    lit = staticmethod(lambda glow: glow)

    def cloud(self, part, puffs, h=.19, top="cloud", foot="mist", power=2.3, high=1.4):
        """round puffs of cloud, balls in steps, white above and blue below: ((x, y, z), half their size)"""
        for c, k in puffs:
            c = A(c) + (.029, .017, .023)                   # beside the grid of head and body: no two faces in one plane

            def tint(name, V_, N, z=c[2] - np.max(k) * .9, s=np.max(k) * high):
                u = np.clip((V_[:, 2:] - z) / s, 0, 1)
                return (self.hue(foot) * (1 - u) + self.hue(top) * u) * (.62 + .38 * self.plain("255,255,255", V_, N) / 255)
            self.block(part, c, None, h, tint).egg((0, 0, 0), (np.floor(A(k) * np.ones(3) / h + .5) + .1) * h, top, power=power)

    def look(self, f, head, at, way, wide, colour, beam_=True, lash=None, level=0.0, **k):
        """the eye of the kit in a head; beam_ = False: without the beam over it, for a gentle face; lash = (tone, degrees, half length, height, how far over its middle) in shares of its width: a slim stroke instead; level = how much of the tilt of the head the eye does not follow"""
        n = {q: len(v) for q, v in self.cells.items()}
        u = unit(f.R @ A(0, 0, 1) * (1 - level) + A(0, 0, level))
        self.eye(head, f.at(at), f.R @ A(way), wide * f.k, colour, u, **k)
        if not beam_:
            new = self.cells["Head"][n.get("Head", 0):]
            self.cells["Head"] = self.cells["Head"][:n.get("Head", 0)] + new[::2]
        for s in (1, -1) if lash else ():
            tone, slant, long, high, over = lash
            w, d = wide * f.k, unit(f.R @ (A(way) * (s, 1, 1)))
            x = unit(np.cross(u, d)) * s
            E = np.stack([x * s, -d, np.cross(x * s, -d)], 1) @ turn(y=-slant * s)
            o = f.at(A(at) * (s, 1, 1)) + E @ A(.04 * w * s, 0, over * w)
            self.cuboid("Head", o, E, A(-long * w, -.10 * w, 0), A(long * w, .2 * w, high * w), tone)


CAT = ("........KKKK.", "...KKKKKKDIKK", "..KKDDDDDDIIK", ".KDDDPPPDIIIK", ".KIIPPPPPIIK.", "KIIIPWWPPIIK.", "KIIIPWWPPIIK.", "KIIIIPPPIIWK.", ".KIIIIIIIIK..", "..KKKKKKKK...")          # large and clear, drawn up a little to the temple
ROUND = (".KKKKKKKKK.", "KKDDDDDDDKK", "KDDPPPPDDDK", "KDPPPPPPDIK", "KIPWWPPPIIK", "KIPWWPPPIIK", "KIPPPPPPIIK", "KIIPPPPIIWK", ".KIIIIIIIK.", "..KKKKKKK..")          # for a gentle one
SLY = ("...........KKK", ".......KKKKIIK", "...KKKKIIIIIIK", ".KKIIPPIIIIIKK", "KKIWWPPIIIDKK.", "KIIWWPPDDDKK..", "KKKKKKKKKKK...")           # a fox: narrow, drawn up to the temple


def worn_off(s, *names):
    """for a PAINT function: what was made here is finished, neither the painter nor lean() of _bare.py touches it"""
    for n in names or ("Head", "Jaw"):
        for q in s.parts[n]:
            q["skin"] = False


def own(got, m, keep=("Head", "Jaw")):
    """the pieces of a Mold go into the parts of a HAIR function; head and jaw count as the animal itself until they are painted (worn_off): or the blocks of the neck would give way to them as to a collar"""
    for n, q in m.pieces().items():
        got[n] = [dict(p, skin=True, soft=True) if n in keep else p for p in q]
    return got


def fox(m, f, long=1.0, eye=(120, 240, 255), rows=SLY, wide=.66, brow=None, ears=1.0, gape=0.0, nose="nose", ruff=1.0, slant=21, stripe="coat", fang_=True, look=(.62, -1, .05), at=(.55, -.60, .13), lid=None, ear_tones=("coat", "heart", "tip"), ear_at=((.56, .30, .50), (.98, .52, 1.95)), ear_wide=.44, glow=None, frame_tones=("coat", "brow", "coat*1.1")):
    """a fox: a narrow wedge from broad cheeks to a small nose, four boxes and a cheek on each side that is turned outwards and runs out behind in points; large ears far apart. tones: coat, white, nose, brow, heart, tip"""
    y = lambda v: v if v > -.7 else -.7 + (v + .7) * long                                                       # noqa: E731    only the snout gets longer
    e = m.h / f.k                                           # one square
    b = m.boxes("Head", f, [(.76, (-.22, .80), (-.06, .58)), (.62, (-.22, .80), (-.36, .68)), (.62, (-.54, -.10), (-.06, .44)), (.50, (-.54, -.10), (-.06, .54)), (.40, (-.54, .4), (-.36, 0)), (.62, (.70, 1.00), (-.30, .44))], "coat")
    c = m.boxes("Head", f, [(.40, (y(-.84), -.50), (-.32, .26)), (.29, (y(-1.18), -.60), (-.32, .14)), (.20, (y(-1.48), y(-1.1)), (-.32, .06))], "white")
    if stripe:                                              # the bridge has the colour of the brow
        c.paint((-.26, .26), (y(-.90), 9), (.05, 9), stripe).paint((-.13, .13), (y(-1.36), 9), (.01, 9), stripe)
    c.paint((-9, 9), (-9, 9), (-9, -.32 + 1.1 * e), "lip")
    m.boxes("Head", f, [(.115, (y(-1.58), y(-1.40)), (-.04, .115)), (.07, (y(-1.60), y(-1.42)), (-.09, .07))], nose)
    # the cheeks: white wedges that open to the back, three points behind
    cheeks = []
    for s in (1, -1):
        R = f.R @ turn(z=-33 * s)
        q = m.block("Head", f.at((.40 * s, -.62, 0)), R, k=f.k)
        cheeks.append(q)
        out = lambda a, z: sorted((a * s, z * s))                                                                # noqa: E731, B023
        q.box(out(-.40, .10), (-.10, .70), (-.32, -.19), 0, "white").box(out(-.40, .10), (.36, .74), (-.32, .0), 0, "white").box(out(-.40, .16), (.30, .98 * ruff), (-.50, -.06), 0, "white").box(out(-.30, .10), (.50, 1.24 * ruff), (-.62, -.26), 0, "white").box(out(-.30, .10), (.60, 1.12 * ruff), (-.16, .12), 0, "white")
        q.paint((-9, 9), (-9, .16), (-.32, -.32 + 1.1 * e), "lip").paint((-9, 9), (.16 - 1.1 * e, .16), (-.32, -.32 + 2.6 * e), "lip")          # the corner of the mouth goes up: it smiles
    if fang_:
        for s in (1, -1):
            m.cuboid("HeadFace", f.at((.145 * s, y(-1.28), -.32)), f.R, A(-.04, -.04, -.11) * f.k, A(.04, .04, .06) * f.k, "fang")
    m.boxes("HeadFace", f, [(.12, (y(-1.38), -.50), (-.34, -.26))], "mouth", h=m.h * .8)
    # the jaw
    J = Frame(f.at((0, -.42, -.32)), 0, f.k)
    J.R = f.R @ turn(x=gape)
    j = m.boxes("Jaw", J, [(.29, (-.62, .06), (-.20, -.04)), (.17, (y(-1.36) + .42, .06), (-.16, -.04)), (.34, (-.26, .42), (-.24, -.04))], "white")
    m.boxes("JawFace", J, [(.13, (y(-1.34) + .42, -.10), (-.06, .02))], "tongue", h=m.h * .8)
    m.look(f, [b, c], at, look, wide, eye, False, rows=rows, tones=frame_tones, lid=lid, proud=.5, lash=brow)
    for s, t in ((1, "L"), (-1, "R")):
        a, z = (A(p) * (s, 1, 1) for p in ear_at)
        z = a + (z - a) * ears
        m.ear("Ear" + t, f.at(a), f.at(z), f.R @ A(.34 * s, -1, .1), ear_wide * f.k, .13 * f.k, *ear_tones, glow=(("Ear%sGlow" % t, glow) if glow else None))
    return b, c, j, cheeks


def dog(m, f, eye=(120, 240, 255), rows=ROUND, wide=.56, gape=13, at=(.56, -.62, .14), look=(.50, -1, .06), ears=(((.50, .30, .50), (.92, .42, 1.40)), ((.92, .42, 1.40), (1.16, .02, 1.16))), lid=None):
    """a young dog: a broad skull, a short square snout with soft flews, its mouth open with the tongue out, the tips of its ears folded over. tones: coat, dark, white, nose, brow, heart"""
    e = m.h / f.k
    b = m.boxes("Head", f, [(.80, (-.24, .78), (-.12, .60)), (.66, (-.24, .78), (-.40, .70)), (.68, (-.58, -.10), (-.12, .44)), (.54, (-.58, -.10), (-.12, .54)), (.46, (-.58, .4), (-.40, 0)), (.64, (.70, 1.0), (-.34, .48))], "coat")
    b.paint((-.13, .13), (-9, .30), (0, 9), "white")        # a blaze runs up between the eyes
    c = m.boxes("Head", f, [(.44, (-.98, -.82), (-.40, .20)), (.44, (-.90, -.50), (-.40, -.29)), (.17, (-.90, -.50), (-.40, .20)), (.40, (-1.26, -.82), (-.40, .12)), (.32, (-1.34, -1.2), (-.36, .06))], "white")          # beside the eyes it is only as broad as the bridge
    for s in (1, -1):                                       # the flews hang over the lower jaw
        c.box(sorted((.10 * s, .47 * s)), (-1.22, -.62), (-.50, -.16), 0, "white")
        R = f.R @ turn(z=-20 * s)
        out = lambda a, z: sorted((a * s, z * s))                                                                # noqa: E731, B023
        m.block("Head", f.at((.58 * s, -.46, 0)), R, k=f.k).box(out(-.34, .16), (-.06, .74), (-.44, -.33), 0, "white").box(out(-.34, .22), (.30, .96), (-.56, -.10), 0, "white").box(out(-.3, .14), (.42, 1.10), (-.36, .10), 0, "white")
    m.boxes("Head", f, [(.20, (-1.46, -1.22), (-.02, .20)), (.13, (-1.48, -1.24), (-.10, .18))], "nose")
    m.boxes("Head", f, [(.51 * e, (-1.36, -1.2), (-.40, -.06))], "nose", h=m.h * .5)
    m.boxes("HeadFace", f, [(.34, (-1.20, -.44), (-.44, -.34))], "mouth", h=m.h * .8)
    for s in (1, -1):
        m.cuboid("HeadFace", f.at((.25 * s, -1.16, -.44)), f.R, A(-.055, -.05, -.18) * f.k, A(.055, .05, .06) * f.k, "fang")
    J = Frame(f.at((0, -.40, -.44)), 0, f.k)
    J.R = f.R @ turn(x=gape)
    j = m.boxes("Jaw", J, [(.38, (-.66, .16), (-.22, .02)), (.33, (-.84, .16), (-.22, .02)), (.26, (-.90, 0), (-.18, .0))], "white")
    j.box((-.29, .29), (-.80, 0), (-.06, 9), 0, cut=True)
    m.boxes("JawFace", J, [(.27, (-.79, .06), (-.14, -.04))], "mouth", h=m.h * .8)
    m.boxes("JawFace", J, [(.17, (-.84, .0), (-.06, .06)), (.16, (-1.0, -.78), (-.08, .05)), (.14, (-1.06, -.92), (-.26, .02))], "tongue", h=m.h * .8)
    m.look(f, b, at, look, wide, eye, False, rows=rows, tones=("coat", "dark_", "coat*1.1"), lid=lid, proud=.5)
    for s, t in ((1, "L"), (-1, "R")):
        for i, (a, z) in enumerate(ears):
            a, z = (A(p) * (s, 1, 1) for p in (a, z))
            if not i:
                m.ear("Ear" + t, f.at(a), f.at(z), f.R @ A(.34 * s, -1, .1), .40 * f.k, .11 * f.k, "ear", "heart", shape=((0, .80), (.3, 1.0), (.7, .92), (1, .72)))
            else:                                           # the tip that falls forward
                m.ear("Ear" + t, f.at(a) - unit(f.R @ (z - a)) * .10, f.at(z), f.R @ A(.2 * s, -.5, 1), .29 * f.k, .11 * f.k, "ear", "ear", shape=((0, 1), (.4, .86), (.75, .52), (1, .2)))
    return b, c, j


def horse(m, f, eye=(255, 120, 220), rows=None, wide=.44, at=(.415, -.42, .13), look=(1, -.42, .02), long=1.0, ears=True, brow=None, gape=0.0):
    """a horse: a deep round cheek, a long straight line from the forehead to the nostrils, a fine muzzle that swells a little; its eyes at the sides, small ears that stand up. tones: coat, muzzle, pit, lip, brow, heart"""
    e, y = m.h / f.k, lambda v: v if v > -.6 else -.6 + (v + .6) * long
    b = m.boxes("Head", f, [(.44, (-.30, .46), (-.56, .30)), (.40, (-.42, .56), (-.44, .42)), (.36, (-.62, .40), (-.40, .36)), (.30, (-.30, .52), (-.30, .50))], "coat")
    c = m.boxes("Head", f, [(.32, (y(-1.02), -.50), (-.38, .29)), (.27, (y(-1.50), -.80), (-.34, .21)), (.20, (y(-1.44), -.70), (-.34, .25))], "coat")
    c.box((-.29, .29), (y(-1.86), y(-1.42)), (-.40, .15), 0, "muzzle").box((-.23, .23), (y(-1.94), y(-1.5)), (-.36, .09), 0, "muzzle").box((-.20, .20), (y(-1.80), y(-1.4)), (-.3, .19), 0, "muzzle")
    c.paint((-9, 9), (-9, y(-.98)), (-9, -.40 + 1.05 * e), "lip")
    for s in (1, -1):                                       # nostrils
        c.box(sorted((.29 * s, (.29 - 1.1 * e) * s)), (y(-1.80), y(-1.80) + 2 * e), (-.12, -.12 + 2 * e), 0, cut=True)
        c.paint(sorted((.16 * s, (.29 - .9 * e) * s)), (y(-1.84), y(-1.60)), (-.14, .06), "pit")
    J = Frame(f.at((0, -.36, -.42)), 0, f.k)
    J.R = f.R @ turn(x=gape)
    j = m.boxes("Jaw", J, [(.25, (y(-1.02) + .36, .20), (-.13, .06)), (.22, (y(-1.76) + .36, .1), (-.10, .03))], "coat")
    j.paint((-9, 9), (-9, y(-1.36) + .36), (-9, 9), "muzzle")
    m.look(f, [b, c], at, look, wide, eye, False, rows=rows or P.FIERCE, tones=("coat", "brow", "coat*1.05"), proud=.5, lash=brow, level=.72)
    for s, t in ((1, "L"), (-1, "R")) if ears else ():
        m.ear("Ear" + t, f.at((.23 * s, .30, .36)), f.at((.36 * s, .22, 1.26)), f.R @ A(.4 * s, -1, .1), .20 * f.k, .07 * f.k, "coat", "heart", shape=((0, .74), (.35, 1.0), (.7, .62), (1, .10)), h=m.h * .8)
    return b, c, j


def shin(m, part, knee, foot, tones, hoof=("gold", "brass", "shine"), cuff=None, k=1.0, high=.52, hind=False):
    """the lower leg of a horse: a knee (or a hock) that stands out, a slim cannon, a fetlock, a pastern that leans, a hoof that widens to the ground in three steps. tones = knee, cannon, fetlock; cuff = (field, rim)"""
    K, (x, y) = A(knee), foot[:2]
    fet, top = A((x, y + .20, high + .40)), A((x, y + .02, high * .80))
    R = V.along(K, fet)                                     # x to its left, y down the leg, z to the front or the back
    L = np.linalg.norm(fet - K)
    b = m.block(part, K, R, m.h)
    b.box((-.21 * k, .21 * k), (-.24, .20), (-.24 * k, .24 * k), 0, tones[0]).box((-.17 * k, .17 * k), (-.30, .30), (-.20 * k, .20 * k), 0, tones[0])
    if hind:                                                # the point of the hock
        d = 1 if R[1, 2] > 0 else -1
        b.box((-.13 * k, .13 * k), (-.30, .02), sorted((0, d * .36 * k)), 0, tones[0])
    b.box((-.13 * k, .13 * k), (.1, L), (-.155 * k, .155 * k), 0, tones[1])
    m.block(part, fet, None, m.h).box((-.18 * k, .18 * k), (-.20 * k, .20 * k), (-.16, .15), 0, tones[2])
    m.block(part, fet, V.along(fet, top), m.h).box((-.15 * k, .15 * k), (0, np.linalg.norm(top - fet) + .06), (-.16 * k, .16 * k), 0, tones[2])
    h = m.block(part, (x, y, 0), None, m.h)
    for w, a, z, t in ((.29, 0, .14, hoof[2]), (.27, .14, .30, hoof[0]), (.25, .30, high * .80, hoof[0]), (.27, high * .80, high, hoof[1])):
        h.box((-w * k, w * k), (-(w + .05 + .06 * (z < .2)) * k, (w - .02) * k), (a, z), 0, t)
    if cuff:
        c = m.block(part, K + (fet - K) * .52, R, m.h * .8)
        for w, t in ((.27, cuff[1]), (.30, cuff[0])):
            e = .20 if w < .3 else .11
            c.box((-w * k * .9, w * k * .9), (-e, e), (-w * k, w * k), 0, t)


def upper(m, part, hip, elbow, knee, sizes, tones, side):
    """the upper leg of a horse in two boxes: shoulder or thigh, then the forearm or gaskin that gets slim to the joint. sizes = (half width, half depth) above, at the elbow, at the knee; tones = above, below, border"""
    a, e, k = A(hip), A(elbow), A(knee)
    R, L = V.along(a, e), np.linalg.norm(e - a)
    (w0, d0), (w1, d1), (w2, d2) = sizes
    b = m.block(part, a, R, m.h).slab([(-.10, w0 * .86, -d0 * .82, d0 * .82), (.12 * L, w0 * .86, -d0 * .82, d0 * .82), (.121 * L, w0, -d0, d0), (.62 * L, w0, -d0, d0), (.621 * L, (w0 + w1) / 2, -(d0 + d1) / 2, (d0 + d1) / 2), (1.12 * L, (w0 + w1) / 2, -(d0 + d1) / 2, (d0 + d1) / 2)], m.h * 1.2, tones[0])
    R2, L2 = V.along(e, k), np.linalg.norm(k - e)
    c = m.block(part, e, R2, m.h).slab([(-.20, w1, -d1, d1), (.45 * L2, w1, -d1, d1), (.451 * L2, (w1 + w2) / 2, -(d1 + d2) / 2, (d1 + d2) / 2), (.80 * L2, (w1 + w2) / 2, -(d1 + d2) / 2, (d1 + d2) / 2), (.801 * L2, w2, -d2, d2), (L2 + .06, w2, -d2, d2)], m.h, tones[1])
    return b, c


def wolfmane(s, rows, tones, tip, streak=None, h=.095, on="Body|Mane|Leg..", axis=None, long_tip=1.0, broad=1.0):
    """the mane of a wolf on its finished body, for the end of a PAINT function: heavy locks in rows like roof tiles from behind the ears over neck and shoulders. They follow the skin and rise only at their tips, in the
    colour of the coat; the last fifth of each is a pointed wedge of four steps in the tone `tip` (long_tip, broad = its size), with a thin streak of light on it. rows = [(part, where it begins (y), how long, how wide, how high its crest stands over the
    middle of the back, how far its tips rise, [degrees round the body: 0 = the middle of the back, ...]), ...] from the LAST row to the first; axis = ((y, height of the middle of the trunk), ...)"""
    c = _crest.Crest(s.parts, s.o.PID, h=h, **tones)
    mid = lambda y: A((0, y, np.interp(y, *zip(*axis))))                                                          # noqa: E731
    for part, y0, long, wide, crest, rise, angles in rows:
        for g in sorted(angles, key=lambda g: -abs(g)):     # the middle one lies on top
            q, up = [], max(np.cos(np.radians(g * 1.3)), 0) * crest
            for t, off in ((0, -.10), (.24, .07 + up * .7), (.50, .10 + up), (.76, .12 + up), (1, rise + up)):
                r = np.radians(g * (1 + .16 * t))
                d, m = A((np.sin(r), 0, np.cos(r))), mid(y0 + long * t)
                p = c.hit(m, d, on)
                q.append((m if p is None else p) + d * off)
            for k in range(1, len(q)):                      # over a hollow it goes on straight
                q[k][2] = max(q[k][2], q[k - 1][2] - .42 * long * .26)
            r, L = np.radians(g), V.curve(A(q), 41)
            out = A((np.sin(r), 0, np.cos(r)))
            c.leaf("wolf", part, L[:36:5], out, wide, ("edge", "fire", "root"), h=h)
            a, way = L[30], unit(L[40] - L[31])             # the wedge comes out of the end of the lock and goes on as it does
            u = unit(out - way * (out @ way))
            R, k = np.stack([np.cross(way, u), way, u], 1), long * .105 * long_tip
            for n, (w, t) in enumerate(((.27, .16), (.20, .13), (.125, .10), (.055, .07))):
                c.cuboid(part, a + way * k * (n + .5), R, (-w * wide * broad, -k * (.62 if n else 1.1), -t * wide), (w * wide * broad, k * .5, t * wide), tip if n else tip + "*.90")
            if streak:
                c.cuboid(part, a + way * k * 1.6, R, (-.03 * wide, -k * 1.3, 0), (.03 * wide, k * 1.5, .180 * wide), streak)
    c.lay()


def mane(m, part, top, wide, long, tones, side=1, n=7, w=.60, ridge=True, h=None, back=.28, band=None):
    """the mane of a horse: heavy locks that part on the crest of the neck and fall down one side of it, long and short by turns, and a row of short ones that stand on the crest and lie back.
    top = places on the crest from the poll to the withers, wide = half widths of the neck there, long = (at the poll, in the middle, at the withers)"""
    L = V.curve(np.c_[A(top), A(wide)], 61)
    for j, (n_, k, off) in enumerate(((n - 1, .66, .10), (n, 1.0, .22))):                                       # the lower layer first
        for i in range(n_):
            t = (i + .5 * (j == 0) + .15) / n
            p, r = L[int(t * 60)][:3], L[int(t * 60)][3] + off
            l_ = np.interp(t, (0, .5, 1), long) * k * (1.0 if i % 2 else .84)
            q = [p + (-.10 * side, 0, -.06), p + (.16 * side, .02, .14 + off * .5), p + (r * side, .05, -.20), p + (side * (r + .06), .10 + back * .3 * l_, -.20 - .45 * l_), p + (side * (r - .02), back * l_, -.20 - l_)]
            m.leaf("mane", part, q, (side, 0, .62), w * (1.0 if j else 1.1), tones, h=h, **(dict(bands=band) if band and j else {}))
    for i in range(n - 1) if ridge else ():
        t = (i + .3) / (n - .6)
        p, d = L[int(t * 60)][:3], unit(L[min(60, int(t * 60) + 4)] - L[max(0, int(t * 60) - 4)])[:3]
        u = unit(np.cross(d, (1.0, 0, 0)))
        u = u if u[2] > 0 else -u
        m.leaf("mane", part, [p - u * .12 - d * .1, p + u * .22 + d * .14, p + u * .34 + d * .52, p + u * .30 + d * .92], u, w * .82, tones, h=h)


def horsetail(m, part, root, tones, long=1.0, w=.62, h=None, band=None):
    """the tail of the same locks: it rises out of the croup in one bow and falls: a middle lock over two at the sides over two below"""
    o = A(root)
    for x, k, dz, dy in ((.17, .74, -.10, -.16), (-.17, .74, -.10, -.16), (.30, .90, -.05, -.05), (-.30, .90, -.05, -.05), (0, 1.0, .06, .06)):
        q = [o + (x * .3, -.10, dz * .5), o + (x * .6, .46, .36 + dz), o + (x * 1.1, 1.06 + dy, .12 + dz), o + (x * 1.4, 1.46 + dy, -.72 * k * long), o + (x * 1.2, 1.66 + dy, -1.72 * k * long)]
        m.leaf("mane", part, q, (x * 1.2, .8, .6), w * (1.15 if not x else 1), tones, h=h, **(dict(bands=band) if band else {}))


def wing(m, part, root, out, up, arm, tips, bands, h=.12, notch=.88, sign=1):
    """a wing as one thick sheet in broad bands that follow its feathers: arm = [(outwards, up), ...] along its front edge, one for each tip; tips = the ends of the feathers; bands = [(share of the feather, tone, thickness in squares), ...]
    from the outermost to the arm"""
    y = unit(A(out) * (sign, 1, 1))
    z = unit(A(up) * (sign, 1, 1) - y * (A(up) * (sign, 1, 1) @ y))
    R = np.stack([np.cross(y, z), y, z], 1)
    arm, tips = A(arm), A(tips)
    g = np.arctan2(*(arm[0] - arm[-1])[::-1])               # the grid lies along the arm, so that its front edge is one line and no staircase
    T = A([(np.cos(g), -np.sin(g)), (np.sin(g), np.cos(g))])
    arm, tips = arm @ T, tips @ T
    R = R @ np.block([[np.ones((1, 1)), np.zeros((1, 2))], [np.zeros((2, 1)), T]])
    n_ = unit(np.stack([-np.gradient(arm, axis=0)[:, 1], np.gradient(arm, axis=0)[:, 0]], 1))
    n_ = n_ if n_[0] @ (tips[0] - arm[0]) < 0 else -n_
    for a, z, w, t in ((0, len(arm) // 2, .02, bands[-1][2] - 2), (len(arm) // 2, len(arm) - 1, .12, bands[-1][2] + 1)):          # the arm itself: a bar that lies over the front edge
        m.block(part, A(root) * (sign, 1, 1), R, h).outline((-t * h, t * h), [*(arm[a:z + 1] + n_[a:z + 1] * (w + .13)), *(arm[a:z + 1] - n_[a:z + 1] * w)[::-1]], bands[-1][1])
    for k, tone, t in bands:
        e = arm + (tips - arm) * k
        low = []
        for i in range(len(e)):
            low.append(e[i])
            if i < len(e) - 1:
                m_ = (arm[i] + arm[i + 1]) / 2
                low.append(m_ + ((e[i] + e[i + 1]) / 2 - m_) * (notch if k > .3 else 1))
        m.block(part, A(root) * (sign, 1, 1), R, h).outline((-t * h, t * h), [*arm[::-1], *low], tone)
    return R
