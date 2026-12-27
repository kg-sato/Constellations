"""CoralFlamingo (Cosmic): a phoenix-crane that wears a reef. Two antlers of living coral branch over its head like a crown of trees, the wings open like fans
of rose and gold, and it walks on legs as tall as a house with one foot lifted, ready to strike with a beak like a scimitar.
MOVE: it draws one leg up under its body and stretches the neck (0 to 0.5 s), turns once round on the other toe with the fans half open (0.5 to 1.3 s), stops,
spreads both fans wide and bows its antlers towards you (1.3 to 1.7 s); it lowers the foot (to 2.2 s).
EFFECT: during the turn blocky branches of coral (rose with golden tips) grow out of the ground in a ring round Foot, in turns, half its height tall; when the
fans open pearls of golden light rise from all Coral spots and the branches fade from below."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _hair as Hr  # noqa: E402
import _mech as M  # noqa: E402
import _s10_abyss as X  # noqa: E402
import _s15_sea as Y  # noqa: E402
import _s7_face as E  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, curve, gem, hull, loft, mix, ramp, window  # noqa: E402

ROSE, BLUSH, PINK, WINE = (255, 104, 146), (255, 176, 190), (236, 60, 116), (150, 24, 84)
CREAM, GILT, INK = (255, 240, 232), (255, 206, 96), (64, 18, 58)
GLOW = (255, 206, 84)
FLIGHT = [(0, WINE), (.30, PINK), (.62, ROSE), (.80, (255, 190, 170)), (1, (255, 226, 130))]
TIPS = [(0, WINE), (.40, PINK), (.72, (120, 24, 82)), (1, INK)]
COVER = [(0, (206, 44, 104)), (.55, ROSE), (1, CREAM)]
CORAL = [(0, (196, 40, 74)), (.5, (255, 98, 88)), (1, (255, 156, 116))]
PALE = [(0, (255, 214, 178)), (1, (255, 250, 236))]
down = X.shade(BLUSH, ROSE, (222, 62, 118))
gold = X.shade((255, 240, 160), GILT, (190, 112, 40))


def leg(b, tag, hip, knee, heel, foot, tilt=0.0):
    """a crane's leg: a feathered thigh, a knob, a long shank in rings of gold, webbed talons"""
    h, k, e, f = (np.array(p, float) for p in (hip, knee, heel, foot))
    b.part("Leg" + tag, "Body", "part", "leg", hip)
    b.part("Shin" + tag, "Leg" + tag, "part", "shin", tuple(k))
    s = np.sign(h[0])
    thigh = F.skin([loft([h + (-.06 * s, .02, .34), h, h * .5 + k * .5, k], [(.52, .72), (.74, 1.0), (.62, .80), (.27, .30)], 8, (0, -1, 0)), blob(k, (.30,) * 3)], 130, .05, 1).paint(down)
    b.put("Leg" + tag, thigh)
    ring = lambda t, r: [h * (1 - t) + k * t + (math.sin(a) * r, -math.cos(a) * r, 0) for a in np.linspace(0, 2 * math.pi, 7)]           # noqa: E731
    b.put("Leg" + tag, Hr.fur(thigh, [ring(.52, .8), ring(.12, 1.0)], (0, .15, -1), 1.02, 7, COVER, "tuft", 3), studs=False)
    shank = lambda c, n: mix((255, 128, 110), (206, 58, 84), np.clip(.4 - n[:, 2], 0, 1))                       # noqa: E731
    b.solid("Shin" + tag, [loft([k + (e - k) * t for t in (-.03, .05, .12, .30, .7, .92, 1.0)], [.21, .29, .24, .17, .16, .19, .23], 7, (0, -1, 0)), blob(e, (.25, .27, .25))], shank)
    b.solid("Shin" + tag, [loft([e, e * .7 + f * .3, e * .15 + f * .85, f + (0, 0, .22)], [.21, .16, .17, .23], 7, (0, -1, 0))], shank)
    d = Y.unit(f - e)
    for t in (.24, .34, .80):
        b.solid("Shin" + tag, [M.hoop(e + (f - e) * t, d, .19, .055, .06, 8, bevel=1)], gold)
    b.solid("Shin" + tag, [M.hoop(k + (e - k) * .22, Y.unit(e - k), .22, .055, .07, 8, bevel=1)], gold)
    toes, claws = F.talons(f[0], f[1], w=1.6, l=2.1, r=.19, h=.32)
    turn_ = lambda q: F.move(q, (0, 0, f[2]), (tilt, 0, 0), (f[0], f[1], 0))                                     # noqa: E731
    b.put("Shin" + tag, F.skin([turn_(q) for q in toes], 130, .04, 1).paint(lambda c, n: mix((255, 120, 110), WINE, np.clip(.3 - n[:, 2], 0, 1))), studs=False)
    b.solid("Shin" + tag, [turn_(q) for q in claws], INK)
    webs = [hull([(x, y, z + w) for x, y, z in ((f[0], f[1] + .05, .06), (f[0] + .80 * a, f[1] - .66, .02), (f[0], f[1] - .86, .02), (f[0] + .36 * a, f[1] - .60, .02)) for w in (0, .09)]) for a in (1, -1)]
    b.solid("Shin" + tag, [turn_(q) for q in webs], ROSE)


def build():
    b = F.Beast("CoralFlamingo", "Cosmic", 8.6, 11.0)
    b.part("Body", None, "part", "breathe", (0, .3, 5.2))
    b.part("BodyGlow", "Body", "glow", glow=GLOW)
    body = F.skin([loft([(0, 2.0, 5.45), (0, 1.45, 5.35), (0, .75, 5.22), (0, 0, 5.22), (0, -.75, 5.45), (0, -1.25, 5.82), (0, -1.45, 6.2)],
                        [(.34, .28, .28), (.70, .56, .52), (.98, .80, .80), (1.04, .86, .94), (.86, .78, .94), (.60, .58, .70), (.44, .44, .48)], 9, square=.92),
                   *both(blob((.60, -.25, 5.6), (.50, .80, .50)))], 240, .055, 2, True).paint(down)
    b.put("Body", body)
    rows = [[(-.95, y, 4.9 + .1 * i), (-.5, y - .2, 4.5 + .12 * i), (0, y - .28, 4.35 + .14 * i), (.5, y - .2, 4.5 + .12 * i), (.95, y, 4.9 + .1 * i)] for i, y in enumerate((-.10, -.62, -1.10))]
    b.put("Body", Hr.fur(body, rows, (0, .75, -1), 1.15, 5, COVER, "tuft", 5), studs=False)

    leg(b, "L", (.62, .30, 4.75), (.80, -.28, 3.72), (.84, .40, 2.10), (.88, .12, 0))
    leg(b, "R", (-.62, .30, 4.75), (-.84, -.72, 3.90), (-.86, -.28, 2.40), (-.88, -.98, .72), 14)               # the lifted foot

    # ---- neck: an S in two parts, plates of shell in front, a string of pearls
    line = curve([(0, -1.20, 5.80), (0, -1.92, 6.45), (0, -1.86, 7.25), (0, -1.28, 7.85), (0, -1.10, 8.60), (0, -1.62, 9.25)], 12)
    thick = np.interp(np.arange(13), (0, 4, 9, 12), (.56, .40, .32, .34))
    b.part("Neck", "Body", "part", "nod", (0, -1.25, 5.9))
    b.part("Neck2", "Neck", "part", "nod", tuple(line[6]))
    necks = []
    for part, i0, i1 in (("Neck", 0, 7), ("Neck2", 6, 13)):
        s = F.skin(([blob(line[6], (thick[6] * .98,) * 3)] if i0 else []) + [loft(line[i0:i1], [(t, t * 1.06) for t in thick[i0:i1]], 8, (0, 1, 0))], 150, .045).paint(down)
        b.put(part, s)
        necks.append(s)
        for i in range(max(i0, 1), i1 - 1):
            p, t, _ = F.along(line, i)
            front = np.cross(t, (1, 0, 0))
            front = front if front[1] < 0 else -front
            q = thick[i]
            f = G.place(Y.shell((0, 0, 0), (0, -1, 0), (0, 0, -1), .52 * (q / .45) ** .6, [(0, PINK), (.5, BLUSH), (1, CREAM)], 3, 130, .22, .10, .07, rows=2, knob=False), p + front * q * .92 + t * .26, front, t)
            b.put(part, f, studs=False)
            if i % 2 == 0:                                  # feathers at the nape
                b.put(part, Hr.feather(p - front * q * .7, -front * .8 - t, .95, .20, COVER, -front, .10), studs=False)
    b.put("Neck", G.neck_rings(necks[0], [line[1], line[3]], 2, .20, light=None), studs=False)
    tag, lit = G.split(G.place(G.tag(.75, G.GOLD, light=GLOW), line[2] + (0, -.62, -.28), (0, -1, -.1)), GLOW)
    b.put("Neck", tag, studs=False)
    b.part("NeckGlow", "Neck", "glow", glow=GLOW)
    b.put("NeckGlow", lit, studs=False)

    # ---- head: a mask of wine, a beak like a scimitar with a black tip
    H = E.Frame((0, -1.75, 9.42), 1.42, (8, 0, 0))
    b.part("Head", "Neck2", "part", "nod", tuple(H.at((0, .15, -.1))))
    skull = hull([(.28, .46, .34), (.36, -.30, .42), (.44, .0, .14), (.42, -.40, .02), (.32, .40, -.26), (.32, -.46, -.20)], True)
    brow = hull([(.06, -.52, .32), (.10, -.76, .28), (.44, -.50, .42), (.60, .06, .62), (.50, -.28, .28), (.08, -.70, .16), (.26, -.04, .50)])
    head = F.skin(H(skull, hull([(.22, -.38, .30), (.17, -.72, .20), (.22, -.70, -.12), (.30, -.42, -.18)], True), *both(brow)), 260, .038, 1, True).paint(down)
    head.mark([window(H.at((.38, -.52, .08)), H.to((-.74, .66, 0)), [(-.50, -.10), (-.34, .16), (.26, .26), (.60, .20), (.24, -.12), (-.24, -.26)], deep=.8, size=1.3)], WINE)
    E.eyes(b, head, H, (.32, -.44, .13), (-.64, .76, -.10), INK, GLOW, PINK, .80)
    b.put("Head", head)
    b.part("HeadFace", "Head", "face")
    tone = lambda c, n: ramp([(0, CREAM), (.42, BLUSH), (.50, INK), (1, (36, 10, 40))], (H.at((0, -.5, 0))[1] - c[:, 1]) / 2.35)    # noqa: E731
    beak = loft([(0, -.42, .06), (0, -.80, .12), (0, -1.20, .08), (0, -1.55, -.12), (0, -1.78, -.46), (0, -1.82, -.80)], [(.27, .22, .14), (.24, .20, .13), (.21, .18, .12), (.17, .15, .11), (.10, .10, .08), 0], 7, (0, .3, 1))
    b.solid("Head", H(beak), tone)
    b.solid("Head", H(hull([(.04, -.45, .34), (.04, -1.10, .36), (.09, -.50, .20), (.09, -1.15, .22), (.03, -1.45, .12)], True)), gold)        # a ridge of gold on it
    b.solid("HeadFace", H(*E.row((.17, -1.40, -.10), (.23, -.66, -.02), 6, (.14, .10), .04)), (255, 250, 236))
    hinge = (0, -.26, -.10)
    b.part("Jaw", "Head", "part", "snap", tuple(H.at(hinge)))
    J = H.open(hinge, 20)
    b.solid("Jaw", J(loft([(0, -.34, -.14), (0, -.75, -.12), (0, -1.15, -.18), (0, -1.45, -.38), (0, -1.55, -.58)], [(.24, .07, .13), (.21, .07, .13), (.17, .06, .11), (.10, .05, .08), 0], 7, (0, .3, 1))), lambda c, n: np.where((n[:, 2] > .55)[:, None], np.array((206, 44, 96), float), tone(c, n)))
    b.solid("Jaw", J(hull([(x * s, y, z) for s in (1, -1) for x, y, z in ((.20, -.20, -.16), (.16, -.70, -.22), (.10, -.30, -.52), (.05, -.72, -.44))])), (230, 58, 112))
    # a crest of long feathers behind the antlers
    b.put("Head", Hr.row(head, [H.at((.06, .30, .40)), H.at((.26, .32, .26)), H.at((.34, .30, -.02))], (.25, 1, -.30), 3, 1.35, COVER, "lock", 2, True, thick=.4)[0], studs=False)

    # ---- the reef on its head
    b.part("Crown", "Head", "part", "follow", tuple(H.at((0, .05, .45))))
    b.part("CrownGlow", "Crown", "glow", glow=GLOW)
    ends = []
    for path, q, sd in (((.62, -.12, 1), 1.22, 4), ((.95, .30, .42), .74, 9)):
        t = Y.tree(H.at((.24, .06 if q > 1 else .22, .38 if q > 1 else .26)), path, (1, .25, -.55), q, .205 if q > 1 else .145, 3 if q > 1 else 2, CORAL, PALE, 36, seed=sd, light=GLOW, flat=.45, taper=.76, ends=ends)
        solid, lit = G.split(t, GLOW)
        b.put("Crown", solid, G.mirror(solid), studs=False)
        b.put("CrownGlow", lit, G.mirror(lit), studs=False)
    for i, q in enumerate(ends[:3]):
        b.spot("Coral%d" % (i * 2 + 1), q, "Crown")
        b.spot("Coral%d" % (i * 2 + 2), q * (-1, 1, 1), "Crown")
    b.put("Crown", Y.shell(H.at((0, -.16, .30)), H.to((0, -.80, .60)), H.to((0, .6, .8)), .85, [(0, PINK), (.5, BLUSH), (1, CREAM)], 5, 140, .22, .10, .08, rows=3), studs=False)
    b.put("Crown", Y.pearl(H.at((0, -.36, .46)), .17, n=7), studs=False)
    b.put("Crown", Y.pearls([H.at(q) for q in ((-.46, -.30, .40), (-.30, -.52, .36), (0, -.60, .33), (.30, -.52, .36), (.46, -.30, .40))], .065, 9), studs=False)

    # ---- wings: two fans, each a half circle of long blades over a short row, on an arm of coral pink
    for s, tag in ((1, "L"), (-1, "R")):
        side = (lambda q: q) if s > 0 else G.mirror
        root = np.array((.80, -.20, 5.95))
        b.part("Wing" + tag, "Body", "part", "flap", (root[0] * s, *root[1:]))
        b.part("Wing" + tag + "Glow", "Wing" + tag, "glow", glow=GLOW)
        c = root + (1.05, .30, .42)                         # the hand from which the fan opens
        look = Y.unit((.10, -1, .22))
        x, y, z = Y.axes(look)
        x = x if x[0] > 0 else -x
        b.put("Wing" + tag, side(F.bare([loft([root - (.25, 0, .10), root * .5 + c * .5 + (0, 0, .12), c + x * .1], [(.34, .30), (.28, .24), (.22, .18)], 7)]).paint(down)), studs=False)
        n = 10
        for i in range(n):
            a = math.radians(-24 + 140 * i / (n - 1))
            d = x * math.cos(a) + y * math.sin(a) + z * -.12
            long = 3.55 * (1 - .10 * abs(i - 4.5) / 4.5) * (1 if i % 2 else .95)
            at = c + d * .15 - z * (.05 + .035 * i)
            b.put("Wing" + tag, side(Hr.feather(at, d, long, .50, FLIGHT if i % 3 else TIPS, z, -.05, .04, -9)), studs=False)
            if i % 2 == 0:
                b.put("Wing" + tag, side(Hr.feather(at + z * .14, d, long * .60, .48, COVER, z, -.05, .03, -9)), studs=False)
                e = at + d * long * .80 + z * .13                 # an eye of gold on every second blade
                k = F.bare([gem(e, z, 4, .20, .11, .07)])
                b.put("Wing" + tag + "Glow", side(F.Skin(k.q, [np.array(GLOW, float)] * len(k.q))), studs=False)
            if i % 2:
                b.put("Wing" + tag, side(Hr.feather(at + z * .26, d, long * .34, .44, [(0, PINK), (1, (255, 214, 130))], z, -.05, 0, -9, shape="covert")), studs=False)
        boss, lit = G.split(G.place(G.jewel(.30, GLOW, G.GOLD, GLOW, 8), c + z * .42, z, y), GLOW)
        b.put("Wing" + tag, side(Y.shell(c + z * .30 - y * .30 - x * .2, z, y * .8 + x * .6, .80, [(0, PINK), (.5, BLUSH), (1, CREAM)], 5, 150, .25, 0, .07, rows=2)), side(boss), studs=False)
        b.put("Wing" + tag + "Glow", side(lit), studs=False)
        b.spot("Wing" + tag, (c + (x * .6 + y) * 3.0) * (s, 1, 1), "Wing" + tag)

    # ---- tail: a train of feathers with pearls at their ends
    b.part("Tail", "Body", "part", "sway", (0, 1.85, 5.42))
    b.put("Tail", Hr.fan((0, 1.75, 5.45), (0, 1, .12), 2.0, 5, FLIGHT, 80, cover=COVER), studs=False)
    for k, (dx, dz, long) in enumerate(((.30, .2, 1.0), (.85, -.35, .86))):
        for s in (1, -1):
            e = np.array((1.7 * dx * s, 1.8 + 3.0 * long, 4.35 + dz * 2))
            b.put("Tail", Hr.streamer([(.14 * s, 1.9, 5.42), (dx * .7 * s, 2.9, 5.60 + dz * .4), (1.2 * dx * s, 1.8 + 2.2 * long, 5.10 + dz), e], .30, FLIGHT, eye=(255, 226, 140)), studs=False)

    b.part("Pearls", "Neck", "glow", "orbit", tuple(line[6]), GLOW)
    for i in range(5):
        a = 2 * math.pi * i / 5 + .4
        b.solid("Pearls", [gem(line[6] + (1.35 * math.sin(a), -1.35 * math.cos(a) + .3, .22 * math.sin(2 * a)), (math.sin(a), -math.cos(a), 0), 4, .20 - .02 * (i % 3), .06, .06)], GLOW)
    b.spot("Foot", (.88, .1, .05), "ShinL")
    b.spot("Mouth", H.at((0, -1.5, -.3)), "Head")
    return b
