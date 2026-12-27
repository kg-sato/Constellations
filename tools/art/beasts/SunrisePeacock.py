"""SunrisePeacock (Legendary): a sun basilisk. The legs and claws of a raptor, a snake's neck with a hood, a crowned beak with fangs, and a wall of
spear feathers behind it, each with a burning eye.
MOVE: 2.7 s. 0 to .5 it shuts the fan (FinL, FinR) and draws the neck back; .72 the fan snaps open; to 1.4 it stands tall while the eyes burn; 1.62 the
head strikes forward; 2.7 rest.
EFFECT: from the middle outward a ray in gold and coral shoots out of the eyes (EyeTop, then Eye1L and Eye1R to Eye3L and Eye3R), with warm sparks from the
fan; the strike spits cyan sparks from Mouth. The little suns (Suns) circle the crown by themselves; as the fan opens they rise."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, gem, horn, hull, loft, mix, ramp, stroke
from beasts import _face
from beasts import _hair as H
from beasts._trim import thorn

IVORY, SHADE, GOLD, PALE = (255, 250, 236), (206, 190, 214), (255, 188, 40), (255, 228, 124)
TEAL, DEEP, SKY = (20, 150, 176), (10, 62, 104), (96, 224, 232)
CORAL, WINE = (255, 104, 84), (150, 28, 78)
LIGHT, MOUTH, IRON = (112, 246, 255), (140, 26, 70), (54, 34, 60)
SPEAR = [(0, DEEP), (.30, (16, 116, 150)), (.52, CORAL), (.74, (255, 156, 52)), (1, PALE)]
INNER = [(0, DEEP), (.45, TEAL), (.8, SKY), (1, PALE)]


def ivory(c, n):
    return mix(IVORY, SHADE, np.clip(.25 - .7 * n[:, 2], 0, 1))


def gold(c, n):
    return mix(mix(GOLD, PALE, np.clip(n[:, 2], 0, 1)), (222, 118, 24), np.clip(.08 - n[:, 2], 0, 1) * .8)


def teal(c, n):
    return mix(mix(TEAL, SKY, np.clip(n[:, 2] * .8, 0, 1)), DEEP, np.clip(.10 - n[:, 2], 0, 1) * .8)


def build():
    b = F.Beast("SunrisePeacock", "Legendary", 7.8, 7.0)

    # ---- body: lean, level, a runner's
    b.part("Body", None, "part", "breathe", (0, .1, 2.8))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    body = F.skin([
        loft([(0, 1.45, 2.72), (0, .95, 2.75), (0, .25, 2.75), (0, -.45, 2.90), (0, -1.0, 3.25), (0, -1.25, 3.65)],
             [(.50, .46), (.82, .70), (.96, .84), (.92, .84), (.70, .66), (.52, .50)], 8, square=.88),
        *both(blob((.46, .10, 2.90), (.50, .86, .58)))], 260, .05, 2, True).paint(ivory)
    for i, y in enumerate((-.55, -.05, .45, .95)):          # gold bars along the flank
        body.mark(stroke((0, y, 2.95 - .03 * i), (-1, 0, 0), [(.22, .42), (.0, .10), (-.22, -.30)], (.03, .18, .02)), GOLD)
    b.put("Body", body)
    BREAST = [(0, SHADE), (.55, IVORY), (1, PALE)]
    b.put("Body", H.fur(body, [[(.62, -.85, 2.42), (0, -1.05, 2.40), (-.62, -.85, 2.42)], [(.70, -.95, 2.86), (0, -1.25, 2.82), (-.70, -.95, 2.86)]], (0, .35, -1), .80, 4, BREAST, "covert", 3), studs=False)
    b.put("Body", H.fur(body, [[(.60, 1.00, 3.30), (0, 1.05, 3.50), (-.60, 1.00, 3.30)], [(.72, .40, 3.50), (0, .40, 3.70), (-.72, .40, 3.50)], [(.60, -.25, 3.62), (0, -.25, 3.85), (-.60, -.25, 3.62)]], (0, 1, -.1), .95, 5, BREAST, "covert", 4), studs=False)

    # ---- legs
    for s, tag, dy in ((1, "L", -.36), (-1, "R", .20)):
        hip = np.array((.62 * s, .25, 2.70))
        knee, heel, foot = hip + (.18 * s, -.44 + dy, -.84), hip + (.16 * s, .34 + dy, -1.52), hip + (.18 * s, -.10 + dy, -2.70)
        b.part("Leg" + tag, "Body", "part", "leg", tuple(hip))
        thigh = F.skin([loft([hip + (-.1 * s, .05, .3), hip, hip * .5 + knee * .5, knee, knee * .5 + heel * .5], [(.36, .46), (.52, .70), (.50, .62), (.42, .48), (.26, .28)], 8, (0, -1, 0))], 100, .05, 1).paint(ivory)
        for i in range(3):
            thigh.mark(stroke(hip * (.72 - .22 * i) + knee * (.28 + .22 * i), (-s, 0, 0), [(-.5, .14), (0, -.06), (.5, .10)], (.03, .13, .03)), GOLD, False)
        b.put("Leg" + tag, thigh)
        toes, claws = F.talons(foot[0], foot[1], l=1.95, r=.23, h=.36)
        b.solid("Leg" + tag, [loft([knee * .8 + heel * .2, heel, heel * .4 + foot * .6, foot + (0, 0, .2)], [.28, .26, .20, .25], 7, (0, -1, 0)), *toes], teal)
        for q in (.10, .36, .62):
            p = heel * (1 - q) + foot * q
            b.solid("Leg" + tag, [hull([p + (x * .19, y, z) for x, y, z in ((-1, -.10, .18), (1, -.10, .18), (-.7, -.28, .14), (.7, -.28, .14), (-1.1, -.08, -.10), (1.1, -.08, -.10), (0, -.36, -.22))])], gold)
        b.solid("Leg" + tag, claws + [horn([heel + (0, .12, 0), heel + (0, .46, .06), heel + (0, .64, .34)], .13, 4, 3, up=(1, 0, 0), full=.4)], IRON)

    # ---- the snake's neck and its hood
    b.part("Neck", "Body", "part", "nod", (0, -1.05, 3.45))
    b.part("NeckGlow", "Neck", "glow", glow=LIGHT)
    line = curve([(0, -.90, 3.30), (0, -1.55, 4.00), (0, -1.45, 4.85), (0, -.98, 5.60), (0, -1.10, 6.35), (0, -1.70, 6.70)], 10)
    thick = np.interp(np.linspace(0, 1, 11), [0, .3, .7, 1], [.56, .48, .40, .38])
    b.put("Neck", F.skin([loft(line, [(t, t * 1.06) for t in thick], 8, (0, 1, 0))], 190, .045, 1).paint(teal))
    b.solid("Neck", F.scutes(line[1:9], thick[1:9] * .78, thick[1:9] * .98, lambda i: (0, -1, -.15)), gold)
    for i in range(1, 9):                                   # blades down the nape: large, small, middle
        p, t, _ = F.along(line, i)
        up = np.cross((1, 0, 0), t)
        up, q = up if up[1] > 0 else -up, (1.0, .5, .74)[i % 3]
        b.solid("Neck", [thorn(p + up * thick[i] * .9, p + up * (thick[i] + .52 * q) - t * .34 * q, t, .24 * q, .45)], gold if i % 3 == 0 else ivory)
    hood = []
    for i, (z, w) in enumerate(((6.30, .55), (5.90, 1.10), (5.30, 1.30), (4.70, 1.02), (4.20, .50))):
        p = line[int(np.argmin(abs(line[:9, 2] - z)))]
        hood.append([(x * w, p[1] + .12 + .16 * abs(x) ** 2 * -1, z + .10 * abs(x)) for x in np.linspace(.18, 1, 4)])
    from beasts._insect import sheet
    b.put("Neck", F.bare(both(sheet(hood, .14))).paint(lambda c, n: ramp([(0, DEEP), (.45, TEAL), (.8, SKY), (1, PALE)], abs(c[:, 0]) / 1.32)), studs=False)
    for z, w in ((5.90, .74), (5.30, .86), (4.74, .66)):    # the marks of a cobra
        p = line[int(np.argmin(abs(line[:9, 2] - z)))]
        b.solid("NeckGlow", both(hull([(w + x, p[1] + .12 - .16 * (w / 1.3) ** 2 + y, z + .07 + q) for x, q in ((-.20, -.06), (0, .15), (.20, .10), (.02, -.14)) for y in (-.12, .10)])), LIGHT)
    # a pectoral of gold with a stone, like a pharaoh's
    b.solid("Body", [hull([np.array(p) + q for p in ((x * .74, -.96 - .20 * (1 - x * x), 3.62 - .42 * (1 - x * x)), (x * .92, -.98 - .32 * (1 - x * x), 3.22 - .72 * (1 - x * x)), (x2 * .74, -.96 - .20 * (1 - x2 * x2), 3.62 - .42 * (1 - x2 * x2)), (x2 * .92, -.98 - .32 * (1 - x2 * x2), 3.22 - .72 * (1 - x2 * x2))) for q in ((0, -.12, 0), (0, .10, .04))])
                     for x, x2 in ((-1, -.52), (-.48, -.02), (.02, .48), (.52, 1))], gold)
    b.solid("BodyGlow", [gem((0, -1.42, 2.86), (0, -1, -.35), 4, .30, .16, .12)], LIGHT)

    # ---- head: a hooked beak with fangs, under a crown of sun rays
    f = _face.Face(b, (0, -1.85, 6.72), 1.10, LIGHT, 6, "Neck", (0, -.34, -.16), 24)
    h = f.h
    skull = hull([(.30, .52, .40), (.38, -.34, .48), (.54, .05, .12), (.52, -.44, .0), (.40, .44, -.32), (.36, -.50, -.28), (.20, .68, .08)], True)
    head = f.skull([skull], 130, teal, MOUTH, .04)
    f.eyes(head, (.42, -.44, .14), (-.62, .76, -.14), [(-.40, -.13), (-.26, .13), (.34, .28), (.50, .08), (.08, -.25)], [(-.27, -.08), (-.16, .06), (.25, .19), (.30, .04), (.03, -.13)], IRON, DEEP)
    b.put("Head", head)
    b.solid("Head", h(*both(hull([(.05, -.60, .38), (.10, -.92, .28), (.50, -.56, .46), (.98, .36, .74), (.60, -.26, .32), (.10, -.82, .18), (.24, -.08, .54), (.50, .24, .60)]))), gold)
    b.solid("Head", h(*both(hull([(.40, -.42, -.10), (.60, -.10, .0), (.92, .44, -.30), (.56, .12, -.34), (.40, -.36, -.32)]))), ivory)
    beak = hull([(.22, -.42, .22), (.08, -.62, .34), (.26, -.44, -.12), (.11, -1.30, .24), (.18, -1.24, -.06), (.05, -1.54, .10), (.07, -1.56, -.12)], True)
    hook = horn([(0, -1.34, .08), (0, -1.62, -.02), (0, -1.68, -.32), (0, -1.56, -.56)], .15, 5, 4, up=(1, 0, 0), full=.5)
    b.solid("Head", h(beak, hook), lambda c, n: np.where((c[:, 1] < f.at((0, -1.38, 0))[1])[:, None], np.array(IRON, float), gold(c, n)))
    b.solid("HeadFace", h(*both(horn([(.20, -.86, -.08), (.23, -.92, -.34), (.20, -.84, -.62)], .075, 5, 3, up=(0, 1, 0), full=.45), horn([(.17, -1.12, -.06), (.18, -1.14, -.24)], .05, 4, 1, up=(0, 1, 0), full=0))), IVORY)
    b.solid("Head", h(*both(hull([(.13, -.84, .22), (.19, -.80, .16), (.15, -.98, .16), (.18, -.96, .10), (.08, -.9, .15)]))), IRON)
    f.jaw([hull([(.28, -.32, -.14), (.24, -.40, -.36), (.14, -1.16, -.16), (.05, -1.36, -.14), (.08, -1.06, -.34)], True)], 60, gold, MOUTH)
    b.solid("Jaw", f.j(loft([(0, -.45, -.10), (0, -.95, -.06), (0, -1.30, .02)], [(.09, .04), (.07, .03), (.05, .03)], 5), *[horn([(0, -1.26, .01), (x, -1.52, .06), (x * 2.4, -1.76, .0)], .05, 4, 2, up=(0, 0, 1), full=0) for x in (-.05, .05)]), (246, 80, 110))
    # the crown: a band and five rays
    band = [(math.sin(a) * .42, .06 - math.cos(a) * .40, .50) for a in np.linspace(0, 2 * math.pi, 9)]
    b.solid("Head", h(*[hull([np.array(p) + q for p in (p0, p1) for q in ((0, 0, -.12), (0, 0, .14), tuple(np.array((p[0], p[1] - .06, 0)) * .22 + (0, 0, .02)))]) for p0, p1 in zip(band, band[1:])]), gold)
    for a, long in ((0, .86), (-52, .70), (52, .70), (-104, .56), (104, .56), (180, .62)):
        d = np.array((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
        o, t = np.array((0, .06, .58)) + d * .44, np.cross(d, (0, 0, 1))
        b.solid("Head", h(hull([o - t * .13, o + t * .13, o + d * .08, o - d * .07, o + (0, 0, long * .42) + t * .17 + d * .06, o + (0, 0, long * .42) - t * .17 + d * .06, o + (0, 0, long * .45) + d * .14, o + d * .22 + (0, 0, long)])), gold)
        if abs(a) < 60:
            b.solid("HeadGlow", h(gem(o + d * .15 + (0, 0, long * .36), d, 4, .12, .07, .06)), LIGHT)

    # little suns that circle round the crown
    c0 = f.at((0, .06, .98))
    b.part("Suns", "Head", "part", "orbit", tuple(c0))
    b.part("SunsGlow", "Suns", "glow", glow=LIGHT)
    for i in range(4):
        a = i * math.pi / 2 + .4
        d = np.array((math.cos(a), math.sin(a), 0))
        p = c0 + d * 1.12 + (0, 0, .10 * (-1) ** i)
        b.solid("Suns", [gem(p, d, 6, .24, .13, .05)], gold)
        b.solid("SunsGlow", [gem(p, d, 4, .12, .10, .09, 45)], LIGHT)

    # ---- the fan: nine spears with burning eyes, a shield of short feathers before them
    b.part("Tail", "Body", "part", "sway", (0, 1.30, 2.90))
    b.part("TailGlow", "Tail", "glow", glow=LIGHT)
    for tag, s in (("L", 1), ("R", -1)):
        b.part("Fin" + tag, "Body", "part", "fan", (.25 * s, 1.35, 2.90))
        b.part("Fin" + tag + "Glow", "Fin" + tag, "glow", glow=LIGHT)
    root, back = np.array((0, 1.30, 2.75)), .34
    for i, a in enumerate((0, 19, 38, 57, 76, -19, -38, -57, -76)):
        name = "Tail" if a == 0 else "FinL" if a > 0 else "FinR"
        q = math.radians(a)
        d = H.unit((math.sin(q), back, math.cos(q)))
        n = H.unit(np.array((0, -1, .30)) - d * (np.array((0, -1, .30)) @ d))
        side, long = np.cross(d, n), 5.45 - .24 * (abs(a) / 38) ** 2
        o = root + d * .20 - n * (.10 + .05 * (i % 2))
        path = curve([o, o + d * long * .5 - n * .10, o + d * long + n * .16], 6)
        w = np.array((.10, .13, .18, .32, .60, .44, 0)) * 1.26
        b.put(name, F.bare([loft(path, [(x, .05 + .10 * x) if x else 0 for x in w], 4, n, 0)]).paint(lambda c, m: ramp(SPEAR, np.linalg.norm(c - o, axis=1) / long)), studs=False)
        for e in (1, -1):                                   # barbs that turn the leaf into a spearhead
            m = path[4]
            b.solid(name, [hull([m + side * e * .50 - d * .30, m + side * e * .60 + d * .20, m + side * e * 1.02 - d * .52, m + side * e * .52 - d * .02 + n * .10, m + side * e * .52 - d * .02 - n * .08])], gold)
        m = path[4] + d * .05
        b.solid(name, [hull([m + side * x * .40 + d * y * .56 + n * z for x, y in ((-1, 0), (-.5, .8), (.5, .8), (1, 0), (.5, -.8), (-.5, -.8)) for z in (-.10, .13)])], WINE)
        b.solid(name + "Glow", [hull([m + side * x * .27 + d * y * .40 + n * z for x, y in ((-1, .1), (0, 1), (1, .1), (0, -.8)) for z in (.10, .16)] + [m + n * .22, m - n * .15] + [m + side * x * .24 + d * y * .36 - n * .14 for x, y in ((-1, .1), (0, 1), (1, .1), (0, -.8))])], LIGHT)
        b.spot("EyeTop" if a == 0 else "Eye%d%s" % (abs(a) // 19, "L" if a > 0 else "R"), m + n * .25, name)
    for a in (-84, -63, -42, -21, 0, 21, 42, 63, 84):
        name = "Tail" if a == 0 else "FinL" if a > 0 else "FinR"
        q = math.radians(a)
        d = H.unit((math.sin(q), back * .8, math.cos(q)))
        b.put(name, H.feather(root + d * .15 + (0, -.16 - .03 * (a % 42 == 0), 0), d, 2.95 if a % 42 else 3.20, .58, INNER, (0, -1, .3), .05, 0, 8), studs=False)
        if a % 42 == 0:
            b.put(name, H.feather(root + d * .1 + (0, -.34, 0), d, 1.70, .60, INNER, (0, -1, .3), .05, 0, 8), studs=False)

    # ---- short wings, folded over the flank: three rows of feathers that lie on each other
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else H.mirror
        b.part("Wing" + tag, "Body", "part", "flap", (.86 * s, -.45, 3.20))
        for x, y, z, count, step, long, wide, cols, drop in ((.90, .02, 2.98, 5, .15, 1.75, .25, INNER, -.12), (.99, -.24, 3.08, 5, .17, 1.20, .25, [(0, TEAL), (.6, SKY), (1, PALE)], -.22), (1.05, -.52, 3.16, 4, .20, .85, .26, [(0, SHADE), (.4, IVORY), (.8, IVORY), (1, GOLD)], -.30)):
            for i in range(count):                          # the lowest feather first, each next one a little over it
                q = i / (count - 1)
                b.put("Wing" + tag, m(H.feather((x + .05 * q - .10 * (1 - q), y + .12 * q, z - .42 + step * i), (.10, 1, drop - .22 * (1 - q)), long * (.82 + .18 * q), wide, cols, (1, 0, .35), .03, 0, 6)), studs=False)

    b.spot("Mouth", f.at((0, -1.4, -.35)), "Jaw")
    return b
