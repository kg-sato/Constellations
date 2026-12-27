"""RunetailSquirrel (Secret): Ratatoskr, the runner on the world tree, who carries the quarrels from the eagle in its crown to the dragon at its roots. A lean
red beast in full run, two teeth like chisels, horns of living wood, a messenger's bag; and behind it a tail as large as a tree: a trunk of fur that
climbs in a great S over its back, wears a crown of glowing leaves, and carries the star signs that it has stolen.
MOVE: 2.5 s. 0 to .4 s it ducks, chest on the ground, Tail bends back 20 degrees; .4 to 1.3 s Tail, Tail2 and Tail3 whip round one after the other (.12 s
apart) in one full circle over its head while it runs on the spot; 1.3 s Tail strikes down behind it, all four legs braced; 1.3 to 2.5 s it stares, Jaw open.
EFFECT: mint (120, 255, 170). During the whirl the star signs (star, moon, leaf, acorn, spiral, drop, eye: only the ones of _s14_tree.SIGNS) come off Tail2
and Tail3 as lines of light, nine of them, fly out in a ring and turn slowly at 1.5 times its height; at the strike they all shoot down and burn into the
ground round it, one after the other (.06 s apart), each with a column of light as thin as a rope; the outline of a great round-crowned tree stands behind it
in light for .8 s; green sparks from CrownTop fall like leaves."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, horn, hull, loft, mix, ramp, window
from beasts import _gear as G
from beasts import _hair as H
from beasts import _mech as M
from beasts import _s14_tree as Y
from beasts import _s7_face as E

RUST, FLAME, WINE, SOOT = (226, 100, 34), (255, 160, 62), (128, 40, 30), (56, 28, 34)
CREAM, SAND = (255, 240, 208), (232, 184, 128)
LIGHT = (120, 255, 170)
FUR = [(0, WINE), (.40, RUST), (.80, FLAME), (1, (255, 214, 130))]
BIB = [(0, (214, 150, 96)), (.45, CREAM), (1, (255, 252, 238))]
TAIL = [(0, (110, 32, 28)), (.18, (190, 70, 30)), (.45, (244, 128, 40)), (.72, (255, 182, 80)), (.90, (255, 226, 164)), (1, (255, 250, 228))]
LEAF = [(0, (18, 104, 84)), (.45, (54, 190, 118)), (1, (190, 255, 176))]
BARK = [(0, (66, 40, 38)), (.5, (132, 84, 60)), (1, (208, 158, 108))]
ROCK = [(0, (52, 58, 84)), (.5, (104, 114, 148)), (1, (186, 200, 224))]
hide = Y.shade(FLAME, RUST, WINE, .75, .9)


def leg(b, tag, hip, knee, hock, foot, r, kind):
    up, low, claws = F.limb(hip, knee, hock, foot, r, (120, 190), w=1.06, l=1.62, h=.40, toes=4, claw=1.55)
    s, h, k = np.sign(hip[0]), np.array(hip, float), np.array(knee, float)
    up.paint(hide)
    low.paint(hide).mark(F.below(1.02), SOOT, **F.ROUND)
    b.part("Leg" + tag, "Body", "part", "leg", tuple(hip))
    b.part("Leg" + tag + "Glow", "Leg" + tag, "glow", None, tuple(hip), LIGHT)
    b.part("Shin" + tag, "Leg" + tag, "part", "shin", tuple(knee))
    at = h * .62 + k * .38 if tag[0] == "H" else h * .58 + k * .42      # a star sign burns on shoulder and haunch
    b.put("Leg" + tag + "Glow", Y.sign(kind, at, (s, 0, 0), (0, 0, 1), 1.05 if tag[0] == "H" else .84, LIGHT, .060, .06, on=up), studs=False)
    b.put("Leg" + tag, up)
    b.put("Shin" + tag, low)
    b.solid("Shin" + tag, claws, lambda c, n: mix(SAND, CREAM, .5 + .5 * n[:, 2]))
    if tag[0] == "F":
        b.put("Leg" + tag, H.fur(up, [[k + (-.34, .10, -.02), k + (.34, .10, -.02)], [k + (-.30, .20, .34), k + (.30, .20, .34)]], (0, .75, -.8), .95, 3, FUR, "lock", 3, lift=1.3, thick=.44), studs=False)
    else:
        w = np.array(hock, float)
        b.put("Shin" + tag, H.fur(low, [[w + (-.26, .1, .12), w + (.26, .1, .12)]], (0, .6, -.6), .75, 3, FUR, "lock", 4, lift=1.3, thick=.44), studs=False)
    w = np.array(hock, float)
    if tag[0] == "F":
        b.put("Shin" + tag, G.strap(low, k * .40 + w * .60, w - k, .30, [(0, (110, 70, 40)), (1, (176, 120, 66))], G.GOLD, .10, 10), studs=False)


def build():
    b = F.Beast("RunetailSquirrel", "Secret", 8.0, 13.0)
    b.part("Body", None, "part", "breathe", (0, .3, 2.8))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    # ---- the body of a runner: deep chest close to the ground, thin waist, high strong haunches
    body = F.skin([
        loft([(0, 2.35, 3.05), (0, 1.75, 3.25), (0, .95, 3.20), (0, .05, 2.95), (0, -.85, 2.70), (0, -1.60, 2.65), (0, -2.15, 2.85)],
             [(.56, .50, .50), (.88, .72, .70), (.74, .64, .58), (.80, .66, .72), (1.02, .78, 1.0), (.88, .74, .86), (.64, .62, .62)], 8, square=.88),
        *both(blob((.60, -1.05, 3.10), (.44, .74, .52), (-8, 0, 0)), blob((.64, 1.60, 3.25), (.50, .84, .66), (10, 0, 0)))], 270, .06, 2, True).paint(hide)
    for y, w in ((.75, .20), (.25, .17), (-.20, .14)):      # dark stripes over the ribs
        body.mark([window((0, y, 3.4), (-1, 0, 0), [(-w, .8), (w, .8), (w * .5, -.45), (-.10, -.95), (-w * .7, -.40)])], WINE, **F.ROUND)
    b.put("Body", body)
    belly = [(0, -2.1, 2.6), (0, -1.6, 2.0), (0, -.9, 1.78), (0, -.1, 2.2), (0, .8, 2.6)]
    ring = lambda y, z, r, lo, hi, m=5: [(math.sin(a) * r, y, z + math.cos(a) * r) for a in np.radians(np.linspace(lo, hi, m))]      # noqa: E731
    b.put("Body", H.fur(body, [ring(-1.05, 2.7, 1.2, 104, 180), ring(-1.85, 2.75, 1.0, 98, 180)], lambda p, n: np.array((0, .85, -.65)), 1.25, 3, BIB, "lock", 3, True, thick=.44, drop=.4), studs=False)
    b.put("Body", H.fur(body, [ring(.10, 3.0, 1.0, 0, 66), ring(-.75, 2.9, 1.2, 0, 84), ring(-1.55, 2.9, 1.0, 0, 92)], lambda p, n: np.array((p[0] * .12, 1.0, .12)), 1.45, 3, FUR, "lock", 5, True, thick=.46, lift=1.2, curl=.05), studs=False)
    # harness: a broad belt with a stone, the messenger's bag with its scroll on the L flank, a torc of gold round the neck
    mid = (0, .42, 3.05)
    p, o = G.spot(body, mid, (0, 1, 0), 48)
    strap, stone = G.split(H.join([G.strap(body, mid, (0, 1, 0), .34, [(0, (84, 46, 34)), (1, (150, 92, 54))], G.GOLD), G.place(G.jewel(.22, LIGHT, G.GOLD, LIGHT), p + o * .08, o)]), LIGHT)
    b.put("Body", strap, studs=False)
    b.put("BodyGlow", stone, studs=False)
    p, o = G.spot(body, mid, (0, 1, 0), 98)
    b.put("Body", G.place(G.satchel(.74), p + o * .06 + (0, .10, -.12), o), studs=False)

    front, hind = ((.50, .66), .36, .25), ((.60, .98), .46, .26)
    leg(b, "FL", (.88, -1.25, 2.55), (1.16, -1.55, 1.55), (1.16, -2.72, .95), (1.18, -3.30), front, "moon")
    leg(b, "FR", (-.88, -1.25, 2.55), (-1.16, -.55, 1.52), (-1.12, -.90, .72), (-1.14, -1.22), front, "moon")
    leg(b, "HL", (.78, 1.60, 2.95), (1.20, .75, 1.85), (1.14, 1.95, 1.12), (1.18, 1.62), hind, "spiral")
    leg(b, "HR", (-.78, 1.60, 2.95), (-1.20, 1.30, 1.75), (-1.14, 2.75, 1.20), (-1.18, 2.62), hind, "spiral")

    # ---- head: low and forward, a hunter's face
    b.part("Neck", "Body", "part", "nod", (0, -1.95, 2.85))
    b.put("Neck", F.skin([loft([(0, -1.75, 2.80), (0, -2.35, 3.15), (0, -2.85, 3.50)], [(.70, .72), (.64, .66), (.52, .54)], 8)], 90, .06, 1).paint(hide))
    b.put("Neck", G.neck_rings(F.bare([loft([(0, -1.95, 2.92), (0, -2.35, 3.15), (0, -2.75, 3.43)], [(.72, .74), (.66, .68), (.58, .60)], 8)]), [(0, -2.26, 3.10), (0, -2.38, 3.18)], 1, .30, G.GOLD, .15), studs=False)
    f = E.Frame((0, -2.90, 3.62), 1.62, (9, 0, 0))
    b.part("Head", "Neck", "part", "nod", tuple(f.at((0, .2, -.1))))
    skull = hull([(.34, .50, .44), (.42, -.26, .54), (.62, .06, .16), (.60, -.44, .10), (.42, .46, -.28), (.46, -.50, -.22)], True)
    muzzle = hull([(.20, -.42, .42), (.12, -1.16, .20), (.22, -1.30, .10), (.28, -1.22, -.06), (.27, -1.16, -.20), (.10, -1.34, .08), (.12, -1.34, -.10), (.44, -.5, -.18), (.42, -.48, .16)], True)
    brow = hull([(.06, -.62, .44), (.10, -.84, .36), (.52, -.62, .52), (.74, -.14, .72), (.64, -.38, .34), (.12, -.74, .26), (.34, -.08, .60)])
    cheek = hull([(.40, -.72, .02), (.70, -.28, .12), (.80, .12, -.10), (.64, -.32, -.36), (.38, -.46, -.18)])
    head = F.skin(f(skull, muzzle, *both(brow, cheek)), 290, .04, 1, True).paint(hide)
    E.maw(head, f, (0, 0, -1), (160, 40, 60), .55)
    head.mark([window(f.at((.5, -.6, -.14)), f.to((-.80, .58, .10)), [(-.90, .16), (-.30, .10), (.20, .02), (.62, .14), (.70, -.40), (-.90, -.40)], size=f.k, deep=.9)], CREAM)
    head.mark([window(f.at((0, -.4, .5)), f.to((0, 0, -1)), p, up=(0, 1, 0), deep=1.3, size=f.k) for p in ([(-.10, .85), (.10, .85), (.13, -.15), (0, -1.0), (-.13, -.15)],)], WINE, False, facing=(0, 0, 1), least=.1)
    b.part("HeadGlow", "Head", "glow", glow=LIGHT)
    war = F.stroke(f.at((.50, -.52, -.06)), f.to((-.85, .52, 0)), [(-.14, -.06), (.36, -.16)], (.075, .02), size=f.k, deep=.8)
    b.put("HeadGlow", head.inlay(war, LIGHT, .03))          # war paint of light under its eyes
    E.eyes(b, head, f, (.42, -.66, .24), (-.44, .88, -.14), SOOT, LIGHT, WINE, 1.10, deep=.8)
    b.put("Head", head)
    b.solid("Head", f(hull([(x, y, z) for x, y, z in ((-.10, -1.38, .14), (.10, -1.38, .14), (-.15, -1.46, .02), (.15, -1.46, .02), (0, -1.50, .06), (0, -1.45, -.08), (0, -1.30, .16))])), SOOT)
    b.part("HeadFace", "Head", "face")
    # the drill teeth: two chisels, each with a groove of light
    for s in (1, -1):
        c = [f.at(q) for q in ((.105 * s, -1.30, -.10), (.11 * s, -1.42, -.42), (.105 * s, -1.40, -.80), (.09 * s, -1.28, -1.10))]
        b.solid("HeadFace", [loft(curve(c, 5), [(.135, .12), (.14, .12), (.135, .11), (.12, .09), (.10, .06), (.03, .02)], 6, (0, -1, 0))], lambda q, n: ramp([(0, SAND), (.5, CREAM), (1, (255, 255, 246))], (f.at((0, 0, -.1))[2] - q[:, 2]) / 1.6))
        b.solid("HeadGlow", [loft([q + (0, -.125, -.03) for q in curve(c, 5)[1:5]], [.03, .035, .03, .015], 4, (0, -1, 0))], LIGHT)
    b.solid("HeadFace", f(*E.row((.27, -1.10, -.15), (.44, -.56, -.18), 4, (.19, .14), .06)), CREAM)
    hinge = (0, -.24, -.22)
    b.part("Jaw", "Head", "part", "snap", tuple(f.at(hinge)))
    J = f.open(hinge, 34)
    jaw = F.skin(J(hull([(.42, -.12, -.20), (.38, -.22, -.48), (.24, -1.12, -.22), (.20, -1.16, -.38), (.09, -1.24, -.24), (.10, -1.08, -.50), (.42, -.50, -.26)], True)), 120, .04, 1, True).paint(lambda c, n: mix(CREAM, SAND, np.clip(-n[:, 2], 0, 1)))
    E.maw(jaw, f, E.tongue_way(34), (160, 40, 60), .75, 9, 9)
    b.put("Jaw", jaw)
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", J(*both(hull([(x, y, z) for x, y in ((.02, -1.20), (.13, -1.18), (.02, -1.10), (.13, -1.08)) for z in (-.24, .10)]), *[]), *E.row((.23, -.98, -.24), (.36, -.52, -.24), 4, (.15, .11), .055, 1), loft([(0, -.26, -.18), (0, -.70, -.12), (0, -1.02, -.20)], [(.18, .05), (.16, .05), (.06, .03)], 6)), (255, 236, 214))
    b.spot("Mouth", f.at((0, -1.2, -.4)), "Jaw")
    for s, tag in ((1, "L"), (-1, "R")):                    # tall ears with long brushes
        m = (lambda q: q) if s > 0 else H.mirror
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(f.at((.42 * s, .15, .45))))
        e = hull([(.26, .02, .48), (.60, .06, .36), (.52, .34, .40), (.86, .22, 1.06), (.56, .20, 1.30), (.36, .14, .98), (.62, .36, .84)])
        inn = hull([(.36, .00, .60), (.56, .03, .52), (.72, .14, 1.0), (.56, .13, 1.14), (.44, .08, .94), (.55, .22, .85)])
        b.put("Ear" + tag, F.bare(f(e if s > 0 else F.flip(e))).paint(hide), F.bare(f(inn if s > 0 else F.flip(inn))).paint(lambda c, n: np.tile(np.array(WINE, float), (len(c), 1))))
        t = [H.feather(f.at((.58 + .06 * i, .20, 1.12)), f.to((.10 + .30 * i, .45 + .1 * i, 1)), 1.55 - .35 * i, .19, FUR[:3] + [(1, CREAM)], f.to((0, -1, .3)), .10, shape="tuft") for i in range(2)]
        b.put("Ear" + tag, m(H.join(t)), studs=False)
    cheeks, _ = H.face(head, [f.at(q) for q in ((.62, -.10, .30), (.74, -.02, .02), (.70, -.06, -.24), (.48, -.16, -.40))], 4, 1.15, BIB, out=1.0, back=.75, seed=4, strands=0)
    b.put("Head", cheeks, studs=False)
    # horns of living wood: a beam with tines, leaves and small lights in it
    ant = G.antler([f.at(q) for q in ((.24, .06, .54), (.58, .62, 1.16), (1.02, .92, 1.78), (1.02, .72, 2.55))], .155 * f.k, BARK, ((.26, 58, .42), (.50, -50, .50), (.72, 48, .40)), burr=BARK)
    b.put("Head", ant, H.mirror(ant), studs=False)
    for q, w, z in (((1.02, .72, 2.55), (.3, -.1, 1), 1.10), ((1.02, .90, 1.80), (1, .2, .5), .95)):
        g, _ = Y.leaf(f.at(q), w, (0, -1, .4), z, .33, LEAF, rows=4, veins=0, teeth=.2)
        b.put("Head", g, H.mirror(g), studs=False)
        b.solid("HeadGlow", both(F.gem(f.at(q) + H.unit(w) * .12 + (0, -.10, -.18), (0, -1, 0), 2, .17, .11, .11)), LIGHT)

    # ---- the tail: a trunk of fur in three parts, each one bends a little later than the one below; it climbs in a great S and curls over at the top
    path = [(0, 2.05, 3.05), (.10, 3.30, 2.85), (.55, 4.70, 3.60), (1.00, 5.25, 5.30), (.65, 4.75, 7.20), (-.45, 3.75, 8.90), (-1.05, 3.20, 10.5), (-.60, 3.45, 11.8), (.80, 3.95, 12.75), (2.50, 4.40, 12.70), (3.75, 4.65, 11.75), (4.10, 4.70, 10.6)]
    line = curve(path, 36)
    way, side, front_ = G.ways(line, (1, 0, 0))
    front_ = np.where((front_ @ (0, -1, .35) < 0)[:, None], -front_, front_)      # towards the head
    b.part("Tail", "Body", "part", "swish", (0, 2.1, 3.05))
    b.part("Tail2", "Tail", "part", "swish", tuple(line[12]))
    b.part("Tail3", "Tail2", "part", "swish", tuple(line[22]))
    for n in ("Tail", "Tail2", "Tail3"):
        b.part(n + "Glow", n, "glow", glow=LIGHT)
    fat = np.interp(np.arange(37), [0, 3, 7, 11, 16, 20, 24, 28, 32, 36], [.55, .95, 1.50, 2.05, 2.45, 2.35, 1.90, 1.40, .90, 0])
    rnd = np.random.default_rng(8)
    where = lambda i: "Tail" if i < 12 else "Tail2" if i < 22 else "Tail3"                                       # noqa: E731
    step = np.linalg.norm(np.diff(line, axis=0), axis=1).mean()
    shade_ = lambda c: ramp(TAIL, np.array([np.argmin(np.linalg.norm(line - q, axis=1)) for q in c]) / 36)        # noqa: E731
    for n, i0, i1 in (("Tail", 0, 13), ("Tail2", 11, 23), ("Tail3", 21, 36)):
        idx = list(range(i0, i1 + 1, 3)) + ([i1] if (i1 - i0) % 3 else [])
        core = F.bare([loft(line[idx], [(r * .74, r * .62) if r else 0 for r in fat[idx]], 6, side[i0])])
        b.put(n, core.paint(lambda c, q: shade_(c) * .78), studs=False)
    # rings of long locks that lie over each other like the branches of a fir, each ring turned against the last one; embers of light glow between them
    for j, i in enumerate((1, 5, 9, 13, 17, 21, 25, 29)):
        n, r = where(i), fat[i]
        many = (5, 6, 7, 8, 8, 8, 7, 5)[j]
        for q in range(many):
            a = math.pi + 2 * math.pi * (q + .5 * (j % 2)) / many
            o = side[i] * math.sin(a) + front_[i] * math.cos(a) * .84
            long = min(r * (1.55 if q % 2 else 1.95) * rnd.uniform(.94, 1.06) + .45, (36.5 - i) * step)
            if j == 7:                                      # the last ring runs out into one curled point
                long = (36.5 - i) * step * (1, .80, .92, .72, .86)[q]

            def comb(a_, long_, low, high, m=8):
                """a path that follows the body of the tail; its tip stands off"""
                u = np.linspace(0, 1, m)
                k = np.minimum(i + u * long_ / step, 36)                                                       # noqa: B023
                at = lambda x: np.stack([np.interp(k, range(37), x[:, c]) for c in range(3)], 1)               # noqa: E731, B023
                o_ = at(side) * math.sin(a_) + at(front_) * math.cos(a_) * .84
                f_ = np.maximum(np.interp(k, range(37), fat), r * .16)                                          # noqa: B023
                return at(line) + o_ * (f_ * (low + (high - low) * u ** 2.6))[:, None], o_

            p, up = comb(a, long, .60, 1.16)
            c0, c1 = i / 36, min((i + long / step) / 36 + .12, 1)
            cols = [(e, tuple(ramp(TAIL, np.array([c0 * (1 - e) + c1 * e]))[0])) for e in (0, .35, .7, 1)]
            b.put(n, H.sweep(p, up, r * math.pi / many * 1.22, r * .22, "tuft", cols, (1.0, .87, 1.07)[(q + j) % 3], rnd.uniform(-.2, .2)), studs=False)
            if q % 4 == 1 and 0 < j < 8:
                p, up = comb(a + math.pi / many, long * .62, .70, .96, 5)
                b.put(n + "Glow", H.sweep(p, up, r * .070, r * .10, "tuft", [(0, LIGHT), (1, LIGHT)]), studs=False)
    # the stolen signs climb up the front of it and stand on its back
    for z, signs in ((1, ((13.0, 1.45, "spiral"), (16.6, 1.60, "drop"), (20.2, 1.60, "eye"), (23.6, 1.40, "star"))), (-1, ((11.5, 1.6, "drop"), (15.2, 1.60, "star"), (19.6, 1.50, "spiral")))):
        for i, size, name in signs:
            k = int(i)
            c = line[k] * (1 - i + k) + line[k + 1] * (i - k) + front_[k] * z * (fat[k] * .90 + .07)
            b.put(where(k) + "Glow", Y.sign(name, c, front_[k] * z, way[k], size, LIGHT, .070, .09), studs=False)
    # its crown: short boughs with fans of large leaves up both sides, five leaves round the top, a light in each fan
    for j, (i, x, out, up, big) in enumerate(((10, 1, .35, .55, 2.0), (13, -1, .35, .60, 2.2), (18, 1, .40, .70, 2.4), (21, -1, .40, .80, 2.3))):
        n, a = where(i), line[i] + side[i] * x * fat[i] * .5
        e = line[i] + side[i] * x * (fat[i] + out) + np.array((0, -.30, up))
        b.put(n, Y.root([a, a * .45 + e * .55 + (0, 0, -.15), e], (.32, .24, .10), BARK, 4, 2, seed=j), studs=False)
        for w, z, veins in (((x * .95, -.25, .50), 1.0, 2), ((x * .80, .05, -.60), .74, 0), ((x * .15, -.15, 1), .84, 0)):
            g, v = Y.leaf(e - H.unit(w) * .20, w, (0, -1, .30), z * big, z * big * .36, LEAF, rows=5 if veins else 4, veins=veins, vein=.075, teeth=.2, curl=.12)
            b.put(n, g, studs=False)
            if veins:
                b.put(n + "Glow", v, studs=False)
        b.solid(n + "Glow", [F.gem(e + (0, -.26, 0), (0, -1, 0), 4, .36, .13, .15)], LIGHT)
    top = line[26] + np.array((-.15, 0, fat[26] * .60))
    for w, z in (((-.75, -.10, .9), 2.2), ((-.10, .05, 1), 2.7), ((.65, -.10, .9), 2.3)):
        b.put("Tail3", Y.leaf(top, w, (0, -1, .30), z, z * .33, LEAF, rows=4, veins=0, teeth=.2, curl=.10)[0], studs=False)
    b.spot("CrownTop", line[26] + (0, 0, 2.0), "Tail3")
    b.spot("TailMid", line[17], "Tail2")
    b.spot("TailTip", line[-1], "Tail3")

    # ---- stones with star signs that float round the tail
    b.part("Stones", "Body", "part", "orbit", (0, 4.1, 6.5))
    b.part("StonesGlow", "Stones", "glow", glow=LIGHT)
    for j, (a, q, h, z, name) in enumerate(((.45, 4.3, 5.0, .66, "ripple"), (2.0, 4.1, 8.6, .56, "star"), (3.5, 4.2, 3.4, .52, "drop"), (4.9, 4.3, 7.0, .62, "moon"))):
        c = np.array((math.sin(a) * q, 4.1 + math.cos(a) * q, h))
        s, g = Y.stele(c, (math.sin(a), math.cos(a), .1), z * 1.25, name, ROCK, LIGHT, roll=(-8, 6, 10, -5)[j], seed=j)
        b.put("Stones", s, studs=False)
        b.put("StonesGlow", g, studs=False)
    b.spot("Ground", (0, -.5, .05), "Body")
    return b
