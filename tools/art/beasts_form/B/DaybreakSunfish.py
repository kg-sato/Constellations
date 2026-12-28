"""DaybreakSunfish, version B "all blocks": the morning as a fish, from few closed pieces. A high disc of a body that runs from gold over rose and blue into the night, two great
blades above and below, a hem of seven leaves, a golden mask with an ivory beak in a wreath of rays. Things: the three cast rays and the stone on its brow, enamel on the cheeks,
windows of light in its flanks, clasps round the blades, the spear, barnacles, block clouds that drift round it.
    python tools/art/turn.py tools/art/beasts_form/B/DaybreakSunfish.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _swimmers as W  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "DaybreakSunfish", "round", 1.0, 1.0, 5.4, .03
FACE = 5.6
CLOSE = [("Body", 9.0, 6, 90), ("FinL", 5.0, 10, 40), ("Tail", 9.0, 10, 70), ("Jaw", 4.6, 0, 20), ("Body", 15.0, 24, 150)]
POSE = {"Head": (6, 0, 10), "Jaw": (-10, 0, 0), "FinL": (0, 20, 0), "FinR": (0, 20, 0), "Tail": (0, 0, 22), "FinT": (0, 14, 0), "FinB": (0, -14, 0)}
SHADE = .75
BRASS = K.fur((255, 240, 160), (252, 200, 84), (200, 126, 46), (124, 68, 42))
GOLD, HONEY, BRONZE = BRASS(.05), BRASS(.45), BRASS(-.45)
tone = lambda c, up=.35, low=.72: (tuple(q + (255 - q) * up for q in c), c, tuple(q * low for q in c))        # noqa: E731
PEACH, ROSE, LILAC, PALE, BLUE, VIOLET, NIGHT = (tone(c) for c in ((255, 184, 142), (250, 128, 152), (224, 186, 236), (188, 212, 250), (104, 146, 252), (84, 68, 200), (50, 40, 128)))
WHITE = ((255, 255, 255), (246, 248, 255), (206, 214, 240))
IVORY = ((255, 255, 248), (255, 250, 236), (224, 196, 192))
MAW = ((170, 44, 96), (138, 30, 78), (92, 16, 54))
PIT = ((56, 34, 104), (38, 22, 80), (24, 14, 56))
CLOUD = ((255, 255, 255), (255, 240, 244), (250, 190, 206))
GLOW = (255, 224, 128)
SHINE = (GLOW,) * 3
BLADE = [VIOLET, BLUE, PALE, PALE, WHITE]
C = A((0, .35, 5.4))
P, HEAD_K, TILT, HINGE, GAPE = A((0, -2.55, 5.42)), 1.75, 0, A((0, -.30, -.40)), 20
LOOK, EYES = X.unit((.48, -.87, .03)), A((.42, -.55, .19))
SKULL = [(.34, -.68, .78, .72, .50, .18), (.06, -.84, .92, .82, .56, .21), (-.24, -.80, .86, .72, .48, .19), (-.48, -.62, .64, .54, .36, .15), (-.62, -.46, .46, .40, .26, .10)]
SPAN = ((-2.7, .84, 1.02), (-2.0, 1.18, 1.62), (-1.2, 1.37, 2.32), (-.4, 1.45, 2.86), (.35, 1.46, 3.10), (1.2, 1.40, 2.98), (2.0, 1.18, 2.50), (2.7, .80, 1.74), (3.2, .38, .90))
TRUNK = W.Hull([(0, y, 5.4) for y, _, _ in SPAN], [(w, h) for _, w, h in SPAN], .92, 32)
at_y = lambda y: float(np.interp(y, [q[0] for q in SPAN], np.linspace(0, 1, 9)))                                # noqa: E731
DAWN = ((-2.7, GOLD), (-1.95, HONEY), (-1.45, PEACH), (-.90, GOLD), (-.74, ROSE), (-.05, LILAC), (.55, WHITE), (.70, PALE), (1.30, BLUE), (2.05, VIOLET), (2.65, NIGHT), (3.2, NIGHT))      # where each colour of the morning begins


def prepare(b, clay):
    W.start(b, clay, P, HEAD_K, TILT, HINGE, GAPE, EYES, LOOK, BRONZE[1], .50, .28)


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, W.jawed(GOLD, MAW, rows=4, top=HONEY, tip=0), rows=SKULL)
    K.cheeks(f, GOLD, rows=[(-.48, (.16, .46), -.50, -.04, .07), (-.22, (.20, .72), -.58, .04, .10), (.12, (.20, .86), -.62, .08, .12), (.38, (.20, .74), -.52, .04, .10)])
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, GOLD), GOLD, BRONZE, BRONZE, PIT, fall=-15, slant=-15, s=1.42)
    K.brow(f, HONEY, ((.04, -.80, .38), (.26, -.74, .47), (.62, -.44, .62), (.94, .02, .76)), .15, .10)
    # the beak: a hooked blade above that grows out of the mask, one below it
    f.form([(-.40, -.24, .30, .34, .20, .09), (-.66, -.24, .24, .30, .15, .08), (-.90, -.30, .10, .20, .10, .06), (-1.08, -.42, -.10, .09, .06, .03), (-1.14, -.52, -.28, .04, .03, .01)], IVORY)
    f.form([(-.16, -.64, -.14, .30, .30, .06), (-.54, -.58, -.16, .24, .24, .06)], MAW)
    K.jaw(j, W.jawed(IVORY, MAW, IVORY, GOLD, 4, GOLD), rows=[(.0, -.92, -.40, .42, .48, .12), (-.34, -.90, -.42, .38, .44, .12), (-.64, -.76, -.42, .25, .31, .09), (-.88, -.62, -.40, .11, .15, .05), (-.97, -.54, -.42, .05, .08, .02)])
    # the wreath: two rows of straight rays that lie back over the body
    for r, y, n, long, wide, cols, lean, odd in ((1.24, .62, 15, 2.05, .37, (tone((255, 150, 74)), GOLD, HONEY), .52, .72), (1.12, .34, 15, 1.02, .34, (tone((214, 70, 116)), ROSE, PEACH), .34, .84)):
        for i in range(n):
            a = 2 * math.pi * (i + (.5 if n * r > 17.5 else 0)) / n
            d = X.unit((math.sin(a), lean, math.cos(a)))
            o, l = P + (math.sin(a) * r, y, .02 + math.cos(a) * r), long * (1 if i % 2 else odd)
            clay.tube("Rays", [o - d * .30, o + d * l * .30, o + d * l * .66, o + d * l], [(wide * .55, .10), (wide, .16), (wide * .72, .12), (wide * .12, .03)], (0, -1, 0), list(cols), n=4)


def body(clay):
    cuts = [at_y(y) for y, _ in DAWN[:-1]] + [1.0]
    W.trunk(clay, "Body", TRUNK, cuts, lambda t, a: [c for y, c in DAWN if at_y(y) <= t + 1e-6][-1], n=12, ends=(.9, .5))
    for i in range(3):                                      # gills: curved plates of gold with light behind them
        t = at_y(-1.02 + .42 * i)
        h = 24 - 3 * i
        W.lay(clay, "BodyGlow", TRUNK, [(t + .034, 90 - h * .9), (t + .022, 90), (t + .034, 90 + h * .9)], [(.03, .05), (.10, .07), (.03, .05)], SHINE, n=4)
        W.lay(clay, "Body", TRUNK, [(t + .012, 90 - h), (t, 90 - h * .4), (t, 90 + h * .4), (t + .012, 90 + h)], [(.05, .06), (.13, .13), (.13, .13), (.05, .06)], GOLD)
    for s in (1, -1):                                       # a ridge of golden plates over the brow and below the chin
        for a, l in ((152, .62), (134, .95), (116, .70), (99, 1.05), (84, .66)):
            y = C[1] + math.cos(math.radians(a)) * 2.86
            d = X.unit((0, math.cos(math.radians(a)) * .9, s * math.sin(math.radians(a))))
            p = TRUNK.at(at_y(y), 0 if s > 0 else 180)
            clay.tube("Body", [p - d * .22, p + d * l * .30, p + d * l * .70 + (0, .05, 0), p + d * l * 1.08 + (0, .16, 0)], [(l * .26, .10), (l * .36, .16), (l * .26, .11), (l * .05, .03)], (1, 0, 0), [BRONZE, GOLD, HONEY])
    # the two pairs of blades, taller than the body, bones of light in them, a clasp round each root
    for tag, s in (("T", 1), ("B", -1)):
        n, o = "Fin" + tag, C + A((0, 1.15, 2.62 * s))
        for y, l, w, lean in ((.0, 5.0, 1.02, .30), (1.02, 3.3, .66, .62)):
            d, p, e = X.unit((0, lean, s)), o + A((0, y, -.20 * s)), A((0, 1.0, 0))
            W.fin(clay, n, [p, p + d * l * .40, p + d * l * .72 + e * .20 * w, p + d * l * .90 + e * .44 * w, p + d * l + e * .72 * w], [1.3 * w, 1.96 * w, 1.5 * w, .84 * w, .10 * w], (1, 0, 0), BLADE, m=7, thick=.24, lead=[GOLD], slim=.72)
            for q in (.30, .46, .60) if y == 0 else (.34, .52):
                g, h = p + d * l * q + e * (.10 + .22 * q), X.unit(d + (0, .22, 0))
                clay.tube(n + "Glow", [g - h * .1, g + h * l * .08, g + h * l * .20], [(.02, .12), (.095, .33 if y == 0 else .24), (.02, .10)], (1, 0, 0), SHINE, n=4)
        g = o + X.unit((0, .30, s)) * .95
        clay.tube(n, [g + A((0, q, 0)) for q in (-1.12, -.62, .70, 1.10)], [(.14, .12), (.42, .17), (.42, .17), (.14, .12)], (0, 0, 1), GOLD)
    # side fins: fans of five short blades
    o = A((1.10, .25, 5.05))
    for i in range(5):
        d = X.unit((.95, .55 + .10 * i, math.sin(math.radians(38 - 30 * i)) * 1.1))
        e, l = np.cross(d, (.3, -1, 0)) * -1, (1.7, 2.2, 2.4, 2.1, 1.6)[i]
        p = o + (0, .06 * i, .12 * (2 - i))
        W.fin(clay, "FinL", [p, p + d * l * .5, p + d * l], [.40, .74, .46, .07], np.cross(d, e), [VIOLET, BLUE, PALE, WHITE], m=4, thick=.34, back=e, lead=[GOLD], twin=True)
    # the hem: seven leaves of night, a rim of gold round each
    for i in range(7):
        a = math.radians(-72 + 24 * i)
        d = A((0, math.cos(a), math.sin(a)))
        p, l = C + d * (0, 2.62, 2.80), (1.45, 1.75, 2.0, 2.25, 2.0, 1.75, 1.45)[i]
        q = p + A((.05 * (-1) ** i + .011 * i, 0, 0))
        cols = [BLUE, GOLD, VIOLET, NIGHT, NIGHT] if i % 2 == 0 else [ROSE, GOLD, BLUE, VIOLET, VIOLET]
        at, wide = (-.30, .34 * l, .44 * l, .78 * l, .94 * l, l), (.52, .60, .62, .68, .56, .30)
        clay.tube("Tail", [q + d * t for t in at], [(w, .14 if k < 5 else .08) for k, w in enumerate(wide)], (1, 0, 0), cols)
        clay.tube("Tail", [q + d * (t + .05 * (k > 3) + .06 * (k < 1)) for k, t in enumerate(at)], [(w + .085, .062 - .004 * k) for k, w in enumerate(wide)], (1, 0, 0), GOLD)
    for i, (a, r, z, q) in enumerate(((.35, 3.9, 2.5, .90), (2.7, 3.9, 8.7, .74), (4.9, 3.6, 1.9, .62))):       # block clouds that drift round it
        c = A((math.cos(a) * r, .4 + math.sin(a) * r, z))
        for x, y, h, sx, sy, sz in ((0, 0, 0, .80, .66, .34), (-.82, .08, -.09, .50, .46, .21), (.84, -.06, -.07, .54, .48, .23), (.16, .06, .40, .46, .42, .22)):
            clay.add("Clouds", c + A((x, y, h)) * q, A((sx, sy, sz)) * q, tone=CLOUD, bev=.12 * q)


def sculpt(b, clay):
    head(b, clay)
    body(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    enamel, night = ((176, 52, 96), (255, 126, 150), (255, 214, 190)), ((40, 30, 112), (84, 66, 200), (150, 140, 250))
    K.spark(b, f.at(EYES), f.R @ LOOK, .056)
    for x, z, long, w in ((0, .60, 1.25, .34), (.33, .54, .95, .27), (-.33, .54, .95, .27)):                    # three rays over the brow, a stone at their foot
        o = X.unit((x * .3, -1, .45))
        put("Head", X.scale(W.touch(clay, "Head", f.at((x, -.45, z)), o) + o * .05, o, X.unit((x, .10, 1)), long, w, "gold", .10))
    o = X.unit((0, -1, .35))
    set_, stone = X.jewel(W.touch(clay, "Head", f.at((0, -.55, .56)), o) + o * .10, o, .22, GLOW, "gold", 8, long=1.25)
    put("Head", set_)
    put("HeadGlow", stone)
    for s in (1, -1):
        o = X.unit((.62 * s, -1, 0))                        # enamel on the cheeks
        put("Head", X.plate(W.touch(clay, "Head", f.at((.60 * s, -.30, -.18)), o) + o * .03, o, (-.10 * s, 0, -1), .24, .66, enamel, .07, .25))
        for y, z, r in ((1.62, 6.85, .27), (1.72, 5.75, .36), (1.62, 4.55, .27), (.95, 7.15, .20), (.95, 4.00, .20)):         # windows in the flank
            frame, light = X.panel(W.touch(clay, "Body", (0, y, z), (s, 0, 0)), TRUNK.out(at_y(y), 90 * s) * .6 + A((.4 * s, 0, .10 * (z - 5.4))), r, GLOW, night, "gold", int(z * 10), long=1.15)
            put("Body", frame)
            put("BodyGlow", light)
        for z, r in ((7.0, .24), (6.45, .34), (5.75, .26), (5.05, .32), (4.35, .24), (3.8, .28)):                # stars on its night side
            o = X.unit((s * .75, .7, 0))
            b.solid("BodyGlow", [F.gem(W.touch(clay, "Body", (.45 * s, 2.55, z), o) + o * .04, o, 4, r, r * .30, .09)], GLOW)
        m = (lambda q: q) if s > 0 else G.mirror
        put("FinL" if s > 0 else "FinR", m(G.place(G.jewel(.38, (255, 126, 150), G.GOLD, None, 8), (1.52, .10, 5.05), (1, -.55, 0))))
    for tag, s in (("T", 1), ("B", -1)):
        g = C + A((0, 1.15, 2.62 * s)) + X.unit((0, .30, s)) * .95
        for e in (1, -1):
            st, gl = G.split(G.place(G.jewel(.26, None, G.GOLD, GLOW, 5), g + (.45 * e, 0, 0), (e, 0, 0)), GLOW)
            put("Fin" + tag, st)
            put("Fin" + tag + "Glow", gl)
    for i in range(7):                                      # a star in each leaf of the hem
        a = math.radians(-72 + 24 * i)
        d = A((0, math.cos(a), math.sin(a)))
        b.solid("TailGlow", [F.gem(C + d * (0, 2.62, 2.80) + d * (1.45, 1.75, 2.0, 2.25, 2.0, 1.75, 1.45)[i] * .62 + (.05 * (-1) ** i + .011 * i, 0, 0), (1, 0, 0), 4, .34, .11, .22)], GLOW)
    way = X.unit((.75, -.25, -.55))
    put("Body", G.spear(W.touch(clay, "Body", C + (0, 1.0, .4), -way), way, 2.3, wrap=(255, 126, 150), metal=G.GOLD))      # somebody once tried to hold the morning
    put("Body", G.barnacles(W.comb(clay, "Body"), [(1.1, .9, 3.2), (-1.2, .2, 7.7)], .20, [(0, (150, 130, 170)), (1, (250, 250, 255))], (44, 36, 120)))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
