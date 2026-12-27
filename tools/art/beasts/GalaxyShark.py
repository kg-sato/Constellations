"""GalaxyShark (Sacred): a scarred megalodon. Jaws like a gate with two rows of teeth, scythe fins with neon edges, a galaxy along its flank.

MOVE: swims half a circle back (0.5 s), shoots forward and opens its jaws wide (0.4 s), snaps them shut twice (0.6 s), shakes its head (0.5 s); 2.0 s in all.
EFFECT: a pink and violet vortex of block stars turns in front of Mouth and is sucked in at each bite; pink streaks from FinL, FinR and TailTip while it shoots forward."""
import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, gem, hull, loft, mix, move, ramp, star, stroke, window
from beasts import _fins
from beasts import _gear as G

TOP, HIDE, FLANK, BELLY = (44, 26, 126), (92, 54, 206), (150, 66, 226), (246, 240, 255)
ROSE, GUM, MAW, BONE = (236, 70, 190), (222, 66, 128), (84, 14, 72), (255, 252, 244)
GLOW = (255, 90, 206)


def hide(c, n):
    return mix(mix(HIDE, TOP, np.clip(n[:, 2] * 1.3, 0, 1)), FLANK, np.clip(-n[:, 2], 0, 1) * .8)


def belly(skin_, line, y0, y1, step, deep=.30):
    """white below, with a border of torn teeth. line = fn(y) -> its height"""
    look = (-1, 0, 0)
    for i, y in enumerate(np.arange(y0, y1, step)):
        z = line(y + step / 2)
        skin_.mark([window((0, y + step / 2, z), look, [(-step * .51, 0), (step * .51, 0), (step * .51, -3), (-step * .51, -3)])], BELLY, **F.ROUND)
        skin_.mark([window((0, y + step / 2, z), look, [(-step * .5, -.02), (step * .5, -.02), (step * .22, deep * (1 if i % 2 else .6))])], BELLY, **F.ROUND)


def build():
    b = F.Beast("GalaxyShark", "Sacred", 8.0, 7.0)

    # ---- body: heavy shoulders, bent like a fish that turns to strike
    b.part("Body", None, "part", "swim", (0, .2, 2.9))
    b.part("BodyGlow", "Body", "glow", glow=GLOW)
    spine = [(0, -2.2, 2.92), (0, -1.6, 2.95), (0, -.8, 3.02), (0, .2, 3.05), (.08, 1.2, 3.0), (.28, 2.05, 2.92), (.55, 2.7, 2.88)]
    body = F.skin([loft(spine, [(.86, .80, .66), (1.20, 1.18, 1.08), (1.38, 1.42, 1.28), (1.28, 1.30, 1.16), (.98, .98, .88), (.62, .68, .56), (.38, .44, .36)], 8, square=.9),
                   *both(blob((.80, -.75, 3.45), (.58, 1.0, .62), (6, 0, 0)))], 430).paint(hide)
    belly(body, lambda y: 2.74 + .05 * y, -2.0, 2.8, .62, .36)
    look = (-1, 0, 0)
    for at, col, q in (((0, .45, 3.42), BELLY, .42),):
        body.mark(F.at(at, star((0, 0, 0), look, 4, q, q * .30)), col)
    for k in (0, 1):                                        # the arms of the galaxy
        a = np.linspace(.35, 3.7, 7) + k * np.pi
        r = np.linspace(.34, 1.30, 7)
        body.mark(stroke((0, .45, 3.42), look, np.c_[np.cos(a) * r, np.sin(a) * r * .56], (.16, .30, .32, .28, .22, .14, .02)), (255, 96, 204) if k else (190, 100, 255))
    for y, z, q in ((-.35, 4.0, .17), (1.35, 3.80, .14), (1.70, 3.10, .13)):
        body.mark(F.at((0, y, z), star((0, 0, 0), look, 4, q, q * .3)), BELLY)
    # gills that burn, and three old claw marks behind them
    gills = [stroke((0, -1.36 + .27 * i, 3.02), look, [(.10, .46 - .05 * i), (-.04, .06), (.04, -.36 + .03 * i)], (.03, .13, .03)) for i in range(4)]
    b.put("BodyGlow", *[body.inlay(g, GLOW, .02) for g in gills])
    b.put("Body", body)

    # ---- fins
    def put(part, path, chords, thick, up, rim, mirror=False, base=.0):
        a, c = _fins.fin(path, chords, thick, up, rim)
        o = np.array(path[0], float) * ((-1, 1, 1) if mirror else 1)
        far = np.linalg.norm(np.array(path[-1], float) - path[0])
        b.put(part, F.bare([flip(a) if mirror else a]).paint(lambda p, n: ramp([(0, TOP), (.30, HIDE), (.72, FLANK), (1, ROSE)], np.linalg.norm(p - o, axis=1) / far)), studs=False)
        b.solid(part + "Glow", [flip(c) if mirror else c], GLOW)
    put("Body", [(0, -.35, 4.0), (0, .10, 4.95), (0, .85, 5.85), (0, 1.95, 6.35)], [2.1, 1.75, 1.05, 0], .15, (1, 0, 0), (0, .24, -.10))
    for y, x, z, q in ((1.42, .12, 3.76, .72), (2.02, .27, 3.48, .56)):                          # small spines behind the great fin
        put("Body", [(x, y, z - .1), (x, y + .30, z + .5 * q), (x, y + .85 * q + .2, z + .95 * q)], [.62 * q + .1, .45 * q, 0], .22, (1, 0, 0), (0, .10, -.03))
    for tag, s in (("L", 1), ("R", -1)):
        b.part("Fin" + tag, "Body", "part", "flap", (.95 * s, -.55, 2.55))
        b.part("Fin" + tag + "Glow", "Fin" + tag, "glow", glow=GLOW)
        put("Fin" + tag, [(.75, -.55, 2.62), (1.95, -.45, 2.10), (3.10, .25, 1.70), (4.05, 1.55, 1.55)], [1.75, 1.55, 1.05, 0], .15, (0, 0, 1), (.02, .24, 0), s < 0)
        for i, q in enumerate((1.0, .66, .82)):              # claws on its front edge
            claw = G.claw([(1.35 + .62 * i, -1.00 + .20 * i, 2.40 - .22 * i), (1.52 + .66 * i, -1.02 + .20 * i - .40 * q, 2.42 - .22 * i), (1.52 + .66 * i + .42 * q, -1.02 + .23 * i - .58 * q, 2.34 - .22 * i)], .17 * q, [(0, (170, 150, 214)), (.6, BONE), (1, (255, 255, 255))], cuff=G.GOLD)
            b.put("Fin" + tag, claw if s > 0 else G.mirror(claw), studs=False)
        put("Body", [(.35 * s if s > 0 else .35, 1.35, 2.42), (.95, 1.75, 1.92), (1.35, 2.35, 1.72)], [.8, .6, 0], .18, (0, 0, 1), (0, .10, 0), s < 0)

    # ---- tail: a great sickle
    b.part("Tail", "Body", "part", "swish", (.50, 2.55, 2.9))
    b.part("TailGlow", "Tail", "glow", glow=GLOW)
    stem = [(.48, 2.5, 2.9), (.78, 3.2, 2.92), (1.18, 3.9, 3.0), (1.42, 4.3, 3.08)]
    t = F.skin([blob((.50, 2.55, 2.89), (.40, .40, .40)), loft(stem, [(.38, .43, .37), (.27, .33, .28), (.20, .30, .26), (.12, .34, .30)], 8)], 130).paint(hide)
    belly(t, lambda y: 2.80 + .06 * (y - 2.5), 2.1, 4.3, .5, .16)
    b.put("Tail", t)
    side = (1, -.5, 0)
    put("Tail", [(1.05, 3.70, 2.95), (1.45, 4.35, 3.95), (1.80, 4.95, 5.0), (2.15, 5.65, 5.85)], [1.05, 1.0, .70, 0], .16, side, (.10, .20, -.08))
    put("Tail", [(1.05, 3.70, 3.10), (1.35, 4.15, 2.25), (1.55, 4.55, 1.55), (1.80, 5.05, 1.10)], [.95, .85, .55, 0], .16, side, (.09, .17, .07))

    # ---- head
    P, K = np.array((0, -1.95, 2.98)), 1.22

    def h(*shapes):
        return [(move(s, rot=(-6, 0, 0))[0] * K + P, s[1]) for s in shapes]

    b.part("Head", "Body", "part", "nod", tuple(P + (0, .35, 0)))
    skull = hull([(.52, .55, 1.06), (1.02, .45, .40), (.98, .30, -.24), (.48, -.70, 1.02), (.98, -.55, .40), (.88, -.60, -.18)], True)
    snout = hull([(.44, -.55, 1.0), (.90, -.6, .36), (.82, -.7, -.16), (.30, -1.70, .70), (.56, -1.60, .26), (.58, -1.55, -.10), (.13, -2.34, .40), (.26, -2.26, .18), (.32, -1.95, -.06)], True)
    ridge = hull([(.16, .50, 1.26), (.12, -1.35, .96), (.06, -1.95, .66), (.30, -1.25, .74), (.40, .45, .98)], True)
    brow = hull([(.30, -1.50, .66), (.52, -1.68, .48), (1.04, -.74, .82), (1.26, -.06, .94), (1.04, -.60, .50), (.56, -1.46, .40), (.52, -.30, 1.10), (.80, -.2, 1.02)])
    cheek = hull([(.80, -.75, .04), (1.04, -.25, .16), (1.08, .20, -.08), (.94, -.10, -.42), (.74, -.60, -.24)])
    head = F.skin(h(skull, snout, ridge, *both(brow, cheek)), 480, .045, 1, True).paint(hide)
    head.c = [np.array(MAW if q.mean(0)[1] > P[1] - 1.82 * K else BELLY, float) if F.normal(q)[2] < -.5 and q.mean(0)[1] < P[1] - .1 * K and abs(q.mean(0)[0]) < .78 * K else c for q, c in zip(head.q, head.c)]
    # white upper lip, torn at the border
    for i, y in enumerate(np.arange(-2.05, .2, .42)):
        z = -.02 + .035 * (y + 2.1)
        for pts in ([(-.215, 0), (.215, 0), (.215, -.6), (-.215, -.6)], [(-.21, -.01), (.21, -.01), (.07, .24 if i % 2 else .13)]):
            head.mark([window(P + np.array((0, y, z)) * K, (-1, 0, .12), [(a * K, c * K) for a, c in pts])], BELLY, sides=False, facing=(1, 0, 0), least=.12)
            head.mark([window(P + np.array((0, y, z)) * K, (-1, 0, .12), [(a * K, c * K) for a, c in pts])], BELLY, sides=False, facing=(-1, 0, 0), least=.12)
    look = np.array((-.80, .58, -.10))
    eye = h((np.array([(.72, -1.10, .33)]), []))[0][0][0]
    head.mark([window(eye, look, [(-.36, -.12), (-.24, .14), (.32, .24), (.42, .02), (.06, -.24)], deep=.6)], (16, 8, 44))
    b.part("HeadFace", "Head", "face")
    b.part("HeadGlow", "Head", "glow", glow=GLOW)
    light = head.inlay([window(eye, look, [(-.22, -.07), (-.14, .06), (.20, .15), (.24, .02), (.02, -.12)], deep=.6)], GLOW, .035)
    b.put("HeadGlow", light)
    for i in range(3):                                      # the scar over its left eye
        head.mark(stroke(eye + (0, .12 * i - .02, .1), (-.8, .5, -.35), [(-.34 + .16 * i, .42), (-.16 + .16 * i, .06), (-.10 + .16 * i, -.40)], (.02, .075, .02), deep=.7), (214, 196, 255), False)
    b.put("Head", head)
    for s in "LR":
        b.lid(s, light, TOP)
    a, c = _fins.fin([(.92, .10, .52), (1.42, .50, .98), (1.72, 1.15, 1.42)], [.62, .53, 0], .16, (-.5, 0, .85), (.03, .15, -.04), 4)      # fins behind the jaw
    b.solid("Head", h(a, flip(a)), lambda p, n: ramp([(0, HIDE), (.5, FLANK), (1, ROSE)], (abs(p[:, 0]) - .95 * K) / K))
    b.solid("HeadGlow", h(c, flip(c)), GLOW)

    def row(line, count, out=1.0):
        """places along half a jaw, the way each looks, for both sides"""
        c = curve(line, 40)
        far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
        w = (np.arange(count) + .5) / count * far[-1]
        p = np.stack([np.interp(w, far, c[:, i]) for i in range(3)], -1)
        t_ = np.gradient(p, axis=0)
        o = np.cross(t_, (0, 0, 1.0))
        o /= np.linalg.norm(o, axis=1, keepdims=True)
        o *= np.sign(o @ np.array((1, -.6, 0)))[:, None]
        return p, o
    upper = [(.80, -.30, -.26), (.76, -.90, -.20), (.60, -1.45, -.13), (.34, -1.80, -.08), (.0, -1.93, -.06)]
    p, o = row(upper, 9)
    grow = np.linspace(.62, 1.0, 9)
    gum = curve(upper, 8)
    b.solid("HeadFace", h(loft(np.vstack([gum, gum[-2::-1] * (-1, 1, 1)]) + (0, .05, .0), [.10] * 17, 5)), GUM)
    b.solid("HeadFace", h(*both(*_fins.teeth(p + (0, 0, .02), o, .115 * grow, .47 * grow, .12)), *both(*_fins.teeth(p[::2] * (.80, .93, 1) + (0, 0, .02), o[::2], .095 * grow[::2], .34 * grow[::2], -.5))), BONE)

    # ---- the lower jaw hangs wide open
    hinge = np.array((0, -.12, -.30))
    b.part("Jaw", "Head", "part", "snap", tuple(h((hinge[None], []))[0][0][0]))
    open_ = lambda *q: h(*[move(s, rot=(33, 0, 0), about=hinge) for s in q])                                    # noqa: E731
    jaw = F.skin(open_(hull([(.84, .12, -.22), (.80, .10, -.70), (.76, -.80, -.30), (.62, -.75, -.80), (.36, -1.62, -.30), (.28, -1.60, -.56), (.20, -1.1, -.80), (.94, -.30, -.40)], True)), 200, .04, 1, True).paint(hide)
    a = np.radians(27)
    up = np.array((0, -np.sin(a), np.cos(a)))
    jaw.c = [np.array(MAW if F.normal(q) @ up > .75 else BELLY if F.normal(q)[2] < -.1 or abs(F.normal(q)[0]) < .5 else c, float) for q, c in zip(jaw.q, jaw.c)]
    b.put("Jaw", jaw)
    b.part("JawFace", "Jaw", "face")
    lower = [(.76, -.35, -.30), (.70, -.85, -.30), (.52, -1.32, -.30), (.28, -1.58, -.30), (.0, -1.66, -.30)]
    p, o = row(lower, 8)
    grow = np.linspace(.62, 1.0, 8)
    gum = curve(lower, 8)
    b.solid("JawFace", open_(loft(np.vstack([gum, gum[-2::-1] * (-1, 1, 1)]) + (0, .05, 0), [.10] * 17, 5)), GUM)
    b.solid("JawFace", open_(*both(*_fins.teeth(p, o, .105 * grow, .42 * grow, .10, down=(0, 0, 1))), *both(*_fins.teeth(p[::2] * (.78, .92, 1), o[::2], .085 * grow[::2], .30 * grow[::2], -.5, down=(0, 0, 1)))), BONE)
    b.part("JawGlow", "Jaw", "glow", glow=GLOW)             # the light of the vortex in its throat
    b.solid("JawGlow", open_(gem((0, -.52, -.16), (0, -1, .35), 6, .46, .20, .14)), GLOW)

    # what others left on it: a harpoon with a torn ribbon, a broken chain round its tail, barnacles, a gold ring in the great fin
    STEEL = [(0, (70, 74, 112)), (.5, (140, 148, 190)), (1, (226, 232, 250))]
    b.part("Spear", "Body", "part", "follow")
    b.put("Spear", G.spear((-.62, .30, 4.30), (.42, -.42, -.9), 2.3, wrap=ROSE, metal=STEEL), studs=False)
    b.put("Body", G.barnacles(body, [(1.1, -.95, 3.95), (.9, 1.35, 3.6), (-1.1, -.55, 4.05), (-1.0, 1.0, 2.6)], .17, [(0, (120, 104, 168)), (1, BELLY)], TOP), studs=False)
    b.put("Body", G.place(G.earring(.50, gem=(110, 236, 255)), (0, 1.17, 5.28), (1, 0, 0)), studs=False)
    way = np.array((.40, .90, .06))
    b.put("Tail", G.strap(t, (.86, 3.32, 2.93), way, .26, STEEL, G.GOLD, round_=True), studs=False)
    b.part("Chain", "Tail", "part", "sway", (.90, 3.30, 2.55))
    b.put("Chain", G.chain([(.90, 3.30, 2.62), (.98, 3.28, 2.15), (1.12, 3.40, 1.72), (1.22, 3.72, 1.45)], .34, STEEL), studs=False)

    b.part("Stars", "Body", "glow", "float", (0, .9, 4.2), GLOW)                                                  # stars that swim along with it
    b.solid("Stars", [gem((s * x, y, z), (s, -.3, .3), 4, q, q * .28, .08, r) for x, y, z, q, r, s in ((1.75, .55, 4.35, .30, 12, 1), (1.45, 1.75, 4.05, .20, -10, 1), (1.95, 1.45, 3.35, .16, 0, 1), (1.70, .95, 4.45, .26, -8, -1), (1.55, 2.05, 3.75, .20, 14, -1), (2.05, .25, 3.65, .15, 0, -1))], GLOW)

    b.spot("Mouth", h((np.array([(0, -1.75, -.55)]), []))[0][0][0], "Head")
    b.spot("FinL", (4.0, 1.5, 1.55), "FinL")
    b.spot("FinR", (-4.0, 1.5, 1.55), "FinR")
    b.spot("TailTip", (2.1, 5.6, 5.8), "Tail")
    return _fins.by_length(b, 13.6)
