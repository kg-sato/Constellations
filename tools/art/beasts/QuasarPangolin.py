"""QuasarPangolin (Celestial): the armoured hermit of the stars. A pangolin that walks upright, bent forward under a coat of scales as large as sword blades, light
between them; claws as long as its arms, a tongue of light, a string of star pearls round its neck. Its tail carries a quasar: a ball of light with two spears.
MOVE: it crosses its claws (0 to 0.3 s), curls up into a ball of blades, tail over the head (0.3 to 0.7 s), spins on the spot twice, faster and faster (0.7 to 1.4 s),
springs open with the arms flung wide (1.4 to 1.7 s) and stalks back into its stance (1.7 to 2.2 s).
EFFECT: while it spins, light (110, 226, 255) shines out between the scales and a flat blue disc turns round it; when it opens two straight beams burst from Quasar, up and
down, with small blue and white stars along them; short sparks fly from the claws (ClawL, ClawR)."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _brute as B  # noqa: E402
import _gear as G  # noqa: E402
import _hair as H_  # noqa: E402
import _mech as M  # noqa: E402
import _s10_abyss as X  # noqa: E402
import _s7_face as E  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, curve, hull, loft  # noqa: E402

BLUE, SKY, DEEP = (58, 78, 206), (156, 206, 255), (24, 26, 92)
SAND, CREAM, CLAY = (238, 206, 150), (255, 238, 198), (170, 124, 110)
GOLD, SUN, BRASS, BONE, MAW = (255, 206, 92), (255, 238, 160), (196, 126, 44), (255, 250, 232), (84, 26, 104)
GLOW = (96, 220, 255)
SCALE = [(0, DEEP), (.40, BLUE), (.74, (84, 122, 236)), (.80, SKY), (1, (226, 242, 255))]
CLAW = [(0, DEEP), (.45, (96, 120, 200)), (1, (244, 250, 255))]

skin_ = X.shade(CREAM, SAND, CLAY)
plate = X.shade((92, 124, 244), BLUE, DEEP)
gold = X.shade(SUN, GOLD, BRASS)


def coat_of(b, part, comb, lines, way, size, count, **how):
    """rows of large scales on a part, one behind the other in straight columns; one blue and one light edge, so that the back stays calm"""
    how = {"rise": .07, "thick": .08, **how}
    for j, ln in enumerate(lines):
        low, top = X.shingles(comb, H_.spaced(ln, count[j % len(count)])[0], way, size[j] if hasattr(size, "__len__") else size, **how)
        b.solid(part, low, SKY)
        b.solid(part, top, plate)


def rows(line, side, high, at, wide=112, n=9, x=(1, 0, 0)):
    """lines of places round the back of a limb: line = its middle, side and high = half its width and its height above the middle, at = where (0 to 1)"""
    c, k = curve(line, 40), np.linspace(0, 1, len(side))
    out = []
    for s in at:
        i = int(round(s * 40))
        t = X.unit(c[min(i + 1, 40)] - c[max(i - 1, 0)])
        r = X.unit(np.cross(t, np.cross(np.array(x, float), t)))
        up = np.cross(r, t)
        up = up if up @ (0, .6, 1) > 0 else -up
        a = np.radians(np.linspace(-wide, wide, n))
        out.append([c[i] + r * np.sin(q) * np.interp(s, k, side) + up * np.cos(q) * np.interp(s, k, high) for q in a])
    return out


def build():
    b = F.Beast("QuasarPangolin", "Celestial", 8.6, 9.5)

    # ---- body: bent forward, a pale belly, a coat of light over its back and the blades over that
    b.part("Body", None, "part", "breathe", (0, .6, 3.6))
    b.part("BodyGlow", "Body", "glow", glow=GLOW)
    spine = [(0, 2.05, 2.75), (0, 1.40, 3.25), (0, .55, 3.98), (0, -.40, 4.62), (0, -1.25, 5.02), (0, -1.95, 5.20), (0, -2.45, 5.28)]
    wide, belly, back = (.82, 1.12, 1.28, 1.40, 1.20, .78, .60), (.75, 1.0, 1.12, 1.16, 1.02, .74, .60), (.72, .95, 1.06, 1.12, .98, .70, .56)
    low = (0, -.6, -.8)
    body = F.skin([loft(spine, list(zip(wide, belly, back)), 9, low, square=.92), *both(blob((.92, -.95, 4.70), (.62, .70, .66)), blob((.70, 1.10, 3.10), (.62, .80, .74)))], 340, .06, 2, True).paint(skin_)
    b.put("Body", body)
    plates = [np.array(p) for p in spine[:6]]
    b.solid("Body", F.scutes(plates, [w * .70 for w in wide[:6]], [q * .90 for q in belly[:6]], lambda i: low, .13), X.shade((255, 248, 222), CREAM, SAND))
    coat = F.bare([loft(spine, [(w * 1.03, .12, q * 1.08) for w, q in zip(wide, back)], 10, low)])
    b.put("BodyGlow", coat)
    comb = H_.Comb(coat)
    at = np.linspace(.05, .90, 6)
    coat_of(b, "Body", comb, rows(spine, wide, back, at, 104), (0, .80, -.45), np.interp(at, (0, .3, .65, 1), (1.35, 1.75, 1.80, 1.20)), (5,), wide=.42)

    # ---- legs
    for tag, s, step in (("L", 1, -.35), ("R", -1, .25)):
        hip, knee, hock, foot = (.86 * s, 1.0, 2.75), (1.24 * s, .12 + step, 1.90), (1.12 * s, 1.05 + step, 1.0), (1.16 * s, .42 + step)
        up, lo, claws = F.limb(hip, knee, hock, foot, ((.60, .86), .44, .32), (170, 260), w=1.22, l=1.6, h=.46, toes=3, claw=1.7)
        b.leg(tag, hip, knee, up.paint(skin_), lo.paint(skin_))
        b.solid("Shin" + tag, claws, lambda c, n: F.ramp(CLAW, 1 - c[:, 2] / .3))
        h, k, w = (np.array(q, float) for q in (hip, knee, hock))
        coat_of(b, "Leg" + tag, H_.Comb(up), [[h * (1 - t) + k * t + (s * .55, y, 0) for y in (-.4, 0, .4)] for t in (.84, .40, -.05)], k - h + (0, .3, 0), (1.15, 1.40, 1.45), (1,), wide=.52)
        coat_of(b, "Shin" + tag, H_.Comb(lo), [[k * (1 - t) + w * t + (s * .10 + x, -.42, .05) for x in (-.3, 0, .3)] for t in (.60, .12)], w - k + (0, -.6, 0), .80, (1,), wide=.46)

    # ---- arms with claws like scythes
    for tag, s, fwd in (("L", 1, -.35), ("R", -1, .10)):
        sh, el, wr = np.array((1.18 * s, -1.05, 4.62)), np.array((1.98 * s, -.78 + fwd * .4, 3.55)), np.array((1.78 * s, -2.10 + fwd, 3.02))
        d, palm = X.unit((-.10 * s, -.78, -.62)), X.unit((-.12 * s, .45, -.88))
        side = X.unit(np.cross(d, palm))
        side = side if side[0] * s > 0 else -side
        fist = [hull([wr + side * x * w + palm * y + d * z for x in (-1, 1) for w, y, z in ((.32, -.22, -.12), (.32, .22, -.12), (.50, -.26, .40), (.50, .24, .40), (.44, -.16, .66), (.44, .16, .66))])]
        top, fore = B.arm(sh, el, wr, (.62, .42, .50, .36), fist, (150, 260))
        B.put(b, tag, sh, el, top.paint(skin_), fore.paint(skin_))
        for x, q in ((-.36, .84), (0, 1.0), (.36, .90)):
            o = wr + side * x + d * .52 - palm * .04
            b.put("Fore" + tag, G.claw([o, o + d * .80 * q - palm * .16 + side * x * .22, o + d * 1.50 * q + palm * .26 * q + side * x * .34, o + d * 1.85 * q + palm * .82 * q + side * x * .34], .205, CLAW, cuff=GOLD, up=-palm), studs=False)
        b.spot("Claw" + tag, wr + d * 2.2 + palm * .5, "Fore" + tag)
        coat_of(b, "Arm" + tag, H_.Comb(top), [[sh * (1 - t) + el * t + (s * .5, y, .2) for y in (-.4, 0, .4)] for t in (.78, .32, -.16)], el - sh + np.array((0, .2, 0)), (1.20, 1.45, 1.50), (1,), wide=.52)
        coat_of(b, "Fore" + tag, H_.Comb(fore), [[el * (1 - t) + wr * t + side * x - palm * .5 for x in (-.3, 0, .3)] for t in (.72, .30, -.08)], d, (.92, 1.05, 1.05), (1,), wide=.56)

    # ---- the tail: broad, flat, a saw of blades on both edges; it rises at the end and holds the quasar
    line = curve([(0, 1.75, 3.00), (.05, 2.75, 2.00), (.35, 3.75, 1.25), (1.05, 4.65, 1.02), (1.95, 5.05, 1.55), (2.45, 4.85, 2.75), (2.45, 4.45, 3.85)], 18)
    w = np.interp(np.arange(19), (0, 4, 11, 18), (.92, .90, .62, .20))
    b.part("Tail", "Body", "part", "wag", (0, 1.95, 2.85))
    b.part("Tail2", "Tail", "part", "swish", line[9])
    for name, i0, i1 in (("Tail", 0, 9), ("Tail2", 9, 18)):
        x = np.array((1, -.1, 0)) if name == "Tail" else np.array((.5, -1, .2))
        seg = line[i0:i1 + 1]
        t = np.gradient(line, axis=0)[i0:i1 + 1]
        up = np.array([X.unit(np.cross(np.cross(q, (0, 0, 1) if i < 11 else (-.6, .3, .1)), q)) for i, q in enumerate(t, i0)])
        s = F.skin([loft(seg, [(q * .95, q * .58) for q in w[i0:i1 + 1]], 8, up[len(up) // 2]), blob(line[i0], (w[i0] * .62,) * 3)], 150, .055, 1).paint(skin_)
        b.put(name, s)
        b.part(name + "Glow", name, "glow", glow=GLOW)
        b.put(name + "Glow", F.bare([loft(seg, [(q * .98, q * .66, q * .30) for q in w[i0:i1 + 1]], 8, up[len(up) // 2])]))
        c = H_.Comb(F.bare([loft(seg, [(q * 1.0, q * .68) for q in w[i0:i1 + 1]], 8, up[len(up) // 2])]))
        for i in range(i1 - 1, i0 - 1, -1):
            j = i - i0
            sd = X.unit(np.cross(t[j], up[j]))
            q = w[i] * 1.30 + .22
            if (i1 - i) % 2:                                             # one broad scale after the other down the middle
                coat_of(b, name, c, [[line[i] + up[j] * w[i] * .8 + sd * a for a in (-.1, .1)]], t[j], q + .25, (1,), wide=.60)
            if i % 2 == 0:                                                # the saw
                for e in (1, -1):
                    k = (1, .66, .85)[i // 2 % 3]
                    b.put(name, G.fin(line[i] + sd * e * w[i] * .82, sd * e + t[j] / np.linalg.norm(t[j]) * .95, X.unit(t[j]), (w[i] * 1.05 + .16) * k, (w[i] * .36 + .06) * k, SCALE), studs=False)
    o, d = line[18], X.unit(line[18] - line[16])
    star = o + d * 1.12
    for a in (0, 120, 240):                                               # three prongs hold it without touching it
        e1 = X.unit(np.cross(d, (1, .2, 0)))
        r = e1 * np.cos(np.radians(a)) + np.cross(d, e1) * np.sin(np.radians(a))
        b.put("Tail2", G.claw([o - d * .15, o + d * .22 + r * .55, o + d * .80 + r * .86, o + d * 1.42 + r * .74], .17, CLAW, cuff=None, up=r), studs=False)
    b.solid("Tail2", [M.hoop(o, d, .27, .08, .12, 9)], gold)
    b.part("Quasar", "Tail2", "part", "spin", tuple(star))
    b.part("QuasarGlow", "Quasar", "glow", glow=GLOW)
    ax = X.unit((.30, -.15, 1))
    b.solid("QuasarGlow", [blob(star, (.40, .40, .40)), loft([star + ax * h for h in (.30, .62, 1.05, 2.15)], [.10, .17, .10, 0], 6, (0, 1, 0)), loft([star - ax * h for h in (.30, .62, 1.0, 1.75)], [.10, .17, .10, 0], 6, (0, 1, 0)),
                           *[X.swirl(star, ax, .56, 1.08, 170, .12, .03, k, 8) for k in (0, 180)]], GLOW)
    b.solid("Quasar", [M.hoop(star, ax, .50, .05, .05, 14), M.hoop(star, ax, 1.16, .05, .04, 16)], gold)
    b.spot("Quasar", star, "Quasar")

    # ---- head: a helmet of scales, a long armoured snout, a tongue of light
    H = E.Frame((0, -2.62, 5.42), 1.42, (13, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(H.at((0, .3, 0))))
    skull = hull([(.40, .55, .46), (.44, -.30, .54), (.64, .05, .12), (.58, -.38, .0), (.44, .50, -.34), (.46, -.5, -.18)], True)
    muzzle = hull([(.30, -.36, .46), (.18, -1.50, .16), (.24, -1.78, .10), (.25, -1.72, -.10), (.18, -1.94, .02), (.42, -.5, -.18), (.32, -1.1, -.13)], True)
    brow = hull([(.10, -.72, .44), (.15, -1.05, .38), (.64, -.62, .52), (.92, .04, .76), (.72, -.38, .34), (.15, -.92, .24), (.40, -.10, .66)])
    cheek = hull([(.44, -.74, .0), (.78, -.22, .10), (.94, .36, -.02), (.70, .0, -.42), (.40, -.42, -.16)])
    head = F.skin(H(skull, muzzle, *both(brow, cheek)) + [loft([spine[5], spine[6], H.at((0, .2, 0))], [.60, .58, .58], 8, low)], 420, .042, 1, True).paint(skin_)
    E.maw(head, H, (0, 0, -1), MAW, .55, -.40)
    way = X.unit((-.55, .82, -.14))
    eye = H_.Comb(head).out(H.at((.46, -.76, .20)) - H.to(way) * 2, H.to(way))
    E.eyes(b, head, H, (eye - H.p) @ H.m / H.k, way, DEEP, GLOW, CLAY, 1.05, deep=.5)
    b.put("Head", head)
    top = H_.Comb(head)
    for j, (y, q, n) in enumerate(((.36, .78, 3), (-.10, .74, 2), (-.56, .62, 1), (-1.00, .48, 1), (-1.38, .34, 1))):
        half = np.interp(y, (-1.5, -.4, .4), (.12, .40, .62))
        ln = [top.out(H.at((0, y, 1.6)), H.to((0, 0, -1)))] * 2 if n == 1 else [H.at((x, y + .12 * abs(x), .72 - .55 * abs(x) ** 1.6)) for x in np.linspace(-half, half, 5)]
        coat_of(b, "Head", top, [ln], H.to((0, 1, .28)), q * 1.62, (n,), wide=.44)
    for x, y, z, d, q in ((0, .46, .56, (0, 1, .62), 1.35), (.36, .46, .48, (.42, 1, .48), 1.15), (.64, .38, .22, (.85, 1, .20), .95), (.72, .34, -.08, (.9, 1, -.25), .70)):    # the crest of the helmet: long blades behind the skull
        for m_ in ((lambda v: v, H_.mirror) if x else (lambda v: v,)):
            b.put("Head", m_(G.fin(H.at((x, y, z)), H.to(d), H.to((0, 1, 0)), 1.25 * q, .27 * q, SCALE, edge=GOLD)), studs=False)
    b.part("HeadFace", "Head", "face")
    b.solid("HeadFace", H(*X.teeth([(.10, -1.84, -.05), (.24, -1.62, -.08), (.36, -.95, -.12), (.42, -.55, -.14)], 6, (.30, .16), (.062, .05), 0, .05, -1)), BONE)
    b.solid("HeadFace", H(*both(M.plate((.16, -1.76, .12), (.6, -.55, .6), (0, .3, 1), [(-.05, .05), (.06, .05), (.06, -.05), (-.05, -.05)], .02, .6, .03))), DEEP)
    hinge = (0, -.28, -.20)
    b.part("Jaw", "Head", "part", "snap", tuple(H.at(hinge)))
    J = H.open(hinge, 24)
    jaw = F.skin(J(hull([(.42, -.14, -.17), (.38, -.24, -.44), (.20, -1.52, -.20), (.12, -1.70, -.20), (.12, -1.60, -.36), (.24, -1.1, -.44), (.42, -.58, -.24)], True)), 130, .04, 1, True).paint(skin_)
    E.maw(jaw, H, E.tongue_way(24), MAW, .8, 9, 9)
    b.put("Jaw", jaw)
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", J(*X.teeth([(.08, -1.62, -.20), (.20, -1.42, -.20), (.36, -.70, -.22)], 5, (.24, .14), (.055, .045), 0, .05, 1)), BONE)
    b.part("JawGlow", "Jaw", "glow", glow=GLOW)
    b.solid("JawGlow", J(loft(curve([(0, -.30, -.14), (0, -1.0, -.10), (.02, -1.75, .02), (.10, -2.45, -.22), (.05, -2.95, -.10), (-.08, -3.25, .22)], 9), [(q, q * .5) for q in (.15, .15, .14, .12, .10, .09, .08, .06, .045, .02)], 6)), GLOW)

    # ---- star pearls round its neck
    b.part("Pearls", "Body", "part", "sway", (0, -1.7, 5.1))
    b.part("PearlsGlow", "Pearls", "glow", glow=GLOW)
    for i, a in enumerate(np.radians(np.linspace(-150, 150, 13))):
        q = np.cos(a) * .5 + .5
        p = np.array((np.sin(a) * (.98 + .14 * q), -1.72 - .62 * q + .25 * (1 - q), 4.92 - .98 * q ** 1.6 + .38 * (1 - q)))
        r = .16 + .14 * q ** 2
        if i % 3 == 0:
            b.solid("PearlsGlow", [loft([p + (0, 0, h * r) for h in (-1, -.55, .55, 1)], [r * .5, r, r, r * .5], 7, (0, 1, 0))], GLOW)
        else:
            b.solid("Pearls", [loft([p + (0, 0, h * r) for h in (-1, -.55, .55, 1)], [r * .5, r, r, r * .5], 7, (0, 1, 0))], gold)
    b.spot("Mouth", H.at((0, -1.8, -.3)), "Head")
    b.spot("Heart", (0, -.2, 4.3), "Body")
    return b
