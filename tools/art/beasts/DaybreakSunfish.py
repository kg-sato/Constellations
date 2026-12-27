"""DaybreakSunfish (Eternal): the disc of daybreak. A sunfish as large as a gate that swims in the air: its face is a mask of gold in a wreath of straight rays, and
behind the mask its body runs through every colour of the morning, gold, rose, pale blue, until at its hem it is still night and the stars stand in it.

MOVE: 2.4 s. 0 to .55 it shows its broad side, quite still; .55 to .9 it swings its face to you, the two great blades (FinT, FinB) sculling against each other;
.9 the wreath (Rays) jumps open and the mouth with it; it hangs there and looks until 1.8; 2.4 rest.
EFFECT: at .9 dawn spreads from Face: a flat disc of light, gold (255, 224, 128) inside, rose, then pale blue at its rim, grows to three times its size and thins out;
the stars in its hem (Night) go out one after another and come back when it rests; the three small clouds (Clouds) turn rose as the light passes them."""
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
PALE, WHITE, BLUE, NIGHT, VIOLET = (190, 214, 250), (250, 250, 255), (104, 146, 255), (44, 36, 120), (84, 66, 200)
ROSE, PEACH = (255, 126, 150), (255, 190, 150)
GOLD, HONEY, BRONZE = D.GOLD, D.HONEY, D.BRONZE
LIGHT = (255, 224, 128)
C, FACE = A((0, .35, 5.4)), A((0, -2.55, 5.4))
MORNING = [(0, GOLD), (.20, HONEY), (.31, PEACH), (.40, ROSE), (.50, (232, 196, 236)), (.60, PALE), (.74, BLUE), (.88, VIOLET), (1, NIGHT)]
BLADE = [(0, VIOLET), (.30, BLUE), (.62, PALE), (1, WHITE)]
WING = ((0, -.62, .62, 1), (.12, -.92, .90, 1), (.40, -1.0, .96, .8), (.72, -.52, .92, .55), (.90, .05, .84, .35), (1, .72, .72, 0))


def dawn(c, n):
    return F.ramp(MORNING, np.linalg.norm(c - FACE, axis=1) / 5.9) * (1 + .10 * n[:, 2:])


def build():
    b = F.Beast("DaybreakSunfish", "Eternal", 8.0, 10.5)

    # ---- body: a disc as thick as a boulder in the middle, sharp at its hem
    b.part("Body", None, "part", "swim", tuple(C))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    body = F.skin([loft([C + (x, 0, 0) for x in (-1.42, -1.12, -.62, -.20, .20, .62, 1.12, 1.42)], [(1.1, 1.2), (1.95, 2.05), (2.62, 2.80), (2.95, 3.12), (2.95, 3.12), (2.62, 2.80), (1.95, 2.05), (1.1, 1.2)], 14),
                   loft([(0, -1.2, 5.4), (0, -2.0, 5.4), (0, -2.7, 5.35)], [(1.34, 1.70), (1.16, 1.44), (.84, 1.02)], 10)], 420, .07, 2, True).paint(dawn)
    for r, w, col in ((2.35, .17, GOLD), (3.10, .11, WHITE), (4.35, .13, HONEY)):      # rings of light that run away from the face
        body.mark(F.stroke(FACE, (-1, 0, 0), [(math.cos(t) * r, math.sin(t) * r) for t in np.radians(np.linspace(-66, 66, 9))], [.03, *[w] * 7, .03], deep=4), col)
    b.put("Body", body)
    gd = Z.Ground(body)
    lines, stars, _ = Z.sky(gd, (0, 2.4, 5.4), (-1, .0, 0), [(-.10, 1.65, 1.0), (.45, 1.05, .8), (.62, .35, 1.4), (.30, -.35, .8), (.60, -1.0, 1.1), (.0, -1.65, .8)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5)], 1.0, .06, .26)
    b.solid("BodyGlow", [*lines, *stars], LIGHT)
    b.spot("Night", (1.0, 2.6, 5.7), "Body")
    # three gills: curved plates of gold with light under them
    for i in range(3):
        for s in (1, -1):
            m = (lambda q: q) if s > 0 else flip
            pts = [gd.near((2.4, -1.05 + .42 * i + .22 * (1 - q * q), 5.4 + q * (1.05 - .12 * i))) for q in np.linspace(-1, 1, 5)]
            b.solid("Body", [m(loft([p + o * .07 for p, o in pts], [(.05, .05), (.10, .13), (.12, .16), (.10, .13), (.05, .05)], 5, (1, 0, 0)))], D.gold)
            b.solid("BodyGlow", [m(loft([p + o * .035 + (0, .17, 0) for p, o in pts], [(.03, .03), (.08, .04), (.09, .04), (.08, .04), (.03, .03)], 4, (1, 0, 0)))], LIGHT)
    # a ridge of golden plates over the brow and below the chin
    for sgn in (1, -1):
        for i, (a, l) in enumerate(((152, .62), (134, .95), (116, .70), (99, 1.05), (84, .66))):
            t = math.radians(a)
            d = A((0, math.cos(t), sgn * math.sin(t)))
            p = C + A((0, math.cos(t) * 2.86, sgn * math.sin(t) * 3.02))
            b.put("Body", G.fin(p - d * .15, d, A((0, 1.0, .01)), l * 1.1, l * .40, [(0, BRONZE), (.5, GOLD), (1, HONEY)], "leaf", .50), studs=False)
    b.put("Body", G.barnacles(body, [(1.1, .9, 3.2), (-1.2, .2, 7.7)], .20, [(0, (150, 130, 170)), (1, WHITE)], NIGHT), studs=False)
    sp, w = gd.near((-1.6, 1.5, 6.9))
    b.put("Body", G.spear(sp, (.75, -.25, -.55), 2.3, wrap=ROSE, metal=G.GOLD), studs=False)      # somebody once tried to hold the morning

    # ---- the two blades, taller than the body
    for tag, sgn in (("T", 1), ("B", -1)):
        n, o = "Fin" + tag, C + A((0, 1.15, 2.62 * sgn))
        b.part(n, "Body", "part", "sway", tuple(o))
        b.part(n + "Glow", n, "glow", glow=LIGHT)
        for y, l, wd, lean, th in ((.0, 5.0, 1.02, .30, .30), (1.02, 3.3, .66, .62, .34)):
            d, p = D.unit((0, lean, sgn)), o + A((0, y, -.20 * sgn))
            b.put(n, G.fin(p, d, (0, 1, 0), l, wd, BLADE, WING, th, edge=G.GOLD), studs=False)
            for q in (.30, .46, .60) if y == 0 else (.34, .52):   # bones of light in the blade
                g = p + d * l * q + A((0, .10 + .22 * q, 0))
                b.put(n + "Glow", G.fin(g - d * .1, d + A((0, .22, 0)), (0, 1, 0), l * .20, .085, LIGHT, "leaf", 3.6 if y == 0 else 2.8))
        g = o + D.unit((0, .30, sgn)) * .95
        b.solid(n, [hull([g + A((x * k, y, z * sgn)) for z, k in ((-.16, 1), (.16, 1)) for x, y in ((-.42, -.60), (.42, -.60), (.42, .72), (-.42, .72), (0, -1.12), (0, 1.10))])], D.gold)      # a clasp of gold round its root
        st, gl = G.split(H.join([G.place(G.jewel(.26, None, G.GOLD, LIGHT, 5), g + (.44 * s, 0, 0), (s, 0, 0)) for s in (1, -1)]), LIGHT)
        b.put(n, st, studs=False)
        b.put(n + "Glow", gl)
        b.spot("Blade" + tag, o + D.unit((0, .5, sgn)) * 5.0, n)

    # ---- side fins: fans of five short blades
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else H.mirror
        o = A((1.18, .25, 5.05))
        b.part("Fin" + tag, "Body", "part", "flap", tuple(o * (s, 1, 1)))
        for i in range(5):
            a = math.radians(38 - 30 * i)
            d = D.unit((.95, .55 + .10 * i, math.sin(a) * 1.1))
            b.put("Fin" + tag, m(G.fin(o + (0, .06 * i, .12 * (2 - i)), d, np.cross(d, (.3, -1, 0)) * -1, (1.7, 2.2, 2.4, 2.1, 1.6)[i], .36, BLADE, "leaf", .34, edge=G.GOLD)), studs=False)
        b.put("Fin" + tag, m(G.place(G.jewel(.38, ROSE, G.GOLD, None, 8), o + (.30, -.12, 0), (1, -.55, 0))), studs=False)

    # ---- the hem: seven leaves of night with a star in each
    b.part("Tail", "Body", "part", "swish", (0, 2.7, 5.4))
    b.part("TailGlow", "Tail", "glow", glow=LIGHT)
    for i in range(7):
        a = math.radians(-72 + 24 * i)
        d = A((0, math.cos(a), math.sin(a)))
        p, l = C + d * (2.72, 2.72, 2.92), (1.45, 1.75, 2.0, 2.25, 2.0, 1.75, 1.45)[i]
        o = A((.06 * (-1) ** i, 0, 0))
        b.put("Tail", D.slat(p - d * .25 + o, p + d * l + o, (0, -d[2], d[1]), (.58, .70), [(.34, BLUE), (.42, GOLD), (.78, VIOLET), (1, NIGHT)] if i % 2 == 0 else [(.34, ROSE), (.42, GOLD), (.78, BLUE), (1, VIOLET)], G.GOLD, .13, .11, "round"), studs=False)
        b.solid("TailGlow", [gem(p + d * l * .60 + o, (1, 0, 0), 4, .34, .11, .20)], LIGHT)

    # ---- the face: a mask of gold, heavy brows, a beak of ivory that stands open
    P, K = A((0, -2.55, 5.42)), 1.75
    h = _face.placed(P, K)
    at = lambda *q: h((A([q], float), []))[0][0][0]                                                                # noqa: E731
    b.part("Head", "Body", "part", "nod", tuple(P + (0, .8, 0)))
    b.part("HeadGlow", "Head", "glow", glow=LIGHT)
    mask = F.skin(h(hull([(.20, -.22, .92), (.62, .06, .70), (.82, .20, .10), (.66, .10, -.52), (.30, -.10, -.86), (.30, -.62, .40), (.46, -.52, .02), (.34, -.56, -.34)], True),
                    *both(hull([(.05, -.62, .50), (.12, -.86, .40), (.66, -.44, .62), (.92, .02, .74), (.74, -.22, .34), (.12, -.78, .22), (.36, -.24, .72)]),
                          hull([(.40, -.60, -.06), (.78, -.18, .02), (.80, .10, -.24), (.56, -.30, -.52), (.36, -.52, -.36)])),
                    hull([(.10, -.74, .42), (.15, -.92, .02), (.07, -.98, .0), (.18, -.70, -.12)], True)), 330, .045, 1, True).paint(D.tone(BRONZE, HONEY, .58, .52))
    look, eye = A((-.44, .90, .02)), at(.42, -.62, .16)
    _face.eyes(b, mask, eye, look, LIGHT, BRONZE, (40, 24, 84), 1.72, .95)
    for x, l in ((.60, .30), (.72, .22)):                   # lines of rose enamel on the cheeks
        mask.mark(F.stroke(at(x, -.35, -.22), look, [(-.05, l), (.0, 0), (-.10, -l)], (.03, .10, .03), deep=.6, size=K * .8), ROSE)
    b.put("Head", F.Skin([], []))
    b.solid("Head", h(*both(hull([(.02, -.84, -.06), (.30, -.60, -.10), (.34, -.40, -.06), (.05, -1.10, -.16), (.22, -.92, -.18), (.03, -1.16, -.42), (.09, -1.04, -.44), (.24, -.72, -.28)]))), D.tone((224, 190, 190), (255, 252, 240), .7, .4))
    b.solid("Head", h(hull([(.26, -.50, -.20), (.24, -.40, -.60), (.10, -.72, -.30), (.10, -.55, -.62)], True)), (150, 34, 84))
    hinge = A((0, -.30, -.40))
    b.part("Jaw", "Head", "part", "snap", tuple(at(*hinge)))
    open_ = lambda *q: h(*[F.move(s, rot=(16, 0, 0), about=hinge) for s in q])                                    # noqa: E731
    b.solid("Jaw", open_(*both(hull([(.02, -.86, -.44), (.24, -.66, -.42), (.36, -.32, -.40), (.03, -.90, -.64), (.24, -.66, -.70), (.36, -.26, -.66), (.05, -.98, -.36), (.12, -.92, -.38)]))), D.tone((224, 190, 190), (255, 252, 240), .7, .4))
    b.solid("Jaw", open_(*both(hull([(.05, -.82, -.62), (.30, -.52, -.62), (.42, -.18, -.52), (.10, -.72, -.90), (.32, -.36, -.92), (.40, -.10, -.80)]))), D.gold)
    s_, g_ = G.split(G.place(H.join([F.bare([gem((0, 0, 0), (0, -1, 0), 4, .62, .20, .16)]).paint(D.tone(ROSE, PEACH, .6, .5)), G.jewel(.20, None, G.GOLD, LIGHT, 5)]), at(0, -.50, .72), (0, -.86, .5), (0, .5, .86)), LIGHT)
    b.put("Head", s_, studs=False)
    b.put("HeadGlow", g_)
    b.spot("Face", at(0, -1.0, 0), "Head")
    b.spot("Mouth", at(0, -1.1, -.4), "Jaw")

    # ---- the wreath: two rows of straight rays that lie back over the body
    b.part("Rays", "Head", "part", "ruffle", tuple(P + (0, .55, 0)))
    b.put("Rays", D.rays(P + (0, .62, .02), (0, -1, 0), 1.22, 17, 2.05, [(0, (232, 92, 60)), (.35, (255, 158, 76)), (.7, GOLD), (1, HONEY)], .36, (1, .66), 360 / 34, 360, thick=.40, lean=-.52),
          D.rays(P + (0, .34, .02), (0, -1, 0), 1.10, 17, 1.00, [(0, (190, 50, 110)), (.5, ROSE), (1, (255, 214, 206))], .34, (1, .8), 0, 360, thick=.40, lean=-.34), studs=False)

    # ---- three small clouds that drift round it
    b.part("Clouds", "Body", "part", "orbit", (0, .4, 5.2))
    for i, (a, r, z, q) in enumerate(((.35, 3.9, 2.5, .90), (2.7, 3.9, 8.7, .74), (4.9, 3.6, 1.9, .62))):
        c = A((math.cos(a) * r, .4 + math.sin(a) * r, z))
        b.put("Clouds", F.skin(D.cloud(c, q, i + 3, 6, .52, (1.15, 1)), 90, .06, 1).paint(D.tone((255, 150, 170), WHITE, .55, .55)), studs=False)
    return b
