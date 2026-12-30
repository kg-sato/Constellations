"""GalaxyShark, version B "all blocks": a megalodon from few closed pieces. The trunk is one hull, dark above and pale below, with four gills of light; every fin is one blade with a
strong front edge and a hind edge of light. Head: skull and snout are one wedge, a jaw that hangs wide open with two rows of teeth, fierce eyes under a scarred brow. Finely cut are
only its things: the harpoon, the ring with the chain, barnacles, the earring, the cuffs of the claws on its fins, the star sign on its flanks.
    python tools/art/turn.py tools/art/beasts_form/B/GalaxyShark.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _swimmers as W  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "GalaxyShark", "slit", 1.0, 1.0, 3.0, .06
FACE = 4.4
CLOSE = [("Body", 6.6, 10, 90), ("FinL", 5.4, 24, 50), ("Tail", 6.0, 10, 70), ("Jaw", 3.6, 6, 20), ("Body", 7.4, 40, 150)]
POSE = {"Head": (7, 0, 12), "Jaw": (-14, 0, 0), "FinL": (0, 24, 0), "FinR": (0, 20, 0), "Tail": (0, 0, 24)}
SHADE = .75
SKIN = K.fur((146, 100, 250), (98, 60, 214), (60, 36, 156), (34, 20, 96))
TOP, HIDE, LOW, NIGHT = SKIN(.42), SKIN(), SKIN(-.42), SKIN(-.90)
FLANK = ((176, 100, 244), (146, 68, 226), (102, 44, 176))
ROSE = ((250, 122, 214), (232, 84, 196), (176, 52, 156))
PALE = K.fur((250, 246, 255), (226, 216, 248), (182, 164, 226), (120, 98, 184))
BELLY, UNDER = PALE(.12), PALE(-.30)
BONE = ((255, 252, 248), (246, 240, 250), (196, 184, 218))
GUM = ((240, 96, 150), (214, 62, 124), (150, 36, 92))
MAW = ((104, 22, 84), (82, 16, 68), (52, 8, 46))
PIT = ((24, 12, 52), (18, 10, 42), (12, 6, 30))
SCAR = ((226, 210, 255), (206, 186, 250), (160, 136, 222))
GLOW = (255, 90, 206)
SHINE = (GLOW,) * 3
FINS, EDGE = [HIDE, HIDE, FLANK, FLANK, ROSE], [LOW, LOW, HIDE, FLANK]
P, HEAD_K, TILT, HINGE, GAPE = A((0, -1.95, 2.98)), 1.22, -6, A((0, -.12, -.30)), 38
LOOK, EYES = X.unit((.66, -.75, .06)), A((.80, -.98, .40))
SKULL = [(.64, -.10, .96, .82, .56, .17), (.18, -.20, 1.08, .98, .64, .20), (-.40, -.20, 1.02, .94, .58, .19), (-.90, -.15, .82, .76, .44, .15), (-1.38, -.09, .63, .62, .36, .13), (-1.84, -.02, .48, .44, .25, .11),
         (-2.18, .05, .37, .27, .16, .08), (-2.33, .11, .30, .16, .10, .04)]
BROW = ((.20, -1.56, .50), (.50, -1.30, .66), (.90, -.86, .88), (1.14, -.34, .98))
TRUNK = W.Hull([(0, -2.2, 2.92), (0, -1.6, 2.95), (0, -.8, 3.02), (0, .2, 3.05), (.08, 1.2, 3.0), (.28, 2.05, 2.92), (.55, 2.7, 2.88)],
               [(.86, .80, .66), (1.20, 1.18, 1.08), (1.38, 1.42, 1.28), (1.28, 1.30, 1.16), (.98, .98, .88), (.62, .68, .56), (.38, .44, .36)])
STEM = W.Hull([(.36, 2.24, 2.9), (.50, 2.62, 2.9), (.78, 3.2, 2.92), (1.18, 3.9, 3.0), (1.42, 4.3, 3.08)], [(.50, .56, .46), (.42, .47, .39), (.29, .35, .30), (.22, .32, .28), (.13, .34, .30)])
UPPER = [(.90, -.28, -.20), (.80, -.90, -.15), (.62, -1.42, -.09), (.35, -1.80, -.05), (0, -1.93, -.03)]
LOWER = [(.76, -.35, -.30), (.70, -.85, -.30), (.52, -1.32, -.30), (.28, -1.58, -.30), (0, -1.66, -.30)]
FIN = [(.75, -.55, 2.62), (1.95, -.45, 2.10), (3.10, .25, 1.70), (4.05, 1.55, 1.55)]
FIGURE = ((-.35, 3.95), (.15, 3.55), (.70, 3.72), (1.05, 3.30), (.55, 2.98), (.15, 3.55)), ((1.05, 3.30), (1.60, 3.42))


def prepare(b, clay):
    W.start(b, clay, P, HEAD_K, TILT, HINGE, GAPE, EYES, LOOK, LOW[1], keep=("Spear", "Stars"))


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    # four calls: the wedge of the snout in one piece with the skull, its underside is the roof of the mouth
    K.skull(f, W.jawed(HIDE, MAW, rows=7), rows=SKULL)
    K.cheeks(f, HIDE, rows=[(-1.02, (.20, .70), -.20, .08, .07), (-.60, (.20, .95), -.30, .14, .10), (-.06, (.20, 1.06), -.48, .20, .12), (.34, (.20, 1.06), -.52, .18, .12), (.58, (.20, .86), -.43, .10, .10)])
    W.lips(f, TOP, GUM, [(-2.02, (.0, .20), -.03, .10, .04), (-1.78, (.0, .44), -.07, .10, .05), (-1.34, (.10, .68), -.13, .06, .06), (-.80, (.20, .90), -.20, .0, .06), (-.24, (.20, 1.02), -.29, -.07, .06), (.02, (.20, 1.00), -.32, -.14, .05)])
    K.jaw(j, W.jawed(HIDE, MAW, GUM, UNDER, 5, BELLY), rows=[(.12, -.84, -.30, .82, .90, .15), (-.46, -.80, -.33, .76, .84, .13), (-1.02, -.74, -.33, .60, .68, .12), (-1.42, -.66, -.33, .40, .47, .10), (-1.62, -.58, -.34, .25, .30, .07), (-1.70, -.52, -.38, .17, .20, .04)])
    # what stands on it: the ridge of the snout, dark nostrils, a heavy brow with the scar
    W.tube(f, [(0, -1.86, .44), (0, -1.40, .60), (0, -.80, .83), (0, -.10, 1.08)], [(.10, .05), (.19, .06), (.25, .07), (.20, .05)], (0, -.4, 1), TOP, twin=False)
    W.mark(f, [(.45, -1.72, .20), (.38, -1.84, .20), (.30, -1.96, .20)], [(.020, .03), (.045, .04), (.020, .03)], (1, -.5, .1), PIT)
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, HIDE), HIDE, LOW, LOW, PIT, fall=-17, slant=-16, s=1.14)
    K.brow(f, TOP, BROW, .15, .10)
    up, s = X.unit((.22, -.10, 1.0)), X.unit((.30, -1.0, 0))                # three cuts across the forehead over its left eye
    for q in (.12, .46, .80):
        m, o = A((.17, -1.22, .5)) + A((.30, .24, 0)) * q, f.R @ up                     # they lie on the skin: the heavy brow that they had crossed is gone
        way = [W.touch(clay, "Head", f.at(m + s * e), o) + o * h * f.k for e, h in ((-.24, -.02), (-.12, .012), (.0, .020), (.12, .012), (.24, -.02))]
        clay.tube("Head", way, [(r * f.k, r * .8 * f.k) for r in (.014, .034, .038, .034, .014)], o, SCAR)
    # the tongue, the light of the vortex in its throat, two rows of teeth
    W.tube(j, [(0, -.10, -.34), (0, -.60, -.29), (0, -1.16, -.31)], [(.30, .05), (.34, .07), (.20, .05)], (0, 0, 1), GUM, twin=False)
    for r in (0, 45):
        j.add((0, -.30, -.10), (.24, .07, .24), (18, r, 0), SHINE, part="JawGlow", bev=0)
    W.teeth(f, "HeadFace", UPPER, 7, .115, .46, BONE)
    W.teeth(f, "HeadFace", [(x * .78, y * .92, z) for x, y, z in UPPER], 5, .080, .28, BONE, lean=-.40)
    W.teeth(j, "JawFace", LOWER, 7, .105, .40, BONE, down=(0, 0, 1))
    W.teeth(j, "JawFace", [(x * .76, y * .91, z) for x, y, z in LOWER], 5, .072, .25, BONE, down=(0, 0, 1), lean=-.40)
    # the fins behind its jaw
    W.fin(clay, "Head", [f.at(p) for p in ((.86, .06, .46), (1.42, .50, .98), (1.72, 1.15, 1.42))], [.84, .72, .10], (-.5, 0, .85), FINS, m=4, thick=.17, lead=EDGE, glow=SHINE, rim=.17, twin=True)


def body(clay):
    W.trunk(clay, "Body", TRUNK, (.0, .14, .30, .46, .62, .80, 1.0), lambda t, a: UNDER if a > 150 else BELLY if a > 108 else LOW if a < 20 else HIDE, n=12)
    # the shoulder that carries the fin, a keel down the back
    W.lay(clay, "Body", TRUNK, [(.10, 52), (.26, 50), (.46, 46), (.66, 40)], [(.10, .05), (.32, .17), (.28, .15), (.08, .04)], TOP, lift=-.05)
    W.lay(clay, "Body", TRUNK, [(.52, 0), (.68, 0), (.84, 0), (.98, 0)], [(.10, .06), (.17, .13), (.13, .11), (.05, .04)], TOP, both=False)
    for i in range(4):                                      # gills: four strips of light, each shorter than the one before it
        t, q = .220 + .044 * i, 1 - .10 * i
        W.lay(clay, "BodyGlow", TRUNK, [(t, 90 - 21 * q), (t + .006, 90), (t + .022, 90 + 15 * q)], [(.022, .05), (.050, .06), (.022, .05)], SHINE, n=4)
    # fins: the great one with two bones in it, two spines behind it, the pair below
    W.fin(clay, "Body", [(0, -.35, 3.9), (0, .10, 4.95), (0, .85, 5.85), (0, 1.95, 6.35)], [2.3, 1.80, 1.10, .12], (1, 0, 0), FINS, m=6, thick=.16, lead=EDGE, rays=((-.30, -.20, .80), (.30, .30, .62)), glow=SHINE, rim=.24)
    for y, x, z, q in ((1.42, .12, 3.70, .72), (2.02, .27, 3.42, .56)):
        W.fin(clay, "Body", [(x, y, z - .1), (x, y + .30, z + .5 * q), (x, y + .85 * q + .2, z + .95 * q)], [.74 * q + .1, .50 * q, .06], (1, 0, 0), [HIDE, FLANK, ROSE], m=3, thick=.26, glow=SHINE, rim=.13)
    W.fin(clay, "Body", [(.35, 1.35, 2.42), (.95, 1.75, 1.92), (1.35, 2.35, 1.72)], [.9, .66, .08], (0, 0, 1), [HIDE, FLANK, ROSE], m=3, thick=.20, lead=EDGE, glow=SHINE, rim=.13, twin=True)


def limbs(clay):
    W.fin(clay, "FinL", FIN, [1.75, 1.60, 1.10, .12], (0, 0, 1), FINS, m=6, thick=.17, lead=EDGE, rays=((-.30, -.20, .80), (.30, .30, .62)), glow=SHINE, rim=.24, twin=True)
    clay.tube("FinL", [(.62, -.60, 2.72), (1.10, -.58, 2.52), (1.80, -.52, 2.18)], [(.58, .22), (.62, .27), (.30, .12)], (.4, 0, 1), LOW, twin=True)
    for p, d, q in claws():
        W.spike(clay, "FinL", [p - d * .16, p + d * .22 * q, p + d * .50 * q + A((.10, -.02, -.02)) * q, p + d * .74 * q + A((.30, .04, -.08)) * q], (0, 0, 1), .135 * q, BONE, twin=True)
    # the tail: a stem in one piece with a keel on each side, the great sickle
    W.trunk(clay, "Tail", STEM, (.0, .3, .6, 1.0), lambda t, a: UNDER if a > 150 else BELLY if a > 108 else LOW if a < 20 else HIDE, n=8, ends=(.9, .7))
    W.lay(clay, "Tail", STEM, [(.36, 90), (.70, 90), (1.0, 90)], [(.05, .04), (.09, .12), (.05, .06)], TOP)
    way = (1, -.5, 0)
    W.fin(clay, "Tail", [(1.02, 3.62, 2.85), (1.45, 4.35, 3.95), (1.80, 4.95, 5.0), (2.15, 5.65, 5.85)], [1.05, 1.05, .74, .10], way, FINS, m=6, thick=.20, lead=EDGE, rays=((-.20, -.10, .76),), glow=SHINE, rim=.22)
    W.fin(clay, "Tail", [(1.02, 3.62, 3.18), (1.35, 4.15, 2.25), (1.55, 4.55, 1.55), (1.80, 5.05, 1.10)], [.95, .90, .58, .10], way, FINS, m=5, thick=.20, lead=EDGE, glow=SHINE, rim=.19)


def claws():
    """the three claws on the front edge of a fin: (where it leaves the edge, the way it points, its size)"""
    for t, q in ((.24, 1.0), (.42, .72), (.60, .86)):
        c = F.curve(FIN, 30)
        d = X.unit(np.cross((0, 0, 1.0), c[int(t * 30) + 1] - c[int(t * 30) - 1]))
        d = d if d[1] < 0 else -d
        yield c[int(t * 30)] + d * np.interp(t, (0, 1 / 3, 2 / 3, 1), (1.75, 1.60, 1.10, .12)) / 2, d, q


def sculpt(b, clay):
    head(b, clay)
    body(clay)
    limbs(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .042)
    for s in (1, -1):                                       # a star sign of light on each flank
        at = lambda p: W.touch(clay, "Body", (0, *p), (s, 0, 0)) + (.03 * s, 0, 0)                             # noqa: E731, B023
        for line in FIGURE:
            for p, q in zip(line, line[1:]):
                put("BodyGlow", X.beam(at(p), at(q), (s, 0, 0), (0, 0, 1), .06, .06, GLOW))
        for i, p in enumerate(dict.fromkeys(FIGURE[0] + FIGURE[1])):
            r = (.34, .17, .22, .26, .16, .20)[i]
            b.solid("BodyGlow", [F.gem(at(p), (s, 0, 0), 4, r, r * .30, .12)], GLOW)
        for p, d, q in claws():                             # gold round the root of every claw
            c = K.sleeve(p + d * .03, p + d * .14 * q, (0, 0, 1), .130 * q, .130 * q, X.tones("gold")[1:], steps=((0, -.03), (0, .034), (1, .034), (1, -.03)))
            put("FinL" if s > 0 else "FinR", c if s > 0 else X.mirror(c))
    way, o = X.unit((.40, .90, .06)), A((.84, 3.30, 2.93))  # the locked ring with its broken chain
    put("Tail", X.shackle(o, way, .47, .36, "iron", (-.9, .4, .15)))
    put("Chain", X.chain([o + (0, 0, -.52), o + (.10, .02, -.92), o + (.24, .16, -1.28), o + (.36, .42, -1.50)], .36, .24, .055, "iron", (1, 0, 0)))
    put("Body", G.barnacles(W.comb(clay, "Body"), [(1.1, -.95, 3.95), (.9, 1.35, 3.6), (-1.1, -.55, 4.05), (-1.0, 1.0, 2.6)], .17, [(0, (120, 104, 168)), (1, (240, 234, 252))], (44, 26, 126)))
    put("Body", G.place(G.earring(.50, gem=(110, 236, 255)), (0, 1.37, 5.36), (1, 0, 0)))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
