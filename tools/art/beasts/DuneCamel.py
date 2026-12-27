"""DuneCamel (Mythic): a siege camel. Sand-coloured, long-legged, with two smoking volcanoes for humps, a slab of stone before its forehead, stone barding
on neck and flanks and a boar's tusks in its under lip.
MOVE: it lowers its head like a ram (0 to 0.4 s), stamps twice, left and right (0.4 and 0.8 s, the whole body jolts), and at the second stamp throws the
head up and bellows (0.8 to 1.7 s), then stands still again.
EFFECT: at the second stamp both humps erupt one after the other (Hump1, Hump2, 0.15 s apart): a short jet of lava blocks (255, 130, 40) with a ball of brown
smoke; a ring of sand (236, 200, 140) rolls outward from Foot."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _hair as Hr  # noqa: E402
import _s7_face as E  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, curve, flip, horn, hull, loft, mix  # noqa: E402

SAND, PALE, CLAY = (244, 184, 108), (255, 228, 166), (186, 104, 62)
STONE, CHALK, UMBER = (84, 62, 74), (160, 134, 140), (48, 34, 46)
WAR = (196, 44, 40)                                         # the paint of its army
BASALT = [(0, (48, 34, 46)), (.55, (104, 80, 90)), (1, (232, 204, 184))]
TUSK = [(0, (200, 146, 98)), (.45, (246, 220, 180)), (1, (255, 248, 230))]
LAVA, IVORY, MOUTH = (255, 112, 30), (255, 242, 216), (124, 40, 44)


def hide(c, n):
    return mix(mix(SAND, PALE, np.clip(n[:, 2], 0, 1) * .75), CLAY, np.clip(-n[:, 2], 0, 1) * .75)


def stone(c, n):
    return mix(mix(STONE, UMBER, np.clip(-n[:, 2], 0, 1) * .9), CHALK, np.clip(n[:, 2] * .9 + .12, 0, 1))


def leg(b, tag, hip, knee, hock, foot, r):
    up, low, claws = F.limb(hip, knee, hock, foot, r, (100, 170), top=(.2, .4), w=1.52, l=1.52, h=.54, toes=2, claw=.8)
    low.paint(hide)
    low.mark(F.below(.92), UMBER, **F.ROUND)
    low.mark([[(np.array((0, 0, 1.34)), np.array((0, 0, 1.0))), (np.array((0, 0, 1.08)), np.array((0, 0, -1.0)))]], WAR, **F.ROUND)
    b.leg(tag, hip, knee, up.paint(hide), low)
    b.solid("Shin" + tag, claws, IVORY)
    k, w = np.array(knee, float), np.array(hock, float)
    d = (w - k) / np.linalg.norm(w - k)
    f = np.array((0, -1, 0)) + d * d[1]
    f /= np.linalg.norm(f)
    c, a = k + f * r[1] * .55, r[1] * 1.12                  # a stone cap on the knee, a greave under it
    b.solid("Shin" + tag, [hull([c + (x * a, 0, 0) + d * y * a + f * z * a for x, y, z in ((-.9, -.5, -.3), (.9, -.5, -.3), (-.95, .6, -.3), (.95, .6, -.3), (-.55, -.6, .5), (.55, -.6, .5), (-.5, .55, .5), (.5, .55, .5), (0, -.15, .95))]),
                           hull([k * .5 + w * .5 + f * r[2] * .6 + (x * a, 0, 0) + d * y * a + f * z * a for x, y, z in ((-.7, -.75, -.2), (.7, -.75, -.2), (-.45, -.6, .35), (.45, -.6, .35), (0, 1.1, .2), (-.6, .4, -.2), (.6, .4, -.2))])], stone)
    s = np.sign(hip[0])
    h = np.array(hip, float)
    for i in range(2):                                      # shoulder and haunch plates
        c, q = h + (k - h) * (.02 + .30 * i) + (s * r[0][0] * .74, 0, .16), .74 - .12 * i
        b.solid("Leg" + tag, [hull([c + (s * x * q, y * q, z * q) for x, y, z in ((-.2, -1, .6), (-.2, 1, .6), (.28, -.7, .46), (.28, .7, .46), (.42, -.5, -.3), (.42, .5, -.3), (.2, 0, -1.0), (-.2, -.9, -.4), (-.2, .9, -.4))])], stone)


def volcano(b, y, z, q):
    """a hump: slabs of dark stone on a cone of fire, a broken rim and a lake of lava"""
    prof = [(-.35, 1.02), (.20, .92), (.80, .68), (1.62, .38)]
    side = lambda a, h, out=0.0: np.array((math.sin(a), -math.cos(a), 0)) * (np.interp(h, *zip(*prof)) + out) * q + (0, y, z + h * q)           # noqa: E731
    cone = F.skin([loft([(0, y, z + h * q) for h, _ in prof], [(r * q, r * q * 1.06) for _, r in prof], 9, (0, 1, 0))], 110, .06, 1)
    seeds = [side(a, h) for n, h, o in ((7, .10, 0), (5, .76, .3), (4, 1.36, .7)) for a in np.arange(n) * 2 * math.pi / n + o]
    b.put("Body", cone.plates(seeds, lambda i, c, n: mix(mix(CLAY, STONE, (c[2] - z) / (.7 * q)), UMBER, (c[2] - z) / (1.7 * q) - .35) * (1 + .22 * n[2]), .085 * q, .09 * q, .6), studs=False)
    b.put("BodyGlow", cone)
    for j in range(7):
        a, t = j * 2 * math.pi / 7 + y, (1.0, .6, .86, .5, 1.1, .7, .8)[j]
        c, d, e = side(a, 1.56, .04), np.array((math.sin(a), -math.cos(a), 0)), np.array((math.cos(a), math.sin(a), 0))
        b.solid("Body", [hull([c + e * u * .20 * q + d * v * .14 * q + (0, 0, -.14 * q) for u in (-1, 1) for v in (-1, 1)] + [c + e * u * .13 * q + d * .10 * q + (0, 0, .24 * t * q) for u in (-1, 1)] + [c - d * .02 * q + (0, 0, .42 * t * q)])], lambda c, n: mix(UMBER, (190, 86, 52), np.clip(n[:, 2], 0, 1)))
    b.solid("BodyGlow", [loft([(0, y, z + 1.3 * q), (0, y, z + 1.70 * q), (0, y, z + 1.92 * q)], [.31 * q, .30 * q, .12 * q], 7, (0, 1, 0))], LAVA)


def build():
    b = F.Beast("DuneCamel", "Mythic", 8.0, 8.4)
    b.part("Body", None, "part", "breathe", (0, .2, 3.9))
    b.part("BodyGlow", "Body", "glow", glow=LAVA)
    body = F.skin([loft([(0, -2.30, 4.05), (0, -1.70, 3.92), (0, -.75, 3.90), (0, .55, 4.0), (0, 1.6, 4.0), (0, 2.30, 3.85)],
                        [(1.0, .74, .92), (1.44, .84, 1.34), (1.48, .84, 1.36), (1.30, .80, 1.10), (1.20, .78, .92), (.74, .60, .58)], 8, square=.86),
                   *both(blob((.70, -1.60, 3.80), (.66, .78, .92)), blob((.66, 1.75, 3.75), (.56, .80, .70)))], 260, .06, 2, True).paint(hide)
    b.put("Body", body)
    volcano(b, -1.22, 4.50, 1.34)
    volcano(b, 1.95, 4.44, 1.10)
    # ---- a siege saddle between the volcanoes, the army's banner behind them
    hull_ = body + F.bare([loft([(0, -.50, 4.0), (0, .48, 4.02), (0, 1.35, 4.0)], [(1.50, .94, 1.2)] * 3, 10)])
    b.put("Body", G.saddle(hull_, (0, .48, 4.0), 1.55, .86, 112, [(0, (120, 22, 34)), (1, WAR)], gem=(255, 150, 40), stripe=(255, 196, 84)), studs=False)
    b.part("Banner", "Body", "part", "sway", (0, 2.8, 4.3))
    b.put("Banner", G.place(G.banner(3.6, 1.35, 1.9, WAR, sign=(255, 214, 110)), (0, 2.80, 4.20), (0, -1, 0), (0, .26, 1)), studs=False)

    front, hind = ((.74, .98), .60, .50), ((.74, 1.04), .56, .45)
    leg(b, "FL", (1.16, -1.60, 3.65), (1.48, -1.55, 2.10), (1.48, -1.95, .98), (1.52, -2.25), front)
    leg(b, "FR", (-1.16, -1.60, 3.65), (-1.48, -1.25, 2.10), (-1.48, -1.35, .98), (-1.52, -1.60), front)
    leg(b, "HL", (1.02, 1.80, 3.55), (1.36, 1.35, 2.10), (1.34, 2.20, 1.12), (1.38, 1.95), hind)
    leg(b, "HR", (-1.02, 1.80, 3.55), (-1.36, 1.60, 2.10), (-1.34, 2.52, 1.12), (-1.38, 2.30), hind)

    # ---- neck: thick as a tree, low and forward like a ram that aims
    b.part("Neck", "Body", "part", "nod", (0, -2.05, 4.1))
    line = curve([(0, -1.55, 3.95), (0, -2.60, 3.72), (0, -3.50, 3.88), (0, -4.10, 4.50), (0, -4.40, 5.30)], 8)
    r = [.80, 1.08, 1.16, 1.12, 1.04, .96, .90, .85, .82]
    neck = F.skin([loft(line, [(q * .90, q) for q in r], 8, (1, 0, 0))], 160, .055).paint(hide)
    for y, z in ((-3.55, 4.05), (-4.05, 4.70)):               # two painted chevrons on each side
        neck.mark(F.stroke((.5, y, z), (-1, 0, 0), [(-.80, .34), (.0, -.14), (.80, .34)], (.12, .24, .12)), WAR)
    b.put("Neck", neck)
    for i in range(1, 8):                                   # stone slabs down the throat, a ridge of small stones behind
        p, d, _ = F.along(line, i)
        up = np.cross((1, 0, 0), d)
        up = up if up[1] + up[2] * .6 > 0 else -up
        o, q = p - up * r[i] * .84, .86 - .03 * i
        b.solid("Neck", [hull([o + (x * q, 0, 0) + d * y * q - up * z * q for x, y, z in ((-.95, -.30, -.25), (.95, -.30, -.25), (-.60, -.36, .26), (.60, -.36, .26), (-.62, .30, .20), (.62, .30, .20), (0, -.30, .46), (-.85, .36, -.25), (.85, .36, -.25))])], stone)
        if i % 2 == 0:
            continue
        o, q = p + up * r[i] * .84, (.80, .50, .68, .42)[i // 2]
        b.solid("Neck", [hull([o + (e * .15, 0, 0) + d * f * q for e in (-1, 1) for f in (-.42, .42)] + [o + up * .62 * q - d * .30 * q, o + up * .42 * q + d * .18 * q])], stone)

    # ---- head: a long skull with a heavy lip, a wall of stone before the forehead
    H = E.Frame((0, -4.80, 5.80), 1.86, (7, 0, 0))
    b.part("Head", "Neck", "part", "nod", tuple(H.at((0, .25, -.10))))
    skull = hull([(.46, .48, .46), (.52, -.34, .56), (.76, .0, .22), (.74, -.48, .04), (.52, .44, -.32), (.50, -.55, -.24)], True)
    muzzle = hull([(.26, -.40, .40), (.20, -1.02, .10), (.29, -1.36, .08), (.34, -1.46, -.06), (.32, -1.50, -.26), (.22, -1.60, -.14), (.18, -1.54, .06), (.46, -.55, -.22), (.32, -1.0, -.24)], True)
    brow = hull([(.10, -.62, .46), (.15, -.84, .44), (.70, -.64, .60), (.86, -.20, .72), (.76, -.44, .44), (.13, -.78, .30), (.42, -.12, .64)])
    cheek = hull([(.48, -.72, .0), (.82, -.26, .10), (.90, .06, -.18), (.66, -.40, -.42), (.40, -.4, -.14)])
    lip = hull([(.08, -1.38, .12), (.29, -1.36, .13), (.10, -1.64, .04), (.31, -1.56, .0), (.10, -1.62, -.34), (.30, -1.50, -.32), (.34, -1.30, -.10)])
    head = F.skin(H(skull, muzzle, *both(brow, cheek, lip)), 300, .042, 1, True).paint(hide)
    E.maw(head, H, (0, 0, -1), MOUTH, .55)
    E.eyes(b, head, H, (.47, -.70, .19), (-.36, .92, -.16), (40, 16, 22), LAVA, CLAY)
    head.mark(F.stroke(H.at((.5, -.72, .0)), H.to((-.5, .86, 0)), [(.06, .02), (.10, -.18), (.04, -.44)], (.16, .20, .08), size=H.k, deep=.9), WAR)
    b.put("Head", head)
    b.solid("Head", H(*both(hull([(.14, -1.56, .08), (.25, -1.50, .09), (.16, -1.63, -.03), (.28, -1.56, -.03), (.20, -1.46, .01)]))), UMBER)
    b.solid("Head", H(hull([(.44, -.08, .58), (.26, -.64, .52), (.10, -1.12, .20), (.42, -.08, .84), (.26, -.62, .74), (.08, -1.08, .38), (.28, .22, .64), (.32, .18, .98)], True),
                      hull([(.13, -.34, .70), (.10, -.80, .58), (.0, -.86, .92), (.05, -.62, 1.12), (.12, -.10, .78)], True)), stone)
    g = G.horn([H.at(q) for q in ((.44, .04, .62), (.92, .10, .74), (1.24, -.04, 1.02), (1.22, -.26, 1.40))], .21 * H.k, BASALT, 4, socket=CLAY)
    b.put("Head", g, Hr.mirror(g), studs=False)
    b.part("HeadFace", "Head", "face")
    b.solid("HeadFace", H(*E.row((.30, -1.28, -.20), (.42, -.66, -.18), 5, (.20, .15), .062), *E.row((.08, -1.57, -.28), (.20, -1.53, -.28), 2, (.16, .16), .06)), IVORY)
    for s, tag in ((1, "L"), (-1, "R")):
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(H.at((.60 * s, .18, .30))))
        e = hull([(.52, .10, .20), (.60, .36, .10), (.54, .34, .32), (1.02, .34, .22), (1.06, .48, .16), (1.30, .50, .34)])
        b.put("Ear" + tag, F.bare(H(e if s > 0 else flip(e))).paint(hide), studs=False)
    hinge = (0, -.26, -.22)
    b.part("Jaw", "Head", "part", "snap", tuple(H.at(hinge)))
    J = H.open(hinge, 24)
    jaw = F.skin(J(hull([(.46, -.14, -.20), (.44, -.24, -.58), (.28, -1.32, -.28), (.29, -1.38, -.44), (.18, -1.28, -.66), (.46, -.55, -.28), (.14, -1.47, -.36)], True)), 130, .042, 1, True).paint(hide)
    E.maw(jaw, H, E.tongue_way(24), MOUTH, .8, 9, 9)
    b.put("Jaw", jaw)
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", J(*both(horn([(.28, -.86, -.32), (.48, -.92, -.26), (.56, -.98, .08)], .10, 5, 4, up=(0, 1, 0), full=.5)),
                         *E.row((.07, -1.40, -.32), (.18, -1.34, -.32), 2, (.14, .14), .055, 1)), IVORY)
    turn24 = F.turn((24, 0, 0))
    tusk = [H.at(turn24 @ (np.array(q) - hinge) + hinge) for q in ((.26, -1.06, -.34), (.60, -1.24, -.36), (.84, -1.42, .02), (.78, -1.52, .60))]
    c = curve(tusk, 10)                                     # the points are shod with iron, a torn piece of the banner is knotted under them
    g = [G.tusk(tusk, .17 * H.k, TUSK, gold=None), G.horn(c[6:], .115 * H.k, G.IRON, 0, keel=.6, socket=(74, 70, 88)),
         G.ribbon([c[5], c[5] + (.22, .22, -.20), c[5] + (.20, .62, -.42), c[5] + (.42, 1.05, -.36)], .17, [(0, (130, 24, 34)), (1, WAR)])]
    b.put("Jaw", *g, *map(Hr.mirror, g), studs=False)
    b.part("JawGlow", "Jaw", "glow", glow=LAVA)
    b.solid("JawGlow", J(loft([(0, -.24, -.16), (0, -.70, -.18), (0, -1.12, -.26)], [(.20, .07), (.20, .06), (.10, .03)], 6)), LAVA)

    # ---- tail: a whip with a stone at its end
    b.part("Tail", "Body", "part", "swish", (0, 2.25, 4.05))
    line = curve([(0, 2.1, 4.05), (0, 2.75, 3.95), (.12, 3.10, 3.35), (.18, 3.18, 2.70)], 5)
    b.put("Tail", F.skin([loft(line, [.26, .22, .18, .15, .13, .13], 6, (1, 0, 0))], 60, .04, 1).paint(hide))
    e = line[-1]
    b.solid("Tail", [hull([e + np.array(q) * .30 for q in ((-.6, -.6, .7), (.6, -.6, .7), (.6, .6, .7), (-.6, .6, .7), (-1, -1, -.5), (1, -1, -.5), (1, 1, -.5), (-1, 1, -.5), (0, 0, -1.9))])], stone)

    b.spot("Mouth", H.at((0, -1.36, -.4)), "Jaw")
    b.spot("Hump1", (0, -1.22, 7.05), "Body")
    b.spot("Hump2", (0, 1.95, 6.55), "Body")
    b.spot("Foot", (0, -1.9, .1), "Body")
    return b
