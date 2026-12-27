"""CraterGolem (Sacred): a giant of moon rock that nothing but its blue heart holds together. Boulders for shoulders, hands like doors, craters full of light.
MOVE: 0 to .5 s it pulls its arms in over its core; .5 to .9 s it throws them wide (ArmL, ArmR 45 degrees out) and leans back; .9 to 1.8 s the stones of its
crown spread to twice their circle and spin once round its head; 1.8 to 2.3 s everything falls back into place, one hard jolt.
EFFECT: from .9 to 1.8 s a beam of cyan light forward out of Core, a sixth of its height wide, with square chips of moon rock flying along it; the floors of all
craters flare; at 2.2 s a low ring of grey dust from both feet."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, flip, hull, loft, mix, move
from beasts import _crystal, _gear as G, _moon

ROCK, PALE, DEEP = (150, 152, 172), (204, 206, 222), (74, 78, 112)
BLUE, ICE = (48, 132, 255), (150, 224, 255)
LIGHT = (120, 232, 255)
BERG = [(0, (26, 50, 160)), (.45, BLUE), (1, (190, 236, 255))]
SLATE = [(0, (50, 54, 92)), (.5, (92, 98, 138)), (1, (160, 168, 204))]


def stone(c, n):
    """lit from above, blue in the shade, every flat side a little different"""
    k = np.clip(.5 + .5 * n[:, 2] + .10 * np.sin(n[:, 0] * 11 + n[:, 1] * 7), 0, 1)
    return F.ramp([(0, DEEP), (.45, ROCK), (1, PALE)], k)


def dark(c, n):
    return mix(DEEP, (112, 116, 150), .5 + .5 * n[:, 2])


def basalt(c, n):
    """the darker rock of its forearms and feet"""
    return F.ramp([(0, (50, 54, 92)), (.45, (92, 98, 138)), (1, (140, 148, 186))], np.clip(.5 + .5 * n[:, 2] + .10 * np.sin(n[:, 0] * 11 + n[:, 1] * 7), 0, 1))


def rocks(b, part, *items):
    """boulders: (place, half sizes, seed, tilt)"""
    for c, r, seed, *rot in items:
        b.put(part, F.bare([_moon.boulder(c, r, seed, rot=rot[0] if rot else (0, 0, 0))]).paint(stone))


def crater(b, part, at, look, r, light=True):
    ring, floor = _moon.crater(at, look, r)
    b.solid(part, [ring], stone)
    b.solid(part + "Glow" if light else part, [floor], LIGHT if light else dark)


def hand(b, part, wrist, down, palm, s, side, spread=0.0, curl=.4):
    """a slab for a palm, four fingers and a thumb of two blocks each"""
    d, c = (np.array(q, float) / np.linalg.norm(q) for q in (down, palm))
    c = c - d * (c @ d)
    c /= np.linalg.norm(c)
    w, o = np.cross(d, c), np.array(wrist, float)
    w = w if w[0] * side > 0 else -w
    at = lambda x, y, z: o + (w * x + c * y + d * z) * s                                                        # noqa: E731
    slab = lambda p, q, a, h: hull([at(*(p + np.array((x * a, y * h, 0)))) for x in (-1, 1) for y in (-.7, .7)] + [at(*(q + np.array((x * a * .92, y * h, 0)))) for x in (-1, 1) for y in (-.8, .8)]
                                   + [at(*((p + q) / 2 + np.array((x * a * 1.08, y * h * 1.15, 0)))) for x in (-1, 1) for y in (-1, 1)])     # noqa: E731
    v = lambda *q: np.array(q, float)                                                                           # noqa: E731
    b.put(part, F.bare([slab(v(0, 0, 0), v(0, .02, .82), .62, .30)]).paint(basalt))
    for i in range(4):
        q = (2 * i / 3 - 1)
        x, e = q * .47, q * spread
        n = .52 - .07 * q * q
        a, m, t = v(x, .02, .86), v(x + e * .5, .06 + .16 * curl, .86 + n), v(x + e * .9, .10 + .62 * curl, .92 + n * 1.75)
        g = (m - a) / np.linalg.norm(m - a) * .04
        b.put(part, F.bare([slab(a, m - g, .135, .17), slab(m + g, t, .125, .15)]).paint(dark))
    a, m, t = v(-.60, .10, .20), v(-.92, .26, .50), v(-.98, .46, .86)
    b.put(part, F.bare([slab(a, m, .15, .17), slab(m + (0, .02, .05), t, .135, .15)]).paint(dark))


def build():
    b = F.Beast("CraterGolem", "Sacred", 7.6, 8.4)
    b.part("Body", None, "part", "breathe", (0, 0, 3.6))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)

    # ---- hips, belly, chest: big chiselled blocks with the heart between them
    rocks(b, "Body", ((0, .10, 2.30), (.98, .66, .44), 3), ((.52, -.10, 3.10), (.50, .56, .34), 5), ((-.52, -.10, 3.10), (.50, .56, .34), 8))
    b.put("Body", F.bare([hull([(1.75, .30, 5.15), (1.95, .55, 4.4), (1.05, .45, 3.35), (1.55, 1.05, 4.9), (.8, 1.05, 3.6), (1.2, .30, 5.45), (.5, 1.30, 4.9), (.4, .95, 5.6)], True)]).paint(stone))     # the back
    chest = both(hull([(.46, -.95, 5.00), (.50, -1.18, 4.62), (.62, -1.05, 3.62), (.95, -.70, 3.40), (1.62, -.55, 3.75), (1.98, -.42, 4.55), (1.80, -.45, 5.15), (1.15, -1.30, 4.70), (1.25, -1.20, 4.15), (1.0, -.55, 5.40),
                      (.55, .4, 5.1), (.6, .4, 3.7), (1.7, .4, 4.9), (1.6, .4, 3.9)]))
    skin = F.bare(chest).paint(stone)
    b.put("Body", skin)
    b.put("Body", F.bare([hull([(.40, -.95, 5.02), (.62, -.60, 5.42), (.46, .30, 5.62), (.20, -1.12, 5.22), (.34, -.80, 4.86), (.34, .3, 5.1)], True)]).paint(stone))      # a collar over the heart
    b.solid("Body", [loft([(0, .1, 3.0), (0, .1, 5.2)], [(.62, .42), (.62, .42)], 6, (0, 1, 0))], (34, 44, 92))
    b.part("Core", "Body", "part", "pulse", (0, -.72, 4.18))
    b.part("CoreGlow", "Core", "glow", glow=LIGHT)
    heart = np.array((0, -.80, 4.16))
    b.solid("CoreGlow", [loft([heart + (0, 0, -.78), heart + (0, 0, -.22), heart + (0, 0, .30), heart + (0, 0, .80)], [0, .44, .40, 0], 6, (0, 1, 0))], LIGHT)
    b.solid("Core", [_crystal.crystal(heart + (x * .30, .12, z * .3), (x, -.42, z), .74, .13) for x, z in ((.55, .85), (-.55, .85), (.6, -.8), (-.6, -.8))], _crystal.tint(heart, 1.0, (30, 70, 200), BLUE, ICE))
    # cracks of light over the chest
    for pts, w in (([(-.62, .42), (-.20, .16), (-.05, .30), (.40, .02)], (.02, .10, .09, .02)), ([(-.12, .20), (.02, -.22), (-.10, -.55)], (.08, .09, .02))):
        b.put("BodyGlow", skin.inlay(F.stroke((1.18, -1.2, 4.45), (-.16, .98, 0), pts, w, deep=.9), LIGHT, .03, facing=(0, 0, 0), least=-1))
    crater(b, "Body", (0, 1.28, 4.50), (0, 1, -.12), .62)
    b.solid("Body", both(hull([(.10, -1.02, 5.10), (.44, -.95, 5.05), (.40, -.6, 5.2), (.14, -1.24, 4.62), (.34, -1.10, 4.72)]), hull([(.08, -.62, 3.16), (.46, -.66, 3.30), (.40, -.3, 3.1), (.12, -1.16, 3.74), (.34, -1.02, 3.66)])), basalt)      # stone teeth that hold the heart
    # crystals grow out of its back
    for i, (p, d, l) in enumerate((((.62, .95, 5.35), (.35, .70, 1), 1.75), ((-.55, 1.0, 5.30), (-.30, .8, 1), 2.15), ((1.25, .95, 4.55), (.8, 1, .4), 1.25), ((-1.30, .95, 4.60), (-.8, .9, .6), 1.40))):
        rock_, shine = G.split(G.crystals(p, d, l, BERG, 6, bed=(92, 98, 138), light=LIGHT, seed=i + 2), LIGHT)
        b.put("Body", rock_, studs=False)
        b.put("BodyGlow", shine, studs=False)

    # ---- legs: a thigh, a pillar for a foot, light in the joint
    for s, tag, y in ((1, "L", -.30), (-1, "R", .22)):
        b.part("Leg" + tag, "Body", "part", "leg", (.78 * s, .05, 2.25))
        b.part("Shin" + tag, "Leg" + tag, "part", "shin", (1.10 * s, y * .7, 1.36))
        b.part("Leg" + tag + "Glow", "Leg" + tag, "glow", glow=LIGHT)
        rocks(b, "Leg" + tag, ((.98 * s, y * .4, 1.86), (.54, .58, .50), 11 + s, (0, 8 * s, 0)))
        b.solid("Leg" + tag + "Glow", [blob((1.10 * s, y * .7, 1.36), (.34, .34, .30)), blob((.80 * s, .05, 2.12), (.36, .36, .30))], LIGHT)
        foot = hull([(1.20 * s + x, y + v, z) for x, v, z in ((-.62, -.95, 0), (.62, -.95, 0), (-.66, .62, 0), (.66, .62, 0), (-.70, -.80, .30), (.72, -.80, .34), (-.56, .52, .82), (.56, .52, .86), (-.48, -.42, 1.02), (.50, -.40, 1.06), (-.30, .4, 1.16), (.34, .38, 1.18), (.76, -.1, .5), (-.74, .0, .5))])
        b.part("Crack" + tag, "Shin" + tag, "glow", glow=LIGHT)
        block = F.bare([foot]).paint(basalt)
        for look, at_, pts, w in (((0, .95, -.3), (1.20 * s, y - .7, .62), [(-.36, .26), (-.10, .06), (.04, .16), (.30, -.18)], (.02, .09, .08, .02)), ((-s, 0, 0), (1.9 * s, y, .55), [(-.42, .20), (-.12, -.04), (.10, .10), (.44, -.24)], (.02, .09, .08, .02))):
            b.put("Crack" + tag, block.inlay(F.stroke(at_, look, pts, w, deep=.7), LIGHT, .03, False, facing=(0, 0, 0), least=-1), studs=False)
        b.put("Shin" + tag, block)
        crater(b, "Shin" + tag, (1.20 * s + .10 * s, y - .02, 1.06), (.1 * s, -.35, 1), .26, False)
        b.put("Shin" + tag, F.bare([hull([(1.20 * s + q * .42 + x * .20, y - .86 + v, z) for x in (-1, 1) for v, z in ((0, 0), (-.34, 0), (-.30, .26), (.05, .40))]) for q in (-1, 0, 1)]).paint(dark))

    # ---- arms: the L hand hangs like a wrecking ball, the R hand reaches for you
    for s, tag, elbow, fist, down, palm, spread, curl in ((1, "L", (2.92, -.10, 3.42), (3.02, -.62, 1.92), (.02, -.25, -1), (-.3, -1, .1), .05, .75), (-1, "R", (-3.10, -.35, 4.02), (-3.18, -1.72, 4.62), (-.08, -.50, 1), (.12, -1, -.35), .22, .30)):
        sh, el, wr = np.array((2.10 * s, .12, 4.98)), np.array(elbow), np.array(fist)
        b.part("Arm" + tag, "Body", "part", "pound", tuple(sh))
        b.part("Arm" + tag + "Glow", "Arm" + tag, "glow", glow=LIGHT)
        b.part("Fore" + tag, "Arm" + tag, "part", "pound", tuple(el))
        b.part("Fore" + tag + "Glow", "Fore" + tag, "glow", glow=LIGHT)
        ball = _moon.boulder((2.52 * s, .10, 5.10), (.98, .98, .84), 21 + s, 18, rot=(0, 14 * s, 0))
        b.put("Arm" + tag, F.bare([ball]).paint(stone))
        rock_, shine = G.split(G.crystals((2.86 * s, .34, 5.62), (.45 * s, .30, 1), 1.55, BERG, 6, bed=(92, 98, 138), light=LIGHT, seed=7 + s), LIGHT)      # crystals break out of the shoulder
        b.put("Arm" + tag, rock_, studs=False)
        b.put("Arm" + tag + "Glow", shine, studs=False)
        crater(b, "Arm" + tag, (3.12 * s, -.62, 5.42), (.62 * s, -.72, .42), .62)
        crater(b, "Arm" + tag, (2.42 * s, -.10, 5.90), (.10 * s, -.15, 1), .40, False)
        crater(b, "Arm" + tag, (3.30 * s, .45, 5.10), (1 * s, .35, .1), .34, False)
        mid = np.array((2.52 * s, .1, 4.7)) * .42 + el * .58
        rocks(b, "Arm" + tag, (mid, (.46, .46, .42), 31 + s))
        b.solid("Arm" + tag + "Glow", [blob(el, (.36, .36, .36))], LIGHT)
        # the forearm: one long boulder, thickest at the wrist
        d = (wr - el) / np.linalg.norm(wr - el)
        t = np.cross(d, (0, 1, 0) if abs(d[1]) < .7 else (1, 0, 0))
        t /= np.linalg.norm(t)
        q = np.cross(d, t)
        n = np.linalg.norm(wr - el)
        ring = lambda k, r, a0: [el + d * n * k + (t * math.cos(a) + q * math.sin(a)) * r for a in (a0 + i * math.pi / 3 for i in range(6))]      # noqa: E731
        b.put("Fore" + tag, F.bare([hull(ring(.16, .42, 0) + ring(.42, .72, .3) + ring(.74, .80, .1) + ring(.98, .60, .4))]).paint(basalt))
        out = np.array((s, -.35, .1)) - d * (np.array((s, -.35, .1)) @ d)
        out /= np.linalg.norm(out)
        crater(b, "Fore" + tag, el + d * n * .62 + out * .80, out, .50)
        b.solid("Fore" + tag + "Glow", [blob(wr + d * .10, (.44, .44, .34))], LIGHT)
        hand(b, "Fore" + tag, wr + d * .20, down, palm, 1.12, s, spread, curl)

    # ---- head: a block with a brow like a cliff, sunk between the shoulders
    P = np.array((0, -.92, 5.92))
    at = lambda *q: [tuple(np.array(p) * 1.18 + P) for p in q]                                                  # noqa: E731
    b.part("Head", "Body", "part", "nod", tuple(P + (0, .5, -.3)))
    b.part("HeadGlow", "Head", "glow", glow=LIGHT)
    b.solid("HeadGlow", [blob(P + (0, .42, -.42), (.42, .36, .26))], LIGHT)
    skull = F.bare([hull(at((.52, -.42, -.02), (.58, .10, .0), (.50, .46, .05), (.40, .40, .58), (.46, -.30, .62), (.44, -.52, .30), (.38, -.56, -.10), (.36, .3, -.22)), True)]).paint(stone)
    look, eye = np.array((-.22, .97, -.05)), P + np.array((.26, -.56, .14)) * 1.18
    skull.mark([F.window(eye, look, [(-.26, -.12), (-.22, .20), (.32, .30), (.34, -.10)], deep=.6)], (26, 30, 62), facing=(0, 0, 0), least=-1)
    light = skull.inlay([F.window(eye, look, [(-.18, -.06), (-.14, .06), (.22, .15), (.24, -.02), (.05, -.10)], deep=.6)], LIGHT, .05)
    b.put("Head", skull)
    b.put("HeadGlow", light)
    for s in "LR":
        b.lid(s, light, DEEP)
    b.put("Head", F.bare([hull(at((.10, -.90, .30), (.10, -.62, .62), (.10, -.50, .28), (.64, -.64, .48), (.80, -.28, .72), (.70, -.25, .38), (.40, -.10, .82), (.12, -.1, .74)), True)]).paint(stone))         # the brow
    b.put("Head", F.bare([hull(at((.14, -.74, .30), (.16, -.84, -.02), (.10, -.55, -.12), (.10, -.5, .3)), True)]).paint(dark))                                                                       # the nose
    b.part("Jaw", "Head", "part", "snap", tuple(P + np.array((0, .10, -.20)) * 1.18))
    b.put("Jaw", F.bare([hull(at((.60, .06, -.16), (.62, -.30, -.18), (.48, -.80, -.20), (.44, -.86, -.42), (.36, -.70, -.66), (.52, .0, -.56)), True)]).paint(stone))
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", both(*[hull(at(*[(x + e * w, -.80 + v + abs(x) * .22, z) for e in (-1, 1) for v in (0, .16) for w, z in ((.10, -.26), (.07, h))])) for x, h in ((.13, -.06), (.40, .06))]), PALE)

    # ---- a crown of stones and crystals that floats round its head
    b.part("Crown", "Head", "part", "orbit", tuple(P + (0, .25, 1.15)))
    b.part("CrownGlow", "Crown", "glow", glow=LIGHT)
    ring_, shine = G.split(G.runes(tuple(P + (0, .30, 1.16)), 1.50, 5, .78, SLATE, LIGHT, .10, seed=3), LIGHT)
    b.put("Crown", ring_, studs=False)
    b.put("CrownGlow", shine, studs=False)
    for i in range(5):
        a = (i + .5) * 2 * math.pi / 5
        c = P + np.array((math.sin(a) * 1.46, .30 - math.cos(a) * 1.46, 1.36))
        b.solid("CrownGlow", [loft([c + (0, 0, -.26), c + (0, 0, -.04), c + (0, 0, .10), c + (0, 0, .44)], [0, .13, .12, 0], 5, (0, 1, 0))], LIGHT)

    # ---- stones that never came to rest go round its waist
    b.part("Stones", "Body", "part", "orbit", (0, 0, 2.95))
    for i in range(8):
        a = 2 * math.pi * i / 8
        r = (.24, .13, .18, .11)[i % 4]
        b.put("Stones", F.bare([_moon.boulder((math.sin(a) * 1.72, -math.cos(a) * 1.72, 2.98 + .16 * math.sin(2.2 * i)), (r, r * .9, r * .8), 80 + i, 11, rot=(25 * i, 40 * i, 0))]).paint(stone if i % 2 else basalt))
    # the flag of someone who thought it was a hill
    b.part("Flag", "ArmL", "part", "sway", (2.30, .72, 5.70))
    cloth_, shine = G.split(G.place(G.banner(2.5, .95, 1.05, cloth_=(40, 92, 224), sign=LIGHT, light=LIGHT), (2.24, .74, 5.60), (0, -1, 0), (.12, .28, 1)), LIGHT)
    b.put("Flag", cloth_, studs=False)
    b.part("FlagGlow", "Flag", "glow", glow=LIGHT)
    b.put("FlagGlow", shine, studs=False)

    b.spot("Core", heart + (0, -.3, 0), "Body")
    b.spot("HandL", (3.0, -1.2, .9), "ForeL")
    b.spot("HandR", (-3.2, -2.2, 5.6), "ForeR")
    b.spot("Crown", P + (0, .3, 1.2), "Head")
    b.spot("Feet", (0, 0, .1), "Body")
    return b
