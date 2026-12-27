"""TaurusBull (Celestial): the bull of the sky, in the moment before it charges. A mountain of muscle, moonlight in front and night behind; its gold horns
close like a lyre round a turning star, and the stars of Taurus burn on its flanks.

MOVE: it paws the ground twice with FR (0.0 to 0.7 s), drops its head and steps back (0.7 to 1.0 s), throws the horns up with its whole neck (1.0 to 1.3 s),
the star between them leaps up and falls back into place (1.3 to 1.9 s), it stands and snorts (to 2.2 s).
EFFECT: dust of light in gold (255, 206, 80) from HoofFR at 0.1 and 0.4 s; at 1.0 s the lines of Taurus light up on the ground under it, drawn star by star from
Star outwards (blue-white 190, 225, 255), eight studs wide; two short snorts of white from NoseL and NoseR at the end."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, gem, hull, loft, mix, move, window
from beasts import _face as H
from beasts import _gear as G
from beasts import _hair as W
from beasts import _insect as I
from beasts import _s12_zodiac as Z
from beasts import _s8_hoof as hoofs

WHITE, SHADE, NIGHT, BLUE, DEEP = (255, 255, 255), (190, 198, 240), (30, 42, 124), (62, 92, 206), (16, 20, 66)
GOLD, HONEY, BRONZE = (255, 206, 72), (255, 236, 150), (190, 112, 30)
LIGHT = (96, 214, 255)
LOCKS = [(0, DEEP), (.45, NIGHT), (.80, BLUE), (1, (150, 190, 255))]
METAL = Z.tone(BRONZE, HONEY, .42, .60)


def hide(c, n):
    """white in front, night from the ribs on; the border runs slanting down the flank"""
    far = np.clip((c[:, 1] + .30 * (c[:, 2] - 3.0) - .02) / .02, 0, 1)
    light = mix(WHITE, SHADE, np.clip(.30 - .75 * n[:, 2], 0, 1))
    dark = mix(mix(NIGHT, BLUE, np.clip(n[:, 2], 0, 1) * .75), DEEP, np.clip(-n[:, 2] * .8, 0, 1))
    return mix(light, dark, far)


def white(c, n):
    return mix(WHITE, SHADE, np.clip(.30 - .75 * n[:, 2], 0, 1))


def night(c, n):
    return mix(mix(NIGHT, BLUE, np.clip(n[:, 2] + .1, 0, 1) * .75), DEEP, np.clip(-n[:, 2] * .8, 0, 1))


def leg(b, tag, hip, knee, hock, foot, r):
    up, low, feet = hoofs.limb(hip, knee, hock, foot, r, (170, 190), w=.98, l=1.12, h=.52)
    front = tag[0] == "F"
    b.leg(tag, hip, knee, up.paint(white if front else night), low.paint(white if front else night))
    b.solid("Shin" + tag, feet, METAL)
    k, w, f = np.array(knee, float), np.array(hock, float), np.array((*foot, 0)[:3], float) + (0, .11, .72)
    d = f - w
    b.solid("Shin" + tag, [I.band(w + d * .62, d, r[2] * 1.12, .16, .06, 8), I.band(w + d * .28, d, r[2] * 1.10, .16, .06, 8)], METAL)          # two gold rings over the hoof
    s = 1 if hip[0] > 0 else -1
    if front:                                               # a knee guard with a star stone
        c = k + (0, -r[1] * .75, 0)
        b.solid("Shin" + tag, [hull([c + (x, y, z) for x, y, z in ((-.30, .10, .24), (.30, .10, .24), (0, .02, .48), (-.34, .16, -.10), (.34, .16, -.10), (0, .02, -.50), (0, -.20, .06), (-.18, -.10, .16), (.18, -.10, .16))])], METAL)


def build():
    b = F.Beast("TaurusBull", "Celestial", 7.6, 9.5)

    # ---- body: all hump and shoulder, a dry waist, round haunches
    b.part("Body", None, "part", "breathe", (0, .2, 3.0))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    body = F.skin([
        loft([(0, -2.15, 3.25), (0, -1.60, 3.20), (0, -.85, 3.20), (0, .10, 3.12), (0, 1.0, 3.06), (0, 1.80, 3.08), (0, 2.35, 3.02)],
             [(.70, .95, .95), (1.08, 1.24, 1.28), (1.18, 1.28, 1.36), (1.02, .92, 1.10), (.86, .78, .84), (1.02, .88, .80), (.66, .64, .62)], 9, square=.88),
        loft([(0, -2.1, 3.9), (0, -1.45, 4.35), (0, -.75, 4.40), (0, .1, 3.95), (0, .9, 3.55)], [(.42, .40), (.62, .62), (.66, .58), (.50, .44), (.24, .24)], 8),
        *both(blob((.86, -1.20, 3.20), (.60, .70, 1.02), (12, 0, 0)), blob((.70, -.45, 3.80), (.56, .62, .56)), blob((.82, 1.70, 3.05), (.60, .86, .84), (-14, 0, 0)), blob((.62, 2.30, 2.80), (.44, .46, .66), (10, 0, 0)), blob((.38, -2.0, 2.62), (.52, .52, .72)),
              blob((.74, .25, 2.80), (.32, .60, .50), (20, 0, 0)))], 700, .045, 1, True).paint(hide)
    edge = lambda a, z, c: body.mark([window((0, 0, 3.0), (-1, 0, 0), [(a + .55, -2.0), (z + .55, -2.0), (z - .60, 2.0), (a - .60, 2.0)])], c, **F.ROUND)       # noqa: E731
    edge(-.10, .20, GOLD)
    edge(.04, .10, HONEY)
    # veins of night run into the white: three claws of dark on the shoulder
    for y, z, q in ((-.55, 3.95, .60), (-.42, 3.30, .74), (-.24, 2.62, .52)):
        body.mark([window((0, y, z), (-1, 0, 0), [(.45, .17), (.45, -.17), (-q, -.10)])], NIGHT, least=.05)
    for pts, w, c in (([(-1.75, -.10), (-1.45, -.62), (-1.0, -.95)], (.03, .09, .03), SHADE), ([(-.62, .60), (-.50, .10), (-.62, -.50)], (.03, .08, .03), SHADE),
                      ([(1.05, .55), (1.22, .10), (1.10, -.45), (1.30, -.85)], (.03, .10, .09, .03), BLUE), ([(2.05, .35), (2.22, -.10), (2.05, -.60)], (.03, .09, .03), BLUE)):
        body.mark(F.stroke((0, 0, 3.0), (-1, 0, 0), pts, w), c, least=.05)
    b.put("Body", body)
    ground = Z.Ground(body)

    # ---- Taurus on the flanks: the V of the Hyades, the two horns, the Pleiades
    pts = [(-.42, -.10, 1.9), (-.66, -.36, .9), (-.98, -.52, 1.0), (-.72, .14, .9), (-1.40, -.62, .9), (.62, .62, 1.3), (.80, -.06, 1.1), (1.20, -.40, .8)]
    links = [(0, 1), (1, 2), (0, 3), (3, 2), (2, 4), (0, 6), (3, 5), (6, 7)]
    lines, stars, at_ = Z.sky(ground, (0, 1.42, 3.22), (-1, 0, 0), pts, links, 1.0, .07, .19)
    b.solid("BodyGlow", lines + stars, LIGHT)

    # ---- legs: one hoof is lifted to paw the ground
    front, hind = ((.50, .66), .36, .27), ((.52, .84), .38, .26)
    leg(b, "FL", (.84, -1.25, 2.70), (.98, -1.42, 1.66), (.98, -1.38, .98), (1.0, -1.62), front)
    leg(b, "FR", (-.84, -1.25, 2.70), (-1.0, -2.02, 1.98), (-1.0, -1.84, 1.26), (-1.0, -1.76, .52), front)
    leg(b, "HL", (.74, 1.70, 2.80), (.90, 1.22, 1.86), (.90, 2.22, 1.16), (.92, 1.98), hind)
    leg(b, "HR", (-.74, 1.70, 2.80), (-.90, 1.55, 1.82), (-.90, 2.62, 1.20), (-.92, 2.42), hind)

    # ---- armour: a girth with stones, a peytral on the chest
    b.solid("Body", [Z.girdle(ground, (0, -.32, 3.1), (0, 1, .10), .34, .09, 20)], Z.tone(DEEP, NIGHT, .5, .5))
    b.solid("Body", [Z.girdle(ground, (0, -.32 + y, 3.1), (0, 1, .10), .08, .13, 20) for y in (-.19, .19)], METAL)
    for a in (-1, 0, 1):
        p = ground.hit((0, -.32, 3.1), (math.cos(.55 * a), 0, math.sin(.55 * a)))
        gold, gems = Z.stone(p[0] + p[1] * .08, p[1], .17 if a else .24, points=0 if a else 4)
        b.solid("Body", both(*gold), METAL)
        b.solid("BodyGlow", both(*gems), LIGHT)
    navy = [(0, DEEP), (.5, NIGHT), (1, BLUE)]
    p = ground.hit((0, -1.18, 3.42), (1, 0, 0))             # a shield on each shoulder, cut like a bull's skull, and one on the chest
    shield = G.plaque([(0, .52), (.30, .62), (.66, .98), (.62, .40), (.40, .06), (.34, -.42), (0, -.98), (-.34, -.42), (-.40, .06), (-.62, .40), (-.66, .98), (-.30, .62)], G.GOLD, navy, .09, .15, .12, .06, .55, (0, .1))
    shield = G.place(G.join([shield, G.place(G.jewel(.17, None, light=LIGHT), (0, -.20, .12), (0, -1, 0))]), p[0] - p[1] * .02, p[1] * .4 + (.6, 0, .05), size=.92)
    p = ground.hit((0, -1.6, 2.75), (0, -1, -.05))
    for q in (shield, G.mirror(shield), G.place(G.chest(.62, G.GOLD, navy, light=LIGHT), p[0] + (0, .05, 0), (0, -1, -.25))):
        solid, glow = G.split(q, LIGHT)
        b.put("Body", solid, studs=False)
        b.put("BodyGlow", glow, studs=False)
    b.spot("Belly", (0, -.3, 1.9), "Body")

    # ---- head, low, the horns forward
    P, K = np.array((0, -2.62, 3.72)), 1.42
    h = H.placed(P, K, (24, 0, 0))
    at = lambda *p: h((np.array([p], float), []))[0][0][0]                                                          # noqa: E731
    b.part("Head", "Body", "part", "nod", tuple(P + (0, .35, .0)))
    neck = loft([(0, .75, -.05), (0, .20, .02), (0, -.25, .04)], [(.62, .74), (.60, .64), (.46, .46)], 8)
    skull = hull([(.46, .30, .54), (.46, -.36, .58), (.60, .05, .22), (.54, -.50, .08), (.46, .30, -.40), (.40, -.55, -.30)], True)
    muzzle = hull([(.32, -.42, .44), (.25, -1.24, .22), (.36, -1.46, .08), (.40, -1.40, -.10), (.36, -1.36, -.26), (.40, -.55, -.32)], True)
    nose = hull([(.10, -1.34, .26), (.36, -1.28, .22), (.14, -1.60, .14), (.40, -1.50, .04), (.14, -1.58, -.12), (.38, -1.48, -.14)])
    brow = hull([(.10, -.60, .52), (.16, -.90, .46), (.58, -.60, .56), (.72, -.12, .66), (.64, -.42, .36), (.16, -.82, .32), (.42, -.10, .66)])
    cheek = hull([(.44, -.70, .0), (.70, -.24, .10), (.70, .10, -.22), (.54, -.50, -.40), (.40, -.35, -.14)])
    poll = hull([(.46, .22, .44), (.46, -.16, .56), (.30, .20, .80), (.30, -.10, .80)], True)
    head = F.skin(h(neck, skull, muzzle, poll, *both(nose, brow, cheek)), 520, .042, 1, True).paint(white)
    head.mark([window(at(0, -.9, .5), (0, .5, -.86), [(-.20, 1.05), (.20, 1.05), (.10, -.30), (0, -.62), (-.10, -.30)], up=(0, 1, 0), size=K, deep=.7)], NIGHT, False, least=.1)
    head.mark([window(at(0, -1.5, .0), (0, .92, .38), [(-.32, .22), (.32, .22), (.42, .0), (.34, -.30), (-.34, -.30), (-.42, .0)], size=K, deep=.40)], NIGHT, False, least=.05)
    head.mark([window(at(.25, -1.54, .02), (-.35, .90, .2), [(-.11, -.02), (-.02, .10), (.12, .08), (.10, -.08), (-.05, -.11)], size=K, deep=.4)], DEEP)
    H.eyes(b, head, at(.45, -.72, .22), (-.55, .83, .05), LIGHT, SHADE, DEEP, size=1.10, deep=.8)
    for s, tag in ((1, "L"), (-1, "R")):
        b.spot("Nose" + tag, at(.27 * s, -1.6, .0), "Head")
        e = hull([(.52, .02, .22), (.56, .24, .06), (1.10, .24, .10), (1.00, .36, -.14), (1.40, .40, -.20), (.86, .12, -.04)])
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(at(.55 * s, .12, .12)))
        b.put("Ear" + tag, F.bare(h(e if s > 0 else flip(e))).paint(white))
    b.part("HeadFace", "Head", "face")
    hinge = np.array((0, -.25, -.28))
    b.part("Jaw", "Head", "part", "snap", tuple(at(*hinge)))
    open_ = lambda *q: h(*[move(s, rot=(11, 0, 0), about=hinge) for s in q])                                        # noqa: E731
    jaw = F.skin(open_(hull([(.38, -.10, -.28), (.34, -.18, -.58), (.32, -1.28, -.32), (.28, -1.34, -.46), (.20, -1.1, -.62)], True)), 110, .04, 1, True).paint(white)
    b.put("Jaw", H.roof(jaw, (130, 40, 56), lambda c, n: n[2] > .75))
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", open_(*H.teeth((.07, -1.26, -.34), (.26, -1.10, -.33), 3, -.16, .07)), WHITE)
    ringed = Z.ring(at(0, -1.62, -.36), at(0, -1, .1) - at(0, 0, 0), .19 * K, .09 * K, .08 * K, 12)                   # the gold ring in its nose
    b.solid("HeadFace", [ringed], METAL)

    # ---- the horns: a lyre of ribbed gold; between them turns a star
    b.part("HornGlow", "Head", "glow", glow=LIGHT)
    path = [(.34, .06, .62), (.98, .16, .74), (1.62, -.02, 1.22), (1.78, -.34, 2.05), (1.46, -.50, 2.80), (1.02, -.36, 3.36)]
    horn_, thread = Z.ribbed(path, .34, 8, .36, 7, (0, 1, 0), side=(0, -1, 0))
    for m in (lambda q: q, flip):
        b.solid("Head", h(m(horn_)), lambda c, n: F.ramp([(0, BRONZE), (.30, GOLD), (.75, HONEY), (1, (255, 255, 240))], (c @ (at(0, 0, 1) - at(0, 0, 0)) / K ** 2 - (P @ (at(0, 0, 1) - at(0, 0, 0))) / K ** 2 - .4) / 2.9) * (1 + .16 * n[:, 2:]))
        b.solid("HornGlow", h(m(thread)), LIGHT)
        b.solid("Head", h(m(Z.ring(path[0], np.array(path[1]) - path[0], .30, .16, .12, 10))), Z.tone(DEEP, BLUE))
    mid = at(0, -.30, 2.05)
    b.part("Crown", "Head", "part", "spin", tuple(mid))
    b.part("CrownGlow", "Crown", "glow", glow=LIGHT)
    b.solid("CrownGlow", [gem(mid, (0, 1, 0), 8, .78, .30, .24), gem(mid, (1, 0, 0), 4, .60, .20, .20)], LIGHT)
    b.solid("Crown", [Z.ring(mid, (0, 1, 0), .92, .20, .16, 20), *[gem(mid + np.array((math.sin(a), 0, math.cos(a))) * 1.06, (0, 1, 0), 4, .24, .10, .12) for a in np.arange(8) * math.pi / 4]], METAL)
    b.spot("Star", mid, "Crown")

    # ---- a short crest of night on the neck, curls on the poll, a tail like a comet
    crown = [at(0, -.30, .74), at(.34, -.26, .70)]
    b.put("Head", W.fur(head, [crown, [at(0, .05, .84), at(.36, .05, .78)]], lambda p, n: np.array((np.sign(p[0]) * .4, -1, -.3)), .62, 2, LOCKS, "lock", seed=3, both=True, lift=1.2, thick=.55), studs=False)
    neckline = [(0, -2.05, 4.35), (0, -1.45, 4.98), (0, -.70, 5.0), (0, .15, 4.45)]
    b.put("Body", W.row(body, neckline, (0, 1, -.1), 6, 1.05, LOCKS, seed=5, lift=1.6, thick=.6, curl=.12)[0],
          W.row(body, [np.array(p) + (.22, 0, -.12) for p in neckline], (.7, .8, -.5), 5, .85, LOCKS, seed=6, both=True, lift=1.2, thick=.5)[0], studs=False)
    b.part("Tail", "Body", "part", "swish", (0, 2.45, 3.45))
    hair, _, end = W.tail([(0, 2.35, 3.45), (.05, 3.05, 3.55), (.30, 3.55, 2.9), (.50, 3.75, 2.1), (.65, 4.25, 1.35)], .42, [(0, NIGHT), (.55, NIGHT), (.75, BLUE), (1, (170, 215, 255))], "tuft")
    b.put("Tail", hair, studs=False)
    b.part("TailGlow", "Tail", "glow", glow=LIGHT)
    b.solid("TailGlow", [gem(end + (0, .05, -.05), (1, 0, 0), 4, .34, .11, .10)], LIGHT)
    b.spot("HoofFR", (-1.0, -1.9, .5), "ShinFR")
    b.spot("Horns", at(0, -.5, 3.2), "Head")
    return b
