"""SapdropGecko (Celestial): the amber drake of the great tree. A blue gecko that rears up on its bent hind legs as if a trunk stood before it, one
padded hand in the air; a sac of glowing sap swells under its jaw, sap runs from the cracks in its back, and its tail is a toothed leaf with veins of light.
MOVE: 2.2 s. 0 to .5 s it swells: Dewlap grows by a fifth, Head goes back 15 degrees, ArmFR spreads its hand; .5 to .8 s Tail and Leaf snap forward over its
head like a whip (70 degrees); .8 to 1.3 s it slams both hands on the ground and hisses, Jaw open; 1.3 to 2.2 s it climbs back into its stance.
EFFECT: amber (255, 206, 84). At the snap seven drops of light fly from TailTip in a fan, land round it and stand there as small glowing amber stones
for a second; a warm pulse runs down through Dewlap; at the slam a flat ring of sap spreads from Ground, 1.5 times its length across."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, horn, hull, loft, mix, ramp, window
from beasts import _gear as G
from beasts import _hair as H
from beasts import _s14_tree as Y
from beasts import _s7_face as E

BLUE, SKY, NAVY, INK = (34, 134, 232), (92, 198, 255), (18, 54, 142), (14, 26, 74)
CREAM, SAND = (255, 238, 204), (226, 178, 118)
LIGHT = (255, 206, 84)
AMBER = [(0, (150, 62, 14)), (.45, (232, 132, 24)), (1, (255, 206, 96))]
HORN = [(0, INK), (.45, (30, 82, 176)), (.72, (236, 140, 30)), (1, (255, 226, 130))]
FIN = [(0, NAVY), (.45, BLUE), (.80, SKY), (1, CREAM)]
AUTUMN = [(0, NAVY), (.30, BLUE), (.44, (60, 190, 214)), (.60, (255, 176, 44)), (1, (255, 226, 130))]
hide = Y.shade(SKY, BLUE, NAVY)
cream = lambda c, n: mix(SAND, CREAM, np.clip(.55 + .6 * n[:, 2] - .3 * n[:, 1], 0, 1))                       # noqa: E731


def hand(at, way, up, size, spread=66):
    """a gecko's foot: five toes that end in broad pads -> (flesh, pads, claws). way = where the middle toe points, up = the back of the hand"""
    d, n = H.unit(way), np.array(up, float)
    n = H.unit(n - d * (n @ d))
    s, at = np.cross(d, n), np.array(at, float)
    flesh, pads, claws = [blob(at, (.36 * size, .36 * size, .24 * size))], [], []
    for i in range(5):
        a = math.radians((i - 2) * spread / 1.6)
        t = d * math.cos(a) + s * math.sin(a)
        w = np.cross(t, n)
        ln = size * (1.0 if i == 2 else .94 if i in (1, 3) else .80)
        e = at + t * ln
        flesh.append(loft([at, at + t * ln * .5 + n * .10 * size, e + n * .06 * size], [.17 * size, .15 * size, .15 * size], 6, n))
        flesh.append(hull([e + t * x * size + w * y * size + n * z * size for x, y in ((-.24, .15), (-.24, -.15), (.02, .27), (.02, -.27), (.26, .16), (.26, -.16)) for z in (-.10, .12)]))
        pads.append(hull([e + t * x * size + w * y * size + n * z * size for x, y in ((-.18, .13), (-.18, -.13), (.02, .22), (.02, -.22), (.22, .13), (.22, -.13)) for z in (-.17, -.02)]))
        claws.append(G.claw([e + t * .18 * size + n * .08 * size, e + t * .44 * size + n * .14 * size, e + t * .60 * size - n * .12 * size], .085 * size, [(0, INK), (1, CREAM)]))
    return flesh, pads, claws


def leg(b, tag, hip, knee, ankle, foot, r, way=(0, -1, 0), up=(0, 0, 1), size=.92):
    h, k, a = (np.array(p, float) for p in (hip, knee, ankle))
    flesh, pads, claws = hand(foot, way, up, size)
    top = F.skin([loft([h - (k - h) * .15, h, h * .5 + k * .5, k, k + (k - h) * .08], [(r[0] * .7, r[0] * .8), (r[0], r[0] * 1.2), (r[0] * .84, r[0]), r[1], r[1] * .6], 8, (0, -1, .2))], 130).paint(hide)
    low = F.skin([blob(k, (r[1] * .95,) * 3), loft([k, k * .5 + a * .5, a, np.array(foot) * .8 + a * .2], [r[1] * .95, r[2] * 1.2, r[2], r[2] * .95], 8, (0, -1, .2)), *flesh], 235, .04, 1).paint(hide)
    mid = h * .5 + k * .5
    s = np.sign(h[0])
    for q, z in ((.40, .0), (-.02, .5)):                    # dark saddles over the limb
        top.mark([window(h * (1 - z) + mid * z, (0, 0, -1) if abs(k[2] - h[2]) < 1.2 else (-s, 0, 0), [(-.7, .16), (.7, .22), (.55, -.10), (-.5, -.16)], up=(0, 1, 0) if abs(k[2] - h[2]) < 1.2 else (0, 0, 1), deep=1.2)], NAVY, False, least=.1)
    b.leg(tag, hip, knee, top, low)
    b.solid("Shin" + tag, pads, cream)
    b.put("Shin" + tag, *claws, studs=False)
    d = H.unit(k - h)
    b.put("Leg" + tag, G.fin(k - d * .18 + (0, 0, .10), (s * .55, .75, .55), (0, 1, .2), .78, .20, HORN), studs=False)
    # a bracelet with a stone of amber
    m = k * .30 + a * .70
    ring, gem = G.split(G.belt(low, m, a - k, .24, [(0, (74, 42, 30)), (1, (150, 92, 50))], G.GOLD, gem=LIGHT, light=LIGHT, jewels=(180,) if tag[0] == "F" else (), buckle=0), LIGHT) if tag[0] == "F" else (None, None)
    if ring:
        b.put("Shin" + tag, ring, studs=False)
        b.part("Shin" + tag + "Glow", "Shin" + tag, "glow", None, tuple(knee), LIGHT)
        b.put("Shin" + tag + "Glow", gem, studs=False)


def drip(body, x, y, z, long, wide):
    """sap that runs down the flank and ends in a drop: windows seen from the side"""
    look = (-1, 0, 0)
    at = (x, y, z)
    return [window(at, look, [(-wide * .5, .5), (wide * .5, .5), (wide * .34, -long * .55), (-wide * .34, -long * .55)], deep=1.5),
            window(at, look, [(-wide * .34, -long * .55), (wide * .34, -long * .55), (wide * .72, -long * .86), (wide * .3, -long), (-wide * .3, -long), (-wide * .72, -long * .86)], deep=1.5)]


def build():
    b = F.Beast("SapdropGecko", "Celestial", 7.8, 9.5)
    b.part("Body", None, "part", "breathe", (0, .4, 2.4))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    line = curve([(0, 2.45, 1.75), (0, 1.55, 1.95), (0, .5, 2.35), (0, -.5, 3.0), (0, -1.22, 3.85), (0, -1.62, 4.70), (0, -1.78, 5.25)], 9)
    side, upw, low_ = (np.interp(np.linspace(0, 1, 10), [0, .18, .40, .62, .80, 1], v) for v in ([.58, 1.0, 1.02, 1.22, 1.0, .74], [.52, .66, .72, .80, .72, .60], [.46, .60, .84, .90, .74, .60]))
    body = F.skin([loft(line, list(zip(side, upw, low_)), 8, square=.88), *both(blob((.78, -.75, 3.45), (.52, .74, .70), (-30, 0, 0)), blob((.66, 1.60, 2.0), (.56, .76, .60)))], 330, .055, 2, True).paint(hide)
    for y, z, q in ((1.75, 2.3, .34), (.85, 2.7, .38), (-.05, 3.3, .36), (-.85, 4.2, .30)):       # navy saddles between the streams of sap
        body.mark([window((0, y, z), (-1, 0, 0), [(-q, .9), (q, .9), (q * .55, -.25), (0, -.75), (-q * .6, -.2)], roll=-28)], NAVY, **F.ROUND)
    streams = []
    for y, z, long, wide in ((.92, 2.55, .80, .26), (.40, 2.90, 1.12, .32), (-.14, 3.25, .95, .26)):
        streams += drip(body, 0, y, z, long, wide)
    b.put("BodyGlow", body.inlay(streams, LIGHT, .06, facing=(1, 0, .15), least=-.05))
    b.put("Body", body)
    front = lambda i: (0, -1, -.35) if i < 3 else (0, -.7, -1)                                                 # noqa: E731
    belly = line[8:0:-1]
    b.solid("Body", F.scutes(belly, side[8:0:-1] * .66, low_[8:0:-1] * .80, front, .14), cream)
    # the ridge: blades of bark blue with amber tips, clusters of amber where the sap broke out
    ridge = [p + (0, .30 * u, u * .82) for p, u in zip(line[8:0:-1], upw[8:0:-1])]
    b.put("Body", G.crest(body, ridge, 8, 1.40, HORN, "blade", lean=.5, rise=(.75, 1, .6), chevron=.3), studs=False)
    for i, (p, w, q, n) in enumerate((((.62, -.25, 3.70), (.62, .35, 1), 1.45, 4), ((-.66, .75, 2.95), (-.65, .4, 1), 1.35, 4))):
        at, _ = H.Comb(body).near(p)
        rock, hot = G.split(G.crystals(at - np.array(w) * .08, w, q, AMBER, n, 48, bed=(96, 54, 34), light=LIGHT, wide=.21, seed=3 + i), LIGHT)
        b.put("Body", rock, studs=False)
        b.put("BodyGlow", hot, studs=False)
    # a vine wound round the chest with one flower of the tree
    b.put("Body", G.strap(body, (0, -.86, 3.62), (0, -.62, .78), .20, Y.LEAF, None, .10), studs=False)
    for a, q in ((112, .40), (-74, .34)):
        p, o = G.spot(body, (0, -.86, 3.62), (0, -.62, .78), a)
        pet, hot = Y.blossom(p + o * .10, o, q, [(0, (255, 150, 60)), (.5, (255, 232, 190)), (1, (255, 252, 240))], LIGHT, roll=a)
        b.put("Body", pet, studs=False)
        b.put("BodyGlow", hot, studs=False)

    # ---- legs: three hold, the right hand reaches for the bark
    leg(b, "FL", (.98, -.95, 3.45), (2.20, -1.05, 2.85), (2.30, -1.75, .85), (2.36, -2.0, .24), (.44, .36, .28), (.18, -1, 0))
    leg(b, "FR", (-.98, -.95, 3.45), (-2.25, -1.15, 3.35), (-2.62, -2.30, 4.35), (-2.66, -2.50, 4.86), (.44, .36, .27), (-.14, -.30, 1), (0, 1, .3))
    leg(b, "HL", (.78, 1.65, 1.95), (2.05, .75, 2.30), (2.25, 1.60, .78), (2.42, 1.35, .24), (.52, .42, .30), (.30, -1, 0), size=1.0)
    leg(b, "HR", (-.78, 1.65, 1.95), (-2.05, 1.05, 2.25), (-2.30, 2.05, .78), (-2.48, 1.85, .24), (.52, .42, .30), (-.42, -1, 0), size=1.0)

    # ---- head: broad and blunt, eyes in towers
    f = E.Frame((0, -1.98, 5.42), 1.55, (6, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(f.at((0, .15, -.1))))
    skull = hull([(.46, .55, .34), (.58, -.20, .42), (.92, .08, .08), (.84, -.50, .02), (.56, .55, -.26), (.60, -.50, -.18)], True)
    snout = hull([(.50, -.42, .38), (.42, -1.00, .30), (.66, -.80, .06), (.52, -1.18, .16), (.50, -1.16, -.10), (.68, -.80, -.15), (.20, -1.34, .16), (.20, -1.32, -.12)], True)
    tower = hull([(.36, -.10, .50), (.40, -.66, .50), (.50, -.86, .30), (.80, -.62, .36), (.92, -.20, .40), (.66, .10, .46), (.52, -.36, .72), (.70, -.30, .66), (.86, -.40, .10), (.60, -.80, .06)])
    brow = hull([(.26, -.66, .54), (.30, -.92, .46), (.66, -.78, .62), (.98, -.34, .74), (1.04, .10, .82), (.84, -.20, .54), (.40, -.40, .62)])
    jowl = hull([(.60, -.70, .0), (.98, -.24, .06), (1.08, .20, -.10), (.80, -.30, -.32), (.50, -.4, -.12)])
    head = F.skin(f(skull, snout, *both(tower, brow, jowl)), 330, .042, 1, True).paint(hide)
    E.maw(head, f, (0, 0, -1), (150, 40, 40), .55)
    head.mark([window(f.at((0, -.55, .4)), f.to((0, 0, -1)), p, up=(0, 1, 0), deep=1.4, size=f.k) for p in ([(-.12, .95), (.12, .95), (.07, -.45), (0, -.62), (-.07, -.45)],)], NAVY, False, facing=(0, 0, 1), least=.1)
    head.mark(F.stroke(f.at((.8, -.3, -.02)), f.to((-.95, .3, 0)), [(-.70, .00), (-.20, -.10), (.34, .04)], (.05, .16, .24), size=f.k, deep=.9), NAVY)
    look = f.to((-.72, .68, -.10))                          # two halves of light: the dark gap between them is the slit of its pupil
    eye = [[(-.045, .20), (-.05, -.21), (-.17, -.16), (-.25, -.02), (-.20, .11)], [(.045, .23), (.05, -.20), (.17, -.12), (.24, .04), (.19, .20)]]
    at = f.at((.74, -.60, .34))
    head.mark([window(at, look, [(-.34, -.04), (-.24, .20), (.24, .32), (.34, .06), (.20, -.24), (-.18, -.28)], deep=.8, size=1.25)], INK)
    b.part("HeadGlow", "Head", "glow", glow=LIGHT)
    shine = head.inlay([window(at, look, p, deep=.8, size=1.25) for p in eye], LIGHT, .05)
    b.put("HeadGlow", shine)
    for s in "LR":
        b.lid(s, shine, NAVY)
    b.put("Head", head)
    b.solid("Head", f(*both(hull([(.14, -1.32, .20), (.26, -1.26, .22), (.15, -1.36, .10), (.27, -1.31, .10), (.20, -1.22, .15)]))), INK)
    for path, r, k in (([(.50, .02, .60), (.72, .56, 1.02), (.80, 1.20, 1.14), (.70, 1.80, 1.50)], .20, 5), ([(.86, .14, .34), (1.18, .52, .52), (1.34, 1.04, .46), (1.30, 1.46, .72)], .15, 4)):
        g = G.horn([f.at(q) for q in path], r * f.k, HORN, k, socket=NAVY)
        b.put("Head", g, H.mirror(g), studs=False)
    fan = [G.fin(f.at((.90, .16 + .10 * i, .10 - .22 * i)), f.to((1, .50 + .1 * i, .16 - .52 * i)), f.to((0, .3, -1)), (1.10 - .16 * i) * 1.3, .36, FIN, edge=LIGHT) for i in range(3)]        # the frill behind the jaw
    b.put("Head", *fan, *[H.mirror(q) for q in fan], studs=False)
    b.part("HeadFace", "Head", "face")
    b.solid("HeadFace", f(*both(horn([(.40, -1.14, -.08), (.42, -1.20, -.26), (.40, -1.14, -.42)], .075, 5, 3, up=(0, 1, 0), full=.45)), *E.row((.54, -1.02, -.12), (.80, -.38, -.14), 7, (.20, .14), .06), *E.row((.09, -1.29, -.09), (.29, -1.26, -.09), 2, (.15, .17), .055)), CREAM)
    hinge = (0, -.14, -.20)
    b.part("Jaw", "Head", "part", "snap", tuple(f.at(hinge)))
    J = f.open(hinge, 24)
    jaw = F.skin(J(hull([(.74, -.08, -.18), (.66, -.16, -.46), (.70, -.76, -.20), (.48, -1.14, -.22), (.42, -1.10, -.40), (.16, -1.26, -.24), (.32, -.84, -.54)], True)), 150, .045, 1, True).paint(hide)
    E.maw(jaw, f, E.tongue_way(24), (150, 40, 40), .7, 9, 9)
    b.put("Jaw", jaw)
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", J(*E.row((.44, -1.0, -.24), (.66, -.42, -.20), 5, (.17, .12), .055, 1), *both(horn([(.30, -1.14, -.24), (.32, -1.18, -.08), (.29, -1.12, .04)], .065, 5, 3, up=(0, 1, 0), full=.45))), CREAM)
    b.solid("JawFace", J(loft([(0, -.20, -.16), (0, -.60, -.12), (0, -.98, -.17), (0, -1.12, -.22)], [(.40, .07), (.36, .07), (.22, .05), (.08, .02)], 6)), (255, 140, 110))

    # ---- the sac of sap: dark amber in ribs, panes of light between them
    b.part("Dewlap", "Head", "part", "breathe", tuple(f.at((0, -.4, -.5))))
    b.part("DewlapGlow", "Dewlap", "glow", glow=LIGHT)
    mids = curve([(0, -2.55, 4.90), (0, -2.75, 4.35), (0, -2.72, 3.65), (0, -2.45, 2.95), (0, -2.18, 2.45)], 8)
    wide = np.interp(np.linspace(0, 1, 9), [0, .22, .50, .78, 1], [.40, .86, 1.04, .72, .16])
    deep = np.interp(np.linspace(0, 1, 9), [0, .22, .50, .78, 1], [.34, .66, .82, .62, .14])
    sac = F.bare([loft(mids, list(zip(wide, deep)), 12, (0, 1, 0), 0)])
    sac.paint(lambda c, n: ramp(AMBER, np.clip(.15 + (4.9 - c[:, 2]) / 3.4, 0, 1)) * (1 + .10 * n[:, 2:]))
    rib = lambda a, k=1.0: [p + ((w * k) * math.sin(a), -(d * k) * math.cos(a), 0) for p, w, d in zip(mids, wide, deep)]        # noqa: E731
    turns = np.radians((-112, -72, -32, 32, 72, 112))
    panes = []
    for i, (a, z) in enumerate(zip(turns, turns[1:])):
        g = min(.16 * (z - a), .12)
        for j0, j1 in ((1, 3), (3, 5), (5, 7)):             # three panes between two ribs, cut like glass
            u, v, m = rib(a + g, 1.0), rib(z - g, 1.0), rib((a + z) / 2, 1.0)
            o = [u[j0] * .82 + u[j0 + 1] * .18, v[j0] * .82 + v[j0 + 1] * .18, v[j0 + 1], v[j1] * .82 + v[j1 - 1] * .18, u[j1] * .82 + u[j1 - 1] * .18, u[j0 + 1]]
            c = np.mean(o, 0)
            n = H.unit(c - (mids[j0 + 1] + (0, .2, 0)))
            panes.append(hull([p - n * .10 for p in o] + [c + (p - c) * .82 + n * .09 for p in o] + [m[j0 + 1] + n * .11]))
    b.put("Dewlap", sac, studs=False)
    b.solid("DewlapGlow", panes, LIGHT)
    b.solid("Dewlap", [loft(rib(a, 1.05), [.05, .085, .10, .11, .11, .11, .10, .085, .06], 5, (0, 1, .1)) for a in turns], Y.shade(SKY, BLUE, NAVY))
    b.solid("Dewlap", [Y.drop(mids[-1] + (0, 0, .16), .24, .72)], lambda c, n: ramp(AMBER, np.clip(.5 + .5 * n[:, 2], 0, 1)))

    # ---- tail: a strong curve, then a toothed leaf that stands over the back
    b.part("Tail", "Body", "part", "swish", (0, 2.2, 1.85))
    path = curve([(0, 2.1, 1.85), (0, 3.15, 1.40), (0, 4.20, 1.45), (0, 4.95, 2.30), (0, 5.05, 3.55), (0, 4.75, 4.65)], 10)
    w = np.interp(np.arange(11), [0, 3, 10], [.62, .50, .20])
    tail = F.skin([loft(path, [(q * 1.1, q) for q in w], 8)], 190, .05).paint(hide)
    for i in (2, 4, 6, 8):
        p, t, _ = F.along(path, i)
        tail.mark([[(p + t * .20, t), (p - t * .20, -t), ((9, 0, 0), (1, 0, 0)), ((-9, 0, 0), (-1, 0, 0))]], NAVY, False, **{k: v for k, v in F.ROUND.items() if k != "sides"})
    b.put("Tail", tail)
    b.part("TailGlow", "Tail", "glow", glow=LIGHT)
    for i, long in ((3, .95), (5, .80), (7, .62)):
        p, t, _ = F.along(path, i)
        g = [G.fin(p + (w[i] * .85, 0, 0), np.array((.9, 0, 0)) + t * .75, t, long, .26, FIN)]
        b.put("Tail", *g, *[H.mirror(q) for q in g], studs=False)
    b.part("Leaf", "Tail", "part", "sway", tuple(path[-1]))
    b.part("LeafGlow", "Leaf", "glow", glow=LIGHT)
    top = path[-1]
    for root, way, long, wide_, veins in ((top + (0, .05, -.15), (0, -.30, 1), 3.9, 1.32, 4), (top + (.05, .10, -.25), (.95, .10, .62), 1.7, .52, 2), (top + (-.05, .10, -.25), (-.95, .10, .62), 1.7, .52, 2)):
        g, v = Y.leaf(root, way, (0, -1, -.1), long, wide_, AUTUMN, fold=.26, curl=-.10, teeth=.26, veins=veins, vein=.075, rows=9 if veins > 2 else 6, thick=.07)
        b.put("Leaf", g, studs=False)
        b.put("LeafGlow", v, studs=False)
    tip = top + H.unit((0, -.30, 1)) * 3.7
    b.part("Drops", "Leaf", "glow", "orbit", tuple(tip - (0, 0, .8)), LIGHT)        # drops that circle the leaf
    b.solid("Drops", [Y.drop(tip + (math.sin(a) * q, math.cos(a) * q, h), r, r * 2.6) for a, q, h, r in ((.4, 1.5, -.3, .17), (2.4, 1.35, -1.2, .13), (4.5, 1.45, .25, .11))], LIGHT)

    b.spot("Mouth", f.at((0, -1.1, -.35)), "Jaw")
    b.spot("Dewlap", mids[4] + (0, -1.0, 0), "Dewlap")
    b.spot("TailTip", tip, "Leaf")
    b.spot("HandR", (-2.66, -2.9, 5.2), "ShinFR")
    b.spot("Ground", (0, -1.0, .05), "Body")
    return b
