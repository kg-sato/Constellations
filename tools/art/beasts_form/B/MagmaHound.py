"""MagmaHound, version B "all blocks": a heavy hound of hell. A long block of a head hewn from basalt, two pairs of horns instead of ears, spikes under the chin, light in its nostrils and
in its throat. Its body is smooth dark stone; on flanks and legs broad plates lie on beds of lava. A mane of fire streams back from the head, yellow at the root and red at the
tips; a ridge of thorns, a tail of stone rings that burns at its end. Finely cut are only its things: the spiked iron collar with its broken chain, the cuffs with a hot stone.
    python tools/art/turn.py tools/art/beasts_form/B/MagmaHound.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _hunters as U  # noqa: E402
from _blocks import A, F, X, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE = "MagmaHound", "slit", 1.0, 1.0, 2.9
FACE = 5.0
CLOSE = [("ShinFL", 3.8, 14, 50), ("Body", 6.0, 14, 145), ("Tail", 4.4, 12, 60)]
POSE = {"LegFL": (28, 0, 0), "ShinFL": (-20, 0, 0), "LegFR": (-26, 0, 0), "LegHL": (-24, 0, 0), "ShinHL": (18, 0, 0), "LegHR": (24, 0, 0), "Head": (10, 0, 22), "Jaw": (-12, 0, 0), "Tail": (0, 0, 18)}
SHADE = .75
ROCKS = K.fur((168, 146, 164), (108, 88, 108), (68, 52, 72), (38, 28, 44))
EDGE, ROCK, DEEP = ROCKS(.50), ROCKS(.02), ROCKS(-.30)
PLATE = ((150, 130, 148), (112, 92, 112), (70, 54, 74))
COAL, PIT = ((62, 48, 66), (42, 30, 46), (28, 18, 32)), ((24, 14, 24), (18, 10, 18), (12, 6, 12))
LAVA, HOT = ((255, 122, 30),) * 3, ((255, 206, 70),) * 3
FIRE = [((255, 240, 150), (255, 222, 90), (255, 190, 60)), ((255, 196, 66), (255, 166, 40), (244, 130, 26)), ((255, 140, 40), (244, 100, 26), (214, 72, 20)), ((230, 70, 30), (198, 44, 24), (150, 26, 20))]
BONE = ((255, 246, 226), (250, 232, 204), (206, 180, 160))
IRON = ((54, 60, 84), (124, 136, 168), (206, 218, 240))
T = dict(light=EDGE, coat=ROCK, nose=COAL, pit=PIT, gum=((190, 52, 28), (152, 36, 22), (104, 22, 18)), tongue=HOT, tooth=BONE, glow=True)
P = A((0, -2.63, 3.72))
LEG = 1.32
LEGS = {"FL": ((1.02, -1.35, 2.8), (1.20, -1.08, 1.66), (1.22, -1.46, .78), (1.24, -1.78)), "FR": ((-1.02, -1.35, 2.8), (-1.20, -.86, 1.66), (-1.22, -1.02, .78), (-1.24, -1.28)),
        "HL": ((.84, 1.5, 2.7), (1.06, 1.1, 1.62), (1.04, 2.02, .98), (1.06, 1.82)), "HR": ((-.84, 1.5, 2.7), (-1.06, .92, 1.62), (-1.04, 1.68, .95), (-1.06, 1.42))}
# a long, deep block of a head: the snout stays broad to its end
ROWS = dict(skull=[(.42, -.16, .54, .52, .42, .13), (.08, -.28, .63, .64, .50, .16), (-.34, -.28, .60, .62, .45, .14), (-.66, -.20, .47, .49, .32, .11), (-1.04, -.15, .385, .415, .27, .09), (-1.36, -.13, .33, .385, .25, .08), (-1.47, -.07, .28, .34, .21, .06)],
            cheek=[(-.92, (.16, .43), -.20, .0, .06), (-.52, (.16, .66), -.34, .10, .10), (-.06, (.16, .83), -.46, .13, .13), (.30, (.16, .70), -.38, .08, .11)],
            jaw=[(-.04, -.58, -.24, .47, .45, .10), (-.54, -.56, -.26, .43, .40, .09), (-1.06, -.54, -.26, .36, .34, .08), (-1.38, -.52, -.22, .30, .28, .07), (-1.48, -.46, -.26, .24, .23, .05)],
            lip=[(-1.45, (.04, .29), -.15, .02, .05), (-1.24, (.06, .435), -.22, .04, .07), (-.88, (.10, .50), -.29, .00, .08), (-.54, (.14, .60), -.34, -.07, .08), (-.32, (.16, .60), -.32, -.13, .06)])
MOUTH = dict(nose=(-1.485, .150, .235, .110), ledge=(-1.38, .300, .200, .130), hole=(.135, -1.560, .160), split=(-1.49, -.02, .070), pad=None, palate=(-.96, -.175, .34, .44), floor=(-.88, -.245, .33, .54),
             up=((.300, -1.36, -.08), (.310, -1.43, -.56), .088), low=((.235, -1.36, -.24), (.250, -1.42, .14), .080), front=(-1.430, -.15), tongue=(.22, -.72, .42, -1.16, .14),
             rows=(((.375, -1.16, -.215), (.44, -.66, -.27)), ((.31, -1.14, -.215), (.37, -.66, -.215))))


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith("Lid"):
            empty(p)
    b.head, b.jaw = U.heads(b, clay, "Head", P, 1.28, (0, -.32, -.22), 25, (.475, -.76, .25), (.46, -.87, .12), COAL[1])


def head(b):
    h, j = b.head, b.jaw
    U.face(h, j, T, "snout", rows=ROWS, bite=MOUTH, teeth=4)
    U.eyes(h, ROCK, COAL, COAL, PIT, s=.76, slant=-18)
    U.brow(h, EDGE, ((.04, -1.02, .40), (.24, -.86, .50), (.56, -.56, .625), (.84, -.14, .72)), .150, .100)
    h.tube([(0, -.30, .60), (0, -.72, .50), (0, -1.18, .385)], [(.07, .05), (.12, .07), (.06, .05)], (0, -.2, 1), EDGE)               # a ridge down the snout
    for s in (1, -1):                                       # light in its nostrils, a crack of lava from the eye over the cheek
        h.add((.135 * s, MOUTH["nose"][0] - .110, .160), (.026, .02, .024), (0, -20 * s, 12 * s), HOT, part="HeadGlow", bev=0)
    U.stroke(h, [(.60, -.56, .00), (.72, -.32, -.07), (.80, -.06, -.04)], .044, (1, -.4, .1), HOT, True, "HeadGlow", ends=(.35, .35))
    # horns of obsidian: a great pair in the place of ears, a small one behind the jaw
    horn = [ROCK, COAL, COAL, FIRE[3]]
    h.tube([(.42, .02, .40), (.70, .12, .82), (.92, .42, 1.20), (.98, .78, 1.42), (.92, 1.06, 1.52)], [(.25, .22), (.22, .20), (.165, .15), (.10, .09), (.035, .03)], (0, -1, .4), horn, twin=True)
    h.tube([(.58, .06, .08), (.94, .24, .18), (1.14, .54, .30), (1.18, .80, .42)], [(.17, .15), (.13, .12), (.08, .07), (.025, .025)], (0, 0, 1), horn[1:], twin=True)
    j.tube([(0, -1.30, -.44), (0, -1.46, -.76), (0, -1.50, -1.04)], [(.12, .12), (.085, .085), (.025, .025)], (0, 1, 0), COAL)             # spikes under the chin
    j.tube([(.22, -1.16, -.46), (.25, -1.30, -.72), (.24, -1.36, -.94)], [(.10, .10), (.07, .07), (.02, .02)], (0, 1, 0), COAL, twin=True)


def fire(clay):
    """a mane of fire that streams back from the head: broad tongues in three rounds, one in four is all light"""
    m = lambda y, z: P + (0, y, z)                                                                              # noqa: E731
    clay.tube("ManeFace", [m(.02, .12), m(.36, .14), m(.90, .10), m(1.40, .0), m(1.80, -.08)], [(.70, .64), (1.00, .90), (1.06, .92), (.88, .74), (.40, .36)], (0, 0, 1), [FIRE[1], FIRE[1], FIRE[2], FIRE[2]])
    for (y, z), rx, rz, angles, long, a in (((.98, .06), 1.02, .86, np.linspace(-108, 108, 8), 1.65, 1), ((.52, .10), 1.04, .92, np.linspace(-124, 124, 11), 1.85, 1), ((.08, .13), .84, .76, np.linspace(-124, 124, 12), 1.75, 0)):
        for n, g in enumerate(np.radians(angles)):
            o = A((np.sin(g), 0, np.cos(g)))
            glow = n % 4 == 1
            U.flame(lambda q, u, w, t, tones, slim: clay.lock("ManeGlow" if glow else "ManeFace", q, u, w, t, (HOT[0:3],) if glow else tones, slim=slim),                                         # noqa: B023
                    m(y, z) + o * (rx, 1, rz) * .92, o * .52 + (0, 1, .04), (0, 0, .55), long * (1 + .12 * np.sin(n * 2.3 + y * 5)), .22 if glow else .31, FIRE[a if n % 2 else max(a - 1, 0):], X.unit(np.cross((0, 1.0, 0), o)), thick=.10)
    # ---- the tail: rings of stone with lava between them, fire at its end
    line = F.curve([(0, 2.0, 2.95), (0, 2.6, 3.12), (0, 3.1, 3.62), (0, 3.2, 4.25)], 5)
    U.tail(clay, "TailGlow", line, (.24, .15), LAVA, up=(1, 0, 0), flat=1)
    for i in range(5):
        a, z = A(line[i]), A(line[i + 1])
        r = .36 - .035 * i
        clay.tube("Tail", [a + (z - a) * t for t in (.02, .22, .66, .82)], [(r * k,) * 2 for k in (.84, 1, .96, .80)], (1, 0, 0), ROCK)
    e = A(line[-1])
    clay.tube("TailFace", [e - (0, .02, .22), e + (0, .06, .30), e + (0, .20, .86), e + (0, .20, 1.36)], [(.16, .16), (.36, .36), (.26, .26), (.06, .06)], (1, 0, 0), FIRE[:3])
    for r, n, long, a in ((.10, 6, 1.55, 1), (.06, 4, 1.80, 0)):
        clay.strands("TailFace", e - (0, .02, .14), r, r, np.arange(n) * 360 / n + 30 * a, long, .25, (FIRE[a:a + 3], FIRE[1:4]), back=(.02, .16, 1), curl=((.52, 0, .36), (.04, 0, .34), (-.42, 0, .30)), thick=.08, slim=(1, .95, .45))


def body(clay):
    top = (EDGE, ROCK, ROCK, ROCK, DEEP, DEEP)
    if getattr(K, "VOXEL", 0):                          # in the look of the game: one clean closed trunk with its neck, its rows stand in _bare_dogs.py
        import _bare_dogs
        _bare_dogs.trunk(clay, PID, ROCK)
    else:
        U.trunk(clay, ((-1.84, 2.92, .98, .92, .32, 0, top), (-1.22, 2.80, 1.20, 1.05, .35, 0, top), (-.56, 2.76, 1.19, 1.02, .35, 2, top), (.10, 2.78, 1.06, .88, .34, 3, top), (.74, 2.80, .90, .70, .33, 0, top),
                       (1.36, 2.80, .90, .70, .32, 0, top), (1.94, 2.78, .78, .62, .28, -5, top)))
        U.tail(clay, "Body", [(0, -1.30, 3.24), (0, -1.90, 3.46), (0, -2.40, 3.60), (0, -2.80, 3.70)], (1.00, .92, .80), ROCK)
        U.muscle(clay, "Body", [(.62, -1.76, 3.32), (.86, -1.20, 3.54), (.84, -.52, 3.42), (.74, .10, 3.24)], .40, .24, (.6, 0, 1), ROCK)              # shoulder, hind quarters
        U.muscle(clay, "Body", [(.66, .80, 3.16), (.74, 1.40, 3.26), (.62, 1.92, 3.12), (.36, 2.18, 2.86)], .36, .20, (.6, .1, 1), ROCK)
    # the ridge: thorns of obsidian from neck to rump, each lower than the one before
    for y, z, q in ((-1.56, 3.80, .84), (-.92, 3.76, 1.10), (-.20, 3.60, .98), (.48, 3.46, .82), (1.12, 3.42, .70), (1.72, 3.36, .56)) if not getattr(K, "VOXEL", 0) else ():
        clay.tube("Body", [(0, y, z - .12), (0, y + .14 * q, z + .38 * q), (0, y + .46 * q, z + .78 * q), (0, y + .72 * q, z + 1.0 * q)], [(.34 * q, .15), (.24 * q, .11), (.12 * q, .07), (.03, .03)], (1, 0, 0), [ROCK, COAL, COAL])


def plates(clay):
    """broad plates of basalt on beds of lava, each whole and free; laid last"""
    for s in (1, -1):
        for i, (y, z, r) in enumerate(((.10, 2.74, .34),)):
            U.slab(clay, "Body", "BodyGlow", clay.hit("Body", (0, y, z), (s, 0, 0)), (s, 0, (z - 2.8) * .5), r, 0, PLATE, LAVA, line=(U.ragged(5, 1, i + 10, 1, .26, (.84, 1.20)) * (s, 1))[::s])
    for tag, (h, k, *_) in LEGS.items():
        s, m = 1 if tag[1] == "L" else -1, A(h) * .66 + A(k) * .34
        for dy, dz, r in ((.02, .10, .32), (.02, -.08, .30), (.10, -.24, .27), (-.06, -.32, .24)):                # a little lower and smaller, until it lies free
            if U.slab(clay, "Leg" + tag, "Fire" + tag, clay.hit("Leg" + tag, m * (0, 1, 1) + (0, dy, dz), (s, 0, 0)), (s, 0, .06), r, 20 + len(tag) * s, PLATE, LAVA):
                break


def sculpt(b, clay):
    U.plain_eyes(b)
    head(b)
    fire(clay)
    body(clay)
    U.legs(clay, LEGS, (EDGE, ROCK, ROCK, DEEP, (DEEP, COAL)), LEG, ((96, 80, 100), (62, 48, 66), (40, 28, 44)), None, toes=(-.33, 0, .33), w=.150, wide=.52, long=1.08, high=1.20, hook=2.0)
    plates(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    U.spark(b, b.head)
    X.LEAN[0] = 2
    o, way = A((0, -2.16, 3.44)), X.unit((0, -1, .32))
    put("Body", K.sleeve(o - way * .20, o + way * .20, (0, 0, 1), .96, .93, U.rims(IRON, ((92, 100, 132), (70, 78, 108), (44, 50, 74))), U.RIMS, cut=.55))
    down = np.cross(way, (1.0, 0, 0))
    down = down if down[2] < 0 else -down
    for a in (-84, -56, -28, 0, 28, 56, 84):                # spikes on the free half, the middle one carries the ring
        t = np.radians(a)
        d = A((1.0, 0, 0)) * np.sin(t) + down * np.cos(t)
        p = o + d * (.96 + .05 - .06 * abs(np.sin(2 * t)))
        if a:
            put("Body", X.claw([p - d * .10, p + d * .20, p + d * .48], .13, IRON[2], (0, -1, 0)), X.stud(p - d * .02, d, .18, "iron", 8, .3))
        else:
            put("Body", X.link(p + d * .12, d, (1, 0, 0), .44, .40, .07, "iron"), X.chain([p + d * .30, p + d * .56 + (0, -.02, -.12), p + (.10, -.06, -1.06), p + (.16, .02, -1.36)], .40, .27, .06, "iron", (1, 0, 0)))
    for tag in ("FL", "FR"):
        s = 1 if tag == "FL" else -1
        c, d = U.band(b, tag, LEGS[tag], .56, .20, LEG, U.rims(IRON, ((92, 100, 132), (70, 78, 108), (44, 50, 74))), U.RIMS)
        n = X.unit(A((0, -1.0, 0)) + d * d[1])
        put("Shin" + tag, *X.jewel(c + n * (.29 * LEG + .05), n, .14, LAVA[0], "iron", 8))
        for y in (-.12, .16):
            p = c + (s * (.255 * LEG + .06), y, -y * .3)
            put("Shin" + tag, X.claw([p - (.06 * s, 0, 0), p + (.16 * s, 0, .03), p + (.36 * s, 0, .08)], .10, IRON[2], (0, 1, 0)))
    X.LEAN[0] = 0


if __name__ == "__main__":
    K.main(sys.modules[__name__])
