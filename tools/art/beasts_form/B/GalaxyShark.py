"""GalaxyShark, version B "all blocks": a megalodon. Its trunk is a hull of long planks that run from the gills to the tail, dark above and pale below with a torn border; the
gills are four covers with light behind them; every fin is a beam with overlapping planks and a hind edge of light. Head: the wedge of the snout, two rows of teeth
above and below, fierce eyes in the step between snout and skull. Finely cut are only its things: the harpoon, the ring with the chain, barnacles, the earring, the cuffs of
the claws on its fins, the star sign on its flanks.
    python tools/art/turn.py tools/art/beasts_form/B/GalaxyShark.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _swimmers as W  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402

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
FINS = [LOW, HIDE, HIDE, FLANK, FLANK, ROSE]
P, HEAD_K, TILT, HINGE, GAPE = A((0, -1.95, 2.98)), 1.22, -6, A((0, -.12, -.30)), 39
LOOK, EYES = X.unit((.66, -.75, .06)), A((.84, -.97, .38))
TRUNK = W.Hull([(0, -2.2, 2.92), (0, -1.6, 2.95), (0, -.8, 3.02), (0, .2, 3.05), (.08, 1.2, 3.0), (.28, 2.05, 2.92), (.55, 2.7, 2.88)],
               [(.86, .80, .66), (1.20, 1.18, 1.08), (1.38, 1.42, 1.28), (1.28, 1.30, 1.16), (.98, .98, .88), (.62, .68, .56), (.38, .44, .36)])
STEM = W.Hull([(.36, 2.24, 2.9), (.50, 2.62, 2.9), (.78, 3.2, 2.92), (1.18, 3.9, 3.0), (1.42, 4.3, 3.08)], [(.50, .56, .46), (.42, .47, .39), (.29, .35, .30), (.22, .32, .28), (.13, .34, .30)])
UPPER = [(.90, -.28, -.20), (.80, -.90, -.15), (.62, -1.42, -.09), (.35, -1.80, -.05), (0, -1.93, -.03)]
LOWER = [(.76, -.35, -.30), (.70, -.85, -.30), (.52, -1.32, -.30), (.28, -1.58, -.30), (0, -1.66, -.30)]
FIGURE = ((-.35, 3.95), (.15, 3.55), (.70, 3.72), (1.05, 3.30), (.55, 2.98), (.15, 3.55)), ((1.05, 3.30), (1.60, 3.42))


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith("Lid") and n not in ("Spear", "Stars"):
            empty(p)
    R = K.turn((TILT, 0, 0))
    b.head = Frame(clay, "Head", P, R=R, k=HEAD_K)
    J = K.turn((TILT + GAPE, 0, 0))
    b.jaw = Frame(clay, "Jaw", b.head.at(HINGE) - J @ HINGE * HEAD_K, R=J, k=HEAD_K)
    K.eye_place(b, b.head.at(EYES), R @ LOOK, .40, .22, LOW[1])


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    one = lambda c, h, rot=(0, 0, 0), tone=HIDE, **k: f.add(c, h, rot, tone, twin=False, **k)                   # noqa: E731
    two = lambda c, h, rot=(0, 0, 0), tone=HIDE, **k: f.add(c, h, rot, tone, twin=True, **k)                    # noqa: E731
    bar = lambda a, z, up, w, t, tone=HIDE, **k: f.bar(a, z, up, w, t, tone, **dict(dict(twin=True, bev=.022), **k))        # noqa: E731
    side = lambda m: X.unit((m[0] + .05, -.25 - .5 * max(0, -m[1] - 1.0), 0))                                   # noqa: E731
    # masses: skull, then the wedge of the snout in three steps
    one((0, -.12, .40), (.88, .70, .54))
    one((0, .02, .96), (.60, .56, .15), (4, 0, 0), LOW, bev=.05)
    one((0, -1.02, .34), (.60, .52, .40), (9, 0, 0))
    one((0, -1.50, .28), (.38, .36, .26), (12, 0, 0))
    one((0, -1.80, .24), (.23, .30, .19), (13, 0, 0))
    one((0, -2.13, .22), (.255, .17, .135), (15, 0, 0), HIDE, bev=.06)          # the point of the snout takes in the ends of all planks
    # plates along the ridge, the front one under the next
    for i, (y, z, w) in enumerate(((-1.86, .43, .15), (-1.46, .57, .26), (-.98, .76, .38), (-.46, .98, .46))):
        one((0, y, z), (w, .32, .065), (17, 0, 0), (HIDE, LOW)[i % 2], bev=.03)
    # the flanks of the snout run together in its point: one plank over the eye, one below it
    bar((.70, -.70, .60), (.10, -2.12, .33), (1, -.42, .55), .120, .10, HIDE, bev=.03)
    bar((.98, -.52, .10), (.11, -2.20, .165), (1, -.50, .12), .125, .10, LOW, bev=.03)
    # nostrils: a slit in the lower plank
    bar((.49, -1.78, .215), (.40, -1.95, .195), (1, -.50, .12), .030, .04, PIT, bev=0)
    # the roof of the mouth, the lip over the gum, folds of a snarl above it
    one((0, -.95, -.06), (.62, .62, .06), (0, 0, 0), MAW, bev=0)
    one((0, -1.60, -.02), (.34, .30, .06), (0, 0, 0), MAW, bev=0)
    W.rail(f, [(p[0] + .06, p[1] - .04, p[2] + .11) for p in UPPER[:-1]] + [(0, -1.99, .08)], side, .080, .080, (LOW, HIDE), bev=.04)
    W.rail(f, UPPER, side, .060, .095, (GUM,), m=5)
    for i, (y, x) in enumerate(((-1.62, .48), (-1.40, .62), (-1.18, .74))):
        bar((x + .05, y, .06), (x - .02, y + .20, .24), (1, -.5, .1), .050, .045, (TOP, HIDE)[i % 2], bev=0)
    # cheek bone, jaw muscle, temple, the edge of the skull
    bar((.86, -.74, .08), (1.02, .10, .16), (1, -.2, .1), .115, .11, TOP)
    bar((.80, -.62, -.08), (1.00, .30, -.10), (1, -.2, 0), .16, .12)
    two((.90, .02, -.30), (.12, .34, .20), (14, 0, 0), LOW)
    two((.90, .04, .50), (.12, .44, .26), (0, 0, -4), HIDE)
    two((.66, .02, .86), (.24, .52, .12), (4, 30, 0), HIDE)
    # the eye under a heavy double brow
    e = K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, HIDE)
    K.eye_blocks(e, HIDE, LOW, NIGHT, PIT, fall=-17, slant=-13, s=1.10)
    bar((.40, -1.40, .50), (1.10, -.62, .82), (.2, -.5, 1), .130, .085, TOP, bev=.03)
    bar((.46, -1.10, .68), (1.10, -.24, .92), (.2, -.4, 1), .130, .075, LOW)
    a, z, up = A((.40, -1.40, .50)), A((1.10, -.62, .82)), A((.2, -.5, 1))      # the scar over its left eye: three cuts across the brow, one goes on below the eye
    d = X.unit(z - a)
    up = X.unit(up - d * (up @ d))
    s = np.cross(d, up)
    for i, q in enumerate((.34, .50, .66)):
        m = a + (z - a) * q + up * .080
        f.bar(m - s * .15 - d * .05, m + s * .15 + d * .05, up, .028, .024, SCAR, twin=False)
        f.bar(m + s * .125 + d * .04 - up * .02, m + s * .125 + d * .05 - up * .19, s, .028, .022, SCAR, twin=False)
    # the lower jaw hangs open: two beams, a chin, a floor, a pale skin below
    j.add((0, -.60, -.60), (.60, .78, .12), tone=UNDER)
    j.add((0, -1.34, -.52), (.36, .28, .16), tone=BELLY, bev=.07)
    j.add((0, -.50, -.455), (.62, .60, .035), tone=MAW, bev=0)
    j.add((0, -1.24, -.430), (.40, .24, .035), tone=MAW, bev=0)
    j.add((0, -.74, -.395), (.30, .50, .055), (-3, 0, 0), GUM, bev=.03)
    j.bar((.86, .12, -.50), (.70, -.92, -.50), (1, 0, 0), .215, .12, HIDE, twin=True, bev=.022)
    j.bar((.72, -.80, -.52), (.36, -1.52, -.50), (1, -.8, 0), .170, .11, BELLY, twin=True, bev=.04)
    j.add((.40, -1.18, -.55), (.17, .22, .13), (0, 0, 24), BELLY, twin=True, bev=0)
    j.bar((.80, .10, -.70), (.56, -1.12, -.68), (1, 0, -.6), .12, .10, BELLY, twin=True)
    j.add((.86, .02, -.36), (.14, .26, .24), (-14, 0, 4), LOW, twin=True, bev=.05)
    W.rail(j, [(x, y, z - .02) for x, y, z in LOWER], side, .060, .095, (GUM,), m=5)
    for x in (.14, .40):                                    # folds under the chin
        j.bar((x * .8, -1.42, -.70), (x, .06, -.76), (0, 0, -1), .055, .04, UNDER, twin=True)
    for r in (0, 45):                                       # the light of the vortex in its throat
        j.add((0, -.36, -.13), (.24, .07, .24), (18, r, 0), SHINE, part="JawGlow", bev=0)
    W.teeth(f, "HeadFace", UPPER, 7, .105, .44, BONE)
    W.teeth(f, "HeadFace", [(x * .80, y * .92, z) for x, y, z in UPPER], 6, .070, .26, BONE, lean=-.45, steps=2)
    W.teeth(j, "JawFace", LOWER, 7, .092, .36, BONE, down=(0, 0, 1))
    W.teeth(j, "JawFace", [(x * .78, y * .91, z) for x, y, z in LOWER], 5, .066, .24, BONE, down=(0, 0, 1), lean=-.45, steps=2)
    # the fins behind its jaw
    W.fin(clay, "Head", [f.at(p) for p in ((.92, .10, .52), (1.42, .50, .98), (1.72, 1.15, 1.42))], [.76, .66, .10], (-.5, 0, .85), [HIDE, FLANK, ROSE], n=5, thick=.16, lead=[LOW, FLANK], glow=SHINE,
          rim=.17, twin=True)


def body(clay):
    def tone(t, a, i):
        a = abs(a)
        if a > 112 or a > 90 and i % 2:
            return BELLY if a < 140 else UNDER
        return LOW if a < 20 else HIDE if a < 60 or i % 2 else (HIDE, FLANK)[a > 80]
    W.planks(clay, "Body", TRUNK, 14, 5, tone, thick=.18, dip=.05, core=NIGHT, bev=.03)
    # shoulders: two long muscles that run from the gills to the great fin; the ridge of the back
    W.lay(clay, "Body", TRUNK, (.10, 66), (.44, 58), .30, .17, HIDE, bev=.05)
    W.lay(clay, "Body", TRUNK, (.13, 38), (.56, 34), .30, .20, TOP, bev=.06)
    for i in range(3):
        W.lay(clay, "Body", TRUNK, (.10 + .07 * i, 0), (.20 + .07 * i, 0), .30 - .03 * i, .15 - .02 * i, (LOW, HIDE)[i % 2], both=False, bev=.022, lift=.04)
    for i in range(4):                                      # the spine behind the fin
        W.lay(clay, "Body", TRUNK, (.62 + .085 * i, 0), (.73 + .085 * i, 0), .17 - .02 * i, .13, (LOW, HIDE)[i % 2], both=False)
    # gills: four covers one over the other, light in the slit behind each
    for i in range(4):
        t, q = .205 + .050 * i, 1 - .07 * i
        W.lay(clay, "Body", TRUNK, (t - .008, 88 - 22 * q), (t + .012, 90 + 17 * q), .125, .095, (HIDE, TOP)[i % 2], lift=.05)
        W.lay(clay, "BodyGlow", TRUNK, (t + .022, 88 - 17 * q), (t + .040, 90 + 12 * q), .045, .115, SHINE)
    # fins: the great one with a second beam, two spines behind it, the pair below
    W.fin(clay, "Body", [(0, -.35, 4.0), (0, .10, 4.95), (0, .85, 5.85), (0, 1.95, 6.35)], [2.1, 1.75, 1.05, .10], (1, 0, 0), FINS, n=9, thick=.125, lead=[LOW, HIDE, FLANK], rib=[TOP, HIDE, FLANK], glow=SHINE, rim=.24)
    for y, x, z, q in ((1.42, .12, 3.76, .72), (2.02, .27, 3.48, .56)):
        W.fin(clay, "Body", [(x, y, z - .1), (x, y + .30, z + .5 * q), (x, y + .85 * q + .2, z + .95 * q)], [.62 * q + .1, .45 * q, .05], (1, 0, 0), [HIDE, FLANK, ROSE], n=3, thick=.24, glow=SHINE, rim=.12)
    W.fin(clay, "Body", [(.35, 1.35, 2.42), (.95, 1.75, 1.92), (1.35, 2.35, 1.72)], [.8, .6, .08], (0, 0, 1), [HIDE, FLANK, ROSE], n=4, thick=.18, lead=[LOW, FLANK], glow=SHINE, rim=.12, twin=True)


def limbs(clay):
    W.fin(clay, "FinL", [(.75, -.55, 2.62), (1.95, -.45, 2.10), (3.10, .25, 1.70), (4.05, 1.55, 1.55)], [1.75, 1.55, 1.05, .10], (0, 0, 1), FINS, n=9, lead=[LOW, HIDE, FLANK], rib=[TOP, HIDE, FLANK],
          glow=SHINE, rim=.24, twin=True)
    clay.bar("FinL", (.80, -.62, 2.66), (1.62, -.52, 2.28), (.4, 0, 1), .52, .22, LOW, twin=True, bev=.08)
    for i, q in enumerate((1.0, .66, .82)):                 # claws on its front edge
        a = A((1.42 + .62 * i, -1.16 + .20 * i, 2.36 - .22 * i))
        clay.horn("FinL", [a + (-.10 * q, .14 * q, .02), a + (.10 * q, -.22 * q, .02), a + (.40 * q, -.50 * q, -.03), a + (.84 * q, -.56 * q, -.12)], (0, 0, 1), .125 * q, (SCAR, BONE), slim=(1, .76, .40), twin=True)
    # the tail: a stem of planks with a keel on each side, the great sickle
    W.planks(clay, "Tail", STEM, 8, 4, lambda t, a, i: UNDER if abs(a) > 170 else BELLY if abs(a) > 100 else HIDE if abs(a) > 30 else LOW, thick=.10, dip=.03, core=LOW, bev=0)
    W.lay(clay, "Tail", STEM, (.45, 90), (1.0, 90), .085, .10, TOP)
    way = (1, -.5, 0)
    W.fin(clay, "Tail", [(1.05, 3.70, 2.95), (1.45, 4.35, 3.95), (1.80, 4.95, 5.0), (2.15, 5.65, 5.85)], [1.05, 1.0, .70, .08], way, FINS, n=8, thick=.18, lead=[LOW, HIDE, FLANK], rib=[TOP, HIDE, FLANK],
          glow=SHINE, rim=.22)
    W.fin(clay, "Tail", [(1.05, 3.70, 3.10), (1.35, 4.15, 2.25), (1.55, 4.55, 1.55), (1.80, 5.05, 1.10)], [.95, .85, .55, .08], way, FINS, n=6, thick=.18, lead=[LOW, HIDE, FLANK], glow=SHINE, rim=.19)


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
        for i, q in enumerate((1.0, .66, .82)):             # gold round the root of every claw
            a, z = (A((1.42 + .62 * i, -1.16 + .20 * i, 2.36 - .22 * i)) + A(d) * q for d in ((-.02, .02, .02), (.07, -.12, .02)))
            c = K.sleeve(a, z, (0, 0, 1), .125 * q, .125 * q, X.tones("gold")[1:], steps=((0, -.02), (0, .05), (1, .05), (1, -.02)))
            put("FinL" if s > 0 else "FinR", c if s > 0 else X.mirror(c))
    way, o = X.unit((.40, .90, .06)), A((.84, 3.30, 2.93))  # the locked ring with its broken chain
    put("Tail", X.shackle(o, way, .47, .36, "iron", (-.9, .4, .15)))
    put("Chain", X.chain([o + (0, 0, -.52), o + (.10, .02, -.92), o + (.24, .16, -1.28), o + (.36, .42, -1.50)], .36, .24, .055, "iron", (1, 0, 0)))
    put("Body", G.barnacles(W.comb(clay, "Body"), [(1.1, -.95, 3.95), (.9, 1.35, 3.6), (-1.1, -.55, 4.05), (-1.0, 1.0, 2.6)], .17, [(0, (120, 104, 168)), (1, (240, 234, 252))], (44, 26, 126)))
    put("Body", G.place(G.earring(.50, gem=(110, 236, 255)), (0, 1.17, 5.28), (1, 0, 0)))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
