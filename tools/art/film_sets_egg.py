"""The place where the Winter Eggs hatch (docs/WINTER_EGG.md, src/client/Cine/SetsEgg.luau): the top of the highest peak at night. A ring of paving in
snow and ice between rocks, a raised round stone in its middle, a nest of ice, behind it the crown: ice crystals as
high as a house that stand like two open wings, the sky between them, with veins of light in them, and the peaks all round. How to build it: setkit.py.

The lens looks toward -Z: he comes up at +Z, the crown stands at -Z. Glow parts are dark until the egg answers; the film lights them from the middle out."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import setkit as T  # noqa: E402
from wing_sets_tomb import along, brick  # noqa: E402

T.MODELS.clear()                                                        # the tomb's own
S, P = T.S, T.paint
P("rock", (24, 26, 84), (92, 104, 190))
P("rock2", (34, 34, 104), (120, 134, 214))
P("snow", (142, 164, 238), (248, 251, 255))
P("flag", (96, 122, 214), (216, 230, 255))
P("flagice", (56, 118, 214), (170, 224, 255))
P("ice", (34, 86, 196), (206, 246, 255))
P("ice2", (70, 146, 228), (232, 252, 255))
P("deep", (20, 40, 128), (74, 132, 226))


def way(az):
    """a direction on the floor: 0 = toward +Z (the lens), 90 = toward +X"""
    return np.array((math.sin(math.radians(az)), 0, math.cos(math.radians(az))))


def shard(r, h, foot=.8, wide=.2, neck=.7, n=6, spin=0.0):
    """a crystal with an edge toward +Z: from its foot at 0 up to its point"""
    return S.lathe([(r * foot, 0), (r, h * wide), (r * .86, h * neck), (r * .12, h * .985), (0, h)], n, 24, spin)


def icicle(r, h):
    return S.lathe([(0, -h), (r * .45, -h * .55), (r, 0), (r * .6, .4)], 6, 40)


def capped(m, at, size, rot=(0, 0, 0), paint="rock", taper=(.8, .8), snow=.16, part="", layers=True):
    """a rock with its foot at `at` and snow lying on it; a tall one in two or three broken layers, snow on every step"""
    w, h, d = size
    R = S.turn(*rot)
    at = np.array(at, float)
    r = np.random.default_rng(int(abs(at @ (7.3, 3.1, 5.7)) * 100) % 99991)
    n = (3 if h > 1.9 * w else 2 if h > 1.1 * w else 1) if layers else 1
    cuts = [0] + sorted(r.uniform(.3, .75) if n == 2 else (.26 + .32 * k + r.uniform(0, .16)) for k in range(n - 1)) + [1]
    for k in range(n):
        lo, hi = cuts[k], cuts[k + 1]
        u = lambda q: np.array((1 + (taper[0] - 1) * q, 1 + (taper[1] - 1) * q))
        (w0, d0), (w1, d1) = u(lo) * (w, d) * (1 - .05 * k), u(hi) * (w, d) * (1 - .05 * k)
        Q = R @ S.turn(0, r.uniform(-13, 13) if k else 0, 0)
        c = at + R @ np.array((r.uniform(-.05, .05) * w if k else 0, h * lo - (.6 if k else 0), r.uniform(-.05, .05) * d if k else 0))
        tall = h * (hi - lo) + (.6 if k else 0)
        m.add(brick((w0, tall, d0), .16, (w1 / w0, d1 / d0)), paint if k % 2 == 0 else "rock2" if paint == "rock" else "rock", at=tuple(c + Q @ np.array((0, tall / 2, 0))), rot=Q, part=part)
        t = max(snow * min(w, d), .5) * (1 if k == n - 1 else .55)
        m.add(brick((w1 * 1.07, t, d1 * 1.07), .42, (.86, .86)), "snow", at=tuple(c + Q @ np.array((0, tall + t * .2, 0))), rot=Q, part=part)
        if layers and min(w, d) > 6:                                    # a splinter that leans on its side
            sd = 1 if r.random() < .5 else -1
            m.add(brick((w0 * .3, tall * r.uniform(.45, .8), d0 * .5), .2, (.7, .7)), "rock2" if paint == "rock" else "rock", at=tuple(c + Q @ np.array((sd * w0 * .5, tall * .3, r.uniform(-.2, .3) * d0))), rot=Q @ S.turn(0, r.uniform(-20, 20), sd * -7), part=part)


def crack(m, pts, r, part):
    """a thin vein of light along points on a surface, thinner toward its end"""
    k = len(pts)
    m.add(S.tube(pts, [r * (1 - .7 * i / (k - 1)) for i in range(k)], 4, power=2), "glow", part=part)


# ------------------------------------------------------------------------------------------------ the top of the peak

@T.model
def EggSummit():
    r = np.random.default_rng(5)
    m = T.Set("EggSummit", grow=1.15, reach=40)
    m.add(S.lathe([(20, -30), (49, -9), (50, -3), (47, -2.2)], 20), "deep")                      # what one sees down in the joints
    for k in range(6):                                                  # the paving: rings of slabs, no two of one height
        R = 14.6 + 6.1 * k
        n = int(math.tau * R / 7.4)
        for i in range(n):
            az = 360 / n * (i + .5 * (k % 2)) + r.uniform(-1.2, 1.2)
            q = r.random()
            m.add(brick((math.tau * R / n - .5, 4, 5.6), .13), "flagice" if q < .22 else "snow" if q < .5 else "flag", at=tuple(way(az) * R + (0, -2 - r.uniform(0, .26), 0)), rot=(r.uniform(-1, 1), az, r.uniform(-1, 1)))
    # the round stone in the middle: three broken steps
    for k, (R, y) in enumerate(((13.2, .9), (11.4, 1.9), (9.6, 2.9))):
        n = 15 - 2 * k
        for i in range(n):
            az = 360 / n * i + 9 * k + r.uniform(-1.5, 1.5)
            m.add(brick((math.tau * R / n - .28, 3.4, 4.6), .16), ("flag", "flagice", "snow")[(i + k) % 3 if r.random() < .5 else k], at=tuple(way(az) * (R - 2.1) + (0, y - 1.7 - r.uniform(0, .14), 0)), rot=(0, az, 0))
    m.add(S.lathe([(8, 0), (8.2, 2.4), (7.6, 2.86)], 14), "flag")
    # rocks all round in heaps of three to five round a tall one, low where he comes up and behind the crown, high at both sides
    az = 33.0
    while az < 330:
        side = abs(math.sin(math.radians(az))) ** 1.3
        tall = (9 + 21 * side) * r.uniform(.7, 1.25)
        R = 49 + r.uniform(-1, 4)
        capped(m, way(az) * R + (0, -6, 0), (r.uniform(9, 14), tall + 6, r.uniform(9, 12)), (r.uniform(-3, 7), az + r.uniform(-16, 16), r.uniform(-6, 6)), "rock" if r.random() < .6 else "rock2", (r.uniform(.5, .72), r.uniform(.5, .74)), part="Rim")
        step = r.uniform(11, 17)
        for k in range(int(r.integers(2, 5))):
            a2 = az + r.uniform(-.6, .6) * step
            low = tall * r.uniform(.22, .68)
            capped(m, way(a2) * (R + r.uniform(-7, 2)) + (0, -6, 0), (r.uniform(5, 9.5), low + 6, r.uniform(5, 8.5)), (r.uniform(-9, 9), a2 + r.uniform(-30, 30), r.uniform(-11, 11)), "rock2" if k % 2 else "rock", (r.uniform(.6, .9), r.uniform(.6, .9)), part="Rim", layers=low > 9)
        az += step
    for i in range(34):                                                 # the cliff under them, broken in no order
        az, y = r.uniform(0, 360), -r.uniform(18, 56)
        w = r.uniform(12, 24)
        capped(m, way(az) * (46 - .34 * y + r.uniform(-4, 3)) + (0, y - 8, 0), (w, r.uniform(20, 34), w * .8), (r.uniform(-4, 12), az + r.uniform(-25, 25), r.uniform(-9, 9)), "rock" if i % 3 else "rock2", (r.uniform(.5, .8), r.uniform(.5, .75)), .12, part="Rim", layers=False)
    m.add(S.lathe([(68, -64), (58, -36), (49, -9)], 22), "rock")
    for i in range(3):                                                  # three broad steps up to him
        m.add(brick((22 - 2.5 * i, 4, 5.4), .16), "snow" if i % 2 else "flag", at=(.6 * (-1) ** i, -5.4 + 1.5 * i, 58 - 4.4 * i), rot=(0, (-1) ** i * 2, 0))
    for i in range(22):                                                 # snow blown against the rocks, and what fell from them
        az = 16.4 * i + r.uniform(-5, 5)
        if math.cos(math.radians(az)) > .9:
            continue
        m.add(S.ball((r.uniform(8, 13), r.uniform(2.4, 4.2), r.uniform(5, 8)), 9, 5, 2.5), "snow", at=tuple(way(az) * r.uniform(41, 44) + (0, -.2, 0)), rot=(0, az, 0))
        c = way(az + 7) * r.uniform(34, 39)
        s = r.uniform(1.1, 2.6)
        m.add(brick((s * 1.3, s, s), .24, (.85, .85)), "rock2" if i % 2 else "flagice", at=tuple(c + (0, s * .4, 0)), rot=(r.uniform(-14, 14), r.uniform(0, 90), r.uniform(-14, 14)))
    # cracks from the round stone out to the rocks: the light runs in them. V1 the inner half, V2 the outer
    for i in range(9):                                                  # on the round stone, from the nest to its edge: V0
        az, R, pts = 40 * i + 8, 4.9, []
        while True:
            v = way(az) * R + (0, 0, -4)
            if math.hypot(v[0], v[2]) > 9.3:
                break
            pts.append(tuple(v + (0, 2.93, 0)))
            R += r.uniform(.8, 1.4)
            az += r.uniform(-6, 6)
        if len(pts) > 1:
            crack(m, pts, .13, "GlowV0")
    for i in range(11):
        az, R = 32.7 * i + 12 + r.uniform(-6, 6), 13.3
        pts = [way(az) * R]
        for k in range(12):
            R += r.uniform(1.6, 2.6)
            az += (-1) ** k * r.uniform(2, 7) * 18 / R
            pts.append(way(az) * R)
            if k in (3, 6, 9):                                          # a branch
                b2, q = az + r.uniform(9, 17) * (-1) ** (k // 3), [pts[-1]]
                for j in range(3):
                    q.append(way(b2 + (j % 2) * 3) * (R + 1.7 * (j + 1)))
                crack(m, [tuple(v + (0, .03, 0)) for v in q], .11, "GlowV1" if k < 6 else "GlowV2")
        pts = [tuple(v + (0, .03, 0)) for v in pts]
        crack(m, pts[:7], .17, "GlowV1")
        crack(m, pts[6:], .12, "GlowV2")
    return m


# ------------------------------------------------------------------------------------------------ the crown

@T.model
def EggCrown():
    """its foot is the paving behind the round stone; two wings of crystals, low in the middle, so that what hatches stands before the sky"""
    r = np.random.default_rng(11)
    m = T.Set("EggCrown", grow=1.8, reach=34)
    veins = "ABCDE"

    def stand(x, z, rad, h, lean, back, paint, vein=None):
        R = S.turn(-back, 0, -lean)
        s = shard(rad, h)
        m.add(s, paint, at=(x, -2, z), rot=R)
        if vein:                                                        # on both faces that look at us, each in its own plane
            for sd in (-1, 1):
                def on(u, turn):
                    rr = np.interp(u, (0, .2, .7, .985), (.8 * rad, rad, .86 * rad, .12 * rad)) * math.cos(math.pi / 6) / math.cos(math.radians(turn - 30))
                    t = math.radians(sd * turn)
                    return tuple(np.array((x, -2, z)) + R @ np.array((rr * math.sin(t), h * u, rr * math.cos(t))))
                us = np.linspace(.07, .9 - .16 * (sd > 0), 9) + np.r_[0, r.uniform(-.025, .025, 7), 0]
                ts = [26 + (-1) ** k * r.uniform(3, 13) for k in range(9)]
                crack(m, [on(u, t) for u, t in zip(us, ts)], .06 * rad + .04, "Glow" + vein)
                for k in (2, 4, 6):                                     # branches
                    end = 5 if ts[k] < 26 else 50
                    crack(m, [on(us[k], ts[k]), on(us[k] + .035, (ts[k] + end) / 2 + 4), on(us[k] + .085, end)], .04 * rad + .02, "Glow" + vein)

    for i in range(-5, 6):                                              # the great fan
        a = abs(i)
        h = (13, 25, 41, 55, 46, 30)[a] * r.uniform(.96, 1.04)
        stand(6.7 * i, -31 + .5 * a * a, (3.4, 4.4, 5.3, 6.1, 5.3, 4.2)[a], h, 5.6 * i, 5, "ice", veins[min(a, 4)])
        R = S.turn(-5, 0, -5.6 * i)                                     # two or three that grow out of its side
        for k in range(3 if a < 3 else 2):
            u, sd = r.uniform(.12, .5), 1 if (k + i) % 2 else -1
            rad = (3.4, 4.4, 5.3, 6.1, 5.3, 4.2)[a]
            at = np.array((6.7 * i, -2, -31 + .5 * a * a)) + R @ np.array((sd * rad * .55, h * u, rad * .45))
            m.add(shard(rad * r.uniform(.2, .32), h * r.uniform(.14, .24)), "ice2", at=tuple(at), rot=R @ S.turn(r.uniform(18, 34), 0, -sd * r.uniform(26, 44)))
    for i in range(-5, 5):                                              # before it, in the gaps, a lower one
        x = i + .5
        a = abs(x)
        stand(6.7 * x, -25.4 + .5 * a * a, 2.3 + .22 * a, (9 + 3.4 * a) * r.uniform(.85, 1.15), 7.5 * x, 0, "ice2" if i % 2 else "ice", None)
    for i in range(17):                                                 # and at its foot small ones, every way
        x = -34 + 4.2 * i + r.uniform(-1, 1)
        stand(x, -20.6 + .012 * x * x + r.uniform(-1, 1), r.uniform(.9, 1.7), r.uniform(4.5, 10), .7 * x + r.uniform(-14, 14), r.uniform(-24, 6), "ice2", None)
    for i in range(11):                                                 # snow between them
        x = -35 + 7 * i
        m.add(S.ball((r.uniform(8, 11), r.uniform(3, 5), r.uniform(6, 8)), 9, 5, 2.5), "snow", at=(x, -.4, -23.5 + .012 * x * x), rot=(0, r.uniform(-20, 20), 0))
    return m


# ------------------------------------------------------------------------------------------------ the nest, and small things

@T.model
def EggNest():
    """0 = where the egg stands, open toward +Z and -X"""
    r = np.random.default_rng(2)
    m = T.Set("EggNest", grow=2.2, reach=10)
    m.add(S.lathe([(5.2, -1), (5.4, -.2), (4.6, .32), (0, .42)], 14), "snow")
    for i in range(13):
        az = 360 / 13 * i + r.uniform(-5, 5)
        d = way(az)
        h = r.uniform(3.4, 5.6)
        if 62 < az % 360 < 238:                                         # open to the lens and to the left, where he stands
            m.add(shard(r.uniform(.7, 1), h, .9), "ice" if i % 3 else "ice2", at=tuple(d * 4.5 + (0, -.5, 0)), rot=S.turn(0, az, 0) @ S.turn(r.uniform(30, 44), 0, r.uniform(-14, 14)))
        d = way(az + 14)
        m.add(brick((1.7, 1.2, 1.3), .3), "flag" if i % 2 else "ice2", at=tuple(d * 5.1 + (0, .1, 0)), rot=(r.uniform(-14, 14), az + 14, r.uniform(-12, 12)))
    return m


@T.model
def EggCluster():
    r = np.random.default_rng(8)
    m = T.Set("EggCluster", grow=2.5, reach=8)
    m.add(S.ball((7, 2.4, 6), 10, 5, 2.5), "snow", at=(0, -.2, 0))
    for x, z, rad, h, a, b in ((0, 0, 1.35, 8.6, 3, 4), (1.7, .4, 1, 5.6, -24, 2), (-1.7, .3, 1.05, 6.2, 22, 6), (.6, 1.6, .75, 3.6, -8, 28), (-.8, -1.5, .8, 4.6, 10, -26), (2.6, -.9, .6, 3, -40, -10)):
        m.add(shard(rad, h), "ice" if rad > 1 else "ice2", at=(x, 0, z), rot=(b, r.uniform(-20, 20), a))
    m.add(S.ball((1.6, 1.2, 1.6), 8, 5, 2.4), "glow", at=(.5, 1.2, 1.1), part="GlowCore")
    return m


@T.model
def EggFlower():
    """a flower of frost, 2.4 high"""
    m = T.Set("EggFlower", grow=2, reach=4)
    m.add(S.tube([(0, -.3, 0), (.05, .7, 0), (0, 1.5, .1)], [.16, .13, .11], 6), "ice")
    for k in range(6):
        R = S.turn(0, 60 * k, 0) @ S.turn(52, 0, 0)
        m.add(shard(.3, 1.35, .5, .5, .75, 4), "ice2", at=tuple(np.array((0, 1.5, .1)) + R @ np.array((0, .1, 0))), rot=R)
    for s in (-1, 1):
        m.add(shard(.2, .95, .5, .45, .75, 4), "ice", at=(0, .4, 0), rot=(0, 0, s * 58))
    m.add(S.ball((.55, .5, .55), 8, 5), "glow", at=(0, 1.75, .1), part="GlowHeart")
    return m


@T.model
def EggLedge():
    """a rock that hangs over, close to the lens: icicles under its brow. It stands left of the picture and leans to the right"""
    r = np.random.default_rng(21)
    m = T.Set("EggLedge", grow=1.8, reach=16)
    capped(m, (-4, -6, 0), (12, 18, 11), (0, 8, -4), "rock", (.84, .84))
    capped(m, (-7.5, -6, 5), (9, 12, 8), (6, -14, 6), "rock2")
    capped(m, (3.4, -6, 2.6), (7, 9.5, 7), (4, 20, -8), "rock2")
    m.add(brick((17, 5.4, 10.6), .2, (.88, .86)), "rock", at=(.6, 14.4, .2), rot=(0, 5, -7))
    m.add(brick((16.4, 2.6, 10), .42, (.88, .86)), "snow", at=(1, 17.7, .2), rot=(0, 5, -7))
    for i in range(9):
        x = -2 + 1.32 * i
        m.add(icicle(r.uniform(.4, .75), r.uniform(1.8, 5.6)), "ice2" if i % 2 else "ice", at=(x, 11.9 - .12 * (x + 1), 3.4 - 1.5 * (i % 3) + r.uniform(-.4, .4)))
    for x, z, h in ((6.6, 5.4, 4.6), (8, 4.2, 3.2), (5.4, 6.6, 2.6)):
        m.add(shard(.24 * h, h), "ice2", at=(x, -1, z), rot=(r.uniform(0, 14), 0, -10 * (x - 6.4)))
    return m


@T.model
def EggMount():
    """a mountain of the ring far round: about 190 high, 0 = its foot. Its front is +Z"""
    r = np.random.default_rng(31)
    m = T.Set("EggMount", grow=1.2, least=0, reach=60)
    for cx, cz, R0, H in ((0, 0, 96, 176), (-74, 22, 62, 104), (70, -10, 66, 122), (24, 40, 50, 84)):      # the peak and its shoulders
        m.add(S.lathe([(.86 * R0, -14), (.62 * R0, .3 * H), (.34 * R0, .62 * H), (.12 * R0, .95 * H)], 9, 20), "rock", at=(cx, 0, cz))
        for k in range(6):
            y, R = H * k / 6, R0 * (1 - k / 6) ** .92
            n = max(int(math.tau * R / 46), 1)
            for i in range(n):
                az = 360 / n * i + r.uniform(-16, 16)
                if n > 3 and math.cos(math.radians(az)) < -.55:         # its back is never seen
                    continue
                w = r.uniform(30, 46) * (1.1 - .08 * k)
                h = H / 6 * r.uniform(1.3, 1.9) * (1.25 if n == 1 else 1)
                d = way(az) * (R * .72 if n > 1 else 0)
                capped(m, tuple(d + (cx, y - 12, cz)), (w, h, w * .84), (r.uniform(6, 20) if n > 1 else 4, az + r.uniform(-20, 20), r.uniform(-9, 9)), "snow" if y > .62 * H and r.random() < .7 else "rock2" if r.random() < .4 else "rock", (r.uniform(.42, .62), r.uniform(.42, .62)), .2 if k > 1 else .12, layers=False)
    return m


if __name__ == "__main__":
    T.run("Egg")
