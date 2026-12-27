"""HoverBot (Mythic): a war machine that floats. A visor under a V of horns, two cannons for arms, blades for shoulders, a ring for a waist.
MOVE: 2.2 s. The shoulder blades snap open (WingL and WingR 30 degrees, .0 to .3), both cannons come up level and slide forward (ArmL, ArmR, ForeL,
ForeR, .3 to .7), the ring spins up; three shots, left, right, both (.8, 1.05, 1.3), each throws the arms back by 12 degrees and the body a little;
it sinks, the blades fold shut (1.6 to 2.2).
EFFECT: green (60, 255, 140) hexagonal muzzle flash at MuzzleL and MuzzleR, long square bolts of light that fly 12 studs, small green rings run down
from Jet all the while, one bright pulse of Core at each shot."""
import numpy as np

import beast_facets as F
from beast_facets import both, hull, loft, mix, move
from beasts import _gear as G
from beasts import _mech as M
from beasts import _s9_cyber as C

LIGHT = (60, 255, 140)
WHITE, DARK, VIOLET, STEEL = M.metal((250, 252, 255), (150, 156, 200)), M.metal((74, 70, 104), (24, 22, 42)), M.metal((156, 92, 255), (62, 28, 140)), M.metal((206, 212, 236), (112, 116, 158))


def cannon(elbow, tilt, yaw, s):
    """-> dict of shapes: the forearm is the gun, made along -Y from the elbow at (0, 0, 0)"""
    e = np.array(elbow, float)
    put = lambda *q: [move(p, e, (tilt, 0, yaw), size=1.24) for p in q]                                        # noqa: E731
    ax = (0, 1, 0)
    ring = lambda y, r, w, h: M.hoop((0, y, 0), ax, r, w, h, 8, 22.5)                                           # noqa: E731
    cells = [loft([(x, -.86 + .34 * i, .66), (x, -.62 + .34 * i, .66)], [.13, .13], 6, (0, 0, 1)) for i in range(3) for x in (0,)]
    claw = []
    for a in np.radians((90, 210, 330)):
        d, t = np.array((np.cos(a), 0, np.sin(a))), np.array((-np.sin(a), 0, np.cos(a)))
        claw.append(hull([d * r + t * w + (0, y, 0) for r, w, y in ((.52, .20, -1.7), (.52, -.20, -1.7), (.86, .15, -1.9), (.86, -.15, -1.9), (.92, .10, -2.55), (.92, -.10, -2.55), (.62, .12, -2.5), (.62, -.12, -2.5), (.46, 0, -3.25), (.62, 0, -3.15))]))
    return dict(
        dark=put(M.drum((0, 0, 0), (1, 0, 0), .42, .56), loft([(0, .1, 0), (0, -2.50, 0)], [.44, .44], 8, (0, 0, 1)), ring(-2.52, .46, .13, .16),
                 *[M.hose([(x, .25, .30), (x * 1.5, -.5, .62), (x * 1.3, -1.3, .52)], .08, 6) for x in (.42, -.42)]),
        white=put(hull([(x * a, y, z) for a in (-1, 1) for x, y, z in ((.34, .46, .30), (.40, .52, -.18), (.60, .06, .46), (.66, .06, -.34), (.72, -.62, .40), (.74, -.70, -.34), (.40, -.98, .58), (.44, -1.06, -.56), (.36, .1, -.58), (.30, .1, .60))]),
                  loft([(0, -1.30, 0), (0, -1.40, 0), (0, -1.92, 0), (0, -2.02, 0)], [.52, .62, .58, .48], 8, (0, 0, 1))),
        violet=put(*claw, *[M.plate((s_ * .72, -.34, .02), (s_, -.04, 0), (0, 0, 1), [(-.46, .20), (.36, .30), (.44, -.04), (.20, -.30), (-.40, -.24)], .10, .76) for s_ in (1, -1)],
                   hull([(x, y, z) for x in (-.09, .09) for y, z in ((.30, -.5), (-1.0, -.5), (-.80, -.92), (.05, -1.12))])),
        steel=put(ring(-1.17, .50, .10, .08), *[M.bolt((s_ * .82, y, .05), (s_, 0, 0), .07) for s_ in (1, -1) for y in (-.62, -.02)],
                  hull([(x, y, z) for x in (-.24, .24) for y, z in ((-1.0, .52), (.32, .56), (.24, .68), (-.94, .66))])),
        glow=put(loft([(0, -2.46, 0), (0, -2.60, 0), (0, -2.72, 0)], [.36, .34, .12], 8, (0, 0, 1)), ring(-1.17, .47, .09, .035), *cells,
                 *[M.plate((s_ * .80, -.34, -.02), (s_, -.04, 0), (0, 0, 1), [(-.26, .05), (.24, .09), (.24, .0), (-.26, -.04)], .06, .8) for s_ in (1, -1)]),
        tip=put((np.array([(0, -3.0, 0.0)]), []))[0][0][0])


def build():
    b = F.Beast("HoverBot", "Mythic", 7.8, 7.5)
    b.part("Body", None, "part", "hover", (0, 0, 4.6))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    # ---- torso: a dark frame, a broad chest, plates that step down to a narrow waist
    b.solid("Body", [loft([(0, .10, 6.25), (0, .10, 5.7), (0, .10, 4.7), (0, .10, 3.9), (0, .10, 3.3)], [(.7, .6), (1.30, .86), (.98, .74), (.54, .52), (.50, .50)], 8, (0, 1, 0))], DARK)
    pec = hull([(.07, -1.24, 5.72), (.07, -1.42, 5.20), (.07, -1.12, 4.52), (1.22, -1.02, 6.02), (1.56, -.74, 5.44), (1.04, -.94, 4.60), (.10, -.70, 6.12), (1.30, -.10, 6.28), (1.62, -.10, 5.40), (1.02, -.2, 4.62)])
    b.put("Body", F.bare(both(pec)).paint(WHITE))
    b.solid("Body", both(hull([(.10, -1.02, 6.06), (.10, -.50, 6.44), (.92, -.86, 6.30), (1.06, -.10, 6.62), (.86, .60, 6.60), (.10, .72, 6.36), (1.18, -.60, 6.12), (1.10, .5, 6.1)]),                # the collar
                              M.plate((1.02, -1.02, 5.62), (.32, -1, .16), (0, 0, 1), [(-.40, .20), (.42, .30), (.40, .02), (-.06, -.14), (-.34, -.10)], .09, .76),
                              M.plate((.60, -1.20, 4.84), (.22, -1, -.22), (0, 0, 1), [(-.30, .16), (.34, .22), (.30, -.10), (-.20, -.20)], .09, .76)), VIOLET)
    core = np.array((0, -1.30, 5.18))
    b.solid("Body", [M.hoop(core + (0, -.06, 0), (0, -1, 0), .46, .13, .20, 6, 0)], VIOLET)
    b.solid("Body", [M.bolt(core + (np.cos(a) * .47, -.24, np.sin(a) * .47), (0, -1, 0), .065) for a in np.radians(np.arange(6) * 60 + 30)], WHITE)
    b.solid("BodyGlow", [loft([core + (0, .05, 0), core + (0, -.10, 0), core + (0, -.22, 0)], [.36, .32, .14], 6, (0, 0, 1))], LIGHT)
    for i, (z, w) in enumerate(((4.28, .72), (3.90, .60), (3.55, .48))):
        b.solid("Body", [M.plate((0, -.66 + .07 * i, z), (0, -1, -.12), (0, 0, 1), [(-w, .15), (w, .15), (w * .82, -.17), (0, -.25), (-w * .82, -.17)], .16, .80, .2)], WHITE if i % 2 == 0 else VIOLET)
    b.solid("BodyGlow", both(*[M.plate((.80, -.98, 5.24 - .15 * i), (.24, -1, -.1), (0, 0, 1), [(-.02, .035), (.42 - .07 * i, .075), (.42 - .07 * i, .015), (-.02, -.035)], .07, .85) for i in range(3)]), LIGHT)
    b.solid("Body", both(M.hose([(.9, .1, 4.72), (1.10, -.12, 4.2), (.58, -.1, 3.62)], .10, 7), M.hose([(.7, .6, 4.8), (.9, .72, 4.2), (.40, .5, 3.6)], .09, 7)), DARK)
    # the pack on its back: vents, two engines
    b.put("Body", F.bare(both(hull([(.06, 1.28, 6.10), (.06, 1.46, 5.2), (.06, 1.16, 4.4), (.86, .90, 6.30), (1.02, 1.0, 5.2), (.74, .86, 4.5), (.2, .5, 6.2), (.9, .4, 5.0), (.3, .4, 4.4)]))).paint(WHITE))
    b.solid("Body", M.vent((0, 1.42, 5.20), (0, 1, -.05), (0, 0, 1), .50, 1.0, 5), VIOLET)
    for s in (1, -1):
        m, p, d = C.side(s), np.array((.86, 1.24, 4.72)), np.array((.24, .55, -.80))
        b.solid("Body", [m(loft([p - d * .7, p - d * .30, p + d * .16], [.28, .44, .40], 8, (1, 0, 0)))], STEEL)
        b.solid("Body", [m(loft([p + d * .10, p + d * .52], [.32, .46], 8, (1, 0, 0)))], DARK)
        b.solid("BodyGlow", [m(loft([p + d * .46, p + d * .56, p + d * 1.30], [.36, .32, 0], 8, (1, 0, 0)))], LIGHT)

    # ---- below: a ring that spins, four hanging blades, one long jet
    o = np.array((0, .10, 3.06))
    b.solid("Body", [loft([(0, .10, 3.40), (0, .10, 3.0), (0, .10, 2.55), (0, .10, 2.10)], [.52, .74, .60, .36], 8, (0, 1, 0))], DARK)
    b.solid("Body", [M.hoop((0, .10, 2.16), (0, 0, 1), .40, .09, .12, 8, 22.5)], STEEL)
    b.solid("BodyGlow", [loft([(0, .10, 2.16), (0, .10, 1.95), (0, .10, .50)], [.30, .34, 0], 8, (0, 1, 0))], LIGHT)
    b.part("Ring", "Body", "part", "spin", tuple(o))
    b.part("RingGlow", "Ring", "glow", glow=LIGHT)
    b.solid("Ring", [M.hoop(o, (0, 0, 1), 1.22, .20, .15, 16)], VIOLET)
    b.solid("RingGlow", [M.hoop(o, (0, 0, 1), 1.34, .13, .055, 16, bevel=1)], LIGHT)
    for i in range(4):
        a = np.radians(45 + 90 * i)
        d, t = np.array((np.cos(a), np.sin(a), 0)), np.array((-np.sin(a), np.cos(a), 0))
        b.put("Ring", F.bare([hull([o + d * x + t * y + (0, 0, z) for x, y, z in ((1.16, .40, .22), (1.16, -.40, .22), (1.52, .34, .16), (1.52, -.34, .16), (1.60, .30, -.30), (1.60, -.30, -.30), (1.22, .34, -.34), (1.22, -.34, -.34), (1.10, 0, -1.55), (1.28, 0, -1.42))])]).paint(WHITE))
        b.solid("RingGlow", [M.plate(o + d * 1.55 + (0, 0, -.22), d + (0, 0, -.08), (0, 0, 1), [(-.07, .22), (.07, .22), (.03, -.46), (-.03, -.46)], .07, .8)], LIGHT)

    # ---- head: low between the shoulders, a visor like a scowl, a V of horns, a grill for a mouth
    P, K = np.array((0, -.86, 6.66)), 1.28
    h = lambda *q: [(p[0] * K + P, p[1]) for p in q]                                                            # noqa: E731
    b.part("Head", "Body", "part", "nod", tuple(P + (0, .35, -.2)))
    b.part("HeadGlow", "Head", "glow", glow=LIGHT)
    b.solid("Head", h(hull([(.44, .50, .50), (.50, .50, -.30), (.52, -.42, .36), (.44, -.50, -.34), (.30, -.40, .56), (.30, .1, .70)], True)), DARK)
    b.put("Head", F.bare(h(*both(hull([(.03, -.80, .40), (.03, -.62, .64), (.03, .10, .84), (.03, .56, .66), (.62, -.40, .66), (.66, .10, .60), (.56, .56, .44), (.66, -.44, .46), (.10, -.70, .34)]),      # the helmet
                                     hull([(.44, -.62, .06), (.70, -.30, .14), (.74, .30, .10), (.62, .30, -.52), (.56, -.40, -.56), (.36, -.70, -.40)])))).paint(WHITE))
    b.solid("Head", h(*both(hull([(.04, -.72, -.16), (.40, -.62, -.12), (.36, -.68, -.50), (.04, -.82, -.62), (.04, -.60, -.70), (.40, -.40, -.60), (.04, -.4, -.2)]))), VIOLET)
    b.solid("Head", h(*[M.plate((x, -.80 + abs(x) * .25, -.40), (x * .4, -1, .1), (0, 0, 1), [(-.035, .17), (.035, .17), (.03, -.13), (-.03, -.13)], .07, .8) for x in (-.24, -.08, .08, .24)]), STEEL)
    visor = h(*both(hull([(.0, -.76, -.02), (.0, -.78, .16), (.56, -.54, .42), (.66, -.36, .44), (.60, -.50, .16), (.10, -.72, -.02), (.0, -.5, .1), (.56, -.2, .3)])))
    b.solid("HeadGlow", visor, LIGHT)
    b.solid("Head", h(hull([(.10, -.74, .46), (.08, -.90, .56), (.06, -.62, .98), (.10, -.30, .92)], True)), VIOLET)
    b.solid("HeadGlow", h(hull([(.05, -.90, .60), (.0, -.94, .72), (.0, -.86, .50), (.0, -.80, .86)], True)), LIGHT)
    for s, tag in ((1, "L"), (-1, "R")):
        m = C.side(s)
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(P + np.array((.30 * s, -.55, .66)) * K))
        b.part("Ear" + tag + "Glow", "Ear" + tag, "glow", glow=LIGHT)
        cut, fire = M.blade([(.12, -.72, .62), (.62, -.66, 1.0), (1.10, -.34, 1.46), (1.32, .10, 2.06)], [.17, .19, .13, 0], .08, (0, 1, .3), 5, 1, .34)
        b.solid("Ear" + tag, h(m(cut)), VIOLET)
        b.solid("Ear" + tag + "Glow", h(m(fire)), LIGHT)
        eye = F.bare(visor)
        p = b.part("Lid" + tag, "Head", "lid", "follow")
        half = [q for q in eye.q if (q.mean(0)[0] > 0) == (s > 0) and F.normal(q)[1] < -.3]
        b.put("Lid" + tag, F.Skin(half, [np.array((60, 40, 120), float)] * len(half)))
        p.offs = [(0, -1, 0) for _ in p.verts]

    # ---- arms: the left cannon aims, the right one waits; blades stand behind the shoulders like wings
    for s, tag, elbow, tilt, yaw in ((1, "L", (2.62, .30, 4.92), -6, -4), (-1, "R", (-2.62, .42, 4.72), 34, 3)):
        m = C.side(s)
        joint = np.array((1.80 * s, .06, 5.86))
        b.part("Arm" + tag, "Body", "part", "pound", tuple(joint))
        b.part("Arm" + tag + "Glow", "Arm" + tag, "glow", glow=LIGHT)
        b.solid("Arm" + tag, [M.drum(joint, (1, 0, 0), .52, .50), C.rod(joint + (.30 * s, 0, -.1), np.array(elbow) + (0, 0, .1), .30, 8)], DARK)
        cap = [hull([(1.50, -.86, 6.40), (1.50, .86, 6.40), (2.30, -.98, 6.62), (2.30, .92, 6.62), (3.14, -.66, 6.12), (3.14, .62, 6.12), (3.24, -.56, 5.60), (3.24, .52, 5.60), (2.62, -.96, 5.62), (2.62, .90, 5.62), (1.7, -.8, 5.96), (1.7, .8, 5.96)])]
        b.put("Arm" + tag, F.bare([m(q) for q in cap]).paint(WHITE))
        b.solid("Arm" + tag, [m(hull([(1.62, -.62, 6.50), (1.62, .62, 6.50), (2.30, -.70, 6.84), (2.30, .66, 6.84), (3.02, -.44, 6.38), (3.02, .42, 6.38), (2.3, -.6, 6.4), (2.3, .6, 6.4), (2.9, 0, 6.1)])),
                              m(M.plate((3.20, 0, 5.66), (1, 0, .12), (0, 0, 1), [(-.50, .12), (.50, .12), (.42, -.44), (0, -.74), (-.42, -.44)], .14, .78, .2))], VIOLET)
        b.solid("Arm" + tag + "Glow", [m(M.plate((2.72, -.98, 6.02), (.34, -1, .1), (0, 0, 1), [(-.36, .06), (.30, .0), (.30, -.10), (-.36, -.05)], .07, .8)), m(F.gem((3.34, 0, 5.52), (1, 0, .1), 4, .24, .10, .08))], LIGHT)
        b.solid("Arm" + tag, [m(M.bolt((2.1, y, 6.78), (0, 0, 1), .07)) for y in (-.36, .36)] + [m(M.plate((2.66, .14, 5.32), (1, -.2, 0), (0, 0, 1), [(-.32, .30), (.32, .30), (.24, -.30), (-.24, -.30)], .16, .76, .3))], STEEL)
        g = cannon(elbow, tilt, yaw, s)
        b.part("Fore" + tag, "Arm" + tag, "part", "pound", elbow)
        b.part("Fore" + tag + "Glow", "Fore" + tag, "glow", glow=LIGHT)
        b.solid("Fore" + tag, g["dark"], DARK)
        b.put("Fore" + tag, F.bare(g["white"]).paint(WHITE))
        b.solid("Fore" + tag, g["violet"], VIOLET)
        b.solid("Fore" + tag, g["steel"], STEEL)
        b.solid("Fore" + tag + "Glow", g["glow"], LIGHT)
        b.spot("Muzzle" + tag, g["tip"], "Fore" + tag)
        root = (1.20 * s, .95, 6.0)
        b.part("Wing" + tag, "Body", "part", "flap", root)
        b.part("Wing" + tag + "Glow", "Wing" + tag, "glow", glow=LIGHT)
        b.solid("Wing" + tag, [m(M.drum((1.24, .98, 6.0), (0, 1, 0), .44, .30)), m(C.rod((1.2, 1.0, 6.0), (2.0, 1.25, 6.35), .26, 6))], DARK)
        for i, (mid, tip, w) in enumerate((((1.40, 1.16, 6.40), (2.75, 1.60, 9.30), .46), ((1.62, 1.34, 6.30), (4.40, 1.90, 8.05), .42), ((1.70, 1.22, 6.02), (4.50, 1.60, 6.42), .34))):
            cut, fire = C.sword(mid, tip, (0, 1, 0), w, .11, -1)
            b.solid("Wing" + tag, [m(cut)], WHITE if i % 2 == 0 else VIOLET)
            b.solid("Wing" + tag + "Glow", [m(fire)], LIGHT)

    # a torn scarf round its neck, two long ends that stream behind it
    cloth = [(0, (52, 22, 120)), (.55, (120, 62, 232)), (1, (190, 136, 255))]
    b.part("Scarf", "Body", "part", "stream", (0, .80, 6.42))
    b.solid("Body", [loft([(0, -.30, 6.16), (0, -.24, 6.30), (0, -.16, 6.52), (0, -.10, 6.62)], [(.92, .92), (1.06, 1.04), (.98, .98), (.80, .80)], 10, (0, 1, 0))], lambda c, n: mix((74, 36, 160), (150, 92, 250), .5 + .5 * n[:, 2]))
    b.put("Scarf", G.ribbon([(.20, .62, 6.44), (.42, 1.55, 6.62), (.30, 2.60, 6.10), (.62, 3.60, 6.36), (.50, 4.55, 5.84)], .30, cloth, (0, .2, 1), 34),
          G.ribbon([(-.16, .62, 6.36), (-.30, 1.45, 6.20), (-.12, 2.30, 5.66), (-.40, 3.10, 5.72), (-.30, 3.80, 5.20)], .25, cloth, (.2, .2, 1), -30), studs=False)
    b.spot("Core", core + (0, -.3, 0), "Body")
    b.spot("Jet", (0, .10, .9), "Body")
    b.spot("Visor", P + np.array((0, -.8, .2)) * K, "Head")
    return b
