"""FrostMammoth, version B "all blocks": a mountain in a coat that hangs to its knees. High dome, high shoulders, a back that falls to the tail; the trunk is raised in nine turned blocks with pale
ridges on its under side, the tusks of ice sweep down and up again. The coat lies in five calm rows of broad locks, dusky at the root and white at the tip. Wings of ice: beams, fingers and
planks, crystals on the joints. Finely cut are only its things: brow plates, rings on the tusks and in the ears, saddle and cloth, anklets, the flakes of snow.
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
SNOW, CREAM, DUSK, SHADOW = WOOL(.35), WOOL(-.02), WOOL(-.48), WOOL(-.95)
PALE = ((188, 200, 242), (158, 172, 226), (112, 124, 188))
LILAC = ((134, 126, 206), (112, 104, 186), (82, 76, 150))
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
    H.elephant(clay, f, EYES, SIGHT, (TOP, HIDE, LOW, NIGHT, LILAC), PIT, s=1.10, fall=-20, slant=-17)
    # ---- hair: a cap that is parted along the crown and falls behind the eyes and over the nape, a beard under the jaw
    cap = [[f.at(q) for q in ((.36, -.34, .92), (.57, -.06, .86), (.53, .34, .68), (.22, .56, .50), (0, .62, .44))], [f.at(q) for q in ((.04, -.34, 1.14), (.05, -.02, 1.18), (.05, .28, 1.06), (.03, .48, .86), (0, .52, .78))]]
    H.pelt(clay, "Head", cap, (6, 5), ((DUSK, CREAM, SNOW), (DUSK, SNOW, CREAM)), drop=lambda p: .62 if p[1] < -2.55 else 1.25 if p[0] > .5 else 1.45, over=.34, lift=.16, back=.22)
    for i in range(3):
        H.fringe(clay, "Jaw", f.at((.25 - .045 * i, -.18 - .28 * i, -.60 - .03 * i)), (1, -.12 * i, -.2), 1.12 - .12 * abs(i - 1), .24, (DUSK, (CREAM, SNOW)[i % 2], SNOW), flow=(-.08, .14, -1))
    H.fringe(clay, "Jaw", f.at((0, -1.0, -.64)), (0, -1, 0), .92, .21, (DUSK, CREAM, SNOW), flow=(0, .20, -1), twin=False)
    # ---- the trunk: nine blocks in three parts, pale ridges below, a fold at each joint
    r = np.linspace(.60, .27, 10)
    names = [("Trunk", "Trunk2", "Trunk3")[i // 3] for i in range(9)]
    for i, (n, m, d, u, x, q) in enumerate(H.tube(clay, names, b.line, r, (HIDE, TOP), ridge=-1, wide=.90)):
        clay.bar(n, m - d * q * .30 - u * q * .92, m + d * q * .22 - u * q * .92, u, q * .60, q * .15, PALE, bev=.03)
        a = A(b.line[i + 1], float)
        clay.bar(n, a - d * q * .16, a + d * q * .16, u, q * .92, q * .98, LOW)
    e, d = A(b.line[-1]), X.unit(A(b.line[-1]) - A(b.line[-2]))
    u = np.cross((1.0, 0, 0), d) * -1
    clay.bar("Trunk3", e - d * .10, e + d * .12, u, .32, .32, TOP, bev=.05)
    for s, long in ((1, .34), (-1, .26)):                   # its two fingers, the holes between them
        clay.bar("Trunk3", e + u * .24 * s, e + u * .22 * s + d * long, u, .17, .085, HIDE, bev=.03)
    clay.bar("Trunk3", e + (.12, 0, 0), e + (.12, 0, 0) + d * .145, u, .075, .10, PIT, twin=True)
    # ---- tusks of ice in ten blocks, a collar of skin at the root
    c = b.tusk
    clay.horn("Tusks", c, (1, 0, 0), .335, [ICE[i] for i in (1, 1, 2, 2, 3, 3, 4, 5, 6, 6)], slim=(1, 1, .98, .94, .88, .79, .67, .53, .37, .20), twin=True)
    clay.bar("Tusks", c[0], c[1], (1, 0, 0), .39, .39, NAIL, twin=True, cut=(.32, .64), bev=.04)


def body(b, clay):
    add = lambda c, h, rot=(0, 0, 0), tone=SHADOW, **k: clay.add("Body", c, h, rot, tone, **k)                   # noqa: E731
    # what lies under the coat: hump, trunk, rump, and the wool between the legs
    for y, z, wide, high, long, t in ((-.80, 4.42, 1.24, 1.04, 1.0, -6), (.80, 3.80, 1.14, .72, 1.05, -14), (1.84, 3.28, .80, .60, .48, -20)):
        add((0, y, z), (wide, long, high * .62), (t, 0, 0), SHADOW if y < 0 else DUSK, bev=0)
        add((0, y, z), (wide * .62, long, high), (t, 0, 0), DUSK, bev=0)
    add((0, .20, 2.95), (1.36, 2.15, .62), bev=0)
    add((0, -.75, 5.40), (.40, .84, .20), (-10, 0, 0), CREAM, bev=.06)
    for wide, z in ((1.44, 4.35), (.92, 4.86), (.46, 5.08)):        # it fills the cloth up to its hind edge
        add((0, .98, (z + 3.5) / 2), (wide, .42, (z - 3.5) / 2), tone=DUSK, bev=0)
    add((0, -1.72, 4.55), (.88, .46, .82), (-10, 0, 0), DUSK, bev=.10)          # the neck
    under = lambda p: CLOTH[0] + .22 < p[1] < CLOTH[1] - .22 and p[2] > 3.8                                     # noqa: E731
    hang = lambda p: 1.55 if p[1] < -1.9 else .88 if -1.75 < p[1] < -.75 or 1.2 < p[1] < 2.2 else 1.22          # noqa: E731   shorter over the knees
    H.pelt(clay, "Body", COAT, (12, 11, 9, 8, 7), ((DUSK, CREAM, SNOW), (DUSK, SNOW, CREAM), (SHADOW, CREAM, SNOW)), hang, bare=under, lift=.12)
    for i, y in enumerate((-1.70, -1.28, -.86, -.44, -.02)):                     # a crest along the hump
        z = np.interp(y, (-1.66, -.75, .3), (5.70, 5.70, 5.28))
        clay.lock("Body", [(0, y, z - .04), (0, y + .40, z + .10 - .03 * i), (0, y + .82, z - .06 - .06 * i)], (0, 0, 1), .20, .06, (CREAM, SNOW), slim=(1, .60))
    # ---- the tail: a short root and a long brush
    line = [(0, 2.45, 3.66), (0, 2.92, 3.50), (0, 3.20, 3.10), (0, 3.28, 2.62)]
    H.tube(clay, "Tail", line, (.26, .22, .18, .15), (DUSK, CREAM), bev=.04)
    for i, a in enumerate((0, 60, 120, 180, 240, 300)):
        o = A((math.sin(math.radians(a)), math.cos(math.radians(a)), 0))
        H.fringe(clay, "Tail", A((0, 3.24, 2.95 - .16 * (i % 2))) + o * .12, o, 1.30 - .12 * (i % 3), .17, (DUSK, CREAM, SNOW), lift=.12, twin=False)


def legs(clay):
    for tag, (h, k, f, r) in LEGS.items():
        s = 1 if tag[1] == "L" else -1
        H.pillar(clay, tag, h, k, f, r, (TOP, HIDE, LOW, NIGHT), NAIL, hairy=DUSK)
        for i, a in enumerate((18, 58, 98, 138) if tag[0] == "F" else (34, 74, 114, 154)):       # two rows that swing with the leg, from the front round the outside to the back
            for z, wide, long, turn, n in ((-.50, 1.04, 1.18, 0, 3), (.42, 1.10, 1.28, 18, 2)):
                q = math.radians(a + turn)
                o = A((math.sin(q) * s, -math.cos(q), 0))
                c = A(h) + (A(k) - A(h)) * max(0, -z) + (0, .04, max(0, z))
                H.fringe(clay, "Leg" + tag, c + o * (r * wide, r * 1.12 * wide, 0), o, long * (1 - .09 * (i % 2)), .31, ((DUSK, CREAM, SNOW), (DUSK, SNOW, CREAM))[i % 2], pieces=n, twin=False)


def wings(clay):
    H.wing(clay, ROOT, ELBOW, WRIST, TIPS, INNER, SIDE, ICE[:5] + [ICE[4]], (ICE[4], ICE[2], ICE[1]), arm=.34, finger=.16)
    grow = lambda a, z, r, t=(1, 3, 6): H.crystal(clay, "WingL", a, z, r, [ICE[i] for i in t])                  # noqa: E731
    for t in TIPS:                                          # every finger ends in a crystal
        c = F.curve(t, 5)
        d = X.unit(c[5] - c[4])
        grow(c[5] - d * .25, c[5] + d * .52, .13, (3, 5, 6))
    for v, long, r in (((-.05, -.50, 1.05), 1.18, .25), ((.55, -.45, .80), .80, .17), ((-.60, -.30, .72), .78, .17)):
        grow(WRIST - X.unit(v) * .10, WRIST + X.unit(v) * long, r)
    for v, long, r in (((.25, .45, .75), .92, .20), ((-.35, .30, .70), .62, .14)):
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
    for g, mid, wide, long in ((0, (0, -.5, .98), .40, .92), (34, (.40, -.5, .90), .27, .74), (-34, (-.40, -.5, .90), .27, .74)):       # each lies on the highest place under it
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
    pts = H.surface(clay, "Body", y0, y1, 3.0)
    cloth, side = K.drape(pts, y0, y1, 3.35, 2.70, .08, NAVY, GOLD, rim=.17)
    line = sorted(pts, key=lambda q: (q[0], q[1] if q[0] < 0 else -q[1]))      # the belt runs over the cloth
    line = [(line[0][0], 2.35), *line, (line[-1][0], 2.35)]
    at = lambda q, t: A([(q[0] * (1 + (.10 + t) / side), y, q[1] + (.10 + t if q[1] > 2.4 else 0)) for y in ((.72, .96) if t else (.96, .72))])       # noqa: E731
    put("Body", cloth, X.rings([[*at(q, 0), *at(q, .06)] for q in line], [(126, 78, 56)]))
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
