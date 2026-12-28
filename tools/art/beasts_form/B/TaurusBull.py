"""TaurusBull, version B: the bull of the sky before it charges. A mountain of neck and hump over a dry waist, the head low, one hoof lifted; moonlight in front and night behind, a gold seam
between them. Its horns close like a lyre of ribbed gold round a turning star, the stars of Taurus burn on its flanks. Finely cut are only its things: star, shields, girdle, breastplate,
knee plates, cuffs, the ring in its nose.
    python tools/art/turn.py tools/art/beasts_form/B/TaurusBull.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _hoofs as H  # noqa: E402
from _blocks import A, F, X, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "TaurusBull", "wide", 1.0, 1.0, 3.2, .16
FACE, FACE_AT = 5.4, (0, 0, -1.9)
CLOSE = [("ShinFL", 3.8, 10, 45), ("Body", 6.4, 8, 90), ("Body", 7.0, 14, 150), ("Head", 8.0, 14, 30)]
POSE = {"LegFL": (24, 0, 0), "ShinFL": (-20, 0, 0), "LegFR": (16, 0, 0), "LegHL": (-22, 0, 0), "ShinHL": (20, 0, 0), "LegHR": (18, 0, 0), "Head": (8, 0, 12), "Jaw": (-6, 0, 0), "Tail": (0, 0, 22)}
SHADE = .75
MOON, SKY = K.fur((252, 253, 255), (226, 232, 252), (162, 172, 226), (104, 112, 184)), K.fur((98, 132, 236), (50, 70, 178), (28, 40, 122), (16, 20, 70))
WHITE, COAT, NIGHT, BLUE = MOON(.45), MOON(.08), SKY(.10), SKY(.60)
LOCKS = [(0, (22, 28, 92)), (.50, (44, 62, 170)), (1, (118, 160, 252))]
GILT = [(0, (196, 118, 34)), (.30, (250, 198, 66)), (.75, (255, 232, 142)), (1, (255, 252, 236))]
HOOF = ((255, 236, 150), (255, 206, 72), (206, 134, 40))
NOSE, PIT = ((62, 84, 190), (38, 54, 150), (22, 32, 100)), ((22, 26, 74), (16, 20, 58), (10, 12, 40))
LIGHT, NAVY, METAL = (96, 214, 255), ((16, 20, 66), (38, 54, 150), (90, 124, 226)), ((226, 150, 36), (255, 200, 62), (255, 232, 138))
P, HEAD_K = A((0, -2.62, 3.72)), 1.42
LOOK, EYES = X.unit((.54, -.84, .02)), A((.44, -.68, .24))
SPINE = [(0, -2.15, 3.42), (0, -1.60, 3.50), (0, -.85, 3.52), (0, .10, 3.26), (0, 1.0, 3.06), (0, 1.80, 3.08), (0, 2.35, 3.02)]
WIDE = [(.90, .92, 1.10), (1.30, 1.42, 1.56), (1.38, 1.42, 1.66), (1.12, 1.10, 1.30), (.90, .80, .88), (1.04, .90, .82), (.66, .64, .62)]        # hump and shoulders of the carved one in the hoops
FRONT, HIND = ((.50, .66), .36, .27), ((.52, .84), .38, .26)
LEGS = {"FL": ((.84, -1.25, 2.70), (.98, -1.42, 1.66), (.98, -1.38, .98), (1.0, -1.62)), "FR": ((-.84, -1.25, 2.70), (-1.0, -2.02, 1.98), (-1.0, -1.84, 1.26), (-1.0, -1.76, .52)),
        "HL": ((.74, 1.70, 2.80), (.90, 1.22, 1.86), (.90, 2.22, 1.16), (.92, 1.98)), "HR": ((-.74, 1.70, 2.80), (-.90, 1.55, 1.82), (-.90, 2.62, 1.20), (-.92, 2.42))}
SEAM, LEAN = .12, 17                                        # where moonlight turns into night, and how far the seam leans
LYRE = [(.30, .06, .54), (.98, .16, .74), (1.62, -.02, 1.22), (1.78, -.34, 2.05), (1.46, -.50, 2.80), (1.02, -.36, 3.36)]


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Crown", "Lid")):
            empty(p)
    H.heads(b, clay, P, HEAD_K, 24, (0, -.25, -.28), 9)
    K.eye_place(b, b.head.at(EYES), LOOK, .35, .20, NOSE[1])


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f = b.head
    H.face(f, b.jaw, "ox", COAT, WHITE, None, wide=.90, snout=NIGHT)
    clay.tube("Head", [f.at(p) for p in ((0, -.10, .10), (0, .40, .0), (0, .86, -.20))], [(.58 * HEAD_K, .52 * HEAD_K), (.66 * HEAD_K, .64 * HEAD_K), (.58 * HEAD_K, .60 * HEAD_K)], f.R @ A((0, 0, 1.0)), COAT, cut=.5)       # the neck
    # the blaze of night down the face, a broad dark nose with two wide nostrils
    clay.tube("Head", [f.at(p) for p in ((0, -.30, .63), (0, -.66, .49), (0, -1.02, .33), (0, -1.30, .23))], [(.10, .03), (.26, .06), (.20, .06), (.24, .04)], f.R @ A((0, 0, 1.0)), NIGHT)
    f.form([(-1.24, .09, .275, .20, .18, .05), (-1.46, -.05, .215, .31, .25, .08), (-1.60, -.07, .12, .27, .20, .06)], NOSE)
    clay.tube("Head", [f.at(p) for p in ((.16, -1.36, .19), (.215, -1.54, .11), (.205, -1.63, -.01))], [(.07, .03), (.12, .07), (.08, .04)], f.R @ A((.3, -.6, .5)), NOSE, twin=True)
    f.add((.205, -1.645, .030), (.055, .03, .052), (0, 28, 14), PIT, twin=True, bev=0)
    e = K.eye_frame(clay, "Head", f.at(EYES), LOOK, COAT)
    K.eye_blocks(e, COAT, WHITE, NOSE, PIT, fall=-17, slant=-16, s=1.02)
    H.lidlight(e, 1.02)
    K.brow(f, WHITE, ((.12, -.98, .40), (.28, -.80, .50), (.50, -.54, .615), (.74, -.14, .63)), .135, .100)
    H.leaf_ear(f, (.50, .14, .14), (1.40, .42, -.14), (.10, -1, .15), .135, (COAT, COAT, WHITE, WHITE), NOSE)
    # the lyre: ribbed gold in one closed piece a side, a thread of light along its front
    path = [f.at(p) for p in LYRE]
    H.ringhorn(clay, "Head", path, .37 * HEAD_K, 11, GILT, taper=.86, step=.84)
    way, n = F.curve(path, 11), f.R @ A((0, -1.0, 0))
    w = [.37 * HEAD_K * (1 - .86 * ((i + .2) / 11) ** 1.25) for i in range(11)]
    clay.tube("HornGlow", [p + n * r * .96 for p, r in zip(way[1:-1], w[1:])], [(.055, .040)] * 8 + [(.03, .03)], (0, -1, 0), WHITE, twin=True)
    H.teeth(clay, b.jaw, ((.09, -1.38, -.15), (.24, -1.28, -.13)), -.37, .10, "JawFace", WHITE)
    # curls of night on the poll that fall over the brow
    for x, long, tw in ((0, 1.0, False), (.26, .86, True)):
        q = [(x * .7, .10, .66), (x, -.14, .84), (x * 1.2, -.14 - .34 * long, .78), (x * 1.35, -.14 - .56 * long, .60)]
        clay.lock("Head", [f.at(p) for p in q], f.R @ A((0, -.3, 1.0)), .20 * HEAD_K, .11, [H.fade(LOCKS, t) for t in (.10, .45, .95)], slim=(1, 1, .62), twin=tw)


def body(b, clay):
    ys = (-1.80, -1.20, -.60, SEAM, .75, 1.35, 1.95)
    b.at = H.trunk(clay, SPINE, WIDE, ys, lambda y: (WHITE, WHITE, COAT, COAT, COAT, COAT) if y < SEAM - .01 else (BLUE, BLUE, NIGHT, NIGHT, NIGHT, NIGHT), lean=lambda y: LEAN * max(0, 1 - abs(y - SEAM) / 1.1))
    H.muscles(clay, (1.04, -1.20, 3.40), (.86, 1.70, 3.05), (WHITE, BLUE), .98)
    clay.tube("Body", [(0, -2.00, 3.60), (0, -2.40, 2.95), (0, -2.10, 2.25), (0, -1.30, 1.92)], [(.40, .12), (.74, .32), (.62, .32), (.26, .10)], (0, -1, 0), WHITE)      # the breast hangs deep
    # a crest of night over the hump, short broad locks
    H.flame(clay, "Body", [(0, -1.95, 4.38), (0, -1.40, 4.86), (0, -.70, 4.86), (0, -.05, 4.36), (0, .45, 3.98)], ((0, .9, .22), (0, 1, -.16)), 7, (1.45, 1.20), .30, LOCKS, spread=.40, sit=.26, bed=(.34, .22))
    H.brush(clay, "Tail", [(0, 2.30, 3.50), (.04, 2.90, 3.52), (.22, 3.36, 3.02), (.40, 3.64, 2.30), (.52, 3.90, 1.75)], (.15, .13, .11, .10, .08), .01, LOCKS, wide=.05, n=3, rounds=1)
    end = A((.46, 3.76, 2.05))
    clay.strands("Tail", end, .12, .12, np.arange(6) * 60, .98, .19, [[H.fade(LOCKS, t) for t in (.15, .40, .95)]], back=(.24, .55, -.90), thick=.08, curl=((.52, 0, .34), (.05, 0, .34), (-.35, 0, .32)), slim=(1, 1, .55))


def legs(b, clay):
    for tag, places in LEGS.items():
        front = tag[0] == "F"
        H.leg(clay, tag, *places, FRONT if front else HIND, (WHITE, COAT) if front else (BLUE, NIGHT), (COAT, COAT) if front else (NIGHT, NIGHT), HOOF, (.98, 1.12, .52))


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    legs(b, clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G, _s12_zodiac as Z
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    metal = Z.tone((190, 112, 30), (255, 236, 150), .42, .60)
    navy = [(0, (16, 20, 66)), (.5, (30, 42, 124)), (1, (62, 92, 206))]
    K.spark(b, f.at(EYES), LOOK, .036)
    ground = H.Ground(clay, "Body", "LegHL", "LegHR")
    # ---- the gold seam where the moonlight ends
    z = b.at(SEAM)[0]
    put("Body", H.band(clay, ("Body",), (0, SEAM, z), (0, math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))), .22, METAL[1:2] + METAL[:1] + METAL[2:], .05, .02, near=2.4, lean=True)[0])
    # ---- the stars of Taurus on both flanks, joined by lines of light
    pts = [(-.42, -.10, 1.9), (-.66, -.36, .9), (-.98, -.52, 1.0), (-.72, .14, .9), (-1.40, -.62, .9), (.62, .62, 1.3), (.80, -.06, 1.1), (1.20, -.40, .8)]
    lines, stars, _ = Z.sky(ground, (0, 1.42, 3.22), (-1, 0, 0), pts, [(0, 1), (1, 2), (0, 3), (3, 2), (2, 4), (0, 6), (3, 5), (6, 7)], 1.0, .07, .19)
    b.solid("BodyGlow", lines + stars, LIGHT)
    # ---- a girdle of night with gold rims, three stones on each side
    girdle, at = H.band(clay, ("Body",), (0, -.42, 3.4), (0, 1, .10), .36, (NAVY[1], METAL[1], METAL[2]), .09, .06, near=2.4)
    put("Body", girdle)
    for a in (-1, 0, 1):
        p, out = at((math.cos(.55 * a), 0, math.sin(.55 * a)))
        gold, gems = Z.stone(p + out * .02, out, .17 if a else .24, points=0 if a else 4)
        b.solid("Body", F.both(*gold), metal)
        b.solid("BodyGlow", F.both(*gems), LIGHT)
    # ---- a shield on each shoulder, cut like the skull of a bull, one on the breast
    shield = G.plaque([(0, .52), (.30, .62), (.66, .98), (.62, .40), (.40, .06), (.34, -.42), (0, -.98), (-.34, -.42), (-.40, .06), (-.62, .40), (-.66, .98), (-.30, .62)], G.GOLD, navy, .09, .15, .12, .06, .55, (0, .1))
    shield = G.join([shield, G.place(G.jewel(.17, None, light=LIGHT), (0, -.20, .12), (0, -1, 0))])
    x = max(H.hit(clay, n, (0, -1.22 + e, z), (1, 0, 0))[0] for n in ("Body", "LegFL") for e in (-.3, 0, .3) for z in (2.9, 3.3, 3.7))
    shield = G.place(shield, (x + .02, -1.24, 3.36), (1, -.10, .10), size=.86)
    y = min(H.hit(clay, "Body", (x, 0, z), (0, -1, 0))[1] for x in (-.3, 0, .3) for z in (2.4, 2.75, 3.0))
    for q in (shield, G.mirror(shield), G.place(G.chest(.58, G.GOLD, navy, light=LIGHT), (0, y - .04, 2.74), (0, -1, -.12))):
        solid, glow = G.split(q, LIGHT)
        put("Body", solid)
        put("BodyGlow", glow)
    # ---- the gold ring in its nose
    b.solid("HeadFace", [Z.ring(f.at((0, -1.62, -.34)), f.R @ A((0, -1.0, .1)), .20 * HEAD_K, .09 * HEAD_K, .08 * HEAD_K, 12)], metal)
    # ---- cuffs of night with gold rims over all hooves, knee plates with a star stone in front
    for tag, (h, k, w, foot) in LEGS.items():
        k, z0 = A(k, float), foot[2] if len(foot) > 2 else 0
        c = A((foot[0], foot[1] + .18, z0 + .78))
        cuff, at = H.band(clay, ("Shin" + tag,), c, (0, 0, 1), .32, (NAVY[1], METAL[1], METAL[2]), .07, .05, near=.8)
        put("Shin" + tag, cuff)
        for s in (-1, 1):
            p, out = at((s, -.5, 0))
            put("Shin" + tag, X.stud(p, out, .07, "gold", 5))
        if tag[0] == "F":
            y = min(H.hit(clay, n + tag, (k[0] + e, 0, k[2] + d), (0, -1, 0))[1] for n in ("Shin", "Leg") for d in (-.25, 0, .25) for e in (-.15, .15))
            put("Shin" + tag, X.plate((k[0], y - .03, k[2] + .42), (0, -1, .12), (0, 0, -1), .32, .80, "gold", .09, .20, ridge=False, rivets=False), *X.jewel((k[0], y - .11, k[2] + .04), (0, -1, .06), .15, LIGHT, NAVY, 8, long=1.4))
    q = A((.52, 3.95, 1.42))
    b.solid("TailGlow", [F.gem(q + (.10, .16, -.22), (1, 0, 0), 4, .34, .11, .10)], LIGHT)


if __name__ == "__main__":
    H.main(sys.modules[__name__])
