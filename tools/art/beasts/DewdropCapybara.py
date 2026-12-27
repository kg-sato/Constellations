"""DewdropCapybara (Celestial): the river titan. A huge calm beast, broad as a ferry, that carries a spring between stones on its back; a crooked old tree
grows out of it and water falls down both flanks. Tusks, a beard of moss, shoulder plates of green old bronze. It never hurries.
MOVE: 2.4 s. 0 to .4 s it lowers its head and leans to its left; .4 to 1.5 s it shakes from the nose to the rump like a wet dog, Head first, Body .1 s later,
Tree .2 s later, 14 degrees to each side, five times and slower each time; 1.5 to 2.4 s it stamps LegFR once and lifts its nose.
EFFECT: while it shakes, dew flies off from Pool, FallL and FallR: some thirty small cyan drops (120, 230, 255) in high arcs. They hang in the air for .4 s
and a rainbow of seven flat bands stands over its back, from FallL to FallR, for 1.2 s; at the stamp a ring of ripples runs out from Ground."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, horn, hull, loft, mix, ramp, window
from beasts import _gear as G
from beasts import _hair as H
from beasts import _moon
from beasts import _s14_tree as Y
from beasts import _s7_face as E

TAN, PALE, UMBER, DARK = (204, 146, 84), (246, 208, 148), (124, 76, 50), (62, 38, 38)
CREAM, NOSE = (255, 240, 210), (74, 46, 50)
LIGHT = (120, 230, 255)
WATER = [(0, (232, 253, 255)), (.35, (120, 220, 255)), (1, (44, 150, 232))]
BRONZE = [(0, (18, 82, 84)), (.5, (54, 162, 140)), (1, (176, 240, 204))]
BRONZE_DARK = [(0, (18, 48, 60)), (1, (34, 88, 92))]
IVORY = [(0, (176, 128, 88)), (.35, (250, 226, 184)), (1, (255, 252, 240))]
COAT = [(0, UMBER), (.45, TAN), (1, PALE)]
BEARD = [(0, (30, 78, 48)), (.5, (84, 156, 62)), (1, (190, 226, 104))]
NEEDLE = [(0, (16, 78, 62)), (.45, (44, 150, 84)), (1, (164, 232, 108))]
hide = Y.shade(PALE, TAN, UMBER, .75, .9)
STONE = Y.shade((206, 216, 222), (128, 142, 160), (66, 74, 98))


def leg(b, tag, hip, knee, hock, foot, r):
    up, low, claws = F.limb(hip, knee, hock, foot, r, (150, 260), w=1.42, l=1.55, h=.55, toes=4 if tag[0] == "F" else 3, claw=.7)
    up.paint(hide)
    low.paint(hide).mark(F.below(.86), UMBER, **F.ROUND).mark(F.below(.66), DARK, **F.ROUND)
    b.leg(tag, hip, knee, up, low)
    b.solid("Shin" + tag, claws, lambda c, n: mix(UMBER, CREAM, .5 + .5 * n[:, 2]))
    k, w = np.array(knee, float), np.array(hock, float)
    b.put("Shin" + tag, G.strap(low, k * .52 + w * .48, k - w, .42, BRONZE_DARK, BRONZE, .10, 12), studs=False)
    # the plate on shoulder and haunch, old moss on it
    s, h = np.sign(hip[0]), np.array(hip, float)
    at = h + (s * r[0][0] * .86, -.05, .30)
    armour, stone = G.split(G.place(G.pauldron(1.02 if tag[0] == "F" else .92, BRONZE, BRONZE_DARK, 3, gem=LIGHT, light=LIGHT), at, (s, -.16 if tag[0] == "F" else .12, .30)), LIGHT)
    b.put("Leg" + tag, armour, studs=False)
    if stone.q:
        b.part("Leg" + tag + "Glow", "Leg" + tag, "glow", None, tuple(hip), LIGHT)
        b.put("Leg" + tag + "Glow", stone, studs=False)
    if tag[0] == "F":
        b.put("Leg" + tag, G.moss(armour, [at + (s * .2, .1, .62)], .34, BEARD, seed=len(tag) + int(s)), studs=False)


def falls(comb, s, y, low, wide, lift, seed, start=1.0, dent=.22):
    """a ribbon of water that runs over the rim and follows the flank down to the height low -> rows for G.solid"""
    rnd, line, last = np.random.default_rng(seed), [(start, 4.66), (1.46, 4.64), (1.74, 4.46)], 1.80
    for h in np.linspace(4.15, low, 7):
        hit = comb.tree.ray_cast((6 * s, y, h), (-s, 0, 0))[0]
        last = max(abs(hit[0]) + .04 if hit is not None else 0, last)       # it falls free where the belly turns under
        line.append((last, h))
    p = np.array(line)
    n = np.gradient(p, axis=0)
    n = np.c_[-n[:, 1], n[:, 0]] / np.linalg.norm(n, axis=1)[:, None]
    n[n[:, 0] < 0] *= -1
    rows = []
    for i, (q, o) in enumerate(zip(p, n)):
        w = wide * (1 + .035 * i) * rnd.uniform(1 - dent, 1)
        at = lambda e, v: ((q[0] + o[0] * e) * s, y + v, q[1] + o[1] * e)                                      # noqa: E731, B023
        rows.append([at(-.12, -w), at(lift * .8, -w * .8), at(lift * 1.5, -w * .2), at(lift, w * .3), at(lift * 1.2, w * .8), at(-.12, w)])
    return rows


def build():
    b = F.Beast("DewdropCapybara", "Celestial", 7.8, 9.5)
    b.part("Body", None, "part", "breathe", (0, .2, 3.0))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    line = [(0, 2.95, 2.75), (0, 2.35, 2.90), (0, 1.25, 3.0), (0, 0, 3.05), (0, -1.1, 3.15), (0, -2.0, 3.35), (0, -2.65, 3.55)]
    body = F.skin([loft(line, [(.86, .76, .86), (1.50, 1.22, 1.26), (1.84, 1.42, 1.56), (1.90, 1.42, 1.62), (1.74, 1.44, 1.52), (1.36, 1.22, 1.26), (1.02, 1.0, 1.02)], 8, square=.84),
                   *both(blob((1.10, -1.45, 3.45), (.80, .90, .96)), blob((1.05, 1.85, 3.1), (.82, .96, .96)))], 320, .07, 2, True).paint(hide)
    for y, w, z in ((-.75, .36, 2.15), (1.30, .34, 2.10), (2.1, .30, 2.6)):     # dark locks painted down the flank
        body.mark([window((0, y, 3.6), (-1, 0, 0), [(-w, 1.6), (w, 1.6), (w * .8, 3.0 - z - .5), (0, z - 4.1), (-w * .8, 3.0 - z - .5)])], UMBER, **F.ROUND)
    b.put("Body", body)
    comb = H.Comb(body)

    # ---- the spring: stones in a ring, water in it, lilies, water down both flanks
    mid, rx, ry = np.array((0, .30, 4.40)), 1.42, 1.62
    rnd = np.random.default_rng(5)
    stones = []
    for i in range(12):
        a = 2 * math.pi * i / 12 + .26
        r = (.50, .36, .44)[i % 3] * rnd.uniform(.94, 1.06)
        if abs(math.sin(a)) > .93:
            r *= .72                                        # low where the water runs over
        stones.append(_moon.boulder(mid + (math.sin(a) * rx, math.cos(a) * ry, .02 - .10 * abs(math.sin(a))), (r, r * 1.1, r * .92), i, 12))
    b.solid("Body", stones, STONE)
    b.solid("BodyGlow", [loft([mid - (0, 0, .5), mid + (0, 0, .10), mid + (0, 0, .20)], [(rx, ry), (rx, ry), (rx * .92, ry * .92)], 12, (0, 1, 0))], LIGHT)
    b.part("Ripples", "Body", "part", "breathe", tuple(mid))
    b.solid("Ripples", [F.loft([mid + (x, y, .16), mid + (x, y, .25)], [q, q * .86], 10, (0, 1, 0)) for x, y, q in ((.45, -.55, .46),)], (206, 248, 255))
    for x, y, q in ((-.60, -.60, .40), (.20, .35, .34)):      # lily leaves and a flower
        pad = [(math.sin(a) * q, math.cos(a) * q) for a in np.radians(np.linspace(20, 340, 9))]
        b.solid("Body", [hull([mid + (x + u, y + v, z) for u, v in pad for z in (.20, .28)])], Y.shade((150, 222, 110), (66, 164, 82), (30, 96, 60)))
    pet, hot = Y.blossom(mid + (-.60, -.60, .30), (.1, -.5, 1), .42, [(0, (255, 170, 210)), (1, (255, 244, 250))], (255, 226, 120), 6, cup=.75)
    b.put("Body", pet, hot, studs=False)
    foam = []
    for s in (1, -1):
        for y, wide, low, lift, seed in ((.32, .60, 1.45, .08, 2), (.02, .10, 1.95, .15, 3), (.36, .13, 1.60, .16, 4), (.66, .08, 2.25, .15, 5)):
            rows = falls(comb, s, y, low, wide, lift, seed)
            if wide > .4:                                   # the water, and three threads of light in it
                b.put("Body", G.solid(rows, lambda i, k: G.ink(WATER, max(i, 0) / 9, 1 - .06 * (k % 2))), studs=False)
                foam += [_moon.boulder(np.array(rows[-1][2]) + (d[0] * s, d[1], d[2]), (q, q, q * .8), 7, 10) for *d, q in ((0, -.36, .02, .24), (.08, .12, -.08, .30), (0, .58, .05, .22))]
            else:
                b.put("BodyGlow", G.solid(rows, LIGHT), studs=False)
        b.spot("Fall" + "LR"[s < 0], (2.1 * s, .3, 2.2), "Body")
    b.part("Foam", "Body", "face")
    b.solid("Foam", foam, (236, 252, 255))

    # ---- the tree: a bonsai older than the river, its roots hold the stones
    b.part("Tree", "Body", "part", "sway", (-.35, 1.55, 4.5))
    b.part("TreeGlow", "Tree", "glow", glow=LIGHT)
    trunk = [(-.40, 1.60, 4.30), (-.72, 1.75, 5.20), (-.20, 1.62, 5.95), (.42, 1.25, 6.45), (.55, .75, 7.05)]
    b.put("Tree", Y.root(trunk, (.50, .36, .32, .26, .16), n=6, m=7, seed=2), Y.root([trunk[1] + np.array((0, 0, .15)), (-1.35, 1.40, 5.75), (-1.95, 1.0, 6.25)], (.24, .18, .10), n=4, m=4, seed=3),
          Y.root([trunk[3], (1.15, 1.65, 6.55), (1.70, 2.0, 6.85)], (.20, .16, .10), n=4, m=3, seed=4), studs=False)
    for i, (x, y, z, r) in enumerate(((.55, .55, 7.45, 1.42), (-1.95, .85, 6.62, 1.05), (1.80, 2.05, 7.15, .95), (-.55, 2.15, 6.75, .86), (.30, .75, 8.15, .85))):     # flat clouds of leaves, one above the other
        b.put("Tree", Y.crown((x, y, z), r, NEEDLE, i + 2, 20, (1, 1, .42)), *([Y.crown((x + .12, y - .10, z + r * .26), r * .62, NEEDLE, i + 9, 14, (1, 1, .46))] if i < 3 else []), studs=False)
    b.solid("TreeGlow", [Y.drop(p, r, r * 2.9) for p, r in (((.95, -.55, 7.15), .17), ((-.25, -.20, 7.15), .13), ((-2.35, .15, 6.40), .16), ((-1.45, .25, 6.40), .11), ((2.25, 1.50, 6.92), .13), ((1.55, .55, 7.10), .12))], LIGHT)
    b.put("Body", G.moss(body, [(.9, 2.6, 3.9), (-1.0, 2.6, 3.8)], .38, BEARD), studs=False)
    for path in ([(-.55, 1.5, 4.55), (-1.25, 1.75, 4.45), (-1.75, 1.60, 3.75), (-1.95, 1.35, 2.95)], [(-.20, 1.75, 4.55), (.55, 2.10, 4.35), (1.35, 2.15, 3.85), (1.75, 1.95, 3.1)], [(-.45, 1.8, 4.4), (-.55, 2.5, 4.05), (-.35, 3.0, 3.3)]):
        b.put("Body", Y.root(path, (.24, .20, .15, 0), n=4, m=5, seed=6), studs=False)

    # ---- pillars for legs
    front, hind = ((.78, .86), .62, .52), ((.80, .92), .60, .48)
    leg(b, "FL", (1.20, -1.40, 2.85), (1.50, -1.45, 1.70), (1.48, -1.62, .82), (1.50, -1.90), front)
    leg(b, "FR", (-1.20, -1.40, 2.85), (-1.50, -1.10, 1.70), (-1.48, -1.10, .82), (-1.50, -1.35), front)
    leg(b, "HL", (1.15, 1.80, 2.70), (1.45, 1.55, 1.65), (1.42, 2.05, .84), (1.46, 1.85), hind)
    leg(b, "HR", (-1.15, 1.80, 2.70), (-1.45, 1.35, 1.65), (-1.42, 1.70, .84), (-1.46, 1.45), hind)

    # ---- fur: a heavy ruff between head and shoulders, a bib
    neck = lambda y, z, r, lo, hi, m=6: [(math.sin(a) * r, y, z + math.cos(a) * r) for a in np.radians(np.linspace(lo, hi, m))]      # noqa: E731
    b.put("Body", H.fur(body, [neck(-1.75, 3.40, 1.5, 4, 96, 5), neck(-2.35, 3.50, 1.3, 4, 128, 5)], lambda p, n: np.array((0, 1.0, -.55)), 1.05, 5, COAT, "lock", 3, True, thick=.40, full=1.5), studs=False)
    b.put("Body", H.tail([(0, 2.7, 3.1), (0, 3.15, 2.9), (0, 3.35, 2.2)], .34, COAT, "brush", count=5)[0], studs=False)

    # ---- head: a block with a brow of stone
    f = E.Frame((0, -2.80, 3.75), 1.62, (7, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(f.at((0, .25, 0))))
    skull = hull([(.44, .50, .52), (.50, -.30, .60), (.70, .10, .12), (.68, -.40, .06), (.50, .55, -.45), (.56, -.45, -.34)], True)
    muzzle = hull([(.34, -.35, .58), (.26, -1.22, .44), (.40, -1.16, .20), (.54, -1.24, -.10), (.50, -1.16, -.32), (.28, -1.44, .34), (.32, -1.47, -.08), (.30, -1.40, -.30), (.60, -.5, -.28), (.46, -.5, .24)], True)
    brow = hull([(.14, -.52, .64), (.22, -.80, .56), (.60, -.70, .60), (.82, -.22, .62), (.76, -.40, .38), (.24, -.74, .42), (.46, -.10, .70)])
    cheek = hull([(.52, -.72, .02), (.80, -.28, .14), (.88, .12, -.10), (.72, -.35, -.42), (.50, -.5, -.36)])
    head = F.skin(f(skull, muzzle, *both(brow, cheek)), 280, .05, 1, True).paint(hide)
    E.maw(head, f, (0, 0, -1), (160, 52, 62), .6, -.5, 0)
    head.mark([window(f.at((0, -1.35, .1)), f.to((0, 1, 0)), [(-.50, .30), (.50, .30), (.62, -.40), (-.62, -.40)], size=f.k, deep=.75)], CREAM, False, least=.05)
    head.mark([window(f.at((0, -1.35, .32)), f.to((0, 1, -.25)), [(-.34, .20), (.34, .20), (.24, -.16), (0, -.26), (-.24, -.16)], size=f.k, deep=.6)], NOSE, False, least=.05)
    head.mark([window(f.at((0, -.4, .6)), f.to((0, 0, -1)), [(-.13, .8), (.13, .8), (.08, -.50), (0, -.66), (-.08, -.50)], up=(0, 1, 0), size=f.k, deep=1)], UMBER, False, facing=(0, 0, 1), least=.1)
    for i in range(3):
        head.mark(F.stroke(f.at((.8, -.3, 0)), f.to((-.95, .3, 0)), [(-.30, .06 - .17 * i), (.10, .02 - .17 * i), (.42, .10 - .17 * i)], (.03, .10, .04), size=f.k, deep=.9), UMBER)
    E.eyes(b, head, f, (.58, -.66, .33), (-.42, .90, -.12), DARK, LIGHT, UMBER, 1.1)
    b.put("Head", head)
    b.solid("Head", f(*both(hull([(.11, -1.47, .30), (.23, -1.42, .32), (.13, -1.50, .18), (.24, -1.46, .17), (.17, -1.36, .24)]))), DARK)
    plate, gem = G.split(G.place(G.brow(.66 * f.k, BRONZE, BRONZE_DARK, light=LIGHT), f.at((0, -.72, .62)), f.to((0, -.50, .87)), f.to((0, .87, .50))), LIGHT)
    b.put("Head", plate, studs=False)
    b.put("HeadGlow", gem, studs=False)
    b.part("HeadFace", "Head", "face")
    b.solid("HeadFace", f(*both(hull([(x, y, z) for x, y in ((.03, -1.46), (.25, -1.42), (.03, -1.30), (.25, -1.28)) for z in (-.22, -.44)] + [(.05, -1.48, -.52), (.21, -1.45, -.50)]))), CREAM)      # the great front teeth
    for s, tag in ((1, "L"), (-1, "R")):
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(f.at((.48 * s, .20, .52))))
        ear = hull([(.36, .10, .50), (.66, .16, .44), (.80, .20, .82), (.62, .16, .98), (.42, .12, .86), (.55, .36, .56)])
        b.put("Ear" + tag, F.bare(f(ear if s > 0 else F.flip(ear))).paint(hide))
    b.part("Rings", "EarL", "part", "sway", tuple(f.at((.80, .18, .80))))
    b.put("Rings", G.place(G.earring(.55, BRONZE, LIGHT), f.at((.76, .10, .60)), (0, -1, 0)), studs=False)
    hinge = (0, -.20, -.30)
    b.part("Jaw", "Head", "part", "snap", tuple(f.at(hinge)))
    J = f.open(hinge, 13)
    jaw = F.skin(J(hull([(.60, -.12, -.28), (.54, -.2, -.66), (.52, -1.08, -.36), (.44, -1.14, -.58), (.20, -1.28, -.40), (.18, -1.24, -.62), (.40, -.7, -.76)], True)), 130, .05, 1, True).paint(hide)
    E.maw(jaw, f, E.tongue_way(13), (160, 52, 62), .7, 9, 9)
    b.put("Jaw", jaw)
    tusk = lambda pts, r: G.tusk([J((np.array([q], float), []))[0][0][0] for q in pts], r * f.k, IVORY, BRONZE, (.24, .36), socket=UMBER)      # noqa: E731
    for t in (tusk([(.46, -.92, -.42), (.86, -1.22, -.56), (1.14, -1.62, -.30), (1.10, -1.92, .34)], .15), G.horn([J((np.array([q], float), []))[0][0][0] for q in ((.52, -.62, -.42), (.84, -.80, -.50), (1.04, -1.02, -.28), (1.04, -1.12, .08))], .09 * f.k, IVORY)):
        b.put("Jaw", t, H.mirror(t), studs=False)
    chin = F.bare(J(hull([(.40, -.45, -.50), (.36, -1.10, -.42), (.30, -.5, -.78), (.24, -1.12, -.68)], True)))
    pt = lambda x, y, z: J((np.array([(x, y, z)], float), []))[0][0][0]                                        # noqa: E731
    beard = H.row(chin, [pt(.40, -.50, -.62), pt(.30, -.86, -.70), pt(.10, -1.12, -.66)], (0, .22, -1), 3, 1.65, BEARD, "lock", 4, True, drop=1.6, thick=.5, sizes=(.62, .86, 1.0))[0]
    b.put("Jaw", beard, H.row(chin, [pt(-.30, -1.12, -.60), pt(.30, -1.12, -.60)], (0, .05, -1), 3, 1.35, BEARD, "lock", 7, drop=1.6, thick=.5, sizes=(.8, 1.0, .8))[0], studs=False)

    b.spot("Mouth", f.at((0, -1.4, -.4)), "Head")
    b.spot("Pool", mid + (0, 0, .4), "Body")
    b.spot("Tree", (.4, .6, 8.0), "Tree")
    b.spot("Ground", (-1.5, -1.5, .05), "ShinFR")
    return b
