"""StormDragon (Sacred): the storm itself, crouched low over its prey. A broad head with a frill of silver spines, wings that arch over it and hang in rags,
a tail like a scorpion's with a morning star. (Unlike the NebulaDragon: low, splayed, short neck, wings that hang instead of rising.)
MOVE: 0 to 0.8 s it sinks down, the wings close over its head and the frill (Frill) lies back, 0.8 to 1.0 s frill and wings snap open and the jaw drops, 1.0 to 2.0 s it breathes and turns its head slowly from left to right, 2.0 to 2.3 s it settles.
EFFECT: at 1.0 s a straight beam of yellow-white storm light from Mouth with cyan blocky sparks round it, small bolts jump from FrillL and FrillR to WingL and WingR, one bolt strikes from TailTip into the ground."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, horn, hull, loft, mix, ramp, stroke, window
from beasts._bolt import G, bolt, wear
from beasts._head import Face, row

HIDE, TOP, DEEP = (30, 158, 186), (88, 222, 238), (14, 50, 98)
SILVER, STEEL, BONE = (222, 230, 244), (120, 134, 164), (252, 250, 240)
LIGHT, MOUTH = (255, 236, 80), (92, 28, 74)
HORN = [(0, (70, 80, 112)), (.30, STEEL), (.66, SILVER), (1, BONE)]
BLADE, NAVY = [(0, DEEP), (.35, STEEL), (1, SILVER)], [(0, (10, 30, 74)), (.5, (20, 62, 120)), (1, (44, 112, 176))]
SKY = [(0, (12, 40, 92)), (.35, (18, 84, 142)), (.68, (34, 158, 196)), (1, (128, 236, 244))]


def hide(c, n):
    return mix(mix(HIDE, TOP, np.clip(n[:, 2], 0, 1) * .8), DEEP, np.clip(.1 - n[:, 2], 0, 1) * .85)


def silver(c, n):
    return mix(STEEL, SILVER, .5 + .5 * n[:, 2])


def leg(b, tag, hip, knee, hock, foot, r):
    up, low, claws = F.limb(hip, knee, hock, foot, r, (140, 200), w=1.28, l=1.42, h=.5, toes=3, claw=1.45)
    s = 1 if hip[0] > 0 else -1
    h, k, w = (np.array(p, float) for p in (hip, knee, hock))
    up.paint(hide)
    low.paint(hide)
    low.mark(F.below(.80), DEEP, **F.ROUND)
    b.leg(tag, hip, knee, up, low)
    b.solid("Shin" + tag, claws, silver)
    out = np.array((s, 0, 0))
    x, y = r[0]
    rows = [[m + (s * x * .3, -y * .95, 0), m + (s * x, -y * .3, .08), m + (s * x, y * .4, .08), m + (s * x * .3, y * .95, 0)] for m in (h * .50 + k * .50, h * .88 + k * .12)]
    wear(b, "Leg" + tag, G.scales(up, rows, k - h, .60, 5, [(0, DEEP), (.45, HIDE), (1, TOP)], lift=6))
    back = k + (0, r[1] * .5, .1)
    b.solid("Shin" + tag, [horn([back, back + out * .10 + (0, .40, .22), back + out * .06 + (0, .74, .66)], .20, 4, 3, up=(1, 0, 0), full=.45)], silver)


def rags(shape, rows, cols, pull):
    """tears the free edge of a wing's skin: moves its last points towards (+) or away from (-) the row before"""
    v, m = shape[0].copy(), rows * cols
    for o in (0, m):
        for j, q in pull.items():
            i = o + (rows - 1) * cols + j
            v[i] += (v[i - cols] - v[i]) * q
    return v, shape[1]


def wing(b, tag, s):
    m = (lambda q: q) if s > 0 else flip
    b.part("Wing" + tag, "Body", "part", "flap", (.75 * s, -.55, 3.2))
    b.part("Wing" + tag + "Glow", "Wing" + tag, "glow", glow=LIGHT)
    root, elbow, wrist = (.55, -.55, 3.05), (1.95, .55, 4.65), (2.95, -.95, 6.25)
    tips = [[wrist, (4.35, -1.10, 6.25), (5.45, -.75, 4.85)], [wrist, (4.45, -.10, 5.35), (5.35, .70, 3.10)], [wrist, (3.95, .80, 4.60), (4.45, 1.95, 2.00)], [wrist, (3.15, 1.25, 4.35), (3.10, 2.85, 2.05)]]
    inner, side = [elbow, (1.85, 1.75, 3.75), (1.70, 2.90, 2.75)], [root, (.72, .75, 3.15), (.80, 1.95, 3.05)]
    for i, (a, c) in enumerate(((tips[0], tips[1]), (tips[1], tips[2]), (tips[2], tips[3]), (tips[3], [wrist, *inner]), (inner, side))):
        shape, grid, n = F.web(a, c, sag=(.16, .18, .18, .16, .18)[i], billow=.13, rows=4)
        shape = rags(shape, *grid.shape[:2], ({1: .85, 2: -.35, 3: .7}, {1: -.30, 2: .8, 3: -.1}, {1: .75, 2: -.45, 3: .55}, {1: -.2, 2: .7, 3: -.35}, {1: .5, 2: -.2, 3: .5})[i])
        o = grid[0].mean(0) * (s, 1, 1)
        far = np.linalg.norm(grid[-1] - grid[0].mean(0), axis=1).max()
        b.put("Wing" + tag, F.bare([m(shape)]).paint(lambda p, q: ramp(SKY, np.linalg.norm(p - o, axis=1) / far * 1.02)), studs=False)
        if i < 4:                                           # a vein of lightning in each sail, a little thicker than the skin
            b.solid("Wing" + tag + "Glow", [m(bolt(grid[1, 2] * .6 + grid[0, 2] * .4, grid[3, 2] * .6 + grid[4, 2] * .4, n, .13, .17, 2, .62, .5))], LIGHT)
    arm = F.skin([m(loft(curve([root, (1.25, .05, 3.95), elbow], 4), [.44, .44, .36, .30, .33], 7, (0, 1, 0))), m(loft([elbow, (2.45, -.15, 5.5), wrist], [.33, .27, .30], 7, (0, 1, 0)))], 120, .05, 1)
    b.put("Wing" + tag, arm.paint(hide))
    for t in tips:
        b.solid("Wing" + tag, [m(loft(curve(t, 4), [.19, .155, .12, .09, .05], 5, (0, 1, 0)))], lambda c, n: mix(DEEP, HIDE, .5 + .5 * n[:, 2]))
        e = np.array(t[-1], float)
        d = (e - t[-2]) / np.linalg.norm(e - t[-2])
        b.solid("Wing" + tag, [m(horn([e - d * .15, e + d * .28, e + d * .55 + (0, -.10, 0)], .10, 4, 2, up=(0, 1, 0), full=.3))], silver)
    b.solid("Wing" + tag, [m(horn([wrist, (3.05, -1.35, 6.75), (3.00, -2.05, 6.95)], .25, 5, 4, up=(1, 0, 0), full=.5)), m(horn([wrist, (3.10, -.60, 6.85), (3.15, -.30, 7.45)], .19, 5, 3, up=(1, 0, 0), full=.45)),
                              m(horn([elbow, (1.95, .95, 5.10), (1.90, 1.25, 5.65)], .18, 4, 3, up=(1, 0, 0), full=.45))], silver)


def build():
    b = F.Beast("StormDragon", "Sacred", 8.0, 8.0)

    # ---- body: chest close to the ground, haunches up
    b.part("Body", None, "part", "breathe", (0, .2, 2.6))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    body = F.skin([
        loft([(0, -2.0, 2.35), (0, -1.3, 2.40), (0, -.4, 2.50), (0, .6, 2.62), (0, 1.45, 2.75), (0, 2.2, 2.72)], [(.85, .74, .82), (1.28, .92, 1.02), (1.24, .86, .96), (.96, .72, .74), (1.02, .80, .78), (.58, .54, .54)], 8, square=.86),
        *both(blob((.80, -1.05, 2.95), (.56, .80, .46), (10, 0, 0)), blob((.78, 1.45, 2.95), (.50, .80, .60))),
        loft([(0, -1.2, 2.7), (0, -1.9, 3.0), (0, -2.4, 3.2)], [1.0, .92, .80], 8)], 300, sym=True).paint(hide)
    look = (-1, 0, 0)
    body.mark([window((0, .4, 4.0), look, [(-4, .9), (4, .9), (4, -.92), (-4, -.92)])], DEEP, **F.ROUND)
    for i, y in enumerate((-.45, .30, 1.05)):
        body.mark([window((0, y, 3.10), look, [(-.30, .06), (.30, .06), (.10, -.42 - .18 * (i % 2))])], DEEP, **F.ROUND)
    b.put("BodyGlow", body.inlay(stroke((0, .10, 2.65), look, [(-.80, .30), (-.16, -.10), (-.06, .20), (.80, -.26)], (.04, .20, .20, .02)), LIGHT, .035))
    b.put("Body", body)
    b.solid("Body", F.scutes([(0, -2.35, 2.75), (0, -2.15, 2.15), (0, -1.70, 1.70), (0, -1.0, 1.50), (0, -.3, 1.52), (0, .4, 1.75), (0, 1.0, 1.98)], [.72, .84, .90, .84, .72, .60, .5], [.24, .22, .14, .10, .10, .10, .10], lambda i: (0, -1, -.35) if i < 1 else (0, -.7, -.75) if i < 2 else (0, -.12, -1), .14), silver)
    spines = G.crest(body, [(.30, -1.25, 3.5), (.34, .2, 3.4), (.30, 2.1, 3.3)], 8, 1.15, BLADE, "plate", side=-22)      # two rows of blades that lean outwards
    wear(b, "Body", spines, G.mirror(spines))
    for p, w, q, seed in (((.52, -.62, 3.42), (.75, -.15, 1), 1.35, 4), ((-.50, .30, 3.32), (-.80, .10, 1), 1.15, 9), ((.50, 1.30, 3.40), (.70, .35, 1), .95, 2)):      # where lightning struck its back, crystals grow
        wear(b, "Body", G.crystals(p, w, q, [(0, DEEP), (.5, (232, 170, 30)), (1, (255, 244, 170))], 4, bed=NAVY, light=LIGHT, seed=seed), light=LIGHT)

    front, hind = ((.62, .76), .50, .40), ((.66, .92), .52, .36)
    leg(b, "FL", (1.10, -1.35, 2.45), (2.02, -1.05, 1.72), (1.92, -1.95, .80), (1.96, -2.40), front)
    leg(b, "FR", (-1.10, -1.35, 2.45), (-2.02, -.65, 1.72), (-1.96, -1.25, .80), (-2.02, -1.62), front)
    leg(b, "HL", (.95, 1.45, 2.75), (1.62, .78, 1.85), (1.52, 2.05, 1.00), (1.56, 1.78), hind)
    leg(b, "HR", (-.95, 1.45, 2.75), (-1.62, 1.00, 1.85), (-1.52, 2.45, 1.02), (-1.56, 2.22), hind)

    # ---- a short, thick neck that carries the head low and far forward
    b.part("Neck", "Body", "part", "nod", (0, -1.9, 3.05))
    line = curve([(0, -1.7, 3.0), (0, -2.5, 3.42), (0, -3.25, 3.62), (0, -3.95, 3.50)], 5)
    thick = np.linspace(.92, .66, 6)
    b.put("Neck", F.skin([loft(line, [(t, t * .95) for t in thick], 8)], 170, .05).paint(hide))
    b.solid("Neck", F.scutes(line - (0, 0, .02), thick * .86, thick * .86, lambda i: (0, -.35, -1), .13), silver)

    # ---- head: broad like a crocodile's, a horn on the nose
    f = Face(b, (0, -3.95, 3.62), 1.62, LIGHT, tilt=9, parent="Neck", gape=27)
    skull = hull([(.40, .42, .40), (.46, -.36, .42), (.70, .0, .14), (.68, -.46, .0), (.48, .40, -.32), (.44, -.55, -.24)], True)
    muzzle = hull([(.34, -.42, .32), (.24, -1.18, .16), (.34, -1.46, .10), (.42, -1.36, -.06), (.38, -1.34, -.18), (.28, -1.54, -.08), (.52, -.5, -.2)], True)
    snout = hull([(.10, -1.18, .20), (.34, -1.24, .18), (.14, -1.44, .28), (.32, -1.40, .24), (.18, -1.58, .08), (.36, -1.50, .04)])
    brow = hull([(.12, -.62, .36), (.20, -.92, .30), (.66, -.60, .50), (.88, -.10, .66), (.78, -.44, .32), (.18, -.84, .18), (.42, -.08, .52)])
    cheek = hull([(.50, -.78, -.04), (.80, -.32, .08), (.90, .10, -.12), (.72, -.32, -.42), (.44, -.4, -.16)])
    head = f.skull([skull, muzzle, *both(brow, cheek, snout)], 370, hide, MOUTH)
    head.mark([window(f.at((0, -.7, .4)), (0, .35, -1), [(-.16, -.95), (.16, -.95), (.34, .3), (.20, 1.1), (-.20, 1.1), (-.34, .3)], up=(0, 1, 0), deep=.9)], DEEP, False)
    f.eyes(head, (.46, -.74, .16), (-.52, .82, -.20), [(-.36, -.12), (-.22, .15), (.34, .28), (.40, .02), (.05, -.23)], [(-.24, -.08), (-.15, .05), (.24, .17), (.26, .04), (.02, -.11)], (10, 16, 44), DEEP)
    b.put("Head", head)
    big = [f.at(p) for p in ((.50, .06, .40), (.68, .32, .86), (.60, .32, 1.36), (.80, .64, 1.84))]
    side = [f.at(p) for p in ((.74, .0, -.16), (1.06, -.14, -.30), (1.22, -.52, -.34))]
    pair = [G.horn(big, .32, HORN, 5, socket=HIDE), G.cuffs(big, .32, (.26, .38), .06, G.GOLD, light=LIGHT), G.horn(side, .21, HORN, 3, socket=HIDE)]
    wear(b, "Head", *pair, *(G.mirror(q) for q in pair), G.horn([f.at(p) for p in ((0, -1.18, .12), (0, -1.38, .56), (0, -1.22, 1.02))], .27, HORN, 4, socket=HIDE),
         G.horn([f.at(p) for p in ((0, -.86, .20), (0, -.96, .48), (0, -.84, .74))], .18, HORN, 2, socket=HIDE), light=LIGHT)
    b.solid("HeadFace", f.h(*both(horn([(.35, -1.36, -.10), (.38, -1.44, -.34), (.35, -1.36, -.56)], .10, 5, 3, up=(0, 1, 0), full=.45)), *row((.39, -1.14, -.14), (.52, -.60, -.18), 5, .075, .22), *row((.10, -1.50, -.08), (.23, -1.48, -.08), 2, .055, .17)), BONE)
    f.jaw([hull([(.44, -.18, -.2), (.42, -.28, -.54), (.33, -1.30, -.24), (.31, -1.38, -.42), (.24, -1.18, -.66), (.48, -.55, -.26)], True)], 110, hide, MOUTH)
    b.solid("Jaw", f.j(*both(horn([(.26, -1.12, -.56), (.36, -1.22, -.84), (.36, -1.08, -1.08)], .12, 4, 3, up=(1, 0, 0), full=.45), horn([(.34, -.70, -.48), (.50, -.62, -.76), (.54, -.40, -.98)], .12, 4, 3, up=(1, 0, 0), full=.45))), silver)
    b.solid("JawFace", f.j(*both(horn([(.25, -1.28, -.26), (.26, -1.34, -.04), (.24, -1.26, .14)], .085, 5, 3, up=(0, 1, 0), full=.45)), *row((.32, -1.08, -.26), (.42, -.60, -.26), 4, .065, -.19)), BONE)
    b.part("JawGlow", "Jaw", "glow", glow=LIGHT)                                    # the storm in its throat
    b.solid("JawGlow", f.j(loft([(0, -.32, -.16), (0, -.72, -.15), (0, -1.10, -.20)], [(.25, .08), (.22, .06), (.10, .03)], 6)), LIGHT)

    # ---- the frill: silver spines with a skin between them, open like a hand
    b.part("Frill", "Head", "part", "ruffle", tuple(f.at((0, .25, .10))))
    b.part("FrillGlow", "Frill", "glow", glow=LIGHT)
    spines = []
    for t in (-128, -98, -68, -38, 38, 68, 98, 128):
        d = np.array((math.sin(math.radians(t)), 0, math.cos(math.radians(t))))
        q = (1.0 + .16 * (abs(t) == 68)) * (.82 if abs(t) > 120 else 1)
        spines.append([(0, .24, .02) + d * .42, (0, .52, .06) + d * .98 * q, (0, .94, .12) + d * 1.52 * q])
    for i in range(7):
        if i == 3:                                          # the middle stays open for the horns
            continue
        shape, grid, n = F.web(spines[i], spines[i + 1], .22, .10, 3, .035)
        o = f.at((0, .24, .02))
        b.put("Frill", F.bare(f.h(shape)).paint(lambda c, q: ramp([(.3, SKY[0][1]), (.62, SKY[1][1]), (.88, SKY[2][1]), (1, SKY[3][1])], np.linalg.norm(c - o, axis=1) / 2.55)), studs=False)
        b.solid("FrillGlow", f.h(bolt(grid[0, 2] * .4 + grid[1, 2] * .6, grid[3, 2] * .8 + grid[2, 2] * .2, n, .060, .07, 1, .7)), LIGHT)
    b.solid("Frill", f.h(*[horn([*p, 2 * np.array(p[2]) - p[1] - (0, .12, 0)], .085, 4, 4, up=(0, 1, 0), full=.6) for p in spines]), silver)

    # ---- tail: over its back like a scorpion's, a morning star at the end
    b.part("Tail", "Body", "part", "swish", (0, 2.1, 2.72))
    line = curve([(0, 1.9, 2.75), (.08, 3.1, 2.42), (.35, 4.35, 2.55), (.62, 5.10, 3.45), (.62, 5.05, 4.55), (.50, 4.45, 5.35)], 11)
    r = np.linspace(.54, .19, 12)
    cut = 5
    b.part("Tail2", "Tail", "part", "swish", tuple(line[cut]))
    b.part("Tail2Glow", "Tail2", "glow", glow=LIGHT)
    one = F.skin([loft(line[:cut + 1], [(q, q) for q in r[:cut + 1]], 8)], 130, .05).paint(hide)
    two = F.skin([blob(line[cut], (r[cut] * .98,) * 3), loft(line[cut:], [(q, q) for q in r[cut:]], 7, (1, 0, 0))], 120, .045).paint(hide)
    b.put("Tail", one)
    b.put("Tail2", two)
    ridge = []
    for i in range(12):
        t = line[min(i + 1, 11)] - line[max(i - 1, 0)]
        ridge.append(line[i] + np.cross((1, 0, 0), t / np.linalg.norm(t)) * r[i])
    wear(b, "Tail", G.crest(one, ridge[1:cut + 1], 5, .85, BLADE, "plate", rise=(.8, 1, .9)))
    wear(b, "Tail2", G.crest(two, ridge[cut:11], 7, .80, BLADE, "plate", rise=(.9, 1, .7)))
    e = line[-1]
    b.solid("Tail2Glow", [blob(e, (.40, .40, .40))], LIGHT)
    for d in ((0, -1, .35), (0, -.2, 1), (0, .55, .9), (.9, -.3, .5), (-.9, -.3, .5), (.75, -.5, -.6), (-.75, -.5, -.6), (0, -.6, -.9)):
        d = np.array(d, float) / np.linalg.norm(d)
        wear(b, "Tail2", G.fin(e + d * .22, d, np.cross(d, (.3, .5, .8)), 1.0 if abs(d[0]) < .1 else .80, .24, BLADE, "leaf", .7))
    b.part("Sparks", "Tail2", "part", "orbit", tuple(e))                            # bolts and blades that circle round the star
    b.part("SparksGlow", "Sparks", "glow", glow=LIGHT)
    for i, a in enumerate(np.arange(6) * math.pi / 3):
        d, t = np.array((math.sin(a), math.cos(a), 0)), np.array((math.cos(a), -math.sin(a), 0))
        if i % 2:
            b.solid("SparksGlow", [bolt(e + d * 1.35 - t * .55 - (0, 0, .15), e + d * 1.35 + t * .55 + (0, 0, .15), d, .17, .15, 1, .6)], LIGHT)
        else:
            wear(b, "Sparks", G.fin(e + d * 1.35 - t * .5, t, (0, 0, 1), 1.05, .20, BLADE, "crescent", .5))

    wing(b, "L", 1)
    wing(b, "R", -1)
    b.spot("Mouth", f.at((0, -1.35, -.42)), "Jaw")
    b.spot("FrillL", f.at((1.35, .8, .5)), "Frill")
    b.spot("FrillR", f.at((-1.35, .8, .5)), "Frill")
    b.spot("WingL", (4.2, -.3, 5.4), "WingL")
    b.spot("WingR", (-4.2, -.3, 5.4), "WingR")
    b.spot("TailTip", e, "Tail2")
    return b
