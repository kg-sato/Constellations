"""DaybreakSunfish, version B "all blocks": the morning as a fish, from few closed pieces. A high disc of a body that runs from gold over rose and blue into the night, two great
blades above and below, a hem of seven leaves, a golden fish's face with thick lips, rays that lie on the body like petals. Things: the three cast rays and the stone on its brow,
windows of light in its flanks, clasps round the blades, block clouds that drift round it.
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
LIP = ((255, 170, 150), (250, 104, 104), (196, 52, 84))
MOUTH = ((255, 236, 170), (255, 214, 120), (222, 150, 60))
LINE = (34, 16, 40)
MAW = ((170, 44, 96), (138, 30, 78), (92, 16, 54))
PIT = ((56, 34, 104), (38, 22, 80), (24, 14, 56))
CLOUD = ((255, 255, 255), (255, 240, 244), (250, 190, 206))
GLOW = (255, 224, 128)
SHINE = (GLOW,) * 3
BLADE = [VIOLET, BLUE, PALE, PALE, WHITE]
C = A((0, .35, 5.4))
P, HEAD_K, TILT, HINGE, GAPE = A((0, -2.50, 5.42)), 1.72, 0, A((0, -.30, -.40)), 5
LOOK, EYES = X.unit((.74, -.67, .04)), A((.60, -.34, .27))
SKULL = [(.44, -.82, .94, .78, .58, .24), (.10, -.86, .98, .80, .60, .26), (-.24, -.72, .84, .70, .52, .24), (-.54, -.50, .60, .52, .40, .19), (-.80, -.26, .36, .36, .28, .13), (-1.00, -.13, .17, .23, .18, .08), (-1.05, -.08, .10, .15, .12, .04)]
SPAN = ((-2.7, .84, 1.02), (-2.0, 1.18, 1.62), (-1.2, 1.37, 2.32), (-.4, 1.45, 2.86), (.35, 1.46, 3.10), (1.2, 1.40, 2.98), (2.0, 1.18, 2.50), (2.7, .80, 1.74), (3.2, .38, .90))
TRUNK = W.Hull([(0, y, 5.4) for y, _, _ in SPAN], [(w, h) for _, w, h in SPAN], .92, 32)
at_y = lambda y: float(np.interp(y, [q[0] for q in SPAN], np.linspace(0, 1, 9)))                                # noqa: E731
DAWN = ((-2.7, LIP), (-1.45, LIP), (-.52, GOLD), (-.40, ROSE), (.12, LILAC), (.55, WHITE), (.70, PALE), (1.30, BLUE), (2.05, VIOLET), (2.65, NIGHT), (3.2, NIGHT))      # where each colour of the morning begins


def prepare(b, clay):
    W.start(b, clay, P, HEAD_K, TILT, HINGE, GAPE, EYES, LOOK, BRONZE[1], .50, .28)


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    """the face of a sunfish: the disc of the body runs out into a blunt nose with a small mouth between thick lips, large eyes far to the sides, a cover over the gills"""
    f, j = b.head, b.jaw
    K.skull(f, W.jawed(GOLD, MAW, rows=6, top=HONEY, tip=2), rows=SKULL)
    K.cheeks(f, GOLD, rows=[(-.66, (.10, .30), -.46, -.16, .10), (-.36, (.16, .60), -.68, -.04, .16), (.02, (.20, .84), -.84, .02, .20), (.36, (.20, .93), -.86, .04, .20), (.45, (.20, .88), -.80, .00, .18)])
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, GOLD), GOLD, BRONZE, BRONZE, PIT, fall=-15, slant=-15, s=1.46)
    # the mouth: a dark throat, a thick lip above that falls at its corners, one below, blunt teeth behind it
    f.form([(-.30, -.66, -.10, .30, .30, .08), (-.70, -.60, -.10, .27, .27, .08), (-.92, -.50, -.12, .20, .20, .06)], MAW)
    K.jaw(j, W.jawed(GOLD, MAW, LIP, HONEY, 4, HONEY), rows=[(.06, -.98, -.44, .46, .52, .16), (-.36, -.94, -.46, .38, .46, .15), (-.70, -.78, -.45, .27, .33, .11), (-.90, -.66, -.44, .18, .22, .07)])
    arc = lambda q: [(-x, y, z) for x, y, z in q[::-1]][:-1] + q                                                # noqa: E731
    w = [.045, .070, .088, .094, .088, .070, .045]
    W.tube(f, arc([(0, -1.085, -.135), (.16, -1.03, -.160), (.29, -.88, -.250), (.38, -.66, -.415)]), [(q, q) for q in w], (0, -.4, 1), MOUTH, twin=False)
    W.tube(j, arc([(0, -1.02, -.450), (.16, -.97, -.450), (.28, -.82, -.450), (.36, -.62, -.450)]), [(q, q) for q in w], (0, -.4, 1), MOUTH, twin=False)
    W.tube(f, arc([(0, -1.085, -.235), (.16, -1.03, -.255), (.30, -.88, -.340), (.41, -.60, -.52)]), [(q, q) for q in (.010, .030, .034, .036, .034, .030, .010)], (0, -.4, 1), (LINE,) * 3, twin=False, n=6)
    for x, y in ((.090, -.99), (.235, -.90)):
        W.tube(j, [(x, y, -.44), (x, y, -.31), (x * .97, y + .015, -.23)], [(.058, .045), (.050, .040), (.018, .018)], (0, -1, 0), IVORY)
    # the first light of the day: rays that lie on the body like petals, long and short ones
    for i in range(14):
        g, l = 360 * i / 14, (1.62, 1.12)[i % 2]
        at = lambda y, k=0.0: TRUNK.at(at_y(y), g, .03 + k)                                                     # noqa: E731, B023
        y0 = -2.12
        clay.tube("Rays", [at(y0), at(y0 + l * .34, .02), at(y0 + l * .70, .02), at(y0 + l, -.02)], [(.29, .08), (.36, .10), (.23, .08), (.02, .03)], TRUNK.out(at_y(y0 + l * .5), g), [HONEY, GOLD, HONEY], n=4)


def body(clay):
    cuts = [at_y(y) for y, _ in DAWN[:-1]] + [1.0]
    W.trunk(clay, "Body", TRUNK, cuts, lambda t, a: [c for y, c in DAWN if at_y(y) <= t + 1e-6][-1], n=12, ends=(.9, .5))
    for i in range(2):                                      # gills: curved plates of gold with light behind them
        t = at_y(-.62 + .36 * i)
        h = 24 - 3 * i
        W.lay(clay, "BodyGlow", TRUNK, [(t + .034, 90 - h * .9), (t + .022, 90), (t + .034, 90 + h * .9)], [(.03, .05), (.10, .07), (.03, .05)], SHINE, n=4)
        W.lay(clay, "Body", TRUNK, [(t + .012, 90 - h), (t, 90 - h * .4), (t, 90 + h * .4), (t + .012, 90 + h)], [(.05, .06), (.13, .13), (.13, .13), (.05, .06)], GOLD)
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
    # side fins: one broad blade each, with bones in it
    d = X.unit((.80, .72, .10))
    o, e = A((1.18, .20, 5.05)), X.unit((-.10, .15, -1))
    W.fin(clay, "FinL", [o, o + d * .85, o + d * 1.75 + (0, 0, .10), o + d * 2.60 + (0, 0, .34)], [.70, 1.75, 1.60, .30], np.cross(d, e), [VIOLET, BLUE, PALE, WHITE], m=6, thick=.13, back=e, lead=[GOLD], rays=((-.10, -.25, .86), (.35, .40, .80)), ray=[PALE, WHITE], twin=True, slim=.6)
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


if __name__ == "__main__":
    K.main(sys.modules[__name__])
