"""GumdropFrog (Uncommon): a horned toad warrior. Ringed horns, a back of sugar crystals, a jaw as wide as its shoulders, a throat sac full of light.
MOVE: 2.0 s. 0 to 0.5 s it sinks on its forelegs and the Throat swells to 1.35 times its size; 0.5 to 0.7 s the head snaps up and the Jaw
drops 25 degrees (the croak), the Throat falls to 0.9; 0.7 to 1.3 s a second, smaller croak; then it settles with one shake of the crystals.
EFFECT: with each croak three flat six-sided rings of block pieces (yellow, pink, mint) run out from Mouth and grow to 5 studs; at the first
croak small pink sugar cubes jump off BackA, BackB and BackC and fall back."""
import numpy as np

import beast_facets as F
from beast_facets import blob, both, horn, hull, loft, mix, ramp, stroke, window
from beasts import _cloudlands as E
from beasts import _gear as G
from beasts._hair import Comb

MINT, TOP, DEEP, LIME = (52, 200, 140), (120, 240, 178), (12, 98, 96), (176, 250, 150)
PINK, ROSE, PALE = (255, 92, 172), (206, 36, 128), (255, 214, 238)
LEMON, LIGHT = (255, 236, 132), (255, 238, 96)
MOUTH = (150, 24, 84)


def hide(c, n):
    return mix(mix(MINT, TOP, np.clip(n[:, 2], 0, 1) * .8), DEEP, np.clip(-n[:, 2], 0, 1) * .65)


def spots(skin, mid, look, places):
    """dark six-sided blotches"""
    for y, z, r in places:
        skin.mark([window(np.array(mid) + (0, y, z), look, [(r * np.cos(a), r * .8 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 7)[:-1] + .3])], DEEP, False)


def wart(c, n):
    return mix((60, 196, 128), LIME, .35 + .65 * n[:, 2])


def leg(b, tag, hip, knee, hock, foot, r, **k):
    up, low, claws = F.limb(hip, knee, hock, foot, r, (84, 146), **k)
    s = 1 if hip[0] > 0 else -1
    up.paint(hide)
    low.paint(hide)
    mid = np.array(hip) * .5 + np.array(knee) * .5
    spots(up, mid, (-s, 0, 0), ((-.26, .12, .20), (.14, -.10, .15)))
    b.leg(tag, hip, knee, up, low)
    b.solid("Leg" + tag, E.bumps(Comb(up), [(*(mid + (.5 * s, y, z)), r) for y, z, r in ((.10, .34, .17), (-.24, .12, .12))]), wart)
    b.solid("Shin" + tag, claws, PALE)


def build():
    b = F.Beast("GumdropFrog", "Uncommon", 6.6, 5.6)

    b.part("Body", None, "part", "breathe", (0, .4, 1.9))
    body = F.skin([
        loft([(0, 2.25, 1.10), (0, 1.55, 1.42), (0, .6, 1.95), (0, -.4, 2.40), (0, -1.15, 2.70)],
             [(.55, .40, .42), (1.20, .78, .82), (1.52, .92, 1.10), (1.42, .86, 1.15), (1.10, .62, .85)], 8, square=.88),
        *both(blob((1.02, -.62, 2.55), (.52, .66, .58)), blob((.90, 1.35, 1.40), (.56, .80, .62)))], 236, .06, 2, True).paint(hide)
    body.mark([window((0, -1.2, 1.6), (0, 1, .25), [(-.95, 1.3), (.95, 1.3), (1.12, .2), (.80, -1.4), (-.80, -1.4), (-1.12, .2)], deep=2.2)], LEMON, False, least=.12)
    for s in (1, -1):
        b.solid("Body", E.bumps(Comb(body), [(1.6 * s, y, z, r) for y, z, r in ((.02, 2.62, .20), (.42, 2.34, .13), (1.62, 2.00, .17), (1.92, 1.70, .12))]), wart)
    b.put("Body", body)

    # ---- sugar crystals: clusters that break out of the hide, the tallest between the shoulders
    SUGAR = [(0, (150, 16, 104)), (.35, ROSE), (.7, PINK), (1, PALE)]
    b.put("Body", G.crystals((0, .30, 2.88), (0, .42, 1), 2.55, SUGAR, 6, 58, bed=DEEP, seed=4), G.crystals((0, 1.50, 2.02), (0, .95, 1), 1.45, SUGAR, 3, 50, bed=DEEP, seed=7), studs=False)
    c = G.crystals((.95, .62, 2.42), (.95, .50, 1), 1.30, SUGAR, 3, 54, bed=DEEP, seed=3)
    b.put("Body", c, G.mirror(c), studs=False)

    front = ((.46, .56), .40, .30)
    leg(b, "FL", (1.12, -.72, 2.35), (1.86, -.42, 1.42), (1.74, -1.10, .58), (1.86, -1.36), front, w=1.2, l=1.45, h=.42, toes=3, claw=.9, top=(.10, .30))
    leg(b, "FR", (-1.12, -.72, 2.35), (-1.86, -.42, 1.42), (-1.74, -1.10, .58), (-1.86, -1.36), front, w=1.2, l=1.45, h=.42, toes=3, claw=.9, top=(.10, .30))
    hind = ((.56, .60), .46, .30)
    leg(b, "HL", (1.00, 1.30, 1.42), (1.98, .30, 1.95), (1.86, 1.72, .55), (2.06, .92), hind, w=1.25, l=1.9, h=.40, toes=3, claw=.9, top=(.25, .05))
    leg(b, "HR", (-1.00, 1.30, 1.42), (-1.98, .30, 1.95), (-1.86, 1.72, .55), (-2.06, .92), hind, w=1.25, l=1.9, h=.40, toes=3, claw=.9, top=(.25, .05))

    # ---- head: a wide wedge under two heavy brows
    H = E.Frame((0, -1.30, 3.02), 1.06, (4, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(H.at((0, .25, -.1))))
    skull = hull([(.95, .55, .42), (1.12, .45, -.22), (1.44, -.25, .08), (1.42, -.28, -.26), (.95, -.35, .60), (.98, -1.20, .04), (.94, -1.18, -.26), (.44, -1.62, .04), (.42, -1.58, -.24), (.50, -1.12, .36)], True)
    brow = hull([(.42, -.95, .46), (.50, -1.28, .34), (1.40, -.78, .66), (1.60, -.22, .96), (1.15, .15, .82), (.55, -.25, .66), (1.50, -.62, .40), (.60, -1.18, .22)])
    cheek = hull([(1.10, -.85, -.02), (1.50, -.30, .06), (1.62, .05, -.14), (1.46, -.30, -.34), (1.02, -.85, -.24), (1.05, .30, -.1)])
    snout = hull([(.10, -1.52, .22), (.34, -1.46, .22), (.12, -1.68, .10), (.36, -1.62, .08), (.10, -1.30, .30), (.34, -1.24, .30)])
    head = F.skin(H(skull, *both(brow, cheek, snout)), 256, .05, 1, True).paint(hide)
    E.maw(head, H, (0, 0, -1), MOUTH, .55, .2, -.12)
    head.mark([window(H.at((.24, -1.6, .15)), (0, 1, -.1), [(-.07, -.03), (0, .05), (.08, .0), (.02, -.06)], deep=.4, size=1.2)], DEEP)
    E.eyes(b, head, H, (1.05, -.98, .20), (-.52, .84, -.10), (8, 40, 46), LIGHT, DEEP, 1.12)
    b.put("Head", head)
    b.solid("Head", E.bumps(Comb(head), [(*H.at((x * s, y, z)), r) for s in (1, -1) for x, y, z, r in ((.92, -.60, .8, .16), (1.24, -.28, 1.0, .12), (.28, -.80, .7, .11), (.82, -1.42, -.02, .10))]), wart)
    SUGAR = [(0, (150, 16, 104)), (.35, ROSE), (.7, PINK), (1, PALE)]
    for p, r, rings in (((( .74, .36, .46), (.98, .92, .82), (1.02, 1.42, 1.42)), .27, 4), (((1.30, .16, .14), (1.80, .50, .26), (2.02, .84, .70)), .21, 3)):
        h_ = G.horn([H.at(q) for q in p], r, SUGAR, rings, socket=DEEP)            # the horns of a horned toad, with rings of growth
        b.put("Head", h_, G.mirror(h_), studs=False)
    b.part("HeadFace", "Head", "face")
    b.solid("HeadFace", H(*E.row((1.18, -.72, -.22), (.62, -1.36, -.22), 5, (.18, .26), .085), *E.row((.12, -1.54, -.20), (.36, -1.52, -.20), 2, (.20, .28), .085)), (255, 250, 236))

    a, hinge = 17, np.array((0, .15, -.24))
    b.part("Jaw", "Head", "part", "snap", tuple(H.at(hinge)))
    shut = H.open(hinge, a)
    jaw = F.skin(shut(hull([(1.10, .15, -.28), (1.40, -.28, -.32), (1.00, -1.24, -.32), (.46, -1.70, -.30), (1.00, .05, -.72), (1.12, -.45, -.82), (.72, -1.18, -.78), (.34, -1.52, -.66)], True)), 112, .045, 1, True).paint(hide)
    E.maw(jaw, H, E.floor(a), MOUTH, .8, 9, 9)
    jaw.mark([window(H.at((0, -1.5, -.9)), H.to((0, .8, .55)), [(-.55, .22), (.55, .22), (.40, -.60), (-.40, -.60)], deep=1.2)], LEMON, False, least=.3)
    b.put("Jaw", jaw)
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", shut(*both(horn([(.82, -1.28, -.36), (.92, -1.42, -.08), (.86, -1.36, .24)], .13, 5, 3, up=(0, 1, 0), full=.45)), *E.row((1.14, -.80, -.34), (.98, -1.10, -.34), 2, (.20, .26), .085, 1), *E.row((.16, -1.62, -.34), (.50, -1.56, -.34), 2, (.18, .24), .085, 1)), (255, 250, 236))
    b.solid("Jaw", shut(loft([(0, -.15, -.30), (0, -.75, -.24), (0, -1.20, -.24), (0, -1.38, -.30)], [(.50, .07), (.50, .10), (.36, .08), (.16, .04)], 8)), (255, 112, 150))

    # ---- the throat sac, light shining through its folds
    o = np.array((0, -1.52, 1.62))
    b.part("Throat", "Jaw", "part", "pulse", (0, -1.05, 1.85))         # it hangs from the jaw, so it stays under it when the mouth opens
    sac = F.skin([blob(o, (.98, .66, .74)), blob(o + (0, .35, .25), (1.05, .6, .6))], 100, .06, 2, True).paint(lambda c, n: ramp([(-1, (255, 196, 110)), (0, (255, 232, 130)), (1, LEMON)], n[:, 2]))
    b.part("ThroatGlow", "Throat", "glow", glow=LIGHT)
    b.put("ThroatGlow", *[sac.inlay(stroke(o, (0, 1, 0), [(-.72, z + .10), (0, z - .05), (.72, z + .10)], (.03, .14, .03)), LIGHT, .03, False) for z in (.0, -.30)])
    b.put("Throat", sac)

    b.spot("Mouth", H.at((0, -1.7, -.4)), "Head")
    b.spot("BackA", (0, -.3, 4.4), "Body")
    b.spot("BackB", (1.4, .9, 3.6), "Body")
    b.spot("BackC", (-1.4, .9, 3.6), "Body")
    return b
