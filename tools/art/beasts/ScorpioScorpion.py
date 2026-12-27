"""ScorpioScorpion (Celestial): the scorpion king. Two tails rise over its crown like the horns of a gate, each with a sting of red light; the red heart of
Scorpius burns under plates with star signs, and more of them hang in the air beside it.

MOVE: it opens both claws and lowers itself (0.0 to 0.4 s), the tails draw back (0.4 to 0.7 s), the left tail strikes forward over its head (0.7 to 0.9 s), the
right one after it (1.0 to 1.2 s), both claws snap shut (1.3 s), the tails rise again (to 2.0 s).
EFFECT: red light (255, 70, 64) runs up both tails from Heart into StingL and StingR (0.4 to 0.7 s); each strike cuts a red crescent through the air and leaves an
eight-pointed star of light on the ground before Mouth, which burns out in 0.6 s; the star signs at Sign flare up in turn."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, gem, horn, hull, loft, mix, window
from beasts import _gear as G
from beasts import _insect as I
from beasts import _s12_zodiac as Z

SHELL, HIGH, DARK, INK = (92, 70, 226), (158, 140, 255), (38, 32, 92), (18, 14, 48)
GOLD, HONEY, BRONZE = (255, 196, 84), (255, 234, 160), (160, 84, 40)
RED = (255, 62, 60)
METAL = Z.tone(BRONZE, HONEY, .42, .60)
PLATE = Z.tone(DARK, HIGH, .52, .62)
NIGHT = Z.tone(INK, (60, 48, 140), .30, .60)
BLADE = [(0, DARK), (.45, (112, 84, 226)), (1, (236, 220, 255))]
# our own star signs (G.SIGNS) and the figure of Scorpius: three stars for the claws, apart from them the red heart and the tail that hooks round; never letters of a real alphabet
FIGURE = [[(-.38, .10), (-.32, .34), (-.10, .48)], [(-.10, .16), (.0, -.08), (.02, -.34), (.18, -.48), (.36, -.40), (.36, -.18)]]


def sign(at, look, name, size, up=(0, 0, 1), thick=.035):
    """a star sign of light that stands out of a plate; size = its height"""
    r, u = Z.plane(-np.array(look, float), up)
    d, out = Z.unit(look), []
    place = lambda x, y: np.array(at, float) + (r * x + u * y) * size                                            # noqa: E731
    for line in FIGURE if name == "scorpius" else G.SIGNS[name]:
        for a, z in zip(line, line[1:]):
            p, q = place(*a), place(*z)
            out.append(loft([p - (q - p) * .05, q + (q - p) * .05], [(size * (.035 if name == "scorpius" else .055), thick)] * 2, 4, d, .5))
        if name == "scorpius":
            out += [gem(place(*s) + d * .02, d, 4, size * (.17 if s == (-.10, .16) else .10), size * .035, .05) for s in line]
    return out


def segment(a, z, r, up, flat=.86, spine=0.0):
    """one ring of a tail: swells in the middle, a raised back plate -> (the ring, its plate, a blade or None)"""
    a, z, up = (np.array(p, float) for p in (a, z, up))
    d = Z.unit(z - a)
    up = Z.unit(up - d * (up @ d))
    s, n = np.cross(d, up), np.linalg.norm(z - a)
    ring = loft([a - d * n * .06, a + d * n * .18, a + d * n * .74, z + d * n * .04], [(r * .72, r * .72 * flat), (r, r * flat), (r * 1.02, r * 1.04 * flat), (r * .74, r * .74 * flat)], 7, up)
    back = hull([a + d * n * t + s * x * r + up * y * r * flat for t, x, y in ((.02, -.74, .55), (.02, .74, .55), (.10, -.52, 1.06), (.10, .52, 1.06), (.86, -.80, .55), (.86, .80, .55), (.92, -.46, 1.16), (.92, .46, 1.16), (1.08, 0, 1.30), (.5, 0, 1.24))])
    blade = G.fin(a + d * n * .60 + up * r * flat * 1.0, up + d * .75, d, r * 1.9 * spine, r * .62 * spine, BLADE, edge=(255, 214, 110)) if spine else None
    return ring, back, blade


def tail(b, tag, s):
    """seven rings that rise over the back and hang their sting before the face"""
    m = (lambda q: q) if s > 0 else flip
    line = curve([(.40, 2.05, 1.75), (.95, 3.05, 2.55), (1.45, 3.30, 4.05), (1.62, 2.70, 5.55), (1.50, 1.35, 6.62), (1.28, -.15, 6.80), (1.12, -1.15, 6.10)], 8)
    r = np.linspace(.56, .36, 9)
    cut = 4
    b.part("Tail" + tag, "Body", "part", "wave", (.40 * s, 2.05, 1.75))
    b.part("Tail" + tag + "2", "Tail" + tag, "part", "wave", tuple(line[cut] * (s, 1, 1)))
    b.part("Tail" + tag + "Glow", "Tail" + tag, "glow", glow=RED)
    b.part("Tail" + tag + "2Glow", "Tail" + tag + "2", "glow", glow=RED)
    for i in range(8):
        part = "Tail" + tag + ("" if i < cut else "2")
        a, z = line[i], line[i + 1]
        d = Z.unit(z - a)
        up = np.cross((1, 0, 0), d) * -1                    # the back of the tail looks outward from its curl
        up = up if up @ (a - np.array((1.2, .6, 3.6))) > 0 else -up
        ring, back, blade = segment(a, z, r[i], up, spine=(.95, .75, 1.15, .8, 1.05, .7, .9, .6)[i])
        b.put(part, F.bare([m(ring)]).paint(NIGHT))
        b.solid(part, [m(back)], PLATE)
        b.put(part, blade if s > 0 else G.mirror(blade), studs=False)
        b.solid(part + "Glow", [m(loft([a - d * .10, a + d * .05], [(r[i] * .80, r[i] * .70)] * 2, 7, up))], RED)          # red light in every joint
        # the stars of Scorpius climb along the tail, one on every ring, joined by a line
        side = np.cross(d, up)
        side = side if side[0] > 0 else -side
        o = (a + z) / 2 + side * r[i] * 1.03
        b.solid(part + "Glow", [m(gem(o, side, 4, r[i] * (.50 if i % 3 else .72), r[i] * .20, .07)), m(loft([a + side * r[i] * .92, o, z + side * r[i] * .88], [(.03, .03)] * 3, 4, side, 0))], RED)
    # the sting: a bulb in a gold crown, a hooked blade of light
    e, d = line[-1], Z.unit(line[-1] - line[-2])
    part = "Tail" + tag + "2"
    down = Z.unit(d + (0, -.25, -.55))
    b.solid(part, [m(loft([e - d * .10, e + down * .24, e + down * .62, e + down * .95], [.30, .56, .52, .22], 8, (1, 0, 0)))], PLATE)
    b.solid(part, [m(I.band(e + down * .10, down, .47, .14, .10, 8))], METAL)
    for a in range(4):
        t = a * math.pi / 2 + .78
        x, y = Z.plane(down, (1, 0, 0))
        o = x * math.cos(t) + y * math.sin(t)
        b.solid(part, [m(hull([e + down * q + o * w + np.cross(down, o) * k for q, w, k in ((.10, .52, -.16), (.10, .52, .16), (.10, .40, 0), (.50, .66, -.12), (.50, .66, .12), (.88, .50, 0), (.60, .46, 0))]))], METAL)
    tip = e + down * .80
    b.solid(part + "Glow", [m(horn([tip, tip + down * .55 + (0, .10, 0), tip + down * 1.05 + (0, -.12, 0), tip + down * 1.35 + (0, -.62, .05)], .27, 5, 6, up=(1, 0, 0), flat=.75, full=.5))], RED)
    b.spot("Sting" + tag, (tip + down * 1.3) * (s, 1, 1), part)


def claw(b, tag, s, reach):
    """an arm in armour with a pincer as large as the head: two blades with teeth, red light in the joint"""
    m = (lambda q: q) if s > 0 else flip
    sh, el, wr = np.array((.92, -1.25, 1.35)), np.array((2.35, -1.85, 1.95)), np.array((2.15, -3.05, 1.50)) + reach
    b.part("Arm" + tag, "Body", "part", "snap", tuple(sh * (s, 1, 1)))
    b.part("Arm" + tag + "Glow", "Arm" + tag, "glow", glow=RED)
    n = "Arm" + tag
    b.solid(n, [m(loft([sh, sh * .6 + el * .4, el], [.34, .42, .32], 7)), m(I.ball(el, .40)), m(loft([el, el * .5 + wr * .5, wr], [.32, .44, .34], 7))], NIGHT)
    for a, z, q in ((sh, el, .50), (el, wr, .52)):
        d = Z.unit(z - a)
        up = Z.unit(np.array((0, 0, 1.0)) - d * d[2])
        t = np.cross(d, up)
        k = np.linalg.norm(z - a)
        b.solid(n, [m(hull([a + d * k * f + t * x * q + up * y * q for f, x, y in ((.14, -.9, .35), (.14, .9, .35), (.20, 0, 1.1), (.86, -1, .30), (.86, 1, .30), (.92, -.4, 1.05), (.92, .4, 1.05), (1.04, 0, .7))]))], PLATE)
        b.solid(n, [m(I.thorn(a + d * k * .45 + up * q * .8, a + d * k * .85 + up * q * 1.9, d, .26))], METAL)
    d = Z.unit(np.array((-.30, -1, .02)))
    t = np.array((d[1], -d[0], 0)) * -1                      # towards the outside
    t = t if t[0] > 0 else -t
    up = np.array((0, 0, 1.0))
    at = lambda f, x, y: wr + d * f + t * x + up * y                                                             # noqa: E731
    b.put(n, F.bare([m(hull([at(f, x, y) for f, x, y in ((-.12, -.30, -.28), (-.12, .30, -.28), (-.12, -.30, .30), (-.12, .30, .30), (.55, -.62, -.40), (.55, .72, -.40), (.50, -.52, .52), (.50, .62, .52), (1.10, -.50, -.30), (1.10, .60, -.30), (1.05, -.40, .36), (1.05, .46, .36))]))]).paint(PLATE))
    b.solid(n, [m(q) for q in Z.stone(at(.55, .08, .50), (0, -.15, 1), .24)[0]], METAL)
    b.solid(n + "Glow", [m(q) for q in Z.stone(at(.55, .08, .50), (0, -.15, 1), .24)[1]] + [m(loft([at(.92, .05, -.02), at(1.25, .05, .0)], [(.42, .24), (.30, .16)], 6))], RED)
    for x, bow, big in ((.44, .55, 1.0), (-.36, -.42, .86)):         # the outer and the inner blade
        path = [at(.85, x, .02), at(1.45, x + bow * .75, .06), at(2.10, x + bow * .55, .04), at(2.62, x * .16, 0)]
        b.solid(n, [m(horn(path, .36 * big, 6, 6, up=(0, 0, 1), flat=1.05, full=.62))], PLATE)
        c = curve(path, 8)
        inner = -np.sign(x)
        b.solid(n, [m(I.band(c[2], c[3] - c[1], .37 * big, .15, .07, 8))], METAL)
        b.solid(n, [m(hull([c[i] + d * .13 + t * inner * .10 + (0, 0, .09), c[i] - d * .13 + t * inner * .10 + (0, 0, .09), c[i] + d * .13 + t * inner * .10 - (0, 0, .09), c[i] - d * .13 + t * inner * .10 - (0, 0, .09), c[i] + t * inner * (.44 - .05 * i) + d * .06])) for i in (2, 3, 4, 5)], METAL)
        b.solid(n, [m(I.thorn(c[3] - t * inner * .22, c[4] - t * inner * .72, d, .20))], METAL)


def build():
    b = F.Beast("ScorpioScorpion", "Celestial", 7.6, 9.5)
    b.part("Body", None, "part", "breathe", (0, .3, 1.5))
    b.part("BodyGlow", "Body", "glow", glow=RED)

    # ---- body: six overlapping plates over a belly of ink, light between them
    core = F.skin([loft([(0, -1.55, 1.45), (0, -.9, 1.42), (0, 0, 1.45), (0, 1.0, 1.55), (0, 2.0, 1.65), (0, 2.5, 1.72)], [(.86, .46, .5), (1.12, .60, .62), (1.20, .66, .62), (1.10, .62, .56), (.80, .50, .46), (.5, .34, .34)], 9)], 260, .06, 1, True)
    b.put("Body", core.paint(NIGHT))
    b.solid("BodyGlow", [loft([(0, -1.0, 1.70), (0, 0, 1.76), (0, 1.2, 1.84), (0, 2.1, 1.86)], [(.86, .42), (.98, .48), (.88, .42), (.58, .32)], 8)], RED)
    rows = [(-1.62, 1.20, .96), (-.92, 1.36, 1.10), (-.20, 1.42, 1.18), (.52, 1.36, 1.16), (1.22, 1.16, 1.04), (1.86, .88, .86)]
    for i, (y, w, h) in enumerate(rows):
        z0, long = 1.52 + .05 * i, .60
        pts = lambda a, x, q: (x * w, y + a, z0 + q * h)                                                         # noqa: E731
        b.solid("Body", [hull([pts(*p) for x in (1, -1) for p in ((0, x * 1.02, -.10), (0, x * .82, .46), (0, x * .34, .82), (long, x * 1.10, -.06), (long, x * .92, .52), (long * .96, x * .38, .96), (long * 1.22, x * .16, 1.04), (.10, 0, .92))])], PLATE)
        b.solid("Body", [hull([pts(*p) for x in (1, -1) for p in ((long * .80, x * 1.13, -.05), (long * .80, x * .95, .52), (long * .76, x * .40, .99), (long * 1.02, x * 1.15, -.03), (long * 1.02, x * .97, .56), (long * 1.0, x * .40, 1.02))])], METAL)
        b.solid("Body", both(I.thorn(pts(.30, .96, .30), pts(.62, 1.42 - .03 * i, .52), (0, 1, 0), .20)), METAL)
        if i in (2, 3, 4):
            f = G.fin(pts(.30, .36, .86), (.18, .55, 1), (0, 1, 0), (.62, .86, .54)[i - 2], .24, BLADE, edge=(255, 214, 110))
            b.put("Body", f, G.mirror(f), studs=False)
        if i in (1, 3, 4):
            for s in (1, -1):
                b.solid("BodyGlow", [q if s > 0 else flip(q) for q in sign(pts(.34, .66, .80), (.62, 0, .80), {1: "moon", 3: "star", 4: "drop"}[i], .44, up=(0, -1, 0))], RED)
    # the red heart: Antares, set into the second plate
    gold, gems = Z.stone((0, -.02, 2.72), (0, -.30, 1), .40, points=8)
    b.solid("Body", gold, METAL)
    b.solid("BodyGlow", gems, RED)
    b.spot("Heart", (0, -.1, 2.9), "Body")

    # ---- legs: four pairs in armour, wide on the ground
    for tag, up, hip, knee, foot, big in (("F", None, (.98, -.80, 1.35), (2.05, -1.05, 2.30), (2.85, -1.55, 0), .25), ("H", None, (.88, 1.35, 1.45), (1.80, 2.15, 2.30), (2.45, 3.05, 0), .25),
                                          ("M", "F", (1.08, -.10, 1.35), (2.35, .05, 2.42), (3.25, .10, 0), .26),
("N", "H", (1.02, .65, 1.40), (2.20, 1.10, 2.38), (3.05, 1.55, 0), .26)):
        for s, side in ((1, "L"), (-1, "R")):
            h, k, f = (tuple(np.array(p) * (s, 1, 1)) for p in (hip, knee, foot))
            if up:                                          # the walk only knows F and H: the two middle pairs step with them
                b.part("Leg" + tag + side, "Leg" + up + side, "part", "leg", h)
                b.part("Shin" + tag + side, "Leg" + tag + side, "part", "shin", k)
            I.leg(b, tag + side, h, k, f, big, NIGHT, PLATE, METAL, 2, not up)

    # ---- head: a wedge of plate, a crown of three blades, fangs under burning eyes
    P = np.array((0, -1.55, 1.72))
    b.part("Head", "Body", "part", "nod", tuple(P + (0, .2, 0)))
    b.part("HeadFace", "Head", "face")
    head = F.skin([F.move(q, P) for q in (hull([(.62, .30, .42), (.70, .25, -.20), (.60, -.60, .38), (.78, -.45, .0), (.50, -.95, .10), (.42, -.90, -.30), (.56, -.10, -.42)], True),
                                         hull([(.20, -.20, .70), (.66, -.30, .56), (.80, -.60, .52), (.30, -1.05, .30), (.12, -1.02, .24), (.16, -.60, .60)], True),
                                         *both(hull([(.46, -.55, -.05), (.92, -.38, .16), (.96, -.05, -.10), (.70, -.75, -.22), (.50, -.4, -.36)])))], 300, .045, 1, True).paint(PLATE)
    look = np.array((-.40, .90, -.10))
    eye = P + (.44, -.90, .18)
    head.mark([window(eye, look, [(-.34, -.10), (-.20, .14), (.34, .28), (.38, .02), (.05, -.20)], deep=.8, size=1.1)], INK)
    b.part("HeadGlow", "Head", "glow", glow=RED)
    burn = head.inlay([window(eye, look, [(-.24, -.06), (-.13, .06), (.25, .18), (.26, .04), (.02, -.10)], deep=.8, size=1.1)], RED, .04)
    small = head.inlay([window(eye + (.10, 0, .0), look, [(-.02, -.18), (.08, -.14), (.06, -.24)], deep=.8, size=1.1), window(eye + (.10, 0, .0), look, [(.14, -.13), (.25, -.08), (.20, -.20)], deep=.8, size=1.1)], RED, .04)
    b.put("HeadGlow", burn, small)
    b.put("Head", head)
    for s in "LR":
        b.lid(s, burn, DARK)
    o = lambda *q: tuple(P + q)                                                                                  # noqa: E731
    for path, r in (([o(0, -.52, .62), o(0, -.62, 1.10), o(0, -.42, 1.75)], .19), ([o(.42, -.36, .58), o(.60, -.42, 1.02), o(.58, -.20, 1.52)], .16), ([o(.74, -.24, .44), o(1.04, -.24, .74), o(1.12, .02, 1.14)], .13)):
        spike, _ = Z.ribbed(path, r, 3, .55, 6, (0, 1, 0), power=.8)
        b.solid("Head", [spike] if path[0][0] == 0 else both(spike), METAL)
    b.solid("Head", [loft([o(-.80, -.30, .46), o(-.42, -.58, .60), o(0, -.72, .66), o(.42, -.58, .60), o(.80, -.30, .46)], [(.09, .10)] * 5, 6)], METAL)
    gold, gems = Z.stone(o(0, -.86, .50), (0, -.8, .55), .15, points=4)
    b.solid("Head", gold, METAL)
    b.solid("HeadGlow", gems, RED)
    # mandibles, one part that snaps
    b.part("Jaw", "Head", "part", "snap", o(0, -.70, -.12))
    b.solid("Jaw", both(horn([o(.34, -.78, -.10), o(.58, -1.18, -.12), o(.46, -1.55, -.26), o(.14, -1.72, -.42)], .19, 6, 6, up=(0, 0, 1), full=.6)), METAL)
    b.solid("Jaw", both(horn([o(.18, -.80, -.24), o(.26, -1.08, -.40), o(.14, -1.22, -.66)], .13, 5, 4, up=(0, 1, 0), full=.55)), lambda c, n: mix((230, 220, 255), (255, 255, 255), n[:, 2]))
    b.spot("Mouth", o(0, -1.6, -.2), "Head")

    for tag, s in (("L", 1), ("R", -1)):
        tail(b, tag, s)
        claw(b, tag, s, np.array((.18, .10, .30)) if s > 0 else np.array((0, -.25, 0)))

    # ---- plates with star signs that float beside the tails
    for i, (x, y, z, q, tilt) in enumerate(((2.55, .9, 4.35, .50, .25), (-2.62, .6, 4.75, .46, -.25), (0, 1.9, 5.05, .70, 0))):
        n = "Sign%d" % (i + 1)
        b.part(n, "Body", "part", "float", (x, y, z))
        b.part(n + "Glow", n, "glow", glow=RED)
        look = Z.unit((tilt * 1.2, -1, .12))
        r, u = Z.plane(-look)
        slab = lambda k, d: [np.array((x, y, z)) + (r * a * .72 + u * c) * q * k + look * e for a, c in ((-1, .62), (-.62, 1.12), (.70, 1.0), (1, .5), (.86, -.8), (.2, -1.2), (-.8, -.86)) for e in d]    # noqa: E731
        b.solid(n, [hull(slab(1.0, (-.09, .06)))], METAL)
        b.solid(n, [hull(slab(.80, (-.13, .10)))], NIGHT)
        b.solid(n + "Glow", sign(np.array((x, y, z)) + look * .11, look, ("moon", "eye", "scorpius")[i], q * 1.45) + sign(np.array((x, y, z)) - look * .14, -look, ("moon", "eye", "scorpius")[i], q * 1.45), RED)
    b.spot("Sign", (0, 1.9, 5.05), "Sign3")
    return b
