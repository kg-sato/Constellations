"""EmberWyrm (Eternal): the black fire dragon. It stands upright on two legs in the ring of its own serpent's tail and wears its burning wings like a
cloak: two horned peaks beside the neck, skins of fire that fall to the ground and part over a molten belly. A crown of seven horns.
MOVE: it bows its head and pulls the wings shut in front of it (0 to 0.6 s), holds, glowing brighter (0.6 to 0.9 s), then throws both wings wide open and
the head up with a roar (0.9 to 1.5 s), beats them once (1.5 to 2.0 s) and lets them sink back round its body (2.0 to 2.5 s).
EFFECT: while shut, embers are drawn in to Heart; at the throw a storm of embers (255, 230, 90 to 255, 90, 30, blocky, of three sizes) bursts out of Heart,
WingL and WingR and whirls round it once with the rune stones, over a ring of low flames on the ground along its tail; a short breath of fire from Mouth; TailTip burns higher."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _hair as Hr  # noqa: E402
import _s7_face as E  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, curve, flip, horn, hull, loft, mix, ramp  # noqa: E402

HIDE, TOP, DEEP = (52, 30, 44), (104, 64, 84), (24, 12, 22)
CHAR, BONE = (70, 38, 48), (255, 236, 206)
FIRE, HOT = (255, 104, 26), (255, 230, 90)
SKIN = [(0, (70, 14, 30)), (.22, (150, 24, 32)), (.48, (228, 58, 28)), (.74, (255, 132, 30)), (1, (255, 212, 80))]
TIP = [(0, (44, 26, 36)), (.55, (70, 34, 44)), (.80, (214, 66, 30)), (1, (255, 204, 84))]


def hide(c, n):
    return mix(mix(HIDE, TOP, np.clip(n[:, 2], 0, 1) * .8), DEEP, np.clip(-n[:, 2], 0, 1) * .8)


def plate(c, n):
    return mix(CHAR, (150, 92, 96), np.clip(n[:, 2] * .8 + .1, 0, 1))


def horny(c, n):
    return mix((36, 20, 32), (122, 70, 82), np.clip(n[:, 2] * .8 + .25, 0, 1))


def burnt(root, long):
    """horns and claws of char that still glow at the tip"""
    root = np.array(root, float)
    return lambda c, n: ramp(TIP, np.linalg.norm(c - root, axis=1) / long)


def leg(b, tag, hip, knee, hock, foot):
    up, low, claws = F.limb(hip, knee, hock, foot, ((.56, .82), .46, .36), (160, 260), top=(.2, .4), w=1.18, l=1.5, h=.46, toes=4, claw=1.35)
    b.leg(tag, hip, knee, up.paint(hide), low.paint(hide))
    b.solid("Shin" + tag, claws, BONE)
    h, k_, s = np.array(hip, float), np.array(knee, float), np.sign(hip[0])
    b.solid("Leg" + tag, E.scales(up, [[h * (1 - t) + k_ * t + (s * x, y, 0) for t in (0, .5, .95)] for x, y in ((.2, -.7), (.5, -.35), (.55, .15))], k_ - h, (.42, .36, .28), 4, False), horny)
    k, w = np.array(knee, float), np.array(hock, float)
    b.solid("Shin" + tag, [horn([w + (0, .16, 0), w + (0, .46, .10), w + (0, .72, .42)], .17, 4, 3, up=(1, 0, 0), full=.4)], burnt(w, .9))
    d = (w - k) / np.linalg.norm(w - k)
    f = np.array((0, -1, 0)) + d * d[1]
    f /= np.linalg.norm(f)
    for i in range(2):
        c, a = k * (.86 - .42 * i) + w * (.14 + .42 * i) + f * .30, .46 - .07 * i
        b.solid("Shin" + tag, [hull([c + (x * a, 0, 0) + d * y * a + f * z for x, y, z in ((-.9, -.8, -.1), (.9, -.8, -.1), (-.6, -.6, .16), (.6, -.6, .16), (0, 1.0, .12), (-.7, .4, -.1), (.7, .4, -.1), (0, -1.1, .22))])], plate)


def wing(b, tag, s):
    b.part("Wing" + tag, "Body", "part", "flap", (.62 * s, .35, 4.75))
    b.part("Wing" + tag + "Face", "Wing" + tag, "face")
    b.part("Wing" + tag + "Glow", "Wing" + tag, "glow", glow=HOT)
    m = (lambda q: q) if s > 0 else flip
    root, elbow, wrist = (.50, .40, 4.75), (1.75, 1.10, 4.75), (2.05, .10, 7.35)
    tips = [[wrist, (2.05, -1.15, 5.3), (1.28, -2.05, 3.0), (.72, -2.15, 1.05)], [wrist, (2.62, -.85, 5.1), (2.55, -1.60, 2.8), (2.05, -2.05, .75)],
            [wrist, (2.95, .05, 5.0), (3.15, -.25, 2.7), (2.95, -.55, .62)], [wrist, (2.75, .95, 5.0), (2.95, 1.25, 2.8), (2.75, 1.25, .75)]]
    inner = [elbow, (1.75, 1.75, 3.7), (1.70, 2.15, 2.5), (1.55, 2.30, 1.35)]
    webs = [(tips[0], tips[1]), (tips[1], tips[2]), (tips[2], tips[3]), (tips[3], [wrist, (1.95, 1.25, 5.2), *inner[1:]])]
    for i, (a, c) in enumerate(webs):
        shape, grid, n = F.web(a, c, sag=.17, billow=(-.10, -.08, -.08, -.05)[i], rows=6, thick=.07)
        out = n if n @ (grid[3, 2] - (0, 0, grid[3, 2][2])) > 0 else -n
        far = np.linalg.norm(grid[-1] - grid[0].mean(0), axis=1).max()
        o = grid[0].mean(0) * (s, 1, 1)
        b.put("Wing" + tag, F.bare([m(shape)]).paint(lambda p, q: ramp(SKIN, np.linalg.norm(p - o, axis=1) / far * 1.02)), studs=False)
        # the skin burns: veins of light rise from the hem, a flame stands in every bay of it
        for u, high in ((1, .52), (2, .72), (3, .46)):
            foot_, top_ = grid[6, u], grid[6, u] + (grid[2, u] - grid[6, u]) * high
            mid, side = (foot_ + top_) / 2, np.cross(top_ - foot_, out)
            side /= np.linalg.norm(side)
            w = .15 if u == 2 else .10
            b.solid("Wing" + tag + "Glow", [m(hull([p + out * e for p in (foot_ - side * w * .4, foot_ + side * w * .4, mid - side * w, mid + side * w * .8, top_) for e in (-.10, .10)]))], HOT)
    arm = F.skin([m(loft(curve([root, (1.15, .85, 4.60), elbow], 3), [.40, .38, .32, .34], 7)), m(loft([elbow, (2.0, .70, 6.0), wrist], [.33, .25, .28], 7, (0, 1, 0)))], 170, .05, 1)
    b.put("Wing" + tag, arm.paint(hide))
    for t in tips:
        c = curve(t, 6)
        b.solid("Wing" + tag, [m(loft(c, [.17, .16, .14, .12, .10, .08, .05], 5, (0, 1, 0)))], hide)
        e, d = c[-1], (c[-1] - c[-2]) / np.linalg.norm(c[-1] - c[-2])
        b.solid("Wing" + tag, [m(horn([e - d * .10, e + d * .22, e + d * .42], .10, 4, 2, up=(0, 1, 0), full=.3))], BONE)
    w = np.array(wrist)
    grow = lambda q: q if s > 0 else Hr.mirror(q)                                                              # noqa: E731
    peak = [w - (0, 0, .15), w + (.18, .10, .75), w + (-.10, -.10, 1.45), w + (-.50, -.45, 1.95)]
    b.put("Wing" + tag, grow(G.horn(peak, .27, TIP, 4, keel=.45, upto=.5, socket=HIDE)), studs=False)
    for path, r in (([w, w + (.55, .25, .45), w + (.80, .45, 1.10)], .18), ([w, w + (.05, -.45, .30), w + (-.15, -.85, .75)], .16)):
        b.put("Wing" + tag, grow(G.claw(path, r, TIP)), studs=False)


def build():
    b = F.Beast("EmberWyrm", "Eternal", 8.0, 12.0)

    # ---- body: upright, a molten belly behind bars of black plate
    b.part("Body", None, "part", "breathe", (0, .4, 3.0))
    b.part("BodyGlow", "Body", "glow", glow=FIRE)
    line = curve([(0, .95, 1.75), (0, .55, 2.5), (0, .25, 3.4), (0, .0, 4.3), (0, -.25, 5.05)], 6)
    r = [(.80, .78), (.96, .84), (.94, .80), (1.06, .90), (1.24, 1.0), (1.18, .92), (.88, .76)]
    body = F.skin([loft(line, r, 8, (0, 1, 0), square=.86), *both(blob((.74, .05, 4.55), (.56, .70, .62)), blob((.48, .55, 2.35), (.46, .74, .66)))], 330, .055, 2, True).paint(hide)
    b.put("Body", body)
    side = lambda x, y: [line[i] + (x * r[i][0], y * r[i][1], 0) for i in range(1, 7)]                          # noqa: E731
    b.solid("Body", E.scales(body, [side(.35, 1.0), side(.75, .75), side(1.0, .1)], (0, .1, -1), (.56, .46, .34), 6), horny)
    front = [line[i] + np.array((0, -1, 0)) * r[i][1] * .80 for i in range(7)]
    b.solid("BodyGlow", [loft(front, [(w * .74, .30) for w in (.66, .86, .88, 1.0, 1.14, 1.08, .82)], 8, (0, 1, 0))], FIRE)
    for i in range(7):                                      # bars of plate with the fire between them
        g = 6 * (np.array((i + .06, i + .76)) / 7)
        a, c = (np.array([np.interp(q, range(7), line[:, k]) for k in range(3)]) for q in g)
        wide, deep = (np.interp(g.mean(), range(7), [q[k] for q in r]) for k in (0, 1))
        b.solid("Body", F.scutes([a, c], [wide * .72] * 2, [deep * .98 + .08] * 2, lambda j: (0, -1, 0), .14), plate)
    ridge = [line[i] + (0, r[i][1], 0) for i in range(6, 0, -1)]
    b.put("Body", G.crest(body, ridge, 6, 1.75, TIP, "blade", lean=.40, chevron=.3), studs=False)

    leg(b, "L", (.72, .55, 2.35), (1.05, -.35, 1.62), (1.02, .55, .84), (1.05, -.15))
    leg(b, "R", (-.72, .55, 2.35), (-1.05, -.15, 1.58), (-1.02, .85, .86), (-1.05, .20))

    # ---- neck, an S that carries the head forward over the cloak
    n_ = curve([(0, -.10, 4.75), (0, -.40, 5.65), (0, -.15, 6.60), (0, -.30, 7.55), (0, -.95, 8.20)], 8)
    t = np.linspace(.80, .50, 9)
    over = F.Skin([], [])
    for name, up, i0, i1, rise in (("Neck", "Body", 0, 4, (.88, .94, 1.0)), ("Neck2", "Neck", 4, 8, (.7, .78, .85))):       # two pieces, so that it bends
        b.part(name, up, "part", "nod", tuple(n_[i0] if i0 else (0, -.2, 4.95)))
        b.part(name + "Glow", name, "glow", glow=FIRE)
        neck = F.skin([*([blob(n_[i0], (t[i0] * .93,) * 3)] if i0 else []), loft(n_[i0:i1 + 1], [(q * .95, q) for q in t[i0:i1 + 1]], 8, (0, 1, 0))], 130, .05).paint(hide)
        b.put(name, neck)
        b.solid(name, E.scales(neck, [[p + (x, y, 0) for p in n_[i0:i1]] for x, y in ((.35, .55), (.62, .15))], (0, .1, -1), (.46, .34), 4), horny)
        b.solid(name + "Glow", [loft([n_[i] + np.array((0, -.62, -.18 * i / 8)) * t[i] for i in range(i0, i1 + 1)], [(q * .64, q * .52) for q in t[i0:i1 + 1]], 8, (0, 1, 0))], FIRE)
        bars = [q for i in range(i0, i1) for q in F.scutes([n_[i] + (n_[i + 1] - n_[i]) * .12, n_[i] + (n_[i + 1] - n_[i]) * .72], [t[i] * .60] * 2, [t[i] * 1.10] * 2, lambda j: (0, -1, -.25), .10)]
        b.solid(name, bars, plate)
        b.put(name, G.crest(neck, [n_[i] + (0, t[i], 0) for i in range(min(i1, 7), max(i0, 0), -1)], 4 if i0 else 3, 1.50, TIP, "blade", lean=.40, rise=rise, chevron=.3), studs=False)
        over = over + neck + F.bare(bars)
    # the hoard it wears: heavy gold rings round the neck, bands on the horns
    rings, gem = G.split(G.neck_rings(over, [n_[1], n_[2] * .5 + n_[1] * .5, n_[2]], 3, .24, thick=.13, light=HOT), HOT)
    b.put("Neck", rings, studs=False)
    b.part("NeckGlow2", "Neck", "glow", glow=HOT)
    b.put("NeckGlow2", gem, studs=False)

    # ---- head, looking down on you
    H = E.Frame((0, -1.10, 8.35), 1.42, (13, 0, 0))
    b.part("Head", "Neck2", "part", "nod", tuple(H.at((0, .2, -.05))))
    skull = hull([(.36, .48, .46), (.44, -.36, .56), (.62, .02, .20), (.60, -.46, .04), (.42, .42, -.26), (.42, -.55, -.20)], True)
    muzzle = hull([(.30, -.40, .46), (.20, -1.45, .26), (.27, -1.72, .20), (.31, -1.66, -.02), (.29, -1.62, -.15), (.20, -1.80, -.04), (.43, -.5, -.18)], True)
    ridge = hull([(.14, -.36, .68), (.09, -1.20, .42), (.19, -1.1, .22), (.25, -.36, .42)], True)
    brow = hull([(.10, -.68, .46), (.16, -.98, .44), (.62, -.60, .60), (.82, -.06, .82), (.66, -.40, .42), (.14, -.88, .30), (.38, -.10, .66)])
    cheek = hull([(.42, -.76, .0), (.74, -.28, .12), (.88, .20, -.06), (.64, -.26, -.36), (.38, -.4, -.12)])
    snout = hull([(.10, -1.46, .28), (.27, -1.52, .26), (.12, -1.74, .36), (.27, -1.70, .28), (.14, -1.84, .14), (.29, -1.78, .08)])
    head = F.skin(H(skull, muzzle, ridge, *both(brow, cheek, snout)), 480, .04, 1, True).paint(hide)
    E.maw(head, H, (0, 0, -1), (160, 34, 24), .55)
    E.eyes(b, head, H, (.41, -.72, .23), (-.52, .83, -.18), (14, 4, 10), HOT, DEEP)
    b.put("HeadGlow", *[head.inlay(F.stroke(H.at((.6, -.2, 0)), H.to((-.95, .3, 0)), p, w, deep=.8), HOT, .028) for p, w in (([(-.46, .10), (-.16, -.06), (.08, .02), (.34, -.16)], (.03, .09, .08, .02)), ([(-.12, -.08), (-.02, -.26), (.10, -.32)], (.08, .07, .02)))])
    b.solid("HeadGlow", H(*both(hull([(.13, -1.76, .26), (.23, -1.72, .24), (.15, -1.85, .14), (.25, -1.80, .13), (.18, -1.66, .18)]))), HOT)
    b.put("Head", head)
    crown = [((.0, -.02, .60), (0, .30, 1.05), (0, .20, 1.55), .17), ((.34, .16, .48), (1.05, .66, .98), (1.20, .86, 1.95), (.66, .62, 2.80), .30), ((.52, .18, .20), (1.24, .74, .24), (1.66, 1.10, .80), (1.62, 1.12, 1.50), .21), ((.58, .10, -.08), (1.02, .30, -.36), (1.20, .02, -.72), .15)]
    for i, (*path_, w) in enumerate(crown):                 # a great pair that closes like a crown over the head, a pair outside it, tusks at the cheeks
        path_, w = [H.at(q) for q in path_], w * H.k
        q = G.horn(path_, w, TIP, (0, 6, 4, 0)[i], keel=.40, upto=.62, socket=HIDE)
        if i == 1:
            band, gem = G.split(G.cuffs(path_, w, (.20, .31), .07, G.GOLD, keel=.40, light=HOT), HOT)
            q = Hr.join([q, band])
            b.put("HeadGlow", gem, Hr.mirror(gem), studs=False)
        b.put("Head", *([q] if i == 0 else [q, Hr.mirror(q)]), studs=False)
    b.part("HeadFace", "Head", "face")
    b.solid("HeadFace", H(*both(horn([(.24, -1.60, -.08), (.26, -1.68, -.32), (.24, -1.60, -.52)], .08, 5, 3, up=(0, 1, 0), full=.45)), *E.row((.30, -1.38, -.13), (.43, -.62, -.13), 6, (.28, .18), .062), *E.row((.09, -1.75, -.05), (.09, -1.75, -.05), 1, (.20, .2), .05)), BONE)
    hinge = (0, -.28, -.20)
    b.part("Jaw", "Head", "part", "snap", tuple(H.at(hinge)))
    J = H.open(hinge, 27)
    jaw = F.skin(J(hull([(.40, -.16, -.17), (.36, -.28, -.48), (.22, -1.52, -.22), (.20, -1.60, -.36), (.14, -1.40, -.54), (.43, -.55, -.24)], True)), 150, .04, 1, True).paint(hide)
    E.maw(jaw, H, E.tongue_way(27), (160, 34, 24), .8, 9, 9)
    b.put("Jaw", jaw)
    b.solid("Jaw", J(*both(horn([(.26, -.66, -.44), (.36, -.54, -.72), (.40, -.24, -.98)], .11, 4, 3, up=(1, 0, 0), full=.4)), horn([(0, -1.34, -.46), (0, -1.42, -.78), (0, -1.22, -1.10)], .13, 4, 3, up=(1, 0, 0), full=.4)), burnt(H.at((0, -.9, -.6)), 1.4))
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", J(*both(horn([(.15, -1.48, -.25), (.16, -1.53, -.06), (.14, -1.46, .10)], .07, 5, 3, up=(0, 1, 0), full=.45)), *E.row((.21, -1.26, -.24), (.34, -.62, -.22), 5, (.24, .16), .056, 1)), BONE)
    b.part("JawGlow", "Jaw", "glow", glow=HOT)
    b.solid("JawGlow", J(loft([(0, -.26, -.15), (0, -.76, -.13), (0, -1.18, -.18), (0, -1.36, -.22)], [(.22, .07), (.20, .07), (.12, .05), (.04, .02)], 6)), HOT)

    # ---- the serpent's tail lies round it in a ring and lifts its burning end in front
    path = curve([(0, .85, 1.85), (-.15, 2.15, 1.10), (-1.45, 3.25, .58), (-3.05, 2.55, .50), (-3.95, .75, .46), (-3.45, -1.25, .42), (-1.95, -2.75, .40), (-.15, -3.25, .42), (1.35, -3.00, .72), (1.95, -2.95, 1.60)], 18)
    w = np.interp(np.arange(19), [0, 4, 11, 18], [.78, .56, .42, .17])
    top = path + np.c_[np.zeros((19, 2)), w]
    for i, (i0, i1, n, high) in enumerate(((0, 4, 2, 1.45), (4, 8, 4, 1.38), (8, 12, 4, 1.25), (12, 15, 3, 1.05), (15, 18, 3, .80))):        # five pieces: it goes in waves over the ground
        name = "Coil%s" % (i + 1 if i else "")
        b.part(name, "Coil%s" % (i if i > 1 else "") if i else "Body", "part", "slither", tuple(path[i0]) if i else (0, 1.0, 1.75))
        s = F.skin([*([blob(path[i0], (w[i0] * .97,) * 3)] if i else []), loft(path[i0:i1 + 1], [(q, q * .95) for q in w[i0:i1 + 1]], 8)], 105, .05).paint(hide)
        b.put(name, s)
        b.put(name, G.crest(s, top[max(i0, 2):min(i1, 17) + 1], n, high, TIP, "blade", lean=.45, rise=(1, .96, .92), chevron=.3), studs=False)
    b.part("Coil5Face", "Coil5", "face")
    b.part("Coil5Glow", "Coil5", "glow", glow=HOT)
    e, d, side = F.along(path, 18)
    shells, hearts = E.flame(e - d * .25, d, side, 2.3, .50, .20, 2)
    b.solid("Coil5Face", shells, E.tone(e, 2.2))
    b.solid("Coil5Glow", hearts, HOT)

    stone, glow = G.split(G.runes((0, 0, 5.6), 3.8, 4, .78, [(0, (40, 24, 34)), (1, (120, 78, 88))], HOT, up=.35, seed=3), HOT)
    b.part("Runes", "Body", "part", "orbit", (0, 0, 5.6))      # stones with burning runes go round it
    b.part("RunesGlow", "Runes", "glow", glow=HOT)
    b.put("Runes", stone, studs=False)
    b.put("RunesGlow", glow, studs=False)

    wing(b, "L", 1)
    wing(b, "R", -1)
    b.spot("Mouth", H.at((0, -1.5, -.45)), "Jaw")
    b.spot("Heart", (0, -1.15, 4.0), "Body")
    b.spot("WingL", (2.6, -1.2, 3.0), "WingL")
    b.spot("WingR", (-2.6, -1.2, 3.0), "WingR")
    b.spot("TailTip", e + d * .9, "Coil5")
    return b
