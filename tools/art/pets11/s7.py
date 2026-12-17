"""Section 7, Mars Magma Core (Day 16, fat and cute; see tools/art/chunk.py): MagmaHound, LavaTortoise, PlasmaRex,
EmberWyrm. Dark basalt and red scales lit from inside: every glowing piece is lava, plasma or flame."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chunk import *          # noqa: F401,F403,E402
from walkers import legs, ear, jaw            # noqa: E402
from winged import bat_wing, plate, side_name, chain, blocks, dragon_mouth          # noqa: E402
from round import glow, s_slab                # noqa: E402

# a glowing ring round a dark eye: a dark animal's eyes still read
EYE_LAVA = [".GGGG.",
            "GWW##G",
            "GWW##G",
            "G####G",
            "G####G",
            ".GGGG."]
CRACK = ["GG............",
         ".GGG.......GG.",
         "...GGG....GG..",
         ".....GGGGGG...",
         "........GG....",
         ".........GGG..",
         "...........GG."]
STREAM = [".GGG.",
          ".GGG.",
          "..GGG",
          "..GGG",
          ".GGG.",
          "GGG..",
          "GGG..",
          ".GGG.",
          "..GGG",
          "..GG.",
          ".GG..",
          ".GG..",
          "..G.."]


def flame(v, g, c, w, h, pal="S", lean=(0, 0), tip=0.45, curl=-24):
    """a fat flame tongue standing on c (its base), w = half width, h = height, turned about its base by lean = (deg
    about x: - leans back, deg about y: + leans to the pet's left). Its upper part curls by `curl` degrees (about x) and
    glows: the glow sculpt g takes the curled tip and the top `tip` share of the base"""
    p = v.pet
    with p.at(c, (lean[0], lean[1], 0)):
        base = s_box((0, 0, 0.32 * h), (w, w * 0.85, 0.32 * h), rnd=w * 0.3, taper=(0.68, 0.72))
        v.add(base, pal)
        zt = 0.64 * h * (1 - tip)
        g.add(s_all(base, s_fn((-2, -2, zt), (2, 2, 2 * h), lambda X, Y, Z: Z >= zt)), "A")
        with p.at((0, 0, 0.56 * h), (curl, 0, 0)):
            g.add(s_box((0, 0, 0.22 * h), (0.66 * w, 0.56 * w, 0.24 * h), taper=(0.25, 0.35)), "A")


@species
def MagmaHound():
    """Basalt hound pup: dark rock blocks with glowing lava cracks, a huge flame mane round the neck, glowing eyes, hot
    ears and paws, and an ember on the tail tip."""
    S_, A = SPEC["MagmaHound"][4], SPEC["MagmaHound"][5]
    p = chunk_pet("MagmaHound", grow=1.12, rock=(104, 72, 74), D=(34, 22, 28), tongue=(255, 120, 100), nose=(28, 18, 22),
                  ember=(226, 66, 30))
    v = torso(p, (0, 0.18, 0.84), (0.56, 0.62, 0.46), belly="rock")
    BG = glow(p, "Body", S_)
    v.stamp_sides(CRACK, 0.3, 0.84, pal={"G": "S"}, into=BG)
    for s, L, y in legs(p, foot="D", foot_h=0.16):
        L.paint(s_box((s * 0.35, y, 0.21), (0.4, 0.4, 0.05)), "S", only="P")                 # hot band over the paw
    for y, h_ in ((0.36, 0.2), (0.56, 0.16), (0.74, 0.12)):                                   # flames down the spine
        flame(v, BG, (0, y, 1.24), 0.12, h_ + 0.12, lean=(-25, 0))
    h = head(p, (0, -0.56, 1.56), (0.6, 0.46, 0.46))
    face(p, 0.35, 1.66, EYE_LAVA, glow=A)
    muzzle(h, (0, -1.12, 1.36), (0.25, 0.19, 0.13), "rock")
    jaw(p, (0, -1.1, 1.17), (0.19, 0.17, 0.07), "rock", (0, -0.94, 1.2), out=0.1)
    for s in p.sides():
        ear(p, s, (0.4, -0.46, 2.16), (0.24, 0.12, 0.3), "P", "S", tilt=10, taper=0.16, motion="twitch")
    m = sculpt(p, p.part("Mane", parent="Head", motion="ruffle", pivot=(0, -0.2, 1.5)), studs="ts")
    MG = glow(p, "Mane", A)
    m.box((0, -0.02, 1.56), (0.82, 0.2, 0.62), "S", rnd=0.3)                                  # the flame collar
    m.box((0, 0.14, 1.4), (0.64, 0.2, 0.42), "S", rnd=0.2)
    m.paint(s_box((0, -0.3, 1.56), (0.62, 0.12, 0.46), rnd=0.2), "ember")                     # its hot inner rim
    for a, h_ in ((0, 0.62), (32, 0.56), (-32, 0.56), (64, 0.48), (-64, 0.48), (98, 0.4), (-98, 0.4), (130, 0.3),
                  (-130, 0.3)):
        r = math.radians(a)
        flame(m, MG, (0.62 * math.sin(r), -0.02, 1.56 + 0.5 * math.cos(r)), 0.2, h_, lean=(-8, a), tip=0.5)
    t = sculpt(p, p.part("Tail", motion="wag", pivot=(0, 0.76, 1.06)), studs="ts")
    t.box((0, 0.9, 1.1), (0.18, 0.2, 0.18), "P", rnd=0.08)
    t.box((0, 1.08, 1.3), (0.22, 0.2, 0.22), "P", rnd=0.1, stud=True)
    t.box((0, 1.14, 1.56), (0.24, 0.2, 0.14), "S", rnd=0.08)
    flame(t, glow(p, "Tail", A), (0, 1.14, 1.6), 0.2, 0.42, tip=0.6)                          # the ember tip
    return p


@species
def LavaTortoise():
    """A chunky tortoise whose shell is a stepped little volcano: lava streams down its cone from a glowing crater with a
    splash over it; clay skin, a big round head, four stumpy legs."""
    S_, A = SPEC["LavaTortoise"][4], SPEC["LavaTortoise"][5]
    p = chunk_pet("LavaTortoise", grow=1.0, skin=(196, 136, 92), skin2=(150, 98, 66), belly=(236, 186, 112),
                  rim=(128, 90, 76), D=(62, 40, 36), nose=(90, 50, 40))
    v = sculpt(p, p.part("Body", motion="breathe"), studs="ts")
    v.box((0, 0.12, 0.62), (0.72, 0.8, 0.2), "belly", rnd=0.12)                               # plastron
    v.box((0, 0.12, 1.0), (0.82, 0.88, 0.32), "P", rnd=0.26, stud=True)                       # shell skirt
    v.paint(s_box((0, 0.12, 0.74), (1, 1, 0.06)), "rim", only="P")                            # its dark hem
    v.box((0, 0.14, 1.44), (0.6, 0.64, 0.22), "P", rnd=0.2, stud=True)                        # second tier
    v.box((0, 0.16, 1.84), (0.44, 0.44, 0.24), "P", rnd=0.08, taper=(0.72, 0.72))             # the cone
    v.box((0, 0.16, 2.1), (0.38, 0.38, 0.07), "rim", rnd=0.04)                                # crater rim
    v.cut(s_cyl((0, 0.16, 2.17), 0.25, 0.24))
    for x, y in ((0.36, -0.1), (-0.4, 0.3), (0.3, 0.5), (-0.2, -0.2)):                        # basalt boulders
        v.box((x, y, 1.62), (0.11, 0.11, 0.08), "D", rnd=0.03)
    G = glow(p, "Body", S_)
    G.cyl((0, 0.16, 2.06), 0.26, 0.1, "S")                                                    # lava pool
    flame(G, G, (0, 0.16, 2.06), 0.2, 0.5, tip=1.0)                                           # the eruption
    for side in ("front", "back"):
        v.stamp(STREAM, 0.08 if side == "front" else -0.08, 1.8, pal={"G": "S"}, into=G, side=side)
    v.stamp_sides(STREAM, 0.2, 1.8, pal={"G": "S"}, into=G)
    for s in p.sides():
        for tag, y in (("F", -0.42), ("H", 0.66)):
            post_leg(p, s, tag, 0.54, y, 0.56, 0.21, "skin", foot="skin2", knee=False, foot_h=0.14)
    h = head(p, (0, -0.98, 1.06), (0.46, 0.4, 0.38), "skin", pivot=(0, -0.62, 0.86))
    h.box((0, -0.58, 0.92), (0.28, 0.3, 0.24), "skin", rnd=0.1)                               # neck into the shell
    h.paint(s_box((0, -1.4, 0.8), (0.3, 0.12, 0.12), rnd=0.04), "belly")                     # pale chin
    face(p, 0.23, 1.12, EYE, blush="blush")
    h.stamp(["n..n"], 0, 0.98, pal={"n": "nose"})
    h.stamp(["m....m", ".mmmm."], 0, 0.86, pal={"m": "mouth"})
    t = sculpt(p, p.part("Tail", motion="wag", pivot=(0, 0.92, 0.66)))
    t.box((0, 1.02, 0.62), (0.13, 0.14, 0.1), "skin", rnd=0.04)
    return p


@species
def PlasmaRex():
    """A fat baby T-rex: red scales, orange belly, a huge head with a wide toothy grin, tiny arms, thick thighs on big
    clawed feet, and a row of oversized glowing plasma plates down the back and tail."""
    S_, A = SPEC["PlasmaRex"][4], SPEC["PlasmaRex"][5]
    p = chunk_pet("PlasmaRex", grow=1.0, D=(150, 32, 36), claw=(250, 240, 220), gum=(150, 30, 60), M=(255, 200, 130),
                  plate=(255, 132, 50))
    q = p.pitch
    v = torso(p, (0, 0.24, 0.98), (0.56, 0.56, 0.52), belly="S")

    def core(y, z, hh, w, t):
        """the glowing heart of a plate: its outline inset by a fifth, a cube thicker on each side"""
        z0, k = z + hh * 0.3, 0.62
        return s_slab([(y - w * k, z0), (y + w * k, z0), (y + w * 0.75 * k, z0 + hh * 0.42), (y, z + hh * 0.86),
                       (y - w * 0.75 * k, z0 + hh * 0.42)], 0, t)
    for s in p.sides():
        L = post_leg(p, s, "", 0.4, 0.34, 0.62, 0.24, "P", knee=False, toes=False)
        L.box((0.44, 0.38, 0.66), (0.2, 0.32, 0.28), "P", rnd=0.12)                          # thigh
        L.box((0.4, 0.14, 0.09), (0.27, 0.36, 0.09), "D", rnd=0.04)                           # big foot
        for dx in (-0.16, 0, 0.16):
            L.box((0.4 + dx, -0.25, 0.06), (q, q, 0.06), "claw")
        a = sculpt(p, p.part(side_name(s, "Arm"), motion="pound", pivot=(0.5, -0.2, 1.14)))
        a.box((0.52, -0.34, 1.06), (0.11, 0.16, 0.1), "P", rnd=0.04)                          # tiny arm
        a.box((0.52, -0.48, 0.98), (0.1, 0.08, 0.1), "P", rnd=0.03)
        a.box((0.52, -0.57, 0.95), (q, q, q), "claw")
    BG = glow(p, "Body", A)
    for y, z, hh, w in ((0.3, 1.36, 0.84, 0.28), (0.66, 1.3, 0.66, 0.24)):                  # oversized plasma plates
        pl = s_slab([(y - w, z), (y + w, z), (y + w * 0.75, z + hh * 0.66), (y, z + hh), (y - w * 0.75, z + hh * 0.66)], 0,
                    0.12)
        v.add(pl, "plate")
        BG.add(core(y, z, hh, w, 0.15), "A")
    h = head(p, (0, -0.42, 1.92), (0.62, 0.54, 0.46))
    face(p, 0.36, 2.02, EYE, blush="blush")
    for s in p.sides():
        h.box((0.36, -0.9, 2.28), (0.16, 0.1, 0.05), "D", rnd=0.02)                            # brow ridge
    dragon_mouth(p, h, -1.1, 1.66, (0.44, 0.22, 0.16), "P", "M", "gum")
    h.stamp(["n......n"], 0, 1.76, pal={"n": "D"})
    F = sculpt(p, "HeadFace")
    for s in p.sides():
        for x in (0.14, 0.32):
            F.box((x, -1.3, 1.47), (q, q, 1.2 * q), "tooth")
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.74, 1.0)), studs="ts")
    blocks(t, "P", [((0, 0.92, 0.96), (0.4, 0.26, 0.34)), ((0, 1.2, 0.86), (0.3, 0.22, 0.26)),
                    ((0, 1.44, 0.8), (0.22, 0.18, 0.2)), ((0, 1.62, 0.8), (0.14, 0.13, 0.13))])
    t.paint(s_box((0, 1.2, 0.56), (0.5, 0.7, 0.1)), "S", only="P")
    TG = glow(p, "Tail", A)
    for y, z, hh, w in ((1.0, 1.16, 0.5, 0.2), (1.32, 0.98, 0.36, 0.15), (1.56, 0.86, 0.26, 0.11)):
        pl = s_slab([(y - w, z), (y + w, z), (y + w * 0.75, z + hh * 0.66), (y, z + hh), (y - w * 0.75, z + hh * 0.66)], 0,
                    0.1)
        t.add(pl, "plate")
        TG.add(core(y, z, hh, w, 0.13), "A")
    return p


@species
def EmberWyrm():
    """The Secret of the magma core: a chubby black fire dragon with a glowing lava belly, ember eyes, swept-back horns,
    a flame crest and big flame wings that burn from crimson at the arm to a glowing yellow edge."""
    S_, A = SPEC["EmberWyrm"][4], SPEC["EmberWyrm"][5]
    p = chunk_pet("EmberWyrm", grow=1.1, P2=(76, 40, 56), horn=(96, 70, 80), claw=(255, 206, 140), gum=(150, 30, 40),
                  M=(70, 36, 52), f1=(150, 22, 36), f2=(226, 58, 26), f3=(255, 150, 40), seam=(200, 60, 20))
    q = p.pitch
    v = torso(p, (0, 0.2, 0.97), (0.64, 0.66, 0.47), belly="S")
    for z in (0.64, 0.8, 1.18):
        v.paint(s_box((0, -0.5, z), (0.42, 0.3, 0.02)), "seam", only="S")
    BG = glow(p, "Body", A)
    v.stamp(["..GG..", ".GGGG.", "GGGGGG", ".GGGG.", "..GG.."], 0, 0.98, pal={"G": "A"}, into=BG)   # the heart of the fire
    for s in p.sides():
        for tag, y in (("F", -0.14), ("H", 0.58)):
            lo = post_leg(p, s, tag, 0.39, y, 0.58, 0.265, foot="P2")
            for dx in (-0.16, 0, 0.16):
                lo.box((0.39 + dx, y - 0.335, 0.05), (q, q, q), "claw")
    for y, h_ in ((0.3, 0.2), (0.56, 0.18), (0.8, 0.14)):                                    # back spines
        flame(v, BG, (0, y, 1.38), 0.1, h_ + 0.1, pal="P2", lean=(-25, 0), tip=0.35)
    h = head(p, (0, -0.56, 1.78), (0.64, 0.5, 0.47))
    face(p, 0.38, 1.9, EYE_LAVA, glow=A)
    dragon_mouth(p, h, -1.1, 1.565, (0.37, 0.22, 0.14), "M", "S", "gum")
    h.stamp(["n....n"], 0, 1.645, pal={"n": "S"})
    F = sculpt(p, "HeadFace")
    for s in p.sides():
        F.box((0.25, -1.32, 1.395), (q, q, q), "tooth")
        chain(h, [(0.42, -0.4, 2.14), (0.62, -0.14, 2.32), (0.7, 0.16, 2.4)], [0.16, 0.13, 0.07], "horn")   # swept back
        h.box((0.7, -0.34, 1.66), (0.08, 0.16, 0.11), "P2", rnd=0.04)                          # cheek guard
    sculpt(p, p.face("Jaw"), ao=0.0, studs="").box((0, -1.28, 1.405), (0.05, 0.05, 0.05), "tooth")
    HG = sculpt(p, "HeadGlow")
    for y, h_ in ((-0.72, 0.26), (-0.46, 0.32), (-0.2, 0.26)):                                # flame crest
        flame(h, HG, (0, y, 2.18), 0.12, h_, lean=(-20, 0), tip=0.55)
    for s in p.sides():
        nm = side_name(s)
        w = sculpt(p, p.part(nm, motion="flap", pivot=(0.5, 0.2, 1.3)), studs="ts")
        root, wrist = (0.5, 1.3), (1.08, 2.3)
        tips = [(2.2, 2.62), (2.4, 1.86), (2.1, 1.22), (1.5, 0.86)]
        sh = bat_wing(p, w, root, wrist, tips, (0.5, 0.96), 0.22, [(9, "f3"), (1.12, "f2"), (0.78, "f1"), (0.42, "P2")],
                      arm="P", bone="P", r=(0.17, 0.085))
        WG = glow(p, nm, A)
        WG.add(plate(p, (sh[0], sh[1], lambda X, Z: sh[2](X, Z) & ((X - wrist[0]) ** 2 + (Z - wrist[1]) ** 2 > 1.16 ** 2)),
                     0.22, 2), "A")                                                           # the burning edge
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.8, 0.88)), studs="ts")
    blocks(t, "P", [((0, 0.92, 0.86), (0.35, 0.26, 0.32)), ((0, 1.26, 0.76), (0.29, 0.22, 0.26)),
                    ((0, 1.52, 0.88), (0.23, 0.18, 0.23)), ((0, 1.62, 1.08), (0.17, 0.14, 0.18))])
    t.paint(s_box((0, 1.2, 0.5), (0.5, 0.6, 0.1)), "S", only="P")
    flame(t, glow(p, "Tail", A), (0, 1.62, 1.22), 0.2, 0.46, tip=0.6)
    return p


# ------------------------------------------------------------------------------------------------ Day 17, wave 1

from winged import bird_leg, folded_wing          # noqa: E402
from round import move          # noqa: E402

BLOTCH = ["SSS.......SSSS.......SS...",
          "SSSS.....SSSSS......SSSS..",
          ".SSS......SSS........SSS..",
          "..............SSS.........",
          "....SSS......SSSSS.....SSS",
          "...SSSSS......SSS.....SSSS",
          "....SSS................SS."]
BLOTCH_TOP = ["...SSS.......SS...",
              "..SSSS......SSSS..",
              "..SSS........SS...",
              "..................",
              "SSS.....SSS.......",
              "SSSS...SSSSS...SSS",
              ".SS.....SSS...SSSS",
              "...............SS.",
              "....SSS...........",
              "...SSSSS.....SSS..",
              "....SSS.....SSSSS.",
              ".............SSS..",
              "SS................",
              "SSS.....SSS.......",
              ".SS....SSSS.......",
              "........SS........"]


def ring_band(a, b, t0, w=0.04, r=0.4):
    """a thin slice across the segment a-b at t0 (0..1) of its length: a ring round a tail"""
    d = [b[i] - a[i] for i in range(3)]
    n = math.sqrt(sum(x * x for x in d))
    u = [x / n for x in d]
    m = [a[i] + d[i] * t0 for i in range(3)]
    return s_fn(tuple(x - r for x in m), tuple(x + r for x in m),
                lambda X, Y, Z: abs((X - m[0]) * u[0] + (Y - m[1]) * u[1] + (Z - m[2]) * u[2]) <= w)


@species
def CinderSalamander():
    """An amber salamander with black blotches: a long low body on four short splayed legs, a wide flat head with big
    eyes and a wide smile, and a long tail that curls up to a little burning flame."""
    p = chunk_pet("CinderSalamander", grow=1.0, P2=(236, 150, 26), belly=(255, 222, 130), nose=(70, 44, 40))
    v = torso(p, (0, 0.32, 0.6), (0.54, 0.82, 0.32), belly="belly", rnd=0.26)
    v.stamp_sides(BLOTCH, 0.36, 0.66, pal={"S": "S"})
    v.stamp(BLOTCH_TOP, 0, 0.36, pal={"S": "S"}, side="top")
    for s in p.sides():
        for tag, y in (("F", -0.24), ("H", 0.86)):
            post_leg(p, s, tag, 0.62, y, 0.4, 0.17, "P", foot="P2", knee=False, foot_h=0.12)
    h = head(p, (0, -0.74, 0.98), (0.68, 0.46, 0.38), rnd=0.26)
    face(p, 0.38, 1.06, EYE, blush="blush")
    h.stamp(["n....n"], 0, 0.88, pal={"n": "nose"})
    h.stamp(["m..........m", ".mmmmmmmmmm."], 0, 0.78, pal={"m": "mouth"})
    h.paint(s_box((0, -1.2, 0.64), (0.5, 0.3, 0.06)), "belly", only="P")                       # pale chin
    h.stamp(["SSS.........SSS", "SSSS.......SSSS", ".SS....S....SS.", "......SSS......", ".....SSSSS.....",
             "......SSS......"], 0, -0.6, pal={"S": "S"}, side="top")                       # spots on the crown
    h.stamp_sides(["..SSS", ".SSSS", "..SS.", "SS...", "SS..."], -0.5, 1.02, pal={"S": "S"})
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 1.08, 0.6)), studs="ts")
    blocks(t, "P", [((0, 1.24, 0.56), (0.36, 0.24, 0.24)), ((0, 1.52, 0.52), (0.28, 0.2, 0.19)),
                    ((0, 1.78, 0.58), (0.21, 0.17, 0.15)), ((0, 1.96, 0.76), (0.16, 0.14, 0.16))])
    t.paint(s_box((0, 1.6, 0.34), (0.5, 0.6, 0.06)), "belly", only="P")
    t.stamp(["SSS....", "SSS..SS", "....SSS", ".......", "SS.....", "SS..SS."], 0, 1.54, pal={"S": "S"}, side="top")
    TG = glow(p, "Tail", (255, 214, 70))
    flame(t, TG, (0, 1.98, 0.9), 0.2, 0.62, pal="A", tip=0.6)                                   # the little flame
    for s in p.sides():
        flame(t, TG, (0.12, 1.98, 0.9), 0.1, 0.34, pal="A", lean=(0, 28), tip=0.7)
    return p


@species
def AshVulture():
    """An ash-grey vulture chick hunched in its charcoal wings: a bald ember-red head with big eyes and a hooked bone
    beak sits in a fluffy white ruff, the shoulders rise beside it and the wing tips glow like embers."""
    A = SPEC["AshVulture"][5]
    p = chunk_pet("AshVulture", grow=1.0, ruff=(250, 246, 240), skin=(236, 96, 72), skin2=(204, 70, 56),
                  beak=(240, 228, 204), tip=(96, 80, 84), leg=(170, 156, 152), talon=(70, 56, 60), P2=(184, 172, 166))
    v = torso(p, (0, 0.14, 0.88), (0.58, 0.56, 0.46), motion="hover")
    v.paint(s_box((0, -0.5, 0.82), (0.42, 0.3, 0.4), rnd=0.1), "P2")
    for s in p.sides():
        bird_leg(p, s, 0.3, 0.04, 0.54, 0.19, "P", "leg", "talon")
    for k in range(14):                                                                       # the fluffy ruff
        a = 2 * math.pi * k / 14
        v.box((0.56 * math.cos(a), -0.18 + 0.5 * math.sin(a), 1.4), (0.21, 0.21, 0.2), "ruff", rnd=0.1, stud=True)
    for k in range(10):
        a = 2 * math.pi * (k + 0.5) / 10
        v.box((0.46 * math.cos(a), -0.18 + 0.4 * math.sin(a), 1.58), (0.16, 0.16, 0.14), "ruff", rnd=0.08)
    v.box((0, -0.18, 1.38), (0.5, 0.44, 0.16), "ruff", rnd=0.1)
    h = head(p, (0, -0.26, 1.82), (0.5, 0.44, 0.4), "skin", rnd=0.26, cheeks=0)
    h.paint(s_box((0, -0.26, 2.2), (0.6, 0.5, 0.06)), "skin2")                                # darker crown
    face(p, 0.28, 1.9, EYE, blush="blush")
    h.box((0, -0.76, 1.72), (0.16, 0.14, 0.13), "beak", rnd=0.05)                             # hooked beak
    h.box((0, -0.9, 1.64), (0.11, 0.08, 0.14), "beak", rnd=0.04)
    h.box((0, -0.97, 1.54), (0.08, 0.06, 0.08), "tip", rnd=0.03)
    h.stamp(["n..n"], 0, 1.78, pal={"n": "tip"})
    for s in p.sides():
        nm = side_name(s)
        w = sculpt(p, p.part(nm, motion="flap", pivot=(0.58, -0.1, 1.3)), studs="ts")
        G = glow(p, nm, A)
        w.box((0.74, -0.02, 1.58), (0.18, 0.28, 0.3), "S", rnd=0.12, stud=True)               # hunched shoulder
        folded_wing(p, w, G, (-0.08, 1.4), 0.58, [(a, L, 0.17, [(1.0, "A"), (0.86, "S")]) for a, L in (
            (-20, 1.06), (-42, 1.0), (-64, 0.86))], (0.3, 0.24, "S"))
    t = sculpt(p, p.part("Tail", motion="fan", pivot=(0, 0.62, 0.74)), studs="ts")
    for a in (-28, 28, 0):
        with p.at((0, 0.56, 0.74), (-10, 0, a)):
            t.box((0, 0.22, 0), (0.15, 0.28, 0.09), "S", rnd=0.05)
    return p


@species
def BlazePanda():
    """A rust-red panda cub: cream face mask with tear marks, white-rimmed ears, dark legs and belly, and a huge bushy
    tail as long as its body whose rings glow like embers."""
    A = SPEC["BlazePanda"][5]
    p = chunk_pet("BlazePanda", grow=1.1, C=(255, 244, 226), D=(70, 36, 38), D2=(52, 28, 30), tear=(176, 66, 30),
                  ring=(186, 74, 32), nose=(40, 28, 32), inner=(96, 46, 40))
    v = torso(p, (0, 0.18, 0.84), (0.55, 0.6, 0.46), belly="D")
    legs(p, pal="D", foot="D2", foot_h=0.16)
    h = head(p, (0, -0.56, 1.54), (0.64, 0.46, 0.46))
    for s in p.sides():
        h.paint(s_box((0.5, -0.96, 1.3), (0.24, 0.3, 0.16), rnd=0.06), "C", only="P")          # white cheeks
        h.paint(s_box((0.36, -1.0, 1.9), (0.11, 0.1, 0.06)), "C", only="P")                  # brow spots
        ear(p, s, (0.48, -0.42, 2.12), (0.25, 0.13, 0.26), "C", "inner", tilt=16, taper=0.45, motion="twitch")
    face(p, 0.36, 1.64, EYE, blush=None)
    for s in p.sides():
        h.paint(s_box((0.36, -1.0, 1.36), (0.06, 0.1, 0.1)), "tear", only="C")                 # tear marks
    muzzle(h, (0, -1.1, 1.36), (0.26, 0.17, 0.15), "C")
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.76, 1.0)), studs="ts")
    pts = [(0, 0.74, 0.98), (0, 1.08, 0.98), (0, 1.42, 1.06), (0, 1.7, 1.24), (0, 1.86, 1.5)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        t.cap(a, b, 0.24 + 0.04 * min(i, 2), 0.28 + 0.04 * min(i, 1), "P")
    t.ell((0, 1.92, 1.6), (0.3, 0.3, 0.28), "D")                                              # dark tip
    TG = glow(p, "Tail", A)
    for a, b in zip(pts, pts[1:]):
        move(t, TG, ring_band(a, b, 0.62, 0.085), "A")                                        # ember rings
    return p


@species
def DuneCamel():
    """A sand camel calf on long knobbly legs: a long curved neck carries a big head with long lashes and a soft split
    muzzle; its two red-rock humps glow at the top like little volcanoes."""
    A = SPEC["DuneCamel"][5]
    p = chunk_pet("DuneCamel", grow=1.0, M=(252, 230, 190), pad=(170, 116, 70), lash=(52, 34, 34), nose=(140, 84, 60),
                  R2=(120, 62, 46), inner=(214, 140, 100))
    v = torso(p, (0, 0.24, 1.02), (0.48, 0.62, 0.4), belly="M")
    legs(p, x=0.3, yf=-0.14, yh=0.62, top=0.74, r=0.17, foot="pad", foot_h=0.14)
    G = glow(p, "Body", A)
    for y, w, hh in ((-0.04, 0.36, 0.38), (0.52, 0.34, 0.34)):                               # the two humps
        v.box((0, y, 1.38 + hh * 0.5), (w, w * 0.82, hh * 0.75), "S", rnd=0.2, stud=True, taper=(0.7, 0.7))
        v.paint(s_box((0, y, 1.3), (w + 0.1, w, 0.08)), "R2", only="S")                      # darker rock at the foot
        v.cut(s_cyl((0, y, 1.4 + hh * 1.25), w * 0.52, 0.14))                                # a vent at the top
        G.cyl((0, y, 1.4 + hh * 1.18), w * 0.54, 0.08, "A")
        v.stamp_sides([".G.", "GG.", ".GG", "..G", ".GG"], y, 1.38 + hh * 0.9, pal={"G": "A"}, into=G)   # glowing cracks
    h = sculpt(p, p.part("Head", motion="nod", pivot=(0, -0.44, 1.2)), studs="ts")
    for a, b, ra, rb in (((0, -0.4, 1.1), (0, -0.72, 1.38), 0.26, 0.24), ((0, -0.72, 1.38), (0, -0.84, 1.78), 0.24, 0.23)):
        h.cap(a, b, ra, rb, "P")                                                              # the curved neck
    block(h, (0, -0.98, 2.1), (0.46, 0.42, 0.38), "P", 0.24)
    h.box((0, -1.04, 1.9), (0.5, 0.36, 0.2), "P", rnd=0.18, stud=True)                       # cheeks
    face(p, 0.27, 2.18, EYE, blush="blush")
    for x, mir in ((0.27, False), (-0.27, True)):                                            # long lashes
        h.stamp(["......l", "....l.l", "..l.l..", "lllll.."], x + (0.06 if x > 0 else -0.06), 2.42,
                pal={"l": "lash"}, mirror=mir)
    for s in p.sides():
        e = sculpt(p, p.part(side_name(s, "Ear"), parent="Head", motion="twitch", pivot=(0.4, -0.8, 2.34)))
        e.box((0.46, -0.8, 2.42), (0.12, 0.08, 0.13), "P", rnd=0.05, rot=(0, 30, 0))
        e.paint(s_box((0.46, -0.88, 2.42), (0.06, 0.03, 0.08), rot=(0, 30, 0)), "inner")
    h.box((0, -1.5, 1.92), (0.3, 0.2, 0.22), "M", rnd=0.1)                                    # soft muzzle
    h.stamp(["n....n"], 0, 2.04, pal={"n": "nose"})
    h.stamp(["...m...", "mm.m.mm", "..m.m.."], 0, 1.88, pal={"m": "mouth"})                   # split lip
    h.box((0, -0.86, 2.5), (0.16, 0.14, 0.06), "S", rnd=0.04)                                 # tuft of red hair
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.84, 1.26)))
    t.box((0, 0.9, 1.08), (0.07, 0.07, 0.2), "P", rnd=0.03)
    t.box((0, 0.92, 0.82), (0.1, 0.09, 0.1), "S", rnd=0.04)
    return p
