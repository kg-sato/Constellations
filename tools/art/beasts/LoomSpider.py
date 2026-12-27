"""LoomSpider (Cosmic): the weaver of fates. A mask of ivory under a crown of golden eyes, six legs like scythes that carry it high over the ground, and two more
that it holds up as a loom: between them hangs a web of light round the first star. Out of its spindle runs the cloth of the first morning.

MOVE: 2.2 s. 0 to .3 it lowers itself between its knees; .3 to 1.1 the two raised legs (Loom) pluck the threads three times, left, right, left, each time with a
short hard jerk; 1.1 to 1.7 it draws the loom wide and rises to its full height; 2.2 rest. The three spools (Spools) circle it all the time, faster while it plucks.
EFFECT: at every pluck a gold wave (255, 208, 92) runs along the threads from ThreadL to ThreadR; from Knot1 to Knot5 stars shoot up into the air and stand still
two studs above the loom; at 1.1 thin gold lines join them to a constellation as wide as the spider, which shines for a second and fades from left to right."""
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
INK, NIGHT, INDIGO, LILAC = (22, 16, 58), (44, 34, 108), (80, 60, 186), (150, 126, 246)
IVORY, SHADE, ROSE = (255, 246, 232), (212, 184, 214), (255, 106, 150)
GOLD, HONEY, BRONZE = D.GOLD, D.HONEY, D.BRONZE
LIGHT = (255, 214, 96)
hide = D.tone(NIGHT, LILAC, .22, .62)
BLADE = [(0, NIGHT), (.35, INDIGO), (.72, LILAC), (1, (255, 246, 255))]
SCYTHE = ((0, -.45, .50, 1), (.05, -.92, .80, 1.1), (.28, -1.0, 1.0, .85), (.60, -.42, .98, .60), (.85, .22, .86, .38), (1, .92, .92, 0))


def scythe(b, tag, s, hip, knee, foot, parts, big=1.0):
    """a leg: an armoured thigh up to a high knee, then one long blade down to its point"""
    m = (lambda q: q) if s > 0 else H.mirror
    i, k, f = (A(q, float) for q in (hip, knee, foot))
    d, e = D.unit(k - i), D.unit(f - k)
    out = D.unit(A((k[0] - i[0], k[1] - i[1], 0)))
    r = .34 * big
    thigh = F.skin([blob(i, (r * 1.35,) * 3), loft([i, i * .62 + k * .38, k * .94 + i * .06], [r * 1.2, r * 1.42, r * .84], 7, (0, -1, .2)), blob(k, (r * 1.12,) * 3)], 84, .055, 1).paint(hide)
    b.put(parts[0], m(thigh))
    n = D.unit(np.cross(np.cross(d, (0, 0, 1)), d))
    b.put(parts[0], m(G.place(G.plaque([(-.40, -1.25), (.40, -1.25), (.46, .3), (0, 1.45), (-.46, .3)], G.GOLD, [(0, NIGHT), (1, INDIGO)], .09, .11, .16, .04, .5), i * .42 + k * .58 + n * r * 1.2, n, d, big)), studs=False)
    side = np.cross(e, out)
    b.put(parts[1], m(G.fin(k - e * r * .6, e, -out, np.linalg.norm(f - k) + r * .6, .60 * big, BLADE, SCYTHE, .36, edge=G.GOLD)), studs=False)
    b.put(parts[1], m(G.fin(k + e * .2 + out * r * .5, out * .55 - e * .9, e, 1.25 * big, .30 * big, [(0, BRONZE), (.5, GOLD), (1, HONEY)], "blade", .45)), studs=False)      # a spur over the knee
    for q, w in ((.30, .34), (.62, .24)):                   # teeth on the back of the blade
        b.put(parts[1], m(G.fin(k + (f - k) * q - out * w * .4, -out * .8 + e * .8, e, .70 * big, .20 * big, [(0, INDIGO), (1, (255, 246, 255))], "blade", .4)), studs=False)
    a, g = G.split(m(H.join([G.place(G.jewel(.27 * big, None, G.GOLD, LIGHT, 5), k + D.unit(out + (0, -.5, .2)) * r * .95, D.unit(out + (0, -.5, .2)))])), LIGHT)
    b.put(parts[1], a, studs=False)
    b.part(parts[1] + "Glow", parts[1], "glow", glow=LIGHT)
    b.put(parts[1] + "Glow", g)


def spool(at, way, size, thread):
    """a golden spindle with thread wound on it"""
    at, d = A(at, float), D.unit(way)
    up = (0, 1, 0) if abs(d[1]) < .8 else (1, 0, 0)
    t = lambda pts: [at + d * z * size for z in pts]                                                             # noqa: E731
    metal = [loft(t((-1.15, -.70)), [.03 * size, .10 * size], 5, up), loft(t((.70, 1.15)), [.10 * size, .03 * size], 5, up), *[loft(t((z - .06, z + .06)), [.36 * size] * 2, 8, up) for z in (-.62, .62)]]
    return F.bare(metal).paint(D.gold) + F.bare([loft(t((-.56, -.3, 0, .3, .56)), [q * size for q in (.20, .30, .34, .30, .20)], 8, up)]).paint(lambda c, n: F.ramp(thread, .5 + .5 * n[:, 2]))


def build():
    b = F.Beast("LoomSpider", "Cosmic", 8.0, 11)

    # ---- body: a narrow breast, high over the ground, a great spindle of a belly behind it
    b.part("Body", None, "part", "breathe", (0, .2, 5.0))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    breast = F.skin([loft([(0, -1.85, 5.0), (0, -1.2, 5.12), (0, -.35, 5.18), (0, .55, 5.28), (0, 1.0, 5.45)], [(.62, .52), (1.02, .74), (1.16, .82), (.92, .70), (.42, .42)], 9, square=.92),
                     *both(blob((.72, -.55, 5.35), (.52, .82, .50)))], 170, .055, 2, True).paint(hide)
    b.put("Body", breast)
    spine = [(0, .75, 5.45), (0, 1.25, 5.85), (0, 2.05, 6.40), (0, 2.95, 6.95), (0, 3.75, 7.25), (0, 4.30, 7.30)]
    belly = F.skin([loft(spine, [(.36, .36), (1.05, 1.00), (1.68, 1.55), (1.66, 1.50), (1.02, .92), (.34, .32)], 10)], 220, .06, 2, True).paint(D.tone(INK, INDIGO, .38, .60))
    b.part("Belly", "Body", "part", "sway", (0, .85, 5.5))
    b.part("BellyGlow", "Belly", "glow", glow=LIGHT)
    b.put("Belly", belly)
    ground = Z.Ground(belly)
    lines, stars, _ = Z.sky(ground, (0, 2.5, 6.6), (-1, .10, -.12), [(-1.05, .30, .8), (-.55, .75, 1.1), (.0, .45, 1.5), (.52, .82, .9), (.98, .35, 1.2), (.35, -.25, .9), (-.35, -.35, 1.2)], [(0, 1), (1, 2), (2, 3), (3, 4), (2, 5), (2, 6)], 1.05, .06, .24)
    b.solid("BellyGlow", [*lines, *stars], LIGHT)
    for t, w in ((.30, .20), (.86, .22)):                   # hoops of gold round the belly
        c = curve(spine, 20)
        i = int(t * 20)
        b.solid("Belly", [Z.girdle(ground, c[i], c[min(i + 1, 20)] - c[i - 1], w, .10, 16)], D.gold)
    # plates like the petals of a bud over its back
    for j, (t, n, long, wide_, cols) in enumerate(((.34, 5, 1.75, .52, [(0, INK), (.5, NIGHT), (1, INDIGO)]), (.20, 5, 1.35, .46, [(0, NIGHT), (.6, INDIGO), (1, LILAC)]))):
        p, d = curve(spine, 20)[int(t * 20)], D.unit(A(spine[3]) - A(spine[1]))
        for i in range(n):
            a = math.radians((i - (n - 1) / 2) * 42)
            up = D.unit(np.cross((1.0, 0, 0), d))
            up = up if up[2] > 0 else -up
            o = up * math.cos(a) + A((1.0, 0, 0)) * math.sin(a)
            h = ground.near(p + o * 2.2)
            b.put("Belly", G.fin(h[0] - h[1] * .10, d + h[1] * .30, np.cross(d, h[1]), long * (1 - .10 * abs(i - 2)), wide_, cols, "leaf", .34, edge=G.GOLD), studs=False)
    e, d = A(spine[-1]), A((0, 1.0, .12))
    b.put("Belly", spool(e + d * .35, d, .95, [(0, (190, 40, 110)), (.5, ROSE), (1, (255, 196, 210))]), studs=False)
    b.spot("Spindle", e + d * 1.2, "Belly")
    # the cloth of the first morning, woven to its end
    b.part("Cloth", "Belly", "part", "sway", tuple(e + d * .3))
    WOVEN = [(0, ROSE), (.17, ROSE), (.18, IVORY), (.25, IVORY), (.26, (190, 60, 150)), (.42, (190, 60, 150)), (.43, HONEY), (.50, HONEY), (.51, INDIGO), (.68, INDIGO), (.69, IVORY), (.76, IVORY), (.77, ROSE), (1, ROSE)]
    path = [e + d * .38 + (0, 0, .30), (0, 5.15, 7.45), (0, 5.85, 6.55), (0, 5.75, 5.10), (0, 5.45, 3.75), (0, 5.75, 2.40), (0, 6.65, 1.45), (0, 7.65, 1.55)]
    b.put("Cloth", D.band(path, [(0, 0, 1), (0, .5, 1), (0, 1, .4), (0, 1, 0), (0, 1, -.1), (0, 1, .4), (0, .5, 1), (0, -.2, 1)], [.62, .70, .74, .74, .74, .78, .84, .80], WOVEN, GOLD, .05, .10, 28), studs=False)
    for i in range(5):
        b.put("Cloth", G.place(G.tassel(.55, [(0, ROSE), (1, IVORY)]), (.32 * (i - 2), 7.62, 1.54), (0, -1, 0), (0, -.9, .5)), studs=False)

    # ---- six legs that carry it
    for tag, up, hip, knee, foot in (("F", None, (.95, -1.05, 5.05), (3.05, -2.35, 7.35), (4.15, -4.10, 0)), ("H", None, (.85, .55, 5.15), (3.15, 2.20, 7.75), (4.35, 4.35, 0)), ("M", "F", (1.10, -.25, 5.10), (3.85, -.05, 7.95), (5.45, .10, 0))):
        for s, side in ((1, "L"), (-1, "R")):
            v, n = A((s, 1, 1)), tag + side
            b.part("Leg" + n, "Leg" + up + side if up else "Body", "part", "leg", tuple(A(hip) * v))
            b.part("Shin" + n, "Leg" + n, "part", "shin", tuple(A(knee) * v))
            scythe(b, n, s, hip, knee, foot, ("Leg" + n, "Shin" + n))

    # ---- the loom: two legs held up, the threads of the stars between them
    b.part("Loom", "Body", "part", "nod", (0, -1.2, 5.2))
    b.part("LoomGlow", "Loom", "glow", glow=LIGHT)
    hip, knee, tip = A((.80, -1.55, 5.15)), A((3.10, -2.75, 6.55)), A((3.55, -2.30, 11.2))
    for s in (1, -1):
        scythe(b, "", s, hip, knee, tip, ("Loom", "Loom"), .92)
    at = lambda t: knee + (tip - knee) * t + A((-.22, -.06, 0))                                                   # noqa: E731
    mid = A((0, -3.05, 8.95))                               # a web of eight rays round the first star, two rings that hang in between them
    hold = [at(.97), at(.52), at(.08), A((0, -2.75, 7.55)), at(.08) * (-1, 1, 1), at(.52) * (-1, 1, 1), at(.97) * (-1, 1, 1), A((0, -2.55, 10.75))]
    spots = [[mid + (h_ - mid) * q for h_ in hold] for q in (.40, .72)]
    thread = [loft([mid, mid * .5 + h_ * .5, h_], [.055, .050, .055], 4, (0, -1, .01)) for h_ in hold]
    for ring, w in ((spots[0], .050), (spots[1], .050), (hold, .055)):
        for i in range(8):
            u, v = ring[i], ring[(i + 1) % 8]
            thread.append(loft([u, (u + v) / 2 + (mid - (u + v) / 2) * .13, v], [w] * 3, 4, (0, -1, .01)))
    b.solid("LoomGlow", thread, LIGHT)
    b.solid("LoomGlow", [gem(mid, (0, -1, .05), 8, .95, .30, .22)], LIGHT)
    for i, (r, k, q) in enumerate(((1, 6, .42), (0, 5, .34), (1, 7, .36), (0, 1, .34), (1, 0, .46), (0, 3, .32), (1, 2, .36), (1, 4, .32), (0, 7, .26))):
        b.solid("LoomGlow", [gem(spots[r][k] + (0, -.06, 0), (0, -1, .05), 4, q, q * .32, q * .36)], LIGHT)
        if i < 5:
            b.spot("Knot%d" % (i + 1), spots[r][k], "Loom")
    b.spot("ThreadL", hold[1], "Loom")
    b.spot("ThreadR", hold[5], "Loom")

    # ---- head: a mask of ivory, four burning eyes, a crown whose points are eyes, fangs in gold
    P, K = A((0, -2.25, 4.95)), 1.92
    h = _face.placed(P, K, (4, 0, 0))
    pt = lambda *q: h((A([q], float), []))[0][0][0]                                                                # noqa: E731
    b.part("Head", "Body", "part", "nod", tuple(P + (0, .4, .1)))
    head = F.skin(h(hull([(.50, .42, .34), (.60, .0, .44), (.62, .05, -.20), (.50, -.42, .40), (.52, -.40, -.30), (.34, .3, -.44), (.30, -.3, -.50)], True)), 90, .05, 1, True).paint(hide)
    b.part("HeadGlow", "Head", "glow", glow=LIGHT)
    mask = F.skin(h(hull([(.10, -.62, .62), (.50, -.44, .56), (.66, -.28, .20), (.56, -.42, -.18), (.30, -.62, -.52), (.10, -.74, -.62), (.12, -.86, .10), (.30, -.72, .30), (.40, -.30, .20)], True),
                    *both(hull([(.08, -.78, .34), (.52, -.60, .50), (.66, -.36, .44), (.60, -.44, .26), (.12, -.92, .16)]), hull([(.34, -.70, -.02), (.60, -.44, .02), (.44, -.52, -.34), (.26, -.74, -.24)])),
                    hull([(.07, -.84, .30), (.10, -.96, -.16), (.05, -.98, -.10), (.09, -.72, -.22)], True)), 230, .036, 1, True).paint(D.tone(SHADE, IVORY, .60, .55))
    look, eye = A((-.36, .93, .02)), pt(.33, -.68, .10)
    mask.mark([window(eye, look, [(-.34, -.13), (-.22, .10), (.30, .30), (.44, .10), (.10, -.22)], deep=.7, size=1.22)], INK)
    burn = mask.inlay([window(eye, look, [(-.25, -.08), (-.15, .05), (.24, .20), (.32, .06), (.06, -.14)], deep=.7, size=1.22)], LIGHT, .045)
    low = pt(.34, -.64, -.22)
    mask.mark([window(low, look, [(-.20, .02), (-.02, .12), (.20, .10), (.10, -.10)], deep=.7, size=1.2)], INK)
    burn2 = mask.inlay([window(low, look, [(-.12, .02), (-.01, .07), (.13, .06), (.06, -.05)], deep=.7, size=1.2)], LIGHT, .04)
    mask.mark(F.stroke(pt(.3, -.7, -.45), look, [(-.02, .30), (.0, .0), (.04, -.24)], (.02, .09, .02), deep=.6, size=1.3), ROSE)      # a painted tear
    mask.mark([window(pt(0, -.8, .46), (0, 1, 0), [(0, .30), (.12, -.04), (.08, -.18), (0, -.23), (-.08, -.18), (-.12, -.04)], deep=.6, size=1.2)], ROSE, False)
    b.put("HeadGlow", burn, burn2)
    b.put("Head", head, mask)
    for s in "LR":
        b.lid(s, burn, SHADE)
    # the crown: seven blades of gold on a rim, each with an eye of light
    rim = [pt(math.sin(a) * .70, -.02 - math.cos(a) * .58, .56 + .05 * math.cos(a)) for a in np.linspace(-1.9, 1.9, 9)]
    b.solid("Head", [loft(rim, [(.10, .16)] * 9, 5)], D.gold)
    for i, a in enumerate(np.radians((0, -34, 34, -68, 68, -102, 102))):
        long = (1.85, 1.15, 1.15, 1.55, 1.55, .95, .95)[i]
        o, p = A((math.sin(a) * .42, -math.cos(a) * .22, 1.0)), pt(math.sin(a) * .70, -.02 - math.cos(a) * .58, .56)
        n = D.unit((math.sin(a), -math.cos(a), .12))
        b.put("Head", G.fin(p, o, np.cross(o, n), long, .30, [(0, BRONZE), (.4, GOLD), (1, HONEY)], "leaf", .30), studs=False)
        c, g = G.split(G.place(G.jewel(.21 if long > 1.2 else .15, None, G.GOLD, LIGHT, 5), p + D.unit(o) * long * .42 + n * .06, n), LIGHT)
        b.put("Head", c, studs=False)
        b.put("HeadGlow", g)
    b.part("Jaw", "Head", "part", "snap", tuple(pt(0, -.50, -.46)))
    b.solid("Jaw", h(*both(loft([(.20, -.52, -.34), (.26, -.74, -.52), (.24, -.86, -.78)], [.20, .24, .15], 6, (0, -1, 0)))), hide)
    for x in (1, -1):
        c = [pt(.24 * x, -.84, -.70), pt(.30 * x, -1.02, -1.05), pt(.10 * x, -1.0, -1.52)]
        b.put("Jaw", G.tusk(c, .21, [(0, BRONZE), (.3, (255, 226, 160)), (1, (255, 252, 240))], G.GOLD, (.14,)), studs=False)
    for s, tag in ((1, "L"), (-1, "R")):                    # short feelers with golden needles
        m = (lambda q: q) if s > 0 else flip
        b.part("Feel" + tag, "Head", "part", "wave", tuple(pt(.52 * s, -.35, -.36)))
        b.solid("Feel" + tag, [m(loft([pt(.50, -.32, -.34), pt(.98, -.70, -.12), pt(.92, -1.18, -.50)], [.13, .15, .10], 6))], hide)
        b.solid("Feel" + tag, [m(horn([pt(.92, -1.12, -.44), pt(.86, -1.42, -.80), pt(.60, -1.52, -1.10)], .12, 4, 3, up=(1, 0, 0), full=.5))], D.gold)
    b.spot("Mouth", pt(0, -1.0, -1.0), "Head")
    b.spot("Eyes", pt(0, -.9, .1), "Head")

    # ---- three spools that circle it
    b.part("Spools", "Body", "part", "orbit", (0, .4, 3.3))
    for i, th in enumerate(([(0, (190, 40, 110)), (.5, ROSE), (1, (255, 196, 210))], [(0, SHADE), (1, IVORY)], [(0, NIGHT), (.5, INDIGO), (1, LILAC)])):
        a = i * 2 * math.pi / 3 + .5
        b.put("Spools", spool((math.cos(a) * 2.5, .4 + math.sin(a) * 2.5, 3.3 + .35 * (i - 1)), (math.sin(a) * .5, .3, 1), .78, th), studs=False)
    b.spot("Spools", (0, .4, 3.3), "Spools")
    return b
