"""NebulaDragon (Celestial): a mighty dragon with a long neck and tail, silver horns, and wings that hold a glowing nebula."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, gem, horn, hull, loft, mix, move, ramp, star, stroke, window

HIDE, TOP, DEEP = (78, 48, 160), (124, 86, 214), (34, 20, 84)
SILVER, STEEL, BONE = (232, 232, 250), (150, 146, 196), (250, 246, 255)
GLOW, MOUTH = (255, 120, 244), (150, 34, 120)
NEBULA = [(0, (44, 24, 112)), (.35, (104, 36, 176)), (.62, (196, 52, 200)), (.85, (255, 120, 214)), (1, (255, 196, 236))]


def hide(c, n):
    return mix(mix(HIDE, TOP, np.clip(n[:, 2], 0, 1) * .85), DEEP, np.clip(-n[:, 2], 0, 1) * .7)


def silver(c, n):
    return mix(STEEL, SILVER, .5 + .5 * n[:, 2])


def leg(b, tag, hip, knee, hock, foot, r):
    up, low, claws = F.limb(hip, knee, hock, foot, r, (190, 300), w=1.12, l=1.35, h=.5, toes=4, claw=1.25)
    s = 1 if hip[0] > 0 else -1
    h, k, w = (np.array(p, float) for p in (hip, knee, hock))
    up.paint(hide)
    low.paint(hide)
    look, mid = (-s, 0, 0), h * .55 + k * .45
    for q, at in ((.34, (0, -.02, -.10)), (.17, (0, -.36, -.44)), (.15, (0, .32, -.42))):
        up.mark(F.at(mid + at, star((0, 0, 0), look, 4, q, q * .28)), SILVER, False)
    b.leg(tag, hip, knee, up, low)
    b.solid("Shin" + tag, claws, silver)
    # armour: three plates that overlap down the shoulder or haunch, and a spur at the elbow or heel
    for i in range(3):
        c, a = h + (k - h) * (.02 + .20 * i) + (s * r[0][0] * .62, 0, .22 - .06 * i), .52 - .09 * i
        b.solid("Leg" + tag, [hull([c + (s * x, y * a, z * a) for x, y, z in ((-.12, -1, .55), (-.12, 1, .55), (.16, -.72, .42), (.16, .72, .42), (.24, -.5, -.34), (.24, .5, -.34), (.10, 0, -1.05), (-.12, -.9, -.4), (-.12, .9, -.4))])], silver)
    if tag[0] == "F":                                       # greaves down the front of the shin
        d = (w - k) / np.linalg.norm(w - k)
        f = np.array((0, -1, 0)) + d * d[1]
        f /= np.linalg.norm(f)
        for i in range(2):
            c, a = k * (.80 - .42 * i) + w * (.20 + .42 * i) + f * r[1] * .62, r[1] * (.92 - .12 * i)
            b.solid("Shin" + tag, [hull([c + (x * a, 0, 0) + d * y * a + f * z for x, y, z in ((-.9, -.8, -.1), (.9, -.8, -.1), (-.62, -.62, .16), (.62, -.62, .16), (0, 1.0, .12), (-.7, .4, -.1), (.7, .4, -.1), (0, -1.05, .20))])], silver)
    back = k + (0, r[1] * .55, 0) if tag[0] == "F" else w + (0, r[2] * .5, 0)
    b.solid("Shin" + tag, [horn([back, back + (0, .32, .10), back + (0, .66, .42)], .16, 4, 3, up=(1, 0, 0), full=.4)], silver)


def wing(b, tag, s):
    b.part("Wing" + tag, "Body", "part", "flap", (.62 * s, -.75, 4.05))
    b.part("Wing" + tag + "Glow", "Wing" + tag, "glow", glow=GLOW)
    m = (lambda q: q) if s > 0 else flip
    root, elbow, wrist = (.45, -.75, 3.85), (2.05, .35, 5.35), (2.75, -.55, 7.05)
    tips = [[wrist, (3.9, -.25, 8.35), (5.35, .75, 8.75)], [wrist, (4.25, .55, 7.35), (5.75, 1.95, 6.85)], [wrist, (3.95, 1.25, 6.25), (5.0, 2.95, 5.0)], [wrist, (3.15, 1.45, 5.35), (3.7, 3.35, 3.7)]]
    inner = [elbow, (1.75, 1.45, 4.5), (1.75, 2.85, 3.35)]
    side = [root, (.62, .55, 3.75), (.72, 1.75, 3.45)]
    edge = lambda p: np.linalg.norm(p - np.array(wrist) * (s, 1, 1), axis=1)                                    # noqa: E731
    stars = []
    webs = [(tips[0], tips[1], 0), (tips[1], tips[2], 1), (tips[2], tips[3], 2), (tips[3], [wrist, *inner], 3), (inner, side, 4)]
    for a, c, i in webs:
        shape, grid, n = F.web(a, c, sag=(.26, .26, .26, .20, .22)[i], billow=.12)
        far = np.linalg.norm(grid[-1] - grid[0].mean(0), axis=1).max()
        o = grid[0].mean(0) * (s, 1, 1)
        b.put("Wing" + tag, F.bare([m(shape)]).paint(lambda p, q: ramp(NEBULA, np.linalg.norm(p - o, axis=1) / far * 1.04)), studs=False)
        for r, u, q in (((3, 2, .24), (4, 1, .13)), ((4, 2, .20), (2, 3, .12)), ((3, 1, .15), (4, 3, .22)), ((3, 2, .17),), ((3, 2, .14),))[i]:
            stars.append(m(gem(grid[r, u], n, 4, q, q * .26, .07, 20 * i)))
    b.solid("Wing" + tag + "Glow", stars, GLOW)
    # bones: a strong arm, four long fingers, claws at the wrist and at every tip
    arm = F.skin([m(loft(curve([root, (1.2, -.05, 4.75), elbow], 4), [.34, .36, .30, .27, .28], 7, (0, 1, 0))), m(loft([elbow, (2.45, -.1, 6.2), wrist], [.28, .22, .25], 7, (0, 1, 0)))], 170, .05, 1)
    b.put("Wing" + tag, arm.paint(hide))
    for i, t in enumerate(tips):
        b.solid("Wing" + tag, [m(loft(curve(t, 4), [.15, .125, .10, .075, .04], 5, (0, 1, 0)))], hide)
        e = np.array(t[-1], float)
        d = (e - t[-2]) / np.linalg.norm(e - t[-2])
        b.solid("Wing" + tag, [m(horn([e - d * .12, e + d * .22, e + d * .44 + (0, 0, -.12)], .085, 4, 2, up=(0, 1, 0), full=.3))], silver)
    b.solid("Wing" + tag, [m(horn([wrist, (2.75, -.95, 7.35), (2.55, -1.30, 7.85)], .17, 5, 4, up=(1, 0, 0), full=.45)), m(horn([elbow, (2.25, .70, 5.75), (2.35, 1.05, 6.15)], .12, 4, 3, up=(1, 0, 0), full=.4))], silver)


def build():
    b = F.Beast("NebulaDragon", "Celestial", 8.0, 11.5)

    # ---- body
    b.part("Body", None, "part", "breathe", (0, .2, 3.2))
    b.part("BodyGlow", "Body", "glow", glow=GLOW)
    body = F.skin([
        loft([(0, -2.0, 3.55), (0, -1.4, 3.45), (0, -.55, 3.3), (0, .4, 3.15), (0, 1.2, 3.08), (0, 1.9, 3.05), (0, 2.6, 2.95)],
             [(.66, .66, .72), (.98, .84, 1.02), (1.04, .82, 1.06), (.86, .68, .78), (.72, .60, .60), (.84, .68, .66), (.46, .44, .42)], 8, square=.88),
        *both(blob((.54, -1.15, 3.95), (.42, .72, .42), (8, 0, 0)), blob((.62, 1.75, 3.2), (.46, .80, .62))),
        loft([(0, -1.3, 3.6), (0, -1.75, 4.0), (0, -2.05, 4.45)], [.84, .76, .62], 8)], 480, sym=True).paint(hide)
    # its back is the night itself: a dark cape with a jagged border, bright stars on the flank
    look = (-1, 0, 0)
    body.mark([window((0, .4, 4.2), look, [(-3, .9), (3, .9), (3, -.62), (-3, -.62)])], DEEP, **F.ROUND)
    for i, y in enumerate((-.62, -.05, .5, 1.05, 1.6)):
        body.mark([window((0, y, 3.62), look, [(-.27, .06), (.27, .06), (.05, -.42 - .16 * (i % 2))])], DEEP, **F.ROUND)
    for y, z, q in ((.02, 3.0, .30), (.62, 3.16, .20), (1.02, 2.92, .13)):
        body.mark(F.at((0, y, z), star((0, 0, 0), look, 4, q, q * .28)), SILVER)
    b.put("Body", body)
    belly = [(0, -2.02, 3.7), (0, -1.95, 3.15), (0, -1.55, 2.65), (0, -.95, 2.42), (0, -.3, 2.42), (0, .35, 2.5), (0, 1.0, 2.6)]
    b.solid("Body", F.scutes(belly, [.52, .60, .66, .62, .54, .46, .40], [.34, .30, .16, .10, .10, .10, .10], lambda i: (0, -1, -.1) if i < 1 else (0, -.75, -.7) if i < 2 else (0, -.15, -1)), silver)
    b.solid("BodyGlow", [gem((0, -2.44, 3.42), (0, -1, -.12), 4, .40, .15, .14)], GLOW)
    for i, y in enumerate((-.95, -.35, .28, .90, 1.50, 2.10)):
        z, q = (4.16, 3.98, 3.72, 3.58, 3.60, 3.46)[i], (.95, 1.0, .9, .78, .72, .62)[i]
        fin = hull([(-.12, y - .24 * q, z - .2), (.12, y - .24 * q, z - .2), (-.12, y + .30 * q, z - .2), (.12, y + .30 * q, z - .2), (-.07, y + .16 * q, z + .42 * q), (.07, y + .16 * q, z + .42 * q), (0, y + .72 * q, z + .82 * q)])
        b.solid("BodyGlow" if i % 2 else "Body", [fin], GLOW if i % 2 else silver)

    front, hind = ((.68, .88), .44, .29), ((.58, .88), .48, .33)
    leg(b, "FL", (.98, -1.3, 3.2), (1.38, -.92, 1.96), (1.24, -1.72, .86), (1.24, -2.10), front)
    leg(b, "FR", (-.98, -1.3, 3.2), (-1.38, -.58, 1.92), (-1.24, -1.14, .84), (-1.24, -1.46), front)
    leg(b, "HL", (.80, 1.75, 3.05), (1.10, 1.24, 1.86), (1.06, 2.34, 1.10), (1.10, 2.10), hind)
    leg(b, "HR", (-.80, 1.75, 3.05), (-1.10, 1.04, 1.86), (-1.06, 1.94, 1.06), (-1.10, 1.64), hind)

    # ---- neck, a part of its own: it nods first, the head on top of it a little later
    b.part("Neck", "Body", "part", "nod", (0, -1.75, 4.1))
    b.part("NeckGlow", "Neck", "glow", glow=GLOW)
    line = curve([(0, -1.55, 3.85), (0, -2.12, 4.75), (0, -2.10, 5.65), (0, -2.35, 6.45), (0, -2.95, 6.95)], 8)
    thick = np.linspace(.76, .50, 9)
    b.put("Neck", F.skin([loft(line, [(t, t * 1.08) for t in thick], 8, (0, 1, 0))], 230, .05).paint(hide))
    b.solid("Neck", F.scutes(line[:8], thick * .72, thick * .98, lambda i: (0, -1, -.25)), silver)
    for i in range(1, 8):
        p, t, _ = F.along(line, i)
        up = np.cross((1, 0, 0), t)
        up = up if up[1] > 0 else -up
        q = .72 - .05 * i
        r = p + up * thick[i] * .9
        b.solid("NeckGlow" if i % 2 else "Neck", [hull([r + (e * .10, 0, 0) + t * f * q for e in (-1, 1) for f in (-.30, .30)] + [r + up * .92 * q - t * .42 * q, r + up * .4 * q + (.05, 0, 0), r + up * .4 * q - (.05, 0, 0)])], GLOW if i % 2 else silver)

    # ---- head
    P, K = np.array((0, -3.05, 7.10)), 1.34

    def h(*shapes):
        return [(move(s, rot=(8, 0, 0))[0] * K + P, s[1]) for s in shapes]

    b.part("Head", "Neck", "part", "nod", tuple(P + (0, .2, -.05)))
    skull = hull([(.34, .48, .46), (.44, -.36, .56), (.60, .02, .20), (.60, -.46, .04), (.42, .42, -.26), (.42, -.55, -.20)], True)
    muzzle = hull([(.28, -.40, .44), (.17, -1.62, .20), (.24, -1.86, .16), (.28, -1.80, -.02), (.26, -1.76, -.14), (.18, -1.94, -.04), (.42, -.5, -.18)], True)
    ridge = hull([(.12, -.36, .66), (.10, -1.30, .32), (.20, -1.2, .16), (.24, -.36, .40)], True)
    snout = hull([(.10, -1.60, .22), (.24, -1.66, .22), (.12, -1.86, .30), (.24, -1.84, .24), (.14, -1.96, .10), (.26, -1.92, .06)])
    brow = hull([(.10, -.66, .44), (.16, -.94, .40), (.58, -.58, .62), (.72, -.12, .78), (.62, -.40, .44), (.14, -.86, .28), (.36, -.12, .64)])
    cheek = hull([(.40, -.76, .0), (.68, -.30, .12), (.74, .10, -.10), (.60, -.30, -.34), (.36, -.4, -.12)])
    head = F.skin(h(skull, muzzle, ridge, *both(brow, cheek, snout)), 520, .038, 1, True).paint(hide)
    head.c = [np.array(MOUTH, float) if F.normal(q)[2] < -.55 and q.mean(0)[1] < P[1] - .42 * K and q.mean(0)[2] < P[2] else c for q, c in zip(head.q, head.c)]
    look = np.array((-.50, .84, -.18))
    eye = h((np.array([(.40, -.72, .22)]), []))[0][0][0]
    head.mark([window(eye, look, [(-.34, -.10), (-.20, .14), (.30, .26), (.36, .02), (.05, -.20)], deep=.8)], (18, 10, 44))
    b.part("HeadFace", "Head", "face")
    b.part("HeadGlow", "Head", "glow", glow=GLOW)
    light = head.inlay([window(eye, look, [(-.24, -.07), (-.14, .06), (.22, .16), (.24, .04), (.02, -.09)], deep=.8)], GLOW, .035)
    b.put("HeadGlow", light)
    b.solid("HeadGlow", h(gem((0, -.66, .56), (0, -.6, .8), 4, .26, .09, .10)), GLOW)
    b.put("Head", head)
    for s in "LR":
        b.lid(s, light, DEEP)
    # horns: a great pair that sweeps back, a second pair below, thorns on the cheeks
    b.solid("Head", h(*both(horn([(.36, .10, .50), (.62, .62, .92), (.78, 1.35, 1.12), (.66, 2.15, 1.62)], .22, 6, 6, up=(0, 0, 1), full=.45),
                            horn([(.50, .20, .18), (.86, .66, .30), (1.06, 1.20, .24), (1.06, 1.68, .48)], .15, 5, 4, up=(0, 0, 1), full=.42),
                            horn([(.58, .02, -.12), (.86, .36, -.22), (.96, .78, -.14)], .11, 4, 3, up=(0, 0, 1), full=.4),
                            horn([(.13, -1.70, .26), (.15, -1.62, .46), (.14, -1.42, .62)], .07, 4, 3, up=(1, 0, 0), full=.4))),
            lambda c, n: ramp([(0, (120, 112, 176)), (.35, SILVER), (1, BONE)], (c[:, 1] - P[1]) / 2.0) * (1 + .06 * n[:, 2:]))
    b.solid("HeadFace", h(*both(horn([(.21, -1.74, -.06), (.23, -1.80, -.28), (.21, -1.74, -.46)], .075, 5, 3, up=(0, 1, 0), full=.45),
                                *[horn([(.27 + .025 * i, -1.50 + .17 * i, -.12), (.27 + .025 * i, -1.50 + .17 * i, -.32 + .015 * i)], .058, 4, 1, up=(0, 1, 0), full=0) for i in range(6)],
                                horn([(.08, -1.88, -.05), (.08, -1.90, -.24)], .05, 4, 1, up=(0, 1, 0), full=0))), BONE)
    hinge = np.array((0, -.30, -.20))
    b.part("Jaw", "Head", "part", "snap", tuple(h((hinge[None], []))[0][0][0]))
    open_ = lambda *q: h(*[move(s, rot=(25, 0, 0), about=hinge) for s in q])                                    # noqa: E731
    jaw = F.skin(open_(hull([(.38, -.18, -.18), (.34, -.28, -.46), (.19, -1.70, -.22), (.17, -1.76, -.34), (.12, -1.56, -.50), (.40, -.55, -.24)], True)), 150, .035, 1, True).paint(hide)
    a = math.radians(33)
    jaw.c = [np.array(MOUTH, float) if F.normal(q) @ np.array((0, -math.sin(a), math.cos(a))) > .8 else c for q, c in zip(jaw.q, jaw.c)]
    b.put("Jaw", jaw)
    b.solid("Jaw", open_(*both(horn([(.24, -.70, -.40), (.32, -.60, -.66), (.34, -.34, -.90)], .10, 4, 3, up=(1, 0, 0), full=.4)), horn([(0, -1.46, -.44), (0, -1.50, -.72), (0, -1.30, -.98)], .11, 4, 3, up=(1, 0, 0), full=.4)), silver)
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", open_(*both(horn([(.12, -1.62, -.24), (.12, -1.66, -.06), (.11, -1.60, .08)], .06, 5, 3, up=(0, 1, 0), full=.45),
                                   *[horn([(.20 + .028 * i, -1.40 + .19 * i, -.24), (.20 + .028 * i, -1.40 + .19 * i, -.06)], .052, 4, 1, up=(0, 1, 0), full=0) for i in range(5)])), BONE)
    b.part("JawGlow", "Jaw", "glow", glow=GLOW)
    b.solid("JawGlow", open_(loft([(0, -.30, -.16), (0, -.80, -.14), (0, -1.24, -.17), (0, -1.46, -.22)], [(.19, .06), (.17, .06), (.11, .04), (.04, .02)], 6)), GLOW)

    # ---- tail in two parts, a blade of light at its end
    b.part("Tail", "Body", "part", "swish", (0, 2.4, 2.98))
    b.part("Tail2", "Tail", "part", "swish", (.62, 4.55, 2.18))
    b.part("Tail2Glow", "Tail2", "glow", glow=GLOW)
    line = curve([(0, 2.2, 3.0), (.12, 3.3, 2.72), (.52, 4.4, 2.22), (1.12, 5.3, 2.05), (1.62, 6.05, 2.45), (1.72, 6.45, 3.25)], 12)
    r = np.linspace(.50, .12, 13)
    b.put("Tail", F.skin([loft(line[:7], [(q, q * 1.05) for q in r[:7]], 8)], 140, .05).paint(hide))
    b.put("Tail2", F.skin([blob(line[6], (r[6] * .98,) * 3), loft(line[6:], [(q, q * 1.05) for q in r[6:]], 8)], 150, .045).paint(hide))
    for i in range(1, 12):
        p, t, side = F.along(line, i)
        up = np.cross(side, t)
        up = up if up[2] > 0 else -up
        q, part = .62 - .032 * i, "Tail" if i < 6 else "Tail2"
        o = p + up * r[i] * .9
        b.solid(part, [hull([o + side * e * .09 + t * f * q for e in (-1, 1) for f in (-.28, .30)] + [o + up * .74 * q + t * .55 * q])], silver)
    e, t, side = F.along(line, 12)
    up = np.cross(side, t)
    for s_ in (1, -1):
        b.solid("Tail2", [hull([e - t * .30 + side * s_ * .05, e + t * .10 + side * s_ * .62, e + t * .06 + side * s_ * .10, e + t * .95 + side * s_ * .26, e + up * .10, e - up * .10])], silver)
    b.solid("Tail2Glow", [hull([e - t * .05 + side * .16, e - t * .05 - side * .16, e + t * 1.35, e + t * .35 + up * .17, e + t * .35 - up * .17])], GLOW)

    wing(b, "L", 1)
    wing(b, "R", -1)
    b.spot("Mouth", h((np.array([(0, -1.70, -.45)]), []))[0][0][0], "Jaw")
    b.spot("WingL", (4.0, 1.2, 6.6), "WingL")
    b.spot("WingR", (-4.0, 1.2, 6.6), "WingR")
    b.spot("Heart", (0, -2.5, 3.42), "Body")
    b.spot("TailTip", e + t * 1.2, "Tail2")
    return b
