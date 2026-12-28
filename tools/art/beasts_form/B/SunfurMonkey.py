"""SunfurMonkey, version B: the king who stole a piece of the sun. An ape that has just landed: one fist in the ground, one hand flung out, the tail holds the staff high; a bare blue
breast and face in a coat of gold, a mane like a corona. Finely cut are its things: circlet, the disc of the sun, shoulder plates, bracers, belt and apron, the medal, earrings, staff.
    python tools/art/turn.py tools/art/beasts_form/B/SunfurMonkey.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _brutes as B  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "SunfurMonkey", "round", 1.0, 1.0, 3.4, .12
FACE = 5.4
CLOSE = [("ForeR", 5.0, 10, 40), ("Body", 6.4, 2, 0), ("ForeL", 5.0, 6, 10), ("ShinL", 4.6, 14, 35), ("Tail", 8.0, 14, 140)]
POSE = {"LegL": (18, 0, 0), "ShinL": (-12, 0, 0), "LegR": (-16, 0, 0), "ArmL": (-20, 0, 0), "ForeL": (-14, 0, 0), "ArmR": (18, 0, 0), "Head": (6, 0, 18), "Jaw": (-14, 0, 0), "Tail": (0, 0, 10)}
SHADE = .75
FUR = K.fur((255, 224, 116), (252, 176, 54), (214, 114, 32), (152, 62, 24))
BRIGHT, COAT, RUST = FUR(.55), FUR(.12), FUR(-.42)
HIDE = K.fur((168, 212, 255), (84, 148, 246), (44, 92, 198), (24, 48, 128))
PALE, SKIN, DEEP = HIDE(.50), HIDE(.08), HIDE(-.45)
NOSE = ((60, 90, 176), (40, 62, 142), (24, 38, 98))
PIT = ((22, 28, 72), (14, 18, 54), (10, 12, 36))
GUM = ((178, 52, 80), (150, 34, 60), (100, 22, 44))
TONGUE = ((255, 150, 156), (255, 120, 130), (204, 78, 94))
STRIPE = ((255, 236, 150), (255, 210, 90), (224, 154, 46))
NAIL = (((110, 104, 128), (70, 76, 124), (40, 50, 96)), ((255, 236, 160), (246, 208, 110), (196, 146, 66)))
GLOW, ROYAL = (255, 228, 120), ((20, 28, 92), (40, 70, 178), (96, 146, 244))


def prepare(b, clay):
    B.shed(b, ("Halo", "Suns", "Staff", "BodyGlow", "ArmLGlow", "ArmRGlow", "ForeLGlow", "ForeRGlow"), ("Body", "Arm", "Fore", "Shin", "Ear"))
    hair = lambda mid, col: col[1] < .72 * col[0] and col[2] < .42 * col[0]                                     # noqa: E731
    for n in ("Body", "ArmL", "ArmR", "ForeL", "ForeR"):
        X.drop(b, n, hair)
    for tag in "LR":
        X.drop(b, "Ear" + tag, lambda mid, col: col[2] > col[0])
        X.drop(b, "Shin" + tag, lambda mid, col: mid[2] < .45)
    X.drop(b, "ForeL", lambda mid, col: (mid - A((3.65, -.95, 2.95))) @ X.unit((.62, -.62, -.12)) > .2)         # the old hands
    X.drop(b, "ForeR", lambda mid, col: (mid - A((-2.0, -2.15, 1.18))) @ X.unit((.10, -.28, -1)) > .1)
    way = X.unit((-1.0, -.10, .62))                         # the wood of the staff ends in the plane of its innermost golden rings: they move out a little
    for e, t in ((-1, .1925), (1, .8075)):
        X.shift(b, "Staff", lambda mid, col: abs((mid - A((1.05, 2.72, 6.62))) @ way / 7.2 + 2.9 / 7.2 - t) < .008, way * .015 * e)        # noqa: B023
    B.face(b, clay, (0, -1.68, 5.00), 1.42, 4, (0, -.18, -.28), 30, (.36, -.80, .20), (.36, -.93, .06), NOSE[1], .32, .20)


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, SKIN, rows=B.APE["skull"])
    K.cheeks(f, SKIN, rows=B.APE["cheek"])
    K.lips(f, PALE, rows=B.APE["lip"], long=1.04)
    K.jaw(j, SKIN, rows=B.APE["jaw"], wide=.92, high=.98)
    f.add((0, -.56, -.235), (.40, .34, .02), tone=GUM, bev=0)
    j.add((0, -.58, -.292), (.40, .38, .03), tone=GUM, bev=0)
    K.brow(f, PALE, ((.02, -.96, .33), (.24, -.90, .42), (.54, -.70, .54), (.80, -.36, .58)), .14, .11)
    B.eyes(b, clay, SKIN, DEEP, NOSE, PIT, GLOW, -17, -15, .90)
    B.tube(f, [(0, -.88, .22), (0, -1.00, .07), (0, -1.00, -.06)], [(.08, .05), (.20, .10), (.13, .06)], (0, -1, .1), NOSE)
    B.nostrils(f, .105, .030, .050, .034, PIT, 10)
    for i in range(3):                                      # stripes of the sun down both cheeks
        B.tube(f, [(.60 + .05 * i, -.64 + .17 * i, .04), (.655 + .045 * i, -.62 + .17 * i, -.10), (.645 + .05 * i, -.60 + .18 * i, -.25)], [(.030, .035), (.045, .04), (.012, .02)], (1, -.6, 0), STRIPE, twin=True)
    B.fang(f, [(.31, -.92, -.16), (.34, -1.02, -.46), (.31, -.97, -.80)], .092, "HeadFace", slim=(1, .60))
    B.teeth(f, (.085, -.98, -.17), (.20, -.96, -.17), 2, -.15, .056, "HeadFace")
    B.teeth(f, (.42, -.70, -.22), (.43, -.46, -.24), 2, -.14, .055, "HeadFace")
    B.fang(j, [(.28, -.90, -.34), (.30, -.96, -.10), (.28, -.90, .10)], .078, "JawFace", slim=(1, .60))
    B.teeth(j, (.075, -.96, -.32), (.175, -.95, -.32), 2, .14, .050, "JawFace")
    j.add((0, -.50, -.255), (.22, .34, .055), (-5, 0, 0), TONGUE, part="JawFace", bev=.045)
    for y, z, n, tones in ((-.98, -.50, 5, (COAT, BRIGHT)),):        # the beard, shortest in the middle: there the medal hangs before it
        for i in range(n):
            x = (i - (n - 1) / 2) * .19
            p, q = j.at((x, y + .3 * x * x, z + .04)), .46 + .50 * abs(x)
            clay.lock("Jaw", [p, p + (x * .10, -.12, -q * .5), p + (0, -.10, -q)], (.35 * x, -1, 0), .175, .08, tones, slim=(1, .58))
    # ears stand out of the mane
    for y, k, tone in ((-.02, 1.0, SKIN), (-.10, .58, PALE)):
        B.tube(f, [(.62 + .06 * (k < 1), y, .02), (.86, y, .06), (1.06 - .05 * (k < 1), y, .08)], [(.16 * k, .10), (.25 * k, .11), (.15 * k, .08)], (0, -1, 0), tone, part="EarL", twin=True)


def mane(b, clay):
    """a corona: rounds of long broad locks that stand off the face and blow back, the outer rounds redder"""
    f = b.head
    clay.tube("Mane", [f.at((0, -.10, .10)), f.at((0, .18, .10)), f.at((0, .62, .08)), f.at((0, 1.02, .0))], [(1.14, 1.14), (1.40, 1.40), (1.38, 1.36), (1.00, .94)], (0, 0, 1), FUR(-.10))
    ring = lambda n, a=0: np.arange(n) * 360 / n + a                                                            # noqa: E731
    RED = (FUR(-.16), FUR(-.06), COAT)
    clay.strands("Mane", f.at((0, .92, .02)), 1.14, 1.10, ring(9, 20), 1.55, .46, (RED,), thick=.11, curl=((.50, .0, .40), (.20, .14, .34), (.0, .20, .26)))
    clay.strands("Mane", f.at((0, .44, .06)), 1.40, 1.38, ring(12), 1.78, .44, ((FUR(-.06), COAT, FUR(.30)),), thick=.11, curl=((.95, .0, .40), (.45, .10, .34), (.10, .16, .26)))
    clay.strands("Mane", f.at((0, .02, .08)), 1.24, 1.24, [q for q in ring(12, 15) if abs(q - 180) > 30], 1.55, .40, ((COAT, FUR(.35), BRIGHT),), thick=.11, curl=((1.7, .0, .40), (.75, .06, .34), (.20, .12, .26)))


def sculpt(b, clay):
    head(b, clay)
    mane(b, clay)
    B.trunk(clay, ((2.10, 1.86, .62, .52, .16), (1.72, 2.04, .94, .74, .26), (1.22, 2.28, 1.08, .84, .32), (.56, 2.74, 1.10, .86, .36), (-.10, 3.30, 1.36, 1.00, .38), (-.66, 3.86, 1.40, .98, .34), (-1.20, 4.44, .96, .78, .28)),
            (SKIN, SKIN, COAT, COAT, COAT, COAT))
    B.breast(clay, (0, -1.36, 3.28), 38, PALE, 1.30)
    B.belly(clay, (0, -.92, 2.72), (0, .30, 1.72), .56, PALE, .14)
    B.pelt(clay, "Body", (((0, 1.62, 2.12), 1.06, .82), ((0, .92, 2.56), 1.18, .92), ((0, .16, 3.16), 1.36, 1.04), ((0, -.52, 3.82), 1.50, 1.06)), 1.42, ((COAT, BRIGHT), (COAT, COAT)), (0, .86, -.52), n=8, reach=104, thick=.10)
    tones = (BRIGHT, COAT, RUST)
    for tag, x, el, wr in (("L", 1, (2.75, .05, 3.75), (3.65, -.95, 2.95)), ("R", -1, (-2.30, -1.10, 2.55), (-2.0, -2.15, 1.18))):
        s, e, w = A((1.42 * x, -.75, 4.10)), A(el), A(wr)
        d, u = B.arm(clay, tag, s, e, w, (.80, .56, .60, .43), tones, (COAT, COAT, SKIN), bare=False), X.unit(e - s)
        B.pelt(clay, "Arm" + tag, ((s + (e - s) * .30, .72, .72),), 1.20, ((COAT, BRIGHT),), u + (0, .12, -.05), n=8, lift=9)      # above it lies the shoulder plate
        B.pelt(clay, "Fore" + tag, ((e + (w - e) * .0, .60, .60),), 1.02, ((COAT, BRIGHT),), d + (0, .20, -.05), n=7, lift=10)
    B.hand(clay, "ForeL", (3.65, -.95, 2.95), (.62, -.62, -.12), (.10, -.30, -1), 1, 1.08, 4, .50, 1.0, (PALE, SKIN, DEEP), NAIL, nail=.90)
    B.fist(clay, "ForeR", (-2.0, -2.15, 1.18), (.10, -.28, -1), (.15, .95, -.25), -1, 1.02, (PALE, SKIN, DEEP))
    for tag, h, k, w, (fx, fy) in (("L", (.80, 1.25, 2.10), (2.05, .20, 2.25), (1.95, .95, .74), (2.05, .45)), ("R", (-.80, 1.25, 2.10), (-1.85, .15, 1.40), (-1.65, 1.62, .78), (-1.70, 1.55))):
        h, k, w = A(h), A(k), A(w)
        B.limb(clay, tag, h, k, w, (.66, .50, .35), tones, bare=False)
        d = X.unit(k - h)
        B.pelt(clay, "Leg" + tag, ((h * .62 + k * .38, .62, .62),), 1.0, ((COAT, BRIGHT),), d + (0, .20, -.30), n=7, lift=10)
        clay.tube("Shin" + tag, [w + (0, 0, .16), w + (0, .02, -.12), (fx, fy + .44, .36), (fx, fy + .34, .14)], [(.33, .33), (.36, .36), (.34, .34), (.34, .22)], (0, -1, .3), SKIN)
        B.foot(clay, "Shin" + tag, fx, fy + .06, (-.36, -.12, .12, .36), .120, SKIN, NAIL, wide=.52, long=1.30, high=1.0, hook=1.0, light=PALE)
    # the tail holds the staff: one long piece, a coil round the wood, a brush at its end
    path = F.curve([(0, 1.7, 2.1), (.10, 2.9, 1.75), (.9, 3.7, 2.3), (1.45, 3.55, 3.8), (1.05, 3.05, 5.2), (1.15, 2.75, 6.3)], 9)
    clay.tube("Tail", path, [(r, r) for r in np.linspace(.42, .24, 10)], (1, 0, .1), COAT)
    way, mid = X.unit((-1.0, -.10, .62)), A((1.05, 2.72, 6.62))
    side = X.unit(np.cross(way, (0, 1, 0)))
    up = np.cross(side, way)
    coil = [mid + way * (-.55 + .11 * i) + (side * np.cos(a) + up * np.sin(a)) * .36 for i, a in enumerate(np.linspace(-1.2, 2 * np.pi * 1.6, 12))]
    clay.tube("Tail", [path[-1], *coil], [(.24, .24), *[(r, r) for r in np.linspace(.22, .13, 12)]], way, COAT, n=8)
    e = coil[-1]
    clay.strands("Tail", e - (0, 0, .05), .14, .14, np.arange(6) * 60, 1.55, .26, ((COAT, COAT, BRIGHT),), back=(.45, .02, .9), thick=.09, curl=((.55, .0, .40), (.10, .0, .34), (-.30, .0, .26)))


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    f = b.head
    K.spark(b, b.eye, b.look, .040)                         # sun, staff, plates, bracers and belt are the carved ones
    royal = [(0, (20, 28, 84)), (.5, (38, 66, 170)), (1, (92, 140, 240))]
    crest, gem = G.split(G.place(G.brow(.60 * f.k, G.GOLD, royal, light=GLOW), f.at((0, -.72, .64)), f.R @ A((0, -.86, .50)), f.R @ A((0, .50, .86))), GLOW)
    put("Head", crest)
    put("HeadGlow", gem)
    # ---- the medal: eight rays under a stone, on a chain round the neck; it hangs before the beard
    on = lambda x, z, o=.05: clay.hit("Body", (x, 0, z), (0, -1, 0)) + (0, -o, 0)                                # noqa: E731
    c = A((0, -2.98, 2.92))
    for i in range(8):
        a = np.pi * (i + .5) / 4
        d = A((np.sin(a), -.25 * np.cos(a), np.cos(a)))
        put("Body", X.scale(c + d * .16 + (0, -.012 * (i % 4), 0), (0, -1, -.2), d, .42 if i % 2 else .34, .13, "gold", .06))
    set_, stone = X.jewel(c + (0, -.05, 0), (0, -1, -.2), .22, GLOW, "gold", 8)
    put("Body", set_)
    put("BodyGlow", stone)
    X.LEAN[0] = 2
    for s in (1, -1):
        put("Body", X.chain([c + (.20 * s, 0, .16), (.62 * s, -2.62, 3.34), on(.92 * s, 3.70), on(1.04 * s, 4.04)], .40, .24, .05, "gold"))
    X.LEAN[0] = 0


if __name__ == "__main__":
    K.main(sys.modules[__name__])
