"""SingularitySerpent (Divine): the world serpent. It stands upright as a ring of gold and black armour round a small black hole and looks at you over its own gate,
a crown on its head. In the middle hangs a black ball in a bent ring of violet light, with a disc of dust that turns round it.
MOVE: the ring turns once in its own plane, head and tail follow (0 to 0.8 s), the head swings round and bites the tip of its tail (0.8 to 1.1 s), the closed ring
stands still while the light runs round it twice (1.1 to 1.7 s), then it lets go with a roar (1.7 to 2.2 s).
EFFECT: at the bite a flat ring of violet light (176, 104, 255) jumps from Hole outwards through the body, gold sparks run along the back from TailTip to Mouth;
small dark blocks and stars near it are drawn into Hole in a spiral; for a moment the edges of the picture round the ring bend (only a thin second ring)."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _hair as H_  # noqa: E402
import _mech as M  # noqa: E402
import _s10_abyss as X  # noqa: E402
import _s7_face as E  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, curve, gem, horn, hull, loft, mix  # noqa: E402

GOLD, SUN, BRASS = (246, 184, 58), (255, 228, 130), (176, 104, 34)
BLACK, COAL, DEEP = (38, 28, 62), (76, 60, 118), (16, 10, 30)
BELLY, VOID, BONE, MAW = (92, 54, 170), (6, 3, 14), (255, 248, 226), (96, 20, 84)
GLOW = (170, 96, 255)
HORN = [(0, DEEP), (.5, (72, 52, 116)), (.8, (226, 160, 60)), (1, SUN)]
PLATE = [(0, BRASS), (.5, GOLD), (1, SUN)]
C = np.array((0, .25, 4.35))

gold = X.shade(SUN, GOLD, BRASS)
black = X.shade(COAL, BLACK, DEEP)


def build():
    b = F.Beast("SingularitySerpent", "Divine", 8.6, 9.4)

    # ---- the ring: from the neck over the right side, the ground and the left side to the tip of the tail
    a = np.radians((38, 78, 118, 158, 198, 238, 270, 292))
    ring = np.c_[C[0] + 3.0 * np.sin(a), C[1] + np.array((.15, .30, .35, .30, .20, .05, -.15, -.60)), C[2] + 3.0 * np.cos(a)]
    line = curve([(.10, -1.45, 7.00), (.66, -.75, 7.50), *ring, (-2.62, -1.75, 6.05), (-2.02, -2.65, 6.0)], 37)
    m = len(line) - 1
    r = np.interp(np.arange(m + 1), (0, 3, 8, 18, 28, m), (.62, .74, .88, .84, .58, .20))
    cuts = {"Body": (0, 19), "Tail": (19, 26), "Tail2": (26, 32), "Tail3": (32, m)}
    b.part("Body", None, "part", "hover", tuple(C))
    b.part("BodyGlow", "Body", "glow", glow=GLOW)
    up_ = "Body"
    for name in ("Tail", "Tail2", "Tail3"):
        b.part(name, up_, "part", "swish", line[cuts[name][0]])
        b.part(name + "Glow", name, "glow", glow=GLOW)
        up_ = name
    out = lambda i: X.unit((line[i] - C) * (1, .15, 1))                                                          # noqa: E731
    skins = {}
    for name, (i0, i1) in cuts.items():
        # every segment is a cup that sits over the next one: gold, gold, black
        pts, rad, own = [], [], []
        for i in range(i0, i1):
            for t, k in ((.0, .90), (.86, 1.07), (.97, .84)):
                pts.append(line[i] * (1 - t) + line[i + 1] * t)
                rad.append((r[i] * (1 - t) + r[i + 1] * t) * k)
                own.append(i)
        pts.append(line[i1])
        rad.append(r[i1] * .9)
        s = F.bare([loft(pts, [(q * .92, q) for q in rad], 8, (0, 1, 0))])
        cols = []
        for q in s.q:
            p, n = q.mean(0), F.normal(q)
            i = own[int(np.argmin(np.linalg.norm(np.array(pts[:-1]) - p, axis=1)))]
            inner = n @ -X.unit((p - C) * (1, 0, 1))
            c = (black if i % 3 == 2 else gold)(p[None], n[None])[0]
            cols.append(np.array(BELLY, float) * (.78 if i % 2 else 1.05) if inner > .62 else c)
        s.c = cols
        skins[name] = s
        b.put(name, s)
        if i0:
            b.solid(name, [blob(line[i0], (r[i0] * .86,) * 3)], black)
        # the back: great blades, middle ones and small ones, black with a gold edge, the tips of the great ones burn
        for i in range(max(i0, 2), i1):
            k, t = (1, .52, .74, .42)[i % 4], X.unit(line[min(i + 1, m)] - line[i - 1])
            o = out(i)
            o = X.unit(o - t * (o @ t))
            big = r[i] * 1.75 * k
            f = G.fin(line[i] + o * r[i] * .78, o + t * .62, t, big, big * .36, [(0, BRASS), (.45, GOLD), (1, SUN)] if i % 2 else [(0, DEEP), (.6, BLACK), (1, COAL)], edge=GOLD if i % 2 == 0 else None, light=GLOW if k == 1 else None)
            solid, shine = G.split(f, GLOW)
            b.put(name, solid, studs=False)
            if shine.q:
                b.put(name + "Glow", shine, studs=False)
        # light in the gaps of the black segments, on both flanks
        for i in range(i0, i1):
            if i % 3 == 2:
                t, p = X.unit(line[i + 1] - line[i]), (line[i] + line[i + 1]) / 2
                side = X.unit(np.cross(t, out(i)))
                w = r[i]
                b.solid(name + "Glow", [hull([p + side * s * w * .93 * h + t * x * w + out(i) * y * w for x, y, h in ((-.26, 0, 1.0), (.26, 0, 1.0), (0, .40, .96), (0, -.40, .96), (0, 0, 1.12))]) for s in (1, -1)], GLOW)

    # ---- the hole in the middle
    b.part("Hole", "Body", "part", "pulse", tuple(C))
    b.solid("Hole", [blob(C, (1.02, 1.02, 1.02))], lambda p, n: np.tile(np.array(VOID, float), (len(p), 1)))
    b.part("HoleGlow", "Hole", "glow", glow=GLOW)
    b.solid("HoleGlow", [M.hoop(C, (0, 1, .10), 1.17, .085, .06, 24, bevel=.6)], GLOW)
    b.part("Disc", "Body", "part", "spin", tuple(C))
    b.part("DiscGlow", "Disc", "glow", glow=GLOW)
    ax = X.unit((.22, -.26, 1))
    b.solid("DiscGlow", [M.hoop(C, ax, 1.42, .10, .035, 26, bevel=.7)] + [X.swirl(C, ax, 1.55, 2.20, 250, .11, .045, k * 180, 14) for k in range(2)], GLOW)
    b.solid("Disc", [M.hoop(C, ax, 1.74, .16, .025, 26, bevel=.7)], lambda p, n: mix(GOLD, SUN, np.clip(np.linalg.norm(p - C, axis=1) - 1.4, 0, 1)))
    e1 = X.unit(np.cross(ax, (0, 1, 0)))
    e2 = np.cross(ax, e1)
    b.solid("Disc", [X.rock(C + (e1 * np.cos(q) + e2 * np.sin(q)) * d, s, j) for j, (q, d, s) in enumerate(((.4, 1.95, .17), (2.3, 1.80, .12), (3.9, 2.02, .19), (5.2, 1.85, .11)))], black)

    # ---- the head over the gate
    H = E.Frame((.02, -1.80, 7.12), 1.36, (9, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(H.at((0, .25, 0))))
    skull = hull([(.42, .55, .42), (.50, -.30, .58), (.86, .10, .16), (.78, -.35, .02), (.50, .50, -.30), (.52, -.5, -.20)], True)
    muzzle = hull([(.34, -.40, .46), (.24, -1.36, .28), (.40, -1.56, .16), (.44, -1.48, -.04), (.24, -1.88, .12), (.22, -1.86, -.06), (.56, -.6, -.16), (.40, -1.35, -.14)], True)
    ridge = hull([(.15, -.36, .72), (.08, -1.30, .42), (.18, -1.2, .24), (.27, -.36, .44)], True)
    brow = hull([(.10, -.74, .48), (.18, -1.06, .44), (.72, -.66, .58), (1.02, .02, .80), (.82, -.40, .38), (.16, -.96, .28), (.42, -.10, .68)])
    cheek = hull([(.52, -.78, .00), (.96, -.20, .14), (1.20, .46, .02), (.86, .06, -.42), (.46, -.45, -.18)])
    snout = hull([(.09, -1.50, .30), (.30, -1.54, .28), (.12, -1.80, .32), (.30, -1.74, .27), (.14, -1.92, .10), (.32, -1.80, .08)])
    neck = [loft([line[0] + (0, -.35, -.02), line[0], line[1]], [.60, .62, .60], 8, (0, 1, 0))]
    head = F.skin(H(skull, muzzle, ridge, *both(brow, cheek, snout)) + neck, 560, .045, 1, True).paint(gold)
    for w in ([(-.17, .75), (.17, .75), (.24, -.2), (.10, -1.35), (-.10, -1.35), (-.24, -.2)],):               # a black stripe from the nose to the nape
        head.mark([F.window(H.at((0, 0, .5)), H.to((0, 0, -1)), np.array(w) * 1.42, up=H.to((0, 1, 0)), deep=1.2)], BLACK, False, facing=H.to((0, -.2, 1)), least=.3)
    head.mark(F.stroke(H.at((.8, -.1, 0)), H.to((-.9, .4, 0)), [(-.9, -.14), (-.2, -.06), (.5, .12), (1.0, .06)], (.05, .20, .26, .05), deep=1.1), BLACK)
    E.maw(head, H, (0, 0, -1), MAW, .55, -.38)
    way = X.unit(H.to((-.50, .85, -.16)))
    E.eyes(b, head, H, H_.Comb(head).out(H.at((.50, -.80, .24)) - way * 2, way) @ H.m / H.k - H.p @ H.m / H.k, (-.50, .85, -.16), DEEP, GLOW, BLACK, 1.0, deep=.5)
    b.put("Head", head)
    for m_ in (lambda q: q, G.mirror):
        b.put("Head", m_(G.horn([H.at(p) for p in ((.40, .10, .46), (.86, .66, .74), (1.24, 1.30, 1.20), (1.16, 1.55, 2.00))], .30, HORN, 4, keel=.5, socket=GOLD)),
              m_(G.horn([H.at(p) for p in ((.92, .22, .12), (1.42, .70, .06), (1.72, .98, .46))], .20, HORN, 2, keel=.5, socket=GOLD)),
              m_(G.fin(H.at((.84, .12, -.26)), H.to((.5, .75, -.55)), H.to((0, 1, 0)), 1.05, .24, PLATE, edge=BLACK)), studs=False)
    b.put("Head", G.place(G.crown(.60, .62, gem=GLOW, points=5), H.at((0, .06, .66)), H.to((0, -1, .05)), H.to((0, .10, 1))), studs=False)
    b.solid("HeadGlow", H(*both(gem((.96, .06, .02), (.8, -.5, .1), 4, .20, .07, .06))), GLOW)
    b.part("HeadFace", "Head", "face")
    b.solid("HeadFace", H(*both(horn([(.30, -1.58, -.02), (.35, -1.76, -.36), (.34, -1.64, -.76)], .105, 5, 4, up=(0, 1, 0), full=.5),
                                horn([(.15, -1.78, -.03), (.16, -1.84, -.30)], .06, 4, 1, up=(0, 1, 0), full=0)),
                          *X.teeth([(.42, -1.36, -.10), (.50, -.95, -.13), (.55, -.55, -.14)], 5, (.30, .20), (.07, .06), 0, .06, -1)), BONE)
    hinge = (0, -.26, -.20)
    b.part("Jaw", "Head", "part", "snap", tuple(H.at(hinge)))
    J = H.open(hinge, 30)
    jaw = F.skin(J(hull([(.54, -.10, -.18), (.46, -.20, -.50), (.34, -1.40, -.20), (.18, -1.72, -.20), (.16, -1.66, -.38), (.28, -1.25, -.50), (.56, -.60, -.24)], True)), 170, .045, 1, True).paint(black)
    E.maw(jaw, H, E.tongue_way(30), MAW, .8, 9, 9)
    b.put("Jaw", jaw)
    b.put("Jaw", *[m_(G.fin(J((np.array([p]), []))[0][0][0], H.to(d), H.to((0, 1, 0)), q, q * .26, PLATE, edge=BLACK)) for m_ in (lambda q: q, G.mirror) for p, d, q in (((.38, -.62, -.40), (.45, .75, -.75), .72), ((.27, -1.12, -.42), (.3, .7, -.8), .52))], studs=False)
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", J(*both(horn([(.20, -1.58, -.24), (.22, -1.66, .02), (.20, -1.58, .24)], .08, 5, 3, up=(0, 1, 0), full=.45)), *X.teeth([(.31, -1.34, -.22), (.42, -.92, -.22), (.48, -.55, -.22)], 5, (.26, .18), (.065, .055), 0, .06, 1)), BONE)
    b.part("JawGlow", "Jaw", "glow", glow=GLOW)                           # a forked tongue of light
    b.solid("JawGlow", J(loft([(0, -.30, -.14), (0, -.95, -.08), (0, -1.55, .06), (0, -1.90, .02)], [(.17, .06), (.15, .05), (.10, .04), (.08, .03)], 6), *both(loft([(.03, -1.84, .03), (.10, -2.10, -.04), (.22, -2.36, -.02)], [(.06, .03), (.045, .025), .012], 5))), GLOW)

    # ---- a double axe of gold at the end of the tail
    t = X.unit(line[m] - line[m - 2])
    blade = G.tail_blade(line[m], t, X.unit(np.cross(t, (0, 1, .2))), .92, PLATE, light=GLOW)
    solid, shine = G.split(blade, GLOW)
    b.put("Tail3", solid, studs=False)
    b.put("Tail3Glow", shine, studs=False)

    b.spot("Hole", C, "Hole")
    b.spot("Mouth", H.at((0, -1.7, -.5)), "Head")
    b.spot("TailTip", line[m] + t * .6, "Tail3")
    return b
