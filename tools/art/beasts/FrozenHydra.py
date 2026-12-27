"""FrozenHydra (Divine): three heads out of one glacier. A heavy saurian of midnight ice, its hide cracked into panes from deep blue to white, a mint light
in the cracks. The middle head wears a crown of ice, the left one a frill, the right one a broken horn; a hunter's spear still stands in its back.
MOVE: 0 to .4 s all three necks draw back like bows; .5 s the left head (NeckL) strikes forward, jaw open; .9 s the right one (NeckR); 1.3 to 1.9 s the middle
one (Neck) rises to its full height and strikes last; 1.9 to 2.4 s they fall back into their sway, never two at the same time.
EFFECT: from MouthL at .5 s, MouthR at .9 s and Mouth at 1.3 s one beam of frost each (150, 255, 226, white core, square chips along it), each a little longer than
the last; where they meet the ground three walls of blocky ice grow; the cracks (BodyGlow) run bright from the tail to the heads before every shot."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, horn, hull, loft, mix, window
from beasts import _gear as G, _hair as H, _ice as I

NIGHT, DEEP, BLUE = (20, 26, 66), (28, 52, 132), (46, 104, 206)
SKY, PALE, WHITE = (118, 190, 246), (198, 234, 255), (250, 254, 255)
LIGHT = (140, 255, 222)
MAW = (92, 24, 92)
GLASS = [(0, DEEP), (.28, BLUE), (.52, SKY), (.76, PALE), (1, WHITE)]
IRON = [(0, (34, 44, 84)), (.5, (70, 90, 142)), (1, (140, 166, 214))]
SILVER = [(0, (60, 78, 120)), (.5, (140, 164, 204)), (1, (232, 244, 255))]


def hide(c, n):
    """dark ice, every facet a little different, frost where it looks up"""
    k = np.clip(.40 + .50 * n[:, 2] + .30 * (I.chance(n) - .5), 0, 1)
    return F.ramp([(0, NIGHT), (.38, DEEP), (.62, BLUE), (.80, SKY), (.90, PALE), (1, WHITE)], k)


def belly(c, n):
    return mix(PALE, SKY, np.clip(.4 - .6 * n[:, 2], 0, 1))


def leg(b, tag, hip, knee, hock, foot, r):
    up, low, claws = F.limb(hip, knee, hock, foot, r, (110, 190), top=(.2, .45), w=1.40, l=1.55, h=.58, toes=4, claw=1.3)
    b.leg(tag, hip, knee, up.paint(hide), low.paint(hide))
    b.solid("Shin" + tag, claws, lambda c, n: mix(SKY, WHITE, .5 + .5 * n[:, 2]))
    s, h, k = np.sign(hip[0]), np.array(hip, float), np.array(knee, float)
    # plates of ice like armour down the outer side
    ln = [[h * (1 - t) + k * t + (s * .5, y, 0) for y in (-.6, 0, .55)] for t in (.95, .55, .15)]
    b.put("Leg" + tag, G.scales(up, ln, k - h, .72, 3, GLASS, wide=.62, seed=3), studs=False)


def head(b, name, neck, P, K, yaw, tilt, gape, crown):
    """one head of the three -> (its own space, the place of its mouth)"""
    P, R = np.array(P, float), F.turn((0, 0, yaw)) @ F.turn((tilt, 0, 0))
    to = lambda v: R @ np.array(v, float)                                                                       # noqa: E731
    at = lambda p: to(np.array(p, float) * K) + P                                                               # noqa: E731
    h = lambda *q: [(s[0] * K @ R.T + P, s[1]) for s in q]                                                      # noqa: E731
    hinge = (0, -.30, -.20)
    j = lambda *q: h(*[F.move(s, rot=(gape, 0, 0), about=hinge) for s in q])                                    # noqa: E731
    b.part(name, neck, "part", "nod", tuple(at((0, .2, 0))))
    b.part(name + "Glow", name, "glow", glow=LIGHT)
    b.part(name + "Face", name, "face")
    brow = hull([(.08, -.62, .44), (.14, -.98, .42), (.62, -.60, .60), (.80, -.04, .72), (.66, -.40, .40), (.12, -.86, .28), (.38, -.10, .62)])
    cheek = hull([(.42, -.80, .0), (.72, -.30, .12), (.86, .16, -.06), (.62, -.28, -.36), (.38, -.45, -.12)])
    snout = hull([(.10, -1.50, .30), (.27, -1.52, .26), (.12, -1.78, .30), (.28, -1.72, .22), (.14, -1.86, .10), (.29, -1.78, .02)])
    skin = F.skin(h(hull([(.36, .50, .46), (.44, -.36, .54), (.62, .02, .20), (.60, -.46, .04), (.42, .42, -.28), (.42, -.55, -.20)], True),
                    hull([(.28, -.40, .46), (.19, -1.46, .26), (.27, -1.72, .16), (.31, -1.66, -.04), (.27, -1.62, -.15), (.18, -1.80, -.06), (.43, -.5, -.18)], True), *both(brow, cheek, snout)), 230, .045, 1).paint(hide)
    down = to((0, 0, -1))
    skin.c = [np.array(MAW, float) if F.normal(q) @ down > .55 and (q.mean(0) - P) @ to((0, -1, 0)) > .42 * K and (q.mean(0) - P) @ to((0, 0, 1)) < 0 else c for q, c in zip(skin.q, skin.c)]
    slit, sock = [(-.23, -.08), (-.13, .05), (.25, .18), (.28, .04), (.02, -.12)], [(-.32, -.12), (-.20, .13), (.32, .28), (.38, .02), (.05, -.21)]
    eyes = []
    for s in (1, -1):
        look, e = to((-.50 * s, .84, -.18)), at((.41 * s, -.74, .23))
        flat = lambda pts: [(x * s, z) for x, z in pts]                                                         # noqa: E731
        skin.mark([window(e, look, flat(sock), up=to((0, 0, 1)), deep=.8)], (12, 12, 36), False)
        eyes.append(skin.inlay([window(e, look, flat(slit), up=to((0, 0, 1)), deep=.8)], LIGHT, .04, False))
        b.put(name + "Glow", eyes[-1])
    b.put(name, skin)
    if name == "Head":
        for t, light in zip("LR", eyes):
            b.lid(t, light, NIGHT)
    b.solid(name + "Face", h(*both(horn([(.24, -1.60, -.08), (.26, -1.68, -.34), (.24, -1.60, -.56)], .088, 5, 3, up=(0, 1, 0), full=.5), *[horn([(.29 + .034 * i, -1.38 + .17 * i, -.12), (.29 + .034 * i, -1.38 + .17 * i, -.34)], .064, 4, 1, up=(0, 1, 0), full=0) for i in (0, 1.3, 2.6, 3.9)],
                                   horn([(.09, -1.76, -.05), (.09, -1.77, -.22)], .05, 4, 1, up=(0, 1, 0), full=0))), WHITE)
    b.part(name.replace("Head", "Jaw"), name, "part", "snap", tuple(at(hinge)))
    jaw = name.replace("Head", "Jaw")
    b.part(jaw + "Face", jaw, "face")
    b.part(jaw + "Glow", jaw, "glow", glow=LIGHT)
    low = F.skin(j(hull([(.40, -.16, -.17), (.36, -.28, -.50), (.22, -1.52, -.22), (.20, -1.60, -.36), (.14, -1.40, -.54), (.43, -.55, -.24)], True)), 90, .045, 1).paint(hide)
    up = R @ F.turn((gape, 0, 0)) @ np.array((0, 0, 1.0))
    low.c = [np.array(MAW, float) if F.normal(q) @ up > .8 else c for q, c in zip(low.q, low.c)]
    b.put(jaw, low)
    b.solid(jaw + "Face", j(*both(horn([(.15, -1.48, -.25), (.16, -1.53, -.04), (.14, -1.46, .14)], .075, 5, 3, up=(0, 1, 0), full=.5), *[horn([(.21 + .034 * i, -1.26 + .17 * i, -.24), (.21 + .034 * i, -1.26 + .17 * i, -.05)], .056, 4, 1, up=(0, 1, 0), full=0) for i in range(3)])), WHITE)
    b.solid(jaw + "Glow", j(loft([(0, -.22, -.12), (0, -.70, -.11), (0, -1.10, -.16), (0, -1.30, -.21)], [(.24, .09), (.21, .08), (.12, .05), (.04, .02)], 6)), LIGHT)
    # a beard of icicles: blades of three lengths, close together
    for i, (x, y, long) in enumerate(((0, -1.34, .70), (.17, -1.02, .50), (-.17, -1.02, .54))):
        p = j((np.array([(x, y, -.46)], float), []))[0][0][0]
        b.put(jaw, G.fin(p + (0, 0, .06), np.array((0, .12, -1.0)), to((1, 0, 0)), long * K, .10 * K, GLASS, thick=.7), studs=False)
    crown(b, name, at, to, K)
    # slates of ice over the back of the skull
    b.put(name, G.scales(skin, [[at((-.32, .52, z)), at((.32, .52, z))] for z in ((-.02, .30) if name != "Head" else (-.10, .14, .38))], to((0, .5, -1)), .50 * K, 3, GLASS, wide=.66, lift=16), studs=False)
    return at((0, -1.55, -.4))


def king(b, name, at, to, K):
    """a crown of cut ice: one tall blade, two pairs that open like a hand"""
    for x, y, lean, long, w in ((0, -.10, 0, 1.75, .30), (.34, .04, .34, 1.45, .25), (.58, .22, .80, 1.05, .20)):
        for s in ((1, -1) if x else (1,)):
            b.put(name, G.fin(at((x * s, y, .46)), to((lean * s, .42, 1.0)), to((0, 1, 0)), long * K, w * K, GLASS, "blade", thick=.62), studs=False)
    for s in (1, -1):
        b.put(name, G.horn([at((.56 * s, .22, .18)), at((1.08 * s, .56, .26)), at((1.36 * s, .98, .74)), at((1.30 * s, 1.20, 1.24))], .20 * K, GLASS, 4, up=to((0, 0, 1)), socket=DEEP), studs=False)
    b.solid(name + "Glow", [F.gem(at((0, -.62, .60)), to((0, -.75, .7)), 4, .26 * K, .11 * K, .10 * K)], LIGHT)


def frill(b, name, at, to, K):
    """a frill of ice that stands round the back of its head"""
    for i, a in enumerate(np.radians((-112, -70, -26, 26, 70, 112))):
        d = np.array((math.sin(a), .62, math.cos(a)))
        b.put(name, G.fin(at((math.sin(a) * .42, .20, .12 + math.cos(a) * .34)), to(d), to((-d[0] * .3, 1, 0)), (1.10, 1.40, 1.55, 1.55, 1.40, 1.10)[i] * K, .37 * K, GLASS, "plate", thick=.26), studs=False)
    b.put(name, G.horn([at((0, -1.40, .28)), at((0, -1.52, .60)), at((0, -1.40, .98))], .14 * K, GLASS, 0, up=to((0, -1, 0)), socket=DEEP), studs=False)


def broken(b, name, at, to, K):
    """two horns swept back, the left one snapped off, and a mane of blades down the nape"""
    for s in (1, -1):
        path = [at((.40 * s, .10, .46)), at((.78 * s, .60, .74)), at((.98 * s, 1.24, .84)), at((.94 * s, 1.84, 1.20))]
        b.put(name, G.horn(path, .23 * K, GLASS, 5, up=to((0, 0, 1)), socket=DEEP, broken=PALE if s > 0 else None), studs=False)
    for i in range(3):
        b.put(name, G.fin(at((0, -.05 + .30 * i, .56 - .06 * i)), to((0, .9, .8 - .1 * i)), to((0, 1, -.6)), (.80, .62, .74)[i] * K, .20 * K, GLASS, "plate", thick=.34), studs=False)


def build():
    b = F.Beast("FrozenHydra", "Divine", 8.6, 8.5)
    b.part("Body", None, "part", "breathe", (0, .4, 2.9))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    shape = [loft([(0, -1.95, 3.35), (0, -1.45, 3.10), (0, -.60, 2.95), (0, .50, 2.90), (0, 1.50, 2.80), (0, 2.40, 2.55)], [(1.05, .80, .85), (1.62, 1.12, 1.22), (1.74, 1.20, 1.30), (1.56, 1.10, 1.14), (1.20, .90, .90), (.80, .70, .66)], 9, square=.88),
             *both(blob((1.10, -1.30, 3.75), (.72, .82, .62)), blob((.98, 1.35, 2.95), (.66, .92, .80)))]
    core = F.skin(shape, 220, .07, 2, True)
    # panes of ice with a mint light in the cracks
    seeds = [(0, y, 4.3 - .12 * abs(y)) for y in (-1.5, -.3, .9, 1.95)] + [(0, y, 1.7) for y in (-1.0, .4, 1.8)] + [(0, 2.9, 2.5), (0, -2.4, 3.0)]
    for y, z in ((-1.55, 3.60), (-.45, 3.75), (.65, 3.60), (1.75, 3.2), (-1.0, 2.70), (.20, 2.70), (1.35, 2.5)):
        seeds += [(1.75, y, z), (-1.75, y, z)]
    pane = I.chance(np.array(seeds, float) * 1.7)
    b.put("Body", core.plates(seeds, lambda i, c, n: F.ramp([(0, NIGHT), (.25, DEEP), (.48, BLUE), (.68, SKY), (.84, PALE), (1, WHITE)], np.clip(.10 + .62 * pane[i] + .34 * n[2], 0, 1)), .12, .12, .75))
    b.put("BodyGlow", core)
    front, hind = ((.66, .84), .54, .44), ((.66, .92), .54, .40)
    leg(b, "FL", (1.42, -1.25, 2.95), (1.82, -1.05, 1.78), (1.78, -1.55, .84), (1.80, -1.95), front)
    leg(b, "FR", (-1.42, -1.25, 2.95), (-1.82, -.75, 1.78), (-1.78, -1.0, .84), (-1.80, -1.30), front)
    leg(b, "HL", (1.22, 1.45, 2.75), (1.62, 1.05, 1.66), (1.56, 1.98, .92), (1.60, 1.72), hind)
    leg(b, "HR", (-1.22, 1.45, 2.75), (-1.62, .85, 1.66), (-1.56, 1.68, .92), (-1.60, 1.36), hind)

    # ---- three necks, each with its own bow
    necks = {"Neck": ([(0, -1.35, 3.70), (0, -2.15, 4.65), (0, -1.75, 5.85), (0, -1.65, 7.00), (0, -2.35, 7.75)], .86, .50),
             "NeckL": ([(.95, -1.20, 3.60), (2.00, -1.95, 4.05), (2.45, -1.95, 5.05), (2.55, -2.35, 5.85), (2.75, -3.15, 6.15)], .72, .42),
             "NeckR": ([(-.95, -1.20, 3.60), (-2.10, -2.10, 3.60), (-2.75, -2.85, 4.05), (-2.75, -3.30, 4.75), (-2.70, -4.05, 4.80)], .72, .42)}
    for i, (name, (path, r0, r1)) in enumerate(necks.items()):
        c, r = curve(path, 9), np.linspace(r0, r1, 10)
        b.part(name, "Body", "part", ("nod", "wave", "wave")[i], tuple(c[1]))
        skin = F.skin([loft(c, [(q * .92, q) for q in r], 8, (0, 1, 0) if i == 0 else (0, .4, 1))], 130, .06).paint(hide)
        b.put(name, skin)
        for k in range(1, 9):                               # pale plates in front, blades of ice behind
            p, d, side = F.along(c, k)
            front_ = np.cross(side, d)
            front_ = front_ if front_ @ np.array((0, -1, -.35)) > 0 else -front_
            b.solid(name, F.scutes([p - d * .20, p + d * .24], [r[k] * .78] * 2, [r[k] * 1.0] * 2, lambda q, f=front_: f, .13), belly)
            q = (1.0, .62, .80)[k % 3] * (1.05 - .05 * k)
            if k % 3 != 2:
                b.put(name, G.fin(p - front_ * r[k] * .78, -front_ + d * .55, d, q * 1.20, .38 * q, GLASS, "plate", thick=.30), studs=False)
        at, d = c[3], c[4] - c[2]
        if i:                                               # each side neck still wears the silver collar it tore loose
            b.put(name, G.strap(skin, at, d, .42, IRON, SILVER, .12), G.chain([at + (0, -.35, -.55), at + (.10, -.55, -1.05), at + (.02, -.50, -1.55)], .34, SILVER), studs=False)
        else:
            b.put(name, G.neck_rings(skin, [c[2], c[3]], 3, .24, SILVER, .12), studs=False)
    mouth = head(b, "Head", "Neck", (0, -2.50, 7.95), 1.42, 0, 12, 26, king)
    left = head(b, "HeadL", "NeckL", (2.80, -3.35, 6.25), 1.14, 14, 8, 30, frill)
    right = head(b, "HeadR", "NeckR", (-2.70, -4.25, 4.85), 1.14, -12, 4, 18, broken)

    # ---- back: a ridge of glacier, a spear, snow
    b.put("Body", G.crest(core, [(0, -.9, 4.2), (0, .5, 4.0), (0, 2.3, 3.2)], 5, 1.7, GLASS, "plate", wide=.44, lean=.45, thick=.36), studs=False)
    for x, y, z, big, seed in ((1.20, -.35, 4.05, 1.65, 2), (-1.20, -.10, 4.0, 1.95, 5)):
        ice, shine = G.split(G.crystals((x, y, z), (x * .55, .35, 1), big, GLASS, 5, light=LIGHT, seed=seed), LIGHT)
        b.put("Body", ice, studs=False)
        b.put("BodyGlow", shine, studs=False)
    b.put("Body", G.spear((.52, .75, 3.95), (-.35, .30, -1), 3.0, wrap=(206, 36, 54)), studs=False)

    # ---- tail: panes that end in a club of crystals
    b.part("Tail", "Body", "part", "swish", (0, 2.30, 2.55))
    b.part("Tail2", "Tail", "part", "swish", (.75, 4.75, 1.35))
    c = curve([(0, 2.05, 2.62), (0, 3.20, 2.05), (.30, 4.30, 1.45), (1.05, 5.30, 1.20), (2.00, 5.85, 1.45), (2.65, 5.85, 2.05)], 14)
    w = np.linspace(.74, .20, 15)
    cut = 8
    b.put("Tail", F.skin([loft(c[:cut + 1], [(q * 1.05, q) for q in w[:cut + 1]], 8)], 120, .06).paint(hide))
    b.put("Tail2", F.skin([blob(c[cut], (w[cut] * .97,) * 3), loft(c[cut:], [(q * 1.05, q) for q in w[cut:]], 8)], 90, .05).paint(hide))
    for i in (1, 3, 5, 8, 11):
        p, d, side = F.along(c, i)
        up = np.cross(side, d)
        up = up if up[2] > 0 else -up
        q = (1.0, .58, .78)[i % 3] * (1.2 - .045 * i)
        b.put("Tail" if i < cut else "Tail2", G.fin(p + up * w[i] * .75, up + d * .55, d, q, .30 * q, GLASS, "plate", thick=.30), studs=False)
    club, shine = G.split(G.crystals(c[-1], c[-1] - c[-3], 1.35, GLASS, 6, spread=62, light=LIGHT, seed=4), LIGHT)
    b.part("Tail2Glow", "Tail2", "glow", glow=LIGHT)
    b.put("Tail2", club, studs=False)
    b.put("Tail2Glow", shine, studs=False)
    b.spot("Mouth", mouth, "Head")
    b.spot("MouthL", left, "HeadL")
    b.spot("MouthR", right, "HeadR")
    b.spot("Back", (0, .4, 4.6), "Body")
    b.spot("TailTip", c[-1], "Tail2")
    return b
