"""DeepjawCroc, version B "all blocks": low and as broad as a ship. The snout is a row of flat blocks that gets narrow behind the nose and wide again at its tip, so that the lip runs
in the wave of a real crocodile and the great teeth of the jaw stand in the notch; the eyes sit in two turrets. On its back lie rows of plates with keels, light between them, and
a crest of broad thorns whose tips burn. Finely cut are only its things: the rings of gold on the horns, the shackle with its chain, the cuff, the helm round its tail, kelp and coral.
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
EYES, LOOK = A((.76, -.80, .43)), X.unit((.58, -.80, .13))
LEGS = {"FL": ((1.10, -1.25, 1.90), (2.35, -1.55, 1.95), (2.55, -2.05, .80), (2.62, -2.45)), "FR": ((-1.10, -1.25, 1.90), (-2.35, -.95, 1.90), (-2.50, -1.10, .78), (-2.55, -1.35)),
        "HL": ((1.0, 1.50, 1.60), (2.20, 1.05, 1.85), (2.42, 1.70, .80), (2.50, 1.42)), "HR": ((-1.0, 1.50, 1.60), (-2.15, 1.60, 1.85), (-2.38, 2.35, .80), (-2.46, 2.08))}
TAIL = F.curve([(.02, 2.15, 1.48), (.20, 3.10, 1.30), (.85, 4.25, 1.05), (1.95, 5.05, 1.05), (2.80, 5.05, 1.95), (3.05, 4.70, 3.05)], 14)
WIDE, HIGH = np.interp(range(15), (0, 6, 14), (.88, .52, .13)), np.interp(range(15), (0, 6, 14), (.76, .60, .22))
HORN = F.curve([(.62, .02, .70), (.98, .55, 1.12), (1.22, 1.25, 1.36), (1.18, 1.95, 1.86)], 6)
KEPT = ("Helm", "Stars")                                    # its things that stay as they were cut


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Lid", *KEPT)):
            empty(p)
    R = K.turn((TILT, 0, 0))
    b.head = Frame(clay, "Head", P, R=R, k=HEAD_K)
    J = K.turn((TILT + GAPE, 0, 0))
    b.jaw = Frame(clay, "Jaw", b.head.at(HINGE) - J @ HINGE * HEAD_K, R=J, k=HEAD_K)
    K.eye_place(b, b.head.at(EYES), R @ LOOK, .40, .22, (8, 62, 66))


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    one = lambda c, h, rot=(0, 0, 0), tone=HIDE, **k: f.add(c, h, rot, tone, twin=False, **k)                   # noqa: E731
    two = lambda c, h, rot=(0, 0, 0), tone=HIDE, **k: f.add(c, h, rot, tone, twin=True, **k)                    # noqa: E731
    bar = lambda a, z, up, w, t, tone=HIDE, **k: f.bar(a, z, up, w, t, tone, **dict(dict(twin=True, bev=.022), **k))        # noqa: E731
    horn = lambda pts, up, r, tones, slim: clay.horn("Head", [f.at(p) for p in pts], f.R @ A(up, float), r * HEAD_K, tones, slim=slim, twin=True)      # noqa: E731
    # masses: skull and its flat roof, the snout in four steps: broad, narrow, narrowest, broad again
    one((0, .06, .14), (.78, .54, .42))
    one((0, .12, .60), (.48, .46, .11), (3, 0, 0), TOP, bev=.04)
    one((0, -.86, .13), (.62, .46, .25))
    one((0, -1.55, .09), (.45, .50, .20))
    one((0, -2.14, .08), (.41, .36, .18), tone=LOW)
    one((0, -2.72, .11), (.53, .34, .21), bev=.07)
    # the bridge of the nose in plates, two keels run from the nostrils to the brows
    for i, (y, z, w) in enumerate(((-2.36, .285, .20), (-1.98, .295, .21), (-1.58, .325, .24), (-1.18, .40, .27), (-.76, .50, .30))):
        one((0, y, z), (w, .25, .05), (10, 0, 0), TOP if i % 2 == 0 else HIDE)
    bar((.27, -2.46, .27), (.33, -1.62, .31), (0, 0, 1), .085, .075, LOW)
    bar((.32, -1.72, .31), (.48, -.82, .47), (0, 0, 1), .10, .085, HIDE, bev=.03)
    # the nose: a cushion with two raised rims
    one((0, -2.80, .34), (.36, .24, .08), (-4, 0, 0), HIDE, bev=.05)
    two((.18, -2.87, .43), (.125, .15, .075), (8, -8, 12), TOP, bev=.04)
    two((.20, -3.015, .42), (.060, .02, .042), (8, -8, 12), PIT, bev=0)
    two((.235, -3.05, .06), (.205, .06, .15), (0, 0, 9), HIDE, bev=.045)
    # the roots of the great teeth swell the side of the snout
    two((.50, -2.66, .07), (.115, .20, .15), (0, 0, -4), TOP, bev=.05)
    two((.585, -1.16, .06), (.12, .26, .16), (0, 0, 10), TOP, bev=.05)
    two((.44, -1.66, .06), (.07, .18, .11), (0, 0, 2), LOW, bev=.03)
    # lip in the wave of a crocodile, gum below it, the roof of the mouth
    lip = [(.0, -3.10, -.09), (.40, -3.02, -.09), (.60, -2.68, -.13), (.50, -2.20, -.03), (.47, -1.74, -.05), (.65, -1.16, -.16), (.84, -.58, -.10), (.99, -.04, .03)]
    S.line(f, lip, (1, -.3, 0), .080, .062, (HIDE, TOP))
    S.line(f, lip, (1, -.3, 0), .050, .050, (GUM,), shift=(-.03, .04, -.10), bev=0)
    one((0, -1.50, -.115), (.39, 1.40, .02), tone=GUM, bev=0)
    for i in range(5):
        one((0, -.70 - .46 * i, -.145), (.34, .07, .025), tone=TONGUE, bev=0)
    one((0, -.02, -.34), (.66, .08, .30), tone=MAW, bev=0)
    # cheek bone below the eye, the muscle of the jaw, the corner of the skull behind the eye
    bar((.62, -1.12, .16), (1.05, -.06, .24), (.8, -.4, .3), .105, .10, TOP, bev=.03)
    two((.90, .16, -.02), (.21, .42, .28), (8, 0, -4), LOW, bev=.08)
    two((.80, .26, .42), (.24, .34, .20), (-8, 10, 0), HIDE, bev=.05)
    f.coat((1.09, .16, .10), (1, 0, 0), (0, 1, -.15), 3, 2, .22, .36, (TOP, HIDE), lift=10, thick=.05)
    # the turrets of the eyes under two heavy brows
    two((.60, -.30, .58), (.25, .40, .22), (2, 0, -10), LOW, bev=.05)
    two((1.00, -.43, .43), (.07, .21, .18), (0, 0, -14), LOW, bev=.03)
    e = K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, HIDE)
    K.eye_blocks(e, HIDE, LOW, INK, PIT, fall=-17, slant=-13, s=1.1)
    bar((.38, -1.10, .63), (1.06, -.56, .80), (.1, -.5, 1), .095, .080, TOP, bev=.035)
    bar((.42, -.84, .78), (1.05, -.04, .92), (.1, -.35, 1), .13, .070, HIDE, bev=.03)
    # horns: a great pair that sweeps back, a small pair below, thorns on the skull, a fan of blades behind the jaw
    horn(HORN, (0, -.4, 1), .200, (STONE, STONE, LIME, PALE, BONE, BONE), (1, .92, .80, .64, .46, .26))
    horn(((.98, .22, .12), (1.44, .58, .17), (1.66, .92, .28), (1.76, 1.22, .48)), (0, 0, 1), .130, (STONE, LIME, BONE), (1, .70, .38))
    for y, z, q in ((-.52, .60, .40), (-.04, .70, .52), (.44, .68, .46)):
        S.blade(clay, "Head", f.at((0, y, z)), f.R @ A((0, 0, 1.0)), (0, 1, 0), q, .19 * q / .5, .075, (INK, LOW, HIDE), "HeadGlow")
    for y, z, q in ((.02, -.16, .74), (.34, .10, .86)):
        S.blade(clay, "Head", f.at((1.02, y, z)), f.R @ X.unit((.80, .60, .05)), f.R @ A((0, .5, -.35)), q, .20 * q, .060, (LOW, HIDE, MINT), twin=True, lean=.4)
    # the jaw: floor, two rails with a lip, a chin, muscles behind
    j.add((0, -.42, -.44), (.70, .58, .16), tone=HIDE)
    j.add((0, -1.34, -.39), (.45, .52, .13), tone=HIDE)
    j.add((0, -2.06, -.37), (.37, .38, .12), tone=LOW)
    j.add((0, -2.64, -.36), (.45, .32, .13), tone=HIDE, bev=.06)
    j.add((.84, -.08, -.44), (.18, .40, .26), (0, 0, -6), LOW, twin=True, bev=.08)
    rim = [(.0, -2.98, -.30), (.36, -2.92, -.30), (.52, -2.62, -.29), (.43, -2.14, -.25), (.42, -1.68, -.27), (.60, -1.10, -.29), (.79, -.54, -.30), (.92, -.10, -.30)]
    S.line(j, rim, (1, -.3, 0), .095, .070, (TOP, HIDE))
    S.line(j, rim, (1, -.3, 0), .045, .050, (GUM,), shift=(-.03, .04, .10), bev=0)
    j.add((0, -1.44, -.235), (.40, 1.36, .02), tone=MAW, bev=0)
    j.add((0, -.62, -.195), (.36, .46, .045), (-3, 0, 0), TONGUE, bev=.03)
    j.add((0, -1.26, -.185), (.27, .34, .040), (2, 0, 0), TONGUE, bev=.03)
    j.add((0, -1.76, -.200), (.16, .24, .035), (5, 0, 0), TONGUE, bev=0)
    for i, (y, w) in enumerate(((-2.56, .33), (-2.10, .30), (-1.62, .33), (-1.10, .42), (-.54, .56))):          # pale plates under the chin, the front one over the next
        j.add((0, y, -.52 - .012 * i), (w, .29, .055), (5, 0, 0), PALE, bev=.03)
    for g in (0, 120, 240):                                 # the whirl it carries in its throat
        pts = []
        for t in range(4):
            w, r = math.radians(g + 70 * t), .10 + .135 * t
            pts.append(A((0, -.42, .12)) + A((math.cos(w), .24 * math.sin(w), .97 * math.sin(w))) * r)
        for i in range(3):
            j.bar(pts[i], pts[i + 1], (0, -1, .25), (.080, .10, .060)[i], .045, SHINE, twin=False, part="JawGlow", cut=(-.08, 1.08))
    # teeth: four great ones a side, the small ones between them stand on the wave of the lip
    S.teeth(f, "HeadFace", [(.15, -3.07, -.17, .40, .062), (.40, -2.99, -.18, .60, .082), (.585, -2.70, -.23, .44, .070), (.555, -2.42, -.18, .24, .055), (.480, -2.00, -.12, .20, .050), (.500, -1.70, -.14, .24, .052),
                            (.570, -1.42, -.20, .34, .060), (.655, -1.10, -.26, .60, .085), (.735, -.84, -.23, .30, .058), (.815, -.58, -.19, .22, .052)], BONE, -1, {7: OLD_GOLD})
    S.teeth(j, "JawFace", [(.14, -2.95, -.20, .30, .055), (.33, -2.89, -.20, .52, .076), (.480, -2.62, -.19, .28, .056), (.435, -2.16, -.15, .56, .078), (.410, -1.82, -.16, .24, .052), (.475, -1.48, -.17, .26, .052),
                            (.570, -1.18, -.19, .40, .066), (.665, -.88, -.19, .24, .054), (.750, -.60, -.20, .20, .050)], BONE, 1)


def body(b, clay):
    two = lambda c, h, rot=(0, 0, 0), tone=HIDE, **k: clay.add("Body", c, h, rot, tone, twin=True, **k)          # noqa: E731
    clay.add("Body", (0, .10, 1.66), (1.10, 2.10, .60), tone=INK, bev=0)
    plain, bar = (TOP, TOP, HIDE, HIDE, LOW, LOW), (HIDE, HIDE, LOW, INK, INK, LOW)          # every second hoop is one of the dark bars on its flanks
    for i, (y, z, rx, rz, tilt) in enumerate(((-2.02, 1.98, 1.00, .76, -10), (-1.44, 1.84, 1.28, .87, -6), (-.86, 1.74, 1.39, .91, -4), (-.28, 1.68, 1.43, .92, -2), (.30, 1.64, 1.41, .92, -1),
                                              (.88, 1.60, 1.33, .88, -2), (1.46, 1.56, 1.20, .82, -4), (2.04, 1.50, 1.02, .75, -5))):
        clay.ring("Body", (0, y, z), rx * (1 if i % 2 else .975), rz * (1 if i % 2 else .985), .34, bar if i % 2 == 0 and i else plain, tilt, thick=.18, bev=0)
    # neck, the muscles over the shoulders and the haunches
    clay.add("Body", (0, -1.95, 2.12), (.78, .52, .56), (-12, 0, 0), LOW, bev=.08)
    two((.98, -1.28, 2.00), (.44, .62, .44), (0, 26, 6), HIDE, bev=.10)
    two((.90, 1.48, 1.74), (.42, .68, .46), (0, 26, -4), HIDE, bev=.10)
    clay.coat("Body", (.92, 2.06, 1.96), (.40, 1, .30), (.1, .2, -1), 3, 2, .34, .46, (HIDE, LOW), lift=10, thick=.055)
    # pale plates from the throat to the root of the tail, the front one over the next
    for i, (y, z, w) in enumerate(((2.10, .84, .60), (1.50, .77, .74), (.90, .745, .84), (.30, .735, .90), (-.30, .755, .92), (-.90, .81, .90), (-1.48, .93, .82), (-2.02, 1.16, .70), (-2.42, 1.48, .56))):
        clay.add("Body", (0, y, z), (w, .36, .10), (-26 if i == 8 else -20 if i == 7 else -9, 0, 0), PALE, bev=.04)
    # rows of plates with keels on its back, light in the seams between the rows
    for i, y in enumerate(np.arange(-1.62, 2.3, .56)):
        q = np.interp(y, (-1.6, 0, 2.3), (1.0, 1.08, .80))
        for k, (x, w) in enumerate(((.40, .235), (.93, .225))):
            p, o = S.lay(clay, "Body", (x * q, y, 2), (.10 + .34 * k, 0, 1))
            S.scute(clay, "Body", p + o * .02, (.10 + .42 * k, 0, 1), (0, 1, 0), w * q, .25, ((TOP, MINT), (HIDE, TOP))[(i + k) % 2], keel=.085 - .02 * k)
            clay.add("BodyGlow", p + A((0, .285, -.005)), (w * q * .92, .040, .055), (0, (8, 24)[k], 0), SHINE, twin=True, bev=0)
    # two rows of broad scales on the flank between the legs
    for r, z in enumerate((1.32, 1.72)):
        for i in range(4):
            p, o = S.lay(clay, "Body", (1, -.66 + .46 * i + .22 * r, z), (1, 0, 0))
            clay.hair("Body", p - (.02, .20, 0), o, (0, 1, -.12), .44, .60, LIME if r == 0 else (HIDE, TOP)[i % 2], 9, .055)
    # the crest: broad thorns that lean back, their tips burn; a low one along each flank
    crest = [(i, y, S.lay(clay, "Body", (0, y, 2), (0, 0, 1))[0][2]) for i, y in enumerate((-1.62, -1.04, -.44, .18, .80, 1.40, 1.96))]
    edge = [S.lay(clay, "Body", (1.24 - .05 * abs(i - 1.6), y, 2), (.5, 0, 1))[0] for i, y in enumerate((-1.30, -.62, .10, .80, 1.46))]
    for i, y, z in crest:
        q = (.92, 1.28, .98, 1.36, .96, 1.18, .84)[i]
        S.blade(clay, "Body", (0, y, z), (0, .10, 1), (0, 1, 0), q, .37 * q ** .5, .095, (INK, LOW, HIDE), "BodyGlow", lean=.66)
    for i, p in enumerate(edge):
        S.blade(clay, "Body", p, (.62, 0, 1), (0, 1, 0), (.50, .58, .62, .56, .46)[i], .17, .070, (LOW, HIDE, MINT), twin=True)


def legs(clay):
    for tag, (h, k, w, (fx, fy)) in LEGS.items():
        x = 1 if tag[1] == "L" else -1
        S.sprawl(clay, tag, h, k, w, (fx, fy), (TOP, HIDE, LOW, INK), s=1.06)
        clay.paw("Shin" + tag, fx, fy, (-.46, -.155, .155, .46), .135 if tag[0] == "F" else .124, LOW, BONE, INK, wide=.57, long=1.05, high=1.05, hook=2.0)
        for i, q in enumerate((.72, .60, .46) if tag in ("FR", "HL") else (.72,)):          # a fin of blades behind the arm, as far as no cuff sits there
            p = A(k) * (.92 - .34 * i) + A(w) * (.08 + .34 * i) + (.06 * x, .22, 0)
            S.blade(clay, "Shin" + tag, p, (.30 * x, 1, .10), (0, 0, 1), q, .17 * q ** .5, .060, (LOW, HIDE, MINT))


def tail(clay):
    got = S.spine(clay, lambda i: "Tail" if i < 7 else "Tail2", TAIL, WIDE, HIGH, (HIDE, LOW), bev=(0, 0))
    clay.add("Tail2", TAIL[7], (WIDE[7] * .92, WIDE[7] * .92, HIGH[7] * .92), (0, 0, 40), LOW, bev=.06)
    for q in got:
        i, glow = q.i, q.part + "Glow"
        clay.bar(q.part, q.mid - q.way * q.long * .46, q.mid + q.way * q.long * .52, q.up, q.wide * .62, .07, (LIME, PALE)[i % 2], lift=-q.high * .97)
        if i < 12:
            S.scales(clay, q, (62, -62), (TOP, HIDE), wide=.52, long=1.15, thick=.055)
        if i < 11:
            S.scales(clay, q, (104, -104), (LIME,), wide=.40, long=1.05, thick=.05)
        s = (.92, .74, .90, .66, 0, .70, .86, .64, .80, .60, .66, .50, .54, 0)[i]
        if s:                                               # the crest of the back runs on, high and flat like the blade of an oar
            S.blade(clay, q.part, q.mid + q.up * q.high * .9, q.up, q.way, s, .25 * s ** .5, .080, (INK, LOW, HIDE), glow if i % 2 == 0 else None, lean=.58)
        if i < 4:
            for e in (1, -1):
                S.blade(clay, q.part, q.mid + q.side * e * q.wide * .66 + q.up * q.high * .84, q.up + q.side * e * .5, q.way, .40, .15, .060, (LOW, HIDE, MINT))
    e, q = TAIL[14], got[-1]                                # its end: one long blade of light between two of horn
    clay.lock("Tail2Glow", [e - q.way * .20, e + q.way * .45, e + q.way * .85, e + q.way * 1.10], q.side, .20, .085, (SHINE,), slim=(1, .66, .32))
    for s in (1, -1):
        clay.lock("Tail2", [e - q.way * .30, e + q.way * .10 + q.up * s * .26, e + q.way * .52 + q.up * s * .30], q.side, .13, .065, (LOW, MINT), slim=(1, .6))


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    legs(clay)
    tail(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .046)
    d, m, l = X.tones("gold")
    for i, r in ((1, .275), (2, .245)):                     # two rings of old gold on each great horn
        for s in (1, -1):
            a, z = (f.at(HORN[i + e] * (s, 1, 1)) for e in (0, 1))
            c = a + (z - a) * .45
            t = X.unit(z - a) * .085
            put("Head", K.sleeve(c - t, c + t, f.R @ A((0, -.4, 1)), r, r, [d, l, d, d], ((0, -.05), (.12, .08), (.88, .08), (1, -.05))))
    rim = ((0, -.05), (.04, .14), (.24, .14), (.30, .07), (.70, .07), (.76, .14), (.96, .14), (1, -.05))
    for tag, name, t0, t1 in (("FL", "iron", .50, .84), ("HR", "gold", .54, .80)):
        _, k, w, _ = LEGS[tag]
        k, w, s = A(k), A(w), 1 if tag[1] == "L" else -1
        d, m, l = X.tones(name)
        bed = m if name == "iron" else A((132, 34, 44))
        put("Shin" + tag, K.sleeve(k + (w - k) * t0, k + (w - k) * t1, (s, 0, 0), .30, .28, [d, l, d, bed, d, l, d, d], rim))
    k, w = A(LEGS["FL"][1]), A(LEGS["FL"][2])               # the chain of the anchor hangs from the shackle
    c = k + (w - k) * .67 + (.40, 0, 0)
    put("ShinFL", X.stud(c - (.02, 0, 0), (1, 0, 0), .11, "iron"))
    put("ShinFL", X.chain([c + (.05, 0, -.02), c + (.13, .12, -.38), (3.12, c[1] + .40, .40), (2.98, c[1] + .80, .13), (2.80, c[1] + 1.25, .11)], .44, .27, .056, "iron", (1, 0, 0)))
    from beasts import _s15_sea as Y
    KELP = ((62, 84, 30), (112, 134, 40), (164, 180, 62))
    for tag, x, ys, low in (("LegFL", 1.52, (-.98, -1.36, -1.74), 1.62), ("LegFL", 1.84, (-1.10, -1.46, -1.82), 1.36), ("LegHR", -1.50, (1.20, 1.58, 1.96), 1.44), ("LegHR", -1.82, (1.16, 1.56, 1.94), 1.62)):
        way = np.sign(ys[2] - ys[0])                        # ribbons of kelp hang over its left shoulder and its right haunch
        line = [S.lay(clay, tag, (x, y, 2), (0, 0, 1))[0] + (0, 0, .05) for y in ys] + [S.lay(clay, tag, (x, 0, q), (0, way, 0))[0] + (0, .06 * way, 0) for q in (2.05, 1.78)]
        line.append(A((x + .03, line[-1][1] + .05 * way, low - .36)))
        rows = []
        for i, p in enumerate(line):
            d = X.unit(line[min(i + 1, 5)] - line[max(i - 1, 0)])
            v, r = A((1.0, 0, 0)), (.05, .14, .10, .16, .11, .03)[i]
            n = X.unit(np.cross(v, d) * -way)
            rows.append([p - v * r, p + n * .045, p + v * r, p - n * .03])
        put(tag, X.rings(rows, [KELP[1], KELP[2], KELP[1], KELP[2], KELP[1]]))
    p, _ = S.lay(clay, "Body", (-.92, -1.15, 2), (0, 0, 1))
    put("Body", Y.tree(p - (0, 0, .06), (-.4, .1, 1), (0, 1, 0), .62, .13, 1, [(0, (170, 40, 80)), (1, (255, 110, 120))], [(0, (255, 214, 190)), (1, (255, 236, 214))], 40, seed=3))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
