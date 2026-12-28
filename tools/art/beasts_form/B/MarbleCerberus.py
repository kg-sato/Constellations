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
LIGHT, COAT, LOW, DUSK = STONE(.45), STONE(.08), STONE(-.32), STONE(-.72)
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
    b.three = [U.heads(b, clay, part, at, k, HINGE, gape, (.42, -.74, .25), (.52, -.84, .16), LOW[1], rot, tags) for part, _, at, k, rot, gape, tags in THREE]


# ------------------------------------------------------------------------------------------------ the animal

def flame(put, p, d, up, long, wide, hot, side):
    """a tongue of fire of three bars that bends upwards; hot = where in the row of colours it begins, side = across it"""
    d, up = X.unit(d), A(up, float)
    q = [A(p, float)]
    for lift, share in ((.05, .42), (.30, .34), (.62, .30)):
        q.append(q[-1] + X.unit(d + up * lift) * long * share)
    put(q, np.cross(d, side), wide, .085, [FIRE[min(hot + i, 3)] for i in range(3)], slim=(.92, 1, .52))


def head(b, clay, i):
    (h, j), (part, mark, *_) = b.three[i], THREE[i]
    main = i == 0
    U.dog_face(h, j, dict(T, tooth=GOLDEN) if main else T, w=1.08, long=.90, folds=2 if main else 1, bev=.022 if main else 0, teeth=3)
    U.eyes(h, COAT, LOW, DEEP, PIT, s=.74)
    # brows of a statue: two sharp slabs that run back over the temples like short horns
    h.bar((.12, -.96, .36), (.70, -.36, .58), (.1, -.5, 1), .085, .080, LIGHT, twin=True, bev=.022)
    h.bar((.24, -.72, .52), (.86, -.02, .82), (.1, -.4, 1), .115, .070, COAT, twin=True, bev=.022 if main else 0)
    # the lips hang heavy behind the fangs; a plate of stone on the cheek
    h.add((.355, -1.12, -.14), (.055, .20, .15), (6, 0, -6), COAT, twin=True, bev=.04 if main else 0)
    h.bar((.64, -.36, -.12), (.80, .10, -.02), (1, -.3, .1), .15, .06, LIGHT, twin=True, bev=0)
    ears = ("Ear" + mark + "L", "Ear" + mark + "R")
    ear = ((.42, .08, .46), (.96, .60, 1.28), (.30, -.80, .45), (COAT, LIGHT, NAVY))
    if mark == "R":
        U.ear_point(h, ears[0], *ear, w=.20, twin=False)
        U.ear_point(h.half, ears[1], *ear, w=.20, twin=False, cut=.55)
    else:
        U.ear_point(h, ears, *ear, w=.20)
    # a crack with fire in it: through the brow of the middle head, over the cheek of the others
    for a, z, w in (((-.40, -.26, .70), (-.32, -.62, .635), .036), ((-.33, -.58, .64), (-.29, -.92, .475), .028)) if main else (((-.17, .10, .67), (-.10, -.22, .675), .034), ((-.12, -.18, .68), (-.07, -.50, .60), .026)):
        h.bar(a, z, (0, -.3, 1), w * 2.0, .030, DEEP, bev=0)
        h.bar(a, z, (0, -.3, 1), w, .030, SHINE, part=part + "Glow", bev=0, lift=.014)
    # ---- the fire on its neck: tongues in two rows, one in three is all light
    mane = "Mane" + mark
    h.add((0, .42, .04), (.56, .36, .50), tone=NAVY, part=mane, bev=0)
    h.add((0, .86, -.02), (.44, .30, .42), tone=NAVY, part=mane, bev=0)
    for y, r, angles, long in ((.22, .56, range(-112, 113, 28), 1.00), (.66, .50, range(-84, 85, 42 if main else 56), 1.12 if main else 1.30)):
        for n, a in enumerate(np.radians(list(angles))):
            o = A((np.sin(a), 0, np.cos(a)))
            glow = n % 3 == 1
            flame(lambda q, u, w, t, tones, slim: h.lock(q, u, w, t, (SHINE,) if glow else tones, slim=slim, part=mane + ("Glow" if glow else "")), o * r + (0, y, .06), o * .50 + (0, 1, .10), (0, 0, .8),      # noqa: B023
                  long * (1 + .16 * np.sin(n * 2.3 + y * 5)), .20 if glow else .29, n % 2, X.unit(np.cross((0, 1.0, 0), o)))


def wound(clay, part, p, out, r, seed):
    """a place where the stone has burst: a dark bed, two slabs of fire in it, a seam of five bars of gold round them"""
    out = X.unit(out)
    x = X.unit(np.cross((0, 0, 1.0), out))
    u = np.cross(out, x)
    dice = np.random.default_rng(seed)
    p = A(p, float)
    rim = [p + (x * np.cos(t) + u * np.sin(t)) * r * k for t, k in zip(np.arange(5) * 2 * np.pi / 5 + dice.uniform(-.22, .22, 5) + seed, dice.uniform(.88, 1.14, 5))]
    clay.bar(part, p - u * r * .8, p + u * r * .8, out, r * .80, .05, DEEP)
    for t in (0, 1):
        d = x * np.cos(t + seed) + u * np.sin(t + seed)
        clay.bar(part + "Glow", p - d * r * .70, p + d * r * .70, out, r * .52, .05 - .006 * t, SHINE, lift=.022 + .004 * t)
    for a, z in zip(rim, rim[1:] + rim[:1]):
        clay.bar(part, a, z, out, .040 + .05 * r, .075, GOLDEN, cut=(-.06, 1.06), lift=.01)


def body(clay):
    top, low = (COAT, LIGHT, COAT, COAT, LOW, DUSK), (LIGHT, COAT, COAT, LOW, LOW, DUSK)
    U.trunk(clay, ((-1.40, 3.14, 1.62, 1.18, .38, 0, top), (-.68, 3.16, 1.60, 1.16, .33, 2, low), (-.04, 3.20, 1.36, 1.00, .33, 5, top), (.60, 3.26, 1.12, .82, .33, 5, low),
                   (1.24, 3.28, 1.02, .74, .32, 0, top), (1.86, 3.26, 1.12, .82, .32, 0, low), (2.44, 3.18, .84, .66, .27, -8, top)), DUSK, thick=.18, bev=0)
    two = lambda c, h, rot=(0, 0, 0), tone=COAT, **k: clay.add("Body", c, h, rot, tone, twin=True, **k)          # noqa: E731
    clay.add("Body", (0, -2.14, 3.04), (.46, .20, .56), (4, 0, 0), COAT, bev=.06)
    two((.74, -2.02, 3.14), (.42, .24, .54), (8, 0, 16), LIGHT, bev=.08)                                         # the breast in two plates, shoulders, croup, ribs, the edge of the belly
    two((.50, -1.98, 2.46), (.38, .22, .22), (-24, 0, 12), COAT, bev=0)
    two((1.10, -1.05, 3.98), (.40, .72, .26), (4, 24, 0), LIGHT, bev=.07)
    two((.66, 1.92, 3.86), (.36, .60, .18), (-6, 20, 0), LIGHT, bev=.06)
    two((1.22, .10, 3.16), (.13, .30, .42), (12, 8, 0), LIGHT, bev=.05)
    two((1.02, .82, 3.12), (.13, .28, .36), (12, 6, 0), COAT, bev=0)
    two((.40, 2.62, 2.98), (.34, .16, .42), (8, 0, -14), LOW, bev=0)
    U.rope(clay, "Body", NECKS[0], (.92, .74), (COAT, LOW), bev=0)
    for s in (1, -1):
        U.rope(clay, "Body", [A(q) * (s, 1, 1) for q in NECKS[1]], (.82, .64), (LOW, COAT), bev=0)
    # ---- the fire: one great wound in the breast, small ones on the flank, a crack between them
    hit = lambda part, p, way: clay.hit(part, p, way)                                                            # noqa: E731
    for i, (p, r) in enumerate((((0, -1, 3.02), .44), ((.80, -1, 3.34), .19), ((-.72, -1, 2.86), .17))):
        wound(clay, "Body", hit("Body", p, (0, -1, 0)), (0, -1, .02), r, i + 3)
    for s in (1, -1):
        for i, (y, z, r) in enumerate(((.12, 3.40, .22), (1.22, 3.42, .16))):
            wound(clay, "Body", hit("Body", (0, y, z), (s, 0, 0)), (s, 0, .12), r, i + 7)
        line = [hit("Body", (0, y, z), (s, 0, 0)) + (.02 * s, 0, 0) for y, z in ((.36, 3.36), (.62, 3.27), (.84, 3.34), (1.08, 3.40))]
        for a, z in zip(line, line[1:]):
            clay.bar("Body", a, z, (s, 0, .1), .085, .045, DEEP, cut=(-.1, 1.1))
            clay.bar("BodyGlow", a, z, (s, 0, .1), .040, .045, SHINE, cut=(-.1, 1.1), lift=.018)
    # ---- fire along the spine
    for i, y in enumerate((-.35, .50, 1.30, 2.10)):
        z, long = (4.05, 3.94, 3.86, 3.80)[i], (1.35, 1.20, 1.30, 1.05)[i]
        for x, k, glow in ((0, 1, i % 2 == 0), (.26, .74, False), (-.26, .74, i % 2 == 1)):
            flame(lambda q, u, w, t, tones, slim: clay.lock("FireGlow" if glow else "Fire", q, u, w, t, (SHINE,) if glow else tones, slim=slim), (x, y, z), (x * .9, 1, .34), (0, 0, .7), long * k, .34 * k, i % 2, (1.0, 0, 0))       # noqa: B023


def tail(clay):
    """a snake of stone rings with the fire between them"""
    r = np.interp(np.arange(9), [0, 3, 8], [.44, .36, .25])
    for i in range(8):
        a, z = TAIL[i], TAIL[i + 1]
        gold = i in (2, 5)
        clay.bar("TailGlow", a, z, (1, 0, 0), r[i] * .70, r[i] * .70, SHINE, cut=(-.05, 1.05))
        clay.bar("Tail", a, z, (1, 0, 0), r[i] * 1.02, r[i] * .84, GOLDEN if gold else COAT, cut=(.05, .84), bev=.03)
        clay.bar("Tail", a, z, (1, 0, 0), r[i] * .84, r[i] * 1.02, GOLDEN if gold else LIGHT, cut=(.09, .80))
    h = U.Head(clay, "Tail", TAIL[-1], (22, 0, 0), k=.62)
    j = U.Head(clay, "Tail", h.at((0, .1, -.2)) - h.R @ K.turn((30, 0, 0)) @ A((0, .1, -.2)) * .62, R=h.R @ K.turn((30, 0, 0)), k=.62)
    h.add((0, -.10, .10), (.44, .52, .24), tone=COAT)
    h.add((0, -.90, .04), (.30, .50, .15), tone=COAT, bev=0)
    h.add((0, -.72, .24), (.20, .56, .07), (7, 0, 0), LIGHT)
    h.bar((.24, -1.02, .22), (.54, .12, .46), (.3, -.2, 1), .11, .07, LIGHT, twin=True, bev=0)
    h.add((.42, -.52, .20), (.06, .16, .07), (0, 0, 14), SHINE, twin=True, part="TailGlow", bev=0)
    j.add((0, -.52, -.26), (.28, .62, .08), tone=LOW)
    h.lock([(.17, -1.26, -.04), (.18, -1.34, -.28), (.17, -1.26, -.50)], (0, -1, 0), .07, .07, (GOLDEN,), slim=(1, .5), twin=True)
    for a, z, w in (((.34, .20, .10), (1.12, .60, .20), .20), ((.34, .44, -.18), (1.16, .84, -.22), .20), ((.30, .70, -.48), (.86, 1.02, -.60), .18)):       # its hood
        h.bar(a, z, (.35, -1, .1), w, .06, GOLDEN, twin=True, bev=0)


def sculpt(b, clay):
    U.plain_eyes(b, floor=False)
    for i in range(3):
        head(b, clay, i)
    body(clay)
    tail(clay)
    U.legs(clay, LEGS, (LIGHT, COAT, LOW, DUSK, (LOW, LIGHT)), LEG, GOLDEN, None, toes=(-.45, -.15, .15, .45), w=.138, plain=True, wide=.56, long=1.18, high=1.25, hook=2.0)
    for tag, (h, k, *_) in LEGS.items():
        s, h, k = 1 if tag[1] == "L" else -1, A(h), A(k)
        m = h * .62 + k * .38 if tag[0] == "F" else h * .74 + k * .26
        wound(clay, "Leg" + tag, clay.hit("Leg" + tag, m * (0, 1, 1), (s, 0, 0)), (s, 0, .04), .27, len(tag) + 9 + s)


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
    steps, cols = ((0, -.16), (0, .10), (.22, .06), (.78, .06), (1, .10), (1, -.16)), [METAL[0], METAL[2], NAVY[1], METAL[1], METAL[0], NAVY[2]]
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
