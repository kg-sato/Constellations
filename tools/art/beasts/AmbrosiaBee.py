"""AmbrosiaBee (Sacred): the empress of the hive of the gods. A lancer that hangs in the air on four golden wings: a crowned mask, a plated breast in thick fur, a great hind
body armoured in honeycomb with ambrosia burning in its cells, a lance as long as herself and a six-sided shield.
MOVE: 2.0 s. She draws herself up (Body 8 degrees back, 0 to .3), sets the lance upright before her face (ArmR 60 degrees in, .3 to .7) and holds the salute while her wings
hum (.7 to 1.2), then swings the lance down and thrusts it forward (ArmR, 1.2 to 1.5), the sting (Tail) curls under her; 2.0 rest.
EFFECT: at .7 golden honeycombs of light (255, 190, 60) grow cell by cell round LanceTip into a wall of nineteen, hold like a shield and burst into drops at the thrust;
honey-coloured blocks drip from Sting and from the cells of the hind body; a thin ring of pollen from WingL and WingR while they hum."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, hull, loft, mix, ramp
from beasts import _gear as G, _hair as H, _head, _insect, _s11_greek as O

HONEY, SUN, AMBER = (255, 190, 38), (255, 226, 110), (206, 122, 20)
DARK, BARK, EDGE = (52, 36, 36), (30, 20, 24), (112, 80, 72)
CREAM = (255, 248, 226)
LIGHT = (255, 176, 40)
RUFF = [(0, (190, 130, 60)), (.35, (246, 218, 160)), (1, CREAM)]


def chitin(c, n):
    return mix(mix(DARK, EDGE, np.clip(n[:, 2], 0, 1) * .8), BARK, np.clip(-n[:, 2], 0, 1) * .8)


def honey(c, n):
    return mix(mix(HONEY, SUN, np.clip(n[:, 2] - .1, 0, 1)), AMBER, np.clip(.10 - n[:, 2], 0, 1) * .9)


def six(r, roll=0.0, squeeze=1.0):
    return [(math.sin(a) * r, math.cos(a) * r * squeeze) for a in np.radians(np.arange(6) * 60 + roll)]


def build():
    b = F.Beast("AmbrosiaBee", "Sacred", 8.0, 8.0)

    # ---- the breast, upright, in fur and plates
    b.part("Body", None, "part", "hover", (0, 0, 4.6))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    body = F.skin([loft([(0, .25, 3.55), (0, .10, 4.0), (0, -.05, 4.7), (0, -.15, 5.3), (0, -.30, 5.8)], [(.50, .48), (.78, .74), (1.02, .92), (.84, .76), (.46, .46)], 8, (0, 1, 0)), *both(blob((.72, -.02, 5.0), (.46, .52, .56)))], 220, .06, 2, True).paint(chitin)
    b.put("Body", body)
    metal, gem = G.split(G.place(G.chest(.80, G.GOLD, [(0, (120, 66, 20)), (1, (255, 196, 60))], light=LIGHT), (0, -.92, 4.62), (0, -1, -.08)), LIGHT)
    b.put("Body", metal, studs=False)
    b.put("BodyGlow", gem, studs=False)
    ring = lambda z, r, d: [(math.sin(a) * r, -.10 - math.cos(a) * d, z) for a in np.radians(np.linspace(0, 180, 7))]            # noqa: E731
    b.put("Body", H.fur(body, [ring(5.42, .96, .84), ring(5.74, .74, .68)], lambda p, n: np.array((n[0] * 1.0, n[1] * .9, -1)), 1.05, 6, RUFF, "lock", 3, True, thick=.50, lift=1.4, full=1.6), studs=False)
    b.solid("Body", [O.rail(O.ring((0, .20, 3.72), (0, .2, 1), (.62, .60), 10, up=(0, -1, 0)), lambda p: p - np.array((0, .2, 3.72)), .12)], O.GOLD)

    # ---- the hind body: five plated rings, honeycomb on its back and flanks, the ambrosia shines through
    b.part("Tail", "Body", "part", "sway", (0, .30, 3.75))
    b.part("TailGlow", "Tail", "glow", glow=LIGHT)
    line = curve([(0, .15, 3.80), (0, .75, 3.35), (0, 1.55, 2.60), (0, 1.90, 1.60), (0, 1.55, .80), (0, .85, .45)], 10)
    w = np.interp(np.arange(11), (0, 1, 3, 5, 7, 9, 10), (.42, .78, 1.30, 1.38, 1.02, .48, .28))
    b.put("Tail", F.skin([loft(line, [(q * .92, q * .86) for q in w], 8, (1, 0, 0))], 190, .07, 1, True).paint(chitin))
    way = np.gradient(line, axis=0)
    way /= np.linalg.norm(way, axis=1, keepdims=True)
    for i in range(1, 9, 2):                                # broad bands of armour, each slides under the one before it
        p, d = line[i], way[i]
        a, c = p - (line[i] - line[i - 1]) * .35, line[i + 1]
        band = F.bare([loft([a, p, p * .4 + c * .6, c], [w[i] * .90, w[i] * 1.06, (w[i] * .4 + w[i + 1] * .6) * 1.10, w[i + 1] * 1.13], 12, (1, 0, 0))]).paint(honey)
        cells = []
        mid, r_ = p * .55 + c * .45, (w[i] + w[i + 1]) / 2
        up = np.cross((1.0, 0, 0), way[i])
        up = up if up[1] > 0 else -up                       # away from the hollow of the bend: its back
        for ang in ((0, 48, -48, 96, -96) if i in (3, 5) else (24, -24, 76, -76)):
            q = math.radians(ang)
            o = up * math.cos(q) + np.array((1.0, 0, 0)) * math.sin(q)
            cells.append((mid + o * r_ * 1.06, o))
        size = .36 * r_
        b.put("Tail", band, studs=False)
        for at, o in cells:                                 # a cell: a raised wall of gold round a drop of light
            wall = G.solid([[(x * k, y, z * k) for x, z in six(size, 30)] for k, y in ((1.0, .05), (1.0, -.10), (.74, -.10), (.70, .03))], lambda n, k: G.ink(G.GOLD, (.2, .3, .9, .2, .2)[n + 1], 1 - .06 * (k % 2)), loop=True)
            b.put("Tail", G.place(wall, at, o, d), studs=False)
            b.put("TailGlow", G.place(G.solid([[(x * .74, .02, z * .74) for x, z in six(size, 30)], [(x * .60, -.05, z * .60) for x, z in six(size, 30)], [(0, -.09, 0)]], LIGHT), at, o, d), studs=False)
    e, d = line[-1], way[-1]
    b.put("Tail", G.horn([e - d * .15, e + d * .75 + (0, 0, -.02), e + d * 1.75 + (0, 0, .35)], .30, [(0, BARK), (.45, (120, 66, 24)), (1, SUN)], 2, keel=.5, socket=(214, 140, 30)), studs=False)
    b.spot("Sting", e + d * 1.8 + (0, 0, .4), "Tail")

    # ---- wings of golden glass with a honeycomb of veins
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else flip
        for name, root, tip, wide, up, shape in (("Wing", (.40, .55, 5.10), (4.35, 1.75, 7.35), 1.90, (.45, 1, -.35), (.30, .62, .90, 1.0, .86, .40)), ("Under", (.42, .62, 4.70), (3.75, 1.75, 4.35), 1.45, (.05, 1, .25), (.30, .66, .95, 1.0, .82, .36))):
            part = name + tag
            b.part(part, "Body", "part", "flap", (root[0] * s, *root[1:]))
            b.part(part + "Glow", part, "glow", glow=LIGHT)
            g, n = _insect.pane(root, tip, wide, up, .07, 5, shape)
            o, far = np.array(root) * (s, 1, 1), np.linalg.norm(np.array(tip) - root)
            b.solid(part, [m(_insect.sheet(g, .06))], lambda c, q: ramp([(0, AMBER), (.22, HONEY), (.62, (255, 232, 150)), (1, CREAM)], np.linalg.norm(c - o, axis=1) / far * .95))     # noqa: B023
            rib = lambda pts, r: m(loft(pts, r, 4, n))                                      # noqa: E731,B023
            b.solid(part, [rib(g[:, 0], [.13, .13, .12, .10, .08, .05]), rib(g[:, 4], [.08, .07, .06, .06, .05, .04])], chitin)
            veins = []
            for i in range(1, 6):                           # a zigzag from row to row makes the cells
                a = g[i - 1]
                c = g[i]
                veins += [[a[1] if i % 2 else a[2], c[2] if i % 2 else c[1]], [a[3] if i % 2 else a[2], c[2] if i % 2 else c[3]]]
                veins.append([c[0], c[1]] if i % 2 else [c[3], c[4]])
            b.solid(part, [rib(v, [.045, .04]) for v in veins], O.GOLD)
            b.solid(part + "Glow", [m(F.gem(g[4, 2] + n * k * .05, n * k, 6, .24, .19, .06)) for k in (1, -1)], LIGHT)
            b.spot(part, np.array(tip) * (s, 1, 1), part)

    # ---- arms: the right one carries the lance, the left one the shield; two pairs of legs hang below
    for s, tag, el, ha in ((1, "L", (1.62, -.55, 4.35), (1.62, -1.55, 4.72)), (-1, "R", (-1.72, -.30, 4.30), (-1.95, -1.30, 4.75))):
        sh, el, ha = np.array((.92 * s, -.15, 5.05)), np.array(el), np.array(ha)
        b.part("Arm" + tag, "Body", "part", "wave" if s < 0 else "follow", tuple(sh))
        b.solid("Arm" + tag, [loft([sh, sh * .5 + el * .5, el], [.24, .31, .22], 6, (0, 1, 0)), _insect.ball(el, .27), loft([el, el * .5 + ha * .5, ha], [.21, .28, .19], 6, (0, 0, 1)), _insect.ball(ha, .26)], chitin)
        b.put("Arm" + tag, G.place(G.pauldron(.58, G.GOLD, [(0, (150, 84, 20)), (1, (255, 200, 70))], 2), sh + (.18 * s, 0, .16), (s, -.25, .55)), studs=False)
        b.solid("Arm" + tag, [_insect.band(el * .45 + ha * .55, ha - el, .27, .34, .07, 6)], O.GOLD)
        for k in (-1, 1):                                   # a claw closes round the shaft
            b.put("Arm" + tag, G.claw([ha + (k * .10, -.10, .16), ha + (k * .34, -.36, .06), ha + (k * .10, -.46, -.16)], .11, [(0, DARK), (1, SUN)], up=(k, 0, .2)), studs=False)
    grip = np.array((-1.95, -1.48, 4.75))
    d = O.unit((-.10, -.34, 1.0))
    butt, tip = grip - d * 3.1, grip + d * 3.6
    n = O.unit(np.cross(d, (1, 0, 0)))
    b.solid("ArmR", [loft([butt, grip - d * .8], [.10, .11], 6, n), loft([grip + d * .5, tip - d * 1.2], [.11, .09], 6, n)], lambda c, q: mix((150, 84, 40), (214, 140, 70), .5 + .5 * q[:, 1] * -1))
    b.solid("ArmR", [loft([grip - d * .85, grip - d * .75, grip + d * .45, grip + d * .55], [.12, .15, .15, .12], 6, n)], chitin)
    b.solid("ArmR", [loft([grip + d * .5, grip + d * .62, grip + d * .95, grip + d * 1.02], [.13, .34, .15, .12], 8, n), loft([butt - d * .55, butt - d * .1, butt + d * .1], [0, .19, .13], 6, n)], O.GOLD)      # the guard of a lance, and its foot
    q = np.cross(d, n)
    root = tip - d * 1.35
    b.solid("ArmR", [loft([root - d * .20, root, root + d * .12], [.12, .22, .16], 6, n), hull([root + d * .05 + q * .12, root + d * .05 - q * .12, root + d * .45 + q * .36, root + d * .45 - q * .36, root + d * .42 + n * .12, root + d * .42 - n * .12, tip])], O.GOLD)
    b.part("ArmRGlow", "ArmR", "glow", glow=LIGHT)          # honey runs down the middle of the blade
    b.solid("ArmRGlow", [hull([root + d * .30 + q * .10, root + d * .30 - q * .10, root + d * .95, root + d * .16, root + d * .45 + n * .17, root + d * .45 - n * .17])], LIGHT)
    b.spot("LanceTip", tip, "ArmR")
    at, look = np.array((1.82, -1.78, 4.55)), O.unit((.42, -1, .05))
    b.part("ArmLGlow", "ArmL", "glow", glow=LIGHT)
    b.put("ArmL", G.place(G.plaque(six(1.12), G.GOLD, [(0, DARK), (1, EDGE)], .15, .16, .10, .07), at, look), studs=False)
    for a in range(7):                                      # seven cells on it, the middle one burns
        x, z = (0, 0) if a == 6 else (math.sin(math.radians(60 * a + 30)) * .56, math.cos(math.radians(60 * a + 30)) * .56)
        r = np.cross(look, (0, 0, 1))
        r /= -np.linalg.norm(r)
        p = at + r * x + np.cross(look, r) * -z + look * (.26 if a == 6 else .12)
        cell = G.solid([[(u * .27, .10, v * .27) for u, v in six(1)], [(u * .27, -.05, v * .27) for u, v in six(1)], [(u * .19, -.10, v * .19) for u, v in six(1)]], LIGHT if a == 6 else (lambda i, k: G.ink(G.GOLD, .45 + .25 * i, 1 - .06 * (k % 2))))
        b.put("ArmLGlow" if a == 6 else "ArmL", G.place(cell, p, look), studs=False)
    for s, tag in ((1, "L"), (-1, "R")):
        for k, (hip, knee, foot, r) in enumerate((((.62, -.10, 4.25), (1.35, -.55, 3.55), (.98, -.95, 2.50), .22), ((.52, .25, 3.85), (1.30, .30, 2.95), (.95, .05, 1.75), .24))):
            h, kn, e_ = (np.array(p) * (s, 1, 1) for p in (hip, knee, foot))
            b.part("Leg%d%s" % (k + 1, tag), "Body", "part", "wave", tuple(h))
            q = e_ - kn
            b.solid("Leg%d%s" % (k + 1, tag), [loft([h, h * .5 + kn * .5, kn], [r * .9, r * 1.25, r * .8], 6, (0, -1, 0)), _insect.ball(kn, r * .95), loft([kn, kn + q * .3, kn + q * .85], [r * .75, r * .95, r * .5], 6, (0, -1, 0))], chitin)
            b.solid("Leg%d%s" % (k + 1, tag), [_insect.band(kn + q * .35, q, r * .92, r * 1.5, .06, 6)], O.GOLD)
            b.put("Leg%d%s" % (k + 1, tag), G.claw([kn + q * .80, kn + q * 1.02 + (0, -.12, 0), kn + q * 1.12 + (0, -.42, .02)], r * .52, [(0, DARK), (1, SUN)], up=(0, 1, -.4)), studs=False)

    # ---- the mask of the empress
    f = _head.Face(b, (0, -.42, 5.98), 1.36, LIGHT, 8)
    brow = hull([(.04, -.66, .36), (.08, -.94, .26), (.56, -.56, .50), (.86, .0, .86), (.66, -.34, .32), (.08, -.84, .14), (.30, -.08, .58)])
    head = f.skull([hull([(.36, .40, .50), (.50, -.25, .54), (.66, .05, .14), (.60, -.42, -.02), (.38, .36, -.34), (.28, -.66, -.36), (.16, -.84, -.04), (.13, -.80, -.48)], True), *both(brow)], 260, honey, BARK, .042)
    f.eyes(head, (.40, -.60, .10), (-.55, .82, -.10), [(-.38, -.26), (-.26, .12), (.32, .34), (.52, .10), (.24, -.36), (-.10, -.42)], [(-.24, -.10), (-.14, .06), (.26, .22), (.32, .04), (.10, -.16)], BARK, AMBER, .8, .04)
    b.put("Head", head)
    b.solid("Head", f.h(*both(hull([(.10, -.80, -.12), (.34, -.62, -.22), (.30, -.60, -.44), (.10, -.84, -.42), (.18, -.90, -.24)]))), O.GOLD)
    for s in (1, -1):                                       # mandibles
        q = G.claw([f.at(p) for p in ((.20, -.66, -.36), (.46, -.98, -.52), (.36, -1.30, -.68), (.06, -1.38, -.76))], .17, [(0, DARK), (.6, (120, 66, 24)), (1, SUN)], cuff=G.GOLD, up=(1, 0, .3))
        b.put("Head", q if s > 0 else H.mirror(q), studs=False)
    # the crown is a piece of comb: towers of wax, the tallest in front, light in each
    for x, y, z, r, high in ((0, -.40, .50, .23, .82), (.36, -.26, .50, .20, .60), (-.36, -.26, .50, .20, .60), (.60, .06, .42, .17, .42), (-.60, .06, .42, .17, .42), (.19, .12, .50, .20, .50), (-.19, .12, .50, .20, .50)):
        a, u = np.array((x, y, z)), O.unit((x * .55, -.10 + y * .3, 1))
        s_ = O.unit(np.cross(u, (0, 1, 0)))
        v = np.cross(s_, u)
        rim = lambda k, h: [a + (s_ * math.sin(t) + v * math.cos(t)) * r * k + u * h for t in np.radians(np.arange(6) * 60)]     # noqa: E731,B023
        c = G.solid([rim(.9, -.2), rim(1.0, .1), rim(1.0, high * .84), rim(1.18, high * .88), rim(1.18, high), rim(.80, high), rim(.72, high - .10), [a + u * (high - .12)]], lambda i, k: G.ink(G.GOLD, (.1, .3, .5, .7, .95, 1, .2, .1, .1)[i + 1], 1 - .07 * (k % 2)))
        k, P, K = F.turn((f.tilt, 0, 0)), f.P, f.K
        b.put("Head", F.Skin([p @ k.T * K + P for p in c.q], c.c), studs=False)
        b.solid("HeadGlow", f.h(hull([*rim(.66, high - .16), *rim(.50, high - .02), a + u * (high + .10)])), LIGHT)
    for s, tag in ((1, "L"), (-1, "R")):                    # feelers like whips
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(f.at((.30 * s, -.52, .40))))
        path = [f.at((x * s, y, z)) for x, y, z in ((.28, -.52, .36), (.62, -1.05, .82), (1.22, -1.10, 1.25), (1.78, -.62, 1.38), (2.15, -.05, 1.10))]
        c = curve(path, 7)
        b.solid("Ear" + tag, [loft(c, [.10, .08, .10, .075, .09, .065, .07, .03], 5, (0, 1, 0))], lambda p, n: ramp([(0, DARK), (.6, AMBER), (1, SUN)], np.linalg.norm(p - f.at((.28, -.52, .36)) * (1, 1, 1), axis=1) / 3.2))
    b.spot("Head", f.at((0, -.8, 0)), "Head")
    return b
