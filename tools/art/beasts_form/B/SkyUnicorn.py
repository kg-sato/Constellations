"""SkyUnicorn, version B: a slender war horse in the charge. Its neck lies level, the head aims; one closed skull with a long straight nose under a mask of gold, a lance wound round itself
three studs long, a mane and a tail that stream back like one flame, long hair over golden hooves. Its coat runs from white to wine red down the legs. Finely cut are only its things: mask,
breastplate, plates on the shoulders, girth and banner.
    python tools/art/turn.py tools/art/beasts_form/B/SkyUnicorn.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _blocks as K  # noqa: E402
import _hoofs as H  # noqa: E402
from _blocks import A, F, X, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "SkyUnicorn", "round", .85, 1.0, 3.0, .36
FACE, FACE_AT = 4.6, (0, .9, -.5)
CLOSE = [("ShinFL", 3.6, 12, 45), ("Body", 6.0, 12, 140), ("Mane", 5.0, 14, 60), ("Head", 5.0, 30, 30)]
POSE = {"LegFL": (28, 0, 0), "ShinFL": (-34, 0, 0), "LegFR": (-24, 0, 0), "LegHL": (-22, 0, 0), "ShinHL": (22, 0, 0), "LegHR": (24, 0, 0), "Neck": (-10, 0, 8), "Head": (-6, 0, 12), "Jaw": (6, 0, 0), "Tail": (0, 0, 18)}
SHADE = .75
FUR = K.fur((255, 250, 255), (238, 222, 250), (246, 134, 200), (170, 34, 128))
WHITE, COAT, ROSE = FUR(.45), FUR(.10), FUR(-.15)
BLUSH = ((255, 218, 238), (255, 190, 222), (232, 146, 196))
FLAME = [(0, (166, 22, 118)), (.35, (240, 54, 160)), (.72, (255, 128, 208)), (1, (255, 214, 242))]
HORN = [(0, (214, 138, 44)), (.25, (255, 206, 76)), (1, (255, 250, 232))]
HOOF = ((255, 236, 150), (255, 204, 68), (206, 134, 40))
PIT = ((104, 22, 82), (84, 16, 68), (60, 10, 50))
LID = ((132, 40, 128), (108, 28, 108), (78, 18, 80))
LIGHT, METAL, WINE = (255, 150, 226), ((226, 150, 36), (255, 200, 62), (255, 232, 138)), ((84, 10, 76), (160, 26, 124), (226, 84, 178))
P, HEAD_K = A((0, -3.25, 4.26)), 1.42
LOOK, EYES = X.unit((.62, -.78, .02)), A((.385, -.60, .20))
SPINE = [(0, -1.95, 3.00), (0, -1.45, 2.95), (0, -.65, 2.92), (0, .30, 3.02), (0, 1.10, 3.18), (0, 1.70, 3.20), (0, 2.15, 3.10)]
WIDE = [(.54, .54, .56), (.80, .84, .98), (.82, .84, .98), (.70, .60, .74), (.70, .62, .66), (.76, .70, .66), (.50, .46, .46)]          # a deep narrow chest, a back that dips behind the withers, a round croup
FRONT, HIND = ((.48, .64), .32, .235), ((.54, .84), .32, .235)
LEGS = {"FL": ((.80, -1.35, 2.85), (.88, -1.42, 2.20), (.90, -1.92, 1.52), (.92, -2.22)), "FR": ((-.80, -1.35, 2.85), (-.88, -1.10, 2.20), (-.90, -1.12, 1.50), (-.92, -.98)),
        "HL": ((.76, 1.45, 3.02), (.90, 1.10, 2.26), (.90, 1.98, 1.58), (.92, 1.62)), "HR": ((-.76, 1.45, 3.02), (-.90, 1.36, 2.26), (-.90, 2.44, 1.62), (-.92, 2.28))}
LANCE = A((0, -.30, .50)), A((0, -.90, .44))


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Banner", "Lid")):
            empty(p)
    H.heads(b, clay, P, HEAD_K, 36, (0, -.22, -.28), 5)
    K.eye_place(b, b.head.at(EYES), LOOK, .33, .20, LID[1])


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f = b.head
    H.face(f, b.jaw, "horse", COAT, WHITE, None, lip=BLUSH)
    f.add((0, -1.62, -.03), (.215, .080, .135), tone=BLUSH, bev=.075)
    H.nostrils(clay, f, BLUSH, PIT)
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), LOOK, COAT), COAT, WHITE, LID, PIT, fall=-18, slant=-17, s=.95)
    K.brow(f, WHITE, ((.05, -1.00, .335), (.19, -.80, .42), (.40, -.50, .535), (.60, -.14, .575)), .120, .085)
    H.lance(clay, "Head", f.at(LANCE[0]), LANCE[1], 3.10, .30, lambda t: H.fade(HORN, t), glow="HeadGlow")
    H.leaf_ear(f, (.27, .10, .44), (.36, .10, 1.12), (.25, -1, .1), .150, (COAT, COAT, WHITE, WHITE), BLUSH)


def neck(clay):
    clay.tube("Neck", [(0, -.70, 3.00), (0, -1.30, 3.56), (0, -1.78, 4.14), (0, -2.26, 4.60), (0, -2.88, 4.74)], [(.56, .74), (.50, .72), (.39, .56), (.33, .46), (.31, .42)], (0, .3, 1), COAT)
    H.flame(clay, "Mane", [(0, -3.12, 4.78), (0, -2.60, 4.94), (0, -1.90, 4.70), (0, -1.15, 4.08), (0, -.70, 3.72)], ((0, .85, .62), (0, 1, .16)), 8, (1.75, 1.45), .24, FLAME, bed=(.24, .26))


def body(b, clay):
    H.trunk(clay, SPINE, WIDE, (-1.60, -1.05, -.45, .15, .75, 1.35, 1.95), (WHITE, WHITE, COAT, COAT, COAT, ROSE))
    H.muscles(clay, (.56, -1.35, 3.05), (.52, 1.45, 3.14), (COAT, WHITE), .74)
    clay.tube("Body", [(0, -1.75, 3.55), (0, -2.02, 3.10), (0, -1.84, 2.55), (0, -1.40, 2.16)], [(.24, .10), (.42, .22), (.38, .22), (.20, .08)], (0, -1, 0), WHITE)      # the breast
    H.brush(clay, "Tail", [(0, 1.95, 3.35), (0, 2.58, 3.82), (0, 3.25, 3.60), (0, 3.72, 3.02), (0, 4.13, 2.92)], (.20, .34, .40, .34, .16), 1.55, FLAME, wide=.27, n=7, rounds=4)


def legs(b, clay):
    hair = [[H.fade(FLAME, t + e) for t in (.38, .48, .62)] for e in (0, .05)], .70, .25
    for tag, places in LEGS.items():
        H.horseleg(clay, tag, *places, FRONT if tag[0] == "F" else HIND, (WHITE, COAT), (ROSE, ROSE), HOOF, (.64, .80, .56), hair)


def sculpt(b, clay):
    head(b, clay)
    neck(clay)
    body(b, clay)
    legs(b, clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    gold = lambda c, n: F.mix(F.mix(METAL[1], (255, 240, 170), n[:, 2].clip(0, 1) * .8), (196, 118, 30), (-n[:, 2]).clip(0, 1) * .8)        # noqa: E731
    armour = [(0, (84, 10, 76)), (.5, (150, 22, 118)), (1, (214, 60, 160))]
    K.spark(b, f.at(EYES), LOOK, .034)
    # ---- the mask: a plate down the nose with a field of enamel, two wings that sweep over the brows
    H.helmet(b, f, gold)
    b.solid("Head", H.seat(f, F.hull([(.13, -.66, .505), (.10, -1.14, .40), (0, -1.32, .32), (.10, -.68, .30), (0, -.60, .56), (0, -1.0, .49)], True), lift=.105), lambda c, n: F.ramp(armour, .45 + .5 * n[:, 2]))
    # ---- breastplate, girth, the star on the banner
    y = min(H.hit(clay, "Body", (x, 0, z), (0, -1, 0))[1] for x in (-.3, 0, .3) for z in (2.7, 3.0, 3.3))
    for part, s in zip(("Body", "BodyGlow"), G.split(G.place(G.chest(.70, G.GOLD, armour, light=LIGHT), (0, y - .05, 3.00), (0, -1, -.05)), LIGHT)):
        put(part, s)
    put("Body", H.band(clay, ("Body",), (0, 1.10, 3.18), (0, 1, 0), .42, (WINE[1], METAL[1], METAL[2]), .06, .05)[0])
    out = X.unit((.66, -.75, 0))
    star = F.bare([F.gem(A((.47, 1.28, 5.61)) + out * .04, out, 4, .42, .13, .12)])
    put("Banner", F.Skin([A(q).view(X.Kept) for q in star.q], [A((255, 226, 246), float)] * len(star.q)))
    # ---- three plates of gold on each shoulder with a stone; the star that is its sign on the haunch
    X.LEAN[0] = 3
    for s, tag in ((1, "FL"), (-1, "FR")):
        y = LEGS[tag][0][1]
        p = max((H.hit(clay, "Leg" + tag, (0, y + e, z), (s, 0, 0)) for e in (-.15, .15) for z in (2.6, 2.9, 3.1)), key=lambda q: q[0] * s)
        put("Leg" + tag, X.lames((p[0] + .03 * s, y, 3.22), (s, 0, .1), (0, 0, -1), .40, .50, 3, METAL, .08))
        put("Leg" + tag, *X.jewel((p[0] + .19 * s, y, 2.96), (s, 0, .1), .14, LIGHT, WINE, 6, long=1.2))
        n = "LegH" + tag[1]
        for dy, z, q in ((.10, 2.98, .34), (.42, 2.62, .15)):
            p = H.hit(clay, n, (0, LEGS["H" + tag[1]][0][1] + dy, z), (s, 0, 0))
            b.solid(n, [F.gem(p, (s, 0, .12), 4, q, q * .30, .06)], (240, 62, 164))
    X.LEAN[0] = 0


if __name__ == "__main__":
    H.main(sys.modules[__name__])
