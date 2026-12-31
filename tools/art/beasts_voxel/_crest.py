"""_crest: fires, spikes, quills, manes, feathers and big tails of real blocks for the block pets, built with the kit of the plates (tools/art/beasts_plates/_plates.py). The owner, 31 December:
"Alot of the issues i had was just spikes and fires in the back being low quality".
Use it at the END of a pet's PAINT function in _bare_<group>.py: then its body is finished blocks, and c.top() / c.hit() say where its skin really is. Example (MagmaHound in _bare_dogs.py shows all of it):
    c = _crest.Crest(s.parts, s.o.PID, fresh="ManeFace ManeGlow", edge=(120, 20, 16), fire=(255, 122, 20), root=(255, 196, 60))    # fresh = the old parts that go; colours are names or "r,g,b", with a factor: "edge*.8"
    row = [(0, y) for y in (-1.6, -1.0, -.4)]                               # places on the back: x to its left, -y to the front
    c.seam("Body", "BodyGlow", [c.top(*p) for p in row], .34)               # the glowing crack in which the row stands
    c.fires("ManeFace", "ManeGlow", row, high=(1.0, 1.3, .8))               # the fire; high = one for each place, or a few that are spread over the row
    c.lay()                                                                 # puts all of it into the creature and names faces in one plane
In HAIR the old pieces must be gone already, or the blocks of the body make room for them: got["ManeFace"] = crumb(place inside of the body), or return bald(done, "Tail TailGlow", Head=lambda a, z, c: z[2] > 5).

    c.top(x, y, on="Body")  c.hit(o, d, on="Body")      the skin above a place of the ground; the outermost skin from o in the direction d. on = a pattern of parts
    c.fires(part, glow, places, high, wide=.46, bend=.5, out=0, on="Body")      a row of tongues along a back line; places = (x, y) or (x, y, z); out = degrees that they lean to their side
    c.tongue(part, glow, o, R, high, wide, bend=.5)      one tongue: R = (through it, the way it is blown, up); dark edge, main colour, core of light. glow = None: no light.
                                                         tones=(edge, tip, root), shine=False: the same form as a plate of armour, for a crest of plates (Cinder Salamander)
    c.seam(part, glow, points, wide)                     a crack of light with a rim of armour on both sides, for a row to stand in
    c.torch(part, glow, o, up, high, wide, n=4)          the flame at a tail's end: tongues round a core of light, one tall in the middle
    c.horns(part, places, high, wide=.42, bend=30, out=0, tones=5 colours from foot to tip)      a row of plate horns, each in a collar ("armour"); c.spike(part, o, R, high, wide) = one
    c.shard(part, glow, o, R, high, wide)                a crystal: stepped, pale tip, a framed streak of light on both sides (the crown of the Frozen Hydra)
    c.chain(part, points, long, wide, r, tones)          links of square bars
    c.quill / c.lock / c.feather(part, points, up, wide, tones=(edge, heart, ridge), bands=((from, to, tone), ...), glow=None)      a thick stepped blade along a line of places from its root to its tip;
                                                         up = where its broad side looks. quill = straight sides and a point, lock = heavy in its upper third, feather = broadest near its round end
    c.tiles(part, rows, long, wide, lift, ...)           quills or locks that overlap like roof tiles: rows = [[(place, out of the skin, the way they fall), ...], ...] from the LAST row to the first
    c.cards(part, o, R, angles, longs, wide, ...)        a fan of feathers: R = (through it, outwards, up), angles in degrees from outwards to up
    c.drape(part, points, up, layers, paints)            a sheet of any outline bent along a line: a scarf, a cape, a fin along a tail
    c.shield(part, o, out, wide, high)  c.tine(part, glow, o, R, high, wide, tones)      a hanging plate of armour; a tine with a tip of light. c.twins("EarL", ..) after lay(): the right side in the mirror
    c.rings(part, Line([(x, y, z, half width), ...]), numbers from 0 to 1, tone)      a tail of plate rings; c.fin(...) a wing or a fin in one sheet; c.blade, c.horn, c.ring, c.block: see _plates.py
Look: python qa/detail/g1231/look.py out.jpg <Id> size=900 [views=fq,bq,side] [only] [small] [zoom=1.5 at=x,y,z] [pose=Jaw:20,0,0] = before beside after in the light of the hub.
A pet without a light on its body may get one: glow=("BodyGlow", colour) makes the part, it hangs on "Body".
glow parts have ONE colour, that of the pet's file; glow=(name, colour) gives a new one. Sizes are units of the recipe; h = the side of a block (.65 of those of the body when left out)."""
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_was = list(sys.path)
sys.path.append(os.path.join(os.path.dirname(HERE), "beasts_plates"))
import _plates as P  # noqa: E402
sys.path[:] = _was
import _voxel as V  # noqa: E402

A, unit, Line, frame, fan, inner, turn = V.A, V.unit, P.Line, P.frame, P.fan, P.inner, V.turn
UP = A(0, 0, 1)
#            how far along (0..1), half its width there (1 = the widest)
SHAPES = dict(fire=((0, .24, .50, .76, 1), (.80, 1, .80, .43, .04)), bud=((0, .16, .38, .62, .82, 1), (.40, .70, 1, .80, .44, .05)), lock=((0, .28, .62, .86, 1), (.66, 1, .78, .40, .10)),
              quill=((0, .25, .58, .84, 1), (.80, 1, .84, .44, .08)), feather=((0, .20, .66, .88, 1), (.52, .80, 1, .74, .26)))


def spread(v, n):
    """one number for each of n places: a number, a list of n, or a few that are spread evenly"""
    v = np.atleast_1d(A(v))
    return v if len(v) == n else np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(v)), v)


def without(pieces, gone):
    """for HAIR: the pieces of a part without the closed bodies that go: gone(their lower corner, their upper corner, their mean colour)"""
    import _cubes
    out = []
    for q in pieces:
        body, places, _, tones, _, face = _cubes.bodies(q)
        bad = {i for i in np.unique(body) if gone(places[body == i].min((0, 1)), places[body == i].max((0, 1)), tones[body == i].mean((0, 1)))}
        F = [f for j, f in enumerate(q["F"]) if j not in set(face[np.isin(body, list(bad))])] if bad else q["F"]
        if len(F):
            out.append({**q, "F": F})
    return out


def bald(done, names, **gone):
    """for HAIR: the parts in names lose everything (the Crest has them in fresh and makes them anew), others lose the bodies that gone[part](from, to, colour) is true for"""
    return {**{n: [] for n in names.split()}, **{n: without(done[n], f) for n, f in gone.items()}}


def facing(out, up=UP):
    """a frame for a plate that looks to `out`: x = out, y = to its left, z = up"""
    x = unit(A(out))
    z = unit(A(up) - x * (A(up) @ x))
    return np.stack([x, np.cross(z, x), z], 1)


class Strip(P.Plate):
    """a plate that is bent along a line: its long faces are cut every few squares, so that they can follow"""
    def cells(self):
        full, o, names = super().cells()
        odd = (np.arange(full.shape[1]) // 3 % 2)[None, :, None]
        return np.where(full > 0, full * 2 - odd, 0), o, ["-", *[n for n in names[1:] for _ in (0, 1)]]


class Crest(P.Pet):
    def __init__(self, parts, pid, h=None, fresh="", **tones):
        """parts = {name: [pieces]} of the finished creature, fresh = those of them that are made anew here (the others keep what they have and get the new things on top)"""
        old = json.load(open(os.path.join(P.OLD, pid + ".json"), encoding="utf-8"))
        main = getattr(getattr(sys.modules.get("_bare"), "MAIN", None), "STEP", [.1])[0]
        self.id, self.old, self.all, self.fresh, self.h, self.mid = pid, old, parts, fresh.split(), h or main * .65, 0
        self.tones = {**dict(deep=(22, 20, 44), rim=(236, 240, 250), fang=(250, 250, 244), dark=V.INK, armour=(60, 48, 72), edge=(116, 18, 18), fire=(255, 116, 18), root=(255, 190, 50),
                             foot=(44, 34, 56), mid=(110, 92, 120), tip=(240, 226, 206)), **tones}
        self.info = {q["name"]: q for q in old["parts"]}
        old["height"] /= old["scale_from_design"]           # flicker() measures as large as the game shows it
        self.cells, self.parts, self.glow, self.count, self.dice, self.fade, self.skins = {}, {}, {}, len(parts), np.random.default_rng(8), {}, {}

    def hue(self, tone):
        """a colour may carry several factors, as in gold*1.1*.6"""
        name, *k = tone.split("*")
        return super().hue(name) * np.prod([float(v) for v in k])

    # ---- the skin

    def hit(self, o, d, on="Body"):
        """the outermost place of the skin from o in the direction d, or None"""
        if on not in self.skins:
            T = [A(q["V"])[[(f[0], f[i], f[i + 1])]] for n, ps in self.all.items() if re.fullmatch(on, n) for q in ps if q.get("skin") for f in q["F"] for i in range(1, len(f) - 1)]
            self.skins[on] = np.concatenate(T)
        T, o, d = self.skins[on], A(o), unit(d)
        a, u, w = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
        n = np.cross(d, w)
        det = (u * n).sum(1)
        ok = np.abs(det) > 1e-9
        det = np.where(ok, det, 1)
        s = ((o - a) * n).sum(1) / det
        m = np.cross(o - a, u)
        r, t = (m @ d) / det, (w * m).sum(1) / det
        t = t[ok & (s > -1e-4) & (r > -1e-4) & (s + r < 1.0001)]
        return o + d * t.max() if len(t) else None

    def top(self, x, y, on="Body"):
        p = self.hit((x, y, 0), UP, on)
        assert p is not None, "no skin of %s above %.2f, %.2f" % (on, x, y)
        return p

    def places(self, places, on):
        return [A(p) if len(p) == 3 else self.top(*p, on) for p in places]

    def lit(self, glow):
        """(name, colour) of a light"""
        return glow if not isinstance(glow, str) else (glow, tuple(self.info[glow]["glow_color"]))

    # ---- fire

    def zones(self, part, glow, h, thick, shape, high, wide, line, tint, o, R, lick=0):
        """three outlines in one another round a line in the plane of a block: a thin dark edge, the main colour, the core of light"""
        at, w = SHAPES[shape]
        t = np.linspace(0, 1, 15)
        c = line(t)
        d = unit(np.gradient(c, axis=0))
        n = np.stack([-d[:, 1], d[:, 0]], 1)

        def round_(less, end, c=c, n=n, wide=wide):
            """the outline drawn in by `less` on both sides, up to the share `end` of the line"""
            half = np.maximum(np.interp(np.maximum(t / end, at[1] * bool(less) * (shape == "fire")), at, w) * wide / 2 - less * (1 - .45 * t), 0)        # the inner ones stay broad down to the root
            k = (t <= end + 1e-9) & (half > h * .45)
            assert k.any(), "a tongue of %.2f is too narrow for squares of %.3f" % (wide, h)
            k[k.argmax():] = np.logical_and.accumulate(k[k.argmax():])
            half = np.where(k, half, h * .5)[:, None]
            q = np.flatnonzero(k)
            q = np.r_[q, min(q[-1] + 1, len(t) - 1)]
            return np.concatenate([c[q] + n[q] * half[q], (c[q] - n[q] * half[q])[::-1]])
        rim, core = max(1.1 * h, .14 * wide), max(2.1 * h, .29 * wide)
        b = self.block(part, o, R, h, tint)
        b.outline((-thick[0] * h, thick[0] * h), round_(0, 1), "edge").outline((-thick[1] * h, thick[1] * h), round_(rim, .95), "fire")
        if lick and wide > 6.5 * h:                                            # a second, small tip on its lee side
            e, l_ = c[4] - n[4] * wide * .14, lick * high
            c2 = V.curve([e, e - n[4] * l_ * .30 + d[4] * l_ * .24, e - n[4] * l_ * .50 + d[4] * l_ * .60, e - n[4] * l_ * .84 + d[4] * l_ * .92], 15)
            d2 = unit(np.gradient(c2, axis=0))
            for less, end, k, tone in ((0, 1, 0, "edge"), (rim, .92, 1, "fire")):
                b.outline((-thick[k] * h, thick[k] * h), round_(less, end, c2, np.stack([-d2[:, 1], d2[:, 0]], 1), wide * .58), tone)
            b.outline((-thick[1] * h, thick[1] * h), round_(rim, .95), "fire")
        if glow and wide > 5.4 * h:
            g = self.light(*self.lit(glow), o, R, h).outline((-thick[2] * h, thick[2] * h), round_(core, .66), "fire")
            g.o = b.o + R @ A(0, .013, -.012)               # its walls stand beside the squares of the flame, not in their planes
        return b

    def tongue(self, part, glow, o, R, high, wide, bend=.5, thick=(1, 2, 3), lick=.42, h=None, shape="fire", tones=("edge", "fire", "root"), shine=True):
        h, o = h or self.h, A(o)

        def line(t):
            return V.curve([(0, -.10 * high), (.03 * bend * high, .26 * high), (.20 * bend * high, .56 * high), (.58 * bend * high, .82 * high), (1.05 * bend * high, 1.0 * high)], len(t))

        def tint(name, V_, N):                              # it shines by itself: hardly any light and dark, from the root to the tip it gets redder
            u = np.clip((V_ - o) @ R[:, 2] / high, 0, 1)[:, None]
            if name.startswith("fire"):
                k = np.clip((u - .10) / .62, 0, 1)
                return (self.hue(tones[2]) * (1 - k) + self.hue(tones[1]) * k) * ((.93 + .07 * V.side_tone(N)) if shine else V.side_tone(N))
            return self.hue(tones[0]) * (1.15 - .20 * u) * ((.45 + .55 * V.side_tone(N)) if shine else V.side_tone(N))
        return self.zones(part, glow, h, thick, shape, high, wide, line, tint, o, R, lick)

    def fires(self, part, glow, places, high, wide=.46, bend=.5, out=0, on="Body", back=(0, 1, 0), sway=9, **how):
        """a row of tongues; each turns a little to the other side than the one before it, so that the row has depth from the front too"""
        q = self.places(places, on)
        for i, (p, z) in enumerate(zip(q, spread(high, len(q)))):
            e = 1 if i % 2 else -1
            up = turn(y=out * np.sign(p[0]) + (e * sway * .5 if not out else 0)) @ UP
            y = turn(z=e * sway) @ A(back)
            y = unit(y - up * (y @ up))
            self.tongue(part, glow, p - up * self.h, np.stack([np.cross(y, up), y, up], 1), z, z * wide if wide < 1 else wide, bend, **how)

    def seam(self, part, glow, points, wide, rim="armour", high=1.0, h=None):
        """a glowing crack: for each stretch a bar of light in a bed with a rim of two steps on both sides"""
        h, L = h or self.h, [A(p) for p in points]
        for i, (a, z) in enumerate(zip(L, L[1:])):
            R, long = V.along(a, z), np.linalg.norm(z - a)
            R = R if R[2, 2] > 0 else R * (-1, 1, -1)
            w, e = wide / 2, h * .4 * (i % 2)
            b = self.block(part, a, R, h)
            b.box((-w - h, w + h), (-h, long + h), (-3 * h, h * high), 0, rim).box((-w, w), (-h, long + h), (-3 * h, 2 * h * high), 0, rim + "*1.18").box((-w + h, w - h), (-9, 9), (-h, 9), 0, cut=True)
            if glow:
                self.cuboid(self.lit(glow)[0], a, R, A(-w + h * 1.02 + e * .1, -h * .9 - e * .3, -2 * h), A(w - h * 1.02 - e * .1, long + h * .9 + e * .3, h * (.45 + .1 * (i % 2))), "fire", self.lit(glow)[1])

    def torch(self, part, glow, o, up, high, wide, n=4, h=None, spin=45, lean=9, back=(0, 1, 0)):
        """a flame round a core: n tongues with their broad side outwards that close like a bud, a taller one in their middle"""
        h, o, F = h or self.h, A(o), frame(up, back)
        c = self.light(*self.lit(glow), o, F, h)
        c.box((-wide * .24, wide * .24), (-wide * .24, wide * .24), (-.04 * high, .50 * high), 0).box((-wide * .14, wide * .14), (-wide * .14, wide * .14), (.5 * high, .62 * high), 0)
        for q, k in ((90 - spin, 1.0), (180 - spin, .84)):                                                      # the tall one: two sheets that cross
            self.tongue(part, None, o, F @ turn(z=q), high * k, wide * .86 * k, .20 * (1 if q < 90 else -1), (1, 2, 2), 0, h, "bud")
        for i in range(n):                                  # in front of its broad sides stand lower ones, each with a streak of light
            g = F @ turn(z=spin + 360 / n * i)
            T = g @ turn(y=lean)
            self.tongue(part, glow, o + g[:, 0] * wide * .20, T, high * (.66 if i % 2 else .52), wide * .74, .24 * (1 if i % 2 else -1), (1, 2, 3), 0, h, "bud")

    # ---- horns and crystals

    def spike(self, part, o, R, high, wide, bend=30, tones=("foot", "foot*1.2", "mid", "mid*1.25", "tip"), collar="armour", deep=.75, steps=((.27, 1), (.24, .84), (.21, .66), (.17, .47), (.13, .28))):
        """a horn of plates that grow out of each other, each narrower and bent further back, in a collar of two steps. R = (to its side, back, up), wide = its width, or (across, front to back)"""
        wide, o, m = np.broadcast_to(wide, 2) * (1, deep if np.ndim(wide) == 0 else 1), A(o), len(steps) - 1
        if collar:
            for k, a, z in ((1.50, -.30, .14), (1.24, -.20, .28)):
                x = A(*(wide / 2 * k), 0)
                self.cuboid(part, o, R, -x + A(0, 0, a * wide[0]), x + A(0, 0, z * wide[0]), collar if k > 1.4 else collar + "*1.2")
        for i, (t, k) in enumerate(steps):
            T, x = R @ turn(x=-bend * i / m), A(*(wide / 2 * k), 0)
            self.cuboid(part, o, T, -x - A(0, 0, .03 * high if i else .10 * high), x + A(0, 0, high * t), tones[min(i, len(tones) - 1)])
            o = o + T @ A(0, 0, high * t)

    def horns(self, part, places, high, wide=.42, bend=30, out=0, on="Body", back=(0, 1, 0), lean=0, **how):
        """a row of them; wide = a share of their height, lean = degrees that they lie backwards at their root"""
        q = self.places(places, on)
        for p, z in zip(q, spread(high, len(q))):
            up = turn(y=out * np.sign(p[0])) @ turn(x=-lean) @ UP
            y = unit(A(back) - up * (A(back) @ up))
            self.spike(part, p - up * .04 * z, np.stack([np.cross(y, up), y, up], 1), z, z * wide, bend, **how)

    def shard(self, part, glow, o, R, high, wide, tones=("mid", "tip"), frame_="deep", collar="armour", h=None):
        """a crystal with blunt steps: broad in its lower half, a narrow pale end; on both sides a streak of light in a dark frame. R = (through it, back, up)"""
        o, w, t = A(o), wide / 2, wide * .30
        for k, a, z, tone in ((1, -.12, .46, tones[0]), (.76, .40, .74, tones[0] + "*1.12"), (.44, .70, 1.0, tones[-1])):
            self.cuboid(part, o, R, A(-t * (k + .15), -w * k, a * high), A(t * (k + .15), w * k, z * high), tone)
        for s in (1, -1):                                   # a small one leans on its foot, before and behind
            self.cuboid(part, o + R @ A(0, s * w * .80, 0), R @ turn(x=-7 * s), A(-t * .8, -w * .42, -.12 * high), A(t * .8, w * .42, (.36 if s > 0 else .27) * high), tones[0] + "*.92")
        if collar:
            self.cuboid(part, o, R, A(-t * 1.7, -w * 1.62, -.14 * high), A(t * 1.7, w * 1.62, .07 * high), collar)
        self.cuboid(part, o, R, A(-t * 1.27, -w * .40, .10 * high), A(t * 1.27, w * .40, .66 * high), frame_)
        if glow:
            self.cuboid(self.lit(glow)[0], o, R, A(-t * 1.36, -w * .22, .14 * high), A(t * 1.36, w * .22, .62 * high), "fire", self.lit(glow)[1])

    def chain(self, part, points, long, wide, r, tones=("mid", "tip")):
        """links of four square bars, every second one turned on its edge; they hang along a line of places. long, wide = a link, r = how thick its bars are"""
        L = V.curve(A(points), 61)
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]
        n = max(1, int(s[-1] / (long - 2 * r) + .3))
        for i in range(n):
            a, z = (A([np.interp(v / n * s[-1], s, c) for c in L.T]) for v in (i, i + 1))
            R = V.along(a, z, (1, 0, 0)) @ turn(y=90 * (i % 2) + 12)
            y, x, t = long / 2 + r * .2, wide / 2, r / 2
            for q, w, e in ((A(-x, -y, -t), A(-x + r, y, t), 0), (A(x - r, -y, -t), A(x, y, t), 0), (A(-x + r * .5, y - r, -t * .9), A(x - r * .5, y * .985, t * .9), 1), (A(-x + r * .5, -y * .985, -t * .9), A(x - r * .5, -y + r, t * .9), 1)):
                self.cuboid(part, (a + z) / 2, R, q, w, tones[e])

    def tine(self, part, glow, o, R, high, wide, tones, bend=16, share=.52):
        """a tine of plates that ends in a crystal of light. R = (to its side, back, up), share = how much of its height is horn"""
        self.spike(part, o, R, high * share, wide, bend * .5, tones, None, .9, ((.40, 1), (.34, .86), (.30, .74)))
        o = A(o) + (R @ turn(x=-bend * .3))[:, 2] * high * share
        T, w, m = R @ turn(x=-bend * .6), wide / 2, 1 - share
        for k, a, z in ((1.16, -.05, m * .42), (.86, m * .36, m * .72), (.50, m * .66, m)):
            self.cuboid(self.lit(glow)[0], o, T, A(-w * k, -w * k, a * high), A(w * k, w * k, z * high), "fire", self.lit(glow)[1])

    def shield(self, part, o, out, wide, high, up=UP, tones=("gold", "blue"), h=.08, thick=(1.5, 2.6), low=.36):
        """a hanging plate of armour that looks to `out`: a rim, a heart one step inside. low = where its lower corners are cut"""
        w = wide / 2
        P_ = A([(-w, high / 2), (w, high / 2), (w, -high * (.5 - low)), (w * .45, -high / 2), (-w * .45, -high / 2), (-w, -high * (.5 - low))])
        return self.block(part, o, facing(out, up), h).outline((-thick[0] * h, thick[0] * h), P_, tones[0]).outline((-thick[0] * h, thick[1] * h), P_ * (1 - 3 * h / wide, 1 - 3 * h / high), tones[1])

    # ---- blades along a line: quills, locks, feathers

    def bend(self, points, up):
        """for a block that is built straight and bent along a line: its frame (through it, along it, across it), the length of the line, what lays its places. up = where its broad side looks, one or one for each point"""
        L = V.curve(A(points), 41)
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]
        y = unit(np.gradient(L, axis=0))
        up = np.tile(A(up), (41, 1)) if np.ndim(up) == 1 else V.curve(A(up), 41)
        z = unit(up - y * (y * up).sum(1, keepdims=True))
        x, off = np.cross(y, z), self.nudge()

        def lay(q):
            g = lambda F: np.stack([np.interp(q[:, 1], s, c) for c in F.T], 1)                                  # noqa: E731
            return g(L) + g(z) * q[:, :1] - g(x) * q[:, 2:] + off
        return np.stack([z[20], y[20], -x[20]], 1), s[-1], lay

    def drape(self, part, points, up, layers, paints=(), h=None):
        """a sheet of any outline that is bent along a line: scarfs, capes, fins along a tail. layers = ((half as thick, in squares, [(how far along 0..1, across), ...], tone, or a light = its part or (part, colour)), ...),
        paints = (([(along, across), ...], tone), ...)"""
        h = h or self.h
        R, long, lay = self.bend(points, up)

        def strip(name, tint):
            b = Strip(np.zeros(3), R, h)
            b.part, b.bent, b.tint = name, lay, tint
            self.cells.setdefault(name, []).append(b)
            return b
        b = None
        for t, line, tone in layers:
            line = A(line) * (long, 1)
            if isinstance(tone, str) and tone.partition("*")[0] not in self.info:
                b = b or strip(part, lambda name, q, N: self.plain(name, lay(q @ R), N))
                b.outline((-t * h, t * h), line, tone)
                continue
            n, colour = self.lit(tone)
            self.glow[n] = tuple(colour)
            strip(n, lambda name, q, N, colour=colour: np.tile(A(colour), (len(q), 1))).outline((-t * h, t * h), line, "light")
        for line, tone in paints:
            b.stripe((-9, 9), A(line) * (long, 1), tone)
        return b

    def leaf(self, shape, part, points, up, wide, tones, thick=(1, 2, 3), bands=(), glow=None, h=None, ridge=.72):
        h = h or self.h
        R, long, lay = self.bend(points, up)

        def tint(name, q, N):
            u = np.clip((q @ R)[:, 1:2] / long, 0, 1)
            return self.plain(name, lay(q @ R), N) * (.80 + .26 * u)
        at, w = SHAPES[shape]
        half = lambda u, less: np.maximum(np.interp(u, at, w) * wide / 2 - less, 0)                              # noqa: E731
        name = [*tones, tones[-1]][:3] if len(tones) > 1 else tones * 3

        def make(b, layers):
            b.o, b.tint, b.part = np.zeros(3), b.tint or tint, part
            for t0, less, end, tone in layers:
                u = np.linspace(0, end, 25)
                e = np.where(half(u, less) > h * .45, half(u, less), 0)
                if t0 > thick[1]:                           # the ridge is one even bar with a narrow end
                    e = np.where(u < end * .8, 1, .5) * max(round(wide * .15 / h), 1) * h * (half(u, 0) > wide * .24)
                k = e > 0
                if k.sum() > 1:
                    b.outline((-t0 * h, t0 * h), np.r_[np.c_[u[k] * long, e[k]], np.c_[u[k] * long, -e[k]][::-1]], tone)
            return b
        b = Strip(np.zeros(3), R, h)
        make(b, [(thick[0], 0, 1, name[0]), (thick[1], max(1.1 * h, .14 * wide), .93, name[1]), *([(thick[2], max(2.2 * h, .33 * wide), ridge, name[2])] if len(tones) > 2 and not glow else [])])
        for a, e, tone in bands:
            b.stripe((-9, 9), [(a * long, -9), (e * long, -9), (e * long, 9), (a * long, 9)], tone)
        b.bent = lay
        self.cells.setdefault(part, []).append(b)
        if glow:
            n, colour = self.lit(glow)
            self.glow[n] = tuple(colour)
            g = Strip(np.zeros(3), R, h)
            g.tint = lambda t, q, N: np.tile(A(colour), (len(q), 1))
            make(g, [(thick[2], max(2.2 * h, .33 * wide), ridge, "light")])
            g.bent = lay
            self.cells.setdefault(n, []).append(g)
        return b

    def lock(self, part, points, up, wide, tones=("edge", "fire", "root"), **how):
        return self.leaf("lock", part, points, up, wide, tones, **how)

    def quill(self, part, points, up, wide, tones=("foot", "mid"), **how):
        return self.leaf("quill", part, points, up, wide, tones, **{"thick": (1, 2, 3), **how})

    def feather(self, part, points, up, wide, tones=("foot", "mid"), **how):
        return self.leaf("feather", part, points, up, wide, tones, **{"thick": (.6, 1.4, 2), **how})

    def tiles(self, part, rows, long, wide, lift=.35, curl=.25, shape="quill", tones=("foot", "mid"), sink=.12, **how):
        """rows that overlap like roof tiles. A row = [(place on the skin, out of the skin, the way they fall), ...]; long, wide, lift, tones may be functions of the number of the row.
        lift = how far the tips stand off (a share of the length), curl = how much of that comes only at the end"""
        of = lambda v, i: v(i) if callable(v) else v                                                             # noqa: E731
        for i, row in enumerate(rows):
            for p, n, d in row:
                p, n, l_ = A(p), unit(n), of(long, i)
                d, e = unit(A(d) - n * (A(d) @ n)), of(lift, i)
                q = [p - n * sink - d * .08 * l_, p + d * .30 * l_ + n * e * l_ * .30 * (1 - curl), p + d * .66 * l_ + n * e * l_ * .66 * (1 - curl * .5), p + d * l_ + n * e * l_]
                self.leaf(shape, part, q, n, of(wide, i), of(tones, i), **{k: of(v, i) for k, v in how.items()})

    def cards(self, part, o, R, angles, longs, wide, tones=("foot", "mid"), start=.0, arch=.0, **how):
        """a fan: feathers from one root, each a hair before the one below it"""
        for i, (g, l_) in enumerate(zip(np.radians(angles), spread(longs, len(angles)))):
            d = R @ A(0, np.cos(g), np.sin(g))
            q = A(o) + R[:, 0] * self.h * .9 * (i - len(angles) / 2)
            self.feather(part, [q + d * start, q + d * (start + l_ * .5) + R[:, 0] * arch * l_ * .5, q + d * (start + l_)], R[:, 0], wide, tones, **how)

    # ---- into the creature

    def crumb(self, part, at=None):
        """a part that has nothing any more keeps its name"""
        v = np.concatenate([A(q["V"]) for q in self.all["Body"]])
        self.parts[part] = [dict(V=(A(at) if at is not None else (v.min(0) + v.max(0)) / 2) + A([(0, 0, 0), (.02, 0, 0), (0, .02, 0), (0, 0, .02)]), F=[(0, 2, 1), (0, 1, 3), (0, 3, 2), (1, 2, 3)], C=np.full((4, 3), 60.0), U=np.zeros((4, 2)), smooth=False)]

    def twins(self, *names):
        """after lay(): the right side of these parts of the left one is made in the mirror"""
        for n in names:
            self.all[n.replace("L", "R", 1)] = [{**q, "V": A(q["V"]) * (-1, 1, 1), "F": [tuple(f)[::-1] for f in q["F"]]} for q in self.all[n]]

    def lay(self):
        got = {n: P.pieces(b, self.plain) for n, b in self.cells.items()}
        for n, q in self.parts.items():
            got[n] = got.get(n, []) + q
        for n in self.fresh:                                # what was thrown away and not made anew
            if n not in got:
                self.parts = {}
                self.crumb(n)
                got[n] = self.parts[n]
        for n, c in self.glow.items():
            for q in [*got.get(n, ()), *self.all.get(n, ())]:
                q["C"], q["light"] = np.tile(A(c), (len(q["V"]), 1)), 1
        for _ in range(12):                                 # pieces that share a plane by chance are pushed a hair aside
            same = self.flicker(got)
            if not same:
                break
            for pair, _s in same:
                n, i = pair.split(" - ")[1].split("/")
                got[n][int(i)]["V"] = A(got[n][int(i)]["V"]) + self.nudge()
        for n, s in same:
            print("CREST in one plane: %s %.3f" % (n, s), flush=True)
        for n, ps in got.items():
            assert n in self.all or n in self.info or n[-4:] == "Glow" and n[:-4] in self.info, "a part that the pet has not: " + n
            self.all[n] = ps if n in self.fresh else [*self.all.get(n, []), *ps]
        print("CREST", {n: sum(len(f) - 2 for q in ps for f in q["F"]) for n, ps in got.items()}, flush=True)
