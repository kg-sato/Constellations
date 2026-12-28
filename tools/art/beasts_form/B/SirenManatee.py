"""SirenManatee, version B "all blocks": the queen of the Starsea from few closed pieces. A tower of a body that sweeps out into a tail, wings, fins and fluke of great waves that break in
a hook, each wave one closed piece; hair in long waves of blue and rose, the broad muzzle of a manatee with a pink lip and tusks. Things: the gate of scallop behind her head,
the crown of shells, the pearl between her hands, mail of mother-of-pearl on her breast, the string of pearls, rings of gold, the ring of light that circles her.
    python tools/art/turn.py tools/art/beasts_form/B/SirenManatee.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _swimmers as W  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "SirenManatee", "slit", 1.0, 1.0, 5.6, .03
FACE = 5.6
CLOSE = [("Body", 9.0, 8, 90), ("ArmL", 5.4, 14, 20), ("Tail2", 7.0, 10, 70), ("Jaw", 4.6, 0, 20), ("Body", 15.0, 24, 150)]
POSE = {"Head": (6, 0, 10), "Jaw": (-14, 0, 0), "WingL": (0, 14, 0), "WingR": (0, 14, 0), "FinL": (0, 12, 0), "ArmL": (12, 0, 0), "Tail": (0, 0, 12), "Tail2": (0, 0, 14), "Fluke": (0, 0, 12)}
SHADE = .75
SKIN = K.fur((222, 248, 255), (150, 216, 250), (84, 150, 226), (44, 76, 172))
ICE, MIST, AQUA, SEA = SKIN(.60), SKIN(.0), SKIN(-.55), SKIN(-.95)
ROSY = K.fur((255, 246, 250), (255, 206, 226), (240, 140, 186), (166, 50, 116))
MILK, BLUSH, ROSE = ROSY(.40), ROSY(.0), ROSY(-.45)
PINK, WINE = ((250, 128, 176), (238, 84, 146), (170, 44, 106)), ((176, 48, 116), (142, 30, 94), (96, 16, 66))
WHITE = ((255, 255, 255), (244, 250, 255), (198, 222, 246))
tone = lambda c: (tuple(q + (255 - q) * .25 for q in c), c, tuple(q * .74 for q in c))                          # noqa: E731
DEEP, OCEAN, WAVE, SPRAY = (tone(c) for c in ((40, 74, 176), (46, 128, 216), (84, 188, 240), (168, 228, 252)))
WATER, WATER2 = [DEEP, OCEAN, OCEAN, WAVE, WAVE, SPRAY, WHITE, WHITE], [WINE, PINK, PINK, tone((255, 150, 190)), tone((255, 150, 190)), tone((255, 204, 222)), WHITE, WHITE]
HAIR, HAIR2 = [DEEP, OCEAN, OCEAN, WAVE, WAVE, SPRAY, SPRAY, WHITE], [WINE, PINK, PINK, PINK, tone((255, 150, 190)), tone((255, 150, 190)), tone((255, 204, 222)), WHITE]
GOLD = ((255, 242, 164), (252, 202, 86), (188, 114, 40))
IVORY = ((255, 255, 250), (255, 248, 232), (226, 202, 180))
MAW = ((146, 36, 104), (116, 24, 84), (78, 14, 56))
PIT = ((38, 40, 112), (26, 28, 88), (16, 18, 60))
GLOW = (255, 226, 116)
P, HEAD_K, TILT, HINGE, GAPE = A((0, -1.62, 7.66)), 1.50, 6, A((0, -.15, -.36)), 28
LOOK, EYES = X.unit((.58, -.81, .06)), A((.50, -.68, .23))
SKULL = [(.60, -.46, .66, .56, .40, .13), (.16, -.44, .73, .68, .46, .17), (-.30, -.34, .69, .63, .41, .16), (-.66, -.31, .51, .55, .30, .12), (-1.00, -.31, .34, .57, .30, .12), (-1.34, -.30, .23, .51, .27, .10), (-1.54, -.24, .12, .36, .19, .06)]
LINE = F.curve([(0, -1.42, 7.35), (0, -1.12, 6.70), (0, -.72, 5.90), (0, -.32, 4.90), (0, .10, 3.90), (0, .70, 2.95), (0, 1.60, 2.18)], 9)
SIZE = F.curve([(.74, .70), (.86, .81), (1.36, 1.08), (1.60, 1.31), (1.58, 1.33), (1.30, 1.12), (.98, .90)], 9)
TAIL = F.curve([(0, 1.35, 2.35), (.10, 2.45, 1.55), (.42, 3.70, 1.20), (.95, 4.90, 1.55), (1.35, 5.70, 2.60), (1.35, 5.95, 3.80)], 12)
SLIM = np.interp(np.arange(13), (0, 4, 8, 12), (1.02, .78, .52, .34))
BACK = [X.unit((.35 if i > 6 else 0, 0 if i < 6 else -.75, 1)) for i in range(13)]                # where the back of the tail looks
TUSK = F.curve([(.44, -1.20, -.24), (.62, -1.46, -.66), (.67, -1.56, -1.12), (.58, -1.84, -1.60)], 6)
SHELL = [(0, (138, 28, 92)), (.20, (238, 84, 146)), (.50, (255, 150, 190)), (.78, (255, 204, 222)), (1, (255, 255, 255))]
WINGS = (("Wing", (1.05, .10, 6.05), (.05, -1, .12), 36, 104, (5.9, 6.2, 5.5, 4.6, 3.5), .150, WATER), ("Fin", (1.25, .55, 4.35), (.10, -1, -.05), 96, 146, (3.7, 3.5, 2.8), .165, WATER2))
FOAM = []


def prepare(b, clay):
    W.start(b, clay, P, HEAD_K, TILT, HINGE, GAPE, EYES, LOOK, AQUA[1], .42, .23, keep=("Pearl", "Rings", "Collar", "Crown"))
    FOAM.clear()


# ------------------------------------------------------------------------------------------------ the animal

def wave(clay, part, path, out, wide, high, cols, shape=(.44, .84, .98, 1, .92, .80, .62, .40, .06), twin=False):
    """one closed wave or lock of water along a path that ends in its hook"""
    c = F.curve(path, len(shape) - 1)
    clay.tube(part, c, [(wide * q, high * (.45 + .55 * q)) for q in shape], out, cols, twin=twin, n=4)


def waves(clay, part, at, look, start, end, longs, wide, cols, up=(0, 0, 1), hook=1.0, lap=.045, high=.26, spread=.10, twin=False, foam=False):
    """a wing of water: waves side by side like the feathers of a bird (the places as in _s15_sea.wave_fan)"""
    from beasts import _s15_sea as Y
    x, y, z = Y.axes(look, up)
    side = 1 if hook > 0 else -1
    for i, long in enumerate(longs):
        a = math.radians(start + (end - start) * i / max(len(longs) - 1, 1))
        d, s = x * math.sin(a) + y * math.cos(a), (y * math.sin(a) - x * math.cos(a)) * side
        o = A(at, float) - s * spread * i * side - z * lap * i * long * .3
        p = [o + d * u * long + s * v * long * abs(hook) + z * (.10 * long * math.sin(u * 2.6)) for u, v in Y.HOOK]
        w = wide * long ** .8
        wave(clay, part, p, z, w, w * high * .85, cols, twin=twin)
        if foam:
            c = F.curve(p, 16)
            FOAM.append((part, c[14] + X.unit(c[14] - o) * w * .30 + X.unit(c[13] - c[11]) * w * .2, .24 * w ** .5))


def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, W.jawed(MIST, MAW, rows=6, top=ICE, tip=0), rows=SKULL)
    K.cheeks(f, MIST, rows=[(-.80, (.20, .56), -.38, -.02, .06), (-.36, (.20, .78), -.48, .05, .09), (.10, (.20, .90), -.58, .11, .12), (.48, (.20, .76), -.54, .07, .11)])
    W.lips(f, PINK, WINE, [(-1.61, (.0, .33), -.37, -.22, .04), (-1.38, (.0, .56), -.40, -.19, .06), (-.96, (.20, .65), -.41, -.20, .06), (-.52, (.20, .76), -.44, -.24, .06), (-.18, (.20, .84), -.48, -.31, .05)])
    K.jaw(j, W.jawed(MIST, MAW, PINK, MILK, 4, MILK), rows=[(.02, -.88, -.38, .50, .62, .15), (-.44, -.86, -.39, .50, .62, .15), (-.92, -.72, -.39, .42, .54, .12), (-1.28, -.59, -.37, .26, .36, .09), (-1.44, -.50, -.40, .17, .24, .05)])
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, MIST), MIST, OCEAN, DEEP, PIT, fall=-16, slant=-15, s=1.20)
    K.brow(f, ICE, ((.08, -.98, .36), (.32, -.86, .47), (.62, -.54, .60), (.86, -.10, .73)), .125, .085)
    W.mark(f, [(0, -1.40, .20), (0, -1.02, .345), (0, -.66, .52), (0, -.44, .63)], [(.07, .025), (.13, .035), (.15, .035), (.06, .025)], (0, -.4, 1), tone((255, 150, 190)), twin=False)       # a rose stripe down the muzzle
    for s in (1, -1):
        W.mark(f, [(.12 * s, -1.50, .10), (.18 * s, -1.50, .06), (.23 * s, -1.50, -.01)], [(.02, .03), (.05, .035), (.02, .03)], (0, -1, .1), PIT, twin=False)
    W.tube(j, [(0, -.20, -.40), (0, -.70, -.34), (0, -1.06, -.34), (0, -1.24, -.37)], [(.34, .05), (.35, .07), (.25, .06), (.10, .03)], (0, 0, 1), tone((255, 150, 190)), twin=False)
    W.teeth(f, "HeadFace", [(.66, -.30, -.42), (.60, -.78, -.39), (.52, -1.20, -.38), (.28, -1.50, -.36), (0, -1.55, -.35)], 7, .062, .22, IVORY, grow=(.8, .9))
    W.teeth(j, "JawFace", [(.56, -.30, -.39), (.52, -.76, -.39), (.40, -1.16, -.38), (.22, -1.38, -.38), (0, -1.43, -.38)], 7, .060, .20, IVORY, down=(0, 0, 1), grow=(.8, .9))
    W.spike(clay, "Head", [f.at(p) for p in TUSK], f.R @ A((.3, .6, 0)), .155 * HEAD_K, IVORY, twin=True, tip=.12, full=1.6)
    for q, a in ((.95, .35), (.70, .02), (.66, -.30)):      # ears like fins
        o, d, e = f.at((.72, .06, a * .6)), f.R @ X.unit((1, .55, .30 + a)), f.R @ A((0, .3, -1.0))
        l = 1.25 * q + .12
        W.fin(clay, "Head", [o, o + d * l * .5, o + d * l], [.50 * q, .66 * q, .07], np.cross(d, e), [WINE, PINK, tone((255, 150, 190)), WHITE], m=4, thick=.26, back=e, lead=[GOLD], twin=True)
    # long waves of hair that fall from under the crown over the shoulders and flick out at their ends
    base = A(((.34, .10, .82), (.92, .06, .55), (1.12, -.02, -.30), (1.02, -.22, -1.15), (1.30, -.40, -2.00), (1.28, -.46, -2.75), (1.72, -.50, -3.20)))
    for i, (cut, cols) in enumerate(((.94, HAIR), (1.0, HAIR2), (.92, HAIR), (.80, HAIR2), (.66, HAIR))):
        p = base + np.linspace(0, 1, 7)[:, None] ** .7 * A((.30 * i, .15 * i, .10 * i)) + A((.02 * i, .07 * i, .0))
        c = F.curve(p, 24)[:int(24 * cut) + 1]
        c = np.vstack([c[::4], c[-1:] + [[.30 * HEAD_K, 0, .12 + .06 * i]]])
        wave(clay, "Hair", [f.at(q) for q in c], X.unit((.5, -1, .30)), .36, .15, cols, (.60, .92, .86, .96, 1, .92, .84, .56, .08), twin=True)


def body(clay):
    skin = lambda i, a: AQUA if a < 40 else MIST if a < 95 else ICE if a < 135 else (BLUSH, MILK)[i % 2]         # noqa: E731
    W.limb(clay, "Body", LINE, [(0, 1, 0)] * 10, SIZE, skin, n=12)
    clay.tube("Body", [(.50, -.82, 6.45), (.98, -.66, 5.95), (1.22, -.62, 5.35), (1.10, -.62, 4.85)], [(.24, .22), (.52, .48), (.50, .46), (.20, .18)], (0, -1, 0), MIST, twin=True)      # shoulders
    for i, k in enumerate(np.linspace(1.4, 8.2, 8)):        # a crest down her back
        p = A([np.interp(k, range(10), LINE[:, q]) for q in range(3)])
        d = X.unit(LINE[min(9, int(k) + 1)] - LINE[int(k)])
        u = X.unit(A((0, 1.0, 0)) - d * d[1])
        q = (.75, 1.0, .85)[i % 3] * (1.15 if 1 < i < 6 else .9)
        p = p + u * np.interp(k, range(10), SIZE[:, 1]) * .90
        W.spike(clay, "Body", [p - u * .1, p + u * .36 * q + d * .10 * q, p + u * .70 * q + d * .36 * q, p + u * .90 * q + d * .76 * q], (1, 0, 0), .32 * q, [PINK, tone((255, 150, 190)), MILK], tip=.12, flat=.40)
    # the tail in two parts and a fluke like a flower of water
    for part, i0, i1 in (("Tail", 0, 6), ("Tail2", 6, 12)):
        n = slice(i0, i1 + 1)
        W.limb(clay, part, TAIL[n], BACK[n], [(q, q * .93) for q in SLIM[n]], skin, n=10)
        W.joint(clay, part, TAIL[i0], TAIL[i0 + 1] - TAIL[max(0, i0 - 1)], BACK[i0], (SLIM[i0], SLIM[i0] * .93), skin)
    e, d, look = TAIL[12], X.unit((.05, .10, 1)), X.unit((.25, -1, .10))
    for hook, a0, a1, longs in ((1, 16, 98, (3.1, 3.5, 3.0, 2.3)), (-1, -16, -98, (2.9, 3.3, 2.8, 2.2))):
        waves(clay, "Fluke", e - d * .15, look, a0, a1, longs, .165, WATER2, d, hook)
        waves(clay, "Fluke", e - d * .10 - look * .10, look, a0 * .8, a1 * .72, [q * .66 for q in longs[:2]], .22, WATER, d, hook)
    # wings of water: a great pair and a lower pair
    for name, root, look, a0, a1, longs, wide, cols in WINGS:
        waves(clay, name + "L", root, look, a0, a1, longs, wide, cols, spread=.13, twin=True, foam=True)
    root, look = A((1.25, .55, 4.35)), A((.10, -1, -.05))
    waves(clay, "FinL", root + look * .16, look, 104, 142, (3.5 * .58, 2.8 * .58), .165 * 1.25, WATER, spread=.13, twin=True)
    # arms that end in flippers with golden nails
    sh, el, wr = A((1.22, -.95, 5.35)), A((1.98, -1.90, 4.25)), A((1.42, -3.05, 3.65))
    clay.tube("ArmL", [sh - (.24, -.24, -.12), sh, sh * .5 + el * .5, el + (0, 0, .04)], [(.40, .44), (.52, .54), (.48, .48), (.44, .42)], (0, 0, 1), [MIST, MIST, ICE], twin=True)
    clay.tube("ArmL", [el + (.06, .12, .10), el, el * .5 + wr * .5, wr, wr + (-.42, -.42, .16), wr + (-.82, -.64, .47)], [(.36, .34), (.46, .42), (.46, .34), (.60, .25), (.58, .20), (.32, .11)], (0, 0, 1), [ICE, ICE, ICE, ICE, MILK], twin=True)
    for h in (-.34, 0, .34):
        q = wr + (-.76, -.59, .44) + np.cross(X.unit((-.6, -.5, .4)), (0, 0, 1)) * h * .85
        W.spike(clay, "ArmL", [q, q + (-.18, -.16, .16), q + (-.26, -.20, .42)], (0, 0, 1), .115, GOLD, twin=True, tip=.14)
    for t, q in ((.45, .85), (.95, 1.15)):
        o, d, e = sh * (1 - t) + el * t + (.36, .16, -.05), X.unit((1, .55, -.25)), X.unit((.3, -.6, -1))
        W.fin(clay, "ArmL", [o, o + d * q * .5, o + d * q], [.44 * q, .58 * q, .06], np.cross(d, e), [WINE, PINK, tone((255, 150, 190)), WHITE], m=4, thick=.26, back=e, twin=True)


def sculpt(b, clay):
    head(b, clay)
    body(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G
    from beasts import _s15_sea as Y
    f, j = b.head, b.jaw
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    both = lambda n, s: (put(n + "L", s), put(n + "R", X.mirror(s)))                                            # noqa: E731
    pearl = ((214, 120, 172), (255, 206, 226), (255, 255, 255))
    K.spark(b, f.at(EYES), f.R @ LOOK, .046)
    star = F.gem((0, -.34, -.18), (0, -1, .3), 6, .26, .13, .10)
    b.solid("JawGlow", [(A([j.at(p) for p in star[0]]), star[1])], GLOW)
    o = f.R @ X.unit((0, -.62, .78))
    q = W.touch(clay, "Head", f.at((0, -.50, .60)), o)
    set_, stone = X.jewel(q + o * .03, o, .15, GLOW, "gold", 8, long=1.3)                                        # a stone on her forehead under the crown
    put("Head", set_)
    put("HeadGlow", stone)
    d, m, l = X.tones("gold")
    for i in (1, 3):                                        # tusks in two rings of gold
        a, z = f.at(TUSK[i]), f.at(TUSK[i] + (TUSK[i + 1] - TUSK[i]) * .45)
        r = .155 * HEAD_K * (1 - ((i + .2) / 6) ** 1.6 * .88)
        s = K.sleeve(a, z, f.R @ A((.3, .6, 0)), r, r, [m, l, m, d], steps=((0, -.03), (0, .045), (.35, .065), (.65, .065), (1, .045), (1, -.03)))
        put("Head", s, X.mirror(s))
    for z in (5.95, 5.46, 4.97, 4.48, 3.99, 3.50):          # the mail of her breast, from above so that the lower ones look out below
        p = W.touch(clay, "Body", (0, 0, z - .2), (0, -1, 0))
        put("Body", X.scale((0, p[1] - .05, z + .14), (0, -1, .30), (0, 0, -1), .80, .60, pearl, .10))
    for a in np.radians((-84, -63, -42, -21, 21, 42, 63, 84)):                                                   # a string of pearls with a star stone
        q = A((1.12 * math.sin(a), -1.45 - .62 * math.cos(a), 6.42 - .42 * math.cos(a)))
        o = X.unit((q[0] * .8, -1, 0))
        put("Body", X.stud(W.touch(clay, "Body", q, o) + o * .06, (q[0] * .8, -1, .2), .19, ((186, 160, 206), (244, 236, 250), (255, 255, 255)), 8, .9))
    p = W.touch(clay, "Body", (0, 0, 5.98), (0, -1, 0)) + (0, -.24, 0)
    put("Body", F.bare([F.gem(p, (0, -1, .1), 5, .52, .25, .13)]).paint(lambda c, n: F.mix((214, 136, 40), (255, 234, 140), np.clip(.45 + n[:, 2], 0, 1))))
    set_, stone = X.jewel(p + (0, -.10, 0), (0, -1, .1), .17, GLOW, "gold", 8)
    put("Body", set_)
    put("BodyGlow", stone)
    for s in (1, -1):                                       # a river of stars down each flank
        for k, a, q in ((2.2, 66, .26), (3.0, 82, .17), (4.0, 70, .30), (5.0, 88, .19), (5.8, 76, .24), (6.8, 92, .16), (7.8, 76, .20)):
            c = A([np.interp(k, range(10), LINE[:, i]) for i in range(3)])
            o = X.unit((s * math.sin(math.radians(a)), .9 * math.cos(math.radians(a)), .35 * math.cos(math.radians(a))))
            b.solid("BodyGlow", [F.gem(W.touch(clay, "Body", c, o) + o * .03, o, 4, q, q * .28, .06)], GLOW)
    el, wr = A((1.98, -1.90, 4.25)), A((1.42, -3.05, 3.65))
    for k in (.30, .62):                                    # rings of gold on the arms, a stone between them
        a, z = el * (1 - k) + wr * k, el * (.88 - k) + wr * (k + .12)
        both("Arm", K.sleeve(a, z, (0, 0, 1), .43, .37 - .08 * k, [d, m, l, m, d], steps=((0, -.05), (0, .04), (.3, .08), (.7, .08), (1, .04), (1, -.05))))
    q = W.touch(clay, "ArmL", el * .5 + wr * .5, (0, 0, 1))
    for s in X.jewel(q + (0, 0, .03), (0, -.25, 1), .17, (238, 84, 146), "gold", 8, up=(0, 1, 0)):
        both("Arm", s)
    p = TAIL[11]
    e = X.unit(TAIL[12] - TAIL[10])
    put("Tail2", K.sleeve(p - e * .12, p + e * .12, (0, 1, 0), SLIM[11] * 1.0, SLIM[11] * 1.0, [d, m, l, m, d], steps=((0, -.05), (0, .06), (.3, .11), (.7, .11), (1, .06), (1, -.05))))
    e, up, look = TAIL[12], X.unit((.05, .10, 1)), X.unit((.25, -1, .10))
    put("Fluke", Y.shell(e + look * .20 - up * .2, look, up, .95, SHELL, 5, 150, .26, 0, .07, rows=2), Y.pearl(e + look * .46 + up * .05, .20))
    both("Wing", Y.shell((1.02, -.72, 6.18), (.42, -1, .40), (.95, 0, -.55), 1.15, SHELL, 5, 150, .30, -.10, .08, rows=2))      # a shell on the shoulder where the wing begins
    both("Wing", Y.pearl((1.10, -.96, 6.12), .17))
    for part, q, r in FOAM:                                 # drops that fly off the waves
        both(part[:-1], Y.pearl(q, r, [(0, (150, 220, 250)), (.5, (255, 255, 255)), (1, (255, 255, 255))], 5))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
