"""SlumberKoala (Epic): the dream ogre. As broad as a door, a cape of dusk-coloured fur, horns that bend like two moons, eyes that never open more than half.
MOVE: 0 to .8 s it yawns: Head back 20 degrees, Jaw open 30, both arms out to the side; .8 to 1.3 s it swings ArmR in a wide arc down across its body, 1.3 to
1.7 s ArmL the other way, the body turns with each blow; 1.7 to 2.2 s it sinks back and its eyes close for a moment.
EFFECT: at .5 s five small square-cut moons drift out of Mouth, rise, sway and fade over 1.6 s, soft yellow; with each blow a pale lavender arc behind HandL and
HandR; the moon on its belly (BodyGlow) dims and comes back with the breath."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, horn, hull, loft, mix, ramp, window
from beasts import _brute, _gear as G, _hair as H, _head, _moon

FUR, DUSK, NIGHT = (158, 132, 222), (104, 80, 176), (48, 34, 98)
WHITE, HAZE = (246, 242, 255), (204, 192, 240)
LIGHT = (255, 226, 120)
CAPE = [(0, NIGHT), (.30, DUSK), (.70, FUR), (1, (204, 184, 250))]
BIB = [(0, (150, 134, 206)), (.40, HAZE), (1, WHITE)]


def fur(c, n):
    return mix(mix(FUR, (190, 168, 244), np.clip(n[:, 2], 0, 1)), DUSK, np.clip(-n[:, 2], 0, 1) * .8)


def build():
    b = F.Beast("SlumberKoala", "Epic", 7.0, 7.0)
    b.part("Body", None, "part", "breathe", (0, .2, 2.6))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    body = F.skin([loft([(0, .50, 1.55), (0, .46, 2.10), (0, .30, 2.85), (0, .08, 3.60), (0, -.16, 4.25), (0, -.42, 4.75)], [(.98, .80, .72), (1.24, 1.02, .86), (1.36, 1.10, .92), (1.62, 1.02, .96), (1.56, .84, .90), (.84, .56, .60)], 8, (0, -1, 0), square=.9),
                   *both(blob((1.36, -.05, 4.15), (.74, .74, .66), (0, 20, 0)), blob((.62, -.62, 3.72), (.62, .42, .46)))], 330, .07, 2, True).paint(fur)
    # a pale belly with a jagged rim, the moon on it
    body.mark([window((0, -1, 2.55), (0, 1, 0), [(-.86, .95), (.86, .95), (.94, .10), (.60, -.78), (-.60, -.78), (-.94, .10)])], HAZE, False, least=.05)
    for x, z in ((-.70, 1.92), (0, 1.74), (.70, 1.92)):
        body.mark([window((x, -1, z), (0, 1, 0), [(-.36, .10), (.36, .10), (0, -.40)])], HAZE, False, least=.02)
    # a belt of rope and leather, the moon is its buckle; a lantern of sleep hangs from it
    b.put("Body", G.strap(body, (0, .42, 2.36), (0, 0, 1), .34, [(0, (62, 40, 84)), (.5, (104, 66, 118)), (1, (160, 110, 160))], G.GOLD), studs=False)
    at, out = G.spot(body, (0, .42, 2.36), (0, 0, 1), 180)
    b.solid("BodyGlow", [_moon.crescent(at + out * .20, out, .40, .15, .12, 236, 28, 9)], LIGHT)
    b.put("Body", G.place(G.plaque([(math.sin(a) * .58, math.cos(a) * .58) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], G.GOLD, NIGHT, .10, .10, .02), at + out * .08, out), studs=False)
    hip, _ = G.spot(body, (0, .42, 2.36), (0, 0, 1), -122)
    b.part("Lantern", "Body", "part", "sway", tuple(hip))
    b.part("LanternGlow", "Lantern", "glow", glow=LIGHT)
    lamp, shine = G.split(G.place(G.lantern(.62, G.GOLD, LIGHT), hip + (-.16, -.10, -.02), (0, -1, 0)), LIGHT)
    b.put("Lantern", lamp, studs=False)
    b.put("LanternGlow", shine, studs=False)
    b.put("Body", body)

    # ---- fur: long locks that hang from the nape over the whole back, a white bib under the chin
    down = lambda p, n: np.array((n[0] * .25, n[1] * .25, -1.0))                                                # noqa: E731
    line = lambda z, r, d, lo, hi, m=6: [(math.sin(a) * r, -math.cos(a) * d - .05, z) for a in np.radians(np.linspace(lo, hi, m))]      # noqa: E731
    long_ = dict(thick=.50, lift=1.5, curl=.07, cling=.6, drop=.35, full=1.45)
    for z, r, d, lo, count, ln, seed in ((3.60, 1.7, 1.4, 92, 5, 1.95, 8), (4.62, 1.5, 1.1, 66, 5, 2.05, 5)):
        b.put("Body", H.row(body, line(z, r, d, lo, 180), down, count, ln, CAPE, "lock", seed, True, **long_)[0], studs=False)
    b.put("Body", H.row(body, line(4.30, 1.5, 1.2, 0, 66), down, 4, 1.75, BIB, "lock", 3, True, **long_)[0], studs=False)

    # ---- legs: short, wide apart
    for s, tag, y in ((1, "L", -.18), (-1, "R", .16)):
        up, low, claws = F.limb((.74 * s, .32, 1.90), (1.12 * s, -.10 + y, 1.18), (1.12 * s, .22 + y, .60), (1.18 * s, -.18 + y), ((.60, .68), .48, .42), (120, 210), w=1.24, l=1.42, h=.52, toes=3, claw=1.2)
        low.paint(fur).mark(F.below(.62), NIGHT, **F.ROUND)
        b.leg(tag, (.74 * s, .32, 1.90), (1.12 * s, -.10 + y, 1.18), up.paint(fur), low)
        b.solid("Shin" + tag, claws, HAZE)

    # ---- arms: the L arm hangs down to its knees, the R arm gropes forward like a sleepwalker's
    for s, tag, el, wr, way, palm in ((1, "L", (2.34, .30, 2.95), (2.42, -.62, 1.92), (.05, -.30, -1), (-.25, .9, -.1)), (-1, "R", (-2.36, -.02, 3.10), (-2.12, -1.50, 2.86), (.12, -1, -.18), (0, -.2, -1))):
        sh, el, wr = (1.78 * s, -.06, 4.12), np.array(el), np.array(wr)
        flesh, claws = _brute.hand(wr, way, palm, s, 1.08, 4, .55, 1.0)
        top, low = _brute.arm(sh, el, wr, (.74, .50, .60, .44), flesh, (110, 270))
        top.paint(fur)
        # long hair falls from the shoulder over the upper arm
        a = (el - sh) / np.linalg.norm(el - sh)
        over = [np.array(sh) - a * .42 + (s * math.sin(q) * .9, -math.cos(q) * .9, .30 * math.sin(q)) for q in np.linspace(-.35, math.pi + .35, 9)]
        cape = H.row(top, over, tuple(a), 7, 1.95, CAPE, "lock", 11, **long_)[0]
        d = (wr - el) / np.linalg.norm(wr - el)
        low.paint(fur).mark([[(wr - d * .10, -d)]], NIGHT, **F.ROUND)
        _brute.put(b, tag, sh, el, top, low)
        b.put("Arm" + tag, cape, studs=False)
        b.solid("Fore" + tag, claws, lambda c, n: mix(HAZE, WHITE, .5 + .5 * n[:, 2]))
        # and from the elbow over the wrist, longest below, as an ape has it
        t = np.cross(d, (1, 0, 0))
        t /= np.linalg.norm(t)
        u = np.cross(d, t)
        ring = [el + (wr - el) * .16 + (t * math.cos(a) + u * math.sin(a)) * .75 for a in np.linspace(0, 2 * math.pi, 13)]
        b.put("Fore" + tag, H.row(low, ring, tuple(d + (0, 0, -.35)), 9, 1.75, CAPE, "lock", 5, **long_)[0], studs=False)
        b.spot("Hand" + tag, wr + np.array(way) / np.linalg.norm(way) * 1.3, "Fore" + tag)

    # ---- head: a heavy brow over eyes that are half shut, a nose like a shield, tusks in the lower jaw
    f = _head.Face(b, (0, -.92, 4.82), 1.62, LIGHT, 8, gape=15, hinge=(0, -.20, -.20))
    brow = hull([(.04, -.66, .50), (.10, -.84, .44), (.66, -.58, .50), (.86, -.18, .60), (.76, -.40, .36), (.08, -.78, .32), (.40, -.10, .70)])
    cheek = hull([(.42, -.74, .02), (.78, -.40, .12), (.90, -.04, -.12), (.70, -.40, -.38), (.40, -.5, -.18)])
    head = f.skull([hull([(.50, .46, .58), (.58, -.30, .64), (.78, .0, .22), (.76, -.44, .0), (.56, .4, -.40), (.52, -.5, -.26)], True),
                    hull([(.36, -.42, .30), (.30, -.88, .16), (.36, -.94, -.04), (.40, -.84, -.20), (.50, -.4, -.24)], True), *both(brow, cheek)], 410, fur, (112, 40, 96), .05)
    head.mark([window(f.at((0, -.9, -.10)), (0, 1, 0), [(-.62, .16), (.62, .16), (.80, -.60), (-.80, -.60)], deep=.8)], HAZE, False, least=.1)
    f.eyes(head, (.47, -.66, .07), (-.34, .92, -.12), [(-.34, -.20), (-.28, .14), (.34, .20), (.42, -.04), (.12, -.30)], [(-.24, -.14), (-.23, .01), (.30, .06), (.33, -.06), (.10, -.21)], NIGHT, DUSK)
    b.put("Head", head)
    b.solid("Head", f.h(hull([(.10, -.74, .46), (.17, -.90, .38), (.22, -1.08, .12), (.17, -1.12, -.06), (.08, -1.06, -.14), (.18, -.80, -.06), (.14, -.70, .3)], True)), lambda c, n: mix(NIGHT, (98, 78, 160), np.clip(n[:, 2], 0, 1)))
    f.jaw([hull([(.52, -.14, -.22), (.50, -.24, -.54), (.36, -.94, -.22), (.33, -1.0, -.44), (.24, -.82, -.66), (.56, -.46, -.26)], True)], 170, lambda c, n: mix(HAZE, DUSK, np.clip(-n[:, 2], 0, 1)), (112, 40, 96), .045)
    b.solid("JawFace", f.j(*both(horn([(.29, -.92, -.26), (.36, -1.04, -.02), (.33, -.99, .26)], .11, 6, 4, up=(0, 1, 0), full=.5), *_head.row((.10, -.95, -.24), (.17, -.95, -.24), 2, .06, -.15, False))), (255, 248, 232))
    b.solid("HeadFace", f.h(*_head.row((.40, -.78, -.18), (.48, -.52, -.20), 3, .062, .17)), (255, 248, 232))
    # ears: large and round, a pale hollow, white tufts that hang out of them
    for s, tag in ((1, "L"), (-1, "R")):
        b.part("Ear" + tag, "Head", "part", "flop", tuple(f.at((.66 * s, .02, .36))))
        o = np.array((1.34, .06, .36))
        rim = [o + (math.cos(a) * .74, .08 * math.sin(a), math.sin(a) * .72) for a in np.linspace(0, 2 * math.pi, 13)[:-1]]
        ear = F.skin(f.h(hull([p + (0, -.10, 0) for p in rim] + [o + (p - o) * .76 + (0, .26, 0) for p in rim]), loft([(.56, .10, .30), (.95, .08, .34)], [.30, .34], 6, (0, 1, 0))), 150, .05, 1).paint(fur)
        side = (lambda q: q) if s > 0 else H.mirror
        bowl = [((p - o)[0] * .74 * f.K, (p - o)[2] * .74 * f.K) for p in rim]
        ear.mark([window(f.at(o), (0, 1, 0), bowl, deep=.5)], (232, 200, 236), False)
        b.put("Ear" + tag, side(ear))
        roots = [f.at(p) for p in ((.86, -.14, .80), (.84, -.16, .42), (.92, -.14, .02))]
        tuft = H.row(ear, roots, lambda p, n: np.array((1, -.25, -.55)), 4, 1.55, BIB, "lock", 4, thick=.55, lift=1.8, cling=.35, curl=.10, full=1.2)[0]
        edge = H.row(ear, [f.at(rim[k]) for k in (2, 1, 0, 11, 10, 9, 8)], lambda p, n: (p - f.at(o)) * (1, .2, 1) + (0, .1, -.55), 5, .95, CAPE, "lock", 6, thick=.45, cling=.05, full=1.2)[0]
        b.put("Ear" + tag, side(tuft), side(edge), studs=False)
    # cheek fur and a forelock frame the face
    b.put("Head", H.row(head, [f.at((.74, -.26, .02)), f.at((.76, -.24, -.20)), f.at((.60, -.30, -.42))], (.55, .30, -1), 3, 1.45, BIB, "lock", 2, True, thick=.5, lift=1.4, curl=.08, cling=.4)[0], studs=False)
    b.put("Head", H.row(head, [f.at((.02, .02, .74)), f.at((.34, .02, .72))], (.35, -1, .15), 2, .85, CAPE, "lock", 9, True, thick=.5, lift=1.3)[0], studs=False)
    # horns that stand up between the ears, each bent like a young moon
    b.part("Horns", "Head", "part", "follow", tuple(f.at((0, .2, .6))))
    bow = [(.36, .10, .60), (.66, .06, 1.02), (1.06, .0, 1.42), (1.24, -.10, 2.00), (1.02, -.18, 2.52)]
    left = G.horn([f.at(p) for p in bow], .27 * f.K, [(0, (92, 68, 148)), (.35, (190, 160, 196)), (.70, (246, 224, 196)), (1, (255, 250, 226))], 5, socket=DUSK)
    b.put("Horns", left, H.mirror(left), studs=False)
    # three small moons of a dream that go round its horns
    b.part("Dreams", "Head", "part", "orbit", tuple(f.at((0, 0, 1.7))))
    b.part("DreamsGlow", "Dreams", "glow", glow=LIGHT)
    for i in range(3):
        a = 2 * math.pi * i / 3 + .5
        d = np.array((math.sin(a), -math.cos(a), 0))
        c = f.at((0, 0, 1.55 + .22 * (i - 1))) + d * 1.45
        b.solid("DreamsGlow", [_moon.crescent(c, d, .20, .085, .07, 230, (30, -40, 80)[i], 7)], LIGHT)
        b.solid("Dreams", [hull([c + d * e + (0, 0, z) + np.array((d[1], -d[0], 0)) * x for e in (-.06, .06) for x, z in ((0, .13), (.05, 0), (0, -.13), (-.05, 0))])], WHITE)
    b.spot("Mouth", f.at((0, -1.0, -.25)), "Jaw")
    b.spot("Belly", (0, -1.0, 2.6), "Body")
    return b
