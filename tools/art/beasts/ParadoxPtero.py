"""ParadoxPtero (Cosmic): a pterosaur that is here three times at once. It stoops with its talons in front, a crest like a sickle on its long skull, plum armour over
amber hide, and behind every wing beat hang the two beats before it as wings of light. Under its feet turns a dial that has burst into pieces.
MOVE: it lifts its wings into their own shadows and stops dead (0.38 to 0.62 s), beats down once and jerks forward (0.78 s), stands still, and slides home in
three short steps, as if it were seen at three moments (1.05, 1.31 and 1.57 s); the two wings of light follow the beat one after the other.
EFFECT: lime strokes (170, 255, 120) off WingL and WingR with the beat, twelve strokes and brass cogs fly out of Dial; at each step a few wisps of lime stay
behind the wings. Written in src/client/Pets/Moves/S13.luau."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _hair as H  # noqa: E402
import _mech as M  # noqa: E402
import _s13_time as T  # noqa: E402
import _s7_face as E  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, curve, hull, loft, stroke, window  # noqa: E402

A = np.array
AMBER, SUN, RUST, DARK = (240, 122, 42), (255, 186, 92), (140, 44, 44), (44, 20, 40)
CREAM, LIGHT, MOUTH = (252, 240, 212), (150, 255, 96), (130, 30, 70)
MEMBRANE = [(0, (122, 34, 52)), (.35, (206, 70, 40)), (.70, (255, 146, 54)), (1, (255, 214, 128))]
BONE = [(0, (150, 104, 76)), (.4, (238, 214, 170)), (1, (255, 252, 236))]
SICKLE = [(0, (112, 32, 50)), (.35, (226, 92, 40)), (.75, (255, 176, 84)), (1, CREAM)]
BRASS = T.BRASS
PLUM = [(0, (58, 18, 52)), (.5, (112, 34, 74)), (1, (196, 84, 104))]
SCALE = [(0, (64, 20, 54)), (.55, (120, 36, 72)), (.80, (206, 82, 62)), (1, (255, 206, 120))]
ECHO = [(0, (52, 122, 70)), (.45, (110, 214, 84)), (1, (206, 255, 140))]
FADED = [(0, (112, 178, 104)), (.45, (170, 236, 132)), (1, (236, 255, 204))]
hide = lambda c, n: F.ramp([(-1, (255, 206, 120)), (-.35, SUN), (.05, AMBER), (.45, (186, 66, 46)), (1, (112, 36, 56))], n[:, 2])      # noqa: E731  dark above, light below
bone = lambda c, n: F.mix(A((200, 160, 116), float), A((255, 250, 230), float), np.clip(.5 + .55 * n[:, 2], 0, 1))        # noqa: E731

ROOT, ELBOW, WRIST = (.45, -.55, 5.05), (2.05, .20, 5.60), (3.00, -.75, 7.05)
RAYS = [[WRIST, (4.75, -.35, 8.35), (6.90, 1.05, 8.55)], [WRIST, (4.65, .45, 7.30), (6.10, 2.15, 6.65)], [WRIST, (3.95, .90, 6.10), (4.85, 2.75, 4.95)]]
INNER, SIDE = [ELBOW, (2.00, 1.20, 4.75), (2.45, 2.65, 3.75)], [ROOT, (.62, .60, 4.55), (.70, 1.75, 3.95)]


def wing(b, tag, s):
    m = (lambda q: q) if s > 0 else F.flip
    name = "Wing" + tag
    b.part(name, "Body", "part", "flap", (.60 * s, -.55, 5.10))
    b.part(name + "Glow", name, "glow", glow=LIGHT)
    lines = []
    for i, (a, c, sag) in enumerate(((RAYS[0], RAYS[1], .22), (RAYS[1], RAYS[2], .24), (RAYS[2], [WRIST, *INNER], .20), (INNER, SIDE, .22))):
        shape, grid, n = F.web(a, c, sag=sag, billow=.12)
        far = np.linalg.norm(grid[-1] - grid[0].mean(0), axis=1).max()
        o = grid[0].mean(0) * (s, 1, 1)
        b.put(name, F.bare([m(shape)]).paint(lambda p, q: F.ramp(MEMBRANE, np.linalg.norm(p - o, axis=1) / far * 1.04)), studs=False)       # noqa: B023
        for row, w in ((3, .030), (4, .055)) if i < 3 else ((4, .045),):       # the edge of the skin, repeated further in
            line = grid[row] * .75 + grid[row + 1] * .25
            line[0], line[-1] = line[0] * .94 + line[1] * .06, line[-1] * .94 + line[-2] * .06
            lines.append(m(loft(line, [(w, .055)] * 5, 4, n, 0)))
    b.solid(name + "Glow", lines, LIGHT)
    arm = F.skin([m(loft(curve([ROOT, (1.25, -.20, 5.45), ELBOW], 4), [.36, .40, .34, .28, .28], 7, (0, 1, 0))), m(loft([ELBOW, (2.55, -.25, 6.30), WRIST], [.29, .27, .26], 7, (0, 1, 0)))], 170, .05, 1).paint(hide)
    b.put(name, arm)
    for i, t in enumerate(RAYS):
        b.solid(name, [m(loft(curve(t, 5), [q * (1 if i == 0 else .62) for q in (.20, .165, .135, .11, .08, .03)], 5, (0, 1, 0)))], hide if i else lambda c, n: F.mix(RUST, SUN, np.clip(.4 + .7 * n[:, 2], 0, 1)))
    side = (lambda q: q) if s > 0 else H.mirror
    for x, y, z in ((-.20, -.15, .35), (.02, -.30, .22), (.20, -.35, .02)):         # the three free fingers
        p = A(WRIST) + (x * .5, -.05, z * .4)
        T.wear(b, name, side(G.claw([p, p + A((x, y - .30, z + .22)) * .9, p + A((x * 1.5, y - .75, z - .10)) * .95], .13, BONE)))
    T.wear(b, name, side(G.place(G.pauldron(.66, BRASS, [(0, (90, 28, 46)), (.5, (176, 58, 44)), (1, (255, 150, 90))], 3, light=LIGHT), A(ROOT) + (.42, -.15, .30), (.55, -.62, .60))), LIGHT)
    T.wear(b, name, side(T.cog(A(ELBOW) + (0, -.34, .02), (0, -1, .1), .36, 8, .09, BRASS, 0)))
    b.spot(name, (6.6 * s, 1.0, 8.4), name)
    # the two beats before this one: whole wings of pale light, each a step further back and up, with one bright front edge.
    # Closed skins and not outlines: seen from the side the nearer one covers the next, and nothing tangles
    for k, stops in enumerate((ECHO, FADED)):
        echo = "Echo%s%s" % ("2" if k else "", tag)
        b.part(echo, "Body", "part", "flap", (.60 * s, -.55, 5.10))
        b.part(echo + "Glow", echo, "glow", glow=LIGHT)
        turned = lambda p: (A(p, float) - ROOT) * (.96 - .08 * k) @ F.turn((0, -25 - 21 * k, 0)).T + ROOT + (0, .55 + .55 * k, .10)       # noqa: E731,B023
        for a, c, sag in ((RAYS[0], RAYS[1], .22), (RAYS[1], RAYS[2], .24), (RAYS[2], [WRIST, *INNER], .20), (INNER, SIDE, .22)):
            shape = F.web(a, c, sag=sag, billow=.12, rows=3, thick=.07)[0]
            v = turned(shape[0])
            o, far = turned([a[0]])[0], 4.6 if a is not INNER else 3.0
            b.put(echo, F.bare([m((v, shape[1]))]).paint(lambda p, q: F.ramp(stops, np.linalg.norm(p * (s, 1, 1) - o, axis=1) / far)), studs=False)       # noqa: B023
        front = turned(curve([ROOT, ELBOW, WRIST, RAYS[0][1], RAYS[0][2]], 7))
        b.solid(echo + "Glow", [m(loft(front, [q * (1 - .22 * k) for q in (.06, .11, .14, .15, .14, .12, .09, .03)], 5, (0, 1, 0)))], LIGHT)


def build():
    b = F.Beast("ParadoxPtero", "Cosmic", 8.0, 11.0)

    # ---- body: a deep keel of flight muscle, it hangs in the air with its breast raised
    b.part("Body", None, "part", "hover", (0, .2, 4.6))
    body = F.skin([loft([(0, 2.0, 3.85), (0, 1.35, 4.10), (0, .5, 4.40), (0, -.35, 4.78), (0, -.95, 5.20), (0, -1.25, 5.60)], [(.44, .40), (.82, .66), (1.10, .86, .98), (1.34, .98, 1.36), (1.14, .90, 1.20), (.80, .80)], 8, square=.9),
                   *both(blob((.62, -.80, 4.62), (.64, .62, .92), (-28, 0, 0)), blob((.95, -.45, 5.25), (.52, .62, .46)))], 320, .055, 2, True).paint(hide)
    look = (-1, 0, 0)
    for i, y in enumerate((-.40, .15, .70, 1.25)):
        body.mark([window((0, y, 5.0 - .28 * i), look, [(-.16, .8), (.18, .8), (.10, -.05), (-.08, -.55 - .1 * (i % 2))])], RUST, **F.ROUND)
    b.put("Body", body)
    b.solid("Body", F.scutes([(0, -1.15, 5.35), (0, -.85, 4.85), (0, -.35, 4.48), (0, .30, 4.20), (0, .95, 3.98), (0, 1.55, 3.80)], [.66, .84, .92, .76, .60, .44], [.62, 1.02, 1.10, .88, .70, .52], lambda i: (0, -1, -.6 - .5 * i), .12), bone)
    T.wear(b, "Body", G.crest(body, [(0, -.7, 5.9), (0, .3, 5.2), (0, 1.7, 4.5)], 6, .95, SICKLE, "blade", (1, .66, .84), .40, .8, (.9, 1.0, .6), thick=.36))
    # its armour: plum scales with bright edges over back and flanks, a breastplate with a light in it
    rows = [[(.95, -.75, 5.75), (1.30, -.65, 5.20), (1.10, -.70, 4.45)], [(.70, -.10, 5.60), (1.30, -.05, 5.00), (1.10, -.15, 4.20)], [(.55, .55, 5.25), (1.10, .55, 4.75), (.90, .45, 4.05)], [(.40, 1.15, 4.80), (.78, 1.15, 4.35), (.60, 1.05, 3.85)]]
    for i, ln in enumerate(rows[::-1]):
        b.put("Body", G.scales(body, [ln], (0, 1, -.35), (.62, .78, .92, .98)[i], (3, 4, 4, 4)[i], SCALE, .50, 11, both=True), studs=False)
    at, out = G.spot(body, (0, -.75, 4.95), (0, 1, -.62), 180, .5)
    T.wear(b, "Body", G.place(G.chest(.86, BRASS, PLUM, light=LIGHT), at + out * .10 + (0, -.05, .35), out + A((0, -.25, .10))), LIGHT)

    # ---- legs stretched forward, talons open
    for tag, s, dy, dz in (("L", 1, 0, 0), ("R", -1, -.35, 0)):
        hip = A((.48 * s, 1.25, 4.00))
        knee, heel, foot = hip + (.30 * s, -.95 + dy, -.45 + dz), hip + (.34 * s, -.55 + dy, -1.50 + dz), (.86 * s, -.25 + dy)      # the talons touch the ground
        up, low = T.birdleg(b, tag, hip, knee, heel, foot, ((.54, .74), .32, .22, .19), hide, T.coat(SUN, (196, 88, 44), RUST), BONE, 2.0, .20, tris=(90, 230), lift=.92 + dz)
        T.wear(b, "Shin" + tag, G.strap(low, knee * .35 + heel * .65, heel - knee, .22, BRASS, None, .08, 10, round_=True))
        b.spot("Foot" + tag, (foot[0], foot[1] - .5, .97 + dz), "Shin" + tag)

    # ---- neck
    b.part("Neck", "Body", "part", "nod", (0, -1.05, 5.45))
    line = curve([(0, -.95, 5.30), (0, -1.75, 5.90), (0, -2.02, 6.75), (0, -2.45, 7.40)], 8)
    r = np.linspace(.86, .56, 9)
    neck = F.skin([loft(line, [(q * .92, q) for q in r], 8, (0, 1, 0))], 170, .05, 1).paint(hide)
    for i, z in enumerate((6.1, 6.55, 7.0)):
        neck.mark(stroke((0, -1.55 - .12 * i, z + .1), look, [(-.42, .20), (.0, .04), (.34, -.20)], (.03, .17, .03)), RUST, **F.ROUND)
    b.put("Neck", neck)
    for i, y in enumerate((2, 4, 6)):
        b.put("Neck", G.scales(neck, [[line[y] + (.2, .6, .2), line[y] + (.9, .1, 0)]], line[y - 1] - line[y] + (0, .1, 0), .74 - .06 * i, 2, SCALE, .54, 12, both=True), studs=False)
    b.solid("Neck", F.scutes(line, r * .70, r * .95, lambda i: (0, -1, -.35), .10), bone)
    T.wear(b, "Neck", G.crest(neck, line[::-1][1:] + (0, .5, .2), 5, .62, SICKLE, "blade", (1, .7, .85), .42, .4, (.8, 1.0, .9), thick=.36))

    # ---- head: a lance with teeth, a sickle behind it
    P = E.Frame((0, -2.70, 7.56), 1.62, (15, 0, 0))
    b.part("Head", "Neck", "part", "nod", tuple(P.at((0, .20, -.08))))
    skull = hull([(.28, .46, .36), (.34, -.34, .44), (.46, .02, .14), (.44, -.44, .02), (.34, .42, -.26), (.32, -.50, -.22)], True)
    lance = hull([(.24, -.40, .38), (.13, -1.30, .30), (.17, -1.40, .06), (.10, -2.50, .04), (.03, -2.86, -.06), (.08, -2.50, -.12), (.32, -.50, -.20)], True)
    brow = hull([(.07, -.54, .42), (.12, -.92, .36), (.50, -.52, .52), (.68, .04, .68), (.58, -.30, .34), (.12, -.84, .24), (.26, -.06, .56)])
    cheek = hull([(.34, -.62, .0), (.56, -.26, .06), (.62, .10, -.12), (.48, -.24, -.32), (.30, -.4, -.16)])
    head = F.skin(P(skull, lance, *both(brow, cheek)), 360, .038, 1, True).paint(hide)
    E.maw(head, P, (0, 0, -1), MOUTH, .5)
    head.mark(stroke(P.at((.3, -1.3, .1)), P.to((-1, .1, 0)), [(-1.2, .06), (-.2, .04), (.7, .10)], (.02, .11, .05), deep=.8), RUST)
    E.eyes(b, head, P, (.36, -.56, .17), (-.60, .78, -.12), DARK, LIGHT, RUST, .98)
    b.put("Head", head)
    crest = lambda k: (P.at((0, -.10, .30)), P.to((0, .95, .78 + .20 * k)), P.to((0, .78, -.95)))        # noqa: E731
    RINGS = ((0, -.62, .70, 1), (.20, -.84, .84, 1), (.44, -.72, .88, .85), (.66, -.22, .98, .62), (.84, .52, 1.20, .38), (1, 1.60, 1.60, 0))
    p, w, k = crest(0)
    T.wear(b, "Head", G.fin(p, w, k, 4.55, 1.02, SICKLE, RINGS, .17, edge=BONE))
    T.wear(b, "Head", G.fin(p + T.unit(w) * .60, w, k, 2.9, 1.02, LIGHT, ((0, -.12, .12, .6), (.35, -.16, .26, 1), (.7, .06, .40, .8), (1, .62, .62, 0)), .25), LIGHT)
    for s in (1, -1):                                       # side blades below it
        T.wear(b, "Head", G.fin(P.at((.36 * s, .16, .18)), P.to((.55 * s, 1, .28)), P.to((0, .3, -1)), 1.35, .26, SICKLE, "blade", .40))
        T.wear(b, "Head", G.fin(P.at((.42 * s, .20, -.10)), P.to((.60 * s, 1, -.10)), P.to((0, .1, -1)), .90, .19, SICKLE, "blade", .40))
    T.wear(b, "Head", G.fin(P.at((0, -.85, .26)), P.to((0, .28, 1)), P.to((0, 1, 0)), .95, .34, SICKLE, "plate", .28, edge=BONE))
    b.solid("Head", P(*both(hull([(.12, -1.40, .24), (.18, -1.30, .16), (.12, -1.62, .18), (.16, -1.56, .10), (.10, -1.46, .14)]))), DARK)
    b.part("HeadFace", "Head", "face")
    b.solid("HeadFace", P(*E.row((.09, -2.40, -.10), (.28, -.72, -.18), 7, (.34, .20), .062, lean=-.35)), (255, 250, 232))
    hinge = (0, -.30, -.18)
    b.part("Jaw", "Head", "part", "snap", tuple(P.at(hinge)))
    J = P.open(hinge, 22)
    jaw = F.skin(J(hull([(.32, -.24, -.14), (.28, -.32, -.42), (.15, -1.30, -.16), (.10, -1.30, -.38), (.07, -2.30, -.10), (.02, -2.62, -.06), (.05, -2.20, -.24)], True)), 130, .036, 1, True).paint(hide)
    E.maw(jaw, P, E.tongue_way(22), MOUTH, .8, 9, 9)
    b.put("Jaw", jaw)
    b.solid("Jaw", J(hull([(.03, -1.10, -.34), (.03, -2.10, -.20), (.02, -1.75, -.72), (.03, -1.35, -.40)], True)), bone)
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", J(*E.row((.07, -2.22, -.12), (.23, -.70, -.16), 6, (.32, .18), .058, 1, -.35)), (255, 250, 232))
    b.part("JawGlow", "Jaw", "glow", glow=LIGHT)
    b.solid("JawGlow", J(loft([(0, -.30, -.13), (0, -.80, -.12), (0, -1.40, -.13)], [(.17, .05), (.14, .05), (.05, .02)], 6)), LIGHT)

    # ---- tail: a whip with a rudder
    b.part("Tail", "Body", "part", "swish", (0, 1.75, 3.98))
    line = curve([(0, 1.6, 4.02), (0, 2.6, 3.60), (.25, 3.6, 3.55), (.65, 4.5, 4.05)], 9)
    tail = F.skin([loft(line, [(q, q) for q in np.linspace(.34, .09, 10)], 7)], 110, .04).paint(hide)
    b.put("Tail", tail)
    e, t = line[-1], T.unit(line[-1] - line[-2])
    u = T.unit(A((0, 0, 1.0)) - t * t[2])
    T.wear(b, "Tail", G.crest(tail, line[1:-1] + (0, 0, .3), 5, .55, SICKLE, "blade", (1, .7, .85), .42, .9, (1.0, .9, .7), thick=.4))
    for q in (1, -1):
        T.wear(b, "Tail", G.fin(e - t * .25, t + u * q * .62, u * q, 1.55, .34, SICKLE, "blade", .30, edge=BONE))
    T.wear(b, "Tail", T.hand(e - t * .2, t, u, 1.35, .22, BRASS, "spade", .5))

    # ---- the dial that burst: four arcs of brass, loose hour strokes and its one hand turn under it
    c = A((0, .55, 1.15))
    b.part("Planet", "Body", "part", "spin", tuple(c))
    b.part("PlanetGlow", "Planet", "glow", glow=LIGHT)
    tone = lambda c_, n: F.mix(T.ink(BRASS, .2), T.ink(BRASS, 1), np.clip(.5 + .5 * n[:, 2], 0, 1))              # noqa: E731
    for i, (a0, arc, dz, dr) in enumerate(((8, 66, 0, 0), (92, 52, .16, .14), (160, 78, -.12, -.05), (258, 74, .08, .10))):
        b.solid("Planet", [M.hoop(c + (0, 0, dz), (0, 0, 1), 2.15 + dr, .13, .10, max(3, arc // 15), a0, arc)], tone)
    for i in range(12):
        a = math.radians(30 * i + 11)
        d = A((math.sin(a), math.cos(a), 0))
        q = c + d * (1.76 + .05 * math.sin(i * 2.3)) + (0, 0, .16 * math.sin(i * 1.7))
        b.solid("PlanetGlow", [hull([q + d * x + np.cross(d, (0, 0, 1)) * y + (0, 0, z) for x in (-.20 - .08 * (i % 3 == 0), .20) for y in (-.05, .05) for z in (-.04, .04)])], LIGHT)
    d = A((math.sin(math.radians(40)), math.cos(math.radians(40)), .10))
    T.wear(b, "Planet", T.hand(c - d * .4, d, np.cross(d, (0, 0, 1)), 1.35, .24, BRASS, "spade", .4))
    b.spot("Dial", c, "Planet")

    wing(b, "L", 1)
    wing(b, "R", -1)
    b.spot("Mouth", P.at((0, -2.0, -.35)), "Head")
    return b
