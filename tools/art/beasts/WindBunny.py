"""WindBunny (Uncommon): a jackalope of the storm. It crouches on huge hind legs, claws raised like a boxer, ears swept back like blades
between branched antlers whose points glow.
MOVE: 2.1 s. 0 to .42 it presses itself down, ears flat; it shoots straight up by half its height, arms (LegFL, LegFR) thrown back; at .92, at the top,
both hind legs kick out forward; 1.22 it lands with a small second bounce; 2.1 rest.
EFFECT: a whirl of mint and white wind rises with it from the ground; the kick throws wind blades from FootL and FootR and pink sparks from AntlerL and
AntlerR; landing, a flat ring of wind. The scarf (Scarf) streams by itself; it hangs down in the leap and stands up in the fall."""
import numpy as np

import beast_facets as F
from beast_facets import blob, both, flip, horn, hull, loft, mix, ramp, stroke, window
from beasts import _face
from beasts import _gear as G
from beasts import _hair as H
from beasts._trim import band, thorn

MINT, SEA, WHITE = (150, 250, 212), (38, 168, 160), (250, 255, 252)
STORM, DEEP, LIGHT = (24, 84, 108), (12, 40, 62), (255, 128, 190)
BONE, MOUTH, ROSE = (255, 250, 236), (150, 40, 84), (255, 170, 200)
SCARF = [(0, (150, 16, 74)), (.5, (232, 44, 112)), (1, (255, 132, 170))]
RUFF = [(0, (84, 176, 176)), (.38, (196, 242, 232)), (.75, WHITE), (1, WHITE)]


def fur(c, n):
    return mix(MINT, SEA, np.clip(.38 - .75 * n[:, 2], 0, 1) ** 1.1)


def arm(b, tag, s, elbow, wrist):
    """a foreleg used as an arm: it ends in a hand with three long claws"""
    h, e, w = (np.array(p, float) * (s, 1, 1) for p in ((.86, -.72, 3.42), elbow, wrist))
    d = (w - e) / np.linalg.norm(w - e)
    up = F.skin([loft([h + (-.18 * s, .05, .28), h, h * .5 + e * .5, e, e + (e - h) * .1], [.34, .46, .38, .30, .18], 8, (0, -1, 0))], 110, .05, 1).paint(fur)
    low = F.skin([blob(e, (.29,) * 3), loft([e, e * .5 + w * .5, w, w + d * .26], [.27, .33, .24, .32], 8, (0, 0, 1))], 120, .045, 1).paint(fur)
    low.mark([[(e * .30 + w * .70, -d)]], STORM, **F.ROUND)
    b.leg(tag, tuple(h), tuple(e), up, low)
    for x in (-1, 0, 1):
        o = w + d * .34 + (x * .20, 0, .02)
        b.solid("Shin" + tag, [horn([o - d * .12, o + d * .30 + (x * .06, 0, .06), o + d * .58 + (x * .08, 0, -.22)], .12, 4, 3, up=(1, 0, 0), full=.4)], BONE)
    b.solid("Shin" + tag, [thorn(e - d * .12, e - d * .66 + (0, .10, .16), (0, 0, 1), .20)], STORM)
    # wraps of a boxer round the forearm, one end loose in the wind
    side = np.array((1.0, 0, 0))
    for i in range(2):
        b.solid("Shin" + tag, [band(e + (w - e) * (.32 + .24 * i), d + side * (.28 * (-1) ** i), (.37 - .045 * i, .37 - .045 * i), .17, .04, 7)], (WHITE, ROSE)[i])
    o = e + (w - e) * .32 + (.34 * s, 0, -.10)
    b.solid("Shin" + tag, [hull([o + p for p in ((0, -.09, 0), (0, .09, .04), (.10 * s, .34, -.12), (.10 * s, .32, .10), (.02 * s, .80, .02), (.02 * s, .70, -.14), (.05 * s, .4, 0))])], WHITE)


def build():
    b = F.Beast("WindBunny", "Uncommon", 7.0, 6.8)       # 5.5 to its ears, the rest is antler

    # ---- trunk: a sprinter's back, bent like a spring
    b.part("Body", None, "part", "breathe", (0, .4, 2.6))
    body = F.skin([
        loft([(0, 1.60, 1.80), (0, 1.20, 2.10), (0, .65, 2.60), (0, .10, 3.00), (0, -.45, 3.40), (0, -.90, 3.78), (0, -1.20, 4.20), (0, -1.36, 4.55)],
             [(.62, .56), (1.06, .94), (1.16, 1.0), (1.02, .86), (1.24, 1.0), (1.02, .86), (.62, .58), (.52, .50)], 8, square=.88),
        *both(blob((.52, -.55, 3.72), (.44, .56, .42), (30, 0, 0)))], 210, .05, 2, True).paint(fur)
    body.mark([window((0, -1, 2.7), (0, .86, .5), [(-.56, 1.9), (.56, 1.9), (.98, 1.3), (.84, .2), (.52, -.9), (0, -1.3), (-.52, -.9), (-.84, .2), (-.98, 1.3)])], WHITE, False, least=.10)
    # a storm front over its back: dark from the nape to the rump, torn at the edge, with a bright rim
    edge = lambda y: 3.52 - .60 * y                         # noqa: E731
    body.mark([window((0, 0, 0), (-1, 0, 0), [(2.3, edge(2.3)), (-1.7, edge(-1.7)), (-1.7, 7), (2.3, 7)])], STORM, **F.ROUND)
    for wide, col in ((.10, WHITE), (0, STORM)):
        for y, long in ((-.66, .52), (.02, .74), (.70, .56)):
            body.mark([window((0, 0, 0), (-1, 0, 0), [(y - .27 - wide, edge(y - .27)), (y + .27 + wide, edge(y + .27)), (y + .16, edge(y) - long - wide * 1.8)])], col, **F.ROUND)
    b.put("Body", body)

    # ---- hind legs: the spring
    for s, tag, dy in ((1, "HL", 0), (-1, "HR", .16)):
        up, low, claws = F.limb((.86 * s, 1.00, 2.10), (1.36 * s, -.42 + dy, 1.70), (1.34 * s, 1.18 + dy, .90), (1.36 * s, .10 + dy), ((.80, 1.20), .68, .42), (100, 150), (.12, .46), w=1.14, l=2.15, h=.54, toes=3, claw=1.1)
        up.paint(fur)
        low.paint(fur)
        mid, look = np.array((.95 * s, .42, 2.02)), (-s, 0, 0)
        for i in range(3):                                  # gusts of wind over the thigh
            up.mark(stroke(mid + (0, .10 * i, .34 - .34 * i), look, [((-.62 + .10 * i) * s, .04), (-.12 * s, .16), (.34 * s, .06), ((.58 - .10 * i) * s, -.16)], (.03, .20, .18, .02)), (WHITE, STORM, WHITE)[i], False)
        low.mark(F.below(.62), WHITE, **F.ROUND)
        low.mark(F.below(.52), STORM, **F.ROUND)
        b.leg(tag, (.86 * s, 1.00, 2.10), (1.36 * s, -.42 + dy, 1.70), up, low)
        b.solid("Shin" + tag, claws, BONE)
        o = np.array((1.34 * s, 1.26 + dy, .96))            # a blade of horn at the heel
        b.solid("Shin" + tag, [thorn(o + (0, .08, 0), o + (0, .76, .50), (0, -.4, 1), .28)], STORM)
    arm(b, "FL", 1, (1.44, -.62, 2.72), (1.34, -1.62, 2.72))
    arm(b, "FR", -1, (1.46, -.42, 2.62), (1.22, -1.36, 2.18))

    # ---- head: a hare's wedge with the brow of a beast and teeth like chisels
    f = _face.Face(b, (0, -1.62, 4.62), 1.36, LIGHT, 8, "Body", (0, -.30, -.20), 22)
    h = f.h
    skull = hull([(.34, .48, .50), (.40, -.34, .56), (.60, .02, .18), (.58, -.46, .02), (.44, .42, -.30), (.42, -.52, -.24)], True)
    muzzle = hull([(.26, -.40, .44), (.14, -1.16, .22), (.24, -1.26, .06), (.30, -1.14, -.08), (.28, -1.12, -.20), (.12, -1.28, -.12), (.44, -.5, -.18)], True)
    ridge = hull([(.12, -.34, .64), (.08, -1.10, .30), (.20, -1.0, .16), (.24, -.36, .42)], True)
    brow = hull([(.10, -.64, .44), (.14, -.90, .36), (.58, -.58, .58), (.80, -.06, .78), (.64, -.40, .42), (.12, -.82, .26), (.36, -.12, .62)])
    cheek = hull([(.40, -.74, -.02), (.72, -.30, .10), (.80, .10, -.12), (.62, -.40, -.32), (.38, -.4, -.12)])
    head = f.skull([skull, muzzle, ridge, *both(brow, cheek)], 210, fur, MOUTH)
    head.mark([window(f.at((0, -1.1, -.02)), (0, 1, 0), [(-.36, .16), (0, .26), (.36, .16), (.36, -.4), (-.36, -.4)], deep=.42)], WHITE, False)
    head.mark([window(f.at((0, -.3, .6)), (0, 0, -1), [(-.13, -1.10), (.13, -1.10), (.20, -.30), (.48, .75), (-.48, .75), (-.20, -.30)], (0, 1, 0), 1.0)], STORM, False, least=.2)
    f.eyes(head, (.42, -.66, .20), (-.52, .84, -.16), [(-.40, -.12), (-.24, .14), (.34, .30), (.46, .06), (.06, -.24)], [(-.27, -.08), (-.16, .06), (.26, .19), (.30, .04), (.02, -.12)], DEEP, STORM)
    b.put("Head", head)
    b.solid("Head", h(hull([(x * .11, -1.24, .20) for x in (-1, 1)] + [(x * .07, -1.36, .16) for x in (-1, 1)] + [(0, -1.32, .02), (0, -1.16, .24)])), ROSE)
    b.solid("HeadFace", h(*both(hull([(.015, -1.22, -.10), (.16, -1.18, -.10), (.02, -1.32, -.12), (.14, -1.28, -.12), (.03, -1.30, -.56), (.13, -1.27, -.50), (.03, -1.22, -.50), (.12, -1.20, -.46)])), *_face.row((.38, -.66, -.16), (.30, -.98, -.16), 3, .055, .17)), BONE)
    f.jaw([hull([(.40, -.18, -.18), (.36, -.28, -.46), (.19, -1.06, -.20), (.17, -1.12, -.34), (.13, -.98, -.50), (.42, -.5, -.24)], True)], 90, fur, MOUTH)
    b.solid("JawFace", f.j(*both(hull([(.015, -1.02, -.24), (.13, -1.0, -.24), (.02, -1.10, -.24), (.11, -1.08, -.24), (.02, -1.10, .08), (.09, -1.08, .04)])), *_face.row((.30, -.60, -.24), (.24, -.88, -.24), 2, .05, -.15)), BONE)

    # ---- ears like blades, antlers like lightning
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else flip
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(f.at((.26 * s, .22, .50))))
        line = F.curve([(.34, .16, .36), (.74, .80, .48), (1.26, 1.55, .48), (1.88, 2.50, .42)], 5)      # back and out, below the antlers
        way = np.array((-.15, -.45, 1.0))
        outer = loft(line, [(.20, .09), (.34, .09), (.42, .09), (.40, .08), (.27, .06), 0], 4, way, 0)
        inner = loft(line[1:] + way * .055, [(.17, .05), (.27, .05), (.25, .05), (.13, .04), 0], 4, way, 0)
        o = f.at((.26 * s, .22, .46))
        b.solid("Ear" + tag, h(m(outer)), lambda c, n: ramp([(0, SEA), (.5, MINT), (.70, MINT), (.74, STORM), (1, STORM)], np.linalg.norm(c - o, axis=1) / 3.9))
        b.solid("Ear" + tag, h(m(inner)), ROSE)
        beam = [(.24, -.08, .48), (.70, .02, .94), (1.30, .22, 1.24), (1.76, .16, 1.72), (1.72, -.14, 2.30)]
        tines = [[(.44, -.04, .70), (.50, -.54, .86), (.46, -.78, 1.30)], [(1.00, .10, 1.10), (1.10, -.40, 1.30), (1.02, -.64, 1.86)], [(1.62, .18, 1.52), (2.10, .20, 1.62), (2.38, .06, 2.04)]]
        root = np.array(beam[0])
        beam, tines = root + (np.array(beam) - root) * .86, [root + (np.array(t) - root) * .86 for t in tines]
        o2 = f.at((.24 * s, -.08, .52))
        tone = lambda c, n: ramp([(0, DEEP), (.45, STORM), (.8, SEA), (1, (255, 200, 220))], np.linalg.norm(c - o2, axis=1) / 3.2) * (1 + .10 * n[:, 2:])      # noqa: E731
        b.solid("Head", h(m(horn(beam, .19, 5, 6, up=(0, 1, 0), full=.55)), *[m(horn(t, .13, 4, 3, up=(1, 0, 0), full=.45)) for t in tines]), tone)
        b.solid("Head", h(m(band((.30, -.08, .54), (.4, .08, .4), .21, .12, .07, 6))), MINT)       # the burr of the antler
        for t, r in ((beam[-2:], .070), *[(t[-2:], .055) for t in tines]):     # the points burn
            p, q = (np.array(x) for x in t)
            b.solid("HeadGlow", h(m(horn([p * .45 + q * .55, q + (q - p) * .16], r, 4, 1, up=(0, 1, 0), full=0))), LIGHT)
        b.spot("Antler" + tag, f.at((1.51 * s, -.13, 2.05)), "Head")

    # ---- its scarf: tied tight, both ends stream out behind it
    b.part("Scarf", "Body", "part", "stream", (.30, -.75, 4.25))
    b.put("Body", G.strap(body, (0, -1.22, 4.18), (0, -.42, .90), .42, SCARF, None, .13, round_=True), studs=False)
    knot, _ = G.spot(body, (0, -1.22, 4.18), (0, -.42, .90), 42)
    b.solid("Scarf", [hull([knot + p for p in ((-.16, -.20, -.10), (.20, -.16, -.16), (-.12, .22, .02), (.20, .22, -.08), (0, -.10, .22), (.10, .12, .20), (.14, .0, -.24))])], SCARF[1][1])
    b.put("Scarf", G.ribbon([knot, knot + (.42, .95, .20), knot + (.30, 2.00, -.22), knot + (.75, 3.10, .25)], .34, SCARF, (.5, 0, 1), 50, steps=6),
          G.ribbon([knot, knot + (.20, .80, -.12), knot + (.62, 1.60, -.42), knot + (.42, 2.35, -.30)], .26, SCARF, (.8, 0, .6), 50, steps=5), studs=False)

    # ---- ruff and tail
    ruff = H.fur(body, [[(.46, -1.20, 2.72), (0, -1.40, 2.66), (-.46, -1.20, 2.72)], [(.84, -1.00, 3.24), (0, -1.55, 3.06), (-.84, -1.00, 3.24)], [(.94, -.90, 3.76), (.3, -1.6, 3.50), (-.3, -1.6, 3.50), (-.94, -.90, 3.76)]],
                 lambda p, n: (-.55 * p[0], -.05, -1), .86, 7, RUFF, "tuft", 3, thick=.30, full=1.62, lift=1.0, sway=.10)
    b.put("Body", ruff, studs=False)
    b.part("Tail", "Body", "part", "wag", (0, 1.70, 1.95))
    tail, _, _ = H.tail([(0, 1.45, 1.95), (0, 2.05, 2.10), (0, 2.45, 2.62), (0, 2.40, 3.35)], .52, [(0, SEA), (.4, (200, 246, 232)), (1, WHITE)], "brush", rows=(.40,), count=4, under=[(0, (150, 220, 210)), (1, WHITE)])
    b.put("Tail", tail, studs=False)

    b.spot("FootL", (1.36, .1, .1), "ShinHL")
    b.spot("FootR", (-1.36, .3, .1), "ShinHR")
    b.spot("Ground", (0, .3, 0), "Body")
    return b
