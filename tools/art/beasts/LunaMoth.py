"""LunaMoth (Legendary): the queen of the moon moths. She stands upright in the air; from her wings two burning eyes stare at whoever comes near.
MOVE: 0 to .6 s she folds all four wings in front of her (WingL, WingR 55 degrees forward about the up axis, FinL, FinR 35); .6 to .9 s she tears them open past
their rest by 12 degrees and arches back; .9 to 2.0 s she holds, the wings tremble by 2 degrees, then she sinks back into her flight.
EFFECT: at .75 s the four staring eyes (WingLGlow, WingRGlow, FinLGlow, FinRGlow) flare pink; from EyeL and EyeR a ring each, pink, once; until 2.0 s silver dust
falls in slow square flakes from the tips of both tails (TailL, TailR)."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, horn, hull, loft, mix, ramp, window
from beasts import _gear as G, _hair as H, _head, _insect, _moon

MINT, LEAF, CREAM = (178, 246, 162), (86, 196, 132), (255, 248, 222)
PLUM, VIOLET, DEEP = (92, 38, 104), (150, 74, 156), (44, 18, 58)
LIGHT = (255, 120, 196)
IVORY = [(0, (150, 84, 140)), (.30, (232, 190, 196)), (1, CREAM)]


def chitin(c, n):
    return mix(mix(PLUM, VIOLET, np.clip(n[:, 2], 0, 1)), DEEP, np.clip(-n[:, 2], 0, 1) * .7)


def round_(r, n=8, sx=1.0, sy=1.0):
    return [(math.cos((i + .5) * 2 * math.pi / n) * r * sx, math.sin((i + .5) * 2 * math.pi / n) * r * sy) for i in range(n)]


def wing(b, name, s, root, lead, trail, eye, size, back, tilt):
    """a wing as one bent sheet between its front edge and its back edge, both given as (outward, up) from the root; eye = where it stares from"""
    turn = lambda u, v: np.array(((root[0] + u * math.cos(back)) * s, root[1] + u * math.sin(back) + .035 * u * u, root[2] + v))      # noqa: E731
    b.part(name, "Body", "part", "flap", tuple(turn(0, 0)))
    b.part(name + "Glow", name, "glow", glow=LIGHT)
    m, cols = 9, (0, .32, .62, .86, 1)
    a, c = (curve([(u, v, 0) for u, v in q], m)[:, :2] for q in (lead, trail))
    c[1:-1] += (c - a)[1:-1] * np.where(np.arange(1, m) % 2, .10, -.05)[:, None]                                  # a notched back edge
    grid = [[turn(*(p * (1 - t) + q * t)) + (0, -.16 * math.sin(math.pi * t) * min(1, i / 3), 0) for t in cols] for i, (p, q) in enumerate(zip(a, c))]
    sheet = F.bare([_insect.sheet(grid, .11)])
    far = np.linalg.norm(a - a[0], axis=1).max()
    o = turn(0, 0)
    sheet.paint(lambda p, n: ramp([(0, LEAF), (.25, MINT), (.7, (206, 252, 186)), (1, CREAM)], np.linalg.norm(p - o, axis=1) / far))
    for i in range(2, m):                                   # the back edge and the tip in violet: four pieces to each field of the sheet
        for j in range(4):
            if j == 3 or i == m - 1:
                for k in range(4):
                    sheet.c[(i * 4 + j) * 4 + k] = np.array(PLUM if j == 3 else VIOLET, float)
    e = turn(*eye)
    near = [q for q in sheet.q if math.hypot(*(q.mean(0) - e)[[0, 2]]) < 1.1 * size and F.normal(q)[1] < -.3]
    n = sum(F.normal(q) for q in near)
    n /= np.linalg.norm(n)
    e[1] = np.mean([q.mean(0)[1] for q in near]) + .055
    right = np.cross(-n, (0, 0, 1))
    right /= np.linalg.norm(right)
    up, q = np.cross(right, -n), math.radians(tilt * s)
    right, up = right * math.cos(q) + up * math.sin(q), up * math.cos(q) - right * math.sin(q)
    # the eye goes through the wing, so it stares from both sides
    disc = lambda pts, deep: hull([e + right * x * s * size + up * y * size + n * d for x, y in pts for d in (-deep, deep)])     # noqa: E731
    for r, col in ((1.26, PLUM), (.95, CREAM)):
        sheet.mark([window(e, -n, round_(r * size, 8, 1.2, .92), roll=tilt * s)], col, False, facing=(0, 0, 0), least=-1)
    b.put(name, sheet, studs=False)
    b.solid(name, [disc(round_(.76, 8, 1.2, .95), .13)], DEEP)
    b.solid(name + "Glow", [disc(round_(.58, 8, 1.2, .95), .17)], LIGHT)
    b.solid(name, [disc([(0, .52), (.14, 0), (0, -.52), (-.14, 0)], .21), disc([(-1.20, -.10), (-1.10, .26), (1.10, 1.02), (1.30, .60), (.2, .34)], .25)], chitin)     # the slit, and a brow that makes it stare
    # the front edge is a rib of chitin with thorns
    b.solid(name, [loft([turn(*p) for p in a], [.20, .19, .17, .15, .13, .11, .09, .08, .07, .04], 5, (0, 1, 0))], chitin)
    return turn, a, c


def build():
    b = F.Beast("LunaMoth", "Legendary", 8.0, 7.6)
    b.part("Body", None, "part", "hover", (0, 0, 4.9))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    body = F.skin([blob((0, .10, 4.85), (.74, .70, .86)), *both(blob((.46, .10, 5.10), (.46, .52, .50))), loft([(0, .05, 5.0), (0, -.15, 5.5), (0, -.35, 5.8)], [.55, .46, .40], 8)], 220, .06, 2, True).paint(chitin)
    b.put("Body", body)
    b.solid("Body", F.scutes([(0, -.05, 5.35), (0, -.02, 4.95), (0, .06, 4.52), (0, .16, 4.12)], [.42, .46, .40, .3], [.52, .56, .50, .4], lambda i: (0, -1, -.1)), lambda c, n: mix((196, 214, 168), CREAM, .5 + .5 * n[:, 2]))
    # the ruff of a queen: three rows of thick fur round neck and shoulders
    line = lambda z, r, d: [(math.sin(a) * r, .05 - math.cos(a) * d, z) for a in np.radians(np.linspace(0, 180, 7))]      # noqa: E731
    ruff = [(0, (214, 160, 190)), (.30, (248, 226, 208)), (1, (255, 252, 232))]
    b.put("Body", H.fur(body, [line(5.12, 1.0, .9), line(5.42, .9, .8), line(5.72, .7, .7)], lambda p, n: np.array((n[0] * .9, n[1] * .8, -1)), .96, 6, ruff, "lock", 3, True, thick=.50, lift=1.3, full=1.6), studs=False)
    # ---- the hind body hangs down and curls forward, ring over ring, a sting at its end
    b.part("Tail", "Body", "part", "sway", (0, .20, 4.3))
    b.part("TailGlow", "Tail", "glow", glow=LIGHT)
    line = curve([(0, .15, 4.45), (0, .55, 3.70), (0, .82, 2.80), (0, .62, 1.90), (0, .02, 1.36), (0, -.62, 1.42)], 9)
    w = [.52, .66, .72, .70, .64, .56, .46, .35, .24, .10]
    b.solid("Tail", [loft(line, [q * .80 for q in w], 8, (1, 0, 0))], DEEP)
    for i in range(8):
        p, q = line[i], line[i + 1]
        b.solid("Tail", [loft([p - (q - p) * .06, p + (q - p) * .55, p + (q - p) * .86], [w[i] * .88, w[i] * 1.04, w[i + 1] * 1.02], 8, (1, 0, 0))], (lambda c, n: mix(LEAF, MINT, .5 + .5 * n[:, 2])) if i % 2 else chitin)
    d = line[-1] - line[-2]
    d /= np.linalg.norm(d)
    b.solid("TailGlow", [horn([line[-1] - d * .20, line[-1] + d * .45, line[-1] + d * .95 + (0, 0, .30)], .17, 5, 4, up=(1, 0, 0), full=.5)], LIGHT)

    # lights along the hind body, a jewel on the ruff, stardust that circles her
    for i in (1, 3, 5):
        p, t, side = F.along(line, i)
        for s in (1, -1):
            d_ = side * s - np.cross(side, t) * .35 * (1 if np.cross(side, t)[1] > 0 else -1)
            b.put("TailGlow", G.place(G.stone(.13 - .008 * i, LIGHT, 6, .5), p + d_ / np.linalg.norm(d_) * w[i] * 1.03, d_), studs=False)
    jewel, shine = G.split(G.place(G.tag(.80, G.GOLD, LIGHT, LIGHT), (0, -1.02, 5.02), (0, -1, -.10)), LIGHT)
    b.put("Body", jewel, studs=False)
    b.put("BodyGlow", shine, studs=False)
    b.part("Dust", "Body", "part", "orbit", (0, .2, 3.0))
    b.part("DustGlow", "Dust", "glow", glow=LIGHT)
    for i in range(7):
        a = 2 * math.pi * i / 7
        c = np.array((math.sin(a) * 1.55, .55 - math.cos(a) * 1.55, 2.6 + .5 * math.sin(2.3 * i)))
        b.solid("DustGlow" if i % 2 else "Dust", [F.gem(c, (math.sin(a), -math.cos(a), 0), 4, (.20, .13, .16)[i % 3], .05, .05)], LIGHT if i % 2 else CREAM)

    # ---- wings
    back = math.radians(16)
    fore = ([(0, 0), (.95, 1.30), (2.30, 2.70), (3.70, 3.40), (4.95, 3.55)], [(0, -.45), (1.05, -.35), (2.45, -.20), (3.85, .85), (4.95, 3.40)])
    hind = ([(.1, 0), (1.55, .10), (2.75, -.62), (2.95, -1.75), (2.60, -2.75), (3.05, -3.95), (2.75, -5.10)], [(0, -.45), (.42, -1.15), (.95, -2.05), (1.55, -2.75), (1.95, -3.20), (2.35, -4.10), (2.62, -5.05)])
    for s, tag in ((1, "L"), (-1, "R")):
        t, a, _ = wing(b, "Wing" + tag, s, (.34, .12, 5.12), *fore, (2.72, 1.28), .92, back, 16)
        for i in (3, 5, 7):
            p, n = t(*a[i]), t(*a[i]) - t(*(a[i] - np.array((-.30, .42))))
            n /= np.linalg.norm(n)
            along = t(*a[i + 1]) - t(*a[i - 1])
            b.put("Wing" + tag, G.fin(p - n * .04, n + along * .25, along, (.80, .50, .66)[i % 3], .22, IVORY), studs=False)
        b.spot("Eye" + tag, t(2.72, 1.28), "Wing" + tag)
        t, a, _ = wing(b, "Fin" + tag, s, (.34, .42, 4.72), *hind, (1.90, -1.25), .56, back + .10, 10)
        b.spot("Tail" + tag, t(2.7, -4.9), "Fin" + tag)

    # ---- four arms: the upper pair raised like scythes, the lower pair ready to grasp
    for s, tag in ((1, "L"), (-1, "R")):
        for n, hip, knee, foot, r in (("1", (.52, -.32, 5.05), (1.42, -1.00, 5.62), (1.30, -2.35, 5.02), .26), ("2", (.50, -.34, 4.52), (1.30, -.95, 4.12), (.92, -1.85, 3.22), .22)):
            hip, knee, foot = (np.array(p) * (s, 1, 1) for p in (hip, knee, foot))
            b.part("Leg" + n + tag, "Body", "part", "wave", tuple(hip))
            b.part("Shin" + n + tag, "Leg" + n + tag, "part", "wave", tuple(knee))
            d, k = knee - hip, foot - knee
            b.solid("Leg" + n + tag, [loft([hip - d * .15, hip + d * .3, hip + d * .8, knee], [r * .9, r * 1.2, r, r * .75], 6, (0, -1, 0))], chitin)
            b.solid("Leg" + n + tag, [horn([hip + d * q, hip + d * (q + .06) + (0, .05, r * 1.6), hip + d * (q + .02) + (0, .15, r * 2.8)], r * .5, 4, 2, up=(1, 0, 0), full=.3) for q in (.45, .72)], MINT)
            b.solid("Shin" + n + tag, [blob(knee, (r * .85,) * 3), loft([knee, knee + k * .35, knee + k * .72], [r * .7, r * .95, r * .6], 6, (0, 0, 1))], chitin)
            t = k / np.linalg.norm(k)
            for q in (.24, .36):                            # bangles of a queen
                b.solid("Shin" + n + tag, [_moon.ring(knee + k * q, k, r * 1.02, .035, 7, 1.4)], (255, 204, 92))
            for q in (-1, 1):                               # two scythes to a hand
                w = knee + k * .68 + (q * r * .8, 0, 0)
                b.solid("Shin" + n + tag, [horn([w, w + t * .50 + (q * r * .9, 0, .16), w + t * .95 + (q * r * .8, 0, -.10), w + t * 1.05 + (q * r * .3, 0, -.52)], r * 1.05, 5, 4, up=(1, 0, 0), full=.55)], lambda c, n_: mix((206, 150, 186), CREAM, np.clip(np.linalg.norm(c - w, axis=1) / (r * 5), 0, 1)))

    # ---- head: a narrow mask with mandibles, antlers like combs
    f = _head.Face(b, (0, -.52, 6.02), 1.16, LIGHT, 8)
    brow = hull([(.05, -.60, .40), (.09, -.88, .32), (.50, -.52, .56), (.74, -.05, .74), (.58, -.34, .38), (.09, -.78, .22), (.30, -.08, .60)])
    head = f.skull([hull([(.30, .38, .46), (.44, -.25, .50), (.56, .02, .16), (.52, -.42, .02), (.32, .34, -.32), (.26, -.66, -.30), (.14, -.80, -.04), (.12, -.78, -.42)], True), *both(brow)], 280, chitin, DEEP, .04)
    f.eyes(head, (.34, -.62, .16), (-.55, .80, -.14), [(-.32, -.18), (-.22, .10), (.26, .30), (.42, .10), (.20, -.22)], [(-.23, -.12), (-.14, .05), (.22, .21), (.31, .08), (.14, -.15)], DEEP, PLUM)
    b.put("Head", head)
    b.solid("Head", f.h(*both(horn([(.20, -.66, -.26), (.50, -.94, -.44), (.42, -1.34, -.68), (.04, -1.50, -.78)], .21, 5, 4, up=(0, 0, 1), full=.5), horn([(.10, -.70, -.38), (.16, -.86, -.66), (.04, -.98, -.86)], .08, 4, 3, up=(0, 1, 0), full=.4))), lambda c, n: mix(CREAM, (226, 196, 190), .5 - .5 * n[:, 2]))
    b.solid("HeadGlow", f.h(hull([(0, -.84, .50), (.10, -.72, .42), (-.10, -.72, .42), (0, -.62, .78), (0, -.80, .28), (0, -.6, .4)])), LIGHT)
    b.put("Head", G.place(G.brow(.62 * f.K, G.GOLD, [(0, DEEP), (.5, PLUM), (1, VIOLET)], (255, 160, 214)), f.at((0, -.84, .50)), (0, -1, .55)), studs=False)      # the diadem of a queen
    for s, tag in ((1, "L"), (-1, "R")):
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(f.at((.26 * s, -.20, .50))))
        stem = curve([(.24, -.20, .46), (.62, -.34, 1.08), (1.26, -.30, 1.66), (2.10, -.06, 1.92)], 9)
        comb = [loft(stem, np.linspace(.15, .07, 10), 5, (0, 1, 0))]
        for i in range(1, 9):
            p, t, _ = F.along(stem, i)
            up, q = np.cross((0, 1, 0), t), .74 * math.sin(math.pi * (i + .8) / 10.2) + .10
            for e in (1, -1):
                w = p + (up * e * .82 + t * .55) * q
                comb.append(loft([p, p * .4 + w * .6, w], [(.08, .05), (.17, .055), 0], 4, (0, 1, 0), 0))
        b.solid("Ear" + tag, f.h(*(comb if s > 0 else [F.flip(q) for q in comb])), lambda c, n: ramp([(0, (232, 200, 150)), (1, CREAM)], (c[:, 2] - f.P[2]) / 1.8))
    b.spot("Head", f.at((0, -.8, 0)), "Head")
    return b
