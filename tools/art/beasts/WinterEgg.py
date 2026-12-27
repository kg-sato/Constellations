"""WinterEgg: the egg of Frostfall. Carved night-blue ice in frosted silver, star signs round its belly, a light that shines through every crack, in a nest
of snow, holly and fir. It is made to burst: Body (nest and lower cup) stays, ShellA, ShellB, ShellC, ShellD are closed pieces that hinge at their lower
edge (their pivot) and can fly off, CoreGlow is the light inside, Star floats over the top.
MOVE: it falls, sits, rocks (Body 6 degrees, three times, each time a crack more: the shells open by 3 degrees); then the light flares and the four shells turn
outward about their hinges by 80 degrees while they fly away, spin and shrink; Star shoots up; CoreGlow grows and fades.
EFFECT: CoreGlow and all glow parts take the colour of the rarity; rays of light through the cracks from Core; at the burst a ring of snow blocks, silver chips and
holly leaves flies outward from Core, white flakes sink afterwards. Spots: Core, Top, ShellA to ShellD (the middle of each piece)."""
import math

import numpy as np

import beast_facets as F
from beast_facets import loft, mix
from beasts import _gear as G, _hair as H, _ice as I, _insect, _moon

WHITE, PALE, SKY = (252, 254, 255), (198, 228, 250), (104, 172, 240)
BLUE, DEEP, NIGHT = (44, 96, 200), (30, 52, 146), (20, 26, 84)
LIGHT = (150, 240, 255)
SHELL = [(0, NIGHT), (.25, DEEP), (.50, BLUE), (.72, SKY), (.88, PALE), (1, WHITE)]
SILVER = [(0, (78, 92, 136)), (.5, (166, 182, 216)), (1, (246, 250, 255))]
LEAF = [(0, (14, 78, 58)), (.6, (34, 132, 76)), (1, (110, 196, 110))]
RED = (222, 36, 52)
N = 4
Z0, Z1 = 1.05, 8.2                                          # where the egg begins (deep in its nest) and ends


def wide(z):
    """half its width at a height: an egg, fattest below the middle"""
    t = np.clip((np.asarray(z, float) - Z0) / (Z1 - Z0), 0, 1)
    return 2.62 * np.sin(math.pi * t ** .80) ** .62 * (1 - .16 * t)


def at(a, z, out=0.0):
    r = wide(z) + out
    return np.stack([np.sin(a) * r, -np.cos(a) * r, np.broadcast_to(z, np.shape(a)) * 1.0], -1)


def normal(a, z):
    slope = float(wide(z + .05) - wide(z - .05)) / .1
    return H.unit((math.sin(a), -math.cos(a), -slope))


def crack(a):
    """the height of the jagged line round the egg"""
    return 3.10 + .34 * np.where(np.round(np.asarray(a) / (math.pi / 8)).astype(int) % 2, 1, -1)


def ice(c, n):
    """frost lies on its shoulders, the night is at its foot; every facet its own step"""
    k = np.clip(.10 + .52 * (c[:, 2] - Z0) / (Z1 - Z0) + .34 * np.clip(n[:, 2], -.4, 1) + .26 * (I.chance(n) - .5), 0, 1)
    return F.ramp(SHELL, k)


def piece(k):
    """one of the four upper pieces as a closed plate; its edges are jagged and fit into its neighbours"""
    cols, rows = 5, 7
    grid = np.zeros((rows, cols, 3))
    for i in range(rows):
        v = i / (rows - 1)
        jag = .10 * (1 if i % 2 else -1) * (0 < i < rows - 1)
        a0, a1 = (k - .5) * math.pi / 2 + jag + .042, (k + .5) * math.pi / 2 + jag - .042
        a = np.linspace(a0, a1, cols)
        z = (crack(a) + .11) * (1 - v) + (Z1 - .10) * v
        grid[i] = at(a, z)
    grid[-1] = grid[-1] * (1, 1, 0) + (0, 0, Z1 - .04)
    return F.bare([_insect.sheet(grid[::-1], .24)]).paint(ice)


def leaf(root, way, up, size):
    """a holly leaf: a midrib, a jagged edge, folded a little"""
    d = H.unit(way)
    n = H.unit(np.array(up, float) - d * (np.array(up, float) @ d))
    s, o = np.cross(d, n), np.array(root, float)
    rows = []
    for u, w in ((0, .05), (.18, .30), (.32, .17), (.50, .36), (.64, .18), (.80, .24), (1, 0)):
        p = o + d * u * size + n * .22 * size * math.sin(u * math.pi)
        rows.append([p + s * w * size - n * .08 * size * (w > .2), p + n * .05 * size, p - s * w * size - n * .08 * size * (w > .2), p - n * .05 * size] if w else [p])
    return G.solid(rows, lambda i, k: G.ink(LEAF, .30 + .10 * i + (.18 if k in (0, 3) else 0)))


def build(name="WinterEgg", nest=True):
    """nest = False: the light egg for rows of three and ten (WinterEggSmall), with the same parts, hinges and front"""
    b = F.Beast(name, "Secret", 8.0, 7.5 if nest else 6.4)
    b.part("Body", None, "part", "breathe", (0, 0, 1.2))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)

    # ---- the light inside, seen through all cracks
    b.part("Core", "Body", "part", "pulse", (0, 0, 4.2))
    b.part("CoreGlow", "Core", "glow", glow=LIGHT)
    z = np.linspace(Z0 + .5, Z1 - .5, 8 if nest else 6)
    b.solid("CoreGlow", [loft([(0, 0, q) for q in z], [float(wide(q)) - .135 for q in z], 16 if nest else 10, (0, 1, 0))], LIGHT)

    # ---- the cup: the lower part of the egg, with star signs and claws of silver
    a = np.arange(17) * math.pi / 8
    rows = [at(a, crack(a) - .07), at(a, np.full(17, 2.45)), at(a, np.full(17, 1.85)), at(a, np.full(17, 1.35)), at(a, np.full(17, Z0 + .06))]
    cup = F.bare([_insect.sheet(np.array(rows), .24)]).paint(ice)
    for k in range(8 if nest else 2):                       # our own star signs burn round its belly
        q = (k + .5) * math.pi / 4 if nest else (.5, -.5)[k] * math.pi / 4
        p, n = at(np.array(q), 2.32), normal(q, 2.32)
        for line in G.SIGNS[("star", "moon", "drop", "eye")[k % 4 if nest else k * 3]]:
            b.put("BodyGlow", cup.inlay(F.stroke(tuple(p), tuple(-n), np.array(line) * .86, np.full(len(line), .085), deep=.6), LIGHT, .04, False), studs=False)
    b.put("Body", cup)
    for k in range(N):                                      # four claws of silver hold it, up to the crack
        q = (k + .5) * math.pi / 2
        c = [at(np.array(q), z_, .10) for z_ in (1.15, 1.7, 2.3, 2.95)]
        b.put("Body", G.horn(c, .30, SILVER, 0, up=normal(q, 2.2), keel=.5, flat=.6), *([G.place(G.jewel(.26, SKY, SILVER, LIGHT), at(np.array(q), 1.78, .30), normal(q, 1.8))] if nest else []), studs=False)

    # ---- the four shells: a silver frame with a flake of ice on each, bands of silver, frost on top
    for k, tag in enumerate("ABCD"):
        name, q = "Shell" + tag, k * math.pi / 2
        b.part(name, "Body", "part", "follow", tuple(at(np.array(q), 3.05)))
        b.part(name + "Glow", name, "glow", glow=LIGHT)
        shell = piece(k)
        for e in (-.50, .50):                               # small stars of light set in the ice
            n = normal(q + e, 4.35)
            b.solid(name + "Glow", [F.gem(at(np.array(q + e), 4.35, .06), n, 4, .36, .10, .16)], LIGHT)
        b.put(name, shell)
        p, n = at(np.array(q), 5.0, .10), normal(q, 5.0)
        frame = G.place(G.plaque([(0, 1.30), (.52, .62), (.80, 0), (.52, -.72), (0, -1.36), (-.52, -.72), (-.80, 0), (-.52, .62)], SILVER, SHELL, .11, .16, .14, .05, .50), p, n)
        star = F.bare([F.gem(p + n * .20, n, 6, .62, .17, .14)])
        star.c = [np.array(mix(PALE, WHITE, .5 + .5 * F.normal(t)[2]), float) for t in star.q]
        b.put(name, frame, star, studs=False)
        b.solid(name + "Glow", [F.gem(p + n * .32, n, 4, .20, .10, .10, roll=45)], LIGHT)
        for z_, w, h in ((6.55, .19, .13), (7.12, .13, .10)):    # two bands round the shoulder, each cut at the edge of its piece
            t = np.linspace(q - .70, q + .70, 6)
            rows = [[at(np.array(u), z_ + e * w, o) for e, o in ((-1, .06), (-1, .06 + h), (1, .06 + h), (1, .06))] for u in t]
            b.put(name, G.solid(rows, lambda i, j: G.ink(SILVER, (.35, .85, .95, .3)[j], 1 - .05 * (i % 2))), studs=False)
        for e in (-.42, 0, .42) if nest else ():            # frost that ran down from the top
            c = at(np.array(q + e), 6.35, .08)
            b.put(name, G.fin(c, normal(q + e, 5.8) * .10 + (0, 0, -1), np.cross(normal(q + e, 6), (0, 0, 1)), .72 if e else 1.0, .17, [(0, WHITE), (1, PALE)], thick=.6), studs=False)
        b.spot(name, p, name)
    b.part("Star", "Body", "part", "float", (0, 0, Z1 + .75))
    b.part("StarGlow", "Star", "glow", glow=LIGHT)
    b.solid("Star", [F.gem((0, 0, Z1 + .85), (0, -1, 0), 6, .74, .20, .17)], lambda c, n: G.A([G.ink(SILVER, .5 + .5 * k) for k in n[:, 2]]))
    b.solid("StarGlow", [F.gem((0, 0, Z1 + .85), (0, -1, 0), 6, .34, .16, .25, roll=30)], LIGHT)

    b.spot("Core", (0, 0, 4.2), "CoreGlow")
    b.spot("Top", (0, 0, Z1), "Body")
    if not nest:                                            # it stands on a foot of silver
        b.solid("Body", [loft([(0, 0, .86), (0, 0, 1.0), (0, 0, 1.30)], [1.05, 1.12, .80], 8, (0, 1, 0))], lambda c, n: G.A([G.ink(SILVER, .45 + .5 * k) for k in n[:, 2]]))
        return b

    # ---- the nest: drifts of snow, holly with berries, crystals behind
    snow = lambda c, n: mix((170, 196, 236), WHITE, np.clip(.45 + .75 * n[:, 2], 0, 1))                         # noqa: E731
    g = np.random.default_rng(5)
    b.put("Body", F.bare([loft([(0, 0, 0), (0, 0, .45), (0, 0, 1.05), (0, 0, 1.30)], [3.30, 3.42, 2.75, 1.7], 14, (0, 1, 0))]).paint(snow))
    for i in range(11):
        q = 2 * math.pi * i / 11
        r = g.uniform(.62, .98)
        b.put("Body", F.bare([_moon.boulder((math.sin(q) * 2.95, -math.cos(q) * 2.95, .62 + .18 * (i % 2)), (r, r * .85, r * .62), 20 + i, 13, .62, (0, 0, math.degrees(q)))]).paint(snow))
    for i, q in enumerate(np.radians((-24, 28, 82, 150, 212, 292))):
        d = np.array((math.sin(q), -math.cos(q), 0))
        s = np.array((math.cos(q), math.sin(q), 0))
        o = d * 3.05 + (0, 0, 1.32)
        for e in (-1, 1):
            b.put("Body", leaf(o + s * e * .08, s * e + d * .35 + (0, 0, .22), (0, 0, 1), 1.35 - .15 * (i % 2)), studs=False)
        b.put("Body", leaf(o, d + (0, 0, -.12), (0, 0, 1), 1.05), studs=False)
        for x, y, z_ in ((-.17, .10, .20), (.17, .10, .20), (0, .30, .14)):
            p = o + s * x + d * y + (0, 0, z_)
            b.solid("Body", [loft([p + (0, 0, h * .20) for h in (-1, -.45, .45, 1)], [.09, .19, .19, .08], 6, (0, 1, 0))], lambda c, n: mix((140, 14, 34), (255, 96, 92), .45 + .55 * n[:, 2]))
    for q, big, seed in ((205, 1.9, 3), (128, 1.35, 8), (-62, 1.15, 6)):
        t = math.radians(q)
        rock, shine = G.split(G.crystals((math.sin(t) * 2.75, -math.cos(t) * 2.75, .9), (math.sin(t) * .55, -math.cos(t) * .55, 1), big, SHELL, 5, light=LIGHT, seed=seed), LIGHT)
        b.put("Body", rock, studs=False)
        b.put("BodyGlow", shine, studs=False)
    return b
