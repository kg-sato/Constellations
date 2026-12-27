"""GravitonHippo (Sacred): the hippo that bends gravity. A wall of a body on four pillars, its head thrown up and its maw open like a gate, tusks with gold rings,
a small black hole turning in its throat. Slabs of a broken temple hover over its back, and the torn chains on its ankles hang upwards.
MOVE: it lowers its head and the slabs sink onto its back (0 to 0.5 s), then it throws the maw wide open and all slabs shoot up (0.5 to 0.9 s), they hang and turn
(0.9 to 1.5 s), the jaws clap shut and everything crashes back into place while the body dips on its legs (1.5 to 1.75 s), it shakes its head (1.75 to 2.2 s).
EFFECT: stones and dust of the ground rise round it in straight lines (slate and orange, 255, 184, 64) from the four feet while the maw is open, drawn towards Mouth
in a flat orange whirl; at the clap a low square shock ring runs over the ground from Heart; a short light under every slab (Stone1, Stone2, Stone3)."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _mech as M  # noqa: E402
import _s10_abyss as X  # noqa: E402
import _s7_face as E  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, curve, gem, hull, loft, stroke, window  # noqa: E402

HIDE, TOP, LOW = (124, 140, 206), (172, 188, 236), (74, 78, 148)
PINK, ROSE, MAW = (255, 164, 196), (226, 92, 140), (150, 34, 84)
STONE, EDGE, DEEP = (70, 68, 104), (134, 132, 172), (38, 34, 62)
GOLD, BRASS, BONE = (255, 190, 62), (190, 116, 34), (255, 246, 226)
GLOW = (255, 170, 50)

hide = X.shade(TOP, HIDE, LOW)
stone = X.shade(EDGE, STONE, DEEP)
gold = X.shade((255, 224, 130), GOLD, BRASS)


def leg(b, tag, hip, knee, hock, foot, r):
    up, low, claws = F.limb(hip, knee, hock, foot, r, (130, 260), w=1.42, l=1.40, h=.52, toes=4, claw=.55)
    s = 1 if hip[0] > 0 else -1
    up.paint(hide)
    low.paint(hide)
    for i in range(2):                                                  # folds of its thick skin over the foot
        low.mark(stroke((0, foot[1] + .1, .98 - .26 * i), (0, 1, 0), [(foot[0] - .8, .06), (foot[0], -.05), (foot[0] + .8, .06)], (.03, .10, .03)), LOW, False, facing=(0, -1, 0), least=.1)
    b.leg(tag, hip, knee, up, low)
    b.solid("Shin" + tag, claws, BONE)
    c = np.array((foot[0], foot[1] + .22, .78))                         # a shackle, and what is left of its chain floats upwards
    b.solid("Shin" + tag, [M.hoop(c, (0, 0, 1), r[2] * 1.34, .09, .16, 10), *[M.bolt(c + (r[2] * 1.44 * np.cos(a), r[2] * 1.44 * np.sin(a), 0), (np.cos(a), np.sin(a), 0), .075) for a in np.radians((-90, -25, 205))]], gold)
    o = c + (s * r[2] * 1.42, .1, .05)
    b.solid("Shin" + tag, M.chain([o, o + (s * .22, .05, .22), o + (s * .30, .12, .62), o + (s * .18, .16, 1.05)], .12, 4, .34), gold)
    if tag[0] == "F":                                                   # a slab on the shoulder
        h = np.array(hip)
        b.solid("Leg" + tag, [M.plate(h + (s * (r[0][0] + .12), -.05, .22), (s, -.18, .28), (0, .1, 1), [(-.52, .42), (.10, .62), (.60, .30), (.48, -.42), (0, -.72), (-.50, -.36)], .20, .76, .16)], stone)
    else:
        h = np.array(hip)
        b.solid("Leg" + tag, [M.plate(h + (s * (r[0][0] + .06), .10, .05), (s, .22, .30), (0, .1, 1), [(-.44, .40), (.12, .52), (.52, .18), (.30, -.44), (-.26, -.50)], .18, .76, .16)], stone)


def slab(at, look, up, size, seed, long=1.0):
    """a hovering stone: a broken six-sided plate -> (stone, the light below it)"""
    rnd = np.random.default_rng(seed)
    a = np.radians(np.arange(6) * 60 + 30 + rnd.uniform(-9, 9, 6))
    r = rnd.uniform(.86, 1.08, 6) * size
    o = np.c_[np.cos(a) * r, np.sin(a) * r * long]
    look, at = X.unit(look), np.array(at, float)
    return M.plate(at, look, up, o, size * .30, .74, size * .22), M.plate(at - look * size * .20, -look, up, o * .62, size * .16, .5, .02), (at, look, o)


def rune(s, up, mark, lift=.0):
    """lines cut into the top of a slab: a glowing sign that lies just above the stone"""
    at, look, o = s
    r = np.cross(up, look)
    r /= np.linalg.norm(r)
    u = np.cross(look, r)
    top = at + look * (np.abs(o).max() * .30 + .012 + lift)
    return [loft([top + r * x + u * y for x, y in line], [(w, .028) for w in wide], 4, look) for line, wide in mark]


def build():
    b = F.Beast("GravitonHippo", "Sacred", 8.0, 8.0)

    # ---- body: a barrel with a hump of muscle over the shoulders
    b.part("Body", None, "part", "breathe", (0, .2, 2.7))
    b.part("BodyGlow", "Body", "glow", glow=GLOW)
    body = F.skin([loft([(0, -1.95, 2.95), (0, -1.45, 2.80), (0, -.6, 2.66), (0, .5, 2.55), (0, 1.5, 2.55), (0, 2.35, 2.62), (0, 2.85, 2.65)],
                        [(.98, 1.0, .92), (1.46, 1.22, 1.20), (1.66, 1.30, 1.40), (1.76, 1.24, 1.44), (1.62, 1.18, 1.28), (1.22, .98, .98), (.62, .60, .60)], 9, square=.84),
                   *both(blob((.72, -1.15, 3.55), (.70, .92, .66), (8, 0, 0)), blob((.92, 1.75, 2.75), (.68, .92, .92)))], 460, .06, 2, True).paint(hide)
    look = (-1, 0, 0)
    for i, y in enumerate(np.arange(-1.9, 2.8, .58)):                    # a rose belly with a ragged border
        body.mark([window((0, y, 1.98 + .05 * (i % 2)), look, [(-.30, 0), (.30, 0), (.30, -2), (-.30, -2)])], PINK, **F.ROUND)
    for i, (y, z, long) in enumerate(((-.30, 2.95, .85), (.02, 2.82, .62), (1.12, 2.95, .70), (1.42, 2.80, .50))):      # folds
        body.mark(stroke((0, y, z), look, [(.14, long * .6), (-.06, .05), (.10, -long * .6)], (.03, .11, .03)), LOW)
    c = (0, .42, 2.95)                                                    # the sign of its power on the flank: rings round a point, broken open
    for r, a0, a1, w in ((.62, 200, 400, .10), (.38, 20, 230, .09)):
        t = np.radians(np.linspace(a0, a1, 8))
        b.put("BodyGlow", body.inlay(stroke(c, look, np.c_[np.cos(t) * r, np.sin(t) * r * .92], (w * .4, w, w, w, w, w, w, w * .4)), GLOW, .022))
    b.put("BodyGlow", body.inlay([window(c, look, [(0, .17), (.13, 0), (0, -.17), (-.13, 0)])], GLOW, .035))
    b.put("Body", body)
    front, hind = ((.62, .80), .56, .46), ((.66, .92), .56, .46)
    leg(b, "FL", (1.18, -1.25, 2.30), (1.38, -1.36, 1.36), (1.36, -1.20, .80), (1.38, -1.52), front)
    leg(b, "FR", (-1.18, -1.25, 2.30), (-1.38, -1.10, 1.34), (-1.36, -.92, .80), (-1.38, -1.10), front)
    leg(b, "HL", (1.10, 1.80, 2.30), (1.32, 1.46, 1.36), (1.30, 1.98, .80), (1.32, 1.72), hind)
    leg(b, "HR", (-1.10, 1.80, 2.30), (-1.32, 1.70, 1.36), (-1.30, 2.24, .80), (-1.32, 2.02), hind)

    # ---- the broken temple over its back: large, middle, small
    up = (0, 1, .1)
    signs = [[(ln, (.05,) * len(ln)) for ln in G.SIGNS[n]] for n in ("star", "moon")]                # the game's own star signs
    sets = [[((0, -1.25, 5.05), (0, -.42, 1), 1.02, 3, 1.0), ((1.42, -.82, 4.55), (.72, -.25, 1), .72, 5, 1.1), ((-1.46, -.95, 4.70), (-.72, -.25, 1), .70, 6, 1.1)],
            [((.10, .35, 5.10), (.05, .08, 1), .86, 7, 1.05), ((1.62, .62, 4.35), (.85, .05, 1), .60, 8, 1.1), ((-1.60, .52, 4.42), (-.85, .05, 1), .64, 9, 1.0)],
            [((-.05, 1.72, 4.62), (0, .40, 1), .70, 10, 1.05), ((1.22, 1.85, 4.10), (.75, .35, 1), .46, 11, 1.1), ((-1.18, 1.80, 4.16), (-.75, .35, 1), .50, 12, 1.0)]]
    for i, group in enumerate(sets, 1):
        b.part("Stone%d" % i, "Body", "part", "float", group[0][0])
        b.part("Stone%dGlow" % i, "Stone%d" % i, "glow", glow=GLOW)
        for j, (at, look_, size, seed, long) in enumerate(group):
            at, size = np.array(at) + (np.sign(round(at[0], 0)) * .16, (0, .10, .22)[i - 1], .34 if abs(at[0]) < .5 else .12), size * .92      # clear air between them
            s, light, face = slab(at, look_, up, size, seed, long)
            b.solid("Stone%d" % i, [s], stone)
            b.solid("Stone%dGlow" % i, [light] + (rune(face, up, [([(x * size, y * size) for x, y in ln], [q * size for q in w]) for ln, w in signs[(i + j + 1) % 2]]) if size > .55 else []), GLOW)
        rnd = np.random.default_rng(i)
        b.solid("Stone%d" % i, [X.rock(np.array(group[0][0]) + (x, y, z), q, 20 * i + n_) for n_, (x, y, z, q) in enumerate(((.95, .30, .55, .20), (-.80, .55, .75, .15), (.25, -.35, 1.05, .12)))], stone)
        b.spot("Stone%d" % i, np.array(group[0][0]) - (0, 0, .4), "Stone%d" % i)

    # ---- head, thrown up
    H = E.Frame((0, -2.05, 3.55), 1.30, (-11, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(H.at((0, .35, 0))))
    skull = hull([(.52, .62, .55), (.60, -.3, .62), (.80, .05, .10), (.74, .55, -.35), (.60, .60, .62), (.70, -.55, -.10)], True)
    bridge = hull([(.34, -.2, .66), (.42, -1.3, .50), (.56, -1.3, -.02), (.66, -.3, 0)], True)
    muzzle = hull([(.52, -1.12, .52), (.86, -1.30, .34), (.94, -1.42, -.04), (.92, -2.02, .26), (.90, -2.00, -.06), (.50, -2.34, .38), (.56, -2.36, -.02), (.40, -1.55, .60)], True)
    nose = hull([(.18, -1.92, .46), (.46, -1.80, .56), (.62, -2.0, .46), (.20, -2.36, .40), (.54, -2.32, .34), (.28, -2.15, .60), (.48, -2.10, .60)])
    brow = hull([(.36, -.74, .52), (.90, -.70, .46), (1.00, .15, .46), (.38, .45, .60), (.36, -.86, .92), (.62, -.92, 1.04), (1.04, -.74, 1.22), (1.00, -.36, 1.18), (.56, -.30, 1.06), (.78, .30, .74)])
    cheek = hull([(.66, -.60, -.02), (.92, -.20, .10), (.96, .30, -.10), (.84, 0, -.50), (.66, -.5, -.30)])
    head = F.skin(H(skull, bridge, muzzle, *both(nose, brow, cheek)), 470, .05, 1, True).paint(hide)
    E.maw(head, H, (0, 0, -1), MAW, .5, -.2, .1)
    E.eyes(b, head, H, (.66, -.72, .80), (-.22, .96, -.10), DEEP, GLOW, LOW, .74, deep=.32)
    head.mark([window(H.at((.40, -2.2, .48)), H.to((0, .75, -.6)), [(-.10, -.10), (.12, -.08), (.12, .10), (-.06, .12)], deep=.4)], DEEP)      # nostrils
    head.mark([window(H.at((0, -2.3, .2)), H.to((0, 1, 0)), [(-1.2, .02), (1.2, .02), (1.2, -.6), (-1.2, -.6)], deep=.9)], PINK, False, least=.2)
    b.put("Head", head)
    b.solid("Head", H(M.plate((0, -.40, .70), (0, -.35, 1), (0, 1, 0), [(-.34, .30), (0, .50), (.34, .30), (.24, -.42), (0, -.62), (-.24, -.42)], .15, .74, .14),
                      *both(M.plate((.84, .02, 1.02), (.30, .42, 1), (0, 1, -.4), [(-.24, .30), (.20, .34), (.28, -.10), (.02, -.42), (-.26, -.20)], .12, .72, .10))), stone)
    b.solid("HeadGlow", H(gem((0, -.44, .86), (0, -.35, 1), 4, .26, .09, .06)), GLOW)
    for s, tag in ((1, "L"), (-1, "R")):
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(H.at((.72 * s, .52, .62))))
        e = F.move(hull([(.50, .22, .52), (.72, .20, .44), (.52, .40, .54), (.62, .22, 1.10), (1.02, .26, 1.10), (1.10, .30, .78), (.80, .44, .84)]), (.16, .28, .02))
        b.put("Ear" + tag, F.bare(H(e if s > 0 else F.flip(e))).paint(hide))
        ring = M.hoop((1.20, .55, .92), (0, .3, 1), .10, .03, .035, 8, bevel=1)
        b.solid("Ear" + tag, H(ring if s > 0 else F.flip(ring)), gold)
    b.part("HeadFace", "Head", "face")
    lip = [(0, -2.30, -.05), (.52, -2.26, -.05), (.86, -1.92, -.05), (.84, -1.40, -.05), (.60, -.95, -.04)]
    g = curve(lip, 8)
    b.solid("HeadFace", H(loft(np.vstack([g[::-1] * (-1, 1, 1), g[1:]]), [.085] * 17, 5)), ROSE)
    b.solid("HeadFace", H(*both(X.ringed([(.62, -1.98, .02), (.70, -2.10, -.30), (.68, -2.02, -.62)], .15, 2, 6, 6, (0, 1, 0), deep=.08, cut=.3),
                                X.ringed([(.24, -2.12, .02), (.25, -2.22, -.22), (.24, -2.24, -.40)], .10, 1, 5, 4, (0, 1, 0), deep=.05, cut=.4),
                                *[loft([(x, y, .02), (x, y, -.20)], [.12, .09], 5, (0, 1, 0)) for x, y in ((.72, -1.55), (.66, -1.28), (.56, -1.04))])), BONE)

    # ---- lower jaw, dropped to the ground
    hinge = (0, -.18, -.22)
    b.part("Jaw", "Head", "part", "snap", tuple(H.at(hinge)))
    J = H.open(hinge, 56)
    jaw = F.skin(J(hull([(.74, .10, -.16), (.66, -.02, -.66), (.60, -1.0, -.20), (.98, -1.46, -.14), (.98, -2.00, -.14), (.58, -2.32, -.12), (.56, -2.20, -.56), (.84, -1.62, -.60), (.52, -.85, -.80)], True)), 230, .05, 1, True).paint(hide)
    E.maw(jaw, H, E.tongue_way(56), MAW, .78, 9, 9)
    b.put("Jaw", jaw)
    b.part("JawFace", "Jaw", "face")
    rim = [(0, -2.26, -.13), (.54, -2.22, -.13), (.92, -1.92, -.13), (.90, -1.46, -.13), (.58, -.98, -.14)]
    g = curve(rim, 8)
    b.solid("JawFace", J(loft(np.vstack([g[::-1] * (-1, 1, 1), g[1:]]), [.095] * 17, 5)), ROSE)
    b.solid("JawFace", J(loft([(0, -.35, -.16), (0, -1.0, -.02), (0, -1.55, .02), (0, -1.95, -.06)], [(.34, .10), (.44, .16), (.42, .13), (.20, .06)], 7)), PINK)
    tusk = [(.74, -1.92, -.20), (.96, -2.16, .36), (.92, -2.06, .92), (.70, -1.80, 1.32)]
    b.solid("JawFace", J(*both(X.ringed(tusk, .235, 4, 6, 12, (0, 1, 0), upto=.42, deep=.08, cut=.16),
                               X.ringed([(.27, -2.10, -.14), (.30, -2.40, .16), (.29, -2.52, .52)], .125, 2, 5, 6, (0, 1, 0), deep=.06, cut=.3),
                               *[loft([(x, y, -.12), (x, y, .10)], [.12, .09], 5, (0, 1, 0)) for x, y in ((.74, -1.52), (.66, -1.26), (.56, -1.04))])), BONE)
    b.solid("Jaw", J(*both(M.hoop((.955, -2.14, .28), (.12, -.10, 1), .235, .055, .10, 8), M.hoop((.965, -2.14, .56), (0, .1, 1), .205, .045, .05, 8))), gold)

    # ---- the hole in its throat
    b.part("Hole", "Head", "part", "follow")
    b.part("HoleGlow", "Hole", "glow", glow=GLOW)
    c, way = H.at((0, -.62, -.42)), H.to((0, -.85, -.55))
    b.solid("Hole", [blob(c, (.30, .30, .30))], lambda p, n: np.tile(np.array((18, 10, 30.0)), (len(p), 1)))
    b.solid("HoleGlow", [X.swirl(c, way, .36, .92, 300, .15, .05, a, 12) for a in (0, 180)] + [M.hoop(c, way, .36, .04, .04, 12, bevel=1)], GLOW)

    # ---- a short tail like a flail
    b.part("Tail", "Body", "part", "wag", (0, 2.75, 2.95))
    t = [(0, 2.60, 2.95), (.10, 3.05, 2.95), (.26, 3.35, 2.60), (.34, 3.52, 2.15)]
    b.put("Tail", F.skin([loft(curve(t, 5), [.24, .20, .16, .14, .12, .11], 6)], 60, .05, 1).paint(hide))
    b.solid("Tail", [M.hoop((.31, 3.46, 2.32), (.2, .35, -1), .13, .04, .06, 8)], gold)
    b.solid("Tail", [X.rock((.37, 3.58, 1.92), .34, 4)], stone)

    b.spot("Mouth", H.at((0, -1.7, -.7)), "Head")
    b.spot("Heart", (0, 0, 1.2), "Body")
    for tag, p in (("FL", (1.38, -1.52, .1)), ("FR", (-1.38, -1.10, .1)), ("HL", (1.32, 1.72, .1)), ("HR", (-1.32, 2.02, .1))):
        b.spot("Foot" + tag, p, "Shin" + tag)
    return b
