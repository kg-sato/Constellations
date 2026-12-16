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
