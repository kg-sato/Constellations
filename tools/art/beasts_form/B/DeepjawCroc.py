"""DeepjawCroc, version B: low and as broad as a ship, few closed pieces with wide edges. Snout and skull are one form that gets narrow behind the nose and wide again at its tip, so that the
lip runs in the wave of a real crocodile and the great teeth of the jaw stand in the notch; the eyes sit in two turrets. On its back lie two rows of large plates a side, light between
them, and a crest of broad thorns whose tips burn. Finely cut are only its things: the rings of gold on the horns, the shackle with its chain, the cuff, the helm round its tail, kelp and coral.
    python tools/art/turn.py tools/art/beasts_form/B/DeepjawCroc.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _scaled as S  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "DeepjawCroc", "slit", 1.0, 1.1, 1.9, .16
FACE = 6.0
CLOSE = [("ShinFL", 4.4, 14, 50), ("Body", 6.6, 24, 145), ("Body", 6.4, 40, 200), ("Tail", 5.6, 16, 150), ("Tail2", 4.6, 14, 210)]
POSE = {"LegFL": (22, 0, 0), "ShinFL": (-16, 0, 0), "LegFR": (-22, 0, 0), "LegHL": (-22, 0, 0), "ShinHL": (16, 0, 0), "LegHR": (22, 0, 0), "Head": (6, 0, 14), "Jaw": (-14, 0, 0),
        "Tail": (0, 0, 14), "Tail2": (0, 0, 16)}
SHADE = .75
HIDE_ = K.fur((98, 200, 130), (28, 128, 92), (10, 74, 76), (8, 38, 52))
TOP, HIDE, LOW, INK = HIDE_(.42), HIDE_(), HIDE_(-.45), HIDE_(-.90)
PALE = ((246, 252, 216), (226, 238, 184), (168, 196, 132))
LIME = ((206, 234, 150), (166, 208, 118), (108, 160, 92))
MINT = ((190, 252, 212), (142, 234, 184), (84, 186, 144))
STONE = ((112, 146, 118), (78, 112, 92), (46, 78, 70))
BONE = ((255, 252, 234), (248, 240, 214), (204, 190, 160))
OLD_GOLD = ((255, 226, 126), (246, 178, 48), (176, 108, 30))
GUM = ((226, 84, 112), (198, 58, 90), (138, 32, 72))
MAW = ((122, 26, 70), (92, 18, 58), (62, 12, 44))
TONGUE = ((246, 128, 146), (228, 92, 118), (164, 50, 88))
PIT = ((14, 34, 40), (10, 26, 32), (8, 20, 26))
GLOW = (60, 214, 255)
SHINE = (GLOW,) * 3
P, HEAD_K, TILT, HINGE, GAPE = A((0, -2.05, 2.38)), 1.30, -14, A((0, .12, -.20)), 22
EYES, LOOK = A((.74, -.77, .45)), X.unit((.60, -.79, .10))
LEGS = {"FL": ((1.10, -1.25, 1.90), (2.35, -1.55, 1.95), (2.55, -2.05, .80), (2.62, -2.45)), "FR": ((-1.10, -1.25, 1.90), (-2.35, -.95, 1.90), (-2.50, -1.10, .78), (-2.55, -1.35)),
        "HL": ((1.0, 1.50, 1.60), (2.20, 1.05, 1.85), (2.42, 1.70, .80), (2.50, 1.42)), "HR": ((-1.0, 1.50, 1.60), (-2.15, 1.60, 1.85), (-2.38, 2.35, .80), (-2.46, 2.08))}
TAIL = F.curve([(.02, 2.15, 1.48), (.20, 3.10, 1.30), (.85, 4.25, 1.05), (1.95, 5.05, 1.05), (2.80, 5.05, 1.95), (3.05, 4.70, 3.05)], 14)
WIDE, HIGH = np.interp(range(15), (0, 6, 14), (.88, .52, .13)), np.interp(range(15), (0, 6, 14), (.76, .60, .22))
HORN = F.curve([(.62, .02, .70), (.98, .55, 1.12), (1.22, 1.25, 1.36), (1.18, 1.95, 1.86)], 6)
KEPT = ("Helm", "Stars")                                    # its things that stay as they were cut
SKULL = [(.60, -.30, .54, .60, .46, .14), (.12, -.32, .66, .80, .52, .20), (-.40, -.28, .62, .80, .48, .18), (-.82, -.18, .44, .66, .40, .13), (-1.30, -.14, .33, .53, .34, .10), (-2.02, -.09, .28, .42, .30, .08),
         (-2.36, -.11, .31, .47, .34, .09), (-2.70, -.14, .38, .60, .44, .13), (-2.98, -.13, .37, .56, .40, .13), (-3.12, -.07, .28, .44, .30, .10)]
CHEEK = [(-1.16, (.10, .58), -.16, .08, .06), (-.62, (.10, .90), -.26, .16, .11), (-.06, (.10, 1.07), -.48, .22, .15), (.40, (.10, 1.04), -.52, .20, .15), (.66, (.10, .78), -.36, .12, .11)]
LIP = [(-3.09, (.0, .44), -.17, -.02, .05), (-2.68, (.10, .645), -.22, -.01, .07), (-2.12, (.10, .49), -.10, .06, .06), (-1.72, (.10, .52), -.12, .04, .06), (-1.16, (.12, .72), -.25, -.04, .07),
       (-.62, (.14, .91), -.21, -.04, .06), (-.14, (.16, 1.0), -.12, .02, .05)]
JAW = [(.08, -.72, -.30, .70, .80, .15), (-.42, -.64, -.28, .66, .82, .13), (-1.12, -.54, -.27, .50, .63, .11), (-1.72, -.49, -.25, .36, .46, .09), (-2.16, -.49, -.23, .36, .47, .09), (-2.62, -.53, -.26, .46, .55, .11),
       (-2.90, -.50, -.27, .38, .46, .10), (-3.02, -.43, -.30, .26, .32, .06)]


def prepare(b, clay):
    S.measure(b)
    for n, p in b.pet.parts.items():
        if not n.startswith(("Lid", *KEPT)):
            empty(p)
    R = K.turn((TILT, 0, 0))
    b.head = Frame(clay, "Head", P, R=R, k=HEAD_K)
    J = K.turn((TILT + GAPE, 0, 0))
    b.jaw = Frame(clay, "Jaw", b.head.at(HINGE) - J @ HINGE * HEAD_K, R=J, k=HEAD_K)
    S.eye_place(b, b.head, EYES, LOOK, 1.2, EYE, (8, 62, 66))


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, S.under(len(SKULL) - 1, HIDE, GUM), rows=SKULL)
    K.cheeks(f, HIDE, rows=CHEEK)
    K.lips(f, TOP, rows=LIP, gum=GUM)
    K.jaw(j, S.under(len(JAW) - 1, HIDE, PALE, MAW), rows=JAW)
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, HIDE), HIDE, HIDE, LOW, PIT, fall=-15, slant=-14, s=1.2)
    S.temple(f, HIDE, ((.74, -.46, .45), (.70, .02, .47), (.56, .50, .36)), .33)
    K.brow(f, TOP, ((.20, -1.36, .37), (.42, -1.08, .62), (.74, -.70, .84), (1.02, -.22, .90)), .15, .10)
    # two keels run from the nose to the brows, two raised rims with dark holes on the tip
    S.pod(clay, "Head", [f.at(p) for p in ((.25, -2.52, .31), (.26, -1.96, .30), (.33, -1.40, .36), (.42, -1.02, .46))], [(.05, .03), (.11, .08), (.12, .09), (.07, .04)], f.R @ A((0, 0, 1.0)), TOP, twin=True)
    f.form([(-2.52, (.09, .27), .30, .40, .03), (-2.76, (.05, .34), .28, .53, .08), (-2.98, (.05, .33), .26, .52, .08), (-3.07, (.08, .28), .28, .44, .05)], TOP)
    S.nostril(f, (.185, -3.055, .385), (.062, .046), PIT)
    # horns: a great pair that sweeps back, a small pair below, thorns on the skull whose tips burn, a fan of two blades behind the jaw
    S.horn(clay, "Head", [f.at(p) for p in HORN], f.R @ A((0, -.4, 1.0)), .27, (STONE, STONE, LIME, PALE, BONE, BONE), tip=.14, twin=True)
    S.horn(clay, "Head", [f.at(p) for p in ((.92, .22, .08), (1.44, .58, .17), (1.66, .92, .28), (1.76, 1.24, .50))], (0, 0, 1), .175, (STONE, LIME, BONE), twin=True)
    for y, z, q in ((-.42, .60, .46), (.14, .66, .62)):
        S.blade(clay, "Head", f.at((0, y, z)), f.R @ A((0, 0, 1.0)), (0, 1, 0), q, .27 * q ** .5, .085, (LOW, LOW, HIDE), "HeadGlow")
    for y, z, q in ((.10, -.20, .80), (.40, .10, .90)):
        S.blade(clay, "Head", f.at((.98, y, z)), f.R @ X.unit((.80, .60, .05)), f.R @ A((0, .5, -.35)), q, .20, .080, (HIDE, HIDE, MINT), twin=True, lean=.4)
    # the mouth: ridges on the palate, gums, a tongue in one piece, the whirl it carries: one clear spiral of light
    for i in range(4):
        f.add((0, -.95 - .46 * i, -.13), (.32 - .02 * i, .07, .035), tone=TONGUE, twin=False, bev=0)
    f.add((0, -.02, -.34), (.64, .08, .28), tone=MAW, twin=False, bev=0)
    j.form([(y, (x - .13, x), -.31, -.205, .02) for y, x in ((-2.90, .41), (-2.62, .49), (-2.16, .41), (-1.72, .40), (-1.12, .56), (-.42, .73))], GUM)
    j.form([(-.20, -.27, -.19, .40, .34, .03), (-.80, -.27, -.13, .40, .32, .05), (-1.44, -.26, -.13, .30, .24, .05), (-1.84, -.25, -.17, .15, .11, .03)], TONGUE)
    o = A((0, -1.22, .13))
    t = np.linspace(0, 1, 17)
    w, r = 2 * math.pi * (1.9 * t + .15), .045 + .265 * t
    S.pod(clay, "JawGlow", [j.at(o + A((math.cos(a), .42 * math.sin(a), .90 * math.sin(a))) * q) for a, q in zip(w, r)], [(.030 + .032 * math.sin(math.pi * min(1, v * .75 + .2)), .045) for v in t], j.R @ A((0, -.90, .42)), SHINE, "trap")
    # teeth: four great ones a side, the small ones between them stand on the wave of the lip
    S.teeth(f, "HeadFace", [(.14, -3.05, -.16, .42, .066), (.38, -2.97, -.17, .64, .090), (.555, -2.66, -.21, .46, .076), (.465, -2.36, -.15, .27, .060), (.425, -2.04, -.10, .22, .054), (.445, -1.72, -.12, .27, .056),
                            (.540, -1.42, -.18, .34, .060), (.635, -1.10, -.24, .66, .094), (.730, -.76, -.22, .30, .058)], BONE, -1, {7: OLD_GOLD})
    S.teeth(j, "JawFace", [(.13, -2.95, -.28, .34, .060), (.32, -2.87, -.27, .60, .084), (.455, -2.58, -.26, .32, .060), (.385, -2.14, -.24, .64, .086), (.385, -1.72, -.25, .28, .054),
                            (.470, -1.34, -.26, .42, .068), (.600, -.92, -.27, .28, .056)], BONE, 1)


def body(b, clay):
    plain, bar = (TOP, TOP, HIDE, LIME, PALE, PALE), (TOP, TOP, LOW, LIME, PALE, PALE)        # every second hoop is one of the dark bars on its flanks
    for i, (y, z, rx, rz, tilt) in enumerate(((-2.03, 2.02, .95, .74, -13), (-1.50, 1.85, 1.27, .87, -6), (-.90, 1.74, 1.39, .91, -4), (-.30, 1.68, 1.43, .92, -2), (.30, 1.64, 1.41, .92, -1),
                                              (.90, 1.60, 1.33, .88, -2), (1.50, 1.56, 1.18, .82, -4), (2.10, 1.50, .98, .75, -5))):
        clay.ring("Body", (0, y, z), rx, rz, .32, bar if i % 2 == 0 and i else plain, tilt)
    # neck and the muscles over the shoulders and the haunches
    S.pod(clay, "Body", [(0, -2.40, 2.36), (0, -2.0, 2.24), (0, -1.40, 2.16), (0, -.80, 2.10)], [(.62, .30), (.84, .55), (.80, .52), (.40, .30)], (0, 0, 1), HIDE)
    S.pod(clay, "Body", [(.80, -2.02, 1.96), (1.06, -1.60, 2.02), (1.10, -1.06, 1.98), (.98, -.50, 1.84)], [(.18, .16), (.44, .44), (.44, .44), (.16, .16)], (0, 0, 1), HIDE, twin=True)
    S.pod(clay, "Body", [(.98, .74, 1.74), (1.02, 1.26, 1.76), (.94, 1.86, 1.74), (.72, 2.30, 1.62)], [(.16, .16), (.42, .46), (.40, .44), (.16, .16)], (0, 0, 1), HIDE, twin=True)
    spots = [(y, np.interp(y, (-1.6, 0, 2.3), (1.0, 1.10, .80))) for y in np.linspace(-1.34, 2.02, 6)]
    top = lambda x, y, out: S.lay(clay, "Body", (x, y, 2), out)                                                # noqa: E731
    beds = [(top(.44 * q, y, (.10, 0, 1)), top(1.0 * q, y, (.50, 0, 1)), q) for y, q in spots]
    rows = [[top(x * q, y + .335, (x * .45, 0, 1))[0] + (0, 0, .035) for x in (-1.24, -.80, -.26, .26, .80, 1.24)] for y, q in spots]
    ridge = [top(0, y, (0, 0, 1))[0] for y in np.linspace(-1.62, 1.98, 7)]
    edge = [top(1.30 - .05 * abs(i - 1.6), y, (.7, 0, 1))[0] for i, y in enumerate((-.62, .02, .66, 1.30))]
    for (p, o), (p1, o1), q in beds:                        # two rows of large plates a side, a strip of light between one row and the next
        S.scute(clay, "Body", p, (.12, 0, 1), (0, 1, 0), .26 * q, .29, TOP, .15)
        S.scute(clay, "Body", p1, (.52, 0, 1), (0, 1, 0), .25 * q, .29, HIDE, .13)
    for r in rows:
        S.pod(clay, "BodyGlow", r, [(.060, .035)] * 6, (0, 0, 1), SHINE, "trap")
    for i, p in enumerate(ridge):                           # the crest: broad thorns that lean back, their tips burn; a low one along each flank
        q = (.92, 1.26, 1.02, 1.34, 1.0, 1.14, .84)[i]
        S.blade(clay, "Body", p, (0, .10, 1), (0, 1, 0), q, .42 * q ** .5, .13, (LOW, LOW, HIDE), "BodyGlow", lean=.66)
    for i, p in enumerate(edge):
        S.blade(clay, "Body", p, (.70, 0, 1), (0, 1, 0), (.54, .60, .56, .46)[i], .20, .09, (HIDE, HIDE, MINT), twin=True)


def legs(clay):
    for tag, (h, k, w, (fx, fy)) in LEGS.items():
        x = 1 if tag[1] == "L" else -1
        S.sprawl(clay, tag, h, k, w, (fx, fy), (TOP, HIDE, LOW, LOW), s=1.06)
        clay.paw("Shin" + tag, fx, fy, (-.46, -.155, .155, .46), .135 if tag[0] == "F" else .124, (18, 116, 88), BONE, INK, wide=.57, long=1.05, high=1.05, hook=2.0)
        S.blade(clay, "Shin" + tag, A(k) * .90 + A(w) * .10 + (.06 * x, .22, 0), (.30 * x, 1, .10), (0, 0, 1), .76, .19, .085, (HIDE, HIDE, MINT))      # a spur at the elbow


def tail(clay):
    for q in S.spine(clay, [("Tail", 0, 7), ("Tail2", 7, 14)], TAIL, WIDE, HIGH, (TOP, HIDE, LIME), bands=2, step=.08):
        i = q.i
        if i < 12 and i % 2 == 0:                           # a row of large scales on each side, one a ring
            S.scales(clay, q, (62, -62), TOP, wide=.34, long=1.75, thick=.075)
        if i % 2 == 0:                                      # the crest of the back runs on, high and flat like the blade of an oar
            s = (1.0, .98, .80, .92, .82, .70, .56)[i // 2]
            S.blade(clay, q.part, q.z + q.up * q.high * .92 - q.way * q.long * .2, q.up, q.way, s, .36 * s ** .5, .11, (LOW, LOW, HIDE), q.part + "Glow", lean=.60)
        if i in (0, 2):
            for e in (1, -1):
                S.blade(clay, q.part, q.z + q.side * e * q.wide * .72 + q.up * q.high * .74, q.up + q.side * e * .6, q.way, .46, .18, .08, (HIDE, HIDE, MINT))
    e, d = TAIL[14], X.unit(TAIL[14] - TAIL[13])            # its end: one long blade of light between two of horn
    x = X.unit(np.cross(d, (0, 0, 1.0)))
    v = np.cross(x, d)
    S.pod(clay, "Tail2Glow", [e - d * .20, e + d * .40, e + d * .80, e + d * 1.10], [(.16, .08), (.20, .10), (.13, .08), (.02, .03)], x, SHINE, "dia")
    for s in (1, -1):
        S.pod(clay, "Tail2", [e - d * .34, e + d * .10 + v * s * .22, e + d * .56 + v * s * .32], [(.11, .08), (.13, .08), (.02, .03)], x, MINT, "dia")


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    legs(clay)
    tail(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _s15_sea as Y
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .046)
    d, m, l = X.tones("gold")
    for i, r in ((1, .275), (2, .240)):                     # two rings of old gold on each great horn
        for s in (1, -1):
            a, z = (f.at(HORN[i + e] * (s, 1, 1)) for e in (0, 1))
            c = a + (z - a) * .45
            t = X.unit(z - a) * .085
            put("Head", K.sleeve(c - t, c + t, f.R @ A((0, -.4, 1)), r, r, [d, l, m, d], ((0, -.05), (.12, .07), (.88, .07), (1, -.05))))
    rim = ((0, -.05), (.04, .14), (.24, .14), (.30, .07), (.70, .07), (.76, .14), (.96, .14), (1, -.05))
    for tag, name, t0, t1 in (("FL", "iron", .52, .84), ("HR", "gold", .56, .80)):
        _, k, w, _ = LEGS[tag]
        k, w, s = A(k), A(w), 1 if tag[1] == "L" else -1
        d, m, l = X.tones(name)
        put("Shin" + tag, K.sleeve(k + (w - k) * t0, k + (w - k) * t1, (s, 0, 0), .33, .33, [d, l, d, m if name == "iron" else A((132, 34, 44)), d, l, d, d], rim))
    k, w = A(LEGS["FL"][1]), A(LEGS["FL"][2])               # the chain of the anchor hangs from the shackle
    c = k + (w - k) * .68 + (.43, 0, 0)
    put("ShinFL", X.stud(c - (.02, 0, 0), (1, 0, 0), .11, "iron"))
    put("ShinFL", X.chain([c + (.05, 0, -.02), c + (.13, .12, -.38), (3.14, c[1] + .40, .40), (2.98, c[1] + .80, .13), (2.80, c[1] + 1.25, .11)], .44, .27, .056, "iron", (1, 0, 0)))
    KELP = ((96, 118, 34), (142, 164, 50), (190, 204, 84))
    for tag, x, y, way in (("LegFL", 1.72, -1.42, -1), ("LegHR", -1.62, 1.58, 1)):         # kelp: three long bent leaves from one root lie over its shoulder and its haunch
        p = S.lay(clay, tag, (x, y, 2), (0, 0, 1))[0]
        for g, q in ((-38, .92), (36, 1.0), (-2, 1.18)):
            u = A((math.sin(math.radians(g)), way * math.cos(math.radians(g)), 0))
            line = F.curve([p - (0, 0, .04), p + u * .36 + (0, 0, .15), p + u * .74 + (0, 0, .0), p + u * .92 + (0, 0, -.42 * q), p + u * .84 + (0, 0, -.86 * q), p + u * 1.0 + (0, 0, -1.14 * q)], 9)
            v, rows = np.cross(u, (0, 0, 1.0)), []
            for i, r in enumerate((.05, .11, .155, .17, .165, .15, .125, .09, .055, .012)):
                n = X.unit(np.cross(v, X.unit(line[min(i + 1, 9)] - line[max(i - 1, 0)])))
                n = n if n @ (u + (0, 0, 1.0)) > 0 else -n
                rows.append([line[i] - v * r, line[i] + n * .055, line[i] + v * r, line[i] - n * .02])
            put(tag, X.rings(rows, [KELP[1], KELP[2], KELP[2], KELP[2], KELP[1], KELP[2], KELP[1], KELP[1], KELP[1]]))
    p, _ = S.lay(clay, "Body", (-.92, -1.15, 2), (0, 0, 1))
    put("Body", Y.tree(p - (0, 0, .06), (-.4, .1, 1), (0, 1, 0), .62, .13, 1, [(0, (170, 40, 80)), (1, (255, 110, 120))], [(0, (255, 214, 190)), (1, (255, 236, 214))], 40, seed=3))
    S.reach(b)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
