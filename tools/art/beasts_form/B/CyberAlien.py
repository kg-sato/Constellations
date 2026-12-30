"""CyberAlien, version B: a sword master from the outer dark. A narrow waist under wide shoulders, four arms, two of them with blades of light as long as itself, legs that bend like a
beast's; a skull that runs far back with bands of light, slanted eyes, four hooks round the jaw. Finely cut are its things: armour, belt, tabard, swords, greaves, the cloak.
    python tools/art/turn.py tools/art/beasts_form/B/CyberAlien.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _brutes as B  # noqa: E402
from _blocks import A, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "CyberAlien", "slit", 1.0, 1.0, 4.4, .09
FACE = 4.6
CLOSE = [("ForeR", 4.6, 10, 30), ("Body", 5.4, 2, 0), ("Head", 6.0, 14, 120), ("ShinL", 4.4, 14, 35), ("LowForeL", 3.6, 8, 40)]
POSE = {"LegL": (24, 0, 0), "ShinL": (-16, 0, 0), "LegR": (-22, 0, 0), "ArmL": (-24, 0, 0), "ForeL": (-16, 0, 0), "ArmR": (22, 0, 0), "LowL": (-20, 0, 0), "Head": (8, 0, 20), "Jaw": (-10, 0, 0), "Cape": (10, 0, 0)}
SHADE = .75
HIDE = K.fur((193, 245, 159), (111, 166, 111), (66, 106, 84), (46, 65, 66))                    # an even green in the game's light: the older tones came out as neon
LIME, SKIN, DEEP = HIDE(.55), HIDE(.10), HIDE(-.45)
DARK = ((44, 118, 104), (26, 84, 80), (14, 52, 56))
VIOLET = ((140, 104, 234), (88, 60, 184), (46, 28, 112))
NIGHT = ((40, 32, 84), (26, 20, 58), (14, 10, 34))
GUM = ((150, 44, 150), (112, 28, 118), (70, 14, 78))
STEEL = ((244, 242, 255), (208, 204, 240), (146, 138, 196))
FANG = ((250, 255, 250), (232, 246, 232), (186, 210, 194))
GLOW = (60, 255, 200)
SKULL = [(2.58, .76, 1.00, .15, .13, .05), (2.20, .58, 1.30, .36, .30, .11), (1.50, .42, 1.45, .52, .40, .15), (.80, .22, 1.36, .56, .42, .16), (.25, -.14, 1.14, .54, .42, .15), (-.25, -.24, .88, .52, .38, .13),
         (-.62, -.18, .56, .42, .26, .10), (-.94, -.12, .28, .28, .17, .07), (-1.08, -.07, .18, .19, .12, .05)]


ARM, LOW = {"L": ((2.60, .30, 4.98), (3.06, -.94, 5.46)), "R": ((-2.66, .42, 4.84), (-3.10, -.72, 4.44))}, {"L": ((2.06, .30, 3.94), (1.92, -.96, 3.66)), "R": ((-2.06, .36, 3.88), (-1.90, -.74, 3.44))}
LEG = {"L": ((.74, .10, 3.52), (1.34, -.56, 2.26), (1.40, .38, 1.06)), "R": ((-.74, .10, 3.52), (-1.34, -.12, 2.18), (-1.40, 1.06, 1.12))}


def nearest(line, q):
    """the places on a line of straight stretches that lie nearest to the places q"""
    on = [a + np.outer(np.clip((q - a) @ (z - a) / ((z - a) @ (z - a)), 0, 1), z - a) for a, z in zip(line, line[1:])]
    far = A([np.linalg.norm(q - c, axis=1) for c in on])
    return A(on)[far.argmin(0), np.arange(len(q))]


def prepare(b, clay):
    B.shed(b, ("Cape", "BodyGlow", "LegLGlow", "LegRGlow", "ShinLGlow", "ShinRGlow", "ArmLGlow", "ArmRGlow", "ForeLGlow", "ForeRGlow", "LowForeLGlow", "LowForeRGlow"), ("Body", "Leg", "Shin", "Arm", "Fore", "LowFore"))
    for tag in "LR":
        X.drop(b, "Shin" + tag, lambda mid, col: mid[2] < .5)      # the old claws of its feet
        for n in ("Shin" + tag, "Shin" + tag + "Glow"):
            X.shift(b, n, lambda mid, col: mid[2] < 2.2, (0, -.09, 0))        # the greaves a little forward
    # its limbs are stronger than those of the carved one: what it wears on them grows with them, round their middle line
    for tag, s in (("L", 1), ("R", -1)):
        for names, line, k in ((("Leg", "Shin"), LEG[tag], 1.18), (("Arm", "Fore"), [(1.44 * s, -.18, 5.76), *ARM[tag]], 1.13), (("LowFore",), LOW[tag], 1.13)):
            for n in names:
                for p in (b.pet.parts[n + tag + g] for g in ("", "Glow") if n + tag + g in b.pet.parts and b.pet.parts[n + tag + g].verts):
                    q = A([tuple(v) for v in p.verts])
                    c = nearest(A(line, float), q)
                    for v, w in zip(p.verts, c + (q - c) * k):
                        v[:] = w
    B.face(b, clay, (0, -1.12, 6.86), 1.34, 9, (0, -.32, -.2), 24, (.37, -.80, .19), (.50, -.86, .06), NIGHT[1], .32, .185)


# ------------------------------------------------------------------------------------------------ the creature

def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, SKIN, rows=SKULL)
    K.cheeks(f, SKIN, long=.80, wide=.98)
    K.lips(f, LIME, long=.66, wide=1.0, gum=GUM)
    K.jaw(j, SKIN, long=.68, wide=1.05)
    f.add((0, -.60, -.150), (.22, .38, .02), tone=GUM, bev=0)
    j.add((0, -.58, -.225), (.20, .34, .02), tone=GUM, bev=0)
    for y in (.02, .46, .90, 1.34, 1.78):                   # bands of light across the long skull
        B.line(f, SKULL, y, (GLOW,) * 3, .035, .016, "HeadGlow")
    # a violet ridge from the brow to the end of the skull, brows that run far back
    B.tube(f, [(0, -.66, .54), (0, -.20, .92), (0, .60, 1.34), (0, 1.40, 1.47), (0, 2.16, 1.32)], [(.05, .04), (.13, .09), (.14, .12), (.12, .10), (.03, .03)], (0, -.2, 1), VIOLET)
    B.tube(f, [(.06, -.98, .24), (.22, -.88, .36), (.50, -.62, .48), (.72, -.16, .64), (.78, .26, .82)], [(.05, .04), (.12, .08), (.12, .085), (.08, .06), (.02, .02)], (.2, -.45, 1), VIOLET, twin=True)
    B.eyes(b, clay, SKIN, None, NIGHT, NIGHT, None, -19, -17, .92)                              # its brows are the violet horns
    B.nostrils(f, .055, .075, .030, .040, NIGHT, 10)
    B.fang(f, [(.17, -.98, -.08), (.18, -1.04, -.30), (.16, -.98, -.50)], .066, "HeadFace", FANG, slim=(1, .60))
    B.teeth(f, (.25, -.84, -.14), (.33, -.50, -.16), 3, -.15, .046, "HeadFace", FANG)
    B.teeth(j, (.16, -.86, -.22), (.25, -.50, -.22), 3, .14, .046, "JawFace", FANG)
    for pts, r in (([(.50, -.30, -.10), (.80, -.84, -.20), (.72, -1.26, -.42), (.46, -1.42, -.58)], .085), ([(.42, -.24, -.30), (.68, -.60, -.56), (.62, -.90, -.80), (.40, -1.02, -.94)], .070)):      # hooks round the jaw
        B.tube(f, pts, [(r, r), (r * 1.15, r * 1.1), (r * .80, r * .78), (.02, .02)], (0, .2, 1), [DEEP, SKIN, LIME], twin=True)


def sculpt(b, clay):
    head(b, clay)
    B.trunk(clay, ((.26, 3.16, .56, .46, .18), (.19, 3.60, .76, .56, .26), (.07, 4.16, .58, .46, .30), (-.05, 4.74, .90, .62, .32), (-.18, 5.34, 1.22, .78, .30), (-.26, 5.84, 1.04, .66, .22), (-.27, 6.16, .54, .42, .14)),
            (SKIN, SKIN, SKIN, SKIN, DEEP, DEEP))
    clay.tube("Body", [(0, -.10, 5.80), (0, -.56, 6.30), (0, -1.02, 6.72)], [(.48, .42), (.40, .38), (.36, .36)], (0, -1, .6), SKIN)
    B.breast(clay, (0, -.86, 5.40), 10, LIME, 1.05)
    clay.tube("Body", [(.72, -.10, 5.98), (1.10, -.18, 5.86), (1.52, -.18, 5.62)], [(.34, .26), (.48, .40), (.34, .28)], (.3, 0, 1), SKIN, twin=True)
    clay.tube("Body", [(.62, -.10, 5.02), (1.02, -.16, 4.90), (1.24, -.14, 4.78)], [(.28, .26), (.34, .32), (.26, .24)], (.3, 0, 1), SKIN, twin=True)
    tones = (LIME, SKIN, DEEP)
    for tag, s, el, wr, down, palm in (("L", 1, *ARM["L"], (.20, -.80, .42), (-.5, -.3, .8)), ("R", -1, *ARM["R"], (-.16, -1, -.10), (.4, -.2, .9))):
        B.arm(clay, tag, (1.44 * s, -.18, 5.76), el, wr, (.60, .42, .48, .30), tones)
        B.hand(clay, "Fore" + tag, wr, down, palm, s, .74, 3, 1.35, .9, tones, None)       # it closes round the grip, the steel claws are kept
    for tag, s, el, wr, down, palm in (("L", 1, *LOW["L"], (.10, -1, .22), (-.2, .15, 1)), ("R", -1, *LOW["R"], (-.10, -1, .10), (.2, .10, 1))):
        B.arm(clay, tag, (1.14 * s, -.16, 4.86), el, wr, (.40, .29, .33, .21), tones, names=("Low", "LowFore"))
        B.hand(clay, "LowFore" + tag, wr, down, palm, s, .80, 3, .45, 1.1, tones, None)
    for tag, h, k, w, (fx, fy) in (("L", *LEG["L"], (1.50, -.34)), ("R", *LEG["R"], (-1.50, .56))):
        B.limb(clay, tag, h, k, w, (.62, .45, .31), tones)
        w = A(w)
        clay.tube("Shin" + tag, [w + (0, .02, .16), w + (0, .04, -.10), (fx, fy + .42, .52), (fx, fy + .30, .20)], [(.27, .27), (.31, .31), (.30, .32), (.34, .30)], (0, -1, .3), [SKIN, DEEP, DARK])
        B.foot(clay, "Shin" + tag, fx, fy + .05, (-.32, 0, .32), .165, DARK, (STEEL,), wide=.50, long=1.12, high=1.0, hook=1.35)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G
    f = b.head
    K.spark(b, b.eye, b.look, .036)                         # armour, blades and cloak are the carved ones
    trim, field = [(0, (120, 112, 180)), (.5, (196, 190, 236)), (1, (244, 242, 255))], [(0, (34, 20, 84)), (.5, (72, 46, 156)), (1, (128, 92, 226))]
    plate = G.join([G.plaque([(-.30, .46), (0, .74), (.30, .46), (.40, .02), (.12, -.44), (0, -.58), (-.12, -.44), (-.40, .02)], trim, field, .07, .12, .10, bend=.45), G.place(G.jewel(.15, GLOW, trim, GLOW), (0, -.17, .10))])
    still, shine = G.split(G.place(plate, f.at((0, -.80, .70)), (0, -.80, .60), (0, .6, .80), size=.86), GLOW)
    b.put("Head", still, studs=False)
    b.put("HeadGlow", shine, studs=False)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
