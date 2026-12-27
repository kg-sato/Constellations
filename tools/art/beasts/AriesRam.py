"""AriesRam (Cosmic): the ram of the golden fleece. Its horns are two galaxies: they wind three times round a burning core, stars in their arms; its fleece is
made of blocks of gold that hang on it like the walls of a treasury.

MOVE: it lowers its head and scrapes with FL (0.0 to 0.6 s), rises a little on its hind legs (0.6 to 0.9 s), butts the air with all its weight (0.9 to 1.1 s) and
stands like a rock while everything shakes (to 1.7 s), then lifts its head slowly (to 2.4 s).
EFFECT: at the butt a ring as if a gong were struck, three circles one after the other from Horns (gold 255, 206, 70, coral 255, 110, 120, gold), flat, up to 14 studs
wide; the cores of both galaxies (CoreL, CoreR) flash and throw their stars outwards in a spiral; blocks of the fleece jump up and settle, back to front."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _blocks as K  # noqa: E402
import _face as H  # noqa: E402
import _gear as G  # noqa: E402
import _hair as W  # noqa: E402
import _s12_zodiac as Z  # noqa: E402
import _s8_hoof as hoofs  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, curve, flip, gem, hull, loft, mix, move, window  # noqa: E402

GOLD, HONEY, AMBER, BRONZE = (255, 196, 44), (255, 236, 140), (232, 138, 20), (150, 74, 22)
CREAM, SAND, DARK = (255, 244, 222), (222, 178, 146), (74, 34, 34)
CORAL, ROSE = (246, 82, 96), (255, 170, 150)
LIGHT = (255, 72, 92)
METAL = Z.tone(BRONZE, HONEY, .42, .60)


def hide(c, n):
    return mix(CREAM, SAND, np.clip(.34 - .75 * n[:, 2], 0, 1))


def leg(b, tag, hip, knee, hock, foot, r):
    up, low, feet = hoofs.limb(hip, knee, hock, foot, r, (150, 190), w=.92, l=1.05, h=.58)
    b.leg(tag, hip, knee, up.paint(hide), low.paint(hide).mark(F.below(foot[2] + .98 if len(foot) > 2 else .98), DARK, **F.ROUND))
    b.solid("Shin" + tag, feet, Z.tone(BRONZE, GOLD, .5, .6))
    k, w = np.array(knee, float), np.array(hock, float)
    b.put("Shin" + tag, G.strap(low, w * .55 + np.array((*foot, 0)[:3]) * .45 + (0, .04, .20), (0, .05, 1), .26, [(0, (120, 30, 48)), (1, CORAL)], G.GOLD, .08, 8), studs=False)
    for i, q in enumerate((.17, .14)):                      # curls behind the cannon bone
        b.solid("Shin" + tag, [K.block(w * (.95 - .35 * i) + np.array((*foot, 0)[:3]) * (.05 + .35 * i) + (0, r[2] * 1.05, .24), (q * 1.2, q, q), (20, 0, 15 * i), .28)], fleece(i * 2))
    c = k + (0, -r[1] * .74, 0)                             # a guard of gold on the knee of the forelegs
    if tag[0] == "F":
        b.solid("Shin" + tag, [hull([c + np.array(p) * (r[1] / .36) for p in ((-.30, .10, .24), (.30, .10, .24), (0, .02, .48), (-.34, .16, -.10), (.34, .16, -.10), (0, .02, -.54), (0, -.20, .06), (-.18, -.10, .16), (.18, -.10, .16))])], METAL)
    # blocks of fleece hang over the elbow and the thigh
    front = tag[0] == "F"
    s = np.sign(hip[0])
    h = np.array(hip, float)
    for i, (f, y, q) in enumerate(((.20, -.26, .38), (.30, .26, .42), (.66, .02, .34))):
        c = h * (1 - f) + k * f + (s * r[0][0] * (.80 - .22 * f), y * r[0][1] * 1.5, 0)
        b.solid("Leg" + tag, [K.block(c, (q * .80, q, q * .92), (0, 0, 9 * (i % 3 - 1)), .28)], fleece(i, 1.0 if front else .92))


def fleece(i, k=1.0):
    """every block has its own step of gold"""
    top = [(255, 232, 118), (255, 200, 48), (255, 216, 80), (255, 188, 34), (255, 240, 150)][i % 5]
    low = [(238, 142, 26), (222, 112, 20), (236, 134, 26), (214, 104, 24), (246, 160, 40)][i % 5]
    return lambda c, n: mix(low, top, np.clip(.50 + .62 * n[:, 2], 0, 1)) * k


def galaxy(b, h, at, k):
    """the horns: they leave the brow outwards, then wind twice round a burning core; the wheel they form is turned to the front, so that one sees it as a galaxy"""
    b.part("HornGlow", "Head", "glow", glow=LIGHT)
    turn_ = math.radians(40)
    out, back = np.array((math.cos(turn_), -math.sin(turn_), 0)), np.array((math.sin(turn_), math.cos(turn_), 0))
    mid, up = np.array((1.62, .30, .20)), np.array((0, 0, 1.0))
    t = np.linspace(0, 1, 26)
    a = math.radians(98) + 2 * math.pi * 2.15 * t
    rad = 1.46 * (1 - t) ** .86 + .14
    wheel = mid + back * (-np.cos(a) * rad)[:, None] + up * (np.sin(a) * rad)[:, None] + out * (.62 * t ** 1.3)[:, None]
    path = np.vstack([[(.20, -.16, .56), (.52, -.02, 1.02)], wheel])
    shape, thread = Z.ribbed(path, .47, 26, .10, 6, out, .95, .15, .74, .10, side=out, out=.98)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    s /= s[-1]
    ramp = [(0, (134, 52, 34)), (.10, AMBER), (.34, GOLD), (.66, HONEY), (.86, ROSE), (1, (255, 226, 214))]
    for q, tag in ((1, "L"), (-1, "R")):
        g = (lambda z: z) if q > 0 else flip
        b.solid("Head", h(g(shape)), Z.rings(ramp, 26, .10, 6))
        b.solid("HornGlow", h(g(thread)), LIGHT)
        w = Z.unit(np.array(at(*(out * (q, 1, 1)))) - at(0, 0, 0))
        hub = np.array(at(*((mid + out * .62) * (q, 1, 1))))
        # the core: a star in a star; smaller ones ride on the arms
        b.solid("HornGlow", [gem(hub + w * .20, w, 8, .50 * k, .21 * k, .22), gem(hub + w * .12, w, 4, .80 * k, .13 * k, .10, 22)], LIGHT)
        for i in (4, 7, 10, 12, 14, 16, 18, 20):
            p = np.array(at(*(path[i] * (q, 1, 1))))
            b.solid("HornGlow", [gem(p + w * (.47 * (1 - s[i]) ** .74 * k + .03), w, 4, .27 - .008 * i, .085, .08)], LIGHT)
        b.spot("Core" + tag, hub + w * .4, "Head")
    ring = Z.ring(path[0] * .3 + path[1] * .7, path[1] - path[0], .47, .20, .10, 12)
    b.solid("Head", h(*both(ring)), Z.tone((120, 30, 48), CORAL, .5))


def build():
    b = F.Beast("AriesRam", "Cosmic", 7.8, 11.0)
    b.part("Body", None, "part", "breathe", (0, .2, 3.2))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)

    # ---- body: a chest like a gate, the head carried high
    body = F.skin([loft([(0, -1.75, 3.55), (0, -1.25, 3.45), (0, -.4, 3.35), (0, .5, 3.30), (0, 1.3, 3.30), (0, 1.95, 3.20)],
                        [(.80, .85, .95), (1.12, 1.05, 1.20), (1.12, 1.0, 1.10), (1.04, .92, .98), (1.00, .88, .92), (.62, .58, .60)], 9, square=.88),
                   loft([(0, -1.20, 3.70), (0, -1.75, 4.45), (0, -2.00, 5.10)], [(.86, .95), (.70, .80), (.52, .58)], 8, (0, 1, 0)), *both(blob((.42, -1.85, 3.25), (.55, .52, .80)))], 420, .06, 1, True).paint(hide)
    b.put("Body", body)
    ground = Z.Ground(body)

    # ---- the golden fleece: blocks in courses round the body, large on the back, small at the hem; dark joints between them
    under = F.skin([loft([(0, -1.35, 3.60), (0, -.5, 3.50), (0, .6, 3.45), (0, 1.5, 3.42), (0, 2.15, 3.35)], [(1.20, 1.10, .80), (1.32, 1.20, .84), (1.26, 1.12, .80), (1.18, 1.06, .78), (.66, .66, .56)], 9, square=.9)], 260, .07, 1, True)
    b.put("Body", under.paint(lambda c, n: mix((126, 58, 22), AMBER, np.clip(n[:, 2], 0, 1) * .6)), studs=False)
    cloth, blocks = Z.Ground(under), []
    rnd, k = np.random.default_rng(5), 0
    for j, y in enumerate(np.linspace(-1.10, 1.95, 6)):
        for a in (0, 31, 62, 92, 122):
            t = math.radians(a + (15 if j % 2 else 0))
            hit = cloth.hit((0, y, 3.45), (math.sin(t), 0, math.cos(t)))
            k += 1
            if hit is None or (j % 2 and a == 122):
                continue
            q = np.interp(a, (0, 60, 130), (.46, .43, .34)) * (1.18, .86, 1.0, .78, 1.10)[(k * 3) % 5]
            sh = K.block(hit[0] + hit[1] * q * rnd.uniform(-.10, .30), (q, q * rnd.uniform(.92, 1.15), q * rnd.uniform(.82, 1.05)), (rnd.uniform(-7, 7), rnd.uniform(-7, 7), rnd.uniform(-12, 12)), .28)
            got = [sh] if a == 0 and not j % 2 else both(sh)
            blocks += got
            b.solid("Body", got, fleece(k * 3 + int(a) % 4))
    # a ruff of blocks up the back of the neck and round the chest
    for i, (x, y, z, q) in enumerate(((0, -.95, 4.75, .46), (0, -1.28, 5.35, .38), (.52, -1.05, 4.45, .42), (.62, -1.45, 4.95, .34), (.86, -1.45, 4.15, .40), (.80, -1.85, 3.72, .36), (.42, -2.22, 3.95, .36), (0, -2.38, 3.62, .40), (.46, -2.20, 3.28, .33), (.0, -2.20, 2.95, .32), (.88, -1.70, 3.10, .32))):
        sh = K.block((x, y, z), (q, q * .9, q * .86), (10, 18 * np.sign(x), 14 * np.sign(x)), .26)
        b.solid("Body", [sh] if x == 0 else both(sh), fleece(i * 2 + 1))
    # Aries on both flanks: a bent line of four stars, set as stones into the fleece
    lines, stars, _ = Z.sky(Z.Ground(F.bare(blocks)), (0, .55, 3.62), (-1, 0, .0), [(-1.10, -.28, 1.3), (-.70, .16, 1.6), (.45, .42, 1.3), (1.30, -.10, 1.1)], [(0, 1), (1, 2), (2, 3)], 1.0, .09, .25, step=.18, lift=.05)
    b.solid("BodyGlow", lines + stars, LIGHT)
    # sparks of light in the joints of the fleece
    for y, a in ((-.85, 40), (-.2, 68), (.45, 40), (1.1, 68), (1.6, 40), (.8, 14), (-.5, 14)):
        t = math.radians(a)
        p, n = cloth.hit((0, y, 3.45), (math.sin(t), 0, math.cos(t)))
        b.solid("BodyGlow", both(move(hull([(x * .10, z * .22, u * .16) for x in (-1, 1) for z in (-1, 1) for u in (-1, 1)]), p + n * .10, (0, a, 0))), LIGHT)

    front, hind = ((.54, .66), .41, .32), ((.58, .84), .43, .31)
    leg(b, "FL", (.78, -1.25, 3.00), (.92, -1.62, 1.98), (.92, -1.62, 1.12), (.94, -1.88), front)
    leg(b, "FR", (-.78, -1.25, 3.00), (-.92, -1.10, 1.95), (-.92, -1.00, 1.12), (-.94, -1.18), front)
    leg(b, "HL", (.72, 1.35, 3.00), (.88, 1.02, 2.05), (.88, 1.86, 1.26), (.90, 1.62), hind)
    leg(b, "HR", (-.72, 1.35, 3.00), (-.88, 1.25, 2.02), (-.88, 2.20, 1.28), (-.90, 2.02), hind)

    # ---- the bell: a gong of gold on a red collar
    neck_line = ((0, -1.72, 4.40), (0, -.42, .90))
    c = G.collar(body, *neck_line, .30, [(0, (110, 24, 44)), (.5, (206, 48, 70)), (1, ROSE)], G.GOLD, None, .5, 0)
    b.put("Body", c, studs=False)
    p = ground.hit((0, -1.72, 4.30), (0, -1, -.35))[0]
    b.part("Bell", "Body", "part", "sway", tuple(p + (0, -.18, -.05)))
    b.put("Bell", G.place(G.bell(.92), p + (0, -.34, -.02), (0, -1, 0)), studs=False)
    b.spot("Bell", p + (0, -.5, -.8), "Bell")

    # ---- head: a wedge that has broken gates, a plate of gold on its brow
    P, KK = np.array((0, -2.15, 5.45)), 1.36
    h = H.placed(P, KK, (22, 0, 0))
    at = lambda *q: h((np.array([q], float), []))[0][0][0]                                                          # noqa: E731
    b.part("Head", "Body", "part", "nod", tuple(P + (0, .40, -.10)))
    b.part("HeadFace", "Head", "face")
    skull = hull([(.38, .42, .46), (.42, -.30, .60), (.54, .05, .20), (.50, -.46, .06), (.38, .40, -.36), (.38, -.50, -.30)], True)
    muzzle = hull([(.29, -.40, .46), (.19, -1.16, .26), (.27, -1.38, .10), (.31, -1.34, -.10), (.27, -1.26, -.26), (.38, -.52, -.30)], True)
    roman = hull([(.17, -.34, .68), (.13, -.95, .48), (.17, -1.25, .24), (.24, -.9, .26), (.27, -.3, .44)], True)               # the bent nose of a ram
    brow = hull([(.10, -.56, .52), (.15, -.82, .46), (.52, -.58, .54), (.66, -.16, .62), (.58, -.38, .34), (.15, -.76, .32), (.38, -.10, .64)])
    cheek = hull([(.40, -.66, .0), (.64, -.24, .08), (.64, .08, -.22), (.48, -.46, -.36), (.36, -.34, -.12)])
    head = F.skin(h(skull, muzzle, roman, *both(brow, cheek)), 420, .042, 1, True).paint(hide)
    head.mark([window(at(0, -1.36, .02), (0, .95, .15), [(-.26, .14), (.26, .14), (.30, -.06), (.16, -.24), (-.16, -.24), (-.30, -.06)], size=KK, deep=.32)], DARK, False, least=.05)
    head.mark([window(at(.5, -.95, .0), (-1, .2, 0), [(-.34, .10), (.24, .0), (.30, -.14), (-.34, -.10)], size=KK, deep=.6)], SAND, least=.1)
    H.eyes(b, head, at(.40, -.66, .20), (-.56, .82, .02), LIGHT, SAND, DARK, size=1.08, deep=.75)
    b.solid("Head", h(gem((0, -.52, .66), (0, -.60, .80), 4, .44, .20, .12)), METAL)
    b.solid("HeadGlow", h(gem((0, -.56, .72), (0, -.60, .80), 4, .26, .11, .12)), LIGHT)
    for s, tag in ((1, "L"), (-1, "R")):
        e = hull([(.40, .10, .16), (.44, .30, .00), (.92, .26, -.10), (.80, .40, -.26), (1.10, .46, -.42), (.68, .16, -.16)])
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(at(.42 * s, .2, .06)))
        b.put("Ear" + tag, F.bare(h(e if s > 0 else flip(e))).paint(hide))
    hinge = np.array((0, -.24, -.26))
    b.part("Jaw", "Head", "part", "snap", tuple(at(*hinge)))
    open_ = lambda *q: h(*[move(s, rot=(11, 0, 0), about=hinge) for s in q])                                        # noqa: E731
    jaw = F.skin(open_(hull([(.32, -.10, -.26), (.30, -.18, -.56), (.25, -1.16, -.28), (.21, -1.22, -.42), (.15, -1.0, -.58)], True)), 110, .04, 1, True).paint(hide)
    b.put("Jaw", H.roof(jaw, (150, 44, 60), lambda c, n: n[2] > .75))
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", open_(*H.teeth((.06, -1.14, -.30), (.22, -.98, -.29), 3, -.14, .06)), (255, 252, 244))
    for i, (x, y, z, q) in enumerate(((0, -.98, -.74, .20), (0, -.90, -1.02, .15), (.16, -.72, -.70, .17))):         # a beard of small blocks
        sh = K.block((x, y, z), (q, q * .9, q), (12, 0, 0), .26)
        b.solid("Jaw", open_(*([sh] if x == 0 else both(sh))), fleece(i * 2))
    for i, (x, y, z, q) in enumerate(((0, -.12, .86, .30), (0, .28, .74, .32), (0, -.42, .84, .19), (.26, .42, .46, .28))):       # curls between the horns
        sh = K.block((x, y, z), (q, q, q * .8), (8, 0, 10), .26)
        b.solid("Head", h(*([sh] if x == 0 else both(sh))), fleece(i * 2 + 1))
    galaxy(b, h, at, KK)
    b.spot("Horns", at(0, -1.0, .8), "Head")
    b.spot("Mouth", at(0, -1.3, -.3), "Jaw")

    # ---- a tail of three blocks, stars that travel round it
    b.part("Tail", "Body", "part", "wag", (0, 2.15, 3.45))
    for i, (y, z, q) in enumerate(((2.35, 3.40, .36), (2.62, 3.08, .32), (2.74, 2.72, .24))):
        b.solid("Tail", [K.block((0, y, z), (q, q * .86, q), (-22, 0, 0), .26)], fleece(i * 2 + 1))
    b.part("Star", "Body", "part", "orbit", (0, 0, 3.6))
    b.part("StarGlow", "Star", "glow", glow=LIGHT)
    for i, (a, r, z, q) in enumerate(((20, 2.75, 5.0, .34), (75, 3.0, 4.2, .22), (140, 2.8, 5.3, .30), (200, 3.0, 4.5, .20), (255, 2.7, 5.1, .34), (315, 3.0, 4.0, .24))):
        t = math.radians(a)
        p = np.array((math.sin(t) * r, math.cos(t) * r, z))
        b.solid("StarGlow", [gem(p, (math.sin(t), math.cos(t), 0), 4, q, q * .30, .09)], LIGHT)
        if i % 2 == 0:
            b.solid("Star", [K.block(p + (0, 0, -.62), (.13, .13, .13), (30, 20 * i, 40), .28)], fleece(i))
    b.spot("HoofFL", (.94, -2.1, .3), "ShinFL")
    return b
