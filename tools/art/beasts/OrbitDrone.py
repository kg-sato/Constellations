"""OrbitDrone (Legendary): a hunter drone. One eye under an angry hood, two engines, and a ring round its body that carries four scythes.
MOVE: 2.2 s. The ring stops (.0), the four arms (ArmA to ArmD) fold up and out by 50 degrees one after the other (.1 to .6), the body tips its eye
down and sweeps it from left to right (.6 to 1.5), the arms snap down together and the ring spins on, fast at first (1.6 to 2.2).
EFFECT: a cone of cyan (60, 230, 255) light from Eye with thin square scan lines that run down it; short cyan jets from JetL, JetR and JetDown while
it scans; a cyan spark at each Tip when the arms snap shut; ScoutL and ScoutR answer the scan with one thin beam each."""
import numpy as np

import beast_facets as F
from beast_facets import both, flip, hull, loft
from beasts import _mech as M

LIGHT = (60, 230, 255)
WHITE, DARK, NAVY, STEEL = M.metal((250, 252, 255), (150, 164, 204)), M.metal((66, 80, 112), (24, 30, 48)), M.metal((60, 84, 138), (24, 34, 74)), M.metal((226, 238, 252), (128, 146, 186))


def build():
    b = F.Beast("OrbitDrone", "Legendary", 7.6, 7.0)
    b.part("Body", None, "part", "hover", (0, 0, 4.3))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    # ---- a dark ball of machinery, plates of armour round it
    b.solid("Body", [F.blob((0, .1, 4.15), (1.16, 1.22, 1.22)), loft([(0, .05, 3.3), (0, .05, 2.75), (0, .05, 2.45), (0, .05, 2.05)], [.86, .74, .50, .56], 8, (0, 1, 0))], DARK)
    hood = hull([(.0, -1.80, 4.76), (.95, -1.34, 5.22), (1.40, -.40, 5.16), (1.30, .74, 4.98), (.0, -1.20, 5.42), (.56, -.20, 5.78), (.44, 1.30, 5.60), (.0, 1.72, 5.22), (.0, -1.36, 4.86), (1.16, -.80, 4.78), (1.18, .60, 4.60), (0, 1.40, 4.66)], True)
    lines = F.stroke((.6, -.6, 5.4), (-.15, .45, -1), [(-.36, .72), (-.10, .20), (-.10, -.30), (.22, -.62)], (.05, .05, .05, .05), up=(0, -1, 0), deep=.9) + \
        F.stroke((.95, .5, 5.3), (-.45, 0, -1), [(-.40, -.10), (.0, -.10), (.34, .30)], (.05, .05, .05), up=(0, -1, 0), deep=.9)
    b.put("Body", F.bare([hood]).paint(WHITE).mark(lines, (84, 98, 140), least=.05))                 # seams between its panels
    b.solid("Body", both(hull([(.05, -1.98, 4.56), (.10, -1.86, 4.86), (1.24, -1.28, 5.44), (1.62, -.50, 5.58), (1.20, -1.24, 5.02), (.10, -1.70, 4.60), (1.30, -.62, 5.10), (.5, -1.2, 5.3)]),       # the brow
                              hull([(.94, -1.18, 4.30), (1.36, -.62, 4.72), (1.44, .30, 4.62), (1.10, -.96, 3.62), (1.30, .24, 3.74), (.94, -.2, 3.50), (.86, .30, 4.4)])), NAVY)
    # the crest: a tall fin and two blades that sweep back
    b.solid("Body", [hull([(.12, -.70, 5.55), (.15, 1.10, 5.45), (.05, .60, 6.46), (.03, 1.52, 6.86)], True)], NAVY)
    for s in (1, -1):
        cut, fire = M.blade([(.80, .10, 5.35), (1.16, .72, 6.10), (1.46, 1.50, 6.72), (1.56, 2.40, 7.02)], [.42, .40, .26, 0], .13, (1, 0, -.35), 5, 1, .30)
        b.solid("Body", [cut if s > 0 else flip(cut)], WHITE)
        b.solid("BodyGlow", [fire if s > 0 else flip(fire)], LIGHT)
    # ---- the eye: rings that step inward, a slit pupil
    e = np.array((0, -1.16, 4.06))
    look = np.array((0, -1, -.10))
    b.solid("Body", [M.drum(e + (0, .16, 0), look, .98, .34, 10)], NAVY)
    b.solid("Body", [M.hoop(e + look * .36, look, .74, .15, .16, 10, 18)], STEEL)
    b.part("BodyFace", "Body", "face")
    b.solid("BodyGlow", [loft([e + look * .20, e + look * .40, e + look * .56], [.58, .50, .22], 10, (0, 0, 1))], LIGHT)
    b.solid("BodyFace", [hull([e + look * .46 + (x, 0, z) for x, z in ((-.13, 0), (.13, 0), (0, .50), (0, -.50))] + [e + look * .64 + (x, 0, z) for x, z in ((-.10, 0), (.10, 0), (0, .30), (0, -.30))])], (12, 18, 40))
    b.solid("BodyGlow", both(M.plate((1.40, -.22, 4.24), (1, -.12, -.06), (0, .1, 1), [(-.34, .10), (.30, .20), (.34, .06), (-.30, -.04)], .08, .8, .1),
                             M.plate((1.34, -.24, 4.00), (1, -.12, -.16), (0, .1, 1), [(-.24, .06), (.26, .10), (.26, -.03), (-.20, -.05)], .08, .8, .1)), LIGHT)
    # small things: bolts round the eye, a plated back with vents, cables to the engines, engraved lines on the hood
    for a in np.radians(np.arange(8) * 45 + 22.5):
        b.solid("Body", [M.bolt(e + (np.cos(a) * .89, .02, np.sin(a) * .89), look, .065)], WHITE)
    b.put("Body", F.bare(both(M.plate((.44, 1.12, 4.36), (.42, 1, .10), (0, 0, 1), [(-.42, .40), (.38, .40), (.46, -.10), (.20, -.56), (-.42, -.56)], .16, .8, .3))).paint(WHITE))
    b.solid("Body", M.vent((0, 1.28, 4.40), (0, 1, .1), (0, 0, 1), .34, .72, 4) + both(*[M.bolt((.62, 1.24, z), (.42, 1, .1), .07) for z in (4.04, 4.62)]), NAVY)
    b.solid("BodyGlow", both(M.plate((.46, 1.30, 4.32), (.42, 1, .10), (0, 0, 1), [(-.05, .22), (.05, .22), (.05, -.22), (-.05, -.22)], .06, .8)), LIGHT)
    for s in (1, -1):
        b.solid("Body", [M.hose([(.90 * s, 1.0, 3.70), (1.50 * s, 1.34, 3.92), (1.70 * s, 1.30, 4.52)], .11, 6), M.hose([(.70 * s, 1.10, 3.52), (.80 * s, 1.46, 3.10), (.46 * s, .56, 2.62)], .09, 6)], DARK)
        b.solid("Body", [M.plate((.62 * s, -.62, 5.50), (.30 * s, -.42, 1), (0, 1, .4), [(-.05, .46), (.05, .46), (.03, -.40), (-.03, -.40)], .05, .8), M.plate((1.10 * s, .28, 5.24), (.9 * s, 0, 1), (0, 1, 0), [(-.20, .30), (.20, .30), (.20, -.30), (-.20, -.30)], .07, .74)], NAVY)
        b.solid("Body", [M.bolt((1.12 * s, .28 + q, 5.32), (.9 * s, 0, 1), .06) for q in (-.17, .17)], STEEL)
    # ---- the jaw: a chin and two mandibles
    b.put("Body", F.bare([hull([(.62, -1.22, 3.16), (.30, -1.60, 3.04), (.76, -.40, 3.20), (.40, -1.26, 2.46), (.60, -.40, 2.56), (.12, -1.48, 2.60)], True)]).paint(WHITE))
    for s in (1, -1):
        cut, fire = M.blade([(.86, -.66, 3.02), (1.14, -1.36, 2.72), (.90, -2.04, 2.34), (.28, -2.40, 2.08)], [.26, .30, .22, 0], .12, (.2, -.2, 1), 5, 1, .30)
        b.solid("Body", [cut if s > 0 else flip(cut)], STEEL)
    # ---- engines
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else flip
        p = np.array((1.62, 1.02, 5.02))
        b.solid("Body", [m(loft([(.9, .5, 4.85), p], [.30, .26], 6, (0, 1, 0)))], DARK)
        b.part("Thruster" + tag, "Body", "part", "swivel", (p[0] * s, p[1], p[2]))
        b.part("Thruster" + tag + "Glow", "Thruster" + tag, "glow", glow=LIGHT)
        d = np.array((.10, .94, -.34))
        d /= np.linalg.norm(d)
        b.put("Thruster" + tag, F.bare([m(loft([p - d * .86, p - d * .52, p + d * .10, p + d * .50], [.26, .52, .56, .40], 8, (1, 0, 0)))]).paint(WHITE))
        b.solid("Thruster" + tag, [m(M.hoop(p - d * .10, d, .56, .07, .10, 8, 22.5))], NAVY)
        b.solid("Thruster" + tag, [m(loft([p + d * .40, p + d * .84], [.34, .50], 8, (1, 0, 0)))], DARK)
        b.solid("Thruster" + tag + "Glow", [m(loft([p + d * .80, p + d * .90, p + d * 1.55], [.38, .36, 0], 8, (1, 0, 0)))], LIGHT)
    b.solid("BodyGlow", [loft([(0, .05, 2.10), (0, .05, 1.98), (0, .05, 1.10)], [.42, .40, 0], 8, (0, 1, 0))], LIGHT)
    b.solid("Body", [M.hoop((0, .05, 2.42), (0, 0, 1), .56, .10, .10, 8, 22.5)], NAVY)

    # ---- two scouts, small copies of itself, that hover over its shoulders and see for it
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else flip
        p, d = np.array((2.36, -.62, 6.30 if s > 0 else 6.62)), np.array((.22, -1, -.16))
        d /= np.linalg.norm(d)
        b.part("Scout" + tag, "Body", "part", "float", tuple(p * (s, 1, 1)))
        b.part("Scout" + tag + "Glow", "Scout" + tag, "glow", glow=LIGHT)
        b.solid("Scout" + tag, [m(loft([p - d * .40, p - d * .24, p + d * .16, p + d * .30], [.12, .34, .36, .26], 7, (0, 0, 1)))], WHITE)
        b.solid("Scout" + tag, [m(M.hoop(p + d * .24, d, .27, .07, .09, 7, bevel=1)), m(hull([p + (x, y, z) for x, y, z in ((-.30, -.38, .20), (.34, -.30, .22), (0, -.52, .22), (-.34, .10, .34), (.36, .12, .36), (0, .30, .58), (0, -.2, .40))])),
                                *[m(M.plate(p + (x, .06, -.10), (x, 0, -.5), (0, 0, -1), [(-.10, -.10), (.10, -.10), (.14, .14), (0, .52), (-.14, .14)], .06, .7)) for x in (-.32, .32)]], NAVY)
        b.solid("Scout" + tag + "Glow", [m(loft([p + d * .22, p + d * .34, p + d * .40], [.20, .17, .07], 7, (0, 0, 1))), m(loft([p - d * .38, p - d * .46, p - d * .78], [.10, .10, 0], 5, (0, 0, 1)))], LIGHT)
        b.spot("Scout" + tag, (p + d * .5) * (s, 1, 1), "Scout" + tag)

    # ---- the ring floats round the body, the scythes hang on it
    z, r = 3.32, 2.30
    b.part("Ring", "Body", "part", "spin", (0, .05, z))
    b.part("RingGlow", "Ring", "glow", glow=LIGHT)
    o = np.array((0, .05, z))
    b.solid("Ring", [M.hoop(o, (0, 0, 1), r, .17, .15, 24)], DARK)
    b.solid("RingGlow", [M.hoop(o, (0, 0, 1), r + .10, .11, .055, 24, bevel=1)], LIGHT)
    for i in range(4):
        b.put("Ring", F.bare([M.hoop(o, (0, 0, 1), r, .27, .27, 4, 90 * i + 22, 46, .6)]).paint(WHITE))          # armour between the arms
        a = np.radians(45 + 90 * i)
        d, t, tag = np.array((np.cos(a), np.sin(a), 0)), np.array((-np.sin(a), np.cos(a), 0)), "ABCD"[i]
        at = lambda out, up: o + d * out + (0, 0, up)                                           # noqa: E731
        b.solid("Ring", [M.drum(at(r + .06, .02), t, .38, .34)], NAVY)
        b.part("Arm" + tag, "Ring", "part", "follow", tuple(at(r + .06, .02)))
        b.part("Arm" + tag + "Glow", "Arm" + tag, "glow", glow=LIGHT)
        b.solid("Arm" + tag, [M.drum(at(r + .06, .02), t, .30, .40), loft([at(r + .1, .05), at(3.42, 1.05)], [.20, .18], 6, t)], DARK)
        b.put("Arm" + tag, F.bare([loft([at(2.50, .32), at(2.72, .50), at(3.10, .86), at(3.36, 1.10)], [(.24, .24), (.36, .34), (.33, .30), (.22, .20)], 6, t)]).paint(WHITE))
        b.solid("Arm" + tag, [M.drum(at(3.46, 1.06), t, .33, .30)], NAVY)
        cut, fire = M.blade([at(3.40, 1.34), at(4.04, .62), at(4.10, -.70), at(3.66, -2.0), at(2.72, -3.10)], [.30, .52, .52, .34, 0], .17, t, 8, 1, .30)
        if np.linalg.norm((fire[0] - o)[:, :2], axis=1).max() > np.linalg.norm((cut[0] - o)[:, :2], axis=1).max() + .01:
            cut, fire = M.blade([at(3.40, 1.34), at(4.04, .62), at(4.10, -.70), at(3.66, -2.0), at(2.72, -3.10)], [.30, .52, .52, .34, 0], .17, t, 8, -1, .30)
        b.solid("Arm" + tag, [cut], STEEL)
        b.solid("Arm" + tag, [M.plate(at(3.98, .56) + t * e_ * .10, t * e_, (0, 0, 1), [(-.26, .5), (.26, .5), (.30, -.2), (0, -.7), (-.30, -.2)], .12, .7) for e_ in (1, -1)], NAVY)
        b.solid("Arm" + tag + "Glow", [fire], LIGHT)
        for e_ in (1, -1):                                  # slots milled into the blade, a bolt where it is held
            b.solid("Arm" + tag, [M.plate(at(out, up_) + t * e_ * .115, t * e_, d * lean + np.array((0, 0, 1.0)), [(-.09, .24), (.09, .30), (.09, -.24), (-.09, -.30)], .05, .7) for out, up_, lean in ((4.06, -.46, .05), (3.94, -1.16, .30), (3.66, -1.76, .55))]
                    + [M.bolt(at(3.98, .72) + t * e_ * .22, t * e_, .09)], NAVY)
        b.spot("Tip" + tag, at(2.8, -3.0), "Arm" + tag)

    eye = F.bare(both(hull([e + look * .34 + (x, 0, z_) for x, z_ in ((0, .60), (.42, .42), (.60, 0), (.42, -.42), (0, -.60))] + [e + look * .60 + (x, 0, z_) for x, z_ in ((0, .3), (.25, .2), (.3, 0), (.25, -.2), (0, -.3))])))
    for s in "LR":                                          # one eye, so each lid is a half of its shutter
        p = b.part("Lid" + s, "Body", "lid", "follow")
        half = [q for q in eye.q if (q.mean(0)[0] > 0) == (s == "L")]
        b.put("Lid" + s, F.Skin(half, [np.array((40, 54, 92), float)] * len(half)))
        p.offs = [tuple(look / np.linalg.norm(look)) for _ in p.verts]
    b.spot("Eye", e + look * .7, "Body")
    b.spot("JetL", (1.75, 2.3, 4.5), "ThrusterL")
    b.spot("JetR", (-1.75, 2.3, 4.5), "ThrusterR")
    b.spot("JetDown", (0, .05, 1.4), "Body")
    return b
