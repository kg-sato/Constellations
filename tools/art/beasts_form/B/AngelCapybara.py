"""AngelCapybara, version B "all blocks": modelled from some hundred free blocks. The head is a deep blunt box that hardly tapers: a flat line from the nose to the crown,
nostrils high in front, eyes high and far back under a level brow, a split upper lip that hangs over a short jaw, heavy cheeks. A barrel on four pillars with shoulder blades,
elbows, haunches, hocks and webbed toes. Its feathers are flat bars in three rows with stepped golden ends. Finely cut are only its things: halo, laurel, shield, cloth, cuffs, plates.
    python tools/art/turn.py tools/art/beasts_form/B/AngelCapybara.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE = "AngelCapybara", "round", 0, 1.0, 2.9
FACE = 4.2
CLOSE = [("ShinFL", 4.4, 14, 40), ("Body", 6.0, 14, 150), ("Body", 5.0, 10, 55, (0, -1, 0)), ("Body", 5.0, 6, 180), ("WingL", 6.4, 8, 10)]
POSE = {"LegFL": (28, 0, 0), "ShinFL": (-20, 0, 0), "LegFR": (-26, 0, 0), "LegHL": (-26, 0, 0), "ShinHL": (18, 0, 0), "LegHR": (26, 0, 0), "Head": (8, 0, 24), "WingL": (0, -28, 0), "WingR": (0, 28, 0), "Tail": (0, 0, 20)}
SHADE = .72                                                 # how strong the baked shade is: many small forms make shade enough of their own
FUR = K.fur((240, 190, 126), (182, 125, 75), (122, 78, 50), (78, 46, 36))
COAT, BACK, DEEP = FUR(), FUR(.24), FUR(-.42)
BELLY = ((222, 178, 128), (208, 162, 114), (170, 124, 84))
CREAM = ((250, 228, 194), (240, 212, 174), (204, 166, 130))
LIP = ((236, 204, 166), (222, 188, 150), (182, 142, 110))
SADDLE = ((160, 108, 74), (142, 93, 64), (104, 66, 50))         # the darker bridge of its nose
NOSE = ((122, 80, 68), (92, 58, 50), (62, 39, 37))
LINE = ((62, 36, 34), (52, 30, 30), (40, 24, 26))
SOLE = ((116, 80, 62), (92, 61, 49), (62, 41, 37))
CLAW = ((84, 62, 58), (58, 41, 41), (38, 27, 29))
INNER = ((212, 156, 130), (188, 130, 108), (152, 98, 84))
LIDS = FUR(-.12)
SNOW = ((248, 250, 255), (238, 243, 254), (208, 216, 240))
DOWN = ((240, 244, 255), (226, 233, 249), (196, 206, 234))
TIP = ((255, 226, 122), (255, 206, 74), (228, 160, 50))
WHITE, GOLD, PALE, LIGHT, IRIS = (255, 255, 255), (255, 200, 62), (255, 232, 138), (255, 226, 130), (94, 55, 30)
METAL = ((226, 150, 36), GOLD, PALE)
HEAD, NOD = (0, -2.30, 4.30), (3, 0, 0)
LEGS = {"FL": ((1.02, -1.30, 2.45), (1.12, -1.38, 1.45), (1.14, -1.46, .84), (1.15, -1.62)), "FR": ((-1.02, -1.30, 2.45), (-1.12, -1.22, 1.45), (-1.14, -1.22, .84), (-1.15, -1.38)),
        "HL": ((.98, 1.60, 2.40), (1.12, 1.30, 1.45), (1.12, 1.86, .85), (1.15, 1.60)), "HR": ((-.98, 1.60, 2.40), (-1.12, 1.18, 1.45), (-1.12, 1.67, .85), (-1.15, 1.41))}
SIGHT, EYES = X.unit((.68, -.73, .05)), A((.93, -.92, .29))   # the way it looks, the place of the L eye in the head


def prepare(b, clay):
    from beasts import _hair as W
    parts = b.pet.parts
    rec, old = [], W.sweep

    def note(path, out, wide, high, *a, **k):
        rec.append((A(path[0], float), A(path[-1], float), X.unit(np.mean(out, 0)), float(wide)))
        return F.Skin([], [])
    W.sweep = note                                          # where the carved wing has its feathers: seventeen places with four feathers each
    w = W.wing((1.0, -.35, 3.95), 5.6, [(0, WHITE), (1, WHITE)], [(0, WHITE), (1, WHITE)], fold=.14, lift=44, pitch=46, size=2, chord=1.08)
    W.sweep = old
    b.wing = [[rec[i] for i in range(k, len(rec), 4)] for k in range(4)], w["elbow"], w["wrist"], w["tip"]
    X.drop(b, "Body", lambda mid, col: not (mid[1] > 1.2 and mid[0] > 1.4 or abs(mid[0]) > 1.3 and abs(mid[1] - .18) < .2 and mid[2] < 2.6))       # satchel and tassels stay
    for n, p in parts.items():
        if n in ("Halo", "HaloGlow", "BodyGlow", "WingLGlow", "WingRGlow") or n.startswith(("Bird", "Lid")):
            continue
        empty(p, n == "Body")
    b.part("HeadGlow", "Head", "glow", None, None, IRIS)
    b.head = Frame(clay, "Head", HEAD, NOD)
    K.eye_place(b, b.head.at(EYES), b.head.R @ SIGHT, .30, .225, LIDS[1])


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f = b.head
    one = lambda c, h, rot=(0, 0, 0), tone=COAT, **k: f.add(c, h, rot, tone, twin=False, **k)                   # noqa: E731
    two = lambda c, h, rot=(0, 0, 0), tone=COAT, **k: f.add(c, h, rot, tone, twin=True, **k)                    # noqa: E731
    # four calls: skull with its snout, cheeks, lips, jaw; the head is a heavy one: deep, blunt, a flat line from the crown to the nose
    h = Frame(clay, "Head", HEAD, NOD, k=1.52)
    K.skull(h, COAT, "heavy")
    K.cheeks(h, COAT, "heavy")
    K.lips(h, CREAM, "heavy", long=1.10)
    K.jaw(h, LIP, "heavy", long=1.09)
    one((0, -1.20, -.455), (.49, .86, .030), (0, 0, 0), LINE, bev=0)        # the dark between the lips: the thin line of a smile, and the cleft
    one((0, -2.17, -.22), (.05, .10, .17), (0, 0, 0), LINE, bev=0)
    one((0, -1.62, .500), (.40, .46, .055), (7, 0, 0), SADDLE, bev=.045)
    # the nose: one broad flat pad of leather that wraps over the edge of the muzzle, two small notches in it, far apart, each under the ledge
    one((0, -2.16, .21), (.47, .13, .20), (0, 0, 0), NOSE)
    one((0, -2.08, .43), (.40, .23, .065), (9, 0, 0), NOSE)
    one((0, -2.245, .345), (.45, .12, .080), (5, 0, 0), NOSE)
    one((0, -2.26, .17), (.25, .11, .125), (0, 0, 0), NOSE)
    two((.455, -2.23, .18), (.062, .105, .155), (0, 0, 9), NOSE)
    one((0, -2.24, .045), (.42, .105, .055), (-6, 0, 0), NOSE)
    two((.33, -2.25, .19), (.10, .05, .10), (0, 0, 0), LINE, bev=0)
    one((0, -2.27, .0), (.07, .08, .07), (0, 45, 0), NOSE)
    for x, z in ((.20, -.17), (.38, -.18), (.29, -.29)):    # where the whiskers sit
        two((x, -2.318, z), (.020, .02, .020), (0, 45, 0), SADDLE, bev=0)
    # one row of hair where the cheek ends
    f.coat((1.09, .06, -.22), (1, .10, .0), (0, 1, -.36), 3, 1, .25, .56, (COAT,))
    # the eye in its socket; the brow falls a little to the outside, that makes it kind
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ SIGHT, COAT), COAT, BACK, LIDS, LINE)
    # small round ears far back: a cup of eight blocks with a rim
    out = X.unit((.50, -.84, .18))
    x = X.unit(np.cross((0, 0, 1.0), out)) * -1
    g = Frame(clay, "EarL", (.90, -1.93, 4.98), R=np.stack([x, -out, X.unit(np.cross(x, -out))], 1), twin=True)
    if g.R[2, 2] < 0:
        g.R = g.R @ np.diag((1.0, 1, -1))
    g.add((0, .02, -.10), (.12, .09, .16), tone=COAT)
    g.add((0, .06, .13), (.20, .045, .19), tone=DEEP)
    g.add((0, .0, .33), (.15, .085, .05), tone=BACK)
    for q in (1, -1):
        g.add((.215 * q, .0, .13), (.05, .085, .15), tone=BACK if q > 0 else COAT)
        g.add((.175 * q, .0, .275), (.055, .08, .055), (0, 45, 0), BACK)
    g.add((0, .005, .12), (.16, .03, .15), tone=INNER)
    g.add((-.02, -.03, .02), (.10, .05, .05), (0, 20, 0), COAT)


def body(b, clay):
    one = lambda c, h, rot=(0, 0, 0), tone=COAT, **k: clay.add("Body", c, h, rot, tone, **k)                     # noqa: E731
    two = lambda c, h, rot=(0, 0, 0), tone=COAT, **k: clay.add("Body", c, h, rot, tone, twin=True, **k)          # noqa: E731
    # one closed piece from the throat over the barrel to the rump, light along the back, pale below
    round_, neck = (BACK, BACK, COAT, COAT, DEEP, BELLY), (BACK, BACK, COAT, COAT, COAT, COAT)
    for y, z, rx, rz, long, tilt, tones in ((-2.12, 3.84, .90, .73, .24, -28, neck), (-1.90, 3.52, 1.05, .89, .28, -22, neck), (-1.60, 3.18, 1.24, 1.03, .30, -11, neck), (-1.20, 2.95, 1.38, 1.13, .36, -3, round_),
                                            (-.50, 3.00, 1.52, 1.19, .42, 0, round_), (.30, 2.98, 1.52, 1.18, .48, 0, round_), (1.12, 2.96, 1.54, 1.19, .40, 0, round_), (1.78, 2.88, 1.42, 1.11, .34, -6, round_),
                                            (2.24, 2.76, 1.18, .97, .26, -12, round_), (2.52, 2.68, .92, .80, .18, -18, round_)):
        clay.ring("Body", (0, y, z), rx, rz, long, tones, tilt)
    # what stands out of it: a breast in two full halves with the bone between them that carries the shield, two round hind quarters
    clay.tube("Body", [(0, -1.96, 3.36), (0, -2.24, 2.90), (0, -2.24, 2.36), (0, -1.86, 1.96)], [(.30, .14), (.42, .20), (.42, .20), (.36, .14)], (0, -1, 0), BACK)
    clay.tube("Body", [(.46, -2.08, 3.86), (.60, -2.06, 3.36), (.70, -2.04, 2.84), (.70, -1.98, 2.34), (.62, -1.62, 1.98)], [(.26, .10), (.42, .20), (.48, .25), (.46, .24), (.32, .14)], (.25, -1, 0), COAT, twin=True)
    clay.tube("Body", [(.66, 1.86, 3.40), (.78, 2.16, 2.94), (.78, 2.14, 2.40), (.68, 1.80, 1.94)], [(.30, .10), (.52, .20), (.54, .20), (.38, .10)], (.55, 1, 0), COAT, twin=True)
    # hair only where it is long: a round of broad locks down the nape, a fringe under the belly, a few behind
    clay.strands("Body", (0, -1.62, 3.34), 1.16, 1.02, range(-42, 43, 28), 1.0, .38, ((BACK, BACK),), back=(0, 1, -.42), curl=((.20, .0, .52), (.02, .02, .48)), slim=(1, .66))
    clay.strands("Body", (0, 1.50, 2.94), 1.38, 1.12, range(-45, 46, 30), .90, .44, ((BACK, BACK),), back=(0, 1, -.30), curl=((.10, .0, .52), (-.06, .02, .48)), slim=(1, .66))
    for i in range(4):
        clay.hair("Body", (1.12, -.56 + .46 * i, 2.10), (.75, 0, -.65), (0, .75, -.7), .34, .46 + .06 * (i % 2), COAT, 6)
    clay.tube("Tail", [(0, 2.62, 3.00), (0, 2.92, 2.84), (0, 3.10, 2.62)], [(.19, .15), (.17, .15), (.10, .10)], (0, .3, 1), COAT)



def legs(b, clay):
    """four pillars: each upper leg one piece with its muscle, each lower leg one piece down to the foot"""
    for tag, (h, k, w, foot) in LEGS.items():
        clay.leg(tag, h, k, w, foot, (BACK, COAT, COAT, DEEP, (DEEP, SOLE)), s=1.42, tuft=False)
    clay.paw("ShinFL", 1.15, -1.62, (-.33, -.11, .11, .33), .098, SOLE, CLAW, LINE, twin=True, shift=(0, .24, 0))
    clay.paw("ShinHL", 1.15, 1.60, (-.27, 0, .27), .125, SOLE, CLAW, LINE, twin=True, shift=(0, -.19, 0))


def wings(b, clay):
    rows, elbow, wrist, tip = b.wing
    root = A((1.0, -.35, 3.95))

    def quill(row, u, k=1.0):
        """the feather at place u (0 = the outermost) of a row, between the seventeen of the carved wing"""
        i = min(int(u), 15)
        t = u - i
        a, z = rows[row][i], rows[row][i + 1]
        p, q, o = (a[j] * (1 - t) + z[j] * t for j in range(3))
        return p, q, X.unit(o), (a[3] * (1 - t) + z[3] * t) * k

    def bar(p, q, o, a, z, wide, thick, tone, lift=0.0):
        """a piece of a feather; one that would go through the cloth when the wing is raised is shorter"""
        for _ in range(20):
            up = K.turn((0, -34, 0)) @ (q - root) + root
            if up[0] > 1.90 or up[2] > 4.15:
                break
            q = p + (q - p) * .95
        clay.bar("WingL", p, q, o, wide, thick, tone, twin=True, cut=(a, z), lift=lift)
    # three rows of flat bars, each with stepped ends; a shaft on the long ones
    n = 11
    for i in range(n):
        p, q, o, w = quill(0, 16 * i / (n - 1), 1.40)
        e = .012 * (i % 2)
        bar(p, q, o, .0, .74, w, .045, SNOW, e)
        bar(p, q, o, .70, .89, w * .86, .040, TIP, e)
        bar(p, q, o, .86, 1.0, w * .52, .034, TIP, e)
        bar(p, q, o, .30, .80, .030, .060, DOWN, e)
    for row, n, k, thick in ((1, 10, 1.42, .042), (2, 9, 1.55, .042), (3, 8, 1.55, .05)):
        for i in range(n):
            p, q, o, w = quill(row, 16 * (i + .25) / (n - .5), k)
            tone = DOWN if (i + row) % 2 else SNOW
            bar(p, q, o, .0, .80, w, thick, tone, .010 * (i % 2))
            bar(p, q, o, .76, 1.0, w * .66, thick * .86, tone, .010 * (i % 2))
    # small coverts on the front of the arm: they hide where the long feathers meet
    n = 12
    for i in range(n):
        t = i / (n - 1) * 2.55
        a, z = ((root, elbow), (elbow, wrist), (wrist, tip))[min(int(t), 2)]
        p = a + (z - a) * (t - min(int(t), 2))
        q0, q1, o, _ = quill(0, 16 * (1 - i / (n - 1)))
        d = X.unit(q1 - q0)
        bar(p + o * -.02, p + d * (1.10 - .03 * i), o * -1, 0, .72, .20 - .005 * i, .035, SNOW if i % 2 else DOWN, .12 + .012 * (i % 2))
        bar(p + o * -.02, p + d * (1.10 - .03 * i), o * -1, .68, 1.0, .13 - .004 * i, .030, SNOW if i % 2 else DOWN, .12 + .012 * (i % 2))
    # the arm: a beam for each bone, a block over each joint
    for a, z, r in ((root - (.18, .02, .10), elbow, .24), (elbow, wrist, .19), (wrist, wrist * .55 + tip * .45, .13)):
        d = X.unit(z - a)
        s = X.unit(np.cross(d, (0, 1.0, 0)))
        clay.add("WingL", (a + z) / 2, (r, np.linalg.norm(z - a) / 2, r * .85), tone=DOWN, twin=True, R=np.stack([s, d, np.cross(s, d)], 1))
    for p, r in ((root, .33), (elbow, .25), (wrist, .21)):
        clay.add("WingL", p, (r, r * .9, r), (20, 45, 10), SNOW, twin=True)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    legs(b, clay)
    wings(b, clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    parts, f = b.pet.parts, b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    seat = lambda s: F.Skin([(np.asarray(q) @ f.R.T + f.o).view(X.Kept) for q in s.q], list(s.c))               # noqa: E731
    K.spark(b, f.at(EYES), f.R @ SIGHT, pupil=.118)
    # ---- the halo: a ring of gold round a ring of light, eight rays
    for n in ("Halo", "HaloGlow"):
        empty(parts[n])
    o = A(b.emit["Halo"], float)
    turnd = lambda sec, m=18: [[o + (math.sin(g) * r, -math.cos(g) * r, h) for r, h in sec] for g in np.arange(m) * 2 * math.pi / m]      # noqa: E731
    put("Halo", X.rings(turnd(((1.0, -.07), (1.09, -.12), (1.18, -.06), (1.18, .06), (1.09, .12), (1.0, .07))), [GOLD], loop=True))
    put("HaloGlow", X.rings(turnd(((.86, -.045), (1.02, -.05), (1.02, .05), (.86, .045))), [LIGHT], loop=True))
    for i in range(8):
        d = A((math.sin(i * math.pi / 4), -math.cos(i * math.pi / 4), 0))
        t = A((d[1], -d[0], 0))
        put("Halo", X.rings([[o + d * r + t * w * e + (0, 0, w * .7 * g) for e, g in ((1, 0), (0, 1), (-1, 0), (0, -1))] for r, w in ((1.12, .12), (1.62 if i % 2 == 0 else 1.44, .012))], [PALE]))
    # ---- the laurel: a wreath of ridged leaves in two rows that lies inside the ears and meets at a stone over the brow
    ring = lambda a, k=1.0: A((math.sin(a) * .74 * k, -.14 - math.cos(a) * .60 * k, 0))                         # noqa: E731
    put("Head", seat(X.rings([[ring(2 * math.pi * i / 14, k) + (0, 0, h) for k, h in ((.90, .70), (1.0, .70), (1.0, .86), (.90, .86))] for i in range(14)], [METAL[1]], loop=True)))
    for s in (1, -1):
        for i in range(7):
            a = math.radians(166 - 23.5 * i)
            o, q = ring(a * s), ring((a - .26) * s)
            way, out = X.unit(q - o), X.unit(A((o[0], o[1] + .14, 0)))
            for up, lift, long, wide in ((.62, .10, .46, .125), (-.22, .02, .42, .115)):
                put("Head", seat(K.leaf(o + out * (.03 + .02 * (up < 0)) + (0, 0, .76 + lift), out + (0, 0, .30), way + out * .16 + (0, 0, up), long, wide, .075, METAL)))
    put("Head", seat(K.stone(ring(0) + (0, -.05, .80), (0, -1, .15), .12, LIGHT, METAL)))
    # ---- the white cloth with its gold border and the star, the strap of the satchel
    cloth, side = K.drape(clay.edges("Body", -.84, 1.34), -.80, 1.35, 2.86, 2.34, .07, WHITE, GOLD)
    strap, _ = K.drape(clay.edges("Body", 1.60, 1.80), 1.58, 1.82, 2.95, 2.95, .05, (112, 66, 52))
    put("Body", cloth, strap)
    for s in (1, -1):
        put("Body", F.Skin([np.asarray(q).view(X.Kept) for q in F.bare([F.gem((s * (side + .07), -.02, 3.02), (s, 0, 0), 4, .44, .14, .07)]).q], [A(GOLD, float)] * 16))
    for own, x in ((lambda mid, col: mid[0] > 1.3 and mid[1] > 1.2 and mid[2] < 3.6, 1.60), (lambda mid, col: mid[0] > 1.2 and abs(mid[1] - .18) < .2 and mid[2] < 2.6, side + .03), (lambda mid, col: mid[0] < -1.2 and abs(mid[1] - .18) < .2 and mid[2] < 2.6, side + .03)):
        q = A(X.points(b, "Body", own))
        X.shift(b, "Body", own, (np.sign(q[0, 0]) * (x - np.abs(q[:, 0]).min()), 0, 0))
    # ---- the shield with the star, on the breast bone
    y = min(clay.hit("Body", (x, 0, z), (0, -1, 0))[1] for x in (-.3, 0, .3) for z in (2.0, 2.5, 3.0))
    put("Body", X.plate((0, y - .09, 3.16), (0, -1, .02), (0, 0, -1), .60, 1.26, METAL, .11, .24, False))
    own = lambda mid, col: mid[1] < -2.0                                                                        # noqa: E731
    X.shift(b, "BodyGlow", own, (0, y - .16 - max(q[1] for q in X.points(b, "BodyGlow", own)), -.10))
    # ---- a cuff on each wrist with a small wing, a stone on the front ones; plates on the shoulder, held by a strap
    for tag, x, y, z, w, d in (("FL", 1.14, -1.42, 1.02, .40, .40), ("FR", -1.14, -1.18, 1.02, .40, .40), ("HL", 1.13, 1.82, .74, .38, .35), ("HR", -1.13, 1.63, .74, .38, .35)):
        s = 1 if tag[1] == "L" else -1
        ro = lambda h, g: X.square(A((x, y, z + h)), *np.eye(3)[:2], w + g, d + g, .12)                         # noqa: E731, B023
        put("Shin" + tag, X.rings([ro(-.19, -.05), ro(-.19, .05), ro(-.11, .10), ro(.11, .10), ro(.19, .05), ro(.19, -.05)], [METAL[0], GOLD, GOLD, PALE, GOLD, GOLD], loop=True))
        for i, (long, h) in enumerate(((.60, .17), (.48, .04), (.36, -.09))):
            put("Shin" + tag, K.blade((x + (w + .12) * s, y - .05, z + h), (.16 * s, 1, .62 - .24 * i), (s, 0, .1), long, .11, (WHITE, WHITE)))
        if tag[0] == "F":
            put("Shin" + tag, K.stone((x, y - d - .10, z), (0, -1, 0), .14, LIGHT, METAL))
            yy = -1.30 if s > 0 else -1.22
            p = max((clay.hit("Leg" + tag, (0, yy + e, h), (s, 0, 0)) for e in (-.25, 0, .25) for h in (2.2, 2.6, 3.0)), key=lambda q: q[0] * s)
            X.LEAN[0] = 3
            put("Leg" + tag, X.lames((p[0] + .03 * s, yy, 3.08), (s, 0, .05), (0, 0, -1), .43, .66, 2, METAL, .08, .06))
            X.LEAN[0] = 0
            put("Leg" + tag, X.beam((p[0] + .02 * s, yy, 3.02), (p[0] - .13 * s, yy + .05, 3.56), (s, 0, .28), (0, 1, 0), .06, .34, (126, 76, 56)))
    # ---- plates of gold along the front edge of the wings, one over the next, each with a ridge
    rows, elbow, wrist, tip = b.wing
    root = A((1.0, -.35, 3.95))
    for a, z, n, wide, seat_ in ((root * .85 + elbow * .15, elbow, 3, .30, .24), (elbow, wrist, 3, .26, .20), (wrist, wrist * .55 + tip * .45, 2, .21, .15)):
        d = X.unit(z - a)
        out = A((-.15, -1, .40))
        out = X.unit(out - d * (out @ d))
        for i in reversed(range(n)):
            q = K.leaf(a + (z - a) * (i + .02) / n + out * seat_, out - d * .10, d, np.linalg.norm(z - a) / n * 1.34, wide * (1 - .05 * i), .13, METAL, ((0, .72), (.30, 1.0), (.68, .86), (1, .12)))
            put("WingL", q)
            put("WingR", X.mirror(q))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
