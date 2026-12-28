"""FrostMammoth, version B "all blocks": a mountain in a coat that hangs to its knees. High dome, high shoulders, a back that falls to the tail; the trunk is raised in six swellings, pale
below, the tusks of ice sweep down and up again. The coat lies in five calm rows of broad locks, dusky at the root and white at the tip. Wings of ice: arm, fingers and
closed panes, crystals on the joints. Finely cut are only its things: brow plates, rings on the tusks and in the ears, saddle and cloth, anklets, the flakes of snow.
    python tools/art/turn.py tools/art/beasts_form/B/FrostMammoth.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _heavy as H  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "FrostMammoth", "round", 1.0, 1.0, 4.2, .09
FACE = 6.4
CLOSE = [("ShinFL", 4.6, 12, 40), ("Body", 7.4, 8, 120), ("Body", 7.0, 24, 160), ("WingL", 7.6, 6, 0), ("Trunk2", 5.6, 10, 60)]
POSE = {"LegFL": (22, 0, 0), "ShinFL": (-18, 0, 0), "LegFR": (-22, 0, 0), "LegHL": (-22, 0, 0), "ShinHL": (16, 0, 0), "LegHR": (22, 0, 0), "Head": (8, 0, 16), "Trunk": (10, 0, 8), "Trunk2": (14, 0, 0), "Trunk3": (14, 0, 0),
        "Jaw": (14, 0, 0), "WingL": (0, -24, 0), "WingR": (0, 24, 0), "Tail": (0, 0, 20), "EarL": (0, 0, -16), "EarR": (0, 0, 16)}
SHADE = .75
SKIN = K.fur((138, 176, 242), (82, 116, 200), (46, 64, 146), (28, 36, 96))
TOP, HIDE, LOW, NIGHT = SKIN(.40), SKIN(), SKIN(-.42), SKIN(-.85)
WOOL = K.fur((255, 247, 228), (242, 224, 204), (172, 162, 200), (100, 104, 170))
SNOW, CREAM, MIDDAY, DUSK = WOOL(.35), WOOL(.02), WOOL(-.20), WOOL(-.44)
PALE = ((188, 200, 242), (158, 172, 226), (112, 124, 188))
LILAC = ((134, 126, 206), (112, 104, 186), (82, 76, 150))
WOOLLY = ((DUSK, MIDDAY, CREAM), (MIDDAY, CREAM, SNOW))        # a lock from its root to its tip
NAIL = ((255, 242, 216), (240, 222, 190), (190, 166, 142))
PIT = ((20, 22, 62), (16, 17, 50), (12, 12, 38))
ICE = [H.three(c) for c in ((22, 52, 146), (26, 80, 186), (42, 114, 224), (66, 154, 244), (108, 198, 255), (178, 230, 255), (232, 248, 255))]
LIGHT, NAVY, GOLD = (130, 240, 255), (62, 54, 160), (255, 200, 62)
ROYAL, METAL = ((34, 30, 98), (70, 62, 172), (255, 220, 110)), ((196, 122, 32), GOLD, (255, 232, 138))
P, HEAD_K = A((0, -2.30, 4.95)), 1.62
SIGHT, EYES = X.unit((.60, -.79, .06)), A((.52, -.61, .10))
LEGS = {"FL": ((1.02, -1.30, 3.05), (1.12, -1.50, 1.75), (1.14, -1.72), .64), "FR": ((-1.02, -1.30, 3.05), (-1.12, -1.10, 1.75), (-1.14, -1.05), .64),
        "HL": ((.88, 1.75, 2.85), (.98, 1.55, 1.65), (1.0, 1.85), .60), "HR": ((-.88, 1.75, 2.85), (-.98, 1.38, 1.65), (-1.0, 1.42), .60)}
# where the rows of the coat begin, the lowest first, from the breast to the tail
COAT = [[(0, -2.20, 3.05), (.95, -1.95, 2.85), (1.60, -.95, 2.70), (1.68, .4, 2.55), (1.46, 1.6, 2.45), (.84, 2.55, 2.55), (0, 2.80, 2.65)],
        [(0, -2.12, 3.80), (.92, -1.92, 3.70), (1.55, -1.0, 3.55), (1.63, .1, 3.40), (1.46, 1.3, 3.20), (.96, 2.30, 3.10), (0, 2.68, 3.20)],
        [(.55, -1.86, 4.60), (1.05, -1.62, 4.55), (1.46, -.8, 4.45), (1.48, .3, 4.15), (1.30, 1.4, 3.88), (.80, 2.18, 3.68), (0, 2.48, 3.66)],
        [(.55, -1.62, 5.32), (.88, -.75, 5.28), (.88, .3, 4.92), (.75, 1.35, 4.52), (.42, 2.30, 4.02)],
        [(.05, -1.66, 5.68), (.06, -.75, 5.66), (.06, .3, 5.24), (.05, 1.35, 4.80), (.05, 2.35, 4.22)]]
ROOT, ELBOW, WRIST = A((1.05, -.35, 5.0)), A((2.35, .45, 6.35)), A((2.75, -.25, 7.95))       # as tools/creature_bones.py knows them
TIPS = [[WRIST, (3.85, .05, 8.75), (5.25, .95, 8.85)], [WRIST, (4.20, .70, 7.80), (5.75, 1.95, 7.15)], [WRIST, (3.85, 1.25, 6.75), (5.0, 2.75, 5.55)]]
INNER, SIDE = [ELBOW, (2.35, 1.55, 5.55), (2.75, 2.75, 4.75)], [ROOT, (1.35, .55, 4.85), (1.55, 1.75, 4.45)]
CLOTH = (.05, 1.62)                                         # where the saddle cloth lies


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith("Lid") and n != "Flakes":
            empty(p)
    b.head = Frame(clay, "Head", P, (-6, 0, 0), k=HEAD_K)
    b.line = F.curve([b.head.at(q) for q in ((0, -.72, -.02), (0, -1.30, -.62), (0, -1.95, -.62), (0, -2.32, .02), (0, -2.20, .78), (0, -1.98, 1.22))], 9)
    b.tusk = [b.head.at(q) for q in F.curve([(.46, -.66, -.30), (.74, -.95, -.98), (1.10, -1.62, -1.42), (1.24, -2.42, -1.18), (1.00, -2.92, -.52), (.66, -2.98, .05)], 10)]
    K.eye_place(b, b.head.at(EYES), b.head.R @ SIGHT, .42, .24, LOW[1])


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f = b.head
    H.elephant(clay, f, EYES, SIGHT, (TOP, HIDE, LILAC), PIT)
    # ---- hair: a cap that is parted along the crown and falls behind the eyes and over the nape, a beard under the jaw
    cap = [[f.at(q) for q in ((.40, -.22, .92), (.60, .04, .82), (.55, .38, .62), (.24, .60, .46), (0, .64, .42))], [f.at(q) for q in ((.05, -.20, 1.11), (.06, .02, 1.12), (.06, .28, .98), (.03, .48, .76), (0, .54, .70))]]
    H.pelt(clay, "Head", cap, (5, 4), WOOLLY, drop=lambda p: 1.15 if p[0] > .5 else 1.45, over=.40, lift=.14, back=.20)
    for i in range(3):
        H.fringe(clay, "Jaw", f.at((.29 - .06 * i, -.20 - .28 * i, -.62 - .02 * i)), (1, -.12 * i, -.2), 1.10 - .10 * abs(i - 1), .27, WOOLLY[i % 2], flow=(-.08, .14, -1))
    H.fringe(clay, "Jaw", f.at((0, -1.0, -.62)), (0, -1, 0), .90, .24, WOOLLY[0], flow=(0, .20, -1), twin=False)
    # ---- the trunk: six swellings in three closed pieces, pale below; its two fingers and the holes between them
    H.bellows(clay, (("Trunk", 0, 3, 2), ("Trunk2", 3, 6, 2), ("Trunk3", 6, 9, 2)), b.line, np.linspace(.60, .28, 10), (TOP, HIDE), PALE)
    e, d = A(b.line[-1]), X.unit(A(b.line[-1]) - A(b.line[-2]))
    u = np.cross((1.0, 0, 0), d) * -1
    for s, long in ((1, .32), (-1, .24)):
        clay.tube("Trunk3", [e - d * .16 + u * .14 * s, e + d * .06 + u * .20 * s, e + d * long + u * .19 * s], [(.25, .13), (.26, .13), (.13, .06)], u, HIDE)
    clay.bar("Trunk3", e + (.11, 0, 0), e + (.11, 0, 0) + d * .10, u, .075, .09, PIT, twin=True)
    # ---- tusks of ice in one sweep each, from deep blue to white, a collar of horn at the root
    c = b.tusk
    clay.tube("Tusks", c, [(.335 * w, .335 * w) for w in (1, 1, .98, .95, .90, .83, .73, .60, .45, .28, .05)], (1, 0, 0), [ICE[i] for i in (1, 1, 2, 2, 3, 3, 4, 5, 6, 6)], twin=True)
    clay.tube("Tusks", [c[0] * .70 + c[1] * .30, c[0] * .62 + c[1] * .38, c[0] * .40 + c[1] * .60, c[0] * .32 + c[1] * .68], [(.34, .34), (.40, .40), (.40, .40), (.34, .34)], (1, 0, 0), NAIL, twin=True)


def body(b, clay):
    # one closed piece from the neck over the hump to the rump, nearly in the colour of the hair that hides it
    tones = (CREAM, CREAM, DUSK, DUSK, DUSK, DUSK)
    for y, z, rx, rz, long, tilt in ((-2.02, 4.52, .92, .92, .26, -14), (-1.55, 4.42, 1.28, 1.22, .32, -8), (-.80, 4.28, 1.46, 1.38, .40, 0), (.05, 4.05, 1.46, 1.28, .42, 8), (.90, 3.76, 1.36, 1.10, .42, 12),
                                     (1.65, 3.48, 1.16, .92, .36, 14), (2.20, 3.28, .86, .72, .26, 14)):
        clay.ring("Body", (0, y, z), rx, rz, long, tones, -tilt)
    clay.tube("Body", [(0, -1.95, 3.10), (0, -1.50, 2.92), (0, .20, 2.80), (0, 1.80, 2.72), (0, 2.35, 2.92)], [(.80, .60), (1.32, .74), (1.40, .74), (1.22, .70), (.70, .50)], (0, 0, 1), DUSK)      # the wool between the legs
    under = lambda p: CLOTH[0] + .20 < p[1] < CLOTH[1] - .20 and p[2] > 3.8                                     # noqa: E731
    hang = lambda p: 1.55 if p[1] < -1.9 else .92 if -1.75 < p[1] < -.75 or 1.2 < p[1] < 2.2 else 1.24          # noqa: E731   shorter over the knees
    H.pelt(clay, "Body", COAT, (10, 9, 7, 6, 5), WOOLLY, hang, bare=under, lift=.12)
    clay.strands("Body", (0, 1.50, 3.54), 1.20, .98, range(-68, 69, 27), 1.30, .38, WOOLLY, back=(0, 1, -.55), curl=((.16, .0, .52), (.02, .06, .48)), slim=(1, .70))       # over the rump
    for i, y in enumerate((-1.72, -1.10, -.48)):            # a crest along the hump
        z = np.interp(y, (-1.66, -.75, .3), (5.62, 5.68, 5.30))
        clay.lock("Body", [(0, y, z - .06), (0, y + .52, z + .10 - .05 * i), (0, y + 1.05, z - .10 - .08 * i)], (0, 0, 1), .26, .08, WOOLLY[1][1:], slim=(1, .66))
    # ---- the tail: a short root and a long brush
    H.line(clay, [("Tail", 0, 3)], [(0, 2.35, 3.62), (0, 2.90, 3.52), (0, 3.20, 3.14), (0, 3.28, 2.60)], (.26, .24, .20, .15), [DUSK] * 3, up=(0, .3, 1))
    for i, a in enumerate((0, 72, 144, 216, 288)):
        o = A((math.sin(math.radians(a)), math.cos(math.radians(a)), 0))
        H.fringe(clay, "Tail", A((0, 3.24, 3.02 - .16 * (i % 2))) + o * .12, o, 1.36 - .12 * (i % 3), .20, WOOLLY[i % 2], lift=.12, twin=False)


def legs(clay):
    for tag, (h, k, f, r) in LEGS.items():
        s = 1 if tag[1] == "L" else -1
        H.pillar(clay, tag, h, k, f, r, (TOP, HIDE, LOW, NIGHT), NAIL, hairy=DUSK)
        for i, a in enumerate((26, 78, 130) if tag[0] == "F" else (42, 94, 146)):       # two rows that swing with the leg, from the front round the outside to the back
            for z, wide, long, turn, n in ((-.44, 1.06, 1.12, 0, 3), (.42, 1.10, 1.26, 24, 2)):
                q = math.radians(a + turn)
                o = A((math.sin(q) * s, -math.cos(q), 0))
                c = A(h) + (A(k) - A(h)) * max(0, -z) + (0, .04, max(0, z))
                H.fringe(clay, "Leg" + tag, c + o * (r * wide, r * 1.14 * wide, 0), o, long * (1 - .07 * (i % 2)), .42, WOOLLY[i % 2], pieces=n, twin=False)


def wings(clay):
    H.wing(clay, ROOT, ELBOW, WRIST, TIPS, INNER, SIDE, [ICE[i] for i in (0, 1, 2, 3, 4)], (ICE[4], ICE[2], ICE[1]), arm=.34, finger=.17)
    grow = lambda a, z, r, t=(1, 3, 6): H.crystal(clay, "WingL", a, z, r, [ICE[i] for i in t])                  # noqa: E731
    for t in TIPS:                                          # every finger ends in a crystal
        c = F.curve(t, 5)
        d = X.unit(c[5] - c[4])
        grow(c[5] - d * .30, c[5] + d * .52, .15, (3, 5, 6))
    for v, long, r in (((-.05, -.50, 1.05), 1.18, .27), ((.55, -.45, .80), .80, .19), ((-.60, -.30, .72), .78, .19)):
        grow(WRIST - X.unit(v) * .10, WRIST + X.unit(v) * long, r)
    for v, long, r in (((.25, .45, .75), .92, .22), ((-.35, .30, .70), .62, .16)):
        grow(ELBOW, ELBOW + X.unit(v) * long, r)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    legs(clay)
    wings(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    X.LEAN[0] = 3
    K.spark(b, f.at(EYES), f.R @ SIGHT, .045)
    # ---- the chamfron: three plates of navy and gold on the forehead, a stone in the middle one
    for g, mid, wide, long in ((0, (0, -.5, .98), .40, .84), (36, (.35, -.4, .99), .26, .60), (-36, (-.35, -.4, .99), .26, .60)):       # each lies on the highest place under it
        q = math.radians(g)
        out, side, down = (f.R @ A(v, float) for v in ((math.sin(q), -math.cos(q), .22), (math.cos(q), math.sin(q), 0), (0, -.22, -1.0)))
        out, a = X.unit(out), f.at(mid)
        far = max(clay.hit("Head", a + side * u * wide + X.unit(down) * v * long, out) @ out for u in (-.8, 0, .8) for v in (.05, .35, .65, .95))
        a = a + out * (far + .05 - a @ out)
        put("Head", X.plate(a, out, down, wide, long, ROYAL, .10, .22, ridge=False))
        if not g:
            set_, stone = X.jewel(a + X.unit(down) * long * .5 + out * .10, out, .20, LIGHT, "gold", 8, long=1.25)
            put("Head", set_)
            put("HeadGlow", stone)
    # ---- gold on the tusks and in the ears
    c, gold = b.tusk, [X.tones("gold")[i] for i in (0, 1, 2, 1, 0, 0)]
    for i, w in ((3, .325), (6, .245)):
        q = K.sleeve(c[i] * .75 + c[i + 1] * .25, c[i] * .25 + c[i + 1] * .75, (1, 0, 0), w, w, gold[1:5], ((0, -.04), (.12, .09), (.88, .09), (1, -.04)))
        put("Tusks", q, X.mirror(q))
    for s, tag in ((1, "L"), (-1, "R")):
        q = f.at((.93 * s, .40, -.62))
        put("Ear" + tag, X.link(q - A((0, 0, .10)), (0, 0, 1), (0, -1, 0), .46, .40, .06, "gold"), K.stone(q - A((0, 0, .46)), (0, -1, 0), .13, LIGHT, METAL, 6))
    # ---- the saddle cloth with its border, the belt, a stone on each side, tassels, the seat with the rolled blanket
    y0, y1 = CLOTH
    pts = H.surface(clay, "Body", y0, y1, 3.0, off=.13)
    cloth, side = K.drape(pts, y0, y1, 3.35, 2.70, .08, NAVY, GOLD, rim=.17)
    put("Body", cloth, H.belt(pts, .72, .96, 2.35, .16, (126, 78, 56)))
    top = max(z for x, z in pts if abs(x) < .3)
    put("Body", G.place(G.seat(1.05, trim=G.GOLD), (0, (y0 + y1) / 2 - .05, top + .16)))
    navy = [(0, (30, 26, 92)), (.5, (62, 54, 160)), (1, (120, 116, 224))]
    for s in (1, -1):
        put("Body", K.stone((s * (side + .20), .84, 3.75), (s, 0, 0), .21, (90, 220, 255), METAL))
        for y in (y0 + .10, y1 - .10):
            put("Body", G.place(G.tassel(.44, navy, G.GOLD), (s * (side + .10), y, 3.36)))
    # ---- a broad anklet on every leg, a stone on the front ones
    for tag, (_, k, (x, y), r) in LEGS.items():
        t = (1.04 - .30) / (k[2] - .30)
        o = A((x * (1 - t) + k[0] * t, y * (1 - t) + k[1] * t, 1.04))
        lo, hi = o - r * .87, o + r * .87
        put("Shin" + tag, X.cuff((lo[0], lo[1], .84), (hi[0], hi[1], 1.24), ROYAL[:2] + ((128, 122, 230),), "gold", .08, .065, buckle=False, rivets=False))
        if tag[0] == "F":
            put("Shin" + tag, K.stone((o[0], lo[1] - .12, 1.04), (0, -1, 0), .19, LIGHT, METAL))
    X.LEAN[0] = 0


if __name__ == "__main__":
    K.main(sys.modules[__name__])
