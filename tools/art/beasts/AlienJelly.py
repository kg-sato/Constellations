"""AlienJelly (Legendary): the brain of another world. A glowing brain floats in a dome of glass over a wavy skirt; three eyes under a
brow of steel, seven tentacles that end in scythes.
MOVE: 0 to .5 s it sinks and folds its tentacles in (they turn 25 degrees about their roots towards the middle); .5 to .8 s they snap outward and the
body shoots up by a third of its height; .8 to 2.0 s it sinks back slowly, the tentacles trail behind by a tenth of a second each.
EFFECT: at .5 s three rings of acid green light leave from Under, one after another (.12 s apart), growing to twice its width and thinning out;
the gaps of the brain (BodyGlow) flash once and the three eyes (Eye) burn for .4 s."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, horn, hull, loft, mix, ramp, window
from beasts import _gear as G, _hair as H, _insect, _moon

BRAIN, FOLD, PALE = (126, 240, 66), (44, 168, 66), (214, 255, 150)
ARMOUR, EDGE, DEEP = (28, 74, 104), (74, 158, 186), (14, 34, 60)
CYAN, BLADE = (60, 220, 250), (240, 252, 255)
LIGHT = (190, 255, 60)
STEEL = [(0, DEEP), (.45, ARMOUR), (.8, EDGE), (1, (206, 246, 255))]
TRIM = [(0, (30, 130, 170)), (.5, CYAN), (1, (220, 252, 255))]


def plate(c, n):
    return mix(mix(ARMOUR, EDGE, np.clip(n[:, 2], 0, 1) * .75), DEEP, np.clip(-n[:, 2], 0, 1) * .8)


def shell(rows, a0, a1, cols, thick=.16):
    """a curved plate round the dome: rows = (radius, height, how far the middle is pushed out), a0 to a1 = degrees from the front"""
    grid = []
    for r, z, out in rows:
        line = []
        for q in np.linspace(-1, 1, cols):
            a = math.radians((a0 + a1) / 2 + q * (a1 - a0) / 2)
            e = r + out * (1 - q * q)
            line.append((math.sin(a) * e, -math.cos(a) * e, z))
        grid.append(line)
    return _insect.sheet(grid, thick)


def tentacle(b, i, angle, reach, rise, r0, swing):
    """one tentacle: it bulges out, swings through and ends in a scythe; blades along its outer side"""
    d, s = np.array((math.sin(math.radians(angle)), -math.cos(math.radians(angle)), 0)), np.array((math.cos(math.radians(angle)), math.sin(math.radians(angle)), 0))
    name = "Tentacle%d" % i
    root = d * 1.02 + (0, 0, 3.55)
    b.part(name, "Body", "part", "wave", tuple(root))
    line = curve([root + (0, 0, .25), root + d * .75 * reach + (0, 0, -.55), root + d * 1.25 * reach + s * swing * .3 + (0, 0, -1.45), root + d * 1.0 * reach + s * swing * .8 + (0, 0, -2.25), root + d * 1.45 * reach + s * swing + (0, 0, -2.75 + rise)], 9)
    r = np.linspace(r0, r0 * .36, 10)
    tone = lambda c, n: ramp([(0, FOLD), (.35, BRAIN), (.75, (60, 214, 190)), (1, CYAN)], np.linalg.norm(c - line[0], axis=1) / 3.6) * (1 + .10 * n[:, 2:])      # noqa: E731
    b.put(name, F.skin([loft(line, [(q, q * .86) for q in r], 7, s)], 120, .05, 1).paint(tone))
    for k, q in ((1, .78), (2, .46), (4, .66), (6, .44)):             # blades outside, suckers inside
        p, t, _ = F.along(line, k)
        out = np.cross(s, t)
        out = out if out @ d > 0 else -out
        b.put(name, G.fin(p + out * r[k] * .72, out + t * .55, t, q, q * .34, STEEL), studs=False)
        if q < .7:
            c = p - out * r[k] * .84
            b.put(name, G.place(G.stone(r[k] * .52, PALE, 6, .30), c, -out), studs=False)
    e, t, _ = F.along(line, 9)
    out = np.cross(s, t)
    out = out if out @ d > 0 else -out
    # the scythe: a wide blade with a ridge, hooked
    k = .92 + .24 * abs(rise)
    b.solid(name, [loft([e - t * .22, e + t * .10, e + t * .62 * k + out * .24 * k, e + t * 1.16 * k + out * .10, e + t * 1.52 * k - out * .30 * k, e + t * 1.62 * k - out * .78 * k], [(.10, .12), (.24 * k, .13), (.24 * k, .10), (.18 * k, .07), (.10 * k, .05), 0], 4, s, 0)],
            lambda c, n: mix(BLADE, (150, 206, 236), np.clip(.5 - .5 * n[:, 2], 0, 1)))
    b.solid(name, [F.loft([e - t * .30, e - t * .02], [r[9] * 1.55, r[9] * 1.35], 6, s)], plate)


def build():
    b = F.Beast("AlienJelly", "Legendary", 7.0, 7.4)
    b.part("Body", None, "part", "pulse", (0, 0, 4.6))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    b.part("BodyFace", "Body", "face")

    # ---- the brain: two halves in thick folds, light in the gaps between them; it floats inside the dome
    core = F.skin([*both(blob((.50, .10, 5.42), (.80, 1.22, 1.02), (0, 8, 0))), blob((0, .1, 4.95), (1.0, 1.1, .6))], 170, .07, 3, True)
    rng = np.random.default_rng(4)
    seeds = []
    for s in (1, -1):
        for y in np.linspace(-1.0, 1.2, 4):
            for a, z in ((.32, 6.30), (.90, 5.98), (1.25, 5.30)):
                j = rng.uniform(-.12, .12, 3)
                seeds.append((s * (a + abs(j[0])), y * (1 - .10 * (a > 1.1)) + j[1], z - .14 * y * y + j[2]))
    fold = lambda i, c, n: mix(mix(BRAIN, FOLD, .75 * (.5 + .5 * math.sin(i * 2.1))), PALE, max(0, n[2]) * .45)      # noqa: E731
    b.put("Body", core.plates(seeds, fold, .13, .14, .6))
    b.put("BodyGlow", core)

    # ---- the dome of glass: clear panes between thin ribs, a rim, a few hard reflections (the game file knows no see-through parts)
    MID, WIDE, HIGH = np.array((0, .1, 4.40)), 2.12, 2.62
    dome = lambda a, h, k=1.0: MID + np.array((math.sin(a) * math.cos(h) * WIDE, -math.cos(a) * math.cos(h) * WIDE, math.sin(h) * HIGH)) * k      # noqa: E731
    glass = lambda c, n: mix((150, 226, 250), (246, 254, 255), np.clip(.35 + .5 * n[:, 2] + .12 * (c[:, 2] - 5.5), 0, 1))        # noqa: E731
    for i in range(8):
        a = math.radians(22.5 + 45 * i)
        b.solid("Body", [loft([dome(a, h) for h in np.linspace(.02, 1.50, 6)], [(.075, .055)] * 6, 4, (math.sin(a), -math.cos(a), .02), 0)], glass)
    b.solid("Body", [_moon.ring(MID + (0, 0, math.sin(.78) * HIGH), (0, 0, 1), math.cos(.78) * WIDE, .05, 16, 1.2)], glass)
    for a0, a1, h0, h1 in ((-37, -16, .84, 1.20), (-41, -33, .22, .72), (150, 172, .84, 1.16), (102, 108, .20, .70)):        # reflections
        b.solid("Body", [_insect.sheet([[dome(math.radians(a), h, 1.02) for a in np.linspace(a0, a1, 3)] for h in np.linspace(h0, h1, 3)], .05)], BLADE)
    b.put("Body", G.place(G.jewel(.24, LIGHT, TRIM, LIGHT), MID + (0, 0, HIGH + .02), (0, 0, 1)), studs=False)
    b.solid("Body", [loft([MID + (0, 0, z) for z in (-.10, .06, .16)], [2.06, 2.06, 1.3], 16, (0, 1, 0))], (22, 62, 88))       # the dish the brain floats over
    b.solid("BodyGlow", [loft([MID + (0, 0, z) for z in (.12, .20)], [1.05, .90], 10, (0, 1, 0))], LIGHT)
    b.solid("Body", [loft([MID + (0, 0, -.20), MID + (0, 0, -.04), MID + (0, 0, .10)], [2.20, 2.30, 2.18], 16, (0, 1, 0))], lambda c, n: G.ink(TRIM, .5) * (.84 + .16 * n[:, 2:]))

    # ---- the skirt: one soft sheet round it, its hem in eight waves
    rows = []
    for r, z, w in ((2.16, 4.30, 0), (2.62, 3.98, .05), (2.86, 3.52, .16), (2.92, 3.06, .34)):
        rows.append([(math.sin(a) * (r + w * .55 * math.cos(8 * a)), .1 - math.cos(a) * (r + w * .55 * math.cos(8 * a)), z - w * .85 * math.cos(8 * a)) for a in np.linspace(0, 2 * math.pi, 33)])
    b.put("Body", F.bare([_insect.sheet(rows, .13)]).paint(lambda c, n: ramp([(0, (26, 120, 150)), (.40, (46, 190, 170)), (.72, BRAIN), (1, (236, 255, 190))], (4.3 - c[:, 2]) / 1.5) * (.94 + .06 * n[:, 2:])), studs=False)
    for i in range(16):                                     # lights along the hem, one to a wave and one between
        a = 2 * math.pi * (i + .5) / 16
        n_ = np.array((math.sin(a), -math.cos(a), .30))
        if abs(math.degrees(a) - 360 * (a > math.pi)) > 40:
            b.put("BodyGlow", G.place(G.stone(.13 if i % 2 else .09, LIGHT, 6 if i % 2 else 4, .4), n_ * (2.80, 2.80, 0) + (0, .1, 3.72), n_), studs=False)

    # ---- the face: a narrow visor under a brow of steel, two eyes in it, a third upright in the brow
    b.part("Eyes", "Body", "glow", glow=LIGHT)
    mask = F.skin([shell([(2.52, 3.46, .20), (2.60, 3.92, .26), (2.42, 4.46, .24)], -48, 48, 6, .30)], 150, .05, 1, True).paint(plate)
    eye, look = np.array((.98, -2.48, 3.98)), np.array((-.36, .93, .0))
    mask.mark([window(eye, look, [(-.60, -.20), (-.42, .16), (.44, .46), (.66, .12), (.16, -.36)], deep=1.2)], DEEP)
    b.put("Eyes", mask.inlay([window(eye, look, [(-.44, -.12), (-.30, .07), (.34, .32), (.46, .10), (.10, -.22)], deep=1.2)], LIGHT, .06))
    b.put("Body", mask)
    brow = F.skin([*both(hull([(.02, -2.62, 4.62), (.06, -3.02, 4.36), (1.20, -2.62, 4.78), (2.18, -1.72, 5.16), (2.10, -1.50, 4.66), (.06, -2.72, 4.14), (1.2, -2.2, 4.4), (1.1, -2.1, 5.0), (.02, -2.35, 4.9)])),
                   hull([(-.34, -2.5, 4.4), (.34, -2.5, 4.4), (0, -3.10, 4.52), (-.24, -2.2, 5.1), (.24, -2.2, 5.1), (0, -2.45, 5.55), (0, -2.86, 3.72), (-.16, -2.6, 3.7), (.16, -2.6, 3.7)])], 190, .05, 1, True).paint(plate)
    mid, look = np.array((0, -2.95, 4.72)), np.array((0, .95, -.30))
    brow.mark([window(mid, look, [(0, .46), (.20, .06), (.0, -.36), (-.20, .06)], deep=1.2)], DEEP, False)
    b.put("Eyes", brow.inlay([window(mid, look, [(0, .34), (.12, .05), (.0, -.24), (-.12, .05)], deep=1.2)], LIGHT, .06, False))
    b.put("Body", brow)
    path = [(2.00, -1.55, 4.90), (2.78, -1.48, 5.06), (3.24, -1.10, 5.78), (3.02, -.82, 6.55)]
    side, bands = G.horn(path, .30, STEEL, 4, socket=ARMOUR), G.cuffs(path, .30, (.36,), .06, TRIM)
    b.put("Body", side, H.mirror(side), bands, H.mirror(bands), studs=False)
    # hooked mandibles round a dark throat
    b.solid("Body", [loft([(0, .1, 2.9), (0, .1, 3.5), (0, .1, 4.2)], [.9, 1.45, 1.9], 10, (0, 1, 0))], (30, 84, 70))
    b.solid("BodyGlow", [loft([(0, -.1, 2.72), (0, -.1, 2.95)], [.50, .72], 8, (0, 1, 0))], LIGHT)
    b.solid("BodyFace", both(*[horn([(math.sin(a) * 1.60, .1 - math.cos(a) * 1.70, 3.30), (math.sin(a) * 1.62, .1 - math.cos(a) * 1.92, 2.75), (math.sin(a) * 1.15, .1 - math.cos(a) * 1.50, 2.20)], .20, 4, 3, up=(math.cos(a), math.sin(a), 0), full=.5)
                                for a in (math.radians(q) for q in (14, 42))]), BLADE)

    # frilled arms that hang from its middle, as a jellyfish has them
    b.part("Veil", "Body", "part", "sway", (0, .1, 3.0))
    for a in (60, 180, 300):
        d = np.array((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
        t = np.array((d[1], -d[0], 0))
        line = curve([d * .45 + (0, .1, 3.2 - .62 * i) + d * (.14 * i) + t * (.34 if i % 2 else -.34) for i in range(5)], 9)
        b.solid("Veil", [loft(line, [(.46 - .035 * i + .08 * (i % 2), .08) for i in range(9)] + [0], 4, d, 0)], lambda c, n: ramp([(0, (40, 150, 190)), (.5, CYAN), (1, (214, 250, 255))], (3.2 - c[:, 2]) / 2.5))

    for i, (a, reach, rise, r0, sw) in enumerate(((34, 1.25, 1.15, .40, .45), (-34, 1.25, 1.15, .40, -.45), (82, 1.45, .55, .42, .3), (-82, 1.45, .55, .42, -.3), (128, 1.2, .0, .40, .5), (-128, 1.2, .0, .40, -.5), (180, 1.15, .1, .40, .5))):
        tentacle(b, i + 1, a, reach, rise, r0, sw)
    # three scouts circle their mother ship
    b.part("Scouts", "Body", "part", "orbit", (0, 0, 7.4))
    b.part("ScoutsGlow", "Scouts", "glow", glow=LIGHT)
    for k in range(3):
        a = 2 * math.pi * k / 3 + .35
        c = np.array((math.sin(a) * 3.05, -math.cos(a) * 3.05, 6.35 + .40 * k))
        b.solid("Scouts", [loft([c + (0, 0, z) for z in (-.14, -.02, .05, .12)], [.16, .40, .40, .20], 8, (0, 1, 0))], plate)
        b.solid("Scouts", [loft([c + (0, 0, -.03), c + (0, 0, .06)], [.44, .44], 8, (0, 1, 0))], CYAN)
        b.solid("ScoutsGlow", [loft([c + (0, 0, z) for z in (.10, .20, .30)], [.19, .16, .07], 6, (0, 1, 0)), loft([c + (0, 0, -.18), c + (0, 0, -.12)], [.10, .13], 6, (0, 1, 0))], LIGHT)
    b.spot("Under", (0, 0, 2.8), "Body")
    b.spot("Eye", (0, -3.0, 4.7), "Body")
    b.spot("Top", (0, .1, 7.0), "Body")
    b.spot("Brain", (0, .1, 5.4), "Body")
    return b
