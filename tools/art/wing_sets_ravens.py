"""wing_sets_ravens (2026-12-23): the ruined cloister of Void Raven's film "The haunting" (docs/SET_FILMS.md section 6, src/client/Cine/SetsRavens.luau): dark
round-edged stones, dead trees, a black sun with a thin burning ring, and the ravens. A raven is a body and two wings whose shoulders are JOINT; it looks along -z.
    "<blender.exe>" -b --factory-startup -t 4 -P tools/art/wing_sets_ravens.py -- [only=RavensRaven,...] [views]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import setkit as T  # noqa: E402

S = T.S
T.paint("coal", (30, 24, 48), (62, 52, 92))
T.paint("sheen", (26, 20, 44), (92, 74, 140))
T.paint("beak", (70, 62, 96), (128, 116, 158))
T.paint("ruin", (52, 42, 76), (108, 94, 142))
T.paint("ruinB", (62, 52, 90), (122, 108, 156))
T.paint("flag", (150, 140, 182), (186, 176, 214))
T.paint("flagB", (136, 126, 168), (172, 162, 202))
T.paint("soil", (84, 74, 112), (112, 102, 142))
T.paint("void", (12, 8, 22), (34, 24, 56))
T.paint("white", (255, 255, 255), (255, 255, 255))
T.paint("mist", (255, 255, 255), (186, 178, 206))
JOINT = (.28, .16, -.05)                                                 # the shoulder of the flock's raven; the left one at -x
rng = np.random.default_rng(10)


def slab(pts, thick, rise=None):
    """a flat piece with hard edges: outline (x, z), `thick` high; rise(x, z) = how far a corner lies over y = 0"""
    p = np.array(pts, float)
    n, f = len(p), [list(t) for t in S._fill(p)]
    y = np.array([rise(x, z) if rise else 0 for x, z in p])
    v = np.vstack([np.column_stack([p[:, 0], y + thick / 2, p[:, 1]]), np.column_stack([p[:, 0], y - thick / 2, p[:, 1]])])
    f += [[i + n for i in reversed(t)] for t in f]
    f += [[i, i + n, (i + 1) % n + n, (i + 1) % n] for i in range(n)]
    s = S.Solid(v, f, 30)
    up = np.cross(v[f[0][1]] - v[f[0][0]], v[f[0][2]] - v[f[0][0]])[1] > 0
    side = [q[::-1] for q in f] if not up else f
    a = v[side[2 * (n - 2)]]                                             # the walls must look outwards too
    c = np.cross(a[1] - a[0], a[2] - a[0])
    e = p[1] - p[0]
    out = np.array((e[1], -e[0])) * (1 if S._area(p) > 0 else -1)
    if c[0] * out[0] + c[2] * out[1] < 0:
        side = side[:2 * (n - 2)] + [q[::-1] for q in side[2 * (n - 2):]]
    s.f = side
    return s


# the right wing, spread: its shoulder at 0, five fingers at its end
WING = [(-.1, -.42), (.9, -.78), (1.75, -.66), (2.95, -.28), (2.4, -.12), (2.86, .42), (2.15, .3), (2.38, .92), (1.62, .6), (1.6, 1.14), (.98, .72), (.72, 1.06), (.3, .74), (-.1, .6)]


def bird(m, n, eye, fine):
    """the body of a raven, -z ahead, about 3.6 long"""
    j = np.array(JOINT)
    rings = [(.13, .15, .10, -1.40), (.33, .34, .15, -1.16), (.37, .36, .14, -.84), (.40, .38, .04, -.46), (.47, .42, -.02, .02), (.40, .34, .0, .52), (.22, .17, .06, .96)]
    if not fine:
        rings = [rings[i] for i in (0, 1, 2, 4, 5, 6)]
    ring = [[(rx * math.sin(a), y + ry * math.cos(a), z) for a in (math.tau * i / n for i in range(n))] for rx, ry, y, z in rings]
    m.add(S.loft(ring, 62), "sheen")
    up, low = .11, .09
    m.add(S.loft([[(.15, .10 + up, -1.32), (.15, .10 - low, -1.32), (-.15, .10 - low, -1.32), (-.15, .10 + up, -1.32)], [(.09, .13, -1.78), (.09, .02, -1.78), (-.09, .02, -1.78), (-.09, .13, -1.78)],
                  [(.015, -.03, -2.08), (.015, -.07, -2.08), (-.015, -.07, -2.08), (-.015, -.03, -2.08)]], 40), "beak", keep=True)
    m.add(slab([(-.16, .7), (.16, .7), (.5, 1.75), (.27, 1.72), (.16, 2.02), (-.16, 2.02), (-.27, 1.72), (-.5, 1.75)], .1, lambda x, z: .06 - .08 * abs(x)), "coal", keep=True)
    for s in (-1, 1):
        m.add(S.ball(eye, 6, 3), "glow", at=(s * .30, .23, -1.19), rot=(0, s * 24, 0), part="GlowEye")
        w = [(x * s, z) for x, z in WING]
        m.add(slab(w, .09, lambda x, z: .16 * math.sin(min(abs(x), 1.9) * 1.1) - .1 * max(abs(x) - 1.2, 0)), "coal", at=(j[0] * s, j[1], j[2]), keep=True, part="WingR" if s > 0 else "WingL")


@T.model
def RavensRaven():
    """one of the flock: 3.6 long, 6.4 from tip to tip"""
    m = T.Set("RavensRaven", loose=True, grow=1.0, least=0)
    bird(m, 7, (.10, .19, .17), False)
    return m


@T.model
def RavensThief():
    """the one with the tuft, for close by: its head turns by itself about NECK = (0, .1, -.62), its wings have two rows of feathers"""
    m = T.Set("RavensThief", loose=True, grow=1.15, least=240)
    n = 10
    rings = [(.30, .30, .10, -.74), (.40, .40, .03, -.42), (.50, .47, -.04, .04), (.43, .38, -.01, .52), (.24, .19, .06, .98)]
    m.add(S.loft([[(rx * math.sin(a), y + ry * math.cos(a), z) for a in (math.tau * i / n for i in range(n))] for rx, ry, y, z in rings], 62), "sheen")
    for i, (x, y, z, k) in enumerate(((0, -.30, -.52, 1), (-.2, -.26, -.42, .85), (.2, -.26, -.42, .85), (0, -.40, -.22, .9))):   # the ruffled breast
        m.add(S.plate([(-.17, .22), (.17, .22), (.12, -.16), (0, -.34), (-.12, -.16)], .12, .05, 1), "coal", at=(x, y, z), rot=(38, 0, x * 60), k=k, keep=True)
    for i, a in enumerate((-20, -10, 0, 10, 20)):                        # the tail, a fan
        m.add(S.plate([(-.15, 0), (.15, 0), (.19, 1.0), (.1, 1.26), (-.1, 1.26), (-.19, 1.0)], .09, .04, 1), "coal", at=(0, .05 - .018 * abs(a) / 10, .72), rot=(90, a * .9, 0), keep=True)
    m.add(S.ball((.98, .9, 1.0), 12, 7, 2.4), "sheen", at=(0, .26, -1.0), part="Head", keep=True)
    m.add(S.loft([[(.23, .36, -1.36), (.23, .08, -1.36), (-.23, .08, -1.36), (-.23, .36, -1.36)], [(.15, .33, -1.86), (.15, .08, -1.86), (-.15, .08, -1.86), (-.15, .33, -1.86)],
                  [(.04, .10, -2.24), (.04, .02, -2.24), (-.04, .02, -2.24), (-.04, .10, -2.24)]], 40), "beak", part="Head", keep=True)
    m.add(S.rbox((.4, .06, .62), .02), "void", at=(0, .17, -1.66), part="Head", keep=True)
    for x, a, k in ((-.13, 16, .85), (0, 0, 1.1), (.13, -16, .85)):      # the tuft
        m.add(S.plate([(-.09, 0), (.09, 0), (.11, .34), (0, .66), (-.11, .34)], .09, .035, 1), "coal", at=(x, .62, -.92), rot=(28, 0, a), k=k, part="Head", keep=True)
    for s in (-1, 1):
        m.add(S.ball((.16, .36, .34), 9, 5), "glow", at=(s * .43, .36, -1.2), rot=(0, s * 26, 0), part="GlowEye")
        m.add(S.ball((.08, .2, .17), 7, 4), "void", at=(s * .493, .365, -1.265), rot=(0, s * 30, 0), part="Head", keep=True)
        m.add(S.ball((.05, .07, .07), 5, 3), "white", at=(s * .52, .42, -1.31), rot=(0, s * 30, 0), part="Head", keep=True)
        for k, (row, paint, y, thick) in enumerate(((WING, "coal", 0, .1), ([(.0, -.44), (.95, -.8), (1.9, -.66), (2.2, -.2), (1.7, .05), (1.72, .36), (1.2, .2), (1.1, .52), (.62, .26), (0, .34)], "sheen", .085, .1))):
            m.add(slab([(x * s, z) for x, z in row], thick, lambda x, z: .16 * math.sin(min(abs(x), 1.9) * 1.1) - .1 * max(abs(x) - 1.2, 0)), paint, at=(.34 * s, .2 + y, -.05), k=1.06, keep=True, part="WingR" if s > 0 else "WingL")
        m.add(S.tube([(s * .2, -.38, .1), (s * .22, -.62, .12), (s * .22, -.84, .04)], .055, 5), "beak", part="Legs", keep=True)
        for a in (-26, 0, 26):
            m.add(S.tube([(s * .22, -.84, .06), (s * .22 + .3 * math.sin(math.radians(a)), -.87, -.3 * math.cos(math.radians(a)))], (.055, .03), 4), "beak", part="Legs", keep=True)
    return m


@T.model
def RavensEyes():
    """a pair of eyes in the dark, looking along -z; the film opens them by their height"""
    m = T.Set("RavensEyes", loose=True, grow=1.0, least=0)
    for s in (-1, 1):
        rim, hole = [], []
        for i in range(18):
            a = math.tau * i / 18
            x, y = math.cos(a), math.sin(a)
            rim.append((.62 * x * s, .40 * y * (1 - .35 * x * x) + .13 * x))
            hole.append((.02 * s + .13 * x * s, .21 * y + .01))
        v = [(x + .92 * s, y, z) for z in (-.05, .05) for ring in (rim, hole) for x, y in ring]
        f = []
        for i in range(18):
            j = (i + 1) % 18
            f += [[i, 18 + i, 18 + j, j], [36 + i, 36 + j, 54 + j, 54 + i]]
        sol = S.Solid(v, f if s < 0 else [q[::-1] for q in f], 20)
        m.add(sol, "glow", keep=True, part="GlowEyes")
    return m


def stone(m, x, y, z, w, h, d, paint=None, rot=(0, 0, 0), r=.28, part=""):
    m.add(S.rbox((w, h, d), min(r, h * .45, d * .45)), paint or ("ruin" if rng.random() < .55 else "ruinB"), at=(x, y + h / 2, z), rot=rot, part=part)


ARCH_W, ARCH_N = 11.0, 6                                                 # one bay of the cloister, how many
SPRING, APEX, TOP = 8.6, 14.8, 17.6                                       # where its arches begin, end, and the height of the wall


def arc(t, more=0.0, side=1):
    """the pointed arch from its foot (0) to its head (1), `more` farther out"""
    a = ARCH_W / 2 - 1.25
    p = S.bezier(((a, SPRING), (a, SPRING + 4.6), (0, APEX)), t)
    q = S.bezier(((a, SPRING), (a, SPRING + 4.6), (0, APEX)), min(t + .02, 1)) - S.bezier(((a, SPRING), (a, SPRING + 4.6), (0, APEX)), max(t - .02, 0))
    n = np.array((q[1], -q[0])) / np.linalg.norm(q)
    p = p + n * more
    return p[0] * side, p[1]


@T.model
def RavensArcade():
    """the cloister: six bays, x from -33 to 33, the wall's flat head at y = 17.6; its fourth bay carries a gable with a round window, the fifth is only half an arch
    of it, a bare rib that ends in the air behind its keystone (its upper side at 16.5, 16.2), of the sixth a stump is left"""
    m = T.Set("RavensArcade", grow=1.25, least=1800)
    x0 = -ARCH_W * ARCH_N / 2
    for i in range(ARCH_N + 1):
        x = x0 + i * ARCH_W
        high = (1, 1, 1, 1, 1, .62, .3)[i]
        stone(m, x, 0, 0, 3.4, 1.2, 3.4)
        n = 3 if high == 1 else 2 if high > .5 else 1
        for k in range(n):
            stone(m, x + rng.uniform(-.06, .06), 1.2 + k * 2.1, 0, 2.3, 2.06, 2.3, rot=(0, rng.uniform(-3, 3) + (9 if high < 1 and k == n - 1 else 0), 4 if high < 1 and k == n - 1 else 0))
        if high == 1:
            stone(m, x, 7.5, 0, 3.0, 1.1, 3.0)
    for i in range(5):
        cx = x0 + (i + .5) * ARCH_W
        half = i == 4
        for side in (-1, 1):
            cuts = np.linspace(0, .97, 5)
            for k in range(4):
                if half and side > 0 and k < 3:
                    continue
                a, b = cuts[k] + .008, cuts[k + 1] - .008
                pts = [arc(a, 0, side), arc((a + b) / 2, 0, side), arc(b, 0, side), arc(b, 1.35, side), arc((a + b) / 2, 1.35, side), arc(a, 1.35, side)]
                m.add(S.plate(pts, 2.7, .2, 1), "ruinB" if k % 2 else "ruin", at=(cx, 0, 0))
            a = ARCH_W / 2 - .1                                          # the wall between the arch and the wall's head
            if half and side > 0:
                continue
            if half:
                pts = [(-a, SPRING), (-a, TOP - 1.5), (-3.5, TOP - 1.5), (-3.2, TOP - 2.6), (-2.5, TOP - 2.9)] + [arc(t, 1.2, -1) for t in (.6, .4, .2)]
            else:
                pts = [(side * a, SPRING), (side * a, TOP - 1.5), (0, TOP - 1.5)] + [arc(t, 1.2, side) for t in (1, .8, .6, .4, .2)]
            m.add(S.plate(pts, 1.9, .1, 1), "ruin", at=(cx, 0, 0))
        m.add(S.plate([(-.75, APEX - .5), (.75, APEX - .5), (1.05, APEX + 1.6), (-1.05, APEX + 1.6)], 3.1, .22, 1), "ruinB", at=(cx, 0, 0))   # the keystone
        for k in range(4):                                               # the stones of the wall's head
            if half and k > 0:
                break
            stone(m, cx + (k - 1.5) * ARCH_W / 4, TOP - 1.5, 0, ARCH_W / 4 - .1, 1.5, 2.9)
    cx, w = x0 + 3.5 * ARCH_W, 5.2                                       # the gable: a round window in a pointed wall
    ring = [(3.0 * math.sin(math.tau * i / 20), 5.1 + 3.0 * math.cos(math.tau * i / 20)) for i in range(20)]
    for side in (-1, 1):
        edge = [(0, 10.9), (side * 1.9, 9.7), (side * 3.5, 7.6), (side * 4.6, 5.0), (side * w, 2.0), (side * w, 0), (0, 0)]
        half = [q for q in ring if q[0] * side > .01]
        half.sort(key=lambda q: q[1])
        m.add(S.plate(edge + [(0, 2.12)] + half + [(0, 8.08)], 2.1, .12, 1), "ruin", at=(cx, TOP, 0))
    for i in range(10):
        a = math.tau * (i + .5) / 10
        m.add(S.rbox((1.86, .95, 2.7), .2), "ruinB" if i % 2 else "ruin", at=(cx + 3.25 * math.sin(a), TOP + 5.1 + 3.25 * math.cos(a), 0), rot=(0, 0, -math.degrees(a)))
    for x, y, z, w, h, d, a in ((20.5, 0, -4.2, 3.4, 1.5, 2.6, 24), (24.2, 0, -2.6, 2.2, 1.1, 2.0, -18), (28.6, 0, -4.6, 2.8, 1.3, 2.4, 40), (19.2, 0, 3.8, 3.0, 1.6, 2.6, 8), (30.5, 0, 3.4, 2.4, 1.2, 2.2, -30)):
        stone(m, x, y, z, w, h, d, rot=(0, a, 4))                        # what has fallen
    return m


@T.model
def RavensPillar():
    """a pillar that stands alone, 15.5 high; it also lies on its side"""
    m = T.Set("RavensPillar", grow=1.6, least=900)
    stone(m, 0, 0, 0, 5.0, 1.5, 5.0, "ruin", r=.35)
    for k in range(4):
        m.add(S.prism(3.7 - .12 * k, 3.0, 3.7 - .12 * k, .9, .16), "ruinB" if k % 2 else "ruin", at=(.05 * (-1) ** k, 3.0 + 3.04 * k, 0), rot=(0, (4, -5, 3, -4)[k], 0))
    stone(m, 0, 13.6, 0, 4.6, 1.3, 4.6, "ruinB", r=.35)
    return m


def tree(m, seed, height, lean, spread, n):
    """a dead tree: a trunk that winds, boughs that wind too, twigs"""
    r = np.random.default_rng(seed)
    trunk = [np.array((lean * (k / 6) ** 1.6 * height * .5 + .035 * height * math.sin(k * 1.7 + seed), height * k / 6, .03 * height * math.cos(k * 2.1 + seed))) for k in range(7)]
    thick = [height * q for q in (.062, .045, .038, .032, .025, .016, .005)]
    m.add(S.tube(trunk, thick, 7, power=3), "tint", part="Tint")
    for a in range(5):                                                   # its roots
        w = math.tau * a / 5 + r.uniform(-.3, .3)
        m.add(S.tube([(math.cos(w) * height * .03, height * .05, math.sin(w) * height * .03), (math.cos(w) * height * .085, height * .012, math.sin(w) * height * .085), (math.cos(w) * height * .13, -height * .02, math.sin(w) * height * .13)],
                     [height * .028, height * .02, height * .008], 5), "tint", part="Tint")
    for b in range(n):
        u = .34 + .58 * b / max(n - 1, 1)
        k = u * 6
        i = min(int(k), 5)
        at = trunk[i] + (trunk[i + 1] - trunk[i]) * (k - i)
        w = b * 2.4 + r.uniform(-.4, .4)
        long = height * spread * (1.15 - u) * r.uniform(.8, 1.15)
        d = np.array((math.cos(w), 0, math.sin(w) * .55))
        d /= np.linalg.norm(d)
        p = [at, at + d * long * .34 + (0, long * .06, 0), at + d * long * .66 + (0, long * (.20 + .1 * r.random()), 0), at + d * long + (0, long * (.46 + .2 * r.random()), 0)]
        t = height * (.026 * (1.15 - u) + .004)
        m.add(S.tube(p, [t, t * .78, t * .5, t * .14], 5, power=3), "tint", part="Tint")
        for e, side in ((1, 1), (2, -1), (2, 1)):                         # its twigs
            q = p[e]
            g = d * .5 + np.array((0, .8, 0)) + np.array((-d[2], 0, d[0])) * side * .7
            g /= np.linalg.norm(g)
            l2 = long * (.34, .26, .22)[e - 1 if side > 0 else 2]
            m.add(S.tube([q, q + g * l2 * .5 + d * l2 * .12, q + g * l2], [t * .42, t * .28, t * .08], 4), "tint", part="Tint")


@T.model
def RavensTreeA():
    """tall and leaning, 40 high"""
    m = T.Set("RavensTreeA", grow=1.2, least=0)
    tree(m, 3, 40, .22, .52, 8)
    return m


@T.model
def RavensTreeB():
    """low and wide, 27 high"""
    m = T.Set("RavensTreeB", grow=1.2, least=0)
    tree(m, 8, 27, -.12, .78, 8)
    return m


@T.model
def RavensBough():
    """a bough that comes into the picture from the right: x from 9 to -5, its upper side at y = 0 round x = 0"""
    m = T.Set("RavensBough", grow=1.4, least=500)
    p = [(9.5, -1.0, .8), (6.0, -.7, .1), (2.6, -.38, -.1), (0, -.22, 0), (-2.4, .05, .15), (-5.2, .75, .1)]
    m.add(S.tube(p, [.62, .5, .36, .24, .16, .04], 7, power=3), "coal")
    for a, b, c, t in (((4.6, -.5, 0), (4.0, 1.3, -.5), (4.3, 3.0, -.8), .2), ((1.7, -.3, 0), (1.3, -1.3, .3), (.5, -2.3, .5), .13), ((-1.6, 0, .1), (-2.0, .9, -.2), (-2.9, 1.7, -.3), .1),
                       ((6.6, -.7, 0), (6.0, -2.0, .4), (6.3, -3.2, .7), .22), ((4.15, .9, -.4), (3.2, 1.5, -.3), (2.7, 2.4, -.2), .1), ((-3.4, .3, .15), (-4.0, -.3, .3), (-4.9, -.6, .5), .07)):
        m.add(S.tube([a, b, c], [t, t * .7, t * .15], 5, power=3), "coal", keep=True)
    return m


@T.model
def RavensGround():
    """the court: flagstones with dark gaps round the middle, soil that falls away towards its edge at 118; its floor is y = 0"""
    m = T.Set("RavensGround", grow=1.25, least=1800)
    y = -38.0
    for row in range(11):
        d = rng.uniform(6.2, 7.9)
        x = -46 + rng.uniform(-3, 3)
        while x < 46:
            w = rng.uniform(6.5, 11.5)
            cx, cz = x + w / 2, y + d / 2
            far = math.hypot(cx, cz)
            if far < 40 + rng.uniform(-6, 4):
                sink = rng.uniform(0, .10) + max(0, far - 26) * .012
                m.add(S.rbox((w - .42, 1.4, d - .42), .24), "flag" if rng.random() < .6 else "flagB", at=(cx, -.7 - sink, cz), rot=(rng.uniform(-.5, .5) * (far > 12), 0, rng.uniform(-.5, .5) * (far > 12)))
            x += w
        y += d
    m.add(S.lathe([(118, -7), (104, -2.4), (72, -.95), (0, -.8)][::1], 40, 60), "soil")
    for i in range(22):                                                  # loose stones on the soil
        a, r0 = rng.uniform(0, math.tau), rng.uniform(44, 92)
        k = rng.uniform(1.4, 4.2)
        m.add(S.rbox((k * 1.5, k * .8, k), k * .2), "ruinB", at=(r0 * math.cos(a), -1 + .1 * k, r0 * math.sin(a)), rot=(rng.uniform(-8, 8), rng.uniform(0, 180), rng.uniform(-8, 8)))
    return m


@T.model
def RavensSky():
    """the mist all round: a dome seen from inside, 230 wide, palest at its foot; the film gives it its colour and a plain skin"""
    m = T.Set("RavensSky", loose=True, grow=1.0, least=0)
    s = S.lathe([(230 * math.cos(math.radians(a)), 230 * math.sin(math.radians(a)) - 8) for a in (-9, 0, 8, 17, 28, 42, 60, 78)] + [(0, 222)], 32, 90)
    m.add(S.Solid(s.v, [q[::-1] for q in s.f if len(q) < 32], 90), "mist", part="GlowSky", keep=True)
    return m


@T.model
def RavensSun():
    """the black sun: a disc with a radius of 10 and, as a part of its own, the thin ring that burns round it; both look along +z and -z"""
    m = T.Set("RavensSun", loose=True, grow=1.0, least=0)
    n = 48
    m.add(S.lathe([(0, -.25), (9.9, -.25), (9.9, .25), (0, .25)], n), "void", rot=(90, 0, 0), part="Disc", keep=True)
    r = np.random.default_rng(4)
    n = 144
    wave = sum(a * np.sin(np.arange(n) * math.tau / n * k + p) for k, a, p in ((7, .10, .4), (13, .09, 2.1), (29, .08, 1.0), (41, .07, 3.0)))
    v = []
    for z in (-.32, .32):
        for ring in (np.full(n, 9.75), 10.28 + np.maximum(wave, -.1) + .10 * r.random(n)):
            v += [(q * math.sin(math.tau * i / n), q * math.cos(math.tau * i / n), z) for i, q in enumerate(ring)]
    f = []
    for i in range(n):
        j = (i + 1) % n
        f += [[i, j, n + j, n + i][::-1], [2 * n + i, 2 * n + j, 3 * n + j, 3 * n + i]]
    s = S.Solid(v, f, 20)
    a = np.cross(s.v[f[0][1]] - s.v[f[0][0]], s.v[f[0][2]] - s.v[f[0][0]])
    if a[2] > 0:                                                         # the first face lies at -z and must look there
        s.f = [q[::-1] for q in f]
    m.add(s, "glow", part="GlowRing", keep=True)
    return m


if __name__ == "__main__":
    T.run("Ravens")
