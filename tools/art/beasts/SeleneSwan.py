"""SeleneSwan (Celestial): the swan queen of the moon, half dragon. A long neck in silver scales, a crown, four wings, seven moons that circle her throat.
MOVE: 0 to .7 s she bows: Neck 30 degrees down and forward, all four wings (WingL, WingR, FinL, FinR) close round her by 40 degrees; .7 to 1.1 s she rises and
throws all four open, 15 degrees past their rest; 1.1 to 2.0 s she holds, the beak open, and settles back.
EFFECT: at .9 s a lake of moonlight spreads on the ground from Feet to three times her width: a flat pale disc with square-cut ripples that run outward; her
moons (MoonsGlow) flare and swing out to twice their circle; white feathers sink from WingL and WingR until 2.2 s."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, horn, hull, loft, mix, ramp, window
from beasts import _gear as G, _hair as H, _head, _moon

WHITE, MIST, BLUE, DEEP = (250, 252, 255), (178, 200, 250), (92, 134, 240), (36, 48, 134)
GOLD, DARK = (255, 204, 92), (30, 30, 74)
LIGHT = (255, 228, 128)
FLIGHT = [(0, (120, 156, 244)), (.35, (206, 222, 255)), (.74, WHITE), (.80, BLUE), (1, DEEP)]
COVERT = [(0, (150, 178, 244)), (.6, (232, 240, 255)), (1, WHITE)]


def down_(c, n):
    return mix(WHITE, MIST, np.clip(.30 - .75 * n[:, 2], 0, 1))


def silver(c, n):
    return ramp([(0, (88, 108, 190)), (.5, (176, 194, 240)), (1, (240, 246, 255))], np.clip(.5 + .5 * n[:, 2] - .12 * n[:, 1], 0, 1))


def gold(c, n):
    return mix((208, 134, 40), (255, 226, 130), .5 + .5 * n[:, 2])


def build():
    b = F.Beast("SeleneSwan", "Celestial", 8.6, 10.5)
    b.part("Body", None, "part", "hover", (0, .3, 3.3))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    body = F.skin([loft([(0, 2.35, 3.62), (0, 1.65, 3.40), (0, .80, 3.16), (0, -.10, 3.12), (0, -.90, 3.36), (0, -1.45, 3.80), (0, -1.70, 4.25)],
                        [(.40, .34, .34), (.80, .62, .60), (1.08, .84, .84), (1.12, .88, .98), (.94, .80, .98), (.68, .62, .76), (.52, .50, .56)], 8, square=.92),
                   *both(blob((.62, -.30, 3.55), (.52, .80, .50)))], 420, .06, 2, True).paint(down_)
    b.put("Body", body)
    # a breastplate of silver scales that grows out of the neck, a moon in its middle
    b.solid("Body", F.scutes([(0, -1.62, 4.30), (0, -1.45, 3.88), (0, -1.15, 3.42), (0, -.70, 3.00), (0, -.15, 2.72), (0, .45, 2.62)], [.52, .60, .68, .66, .56, .4], [.58, .62, .56, .46, .46, .4], lambda i: ((0, -1, -.15), (0, -1, -.45), (0, -.75, -.8), (0, -.4, -1), (0, -.1, -1))[i], .12), silver)
    b.solid("BodyGlow", [_moon.crescent((0, -2.30, 3.72), (0, -1, -.30), .34, .13, .10, 240, 0, 8)], LIGHT)

    # ---- legs: black talons under thighs of down
    for s, tag, y in ((1, "L", -.22), (-1, "R", .20)):
        hip, knee, heel = np.array((.58 * s, .28, 2.72)), np.array((.74 * s, -.06 + y, 1.98)), np.array((.76 * s, .44 + y, 1.26))
        foot = np.array((.82 * s, .10 + y, 0))
        b.part("Leg" + tag, "Body", "part", "leg", tuple(hip))
        thigh = F.skin([loft([hip + (-.08 * s, .02, .30), hip, knee, knee * .5 + heel * .5], [(.36, .48), (.50, .64), (.38, .46), (.20, .22)], 8, (0, -1, 0))], 110, .05, 1).paint(down_)
        b.put("Leg" + tag, thigh)
        ring = lambda z, r: [hip * .25 + knee * .75 + (math.sin(a) * r * s, -math.cos(a) * r, z) for a in np.linspace(0, 2 * math.pi, 7)]      # noqa: E731
        b.put("Leg" + tag, H.fur(thigh, [ring(-.05, .6), ring(.40, .7)], (0, .15, -1), .66, 6, COVERT, "tuft", 3), studs=False)
        toes, claws = F.talons(foot[0], foot[1], l=1.9, r=.20)
        b.put("Leg" + tag, F.skin([loft([knee * .6 + heel * .4, heel, heel * .4 + foot * .6, foot + (0, 0, .2)], [.22, .23, .18, .23], 7, (0, -1, 0)), *toes], 260, .04, 1).paint(lambda c, n: mix((62, 66, 132), DARK, np.clip(.3 - n[:, 2], 0, 1))), studs=False)
        b.solid("Leg" + tag, claws, gold)
        b.solid("Leg" + tag, [_moon.ring(heel * .16 + foot * .84 + (0, 0, .06), (0, .1, 1), .27, .05, 8, 1.4)], gold)
        for i in range(3):                                  # scales down the shank
            p = heel * (.92 - .26 * i) + foot * (.08 + .26 * i) + (0, -.17, 0)
            b.solid("Leg" + tag, [hull([p + q for q in ((-.17, .06, .14), (.17, .06, .14), (-.13, -.07, .10), (.13, -.07, .10), (0, -.08, -.18), (-.13, .06, -.10), (.13, .06, -.10))])], silver)

    # ---- the neck: a tall S in two parts, plates in front, a blade of scales behind
    line = curve([(0, -1.50, 4.00), (0, -2.02, 4.75), (0, -1.90, 5.60), (0, -1.38, 6.40), (0, -1.30, 7.20), (0, -1.85, 7.75)], 12)
    thick = np.interp(np.arange(13), (0, 4, 9, 12), (.66, .52, .42, .42))
    b.part("Neck", "Body", "part", "nod", (0, -1.55, 4.15))
    b.part("Neck2", "Neck", "part", "nod", tuple(line[6]))
    b.put("Neck", F.skin([loft(line[:7], [(t, t * 1.08) for t in thick[:7]], 8, (0, 1, 0))], 170, .05).paint(down_))
    b.put("Neck2", F.skin([blob(line[6], (thick[6] * .98,) * 3), loft(line[6:], [(t, t * 1.08) for t in thick[6:]], 8, (0, 1, 0))], 190, .045).paint(down_))
    for part, i0, i1 in (("Neck", 1, 7), ("Neck2", 7, 12)):
        for i in range(i0, i1):
            p, t, _ = F.along(line, i)
            front = np.cross(t, (1, 0, 0))
            front = front if front[1] < 0 else -front
            q, w = thick[i], .30 - .008 * i
            # two plates to a joint: a blue one below, a silver one over it that ends in a point like a shield
            shield = lambda k, out, tip: hull([p + front * q * .45 + (x * q * 1.02 * k, 0, 0) + t * z for x in (-1, 1) for z in (-w * .7, w)] + [p + front * (q + out) + (x * q * .60 * k, 0, 0) + t * z for x in (-1, 1) for z in (-w * .55, w * .85)] + [p + front * (q + out + .06) - t * w * tip])      # noqa: E731
            b.solid(part, [shield(1.10, .05, 1.75)], lambda c, n: mix(DEEP, BLUE, .5 + .5 * n[:, 2]))
            b.solid(part, [shield(.96, .13, 1.35)], silver)
            b.put(part, G.fin(p - front * q * .82, -front - t * .35, -t, (.86, .52, .66)[i % 3], .25, [(0, DEEP), (.5, BLUE), (1, WHITE)], edge=(255, 214, 110) if i % 3 == 0 else None), studs=False)
    # a collar of gold
    for i, r in ((3, .72), (4, .66)):
        p, t, _ = F.along(line, i)
        b.solid("Neck", [_moon.ring(p, t, r, .07, 10, 1.3)], gold)

    # ---- head: a swan's beak that can tear, dark mask, a crown
    f = _head.Face(b, (0, -2.02, 7.88), 1.50, LIGHT, 12, "Neck2", gape=20)
    brow = hull([(.06, -.56, .34), (.10, -.80, .28), (.46, -.52, .44), (.58, -.02, .60), (.50, -.32, .30), (.08, -.74, .18), (.26, -.08, .52)])
    head = f.skull([hull([(.30, .46, .36), (.36, -.36, .42), (.46, .0, .14), (.46, -.42, .0), (.34, .4, -.28), (.34, -.48, -.22)], True), hull([(.22, -.40, .32), (.16, -.80, .18), (.24, -.76, -.10), (.32, -.45, -.18)], True), *both(brow)], 300, down_, (130, 40, 90), .036)
    head.mark([window(f.at((.4, -.62, .05)), (-.70, .70, 0), [(-.60, -.06), (-.40, .16), (.22, .26), (.42, .12), (.20, -.16), (-.30, -.26)], deep=.9)], DARK)
    f.eyes(head, (.34, -.48, .12), (-.62, .78, -.10), None, [(-.20, -.06), (-.12, .05), (.21, .16), (.23, .04), (.02, -.10)], DARK, MIST)
    b.put("Head", head)
    b.solid("Head", f.h(hull([(.20, -.66, .22), (.24, -.66, -.10), (.13, -1.30, .10), (.17, -1.36, -.06), (.07, -1.62, .02), (.07, -1.66, -.14), (.04, -1.60, -.26)], True)), lambda c, n: ramp([(0, DARK), (.40, (255, 170, 50)), (1, (255, 214, 110))], (f.at((0, -.45, 0))[1] - c[:, 1]) / 1.3))
    b.solid("Head", f.h(hull([(.10, -.62, .24), (.12, -.86, .28), (.09, -.96, .16), (.13, -.74, .10), (.05, -.66, .40)], True)), DARK)          # the knob over the beak
    b.solid("HeadFace", f.h(*_head.row((.13, -1.38, -.08), (.21, -.84, -.10), 5, .042, .12)), WHITE)
    b.part("Jaw", "Head", "part", "snap", tuple(f.at(f.hinge)))
    b.part("JawFace", "Jaw", "face")
    b.solid("Jaw", f.j(hull([(.24, -.36, -.14), (.22, -.40, -.32), (.14, -1.24, -.16), (.05, -1.46, -.15), (.10, -1.1, -.28)], True)), lambda c, n: np.where((n[:, 2] > .55)[:, None], np.array((170, 44, 92), float), mix((255, 176, 60), DARK, np.clip((c[:, 1] - f.at((0, -.8, 0))[1]) / .4, 0, 1))))
    b.solid("JawFace", f.j(*_head.row((.10, -1.24, -.17), (.18, -.80, -.16), 4, .036, -.10)), WHITE)
    # the crown: a circlet with a moon, tall blades behind it
    b.part("Crown", "Head", "part", "follow", tuple(f.at((0, 0, .5))))
    b.part("CrownGlow", "Crown", "glow", glow=LIGHT)
    b.solid("Crown", f.h(loft([(0, -.02, .44), (0, .0, .60)], [(.44, .50), (.47, .53)], 8, (0, 1, 0))), gold)
    for x, long in ((0, 1.10), (.24, .86), (-.24, .86), (.42, .62), (-.42, .62)):
        o = np.array((x, .16 + abs(x) * .3 * 0, .56))
        b.solid("Crown", f.h(loft([o, o + (x * .30, .10, long * .45), o + (x * .62, .26, long)], [(.10, .06), (.135, .07), 0], 4, (0, 1, 0), 0)), gold)
        b.solid("CrownGlow", f.h(loft([o + (x * .16, -.03, long * .22), o + (x * .30, .02, long * .45), o + (x * .46, .12, long * .72)], [0, (.055, .10), 0], 4, (0, 1, 0), 0)), LIGHT)
    b.solid("CrownGlow", f.h(_moon.crescent((0, -.56, .66), (0, -1, .3), .15, .055, .05, 240, 0, 8)), LIGHT)
    nape = [f.at((.06, .34, .34)), f.at((.30, .30, .22)), f.at((.36, .26, -.04))]
    b.put("Head", H.row(head, nape, (.25, 1, -.25), 3, .95, FLIGHT, "lock", 2, True, thick=.4)[0], studs=False)

    # ---- four wings: the great pair raised, the lower pair spread like a mantle
    up = H.wing((.62, -.30, 3.95), 6.4, FLIGHT, COVERT, fold=.10, lift=52, pitch=52, sweep_=8, size=1, seed=2)
    low = H.wing((.70, .45, 3.40), 4.5, FLIGHT, COVERT, fold=.12, lift=2, pitch=46, sweep_=22, size=0, seed=5)
    for name, w, at in (("Wing", up, (.62, -.30, 3.95)), ("Fin", low, (.70, .45, 3.40))):
        for tag, s, side in (("L", 1, lambda q: q), ("R", -1, H.mirror)):
            b.part(name + tag, "Body", "part", "flap", (at[0] * s, *at[1:]))
            b.put(name + tag, side(w["arm"]), side(w["hand"]), studs=False)
            b.spot(name + tag, w["tip"] * (s, 1, 1), name + tag)
            p = w["wrist"] * (s, 1, 1)                      # a clasp of gold with a moon stone at every wrist
            q = .22 if name == "Wing" else .17
            b.part(name + tag + "Glow", name + tag, "glow", glow=LIGHT)
            clasp, shine = G.split(G.place(G.jewel(q, LIGHT, G.GOLD, LIGHT, 8), p + (.05 * s, -.24, .10), (.25 * s, -1, .35)), LIGHT)
            b.put(name + tag, clasp, studs=False)
            b.put(name + tag + "Glow", shine, studs=False)

    # ---- tail: a train of broad feathers
    b.part("Tail", "Body", "part", "sway", (0, 2.10, 3.55))
    b.put("Tail", H.fan((0, 2.00, 3.56), (0, 1, .55), 2.7, 7, FLIGHT, 86, cover=COVERT), studs=False)
    for s in (1, -1):
        b.put("Tail", H.streamer([(.22 * s, 2.1, 3.50), (.62 * s, 3.3, 3.30), (1.10 * s, 4.4, 2.70), (1.75 * s, 5.3, 2.60)], .30, FLIGHT, eye=GOLD), studs=False)

    # ---- the moons that circle her throat, from new to full and back
    p = line[5]
    b.part("Moons", "Neck", "part", "orbit", tuple(p))
    b.part("MoonsGlow", "Moons", "glow", glow=LIGHT)
    for i in range(7):
        a = 2 * math.pi * i / 7
        o = np.array(p) + (math.sin(a) * 1.34, -math.cos(a) * 1.34, .12 * math.sin(3 * a))
        d = (math.sin(a), -math.cos(a), 0)
        full = 1 - abs(i - 3) / 3
        if full > .9:
            b.solid("MoonsGlow", [hull([o + np.array(d) * e + np.array((d[1], -d[0], 0)) * math.cos(t) * .24 + np.array((0, 0, 1)) * math.sin(t) * .24 for t in np.linspace(0, 2 * math.pi, 9)[:-1] for e in (-.05, .05)])], LIGHT)
        else:
            b.solid("MoonsGlow", [_moon.crescent(o, d, .19, .07 + .05 * full, .06, 230 + 40 * full, 90 if i < 3 else -90, 6)], LIGHT)
        b.solid("Moons", [_moon.ring(o, d, .33, .036, 8)], silver)
    # the moon itself stands behind her, in a ring of silver
    b.part("Ring", "Body", "part", "float", (0, .75, 6.9))
    b.part("RingGlow", "Ring", "glow", glow=LIGHT)
    c = np.array((0, .72, 7.10))
    b.solid("RingGlow", [_moon.crescent(c, (0, -1, 0), 1.52, .46, .13, 236, 38, 12)], LIGHT)
    b.solid("Ring", [_moon.ring(c, (0, -1, 0), 2.10, .085, 16, 1.2)], silver)
    b.solid("Ring", [hull([c + (math.sin(a) * r + math.cos(a) * w, y, math.cos(a) * r - math.sin(a) * w) for r, w, y in ((1.92, 0, 0), (2.10, -.15, 0), (2.10, .15, 0), (2.10, 0, -.17), (2.10, 0, .17), (2.42 + .16 * (i % 2 == 0), 0, 0))]) for i, a in enumerate(np.radians(np.arange(0, 360, 45)))], gold)
    b.spot("Mouth", f.at((0, -1.4, -.2)), "Head")
    b.spot("Feet", (0, 0, .05), "Body")
    b.spot("Moon", p, "Neck")
    return b
