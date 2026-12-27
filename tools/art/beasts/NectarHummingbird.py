"""NectarHummingbird (Cosmic): the jewel duelist. A tiny head behind a rapier as long as its body, with a golden guard where the beak begins; wings that are fans of
polished blades, a throat of violet scales, and a tail of light with two long quills that end in burning petals. It never lands.

MOVE: 2.2 s. 0 to .2 it salutes, rapier straight up; .44 a thrust to its left; .84 a thrust to its right; 1.0 it draws back with its wings swung forward; 1.2 one
thrust straight at you with both wings flung open; 2.2 rest. The wings (WingL, WingR) hum all the time.
EFFECT: every thrust leaves a thin violet cut (206, 112, 255) in the air at RapierTip that opens into a flower of five petals and closes again after half a second;
at 1.2 the third and largest flower opens before it, with drops of gold nectar, and emerald splinters fly from WingL and WingR."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, gem, horn, hull, loft, mix, window
from beasts import _face
from beasts import _gear as G
from beasts import _hair as H
from beasts import _s16_dawn as D

A = np.array
EMERALD, MINT, FOREST, WHITE, PEARL = (16, 184, 130), (104, 246, 196), (6, 78, 88), (246, 255, 250), (190, 224, 228)
VIOLET, PLUM, INK = (150, 62, 236), (74, 24, 132), (30, 14, 62)
GOLD, HONEY, BRONZE = D.GOLD, D.HONEY, D.BRONZE
LIGHT = (212, 122, 255)
green = D.tone(FOREST, MINT, .42, .62)
BLADE = [(0, FOREST), (.22, EMERALD), (.60, MINT), (.86, WHITE), (1, (255, 255, 255))]
SHORT = [(0, INK), (.35, PLUM), (.75, VIOLET), (1, (226, 170, 255))]
SWORD = ((0, -.45, .45, .9), (.10, -.80, .72, 1), (.42, -1.0, .86, .8), (.74, -.82, .90, .6), (.90, -.25, .78, .4), (1, .55, .55, 0))


def wing():
    """the L wing: a short strong arm, seven long swords, six daggers of violet over their roots, a guard of gold at the wrist -> (solid, glow, tip)"""
    root, elbow, wrist = A((.62, .15, 5.55)), A((1.45, .55, 5.95)), A((1.75, .10, 6.75))
    out = [F.bare([loft([root, root * .5 + elbow * .5, elbow, wrist], [.30, .30, .26, .22], 7, (0, 1, 0))]).paint(green)]
    tip = None
    for row, (count, longs, first, last, half, thick, cols, y) in enumerate(((8, (4.6, 5.6, 5.9, 5.5, 4.8, 4.0, 3.2, 2.4), 76, -62, .48, .24, BLADE, 0), (7, (2.3, 2.7, 2.8, 2.6, 2.3, 2.0, 1.6), 68, -56, .40, .55, SHORT, -.02))):
        for i in range(count):
            q = i / (count - 1)
            a = math.radians(first + (last - first) * q)
            d = D.unit((math.cos(a), .30 + .20 * q, math.sin(a)))
            o = wrist * (1 - q) + elbow * q * .8 + root * q * .2 + A((0, y + .05 * (i % 2), 0))
            n = A((.26, -1, .10))
            back = np.cross(n, d) * -1                      # the edge looks up and out, the back of the blade lies on the next one
            back = back if back[2] < 0 or a > 1.2 and back[0] > 0 else -back
            out.append(G.fin(o - d * .1, d, back, longs[i], half, cols, SWORD if row == 0 else "leaf", thick, edge=G.GOLD if row == 0 else None, bend=-.05))
            if i == 2 and row == 0:
                tip = o + d * longs[i]
    for i in range(5):                                      # scales over the shoulder
        p = root * (1 - i / 4) + wrist * (i / 4)
        d = D.unit((.85, .35, .10 - .35 * (1 - i / 4)))
        out.append(G.fin(p + (0, -.20, .02), d, np.cross(d, (0, -1, 0)), 1.05, .36, [(0, FOREST), (.5, EMERALD), (1, MINT)], "scale", .45))
    out.append(G.place(G.jewel(.34, None, G.GOLD, LIGHT, 5), wrist + (.05, -.36, .05), (.1, -1, .1)))
    out.append(G.place(G.jewel(.30, None, G.GOLD, LIGHT, 5), wrist + (.05, .34, .05), (-.1, 1, .1)))
    out.append(G.horn([wrist + (0, -.05, .1), wrist + (-.12, -.30, .62), wrist + (.10, -.62, 1.0)], .17, D.RAMP, 0, keel=.5))
    s, g = G.split(H.join(out), LIGHT)
    return s, g, tip


def petal(at, look, up, size, cols, n=5):
    """a flower that ends a long quill: petals round a light"""
    look, out = D.unit(look), []
    x = D.unit(np.cross(up, look))
    y = np.cross(look, x)
    for i in range(n):
        a = 2 * math.pi * i / n
        d = x * math.sin(a) + y * math.cos(a)
        out.append(G.fin(A(at, float) + d * size * .16, d + look * .18, np.cross(d, look), size, size * .36, cols, "leaf", .22))
    return H.join(out)


def build():
    b = F.Beast("NectarHummingbird", "Cosmic", 8.0, 11)

    # ---- body: small and hard as a cut stone, upright in the air
    b.part("Body", None, "part", "hover", (0, .2, 4.8))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    body = F.skin([loft([(0, 1.55, 2.75), (0, 1.10, 3.35), (0, .55, 4.20), (0, .10, 5.10), (0, -.22, 5.90), (0, -.42, 6.55)], [(.34, .30), (.70, .60), (1.02, .92), (1.14, 1.06), (.92, .86), (.60, .60)], 8, (0, 1, 0), square=.92),
                   *both(blob((.42, -.50, 5.10), (.58, .56, .82), (-16, 0, 0)))], 240, .05, 2, True).paint(green)
    body.mark([window((0, -1, 4.6), (0, 1, 0), [(-.72, .9), (.72, .9), (.86, .1), (.40, -1.7), (-.40, -1.7), (-.86, .1)])], WHITE, False, least=.05)
    b.put("Body", body)
    b.put("Body", H.fur(body, [[(.62, .25, 3.55), (0, -.05, 3.5)], [(.75, -.25, 4.15), (0, -.55, 4.1)], [(.80, -.60, 4.75), (0, -.95, 4.7)]], (0, .55, -1), .95, 3, [(0, PEARL), (.5, WHITE), (1, (255, 255, 255))], "covert", 3, True), studs=False)
    b.put("Body", H.fur(body, [[(.70, 1.35, 3.65), (0, 1.65, 3.7)], [(.85, .95, 4.5), (0, 1.35, 4.6)], [(.80, .60, 5.3), (0, 1.0, 5.4)]], (0, .50, -1), 1.05, 3, [(0, FOREST), (.5, EMERALD), (1, MINT)], "covert", 4, True), studs=False)
    # the throat: rows of violet scales like cut amethyst
    for j, (z, y, w, n) in enumerate(((5.30, -1.18, .95, 6), (5.62, -1.12, .90, 5), (5.94, -1.06, .76, 4), (6.24, -1.02, .56, 3))):
        for i in range(n):
            x = (i - (n - 1) / 2) * 2 * w / max(n - 1, 1)
            p = A((x, y + .55 * (x / 1.05) ** 2, z))
            b.put("Body", G.fin(p, (x * .30, -.38, -1), (1, 0, 0), .66, .27, [(0, PLUM), (.45, VIOLET), (1, (240, 160, 255))], "scale", .5), studs=False)
    # the sash of a swordsman, a stone where it is tied
    b.put("Body", G.strap(body, (0, .42, 4.35), D.unit((.42, -.52, .80)), .30, [(0, PLUM), (1, VIOLET)], G.GOLD, .10, 12), studs=False)
    p, o = G.spot(body, (0, .42, 4.35), D.unit((.42, -.52, .80)), 180, .3)
    for part, s in zip(("Body", "BodyGlow"), G.split(G.place(G.jewel(.36, None, G.GOLD, LIGHT, 8), p + o * .12, o), LIGHT)):
        b.put(part, s, studs=False)
    b.spot("Heart", p + o * .3, "Body")
    for s in (1, -1):                                       # small feet drawn up, each with a dagger for a spur
        q = A((.42 * s, -.05, 3.35))
        toes, claws = F.talons(0, 0, w=1, l=1.0, r=.12, h=.2)
        put = lambda shape: F.move(shape, q + (0, -.52, -.62), (38, 0, 0))                                         # noqa: E731,B023
        b.solid("Body", [loft([q + (0, .15, .2), q + (0, -.18, -.22), q + (0, -.48, -.56)], [.20, .13, .12], 6, (0, -1, 0)), *[put(t) for t in toes]], D.gold)
        b.solid("Body", [put(c) for c in claws], INK)
        b.put("Body", G.fin(q + (0, -.36, -.44), (.12 * s, .75, -1), (1, 0, 0), 1.35, .17, [(0, GOLD), (.12, GOLD), (.14, PEARL), (1, WHITE)], "leaf", .5), studs=False)

    # ---- head: tiny, masked, behind a rapier
    P, K = A((0, -.62, 7.12)), 1.50
    h = _face.placed(P, K, (6, 0, 0))
    at = lambda *q: h((A([q], float), []))[0][0][0]                                                                # noqa: E731
    b.part("Head", "Body", "part", "nod", tuple(at(0, .15, -.2)))
    skull = hull([(.36, .56, .34), (.42, -.28, .48), (.54, .05, .10), (.52, -.42, .02), (.40, .46, -.36), (.38, -.46, -.32), (.24, .70, .04)], True)
    brow = hull([(.06, -.58, .42), (.12, -.84, .34), (.52, -.50, .56), (.80, .16, .80), (.60, -.26, .36), (.12, -.78, .22), (.30, -.06, .60)])
    head = F.skin(h(skull, *both(brow)), 170, .038, 1, True).paint(green)
    look, eye = A((-.56, .82, -.06)), at(.42, -.48, .13)
    head.mark([window(eye, look, [(-.52, -.16), (-.34, .22), (.40, .40), (.86, .34), (.62, .02), (.10, -.34)], deep=.55, size=K)], INK)      # a duelist's mask
    b.part("HeadGlow", "Head", "glow", glow=LIGHT)
    burn = head.inlay([window(eye, look, [(-.26, -.09), (-.16, .08), (.24, .22), (.30, .04), (.03, -.14)], deep=.7, size=K)], LIGHT, .04)
    b.put("HeadGlow", burn)
    b.put("Head", head)
    for s in "LR":
        b.lid(s, burn, PLUM)
    # the rapier: a guard with bows of gold, then the long blade with a groove of light
    a, z = at(0, -.72, .06), at(0, -4.55, -.28)
    d = D.unit(z - a)
    u = D.unit(A((0, 0, 1)) - d * d[2])
    r = A((1.0, 0, 0))
    b.solid("Head", h(hull([(.24, -.42, .24), (.12, -.60, .32), (.28, -.44, -.16), (.13, -.98, .16), (.15, -.96, -.08)], True)), D.gold)
    b.solid("Head", [loft([a + d * q for q in (.30, .40, .58, .66)], [(.18, .18), (.46, .46), (.38, .38), (.20, .20)], 8, u)], D.gold)      # the cup
    for s in (1, -1):                                       # the bows, swept back to the cheeks
        for g, lift in ((.52, -.42), (.30, -.78)):
            c = [a + d * .48 + r * s * .62 * g + u * lift * .5, a + d * .14 + r * s * (.30 + g) + u * lift, a - d * .34 + r * s * (.42 + g) + u * lift, a - d * .70 + r * s * (.30 + g) + u * lift * .7]
            b.solid("Head", [loft(curve(c, 5), [.075, .085, .085, .08, .07, .05], 5, u)], D.gold)
    long = np.linalg.norm(z - a)
    b.put("Head", G.solid([[a + d * t + r * x * w + u * y * w for x, y in ((1, 0), (.28, .72), (-.28, .72), (-1, 0), (-.28, -.72), (.28, -.72))] for t, w in ((.62, .19), (.90, .17), (long * .6, .13), (long * .92, .075))] + [[z + d * .15]],
                           lambda i, k: mix(PEARL, WHITE, .5 + .5 * (k in (0, 1, 2))) if k in (0, 2, 3, 5) else A((150, 170, 214), float)), studs=False)
    b.solid("HeadGlow", [loft([a + d * t + u * y for t, y in ((.80, .115), (long * .55, .092), (long * .86, .06))], [(.045, .03), (.04, .025), (.015, .015)], 4, u)], LIGHT)
    b.spot("RapierTip", z, "Head")
    b.spot("Mouth", z, "Head")
    # the plume: three broad feathers swept back from the brow
    for x, l, lift, w in ((0, 2.5, .72, .28), (.24, 2.0, .42, .25), (-.24, 2.0, .42, .25), (.34, 1.35, .10, .20), (-.34, 1.35, .10, .20)):
        b.put("Head", H.feather(at(x, .05 + abs(x) * .4, .46 - abs(x) * .4), (x * .9, 1, lift), l, w, [(0, PLUM), (.35, VIOLET), (.7, (236, 150, 255)), (1, WHITE)], (x, -.4, 1), .16), studs=False)
    for part, s in zip(("Head", "HeadGlow"), G.split(G.place(G.jewel(.20, None, G.GOLD, LIGHT, 5), at(0, -.62, .47), (0, -.6, .8)), LIGHT)):
        b.put(part, s, studs=False)

    # ---- wings of blades
    s_, g_, tip = wing()
    for s, tag in ((1, "L"), (-1, "R")):
        q = (lambda x: x) if s > 0 else H.mirror
        b.part("Wing" + tag, "Body", "part", "flap", (.62 * s, .15, 5.55))
        b.part("Wing" + tag + "Glow", "Wing" + tag, "glow", glow=LIGHT)
        b.put("Wing" + tag, q(s_), studs=False)
        b.put("Wing" + tag + "Glow", q(g_))
        b.spot("Wing" + tag, tip * (s, 1, 1), "Wing" + tag)

    # ---- the tail: a fan of emerald, three plumes of light, two long quills with a flower at the end
    b.part("Tail", "Body", "part", "sway", (0, 1.35, 3.0))
    b.part("TailGlow", "Tail", "glow", glow=LIGHT)
    b.put("Tail", H.fan((0, 1.30, 2.95), (0, .62, -1), 2.6, 7, [(0, FOREST), (.4, EMERALD), (.8, MINT), (1, WHITE)], 92, (0, -1, -.5), [(0, PLUM), (.6, VIOLET), (1, (226, 170, 255))]), studs=False)
    for x, l in ((0, 1.0), (.8, .84), (-.8, .84)):
        c = [(x * .2, 1.45, 2.8), (x * .7, 2.35, 1.5), (x * 1.3, 2.75, .1), (x * 1.6, 2.15, -1.2 * l), (x * 1.75, 2.55, -2.5 * l)]
        b.put("TailGlow", H.streamer(c, .40, [(0, LIGHT), (1, LIGHT)], (.1, -1, 0)))
        e = curve(c, 9)
        b.put("Tail", H.join([G.fin(e[i], D.unit(e[i + 1] - e[i]) * .8 + A((k, 0, .1)), (0, 0, 1), .85 - .06 * i, .16, [(0, PLUM), (.5, VIOLET), (1, (240, 180, 255))], "leaf", .3) for i in (2, 3, 4, 5) for k in (1, -1)]), studs=False)
    PETAL = [(0, PLUM), (.4, VIOLET), (1, (255, 196, 255))]
    for s, tag in ((1, "L"), (-1, "R")):
        m, m2 = ((lambda q: q), (lambda q: q)) if s > 0 else (flip, H.mirror)
        b.part("Quill" + tag, "Tail", "part", "wave", (.3 * s, 1.40, 2.9))
        b.part("Quill" + tag + "Glow", "Quill" + tag, "glow", glow=LIGHT)
        c = curve([(.28, 1.42, 2.85), (1.15, 2.05, 1.25), (2.75, 2.10, .05), (4.15, 1.30, .55), (4.45, .60, 1.95)], 12)
        b.solid("Quill" + tag, [m(loft(c, np.linspace(.13, .07, 13), 5))], D.gold)
        for i in range(2, 11):                              # small barbs along the quill
            w, t = c[i + 1] - c[i - 1], D.unit(c[i + 1] - c[i - 1])
            o = D.unit(np.cross(t, (0, 1, 0)))
            for k in (1, -1):
                b.put("Quill" + tag, m2(G.fin(c[i], t + o * k * .8, np.cross(t, o), .52, .11, [(0, FOREST), (.6, EMERALD), (1, MINT)], "leaf", .5)), studs=False) if i % 2 == 0 else None
        b.put("Quill" + tag, m2(petal(c[-1] + (0, 0, .35), (.1, -1, .15), (0, 0, 1), 1.15, PETAL, 5)), studs=False)
        b.solid("Quill" + tag + "Glow", [m(gem(c[-1] + (0, 0, .35), (.1, -1, .15), 5, .46, .24, .22))], LIGHT)
        b.spot("Flower" + tag, (c[-1] + (0, 0, .35)) * (s, 1, 1), "Quill" + tag)
    return b
