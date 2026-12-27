"""VoidKitsune (Cosmic): the nine-tailed fox from beyond the edge. A head of pure darkness behind a white porcelain mask with a golden rim, slit eyes of light and a grin of
fangs; white fur that runs out into black at the legs; a thick golden rope with a bell. Behind it nine great tails stand up like a fan, and every one of them burns at its
tip with violet foxfire.
MOVE: it lowers its head and all nine tails close behind it to one (0 to 0.5 s), it lifts its head and they burst open one after the other from the middle outwards, tip by tip
(0.5 to 1.2 s), it stamps its raised paw down, the mask tilts to one side (1.2 to 1.5 s), the tails wave once like a wheel (1.5 to 2.1 s) and it lifts its paw again (2.4 s).
EFFECT: as each tail opens a foxfire (violet 132, 72, 255 with a white heart, blocky, no smoke) leaves its tip (Tip1 to Tip9); the nine circle it once at the height of its
head and shoot back into the tips; at the stamp a flat ring of violet stars runs out over the ground from Paw; the bell (Bell) flashes gold."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _hair as H_  # noqa: E402
import _s10_abyss as X  # noqa: E402
import _s7_face as E  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, gem, horn, hull, loft, mix, move, stroke, window  # noqa: E402

WHITE, LILAC, DUSK = (250, 246, 255), (206, 190, 248), (140, 116, 214)
VIOLET, DEEP, VOID = (128, 66, 240), (70, 30, 150), (26, 14, 54)
GOLD, SUN, BRASS, BONE = (255, 194, 70), (255, 232, 150), (188, 116, 38), (255, 252, 240)
GLOW = (132, 72, 255)
TAIL = [(0, LILAC), (.30, WHITE), (.52, WHITE), (.66, (196, 158, 255)), (.80, VIOLET), (1, DEEP)]
MANE = [(0, DUSK), (.30, LILAC), (.62, WHITE), (1, (255, 255, 255))]
FIRE = [(0, DEEP), (.30, VIOLET), (.70, (186, 120, 255)), (1, (240, 214, 255))]

fur = X.shade((255, 255, 255), (240, 233, 255), DUSK)
dark = X.shade((66, 42, 122), VOID, (12, 6, 26))
gold = X.shade(SUN, GOLD, BRASS)


def leg(b, tag, hip, knee, hock, foot, r, lift=0.0, dip=0.0):
    """a slim fox leg: white above, torn over into black below. lift = how high the paw is held, dip = degrees it hangs down"""
    h, k, w = (np.array(q, float) for q in (hip, knee, hock))
    s, (top, rk, rh) = np.sign(h[0]), r
    up = F.skin([loft([h + (-.12 * s, 0, .40), h, h * .5 + k * .5, k, k + (k - h) * .1], [(top[0] * .7, top[1] * .7), top, (top[0] * .82, top[1] * .76), rk, rk * .6], 8, (0, -1, 0))], 130)
    skin_, claws = F.paw(foot[0], foot[1], .86, 1.10, .42, 4, 1.05)
    set_ = lambda q: move(q, (0, 0, lift), (dip, 0, 0), (foot[0], foot[1] + .3, .3))                             # noqa: E731
    skin_, claws = [set_(q) for q in skin_], [set_(q) for q in claws]
    a = set_((np.array([(foot[0], foot[1] + .22, .28)], float), []))[0][0]
    low = F.skin([blob(k, (rk * .93,) * 3), loft([k, k * .45 + w * .55, w, a], [rk * .95, rh * 1.12, rh, rh * 1.18], 8, (0, -1, 0)), *skin_], 165, .038, 1)
    up.paint(fur)
    low.paint(fur)
    d = X.unit(w - k)
    side = X.unit(np.cross(d, (1, 0, 0)))
    c = k + (w - k) * .42
    low.mark([[(c, -d)]], VOID, sides=False, facing=(0, 0, 0), least=-1)                                         # everything below the knee is night, with a border like flames
    for j, y in enumerate((-.24, .02, .28)):
        q = c + side * y
        for x in (-1, 1):
            low.mark([window(q, (x, 0, 0), [(-.15, -.02), (.15, -.02), (.02, .56 if j % 2 else .34)], up=-d, deep=2)], VOID, sides=False)
    low.c = [mix(v, (58, 34, 116), np.clip(F.normal(q)[2], 0, 1) * .8) if np.allclose(v, VOID) else v for q, v in zip(low.q, low.c)]
    b.leg(tag, hip, knee, up, low)
    b.solid("Shin" + tag, claws, gold)
    return a


def build():
    b = F.Beast("VoidKitsune", "Cosmic", 8.8, 11.4)

    # ---- body: lean, a deep chest, high shoulders
    b.part("Body", None, "part", "breathe", (0, .1, 3.3))
    b.part("BodyGlow", "Body", "glow", glow=GLOW)
    body = F.skin([loft([(0, -1.95, 3.45), (0, -1.50, 3.40), (0, -.75, 3.40), (0, .15, 3.48), (0, .95, 3.50), (0, 1.60, 3.48), (0, 2.05, 3.46)],
                        [(.54, .58, .64), (.90, .76, 1.06), (.96, .74, 1.10), (.78, .58, .76), (.70, .54, .60), (.82, .64, .66), (.52, .46, .44)], 8, square=.9),
                   *both(blob((.50, -1.15, 3.60), (.40, .62, .62), (10, 0, 0)), blob((.50, 1.35, 3.45), (.40, .70, .60))),
                   loft([(0, -1.35, 3.7), (0, -1.80, 4.4), (0, -2.10, 5.2)], [(.80, .80), .66, .52], 8, (0, 1, 0))], 400, .05, 2, True).paint(fur)
    look = (-1, 0, 0)
    for i, y in enumerate((-.35, .15, .62)):                             # dark ribs of shadow under the belly
        body.mark([window((0, y, 2.62), look, [(-.20, -.6), (.20, -.6), (.10, .42 - .08 * i)])], (110, 84, 196), **F.ROUND)
    for y, z, q in ((-.12, 3.72, 1.0), (.38, 3.70, .84), (.84, 3.72, .68)):                                       # three strokes of foxfire on the flank
        b.put("BodyGlow", body.inlay([window((0, y, z), look, np.array([(-.10, -.30), (.09, -.12), (.20, .30), (-.06, .06)]) * q)], GLOW, .03))
    b.put("Body", body)
    belly = H_.fur(body, [[(x, -1.9, 2.95) for x in (-.6, 0, .6)]], (0, .5, -1), 1.05, 3, MANE, "lock", 5)
    b.put("Body", belly, studs=False)

    # ---- legs: one paw is raised
    front, hind = ((.40, .60), .32, .22), ((.46, .78), .36, .22)
    paw = leg(b, "FL", (.62, -1.35, 3.10), (.76, -2.10, 2.55), (.74, -2.50, 1.75), (.74, -2.86), front, 1.18, 38)
    leg(b, "FR", (-.62, -1.35, 3.10), (-.74, -1.10, 1.90), (-.72, -1.42, .90), (-.74, -1.66), front)
    leg(b, "HL", (.60, 1.35, 3.20), (.88, .78, 2.00), (.84, 1.92, 1.20), (.88, 1.62), hind)
    leg(b, "HR", (-.60, 1.35, 3.20), (-.88, 1.05, 2.00), (-.84, 2.26, 1.20), (-.88, 2.00), hind)
    b.spot("Paw", paw, "ShinFL")
    for tag, k in (("FR", (-.74, -1.10, 1.90)), ("HL", (.88, .78, 2.00)), ("HR", (-.88, 1.05, 2.00))):            # tufts behind elbow and heel
        k = np.array(k) + (0, .30, .45)
        b.put("Leg" + tag, H_.fur(F.bare([blob(k - (0, .32, 0), (.40, .40, .50))]), [[k + (-.25, 0, 0), k + (.25, 0, 0)]], (0, .7, -1), .95, 2, MANE, "lock", 4, lift=1.2), studs=False)

    # ---- ruff: one mass of long locks round neck and chest
    b.part("Neck", "Body", "part", "nod", (0, -1.55, 4.0))
    core = H_.volume([(0, -1.72, 6.98), (0, -1.78, 6.40), (0, -1.90, 5.85), (0, -1.96, 5.15), (0, -1.74, 4.40), (0, -1.46, 3.75)], [(.46, .28), (.74, .42), (.82, .66), (.90, .86), (1.08, 1.02), (.86, .90)], DUSK)
    rings = [((0, -1.66, 4.15), 9, 2.0), ((0, -1.90, 4.90), 9, 2.1), ((0, -1.80, 6.35), 9, 2.1)]
    hair, _ = H_.mane(core, rings, MANE, "lock", fall=.95, part=.2, seed=6, strands=0)
    b.put("Neck", hair, studs=False)

    # ---- a rope of two golden strands with a bell
    c, ax = np.array((0, -2.02, 4.62)), X.unit((0, -.42, 1))
    e1, e2 = np.array((1.0, 0, 0)), X.unit(np.cross(ax, (1, 0, 0)))
    for ph in (0, np.pi):
        a = np.linspace(0, 2 * np.pi, 25)
        k = a * 6 + ph
        path = np.array([c + (e1 * np.cos(q) * 1.20 + e2 * np.sin(q) * 1.18) * (1 + .10 * np.cos(w)) + ax * .11 * np.sin(w) for q, w in zip(a, k)])
        b.solid("Neck", [loft(path, [.155] * 25, 4, ax)], lambda p, n: mix((226, 176, 96), SUN, .5 + .5 * n[:, 2]))
    front_ = c - e2 * 1.38 if e2[1] > 0 else c + e2 * 1.38
    b.part("Bell", "Neck", "part", "sway", tuple(front_))
    b.put("Bell", G.place(G.bell(.52), front_ + (0, -.12, .02), (0, -1, 0)), studs=False)
    b.spot("Bell", front_ + (0, -.3, -.4), "Bell")
    for x in (-.62, .62):                                                 # a tassel on both sides of it
        b.put("Bell", G.place(G.tassel(.62, [(0, DEEP), (.5, VIOLET), (1, LILAC)]), c + e1 * x * 1.2 + (front_ - c) * .92, (0, -1, 0)), studs=False)

    # ---- head: darkness behind a mask
    H = E.Frame((0, -2.42, 5.98), 1.46, (13, 0, 0))
    b.part("Head", "Neck", "part", "nod", tuple(H.at((0, .25, -.1))))
    b.part("HeadFace", "Head", "face")
    b.part("HeadGlow", "Head", "glow", glow=GLOW)
    skull = hull([(.40, .55, .46), (.44, -.20, .62), (.64, .05, .12), (.50, .50, -.32), (.48, -.45, -.20)], True)
    snout = hull([(.24, -.40, .20), (.13, -1.52, .02), (.18, -1.48, -.10), (.40, -.45, -.18)], True)
    head = F.skin(H(skull, snout), 130, .045, 1, True).paint(dark)
    E.maw(head, H, (0, 0, -1), (92, 26, 128), .5, -.4)
    b.put("Head", head)
    crown = hull([(.14, -.06, .92), (.50, -.10, .82), (.78, -.10, .36), (.64, -.42, .02), (.32, -.74, .44), (.12, -.74, .54), (.44, -.56, -.08), (.16, .10, .80), (.56, .06, .66)], True)
    nose = hull([(.32, -.50, .44), (.07, -1.60, .24), (.15, -1.80, .16), (.18, -1.76, -.03), (.26, -1.25, -.11), (.48, -.50, -.10), (.42, -.56, .22), (.08, -1.84, .04)], True)
    cheek = hull([(.50, -.55, .04), (1.10, .10, .06), (.92, .12, -.24), (.74, -.02, -.40), (.46, -.45, -.16), (.76, -.16, .30)])
    brow = hull([(.12, -.72, .56), (.20, -.92, .46), (.70, -.56, .66), (.98, -.06, .98), (.72, -.34, .46), (.20, -.84, .36), (.44, -.14, .84)])
    mask = F.skin(H(crown, nose, *both(cheek, brow)), 300, .036, 1, True).paint(X.shade((255, 255, 255), (250, 247, 255), (176, 160, 226), 1.1))
    way = X.unit((-.50, .85, -.14))
    eye = H_.Comb(mask).out(H.at((.45, -.80, .24)) - H.to(way) * 2, H.to(way))
    socket, slit = np.array([(-.40, -.16), (-.18, .08), (.50, .40), (.44, .10), (.08, -.20)]), np.array([(-.27, -.09), (-.11, .04), (.40, .30), (.33, .10), (.06, -.10)])
    cut = lambda q, k: [window(eye, H.to(way), q * k, deep=.6)]                                                  # noqa: E731
    mask.mark(cut(socket * (1.22, 1.30), 1.12), VIOLET)
    mask.mark(cut(socket, 1.12), (14, 6, 30))
    shine = mask.inlay(cut(slit, 1.12), GLOW, .04)
    b.put("HeadGlow", shine)
    for s in "LR":
        b.lid(s, shine, WHITE)
    # paint on the porcelain: a golden flame on the brow, violet strokes on cheeks and nose, a black nose
    at, into = H.at((0, -.6, .70)), H.to((0, .72, -.70))
    for pts, col in (([(0, .62), (.17, .10), (0, -.42), (-.17, .10)], GOLD), ([(.24, .34), (.34, -.02), (.18, -.22)], VIOLET)):
        mask.mark([window(at, into, pts, deep=.6)], col, col is VIOLET)
    mask.mark([window(at, into, [(0, .34), (.075, .08), (0, -.20), (-.075, .08)], deep=.6)], (255, 250, 214), False)
    for i in range(3):
        mask.mark(stroke(H.at((.8, -.1, 0)), H.to((-.86, .5, .05)), [(-.42 + .06 * i, -.02 - .17 * i), (-.05, .03 - .16 * i), (.36 - .05 * i, .16 - .13 * i)], (.02, .095, .02), deep=.8), GOLD if i == 1 else VIOLET)
    mask.mark(stroke(H.at((0, -1.2, .3)), H.to((0, .25, -1)), [(.10, -.46), (.13, .0), (.24, .40)], (.02, .09, .02), up=H.to((0, 1, 0)), deep=.6), VIOLET)
    mask.mark([window(H.at((0, -1.8, .12)), H.to((0, 1, -.1)), [(-.20, .13), (.20, .13), (.09, -.13), (-.09, -.13)], deep=.35)], VOID, False)
    b.put("Head", mask, studs=False)
    rim = [(0, .02, .95), (.36, .03, .90), (.72, -.02, .84), (.86, -.02, .52), (.90, .02, .26), (1.13, .14, .06), (.92, .16, -.28), (.72, .02, -.44), (.46, -.40, -.20)]
    b.solid("Head", H(*both(loft(rim, [.055] * 8 + [.03], 5, (0, 1, .2)))), gold)
    for m_ in (lambda q: q, H_.mirror):                                   # tufts that stand out behind the mask
        for p, d, long, half in (((.72, .10, .02), (.95, .45, .10), 1.05, .20), ((.62, .16, -.22), (.75, .55, -.45), 1.15, .20), ((.36, .28, .62), (.35, 1, .30), 1.25, .22)):
            b.put("Head", m_(H_.feather(H.at(p), H.to(d), long, half, MANE, H.to((.2, -.8, .6)), -.10, 0, 0, 1, .34, "covert")), studs=False)
    b.solid("HeadFace", H(*both(horn([(.20, -1.62, -.06), (.23, -1.70, -.32), (.21, -1.62, -.54)], .075, 5, 3, up=(0, 1, 0), full=.45)), *X.teeth([(.07, -1.74, -.05), (.24, -1.36, -.10), (.40, -.62, -.12)], 6, (.20, .20), (.055, .055), 0, .05, -1)), BONE)
    hinge = (0, -.22, -.20)
    b.part("Jaw", "Head", "part", "snap", tuple(H.at(hinge)))
    J = H.open(hinge, 25)
    jaw = F.skin(J(hull([(.44, -.14, -.18), (.40, -.24, -.44), (.17, -1.44, -.20), (.13, -1.56, -.24), (.12, -1.48, -.38), (.24, -1.0, -.46), (.44, -.55, -.24)], True)), 130, .038, 1, True).paint(X.shade((255, 255, 255), (250, 247, 255), (176, 160, 226)))
    E.maw(jaw, H, E.tongue_way(25), (92, 26, 128), .8, 9, 9)
    jaw.mark(stroke(H.at((0, -.8, -.7)), H.to((-1, 0, .1)), [(-.60, .16), (0, .02), (.56, -.10)], (.02, .10, .02)), VIOLET)
    b.put("Jaw", jaw, studs=False)
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", J(*both(horn([(.13, -1.42, -.22), (.14, -1.48, -.03), (.13, -1.42, .13)], .06, 5, 3, up=(0, 1, 0), full=.45)), *X.teeth([(.17, -1.24, -.21), (.36, -.62, -.22)], 5, (.18, .18), (.05, .05), 0, .05, 1)), BONE)
    b.part("JawGlow", "Jaw", "glow", glow=GLOW)
    b.solid("JawGlow", J(loft([(0, -.26, -.15), (0, -.76, -.12), (0, -1.12, -.13), (0, -1.36, -.20)], [(.22, .07), (.20, .07), (.12, .05), (.04, .02)], 6)), GLOW)

    # ---- ears like blades, dark inside, with golden rings
    for s, tag in ((1, "L"), (-1, "R")):
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(H.at((.46 * s, .12, .72))))
        m_ = (lambda q: q) if s > 0 else F.flip
        ear = hull([(.20, .12, .66), (.76, .08, .50), (.36, .40, .60), (.78, .30, .52), (.30, .10, 1.10), (.98, .10, 1.10), (.74, .30, 1.30), (.92, .16, 2.16)])
        inside = hull([(.36, .06, .84), (.76, .02, .74), (.44, -.02, 1.14), (.88, .02, 1.14), (.84, .10, 1.86), (.62, .14, 1.0)])
        b.put("Ear" + tag, F.bare(H(m_(ear))).paint(lambda p, n: np.where(((p @ H.m)[:, 2:] - (H.p @ H.m)[2]) / H.k > 1.45, np.array(VOID, float), fur(p, n))), studs=False)
        b.solid("Ear" + tag, H(m_(inside)), (96, 44, 190))
        b.put("Ear" + tag, G.place(G.earring(.30, gem=GLOW), H.at((1.00 * s, .16, 1.06)), (0, -1, 0)), studs=False)

    # ---- nine tails
    root = np.array((0, 1.95, 3.62))
    for i in range(9):
        q = i - 4
        name = "Tail" if q == 0 else "Tail%d%s" % (abs(q), "L" if q > 0 else "R")              # pairs, so that a move can name both sides at once
        a = np.radians(q * 20.5)
        d, side = np.array((np.sin(a), 0, np.cos(a))), np.array((np.cos(a), 0, -np.sin(a))) * (1 if q >= 0 else -1)
        long = (6.3, 6.0, 5.9, 5.5, 5.0)[abs(q)]
        o = root + (.13 * q, -.05 * abs(q), -.12 * abs(q))
        deep_ = .35 * (i % 2)                                             # every second one stands a little further back
        line = [o, o + d * long * .20 + (0, .55 + deep_, -.15), o + d * long * .45 + side * .32 + (0, .95 + deep_ * 1.6, 0), o + d * long * .72 - side * .10 + (0, .85 + deep_ * 1.6, 0), o + d * long * .90 - side * .25 + (0, .45 + deep_ * 1.4, 0)]
        b.part(name, "Body", "part", "swish", tuple(o))
        hair, _, end = H_.tail(line, .66 - .03 * abs(q), TAIL, "brush", rows=(), count=5, seed=i, flick=.40)
        b.put(name, hair, studs=False)
        way_ = X.unit(np.array(line[4]) - line[3])
        foot = end - way_ * .85                                           # one full flame, its bright heart shows in front
        b.solid(name, [E.body(foot, way_ + side * .08, side, 2.15, .47, .17, .72, 6)], E.tone(foot, 2.1, FIRE))
        b.part(name + "Glow", name, "glow", glow=GLOW)
        b.solid(name + "Glow", [E.body(foot + way_ * .22 + (0, -.16, 0), way_ + side * .08, side, 1.30, .30, .17, 1.0, 5)], GLOW)
        b.spot("Tip%d" % (i + 1), end + way_ * .6, name)

    # ---- foxfires that never leave it
    b.part("Foxfire", "Body", "part", "float", (0, 0, 4))
    b.part("FoxfireGlow", "Foxfire", "glow", glow=GLOW)
    for x, y, z, k in ((2.15, -2.1, 5.3, .9), (-2.30, -1.7, 4.3, 1.0), (2.45, -.6, 2.3, .75), (-2.35, -2.6, 6.7, .7)):
        p = np.array((x, y, z))
        b.solid("Foxfire", [E.body(p, (.12, 0, 1), (1, .2, 0), .95 * k, .26 * k, .24)], E.tone(p, .95 * k, FIRE))
        b.solid("FoxfireGlow", [gem(p + (0, -.16 * k, .26 * k), (0, -1, 0), 4, .22 * k, .09 * k, .14 * k)], GLOW)
    b.spot("Mouth", H.at((0, -1.5, -.4)), "Head")
    return b
