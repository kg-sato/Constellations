"""DipperPelican (Legendary): a maw pelican. A beak like a spiked gate, a throat sack that is a cave full of stars, the Big Dipper burning on it.

MOVE: leans back and gulps, its throat sack swells (0.5 s), throws the beak wide open with raised wings (0.3 s), holds and shakes its head (0.7 s), snaps shut (0.4 s); 1.9 s in all.
EFFECT: four-pointed stars in pale gold pour out of Mouth in an arc and bounce once on the ground, a few violet cloud blocks behind them; while the beak is open, the seven stars of the Dipper light up one after another."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, gem, horn, hull, loft, mix, move, ramp, window
from beasts import _gear as G
from beasts import _hair as H

WHITE, LILAC = (255, 250, 252), (214, 198, 236)
ORANGE, RUST, SUN = (255, 164, 52), (212, 88, 30), (255, 206, 96)
VIOLET, DEEP, NIGHT = (146, 84, 232), (84, 42, 168), (34, 18, 84)
GLOW = (255, 236, 140)
WING = [(0, LILAC), (.16, WHITE), (.40, WHITE), (.50, ORANGE), (.60, ORANGE), (.74, VIOLET), (1, DEEP)]
SNOW = [(0, LILAC), (.5, WHITE), (1, WHITE)]


def down_(c, n):
    return mix(WHITE, LILAC, np.clip(.30 - .62 * n[:, 2], 0, 1))


def horny(c, n):
    return mix(ORANGE, RUST, np.clip(.35 - .7 * n[:, 2], 0, 1))


def sack(y, half, deep, top, thick, n=8):
    """an open bowl under the lower beak -> (closed shape, how many of its faces lie outside, how many inside). One entry per station along it"""
    a = np.linspace(0, math.pi, n + 1)
    wall = lambda t: np.array([[(math.cos(q) * (w - t), yy, z - math.sin(q) ** .8 * (d - t)) for q in a] for yy, w, d, z in zip(y, half, deep, top)])      # noqa: E731
    out, in_ = wall(0), wall(thick)
    m, w = out.shape[:2]
    v, o = np.vstack([out.reshape(-1, 3), in_.reshape(-1, 3)]), m * w
    quads = [(i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j) for i in range(m - 1) for j in range(w - 1)]
    f = quads + [tuple(o + x for x in reversed(q)) for q in quads]
    rim = list(range(w)) + [i * w + w - 1 for i in range(1, m)] + [(m - 1) * w + j for j in range(w - 2, -1, -1)] + [i * w for i in range(m - 2, 0, -1)]
    f += [(y_, x, o + x, o + y_) for x, y_ in zip(rim, rim[1:] + rim[:1])]
    return F.closed(v, f), len(quads)


def build():
    b = F.Beast("DipperPelican", "Legendary", 7.6, 7.0)

    # ---- body: heavy, hunched over its prey
    b.part("Body", None, "part", "hover", (0, .3, 3.2))
    body = F.skin([loft([(0, 2.15, 2.75), (0, 1.5, 2.85), (0, .7, 3.05), (0, -.15, 3.40), (0, -.70, 3.90), (0, -.72, 4.35)],
                        [(.40, .32, .32), (.86, .68, .66), (1.14, .92, 1.0), (1.14, .92, 1.06), (.84, .72, .84), (.60, .56, .56)], 8, square=.9),
                   *both(blob((.52, -.45, 3.2), (.56, .60, .74), (-16, 0, 0)))], 280, .055, 2, True).paint(down_)
    b.put("Body", body)
    chest = [[(.95, -.45, z), (.60, -1.05, z - .10), (0, -1.30, z - .16)] for z in (2.95, 3.50, 4.05)]
    b.put("Body", H.fur(body, chest, (0, .2, -1), 1.05, 3, [(0, LILAC), (.4, WHITE), (1, WHITE)], "covert", both=True, thick=.16, lift=.35, sway=0, full=1.6), studs=False)

    # ---- legs
    for s, tag, dy in ((1, "L", -.30), (-1, "R", .22)):
        hip = np.array((.66 * s, .35, 2.75))
        knee, heel, foot = hip + (.14 * s, -.40 + dy, -.70), hip + (.16 * s, .26 + dy, -1.45), hip + (.18 * s, -.14 + dy, -2.75)
        b.part("Leg" + tag, "Body", "part", "leg", tuple(hip))
        thigh = F.skin([loft([hip + (-.1 * s, .05, .3), hip, knee, knee * .5 + heel * .5], [(.36, .48), (.54, .70), (.46, .54), (.28, .30)], 8, (0, -1, 0))], 100, .05, 1).paint(down_)
        b.put("Leg" + tag, thigh)
        b.put("Leg" + tag, H.fur(thigh, [[knee + (.42 * s, .15, -.10), knee + (0, -.5, -.05), knee + (-.38 * s, .15, -.10)]], (0, .2, -1), .60, 4, [(0, LILAC), (.6, WHITE), (1, ORANGE)]), studs=False)
        toes, claws = F.talons(foot[0], foot[1], l=2.05, r=.23)
        web = []                                            # webs between the front toes, as broad as shields
        for a0, a1 in ((-30, 0), (0, 30)):
            q = [foot * (1, 1, 0) + (math.sin(math.radians(a)) * r, -math.cos(math.radians(a)) * r, z) for a, r in ((a0, .82), (a1, .88), ((a0 + a1) / 2, .66)) for z in (.03, .20)]
            web.append(hull(q + [foot * (1, 1, 0) + (0, 0, z) for z in (.05, .34)]))
        shank = F.skin([loft([knee * .6 + heel * .4, heel, heel * .4 + foot * .6, foot + (0, 0, .2)], [.26, .28, .23, .27], 7, (0, -1, 0)), *toes, *web], 260, .04, 1)
        b.put("Leg" + tag, shank.paint(horny), studs=False)
        b.solid("Leg" + tag, claws, NIGHT)
        front = heel * .5 + foot * .5 + (0, -.24, .10)      # broad scales down the shank, a gold ring over the foot
        for i in range(3):
            c = front + (heel - foot) * (.24 - .22 * i)
            b.solid("Leg" + tag, [hull([c + (x * .20, .10, z) for x in (-1, 1) for z in (-.17, .20)] + [c + (x * .12, -.07, z) for x in (-1, 1) for z in (-.12, .10)] + [c + (0, -.10, -.22)])], lambda q, n: mix(SUN, ORANGE, np.clip(.5 - n[:, 2], 0, 1)))
        if s > 0:
            b.put("Leg" + tag, G.neck_rings(shank, [heel * .35 + foot * .65 + (0, 0, .15), heel * .30 + foot * .70 + (0, 0, .0)], 1, .16, G.GOLD, light=None), studs=False)

    # ---- neck: a strong S
    b.part("Neck", "Body", "part", "nod", (0, -.60, 4.1))
    neck = F.skin([loft([(0, -.62, 3.85), (0, -.46, 4.75), (0, -.30, 5.40), (0, -.62, 6.05), (0, -1.25, 6.32)], [.70, .58, .52, .52, .50], 8, (0, 1, 0))], 130, .05, 1, True).paint(down_)
    b.put("Neck", neck)
    ring = lambda z, y, r: [(0, y + r, z + .1), (r * .8, y + r * .5, z), (r, y - r * .2, z - .1), (r * .6, y - r * .9, z - .2)]       # noqa: E731
    b.put("Neck", H.fur(neck, [ring(4.30, -.52, .72), ring(4.80, -.38, .60)], lambda p, n: (p[0] * .5, .30 if p[1] > -.5 else -.12, -1), .80, 4, [(0, DEEP), (.6, VIOLET), (1, LILAC)], both=True), studs=False)

    # ---- head
    P, K = np.array((0, -1.38, 6.38)), 1.22

    def h(*shapes):
        return [(move(s, rot=(4, 0, 0))[0] * K + P, s[1]) for s in shapes]
    at = lambda q: h((np.array([q], float), []))[0][0][0]                                                       # noqa: E731
    b.part("Head", "Neck", "part", "nod", tuple(P + (0, .25, -.1)))
    skull = hull([(.36, .56, .42), (.44, -.36, .54), (.60, .05, .10), (.58, -.44, .04), (.42, .48, -.34), (.40, -.50, -.28), (.22, .72, .12)], True)
    brow = hull([(.10, -.62, .46), (.16, -.98, .38), (.58, -.54, .62), (.78, .14, .86), (.66, -.30, .38), (.16, -.88, .24), (.32, -.10, .64)])
    head = F.skin(h(skull, *both(brow)), 340, .04, 1, True).paint(down_)
    look = np.array((-.74, .66, -.12))
    eye = at((.50, -.40, .19))
    head.mark([window(eye, look, [(-.40, -.14), (-.28, .15), (.36, .31), (.66, .16), (.86, .02), (.16, -.28)], deep=.46)], DEEP)
    b.part("HeadGlow", "Head", "glow", glow=GLOW)
    light = head.inlay([window(eye, look, [(-.23, -.06), (-.14, .08), (.22, .20), (.25, .04), (.03, -.11)], deep=.7)], GLOW, .035)
    b.put("HeadGlow", light)
    b.put("Head", head)
    for s in "LR":
        b.lid(s, light, VIOLET)
    for x, z, long, w in ((0, .62, 1.75, .25), (.60, .42, 1.50, .22), (-.60, .42, 1.50, .22), (1.05, .12, 1.15, .19), (-1.05, .12, 1.15, .19)):
        b.put("Head", H.feather(at((x * .30, .30, .36 - abs(x) * .18)), (x * .45, 1.0, z), long, w, [(0, WHITE), (.30, VIOLET), (.75, DEEP), (.80, ORANGE), (1, SUN)], (x, -.5, 1), bend=-.16), studs=False)

    # the beak: broad as a spade, a ridge, a hook, a saw of teeth
    beak = hull([(.36, -.42, .32), (.44, -.44, -.10), (.14, -.60, .46), (.30, -1.6, .20), (.42, -2.2, .02), (.40, -2.2, -.12), (.42, -1.2, -.12), (.10, -2.1, .24), (.30, -2.95, .02), (.28, -2.95, -.12), (.10, -3.15, .10)], True)
    ridge = hull([(.12, -.40, .54), (.17, -.5, .40), (.08, -1.7, .36), (.13, -1.7, .20), (.07, -2.9, .20), (.12, -2.9, .06)], True)
    hook = horn([(0, -2.80, .08), (0, -3.20, .06), (0, -3.42, -.22), (0, -3.34, -.62)], .23, 6, 5, up=(1, 0, 0), full=.5)
    b.solid("Head", h(beak), horny)
    b.solid("Head", h(ridge), lambda c, n: mix(SUN, ORANGE, np.clip(.4 - .7 * n[:, 2], 0, 1)))
    b.solid("Head", h(hook), lambda c, n: mix(RUST, (120, 34, 40), np.clip((P[2] - c[:, 2]) / (.6 * K), 0, 1)))
    b.solid("Head", h(*both(hull([(.17, -.98, .32), (.26, -.92, .24), (.18, -1.36, .26), (.25, -1.30, .19), (.14, -1.1, .24)]))), (120, 34, 40))
    b.part("HeadFace", "Head", "face")
    saw = [(.40 - .01 * i, -.78 - .30 * i, (.24, .34, .28, .38, .30, .42, .32)[i]) for i in range(7)]
    b.solid("HeadFace", h(*both(*[horn([(x, y, -.08), (x + .02, y - .04, -.08 - q)], .10, 4, 1, up=(1, 0, 0), flat=.6, full=0) for x, y, q in saw])), WHITE)

    # ---- the lower beak: two rails, and between them the sack
    hinge = np.array((0, -.36, -.14))
    b.part("Jaw", "Head", "part", "snap", tuple(at(hinge)))
    open_ = lambda *q: h(*[move(s, rot=(26, 0, 0), about=hinge) for s in q])                                    # noqa: E731
    y = np.array((-.24, -.58, -1.02, -1.55, -2.15, -2.65, -2.95))
    half = np.array((.20, .54, .68, .70, .56, .36, .20))
    deep = np.array((.16, .56, 1.08, 1.44, 1.18, .62, .20))
    bowl, outside = sack(y, half, deep, np.full(7, -.17), .10)
    got = F.bare(open_(bowl))
    mid = np.array([q.mean(0) for q in got.q])
    low = np.clip((P[2] - .2 - mid[:, 2]) / 2.2, 0, 1)
    col = list(ramp([(0, VIOLET), (.5, DEEP), (1, (62, 30, 140))], low))
    for i in range(outside, len(col)):
        col[i] = np.array(NIGHT if i < 2 * outside else ORANGE, float)
    got.c = col
    b.put("Jaw", got, studs=False)
    rail = curve([(.30, -.28, -.17), (.55, -.60, -.17), (.68, -1.10, -.17), (.65, -1.80, -.17), (.38, -2.65, -.17), (0, -3.02, -.17)], 9)
    b.solid("Jaw", open_(loft(np.vstack([rail, rail[-2::-1] * (-1, 1, 1)]), [(.09, .10)] * 19, 5)), horny)
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", open_(*both(*[horn([(x, yy, -.12), (x, yy, -.12 + q)], .085, 4, 1, up=(1, 0, 0), flat=.6, full=0) for x, yy, q in ((.62, -1.32, .24), (.58, -1.68, .32), (.50, -2.04, .26), (.40, -2.40, .34), (.26, -2.72, .30))])), WHITE)
    # stars inside, and the seven stars of the Dipper on both sides of the sack
    b.part("JawGlow", "Jaw", "glow", glow=GLOW)
    stars = [(0, -1.10, -.62, .34), (.30, -1.55, -.48, .24), (-.28, -.80, -.45, .22), (-.24, -1.80, -.52, .26), (.22, -1.05, -.40, .18), (.05, -2.20, -.36, .20), (-.05, -1.45, -.30, .17)]
    b.solid("JawGlow", open_(*[gem((x, yy, z), (0, -.35, 1), 4, q, q * .30, .10, 20 * i) for i, (x, yy, z, q) in enumerate(stars)]), GLOW)
    wall = lambda yy, z: np.interp(yy, y[::-1], half[::-1]) * math.sqrt(max(0, 1 - min(1, (-.17 - z) / np.interp(yy, y[::-1], deep[::-1])) ** 2.4))        # noqa: E731
    dip = [(-2.52, -.32), (-2.20, -.40), (-1.92, -.56), (-1.60, -.60), (-1.54, -1.06), (-1.06, -.90), (-1.02, -.46)]
    p3 = [np.array((wall(a, c) + .02, a, c)) for a, c in dip]
    lines = [loft([p, q], [.028, .028], 4, (1, 0, 0)) for p, q in zip(p3 + [p3[6]], p3[1:] + [p3[3]])][:7]
    b.solid("JawGlow", open_(*both(*[gem(p, (1, 0, -.25), 4, .17, .06, .07) for p in p3], *[s for i, s in enumerate(lines)])), GLOW)

    b.part("Stars", "Head", "glow", "float", at((0, -2.4, -.6)), GLOW)                                          # some have got out and float before its beak
    b.solid("Stars", h(*[gem(q, (0, -1, .2), 4, w, w * .30, .09, r) for q, w, r in (((-1.05, -2.75, -.35), .24, 10), ((1.10, -3.10, -.55), .19, -15), ((-.55, -3.75, -.95), .15, 0))]), GLOW)

    # ---- wings half raised, like a cloak over its catch
    w = H.wing((.80, -.10, 4.05), 4.7, WING, SNOW, fold=.40, lift=38, pitch=62, sweep_=6, size=1, under=SNOW, lead=[(0, DEEP), (1, VIOLET)], chord=1.1)
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else H.mirror
        b.part("Wing" + tag, "Body", "part", "flap", (.80 * s, -.10, 4.05))
        b.put("Wing" + tag, m(w["arm"]), m(w["hand"]), studs=False)
    # a cloth of night sky with a gold border over its back, a gold star in the middle
    b.put("Body", G.cloth(body, [(0, .78, 2.95), (0, 1.80, 2.85)], 72, [(0, NIGHT), (.5, DEEP), (1, VIOLET)], G.GOLD), studs=False)
    a, o = G.spot(body, (0, 1.42, 2.90))
    b.solid("Body", [gem(a + (0, .04, .10), (0, .75, 1), 4, .44, .16, .10)], SUN)
    # its bag of star charts, on a belt round the breast
    b.part("Bag", "Body", "part", "follow")
    coat = F.bare([loft([(0, 1.5, 2.85), (0, .7, 3.05), (0, -.15, 3.40), (0, -.70, 3.90), (0, -.72, 4.35)], [(.98, .80, .78), (1.26, 1.04, 1.12), (1.26, 1.04, 1.20), (.96, .84, .98), (.70, .66, .66)], 12)])      # the body with its feathers
    b.put("Bag", G.strap(coat, (0, -.15, 3.50), (0, -.40, 1), .24, G.LEATHER, G.GOLD), studs=False)
    b.put("Bag", G.place(G.satchel(.80, [(0, (62, 32, 120)), (.5, (112, 62, 190)), (1, (170, 120, 240))]), (0, -1.10, 2.80), (0, -1, -.22)), studs=False)

    b.part("Tail", "Body", "part", "fan", (0, 1.95, 2.78))
    b.put("Tail", H.fan((0, 1.85, 2.80), (0, 1, .10), 1.55, 5, WING, spread=80, cover=SNOW), studs=False)

    b.spot("Mouth", h(*[move((np.array([(0, -1.6, -.2)]), []), rot=(13, 0, 0), about=hinge)])[0][0][0], "Head")
    for i, p in enumerate(p3):
        b.spot("Star%d" % (i + 1), open_((p[None], []))[0][0][0], "Jaw")
    b.spot("WingL", tuple(w["tip"]), "WingL")
    b.spot("WingR", tuple(np.array(w["tip"]) * (-1, 1, 1)), "WingR")
    return b
