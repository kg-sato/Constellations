"""SpiralNautilus (Eternal): the titan that carries a galaxy. A ribbed spiral shell as tall as a house, cream with burning stripes, a line of light winding into its bright
middle; a rim of gold, blades along its back, coral and the spear of a hunter who came too close. Under an armoured hood two narrow eyes, a beak in a wreath of
hooked arms and two long arms with blades.
MOVE: it draws head and arms into the shell and the hood shuts like a door (0 to 0.5 s), the shell rolls back once round its own middle (0.5 to 1.2 s), then it
shoots out again, all arms spread, the two long arms strike (1.2 to 1.5 s), and it floats back (1.5 to 2.2 s).
EFFECT: while it rolls the line of light runs along the spiral into HubL and HubR and throws off small stars (255, 214, 90) in the shape of a galaxy with two arms; a jet of
cream and orange blocks leaves Jet; when it shoots out a flat ring of light jumps from the golden rim (Rim)."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _hair as H_  # noqa: E402
import _mech  # noqa: E402
import _s10_abyss as X  # noqa: E402
import _s7_face as E  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, curve, gem, hull, loft, mix  # noqa: E402

CREAM, MILK, SAND = (250, 232, 204), (255, 250, 238), (206, 166, 144)
FLAME, AMBER, RUST = (238, 98, 46), (255, 164, 84), (150, 48, 46)
FLESH, VIOLET, NIGHT = (22, 104, 124), (70, 178, 184), (12, 44, 66)
GOLD, SUN, BRASS = (255, 194, 66), (255, 232, 146), (186, 112, 38)
GLOW = (255, 214, 90)
HOOK = [(0, RUST), (.45, AMBER), (1, (255, 248, 226))]

flesh = X.shade(VIOLET, FLESH, NIGHT)
gold = X.shade(SUN, GOLD, BRASS)
Q, R, GROW, END, TURNS = np.array((0, 1.50, 5.55)), 3.00, 3.0, 205, 1.95


def whorl(deg):
    """middle of the tube, its half thickness and the way it runs, at an angle (0 = top, 90 = back, 180 = below)"""
    a, r = np.radians(deg), R * GROW ** ((deg - END) / 360)
    return Q + r * np.array((0, np.sin(a), np.cos(a))), r * .5, np.array((0, np.cos(a), -np.sin(a))), np.array((0, np.sin(a), np.cos(a)))


def arm(b, name, path, r0, r1, m, down, hook=.55, cups=3, up=(1, 0, 0)):
    shape, c, w = X.tentacle(path, r0, r1, m, 6, up, .8)
    d = np.array(down, float)

    def paint(p, n):
        k = np.argmin(np.linalg.norm(p[:, None] - c[None], axis=2), axis=1)
        col = flesh(p, n)
        col[(k % 3 == 1)] = NIGHT
        col = mix(col, (214, 84, 110), np.clip((k - m * .5) / (m * .5), 0, 1) * .55)
        col[n @ X.unit(d) > .55] = AMBER
        return col
    b.put(name, F.bare([shape]).paint(paint))
    if cups:
        b.solid(name, X.suckers(c, w, down, 2, 2, .46, .30)[:cups * 2], MILK)
    t = X.unit(c[-1] - c[-2])
    e = X.unit(d - t * (d @ t))
    b.put(name, G.claw([c[-1] - t * r1, c[-1] + t * hook * .55 + e * hook * .10, c[-1] + t * hook * .72 + e * hook * .72], r1 * 1.5, HOOK, up=-e), studs=False)
    return c, w


def build():
    b = F.Beast("SpiralNautilus", "Eternal", 8.8, 10.8)

    # ---- the shell: a tube that winds into its own middle, ribbed, with flames painted across it
    b.part("Body", None, "part", "swim", tuple(Q))
    b.part("BodyGlow", "Body", "glow", glow=GLOW)
    steps = 40
    degs = END - 360 * TURNS * (1 - np.linspace(0, 1, steps + 1))
    pts, rad, own = [], [], []
    for i in range(steps):
        for t, k in ((0, .965), (.90, 1.05)):
            p, w, _, _ = whorl(degs[i] * (1 - t) + degs[i + 1] * t)
            pts.append(p)
            rad.append((w * 1.12 * k, w * 1.06 * k, w * 1.06 * k))
            own.append(i)
    p, w, _, _ = whorl(END)
    pts.append(p)
    rad.append((w * 1.10, w * 1.04, w * 1.04))
    n = 10
    s = F.bare([loft(pts, rad, n, (1, 0, 0), phase=0)])
    cols = []
    for q in s.q:
        c, nn = q.mean(0), F.normal(q)
        i = own[min(int(np.argmin(np.linalg.norm(np.array(pts) - c, axis=1))), len(own) - 1)]
        out = nn @ X.unit((c - Q) * (0, 1, 1))                              # 1 = on the back of the shell, 0 = on its flank
        base = mix(CREAM, MILK, np.clip(nn[2], 0, 1))
        base = mix(base, SAND, np.clip(-nn[2] * .9, 0, 1))
        band = i % 4
        if (band == 0 and out > -.7) or (band == 1 and out > .30) or (band == 3 and out > .62):
            base = mix(FLAME, AMBER, np.clip(nn[2] * .8, 0, 1)) if band != 0 or out > .2 else np.array(RUST, float) * 1.1
            base = mix(base, RUST, np.clip(-nn[2] * .8, 0, 1))
        cols.append(np.array(base, float))
    s.c = cols
    for a, wide in ((np.array([(-.10, .62), (.06, .34), (-.12, .10), (.10, -.16), (-.02, -.46)]), (.03, .10, .12, .10, .02)), (np.array([(-.10, .12), (-.36, .02), (-.52, -.20)]), (.09, .08, .02)), (np.array([(.06, -.10), (.34, -.12), (.50, -.34)]), (.09, .07, .02))):   # the crack round the spear
        b.put("BodyGlow", s.inlay(F.stroke(whorl(62)[0] * (1, 1, 1), (-1, 0, 0), a, wide, deep=4), GLOW, .03, sides=False))
    b.put("Body", s)
    # the galaxy: a line of light in the seam on both flanks, a bright hub, stars that sit along the arms
    for e in (1, -1):
        line, r = [], []
        for d in np.linspace(END - 14, END - 360 * TURNS + 190, 40):
            p, w, _, o = whorl(d)
            line.append(p + o * w * .10 + (e * w * 1.13, 0, 0))
            r.append((.050 + .100 * w, .05))
        r[0] = (.03, .03)
        b.solid("BodyGlow", [loft(line, r, 4, (1, 0, 0), 0)], GLOW)
        hub = Q + (e * .62, 0, 0)
        b.solid("BodyGlow", [gem(hub, (e, 0, 0), 8, .78, .34, .20)], GLOW)
        b.solid("Body", [loft([hub - (e * .35, 0, 0), hub - (e * .02, 0, 0)], [.62, .50], 8, (0, 0, 1))], gold)
        b.spot("Hub" + ("L" if e > 0 else "R"), hub + (e * .3, 0, 0), "Body")
        for d, k, q in ((150, .55, .30), (100, -.42, .24), (45, .52, .22), (-20, .50, .17), (178, -.45, .19), (124, .62, .15)):
            p, w, _, o = whorl(d)
            b.solid("BodyGlow", [gem(p + o * w * k + (e * w * 1.17 * np.sqrt(max(0, 1 - k * k)), 0, 0), (e, 0, 0), 4, q, q * .28, .07, d)], GLOW)
    # blades along its back: large, middle, small, with a gold edge; they grow towards the opening
    for i, d in enumerate(np.arange(-128, 168, 18.5)):
        p, w, t, o = whorl(d)
        k = (1, .50, .74)[i % 3]
        long = (w * 1.10 + .10) * k
        b.put("Body", G.fin(p + o * w * 1.0, o * 1.0 - t * .85, -t, long, long * .34, [(0, RUST), (.5, FLAME), (1, (255, 224, 160))] if i % 3 else [(0, NIGHT), (.5, FLESH), (1, VIOLET)], edge=GOLD if i % 3 == 0 else None), studs=False)
    # the golden rim
    p, w, t, o = whorl(END + 1)
    a = np.linspace(0, 2 * np.pi, 15)[:-1]
    ring = lambda k, z: np.array([p + np.array((1, 0, 0)) * np.cos(q) * w * 1.12 * k + o * np.sin(q) * w * 1.06 * k + t * z for q in a])            # noqa: E731
    b.put("Body", G.solid([ring(.90, -.02), ring(1.10, -.16), ring(1.20, .02), ring(1.16, .24), ring(1.02, .30), ring(.88, .16)], lambda i, k: gold(None, np.array([[0, 0, (.2, .9, .5, -.2, -.8, -.6)[i % 6]]]))[0], loop=True), studs=False)
    for q in np.radians((-10, 35, 90, 145, 190)):                          # stones of light in it
        c = p + np.array((1, 0, 0)) * np.cos(q) * w * 1.34 + o * -np.sin(q) * w * 1.28 + t * .10
        solid, shine = G.split(G.place(G.jewel(.17, GLOW, light=GLOW), c, X.unit(c - p - t * .05), t), GLOW)
        b.put("Body", solid, studs=False)
        b.put("BodyGlow", shine, studs=False)
    b.spot("Rim", p + t * .3, "Body")
    # what the sea and a hunter left on it
    p, w, t, o = whorl(62)
    b.put("Body", G.spear(p + (w * 1.0, 0, .0), X.unit((-.80, .22, -.55)), 3.2, wrap=(214, 60, 44)), studs=False)
    for d, side, q, col in ((-60, -.35, .95, [(0, (150, 40, 90)), (1, (255, 120, 150))]), (12, .62, .80, [(0, (160, 60, 40)), (1, AMBER)]), (118, -.70, .85, [(0, (150, 40, 90)), (1, (255, 120, 150))])):
        p, w, t, o = whorl(d)
        n_ = X.unit(o * np.sqrt(1 - side * side) + np.array((side, 0, 0)))
        b.put("Body", G.coral(p + n_ * w * .95, n_, q, col, 4, int(d + 80), tips=MILK), studs=False)
    b.put("Body", G.barnacles(s, [whorl(168)[0] + (1.3, .5, -.6), whorl(135)[0] + (-1.3, .6, -.3), whorl(182)[0] + (-1.4, 0, .1)], .24), studs=False)

    # ---- the head under its hood
    A_ = whorl(END)[0]
    b.part("Head", "Body", "part", "nod", tuple(A_ + (0, -.1, .1)))
    I = E.Frame((0, 0, 0), 1.0)
    neck = loft([A_ + (0, .55, -.25), A_ + (0, -.40, .18), (0, -1.15, 3.18), (0, -1.95, 3.05), (0, -2.35, 2.92)], [(1.12, 1.15), (1.18, 1.20), (1.36, 1.22), (1.22, 1.06), (.82, .74)], 9, (0, 0, 1))
    cheek = hull([(.70, -2.25, 3.0), (1.30, -1.75, 3.35), (1.62, -1.05, 3.25), (1.30, -1.3, 2.35), (.70, -1.95, 2.25)])
    head = F.skin([neck, *both(cheek)], 330, .055, 2, True).paint(flesh)
    for i, (y, z) in enumerate(((-1.0, 2.75), (-.62, 2.95), (-.25, 3.1))):   # gill folds
        head.mark(F.stroke((0, y, z), (-1, 0, 0), [(.12, .52), (-.05, .05), (.08, -.55)], (.03, .13, .03)), NIGHT)
    way = X.unit((-.62, .78, -.08))
    eye = H_.Comb(head).out(np.array((1.08, -2.0, 3.30)) - way * 2, way)
    E.eyes(b, head, I, eye, way, (14, 8, 36), GLOW, NIGHT, 1.62, deep=.55)
    b.put("Head", head)
    # the hood: three plates like a visor over brow and nape, spotted, with a golden edge and two horns
    hood = [hull([(1.52, -1.10, 3.72), (1.78, -.35, 3.70), (1.20, .10, 4.10), (.0, -2.62, 3.92), (.42, -2.45, 3.80), (1.16, -2.02, 3.78), (0, -2.30, 4.30), (.62, -1.75, 4.48), (1.02, -.75, 4.62), (0, -1.5, 4.70), (0, -.10, 4.92), (.78, .10, 4.62), (0, -2.35, 3.72), (1.0, -1.7, 3.62), (1.3, -.5, 3.52)], True)]
    h = F.skin(hood, 220, .055, 1, True).paint(X.shade(AMBER, FLAME, RUST))
    for x, y, z, q in ((.42, -1.35, 4.7, .24), (.92, -.95, 4.6, .19), (.36, -.55, 4.8, .20), (.95, -1.65, 4.3, .15), (1.38, -.55, 4.2, .20), (.30, -2.05, 4.4, .13)):
        h.mark([F.window((x, y, z), (-x * .35, .25, -1), [(np.cos(t_) * q, np.sin(t_) * q * 1.3) for t_ in np.linspace(0, 2 * np.pi, 7)[:-1]], up=(0, 1, 0), deep=.9)], MILK, facing=None)
    b.put("Head", h)
    edge = curve([(0, -2.70, 3.86), (.46, -2.54, 3.76), (1.20, -2.08, 3.72), (1.62, -1.12, 3.66), (1.86, -.32, 3.66)], 8)
    b.solid("Head", [loft(np.vstack([edge[::-1] * (-1, 1, 1), edge[1:]]), [(.10, .13)] * 17, 6)], gold)
    for m_ in (lambda v: v, H_.mirror):
        b.put("Head", m_(G.horn([(.98, -1.45, 4.40), (1.50, -1.95, 4.85), (1.72, -2.70, 5.30), (1.55, -3.25, 6.0)], .30, [(0, NIGHT), (.55, FLESH), (.8, AMBER), (1, MILK)], 5, keel=.4, socket=FLAME)),
              m_(G.fin((1.62, -.55, 3.80), (1, .55, .35), (0, 1, 0), 1.15, .34, [(0, RUST), (.5, FLAME), (1, SUN)], edge=GOLD)),
              m_(G.fin((1.52, -1.12, 3.62), (1, .30, -.05), (0, 1, 0), .80, .26, [(0, RUST), (.5, FLAME), (1, SUN)], edge=GOLD)), studs=False)
    b.put("Head", G.fin((0, -1.75, 4.55), (0, .10, 1), (0, 1, 0), 1.0, .42, [(0, NIGHT), (.5, FLESH), (1, VIOLET)], edge=GOLD), studs=False)

    # ---- the beak in the wreath of arms
    face = np.array((0, -2.35, 2.78))
    b.part("HeadFace", "Head", "face")
    top = [face + v for v in ((0, .20, .36), (0, -.62, .54), (0, -1.22, .16), (0, -1.28, -.40))]
    b.solid("HeadFace", [loft(curve(top, 5), [(.60, .30, .32), (.57, .33, .30), (.45, .29, .25), (.29, .21, .18), (.14, .12, .12), (.02, .02, .02)], 6, (0, 0, 1))], X.tone(top, [(0, NIGHT), (.45, (96, 60, 84)), (1, AMBER)]))
    b.part("Jaw", "Head", "part", "snap", tuple(face + (0, .1, -.15)))
    low = [face + v for v in ((0, .14, -.34), (0, -.52, -.70), (0, -.98, -.76), (0, -1.16, -.54))]
    b.solid("Jaw", [loft(curve(low, 4), [(.50, .16, .28), (.46, .14, .26), (.34, .10, .20), (.18, .07, .11), (.02, .02, .02)], 6, (0, 0, 1))], X.tone(low, [(0, NIGHT), (.45, (96, 60, 84)), (1, AMBER)]))
    b.part("HeadGlow2", "Head", "glow", glow=GLOW)
    b.solid("HeadGlow2", [blob(face + (0, -.22, -.08), (.36, .32, .26))], GLOW)
    f = np.array((0, -1, -.06))
    for i in range(10):
        a = np.radians(170 + 200 / 9 * i)
        o = np.array((np.cos(a), 0, np.sin(a) * .92))
        k = (1.0, .80, .92)[i % 3] * (1.10 if o[2] < .3 else .86)
        g = np.array((0, 0, -1)) * max(0, -o[2] * .4 + .25)
        name = "Tentacle%d" % (i // 2 + 1)
        root = face + o * (.92, 1, .66) + (0, .12, -.05)
        if i % 2 == 0:
            b.part(name, "Head", "part", "wave", tuple(face + np.array((np.cos(a + .26), 0, np.sin(a + .26))) * .6))
        path = [root, root + (f * .70 + o * .42) * k, root + (f * 1.25 + o * 1.02 + g * .5) * k, root + (f * 1.45 + o * 1.72 + g * 1.1) * k, root + (f * 1.95 + o * 2.10 + g * 1.4) * k]
        arm(b, name, path, .31, .085, 8, f * .2 - o * .8 if i % 3 else f - o * .3, .58, 2, X.unit(np.cross(f, o)))
    for tag, e, k in (("6", 1, 0), ("7", -1, 1)):                           # the two long arms with a blade
        name = "Tentacle" + tag
        path = [np.array(v) * (e, 1, 1) for v in ((.52, -2.10, 2.35), (1.35, -2.75, 1.35), (2.25, -3.75, .62), (2.85, -4.85, .95 + .3 * k), (2.70, -5.55, 2.05 + .5 * k), (2.25, -6.05, 2.75 + .7 * k))]
        b.part(name, "Head", "part", "wave", tuple(path[0]))
        c, w = arm(b, name, path, .36, .15, 13, (0, 0, -1), .3, 4)
        t = X.unit(c[-1] - c[-3])
        sd = X.unit(np.cross(t, (1, 0, 0)))
        for q, long, wide in ((sd, 1.35, .30), (-sd, .95, .24)):
            b.put(name, G.fin(c[-1] - t * .1, t + q * .55, q, long, wide, HOOK, edge=GOLD), studs=False)
        for j in (9, 11):
            d = X.unit(np.cross(c[j + 1] - c[j - 1], (1, 0, 0)))
            b.put(name, G.claw([c[j], c[j] + d * .42, c[j] + d * .68 + t * .22], .12, HOOK), studs=False)
        b.spot("Blade" + tag, c[-1] + t * .8, name)
    # the funnel it shoots with
    j = [(0, -1.15, 2.10), (0, -1.75, 1.72), (0, -2.20, 1.62)]
    b.put("Head", F.bare([loft(j, [.48, .42, .50], 8)]).paint(flesh))
    b.solid("Head", [loft([(0, -2.16, 1.63), (0, -2.32, 1.60)], [.54, .50], 8)], AMBER)
    b.solid("HeadGlow2", [loft([(0, -2.25, 1.615), (0, -2.35, 1.595)], [.36, .30], 8)], GLOW)
    b.spot("Jet", (0, -2.4, 1.6), "Head")

    # ---- small worlds on their way round it
    b.part("Star", "Body", "part", "orbit", tuple(Q))
    b.part("StarGlow", "Star", "glow", glow=GLOW)
    for a, r, z, q in ((20, 3.7, .6, .36), (205, 3.6, 1.6, .28), (60, 3.7, 1.5, 0), (150, 3.8, .2, 0), (285, 3.7, 1.7, 0), (330, 3.6, 2.3, 0)):
        o = np.array((np.cos(np.radians(a)), np.sin(np.radians(a)), 0))
        p = Q + o * r + (0, 0, z)
        if q:
            b.solid("Star", [blob(p, (q, q, q))], lambda c, n: mix(FLAME, SUN, .5 + .5 * np.sin(c[:, 2] * 14)))
            b.solid("StarGlow", [_mech.hoop(p, (.3, .2, 1), q * 1.5, .05, .025, 12, bevel=1)], GLOW)
        else:
            b.solid("StarGlow", [gem(p, o, 4, .26, .07, .07, a)], GLOW)
    b.spot("Mouth", face + (0, -.7, -.1), "Head")
    return b
