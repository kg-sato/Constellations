"""MoonRabbit, version B: a hare in the armour of the moon that swings a mortar as thick as itself. It stands upright on bent legs with high heels and long feet; a short wedge of a head with
a scowling brow under a crest of steel, chisel teeth, two ears like swords. White fur shows at cheeks, collar, arms and tail. Finely cut are its things: armour, hammer, scarf, earring, the
blades of its ears.
    python tools/art/turn.py tools/art/beasts_form/B/MoonRabbit.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _hoofs as H  # noqa: E402
from _blocks import A, F, X, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "MoonRabbit", "slit", 1.0, 1.0, 3.8, .06
FACE, FACE_AT = 4.6, (0, 0, -.1)
CLOSE = [("ShinL", 4.4, 10, 40), ("Body", 6.4, 8, 60), ("Head", 6.4, 14, 60), ("Body", 7.0, 14, 160)]
POSE = {"LegL": (18, 0, 0), "ShinL": (-16, 0, 0), "LegR": (-14, 0, 0), "ArmL": (-14, 0, 0), "ForeL": (-14, 0, 0), "ArmR": (12, 0, 0), "Head": (6, 0, 14), "Jaw": (-6, 0, 0), "Tail": (12, 0, 0)}
SHADE = .75
FUR = K.fur((250, 252, 255), (224, 232, 252), (166, 182, 230), (110, 124, 190))
WHITE, COAT = FUR(.45), FUR(.08)
NIGHT, PIT = ((54, 68, 146), (34, 46, 112), (20, 28, 76)), ((24, 30, 72), (16, 20, 54), (10, 12, 38))
ROSE, MOUTH = ((226, 170, 206), (196, 134, 180), (146, 92, 140)), ((160, 66, 124), (122, 46, 98), (84, 30, 70))
BONE = ((255, 254, 246), (252, 248, 236), (214, 210, 210))
LIGHT = (255, 224, 100)
P, HEAD_K, HINGE = A((0, -.62, 5.80)), 1.50, A((0, -.32, -.2))
LOOK, EYES = X.unit((.54, -.84, .02)), A((.44, -.60, .20))
SPINE, SIZE = [(0, .16, 2.60), (0, .10, 3.05), (0, .06, 3.55), (0, -.06, 4.20), (0, -.16, 4.75), (0, -.28, 5.20)], [(.92, .70), (.86, .64), (.90, .66), (1.36, .87), (1.52, .85), (.66, .59)]
LEGS = {"L": ((.66, .12, 2.72), (1.08, -.856, 1.98), (1.12, .14, 1.12), (1.20, -.52)), "R": ((-.66, .12, 2.72), (-1.08, -.20, 1.98), (-1.12, .96, 1.12), (-1.20, .30))}
ARMS = {"L": ((1.46, -.12, 4.80), (2.42, .26, 3.92), (2.10, -1.14, 3.84)), "R": ((-1.46, -.12, 4.80), (-2.56, .30, 4.02), (-3.02, -.42, 2.96))}


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if n.startswith(("Scarf", "Ear", "BodyGlow", "ForeRGlow", "Lid")):
            continue
        hard = n == "Body" or n.startswith(("Shin", "Arm", "Fore"))
        empty(p, hard)
        if hard:                                            # the armour and the hammer stay; hair and claws go
            X.drop(b, n, lambda m, c: min(c) > 150 or max(c) < 100 and n in ("ShinL", "ShinR", "ForeL") or n.startswith("Shin") and (m[2] > .72 or c[0] > c[2]) or n == "Body" and m[2] < 2.93)        # noqa: B023  greaves and skirt are made anew, they sank into the legs
    # behind the hammer the end of the wood lay in one plane with its gold rim: those faces go, the rim covers them
    p, ax = b.pet.parts["ForeR"], X.unit((.34, -1, .16))
    v = A([tuple(q) for q in p.verts]) - (-3.34, -1.12, 1.86)
    far = np.linalg.norm(v - np.outer(v @ ax, ax), axis=1)
    keep = [i for i, f in enumerate(p.faces) if not (np.abs(v[list(f)] @ ax + 1.16 * 1.42) < .01).all() or far[list(f)].max() > .80 * 1.42]
    for k in ("faces", "cols", "uvs"):
        setattr(p, k, [getattr(p, k)[i] for i in keep])
    H.heads(b, clay, P, HEAD_K, 6, HINGE, 13)
    K.eye_place(b, b.head.at(EYES), LOOK, .37, .21, NIGHT[1])


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    H.face(f, j, "hare", COAT, WHITE, None)
    f.form([(-.10, -.31, -.20, .34, .34, .02), (-.80, -.23, -.16, .22, .22, .02), (-1.12, -.21, -.15, .16, .16, .02)], MOUTH)
    j.form([(-.10, -.26, -.20, .30, .30, .02), (-.70, -.275, -.215, .20, .20, .02), (-1.02, -.25, -.195, .13, .13, .02)], MOUTH)
    f.form([(-1.13, .09, .240, .10, .13, .03), (-1.26, .0, .225, .07, .150, .04), (-1.32, .01, .17, .05, .115, .03)], NIGHT)       # a hare's nose, broad above and narrow below
    f.add((.078, -1.352, .118), (.025, .022, .025), (0, 30, 12), PIT, twin=True, bev=0)
    e = K.eye_frame(clay, "Head", f.at(EYES), LOOK, COAT)
    K.eye_blocks(e, COAT, WHITE, NIGHT, PIT, fall=-18, slant=-17, s=1.06)
    H.lidlight(e, 1.06)
    K.brow(f, WHITE, ((.06, -.92, .38), (.20, -.76, .47), (.46, -.50, .61), (.74, -.10, .71)), .135, .100)
    for q, z, long, part in ((f, -.12, .36, "HeadFace"), (j, -.24, -.26, "JawFace")):                          # chisel teeth, a few pegs behind them
        clay.lock(part, [q.at((.080, -1.19 if q is f else -1.04, z)), q.at((.080, -1.23 if q is f else -1.07, z - long * .5)), q.at((.075, -1.22 if q is f else -1.06, z - long))], (0, -1, 0), .105, .085, (BONE,), slim=(1, .96), twin=True)
    H.teeth(clay, f, ((.27, -.92, .14), (.33, -.70, .13)), -.17, .080, "HeadFace", BONE)
    H.teeth(clay, j, ((.21, -.82, -.12),), -.27, .070, "JawFace", BONE)
    for y, z, long in ((.02, .02, 1.0), (.06, -.22, .82)):   # the hair of the cheeks is swept back
        clay.lock("Head", [f.at(p) for p in ((.56, y - .24, z), (.76, y + .10 * long, z - .02), (.84, y + .44 * long, z - .12), (.80, y + .74 * long, z - .20))], f.R @ A((1, 0, .2)), .20, .09, (COAT, WHITE, WHITE), slim=(1, .94, .5), twin=True)


def body(b, clay):
    H.torso(clay, SPINE, SIZE, COAT)
    clay.tube("Body", [(.86, -.10, 5.14), (1.26, -.12, 4.92), (1.42, -.12, 4.52), (1.20, -.10, 4.06)], [(.30, .12), (.62, .34), (.58, .32), (.28, .10)], (1, 0, .4), COAT, twin=True)       # the shoulders
    # a ruff of long locks over the collar, round the back from cheek to cheek
    clay.strands("Body", (0, -.26, 5.40), .98, .96, range(-120, 121, 24), 1.02, .27, [[COAT, WHITE, WHITE]], back=(0, .30, -1), thick=.09, curl=((.46, .0, .40), (.18, .06, .34), (.06, .10, .28)), slim=(1, .94, .50))
    H.brush(clay, "Tail", [(0, .58, 2.95), (0, 1.04, 3.05), (0, 1.36, 3.34), (0, 1.48, 3.72)], (.20, .30, .30, .14), .66, ((COAT, WHITE, WHITE),), wide=.24, n=6, rounds=3, thick=.08)


def limbs(b, clay):
    for tag, (h, k, c, foot) in LEGS.items():
        s = 1 if tag == "L" else -1
        H.jumper(clay, tag, h, k, c, (foot[0], foot[1] + .04, .28), ((.70, .84), .52, .36), (WHITE, COAT))
        H.webfoot(clay, "Shin" + tag, foot[0], foot[1] - .02, 1.08, 1.90, .46, (WHITE, COAT), NIGHT, spread=16, turn=3 * s, claws=1.15)
    H.boxarm(clay, "ArmL", "ForeL", *ARMS["L"], (.66, .46, .38), (WHITE, COAT, COAT), .36, NIGHT)
    H.boxarm(clay, "ArmR", "ForeR", *ARMS["R"], (.72, .52, .46), (WHITE, COAT, COAT))


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    limbs(b, clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut (what the carved one wears stays on it, see prepare)

def gear(b, clay):
    f = b.head
    K.spark(b, f.at(EYES), LOOK, .036)
    steel = lambda c, n: F.ramp([(0, (26, 36, 96)), (.5, (58, 92, 204)), (1, (134, 180, 255))], np.clip(.46 + .5 * n[:, 2] - .10 * n[:, 1], 0, 1))        # noqa: E731
    gold = lambda c, n: F.mix((206, 130, 36), (255, 222, 116), .5 + .5 * n[:, 2])                               # noqa: E731
    # ---- a skirt of seven plates that hangs from the belt over the thighs, a plate and a stud on each shin
    plate = ((26, 36, 96), (58, 92, 204), (255, 212, 98))
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    for a, w, long in ((0, .30, .92), (42, .36, .86), (-42, .36, .86), (90, .40, .80), (-90, .40, .80), (140, .34, .80), (-140, .34, .80)):
        t = np.radians(a)
        o = A((np.sin(t), -np.cos(t), 0))
        r = max((A(H.hit(clay, n, (0, .10, z) + np.cross(o, (0, 0, 1.0)) * e, o)) - (0, .10, 0)) @ o for n in ("Body", "LegL", "LegR") for z in (2.5, 2.7, 2.95) for e in (-.2, .2))
        put("Body", X.plate(A((0, .10, 3.06)) + o * min(r + .02, 1.62), o + (0, 0, .16), (o[0] * .16, o[1] * .16, -1), w, long, plate, .08, .18, ridge=a == 0, rivets=False))
    for tag, (h, k, c, foot) in LEGS.items():
        m = A(k) * .45 + A(c) * .55
        y = min(H.hit(clay, "Shin" + tag, (m[0] + e, 0, m[2] + z), (0, -1, 0))[1] for e in (-.15, .15) for z in (-.3, 0, .3))
        put("Shin" + tag, X.plate((m[0], y - .02, m[2] + .46), (0, -1, .10), (0, 0, -1), .36, .92, plate, .09, .16, ridge=False, rivets=False), X.stud((m[0], y - .10, m[2] + .40), (0, -1, .2), .16, "gold", 8))
    # ---- a brow plate of steel whose gold rim runs up between the ears
    b.solid("Head", H.seat(f, F.hull([(.14, -.92, .40), (.10, -1.0, .30), (.36, -.52, .62), (.44, -.10, .70), (.34, .02, .72), (.06, -.60, .66), (.10, -.1, .78), (.3, -.1, .5), (.1, -.6, .4)], True), lift=.07), steel)
    b.solid("Head", H.seat(f, F.hull([(.05, -1.04, .30), (.05, -.96, .48), (.06, -.55, .78), (.05, -.05, .90), (.05, -.05, .74), (.05, -.6, .6)], True), lift=.07), gold)


if __name__ == "__main__":
    H.main(sys.modules[__name__])
