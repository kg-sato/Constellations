"""wing_sets_ravens (2026-12-23, in cubes since 2026-12-28): the road to the black sun of Void Raven's film (docs/SET_FILMS.md "10 Void Raven",
src/client/Cine/SetsRavens.luau) in the look of section 10 (tools/art/film_kit.py): a studded road of plates, a broken cloister, dead trees and a sun out of
cubes. The walls full of windows round it are section 10's own (AccretionWall), which the film clones. The ravens come from film_figures.py.
    python tools/art/turn.py tools/art/wing_sets_ravens.py [only=RavensArcade,...] [views]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import film_figures as FF  # noqa: E402
import film_kit as F  # noqa: E402
import setkit as T  # noqa: E402

S, K = T.S, T.K
F.section(10)
T.paint("mist", (255, 222, 255), (150, 104, 226))
T.paint("quill", (150, 104, 206), (246, 226, 255))                       # the feather
T.paint("barb0", (52, 38, 96), (112, 76, 178))
T.paint("barb1", (68, 48, 118), (136, 94, 206))
T.paint("barbtip", (112, 76, 178), (184, 136, 246))
T.paint("down", (132, 104, 186), (206, 176, 244))


ARCH_W, ARCH_N = 11, 6                                                   # one bay of the cloister, how many
TOP = 17.6                                                               # the wall's flat head


@T.model
def RavensArcade():
    """the cloister: six bays, x from -33 to 33, the wall's flat head at y = 17.6; its fourth bay carries a gable with a round window, the fifth is only half an
    arch, a rib that ends in the air behind its keystone, of the sixth a stump is left"""
    m = F.Set("RavensArcade")
    g = m.cubes(1, (-37, 0, -7), (37, 30, 6), at=(0, TOP - 18, 0))
    x, y, z = g.X, g.Y, np.abs(g.Z)
    x0 = -ARCH_W * ARCH_N / 2
    bay = np.floor((x - x0) / ARCH_W)
    u = (x - x0) % ARCH_W - ARCH_W / 2                                   # from the middle of a bay
    arch = lambda r, h: (u / r) ** 2 + (np.maximum(y - 8, 0) / h) ** 2 < 1                # noqa: E731
    torn = y < 12 + 3 * K.hash3(np.floor(x / 2).astype(int), 0, 0, 3)
    whole = (bay >= 0) & (bay < 4) | (bay == 4) & (u < -2.5) & ((u < -4) | torn)
    F.blocks(g, whole & (y > 8) & (y < 18) & (z < 2) & ~arch(3.5, 6.5), ("Rock", "Mauve", "RockD"), 3, 2)
    ring = (y > 8) & arch(4.6, 7.6) & ~arch(3.5, 6.5) & (z < 3) & ((bay >= 0) & (bay < 4) | (bay == 4) & (u < 1.5))
    g.put("RockL", ring)
    g.put("Indigo", ring & (np.floor((np.arctan2(y - 8, u)) * 3.2).astype(int) % 2 == 0))
    g.put("RockL", (bay >= 0) & (bay < 4) & (np.abs(u) < 1) & (y > 14) & (y < 17) & (z < 3))                       # the keystones
    g.put("RockL", ((bay >= 0) & (bay < 4) | (bay == 4) & (u < -3)) & (y > 16) & (y < 18) & (z < 3))               # the head, a cornice under it
    g.put("Mauve", ((bay >= 0) & (bay < 4)) & (y > 17) & (y < 18) & (z < 3) & (np.floor(x / 3).astype(int) % 2 == 0))
    for i in range(ARCH_N + 1):
        a, high = np.abs(x - x0 - i * ARCH_W), (8, 8, 8, 8, 8, 6, 3)[i]
        F.blocks(g, (a < 2) & (z < 2) & (y < high + (i > 4) * (x > x0 + i * ARCH_W)), ("Rock", "Mauve"), 2.4, i)
        g.put("RockL", (a < 3) & (z < 3) & (y < 1))
        if i < 5:
            g.put("RockL", (a < 3) & (z < 3) & (y > 7) & (y < 9))
    cx = x0 + 3.5 * ARCH_W                                               # the gable: a pointed wall in steps with a round window
    a, h = np.abs(x - cx), y - 18
    F.blocks(g, (h > 0) & (h < 11) & (a < 5.6 - np.maximum(np.floor((h - 1) / 2), 0)) & (z < 1), ("Rock", "Mauve", "RockD"), 3, 5)
    q = np.hypot(x - cx, h - 5)
    g.put("Indigo", (q < 4.2) & (z < 2))
    g.put("RockL", (q < 4.2) & (z < 2) & (np.floor(np.arctan2(h - 5, x - cx) * 2.55).astype(int) % 2 == 0))
    g.cut(q < 2.9)
    for bx, bz, k, tall in ((20, -4, 2, 2), (24, -3, 1, 1), (29, -5, 1.5, 2), (19, 4, 1.5, 2), (31, 4, 1, 1), (26, 3, 1, 2)):               # what has fallen
        g.put("Rock", g.box((bx - k, 0, bz - k), (bx + k, tall, bz + k)))
        g.put("RockL", g.box((bx - k, 0, bz - k), (bx, tall + 1, bz + k * .3)))
    return m


@T.model
def RavensPillar():
    """a pillar that stands alone, 15 high"""
    m = F.Set("RavensPillar")
    g = m.cubes(.75, (-4.5, 0, -4.5), (4.5, 15, 4.5))
    F.pillar(g, (0, 0, 0), 2.2, 15, "Rock", "RockL", 2)
    g.put("Mauve", (np.floor(g.Y / 2.25).astype(int) % 2 == 0) & g.has("Rock"))
    return m


def tree(m, seed, height, lean, spread, n):
    """a dead tree out of cubes: a trunk that winds, boughs that wind too, twigs; nothing is thinner than one cube and a half"""
    r = np.random.default_rng(seed)
    g = m.cubes(1, (-height * .6, -2, -height * .6), (height * .75, height + 3, height * .6))

    def limb(path, thick):
        for (a, b), (ra, rb) in zip(zip(path, path[1:]), zip(thick, thick[1:])):
            g.put("Tint", g.cap(a, b, max(ra, .78), max(rb, .78)))
    trunk = [np.array((lean * (k / 6) ** 1.6 * height * .5 + .035 * height * math.sin(k * 1.7 + seed), height * k / 6, .03 * height * math.cos(k * 2.1 + seed))) for k in range(7)]
    limb(trunk, [height * q for q in (.066, .05, .042, .034, .028, .02, .01)])
    for a in range(5):                                                   # its roots
        w = math.tau * a / 5 + r.uniform(-.3, .3)
        d = np.array((math.cos(w), 0, math.sin(w)))
        limb([d * height * .03 + (0, height * .05, 0), d * height * .085 + (0, height * .015, 0), d * height * .13 + (0, -1, 0)], [height * .032, height * .024, height * .018])
    for b in range(n):
        u = .34 + .58 * b / max(n - 1, 1)
        i = min(int(u * 6), 5)
        at = trunk[i] + (trunk[i + 1] - trunk[i]) * (u * 6 - i)
        w = b * 2.4 + r.uniform(-.4, .4)
        long = height * spread * (1.15 - u) * r.uniform(.8, 1.15)
        d = np.array((math.cos(w), 0, math.sin(w) * .55))
        d /= np.linalg.norm(d)
        p = [at, at + d * long * .34 + (0, long * .06, 0), at + d * long * .66 + (0, long * (.20 + .1 * r.random()), 0), at + d * long + (0, long * (.46 + .2 * r.random()), 0)]
        t = height * (.03 * (1.15 - u) + .006)
        limb(p, [t, t * .8, t * .6, t * .3])
        for e, side in ((1, 1), (2, -1), (2, 1)):                        # its twigs
            q = d * .5 + np.array((0, .8, 0)) + np.array((-d[2], 0, d[0])) * side * .7
            l2 = long * (.34, .26, .22)[e - 1 if side > 0 else 2]
            limb([p[e], p[e] + q / np.linalg.norm(q) * l2], [t * .5, t * .3])


@T.model
def RavensTreeA():
    """tall and leaning, 40 high; the film gives it its tone"""
    m = F.Set("RavensTreeA")
    tree(m, 3, 40, .22, .52, 8)
    return m


@T.model
def RavensTreeB():
    """low and wide, 27 high"""
    m = F.Set("RavensTreeB")
    tree(m, 8, 27, -.12, .78, 8)
    return m


@T.model
def RavensGround():
    """the road: plates with studs and dark joints, to both sides they break away in steps; then blocks of rock in terraces, up to the walls. Its floor is y = 0"""
    m = F.Set("RavensGround", studs=2, grow=1.5)
    wide, long = 84, 112
    g = m.cubes(1, (-wide, -7, -long), (wide, 9, long))
    x, z = g.X[:, 0, :], g.Z[:, 0, :]

    def plates(w, d, seed):
        """a pattern of plates: which one a column belongs to (0 to 1), whether it is a joint, and its row"""
        row = np.floor((z + long) / d).astype(int)
        off = w * K.hash3(row, 3, 0, seed)
        return K.hash3(np.floor((x + off) / w).astype(int), row, 0, seed + 2), ((x + off) % w < 1) | ((z + long) % d < 1), row
    p, joint, row = plates(11, 9, 5)
    side = np.abs(x) + 5 * (K.hash3(0, row, 0, 9) - .5)
    road = side < 28
    high = np.where(side < 9, 0, -np.floor(2 * p) - (side > 19))
    key = np.where(p < .4, "Rock", np.where(p < .75, "RockL", "Mauve")).astype(object)
    high = np.where(joint & road, high - 1, high)
    key[joint & road] = "RockD"
    b = plates(16, 14, 11)[0]
    high = np.where(road, high, -4 + np.floor(3 * b + np.clip((np.abs(x) - 40) / 9, 0, 4)))
    key[~road] = np.where(b < .35, "RockD", np.where(b < .7, "Indigo", "Rock"))[~road]
    F.land(g, high.astype(float), key)
    r = np.random.default_rng(3)
    for _ in range(26):                                                  # rubble, none on the road
        a, b, k = math.floor(r.uniform(30, 66) * r.choice((-1, 1))), math.floor(r.uniform(-90, 100)), int(r.integers(1, 4))
        y = high[a + wide, b + long]
        g.put(str(r.choice(("Rock", "RockL", "Mauve"))), g.box((a - k, y, b - k), (a + k, y + k, b + k)))
        g.put("RockL", g.box((a - k, y, b), (a, y + k + 1, b + k)))
    return m


@T.model
def RavensSky():
    """the haze all round: a dome seen from inside, 230 wide, palest at its foot; the film gives it its colour and a plain skin"""
    m = T.Set("RavensSky", loose=True, grow=1.0, least=0)
    s = S.lathe([(230 * math.cos(math.radians(a)), 230 * math.sin(math.radians(a)) - 8) for a in (-9, 0, 8, 17, 28, 42, 60, 78)] + [(0, 222)], 32, 90)
    m.add(S.Solid(s.v, [q[::-1] for q in s.f if len(q) < 32], 90), "mist", part="GlowSky", keep=True)
    return m


@T.model
def RavensRooms():
    """windows, sills and cracks for the two blank walls at the foot of section 10's wall (AccretionWall), which stand right behind the raven; in that wall's own frame. GlowRoom =
    the rooms where there is still light"""
    m = F.Set("RavensRooms", grow=1.2)
    c = 1.25
    g = m.cubes(c, (-126.25, -117.5, -33.75), (-43.75, -92.5, -22.5))
    x, y, z = g.X, g.Y, g.Z
    r = np.random.default_rng(12)
    for x0, x1, front, n in ((-125, -80, -27.5, 5), (-80, -45, -25, 4)):
        pitch = (x1 - x0) / n
        wall = (x > x0) & (x < x1)
        g.put("RockL", wall & (y > -97.5) & (y < -95) & (z < front) & (z > front - 2.5))      # a ledge over them, a plinth with blocks under them
        g.put("RockD", wall & (y > -115) & (y < -112.5) & (z < front) & (z > front - 1.25 - 1.25 * (np.floor(x / 5).astype(int) % 2)))
        for i in range(n):
            mid = c * round((x0 + pitch * (i + .5)) / c)
            a, half, dead = np.abs(x - mid), 2.5, i == 2
            arch = (y > -110) & (y < -100) & ((y < -102.5) | (a < 1.25))
            g.put("Mauve", (a < half + 1.25) & (y > -111.25) & (y < -98.75) & (z < front) & (z > front - 2.5) & (((y < -101.25) | (a < half))))
            g.put("Dark", (a < half) & arch & (z < front) & (z > front - 1.25))
            g.cut((a < half) & arch & (z < front - 1.25))
            g.put("RockL", (a < half + 2.5) & (y > -112.5) & (y < -111.25 + 1.25) & (z < front) & (z > front - 3.75))      # the sill
            if not dead:
                g.put("Mauve", (((a < c / 2 + .01) & (y < -100)) | (np.abs(y + 105.6) < c / 2 + .01)) & (a < half) & arch & (z < front - 1.25) & (z > front - 2.5))
            if r.uniform() < .8 and not dead:
                g.put("GlowRoom", (a > c / 2) & (a < half) & (y > -110) & (y < -106.25) & (z < front - 1.25) & (z > front - 2.5) & (((x - mid) * r.choice((-1, 1)) > 0) | (i % 3 == 0)))
        for _ in range(3):                                               # cracks that climb from the plinth
            q, v = r.uniform(x0 + 4, x1 - 4), -112.5
            while v < -96.25:
                step = c * r.integers(1, 4)
                g.put("Hollow", (np.abs(x - q) < c * .6) & (y > v) & (y < v + step + c) & (z < front) & (z > front - c) & ~g.solid)
                q, v = q + c * r.choice((-1, 1)), v + step
    return m


VOID = ((172, 110, 230), (148, 94, 210), (126, 80, 190), (108, 70, 170), (94, 62, 154), (82, 56, 140))      # the sun from its rim to its middle
F.tone("Dark", (70, 58, 104))                                            # behind the glass, and in the cracks
F.tone("Hollow", (98, 84, 128))
for i, c in enumerate(VOID):
    F.tone("Void%d" % i, c)


@T.model
def RavensSun():
    """the black sun, a radius of 10: a bowl out of stairs of cubes, darker with every step toward its middle. Round it the ring that burns, and tongues of
    flame of every length that all lean one way, in two parts that the film lets breathe by turns"""
    m = F.Set("RavensSun", loose=True, grow=1.3)
    s = .3125
    g = m.cubes(s, (-11, -11, -8 * s), (11, 11, 3 * s), "Disc")
    q = np.hypot(np.floor(g.X / .625) + .5, np.floor(g.Y / .625) + .5) * .625
    wave = q + 1.5 * (K.noise(g.X / 2.4, g.Y / 2.4, .5, 4) - .5)
    for i, far in enumerate((99, 8.7, 7.1, 5.4, 3.7, 2)):
        g.put("Void%d" % i, (q < 10) & (wave < far))
        g.cut((wave < far) & (g.Z > (2 - i) * s))
    g.cut(g.Z < -6 * s)
    f = m.cubes(s, (-16, -16, -2 * s), (16, 16, 2 * s))
    q, a = np.hypot(f.X, f.Y), np.arctan2(f.Y, f.X) / math.tau + .5
    ring = (q > 9.6) & (q < 10.35) & (np.abs(f.Z) < 2 * s)
    r = np.random.default_rng(10)
    ends = np.cumsum(r.uniform(.6, 1.5, 38))
    ends /= ends[-1]
    for i in range(38):                                                  # each flame: wide where it leaves the ring, bent, a point at its end
        lo, hi = (ends[i - 1] if i else 0), ends[i]
        far = 1.6 + 4.6 * r.uniform() ** 1.6 * (hi - lo) * 38
        u = (q - 10) / min(far, 5.4)
        at = (a - (lo + hi) / 2 - .02 * np.clip(u, 0, 1) ** 1.6 + .5) % 1 - .5
        on = (u > 0) & (u < 1) & (np.abs(at) < .62 * (hi - lo) * np.clip(1 - u, 0, 1) ** .8) & (np.abs(f.Z) < s) & ~ring
        f.put("GlowFlame%s" % "AB"[i % 2], on)
        f.heat(on, 1 - .5 * np.clip(u, 0, 1))
    f.put("GlowRing", ring)
    f.heat(ring, 1)
    return m


def solid8(a, b, w, d):
    """a plain block from a to b, w wide and d deep at its two ends: 12 triangles"""
    a, b = np.array(a, float), np.array(b, float)
    y = (b - a) / np.linalg.norm(b - a)
    x = np.cross(y, (0, 0, 1.0))
    x /= np.linalg.norm(x)
    z = np.cross(x, y)
    return S.loft([[p + x * sx * w[i] / 2 + z * sz * d[i] / 2 for sx, sz in ((1, 1), (1, -1), (-1, -1), (-1, 1))] for i, p in enumerate((a, b))], 30)


@T.model
def RavensFeather():
    """a raven's feather, 3.1 long, the end of its quill at 0, its tip toward +y: a bent quill that grows thin, barbs that lie over each other like tiles, dark at
    the quill and violet at their ends; GlowEdge = the light on their edges"""
    m = T.Set("RavensFeather", grow=1.2, least=0)
    way = lambda t: S.bezier(((0, 0, 0), (-.08, .9, 0), (.1, 2, 0), (.62, 3.05, 0)), t)      # noqa: E731
    out = lambda s: s if S._volume(s) > 0 else S.Solid(s.v, [k[::-1] for k in s.f], s.soft)      # noqa: E731
    ts = np.linspace(0, .97, 9)
    m.add(S.tube([way(t) for t in ts], np.interp(ts, (0, .12, .97), (.045, .1, .02)), n=6, soft=50), "quill")
    for s in (-1, 1):
        for i in range(10):
            t = .27 + .073 * i
            p, d = way(t), way(min(t + .02, 1)) - way(t - .02)
            d /= np.linalg.norm(d)
            side = np.array((d[1], -d[0], 0)) * s
            L = (.5, .74, .9, .98, 1, .97, .9, .8, .66, .5)[i] * (.92 if s > 0 else 1.08)
            tip = d * math.cos(math.radians(42 - 2.4 * i)) + side * math.sin(math.radians(42 - 2.4 * i))
            z = .035 * (1 if i % 2 else -1)
            a, b = p + (0, 0, z), p + tip * L + (0, 0, z)
            m.add(out(solid8(a, a + (b - a) * .72, (.2, .38), (.1, .09))), "barb%d" % (i % 2), up=tuple(tip))
            m.add(out(solid8(a + (b - a) * .71, b, (.38, .1), (.09, .05))), "barbtip", up=tuple(tip))
            n = np.array((tip[1], -tip[0], 0)) * s                       # its lower, free edge
            m.add(out(solid8(a + (b - a) * .4 + n * .165, a + (b - a) * .74 + n * .2, (.03, .055), (.12, .12))), "glow", part="GlowEdge")
            m.add(out(solid8(a + (b - a) * .74 + n * .2, b + n * .05, (.055, .03), (.12, .08))), "glow", part="GlowEdge")
        for i in range(3):                                               # the down at its foot
            p = way(.17 + .04 * i)
            m.add(out(solid8(p, p + (s * (.3 + .06 * i), .16 + .05 * i, 0), (.12, .04), (.08, .04))), "down")
    m.add(out(solid8(way(.92), way(.92) + (.2, .42, 0), (.3, .06), (.09, .05))), "barbtip", up=(.4, 1, 0))
    return m


# the ravens: film_figures.py. The film knows their shoulders (.28, .16, -.05 and .34, .2, -.05) and the thief's neck (0, .1, -.62)
FF.into(T.MODELS, "RavensRaven", "RavensThief", "RavensEyes")


if __name__ == "__main__":
    T.run("Ravens")
