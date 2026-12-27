"""What the creatures of the Chrono Sanctum share: cogs, clock hands, hour strokes, hourglasses, ammonites, pine cone weights and the leg of a great bird.
Everything gives back a Skin (closed solids with their colours) for b.put(part, skin, studs=False), or through wear() with its lights on a glow part.
Use: from beasts import _s13_time as T
    T.cog(at, axis, r, teeth, thick, BRASS, hole=.4)       a toothed wheel; hole = 0: a full one with a domed middle
    T.hand(at, way, side, long, wide, BRASS, "spade")      the hand of a clock as a blade: "spade", "sword" or "leaf"
    T.ring(at, axis, r, wide, thick, BRASS)                a bevelled hoop
    T.strokes(at, axis, r0, r1, 12, wide, colour)          hour strokes without digits, every third one longer and wider
    T.hourglass(high, r, BRASS, LIGHT)                     stands on (0, 0, 0): plates, pillars, glass; its sand has the colour LIGHT
    T.ammonite(at, look, r, STONE)                         a coiled fossil shell with ribs
    T.pine(size, BRASS)                                    the pine cone weight of a cuckoo clock, hangs from (0, 0, 0)
    T.wear(b, part, skin, LIGHT)                           puts it on a part, what has the colour LIGHT on <part>Glow
    T.birdleg(b, tag, hip, knee, heel, foot, r, ...)       thigh and shank of a bird, as Leg<tag> and Shin<tag>
    python tools/art/turn.py tools/art/beasts/_s13_time.py             checks that every shape is closed"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _hair as H  # noqa: E402
import beast_facets as F  # noqa: E402

A = np.array
unit, ink, solid = H.unit, G.ink, G.solid
BRASS = [(0, (112, 62, 30)), (.5, (214, 150, 62)), (1, (255, 226, 140))]
STONE = [(0, (112, 96, 84)), (.5, (196, 176, 146)), (1, (244, 230, 200))]
IVORY = [(0, (176, 150, 116)), (.45, (240, 226, 196)), (1, (255, 252, 240))]
# share of the length, front edge, back edge, thickness: the shapes of clock hands for G.fin
HANDS = {
    "spade": ((0, -.46, .46, 1), (.08, -.34, .34, 1), (.50, -.26, .26, .9), (.57, -.50, .50, .9), (.70, -1, 1, 1), (.80, -.66, .66, .8), (1, 0, 0, 0)),
    "sword": ((0, -.52, .52, 1), (.10, -.36, .36, 1), (.66, -1, 1, .9), (1, 0, 0, 0)),
    "leaf": ((0, -.40, .40, 1), (.34, -1, 1, 1), (.70, -.72, .72, .8), (1, 0, 0, 0)),
}


def frame(axis, up=None):
    """-> (x, y) across an axis; y lies as near to `up` as it can"""
    z = unit(axis)
    up = A(up if up is not None else ((0, 0, 1.0) if abs(z[2]) < .9 else (0, 1.0, 0)), float)
    y = unit(up - z * (up @ z))
    return np.cross(y, z), y


def coat(top, main, low, k=.85):
    """a colour function: lighter where the hide looks up, darker where it looks down"""
    return lambda c, n: F.mix(F.mix(main, top, np.clip(n[:, 2], 0, 1) * k), low, np.clip(-n[:, 2], 0, 1) * k)


def wear(b, part, skin, light=None):
    """puts carved pieces on a part; the pieces in the colour `light` go on its glow part (Glow<part> for a leg: names that begin with Leg or Shin are legs)"""
    if light is None:
        return b.put(part, skin, studs=False)
    still, glow = G.split(skin, light)
    if still.q:
        b.put(part, still, studs=False)
    if glow.q:
        lit = "Glow" + part if part.startswith(("Leg", "Shin")) else part + "Glow"
        if lit not in b.pet.parts:
            b.part(lit, part, "glow", glow=light)
        b.put(lit, glow, studs=False)


def cog(at, axis, r, teeth, thick, colours, hole=.40, deep=.20, turn=0.0, up=None):
    """a toothed wheel round `at`, its flat side looks along `axis`; thick = half its thickness (32 triangles a tooth, without a hole 24)"""
    z, (x, y), p = unit(axis), frame(axis, up), A(at, float)
    s, a, q = 2 * math.pi / teeth, [], []
    for i in range(teeth):
        for e, k in ((-.31, 1 - deep), (-.17, 1), (.17, 1), (.31, 1 - deep)):
            a.append((i + e) * s + math.radians(turn))
            q.append(k)
    a, q = A(a), A(q)
    ring = lambda k, h: p + x * (np.sin(a) * r * k)[:, None] + y * (np.cos(a) * r * k)[:, None] + z * h        # noqa: E731
    top = lambda i, k: ink(colours, .5 + .10 * (k % 4 == 1), 1.0 - .05 * (k % 2))                              # noqa: E731
    if hole:
        return solid([ring(hole, -thick), ring(q, -thick), ring(q * .985, thick), ring(hole, thick)], lambda i, k: top(i, k) if i in (0, 2) else ink(colours, .12 if i == 1 else .05), loop=True)
    return solid([[p - z * thick], ring(q, -thick), ring(q * .985, thick), ring(.62, thick * 1.05), [p + z * thick * 1.7]],
                 lambda i, k: ink(colours, (.4, .12, .55, .82)[i], 1.0 - .05 * (k % 2)))


def hand(at, way, side, long, wide, colours, shape="spade", thick=.26, light=None, edge=None):
    """the hand of a clock as a blade with a ridge (28 to 52 triangles)"""
    return G.fin(at, way, side, long, wide, colours, HANDS[shape], thick, light=light, edge=edge)


def ring(at, axis, r, wide, thick, colours, n=20, up=None):
    """a bevelled hoop: wide = half its width outward, thick = half its width along the axis (8 triangles a step). colours = a ramp or one flat colour"""
    z, (x, y), p = unit(axis), frame(axis, up), A(at, float)
    a = np.arange(n) * 2 * math.pi / n
    at_ = lambda k, h: p + x * (np.sin(a) * k)[:, None] + y * (np.cos(a) * k)[:, None] + z * h                  # noqa: E731
    flat = np.isscalar(colours[0])
    return solid([at_(r - wide, 0), at_(r, -thick), at_(r + wide, 0), at_(r, thick)], colours if flat else (lambda i, k: ink(colours, (.25, .35, .75, .95)[i], 1 - .06 * (k % 2))), loop=True)


def strokes(at, axis, r0, r1, count, wide, colour, thick=.05, up=None, both=False):
    """hour strokes round a dial, every third one longer and wider; colour = one flat colour (12 triangles each). both = they come out on both sides"""
    z, (x, y), p, out = unit(axis), frame(axis, up), A(at, float), []
    for i in range(count):
        a = 2 * math.pi * i / count
        d, s = x * math.sin(a) + y * math.cos(a), x * math.cos(a) - y * math.sin(a)
        big = i % 3 == 0
        w, i0 = wide * (1 if big else .60), r0 if big else r0 + (r1 - r0) * .34
        out.append(solid([[p + d * q + s * e * w + z * h for e, h in ((-1, -thick * both), (1, -thick * both), (1, thick), (-1, thick))] for q in (i0, r1)], colour))
    return H.join(out)


def disc(at, axis, r, thick, colours, n=16, up=None, dome=.0):
    """a flat round plate with a bevel"""
    z, (x, y), p = unit(axis), frame(axis, up), A(at, float)
    a = (np.arange(n) + .5) * 2 * math.pi / n
    at_ = lambda k, h: p + x * (np.sin(a) * k * r)[:, None] + y * (np.cos(a) * k * r)[:, None] + z * h          # noqa: E731
    return solid([[p - z * thick], at_(.94, -thick), at_(1, 0), at_(.94, thick), [p + z * (thick + dome)]],
                 colours if np.isscalar(colours[0]) else (lambda i, k: ink(colours, (.2, .25, .7, .55)[i], 1 - .05 * (k % 2))))


def hourglass(high, r, metal, light, glass=((0, (150, 190, 214)), (1, (232, 248, 255))), pillars=4, n=10):
    """an hourglass that stands on (0, 0, 0). The sand (in the colour `light`) lies in the lower half and still hangs in the upper one"""
    a = np.arange(n) * 2 * math.pi / n
    at_ = lambda k, z: np.c_[np.sin(a) * k * r, np.cos(a) * k * r, np.full(n, z * high)]                        # noqa: E731
    out = []
    bulb = lambda rows, paint: out.append(solid([at_(k, z) for z, k in rows], paint))                          # noqa: E731
    clear = lambda i, k: ink(glass, .2 + .7 * (k % 5 == 1), 1 - .05 * (k % 2))                                 # noqa: E731
    bulb([(.10, .66), (.17, .80), (.27, .76)], light)
    bulb([(.265, .765), (.36, .52), (.47, .13)], clear)
    bulb([(.465, .10), (.53, .10), (.64, .52), (.70, .68)], light)
    bulb([(.695, .69), (.80, .81), (.90, .66)], clear)
    for z, s in ((0, 1), (1, -1)):                          # the plates: three steps
        prof = ((0, 1.05), (.045, 1.12), (.07, 1.0), (.085, .82), (.115, .78))
        out.append(solid([at_(k, z + s * h) for h, k in prof], lambda i, k: ink(metal, (.2, .45, .95, .5, .8, .3)[i + 1], 1 - .07 * (k % 2))))
    for i in range(pillars):
        q = 2 * math.pi * (i + .5) / pillars
        p, m = A((math.sin(q), math.cos(q), 0)) * r * .92, np.arange(5) * 2 * math.pi / 5
        row = lambda z, k: p + np.c_[np.sin(m) * k * r, np.cos(m) * k * r, np.full(5, z * high)]               # noqa: E731,B023
        out.append(solid([row(.06, .10), row(.30, .07), row(.44, .07), row(.50, .13), row(.56, .07), row(.94, .10)], lambda i, k: ink(metal, (.3, .3, .5, .95, .95, .5, .5)[i + 1], 1 - .08 * (k % 2))))
    return H.join(out)


def ammonite(at, look, r, colours, turns=2.1, steps=22, roll=0.0, thick=.9):
    """a coiled shell that lies on a surface and looks along `look`: ribbed, thin in the middle and thick at its mouth (12 triangles a step)"""
    t = np.linspace(0, 1, steps + 1)
    a, q = t * turns * 2 * math.pi, r * (.16 + .62 * t ** 1.35)
    rows = []
    for i in range(steps + 1):
        d = A((math.sin(a[i]), 0, math.cos(a[i])))
        w = r * (.09 + .27 * t[i] ** 1.2) * (1.12 if i % 2 else .92)
        c = d * q[i]
        rows.append([c + d * w * math.cos(m) - A((0, 1.0, 0)) * w * thick * (math.sin(m) + .35) for m in np.arange(6) * math.pi / 3])
    s = solid(rows, lambda i, k: ink(colours, .22 + .70 * max(0, min(i, steps - 1)) / steps, (1.12 if i % 2 else .82) * (1.05 if k in (1, 2) else .9)))
    return G.place(s, at, look, roll=roll)


def pine(size, colours):
    """the weight of a cuckoo clock: a pine cone of brass scales that hangs from (0, 0, 0) (about 100 triangles)"""
    out, n = [], 6
    for i, (z, k) in enumerate(((-.16, .20), (-.36, .34), (-.60, .36), (-.86, .26))):
        a = (np.arange(n) + .5 * (i % 2)) * 2 * math.pi / n
        at_ = lambda w, h: np.c_[np.sin(a) * w * size, np.cos(a) * w * size, np.full(n, h * size)]              # noqa: E731,B023
        out.append(solid([at_(k * .55, z + .14), at_(k * 1.05, z - .06), at_(k * .70, z - .20)], lambda i_, k_: ink(colours, .3 + .35 * i_, 1 - .12 * (k_ % 2))))
    a = np.arange(4) * math.pi / 2
    out.append(solid([[(0, 0, .02 * size)], np.c_[np.sin(a) * .09 * size, np.cos(a) * .09 * size, np.full(4, -.05 * size)], np.c_[np.sin(a) * .13 * size, np.cos(a) * .13 * size, np.full(4, -.90 * size)], [(0, 0, -1.22 * size)]], lambda i, k: ink(colours, .4 + .1 * i)))
    return H.join(out)


def birdleg(b, tag, hip, knee, heel, foot, r, thigh, shank, claw, l=1.8, toe=.22, tris=(120, 260), top=(.10, .30), lift=0.0):
    """the leg of a great bird in two rigid parts. r = (half width and depth of the thigh), at the knee, at the heel, above the foot; thigh, shank = colour
    functions, claw = a ramp; foot = (x, y); lift = how high the foot hangs above the ground -> (upper Skin, lower Skin)"""
    h, k, w = (A(p, float) for p in (hip, knee, heel))
    s = 1 if h[0] > 0 else -1
    (a, d), rk, rh, rf = r
    up = F.skin([F.loft([h + (-top[0] * s, .05, top[1]), h, h * .5 + k * .5, k, k + (k - h) * .08], [(a * .7, d * .7), (a, d), (a * .84, d * .80), rk, rk * .6], 8, (0, -1, 0))], tris[0], .05, 1).paint(thigh)
    toes, claws = F.talons(foot[0], foot[1], l=l, r=toe, h=toe * 1.65)
    f = A((foot[0], foot[1], 0.0))
    move = lambda q: F.move(q, (0, 0, lift))                                       # noqa: E731
    low = F.skin([F.blob(k, (rk * .92,) * 3), F.loft([k, k * .55 + w * .45, w, w * .45 + (f + (0, 0, lift)) * .55, f + (0, 0, lift + toe)], [rk * .94, rh * 1.10, rh * 1.08, rf, rf * 1.25], 8, (0, -1, 0)), *map(move, toes)], tris[1], .045, 1).paint(shank)
    b.leg(tag, hip, knee, up, low)
    b.solid("Shin" + tag, list(map(move, claws)), lambda c, n: F.mix(ink(claw, .15), ink(claw, .95), np.clip(.45 + .55 * n[:, 2], 0, 1)))
    return up, low


def test():
    things = {"cog": cog((0, 0, 0), (0, -1, 0), 1, 8, .1, BRASS), "wheel": cog((0, 0, 0), (0, 0, 1), 1, 9, .1, BRASS, 0), "ring": ring((0, 0, 0), (0, -1, .2), 1, .1, .1, BRASS),
              "strokes": strokes((0, 0, 0), (0, -1, 0), .7, .9, 12, .05, (255, 255, 255)), "disc": disc((0, 0, 0), (1, 0, 0), 1, .1, BRASS), "hourglass": hourglass(2, .6, BRASS, (255, 255, 0)),
              "ammonite": ammonite((0, 0, 0), (1, 0, 0), .6, STONE), "pine": pine(.6, BRASS), **{s: hand((0, 0, 0), (0, 0, 1), (1, 0, 0), 2, .2, BRASS, s) for s in HANDS}}
    for n, s in things.items():
        assert not H.holes(s), n + " has a hole"
        print("  %-10s %4d triangles" % (n, H.tris(s)))
    print("TEST OK", flush=True)


if __name__ == "__main__":
    test()
