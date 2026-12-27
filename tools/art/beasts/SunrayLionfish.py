"""SunrayLionfish (Secret): the sun of the lagoon. Behind its striped face stands a disc of gold, and from it broad banded plumes sweep up and back like silk
pennants; the breast fins are two veils as wide as sails. It does not hunt: it opens its rays, and everything comes to the light.
MOVE: it folds all rays back and becomes small (0 to 0.6 s), waits with half-closed eyes (to 0.8 s), then all rays spring open at once, the disc turns half a
round, the jaw drops (0.8 to 1.1 s); the tips tremble (to 1.6 s) and it sinks back (to 2.2 s).
EFFECT: with the rays a second sun rises behind it: a flat gold disc (255, 206, 80) as tall as the creature with twelve blocky rays, coral at their ends, that
turns slowly and fades from the middle; from Ray1 to Ray5 a small star shoots outward; a warm shine lies on the ground below Sun."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _mech as M  # noqa: E402
import _s10_abyss as X  # noqa: E402
import _s15_sea as Y  # noqa: E402
import _s7_face as E  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, curve, gem, horn, hull, loft, ramp, stroke, window  # noqa: E402

CREAM, SNOW, SAND = (255, 247, 232), (255, 255, 252), (232, 196, 158)
RED, CORAL, WINE = (214, 44, 52), (255, 112, 96), (116, 16, 44)
GOLD, INK, GLOW = (255, 200, 72), (52, 10, 38), (255, 206, 80)
BAND = [(0, (150, 20, 46)), (.45, RED), (1, (255, 128, 92))]
PALE = [(0, (255, 220, 170)), (.4, CREAM), (1, SNOW)]
VEIL = [(0, WINE), (.28, RED), (.50, CORAL), (.74, (255, 190, 120)), (1, (255, 236, 190))]
skin_ = X.shade(SNOW, CREAM, SAND)
gold = X.shade((255, 242, 160), GOLD, (198, 116, 34))


def veil(b, part, root, rays, wide, look, web=.55, sag=.30, m=lambda q: q, glow=None, thick=.05, bands=7):
    """banded plumes with a skin between their lower halves, cut deep. rays = [[places], ...], wide = half their width (one, or one for each), look = the way
    their broad side looks, web = the share of a plume that carries skin"""
    cut = []
    for p in rays:
        c = curve(p, 12)
        cut.append(c[:int(round(12 * web)) + 1:2] if web < 1 else c[::3])
    far = max(np.linalg.norm(c[-1] - c[0]) for c in cut)
    for a, c in zip(cut, cut[1:]):
        s = F.bare([F.web(a, c, sag=sag, billow=.05, rows=3, thick=thick)[0]]).paint(lambda q, n: ramp(VEIL, np.linalg.norm(q - np.array(root, float), axis=1) / far))
        b.put(part, m(s), studs=False)
    for i, p in enumerate(rays):
        solid, lit = G.split(Y.plume(p, look, wide if np.isscalar(wide) else wide[i], BAND, PALE, bands, GLOW, rib=G.GOLD), GLOW)
        b.put(part, m(solid), studs=False)
        b.put(glow or part + "Glow", m(lit), studs=False)


def build():
    b = F.Beast("SunrayLionfish", "Secret", 8.4, 13.0)
    b.part("Body", None, "part", "swim", (0, .4, 4.2))
    b.part("BodyGlow", "Body", "glow", glow=GLOW)
    line = [(0, -1.1, 4.25), (0, -.5, 4.30), (0, .3, 4.28), (0, 1.1, 4.18), (0, 1.9, 4.08), (0, 2.6, 4.02), (0, 3.0, 4.02)]
    r = [(.98, 1.22, 1.20), (1.12, 1.42, 1.36), (1.08, 1.40, 1.34), (.86, 1.14, 1.06), (.56, .78, .74), (.32, .50, .48), (.22, .42, .40)]
    body = F.skin([loft(line, r, 10, square=.92), *both(blob((.70, -.2, 4.7), (.52, .9, .62)))], 180, .06, 2, True).paint(skin_)
    for i, y in enumerate((.86, 1.34, 1.74, 2.16, 2.50)):      # torn bands, broad and narrow in turns, a thread of gold before each
        q = (.21, .10)[i % 2] * (1 - .05 * i)
        z = 4.25
        for off, w, col in ((-q - .07, .035, GOLD), (0, q, RED)) if i % 2 == 0 else ((0, q, RED),):
            pts = [(off + .10, 1.6), (off - .05, .40), (off + .08, -.40), (off - .02, -1.6)]
            body.mark(stroke((0, y, z), (-1, 0, 0), pts, [w * 2 * k for k in (.7, 1.1, .8, .5)]), col, **F.ROUND)
    b.put("Body", body)

    # ---- the disc of the sun behind its head: a ring of light in a ring of gold, flames of gold and coral
    S = np.array((0, -.30, 4.95))
    look = Y.unit((0, -1, .10))
    b.part("Sun", "Body", "part", "follow", tuple(S))
    b.part("SunGlow", "Sun", "glow", glow=GLOW)
    b.solid("Sun", [M.hoop(S, look, 2.12, .20, .12, 20, bevel=.6)], gold)
    b.solid("SunGlow", [M.hoop(S - look * .02, look, 1.80, .11, .07, 20, bevel=1)], GLOW)
    b.put("Sun", Y.rays(S, look, 2.14, 1.05, 12, .40, [(0, (206, 120, 34)), (.5, GOLD), (1, (255, 240, 170))], start=0, sizes=(1, .58), shape="leaf", thick=.36), studs=False)

    # ---- the crown: five pennants of different length that stand out of the back behind the disc and bend far back
    b.part("Crown", "Body", "part", "ruffle", (0, .1, 5.3))
    b.part("CrownGlow", "Crown", "glow", glow=GLOW)
    rays = []
    for i, a in enumerate(np.radians((-70, -35, 0, 35, 70))):
        d = np.array((math.sin(a), 0, math.cos(a)))
        long = (4.4, 3.9, 5.2, 3.9, 4.4)[i]
        o = np.array((0, .05, 5.0)) + d * (.55, 0, .62)
        rays.append([o, o + d * long * .34 + (0, .05, 0), o + d * long * .66 + (0, .30, 0), o + d * long * .90 + (0, .85, -.05), o + d * long * 1.04 + (0, 1.55, -.20)])
        b.spot("Ray%d" % (i + 1), rays[-1][-1], "Crown")
    veil(b, "Crown", (0, .05, 5.0), rays, (.60, .54, .68, .54, .60), (0, -1, .25), .55, .24)

    # ---- the veils: breast fins like two hands with long fingers
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else G.mirror
        root = np.array((1.02, -.35, 3.95))
        b.part("Fin" + tag, "Body", "part", "flap", (root[0] * s, *root[1:]))
        b.part("Fin" + tag + "Glow", "Fin" + tag, "glow", glow=GLOW)
        b.put("Fin" + tag, m(F.skin([blob(root, (.36, .44, .52)), loft([root, root + (.50, .02, .0)], [(.40, .30), (.34, .20)], 7)], 60, .06).paint(skin_)))
        fan = []
        for i, a in enumerate(np.radians((36, 0, -36, -70))):
            d = np.array((math.cos(a), -.30, math.sin(a)))
            long = (3.7, 4.4, 3.6, 3.1)[i]
            o = root + (.40, .03 * i, .27 - .18 * i)
            fan.append([o, o + d * long * .36, o + d * long * .68 + (0, .28, -.03), o + d * long * .92 + (-.05, .85, -.08), o + d * long * 1.05 + (-.15, 1.55, -.18)])
        veil(b, "Fin" + tag, root, fan, (.52, .62, .52, .44), (.25, -1, .10), .60, .26, m)
        b.spot("Fin" + tag, fan[1][-1] * (s, 1, 1), "Fin" + tag)
        ring, lit = G.split(G.place(G.jewel(.26, GLOW, G.GOLD, GLOW, 8), root + (.40, -.36, .05), (.45, -1, .1)), GLOW)
        b.put("Fin" + tag, m(ring), studs=False)
        b.put("Fin" + tag + "Glow", m(lit), studs=False)
        low = [[(.45, .15 + .16 * i, 3.05), (.85 + .1 * i, .3 + .50 * i, 2.35), (1.10 + .06 * i, .7 + .80 * i, 1.55 + .16 * i)] for i in (0, 1.6)]       # belly fins
        veil(b, "Body", (.45, .4, 3.0), low, .30, (1, -.35, .3), .60, .30, m, "BodyGlow", bands=5)

    # ---- tail: a round veil
    b.part("Tail", "Body", "part", "swish", (0, 2.75, 4.02))
    b.part("TailGlow", "Tail", "glow", glow=GLOW)
    t = F.skin([blob((0, 2.80, 4.02), (.28, .32, .45)), loft([(0, 2.75, 4.02), (0, 3.25, 4.04), (0, 3.5, 4.05)], [(.24, .43), (.16, .46), (.10, .52)], 7)], 80, .05).paint(skin_)
    t.mark([window((0, 3.12, 4.0), (-1, 0, 0), [(-.10, 1), (.10, 1), (.10, -1), (-.10, -1)])], RED, **F.ROUND)
    b.put("Tail", t)
    fan = []
    for i, a in enumerate(np.radians((62, 22, -22, -62))):
        d = np.array((0, math.cos(a), math.sin(a)))
        o = np.array((0, 3.32, 4.05)) + d * .12
        long = (2.75, 2.3, 2.6, 2.4)[i]
        fan.append([o, o + d * long * .4 + (.05, 0, 0), o + d * long * .75 + (.16, 0, 0), o + d * long + (.42, .2, -.12)])
    veil(b, "Tail", (0, 3.3, 4.05), fan, (.44, .40, .42, .40), (1, -.2, 0), .62, .24, bands=5)
    b.spot("TailTip", (0, 5.9, 4.1), "Tail")

    # ---- the face
    H = E.Frame((0, -1.10, 4.20), 1.46, (4, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(H.at((0, .3, 0))))
    skull = hull([(.52, .55, .92), (.72, .50, .10), (.60, .50, -.55), (.40, -.45, .74), (.74, -.15, .36), (.66, -.70, .16), (.64, -.62, -.14), (.66, -.1, -.34)], True)
    snout = hull([(.30, -.45, .62), (.52, -.72, .22), (.24, -1.18, .34), (.44, -1.22, .10), (.46, -1.18, -.12), (.62, -.7, -.12), (.16, -1.34, .22), (.20, -1.36, -.06)], True)
    brow = hull([(.10, -.98, .42), (.16, -1.12, .36), (.62, -.86, .50), (.98, -.18, .86), (.80, -.46, .36), (.14, -1.04, .26), (.38, -.35, .84)])
    cheek = hull([(.58, -.72, .0), (.88, -.28, .10), (.96, .20, -.06), (.82, .15, -.46), (.60, -.55, -.24)])
    head = F.skin(H(skull, snout, *both(brow, cheek)), 230, .045, 1, True).paint(skin_)
    E.maw(head, H, (0, 0, -1), WINE, .55, -.3, .05)
    eye = (.56, -.86, .24)
    side = H.to((-.86, .50, 0))
    for a, long, w in ((146, .9, .19), (100, .95, .16), (48, .8, .17), (-20, .75, .17), (-78, .66, .15)):       # stripes that run away from the eye like rays
        q = math.radians(a)
        u = np.array((math.cos(q), math.sin(q)))
        head.mark(stroke(H.at(eye), side, [u * .30 * H.k, u * long * .55 * H.k + np.array((-u[1], u[0])) * .05, u * long * H.k], (w * .7 * H.k, w * 1.15 * H.k, .03), deep=1.3), RED, least=.05)
    head.mark([window(H.at((0, -1.2, .30)), H.to((0, .6, -1)), [(-.12, .5), (.12, .5), (.06, -.4), (-.06, -.4)], up=(0, 0, 1), deep=.5, size=1.4)], RED, False)
    E.eyes(b, head, H, eye, (-.56, .82, -.10), INK, GLOW, RED, 1.10)
    b.put("Head", head)
    b.part("HeadFace", "Head", "face")
    b.solid("HeadFace", H(*both(hull([(.08, -1.32, .24), (.19, -1.27, .25), (.10, -1.36, .13), (.20, -1.31, .14), (.14, -1.22, .2)]))), INK)
    lip = [(0, -1.36, -.10), (.24, -1.33, -.11), (.47, -1.12, -.13), (.62, -.68, -.15), (.70, -.25, -.18)]
    g = curve(lip, 8)
    fat = [.03] + [.075] * 15 + [.03]
    b.solid("HeadFace", H(loft(np.vstack([g[::-1] * (-1, 1, 1), g[1:]]), fat, 5)), CORAL)
    b.solid("HeadFace", H(*X.teeth(lip, 8, (.26, .20), (.062, .055), .0, .08, -1), *both(horn([(.33, -1.24, -.12), (.38, -1.30, -.36), (.34, -1.22, -.60)], .085, 5, 3, up=(0, 1, 0), full=.45))), SNOW)
    hinge = (0, -.12, -.24)
    b.part("Jaw", "Head", "part", "snap", tuple(H.at(hinge)))
    J = H.open(hinge, 27)
    jaw = F.skin(J(hull([(.66, -.12, -.22), (.62, -.15, -.62), (.64, -.65, -.24), (.46, -1.14, -.24), (.20, -1.38, -.22), (.18, -1.36, -.44), (.42, -1.0, -.58), (.34, -.5, -.82)], True)), 170, .045, 1, True).paint(skin_)
    for x in (.18, .46):
        jaw.mark(stroke(H.at((0, 0, 0)), H.to((0, 0, 1)), [(x * 1.4, .6), (x * 1.55, 1.3), (x * 1.0, 2.4)], (.06, .15, .05)), RED, facing=H.to((0, -.35, -1)), least=.2)
    E.maw(jaw, H, E.tongue_way(27), WINE, .75, 9, 9)
    b.put("Jaw", jaw)
    b.part("JawFace", "Jaw", "face")
    rim = [(0, -1.40, -.23), (.22, -1.36, -.23), (.44, -1.12, -.23), (.60, -.65, -.23), (.64, -.25, -.22)]
    g = curve(rim, 8)
    b.solid("JawFace", J(loft(np.vstack([g[::-1] * (-1, 1, 1), g[1:]]), fat, 5)), CORAL)
    b.solid("JawFace", J(*X.teeth(rim, 8, (.26, .16), (.06, .05), .0, .08, 1), *both(horn([(.24, -1.33, -.24), (.29, -1.38, .02), (.25, -1.32, .24)], .075, 5, 3, up=(0, 1, 0), full=.45))), SNOW)
    b.solid("JawFace", J(loft([(0, -.2, -.22), (0, -.7, -.15), (0, -1.05, -.16), (0, -1.2, -.21)], [(.36, .07), (.36, .10), (.26, .08), (.10, .03)], 7)), CORAL)
    b.part("JawGlow", "Jaw", "glow", glow=GLOW)
    b.solid("JawGlow", J(gem((0, -.32, .10), (0, -1, .3), 6, .30, .15, .10)), GLOW)
    # short plumes over the eyes, blades behind the jaw, barbels at the chin, the mask of a sun priest
    for path, q in ((((.62, -.40, .62), (.96, -.46, 1.10), (1.22, -.20, 1.62), (1.56, .40, 1.92)), .20),):
        solid, lit = G.split(Y.plume([H.at(v) for v in path], (.45, -1, .2), q * H.k, BAND, PALE, 5, GLOW, .5), GLOW)
        b.put("Head", solid, G.mirror(solid), studs=False)
        b.put("HeadGlow", lit, G.mirror(lit), studs=False)
        for f, k in ((.35, 1.0), (.62, .72)):
            c = curve([H.at(v) for v in path], 12)
            fin = G.fin(c[int(f * 12)], H.to((1, .3, .25)), H.to((0, .3, -1)), .62 * k, .16 * k, VEIL, "leaf", .3)
            b.put("Head", fin, G.mirror(fin), studs=False)
    for y, z, q in ((.12, .30, .8), (.26, .02, 1.0), (.22, -.30, .78)):
        fin = G.fin(H.at((.86, y, z)), H.to((.85, .70, .12 + z * .4)), H.to((0, .2, -1)), 1.05 * q, .28 * q, [(0, WINE), (.4, RED), (.75, CORAL), (1, CREAM)], "blade", edge=G.GOLD)
        b.put("Head", fin, G.mirror(fin), studs=False)
    mask, lit = G.split(G.place(G.brow(.52 * H.k, G.GOLD, [(0, WINE), (1, RED)], light=GLOW), H.at((0, -.90, .60)), H.to((0, -.75, .66)), H.to((0, .66, .75))), GLOW)
    b.put("Head", mask, studs=False)
    b.put("HeadGlow", lit, studs=False)
    for s, tag in ((1, "L"), (-1, "R")):
        o = J((np.array([(.26 * s, -1.16, -.52)]), []))[0][0][0]
        b.part("Beard" + tag, "Jaw", "part", "wave", tuple(o))
        b.put("Beard" + tag, Y.plume([o + (0, 0, .1), o + (.10 * s, -.25, -.45), o + (.30 * s, -.05, -.95), o + (.26 * s, .45, -1.35)], (.2 * s, -1, -.2), .20, BAND, PALE, 4, None, .3), studs=False)
    # a chain of suns across its chest
    collar = G.strap(F.bare([loft([(0, -.2, 4.28), (0, .8, 4.2)], [(1.18, 1.46), (1.02, 1.30)], 12)]), (0, .22, 4.25), (0, 1, .10), .30, [(0, WINE), (1, RED)], G.GOLD, .09, 14)
    b.put("Body", collar, studs=False)
    for a in (180, 146, 112, 78):
        p, o = G.spot(F.bare([loft([(0, -.2, 4.28), (0, .8, 4.2)], [(1.24, 1.52), (1.08, 1.36)], 12)]), (0, .22, 4.25), (0, 1, .10), a)
        solid, lit = G.split(G.place(G.jewel(.17 if a < 180 else .28, GLOW, G.GOLD, GLOW), p + o * .05, o, (0, 1, 0)), GLOW)
        b.put("Body", solid, *([G.mirror(solid)] if a < 180 else []), studs=False)
        b.put("BodyGlow", lit, *([G.mirror(lit)] if a < 180 else []), studs=False)

    b.part("Motes", "Body", "part", "orbit", (0, .3, 4.3))                  # small suns that circle it
    b.part("MotesGlow", "Motes", "glow", glow=GLOW)
    for i in range(6):
        a = 2 * math.pi * i / 6 + .5
        d = np.array((math.sin(a), -math.cos(a), 0))
        p = np.array((0, .3, 4.3)) + d * 3.3 + (0, 0, .7 * math.sin(2 * a + .6))
        if i % 2:
            b.solid("MotesGlow", [gem(p, d, 4, .30, .09, .09)], GLOW)
        else:
            b.solid("MotesGlow", [gem(p, d, 8, .20, .13, .12)], GLOW)
            b.solid("Motes", [M.hoop(p, d, .32, .045, .05, 10, bevel=1)], gold)
    b.spot("Sun", S, "Sun")
    b.spot("Mouth", H.at((0, -1.2, -.4)), "Head")
    return b
