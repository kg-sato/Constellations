"""StarclawCrab (Divine): a crab that carries a besieged castle and holds its own shield. Its left claw has grown into a star of five points as large as the
keep; stars in rings of light burn on the shell, light stands in every window.

MOVE: it lowers its body, the star claw covers its face (0.0 to 0.5 s), it clacks twice, the whole claw jerks (0.6 and 0.9 s), then it throws the claw up and
rises on its legs (1.1 to 1.4 s), holds it over the towers (to 1.8 s) and sinks back (to 2.3 s).
EFFECT: each clack sends a ring of cyan (120, 240, 255) from StarClaw; at the throw a five-pointed star of light as large as the claw shoots up out of StarClaw,
spins, and bursts over Beacon into eight small stars that fall as sparks; the windows of the castle flash one after the other."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _insect as I  # noqa: E402
import _s12_zodiac as Z  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, curve, flip, gem, hull, loft, mix, move, window  # noqa: E402

CORAL, BRIGHT, WINE, INK = (236, 44, 44), (255, 104, 72), (150, 16, 46), (64, 10, 36)
STONE, PALE, SHADE = (246, 214, 186), (255, 244, 226), (186, 142, 140)
LIGHT = (90, 236, 255)
SHELL = Z.tone(WINE, BRIGHT, .55, .55)
DEEP = Z.tone(INK, CORAL, .40, .55)
ROCK = Z.tone(SHADE, PALE, .62, .50)
ROOF = Z.tone((116, 22, 52), (232, 66, 72), .50, .70)
BONE = [(0, WINE), (.35, (236, 170, 140)), (1, PALE)]


def box(at, half, rot=(0, 0, 0), slim=1.0):
    """a block; slim < 1 = its top is smaller"""
    x, y, z = half
    return move(hull([(a * x * (slim if c > 0 else 1), d * y * (slim if c > 0 else 1), c * z) for a in (-1, 1) for d in (-1, 1) for c in (-1, 1)]), at, rot)


def tower(b, x, y, z, r, high, roof=0.0, n=8, turn=0.0, windows=(0,)):
    """a round tower: a sloping foot, a shaft with single stones, a gallery on corbels with battlements, perhaps a roof with a star on it"""
    at = lambda q, a, h: np.array((x + math.sin(a) * q, y - math.cos(a) * q, z + h))                               # noqa: E731
    b.solid("Body", [loft([(x, y, z - .5), (x, y, z + .10 * high), (x, y, z + .22 * high), (x, y, z + high)], [r * 1.25, r * 1.18, r * .96, r * .90], n, (0, 1, 0))], ROCK)
    b.solid("Body", [loft([(x, y, z + high - .02), (x, y, z + high + .14), (x, y, z + high + .32)], [r * .92, r * 1.22, r * 1.22], n, (0, 1, 0))], Z.tone((168, 120, 124), STONE, .55, .5))
    for k in range(n // 2 + 1):
        a = turn + 2 * math.pi * k / (n // 2 + 1)
        b.solid("Body", [box(at(r * 1.08, a, high + .42), (r * .26, r * .17, .13), (0, 0, math.degrees(a)), .9)], ROCK)
    rnd = np.random.default_rng(int(abs(x * 71 + y * 37) + 3))
    for k in range(6):                                      # single stones that stand out of the wall
        a, h = turn + rnd.uniform(-2.0, 2.0) + (3.1 if k > 3 else 0), high * rnd.uniform(.28, .92)
        b.solid("Body", [box(at(r * .92, a, h), (r * .24, r * .10, .075), (0, 0, math.degrees(a)))], Z.tone((190, 146, 140), (255, 236, 210), .5, .5))
    for a in windows:
        b.solid("Body", [box(at(r * .90, a, high * .62), (r * .30, r * .14, high * .17), (0, 0, math.degrees(a)), .75)], Z.tone((110, 50, 66), (170, 90, 90)))
        b.solid("BodyGlow", [box(at(r * .97, a, high * .62), (r * .17, r * .13, high * .12), (0, 0, math.degrees(a)), .6)], LIGHT)
    if roof:
        t = z + high + .30
        b.solid("Body", [loft([(x, y, t), (x, y, t + .08), (x, y, t + roof * .45), (x, y, t + roof)], [r * 1.02, r * 1.08, r * .56, 0], n, (0, 1, 0), 0)], ROOF)
        b.solid("BodyGlow", [gem((x, y, t + roof + .12), (0, -1, 0), 4, .24, .08, .07)], LIGHT)


def sign(ground, at, look, size, two):
    """a four-pointed star in a ring of eight short dashes, laid on the shell; two = also on the other side"""
    r, u = Z.plane(look)
    spot = lambda x, y: ground.hit(np.array(at) + (r * x + u * y) * size - Z.unit(look) * 3, look)                 # noqa: E731
    dashes = [[spot(.80 * math.sin(a + d), .80 * math.cos(a + d)) for d in (-.17, 0, .17)] for a in np.radians(np.arange(8) * 45 + 22.5)]
    out = [loft([p + n * .035 for p, n in g], [(.045, .035)] * 3, 4, sum(n for _, n in g), 0) for g in dashes if all(g)]
    p, n = spot(0, 0)
    out.append(gem(p + n * .035, n * .6 - Z.unit(look) * .4, 4, .54 * size, .18 * size, .12))
    return both(*out) if two else out


def starclaw(b):
    """the great claw: the two upper points of the star are its blades"""
    sh, el, wr = np.array((1.75, -1.05, 1.95)), np.array((3.05, -1.75, 1.75)), np.array((3.05, -2.25, 2.75))
    b.part("ArmL", "Body", "part", "snap", tuple(sh))
    b.part("ArmLGlow", "ArmL", "glow", glow=LIGHT)
    b.solid("ArmL", [loft([sh - (.2, 0, 0), sh * .5 + el * .5, el], [.46, .54, .42], 8), I.ball(el, .50), loft([el, el * .5 + wr * .5, wr + (0, 0, .3)], [.40, .52, .50], 8, (0, 1, 0))], DEEP)
    for a, z, q in ((sh, el, .62), (el, wr, .60)):
        d = Z.unit(z - a)
        out = Z.unit(np.array((.3, -1, .5)) - d * (d @ np.array((.3, -1, .5))))
        t, k = np.cross(d, out), np.linalg.norm(z - a)
        b.solid("ArmL", [hull([a + d * k * f + t * x * q + out * y * q for f, x, y in ((.10, -.9, .3), (.10, .9, .3), (.16, 0, 1.1), (.84, -1, .3), (.84, 1, .3), (.92, -.4, 1.1), (.92, .4, 1.1), (1.05, 0, .7))])], SHELL)
    c, look = np.array((3.12, -2.45, 4.35)), Z.unit((-.12, -1, .06))
    r, u = Z.plane(-look)
    p = lambda a, q, y: c + (r * math.sin(a) + u * math.cos(a)) * q + look * y                                    # noqa: E731
    rad = math.radians
    for z_ in (.10, .44):                                   # two rings of bone round the wrist
        b.solid("ArmL", [I.band(wr + (0, -.12, z_), (0, 0, 1), .76, .16, .08, 8)], Z.tone(SHADE, PALE, .7))
    b.solid("ArmLGlow", [I.band(wr + (0, -.12, .27), (0, 0, 1), .72, .14, .06, 8)], LIGHT)
    # the palm: a thick five-sided shield, and the points that grow out of it
    b.solid("ArmL", [hull([p(rad(72 * i + 36), q, y) for i in range(5) for q, y in ((1.02, -.34), (1.06, .10), (.74, .42))])], SHELL)
    for ang, long, wide in ((108, 1.95, .52), (-108, 1.95, .52)):
        a = rad(ang)
        b.solid("ArmL", [hull([p(a - wide, 1.02, y) for y in (-.30, .10)] + [p(a + wide, 1.02, y) for y in (-.30, .10)] + [p(a, .80, .46), p(a, 1.5, .28), p(a, 1.5, -.24), p(a, long, .02)])], SHELL)
        b.solid("ArmL", [hull([p(a - .16, 1.46, y) for y in (-.26, .26)] + [p(a + .16, 1.46, y) for y in (-.26, .26)] + [p(a, long + .16, 0), p(a, 1.38, .34)])], Z.tone(SHADE, PALE, .7))
    b.solid("ArmL", [hull([p(rad(180) + x, q, y) for x in (-.42, .42) for q, y in ((.9, -.30), (.9, .24))] + [p(rad(180) + x, 1.7, y) for x in (-.2, .2) for y in (-.3, .3)])], SHELL)
    for s in (1, -1):                                       # two blades that bow outwards and meet again: the upper points
        path = [p(rad(36 * s), .70, .02), p(rad(40 * s), 1.40, .05), p(rad(29 * s), 2.10, .04), p(rad(11 * s), 2.62, .0)]
        b.solid("ArmL", [F.horn(path, .58, 7, 6, up=look, flat=.72, full=.62)], SHELL)
        line = curve(path, 8)
        inner = r * -s
        for i in (2, 3, 4, 5, 6):                           # teeth on the cutting edge
            o = line[i] + inner * (.36 - .045 * i)
            b.solid("ArmL", [hull([o + u * z * .17 + look * y * .14 - inner * .12 for z in (-1, 1) for y in (-1, 1)] + [o + inner * (.30 - .02 * i) + u * .08])], Z.tone(SHADE, PALE, .7))
        b.put("ArmL", G.fin(line[3] - inner * .38, u * .35 - inner, u, .62, .34, BONE), studs=False)
        b.solid("ArmLGlow", [loft([line[i] + look * (.40 - .035 * i) for i in (1, 2, 3, 4, 5, 6)], [(.05, .06)] * 6, 4, look, 0)], LIGHT)
    # the light in it: a star in a star
    b.solid("ArmL", [gem(p(0, 0, .34), look, 5, .92, .46, .22)], Z.tone((190, 110, 90), PALE, .6))
    b.solid("ArmLGlow", [gem(p(0, 0, .44), look, 5, .74, .32, .24), gem(p(0, 0, -.36), -look, 5, .70, .30, .16)], LIGHT)
    for i in range(5):
        b.put("ArmL", G.place(G.rivet(.10, BONE), p(rad(72 * i + 36), .84, .36), look), studs=False)
    b.spot("StarClaw", p(0, 0, .6), "ArmL")


def lance(b):
    """the other claw: long, low and jagged"""
    sh, el, wr = np.array((-1.72, -1.10, 1.80)), np.array((-2.75, -1.95, 1.95)), np.array((-2.30, -2.95, 1.45))
    b.part("ArmR", "Body", "part", "snap", tuple(sh))
    b.part("ArmRGlow", "ArmR", "glow", glow=LIGHT)
    b.solid("ArmR", [loft([sh + (.2, 0, 0), sh * .5 + el * .5, el], [.38, .44, .34], 7), I.ball(el, .42), loft([el, el * .5 + wr * .5, wr], [.34, .46, .38], 7)], DEEP)
    for a, z, q in ((sh, el, .52), (el, wr, .54)):
        d = Z.unit(z - a)
        out = Z.unit(np.array((0, 0, 1.0)) - d * d[2])
        t, k = np.cross(d, out), np.linalg.norm(z - a)
        b.solid("ArmR", [hull([a + d * k * f + t * x * q + out * y * q for f, x, y in ((.10, -.9, .3), (.10, .9, .3), (.16, 0, 1.1), (.84, -1, .3), (.84, 1, .3), (.92, -.4, 1.1), (.92, .4, 1.1), (1.05, 0, .7))])], SHELL)
        b.put("ArmR", G.fin(a + d * k * .55 + out * q * .95, out + d * .8, d, .55, .26, BONE), studs=False)
    d = Z.unit((.34, -1, -.04))
    t, up = Z.unit(np.cross(d, (0, 0, 1))), np.array((0, 0, 1.0))
    at = lambda f, x, y: wr + d * f + t * x + up * y                                                              # noqa: E731
    b.solid("ArmR", [hull([at(f, x, y) for f, x, y in ((-.1, -.3, -.26), (-.1, .3, -.26), (-.1, -.3, .3), (-.1, .3, .3), (.5, -.44, -.46), (.5, .44, -.46), (.45, -.38, .62), (.45, .38, .62), (1.0, -.3, -.30), (1.0, .3, -.30), (.95, -.26, .52), (.95, .26, .52))])], SHELL)
    for z, bow, big in ((.36, .34, 1.0), (-.16, -.30, .78)):
        path = [at(.80, 0, z), at(1.40, 0, z + bow), at(2.0, 0, z + bow * .8), at(2.55, 0, z * .3)]
        b.solid("ArmR", [F.horn(path, .32 * big, 6, 5, up=t, flat=1.1, full=.6)], SHELL)
        line = curve(path, 8)
        for i in (2, 3, 4, 5):
            o = line[i] - up * np.sign(bow) * (.20 - .02 * i)
            b.solid("ArmR", [hull([o + d * e * .13 + t * y * .11 + up * np.sign(bow) * .1 for e in (-1, 1) for y in (-1, 1)] + [o - up * np.sign(bow) * .24 - d * .05])], Z.tone(SHADE, PALE, .7))
    b.solid("ArmRGlow", [loft([at(.9, 0, .10), at(1.25, 0, .08)], [(.16, .20), (.10, .10)], 6, t)], LIGHT)
    b.put("ArmR", G.strap(F.bare([loft([el, wr], [.52, .46], 8)]), el * .35 + wr * .65, wr - el, .24, [(0, INK), (1, (110, 40, 60))], [(0, SHADE), (1, PALE)]), studs=False)


def build():
    b = F.Beast("StarclawCrab", "Divine", 7.8, 8.5)
    b.part("Body", None, "part", "breathe", (0, .1, 1.9))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)

    # ---- the shell: wide, with a swept edge of blades, rising to a rock
    shell = F.skin([hull([(1.10, -1.55, 2.10), (2.10, -.70, 2.05), (2.25, .15, 1.95), (1.60, 1.35, 1.85), (.70, 1.80, 1.75), (.60, -1.72, 2.10), (1.40, -.80, 2.85), (1.55, .20, 2.85), (1.10, 1.05, 2.65),
                          (.50, -1.15, 2.80), (1.30, -1.10, 1.35), (1.50, .30, 1.15), (.95, 1.35, 1.20), (.50, -1.30, 1.20)], True),
                    *both(blob((1.15, -.85, 2.35), (.72, .62, .60)), blob((1.10, .55, 2.40), (.80, .70, .62)))], 420, .06, 1, True).paint(SHELL)
    shell.paint(lambda c, n: np.where((c[:, 2] < 1.85)[:, None], DEEP(c, n), SHELL(c, n)))
    b.put("Body", shell)
    ground = Z.Ground(shell)
    edge = [((.98, -1.62, 2.05), (.35, -1, .10), .46), ((1.62, -1.25, 2.05), (.75, -.85, .15), .60), ((2.10, -.62, 2.02), (1, -.45, .18), .92), ((2.28, .10, 1.96), (1, .05, .20), .66),
            ((2.00, .74, 1.90), (1, .45, .18), .82), ((1.55, 1.36, 1.84), (.75, .95, .14), .56), ((.85, 1.72, 1.80), (.40, 1, .12), .66)]
    for p, w, q in edge:
        f = G.fin(p, w, (0, 0, -1), q, q * .42, BONE, thick=.42)
        b.put("Body", f, G.mirror(f), studs=False)
    rim = [p for p, _, _ in edge]
    b.solid("Body", both(loft([np.array(p) * (1.01, 1.01, 1) for p in rim], [(.13, .11)] * len(rim), 6, (0, 0, 1))), ROCK)
    # a star sign on both slopes of the shell and behind the castle
    for at_, look_, q, two in (((1.50, -.62, 2.45), (-.62, .42, -.66), .62, True), ((0, 1.60, 2.20), (0, -.62, -.78), .62, False)):
        b.solid("BodyGlow", sign(ground, at_, look_, q, two), LIGHT)
    b.put("Body", G.barnacles(shell, [(1.95, .75, 2.2), (-1.85, -.35, 2.4), (.95, 1.55, 2.1), (-1.25, 1.45, 2.2)], .20, [(0, SHADE), (1, PALE)], WINE, 4), studs=False)

    # ---- the castle: a wall with a gate, four towers, a keep
    z0, wx, wy = 2.70, 1.12, .98
    b.solid("Body", [hull([(x * wx * k, y * wy * k + .12, z) for x in (-1, 1) for y in (-1, 1) for k, z in ((1.16, z0 - .45), (1.0, z0 + .18), (.98, z0 + .72))])], ROCK)
    for t in np.linspace(-.62, .62, 4):
        for y in (-1, 1):
            b.solid("Body", [box((t * wx, y * wy * .96 + .12, z0 + .82), (.115, .10, .13), slim=.9)], ROCK)
            b.solid("Body", [box((y * wx * .96, t * wy + .12, z0 + .82), (.10, .115, .13), slim=.9)], ROCK)
    for i, (x, y, z) in enumerate(((.62, -1, .42), (-.70, -1, .30), (.40, -1, .10), (-.46, -1, .54), (1, .30, .40), (1, -.25, .16), (-1, .25, .20), (-1, -.30, .46), (.3, 1, .4), (-.4, 1, .2))):
        along = abs(y) == 1
        b.solid("Body", [box((x * wx * (1 if along else 1.0), y * wy * 1.0 + .12, z0 + z), (.15, .05, .075) if along else (.05, .15, .075))], Z.tone((190, 146, 140), (255, 236, 210), .5, .5))
    tower(b, 1.10, -.82, z0 - .05, .40, 1.05, .85, windows=(.5,))
    tower(b, -1.10, -.82, z0 - .05, .40, 1.05, .85, windows=(-.5,))
    tower(b, 1.08, 1.02, z0 - .10, .42, 1.50, 1.0, windows=(1.4, 2.6))
    tower(b, -1.08, 1.02, z0 - .10, .42, 1.20, 0, windows=(-1.4, -2.6))
    tower(b, 0, .22, z0 + .3, .62, 2.05, 0, 8, .39, windows=(0, 1.57, -1.57, 3.14))
    tower(b, .10, .30, z0 + 2.55, .34, .62, 1.05, 8, windows=(0, 3.14))
    # the gate over its brow: an arch, light behind the bars, a bridge that lies down between the eyes, chains
    y = -wy + .12
    b.solid("Body", [hull([(x, y + d, z0 + z) for d in (-.20, .1) for x, z in ((-.44, -.35), (.44, -.35), (-.44, .52), (.44, .52), (-.24, .82), (.24, .82))])], Z.tone((168, 120, 124), STONE, .55, .5))
    b.solid("BodyGlow", [hull([(x, y - .22 + d, z0 + z) for d in (-.02, .1) for x, z in ((-.27, -.30), (.27, -.30), (-.27, .32), (.27, .32), (-.13, .54), (.13, .54))])], LIGHT)
    b.solid("Body", [box((x, y - .26, z0 + .10), (.028, .035, .42)) for x in (-.16, 0, .16)] + [box((0, y - .265, z0 + h), (.27, .03, .028)) for h in (-.08, .20)], (92, 40, 56))
    b.solid("Body", [hull([(x, *q) for x in (-.33, .33) for q in ((y - .20, z0 - .30), (y - .20, z0 - .20), (-1.70, 2.36), (-1.70, 2.46))])], Z.tone((108, 58, 48), (206, 138, 92), .5, .6))
    b.solid("Body", [hull([(x, a - .05 + e, c + .03 + h) for x in (-.36, .36) for e in (-.05, .05) for h in (0, .08)]) for a, c in ((y - .38, z0 - .235), (-1.62, 2.44))], Z.tone((70, 60, 90), (190, 190, 220), .5, .6))
    chain = G.chain([(.34, y - .18, z0 + .48), (.36, y - .38, z0 + .12), (.33, -1.60, 2.50)], .16, wide=.6, thick=.2)
    b.put("Body", chain, G.mirror(chain), studs=False)
    # a banner with the star on the open tower, coral that has grown between the walls
    flag = G.place(G.banner(1.9, .95, 1.05, CORAL, [(0, SHADE), (1, PALE)], sign=PALE, metal=[(0, SHADE), (1, PALE)]), (-1.08, 1.02, z0 + 1.05), (0, -1, 0), (0, .06, 1))
    b.part("Banner", "Body", "part", "sway", (-1.08, 1.02, z0 + 1.0))
    b.put("Banner", flag, studs=False)
    for p, up, q, sd in (((1.62, .15, 2.72), (.5, .1, 1), .62, 2), ((-1.60, -.30, 2.72), (-.5, -.1, 1), .52, 5), ((.55, 1.42, 2.35), (.1, .8, 1), .60, 3)):
        b.put("Body", G.crystals(p, up, q, [(0, (150, 60, 110)), (.6, (255, 140, 170)), (1, (255, 226, 232))], 5, bed=WINE, seed=sd), studs=False)
    b.spot("Beacon", (.10, .30, z0 + 5.0), "Body")

    # ---- legs
    for tag, up, hip, knee, foot, r in (("F", None, (1.55, -.55, 1.55), (2.75, -.62, 2.55), (3.35, -1.05, 0), .32), ("H", None, (1.10, 1.10, 1.50), (2.05, 2.05, 2.30), (2.60, 2.95, 0), .30),
                                        ("M", "F", (1.55, .35, 1.50), (2.90, .72, 2.60), (3.65, .95, 0), .32)):
        for s, side in ((1, "L"), (-1, "R")):
            h, k, f = (tuple(np.array(p) * (s, 1, 1)) for p in (hip, knee, foot))
            if up:                                          # the walk only knows F and H: the middle pair steps with the first
                b.part("Leg" + tag + side, "Leg" + up + side, "part", "leg", h)
                b.part("Shin" + tag + side, "Leg" + tag + side, "part", "shin", k)
            I.leg(b, tag + side, h, k, f, r, DEEP, SHELL, Z.tone(SHADE, PALE, .6), 2, not up)

    # ---- the face under the brow of the shell: eyes on short armoured stalks, jaws like a portcullis
    P = np.array((0, -1.45, 1.72))
    o = lambda *q: tuple(P + q)                                                                                  # noqa: E731
    b.part("Head", "Body", "part", "nod", o(0, .3, 0))
    b.part("HeadFace", "Head", "face")
    head = F.skin([F.move(q, P) for q in (hull([(.92, .20, .30), (.95, .20, -.30), (.80, -.38, .22), (.74, -.42, -.20), (.50, -.62, -.06), (.55, -.10, -.62), (.44, -.50, .26)], True),
                                         *both(hull([(.30, -.40, .20), (.98, -.20, .20), (.36, -.72, .30), (1.06, -.46, .42), (.40, -.40, .56), (1.10, -.05, .66), (.72, -.72, .22)])))], 300, .045, 1, True).paint(SHELL)
    look = np.array((-.26, .95, .06))
    eye = P + (.66, -.72, .10)
    head.mark([window(eye, look, [(-.36, -.14), (-.30, .10), (.34, .26), (.40, .0), (.10, -.24)], deep=.7, size=1.05)], INK)
    b.part("HeadGlow", "Head", "glow", glow=LIGHT)
    burn = head.inlay([window(eye, look, [(-.24, -.08), (-.18, .04), (.26, .16), (.28, .02), (.06, -.14)], deep=.7, size=1.05)], LIGHT, .04)
    b.put("HeadGlow", burn)
    b.put("Head", head)
    for s in "LR":
        b.lid(s, burn, WINE)
    b.part("Jaw", "Head", "part", "snap", o(0, -.45, -.10))
    b.solid("Jaw", both(hull([o(*q) for q in ((.05, -.62, .02), (.52, -.55, .06), (.05, -.80, -.02), (.44, -.74, .0), (.03, -.70, -.62), (.30, -.62, -.56), (.03, -.50, -.60), (.46, -.42, -.30))])), DEEP)
    b.solid("Jaw", both(*[hull([o(x + e * .055, -.80 + d, z) for e in (-1, 1) for d in (-.05, .06) for z in (-.05,)] + [o(x * .9, -.84, z1)]) for x, z1 in ((.09, -.50), (.23, -.62), (.37, -.46))]), Z.tone(SHADE, PALE, .7))
    b.solid("HeadFace", both(F.horn([o(.40, -.55, -.30), o(.62, -.95, -.42), o(.36, -1.22, -.52)], .12, 5, 4, up=(0, 0, 1), full=.55)), Z.tone(SHADE, PALE, .7))
    feel = curve([o(.24, -.62, .30), o(.42, -1.15, .75), o(1.05, -1.60, .95), o(1.75, -1.55, .60)], 7)              # feelers
    b.part("FeelL", "Head", "part", "wave", o(.24, -.62, .30))
    b.part("FeelR", "Head", "part", "wave", o(-.24, -.62, .30))
    for s, n in ((1, "FeelL"), (-1, "FeelR")):
        q = loft(feel, np.linspace(.10, .02, 8), 5, (0, 0, 1))
        b.solid(n, [q if s > 0 else flip(q)], lambda c, n_: F.ramp([(0, CORAL), (1, PALE)], abs(c[:, 0]) / 1.8))
    b.spot("Mouth", o(0, -.9, -.2), "Head")

    starclaw(b)
    lance(b)
    return b
