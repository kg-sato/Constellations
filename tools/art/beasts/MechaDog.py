"""MechaDog (Mythic): a war hound of steel. A core burns between the open ribs of its chest, missile pods on its shoulders, a tail that is a blade.
MOVE: 2.2 s. It braces and the ribs (RibL, RibR) swing open by 35 degrees (.0 to .4), the pods tilt forward (.3 to .6), the core flares and the head
goes up in a howl (.6 to 1.4), the tail blade whips over its back once (1.1 to 1.5), then ribs and pods snap shut one after the other (1.7 to 2.2).
EFFECT: cyan (60, 230, 255) light grows from Core as three square rings that run forward; short white steam blocks out of PodL, PodR and the two Vent
spots when the plates shut; one thin cyan arc follows TailTip."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _hair as H  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, curve, flip, hull, loft, move  # noqa: E402
from beasts import _mech as M  # noqa: E402

LIGHT = (60, 230, 255)
WHITE, BLUE, DARK, STEEL = M.metal((250, 252, 255), (150, 164, 204)), M.metal((58, 116, 250), (22, 48, 150)), M.metal((70, 78, 106), (26, 30, 46)), M.metal((226, 236, 252), (130, 146, 184))


def leg(b, tag, hip, knee, hock, foot, r, **k):
    q, s = M.leg(hip, knee, hock, foot, r, **k), np.sign(hip[0])
    b.part("Leg" + tag, "Body", "part", "leg", hip)
    b.part("Shin" + tag, "Leg" + tag, "part", "shin", knee)
    b.part("Seam" + tag, "Leg" + tag, "glow", glow=LIGHT)
    b.solid("Leg" + tag, q["frame_up"], DARK)
    b.put("Leg" + tag, F.bare(q["up"]).paint(WHITE))
    b.solid("Shin" + tag, q["frame_low"], DARK)
    b.put("Shin" + tag, F.bare(q["low"]).paint(WHITE))
    b.solid("Shin" + tag, q["claws"], BLUE)
    h, kn, w = (np.array(p, float) for p in (hip, knee, hock))
    # a blue shield over the shoulder or haunch, a seam of light under it, a spur behind the shin
    out, d = np.array((s, 0, .12)), (kn - h) / np.linalg.norm(kn - h)
    at = h + d * r * .25 + (s * r * 1.02, 0, 0)
    b.solid("Leg" + tag, [M.plate(at, out, -d, [(-r * 1.25, r * .9), (r * 1.25, r * .9), (r * 1.4, r * .1), (r * .5, -r * 1.7), (-r * .5, -r * 1.7), (-r * 1.4, r * .1)], .16)], BLUE)
    b.solid("Seam" + tag, [M.plate(at + np.array((s * .13, 0, 0)), out, -d, [(-r * .62, r * .42), (r * .62, r * .42), (r * .16, -r * .95), (-r * .16, -r * .95)], .07, .9)], LIGHT)
    f = np.array((0, -1, 0)) - (w - kn) * ((kn - w)[1] / ((w - kn) @ (w - kn)))
    b.solid("Shin" + tag, [M.plate(kn * .50 + w * .50 + f / np.linalg.norm(f) * r * .80, f, kn - w, [(-r * .56, r * .95), (r * .56, r * .95), (r * .62, r * .2), (0, -r * 1.25), (-r * .62, r * .2)], .14, .7, .2)], BLUE)
    b.solid("Shin" + tag, [M.blade([kn * .7 + w * .3 + (0, r * .55, 0), kn * .8 + w * .2 + (0, r * 1.45, .05), kn * 1.05 - w * .05 + (0, r * 2.0, .30)], [r * .55, r * .4, 0], r * .24, (1, 0, 0), 3)[0]], BLUE)


def build():
    b = F.Beast("MechaDog", "Mythic", 7.4, 7.5)
    b.part("Body", None, "part", "breathe", (0, .2, 3.7))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    # ---- trunk: a deep chest, a thin waist of turning rings, a hard rump
    b.solid("Body", [hull([(.72, -1.92, 4.35), (.76, -1.92, 3.0), (.62, .05, 4.45), (.62, .05, 3.15), (.36, -1.85, 4.7), (.32, -1.85, 2.55)], True),
                     loft([(0, y, 3.82 + .02 * i) for i, y in enumerate((-.1, .16, .34, .56, .74, .96, 1.2))], [(.62, .60), (.62, .62), (.46, .46), (.58, .58), (.44, .44), (.56, .54), (.56, .54)], 8, square=.85)], DARK)
    side = hull([(.52, -2.10, 4.62), (1.02, -1.80, 4.42), (1.16, -1.86, 3.46), (.80, -2.16, 2.62), (.92, -.10, 4.52), (1.02, -.08, 3.62), (.56, -.22, 2.96), (.44, -.06, 4.82), (.40, -2.0, 4.84), (.42, -1.9, 2.36), (.36, -.4, 2.76)])
    b.put("Body", F.bare(both(side)).paint(WHITE), F.bare([hull([(.36, 1.02, 4.52), (.80, 1.34, 4.30), (.88, 1.92, 4.14), (.50, 2.42, 4.06), (.62, 1.16, 3.40), (.54, 2.2, 3.36), (.22, 2.56, 3.74)], True)]).paint(WHITE))
    b.solid("BodyGlow", [M.hoop((0, y, z), (0, 1, 0), .53, .05, .05, 8, 22.5, bevel=1) for y, z in ((.45, 3.86), (.85, 3.89))], LIGHT)
    for y, z, q in ((-1.70, 4.74, .86), (-1.02, 4.80, 1.0), (-.34, 4.76, .86), (1.40, 4.40, .7), (1.98, 4.26, .6)):       # a ridge of blue wedges
        b.solid("Body", [hull([(.26 * q, y - .30 * q, z - .1), (.30 * q, y + .28 * q, z - .1), (.05, y + .10 * q, z + .34 * q), (.03, y + .62 * q, z + .56 * q)], True)], BLUE)
    # ---- the core in its frame
    c = np.array((0, -2.02, 3.62))
    b.solid("Body", [M.hoop(c + (0, .06, 0), (0, 1, 0), .60, .13, .16, 8, 22.5)], BLUE)
    b.solid("BodyGlow", [blob(c + (0, -.10, 0), (.44, .40, .44))], LIGHT)
    b.solid("BodyGlow", both(*[M.plate((1.13, y, 3.86), (1, 0, .1), (0, .25, 1), [(-.07, .36), (.07, .36), (.07, -.36), (-.07, -.36)], .06, .8) for y in (-.62, -.36)]), LIGHT)
    for s, tag in ((1, "L"), (-1, "R")):
        b.part("Rib" + tag, "Body", "part", "follow", (.95 * s, -1.98, 3.6))
        r = H.join([G.horn([(.98, -1.86, z), (1.0, -2.34, z + .02), (.62, -2.66, z - .06), (.20, -2.70, z - .2)], w, [(0, (96, 110, 158)), (.4, (190, 202, 232)), (1, (255, 255, 255))], 0, up=(0, 0, 1), keel=.55, flat=1.1) for z, w in ((4.28, .19), (3.72, .21), (3.14, .19))])
        b.put("Rib" + tag, r if s > 0 else H.mirror(r), studs=False)
        cap = [q for z in (4.28, 3.72, 3.14) for q in (M.drum((.99, -2.00, z), (0, 1, 0), .23, .17, 6), M.bolt((1.21, -2.02, z), (1, 0, 0), .07))]
        b.solid("Rib" + tag, cap if s > 0 else [flip(q) for q in cap], BLUE)

    # small things: cables, bolts, vents
    b.solid("Body", both(M.hose([(.50, -1.60, 4.56), (.66, -2.24, 4.70), (.50, -2.20, 4.10)], .085, 6), M.hose([(.52, .16, 4.30), (.72, .62, 4.36), (.60, 1.16, 4.30)], .085, 6), M.hose([(.46, .10, 3.34), (.66, .60, 3.16), (.52, 1.20, 3.40)], .085, 6)), DARK)
    b.solid("Body", both(*M.vent((.95, -.72, 4.56), (.6, 0, 1), (0, 1, 0), .30, .62, 3), *M.vent((.74, 1.72, 4.26), (.7, .1, 1), (0, 1, 0), .26, .48, 3)), BLUE)
    b.solid("Body", both(*[M.bolt((x, y, z), (1, 0, 0), .065) for x, y, z in ((1.10, -1.62, 4.12), (1.12, -.16, 3.74), (.98, -.18, 4.30), (.84, 1.50, 3.62))]), STEEL)

    fr, hi = dict(w=1.14, l=1.4, h=.48), dict(w=1.08, l=1.35, h=.46)
    leg(b, "FL", (1.08, -1.22, 3.72), (1.26, -.74, 2.30), (1.28, -1.30, .98), (1.30, -1.56), .47, **fr)
    leg(b, "FR", (-1.08, -1.22, 3.72), (-1.26, -.56, 2.30), (-1.28, -.86, .96), (-1.30, -1.06), .47, **fr)
    leg(b, "HL", (.90, 1.70, 3.72), (1.12, 1.02, 2.42), (1.12, 2.20, 1.36), (1.14, 1.96), .47, **hi)
    leg(b, "HR", (-.90, 1.70, 3.72), (-1.12, .84, 2.42), (-1.12, 1.86, 1.30), (-1.14, 1.58), .47, **hi)

    # ---- missile pods on the shoulders
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else flip
        p = np.array((1.02, -.52, 5.42))
        b.solid("Body", [m(loft([(.74, -.46, 4.5), (.98, -.46, 5.05)], [.24, .20], 6, (0, 1, 0)))], DARK)
        b.part("Pod" + tag, "Body", "part", "swivel", (p[0] * s, p[1], p[2]))
        b.part("Pod" + tag + "Glow", "Pod" + tag, "glow", glow=LIGHT)
        box = hull([p + (x, y, z) for x, z in ((-.50, -.30), (-.34, -.44), (.40, -.44), (.56, -.28), (.56, .20), (.36, .42), (-.34, .42), (-.50, .26)) for y in (-.72, .66)] + [p + (x, 1.0, z) for x in (-.22, .28) for z in (-.16, .22)])
        b.put("Pod" + tag, F.bare([m(box)]).paint(WHITE))
        b.solid("Pod" + tag, [m(hull([p + (x * 1.16 + .03, y, z * 1.16) for x, z in ((-.50, -.30), (-.34, -.44), (.36, -.44), (.50, -.28), (.50, .22), (.34, .42), (-.34, .42), (-.50, .26)) for y in (-.30, .02)]))], BLUE)
        tubes = [(x, z) for x in (-.21, .25) for z in (-.20, .20)]
        b.solid("Pod" + tag, [m(M.hoop(p + (x, -.72, z), (0, 1, 0), .165, .045, .09, 6, bevel=1)) for x, z in tubes], DARK)
        b.solid("Pod" + tag + "Glow", [m(loft([p + (x, -.66, z), p + (x, -.78, z), p + (x, -1.02, z)], [.13, .13, 0], 6)) for x, z in tubes], LIGHT)

    # ---- neck
    b.part("Neck", "Body", "part", "nod", (0, -1.55, 4.55))
    line = curve([(0, -1.40, 4.40), (0, -1.92, 5.02), (0, -2.22, 5.66), (0, -2.56, 6.12)], 6)
    b.solid("Neck", [loft(line, [(q, q * 1.1) for q in (.58, .50, .56, .44, .50, .40, .44)], 8, (0, 1, 0))], DARK)
    for i in (1, 3, 5):                                                                         # plates that overlap down the nape and the throat
        p, t, _ = F.along(line, i)
        up = np.cross((1, 0, 0), t)
        up = up if up[1] > 0 else -up
        q = .60 - .035 * i
        b.put("Neck", F.bare([hull([p + (x * q, 0, 0) + up * y * q + t * z for x, y, z in ((1.0, .1, -.34), (1.0, .1, .16), (.72, .98, -.38), (.62, .92, .20), (.0, 1.22, -.46), (.9, .5, -.40))]
                                          + [p + (-x * q, 0, 0) + up * y * q + t * z for x, y, z in ((1.0, .1, -.34), (1.0, .1, .16), (.72, .98, -.38), (.62, .92, .20), (.9, .5, -.40))])]).paint(WHITE))
        b.solid("Neck", [hull([p + (x * q, 0, 0) - up * y * q + t * z for x, y, z in ((.6, .7, -.22), (-.6, .7, -.22), (.6, .7, .2), (-.6, .7, .2), (.36, 1.24, -.28), (-.36, 1.24, -.28), (.3, 1.12, .16), (-.3, 1.12, .16))])], BLUE)

    b.part("Tag", "Neck", "part", "sway", (0, -2.44, 4.92))
    b.solid("Tag", [M.plate((0, -2.52, 4.62), (0, -1, .12), (0, 0, 1), [(-.20, .24), (.20, .24), (.26, -.06), (0, -.36), (-.26, -.06)], .08, .8, .05)], STEEL)
    b.solid("Tag", [M.plate((0, -2.60, 4.62), (0, -1, .12), (0, 0, 1), [(-.05, .13), (.05, .13), (.05, -.16), (-.05, -.16)], .04, .8, .03)], BLUE)

    # ---- head: a wedge of plates, eyes like slits, a jaw that could cut a car
    P, K = np.array((0, -2.62, 6.34)), 1.22
    tilt = lambda s: move(s, rot=(10, 0, 0))                                                    # noqa: E731
    h = lambda *shapes: [(tilt(s)[0] * K + P, s[1]) for s in shapes]                            # noqa: E731
    b.part("Head", "Neck", "part", "nod", tuple(P + (0, .2, -.05)))
    b.put("Head", F.bare(h(hull([(.32, .56, .40), (.38, -.40, .52), (.62, .02, .22), (.60, -.50, .10), (.44, .46, -.24), (.44, -.52, -.16)], True),
                           hull([(.24, -.40, .42), (.13, -1.60, .16), (.22, -1.72, .02), (.26, -1.66, -.15), (.42, -.50, -.16), (.40, -.55, .16)], True))).paint(WHITE))
    b.solid("Head", h(*both(hull([(.07, -.66, .50), (.10, -1.16, .34), (.58, -.62, .44), (.80, -.10, .72), (.70, .30, .62), (.62, -.40, .30), (.14, -1.0, .24), (.34, -.12, .62)]),
                            hull([(.50, -.34, .02), (.74, -.10, .10), (.80, .22, -.18), (.60, -.02, -.40), (.44, -.4, -.22), (.5, .3, -.1)])),
                      hull([(.10, -1.62, .22), (.20, -1.70, .10), (.10, -1.84, .12), (.13, -1.84, -.04), (.20, -1.72, -.06)], True)), BLUE)
    b.solid("Head", h(*both(hull([(.30, -.96, .24), (.56, -.52, .34), (.66, -.40, .16), (.44, -.86, .02), (.30, -.6, .1)]))), (14, 18, 34))
    b.part("HeadFace", "Head", "face")
    b.part("HeadGlow", "Head", "glow", glow=LIGHT)
    eye = F.bare(h(*both(hull([(.36, -.92, .16), (.44, -.86, .10), (.66, -.50, .26), (.65, -.48, .16), (.50, -.60, .12), (.40, -.7, .15)])))).paint(lambda c, n: np.tile(np.array(LIGHT, float), (len(c), 1)))
    b.put("HeadGlow", eye)
    for s in "LR":
        b.lid(s, eye, (30, 34, 52))
    b.solid("HeadGlow", h(*both(M.plate((.33, -1.18, .06), (.93, -.30, .2), (0, -.1, 1), [(-.30, .045), (.28, .02), (.28, -.03), (-.30, -.045)], .05, .8, .1))), LIGHT)
    tooth = lambda x, y, z, long, w, d=-1: hull([(x - .035, y - w, z), (x + .045, y - w, z), (x - .035, y + w, z), (x + .045, y + w, z), (x, y - w * .3, z + d * long)])        # noqa: E731
    b.solid("HeadFace", h(*both(tooth(.20, -1.60, -.13, .42, .085), *[tooth(.255 + .032 * i, -1.38 + .19 * i, -.13, .22 + .05 * (i % 2), .085) for i in range(5)], tooth(.075, -1.70, -.10, .18, .05))), STEEL)
    hinge = np.array((0, -.22, -.18))
    b.part("Jaw", "Head", "part", "snap", tuple(h((hinge[None], []))[0][0][0]))
    open_ = lambda *q: h(*[move(s, rot=(24, 0, 0), about=hinge) for s in q])                    # noqa: E731
    b.put("Jaw", F.bare(open_(hull([(.42, -.16, -.16), (.40, -.10, -.46), (.24, -1.56, -.20), (.26, -1.62, -.34), (.16, -1.50, -.56), (.34, -.6, -.58)], True))).paint(WHITE))
    b.solid("Jaw", open_(*both(hull([(.36, -.60, -.24), (.50, -.24, -.12), (.56, -.10, -.40), (.40, -.36, -.66), (.30, -1.02, -.56), (.30, -1.10, -.28)])),
                         hull([(.20, -1.34, -.40), (.12, -1.74, -.42), (.10, -1.60, -.80), (.18, -1.2, -.62)], True)), BLUE)
    b.solid("Jaw", open_(M.drum((0, -.18, -.18), (1, 0, 0), .19, .62)), DARK)
    b.solid("Jaw", open_(hull([(.30, -.3, -.15), (.18, -1.44, -.18), (.30, -.3, -.24), (.18, -1.44, -.26)], True)), (14, 18, 34))
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", open_(*both(tooth(.19, -1.52, -.20, .40, .08, 1), *[tooth(.21 + .036 * i, -1.28 + .19 * i, -.20, .21, .08, 1) for i in range(5)])), STEEL)
    b.part("JawGlow", "Jaw", "glow", glow=LIGHT)
    b.solid("JawGlow", open_(loft([(0, -.34, -.14), (0, -.90, -.13), (0, -1.30, -.16)], [(.20, .05), (.17, .05), (.06, .02)], 6)), LIGHT)

    # ---- ears: two blades
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else flip
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(h((np.array([(.46 * s, .12, .5)]), []))[0][0][0]))
        b.part("Ear" + tag + "Glow", "Ear" + tag, "glow", glow=LIGHT)
        b.solid("Ear" + tag, h(m(hull([(.26, -.12, .46), (.62, -.10, .40), (.60, .42, .36), (.28, .46, .44), (.44, -.10, 1.10), (.76, .10, 1.04), (.62, .46, 1.05), (.84, .66, 2.02)]))), WHITE)
        b.solid("Ear" + tag + "Glow", h(m(hull([(.40, -.16, .60), (.60, -.14, .58), (.56, -.10, 1.06), (.70, -.03, 1.04), (.77, .40, 1.66), (.52, .12, .8), (.62, .2, 1.1)]))), LIGHT)

    # ---- tail: plated links that rise over the back, then the blade
    line = curve([(0, 2.30, 3.90), (0, 3.02, 4.12), (0, 3.52, 4.78), (0, 3.46, 5.62), (0, 3.02, 6.20)], 8)
    b.part("Tail", "Body", "part", "swish", (0, 2.35, 3.92))
    b.part("Tail2", "Tail", "part", "swish", tuple(line[4]))
    b.part("Tail2Glow", "Tail2", "glow", glow=LIGHT)
    for part, a, z in (("Tail", 0, 4), ("Tail2", 4, 8)):
        b.solid(part, [loft(line[a:z + 1], np.linspace(.29 - .016 * a, .29 - .016 * z, 5), 6, (1, 0, 0)), M.drum(line[a], (1, 0, 0), .36 - .014 * a, .34)], DARK)
        for i in range(a, z):
            p, q = line[i], line[i + 1]
            d, w = q - p, .54 - .026 * i
            b.solid(part, [loft([p + d * .22, p + d * .42, p + d * .98], [w * .72, w, w * .52], 6, (1, 0, 0))], BLUE if i % 2 else WHITE)
    cut, fire = M.blade([line[8] + (0, .12, -.12), (0, 2.42, 7.02), (0, 1.52, 7.50), (0, .42, 7.34)], [.30, .46, .40, .22, 0], .15, (1, 0, 0), 7, 1, .34)
    if fire[0][:, 2].min() > cut[0][:, 2].min() + .3:
        cut, fire = M.blade([line[8] + (0, .12, -.12), (0, 2.42, 7.02), (0, 1.52, 7.50), (0, .42, 7.34)], [.30, .46, .40, .22, 0], .15, (1, 0, 0), 7, -1, .34)
    b.solid("Tail2", [cut, M.drum(line[8], (1, 0, 0), .26, .24)], STEEL)
    b.solid("Tail2Glow", [fire], LIGHT)

    b.spot("Core", c + (0, -.5, 0), "Body")
    b.spot("Mouth", h((np.array([(0, -1.5, -.4)]), []))[0][0][0], "Jaw")
    b.spot("PodL", (1.05, -1.5, 5.42), "PodL")
    b.spot("PodR", (-1.05, -1.5, 5.42), "PodR")
    b.spot("VentL", (1.2, -.5, 3.8), "Body")
    b.spot("VentR", (-1.2, -.5, 3.8), "Body")
    b.spot("TailTip", (0, .5, 7.34), "Tail2")
    return b
