"""LanceSwordfish, version B "all blocks": a knight of the sea from few closed pieces. A slender closed trunk, fins like swords with an edge of light, a sail like a banner on seven
poles. Things: the helmet of steel and gold with its cheek plates, the lance with the band of water and the band of light, lames and belly plates, the cloth with the star, the
belt, shoulder plates, lappets and pennons.
It leans back as a whole: prepare() sets the carved one upright, gear() leans everything back at the end (the grey picture shows it upright).
    python tools/art/turn.py tools/art/beasts_form/B/LanceSwordfish.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _swimmers as W  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "LanceSwordfish", "round", 1.0, 1.0, 3.1, .06
FACE = 5.2
CLOSE = [("Body", 8.4, 10, 90), ("WingL", 7.0, 30, 40), ("Tail", 7.0, 10, 70), ("Jaw", 4.4, 0, 20), ("Body", 11.0, 34, 150)]
POSE = {"Head": (6, 0, 10), "Jaw": (-12, 0, 0), "WingL": (0, 20, 0), "WingR": (0, 20, 0), "FinL": (0, 16, 0), "Tail": (0, 0, 22), "Sail": (0, 0, 6)}
SHADE = .75
SKIN = K.fur((134, 188, 255), (56, 116, 248), (32, 66, 188), (20, 30, 100))
SKY, BLUE, DEEP, NIGHT = SKIN(.60), SKIN(.05), SKIN(-.45), SKIN(-.95)
PALE = K.fur((250, 252, 255), (226, 236, 252), (168, 188, 232), (100, 124, 190))
WHITE, UNDER = PALE(.10), PALE(-.30)
IRON = K.fur((250, 252, 255), (206, 220, 248), (142, 160, 214), (84, 100, 170))
STEEL, STEEL2 = IRON(.12), IRON(-.25)
GOLD = ((255, 232, 140), (252, 194, 70), (190, 118, 40))
BONE = ((255, 255, 252), (246, 248, 250), (196, 206, 228))
GUM = ((184, 60, 116), (150, 40, 92), (100, 24, 62))
MAW = ((122, 32, 84), (96, 20, 66), (62, 12, 44))
PIT = ((30, 38, 104), (20, 26, 84), (12, 16, 56))
GLOW = (255, 226, 96)
SHINE = (GLOW,) * 3
BLADE = [DEEP, DEEP, BLUE, BLUE, SKY]
P, HEAD_K, TILT, HINGE, GAPE = A((0, -1.85, 3.12)), 1.55, 4, A((0, .0, -.28)), 28
LOOK, EYES = X.unit((.58, -.81, .05)), A((.60, -.76, .20))
SKULL = [(.48, -.40, .60, .64, .42, .13), (.04, -.34, .70, .76, .48, .16), (-.40, -.22, .57, .68, .40, .14), (-.80, -.15, .41, .54, .31, .11), (-1.18, -.12, .26, .43, .22, .08), (-1.48, -.10, .15, .27, .13, .05)]
UPPER = [(.68, -.24, -.17), (.62, -.62, -.15), (.44, -1.16, -.13), (.22, -1.42, -.12), (0, -1.48, -.11)]
LOWER = [(.60, -.24, -.24), (.54, -.62, -.23), (.36, -1.14, -.21), (.18, -1.36, -.21), (0, -1.42, -.21)]
LINE = [(0, -1.9, 3.12), (0, -1.1, 3.16), (0, -.2, 3.18), (0, .9, 3.14), (0, 1.9, 3.08), (0, 2.8, 3.02), (0, 3.4, 3.0)]
SIZE = [(.96, 1.10, 1.06), (1.24, 1.40, 1.36), (1.30, 1.50, 1.44), (1.12, 1.32, 1.24), (.76, .96, .88), (.42, .56, .52), (.24, .36, .36)]
TRUNK = W.Hull(LINE, SIZE, .94)
at_y = lambda y: float(np.interp(y, [p[1] for p in LINE], np.linspace(0, 1, 7)))                                # noqa: E731
POLES = [(0, y, 4.44 - .05 * i) for i, y in enumerate((-1.15, -.72, -.24, .26, .76, 1.22, 1.62))]
TOPS = [(0, -1.25, 7.2), (0, -.15, 8.55), (0, 1.25, 8.95), (0, 2.65, 8.5), (0, 3.65, 7.6), (0, 4.2, 6.55), (0, 4.25, 5.55)]


def prepare(b, clay):
    from beasts import _s15_sea as Y
    Y.lean(b, 21, (0, 0, 3))
    W.start(b, clay, P, HEAD_K, TILT, HINGE, GAPE, EYES, LOOK, DEEP[1], .42, .23, keep=("Lance", "Wake", "Pennon"))
    p = b.pet.parts["Lance"]                                # the sword is what it is named for: twice as thick, white with golden grooves instead of sky on sky
    v = A([tuple(q) for q in p.verts])
    way = np.linalg.svd(v - v.mean(0), full_matrices=False)[2][0]
    way = way if way @ (v[np.argmax(np.linalg.norm(v - A(tuple(p.pivot)), axis=1))] - A(tuple(p.pivot))) > 0 else -way
    at = (v - A(tuple(p.pivot))) @ way
    for q, w, t in zip(p.verts, v, at):
        c = A(tuple(p.pivot)) + way * t
        q[:] = c + (w - c) * float(np.interp(t, (1.0, 1.8), (1.15, 2.1)))
    for i, f in enumerate(p.faces):
        c, t = A(p.cols[i], float), at[list(f)].mean()
        if t > 1.0:
            light = c.reshape(-1, 3).mean() / 255
            p.cols[i] = (255, 206, 84) if light < .52 else (255, 252, 240)


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, W.jawed(BLUE, MAW, rows=5, top=SKY, tip=1), rows=SKULL)
    K.cheeks(f, STEEL, rows=[(-.94, (.20, .60), -.24, .0, .06), (-.50, (.20, .80), -.36, .06, .09), (.0, (.20, .93), -.52, .10, .12), (.46, (.20, .88), -.54, .08, .12), (.62, (.20, .70), -.44, .02, .10)])
    W.lips(f, WHITE, GUM, [(-1.55, (.0, .24), -.15, .01, .03), (-1.36, (.0, .40), -.17, .02, .04), (-.96, (.16, .56), -.20, -.01, .05), (-.52, (.20, .74), -.24, -.06, .05), (-.20, (.20, .84), -.28, -.12, .04)])
    K.jaw(j, W.jawed(STEEL, MAW, GUM, STEEL2, 5, STEEL2), rows=[(.08, -.74, -.27, .54, .64, .14), (-.40, -.72, -.26, .52, .63, .14), (-.90, -.60, -.23, .39, .47, .11), (-1.26, -.48, -.21, .24, .31, .08), (-1.42, -.42, -.21, .15, .20, .05), (-1.48, -.38, -.24, .11, .14, .02)])
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, BLUE), BLUE, DEEP, NIGHT, PIT, fall=-17, slant=-16, s=1.22)
    K.brow(f, SKY, ((.07, -1.18, .30), (.36, -1.00, .44), (.72, -.62, .62), (.98, -.20, .74)), .12, .085)
    # the helmet: a cap of steel in one piece, a ridge and a guard of gold, a gold rim on cap and cheeks
    f.form([(.74, .42, .98, .72, .26, .12), (.40, .40, 1.08, .86, .32, .16), (-.06, .46, 1.10, .88, .34, .16), (-.44, .60, .98, .66, .32, .12), (-.58, .66, .88, .52, .28, .08)], STEEL)
    W.tube(f, [(0, .78, .98), (0, .30, 1.14), (0, -.20, 1.13), (0, -.60, .92)], [(.05, .05), (.085, .09), (.085, .09), (.06, .05)], (0, -.2, 1), GOLD, twin=False)
    W.tube(f, [(0, -.72, .52), (0, -1.10, .36), (0, -1.40, .24), (0, -1.62, .16)], [(.07, .05), (.15, .09), (.11, .08), (.04, .04)], (0, -.4, 1), GOLD, twin=False)
    W.tube(f, [(.80, .66, .46), (.92, .30, .48), (.92, -.10, .52), (.70, -.46, .64), (.50, -.60, .72)], [(.045, .04), (.06, .06), (.06, .06), (.06, .06), (.04, .04)], (1, -.2, .3), GOLD)
    W.tube(f, [(.80, .56, .06), (.94, .20, .09), (.88, -.20, .08), (.68, -.70, .03), (.56, -.94, .0)], [(.04, .04), (.055, .05), (.055, .05), (.05, .05), (.03, .03)], (1, -.2, .4), GOLD)
    for way, q, z in (((.62, .85, .66), 1.6, .52), ((.80, .90, .15), 1.15, .22)):                              # wings of the helmet
        o, d = f.at((.84, .24, z)), f.R @ X.unit(way)
        e = f.R @ A((0, .3, -1.0))
        W.fin(clay, "Head", [o - d * .1, o + d * q * .5, o + d * q], [.42 * q, .56 * q, .06], np.cross(d, e), [STEEL2, STEEL, WHITE], m=3, thick=.30, back=e, lead=[GOLD], twin=True)
    W.teeth(f, "HeadFace", UPPER, 7, .062, .28, BONE, grow=(.55, 1))
    W.teeth(j, "JawFace", LOWER, 7, .060, .27, BONE, down=(0, 0, 1), grow=(.52, 1), lean=.08)
    W.tube(j, [(0, -.20, -.27), (0, -.70, -.21), (0, -1.10, -.21)], [(.26, .04), (.27, .06), (.12, .03)], (0, 0, 1), GUM, twin=False)
    W.spike(clay, "Jaw", [j.at(p) for p in ((0, -.96, -.50), (0, -1.02, -.80), (0, -.90, -1.10))], (1, 0, 0), .10 * HEAD_K, [GOLD, STEEL], tip=.12, flat=.7)


def ringed(clay, ys, ks, tone):
    """a hoop of armour round the trunk: ys = where, ks = how far it stands off (1 = on the skin)"""
    ring = lambda y, k: [TRUNK.at(at_y(y), 30 * (i - .5), k=k / math.cos(math.pi / 12)) for i in range(12)]    # noqa: E731
    clay.form("Body", [ring(y, k) for y, k in zip(ys, ks)], tone, k=len(clay.forms))


def body(clay):
    W.trunk(clay, "Body", TRUNK, (.0, .14, .30, .48, .66, .84, 1.0), lambda t, a: UNDER if a > 140 else WHITE if a > 105 else SKY if a < 40 else BLUE, n=12)
    W.lay(clay, "Body", TRUNK, [(.06, 52), (.18, 50), (.32, 48), (.44, 46)], [(.10, .05), (.36, .18), (.32, .15), (.08, .04)], SKY, lift=-.03)
    for y, w in ((1.62, .34), (2.14, .31), (2.62, .27), (3.02, .22)):       # lames that slide under each other, each with a rim of gold and a keel on its back
        ringed(clay, [y - w * .95, y - w * .6, y + w * .6, y + w], (1.10, 1.14, 1.09, 1.02), STEEL)
        ringed(clay, [y - w * 1.20, y - w * 1.08, y - w * .80, y - w * .70], (1.08, 1.21, 1.21, 1.08), GOLD)
        p, k = TRUNK.at(at_y(y), 0), np.interp(y, [q[1] for q in LINE], [q[1] for q in SIZE])
        W.spike(clay, "Body", [p + (0, -.10, -.02), p + (0, .16, .24 * k), p + (0, .44, .44 * k)], (1, 0, 0), .16, [STEEL, GOLD], tip=.14, flat=1.2)
    # the banner: seven golden poles, fields of blue and white between them
    for i in range(6):
        W.fan(clay, "Sail", [(POLES[i], TOPS[i]), (POLES[i + 1], TOPS[i + 1])], (1, 0, 0), [WHITE, WHITE, WHITE] if i % 2 else [DEEP, BLUE, SKY], .085, sag=.15)
    for a, z in zip(POLES, TOPS):
        W.fan(clay, "Sail", [(a, z)], (1, 0, 0), [WHITE], spine=GOLD, wide=.13, over=.08, slim=.62)
    # the great swords, a dagger over each, a second pair behind
    kw = dict(up=(0, 0, 1), tones=BLADE, lead=[NIGHT, DEEP, DEEP, BLUE], glow=SHINE, twin=True)
    W.fin(clay, "WingL", [(.92, -.82, 2.72), (2.20, -.55, 1.98), (3.55, .55, 1.62), (4.55, 2.35, 1.80)], [1.45, 1.55, 1.15, .10], m=6, thick=.17, rays=((-.20, -.10, .80),), rim=.22, **kw)
    W.fin(clay, "WingL", [(1.02, -.45, 3.10), (2.05, .05, 3.15), (2.95, 1.05, 3.42), (3.45, 2.30, 3.95)], [.85, .90, .66, .08], m=5, thick=.20, rim=.16, **kw)
    W.fin(clay, "FinL", [(.62, 1.20, 2.60), (1.45, 1.60, 1.78), (2.35, 2.50, 1.38), (2.95, 3.75, 1.50)], [.95, 1.05, .74, .08], m=5, thick=.20, rays=((-.16, -.06, .76),), rim=.19, **kw)
    # the tail: a crescent like a halberd
    clay.tube("Tail", [(0, 3.05, 3.0), (0, 3.40, 3.0), (0, 3.80, 3.0), (0, 4.15, 3.0)], [(.24, .34), (.27, .38), (.22, .44), (.13, .60)], (0, 0, 1), [BLUE, BLUE, DEEP])
    kw.update(up=(1, 0, 0), twin=False)
    W.fin(clay, "Tail", [(0, 3.70, 2.90), (0, 4.25, 4.15), (0, 5.05, 5.35), (0, 6.15, 6.10)], [1.0, 1.22, .86, .10], m=6, thick=.18, rays=((-.16, -.06, .76),), rim=.24, **kw)
    W.fin(clay, "Tail", [(0, 3.70, 3.08), (0, 4.20, 1.95), (0, 4.90, .95), (0, 5.80, .35)], [1.0, 1.15, .78, .10], m=6, thick=.18, rim=.24, **kw)


def sculpt(b, clay):
    head(b, clay)
    body(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G
    from beasts import _s15_sea as Y
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    royal = [(0, (20, 30, 104)), (.5, (44, 84, 214)), (1, (96, 150, 255))]
    steel = [(0, (84, 100, 170)), (.45, (200, 216, 246)), (1, (255, 255, 255))]
    K.spark(b, f.at(EYES), f.R @ LOOK, .046)
    put("Body", K.drape(clay.edges("Body", -.62, 1.10), -.62, 1.10, 2.72, 2.30, .07, (44, 84, 214), (255, 200, 70), .12)[0])      # the cloth with the star it fights for
    for y, w in ((1.05, .52), (.42, .62), (-.22, .68), (-.86, .66), (-1.46, .56)):      # plates under the belly, the front one on the next
        z = W.touch(clay, "Body", (0, y - .1, 3), (0, 0, -1))[2]
        put("Body", X.plate((0, y - .50, z - .04), (0, -.16, -1), (0, 1, 0), w, .86, ((96, 112, 176), (190, 206, 240), (255, 206, 92)), .08, .14, ridge=y > -.5, rivets=True))
    skin = W.comb(clay, "Body")
    solid, light = G.split(G.belt(skin, (0, -1.02, 3.16), (0, 1, 0), .30, [(0, (20, 26, 84)), (1, (70, 84, 190))], G.GOLD, light=GLOW, jewels=(), buckle=180), GLOW)
    put("Body", solid)
    put("BodyGlow", light)
    for i in (1, 3, 5):                                     # stars woven into the blue fields, lappets that fly from two poles
        m = (A(POLES[i - 1]) + POLES[i]) * .17 + (A(TOPS[i - 1]) + TOPS[i]) * .33
        for e in (1, -1):
            b.solid("SailGlow", [F.gem(m + (.09 * e, .05, 0), (e, 0, 0), 4, .42 - .04 * i, .11, .06)], GLOW)
    for i, long in ((1, 1.7), (3, 1.4)):
        t = A(TOPS[i]) + (0, .12, .12)
        put("Sail", G.ribbon([t, t + (.12, long * .4, .16), t + (-.12, long * .8, -.10), t + (.05, long * 1.25, .06)], .21, royal if i == 1 else steel, (1, 0, .2), 40))
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else G.mirror
        p = W.touch(clay, "Body", (0, .30, 3.02), (s, 0, 0)) + (.07 * s, 0, 0)
        b.solid("Body", [F.gem(p + (.04 * s, 0, 0), (s, 0, 0), 4, .80, .24, .12)], lambda c, n: np.tile(A((238, 244, 255.0)), (len(c), 1)))
        b.solid("BodyGlow", [F.gem(p + (.08 * s, 0, 0), (s, 0, 0), 4, .46, .14, .16)], GLOW)
        solid, light = G.split(G.place(G.pauldron(.86, G.GOLD, steel, 4, light=GLOW), (1.34, -.72, 3.12), (1, -.28, .30), (0, -.35, 1)), GLOW)
        put("Wing" + tag, m(solid))
        put("Wing" + tag + "Glow", m(light))
        solid, light = G.split(G.place(G.jewel(.20, GLOW, G.GOLD, GLOW, 8), (1.00, 1.18, 2.42), (1, -.15, -.25)), GLOW)
        put("Fin" + tag, m(solid))
        put("Fin" + tag + "Glow", m(light))
        put("Tail", G.place(G.jewel(.26, (0, 0, 0), G.GOLD, (252, 254, 255)), (.26 * s, 3.86, 3.0), (s, 0, 0)))
        for y, z in ((.36, .70), (-.16, .74), (.30, -.22)):  # rivets of the helmet, light in the three breathing slits of the cheek
            o = f.R @ X.unit((s, 0, .4 if z > 0 else -.1))
            put("Head", X.stud(W.touch(clay, "Head", f.at((0, y, z)), o), o, .085, "gold"))
        for i in range(3):
            o = f.R @ A((s, -.3 * .5, 0))
            q = [W.touch(clay, "Head", f.at((0, -.12 - .17 * i, z)), o) for z in (-.12, -.27)]
            put("HeadGlow", X.beam(q[0], q[1], o, (0, 1, 0), .03, .07, GLOW))
    put("Head", *X.jewel(f.at((0, -1.02, .49)), f.R @ A((0, -.42, .9)), .17, (70, 150, 255), "gold", 8, (0, 0, 1), 1.25))
    Y.lean(b, -21, (0, 0, 3))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
