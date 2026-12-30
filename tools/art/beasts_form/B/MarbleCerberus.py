"""MarbleCerberus, version B "all blocks": the hound with three heads that guards the gate, hewn from marble. Three heads of one breed and three tempers: the middle one roars
with teeth of gold, the left one snarls low, the right one howls and has a torn ear. Broad slabs instead of fur; where the stone has burst, fire shines out of it between seams of gold.
The fire stands as a mane of tongues on each neck and along its spine; its tail is a snake of stone rings. Finely cut are only its things: the plate on its brow, collars, chains,
cuffs and the pieces of the temple.
    python tools/art/turn.py tools/art/beasts_form/B/MarbleCerberus.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _hunters as U  # noqa: E402
from _blocks import A, F, X, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "MarbleCerberus", "slit", 1.0, 1.0, 3.6, .12
FACE = 7.4
CLOSE = [("HeadL", 4.2, 6, 34), ("HeadR", 4.2, 2, -34), ("Head", 4.4, 4, 0), ("Body", 7.6, 16, 145), ("ShinFL", 4.6, 12, 50), ("Tail", 5.4, 12, 60), ("Body", 7.0, 6, 0)]
POSE = {"LegFL": (28, 0, 0), "ShinFL": (-20, 0, 0), "LegFR": (-26, 0, 0), "LegHL": (-24, 0, 0), "ShinHL": (18, 0, 0), "LegHR": (24, 0, 0), "Head": (10, 0, 14), "HeadL": (-10, 0, 10), "HeadR": (12, 0, -8),
        "Jaw": (-14, 0, 0), "JawL": (12, 0, 0), "Tail": (0, 0, 18)}
SHADE = .75
STONE = K.fur((232, 233, 243), (206, 209, 227), (152, 160, 202), (90, 102, 158))
LIGHT, COAT, LOW = STONE(.50), STONE(.10), STONE(-.28)
NAVY = ((66, 92, 176), (46, 66, 144), (28, 40, 100))
DEEP = ((36, 48, 112), (26, 34, 88), (18, 24, 64))
PIT = ((20, 26, 64), (16, 20, 50), (12, 14, 38))
IVORY = ((255, 253, 246), (250, 246, 234), (208, 204, 206))
GOLDEN = ((255, 222, 110), (246, 182, 50), (184, 112, 30))
SHINE = ((84, 190, 255),) * 3
FIRE = [((236, 253, 255), (196, 240, 255), (130, 204, 250)), ((150, 226, 255), (104, 202, 255), (62, 156, 238)), ((78, 168, 255), (48, 138, 252), (30, 98, 212)), ((56, 100, 232), (36, 72, 210), (22, 46, 162))]
METAL = ((168, 98, 26), (246, 178, 48), (255, 230, 134))
T = dict(light=LIGHT, coat=COAT, shade=LOW, dark=DEEP, nose=NAVY, pit=PIT, gum=((48, 72, 156), (36, 54, 126), (24, 36, 88)), tongue=SHINE, tooth=IVORY, glow=True)
HINGE = A((0, -.30, -.22))
# part, its mark, place, size, turn, how far the jaw hangs open, the names of its eyes (the carved builder has the same)
THREE = (("Head", "", (0, -2.62, 5.30), 1.26, (7, 0, 0), 33, ("L", "R")), ("HeadL", "L", (1.98, -2.42, 4.55), 1.10, (13, 0, 34), 16, ("L2", "R2")), ("HeadR", "R", (-1.98, -2.40, 4.62), 1.10, (-20, 0, -34), 29, ("L3", "R3")))
NECKS = ([(0, -.95, 3.60), (0, -1.50, 4.20), (0, -2.02, 4.72), (0, -2.46, 5.12)], [(.70, -.95, 3.50), (1.14, -1.38, 3.82), (1.54, -1.82, 4.12), (1.86, -2.20, 4.42)])
LEG = 1.42
LEGS = {"FL": ((1.36, -1.30, 3.05), (1.62, -1.25, 1.78), (1.62, -1.55, .92), (1.66, -1.80)), "FR": ((-1.36, -1.30, 3.05), (-1.62, -.85, 1.74), (-1.60, -1.00, .92), (-1.64, -1.20)),
        "HL": ((.92, 1.90, 3.15), (1.22, 1.32, 1.88), (1.20, 2.46, 1.12), (1.22, 2.22)), "HR": ((-.92, 1.90, 3.15), (-1.22, 1.52, 1.86), (-1.20, 2.74, 1.14), (-1.22, 2.52))}
KEEP = ("Ruins", "Ruins2")                                  # the floating pieces of the temple are fine work already
TAIL = F.curve([(0, 2.35, 3.30), (.05, 3.20, 3.10), (.30, 4.00, 3.70), (.20, 4.05, 4.85), (-.15, 3.30, 5.45), (-.10, 2.75, 6.15), (0, 2.35, 6.55)], 8)


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Lid", *KEEP)):
            empty(p)
    b.three = [U.heads(b, clay, part, at, k, HINGE, gape, (.41, -.75, .25), (.52, -.84, .14), LOW[1], rot, tags) for part, _, at, k, rot, gape, tags in THREE]


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay, i):
    (h, j), (part, mark, *_) = b.three[i], THREE[i]
    main = i == 0
    U.face(h, j, dict(T, tooth=GOLDEN) if main else T, "snout", w=1.16, high=1.06, long=.985, teeth=4 if main else 3)
    U.eyes(h, COAT, DEEP, DEEP, PIT, s=.74)
    # the brows of a statue: they run back over the temples like short horns
    U.brow(h, LIGHT, ((.03, -1.10, .335), (.22, -.88, .46), (.52, -.46, .635), (.86, .10, .86)), .135, .090, ends=(.38, 1, .90, .30))
    ears = ("Ear" + mark + "L", "Ear" + mark + "R")
    ear = ((.42, .10, .46), (.92, .62, 1.30), (.30, -.80, .45), (COAT, NAVY))
    if mark == "R":
        U.ear_point(h, ears[0], *ear, w=.215, twin=False)
        U.ear_point(h.half, ears[1], *ear, w=.215, twin=False, cut=.55)
    else:
        U.ear_point(h, ears, *ear, w=.215)
    # a crack with fire in it: through the brow of the middle head, over the forehead of the others
    line, w = ([(-.44, -.22, .715), (-.33, -.52, .672), (-.31, -.70, .590), (-.27, -.90, .50)], .036) if main else ([(-.16, .22, .675), (-.10, -.06, .690), (-.11, -.26, .670), (-.05, -.52, .580)], .032)
    U.stroke(h, line, w * 2.1, (0, -.3, 1), DEEP, ends=(.45, .35), thick=.030)
    U.stroke(h, line, w, (0, -.3, 1), SHINE, part=part + "Glow", ends=(.45, .35), thick=.030, lift=.030)
    # ---- the fire on its neck: tongues in two rows, one in three is all light
    mane = "Mane" + mark
    h.tube([(0, .14, .10), (0, .52, .10), (0, .98, .02), (0, 1.24, -.02)], [(.50, .50), (.60, .58), (.52, .48), (.30, .28)], (0, 0, 1), [FIRE[3], FIRE[2], FIRE[2]], part=mane)
    for y, r, angles, long in ((.18, .56, range(-112, 113, 28), 1.20), (.66, .52, range(-84, 85, 42), 1.32)):
        for n, a in enumerate(np.radians(list(angles))):
            o = A((np.sin(a), 0, np.cos(a)))
            glow = n % 3 == 1
            U.flame(lambda q, u, w, t, tones, slim: h.lock(q, u, w, t, (SHINE,) if glow else tones, slim=slim, part=mane + ("Glow" if glow else "")), o * r + (0, y, .06), o * .50 + (0, 1, .10),      # noqa: B023
                    (0, 0, .7 if abs(a) > .3 else .0), long * (1 + .12 * np.sin(n * 2.3 + y * 5)), .23 if glow else .32, FIRE[n % 2:], X.unit(np.cross((0, 1.0, 0), o)), thick=.10)


def body(clay):
    top = (LIGHT, COAT, COAT, COAT, LOW, LOW)
    if getattr(K, "VOXEL", 0):                              # in the look of the game: one clean closed trunk, its rows stand in _bare_dogs.py; the points of the muscles had stood out of the necks
        import _bare_dogs
        _bare_dogs.trunk(clay, PID, COAT)
    else:
        U.trunk(clay, ((-1.86, 3.18, 1.16, .92, .30, 0, top), (-1.32, 3.14, 1.62, 1.18, .32, 0, top), (-.68, 3.16, 1.60, 1.16, .33, 2, top), (-.04, 3.20, 1.36, 1.00, .33, 5, top), (.60, 3.26, 1.12, .82, .33, 5, top),
                       (1.24, 3.28, 1.02, .74, .32, 0, top), (1.86, 3.26, 1.12, .82, .32, 0, top), (2.44, 3.18, .84, .66, .27, -8, top)))
        # three pairs of muscles: the breast, the shoulder, the hind quarters
        U.muscle(clay, "Body", [(.30, -2.02, 3.74), (.66, -2.10, 3.30), (.70, -2.02, 2.80), (.44, -1.80, 2.34)], .48, .24, (.25, -1, .1), COAT)
        U.muscle(clay, "Body", [(.84, -1.76, 3.86), (1.16, -1.10, 4.02), (1.12, -.40, 3.86), (.92, .20, 3.64)], .40, .24, (.6, 0, 1), LIGHT)
        U.muscle(clay, "Body", [(.76, 1.10, 3.66), (.86, 1.70, 3.80), (.74, 2.24, 3.66), (.46, 2.60, 3.30)], .40, .22, (.6, .1, 1), LIGHT)
    U.tail(clay, "Body", NECKS[0], (.96, .90, .78, .50) if getattr(K, "VOXEL", 0) else (.96, .90, .82, .74), COAT)
    for s in (1, -1):
        U.tail(clay, "Body", [A(q) * (s, 1, 1) for q in NECKS[1]], (.86, .80, .68, .44) if getattr(K, "VOXEL", 0) else (.86, .80, .72, .64), COAT)
    # ---- fire along the spine
    for i, y in enumerate((-.35, .50, 1.30, 2.10)):
        z, long = (4.02, 3.92, 3.84, 3.86)[i], (1.35, 1.20, 1.30, 1.05)[i]
        for x, k, glow in ((0, 1, i % 2 == 0), (.26, .78, False), (-.26, .78, i % 2 == 1)):
            U.flame(lambda q, u, w, t, tones, slim: clay.lock("FireGlow" if glow else "Fire", q, u, w, t, (SHINE,) if glow else tones, slim=slim), (x, y, z - .30 * abs(x)), (x * .9, 1, .30 - .2 * abs(x)), (0, 0, .5), long * k, .32 * k, FIRE[i % 2:], (1.0, 0, 0), thick=.10)       # noqa: B023


def wounds(clay):
    """where the stone has burst: one great wound in the breast, small ones beside it, on flank, shoulder and haunch. Each lies whole on the stone; laid last"""
    for i, (x, z, r) in enumerate(((0, 2.98, .40), (.72, 3.10, .17), (-.68, 2.72, .15))):
        U.wound(clay, "Body", clay.hit("Body", (x, 0, z), (0, -1, 0)), (0, -1, .02), r, i + 3, GOLDEN, SHINE)
    for s in (1, -1):
        for i, (y, z, r) in enumerate(((.02, 3.36, .19), (.50, 3.22, .13))):
            U.wound(clay, "Body", clay.hit("Body", (0, y, z), (s, 0, 0)), (s, 0, .12), r, i + 7, GOLDEN, SHINE)
    for tag, (h, k, *_) in LEGS.items():
        s, h, k = 1 if tag[1] == "L" else -1, A(h), A(k)
        m = h * .62 + k * .38 if tag[0] == "F" else h * .74 + k * .26
        U.wound(clay, "Leg" + tag, clay.hit("Leg" + tag, m * (0, 1, 1), (s, 0, 0)), (s, 0, .04), .25, len(tag) + 9 + s, GOLDEN, SHINE)


def tail(clay):
    """a snake of stone rings with the fire between them"""
    r = np.interp(np.arange(9), [0, 3, 8], [.44, .36, .25])
    U.tail(clay, "TailGlow", TAIL, r * .74, SHINE, up=(1, 0, 0), flat=1)
    for i in range(8):
        a, z = TAIL[i], TAIL[i + 1]
        q = lambda t: a + (z - a) * t                                                                           # noqa: E731, B023
        clay.tube("Tail", [q(.05), q(.20), q(.70), q(.86)], [(r[i] * k,) * 2 for k in (.86, 1.02, .98, .82)], (1, 0, 0), GOLDEN if i in (2, 5) else COAT)
    h = U.Head(clay, "Tail", TAIL[-1], (22, 0, 0), k=.62)
    j = U.Head(clay, "Tail", h.at((0, .1, -.2)) - h.R @ K.turn((30, 0, 0)) @ A((0, .1, -.2)) * .62, R=h.R @ K.turn((30, 0, 0)), k=.62)
    h.form([(.44, -.14, .30, .34, .26, .09), (.06, -.18, .38, .48, .36, .13), (-.40, -.16, .36, .42, .28, .11), (-.84, -.13, .22, .28, .17, .07), (-1.30, -.11, .13, .20, .12, .05), (-1.44, -.07, .08, .14, .09, .03)], COAT)
    j.form([(.10, -.34, -.18, .30, .28, .05), (-.60, -.33, -.19, .25, .24, .05), (-1.20, -.28, -.19, .15, .14, .03)], LOW)
    U.brow(h, LIGHT, ((.06, -.98, .20), (.24, -.70, .30), (.44, -.30, .42), (.52, .10, .46)), .12, .08)
    h.add((.385, -.50, .20), (.06, .15, .07), (0, 0, 14), SHINE, twin=True, part="TailGlow", bev=0)
    h.lock([(.15, -1.26, -.04), (.16, -1.34, -.28), (.15, -1.26, -.50)], (0, -1, 0), .07, .07, (GOLDEN,), slim=(1, .5), twin=True)
    h.tube([(.26, .30, .12), (.70, .52, .16), (1.12, .78, .06), (1.10, 1.00, -.34)], [(.20, .07), (.34, .07), (.30, .06), (.10, .05)], (.35, -1, .1), GOLDEN, twin=True)                # its hood


def sculpt(b, clay):
    U.plain_eyes(b, floor=False)
    for i in range(3):
        head(b, clay, i)
    body(clay)
    tail(clay)
    U.legs(clay, LEGS, (LIGHT, COAT, COAT, LOW, (LOW, LIGHT)), LEG, GOLDEN, None, toes=(-.45, -.15, .15, .45), w=.138, wide=.56, long=1.18, high=1.25, hook=2.0)
    if not getattr(K, "VOXEL", 0):                          # in the look of the game _fix_cats.py lays them on: the steps had eaten them
        wounds(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    main = b.three[0][0]
    U.spark(b, main)
    gold = [(0, (168, 94, 22)), (.5, (248, 184, 46)), (1, (255, 232, 130))]
    dark = [(0, (24, 34, 90)), (1, (70, 96, 180))]
    plate, gem = G.split(G.place(G.brow(.50, gold, dark, light=SHINE[0]), main.at((0, -.44, .735)), main.R @ A((0, -1, 1.0)), main.R @ A((0, 1.0, 1)), 1.26), SHINE[0])
    put("Head", plate)
    put("HeadGlow", gem)
    # ---- a collar on every neck, the chain that held it at the gate, torn on its left side
    steps, cols = U.RIMS, U.rims(METAL, NAVY)
    for mid, axis, r in (((0, -1.86, 4.56), (0, -.52, .50), .80), ((1.42, -1.70, 4.04), (.40, -.44, .30), .71), ((-1.42, -1.70, 4.04), (-.40, -.44, .30), .71)):
        m, d = A(mid), X.unit(axis) * .21
        put("Body", K.sleeve(m - d, m + d, (0, 0, 1), r, r * .92, cols, steps, cut=.5))
    X.LEAN[0] = 2                                           # links with eight corners
    put("Body", X.chain([(-1.34, -2.50, 3.80), (-.75, -2.62, 3.56), (0, -2.66, 3.66), (.75, -2.62, 3.56), (1.34, -2.50, 3.80)], .56, .36, .07, "gold"))
    put("Chain", X.chain([(2.02, -2.02, 3.62), (2.25, -2.12, 3.0), (2.22, -2.04, 2.3), (2.36, -2.1, 1.75)], .52, .34, .07, "gold"))
    X.LEAN[0] = 0
    # ---- cuffs: night and gold before, plain gold behind
    for tag, places in LEGS.items():
        if tag[0] == "F":
            U.band(b, tag, places, .52, .24, LEG, cols, steps)
        else:
            U.band(b, tag, places, .78, .15, LEG, [METAL[0], METAL[1], METAL[2], METAL[0]], ((0, -.16), (0, .09), (1, .09), (1, -.16)))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
