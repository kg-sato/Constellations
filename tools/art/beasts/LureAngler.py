"""LureAngler (Sacred): the angler of the abyss. Almost all of it is a mouth: an underjaw like a drawbridge with needles as long as swords, tiny burning eyes
under a helmet of bone, torn fins like sails of a wreck. In front of it hangs a star in a golden cage, and from its lip the anchor of a ship it swallowed.
MOVE: it hangs still and the star goes dark (0 to 0.5 s), for a moment only the eyes burn (0.5 to 0.8 s), then the star flares up, the jaw drops wide open and
the body shoots forward (0.8 to 1.1 s), the jaw snaps shut (1.1 to 1.25 s), it shakes its prey twice (1.25 to 1.8 s) and glides back (1.8 to 2.2 s).
EFFECT: with the star every light on it goes out (Lure, Heart); at the flare one flat yellow star (255, 226, 110) shines at Lure and throws long rays, small stars are
sucked from there into Mouth; at the bite a short ring of plum and yellow blocks bursts from Mouth; dust of light trails from TailTip."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mech as M  # noqa: E402
import _s10_abyss as X  # noqa: E402
import _s7_face as E  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, curve, flip, gem, hull, loft, ramp, stroke, window  # noqa: E402

ORANGE, SUN, RUST = (232, 104, 40), (255, 160, 66), (150, 46, 40)
PLUM, LILAC, NIGHT = (70, 38, 74), (122, 78, 128), (36, 18, 42)
GOLD, BRASS, BONE, MAW, GUM = (255, 190, 62), (190, 116, 34), (255, 244, 214), (74, 14, 40), (196, 52, 76)
GLOW = (255, 226, 110)
FIN = [(0, NIGHT), (.30, PLUM), (.58, (176, 62, 52)), (.84, ORANGE), (1, (255, 206, 96))]

hide = X.shade(SUN, ORANGE, RUST)
bone = X.shade(LILAC, PLUM, NIGHT)
gold = X.shade((255, 224, 130), GOLD, BRASS)


def sail(b, part, bones, sag, rear=(0, 1, 0), thick=.10, side=(1, 0, 0), m=lambda q: q, cut=True):
    """a torn fin: ringed rays of bone with skin between them, drawn in deep and frayed at its edge"""
    root = np.mean([q[0] for q in bones], 0)
    far = max(np.linalg.norm(np.array(q[-1]) - root) for q in bones)
    for a, c in zip(bones, bones[1:]):
        b.put(part, F.bare([m(F.web(a, c, sag=sag, billow=.05, rows=5, thick=.09)[0])]).paint(lambda p, n: ramp(FIN, np.linalg.norm(p - m((root[None], []))[0][0], axis=1) / far * 1.12)), studs=False)
    for i, q in enumerate(bones):
        q = np.array(q, float)
        end = q[-1] + X.unit(q[-1] - q[-2]) * far * .16
        b.solid(part, [m(X.ringed([*q, end], thick * (1.25 if i == 0 else 1), 4, 5, 8, side, cut=.14))], X.tone([m((np.array([p]), []))[0][0] for p in [*q, end]], [(0, NIGHT), (.6, LILAC), (1, BONE)]))


def build():
    b = F.Beast("LureAngler", "Sacred", 8.0, 9.6)

    # ---- body: a bag of muscle behind the mouth
    b.part("Body", None, "part", "swim", (0, .8, 3.2))
    b.part("BodyGlow", "Body", "glow", glow=GLOW)
    line = [(0, -.70, 3.25), (0, .1, 3.35), (0, 1.0, 3.30), (.04, 1.9, 3.15), (.16, 2.8, 3.02), (.36, 3.5, 2.98)]
    body = F.skin([loft(line, [(1.46, 1.50, 1.62), (1.66, 1.62, 1.86), (1.50, 1.40, 1.66), (1.08, 1.04, 1.20), (.62, .70, .70), (.40, .50, .46)], 9, square=.9),
                   *both(blob((1.02, .35, 3.95), (.62, 1.0, .72), (10, 0, 0)), blob((.80, .5, 2.05), (.62, 1.0, .56)))], 430, .055, 2, True).paint(hide)
    look = (-1, 0, 0)
    for i, y in enumerate((.35, 1.05, 1.72, 2.32, 2.86)):               # plum bands that break off like claw marks
        q = 1 - .13 * i
        body.mark([window((0, y, 4.05 - .16 * i), look, [(-.24 * q, 1.4), (.24 * q, 1.4), (.02, -1.05 * q)])], PLUM, **F.ROUND)
    gills = [stroke((0, -.02 + .32 * i, 2.75), look, [(.16, .62 - .06 * i), (-.05, .06), (.08, -.52 + .05 * i)], (.03, .16, .03)) for i in range(3)]
    b.put("BodyGlow", *[body.inlay(g, GLOW, .025) for g in gills])
    lamps = [((0, y, z), q) for y, z, q in ((1.02, 2.62, .15), (1.52, 2.70, .13), (2.00, 2.78, .11), (2.44, 2.84, .09), (2.84, 2.88, .08))]
    for c, q in lamps:                                                  # a row of lamps along its side, as deep-sea fish have
        o = [(q * np.cos(a), q * 1.25 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 7)[:-1]]
        body.mark([window(c, look, np.array(o) * 1.55)], NIGHT)
        b.put("BodyGlow", body.inlay([window(c, look, o)], GLOW, .04))
    b.put("Body", body)
    # the ridge: bone blades large, middle, small out of a bed of scales
    b.solid("Body", X.blades(body, [[(x, y + .12 * x, 4.9) for y in np.arange(-.1, 2.5, .52)] for x in (.34,)] + [[(.80, y, 4.6) for y in np.arange(.1, 2.0, .60)]], (.0, 1, .12), (.72, .60), thick=.18, rise=.14), bone)
    for y, z, q in ((-.25, 4.75, 1.0), (.38, 4.82, .62), (.92, 4.60, .82), (1.45, 4.32, .48), (1.92, 4.05, .62), (2.40, 3.78, .38)):
        p = np.array((0.02, y, z))
        path = [p - (0, 0, .25), p + (0, .30 * q, .62 * q), p + (0, .95 * q, 1.30 * q)]
        b.solid("Body", [X.ringed(path, .24 * q + .04, 3, 6, 7, (1, 0, 0), flat=1.7, cut=.16)], X.tone(path, [(0, NIGHT), (.45, LILAC), (1, BONE)]))

    # ---- fins like torn sails
    sail(b, "Body", [[(0, 1.25, 4.35), (0, 1.75, 5.15), (0, 2.45, 5.95)], [(.02, 1.65, 4.10), (.05, 2.35, 4.75), (.08, 3.25, 5.35)], [(.06, 2.05, 3.85), (.12, 2.85, 4.30), (.20, 3.75, 4.60)]], .34)
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else flip
        b.part("Fin" + tag, "Body", "part", "flap", (1.30 * s, .55, 2.75))
        root = np.array((1.28, .55, 2.75))
        b.put("Fin" + tag, F.skin([m(blob(root, (.34, .42, .36))), m(loft([root, root + (.36, .14, -.05)], [.36, .30], 7))], 60, .06).paint(hide))
        sail(b, "Fin" + tag, [[root + (.1, -.10, .05), root + (1.15, -.15, .55), root + (2.25, .35, .95)], [root + (.15, .05, 0), root + (1.25, .45, .15), root + (2.25, 1.20, .20)],
                              [root + (.15, .18, -.05), root + (1.05, .85, -.30), root + (1.75, 1.75, -.60)], [root + (.05, .28, -.10), root + (.62, .98, -.65), root + (.95, 1.75, -1.15)]], .30, thick=.11, side=(0, 0, 1), m=m)
        sail(b, "Body", [[(.55, .95, 1.75), (.90, 1.45, 1.05), (1.15, 2.15, .55)], [(.50, 1.25, 1.85), (.72, 1.95, 1.35), (.85, 2.75, 1.05)]], .32, thick=.09, side=(0, 0, 1), m=m)

    # ---- tail
    b.part("Tail", "Body", "part", "swish", (.33, 3.4, 2.98))
    b.part("TailGlow", "Tail", "glow", glow=GLOW)
    o = np.array((.36, 3.45, 2.98))
    b.put("Tail", F.skin([blob(o, (.40, .40, .46)), loft([o, o + (.14, .45, .02), o + (.26, .80, .04)], [(.38, .46), (.26, .42), (.16, .46)], 7)], 80, .05).paint(hide))
    tips = ((.75, 1.95, 2.10), (.95, 2.45, 1.20), (1.02, 2.55, .15), (.95, 2.30, -.90), (.72, 1.75, -1.75))
    bones = [[o + (.20, .62, .30 - .15 * i), o + (x * .55, .3 + y * .52, z * .55), o + (x, y, z)] for i, (x, y, z) in enumerate(tips)]
    sail(b, "Tail", bones, .30, thick=.12)
    b.solid("TailGlow", [gem(q[-1] + X.unit(q[-1] - q[1]) * .10, (1, -.3, 0), 4, .20, .07, .07) for q in bones[1:4]], GLOW)

    # ---- head: a helmet of bone over a gate
    H = E.Frame((0, -.55, 3.42), 1.32, (-9, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(H.at((0, .3, 0))))
    skull = hull([(1.12, .85, .80), (1.26, .5, -.10), (.72, .8, 1.32), (.52, -.45, 1.40), (1.12, -.35, .80), (1.24, -.5, .02), (.52, -1.25, .80), (.98, -1.05, .42), (.96, -1.10, -.02), (.40, -1.62, .36), (.46, -1.60, .02)], True)
    brow = hull([(.24, -1.35, .80), (.52, -1.48, .62), (1.18, -.85, .84), (1.46, -.10, 1.06), (1.22, -.50, .58), (.50, -1.36, .48), (.50, -.25, 1.42), (1.02, .05, 1.22)])
    cheek = hull([(1.02, -.85, .02), (1.30, -.40, .20), (1.44, .25, .08), (1.30, .45, -.42), (1.18, -.10, -.42), (1.0, -.70, -.16)])
    snout = hull([(.10, -1.45, .66), (.30, -1.50, .58), (.14, -1.78, .40), (.38, -1.72, .32), (.16, -1.84, .12), (.44, -1.74, .04), (.12, -1.70, .02)])
    head = F.skin(H(skull, *both(brow, cheek, snout)), 470, .05, 1, True).paint(hide)
    E.maw(head, H, (0, 0, -1), MAW, .55, .2, .12)
    E.eyes(b, head, H, (.80, -1.10, .46), (-.60, .78, -.20), NIGHT, GLOW, PLUM, .86, deep=.7)
    b.put("Head", head)
    b.part("HeadFace", "Head", "face")
    # plates of bone over the brow, rivets of old barnacles, a nose ridge
    b.solid("Head", H(*both(M.plate((.82, -.62, 1.16), (.42, -.45, .78), (0, .4, 1), [(-.42, .34), (.36, .40), (.52, .02), (.20, -.38), (-.36, -.34)], .16, .74, .10),
                            M.plate((1.20, .22, .74), (.90, -.12, .42), (0, 0, 1), [(-.40, .34), (.34, .44), (.44, -.12), (-.10, -.44), (-.46, -.18)], .14, .74, .12)),
                      hull([(x * s, y, z) for s in (-1, 1) for x, y, z in ((.13, -1.70, .46), (.20, -.95, 1.12), (.24, .1, 1.42), (.06, -1.62, .74), (.07, -.85, 1.42), (.08, .2, 1.66), (.05, -1.80, .50))])), bone)
    b.solid("Head", H(*both(*[X.ringed([(x, y, z), (x + .28 * q, y + .22 * q, z + .42 * q), (x + .34 * q, y + .74 * q, z + .72 * q)], .15 * q, 3, 5, 7, (1, 0, 0)) for x, y, z, q in ((.98, -.05, 1.08, 1.25), (1.34, .10, .58, .95), (1.38, .28, .06, .72))])),
            lambda p, n: ramp([(0, NIGHT), (.5, LILAC), (1, BONE)], (p[:, 1] + .9) / 1.6))
    lip = [(0, -1.74, -.02), (.42, -1.64, -.02), (.90, -1.18, -.02), (1.14, -.55, -.03), (1.20, .05, -.06)]
    g = curve(lip, 8)
    b.solid("HeadFace", H(loft(np.vstack([g[::-1] * (-1, 1, 1), g[1:]]), [.115] * 17, 5)), GUM)
    b.solid("HeadFace", H(*X.teeth(lip, 6, (.74, .34), (.115, .085), .0, .10, -1), *X.teeth(np.array(lip) * (.82, .88, 1), 5, (.40, .24), (.085, .07), 0, -.25, -1)), BONE)
    b.solid("HeadGlow", H(*both(*[gem((x, y, z), (.9, -.3, .1), 4, q, q * .3, .06, r) for x, y, z, q, r in ((1.26, -.42, .30, .15, 0), (1.34, -.10, .24, .11, 15))])), GLOW)

    # ---- the drawbridge
    hinge = (0, .30, -.22)
    b.part("Jaw", "Head", "part", "snap", tuple(H.at(hinge)))
    J = H.open(hinge, 31)
    jaw = F.skin(J(hull([(1.28, .42, -.16), (1.18, .40, -.80), (1.34, -.55, -.20), (1.05, -.55, -1.02), (.98, -1.62, -.20), (.70, -1.50, -.98), (.46, -2.18, -.16), (.34, -2.12, -.62), (.42, -1.20, -1.22)], True),
                     *both(hull([(1.20, .1, -.24), (1.46, -.30, -.30), (1.40, -.95, -.32), (1.10, -1.0, -.70), (1.22, -.10, -.78)])), hull([(.30, -2.02, -.30), (.16, -2.34, -.40), (.12, -2.18, -.86), (.30, -1.80, -1.0)], True)), 260, .05, 1, True).paint(hide)
    E.maw(jaw, H, E.tongue_way(31), MAW, .78, 9, 9)
    for i, x in enumerate((.30, .72, 1.06)):                            # folds of its throat sack
        jaw.mark(stroke(H.at((0, 0, 0)), H.to((0, 0, 1)), [(x * 1.32, .4), (x * 1.42, 1.2), (x * 1.0, 2.6)], (.05, .14, .04)), RUST, facing=H.to((0, 0, -1)), least=.25)
    b.put("Jaw", jaw)
    b.part("JawFace", "Jaw", "face")
    rim = [(0, -2.24, -.17), (.44, -2.08, -.17), (.96, -1.56, -.18), (1.28, -.62, -.18), (1.24, .05, -.18)]
    g = curve(rim, 8)
    b.solid("JawFace", J(loft(np.vstack([g[::-1] * (-1, 1, 1), g[1:]]), [.125] * 17, 5)), GUM)
    b.solid("JawFace", J(*X.teeth(rim, 7, (1.10, .40), (.135, .09), .0, .12, 1, bend=.14), *X.teeth(np.array(rim) * (.80, .88, 1), 5, (.52, .28), (.09, .07), 0, -.28, 1)), BONE)
    b.solid("JawFace", J(loft([(0, .1, -.16), (0, -.6, -.06), (0, -1.15, -.04), (0, -1.55, .10)], [(.46, .10), (.50, .16), (.38, .13), (.14, .05)], 7)), (232, 84, 96))
    b.part("JawGlow", "Jaw", "glow", glow=GLOW)
    b.solid("JawGlow", J(gem((0, .02, .12), (0, -1, .5), 5, .62, .28, .16)), GLOW)
    b.solid("Jaw", X.blades(jaw, [[J((np.array([(x, y, z)]), []))[0][0][0] for x, y, z in ((1.46, -.10, -.50), (1.46, -.62, -.52), (1.20, -1.15, -.60), (.80, -1.75, -.62))]], H.to((.25, .8, .1)), .52, thick=.22, rise=.16), bone)

    # ---- the anchor it once swallowed hangs from its lip
    b.part("Anchor", "Jaw", "part", "sway", tuple(J((np.array([(1.10, -1.48, -.30)]), []))[0][0][0]))
    q = J((np.array([(1.10, -1.48, -.30)]), []))[0][0][0]
    b.solid("Anchor", M.chain([q + (-.12, .02, .16), q + (.16, -.06, .02), q + (.20, -.06, -.40), q + (.20, -.04, -.86)], .13, 5, .32), gold)
    c = q + (.20, -.04, -1.02)
    arc = [c + (.62 * np.sin(t), 0, -.60 - .52 * np.cos(t)) for t in np.radians((-78, -45, 0, 45, 78))]
    b.solid("Anchor", [M.hoop(c, (0, 1, 0), .15, .045, .05, 8, bevel=1), loft([c + (0, 0, -.10), c + (0, 0, -1.10)], [(.075, .09), (.11, .10)], 6, (0, 1, 0)),
                       loft([c + (-.40, 0, -.28), c + (.40, 0, -.28)], [.07, .07], 6, (0, 1, 0)), loft(arc, [(.04, .06), (.10, .08), (.14, .10), (.10, .08), (.04, .06)], 6, (0, 1, 0)),
                       *[hull([c + (s * x, y, z) for x, y, z in ((.38, -.06, -.78), (.38, .06, -.78), (.80, -.05, -.66), (.80, .05, -.66), (.72, 0, -.18))]) for s in (1, -1)]], gold)

    # ---- the lure: a star in a cage
    top = H.at((0, -.35, 1.50))
    b.part("Lure", "Head", "part", "sway", tuple(top))
    b.part("LureGlow", "Lure", "glow", glow=GLOW)
    rod = [top - (0, 0, .2), top + (0, .10, .85), top + (.05, -.55, 1.85), top + (.12, -1.75, 2.35), top + (.16, -2.75, 1.95), top + (.16, -3.00, 1.45)]
    b.solid("Lure", [X.ringed(rod, .20, 9, 6, 22, (1, 0, 0), upto=.95, deep=.18, cut=.42)], X.tone(rod, [(0, PLUM), (.5, RUST), (1, SUN)]))
    c = top + (.16, -3.00, .72)
    b.solid("Lure", [M.hoop(c, ax, .62, .045, .055, 14, bevel=1) for ax in ((1, 0, 0), (0, 1, 0))] + [M.hoop(c + (0, 0, z), (0, 0, 1), .53, .045, .055, 14, bevel=1) for z in (-.36, .36)]      # two hoops, for one in the middle would make a cross in a ring
           
            + [loft([c + (0, 0, .56), c + (0, 0, .70), c + (0, 0, .92)], [.24, .20, .09], 8, (0, 1, 0)), loft([c - (0, 0, .56), c - (0, 0, .72), c - (0, 0, 1.0)], [.20, .13, .03], 8, (0, 1, 0))], gold)
    b.solid("LureGlow", [gem(c, (0, -1, 0), 5, .52, .24, .20)], GLOW)
    b.solid("Lure", [M.plate(c + (.27 * np.cos(a), .27 * np.sin(a), .74), (np.cos(a), np.sin(a), .5), (0, 0, 1), [(-.13, .16), (.13, .16), (.10, -.16), (0, -.36), (-.10, -.16)], .05, .7, .04) for a in np.radians((45, 135, 225, 315))], hide)

    b.part("Motes", "Body", "glow", "float", (0, 0, 4), GLOW)              # little lights drawn towards the star
    b.solid("Motes", [gem((x, y, z), (.3 * x, -1, .2), 4, q, q * .3, q * .28, r) for x, y, z, q, r in ((1.5, -3.6, 5.7, .20, 10), (-1.35, -3.3, 6.3, .16, 0), (-1.1, -4.1, 5.0, .13, 20), (1.0, -2.9, 6.9, .13, 0))], GLOW)

    b.spot("Lure", c, "Lure")
    b.spot("Mouth", H.at((0, -1.5, -.6)), "Head")
    b.spot("Heart", (0, -.2, 3.2), "Body")
    b.spot("TailTip", o + (1.0, 2.5, .2), "Tail")
    return b
