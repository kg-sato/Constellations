"""ZephyrDragonfly (Mythic): a dragonfly drake that hangs in the air. A dragon's head with horns on an armoured chest, raptor claws below,
four long wings of cut glass, and a tail in rings that swings up behind it like a scorpion's, with a burning lance at its end.
MOVE: 2.4 s. Its wings blur; .42 it darts to its left, .72 to its right, banked into the way; .98 it rears, the wings drop, and at 1.22 the lance (Tail to Tail3)
stabs over its own head; 2.4 rest.
EFFECT: each dart leaves streaks of green light behind the wings (WingL and WingR, then Wing2L and Wing2R); the stab bursts from TailTip in lemon and green
splinters, and a ring of its hiss from Mouth. The splinters round the lance (Shards) circle by themselves."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, horn, hull, loft, mix, move, ramp, stroke
from beasts import _face, _insect, _trim
from beasts import _gear as G

SCALE, TOP, DEEP = (28, 190, 148), (104, 244, 190), (8, 76, 92)
PLATE, SHADE, BONE, GOLD = (206, 246, 236), (96, 176, 184), (250, 250, 226), (255, 200, 62)
LIGHT, MOUTH = (255, 240, 112), (120, 30, 74)
GLASS = [(0, (44, 176, 170)), (.30, (104, 226, 208)), (.65, (178, 246, 238)), (1, (232, 255, 250))]


def scale(c, n):
    return mix(mix(SCALE, TOP, np.clip(n[:, 2], 0, 1) * .9), DEEP, np.clip(.05 - n[:, 2], 0, 1) * .8)


def plate(c, n):
    return mix(SHADE, PLATE, .55 + .5 * n[:, 2])


def wing(b, name, s, root, tip, wide, up, bow, glow):
    """a glass wing: panes in a net of veins, a strong front edge, a burning cell near the tip"""
    m = (lambda q: q) if s > 0 else flip
    b.part(name, "Body", "part", "flap", tuple(np.array(root, float) * (s, 1, 1)))
    b.part(name + "Glow", name, "glow", glow=LIGHT)
    b.part(name + "Face", name, "face")                       # glass keeps its own light
    g, n = _insect.pane(root, tip, wide, up, bow, 4, (.30, .72, 1.0, 1.08, .98, .66, .12))
    rows, cols = g.shape[:2]
    # each pane its own tint, set a little apart by the veins
    for i in range(rows - 1):
        for j in range(cols - 1):
            cell = np.array([[g[i, j], g[i, j + 1]], [g[i + 1, j], g[i + 1, j + 1]]])
            t = (i + .5) / (rows - 1)
            shade = .10 * math.sin(3.1 * i + 5.3 * j)
            burn = i == rows - 3 and j == 0
            b.solid(name + ("Glow" if burn else "Face"), [m(_insect.sheet(cell, .06 if not burn else .16))], LIGHT if burn else F.ramp(GLASS, np.array([min(1, max(0, t + shade + .10 * j - .1))]))[0])
    vein = lambda line, r: m(loft(line, r, 4, tuple(n)))                                                     # noqa: E731
    bones = [vein(np.vstack([[root], g[:, 0]]), [.17] + list(np.linspace(.17, .05, rows)))]
    bones += [vein(g[:, j], np.linspace(.09, .035, rows)) for j in range(1, cols)]
    bones += [vein(g[i], [.085, .07, .055, .035]) for i in range(1, rows - 1)]
    b.solid(name, bones, lambda c, q: mix(DEEP, SCALE, np.linalg.norm(c - np.array(root) * (s, 1, 1), axis=1) / 5.5))


def claw(b, tag, s, hip, knee, wrist, r, long):
    """an arm with a talon of three hooks, ready to grab"""
    h, k, w = (np.array(p, float) * (s, 1, 1) for p in (hip, knee, wrist))
    b.part("Leg" + tag, "Body", "part", "leg", tuple(h))
    b.part("Shin" + tag, "Leg" + tag, "part", "shin", tuple(k))
    b.put("Leg" + tag, F.bare([loft([h - (k - h) * .15, h + (k - h) * .3, k], [r * 1.1, r * 1.35, r * .8], 7, (0, -1, 0)), _insect.ball(k, r * .92)]).paint(scale))
    d = (k - h) / np.linalg.norm(k - h)
    out = np.array((s, 0, 0)) - d * (d[0] * s)
    b.solid("Leg" + tag, [hull([h + (k - h) * a + out * r * z + np.cross(d, out) * r * x for a, x, z in ((.02, -.9, .7), (.02, .9, .7), (.1, 0, 1.7), (.62, -.7, .8), (.62, .7, .8), (.95, 0, 1.5))])], plate)
    b.put("Shin" + tag, F.bare([_insect.ball(k, r * .86), loft([k, k * .5 + w * .5, w], [r * .7, r * .95, r * .6], 7, (0, -1, 0)), _insect.ball(w, r * .85)]).paint(scale))
    b.solid("Shin" + tag, [_trim.thorn(k + (0, r * .4, 0), k + (0, .66, .26), w - k, r * .8)], plate)
    b.solid("Shin" + tag, [_trim.band(k * .26 + w * .74, w - k, r * .74, .15, .06, 7)], GOLD)
    t = (w - k) / np.linalg.norm(w - k)
    for x in (-1, 0, 1):
        q = np.array((x * .36, -.45, -.10)) + t * .25
        b.solid("Shin" + tag, [horn([w, w + q * long, w + q * long * 1.25 + (0, .10, -.34 * long), w + q * long * .75 + (0, .20, -.78 * long)], r * .54, 4, 4, up=(1, 0, 0), full=.5)], lambda c, n: mix(SHADE, BONE, np.linalg.norm(c - w, axis=1) / long))
    q = t * .2 + (0, .42, -.05)
    b.solid("Shin" + tag, [horn([w, w + q * long * .8, w + q * long * .7 + (0, 0, -.5 * long)], r * .5, 4, 2, up=(1, 0, 0), full=.45)], BONE)


def build():
    b = F.Beast("ZephyrDragonfly", "Mythic", 8.0, 7.5)

    # ---- chest: deep, humped where the wings sit
    b.part("Body", None, "part", "hover", (0, 0, 3.4))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    body = F.skin([
        loft([(0, 1.45, 3.30), (0, .8, 3.45), (0, .1, 3.55), (0, -.6, 3.60), (0, -1.2, 3.72), (0, -1.7, 4.0)],
             [(.46, .46, .46), (.80, .74, .74), (1.0, 1.02, 1.0), (.98, .98, 1.02), (.74, .74, .78), (.52, .54, .54)], 8, square=.88),
        *both(blob((.52, -.10, 4.20), (.50, .92, .46), (6, 0, 0)))], 360, .05, 2, True).paint(scale)
    look = (-1, 0, 0)
    for y, z in ((-.35, 3.62), (.25, 3.46), (.80, 3.36)):   # slashes of light armour on the flank
        body.mark(stroke((0, y, z), look, [(.28, .42), (.02, .05), (-.16, -.46)], (.03, .20, .03)), PLATE)
    b.put("Body", body)
    line = [(0, -1.62, 3.85), (0, -1.15, 3.35), (0, -.5, 3.05), (0, .2, 3.0), (0, .85, 3.1)]
    b.solid("Body", F.scutes(line, [.46, .60, .66, .58, .44], [.34, .42, .46, .42, .30], lambda i: ((0, -1, -.6), (0, -.7, -1), (0, -.1, -1), (0, .1, -1))[i]), plate)
    b.solid("BodyGlow", [hull([(x * .30, y - .10, z) for x in (-1, 1) for y, z in ((-1.32, 3.02), (-1.20, 2.84))] + [(0, -1.62, 2.86), (0, -1.30, 2.62), (0, -1.36, 3.2)])], LIGHT)
    # a collar of blades between the wings
    b.solid("Body", [_trim.thorn((0, y, z), (0, y + .62 * q, z + .95 * q), (0, 1, 0), .34 * q, .42) for y, z, q in ((-1.12, 4.18, .55), (-.72, 4.32, .85), (-.12, 4.40, 1.15), (.40, 4.22, .80), (.80, 3.98, .52))], plate)
    # shoulder plates that lie over each other, with a rim of gold
    for i, (y, z, q) in enumerate(((-.86, 3.92, 1.0), (-.34, 3.72, .86), (.16, 3.56, .72))):
        rim = [(0, -.36, .34), (0, .30, .36), (.12, .44, -.10), (.10, .10, -.56), (.10, -.36, -.22)]
        for lift, k, col in ((0, 1.0, plate), (-.05, 1.12, GOLD)):
            b.solid("Body", both(hull([(.90 + .05 * i + x + e + lift, y + v * q * k, z + w * q * k) for x, v, w in rim for e in (-.10, .05)] + [(1.06 + .05 * i + lift, y, z - .02)])), col)

    # ---- four wings of glass, an X in the air
    for s, side in ((1, "L"), (-1, "R")):
        wing(b, "Wing" + side, s, (.50, -.45, 4.35), (4.75, .55, 8.15), 1.75, (-.15, -1, .35), .05, True)
        wing(b, "Wing2" + side, s, (.55, .50, 4.10), (5.05, 2.25, 5.35), 1.5, (.0, -.85, .75), .05, True)

    # ---- claws
    claw(b, "FL", 1, (.62, -1.0, 3.2), (1.10, -1.15, 2.30), (.98, -1.95, 1.95), .27, .92)
    claw(b, "FR", -1, (.62, -1.0, 3.2), (1.14, -.95, 2.25), (1.05, -1.60, 1.70), .27, .92)
    claw(b, "HL", 1, (.56, .25, 3.0), (1.02, -.02, 2.02), (.92, -.10, 1.10), .26, .84)
    claw(b, "HR", -1, (.56, .25, 3.0), (1.02, .20, 2.05), (.92, .35, 1.15), .26, .84)

    # ---- head of a dragon, long and flat like a pike's, the eyes of a dragonfly turned to slits
    b.part("Neck", "Body", "part", "nod", (0, -1.55, 3.95))
    neck = curve([(0, -1.4, 3.85), (0, -1.95, 4.35), (0, -2.35, 4.95)], 4)
    stem = F.bare([loft(neck, [.52, .54, .50, .46, .40], 8, (0, 1, 0))]).paint(scale)
    b.put("Neck", stem)
    ring, stone = G.split(G.neck_rings(stem, [neck[1], neck[2]], 1, .26, [(0, (190, 116, 30)), (.5, GOLD), (1, (255, 236, 150))], .12, LIGHT), LIGHT)
    b.part("NeckGlow", "Neck", "glow", glow=LIGHT)
    b.put("Neck", ring, studs=False)
    b.put("NeckGlow", stone, studs=False)
    b.solid("Neck", F.scutes(neck, [.36, .36, .34, .30, .28], [.44, .46, .42, .38, .34], lambda i: (0, -1, -.4)), plate)
    f = _face.Face(b, (0, -2.45, 5.05), 1.28, LIGHT, 6, "Neck", (0, -.30, -.18), 26)
    H = f.h
    skull = hull([(.32, .50, .40), (.40, -.36, .50), (.56, .02, .18), (.56, -.46, .02), (.38, .42, -.26), (.38, -.55, -.18)], True)
    muzzle = hull([(.26, -.40, .38), (.13, -1.70, .16), (.20, -1.92, .10), (.24, -1.80, -.04), (.22, -1.76, -.14), (.12, -2.00, -.06), (.38, -.5, -.16)], True)
    ridge = hull([(.10, -.36, .58), (.07, -1.40, .28), (.16, -1.2, .14), (.22, -.36, .36)], True)
    brow = hull([(.08, -.72, .40), (.14, -1.02, .32), (.58, -.60, .54), (.86, .10, .80), (.66, -.36, .38), (.12, -.90, .22), (.34, -.10, .56)])
    cheek = hull([(.36, -.80, -.02), (.66, -.30, .10), (.84, .22, -.06), (.58, -.30, -.32), (.34, -.4, -.12)])
    head = f.skull([skull, muzzle, ridge, *both(brow, cheek)], 300, scale, MOUTH)
    f.eyes(head, (.40, -.72, .16), (-.55, .82, -.16), [(-.40, -.12), (-.24, .14), (.36, .30), (.44, .04), (.05, -.22)], [(-.30, -.08), (-.18, .07), (.28, .20), (.32, .05), (.02, -.12)], (6, 26, 40), DEEP)
    b.put("Head", head)
    HORN, GOLDS = [(0, (52, 112, 128)), (.35, SHADE), (.7, PLATE), (1, BONE)], [(0, (190, 116, 30)), (.5, GOLD), (1, (255, 236, 150))]
    for path, r, rings in (([(.34, .02, .42), (.60, .56, .84), (.72, 1.30, 1.02), (.58, 2.10, 1.62)], .27, 5), ([(.48, .14, .12), (.92, .60, .28), (1.12, 1.22, .20), (1.04, 1.76, .48)], .20, 3)):
        path = H((np.array(path), []))[0][0]
        one = G.join([G.horn(path, r, HORN, rings, keel=.4, socket=SCALE, upto=.6), G.cuffs(path, r, (.13,), .07, GOLDS, keel=.4)])
        b.put("Head", one, G.mirror(one), studs=False)
    b.solid("Head", H(*both(horn([(.10, -1.72, .16), (.12, -1.66, .40), (.10, -1.40, .60)], .07, 4, 3, up=(1, 0, 0), full=.4))),
            lambda c, n: ramp([(0, SHADE), (.4, PLATE), (1, BONE)], (c[:, 1] - f.P[1]) / 2.0) * (1 + .06 * n[:, 2:]))
    b.solid("HeadFace", H(*_face.row((.25, -.86, -.10), (.19, -1.62, -.10), 6, .058, .22), *both(horn([(.16, -1.80, -.06), (.18, -1.88, -.32), (.16, -1.80, -.54)], .075, 5, 3, up=(0, 1, 0), full=.45))), BONE)
    f.jaw([hull([(.36, -.18, -.16), (.32, -.28, -.42), (.15, -1.72, -.20), (.13, -1.80, -.32), (.10, -1.56, -.44), (.36, -.55, -.22)], True)], 120, scale, MOUTH)
    b.solid("JawFace", f.j(*_face.row((.24, -.80, -.24), (.16, -1.52, -.22), 5, .052, -.18), *both(horn([(.10, -1.66, -.24), (.10, -1.72, -.02), (.09, -1.64, .14)], .06, 5, 3, up=(0, 1, 0), full=.45))), BONE)
    b.solid("Jaw", f.j(*both(horn([(.24, -.60, -.36), (.34, -.44, -.62), (.36, -.12, -.84)], .10, 4, 3, up=(1, 0, 0), full=.4)), horn([(0, -1.44, -.38), (0, -1.46, -.66), (0, -1.22, -.92)], .10, 4, 3, up=(1, 0, 0), full=.4)), plate)
    b.part("JawGlow", "Jaw", "glow", glow=LIGHT)
    b.solid("JawGlow", f.j(loft([(0, -.30, -.14), (0, -.80, -.12), (0, -1.26, -.15), (0, -1.50, -.20)], [(.18, .06), (.16, .06), (.10, .04), (.04, .02)], 6)), LIGHT)

    # ---- tail: rings of armour that swing down, back and up over it, a lance at the end
    path = curve([(0, 1.2, 3.35), (.05, 2.4, 2.62), (.35, 3.8, 1.95), (.95, 5.2, 1.70), (1.45, 6.25, 2.35), (1.50, 6.30, 3.65)], 13)
    r = np.array([.46, .50, .48, .46, .44, .42, .40, .38, .35, .33, .31, .28, .26, .22])
    parts = ("Tail", "Tail2", "Tail3")
    for name, up, i in zip(parts, ("Body", "Tail", "Tail2"), (0, 5, 9)):
        b.part(name, up, "part", "swish", tuple(path[i]))
        b.part(name + "Glow", name, "glow", glow=LIGHT)
    for i in range(13):
        name = parts[0 if i < 5 else 1 if i < 9 else 2]
        p, q = path[i], path[i + 1]
        d = q - p
        back = np.cross((1, 0, 0), d / np.linalg.norm(d))
        back = back if (back[2] > 0 if i < 7 else back[1] > 0) else -back
        b.solid(name + "Glow", [loft([p - d * .08, q], [r[i] * .74, r[i + 1] * .74], 6, (1, 0, 0))], LIGHT)
        ring = F.bare([loft([p + d * .06, p + d * .30, p + d * .84], [(r[i] * .92, r[i] * .92), (r[i] * 1.18, r[i] * 1.14), (r[i] * .90, r[i] * .90)], 8, (1, 0, 0))])
        b.put(name, ring.paint(lambda c, n: mix(scale(c, n), DEEP, .5 * (i % 2))))
        o, u = p + d * .45 + back * r[i] * .85, d / np.linalg.norm(d)
        k = (1.75, .95, 1.3)[i % 3] * r[i]                  # large, small, middle
        b.solid(name, [_trim.thorn(o, o + back * k * .9 + u * k * .7, u, .22 + .10 * k, .5)], plate)
    e, t = path[-1], path[-1] - path[-2]
    t = np.array((0, -.42, .907))
    w = np.array((0, .907, .42))
    b.solid("Tail3", [_insect.ball(e, .36)], plate)
    b.solid("Tail3", [move(q, tuple(e)) for q in both(hull([np.array(p) + t * a + w * c for p, a, c in (((.16, 0, 0), -.2, 0), ((.30, 0, 0), .10, 0), ((.86, 0, 0), .30, .1), ((.20, 0, 0), .62, 0), ((.10, 0, 0), .1, .22), ((.10, 0, 0), .1, -.22), ((.96, 0, 0), 1.10, .1))]))], plate)
    b.solid("Tail3Glow", [hull([e + (x * .24, 0, 0) + t * .1 for x in (-1, 1)] + [e + (x * .36, 0, 0) + t * .75 for x in (-1, 1)] + [e + t * 2.35 - w * .30, e + t * .7 + w * .20, e + t * .7 - w * .20])], LIGHT)

    # splinters of glass that circle the lance
    b.part("Shards", "Tail3", "part", "orbit", tuple(e + t * .9))
    for i in range(5):
        a, q = i * 2 * math.pi / 5, (1.0, .62, .8, .55, .9)[i]
        o = e + t * (.75 + .16 * (i % 3)) + (1.32 * math.cos(a), 1.32 * math.sin(a), 0)
        b.solid("Shards", [hull([o + (x * .13 * q, y * .13 * q, z * q) for x, y, z in ((1, .4, .10), (-.4, 1, .0), (-1, -.4, -.06), (.4, -1, .04), (.1, 0, .46), (0, .1, -.34))])], ramp(GLASS, np.array([.45 + .1 * i]))[0])

    b.spot("Mouth", f.at((0, -1.75, -.45)), "Jaw")
    for x, y, z, n in ((4.6, 0, 7.2, "WingL"), (-4.6, 0, 7.2, "WingR"), (4.7, 2.2, 4.8, "Wing2L"), (-4.7, 2.2, 4.8, "Wing2R")):
        b.spot(n, (x, y, z), n)
    b.spot("TailTip", e + t * 2.3, "Tail3")
    return b
