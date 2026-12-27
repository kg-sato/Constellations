"""AstroCat (Sacred): a void panther on the hunt. Its chest is low, its shoulder blades stand higher than its head, one paw is already forward. The stars
in its skin gather into a galaxy that runs from the shoulder over the flank to the thigh, and its two tails burn like nebulas.
MOVE: 2.7 s. It sinks lower and its tails beat (.0 to .5), it springs, and at the top (.8) time slows: it hangs with all legs stretched, the collar
(Collar) rises off its neck, until 1.6; then time runs on and it lands on its front paws (1.85) and looks up.
EFFECT: at the spring a flash from Star on its brow; while it hangs, stars in cyan (90, 240, 255) and white stand almost still round Heart and burst
softly from TailTipL and TailTipR; when it lands they all fall at once and a ring of light runs over the ground."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _hair as H  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, curve, flip, gem, horn, hull, loft, mix, stroke  # noqa: E402
from beasts import _mech as M  # noqa: E402
from beasts._eye import eyes, stars  # noqa: E402
from beasts._face import Face, row  # noqa: E402

LIGHT = (90, 240, 255)
VOID, TOP, DEEP, NEBULA = (58, 44, 138), (108, 84, 212), (18, 12, 50), (150, 58, 196)
MUSCLE = (132, 104, 236)
STAR = (250, 250, 255)
ARMOUR = M.metal((252, 252, 255), (166, 164, 214))
WHITE, TRIM = [(0, (150, 146, 206)), (.5, (226, 226, 246)), (1, (255, 255, 255))], [(0, (92, 60, 170)), (.5, (150, 104, 226)), (1, (208, 176, 255))]
BURN = [(0, (30, 20, 82)), (.28, (74, 44, 168)), (.52, (156, 56, 206)), (.76, (240, 104, 226)), (1, (255, 214, 252))]
# the galaxy, seen from the side: (back, up) and how wide it is there; three bands lie in each other
BAND = [(-2.05, 2.96), (-1.45, 2.66), (-.75, 2.58), (0, 2.78), (.75, 3.06), (1.45, 2.98), (2.05, 2.62), (2.45, 2.30)]
WIDE = (.10, .62, .80, .74, .84, .86, .60, .08)
GALAXY = ((1.0, (112, 48, 190), 4), (.54, (206, 80, 222), 9), (.20, (255, 206, 250), 2))                    # share of the width, colour, seed of its ragged edge


def night(c, n):
    """dark below, lighter on the back"""
    return mix(mix(VOID, TOP, np.clip(n[:, 2], 0, 1) * .85), DEEP, np.clip(-n[:, 2], 0, 1) * .85)


def galaxy(skin, s=0):
    """paints the band on a skin; s = 1 or -1: only on that side, 0 = on both"""
    look = (-(s or 1), 0, 0)
    for q, col, seed in GALAXY:
        g, t = np.random.default_rng(seed), np.linspace(0, len(BAND) - 1, 8)
        y, z, w = (np.interp(t, range(len(BAND)), v) for v in (*np.array(BAND).T, WIDE))
        z, w = z + g.uniform(-.10, .10, 8), w * q * g.uniform(.62, 1.30, 8)
        skin.mark(stroke((0, 0, 0), look, np.c_[y * (s or 1), z], w), col, not s, least=.05)
    return skin


def in_band(seed, n, y0, y1, big):
    """n places for stars that lie close along the middle of the galaxy and thin out to its edges"""
    g, b = np.random.default_rng(seed), np.array(BAND)
    y = np.linspace(y0, y1, n) + g.uniform(-.06, .06, n)
    off = g.normal(size=n) * .42 * np.interp(y, b[:, 0], WIDE)
    return [(0, a, np.interp(a, b[:, 0], b[:, 1]) + o, big * g.choice((1, .62, .44)) * (1 - .3 * min(1, abs(o) * 2))) for a, o in zip(y, off)]


def leg(b, tag, hip, knee, hock, foot, r, upper, lower, places):
    """a leg with its muscles: upper, lower = [(place, radii, turn), ...] of the L side, melted into the two parts"""
    s = 1 if hip[0] > 0 else -1
    h, k, w = (np.array(p, float) for p in (hip, knee, hock))
    (a, d), rk, rh = r
    side = lambda q: q if s > 0 else flip(q)                                                    # noqa: E731
    up = F.skin([loft([h + (-.12 * s, 0, .35), h, h * .5 + k * .5, k, k + (k - h) * .10], [(a * .7, d * .7), (a, d), (a * .84, d * .80), rk, rk * .6], 8, (0, -1, 0)),
                 *[side(blob(*q)) for q in upper]], 250, .05)
    flesh, claws = F.paw(foot[0], foot[1], w=1.10, l=1.40, h=.46, toes=4, claw=1.2)
    low = F.skin([blob(k, (rk * .92,) * 3), loft([k, k * .45 + w * .55, w, (foot[0], foot[1] + .22, .28)], [rk * .94, rh * 1.12, rh, rh * 1.2], 8, (0, -1, 0)),
                  *[side(blob(*q)) for q in lower], *flesh], 290, .042, 1)
    up.paint(lambda c, n: mix(night(c, n), MUSCLE, np.max([np.clip(1.7 * (1.42 - np.linalg.norm((c * (s, 1, 1) - q[0]) / q[1], axis=1)), 0, .72) for q in upper], 0) * (n[:, 0] * s > .15) * np.clip(.75 + .6 * n[:, 2], .3, 1)))
    galaxy(up, s)
    for line in ([(-1.92, 2.12), (-1.52, 1.86), (-1.10, 1.72), (-.72, 1.96)], [(-1.18, 2.66), (-1.14, 2.22), (-1.34, 1.74)]) if tag[0] == "F" else ([(1.72, 3.02), (1.80, 2.52), (1.52, 2.02), (1.16, 1.70)], [(.82, 2.16), (1.10, 1.96), (1.40, 2.02)]):
        up.mark(stroke((0, 0, 0), (-s, 0, 0), [(y * s, z) for y, z in line], np.interp(range(len(line)), (0, 1, len(line) - 1), (.03, .12, .03))), DEEP, False, least=.05)      # where one muscle ends and the next begins
    low.paint(night)
    low.mark(F.below(.86), NEBULA, **F.ROUND)                                                   # its paws are dipped in the night
    low.mark(F.below(.74), DEEP, **F.ROUND)
    b.leg(tag, hip, knee, up, low)
    b.solid("Shin" + tag, claws, ARMOUR)
    b.part("Star" + tag, "Leg" + tag, "glow", glow=LIGHT)
    b.solid("Leg" + tag, stars(up, places[1::2], (-s, 0, 0), False), STAR)
    b.solid("Star" + tag, stars(up, places[::2], (-s, 0, 0), False), LIGHT)
    b.solid("Shin" + tag, stars(low, [(*(k * .52 + w * .48), .13), (*(k * .22 + w * .78), .08)], (-s, 0, 0), False), STAR)


def build():
    b = F.Beast("AstroCat", "Sacred", 7.9, 8.0)
    b.part("Body", None, "part", "breathe", (0, .2, 2.7))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    # ---- trunk: a deep chest close to the ground, blades of the shoulders high above it, a hollow back, high hips
    body = F.skin([
        loft([(0, -2.05, 2.34), (0, -1.50, 2.30), (0, -.75, 2.40), (0, .15, 2.66), (0, 1.0, 2.88), (0, 1.75, 2.98), (0, 2.40, 2.84)],
             [(.60, .60, .62), (.96, .78, .92), (.96, .66, .92), (.74, .50, .66), (.66, .52, .50), (.86, .66, .66), (.52, .48, .48)], 9, square=.9),
        *both(hull([(.26, -1.84, 2.72), (.96, -1.76, 2.60), (.26, -.10, 2.86), (.90, -.24, 2.70), (.36, -1.42, 3.80), (.62, -1.38, 3.70), (.34, -.86, 3.90), (.60, -.84, 3.80)]), blob((.52, 1.62, 3.34), (.36, .72, .42), (-8, 0, 0))),
        hull([(.36, -1.95, 2.9), (.36, .15, 2.9), (.34, -1.45, 3.42), (.34, -.60, 3.46), (.10, -1.3, 3.52), (.10, -.7, 3.54)], True),
        loft([(0, -1.3, 2.54), (0, -2.1, 2.54), (0, -2.9, 2.42)], [.80, .70, .64], 8)], 440, .05, 2, True).paint(night)
    galaxy(body)
    b.put("Body", body)
    side = (-1, 0, 0)
    flank = in_band(5, 11, -.62, .92, .30)
    b.solid("BodyGlow", stars(body, flank[::2], side), LIGHT)
    b.solid("Body", stars(body, flank[1::2] + [(0, y, z, q) for y, z, q in ((-.35, 1.98, .10), (.25, 2.22, .08), (.80, 2.50, .10), (.30, 3.14, .10), (2.2, 3.2, .11))], side), STAR)
    b.solid("Body", stars(body, [(x, y, 3, q) for x, y, q in ((0, -.30, .22), (.24, .25, .12), (-.22, .62, .14), (.04, 1.15, .20), (.26, 1.75, .11), (-.26, 2.05, .13))], (0, 0, -1), False), STAR)

    front = [((1.10, -1.46, 2.40), (.42, .64, .70), (12, 0, 0)), ((1.06, -.90, 2.06), (.34, .42, .54), (-20, 0, 0))]             # the shoulder, the back of the arm
    hind = [((1.06, 1.40, 2.60), (.48, .80, .76), (-18, 0, 0)), ((1.02, 2.10, 2.24), (.34, .44, .62), (24, 0, 0))]               # the thigh, the back of the thigh
    fr, hi = ((.50, .70), .42, .30), ((.52, .82), .42, .27)
    arm, thigh = in_band(8, 4, -1.90, -1.02, .26), in_band(3, 6, .98, 2.10, .30)
    leg(b, "FL", (.90, -1.40, 2.36), (1.08, -1.86, 1.42), (1.10, -2.78, .78), (1.10, -3.14), fr, front, [((1.16, -2.10, 1.28), (.31, .44, .36), (0, 0, 0))], arm)
    leg(b, "FR", (-.90, -1.40, 2.36), (-1.10, -.66, 1.56), (-1.10, -1.06, .70), (-1.10, -1.34), fr, front, [((1.16, -.72, 1.34), (.31, .36, .44), (0, 0, 0))], arm)
    leg(b, "HL", (.80, 1.62, 2.86), (1.08, .74, 1.68), (1.04, 1.98, 1.04), (1.06, 1.74), hi, hind, [((1.08, 1.12, 1.52), (.27, .42, .32), (-26, 0, 0))], thigh)
    leg(b, "HR", (-.80, 1.62, 2.86), (-1.08, 1.10, 1.62), (-1.04, 2.46, 1.12), (-1.06, 2.26), hi, hind, [((1.08, 1.50, 1.48), (.27, .42, .32), (-20, 0, 0))], thigh)
    # ---- armour grown onto the shoulders: a cap with a gem over sliding plates; it moves with the leg
    for s, tag in ((1, "FL"), (-1, "FR")):
        guard = G.place(G.pauldron(.76, TRIM, WHITE, 3, gem=LIGHT, light=LIGHT), (1.40, -1.40, 2.92), (1, -.16, .36), (-.30, .10, 1))
        plain, lit = G.split(guard if s > 0 else H.mirror(guard), LIGHT)
        b.put("Leg" + tag, plain, studs=False)
        b.put("Star" + tag, lit, studs=False)

    # ---- head: carried low, flat, wide jaws
    f = Face(b, (0, -2.98, 2.42), 1.30, LIGHT, -2, gape=24)
    skull = hull([(.40, .46, .50), (.46, -.40, .56), (.72, .0, .22), (.74, -.50, .06), (.48, .42, -.30), (.46, -.52, -.22)], True)
    muzzle = hull([(.27, -.44, .40), (.20, -1.12, .26), (.26, -1.28, .10), (.38, -1.16, -.02), (.38, -1.08, -.18), (.27, -1.26, -.16), (.46, -.5, -.18)], True)
    bridge = hull([(.15, -.38, .60), (.13, -1.08, .32), (.20, -1.0, .18), (.24, -.38, .36)], True)
    brow = hull([(.10, -.64, .40), (.15, -.92, .38), (.64, -.62, .60), (.82, -.20, .70), (.70, -.44, .42), (.15, -.82, .26), (.40, -.16, .60)])
    cheek = hull([(.50, -.72, .02), (.86, -.28, .12), (.88, -.02, -.20), (.64, -.54, -.34), (.42, -.4, -.12)])
    head = f.skull([skull, muzzle, bridge, *both(brow, cheek)], 560, night, (112, 26, 96), .044)
    head.c = [np.array(DEEP, float) if c[0] == 112 and q.mean(0)[2] > f.at((0, -.8, -.06))[2] else c for q, c in zip(head.q, head.c)]
    eyes(f, head, (.42, -.72, .25), (-.46, .86, -.18), [(-.40, -.13), (-.26, .16), (.36, .30), (.46, .03), (.06, -.26)], [(-.24, -.08), (-.17, .03), (.25, .17), (.30, .05), (.02, -.12)], (8, 6, 26), DEEP)
    head.mark([F.window(f.at((0, -1.26, .16)), (0, 1, 0), [(-.24, .16), (.24, .16), (.10, -.14), (-.10, -.14)], deep=.35)], (8, 6, 26), False)
    b.solid("Head", stars(head, [(*f.at((x, -.42, z)), q) for x, z, q in ((.84, .12, .16), (.90, -.18, .10), (.74, -.26, .08))], (-.9, .4, 0)), STAR)
    b.put("Head", head)
    fang = both(horn([(.27, -1.14, -.10), (.29, -1.22, -.36), (.27, -1.15, -.62)], .095, 5, 3, up=(0, 1, 0), full=.45))
    b.solid("HeadFace", f.h(*fang, *row((.36, -.96, -.14), (.44, -.52, -.14), 4, .06, .20), *row((.05, -1.25, -.12), (.15, -1.24, -.12), 2, .05, .16)), (252, 250, 255))
    f.jaw([hull([(.44, -.20, -.18), (.42, -.28, -.52), (.28, -1.12, -.22), (.26, -1.18, -.38), (.20, -1.04, -.60), (.48, -.55, -.24)], True)], 170, night, (112, 26, 96))
    b.solid("JawFace", f.j(*both(horn([(.18, -1.08, -.26), (.18, -1.13, -.06), (.17, -1.07, .12)], .08, 5, 3, up=(0, 1, 0), full=.45)), *row((.30, -.92, -.24), (.40, -.50, -.24), 4, .055, -.18)), (252, 250, 255))
    b.solid("JawFace", f.j(loft([(0, -.34, -.18), (0, -.72, -.13), (0, -1.0, -.16)], [(.22, .06), (.20, .07), (.09, .03)], 6)), (236, 92, 190))
    for s, tag in ((1, "L"), (-1, "R")):                                                        # ears laid back, as a cat has them before it springs
        m = (lambda q: q) if s > 0 else flip
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(f.at((.56 * s, .06, .44))))
        b.solid("Ear" + tag, f.h(m(hull([(.30, -.14, .48), (.76, -.10, .30), (.68, .36, .28), (.34, .34, .44), (.92, .34, .74), (1.04, .60, .76)]))), lambda c, n: mix(TOP, DEEP, .5 - .5 * n[:, 2]))
        b.solid("Ear" + tag, f.h(m(hull([(.42, -.18, .54), (.70, -.16, .42), (.60, .1, .46), (.88, .24, .72), (.94, .34, .76)]))), NEBULA)
    # a mask lies on its brow, a star in it, two short blades that follow the skull
    b.solid("Head", f.h(hull([(.05, -1.04, .42), (.20, -.76, .58), (.30, -.34, .72), (.06, .16, .76), (.05, -1.0, .52), (.18, -.72, .68), (.24, -.34, .82), (.04, .18, .86)], True),
                        *both(hull([(.34, -.40, .64), (.50, -.30, .62), (.44, -.02, .66), (.30, -.04, .68), (.40, -.24, .78), (.46, .46, .84)]))), ARMOUR)
    b.solid("HeadGlow", f.h(gem((0, -.52, .72), (0, -.40, 1), 4, .30, .10, .11)), LIGHT)

    # ---- the collar floats round the neck: a closed ring, a seam of light in it, plates that rise to the nape, a star that hangs before the chest
    c, a = np.array((0, -2.20, 2.54)), np.array((0, -.97, .20))
    a /= np.linalg.norm(a)
    e, g = np.array((1.0, 0, 0)), np.cross((1.0, 0, 0), a)
    g = g if g[2] > 0 else -g
    b.part("Collar", "Body", "part", "float", tuple(c))
    b.part("CollarGlow", "Collar", "glow", glow=LIGHT)
    b.solid("Collar", [M.hoop(c + a * q, a, 1.05, .10, .075, 14) for q in (.13, -.13)], ARMOUR)
    b.solid("CollarGlow", [M.hoop(c, a, 1.06, .055, .07, 14, bevel=1)], LIGHT)
    for i in range(-3, 4):
        t = math.radians(i * 33)
        d = e * math.sin(t) + g * math.cos(t)
        q = (.78, .74, .62, .50)[abs(i)]
        b.solid("Collar", [M.plate(c + d * 1.13 - a * .16, d + a * .55, -a + d * .5, np.array([(-.34, -.24), (.34, -.24), (.40, .16), (0, .92), (-.40, .16)]) * q, .13, .72)], ARMOUR)
        b.solid("Collar", [M.plate(c + d * 1.22 - a * .20, d + a * .55, -a + d * .5, np.array([(-.14, -.10), (.14, -.10), (.16, .10), (0, .50), (-.16, .10)]) * q, .10, .7)], M.metal((150, 104, 226), (74, 44, 150)))
    p = c - g * 1.30 + a * .10
    b.solid("Collar", [M.plate(p, a, g, [(-.24, .22), (.24, .22), (.30, 0), (0, -.40), (-.30, 0)], .12, .74)], ARMOUR)
    b.solid("CollarGlow", [gem(p + a * .13 - g * .02, a, 4, .26, .09, .09)], LIGHT)

    # ---- two tails: thin at the root, they swell and burn out in violet fire
    for s, tag in ((1, "L"), (-1, "R")):
        name = "Tail" if s > 0 else "TailR"
        line = [(.16 * s, 2.20, 2.90), (.50 * s, 2.96, 2.82), (1.34 * s, 3.62, 3.30), (1.92 * s, 3.86, 4.14), (1.80 * s, 3.70, 5.04), (2.30 * s, 3.36, 5.70)]
        b.part(name, "Body", "part", "swish", (.16 * s, 2.25, 2.90))
        b.part(name + "Glow", name, "glow", glow=LIGHT)
        fire, _, end = H.tail(line, .56, BURN, "flame", seed=2)
        b.put(name, fire, studs=False)
        c_ = curve(line, 12)
        b.solid(name + "Glow", stars(fire, [(*c_[i], q) for i, q in ((4, .13), (6, .20), (8, .16), (10, .12))], (-s, 0, 0), False) + stars(fire, [(*c_[i], q) for i, q in ((5, .15), (7, .19), (9, .13))], (0, -1, 0), False), LIGHT)
        b.spot("TailTip" + tag, end, name)
    b.spot("Star", f.at((0, -.6, .8)), "Head")
    b.spot("Heart", (0, -.2, 2.7), "Body")
    b.spot("Mouth", f.at((0, -1.2, -.4)), "Jaw")
    return b
