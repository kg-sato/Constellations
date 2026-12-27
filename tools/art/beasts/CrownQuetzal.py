"""CrownQuetzal (Supreme): Quetzalcoatl, the feathered serpent. An ivory snake that climbs the air in a spiral round nothing, emerald feathers all along its
back, a wheel of plumes round its face like a second sun, a floating crown of gold, wide emerald wings and a tail of five long green plumes.
MOVE: 2.5 s. 0 to .4 s it draws together (all parts of the tail bend in by 12 degrees); .4 to 1.4 s it screws itself upward by half its height, one full
turn about its own axis, WingL and WingR beat twice; 1.4 to 1.9 s it hangs at the top, wings and Ruff wide open, Jaw open; 1.9 to 2.5 s it glides down.
EFFECT: while it rises, twelve feathers of light (gold 255, 210, 84 and emerald 60, 230, 150) peel off from TailTip and stay in the air as a spiral stair; at
the top a sun with sixteen rays opens behind Crown for .5 s, then the feathers tip over and sail down one after the other."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, horn, hull, loft, mix, ramp, window
from beasts import _gear as G
from beasts import _hair as H
from beasts import _mech as M
from beasts import _s14_tree as Y
from beasts import _s7_face as E

IVORY, PEARL, SHADOW = (240, 242, 226), (255, 255, 250), (142, 172, 172)
JADE, MINT, FOREST, NIGHT = (22, 176, 112), (126, 240, 178), (8, 92, 76), (8, 46, 52)
GOLDEN = (255, 206, 90)
LIGHT = (255, 210, 84)
WING = [(0, (240, 246, 226)), (.30, (150, 240, 190)), (.62, JADE), (.86, FOREST), (.88, GOLDEN), (1, (255, 236, 150))]
COVER = [(0, FOREST), (.5, JADE), (1, MINT)]
PLUME = [(0, NIGHT), (.35, FOREST), (.75, JADE), (1, MINT)]
SCALE = [(0, FOREST), (.55, JADE), (1, (190, 255, 214))]
SUNNY = [(0, (190, 60, 34)), (.40, (240, 120, 40)), (.75, GOLDEN), (1, (255, 246, 200))]
hide = Y.shade(PEARL, IVORY, SHADOW, .7, .9)
gold = lambda c, n: mix((206, 134, 40), (255, 234, 140), np.clip(.45 + .6 * n[:, 2], 0, 1))                    # noqa: E731


def build():
    b = F.Beast("CrownQuetzal", "Supreme", 8.0, 12.0)
    # the line from the neck down to the end of the tail, and which way its back looks at each place
    pts = [(0, -1.75, 9.05), (0, -1.45, 8.35), (0, -.70, 7.45), (0, .35, 6.75), (-.10, 1.35, 6.05), (-.05, 2.15, 5.15), (.75, 2.15, 4.10), (1.85, 1.05, 3.40), (1.85, -.55, 2.75), (.45, -1.45, 2.10), (-1.15, -.95, 1.55),
           (-1.95, .45, 1.25), (-1.45, 1.95, 1.20), (-.10, 2.75, 1.45), (1.30, 2.90, 1.95)]
    N = 42
    line = curve(pts, N)
    t = np.gradient(line, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    tn = np.linspace(0, 1, N + 1)
    w = np.interp(tn, [.26, .46], [0, 1])[:, None]          # above, the back looks behind; in the coil it looks up and outward
    back = np.array((0, 1, .1)) * (1 - w) + (np.array((0, 0, 1.0)) + (line - (0, .6, 0)) * (.22, .22, 0)) * w
    back -= t * np.sum(back * t, axis=1, keepdims=True)
    back /= np.linalg.norm(back, axis=1, keepdims=True)
    side = np.cross(t, back)
    fat = np.interp(tn, [0, .10, .24, .36, .55, .80, 1], [.58, .60, .92, .84, .74, .52, .20])
    cuts = (0, 7, 15, 22, 30, 37, N)                        # neck | body | four pieces of tail
    names = ("Neck", "Body", "Tail", "Tail2", "Tail3", "Tail4")
    ups = {"Neck": "Body", "Tail": "Body", "Tail2": "Tail", "Tail3": "Tail2", "Tail4": "Tail3"}
    b.part("Body", None, "part", "hover", tuple(line[11]))
    for name, i0, i1 in zip(names, cuts, cuts[1:]):
        if name != "Body":
            b.part(name, ups[name], "part", "nod" if name == "Neck" else "swim", tuple(line[i1 if name == "Neck" else i0]))
        a, z = max(i0, 0), i1
        path = line[a:z + 1:1 if z - a < 8 else 1]
        rad = [(r, r * .96) for r in fat[a:z + 1]]
        shapes = [loft(path, rad, 8, tuple(back[a]), phase=.5), blob(line[a], (fat[a] * .97,) * 3)] + ([blob(line[z], (fat[z] * .97,) * 3)] if name in ("Neck", "Body") else [])
        s = F.skin(shapes, 190 if name == "Body" else 140, .06, 1).paint(hide)
        b.put(name, s)
        # the belly: broad gold scutes; the back: three rows of feathers that lie over each other like tiles
        idx = range(a, z)
        for i in idx:
            p, q = line[i], line[min(i + 1, N)]
            r = fat[i]
            if i % 2 == 0 and i > 1:
                c = (p + q) / 2 - back[i] * r * .90
                b.solid(name, [hull([c + side[i] * x * r * .62 + t[i] * y * .27 - back[i] * h for x, y, h in ((-1, -1, -.10), (1, -1, -.10), (-1, 1, -.06), (1, 1, -.06), (-.7, -1, .08), (.7, -1, .08), (-.7, .7, .15), (.7, .7, .15))])], gold)
            if i > 0:
                k = 1.08 - .38 * tn[i]
                for e, long, wide in ((0, 1.05, .34), (-.88, .90, .31), (.88, .90, .31)) if i % 2 else ((-.44, .95, .32), (.44, .95, .32)):
                    o = H.unit(back[i] * math.cos(e * 1.25) + side[i] * math.sin(e * 1.25))
                    root = p + o * r * .93
                    b.put(name, H.feather(root, t[i] + o * .30, long * k * (1.25 if e == 0 else 1), wide * k, SCALE, o, .05, 0, 0, 1.0 if i % 4 == 1 else .90, .30, "covert"), studs=False)
    # gold bands with a stone of jade round the coils, a sun stone on the breast
    for i, part in ((25, "Tail2"), (33, "Tail3")):
        g = G.neck_rings(F.bare([loft(line[i - 2:i + 3], [(r, r) for r in fat[i - 2:i + 3]], 8, tuple(back[i]))]), [line[i] - t[i] * .16, line[i] + t[i] * .16], 2, .20, G.GOLD, .12)
        b.put(part, g, studs=False)
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    c, look = line[9] - back[9] * (fat[9] + .12), -back[9]
    up = -t[9]
    b.solid("Body", [M.plate(c, look, up, [(math.sin(a) * .80, math.cos(a) * .80) for a in np.radians(np.arange(0, 360, 30))], .16, .86, .3), *[F.hull([c + (np.cross(up, look) * math.sin(a + d) + up * math.cos(a + d)) * q + look * h for d, q, h in ((-.17, .74, -.05), (.17, .74, -.05), (0, 1.12, .0), (0, .78, .14))]) for a in np.radians(np.arange(0, 360, 45))]], gold)
    b.solid("Body", [M.plate(c + look * .12, look, up, [(math.sin(a) * .54, math.cos(a) * .54) for a in np.radians(np.arange(0, 360, 45))], .08, .9, .1)], (18, 140, 116))
    b.solid("BodyGlow", [F.gem(c + look * .24, look, 8, .42, .22, .12)], LIGHT)

    # ---- head: a long serpent's face, gold trims, teeth, a green mask
    f = E.Frame((0, -1.95, 9.25), 1.62, (12, 0, 0))
    b.part("Head", "Neck", "part", "nod", tuple(f.at((0, .2, -.15))))
    skull = hull([(.34, .46, .42), (.42, -.30, .52), (.60, .05, .16), (.58, -.45, .06), (.42, .44, -.26), (.44, -.52, -.20)], True)
    snout = hull([(.26, -.42, .42), (.17, -1.35, .22), (.26, -1.55, .30), (.30, -1.60, .02), (.28, -1.52, -.12), (.14, -1.78, .16), (.14, -1.74, -.08), (.44, -.5, -.18), (.46, -.5, .10)], True)
    curl = hull([(.05, -1.45, .28), (.20, -1.50, .30), (.10, -1.82, .52), (.05, -1.62, .60), (.15, -1.80, .20), (.05, -1.86, .22)], True)      # the nose turns up, as on the old temples
    brow = hull([(.10, -.62, .44), (.14, -.90, .38), (.56, -.60, .58), (.74, -.10, .76), (.64, -.38, .40), (.14, -.82, .28), (.34, -.10, .60)])
    cheek = hull([(.40, -.74, .0), (.66, -.30, .10), (.74, .10, -.10), (.60, -.30, -.32), (.36, -.4, -.12)])
    head = F.skin(f(skull, snout, curl, *both(brow, cheek)), 380, .04, 1, True).paint(hide)
    E.maw(head, f, (0, 0, -1), (186, 40, 66), .55)
    head.mark([window(f.at((0, -.4, .5)), f.to((0, 0, -1)), p, up=(0, 1, 0), deep=1.4, size=f.k) for p in ([(-.30, .8), (.30, .8), (.26, .0), (.10, -.70), (0, -1.05), (-.10, -.70), (-.26, .0)],)], JADE, False, facing=(0, 0, 1), least=.05)
    head.mark([window(f.at((.5, -.5, .1)), f.to((-.80, .58, 0)), [(-.62, -.06), (-.20, .16), (.42, .26), (.52, -.10), (.10, -.22)], size=f.k, deep=.8)], FOREST)
    E.eyes(b, head, f, (.44, -.66, .20), (-.50, .85, -.14), NIGHT, LIGHT, JADE, 1.08, deep=.8)
    behind = f.at((0, .12, 0))[1]
    head.c = [np.array(JADE if F.normal(q)[2] > -.2 else FOREST, float) if q.mean(0)[1] > behind else col for q, col in zip(head.q, head.c)]
    b.put("Head", head)
    for x, z in ((-.24, .10), (.24, .10), (0, .34)):         # feathers over the back of its skull
        b.put("Head", H.feather(f.at((x, .36, z)), f.to((x * .8, .55, -1)), 1.25, .36, SCALE, f.to((0, 1, .4)), .12, thick=.3, shape="covert"), studs=False)
    lip = [f.at(q) for q in ((.30, -1.62, .02), (.36, -1.20, -.06), (.47, -.75, -.10), (.62, -.30, -.10))]
    b.solid("Head", F.both(loft(curve(lip, 5), [(.05, .10)] * 6, 5, (0, 0, 1))), gold)      # a gold lip
    b.solid("Head", f(*both(hull([(.10, -1.70, .26), (.22, -1.62, .28), (.12, -1.78, .14), (.24, -1.70, .12), (.16, -1.56, .20)]))), NIGHT)
    g = G.horn([f.at(q) for q in ((.40, .02, .56), (.70, .50, .84), (.86, 1.10, .86), (.78, 1.62, 1.14))], .16 * f.k, [(0, (160, 90, 30)), (.5, GOLDEN), (1, (255, 250, 214))], 5, socket=JADE)
    b.put("Head", g, H.mirror(g), studs=False)
    b.part("HeadFace", "Head", "face")
    WHITE = (255, 253, 240)
    b.solid("HeadFace", f(*both(horn([(.22, -1.55, -.06), (.25, -1.64, -.32), (.22, -1.56, -.60)], .085, 5, 3, up=(0, 1, 0), full=.45), horn([(.36, -1.02, -.10), (.39, -1.06, -.28), (.37, -1.0, -.44)], .065, 5, 2, up=(0, 1, 0), full=.4)), *E.row((.30, -1.36, -.10), (.46, -.62, -.12), 7, (.17, .13), .05), *E.row((.06, -1.74, -.05), (.13, -1.70, -.05), 1, (.2, .2), .05)), WHITE)
    hinge = (0, -.26, -.20)
    b.part("Jaw", "Head", "part", "snap", tuple(f.at(hinge)))
    J = f.open(hinge, 30)
    jaw = F.skin(J(hull([(.42, -.16, -.18), (.36, -.26, -.44), (.28, -1.42, -.20), (.22, -1.46, -.34), (.10, -1.54, -.22), (.12, -1.32, -.46), (.42, -.55, -.24)], True)), 130, .04, 1, True).paint(hide)
    E.maw(jaw, f, E.tongue_way(30), (186, 40, 66), .75, 9, 9)
    b.put("Jaw", jaw)
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", J(*both(horn([(.18, -1.40, -.22), (.19, -1.46, -.02), (.18, -1.38, .14)], .07, 5, 3, up=(0, 1, 0), full=.45)), *E.row((.26, -1.22, -.22), (.38, -.62, -.22), 5, (.15, .11), .05, 1)), WHITE)
    b.solid("JawFace", J(loft([(0, -.30, -.16), (0, -.90, -.12), (0, -1.40, -.12), (0, -1.75, .02)], [(.15, .05), (.13, .05), (.08, .04), (.05, .02)], 6), *both(loft([(.02, -1.68, -.01), (.10, -1.95, .10), (.16, -2.12, .04)], [.035, .03, .01], 4))), (240, 60, 90))
    b.spot("Mouth", f.at((0, -1.3, -.4)), "Jaw")

    # ---- the wheel of plumes behind the face: long green ones, short sun-coloured ones before them
    b.part("Ruff", "Neck", "part", "ruffle", tuple(f.at((0, .25, .0))))
    ax = f.to((0, -1, -.05))
    o = f.at((0, .30, .10))
    zz = H.unit(np.array((0, 0, 1)) - ax * ax[2])
    xx = np.cross(zz, ax)
    for n, r0, long, wide, col, tilt, y, eye in ((15, .55, 2.75, .40, PLUME, .42, .16, True), (14, .62, 1.55, .32, SUNNY, .20, .0, False)):
        for i in range(n):
            a = 2 * math.pi * (i + (0 if eye else .5)) / n
            d = xx * math.sin(a) + zz * math.cos(a)
            ln = long * (1.0 if i % 2 == 0 else .84) * (1 if d[2] > -.5 else .82)
            b.put("Ruff", H.feather(o + d * r0 - ax * y, d - ax * tilt, ln, wide, col, ax, -.10, 0, 7, 1.0 if i % 2 else .92, .16), studs=False)
    b.part("RuffGlow", "Ruff", "glow", glow=LIGHT)
    for i in range(0, 15):                                  # an eye of light on each long plume
        a = 2 * math.pi * i / 15
        d = H.unit(xx * math.sin(a) + zz * math.cos(a) - ax * .42)
        ln = 2.75 * (1.0 if i % 2 == 0 else .84) * (1 if d[2] > -.45 else .82)
        p = o + (xx * math.sin(a) + zz * math.cos(a)) * .55 - ax * .16 + d * ln * .80 + ax * (.02 + .10 * ln * .64)
        b.solid("RuffGlow", [F.gem(p, ax, 2, .24, .13, .10, -math.degrees(a) if True else 0)], LIGHT)

    # ---- the crown floats over its head, seven plumes stand in it
    b.part("Crown", "Head", "part", "float", tuple(f.at((0, -.1, .9))))
    b.part("CrownGlow", "Crown", "glow", glow=LIGHT)
    c = f.at((0, -.12, .98))
    cr, gem = G.split(G.place(G.crown(.66, .72, G.GOLD, (24, 190, 130), 5), c, f.to((0, -1, 0)), f.to((0, .10, 1))), LIGHT)
    b.put("Crown", cr, studs=False)
    for i, x in enumerate((0, -.36, .36, -.70, .70)):
        root = c + np.array((x * .55, .18, .15))
        top = root + np.array((x * 1.9, .35, 2.35 - abs(x) * .75))
        b.put("Crown", H.streamer([root, root * .5 + top * .5 + (x * .1, -.05, .1), top], .21, [(0, NIGHT), (.4, FOREST), (.75, JADE), (1, MINT)], up=(0, -1, .1), eye=None), studs=False)
        k = root * .22 + top * .78 + (x * .02, -.08, .02)
        b.solid("CrownGlow", [F.gem(k, (0, -1, .1), 2, .22, .12, .10)], LIGHT)
    b.spot("Crown", c + (0, 0, .6), "Crown")

    # ---- wings, high and wide
    w = H.wing((.62, .30, 6.95), 6.1, WING, COVER, fold=.06, lift=34, pitch=48, sweep_=8, size=1, chord=1.30, lead=[(0, (200, 110, 30)), (1, GOLDEN)], under=[(0, JADE), (.6, MINT), (1, (236, 255, 236))], seed=5)
    for tag, m, s in (("L", lambda q: q, 1), ("R", H.mirror, -1)):
        b.part("Wing" + tag, "Body", "part", "flap", (.62 * s, .30, 6.95))
        b.put("Wing" + tag, m(w["arm"]), m(w["hand"]), studs=False)
        b.spot("Wing" + tag, w["tip"] * (s, 1, 1), "Wing" + tag)

    # ---- five long plumes at the end of the tail
    e = line[-1]
    b.part("Plumes", "Tail4", "part", "stream", tuple(e))
    b.part("PlumesGlow", "Plumes", "glow", glow=LIGHT)
    for i, (dx, dz, long) in enumerate(((0, 0, 1.0), (-.50, .55, .86), (.45, -.35, .84), (-.9, 1.05, .68), (.75, -.62, .66))):
        p = [e - t[-1] * .15, e + np.array((1.3 + dx * .3, .15, .55 + dz * .5)) * long, e + np.array((2.5 + dx * .8, -.45, 1.7 + dz * 1.0)) * long, e + np.array((3.2 + dx * 1.3, -1.35, 3.1 + dz * 1.3)) * long]
        b.put("Plumes", H.streamer(p, .34, [(0, FOREST), (.45, JADE), (.85, MINT), (1, (220, 255, 230))], up=(-.3, -1, .4)), studs=False)
        q = F.curve(p, 9)[7]
        b.solid("PlumesGlow", [F.gem(q, (-.3, -1, .4), 2, .30, .18, .14, 30)], LIGHT)
    b.spot("TailTip", e + (2.6, -.6, 2.0), "Plumes")
    b.part("Feathers", "Body", "glow", "orbit", (0, .4, 5.0), LIGHT)       # feathers of light that circle it
    for i, (a, q, h) in enumerate(((.5, 3.1, 4.4), (1.8, 2.9, 7.9), (3.1, 3.2, 3.0), (4.3, 3.0, 5.9), (5.5, 3.3, 2.2))):
        c = np.array((math.sin(a) * q, .4 + math.cos(a) * q, h))
        b.put("Feathers", H.feather(c, (math.cos(a), -math.sin(a), .5), .85, .15, SUNNY, (math.sin(a), math.cos(a), .2), .15), studs=False)
    return b
