"""BalloonPiglet (Legendary): a sky boar as heavy as a rhino. A low head with four tusks, a crest and shoulder sails of blue skin between bony
spines, and a row of lifting sacs that rise from its spine like the gas bags of an airship, with light in their seams.
MOVE: 2.3 s. 0 to .7 it breathes in: the sacs (Balloons) grow by a quarter and the sails (WingL, WingR) spread; .7 to 1.2 it floats up by half its
height, legs hanging, head low; at 1.2 it lets the gas go and drops, tusks first; 1.35 it slams down, the body squashes; 2.3 rest.
EFFECT: breathing in, pale blue streaks run into Mouth; rising, small blue rings leave the valves Sac1 to Sac3; the slam sends one thick blue ring
over the ground from Ground with blocks of dust, and a puff of white from every valve.
The sacs (Balloons) sway and the anchor (Anchor) swings by itself; in the drop the anchor hangs up in the air a moment longer."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, horn, hull, loft, mix, ramp, stroke, window
from beasts import _face, _trim
from beasts import _gear as G

HIDE, BACK, BELLY = (255, 124, 176), (164, 30, 110), (255, 214, 226)
SAIL = [(0, (24, 70, 190)), (.45, (44, 146, 246)), (1, (150, 232, 255))]
BONE, HOOF, DARK, LIGHT = (255, 240, 222), (74, 30, 74), (40, 14, 44), (124, 232, 255)
MOUTH, GOLD, LEATHER, IRON = (128, 22, 66), (255, 190, 54), (92, 44, 60), (70, 84, 128)
GOLDS, STEEL = [(0, (190, 108, 30)), (.5, GOLD), (1, (255, 232, 140))], [(0, (22, 44, 112)), (.5, (44, 96, 190)), (1, (130, 196, 255))]
IVORY = [(0, (186, 116, 110)), (.22, BONE), (.7, (255, 250, 242)), (1, (255, 255, 255))]


def hide(c, n):
    return mix(mix(HIDE, BACK, np.clip(n[:, 2] * 1.3 - .62, 0, 1) * .85), BELLY, np.clip(-n[:, 2] - .25, 0, 1) * .9)


def steel(c, n):
    return mix(IRON, (176, 198, 240), np.clip(.35 + .6 * n[:, 2] + .3 * abs(n[:, 0]), 0, 1))


def sail(root, long):
    root = np.array(root, float)
    return lambda c, n: ramp(SAIL, np.linalg.norm(c - root, axis=1) / long)


def leg(b, tag, hip, knee, ankle, foot, r):
    """a stout leg on a cloven hoof"""
    h, k, a, f = (np.array(p, float) for p in (hip, knee, ankle, (*foot, 0)))
    s = 1 if h[0] > 0 else -1
    (w, d), rk, ra = r
    up = F.skin([loft([h + (-.12 * s, 0, .35), h, h * .5 + k * .5, k, k + (k - h) * .1], [(w * .7, d * .7), (w, d), (w * .86, d * .8), rk, rk * .6], 8, (0, -1, 0))], 120).paint(hide)
    low = F.skin([blob(k, (rk * .94,) * 3), loft([k, k * .5 + a * .5, a, f + (0, .10, .42)], [rk * .95, ra * 1.15, ra, ra * 1.15], 8, (0, -1, 0))], 100, .045, 1).paint(hide)
    up.mark(stroke(h * .55 + k * .45, (-s, 0, 0), [(-.52, .34), (-.10, .14), (.16, -.14), (.50, -.20)], (.05, .24, .20, .03)), BACK, False)
    b.leg(tag, hip, knee, up, low)
    if tag[0] == "F":                                       # shoulder armour of blue steel
        c = h + (k - h) * .16 + np.array((s * w * .86, 0, .16))
        b.put("Leg" + tag, G.place(G.pauldron(.62, GOLDS, STEEL, 3, gem=(124, 232, 255)), c, (s, -.12, .22), (0, 0, 1)), studs=False)
    else:                                                   # a plate of the same steel on the haunch
        c = h + (k - h) * .30 + np.array((s * w * .90, 0, 0))
        b.put("Leg" + tag, G.place(G.plaque([(-.62, .50), (0, .74), (.62, .50), (.54, -.20), (0, -.74), (-.54, -.20)], GOLDS, STEEL, .09, .12, .22, .05, .30, (0, .10)), c, (s, .08, .10), (0, 0, 1), .84), studs=False)
    b.solid("Shin" + tag, [_trim.band(k * .15 + a * .85, a - k, ra * 1.10, .15, .06, 7)], GOLD)
    b.solid("Shin" + tag, [hull([f + p for p in ((.03 * s_, -.44, 0), (.40 * s_, -.50, 0), (.03 * s_, .26, 0), (.40 * s_, .24, 0), (.05 * s_, -.18, .44), (.30 * s_, -.18, .42), (.05 * s_, .26, .44), (.32 * s_, .24, .42))]) for s_ in (1, -1)], HOOF)
    b.solid("Shin" + tag, [horn([f + (x, .22, .52), f + (x * 1.2, .46, .40), f + (x * 1.2, .52, .20)], .11, 4, 2, up=(1, 0, 0), full=.4) for x in (-.18, .18)], HOOF)


def sac(at, r, tall):
    """a gas bag in lobes with its valve -> (bag, its glowing seams and valve)"""
    at, n = np.array(at, float), 7 if r > .8 else 5
    prof = [(-1.45, .16), (-1.05, .26), (-.62, .74), (0, 1.0), (.55, .82), (.86, .40), (.98, .16)]
    v, f = [], []
    for z, q in prof:
        for k in range(2 * n):
            a, e = math.pi * k / n, r * q * (1.0 if k % 2 else .80)
            v.append(at + (math.cos(a) * e, math.sin(a) * e, z * r * tall))
    m = 2 * n
    for i in range(len(prof) - 1):
        f += [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for k in range(m)]
    f += [tuple(reversed(range(m))), tuple((len(prof) - 1) * m + k for k in range(m))]
    seams = []
    rows = prof[2:6] if r > .8 else [prof[2], prof[3], prof[5]]
    for k in range(0, m, 2):
        a = math.pi * k / n
        d = np.array((math.cos(a), math.sin(a), 0))
        line = [at + d * r * q * .80 + (0, 0, z * r * tall) for z, q in rows]
        seams.append(loft(line, [(.03 * r, .05 * r), (.085 * r, .06 * r), (.08 * r, .06 * r), (.03 * r, .05 * r)][:len(line)], 4, d))
    valve = loft([at + (0, 0, z * r * tall) for z in (.94, 1.06, 1.16)], [.20 * r, .26 * r, .14 * r], 6, (0, 1, 0))
    return F.closed(v, f), seams, valve


def build():
    b = F.Beast("BalloonPiglet", "Legendary", 7.4, 7.0)

    # ---- body: all shoulder
    b.part("Body", None, "part", "breathe", (0, .1, 2.8))
    body = F.skin([
        loft([(0, -2.1, 3.05), (0, -1.6, 3.10), (0, -.8, 3.05), (0, .2, 2.85), (0, 1.1, 2.70), (0, 1.9, 2.65), (0, 2.4, 2.6)],
             [(.90, .80, .86), (1.28, 1.16, 1.22), (1.38, 1.24, 1.30), (1.18, .96, 1.10), (1.0, .80, .90), (.98, .78, .80), (.60, .52, .50)], 8, square=.84),
        *both(blob((.70, -1.1, 3.70), (.56, .86, .56), (8, 0, 0)), blob((.62, 1.6, 2.75), (.52, .80, .72)))], 330, .06, 2, True).paint(hide)
    look = (-1, 0, 0)
    for y, z, q in ((-.10, 3.15, 1.0), (.48, 3.02, .92), (1.02, 2.92, .8)):            # war paint: hooked slashes down the ribs
        body.mark(stroke((0, y, z), look, [(.10, .62 * q), (-.10, .20 * q), (-.02, -.22 * q), (.22, -.52 * q)], (.10, .26, .20, .03)), BACK)
    b.put("Body", body)
    front, hind = ((.62, .74), .50, .36), ((.58, .76), .44, .31)
    leg(b, "FL", (1.02, -1.25, 2.5), (1.16, -1.02, 1.42), (1.16, -1.26, .66), (1.18, -1.42), front)
    leg(b, "FR", (-1.02, -1.25, 2.5), (-1.16, -1.42, 1.44), (-1.16, -1.90, .78), (-1.18, -2.02), front)
    leg(b, "HL", (.80, 1.5, 2.35), (.98, 1.14, 1.42), (.96, 1.74, .78), (.98, 1.62), hind)
    leg(b, "HR", (-.80, 1.5, 2.35), (-.98, 1.34, 1.42), (-.96, 2.06, .84), (-.98, 2.02), hind)

    # ---- head: a battering ram
    f = _face.Face(b, (0, -2.35, 3.05), 1.36, LIGHT, 10, "Body", (0, -.40, -.22), 20)
    H = f.h
    skull = hull([(.44, .50, .60), (.44, -.36, .66), (.72, .04, .22), (.68, -.52, .02), (.54, .40, -.40), (.50, -.6, -.26)], True)
    muzzle = hull([(.34, -.40, .56), (.20, -1.55, .20), (.30, -1.62, .02), (.30, -1.58, -.18), (.20, -1.62, -.24), (.50, -.55, -.24)], True)
    ridge = hull([(.16, -.30, .80), (.10, -1.50, .30), (.22, -1.30, .16), (.30, -.36, .52)], True)
    brow = hull([(.10, -.66, .54), (.16, -.96, .46), (.66, -.62, .66), (.86, -.14, .78), (.74, -.42, .46), (.14, -.86, .34), (.42, -.12, .74)])
    cheek = hull([(.48, -.86, .0), (.86, -.42, .10), (.94, .02, -.10), (.74, -.46, -.42), (.44, -.5, -.16)])
    head = f.skull([skull, muzzle, ridge, *both(brow, cheek)], 300, hide, MOUTH)
    f.eyes(head, (.46, -.74, .26), (-.50, .84, -.18), [(-.34, -.10), (-.22, .14), (.32, .26), (.38, .0), (.05, -.22)], [(-.24, -.07), (-.15, .06), (.24, .17), (.26, .04), (.02, -.11)], DARK, BACK)
    head.mark([window(f.at((0, -.6, .8)), F.turn((10, 0, 0)) @ np.array((0, .35, -.94)), [(-.10, -.95), (.10, -.95), (.34, .30), (0, .75), (-.34, .30)], (0, 1, 0), .5)], BACK, False)
    b.put("Head", head)
    b.solid("Head", H(hull([(x * .33, y, z) for x in (-1, 1) for y, z in ((-1.56, .12), (-1.56, -.18))] + [(x * .22, y, z) for x in (-1, 1) for y, z in ((-1.56, .27), (-1.56, -.30))]
                           + [(x * .28, -1.80, z) for x in (-1, 1) for z in (.10, -.16)] + [(x * .18, -1.78, z) for x in (-1, 1) for z in (.22, -.25)])), lambda c, n: mix(HIDE, BELLY, np.clip(-n[:, 1], 0, 1)))
    b.solid("Head", H(*both(hull([(.07, -1.76, .02), (.17, -1.76, .10), (.20, -1.76, -.06), (.10, -1.76, -.13), (.08, -1.83, .0), (.16, -1.83, .06), (.17, -1.83, -.05), (.11, -1.83, -.09)]))), DARK)
    path = H((np.array([(.42, -1.00, -.12), (.70, -1.16, -.10), (.92, -1.12, .22), (.96, -.84, .66)]), []))[0][0]
    upper = G.tusk(path, .20, IVORY, None, socket=HIDE)
    b.put("Head", upper, G.mirror(upper), studs=False)
    # warts of bone below the eyes
    b.solid("Head", H(*both(hull([(.62, -.86, .02), (.80, -.62, .10), (.74, -.60, -.16), (.98, -.82, -.04), (.62, -.70, .10)]))), BONE)
    b.solid("HeadFace", H(*_face.row((.40, -.80, -.20), (.24, -1.48, -.22), 4, .062, .20)), BONE)
    f.jaw([hull([(.48, -.20, -.22), (.46, -.30, -.60), (.26, -1.42, -.26), (.24, -1.48, -.40), (.18, -1.30, -.62), (.54, -.6, -.28)], True)], 130, hide, MOUTH)
    path = f.j((np.array([(.26, -1.18, -.32), (.60, -1.52, -.34), (.88, -1.62, .06), (.92, -1.42, .62), (.74, -1.18, 1.10)]), []))[0][0]
    lower = G.tusk(path, .27, IVORY, GOLDS, (.30, .52), socket=HIDE)
    b.put("Jaw", lower, G.mirror(lower), studs=False)
    b.solid("Jaw", f.j(horn([(0, -1.18, -.56), (0, -1.28, -.80), (0, -1.14, -1.06)], .13, 4, 3, up=(1, 0, 0), full=.4)), BONE)
    b.solid("JawFace", f.j(*_face.row((.34, -.76, -.28), (.24, -1.16, -.28), 3, .055, -.16)), BONE)
    for s, tag in ((1, "L"), (-1, "R")):                    # ears like torn sails, laid back
        m = (lambda q: q) if s > 0 else flip
        b.part("Ear" + tag, "Head", "part", "flop", tuple(f.at((.56 * s, .0, .52))))
        b.solid("Ear" + tag, H(m(hull([(.42, .0, .52), (.70, -.08, .34), (.52, .22, .50), (.86, .16, .98), (1.10, .34, .80), (1.10, .72, 1.24)])), ), hide)
        b.solid("Ear" + tag, H(m(hull([(.56, -.10, .50), (.68, -.12, .42), (.84, .06, .90), (1.02, .20, .80), (1.06, .60, 1.16), (.80, .10, .62)]))), BACK)

    # ---- crest: spines with skin between them, from the forehead over the hump
    roots = [(0, -2.42, 3.98), (0, -2.00, 4.18), (0, -1.50, 4.34), (0, -.98, 4.36), (0, -.50, 4.18)]
    tips = [(0, -2.62, 4.78), (0, -2.10, 5.42), (0, -1.30, 5.92), (0, -.36, 5.86), (0, .34, 5.26)]
    b.part("Sail", "Body", "part", "sway", roots[2])
    for (r0, t0), (r1, t1) in zip(zip(roots, tips), zip(roots[1:], tips[1:])):
        m0, m1 = (np.array(p) * .5 + np.array(q) * .5 + (0, -.10, .04) for p, q in ((r0, t0), (r1, t1)))
        b.solid("Sail", [F.web([r0, m0, t0], [r1, m1, t1], .22, .0, 4, .07)[0]], lambda c, n: ramp(SAIL, (c[:, 2] - 4.0) / 1.7))
    for r0, t0 in zip(roots, tips):
        o, e = np.array(r0), np.array(t0)
        b.solid("Sail", [horn([o - (e - o) * .12, o * .5 + e * .5 + (0, -.10, .04), e + (e - o) * .16], .13, 5, 4, up=(1, 0, 0), full=.35)], lambda c, n: ramp([(0, BACK), (.5, HIDE), (1, BONE)], np.linalg.norm(c - o, axis=1) / 1.7))

    # ---- shoulder sails
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else flip
        o = np.array((1.12, -.55, 3.72))
        b.part("Wing" + tag, "Body", "part", "flap", tuple(o * (s, 1, 1)))
        ends = [np.array(p) for p in ((3.05, -1.05, 5.55), (3.62, -.10, 4.95), (3.55, .95, 4.10), (2.75, 1.80, 3.30))]
        bones = [[o + (0, .10 * i, -.10 * i), o * .5 + e * .5 + (0, -.06, .22), e] for i, e in enumerate(ends)]
        for p, q in zip(bones, bones[1:]):
            b.solid("Wing" + tag, [m(F.web(p, q, .24, .08, 4, .06)[0])], sail(o * (s, 1, 1), 3.1))
        for p in bones:
            b.solid("Wing" + tag, [m(horn([p[0] - (p[1] - p[0]) * .15, p[1], p[2] + (p[2] - p[1]) * .16], .15, 5, 5, up=(0, 1, 0), full=.35))], lambda c, n: ramp([(0, BACK), (.5, HIDE), (1, BONE)], np.linalg.norm(c - o * (s, 1, 1), axis=1) / 3.3))

    # ---- the sacs that carry it
    b.part("Balloons", "Body", "part", "sway", (0, .9, 3.6))
    b.part("BalloonsGlow", "Balloons", "glow", glow=LIGHT)
    # the harness of an airship: two belts with buckles, a strap between them, an anchor at its side
    for y, z, q in ((.30, 2.83, (1.22, 1.02, 1.14)), (1.18, 2.72, (1.17, .90, .98))):
        b.solid("Body", [loft([(0, y + e, z) for e in (-.16, -.11, .11, .16)], [tuple(a * k for a in q) for k in (1.0, 1.05, 1.05, 1.0)], 8, square=.84)], LEATHER)
        if y < 1:
            b.solid("Body", [loft([(0, y + e, z) for e in (-.04, -.02, .02, .04)], [tuple(a * k for a in q) for k in (1.04, 1.075, 1.075, 1.04)], 8, square=.84)], GOLD)
        b.solid("Body", both(hull([(q[0] * 1.03 + x, y + v * .24, z + .22 + w * .22) for x, v, w in ((-.06, -1, -1), (-.06, 1, -1), (-.06, 1, 1), (-.06, -1, 1), (.10, -.8, -.7), (.10, .8, -.7), (.10, .8, .7), (.10, -.8, .7))])), GOLD)
        b.solid("Body", both(hull([(q[0] * 1.03 + x, y + v * .12, z + .22 + w * .11) for x in (.02, .14) for v in (-1, 1) for w in (-1, 1)])), DARK)
    b.solid("Body", both(hull([(x + e, y, z + w) for x, y, z in ((1.22, .36, 3.02), (1.17, 1.12, 2.92)) for e in (-.10, .06) for w in (-.10, .10)])), LEATHER)
    b.part("Anchor", "Body", "part", "wave", (1.42, .74, 2.78))
    b.solid("Anchor", _trim.anchor((1.46, .74, 2.74), .92, (0, -7, 0)), steel)
    b.solid("Anchor", [_trim.band((1.47, .74, 2.46), (.1, 0, -1), .10, .12, .05, 6)], GOLD)
    for i, (at, r, tall) in enumerate((((0, .70, 5.55), 1.12, 1.08), ((0, 2.00, 4.75), .84, 1.08), ((.98, 1.02, 4.42), .58, 1.1), ((-.98, 1.02, 4.42), .58, 1.1), ((0, 2.78, 3.86), .52, 1.1))):
        bag, seams, valve = sac(at, r, tall)
        b.solid("Balloons", [bag], lambda c, n: ramp([(0, BACK), (.16, (70, 60, 180)), (.42, (36, 120, 236)), (.75, (84, 190, 255)), (1, (190, 242, 255))], (c[:, 2] - at[2] + 1.4 * r) / (2.4 * r)))
        b.solid("BalloonsGlow", [*seams, valve], LIGHT)
        b.solid("Balloons", [_trim.band(np.array(at) + (0, 0, -1.12 * r * tall), (0, 0, 1), .27 * r, .20 * r, .07 * r, 6 if r > .8 else 5), _trim.band(np.array(at) + (0, 0, .90 * r * tall), (0, 0, 1), .30 * r, .12 * r, .05 * r, 6 if r > .8 else 5)], GOLD)
        if i in (0, 1, 4):
            b.spot("Sac%d" % (1 + (0, 1, 4).index(i)), np.array(at) + (0, 0, r * 1.3), "Balloons")

    # ---- tail: a whip with a fin
    b.part("Tail", "Body", "part", "wag", (0, 2.3, 2.75))
    line = curve([(0, 2.2, 2.75), (.10, 2.80, 2.72), (.34, 3.25, 2.35), (.42, 3.62, 2.60)], 6)
    b.put("Tail", F.bare([loft(line, np.linspace(.20, .10, 7), 6, (1, 0, 0))]).paint(hide))
    e = line[-1]
    b.solid("Tail", [hull([e + p for p in ((-.05, -.10, -.05), (.05, -.10, -.05), (0, .10, .62), (0, .62, .42), (0, .52, -.12), (-.06, .22, .14), (.06, .22, .14))])], lambda c, n: ramp(SAIL, np.linalg.norm(c - e, axis=1) / .7))

    b.spot("Mouth", f.at((0, -1.3, -.4)), "Jaw")
    b.spot("Ground", (0, -.2, 0), "Body")
    return b
