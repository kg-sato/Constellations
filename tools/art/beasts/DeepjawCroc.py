"""DeepjawCroc (Eternal): the crocodile of the abyss. A jaw as long as its body, with the wavy line of a real crocodile and teeth that never end; over its back
run plates like the deck of a wreck, and light shines out between them. The helm of the last ship it sank is still stuck round its tail.
MOVE: it lies flat, the jaw closes slowly (0 to 0.5 s), it snaps open and shut (0.5 to 0.8 s), then the death roll: two full turns about its long axis with the
legs drawn in (0.8 to 1.7 s), it lands on its feet and hisses with an open jaw (1.7 to 2.3 s).
EFFECT: during the roll a flat whirlpool of blocky arcs (60, 220, 255 with white crests) turns under Belly, 1.3 times its length wide, stars are drawn in from its
rim; at the snap a short flash at Mouth; the light between the plates runs as a wave from Ridge to TailTip."""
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
from beast_facets import blob, both, curve, flip, gem, horn, hull, loft, mix, window  # noqa: E402

GREEN, LEAF, DEEP, INK = (22, 124, 90), (62, 178, 116), (8, 62, 66), (8, 32, 44)
PALE, LIME, MAW, GUM = (238, 250, 206), (178, 218, 128), (92, 18, 58), (214, 70, 100)
GLOW, BONE = (60, 214, 255), (255, 250, 226)
BLADE = [(0, INK), (.35, DEEP), (.72, GREEN), (1, (150, 240, 190))]
SCALE = [(0, DEEP), (.6, GREEN), (1, LEAF)]
KELP = ((0, (30, 74, 40)), (.5, (92, 134, 44)), (1, (190, 206, 84)))
hide = X.shade(LEAF, GREEN, DEEP)


def leg(b, tag, hip, knee, hock, foot, r):
    up, low, claws = F.limb(hip, knee, hock, foot, r, (120, 210), top=(.40, .12), w=1.36, l=1.55, h=.36, toes=4, claw=1.35)
    up.paint(hide)
    low.paint(hide)
    low.mark(F.below(.60), DEEP, **F.ROUND)
    b.leg(tag, hip, knee, up, low)
    b.solid("Shin" + tag, claws, BONE)
    h, k, w = (np.array(p, float) for p in (hip, knee, hock))
    s = np.sign(h[0])
    rows = [[h * .75 + k * .25 + (0, d, .5) for d in (-.45, .45)], [h * .45 + k * .55 + (0, d, .5) for d in (-.42, .42)]]
    b.put("Leg" + tag, G.scales(up, rows[::-1], k - h, .74, 2, SCALE, .66), studs=False)
    for i, q in enumerate((1.0, .72, .5)):                  # a fin of blades behind the shin
        p = k * (.88 - .30 * i) + w * (.12 + .30 * i) + (.05 * s, .24, 0)
        b.put("Shin" + tag, G.fin(p, (.45 * s, 1, .45), (0, 0, 1), .80 * q, .24 * q + .05, BLADE), studs=False)


def build():
    b = F.Beast("DeepjawCroc", "Eternal", 8.0, 8.6)
    b.part("Body", None, "part", "breathe", (0, .4, 1.6))
    b.part("BodyGlow", "Body", "glow", glow=GLOW)
    line = [(0, -2.1, 2.02), (0, -1.4, 1.86), (0, -.5, 1.70), (0, .6, 1.62), (0, 1.6, 1.55), (.03, 2.4, 1.45)]
    r = [(.98, .74, .74), (1.28, .86, .84), (1.40, .88, .92), (1.38, .86, .92), (1.16, .80, .80), (.86, .72, .66)]
    body = F.skin([loft(line, r, 10, square=.82), *both(blob((.95, -1.25, 2.0), (.60, .72, .62)), blob((.88, 1.55, 1.62), (.60, .78, .62)))], 260, .06, 2, True).paint(hide)
    for i, y in enumerate(np.arange(-1.7, 2.2, .62)):       # dark bars on the flanks
        body.mark([window((0, y, 1.75), (-1, 0, 0), [(-.13, .5), (.15, .5), (.03, -.62 - .12 * (i % 2))])], DEEP, **F.ROUND)
    # the deck: plates in rows over the back; the skin under them is light
    seeds = [(x * s, y + (.20 if j % 2 else 0), 2.4) for j, y in enumerate(np.arange(-1.85, 2.3, .60)) for x in (.36, 1.02) for s in (1, -1)]
    seeds += [(1.75 * s, y, 1.6) for y in np.arange(-1.8, 2.4, .7) for s in (1, -1)]
    deck = lambda p, n: abs(p[0]) < 1.14 and n[2] > .30 and -2.0 < p[1] < 2.3                                  # noqa: E731
    plates = body.plates(seeds, lambda i, p, n: mix(GREEN if i % 3 else (34, 146, 100), LEAF, np.clip(n[2] - .55, 0, 1) * 1.5), .10, .15, .8, keep=deck)
    lit = [deck(q.mean(0), F.normal(q)) and F.normal(q)[2] > .45 for q in body.q]
    b.put("BodyGlow", F.Skin([q for q, o in zip(body.q, lit) if o], [c for c, o in zip(body.c, lit) if o]))
    b.put("Body", F.Skin([q for q, o in zip(body.q, lit) if not o], [c for c, o in zip(body.c, lit) if not o]), plates)
    b.solid("Body", F.scutes([(0, -2.5, 1.62), (0, -1.8, 1.40), (0, -1.0, 1.22), (0, -.2, 1.10), (0, .6, 1.05), (0, 1.4, 1.06), (0, 2.1, 1.08)], [.80, .96, 1.06, 1.08, 1.0, .82], [.36, .36, .36, .36, .36, .36],
                             lambda i: (0, -.4 if i < 2 else 0, -1), .10), lambda c, n: mix(PALE, LIME, np.clip(.2 - n[:, 2] * .4, 0, 1)))
    flank = lambda z: [(1.4, y, z) for y in np.linspace(-1.2, 1.5, 4)]                                         # noqa: E731
    b.put("Body", G.scales(body, [flank(1.35), flank(1.75)], (0, 1, -.1), .74, 5, [(0, GREEN), (1, LIME)], .56, both=True), studs=False)
    solid, light = G.split(G.crest(body, [(0, -1.9, 2.8), (0, .4, 2.5), (0, 2.3, 2.2)], 8, 2.75, BLADE, "blade", rhythm=(1, .60, .82), lean=.62, rise=(.72, 1, .80), wide=.34, edge=(150, 240, 190), light=GLOW), GLOW)
    b.put("Body", solid, studs=False)
    b.put("BodyGlow", light, studs=False)
    side = G.crest(body, [(1.12, -1.6, 2.5), (1.22, .3, 2.3), (.98, 1.9, 2.1)], 5, 1.25, BLADE, "blade", lean=.6, rise=(1, 1, .8), side=-22)
    b.put("Body", side, G.mirror(side), studs=False)

    leg(b, "FL", (1.10, -1.25, 1.90), (2.35, -1.55, 1.95), (2.55, -2.05, .80), (2.62, -2.45), ((.58, .66), .52, .31))
    leg(b, "FR", (-1.10, -1.25, 1.90), (-2.35, -.95, 1.90), (-2.50, -1.10, .78), (-2.55, -1.35), ((.58, .66), .52, .31))
    leg(b, "HL", (1.0, 1.50, 1.60), (2.20, 1.05, 1.85), (2.42, 1.70, .80), (2.50, 1.42), ((.62, .72), .54, .33))
    leg(b, "HR", (-1.0, 1.50, 1.60), (-2.15, 1.60, 1.85), (-2.38, 2.35, .80), (-2.46, 2.08), ((.62, .72), .54, .33))

    # ---- head: raised, two turrets for the eyes, a snout that does not end
    H = E.Frame((0, -2.05, 2.38), 1.30, (-14, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(H.at((0, .25, 0))))
    skull = hull([(.72, .55, .52), (.98, .50, -.10), (.62, -.62, .56), (1.02, -.15, .22), (.86, -.75, .24), (.86, -.78, -.12), (.98, -.10, -.18), (.60, .6, -.40)], True)
    snout = loft([(0, -.45, .14), (0, -1.10, .12), (0, -1.65, .08), (0, -2.15, .08), (0, -2.62, .14), (0, -2.98, .12), (0, -3.14, .06)],
                 [(.82, .42, .24), (.64, .30, .22), (.47, .22, .20), (.52, .22, .20), (.62, .32, .24), (.50, .30, .20), (.26, .14, .12)], 10, square=.78)
    turret = hull([(.24, -.36, .52), (.34, -.90, .44), (.74, -.92, .52), (.94, -.42, .74), (.86, .10, .88), (.40, .12, .84), (.98, -.10, .40), (.80, -.86, .26)])
    cheek = hull([(.78, -.72, .02), (1.10, -.20, .12), (1.18, .35, -.04), (1.05, .45, -.42), (.84, -.55, -.22)])
    keel = [hull([(x + .13 * e, y, z) for x, y, z in ((.24, -2.5, .30), (.34, -.75, .42)) for e in (-1, 1)] + [(.24, -2.35, .44), (.34, -.95, .56)])]
    head = F.skin(H(skull, snout, *both(turret, cheek, *keel)), 380, .045, 1, True).paint(hide)
    E.maw(head, H, (0, 0, -1), MAW, .55, -.1, .1)
    for i, y in enumerate((-1.25, -1.80, -2.35)):
        head.mark([window(H.at((0, y, .3)), H.to((0, 0, -1)), [(-.9, .10), (0, .20), (.9, .10), (.9, -.06), (0, .04), (-.9, -.06)][:6], up=(0, 1, 0), deep=.5, size=1.3)], DEEP, False, facing=H.to((0, 0, 1)), least=.05)
    E.eyes(b, head, H, (.74, -.66, .42), (-.62, .76, -.12), INK, GLOW, DEEP, 1.12)
    b.put("Head", head)
    b.part("HeadFace", "Head", "face")
    b.solid("Head", H(*both(hull([(.12, -2.98, .36), (.34, -2.92, .38), (.10, -2.70, .46), (.36, -2.68, .46), (.22, -2.82, .54), (.22, -3.06, .24)]))), hide)
    b.solid("HeadFace", H(*both(hull([(.17, -3.02, .40), (.30, -2.98, .40), (.23, -3.07, .30), (.23, -2.90, .46)]))), INK)
    lip = [(0, -3.14, -.12), (.44, -3.00, -.12), (.62, -2.62, -.14), (.50, -2.12, -.10), (.46, -1.66, -.08), (.66, -1.10, -.12), (.86, -.55, -.10), (.96, .0, -.12)]
    fat = lambda n: [.04] + [.085] * (n - 2) + [.04]                                                            # noqa: E731
    g = curve(lip, 14)
    b.solid("HeadFace", H(loft(np.vstack([g[::-1] * (-1, 1, 1), g[1:]]), fat(29), 5)), GUM)
    b.solid("HeadFace", H(*X.teeth(lip, 15, (.42, .24), (.085, .065), .02, .10, -1)), BONE)
    big = [horn([(x, y, -.08), (x + .10, y - .02, -.38), (x + .04, y, -.70)], .115, 5, 3, up=(0, 1, 0), full=.45) for x, y in ((.50, -2.86), (.66, -1.02))]
    b.solid("HeadFace", H(*both(big[0]), big[1]), BONE)
    b.solid("HeadFace", H(flip(big[1])), (255, 196, 60))              # one tooth is of gold
    ridge = G.crest(head, [H.at((0, -.55, .8)), H.at((0, .1, .9)), H.at((0, .5, .7))], 4, .80, BLADE, "plate", lean=.5)
    b.put("Head", ridge, studs=False)
    for path, q in ((((.62, .02, .70), (.98, .55, 1.12), (1.22, 1.25, 1.36), (1.18, 1.95, 1.86)), .25), (((1.04, .22, .10), (1.50, .60, .18), (1.74, 1.18, .46)), .16)):     # horns swept back
        g = G.horn([H.at(v) for v in path], q, [(0, (70, 104, 84)), (.25, LIME), (.60, PALE), (1, BONE)], 4 if q > .2 else 0, socket=GREEN)
        b.put("Head", g, G.mirror(g), studs=False)
    for y, z, q in ((-.05, .10, 1.0), (.28, -.18, .72), (.30, .32, .8)):                                       # blades behind the jaw
        f = G.fin(H.at((1.02, y, z)), H.to((.75, .85, .12)), H.to((0, 0, -1)), .95 * q, .26 * q, BLADE)
        b.put("Head", f, G.mirror(f), studs=False)

    hinge = (0, .12, -.20)
    b.part("Jaw", "Head", "part", "snap", tuple(H.at(hinge)))
    J = H.open(hinge, 22)
    low = loft([(0, .25, -.38), (0, -.55, -.38), (0, -1.10, -.36), (0, -1.65, -.32), (0, -2.15, -.32), (0, -2.62, -.34), (0, -2.92, -.32), (0, -3.04, -.30)],
               [(.90, .16, .30), (.80, .15, .30), (.60, .15, .26), (.42, .14, .20), (.46, .14, .20), (.54, .15, .24), (.42, .14, .20), (.20, .10, .10)], 10, square=.78)
    jaw = F.skin(J(low, *both(hull([(.80, -.35, -.24), (1.04, -.05, -.26), (.98, .30, -.60), (.72, -.45, -.66), (.70, .2, -.72)]))), 300, .042, 1, True).paint(hide)
    jaw.c = [np.array(PALE if F.normal(q) @ H.to((0, -.4, -.9)) > .55 else c, float) for q, c in zip(jaw.q, jaw.c)]
    E.maw(jaw, H, E.tongue_way(22), MAW, .75, 9, 9)
    b.put("Jaw", jaw)
    b.part("JawFace", "Jaw", "face")
    rim = [(0, -3.04, -.22), (.38, -2.90, -.22), (.52, -2.60, -.22), (.44, -2.12, -.21), (.40, -1.66, -.21), (.58, -1.10, -.22), (.78, -.55, -.24), (.86, -.1, -.24)]
    g = curve(rim, 14)
    b.solid("JawFace", J(loft(np.vstack([g[::-1] * (-1, 1, 1), g[1:]]), fat(29), 5)), GUM)
    b.solid("JawFace", J(*X.teeth(rim, 14, (.44, .22), (.085, .06), .02, .10, 1)), BONE)
    b.solid("JawFace", J(*both(horn([(.30, -2.94, -.24), (.38, -3.02, .08), (.33, -2.96, .42)], .11, 5, 3, up=(0, 1, 0), full=.45), horn([(.44, -1.78, -.22), (.52, -1.80, .08), (.47, -1.78, .36)], .09, 5, 3, up=(0, 1, 0), full=.45))), BONE)
    b.solid("JawFace", J(loft([(0, -.1, -.22), (0, -.8, -.16), (0, -1.5, -.17), (0, -2.1, -.20)], [(.52, .08), (.46, .10), (.28, .09), (.10, .04)], 7)), (236, 96, 120))
    b.part("JawGlow", "Jaw", "glow", glow=GLOW)             # the whirl it carries in its throat
    b.solid("JawGlow", J(*[X.swirl((0, -.42, .16), (0, -1, .25), .08, .50, 230, .11, .05, a, 7, 0) for a in (0, 120, 240)]), GLOW)

    # ---- tail in two parts, high and flat like an oar
    p = curve([(.02, 2.15, 1.48), (.20, 3.10, 1.30), (.85, 4.25, 1.05), (1.95, 5.05, 1.05), (2.80, 5.05, 1.95), (3.05, 4.70, 3.05)], 14)
    w = [(np.interp(i, (0, 6, 14), (.86, .50, .10)), np.interp(i, (0, 6, 14), (.72, .56, .20))) for i in range(15)]
    for name, up, i0, i1 in (("Tail", "Body", 0, 7), ("Tail2", "Tail", 7, 14)):
        b.part(name, up, "part", "swish", tuple(p[i0]))
        b.part(name + "Glow", name, "glow", glow=GLOW)
        s = F.skin([blob(p[i0], (w[i0][0] * .96, w[i0][0] * .9, w[i0][1] * .96)), loft(p[i0:i1 + 1], w[i0:i1 + 1], 8, square=.85)], 170, .05).paint(hide)
        s.c = [np.array(LIME if F.normal(q)[2] < -.45 else c, float) for q, c in zip(s.q, s.c)]
        for i in range(i0 + 1, i1, 2):
            o, d, _ = F.along(p, i)
            s.mark([[(o + d * .14, d), (o - d * .14, -d)]], DEEP, **F.ROUND)
        b.put(name, s)
        up_ = [q + (0, 0, h[1]) for q, h in zip(p, w)]
        solid, light = G.split(G.crest(s, up_[i0 + (i0 > 0):i1 + 1], 4, 1.95 if i0 == 0 else 1.35, BLADE, "blade", rhythm=(1, .66, .85), lean=.6, rise=(1, .95, .8), wide=.34, light=GLOW), GLOW)
        b.put(name, solid, studs=False)
        b.put(name + "Glow", light, studs=False)
        if i0 == 0:
            side = G.crest(s, [q + (.6, 0, .2) for q in p[1:6]], 4, .62, BLADE, "blade", lean=.8)
            b.put(name, side, studs=False)

    # ---- the helm of a sunken ship round its tail, kelp and coral on its shoulders
    o, d, _ = F.along(p, 5)
    d = np.array(d) + (0, 0, -.25)
    d /= np.linalg.norm(d)
    x, y, _ = Y.axes(d, (0, 0, 1))
    b.part("Helm", "Tail", "part", "sway", tuple(o + y * .5))
    c = o + y * .12
    WOODY = X.shade((206, 142, 84), (150, 90, 54), (84, 46, 40))
    b.solid("Helm", [M.hoop(c, d, .98, .13, .11, 14, 30, 330, 1)], WOODY)
    for k in range(8):
        a = 2 * math.pi * k / 8 + .2
        u = x * math.sin(a) + y * math.cos(a)
        if k == 5:
            continue
        if c[2] + u[2] * 1.62 > .35:                        # no handle below its paws: it walks on them and not on the wheel
            b.solid("Helm", [loft([c + u * f for f in (1.06, 1.20, 1.40, 1.62)], [.06, .045, .09, .05], 5, d)], WOODY)
        b.put("Helm", G.place(G.rivet(.08), c + u * .98 + d * .11, d), G.place(G.rivet(.08), c + u * .98 - d * .11, -d), studs=False)
    b.solid("Helm", [M.hoop(c, d, .84, .035, .125, 14, 30, 330, 1)], (255, 200, 70))
    b.put("Body", G.moss(body, [(.95, -1.35, 2.7), (-.9, .9, 2.5)], .40, KELP), studs=False)
    b.put("Body", Y.tree(np.array((-.92, -1.15, 2.60)), (-.4, .1, 1), (0, 1, 0), .55, .13, 2, [(0, (170, 40, 80)), (1, (255, 110, 120))], [(0, (255, 214, 190)), (1, (255, 236, 214))], 40, seed=3), studs=False)

    b.part("Stars", "Body", "glow", "float", (0, 0, 3), GLOW)
    b.solid("Stars", [gem((x, y, z), (x, -.4, .3), 4, q, q * .28, .06, t) for x, y, z, q, t in ((1.7, .2, 3.1, .24, 10), (-1.9, 1.1, 3.0, .20, 0), (1.5, 2.6, 2.8, .16, 20), (-1.6, -.9, 3.4, .14, 0))], GLOW)
    b.spot("Mouth", H.at((0, -1.6, -.4)), "Head")
    b.spot("Ridge", (0, -1.7, 3.6), "Body")
    b.spot("Belly", (0, .3, .1), "Body")
    b.spot("TailTip", p[-1], "Tail2")
    from beasts import _fins
    return _fins.by_length(b, 17.6)
