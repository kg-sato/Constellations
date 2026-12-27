"""RelicPlesio (Secret): the sea titan that slept so long that a city was built on it and sank again. A neck like a tower, a crown of a drowned king between coral
antlers, and on its back the ruin itself: a round temple over a heart of light, its broken roof ring floating above the columns, light running down the flanks
like waterfalls, coral, barnacles and weed. Star signs glow on neck and flippers.
MOVE: it dives until its temple almost goes under (0.6 s), surfaces with its neck like a tower and the jaw wide open (0.98 s), holds there while roof ring and
heart turn (to 1.65 s), sinks back with one beat of all four flippers (1.95 s).
EFFECT: at 0.94 s a pillar of turquoise water light (64, 224, 200) stands on the ruin (Temple), water falls round it, stars circle it, a wide ring of waves runs
out under it; bubbles with the last beat. Written in src/client/Pets/Moves/S13.luau."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _hair as H  # noqa: E402
import _s12_zodiac as Z  # noqa: E402
import _s13_time as T  # noqa: E402
import _s7_face as E  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, curve, horn, hull, loft, stroke, window  # noqa: E402

A = np.array
AQUA, PALE, DEEP, ABYSS = (38, 172, 172), (118, 228, 208), (14, 98, 122), (9, 46, 78)
SAND, CREAM, LIGHT, MOUTH = (250, 214, 122), (255, 244, 206), (64, 240, 216), (110, 34, 78)
GOLD = [(0, (140, 88, 34)), (.5, (244, 190, 74)), (1, (255, 240, 168))]
ROCK = [(0, (70, 92, 104)), (.5, (168, 184, 178)), (1, (244, 240, 220))]
CORAL = [(0, (206, 120, 60)), (.5, (255, 196, 96)), (1, (255, 250, 220))]
FIN = [(0, ABYSS), (.35, DEEP), (.72, AQUA), (1, (214, 255, 240))]
WEED = [(0, (10, 70, 84)), (.5, (24, 140, 124)), (1, (120, 226, 150))]
hide = lambda c, n: F.ramp([(-1, SAND), (-.55, SAND), (-.40, PALE), (.05, AQUA), (.55, DEEP), (1, ABYSS)], n[:, 2])        # noqa: E731


def star_sign(ground, name, at, look, size, wide=.05):
    """one of our own star signs (_gear.SIGNS), laid on a surface as lines of light -> closed shapes"""
    look = T.unit(look)
    r, u = Z.plane(look)
    out = []
    for line in G.SIGNS[name]:
        got = [ground.hit(A(at, float) + (r * x + u * z) * size - look * 3, look) for x, z in line]
        got = [g for g in got if g]
        if len(got) > 1:                                    # a closed line ends a little before its start, so that no two faces meet
            p = A([g[0] + g[1] * .03 for g in got])
            p[-1] = p[-1] * .93 + p[-2] * .07
            out.append(loft(p, [(wide, .06)] * len(p), 4, -look, 0))
    return out


def column(at, high, r, broken=False, lean=(0, 0)):
    """a round column with a foot and a capital; broken = it ends in a jagged edge"""
    a = np.arange(8) * math.pi / 4
    row = lambda k, t: A(at, float) + np.c_[np.sin(a) * r * k + lean[0] * t, np.cos(a) * r * k + lean[1] * t, np.full(8, t * high)]     # noqa: E731
    if broken:
        top = row(.84, 1)
        top[:, 2] += A([.10, -.16, .06, .20, -.10, .14, -.20, .02]) * high * .6
        rows, lev = [row(1.4, 0), row(1.4, .10), row(1.0, .15), top, row(.2, .86)[:1]], (.3, .5, .95, .6, .9, .9)
    else:
        rows, lev = [row(1.4, 0), row(1.4, .08), row(1.0, .12), row(.84, .84), row(1.35, .91), row(1.42, 1)], (.3, .5, .95, .6, .8, .7, .9)
    return G.solid(rows, lambda i, k: G.ink(GOLD if not broken and i in (3, 4) else ROCK, lev[i + 1], 1.06 - .14 * (k % 2)))


def flipper(b, name, path, chord, thick, side):
    """a wing for the sea: a flat skin with a gold front edge, long bones and a star sign"""
    c = curve(path, 6)
    s = np.linspace(0, 1, 7)
    w, h = np.interp(s, np.linspace(0, 1, len(chord)), chord), np.interp(s, np.linspace(0, 1, len(thick)), thick)
    m = (lambda q: q) if side > 0 else F.flip
    b.part(name, "Body", "part", "flap", tuple(A(path[0]) * (side, 1, 1)))
    b.part(name + "Glow", name, "glow", glow=LIGHT)
    root = A(path[0], float)
    long = np.linalg.norm(A(path[-1]) - root)
    far = lambda p: np.linalg.norm(p * (side, 1, 1) - root, axis=1) / long          # noqa: E731
    skin = F.skin([m(loft(c, [(a, q) for a, q in zip(w, h)], 8, (0, 0, 1)))], 150, .05, 1).paint(lambda p, n: F.mix(F.ramp([(0, DEEP), (.35, AQUA), (.8, PALE), (1, (230, 255, 244))], far(p)), SAND, np.clip(-n[:, 2] * 1.3 - .3, 0, 1)))
    b.put(name, skin)
    t = np.gradient(c, axis=0)
    front = np.cross(t, (0, 0, 1.0))
    front /= np.linalg.norm(front, axis=1)[:, None]
    b.solid(name, [m(loft(c + front * (w * .93)[:, None], [(.17, .13), (.19, .14), (.17, .13), (.15, .12), (.13, .10), (.10, .08), (.03, .03)], 6, (0, 0, 1)))], lambda p, n: F.mix(G.ink(GOLD, .3), G.ink(GOLD, 1), np.clip(.45 + .6 * n[:, 2], 0, 1)))
    for q in (-.20, .45):                              # bones under the skin
        b.solid(name, [m(loft((c - front * (w * q)[:, None] + (0, 0, 1) * (h * (.92 - .5 * q * q))[:, None])[1:6], [(.09, .07), (.09, .07), (.08, .06), (.06, .05), (.02, .02)], 4, (0, 0, 1)))], G.ink(FIN, .15))
    b.solid(name + "Glow", star_sign(Z.Ground(skin), "star" if name.startswith("FinL") or name.startswith("FinR") else "drop", (c[2] * .6 + c[3] * .4) * (side, 1, 1), (-.45 * side, .05, -1), 1.15 * w[2]), LIGHT)
    for i in (2, 4):                                        # hooks on the front edge
        d = front[i] + T.unit(t[i]) * .5
        T.wear(b, name, (H.mirror if side < 0 else (lambda q: q))(G.fin(c[i] + front[i] * w[i] * .85, d, -T.unit(t[i]), .75, .24, GOLD, "blade", .4)))
    return c * (side, 1, 1)


def build():
    b = F.Beast("RelicPlesio", "Secret", 8.0, 13.0)

    # ---- body: broad and deep, dark above and gold below
    b.part("Body", None, "part", "swim", (0, .3, 4.0))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    body = F.skin([loft([(0, -3.0, 4.35), (0, -2.2, 4.15), (0, -1.1, 3.98), (0, .3, 3.92), (0, 1.7, 3.98), (0, 2.9, 4.10), (0, 3.8, 4.25)],
                        [(1.02, .98), (1.55, 1.18, 1.22), (1.98, 1.32, 1.42), (2.10, 1.38, 1.48), (1.80, 1.24, 1.28), (1.15, .90, .90), (.66, .56)], 10, square=.92),
                   *both(blob((1.30, -1.45, 3.85), (.85, .95, .62)), blob((1.15, 1.9, 3.85), (.75, .90, .55)))], 360, .08, 2, True).paint(hide)
    look = (-1, 0, 0)
    for i, y in enumerate((-2.2, .1, 1.1, 2.9)):        # dark flames on its flanks
        body.mark([window((0, y, 4.1), look, [(-.30, .9), (.28, .9), (.16, -.10), (-.10, -.75 + .25 * (i % 2)), (-.22, -.1)])], DEEP, **F.ROUND)
    b.put("Body", body)
    ground = Z.Ground(body)
    lamps = []                                              # a line of small lights along the flank
    for i, y in enumerate(np.linspace(-2.5, 3.2, 7)):
        g = ground.hit((4, y, 3.55 + .06 * abs(y)), (-1, 0, 0))
        if g:
            lamps += both(F.gem(g[0] + g[1] * .02, g[1], 4, .24 if i % 2 else .16, .08, .06))
    b.solid("BodyGlow", lamps, LIGHT)
    b.solid("Body", F.scutes([(0, y, z) for y, z in ((-2.9, 4.3), (-2.2, 4.1), (-1.4, 4.0), (-.6, 3.95), (.3, 3.92), (1.2, 3.95), (2.1, 4.0), (3.0, 4.1))], [.8, 1.1, 1.3, 1.4, 1.35, 1.15, .8, .5], [.92, 1.12, 1.28, 1.38, 1.40, 1.26, 1.02, .8], lambda i: (0, -.1, -1), .12), lambda c, n: F.mix((206, 150, 74), CREAM, np.clip(.75 + n[:, 2] * .8, 0, 1)))

    # ---- the ruin. A bed of rock, a round floor with steps, six columns, the heart of light
    c = A((0, .55, 5.22))
    a = (np.arange(12) + .5) * math.pi / 6
    rough = A([1, .90, 1.07, .94, 1.04, .88, 1.05, .96, 1.08, .90, 1.02, .95])
    row = lambda k, z, q=1: c + np.c_[np.sin(a) * k * (rough if q else 1) * .92, np.cos(a) * k * (rough if q else 1) * 1.12, np.full(12, z)]       # noqa: E731
    T.wear(b, "Body", G.solid([row(2.16, -.85), row(2.28, -.30), row(2.06, -.02), [c - (0, 0, .02)]], lambda i, k: G.ink(ROCK, (.0, .15, .45, .55)[i + 1], .80 - .10 * (k % 2))))
    for r, z in ((1.96, .16), (1.76, .32)):
        T.wear(b, "Body", G.solid([row(r, z - .22, 0), row(r, z, 0), [c + (0, 0, z)]], lambda i, k: G.ink(ROCK, (.4, .5, .92)[i + 1], 1 - .06 * (k % 2))))
    T.wear(b, "Body", T.ring(c + (0, 0, .33), (0, 0, 1), 1.02, .09, .05, LIGHT, 12), LIGHT)
    high = 3.05
    for i in range(6):
        q = math.radians(30 + 60 * i)
        p = c + (math.sin(q) * 1.36, math.cos(q) * 1.52, .30)
        short = {1: .62, 4: .40}.get(i)
        T.wear(b, "Body", column(p, high * (short or 1), .29, bool(short), (0, 0) if short else (.03 * math.sin(i * 2), .02)))
    for y0, z0, w in ((-1.72, 5.22, .62), (-2.02, 5.02, .70), (-2.30, 4.82, .78)):       # steps down to the neck
        T.wear(b, "Body", F.bare([hull([(x * w, y0 + e, z0 + k) for x in (-1, 1) for e in (-.22, .24) for k in (-.35, .0)])]).paint(lambda c_, n: F.mix(G.ink(ROCK, .35), G.ink(ROCK, .95), np.clip(n[:, 2], 0, 1))))
    # the roof ring has broken free: five pieces and a keystone turn above the columns
    top = c + (0, 0, high + .78)
    b.part("Roof", "Body", "part", "spin", tuple(top))
    for i, (a0, arc, dz) in enumerate(((4, 52, 0), (74, 44, .16), (140, 58, -.06), (214, 40, .12), (272, 66, .02))):
        n = 3
        t = np.radians(a0 + arc * np.arange(n + 1) / n)
        sec = ((1.10, -.22), (1.78, -.22), (1.90, .06), (1.80, .30), (1.10, .30))
        T.wear(b, "Roof", G.solid([[top + (math.sin(e) * r, math.cos(e) * r, z + dz) for r, z in sec] for e in t], lambda j, k: G.ink(ROCK if k not in (1, 2) else GOLD, (.35, .6, .85, .95, .5)[k % 5], 1 - .07 * (j % 2))))
    b.part("Core", "Body", "part", "spin", tuple(c + (0, 0, 1.75)))
    b.part("CoreGlow", "Core", "glow", glow=LIGHT)
    heart = c + (0, 0, 1.75)
    b.solid("CoreGlow", [blob(heart, (.60, .60, .76))] + [F.gem(heart + (math.sin(q) * .98, math.cos(q) * .98, .30 * math.sin(3 * q)), (math.sin(q), math.cos(q), 0), 4, .26, .08, .09) for q in (0, 2.1, 4.2)], LIGHT)
    T.wear(b, "Core", T.ring(heart, (.25, .1, 1), .82, .06, .08, GOLD, 12))
    # light runs over the edge of the floor and down its flanks
    falls = []
    # one curtain on each side that parts into three straight streams (never wavy ones side by side: they would look like bolts)
    for y, wide, start, end, thick in ((.45, .66, 0, 76, .06), (-.02, .13, 68, 104, .08), (.45, .19, 68, 148, .08), (.94, .12, 68, 122, .08)):
        on = G.girth(body, (0, y, 4.0), (0, 1, 0), .35)
        for s in (1, -1):
            pts = [p + o * .11 for p, o in (on(s * q) for q in np.linspace(start or 52, end, 3 if not start else 5))]
            if not start:
                falls.append(loft([A((s * 1.80, y, 5.38)), *pts], [(wide * k, thick) for k in (.86, .94, 1, 1)], 4, (s * .8, 0, .6), 0))
                continue
            falls.append(loft(pts, [(wide * k, thick) for k in (1.1, 1, .95, .95, .7)], 4, (s * .8, 0, .6), 0))
            falls.append(loft([pts[-1] + (s * .06, 0, -.16), pts[-1] + (s * .06, 0, -.40), pts[-1] + (s * .06, 0, -.54)], [0, wide * .8, 0], 4, (0, 1, 0)))
    b.solid("BodyGlow", falls, LIGHT)
    b.spot("Temple", c + (0, 0, 1.5), "Body")

    # what has grown there
    for x, y, z, k, seed in ((1.66, -.95, 5.02, 1.35, 1), (-1.64, 1.35, 5.02, 1.55, 2)):
        T.wear(b, "Body", G.coral((x, y, z), (x * .35, .12, 1), k, CORAL, 3, seed=seed))
    b.put("Body", G.barnacles(body, [(-1.4, -1.7, 4.9), (.8, 2.9, 4.8)], .46), studs=False)
    for s, y in ((1, .3),):
        b.put("Body", G.vine(body, [(1.2 * s, y - 1.4, 5.0), (1.75 * s, y - .2, 4.6), (1.7 * s, y + 1.0, 4.5), (1.0 * s, y + 2.2, 4.8)], .06, WEED, 6, seed=3), studs=False)

    flipper(b, "FinL", [(1.35, -1.55, 3.85), (2.85, -1.55, 3.20), (4.35, -.85, 1.95), (5.45, .45, .75)], (.80, 1.02, .86, .22), (.42, .32, .20, .07), 1)
    flipper(b, "FinR", [(1.35, -1.55, 3.85), (2.85, -1.55, 3.20), (4.35, -.85, 1.95), (5.45, .45, .75)], (.80, 1.02, .86, .22), (.42, .32, .20, .07), -1)
    flipper(b, "Fin2L", [(1.15, 1.95, 3.85), (2.40, 2.35, 3.25), (3.55, 3.20, 2.25), (4.25, 4.25, 1.35)], (.62, .80, .66, .16), (.34, .26, .16, .06), 1)
    flipper(b, "Fin2R", [(1.15, 1.95, 3.85), (2.40, 2.35, 3.25), (3.55, 3.20, 2.25), (4.25, 4.25, 1.35)], (.62, .80, .66, .16), (.34, .26, .16, .06), -1)

    # ---- the neck: two parts, a tower that bends like a swan's
    line = curve([(0, -2.75, 4.40), (0, -3.95, 4.95), (0, -4.55, 6.20), (0, -4.20, 7.65), (0, -3.85, 8.95), (0, -4.35, 10.05)], 14)
    r = np.interp(np.linspace(0, 1, 15), (0, .25, .6, 1), (1.06, .88, .70, .56))
    side = 1
    for name, up, i0, i1 in (("Neck", "Body", 0, 7), ("Neck2", "Neck", 7, 14)):
        b.part(name, up, "part", "nod", tuple(line[i0]))
        b.part(name + "Glow", name, "glow", glow=LIGHT)
        neck = F.skin([blob(line[i0], (r[i0] * .97,) * 3), loft(line[i0:i1 + 1], [(q * .94, q) for q in r[i0:i1 + 1]], 9, (0, 1, 0))], 190, .06, 1).paint(hide)
        neck.c = [F.ramp([(-1, SAND), (-.5, SAND), (-.3, PALE), (.1, AQUA), (.5, DEEP), (1, ABYSS)], float(F.normal(q) @ back(line, q.mean(0)))) for q in neck.q]
        b.put(name, neck)
        b.solid(name, F.scutes(line[i0:i1 + 1], r[i0:i1 + 1] * .66, r[i0:i1 + 1] * .92, lambda i, i0=i0: -back(line, line[i0 + i]), .12), lambda c_, n: F.mix((214, 158, 80), CREAM, np.clip(.62 + n[:, 2] * .6, 0, 1)))
        g = Z.Ground(neck)
        for i, sign_ in ((1, "drop"), (3, "star")) if name == "Neck" else ((8, "eye"), (10, "star")):       # no crescent beside a star
            for s in (1, -1):
                b.solid(name + "Glow", star_sign(g, sign_, line[i], (-s, 0, 0), 1.15 * r[i], .055), LIGHT)
        for i in range(i0 + 1, i1 + (name == "Neck2")):     # fins down its back: large, middle, small
            w, t = back(line, line[i]), T.unit(line[min(i + 1, 14)] - line[i - 1])
            k = (1.25, .72, .96)[i % 3] * (1.12 - .03 * i)
            T.wear(b, name, G.fin(line[i] + w * r[i] * .80, w - t * .55, -t, k, .40 * k, FIN, "plate", .20, edge=GOLD if i % 3 == 0 else None))
        if name == "Neck":
            T.wear(b, name, G.neck_rings(neck, [line[4], line[5]], 2, .26, GOLD, .13))
            b.spot("Sign1", line[3] + (.9, 0, 0), name)
        else:
            T.wear(b, name, G.collar(neck, line[11], line[12] - line[10], .36, [(0, ABYSS), (.5, DEEP), (1, AQUA)], GOLD, hang="tag", size=.95, studs=6, light=LIGHT), LIGHT)
            b.spot("Sign2", line[10] + (.7, 0, 0), name)

    # ---- head: a sea dragon with needle teeth, a drowned king's crown, antlers of coral
    P = E.Frame((0, -4.62, 10.42), 1.62, (10, 0, 0))
    b.part("Head", "Neck2", "part", "nod", tuple(P.at((0, .20, -.10))))
    skull = hull([(.34, .50, .44), (.42, -.36, .54), (.58, .02, .20), (.58, -.46, .04), (.42, .44, -.28), (.42, -.55, -.20)], True)
    snout = hull([(.27, -.40, .46), (.19, -1.50, .22), (.27, -1.86, .16), (.32, -1.78, -.02), (.29, -1.72, -.15), (.18, -1.98, -.03), (.42, -.5, -.18)], True)
    ridge = hull([(.12, -.36, .66), (.10, -1.40, .34), (.20, -1.3, .18), (.24, -.36, .40)], True)
    brow = hull([(.10, -.64, .46), (.16, -.96, .42), (.60, -.56, .62), (.80, .04, .80), (.66, -.36, .42), (.14, -.86, .28), (.36, -.08, .66)])
    cheek = hull([(.40, -.76, .0), (.68, -.30, .10), (.76, .14, -.12), (.62, -.26, -.38), (.36, -.4, -.14)])
    head = F.skin(P(skull, snout, ridge, *both(brow, cheek)), 420, .045, 1, True).paint(hide)
    head.c = [A(F.ramp([(-1, SAND), (-.4, PALE), (.1, AQUA), (.6, DEEP), (1, ABYSS)], F.normal(q)[2])) for q in head.q]
    E.maw(head, P, (0, 0, -1), MOUTH, .5)
    head.mark(stroke(P.at((.5, -.9, .1)), P.to((-1, .15, 0)), [(-.9, .12), (-.2, .02), (.55, .14)], (.02, .14, .04), deep=.9), SAND)
    E.eyes(b, head, P, (.41, -.68, .24), (-.52, .84, -.16), (6, 26, 50), LIGHT, DEEP, 1.12)
    b.put("Head", head)
    b.solid("Head", P(*both(hull([(.12, -1.86, .20), (.22, -1.80, .20), (.14, -1.94, .10), (.23, -1.88, .08), (.17, -1.76, .14)]))), ABYSS)
    for s, m in ((1, lambda q: q), (-1, H.mirror)):
        b.put("Head", m(G.antler([P.at(q) for q in ((.40, .12, .52), (.86, .40, 1.12), (1.02, .62, 1.86), (.84, .60, 2.50))], .16 * P.k, CORAL, ((.24, 58, .42), (.46, -50, .50), (.70, 46, .40)), burr=GOLD)), studs=False)
        roots = [P.at(q) for q in ((.52, .02, .34), (.60, .16, .10), (.58, .20, -.16))]
        tips = [P.at(q) for q in ((1.22, .72, .74), (1.42, .92, .16), (1.14, .84, -.42))]
        b.part("Gill" + ("L" if s > 0 else "R"), "Head", "part", "twitch", tuple(P.at((.56 * s, .12, .1))))
        b.put("Gill" + ("L" if s > 0 else "R"), m(G.sail(roots, tips, .075, FIN, GOLD, .22)), studs=False)
    T.wear(b, "Head", G.place(G.crown(.46 * P.k, .62 * P.k, GOLD, points=5, light=LIGHT), P.at((0, .02, .60)), P.to((.06, -1, .10)), P.to((.10, .12, 1))), LIGHT)
    b.part("HeadFace", "Head", "face")
    b.solid("HeadFace", P(*both(horn([(.23, -1.80, -.06), (.27, -1.90, -.34), (.24, -1.82, -.60)], .075, 5, 3, up=(0, 1, 0), full=.45)), *E.row((.30, -1.58, -.12), (.42, -.66, -.14), 7, (.42, .22), .062)), (255, 252, 240))
    hinge = (0, -.28, -.20)
    b.part("Jaw", "Head", "part", "snap", tuple(P.at(hinge)))
    J = P.open(hinge, 27)
    jaw = F.skin(J(hull([(.40, -.16, -.18), (.36, -.26, -.50), (.21, -1.72, -.22), (.19, -1.80, -.36), (.13, -1.60, -.54), (.42, -.55, -.24)], True)), 170, .042, 1, True)
    jaw.c = [A(F.ramp([(-1, SAND), (-.3, SAND), (.0, PALE), (.4, AQUA), (1, DEEP)], F.normal(q)[2])) for q in jaw.q]
    E.maw(jaw, P, E.tongue_way(27), MOUTH, .8, 9, 9)
    b.put("Jaw", jaw)
    T.wear(b, "Jaw", G.fin(P.at(F.turn((27, 0, 0)) @ (A((0, -1.05, -.46)) - hinge) + hinge), P.to((0, .25, -1)), P.to((0, 1, .3)), 1.25, .42, FIN, "plate", .22, edge=GOLD))
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", J(*both(horn([(.14, -1.68, -.26), (.15, -1.76, -.04), (.13, -1.68, .16)], .065, 5, 3, up=(0, 1, 0), full=.45)), *E.row((.20, -1.46, -.24), (.34, -.60, -.20), 6, (.34, .18), .055, 1)), (255, 252, 240))
    b.part("JawGlow", "Jaw", "glow", glow=LIGHT)
    b.solid("JawGlow", J(loft([(0, -.28, -.16), (0, -.80, -.14), (0, -1.36, -.17), (0, -1.56, -.22)], [(.20, .06), (.18, .06), (.11, .04), (.04, .02)], 6)), LIGHT)

    # ---- tail: two parts and a great fluke
    b.part("Tail", "Body", "part", "swish", (0, 3.55, 4.22))
    b.part("Tail2", "Tail", "part", "swish", (.25, 5.35, 4.02))
    line2 = curve([(0, 3.3, 4.20), (.05, 4.4, 4.08), (.25, 5.4, 4.02), (.62, 6.3, 4.35), (.90, 6.95, 4.95)], 10)
    q = np.linspace(.74, .16, 11)
    for name, i0, i1 in (("Tail", 0, 5), ("Tail2", 5, 10)):
        tail = F.skin([*([blob(line2[i0], (q[i0] * .97,) * 3)] if i0 else []), loft(line2[i0:i1 + 1], [(e, e * .95) for e in q[i0:i1 + 1]], 8)], 130, .055).paint(hide)
        b.put(name, tail)
        for i in range(max(i0, 1), i1):
            k = (.95, .56, .74)[i % 3] * (1.1 - .04 * i)
            T.wear(b, name, G.fin(line2[i] + (0, 0, q[i] * .75), (0, .55, 1), (0, 1, 0), k, .42 * k, FIN, "plate", .22, edge=GOLD if i % 3 == 0 else None))
    e, t = line2[-1], T.unit(line2[-1] - line2[-2])
    x = T.unit(np.cross(t, (0, 0, 1)))
    u = np.cross(x, t)
    for s in (1, -1):
        root = [e + x * s * .06 - t * .45, e + x * s * .10 - t * .15, e + x * s * .06 + t * .10]
        tips = [e + x * s * 1.75 + t * .75 - u * .10, e + x * s * 1.45 + t * 1.55, e + x * s * .30 + t * 1.45 + u * .05]
        b.put("Tail2", G.sail(root, tips, .09, FIN, GOLD, .24), studs=False)
    b.spot("TailTip", e, "Tail2")
    b.spot("Mouth", P.at((0, -1.7, -.4)), "Head")
    return b


def back(line, p):
    """the way away from the throat at the point of the neck next to p"""
    i = int(np.argmin(np.linalg.norm(line - p, axis=1)))
    t = line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]
    w = np.cross((1.0, 0, 0), t)
    w = w / np.linalg.norm(w)
    return w if w[1] + .3 * w[2] > 0 else -w
