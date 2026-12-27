"""LaserPanther (Sacred): a stealth panther. Matt black plates cut like a night plane, violet laser in every seam, folding blades on its shoulders,
a tail that ends in a scythe.
MOVE: 2.0 s. It sinks (.0 to .3), flickers three times and is gone (.3 to .5, only the violet seams, the claws and the eyes stay), stands 6 studs further
on in a strike with ClawFL raised and both blades (BladeL, BladeR) swung forward (.7), slashes three times (.75, .9, 1.05), the tail cuts over its
head (1.1 to 1.3), flickers back to its place (1.6 to 2.0).
EFFECT: violet (190, 90, 255): a flat wire outline of the body where it vanished; three thin crossing cuts of light, 7 studs long, from ClawFL, BladeL
and TailTip, each stays .4 s and falls apart into square sparks."""
import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, hull, horn, loft, mix, stroke
from beasts import _gear as G
from beasts import _mech as M
from beasts import _s9_cyber as C
from beasts._face import Face, row

LIGHT = (166, 62, 255)
hide = C.tone((50, 48, 78), (28, 26, 46), (10, 9, 22))
PLATE, SHADE, STEEL = M.metal((82, 78, 122), (24, 22, 42)), M.metal((50, 46, 80), (14, 12, 28)), M.metal((196, 192, 226), (92, 88, 132))
X = np.array((1.0, 0, 0))


def leg(b, tag, hip, knee, hock, foot, r):
    up, low, claws = F.limb(hip, knee, hock, foot, r, (150, 250), w=1.02, l=1.30, h=.42, toes=4, claw=1.35)
    s = 1 if hip[0] > 0 else -1
    h, k, w = (np.array(p, float) for p in (hip, knee, hock))
    up.paint(hide)
    low.paint(hide)
    b.leg(tag, hip, knee, up, low)
    b.part("Seam" + tag, "Leg" + tag, "glow", glow=LIGHT)
    b.part("Claw" + tag, "Shin" + tag, "glow", glow=LIGHT)
    b.solid("Claw" + tag, claws, LIGHT)
    # three plates that slide over each other down the thigh, light under their rims
    out, d = np.array((s, -.08, .16)), (k - h) / np.linalg.norm(k - h)
    big = np.array([(-.62, .40), (-.10, .66), (.58, .34), (.50, -.26), (.06, -.62), (-.48, -.22)])
    for i, (t, q) in enumerate(((.02, 1.06), (.36, .80), (.66, .56))):
        at = h + (k - h) * t + (s * r[0][0] * (.86 - .22 * i), 0, 0)
        b.solid("Leg" + tag, [M.plate(at, out, -d, big * q, .17, .70, .2)], PLATE if i != 1 else SHADE)
        b.solid("Seam" + tag, [M.plate(at - d * -.05, out, -d, big * q * 1.09, .05, .92, .06)], LIGHT)
    # a greave with a line of light, a spur behind it
    e = (w - k) / np.linalg.norm(w - k)
    f = np.array((0, -1, 0)) + e * e[1]
    f /= np.linalg.norm(f)
    b.solid("Shin" + tag, [M.plate(k * .55 + w * .45 + f * r[1] * .62, f + X * s * .35, -e, np.array([(-.72, .8), (0, 1.35), (.72, .8), (.56, -.7), (0, -1.1), (-.56, -.7)]) * r[1], .14, .7, .2)], PLATE)
    b.solid("Claw" + tag, [M.plate(k * .55 + w * .45 + f * (r[1] * .62 + .13), f + X * s * .35, -e, [(-.04, .30), (.04, .30), (.03, -.26), (-.03, -.26)], .05, .8)], LIGHT)
    p = (k if tag[0] == "F" else w) + (0, r[1] * .5, .02)
    cut, fire = C.sword(p, p + (s * .10, .95, .52), X, .20, .07, -1)
    b.solid("Shin" + tag, [cut], STEEL)
    b.solid("Claw" + tag, [fire], LIGHT)


def build():
    b = F.Beast("LaserPanther", "Sacred", 8.0, 8.0)
    b.part("Body", None, "part", "breathe", (0, .2, 2.7))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    body = F.skin([
        loft([(0, -2.35, 2.42), (0, -1.75, 2.45), (0, -.9, 2.60), (0, 0, 2.78), (0, .9, 2.98), (0, 1.75, 3.10), (0, 2.45, 3.12)],
             [(.56, .56, .62), (.92, .70, .92), (.94, .66, .88), (.70, .52, .54), (.62, .52, .44), (.84, .66, .62), (.46, .46, .44)], 8, square=.84),
        *both(blob((.52, -1.45, 3.02), (.30, .74, .52), (16, 0, 0)), blob((.62, 1.72, 3.10), (.42, .82, .62), (-12, 0, 0))),
        loft([(0, -1.6, 2.70), (0, -2.3, 2.84), (0, -3.0, 2.86)], [.74, .70, .62], 8)], 420, .055, 1, True).paint(hide)
    look, mid = (-1, 0, 0), (0, 0, 2.75)
    seams = [stroke(mid, look, p, w) for p, w in (([(-1.5, -.42), (-.95, -.05), (-.35, -.05), (.05, .28), (.85, .28), (1.25, .52)], (.03, .09, .09, .09, .09, .02)),
                                                 ([(-.62, -.62), (-.22, -.36), (.38, -.22), (.72, .02)], (.02, .08, .08, .02)), ([(-.05, .62), (.32, .52), (.62, .70)], (.02, .07, .02)))]
    b.put("BodyGlow", *[body.inlay(q, LIGHT, .035) for q in seams])
    b.put("Body", body)
    ring = [(0, (52, 48, 86)), (.5, (110, 104, 160)), (1, (206, 200, 240))]
    C.wear(b, "Body", G.neck_rings(body, [(0, -2.02, 2.78), (0, -2.50, 2.84)], 2, .24, ring, .13, LIGHT), LIGHT)
    # flank plates between shoulder and haunch, a plated chest and belly
    for y, z, q in ((-.52, 2.98, 1.0), (.18, 3.06, .84), (.82, 3.20, .66)):
        b.solid("Body", both(M.plate((.74 - .05 * abs(y), y, z), (1, 0, .55), (0, .28, 1), np.array([(-.46, .16), (.30, .30), (.46, .04), (.12, -.30), (-.36, -.20)]) * q, .13, .72, .2)), PLATE)
    b.solid("Body", F.scutes([(0, -2.35, 2.55), (0, -2.15, 2.0), (0, -1.65, 1.66), (0, -1.0, 1.72), (0, -.35, 2.06)], [.50, .60, .60, .50], [.30, .16, .10, .10], lambda i: ((0, -1, -.2), (0, -.8, -.7), (0, -.1, -1), (0, 0, -1))[i], .12), SHADE)
    # down the back two rows of tail fins like a night plane's: middle, large, middle, small
    for y, z, q in ((-2.05, 3.32, .62), (-1.35, 3.50, 1.0), (-.55, 3.22, .74), (.12, 3.26, .56), (.78, 3.42, .46)):
        for s in (1, -1):
            cut, fire = C.sword((.20 * s, y, z - .16), (.62 * s * q + .22 * s, y + 1.15 * q, z + 1.12 * q), (1, 0, -.4 * s), .34 * q, .07, -s)
            b.solid("Body", [cut], PLATE if q != .74 else SHADE)
            b.solid("BodyGlow", [fire], LIGHT)

    front, hind = ((.42, .60), .37, .28), ((.50, .82), .40, .26)
    leg(b, "FL", (.84, -1.55, 2.40), (1.16, -1.32, 1.30), (1.12, -2.52, .74), (1.12, -2.96), front)
    leg(b, "FR", (-.84, -1.55, 2.40), (-1.18, -.72, 1.34), (-1.12, -1.02, .66), (-1.12, -1.34), front)
    leg(b, "HL", (.74, 1.70, 2.96), (1.10, .86, 1.72), (1.04, 2.06, 1.02), (1.06, 1.78), hind)
    leg(b, "HR", (-.74, 1.70, 2.96), (-1.10, 1.22, 1.70), (-1.04, 2.60, 1.08), (-1.06, 2.36), hind)

    # ---- a long blade on an arm at each shoulder, folded half out
    for s, tag in ((1, "L"), (-1, "R")):
        m, p = C.side(s), np.array((1.18, -1.30, 3.36))
        b.part("Blade" + tag, "Body", "part", "twitch", tuple(p * (s, 1, 1)))
        b.part("Blade" + tag + "Glow", "Blade" + tag, "glow", glow=LIGHT)
        b.solid("Blade" + tag, [m(M.drum(p, (1, 0, .5), .34, .30)), m(C.rod(p - (.5, 0, .1), p + (.62, .52, .30), .19))], SHADE)
        b.solid("Blade" + tag, [m(M.plate(p + (.16, 0, .30), (.6, 0, 1), (0, 1, 0), [(-.30, .44), (.30, .34), (.34, -.30), (0, -.60), (-.32, -.34)], .14, .7, .2))], PLATE)
        cut, fire = C.sword(p + (.44, .22, .26), p + (2.35, 2.55, 1.22), (-.35, -.10, 1), .40, .11, -1, .26)
        b.solid("Blade" + tag, [m(cut)], STEEL)
        b.solid("Blade" + tag + "Glow", [m(fire), m(M.hoop(p + (.30, 0, .15), (1, 0, .5), .22, .04, .04, 8, 22.5, bevel=1))], LIGHT)
        b.spot("Blade" + tag, (p + (2.2, 2.4, 1.15)) * (s, 1, 1), "Blade" + tag)

    # ---- head: a flat wedge, a mask of three plates, long slits of light, blades for ears
    f = Face(b, (0, -2.92, 2.92), 1.34, LIGHT, 7, gape=27)
    skull = hull([(.38, .46, .50), (.40, -.40, .56), (.68, .02, .22), (.68, -.48, .04), (.46, .42, -.28), (.44, -.52, -.22)], True)
    muzzle = hull([(.24, -.44, .38), (.17, -1.18, .22), (.24, -1.32, .08), (.36, -1.18, -.02), (.36, -1.10, -.18), (.24, -1.30, -.15), (.44, -.5, -.18)], True)
    cheek = hull([(.50, -.72, .02), (.80, -.24, .14), (.80, .06, -.16), (.60, -.50, -.32), (.42, -.4, -.12)])
    head = f.skull([skull, muzzle, *both(cheek)], 330, hide, (96, 20, 110), .046)
    look = np.array((-.50, .84, -.16))
    f.eyes(head, (.42, -.74, .22), look, [(-.42, -.18), (-.24, .14), (.52, .42), (.60, .20), (.10, -.24)], [(-.27, -.12), (-.17, .02), (.42, .31), (.46, .20), (.04, -.13)], (6, 4, 18), (20, 18, 36))
    b.put("HeadGlow", head.inlay([F.window(f.at((0, -1.30, .12)), (0, 1, 0), [(-.15, .10), (.15, .10), (.0, -.12)], deep=.3)], LIGHT, .03, False))
    b.put("Head", head)
    b.solid("Head", f.h(hull([(.10, -1.26, .26), (.15, -.80, .46), (.20, -.30, .70), (.10, .42, .66), (.08, -1.20, .34), (.10, -.78, .56), (.12, -.28, .80), (.05, .36, .76)], True)), PLATE)
    b.solid("Head", f.h(*both(hull([(.18, -.98, .34), (.24, -1.04, .26), (.66, -.62, .50), (.94, .04, .78), (.84, .14, .60), (.60, -.56, .38), (.30, -.70, .56), (.34, .0, .74)]),            # brows that run into the ears
                                 hull([(.40, -1.06, .06), (.44, -1.0, -.12), (.82, -.34, .16), (1.02, .30, .02), (.86, .1, -.24), (.70, -.44, -.18), (.56, -.7, .14)]))), PLATE)
    b.solid("HeadGlow", f.h(*both(M.plate((.70, -.70, .00), (.72, -.7, 0), (0, 0, 1), [(-.24, -.02), (.26, .09), (.26, .02), (-.24, -.07)], .10, .8))), LIGHT)
    b.solid("HeadGlow", f.h(hull([(.03, -1.0, .47), (.045, -.40, .80), (.02, .30, .82), (.0, -.42, .85), (.0, -1.0, .50), (.03, -.40, .70)], True)), LIGHT)
    for s, tag in ((1, "L"), (-1, "R")):
        m = C.side(s)
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(f.at((.52 * s, .06, .6))))
        b.part("Ear" + tag + "Glow", "Ear" + tag, "glow", glow=LIGHT)
        cut, fire = C.sword((.50, -.04, .50), (.86, .92, 1.42), (1, -.1, -.3), .26, .08, -1)
        b.solid("Ear" + tag, f.h(m(cut)), SHADE)
        b.solid("Ear" + tag + "Glow", f.h(m(fire)), LIGHT)
    fang = both(horn([(.25, -1.18, -.10), (.27, -1.28, -.40), (.25, -1.18, -.74)], .10, 5, 3, up=(0, 1, 0), full=.48))
    b.solid("HeadFace", f.h(*fang, *row((.34, -.98, -.14), (.42, -.52, -.14), 4, .06, .22), *row((.05, -1.29, -.12), (.14, -1.28, -.12), 2, .05, .17)), (236, 232, 252))
    f.jaw([hull([(.44, -.20, -.18), (.42, -.28, -.50), (.27, -1.16, -.22), (.25, -1.24, -.38), (.20, -1.06, -.58), (.48, -.55, -.24)], True)], 150, hide, (96, 20, 110))
    b.solid("Jaw", f.j(*both(M.plate((.40, -.66, -.42), (1, -.24, -.12), (0, 0, 1), [(-.44, .14), (.36, .16), (.44, -.02), (.06, -.18), (-.36, -.10)], .10, .7)), hull([(.14, -1.14, -.44), (.10, -1.30, -.52), (0, -1.36, -.74), (.10, -1.0, -.62)], True)), PLATE)
    b.solid("JawFace", f.j(*both(horn([(.18, -1.12, -.26), (.18, -1.18, -.04), (.17, -1.10, .16)], .085, 5, 3, up=(0, 1, 0), full=.45)), *row((.29, -.94, -.24), (.40, -.50, -.24), 4, .055, -.19)), (236, 232, 252))
    b.part("JawGlow", "Jaw", "glow", glow=LIGHT)
    b.solid("JawGlow", f.j(loft([(0, -.34, -.18), (0, -.74, -.14), (0, -1.04, -.17)], [(.20, .06), (.17, .06), (.07, .03)], 6)), LIGHT)

    # ---- the tail: hard wedges on a line of light, a scythe at its end that hangs over the back
    line = curve([(0, 2.35, 3.16), (0, 3.15, 3.10), (.10, 3.95, 3.50), (.18, 4.36, 4.40), (.12, 4.10, 5.30), (0, 3.40, 5.86)], 10)
    for name, up, i0, i1 in (("Tail", "Body", 0, 5), ("Tail2", "Tail", 5, 10)):
        b.part(name, up, "part", "swish", tuple(line[i0]))
        b.part(name + "Glow", name, "glow", glow=LIGHT)
        b.solid(name + "Glow", [loft(line[i0:i1 + 1], np.linspace(.24, .13, 11)[i0:i1 + 1], 6, (1, 0, 0))], LIGHT)
        for i in range(i0, i1):
            p, d = line[i], line[i + 1] - line[i]
            q = .42 - .020 * i
            n = np.cross(d / np.linalg.norm(d), X)
            n = -n if n @ (0, .6, -.8) > 0 else n           # towards the outside of the bow
            b.solid(name, [loft([p + d * .06, p + d * .30, p + d * .92], [(q * .72, q * .72), (q, q * .95), (q * .60, q * .60)], 6, (1, 0, 0))], SHADE if i % 2 else PLATE)
    e, d = line[-1], (line[-1] - line[-2]) / np.linalg.norm(line[-1] - line[-2])
    b.solid("Tail2", [loft([e - d * .22, e + d * .10, e + d * .30], [.20, .34, .24], 8, (1, 0, 0)), M.hoop(e + d * .02, d, .32, .06, .08, 8, 22.5)], PLATE)
    cut, fire = M.blade([e + d * .10, e + (0, -.95, .34), e + (0, -2.05, .06), e + (0, -2.95, -.86)], [.34, .50, .40, 0], .11, X, 8, -1, .30)
    b.solid("Tail2", [cut], STEEL)
    b.solid("Tail2Glow", [fire], LIGHT)
    spur, _ = C.sword(e + d * .12, e + (0, .55, .95), X, .22, .08, 1)
    b.solid("Tail2", [spur], STEEL)
    b.spot("TailTip", e + (0, -2.8, -.7), "Tail2")
    b.spot("ClawFL", (1.12, -3.6, .3), "ShinFL")
    b.spot("ClawFR", (-1.12, -2.0, .3), "ShinFR")
    b.spot("Mouth", f.at((0, -1.1, -.4)), "Jaw")
    b.spot("Heart", (0, -.2, 2.8), "Body")
    return b
