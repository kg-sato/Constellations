"""NeonAxolotl (Mythic): a water monster that broke out of its tank. Six branching gill horns burn at their tips, neon bands run over its back, webs between
its claws, a tail with a high sail. The collar of the laboratory is still on its neck, the chain is torn.
MOVE: 2.0 s. It ducks (.0 to .3), lifts its front on both arms and opens its mouth wide; the gill horns snap forward and stand like a fan (EarL, EarR 35
degrees, .35 to .6), they tremble until 1.3 while the bands light up one after the other from neck to tail tip; it drops on its claws, the tail lashes
once (1.4 to 2.0).
EFFECT: mint (120, 255, 170): a wave of light runs from Band1 to Band5 and leaves at TailTip as a crescent; drops of neon, square and flat, fly from GillL
and GillR when the horns snap; a wet glowing print stays under each paw for a second."""
import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, hull, loft, mix, stroke, window
from beasts import _gear as G
from beasts import _s9_cyber as C
from beasts._eye import eyes
from beasts._face import Face, row

LIGHT = (120, 255, 170)
PINK, ROSE, PLUM, NIGHT = (255, 158, 212), (255, 84, 172), (164, 30, 130), (62, 18, 92)
hide = C.tone(PINK, ROSE, PLUM)
IRON = [(0, (70, 74, 104)), (.5, (150, 158, 190)), (1, (232, 238, 252))]
CLAW = [(0, (150, 120, 160)), (.5, (232, 220, 240)), (1, (255, 255, 255))]
A = np.array


def skin_tone(c, n):
    """hot pink, pale below; the dark back is cut in with a crisp border"""
    return mix(hide(c, n), (255, 206, 228), np.clip((-n[:, 2] - .35) / .5, 0, 1) * .8)


def cape(skin, line, look=(-1, 0, 0)):
    """the dark back with a jagged border: line = [(y, z), ...] its lower edge"""
    for (y0, z0), (y1, z1) in zip(line, line[1:]):
        skin.mark([window((0, 0, 0), look, [(y0, z0), (y1, z1), (y1, 9), (y0, 9)])], NIGHT, sides=False, **{k: v for k, v in F.ROUND.items() if k != "sides"})
    return skin


def leg(b, tag, hip, knee, hock, foot, r):
    up, low, _ = F.limb(hip, knee, hock, foot, r, (105, 145), w=1.36, l=1.50, h=.34, toes=4)
    s = 1 if hip[0] > 0 else -1
    h, k, w = (A(p, float) for p in (hip, knee, hock))
    b.leg(tag, hip, knee, up.paint(skin_tone), low.paint(lambda c, n: mix(PLUM, skin_tone(c, n), np.clip((c[:, 2] - .15) / 1.1, 0, 1))))
    b.part("Neon" + tag, "Leg" + tag, "glow", glow=LIGHT)
    d = (k - h) / np.linalg.norm(k - h)
    b.put("Neon" + tag, *[G.strap(up, h * (1 - t) + k * t, d + A((0, .22, 0)), a, LIGHT, None, .05, 9) for t, a in ((.40, .17), (.66, .12))[:2 if tag[0] == "F" else 1]])
    if tag[0] == "F":                                       # the shackles of the laboratory, their lamps still on
        e = w - k
        b.put("Shin" + tag, G.strap(low, k + e * .62, e, .34, [(0, (70, 74, 104)), (1, (190, 198, 224))], (236, 240, 252), .10, 9), studs=False)
    x, y, z = [*foot, 0][:3]
    for i in range(4):                                      # claws, and a web between every two toes
        q = 2 * i / 3 - 1
        tip = A((x + q * 1.36 * .44, y - 1.50 * (.56 - .11 * q * q), .14))
        b.put("Shin" + tag, G.claw([tip + (0, .10, .03), tip + (q * .05, -.26, .14), tip + (q * .10, -.52, -.12)], .13, CLAW), studs=False)
    b.solid("Shin" + tag, [hull([(x + q * .68, y - .66, z_) for q in (-1, 1) for z_ in (.02, .20)] + [(x + q * .80, y - .98 - .14 * (abs(q) < 1), z_) for q in (-1, -.34, .34, 1) for z_ in (.02, .10)])], (120, 214, 170))


def gill(path, r, size):
    """one horn of a gill: a trunk like an antler with side tines, thick at its root, its tips are light -> (solid, glow)"""
    c, solid, glow = curve(path, 10), [], []
    trunk = [(0, NIGHT), (.35, PLUM), (.75, ROSE), (1, PINK)]
    solid.append(G.horn([tuple(p) for p in path], r, trunk, 2, keel=.35, upto=.45))
    d = np.gradient(c, axis=0)
    out = np.cross(d[5], (0, -1, 0))
    out /= np.linalg.norm(out)
    for i, (at, s, q) in enumerate(((3, 1, .66), (4, -1, .78), (6, 1, .72), (8, -1, .50))):
        t = d[at] / np.linalg.norm(d[at])
        way = t * .72 + out * s * .85 + A((0, -.12, 0))
        way /= np.linalg.norm(way)
        a, ln = c[at], size * q
        solid.append(G.fin(a, way, -out * s, ln, .13 * size * (.6 + .5 * q), trunk[1:], "blade", .5, bend=.1))
        glow.append(F.hull([a + way * ln * e + out * x * w + A((0, y * w, 0)) for e, w in ((.60, .055), (.80, .085), (1.02, .04)) for x in (-1, 1) for y in (-1, 1)] + [a + way * ln * 1.22]))
    e, t = c[-1], d[-1] / np.linalg.norm(d[-1])
    glow.append(loft([e - t * .42 * size, e - t * .10 * size, e + t * .22 * size], [.07, .10, 0], 5, (0, 1, 0)))
    return solid, glow


def build():
    b = F.Beast("NeonAxolotl", "Mythic", 8.0, 7.5)
    b.part("Body", None, "part", "breathe", (0, .4, 2.0))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    body = F.skin([
        loft([(0, -1.95, 2.72), (0, -1.45, 2.50), (0, -.7, 2.20), (0, .2, 1.98), (0, 1.1, 1.86), (0, 1.9, 1.82), (0, 2.6, 1.78)],
             [(.72, .56, .60), (1.02, .74, .82), (1.10, .72, .86), (.98, .64, .74), (.88, .60, .66), (.86, .62, .64), (.56, .50, .48)], 8, square=.92),
        *both(blob((.66, -1.30, 2.62), (.46, .60, .46), (12, 0, 0)), blob((.62, 1.75, 1.92), (.46, .66, .46)))], 270, .05, 2, True).paint(skin_tone)
    # five bands of neon over the back, each with a kink
    for y, a in ((-1.18, .20), (-.52, .24), (.18, .22), (.90, .20), (1.60, .17)):
        b.put("BodyGlow", G.strap(body, (0, y, 2.36 - .26 * (y + 1.2)), (0, 1, .42), a, LIGHT, None, .055, 12))
    b.put("Body", cape(body, [(-2.4, 2.80), (-1.3, 2.86), (-.6, 2.24), (.1, 2.36), (.8, 1.92), (1.6, 2.14), (3.2, 1.84)]))
    b.solid("Body", F.scutes([(0, -1.92, 2.35), (0, -1.45, 1.86), (0, -.7, 1.50), (0, .1, 1.36), (0, .9, 1.32), (0, 1.7, 1.32)], [.56, .66, .70, .64, .58], [.16, .12, .10, .10, .08], lambda i: (0, -.75, -.7) if i < 1 else (0, -.2, -1), .09), lambda c, n: mix((255, 214, 232), (228, 128, 184), np.clip(-n[:, 2] * .3 + .2, 0, 1)))

    front, hind = ((.40, .50), .33, .26), ((.42, .60), .35, .26)
    leg(b, "FL", (.96, -1.40, 2.34), (1.86, -1.24, 1.62), (1.98, -1.86, .72), (2.10, -2.24), front)
    leg(b, "FR", (-.96, -1.40, 2.34), (-1.86, -.80, 1.54), (-1.98, -.98, .68), (-2.10, -1.20), front)
    leg(b, "HL", (.80, 1.70, 1.84), (1.74, 1.16, 1.52), (1.80, 1.98, .74), (1.94, 1.62), hind)
    leg(b, "HR", (-.80, 1.70, 1.84), (-1.74, 1.66, 1.50), (-1.80, 2.62, .74), (-1.94, 2.34), hind)

    # ---- the head: broad as a shovel, a mouth from ear to ear
    b.part("Neck", "Body", "part", "nod", (0, -1.80, 2.66))
    b.part("NeckGlow", "Neck", "glow", glow=LIGHT)
    neck = F.skin([loft([(0, -1.45, 2.56), (0, -2.05, 2.92), (0, -2.60, 3.22)], [(.80, .64), (.72, .60), (.74, .56)], 8), blob((0, -1.75, 2.72), (.74, .5, .58))], 130, .05, 1, True).paint(skin_tone)
    b.put("Neck", cape(neck, [(-3.4, 3.42), (-1.0, 2.62)]))
    C.wear(b, "Neck", G.collar(neck, (0, -2.08, 2.92), (0, -.86, .50), .36, IRON, IRON, "tag", .62, 6, LIGHT, LIGHT, spikes=False), LIGHT)
    b.put("Neck", G.chain([(.74, -2.0, 2.80), (1.02, -2.06, 2.30), (.98, -2.10, 1.72), (1.16, -2.06, 1.26)], .40, IRON), studs=False)
    f = Face(b, (0, -2.72, 3.40), 1.42, LIGHT, 6, "Neck", hinge=(0, -.10, -.14), gape=30)
    skull = hull([(.46, .50, .26), (.54, -.20, .40), (.98, .04, .10), (.92, -.52, .06), (.62, .46, -.18), (.72, -.50, -.14), (.90, .10, -.12)], True)
    snout = hull([(.40, -.40, .38), (.34, -1.04, .24), (.58, -1.10, .08), (.74, -.70, .10), (.56, -1.16, -.08), (.24, -1.26, .06), (.24, -1.26, -.10), (.80, -.60, -.12)], True)
    brow = hull([(.22, -.72, .36), (.30, -.92, .32), (.76, -.58, .46), (1.02, -.10, .56), (.94, -.30, .28), (.34, -.84, .20), (.50, -.10, .56)])
    head = f.skull([skull, snout, *both(brow)], 260, skin_tone, (150, 20, 96), .048)
    eyes(f, head, (.62, -.80, .18), (-.46, .87, -.14), [(-.36, -.14), (-.24, .12), (.34, .30), (.46, .06), (.08, -.22)], [(-.22, -.09), (-.15, .03), (.24, .19), (.30, .06), (.04, -.12)], (30, 6, 44), PLUM)
    b.put("HeadGlow", head.inlay(stroke(f.at((0, 0, .6)), (0, .1, -1), [(-.42, .42), (0, .14), (.42, .42)], (.05, .15, .05), up=(0, -1, 0), deep=1.0), LIGHT, .035, False))
    head.mark([F.window(f.at((.15, -1.26, .06)), (0, 1, 0), [(-.07, .07), (.05, .09), (.08, -.02), (-.03, -.06)], deep=.3)], NIGHT)
    b.put("Head", cape(head, [(-4.6, 3.86), (-3.6, 3.86), (-2.7, 3.62), (-1.6, 3.70)]))
    b.solid("HeadFace", f.h(*row((.64, -1.0, -.12), (.84, -.38, -.14), 6, .065, .20), *row((.08, -1.24, -.10), (.44, -1.16, -.10), 4, .06, .20)), (255, 252, 255))
    b.put("HeadFace", *[s for x in (1, -1) for s in [G.horn([tuple(f.at((x * .54, -1.10, -.08))), tuple(f.at((x * .60, -1.20, -.34))), tuple(f.at((x * .54, -1.10, -.58)))], .15, CLAW, 0)]], studs=False)
    f.jaw([hull([(.84, -.06, -.14), (.76, -.16, -.40), (.50, -1.06, -.16), (.46, -1.10, -.34), (.18, -1.20, -.18), (.16, -1.18, -.36), (.80, -.56, -.18), (.60, -.50, -.46)], True)], 105, skin_tone, (150, 20, 96))
    b.solid("JawFace", f.j(*row((.56, -.94, -.18), (.76, -.36, -.18), 5, .062, -.19), *row((.08, -1.14, -.20), (.36, -1.08, -.20), 3, .06, -.18)), (255, 252, 255))
    b.part("JawGlow", "Jaw", "glow", glow=LIGHT)
    b.solid("JawGlow", f.j(loft([(0, -.10, -.12), (0, -.60, -.09), (0, -.94, -.12)], [(.40, .07), (.36, .08), (.16, .04)], 8)), LIGHT)

    # ---- gill horns: three on each side, the middle one the longest
    for s, tag in ((1, "L"), (-1, "R")):
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(f.at((.72 * s, .24, .12))))
        b.part("Ear" + tag + "Glow", "Ear" + tag, "glow", glow=LIGHT)
        o = f.at((0, 0, 0))
        for path, r, q in (([(.62, .34, .40), (1.10, .66, 1.30), (1.20, .60, 2.30), (1.62, .30, 3.05)], .25, .95), ([(1.10, .30, .16), (2.05, .70, .84), (2.72, .66, 1.66), (3.40, .34, 2.10)], .26, 1.0), ([(1.08, .34, -.10), (1.96, .74, -.06), (2.72, .74, .34), (3.30, .42, .42)], .21, .78)):
            body_, tips = gill([o + p for p in path], r, q)
            for g in body_:
                b.put("Ear" + tag, g if s > 0 else G.mirror(g), studs=False)
            b.solid("Ear" + tag + "Glow", [C.side(s)(g) for g in tips], LIGHT)
        b.spot("Gill" + tag, o + A((2.6 * s, .6, 1.6)), "Ear" + tag)

    # ---- the tail: long, flat, with a sail above and below, in two parts
    line = curve([(0, 2.35, 1.82), (.05, 3.30, 1.78), (.30, 4.25, 1.92), (.78, 5.15, 2.42), (1.05, 5.75, 3.20), (.90, 6.00, 4.05)], 12)
    r = np.linspace(.54, .10, 13)
    fin = [(0, PLUM), (.45, ROSE), (.80, PINK), (1, (190, 255, 214))]
    for name, up, i0, i1 in (("Tail", "Body", 0, 6), ("Tail2", "Tail", 6, 12)):
        b.part(name, up, "part", "swish", tuple(line[i0]))
        b.part(name + "Glow", name, "glow", glow=LIGHT)
        tail = F.skin([blob(line[i0], (r[i0] * .96,) * 3), loft(line[i0:i1 + 1], [(q * .86, q * 1.12) for q in r[i0:i1 + 1]], 8)], 100, .045, 1).paint(skin_tone)
        b.put(name, cape(tail, [(2.0, 1.84), (3.6, 1.90), (4.4, 2.05), (5.3, 2.9)]) if name == "Tail" else tail.paint(lambda c, n: mix(skin_tone(c, n), NIGHT, np.clip(.75 - (c[:, 1] - 4.6) * .8, 0, .6))))
        ups = []
        for i in range(i0, i1 + 1):
            _, t, side = F.along(line, i)
            u = np.cross(side, t)
            ups.append(u if u[2] > 0 or abs(u[2]) < .3 and u[1] < 0 else -u)
        high = np.interp(np.arange(i0, i1 + 1), [0, 2, 5, 9, 12], [.20, .85, 1.20, 1.30, .75])
        k = range(0, i1 - i0 + 1, 2)
        for sign, share in ((1, 1.0), (-1, .52)):
            roots = [line[i0 + j] + ups[j] * sign * r[i0 + j] * .8 for j in k]
            tips = [line[i0 + j] + ups[j] * sign * (r[i0 + j] + high[j] * share) + (line[min(i0 + j + 1, 12)] - line[max(i0 + j - 1, 0)]) * .55 for j in k]
            if sign > 0 or name == "Tail2":
                b.put(name, G.sail([tuple(p) for p in roots], [tuple(p) for p in tips], .06, fin, [(0, NIGHT), (.6, PLUM), (1, LIGHT)], .22), studs=False)
        for j in range(1 if name == "Tail" else 0, i1 - i0, 2):
            p, t, side = F.along(line, i0 + j)
            for s in (1, -1):
                b.solid(name + "Glow", [loft([p + side * s * r[i0 + j] * .84 + ups[j] * q * r[i0 + j] + t * abs(q) * -.16 for q in (-.62, 0, .62)], [.03, .085, .03], 4, t)], LIGHT)
    e = line[-1]
    b.spot("TailTip", e + (0, 0, .4), "Tail2")
    for i, y in enumerate((-1.18, -.52, .18, .90, 1.60)):
        b.spot("Band%d" % (i + 1), (0, y, 2.9 - .2 * i), "Body")
    b.spot("Mouth", f.at((0, -1.1, -.3)), "Jaw")
    return b
