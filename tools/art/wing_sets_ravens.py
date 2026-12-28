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
def RavensSun():
    """the black sun: a disc with a radius of 10 out of stairs of cubes and, as a part of its own, the ring that burns round it, tongues of flame on it"""
    m = F.Set("RavensSun", loose=True)
    s = .3125
    g = m.cubes(s, (-12, -12, -2 * s), (12, 12, 2 * s))
    q, a = np.hypot(g.X, g.Y), np.arctan2(g.Y, g.X) / math.tau + .5
    tongue = K.hash3(np.floor(a * 96).astype(int), 0, 0, 4)
    g.put("TintDisc", (np.hypot(np.floor(g.X / .625) + .5, np.floor(g.Y / .625) + .5) * .625 < 10) & (np.abs(g.Z) < s))
    g.put("GlowRing", (q > 9.7) & (q < 10.5 + 1.3 * np.clip(tongue - .55, 0, 1)))
    return m


# the ravens: film_figures.py. The film knows their shoulders (.28, .16, -.05 and .34, .2, -.05) and the thief's neck (0, .1, -.62)
FF.into(T.MODELS, "RavensRaven", "RavensThief", "RavensEyes")


if __name__ == "__main__":
    T.run("Ravens")
