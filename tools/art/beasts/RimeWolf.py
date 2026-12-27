"""RimeWolf (Epic): the wolf that no hunter brought home. Black winter fur that freezes to white rime at every tip, a scar over its left eye,
two old arrows in its flank, breath of blue frost. It stalks: head below its shoulders, the hackles up.
MOVE: 0 to .4 s it sinks on its forelegs, the mane lies down; .4 to 1.6 s it throws its head up (Head 45 degrees back, Jaw 28 open) and howls, the hackles
(Mane) stand up and tremble; 1.6 to 2.1 s it drops back into its crouch, snaps its jaw once and stares.
EFFECT: from .5 s eight needles of ice (white, blue at the foot, cut tips, three sizes) shoot out of the ground in a ring round its paws, one after another
.08 s apart, with square chips of rime; a slow cloud of small cyan (110, 236, 255) blocks from Mouth; at 2 s the needles crack and sink."""
import numpy as np

import beast_facets as F
from beast_facets import blob, both, flip, horn, hull, loft, mix, window
from beasts import _gear as G, _hair as H, _head

COAT, TOP, DEEP = (46, 56, 86), (92, 108, 148), (20, 22, 42)
RIME, ICE = (238, 248, 255), (132, 204, 248)
LIGHT = (110, 236, 255)
RED = (214, 44, 52)
MANE = [(0, (24, 28, 52)), (.30, (58, 74, 116)), (.56, (118, 170, 222)), (.78, (206, 234, 252)), (1, (255, 255, 255))]
OUTER = [(0, (22, 26, 48)), (.45, (50, 64, 104)), (.78, (110, 164, 218)), (1, (236, 248, 255))]


def fur(c, n):
    return mix(mix(COAT, TOP, np.clip(n[:, 2], 0, 1) * .9), DEEP, np.clip(-n[:, 2] + .05, 0, 1) * .85)


def claws_(c, n):
    return mix(ICE, RIME, .5 + .5 * n[:, 2])


def leg(b, tag, hip, knee, hock, foot, r):
    up, low, claws = F.limb(hip, knee, hock, foot, r, (140, 220), w=1.12, l=1.42, h=.52, toes=4, claw=1.45)
    s, k = 1 if hip[0] > 0 else -1, np.array(knee, float)
    up.paint(fur)
    low.paint(fur)
    low.mark(F.below(.30), RIME, **F.ROUND)                 # it has walked through deep snow
    b.leg(tag, hip, knee, up, low)
    b.solid("Shin" + tag, claws, claws_)
    back = k + (0, .30 if tag[0] == "F" else -.30, .22)      # a tuft of frozen hair at the elbow and down the thigh
    b.put("Leg" + tag, H.fur(up, [[back + (-.26, 0, -.05), back + (.26, 0, -.05)], [back + (-.22, .05, .34), back + (.22, .05, .34)]], (.05 * s, .6, -1), .74, 3, MANE, "lock", lift=1.3, curl=.14, thick=.46), studs=False)


def build():
    b = F.Beast("RimeWolf", "Epic", 7.8, 6.5)
    b.part("Body", None, "part", "breathe", (0, .2, 2.9))
    body = F.skin([loft([(0, -2.15, 2.86), (0, -1.60, 2.94), (0, -.75, 2.92), (0, .30, 2.86), (0, 1.10, 2.90), (0, 1.80, 2.94), (0, 2.35, 2.84)],
                        [(.70, .70, .80), (1.04, .96, 1.16), (1.04, .84, 1.12), (.80, .60, .70), (.66, .52, .50), (.82, .66, .62), (.54, .50, .48)], 8, square=.86),
                   *both(blob((.58, -1.25, 3.62), (.46, .80, .54), (8, 0, 0)), blob((.62, 1.70, 3.02), (.48, .84, .64))),
                   loft([(0, -1.4, 3.1), (0, -2.2, 3.05), (0, -2.9, 2.95)], [.90, .84, .70], 8)], 330, sym=True).paint(fur)
    b.put("Body", body)
    front, hind = ((.52, .72), .41, .32), ((.54, .82), .42, .27)
    leg(b, "FL", (.90, -1.40, 2.74), (1.14, -1.38, 1.62), (1.10, -2.24, .80), (1.10, -2.74), front)
    leg(b, "FR", (-.90, -1.40, 2.74), (-1.14, -.70, 1.60), (-1.08, -.86, .80), (-1.10, -1.12), front)
    leg(b, "HL", (.76, 1.64, 2.76), (1.02, 1.02, 1.66), (.96, 2.24, 1.04), (1.00, 2.02), hind)
    leg(b, "HR", (-.76, 1.64, 2.76), (-1.02, .74, 1.66), (-.96, 1.70, 1.0), (-1.00, 1.42), hind)

    # ---- head: broad skull, long snarling muzzle, lips drawn back
    f = _head.Face(b, (0, -3.10, 3.20), 1.46, LIGHT, 5, gape=25)
    brow = hull([(.06, -.62, .46), (.12, -.94, .42), (.60, -.60, .62), (.78, -.10, .74), (.66, -.42, .42), (.10, -.84, .26), (.36, -.10, .66)])
    cheek = hull([(.42, -.80, .0), (.76, -.36, .12), (.84, .04, -.12), (.66, -.42, -.36), (.36, -.5, -.14)])
    lip = hull([(.18, -1.40, .10), (.31, -1.26, .12), (.46, -.68, .05), (.42, -.64, -.16), (.33, -1.30, -.14), (.23, -1.48, -.10), (.2, -1.0, .1)])
    head = f.skull([hull([(.38, .46, .54), (.44, -.40, .60), (.62, .0, .22), (.60, -.48, .04), (.44, .4, -.30), (.44, -.55, -.20)], True),
                    hull([(.26, -.44, .48), (.13, -1.46, .24), (.20, -1.64, .12), (.25, -1.54, -.12), (.42, -.5, -.16)], True), *both(brow, cheek, lip)], 360, fur, (116, 30, 66), .042)
    # rime on its nose, brows and cheeks
    head.mark([window(f.at((0, -1.0, .5)), (0, .62, -.78), [(-.10, .70), (.10, .70), (.17, .10), (.13, -.52), (-.13, -.52), (-.17, .10)], deep=.8)], RIME, False)
    head.mark(F.stroke(f.at((.5, -.5, .62)), (-.2, .6, -.78), [(-.42, -.14), (-.05, .06), (.40, .26)], (.05, .20, .04), deep=.8), RIME)
    for z, w in ((-.04, .13), (-.22, .10)):
        head.mark(F.stroke(f.at((.66, -.35, .0)), (-.93, .36, 0), [(-.34, z + .02), (.02, z), (.44, z - .14)], (.02, w, .03), deep=.7), ICE)
    f.eyes(head, (.40, -.74, .25), (-.46, .87, -.18), [(-.33, -.11), (-.20, .13), (.32, .28), (.39, .02), (.05, -.21)], [(-.24, -.07), (-.14, .05), (.25, .18), (.28, .04), (.02, -.12)], DEEP, DEEP)
    # the scar: three claws once met its left brow
    for i, (x, long) in enumerate(((-.16, .40), (.02, .62), (.19, .44))):
        head.mark(F.stroke(f.at((.44, -.70, .36)), (-.40, .86, -.30), [(x + .10, long), (x, .02), (x - .08, -long)], (.03, .085, .02), deep=.8), (255, 150, 164), False)
    b.put("Head", head)
    b.solid("Head", f.h(hull([(.13, -1.56, .28), (.18, -1.66, .18), (.13, -1.75, .08), (.07, -1.70, -.02), (.09, -1.44, .28)], True)), DEEP)
    f.jaw([hull([(.40, -.20, -.18), (.38, -.30, -.46), (.22, -1.34, -.20), (.20, -1.42, -.34), (.14, -1.24, -.50), (.44, -.55, -.22)], True)], 180, fur, (116, 30, 66))
    b.solid("HeadFace", f.h(*both(horn([(.20, -1.47, -.08), (.22, -1.55, -.34), (.20, -1.48, -.60)], .092, 5, 4, up=(0, 1, 0), full=.5)), *_head.row((.30, -1.20, -.12), (.42, -.68, -.14), 4, .066, .22),
                              *_head.row((.05, -1.60, -.08), (.13, -1.57, -.08), 2, .048, .16)), (248, 252, 255))
    b.solid("JawFace", f.j(*both(horn([(.15, -1.32, -.24), (.155, -1.37, -.02), (.145, -1.31, .19)], .078, 5, 4, up=(0, 1, 0), full=.5)), *_head.row((.22, -1.12, -.22), (.36, -.66, -.22), 4, .054, -.18)), (248, 252, 255))
    b.solid("JawFace", f.j(loft([(0, -.35, -.18), (0, -.80, -.13), (0, -1.12, -.14), (0, -1.26, -.2)], [(.20, .05), (.19, .07), (.14, .06), (.06, .03)], 6)), (232, 92, 140))
    b.part("JawGlow", "Jaw", "glow", glow=LIGHT)            # the frost it breathes
    b.solid("JawGlow", f.j(loft([(0, -.18, .02), (0, -.42, .05), (0, -.62, .02)], [(.22, .12), (.19, .10), (.05, .03)], 6)), LIGHT)
    for s, tag in ((1, "L"), (-1, "R")):                    # ears laid flat back, the left one torn
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(f.at((.46 * s, .16, .56))))
        m = (lambda q: q) if s > 0 else flip
        tip = [(.76, .78, 1.12), (.62, .92, 1.00)] if s > 0 else [(.82, 1.02, 1.30)]
        b.put("Ear" + tag, F.bare(f.h(m(hull([(.24, .02, .50), (.66, -.02, .34), (.36, .44, .46), (.64, .40, .32), (.58, .34, .92), (.72, .20, .86), *tip])))).paint(fur))
        b.solid("Ear" + tag, f.h(m(hull([(.38, -.03, .52), (.64, -.06, .40), (.68, .14, .80), (.72, .60, 1.04), (.52, .12, .6)]))), ICE)

    # ---- the mane: black at the root, frozen white at the tips, the hackles up
    b.part("Mane", "Head", "part", "ruffle", tuple(f.at((0, .3, .1))))
    m = lambda y, z: tuple(f.P + (0, y, z))                                                                     # noqa: E731
    core = H.volume([m(-.22, .0), m(.05, .0), m(.70, .10), m(1.40, .22), m(2.05, .24), m(2.6, .16)], [(.82, .82, .86), (1.10, 1.10, 1.20), (1.32, 1.28, 1.46), (1.34, 1.20, 1.42), (1.08, .92, 1.0), (.55, .5, .5)], (34, 40, 70))
    hair, _ = H.mane(core, [(m(.02, .0), 13, 2.2, MANE), (m(.65, .08), 11, 2.5, MANE), (m(1.35, .18), 9, 2.2, OUTER)], MANE, "lock", fall=.18, part=.2, seed=11, curl=.15, lift=1.2, strands=3)
    line = [m(-.12, .92), tuple(f.P + (.48, -.12, .90)), tuple(f.P + (.88, -.16, .50)), tuple(f.P + (1.02, -.18, .0)), tuple(f.P + (.90, -.16, -.50)), tuple(f.P + (.54, -.12, -.90)), tuple(f.P + (.16, -.06, -1.05))]
    frame, _ = H.face(core + head, line, 6, 1.50, MANE, seed=8, strands=0, curl=.10)
    b.put("Mane", hair, frame, studs=False)
    # hackles down the spine
    b.put("Body", H.fur(body, [[(0, y, 3.8), (.36, y, 3.7)] for y in (1.95, 1.15, .35)], (.10, 1, .35), 1.15, 2, MANE, "lock", 4, True, thick=.5, lift=1.6, curl=.18, strands=0), studs=False)

    # ---- two arrows that nobody came back for
    at, out = G.spot(body, (0, .75, 2.9), (0, 1, 0), 62)
    b.put("Body", G.arrow(at, -out - np.array((.1, .85, .45)), 1.7, feathers=RED), studs=False)
    at, out = G.spot(body, (0, 1.45, 2.95), (0, 1, 0), -52)
    b.put("Body", G.arrow(at, -out - np.array((-.1, .55, .75)), 1.5, feathers=RED), studs=False)

    # ---- splinters of ice that hang in the air over its shoulders
    b.part("Needles", "Body", "part", "float", (0, -.4, 4.9))
    b.part("NeedlesGlow", "Needles", "glow", glow=LIGHT)
    for i, (x, y, z, q) in enumerate(((1.75, -.75, 4.45, .95), (-1.75, -.55, 4.70, .85), (1.45, .55, 4.95, .70), (-1.40, .85, 4.60, .62), (.10, .35, 5.45, .78))):
        d = np.array((x * .10, .35, 1.0)) * q
        b.put("Needles", G.fin(np.array((x, y, z)) - d * .5, d, (0, 1, 0), q, .15 * q + .04, [(0, (60, 130, 220)), (.5, ICE), (1, RIME)], thick=.7), studs=False)
        b.solid("NeedlesGlow", [F.gem(np.array((x, y, z)) + d * .46, (0, 1, .1), 4, .20, .06, .10)], LIGHT)

    b.part("Tail", "Body", "part", "swish", (0, 2.28, 2.98))
    hair, _, end = H.tail([(0, 2.12, 2.95), (.08, 2.90, 2.72), (.36, 3.75, 2.18), (.62, 4.60, 1.95), (.70, 5.35, 2.35)], .66, [(0, COAT), (.40, (58, 74, 116)), (.66, (118, 170, 222)), (.84, RIME), (1, (255, 255, 255))], "brush", seed=3, flick=.22)
    b.put("Tail", hair, studs=False)
    b.spot("Mouth", f.at((0, -1.5, -.35)), "Jaw")
    b.spot("Back", (0, .2, 4.0), "Body")
    b.spot("Ground", (0, 0, .05), "Body")
    b.spot("TailTip", end, "Tail")
    return b
