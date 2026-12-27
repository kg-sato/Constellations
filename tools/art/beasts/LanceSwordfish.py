"""LanceSwordfish (Eternal): a knight of the deep at full charge. Out of the brow plate of its helmet grows a twisted lance longer than its body, and water and
light wind round it like the wake of a ship; below it the face is free: two burning eyes, a steel snout, teeth. The back fin stands like a war banner in blue
and white, two pairs of fins are drawn blades, and plate lies over plate from the shoulders to the tail.
MOVE: it draws back and lowers the lance (0 to 0.5 s), the banner folds flat, it thrusts forward in a straight line (0.5 to 0.8 s), stops dead with a tremble of
the lance (0.8 to 1.1 s), lifts the lance as a salute, the banner springs up again (1.1 to 1.9 s).
EFFECT: at the thrust one straight line of light (255, 226, 96), thin and very long, runs from Tip through the target and stands for 0.3 s; a cone of white and
blue blocks opens behind Guard; at the salute a four-pointed star flashes at Tip."""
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
from beast_facets import blob, both, curve, flip, gem, horn, hull, loft, mix, ramp, stroke, window  # noqa: E402

from beasts import _fins  # noqa: E402

BLUE, SKY, DEEP, NIGHT = (50, 108, 246), (124, 180, 255), (28, 52, 160), (20, 26, 84)
WHITE, SILVER, SLATE = (252, 254, 255), (206, 222, 250), (112, 132, 196)
GLOW, GILT, MAW, GUM = (255, 226, 96), (255, 200, 70), (96, 20, 66), (150, 40, 92)
STEEL = [(0, (84, 100, 170)), (.45, (200, 216, 246)), (1, (255, 255, 255))]
ROYAL = [(0, (20, 30, 104)), (.5, (44, 84, 214)), (1, (96, 150, 255))]
BLADE = [(0, NIGHT), (.35, DEEP), (.72, BLUE), (1, SKY)]
WATER = [(0, WHITE), (.3, (190, 230, 255)), (.7, SKY), (1, BLUE)]
hide = X.shade(BLUE, (36, 84, 216), DEEP)
steel = X.shade(WHITE, SILVER, SLATE)
gold = X.shade((255, 236, 150), GILT, (186, 116, 34))


def build():
    b = F.Beast("LanceSwordfish", "Eternal", 8.0, 10.0)
    b.part("Body", None, "part", "swim", (0, .3, 3.1))
    b.part("BodyGlow", "Body", "glow", glow=GLOW)
    line = [(0, -1.9, 3.12), (0, -1.1, 3.16), (0, -.2, 3.18), (0, .9, 3.14), (0, 1.9, 3.08), (0, 2.8, 3.02), (0, 3.4, 3.0)]
    r = [(.96, 1.10, 1.06), (1.24, 1.40, 1.36), (1.30, 1.50, 1.44), (1.12, 1.32, 1.24), (.76, .96, .88), (.42, .56, .52), (.24, .36, .36)]
    ys = [p[1] for p in line]
    half = lambda y: (np.interp(y, ys, [q[0] for q in r]), np.interp(y, ys, [q[1] for q in r]))                 # noqa: E731
    body = F.skin([loft(line, r, 10, square=.94), *both(blob((.86, -.7, 3.55), (.54, 1.05, .66)))], 300, .06, 2, True).paint(hide)
    for i, y in enumerate(np.arange(-1.7, 3.4, .52)):       # white belly with a torn border
        z = 2.68 + .06 * i
        body.mark([window((0, y, z), (-1, 0, 0), [(-.27, 0), (.27, 0), (.27, -3), (-.27, -3)]), window((0, y, z), (-1, 0, 0), [(-.27, -.02), (.27, -.02), (.12, .30 if i % 2 else .16)])], WHITE, **F.ROUND)
    b.put("Body", body)
    # ---- lames of steel that slide under each other from the saddle to the tail, each with a rim of gold and a keel on its back
    for y, w in ((1.62, .34), (2.14, .31), (2.62, .27), (3.02, .22)):
        o, k = np.array((0, y, 3.07 - .02 * (y - 1.6))), half(y)
        ring = lambda ds, ks: loft([o + (0, d, 0) for d in ds], [(k[0] * a, k[1] * a) for a in ks], 10)          # noqa: E731,B023
        b.solid("Body", [ring((-w, -w * .8, w * .55, w * .8), (.94, 1.16, 1.05, .88))], steel)
        b.solid("Body", [ring((-w * 1.2, -w * 1.1, -w * .8, -w * .7), (1.08, 1.24, 1.24, 1.08))], gold)
        b.put("Body", G.fin(o + (0, -.04, k[1] * .95), (0, .9, 1), (0, 1, 0), .62 * k[1] + .20, .22, STEEL, "blade", edge=G.GOLD), studs=False)
    b.solid("Body", F.scutes([(0, -1.9, 2.7), (0, -1.25, 2.35), (0, -.55, 2.2), (0, .15, 2.2), (0, .85, 2.3)], [.72, .84, .86, .76], [.62, .62, .56, .50], lambda i: (0, -.3 if i == 0 else 0, -1), .14), steel)
    cloth = G.cloth(body, [(0, -.62, 3.15), (0, 1.30, 3.12)], 108, ROYAL, G.GOLD, .22, .08, stripe=WHITE)
    b.put("Body", cloth, studs=False)
    for s in (1, -1):                                       # the star it fights for
        p, o = G.spot(body, (0, .36, 3.14), (0, 1, 0), 76 * s)
        for q, part, col, th in ((.80, "Body", WHITE, .12), (.46, "BodyGlow", GLOW, .19)):
            b.solid(part, [gem(p + o * .12, o, 4, q, q * .30, th)], col if part == "BodyGlow" else steel)
    solid, light = G.split(G.belt(body, (0, -1.02, 3.16), (0, 1, 0), .30, [(0, NIGHT), (1, (70, 84, 190))], G.GOLD, light=GLOW, jewels=(), buckle=180), GLOW)
    b.put("Body", solid, studs=False)
    b.put("BodyGlow", light, studs=False)

    # ---- the banner: a sail on seven poles, blue and white, with stars
    b.part("Sail", "Body", "part", "ruffle", (0, -.2, 4.4))
    b.part("SailGlow", "Sail", "glow", glow=GLOW)
    roots = [(0, y, 4.48 - .05 * i) for i, y in enumerate((-1.15, -.72, -.24, .26, .76, 1.22, 1.62))]
    tips = [(0, -1.25, 7.2), (0, -.15, 8.55), (0, 1.25, 8.95), (0, 2.65, 8.5), (0, 3.65, 7.6), (0, 4.2, 6.55), (0, 4.25, 5.55)]
    b.put("Sail", G.sail(roots, tips, .11, [(0, DEEP), (.5, BLUE), (1, SKY)], G.GOLD, .15, [(0, SLATE), (.4, SILVER), (1, WHITE)], 1.08), studs=False)
    for i in (1, 3, 5):                                     # stars woven into the blue fields
        m = (np.array(roots[i - 1]) + roots[i]) * .17 + (np.array(tips[i - 1]) + tips[i]) * .33
        for e in (1, -1):
            b.solid("SailGlow", [gem(m + (.07 * e, .05, 0), (e, 0, 0), 4, .42 - .04 * i, .11, .06)], GLOW)
    for i, long in ((1, 1.7), (3, 1.4)):                    # lappets that fly from the poles
        t = np.array(tips[i], float) + (0, .12, .12)
        b.put("Sail", G.ribbon([t, t + (.12, long * .4, .16), t + (-.12, long * .8, -.10), t + (.05, long * 1.25, .06)], .21, ROYAL if i == 1 else STEEL, (1, 0, .2), 40), studs=False)

    # ---- two pairs of blades: the great swords in front, each with a dagger over it, a second pair behind
    def blade(part, path, chords, long, s, rim=(.03, .20, 0), thick=.13):
        a, c = _fins.fin(path, chords, thick, (0, 0, 1), rim)
        q = F.bare([a]).paint(lambda p, n: ramp(BLADE, np.linalg.norm(p - np.array(path[0]), axis=1) / long))
        b.put(part, q if s > 0 else G.mirror(q), studs=False)
        b.solid(part + "Glow", [c if s > 0 else flip(c)], GLOW)
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else G.mirror
        b.part("Wing" + tag, "Body", "part", "flap", (1.08 * s, -.85, 2.70))
        b.part("Wing" + tag + "Glow", "Wing" + tag, "glow", glow=GLOW)
        blade("Wing" + tag, [(.92, -.82, 2.72), (2.20, -.55, 1.98), (3.55, .55, 1.62), (4.55, 2.35, 1.80)], [1.45, 1.55, 1.15, 0], 4.9, s)
        blade("Wing" + tag, [(1.02, -.45, 3.10), (2.05, .05, 3.15), (2.95, 1.05, 3.42), (3.45, 2.30, 3.95)], [.85, .90, .66, 0], 3.9, s, (.02, .15, .02))
        solid, light = G.split(G.place(G.pauldron(.86, G.GOLD, STEEL, 4, light=GLOW), (1.34, -.72, 3.12), (1, -.28, .30), (0, -.35, 1)), GLOW)
        b.put("Wing" + tag, m(solid), studs=False)
        b.put("Wing" + tag + "Glow", m(light), studs=False)
        b.part("Fin" + tag, "Body", "part", "flap", (.74 * s, 1.25, 2.55))
        b.part("Fin" + tag + "Glow", "Fin" + tag, "glow", glow=GLOW)
        blade("Fin" + tag, [(.62, 1.20, 2.60), (1.45, 1.60, 1.78), (2.35, 2.50, 1.38), (2.95, 3.75, 1.50)], [.95, 1.05, .74, 0], 3.7, s, (.02, .18, 0), .19)
        solid, light = G.split(G.place(G.jewel(.20, GLOW, G.GOLD, GLOW, 8), (.98, 1.18, 2.42), (1, -.15, -.25)), GLOW)
        b.put("Fin" + tag, m(solid), studs=False)
        b.put("Fin" + tag + "Glow", m(light), studs=False)
        b.spot("Wing" + tag, (4.5 * s, 2.3, 1.8), "Wing" + tag)
        b.spot("Fin" + tag, (2.9 * s, 3.7, 1.5), "Fin" + tag)

    # ---- tail: a crescent like a halberd
    b.part("Tail", "Body", "part", "swish", (0, 3.25, 3.0))
    b.part("TailGlow", "Tail", "glow", glow=GLOW)
    b.put("Tail", F.skin([blob((0, 3.28, 3.0), (.31, .36, .40)), loft([(0, 3.25, 3.0), (0, 3.80, 3.0), (0, 4.15, 3.0)], [(.25, .35), (.21, .44), (.12, .62)], 7)], 70, .05).paint(hide))
    for path, ch in (([(0, 3.75, 3.0), (0, 4.25, 4.15), (0, 5.05, 5.35), (0, 6.15, 6.10)], [1.0, 1.22, .84, 0]), ([(0, 3.75, 2.98), (0, 4.20, 1.95), (0, 4.90, .95), (0, 5.80, .35)], [1.0, 1.15, .76, 0])):
        a, c = _fins.fin(path, ch, .15, (1, 0, 0), (0, .24, 0))
        b.put("Tail", F.bare([a]).paint(lambda p, n: ramp(BLADE, np.linalg.norm(p - (0, 3.9, 3.0), axis=1) / 3.7)), studs=False)
        b.solid("TailGlow", [c], GLOW)
    for e in (1, -1):
        b.put("Tail", G.place(G.jewel(.26, (0, 0, 0), G.GOLD, WHITE), (.24 * e, 3.90, 3.0), (e, 0, 0)), studs=False)

    # ---- the head: a steel snout and two burning eyes under an open helmet
    H = E.Frame((0, -1.85, 3.12), 1.55, (4, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(H.at((0, .25, 0))))
    face = hull([(.66, .40, .66), (.74, .35, -.46), (.66, -.50, .46), (.70, -.50, -.14), (.42, -1.20, .24), (.46, -1.20, -.12), (.74, 0, .05), (.22, -1.52, .12), (.26, -1.50, -.12)], True)
    brow = hull([(.07, -1.06, .38), (.11, -1.24, .30), (.66, -1.00, .46), (1.04, -.26, .86), (.88, -.54, .36), (.11, -1.10, .20), (.38, -.45, .78), (.90, .15, .86)])
    head = F.skin(H(face, *both(brow)), 260, .045, 1, True).paint(hide)
    E.maw(head, H, (0, 0, -1), MAW, .5, -.2, .0)
    head.mark([window(H.at((0, -1.3, 0)), H.to((-1, 0, 0)), [(-3, -.10), (3, -.10), (3, -1), (-3, -1)])], WHITE, **F.ROUND)
    E.maw(head, H, (0, 0, -1), MAW, .5, -.2, .0)
    E.eyes(b, head, H, (.56, -.82, .15), (-.50, .86, -.04), NIGHT, GLOW, DEEP, 1.12, light=[(-.28, -.13), (-.20, -.02), (.28, .18), (.33, .04), (.02, -.14)])
    b.put("Head", head)
    b.part("HeadFace", "Head", "face")
    helm = hull([(.30, .66, 1.02), (.84, .60, .62), (.90, .0, .60), (.92, .1, .82), (.40, -.55, .86), (.32, 0, 1.06), (.66, -.50, .72)], True)
    ridge = hull([(.07, .74, 1.20), (.07, .0, 1.24), (.06, -.50, 1.02), (.18, .62, .96), (.18, -.40, .90)], True)
    guard = hull([(.05, -.95, .60), (.15, -1.16, .40), (.10, -1.58, .20), (.03, -1.72, .20), (.05, -1.32, .50), (.13, -1.54, .08)], True)
    bevor = hull([(.88, .58, .06), (1.00, .02, -.02), (.84, -.50, -.04), (.60, -.92, -.06), (.72, .52, -.58), (.80, -.06, -.46), (.56, -.72, -.24), (.92, .30, -.40)])
    b.solid("Head", H(helm, *both(bevor)), steel)
    b.solid("Head", H(ridge, guard), gold)
    b.solid("Head", H(*both(loft([(.86, .50, .60), (.96, .04, .70), (.70, -.52, .72), (.40, -.60, .82)], [.05, .07, .07, .05], 5), loft([(.92, .50, .04), (1.02, .0, .0), (.86, -.52, -.02), (.60, -.96, -.04)], [.05, .06, .06, .04], 5))), gold)
    for i in range(3):                                      # breathing slits
        b.solid("HeadFace", H(*both(hull([(.90 - .09 * i + d, -.16 - .22 * i + e, z) for d in (-.12, .05) for e in (-.035, .035) for z in (-.10, -.27)]))), NIGHT)
    for y, z in ((.30, .72), (-.22, .74), (.34, -.20)):
        v = G.place(G.rivet(.08), H.at((.90 if z > 0 else .94, y, z)), (1, 0, .4 if z > 0 else -.1))
        b.put("Head", v, G.mirror(v), studs=False)
    for way, q, z in (((.62, .85, .66), 1.6, .52), ((.80, .90, .15), 1.15, .22)):                              # wings of the helmet
        f = G.fin(H.at((.90, .30, z)), H.to(way), H.to((0, .3, -1)), q, .25 * q, STEEL, "blade", edge=G.GOLD)
        b.put("Head", f, G.mirror(f), studs=False)
    lip = [(0, -1.50, -.11), (.26, -1.44, -.12), (.46, -1.14, -.14), (.64, -.58, -.15), (.66, -.2, -.17)]
    fat = [.03] + [.052] * 9 + [.03]
    gum = lambda c: loft(np.vstack([c[::-1] * (-1, 1, 1), c[1:]]), fat, 5)                                      # noqa: E731
    b.solid("HeadFace", H(gum(curve(lip, 5))), GUM)
    b.solid("HeadFace", H(*X.teeth(lip, 7, (.27, .16), (.066, .05), 0, .06, -1)), WHITE)
    hinge = (0, .0, -.28)
    b.part("Jaw", "Head", "part", "snap", tuple(H.at(hinge)))
    J = H.open(hinge, 23)
    jaw = F.skin(J(hull([(.62, .1, -.26), (.58, .1, -.66), (.58, -.6, -.25), (.40, -1.18, -.22), (.18, -1.42, -.20), (.16, -1.40, -.40), (.40, -.9, -.56), (.30, -.4, -.74)], True)), 110, .045, 1, True).paint(steel)
    E.maw(jaw, H, E.tongue_way(23), MAW, .7, 9, 9)
    b.put("Jaw", jaw, studs=False)
    b.part("JawFace", "Jaw", "face")
    rim = [(0, -1.44, -.21), (.22, -1.38, -.21), (.40, -1.12, -.22), (.56, -.58, -.24), (.58, -.2, -.24)]
    b.solid("JawFace", J(gum(curve(rim, 5))), GUM)
    b.solid("JawFace", J(*X.teeth(rim, 7, (.26, .14), (.062, .05), 0, .06, 1)), WHITE)
    b.put("Jaw", G.fin(J((np.array([(0, -1.05, -.50)]), []))[0][0][0], H.to((0, -.35, -1)), (0, 1, 0), .85, .26, STEEL, "blade", edge=G.GOLD), studs=False)

    # ---- the lance: it stands on the brow plate, so the face below stays free
    a = H.at((0, -.48, .84))
    tip = a + (0, -5.9, .62)
    d = (tip - a) / np.linalg.norm(tip - a)
    x, y, _ = Y.axes(d)
    b.part("Lance", "Head", "part", "follow", tuple(a))
    b.put("Lance", Y.drill(a + d * .45, tip, .36, .05, 3.6, STEEL, [(0, SLATE), (1, SILVER)], 3, 22, .60), studs=False)
    b.solid("Lance", [loft([a + d * f for f in (-.25, .02, .22, .50, .72, .84)], [.30, .40, .66, .54, .44, .36], 10)], steel)
    b.solid("Lance", [M.hoop(a + d * .22, d, .66, .08, .08, 12, bevel=1), M.hoop(a + d * .74, d, .47, .06, .07, 10, bevel=1), M.hoop(a + d * 2.5, d, .29, .06, .08, 8, bevel=1)], gold)
    for k in range(5):                                      # a crown of leaves on the guard, open below
        o = x * math.sin(math.radians(-104 + 52 * k)) + y * math.cos(math.radians(-104 + 52 * k))
        b.put("Lance", G.fin(a + d * .20 + o * .62, o + d * .55, d, .62 - .10 * (k % 2), .22, G.GOLD, "scale", .4), studs=False)

    # ---- its wake: one band of water and one of light that wind round the lance, wide at the guard, narrow at the tip
    b.part("Wake", "Lance", "part", "float", tuple(a + d * 2.6))
    b.part("WakeGlow", "Wake", "glow", glow=GLOW)
    s = np.linspace(0, 1, 41)
    body_ = tuple((q, float(np.interp(q, (0, .10, .28, .62, 1), (.12, .82, 1, .66, .04))), 1.0) for q in np.linspace(0, 1, 22))
    for start, turns, far, wide, water in ((.4, 1.30, 5.2, .30, True), (.4 + math.pi, 1.30, 4.9, .13, False)):
        w = start + 2 * math.pi * turns * s
        o = np.cos(w)[:, None] * x + np.sin(w)[:, None] * y
        path = a + d * (.95 + (far - .95) * s)[:, None] + o * (.24 + .56 * (1 - s))[:, None]
        band = Hr.sweep(path, o, wide, wide * (.22 if water else .5), body_, WATER if water else [(0, GLOW), (1, GLOW)])
        if water:
            b.put("Wake", band, studs=False)
            for q in (5, 12, 19, 26):                       # drops that fly off its rim
                b.put("Wake", Y.pearl(path[q] + o[q] * .24 - d * .16, .10 - .012 * (q // 7), [(0, SKY), (1, WHITE)], 5), studs=False)
        else:
            b.put("WakeGlow", F.Skin(band.q, [np.array(GLOW, float)] * len(band.q)), studs=False)
    b.solid("WakeGlow", [gem(a + d * f + x * px + y * pz, (px, -1, .3), 4, q, q * .28, q * .3, t) for f, px, pz, q, t in ((2.2, .85, .55, .24, 0), (3.6, -.62, .50, .28, 12), (4.8, .48, -.36, .18, 0))], GLOW)

    b.part("Pennon", "Head", "part", "sway", (0, -.75, 4.75))
    for s, long, cols in ((1, 1.0, ROYAL), (-1, .84, STEEL)):        # the colours of its lady fly from the helmet, beside the banner
        p = np.array((.40 * s, -.85, 4.72))
        b.put("Pennon", G.ribbon([p, p + (.62 * s, 1.0 * long, .42), p + (.54 * s, 2.2 * long, .10), p + (1.05 * s, 3.4 * long, .42), p + (.92 * s, 4.6 * long, .05)], .30, cols, (0, 0, 1), 60), studs=False)
    b.spot("Tip", tip + d * .1, "Lance")
    b.spot("Guard", a + d * .3, "Lance")
    b.spot("Mouth", H.at((0, -1.45, -.35)), "Head")
    Y.lean(b, -21, (0, 0, 3))
    return _fins.by_length(b, 18.4)
