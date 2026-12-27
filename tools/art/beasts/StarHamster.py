"""StarHamster (Legendary): a space bruiser. A badger's skull and a hamster's chisel teeth in the broken armour of an astronaut, a rocket pack, two
fists as large as its head.
MOVE: 2.2 s. Both rockets fire and lift it half a stud (.0 to .4), it beats its chest left, right and with both (.6, .82, 1.08), then it
drops onto both feet and roars with the raised fist up (1.5 to 2.2).
EFFECT: star exhaust from JetL and JetR: pale blue (104, 208, 255) blocks that turn into small four-pointed stars; a ring of the same light from
Core at each beat; a low ring of dust under its feet when it lands."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _hair as H  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, flip, hull, loft, mix, stroke, window  # noqa: E402
from beasts import _mech as M  # noqa: E402
from beasts._eye import eyes  # noqa: E402
from beasts._face import Face, row  # noqa: E402

LIGHT = (104, 208, 255)
FUR, TOP, DEEP, CREAM, BROWN = (244, 132, 44), (255, 174, 84), (150, 62, 26), (255, 238, 208), (74, 34, 30)
WHITE, NAVY, RUBBER, GLASS = M.metal((252, 252, 255), (164, 176, 210)), M.metal((58, 76, 128), (22, 28, 62)), M.metal((66, 72, 100), (26, 28, 46)), M.metal((226, 246, 255), (128, 190, 232))
LOCK = [(0, (134, 54, 24)), (.40, (236, 122, 38)), (1, (255, 190, 104))]
PALE = [(0, (196, 128, 76)), (.45, (255, 226, 184)), (1, (255, 248, 232))]
BONE = (255, 246, 224)


def fur(c, n):
    return mix(mix(FUR, TOP, np.clip(n[:, 2], 0, 1) * .8), DEEP, np.clip(-n[:, 2], 0, 1) * .75)


def fist(b, part, wrist, d, palm, s, m):
    """a gauntlet: d = where the forearm points, palm = the side the fingers close to"""
    d, c = (np.array(q, float) / np.linalg.norm(q) for q in (d, palm))
    c = c - d * (c @ d)
    c /= np.linalg.norm(c)
    w, o = np.cross(d, c), np.array(wrist, float)
    at = lambda x, y, z: o + (w * x + c * y + d * z) * s                                        # noqa: E731
    box = lambda x0, x1, y0, y1, z0, z1, e=.05: hull([at(x, y, z) for x in (x0, x1) for y in (y0 + e, y1 - e) for z in (z0, z1)] + [at(x, y, z) for x in (x0 + e, x1 - e) for y in (y0, y1) for z in (z0 + e, z1 - e)])     # noqa: E731
    b.solid(part, [m(M.drum(at(0, 0, .02), d, .50 * s, .17 * s))], NAVY)
    slim = lambda x0, x1, y0, y1, z0, z1: hull([at(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])      # noqa: E731
    b.solid(part, [m(box(-.58, .58, -.42, .30, .12, .92, .10))], RUBBER)
    for i in range(4):                                                                          # each finger: knuckle, then folded back to the palm
        x = -.435 + .29 * i
        z = .06 * (1.5 - abs(i - 1.5))
        b.solid(part, [m(box(x - .135, x + .135, -.50, .14, .72 + z, 1.10 + z, .07)), m(slim(x - .125, x + .125, .10, .56, .56 + z, 1.02 + z))], WHITE)
        b.solid(part, [m(slim(x - .115, x + .115, .22, .60, .20, .60 + z))], RUBBER)
        b.solid(part, [m(hull([at(x + a, .56, zz) for a in (-.08, .08) for zz in (.24, .42)] + [at(x, .72, .16), at(x, .50, .14)]))], BONE)          # a claw has torn through
        b.solid(part, [m(M.bolt(at(x, -.50, .90 + z), -c, .075 * s))], NAVY)
    b.solid(part, [m(box(-.84, -.52, -.12, .26, .10, .66, .08)), m(box(-.80, -.42, .22, .66, .46, .80, .08))], WHITE)
    b.solid(part, [m(M.plate(at(0, -.40, .42), -c, d, np.array([(-.46, .22), (.46, .22), (.36, -.34), (-.36, -.34)]) * s, .13 * s, .74))], WHITE)
    b.solid(part + "Glow", [m(M.plate(at(0, -.53, .40), -c, d, np.array([(-.24, .05), (.24, .05), (.20, -.10), (-.20, -.10)]) * s, .06 * s, .8))], LIGHT)


def build():
    b = F.Beast("StarHamster", "Legendary", 7.4, 7.0)
    b.part("Body", None, "part", "hover", (0, .2, 3.2))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    torso = F.skin([loft([(0, .32, 1.70), (0, .24, 2.35), (0, .06, 3.15), (0, -.10, 4.05), (0, -.34, 4.75), (0, -.72, 5.15)], [(.86, .78), (1.20, 1.04), (1.36, 1.14), (1.62, 1.14), (1.28, .94), (.82, .74)], 10, (0, 1, 0), square=.9),
                    *both(blob((.72, -.58, 3.95), (.72, .62, .62), (-8, 0, 0)))], 230, .06, 2, True).paint(fur)
    # the suit: a dark lining, broken plates over it, two of them gone so that the fur shows
    lining = lambda c, n: np.where(((c[:, 2] > 2.05) & (c[:, 2] < 4.62))[:, None], RUBBER(c, n), fur(c, n))                 # noqa: E731
    seeds = [(0, -1.1, 4.25), (0, -1.15, 2.62), (0, 1.1, 4.1), (0, 1.1, 2.7)]
    for x, y, z in ((.78, -1.15, 4.24), (.86, -.98, 3.20), (.62, -1.05, 2.46), (1.42, -.35, 3.72), (1.36, .0, 2.72), (.80, 1.0, 4.10), (.80, 1.0, 2.90)):
        seeds += [(x, y, z), (-x, y, z)]
    gone = {7, 10}
    s_ = np.array(seeds, float)
    core = np.array((0, -1.25, 3.42))
    keep = lambda p, n: 2.22 < p[2] < 4.56 and int(np.argmin(np.linalg.norm(s_ - p, axis=1))) not in gone and np.linalg.norm(p - core) > .50          # noqa: E731
    bare_ = F.Skin(list(torso.q), list(torso.c))
    suit = bare_.plates(seeds, lambda i, p, n: WHITE(p[None], n[None])[0] if i % 5 else mix((255, 170, 80), (190, 92, 36), np.clip(.4 - .6 * n[2], 0, 1)), .09, .13, .7, keep)
    for at, look, line in (((.8, -1.2, 4.1), (-.3, 1, 0), [(-.30, .34), (-.10, .10), (.04, .14), (.16, -.12), (.34, -.20)]), ((-1.0, -1.0, 3.1), (.4, 1, 0), [(-.30, -.24), (-.05, .02), (.06, -.10), (.30, .22)]),
                           ((1.4, -.2, 2.8), (-1, .2, 0), [(-.30, .30), (.0, .05), (.10, .12), (.30, -.26)])):
        suit.mark(stroke(at, look, line, np.interp(np.arange(len(line)), (0, 1, len(line) - 1), (.02, .075, .02)), deep=.8), (30, 34, 60), False)
    b.put("Body", torso.paint(lining))
    b.put("Body", suit, studs=False)
    # the light in its chest, with its frame and bolts
    front = np.array((0, -1.32, 3.44))
    b.solid("Body", [M.drum(front + (0, .10, 0), (0, 1, 0), .56, .24, 8), M.hoop(front + (0, -.18, 0), (0, 1, 0), .44, .10, .10, 8, 22.5)], NAVY)
    b.solid("BodyGlow", [loft([front + (0, -.08, 0), front + (0, -.24, 0), front + (0, -.36, 0)], [.36, .32, .14], 8)], LIGHT)
    b.solid("Body", [M.bolt(front + (np.cos(a) * .62, .02, np.sin(a) * .62), (0, -1, 0), .075) for a in np.radians((45, 135, 225, 315))], WHITE)
    b.solid("Body", both(*M.vent((.70, -1.16, 2.86), (.42, -1, -.12), (0, 0, 1), .42, .42, 3)), NAVY)
    # belt with pouches
    b.solid("Body", [M.hoop((0, .20, 2.14), (0, .05, 1), 1.10, .16, .16, 10, 18, bevel=1)], NAVY)
    b.solid("Body", [M.plate((0, -.98, 2.12), (0, -1, 0), (0, 0, 1), [(-.32, .16), (-.18, .28), (.18, .28), (.32, .16), (.24, -.26), (-.24, -.26)], .16, .74)], WHITE)
    b.solid("BodyGlow", [F.gem((0, -1.15, 2.13), (0, -1, 0), 4, .17, .06, .06)], LIGHT)
    b.solid("Body", both(hull([(1.02 + dx, y, z) for dx, y, z in ((0, -.62, 2.34), (0, -.16, 2.34), (0, -.62, 1.80), (0, -.16, 1.80), (.30, -.56, 2.26), (.30, -.22, 2.26), (.30, -.56, 1.86), (.30, -.22, 1.86))])), RUBBER)

    # ---- legs in moon boots
    for s, tag, dy in ((1, "L", -.20), (-1, "R", .16)):
        m = (lambda q: q) if s > 0 else flip
        b.part("Leg" + tag, "Body", "part", "leg", (.76 * s, .24, 2.02))
        b.put("Leg" + tag, F.skin([m(loft([(.62, .24, 2.30), (.80, .16, 1.90), (.98, -.10 + dy, 1.25), (1.0, .02 + dy, .80)], [(.52, .62), (.66, .76), (.54, .60), (.44, .48)], 8, (0, -1, 0)))], 110, .055, 1).paint(fur))
        o = np.array((1.02, .02 + dy, 0))
        b.solid("Leg" + tag, [m(loft([o + (0, 0, .34), o + (0, 0, .62), o + (0, .02, 1.02), o + (0, .02, 1.20)], [(.58, .64), (.62, .68), (.62, .66), (.52, .56)], 8, (0, -1, 0))),
                              m(hull([o + (x, y, z) for x in (-.50, .50) for y, z in ((.56, .14), (.50, .62), (-.74, .14), (-.60, .60))] + [o + (x, -.95, z) for x in (-.36, .36) for z in (.14, .42)]))], WHITE)
        b.solid("Leg" + tag, [m(hull([o + (x, y, z) for x in (-.56, .56) for y in (.62, -.78) for z in (0, .16)] + [o + (x, -1.04, z) for x in (-.40, .40) for z in (0, .16)])), m(M.hoop(o + (0, .02, 1.16), (0, 0, 1), .56, .11, .11, 8, 22.5, bevel=1))], RUBBER)
        b.solid("Leg" + tag, [m(M.plate(o + (0, -.66, .92), (0, -1, .15), (0, 0, 1), [(-.30, .30), (.30, .30), (.36, -.06), (0, -.34), (-.36, -.06)], .14, .72, .16)), m(M.bolt(o + (.58, -.1, .42), (1, 0, 0), .09))], NAVY)
        b.solid("Leg" + tag, [m(hull([o + (x + a, y, z) for a in (-.11, .11) for y, z in ((-.80, .20), (-.80, .42))] + [o + (x, -1.34, .10), o + (x, -1.14, .36)])) for x in (-.28, 0, .28)], BONE)

    # ---- arms: one fist on the ground, one in the air
    for s, tag, shoulder, elbow, wrist, d, palm in ((1, "L", (1.60, -.14, 4.42), (2.30, .30, 3.20), (2.16, -.50, 2.18), (-.06, -.42, -.90), (0, .9, -.4)),
                                                    (-1, "R", (1.60, -.14, 4.42), (2.62, -.02, 3.88), (2.58, -.86, 4.72), (-.06, -.36, .93), (0, -.93, -.36))):
        m = (lambda q: q) if s > 0 else flip
        sh, el, wr = (np.array(q) for q in (shoulder, elbow, wrist))
        b.part("Arm" + tag, "Body", "part", "pound", tuple(sh * (s, 1, 1)))
        b.part("Fore" + tag, "Arm" + tag, "part", "pound", tuple(el * (s, 1, 1)))
        b.part("Fore" + tag + "Glow", "Fore" + tag, "glow", glow=LIGHT)
        b.put("Arm" + tag, F.skin([m(blob(sh, (.62, .62, .62))), m(loft([sh, sh * .5 + el * .5, el], [.62, .58, .46], 8, (0, 1, 0)))], 120, .06, 1).paint(fur))
        fore = F.skin([m(blob(el, (.47,) * 3)), m(loft([el, el * .6 + wr * .4, wr], [.46, .60, .46], 8, (0, 1, .2)))], 120, .06, 1).paint(fur)
        b.put("Fore" + tag, fore)
        # the shoulder piece: two plates over each other, a trim, bolts
        out = np.array((.80, -.10, .62))
        b.solid("Arm" + tag, [m(M.plate(sh + (.18, -.02, .30), out, (0, 0, 1), [(-.62, .16), (-.36, .56), (.36, .56), (.62, .16), (.52, -.50), (-.52, -.50)], .30, .62, .3)),
                              m(M.plate(sh + (.42, -.02, -.12), (1, -.05, .16), (0, 0, 1), [(-.54, .28), (.54, .28), (.44, -.42), (0, -.56), (-.44, -.42)], .15, .8, .25))], WHITE)
        b.solid("Arm" + tag, [m(M.plate(sh + (.40, -.04, .52), out, (0, 0, 1), [(-.36, .10), (.36, .10), (.30, -.06), (-.30, -.06)], .12, .8)), *[m(M.bolt(sh + (.60, y, -.20), (1, 0, .1), .075)) for y in (-.30, .28)]], NAVY)
        # the bracer
        a = wr - el
        side = np.array((1.0, 0, 0)) - a * (a[0] / (a @ a))
        side /= np.linalg.norm(side)
        b.solid("Fore" + tag, [m(M.plate(el * .42 + wr * .58 + side * .46, side, a, [(-.34, .34), (.34, .34), (.42, -.10), (.0, -.52), (-.42, -.10)], .17, .74, .2))], WHITE)
        b.solid("Fore" + tag, [m(q) for q in M.vent(el * .42 + wr * .58 + side * .62, side, a, .34, .34, 2, .06)], NAVY)
        fist(b, "Fore" + tag, wr + np.array(d) * .10, d, palm, 1.16, m)

    # ---- the collar of the lost helmet, shards of its glass
    c, ax = np.array((0, -.36, 4.72)), np.array((0, -.34, 1.0))
    b.part("Collar", "Body", "part", "follow", tuple(c))
    b.part("CollarGlow", "Collar", "glow", glow=LIGHT)
    b.solid("Collar", [M.hoop(c, ax, 1.36, .20, .20, 12, 15)], WHITE)
    b.solid("Collar", [M.hoop(c + ax * .19, ax, 1.34, .13, .07, 12, 15, bevel=1)], NAVY)
    b.solid("CollarGlow", [M.hoop(c - ax * .02, ax, 1.50, .085, .05, 12, 15, bevel=1)], LIGHT)
    a3 = ax / np.linalg.norm(ax)
    g = np.array((0, a3[2], -a3[1]))
    for t0, t1, h0, h1, tip in ((-14, 20, .5, .95, .4), (20, 48, .8, .35, .3), (52, 82, .35, .62, .7), (-50, -14, .34, 1.15, .75), (-84, -54, .70, .30, .2)):
        t0, t1 = np.radians(t0), np.radians(t1)
        p = lambda t, h_, r: c + a3 * (.16 + h_) + (np.array((1.0, 0, 0)) * np.sin(t) + g * np.cos(t)) * (r + .16 * h_)       # noqa: E731
        tm = t0 + (t1 - t0) * tip
        b.solid("Collar", [hull([p(t, z, r) for t, z in ((t0, -.05), (t1, -.05), (t0, h0 * .55), (t1, h1 * .55), (tm, max(h0, h1) * 1.15)) for r in (1.27, 1.37)])], GLASS)
    for t in (100, 128, -100, -128):
        t = np.radians(t)
        b.solid("Collar", [M.bolt(c + (np.array((1.0, 0, 0)) * np.sin(t) + g * np.cos(t)) * 1.36 + a3 * .25, a3, .09)], WHITE)

    # ---- head
    f = Face(b, (0, -.98, 5.36), 1.46, LIGHT, 3, gape=34)
    skull = hull([(.44, .50, .46), (.50, -.38, .56), (.82, .04, .20), (.80, -.46, .04), (.58, .44, -.32), (.54, -.50, -.24)], True)
    muzzle = hull([(.30, -.42, .36), (.22, -1.00, .26), (.30, -1.16, .08), (.46, -1.0, -.04), (.46, -.9, -.20), (.30, -1.14, -.16), (.54, -.46, -.20)], True)
    brow = hull([(.10, -.62, .42), (.16, -.88, .38), (.70, -.62, .56), (.88, -.16, .68), (.76, -.42, .36), (.16, -.78, .24), (.44, -.12, .60)])
    cheek = hull([(.54, -.70, .0), (.96, -.26, .10), (.98, .08, -.24), (.74, -.50, -.40), (.46, -.36, -.16)])
    head = f.skull([skull, muzzle, *both(brow, cheek)], 350, fur, (132, 30, 52), .05)
    head.c = [np.array(DEEP, float) if c[0] == 132 and q.mean(0)[2] > f.at((0, -.8, -.06))[2] else c for q, c in zip(head.q, head.c)]
    down = (0, .62, -.78)                                                                       # a badger's face: a pale blaze, dark bands through the eyes, pale cheeks
    head.mark(stroke(f.at((0, -.6, .8)), (-.30, .80, -.52), [(.62, -.62), (.66, -.10), (.74, .36), (.80, .80)], (.20, .40, .44, .26), deep=1.3), BROWN)
    head.mark([window(f.at((0, -.6, .8)), down, [(-.12, .95), (.12, .95), (.30, .30), (.20, -.55), (-.20, -.55), (-.30, .30)], deep=1.4)], CREAM, False)
    head.mark([window(f.at((.9, -.5, -.18)), (-1, .35, 0), [(-.62, .20), (-.10, .30), (.70, .12), (.66, -.40), (-.62, -.40)], deep=1.1)], CREAM)
    eyes(f, head, (.44, -.70, .22), (-.46, .86, -.16), [(-.42, -.16), (-.28, .15), (.40, .33), (.52, .04), (.08, -.27)], [(-.21, -.08), (-.17, .02), (.24, .16), (.27, .05), (.03, -.10)], (30, 12, 16), DEEP)
    b.put("Head", head)
    b.solid("Head", f.h(hull([(.18, -1.02, .30), (.24, -1.14, .16), (.10, -1.28, .04), (.10, -1.04, .34), (.13, -1.24, .20)], True)), (44, 20, 26))
    chisel = lambda x, y, z, w, long, e: hull([(x + a * w, y + q, z) for a in (-1, 1) for q in (-.07, .07)] + [(x + a * w * 1.08, y + q - .05, z + long * .8) for a in (-1, 1) for q in (-.05, .06)] + [(x + a * w, y - .10, z + long) for a in (-1, 1 - e)])      # noqa: E731
    b.solid("HeadFace", f.h(chisel(.115, -1.07, -.10, .092, -.40, .9), chisel(-.115, -1.07, -.10, .092, -.29, 1.3), *both(F.horn([(.40, -.94, -.12), (.43, -1.0, -.30), (.41, -.93, -.50)], .09, 5, 3, up=(0, 1, 0), full=.45)), *row((.46, -.78, -.15), (.53, -.44, -.16), 3, .08, .22)), BONE)
    f.jaw([hull([(.50, -.18, -.18), (.48, -.24, -.56), (.30, -1.0, -.20), (.28, -1.06, -.38), (.22, -.92, -.62), (.52, -.54, -.24)], True)], 170, lambda c_, n: mix(CREAM, (196, 128, 84), np.clip(.1 - n[:, 2], 0, 1) * .9), (132, 30, 52))
    b.solid("JawFace", f.j(*both(F.horn([(.25, -.92, -.24), (.27, -.97, -.02), (.25, -.90, .20)], .09, 5, 3, up=(0, 1, 0), full=.45)), *row((.34, -.74, -.24), (.44, -.44, -.24), 2, .08, -.22)), BONE)
    b.solid("JawFace", f.j(loft([(0, -.32, -.18), (0, -.66, -.13), (0, -.88, -.16)], [(.24, .06), (.22, .07), (.10, .03)], 6)), (238, 100, 120))
    # ears: round, one torn; cheek fur and a ridge of hair over the skull
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else flip
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(f.at((.62 * s, .10, .46))))
        rim = [(.48, .34), (.60, .74), (.80, .94), (1.04, .90), (1.12, .66), (.94, .34)] if s > 0 else [(.48, .34), (.60, .74), (.74, .90), (.88, .70), (1.08, .74), (.94, .34)]
        b.solid("Ear" + tag, f.h(m(hull([(x, y, z) for x, z in rim for y in (.02, .24)]))), fur)
        b.solid("Ear" + tag, f.h(m(hull([(.76 + (x - .76) * .62, y, .60 + (z - .60) * .62) for x, z in rim for y in (-.03, .06)]))), BROWN)
    ruff, _ = H.row(head, [f.at(p) for p in ((.92, .12, .18), (.88, .12, -.24))], (.55, .75, -.55), 2, .95, PALE, "lock", 3, True)
    ridge, _ = H.row(head, [f.at(p) for p in ((0, -.40, .60), (0, .10, .60), (0, .46, .44))], (0, 1, .10), 4, .80, LOCK, "lock", 5, sway=0)
    b.put("Head", ruff, ridge, studs=False)

    # ---- the rocket pack
    p = np.array((0, 1.52, 3.86))
    b.part("Jetpack", "Body", "part", "thrust", tuple(p))
    b.part("JetpackGlow", "Jetpack", "glow", glow=LIGHT)
    b.solid("Jetpack", [hull([p + (x, y, z) for x in (-.58, .58) for y, z in ((-.62, .80), (-.62, -.80), (.10, .70), (.10, -.74), (.34, .40), (.34, -.44))])], NAVY)
    b.solid("Jetpack", M.vent(p + (0, .33, .10), (0, 1, 0), (0, 0, 1), .56, .66, 3), WHITE)
    b.solid("JetpackGlow", [M.plate(p + (0, .30, -.44), (0, 1, -.2), (0, 0, 1), [(-.24, .07), (.24, .07), (.18, -.07), (-.18, -.07)], .08, .8)], LIGHT)
    for s, tag in ((1, "L"), (-1, "R")):
        t = p + (.76 * s, .16, 0)
        b.put("Jetpack", F.bare([loft([t + (0, 0, z) for z in (-.98, -.80, .74, 1.12, 1.44)], [.40, .52, .52, .36, .12], 8, (0, 1, 0))]).paint(WHITE), studs=False)
        b.solid("Jetpack", [M.hoop(t + (0, 0, z), (0, 0, 1), .53, .07, .10, 8, 22.5, bevel=1) for z in (-.62, .56)] + [M.drum(t + (0, 0, 1.42), (0, 0, 1), .15, .10, 6)], M.metal((255, 158, 66), (184, 84, 30)))
        b.solid("Jetpack", [loft([t + (0, 0, z) for z in (-.92, -1.14, -1.50)], [.28, .34, .54], 8, (0, 1, 0)), M.hose([t + (.30 * s, -.30, .90), t + (.64 * s, -.72, 1.02), t + (.50 * s, -1.30, .62)], .10, 6)], RUBBER)
        b.solid("Jetpack", [M.plate(t + (.50 * s, .20, -.40), (0, 1, 0), (0, 0, 1), [(0, .50), (.62 * -s, -.22), (.62 * -s, -.62), (0, -.42)], .06, .8, .06)], NAVY)
        b.solid("Jetpack", [M.bolt(t + (0, .53, z), (0, 1, 0), .07) for z in (-.20, .16)], NAVY)
        b.solid("JetpackGlow", [loft([t + (0, 0, z) for z in (-1.44, -1.62, -1.94, -2.50)], [.42, .44, .28, 0], 7, (0, 1, 0))], LIGHT)
        b.spot("Jet" + tag, t + (0, 0, -1.7), "Jetpack")
    hair, _, _ = H.tail([(0, 1.05, 1.95), (0, 1.50, 1.70), (0, 1.95, 1.75), (0, 2.25, 2.05)], .34, LOCK, "brush", rows=(.55, .22), count=4)
    b.part("Tail", "Body", "part", "swish", (0, 1.08, 1.94))
    b.put("Tail", hair, studs=False)
    b.spot("Core", front + (0, -.4, 0), "Body")
    b.spot("Mouth", f.j((np.array([(0, -1.0, -.2)]), []))[0][0][0], "Jaw")
    return b
