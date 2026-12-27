"""StarhopKangaroo (Supreme): the star boxer. A titan on two long feet and a tail in armour, a champion's belt round its waist, a guard round its head, and on its
fists two comets: smooth round gloves with a star of light, their tails streaming back over its arms.

MOVE: 2.0 s. 0 to .3 it bounces once on its feet and draws the right fist back; .3 to .5 a straight left (ArmL, ForeL); .6 to .8 a straight right (ArmR, ForeR);
.9 to 1.3 it leans back on its tail and brings the left up from below, a hook that lifts it off the ground; 1.5 it lands, both fists up; 2.0 rest.
EFFECT: each punch leaves the bright line of a comet behind FistL or FistR, gold (255, 222, 104) with a mint edge; where it ends a five-pointed star of light bursts,
the third one twice as large, high over its head, and breaks into small stars that hop over the ground three times; dust rings at both feet when it lands."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, gem, horn, hull, loft, mix, window
from beasts import _brute
from beasts import _face
from beasts import _gear as G
from beasts import _hair as H
from beasts import _s16_dawn as D

A = np.array
MINT, FOAM, SEA, CREAM, SAND = (96, 226, 206), (188, 255, 236), (26, 122, 142), (255, 246, 224), (232, 200, 178)
VIOLET, PLUM, NIGHT, ROSE = (104, 66, 204), (62, 36, 136), (34, 22, 82), (255, 110, 150)
FIST = (150, 96, 250)
GOLD, HONEY, BRONZE = D.GOLD, D.HONEY, D.BRONZE
LIGHT = (255, 222, 104)
STEEL = [(0, NIGHT), (.5, PLUM), (1, VIOLET)]
fur = D.tone(SEA, FOAM, .46, .58)
FUR = [(0, SEA), (.45, MINT), (1, FOAM)]
WOOL = [(0, SAND), (.5, CREAM), (1, (255, 255, 250))]
TRAIL = [(0, ROSE), (.25, GOLD), (.55, HONEY), (.8, FOAM), (1, (255, 255, 255))]


def lit(b, part, piece):
    """puts a piece of gear on a part, its light on the glow part"""
    a, g = G.split(piece, LIGHT)
    b.put(part, a, studs=False)
    if g.q:
        b.part(part + "Glow", part, "glow", glow=LIGHT)
        b.put(part + "Glow", g)


def leg(b, tag, hip, knee, hock, foot):
    s = 1 if hip[0] > 0 else -1
    up, low, claws = F.limb(hip, knee, hock, foot, ((.86, 1.30), .66, .42), (170, 230), (.10, .30), w=1.35, l=3.3, h=.62, toes=3, claw=1.5)
    up.paint(fur)
    for (y, z), q in zip(((.05, .10), (.62, .46), (-.52, -.34), (.34, -.66)), (.50, .22, .20, .15)):     # stars on the haunch
        up.mark(F.at(A(hip) * .6 + A(knee) * .4 + (0, y, z), F.star((0, 0, 0), (-s, 0, 0), 4, q, q * .30)), CREAM, False)
    b.leg(tag, hip, knee, up, low.paint(fur))
    b.solid("Shin" + tag, claws, D.gold)
    k, w = A(knee, float), A(hock, float)
    d = D.unit(k - w)
    o = D.unit(A((0, -1, 0)) - d * (A((0, -1, 0)) @ d))
    lit(b, "Leg" + tag, G.place(G.pauldron(.95, G.GOLD, STEEL, lames=2, light=LIGHT), k + o * .55 + (.12 * s, 0, .18), o + (.35 * s, 0, .35), d + (0, 0, .4)))
    lit(b, "Shin" + tag, G.place(G.greave(.70, G.GOLD, STEEL, light=LIGHT), k * .42 + w * .58 + o * .44, o, d))
    b.spot("Foot" + tag, (foot[0], foot[1] - 1.2, .1), "Shin" + tag)


def glove(b, tag, s, wrist, way, trail):
    """a comet for a fist: a smooth round glove with one star of light, a cuff of gold, a tail of streaming light"""
    n = "Fore" + tag
    w, d = A(wrist, float), D.unit(way)
    c = w + d * .78
    b.part(n + "Glow", n, "glow", glow=LIGHT)
    u = D.unit(A((0, 0, 1)) - d * d[2])
    r = np.cross(d, u)
    rim, night = A(FIST, float), A(NIGHT, float)
    fist = F.skin([loft([w + d * q for q in (.05, .34, .80, 1.28, 1.66)], [(.56, .54), (.92, .86), (1.06, .98), (.96, .90), (.52, .50)], 12, u),        # the fist, and the thumb across it
                   loft(curve([c + r * s * .86 - d * .34 - u * .30, c + r * s * 1.02 + d * .22 - u * .12, c + r * s * .62 + d * .74 + u * .02], 4), [.30, .36, .37, .34, .24], 8, u)], 190, .05, 3)
    b.put(n, fist.paint(lambda p, q: mix(night, rim, np.clip(((p - w) @ d) / 1.7 * .75 + .30 * q[:, 2] + .10, 0, 1))), studs=False)
    b.solid(n + "Glow", [gem(c + d * .90 + u * .10, d + u * .12, 5, .62, .26, .16)], LIGHT)
    b.solid(n, [loft([w - d * .34, w - d * .26, w + d * .06, w + d * .16], [(.56, .56), (.70, .70), (.70, .70), (.54, .54)], 10, u)], D.gold)      # the cuff
    # the tail of the comet
    t, rnd = D.unit(trail), np.random.default_rng(3)
    x = D.unit(np.cross(t, u if abs(t @ u) < .9 else r))
    y = np.cross(t, x)
    for i in range(9):
        a = i * 2.4
        o = x * math.cos(a) + y * math.sin(a)
        q = c - d * .12 + o * (.86 if i else .5) + t * .10
        long = (3.6, 2.7, 3.1, 2.2, 2.9, 2.0, 2.5, 1.8, 2.2)[i]
        path = curve([q, q + t * long * .35 + o * .30, q + t * long * .7 + o * .05 + (0, 0, .16), q + t * long + o * .22 + (0, 0, .42)], 10)
        lock = H.sweep(path, np.tile(o, (11, 1)), .34, .24, "flame", TRAIL, rnd.uniform(.97, 1.06), .1)
        b.put(n + "Glow" if i in (2, 5) else n, lock, studs=False)
    b.spot("Fist" + tag, c + d * 1.1, n)
    for i, (k, q) in enumerate(((.9, .24), (1.9, .18), (2.8, .13))):       # small stars that ride in it
        b.solid(n + "Glow", [gem(c + t * (k + .6) + y * (.95 - .2 * i) * (-1) ** i, y, 4, q * 1.4, q * .5, q * .6)], LIGHT)


def build():
    b = F.Beast("StarhopKangaroo", "Supreme", 8.0, 12)

    # ---- body: haunches below, the breast of a champion above
    b.part("Body", None, "part", "breathe", (0, .3, 4.6))
    body = F.skin([loft([(0, 1.55, 3.05), (0, 1.00, 3.55), (0, .55, 4.35), (0, .15, 5.35), (0, -.15, 6.30), (0, -.35, 7.05), (0, -.75, 7.75), (0, -1.05, 8.25)],
                        [(.72, .66), (1.42, 1.20), (1.36, 1.14), (1.32, 1.04), (1.82, 1.18), (1.60, 1.06), (.92, .84), (.70, .70)], 8, (0, 1, 0), square=.92),
                   *both(blob((.78, -1.05, 6.42), (.80, .46, .60), (-8, 0, 12)), blob((1.52, -.12, 6.92), (.66, .72, .60)), blob((.86, .95, 6.5), (.72, .46, .95)),
                         *[blob((.38, -.88 - .06 * i, 5.42 - .52 * i), (.36, .26, .25)) for i in range(3)])], 400, .06, 2, True).paint(fur)
    body.mark([window((0, -1, 5.0), (0, 1, 0), [(-.62, 1.35), (.62, 1.35), (.86, .5), (.80, -1.7), (-.80, -1.7), (-.86, .5)])], CREAM, False, least=.05)
    b.put("Body", body)
    b.put("Body", H.fur(body, [[(.62, -1.2, 6.55), (0, -1.35, 6.40), (-.62, -1.2, 6.55)], [(.70, -1.1, 7.05), (0, -1.3, 7.0), (-.70, -1.1, 7.05)]], (0, .05, -1), 1.35, 3, WOOL, "lock", 3, thick=.46, lift=1.0), studs=False)
    b.put("Body", H.fur(body, [[(1.0, 1.3, 5.6), (0, 1.35, 5.6), (-1.0, 1.3, 5.6)], [(1.1, 1.2, 6.5), (0, 1.3, 6.5), (-1.1, 1.2, 6.5)], [(.8, .7, 7.4), (0, .75, 7.45), (-.8, .7, 7.4)]], (0, .25, -1), 1.25, 4, FUR, "lock", 5, thick=.42), studs=False)
    # the belt of the champion of all skies
    ax = D.unit((0, -.42, .9))
    b.put("Body", G.strap(body, (0, .66, 4.12), ax, .62, STEEL, G.GOLD, .12, 14), studs=False)
    p, o = G.spot(body, (0, .66, 4.12), ax, 180, .5)
    big = H.join([G.plaque([(math.sin(t) * (1.02 if i % 2 else .86), math.cos(t) * (.94 if i % 2 else .80)) for i, t in enumerate(np.linspace(0, 2 * math.pi, 13)[:-1])], G.GOLD, [(0, (170, 40, 100)), (1, ROSE)], .10, .15, .12, .05, .16),
                  G.place(D.rays((0, 0, 0), (0, -1, 0), .12, 5, .66, D.RAMP, .26, (1, 1), thick=.42), (0, -.24, 0)), G.place(G.jewel(.24, None, G.GOLD, LIGHT, 5), (0, -.34, 0))])
    lit(b, "Body", G.place(big, p + o * .14, o, (0, 0, 1), 1.06))
    for a in (118, -118, 62, -62):
        q, w = G.spot(body, (0, .66, 4.12), ax, a, .5)
        b.put("Body", G.place(G.plaque([(-.34, .36), (.34, .36), (.40, 0), (.34, -.36), (-.34, -.36), (-.40, 0)], G.GOLD, STEEL, .08, .10, .10, .04, .3), q + w * .12, w, ax), studs=False)
    b.spot("Belt", p + o * .4, "Body")

    leg(b, "L", (1.18, .75, 3.65), (1.72, -.95, 2.75), (1.46, 1.35, 1.32), (1.50, -.05))
    leg(b, "R", (-1.18, .75, 3.65), (-1.72, -.65, 2.70), (-1.46, 1.75, 1.32), (-1.50, .55))

    # ---- arms: thick as legs, bound in cloth, a comet on each
    for tag, s, el, wr, way, trail in (("L", 1, (2.75, -1.15, 5.55), (2.05, -2.75, 6.10), (-.22, -1, .16), (.62, .80, .30)), ("R", -1, (-3.05, -.25, 5.80), (-2.72, -1.35, 7.35), (.25, -.75, .62), (-.45, .85, .22))):
        sh = (1.78 * s, -.20, 6.85)
        top, low = _brute.arm(sh, el, wr, (.82, .50, .66, .44), tris=(120, 110), back=(0, 1, -.2))
        _brute.put(b, tag, sh, el, top.paint(fur), low.paint(fur))
        e, w = A(el, float), A(wr, float)
        for q in (.36, .58, .80):                           # bandages
            b.put("Fore" + tag, G.strap(low, e * (1 - q) + w * q, w - e + A((0, .25 * (-1) ** int(q * 10), 0)), .24, CREAM, None, .07, 9), studs=False)
        glove(b, tag, s, w, way, trail)
        lit(b, "Arm" + tag, G.place(G.pauldron(1.12, G.GOLD, STEEL, lames=3, light=LIGHT), A(sh) + (.55 * s, -.02, .28), (s, -.12, .42), (0, .05, 1)))

    # ---- head: the long face of a kangaroo behind the guard of a boxer
    P, K = A((0, -1.20, 8.55)), 1.70
    h = _face.placed(P, K, (8, 0, 0))
    at = lambda *q: h((A([q], float), []))[0][0][0]                                                                # noqa: E731
    b.part("Head", "Body", "part", "nod", tuple(at(0, .15, -.2)))
    b.part("HeadFace", "Head", "face")
    skull = hull([(.36, .50, .40), (.42, -.30, .50), (.58, .04, .12), (.56, -.44, .02), (.42, .44, -.36), (.42, -.50, -.34)], True)
    nose = hull([(.32, -.36, .42), (.20, -1.10, .20), (.26, -1.30, .14), (.30, -1.30, -.08), (.27, -1.28, -.22), (.42, -.46, -.26), (.12, -1.42, .04)], True)
    ridge = hull([(.12, -.30, .62), (.10, -1.04, .30), (.20, -.98, .16), (.26, -.34, .40)], True)
    brow = hull([(.08, -.60, .46), (.13, -.88, .40), (.56, -.54, .58), (.72, -.06, .66), (.60, -.36, .36), (.13, -.80, .28), (.32, -.12, .60)])
    cheek = hull([(.38, -.76, -.04), (.66, -.26, .08), (.66, .10, -.20), (.56, -.30, -.42), (.36, -.56, -.24)])
    head = F.skin(h(skull, nose, ridge, *both(brow, cheek)), 330, .042, 1, True).paint(fur)
    _face.roof(head, (150, 34, 76), lambda c, n: n[2] < -.55 and c[1] < P[1] - .45 * K and c[2] < P[2] + .1)
    head.mark([window(at(0, -.9, -.02), (-1, .12, 0), [(-.62, .02), (.10, .10), (.46, -.02), (.50, -.4), (-.62, -.4)], size=K, deep=1.2)], CREAM)
    head.mark([window(at(0, -1.36, .08), (0, 1, -.35), [(-.24, .10), (.24, .10), (.26, -.04), (.10, -.18), (-.10, -.18), (-.26, -.04)], size=K, deep=.4)], NIGHT, False)
    _face.eyes(b, head, at(.42, -.62, .17), (-.62, .78, -.04), LIGHT, SEA, NIGHT, 1.32, .62)
    b.solid("HeadFace", h(*both(*[horn([(.13 + .05 * i, -1.22 + .16 * i, -.18), (.13 + .05 * i, -1.22 + .16 * i, -.36 + .02 * i)], .085, 4, 1, up=(0, 1, 0), full=0) for i in range(5)])), (255, 252, 240))
    hinge = A((0, -.26, -.26))
    b.part("Jaw", "Head", "part", "snap", tuple(at(*hinge)))
    open_ = lambda *q: h(*[F.move(s, rot=(13, 0, 0), about=hinge) for s in q])                                    # noqa: E731
    jaw = F.skin(open_(hull([(.40, -.14, -.22), (.38, -.26, -.58), (.23, -1.16, -.27), (.20, -1.22, -.42), (.15, -1.04, -.60), (.38, -.50, -.30)], True)), 90, .04, 1, True).paint(D.tone(SAND, CREAM, .55, .5))
    _face.roof(jaw, (150, 34, 76), lambda c, n: n @ A((0, -.36, .93)) > .8)
    b.put("Jaw", jaw)
    b.solid("Jaw", open_(*both(*[horn([(.12 + .055 * i, -1.10 + .15 * i, -.28), (.12 + .055 * i, -1.10 + .15 * i, -.12)], .07, 4, 1, up=(0, 1, 0), full=0) for i in range(4)])), (255, 252, 240))
    # the guard: a padded band over the brow, pads on the cheeks, a star of gold
    band = curve([at(-.70, .30, .26), at(-.66, -.24, .56), at(-.34, -.56, .72), at(0, -.64, .76), at(.34, -.56, .72), at(.66, -.24, .56), at(.70, .30, .26)], 8)
    b.solid("Head", [loft(band, [(.24, .15)] * 9, 6, (0, -.4, 1))], D.tone(NIGHT, VIOLET, .45, .6))
    b.solid("Head", [loft(band + (0, .02, .22), [(.07, .10)] * 9, 5, (0, -.4, 1))], D.gold)
    for s in (1, -1):
        b.put("Head", G.place(G.plaque([(-.30, .42), (.26, .44), (.36, .0), (.20, -.52), (-.22, -.42), (-.36, .0)], G.GOLD, STEEL, .08, .12, .14, .04, .2), at(.70 * s, -.02, -.02), (s, -.12, .05), (0, 0, 1), K * .80), studs=False)
    star = H.join([D.rays((0, 0, 0), (0, -1, 0), .06, 5, .52, D.RAMP, .22, (1, 1), thick=.42), G.jewel(.17, None, G.GOLD, LIGHT, 5)])
    lit(b, "Head", G.place(star, at(0, -.74, .80), (0, -.75, .66), (0, .6, .8), 1.25))
    for s, tag in ((1, "L"), (-1, "R")):                    # tall ears, the left one with a ring, the right one torn
        m = (lambda q: q) if s > 0 else flip
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(at(.34 * s, .16, .48)))
        e = curve([at(.30, .16, .46), at(.52, .24, .98), at(.70, .26, 1.50), at(.80, .18, 2.0)], 5)
        b.put("Ear" + tag, F.bare([m(loft(e, [(.18, .15), (.40, .18), (.46, .17), (.38, .13), (.22, .08), 0 if s > 0 else (.20, .06)], 6, (0, -1, .1)))]).paint(fur), studs=False)
        b.put("Ear" + tag, F.bare([m(loft(e[1:5] + (0, -.14, .02), [(.14, .05), (.29, .07), (.24, .06), (.06, .03)], 6, (0, -1, .1)))]).paint(lambda c, n: np.tile(A(ROSE, float), (len(c), 1))), studs=False)
    b.put("EarL", G.place(G.earring(.34, G.GOLD, ROSE), e[2] + (.34, -.06, -.02), (0, -1, 0)), studs=False)
    b.put("Head", H.fur(head, [[at(.56, .05, -.30), at(.40, .30, -.42)], [at(.60, .10, -.02), at(.44, .34, -.1)]], (.25, .8, -.6), .72, 2, FUR, "lock", 6, True, thick=.5), studs=False)
    b.spot("Mouth", at(0, -1.3, -.3), "Jaw")

    # five stars that hop round it all the time
    b.part("Stars", "Body", "part", "orbit", (0, .4, 3.4))
    b.part("StarsGlow", "Stars", "glow", glow=LIGHT)
    for i in range(5):
        a = 2 * math.pi * i / 5 + .3
        d = A((math.cos(a), math.sin(a), 0))
        p = A((0, .4, 3.4)) + d * 3.7 + A((0, 0, .7 * math.sin(2.5 * i)))
        b.solid("Stars" if i % 2 else "StarsGlow", [gem(p, d, 5, .42, .19, .14)], HONEY if i % 2 else LIGHT)

    # ---- the tail: a third leg in armour, a star for a mace
    line = curve([(0, 1.35, 3.15), (0, 2.45, 2.20), (0, 3.75, 1.25), (0, 5.05, .85), (0, 6.25, 1.05), (0, 7.05, 1.85)], 12)
    r = np.interp(np.linspace(0, 1, 13), [0, .2, .6, 1], [1.05, .90, .62, .34])
    b.part("Tail", "Body", "part", "swish", tuple(line[1]))
    b.part("Tail2", "Tail", "part", "swish", tuple(line[6]))
    b.part("Tail2Glow", "Tail2", "glow", glow=LIGHT)
    b.put("Tail", F.skin([loft(line[:7], [(q * .94, q) for q in r[:7]], 8)], 120, .06).paint(fur))
    b.put("Tail2", F.skin([blob(line[6], (r[6] * .94,) * 3), loft(line[6:], [(q * .94, q) for q in r[6:]], 8)], 110, .055).paint(fur))
    for i in range(1, 12):
        p, t, side = F.along(line, i)
        up = np.cross(side, t)
        up = up if up[2] > 0 else -up
        q, part = r[i], "Tail" if i < 6 else "Tail2"
        pts = [p + t * f + side * x * q + up * y * q for f in (-.34,) for x, y in ((-1.06, .05), (-.86, .70), (0, 1.12), (.86, .70), (1.06, .05))] + [p + t * .42 + side * x * q + up * y * q for x, y in ((-1.16, .05), (-.96, .80), (0, 1.32), (.96, .80), (1.16, .05))]
        b.solid(part, [hull(pts)], D.gold if i % 2 else D.tone(NIGHT, VIOLET, .40, .60))
        if i % 2 == 0:
            b.put(part, G.fin(p + up * q * 1.1, up + t * .7, t, .95 - .05 * i, .26, D.RAMP, "blade", .45), studs=False)
    e, t = line[-1], D.unit(line[-1] - line[-2])
    c = e + t * .85
    for d in ((1, 0, 0), (-1, 0, 0), t, D.unit(np.cross(t, (1, 0, 0))), -D.unit(np.cross(t, (1, 0, 0)))):
        d = A(d, float)
        b.put("Tail2", G.fin(c + d * .30, d, np.cross(d, t if abs(d @ t) < .9 else A((1.0, 0, 0))), 1.05, .34, D.RAMP, "leaf", .8), studs=False)
    b.put("Tail2", F.bare([blob(c, (.62, .62, .62))]).paint(D.tone(NIGHT, VIOLET, .45, .55)), G.strap(F.bare([loft([e - t * .5, e + t * .4], [r[-1]] * 2, 8, (1, 0, 0))]), e, t, .30, G.GOLD, None, .10, 9, round_=True), studs=False)
    b.solid("Tail2Glow", [gem(c + t * .10 + A((x, 0, 0)), (x, 0, 0), 5, .34, .14, .12) for x in (.60, -.60)], LIGHT)
    b.spot("TailTip", c, "Tail2")
    return b
