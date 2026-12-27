"""HollyCardinal (Mythic): a frost cardinal in the moment of the strike. Blood-red feathers, a black mask, a crest like a halberd with an edge of ice, ice thorns along its wings.

MOVE: draws its wings back (0.0 to 0.3 s), dashes forward, back, left and right in a cross (0.3 to 1.3 s, a short stop at each end), hovers with its talons out (to 1.8 s).
EFFECT: at each stop of the cross a burst of red feathers and white and deep blue ice shards from TalonL, TalonR and both wing tips; the four trails cross as a red and white X at 1.3 s."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, flip, horn, hull, loft, mix, move, window
from beasts import _face as H
from beasts import _hair as W
from beasts import _gear as G
from beasts import _ice as I

RED, DARK, WINE, BLACK = (232, 34, 44), (168, 14, 40), (104, 8, 40), (32, 24, 40)
BEAK, EMBER = (255, 150, 44), (222, 84, 24)
LIGHT = (140, 240, 255)
FLIGHT = [(0, WINE), (.30, DARK), (.50, RED), (.62, RED), (.63, BLACK), (.76, BLACK), (.77, I.BLUE), (.88, I.SKY), (1, I.WHITE)]
COVERT = [(0, WINE), (.5, RED), (1, (255, 78, 70))]


def down_(c, n):
    return mix(mix(RED, (255, 74, 66), np.clip(n[:, 2] * 1.2, 0, 1)), WINE, np.clip(-n[:, 2] * .9 + .05, 0, 1))


def build():
    b = F.Beast("HollyCardinal", "Mythic", 7.6, 7.5)

    # ---- body: thrown back, breast out
    b.part("Body", None, "part", "hover", (0, .1, 3.7))
    body = F.skin([loft([(0, 1.55, 2.35), (0, 1.0, 2.65), (0, .35, 3.10), (0, -.25, 3.80), (0, -.62, 4.55), (0, -.82, 5.2), (0, -.95, 5.65)],
                        [(.30, .28), (.72, .60, .58), (1.02, .88, .92), (1.08, .92, 1.02), (.92, .78, .92), (.72, .64, .74), (.62, .58, .62)], 8, square=.92),
                   *both(blob((.46, -.72, 4.0), (.52, .56, .72), (-24, 0, 0)))], 280, .05, 2, True).paint(down_)
    for z, w, d in ((4.62, .60, .40), (4.12, .72, .44), (3.60, .68, .42), (3.12, .52, .36)):                         # rows of dark feather tips on the breast
        for i in range(3):
            x = (i - 1) * w * .74
            body.mark([window((x, -1, z), (0, 1, 0), [(-w * .36, .04), (w * .36, .04), (0, -d)])], WINE, False, least=.05)
    b.put("Body", body)
    back = [[(0, 1.30, 3.10), (.45, 1.15, 3.05)], [(0, .85, 3.75), (.62, .60, 3.60)], [(0, .35, 4.55), (.62, .15, 4.35)]]
    b.put("Body", W.fur(body, back, (0, .75, -.8), .95, 2, [(0, WINE), (.55, DARK), (1, RED)], "covert", seed=3, both=True), studs=False)
    ruff = [[(0, -1.42, 4.95), (.55, -1.20, 5.02), (.80, -.70, 5.12), (.72, -.15, 5.30)], [(0, -1.35, 5.25), (.48, -1.15, 5.32), (.68, -.70, 5.42), (.58, -.25, 5.60)]]
    b.put("Body", W.fur(body, ruff, lambda p, n: np.array((p[0] * .5, .25, -1)), .72, 4, [(0, BLACK), (.45, WINE), (1, RED)], "covert", both=True), studs=False)

    # ---- legs: thrown forward, talons open
    for s, tag, dz in ((1, "L", .0), (-1, "R", .30)):
        m = (lambda q: q) if s > 0 else flip
        hip, knee, foot = np.array((.62, -.15, 3.0)), np.array((.86, -1.15, 2.65 + dz)), np.array((.92, -1.75, 1.55 + dz))
        b.part("Leg" + tag, "Body", "part", "leg", (hip[0] * s, *hip[1:]))
        b.put("Leg" + tag, F.skin([m(loft([hip + (-.12, .28, .18), hip, hip * .45 + knee * .55, knee, knee * .8 + foot * .2], [(.38, .44), (.54, .58), (.48, .50), (.32, .32), (.24, .24)], 8, (0, 0, 1)))], 90, .05, 1).paint(down_))
        toes, claws = F.talons(0, 0, l=1.55, r=.19)
        pose = lambda q: m(move(q, foot, (-38, 0, 0)))                                                              # noqa: B023, E731
        shank = F.skin([m(loft([knee * .9 + foot * .1, knee * .4 + foot * .6, foot + (0, 0, .22)], [.21, .19, .23], 7, (0, 1, 0))), *[pose(q) for q in toes]], 230, .04, 1)
        b.put("Leg" + tag, shank.paint(lambda c, n: mix(BLACK, (92, 74, 104), np.clip(.1 + .6 * n[:, 2], 0, 1))), studs=False)
        b.solid("Leg" + tag, [pose(q) for q in claws], lambda c, n: I.step(.62 + .35 * n[:, 2] + .3 * (I.chance(n) - .5)))
        b.spot("Talon" + tag, foot * (s, 1, 1) + (0, -.6, -.2), "Leg" + tag)

    # ---- wings: high and wide, thorns of ice on the front edge
    w = W.wing((.70, -.20, 4.55), 4.9, FLIGHT, COVERT, fold=.12, lift=42, pitch=46, size=1, chord=1.05)
    for s, tag in ((1, "L"), (-1, "R")):
        k = np.array((s, 1, 1))
        b.part("Wing" + tag, "Body", "part", "flap", (.72 * s, -.20, 4.55))
        for q in ("arm", "hand"):
            b.put("Wing" + tag, w[q] if s > 0 else W.mirror(w[q]), studs=False)
        e, r, t = w["elbow"], w["wrist"], w["tip"]
        for p, d, q in ((e * .4 + r * .6, (.10, -.75, .55), .20), (r * .72 + t * .28, (.45, -.55, .80), .20), (r * .46 + t * .54, (.60, -.25, .62), .15)):
            d = np.array(d)
            I.grow(b, "Wing" + tag, (p - d * .30) * k, (p + d) * k, q, low=.1)
        still = G.crystals(r - (0, .05, .05), (.18, -.95, .85), 1.30, I.ICE, 5, 50, [(0, I.BLUE), (1, I.WHITE)], wide=.21, seed=3)
        b.put("Wing" + tag, still if s > 0 else G.mirror(still), studs=False)
        b.spot("Wing" + tag, t * k, "Wing" + tag)

    # ---- tail: a long fan, frozen at its tips
    b.part("Tail", "Body", "part", "fan", (0, 1.35, 2.55))
    b.put("Tail", W.fan((0, 1.15, 2.62), (0, .72, -.62), 2.75, 7, FLIGHT, 58, up=(0, .62, .72), cover=COVERT), studs=False)

    # ---- head: black mask, a beak that cracks ice
    P, K = np.array((0, -1.12, 6.02)), 1.32
    h = H.placed(P, K, (8, 0, 0))
    at = lambda *p: h((np.array([p], float), []))[0][0][0]                                                          # noqa: E731
    b.part("Head", "Body", "part", "nod", tuple(P + (0, .15, -.2)))
    skull = hull([(.34, .55, .44), (.40, -.36, .52), (.56, .05, .12), (.54, -.44, .02), (.42, .46, -.36), (.38, -.50, -.32), (.22, .72, .10)], True)
    brow = hull([(.07, -.60, .42), (.11, -.94, .36), (.54, -.52, .56), (.72, .10, .74), (.62, -.30, .36), (.12, -.86, .24), (.30, -.10, .58)])
    head = F.skin(h(skull, *both(brow)), 330, .038, 1, True).paint(down_)
    front = at(0, -.5, .02)
    head.mark([window(front, (0, 1, 0), [(-.62, .20), (-.34, .34), (.34, .34), (.62, .20), (.52, -.50), (-.52, -.50)], size=K, deep=.62)], BLACK, False, least=.02)
    H.eyes(b, head, at(.46, -.42, .18), (-.70, .70, -.12), LIGHT, WINE, dark=(12, 8, 20), size=1.08, deep=.55)
    beak = hull([(.27, -.44, .26), (.10, -.60, .38), (.31, -.46, -.12), (.13, -1.06, .24), (.21, -.98, -.08), (.05, -1.26, .10), (.07, -1.28, -.12)], True)
    hook = horn([(0, -1.08, .10), (0, -1.32, .0), (0, -1.36, -.28), (0, -1.28, -.46)], .16, 5, 4, up=(1, 0, 0), full=.5)
    b.solid("Head", h(beak, hook), lambda c, n: mix(EMBER, BEAK, .45 + .65 * n[:, 2]))
    hinge = np.array((0, -.36, -.16))
    b.part("Jaw", "Head", "part", "snap", tuple(at(*hinge)))
    open_ = lambda *q: h(*[move(s, rot=(27, 0, 0), about=hinge) for s in q])                                        # noqa: E731
    b.solid("Jaw", open_(hull([(.32, -.34, -.14), (.27, -.40, -.42), (.18, -.98, -.16), (.06, -1.14, -.14), (.12, -.9, -.38)], True)), lambda c, n: np.where((n[:, 2] > .6)[:, None], np.array((150, 24, 48), float), mix(EMBER, BEAK, .25)))
    b.solid("Jaw", open_(hull([(.11, -.42, -.12), (.10, -.80, -.12), (0, -.95, -.12), (0, -.65, -.05), (.06, -.45, -.06)], True)), (244, 110, 120))

    # ---- the crest: feathers swept up like the back of an axe, before them its edge of ice
    b.part("Crest", "Head", "part", "ruffle", tuple(at(0, .1, .5)))
    for y, z, dy, dz, l, r in ((.44, .34, 1.0, .38, 1.20, .23), (.28, .44, .85, .78, 1.65, .28), (.10, .46, .52, 1.05, 1.95, .31)):
        for x, lean in ((0, 0), (.20, .42), (-.20, -.42), (.36, .92), (-.36, -.92)):
            q = l * (1 if not x else .86 if abs(x) < .3 else .66)
            # the middle ones stand like the back of a blade, the outer ones turn their broad side to the front
            b.put("Crest", W.feather(at(x, y, z - .1), (lean, dy * .75, dz), q * K, r * K * (1 if not x else 1.15), [(0, WINE), (.4, RED), (.8, (255, 70, 60)), (.81, BLACK), (1, BLACK)], up=(1, 0, .01) if not x else (-.45 * lean, -1, .35), thick=.30), studs=False)
    # the edge lies along the front of the feathers: three panes of ice, hollow like the blade of an axe, with a hook at the top
    out_, in_ = [(-.46, .44), (-.44, .98), (-.22, 1.58), (.36, 2.12), (1.30, 2.42)], [(-.02, .44), (.10, .94), (.34, 1.40), (.76, 1.80), (1.30, 2.40)]
    for i in range(4):
        (y0, z0), (y1, z1), (y2, z2), (y3, z3) = out_[i], out_[i + 1], in_[i], in_[i + 1]
        pane = hull([(0, y0, z0 + .03), (0, y1, z1 - .02), (.08, y2, z2 + .03), (-.08, y2, z2 + .03), (.08 * (i < 3), y3, z3 - .02), (-.08 * (i < 3), y3, z3 - .02), (.05, (y0 + y1) / 2 * .6 + (y2 + y3) / 2 * .4, (z0 + z1 + z2 + z3) / 4), (-.05, (y0 + y1) / 2 * .6 + (y2 + y3) / 2 * .4, (z0 + z1 + z2 + z3) / 4)])
        b.solid("Crest", h(pane), lambda c, n: I.step((.12, .38, .66, .95)[i] + .45 * (I.chance(n + (0, i, 0)) - .5)))         # noqa: B023
    for s in (1, -1):                                       # its two other blades look to the sides: from the front a double axe
        for i, q in enumerate((((.04, -.40, .52), (.10, -.36, 1.20), (.66, -.16, .96), (.80, -.10, 1.34)), ((.08, -.36, 1.17), (.10, -.24, 1.66), (.79, -.10, 1.31), (.62, -.02, 1.86)))):
            p = np.array(q) * (s, 1, 1)
            m_ = p.mean(0)
            b.solid("Crest", h(hull([*p, m_ + (0, -.09, 0), m_ + (0, .09, 0), *(p[:2] + (0, .14, 0))])), lambda c, n: I.step((.30, .72)[i] + .28 * np.abs(n[:, 0]) + .4 * (I.chance(n) - .5)))        # noqa: B023
    b.spot("Mouth", at(0, -1.0, -.3), "Head")
    b.spot("Crest", at(0, -.2, 2.2), "Crest")
    # ---- a wreath of frosted holly round its neck, gold rings on the legs, splinters of ice that follow it
    wreath = G.laurel(1.04, [(0, I.DEEP), (.5, I.SKY), (1, I.WHITE)], berries=[(0, (150, 14, 34)), (1, (255, 92, 80))], leaves=8, gap=20)
    b.put("Body", G.place(wreath, (0, -.80, 4.94), (0, -1, -.16), (0, -.18, 1)), studs=False)
    I.floes(b, [((1.55, -1.55, 3.05), .62, .13), ((1.25, 1.05, 5.75), .74, .15), ((2.05, -1.05, 2.25), .42, .10), ((.85, 1.65, 4.75), .46, .10)], LIGHT)
    return b
