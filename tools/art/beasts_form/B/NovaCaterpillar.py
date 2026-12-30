"""NovaCaterpillar, version B: it stands up like a cobra. Eight rings, each a smooth piece of magenta flesh under ONE curved shield that flares out over the next ring; a burning heart in
every ring, stubby legs on the ground, six arms with sickles above; a horned helmet of a head with four eyes, pincers and a fire behind its teeth. Kept as they are: the small nova between
its horns with its shards, and the lantern. Finely cut are only its things: brow plate, hearts in their settings, golden hems, cuffs and bosses.
    python tools/art/turn.py tools/art/beasts_form/B/NovaCaterpillar.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _armoured as M  # noqa: E402
import _blocks as K  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402
from beasts import _gear as G  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "NovaCaterpillar", "slit", 1.0, 1.0, 2.8, .07
FACE = 5.0
CLOSE = [("Neck2", 4.4, 8, 60), ("Coil", 5.0, 16, 100), ("Coil3", 4.4, 16, 150), ("Neck", 5.0, 10, 20), ("Neck3", 5.0, 14, 180)]
POSE = {"Neck": (6, 0, 6), "Neck2": (6, 0, 6), "Neck3": (6, 0, 6), "Head": (8, 0, 10), "Jaw": (-12, 0, 0), "Coil": (0, 0, 10), "Coil2": (0, 0, 10), "Coil3": (0, 0, 10)}
SHADE = .75
FLESH = K.fur((255, 148, 212), (206, 77, 133), (127, 49, 88), (84, 33, 62))                      # magenta in the game's light: the older tones came out as neon
HIDE, LOW, NIGHT = FLESH(), FLESH(-.42), FLESH(-.88)
SHELL = K.fur((255, 206, 98), (252, 142, 50), (206, 70, 38), (112, 26, 66))
PINK, EMBER = ((255, 104, 190), (244, 62, 166), (166, 24, 116)), ((190, 40, 132), (154, 24, 112), (92, 16, 76))
HORN = (((160, 40, 104), (128, 26, 86), (78, 16, 60)), ((236, 122, 140), (212, 88, 116), (140, 46, 84)), ((255, 238, 222), (246, 220, 206), (200, 160, 156)), ((255, 255, 250), (255, 246, 232), (212, 192, 180)))
BONE, GOLD = ((255, 252, 240), (255, 246, 226), (214, 184, 160)), ((255, 238, 150), (246, 196, 74), (190, 122, 40))
GUM, PIT, GLOW = ((150, 36, 96), (112, 24, 76), (70, 14, 52)), ((56, 16, 56), (40, 10, 42), (26, 6, 30)), (255, 226, 96)
SHINE = (GLOW,) * 3
P, HEAD_K, TILT, HINGE, GAPE = A((0, -.72, 5.20)), 1.34, 9, A((0, -.28, -.26)), 24
EYES, LOOK = A((.50, -.70, .25)), X.unit((.48, -.85, .22))
PINCER = ((.56, -.46, -.28), (1.02, -.98, -.50), (.98, -1.46, -.60), (.52, -1.76, -.58))        # beside its mouth, not before it
LINE = F.curve([(1.55, 4.25, .52), (1.05, 3.35, .78), (.42, 2.42, 1.02), (.08, 1.42, 1.20), (0, .50, 1.52), (0, -.10, 2.42), (0, -.10, 3.52), (0, -.46, 4.55)], 7)
THICK = A([.52, .74, .94, 1.10, 1.22, 1.20, 1.08, .92])
HOME = ["Coil3", "Coil2", "Coil", "Body", "Body", "Neck", "Neck2", "Neck3"]


class Ring:
    """the place of one ring of its body: p, t = along it to the head, up = its back, side = its left"""
    def __init__(self, i):
        self.i, self.p, self.q, self.part = i, LINE[i], THICK[i], HOME[i]
        _, t, side = F.along(LINE, i)
        up = np.cross(t, side)
        up = up if up @ A((0, .5, 1.0)) > 0 else -up
        side = np.cross(up, t)
        self.t, self.up, self.side = X.unit(t), X.unit(up), X.unit(side * np.sign(side[0]))
        self.long = np.linalg.norm(LINE[min(i + 1, 7)] - LINE[max(i - 1, 0)]) / (2 if 0 < i < 7 else 1) * .5
        self.way = 1 if np.cross(self.up, self.side) @ self.t > 0 else -1      # which way sheet() has to count

    def at(self, x, y, z):
        return self.p + self.side * x + self.up * y + self.t * z

    def shield(self, a, y, up=0.0):
        """a place on its shield: a = degrees from the back to its left, y = along it in half lengths, front = +1 * way"""
        z, g = y * self.way, math.radians(a)
        k = float(np.interp(z, (-1.10, -.75, .25, 1.0), (1.20, 1.24, 1.12, 1.00))) * self.q + up
        return self.at(math.sin(g) * k, math.cos(g) * k * .94, z * self.long)

    def hearts(self):
        """[(middle, the way it looks, half width)]: in front where it stands up, on both flanks where it lies"""
        if self.i > 4:
            return [(self.at(0, -self.q * .90, 0), -self.up, .40 * self.q)]
        if self.i == 4:
            return [(A((0, -.80, 1.42)), X.unit((0, -1, -.20)), .34 * self.q)]
        return [(self.at(s * self.q * .84, -self.q * .42, self.long * .05), X.unit(self.side * s - self.up * .34), .30 * self.q) for s in (-1, 1)]


RINGS = [Ring(i) for i in range(8)]


def elbow(hip, s, j):
    """elbow and wrist of the arm number j from below: the upper ones hang lower on their ring and further out, or their sickles stand before its face"""
    e = hip + A((s * (.80 + .14 * j), -.10, -.10 - .16 * j))
    return e, e + A((s * .16, -.62, .16 - .14 * j))


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Sun", "Shards", "Lantern", "Lid")):
            empty(p)
    R = K.turn((TILT, 0, 0))
    b.head = Frame(clay, "Head", P, R=R, k=HEAD_K)
    J = K.turn((TILT + GAPE, 0, 0))
    b.jaw = Frame(clay, "Jaw", b.head.at(HINGE) - J @ HINGE * HEAD_K, R=J, k=HEAD_K)
    K.eye_place(b, b.head.at(EYES), R @ LOOK, .43, .245, SHELL(-.5)[1])


# ------------------------------------------------------------------------------------------------ the animal

HEAD = [(.50, -.28, .52, .50, .42, .13), (.10, -.38, .66, .70, .56, .17), (-.36, -.36, .63, .66, .48, .16), (-.68, -.26, .49, .47, .32, .12), (-.94, -.16, .35, .34, .22, .08), (-1.09, -.10, .25, .25, .16, .06)]


def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, SHELL(), rows=HEAD)
    K.cheeks(f, SHELL(-.15), "cat", wide=1.12)
    K.lips(f, SHELL(.3), "cat", wide=1.12, gum=GUM)
    f.add((0, -.66, -.215), (.36, .42, .02), tone=GUM, bev=0)
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, SHELL()), SHELL(), SHELL(-.5), NIGHT, PIT, fall=-17, slant=-16, s=1.18)
    K.brow(f, SHELL(.6), ((.07, -1.06, .32), (.26, -.96, .46), (.60, -.66, .62), (.94, -.14, .74)), .150, .100)
    K.jaw(j, SHELL(-.3), "cat", wide=1.10)
    j.add((0, -.56, -.245), (.27, .36, .02), tone=GUM, bev=0)
    clay.tube("JawGlow", [j.at(p) for p in ((0, -.16, -.20), (0, -.55, -.19), (0, -.88, -.235))], [(.30, .06), (.26, .07), (.12, .03)], j.R @ A((0, 0, 1.0)), SHINE)
    for x, y, q in ((.09, -1.06, .30), (.24, -1.02, .40), (.37, -.86, .28)):
        M.thorn(clay, "HeadFace", [f.at((x, y, -.14)), f.at((x, y - .03, -.14 - q * .5)), f.at((x, y - .01, -.14 - q))], f.R @ A((0, -1.0, 0)), .098, (BONE,), slim=(1, .74), twin=True)
    for x, y, q in ((.08, -.94, .26), (.22, -.86, .34), (.31, -.68, .22)):
        M.thorn(clay, "JawFace", [j.at((x, y, -.29)), j.at((x, y - .02, -.29 + q * .5)), j.at((x, y, -.29 + q))], j.R @ A((0, -1.0, 0)), .088, (BONE,), slim=(1, .74), twin=True)
    # two great ribbed horns, two small ones, pincers beside the mouth
    for path, w, rings in ((((.36, .02, .40), (.92, .14, 1.02), (1.28, -.10, 1.78), (1.02, -.74, 2.48)), .42, (.20, .32, .44, .56)), (((.58, .24, .26), (1.14, .48, .46), (1.48, .52, .96)), .23, (.36, .54))):
        side = np.cross(A(path[1]) - A(path[0]), A(path[-1]) - A(path[1]))
        M.prong(clay, "Head", [f.at(p) for p in path], f.R @ side, w * .92, w, HORN, 7, (1.06, 1, .93, .82, .64, .38, .05), rings=[(t, HORN[0 if t < .3 else 1]) for t in rings], twin=True)
    M.prong(clay, "Head", [f.at(p) for p in PINCER], (0, 0, 1), .18, .23, (BONE,), 7, (.9, 1, .98, .84, .62, .36, .05), twin=True)
    line = F.curve([f.at(p) for p in ((.20, .12, .60), (.42, .60, 1.35), (.80, 1.22, 1.52), (1.10, 1.70, 1.22))], 6)
    clay.tube("EarL", line, [(q, q) for q in (.14, .12, .11, .10, .09, .08, .06)], (0, 1, .1), SHELL(.1), twin=True, n=4)


def body(clay):
    for g in RINGS:
        p, t, up, q, l, part = g.p, g.t, g.up, g.q, g.long, g.part
        o = p - up * q * .10                                # the flesh lies low in its shield, so that nothing comes through
        clay.tube(part, [o - t * l * 1.55, o - t * l * .95, o - t * l * .35, o + t * l * .40, o + t * l * .98, o + t * l * 1.45], [(q * k, q * k * .92) for k in (.60, .78, .86, .86, .78, .60)], up, HIDE, cut=.5)
        if g.i == 4:
            clay.tube(part, [(0, .10, 1.10), (0, .06, 1.80), (0, .02, 2.50)], [(.92, .80), (.94, .84), (.80, .70)], (0, 1, 0), HIDE, cut=.5)               # where it stands up
        rows = [y * g.way for y in (1.02, .55, .05, -.45, -.86, -1.10)][::g.way]
        tones = [SHELL(.45), SHELL(.2), SHELL(0), SHELL(-.3), SHELL(-.8)][::g.way]
        M.sheet(clay, part, g.shield, (-102, -72, -36, 0, 36, 72, 102), rows, lambda i, j, c=tones: c[i], NIGHT, thick=.20, cut=.11, lift=.02)
        M.rail(clay, part, lambda a, y, g=g: g.shield(a, y, .02), [(a, -.99 * g.way) for a in (-101, -72, -36, 0, 36, 72, 101)], .07, .10, GOLD)
        for s in (-1, 1):                                   # a bar of magenta on each flank, a thorn over it
            M.rail(clay, part, lambda a, y, g=g: g.shield(a, y, .03), [(62 * s, z * g.way) for z in (.62, .10, -.50)], .10 * q + .03, .05, PINK)
            if g.i > 1:
                o, k = g.shield(80 * s, -.25 * g.way), (.55 + .45 * q) * (1, .62, .82)[g.i % 3]
                M.thorn(clay, part, [o, o + (g.side * s + up * .30) * .36 * k - t * .10 * k, o + (g.side * s + up * .35) * .66 * k - t * .42 * k], up, .17 * k, HORN[1:], slim=(1, .8))
        o, k = g.shield(0, -.10 * g.way), (.55 + .45 * q) * (1, .62, .82)[g.i % 3]
        M.thorn(clay, part, [o - up * .06, o + up * .50 * k - t * .18 * k, o + up * .84 * k - t * .72 * k], g.side, .25 * k, HORN[1:], slim=(1, .8))
        for s in (-1, 1):
            if g.i < 5:                                     # a stubby leg
                hip, foot = g.at(s * q * .66, -q * .40, 0), g.at(s * (q * 1.42 + .1), 0, .10)
                foot[2] = .0
                k = (hip + foot) / 2 + g.side * s * .26 * q + (0, 0, .34 * q)
                clay.tube(part, [hip, k, k * .45 + foot * .55, foot + (0, 0, .02)], [(.27 * q, .27 * q), (.26 * q, .26 * q), (.19 * q, .19 * q), (.05, .05)], t, [HIDE, EMBER, BONE])
            else:                                           # an arm with a sickle
                j = g.i - 5
                hip = g.at(s * q * .80, -q * .34, 0)
                e, w = elbow(hip, s, j)
                tip = w + A((-s * .30, -.78, -.42))
                M.arm(clay, part, hip, e, w, (.26, .25, .22), (HIDE, SHELL(0), HIDE))
                clay.lock(part, [w - (w - e) * .12, w * .6 + tip * .4 + A((s * .18, -.16, .22)), w * .28 + tip * .72 + A((s * .12, -.10, .14)), tip], (0, .2, 1), .27, .22, HORN[1:], slim=(1, .94, .52))
    d = X.unit(LINE[0] - LINE[1])
    for s in (-1, 1):                                       # a fork at its end
        p = LINE[0]
        M.prong(clay, "Coil3", [p + d * .15 + (s * .16, 0, .05), p + d * .75 + (s * .38, 0, .28), p + d * 1.15 + (s * .30, 0, .92)], np.cross(d, (s * .2, 0, 1)), .18, .20, HORN, 5, (1.1, 1, .82, .52, .06))


def sculpt(b, clay):
    head(b, clay)
    body(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    f, gold = b.head, X.tones("gold")
    ring, slope = (gold[2], gold[1], gold[2], gold[0]), ((0, -.05), (.2, .09), (.8, .09), (1, -.05))
    K.spark(b, f.at(EYES), f.R @ LOOK, .044)
    put("Head", G.place(G.brow(.54, G.GOLD, (246, 56, 164), light=None, gem=(120, 240, 255)), f.at((0, -1.02, .54)), (0, -1, .75)))
    for s in (1, -1):                                       # the second pair of eyes
        put("HeadGlow", K.stone(f.at((.80 * s, -.06, -.04)), f.R @ A((1.0 * s, -.35, .10)), .095, GLOW, gold))
        b.solid("Ear" + "RL"[s > 0] + "Glow", [F.gem(f.at((1.10 * s, 1.70, 1.22)), (0, -1, .3), 4, .32, .13, .15)], GLOW)
    c = F.curve([f.at(p) for p in PINCER], 20)
    for i in (5, 8):
        d = X.unit(c[i + 1] - c[i - 1])
        M.both(b, "Head", K.sleeve(c[i] - d * .08, c[i] + d * .08, (0, 0, 1), .235, .19, ring, slope))
    for g in RINGS:
        for m, look, w in g.hearts():                       # a heart of light in a six-sided setting
            o, z = X.unit(look), X.unit(g.t - look * (g.t @ look))
            x = np.cross(z, o)
            ro = lambda k, h: X.ring_of(6, m + o * h, x, z, w * k, turn=0)                                       # noqa: E731, B023
            put(g.part, X.rings([ro(1.42, -.24), ro(1.40, .05), ro(1.04, .12), ro(.98, -.10)], [gold[1], gold[2], (96, 16, 74), (66, 14, 58)], loop=True))
            put("Heart%d" % (g.i + 1), X.rings([ro(1.02, -.08), ro(.98, .10), ro(.62, .20)], [GLOW]))
        if g.i > 4:                                         # a golden cuff before every sickle, a boss on the elbow
            for s in (-1, 1):
                j = g.i - 5
                e, w = elbow(g.at(s * g.q * .80, -g.q * .34, 0), s, j)
                put(g.part, K.sleeve(e + (w - e) * .72, e + (w - e) * .98, (0, 0, 1), .23, .23, ring, slope), X.stud(e + (s * .26, .08, 0), (s, .3, 0), .13, "gold", 6))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
