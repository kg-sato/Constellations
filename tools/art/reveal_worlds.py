"""reveal_worlds: the set pieces of the nine rarest pet reveals (docs/FILM_PLAN.md, 2026-12-21; the films are
src/client/Pets/RevealWorlds/<Rarity>.luau). Headless Blender.

  "<blender.exe>" -b --factory-startup -P tools/art/reveal_worlds.py -- [World ...] [sheet]      (no names = all)

Worlds: Stage (the island every film stands on, its breaking plates, rocks, far peaks and isles: reveal_garden.py), Sacred, Divine, Celestial, Eternal,
Cosmic, Supreme, Secret, Ascended, Primordial. Each writes assets/models/RevealWorlds/<World>.glb + .json; "sheet" also renders
qa/reveal_worlds/<World>.png. tools/reveal_worlds_install.py uploads them and builds ReplicatedStorage.Assets.RevealWorlds.
Written in Roblox space (tools/art/worldkit.py): X right, Y up, Z toward the camera."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from mathutils.kdtree import KDTree  # noqa: E402

import reveal_garden as G  # noqa: E402
import studlib as S  # noqa: E402
import worldkit as K  # noqa: E402
from worldkit import Grid, Mesh, crystal, noise2, piece  # noqa: E402

QA = os.path.join(K.ROOT, "qa", "reveal_worlds")
REG = {}


def world(fn):
    REG[fn.__name__] = fn
    return fn


def ramp(*c):
    return [S.clampc(x, hi=255) for x in c]


def tongues(g, n, r0, tips, lean, wide, keys, z=None):
    """n licking flames round a circle of radius r0 (plane X, Y): each an S-shaped horn leaning `lean` radians back, tips =
    their heights in turn, wide = its foot as a share of its slot; keys = colours from the outside in"""
    zz = g.s if z is None else z
    for i in range(n):
        a, h = math.tau * i / n, tips[i % len(tips)]
        w = math.pi / n * wide
        for j, key in enumerate(keys):
            k, hh = 1 - 0.27 * j, h * (1 - 0.30 * j)
            left, right = [], []
            for t in (0, 0.25, 0.5, 0.75, 1):
                c = a - lean * t ** 1.6 + 0.10 * lean * math.sin(t * math.pi * 2)
                half = w * k * (1 - t) ** 0.8
                r = r0 - 6 + (hh + 6) * t
                left.append((r * math.cos(c + half), r * math.sin(c + half)))
                right.append((r * math.cos(c - half), r * math.sin(c - half)))
            g.add(g.poly(left + right[::-1], 2, -zz, zz), key)


STONE = {"a": (176, 180, 200), "b": (156, 160, 184), "c": (196, 200, 214), "d": (120, 124, 150), "e": (98, 100, 128)}


@world
def Stage():
    """the island every film stands on, its breaking plates, rocks, far peaks and isles"""
    G.Stage()


# ------------------------------------------------------------------------------------------------ Sacred: bells, white wings

def feather(g, L, W, s, notches=()):
    """a feather hanging down from its root at the origin, face toward +Z: a slim gold quill, a warm lit rib beside it, a vane
    that swells below the middle and ends in a soft point, barbs drawn as slanting steps, and splits where barbs have parted"""
    y = -g.Y
    u = np.clip(y / L, 0, 1)
    bend = 0.05 * L * u ** 2
    x = g.X - bend * 0.35
    half = W / 2 * np.clip(u / 0.10, 0, 1) ** 0.7 * (0.80 + 0.20 * np.sin(np.clip((u - 0.1) / 0.75, 0, 1) * math.pi)) * np.clip((1.0 - u) / 0.20, 0, 1) ** 0.55
    side = np.where(x > 0, 0.86, 1.0)                                              # one vane narrower, as on a real one
    ix, iy = np.floor(np.abs(x) / s), np.floor(y / s)
    saw = (iy - 2 * ix) % 12                                                       # barbs slant down and outward, two rows a column
    vane = (y > 0.05 * L) & (y < L) & (np.abs(x) < half * side)
    for at, sx, depth in notches:                                                  # a split runs up from the edge toward the quill
        vane = vane & ~((np.sign(x) == sx) & (np.abs(x) > W / 2 * (1 - depth)) & (np.abs(y - at * L - (np.abs(x) - W / 2) * 0.9) < s * 0.75))
    cup = np.abs(g.Z + (x / (W / 2)) ** 2 * s * 1.1) < s * 0.55                    # edges lean back, so the face catches light
    g.add(vane & cup, "w")
    g.paint(vane & (saw < 3), "v")
    g.paint(vane & (u > 0.80), "k")
    g.add((y > -0.04 * L) & (y < 0.90 * L) & (np.abs(x) < s * 0.5) & (g.Z > 0) & (g.Z < s * 1.4), "quill")
    return g


@world
def Sacred():
    pal = {"w": ramp((206, 212, 236), (232, 236, 250), (250, 250, 255), (255, 255, 255)), "v": ramp((190, 200, 230), (216, 223, 244), (234, 239, 252), (244, 248, 255)),
           "k": ramp((232, 206, 150), (246, 224, 176), (255, 240, 204), (255, 249, 230)), "l": ramp((222, 214, 214), (244, 238, 232), (255, 252, 246), (255, 255, 255)),
           "quill": ramp((214, 180, 128), (236, 206, 156), (255, 236, 196), (255, 248, 226))}
    # (2026-12-29: of cubes, each was a plain board, and the closing wings a ring of planks: feather() above, kept for the other worlds)
    piece("Sacred", "FeatherLong", G.C.rbx(G.plume(200, 46, 26), .84, (0, -.6, .8)), pivot=(0, 0, 0))
    piece("Sacred", "FeatherShort", G.C.rbx(G.plume(104, 46, 15), .84, (0, -.6, .8)), pivot=(0, 0, 0))

    # the bell, 96 studs tall, hung from its crown: two relief bands, a sunburst of little wings between them
    # paler than gold looks: it is only ever seen in the dark, where the engine pulls every gold toward red
    B = {"g": (250, 206, 104), "b": (230, 180, 88), "l": (255, 236, 160), "i": (186, 146, 88)}
    s = 4
    g = Grid(s, (-66, -104, -66), (66, 24, 66), B)
    y = -g.Y
    u = np.clip(y / 96, 0, 1)
    prof = 24 + 12 * u ** 0.6 + 18 * np.clip((u - 0.62) / 0.38, 0, 1) ** 2.2 - 16 * np.clip(1 - u / 0.10, 0, 1) ** 2
    prof = np.where(u > 0.955, prof + 4, prof)
    r, th = np.hypot(g.X, g.Z), np.arctan2(g.Z, g.X)
    body = (r < prof) & (y > 0) & (y < 96)
    g.add(body, "g")
    g.cut((r < prof - 7) & (y > 9) & (y <= 99))
    g.paint((r < prof - 4) & (y > 6), "i")
    for a, b, key in ((0.13, 0.17, "l"), (0.21, 0.24, "b"), (0.60, 0.64, "l"), (0.80, 0.84, "b"), (0.955, 1.0, "l")):
        band = (u > a) & (u < b) & (y > 0) & (y < 96) & (r < prof + s) & (r > prof - s)
        g.add(band, key)
    k = th * 8 / math.tau
    f = np.abs(k - np.round(k)) * 2                                          # 0 at a wing pair's middle, 1 between two
    wing = np.abs((u - 0.42) - (0.10 * f ** 0.7 - 0.05)) < 0.045 * (1 - f) + 0.012
    g.add(wing & (r < prof + s) & (r > prof - s) & (f < 0.86), "l")
    g.add((np.hypot(np.hypot(g.X, g.Z * 0) - 0, 0) < 5) & (np.abs(g.Z) < 5) & (g.Y > 0) & (g.Y < 14), "b")
    ring = np.abs(np.hypot(g.X, g.Y - 12) - 9) < 3
    g.add(ring & (np.abs(g.Z) < 4), "l")
    piece("Sacred", "Bell", g, pivot=(0, 18, 0))
    g = Grid(3, (-12, -112, -12), (12, 0, 12), B)
    g.add((np.hypot(g.X, g.Z) < 3) & (g.Y < -8), "b").add(g.ell((0, -94, 0), (10, 12, 10)), "g").add(g.ell((0, -106, 0), (5, 6, 5)), "b")
    piece("Sacred", "Clapper", g, pivot=(0, -8, 0))

    # the stone tracery of a rose window, 260 studs across; the glass is a picture behind it
    P = {"s": ramp((116, 96, 74), (170, 148, 116), (224, 204, 166), (250, 236, 206)), "g": (255, 206, 84)}
    g = Grid(5, (-140, -140, -15), (140, 140, 15), P)
    r, th = np.hypot(g.X, g.Y), np.arctan2(g.Y, g.X)
    d = np.abs(np.abs(g.Z)) < 7.5
    g.add((r < 135) & (r > 117) & (np.abs(g.Z) < 12.5), "s")
    g.add((r < 131) & (r > 124) & (np.abs(g.Z) < 15), "g")
    g.add((np.abs(r - 78) < 4) & d, "s").add((np.abs(r - 34) < 4) & d, "s").add((np.abs(r - 13) < 4) & d, "g")
    for n, a, b, off in ((12, 34, 120, 0.0), (12, 13, 34, 0.5)):
        k = th * n / math.tau + off
        g.add((np.abs(k - np.round(k)) * math.tau / n * r < 3.4) & (r > a) & (r < b) & d, "s")
    k = th * 12 / math.tau + 0.5
    lobe = np.hypot((k - np.round(k)) * math.tau / 12 * 98, r - 98)                   # twelve round lights between the spokes
    g.add((np.abs(lobe - 17) < 3.2) & d, "s")
    piece("Sacred", "Rose", g)


# ------------------------------------------------------------------------------------------------ Divine: the sun's chariot

def horse(G, F):
    """one of the sun's four horses, 86 studs to the ears, galloping toward the camera (+Z): the body, its fire (mane, tail) and
    two legs that swing from the shoulder (0, 36, 17) and the hip (0, 38, -21), 7 studs out"""
    s = 2.5
    H = {"g": (255, 206, 110), "b": (226, 146, 52), "l": (255, 238, 178), "k": (96, 44, 20), "e": (255, 250, 220)}
    g = Grid(s, (-16, 20, -40), (16, 92, 64), H)
    g.add(g.cap((0, 43, -20), (0, 42, -2), 12.5, 10), "g").add(g.cap((0, 42, -2), (0, 43, 14), 10, 13), "g").add(g.ell((0, 45, -23), (12, 13, 11)), "g")
    g.add(g.cap((0, 48, 17), (0, 66, 30), 11, 8.2, (0.72, 1, 1)), "g").add(g.cap((0, 66, 30), (0, 77, 37), 8.2, 6.8, (0.72, 1, 1)), "g")   # arched neck
    g.add(g.cap((0, 77, 37), (0, 63, 56), 6.6, 3.6, (0.78, 1, 1)), "g").add(g.ell((0, 69, 43), (4.6, 7, 6)), "g")                    # head and jaw
    g.add(g.ell((0, 61, 57), (3.4, 3.6, 4)), "l")
    for sx in (-1, 1):
        g.add(g.cap((sx * 3.2, 81, 34), (sx * 4.2, 91, 34), 2.6, 1.2), "g")
        g.add(g.box((sx * 4.6 - 1.6, 73.5, 41), (sx * 4.6 + 1.6, 78, 45)), "k")
    g.paint((g.Y < 38) & (g.Z < 34), "b")
    g.paint((np.abs(g.X) < 2.6) & (g.Y > 62) & (g.Z > 42), "l")
    g.paint((np.abs(g.Z - 11 - (g.Y - 42) * 0.35) < 2.6) & (g.Y < 60), "k")                       # breast strap
    g.paint((np.abs(g.Z + 5) < 2.6) & (g.Y < 60), "k")                                             # girth
    piece("Divine", "Horse", g, pivot=(0, 40, 0))
    g = Grid(s, (-8, 18, -98), (8, 108, 38), F, flat=True)
    for i in range(8):                                                                             # mane: flames blown back
        t = i / 7
        y, z = 56 + 30 * t, 14 + 19 * t
        L = 22 + 8 * math.sin(i * 1.9)
        for w, k in ((5.6, "r"), (4.2, "o"), (2.6, "y")):
            g.add(g.cap((0, y, z), (0, y + 10 * w / 5, z - L * w / 5), w * 0.95, 0.9, (0.66, 1, 1)), k)
    for i in range(6):                                                                             # tail
        for w, k in ((6.4, "r"), (4.8, "o"), (3.0, "y")):
            g.add(g.cap((0, 50, -31), (0, 30 + i * 8, -34 - (60 - abs(i - 3) * 7) * w / 6.4), w, 0.9, (0.66, 1, 1)), k)
    piece("Divine", "HorseFire", g, pivot=(0, 40, 0), kind="glow")
    for name, knee, hoof in (("LegFront", (0, -18, 3), (0, -36, 0)), ("LegHind", (0, -19, -7), (0, -38, 0))):
        g = Grid(2, (-8, -44, -14), (8, 10, 14), H)
        g.add(g.cap((0, 0, 0), knee, 7.4 if name == "LegHind" else 6.4, 3.8, (0.8, 1, 1)), "g").add(g.cap(knee, hoof, 3.6, 2.4), "g")
        g.add(g.cap((0, hoof[1] - 1, 0), (0, hoof[1] - 4, 1.5), 3.4, 4.4), "e")
        g.paint((g.Y < -26) & (g.Y > hoof[1] + 1), "b")
        piece("Divine", name, g, pivot=(0, 0, 0))


@world
def Divine():
    F = {"w": ramp(*[(255, 252, 226)] * 4), "y": ramp(*[(255, 226, 112)] * 4), "o": ramp(*[(255, 178, 48)] * 4), "r": ramp(*[(255, 122, 24)] * 4), "d": ramp(*[(236, 78, 16)] * 4)}
    R = 240
    g = Grid(10, (-R - 10, -R - 10, -30), (R + 10, R + 10, R + 10), F, flat=True)
    r = np.sqrt(g.X ** 2 + g.Y ** 2 + g.Z ** 2)
    n = noise2(tuple(g.n), 4, 5) * 0.6 + noise2(tuple(g.n), 9, 6) * 0.4
    limb = np.hypot(g.X, g.Y) / R
    v = limb ** 2 * 0.85 + (n - 0.5) * 0.7
    g.add(r < R, "w")
    for t, k in ((0.18, "y"), (0.46, "o"), (0.80, "r")):
        g.paint(v > t, k)
    piece("Divine", "Sun", g, pivot=(0, 0, 0), kind="glow")

    # a flat crown of licking flames round it; two of them turn against each other
    g = Grid(9, (-430, -430, -9), (430, 430, 9), F, flat=True)
    tongues(g, 14, 238, (178, 96, 140, 84), 0.42, 1.0, ("r", "o", "y"))
    r = np.hypot(g.X, g.Y)
    g.add((r > 218) & (r < 246), "y")
    piece("Divine", "Corona", g, pivot=(0, 0, 0), kind="glow")

    # a ray of it, up from 0, 320 long: a tongue of fire in three layers of steps, pale at its root, red at its point. Dim colours: Neon shows
    # them about three times as bright (2026-12-29: the rays were bare boxes, like coloured paper)
    HEAT = ((156, 146, 108), (154, 128, 76), (152, 108, 62), (150, 86, 54), (142, 60, 46), (118, 34, 36))
    for name, long, wide, sway, seed in (("RayA", 320, 50, 13, 3), ("RayB", 250, 42, -16, 8)):
        g = Grid(8, (-72, -8, -8), (72, long + 8, 24), {"h%d" % i: ramp(*[c] * 4) for i, c in enumerate(HEAT)}, flat=True)
        t = np.clip(g.Y / long, 0, 1)
        lick = 5 * np.sin(g.Y / 17 + seed) * t
        x = np.abs(g.X - sway * np.sin(t * 5.2) * t ** 0.7 - lick)
        half = wide * (1 - t) ** 0.78 * (1 + 0.1 * np.sin(g.Y / 23 + seed * 2))
        for k, z, first in ((1, -4, 1.7), (0.66, 4, 0.7), (0.34, 12, 0)):
            on = (x < half * k) & (np.abs(g.Z - z) < 4) & (g.Y > 0) & (t < 0.5 + 0.5 * k)
            heat = np.clip(first + 4.6 * t / (0.5 + 0.5 * k) ** 1.4 + 0.5 * np.clip(x / np.maximum(half * k, 1), 0, 1), 0, 5.49).round().astype(int)
            for i in range(len(HEAT)):
                g.add(on & (heat == i), "h%d" % i)
        piece("Divine", name, g.mesh(skip=((2, -1),)), pivot=(0, 0, 0), kind="glow")

    # a wheel of the chariot, 200 studs tall, axle along Z: gold rims, eight winged spokes, a sun hub
    G = {"g": (250, 188, 56), "b": (206, 128, 34), "l": (255, 232, 134), "k": (128, 66, 24), "e": (255, 96, 40)}
    g = Grid(5, (-105, -105, -20), (105, 105, 20), G)
    r, th = np.hypot(g.X, g.Y), np.arctan2(g.Y, g.X)
    az = np.abs(g.Z)
    g.add((r < 100) & (r > 84) & (az < 9), "g").add((r < 96) & (r > 88) & (az < 13), "l").add((r < 78) & (r > 72) & (az < 6), "b")
    k = th * 8 / math.tau
    f = np.abs(k - np.round(k)) * math.tau / 8 * r
    w = 3 + 8 * np.clip((r - 24) / 50, 0, 1) * np.clip((80 - r) / 16, 0, 1)
    g.add((f < w) & (r > 14) & (r < 86) & (az < 6), "g")
    g.paint((f < w * 0.45) & (r > 26) & (r < 74) & (az > 3), "e")
    g.add((r < 24) & (az < 14), "b").add((r < 17) & (az < 18), "l").add((r < 8) & (az < 20.5), "e")
    k2 = th * 16 / math.tau + 0.5
    g.add((np.abs(k2 - np.round(k2)) * math.tau / 16 * r < 4) & (np.abs(r - 91) < 5) & (az < 16), "b")
    piece("Divine", "Wheel", g, pivot=(0, 0, 0))
    g = Grid(5, (-160, -160, -5), (160, 160, 5), F, flat=True)                     # its fire: tongues that lean back as it rolls
    tongues(g, 13, 100, (50, 34, 44), 0.55, 1.0, ("r", "o", "y"))
    r = np.hypot(g.X, g.Y)
    g.add((r > 97) & (r < 107), "w")
    piece("Divine", "WheelFire", g, pivot=(0, 0, 0), kind="glow")

    horse(G, F)

    # the chariot's car, seen from the front: a high curved breastwork with spread wings and a sun shield, open behind
    g = Grid(3, (-66, 0, -36), (66, 84, 36), G)
    q = np.hypot(g.X / 44, g.Z / 30)
    topy = 34 + 30 * np.clip((g.Z + 6) / 30, 0, 1) * np.clip(1 - (g.X / 46) ** 2, 0, 1)
    g.add((q < 1) & (q > 0.86) & (g.Z > -18) & (g.Y > 8) & (g.Y < topy), "e")
    g.add((q < 1.03) & (q > 0.84) & (g.Z > -18) & (g.Y > topy - 5) & (g.Y < topy + 3), "l")
    g.add((q < 1.05) & (g.Z > -20) & (g.Y > 4) & (g.Y < 11), "b")
    r = np.hypot(g.X, g.Y - 40)
    th = np.arctan2(g.Y - 40, g.X)
    front = (g.Z > 24) & (g.Z < 36)
    g.add((r < 12) & front, "l").add((r < 7) & (g.Z > 24) & (g.Z < 37), "e")
    k = th * 12 / math.tau
    g.add((np.abs(k - np.round(k)) * math.tau / 12 * r < 2.2) & (r > 12) & (r < 20) & front, "g")
    for i in range(5):                                                          # the wings of the breastwork
        a = 0.12 + i * 0.22
        L = 52 - i * 7
        px, py = np.abs(g.X) - 14, g.Y - 34 + i * 1.5
        along, across = px * math.cos(a) + py * math.sin(a), -px * math.sin(a) + py * math.cos(a)
        zc = 30 - 0.010 * np.abs(g.X) ** 2 + 2
        g.add((along > 0) & (along < L) & (np.abs(across) < 4.6 - 0.05 * along) & (np.abs(g.Z - zc) < 3.6 - i * 0.3), "g" if i % 2 else "l")
    piece("Divine", "Chariot", g, pivot=(0, 0, 0))


# ------------------------------------------------------------------------------------------------ Celestial: the moon

def moon(R=320, N=38, reach=1.86):
    """the moon as a ball laid of blocks that all face outwards, so that its edge has no long strips and no slits (2026-12-29: from near it was flat blue and white
    tiles). Its light is painted on: a sun from the upper right, a dark side, craters with a wall in the light, one in the dark and the shadow it throws. Front +Z"""
    rng = np.random.default_rng(12)
    unit = lambda q: q / np.linalg.norm(q, axis=-1, keepdims=True)                         # noqa: E731
    sun = unit(np.array((.66, .50, .56)))
    big = [((-.36, .38, .8), .25), ((.44, -.25, .85), .20), ((.24, .56, .75), .125), ((-.56, -.34, .7), .155), ((-.06, -.63, .75), .115), ((.70, .24, .65), .12), ((.03, .06, 1), .095)]
    spots = [(unit(np.array(c)), w) for c, w in big]
    while len(spots) < 46:                                                                  # small ones, none over the edge of another
        c, w = unit(np.array((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(.1, 1)))), rng.uniform(.028, .062)
        if all(math.acos(np.clip(c @ q, -1, 1)) > 1.15 * v + 1.1 * w for q, v in spots):
            spots.append((c, w))
    waves = [(unit(rng.normal(size=3)) * f, rng.uniform(0, math.tau), 1 / f) for f in (1.6, 2.1, 2.7, 3.6, 4.9, 6.4) for _ in range(4)]

    def soft(q):                                                                            # slow noise over the ball, about -1 to 1
        return sum(k * np.sin(q @ d * 2 + t) for d, t, k in waves) / 2.6

    def high(q):                                                                            # studs over the ball: bowls with a rim, a hill in the middle of the large ones
        out = 3.4 * soft(q * 2.3)
        for c, w in spots:
            u = np.arccos(np.clip(q @ c, -1, 1)) / w
            deep = R * w * (.30 if w > .09 else .36)
            bowl = np.where(u < .78, -1 + .42 * np.exp(-(u / .2) ** 2) * (w > .11), np.where(u < 1, -1 + 1.42 * ((u - .78) / .22), .42 * np.exp(-(np.maximum(u - 1, 0) / .24) ** 1.4)))
            out = np.where(u < 1, 0, out) + deep * np.where(u < 2.2, bowl, 0)
        return out

    def turned(q):                                                                          # two ways along the ball
        x = unit(np.cross(np.where(np.abs(q[..., 1:2]) < .95, (0., 1, 0), (1., 0, 0)), q))
        return x, np.cross(q, x)

    def light(q):
        x, y = turned(q)
        e = .012
        gx, gy = (high(unit(q + x * e)) - high(unit(q - x * e))) / (2 * e * R), (high(unit(q + y * e)) - high(unit(q - y * e))) / (2 * e * R)
        n = unit(q - 1.5 * (x * gx[..., None] + y * gy[..., None]))
        lit = np.clip((n @ sun + .10) / 1.05, 0, 1) ** .85
        along = unit(sun - q * (q @ sun)[..., None])                                        # what stands between here and the sun
        rise, own, free = np.tan(np.arcsin(np.clip(q @ sun, .02, .95))), high(q), np.ones(q.shape[:-1])
        for t in (.02, .035, .055, .08, .11, .15):
            free = np.minimum(free, 1 - np.clip((high(unit(q + along * t)) - own - t * R * rise) / 7, 0, 1))
        sea = np.clip((soft(q * .75 + .3) - .12) * 2.6, 0, 1)
        tone = 1 - .40 * sea + .05 * soft(q * 6)
        for c, w in spots:
            u = np.arccos(np.clip(q @ c, -1, 1)) / w
            tone = np.where(u < .8, tone * .80, tone) + .16 * np.exp(-((u - 1) / .16) ** 2)
            if w > .11:                                                                     # what its blow threw out: pale rays
                cx, cy = turned(c[None])
                a = np.arctan2(q @ cy[0], q @ cx[0])
                tone = tone + .24 * np.clip(np.sin(a * 9 + 14 * w) * np.sin(a * 5 + 3) * 1.6, 0, 1) * np.clip((3.6 - u) / 2.4, 0, 1) * (u > 1.05)
        k = np.clip(lit * (.30 + .70 * free) * tone, 0, 1)
        return k + .07 * np.clip(1 - q[..., 2], 0, 1) * (q @ sun < .2)                      # the dark side's edge keeps a little of the sky

    faces = [((0, 0, 1), (1, 0, 0), (0, 1, 0)), ((1, 0, 0), (0, 0, -1), (0, 1, 0)), ((-1, 0, 0), (0, 0, 1), (0, 1, 0)), ((0, 1, 0), (1, 0, 0), (0, 0, -1)), ((0, -1, 0), (1, 0, 0), (0, 0, 1))]
    t = np.tan(np.linspace(-math.pi / 4, math.pi / 4, N + 1))
    cells = []                                                                              # (its middle, its four corners against the clock)
    for n, u, v in (map(np.array, f) for f in faces):
        P = unit(n[None, None] + t[:, None, None] * u + t[None, :, None] * v)
        for i in range(N):
            for j in range(N):
                q = P[[i, i + 1, i + 1, i], [j, j, j + 1, j + 1]]
                m = unit(q.sum(0))
                if math.acos(np.clip(m[2], -1, 1)) < reach:
                    cells.append((m, q))
    mid = np.array([m for m, _ in cells])
    level = np.round(high(mid) / 4.5) * 4.5
    shine = light(mid)
    corner = light(np.array([q for _, q in cells]))                                         # so that the light runs over a block instead of stopping at its edge
    ramp_ = np.array([(62, 66, 140), (92, 100, 178), (142, 154, 216), (194, 205, 243), (234, 239, 255), (255, 255, 255)], float)
    paint = lambda k: np.stack([np.interp(np.clip(k, 0, 1), (0, .16, .38, .62, .84, 1), ramp_[:, c]) for c in range(3)], -1)      # noqa: E731
    tree = KDTree(len(mid))
    for i, m in enumerate(mid):
        tree.insert(m, i)
    tree.balance()
    verts, quads, cols, normals = [], [], [], []

    def quad(pts, col, n):
        k = len(verts)
        verts.extend(pts), cols.extend(col), normals.extend([n] * 4), quads.append((k, k + 1, k + 2, k + 3))
    for i, (m, q) in enumerate(cells):
        top = R + level[i]
        tone = paint(.55 * shine[i] + .45 * corner[i])
        quad([tuple(p * top) for p in q], [tuple(c) for c in tone], tuple(m))
        for a in range(4):                                                                  # a side only where the neighbour lies lower
            p0, p1 = q[a], q[(a + 1) % 4]
            near = tree.find(unit(unit(p0 + p1) * 2 - m))[1]
            low = level[near]
            if low < level[i] - 1:
                out = unit(unit(p0 + p1) - m)
                k = float(np.clip(.22 + .8 * (out @ sun), .06, 1)) * (.45 + .55 * float(shine[i]))
                if level[i] - low < 5:                                                      # one low step on open ground: a shade, not a black line
                    k = max(k, .78 * float(shine[i]))
                c1, c0 = paint(np.array(k)), paint(np.array(k * (.55 if level[i] - low > 5 else .9)))
                quad([tuple(p0 * (R + low)), tuple(p1 * (R + low)), tuple(p1 * top), tuple(p0 * top)], [tuple(c0), tuple(c0), tuple(c1), tuple(c1)], tuple(out))
    return Mesh(verts, quads, [(255, 255, 255)] * len(quads), round=(cols, normals))


@world
def Celestial():
    piece("Celestial", "Moon", moon(), pivot=(0, 0, 0))

    # a chunky five-point star, the seed of every shooting star and of the pet's little orbit
    g = Grid(0.6, (-8, -8, -2), (8, 8, 2), {"a": ramp(*[(255, 250, 214)] * 4), "b": ramp(*[(255, 222, 130)] * 4)}, flat=True)
    pts = [(math.cos(math.radians(90 + 36 * i)) * (7.6 if i % 2 == 0 else 3.4), math.sin(math.radians(90 + 36 * i)) * (7.6 if i % 2 == 0 else 3.4)) for i in range(10)]
    g.add(g.poly(pts, 2, -2, 2), "b")
    pin = [(x * 0.62, y * 0.62) for x, y in pts]
    g.paint(g.poly(pin, 2, -3, 3), "a")
    piece("Celestial", "Star", g, kind="glow")


# ------------------------------------------------------------------------------------------------ Eternal: the clockwork

ROMAN = ["XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI"]


def numeral(g, U, V, n, at, size, w):
    """a mask of the roman numeral for hour n in the plane (U, V), standing at distance `at` along the hour's direction, its
    foot toward the middle"""
    a = math.radians(90 - 30 * n)
    e, u = (math.sin(a), -math.cos(a)), (math.cos(a), math.sin(a))           # its right and its up
    x = U * e[0] + V * e[1]
    y = U * u[0] + V * u[1] - at
    glyph = ROMAN[n % 12]
    wid = {"I": 0.44, "V": 0.80, "X": 0.80}
    total = sum(wid[c] for c in glyph)
    k = min(1.0, 2.5 / total)
    m, cx = np.zeros(np.broadcast(x, y).shape, bool), -total / 2
    h = size / 2

    def line(x0, y0, x1, y1):
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy), 0, 1)
        return np.hypot(x - x0 - t * dx, y - y0 - t * dy) < w
    for c in glyph:
        mid, hw = (cx + wid[c] / 2) * size * k, wid[c] * 0.34 * size * k
        if c == "I":
            m = m | line(mid, -h, mid, h)
        elif c == "V":
            m = m | line(mid - hw, h, mid, -h) | line(mid + hw, h, mid, -h)
        else:
            m = m | line(mid - hw, h, mid + hw, -h) | line(mid + hw, h, mid - hw, -h)
        cx += wid[c]
    return m & (np.abs(y) < h + w)


def forged(m, outline, y0, y1, bevel, tone, middle=None, sun=(-.45, .74, .5)):
    """a plate of metal lying flat: outline = (x, z) places round it, its top at y1 with a worn, bright edge `bevel` wide. tone = dark, metal, edge. middle = where its bevel runs to"""
    p = np.array(outline, float)
    c = p.mean(0) if middle is None else np.array(middle, float)
    if np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]) > 0:
        p = p[::-1]                                                              # so that every face looks up and out
    n = len(p)
    way = np.roll(p, -1, 0) - p
    side = np.stack([-way[:, 1], way[:, 0]], 1) / np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9)      # inwards
    side *= np.sign(np.sum(side * (c - p), 1, keepdims=True).sum()) or 1
    turn_ = side + np.roll(side, 1, 0)
    inner = p + turn_ / np.maximum(np.sum(turn_ * side, 1, keepdims=True), .55) * bevel
    v = [(x, y0, z) for x, z in p] + [(x, y1 - bevel * .6, z) for x, z in p] + [(x, y1, z) for x, z in inner]
    s = np.array(sun) / np.linalg.norm(sun)
    f, col = [tuple(range(2 * n, 3 * n))], [tone[1]]
    for i in range(n):
        j = (i + 1) % n
        lit = float(np.clip(.5 + .5 * (np.array((-side[i][0], 1.0, -side[i][1])) @ s) / 1.41, 0, 1))
        f += [(i, j, n + j, n + i), (n + i, n + j, 2 * n + j, 2 * n + i)]
        col += [tone[0], tuple(tone[0][q] + (tone[2][q] - tone[0][q]) * lit ** 1.6 for q in range(3))]
    v_ = np.array(v)
    for k, q in enumerate(f):
        a = np.cross(v_[q[1]] - v_[q[0]], v_[q[2]] - v_[q[1]])
        want = np.array((0, 1.0, 0)) if k == 0 else np.array((-side[(k - 1) // 2][0], .2, -side[(k - 1) // 2][1]))
        if a @ want < 0:
            f[k] = q[::-1]
    m.add(v, f, col)


def works(m=None):
    """the ground under the great dial: plates of dark metal in rings, engraved, with brass rails and toothed wheels let into it (2026-12-29: there the painted sky's
    blurred floor showed). 500 studs across, open in the middle, where the two stand"""
    rng = np.random.default_rng(23)
    m = Mesh()
    pol = lambda r, a: (r * math.cos(a), r * math.sin(a))                        # noqa: E731
    dark = ((30, 10, 20), (74, 26, 36), (168, 92, 66))
    brass = ((84, 40, 20), (190, 122, 52), (255, 214, 130))

    def arc(r0, r1, a0, a1, y1, bevel, tone, step=9.0):
        n = max(1, int(math.ceil(r1 * (a1 - a0) / step)))
        out = [pol(r1, a0 + (a1 - a0) * i / n) for i in range(n + 1)] + [pol(r0, a1 - (a1 - a0) * i / n) for i in range(n + 1)]
        # laid in short pieces, or the flat top of a bent plate would cut its corner
        for i in range(n):
            b0, b1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
            q = [(*pol(r0 + bevel, b0), ), (*pol(r1 - bevel, b0), ), (*pol(r1 - bevel, b1), ), (*pol(r0 + bevel, b1), )]
            if i == 0:
                q[0], q[1] = pol(r0 + bevel, b0 + bevel / r0), pol(r1 - bevel, b0 + bevel / r1)
            if i == n - 1:
                q[2], q[3] = pol(r1 - bevel, b1 - bevel / r1), pol(r0 + bevel, b1 - bevel / r0)
            m.add([(x, y1, z) for x, z in q], [(3, 2, 1, 0)], [tone[1]])
            for ra, rb, k in ((r1, r1 - bevel, 1), (r0, r0 + bevel, -1)):            # the two long edges, worn bright on the side the light comes from
                mid = np.array(pol(1, (b0 + b1) / 2)) * k
                lit = float(np.clip(.5 + .5 * (mid @ np.array((-.62, .72))), 0, 1)) ** 1.5
                col = tuple(tone[0][c] + (tone[2][c] - tone[0][c]) * lit for c in range(3))
                e = [(*pol(ra, b0), ), (*pol(ra, b1), ), (*pol(rb, b1), ), (*pol(rb, b0), )]
                v = [(e[0][0], y1 - bevel * .7, e[0][1]), (e[1][0], y1 - bevel * .7, e[1][1]), (e[2][0], y1, e[2][1]), (e[3][0], y1, e[3][1])]
                m.add(v, [(0, 1, 2, 3) if k < 0 else (3, 2, 1, 0)], [col])
        for b, k in ((a0, 1), (a1, -1)):                                              # the two short ones
            lit = float(np.clip(.5 - .5 * k * (np.array((-math.sin(b), math.cos(b))) @ np.array((-.62, .72))), 0, 1)) ** 1.5
            col = tuple(tone[0][c] + (tone[2][c] - tone[0][c]) * lit for c in range(3))
            e = [pol(r0, b), pol(r1, b), pol(r1 - bevel, b + k * bevel / r1), pol(r0 + bevel, b + k * bevel / r0)]
            v = [(e[0][0], y1 - bevel * .7, e[0][1]), (e[1][0], y1 - bevel * .7, e[1][1]), (e[2][0], y1, e[2][1]), (e[3][0], y1, e[3][1])]
            m.add(v, [(3, 2, 1, 0) if k > 0 else (0, 1, 2, 3)], [col])

    def ground(r0, r1, col, y=0.0, n=72):
        for i in range(n):
            a, b = math.tau * i / n, math.tau * (i + 1) / n
            m.add([(x, y, z) for x, z in (pol(r0, a), pol(r1, a), pol(r1, b), pol(r0, b))], [(3, 2, 1, 0)], [col])

    def cog(x, z, R, teeth, y, tone, spokes=6, turn=0.0):
        rim = []
        for i in range(teeth):
            for t, r in ((-.27, R * .87), (-.17, R), (.17, R), (.27, R * .87)):
                a = turn + math.tau * (i + t) / teeth
                rim.append((r, a))
        n = len(rim)
        for r_in, r_out, top in ((R * .66, None, y),):
            for i in range(n):
                (ra, a), (rb, b) = rim[i], rim[(i + 1) % n]
                b = b + math.tau if b < a else b
                lit = float(np.clip(.5 + .5 * (np.array(pol(1, (a + b) / 2)) @ np.array((-.62, .72))), 0, 1))
                edge = tuple(tone[0][c] + (tone[2][c] - tone[0][c]) * lit ** 1.4 for c in range(3))
                o, q = [pol(ra, a), pol(rb, b)], [pol(r_in, a), pol(r_in, b)]
                s = [(o[0][0] * .965, o[0][1] * .965), (o[1][0] * .965, o[1][1] * .965)]
                P = lambda p, h: (x + p[0], h, z + p[1])                          # noqa: E731, B023
                m.add([P(o[0], top - .5), P(o[1], top - .5), P(s[1], top), P(s[0], top)], [(3, 2, 1, 0)], [edge])
                m.add([P(s[0], top), P(s[1], top), P(q[1], top), P(q[0], top)], [(3, 2, 1, 0)], [tone[1]])
                m.add([P(q[0], top), P(q[1], top), P((q[1][0] * .95, q[1][1] * .95), top - .8), P((q[0][0] * .95, q[0][1] * .95), top - .8)], [(3, 2, 1, 0)], [tuple(tone[0][c] + (tone[2][c] - tone[0][c]) * (1 - lit) ** 1.4 for c in range(3))])
        for i in range(spokes):
            a = turn + math.tau * i / spokes
            d, s = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
            w0, w1 = R * .10, R * .065
            pts = [d * R * .16 - s * w0, d * R * .67 - s * w1, d * R * .67 + s * w1, d * R * .16 + s * w0]
            forged(m, [(x + p[0], z + p[1]) for p in pts], y - .9, y - .15, .35 + R * .008, tone)
        forged(m, [(x + R * .24 * math.cos(math.tau * i / 12), z + R * .24 * math.sin(math.tau * i / 12)) for i in range(12)], y - .9, y + .35, .7, tone)
        forged(m, [(x + R * .10 * math.cos(math.tau * i / 8), z + R * .10 * math.sin(math.tau * i / 8)) for i in range(8)], y - .2, y + .75, .4, dark)

    def tint(t, k):
        return tuple(tuple(min(255, c * k) for c in q) for q in t)
    ground(28, 252, (22, 8, 16), -.6)
    for r0, r1, n, off in ((30, 54, 12, 0), (62, 94, 24, .5), (114, 158, 24, 0), (164, 206, 32, .5), (211, 250, 36, 0)):
        for i in range(n):
            a0, a1 = math.tau * (i + off) / n, math.tau * (i + 1 + off) / n
            gap = .9
            arc(r0, r1, a0 + gap / r0, a1 - gap / r0, .35 + .12 * float(rng.integers(0, 3)), 1.3, tint(dark, rng.uniform(.82, 1.2)), 14)
            mid, a = (r0 + r1) / 2, (a0 + a1) / 2
            for s in (-1, 1):                                                        # engraved lines along the plate, a rivet in each corner
                b, k = a + s * (a1 - a0) * .36, (r1 - r0) * .5 - 4
                for r in (mid - k, mid + k):
                    x, z = pol(r, b)
                    rim = [(x + 1.3 * math.cos(math.tau * q / 6), .5, z + 1.3 * math.sin(math.tau * q / 6)) for q in range(6)]
                    m.add(rim + [(x, 1.5, z)], [((q + 1) % 6, q, 6) for q in range(6)], [brass[2] if q in (2, 3) else brass[1] if q in (1, 4) else brass[0] for q in range(6)])
            if r0 != 114:
                w = (a1 - a0) * .25
                for r in (mid - (r1 - r0) * .16, mid + (r1 - r0) * .16):
                    q = [pol(r - .5, a - w), pol(r + .5, a - w), pol(r + .5, a + w), pol(r - .5, a + w)]
                    m.add([(x, .74, z) for x, z in q], [(3, 2, 1, 0)], [(150, 92, 56)])
                    q = [pol(r - 1.3, a - w), pol(r - .5, a - w), pol(r - .5, a + w), pol(r - 1.3, a + w)]
                    m.add([(x, .73, z) for x, z in q], [(3, 2, 1, 0)], [(26, 8, 16)])
    for r0, r1 in ((56, 60), (96, 100), (208, 210.4)):                                # rails of brass
        for i in range(48):
            arc(r0, r1, math.tau * i / 48, math.tau * (i + 1) / 48, 1.0, .7, brass, 40)
    for i in range(72):                                                               # a rack of teeth between two rings of plates
        a = math.tau * i / 72
        arc(102, 111, a - .021, a + .021, .9, .8, brass, 40)
    for i in range(7):                                                                # wheels let into the third ring
        a = math.tau * i / 7 + .2
        R = (21, 15, 19, 13.5, 21, 16, 18)[i]
        x, z = pol(136 + (22 - R) * .4, a)
        cog(x, z, R, int(R * .95), 1.9, tint(brass, (.86, .72, .8, .92, .74, .86, .78)[i]), 5 + i % 2, i * .7)
        b = a + .36
        x, z = pol(141, b)
        cog(x, z, 9.5, 10, 1.7, tint(brass, .66), 4, i)
    return m


def greathand(L=100.0):
    """the hand that sweeps by the lens: a forged blade with a bright edge, an engraved field down its middle, a boss with rivets, a pierced head. Points up, front +Z"""
    flat = Mesh()
    gold, deep, pale = ((120, 58, 22), (226, 148, 58), (255, 226, 150)), ((50, 16, 24), (108, 40, 40), (188, 108, 70)), ((170, 104, 50), (255, 206, 118), (255, 244, 206))
    blade = lambda k, y0, y1: [(-6.4 * k, y0), (-3.4 * k, y1), (3.4 * k, y1), (6.4 * k, y0)]      # noqa: E731
    forged(flat, blade(1, 6, 72), 0, 2.4, 1.1, gold)
    forged(flat, [(-3.4, 12), (-1.7, 67), (1.7, 67), (3.4, 12)], 2.0, 2.5, .4, deep)
    for i in range(9):                                                               # chevrons in the field
        y, w = 16 + i * 5.6, 2.5 - i * .15
        forged(flat, [(-w, y), (0, y + 2.6), (w, y), (w, y + 1.5), (0, y + 4.1), (-w, y + 1.5)], 2.3, 3.1, .3, pale, (0, y + 2.4))
    for s in (1, -1):                                                                # the head: two horns round an eye, and its tip
        forged(flat, [(s * 1.2, 70), (s * 9, 72), (s * 14, 80), (s * 11, 87), (s * 5.2, 92), (s * 6.8, 83), (s * 4.6, 78), (s * 1.2, 76)], 0, 2.8, .9, gold, (s * 8.4, 80))
        forged(flat, [(s * 14, -9), (s * 8, -4), (s * 6, -12), (s * 9.5, -18)], 0, 2.2, .8, gold)      # a tail like a crescent
    forged(flat, [(-6.2, 88), (0, L), (6.2, 88), (0, 84)], 0, 3.0, 1.2, pale)
    forged(flat, [(3 * math.cos(math.tau * i / 10), 82 + 3 * math.sin(math.tau * i / 10)) for i in range(10)], 1.0, 3.6, .8, ((120, 10, 20), (232, 40, 44), (255, 170, 150)))
    disc = lambda r, n=18: [(r * math.cos(math.tau * (i + .5) / n), r * math.sin(math.tau * (i + .5) / n)) for i in range(n)]      # noqa: E731
    forged(flat, disc(12.5), 0, 3.2, 1.2, gold)
    forged(flat, disc(9.4), 2.8, 3.7, .6, deep)
    forged(flat, disc(5.4, 12), 3.3, 5.4, 1.3, pale)
    for i in range(8):
        a = math.tau * i / 8
        forged(flat, [(7.4 * math.cos(a) + .9 * math.cos(math.tau * q / 6), 7.4 * math.sin(a) + .9 * math.sin(math.tau * q / 6)) for q in range(6)], 3.5, 4.5, .35, pale)
    forged(flat, [(-4, -22), (0, -28), (4, -22), (3, -9), (-3, -9)], 0, 2.4, .9, gold)
    # lying (x, z) -> standing (x, y), its top to the lens; and the same upside down for its back
    m = Mesh()
    for s in (1, -1):
        m.add([(x, z, s * (y + .2)) for x, y, z in flat.verts], [f if s < 0 else f[::-1] for f in flat.faces], flat.cols)
    return m


@world
def Eternal():
    P = {"b": (190, 118, 58), "g": (244, 184, 82), "d": (106, 40, 46), "k": (62, 20, 34), "l": (255, 222, 140)}
    g = Grid(4, (-108, -108, -8), (108, 108, 8), P)
    r, th = np.hypot(g.X, g.Y), np.arctan2(g.Y, g.X)
    k = th * 48 / math.tau
    g.add((r < 98) & (r > 66) & (np.abs(g.Z) < 4), "d")
    g.add((((r < 100) & (r > 93)) | ((r < 72) & (r > 65))) & (np.abs(g.Z) < 8), "b")
    g.add((r < 107) & (r > 98) & (np.abs(k - np.round(k)) < 0.27) & (np.abs(g.Z) < 8), "g")
    ring = g.mesh()
    g = Grid(1.75, (-96, -96, 3.5), (96, 96, 7), P)                              # the numerals stand proud of the red band
    for n in range(12):
        g.add(numeral(g, g.X, g.Y, n, 82, 17, 1.35), "l")
    m = g.mesh(skip=((2, -1),))
    ring.add(m.verts, m.faces, m.cols)
    piece("Eternal", "ClockRing", ring, pivot=(0, 0, 0))

    g = Grid(3, (-72, -72, -9), (72, 72, 9), P)                                  # a six-spoked cog
    r, th = np.hypot(g.X, g.Y), np.arctan2(g.Y, g.X)
    k = th * 36 / math.tau
    g.add((r < 62) & (r > 48) & (np.abs(g.Z) < 5), "b")
    g.add((r < 70) & (r > 60) & (np.abs(k - np.round(k)) < 0.26) & (np.abs(g.Z) < 5), "g")
    g.add((np.abs(r - 55) < 2.6) & (np.abs(g.Z) < 7.6), "k")
    k = th * 6 / math.tau
    f = np.abs(k - np.round(k)) * math.tau / 6 * r
    g.add((f < 4.2) & (r > 12) & (r < 50) & (np.abs(g.Z) < 4), "b").add((r < 17) & (np.abs(g.Z) < 7), "g").add((r < 8) & (np.abs(g.Z) < 8), "k")
    piece("Eternal", "Gear", g, pivot=(0, 0, 0))

    for name, L, w in (("HandLong", 94, 5.0), ("HandShort", 62, 6.5)):           # point up, turn about the hub at the origin
        g = Grid(2, (-16, -26, -4), (16, L + 2, 4), P)
        q = np.abs(g.X)
        g.add((q < w * (1 - 0.55 * np.clip(g.Y / L, 0, 1))) & (g.Y > -22) & (g.Y < L * 0.72) & (np.abs(g.Z) < 3), "g")
        head = np.clip((L - g.Y) / (L * 0.30), 0, 1)
        g.add((q < 14 * np.sin(np.clip(head, 0, 1) * math.pi * 0.5) * np.where(head > 0.85, (1 - head) / 0.15, 1)) & (g.Y > L * 0.68) & (np.abs(g.Z) < 3), "l")
        g.cut((np.hypot(g.X, (g.Y - L * 0.80) * 0.8) < 4.2))
        g.add((np.hypot(g.X, g.Y) < 11) & (np.abs(g.Z) < 4), "b").add((np.hypot(g.X, g.Y) < 6) & (np.abs(g.Z) < 5), "l")
        g.add(g.ell((0, -20, 0), (8, 7, 3)), "g")
        piece("Eternal", name, g, pivot=(0, 0, 0))

    # the dial that shines in the healed ground: rings, sixty strokes, twelve numerals, 216 studs across, lying flat
    g = Grid(2, (-110, 0, -110), (110, 2, 110), {"m": ramp(*[(255, 255, 255)] * 4)}, flat=True)
    r, th = np.hypot(g.X, g.Z), np.arctan2(-g.Z, g.X)
    g.add((np.abs(r - 105) < 1.6) | (np.abs(r - 98) < 1) | (np.abs(r - 58) < 1.3) | (np.abs(r - 26) < 1), "m")
    k = th * 60 / math.tau
    f = np.abs(k - np.round(k)) * math.tau / 60 * r
    g.add((f < 1.1) & (r > 98) & (r < 105), "m")
    for n in range(12):
        g.add(numeral(g, g.X, -g.Z, n, 78, 27, 1.7), "m")
    k = th * 12 / math.tau
    f = np.abs(k - np.round(k)) * math.tau / 12 * r
    g.add((f < 1.1) & (r > 26) & (r < 58) & (np.floor(r / 6) % 2 == 0), "m")
    piece("Eternal", "Dial", g.mesh(skip=((1, -1),)), pivot=(0, 0, 0), kind="glow")
    piece("Eternal", "Works", works(), pivot=(0, 0, 0))
    piece("Eternal", "HandGreat", greathand(), pivot=(0, 0, 0))


# ------------------------------------------------------------------------------------------------ Cosmic: gravity, a galaxy

def cube(m, c, s, col, faces=(0, 1, 2, 3, 4, 5)):
    x, y, z = c
    h = s / 2
    v = [(x + a * h, y + b * h, z + d * h) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
    q = [(4, 6, 7, 5), (0, 1, 3, 2), (2, 3, 7, 6), (0, 4, 5, 1), (1, 5, 7, 3), (0, 2, 6, 4)]      # +x -x +y -y +z -z
    return m.add(v, [q[i] for i in faces], [col] * len(faces))


def saturn(R=40.0):
    """a planet laid of blocks in belts that swirl, with a storm's eye, and a thin ring of many bands (2026-12-29: the ring was a slab with a bare side, the ball flat purple stripes).
    Its light is painted on: a sun from the upper left in front, a night side, the ring's shadow on the ball and the ball's on the ring"""
    unit = lambda q: q / np.linalg.norm(q, axis=-1, keepdims=True)                         # noqa: E731
    sun = unit(np.array((-.62, .50, .60)))
    m = Mesh()
    belts = np.array([(104, 40, 150), (214, 86, 186), (255, 196, 190), (160, 44, 170), (255, 150, 160), (255, 226, 190), (150, 40, 172), (236, 104, 196), (255, 206, 160), (128, 40, 164), (206, 78, 190), (96, 38, 146)], float)
    at = np.linspace(-1, 1, len(belts))
    hot, night = np.array((255, 246, 236.)), np.array((40, 18, 74.))
    lanes = [(1.34, 1.42, (150, 110, 190)), (1.43, 1.55, (226, 176, 204)), (1.56, 1.60, (120, 84, 160)), (1.61, 1.74, (255, 222, 184)), (1.75, 1.79, (190, 140, 200)), (1.86, 1.95, (244, 200, 190)), (1.955, 1.985, (150, 104, 176)), (1.99, 2.09, (214, 160, 214)), (2.12, 2.15, (170, 124, 200))]

    def tone(q):                                                                            # q on the ball of radius 1
        lon = math.atan2(q[0], q[2])
        y = q[1] + .035 * math.sin(lon * 5 + q[1] * 9) + .02 * math.sin(lon * 11 - q[1] * 17)
        eye = ((q @ unit(np.array((.50, -.30, .80)))), q)
        c = np.array([np.interp(y, at, belts[:, i]) for i in range(3)])
        near = float(np.arccos(np.clip(eye[0], -1, 1)))
        if near < .30:                                                                      # the storm's eye: rings round a pale heart
            k = near / .30
            c = np.array((255, 236, 220.)) * (1 - k) + np.array((186, 44, 120.)) * k if k > .25 else np.array((255, 244, 232.))
        lit = float(np.clip((q @ sun + .12) / 1.05, 0, 1)) ** .8
        t = -q[1] / sun[1]                                                                  # does the ring stand between here and the sun?
        shade = 1.0
        if t > 0:
            r = np.hypot(*(q + sun * t)[[0, 2]])
            if any(a < r < b for a, b, _ in lanes):
                shade = .45
        k = lit * shade
        c = night + (c - night) * min(1, k * 1.25)
        return tuple(np.clip(c + (hot - c) * .35 * max(0, k - .8) / .2, 0, 255))
    N = 14
    t = np.tan(np.linspace(-math.pi / 4, math.pi / 4, N + 1))
    rng = np.random.default_rng(4)
    for nrm, u, v in ((map(np.array, f)) for f in (((0, 0, 1), (1, 0, 0), (0, 1, 0)), ((0, 0, -1), (-1, 0, 0), (0, 1, 0)), ((1, 0, 0), (0, 0, -1), (0, 1, 0)), ((-1, 0, 0), (0, 0, 1), (0, 1, 0)), ((0, 1, 0), (1, 0, 0), (0, 0, -1)), ((0, -1, 0), (1, 0, 0), (0, 0, 1)))):
        P = unit(nrm[None, None] + t[:, None, None] * u + t[None, :, None] * v)
        for i in range(N):
            for j in range(N):
                q = P[[i, i + 1, i + 1, i], [j, j, j + 1, j + 1]]
                mid = unit(q.sum(0))
                inner = list(q)                                                            # (with seams it was a mirror ball)
                top = R * (1 + .0045 * rng.integers(0, 3))
                c0 = np.array(tone(mid))
                cs = [tuple(.3 * c0 + .7 * np.array(tone(p))) for p in q]
                verts = [tuple(p * top) for p in inner] + [tuple(p * R * .985) for p in q]
                m.add(verts, [(0, 1, 2, 3)] + [(4 + a, 4 + (a + 1) % 4, (a + 1) % 4, a) for a in range(4)], [(255, 255, 255)] * 5, [cs] + [[tuple(np.array(cs[a]) * .80)] * 2 + [cs[(a + 1) % 4], cs[a]] for a in range(4)])
    # the ring: nine thin lanes, each bright towards the sun, dark where the ball's shadow falls across them
    n = 72
    for r0, r1, col in lanes:
        for i in range(n):
            a, b = math.tau * i / n, math.tau * (i + 1) / n
            col_ = []
            pts = [(r0, a), (r1, a), (r1, b), (r0, b)]
            for r, w in pts:
                p = np.array((r * math.cos(w), 0, r * math.sin(w)))
                along = p @ sun
                off = np.linalg.norm(p - sun * along)
                dark = np.clip((1.04 - off) / .10, 0, 1) if along < 0 else 0
                k = (.80 + .20 * (p @ unit(sun * np.array((1, 0, 1)))) / r1) * (1 - .84 * dark) * (.90 + .16 * ((i * 7) % 5) / 4)
                col_.append(tuple(np.clip(np.array(col) * k, 0, 255)))
            v = [(R * r * math.cos(w), h, R * r * math.sin(w)) for h in (.32, -.32) for r, w in pts]
            m.add(v, [(3, 2, 1, 0), (4, 5, 6, 7)], [(255, 255, 255)] * 2, [col_[::-1], [tuple(np.array(c) * .6) for c in col_]])
            for k_, (p, q) in enumerate(((1, 2), (3, 0))):                                      # its thin edge
                m.add([v[p], v[q], v[4 + q], v[4 + p]], [(0, 1, 2, 3)], [tuple(np.array(col_[p]) * .7)])
    return m


@world
def Cosmic():
    # the galaxy's stars: chunky cubes along two and two half arms, 200 across, thick in the middle
    m = Mesh()
    rng = np.random.default_rng(3)
    cols = [(255, 250, 220), (255, 214, 236), (255, 150, 236), (186, 130, 255), (110, 160, 255), (150, 230, 255)]
    for i in range(760):
        core = i < 170
        r = abs(rng.normal(0, 9)) if core else 10 + 88 * rng.random() ** 0.8
        arm = rng.integers(0, 4)
        w = (0.10 if arm < 2 else 0.2) * (1 + 6 / max(r, 6))
        th = rng.uniform(0, math.tau) if core else arm * math.pi / 2 + 2.25 * math.log(max(r, 6) / 6) + rng.normal(0, w)
        if arm >= 2 and not core and rng.random() < 0.45:
            continue
        y = rng.normal(0, 3.6 * math.exp(-r / 26) + 0.6)
        s = rng.choice([0.7, 1.0, 1.5, 2.3], p=[0.42, 0.34, 0.18, 0.06])
        c = cols[0] if core else cols[min(5, int(1 + r / 100 * 4.4 + rng.normal(0, 0.7)) % 6)]
        cube(m, (r * math.cos(th), y, r * math.sin(th)), s, c, (0, 1, 2, 4, 5))
    piece("Cosmic", "Galaxy", m, pivot=(0, 0, 0), kind="glow")

    # the island the scene ends on: the last piece of the plain, crystals under it
    P = dict(STONE, v=(150, 84, 230), p=(236, 120, 255), n=(92, 84, 158), m=(222, 160, 236), q=(255, 216, 250))
    g = Grid(3, (-45, -66, -42), (45, 6, 42), P)
    r, th = np.hypot(g.X, g.Z), np.arctan2(g.Z, g.X)
    n = noise2(tuple(g.n), 5, 4)
    edge = 37 + 4 * np.sin(th * 3 + 1) + 3 * np.sin(th * 7)
    t = np.clip(-g.Y / 60, 0, 1)
    g.add((g.Y < 0) & (r < edge * (1 - t) ** 0.75 * (0.82 + 0.3 * n)) & (g.Y > -60), "a")
    g.add((g.Y < 0) & (g.Y > -6) & (r < edge), "a")
    g.paint(g.Y < -9, "d").paint(g.Y < -30, "e")
    g.speckle("a", "b", 0.4, 5, 5).speckle("a", "c", 0.26, 6, 4)
    # a galaxy is pressed into its top: the last pictures look along it from just over the ground
    arm = np.cos(2 * th - 4.4 * np.log(np.maximum(r, 5) / 5)) + 0.7 * (n - 0.5)
    top = g.Y > -3.1
    g.paint(top & (arm < -0.3), "n", ("a", "b", "c")).paint(top & (arm > 0.42), "m", ("a", "b", "c")).paint(top & (arm > 0.86), "q", "m")
    for x, z, y0, L in ((-14, 10, -30, 26), (12, -8, -34, 30), (4, 16, -28, 18), (-20, -10, -22, 16), (22, 8, -20, 18)):
        g.add(g.cap((x, y0 + 8, z), (x * 1.15, y0 - L, z * 1.15), 5, 0.8), "v")
        g.paint(g.cap((x, y0 - L * 0.4, z), (x * 1.15, y0 - L, z * 1.15), 5, 0.8), "p", "v")
    piece("Cosmic", "Island", g, pivot=(0, 0, 0))

    def planet(name, R, s, pal, paint, ring=None):
        g = Grid(s, (-R * 2.2 if ring else -R - s, -R - s, -R * 2.2 if ring else -R - s), (R * 2.2 if ring else R + s, R + s, R * 2.2 if ring else R + s), pal)
        g.add(g.ell((0, 0, 0), R), "a")
        g.cut(g.ell((0, 0, 0), R - 3 * s))
        paint(g)
        if ring:
            r = np.hypot(g.X, g.Z)
            g.add((np.abs(g.Y) < s * 0.6) & (r > R * 1.3) & (r < R * 2.15) & ~((r > R * 1.72) & (r < R * 1.80)), "r1")
            g.paint((np.abs(g.Y) < s * 0.6) & (r > R * 1.5) & (r < R * 1.72), "r2", "r1")
        piece("Cosmic", name, g)

    piece("Cosmic", "PlanetRing", saturn(), pivot=(0, 0, 0))

    def land(g):
        n = noise2(tuple(g.n), 6, 14)
        g.paint(n > 0.56, "b").paint(n > 0.68, "c").paint(np.abs(g.Y) > 33 + 4 * n, "d")
    planet("PlanetBlue", 40, 4, {"a": (54, 130, 255), "b": (70, 214, 190), "c": (180, 255, 170), "d": (240, 248, 255)}, land)

    # a bead of the puddle's water that hangs in the air: deep below, pale above, a spot of light on its shoulder
    g = Grid(0.25, (-1.25, -1.25, -1.25), (1.25, 1.25, 1.25), {"a": (96, 176, 255), "b": (48, 108, 232), "c": (182, 230, 255), "w": (255, 255, 255)})
    g.add(g.ell((0, 0, 0), 1.06), "a")
    g.cut(g.ell((0, 0, 0), 0.6))
    g.paint(g.ell((0, -0.95, 0), (1.3, 0.75, 1.3)), "b", "a").paint(g.ell((0, 1, 0.1), (0.95, 0.5, 0.95)), "c", "a")
    g.paint(g.ell((-0.5, 0.55, 0.7), 0.36) | g.ell((0.42, -0.5, 0.8), 0.2), "w")
    piece("Cosmic", "Drop", g, pivot=(0, 0, 0))


# ------------------------------------------------------------------------------------------------ Supreme: the prism

WHITE = ramp((168, 176, 206), (208, 214, 236), (238, 242, 255), (255, 255, 255))


@world
def Supreme():
    wedge = math.pi / 8
    pol = lambda r, a, y: (r * math.cos(a), y, r * math.sin(a))

    def up(a, b, c):                                                                 # a face seen from above
        ny = (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2])
        return (a, b, c) if ny > 0 else (a, c, b)

    # one eighth of a crystal plain (45 degrees, 346 studs), white: the film gives each its colour and folds it up into a wall.
    # It is laid with cut stones as large as houses between bright seams, and crystals stand along its rim: as a wall it is a
    # window of a hundred facets, and lying flat it is the skyline behind the pet
    rng = np.random.default_rng(29)
    m, edges = Mesh(), Mesh()
    outline = [pol(62, -wedge, 0), pol(62, wedge, 0)] + [pol(346, wedge - 2 * wedge * i / 4, 0) for i in range(5)]
    outline = [(p[0], p[2]) for p in outline]
    for i in range(1, len(outline) - 1):
        m.add(up(*[(x, -2.4, z) for x, z in (outline[0], outline[i], outline[i + 1])]), [(0, 1, 2)], [(255, 255, 255)])
    seeds, tries = [], 0
    while tries < 6000:
        tries += 1
        r, th = math.sqrt(rng.uniform(66 ** 2, 344 ** 2)), rng.uniform(-wedge, wedge)
        x, z = r * math.cos(th), r * math.sin(th)
        if all(math.hypot(x - a, z - b) > 27 + 0.075 * r for a, b in seeds):
            seeds.append((x, z))
    for x, z in seeds:
        cell = [(p - x, q - z) for p, q in outline]
        for a, b in seeds:
            if (a, b) != (x, z):
                nx, nz = a - x, b - z
                d = math.hypot(nx, nz)
                cell = _half(cell, nx / d, nz / d, d / 2 - 1.1)                       # half a seam short of the middle line
        for sgn in (1, -1):                                                             # and of the borders to the next eighth
            nx, nz = -math.sin(wedge), sgn * math.cos(wedge)
            cell = _half(cell, nx, nz, -(nx * x + nz * z) - 1.1)
        cell = [p for i, p in enumerate(cell) if math.hypot(p[0] - cell[i - 1][0], p[1] - cell[i - 1][1]) > 0.8]
        if len(cell) < 3:
            continue
        cx, cz = (sum(p[i] for p in cell) / len(cell) for i in (0, 1))
        r = math.hypot(x, z)
        high = 0.4 + 9 * min(1, max(0, (r - 112) / 150)) * rng.uniform(0.5, 1.0)       # low near the middle: lenses stand there
        lean = rng.uniform(-0.45, 0.45, 2) * min(1, high / 4)                           # the table is not level: each stone answers the light its own way
        rim = [(x + p, 0.0, z + q) for p, q in cell]
        k0 = rng.uniform(0.46, 0.66)
        belt = [(x + cx + (p - cx) * k0, high + 0.12 * (lean[0] * (p - cx) + lean[1] * (q - cz)), z + cz + (q - cz) * k0) for p, q in cell]
        tint = np.array([(255, 255, 255), (232, 240, 255), (255, 232, 246), (236, 255, 248)][rng.integers(4)], float)
        n = len(rim)
        turn = rng.uniform(0, math.tau)
        # (2026-12-29: as a wall each stone was four flat papers) cut in two steps, light inside it: pale at its heart and along its edges, deep between; the sky's light
        # lies over its table in two slanting bands, and a line of light runs in the seams (WedgeEdge)
        def lay(a, b, c, ka, kb, kc):
            tri = up(a, b, c)
            shade = {a: ka, b: kb, c: kc}
            m.add(tri, [(0, 1, 2)], [(255, 255, 255)], [[tuple(np.clip(tint * (.56 + .44 * shade[q]), 0, 255)) for q in tri]])
        rn = np.random.default_rng(int(abs(x) * 7 + abs(z) * 13))
        k1 = (1 + k0) / 2 + 0.06
        step = [(x + cx + (p - cx) * k1, high * 0.62, z + cz + (q - cz) * k1) for p, q in cell]
        heart = (x + cx, high + 0.05 * high, z + cz)
        for i in range(n):
            j = (i + 1) % n
            t = 0.60 + 0.30 * math.cos(turn + math.tau * (i + 0.5) / n) + rn.uniform(-0.06, 0.06)
            mid = tuple((rim[i][q] + rim[j][q]) / 2 for q in range(3))
            lay(rim[i], mid, step[i], 1.0, 0.92, t)
            lay(mid, rim[j], step[j], 0.92, 1.0, t * 0.9)
            lay(mid, step[j], step[i], 0.92, t * 0.9, t)
            u = 0.52 + 0.34 * math.cos(turn + 0.9 + math.tau * (i + 0.5) / n)
            lay(step[i], step[j], belt[i], u + 0.12, u, u * 0.8)
            lay(step[j], belt[j], belt[i], u, u * 0.72, u * 0.8)
            v = 0.44 + 0.16 * math.cos(turn + 2.4 + math.tau * i / n)
            lay(belt[i], belt[j], heart, v, v * 0.94, 1.0)
        a, wide_ = rn.uniform(0.5, 1.1), max(math.hypot(p - cx, q - cz) for p, q in cell) * k0
        d = (math.cos(a), math.sin(a))
        table = [(p[0] - x - cx, p[2] - z - cz) for p in belt]
        for lo_, hi_ in ((-0.42, -0.20), (-0.10, -0.03)):
            band = _half(_half(table, d[0], d[1], hi_ * wide_), -d[0], -d[1], -lo_ * wide_)
            if len(band) > 2:
                on = [(x + cx + p, high + 0.12 * (lean[0] * p + lean[1] * q) + 0.05 * high + 0.5, z + cz + q) for p, q in band]
                for i in range(1, len(on) - 1):
                    tri = up(on[0], on[i], on[i + 1])
                    ks = [0.92 + 0.12 * (((q[0] - x - cx) * -d[1] + (q[2] - z - cz) * d[0]) / wide_) for q in tri]
                    m.add(tri, [(0, 1, 2)], [(255, 255, 255)], [[tuple(np.clip(np.array((255, 255, 255)) * k, 0, 255)) for k in ks]])
        for i in range(n):                                                              # the line of light in the seam, up to the middle of it
            j = (i + 1) % n
            e = np.array((rim[j][0] - rim[i][0], rim[j][2] - rim[i][2]))
            out = np.array((e[1], -e[0])) / max(np.hypot(*e), 1e-6)
            out = out if out @ np.array(((rim[i][0] + rim[j][0]) / 2 - x - cx, (rim[i][2] + rim[j][2]) / 2 - z - cz)) > 0 else -out
            quad = [(rim[i][0] + out[0] * 1.1, 0.35, rim[i][2] + out[1] * 1.1), (rim[j][0] + out[0] * 1.1, 0.35, rim[j][2] + out[1] * 1.1), (rim[j][0], 0.5, rim[j][2]), (rim[i][0], 0.5, rim[i][2])]
            edges.add(up(quad[0], quad[1], quad[2]), [(0, 1, 2)], [(255, 255, 255)])
            edges.add(up(quad[0], quad[2], quad[3]), [(0, 1, 2)], [(255, 255, 255)])
    spires = [(rng.uniform(262, 330), a) for a in np.linspace(-0.86, 0.86, 8)]
    for i, (r, a) in enumerate(spires):
        a = a * wedge + rng.uniform(-0.02, 0.02)
        h = (20, 44, 26, 58, 30, 50, 18, 36)[i] * rng.uniform(0.9, 1.1)
        t = Mesh()
        crystal(t, (0, 0.3 * h, 0), 0.13 * h + 2.2, 0.7 * h, 0.42 * h, 5 + i % 2, ((120, 126, 160), (172, 178, 210), (222, 226, 246), (255, 255, 255)), rng.uniform(0, 1), 0.8)
        s, q = rng.uniform(-0.22, 0.22, 2)
        x, _, z = pol(r, a, 0)
        m.add([(x + p[0] + s * p[1], p[1], z + p[2] + q * p[1]) for p in t.verts], t.faces, t.cols)
    piece("Supreme", "Wedge", m, pivot=(0, 0, 0))
    piece("Supreme", "WedgeEdge", edges, pivot=(0, 0, 0), kind="glow")

    # the floor under the folded world: the same eighth, 72 studs, laid with cut stones. The last pictures look along it from
    # just over the ground, so no stone may be one plain face: each is cut like a brilliant, its facets in the tints of a prism
    m = Mesh()
    tints = [(255, 255, 255), (206, 222, 255), (255, 214, 240), (232, 240, 255), (212, 255, 240), (186, 192, 228), (255, 246, 214)]
    seam, side = (255, 255, 255), (150, 158, 196)
    fan = [pol(72, -wedge + 2 * wedge * i / 4, -3) for i in range(5)]
    for i in range(4):
        m.add(up((0, -3, 0), fan[i], fan[i + 1]), [(0, 1, 2)], [seam])
    k = 0
    for r0, r1, n, drop in ((2.5, 23, 1, 0.0), (25, 47, 2, 0.5), (49, 71.5, 3, 0.8)):    # the pet and the player stand on the first ring: flat
        for j in range(n):
            a0, a1 = -wedge + 2 * wedge * j / n, -wedge + 2 * wedge * (j + 1) / n
            g0, g1 = 0.8 / r0, 0.8 / r1                                              # half a seam, as an angle
            if r0 < 5:
                g0 = 0.12
            arc = 2 if n > 1 else 3
            rim = [pol(r1, a0 + g1 + (a1 - a0 - 2 * g1) * i / arc, -drop) for i in range(arc + 1)]
            rim += [pol((r0 + r1) / 2, a1 - (g0 + g1) / 2, -drop)] + [pol(r0, a1 - g0, -drop), pol(r0, a0 + g0, -drop)] + [pol((r0 + r1) / 2, a0 + (g0 + g1) / 2, -drop)]
            c = tuple(sum(v[q] for v in rim) / len(rim) for q in (0, 2))
            belt = []
            for i in range(len(rim)):
                p, q = rim[i], rim[(i + 1) % len(rim)]
                belt.append((c[0] + 0.6 * ((p[0] + q[0]) / 2 - c[0]), 0.0, c[1] + 0.6 * ((p[2] + q[2]) / 2 - c[1])))
            top = (c[0], 0.0 if drop == 0 else 0.12, c[1])
            for i in range(len(rim)):
                h = (i + 1) % len(rim)
                for t, tri in enumerate(((rim[i], rim[h], belt[i]), (rim[h], belt[h], belt[i]), (top, belt[i], belt[h]))):
                    m.add(up(*tri), [(0, 1, 2)], [tints[(k + i * 3 + t * 2) % len(tints)]])
                a, b = rim[i], rim[h]
                low = lambda v: (v[0], -4.0, v[2])
                quad = [a, b, low(b), low(a)]
                nx, nz = (b[2] - a[2]), -(b[0] - a[0])                               # level normal of a -> b, turned outward
                if nx * ((a[0] + b[0]) / 2 - c[0]) + nz * ((a[2] + b[2]) / 2 - c[1]) < 0:
                    nx, nz = -nx, -nz
                u, v = [quad[1][q] - quad[0][q] for q in range(3)], [quad[2][q] - quad[0][q] for q in range(3)]
                if (u[1] * v[2] - u[2] * v[1]) * nx + (u[0] * v[1] - u[1] * v[0]) * nz < 0:
                    quad.reverse()
                m.add(quad, [(0, 1, 2, 3)], [side])
            k += 2
    piece("Supreme", "Tile", m, pivot=(0, 0, 0))

    # a mirror facet: a tall bevelled kite, 70 x 130, its foot at the origin
    m = Mesh()
    out = [(0, 0), (35, 52), (0, 130), (-35, 52)]
    inn = [(x * 0.80, 54 + (y - 54) * 0.80) for x, y in out]
    for z, sgn in ((3.0, 1), (-3.0, -1)):
        v = [(x, y, 0.0) for x, y in out] + [(x, y, z) for x, y in inn]
        f = [(4, 5, 6, 7)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)]
        if sgn < 0:
            f = [tuple(reversed(q)) for q in f]
        m.add(v, f, [WHITE[2], WHITE[1], WHITE[2], WHITE[3], WHITE[2]])
    piece("Supreme", "Facet", m, pivot=(0, 0, 0), kind="glass")

    m = Mesh()
    crystal(m, (0, 0, 0), 5, 22, 13, 6, WHITE, 0.3, 0.8)
    piece("Supreme", "ShardLong", m, pivot=(0, 0, 0), kind="glass")
    m = Mesh()
    crystal(m, (0, 0, 0), 9, 9, 12, 5, WHITE, 0.8, 0.6)
    piece("Supreme", "ShardWide", m, pivot=(0, 0, 0), kind="glass")

    # the diamond the folded world closes into: a table, eight kites, a deep point
    m = Mesh()
    n = 8
    a = [math.tau * i / n for i in range(n)]
    table = [(22 * math.cos(t), 26, 22 * math.sin(t)) for t in a]
    star = [(37 * math.cos(t + math.pi / n), 15, 37 * math.sin(t + math.pi / n)) for t in a]
    belt = [(48 * math.cos(t), 2, 48 * math.sin(t)) for t in a]
    low = [(30 * math.cos(t + math.pi / n), -28, 30 * math.sin(t + math.pi / n)) for t in a]
    v = table + star + belt + low + [(0, -62, 0)]
    f, c = [tuple(range(n - 1, -1, -1))], [WHITE[3]]

    def face(*ix):
        p = [np.array(v[i]) for i in ix]
        nn = np.cross(p[1] - p[0], p[2] - p[0])
        mid = sum(p) / len(p)
        ix = ix if nn @ mid > 0 else tuple(reversed(ix))
        nn = nn if nn @ mid > 0 else -nn
        d = float(nn @ np.array((-0.45, 0.7, 0.55)) / max(np.linalg.norm(nn), 1e-6))
        f.append(ix)
        c.append(WHITE[3] if d > 0.55 else WHITE[2] if d > 0.1 else S.clampc(S.mix(WHITE[2], WHITE[1], 0.6), hi=255) if d > -0.3 else WHITE[1] if d > -0.6 else WHITE[0])
    for i in range(n):
        j = (i + 1) % n
        T, St, Be, Lo, tip = 0, n, 2 * n, 3 * n, 4 * n
        face(T + i, T + j, St + i)
        face(T + j, St + i, Be + j, St + j)
        face(St + i, Be + i, Be + j)
        face(Be + i, Be + j, Lo + i)
        face(Lo + i, Be + j, Lo + j)
        face(Lo + i, Lo + j, tip)
    m.add(v, f, c)
    piece("Supreme", "Diamond", m, pivot=(0, 0, 0), kind="glass")


# ------------------------------------------------------------------------------------------------ Secret: behind the world

DOME = 640                         # radius of the painted sky that breaks
AZ, EL0, EL1 = 118, -9, 78         # it reaches this far left and right of -Z, and from below the horizon up (degrees)
OVER = 26                          # it is painted in two halves, StormPaneL and StormPaneR; each reaches this far past the middle


@world
def Secret():
    # the painted sky: Voronoi panes on a sphere round the scene. The picture is azimuth x elevation (tools/reveal_worlds_art.py),
    # its left half for a pane whose middle (Dir) lies left of -Z, its right half for the others
    rng = np.random.default_rng(17)
    pts = []
    while len(pts) < 50:                                                               # evenly spread, smaller near the first crack
        a, e = rng.uniform(-AZ, AZ), rng.uniform(EL0, EL1)
        d0 = math.hypot((a - 14) * math.cos(math.radians(e)), e - 34)
        need = 11.5 + 0.10 * d0
        if all(math.hypot((a - b) * math.cos(math.radians((e + f) / 2)), e - f) > need for b, f in pts):
            pts.append((a, e))
            tries = 0
        else:
            tries = locals().get("tries", 0) + 1
            if tries > 4000:
                break
    print("shards", len(pts))
    k = 0
    for i, (a, e) in enumerate(pts):
        c = math.cos(math.radians(e))
        cell = [(-60, -60), (60, -60), (60, 60), (-60, 60)]                              # in degrees round the pane's seed
        for j, (b, f) in enumerate(pts):
            if j != i:
                nx, ny = (b - a) * c, f - e
                cell = _half(cell, nx, ny, (nx * nx + ny * ny) / 2)
        for nx, ny, lim in ((c, 0, (AZ - a) * c * c), (-c, 0, (AZ + a) * c * c), (0, 1, EL1 - e), (0, -1, e - EL0)):
            cell = _half(cell, nx, ny, lim)
        if len(cell) < 3:
            continue
        k += 1
        ring = _fine([(a + x / c, e + y) for x, y in cell], 7.0)
        inner = [(a + (p - a) * 0.5, e + (q - e) * 0.5) for p, q in ring]
        n = len(ring)

        def at(p, q, r):
            p, q = math.radians(p), math.radians(q)
            return (r * math.sin(p) * math.cos(q), r * math.sin(q), -r * math.cos(p) * math.cos(q))

        assert max(p for p, q in ring) < OVER if a < 0 else min(p for p, q in ring) > -OVER, (i, a)

        def uv(p, q):                                                                    # the picture's lowest 4 % hold the edge's and the back's colours
            return ((p + (AZ if a < 0 else OVER)) / (AZ + OVER), 0.04 + 0.96 * (q - EL0) / (EL1 - EL0))
        edge = (0.5, 0.01)
        tone = lambda i: ((i + 0.5) / 8, 0.03)                                           # the back's eight: four darks, frame, its lit side, its dark side, node
        front = [(p, q) for p, q in ring + inner + [(a, e)]]
        v = [at(p, q, DOME) for p, q in front] + [at(p, q, DOME + 9) for p, q in ring]
        faces, us = [], []

        def tri(*ix, color=None):
            p = [np.array(v[x]) for x in ix]
            nn = np.cross(p[1] - p[0], p[2] - p[0])
            mid = sum(p) / 3
            want = mid if color else -mid                                                # the picture faces the scene, the back faces out
            ix = ix if nn @ want > 0 else tuple(reversed(ix))
            faces.append(ix)
            us.append([color or uv(*front[x]) for x in ix])
        # the back, seen as the pane falls: dark board in facets, a frame round it and ribs from its corners to a knot, the same
        # net that hangs in the sky behind it
        rim, hub = len(front), len(v)
        v += [at(a + (p - a) * 0.93, e + (q - e) * 0.93, DOME + 9) for p, q in ring] + [at(a, e, DOME + 9)]

        def rib(p, q, wide, high, base=DOME + 9):
            p, q = np.array(at(*p, base)), np.array(at(*q, base))
            up = (p + q) / np.linalg.norm(p + q)
            side = np.cross(q - p, up)
            side *= wide / 2 / np.linalg.norm(side)
            s = len(v)
            v.extend(tuple(x) for x in (p - side, p - side * 0.6 + up * high, p + side * 0.6 + up * high, p + side, q - side, q - side * 0.6 + up * high, q + side * 0.6 + up * high, q + side))
            for i, k in ((0, 5), (1, 4), (2, 6)):
                f = (s + i, s + i + 1, s + i + 5, s + i + 4)
                c0 = np.array([v[x] for x in f])
                out = c0.mean(0) - (p + q) / 2 + up * 0.01
                faces.append(f if np.cross(c0[1] - c0[0], c0[2] - c0[0]) @ out > 0 else tuple(reversed(f)))
                us.append([tone(k)] * 4)
        for i, (x, y) in enumerate(cell):
            rib((a, e), (a + x / c * 0.95, e + y * 0.95), 5.5, 5)
        for i in range(4):                                                               # the knot
            t = math.tau * (i + 0.5) / 4
            v.append(at(a + 1.3 * math.cos(t) / c, e + 1.3 * math.sin(t), DOME + 15.5))
        tri(len(v) - 4, len(v) - 3, len(v) - 2, color=tone(7))
        tri(len(v) - 4, len(v) - 2, len(v) - 1, color=tone(7))
        for t in range(n):
            w = (t + 1) % n
            tri(t, w, n + t)
            tri(n + t, w, n + w)
            tri(n + t, n + w, 2 * n)
            tri(rim + t, rim + w, hub + t, color=tone(4))
            tri(hub + t, rim + w, hub + w, color=tone(4))
            tri(hub + t, hub + w, hub + n, color=tone((t * 5 + k) % 4))
            faces.append((t, w, len(front) + w, len(front) + t))                          # the broken edge
            nn = np.cross(np.array(v[w]) - v[t], np.array(v[len(front) + t]) - v[t])
            if nn @ (np.array(v[t]) + v[w] - 2 * np.array(v[2 * n])) < 0:
                faces[-1] = tuple(reversed(faces[-1]))
            us.append([edge] * 4)
        m = Mesh(v, faces, [(255, 255, 255)] * len(faces), us)
        lo, hi = np.array(v).min(0), np.array(v).max(0)
        piece("Secret", "Sky%02d" % k, m, pivot=tuple((lo + hi) / 2), kind="tex", at=[round(x, 1) for x in (lo + hi) / 2], dir=[round(a, 1), round(e, 1)])

    # rain that hangs in the air: drops in a 70 x 44 x 70 block of space
    m = Mesh()
    for i in range(120):
        c = (rng.uniform(-35, 35), rng.uniform(0, 44), rng.uniform(-35, 35))
        r = rng.uniform(0.13, 0.26)
        crystal(m, c, r, r * 5.5, r * 1.8, 4, ramp((120, 170, 190), (170, 214, 226), (214, 244, 250), (255, 255, 255)), rng.uniform(0, 3))
    piece("Secret", "Rain", m, pivot=(0, 0, 0), kind="glass")

    # a splash caught as it opened: one crown of ice that grows out of the floor, its points of all heights, a bead on some of them (2026-12-29: it was a circle of
    # equal spikes on their tips with loose diamonds over them)
    rc, m, n = np.random.default_rng(61), Mesh(), 54
    tips = [(math.tau * round((i + rc.uniform(-.28, .28)) * n / 9) / n, (1.25, .55, .95, .40, 1.5, .70, .35, 1.1, .60)[i], rc.uniform(.15, .24)) for i in range(9)]
    ways = [math.tau * i / n for i in range(n)]
    lift = [max([.16] + [h * max(0, 1 - abs((a - t + math.pi) % math.tau - math.pi) / w) ** 1.25 for t, h, w in tips]) for a in ways]
    skirt = [.16 * math.sin(a * 5 + 1) + .10 * math.sin(a * 9) for a in ways]
    rows = [[((1.62 + skirt[i]), .02) for i in range(n)], [(1.12, .16) for i in range(n)], [(1.04, .46 + .25 * lift[i]) for i in range(n)], [(1.12 + .34 * lift[i], .52 + lift[i]) for i in range(n)],
            [(.90, .44 + .22 * lift[i]) for i in range(n)], [(.62, .13) for i in range(n)], [(.02, .09) for i in range(n)]]
    P = [[(r * math.cos(a), y, r * math.sin(a)) for (r, y), a in zip(row, ways)] for row in rows]
    key = np.array((-.5, .62, .6)) / np.linalg.norm((-.5, .62, .6))
    ice = ramp((96, 160, 196), (150, 210, 232), (210, 244, 252), (255, 255, 255))
    for q in range(len(P) - 1):
        for i in range(n):
            j = (i + 1) % n
            for tri in ((P[q][i], P[q + 1][i], P[q + 1][j]), (P[q][i], P[q + 1][j], P[q][j])):
                nn = np.cross(np.subtract(tri[1], tri[0]), np.subtract(tri[2], tri[0]))
                if np.linalg.norm(nn) < 1e-9:
                    continue
                k = float(np.clip(.5 + .5 * (nn @ key) / np.linalg.norm(nn), 0, 1)) * 3
                c0, c1 = ice[int(k)], ice[min(int(k) + 1, 3)]
                m.add(tri, [(0, 1, 2)], [tuple(c0[t] + (c1[t] - c0[t]) * (k % 1) for t in range(3))])
    for t, h, w in tips:
        if h > .65:                                                                     # the bead sits on the tip, it does not hang over it
            r = 1.12 + .34 * h
            crystal(m, (r * math.cos(t), .52 + h + .04, r * math.sin(t)), .07 + .05 * h, .13 + .05 * h, .12, 5, ice, t)
    piece("Secret", "Splash", m, pivot=(0, 0, 0), kind="glass")

    # a lightning bolt that stopped, 300 studs from the cloud to the ground: it bends at every length, gets thinner downwards, and its branches end in points
    rb, m = np.random.default_rng(9), Mesh()

    def stroke(x, y, wide, foot, lean, depth):
        """a stroke from (x, y) down to `foot`; gives back the places it went through"""
        path, k = [(x, y, 0.0)], 0
        side = 1 if lean >= 0 else -1
        while y > foot + 3:
            k += 1
            drop = rb.uniform(9, 21) * (1 if depth == 0 else .62)
            side = -side if rb.random() < .72 else side
            y = max(foot, y - drop)
            x += side * drop * rb.uniform(.25, .95) + lean * drop
            path.append((x, y, rb.uniform(-3, 3)))
        for i in range(len(path) - 1):
            u0, u1 = i / (len(path) - 1), (i + 1) / (len(path) - 1)
            r0, r1 = (wide * (1 - .62 * u0), wide * (1 - .62 * u1)) if depth == 0 else (wide * (1 - u0) + .08, wide * (1 - u1) + .02)
            a, b = np.array(path[i]), np.array(path[i + 1])
            d = (b - a) / np.linalg.norm(b - a)
            u = np.cross(d, (0, 0, 1.0))
            u /= np.linalg.norm(u)
            v = np.cross(d, u)
            c = lambda t: tuple((np.array((255, 255, 255)) * (1 - t) + np.array((120, 214, 255)) * t).tolist())      # noqa: E731
            ring = [tuple(o + (u * math.cos(g) + v * math.sin(g)) * r) for o, r in ((a, r0), (b, r1)) for g in (math.tau * q / 5 for q in range(5))]
            m.add(ring, [(q, (q + 1) % 5, 5 + (q + 1) % 5, 5 + q) for q in range(5)], [c(.10 + .5 * depth * .5 + .25 * abs(math.cos(math.tau * (q + .5) / 5))) for q in range(5)])
        return path
    trunk = stroke(0, 300, 3.4, 0, -.02, 0)
    off = trunk[-1][0]                                                                  # it comes down on the origin
    for i in (2, 4, 6, 8, 10, 13):
        if i < len(trunk) - 1:
            x, y, _ = trunk[i]
            way = 1 if i % 4 == 0 else -1
            twig = stroke(x, y, 1.5, max(6, y - rb.uniform(46, 96)), way * rb.uniform(.5, .9), 1)
            if len(twig) > 4:
                stroke(twig[2][0], twig[2][1], .8, max(4, twig[2][1] - rb.uniform(18, 34)), -way * .5, 2)
    m.verts = [(x - off, y, z) for x, y, z in m.verts]
    piece("Secret", "Bolt", m, pivot=(0, 0, 0), kind="glow")
    piece("Secret", "Eye", eye(), pivot=(0, 0, 0), kind="glow")


def eye():
    """the eye that opens behind the broken sky: an almond 72 studs wide, a ringed iris and a slit for a pupil"""
    E = {"r": (0, 60, 66), "w": (150, 255, 240), "a": (0, 150, 150), "b": (40, 236, 214), "c": (196, 255, 246), "k": (0, 6, 12)}
    g = Grid(1.5, (-38, -22, -6), (38, 22, 6), E, flat=True)
    u = np.clip(1 - (g.X / 36) ** 2, 0, 1)
    lid = np.where(g.Y > 0, 19 * u ** 0.75, 15 * u ** 0.95)
    r = np.hypot(g.X, g.Y)
    g.add((np.abs(g.Y) < lid) & (np.abs(g.Z) < 2), "r")
    g.add((np.abs(g.Y) < lid) & (np.abs(g.Y) > lid - 2.2) & (np.abs(g.Z) < 3), "w")
    in_ = np.abs(g.Y) < lid - 2.2
    g.add((r < 15.5) & in_ & (np.abs(g.Z) < 3), "a").add((r < 12.5) & in_ & (np.abs(g.Z) < 3), "b")
    spoke = np.abs(((np.arctan2(g.Y, g.X) * 20 / math.tau) % 1) - 0.5) < 0.2
    g.add((r < 12.5) & (r > 7) & spoke & in_ & (np.abs(g.Z) < 3), "c")
    g.add((np.abs(g.X) < 3.4 * np.clip(1 - (g.Y / 14) ** 2, 0, 1)) & in_ & (np.abs(g.Z) < 4.2), "k")
    g.add(((g.X + 6) ** 2 + (g.Y - 6.5) ** 2 < 7) & (np.abs(g.Z) < 4.5), "c")
    return g


def _half(poly, nx, ny, d):
    """the part of a 2-D polygon where nx * x + ny * y <= d"""
    out = []
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        a, b = nx * x0 + ny * y0 - d, nx * x1 + ny * y1 - d
        if a <= 0:
            out.append((x0, y0))
        if (a < 0 < b) or (b < 0 < a):
            t = a / (a - b)
            out.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
    return out


def _fine(poly, step):
    """a point at least every `step` degrees along the outline, so neighbouring panes curve together"""
    out = []
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        n = max(1, int(math.ceil(math.hypot((x1 - x0) * math.cos(math.radians((y0 + y1) / 2)), y1 - y0) / step)))
        out += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
    return out


# ------------------------------------------------------------------------------------------------ Ascended: the stair, six wings

PEARL = ramp((128, 156, 220), (184, 206, 246), (232, 240, 255), (255, 255, 255))
SKYBLUE = ramp((70, 108, 200), (112, 156, 232), (160, 200, 252), (206, 230, 255))
LAPIS = ramp((14, 26, 84), (20, 40, 116), (28, 56, 150), (38, 74, 178))


@world
def Ascended():
    # one flight feather, 104 studs from its root at the origin up to its tip, the same from both sides: a wing is seven of them
    g = Grid(2, (-16, 0, -6), (16, 106, 6), {"a": PEARL, "b": SKYBLUE, "c": ramp((112, 142, 214), (164, 190, 240), (208, 224, 252), (236, 244, 255)), "q": ramp((150, 176, 230), (206, 222, 250), (248, 251, 255), (255, 255, 255))})
    u = np.clip(g.Y / 104, 0, 1)
    ax = np.abs(g.X)
    half = 14 * np.where(u > .78, np.sqrt(np.clip(1 - ((u - .78) / .22) ** 2, 0, 1)), .34 + .66 * np.clip((u - .05) / .5, 0, 1) ** .8)
    saw = (np.floor(g.Y / 2) - np.floor(ax / 2)) % 9                                          # barbs slant up and outward
    split = ((np.abs(g.Y - 58 - ax * .9) < 2.2) & (g.X > 5)) | ((np.abs(g.Y - 80 - ax * .9) < 2.2) & (g.X < -5))
    g.add((ax < half) & (np.abs(g.Z) < 2) & ~split, "a")
    g.paint((saw < 2) & (ax > 3), "c").paint((ax > half - 3.2) & (u > .3), "b").paint(u + ax / 120 > .93, "b")
    g.add((ax < np.where(u < .6, 3, 2)) & (u < .9) & (np.abs(g.Z) < 4), "q")
    piece("Ascended", "Plume", g, pivot=(0, 0, 0))

    # the arm that carries them: along +X from the shoulder at the origin to the wrist, two rows of short round feathers under it
    g = Grid(2, (-10, -26, -10), (76, 16, 10), {"a": PEARL, "b": SKYBLUE, "c": ramp((112, 142, 214), (164, 190, 240), (208, 224, 252), (236, 244, 255))})
    for row, (n, y, ry, z, key) in enumerate(((7, -12, 14, 5, "c"), (8, -5, 10, 7, "a"))):
        for i in range(n):
            x = 2 + i * (66 / (n - 1)) + (4 if row else 0)
            tip = g.ell((x, y + 4 * math.sin(i / (n - 1) * math.pi), 0), (6.4, ry, z))
            g.add(tip, key)
            g.paint(tip & (g.Y < y - ry * .5 + 4 * math.sin(i / (n - 1) * math.pi)), "b", key)
    g.add(g.cap((0, 2, 0), (38, 9, 0), 8, 7, (1, 1, 1.1)) | g.cap((38, 9, 0), (68, 3, 0), 7, 5, (1, 1, 1.1)), "a")
    piece("Ascended", "Covert", g, pivot=(0, 0, 0))

    # a step of the stair: a pearl slab on a pad of block cloud, its top at y 0, and the light that wakes in the joint
    g = Grid(0.4, (-6, -5, -3.6), (6, 0, 3.6), {"a": PEARL, "b": SKYBLUE, "w": ramp((132, 160, 222), (184, 206, 246), (228, 238, 255), (255, 255, 255))})
    slab = (np.abs(g.X) < 5) & (np.abs(g.Z) < 2.8) & ~((np.abs(g.X) > 4.4) & (np.abs(g.Z) > 2.2))
    for c, r in (((-3, -2.6, 0), (2.4, 1.6, 2.4)), ((0.4, -3, .2), (2.8, 1.9, 2.8)), ((3.2, -2.5, -.2), (2.1, 1.4, 2.2)), ((-.8, -2.3, 1.4), (2, 1, 1.6))):
        g.add(g.ell(c, r), "w")
    g.cut(g.Y > -1.6).add(slab & (g.Y > -1.2), "a").paint((np.abs(g.X) > 3.8) | (np.abs(g.Z) > 1.8), "b", "a")
    piece("Ascended", "Step", g, pivot=(0, 0, 0))
    g = Grid(0.4, (-6, -2, -3.6), (6, 0, 3.6), {"a": ramp(*[(150, 224, 255)] * 4)}, flat=True)
    g.add((np.abs(g.X) < 5.2) & (np.abs(g.Z) < 3) & (g.Y < -1.2) & (g.Y > -1.6), "a")
    piece("Ascended", "StepGlow", g, pivot=(0, 0, 0), kind="glow")

    # the terrace above the clouds: a round floor of lapis, dark enough for a white pet, six wings of pearl let into it
    g = Grid(1, (-43, -4, -43), (43, 0, 43), {"d": LAPIS, "e": ramp((12, 22, 74), (16, 34, 104), (23, 47, 134), (32, 64, 162)), "p": PEARL, "b": SKYBLUE}, ao=0)
    r, th = np.hypot(g.X, g.Z), np.degrees(np.arctan2(g.X, -g.Z))
    g.add(r < 42.5, "d").speckle("d", "e", .42, 7, 6)
    for a in range(6):
        for k, (lean, r0, r1, wide) in enumerate(((0, 12, 36, 2.6), (13, 13, 32, 2.2), (-13, 13, 32, 2.2), (24, 14, 27, 1.8), (-24, 14, 27, 1.8))):   # five feathers a wing
            t = math.radians(a * 60 + lean)
            along, across = g.X * math.sin(t) - g.Z * math.cos(t), np.abs(g.X * math.cos(t) + g.Z * math.sin(t))
            v = np.clip((along - r0) / (r1 - r0), 0, 1)
            g.paint((along > r0) & (along < r1) & (across < wide * np.where(v > .7, np.sqrt(np.clip(1 - ((v - .7) / .3) ** 2, 0, 1)), .35 + .65 * v / .7)), "p" if k % 2 == 0 or k == 0 else "b")
    g.paint((r > 8.6) & (r < 10), "p").paint(r > 38.6, "p").paint((r > 40.2), "b").paint((r > 37) & (r < 37.9), "b")
    piece("Ascended", "Terrace", g, pivot=(0, 0, 0))

    # the block cloud it lies on, hollow where nobody looks
    g = Grid(3, (-63, -51, -63), (63, 3, 63), {"a": PEARL, "b": ramp((104, 134, 208), (156, 184, 238), (210, 226, 253), (246, 250, 255))})
    rng = np.random.default_rng(41)
    for i in range(17):
        t, big = math.tau * i / 17, rng.uniform(11, 17)
        q = rng.uniform(40, 45)
        g.add(g.ell((q * math.sin(t), -5 - big * .62, q * math.cos(t)), (big, big * .8, big)), "ab"[i % 2])
    for i in range(12):
        t, q, big = i * 2.4, 8 + i * 2.2, rng.uniform(13, 19)
        g.add(g.ell((q * math.sin(t), -20 - big * .5 - (30 - q) * .3, q * math.cos(t)), (big, big * .9, big)), "ab"[i % 2])
    r = np.hypot(g.X, g.Z)
    g.add((r < 40) & (g.Y < -3) & (g.Y > -20), "a").cut((g.Y > -3)).cut((r < 30) & (g.Y < -6) & (g.Y > -18))
    piece("Ascended", "TerraceCloud", g, pivot=(0, 0, 0))


# ------------------------------------------------------------------------------------------------ Primordial: the first fire

def hexagon(m, c, r, y0, y1, turn, tone, bevel):
    """a six-sided block of stone from y0 to y1 with its edges broken off; tone = [bottom, side, edge, top]"""
    v, f, k = [], [], []
    for y, q in ((y0, r - bevel), (y0 + bevel, r), (y1 - bevel, r), (y1, r - bevel)):
        v += [(c[0] + q * math.cos(turn + math.tau * i / 6), y, c[1] + q * math.sin(turn + math.tau * i / 6)) for i in range(6)]
    for ring in range(3):
        for i in range(6):
            j = (i + 1) % 6
            f.append((ring * 6 + i, ring * 6 + 6 + i, ring * 6 + 6 + j, ring * 6 + j))
            lit = 0.5 + 0.5 * math.cos(turn + math.tau * (i + .5) / 6 - 2.2)
            k.append(tone[2] if ring == 2 else tone[0] if ring == 0 else S.clampc(S.mix(tone[0], tone[1], .35 + .65 * lit), hi=255))
    f += [tuple(18 + i for i in range(5, -1, -1)), tuple(range(6))]
    k += [tone[3], tone[0]]
    m.add(v, f, k)


@world
def Primordial():
    rng = np.random.default_rng(51)

    def basalt(k):
        t = rng.uniform(.86, 1.12) * k
        return [S.clampc(tuple(x * t for x in c), hi=255) for c in ((20, 15, 22), (54, 44, 56), (112, 94, 104), (74, 62, 74))]

    # the ground: the heads of black columns, a floor of six-sided stones; level where the two stand, worn uneven further out
    m = Mesh()
    R = 6.0
    for i in range(-9, 10):
        for j in range(-9, 10):
            x, z = R * 1.5 * i, R * math.sqrt(3) * (j + (i % 2) / 2)
            d = math.hypot(x, z)
            if d < 78:
                h = 0 if d < 26 else -.7 * rng.integers(0, 4) if z > 0 else .7 * rng.integers(-2, 2 + int(d / 26))
                hexagon(m, (x, z), R - .22, -9, h, 0, basalt(1), .5)
    piece("Primordial", "Ground", m, pivot=(0, 0, 0))

    # standing columns in bundles, as basalt breaks: drums on drums, and the fire that shows in the joints between them
    for name, group in {"ColumnA": ((0, 0, 11, 124), (17, -8, 9.5, 96), (-16, -6, 10, 78), (4, 17, 9, 52), (-13, 13, 8, 30)),
                        "ColumnB": ((0, 0, 12, 158), (-19, 3, 10, 112), (15, 13, 9, 62), (-6, 19, 8.5, 38)),
                        "ColumnC": ((0, 0, 10.5, 86), (15, 9, 9, 58), (-14, 9, 9, 40))}.items():
        m, hot = Mesh(), Mesh()
        for x, z, r, high in group:
            y, turn = -6.0, rng.uniform(0, 1)
            while y < high - 1:
                top = min(high, y + rng.uniform(17, 27))
                top = high if high - top < 9 else top
                dx, dz = rng.uniform(-.5, .5, 2)
                hexagon(m, (x + dx, z + dz), r * rng.uniform(.95, 1.03), y, top, turn, basalt(1.05), 1.5)
                if top < high:
                    hexagon(hot, (x, z), r * .93, top - 1.1, top + 1.1, turn, [(255, 120, 26), (255, 150, 40), (255, 190, 80), (255, 210, 110)], .2)
                y = top
            hexagon(hot, (x, z), r * .62, high - 1, high + .5, turn, [(255, 110, 24), (255, 130, 32), (255, 190, 80), (255, 226, 140)], .3)
        piece("Primordial", name, m, pivot=(0, 0, 0))
        piece("Primordial", name + "Glow", hot, pivot=(0, 0, 0), kind="glow")

    # the two stones he strikes: flint, broken in shells round a pale worn rind. Each is held by its blunt end (the origin); the edge that strikes is at +Y
    def flint(seed, long, wide, thick, bend):
        rn = np.random.default_rng(seed)
        m, rows, sides = Mesh(), [], 7
        for t, k in ((-.30, .52), (-.12, .92), (.22, 1.0), (.58, .90), (.84, .62), (1.0, .26)):
            ring = []
            for q in range(sides):
                a = math.tau * (q + .75 * rn.uniform(-.5, .5) + .3 * len(rows)) / sides          # each break lies askew to the one under it
                keen = 1 - .42 * max(0, t) * abs(math.sin(a))                                  # it thins out to an edge
                ring.append((wide * k * math.cos(a) * rn.uniform(.66, 1.2) + bend * t * t, long * (t + .07 * rn.uniform(-1, 1)), thick * k * keen * math.sin(a) * rn.uniform(.6, 1.2)))
            rows.append(ring)
        light_ = np.array((-.45, .62, .64)) / np.linalg.norm((-.45, .62, .64))
        def tri(a, b, c, rind):
            n = np.cross(np.subtract(b, a), np.subtract(c, a))
            n = n / max(np.linalg.norm(n), 1e-9)
            mid = np.mean((a, b, c), 0)
            if n @ (mid - np.array((bend * .1, mid[1] * .9, 0))) < 0:
                a, c, n = c, a, -n
            k = float(np.clip(.5 + .5 * (n @ light_) + rn.uniform(-.12, .12), 0, 1)) ** 2
            lo, hi = ((104, 92, 84), (246, 232, 206)) if rind else ((22, 22, 40), (190, 202, 236))
            m.add([tuple(a), tuple(b), tuple(c)], [(0, 1, 2)], [tuple(lo[i] + (hi[i] - lo[i]) * k for i in range(3))])
        for r in range(len(rows) - 1):
            for q in range(sides):
                p, s_ = (q + 1) % sides, (r + q) % 2
                a, b, c, d = rows[r][q], rows[r][p], rows[r + 1][p], rows[r + 1][q]
                rind = r < 1 or (r == 1 and q < 4) or (r == 2 and q in (1, 2))      # what is left of its chalky skin, on one side
                for f in (((a, b, c), (a, c, d)) if s_ else ((a, b, d), (b, c, d))):
                    tri(*f, rind)
        for ring in (rows[0], rows[-1]):
            c = tuple(np.mean(ring, 0))
            for q in range(sides):
                tri(ring[q], ring[(q + 1) % sides], c, ring is rows[0])
        return m
    piece("Primordial", "FlintA", flint(3, 1.45, .56, .40, .16), pivot=(0, 0, 0))
    piece("Primordial", "FlintB", flint(8, 1.20, .62, .44, -.10), pivot=(0, 0, 0))

    # the edge of the cave they stand in: a ring of broken basalt with a wide mouth. Blue light comes in at the mouth and lies on every edge that looks that way
    rn, m = np.random.default_rng(77), Mesh()
    glow = np.array((0, 34, -150.0))
    for lane, (dist, n, high0, r0) in enumerate(((150, 46, 74, 11), (133, 40, 38, 9.5), (118, 26, 13, 7))):
        for i in range(n):
            a = -math.pi / 2 + math.tau * (i + .5 * (lane % 2)) / n + rn.uniform(-.02, .02)
            x, z = dist * math.cos(a) * rn.uniform(.96, 1.04), dist * math.sin(a) * rn.uniform(.96, 1.04)
            off = abs((a + math.pi / 2 + math.pi) % math.tau - math.pi)                         # 0 = the middle of the mouth
            if off > 2.5 and lane:
                continue
            open_ = float(np.clip((off - .14) / .42, 0, 1))
            h = (4 + (high0 - 4) * open_ ** 1.3) * rn.uniform(.72, 1.22)
            r = r0 * rn.uniform(.84, 1.2)
            turn, lean = rn.uniform(0, 1), rn.uniform(-.05, .05)
            ring = lambda y, k: [(x + lean * (y + 9) + r * k * math.cos(turn + math.tau * q / 6), y + (rn.uniform(-1.5, 1.5) if y > 0 else 0), z + r * k * math.sin(turn + math.tau * q / 6)) for q in range(6)]      # noqa: E731, B023
            low, top, cap = ring(-9, 1), ring(h - 2, 1), ring(h, .8)
            near = float(np.clip(1.25 - np.hypot(x - glow[0], z - glow[2]) / 210, .12, 1))
            v = low + top + cap
            f, c = [(12, 17, 16, 15, 14, 13)], [tuple(np.array((58, 70, 124)) * (.45 + .8 * near))]
            for q in range(6):
                p = (q + 1) % 6
                mid = np.mean((v[6 + q], v[6 + p]), 0)
                out = np.array((mid[0] - x, 0, mid[2] - z))
                out /= np.linalg.norm(out)
                way = glow - mid
                lit = max(0, float(out @ (way / np.linalg.norm(way)))) * near
                wall = np.array((22, 22, 40)) * (1 + .5 * rn.random()) + np.array((44, 62, 128)) * lit
                f += [(q, 6 + q, 6 + p, p), (6 + q, 12 + q, 12 + p, 6 + p)]
                c += [tuple(wall), tuple(np.clip(wall * 1.7 + np.array((14, 20, 44)) * near, 0, 255))]
            m.add(v, f, c)
    piece("Primordial", "CaveRim", m, pivot=(0, 0, 0))

    # the first ember: a coal of small blocks, white hot inside, a crust that has already gone dark in places
    g = Grid(0.16, (-.9, -.8, -.9), (.9, .8, .9), {"a": ramp(*[(255, 132, 30)] * 4), "b": ramp(*[(255, 220, 120)] * 4), "k": ramp(*[(150, 36, 12)] * 4)}, flat=True)
    n = noise2(tuple(g.n), 3, 7)
    g.add(((g.X / .8) ** 2 + (g.Y / .66) ** 2 + (g.Z / .76) ** 2) < .72 + .5 * n, "a")
    g.paint(n > .56, "b").paint(n < .34, "k")
    piece("Primordial", "EmberGlow", g, pivot=(0, 0, 0), kind="glow")

    # the first fire, 210 studs: tongues of blocks that wind round each other, so that turning it makes it climb
    g = Grid(3, (-39, 0, -39), (39, 213, 39), {"w": ramp(*[(255, 244, 196)] * 4), "y": ramp(*[(255, 204, 84)] * 4), "o": ramp(*[(255, 132, 28)] * 4), "r": ramp(*[(224, 58, 16)] * 4), "k": ramp(*[(142, 20, 14)] * 4)}, flat=True)
    r, th, u = np.hypot(g.X, g.Z), np.arctan2(g.Z, g.X), g.Y / 210
    n = noise2(tuple(g.n), 5, 9)
    body = 27 * (.66 + 1.0 * u + .5 * np.exp(-u * 14)) * np.clip(1 - u, 0, 1) ** .75 * (1 + .55 * np.sin(3 * th + g.Y / 15) * np.clip(.4 + u, 0, 1)) + 5 * (n - .5)
    g.add((r < body) & (u < 1), "o")
    for i in range(5):                                                                       # shorter tongues lick up round its foot
        t, high = math.tau * i / 5 + .4, (64, 92, 48, 80, 56)[i]
        for a, b, q0, q1, ra, rb in ((0, .55, 21, 29, 9, 7), (.55, 1, 29, 25, 7, 1)):
            p = [(q * math.cos(t + s * .5), high * s, q * math.sin(t + s * .5)) for s, q in ((a, q0), (b, q1))]
            g.add(g.cap(p[0], p[1], ra, rb), "o")
    heat = u + .34 * (r / 30) + .5 * (n - .5)
    g.paint(heat < .3, "w").paint((heat >= .3) & (heat < .5), "y").paint((heat > .8) & (heat <= 1.02), "r").paint(heat > 1.02, "k")
    for i in range(15):                                                                      # flecks that have torn loose
        t, y = i * 2.4, 110 + i * 6.4
        q = 30 * (1 - (y - 90) / 190) + 9
        g.add(g.ell((q * math.cos(t), y, q * math.sin(t)), (3 + i % 3, 5 + i % 4, 3 + i % 3)), "yor"[i % 3])
    g.cut(r < np.minimum(body - 9, 14))
    piece("Primordial", "FireGlow", g, pivot=(0, 0, 0), kind="glow")


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    names = [n for n in REG if n in args] or list(REG)
    S.new_scene()
    os.makedirs(QA, exist_ok=True)
    for n in names:
        REG[n]()
        K.export(n)
        for o in list(K.bpy.context.scene.objects):
            K.bpy.data.objects.remove(o)
        if "sheet" in args:
            K.sheet(n, os.path.join(QA, n + ".png"), cols=4 if len(K.WORLDS[n]) > 3 else len(K.WORLDS[n]))


if __name__ == "__main__":
    main()
