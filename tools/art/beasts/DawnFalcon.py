"""DawnFalcon (Supreme): the falcon at the gate of the morning. It stands like a statue, a mask of gold on its face, the disc of the sun over its brow,
and its wings hang beside it like the two leaves of a great door: a beam of gold on top, panels of enamel below, columns for hinges.

MOVE: 2.4 s. 0 to .6 both wings (WingL, WingR) swing shut before its breast like a gate and the head sinks behind them; .6 to .9 stillness, only a line of light
between the doors; .9 to 1.3 the gate is thrown open and the head comes up; 1.3 to 2.0 it stands tall, the sun over its brow burning; 2.4 rest.
EFFECT: at .9 a sunrise beam, gold (255, 214, 96) with a white heart, breaks out of Heart between the opening doors, straight ahead, as wide as the gate and flat
like light through a door; it sweeps up with the head and fans out into five rays from Sun; gold dust hangs in the beam for half a second."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, gem, horn, hull, loft, mix, window
from beasts import _face
from beasts import _gear as G
from beasts import _hair as H
from beasts import _s12_zodiac as Z
from beasts import _s16_dawn as D

A = np.array
CORAL, FLAME, DUSK, IVORY, SAND = (255, 128, 92), (255, 176, 122), (186, 62, 84), (255, 248, 236), (236, 198, 186)
GOLD, HONEY, BRONZE = D.GOLD, D.HONEY, D.BRONZE
NIGHT, VIOLET = (52, 34, 118), (92, 62, 196)
LIGHT = (255, 224, 112)
HORN = [(0, (60, 36, 84)), (.6, (96, 60, 130)), (1, (232, 206, 255))]
down = D.tone(DUSK, FLAME, .52, .58)
ivory = D.tone(SAND, IVORY, .60, .55)


def door():
    """the L leaf of the gate: a beam with a winged end, a column at its hinge, six long panels, a row of short ones over them -> (solid, glow, tip)"""
    a, z = A((1.05, .10, 6.55)), A((5.40, .35, 7.35))      # flung open: the breast stands before them
    knee = A((3.05, .50, 7.25))
    edge = curve([a, knee, z], 40)
    at = lambda t: edge[int(round(t * 40))]                                                                       # noqa: E731
    out, face = [], A((.22, -1, 0))
    # the panels: straight as boards, their feet on one line that rises to the outside
    for i in range(6):
        t = (i + .5) / 6
        p = at(t) + (0, .05 * (i % 2), -.05)
        foot = A((p[0] + .30 + .62 * t, p[1] - .30, 1.05 + 1.35 * t ** 2))
        bands = [(.34, CORAL), (.40, GOLD), (.62, NIGHT), (.68, GOLD), (.90, CORAL), (1, IVORY)] if i % 2 == 0 else [(.40, VIOLET), (.46, GOLD), (.72, CORAL), (.78, GOLD), (.90, VIOLET), (1, IVORY)]
        out.append(D.slat(p, foot, (1, .05, .04), (.44, .58), bands, G.GOLD, .07, .14, "point"))
        out.append(G.place(G.jewel(.17, None, G.GOLD, LIGHT, 5), p * .44 + foot * .56 + A((0, -.06, 0)), (-.05, -1, 0)))
        out.append(G.place(G.stone(.17, LIGHT, 5), p * .44 + foot * .56 + A((0, .06, 0)), (.05, 1, 0)))
    for i in range(7):
        t = (i + .5) / 7
        p = at(t) + (0, -.02, .02)
        out.append(D.slat(p, p + A((.16 + .30 * t, -.05, -1.75)), (1, .05, .04), (.40, .46), [(.55, IVORY), (.64, GOLD), (1, FLAME)], G.GOLD, .17, .14, "round"))
        out.append(D.slat(p + (0, 0, .06), p + A((.08 + .16 * t, -.04, -.86)), (1, .05, .04), (.40, .43), [(1, NIGHT if i % 2 else VIOLET)], G.GOLD, .25, .15, "round"))
    # the beam: three edges of gold, a winged horn at its end
    out.append(G.solid([[at(t) + A((0, y, h)) * r for y, h in ((-1.25, -.7), (-1.25, .5), (-.5, 1.1), (.5, 1.1), (1.25, .5), (1.25, -.7))] for t, r in ((0, .36), (.25, .34), (.5, .40), (.75, .30), (1, .22))], lambda i, k: G.ink(D.RAMP, (.62, .85, 1, .85, .62, .1)[k])))
    for q, l in enumerate((1.45, 1.15, .85)):
        out.append(G.fin(z + A((-.30 * q, .02, .05)), (1, .05, .95 - .42 * q), (0, 0, 1), l, .24, [(0, BRONZE), (.4, GOLD), (1, HONEY)], "blade", .4))
    out.append(G.place(G.jewel(.40, None, G.GOLD, LIGHT, 5), knee + (0, -.42, .06), (.1, -1, .1)))
    out.append(G.place(G.jewel(.34, None, G.GOLD, LIGHT, 5), knee + (0, .42, .06), (-.1, 1, .1)))
    s, g = G.split(H.join(out), LIGHT)
    return s, g, z


def build():
    b = F.Beast("DawnFalcon", "Supreme", 8.0, 12)

    # ---- body: upright, a breast like a shield
    b.part("Body", None, "part", "breathe", (0, .1, 4.6))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    body = F.skin([loft([(0, 1.35, 3.00), (0, .95, 3.35), (0, .45, 4.10), (0, .05, 5.05), (0, -.18, 6.00), (0, -.22, 6.85), (0, -.30, 7.45)],
                        [(.52, .50), (1.00, .92, .86), (1.30, 1.10, 1.45), (1.44, 1.16, 2.05), (1.36, 1.06, 1.95), (.98, .88, 1.28), (.72, .72, .80)], 8, (0, 1, 0), square=.92),
                   *both(blob((.52, -1.40, 5.45), (.64, .66, 1.10), (-10, 0, 0)), blob((1.02, .05, 6.25), (.52, .62, .62)))], 280, .06, 2, True).paint(down)
    body.mark([window((0, -1, 5.2), (0, 1, 0), [(-.80, 1.5), (.80, 1.5), (1.02, .2), (.60, -1.5), (-.60, -1.5), (-1.02, .2)])], IVORY, False, least=.05)
    b.put("Body", body)
    b.put("Body", H.fur(body, [[(.95, -.75, 4.05), (.5, -1.05, 3.95), (0, -1.1, 3.9)], [(1.05, -.85, 4.75), (.55, -1.2, 4.70), (0, -1.3, 4.65)], [(1.05, -.85, 5.45), (.55, -1.25, 5.45), (0, -1.35, 5.42)]], (0, .1, -1), 1.05, 3,
                        [(0, SAND), (.45, IVORY), (1, (255, 255, 252))], "covert", 3, True), studs=False)
    b.put("Body", H.fur(body, [[(.9, 1.0, 4.3), (0, 1.35, 4.3)], [(1.05, .9, 5.1), (0, 1.25, 5.1)], [(1.0, .75, 5.9), (0, 1.0, 5.95)]], (0, .1, -1), 1.15, 3, [(0, DUSK), (.5, CORAL), (1, FLAME)], "covert", 4, True), studs=False)
    # the broad collar: three rows of enamel that lie on one even slope, a falcon's sun on the breast
    for j, (r, long, cols) in enumerate(((.92, .46, (VIOLET, GOLD)), (1.34, .46, (IVORY, CORAL)), (1.80, .56, (GOLD, NIGHT)))):
        n = 7 + 2 * j
        for i in range(n):
            a = math.radians((i - (n - 1) / 2) * (176 / n))
            d, t = A((math.sin(a) * 1.08, 0, -math.cos(a) * .86)), A((math.cos(a), .75 * math.sin(a), .8 * math.sin(a)))
            p, q = A((0, -1.28 - 1.05 * (r - .9) + 1.80 * (1 - math.cos(a)), 6.90)) + d * r, r * math.radians(176 / n) * .535
            w = D.unit(d + (0, -.72 * math.cos(a), 0))
            b.solid("Body", [hull([p + t * x * q * k + w * v * long * .5 + A((0, e, 0)) for x in (-1, 1) for v, k in ((-1, .82), (1, 1.06)) for e in (.22, -.09)])], cols[i % 2])
    star = H.join([D.rays((0, 0, 0), (0, -1, 0), .36, 8, .50, D.RAMP, .15, (1, .66), thick=.5), G.jewel(.40, None, G.GOLD, LIGHT, 8)])
    for part, s in zip(("Body", "BodyGlow"), G.split(G.place(star, (0, -2.46, 5.10), (0, -1, -.05)), LIGHT)):
        b.put(part, s, studs=False)
    b.spot("Heart", (0, -2.75, 5.1), "Body")
    # a kilt: a belt, a front cloth, side plates
    b.put("Body", G.strap(body, (0, .62, 3.72), D.unit((0, -.42, .9)), .30, [(0, NIGHT), (1, VIOLET)], G.GOLD, .10, 12), studs=False)
    b.put("Body", D.slat((0, -.82, 3.78), (0, -1.10, 1.55), (1, 0, 0), (.42, .62), [(.30, NIGHT), (.36, GOLD), (.62, CORAL), (.68, GOLD), (1, NIGHT)], G.GOLD, .10, .12, "point"), studs=False)
    for s in (1, -1):
        b.put("Body", D.slat((.72 * s, -.46, 3.66), (.95 * s, -.72, 2.20), (1, .25 * s, 0), (.30, .42), [(.5, IVORY), (.6, GOLD), (1, CORAL)], G.GOLD, .08, .14, "point"), studs=False)

    # ---- legs: columns with golden greaves, talons that hold the ground
    for s, tag, dy in ((1, "L", -.20), (-1, "R", .22)):
        hip = A((.74 * s, .42, 3.35))
        knee, heel, foot = hip + (.18 * s, -.52 + dy, -.92), hip + (.20 * s, .26 + dy, -1.98), hip + (.22 * s, -.14 + dy, -3.35)
        b.part("Leg" + tag, "Body", "part", "leg", tuple(hip))
        thigh = F.skin([loft([hip + (-.1 * s, .05, .35), hip, hip * .5 + knee * .5, knee, knee * .45 + heel * .55], [(.46, .56), (.66, .86), (.62, .80), (.50, .58), (.28, .30)], 8, (0, -1, 0))], 90, .055, 1).paint(down)
        b.put("Leg" + tag, thigh)
        b.put("Leg" + tag, H.fur(thigh, [[knee + (.45 * s, .1, .1), knee + (.1 * s, -.5, .1), knee + (-.3 * s, -.3, .1)]], (0, .25, -1), .85, 3, [(0, DUSK), (.5, CORAL), (1, FLAME)], "covert", 5), studs=False)
        toes, claws = F.talons(foot[0], foot[1], l=2.25, r=.27, h=.42)
        b.solid("Leg" + tag, [loft([knee * .6 + heel * .4, heel, heel * .4 + foot * .6, foot + (0, 0, .2)], [.32, .32, .27, .34], 7, (0, -1, 0)), *toes], D.gold)
        b.solid("Leg" + tag, claws + [horn([heel + (0, .16, 0), heel + (0, .56, .10), heel + (0, .74, .42)], .16, 4, 3, up=(1, 0, 0), full=.4)], lambda c, n: mix(HORN[0][1], HORN[1][1], .4 + .6 * n[:, 2]))
        d = D.unit(heel - foot)
        o = D.unit(A((0, -1, 0)) + d * d[1])
        a, g = G.split(G.place(G.greave(.66, G.GOLD, [(0, NIGHT), (1, VIOLET)], light=LIGHT), heel * .52 + foot * .48 + o * .30, o, d), LIGHT)
        b.put("Leg" + tag, a, studs=False)
        b.part("Leg" + tag + "Glow", "Leg" + tag, "glow", glow=LIGHT)
        b.put("Leg" + tag + "Glow", g)

    # ---- head: a mask of gold with the painted eye, a beak like a chisel
    P, K = A((0, -.80, 8.00)), 1.84
    h = _face.placed(P, K, (4, 0, 0))
    at = lambda *q: h((A([q], float), []))[0][0][0]                                                                # noqa: E731
    b.part("Head", "Body", "part", "nod", tuple(at(0, .2, -.3)))
    skull = hull([(.36, .60, .34), (.44, -.30, .52), (.58, .05, .10), (.56, -.42, .02), (.44, .52, -.40), (.40, -.44, -.36), (.24, .74, .02), (.30, .3, .58)], True)
    head = F.skin(h(skull, loft([(0, .28, -.2), (0, .30, -.75)], [(.52, .56), (.56, .60)], 8, (0, 1, 0))), 150, .045, 1, True).paint(down)
    head.mark([window(at(.5, .02, -.12), (-1, .1, 0), [(-.7, .18), (.5, .18), (.42, -.6), (-.5, -.6)], size=K, deep=.8)], IVORY)
    mask = hull([(.08, -.62, .50), (.16, -.92, .42), (.60, -.54, .54), (.78, .02, .68), (.62, .12, .50), (.60, -.34, .38), (.16, -.84, .30), (.30, -.10, .62)], False)
    face = F.skin(h(hull([(.34, -.30, .56), (.62, -.36, .34), (.66, -.12, .12), (.54, -.50, -.04), (.40, -.52, -.30), (.26, -.66, .40), (.24, -.70, -.18), (.60, .08, .40), (.50, .02, -.26)], True)), 130, .04, 1, True).paint(D.gold)
    b.part("HeadGlow", "Head", "glow", glow=LIGHT)
    look, eye = A((-.58, .80, -.04)), at(.46, -.52, .13)
    face.mark([window(eye, look, [(-.38, -.12), (-.26, .15), (.34, .30), (.56, .12), (.12, -.26)], deep=.6, size=1.42)], (38, 20, 70))
    # the dark stripe under the eye that every falcon has
    face.mark(F.stroke(eye, look, [(-.02, -.18), (-.05, -.46), (.02, -.82)], (.22, .16, .02), deep=.7, size=1.18), NIGHT)
    burn = face.inlay([window(eye, look, [(-.25, -.08), (-.14, .09), (.28, .22), (.34, .04), (.05, -.15)], deep=.6, size=1.34)], LIGHT, .04)
    b.put("HeadGlow", burn)
    b.put("Head", head, face)
    for s in "LR":
        b.lid(s, burn, BRONZE)
    b.solid("Head", h(*both(mask)), D.gold)
    beak = hull([(.24, -.50, .26), (.10, -.70, .40), (.29, -.50, -.12), (.13, -1.18, .28), (.21, -1.12, -.06), (.05, -1.40, .12), (.08, -1.42, -.10)], True)
    hook = horn([(0, -1.20, .10), (0, -1.48, .02), (0, -1.54, -.30), (0, -1.42, -.58)], .18, 5, 4, up=(1, 0, 0), full=.5)
    dark = at(0, -1.02, 0)[1]
    b.solid("Head", h(beak, hook, *both(horn([(.23, -.84, -.06), (.24, -.88, -.24)], .08, 4, 1, up=(0, 1, 0), full=0))), lambda c, n: np.where((c[:, 1] < dark)[:, None], mix((44, 26, 76), (112, 74, 170), .4 + .6 * n[:, 2]), D.gold(c, n)))
    b.solid("Head", h(*both(hull([(.13, -.88, .27), (.20, -.84, .20), (.16, -1.02, .20), (.19, -1.0, .13), (.08, -.94, .19)]))), (38, 20, 70))
    hinge = A((0, -.36, -.18))
    b.part("Jaw", "Head", "part", "snap", tuple(at(*hinge)))
    open_ = lambda *q: h(*[F.move(s, rot=(16, 0, 0), about=hinge) for s in q])                                    # noqa: E731
    b.solid("Jaw", open_(hull([(.30, -.34, -.14), (.25, -.40, -.38), (.17, -1.06, -.16), (.06, -1.24, -.14), (.11, -.98, -.34)], True)), lambda c, n: np.where((n[:, 2] > .6)[:, None], A((176, 40, 60), float), D.gold(c, n)))
    # a hood of striped cloth falls behind the head
    for i in range(7):
        a = math.radians(-96 + 32 * i)
        d = A((math.sin(a), math.cos(a), 0))
        p = at(0, .16, .34) + d * (.86, .98, 0)
        b.put("Head", D.slat(p, p + d * (.42, .40, 0) + A((0, 0, -1.95 + .35 * abs(i - 3) / 3)), (d[1], -d[0], 0), (.34, .46), [(.16, GOLD), (.32, NIGHT), (.48, GOLD), (.64, NIGHT), (.80, GOLD), (1, NIGHT)], G.GOLD, .09, .10, "flat"), studs=False)
    b.solid("Head", [loft([at(0, .14, .30), at(0, .14, .52), at(0, .20, .78), at(0, .26, .96)], [(1.02, 1.16), (1.06, 1.22), (.86, 1.02), (.40, .52)], 9, (0, 1, 0))], D.tone(NIGHT, VIOLET, .4, .6))
    b.solid("Head", [loft([at(0, .12, .30), at(0, .12, .34), at(0, .12, .46), at(0, .12, .50)], [(1.04, 1.18), (1.13, 1.27), (1.13, 1.27), (1.04, 1.18)], 9, (0, 1, 0))], D.gold)
    # a star of gold on the brow
    b.solid("Head", [gem(at(0, -.66, .56), (0, -.75, .66), 4, .52, .17, .26)], D.gold)
    for u in (-.62, 0, .62):                                # ribs of gold over the hood, from the brow to the nape
        v = math.sqrt(1 - u * u)
        pts = [at(0, y0, z0) + A((u * rx, k * v * ry, .03)) for y0, z0, rx, ry, k in ((.14, .50, 1.10, 1.26, -1), (.20, .78, .90, 1.06, -1), (.26, .97, .42, .54, -1), (.26, .97, .42, .54, 1), (.20, .78, .90, 1.06, 1), (.14, .50, 1.10, 1.26, 1))]
        b.solid("Head", [loft(pts, [(.09, .07)] * 6, 4, (0, .02, 1), 0)], D.gold)

    # ---- the disc of the sun between two feathers
    m = at(0, .16, 1.66)
    b.part("Sun", "Head", "part", "float", tuple(m))
    b.part("SunGlow", "Sun", "glow", glow=LIGHT)
    b.solid("Sun", [Z.ring(m, (0, 1, 0), 1.10, .34, .20, 18)], D.gold)
    b.solid("SunGlow", [loft([m + (0, y, 0) for y in (-.26, -.16, .16, .26)], [.86, 1.12, 1.12, .86], 14)], LIGHT)
    face_ = F.bare([gem((0, 0, 0), (0, -1, 0), 4, .78, .22, .10)]).paint(D.tone(CORAL, FLAME, .6, .5))
    b.put("Sun", G.place(face_, m + (0, -.24, 0), (0, -1, 0)), G.place(face_, m + (0, .24, 0), (0, 1, 0)), studs=False)
    b.put("Sun", D.rays(m, (0, -1, 0), 1.30, 9, .85, D.RAMP, .20, (1, .6), -100, 200, thick=.45), studs=False)
    for s in (1, -1):                                       # two feathers that rise beside it
        b.put("Head", D.slat(m + A((.62 * s, .10, -1.35)), m + A((1.75 * s, .30, .55)), (.86, .1, -.5 * s), (.18, .34), [(.34, NIGHT), (.42, GOLD), (.74, CORAL), (.80, GOLD), (1, IVORY)], G.GOLD, .09, .16, "point"), studs=False)
    b.spot("Sun", m, "Sun")
    b.spot("Mouth", at(0, -1.2, -.2), "Head")

    # ---- the gate
    s_, g_, tip = door()
    for s, tag in ((1, "L"), (-1, "R")):
        q = (lambda x: x) if s > 0 else H.mirror
        b.part("Wing" + tag, "Body", "part", "flap", (1.05 * s, .10, 6.55))
        b.part("Wing" + tag + "Glow", "Wing" + tag, "glow", glow=LIGHT)
        b.put("Wing" + tag, q(s_), studs=False)
        b.put("Wing" + tag + "Glow", q(g_))
        b.spot("Wing" + tag, tip * (s, 1, 1), "Wing" + tag)
        # shoulder guards: the capitals over the hinges
        a, g = G.split(G.place(G.pauldron(.92, G.GOLD, [(0, DUSK), (1, CORAL)], lames=2, light=LIGHT), (1.42 * s, -.20, 6.72), (s, -.45, .35)), LIGHT)
        b.put("Body", a, studs=False)
        b.put("BodyGlow", g)

    # ---- tail: seven boards of enamel to the ground
    b.part("Tail", "Body", "part", "sway", (0, 1.25, 3.2))
    for i in (0, 1, -1, 2, -2):
        p = A((.30 * i, 1.32 - .05 * abs(i), 3.15 - .05 * abs(i)))
        b.put("Tail", D.slat(p, p + A((.26 * i, 1.30 - .12 * abs(i), -2.55 + .22 * abs(i))), (1, 0, 0), (.30, .42), [(.40, CORAL), (.46, GOLD), (.74, NIGHT), (.80, GOLD), (1, IVORY)], G.GOLD, .07, .14, "point"), studs=False)
    return b
