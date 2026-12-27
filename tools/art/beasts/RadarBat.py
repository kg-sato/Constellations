"""RadarBat (Epic): a sonar fiend. Two ears like radar dishes, a blade of a nose, hooked claws on its wings.
MOVE: 1.8 s. It folds its wings round itself like a cloak (.0 to .5), both ears turn forward and their rings light up from the inside out (.3 to .6),
then it throws the wings open and screams (.6 to 1.3), the jaw trembles, and the ears twitch back (1.3 to 1.8).
EFFECT: three rings of cyan (60, 230, 255) light, one after the other, from Mouth forward, each larger and thinner; a small ring runs back into EarL and
EarR as the echo; a short gust of lilac streaks under WingL and WingR when they open."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _hair as H  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, curve, flip, horn, hull, loft, mix, ramp  # noqa: E402
from beasts import _mech as M  # noqa: E402
from beasts._dish import dish  # noqa: E402
from beasts._eye import eyes  # noqa: E402
from beasts._face import Face, row  # noqa: E402

LIGHT = (60, 230, 255)
FUR, TOP, DEEP = (112, 84, 214), (160, 136, 250), (40, 26, 104)
BONE, DARK = (240, 244, 255), (24, 14, 62)
STEEL = M.metal((206, 216, 246), (92, 98, 150))
HOOK = [(0, (62, 46, 128)), (.22, (128, 116, 190)), (.60, (226, 226, 250)), (1, (255, 255, 255))]
SKIN = [(0, (52, 34, 130)), (.45, (92, 66, 196)), (.75, (142, 118, 244)), (1, (204, 192, 255))]
WHITE = [(0, (112, 96, 196)), (.40, (206, 202, 246)), (1, (252, 252, 255))]


def fur(c, n):
    return mix(mix(FUR, TOP, np.clip(n[:, 2], 0, 1) * .8), DEEP, np.clip(-n[:, 2], 0, 1) * .7)


def dark(c, n):
    return mix((78, 56, 168), DEEP, np.clip(.5 - .6 * n[:, 2], 0, 1))


def wing(b, tag, s):
    m = (lambda q: q) if s > 0 else flip
    b.part("Wing" + tag, "Body", "part", "flap", (.72 * s, .05, 4.02))
    root, elbow, wrist = (.60, .05, 3.95), (2.10, .72, 5.05), (3.10, -.20, 6.40)
    tips = [[wrist, (4.55, -.20, 6.95), (5.75, .50, 6.35)], [wrist, (4.60, .45, 5.55), (5.55, 1.20, 4.20)], [wrist, (3.95, .85, 4.70), (4.45, 1.65, 2.75)], [wrist, (3.20, .95, 4.30), (3.02, 1.75, 2.05)]]
    inner, side = [elbow, (1.95, 1.25, 3.85), (1.80, 1.80, 2.35)], [root, (.72, .62, 3.20), (.60, .95, 2.40)]
    o = np.array(wrist) * (s, 1, 1)
    for i, (a, c) in enumerate(((tips[0], tips[1]), (tips[1], tips[2]), (tips[2], tips[3]), (tips[3], [wrist, *inner]), (inner, side))):
        shape, grid, _ = F.web(a, c, sag=(.30, .30, .28, .22, .24)[i], billow=.12)
        near = o if i < 4 else np.array(root) * (s, 1, 1)
        far = np.linalg.norm(grid[-1] * (s, 1, 1) - near, axis=1).max()
        # the sound shows on the skin: bands of lighter and darker violet, one round the other
        band = lambda p: np.linalg.norm(p - near, axis=1) / far * 1.05                              # noqa: E731
        b.put("Wing" + tag, F.bare([m(shape)]).paint(lambda p, q: ramp(SKIN, band(p) * .92 + np.where(np.floor(band(p) * 5.2) % 2 == 0, .16, -.10))), studs=False)
    b.put("Wing" + tag, F.skin([m(loft(curve([root, (1.25, .42, 4.50), elbow], 4), [.36, .38, .33, .29, .30], 7, (0, 1, 0))), m(loft([elbow, (2.62, .24, 5.75), wrist], [.30, .24, .28], 7, (0, 1, 0)))], 170, .05, 1).paint(fur))
    for t in tips:
        b.solid("Wing" + tag, [m(loft(curve(t, 4), [.17, .14, .115, .085, .045], 5, (0, 1, 0)))], dark)
    # the hook at the wrist, a smaller one at the elbow
    for path, r, rings in (([(3.05, -.18, 6.35), (3.14, -.98, 7.16), (3.02, -1.86, 7.02), (2.92, -2.16, 6.26)], .31, 5), ([elbow, (2.32, 1.12, 5.50), (2.40, 1.56, 5.98)], .17, 0)):
        h = G.horn(path, r, HOOK, rings, keel=.42, socket=(70, 50, 150))
        b.put("Wing" + tag, h if s > 0 else H.mirror(h), studs=False)
    b.spot("Wing" + tag, (4.0 * s, .8, 4.8), "Wing" + tag)


def build():
    b = F.Beast("RadarBat", "Epic", 7.8, 6.5)
    b.part("Body", None, "part", "hover", (0, .1, 3.2))
    body = F.skin([loft([(0, .80, 1.95), (0, .62, 2.45), (0, .22, 3.10), (0, -.12, 3.80), (0, -.55, 4.45)], [(.50, .46), (.78, .66), (1.02, .84), (1.12, .90), (.78, .72)], 9, (0, 1, 0)),
                   *both(blob((.46, -.62, 3.62), (.50, .44, .60), (-14, 0, 0)))], 330, .055, 2, True).paint(fur)
    body.mark([F.window((0, -1, 2.95), (0, 1, 0), [(-.34, .70), (.34, .70), (.46, .10), (.20, -.62), (-.20, -.62), (-.46, .10)])], (204, 194, 252), False, least=.1)
    for z, w in ((3.34, .40), (3.02, .44), (2.70, .34)):                                        # folds of its belly
        body.mark(F.stroke((0, -1, z), (0, 1, 0), [(-w, .10), (0, -.04), (w, .10)], (.02, .06, .02)), (142, 116, 226), False, least=.1)
    b.put("Body", body)
    core = H.volume([(0, -1.02, 4.42), (0, -.58, 4.42), (0, -.02, 4.18), (0, .42, 3.80)], [(.86, .76), (1.30, 1.10), (1.36, 1.12), (.86, .72)], (112, 96, 196))
    ruff, _ = H.mane(core, [((0, -.86, 4.42), 11, 1.20), ((0, -.24, 4.26), 11, 1.45)], WHITE, "lock", fall=.75, seed=2, strands=0)
    b.put("Body", ruff, studs=False)

    for s, tag, dy in ((1, "L", -.14), (-1, "R", .14)):
        hip = np.array((.56 * s, .42, 2.30))
        knee, heel, foot = hip + (.32 * s, -.62 + dy, -.62), hip + (.26 * s, .02 + dy, -1.28), hip + (.30 * s, -.30 + dy, -2.25)
        b.part("Leg" + tag, "Body", "part", "leg", tuple(hip))
        b.put("Leg" + tag, F.skin([loft([hip + (-.12 * s, .05, .3), hip, knee, knee * .5 + heel * .5], [(.36, .44), (.46, .58), (.36, .40), (.23, .24)], 8, (0, -1, 0))], 100, .05, 1).paint(fur))
        toes, claws = F.talons(foot[0], foot[1], l=1.7, r=.20)
        b.put("Leg" + tag, F.skin([loft([knee * .6 + heel * .4, heel, heel * .4 + foot * .6, foot + (0, 0, .2)], [.25, .25, .20, .24], 7, (0, -1, 0)), *toes], 240, .04, 1).paint(dark), studs=False)
        b.solid("Leg" + tag, claws, BONE)
        # a broken shackle: it got away from somewhere
        c = heel * .42 + foot * .58
        b.solid("Leg" + tag, [M.hoop(c, foot - heel, .30, .075, .17, 8, 22.5), M.bolt(c + (.33 * s, 0, .02), (s, 0, 0), .09), M.bolt(c + (0, -.34, .0), (0, -1, 0), .09)], STEEL)
        b.part("Chain" + tag, "Leg" + tag, "part", "wave", tuple(c + (.36 * s, .10, 0)))
        n = 4 if s > 0 else 3
        b.solid("Chain" + tag, M.chain([c + (.36 * s, .10, 0), c + (.60 * s, .32, -.12), c + (.70 * s, .66, -.25), c + (.78 * s, 1.06, -.27)][:n], .125, n + 1), STEEL)

    # ---- head: broad, a short snout, a nose like a spear
    f = Face(b, (0, -1.10, 4.92), 1.32, LIGHT, 4, gape=30)
    skull = hull([(.40, .42, .50), (.50, -.38, .56), (.74, .0, .24), (.74, -.46, .08), (.50, .40, -.30), (.50, -.50, -.24)], True)
    snout = hull([(.36, -.40, .36), (.30, -.90, .26), (.36, -1.06, .10), (.48, -.94, -.04), (.48, -.86, -.20), (.32, -1.04, -.18), (.54, -.45, -.20)], True)
    brow = hull([(.12, -.60, .40), (.16, -.84, .36), (.64, -.60, .60), (.84, -.16, .74), (.72, -.42, .40), (.18, -.76, .24), (.40, -.14, .62)])
    cheek = hull([(.52, -.70, .02), (.86, -.28, .12), (.88, .02, -.22), (.66, -.52, -.36), (.44, -.36, -.14)])
    head = f.skull([skull, snout, *both(brow, cheek)], 520, fur, (120, 28, 84), .046)
    eyes(f, head, (.44, -.68, .22), (-.46, .86, -.16), [(-.38, -.14), (-.26, .16), (.36, .30), (.46, .02), (.06, -.26)], [(-.23, -.09), (-.17, .05), (.24, .19), (.28, .04), (.02, -.13)], DARK, DEEP)
    b.put("Head", head)
    b.solid("Head", f.h(hull([(.30, -.98, .20), (.36, -1.12, .06), (.12, -1.24, .02), (.14, -1.16, .30), (.10, -1.0, .36)], True),
                        hull([(.10, -1.04, .22), (.25, -1.02, .48), (.0, -.94, 1.08), (0, -1.20, .46), (.08, -.92, .42)], True)), lambda c, n: mix((196, 180, 255), (108, 84, 206), np.clip(.5 - .5 * n[:, 2] + .25 * n[:, 1], 0, 1)))
    b.solid("HeadGlow", f.h(hull([(.07, -1.17, .36), (.11, -1.15, .50), (0, -1.04, .86), (0, -1.23, .48), (0, -1.0, .5)], True)), LIGHT)
    b.solid("Head", f.h(*both(hull([(.12, -1.18, .12), (.24, -1.14, .14), (.22, -1.12, .04), (.10, -1.24, .05), (.16, -1.06, .1)]))), DARK)
    fang = both(horn([(.32, -.94, -.12), (.35, -1.04, -.42), (.32, -.96, -.80)], .115, 5, 4, up=(0, 1, 0), full=.5))
    b.solid("HeadFace", f.h(*fang, *row((.43, -.80, -.16), (.50, -.48, -.16), 3, .065, .22), *row((.06, -1.02, -.14), (.17, -1.01, -.14), 2, .05, .16)), BONE)
    f.jaw([hull([(.48, -.18, -.18), (.46, -.24, -.50), (.30, -.92, -.22), (.27, -.98, -.38), (.20, -.86, -.58), (.50, -.52, -.24)], True)], 160, fur, (120, 28, 84))
    b.solid("JawFace", f.j(*both(horn([(.19, -.88, -.26), (.19, -.93, -.04), (.17, -.86, .18)], .085, 5, 3, up=(0, 1, 0), full=.45)), *row((.29, -.76, -.24), (.42, -.44, -.24), 3, .06, -.20)), BONE)
    b.solid("JawFace", f.j(loft([(0, -.32, -.18), (0, -.64, -.13), (0, -.86, -.16)], [(.22, .06), (.20, .07), (.09, .03)], 6)), (232, 92, 164))

    # ---- the dishes
    shape = [(-.10, -1.02), (.34, -.92), (.66, -.50), (.80, .02), (.74, .56), (.50, 1.06), (.12, 1.52), (-.24, 1.10), (-.48, .60), (-.60, .06), (-.58, -.46), (-.42, -.86)]
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else flip
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(f.at((.56 * s, .02, .46))))
        b.part("Ear" + tag + "Glow", "Ear" + tag, "glow", glow=LIGHT)
        look, up = (.30, -.95, .10), (.42, .16, .90)
        bowl, bands, deep = dish((1.02, -.02, 1.42), look, up, shape, .46, .13, 3, ((.86, .74), (.52, .40)), .035)
        mid = deep(0) * (s, 1, 1) * 1.32 + f.P
        inside = np.array(look) * (s, 1, 1)
        b.solid("Ear" + tag, f.h(m(bowl)), lambda c, n: np.where((n @ inside > .1)[:, None], ramp([(0, (60, 36, 140)), (.5, (112, 84, 222)), (1, (196, 182, 255))], np.linalg.norm(c - mid, axis=1) / 1.7), fur(c, n)))
        b.solid("Ear" + tag + "Glow", f.h(*[m(q) for q in bands]), LIGHT)
        # the spear that sends, in the middle of the bowl, and the root of the ear
        a = deep(0)
        b.solid("Ear" + tag, f.h(m(loft([a - np.array(look) * -.10, a + np.array(look) * .30 + (0, 0, .02), a + np.array(look) * .52 + (0, 0, .05)], [.13, .10, .07], 5)), m(loft([(.44, .06, .30), (.66, .12, .62), (.86, .20, .98)], [.36, .32, .24], 7, (0, 1, 0)))), fur)
        b.solid("Ear" + tag + "Glow", f.h(m(F.gem(a + np.array(look) * .60 + (0, 0, .06), look, 4, .24, .09, .12))), LIGHT)
        b.spot("Ear" + tag, f.at(deep(0) * (s, 1, 1)), "Ear" + tag)

    # ---- a short tail with a barb
    line = curve([(0, .72, 2.10), (0, 1.45, 1.72), (.08, 2.15, 1.78), (.14, 2.72, 2.35)], 6)
    b.part("Tail", "Body", "part", "swish", (0, .8, 2.06))
    b.solid("Tail", [M.hoop(line[i], line[i + 1] - line[i - 1], .27 - .025 * i, .05, .09, 6, bevel=1) for i in (2, 4)], STEEL)
    b.solid("Tail", [loft(line, np.linspace(.30, .13, 7), 6, (1, 0, 0))], dark)
    t = (line[6] - line[5]) / np.linalg.norm(line[6] - line[5])
    b.put("Tail", G.tail_blade(line[6] - t * .10, t, (0, -t[2], t[1]), .62, G.IRON, trim=HOOK), studs=False)

    wing(b, "L", 1)
    wing(b, "R", -1)
    b.spot("Mouth", f.j((np.array([(0, -.9, -.2)]), []))[0][0][0], "Jaw")
    return b
