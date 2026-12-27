"""MeteorManta (Mythic): a meteor ray. Mint wings under a crust of rock with burning cracks, pincer horns, a whip tail with a meteor at its end.

MOVE: folds its wings up and dives (0.6 s), pulls up with one hard wing beat just over the ground (0.5 s), its tail whips forward over its back (0.4 s), it glides back (0.6 s); 2.1 s in all.
EFFECT: five burning block stones in coral with dark rock crusts rain round it from above as the tail whips (start at Stone), short coral trails from WingL and WingR, a low ring of dust and sparks where it pulls up."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, hull, loft, mix, move, stroke, window
from beasts import _fins
from beasts import _gear as G

MINT, TEAL, SEA = (104, 246, 204), (20, 158, 158), (10, 84, 104)
ROCK, EDGE, DEEP = (74, 66, 96), (136, 122, 158), (36, 28, 54)
WHITE, BONE, MAW = (255, 250, 240), (255, 246, 226), (128, 24, 52)
GLOW = (255, 112, 74)
SHARD = [(0, DEEP), (.35, (120, 60, 96)), (.7, (236, 96, 84)), (1, (255, 196, 150))]
BLADE = [(0, DEEP), (.5, ROCK), (.8, (206, 92, 88)), (1, (255, 170, 120))]


def hide(c, n):
    top = mix(TEAL, MINT, np.clip(.20 + .9 * n[:, 2], 0, 1))
    return np.where((n[:, 2] < -.25)[:, None], mix(WHITE, (170, 226, 224), np.clip(.9 + n[:, 2], 0, 1)), top)


def flank(c, n):
    """the body and the head: cream comes up the sides, so that they stand out from the dark wings"""
    return np.where((n[:, 2] < .12)[:, None], mix(WHITE, (214, 226, 220), np.clip(.5 + n[:, 2], 0, 1)), hide(c, n))


def cream(c, n):
    return mix((206, 184, 178), WHITE, np.clip(.62 + .6 * n[:, 2], 0, 1))


def rock(i, c, n):
    k = .5 + .5 * math.sin(i * 2.4)
    return mix(mix((92, 82, 116), DEEP, .55 * k), EDGE, max(0, n[2]) * .6)


def stone(c, n):
    return mix(mix(ROCK, DEEP, np.clip(-n[:, 2], 0, 1) * .8), EDGE, np.clip(n[:, 2], 0, 1) * .55)


def crust(b, part, glow, skin_, region, seeds, lift=.16, gap=.12, **k):
    """plates of rock over a part of the surface, with fire in the gaps and a burning rim round them"""
    here = F.Skin([], [])
    for inside in skin_.cut(region, **k):
        here.q += [skin_.q[i] for i in inside]
    here.c = [np.array(ROCK, float)] * len(here.q)
    fire = F.raise_(here.q, .035, .2)
    b.put(glow, F.Skin(fire, [np.array(GLOW, float)] * len(fire)), studs=False)
    b.put(part, here.plates(seeds, rock, gap, lambda i, a: lift * (.75 + .5 * (.5 + .5 * math.sin(i * 1.7))), .8), studs=False)


def build():
    b = F.Beast("MeteorManta", "Mythic", 8.0, 7.0)

    # ---- body: a heavy wedge, belly white
    b.part("Body", None, "part", "swim", (0, .2, 2.7))
    b.part("BodyGlow", "Body", "glow", glow=GLOW)
    body = F.skin([loft([(0, -1.75, 2.62), (0, -.95, 2.70), (0, .05, 2.78), (0, 1.1, 2.70), (0, 1.95, 2.56), (0, 2.35, 2.52)],
                        [(1.08, .66, .62), (1.42, 1.10, .88), (1.44, 1.30, .94), (1.04, 1.04, .72), (.54, .58, .40), (.34, .30, .26)], 10, square=.9),
                   *both(blob((.66, -.55, 3.35), (.56, .98, .60), (6, 0, 0)))], 170, .055, 2, True).paint(flank)
    seeds = [(0, y, 3.95) for y in (-1.5, -.75, .05, .8, 1.5)] + [(s * x, y, 3.6) for s in (1, -1) for x, y in ((.72, -1.15), (.76, -.35), (.66, .45), (.50, 1.15))]
    crust(b, "Body", "BodyGlow", body, [window((0, 0, 3), (0, 0, -1), [(-.80, -1.0), (0, -1.25), (.80, -1.0), (1.05, .1), (.45, 1.75), (0, 2.1), (-.45, 1.75), (-1.05, .1)], up=(0, 1, 0))], seeds, .2, .13, facing=(0, 0, 1), least=.28)
    b.put("Body", body)
    for i, (x, y, z, q, n) in enumerate(((0, -.25, 3.98, 1.30, 6), (.10, .85, 3.76, .85, 5))):               # crystals that grew in the meteor, their hearts still hot
        rough_, hot = G.split(G.crystals((x, y, z), (.05, .45, 1), q, SHARD, n, bed=ROCK, light=GLOW, seed=3 + i), GLOW)
        b.put("Body", rough_, studs=False)
        b.put("BodyGlow", hot, studs=False)
    look = (0, 0, 1)                                        # gills under it
    for i in range(3):
        body.mark(stroke((.55, -.75 + .34 * i, 2), look, [(-.24, .06), (0, 0), (.26, .1)], (.03, .12, .03), up=(0, 1, 0)), TEAL)

    # ---- wings: raised, the tips curl up like hooks
    span = curve([(.85, .10, 2.74), (1.95, .05, 2.80), (3.10, .30, 3.16), (4.20, .95, 3.92), (4.95, 1.95, 5.10)], 8)
    half = np.interp(np.linspace(0, 1, 9), np.linspace(0, 1, 5), [1.62, 1.62, 1.28, .74, 0])
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else flip
        b.part("Fin" + tag, "Body", "part", "flap", (1.05 * s, .1, 2.78))
        b.part("Fin" + tag + "Glow", "Fin" + tag, "glow", glow=GLOW)
        w = F.skin([m(loft(span, [(q, .10 + .26 * q, .08 + .22 * q) if q else 0 for q in half], 8, (0, 0, 1), 0))], 150, .05, 1).paint(hide)
        down = (0, 0, -1)
        # white bands and spots on the open part of the wing
        for pts, wide in (([(1.20, 1.25), (2.10, 1.30), (3.20, 1.38), (4.35, 1.98)], (.05, .26, .24, .04)), ([(1.35, -.20), (2.40, -.10), (3.40, .50), (4.30, 1.30)], (.04, .18, .16, .03))):
            w.mark(stroke((0, 0, 3), down, [(x * s, y) for x, y in pts], wide, up=(0, 1, 0)), WHITE, False, least=.05)
        for x, y, q in ((2.25, .22, .32), (3.20, .66, .24)):                  # eye spots that frighten what hunts it
            hexa = lambda k, x=x, y=y, q=q: [window((x * s, y, 3), down, [(math.cos(a) * q * k, math.sin(a) * q * k * .8) for a in np.arange(6) * math.pi / 3], up=(0, 1, 0))]      # noqa: E731
            w.mark(hexa(1.0), SEA, False, least=.05)
            w.mark(hexa(.5), WHITE, False, least=.05)
        seeds = [(s * x, y, z) for x, y, z in ((1.95, -1.15, 3.0), (2.55, -.95, 3.1), (3.15, -.60, 3.35), (3.75, -.05, 3.75), (4.30, .60, 4.2), (4.72, 1.35, 4.8))]
        parts = [[(1.55, -1.9), (2.6, -1.7), (2.9, -.62), (1.75, -.86)], [(2.6, -1.7), (4.1, -.4), (4.0, .32), (2.9, -.62)], [(4.1, -.4), (5.2, 1.3), (5.0, 1.72), (4.0, .32)]]
        crust(b, "Fin" + tag, "Fin" + tag + "Glow", w, [window((0, 0, 3), down, [(x * s, y) for x, y in q], up=(0, 1, 0)) for q in parts], seeds, .17, .12, facing=(-.35 * s, -.25, .9), least=.12)
        b.put("Fin" + tag, w)
        for i, (x, y, z, q) in enumerate(((2.30, -1.36, 2.92, 1.0), (3.20, -.80, 3.24, .62), (4.00, .04, 3.80, .82))):        # blades on the front edge
            spur = G.fin((x, y, z), (.55, -1, .25), (1, .2, .2), .62 * q, .20 * q, BLADE)
            b.put("Fin" + tag, spur if s > 0 else G.mirror(spur), studs=False)

    # ---- head: a wide maw between two pincers
    P, K = np.array((0, -1.75, 2.86)), 1.34

    def h(*shapes):
        return [(move(s, rot=(4, 0, 0))[0] * K + P, s[1]) for s in shapes]

    b.part("Head", "Body", "part", "nod", tuple(P + (0, .3, 0)))
    skull = hull([(.80, .55, .70), (1.05, .35, .10), (.84, .4, -.34), (.46, -.80, .74), (.98, -.72, .46), (.94, -.80, -.12), (.42, -1.36, .30), (.70, -1.22, .16), (.62, -1.24, -.10), (.30, -1.38, .0)], True)
    brow = hull([(.36, -1.16, .48), (.48, -1.34, .40), (1.06, -.86, .70), (1.34, -.24, .86), (1.14, -.66, .50), (.54, -1.20, .32), (.66, -.30, .74)])
    head = F.skin(h(skull), 190, .06, 3, True).paint(flank)
    head.c = [np.array(MAW, float) if F.normal(q)[2] < -.5 and q.mean(0)[1] < P[1] - .2 * K else c for q, c in zip(head.q, head.c)]
    look = np.array((-.62, .76, -.10))
    eye = h((np.array([(.86, -.90, .30)]), []))[0][0][0]
    b.part("HeadFace", "Head", "face")
    b.part("HeadGlow", "Head", "glow", glow=GLOW)
    head.mark([window(eye, look, [(-.36, -.14), (-.26, .18), (.36, .28), (.42, .0), (.04, -.24)], deep=.6)], (24, 12, 34))
    light = head.inlay([window(eye, look, [(-.25, -.08), (-.17, .07), (.25, .19), (.29, .02), (.02, -.14)], deep=.6)], GLOW, .04)
    b.put("HeadGlow", light)
    for s in "LR":
        b.lid(s, light, TEAL)
    at = lambda q: h((np.array(q, float).reshape(-1, 3), []))[0][0]                                             # noqa: E731
    lid = F.bare(h(*both(brow))).paint(cream)               # pale brows with a crack of fire in each
    fire = lid.inlay(stroke(at((.80, -.80, .62))[0], (-.25, .75, -.62), [(-.62, -.10), (-.28, .06), (.02, -.05), (.30, .12), (.66, .10)], (.02, .09, .06, .09, .02), deep=.7), GLOW, .025)
    b.put("HeadGlow", fire)
    b.put("Head", lid, studs=False)
    bow = at([(.66, -.24, .66), (1.14, .14, 1.12), (1.32, .80, 1.42), (1.02, 1.42, 2.08)])
    great = [G.horn(bow, .34, BLADE, 0, keel=.4, socket=TEAL), G.cuffs(bow, .34, (.17, .33, .49), .065, [(0, (214, 196, 190)), (.5, WHITE), (1, (255, 255, 255))], keel=.4), G.horn(at([(1.00, .02, .20), (1.42, .34, .34), (1.62, .84, .74)]), .22, BLADE, 0, keel=.5, socket=TEAL)]
    b.put("Head", *great, *[G.mirror(q) for q in great], *[G.fin(at((0, y, z))[0], (0, .6, 1), (0, 1, -.2), .80 * q, .22 * q, BLADE) for y, z, q in ((-1.06, .50, .60), (-.68, .68, 1.0), (-.22, .72, .78))], studs=False)
    for s in (1, -1):                                       # war paint under the eyes
        head.mark(stroke(at((.72 * s, -1.2, .02))[0], (-.45 * s, 1, 0), [(-.30, .0), (0, .05), (.30, .0)], (.03, .13, .03), deep=.5), WHITE, False)
    b.put("Head", head)
    pin = [(.86, -.45, -.12), (1.36, -1.05, -.32), (1.42, -1.75, -.36), (1.06, -2.38, -.24), (.60, -2.72, .02)]
    b.solid("Head", h(*both(loft(curve(pin, 7), [(.30, .26), (.31, .27), (.29, .26), (.26, .23), (.21, .19), (.15, .14), (.08, .08), 0], 6))),
            lambda c, n: np.where((c[:, 1] > P[1] - 1.05 * K)[:, None], hide(c, n), mix((206, 176, 170), BONE, .55 + .6 * n[:, 2])))
    b.solid("HeadGlow", h(*both(loft([(1.385, -1.12, -.33), (1.41, -1.22, -.34)], [(.335, .30), (.335, .30)], 6), loft([(1.42, -1.62, -.36), (1.41, -1.73, -.36)], [(.315, .29), (.31, .285)], 6))), GLOW)
    top = curve([(.88, -.62, -.12), (.74, -1.10, -.11), (.36, -1.36, -.10), (0, -1.40, -.10)], 6)
    p = top[[1, 2, 3, 4, 5]]
    o = np.array([(1, -.4, 0), (.9, -.6, 0), (.6, -.9, 0), (.3, -1, 0), (.1, -1, 0)], float)
    o /= np.linalg.norm(o, axis=1, keepdims=True)
    size = np.array((.075, .085, .095, .12, .09))
    b.solid("HeadFace", h(*both(*_fins.teeth(p, o, size, size * 3.4, .1))), BONE)
    hinge = np.array((0, -.30, -.20))
    b.part("Jaw", "Head", "part", "snap", tuple(h((hinge[None], []))[0][0][0]))
    open_ = lambda *q: h(*[move(s, rot=(24, 0, 0), about=hinge) for s in q])                                    # noqa: E731
    open_local = lambda q: move((np.array(q, float), []), rot=(24, 0, 0), about=hinge)[0]                       # noqa: E731
    jaw = F.skin(open_(hull([(.88, -.10, -.16), (.84, -.15, -.56), (.86, -.95, -.18), (.72, -.95, -.54), (.62, -1.40, -.18), (.52, -1.36, -.46)], True)), 90, .04, 1, True).paint(hide)
    a = math.radians(28)
    jaw.c = [np.array(MAW, float) if F.normal(q) @ np.array((0, -math.sin(a), math.cos(a))) > .75 else c for q, c in zip(jaw.q, jaw.c)]
    b.put("Jaw", jaw)
    b.part("JawFace", "Jaw", "face")
    low = np.array([(.80, -.80, -.18), (.40, -1.36, -.18), (.24, -1.37, -.18), (.08, -1.38, -.18)])
    b.solid("JawFace", open_(*both(*_fins.teeth(low, np.array([(1, -.3, 0), (0, -1, 0), (0, -1, 0), (0, -1, 0)], float), (.08, .085, .075, .07), (.28, .30, .24, .26), .05, down=(0, 0, 1)))), BONE)
    tooth = G.claw(at(open_local([(.62, -1.18, -.20), (.78, -1.34, .12), (.70, -1.26, .52)])), .19, [(0, (206, 170, 150)), (.5, BONE), (1, (255, 255, 255))], cuff=G.GOLD)
    b.put("JawFace", tooth, G.mirror(tooth), studs=False)   # two tusks in the lower jaw
    b.part("JawGlow", "Jaw", "glow", glow=GLOW)
    b.solid("JawGlow", open_(loft([(0, -.30, -.12), (0, -.75, -.13), (0, -1.05, -.17)], [(.42, .06), (.34, .06), (.12, .03)], 6)), GLOW)

    # ---- the whip: up and over like a scorpion's, a meteor at its end
    line = curve([(0, 2.1, 2.54), (.05, 3.0, 2.30), (.16, 3.95, 2.42), (.30, 4.75, 3.15), (.34, 5.05, 4.25), (.25, 4.75, 5.20)], 12)
    r = np.linspace(.32, .13, 13)
    b.part("Tail", "Body", "part", "swish", (0, 2.1, 2.54))
    b.part("Tail2", "Tail", "part", "swish", tuple(line[6]))
    b.part("Tail2Glow", "Tail2", "glow", glow=GLOW)
    b.put("Tail", F.skin([loft(line[:7], r[:7], 7)], 110, .045, 1).paint(hide))
    b.put("Tail2", F.skin([blob(line[6], (r[6],) * 3), loft(line[6:], r[6:], 7, (1, 0, 0))], 130, .04, 1).paint(hide))
    for i in range(1, 11):
        p, t, side = F.along(line, i)
        up = np.cross(side, t)
        up = up if up @ np.array((0, .4, 1) if i < 6 else (0, 1, .1)) > 0 else -up
        q = (1, .55, .78)[i % 3] * (1 - .03 * i)
        b.put("Tail" if i < 6 else "Tail2", G.fin(p + up * r[i] * .9, up + t * .8, t, .62 * q, .19 * q, BLADE), studs=False)
    c = line[-1] + (0, -.22, .42)
    rough = [np.array(q, float) / np.linalg.norm(q) for q in ((1, 0, .2), (-1, .1, -.1), (0, 1, .1), (.1, -1, .2), (.2, .1, 1), (-.1, -.2, -1), (.7, .7, .7), (-.7, -.6, .6), (.6, -.7, -.6), (-.6, .8, -.5), (-.6, .5, .8), (.8, -.5, .7))]
    ball = F.skin([hull([c + q * (.78 if i % 3 else .92) for i, q in enumerate(rough)]), blob(c, (.66, .70, .66))], 70, .05, 1)
    b.put("Tail2Glow", ball)
    # plates in the pattern of a football, where never more than three gaps meet: with others the fire between them makes a cross with bent arms
    g = (1 + math.sqrt(5)) / 2
    even = [q for s in (1, -1) for t in (1, -1) for x, y in ((s, t * g), (s * g, t / g)) for q in ((0, x, y), (x, y, 0), (y, 0, x))] + [(s, t, u) for s in (1, -1) for t in (1, -1) for u in (1, -1)]
    even = [F.A(q, float) / np.linalg.norm(q) for q in even]
    b.put("Tail2", ball.plates([c + q * .8 for q in even], rock, .085, .11, .8))
    for q, k in ((rough[4], 1.0), (rough[7], .72), (rough[11], .85)):
        b.put("Tail2", G.thorn(c + q * .74, q, 1.0 * k, .22 * k, BLADE, scale=ROCK), studs=False)

    # coral that has grown on its shoulders, and three rune stones from its star that float over it
    for x, y, q, k in ((1.12, .25, .95, 1), (-1.05, .62, .75, 2)):
        a, o = G.spot(body, (0, y, 2.75), (0, 1, 0), 52 * np.sign(x))
        b.put("Body", G.coral(a, o + (0, .2, .5), q, [(0, (170, 40, 80)), (.6, (255, 92, 120)), (1, (255, 178, 170))], 4, seed=k, tips=WHITE), studs=False)
    b.part("Runes", "Body", "part", "float", (0, 1.75, 5.0))
    b.part("RunesGlow", "Runes", "glow", glow=GLOW)
    slab, sign = G.split(G.runes((0, 1.75, 5.0), 1.35, 3, .66, ROCK, GLOW, seed=4), GLOW)
    b.put("Runes", slab, studs=False)
    b.put("RunesGlow", sign, studs=False)

    b.part("Rocks", "Tail2", "part", "orbit", tuple(c))    # splinters that circle the meteor
    for i, (a, z, q) in enumerate(((10, .20, .30), (128, -.15, .23), (245, .10, .27))):
        o = c + (math.cos(math.radians(a)) * 1.55, math.sin(math.radians(a)) * 1.55, z)
        b.solid("Rocks", [hull([o + np.array(k, float) * q for k in ((1, .1, .3), (-.9, .3, .1), (.1, 1, -.2), (.2, -.9, .2), (.2, .2, 1.1), (-.1, -.2, -1.0), (.7, .6, .7), (-.6, -.7, .5))])], stone)

    b.spot("Mouth", h((np.array([(0, -1.3, -.3)]), []))[0][0][0], "Head")
    b.spot("Stone", c, "Tail2")
    b.spot("WingL", (4.9, 1.9, 5.0), "FinL")
    b.spot("WingR", (-4.9, 1.9, 5.0), "FinR")
    return _fins.by_length(b, 12.75)
