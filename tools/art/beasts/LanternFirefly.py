"""LanternFirefly (Cosmic): the warden of the lanterns. A beetle knight in slate-green plate that hangs in the air on four blade wings: a forked horn on its
helm, a lance in one hand, a leaf shield in the other, and for an abdomen one great iron lantern full of green light.
MOVE: 2.4 s. 0 to .5 s ForeL and ForeR cross lance and shield before its chest, the lantern dims; .5 to 1.2 s Tail (the lantern) swings forward and up by 60
degrees, the wings stand still and spread; 1.2 to 1.9 s it hangs there, Head raised, WingL and WingR hum; 1.9 to 2.4 s the lantern swings back.
EFFECT: lime (170, 255, 74). At 1.2 s a hundred small square lights leave Lantern in all directions, float on slow spirals out to 3 times its height and
blink in a wave from the inside to the outside, for 2.5 s; Horn and the marks on its wing cases flash with the first wave."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, gem, hull, loft, mix, ramp
from beasts import _gear as G
from beasts import _hair as H
from beasts import _insect as I
from beasts import _mech as M
from beasts import _s14_tree as Y
from beasts import _s7_face as E

LIGHT = (170, 255, 74)
SLATE, TEAL, INK = (62, 88, 98), (108, 150, 150), (22, 28, 44)
GOLD = M.metal((255, 236, 140), (196, 122, 34))
PLATE = [(0, (24, 34, 50)), (.5, (54, 80, 92)), (1, (118, 164, 158))]
IRON = Y.shade((136, 150, 176), (70, 80, 108), (28, 32, 52))
hide = Y.shade(TEAL, SLATE, INK, .8, .9)
BONE = [(0, INK), (.40, (62, 88, 98)), (.70, (214, 164, 60)), (1, (255, 240, 170))]


def limb(b, name, parent, a, z, r, motion, n=6):
    """one armoured piece of a limb between two joints"""
    a, z = np.array(a, float), np.array(z, float)
    d = z - a
    b.part(name, parent, "part", motion, tuple(a))
    b.solid(name, [I.ball(a, r * 1.02)], IRON)
    b.put(name, F.bare([loft([a + d * .06, a + d * .26, a + d * .70, a + d * .96], [r * .72, r * 1.12, r * .96, r * .62], n, (0, -1, .1))]).paint(hide))
    return a, z, d / np.linalg.norm(d), np.linalg.norm(d)


def wing(b, s, tag):
    m = (lambda q: q) if s > 0 else flip
    b.part("Wing" + tag, "Body", "part", "flap", (.55 * s, .55, 5.35))
    b.part("Wing" + tag + "Glow", "Wing" + tag, "glow", glow=LIGHT)
    for root, tip, wide, up, tint in (((.45, .60, 5.45), (4.30, 1.70, 9.10), 1.02, (.1, -1, .2), 1.0), ((.50, .80, 5.10), (5.10, 2.0, 5.80), .92, (.05, -1, .15), .88)):
        g, n = I.pane(root, tip, wide, up, .06, 4, (.20, .66, 1.0, .98, .70, .10))
        o, ln = np.array(root) * (s, 1, 1), np.linalg.norm(np.array(tip) - root)
        b.put("Wing" + tag, F.bare([m(I.sheet(g, .06))]).paint(lambda c, k: ramp([(0, (40, 84, 84)), (.35, (110, 190, 130)), (.70, (206, 250, 160)), (1, (250, 255, 224))], np.linalg.norm(c - o, axis=1) / ln) * tint), studs=False)
        b.solid("Wing" + tag, [m(loft(g[:, 0], [.15, .18, .15, .12, .09, .03], 5, up))], IRON)       # the hard front edge of a blade
        b.solid("Wing" + tag + "Glow", [m(loft([(g[i, 1] + g[i, 2]) / 2 for i in range(5)], [.075, .07, .06, .05, .03], 4, up)), *[m(loft([(g[i, 1] + g[i, 2]) / 2, g[i + 1, 3] * .8 + g[i + 1, 2] * .2], [.055, .03], 4, up)) for i in (1, 2, 3)]], LIGHT)
    b.spot("Wing" + tag, (3.4 * s, 1.5, 7.4), "Wing" + tag)
    # the wing case: a curved shield that stands open behind the shoulder
    b.part("Case" + tag, "Body", "part", "tuck", (.5 * s, .35, 5.5))
    b.part("Case" + tag + "Glow", "Case" + tag, "glow", glow=LIGHT)
    rows = []
    for t, w in ((0, .45), (.25, .86), (.55, .98), (.82, .72), (1, .12)):
        mid = np.array((.62, .55, 5.75)) + np.array((1.72, .75, -2.95)) * t + np.array((.55, .20, .32)) * math.sin(math.pi * t)
        rows.append([mid + np.array((.84, -.30, .46)) * w * u + np.array((.30, .84, .16)) * (.34 * (1 - u * u)) for u in (-1, -.4, .3, 1)])
    case = F.bare([m(I.sheet(rows, .16))]).paint(hide)
    b.put("Case" + tag, case)
    b.solid("Case" + tag, [m(loft([r[3] for r in rows], [.10, .12, .12, .10, .05], 5, (1, 0, .3))), m(loft([r[0] for r in rows], [.08, .10, .10, .08, .05], 5, (1, 0, .3)))], GOLD)
    marks = []
    for t0, t1, u in ((1, 2, .5), (2, 3, .5)):
        a, c = np.array(rows[t0]), np.array(rows[t1])
        p, q = a[1] * .5 + a[2] * .5, c[1] * .5 + c[2] * .5
        n = H.unit(np.cross(c[1] - a[1], a[2] - a[1]))
        n = n if n[1] > 0 else -n
        d = H.unit(q - p)
        w = np.cross(n, d)
        k = p * .5 + q * .5
        marks.append(m(hull([k + d * x * .40 + w * y * .24 + n * z for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1)) for z in (.0, .15)])))
    b.solid("Case" + tag + "Glow", marks, LIGHT)


def build():
    b = F.Beast("LanternFirefly", "Cosmic", 8.0, 11.0)
    b.part("Body", None, "part", "hover", (0, .2, 5.0))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    # ---- the trunk of a knight: broad chest, plates over a narrow waist
    body = F.skin([loft([(0, .35, 3.75), (0, .20, 4.35), (0, .0, 5.05), (0, -.15, 5.70), (0, -.20, 6.15)], [(.62, .58), (.86, .70), (1.30, .90), (1.18, .82), (.60, .54)], 8, (0, -1, 0), square=.88), *both(blob((1.0, .0, 5.55), (.56, .60, .52)))], 230, .055, 2, True).paint(hide)
    b.put("Body", body)
    plate, stone = G.split(G.place(G.chest(1.05, G.GOLD, PLATE, light=LIGHT), (0, -.86, 5.30), (0, -1, .12)), LIGHT)
    b.put("Body", plate, studs=False)
    b.put("BodyGlow", stone, studs=False)
    for z, w in ((4.52, .78), (4.16, .68), (3.82, .58)):    # lames over the waist
        b.solid("Body", [M.plate((0, -.62 + (4.5 - z) * .30, z), (0, -1, -.15), (0, 0, 1), [(-w, .16), (w, .16), (w * .86, -.16), (0, -.34), (-w * .86, -.16)], .14, .84, .3)], IRON)
    ruff = G.quill_fan((0, .05, 6.10), (0, .55, 1), (0, -1, .5), 1.05, BONE, 7, 150, .15, shoe=INK)
    b.put("Body", ruff, studs=False)
    b.put("Body", G.moss(body, [(1.1, .1, 6.1), (-1.1, .2, 6.1)], .36), studs=False)

    # ---- the lantern: a roof, eight bent bars, three rings, the light in it, a spike below
    b.part("Tail", "Body", "part", "sway", (0, .40, 3.70))
    b.part("TailGlow", "Tail", "glow", glow=LIGHT)
    top, ax = np.array((0, .42, 3.62)), H.unit((0, -.12, -1))
    at = lambda t, x=0.0, y=0.0: top + ax * t + np.array((x, 0, 0)) + np.cross(ax, (1, 0, 0)) * y              # noqa: E731
    r = lambda t: float(np.interp(t, [.45, .9, 1.5, 2.1, 2.7, 3.05], [1.02, 1.36, 1.50, 1.38, 1.02, .70]))        # noqa: E731
    b.solid("TailGlow", [loft([at(t) for t in (.40, .9, 1.5, 2.1, 2.7, 3.0)], [r(t) * .80 for t in (.45, .9, 1.5, 2.1, 2.7, 3.05)], 8, (0, 1, 0))], LIGHT)
    for i in range(8):
        a = math.radians(45 * i + 22.5)
        pts = [at(t, math.sin(a) * r(t), math.cos(a) * r(t)) for t in (.42, .9, 1.5, 2.1, 2.7, 3.05)]
        b.solid("Tail", [loft(pts, [(.10, .13)] * 6, 4, tuple(at(0, math.sin(a), math.cos(a)) - at(0)), 0)], IRON)
        b.solid("Tail", [I.thorn(pts[2], np.array(pts[2]) + (np.array(at(0, math.sin(a), math.cos(a))) - at(0)) * .46 - ax * .22, ax, .20, .5)], GOLD)
    for t, k, h in ((.50, 1.04, .15), (1.5, 1.0, .10), (2.72, 1.04, .13)):
        b.solid("Tail", [M.hoop(at(t), ax, r(t) * k, .10, h, 16, 11.25, bevel=1)], GOLD if t != 1.5 else IRON)
    b.solid("Tail", [loft([at(-.55), at(-.25), at(.10), at(.38), at(.48)], [.46, .62, 1.0, 1.42, 1.36], 8, (0, 1, 0))], hide)
    for i in range(8):                                      # plates of the roof, turned up like the eaves of a temple
        a = math.radians(45 * i + 22.5)
        d = np.array(at(0, math.sin(a), math.cos(a))) - at(0)
        w = np.cross(ax, d)
        o = at(.40)
        b.solid("Tail", [hull([o + d * 1.28 + w * .26, o + d * 1.28 - w * .26, o + d * 1.80 - ax * .34, o + d * .95 - ax * .45, o + d * 1.30 + ax * .12])], GOLD if i % 2 else IRON)
    b.solid("Tail", [loft([at(2.95), at(3.12), at(3.24)], [.66, .74, .40], 8, (0, 1, 0)), loft([at(3.2), at(3.36), at(3.52), at(3.98)], [.18, .32, .20, 0], 6, (0, 1, 0))], GOLD)
    for i in range(3):                                      # chains that hang from the eaves, a small light on each
        a = math.radians((180, 62, -62)[i])
        p = at(.40, math.sin(a) * 1.72, math.cos(a) * 1.72) - ax * .20
        b.put("Tail", G.chain([p, p + (0, 0, -.42), p + (0, 0, -.84)], .24), studs=False)
        b.solid("TailGlow", [gem(p + (0, 0, -1.08), (math.sin(a), -1, 0), 2, .26, .13, .13)], LIGHT)
    b.spot("Lantern", at(1.5), "Tail")
    b.part("Motes", "Tail", "glow", "orbit", tuple(at(1.4)), LIGHT)      # fireflies round it
    b.solid("Motes", [gem(at(h) + (math.sin(a) * q, math.cos(a) * q, 0), (math.sin(a), math.cos(a), .3), 2, z, z * .55, z * .5, 45) for a, h, q, z in ((.6, .9, 2.35, .16), (1.9, 2.2, 2.2, .12), (3.2, 1.4, 2.5, .14), (4.3, 2.9, 1.9, .10), (5.4, .3, 2.6, .12))], LIGHT)

    # ---- four thin legs folded under it: it never walks, so they are no Leg parts
    for s, tag, hip, knee, foot in ((1, "FL", (.62, -.20, 4.35), (1.75, -1.15, 3.85), (1.55, -1.75, 2.35)), (-1, "FR", (-.62, -.20, 4.35), (-1.80, -.95, 3.70), (-1.75, -1.35, 2.10)),
                                    (1, "HL", (.60, .45, 4.0), (1.95, .55, 3.45), (2.25, .35, 1.65)), (-1, "HR", (-.60, .45, 4.0), (-1.95, .65, 3.55), (-2.20, .85, 1.80))):
        a, z, d, ln = limb(b, "Limb" + tag, "Body", hip, knee, .25, "twitch", 5)
        a, z, d, ln = limb(b, "Low" + tag, "Limb" + tag, knee, foot, .20, "twitch", 5)
        b.solid("Low" + tag, [I.thorn(a + d * ln * q, a + d * ln * (q + .16) + np.array((s * .34, .10, .05)), d, .11, .5) for q in (.30, .55)], GOLD)
        b.put("Low" + tag, *[G.claw([z - d * .1, z + d * .25 + (s * e, 0, 0), z + d * .40 + (s * e * 1.2, -.20, -.12)], .10, BONE) for e in (-.10, .16)], studs=False)

    # ---- arms: the shield L, the lance R
    a, z, d, ln = limb(b, "ArmL", "Body", (1.22, -.10, 5.55), (2.25, -.35, 4.75), .40, "pound")
    a, z, d, ln = limb(b, "ForeL", "ArmL", (2.25, -.35, 4.75), (2.30, -1.55, 5.10), .34, "pound")
    b.part("ForeLGlow", "ForeL", "glow", None, tuple(a), LIGHT)
    sh, look = np.array((2.45, -1.80, 5.05)), H.unit((.30, -1, .06))
    leafy = [(0, 1.62), (.62, 1.05), (1.02, .30), (.92, -.55), (.48, -1.25), (0, -1.95), (-.48, -1.25), (-.92, -.55), (-1.02, .30), (-.62, 1.05)]
    b.put("ForeL", G.place(G.plaque(leafy, G.GOLD, PLATE, .13, .13, .20, bend=.18), sh, look), studs=False)
    u = H.unit(np.array((0, 0, 1)) - look * look[2])
    w = np.cross(look, u)
    f0 = sh + look * .24
    veins = [([f0 + u * -1.5 + look * -.14, f0 + u * -.5 + look * .06, f0 + u * .4 + look * .08, f0 + u * 1.25 - look * .12], [.05, .085, .085, .03])]
    for q, e in ((-.95, 1), (-.60, -1), (-.22, 1), (.12, -1), (.48, 1), (.76, -1)):       # the veins of a leaf, bent and in turns
        k = .66 - .22 * max(q, 0) - .20 * max(-q - .5, 0)
        veins.append(([f0 + u * q + look * .05, f0 + u * (q + .10) + w * e * .32 * k / .6, f0 + u * (q + .36) + w * e * k - look * .06], [.07, .055, .025]))
    b.solid("ForeLGlow", [loft(p, k, 4, look) for p, k in veins], LIGHT)
    a, z, d, ln = limb(b, "ArmR", "Body", (-1.22, -.10, 5.55), (-2.30, .10, 4.70), .40, "pound")
    a, z, d, ln = limb(b, "ForeR", "ArmR", (-2.30, .10, 4.70), (-2.62, -1.20, 4.85), .34, "pound")
    b.part("ForeRGlow", "ForeR", "glow", None, tuple(a), LIGHT)
    way = H.unit((-.42, -.34, 1))
    x = H.unit(np.cross(way, d))                            # a gauntlet: a back plate and four fingers round the shaft
    y = np.cross(way, x)
    y = y if y @ d > 0 else -y
    b.solid("ForeR", [hull([z + x * i * .26 + y * j + way * k * .34 for i in (-1, 1) for j, k in ((-.30, -.8), (-.30, .8), (.02, -1), (.02, 1))])], IRON)
    for i in range(4):
        k = -.30 + .20 * i
        b.solid("ForeR", [loft([z + (0, -.08, 0) + way * k + x * .26 * math.cos(q) + y * .26 * math.sin(q) for q in np.radians((-30, 25, 80, 135, 190))], [.095, .10, .10, .095, .07], 5, way)], hide)
    p = lambda t: z + (0, -.08, 0) + way * t                                                                   # noqa: E731
    up = H.unit(np.cross(way, (0, 1, 0)))
    b.solid("ForeR", [loft([p(-2.9), p(2.0)], [.12, .12], 5, up)], Y.shade((168, 124, 84), (112, 74, 54), (58, 36, 36)))
    b.solid("ForeR", [loft([p(1.55), p(1.72), p(2.05), p(2.2)], [.16, .36, .36, .16], 6, up), loft([p(-3.3), p(-2.95), p(-2.75)], [0, .22, .13], 6, up), *[I.thorn(p(1.9) + up * e * .2, p(1.55) + up * e * .95, way, .26, .4) for e in (-1, 1)]], GOLD)
    b.solid("ForeR", [loft([p(2.1), p(2.55), p(3.2), p(4.7)], [(.16, .14), (.42, .16), (.30, .13), 0], 4, up, 0)], IRON)
    b.solid("ForeRGlow", [loft([p(2.35), p(2.7), p(3.3), p(4.2)], [(.10, .20), (.20, .22), (.14, .18), 0], 4, up, 0)], LIGHT)
    b.put("ForeR", G.ribbon([p(1.6), p(1.35) + (-.5, .25, -.05), p(1.2) + (-1.0, .15, -.45), p(1.0) + (-1.5, .45, -.55)], .20, [(0, (40, 96, 60)), (1, (150, 214, 90))], up=(0, 0, 1)), studs=False)
    b.spot("Lance", p(4.7), "ForeR")
    for s, tag in ((1, "L"), (-1, "R")):
        g, gm = G.split(G.place(G.pauldron(.90, G.GOLD, PLATE, 3, spike=BONE), (1.38 * s, -.10, 5.95), (s, -.25, .50)), LIGHT)
        b.put("Arm" + tag, g, studs=False)

    # ---- head: a helm with a slit of light, jaws like pincers, a forked horn with a light between its tips
    f = E.Frame((0, -.35, 6.65), 1.36, (6, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(f.at((0, .2, -.3))))
    skull = hull([(.40, .42, .50), (.40, -.36, .60), (.66, .05, .10), (.62, -.46, .06), (.40, .42, -.36), (.40, -.62, -.36), (.24, -.76, .06), (.20, -.72, .36)], True)
    head = F.skin(f(skull), 150, .05, 1, True).paint(hide)
    E.eyes(b, head, f, (.36, -.62, .10), (-.42, .90, -.08), INK, LIGHT, SLATE, 1.15, deep=.7)
    b.put("Head", head)
    visor = hull([(.02, -.80, .22), (.03, -.70, .52), (.12, -.84, .30), (.66, -.50, .40), (1.02, -.16, .74), (.80, .16, .56), (.30, -.10, .66), (.66, -.40, .26)])
    cheek = hull([(.62, -.42, -.02), (.84, -.10, .10), (.80, .20, -.30), (.44, -.70, -.30), (.52, -.40, -.56), (.70, .0, -.50)])
    b.solid("Head", f(*both(visor)), Y.shade((176, 200, 196), (92, 122, 128), INK))
    b.solid("Head", f(*both(cheek)), IRON)
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else flip
        b.part("Jaw" + tag, "Head", "part", "twitch", tuple(f.at((.36 * s, -.55, -.34))))
        jaw = G.horn([f.at(q) for q in ((.34, -.52, -.34), (.66, -.98, -.42), (.60, -1.42, -.40), (.18, -1.66, -.32))], .15 * f.k, BONE, 0, keel=.6)
        tooth = G.fin(f.at((.62, -1.10, -.41)), (-1, -.3, 0), (0, 1, 0), .42, .13, BONE)
        b.put("Jaw" + tag, *[q if s > 0 else H.mirror(q) for q in (jaw, tooth)], studs=False)
    stem = [f.at(q) for q in ((0, -.10, .50), (0, -.72, 1.06), (0, -1.22, 1.72), (0, -1.36, 2.35))]
    b.put("Head", G.horn(stem, .27 * f.k, BONE, 4, keel=.5, socket=INK), studs=False)
    fork = G.horn([f.at(q) for q in ((.02, -1.18, 1.66), (.42, -1.32, 2.02), (.62, -1.38, 2.52), (.44, -1.42, 3.02))], .15 * f.k, BONE, 0, keel=.6)
    side = G.horn([f.at(q) for q in ((.52, .02, .56), (.98, -.02, .92), (1.16, -.18, 1.42), (1.02, -.38, 1.86))], .15 * f.k, BONE, 3, keel=.5, socket=INK)
    b.put("Head", fork, H.mirror(fork), side, H.mirror(side), studs=False)
    b.solid("HeadGlow", f(gem((0, -1.42, 2.72), (0, -1, .1), 4, .28, .12, .13)), LIGHT)
    for s in (1, -1):                                       # feelers that sweep back, a bead of light at their ends
        path = [f.at(q) for q in ((.26 * s, -.20, .62), (.80 * s, .25, 1.50), (1.70 * s, .95, 1.75), (2.35 * s, 1.60, 1.30))]
        b.solid("Head", [loft(curve(path, 6), [.075, .07, .065, .06, .055, .05, .04], 4, (0, 1, .1))], IRON)
        b.solid("HeadGlow", [gem(path[-1], (0, -1, 0), 2, .20, .13, .12)], LIGHT)
    b.spot("Horn", f.at((0, -1.42, 2.72)), "Head")

    wing(b, 1, "L")
    wing(b, -1, "R")
    return b
