"""PlanetOtter (Mythic): a giant river otter from a ringed world. It stands up tall on its hind paws, long and slim, armour down its back, sabre teeth
bared, claws ready, and a planet's ring with its moons turns round its chest.
MOVE: 2.4 s. It rolls onto its back in the air (.0 to .6), lies there and beats the ring with both paws (.8 and 1.1), so that the ring spins three
times as fast and the stones fly out a stud further (.8 to 1.7), rolls on round and rears up again with open jaws (1.7 to 2.4).
EFFECT: grey and cream stones circle on the ring's plane and leave short cyan (60, 230, 255) streaks; a flat square ring of cyan light grows from Ring
at each beat; drops of light from PawL and PawR."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _hair as H  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import both, curve, flip, horn, hull, loft, mix
from beasts import _mech as M
from beasts._eye import eyes
from beasts._face import Face, row

LIGHT = (60, 230, 255)
COAT = [(0, (18, 54, 120)), (.45, (44, 122, 192)), (1, (112, 190, 238))]
PALE = [(0, (176, 146, 124)), (.4, (244, 226, 196)), (1, (255, 250, 236))]
SEA, TOP, DEEP, CREAM = (44, 122, 192), (92, 176, 232), (16, 48, 108), (248, 238, 214)
PLATE, EDGE = M.metal((52, 84, 158), (14, 26, 74)), M.metal((250, 244, 228), (178, 160, 150))


def hide(c, n):
    return mix(mix(SEA, TOP, np.clip(n[:, 2], 0, 1) * .8), DEEP, np.clip(-n[:, 2], 0, 1) * .75)


def rock(at, r, seed):
    """a moon: a rough lump with few flat sides"""
    g = np.random.default_rng(seed)
    p = g.normal(size=(20, 3))
    return hull(np.array(at) + p / np.linalg.norm(p, axis=1)[:, None] * r * g.uniform(.88, 1.08, (20, 1)) * (1.15, 1, .85))


def back_plates(b, part, line, r, idx, long):
    """plates that overlap down the back, a fin on every one"""
    for i in idx:
        p, t, _ = F.along(line, i)
        up = np.cross((1, 0, 0), t)
        up = up if up[1] + up[2] * .8 > 0 else -up
        q, w = r[i], long * (1.12 if i % 2 else 1)
        b.solid(part, [hull([p + (x * q, 0, 0) + up * y * q + t * z * w for x, y, z in
                             ((.98, .10, -.36), (-.98, .10, -.36), (1.02, .16, .24), (-1.02, .16, .24), (.70, .86, -.40), (-.70, .86, -.40), (.74, .92, .26), (-.74, .92, .26), (.30, 1.18, .36), (-.30, 1.18, .36), (.24, 1.06, -.42), (-.24, 1.06, -.42))])], PLATE)
        h = (.62, .34, .48)[i // 2 % 3]                                                         # fins like blades: large, small, middle
        back = t if t[2] < 0 or t[1] > 0 else -t
        b.solid(part, [hull([p + (x * q, 0, 0) + up * y * q + back * z for x, y, z in ((.12, .95, -.34), (-.12, .95, -.34), (.12, .95, .36), (-.12, .95, .36), (.05, 1 + h * .55, .02), (-.05, 1 + h * .55, .02), (.05, 1 + h * .6, .50), (-.05, 1 + h * .6, .50), (0, 1 + h, .62), (0, 1 + h * .92, .36))])], EDGE)
        b.solid(part, [hull([p + (e * x * q, 0, 0) + up * y * q + back * z for x, y, z in ((.30, 1.0, -.24), (.46, .98, -.22), (.30, 1.0, .30), (.46, .98, .30), (.36, 1 + h * .30, .44), (.38, 1 + h * .22, .08))]) for e in (1, -1)], M.metal((96, 176, 236), (30, 84, 160)))


def paw(b, part, at, d, up, w, m):
    """a webbed hand with claws; d = where the fingers point"""
    at, d, up = (np.array(q, float) for q in (at, d, up))
    d /= np.linalg.norm(d)
    r = np.cross(d, up)
    r /= np.linalg.norm(r)
    up = np.cross(r, d)
    web, claws = [hull([at + r * x * w + up * z * w - d * .10 for x in (-.42, .42) for z in (-.22, .30)] + [at + r * x * w + d * .55 * w + up * z * w for x in (-.62, .62) for z in (-.16, .16)] + [at + r * x * w + d * .82 * w for x in (-.60, .60)])], []
    for i in range(4):
        x = (i - 1.5) / 1.5
        o = at + (r * x * .54 + d * (.62 - .10 * abs(x))) * w
        e = d + r * x * .34
        web.append(hull([o + r * a * .15 * w + up * z * w - d * .2 * w for a in (-1, 1) for z in (-.14, .24)] + [o + e * .32 * w + r * a * .12 * w + up * z * w for a in (-1, 1) for z in (-.12, .16)]))
        claws.append(horn([o + e * .24 * w + up * .06 * w, o + e * .62 * w + up * .10 * w, o + e * .90 * w - up * .16 * w], .125 * w, 4, 3, up=up, full=.4))
    b.solid(part, [m(q) for q in web], lambda c, n: mix(SEA, DEEP, np.clip(.4 - .6 * n[:, 2], 0, 1)))
    b.solid(part, [m(q) for q in claws], EDGE)
    return at + d * w


def build():
    b = F.Beast("PlanetOtter", "Mythic", 7.8, 7.5)
    b.part("Body", None, "part", "hover", (0, .2, 3.0))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    # ---- a long slim trunk: heavy haunches, a waist, a deep chest, a neck much slimmer than the head
    line = curve([(0, 1.72, 1.36), (0, 1.16, 1.60), (0, .56, 2.16), (0, .08, 3.02), (0, -.28, 3.90), (0, -.50, 4.62), (0, -.70, 5.22), (0, -.98, 5.72)], 14)
    r = np.interp(np.linspace(0, 1, 15), np.linspace(0, 1, 8), (.62, .92, .88, .76, .92, .80, .54, .50))
    body = F.skin([loft(line, [(q * .96, q) for q in r], 9, (1, 0, 0)), *both(F.blob((.56, -.42, 4.16), (.46, .56, .56)), F.blob((.62, 1.12, 1.62), (.52, .78, .66)))], 460, .055, 2, True).paint(hide)
    body.mark([F.window((0, -1, 3.2), (0, 1, 0), [(-.34, 2.2), (.34, 2.2), (.56, 1.0), (.40, -.1), (.46, -1.1), (.26, -1.7), (-.26, -1.7), (-.46, -1.1), (-.40, -.1), (-.56, 1.0)])], CREAM, False, least=.12)
    b.put("Body", body)
    back_plates(b, "Body", line, r, range(2, 12, 2), .60)
    bib = H.fur(body, [[(.0, -1.2, 3.86), (.42, -1.1, 3.92)], [(.0, -1.3, 4.30), (.46, -1.1, 4.36)], [(.0, -1.2, 4.76), (.36, -1.0, 4.80)]], (0, -.15, -1), .66, 2, PALE, "tuft", 3, both=True)
    b.put("Body", bib, studs=False)
    for i in (4, 6, 8):                                                                         # lights along its flank, as deep fish have them
        p, t, _ = F.along(line, i)
        b.solid("BodyGlow", both(M.plate(p + (r[i] * .95, 0, 0), (1, 0, 0), t, np.array([(-.08, .20), (.08, .12), (.08, -.20), (-.08, -.12)]), .08, .7, .14)), LIGHT)
    rings = G.neck_rings(body, [line[11], line[13]], 3, .15, [(0, (120, 92, 70)), (.5, (214, 186, 130)), (1, (255, 240, 200))], .09)
    b.put("Body", rings, studs=False)

    # ---- hind legs: strong thighs, long webbed paws flat on the ground
    for s, tag, dy in ((1, "L", -.14), (-1, "R", .14)):
        m = (lambda q: q) if s > 0 else flip
        b.part("Leg" + tag, "Body", "part", "leg", (.72 * s, 1.10, 1.72))
        flesh, claws = F.paw(1.14, .42 + dy, 1.16, 1.62, .40, 4, 1.25)
        b.put("Leg" + tag, F.skin([m(loft([(.56, 1.10, 1.92), (.84, .98, 1.66), (1.10, .36 + dy, 1.20), (1.08, .74 + dy, .82)], [(.46, .62), (.58, .80), (.44, .52), (.34, .36)], 8, (0, -1, 0)))], 100, .05, 1).paint(hide))
        b.put("Leg" + tag, F.skin([m(q) for q in [loft([(1.10, .52 + dy, 1.10), (1.12, 1.16 + dy, .56), (1.14, .84 + dy, .26)], [.36, .32, .34], 8, (0, -1, 0)), *flesh]], 190, .045, 1).paint(lambda c, n: mix(SEA, DEEP, np.clip(.5 - .6 * n[:, 2], 0, 1))))
        b.solid("Leg" + tag, [m(q) for q in claws], EDGE)
        b.solid("Leg" + tag, [m(M.plate((1.34, .72, 1.62), (1, -.1, .25), (0, -.3, 1), [(-.40, .26), (0, .44), (.40, .26), (.34, -.24), (0, -.50), (-.34, -.24)], .13, .72, .24))], PLATE)

    # ---- arms, paws open before the chest
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else flip
        b.part("Arm" + tag, "Body", "part", "pound", (.78 * s, -.42, 4.26))
        sh, el = np.array((.78, -.42, 4.28)), np.array((1.42, -.62, 4.04))
        hand = (np.array((1.36, -1.66, 4.34)), (.02, -.96, .10)) if s > 0 else (np.array((1.62, -1.24, 4.98)), (.22, -.52, .82))
        b.put("Arm" + tag, F.skin([m(loft([sh + (-.22, .04, .04), sh, el, hand[0] + (0, .08, 0)], [(.40, .46), (.46, .50), (.36, .40), (.28, .30)], 8, (0, 0, 1)))], 130, .05, 1).paint(hide))
        b.solid("Arm" + tag, [m(M.plate(sh + (.30, -.06, .34), (.55, 0, 1), (.2, -1, 0), [(-.36, .30), (.32, .34), (.40, -.26), (0, -.50), (-.38, -.30)], .16, .7, .2))], PLATE)
        b.spot("Paw" + tag, paw(b, "Arm" + tag, hand[0], hand[1], (0, .3, 1) if s > 0 else (0, .9, .5), 1.10, m) * (s, 1, 1), "Arm" + tag)

    # ---- the ring: a band of stone, a band of light, a band of ice, and the moons
    o, ax = np.array((0, .02, 2.92)), np.array((0, 0, 1.0))      # upright: it turns about that line, a leaning ring would wobble up into the paws
    b.part("Ring", "Body", "part", "spin", tuple(o))
    b.part("RingGlow", "Ring", "glow", glow=LIGHT)
    for i in range(12):
        b.solid("Ring", [M.hoop(o, ax, 1.78, .20, .085 if i % 2 else .115, 2, i * 30 + 1.2, 27.6)], EDGE if i % 2 else M.metal((214, 190, 150), (132, 104, 96)))
    b.solid("RingGlow", [M.hoop(o, ax, 2.13, .075, .05, 24, bevel=1)], LIGHT)
    for i in range(8):
        b.solid("Ring", [M.hoop(o, ax, 2.48, .20, .075, 3, i * 45 + 1.2, 42.6)], PLATE)
    a3 = ax / np.linalg.norm(ax)
    e1 = np.cross(a3, (0, 1, 0))
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(a3, e1)
    for i, (t, q, rr) in enumerate(((20, .38, 2.62), (78, .22, 2.72), (128, .30, 2.58), (196, .42, 2.66), (240, .20, 2.76), (292, .32, 2.60), (334, .18, 2.80))):
        t = math.radians(t)
        b.solid("Ring", [rock(o + (e1 * math.cos(t) + e2 * math.sin(t)) * rr, q, i)], M.metal((236, 214, 176), (112, 88, 96)) if i % 2 else M.metal((150, 172, 206), (58, 70, 112)))
        b.spot("Stone%d" % i, o + (e1 * math.cos(t) + e2 * math.sin(t)) * rr, "Ring")

    # ---- head: an otter's: broad and flat, thick whisker pads, a wide nose, small round ears; and the sabres of something older
    f = Face(b, (0, -1.16, 6.04), 1.26, LIGHT, 17, gape=27)
    skull = hull([(.46, .56, .30), (.50, -.34, .46), (.84, .10, .14), (.80, -.44, .02), (.60, .50, -.30), (.54, -.48, -.24)], True)
    muzzle = hull([(.28, -.46, .30), (.17, -.98, .18), (.24, -1.10, .06), (.26, -1.06, -.16), (.50, -.48, -.20)], True)
    pads = both(F.blob((.30, -.92, -.09), (.31, .26, .18)))
    brow = hull([(.10, -.60, .32), (.16, -.86, .30), (.68, -.58, .46), (.82, -.14, .54), (.72, -.42, .30), (.16, -.76, .18), (.44, -.12, .48)])
    cheek = hull([(.56, -.66, .0), (.94, -.20, .06), (.96, .10, -.24), (.72, -.46, -.38), (.48, -.32, -.16)])
    front, low = f.at((0, -.74, 0))[1], f.at((0, -.4, .0))[2]
    tone = lambda c, n: np.where(((c[:, 1] < front) & (c[:, 2] < f.at((0, -1.0, .20))[2]) | (c[:, 2] < low) & (c[:, 1] < f.at((0, .2, 0))[1]))[:, None], mix(CREAM, (190, 168, 150), np.clip(.2 - n[:, 2], 0, 1) * .7), hide(c, n))       # noqa: E731
    head = f.skull([skull, muzzle, *pads, *both(brow, cheek)], 540, tone, (120, 34, 70), .045)
    head.c = [np.array(CREAM, float) * .82 if c[0] == 120 and abs(q.mean(0)[0]) > .62 * f.K else c for q, c in zip(head.q, head.c)]
    eyes(f, head, (.46, -.64, .18), (-.46, .86, -.16), [(-.36, -.13), (-.24, .14), (.34, .26), (.42, .0), (.06, -.23)], [(-.21, -.08), (-.15, .04), (.22, .16), (.25, .03), (.02, -.11)], (8, 18, 46), DEEP)
    b.put("Head", head)
    b.solid("Head", f.h(hull([(.18, -1.00, .22), (.25, -1.10, .10), (.11, -1.24, -.02), (.11, -.98, .26), (.13, -1.20, .16)], True)), (14, 26, 62))
    whiskers = [F.loft([(.50, -.94, z), (.84, -.86 + .06 * i, z + dz * .4), (1.18, -.62 + .10 * i, z + dz)], [(.055, .075), (.045, .06), 0], 4, (0, 0, 1)) for i, (z, dz) in enumerate(((-.02, .06), (-.11, -.08), (-.19, -.22)))]
    b.solid("HeadFace", f.h(*both(*whiskers)), (255, 252, 240))
    for q in (1, -1):                                                                           # sabres with bands of pale bronze, a light in each
        t = G.tusk([f.at(p) for p in ((.30 * q, -.98, -.08), (.35 * q, -1.12, -.42), (.33 * q, -1.08, -.80), (.28 * q, -.92, -1.08))], .165, [(0, (214, 190, 150)), (.4, (255, 248, 228)), (1, (255, 255, 255))],
                   [(0, (120, 92, 70)), (.5, (214, 186, 130)), (1, (255, 240, 200))], (.30,), up=(0, -1, 0), light=LIGHT)
        plain, lit = G.split(t, LIGHT)
        b.put("HeadFace", plain, studs=False)
        b.put("HeadGlow", lit, studs=False)
    b.solid("HeadFace", f.h(*row((.45, -.80, -.16), (.50, -.48, -.16), 2, .075, .22), *row((.06, -1.04, -.14), (.16, -1.03, -.14), 2, .055, .17)), (255, 252, 240))
    f.jaw([hull([(.50, -.20, -.18), (.48, -.26, -.52), (.30, -.94, -.22), (.28, -1.0, -.38), (.22, -.88, -.58), (.52, -.55, -.24)], True)], 160, lambda c, n: mix(CREAM, (176, 150, 140), np.clip(.1 - n[:, 2], 0, 1) * .8), (120, 34, 70))
    b.solid("JawFace", f.j(*both(horn([(.17, -.90, -.26), (.17, -.94, -.06), (.16, -.88, .10)], .075, 5, 3, up=(0, 1, 0), full=.45)), *row((.30, -.76, -.24), (.44, -.44, -.24), 3, .06, -.20)), (255, 252, 240))
    b.solid("JawFace", f.j(loft([(0, -.34, -.18), (0, -.66, -.13), (0, -.86, -.16)], [(.24, .06), (.22, .07), (.10, .03)], 6)), (240, 104, 128))
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else flip
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(f.at((.70 * s, .14, .32))))
        rim = [(.60, .22), (.62, .50), (.76, .66), (.94, .60), (1.0, .40), (.90, .20)]
        b.solid("Ear" + tag, f.h(m(hull([(x, y, z) for x, z in rim for y in (.06, .26)]))), hide)
        b.solid("Ear" + tag, f.h(m(hull([(.80 + (x - .80) * .60, y, .42 + (z - .42) * .60) for x, z in rim for y in (.02, .12)]))), (236, 150, 150))
    ruff, _ = H.row(head, [f.at(p) for p in ((.90, .16, .06), (.86, .14, -.28))], (.35, .75, -.75), 2, .80, COAT, "lock", 3, True)
    b.put("Head", ruff, studs=False)

    # ---- tail: thick, armoured, ends in a rudder
    line = curve([(0, 1.62, 1.34), (0, 2.45, .92), (.14, 3.40, .74), (.34, 4.30, 1.06), (.42, 4.92, 1.86)], 12)
    r = np.linspace(.62, .28, 13)
    b.part("Tail", "Body", "part", "wag", (0, 1.72, 1.30))
    b.part("Tail2", "Tail", "part", "swish", tuple(line[6]))
    b.part("Tail2Glow", "Tail2", "glow", glow=LIGHT)
    for part, i0, i1 in (("Tail", 0, 6), ("Tail2", 6, 12)):
        b.put(part, F.skin([F.blob(line[i0], (r[i0] * .97,) * 3), loft(line[i0:i1 + 1], [(q, q) for q in r[i0:i1 + 1]], 8, (1, 0, 0))], 130, .05).paint(hide))
        back_plates(b, part, line, r, range(i0 + 1, i1, 2), .56)
    p, t, _ = F.along(line, 12)
    n = np.cross((1.0, 0, 0), t)
    for k, (x0, x1, long) in enumerate(((-.16, .16, 1.75), (.12, .74, 1.45), (-.74, -.12, 1.45))):
        mid = (x0 + x1) / 2
        b.solid("Tail2", [hull([p + (x * .55, 0, 0) - t * .45 + n * z for x in (x0, x1) for z in (-.10, .10)] + [p + (x, 0, 0) + t * long * .55 + n * z for x in (x0 * 1.25, x1 * 1.25) for z in (-.08, .08)] + [p + (mid * 1.7, 0, 0) + t * long])], PLATE if k else EDGE)
    b.solid("Tail2Glow", [hull([p + (s * x, 0, 0) + t * y + n * z for x, y in ((.24, .1), (.30, .1), (.38, .95), (.30, .95)) for z in (-.13, .13)]) for s in (1, -1)], LIGHT)
    b.spot("Ring", o, "Ring")
    b.spot("Mouth", f.j((np.array([(0, -1.0, -.2)]), []))[0][0][0], "Jaw")
    b.spot("TailTip", p + t * 1.5, "Tail2")
    return b
