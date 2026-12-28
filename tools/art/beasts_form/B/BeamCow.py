"""BeamCow, version B: the bull of the saucers, half beast and half machine. In front a white hide with night-blue patches, a hump like a hill, a short broad head behind a mask of steel with a
lens on its left side, horns wider than it is long: bone on the right, burning steel on the left. Behind the seam of gold it is a machine, and that is finely cut like its other things: shells,
hind legs, the ring of beams with its bell, saucers, plates, lamps, the cable of its tail.
    python tools/art/turn.py tools/art/beasts_form/B/BeamCow.py out=<scratch folder> [grey]            the grey one shows only the beast"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _hoofs as H  # noqa: E402
from _blocks import A, F, X, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "BeamCow", "wide", 1.0, 1.0, 3.4, .14
FACE, FACE_AT = 6.6, (0, 0, -.6)
CLOSE = [("ShinFL", 4.4, 10, 45), ("Head", 6.6, 10, -38), ("Body", 7.4, 14, 150), ("Head", 7.6, 26, 30)]
POSE = {"LegFL": (22, 0, 0), "ShinFL": (-18, 0, 0), "LegFR": (14, 0, 0), "LegHL": (-18, 0, 0), "ShinHL": (16, 0, 0), "LegHR": (16, 0, 0), "Head": (8, 0, 10), "Jaw": (-8, 0, 0), "Tail": (0, 0, 20)}
SHADE = .75
HIDE, DUSK = K.fur((252, 253, 255), (228, 232, 248), (166, 172, 218), (110, 112, 176)), K.fur((132, 124, 212), (88, 82, 164), (54, 50, 112), (30, 28, 66))
WHITE, COAT, NAVY = HIDE(.45), HIDE(.08), ((78, 76, 146), (54, 52, 108), (32, 30, 70))
PLUM, LILAC, DEEP = DUSK(.45), DUSK(.05), ((40, 38, 80), (30, 28, 62), (20, 18, 42))
GREY = ((168, 160, 214), (134, 126, 184), (92, 86, 140))
PIT, MOUTH, TONGUE = ((18, 30, 40), (14, 22, 32), (8, 14, 22)), ((176, 58, 108), (146, 42, 90), (102, 28, 66)), ((250, 130, 160), (226, 96, 134), (170, 62, 100))
TOOTH = ((255, 253, 246), (250, 247, 238), (214, 208, 210))
HOOF = ((92, 90, 148), (62, 60, 110), (36, 34, 70))
BONE, STEEL = [(0, (92, 80, 116)), (.40, (164, 146, 162)), (.75, (240, 228, 218)), (1, (255, 252, 244))], [(0, (74, 78, 122)), (.5, (158, 168, 208)), (1, (246, 250, 255))]
LIGHT, FIELD, METAL = (90, 255, 150), ((26, 24, 60), (66, 62, 140), (255, 208, 100)), ((168, 98, 26), (246, 184, 60), (255, 230, 136))
P, HEAD_K, HINGE = A((0, -2.97, 3.96)), 1.56, A((0, -.32, -.2))
LOOK, EYES, LENS = X.unit((.50, -.86, .06)), A((.50, -.60, .25)), A((.56, -.80, .25))
SPINE = [(0, -2.35, 3.55), (0, -1.75, 3.58), (0, -1.05, 3.62), (0, -.3, 3.42), (0, .45, 3.26), (0, .95, 3.18)]
WIDE = [(.92, .94, 1.02), (1.28, 1.24, 1.30), (1.40, 1.30, 1.30), (1.22, 1.06, 1.12), (1.04, .90, .96), (.90, .76, .82)]
LEGS = {"FL": ((1.02, -1.52, 3.10), (1.26, -1.22, 2.02), (1.22, -1.56, 1.10), (1.24, -1.72)), "FR": ((-1.02, -1.52, 3.10), (-1.26, -2.02, 2.16), (-1.20, -2.72, 1.52), (-1.22, -2.70, .46))}
HORN = [(.42, .02, .44), (1.10, .02, .66), (1.78, -.26, .84), (2.12, -.78, 1.36), (1.96, -1.16, 2.20)]
real = X.eyes


def eyes(b, size, pupil, fierce):
    """a real eye on its right side; on its left the lens of the mask gets a shutter and a pupil that slide to look (from the MIX look)"""
    parts, f = b.pet.parts, b.head
    parts["LidL"].kind = "rest"
    got = real(b, size, pupil, fierce)
    parts["LidL"].kind = "lid"
    n = X.unit((.46, -.88, .05))
    c = f.at(LENS) + n * .33
    r = X.unit(np.cross((0, 0, 1.0), n))
    u = np.cross(n, r)
    b.part("EyeL", "Head", "face", None, tuple(c))
    b.part("EyeLGlow", "EyeL", "glow", None, tuple(c), LIGHT)
    put = lambda q, *s: b.put(q, *s, studs=False)                                                              # noqa: E731
    ro = lambda k, z, m=12: X.ring_of(m, c + n * z, r, u, k)                                                    # noqa: E731
    put("EyeL", X.rings([ro(.15, -.10), ro(.27, -.10), ro(.27, .02), ro(.23, .07), ro(.17, .05)], [(24, 22, 44), (74, 70, 112), (156, 152, 200), (40, 38, 66), (24, 22, 44)], loop=True), X.rings([ro(.18, -.08), ro(.18, -.01)], [(10, 16, 26)]))
    for i in range(6):
        t = np.pi / 3 * i
        v = lambda q, w: c + (r * np.cos(t + w) + u * np.sin(t + w)) * q                                        # noqa: E731, B023
        put("EyeL", X.rings([[v(.18, -.5) + n * z, v(.18, .42) + n * z, v(.11, .50) + n * z] for z in (.0, .035)], [((46, 42, 76), (66, 62, 100))[i % 2]]))
    put("EyeLGlow", X.rings([ro(.12, -.03, 8), ro(.12, .01, 8), ro(.09, .03, 8)], [LIGHT]))
    put("EyeL", X.rings([ro(.05, .0, 6), ro(.045, .045, 6)], [(8, 26, 30)]), X.rings([X.ring_of(6, c + r * .06 + u * .07 + n * z, r, u, .028) for z in (.01, .06)], [X.WHITE]))
    return got


def prepare(b, clay):
    X.eyes = eyes
    for n, p in b.pet.parts.items():
        if n.startswith(("Ring", "Crown", "Star", "Tail", "LegH", "ShinH", "Glow", "Lid", "Body")):
            if n == "Body":
                empty(p, True)
            if n.startswith("Body"):                        # the machine stays, the saddle and the old mane go
                X.drop(b, n, lambda mid, col: mid[1] < .45 or mid[1] < .95 and mid[2] > 4.1)
            continue
        if n in ("ShinFL", "ShinFR"):                       # its gold ring stays
            empty(p, True)
            X.drop(b, n, lambda mid, col: not (col[0] > col[2] * 1.3 and .55 < mid[2] - (.46 if mid[0] < 0 else 0) < .95 and abs(mid[1] - (-2.6 if mid[0] < 0 else -1.62)) < .3))      # noqa: E501
            continue
        empty(p)
    H.heads(b, clay, P, HEAD_K, 15, HINGE, 17)
    K.eye_place(b, b.head.at(EYES), LOOK, .38, .21, DEEP[1])


# ------------------------------------------------------------------------------------------------ the beast

def head(b, clay):
    f, j = b.head, b.jaw
    H.face(f, j, "ox", LILAC, PLUM, None, wide=1.04, long=.80, snout=GREY, lip=GREY)
    clay.tube("Head", [f.at(p) for p in ((0, -.05, .06), (0, .40, -.02), (0, .76, -.14))], [(.60 * HEAD_K, .52 * HEAD_K), (.66 * HEAD_K, .58 * HEAD_K), (.56 * HEAD_K, .52 * HEAD_K)], f.R @ A((0, 0, 1.0)), LILAC, cut=.5)
    clay.tube("Head", [f.at(p) for p in ((0, -.20, .655), (0, -.52, .52), (0, -.82, .345), (0, -1.02, .25))], [(.10, .03), (.24, .07), (.18, .06), (.24, .04)], f.R @ A((0, 0, 1.0)), WHITE)       # the blaze
    clay.tube("Head", [f.at(p) for p in ((.19, -1.02, .20), (.26, -1.18, .12), (.25, -1.27, .0))], [(.08, .03), (.13, .08), (.09, .05)], f.R @ A((.3, -.6, .5)), GREY, twin=True)
    f.add((.25, -1.29, .045), (.058, .03, .055), (0, 28, 14), PIT, twin=True, part="HeadGlow", bev=0)       # light in its nostrils
    k, m = len(clay.all), len(clay.forms)
    e = K.eye_frame(clay, "Head", f.at(EYES), LOOK, LILAC)
    K.eye_blocks(e, LILAC, PLUM, DEEP, PIT, fall=-17, slant=-16, s=1.10)
    clay.all[k:], clay.forms[m:] = clay.all[k + 1::2], clay.forms[m + 1::2]                                    # only on its right: on the left sits the lens
    K.brow(f, PLUM, ((.12, -.80, .42), (.30, -.68, .52), (.60, -.48, .65), (.86, -.10, .68)), .165, .120)
    f.form([(-.10, -.38, -.31, .44, .44, .02), (-.80, -.38, -.31, .38, .38, .02), (-1.14, -.38, -.31, .30, .30, .02)], MOUTH)
    j.form([(-.16, -.36, -.30, .40, .40, .02), (-.70, -.38, -.32, .34, .34, .02), (-1.08, -.38, -.32, .28, .28, .02)], MOUTH)
    j.form([(-.16, -.34, -.22, .22, .19, .03), (-.62, -.35, -.21, .24, .20, .04), (-.96, -.34, -.24, .15, .12, .03)], TONGUE)
    peg = lambda q, a, z, w, part: clay.lock(part, [q.at(p) for p in (a, A(a) * .5 + A(z) * .5, z)], (0, -1, 0), w, w, (TOOTH,), slim=(1, .80), twin=True)      # noqa: E731
    for x, y, long in ((.12, -1.18, .16), (.36, -1.08, .20), (.48, -.80, .18)):
        peg(f, (x, y, -.34), (x, y, -.38 - long), .088, "HeadFace")
    for x, y, long in ((.13, -1.10, .14), (.40, -.66, .15)):
        peg(j, (x, y, -.37), (x, y, -.32 + long), .080, "JawFace")
    H.branch(clay, "JawFace", [j.at(q) for q in ((.34, -.90, -.44), (.60, -1.14, -.20), (.66, -1.12, .24))], .13 * HEAD_K, lambda t: H.fade(BONE, .3 + .7 * t), (1, .80, .30), m=4)
    # horns with rings of growth: bone on its right, steel on its left with light in the grooves
    m = A((-1, 1, 1))
    H.ringhorn(clay, "Head", [f.at(A(q) * m) for q in HORN], .30 * HEAD_K, 8, BONE, twin=False)
    left = [f.at(q) for q in HORN]
    H.ringhorn(clay, "Head", left, .30 * HEAD_K, 8, STEEL, twin=False)
    way = F.curve(left, 8)
    for i in range(1, 6):
        p, d, w = way[i], X.unit(way[i] - way[i - 1]), .30 * HEAD_K * (1 - .78 * ((i + .1) / 8) ** 1.25)
        clay.tube("HeadGlow", [p - d * .055, p + d * .0], [(w * .86, w * .86)] * 2, (0, 1, 0), WHITE)
    H.leaf_ear(f, (.60, .10, .18), (1.36, .04, -.12), (.05, -1, .25), .150, (H.fade(STEEL, .5),) * 4, DEEP, twin=False)
    H.leaf_ear(f, A((.60, .10, .18)) * m, A((1.36, .04, -.12)) * m, (-.05, -1, .25), .150, (NAVY,) * 4, DEEP, part="EarR", twin=False)


def body(b, clay):
    def patch(y):
        """white with patches of night, block by block from the back to the belly"""
        return {-2.0: (WHITE, COAT, COAT, COAT, COAT, COAT), -1.45: (NAVY, NAVY, NAVY, COAT, COAT, COAT), -.85: (WHITE, NAVY, NAVY, COAT, COAT, COAT), -.25: (WHITE, COAT, COAT, NAVY, NAVY, COAT)}.get(y, (WHITE, COAT, COAT, COAT, COAT, COAT))
    b.at = H.trunk(clay, SPINE, WIDE, (-2.0, -1.45, -.85, -.25, .30, .70), patch)
    H.muscles(clay, (1.10, -1.45, 3.65), (.70, -.35, 3.30), (COAT, COAT), .98)
    clay.tube("Body", [(0, -2.20, 4.05), (0, -2.62, 3.40), (0, -2.36, 2.70), (0, -1.60, 2.32)], [(.44, .12), (.76, .30), (.66, .30), (.28, .10)], (0, -1, 0), WHITE)
    clay.strands("Body", (0, -1.95, 3.72), 1.10, 1.10, range(-100, 101, 25), 1.0, .27, [[NAVY, H.tint((78, 74, 150)), H.tint((112, 106, 200))]], back=(0, 1, -.05), thick=.09)      # a collar of long hair behind the ring


def legs(b, clay):
    for tag, places in LEGS.items():
        H.leg(clay, tag, *places, ((.64, .88), .46, .35), (WHITE, COAT), (NAVY, NAVY), HOOF, (.86, 1.14, .52))


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    legs(b, clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G, _mech as M, _s9_cyber as C
    f, j = b.head, b.jaw
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    white, blue, gold = M.metal((250, 252, 255), (150, 156, 200)), M.metal((74, 72, 150), (26, 24, 66)), M.metal((255, 226, 122), (186, 112, 34))

    lamp = lambda part, glow, p, out, r: H.lamp(b, part, glow, p, out, r, LIGHT)                                # noqa: E731
    K.spark(b, f.at(EYES), LOOK, .040)
    X.drop(b, "EyeL", lambda mid, col: np.linalg.norm(A(mid) - f.at(EYES)) < .20 and min(col) > 245)         # no points of light where the lens sits
    # ---- the mask: a plate over the brow with a field of blue, one round the cheek, a lens in a gold ring
    top = F.hull([(.08, -1.02, .46), (.12, -.62, .66), (.34, -.14, .80), (.88, .0, .82), (1.0, -.10, .70), (.78, -.62, .62), (.36, -1.00, .46), (.40, -.3, .5)])
    b.solid("Head", H.seat(f, top, F.hull([(.56, -.90, .06), (.62, -.92, -.18), (.90, -.34, .18), (.94, .10, .06), (.84, .04, -.32), (.66, -.50, -.40), (.5, -.5, .1)]), lift=.05), white)
    v = H.seat(f, top, lift=.05)[0]
    b.solid("Head", [((v[0] - v[0].mean(0)) * .70 + v[0].mean(0) + A((.10, -.12, .20)), v[1])], blue)
    e, out = f.at(LENS), X.unit((.46, -.88, .05))
    b.solid("Head", [M.drum(e - out * .12, out, .37, .30, 10), M.hoop(e + out * .15, out, .30, .07, .09, 10, bevel=1)], gold)
    b.solid("HeadGlow", [F.loft([e + out * .14, e + out * .22], [.25, .21], 10, (0, 0, 1))], LIGHT)
    b.solid("Head", [M.bolt(f.at(q), (.5, -.3, 1), .09) for q in ((.17, -.90, .60), (.90, -.14, .85))], gold)
    b.solid("Head", [M.hoop(f.at((0, -1.26, -.26)), f.R @ A((0, 1, .25)), .27, .055, .055, 10)], gold)
    b.solid("Jaw", H.seat(j, F.hull([(.02, -1.16, -.46), (.36, -1.08, -.46), (.56, -.60, -.46), (.52, -.36, -.70), (.28, -.96, -.80), (.02, -1.04, -.80)])), white)
    for s in (1, -1):                                       # two gold bands before the tip of each horn
        way = F.curve([f.at(A(q) * (s, 1, 1)) for q in HORN], 40)
        for i in (27, 31):
            put("Head", H.band(clay, ("Head",), way[i], way[i + 1] - way[i - 1], .13, METAL[1:2] + METAL[:1] + METAL[2:], .06, .02, near=.55, lean=True)[0])
    # ---- a girth of night with gold rims, a lamp on each side
    girth, at = H.band(clay, ("Body",), (0, -.05, 3.36), (0, 1, 0), .44, (FIELD[1], METAL[1], METAL[2]), .08, .06, near=2.4)
    put("Body", girth)
    for s in (1, -1):
        q, o = at((s, 0, .1))
        lamp("Body", "BodyGlow", q + o * .02, o, .17)
    # ---- three plates with gold rims on each shoulder, a lamp on the uppermost
    X.LEAN[0] = 3
    for tag, y in (("FL", -1.50), ("FR", -1.60)):
        s = 1 if tag[1] == "L" else -1
        x = max(abs(H.hit(clay, n, (0, y + e, 3.62 - d), (s, 0, 0))[0]) for n in ("Leg" + tag, "Body") for d in (.1, .5, .9, 1.3) for e in (-.3, 0, .3)) + .03
        for i in (2, 1, 0):
            put("Leg" + tag, X.plate((s * (x + .03 + .035 * (2 - i)), y, 3.62 - .42 * i), (s, 0, .10), (0, 0, -1), .52 - .05 * i, .60, FIELD, .09, .06 + .06 * i, ridge=False, rivets=False))
        lamp("Leg" + tag, "Leg" + tag + "Glow", (s * (x + .16), y, 3.32), (s, 0, .10), .15)
    X.LEAN[0] = 0


if __name__ == "__main__":
    H.main(sys.modules[__name__])
