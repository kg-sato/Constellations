"""SunScarab (Primordial): the one who brought up the first sun. A giant scarab in midnight armour rears on four legs, its wing cases thrown open,
its enamel wings spread wide, and between its forelegs it lifts the newborn sun out of a lotus.

MOVE: 2.4 s. 0 to .5 it bends its forelegs (ArmL, ArmR) and the sun (Sun) sinks before its brow; .5 to 1.3 the wings and the wing cases open wide and it
pushes the sun up over its head, slowly, like something very heavy; at 1.3 the sun stands still at the highest point; 1.3 to 1.9 it shines; 1.9 to 2.4 rest.
EFFECT: at 1.3 the first dawn: from Sun a ring of pale gold light (255, 248, 200) runs out over the ground, rose at its rim, and twelve long rays turn
slowly behind it; the light climbs along both wings from the root to WingL and WingR, feather by feather; grains of gold dust rise from the lotus (Lotus).
The hours, twelve small stones on two hoops, always circle the sun by themselves."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, gem, horn, hull, loft
from beasts import _face
from beasts import _gear as G
from beasts import _hair as H
from beasts import _insect as I
from beasts import _s12_zodiac as Z
from beasts import _s16_dawn as D

A = np.array
INK, NIGHT, VIOLET, HIGH = (20, 14, 52), (46, 32, 116), (78, 54, 184), (132, 104, 238)
GOLD, HONEY, BRONZE, ROSE, WHITE = D.GOLD, D.HONEY, D.BRONZE, (255, 104, 140), D.WHITE
LIGHT = (255, 234, 138)
SHELL, BELLY = D.tone(NIGHT, HIGH, .30, .62), D.tone(INK, VIOLET, .35, .60)
CLAW = [(0, BRONZE), (.5, GOLD), (1, (255, 250, 214))]
SUN = A((0, -1.55, 9.55))


def wing():
    """the L wing: a jewelled arm that sweeps out and up, long feathers of enamel below it, two shorter rows over their roots -> (solid, glow, tip)"""
    edge = curve([(1.05, .10, 5.05), (2.75, .72, 5.35), (4.45, .72, 6.25), (5.75, .10, 7.80), (6.15, -1.00, 9.85)], 60)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(edge, axis=0), axis=1))]
    s /= s[-1]
    at = lambda t: A([np.interp(t, s, edge[:, i]) for i in range(3)])                                             # noqa: E731
    way = lambda t: D.unit([np.interp(t, (0, .3, .6, .85, 1), q) for q in ((.10, .52, .92, 1.0, .78), (.16, .14, .06, -.04, -.10), (-1, -.92, -.55, .10, .85))])      # noqa: E731
    solid, glow = [], []
    for row, (count, long, half, deep, first, last, bands) in enumerate((
            (8, (2.6, 3.3, 3.6, 3.3, 2.6), .60, .06, .02, .985, [(.50, NIGHT), (.76, ROSE), (1, WHITE)]),
            (7, (1.7, 2.1, 2.3, 2.1, 1.7), .60, .13, .03, .94, [(.66, VIOLET), (1, (255, 204, 116))]),
            (6, (.90, 1.1, 1.15, 1.1, .90), .64, .20, .04, .92, [(1, ROSE)]))):
        for i in range(count):
            t = first + (last - first) * i / (count - 1)
            p, d, g = at(t), way(t), np.interp(t, (0, .25, .5, .75, 1), long)
            side = np.cross(d, (0, -1.0, .08))
            tilt = D.unit(side) + A((0, .16, 0))
            o, big = p + A((0, .05 * (i % 2), 0)), np.interp(t, (0, .3, 1), (.74, .96, 1.0))
            solid.append(D.slat(o, o + d * g, tilt, (half * .66 * big, half * big), bands, G.GOLD, deep, .13 if row < 2 else .17, "round"))
            if row == 0:                                    # a drop of light in the white end of every long feather
                e = o + d * g * .915
                n = np.cross(d, D.unit(tilt))
                glow.append(F.gem(e, n, 4, .26, .10, .13))
    solid.append(G.solid([[at(t) + A(q) * r for q in ((0, -1.5, .1), (.2, -.6, 1.0), (.2, .8, 1.0), (0, 1.5, .1), (-.2, .8, -.9), (-.2, -.6, -.9))] for t, r in ((0, .20), (.15, .26), (.32, .23), (.52, .25), (.74, .17), (.9, .13), (1, .05))],
                         lambda i, k: G.ink(D.RAMP, (.9, .8, .5, .2, .1, .5)[k], 1.0)))
    for t, r in ((.17, .34), (.53, .32), (.80, .22)):       # stones on the arm
        p, d = at(t), D.unit(at(min(t + .02, 1)) - at(t - .02))
        solid.append(G.place(G.jewel(r * .80, None, G.GOLD, LIGHT, 5), p + (0, -r * 1.10, .04), (0, -1, .1)))
        solid.append(G.place(G.stone(r * .80, LIGHT, 5), p + (0, r * .95, .04), (0, 1, .1)))
    k = at(.53)
    solid.append(G.horn([k + (-.02, -.05, .12), k + (.10, -.22, .62), k + (-.10, -.55, 1.02)], .15, CLAW, 0, keel=.5, socket=BRONZE))
    a, g = G.split(H.join(solid), LIGHT)
    return a, H.join([g, F.bare(glow)]), at(1)


def case():
    """the L wing case, thrown open: a long domed shell with three keels, a rim of gold and a row of stones -> (Skin, glow)"""
    root, tip = A((.95, .75, 4.75)), A((3.35, 4.35, 5.35))
    d = D.unit(tip - root)
    n = D.unit(A((.50, -.42, 1.0)) - d * (A((.50, -.42, 1.0)) @ d))
    s = np.cross(d, n)                                      # towards the outside and down
    s = s if s[2] < 0 else -s
    long, prof = np.linalg.norm(tip - root), ((0, .55), (.16, .92), (.38, 1.12), (.62, 1.10), (.84, .80), (1, .22))
    spot = lambda t, u, h=0: root + d * long * t + s * u * np.interp(t, *zip(*prof)) + n * (.62 * (1 - u * u) * np.interp(t, *zip(*prof)) ** .8 + .30 * math.sin(math.pi * t) + h)       # noqa: E731
    out = [F.bare([I.sheet([[spot(t, u) for u in np.linspace(-1, 1, 5)] for t, _ in prof], .12)]).paint(lambda c, m: np.where((m @ n > 0)[:, None], F.mix(NIGHT, HIGH, np.clip(.25 + .7 * m[:, 2], 0, 1)), A((116, 44, 110), float)))]
    for u, w in ((-1, .10), (1, .10)):
        line = [spot(t, u, .05) for t in np.linspace(0 if abs(u) == 1 else .08, 1 if abs(u) == 1 else .88, 6)]
        out.append(F.bare([loft(line, [(w, w * 1.1)] * 6, 4, n, 0)]).paint(D.gold))
    for t, r in ((.28, .20), (.56, .26)):
        out.append(G.place(G.jewel(r, None, G.GOLD, LIGHT, 5), spot(t, 0, .06), n, d))
    return G.split(H.join(out), LIGHT)


def arm(b, tag, s):
    """a foreleg: digging blades along its outer edge, a claw that holds the lotus"""
    m = (lambda q: q) if s > 0 else H.mirror
    sh, el, wr = A((1.42, -1.55, 4.55)), A((2.62, -2.30, 6.25)), A((1.42, -1.85, 7.95))
    b.part("Arm" + tag, "Body", "part", "follow", tuple(sh * (s, 1, 1)))
    b.part("Arm" + tag + "Glow", "Arm" + tag, "glow", glow=LIGHT)
    n, d, e = "Arm" + tag, D.unit(el - sh), D.unit(wr - el)
    out = D.unit(A((1, -.25, .1)) - e * (A((1, -.25, .1)) @ e))
    limb = F.skin([blob(sh, (.52, .52, .52)), loft([sh, sh * .5 + el * .5, el], [.44, .54, .34], 8), blob(el, (.40, .40, .40)), loft([el, el * .6 + wr * .4, wr], [.34, .46, .26], 8)], 100, .05, 1).paint(SHELL)
    b.put(n, limb if s > 0 else H.mirror(limb))
    for a, z, w, up in ((sh, el, .56, D.unit(np.cross(d, (0, -1, 0)) * -1)), (el, wr, .48, out)):
        t, f = np.linalg.norm(z - a), D.unit(z - a)
        side = np.cross(f, up)
        up = up if up[0] > 0 or up[2] > .3 else -up
        o = a + f * t * .5 + up * w * .72
        p = G.plaque([(-.42, t * .34), (0, t * .46), (.42, t * .34), (.50, 0), (.36, -t * .32), (0, -t * .44), (-.36, -t * .32), (-.50, 0)], G.GOLD, VIOLET, .08, .10, .14, .04, .35)
        b.put(n, m(G.place(p, o, up, f)), studs=False)
        sol, glo = G.split(m(G.place(G.jewel(.15, None, G.GOLD, LIGHT, 5), o + up * .20, up, f)), LIGHT)
        b.put(n, sol, studs=False)
        b.put(n + "Glow", glo)
    for q, long in ((.20, .62), (.44, .98), (.70, .66)):    # the teeth of a digger
        p = el * (1 - q) + wr * q + out * .30 + (0, .10, 0)
        b.put(n, m(G.fin(p, out + e * .55, e, long, long * .30, CLAW, "blade", .42)), studs=False)
    b.put(n, m(G.strap(limb, el * .12 + wr * .88, e, .20, G.GOLD, None, .10, round_=True)), studs=False)
    for x, y in ((-.55, -.62), (-.30, .62), (-.95, .0)):
        b.put(n, m(G.claw([wr - e * .10, wr + (x * .35, y * .75, .22), wr + (x, y * .62, .55)], .15, CLAW)), studs=False)
    b.spot("Hand" + tag, wr * (s, 1, 1), n)


def build():
    b = F.Beast("SunScarab", "Primordial", 8.0, 15)

    # ---- body: a heavy hind part low behind, the breast raised high
    b.part("Body", None, "part", "breathe", (0, .8, 3.2))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    spine = [(0, 3.75, 2.10), (0, 3.05, 2.38), (0, 2.10, 2.72), (0, 1.05, 3.15), (0, .10, 3.75), (0, -.60, 4.30)]
    wide = [(.52, .46), (1.16, .86), (1.56, 1.12), (1.62, 1.16), (1.40, 1.05), (1.05, .90)]
    body = F.skin([loft(spine, wide, 9, square=.92), *both(blob((1.0, .25, 3.35), (.60, .72, .62)), blob((.95, 1.85, 2.70), (.58, .72, .56)))], 100, .06, 2, True).paint(BELLY)
    b.put("Body", body)
    back = curve(spine, 9)
    w, h = (np.interp(np.linspace(0, 1, 10), np.linspace(0, 1, 6), [q[i] for q in wide]) for i in (0, 1))
    up = lambda i: np.cross((1.0, 0, 0), D.unit(back[min(i + 1, 9)] - back[max(i - 1, 0)])) * -1                     # noqa: E731
    top = lambda i: up(i) if up(i)[2] > 0 else -up(i)                                                              # noqa: E731
    b.solid("BodyGlow", [loft(back[1:9], [(a * .80, c * 1.10, .2) for a, c in zip(w[1:9], h[1:9])], 9, square=.92)], LIGHT)
    for i in range(2, 9):                                   # rings of night and gold over the back, light between them
        for col, k, e0, e1 in ((SHELL, 1.0, .02, .78), (D.gold, 1.035, .62, .80))[: 2 if i % 2 == 0 else 1]:
            p, q = back[i] * (1 - e0) + back[i + 1] * e0 if i < 9 else back[i], back[i] * (1 - e1) + back[i + 1] * e1
            pts = []
            for o, j in ((p, i), (q, i)):
                a, c = np.interp(i, range(10), w) * k, np.interp(i, range(10), h) * k
                pts += [o + A((x * a, 0, 0)) + top(i) * c * y for x, y in ((-1.06, .02), (-.90, .62), (-.48, 1.06), (0, 1.20), (.48, 1.06), (.90, .62), (1.06, .02))]
            b.solid("Body", [hull(pts)], col)
    under = [(0, -.95, 3.20), (0, -.10, 2.66), (0, .85, 2.12), (0, 1.75, 1.72), (0, 2.65, 1.52)]
    b.solid("Body", F.scutes(under, [.66, .80, .84, .78, .6], [.0, .02, .04, .04, .04], lambda i: (0, -.62, -.78), .12), D.gold)

    # the breast plate: one great dome over the shoulders, rimmed in gold, a stone of light on its crown
    dome = F.skin([loft([(0, .42, 4.05), (0, -.25, 4.55), (0, -1.05, 4.95), (0, -1.75, 5.05), (0, -2.15, 4.95)], [(1.50, .82, .9), (1.98, 1.16, 1.0), (1.86, 1.10, .95), (1.36, .82, .78), (.90, .56, .56)], 10, square=.94),
                   *both(hull([(1.45, -1.6, 4.55), (1.40, -1.5, 5.15), (1.75, .15, 4.75), (2.30, -.35, 4.55), (2.16, -1.05, 4.60), (1.60, .1, 4.15), (1.55, -1.3, 4.25)]))], 115, .055, 2, True).paint(SHELL)
    gd = Z.Ground(dome)
    b.put("Body", dome)
    for mid, ax, wd, th in (((0, -.02, 4.42), (0, -.82, .56), .24, .11), ((0, -1.55, 4.92), (0, -.98, .20), .20, .10)):
        b.solid("Body", [Z.girdle(gd, mid, ax, wd, th, 9)], D.gold)
    star = H.join([D.rays((0, 0, 0), (0, -1, 0), .32, 8, .66, D.RAMP, .15, (1, .62), thick=.5, shape="scale"), G.jewel(.36, None, G.GOLD, LIGHT, 8)])
    p, o = G.spot(dome, (0, -.80, 4.75), (0, -.92, .38), 0)
    a, g = G.split(G.place(star, p + o * .06, o, (0, -1, .4)), LIGHT)
    b.put("Body", a, studs=False)
    b.put("BodyGlow", g)
    for s in (1, -1):                                       # gold inlays that sweep from the star over both shoulders
        for q, (x, y, l) in enumerate(((.98, -.95, .70), (1.42, -.60, .58))):
            p, o = gd.near((x * s, y, 5.9))
            b.put("Body", G.place(G.plaque([(-.13, -l * .5), (.13, -l * .5), (.20, l * .1), (0, l * .6), (-.20, l * .1)], G.GOLD, ROSE if q == 1 else VIOLET, .05, .07, .05, .02), p, o, (s * .9, .35 - .2 * q, .2)), studs=False)
    # a broad collar: two rows of enamel under the head
    for j, (r, long, cols) in enumerate(((1.10, .56, (VIOLET, (255, 206, 120))), (1.60, .66, (ROSE, GOLD)))):
        n = 7 + 2 * j
        for i in range(n):
            a = math.radians((i - (n - 1) / 2) * (150 / n))
            d = A((math.sin(a), 0, -math.cos(a)))
            p = A((0, -2.02 + .26 * j, 4.98)) + d * r * (1.05, 1, .92)
            t = A((math.cos(a), 0, math.sin(a)))
            q = r * math.radians(150 / n) * .54
            b.solid("Body", [hull([p + t * x * q * k + d * y * long * .5 + A((0, e, 0)) for x in (-1, 1) for y, k in ((-1, .82), (1, 1.05)) for e in (.10, -.09)] + [p + d * long * .72, p + A((0, -.17, 0))])], cols[i % 2])

    # ---- four legs that carry it: heavy thighs, broad shins with the teeth of a digger, golden hooks for feet
    for tag, hip, knee, foot in (("F", (1.30, -.10, 3.45), (3.05, -.75, 4.15), (3.75, -1.95, 0)), ("H", (1.20, 1.90, 2.75), (2.95, 2.90, 3.65), (3.75, 4.35, 0))):
        for s, side in ((1, "L"), (-1, "R")):
            v, n = A((s, 1, 1)), tag + side
            i, k, f = A(hip) * v, A(knee) * v, A(foot) * v
            e = k * .16 + f * .84
            q, o = D.unit(e - k), None
            o = D.unit(A((s, .12 * np.sign(f[1]), .25)) - q * (A((s, .12 * np.sign(f[1]), .25)) @ q))
            thigh = F.skin([blob(i, (.56, .56, .56)), loft([i, i * .5 + k * .5, k], [.50, .62, .40], 8, (0, -1, 0)), blob(k, (.46, .46, .46))], 90, .06, 1).paint(SHELL)
            shin = F.skin([blob(k, (.44, .44, .44)), loft([k, k * .62 + e * .38, k * .24 + e * .76, e], [(.36, .34), (.42, .40), (.42, .56), (.26, .30)], 8, o)], 110, .055, 1).paint(SHELL)
            b.leg(n, tuple(i), tuple(k), thigh, shin)
            b.part("Shin" + n + "Glow", "Shin" + n, "glow", glow=LIGHT)
            d, t = D.unit(k - i), np.linalg.norm(k - i)
            up_ = D.unit(A((0, 0, 1)) - d * d[2])
            b.put("Leg" + n, G.place(G.plaque([(-.46, -.5 * t), (.46, -.5 * t), (.58, .1 * t), (0, .56 * t), (-.58, .1 * t)], G.GOLD, VIOLET, .10, .12, .16, .04, .45), i * .5 + k * .5 + up_ * .60, up_, d), studs=False)
            for u, l in ((.22, .70), (.46, 1.20), (.72, .80)):
                b.put("Shin" + n, G.fin(k + (e - k) * u + o * .28, o + q * .72, q, l, l * .32, CLAW, "blade", .42), studs=False)
            front = D.unit(A((.25 * s, -1, 0)) - q * (A((.25 * s, -1, 0)) @ q))
            b.put("Shin" + n, G.place(G.plaque([(0, 1.05), (.34, .62), (.46, -.55), (0, -1.05), (-.46, -.55), (-.34, .62)], G.GOLD, ROSE, .09, .12, .12, .04, .40), k * .52 + e * .48 + front * .40, front, -q), studs=False)
            for x, y in ((.55, -.75), (.75, .45), (-.45, -.35)):
                c = e + A((x * s, y, 0))
                b.put("Shin" + n, G.claw([e - q * .18, e * .45 + c * .55 + (0, 0, .28), A((c[0] * 1.02, c[1] * 1.02, .02))], .20, CLAW), studs=False)
            a, g = G.split(G.place(G.jewel(.26, None, G.GOLD, LIGHT, 5), k + D.unit(o + (0, 0, .7)) * .40, o + (0, 0, .7)), LIGHT)
            b.put("Shin" + n, a, studs=False)
            b.put("Shin" + n + "Glow", g)

    # ---- head: the toothed shield of a scarab as a crown of rays, burning eyes under it, great jaws
    P, K = A((0, -2.45, 5.00)), 1.55
    h = _face.placed(P, K, (6, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(P + (0, .35, 0)))
    b.part("HeadFace", "Head", "face")
    head = F.skin(h(hull([(.52, .35, .36), (.62, .30, -.22), (.58, -.40, .34), (.68, -.20, .02), (.46, -.66, .10), (.40, -.60, -.34), (.50, .0, -.46), (.24, -.78, -.06)], True),
                    hull([(.10, -.42, .60), (.54, -.30, .54), (.80, -.10, .46), (.62, -.62, .34), (.14, -.86, .22), (.10, -.90, .06), (.40, -.40, .30)], True),
                    *both(hull([(.40, -.52, -.08), (.78, -.24, .06), (.80, .06, -.16), (.58, -.52, -.30), (.42, -.2, -.42)]))), 190, .042, 1, True).paint(SHELL)
    b.part("HeadGlow", "Head", "glow", glow=LIGHT)
    look, eye = A((-.42, .90, -.06)), h((A([(.40, -.72, .12)]), []))[0][0][0]
    head.mark([F.window(eye, look, _face.SOCKET, deep=.8, size=1.10 * K / 1.2)], INK)
    burn = head.inlay([F.window(eye, look, _face.GLEAM, deep=.8, size=1.18 * K / 1.2)], LIGHT, .045)
    small = head.inlay([F.window(eye + A((.10, 0, 0)), look, q, deep=.8, size=K) for q in ([(-.10, -.20), (.01, -.17), (-.02, -.27)], [(.08, -.16), (.19, -.11), (.14, -.24)])], LIGHT, .04)
    b.put("HeadGlow", burn, small)
    b.put("Head", head)
    for s in "LR":
        b.lid(s, burn, VIOLET)
    ang = np.radians(np.linspace(-108, 108, 17))
    fan = [(math.sin(t) * q * 1.12, math.cos(t) * q) for t, q in zip(ang, [1.02 if i % 2 else (1.72, 1.50, 1.62, 1.55, 1.95)[min(i, 16 - i) // 2] for i in range(17)])]
    crown = H.join([G.plaque(fan + [(.52, -.52), (-.52, -.52)], G.GOLD, NIGHT, .11, .13, .20, .05, .12, (0, .10)),
                    G.place(D.rays((0, 0, 0), (0, -1, 0), .34, 5, .66, [(0, ROSE), (.6, (255, 160, 120)), (1, HONEY)], .19, (1, .80), -80, 160, thick=.5, shape="scale"), (0, -.24, .02)),
                    G.place(G.jewel(.30, None, G.GOLD, LIGHT, 5), (0, -.36, .02))])
    a, g = G.split(G.place(crown, h((A([(0, -.52, .66)]), []))[0][0][0], (0, -.80, .60), (0, .6, .8), 1.05), LIGHT)
    b.put("Head", a, studs=False)
    b.put("HeadGlow", g)
    b.part("Jaw", "Head", "part", "snap", tuple(h((A([(0, -.40, -.26)]), []))[0][0][0]))
    b.put("Jaw", *[q for path, r in (([(.40, -.52, -.22), (.86, -.98, -.30), (.72, -1.46, -.42), (.16, -1.66, -.56)], .21), ([(.24, -.60, -.34), (.36, -.92, -.58), (.14, -1.06, -.86)], .13))
                   for e in [G.horn(h((A(path), []))[0][0], r * K / 1.2, CLAW, 0, up=(0, 0, 1), keel=.45)] for q in (e, H.mirror(e))], studs=False)
    for q, l in ((.30, .20), (.52, .24), (.72, .18)):       # teeth on the inner edge of the jaws
        c = curve(h((A([(.40, -.52, -.22), (.86, -.98, -.30), (.72, -1.46, -.42), (.16, -1.66, -.56)]), []))[0][0], 20)[int(q * 20)]
        b.solid("Jaw", both(horn([c + (-.10, .04, 0), c + (-.10 - l, .04, -.03)], .10, 4, 1, up=(0, 0, 1), full=0)), (255, 250, 226))
    for s, tag in ((1, "L"), (-1, "R")):                    # feelers that end in three leaves of gold
        r, m = h((A([(.62, -.30, .28), (1.12, -.62, .62), (1.62, -.80, .52)]), []))[0][0], (lambda q: q) if s > 0 else H.mirror
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(r[0] * (s, 1, 1)))
        b.put("Ear" + tag, m(F.bare([loft(r, [.09, .07, .08], 5)]).paint(SHELL)), *[m(G.fin(r[2], (1, -.35 + .1 * i, q), (0, 0, 1), .62, .15, CLAW, "leaf", .5)) for i, q in enumerate((.45, -.25))], studs=False)
    b.spot("Mouth", h((A([(0, -1.2, -.3)]), []))[0][0][0], "Head")
    b.spot("Heart", (0, -.8, 6.0), "Body")

    for s, tag in ((1, "L"), (-1, "R")):
        arm(b, tag, s)
        m = (lambda q: q) if s > 0 else H.mirror
        w_, g_, tip = wing()
        b.part("Wing" + tag, "Body", "part", "flap", (1.05 * s, .15, 5.05))
        b.part("Wing" + tag + "Glow", "Wing" + tag, "glow", glow=LIGHT)
        b.put("Wing" + tag, m(w_), studs=False)
        b.put("Wing" + tag + "Glow", m(g_))
        b.spot("Wing" + tag, tip * (s, 1, 1), "Wing" + tag)
        c_, l_ = case()
        b.part("Case" + tag, "Body", "part", "flap", (.95 * s, .75, 4.75))
        b.part("Case" + tag + "Glow", "Case" + tag, "glow", glow=LIGHT)
        b.put("Case" + tag, m(c_), studs=False)
        b.put("Case" + tag + "Glow", m(l_))

    # ---- the sun: light under a crust of gold and rose, rays behind it, two hoops with the twelve hours, a lotus that lets it rise
    b.part("Sun", "Body", "part", "float", tuple(SUN))
    b.part("SunGlow", "Sun", "glow", glow=LIGHT)
    # its shell is broken: whole and rose below, open to the light above, and the pieces fly away
    crust, core = D.sphere(SUN, 1.46, 23, .15, .09, lambda i, p, n: F.ramp([(0, (226, 58, 116)), (.40, (255, 118, 104)), (.72, GOLD), (1, HONEY)], (p[2] - SUN[2]) / 2.4 + .5),
                           lambda p, n: p[2] - SUN[2] < .30 + .42 * math.sin(3 * math.atan2(p[1] - SUN[1], p[0]) + .9))
    b.put("Sun", crust, studs=False)
    b.put("SunGlow", core)
    back_ = SUN + (0, .55, 0)
    b.solid("Sun", [Z.ring(back_, (0, 1, 0), 1.72, .16, .20, 14)], D.gold)
    b.put("Sun", D.rays(back_, (0, -1, 0), 1.88, 12, 1.35, [(0, (255, 128, 96)), (.45, GOLD), (1, HONEY)], .27, (1, .55), thick=.34, shape="scale"), studs=False)
    b.put("SunGlow", D.rays(back_, (0, -1, 0), 1.88, 12, .60, LIGHT, .11, (1, 1), start=15, thick=.6, shape="scale"))
    b.part("Shards", "Sun", "part", "bob", tuple(SUN + (0, 0, 1.6)))
    rnd = np.random.default_rng(4)
    for i in range(6):
        a = i * 2.4 + .5
        d = D.unit((math.cos(a), math.sin(a) * .8 - .25, .75 + .25 * (i % 3)))
        p, x = SUN + d * (1.95 + .16 * (i % 3)), D.unit(np.cross(d, (.3, 1, .2)))
        y, q = np.cross(d, x), .34 - .03 * i
        b.solid("Shards", [hull([p + x * math.cos(t) * q * w + y * math.sin(t) * q * w + d * e for t, w in zip(np.linspace(0, 2 * math.pi, 6)[:-1], rnd.uniform(.7, 1.2, 5)) for e in (-.06, .06)])], (GOLD, ROSE, HONEY)[i % 3])
    b.part("Hours", "Sun", "part", "spin", tuple(SUN))
    b.part("HoursGlow", "Hours", "glow", glow=LIGHT)
    for tilt, r in ((22, 2.12),):
        ax = D.unit((math.sin(math.radians(tilt)), 0, math.cos(math.radians(tilt))))
        b.solid("Hours", [Z.ring(SUN, ax, r, .09, .11, 14)], D.gold)
        x = D.unit(np.cross(ax, (0, 1, 0)))
        y = np.cross(ax, x)
        for i in range(12):
            a = i * math.pi / 6
            d = x * math.cos(a) + y * math.sin(a)
            b.solid("HoursGlow" if i % 3 == 0 else "Hours", [gem(SUN + d * (r + .06), d, 4, .30 if i % 3 == 0 else .17, .13 if i % 3 == 0 else .10, .16)], LIGHT if i % 3 == 0 else ROSE)
    base = SUN - (0, 0, 1.95)
    b.part("Lotus", "Sun", "part", "follow", tuple(base))
    b.solid("Lotus", [loft([base + (0, 0, z) for z in (-.42, -.20, .02, .22)], [.16, .46, .62, .50], 8, (0, 1, 0))], D.gold)
    for j, (n, r, lean, long, wd, cols) in enumerate(((7, .42, 1.25, 1.35, .38, [(0, (214, 60, 116)), (.5, ROSE), (1, (255, 226, 214))]), (6, .30, .62, 1.55, .40, [(0, ROSE), (.5, (255, 176, 176)), (1, WHITE)]))):
        for i in range(n):
            a = 2 * math.pi * (i + .5 * j) / n
            d = A((math.cos(a), math.sin(a), 0))
            b.put("Lotus", G.fin(base + d * r, d * lean + (0, 0, 1), np.cross(d, (0, 0, 1)), long, wd, cols, "leaf", .22, bend=-.16), studs=False)
    b.spot("Sun", SUN, "Sun")
    b.spot("Lotus", base, "Lotus")
    return b
