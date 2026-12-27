"""CloverLadybug (Common): a war beetle that rears up like a samurai. Red shield halves in black lamellar armour, half raised over
glowing green wings, sickle arms before its face, and a clover of green blades on its horn.
MOVE: 2.0 s. 0 to .4 the shields snap wide open (WingL, WingR) and the wings under them hum; .4 to 1.4 it hovers up by a third of its height,
its sickles (ArmL, ArmR) crossed before its face; at 1.4 it drops, cuts both sickles outward and claps the shields shut (1.6), 2.0 rest.
EFFECT: green four-leaf sparks spiral up from WingL and WingR while it hovers; at the cut two crescent slashes in light green from ArmL and ArmR
and one large clover flash at Horn; a low ring of dust with clover leaves from Ground as the shields clap."""
import math

import numpy as np

import beast_facets as F
from beast_facets import both, flip, gem, horn, hull, loft, mix, move, ramp, window
from beasts import _face, _insect, _trim

RED, WINE, BLACK, EDGE, IVORY = (236, 44, 40), (150, 16, 34), (50, 42, 64), (122, 108, 144), (255, 236, 204)
LEAF, MOSS, LIGHT = (72, 206, 62), (22, 120, 52), (168, 255, 84)
TILT, O = -24, np.array((0, .1, 2.15))


def black(c, n):
    return mix(BLACK, EDGE, np.clip(n[:, 2] * .55 + .10, 0, 1))


def red(c, n):
    return mix(mix(RED, (255, 96, 66), np.clip(n[:, 2] - .35, 0, 1)), WINE, np.clip(.15 - n[:, 2], 0, 1))


def t(*shapes):
    """from the beetle's own space (level) to its reared stance"""
    return [move(s, tuple(O), (TILT, 0, 0)) for s in shapes]


def tp(p):
    return t((np.array([p], float), []))[0][0][0]


# half width and height of the back along the body
WIDE = lambda y: np.interp(y, [-1.0, -.5, .3, 1.1, 1.9, 2.5], [1.10, 1.52, 1.78, 1.62, 1.08, .34])       # noqa: E731
HIGH = lambda y: np.interp(y, [-1.0, -.5, .3, 1.1, 1.9, 2.5], [.92, 1.18, 1.34, 1.20, .78, .16])         # noqa: E731


def shield(y0, y1, up0, up1, a0=5, a1=104, cols=5, rows_=3):
    """a strip of the wing case from y0 to y1; up0, up1 = how far it stands off the back at its front and at its rear edge"""
    rows = []
    for y, u in zip(np.linspace(y0, y1, rows_), np.linspace(up0, up1, rows_)):
        rows.append([((WIDE(y) + u) * math.sin(a), y, (HIGH(y) + u) * math.cos(a)) for a in np.radians(np.linspace(a0, a1, cols))])
    return rows


def leaf(at, look, roll, size, thick=.13):
    """one heart-shaped blade of the clover: two lobes with a ridge"""
    look = np.array(look, float) / np.linalg.norm(look)
    r = np.cross(look, (0, 0, 1))
    r /= np.linalg.norm(r)
    u = np.cross(r, look)
    a = math.radians(roll)
    r, u = r * math.cos(a) + u * math.sin(a), u * math.cos(a) - r * math.sin(a)
    out = []
    for s in (-1, 1):
        rim = [(0, .05), (0, .80), (.19, 1.0), (.42, .94), (.52, .68), (.24, .31)]
        out.append(hull([np.array(at) + (r * x * s + u * y) * size + look * e * .03 for x, y in rim for e in (-1, 1)] + [np.array(at) + (r * .24 * s + u * .60) * size + look * e * thick for e in (-1, 1)]))
    return out


def build():
    b = F.Beast("CloverLadybug", "Common", 6.6, 5.0)
    b.part("Body", None, "part", "hover", tuple(O))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    # ---- trunk: a black belly in rings, light in its seams
    ys = (-1.0, -.4, .3, 1.0, 1.7, 2.35)
    b.put("Body", F.bare(t(loft([(0, y, 0) for y in ys], [(WIDE(y) * .86, HIGH(y) * .84, .80 - .10 * abs(y - .2)) for y in ys], 8, square=.9))).paint(black))
    for i, y in enumerate((-.62, .04, .68, 1.28, 1.80)):
        w, h = WIDE(y) * .90, .80 - .10 * abs(y - .2)
        b.solid("Body", t(loft([(0, y - .24, -.08), (0, y + .10, -.10), (0, y + .28, -.08)], [(w * .92, .10, h * .98), (w, .10, h * 1.10), (w * .94, .10, h * .96)], 8, square=.85)), black)
    b.solid("BodyGlow", t(*[hull([(x * .62 * WIDE(y), y + e, HIGH(y) * .84 * (1 - .22 * x * x) + z) for x in (-1, 0, 1) for e, z in ((-.09, -.12), (.09, -.12), (0, .07))]) for y in (.35, .95, 1.5, 2.0)]), LIGHT)

    # ---- shields: five rows of armour each, spread like a cloak
    for s, tag in ((1, "L"), (-1, "R")):
        hinge = np.array((.20, -.85, 1.0))
        turn_ = lambda q: move(q, rot=(4, -13, -13), about=hinge)                                               # noqa: E731
        m = (lambda q: t(turn_(q))[0]) if s > 0 else (lambda q: flip(t(turn_(q))[0]))
        root = tp(hinge) * (s, 1, 1)
        b.part("Wing" + tag, "Body", "part", "flap", tuple(root))
        edges = (-1.0, -.30, .62, 1.50, 2.42)
        for i, (y0, y1) in enumerate(zip(edges, edges[1:])):
            plate = F.bare([m(_insect.sheet(shield(y0 - .06, y1, .02, .17, rows_=2 if i in (0, 3) else 3), .12))]).paint(red)
            for deg, r in ((), ((30, .30), (74, .34)), ((50, .36),), ((26, .22),))[i]:       # the ladybird's spots
                a, y = math.radians(deg), (y0 + y1) / 2 + .02
                p = m((np.array([(WIDE(y) * math.sin(a), y, HIGH(y) * math.cos(a))]), []))[0][0]
                look = m((np.array([(WIDE(y) * math.sin(a), y, HIGH(y) * math.cos(a)), (0, y, 0)]), []))[0]
                plate += plate.inlay([window(p, look[1] - look[0], [(r * math.sin(q), r * math.cos(q)) for q in np.linspace(0, 2 * math.pi, 7)[:-1]], deep=.45)], BLACK, .05, False)
            b.put("Wing" + tag, plate)
            b.put("Wing" + tag, F.bare([m(_insect.sheet(shield(y1 - .09, y1 + .07, .20, .23, 3, 106, rows_=2), .13))]).paint(black), studs=False)
        # the rim ends in blades, large, middle, small; pegs of ivory hold the straps
        b.solid("Wing" + tag, [m(_trim.thorn((WIDE(y) * 1.04, y, -.12), (WIDE(y) * 1.10 + .62 * z, y + .62 * z, -.24), (0, 1, 0), .30 * z)) for y, z in ((-.62, 1.0), (.16, .8), (.92, .6), (1.52, .42))], black)
        pegs = []
        for y in edges[1:-1]:
            for deg in (24, 52, 80):
                a = math.radians(deg)
                n, c = np.array((math.sin(a), 0, math.cos(a))), np.array(((WIDE(y) + .27) * math.sin(a), y - .01, (HIGH(y) + .27) * math.cos(a)))
                pegs.append(m(loft([c - n * .08, c + n * .05, c + n * .09], [.075, .075, .035], 5, (0, 1, 0))))
        b.solid("Wing" + tag, pegs, IVORY)
        # the wing under it: glass, with a glowing edge, its point behind the shield
        g, n = _insect.pane((.30, -.55, 1.00), (.92, 3.45, .80), .62, (0, .2, 1), .05, 4, (.5, .9, 1.0, .74, .10))
        mm = (lambda q: t(q)[0]) if s > 0 else (lambda q: flip(t(q)[0]))
        b.part("Under" + tag, "Body", "part", "flap", tuple(root))
        b.solid("Under" + tag, [mm(_insect.sheet(g, .05))], lambda c, n: ramp([(0, (96, 190, 110)), (1, (206, 255, 176))], (c[:, 1] + .3) / 3.2))
        b.part("Under" + tag + "Glow", "Under" + tag, "glow", glow=LIGHT)
        b.solid("Under" + tag + "Glow", [mm(loft(g[::2, j], [.05, .055, .02], 4)) for j in (1, 3)], LIGHT)

    # ---- the neck shield, like the cheek plates of a helmet
    b.solid("Body", t(hull([(x * s, y, z) for s in (1, -1) for x, y, z in ((.62, -.80, 1.10), (1.36, -.82, .42), (1.30, -.85, -.42), (.55, -1.62, .82), (1.10, -1.72, .20), (.98, -1.62, -.42), (.55, -.8, -.7))])), black)
    b.solid("Body", t(*both(hull([(1.10, -.95, .55), (1.40, -.90, .10), (1.62, -1.05, .52), (1.98, -1.42, .66), (1.12, -1.35, .30)]))), black)
    b.solid("Body", t(*both(hull([(.46, -1.66, .72), (.98, -1.72, .32), (.74, -1.2, 1.04), (1.16, -1.24, .62), (.70, -1.46, .60), (.80, -1.5, .98)]))), IVORY)
    b.solid("Body", t(hull([(-.30, -.86, 1.12), (.30, -.86, 1.12), (0, -.80, 1.42), (-.20, -1.66, .80), (.20, -1.66, .80), (0, -1.74, 1.06)])), red)

    # ---- head
    f = _face.Face(b, tp((0, -1.78, .12)), 1.22, LIGHT, 4)
    H = f.h
    skull = hull([(.40, .35, .42), (.36, -.42, .46), (.66, .05, .06), (.62, -.40, -.02), (.42, -.62, -.10), (.36, -.58, -.38), (.48, .2, -.38), (.24, -.70, .10)], True)
    head = F.skin(H(skull), 130, .04, 1, True).paint(black)
    f.eyes(head, (.40, -.50, .10), (-.46, .86, -.16), None, [(-.30, -.09), (-.19, .08), (.30, .23), (.32, .04), (.03, -.15)], BLACK, BLACK, .7, .05)
    b.put("Head", head, studs=False)
    # the visor: two red blades that meet over the eyes
    b.solid("Head", H(*both(hull([(.03, -.74, .16), (.03, -.62, .42), (.10, -.78, .30), (.62, -.46, .42), (.90, -.22, .72), (.72, .10, .52), (.30, -.10, .54), (.60, -.36, .26)]))), red)
    b.solid("Head", H(*both(hull([(.10, -.72, -.02), (.06, -.76, -.30), (.34, -.66, -.34), (.40, -.62, -.08), (.20, -.82, -.16)]))), black)
    b.solid("HeadFace", H(*_face.row((.12, -.74, -.30), (.30, -.66, -.32), 2, .07, .24)), IVORY)
    # mandibles: two pincers with a tooth inside
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else flip
        b.part("Jaw" + tag, "Head", "part", "twitch", tuple(f.at((.46 * s, -.45, -.24))))
        path = [(.44, -.35, -.24), (.86, -.88, -.34), (.84, -1.44, -.32), (.34, -1.86, -.20)]
        b.solid("Jaw" + tag, H(m(horn(path, .22, 5, 6, up=(0, 0, 1), flat=1.15, full=.5)), m(horn([(.86, -1.02, -.33), (.56, -1.14, -.31), (.40, -1.28, -.28)], .13, 4, 2, up=(0, 0, 1), full=.3))),
                lambda c, n: ramp([(0, BLACK), (.55, (120, 26, 40)), (.8, (236, 92, 60)), (1, IVORY)], np.linalg.norm(c - f.at((.44 * s, -.35, -.24)), axis=1) / (1.55 * f.K)))
    # the horn and its clover
    path = [(0, .02, .30), (0, -.34, .84), (0, -.72, 1.26), (0, -.92, 1.72)]
    b.solid("Head", H(loft(F.curve(path, 5), [.36, .30, .25, .21, .18, .14], 6, (0, 1, 0))), lambda c, n: ramp([(0, BLACK), (.55, BLACK), (1, MOSS)], (c[:, 2] - f.at(path[0])[2]) / (1.5 * f.K)))
    b.solid("Head", H(*[_trim.thorn((0, -.08 - .36 * i, .94 + .40 * i), (0, .24 - .40 * i, 1.38 + .34 * i - .10 * i), (0, -.45, .5), .22 - .05 * i) for i in range(3)]), black)
    b.solid("Head", H(*[_trim.band(p, d, r, w, .05, 6) for p, d, r, w in (((0, -.10, .50), (0, -.5, .8), .36, .12), ((0, -.42, .96), (0, -.6, .6), .30, .10), ((0, -.80, 1.42), (0, -.3, .8), .24, .10))]), red)
    c0, way = f.at((0, -1.02, 2.02)), (0, -1, .28)
    b.part("Clover", "Head", "part", "follow", tuple(c0))
    b.part("CloverGlow", "Clover", "glow", glow=LIGHT)
    for i, a in enumerate((45, 135, 225, 315)):
        b.solid("Clover", leaf(c0, way, a, 1.08 if a in (45, 315) else .94), lambda c, n: ramp([(.0, MOSS), (.5, LEAF), (1, (140, 240, 96))], np.linalg.norm(c - c0, axis=1) / 1.1))
    b.solid("CloverGlow", [gem(c0, way, 4, .46, .12, .22, 45)], LIGHT)

    # ---- sickle arms, raised like a guard
    for s, tag, dy, dz in ((1, "L", -.25, .10), (-1, "R", .12, .34)):
        m = (lambda *q: list(q)) if s > 0 else (lambda *q: [flip(x) for x in q])
        sh, el, wr = np.array((1.0, -1.15, 2.05)), np.array((1.98, -1.25, 2.30 + dz * .5)), np.array((2.12, -2.15 + dy, 2.95 + dz))
        b.part("Arm" + tag, "Body", "part", "wave", tuple(sh * (s, 1, 1)))
        b.solid("Arm" + tag, m(loft([sh, sh * .5 + el * .5, el, el * .96 + sh * .04 + (.05, 0, 0)], [.24, .32, .24, .15], 6), _insect.ball(el, .26), loft([el, el * .6 + wr * .4, wr], [.20, .30, .20], 6)), black)
        b.solid("Arm" + tag, m(hull([el + (x, y, z) for x, y, z in ((.10, -.10, .16), (.34, .05, 0), (.10, .26, .12), (.42, .26, .34), (.05, .0, -.2))]),
                               hull([el * (1 - a) + wr * a + (x, 0, z) for a, x, z in ((.1, .20, .16), (.1, .30, -.1), (.8, .16, .16), (.8, .28, -.08), (.5, .44, .10))])), red)
        b.solid("Arm" + tag, m(horn([wr - (0, -.1, .1), wr + (.10, -.42, .42), wr + (-.18, -.95, .42), wr + (-.62, -1.28, -.10)], .24, 4, 6, up=(1, 0, 0), flat=.55, full=.5)), lambda c, n: ramp([(0, BLACK), (.45, (150, 140, 170)), (1, IVORY)], (np.array(wr)[1] + .1 - c[:, 1]) / 1.3))

    # ---- four walking legs, wide apart
    for s in (1, -1):
        d = .22 * s
        _insect.leg(b, "F" + ("L" if s > 0 else "R"), (1.05 * s, -.35, 1.62), (2.20 * s, -.55 - d, 2.25), (2.75 * s, -.85 - d, 0), .44, black, red, IVORY)
        _insect.leg(b, "H" + ("L" if s > 0 else "R"), (1.02 * s, .85, 1.30), (2.10 * s, 1.35 + d, 1.95), (2.70 * s, 2.0 + d, 0), .44, black, red, IVORY)

    b.spot("Horn", c0, "Clover")
    b.spot("WingL", (1.6, 1.4, 2.6), "WingL")
    b.spot("WingR", (-1.6, 1.4, 2.6), "WingR")
    b.spot("ArmL", (1.7, -3.2, 3.2), "ArmL")
    b.spot("ArmR", (-1.7, -2.9, 3.4), "ArmR")
    b.spot("Ground", (0, 0, 0), "Body")
    return b
