"""TwinkleSeahorse (Legendary): a sea-dragon knight. A horse's skull under a golden faceplate with a lance, ringed armour, fins like wings.

MOVE: draws its head back and spreads its fins (0.6 s), thrusts head and lance forward and down like a knight's charge (0.25 s), holds (0.3 s), floats back with a slow turn of its coiled tail (0.8 s); 1.95 s in all.
EFFECT: a golden four-pointed star flashes at Lance on the thrust, then twelve round-cornered block bubbles in gold and pink, each with a small star in it, rise from FinL, FinR and Heart."""
import numpy as np

import beast_facets as F
from beast_facets import both, curve, flip, gem, horn, hull, loft, mix, move, ramp, window
from beasts import _gear as G

CORAL, ROSE, DEEP = (255, 104, 144), (204, 40, 112), (92, 44, 168)
VIOLET, NIGHT, CREAM = (150, 86, 226), (52, 26, 110), (255, 240, 226)
GOLD, BRONZE = (255, 204, 74), (214, 132, 34)
GLOW = (255, 230, 120)
HORN = [(0, (150, 74, 40)), (.35, BRONZE), (.75, GOLD), (1, CREAM)]


def under(c, n):
    return mix(VIOLET, DEEP, np.clip(.35 - .6 * n[:, 2], 0, 1))


def armour(c, n):
    return mix(ROSE, CORAL, np.clip(.62 + .6 * n[:, 2] - .15 * n[:, 1], 0, 1))


def gold(c, n):
    return mix(BRONZE, GOLD, np.clip(.55 + .6 * n[:, 2], 0, 1))


def fan(b, part, glow, root, tips, m=lambda q: q, wide=.07, sag=.26, stars=()):
    """a fin of skin between golden rays that all start at `root`"""
    root = np.array(root, float)
    rays = [[root, root * .45 + np.array(t) * .55 + np.array(bow), t] for t, bow in tips]
    o = m((root[None], []))[0][0]
    for i, (a, c) in enumerate(zip(rays, rays[1:])):
        sheet, grid, n = F.web(a, c, sag=sag, billow=.10, rows=4, thick=.05)
        far = np.linalg.norm(grid[-1] - root, axis=1).max()
        b.put(part, F.bare([m(sheet)]).paint(lambda p, q: ramp([(0, NIGHT), (.35, DEEP), (.7, VIOLET), (1, CORAL)], np.linalg.norm(p - o, axis=1) / far)), studs=False)
        if i < len(stars) and stars[i]:
            r, u, q = stars[i]
            b.solid(glow, [m(gem(grid[r, u], n, 4, q, q * .27, .06, 15 * i))], GLOW)
    b.solid(part, [m(loft(curve(r, 4), [wide * 1.5, wide * 1.3, wide, wide * .8, 0], 5, (0, 1, 0))) for r in rays], gold)


def build():
    b = F.Beast("TwinkleSeahorse", "Legendary", 7.6, 8.0)
    back = [(0, -.55, 6.62), (0, .22, 6.42), (0, .62, 5.65), (0, .42, 4.72), (0, -.10, 3.85), (0, -.26, 3.0), (0, .12, 2.2), (0, .62, 1.62)]
    line = curve(back, 14)
    thick = np.interp(np.linspace(0, 1, 15), np.linspace(0, 1, 8), [.50, .60, .70, .98, 1.22, 1.14, .84, .60])
    cut = 5                                                 # the neck ends here, the body begins

    # ---- body and neck: violet skin, rings of coral armour over it like a knight's
    b.part("Body", None, "part", "hover", (0, 0, 3.4))
    b.part("BodyGlow", "Body", "glow", glow=GLOW)
    b.part("Neck", "Body", "part", "nod", tuple(line[cut]))
    b.put("Body", F.skin([loft(line[cut - 1:], [(t * .88, t * .90) for t in thick[cut - 1:]], 8, (0, 1, 0))], 130, .06, 1).paint(under))
    b.put("Neck", F.skin([loft(line[:cut + 1], [(t * .88, t * .90) for t in thick[:cut + 1]], 8, (0, 1, 0))], 130, .05, 1).paint(under))

    def rings(part, line, thick, ids, up0, spikes=True):
        for i in ids:
            p, t, side = F.along(line, i)
            up = np.cross(side, t)
            up = up if up @ np.array(up0(p), float) > 0 else -up
            r, long = thick[i], np.linalg.norm(line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]) * .5
            b.put(part, F.bare([loft([p - t * long * .56, p - t * long * .30, p + t * long * .34, p + t * long * .44], [(r * .90, r * .92), (r * 1.04, r * 1.06), (r * 1.17, r * 1.18), (r * .96, r * .98)], 8, up)]).paint(armour), studs=False)
            if spikes and (part == "Neck" or i > 9):
                b.put(part, G.fin(p + up * r * 1.02, up + t * .6, t, (.95, .60, .40)[i % 3], (.24, .17, .13)[i % 3], HORN), studs=False)
            for s in (-1, 1) if i % 4 == 1 else ():              # a nail on each end of a ring
                b.put(part, G.place(G.rivet(.075 + .03 * r), p + side * s * r * 1.15 + t * long * .25, side * s), studs=False)
    rings("Neck", line, thick, range(1, cut), lambda p: (0, 1, .2))
    rings("Body", line, thick, range(cut, 14), lambda p: (0, 1, 0))
    front = lambda i: (0, -1, -.05)                                                                             # noqa: E731
    b.solid("Neck", F.scutes(line[1:cut + 1], thick[1:] * .62, thick[1:] * 1.06, lambda i: (0, -1, -.6 if i < 2 else 0), .10), lambda c, n: mix((232, 170, 160), CREAM, .5 + .5 * n[:, 2]))
    b.solid("Body", F.scutes(line[cut:14], thick[cut:] * .66, thick[cut:] * 1.07, front, .12), lambda c, n: mix((232, 170, 160), CREAM, .5 + .5 * n[:, 2]))
    b.solid("BodyGlow", [gem((0, -1.50, 3.78), (0, -1, .05), 4, .60, .20, .17)], GLOW)

    # ---- a sail down its back and two great fins
    fan(b, "Body", "BodyGlow", (0, .55, 3.7), [((0, 2.05, 5.75), (0, 0, .10)), ((0, 2.65, 4.75), (0, 0, .10)), ((0, 2.55, 3.65), (0, 0, .06)), ((0, 1.95, 2.75), (0, 0, 0))], stars=((3, 2, .20), (3, 2, .16), None))
    for s, tag in ((1, "L"), (-1, "R")):
        b.part("Fin" + tag, "Body", "part", "flap", (.85 * s, .05, 4.15))
        b.part("Fin" + tag + "Glow", "Fin" + tag, "glow", glow=GLOW)
        fan(b, "Fin" + tag, "Fin" + tag + "Glow", (.80, .05, 4.1), [((2.75, .85, 7.55), (.24, 0, -.05)), ((4.10, 1.05, 6.45), (.12, 0, .12)), ((4.50, 1.25, 4.95), (0, 0, .20)), ((3.85, 1.35, 3.50), (0, 0, .18)), ((2.45, 1.15, 2.60), (0, 0, .10))],
            (lambda q: q) if s > 0 else flip, .09, .30, ((3, 2, .26), (4, 1, .20), (3, 2, .24), (3, 2, .16)))

    # ---- the tail rolls up under it
    b.part("Tail", "Body", "part", "wag", (0, .55, 1.7))
    roll = curve([(0, .42, 1.85), (0, .98, 1.22), (0, 1.22, .42), (0, .92, -.38), (0, .12, -.72), (0, -.66, -.34), (0, -.76, .38), (0, -.22, .72), (0, .22, .36), (0, .08, -.02)], 20)
    r = np.linspace(.64, .15, 21)
    b.put("Tail", F.skin([loft(roll, [(q * .86, q * .88) for q in r], 8, (1, 0, 0))], 190, .045, 1).paint(under))
    mid = np.array((0, .15, .15))
    rings("Tail", roll, r, range(1, 20, 2), lambda p: p - mid, False)
    for n, i in enumerate(range(1, 14, 2)):
        p, t, _ = F.along(roll, i)
        up = p - mid - t * ((p - mid) @ t)
        up /= np.linalg.norm(up)
        k = (1, .55, .78)[n % 3] * (1 - .04 * i)
        b.put("Tail", G.fin(p + up * r[i] * 1.02, up + t * .7, t, .82 * k, .22 * k, HORN), studs=False)

    # ---- head
    P, K = np.array((0, -.62, 6.74)), 1.36

    def h(*shapes):
        return [(move(s, rot=(11, 0, 0))[0] * K + P, s[1]) for s in shapes]

    b.part("Head", "Neck", "part", "nod", tuple(P + (0, .15, -.05)))
    skull = hull([(.36, .52, .50), (.44, -.30, .60), (.58, .10, .16), (.56, -.50, .06), (.40, .46, -.30), (.38, -.40, -.36)], True)
    cheek = hull([(.40, .30, .10), (.62, -.05, .0), (.60, .10, -.42), (.52, -.45, -.46), (.40, -.60, -.10), (.46, .34, -.36)])
    snout = hull([(.28, -.35, .46), (.36, -.40, -.05), (.17, -1.45, .20), (.21, -1.45, -.06), (.24, -1.98, .24), (.31, -2.02, .06), (.27, -2.10, -.06), (.18, -2.18, .12)], True)
    brow = hull([(.12, -.60, .52), (.18, -.92, .42), (.56, -.60, .60), (.70, -.12, .76), (.60, -.42, .42), (.16, -.84, .30), (.36, -.15, .66)])
    head = F.skin(h(skull, snout, *both(brow, cheek)), 480, .04, 1, True).paint(armour)
    head.c = [np.array((110, 20, 74), float) if F.normal(q)[2] < -.45 and q.mean(0)[1] < P[1] - .55 * K and q.mean(0)[2] < P[2] + .1 else c for q, c in zip(head.q, head.c)]
    look = np.array((-.55, .80, -.12))
    eye = h((np.array([(.42, -.66, .24)]), []))[0][0][0]
    head.mark([window(eye, look, [(-.36, -.12), (-.22, .15), (.30, .27), (.38, .02), (.05, -.24)], deep=.8)], (30, 10, 56))
    b.part("HeadFace", "Head", "face")
    b.part("HeadGlow", "Head", "glow", glow=GLOW)
    light = head.inlay([window(eye, look, [(-.24, -.07), (-.14, .06), (.21, .17), (.25, .04), (.02, -.11)], deep=.8)], GLOW, .035)
    b.put("HeadGlow", light)
    b.put("Head", head)
    for s in "LR":
        b.lid(s, light, ROSE)
    # the faceplate of a war horse, the lance, a crown of spikes
    b.solid("Head", h(hull([(.17, .10, .74), (.20, -.55, .72), (.13, -1.20, .42), (0, -1.55, .30), (.10, -1.1, .24), (.16, -.2, .52), (0, -.5, .80)], True)), gold)
    b.solid("Head", h(*both(hull([(.20, -1.86, .26), (.30, -1.92, .14), (.18, -2.10, .20), (.24, -2.02, .30), (.20, -1.8, .12)]))), gold)
    at = lambda q: h((np.array(q, float).reshape(-1, 3), []))[0][0]                                             # noqa: E731
    lance = at([(0, -.50, .60), (0, -1.10, 1.00), (0, -1.75, 1.30), (0, -2.60, 1.54)])
    b.put("Head", G.horn(lance, .27, [(0, (206, 160, 150)), (.4, CREAM), (1, (255, 255, 255))], 7, up=(0, 0, 1), keel=.12, flat=1, bump=.12, upto=.8), G.cuffs(lance, .27, (.10, .24, .40), .055, up=(0, 0, 1), keel=.18, flat=1.1), studs=False)
    b.part("Ribbon", "Head", "part", "stream", tuple(at((0, -1.0, .95))[0]))                                    # the colours of its lady, tied to the lance
    for s, z in ((1, 1.62), (-1, 1.20)):
        b.put("Ribbon", G.ribbon(at([(0, -1.02, .98), (.30 * s, -.62, z), (.72 * s, -.05, z - .12), (1.12 * s, .75, z + .16)]), .17, [(0, DEEP), (.5, VIOLET), (1, (206, 150, 255))]), studs=False)
    b.solid("HeadGlow", h(gem((0, -.52, .80), (0, -.35, 1), 4, .20, .07, .10)), GLOW)
    crown = [G.horn(at([(.32, .10, .50), (.62, .55, .98), (.68, 1.05, 1.62), (.48, 1.30, 2.30)]), .25, HORN, 5, keel=.5, socket=ROSE), G.horn(at([(.46, .22, .22), (.84, .60, .40), (1.06, 1.08, .78)]), .17, HORN, 0, keel=.5, socket=ROSE)]
    b.put("Head", *crown, *[G.mirror(q) for q in crown], G.fin(at((0, .22, .55))[0], (0, .55, 1), (0, 1, -.3), 1.55, .30, HORN), studs=False)
    guard = G.place(G.pauldron(.66, G.GOLD, [(0, NIGHT), (.5, DEEP), (1, VIOLET)], gem=(255, 90, 150)), (.98, -.02, 4.62), (1, -.35, .55), (0, .1, 1))
    b.put("Body", guard, G.mirror(guard), studs=False)      # a knight's shoulders over the roots of its fins
    b.solid("HeadFace", h(*both(horn([(.22, -1.98, -.02), (.24, -2.04, -.22), (.22, -1.98, -.40)], .07, 5, 3, up=(0, 1, 0), full=.45),
                                *[horn([(.23 + .02 * i, -1.72 + .22 * i, -.02), (.23 + .02 * i, -1.72 + .22 * i, -.21)], .06, 4, 1, up=(0, 1, 0), full=0) for i in range(5)])), CREAM)
    hinge = np.array((0, -.42, -.22))
    b.part("Jaw", "Head", "part", "snap", tuple(h((hinge[None], []))[0][0][0]))
    open_ = lambda *q: h(*[move(s, rot=(26, 0, 0), about=hinge) for s in q])                                    # noqa: E731
    b.put("Jaw", F.skin(open_(hull([(.36, -.30, -.16), (.30, -.36, -.46), (.18, -1.90, -.16), (.16, -1.95, -.28), (.10, -1.7, -.36), (.26, -1.0, -.14)], True)), 110, .035, 1, True).paint(armour))
    b.solid("Jaw", open_(horn([(0, -1.62, -.30), (0, -1.72, -.56), (0, -1.55, -.80)], .10, 4, 3, up=(1, 0, 0), full=.4)), gold)
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", open_(*both(*[horn([(.14 + .025 * i, -1.82 + .24 * i, -.18), (.14 + .025 * i, -1.82 + .24 * i, .0)], .055, 4, 1, up=(0, 1, 0), full=0) for i in range(5)])), CREAM)
    # fins behind its cheeks
    for s in (1, -1):
        m = (lambda q: q) if s > 0 else flip
        to = lambda q, m=m: m(h(q)[0])                                                                          # noqa: E731
        fan(b, "Head", "HeadGlow", (.50, .10, -.10), [((1.22, .62, .72), (.05, 0, .02)), ((1.48, .72, .12), (.03, 0, .04)), ((1.20, .62, -.52), (0, 0, .04))], to, .05, .28)

    b.part("Stars", "Body", "glow", "orbit", (0, .15, 2.35), GLOW)                                                # stars that circle its waist
    for i in range(5):
        a = 2 * np.pi * i / 5
        d = np.array((np.cos(a), np.sin(a), 0))
        b.solid("Stars", [gem(np.array((0, .15, 2.35)) + d * 1.62 + (0, 0, .16 * (-1) ** i), d, 4, .27 - .04 * (i % 3), .08, .08)], GLOW)

    b.spot("Lance", h((np.array([(0, -2.55, 1.52)]), []))[0][0][0], "Head")
    b.spot("Mouth", h((np.array([(0, -1.9, -.3)]), []))[0][0][0], "Head")
    b.spot("Heart", (0, -1.8, 3.78), "Body")
    b.spot("FinL", (3.4, 1.1, 5.2), "FinL")
    b.spot("FinR", (-3.4, 1.1, 5.2), "FinR")
    return b
