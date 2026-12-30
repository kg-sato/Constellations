"""RimeWolf, version B "all blocks": the hulking wolf of the winter, half as broad again as its kin, a hunchback with a heavy square head that it carries low. Coat of black slate; a mane of
stiff frozen locks, dark at the root and white with rime at the ends, icicles under it. Rime on brow and nose, three scars over the left eye, snow on its paws, splinters of ice that
grow out of haunch and elbow. Finely cut are only its things: the shackle that it tore loose with its frozen chain, the bracer of ice, two arrows that nobody came back for.
    python tools/art/turn.py tools/art/beasts_form/B/RimeWolf.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _hunters as U  # noqa: E402
from _blocks import A, X, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE = "RimeWolf", "slit", 1.0, 1.0, 3.0
FACE = 4.8
CLOSE = [("ShinFL", 3.8, 14, 50), ("Body", 6.0, 14, 145), ("Tail", 4.6, 12, 60)]
POSE = {"LegFL": (28, 0, 0), "ShinFL": (-20, 0, 0), "LegFR": (-26, 0, 0), "LegHL": (-24, 0, 0), "ShinHL": (18, 0, 0), "LegHR": (24, 0, 0), "Head": (-12, 0, 20), "Jaw": (-10, 0, 0), "Tail": (0, 0, 20)}
SHADE = .75
SLATE = K.fur((124, 142, 184), (68, 82, 122), (40, 50, 84), (24, 28, 54))
LIGHT, COAT, LOW = SLATE(.50), SLATE(.02), SLATE(-.28)
DARK = ((84, 100, 146), (58, 72, 112), (38, 46, 80))
FROST = ((160, 196, 236), (124, 166, 216), (84, 122, 176))
RIME = ((246, 252, 255), (222, 238, 254), (164, 196, 234))
ICE = [((96, 166, 236), (62, 130, 216), (36, 92, 176)), ((176, 226, 254), (136, 206, 250), (86, 156, 214)), RIME]
NOSE, PIT = ((62, 58, 96), (42, 38, 70), (26, 24, 48)), ((18, 18, 38), (14, 14, 30), (10, 10, 22))
FROSTED = ((110, 236, 255),) * 3
SCAR = ((255, 172, 184), (250, 136, 156), (196, 92, 116))
IRON = ((54, 60, 84), (124, 136, 168), (206, 218, 240))
T = dict(light=LIGHT, coat=COAT, nose=NOSE, pit=PIT, gum=((144, 44, 86), (114, 32, 68), (78, 22, 50)), tongue=((250, 118, 156), (230, 92, 136), (182, 60, 104)), tooth=((255, 255, 255), (244, 250, 255), (200, 212, 226)))
P = A((0, -3.04, 3.20))
LEG = 1.20
LEGS = {"FL": ((.90, -1.40, 2.74), (1.14, -1.38, 1.62), (1.10, -2.24, .80), (1.10, -2.74)), "FR": ((-.90, -1.40, 2.74), (-1.14, -.70, 1.60), (-1.08, -.86, .80), (-1.10, -1.12)),
        "HL": ((.76, 1.64, 2.76), (1.02, 1.02, 1.66), (.96, 2.24, 1.04), (1.00, 2.02)), "HR": ((-.76, 1.64, 2.76), (-1.02, .74, 1.66), (-.96, 1.70, 1.0), (-1.00, 1.42))}
SHARDS = ((1.75, -.75, 4.45, .95), (-1.75, -.55, 4.70, .85), (1.45, .55, 4.95, .70), (-1.40, .85, 4.60, .62), (.10, .35, 5.45, .78))


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Lid", "NeedlesGlow")):        # the lights on the splinters stay
            empty(p)
    b.head, b.jaw = U.heads(b, clay, "Head", P, 1.46, (0, -.32, -.2), 25, (.425, -.75, .245), (.50, -.85, .10), PIT[0], (5, 0, 0))


def head(b):
    h, j = b.head, b.jaw
    U.face(h, j, T, "snout", w=1.16, high=1.06, long=.975, teeth=4)
    U.eyes(h, COAT, PIT, PIT, PIT, s=.72, slant=-17)
    U.gleam(h, FROSTED, .30)
    U.brow(h, RIME, ((.04, -1.02, .345), (.22, -.84, .465), (.52, -.52, .605), (.78, -.14, .69)), .150, .095)
    U.stroke(h, [(0, -.62, .50), (0, -1.06, .37), (0, -1.44, .29)], .120, (0, -.25, 1), RIME)                    # rime down the nose
    for i, z in enumerate((.02, -.16)):                     # and in two strokes over the cheek
        U.stroke(h, [(.50, -.70 + .04 * i, z - .05), (.665, -.40, z), (.755, -.10, z + .02)], .046, (1, -.45, .10), ICE[1], True)
    for i, (x, z) in enumerate(((.30, .66), (.42, .69), (.54, .70))):                                         # three claws once met its left brow
        U.stroke(h, [(x + .015, -.62 + .125 * i, z), (x, -.75 + .125 * i, z), (x - .015, -.88 + .125 * i, z)], .032, (.10, -.45, 1), SCAR, ends=(.5, .5))
    j.coat((0, -.60, -.50), (0, 0, -1), (0, 1, -.1), 3, 1, .22, .46, (LOW,))
    j.add((0, -.36, -.13), (.17, .15, .05), tone=FROSTED, part="JawGlow", bev=0)                                # the frost that it breathes
    ear = ((.44, .14, .44), (.74, .82, 1.16), (.36, -.66, .60), (COAT, ICE[1]))
    U.ear_point(h, "EarL", *ear, w=.22, twin=False, cut=.78)
    U.ear_point(h.half, "EarR", *ear, w=.22, twin=False)


def mane(clay):
    """stiff frozen locks, each round over the roots of the next; the ends are white"""
    m = lambda y, z: P + (0, y, z)                                                                              # noqa: E731
    clay.tube("Mane", [m(-.24, .0), m(.12, .0), m(.72, .08), m(1.38, .18), m(1.98, .20), m(2.56, .12)], [(.72, .76), (1.02, 1.06), (1.20, 1.30), (1.22, 1.30), (1.02, .98), (.66, .60)], (0, 0, 1), DARK)
    stiff = ((.66, -.02, .40), (.26, .12, .34), (.06, .26, .28))
    far, near = ((DARK, FROST, RIME), (DARK, DARK, FROST)), ((DARK, FROST, RIME), (FROST, FROST, RIME))
    clay.strands("Mane", m(2.08, .16), .92, .90, range(-108, 109, 31), 1.35, .34, far, curl=stiff, thick=.09, slim=(1, .82, .36))
    clay.strands("Mane", m(1.42, .16), 1.18, 1.24, range(-144, 145, 32), 1.80, .38, far, curl=stiff, thick=.09, slim=(1, .82, .36))
    clay.strands("Mane", m(.74, .06), 1.20, 1.28, np.arange(11) * 360 / 11, 1.95, .39, near, curl=stiff, thick=.09, slim=(1, .82, .36))
    clay.strands("Mane", m(.10, .0), 1.02, 1.06, [0, *range(46, 315, 27)], 1.85, .34, near, curl=stiff, thick=.09, slim=(1, .82, .36))
    clay.strands("Mane", m(-.18, .0), .84, .86, [*range(64, 297, 29)], 1.25, .24, ((FROST, RIME),), curl=((.72, .06, .50), (.22, .18, .50)), thick=.08, slim=(1, .60))
    for x, y, z, long in ((0, -2.95, 2.20, .70), (.42, -2.84, 2.24, .92), (.80, -2.46, 2.24, .66), (.94, -1.86, 2.10, .74)):
        for s in (1, -1)[:2 if x else 1]:                   # icicles under the ruff
            U.shard(clay, "Mane", (x * s, y, z), (x * .12 * s, .05, -1), long, .105, (ICE[1], ICE[1], RIME))


def body(clay):
    top = (LIGHT, COAT, COAT, COAT, LOW, LOW)
    if getattr(K, "VOXEL", 0):                          # in the look of the game: one clean closed trunk with its neck, its rows stand in _bare_dogs.py
        import _bare_dogs
        _bare_dogs.trunk(clay, PID, COAT)
    else:
        U.trunk(clay, ((-1.84, 2.84, .92, .94, .33, 0, top), (-1.24, 2.84, 1.07, 1.06, .35, 0, top), (-.58, 2.80, 1.04, .98, .35, 3, top), (.08, 2.82, .92, .80, .34, 6, top), (.72, 2.88, .76, .62, .33, 3, top),
                       (1.34, 2.94, .76, .58, .32, -2, top), (1.90, 2.94, .82, .64, .30, -4, top), (2.28, 2.86, .60, .52, .18, -10, top)))
        U.muscle(clay, "Body", [(.44, -1.90, 3.44), (.68, -1.30, 3.80), (.70, -.60, 3.62), (.58, .10, 3.30)], .42, .28, (.6, 0, 1), COAT)              # the hump of the shoulders
        U.muscle(clay, "Body", [(.56, .96, 3.22), (.66, 1.56, 3.34), (.58, 2.04, 3.20), (.36, 2.34, 2.92)], .34, .20, (.6, .1, 1), LIGHT)
    for i, y in enumerate((.10, .80, 1.50)):                # hackles down the spine
        z = (3.58, 3.44, 3.48)[i]
        for s in (1, -1):
            p = A((.15 * s, y, z - .06))
            clay.lock("Body", [p, p + (.12 * s, .36, .20), p + (.16 * s, .78, .28), p + (.14 * s, 1.10, .28)], (.5 * s, -.3, 1), .24, .085, (DARK, FROST, RIME), slim=(1, .82, .36))
    # ---- the tail hangs, its brush is frozen at the end
    line = [A(q, float) for q in ((0, 2.10, 2.95), (.08, 2.90, 2.72), (.36, 3.62, 2.18), (.62, 4.28, 1.95), (.70, 5.16, 2.27))]
    clay.tube("Tail", line, [(.26, .24), (.40, .38), (.46, .43), (.36, .33), (.14, .13)], (0, 0, 1), [DARK, DARK, FROST, RIME])
    ring = lambda n, turn=0: np.arange(n) * 360 / n + turn                                                      # noqa: E731
    for i, r, long, tones in ((0, .30, 1.55, ((DARK, DARK, FROST),)), (1, .40, 1.55, ((DARK, FROST, FROST), (DARK, DARK, FROST))), (2, .44, 1.40, ((FROST, FROST, RIME), (DARK, FROST, RIME))), (3, .34, 1.00, ((FROST, RIME, RIME),))):
        clay.strands("Tail", line[i] + (0, .06, 0), r, r, ring(6, 30 * (i % 2)), long, .28, tones, back=line[i + 1] - line[i], curl=((.50, 0, .40), (.10, 0, .34), (-.12, 0, .26)), thick=.07)


def sculpt(b, clay):
    U.plain_eyes(b)
    head(b)
    if not getattr(K, "VOXEL", 0):
        mane(clay)
    body(clay)
    U.legs(clay, LEGS, (LIGHT, COAT, COAT, LOW, (LOW, RIME)), LEG, ICE[1], None, hind=1.12, toes=(-.39, -.13, .13, .39), w=.120, wide=.50, long=1.08, high=1.12, hook=2.3)
    for x, y, z, q in SHARDS:                               # splinters that hang in the air over its shoulders
        d = A((x * .10, .35, 1.0)) * q
        U.shard(clay, "Needles", A((x, y, z)) - d * .50, d, .98 * np.linalg.norm(d), .15 * q + .02, (ICE[1], ICE[1], RIME), foot=.12)
    for s, tag in ((1, "HL"), (-1, "HR")):                  # and that grow out of its haunches
        for y, z, q in ((1.20, 2.62, .66), (1.62, 2.86, .86), (2.00, 2.56, .58)):
            U.shard(clay, "Leg" + tag, clay.hit("Leg" + tag, (0, y, z), (s, 0, 0)) - (.05 * s, 0, 0), (.55 * s, .55, .8), q, .15, (ICE[1], ICE[1], RIME), foot=1.0)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    U.spark(b, b.head)
    for x, y, z, way, long in ((.88, .75, 2.90, (-.98, -.85, -.92), 1.7), (-.79, 1.45, 2.95, (.89, -.55, -1.37), 1.5)):
        o = X.unit((x, 0, .47))
        put("Body", G.arrow(clay.hit("Body", (0, y, z), o), X.unit(way), long, feathers=(214, 44, 52)))
    X.LEAN[0] = 2
    c, d = U.band(b, "FL", LEGS["FL"], .62, .19, LEG, U.rims(IRON, ((92, 100, 132), (66, 74, 104), (42, 48, 72))), U.RIMS)      # the shackle with its lock, the chain frozen stiff
    n = X.unit(A((0, -1.0, 0)) + d * d[1])
    p, x = c + n * (.29 * LEG + .04), A((1.0, 0, 0))
    sq = lambda k, h, z=0.0: X.square(p + n * h - d * z, x, d, .19 * k, .22 * k, .05)                           # noqa: E731
    put("ShinFL", X.rings([sq(1, -.06), sq(1, .10), sq(.80, .14)], [IRON[1], IRON[2]]), X.rings([X.ring_of(6, p + n * h - d * .03, x, d, .055) for h in (.12, .155)], [(30, 34, 56)]))
    e = c + (.255 * LEG + .10, 0, 0)
    put("ShinFL", X.chain([e, e + (.16, .02, -.26), e + (.20, .14, -.62), e + (.22, .42, -.94)], .44, .30, .066, "iron", (1, 0, 0)))
    X.LEAN[0] = 0
    c, d = U.band(b, "FR", LEGS["FR"], .58, .19, LEG, [ICE[0][1], ICE[2][1], ICE[1][1], ICE[2][1], ICE[1][1], ICE[0][1]], U.RIMS)      # ice that has grown round the other foreleg


if __name__ == "__main__":
    K.main(sys.modules[__name__])
