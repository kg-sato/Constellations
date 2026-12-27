"""StaticHedgehog (Rare): a spine-back brute. It crouches behind a wall of charged quills, its skull low, its claws dug in.
MOVE: 0 to 0.4 s it ducks and claws the ground, 0.4 to 1.4 s the quills (Mane) stand up and shake in quick small turns, 1.4 to 1.9 s they lie down again.
EFFECT: yellow arcs that jump between QuillFront, QuillTop, QuillBack, QuillL and QuillR, short blocky sparks fall from the tips, a small yellow ring on the ground at the end."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, horn, hull, loft, mix, stroke, window
from beasts._bolt import G, wear
from beasts._head import Face, row

CREAM, SAND = (246, 226, 184), (190, 150, 122)
SLATE, NIGHT, VIOLET = (72, 68, 104), (38, 34, 62), (122, 112, 176)
YELLOW, LIGHT = (255, 206, 34), (255, 232, 60)


def fur(c, n):
    return mix(CREAM, SAND, np.clip(.25 - .75 * n[:, 2], 0, 1))


def leg(b, tag, hip, knee, hock, foot, r, claw):
    up, low, claws = F.limb(hip, knee, hock, foot, r, (84, 160), w=1.1, l=1.15, h=.48, toes=4, claw=claw)
    b.leg(tag, hip, knee, up.paint(lambda c, n: mix(SLATE, NIGHT, np.clip(.2 - n[:, 2], 0, 1))), low.paint(fur).mark(stroke(np.array(knee) * .55 + np.array(hock) * .45, (-np.sign(hip[0]), 0, 0), [(-.7, .16), (0, .02), (.6, .20)], (.10, .20, .04)), SLATE, False))
    b.solid("Shin" + tag, claws, NIGHT)
    return low


def build():
    b = F.Beast("StaticHedgehog", "Rare", 7.0, 6.0)

    # ---- body: a hump, highest over the shoulders
    b.part("Body", None, "part", "breathe", (0, .2, 2.0))
    ys = [-1.9, -1.2, -.3, .8, 1.8, 2.5]
    zs, wide, high = [1.95, 2.2, 2.32, 2.15, 1.85, 1.6], [.84, 1.24, 1.45, 1.38, 1.08, .55], [.72, 1.04, 1.2, 1.08, .85, .45]
    body = F.skin([loft([(0, y, z) for y, z in zip(ys, zs)], [(w, h, min(h, .98)) for w, h in zip(wide, high)], 8, square=.9),
                   *both(blob((.72, -1.15, 2.2), (.6, .75, .75)), blob((.66, 1.45, 1.8), (.6, .75, .7)))], 190, .06, 2, True).paint(fur)
    look = (-1, 0, 0)
    body.mark([window((0, .3, 3.1), look, [(-4, 1.5), (4, 1.5), (4, -1.05), (-4, -1.05)])], NIGHT, **F.ROUND)
    for i, y in enumerate((-.35, .30, .95)):
        body.mark([window((0, y, 2.06), look, [(-.30, .05), (.30, .05), (.12, -.44 - .16 * (i % 2))])], NIGHT, **F.ROUND)
    b.put("Body", body)

    # ---- the wall of quills: seven overlapping fans, tall and upright in front, lying back over the rump
    b.part("Mane", "Body", "part", "ruffle", (0, .2, 2.0))
    lines, tips, count = [], [], (7, 8, 7, 8, 7, 6, 5)
    for y in (-1.45, -.95, -.35, .30, .95, 1.55, 2.10):
        w, h, z = (np.interp(y, ys, q) for q in (wide, high, zs))
        lines.append([(w * math.sin(a), y, z + h * math.cos(a)) for a in np.radians((-86, -45, 0, 45, 86))])
    bands = [(0, NIGHT), (.30, NIGHT), (.31, VIOLET), (.72, VIOLET), (.73, YELLOW), (1, YELLOW)]
    wear(b, "Mane", G.quills(body, lines, (0, 1, .1), (1.9, 2.5, 2.5, 2.4, 2.2, 2.0, 1.6), count, bands, wide=.115, stand=(74, 26), light=LIGHT, every=3, tips=tips), light=LIGHT)
    first = np.r_[0, np.cumsum(count)]

    front, hind = ((.62, .70), .47, .40), ((.62, .74), .46, .38)
    low = leg(b, "FL", (1.02, -1.25, 1.9), (1.38, -1.12, 1.12), (1.42, -1.62, .60), (1.46, -1.98), front, 2.1)
    leg(b, "FR", (-1.02, -1.25, 1.9), (-1.38, -.92, 1.12), (-1.42, -1.22, .60), (-1.46, -1.52), front, 2.1)
    leg(b, "HL", (.92, 1.45, 1.7), (1.22, 1.12, 1.05), (1.24, 1.62, .62), (1.28, 1.42), hind, 1.2)
    leg(b, "HR", (-.92, 1.45, 1.7), (-1.22, .95, 1.05), (-1.24, 1.40, .62), (-1.28, 1.16), hind, 1.2)

    # a broken shackle: nobody keeps it
    mid = np.array((1.40, -1.38, .85))
    wear(b, "ShinFL", G.strap(low, mid, (.04, -.5, -.52), .30, G.IRON, thick=.10), G.chain([(1.86, -1.30, .86), (2.12, -1.16, .42), (2.24, -1.36, .10), (2.22, -1.90, .09), (2.02, -2.40, .09)], .30))

    # ---- head: a low wedge with a badger's mask
    f = Face(b, (0, -2.2, 1.95), 1.38, LIGHT, tilt=6, gape=22)
    skull = hull([(.42, .50, .44), (.46, -.35, .48), (.68, .0, .14), (.64, -.46, .0), (.46, .45, -.36), (.42, -.5, -.26)], True)
    muzzle = hull([(.28, -.42, .38), (.17, -1.22, .16), (.22, -1.42, .06), (.34, -1.28, -.08), (.32, -1.22, -.20), (.18, -1.46, -.12), (.46, -.5, -.2)], True)
    brow = hull([(.08, -.60, .44), (.14, -.94, .36), (.62, -.60, .56), (.80, -.10, .70), (.70, -.42, .36), (.12, -.86, .22), (.4, -.1, .58)])
    cheek = hull([(.46, -.72, .0), (.78, -.28, .12), (.92, .10, -.10), (.70, -.36, -.40), (.42, -.4, -.14)])
    head = f.skull([skull, muzzle, *both(brow, cheek)], 270, fur, (150, 52, 70))
    head.mark(stroke(f.at((.5, -.5, .3)), (-.60, .75, -.25), [(-.80, -.42), (-.30, -.12), (.18, .16), (.80, .52)], (.10, .40, .56, .46), deep=1.1), NIGHT)
    f.eyes(head, (.42, -.70, .22), (-.42, .88, -.18), None, [(-.24, -.08), (-.15, .06), (.24, .17), (.25, .03), (.02, -.12)], NIGHT, SLATE)
    b.put("Head", head)
    b.solid("Head", f.h(hull([(.15, -1.36, .17), (.19, -1.40, -.02), (.10, -1.56, .12), (.11, -1.56, .0), (.10, -1.24, .20)], True)), NIGHT)
    b.solid("HeadFace", f.h(*both(horn([(.25, -1.26, -.12), (.27, -1.34, -.32), (.25, -1.28, -.50)], .08, 5, 3, up=(0, 1, 0), full=.45)), *row((.32, -1.08, -.14), (.42, -.62, -.16), 3, .07, .2)), (255, 250, 236))
    f.jaw([hull([(.42, -.18, -.2), (.40, -.28, -.52), (.24, -1.14, -.22), (.22, -1.22, -.36), (.16, -1.06, -.56), (.44, -.55, -.26)], True)], 130, fur, (150, 52, 70))
    b.solid("JawFace", f.j(*both(horn([(.21, -1.10, -.28), (.34, -1.26, -.08), (.36, -1.22, .26)], .10, 5, 3, up=(0, 1, 0), full=.45)), *row((.30, -.92, -.24), (.38, -.60, -.24), 3, .055, -.17)), (255, 250, 236))
    for s, tag in ((1, "L"), (-1, "R")):                    # torn ears that lie against the quills
        e = hull([(.50, .02, .38), (.74, .10, .24), (.98, .16, .82), (.74, .20, .92), (.62, .26, .40)])
        b.solid("Head", f.h(e if s > 0 else F.flip(e)), lambda c, n: mix(SLATE, NIGHT, .3 - .4 * n[:, 2]))

    b.spot("Mouth", f.at((0, -1.3, -.35)), "Head")
    for name, key in (("QuillFront", (0, 3)), ("QuillTop", (3, 4)), ("QuillBack", (6, 2)), ("QuillL", (3, 7)), ("QuillR", (3, 0))):
        b.spot(name, tips[first[key[0]] + key[1]], "Mane")
    return b
