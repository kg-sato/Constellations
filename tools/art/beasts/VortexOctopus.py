"""VortexOctopus (Divine): the kraken that drinks planets. A tall horned mantle like a bishop's hood, a beak between feelers, eyes under a brow of iron; its arms wind
outwards like the arms of a galaxy round a whirl that pours down in their middle. One arm holds up a stolen planet, another strikes with hooks.
MOVE: it draws all arms in and sinks (0 to 0.5 s), then turns once round itself with the arms flung out flat (0.5 to 1.4 s), stops with a jerk, the planet thrust
forward and the beak open (1.4 to 1.7 s), and sinks back into its hover (1.7 to 2.2 s).
EFFECT: the whirl (Vortex) grows to three times its width on the ground: flat pale yellow (255, 236, 150) and pink (255, 120, 210) bands that run inwards and down;
blocky drops are flung from the arm tips (Tip2 to Tip7) in a spiral; when it stops, a thin ring of light leaves Planet."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _hair as H  # noqa: E402
import _mech as M  # noqa: E402
import _s10_abyss as X  # noqa: E402
import _s7_face as E  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, curve, hull, loft, mix, stroke, window  # noqa: E402

VIOLET, TOP, NIGHT = (112, 62, 222), (154, 108, 250), (44, 22, 108)
PINK, PALE, ROSE = (255, 112, 204), (255, 196, 236), (190, 44, 150)
GOLD, BRASS = (255, 192, 66), (186, 112, 40)
GLOW = (255, 222, 110)
HORN = [(0, (40, 20, 84)), (.55, (96, 62, 170)), (1, (255, 226, 214))]

hide = X.shade(TOP, VIOLET, NIGHT)
gold = X.shade((255, 226, 136), GOLD, BRASS)


def arm(b, i, path, r0=.52, r1=.10, m=11, up=(0, 0, 1), down=(0, 0, -1), band=.34, gems=(3, 5, 7), cups=(2, 9)):
    """one arm: violet above, pink below with two rows of cups, dark bands to its tip, a gold band and lamps on its back"""
    name = "Tentacle%d" % i
    b.part(name, "Body", "part", "wave", path[0])
    b.part(name + "Glow", name, "glow", glow=GLOW)
    shape, c, w = X.tentacle(path, r0, r1, m, 7, up, .75)
    t = np.gradient(c, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    d = np.array([X.unit((np.array(down(k)) if callable(down) else np.array(down, float)) - q * (np.array(down(k) if callable(down) else down, float) @ q)) for k, q in enumerate(t)])
    near = lambda p: np.argmin(np.linalg.norm(p[:, None] - ((c[1:] + c[:-1]) / 2)[None], axis=2), axis=1)          # noqa: E731

    def paint(p, n):
        k = near(p)
        low = np.einsum("ij,ij->i", n, d[k])
        col = hide(p, n)
        col[(k % 3 == 1) & (k > 4)] = NIGHT
        far = np.clip((k - m * .55) / (m * .45), 0, 1)
        col = mix(col, PINK, far * .55)
        col[low > .45] = PINK
        return col
    b.put(name, F.bare([shape]).paint(paint))
    b.solid(name, X.suckers(c, w, lambda k, q: d[k], cups[0], 1, .46, .40)[:2 * (cups[1] - cups[0])], PALE)
    k = int(m * band)
    b.solid(name, [M.hoop(c[k] * .5 + c[k + 1] * .5, t[k], w[k] * 1.06, .075, w[k] * .42, 9), M.hoop(c[k] * .5 + c[k + 1] * .5, t[k], w[k] * 1.16, .05, w[k] * .14, 9)], gold)
    b.solid(name + "Glow", [hull([c[j] - d[j] * w[j] * e + v for e, v in ((.70, t[j] * w[j] * .8), (.70, -t[j] * w[j] * .8), (.70, s_ * w[j] * .34), (.70, -s_ * w[j] * .34), (1.05, 0 * t[j]))])
                                for j in gems for s_ in (np.cross(t[j], d[j]),)], GLOW)
    b.spot("Tip%d" % i, c[-1], name)
    return c, w, t, d


def build():
    b = F.Beast("VortexOctopus", "Divine", 8.6, 8.8)

    # ---- the hub of the arms
    b.part("Body", None, "part", "hover", (0, 0, 3.4))
    b.put("Body", F.skin([blob((0, 0, 3.25), (1.22, 1.12, .86)), *[blob((.86 * np.cos(a), .80 * np.sin(a), 3.05), (.52, .52, .50)) for a in np.radians(np.arange(8) * 45 + 22.5)]], 240, .06, 2).paint(hide))

    # ---- six arms wind out like a galaxy, two are raised
    for i, a0 in enumerate((338, 28, 78, 128, 178, 218), 2):
        a = np.radians(a0 + np.array((0, 14, 34, 58, 82, 104, 118)))
        r = np.array((.70, 1.45, 2.25, 3.00, 3.55, 3.70, 3.30)) * (1.0 if i % 2 else .90)
        z = np.array((3.10, 2.75, 1.85, 1.05, .70, .95, 1.55)) + (.0 if i % 2 else .22)
        arm(b, i, np.c_[np.cos(a) * r, np.sin(a) * r, z])
    grip = [(.62, -.55, 3.15), (1.75, -1.35, 2.75), (3.10, -1.75, 3.10), (3.95, -1.70, 4.40), (3.65, -1.60, 5.75), (2.65, -1.65, 6.10), (2.15, -1.85, 5.35), (2.55, -2.10, 4.80)]
    ball = np.array((2.92, -1.78, 5.15))
    arm(b, 1, grip, .54, .11, 15, (0, 1, 0), lambda k: ball - curve(grip, 15)[k] if k > 5 else (0, -.3, -1), .30, (3, 5, 7, 9), (2, 14))
    b.part("Planet", "Tentacle1", "part", "spin", tuple(ball))
    b.part("PlanetGlow", "Planet", "glow", glow=GLOW)
    p = F.bare([blob(ball, (.66, .66, .66))]).paint(lambda c, n: mix((255, 150, 92), (255, 214, 150), .5 + .5 * np.sin((c[:, 2] - ball[2]) * 9)))
    b.put("Planet", p, studs=False)
    b.solid("Planet", [M.hoop(ball, (.25, .1, 1), .98, .10, .025, 14)], (255, 226, 190))
    b.solid("PlanetGlow", [M.hoop(ball, (.25, .1, 1), 1.17, .045, .03, 14)], GLOW)
    b.spot("Planet", ball, "Planet")
    whip = [(-.62, -.55, 3.15), (-1.85, -1.35, 2.65), (-3.20, -1.70, 2.95), (-4.05, -1.55, 4.15), (-3.85, -1.45, 5.55), (-3.05, -1.70, 6.45), (-2.15, -2.25, 6.55), (-1.75, -2.75, 6.05)]
    c, w, t, d = arm(b, 8, whip, .54, .20, 15, (0, 1, 0), lambda k: np.array((-2.2, -1.9, 4.6)) - curve(whip, 15)[k] if k > 5 else (0, -.3, -1), .30, (3, 5, 7, 9), (2, 12))
    for j, q in ((10, .8), (12, 1.0), (14, 1.2)):                         # hooks on its club
        for s in (1, -1):
            o, side = c[j] + d[j] * w[j] * .5, np.cross(t[j], d[j]) * s
            b.put("Tentacle8", G.claw([o + side * .12, o + side * .30 + d[j] * .38 * q, o + side * .22 + d[j] * .72 * q - t[j] * .22 * q], .15 * q, HORN), studs=False)

    # ---- the mantle and the face
    I = E.Frame((0, 0, 0), 1.0)
    b.part("Head", "Body", "part", "nod", (0, 0, 3.6))
    line = [(0, -.35, 3.45), (0, -.32, 4.2), (0, -.05, 5.1), (0, .50, 6.15), (0, 1.25, 7.15), (0, 2.0, 7.95), (0, 2.75, 8.55), (0, 3.35, 9.0)]
    mantle = loft(line, [(1.10, .98), (1.36, 1.16), (1.62, 1.40, 1.45), (1.66, 1.46, 1.5), (1.34, 1.16), (.86, .76), (.44, .40), (.12, .12)], 9, (0, -1, 0), square=.92)
    brow = hull([(.12, -1.42, 4.34), (.24, -1.78, 4.44), (1.10, -1.52, 4.86), (1.86, -.62, 5.30), (1.45, -.95, 4.52), (.30, -1.66, 4.14), (.55, -1.0, 5.25), (1.3, -.3, 5.3)])
    cheek = hull([(.40, -1.42, 3.62), (1.22, -1.16, 3.96), (1.58, -.45, 3.90), (1.28, -.80, 3.15), (.45, -1.15, 3.20)])
    head = F.skin([mantle, *both(brow, cheek), *both(blob((1.30, .35, 5.9), (.50, .95, 1.05), (-32, 0, 0)))], 440, .06, 2, True).paint(hide)
    look = (-1, 0, 0)
    for y, z, q in ((.62, 6.75, .20), (1.5, 7.55, .15), (.10, 5.95, .13), (2.35, 8.0, .10)):
        head.mark(F.at((0, y, z), F.star((0, 0, 0), look, 4, q, q * .3)), PALE)
    b.part("BodyGlow", "Head", "glow", glow=GLOW)                         # a galaxy on its forehead
    for k in (0, 1):                                                      # two arms, as galaxies have
        a = np.linspace(0, 4.2, 9) + k * np.pi
        r = np.linspace(.17, .64, 9)
        b.put("BodyGlow", head.inlay(stroke((0, -.9, 5.85), (0, .93, -.36), np.c_[np.cos(a) * r, np.sin(a) * r], (.06, .11, .13, .13, .12, .10, .08, .05, .02)), GLOW, .03, sides=False))
    b.put("BodyGlow", head.inlay([window((0, -.9, 5.85), (0, .93, -.36), [(.12 * np.cos(a), .12 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 7)[:-1]])], GLOW, .05, sides=False))
    way = X.unit((-.42, .90, -.06))
    eye = H.Comb(head).out(np.array((.78, -1.30, 4.10)) - way * 3, way)
    E.eyes(b, head, I, eye, way, (18, 8, 44), GLOW, NIGHT, 1.42, deep=.6)
    for y, z, q in ((.95, 5.05, .30), (1.35, 5.75, .24), (.45, 4.55, .20), (1.75, 6.35, .18)):      # bright cups of colour low on its flanks
        head.mark([window((0, y, z), look, [(np.cos(v) * q, np.sin(v) * q * 1.25) for v in np.linspace(0, 2 * np.pi, 7)[:-1]])], PINK)
    b.put("Head", head)
    for s in (1, -1):
        m = (lambda q: q) if s > 0 else G.mirror
        b.put("Head", m(G.horn([(1.25, -.40, 5.45), (2.05, -.55, 5.95), (2.55, -.45, 7.15), (2.05, -.10, 8.55)], .42, HORN, 5, keel=.4, socket=VIOLET)),
              m(G.horn([(1.42, .55, 6.1), (2.05, .90, 6.35), (2.35, 1.35, 7.05)], .24, HORN, 3, keel=.4, socket=VIOLET)),
              m(G.horn([(1.35, -.70, 3.85), (1.85, -1.00, 3.70), (2.10, -1.45, 3.90)], .16, HORN, 2, keel=.4, socket=VIOLET)), studs=False)
    b.put("Head", G.crest(head, [(0, .0, 7.0), (0, .95, 8.1), (0, 2.1, 9.0), (0, 2.9, 9.4)], 7, 1.05, [(0, NIGHT), (.5, (128, 60, 214)), (1, PINK)], edge=PINK, lean=.7), studs=False)
    plate = G.place(G.brow(.92, G.GOLD, (74, 34, 160), light=GLOW), (0, -1.66, 4.62), (0, -1, .30))
    solid, shine = G.split(plate, GLOW)
    b.put("Head", solid, studs=False)
    b.put("HeadGlow", shine, studs=False)

    # ---- the beak, feelers on both sides of it
    b.part("HeadFace", "Head", "face")
    b.solid("HeadFace", [loft(curve([(0, -1.05, 3.75), (0, -1.65, 3.80), (0, -2.12, 3.45), (0, -2.18, 2.92)], 5), [(.46, .24, .30), (.44, .26, .26), (.36, .24, .20), (.25, .18, .15), (.13, .12, .10), (.03, .03, .03)], 6, (0, 0, 1))],
            X.tone([(0, -1.05, 3.75), (0, -1.65, 3.80), (0, -2.12, 3.45), (0, -2.18, 2.92)], [(0, (92, 44, 60)), (.4, (220, 130, 52)), (1, (255, 232, 160))]))
    b.solid("HeadFace", [hull([(x * s, y, z) for s in (1, -1) for x, y, z in ((.40, -1.0, 3.52), (.34, -1.55, 3.50), (.30, -1.0, 3.05), (.24, -1.36, 3.06))])], ROSE)
    b.part("Jaw", "Head", "part", "snap", (0, -1.05, 3.15))
    b.solid("Jaw", [loft(curve([(0, -1.0, 3.08), (0, -1.48, 2.90), (0, -1.86, 2.88), (0, -2.02, 3.05)], 4), [(.36, .12, .26), (.33, .10, .24), (.25, .08, .18), (.15, .06, .10), (.03, .03, .03)], 6, (0, 0, 1))], X.shade((255, 206, 120), (214, 126, 52), (110, 56, 60)))
    for s, tag in ((1, "L"), (-1, "R")):
        b.part("Feel" + tag, "Head", "part", "wave", (.55 * s, -1.25, 3.3))
        m = (lambda q: q) if s > 0 else F.flip
        for j, (x, y, long) in enumerate(((.40, -1.30, 1.0), (.66, -1.22, 1.35), (.92, -1.02, 1.1), (1.12, -.76, .85))):
            path = [(x, y, 3.42), (x + .10, y - .26, 2.95), (x + .16, y - .28, 3.0 - .75 * long), (x + .30, y - .50, 3.0 - 1.15 * long), (x + .42, y - .82, 3.05 - 1.12 * long)]
            q = X.tentacle(path, .19, .045, 7, 5, (0, -1, .2))[0]
            b.put("Feel" + tag, F.bare([m(q)]).paint(lambda c, n: F.ramp([(0, PINK), (.35, ROSE), (.7, VIOLET), (1, TOP)], (c[:, 2] - 1.4) / 2.0)), studs=False)

    # ---- the whirl that pours down between the arms
    b.part("Whirl", "Body", "part", "spin", (0, 0, 1.4))
    b.part("WhirlGlow", "Whirl", "glow", glow=GLOW)

    def spout(start, r1, z1, wide, turn_, thick=.05):
        t = np.linspace(0, 1, 15)
        a = np.radians(start + turn_ * t)
        r, z = .10 + (r1 - .10) * t ** 1.5, .02 + z1 * t ** .8
        path = np.c_[np.cos(a) * r, np.sin(a) * r, z]
        q = np.interp(t, (0, .2, .6, .9, 1), (.3, .7, 1, .6, 0)) * wide
        return loft(path, [(thick, k) if k > 1e-6 else 0 for k in q], 4, (0, 0, 1), 0)
    b.solid("WhirlGlow", [spout(a, 1.95, 2.35, .20, 330) for a in (0, 180)], GLOW)
    b.solid("Whirl", [loft([(0, 0, z) for z in (.05, .45, .95, 1.5, 2.05, 2.4)], [.08, .22, .48, .86, 1.36, 1.72], 11, (0, 1, 0))], lambda p, n: mix(PINK, VIOLET, np.clip(1 - p[:, 2] / 2.0, 0, 1)))
    b.solid("WhirlGlow", [X.swirl((0, 0, .10), (0, 0, 1), .30, 2.6, 320, .17, .04, a, 16) for a in (0, 180)], GLOW)
    b.spot("Vortex", (0, 0, .1), "Body")
    b.spot("Mouth", (0, -1.9, 3.2), "Head")
    return b
