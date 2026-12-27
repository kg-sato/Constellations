"""LunarWolf (Divine): the moon's own Fenrir. A silver mane like a storm, a crescent that floats over its brow, violet star signs, a broken chain on its leg.
MOVE: 0 to .5 s it drops its shoulders and head; .5 to 1.7 s it throws its head up (Head 40 degrees, Neck of the mane with it), opens its jaw 25 and howls, trembling;
the crescent (Crescent) rises by half its size and turns upright; 1.7 to 2.3 s it lowers its head again and bares its teeth.
EFFECT: from .5 s a full moon rises behind it, from Back up to twice its height, pale gold, square-cut rings run out from Mouth with the howl (three, .3 s apart),
at 1.7 s the moon breaks into square flakes that sink."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, flip, horn, hull, loft, mix, ramp, window
from beasts import _gear as G, _hair as H, _head, _moon

FUR, PALE, SHADE = (206, 212, 240), (246, 248, 255), (128, 128, 196)
INDIGO, NIGHT, VIOLET = (72, 58, 156), (34, 26, 84), (150, 84, 255)
LIGHT = (255, 226, 112)
IRON, EDGE = (62, 60, 104), (138, 138, 190)
STEEL = [(0, (40, 34, 92)), (.5, (92, 84, 170)), (1, (176, 176, 230))]
MANE = [(0, (98, 90, 176)), (.22, (150, 150, 216)), (.60, (212, 218, 246)), (1, (255, 255, 255))]
OUTER = [(0, INDIGO), (.35, (116, 110, 196)), (.80, (184, 190, 234)), (1, PALE)]


def fur(c, n):
    return mix(mix(FUR, PALE, np.clip(n[:, 2], 0, 1)), SHADE, np.clip(.15 - .85 * n[:, 2], 0, 1))


def iron(c, n):
    return mix(IRON, EDGE, np.clip(.4 + .6 * n[:, 2], 0, 1))


def carve(b, part, skin, at, look, size, dipper):
    """one large star sign burnt into the fur, raised as one piece: a moon that lies horns up, or the dipper"""
    if dipper:
        signs = [window(at, look, np.array(q) * size, deep=1.0) for q in _moon.outline("dipper", .075)]
    else:
        signs = [q for pts, w in _moon.runes(at, look, size, 0) for q in F.stroke(at, look, pts, w, deep=1.0, roll=90)]
    flat = []
    for inside in skin.cut(signs):
        flat += [skin.q[i] for i in inside]
    top = F.raise_(flat, .04, .4)
    b.put(part, F.Skin(top, [np.array(VIOLET, float)] * len(top)), studs=False)


def leg(b, tag, hip, knee, hock, foot, r):
    up, low, claws = F.limb(hip, knee, hock, foot, r, (180, 280), w=1.06, l=1.36, h=.50, toes=4, claw=1.35)
    s, h, k, w = 1 if hip[0] > 0 else -1, np.array(hip), np.array(knee), np.array(hock)
    up.paint(fur)
    low.paint(fur)
    low.mark(F.below(1.02), INDIGO, **F.ROUND)
    low.mark(F.below(.86), NIGHT, **F.ROUND)
    b.leg(tag, hip, knee, up, low)
    front = tag[0] == "F"
    carve(b, "Leg" + tag, up, h * (.24 if front else .54) + k * (.76 if front else .46) + (0, -.02, 0), (-s, 0, 0), 1.02 if front else 1.45, not front)
    b.solid("Shin" + tag, claws, lambda c, n: mix((206, 160, 70), (255, 232, 150), .5 + .5 * n[:, 2]))


def build():
    b = F.Beast("LunarWolf", "Divine", 8.6, 9.0)
    b.part("Body", None, "part", "breathe", (0, .2, 3.2))
    body = F.skin([loft([(0, -2.05, 3.42), (0, -1.55, 3.32), (0, -.70, 3.22), (0, .30, 3.36), (0, 1.10, 3.46), (0, 1.80, 3.44), (0, 2.35, 3.36)],
                        [(.66, .66, .80), (.96, .84, 1.22), (.98, .78, 1.14), (.76, .60, .66), (.66, .54, .48), (.80, .66, .62), (.54, .52, .50)], 8, square=.88),
                   *both(blob((.52, -1.20, 3.92), (.42, .78, .46), (12, 0, 0)), blob((.60, 1.70, 3.50), (.46, .82, .62))),
                   loft([(0, -1.4, 3.7), (0, -2.1, 3.98), (0, -2.7, 4.10)], [.86, .80, .66], 8)], 520, sym=True).paint(fur)
    look = (-1, 0, 0)
    body.mark([window((0, .7, 4.6), look, [(-2.6, .8), (2.6, .8), (2.6, -.72), (-2.6, -.72)])], INDIGO, **F.ROUND)              # the night on its back, with a torn rim
    for i, y in enumerate(np.linspace(-.5, 2.1, 6)):
        body.mark([window((0, y, 3.90), look, [(-.27, .06), (.27, .06), (.10, -.40 - .18 * (i % 2))])], INDIGO, **F.ROUND)
    b.put("Body", body)

    front, hind = ((.48, .66), .38, .29), ((.50, .80), .40, .25)
    leg(b, "FL", (.84, -1.38, 3.12), (1.00, -1.18, 1.92), (1.02, -1.70, .84), (1.05, -2.08), front)
    leg(b, "FR", (-.84, -1.38, 3.12), (-1.00, -.74, 1.90), (-1.02, -.92, .84), (-1.05, -1.14), front)
    leg(b, "HL", (.72, 1.68, 3.20), (.96, 1.18, 1.92), (.92, 2.34, 1.16), (.96, 2.14), hind)
    leg(b, "HR", (-.72, 1.68, 3.20), (-.96, .92, 1.92), (-.92, 1.86, 1.12), (-.96, 1.60), hind)

    # ---- head: long and narrow, the lips drawn back
    f = _head.Face(b, (0, -2.92, 4.12), 1.36, LIGHT, 7, gape=24)
    brow = hull([(.06, -.64, .46), (.10, -.94, .40), (.56, -.60, .60), (.70, -.14, .76), (.62, -.42, .42), (.10, -.84, .26), (.34, -.12, .64)])
    cheek = hull([(.40, -.80, .0), (.72, -.36, .12), (.78, .02, -.12), (.62, -.42, -.34), (.36, -.5, -.14)])
    lip = hull([(.18, -1.44, .06), (.30, -1.30, .10), (.44, -.70, .04), (.40, -.66, -.16), (.31, -1.34, -.14), (.22, -1.52, -.10), (.2, -1.0, .1)])
    head = f.skull([hull([(.36, .46, .54), (.42, -.40, .58), (.60, .0, .22), (.58, -.48, .04), (.42, .4, -.30), (.42, -.55, -.20)], True),
                    hull([(.24, -.44, .44), (.12, -1.54, .20), (.19, -1.70, .08), (.24, -1.58, -.12), (.40, -.5, -.16)], True), *both(brow, cheek, lip)], 620, fur, (110, 34, 84), .04)
    f.eyes(head, (.38, -.74, .24), (-.46, .87, -.18), [(-.32, -.10), (-.20, .13), (.32, .27), (.38, .02), (.05, -.20)], [(-.23, -.07), (-.14, .05), (.24, .17), (.27, .04), (.02, -.11)], NIGHT, SHADE)
    head.mark([window(f.at((0, -.9, .5)), (0, .55, -.83), [(-.07, .62), (.07, .62), (.15, .10), (0, -.52), (-.15, .10)], deep=.8)], INDIGO, False)
    head.mark(F.stroke(f.at((.6, -.5, .0)), (-.9, .42, 0), [(-.40, .02), (.0, -.02), (.36, .12)], (.02, .12, .04), deep=.7), INDIGO)
    b.put("Head", head)
    b.solid("Head", f.h(hull([(.12, -1.62, .24), (.17, -1.72, .14), (.12, -1.80, .04), (.06, -1.76, -.04), (.08, -1.50, .24)], True)), NIGHT)
    f.jaw([hull([(.38, -.20, -.18), (.36, -.30, -.44), (.20, -1.40, -.20), (.18, -1.48, -.33), (.13, -1.28, -.48), (.42, -.55, -.22)], True)], 200, fur, (110, 34, 84))
    b.solid("HeadFace", f.h(*both(horn([(.19, -1.52, -.08), (.21, -1.59, -.32), (.19, -1.53, -.54)], .085, 5, 4, up=(0, 1, 0), full=.5)), *_head.row((.29, -1.24, -.12), (.40, -.70, -.14), 5, .056, .20),
                              *_head.row((.05, -1.66, -.08), (.12, -1.63, -.08), 2, .045, .15)), (255, 252, 240))
    b.solid("JawFace", f.j(*both(horn([(.14, -1.38, -.24), (.145, -1.43, -.03), (.135, -1.37, .16)], .072, 5, 4, up=(0, 1, 0), full=.5)), *_head.row((.21, -1.18, -.22), (.34, -.68, -.22), 4, .05, -.17)), (255, 252, 240))
    b.solid("JawFace", f.j(loft([(0, -.35, -.18), (0, -.80, -.13), (0, -1.18, -.14), (0, -1.32, -.2)], [(.19, .05), (.18, .07), (.13, .06), (.06, .03)], 6)), (232, 88, 146))
    for s, tag in ((1, "L"), (-1, "R")):                    # ears laid half back
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(f.at((.42 * s, .16, .56))))
        m = (lambda q: q) if s > 0 else flip
        b.put("Ear" + tag, F.bare(f.h(m(hull([(.22, .02, .50), (.62, -.02, .36), (.34, .44, .48), (.60, .40, .34), (.56, .34, 1.02), (.74, .72, 1.46), (.66, .14, .92)])))).paint(fur))
        b.solid("Ear" + tag, f.h(m(hull([(.34, -.03, .52), (.60, -.06, .42), (.62, .07, .90), (.72, .60, 1.34), (.48, .10, .6)]))), INDIGO)

    # ---- the mane: one storm of silver from brow to shoulder
    b.part("Mane", "Head", "part", "ruffle", tuple(f.at((0, .3, .1))))
    m = lambda y, z: tuple(f.P + (0, y, z))                                                                     # noqa: E731
    core = H.volume([m(-.20, -.05), m(.05, -.05), m(.70, -.10), m(1.45, -.25), m(2.15, -.45), m(2.7, -.55)], [(.76, .74, .84), (1.02, 1.00, 1.18), (1.20, 1.16, 1.42), (1.22, 1.08, 1.34), (.98, .84, .96), (.5, .46, .5)], (98, 90, 176))
    hair, _ = H.mane(core, [(m(.02, -.05), 11, 2.2, MANE), (m(.65, -.1), 11, 2.4, MANE), (m(1.35, -.2), 11, 2.2, OUTER), (m(2.10, -.42), 9, 2.0, OUTER)], MANE, "lock", fall=.42, seed=6, curl=.10)
    line = [m(-.10, .86), tuple(f.P + (.44, -.10, .84)), tuple(f.P + (.80, -.14, .46)), tuple(f.P + (.94, -.16, .0)), tuple(f.P + (.84, -.14, -.48)), tuple(f.P + (.5, -.10, -.86)), tuple(f.P + (.15, -.05, -1.0))]
    frame, _ = H.face(core + head, line, 7, 1.35, MANE, seed=3)
    b.put("Mane", hair, frame, studs=False)
    # a crest of fur down the spine and long hair under the belly
    b.put("Body", H.fur(body, [[(0, -.15, 4.2), (.5, -.15, 4.1), (.86, -.15, 3.6)]], (.10, 1, -.12), 1.9, 3, OUTER, "lock", 4, True, thick=.5, lift=1.3, curl=.10), studs=False)

    # ---- the crescent over its brow, held by nothing
    b.part("Crescent", "Head", "part", "float", tuple(f.at((0, -.1, 1.55))))
    b.part("CrescentGlow", "Crescent", "glow", glow=LIGHT)
    c = f.at((0, -.10, 1.78))
    b.solid("CrescentGlow", [_moon.crescent(c, (0, -1, .10), .98, .27, .17, 262, 0, 12)], LIGHT)
    b.solid("Crescent", [_moon.crescent(c + (0, .06, -.03), (0, -1, .10), 1.06, .33, .11, 236, 0, 10)], iron)
    b.solid("Head", f.h(hull([(.10, -.52, .62), (.16, -.20, .66), (0, -.62, .60), (0, -.30, .98), (.05, -.05, .72)], True)), iron)      # its setting on the brow
    b.solid("HeadGlow", f.h(hull([(0, -.68, .60), (.07, -.60, .66), (-.07, -.60, .66), (0, -.48, .84), (0, -.58, .52), (0, -.45, .66)])), LIGHT)

    # ---- armour on the forelegs, the cloth of a king on its back
    for tag, k, w in (("FL", (1.00, -1.18, 1.92), (1.02, -1.70, .84)), ("FR", (-1.00, -.74, 1.90), (-1.02, -.92, .84))):
        k, w = np.array(k), np.array(w)
        d = (w - k) / np.linalg.norm(w - k)
        f_ = np.array((0, -1, 0)) + d * d[1]
        b.put("Shin" + tag, G.place(G.greave(.56, G.GOLD, STEEL), k * .62 + w * .38 + f_ * .43, f_, -d), studs=False)
    b.put("Body", G.cloth(body, [(0, .75, 3.45), (0, 1.75, 3.50)], 78, [(0, NIGHT), (.5, INDIGO), (1, (120, 104, 214))], G.GOLD, point=.22, lift=.12, stripe=(214, 220, 250)), studs=False)

    # ---- the broken chain
    k = np.array((1.02, -1.62, 1.02))
    b.solid("ShinFL", [_moon.ring(k, (0, -.38, .92), .46, .10, 8, 1.7), *_moon.chain(k + (.52, -.10, -.18), (.25, -.05, -1), 4, .16, .045)], iron)
    k = np.array((-.93, 2.00, 1.12))
    b.solid("ShinHR", [_moon.ring(k, (0, -.10, 1), .42, .10, 8, 1.7), *_moon.chain(k + (-.48, .06, -.16), (-.2, .15, -1), 3, .16, .045)], iron)

    # ---- tail
    b.part("Tail", "Body", "part", "swish", (0, 2.30, 3.50))
    hair, _, end = H.tail([(0, 2.15, 3.45), (.10, 3.00, 3.72), (.42, 3.85, 3.42), (.80, 4.75, 3.40), (1.05, 5.55, 3.85)], .74, [(0, SHADE), (.30, FUR), (.62, (190, 194, 238)), (.82, (116, 106, 200)), (1, INDIGO)], "brush", flick=.10)
    b.put("Tail", hair, studs=False)
    b.spot("Mouth", f.at((0, -1.5, -.35)), "Jaw")
    b.spot("Moon", c, "Crescent")
    b.spot("Back", (0, 1.0, 4.0), "Body")
    b.spot("TailTip", end, "Tail")
    return b
