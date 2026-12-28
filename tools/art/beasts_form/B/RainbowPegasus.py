"""RainbowPegasus, version B: a tall proud horse with an arched neck, the head drawn in. Wings in clear rows of broad feathers, each feather one closed piece: a red arm, a row of orange, one
of yellow, the long ones green, blue and violet at the edge. A long violet mane falls down one side of its neck, the tail falls to the ground. Its coat runs from white to sky blue down the legs.
Finely cut are only its things: mask, bridle, halo, the belt with the star, girth and cuffs.
    python tools/art/turn.py tools/art/beasts_form/B/RainbowPegasus.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _blocks as K  # noqa: E402
import _hoofs as H  # noqa: E402
from _blocks import A, F, X, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "RainbowPegasus", "round", .6, 1.0, 3.5, .34
FACE, FACE_AT = 4.8, (0, 0, -.5)
CLOSE = [("ShinFL", 3.8, 12, 45), ("WingL", 7.0, 10, 20), ("Mane", 5.4, 10, 70), ("Body", 7.0, 14, 145)]
POSE = {"LegFL": (28, 0, 0), "ShinFL": (-34, 0, 0), "LegFR": (-24, 0, 0), "LegHL": (-22, 0, 0), "ShinHL": (22, 0, 0), "LegHR": (24, 0, 0), "Neck": (8, 0, 8), "Head": (6, 0, 12), "WingL": (0, -26, 0), "WingR": (0, 26, 0), "Tail": (0, 0, 16)}
SHADE = .75
FUR = K.fur((252, 253, 255), (222, 235, 255), (112, 180, 255), (48, 98, 212))
WHITE, COAT, SKY = FUR(.45), FUR(.12), FUR(-.20)
SOFT = ((190, 220, 255), (142, 190, 252), (96, 146, 226))
RED, ORANGE, YELLOW, GREEN, BLUE, VIOLET = (H.tint(c) for c in ((250, 78, 96), (255, 146, 52), (255, 214, 74), (84, 208, 122), (72, 164, 255), (160, 98, 248)))
MANE = [(0, (138, 66, 214)), (.35, (180, 104, 246)), (.62, (255, 116, 200)), (.85, (255, 170, 206)), (1, (255, 226, 150))]
HOOF = ((255, 236, 150), (255, 204, 68), (206, 134, 40))
PIT, LID = ((34, 48, 118), (26, 38, 98), (18, 26, 70)), ((74, 104, 200), (54, 82, 178), (38, 58, 138))
LIGHT, METAL, ROYAL = (255, 130, 208), ((226, 150, 36), (255, 200, 62), (255, 232, 138)), ((26, 40, 130), (48, 90, 214), (120, 172, 255))
P, HEAD_K = A((0, -2.70, 6.52)), 1.40
LOOK, EYES = X.unit((.62, -.78, .0)), A((.385, -.60, .20))
SPINE = [(0, -1.95, 3.45), (0, -1.45, 3.30), (0, -.65, 3.18), (0, .30, 3.18), (0, 1.10, 3.28), (0, 1.70, 3.28), (0, 2.15, 3.15)]
WIDE = [(.66, .62, .72), (1.02, .84, 1.12), (1.04, .76, 1.08), (.88, .66, .84), (.90, .68, .76), (.96, .70, .74), (.56, .50, .52)]
FRONT, HIND = ((.48, .64), .32, .235), ((.54, .84), .32, .235)
LEGS = {"FL": ((.80, -1.35, 3.00), (.88, -1.40, 2.30), (.90, -1.62, 1.60), (.92, -1.66)), "FR": ((-.80, -1.35, 3.00), (-.88, -1.20, 2.30), (-.90, -1.36, 1.60), (-.92, -1.30)),
        "HL": ((.76, 1.45, 3.10), (.90, 1.14, 2.34), (.90, 2.04, 1.66), (.92, 1.72)), "HR": ((-.76, 1.45, 3.10), (-.90, 1.30, 2.34), (-.90, 2.34, 1.68), (-.92, 2.10))}
NECK = [(0, -.95, 3.35), (0, -1.62, 4.10), (0, -2.10, 4.95), (0, -2.35, 5.75), (0, -2.74, 6.50)]
ROOT = A((.70, -.75, 3.85))


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Halo", "Lid")):
            empty(p)
    H.heads(b, clay, P, HEAD_K, 44, (0, -.22, -.28), 4)
    K.eye_place(b, b.head.at(EYES), LOOK, .33, .21, LID[1])


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f = b.head
    H.face(f, b.jaw, "horse", COAT, WHITE, None, lip=SOFT)
    f.add((0, -1.62, -.03), (.215, .080, .135), tone=SOFT, bev=.075)
    H.nostrils(clay, f, SOFT, PIT)
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), LOOK, COAT), COAT, WHITE, LID, PIT, fall=-9, slant=-8, s=.95)
    K.brow(f, WHITE, ((.05, -1.00, .335), (.19, -.80, .42), (.40, -.50, .545), (.58, -.14, .58)), .100, .070)
    H.leaf_ear(f, (.27, .10, .44), (.36, .10, 1.12), (.25, -1, .1), .150, (COAT, COAT, WHITE, WHITE), SOFT)


def neck(clay):
    sizes = [(.82, 1.10), (.78, 1.02), (.62, .82), (.50, .66), (.42, .54)]
    clay.tube("Neck", NECK, sizes, (0, 1, .35), COAT)
    # the mane parts on the crest: two layers of long locks fall down its left side, one short row down the other
    ts = K.np.linspace(0, 1, 5)
    for side, n, long, off, t0 in ((1, 8, 1.95, .10, .02), (1, 7, 1.15, .22, .06), (-1, 7, .75, .12, .04)):
        for i in range(n):
            t = 1 - t0 - .84 * i / (n - 1)
            p, d = H.along(NECK, t)
            back = X.unit(A((0, d[2], -d[1])) * (1 if d[2] > 0 else -1))
            q0, q1 = (float(K.np.interp(t, ts, [s[k] for s in sizes])) + off for k in (0, 1))
            r = lambda a: p + back * q1 * K.math.cos(K.math.radians(a)) + A((side * q0 * K.math.sin(K.math.radians(a)), 0, 0))        # noqa: E731, B023
            k = long * (1 + .10 * K.math.sin(i * 2.1 + off * 9))
            path = [r(-14), r(26), r(62) - (0, 0, .16), r(84) + (0, .06, -.20 - .42 * k), r(80) + (0, .20, -.20 - .90 * k)]
            clay.lock("Mane", path, A((side, 0, .5)), .29, .09, [H.fade(MANE, v + .05 * (i % 2)) for v in ((.06, .16, .36, .62) if long > 1 else (.04, .12, .24, .40))], slim=(.9, 1, .90, .52))


def body(b, clay):
    H.trunk(clay, SPINE, WIDE, (-1.60, -1.05, -.45, .15, .75, 1.35, 1.95), (WHITE, WHITE, COAT, COAT, COAT, SKY))
    H.muscles(clay, (.76, -1.35, 3.25), (.68, 1.45, 3.26), (COAT, WHITE), .82)
    clay.tube("Body", [(0, -1.70, 3.95), (0, -2.05, 3.42), (0, -1.88, 2.78), (0, -1.40, 2.30)], [(.32, .10), (.56, .24), (.48, .24), (.22, .08)], (0, -1, 0), WHITE)      # the breast
    H.brush(clay, "Tail", [(0, 1.95, 3.40), (0, 2.62, 3.78), (0, 3.25, 3.35), (0, 3.52, 2.45), (0, 3.78, 1.70)], (.20, .34, .40, .36, .18), 1.60, MANE, wide=.27, n=7, rounds=4)


def wings(clay):
    """the long feathers of the carved wing, laid again and again: green to violet, over them a row of yellow and one of orange, the same two on the side that looks forward; the arm is red"""
    plain = [(0, (255, 255, 255)), (1, (255, 255, 255))]
    w, got = K.laid(lambda h: h.wing(tuple(ROOT), 6.0, plain, plain, fold=.10, lift=26, pitch=42, sweep_=10, size=1, chord=1.25, under=plain))
    long_ = [q[:3] for q in got if q[4] == "feather"]
    front = [(p, q, -o) for p, q, o in long_]
    K.plumage(clay, "WingL", long_, 11, (GREEN, BLUE, VIOLET))
    K.plumage(clay, "WingL", long_, 9, (YELLOW,), long=.47, lift=.12, thick=.03)
    K.plumage(clay, "WingL", long_, 8, (ORANGE,), long=.31, lift=.21, thick=.03)
    K.plumage(clay, "WingL", front, 9, (YELLOW,), long=.49, lift=.12, thick=.03)
    K.plumage(clay, "WingL", front, 8, (ORANGE,), long=.34, lift=.20, thick=.03)
    e, h, t = (A(w[k], float) for k in ("elbow", "wrist", "tip"))
    clay.tube("WingL", [ROOT - (e - ROOT) * .22, ROOT + (e - ROOT) * .15, e, h, h * .55 + t * .45], [(.24, .22), (.34, .32), (.28, .28), (.22, .24), (.10, .11)], long_[len(long_) // 2][2], RED, twin=True)


def legs(b, clay):
    for tag, places in LEGS.items():
        H.horseleg(clay, tag, *places, FRONT if tag[0] == "F" else HIND, (WHITE, COAT), (SKY, SKY), HOOF, (.42, .52, .48))


def sculpt(b, clay):
    head(b, clay)
    neck(clay)
    body(b, clay)
    wings(clay)
    legs(b, clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    gold = lambda c, n: F.mix(F.mix(METAL[1], (255, 240, 170), n[:, 2].clip(0, 1) * .8), (196, 118, 30), (-n[:, 2]).clip(0, 1) * .8)        # noqa: E731
    K.spark(b, f.at(EYES), LOOK, .036)
    # ---- the mask with the star on it, the bridle
    H.helmet(b, f, gold)
    b.solid("HeadGlow", H.seat(f, F.gem((0, -.40, .60), (0, -.35, .9), 4, .28, .11, .10), lift=.13), LIGHT)
    put("Head", H.band(clay, ("Head",), f.at((0, -1.10, -.02)), f.R @ A((0, 1.0, 0)), .20, METAL[1:2] + METAL[:1] + METAL[2:], .045, .02, near=1.2, lean=True)[0])
    # ---- the belt over the breast with the star of light in its middle
    o, way = A((0, -1.62, 3.42)), A((0, -.60, .80))
    belt, at = H.band(clay, ("Body", "Neck"), o, way, .36, (ROYAL[1], METAL[1], METAL[2]), .06, .045)
    p, out = at((0, -1, -.75))
    star = G.place(G.jewel(.40, LIGHT, G.GOLD, light=LIGHT), p + out * .10, out)
    for part, s in zip(("Body", "BodyGlow"), G.split(F.Skin(belt.q + star.q, belt.c + star.c), LIGHT)):
        put(part, s)
    for s in (1, -1):
        p, out = at((s, -.35, -.26))
        put("Body", G.place(G.jewel(.13, LIGHT, G.GOLD), p + out * .06, out))
    # ---- a broad girth, cuffs with a stone over every hoof
    girth, at = H.band(clay, ("Body",), (0, .52, 3.22), (0, 1, 0), .66, (ROYAL[1], METAL[1], METAL[2]), .07, .06)
    put("Body", girth)
    for s in (1, -1):
        p, out = at((s, 0, -.05))
        put("Body", G.place(G.jewel(.18, LIGHT, G.GOLD), p + out * .05, out))
    for tag, (_, _, k, foot) in LEGS.items():
        k, fet = A(k, float), A((foot[0], foot[1] + .24, .82))
        c = k * .42 + fet * .58
        cuff, at = H.band(clay, ("Shin" + tag,), c, k - fet, .34, (ROYAL[1], METAL[1], METAL[2]), .06, .045, near=.9)
        p, out = at((0, -1, 0))
        put("Shin" + tag, cuff, K.stone(p + out * .06, out, .13, LIGHT, METAL, 6))


if __name__ == "__main__":
    H.main(sys.modules[__name__])
