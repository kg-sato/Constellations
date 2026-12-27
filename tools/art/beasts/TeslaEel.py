"""TeslaEel (Divine): an electric leviathan. It rises in a spiral out of its own coil, a jaw full of needles wide open, a sail on its head, tesla rings afloat round its body.
MOVE: 0 to 0.4 s it draws its head back, 0.4 to 1.7 s the whole body swims a figure of eight on the spot (Body, Neck and the three tail parts one after another), 1.7 to 2.2 s it strikes forward and snaps.
EFFECT: cyan arcs jump from Ring1 to Ring2 to Ring3 and back while it swims, short yellow bolts from FinL and FinR, at the snap a ring of blocky cyan sparks from Mouth."""
import math

import numpy as np

import beast_facets as F
from beast_facets import both, curve, flip, gem, horn, hull, loft, mix, ramp, window
from beasts import _mech
from beasts._bolt import G, fork, fork_on, wear
from beasts._head import Face, row

YELLOW, AMBER, PALE = (255, 220, 44), (240, 150, 26), (255, 246, 186)
NAVY, NIGHT, BLUE = (44, 52, 124), (22, 24, 66), (72, 96, 208)
STEEL, BONE = (150, 164, 226), (244, 252, 255)
LIGHT, MOUTH = (90, 240, 255), (120, 28, 78)
HORN = [(0, NIGHT), (.35, NAVY), (.70, STEEL), (1, BONE)]
SAIL = [(0, NIGHT), (.40, NAVY), (.72, BLUE), (1, (120, 214, 255))]

PATH = [(-3.05, -1.1, 1.95), (-2.35, -1.75, .95), (-.7, -2.05, .62), (1.25, -1.65, .74), (2.2, -.1, .84), (1.65, 1.6, .94), (0, 2.3, 1.06), (-1.55, 1.55, 1.42), (-1.85, .25, 2.10), (-1.25, -.75, 3.10),
        (-.15, -.95, 4.20), (.50, -.25, 5.25), (.32, .42, 6.20), (0, .15, 7.02), (0, -.70, 7.42)]
THICK = [.16, .40, .58, .72, .82, .90, .98, 1.02, 1.0, .94, .86, .78, .70, .64, .56]
RINGS = (36, 42, 3)                                         # where the tesla rings float
M = 56                                                      # pieces from the tip of the tail to the head


def build():
    b = F.Beast("TeslaEel", "Divine", 8.0, 8.5)
    line = curve(PATH, M)
    r = np.interp(np.linspace(0, 1, M + 1), np.linspace(0, 1, len(THICK)), THICK)
    r = r * np.where(np.arange(M + 1) % 4 == 0, .90, 1.0)  # drawn in a little at each band
    way = np.gradient(line, axis=0)
    way /= np.linalg.norm(way, axis=1, keepdims=True)
    side = np.cross(way, (0, 0, 1))
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    up = np.cross(side, way)

    def tube(name, a, z, ball):
        """the piece of the body from ring a to ring z, banded: dark back and rings, bright flanks, pale belly. ball = the end that turns in its neighbour"""
        p, q = [*line[a:z + 1]], [*r[a:z + 1]]
        if ball:                                            # rounded off inside the neighbour, so that no gap opens
            e = 0 if ball < 0 else -1
            p.insert(0 if ball < 0 else len(p), line[a] - way[a] * r[a] * .55 if ball < 0 else line[z] + way[z] * r[z] * .55)
            q.insert(0 if ball < 0 else len(q), q[e] * .62)
        s = F.bare([loft(p, [(x * .92, x) for x in q], 8)])
        cols = []
        for i in range(len(p) - 1):
            j = a + i - (ball < 0)
            dark = j % 4 == 3
            cols += [mix(NAVY, NIGHT, .5) if k == 1 else (NAVY if dark else YELLOW) if k in (0, 2) else (NIGHT if dark else mix(YELLOW, AMBER, .25)) if k in (3, 7) else (NAVY if dark else AMBER) if k in (4, 6) else PALE for k in range(8)]
        s.c = [np.array(c, float) for c in cols] + [np.array(NAVY, float)] * (len(s.q) - len(cols))
        b.put(name, s)
        return s

    # ---- the parts along the line: Tail3, Tail2, Tail lie in the coil, Body rises, Neck carries the head
    t3, t2, t1, nk = 9, 17, 25, 46
    b.part("Body", None, "part", "swim", tuple(line[t1 + 4]))
    b.part("Neck", "Body", "part", "nod", tuple(line[nk]))
    b.part("Tail", "Body", "part", "swish", tuple(line[t1]))
    b.part("Tail2", "Tail", "part", "swish", tuple(line[t2]))
    b.part("Tail3", "Tail2", "part", "swish", tuple(line[t3]))
    tube("Body", t1, nk, 0)
    tube("Neck", nk, M, -1)
    coil = tube("Tail", t2, t1, 1)
    front = tube("Tail2", t3, t2, 1)
    tube("Tail3", 0, t3, 1)
    owner = lambda i: "Tail3" if i < t3 else "Tail2" if i < t2 else "Tail" if i < t1 else "Body" if i < nk else "Neck"      # noqa: E731
    for n in ("Body", "Neck", "Tail", "Tail2", "Tail3"):
        b.part(n + "Glow", n, "glow", glow=LIGHT)
    # a comb of fins all along the back, a lamp on every bright band
    for i in range(3, M - 3, 2):
        if min(abs(i - k) for k in RINGS) < 2:
            continue
        o, q = line[i] + up[i] * r[i] * .86, (.50 + .55 * r[i]) * (1.12, .72, .90)[i // 2 % 3]
        t = -way[i]                                         # they lie back towards the tail
        wear(b, owner(i), G.fin(o - up[i] * .10, up[i] + t * .60, t, 1.35 * q, .50 * q, SAIL, "plate", .30, edge=[(0, AMBER), (1, YELLOW)]))
    for i in range(5, M - 3, 4):
        for s in (1, -1):
            b.solid(owner(i) + "Glow", [gem(line[i] + side[i] * s * r[i] * .90, side[i] * s, 4, .34 * r[i] + .06, .10 * r[i] + .03, .09)], LIGHT)

    for a, z in ((t1 + 1, nk), (nk, M - 4)):                 # plates under the throat and the chest
        b.solid(owner(a + 1), F.scutes(line[a:z + 1], r[a:z + 1] * .62, r[a:z + 1] * .84, lambda i: -up[a + i], .11), lambda c, n: mix(PALE, (246, 200, 110), .5 - .5 * n[:, 2]))
    # it is old: shells on its coil, a spear nobody came back for
    wear(b, "Tail", G.barnacles(coil, [(2.4, 2.2, .7), (3.0, .5, .9)], .24), G.spear((1.75, 1.70, 1.75), (-.34, -.30, -1), 3.0, metal=G.GOLD, wrap=(220, 60, 70)))
    wear(b, "Tail2", G.barnacles(front, [(1.6, -2.5, .5), (.1, -2.7, .9)], .22))

    # ---- the end of the tail: a forked blade of light
    e, t = line[0], -way[0]
    for a in (1, -1):
        b.solid("Tail3", [horn([e - t * .1, e + t * .55 + up[0] * a * .38, e + t * 1.35 + up[0] * a * .95], .26, 4, 3, up=side[0], flat=.35, full=.5)], lambda c, n: ramp(SAIL, np.linalg.norm(c - e, axis=1) / 1.6))
    b.solid("Tail3Glow", fork(e, e + t * 1.45, side[0], .15, 3, 40, .6, 1), LIGHT)

    # ---- tesla rings: they float round the body where it rises
    for k, i in enumerate(RINGS):
        name, q = "Ring%d" % (k + 1), r[i] * 1.55
        o, a = line[i], way[i]
        b.part(name, owner(i), "part", "float", tuple(o))
        b.part(name + "Glow", name, "glow", glow=LIGHT)
        b.solid(name, [_mech.hoop(o, a, q, .13, .17, 14, bevel=1)], lambda c, n: mix(NAVY, STEEL, .45 + .55 * n[:, 2]))
        b.solid(name + "Glow", [_mech.hoop(o, a, q + .07, .13, .055, 14, bevel=1)], LIGHT)
        x = np.cross(a, (0, 1, 0))
        x /= np.linalg.norm(x)
        y = np.cross(a, x)
        for j in range(6):
            d = x * math.cos(j * math.pi / 3 + k * .5) + y * math.sin(j * math.pi / 3 + k * .5)
            b.solid(name, [horn([o + d * (q + .05), o + d * (q + .32) + a * .10, o + d * (q + .50) + a * .36], .15, 4, 3, up=a, full=.45)], STEEL)
        b.spot(name, o + x * q, name)

    # ---- the head: a long skull that is nearly all mouth
    f = Face(b, (0, -1.0, 7.50), 1.95, LIGHT, tilt=6, parent="Neck", gape=34, hinge=(0, -.24, -.18))
    skull = hull([(.34, .46, .34), (.38, -.34, .40), (.54, .0, .10), (.52, -.44, .0), (.36, .46, -.26), (.36, -.5, -.18)], True)
    muzzle = hull([(.26, -.42, .32), (.14, -1.36, .20), (.18, -1.66, .12), (.24, -1.58, .0), (.22, -1.50, -.12), (.12, -1.72, .0), (.40, -.5, -.18)], True)
    brow = hull([(.10, -.56, .34), (.16, -.88, .28), (.54, -.54, .44), (.72, -.06, .58), (.60, -.38, .28), (.14, -.80, .16), (.36, -.06, .46)])
    gill = hull([(.40, -.30, .02), (.62, .10, .12), (.70, .44, -.04), (.56, .20, -.34), (.38, -.1, -.24)])

    def face_(c, n):
        """yellow with a navy crown"""
        return np.where((n[:, 2] > .45)[:, None], mix(NAVY, BLUE, np.clip(n[:, 2] - .5, 0, .4)), mix(YELLOW, AMBER, np.clip(.1 - n[:, 2], 0, 1)))

    head = f.skull([skull, muzzle, *both(brow, gill)], 430, face_, MOUTH)
    f.eyes(head, (.38, -.68, .14), (-.52, .82, -.20), [(-.34, -.13), (-.22, .15), (.34, .28), (.40, .02), (.05, -.24)], [(-.23, -.08), (-.14, .05), (.24, .17), (.26, .04), (.02, -.11)], (10, 12, 40), NAVY)
    b.put("Head", head)
    needles = []
    for i, long in enumerate((.54, .26, .40, .24)):                # long and short by turns
        u = i / 3
        p = np.array((.18 + .19 * u, -1.60 + .98 * u, -.06 - .05 * u))
        needles.append(horn([p, p + (.05, -.05, -long * .55), p + (.01, .02, -long)], .056, 4, 2, up=(0, 1, 0), full=.35))
    b.solid("HeadFace", f.h(*both(*needles)), BONE)
    pair = [G.horn([f.at(p) for p in ((.34, .06, .34), (.62, .52, .66), (.66, 1.12, .72), (.52, 1.70, 1.06))], .35, HORN, 6, socket=YELLOW), G.horn([f.at(p) for p in ((.54, .20, -.10), (.88, .50, -.22), (1.0, 1.0, -.08))], .24, HORN, 3, socket=YELLOW)]
    wear(b, "Head", *pair, *(G.mirror(q) for q in pair))
    f.jaw([hull([(.36, -.12, -.18), (.34, -.22, -.42), (.20, -1.58, -.18), (.18, -1.68, -.30), (.14, -1.44, -.48), (.40, -.5, -.22)], True)], 130, lambda c, n: mix(YELLOW, AMBER, np.clip(.1 - n[:, 2], 0, 1)), MOUTH)
    needles = []
    for i, long in enumerate((.56, .28, .38)):
        u = i / 2
        p = np.array((.16 + .17 * u, -1.52 + .80 * u, -.22))
        needles.append(horn([p, p + (.06, -.05, long * .55), p + (.02, .02, long)], .056, 4, 2, up=(0, 1, 0), full=.35))
    b.solid("JawFace", f.j(*both(*needles)), BONE)
    b.solid("Jaw", f.j(*both(horn([(.16, -1.40, -.42), (.22, -1.44, -.72), (.18, -1.22, -1.0)], .09, 4, 3, up=(1, 0, 0), full=.4))), NAVY)
    b.part("JawGlow", "Jaw", "glow", glow=LIGHT)
    b.solid("JawGlow", f.j(loft([(0, -.26, -.14), (0, -.78, -.13), (0, -1.28, -.17)], [(.19, .07), (.17, .06), (.07, .03)], 6)), LIGHT)
    # the sail on its head: five spines with a skin between them
    rays = [[(0, -.44, .36), (0, -.44, .78), (0, -.30, 1.16)], [(0, -.16, .40), (0, .06, 1.02), (0, .46, 1.56)], [(0, .12, .36), (0, .56, .92), (0, 1.16, 1.42)], [(0, .36, .28), (0, .92, .64), (0, 1.62, .92)]]
    for a, c in zip(rays, rays[1:]):
        shape, grid, n = F.web(a, c, .20, .0, 3, .06)
        o = grid[0].mean(0)
        far = np.linalg.norm(grid[-1] - o, axis=1).max()
        b.put("Head", F.bare(f.h(shape)).paint(lambda c, q: ramp(SAIL, np.linalg.norm(c - f.at(o), axis=1) / (far * f.K))), studs=False)
    b.solid("Head", f.h(*[horn([*p, 2 * np.array(p[2]) - p[1] - (0, 0, .10)], .075, 4, 4, up=(1, 0, 0), full=.6) for p in rays]), YELLOW)

    # ---- wide fins below the head
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else flip
        o = np.array((.30, .10, 6.15))
        b.part("Fin" + tag, "Neck", "part", "flap", (.45 * s, .10, 6.15))
        b.part("Fin%sGlow" % tag, "Fin" + tag, "glow", glow=LIGHT)
        tips = [[o + (0, 0, .35), (1.55, .25, 7.35), (2.75, .75, 7.95)], [o + (.05, 0, .12), (1.85, .45, 6.55), (3.25, 1.10, 6.55)], [o + (.05, 0, -.12), (1.65, .60, 5.75), (2.85, 1.30, 5.20)], [o + (0, 0, -.35), (1.15, .60, 5.15), (1.85, 1.20, 4.25)]]
        for a, c in zip(tips, tips[1:]):
            shape, grid, n = F.web(a, c, .24, .12, 4, .06)
            mid = o * (s, 1, 1)
            b.put("Fin" + tag, F.bare([m(shape)]).paint(lambda c, q: ramp(SAIL, np.linalg.norm(c - mid, axis=1) / 3.0)), studs=False)
            b.solid("Fin%sGlow" % tag, [m(q) for q in fork_on(grid, n, .085, 3, 36, .8, int(abs(c[2][2]) * 10) + 1, (.26, .86))], LIGHT)
        b.solid("Fin" + tag, [m(horn([*q, 2 * np.array(q[2], float) - q[1] - (.75, .30, .05)], .13, 5, 4, up=(0, 1, 0), full=.6)) for q in tips], YELLOW)
        b.spot("Fin" + tag, (3.0 * s, 1.0, 6.6), "Fin" + tag)
    b.spot("Mouth", f.at((0, -1.5, -.5)), "Jaw")
    b.spot("TailTip", e + t * 1.2, "Tail3")
    return b
