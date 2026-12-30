"""PolarisBear, version B: the bear that carries the pole star. A tower of muscle that leans forward, one paw raised to the sky, one before it; a broad skull with a heavy muzzle, roaring, a
ruff of long blue hair. Finely cut are its things: armour of ice, belt, bracers, greaves, the mantle with the Great Bear, the star over its head with its hoop.
    python tools/art/turn.py tools/art/beasts_form/B/PolarisBear.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _brutes as B  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "PolarisBear", "round", 1.0, 1.0, 4.2, .10
FACE = 5.0
CLOSE = [("ForeR", 4.8, 10, 40), ("Body", 6.0, 2, 0), ("ForeL", 4.6, 6, 0), ("ShinL", 4.6, 14, 35), ("Mane", 5.4, 14, 140)]
POSE = {"LegL": (22, 0, 0), "ShinL": (-14, 0, 0), "LegR": (-20, 0, 0), "ArmL": (-20, 0, 0), "ForeL": (-14, 0, 0), "ArmR": (22, 0, 0), "Head": (8, 0, 18), "Jaw": (-14, 0, 0), "Tail": (0, 0, 18)}
SHADE = .75
FUR = K.fur((118, 160, 252), (56, 84, 192), (32, 46, 124), (18, 24, 76))
SKY, COAT, SHADY = FUR(.60), FUR(.12), FUR(-.40)
PALE = K.fur((232, 243, 255), (168, 194, 244), (112, 138, 208), (72, 92, 164))(.10)
RUFF = ((176, 212, 255), (128, 174, 250), (70, 104, 204))
INK = ((44, 52, 112), (26, 32, 78), (16, 20, 52))
PIT = ((22, 24, 58), (14, 16, 44), (10, 10, 30))
GUM = ((176, 54, 94), (150, 40, 76), (100, 26, 56))
TONGUE = ((252, 128, 164), (236, 96, 140), (184, 60, 104))
NAIL = (((176, 212, 250), (132, 182, 242), (84, 128, 204)), ((255, 255, 255), (232, 244, 255), (176, 204, 240)))
GLOW = (255, 232, 130)
ARMS = {"L": ((1.58, .0, 4.95), (2.90, .20, 5.55), (3.35, -.45, 7.05), (.02, -.70, .72), (0, -.72, -.70)), "R": ((-1.58, .0, 4.95), (-2.75, -.45, 4.10), (-2.75, -1.75, 3.95), (-.05, -1, .10), (.25, -.10, -1))}


def prepare(b, clay):
    B.shed(b, ("Cloak", "Star", "Halo", "BodyGlow", "ShinLGlow", "ShinRGlow", "ArmLGlow", "ArmRGlow"), ("Body", "Shin", "Arm", "Fore"))
    for n in ("Body", "ForeL", "ForeR"):
        X.drop(b, n, lambda mid, col: col[1] < .60 * col[2])        # the old hair, not the armour
    for tag, (_, _, w, down, _) in ARMS.items():
        X.drop(b, "Fore" + tag, lambda mid, col: (mid - A(w)) @ X.unit(down) > .8)       # the old claws   # noqa: B023
        X.drop(b, "Shin" + tag, lambda mid, col: mid[2] < .42)
        for n in ("Shin" + tag, "Shin" + tag + "Glow"):
            X.shift(b, n, lambda mid, col: True, (0, -.08, 0))
    B.face(b, clay, (0, -.80, 6.05), 1.46, 4, (0, -.32, -.20), 30, (.43, -.76, .25), (.44, -.89, .10), INK[1], .33, .20)


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, COAT, "heavy", wide=1.06, high=1.16)
    K.cheeks(f, COAT, "heavy", wide=1.10, high=1.04)
    K.lips(f, PALE, "heavy", high=1.0, gum=GUM)
    K.jaw(j, COAT, "heavy", wide=.90, high=1.06)
    f.add((0, -.92, -.200), (.38, .52, .02), tone=GUM, bev=0)
    j.add((0, -.82, -.322), (.33, .48, .02), tone=GUM, bev=0)
    K.brow(f, SKY, ((.06, -1.02, .37), (.26, -.92, .46), (.56, -.68, .60), (.86, -.26, .68)), .145, .105)
    B.eyes(b, clay, COAT, SHADY, INK, PIT, GLOW, -17, -15, .94)
    # the nose, scars on its cheek
    f.add((0, -1.42, .20), (.215, .09, .120), (6, 0, 0), INK, bev=.07)
    B.nostrils(f, .105, .185, .050, .042, PIT, 8)
    for z in (-.02, -.16):
        f.bar((.812, -.34, z - .05), (.812, .06, z + .06), (1, 0, 0), .026, .03, RUFF, twin=True)
    j.add((0, -.78, -.27), (.20, .40, .055), (-3, 0, 0), TONGUE, part="JawFace", bev=.045)
    B.fang(f, [(.30, -1.30, -.18), (.32, -1.37, -.42), (.30, -1.32, -.70)], .092, "HeadFace", slim=(1, .60))
    B.teeth(f, (.085, -1.36, -.20), (.18, -1.36, -.20), 2, -.15, .056, "HeadFace")
    B.teeth(f, (.42, -1.10, -.24), (.46, -.74, -.26), 3, -.16, .056, "HeadFace")
    B.fang(j, [(.24, -1.26, -.34), (.26, -1.32, -.10), (.25, -1.28, .12)], .082, "JawFace", slim=(1, .60))
    B.teeth(j, (.32, -1.04, -.32), (.35, -.68, -.32), 3, .15, .054, "JawFace")
    for y, k, tone in ((.10, 1.0, COAT), (.01, .60, SHADY)):        # ears, round and thick
        B.tube(f, [(.50, y, .40 + .05 * (k < 1)), (.62, y, .66), (.70, y, .84 - .06 * (k < 1))], [(.17 * k, .12), (.22 * k, .13), (.12 * k, .09)], (0, -1, 0), tone, part="EarL", twin=True)


def paw_at_arm(clay, part, wrist, side):
    """in the look of the game its hands are the paws of _bare.py, the same as its feet, only larger: the raised one bends over to strike, the other reaches forward"""
    V = sys.modules["_bare"]
    d = X.unit((0, -1, .16) if side > 0 else (-.05, -1, .02))
    c = X.unit(A((0, 0, -1.0)) + d * d[2])                  # the palm looks down
    R = np.stack([np.cross(-d, -c), -d, -c], 1)             # its side, its heel, the back of the hand
    pieces = V.paw_pieces(0, 0, (-.50, -.25, 0, .25, .50), .125, SHADY, NAIL[1], .66, 1.32, 1.20, 2.3)
    for q in pieces:
        q["V"] = (A(q["V"]) - (0, .20, .20)) * 1.34 @ R.T + wrist
    V.put(clay, part, pieces)


def sculpt(b, clay):
    head(b, clay)
    f = b.head
    B.trunk(clay, ((.30, 1.72, .94, .78, .22), (.26, 2.14, 1.24, .96, .30), (.18, 2.80, 1.40, 1.04, .38), (.12, 3.50, 1.42, 1.04, .38), (.04, 4.24, 1.58, 1.07, .40), (-.12, 4.94, 1.50, .96, .34), (-.34, 5.56, .96, .74, .24)),
            (COAT,) * 6)
    B.breast(clay, (0, -.68, 4.42), 6, COAT, 1.34)
    clay.tube("Body", [(0, -.78, 3.62), (0, -.90, 3.30), (0, -.92, 2.90), (0, -.87, 2.50), (0, -.73, 2.12)], [(.44, .14), (.66, .24), (.68, .27), (.64, .24), (.42, .14)], (0, -1, 0), SHADY)
    # long hair on flanks and hips, two rows; the rest of the coat lies smooth
    B.pelt(clay, "Body", (((0, .26, 2.30), 1.26, .98), ((0, .16, 3.00), 1.42, 1.06)), 1.12, ((COAT, COAT), (COAT, SKY)), (0, .12, -1), n=8, reach=118)
    for tag, (s, e, w, down, palm) in ARMS.items():
        x = 1 if tag == "L" else -1
        s, e, w = (A(q, float) for q in (s, e, w))
        d = B.arm(clay, tag, s, e, w, (.86, .62, .70, .57), (SKY, COAT, SHADY))
        flow = X.unit((0, .55, -1) if d[2] < .3 else (.55 * x, .30, -1))
        side = X.unit(np.cross(d, flow))
        B.tuft(clay, "Fore" + tag, [e + d * .10 + side * q + flow * .30 for q in (-.42, -.14, .14, .42)], (flow * .42 + d * .16, flow * .96 + d * .10), -d, .23, (COAT, SKY), slim=(1, .60))
        paw_at_arm(clay, "Fore" + tag, w, x) if getattr(K, "VOXEL", 0) else B.hand(clay, "Fore" + tag, w, down, palm, x, 1.55, 5, .75, .82, (COAT, COAT, SHADY), NAIL, thumb=False, nail=1.12)
    for tag, x in (("L", 1), ("R", -1)):
        h, k, w = A((.95 * x, .25, 2.35)), A((1.35 * x, -.42, 1.45)), A((1.32 * x, .12, .72))
        B.limb(clay, tag, h, k, w, (.80, .57, .48), (SKY, COAT, SHADY))
        B.tuft(clay, "Leg" + tag, [k + (q, .42, .52) for q in (-.40, -.13, .13, .40)], ((0, .16, -.42), (0, .20, -.92)), (0, 1, .1), .22, (COAT, COAT), slim=(1, .60))
        B.foot(clay, "Shin" + tag, 1.40 * x, -.12, (-.50, -.25, 0, .25, .50), .125, SHADY, NAIL, wide=.66, long=1.32, high=1.30, hook=1.5)
    # ---- the ruff: a core of its own colour, three rounds of long locks, light at their ends
    if getattr(K, "VOXEL", 0):                              # a bull's neck that falls from the skull to the shoulders
        clay.tube("Mane", [f.at((0, .02, .02)), f.at((0, .36, -.10)), f.at((0, .74, -.42)), f.at((0, .82, -.86))], [(.74, .74), (.92, .84), (1.06, .80), (.96, .60)], (0, -.2, 1), COAT)
    else:
        clay.tube("Mane", [f.at((0, -.02, .02)), f.at((0, .30, -.10)), f.at((0, .70, -.34))], [(1.04, .98), (1.22, 1.10), (1.12, .84)], (0, -.2, 1), COAT)
    down = (0, .72, -.70)
    ring = lambda n, a=0: np.arange(n) * 360 / n + a                                                            # noqa: E731
    clay.strands("Mane", f.at((0, .62, -.28)), 1.22, 1.02, range(-120, 121, 30), 1.45, .36, ((COAT, COAT, SKY),), back=down, thick=.09)
    clay.strands("Mane", f.at((0, .28, -.08)), 1.20, 1.10, ring(11, 16), 1.45, .33, ((COAT, SKY, RUFF),), back=down, thick=.09)
    clay.strands("Mane", f.at((0, -.06, .02)), 1.06, 1.02, [*range(28, 333, 26)], 1.15, .28, ((SKY, RUFF, RUFF),), back=down, thick=.09, curl=((.72, .10, .42), (.30, .30, .34), (.02, .46, .26)))
    clay.tube("Tail", [(0, .96, 2.26), (0, 1.42, 2.24), (0, 1.74, 2.04)], [(.26, .24), (.30, .28), (.14, .14)], (0, .3, 1), COAT)
    clay.strands("Tail", (0, 1.20, 2.26), .24, .24, ring(6), .92, .24, ((COAT, SKY),), back=(0, .92, -.38), curl=((.45, .0, .52), (-.15, .10, .48)), thick=.08, slim=(1, .60))


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _s12_zodiac as Z
    K.spark(b, b.eye, b.look, .040)                         # armour, mantle and star are the carved ones
    f = b.head
    out = f.R @ A((0, -.62, .78))
    b.solid("Head", [F.gem(f.at((0, -.52, .60)), out, 4, .56, .24, .11)], Z.tone((120, 176, 232), (255, 255, 255), .6))       # the star on its brow
    b.solid("HeadGlow", [F.gem(f.at((0, -.55, .635)), out, 4, .40, .13, .15)], GLOW)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
