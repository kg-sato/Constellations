"""IcefallKoi (Sacred): a koi half way to becoming a dragon. Orange saddles on white, gold gill plates and whiskers, horns of ice, veil fins that freeze at their edges.

MOVE: coils down (0.0 to 0.4 s), leaps in a high arc with its fins spread and lands where it was (0.4 to 1.5 s), its tail veil follows and settles (1.5 to 2.2 s).
EFFECT: from TailTip and both fins a curtain of water along the arc that freezes from deep blue to white at 1.2 s and falls to pieces of ice at 1.7 s; gold sparks at Pearl."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, gem, horn, hull, loft, mix, move, ramp, window
from beasts import _face as H
from beasts import _gear as G
from beasts import _ice as I

ORANGE, RED, SNOW, SHADE = (255, 112, 34), (214, 52, 24), (252, 250, 252), (178, 190, 226)
GOLD, BRASS = (255, 206, 70), (216, 136, 30)
LIGHT = (130, 240, 255)
VEIL = [(0, RED), (.22, ORANGE), (.50, (255, 176, 96)), (.68, (252, 246, 244)), (.84, I.SKY), (1, I.BLUE)]


def scale(c, n):
    return mix(SNOW, SHADE, np.clip(.25 - .75 * n[:, 2], 0, 1))


def gold(c, n):
    return mix(BRASS, GOLD, .45 + .55 * n[:, 2])


def fins(b, part, spines, sag=.20, far=None, m=lambda q: q, r=.10):
    """a veil between spines that share a root; the spines end in ice"""
    far = far or max(np.linalg.norm(np.array(s[-1], float) - s[0]) for s in spines)
    for p, q in zip(spines, spines[1:]):
        shape = m(F.web(p, q, sag=sag, billow=.14, rows=4, thick=.05)[0])
        o = m((np.array([p[0]], float), []))[0][0]
        b.put(part, F.bare([shape]).paint(lambda c, n: ramp(VEIL, np.linalg.norm(c - o, axis=1) / far * 1.04)), studs=False)
    for p in spines:
        b.solid(part, [m(loft(curve(p, 4), [r, r * .85, r * .7, r * .5, r * .3], 5, (0, 1, 0)))], lambda c, n: mix(RED, ORANGE, .5 + .5 * n[:, 2]))
        e, d = np.array(p[-1], float), np.array(p[-1], float) - p[-2]
        d /= np.linalg.norm(d)
        a, z = (m((np.array([v]), []))[0][0] for v in (e - d * .22, e + d * .42))
        I.grow(b, part, a, z, r * 1.15, low=.25)


def build():
    b = F.Beast("IcefallKoi", "Sacred", 8.0, 7.7)

    # ---- the body swims in one long wave: the head high, the belly low, the tail high again
    line = curve([(0, -2.45, 4.75), (0, -2.05, 3.75), (.18, -1.0, 2.75), (.34, .45, 2.30), (.10, 1.95, 2.75), (-.30, 3.05, 3.85), (-.22, 3.62, 5.05)], 12)
    thick = np.interp(np.arange(13), [0, 2, 4, 6, 8, 10, 12], [.78, 1.02, 1.16, 1.10, .84, .56, .30])
    ups = []
    for i in range(13):
        t = F.along(line, i)[1]
        ups.append(np.array((0, -t[2], t[1])) / math.hypot(t[1], t[2]))
    seg = {"Body": (0, 6), "Tail": (6, 9), "Tail2": (9, 12)}
    b.part("Body", None, "part", "swim", (0, -.6, 2.7))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    b.part("Tail", "Body", "part", "swish", tuple(line[6]))
    b.part("Tail2", "Tail", "part", "swish", tuple(line[9]))
    # where the orange lies: from a place on the line down to a height on the flank, a jagged border
    low = {0: .1, 1: -.35, 2: -.05, 3: .45, 4: .9, 5: .30, 6: -.40, 7: .0, 8: .9, 9: .25, 10: -.5, 11: -.2, 12: -.6}
    skins = {}
    for name, (i0, i1) in seg.items():
        own = [loft(line[i0:i1 + 1], [(q * .86, q * 1.06) for q in thick[i0:i1 + 1]], 9, (0, 0, 1) if name == "Body" else (0, -1, 0))]
        if i0:
            own.append(blob(line[i0], (thick[i0] * .90, thick[i0], thick[i0])))
        else:
            own += both(blob((.42, -1.5, 3.05), (.52, .75, .8), (-35, 0, 0)))
        s = F.skin(own, {"Body": 420, "Tail": 190, "Tail2": 140}[name], .05, 2).paint(scale)
        for lift, col in ((0, ORANGE), (.42, RED)):
            for i in range(max(i0 - 1, 0), min(i1 + 1, 12)):
                a, z = ((line[j] + ups[j] * w)[1:] for j, w in ((i, thick[i] * (low[i] + lift)), (i + 1, thick[i + 1] * (low[i + 1] + lift))))
                y, x = ((line[j] + ups[j] * 1.8 * thick[j])[1:] for j in (i, i + 1))
                if low[i] < .85 or low[i + 1] < .85:
                    s.mark([window((0, 0, 0), (-1, 0, 0), [a, z, x, y])], col, **F.ROUND)
        b.put(name, s)
        skins[name] = s
        b.solid(name, F.scutes(line[i0:i1 + 1], thick[i0:i1 + 1] * .66, thick[i0:i1 + 1] * .98, lambda i: -ups[i0 + i], .09), lambda c, n: mix((244, 190, 96), (255, 236, 176), .55 + .45 * n[:, 2]))
    for i in (2, 4, 6, 8, 10):                              # a line of light along the flank
        for s in (1, -1):
            p = line[i] + (s * thick[i] * .86, 0, 0) - ups[i] * thick[i] * .18
            part = "Body" if i < 6 else "Tail" if i < 9 else "Tail2"
            if part != "Body":
                b.part(part + "Glow", part, "glow", glow=LIGHT)
            b.solid(part + "Glow", [gem(p, (s, 0, 0), 4, .24 - .012 * i, .09, .10)], LIGHT)

    # ---- a sail of ice along the back
    for name, idx in (("Body", (1, 2, 3, 4, 5)), ("Tail", (6, 7, 8)), ("Tail2", (9, 10, 11))):
        spines = []
        for i in idx:
            t, q = F.along(line, i)[1], (1.25, 1.55, 1.55, 1.35, 1.15, 1.0, .9, .78, .66, .56, .46)[i - 1]
            o = line[i] + ups[i] * thick[i] * .85
            spines.append([o, o + ups[i] * q * .55 + t * q * .18, o + ups[i] * q + t * q * .62])
        for p, q in zip(spines, spines[1:]):
            shape = F.web(p, q, sag=.22, billow=0, rows=2, thick=.09)[0]
            b.put(name, F.bare([shape]).paint(lambda c, n: I.step(.05 + .75 * np.linalg.norm(c - (p[0] + q[0]) / 2, axis=1) / np.linalg.norm(p[2] - p[0]) + .3 * (I.chance(c) - .5))), studs=False)
        for p in spines:
            I.grow(b, name, p[0] - (p[1] - p[0]) * .3, p[2] + (p[2] - p[1]) * .3, .13, low=.0, up=(1, 0, 0))

    # ---- fins like wings
    for s, tag in ((1, "L"), (-1, "R")):
        root = np.array((.70, -1.45, 2.95))
        b.part("Fin" + tag, "Body", "part", "flap", tuple(root * (s, 1, 1)))
        spines = [[root, (1.9, -1.75, 4.0), (3.35, -1.15, 5.0)], [root, (2.2, -1.2, 3.35), (4.05, -.05, 3.75)], [root, (2.0, -.65, 2.65), (3.75, .95, 2.3)], [root + (0, .15, -.1), (1.45, -.25, 2.0), (2.65, 1.25, 1.1)]]
        fins(b, "Fin" + tag, spines, .20, 3.9, (lambda q: q) if s > 0 else flip, .13)
        b.put("Fin" + tag, F.skin([(lambda q: q if s > 0 else flip(q))(blob(root + (.05, 0, 0), (.42, .5, .5)))], 60, .05).paint(lambda c, n: mix(RED, ORANGE, .5 + .5 * n[:, 2])))
        b.spot("Fin" + tag, (3.6 * s, .1, 3.6), "Fin" + tag)
    # the tail: a double veil
    e = line[-1]
    for s in (1, -1):
        m = lambda q: (q[0] * (s, 1, 1) + e, q[1] if s > 0 else [tuple(reversed(f)) for f in q[1]])                  # noqa: E731
        fins(b, "Tail2", [[(0, 0, 0), (.55, .35, 1.25), (1.35, 1.10, 2.35)], [(0, 0, 0), (1.05, .95, 1.0), (2.35, 2.35, 1.35)], [(0, 0, 0), (.85, 1.20, .25), (1.85, 2.75, -.15)], [(0, 0, 0), (.35, .95, -.25), (.75, 2.05, -1.15)]], .22, 2.95, m, .10)

    # ---- the head of a dragon, the mouth of a carp
    P, K = np.array((0, -2.75, 5.10)), 1.32
    h = H.placed(P, K, (10, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(P + (0, .25, -.15)))
    skull = hull([(.40, .55, .44), (.46, -.36, .52), (.66, .05, .14), (.64, -.48, .02), (.48, .50, -.36), (.44, -.55, -.22)], True)
    snout = hull([(.30, -.40, .42), (.22, -1.22, .22), (.40, -1.36, .16), (.44, -1.30, -.04), (.42, -1.20, -.16), (.20, -1.48, -.02), (.18, -1.42, .20), (.46, -.5, -.18)], True)
    lip = both(hull([(.10, -1.30, .24), (.40, -1.26, .22), (.14, -1.60, .16), (.40, -1.48, .10), (.12, -1.56, .0), (.42, -1.40, -.04)]))
    brow = hull([(.10, -.62, .46), (.15, -.92, .40), (.60, -.58, .60), (.80, .02, .74), (.68, -.40, .40), (.14, -.84, .28), (.40, -.10, .60)])
    head = F.skin(h(skull, snout, *lip, *both(brow)), 440, .038, 1, True).paint(scale)
    H.roof(head, (150, 30, 40), lambda c, n: n[2] < -.55 and c[1] < P[1] - .42 * K and c[2] < P[2] + .1)
    top = h((np.array([(0, -.4, .5)]), []))[0][0][0]
    head.mark([window(top, (0, .25, -1), [(-.62, -.95), (.62, -.95), (.95, 0), (.8, 1.6), (-.8, 1.6), (-.95, 0)], up=(0, 1, 0), deep=.62)], ORANGE, False)
    head.mark([window(top, (0, .25, -1), [(0, -1.5), (.34, -.6), (.30, 1.6), (-.30, 1.6), (-.34, -.6)], up=(0, 1, 0), deep=.62)], RED, False)
    H.eyes(b, head, h((np.array([(.46, -.70, .20)]), []))[0][0][0], (-.50, .84, -.16), LIGHT, ORANGE)
    b.solid("HeadGlow", h(gem((0, -.70, .56), (0, -.5, .85), 4, .30, .12, .12)), LIGHT)
    for s in (1, -1):                                       # gill plates of gold, one over the other, thorns of ice at the rim
        for i in range(3):
            x, y, q = .60 + .05 * i, .08 + .26 * i, 1 - .10 * i
            g = h(hull([(x - .20, y - .42, .22 * q), (x - .20, y - .30, -.42 * q), (x + .10, y - .30, .20 * q), (x + .10, y - .22, -.34 * q), (x + .20, y + .20, .34 * q), (x + .22, y + .24, -.10), (x + .16, y + .14, -.52 * q), (x - .1, y + .1, .3 * q), (x - .1, y + .1, -.45 * q)]))[0]
            b.solid("Head", [g if s > 0 else flip((g[0], g[1]))], gold if i != 1 else (lambda c, n: mix(RED, ORANGE, .5 + .5 * n[:, 2])))
    for y, z, r in ((.62, .36, .12), (.78, -.02, .14), (.66, -.40, .11)):
        at, tip = h((np.array([(.72, y, z), (1.18, y + .72, z * 1.7)]), []))[0][0]
        I.grow(b, "Head", at, tip, r * K, True, low=.15)
    for path, r in (([(.30, .16, .44), (.52, .80, .86), (.74, 1.45, 1.02), (.70, 2.05, 1.46)], .17), ([(.60, 1.02, .92), (.92, 1.30, 1.28), (.98, 1.42, 1.72)], .11), ([(.42, .52, .70), (.40, .72, 1.10), (.34, .80, 1.42)], .10)):
        for s in (1, -1):
            q = h(*[horn([np.array(p) * (s, 1, 1) for p in path], r, 5, 5, up=(1, 0, 0), full=.5)])[0]
            a, z = h((np.array([path[0], path[-1]], float) * (s, 1, 1), []))[0][0]
            b.solid("Head", [q], I.tone(a, z, .4))
    # whiskers of gold: long, they wave with the head
    b.part("Whiskers", "Head", "face", "wave", tuple(h((np.array([(0, -1.3, 0)]), []))[0][0][0]))
    for path, r in (([(.36, -1.34, .06), (.86, -1.86, .22), (1.42, -1.70, -.10), (1.86, -1.15, .10), (2.25, -.80, .62)], .085), ([(.36, -1.24, -.12), (.70, -1.56, -.34), (1.0, -1.42, -.80), (1.22, -1.0, -1.04)], .065)):
        b.solid("Whiskers", h(*both(horn(path, r, 5, 8, up=(0, 0, 1), full=.6))), gold)
    hinge = np.array((0, -.22, -.18))
    b.part("Jaw", "Head", "part", "snap", tuple(h((hinge[None], []))[0][0][0]))
    open_ = lambda *q: h(*[move(s, rot=(28, 0, 0), about=hinge) for s in q])                                        # noqa: E731
    jaw = F.skin(open_(hull([(.44, -.10, -.18), (.40, -.20, -.52), (.36, -1.28, -.20), (.34, -1.32, -.36), (.18, -1.48, -.20), (.16, -1.46, -.38), (.22, -1.1, -.58)], True)), 150, .035, 1, True).paint(scale)
    a = math.radians(38)
    b.put("Jaw", H.roof(jaw, (196, 48, 56), lambda c, n: n @ np.array((0, -math.sin(a), math.cos(a))) > .8))
    b.part("HeadFace", "Head", "face")
    b.solid("HeadFace", h(*both(horn([(.30, -1.38, -.02), (.32, -1.44, -.24), (.30, -1.38, -.44)], .08, 5, 3, up=(0, 1, 0), full=.45)), *H.teeth((.40, -1.16, -.12), (.44, -.55, -.14), 5, .20, .055)), (255, 252, 242))
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", open_(*H.teeth((.24, -1.38, -.22), (.38, -.50, -.20), 6, -.22, .055, .7)), (255, 252, 242))
    b.spot("Mouth", h((np.array([(0, -1.4, -.3)]), []))[0][0][0], "Jaw")
    b.spot("Pearl", h((np.array([(0, -.75, .6)]), []))[0][0][0], "Head")
    b.spot("TailTip", e + (0, 1.6, .8), "Tail2")
    # ---- the dragon's pearl floats over its brow in two crossed gold rings; gold rings and a pendant on the tail
    mid = at_ = h((np.array([(0, -.72, 1.42)]), []))[0][0][0]
    b.part("Pearl", "Head", "part", "float", tuple(mid))
    b.part("PearlGlow", "Pearl", "glow", glow=LIGHT)
    b.solid("PearlGlow", [blob(mid, (.34,) * 3)], LIGHT)
    for tilt in (28, -62):
        hoop = []
        for i in range(12):
            q0, q1 = (2 * math.pi * (i + e) / 12 for e in (0, 1))
            hoop.append(hull([(math.sin(q) * r, -math.cos(q) * r, z) for q in (q0, q1) for r, z in ((.50, .035), (.50, -.035), (.58, .055), (.58, -.055))]))
        b.solid("Pearl", [move(s, mid, (tilt, 20, 0)) for s in hoop], gold)
    b.put("Tail2", G.neck_rings(skins["Tail2"], [line[10], line[11] * .8 + line[12] * .2], 2, .16), studs=False)
    b.put("Tail", G.strap(skins["Tail"], line[7] * .5 + line[8] * .5, line[8] - line[7], .22, G.GOLD, None, .10), studs=False)
    return b
