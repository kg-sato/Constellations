"""CoilSnail (Rare): a siege snail. It carries a tower of copper coil with a live core and rams with a helmet of four horns.
MOVE: 0 to 0.5 s the head draws back under the collar, 0.5 to 1.6 s the coil (Shell) turns once round, faster and faster, 1.6 to 2.0 s the head shoots out again.
EFFECT: cyan sparks climb the coil from Shell1 over Shell2 to ShellTop, there a short burst of blocky cyan bolts; a small cyan flash at HornL and HornR when the head comes out."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, flip, horn, hull, loft, mix, ramp, window
from beasts._bolt import G, wear
from beasts._head import Face, row

PEACH, CLAY = (255, 196, 120), (206, 116, 66)
COPPER, SHINE, RUST = (214, 112, 52), (255, 176, 104), (104, 46, 34)
IRON, STEEL, DARK = (74, 62, 78), (134, 116, 128), (40, 30, 44)
LIGHT = (60, 230, 255)
HORN = [(0, IRON), (.18, (150, 78, 44)), (.55, COPPER), (.80, SHINE), (1, (255, 236, 200))]
PLATE, TRIM = [(0, DARK), (.5, IRON), (1, STEEL)], [(0, RUST), (.5, COPPER), (1, SHINE)]


def hide(c, n):
    return mix(PEACH, CLAY, np.clip(.30 - .8 * n[:, 2], 0, 1))


def iron(c, n):
    return mix(mix(IRON, STEEL, np.clip(n[:, 2] * .9 + .1, 0, 1)), DARK, np.clip(-n[:, 2], 0, 1))


def build():
    b = F.Beast("CoilSnail", "Rare", 7.0, 6.0)

    # ---- the foot and the neck
    b.part("Body", None, "part", "squish", (0, .4, .9))
    b.put("Body", F.skin([
        loft([(0, 2.5, .50), (0, 1.8, .72), (0, .8, .92), (0, -.3, .95), (0, -1.2, .90), (0, -1.9, .60)], [(.82, .46, .48), (1.12, .64, .70), (1.34, .8, .9), (1.32, .8, .93), (1.10, .8, .88), (.72, .42, .58)], 8, square=.9),
        loft([(0, -.5, 1.1), (0, -1.35, 1.65), (0, -1.95, 2.45), (0, -2.35, 3.15)], [(1.05, .8, .8), (.98, .78, .84), (.82, .66, .72), (.68, .6, .6)], 8)], 230, .06, 2, True).paint(hide))
    b.solid("Body", F.scutes([(0, -1.55, .55), (0, -1.80, 1.15), (0, -2.15, 1.80), (0, -2.50, 2.45), (0, -2.78, 3.0)], [.72, .74, .66, .56, .5], [.44, .46, .42, .36, .3], lambda i: (0, -1, -.35), .12), lambda c, n: mix((255, 226, 170), PEACH, .5 - .5 * n[:, 2]))
    # a skirt of iron shields, each with a spike
    for i, y in enumerate((-1.25, -.40, .45, 1.30, 2.10)):
        x, q = (1.12, 1.34, 1.36, 1.16, .88)[i], (.94, 1.06, 1.06, .96, .80)[i]
        plate = hull([(x - .22, y - .50 * q, 1.18 * q), (x - .22, y + .46 * q, 1.18 * q), (x + .16, y - .44 * q, .86 * q), (x + .16, y + .52 * q, .86 * q), (x + .34, y - .34 * q, .16), (x + .34, y + .52 * q, .16),
                      (x + .20, y + .10, .02), (x - .05, y - .46 * q, .14), (x - .05, y + .52 * q, .14)])
        b.solid("Body", both(plate), iron)
        shield = G.place(G.plaque([(-.36, .34), (.36, .34), (.42, -.06), (0, -.44), (-.42, -.06)], TRIM, PLATE, .07, .10, .08, .04), (x + .27, y + .04, .54 * q), (1, 0, .26), size=q)
        nail = G.place(G.rivet(.10, TRIM), (x + .40, y + .04, .56 * q), (1, 0, .26))
        wear(b, "Body", *(p for s in (shield, nail) for p in (s, G.mirror(s))))
    b.part("Tail", "Body", "part", "wag", (0, 2.2, .55))
    tail = F.skin([loft([(0, 2.1, .52), (0, 2.9, .42), (0, 3.6, .38), (0, 4.1, .55)], [(.74, .40), (.52, .34), (.30, .26), (.10, .10)], 7)], 80, .05).paint(hide)
    b.put("Tail", tail)
    wear(b, "Tail", G.crest(tail, [(0, 2.55, .95), (0, 3.2, .75), (0, 3.85, .65)], 5, .70, PLATE, "plate", edge=TRIM))

    # ---- the collar the coil stands in
    axis = np.array((0, .75, 0))
    for i in range(9):
        a = 2 * math.pi * (i + .5) / 9
        d, s = np.array((math.sin(a), math.cos(a), 0)), np.array((math.cos(a), -math.sin(a), 0))
        o = axis + d * 1.42 + (0, 0, 1.45)
        b.solid("Body", [hull([o + s * x * w + d * e + (0, 0, z) for x in (-1, 1) for w, e, z in ((.44, -.34, -.38), (.56, .22, -.34), (.50, .34, .10), (.34, .22, .46), (.34, -.12, .46))])], iron)

    # ---- the coil: a wound tube that climbs round a core of light
    b.part("Shell", "Body", "part", "swivel", tuple(axis + (0, 0, 1.4)))
    b.part("ShellGlow", "Shell", "glow", glow=LIGHT)
    turns, count = 3.7, 26
    size = lambda t: 1 - .74 * t                                                                                # noqa: E731
    line = lambda t: axis + (1.06 * size(t) * math.sin(2 * math.pi * turns * t), 1.06 * size(t) * math.cos(2 * math.pi * turns * t), 1.62 + 5.0 * (t - .37 * t * t))      # noqa: E731
    path, r = [], []
    for i in range(count):
        for e, k in ((.0, .84), (.22, 1.0), (.80, 1.0)):    # ribs like windings of thick wire
            t = (i + e) / count
            path.append(line(t))
            r.append((.62 * size(t) * k, .58 * size(t) * k))
    ribs = F.bare([loft(path, r, 6, (0, 0, 1), 0)])
    b.put("Shell", ribs.paint(lambda c, n: mix(mix(COPPER, SHINE, np.clip(n[:, 2] + .25, 0, 1)), RUST, np.clip(-n[:, 2] * .9, 0, 1))), studs=False)
    b.solid("ShellGlow", [loft([axis + (0, 0, z) for z in (1.4, 2.2, 3.1, 3.9, 4.6)], [1.30, 1.10, .84, .60, .34], 8, (0, 1, 0))], LIGHT)
    for i, t in enumerate(np.linspace(.03, .66, 9)):        # iron thorns on the outside of the windings
        p, d = line(t), line(t) - axis
        d[2] = 0
        d /= np.linalg.norm(d)
        q = size(t)
        o = p + d * .50 * q
        wear(b, "Shell", G.fin(o - d * .12, d + (0, 0, .30), (0, 0, -1), 1.0 * q, .26 * q, PLATE, "crescent", .5, edge=TRIM))
    top = line(1.0) * (0, 0, 1) + axis + (0, 0, .15)        # the electrode: a ball of light between four claws
    b.solid("ShellGlow", [blob(top + (0, 0, .62), (.36, .36, .36))], LIGHT)
    b.solid("Shell", [loft([top - (0, 0, .35), top + (0, 0, .1), top + (0, 0, .24)], [.36, .46, .30], 8, (0, 1, 0))], iron)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        d = np.array((math.sin(a), math.cos(a), 0))
        b.solid("Shell", [horn([top + d * .30 + (0, 0, .10), top + d * .68 + (0, 0, .55), top + d * .50 + (0, 0, 1.0), top + d * .16 + (0, 0, 1.28)], .13, 4, 4, up=np.cross(d, (0, 0, 1)), full=.5)], SHINE)

    # its banner: a white star on the blue of the storm
    wear(b, "Body", G.place(G.banner(4.7, 1.5, 1.9, cloth_=(38, 62, 150), trim=TRIM, wood=G.IRON, metal=TRIM, sign=(200, 246, 255)), (0, 2.72, .75), (0, -1, 0), (0, .16, 1)))

    # ---- the head: a ram in a helmet
    f = Face(b, (0, -2.55, 3.35), 1.42, LIGHT, tilt=8, gape=24)
    skull = hull([(.38, .46, .36), (.44, -.40, .40), (.58, .0, .10), (.56, -.50, .02), (.42, .42, -.34), (.40, -.55, -.24)], True)
    snout = hull([(.36, -.42, .30), (.28, -.98, .20), (.34, -1.12, .02), (.38, -1.02, -.20), (.30, -1.14, -.14), (.46, -.5, -.22)], True)
    head = f.skull([skull, snout], 200, hide, (150, 44, 56))
    f.eyes(head, (.40, -.72, .12), (-.44, .88, -.10), [(-.36, -.16), (-.24, .20), (.34, .26), (.42, .0), (.05, -.26)], [(-.23, -.08), (-.15, .05), (.24, .15), (.25, .02), (.02, -.12)], DARK, CLAY)
    b.put("Head", head)
    helm = hull([(.12, -1.02, .34), (.30, -.92, .32), (.62, -.60, .52), (.84, -.16, .70), (.62, .52, .36), (.16, .66, .44), (.14, -.86, .50), (.40, -.30, .74), (.34, .30, .68)], True)
    ram = hull([(.12, -1.22, .22), (.20, -1.10, .10), (.15, -1.02, .42), (.09, -.1, .84), (.08, .5, .72), (.16, -.3, .5)], True)
    cheek = hull([(.50, -.40, .26), (.66, -.44, -.02), (.80, -.12, .20), (.76, .12, -.20), (.56, -.36, -.42), (.46, .2, .0)])
    b.solid("Head", f.h(helm, *both(cheek)), iron)
    b.solid("Head", f.h(ram), lambda c, n: mix(COPPER, SHINE, .4 + .6 * n[:, 2]))
    low = G.horn([f.at(p) for p in ((.62, -.18, -.12), (.98, -.42, -.30), (1.06, -.92, -.26), (.90, -1.34, .06))], .25, HORN, 3, socket=IRON)
    wear(b, "Head", low, G.mirror(low))
    for s, tag in ((1, "L"), (-1, "R")):                    # the feelers have become the great pair of horns, with a spark on each point
        path = [(.42, .02, .50), (.86, .02, .98), (1.04, -.40, 1.46), (.92, -.96, 1.66)]
        way = [f.at(p) for p in path]
        e = [G.horn(way, .33, HORN, 5, socket=IRON), G.cuffs(way, .33, (.30, .42), .06, TRIM)]
        o, tip = f.at(path[0]) * (s, 1, 1), f.at((.93, -.90, 1.64)) * (s, 1, 1)
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(o))
        b.part("Ear%sGlow" % tag, "Ear" + tag, "glow", glow=LIGHT)
        wear(b, "Ear" + tag, *(q if s > 0 else G.mirror(q) for q in e))
        b.put("Ear%sGlow" % tag, G.place(G.stone(.24, LIGHT, 6, .9), tip, (0, -1, .2)), G.place(G.stone(.24, LIGHT, 6, .9), tip, (0, 1, -.2)), studs=False)
        b.spot("Horn" + tag, tip, "Ear" + tag)
    b.solid("HeadFace", f.h(*row((.10, -1.06, -.14), (.33, -.72, -.20), 4, .075, .17)), (255, 246, 226))
    f.jaw([hull([(.40, -.22, -.2), (.38, -.30, -.52), (.26, -1.02, -.22), (.24, -1.06, -.40), (.18, -.90, -.60), (.42, -.55, -.26)], True)], 110, hide, (150, 44, 56))
    b.solid("Jaw", f.j(hull([(.28, -.94, -.30), (.24, -1.16, -.36), (.18, -1.08, -.62), (.36, -.5, -.40), (.28, -.5, -.66)], True)), iron)
    b.solid("JawFace", f.j(*row((.22, -.96, -.26), (.32, -.62, -.24), 3, .075, -.18)), (255, 246, 226))

    b.spot("Mouth", f.at((0, -1.1, -.3)), "Head")
    b.spot("Shell1", line(.08) + (0, 0, .3), "Shell")
    b.spot("Shell2", line(.50) + (0, 0, .2), "Shell")
    b.spot("ShellTop", top + (0, 0, .62), "Shell")
    return b
