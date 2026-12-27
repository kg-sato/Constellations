"""CloudSlime (Uncommon): a slime ogre. A mountain of clear pink jelly that leans on two huge fists, an underjaw full of candy crystals,
a light burning deep inside its chest, clouds for a crown and for shoulder plates.
It has no legs: its foot is a puddle, so it bounces as before.
MOVE: 2.2 s. 0 to 0.5 s it draws both arms up (ArmL, ArmR back by 70 degrees) and the Body stretches to 1.12; 0.5 to 0.65 s both fists slam down
and the Body squashes to 0.82, Jaw open 20 degrees; 0.65 to 2.2 s it wobbles out (three swings, each half as large), the Crown hops 0.3 studs late.
EFFECT: at the slam pink and white blocks of jelly splash up from FistL and FistR in two low fans and melt; a pink ring as wide as its arms runs
over the ground from Foot; two small cloud puffs pop off the Crown."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, flip, hull, loft, mix, ramp, window
from beasts import _blocks as K
from beasts import _cloudlands as E
from beasts import _crystal as C
from beasts import _gear as G

PINK, PALE, DEEP, PLUM = (255, 102, 176), (255, 204, 232), (222, 44, 140), (104, 16, 98)
AQUA, BLUE, WHITE, CLOUD = (92, 214, 255), (36, 110, 226), (255, 255, 255), (206, 226, 255)
LIGHT = (130, 240, 255)


def jelly(c, n):
    """clear jelly: bright on top and at the thin rim of its foot, deep where it is thick"""
    t = np.clip(c[:, 2] / 4.6, 0, 1)
    base = ramp([(0, (255, 156, 208)), (.12, (252, 100, 176)), (.5, PINK), (1, (255, 146, 204))], t)
    return mix(mix(base, PALE, np.clip(n[:, 2], 0, 1) ** 1.5 * .75), DEEP, np.clip(-n[:, 2], 0, 1) * .75)


def bank(b, part, items):
    """a bank of the game's block clouds: (place, half size, turn about the up axis or about all three)"""
    s = [K.block(o, (r * 1.08, r, r * .84), g if isinstance(g, tuple) else (0, 0, g)) for o, r, g in items]
    z = np.vstack([q[0] for q in s])[:, 2]
    b.put(part, F.bare(s).paint(K.tone(WHITE, CLOUD, z.min(), z.max())))


def build():
    b = F.Beast("CloudSlime", "Uncommon", 6.2, 5.8)

    # ---- the body: a wide puddle, a narrow waist, shoulders like a hill
    b.part("Body", None, "part", "squish", (0, .1, 1.6))
    lobes = [blob((1.95 * math.cos(a) * q, .25 + 1.75 * math.sin(a) * q, .20), (.62, .62, .34)) for a, q in ((-2.5, 1.0), (-1.75, .92), (-1.1, 1.08), (-.35, 1.0), (.45, 1.1), (1.2, .95), (2.0, 1.08), (2.8, .98))]
    body = F.skin([
        loft([(0, .25, 0), (0, .25, .42), (0, .22, .95), (0, .15, 1.7), (0, .02, 2.55), (0, -.05, 3.35), (0, -.10, 3.95)],
             [(1.95, 1.75), (1.72, 1.52), (1.32, 1.14), (1.40, 1.16), (1.78, 1.28), (1.72, 1.18), (1.02, .84)], 10, (0, -1, 0)),
        *lobes, *both(blob((1.42, .02, 3.25), (.86, .92, .80)))], 420, .07, 3).paint(jelly)
    # the light inside: rings that grow brighter towards the core, as if seen through jelly
    o, look = np.array((0, -1.2, 1.95)), (0, 1, 0)
    ring = lambda r, turn_=0.0: [(r * math.cos(a), r * 1.05 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1] + turn_]                      # noqa: E731
    for r, c in ((.98, mix(PINK, DEEP, .55)), (.74, mix(DEEP, AQUA, .30)), (.52, mix(DEEP, AQUA, .72))):
        body.mark([window(o, look, ring(r, .39), deep=1.4)], c, False, least=.1)
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    b.put("BodyGlow", body.inlay([window(o, look, ring(.31, .39), deep=1.4)], LIGHT, .04, False))
    # sweets that float in it, dim because they lie deep
    for x, z, r, c in ((1.10, 1.10, .26, (150, 120, 226)), (-.95, .92, .22, (255, 196, 150)), (1.18, 2.60, .20, (255, 196, 150)), (-1.22, 2.45, .27, (150, 120, 226))):
        body.mark([window((x, -1.2, z), look, [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 7)[:-1] + x], deep=1.5)], c, False, least=.1)
    b.put("Body", body)
    CANDY = [(0, (22, 60, 170)), (.4, BLUE), (.75, AQUA), (1, (226, 248, 255))]
    for at, up, big, n, s in (((.72, .98, 3.30), (.35, .9, .8), 1.45, 5, 1), ((-.62, 1.02, 2.72), (-.35, 1, .5), 1.25, 4, 5), ((.60, 1.05, 1.95), (.30, 1, .25), .90, 3, 8)):
        b.put("Body", G.crystals(at, up, big, CANDY, n, 48, bed=DEEP, seed=s), studs=False)          # candy that grows out of its back

    # ---- arms like tree trunks, the fists on the ground
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else flip
        y = -.10 if s > 0 else .28                          # one fist stands further forward
        b.part("Arm" + tag, "Body", "part", "pound", (1.75 * s, -.05, 3.25))
        fist = [hull([(2.72 + x * .80, -1.20 + y + v, z) for x, v, z in ((-.9, -.55, .02), (.9, -.55, .02), (-.95, .72, .02), (.95, .72, .02), (-.85, -.62, .72), (.85, -.62, .72), (-.80, .62, 1.18), (.80, .62, 1.18), (-.62, -.35, 1.12), (.62, -.35, 1.12))])]
        fist += [blob((2.72 + x, -1.78 + y, .44), (.27, .32, .40)) for x in (-.52, 0, .52)]
        arm = F.skin([m(q) for q in (loft([(1.55, .0, 3.35), (2.20, -.05, 3.05), (2.72, -.10 + y * .4, 2.30), (2.80, -.65 + y * .8, 1.50), (2.74, -1.10 + y, .85)], [(.66, .70), (.80, .82), (.68, .70), (.66, .66), (.80, .72)], 8, (0, -1, 0)), *fist)], 300, .065, 2)
        arm.paint(jelly)
        b.put("Arm" + tag, arm)
        if s > 0:                                           # an iron cuff with a torn chain: somebody once tried to keep it
            mid = np.array((2.78, -.86 + y * .9, 1.32))
            b.put("ArmL", G.strap(arm, mid, (0, -.55, -.83), .36, G.IRON, (58, 64, 88), .10), studs=False)
            p, o_ = G.spot(arm, mid, (0, -.55, -.83), 90)
            b.put("ArmL", G.chain([p, p + o_ * .22 + (0, 0, -.30), p + o_ * .20 + (0, -.04, -.92)], .36, G.IRON), studs=False)
        for k in range(3):                                  # knuckles of candy
            p = np.array(((2.72 + (k - 1) * .52) * s, -1.86 + y, .72))
            b.solid("Arm" + tag, [C.crystal(p, (.25 * (k - 1) * s, -.75, .75), .46, .17, 5)], C.tint(p, .46, BLUE, AQUA, (226, 248, 255)))
        b.part("Puff" + tag, "Body", "part", "bob", (1.65 * s, .1, 3.9))
        bank(b, "Puff" + tag, [((x * s, v, z), r, g * s) for x, v, z, r, g in ((1.68, -.36, 3.94, .50, 12), (2.26, .02, 3.78, .48, -14), (1.64, .52, 3.98, .46, -8), (1.90, .08, 4.32, .42, 24), (2.40, -.46, 3.52, .28, 30))])

    # ---- head: low between the shoulders, all brow and underjaw
    H = E.Frame((0, -1.05, 3.92), 1.16, (6, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(H.at((0, .30, -.1))))
    skull = hull([(.72, .55, .62), (.80, -.45, .66), (1.02, .10, .20), (.98, -.55, .06), (.80, .50, -.42), (.78, -.72, -.22), (.42, -.92, .10), (.40, -.90, -.22)], True)
    brow = hull([(.05, -.98, .30), (.05, -.72, .62), (.62, -.98, .50), (1.14, -.42, .72), (.98, -.10, .86), (.40, -.50, .84), (1.05, -.60, .42), (.20, -1.05, .22)])
    head = F.skin(H(skull, *both(brow)), 260, .055, 1, True).paint(jelly)
    E.maw(head, H, (0, 0, -1), PLUM, .55, .0, -.1)
    E.eyes(b, head, H, (.55, -.82, .20), (-.30, .94, -.10), (70, 8, 72), LIGHT, DEEP, 1.05)
    b.put("Head", head)
    b.part("HeadFace", "Head", "face")
    b.solid("HeadFace", H(*both(*[C.crystal((x, y, -.14), (0, 0, -1), long, .11, 5, up=(0, 1, 0)) for x, y, long in ((.20, -.84, .24), (.50, -.78, .32), (.76, -.62, .22))])), WHITE)
    a, hinge = 14, np.array((0, .10, -.30))
    b.part("Jaw", "Head", "part", "snap", tuple(H.at(hinge)))
    shut = H.open(hinge, a)
    jaw = F.skin(shut(hull([(.98, .20, -.30), (1.14, -.40, -.34), (.98, -1.06, -.30), (.42, -1.30, -.30), (.82, .10, -.86), (.94, -.70, -.98), (.40, -1.16, -.94)], True)), 170, .055, 1, True).paint(jelly)
    E.maw(jaw, H, E.floor(a), PLUM, .75, 9, 9)
    b.put("Jaw", jaw)
    b.part("JawFace", "Jaw", "face")                        # the jaw is full of candy: no two pieces alike
    sweets = [((.80, -.84, -.42), (.18, -.16, 1), 1.02, .22, 0), ((-.80, -.84, -.42), (-.22, -.16, 1), .88, .21, 0), ((.48, -.98, -.42), (.05, -.20, 1), .56, .17, 1), ((-.46, -.98, -.42), (-.08, -.2, 1), .66, .18, 2),
              ((.16, -1.02, -.42), (.0, -.22, 1), .68, .17, 0), ((-.15, -1.02, -.42), (-.05, -.2, 1), .48, .15, 1), ((.92, -.55, -.40), (.25, 0, 1), .54, .16, 2), ((-.92, -.55, -.40), (-.25, 0, 1), .58, .16, 1),
              ((.96, -.24, -.34), (.2, 0, 1), .36, .14, 1), ((-.96, -.24, -.34), (-.2, 0, 1), .34, .14, 0)]
    tones = [(BLUE, AQUA, (230, 250, 255)), ((226, 226, 246), WHITE, WHITE), ((255, 150, 70), (255, 206, 90), (255, 244, 190))]
    for p, d, long, r, k in sweets:
        s = shut(C.crystal(p, d, long, r))[0]
        b.solid("JawFace", [s], C.tint(s[0][:6].mean(0), long * H.k, *tones[k]))

    # ---- the crown: a bank of cloud with two horns that curl up
    b.part("Crown", "Head", "part", "bob", tuple(H.at((0, .1, .7))))
    ring_ = [((.80, -.16, .84), .38, 14), ((.92, .42, .80), .38, -18), ((.46, .72, .86), .40, 24), ((0, -.30, .98), .36, 0), ((.40, .22, 1.08), .44, -10), ((0, .60, 1.16), .40, 8)]
    horn_ = [((1.24, .12, 1.10), .36, 30), ((1.60, .08, 1.36), .30, 14), ((1.80, .02, 1.70), .24, -8), ((1.78, -.06, 2.04), .17, -30)]     # they curl out and up, block by block
    bank(b, "Crown", [(H.at((x * s, y, z)), r * H.k, g * s) for (x, y, z), r, g in ring_ for s in ((1, -1) if x else (1,))]
         + [(H.at((x * s, y, z)), r * H.k, (0, g * s, 10 * s)) for (x, y, z), r, g in horn_ for s in (1, -1)])

    b.spot("Mouth", H.at((0, -1.2, -.3)), "Jaw")
    b.spot("FistL", (2.72, -1.4, .2), "ArmL")
    b.spot("FistR", (-2.72, -1.0, .2), "ArmR")
    b.spot("Foot", (0, .2, .1), "Body")
    b.spot("Crown", H.at((0, .2, 1.5)), "Crown")
    b.spot("Core", (0, -1.4, 1.95), "Body")
    return b
