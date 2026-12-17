"""Section 8, Saturnian Ice Rings (Day 16, fat and cute; see tools/art/chunk.py): SnowPenguin, FrostYeti, CrystalWhale,
AuroraStag. White, ice blue and gold; the glowing pieces are ice crystals and aurora light."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chunk import *          # noqa: F401,F403,E402
from walkers import legs, ear, lock          # noqa: E402
from winged import side_name, chain          # noqa: E402
from round import glow, move, s_torus, turns       # noqa: E402

FLAKE = ["..G..",
         "G.G.G",
         ".GGG.",
         "G.G.G",
         "..G.."]
SPOTS = [".GG.......",
         ".GG....GG.",
         ".......GG.",
         "...GG.....",
         "...GG....."]


def crystal(g, c, w, h, lean=(0, 0), pal="S"):
    """a four-sided ice crystal standing on c, half width w, height h, leaning by (deg about x, deg about y)"""
    with g.pet.at(c, (lean[0], lean[1], 45)):
        g.add(s_box((0, 0, h / 2), (w, w, h / 2), taper=(0.22, 0.22)), pal)


@species
def SnowPenguin():
    """A round navy penguin chick on gold feet: white face and bib, gold beak, stubby flippers, and a big striped ice-blue
    scarf with a long swinging end and a glowing snowflake pin."""
    p = chunk_pet("SnowPenguin", grow=1.0, scarf=(84, 196, 255), stripe=(236, 248, 255), beak=(255, 200, 60),
                  B2=(228, 146, 30), foot=(255, 176, 40))
    v = torso(p, (0, 0.12, 0.84), (0.62, 0.56, 0.56), belly="S", rnd=0.34, fat=2)
    v.paint(s_ell((0, -0.56, 0.86), (0.46, 0.3, 0.54)), "S")                                  # the white bib
    for s in p.sides():
        L = post_leg(p, s, "", 0.28, 0.06, 0.34, 0.15, "foot", knee=False, toes=False)
        L.box((0.28, -0.14, 0.07), (0.2, 0.26, 0.07), "foot", rnd=0.03)                        # flat webbed foot
        for dx in (-0.07, 0.07):
            L.cut(s_box((0.28 + dx, -0.4, 0.06), (0.03, 0.07, 0.07)))
        w = sculpt(p, p.part(side_name(s), motion="flap", pivot=(0.62, 0.02, 1.24)))
        w.box((0.68, 0.06, 0.92), (0.08, 0.2, 0.32), "P", rnd=0.06, rot=(0, -12, 0))           # flipper
    v.box((0, 0.08, 1.36), (0.68, 0.58, 0.16), "scarf", rnd=0.15)                             # the scarf
    for z in (1.29, 1.43):
        v.paint(s_box((0, 0.1, z), (0.8, 0.7, 0.025)), "stripe", only="scarf")
    v.box((0.3, -0.62, 1.3), (0.15, 0.1, 0.13), "scarf", rnd=0.05)                            # its knot
    v.stamp(FLAKE, 0.3, 1.3, pal={"G": "S"}, into=glow(p, "Body", (200, 246, 255)))
    sc = sculpt(p, p.part("Scarf", motion="sway", pivot=(0.34, -0.66, 1.2)))
    sc.box((0.38, -0.7, 0.92), (0.14, 0.06, 0.28), "scarf", rnd=0.04)                        # the long end
    for z in (0.84, 1.02):
        sc.paint(s_box((0.38, -0.7, z), (0.2, 0.1, 0.025)), "stripe")
    sc.box((0.38, -0.7, 0.6), (0.13, 0.05, 0.04), "stripe")                                  # fringe
    for dx in (-0.08, 0, 0.08):
        sc.box((0.38 + dx, -0.7, 0.53), (0.025, 0.04, 0.04), "stripe")
    h = head(p, (0, -0.1, 1.78), (0.6, 0.52, 0.46), rnd=0.3)
    h.paint(s_box((0, -0.6, 1.66), (0.47, 0.2, 0.32), rnd=0.14), "S")                         # white face
    h.paint(s_box((0, -0.64, 1.97), (0.09, 0.12, 0.07)), "P")                                  # widow's peak
    face(p, 0.3, 1.74, EYE, blush="blush")
    h.box((0, -0.68, 1.56), (0.15, 0.12, 0.08), "beak", rnd=0.04)
    h.paint(s_box((0, -0.8, 1.5), (0.2, 0.2, 0.025)), "B2", only="beak")
    t = sculpt(p, p.part("Tail", motion="wag", pivot=(0, 0.62, 0.44)))
    t.box((0, 0.74, 0.42), (0.2, 0.12, 0.07), "P", rnd=0.03)
    return p


@species
def FrostYeti():
    """A fluffy white yeti cub: ice-blue face, hands and feet, small dark-blue horns, fur fringes and tufts, huge furry
    arms down to the ground, glowing ice crystals growing on its shoulders and back."""
    S_, A = SPEC["FrostYeti"][4], SPEC["FrostYeti"][5]
    ICE = (150, 230, 255)
    p = chunk_pet("FrostYeti", grow=1.0, fur2=(214, 228, 250), mouth=(46, 60, 120), nose=(56, 84, 160), tooth=(255, 255, 255))
    q = p.pitch
    v = torso(p, (0, 0.16, 1.04), (0.64, 0.52, 0.6), belly="fur2", rnd=0.3, fat=1)
    for x, y in ((0.42, -0.42), (0.14, -0.5), (-0.14, -0.5), (-0.42, -0.42)):                 # fur fringe over the hips
        v.box((x, y, 0.5), (0.13, 0.11, 0.16), "P", taper=(0.35, 0.7), rot=(180, 0, 0))
    for s in p.sides():
        post_leg(p, s, "", 0.34, 0.2, 0.62, 0.25, "P", foot="S", knee=False, ry=0.27, foot_h=0.18)
    BG = glow(p, "Body", ICE)
    for c, w, h_, lean in (((0, 0.5, 1.4), 0.12, 0.44, (-30, 0)), ((0.24, 0.42, 1.44), 0.09, 0.3, (-20, 25)),
                           ((-0.22, 0.46, 1.42), 0.09, 0.34, (-25, -25))):
        crystal(BG, c, w, h_, lean)
    h = head(p, (0, -0.3, 2.0), (0.6, 0.48, 0.46), rnd=0.3)
    h.paint(s_box((0, -0.78, 1.94), (0.42, 0.16, 0.32), rnd=0.14), "S")                       # ice-blue face
    h.box((0, -0.76, 2.32), (0.5, 0.1, 0.08), "P", rnd=0.04)                                  # fur fringe on the brow
    for x in (-0.3, 0, 0.3):
        h.box((x, -0.8, 2.22), (0.11, 0.06, 0.09), "P", taper=(0.3, 0.7), rot=(180, 0, 0))
    h.box((0, -0.26, 2.5), (0.2, 0.2, 0.1), "P", rnd=0.06)                                    # tuft on the crown
    h.box((0, -0.32, 2.62), (0.1, 0.12, 0.08), "P", taper=(0.4, 0.6))
    face(p, 0.24, 1.98, EYE, blush="blush")
    h.box((0, -0.8, 1.84), (0.08, 0.05, 0.05), "nose", rnd=0.02)
    h.stamp(["m......m", ".mmmmmm."], 0, 1.72, pal={"m": "mouth"})
    F = sculpt(p, "HeadFace")
    HG = glow(p, "Head", ICE)
    for s in p.sides():
        F.box((0.12, -0.8, 1.66), (q, q, q), "tooth")                                         # two small fangs
        chain(h, [(0.4, -0.34, 2.36), (0.52, -0.3, 2.56), (0.52, -0.22, 2.72)], [0.11, 0.08, 0.05], "A")   # horns
        HG.box((0.52, -0.22, 2.76), (0.05, 0.05, 0.05), "S")
    for s in p.sides():
        nm = side_name(s, "Arm")
        a = sculpt(p, p.part(nm, motion="pound", pivot=(0.72, 0.06, 1.5)), studs="ts")
        a.box((0.86, 0.06, 1.3), (0.26, 0.3, 0.36), "P", rnd=0.18, stud=True)                  # shoulder and upper arm
        a.box((0.9, -0.04, 0.62), (0.26, 0.3, 0.34), "P", rnd=0.16)                           # forearm
        a.box((0.9, -0.08, 0.15), (0.25, 0.3, 0.15), "S", rnd=0.08)                           # ice-blue hand
        for dx in (-0.1, 0.1):
            a.cut(s_box((0.9 + dx, -0.4, 0.1), (0.028, 0.08, 0.12)))
        lock(a, (1.12, 0.04, 0.92), (0.13, 0.12, 0.17), 120, "P")                             # elbow tufts
        lock(a, (1.12, 0.04, 1.2), (0.12, 0.12, 0.15), 100, "P")
        AG = glow(p, nm, ICE)
        crystal(AG, (0.86, 0.12, 1.62), 0.09, 0.3, (0, 15))
        crystal(AG, (0.98, 0.0, 1.56), 0.07, 0.22, (0, 40))
    t = sculpt(p, p.part("Tail", motion="wag", pivot=(0, 0.62, 0.8)))
    t.ell((0, 0.74, 0.82), (0.2, 0.16, 0.2), "P")
    return p


@species
def CrystalWhale():
    """A floating baby whale cut from cyan crystal: a big blunt head with a happy face, a pale grooved belly, crystal
    flippers, glowing crystal fins on its back, gold flukes and a level gold ring round its middle."""
    S_, A = SPEC["CrystalWhale"][4], SPEC["CrystalWhale"][5]
    CRY = (90, 216, 255)
    p = chunk_pet("CrystalWhale", grow=1.1, P2=(84, 176, 240), P3=(176, 232, 255), groove=(186, 222, 246), gold=A,
                  gold2=(232, 170, 50), eye=(24, 40, 80), mouth=(40, 70, 120))
    v = sculpt(p, p.part("Body", motion="swim"), studs="ts")
    v.box((0, -0.04, 1.02), (0.76, 0.84, 0.66), "P", rnd=0.4, stud=True)                     # the big blunt head
    v.box((0, 0.6, 1.3), (0.46, 0.34, 0.36), "P", rnd=0.24, stud=True)                       # the back rises to the tail
    v.paint(s_fn((-2, -2, 0), (2, 2, 0.8), lambda X, Y, Z: Z < 0.74), "S")                     # pale belly
    for z in (0.47, 0.58):
        v.paint(s_box((0, -0.7, z), (0.52, 0.3, 0.02)), "groove", only="S")
    v.paint(s_box((0, -0.3, 1.66), (0.5, 0.5, 0.06), rnd=0.2), "P3", only="P")               # light on the crown
    face(p, 0.42, 1.06, EYE, blush="blush", parent="Body")
    v.stamp(["m........m", ".mmmmmmmm."], 0, 0.84, pal={"m": "mouth"})
    BG = glow(p, "Body", CRY)
    for c, w, h_, lean in (((0, -0.2, 1.52), 0.17, 0.74, (-10, 0)), ((0.3, 0.0, 1.5), 0.12, 0.5, (-10, 24)),
                           ((-0.3, 0.0, 1.5), 0.12, 0.5, (-10, -24)), ((0, 0.3, 1.5), 0.12, 0.44, (-28, 0))):
        crystal(BG, c, w, h_, lean)
    for s in p.sides():
        nm = side_name(s, "Fin")
        f = sculpt(p, p.part(nm, motion="flap", pivot=(0.72, -0.3, 0.92)))
        f.box((0.98, -0.22, 0.84), (0.28, 0.18, 0.07), "P2", rnd=0.05, rot=(0, 25, 0))
        crystal(glow(p, nm, CRY), (1.18, -0.22, 0.7), 0.06, 0.16, (0, 100))
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.86, 1.3)), studs="ts")
    t.box((0, 1.04, 1.34), (0.3, 0.26, 0.24), "P", rnd=0.12)
    t.box((0, 1.3, 1.44), (0.21, 0.2, 0.18), "P", rnd=0.08)
    for s in p.sides():
        with p.at((0, 1.46, 1.52), (14, 0, 0)):
            t.box((0.36, 0.08, 0), (0.36, 0.15, 0.065), "gold", rot=(0, 0, 24), rnd=0.05)        # gold fluke
            t.paint(s_box((0.42, 0.22, 0), (0.36, 0.05, 0.1), rot=(0, 0, 24)), "gold2", only="gold")
    r = sculpt(p, p.part("Ring", motion="spin", pivot=(0, -0.04, 0.62)))
    r.add(s_torus((0, -0.04, 0.62), 1.16, 0.08, 0.065), "gold")                                # Saturn's ring, level
    RG = glow(p, "Ring", A)
    for k in range(6):
        a = math.radians(30 + 60 * k)
        RG.box((1.16 * math.cos(a), -0.04 + 1.16 * math.sin(a), 0.62), (0.08, 0.08, 0.08), "A", rot=(0, 0, 45))
    turns(p, "Ring")
    return p


@species
def AuroraStag():
    """The Secret of the ice rings: a white fawn-faced stag with huge branching crystal antlers that glow from aurora cyan
    to violet at the tips, aurora spots on its flanks, a fluffy chest ruff and violet hooves."""
    S_, A = SPEC["AuroraStag"][4], SPEC["AuroraStag"][5]
    p = chunk_pet("AuroraStag", grow=1.0, C=(255, 255, 255), hoof=(150, 118, 220), nose=(70, 60, 110), inner=(255, 200, 230),
                  M=(245, 248, 255))
    v = torso(p, (0, 0.2, 0.94), (0.52, 0.62, 0.44), belly="C")
    legs(p, x=0.33, yf=-0.18, yh=0.58, top=0.62, r=0.19, foot="hoof", toes=False, foot_h=0.16)
    v.stamp_sides(SPOTS, 0.3, 1.14, pal={"G": "S"}, into=glow(p, "Body", S_))
    v.stamp_sides(["GG.......", "GG...GG..", "......GG.", "...GG....", "...GG...."], 0.3, 0.86, pal={"G": "A"},
                  into=glow(p, "Body", A, "2"))
    v.box((0, -0.44, 1.02), (0.38, 0.12, 0.24), "C", rnd=0.08)                                # chest ruff
    for x in (-0.22, 0, 0.22):
        v.box((x, -0.48, 0.78), (0.12, 0.1, 0.14), "C", taper=(0.35, 0.7), rot=(180, 0, 0))
    h = head(p, (0, -0.56, 1.76), (0.54, 0.46, 0.44))
    h.box((0, -0.3, 1.4), (0.34, 0.28, 0.3), "P", rnd=0.12)                                   # short thick neck
    face(p, 0.32, 1.86, EYE, blush="blush")
    h.box((0, -1.04, 1.52), (0.25, 0.16, 0.17), "M", rnd=0.08)                                # soft muzzle
    h.box((0, -1.2, 1.62), (0.1, 0.04, 0.05), "nose", rnd=0.02)
    h.stamp(["m....m", ".mmmm."], 0, 1.44, pal={"m": "nose"})
    for s in p.sides():
        ear(p, s, (0.62, -0.46, 2.0), (0.11, 0.08, 0.2), "P", "inner", tilt=62, taper=0.4, motion="twitch")
    G1, G2 = glow(p, "Head", S_), glow(p, "Head", A, "2")
    G2.box((0, -1.02, 2.0), (0.06, 0.04, 0.06), "A", rot=(0, 45, 0))                          # forehead gem
    for s in p.sides():
        h.box((0.24, -0.44, 2.22), (0.11, 0.11, 0.06), "C", rnd=0.03)                         # burr
        for a, b, ra, rb in (((0.24, -0.44, 2.22), (0.44, -0.32, 2.6), 0.13, 0.11), ((0.44, -0.32, 2.6), (0.62, -0.16, 2.96), 0.11, 0.09),
                             ((0.62, -0.16, 2.96), (0.6, 0.02, 3.22), 0.09, 0.07), ((0.32, -0.4, 2.4), (0.36, -0.7, 2.62), 0.09, 0.065),
                             ((0.5, -0.28, 2.72), (0.82, -0.36, 2.9), 0.085, 0.06), ((0.62, -0.16, 2.96), (0.88, -0.08, 3.14), 0.08, 0.06),
                             ((0.56, -0.1, 3.1), (0.42, -0.12, 3.28), 0.07, 0.055)):
            G1.cap(a, b, ra, rb, "S")
    for s in p.sides():                                                                       # the tips turn violet
        move(G1, G2, s_fn((0.1, -0.9, 2.84), (1.0, 0.3, 3.4), lambda X, Y, Z: Z >= 2.84), "A")
    t = sculpt(p, p.part("Tail", motion="wag", pivot=(0, 0.8, 1.2)))
    t.box((0, 0.9, 1.28), (0.15, 0.1, 0.15), "C", rnd=0.05, rot=(-30, 0, 0))
    return p


# ------------------------------------------------------------------------------------------------ Day 17, wave 1

from winged import bird_leg, folded_wing, blocks          # noqa: E402
from round import EYE_L, s_slab          # noqa: E402
import numpy as np          # noqa: E402

SOFT = ["SS.....SS...",
        "SS.....SS..S",
        "...SS.....SS",
        "...SS.......",
        "........SS..",
        ".SS.....SS..",
        ".SS........."]


@species
def RingletSeal():
    """A butter-cream harp-seal pup lying on its tummy: a fat round body with soft spots, a round head with huge black
    eyes, a small dark nose and whiskers, four flippers for legs, and a tiny gold Saturn balanced on the tip of its
    nose."""
    p = chunk_pet("RingletSeal", grow=1.0, C=(255, 250, 238), flip=(232, 204, 146), gold=(255, 210, 90),
                  gold2=(226, 160, 44), planet=(255, 186, 96), band=(232, 132, 60), whisk=(170, 140, 100),
                  claw=(206, 176, 132))
    v = torso(p, (0, 0.34, 0.54), (0.6, 0.84, 0.48), belly="C", rnd=0.36, fat=1)
    v.box((0, 1.1, 0.4), (0.42, 0.36, 0.32), "P", rnd=0.24)                                  # the body tapers back
    v.stamp_sides(SOFT, 0.44, 0.68, pal={"S": "S"})
    v.stamp(["SS....SS", "SS....SS", "...SS...", "...SS...", "SS.....S", "SS......"], 0, 0.5, pal={"S": "S"}, side="top")
    for s in p.sides():
        F = p.part(side_name(s, "LegF"), motion="leg", pivot=(0.54, -0.22, 0.36))
        F.ball = 0.01                                                                         # hinge inside the body
        f = sculpt(p, F)
        f.cap((0.5, -0.22, 0.34), (0.8, -0.36, 0.1), 0.15, 0.12, "flip", flat=(1, 1, 0.6))      # front flipper
        f.box((0.84, -0.4, 0.07), (0.16, 0.13, 0.06), "flip", rnd=0.04, rot=(0, 0, -25))
        for dx in (-0.06, 0.02, 0.1):
            f.box((0.84 + dx, -0.52 + 0.4 * dx, 0.1), (0.022, 0.03, 0.03), "claw")
        H = p.part(side_name(s, "LegH"), motion="leg", pivot=(0.18, 1.32, 0.24))
        H.ball = 0.01
        b = sculpt(p, H)
        b.box((0.2, 1.5, 0.12), (0.12, 0.2, 0.08), "flip", rnd=0.05, rot=(0, 0, -12))           # hind flipper
        b.box((0.24, 1.76, 0.08), (0.17, 0.14, 0.06), "flip", rnd=0.04, rot=(0, 0, -12))
        b.cut(s_box((0.26, 1.92, 0.08), (0.03, 0.08, 0.1), rot=(0, 0, -12)))                   # two lobes
    h = head(p, (0, -0.46, 1.22), (0.58, 0.5, 0.48), rnd=0.34, pivot=(0, -0.3, 0.9))
    face(p, 0.31, 1.4, EYE_L, blush="blush")
    muzzle(h, (0, -1.08, 0.9), (0.22, 0.12, 0.11), "C", nose_w=0.4, mouth=False)
    h.stamp(["w.......w", "..w...w..", "w.......w"], 0, 0.9, pal={"w": "whisk"})
    r = sculpt(p, p.part("Ring", parent="Head", motion="spin", pivot=(0, -1.22, 1.1)))
    r.ell((0, -1.22, 1.1), (0.13, 0.13, 0.13), "planet")                                      # the tiny Saturn
    r.paint(s_box((0, -1.22, 1.13), (0.2, 0.2, 0.03)), "band")
    with p.at((0, -1.22, 1.1), (0, 12, 0)):
        r.add(s_torus((0, 0, 0), 0.22, 0.045, 0.035), "gold")
        r.paint(s_torus((0, 0, 0), 0.18, 0.012, 0.05), "gold2")
    t = sculpt(p, p.part("Tail", motion="wag", pivot=(0, 1.38, 0.36)))
    t.box((0, 1.48, 0.38), (0.12, 0.08, 0.08), "P", rnd=0.04)
    return p


@species
def HollyCardinal():
    """A round red cardinal: a tall pointed crest topped with snow, a black face mask round a big orange beak, red wings
    with darker bars, and a tail of three long feathers tipped with icicles."""
    p = chunk_pet("HollyCardinal", grow=1.0, P2=(176, 24, 40), P3=(250, 96, 96), beak=(255, 142, 40), B2=(222, 98, 28),
                  snow=(250, 252, 255), ice=(176, 226, 255), leg=(160, 100, 84), talon=(84, 56, 60))
    v = torso(p, (0, 0.1, 0.92), (0.6, 0.56, 0.46), motion="hover")
    v.paint(s_box((0, -0.5, 0.9), (0.42, 0.3, 0.4), rnd=0.1), "P3")                           # lighter breast
    for s in p.sides():
        bird_leg(p, s, 0.3, 0.04, 0.56, 0.19, "P2", "leg", "talon")
    h = head(p, (0, -0.14, 1.78), (0.58, 0.52, 0.46))
    face(p, 0.36, 1.84, EYE, blush="blush")
    h.paint(s_box((0, -0.7, 1.54), (0.5, 0.2, 0.13), rnd=0.06), "S")                         # the black mask
    h.paint(s_box((0, -0.7, 1.76), (0.15, 0.2, 0.12)), "S")
    h.paint(s_box((0, -0.7, 1.38), (0.26, 0.2, 0.08), rnd=0.04), "S")
    h.box((0, -0.76, 1.62), (0.17, 0.14, 0.14), "beak", rnd=0.05)                             # big cone beak
    h.box((0, -0.92, 1.6), (0.1, 0.08, 0.09), "beak", rnd=0.03)
    h.paint(s_box((0, -0.9, 1.52), (0.2, 0.2, 0.04)), "B2", only="beak")
    for c, half in (((0, -0.24, 2.32), (0.26, 0.28, 0.14)), ((0, -0.12, 2.52), (0.19, 0.22, 0.12)),
                    ((0, 0.0, 2.7), (0.13, 0.16, 0.1)), ((0, 0.1, 2.84), (0.08, 0.1, 0.08))):
        h.box(c, half, "P", rnd=0.05)                                                         # tall pointed crest
    h.paint(s_fn((-1, -1, 2.62), (1, 1, 3.0), lambda X, Y, Z: Z > 2.64 - 0.4 * Y), "snow")    # snow on its crest
    h.box((0, -0.16, 2.62), (0.16, 0.1, 0.06), "snow", rnd=0.04)
    for s in p.sides():
        nm = side_name(s)
        w = sculpt(p, p.part(nm, motion="flap", pivot=(0.58, -0.2, 1.16)), studs="ts")
        folded_wing(p, w, glow(p, nm, (255, 255, 255)), (-0.14, 1.12), 0.58, [(a, L, 0.16, [(1.0, "P2"), (0.62, pal)])
                    for a, L, pal in ((-8, 1.0, "P"), (-30, 0.96, "P2"), (-55, 0.82, "P"))], (0.22, 0.2, "P"))
    t = sculpt(p, p.part("Tail", motion="fan", pivot=(0, 0.6, 0.84)), studs="ts")
    for a in (-26, 26, 0):
        with p.at((0, 0.56, 0.84), (-24, 0, a)):
            t.box((0, 0.34, 0), (0.15, 0.36, 0.08), "P2", rnd=0.05)
            t.box((0, 0.68, -0.02), (0.13, 0.06, 0.07), "ice", rnd=0.02)                     # frosted tip
            t.box((0, 0.7, -0.16), (0.05, 0.05, 0.11), "ice", taper=(0.25, 0.25), rot=(180, 0, 0))   # icicle
    return p


@species
def GlacierOx():
    """A caramel musk ox calf under a dome of shaggy hair that hangs nearly to the ground: a cream saddle, cream horns
    that curl down the sides of its face, a snow cap on its head and glowing icicles hanging in its coat."""
    A = SPEC["GlacierOx"][5]
    p = chunk_pet("GlacierOx", grow=1.08, C=(250, 236, 214), hair=(132, 80, 48), hair2=(112, 66, 40), D=(86, 54, 38), snow=(252, 254, 255),
                  M=(226, 186, 146), horn2=(214, 192, 160), nose=(62, 42, 38))
    v = torso(p, (0, 0.22, 1.0), (0.58, 0.66, 0.48), rnd=0.3, fat=1)
    v.box((0, -0.1, 1.38), (0.5, 0.42, 0.22), "P", rnd=0.2, stud=True)                       # shoulder hump
    v.paint(s_box((0, 0.42, 1.48), (0.75, 0.34, 0.14), rnd=0.08), "C", only="P")             # cream saddle
    legs(p, x=0.33, yf=-0.18, yh=0.62, top=0.62, r=0.2, foot="D", foot_h=0.14)
    v.box((0, 0.22, 0.76), (0.7, 0.76, 0.4), "hair", rnd=0.16)                               # the long coat
    v.box((0, 0.22, 1.16), (0.66, 0.72, 0.12), "hair", rnd=0.1)
    v.stamp_sides([".H...H...H...H...H...H.", ".H...H...H...H...H...H.", "...H...H...H...H...H...",
                   "...H...H...H...H...H..."] * 3, 0.22, 0.74, pal={"H": "hair2"})                # strands
    G = glow(p, "Body", A)
    for s in p.sides():
        for k, y in enumerate((-0.44, -0.17, 0.1, 0.37, 0.64, 0.9)):
            lock(v, (0.66, y, 0.3), (0.14, 0.12, 0.2), 180, "hair" if k % 2 else "hair2")    # shaggy fringe
        for y in (-0.3, 0.24, 0.78):
            G.box((0.72, y, 0.4), (0.065, 0.065, 0.17), "A", taper=(0.15, 0.15), rot=(180, 0, 0))   # icicles
    for x in (-0.44, -0.15, 0.15, 0.44):
        lock(v, (x, -0.5, 0.3), (0.14, 0.12, 0.2), 180, "hair")
        lock(v, (x, 0.94, 0.3), (0.14, 0.12, 0.2), 180, "hair")
    for x in (-0.3, 0.3):
        G.box((x, -0.56, 0.4), (0.065, 0.065, 0.17), "A", taper=(0.15, 0.15), rot=(180, 0, 0))
        G.box((x, 1.0, 0.4), (0.065, 0.065, 0.17), "A", taper=(0.15, 0.15), rot=(180, 0, 0))
    h = head(p, (0, -0.7, 1.4), (0.52, 0.42, 0.42), pivot=(0, -0.4, 1.2))
    face(p, 0.27, 1.5, EYE, blush="blush")
    muzzle(h, (0, -1.16, 1.14), (0.27, 0.14, 0.15), "M", nose_w=0.5)
    h.box((0, -0.92, 0.94), (0.26, 0.16, 0.12), "hair", rnd=0.06, taper=(0.6, 0.8), rot=(180, 0, 0))   # beard
    h.box((0, -0.64, 1.86), (0.46, 0.22, 0.08), "C", rnd=0.04)                                # horn boss
    for s in p.sides():
        chain(h, [(0.36, -0.64, 1.84), (0.6, -0.62, 1.74), (0.7, -0.68, 1.48), (0.8, -0.84, 1.4)],
              [0.12, 0.11, 0.09, 0.065], "C")                                                 # horn curls down
        h.paint(s_ell((0.8, -0.84, 1.4), 0.12), "horn2", only="C")
    h.ell((0, -0.66, 1.96), (0.3, 0.24, 0.13), "snow")                                          # snow cap
    h.ell((0.06, -0.7, 2.08), (0.17, 0.14, 0.1), "snow")
    t = sculpt(p, p.part("Tail", motion="wag", pivot=(0, 0.86, 1.1)))
    t.box((0, 0.94, 1.0), (0.12, 0.09, 0.16), "hair", rnd=0.05)
    return p


@species
def IcefallKoi():
    """An orange and white koi swimming through the air: a fat round body with a white belly and saddle patches, gold
    scales on its flanks, barbels, big white fan fins, a long white veil tail streaked with orange and a glowing
    ice-crystal back fin."""
    p = chunk_pet("IcefallKoi", grow=1.0, gold=(255, 214, 90), fin=(255, 246, 240), fin2=(255, 150, 96),
                  mouth=(170, 50, 40), lip=(255, 160, 120))
    ICE = (120, 214, 255)
    v = sculpt(p, p.part("Body", motion="swim"), studs="ts")
    v.box((0, -0.08, 1.0), (0.56, 0.76, 0.56), "P", rnd=0.32, stud=True)                      # the fat body
    v.box((0, 0.74, 1.04), (0.38, 0.34, 0.38), "P", rnd=0.2, stud=True)
    v.box((0, 1.06, 1.06), (0.24, 0.2, 0.24), "P", rnd=0.1)
    v.paint(s_fn((-2, -2, 0), (2, 2, 0.84), lambda X, Y, Z: Z < 0.8 + 0.1 * np.maximum(Y, 0)), "S")      # white belly
    v.paint(s_box((0, -0.86, 0.9), (0.5, 0.14, 0.26), rnd=0.1), "S")                          # white lower face
    for y in (-0.06, 0.66):
        v.paint(s_box((0, y, 1.54), (0.3, 0.16, 0.14), rnd=0.06), "S")                       # white saddle patches
    v.stamp_sides(["gg....gg....gg....", "gg....gg....gg....", "...gg....gg....gg.", "...gg....gg....gg.",
                   "gg....gg....gg....", "gg....gg....gg...."], 0.3, 1.14, pal={"g": "gold"})   # gold scales
    face(p, 0.36, 1.12, EYE, blush="blush", parent="Body")
    v.stamp([".mm.", "m..m", ".mm."], 0, 0.82, pal={"m": "mouth"})
    for s in p.sides():
        v.cap((0.2, -0.82, 0.82), (0.34, -1.0, 0.68), 0.05, 0.045, "lip")                     # barbel
    BG = glow(p, "Body", ICE)
    for c, w, h_, lean in (((0, -0.22, 1.5), 0.13, 0.5, (-20, 0)), ((0, 0.12, 1.5), 0.15, 0.66, (-28, 0)),
                           ((0, 0.46, 1.36), 0.11, 0.44, (-36, 0)), ((0.12, 0.1, 1.48), 0.08, 0.3, (-20, 30)),
                           ((-0.12, 0.1, 1.48), 0.08, 0.3, (-20, -30))):
        crystal(BG, c, w, h_, lean)                                                           # ice-crystal back fin
    for s in p.sides():
        nm = side_name(s, "Fin")
        f = sculpt(p, p.part(nm, motion="flap", pivot=(0.56, -0.36, 0.84)))
        with p.at((0.56, -0.36, 0.84), (0, 0, -28)):                                          # a fan swept back off the flank
            fan = s_slab([(-0.04, 0.1), (0.2, -0.14), (0.62, -0.28), (0.82, -0.02), (0.66, 0.26), (0.24, 0.24)], 0.07, 0.07)
            f.add(fan, "fin")
            for k in (0.36, 0.6):
                f.paint(s_all(fan, s_box((0.07, k, 0), (0.2, 0.04, 0.4))), "fin2")
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 1.16, 1.06)), studs="ts")
    t.box((0, 1.22, 1.06), (0.18, 0.12, 0.2), "P", rnd=0.06)
    for tip, r0, r1 in (((0, 2.3, 1.74), 0.13, 0.27), ((0, 2.62, 1.3), 0.14, 0.3), ((0, 2.5, 0.74), 0.14, 0.3),
                        ((0, 2.16, 0.38), 0.12, 0.24)):
        t.cap((0, 1.26, 1.06), tip, r0, r1, "fin", flat=(0.45, 1, 1))                         # the long veil
    t.paint(s_ell((0, 1.3, 1.06), (0.4, 0.5, 0.5)), "P", only="fin")
    for y in (1.84, 2.2):
        t.paint(s_box((0, y, 1.14), (0.3, 0.05, 1.0)), "fin2", only="fin")                   # orange streaks
    return p
