"""MoonRabbit (Mythic): the warrior who pounds the moon. A tall hare in night-blue armour, ears like two swords, a mortar hammer where its right fist should be.
MOVE: 0 to .5 s it coils: knees bent, ArmR with the hammer far back; .5 to .75 s it leaps forward half its height; .75 to .9 s the hammer comes over in one arc and
strikes the ground in front of it; .9 to 1.3 s it stays low, ears swept back by 20 degrees; 1.3 to 1.9 s it rises, the hammer returns.
EFFECT: at .9 s a crescent wave of gold light runs forward from Hammer along the ground for three times its height, growing wider, with square chips of white rice dust;
the bands of the hammer (ForeRGlow) flash; two thin gold lines follow the tips of the ears (EarL, EarR) during the leap."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, horn, hull, loft, mix, ramp, window
from beasts import _brute, _gear as G, _hair as H, _head, _moon

FUR, SHADE = (240, 244, 255), (166, 184, 232)
STEEL, SKY, NIGHT = (58, 92, 204), (134, 180, 255), (26, 36, 96)
GOLD = (255, 200, 70)
LIGHT = (255, 224, 100)
LOCK = [(0, (120, 140, 206)), (.40, (204, 216, 248)), (1, (255, 255, 255))]


def fur(c, n):
    return mix(FUR, SHADE, np.clip(.28 - .62 * n[:, 2], 0, 1))


def steel(c, n):
    return ramp([(0, NIGHT), (.5, STEEL), (1, SKY)], np.clip(.46 + .5 * n[:, 2] - .10 * n[:, 1], 0, 1))


def gold(c, n):
    return mix((206, 130, 36), (255, 222, 116), .5 + .5 * n[:, 2])


def plate(b, part, pts, grow=.05):
    """a plate of armour with a gold plate a little larger behind it, whose edge shows. pts = its outer face; it is closed towards the body"""
    p = np.array(pts, float)
    mid = p.mean(0)
    v = p - mid
    n = np.linalg.svd(v)[2][2]
    n = n if n @ (mid - (0, 0, mid[2])) > 0 else -n
    wide = v / np.linalg.norm(v, axis=1, keepdims=True)
    b.solid(part, [hull(np.vstack([p, p - n * .16, [mid + n * .10]]))], steel)
    b.solid(part, [hull(np.vstack([p + wide * grow * 1.6 - n * .05, p + wide * grow * 1.6 - n * .20]))], gold)


def build():
    b = F.Beast("MoonRabbit", "Mythic", 8.4, 9.2)
    b.part("Body", None, "part", "breathe", (0, .1, 3.2))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    body = F.skin([loft([(0, .16, 2.60), (0, .10, 3.05), (0, .06, 3.55), (0, -.06, 4.20), (0, -.16, 4.75), (0, -.28, 5.20)], [(.92, .70, .70), (.86, .64, .64), (.90, .66, .66), (1.36, .92, .82), (1.52, .86, .84), (.66, .58, .60)], 8, (0, -1, 0), square=.88),
                   *both(blob((1.26, -.12, 4.78), (.66, .68, .58)))], 260, .06, 2, True).paint(fur)
    b.put("Body", body)

    # ---- armour: breastplate with a moon, belt, skirt of plates
    b.solid("Body", both(hull([(.03, -1.12, 5.00), (.03, -1.26, 4.34), (.03, -1.00, 3.66), (.88, -.98, 5.04), (1.22, -.80, 4.50), (.86, -.74, 3.80), (.46, -1.20, 4.66), (.7, -.3, 5.0), (1.0, -.3, 4.3), (.6, -.2, 3.7), (.03, -.3, 3.7), (.03, -.3, 5.0)])), steel)
    b.solid("Body", [hull([(-1.0, -.60, 5.06), (1.0, -.60, 5.06), (-.86, -1.10, 5.02), (.86, -1.10, 5.02), (-.88, -.98, 5.18), (.88, -.98, 5.18), (-.8, -.3, 5.20), (.8, -.3, 5.20)])], gold)
    b.solid("BodyGlow", [_moon.crescent((0, -1.30, 4.42), (0, -1, .10), .34, .125, .08, 240, 35, 8)], LIGHT)
    b.solid("Body", both(hull([(.05, -.92, 3.66), (.05, -.94, 3.36), (.80, -.62, 3.62), (.80, -.64, 3.32), (.86, .1, 3.6), (.86, .1, 3.30), (.05, -.2, 3.6), (.05, -.2, 3.3)])), (40, 50, 116))         # ribs of dark mail over the belly
    b.solid("Body", [loft([(0, .10, 2.98), (0, .10, 3.26)], [(1.06, .88), (1.02, .84)], 8, (0, -1, 0), square=.8)], (92, 58, 70))
    b.solid("Body", [hull([(math.sin(a) * r, -.86 - .10 * (r < .2), 3.12 + math.cos(a) * r) for a in np.linspace(0, 2 * math.pi, 9)[:-1] for r in (.26, .16)])], gold)
    for a, w, long in ((0, .32, 1.0), (42, .36, .92), (-42, .36, .92), (90, .40, .84), (-90, .40, .84), (140, .36, .84), (-140, .36, .84)):
        d = np.array((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
        t, o = np.array((-d[1], d[0], 0)), np.array((0, .10, 0)) + d * (1.36, 1.02, 0)
        q = lambda x, z, out: o + t * x * w + d * out + (0, 0, z)                                               # noqa: E731
        plate(b, "Body", [q(-1, 3.00, .04), q(1, 3.00, .04), q(-1.12, 3.0 - long * .55, .20), q(1.12, 3.0 - long * .55, .20), q(0, 3.0 - long, .28)])

    # ---- legs of a hare: long feet, high heels, greaves
    for s, tag, y in ((1, "L", -.42), (-1, "R", .40)):
        hip, knee, hock, foot = np.array((.66 * s, .12, 2.72)), np.array((1.08 * s, -.52 + y * .8, 1.98)), np.array((1.12 * s, .56 + y, 1.12)), (1.20 * s, -.10 + y)
        up, low, claws = F.limb(hip, knee, hock, foot, ((.70, .84), .52, .36), (120, 220), w=1.10, l=2.05, h=.50, toes=3, claw=1.2)
        up.paint(fur)
        b.leg(tag, hip, knee, up, low.paint(fur))
        b.solid("Shin" + tag, claws, NIGHT)
        d = (hock - knee) / np.linalg.norm(hock - knee)
        f = np.array((0, -1, 0)) + d * d[1]
        f /= np.linalg.norm(f)
        x = np.array((1.0, 0, 0))
        m = knee * .52 + hock * .48 + f * .34
        b.solid("Shin" + tag, [hull([m + x * u * .44 + d * v + f * w for u, v, w in ((-1, -.52, -.05), (1, -.52, -.05), (-.55, -.44, .16), (.55, -.44, .16), (0, -.80, .20), (-.8, .42, -.05), (.8, .42, -.05), (-.4, .40, .12), (.4, .40, .12), (0, .62, .02), (0, -.1, .22))])], steel)
        b.solid("Shin" + tag, [hull([knee + f * .44 + x * u * .30 + d * v + f * w for u, v, w in ((-1, 0, 0), (1, 0, 0), (0, -.30, .02), (0, .24, .02), (0, 0, .20))])], gold)
        b.solid("Shin" + tag, [loft([(foot[0], y * 1.0 + .28, .44), (foot[0], y * 1.0 + .22, .60)], [(.46, .50), (.42, .44)], 8, (0, -1, 0))], gold)
        b.solid("Shin" + tag, [hull([(foot[0] + u * .48, foot[1] + v, z) for u, v, z in ((-1, .10, .50), (1, .10, .50), (-1, -.66, .44), (1, -.66, .44), (-.5, .05, .70), (.5, .05, .70), (0, -1.0, .44), (0, -.58, .66))])], steel)

    # ---- the L arm: a gauntlet with claws, held before the chest
    sh, el, wr = np.array((1.46, -.12, 4.80)), np.array((2.42, .26, 3.92)), np.array((2.10, -1.14, 3.84))
    flesh, claws = _brute.hand(wr, (-.18, -1, .42), (-.55, -.1, -.6), 1, 1.02, 4, .8, .95)
    top, low = _brute.arm(sh, el, wr, (.68, .48, .54, .40), flesh, (100, 300))
    _brute.put(b, "L", sh, el, top.paint(fur), low.paint(fur))
    b.solid("ForeL", claws, NIGHT)

    # ---- the R arm swings the hammer
    sh, el, wr = np.array((-1.46, -.12, 4.80)), np.array((-2.56, .30, 4.02)), np.array((-3.02, -.42, 2.96))
    top, low = _brute.arm(sh, el, wr, (.74, .54, .62, .48), (), (100, 110))
    _brute.put(b, "R", sh, el, top.paint(fur), low.paint(fur))
    b.part("ForeRGlow", "ForeR", "glow", glow=LIGHT)
    for s, tag, e_, w_ in ((1, "L", (2.42, .26, 3.92), (2.10, -1.14, 3.84)), (-1, "R", (-2.56, .30, 4.02), (-3.02, -.42, 2.96))):
        e_, w_ = np.array(e_), np.array(w_)
        d = (w_ - e_) / np.linalg.norm(w_ - e_)
        k = .62 if s > 0 else .70
        b.solid("Fore" + tag, [loft([e_ + d * .22, e_ + d * .50, w_ - d * .10], [k * .92, k * 1.04, k * .80], 7, (0, .3, 1))], steel)
        b.solid("Fore" + tag, [loft([e_ + d * q, e_ + d * (q + .13)], [k * 1.10, k * 1.10], 7, (0, .3, 1)) for q in (.16, np.linalg.norm(w_ - e_) - .20)], gold)
        # pauldron: three plates over each other
        for i in range(3):
            c = np.array(((1.74 + .26 * i) * s, -.12, 5.18 - .38 * i))
            r = .98 - .10 * i
            b.solid("Arm" + tag, [hull([c + (s * x * r, y * r, z * r) for x, y, z in ((-.7, -.9, .30), (-.7, .9, .30), (.5, -.95, .05), (.5, .95, .05), (1.0, -.60, -.55), (1.0, .60, -.55), (.1, -.6, .62), (.1, .6, .62), (.45, -.9, -.45), (.45, .9, -.45), (-.5, 0, -.2))])], steel)
            b.solid("Arm" + tag, [hull([c + (s * x * r, y * r, z * r) for x, y, z in ((1.03, -.66, -.52), (1.03, .66, -.52), (1.10, -.66, -.70), (1.10, .66, -.70), (.40, -1.0, -.42), (.40, 1.0, -.42), (.44, -1.0, -.60), (.44, 1.0, -.60))])], gold)
        for q in (-.55, 0, .55):                            # nails in the cap
            n = np.array((s * .55, q * .9, .75))
            b.put("Arm" + tag, G.place(G.rivet(.075), np.array((1.74 * s, -.12, 5.18)) + (s * .30, q * .92, .33 - .10 * abs(q)), n), studs=False)
    # the hammer: a wooden mortar bound in steel, thick as the hare itself
    mid, ax = np.array((-3.34, -1.12, 1.86)), np.array((.34, -1, .16))
    ax /= np.linalg.norm(ax)
    seg = lambda *rows: loft([mid + ax * q * 1.42 for q, _ in rows], [r * 1.42 for _, r in rows], 10)                          # noqa: E731
    b.solid("ForeR", [loft([wr - (wr - el) * .05, wr * .4 + mid * .6], [.42, .46], 7, (0, 1, 0))], (92, 58, 70))
    b.solid("ForeR", [seg((-1.16, .76), (-.60, .84), (.60, .84), (1.16, .76))], lambda c, n: mix((150, 92, 78), (226, 164, 120), np.clip(.45 + .5 * n[:, 2], 0, 1)))
    b.solid("ForeR", [seg((e * .92 - .17, .90), (e * .92 - .10, .97), (e * .92 + .10, .97), (e * .92 + .17, .90)) for e in (-1, 1)] + [seg((-.16, .92), (.16, .92))], steel)
    b.solid("ForeR", [seg((e * 1.10 - .06, .86), (e * 1.10 + .10, .80)) for e in (-1, 1)], gold)
    b.solid("ForeRGlow", [seg((e * .40 - .045, .885), (e * .40 + .045, .885)) for e in (-1, 1)], LIGHT)
    b.solid("ForeRGlow", [_moon.crescent(mid + ax * e * 1.72, ax * e, .54, .21, .10, 240, 30 * e, 8) for e in (-1, 1)], LIGHT)

    turn_ = lambda q, a, r: mid + ax * q * 1.42 + (np.cross(ax, (0, 0, 1)) * math.cos(a) + np.cross(ax, np.cross(ax, (0, 0, 1))) * math.sin(a)) * r * 1.42      # noqa: E731
    for e in (-1, 1):
        for a in np.linspace(0, 2 * math.pi, 11)[:-1] + math.pi / 10:
            p = turn_(e * .92, a, .945)
            b.put("ForeR", G.place(G.rivet(.10), p, p - turn_(e * .92, 0, 0)), studs=False)

    # ---- head
    f = _head.Face(b, (0, -.62, 5.80), 1.50, LIGHT, 6, gape=16)
    brow = hull([(.06, -.70, .36), (.10, -.92, .30), (.50, -.60, .48), (.68, -.16, .62), (.60, -.38, .32), (.09, -.84, .18), (.30, -.14, .54)])
    cheek = hull([(.36, -.78, -.02), (.62, -.40, .06), (.70, -.02, -.10), (.56, -.36, -.36), (.32, -.5, -.16)])
    head = f.skull([hull([(.36, .44, .44), (.42, -.34, .50), (.54, .02, .16), (.52, -.44, .02), (.38, .4, -.30), (.38, -.5, -.22)], True),
                    hull([(.24, -.42, .36), (.14, -1.10, .14), (.20, -1.22, .02), (.26, -1.12, -.14), (.36, -.5, -.18)], True), *both(brow, cheek)], 440, fur, (96, 40, 84), .04)
    f.eyes(head, (.36, -.68, .14), (-.46, .87, -.16), [(-.30, -.10), (-.18, .12), (.32, .26), (.38, .02), (.06, -.19)], [(-.22, -.07), (-.13, .04), (.24, .16), (.27, .04), (.03, -.11)], NIGHT, SHADE)
    head.mark(F.stroke(f.at((.40, -.7, -.10)), (-.5, .86, .1), [(-.10, .06), (.10, -.18), (.16, -.40)], (.03, .10, .02), deep=.7), STEEL)
    b.put("Head", head)
    b.solid("Head", f.h(hull([(.10, -1.12, .16), (.13, -1.24, .06), (.05, -1.27, -.04), (.06, -1.05, .18)], True)), NIGHT)
    f.jaw([hull([(.34, -.18, -.20), (.32, -.28, -.42), (.18, -1.02, -.20), (.16, -1.06, -.32), (.12, -.92, -.44), (.36, -.5, -.22)], True)], 120, fur, (96, 40, 84))
    b.solid("HeadFace", f.h(*[hull([(x + e * .055, -1.20 + v, z) for e in (-1, 1) for v, z in ((0, -.06), (.10, -.06), (.02, -.36), (.07, -.36))]) for x in (-.068, .068)], *_head.row((.22, -1.02, -.12), (.32, -.66, -.16), 3, .05, .14)), (255, 252, 240))
    b.solid("JawFace", f.j(*_head.row((.13, -.98, -.22), (.27, -.62, -.22), 4, .045, -.13)), (255, 252, 240))
    # a brow plate of steel, its gold rim runs up between the ears
    b.solid("Head", f.h(hull([(.14, -.92, .40), (.10, -1.0, .30), (.44, -.52, .62), (.56, -.10, .68), (.34, .02, .72), (.06, -.60, .66), (.10, -.1, .78), (.3, -.1, .5), (.1, -.6, .4)], True)), steel)
    b.solid("Head", f.h(hull([(.05, -1.04, .30), (.05, -.96, .48), (.06, -.55, .78), (.05, -.05, .90), (.05, -.05, .74), (.05, -.6, .6)], True)), gold)
    # ears: two swords
    for s, tag in ((1, "L"), (-1, "R")):
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(f.at((.26 * s, .10, .52))))
        line = curve([(.24, .10, .44), (.36, .22, 1.10), (.62, .26, 1.95), (.98, .62, 2.85)] if s > 0 else [(.24, .10, .44), (.40, .30, 1.05), (.78, .62, 1.80), (1.05, 1.32, 2.50)], 7)
        wide = (.13, .20, .27, .30, .29, .24, .15, 0)
        blade = loft(line, [(w, w * .34) if w else 0 for w in wide], 4, (.25, 1, 0), 0)
        inner = loft(line[:7] + np.array((-.02, -.055, 0)), [(w * .62, w * .30) for w in wide[:6]] + [0], 4, (.25, 1, 0), 0)
        edge = loft(line[1:] + np.array((.045, .0, .03)), [(w * 1.06, w * .20) for w in wide[1:7]] + [0], 4, (.25, 1, 0), 0)
        b.solid("Ear" + tag, f.h(blade if s > 0 else flip(blade)), fur)
        b.solid("Ear" + tag, f.h(inner if s > 0 else flip(inner)), lambda c, n: ramp([(0, NIGHT), (.5, STEEL), (1, SKY)], (c[:, 2] - f.P[2] - .6) / 2.6))
        b.solid("Ear" + tag, f.h(edge if s > 0 else flip(edge)), gold)
        root = loft(line[:2] + np.array((0, 0, .02)), [.20, .24], 6, (0, 1, 0))
        b.solid("Ear" + tag, f.h(root if s > 0 else flip(root)), steel)
        b.spot("Ear" + tag, f.at(line[-1] * (s, 1, 1)), "Ear" + tag)
    # fur: cheeks swept back, a ruff over the collar, a short tail
    # a ring in the ear, a scarf that flies behind it
    p = f.at((.92, .42, 2.30))
    gold_, shine = G.split(G.place(G.earring(.34, G.GOLD, LIGHT, LIGHT), p, (0, -1, 0)), LIGHT)
    b.put("EarL", gold_, studs=False)
    b.part("EarLGlow", "EarL", "glow", glow=LIGHT)
    b.put("EarLGlow", shine, studs=False)
    b.part("Scarf", "Body", "part", "stream", (0, .40, 5.15))
    silk = [(0, NIGHT), (.45, STEEL), (1, SKY)]
    b.put("Scarf", G.ribbon([(.16, .40, 5.36), (.62, 1.30, 5.52), (.80, 2.10, 4.96), (1.40, 3.00, 5.30)], .30, silk), G.ribbon([(-.10, .40, 5.30), (.02, 1.20, 5.15), (.30, 1.90, 4.45), (.55, 2.60, 4.60)], .26, silk), studs=False)
    b.put("Scarf", G.place(G.jewel(.20, (60, 110, 240)), (.05, .66, 5.36), (0, 1, .1)), studs=False)
    b.put("Head", H.row(head, [f.at((.02, .46, .34)), f.at((.32, .44, .20))], (0, .35, -1), 2, 1.05, LOCK, "lock", 7, True, thick=.45)[0], studs=False)
    b.put("Head", H.row(head, [f.at((.56, -.34, .10)), f.at((.62, -.22, -.12)), f.at((.46, -.34, -.34))], (.55, 1, -.30), 3, .85, LOCK, "lock", 2, True, thick=.45)[0], studs=False)
    collar = lambda z, r, lo, hi: [(math.sin(a) * r, -.24 - math.cos(a) * r, z) for a in np.radians(np.linspace(lo, hi, 5))]      # noqa: E731
    b.put("Body", H.fur(body, [collar(5.12, 1.1, 60, 176), collar(5.42, .9, 48, 176)], lambda p, n: np.array((n[0] * .6, n[1] * .5, -1)), .95, 5, LOCK, "lock", 5, True, thick=.45), studs=False)
    b.part("Tail", "Body", "part", "wag", (0, .66, 2.95))
    hair, _, _ = H.tail([(0, .60, 2.95), (0, 1.15, 3.10), (0, 1.60, 3.55)], .44, LOCK, "brush")
    b.put("Tail", hair, studs=False)
    b.spot("Hammer", mid + ax * 1.3, "ForeR")
    b.spot("Mouth", f.at((0, -1.1, -.2)), "Head")
    return b
