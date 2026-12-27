"""DustArmadillo (Epic): the crater crusher. A ball of moon rock plates full of craters and thorns, a ram for a forehead, claws like picks.
MOVE: 0 to .5 s it tucks its head and legs in and rolls up; .5 to .9 s the ball springs up by its own height, turning once; 1.0 s it drops; 1.0 to 1.8 s it
unfolds again, front claws first.
EFFECT: at 1.0 s a ring of sand-coloured moon dust runs out from Belly along the ground to three times its width, low square chips fly with it,
and the floors of its craters flash cyan once (BodyGlow)."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, horn, hull, loft, mix, ramp
from beasts import _gear as G, _hair as H, _head, _insect, _moon

SAND, PALE, CLAY = (232, 184, 128), (250, 220, 172), (158, 100, 104)
HIDE, SHADE, DEEP = (104, 78, 122), (142, 112, 160), (54, 36, 72)
LIGHT = (110, 236, 255)
BONE = [(0, (120, 74, 92)), (.30, (190, 138, 118)), (.70, (244, 212, 160)), (1, (255, 246, 222))]
PLAIN = [(0, (110, 72, 98)), (.5, SAND), (1, PALE)]
MID, LONG, WIDE, TALL, HIGH = .30, 2.25, 1.86, 2.40, 2.45               # the ball: its middle, half its length, width and height, how high it lies


def plate(c, n):
    return ramp([(0, CLAY), (.55, SAND), (1, PALE)], np.clip(.50 + .5 * n[:, 2] + .06 * np.sin(c[:, 1] * 9), 0, 1))


def ring(c, n):
    """the four rings between the shields are darker"""
    return ramp([(0, (110, 72, 98)), (.55, (170, 116, 120)), (1, (214, 162, 146))], np.clip(.50 + .5 * n[:, 2], 0, 1))


def hide(c, n):
    return mix(HIDE, SHADE, np.clip(n[:, 2], 0, 1)) * (1 - .35 * np.clip(-n[:, 2], 0, 1))[:, None]


def ball(a, y, grow=0.0):
    """a point of the shell at `a` degrees from the top, and the way out of it"""
    r, t = math.sqrt(max(.02, 1 - ((y - MID) / LONG) ** 2)), math.radians(a)
    p = np.array((WIDE * r * math.sin(t), y, HIGH + TALL * r * math.cos(t)))
    n = np.array(((p[0]) / WIDE ** 2, (y - MID) / LONG ** 2, (p[2] - HIGH) / TALL ** 2))
    n /= np.linalg.norm(n)
    return p + n * grow, n


def band(rows, wide=112, cols=9, thick=.20):
    """one ring of the shell; rows = (place along the back, how far it stands off)"""
    return _insect.sheet([[ball(a, y, g)[0] for a in np.linspace(-wide, wide, cols)] for y, g in rows], thick)


def leg(b, tag, hip, knee, hock, foot, r, claw):
    up, low, claws = F.limb(hip, knee, hock, foot, r, (120, 230), w=1.16, l=1.20, h=.50, toes=3)
    b.leg(tag, hip, knee, up.paint(hide), low.paint(hide))
    if claw:                                                # three picks to break the ground with
        x, y = foot
        claws = [horn([(x + q * .36, y - .52, .34), (x + q * .42, y - 1.02, .66), (x + q * .46, y - 1.52, .42), (x + q * .46, y - 1.78, .02)], .20, 5, 4, up=(1, 0, 0), flat=.8, full=.5) for q in (-1, 0, 1)]
    b.solid("Shin" + tag, claws, lambda c, n: mix((250, 236, 214), (206, 168, 150), np.clip(.4 - .6 * n[:, 2], 0, 1)))
    # a plate over the shoulder or thigh, one down the shin
    s, h, k, w = 1 if hip[0] > 0 else -1, np.array(hip), np.array(knee), np.array(hock)
    m = h * .35 + k * .65 + (s * r[0][0] * .55, 0, 0)
    b.solid("Leg" + tag, [hull([m + (s * x, y, z) for x, y, z in ((-.1, -.46, .36), (-.1, .46, .36), (.18, -.34, .30), (.18, .34, .30), (.24, 0, -.10), (-.06, -.40, -.30), (-.06, .40, -.30), (.10, 0, -.52))])], plate)
    m = k * .45 + w * .55 + (s * .10, -r[1] * .70, 0)
    b.solid("Shin" + tag, [hull([m + (x, y, z) for x, y, z in ((-.30, .10, .36), (.30, .10, .36), (-.20, -.14, .30), (.20, -.14, .30), (0, -.22, -.02), (-.26, .08, -.30), (.26, .08, -.30))])], plate)


def build():
    b = F.Beast("DustArmadillo", "Epic", 7.4, 6.4)
    b.part("Body", None, "part", "breathe", (0, .3, 2.4))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    b.put("Body", F.skin([blob((0, MID, HIGH - .05), (WIDE * .92, LONG * .93, TALL * .90)), loft([(0, -1.2, 2.5), (0, -1.9, 2.3), (0, -2.5, 2.15)], [1.05, .86, .70], 8)], 260, .08, 2, True).paint(hide))

    # ---- the shell: a shield in front, four rings that overlap, a shield behind
    b.solid("Body", [band([(-1.62, .02), (-1.25, .10), (-.85, .16), (-.42, .30)]), band([(.98, .04), (1.45, .10), (1.95, .12), (2.32, .10)], 112)], plate)
    for i in range(4):
        y = -.50 + .37 * i
        b.solid("Body", [band([(y, .02), (y + .46, .24)], 108 - 3 * (i % 2))], ring)
    # plates of bone along the back in three sizes, a lower row on each flank
    round_ = F.bare([blob((0, MID, HIGH), (WIDE + .30, LONG + .24, TALL + .32))])
    for a, y0, y1, count, big in ((0, -1.30, 1.75, 8, 1.75), (42, -.42, 1.15, 5, 1.25), (80, -.36, 1.12, 4, .95)):
        row = G.crest(round_, [ball(a, y, .1)[0] for y in np.linspace(y0, y1, 4)], count, big, BONE, rhythm=(1, .74, .54), wide=.36)
        b.put("Body", row, *([H.mirror(row)] if a else []), studs=False)
    # a spear that broke in its shell long ago
    p, n = ball(-24, .62, .16)
    b.put("Body", G.spear(p, -n + (.25, -.45, 0), 2.0, wrap=(70, 120, 210)), studs=False)
    for a, y, r in ((30, -1.05, .56), (-38, -.98, .44), (0, 2.02, .40), (72, -1.0, .40), (-80, -1.02, .34), (44, 1.62, .50), (-40, 1.58, .54), (86, 1.55, .36), (-84, 1.6, .38)):
        p, n = ball(a, y, .20)
        rock, floor = _moon.crater(p, n, r, .16)
        b.solid("Body", [rock], plate)
        b.solid("BodyGlow", [floor], LIGHT)

    b.solid("Body", [hull([ball(a, 2.10, g)[0] for a in (-100, -60, -20, 20, 60, 100) for g in (-.10, .06)] + [(x, 2.62, z) for x in (-.42, .42) for z in (2.0, 2.9)])], ring)      # closes the ball round the tail
    neck = [[(math.sin(t) * .86, y, 2.32 - (y + 1.9) * .2 + math.cos(t) * .92) for t in np.linspace(-1.5, 1.5, 7)] for y in (-1.66, -1.92, -2.18)]
    b.put("Body", G.scales(F.bare([loft([(0, -1.2, 2.5), (0, -1.9, 2.3), (0, -2.5, 2.15)], [1.05, .86, .70], 8)]), neck, (0, 1, .1), .44, 6, [(0, DEEP), (.5, HIDE), (1, SHADE)]), studs=False)
    # moon stones that hang in the air over its craters
    b.part("Stones", "Body", "part", "float", (0, .3, 4.9))
    for i, (a, y, up, r) in enumerate(((30, -1.05, .92, .20), (-38, -.98, .74, .15), (62, -.4, 1.0, .13), (44, 1.62, .95, .19), (-40, 1.58, .78, .22), (-66, .5, 1.05, .14), (10, 2.1, 1.0, .15))):
        b.solid("Stones", [_moon.boulder(ball(a, y, up)[0], (r, r * .9, r * .8), 60 + i, 11, rot=(20 * i, 35 * i, 0))], plate)
    front, hind = ((.52, .60), .42, .34), ((.52, .62), .42, .32)
    leg(b, "FL", (1.12, -1.10, 1.95), (1.52, -1.30, 1.22), (1.55, -1.66, .66), (1.58, -1.98), front, True)
    leg(b, "FR", (-1.12, -1.10, 1.95), (-1.52, -1.10, 1.22), (-1.55, -1.30, .66), (-1.58, -1.52), front, True)
    leg(b, "HL", (1.10, 1.30, 1.90), (1.46, .98, 1.18), (1.46, 1.62, .64), (1.50, 1.42), hind, False)
    leg(b, "HR", (-1.10, 1.30, 1.90), (-1.46, 1.10, 1.18), (-1.46, 1.86, .64), (-1.50, 1.66), hind, False)

    # ---- head: a wedge under a stone forehead
    f = _head.Face(b, (0, -2.45, 2.22), 1.42, LIGHT, 10, gape=20)
    brow = hull([(.10, -.62, .44), (.16, -.92, .38), (.58, -.56, .56), (.70, -.10, .70), (.64, -.40, .38), (.14, -.84, .26), (.36, -.1, .58)])
    head = f.skull([hull([(.40, .45, .42), (.46, -.35, .46), (.62, .0, .12), (.60, -.46, .0), (.44, .4, -.3), (.42, -.5, -.20)], True),
                    hull([(.30, -.40, .38), (.18, -1.30, .14), (.24, -1.46, .06), (.30, -1.38, -.10), (.24, -1.50, -.10), (.42, -.5, -.18)], True), *both(brow)], 330, hide, (150, 50, 76), .045)
    f.eyes(head, (.42, -.70, .20), (-.46, .86, -.16), [(-.32, -.10), (-.20, .13), (.30, .25), (.35, .0), (.05, -.20)], [(-.23, -.07), (-.14, .06), (.22, .16), (.24, .02), (.02, -.10)], DEEP, HIDE)
    b.put("Head", head)
    b.solid("Head", f.h(hull([(.12, -1.02, .40), (.30, -.86, .50), (.10, -.95, .56), (.62, -.40, .70), (.76, .20, .70), (.52, .62, .56), (.20, .74, .62), (.44, -.20, .92), (.30, .30, .96), (.60, .1, .56), (.3, .4, .4), (.12, -.7, .40)], True)), plate)       # the ram
    b.put("Head", G.horn([f.at(p) for p in ((0, -.90, .50), (0, -1.20, .82), (0, -1.16, 1.42))], .26, BONE, 4, socket=SAND), studs=False)
    for path, r, k in ((((.40, .34, .74), (.66, .84, 1.00), (.76, 1.40, 1.50)), .22, 3), (((.66, .20, .54), (1.10, .52, .60), (1.36, 1.02, .84)), .18, 0)):
        side = G.horn([f.at(p) for p in path], r, BONE, k, socket=SAND)
        b.put("Head", side, H.mirror(side), studs=False)
    b.solid("Head", f.h(hull([(.20, -1.28, .20), (.12, -1.48, .22), (.24, -1.50, .04), (.10, -1.54, .02), (.08, -1.2, .26)], True)), lambda c, n: mix(CLAY, PALE, .5 + .5 * n[:, 2]))
    rock, floor = _moon.crater((0, .02, .955), (0, -.12, 1), .30, .10)
    b.solid("Head", f.h(rock), plate)
    b.solid("HeadGlow", f.h(floor), LIGHT)
    for s, tag in ((1, "L"), (-1, "R")):                    # ears like blades, laid back
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(f.at((.52 * s, .20, .42))))
        e = hull([(.46, .02, .40), (.50, .34, .34), (.62, .18, .56), (1.06, .30, .86), (1.34, .74, 1.30), (.98, .70, .90)])
        b.solid("Ear" + tag, f.h(e if s > 0 else F.flip(e)), hide)
    f.jaw([hull([(.42, -.18, -.18), (.40, -.28, -.46), (.24, -1.26, -.18), (.22, -1.34, -.32), (.16, -1.14, -.48), (.46, -.55, -.22)], True)], 130, hide, (150, 50, 76))
    b.solid("HeadFace", f.h(*both(horn([(.22, -1.34, -.04), (.25, -1.40, -.24), (.23, -1.34, -.42)], .08, 5, 3, up=(0, 1, 0), full=.45)), *_head.row((.29, -1.16, -.08), (.38, -.62, -.14), 4, .062, .19)), (255, 244, 224))
    b.solid("JawFace", f.j(*both(horn([(.16, -1.24, -.22), (.17, -1.30, -.04), (.16, -1.24, .12)], .07, 5, 3, up=(0, 1, 0), full=.45)), *_head.row((.24, -1.04, -.22), (.34, -.60, -.22), 3, .058, -.17)), (255, 244, 224))

    # ---- tail: rings of plates and a morning star at its end
    b.part("Tail", "Body", "part", "swish", (0, 2.15, 2.0))
    b.part("TailGlow", "Tail", "glow", glow=LIGHT)
    line = curve([(0, 2.0, 2.05), (.05, 2.85, 1.50), (.38, 3.62, 1.52), (.72, 4.10, 2.20), (.80, 4.12, 3.00)], 7)
    b.solid("Tail", [loft(line, np.linspace(.44, .20, 8), 7, (1, 0, 0))], hide)
    for i in range(6):
        p, q, w = line[i], line[i + 1], .62 - .055 * i
        b.solid("Tail", [loft([p + (q - p) * .06, p + (q - p) * .86], [w * .74, w], 7, (1, 0, 0))], plate)
    e = line[-1] + (0, 0, .30)
    b.put("Tail", F.bare([_moon.boulder(e, (.58, .58, .56), 5, 16)]).paint(plate))
    for i in range(11):
        z = 1 - 2 * (i + .5) / 11
        d = np.array((math.cos(i * 2.4) * math.sqrt(1 - z * z), math.sin(i * 2.4) * math.sqrt(1 - z * z), z))
        if z > -.75:
            b.put("Tail", G.fin(e + d * .38, d, np.cross(d, (.2, .3, 1)), (.80, .56, .68)[i % 3], .27, BONE), studs=False)
    rock, floor = _moon.crater(e + (.10, .54, .10), (.2, 1, .2), .30, .10)
    b.solid("Tail", [rock], plate)
    b.solid("TailGlow", [floor], LIGHT)
    b.spot("Belly", (0, .3, .2), "Body")
    b.spot("Mouth", f.at((0, -1.4, -.2)), "Head")
    b.spot("TailTip", e, "Tail")
    return b
