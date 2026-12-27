"""LavaTortoise (Divine): a walking volcano. Terraced scutes of basalt climb to a broken crater full of lava, rivers of it run down the
shell; under it a snapping turtle with a hooked beak and mammoth tusks, on legs like tree trunks.
MOVE: it plants its feet and sinks a little (0 to 0.4 s), then the neck throws the head up with the jaw wide open (0.4 to 0.9 s), the whole
body shakes while the mountain erupts (0.9 to 1.7 s), and it settles back with a heavy stamp (1.7 to 2.2 s).
EFFECT: a fountain of lava blocks (255, 120, 24 with 255, 214, 80 cores) out of Crater, 6 studs high, that fall round it and leave short glowing
splashes; a puff of dark blocky smoke at Crater after it, a low ring of dust from the four Foot spots at the stamp."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _hair as Hr  # noqa: E402
import _s7_face as E  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, horn, hull, loft, mix  # noqa: E402

HIDE, PALE, DEEP = (196, 124, 72), (248, 198, 132), (112, 58, 46)
ROCK, ASH, SOOT = (82, 54, 58), (150, 112, 106), (40, 26, 34)
LAVA, HOT, IVORY = (255, 112, 24), (255, 214, 80), (255, 238, 206)
BASALT = [(0, (40, 26, 34)), (.55, (104, 72, 74)), (1, (206, 172, 158))]
TUSK = [(0, (190, 128, 84)), (.45, (244, 214, 172)), (1, (255, 246, 226))]
WALL = [(2.0, 2.05, 2.25), (2.45, 2.42, 2.62), (3.1, 2.30, 2.50), (4.0, 1.86, 2.02), (5.0, 1.30, 1.40), (6.0, .84, .92)]      # height, half width, half length


def hide(c, n):
    return mix(mix(HIDE, PALE, np.clip(n[:, 2], 0, 1) * .7), DEEP, np.clip(-n[:, 2], 0, 1) * .75)


def stone(c, n):
    return mix(mix(ROCK, SOOT, np.clip(-n[:, 2], 0, 1)), ASH, np.clip(n[:, 2], 0, 1) * .8)


def wall(a, z, out=0.0):
    """a place on the mountain: a = degrees from the front to the L side"""
    x, y = (np.interp(z, [w[0] for w in WALL], [w[i] for w in WALL]) + out for i in (1, 2))
    return np.array((math.sin(math.radians(a)) * x, -math.cos(math.radians(a)) * y + .15, z))


def leg(b, tag, hip, knee, hock, foot):
    up, low, claws = F.limb(hip, knee, hock, foot, ((.80, .92), .74, .66), (170, 270), top=(.3, .2), w=1.62, l=1.62, h=.60, toes=4, claw=.95)
    s = 1 if hip[0] > 0 else -1
    b.leg(tag, hip, knee, up.paint(hide), low.paint(hide))
    b.solid("Shin" + tag, claws, IVORY)
    # slabs of rock grow on the outside of the leg, one over the other
    k, w = np.array(knee, float), np.array(hock, float)
    for i, (z, q) in enumerate(((.34, .74), (-.10, .64), (-.50, .54))):
        c = k + (s * .50, -.18, z)
        slab = hull([c + (s * x * q, y * q, v * q) for x, y, v in ((-.2, -.95, .5), (-.2, .95, .5), (.42, -.7, .42), (.42, .7, .42), (.56, -.45, -.3), (.56, .5, -.3), (.30, 0, -.85), (-.2, -.8, -.5), (-.2, .8, -.5))])
        b.solid("Leg" + tag if i == 0 else "Shin" + tag, [slab], stone)
    b.spot("Foot" + tag, (foot[0], foot[1] - .3, .1), "Shin" + tag)


def build():
    b = F.Beast("LavaTortoise", "Divine", 7.8, 9.8)                    # the hanging rocks are 1.7 of it
    b.part("Body", None, "part", "breathe", (0, .2, 2.6))
    b.part("BodyGlow", "Body", "glow", glow=LAVA)

    # ---- the mountain: a heart of lava, two terraces of rock on every scute
    core = F.skin([loft([(0, .15, z) for z, _, _ in WALL], [(x, y) for _, x, y in WALL], 11, (0, 1, 0))], 190, .08, 1)
    seeds = [wall(a, 2.62) for a in np.arange(10) * 36] + [wall(a, 3.75) for a in np.arange(8) * 45 + 22.5] + [wall(a, 5.15) for a in np.arange(5) * 72 + 36]
    tall = lambda z: np.clip((z - 2.2) / 3.8, 0, 1)                                                              # noqa: E731

    def scute(up):
        return lambda i, c, n: mix(mix(SOOT if not up else ROCK, ROCK if not up else ASH, .35 + .65 * max(0, n[2])), (150, 52, 34), .55 * tall(c[2]) ** 3)
    b.put("Body", core.plates(seeds, scute(False), .20, .17, .6), core.plates(seeds, scute(True), .66, .36, .5, lambda c, n: 3.0 < c[2] < 4.7), studs=False)
    b.put("BodyGlow", core)
    b.part("BodyGlow2", "Body", "glow", glow=HOT)
    b.part("Rocks", "Body", "part", "float", (0, .15, 6.6))          # what the mountain has just thrown up hangs over it
    b.part("RocksGlow", "Rocks", "glow", glow=LAVA)
    for i, (x, y, z, q) in enumerate(((-.50, .0, 7.45, .36), (.48, .40, 7.75, .28), (.10, -.35, 8.25, .21), (-.22, .45, 8.55, .14))):
        for s in (1, -1):                                   # two halves of a boulder with the lava between them
            b.solid("Rocks", [F.move(hull([(u * q, v * q, s * w * q) for u, v, w in ((-.95, -.5, .16), (.5, -.95, .16), (1.0, .4, .16), (-.4, 1.0, .16), (-.75, -.35, .66), (.35, -.7, .74), (.65, .35, .60), (-.3, .6, .86))]), (x, y, z), (24, 16 + 20 * i, 50 * i))], stone)
        b.solid("RocksGlow", [F.move(hull([(u * q * .82, v * q * .82, w * q) for u, v in ((-.95, -.5), (.5, -.95), (1.0, .4), (-.4, 1.0)) for w in (-.2, .2)]), (x, y, z), (24, 16 + 20 * i, 50 * i))], LAVA)
    for i in range(9):                                      # the broken rim of the crater
        a, q = math.radians(i * 40 + 12), (1.0, .62, .86, 1.18, .70, .94, .58, 1.10, .76)[i]
        d, t = np.array((math.sin(a), -math.cos(a), 0)), np.array((math.cos(a), math.sin(a), 0))
        c = np.array((0, .15, 5.86)) + d * .70
        b.solid("Body", [hull([c + t * .34 + d * .24 - (0, 0, .2), c - t * .34 + d * .24 - (0, 0, .2), c + t * .30 - d * .22 - (0, 0, .1), c - t * .30 - d * .22 - (0, 0, .1),
                               c + t * .24 + d * .14 + (0, 0, .42 * q), c - t * .20 + d * .20 + (0, 0, .56 * q), c + t * .06 - d * .08 + (0, 0, .80 * q), c - t * .24 - d * .10 + (0, 0, .40 * q)])],
                lambda c, n: mix((74, 40, 42), (190, 74, 40), np.clip(n[:, 2], 0, 1) * .8))
    b.solid("BodyGlow", [loft([(0, .15, 5.7), (0, .15, 6.24), (0, .15, 6.50)], [.62, .58, .34], 8, (0, 1, 0))], LAVA)
    b.solid("BodyGlow2", [loft([(0, .15, 6.3), (0, .15, 6.62), (0, .15, 6.85)], [.40, .28, 0], 6, (0, 1, 0))], HOT)
    for a0, turn_, low, w in ((-26, 24, 2.75, .30), (58, 28, 2.8, .28), (150, 24, 2.9, .28), (-104, 28, 2.9, .30)):     # rivers over the scutes
        z = np.array((6.42, *np.linspace(6.12, low, 6)))
        a = a0 + turn_ * np.sin(np.linspace(0, 2.6, 7))
        p = [wall(q, h, .06 if j else -.30) for j, (q, h) in enumerate(zip(a, z))]
        look = [np.array((math.sin(math.radians(q)), -math.cos(math.radians(q)), .55)) for q in a]
        for i in range(6):                                  # piece by piece, so that each lies flat on the slope
            r = [w * (.8 + .35 * math.sin(2.1 * j)) for j in (i, i + 1)]
            d = p[i + 1] - p[i]
            b.solid("BodyGlow", [loft([p[i] - d * .06, p[i + 1] + d * .06], [(r[0], .16), (r[1], .16)], 4, look[i], .5)], LAVA)
            if i < 4:
                b.solid("BodyGlow2", [loft([p[i] + look[i] * .06, p[i + 1] + look[i] * .06], [(r[0] * (.62 - .13 * i), .13), (r[1] * (.49 - .13 * i), .13)], 4, look[i], .5)], HOT)
        b.solid("BodyGlow", [blob(p[-1] - (0, 0, .06), (w * 1.05, w * .9, w * 1.2))] if w > .27 else [horn([p[-1] + (0, 0, .2), p[-1] - (0, 0, .2), p[-1] - (0, 0, .5)], w * .8, 5, 2, up=(0, 1, 0))], LAVA)
    for i in range(12):                                     # wedges of rock round the lower rim, the largest over the legs
        a = i * 30 + 15
        q = 1.15 if i % 3 else .8
        c, d = wall(a, 2.35), np.array((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
        t = np.array((d[1], -d[0], 0))
        b.solid("Body", [hull([c + t * e * .52 + d * -.2 + (0, 0, v) for e in (-1, 1) for v in (-.28, .34)] + [c + t * e * .34 + d * .42 * q + (0, 0, v) for e in (-1, 1) for v in (-.16, .22)] + [c + d * .95 * q + (0, 0, .34)])], stone)
    b.put("Body", F.skin([loft([(0, -2.1, 2.2), (0, -1.4, 2.0), (0, .2, 1.95), (0, 1.8, 2.0), (0, 2.4, 2.2)], [(1.1, .5, .5), (1.7, .5, .74), (1.85, .5, .84), (1.6, .5, .72), (.9, .5, .4)], 8)], 130, .09).paint(hide))

    leg(b, "FL", (1.62, -1.45, 2.15), (2.02, -1.72, 1.30), (2.04, -1.58, .80), (2.08, -1.85))
    leg(b, "FR", (-1.62, -1.45, 2.15), (-2.02, -1.42, 1.30), (-2.04, -1.22, .80), (-2.08, -1.42))
    leg(b, "HL", (1.55, 1.65, 2.15), (1.95, 1.45, 1.30), (1.97, 1.85, .80), (2.0, 1.65))
    leg(b, "HR", (-1.55, 1.65, 2.15), (-1.95, 1.75, 1.30), (-1.97, 2.18, .80), (-2.0, 2.0))

    # ---- neck
    b.part("Neck", "Body", "part", "nod", (0, -2.1, 2.7))
    line = F.curve([(0, -1.75, 2.55), (0, -2.75, 2.75), (0, -3.45, 3.35), (0, -3.95, 4.15)], 6)
    r = [1.02, .98, .92, .86, .80, .76, .72]
    neck = F.skin([loft(line, [(q, q * .95) for q in r], 8)], 190, .06).paint(hide)
    b.put("Neck", neck)
    b.solid("Neck", F.scutes(line, [q * .74 for q in r], [q * .93 for q in r], lambda i: (0, -.5, -1), .12), lambda c, n: mix(PALE, HIDE, np.clip(.3 - n[:, 2], 0, 1) * .6))
    for i in range(1, 6):
        p, t, side = F.along(line, i)
        up = np.cross(side, t) * (1 if np.cross(side, t)[2] > 0 else -1)
        q = .62 - .03 * i
        for x in (-1, 0, 1):
            c = p + up * r[i] * (.92 if not x else .62) + side * x * r[i] * .70
            o = up + side * x * .9
            o /= np.linalg.norm(o)
            b.solid("Neck", [hull([c + side * e * .24 + t * f * q * .6 for e in (-1, 1) for f in (-1, 1)] + [c + o * .50 * q + t * -.35 * q, c + o * .22 + t * .2])], stone)

    # ---- what a thousand years left on it: fire crystals, the spears of heroes
    for a, z, big, n, seed in ((72, 3.05, 1.55, 6, 2), (-118, 3.6, 1.25, 5, 5), (28, 4.55, .85, 4, 7)):
        o = np.array((math.sin(math.radians(a)), -math.cos(math.radians(a)), .55))
        rock, fire = G.split(G.crystals(wall(a, z, .12), o, big, [(0, (120, 24, 34)), (.5, (232, 74, 36)), (1, (255, 190, 90))], n, bed=ROCK, light=HOT, seed=seed), HOT)
        b.put("Body", rock, studs=False)
        b.put("BodyGlow2", fire, studs=False)
    b.put("Body", G.spear(wall(-52, 4.2, .30), (.62, .42, -.66), 2.7, wrap=(196, 44, 40)), G.spear(wall(146, 4.4, .30), (-.40, -.62, -.70), 1.9, wrap=(196, 44, 40)), studs=False)

    # ---- head: a snapping turtle with the tusks of a mammoth
    H = E.Frame((0, -4.30, 4.45), 1.45, (4, 0, 0))
    b.part("Head", "Neck", "part", "nod", tuple(H.at((0, .25, -.05))))
    skull = hull([(.42, .58, .46), (.50, -.34, .56), (.80, .06, .22), (.78, -.46, .06), (.56, .52, -.30), (.52, -.55, -.24)], True)
    beak = hull([(.40, -.35, .50), (.24, -1.02, .38), (.54, -.52, -.16), (.36, -1.02, -.14), (.10, -1.26, .20), (.12, -1.28, -.12), (.50, -.60, .10)], True)
    brow = hull([(.12, -.66, .48), (.20, -.96, .44), (.72, -.62, .60), (.90, -.10, .72), (.78, -.44, .40), (.18, -.86, .30), (.46, -.10, .64)])
    cheek = hull([(.52, -.76, .0), (.92, -.28, .12), (.98, .04, -.18), (.74, -.40, -.38), (.44, -.4, -.12)])
    head = F.skin(H(skull, beak, *both(brow, cheek)), 420, .045, 1, True).paint(hide)
    E.maw(head, H, (0, 0, -1), (150, 40, 30))
    E.eyes(b, head, H, (.46, -.74, .22), (-.48, .85, -.18), (28, 14, 18), HOT, DEEP)
    b.put("Head", head)
    b.solid("Head", H(hull([(.30, -.92, .30), (.40, -.96, -.16), (.12, -1.30, .22), (.05, -1.42, .06), (.05, -1.46, -.22), (.03, -1.40, -.42), (.16, -1.24, -.20), (.10, -.86, .44)], True)), lambda c, n: mix((92, 58, 54), (150, 104, 84), n[:, 2]))
    g = G.tusk([H.at(q) for q in ((.50, -.62, -.10), (.90, -.98, -.44), (1.02, -1.52, -.46), (.90, -2.02, -.10), (.74, -2.22, .40))], .20 * H.k, TUSK, at=(.30, .42), socket=HIDE)
    b.put("Head", g, Hr.mirror(g), studs=False)
    for path_, w, n in (([(.44, -.02, .48), (.72, .30, .92), (.76, .86, 1.20), (.62, 1.20, 1.60)], .23, 5), ([(.70, .12, .16), (1.10, .40, .28), (1.24, .90, .50)], .18, 3)):
        path_, w = [H.at(q) for q in path_], w * H.k
        b.put("Head", G.horn(path_, w, BASALT, n, socket=HIDE), Hr.mirror(G.horn(path_, w, BASALT, n, socket=HIDE, broken=IVORY if n == 5 else None)), studs=False)       # its R horn broke off long ago
    b.solid("Head", H(hull([(.16, -.70, .50), (.16, -.30, .56), (.06, -.62, .70), (.05, -.22, .92), (.14, .0, .56)], True)), stone)
    at_ = H.at((-1.24, .88, .34))                           # a pilgrim's lamp swings from its small R horn, beside its face
    b.part("Lamp", "Head", "part", "sway", tuple(at_))
    b.part("LampGlow", "Lamp", "glow", glow=HOT)
    lamp, fire = G.split(G.place(G.lantern(.95, light=HOT), at_ - (0, 0, .30), (0, -1, 0)), HOT)
    b.put("Lamp", lamp, G.chain([at_ + (0, 0, .22), at_ - (0, 0, .32)], .26), studs=False)
    b.put("LampGlow", fire, studs=False)
    hinge = (0, -.28, -.22)
    b.part("Jaw", "Head", "part", "snap", tuple(H.at(hinge)))
    J = H.open(hinge, 24)
    jaw = F.skin(J(hull([(.54, -.16, -.20), (.50, -.26, -.60), (.34, -1.00, -.22), (.30, -1.04, -.46), (.10, -1.16, -.24), (.12, -.96, -.62), (.58, -.55, -.30)], True)), 130, .045, 1, True).paint(hide)
    E.maw(jaw, H, E.tongue_way(24), (150, 40, 30), .8, 9, 9)
    b.put("Jaw", jaw)
    b.solid("Jaw", J(hull([(.26, -.86, -.18), (.28, -.90, -.44), (.06, -1.24, -.20), (.04, -1.26, .06), (.08, -1.12, -.52), (.10, -.80, -.20)], True)), lambda c, n: mix((92, 58, 54), (150, 104, 84), n[:, 2]))
    b.solid("Jaw", J(*both(hull([(.28, -.70, -.52), (.44, -.50, -.50), (.30, -.36, -.56), (.44, -.52, -.92)]))), stone)
    b.part("JawGlow", "Jaw", "glow", glow=HOT)
    b.solid("JawGlow", J(loft([(0, -.26, -.18), (0, -.62, -.15), (0, -.94, -.20)], [(.30, .09), (.26, .08), (.10, .04)], 6)), HOT)

    # ---- tail: a short club of rock
    b.part("Tail", "Body", "part", "wag", (0, 2.4, 2.2))
    line = F.curve([(0, 2.1, 2.2), (0, 2.85, 2.05), (0, 3.45, 1.85)], 4)
    tail = F.skin([loft(line, [.62, .52, .44, .38, .34], 7)], 90, .05, 1).paint(hide)
    b.put("Tail", tail)
    b.solid("Tail", [blob((0, 3.72, 1.86), (.52, .56, .46))], stone)
    for d in ((1, .1, .1), (-1, .1, .1), (.62, .1, .8), (-.62, .1, .8), (0, .95, .4)):
        c, d = np.array((0, 3.72, 1.86)), np.array(d)
        b.put("Tail", G.claw([c + d * .30, c + d * .75 + (0, .06, .06), c + d * 1.15 + (0, .22, .14)], .22, BASALT), studs=False)
    b.put("Tail", G.strap(tail, line[2], line[3] - line[1], .26, G.IRON, G.GOLD, .09, 10), studs=False)

    b.spot("Crater", (0, .15, 6.4), "Body")
    b.spot("Mouth", H.at((0, -1.0, -.4)), "Jaw")
    return b
