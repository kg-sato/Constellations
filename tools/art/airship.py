"""airship (owner, 2026-12-25: "Something similar to pet trips" / "Build all three"): the pet airship of section 10, its crate and its pier in the hub.

  blender -b --factory-startup -t 4 -P tools/art/airship.py -- [Model ...] [check | fast] [views]
  blender -b --factory-startup -t 4 -P tools/art/airship.py -- hub [look]

The first makes assets/models/HubSoft/<Model>.glb, .json and .png (softkit: one picture a model, with its light) and says CHECK ... ok or FAULT;
`check` stops there, `fast` bakes a small picture, `views` takes pictures from all sides. The second stands pier, ship and crates in the hub where
src/server/WorldBuilder/Hub.luau puts them. Pictures: qa/airship. Into the place: tools/soft_swap.py Props <Model ...>, then tools/build_world.py Hub.

Airship1 to 3 (AirshipConfig.Look): origin = the middle of the deck at its top, the bow at -Z, the same hull, hinges and deck spots in all
three. Parts Hull, WingL, WingR (each with an attachment Hinge: the wing beats round its Z), Glow (2 and 3); attachments of Hull: Crew1 to Crew5, a pet's
feet on the deck, looking ahead, and Crates. AirshipCrate: origin = its foot, parts Crate and Lid (attachment Hinge: it opens round its X).
HubAirshipDock: origin = the station point on the floor, its front at -Z (WorldConfig.StationCFrame)."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402

import hub_pens as P  # noqa: E402  (its checks, and the hub in the game's light)
import softkit as K  # noqa: E402
from hub_pens import cbox, slab  # noqa: E402
from softkit import Model, lathe, turn  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "beasts_form", "B"))
import _blocks as B  # noqa: E402  (the creature kit: closed pieces for heads, necks and wings)

OUT, QA = P.OUT, os.path.join(K.ROOT, "qa", "airship")

WOOD = ("bark", ((158, 98, 58), (206, 138, 82)))
DARK = ("bark", ((108, 66, 50), (150, 96, 64)))
PLANK = [("bark", q) for q in (((204, 144, 88), (238, 184, 120)), ((192, 132, 78), (228, 172, 108)), ((212, 154, 98), (244, 194, 132)))]
ROPE = ("ivory", ((214, 190, 146), (246, 226, 184)))
HEMP = (("bark", ((206, 160, 96), (240, 202, 136))), ("bark", ((176, 128, 72), (214, 170, 108))))
IVORY, GOLD, GOLD2, BLUE, SKY, VIOLET, CLOUD, NAVY = [(n, None) for n in ("ivory", "gold", "gold2", "blue", "sky", "violet", "cloud", "navy")]


def put(m, s, col, at=(0, 0, 0), rot=(0, 0, 0), part="Hull", keep=False):
    m.add(s, col[0], at, rot, part=part, tone=col[1], keep=keep)


def puff(m, r, box, at, u, foot, head):
    """one block of cloud, as the hub's clouds are: a bevelled block a little askew; u = 0 at the foot of its heap and 1 at the top. Kept whole: softkit throws a
    triangle away when its corners and its middle lie in other solids, which left holes between big blocks"""
    put(m, cbox(box, .13 * float(min(box))), ("cloud", (P.mix(foot[0], head[0], u), P.mix(foot[1], head[1], u))), at, tuple(r.uniform(-5, 5, 3)), keep=True)


# ------------------------------------------------------------------------------------------------ the ship

def balloon(m, seed, mid, size, e, foot, head):
    """a block cloud: blocks on an egg round one solid heart"""
    r = np.random.default_rng(seed)
    hx, hy, hz = size
    spots = [(0, 0, z, (hx * 1.75, hy * 1.75, hz * .62)) for z in (-hz * .5, 0, hz * .5)]
    for i, z in enumerate(np.linspace(-hz, hz, 6)):
        w = math.sqrt(max(1 - (z / hz) ** 2, 0) * .8 + .2) if abs(z) < hz * .99 else .3
        n = 7 if w > .5 else 3
        for j in range(n):
            a = math.tau * (j + .5 * (i % 2)) / n
            spots.append((hx * w * math.cos(a), hy * w * math.sin(a), z * .96, e * (.78 + .3 * w) * r.uniform(.82, 1.16)))
    low, high = mid[1] - hy, mid[1] + hy
    for x, y, z, q in spots:
        box = np.array(q if isinstance(q, tuple) else (q, q * .92, q * 1.06), float)
        u = min(max((y + mid[1] - low) / (high - low), 0), 1) ** .8
        puff(m, r, box, (mid[0] + x, mid[1] + y, mid[2] + z), u, foot, head)


# ------------------------------------------------------------------------------------------------ ships of laid blocks (owner, 2026-12-28)
# "your not using enough hshaping / rectangles to actually create the structure the finer details rest on": mass, shape and surface are all blocks, laid as a
# builder lays bricks: courses of planks, ribs, wales, posts, frames, sills, eaves. Only fittings are small. GREY = the same in one colour, to judge the form.

GREY = [False]
SPOTS = {}                                                           # name -> its attachments, where the builder knows them
box = P.box


def lay(m, size, col, at, rot=(0, 0, 0), part="Hull", taper=None):
    """one block; col = (paint, tones) as everywhere here"""
    s = cbox(size, .06, taper) if taper else box(size)
    c = ("ivory", ((168, 170, 178), (196, 198, 206))) if GREY[0] and not part.startswith("Glow") else col
    m.add(s, c[0], at, rot, part=part, tone=c[1], keep=taper is not None)


def beam(m, a, b, wide, high, col, part="Hull", out=0.0, more=.08):
    """a block from a to b (its middle line), `wide` across and `high` up; out = pushed that far to its right"""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    L = float(np.linalg.norm(d))
    yaw = math.degrees(math.atan2(d[0], d[2]))
    pitch = -math.degrees(math.asin(d[1] / L))
    side = np.array((math.cos(math.radians(yaw)), 0, -math.sin(math.radians(yaw))))
    lay(m, (wide, high, L + more), col, tuple((a + b) / 2 + side * out), turn(y=yaw) @ turn(x=pitch), part)


def rope(m, a, b, sag=.55, n=5, thick=.36):
    """a rope from a to b that hangs through a little: short pieces, light and dark in turn like its strands, a knot at both ends"""
    a, b = np.array(a, float), np.array(b, float)
    p = [a + (b - a) * i / n - np.array((0, sag * 4 * (i / n) * (1 - i / n), 0)) for i in range(n + 1)]
    for i, (q, r) in enumerate(zip(p, p[1:])):
        beam(m, tuple(q), tuple(r), thick - .03 * (i % 2), thick - .03 * (i % 2), HEMP[i % 2], more=.14)
    for q in (p[0] * .94 + p[1] * .06, p[-1] * .94 + p[-2] * .06):
        lay(m, (thick * 1.9, thick * 1.5, thick * 1.9), HEMP[1], tuple(q))


def rudder(m, top, foot, deep, col, strap):
    """a sternpost along the hull's end from top to foot ((y, z) each) and on it, held by two straps, a rudder of one piece with a dark edge"""
    (y0, z0), (y1, z1) = top, foot
    at = lambda u, out: (0, y0 + (y1 - y0) * u, z0 + (z1 - z0) * u + out)  # noqa: E731
    beam(m, at(0, 0), at(1, 0), .9, 1.0, strap)
    beam(m, at(.16, .5 + deep / 2), at(.98, .5 + deep / 2), .5, deep, col)
    beam(m, at(.13, .5 + deep), at(1.0, .5 + deep), .66, .34, strap)
    for u in (.3, .72):
        lay(m, (1.16, .42, deep * .8 + .9), strap, at(u, .1 + deep * .4))


def tones(c, n=3, k=(1.0, 1.07, .92)):
    """three tones of a colour for the planks of a course: itself, lighter, darker"""
    foot, head = c[1] or (K.PAINT[c[0]]["foot"], K.PAINT[c[0]]["head"])
    return [(c[0], (tuple(min(255, v * k) for v in foot), tuple(min(255, v * k) for v in head))) for k in k][:n]


class Ship:
    """a hull of courses. plan = ((z, half width)) of the deck from bow to stern; courses = how many step in to the keel, each `thick` high"""

    def __init__(self, m, plan, courses, thick=1.2, calm=False):
        """calm = the planks of a course nearly alike in tone and height: plain wood"""
        self.m, self.plan, self.n, self.h, self.calm = m, plan, courses, thick, calm
        self.z0, self.z1 = plan[0][0], plan[-1][0]

    def w(self, z):
        return float(np.interp(z, [q[0] for q in self.plan], [q[1] for q in self.plan]))

    def f(self, i):
        """how wide course i is against the deck: they step in towards the keel"""
        u = i / self.n
        return 1 - .72 * u ** 1.7

    def ends(self, i):
        long = self.z1 - self.z0
        return self.z0 + long * .034 * i ** 1.25, self.z1 - long * .022 * i

    def line(self, i, k=1.0, inset=0.0):
        """the right edge of course i: [(x, z)] from bow to stern"""
        z0, z1 = self.ends(i)
        zs = [z0] + [z for z, _ in self.plan if z0 + 1.2 < z < z1 - 1.2] + [z1]
        return [(max(self.w(z) * self.f(i) * k - inset, .35), z) for z in zs]

    def hull(self, c):
        """c: plank (two colours that take turns course by course), low (the lowest two), one = {course: its own colour}, wale, keel"""
        m = self.m
        for i in range(self.n):
            y1 = -self.h * i
            q = self.line(i, 1, .3)
            put(m, slab(q + [(-x, z) for x, z in q[::-1]], y1 - self.h, y1 - (.07 if i == 0 else 0), .04), tones(c.get("one", {}).get(i) or (c["low"] if i >= self.n - 2 else c["plank"][i % 2]))[2] if not GREY[0] else ("ivory", ((130, 132, 140), (150, 152, 160))))       # what shows in the seams and at the stepped ends
            mine = c.get("one", {}).get(i) or (c["low"] if i >= self.n - 2 else c["plank"][i % 2])
            col = tones(mine, k=(1.0, 1.03, .97)) if self.calm else tones(mine)
            q = self.line(i)
            for s in (1, -1):
                for j, (a, b) in enumerate(zip(q, q[1:])):
                    beam(m, (s * a[0], y1 - self.h / 2, a[1]), (s * b[0], y1 - self.h / 2, b[1]), .7, self.h - .1 - (.015 if self.calm else .05) * (j % 2), col[(i + j) % 3], out=s * -.02)
        q = self.line(1, 1.0)
        for s in (1, -1):                                                                      # the wale: a thicker belt over the seam of the two top courses
            for a, b in zip(q, q[1:]):
                beam(m, (s * (a[0] + .12), -self.h, a[1]), (s * (b[0] + .12), -self.h, b[1]), 1.0, .6 - .05 * (len(q) % 2), c["wale"])
        z0, z1 = self.ends(self.n - 1)
        lay(m, (1.3, 1.3, z1 - z0 + 3), c["keel"], (0, -self.h * self.n - .5, (z0 + z1) / 2))
        lay(m, (1.7, .5, z1 - z0 + 1), c["wale"], (0, -self.h * self.n + .2, (z0 + z1) / 2))

    def ribs(self, zs, col, upto=4, top=0.0):
        """a rib outside at every z: a block a course, so it steps in with them; it ends in a post above the deck up to `top`"""
        for z in zs:
            for s in (1, -1):
                for i in range(upto):
                    if self.ends(i)[0] + .6 < z < self.ends(i)[1] - .6:
                        a = math.degrees(math.atan2(self.w(z + .5) - self.w(z - .5), 1))
                        lay(self.m, (.8, self.h + .04, 1.0), col, (s * (self.w(z) * self.f(i) + .42), -self.h * (i + .5), z), (0, s * a, 0))
                if top:
                    lay(self.m, (.8, top, .8), col, (s * (self.w(z) - .1), top / 2, z))

    def wall(self, z0, z1, y0, y1, col, thick=.7, k=1.0):
        """a wall of planks along the hull's edge between two places, both sides"""
        q = [(self.w(z) * k, z) for z in [z0] + [z for z, _ in self.plan if z0 + .8 < z < z1 - .8] + [z1]]
        t = tones(col)
        for s in (1, -1):
            for j, (a, b) in enumerate(zip(q, q[1:])):                                         # every second one a hair lower: where two meet, no faces share a plane
                y = (y0 + y1) / 2 - .03 * (j % 2)
                beam(self.m, (s * (a[0] - thick / 2), y, a[1]), (s * (b[0] - thick / 2), y, b[1]), thick, y1 - y0, t[j % 3])

    def floor(self, z0, z1, y, cols, k=.93, wide=1.25, thick=.4):
        """a deck of long boards in three tones between two places, its top at y"""
        n = int(max(self.w(z) for z in np.linspace(z0, z1, 9)) * k / wide) + 1
        for i in range(-n, n + 1):
            x = wide * i
            zs = [z for z in np.linspace(z0, z1, 60) if self.w(z) * k > abs(x) + wide / 2 - .1]
            if len(zs) > 1:
                lay(self.m, (wide - .06, thick, zs[-1] - zs[0]), cols[i % 3], (x, y - thick / 2, (zs[0] + zs[-1]) / 2))

    def side(self, z, y, out=0.0):
        """a place on the right side at z and the turn of the hull there"""
        return (self.w(z) + out, y, z), math.degrees(math.atan2(self.w(z + .5) - self.w(z - .5), 1))


def window(m, at, yaw, col, wide=1.7, high=1.9, part="Glow"):
    """a window that looks along its +Z: a lit pane in a frame of four beams, on a sill"""
    R, o = turn(y=yaw), np.array(at, float)

    def q(x, y, z):
        return tuple(o + R @ np.array((x, y, z)))
    lay(m, (wide - .3, high - .3, .3), GOLD2, q(0, 0, .12), R, part)
    for x in (-1, 1):
        lay(m, (.34, high + .2, .5), col, q(x * wide / 2, 0, .16), R)
    lay(m, (wide + .5, .34, .58), col, q(0, high / 2 + .02, .16), R)
    lay(m, (wide + .9, .4, .88), col, q(0, -high / 2 - .1, .3), R)                              # the sill
    lay(m, (.2, high - .1, .34), col, q(0, 0, .22), R)                                          # its bar


def barrel(m, at, k=1.0):
    x, y, z = at
    for dy, w in ((.35, 1.5), (1.05, 1.8), (1.75, 1.5)):
        lay(m, (w * k, .7 * k, w * k), WOOD, (x, y + dy * k, z))
    for dy in (.7, 1.4):
        lay(m, (1.9 * k, .22 * k, 1.9 * k), DARK, (x, y + dy * k, z))


def coil(m, at):
    """a coil of rope: two rings of four beams"""
    x, y, z = at
    for i in (0, 1):
        r = 1.0 - .12 * i
        for a in range(4):
            R = turn(y=90 * a)
            lay(m, (2 * r + .5, .4, .5), ROPE, tuple(np.array((x, y + .2 + .42 * i, z)) + R @ np.array((0, 0, r))), R)


def mast(m, z, tall, col, band, yards, y0=0.0):
    """a square mast with a collar at its foot, one under every yard and a cap; yards = [(height, half length)]"""
    lay(m, (1.3, tall, 1.3), col, (0, y0 + tall / 2, z))
    lay(m, (2.2, .8, 2.2), band, (0, y0 + .4, z))
    lay(m, (1.7, .6, 1.7), band, (0, y0 + tall + .1, z))
    for y, half in yards:
        lay(m, (1.8, .7, 1.8), band, (0, y - .7, z))
        lay(m, (2 * half, .7, .8), col, (0, y, z - .9))
        for s in (1, -1):
            lay(m, (.9, 1.0, 1.1), band, (s * half, y, z - .9))


def cloth(m, z, y0, y1, half, rows, col, edge, belly=2.2, field=None, sign=None):
    """a sail bellied by the wind, bent in steps: rows of three panels, the middle ones and the middle rows farthest out (towards the bow); thin hems all round.
    field = the colour of its middle panels; sign = the colour of a pair of wings laid on that field in blocks, on both faces"""
    h = (y1 - y0) / rows
    t = tones(col)
    for i in range(rows):
        u = math.sin(math.pi * (i + .5) / rows)
        w = half * (1 - .1 * abs(i - (rows - 1) / 2) / rows)
        for j, (x0, x1) in enumerate(((-w, -w * .36), (-w * .36, w * .36), (w * .36, w))):
            out = belly * u * (1.0 if j == 1 else .55)
            mine = tones(field)[i % 3] if field and j == 1 and 0 < i < rows - 1 else t[(i + j) % 3]
            lay(m, (x1 - x0 + .04, h + .04, .6), mine, ((x0 + x1) / 2, y0 + h * (i + .5), z - 1.3 - out))
    for y in (y0 - .1, y1 + .1):
        lay(m, (2 * half + .3, .34, .8), edge, (0, y, z - 1.3 - belly * .25))
    for s in (1, -1):
        lay(m, (.34, y1 - y0, .8), edge, (s * (half + .05), (y0 + y1) / 2, z - 1.3 - belly * .3))
    if sign:                                                                                   # a pair of wings: three bars a side that step up and out
        ym = (y0 + y1) / 2
        for face in (-1, 1):
            zz = z - 1.3 - belly - (.36 if face < 0 else -.36)
            lay(m, (.7, h * 1.5, .2), sign, (0, ym - h * .2, zz))
            for s in (1, -1):
                for i, (long, up) in enumerate(((half * .30, 0), (half * .24, .9), (half * .17, 1.8))):
                    lay(m, (long, .7, .2), sign, (s * (.5 + long / 2), ym + up * .8, zz), (0, 0, s * 14))


def banner(m, at, col, long=5.0):
    """a banner that streams aft from a mast's top: a staff and four blocks that step down"""
    x, y, z = at
    lay(m, (.5, 3.4, .5), GOLD, (x, y + 1.7, z))
    for i in range(4):
        lay(m, (.34, 1.8 - .3 * i, long / 4 + .04), col if i % 2 == 0 else GOLD2, (x, y + 2.4 - .2 * i, z + .3 + long / 4 * (i + .5)))


class Carve(B.Clay):
    """the creature kit's closed pieces (docs/FORM_LOOK.md) laid into a ship: skull, cheek, jaw, tube and vane come out as one closed solid each. A tone is a colour
    of this file, (paint, tones); to = where a place of the kit lies in the ship"""

    def __init__(self, m, to):
        super().__init__()
        self.m, self.to = m, to

    def form(self, part, rings, tones, twin=False, solid=True, k=0):
        tones = tones if isinstance(tones, list) else [tones] * (len(rings) - 1)
        for flip in (False, True) if twin else (False,):
            q, i = [np.array([self.to(p * (-1, 1, 1) if flip else p) for p in r]) for r in rings], 0
            while i < len(tones):
                j = i + 1
                while j < len(tones) and tones[j] == tones[i]:
                    j += 1
                r = q[i:j + 1]
                if i:                                                                          # a second colour sits as a cap over the end of the first
                    c = r[0].mean(0)
                    r[0] = c + (r[0] - c) * 1.06 + (q[i - 1].mean(0) - c) * .08
                s = K.loft(r, 28)
                if K._volume(s) < 0:
                    s = K.loft([p[::-1] for p in r], 28)
                col = ("ivory", ((168, 170, 178), (196, 198, 206))) if GREY[0] and not part.startswith("Glow") else tones[i]
                self.m.add(s, col[0], part=part, tone=col[1])
                i = j


def great_wing(m, s, at, span, chord, c, lift=30):
    """a real wing on a hinge at `at`, as the creatures' wings (docs/FORM_LOOK.md): the arm one closed piece, three clear rows of broad closed feathers behind it
    and one row below. span = how long, chord = how deep at the arm. c: bone, cov, mid, prim, tip"""
    part, R, o = "WingR" if s > 0 else "WingL", turn(z=s * lift), np.array((s * at[0], at[1], at[2]))
    clay = Carve(m, lambda p: o + R @ (np.asarray(p, float) * (s, 1, 1)))
    g, up = span / 3.5, np.array((0, 1.0, 0))
    arm = [np.array(p, float) for p in ((-.6, 0, -1.6), (span * .25, .2 * g, -2.2), (span * .46, .2 * g, -.9), (span * .60, .15 * g, .5))]
    quills, n = [], round(7 + span / 5)
    for u in np.linspace(0, 1, 9):                                                             # the long feathers, from the wing's tip to the body
        x = span * .60 + (1.2 - span * .60) * u
        root = np.array((x, 0, float(np.interp(x, [p[0] for p in arm], [p[2] for p in arm])) + .2))
        yaw, long = math.radians(4 + 58 * (1 - u) ** 2.2), chord * (1.45 - .45 * u) + span * .05 * (1 - u)
        quills.append((root, root + long * np.array((math.sin(yaw), -.03, math.cos(yaw))), up))
    B.plumage(clay, part, quills, n, (c["prim"], c["tip"]), wide=.95, thick=.05 * g, twin=False)
    B.plumage(clay, part, quills, n - 2, (c["mid"],), wide=.9, long=.60, lift=.12 * g, thick=.03 * g, twin=False)
    B.plumage(clay, part, quills, n - 3, (c["cov"],), wide=.9, long=.36, lift=.23 * g, thick=.03 * g, twin=False)
    B.plumage(clay, part, [(p, q, -w) for p, q, w in quills], n - 2, (c["mid"],), wide=.9, long=.50, lift=.12 * g, thick=.03 * g, twin=False)
    clay.tube(part, arm + [quills[0][0] * .55 + quills[0][1] * .45 + up * .1 * g], [(.22 * g, .20 * g), (.18 * g, .16 * g), (.14 * g, .12 * g), (.09 * g, .08 * g), (.04 * g, .04 * g)], up, c["bone"])


def figurehead(m, at, k, c, kind):
    """a head on a neck that grows out of the stem at `at`, in the creature kit's closed pieces. k = the size of the head (a skull is about 1 wide).
    "bird": carved wood, a beak, a crest. "griffin": an eagle's head with a hooked beak, brows, open eyes, ears, a crest and a collar of feathers.
    "dragon": a long neck with a belly and spines, an open jaw with teeth and tongue, glowing eyes, horns, cheek fins, a crown. c: body, beak, crest, more"""
    swap = lambda p: np.array((p[0], p[2], p[1]))                                              # the kit: x across, minus y to the front, z up  # noqa: E731
    clay, a = Carve(m, swap), swap(at)
    long = kind == "dragon"
    line = ((0, .25, -.3), (0, -.25, .6), (0, -.7, 1.5), (0, -.8, 2.3)) if long else ((0, .25, -.3), (0, -.2, .6), (0, -.45, 1.4), (0, -.5, 1.9))
    line = [a + k * np.array(p) for p in line]
    f = B.Frame(clay, "Hull", a + k * np.array((0, -.95, 2.55) if long else (0, -.6, 2.15)), k=k)
    j = B.Frame(clay, "Hull", f.o, rot=(-24 if long else -7 if kind == "griffin" else 0, 0, 0), k=k)
    form = "snout" if long else "beak"

    def blk(size, col, p, rot=(0, 0, 0), part="Hull", taper=None):
        lay(m, (size[0] * k, size[2] * k, size[1] * k), col, tuple(swap(f.at(p))), rot, part, taper)

    def vane(p, q, up, wide, col, twin=True):
        clay.vane("Hull", f.at(p), f.at(q), np.array(up, float), wide * k, .045 * k, (col,), twin=twin)
    clay.tube("Hull", line, [(.42 * k, .42 * k), (.38 * k, .38 * k), (.34 * k, .34 * k), (.32 * k, .34 * k)], (0, -1, .3), c["body"])
    B.skull(f, c["body"], form)
    f.form(B.HEADS[form]["cheek"], c["body"])
    B.lips(f, c["beak"], form, gum=("red", None) if long else None)
    B.jaw(j, c["beak"] if form == "beak" else c["body"], form)
    if kind == "bird":
        for s in (1, -1):
            blk((.08, .14, .14), NAVY, (s * .43, -.25, .24))
        vane((0, .05, .50), (0, .85, .80), (0, -.5, 1), .17, c["crest"], False)
        return
    eye = (.44, -.25, .24) if form == "beak" else (.40, -.30, .38)
    for s in (1, -1):
        blk((.10, .20, .17), c["eye"], (s * eye[0], eye[1], eye[2]), part="GlowEye" if long else "Hull")
        blk((.07, .08, .10), NAVY, (s * (eye[0] + .035), eye[1] - .02, eye[2]))
    B.brow(f, c["more"] if long else c["body"], [(.15, eye[1] - .32, eye[2] + .08), (.36, eye[1] - .12, eye[2] + .19), (.47, eye[1] + .16, eye[2] + .19), (.45, eye[1] + .46, eye[2] + .10)], .11, .08)
    if kind == "griffin":
        clay.tube("Hull", [f.at(p) for p in ((0, -1.12, .12), (0, -1.33, -.02), (0, -1.37, -.22))], [(.10 * k, .10 * k), (.08 * k, .08 * k), (.03 * k, .04 * k)], (0, 0, 1), c["beak"])   # the hook
        clay.tube("Hull", [f.at(p) for p in ((.28, .25, .42), (.36, .5, .75), (.38, .7, .95))], [(.10 * k, .07 * k), (.08 * k, .05 * k), (.03 * k, .02 * k)], (1, 0, 0), c["body"], twin=True)   # ears
        for i in range(3):                                                                     # the crest
            vane((0, .0 + .16 * i, .50), (0, .8 + .2 * i, .98 - .14 * i), (0, -.5, 1), .17, c["crest"], False)
        mid = (line[1] - f.o) / k
        for t in (-120, -60, 0, 60, 120, 180):                                                 # the collar: a round of feathers that lie down the neck
            out = np.array((math.sin(math.radians(t)), -math.cos(math.radians(t)), 0))
            vane(mid + out * .30 + (0, 0, .30), mid + out * .64 + (0, .12, -.45), out, .21, c["more"], False)
        return
    clay.tube("Hull", [p + k * np.array((0, -.14, -.04)) for p in line], [(.26 * k, .34 * k), (.24 * k, .31 * k), (.21 * k, .28 * k), (.19 * k, .26 * k)], (0, -1, .3), c["belly"])
    for p, q in zip(line, line[1:]):                                                           # spines along the back of the neck
        blk((.13, .22, .30), c["horn"], (((p + q) / 2 - f.o) / k + (0, .40, .06)), (-20, 0, 0), taper=(.45, .45))
    clay.tube("Hull", [j.at(p) for p in ((0, -.2, -.19), (0, -.8, -.19), (0, -1.3, -.17))], [(.14 * k, .05 * k), (.13 * k, .05 * k), (.07 * k, .03 * k)], (0, 0, 1), ("red", None))   # the tongue
    clay.tube("Hull", [f.at(p) for p in ((.30, .30, .48), (.42, .75, .85), (.50, 1.25, 1.05), (.52, 1.7, 1.10))], [(.13 * k, .13 * k), (.11 * k, .11 * k), (.07 * k, .07 * k), (.03 * k, .03 * k)], (0, 0, 1), c["horn"], twin=True)
    clay.tube("Hull", [f.at(p) for p in ((.46, .28, .22), (.66, .62, .34), (.74, 1.0, .42))], [(.09 * k, .09 * k), (.06 * k, .06 * k), (.025 * k, .025 * k)], (0, 0, 1), c["horn"], twin=True)
    for i in range(3):                                                                         # cheek fins
        vane((.52, .22, -.20 + .2 * i), (.95, .95 + .1 * i, -.42 + .42 * i), (1, -.4, 0), .16, c["more"])
    for s in (1, -1):
        blk((.05, .07, .04), NAVY, (s * .10, -1.60, .20))                                      # nostrils
        for y, x, z in ((-1.40, .22, -.16), (-1.15, .27, -.20), (-.90, .31, -.25)):             # teeth
            blk((.05, .06, .13), IVORY, (s * x, y, z), (180, 0, 0), taper=(.4, .4))
    blk((.62, .56, .10), GOLD2, (0, .08, .66))                                                 # the crown: a band and five points
    for x, y, h in ((-.24, -.12, .22), (0, -.15, .32), (.24, -.12, .22), (-.24, .28, .20), (.24, .28, .20)):
        blk((.11, .11, h), GOLD2, (x, y, .70 + h / 2), taper=(.4, .4))
    blk((.10, .10, .10), SKY, (0, -.22, .68), part="GlowKeel")


RAMP_AT = (4.4, 7.6)                                                # where the pier's ramp ends in a ship's own space: x of the gunwale there, and z


def berthed(m, S, spots):
    """the ship moved sideways until its gunwale meets the ramp as the first ship's did (a wider hull would stand in the ramp), and its attachments with it"""
    dx = RAMP_AT[0] - S.w(RAMP_AT[1])
    for it in m.items:
        it["s"] = it["s"].at((dx, 0, 0))
    move = lambda q: (q[0] + dx, *q[1:])  # noqa: E731
    SPOTS[m.name] = dict(crew=tuple(move(q) for q in spots["crew"]), crates=move(spots["crates"]), hinge=spots["hinge"], dx=dx)
    return m


def lamp(m, at, k=1.0, post=0.0):
    """a lantern with warm light under a cap, on a foot; post = on a post that high"""
    x, y, z = at
    if post:
        lay(m, (.5 * k, post, .5 * k), DARK, (x, y - post / 2, z))
    lay(m, (1.3 * k, .35 * k, 1.3 * k), GOLD, (x, y + .18 * k, z))
    lay(m, (.95 * k, 1.2 * k, .95 * k), GOLD2, (x, y + .95 * k, z), part="Glow")
    lay(m, (1.4 * k, .4 * k, 1.4 * k), GOLD, (x, y + 1.75 * k, z), taper=(.5, .5))


def Airship1():
    """a sturdy wooden sky boat, 23 long: five courses of oak, ribs, a patched side, a bow deck and a stern deck, two short masts that carry a block cloud tied down
    with ropes, one lantern at the bow, a carved bird's head, a pair of canvas wings"""
    m = Model("Airship1", True)
    oak, pale = ("bark", ((150, 92, 56), (196, 130, 78))), ("bark", ((176, 116, 70), (214, 150, 92)))
    canvas = ("ivory", ((214, 196, 160), (240, 226, 194)))
    S = Ship(m, ((-12.0, .6), (-9.6, 2.8), (-5.2, 4.3), (0, 4.7), (6.0, 4.5), (11.0, 3.8)), 5, calm=True)
    S.hull(dict(plank=(oak, tones(oak)[1]), low=tones(oak, k=(.86,))[0], wale=DARK, keel=DARK))
    S.ribs((-7.6, -4.2, -.8, 2.6, 6.0, 9.2), DARK, 3, 1.9)
    S.floor(-11.0, 10.6, 0, PLANK)
    S.wall(-11.4, 10.9, 0, 1.4, oak)
    S.wall(-11.6, 11.0, 1.4, 1.8, DARK, .9, 1.02)
    t = tones(oak, k=(1.0, 1.1, .9))                                                           # the transom: planks in a frame, two lit windows of the cabin under the stern deck
    for i in range(4):
        lay(m, (2 * S.w(10.9) - .4 - .03 * (i % 2), .98, .7 - .05 * (i % 2)), t[i % 3], (0, -.9 + i, 10.75))
    for y, w in ((2.66, .7), (-1.4, .56)):
        lay(m, (2 * S.w(10.9) + w, .5, 1.1), DARK, (0, y, 10.85))
    for x in (-1, 0, 1):
        lay(m, (.62, 3.9, .86), DARK, (x * (S.w(10.9) - .15), .62, 10.92))
    for x in (-1.72, 1.72):
        window(m, (x, .7, 11.02), 0, pale, 1.5, 1.7)
    S.wall(6.9, 10.7, 1.7, 2.6, oak, .76)                                                     # the cabin's sides, a window in each
    S.wall(6.7, 10.6, 2.5, 2.84, DARK, .98, 1.03)
    for s in (1, -1):
        (x, y, zz), a = S.side(8.8, 1.45, -.12)
        window(m, (s * x, y, zz), s * (90 + a), pale, 1.5, 1.5)
    S.wall(-11.2, -6.8, 1.2, 1.25, oak, .5)
    S.floor(-11.0, -6.8, 1.2, PLANK)                                                           # the bow deck and the stern deck, a step up to each
    lay(m, (2 * S.w(-6.8) - .5, 1.2, .6), pale, (0, .6, -6.7))
    S.floor(6.9, 10.5, 2.6, PLANK)
    lay(m, (2 * S.w(6.9) - .5, 2.6, .6), pale, (0, 1.3, 6.9))
    lay(m, (2.4, 1.3, .9), PLANK[2], (0, .65, 6.2))
    for s in (1, -1):
        for z in (7.2, 10.4):
            lay(m, (.5, 1.6, .5), DARK, (s * (S.w(z) - .5), 3.4, z))
        beam(m, (s * (S.w(7.2) - .5), 4.3, 7.2), (s * (S.w(10.4) - .5), 4.3, 10.4), .5, .4, DARK)
    lay(m, (2 * S.w(10.4) - .8, .4, .5), DARK, (0, 4.3, 10.4))
    for i, (z, y, w, s) in enumerate(((-6.4, -1.0, 1.9, 1), (-1.0, -2.2, 2.3, -1), (3.4, -.8, 1.7, 1), (5.6, -3.2, 2.0, -1), (1.0, -3.3, 1.8, 1))):   # boards nailed over old holes
        i0 = int(-y // S.h)                                                                    # each lies flush in its course, like a newer plank
        a = math.degrees(math.atan2(S.w(z + .5) - S.w(z - .5), 1))
        lay(m, (.16, S.h - .16, w), PLANK[i % 3], (s * (S.w(z) * S.f(i0) + .37), -S.h * (i0 + .5), z), (0, s * a, 0))
    for z in (-5.2, 4.6):                                                                      # the masts, the cloud on them, and the ropes that tie it down
        mast(m, z, 9.0, DARK, oak, ())
    balloon(m, 4, (0, 12.4, -.3), (3.2, 2.0, 7.6), 4.3, ((176, 182, 242), (212, 218, 255)), ((224, 228, 254), (255, 255, 255)))
    for s in (1, -1):
        for z, z2 in ((-8.0, -6.0), (-3.0, -2.4), (2.4, 2.0), (7.62, 5.6)):
            top = 2.9 if z > 6.9 else 1.8
            rope(m, (s * (S.w(z) - .3), top + .3, z), (s * 2.8, 10.4, z2))
            lay(m, (.9, .4, .9), DARK, (s * (S.w(z) - .3), top + .1, z))
    lay(m, (1.3, 3.6, 1.5), DARK, (0, .4, -12.1), (22, 0, 0))                                  # the stem, the head on it, the lantern on a post beside it
    figurehead(m, (0, 1.2, -12.6), 2.2, dict(body=oak, beak=pale, crest=DARK), "bird")
    lamp(m, (2.2, 3.4, -9.4), 1.0, 2.2)
    barrel(m, (-2.6, 0, -1.6), .8)
    coil(m, (2.6, 0, 3.6))
    rudder(m, (-.9, 11.3), (-6.9, 9.3), 2.0, pale, DARK)
    wingc = dict(bone=DARK, cov=oak, mid=canvas, prim=canvas, tip=pale)
    for s in (1, -1):
        great_wing(m, s, (S.w(-2.0) + .1, .4, -2.0), 13.0, 4.6, wingc, 32)
    return berthed(m, S, dict(crew=((0, 1.2, -8.6), (2.0, 0, -3.2), (-2.0, 0, -.8), (2.0, 0, 2.0), (0, 2.6, 8.9)), crates=(-1.9, 0, 4.0), hinge=(S.w(-2.0) + .1, .4, -2.0)))


def Airship2():
    """a proper ship, 30 long: six courses of cream planks with one blue course, gold wale and rails, a deck house at the stern with lit windows and a stepped
    roof, a block cloud over the stern and one great sail with a pair of wings on it, a ballista in the bow under a griffin's head, a pair of feathered wings"""
    m = Model("Airship2", True)
    cream, sand = ("ivory", ((214, 202, 178), (240, 230, 208))), ("ivory", ((200, 186, 160), (228, 216, 192)))
    white = ("ivory", ((204, 208, 222), (230, 234, 244)))
    S = Ship(m, ((-15.6, .6), (-12.6, 3.2), (-7.0, 5.4), (0, 6.0), (8.0, 5.8), (14.4, 4.8)), 6)
    S.hull(dict(plank=(cream, sand), low=sand, one={1: BLUE}, wale=GOLD, keel=WOOD))
    S.ribs((-10.6, -6.8, -3.0, .8, 4.6), WOOD, 4, 1.9)
    S.ribs((8.6, 12.6), WOOD, 4)
    S.floor(-14.4, 14.0, 0, PLANK)
    S.wall(-15.0, 7.4, 0, 1.4, cream)
    S.wall(-15.2, 7.4, 1.4, 1.85, GOLD, .9, 1.02)
    for z in (-10.6, -6.8, -3.0, .8, 4.6):
        for s in (1, -1):
            lay(m, (1.0, .35, 1.0), GOLD2, (s * (S.w(z) - .1), 2.0, z))
    S.wall(-14.8, -10.0, 1.4, 1.5, sand, .6)                                                   # the bow deck with the ballista: a stock, a bow across it, a bolt
    S.floor(-14.4, -10.0, 1.5, PLANK)
    lay(m, (2 * S.w(-10.0) - .5, 1.5, .6), cream, (0, .75, -9.9))
    lay(m, (2.6, .8, .9), PLANK[1], (0, .4, -9.1))
    lay(m, (1.3, .9, 4.6), WOOD, (0, 2.0, -12.4))
    for s in (1, -1):
        beam(m, (s * .4, 2.5, -13.6), (s * 3.6, 2.5, -12.4), .6, .5, DARK)
        lay(m, (.7, .8, .7), GOLD, (s * 3.7, 2.5, -12.3))
    lay(m, (.4, .4, 5.6), white, (0, 2.75, -13.0))
    lay(m, (.9, .9, 1.2), GOLD, (0, 2.75, -16.2), taper=(1, 1))
    RF = 4.2                                                                                   # the deck house: walls, corner posts, windows, a roof in steps with eaves
    S.wall(7.4, 14.2, 0, RF - .4, BLUE, .8, 1.0)
    lay(m, (2 * S.w(7.4) - .6, RF - .4, .8), BLUE, (0, (RF - .4) / 2, 7.6))
    lay(m, (2 * S.w(14.2) - .4, RF + 2.2, .8), BLUE, (0, (RF - 2.2) / 2 + 1.0, 14.1))
    q = [(S.w(z) + .35, z) for z in (7.0, 11, 14.7)]
    put(m, slab(q + [(-x, z) for x, z in q[::-1]], RF - .45, RF - .05, .04), GOLD if not GREY[0] else ("ivory", ((176, 178, 186), (200, 202, 210))))
    S.floor(7.6, 14.0, RF + .3, PLANK, .97)
    for z in (7.5, 14.1):
        for s in (1, -1):
            lay(m, (.9, RF + 1.9, .9), GOLD, (s * (S.w(z) - .1), (RF + 1.9) / 2, z))
    for s in (1, -1):
        (x, y, zz), a = S.side(10.8, 2.1, -.25)
        window(m, (s * x, y, zz), s * (90 + a), GOLD)
        for z in (7.5, 9.7, 11.9, 14.1):
            lay(m, (.45, 1.4, .45), GOLD2, (s * (S.w(z) - .2), RF + 1.0, z))
        beam(m, (s * (S.w(7.5) - .2), RF + 1.8, 7.5), (s * (S.w(14.1) - .2), RF + 1.8, 14.1), .55, .36, GOLD)
        for i in range(4 if s < 0 else 0):
            lay(m, (2.0, RF / 4 * (4 - i), 1.0), PLANK[i % 3], (s * 3.6, RF / 8 * (4 - i), 6.7 - 1.0 * i))
        lamp(m, (s * (S.w(14.1) - .2), RF + 1.9, 14.1), 1.0)
    lay(m, (2.0, 2.9, .4), DARK, (0, 1.45, 7.15))                                              # its door
    for x in (-1.2, 1.2):
        lay(m, (.4, 3.3, .5), GOLD, (x, 1.65, 7.15))
    lay(m, (3.2, .4, .6), GOLD, (0, 3.3, 7.15))
    for x in (-2.2, 2.2):
        window(m, (x, 1.9, 14.5), 0, GOLD, 1.7, 1.9)
    lay(m, (2 * S.w(14.1) - .6, .4, .5), GOLD, (0, RF + 1.8, 14.1))
    barrel(m, (-3.6, 0, 1.6))
    barrel(m, (3.8, 0, -7.6), .9)
    coil(m, (-3.4, 0, -6.4))
    lay(m, (3.0, .5, 3.0), DARK, (0, .25, 2.6))                                                # a hatch
    for a in range(4):
        R = turn(y=90 * a)
        lay(m, (3.6, .7, .5), WOOD, tuple(np.array((0, .35, 2.6)) + R @ np.array((0, 0, 1.55))), R)
    mast(m, -4.6, 21, WOOD, GOLD, ((5.6, 7.4), (18.4, 6.4)))                                   # the great sail with its emblem
    cloth(m, -4.6, 6.1, 17.9, 6.9, 6, white, GOLD2, 2.0, BLUE, GOLD)
    banner(m, (0, 21, -4.6), BLUE, 6.0)
    mast(m, 10.8, 9.0, WOOD, GOLD, (), RF + .3)                                                # the cloud over the stern, on a short mast and four ropes
    balloon(m, 7, (0, RF + 12.6, 9.6), (3.2, 2.1, 5.6), 4.2, ((156, 190, 252), (200, 224, 255)), ((224, 234, 255), (255, 255, 255)))
    for s in (1, -1):
        for z in (7.6, 13.9):
            rope(m, (s * (S.w(z) - .2), RF + 2.0, z), (s * 2.4, RF + 10.6, (z + 9.6) / 2))
    lay(m, (1.6, 4.6, 1.8), GOLD, (0, .2, -15.6), (22, 0, 0))
    figurehead(m, (0, 1.4, -16.0), 2.7, dict(body=white, beak=("amber", None), crest=GOLD, more=BLUE, eye=IVORY), "griffin")
    rudder(m, (-.9, 14.9), (-8.1, 11.9), 2.4, WOOD, GOLD)
    wingc = dict(bone=GOLD, cov=BLUE, mid=SKY, prim=white, tip=GOLD2)
    for s in (1, -1):
        great_wing(m, s, (S.w(-5.0) + .2, .4, -5.0), 21.0, 6.6, wingc, 33)
    return berthed(m, S, dict(crew=((0, 1.5, -11.2), (2.8, 0, -5.4), (-2.8, 0, -2.4), (2.8, 0, 1.4), (0, RF + .3, 10.0 - 2.0)), crates=(-2.6, 0, 4.6), hinge=(S.w(-5.0) + .2, .4, -5.0)))


def Airship3():
    """the royal sky galleon, 38 long: seven courses of ivory planks under gold wales and ribs, a forecastle, a stern castle with a gallery of lit windows and a cabin
    with a stepped roof, three masts with full sails and banners, one pair of great wings and a smaller pair aft, crystals in gold settings under the keel, a crowned
    dragon at the prow"""
    m = Model("Airship3", True)
    violet = ("violet", ((92, 62, 214), (146, 112, 250)))
    ivory, pearl = ("ivory", ((198, 198, 212), (226, 228, 240))), ("ivory", ((212, 204, 196), (236, 230, 224)))      # no pure white: it goes blind in the game's light
    sailc = ("ivory", ((222, 216, 226), (244, 240, 248)))
    S = Ship(m, ((-20, .6), (-17, 3.0), (-12, 5.4), (-4, 6.8), (6, 6.7), (13, 6.0), (18, 5.2)), 7)
    S.hull(dict(plank=(ivory, pearl), low=("ivory", ((176, 178, 196), (204, 206, 222))), one={2: violet}, wale=GOLD, keel=GOLD))
    S.ribs((-14.5, -10.5, -6.5, -2.5, 1.5, 5.5), GOLD2, 4, 2.0)
    S.ribs((9.5, 13.2, 16.6), GOLD2, 4)
    S.floor(-18.4, 17.6, 0, PLANK)
    S.wall(-19.2, 9.0, 0, 1.5, ivory)                                                          # the bulwark, and its gunwale with a cap on every post
    S.wall(-19.4, 9.0, 1.5, 1.95, GOLD, .95, 1.02)
    for z in (-14.5, -10.5, -6.5, -2.5, 1.5, 5.5):
        for s in (1, -1):
            lay(m, (1.1, .4, 1.1), GOLD2, (s * (S.w(z) - .1), 2.15, z))
    # the forecastle: a raised deck in the bow with a step
    S.wall(-19.0, -12.6, 1.5, 2.6, pearl, .7)
    S.floor(-18.6, -12.6, 2.6, PLANK)
    lay(m, (2 * S.w(-12.6) - .4, 2.6, .7), ivory, (0, 1.3, -12.5))
    lay(m, (2 * S.w(-12.6) + .3, .4, 1.0), GOLD, (0, 2.7, -12.5))
    for i in range(2):
        lay(m, (3.0, .85 * (2 - i), 1.0), PLANK[i], (0, .85 * (2 - i) / 2, -11.5 + 1.0 * i))
    # the stern castle: walls with corner posts, a quarterdeck with eaves, stairs up to it, a rail with posts
    QD = 4.0
    S.wall(9.0, 17.8, 0, QD - .4, pearl, .8, 1.0)
    lay(m, (2 * S.w(9.0) - .6, QD - .4, .8), pearl, (0, (QD - .4) / 2, 9.2))
    lay(m, (2 * S.w(17.8) - .4, QD + 3.6, .8), pearl, (0, (QD - 3.6) / 2 + 1.6, 17.72))         # the transom
    q = [(S.w(z) + .35, z) for z in (8.6, 13, 18.3)]
    put(m, slab(q + [(-x, z) for x, z in q[::-1]], QD - .45, QD - .05, .04), GOLD if not GREY[0] else ("ivory", ((176, 178, 186), (200, 202, 210))))                # the eaves
    S.floor(9.2, 17.6, QD + .3, PLANK, .97)
    for z in (9.1, 17.7):
        for s in (1, -1):
            lay(m, (1.0, QD + 2.0, 1.0), GOLD, (s * (S.w(z) - .1), (QD + 2.0) / 2, z))         # corner posts
    for s in (1, -1):
        for z in (11.2, 14.6):
            (x, y, zz), a = S.side(z, 2.0, -.25)
            window(m, (s * x, y, zz), s * (90 + a) , GOLD)
        for z in (9.1, 11.2, 13.4, 15.6, 17.7):                                                # the rail of the quarterdeck
            lay(m, (.5, 1.5, .5), GOLD2, (s * (S.w(z) - .2), QD + 1.05, z))
        beam(m, (s * (S.w(9.1) - .2), QD + 1.9, 9.1), (s * (S.w(17.7) - .2), QD + 1.9, 17.7), .6, .4, GOLD)
        for i in range(4 if s < 0 else 0):                                                     # stairs beside the door, on the side away from the pier's ramp
            lay(m, (2.2, QD / 4 * (4 - i), 1.0), PLANK[i % 3], (s * 4.2, QD / 8 * (4 - i), 8.3 - 1.0 * i))
    lay(m, (2.2, 3.0, .4), DARK, (0, 1.5, 8.75))                                               # the cabin's door, in a frame
    for x in (-1.3, 1.3):
        lay(m, (.4, 3.4, .5), GOLD, (x, 1.7, 8.75))
    lay(m, (3.4, .4, .6), GOLD, (0, 3.4, 8.75))
    for x in (-3.0, 0, 3.0):                                                                   # the gallery: three lit windows aft over a balcony
        window(m, (x, 1.6, 18.0), 0, GOLD, 1.9, 2.1)
    lay(m, (10.6, .5, 1.8), GOLD, (0, -.1, 18.8))
    lay(m, (11.0, .4, 1.5), GOLD, (0, 3.2, 18.7))                                              # its roof
    for x in (-4.9, 4.9):
        lay(m, (.5, 3.0, .5), GOLD2, (x, 1.5, 19.3))
    for x in (-4.9, -2.45, 0, 2.45, 4.9):
        lay(m, (.5, 1.3, .5), GOLD2, (x, .8, 19.4))
    lay(m, (10.8, .4, .6), GOLD, (0, 1.6, 19.4))
    for x in (-3.8, 3.8):
        lay(m, (.9, 1.4, 1.3), GOLD2, (x, -1.0, 18.5))                                         # corbels under it
    # the cabin on the quarterdeck: walls, windows, a roof in three steps
    lay(m, (7.0, 3.0, 4.2), ivory, (0, QD + 1.8, 15.2))
    for x in (-3.5, 3.5):
        for z in (13.1, 17.3):
            lay(m, (.7, 3.2, .7), GOLD, (x, QD + 1.9, z))
    for i, (w, d) in enumerate(((8.6, 5.8), (6.6, 4.2), (4.2, 2.4))):
        lay(m, (w, .7, d), violet if i != 1 else GOLD, (0, QD + 3.6 + .7 * i, 15.2))
    lay(m, (1.0, 1.0, 1.0), GOLD2, (0, QD + 6.0, 15.2), taper=(.4, .4))
    for s in (1, -1):
        window(m, (s * 3.5, QD + 1.9, 15.2), s * 90, GOLD, 1.5, 1.6)
    window(m, (0, QD + 1.9, 13.1), 180, GOLD, 1.5, 1.6)
    # on the main deck: a hatch, barrels, a coil of rope
    lay(m, (3.6, .5, 3.6), DARK, (0, .25, 2.4))
    for a in range(4):
        R = turn(y=90 * a)
        lay(m, (4.2, .7, .5), WOOD, tuple(np.array((0, .35, 2.4)) + R @ np.array((0, 0, 1.85))), R)
    for x in (-1.0, 0, 1.0):
        lay(m, (.4, .2, 3.4), WOOD, (x, .6, 2.4))
    barrel(m, (4.6, 0, 6.2))
    barrel(m, (-4.9, 0, -8.6), .9)
    coil(m, (4.4, 0, -9.4))
    # three masts, their sails and banners
    for z, tall, half, rows in ((-10.6, 22, 7.0, 6), (-1.6, 27, 8.6, 7), (6.6, 21 + QD, 6.6, 5)):
        y0 = 0 if z < 9 else QD
        base = 6.0 if z < 6 else QD + 5.4
        top = tall - 3.0
        mast(m, z, tall, ivory, GOLD, ((base, half), (top, half * .86)))
        cloth(m, z, base + .5, top - .5, half - .5, rows, sailc, GOLD2, 2.2, violet, GOLD if rows == 7 else None)
        banner(m, (0, tall, z), violet, 9.0)
    # the keel of crystal: five crystals, each in a setting of gold
    for z, long in ((-7.5, 2.6), (-3.5, 3.4), (.5, 4.0), (4.5, 3.2), (8.5, 2.4)):
        y = -S.h * S.n - 1.15
        lay(m, (2.2, .6, 2.2), GOLD, (0, y - .3, z))
        for a in range(4):
            R = turn(y=90 * a)
            lay(m, (.5, 1.2, .5), GOLD2, tuple(np.array((0, y - 1.0, z)) + R @ np.array((.85, 0, .85))), R)
        lay(m, (1.3, long * .55, 1.3), SKY, (0, y - .6 - long * .275, z), part="GlowKeel")
        lay(m, (.8, long * .45, .8), SKY, (0, y - .6 - long * .55 - long * .225, z), part="GlowKeel", taper=(.3, .3))
        m.items[-1]["s"] = cbox((.8, long * .45, .8), .05, (.3, .3)).at(rot=(180, 0, 0)).at((0, y - .6 - long * .55 - long * .225, z))
    # the rudder and two stern lanterns on brackets
    for i, (h, d) in enumerate(((3.0, 2.6), (3.0, 3.4), (2.4, 2.4))):
        lay(m, (.8, h, d), GOLD, (0, -1.6 - 2.9 * i, 18.4 + d / 2 - .1 * i))
    for y in (-1.2, -5.6):
        lay(m, (1.3, .6, 1.0), GOLD2, (0, y, 18.3))
    for s in (1, -1):
        lay(m, (.6, .6, 2.6), GOLD, (s * 4.6, QD + 3.3, 18.9))                                 # a stern lantern with warm light, on a bracket and under a cap
        lay(m, (1.9, .4, 1.9), GOLD, (s * 4.6, QD + 2.9, 20.0), taper=(1.5, 1.5))
        lay(m, (1.3, 1.7, 1.3), GOLD2, (s * 4.6, QD + 1.85, 20.0), part="Glow")
        for dx, dz in ((-.7, -.7), (.7, -.7), (-.7, .7), (.7, .7)):
            lay(m, (.22, 1.7, .22), GOLD, (s * 4.6 + dx, QD + 1.85, 20.0 + dz))
        lay(m, (1.7, .4, 1.7), GOLD, (s * 4.6, QD + .85, 20.0))
        window(m, (s * 2.5, QD + 1.6, 18.12), 0, GOLD, 1.6, 1.7)                               # the upper tier of the gallery
    wingc = dict(bone=GOLD, cov=violet, mid=pearl, prim=ivory, tip=GOLD2)
    for s in (1, -1):
        great_wing(m, s, (S.w(-6.0) + .2, .4, -6.0), 30.0, 8.6, wingc, 34)
    figurehead(m, (0, -1.6, -19.2), 3.3, dict(body=GOLD, beak=GOLD, belly=pearl, horn=IVORY, more=violet, eye=GOLD2), "dragon")
    lay(m, (2.0, 5.4, 2.2), GOLD, (0, -.6, -19.9), (24, 0, 0))                                 # the stem under the neck
    return berthed(m, S, dict(crew=((0, 2.6, -15.6), (3.4, 0, -6.6), (-3.4, 0, -3.4), (3.2, 0, 3.6), (0, QD + .3, 11.0)), crates=(-3.4, 0, 5.4), hinge=(S.w(-6.0) + .2, .4, -6.0)))


# ------------------------------------------------------------------------------------------------ the crate

def AirshipCrate():
    """a chest-like crate, closed all round: walls of three planks on a solid body, corner irons with gold feet, a thick lid of planks, two straps that lie on the
    planks and run down the front to a lock"""
    m = Model("AirshipCrate", True)
    iron = ("navy", ((70, 74, 96), (104, 110, 136)))
    lay(m, (2.5, 2.1, 2.5), DARK, (0, 1.25, 0), part="Crate")                                  # the body: nothing to look through
    lay(m, (2.8, .4, 2.8), DARK, (0, .2, 0), part="Crate")
    for a in range(4):
        R = turn(y=90 * a)
        for i in range(3):
            lay(m, (2.36, .66 - .03 * (i % 2), .22), PLANK[(i + a) % 3], tuple(R @ np.array((0, .75 + .7 * i, 1.28))), R, "Crate")
        lay(m, (.5, 2.3, .5), iron, tuple(R @ np.array((1.22, 1.3, 1.22))), R, "Crate")        # a corner iron, on a gold foot
        lay(m, (.7, .5, .7), GOLD, tuple(R @ np.array((1.22, .3, 1.22))), R, "Crate")
    for x in (-.7, .7):                                                                        # the straps down the front, and the lock between them
        lay(m, (.4, 2.0, .16), GOLD, (x, 1.3, -1.46), part="Crate")
    lay(m, (.9, .8, .3), GOLD2, (0, 1.75, -1.5), part="Crate")
    lay(m, (.3, .3, .34), DARK, (0, 1.65, -1.52), part="Crate")
    lay(m, (3.0, .5, 3.0), DARK, (0, 2.6, 0), part="Lid")                                      # the lid: a thick board, planks on it, straps over them
    for i in range(4):
        lay(m, (2.9, .2, .7 - .02 * (i % 2)), PLANK[i % 3], (0, 2.95, .73 * (i - 1.5)), part="Lid")
    for x in (-.7, .7):
        lay(m, (.4, .16, 3.1), GOLD, (x, 3.1, 0), part="Lid")
        lay(m, (.4, .6, .16), GOLD, (x, 2.62, -1.56), part="Lid")
    for a in range(4):
        R = turn(y=90 * a)
        lay(m, (.56, .62, .56), iron, tuple(R @ np.array((1.26, 2.62, 1.26))), R, "Lid")
    return m


# ------------------------------------------------------------------------------------------------ the pier

RAMP, RISE, RUN = (3.6, 4.7, 4.9), 3.5, 11.9                         # its foot on the last step, how far it climbs and reaches
BERTH = ((-2.42, 6.5, 23.7), 105)                                    # Hub.luau's AirshipBerth and
PILE = (-3.4, .7, 2.0)                                               # AirshipCrates: in the station's frame


def back(x):
    """how far the floor reaches behind the station before the balustrade: the station is turned ten degrees against it"""
    return 6.1 - .176 * x


def HubAirshipDock():
    m = Model("HubAirshipDock")
    for i in range(8):                                                                         # the deck: boards from the front to the balustrade
        z = -.95 + 1.0 * i
        x1 = min(6.8, (6.1 - z - .5) / .176)
        if x1 > -5:
            put(m, cbox((x1 + 6.8, .5, .94), .08), PLANK[i % 3], ((x1 - 6.8) / 2, .45, z))
            for sx in np.arange(-6.0, x1 - .6, 1.5):                                               # its studs, as the hub's floor has them
                m.add(lathe([(0, 0), (.42, 0), (.42, .16), (0, .16)], 8, 1, 22.5), PLANK[(i + 1) % 3][0], (sx, .7, z), part="Hull", tone=PLANK[(i + 1) % 3][1], keep=True)
    put(m, slab([(-6.6, -1.25), (6.6, -1.25), (6.6, back(6.6) - .4), (-6.6, back(-6.6) - .4)], -.1, .5, .05), DARK)
    put(m, cbox((13.9, .52, .5), .14), IVORY, (0, .38, -1.42))
    for i in range(4):                                                                         # steps up over the balustrade
        put(m, cbox((4.0 - .1 * i, 1.4 + i, 4.95 - .06 * i - (1.45 + .85 * i)), .12), (PLANK[i % 3]), (3.6, (.35 + 1.75 + i) / 2 - .05 * i, (4.95 - .06 * i + 1.45 + .85 * i) / 2))
    a = math.degrees(math.atan2(RISE, RUN))
    R, L = turn(x=-a), math.hypot(RISE, RUN)

    def on(x, y, s):                                                                           # a place on the ramp: across, over its boards, along it
        return tuple(np.array(RAMP) + R @ np.array((x, y, s)))
    for i in range(12):
        put(m, cbox((4.1, .34, L / 12 - .07), .07), PLANK[(i + 1) % 3], on(0, -.17, L / 12 * (i + .5)), R)
    for s in (1, -1):
        put(m, cbox((.5, .6, L - .3), .12), DARK, on(s * 1.45, -.5, L / 2 + .1), R)
        tops = []
        for j, q in enumerate((.35, 4.3, 8.3, L - .35)):
            x, y, z = on(s * 2.2, 0, q)
            put(m, cbox((.6, 2.6, .6), .14), WOOD, (x, y + .7, z))
            put(m, cbox((.8, .6, .8), .2), GOLD, (x, y + 2.1, z))
            if j in (0, 3):
                lamp(m, (x, y + 2.4, z), .8)
            tops.append((x, y + 1.6, z))
        for p, q in zip(tops, tops[1:]):                                                       # ropes that sag from post to post: three straight pieces
            mid = (np.array(p) + q) / 2 - (0, .9, 0)
            c1, c2 = (np.array(p) + mid) / 2 - (0, .25, 0), (np.array(q) + mid) / 2 - (0, .25, 0)
            for a2, b2 in ((p, c1), (c1, c2), (c2, q)):
                beam(m, a2, b2, .3, .3, ROPE)
        for z in (10.6, 15.2):                                                                 # legs that stand on a cloud in the open air
            y = RAMP[1] + (z - RAMP[2]) * RISE / RUN - .75
            put(m, cbox((.9, y + 4.6, .9), .18), WOOD, (3.6 + s * 1.45, (y - 4.6) / 2, z))
    r = np.random.default_rng(3)
    for x, y, z, e in ((3.6, -4.8, 13, (6.4, 3.6, 7.0)), (.9, -4.4, 11.8, 3.2), (6.4, -4.5, 11.9, 3.3), (.6, -4.8, 15.0, 3.6), (6.8, -4.6, 14.9, 3.5), (3.4, -3.9, 17.0, 3.2), (3.8, -4.0, 11.4, 2.8),
                       (2.2, -6.6, 13.6, 3.8), (5.2, -6.8, 12.8, 3.6), (3.8, -8.1, 13.4, 2.8), (-1.0, -5.2, 13.2, 2.2), (8.6, -5.3, 13.4, 2.3)):
        puff(m, r, e if isinstance(e, tuple) else (e, e, e), (x, y, z), min(max((y + 8) / 4.6, 0), 1), ((164, 170, 236), (204, 210, 252)), ((214, 220, 252), (255, 255, 255)))
    x, z = PILE[0], 6.1                                                                        # the harbour's bell in a frame of beams, where the crates lie
    lay(m, (5.0, .8, 1.5), DARK, (x, 1.0, z))
    for s in (1, -1):
        lay(m, (.8, 7.0, .8), WOOD, (x + s * 2.0, 4.9, z))
        lay(m, (1.3, .7, 1.3), DARK, (x + s * 2.0, 1.7, z))
        beam(m, (x + s * 2.0, 2.2, z - 1.4), (x + s * 2.0, 3.6, z - .2), .5, .5, WOOD)
    lay(m, (6.0, .8, 1.0), WOOD, (x, 8.6, z))
    lay(m, (6.8, .4, 1.5), DARK, (x, 9.2, z))
    lay(m, (.5, .9, .5), GOLD2, (x, 7.9, z))                                                   # its yoke
    lay(m, (1.5, .5, .9), GOLD2, (x, 7.4, z))
    tiers = ((1.2, .45), (2.0, .55), (2.4, .9), (2.5, .9), (2.7, .55))                         # the bell: a round shoulder, a straight waist, a lip that flares wide, a clapper
    for i, (w, h) in enumerate(tiers):
        y = 7.1 - sum(q[1] for q in tiers[:i]) - h / 2
        m.add(lathe([(0, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (0, h / 2)], 8, 1, 22.5), "gold", (x, y, z), part="Hull", tone=None)
    m.add(lathe([(0, -.2), (1.85, -.2), (1.85, .2), (0, .2)], 8, 1, 22.5), "gold2", (x, 3.57, z), part="Hull", tone=None)
    m.add(lathe([(0, -.15), (1.3, -.15), (1.3, .15), (0, .15)], 8, 1, 22.5), "gold2", (x, 5.75, z), part="Hull", tone=None)   # one band round its waist
    lay(m, (.3, .9, .3), DARK, (x, 3.2, z))
    lay(m, (.7, .7, .7), ("amber", None), (x, 2.6, z))
    return m


# ------------------------------------------------------------------------------------------------ files

MADE = {f.__name__: f for f in (Airship1, Airship2, Airship3, AirshipCrate, HubAirshipDock)}
BAKE = dict(faint=.6, way=[(.4, -1, .6), (-.4, -1, .6), (.4, -1, -.6), (-.4, -1, -.6)], soft=34.0, below=.7, full=.74)
GLOW = {"Glow": (255, 206, 96), "GlowEye": (255, 170, 60), "GlowKeel": (120, 232, 255)}       # lanterns and windows, the figurehead's eyes, the crystals of ship 3


def attachments(name):
    """[{ name, part, at }], in the model's own space"""
    def row(n, part, at):
        return {"name": n, "part": part, "at": list(at)}
    if name == "AirshipCrate":
        return [row("Hinge", "Lid", (0, 2.5, 1.4))]
    if not name.startswith("Airship"):
        return []
    k = SPOTS[name]
    h = (k["hinge"][0] + k["dx"], *k["hinge"][1:])
    return [row("Crew%d" % (i + 1), "Hull", q) for i, q in enumerate(k["crew"])] + [row("Crates", "Hull", k["crates"]), row("Hinge", "WingR", h), row("Hinge", "WingL", (2 * k["dx"] - h[0], *h[1:]))]


SIDES = {"front": (0, .12, -1), "side": (1, .12, 0), "behind": (0, .12, 1), "above": (.25, 1, .3), "three": (.75, .42, -.8), "under": (.6, -.5, .8)}


def views(m, png):
    K.views(m, png, QA, tuple(SIDES.values()), -1 if m.name == "HubAirshipDock" else 1, .92, (1280, 1120))
    for i, n in enumerate(SIDES):
        os.replace(os.path.join(QA, "%s_%d.jpg" % (m.name, i)), os.path.join(QA, "%s_%s.jpg" % (m.name, n)))


def in_hub(look):
    """pier, ship and crates where Hub.luau and AirshipDock put them"""
    P.hub(["PlotFence"] * 8, ["Workshop"] * 8, True, QA)
    h = P.Hub()
    a = 10.0
    s = np.array((101.5, 1.95, -101.46))
    Y = 180 - a                                                      # StationCFrame east of the pad: its front looks south and ten degrees west
    f = turn(y=Y)

    def place(name, at, yaw, png=True):
        p = os.path.join(OUT, name + ".glb")
        h.put(p, tuple(s + f @ np.array(at)), Y + yaw, png=os.path.join(OUT, name + ".png") if png else None)
    place("HubAirshipDock", (0, 0, 0), 0)
    place("Airship%d" % look, *BERTH)
    for i, q in enumerate(((-1.72, 0, -1.72), (1.72, 0, -1.72), (-1.72, 0, 1.72), (1.72, 0, 1.72), (-1.7, 2.95, .2), (1.7, 2.95, 1.2))):
        place("AirshipCrate", tuple(np.array(PILE) + q), (2, -3, -2, 3, -9, 7)[i])
    bp = os.path.join(K.ROOT, "assets", "models", "HubProps")
    for x in (62, 103):
        h.put(os.path.join(bp, "HubGroundRail.glb"), (x, 1.95, -109.3))
    h.put(os.path.join(bp, "HubSkyTree.glb"), (62.68, 1.95, -87.67), 170)
    h.put(os.path.join(K.ROOT, "assets", "models", "Vox", "RomanColumn.glb"), (74, 2, -101), 45)
    for n, eye, at in (("walk", (84, 11, -82), (103, 7, -114)), ("front", (98, 9, -84), (103, 8, -118)), ("out", (140, 22, -160), (104, 4, -114)), ("spawn", (0, 10, -33), (90, 8, -112))):
        K.shoot(os.path.join(QA, "hub_%s.jpg" % n), eye, at, 50, (1280, 640))


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    fast = "fast" in args
    GREY[0] = "grey" in args
    global OUT, QA
    for a in args:                                                   # to=<folder>: files and pictures go there, for a look before anything in the game changes
        if a.startswith("to="):
            OUT = QA = os.path.abspath(a[3:])
            os.makedirs(OUT, exist_ok=True)
    if "hub" in args:
        in_hub(int(next((a for a in args if a.isdigit()), 1)))
        return
    for n in [a for a in args if a in MADE] or MADE:
        K.scene()
        m = MADE[n]()
        m.objects()
        P.report(m)
        P.check(m)
        if "check" in args:
            continue
        png = os.path.join(OUT, n + ".png")
        K.bake(m, png, **BAKE, **(dict(size=512, samples=64) if fast else {}))
        if "views" in args:
            views(m, png)
        rows = [(part or n, o, {"kind": "glow", "color": GLOW[part]} if part in GLOW else {"kind": "paint"}) for part, o in K.split(m, "")]
        K.export(os.path.join(OUT, n), rows, attachments=attachments(n))


if __name__ == "__main__":
    main()
