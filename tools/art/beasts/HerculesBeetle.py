"""HerculesBeetle (Divine): the strongest of them all. A Hercules beetle as big as a siege engine: black shield, wing cases of old gold, each with a branch of laurel that shines, two horns
that close like a gate. Over its shoulders it wears the skin of the lion it has slain; the great horn grows out of the golden mask.
MOVE: 2.2 s. It bows (Head and Horn 12 degrees down, 0 to .4), sets its horns under something nobody can see, trembles under the weight (.4 to .9), then heaves: the body
tips up by 18 degrees, Horn and Head 25 degrees up (.9 to 1.3), WingL and WingR snap open by 20 degrees and light pours out; it holds (1.7) and stamps down (2.2).
EFFECT: at 1.1 a round pillar of cream-gold light (255, 236, 170) rises from Lift between the horns, with blocks of dust and broken marble that go up in it; as it stamps
a square shock ring of dust runs out from Ground and the seam of its back (BodyGlow) flashes once."""
import math

import numpy as np

import beast_facets as F
from beast_facets import both, flip, hull, loft, mix, move
from beasts import _gear as G, _hair as H, _insect, _s11_greek as O, _s7_face as E

BLACK, EDGE, BROWN = (40, 34, 46), (112, 98, 124), (20, 16, 26)
OLIVE, PALE, MOSS = (232, 188, 54), (255, 230, 118), (150, 104, 30)
LIGHT = (255, 232, 140)
CREAM = (255, 244, 214)
HORN = [(0, (24, 20, 30)), (.45, (66, 54, 74)), (.74, (150, 104, 60)), (1, (255, 226, 150))]
FUR = [[(0, (120, 60, 20)), (.5, (222, 140, 44)), (1, (255, 206, 106))], [(0, (90, 44, 20)), (.5, (180, 100, 34)), (1, (238, 164, 66))]]
TILT, ABOUT = -13, np.array((0, .8, 2.0))


def black(c, n):
    return mix(BLACK, EDGE, np.clip(n[:, 2] * .60 + .06, 0, 1))


def t(*shapes):
    return [move(s, rot=(TILT, 0, 0), about=ABOUT) for s in shapes]


def tp(p):
    return t((np.array([p], float), []))[0][0][0]


def ts(skin):
    m = F.turn((TILT, 0, 0))
    return F.Skin([(q - ABOUT) @ m.T + ABOUT for q in skin.q], list(skin.c))


ANGLES, FIELD, ROWS = (4, 16, 45, 74, 92, 108), (16, 74), (-.25, .35, 1.2, 2.2, 3.1, 3.72)        # the net of a wing case, and the dark field in it
Y = (-.25, .35, 1.2, 2.2, 3.1, 3.75)
WIDE = lambda y: np.interp(y, Y, (1.62, 1.98, 2.10, 1.86, 1.22, .30))                      # noqa: E731
HIGH = lambda y: np.interp(y, Y, (1.32, 1.62, 1.70, 1.42, .90, .20))                       # noqa: E731


def place(a, y, up=0.0):
    """a point on the wing case: a = degrees from the top, y along the body"""
    q = math.radians(a)
    return np.array(((WIDE(y) + up) * math.sin(q), y, 1.95 + (HIGH(y) + up) * math.cos(q)))


def out(a, y):
    q = math.radians(a)
    return O.unit((math.sin(q) / WIDE(y), .10 if y < 1.6 else .28, math.cos(q) / HIGH(y)))


def build():
    b = F.Beast("HerculesBeetle", "Divine", 8.0, 8.5)
    b.part("Body", None, "part", "breathe", (0, .6, 2.0))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    # ---- the trunk below: black rings, and light where the wing cases part
    ys = (-.3, .5, 1.4, 2.3, 3.1, 3.6)
    b.put("Body", F.skin(t(loft([(0, y, 1.9) for y in ys], [(WIDE(y) * .90, HIGH(y) * .80, .95 - .12 * abs(y - .8)) for y in ys], 8, square=.88)), 170, .07, 1, True).paint(black))
    b.solid("Body", t(*[loft([(0, y - .26, 1.85), (0, y + .06, 1.82), (0, y + .28, 1.85)], [(WIDE(y) * .90, .1, .92), (WIDE(y) * .97, .1, 1.04), (WIDE(y) * .90, .1, .90)], 8, square=.85) for y in (.35, 1.05, 1.75, 2.45)]), black)
    b.solid("BodyGlow", t(hull([(x * w, y, z) for x in (-1, 1) for y, z, w in ((-.2, 3.10, .10), (1.0, 3.54, .25), (2.2, 3.28, .20), (3.35, 2.50, .04), (-.2, 2.6, .10), (3.3, 2.2, .04))])), LIGHT)

    # ---- the wing cases: old gold with a dark field, a border with an open key line, a little open
    for s, tag in ((1, "L"), (-1, "R")):
        hinge = np.array((.30, -.30, 3.1))
        lift = lambda q: move(q, rot=(3, -5, -5), about=hinge)                              # noqa: E731
        m = (lambda q: t(lift(q))[0]) if s > 0 else (lambda q: flip(t(lift(q))[0]))
        root = tp(hinge) * (s, 1, 1)
        b.part("Wing" + tag, "Body", "part", "flap", tuple(root))
        grid = [[place(a, y) for a in ANGLES] for y in ROWS]
        shell = F.bare([_insect.sheet(grid, .20)])
        shell.paint(lambda c, n: mix(mix(OLIVE, PALE, np.clip(n[:, 2] - .15, 0, 1)), MOSS, np.clip(.25 - n[:, 2], 0, 1) * .9))
        for i, q in enumerate(shell.q):                     # a dark field in a golden frame: whole tiles of the sheet, so its border is crisp
            c = q.mean(0)
            ang = math.degrees(math.atan2(c[0] / WIDE(c[1]), (c[2] - 1.95) / HIGH(c[1])))
            if FIELD[0] < ang < FIELD[1] and .35 < c[1] < 3.1 and F.normal(q) @ out(ang, c[1]) > .3:
                shell.c[i] = mix((58, 42, 50), (96, 74, 84), np.array([F.normal(q)[2]]))[0]
        b.put("Wing" + tag, F.Skin([m((q, []))[0] if s > 0 else m((q, []))[0][::-1] for q in shell.q], shell.c))
        line = [place(96, y, .07) for y in (-.15, .4, 1.2, 2.1, 2.9, 3.4)]
        b.solid("Wing" + tag, [m(q) for q in O.key(line, lambda p: out(96, p[1]), .34, 9, .075, .07)], O.GOLD)
        for a, z in ((112, .13), (78, .11)):                # two beads frame it
            b.solid("Wing" + tag, [m(loft([place(a, y, .04) for y in (-.25, .4, 1.2, 2.1, 2.95, 3.55)], [z] * 5 + [z * .5], 5, (1, 0, 0)))], O.GOLD)
        b.solid("Wing" + tag, [m(loft([place(5, y, .06) for y in (-.25, .4, 1.2, 2.1, 2.95, 3.65)], [.12] * 5 + [.05], 5, (1, 0, 0)))], O.GOLD)
        for a in FIELD:                                     # the frame
            b.solid("Wing" + tag, [m(loft([place(a, y, .10) for y in (.35, 1.2, 2.2, 3.1)], [.075] * 4, 5, (1, 0, 0)))], O.GOLD)
        for y in (.35, 3.1):
            b.solid("Wing" + tag, [m(loft([place(a, y, .10) for a in np.linspace(*FIELD, 4)], [.075] * 4, 5, (0, 1, 0)))], O.GOLD)
        # a branch of laurel in it: golden leaves in pairs, a stem and berries of light
        b.part("Wing" + tag + "Glow", "Wing" + tag, "glow", glow=LIGHT)
        skin = lambda q: F.Skin([m((x, []))[0] if s > 0 else m((x, []))[0][::-1] for x in q.q], q.c)        # noqa: E731,B023
        mid = sum(FIELD) / 2
        stem_ = [place(mid, y, .13) for y in (3.02, 2.5, 1.9, 1.3, .80)]
        b.solid("Wing" + tag + "Glow", [m(loft(stem_, [.045, .06, .06, .055, .03], 4, (1, 0, 0)))], LIGHT)
        for i, y in enumerate((2.90, 2.42, 1.90, 1.40, .98)):
            p, n = place(mid, y, .12), out(mid, y)
            up = O.unit(np.array((0, -1.0, 0)) - n * -n[1])
            side = np.cross(n, up)
            k = (.74, .94, 1.02, .94, .66)[i]
            for e in (1, -1):
                d = O.unit(up * .80 + side * e)
                b.put("Wing" + tag, skin(G.fin(p, d + n * .10, np.cross(n, d), k, k * .27, G.GOLD, "leaf", .45)), studs=False)
                if i in (1, 2, 3):
                    b.put("Wing" + tag + "Glow", skin(G.place(G.stone(.115, LIGHT, 5), p + side * e * .20 * k - up * .20 * k, n)), studs=False)
        b.put("Wing" + tag, skin(G.fin(place(mid, .95, .12), (0, -1, .1), (1, 0, 0), .56, .15, G.GOLD, "leaf", .45)), studs=False)
        b.spot("Wing" + tag, tp(place(50, 2.4, .2)) * (s, 1, 1), "Wing" + tag)

    # ---- the neck shield, black, with a golden rim
    pron = F.skin([loft([(0, -1.95, 2.05), (0, -1.60, 2.05), (0, -.95, 2.0), (0, -.28, 1.98)], [(1.02, .86, .70), (1.42, 1.20, .92), (1.78, 1.55, 1.05), (1.80, 1.62, 1.05)], 10, square=.92)], 240, .07, 2, True)
    b.put("Body", ts(pron.paint(black)))
    b.put("Body", ts(G.strap(pron, (0, -.42, 2.1), (0, 1, 0), .26, G.GOLD, None, .13, 16, round_=True)), studs=False)

    # ---- the lion's skin: a golden mask on the brow of the shield, the mane over its shoulders
    b.part("Horn", "Body", "part", "follow", tuple(tp((0, -.9, 3.0))))
    b.part("HornGlow", "Horn", "glow", glow=LIGHT)
    b.part("Mane", "Horn", "part", "ruffle", tuple(tp((0, -.7, 2.7))))
    core = H.volume([(0, -1.62, 2.78), (0, -1.25, 2.85), (0, -.70, 2.80), (0, -.10, 2.70)], [(.95, .86, .6), (1.36, 1.20, .9), (1.58, 1.34, 1.1), (1.2, 1.05, .9)], (84, 40, 20))
    hair, _ = H.mane(core, [((0, -1.40, 2.86), 13, 2.0, FUR[0], 132), ((0, -.80, 2.82), 13, 2.35, FUR[1], 126)], FUR[0], "lock", fall=.85, seed=6, lift=1.2, curl=.09)
    b.put("Mane", ts(hair), studs=False)
    T = E.Frame((0, -1.62, 2.98), 1.22, (12, 0, 0))
    gold = lambda *q: b.solid("Horn", t(*T(*q)), O.GOLD)                                    # noqa: E731
    gold(hull([(.62, .30, .55), (.70, -.20, .62), (.46, -.62, .60), (.80, .05, .10), (.70, -.42, .05), (.50, .3, -.2)], True))
    gold(hull([(.22, -.50, .52), (.17, -1.12, .22), (.30, -1.10, .02), (.36, -.98, -.18), (.44, -.45, -.12), (.12, -1.20, .06), (.12, -1.12, -.20)], True))
    gold(*both(hull([(.12, -.70, .44), (.20, -.86, .46), (.70, -.52, .72), (.86, -.05, .86), (.74, -.42, .46), (.16, -.80, .30)]), hull([(.40, -.70, .06), (.80, -.28, .16), (.84, .05, -.16), (.62, -.50, -.30)]),
               hull([(.62, .10, .55), (1.02, .05, .62), (1.10, .16, 1.00), (.78, .16, 1.04), (.80, .32, .70)])))
    b.solid("Horn", t(*T(*both(hull([(.22, -.76, .26), (.58, -.60, .40), (.62, -.54, .22), (.26, -.74, .12), (.4, -.4, .25)])), hull([(.16, -1.17, .24), (.20, -1.08, .06), (.05, -1.24, .02), (.12, -1.0, .20)], True))), (70, 36, 24))
    b.solid("HornGlow", t(*T(*both(hull([(.30, -.755, .25), (.52, -.665, .33), (.54, -.655, .22), (.36, -.745, .15), (.4, -.5, .24)])))), LIGHT)
    b.solid("Horn", t(*T(*both(F.horn([(.24, -1.06, -.12), (.25, -1.12, -.38), (.23, -1.04, -.62)], .085, 5, 3, up=(0, 1, 0), full=.45)), *E.row((.33, -.92, -.16), (.42, -.55, -.12), 3, (.20, .15), .06))), CREAM)

    # ---- the great horn: out of the brow of the mask, forward over everything, its tip bent down
    path = [tp(p) for p in ((0, -1.45, 3.45), (0, -2.20, 4.70), (0, -3.70, 5.45), (0, -5.10, 5.30), (0, -6.05, 4.45))]
    r = .54
    b.put("Horn", G.horn(path, r, HORN, 0, None, .55, .80, socket=(214, 150, 40)), G.cuffs(path, r, (.13, .30), .055, G.GOLD, None, .55, .80), studs=False)
    stem = G.Stem(path, r, None, .55, .80)
    for s, long in ((.44, .85), (.60, .58)):                # the teeth below it
        p, d, u, _ = stem.at(s)
        b.put("Horn", G.fin(p - u * stem.wide(s) * .5, -u + d * .35, -d, long, .30, HORN, "blade", .5), studs=False)
    brush = [stem.at(s)[0] - stem.at(s)[2] * stem.wide(s) * .72 for s in (.17, .24, .31, .38)]
    b.put("Horn", O.plume(brush, lambda p: (0, -.25, -1), (.62, .70, .50), .24, FUR[0], 7, .5), studs=False)          # the golden brush that this beetle really has there
    tip = np.array(path[-1])

    # ---- its own head: black, with the second horn under the chin, so that the face stays free
    f = E.Frame(tp((0, -1.75, 1.70)), 1.20, (TILT + 6, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(f.at((0, .25, 0))))
    skull = hull([(.48, .45, .40), (.52, -.35, .46), (.80, .05, .08), (.72, -.45, .0), (.56, -.70, -.10), (.50, -.60, -.38), (.56, .3, -.40), (.30, -.86, .10)], True)
    head = F.skin(f(skull), 170, .045, 1, True).paint(black)
    E.eyes(b, head, f, (.50, -.58, .14), (-.50, .84, -.16), BROWN, LIGHT, BLACK, 1.35, lift=.05)
    b.put("Head", head)
    b.solid("Head", f(*both(hull([(.05, -.84, .22), (.05, -.70, .48), (.12, -.92, .34), (.64, -.60, .44), (.98, -.20, .74), (.80, .10, .52), (.62, -.44, .28)]))), O.GOLD)      # a golden brow
    for s, tag in ((1, "L"), (-1, "R")):                    # mandibles
        k = (lambda q: q) if s > 0 else H.mirror
        b.part("Jaw" + tag, "Head", "part", "twitch", tuple(f.at((.50 * s, -.55, -.26))))
        b.put("Jaw" + tag, k(G.claw([f.at(p) for p in ((.46, -.48, -.26), (.92, -.98, -.34), (.80, -1.42, -.32), (.30, -1.62, -.24))], .22, HORN, cuff=G.GOLD, up=(1, -.2, 0))), studs=False)
    low = [f.at(p) for p in ((0, -.50, -.24), (0, -1.40, -.52), (0, -2.40, -.46), (0, -3.10, -.02), (0, -3.30, .52))]
    b.put("Head", G.horn(low, .32, HORN, 0, None, .55, .80, socket=BLACK), G.cuffs(low, .32, (.18,), .07, G.GOLD, None, .55, .80), studs=False)
    stem = G.Stem(low, .32, None, .55, .80)
    for s, long in ((.36, .50), (.52, .72), (.70, .44)):
        p, d, u, _ = stem.at(s)
        b.put("Head", G.fin(p - u * stem.wide(s) * .5, -u + d * .35, -d, long, .24, HORN, "blade", .5), studs=False)

    # ---- four legs like the feet of a siege engine
    gold = lambda c, n: O.GOLD(c, n)                                                        # noqa: E731
    for s in (1, -1):
        d = .30 * s
        _insect.leg(b, "F" + ("L" if s > 0 else "R"), (1.35 * s, -.85, 1.75), (2.75 * s, -1.65 - d, 2.55), (3.35 * s, -2.35 - d, 0), .46, black, black, gold)
        _insect.leg(b, "H" + ("L" if s > 0 else "R"), (1.45 * s, 1.55, 1.45), (2.85 * s, 2.35 + d, 2.15), (3.35 * s, 3.35 + d, 0), .46, black, black, gold)

    # sparks that rise out of the open back
    b.part("Motes", "Body", "glow", "float", tuple(tp((0, 1.6, 4.4))), LIGHT)
    b.solid("Motes", [F.gem(tp((x, y, z)), (x, -1, .4), 4, q, q * .28, q * .3, a) for x, y, z, q, a in ((.35, .9, 4.35, .26, 8), (-.50, 1.7, 4.55, .20, -12), (.25, 2.5, 4.05, .16, 20), (-.15, .2, 4.80, .15, 0), (.75, 1.9, 4.90, .13, 10))], LIGHT)
    b.spot("Lift", (0, tip[1] + .3, tip[2] - 1.0), "Horn")
    b.spot("HornTip", tip, "Horn")
    b.spot("Ground", (0, 0, 0), "Body")
    return b
