"""Section 14, World Tree (Day 18 wave 3, fat and cute; see tools/art/chunk.py): SapdropGecko, DewdropCapybara,
FruitbeakToucan, BlossomSloth, SunfurMonkey, LanternFirefly, LeafsailAnt, CrownQuetzal, RunetailSquirrel
(docs/DAY17_SECTIONS_PETS_DESIGN.md 2.2). Life on a tree bigger than galaxies: bright animals with bark, moss, leaves
and blossoms; the glowing pieces are amber sap, dew, mushroom light, star light, lantern gold and green comet fire. The
rarity marks of the top rarities come from marks.py."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chunk import *          # noqa: F401,F403,E402
from walkers import legs, ear          # noqa: E402
from winged import side_name, folded_wing, bird_leg, chain, poly          # noqa: E402
from round import glow, move, s_torus          # noqa: E402
from round import EYE_L          # noqa: E402
from marks import halo, light_wings, constellation, orbit_star          # noqa: E402
from marks import eternal_loop, space_window, planets, supreme_regalia, rainbow_edges          # noqa: E402

BARK, BARK2 = (124, 84, 54), (92, 60, 40)          # World Tree bark (section trim 120,80,50)
MUSH = (170, 255, 130)                              # the section's glowing mushroom caps
LEAF = ["...LL",                                    # a tiny leaf seen from the side (in the gecko's amber drop)
        "..LLL",
        ".LLL.",
        "LLL..",
        "L...."]
EYE_CALM = ["LLLLL",                                # half-closed, calm: the upper lid over the top of the eye
            "LLLLL",
            "#WW##",
            "#####",
            ".###."]
SPOTS = ["....ss..........",
         "....ss.....ss...",
         "...........ss...",
         ".ss.............",
         ".ss......ss.....",
         ".........ss...ss",
         "..............ss",
         "....ss..........",
         "....ss.....ss...",
         "...........ss...",
         ".ss.............",
         ".ss.......ss....",
         "..........ss...."]
RUNES = [["G...G", ".G.G.", "..G..", "..G..", "..G.."],          # glowing runes for the squirrel's comet tail
         ["GGG..", "G..G.", "GGG..", "G.G..", "G..G."],
         ["G.G..", "GG.G.", "G..G.", "G....", "G...."],
         [".G.", "GGG", ".G.", ".G.", ".G."]]


def splay_leg(p, s, tag, hip, elbow, foot, r0, r1, pal="P", pad="pad", aim=45, spread=80, toe=0.17, pad_r=0.085):
    """a splayed lizard leg Leg<tag><L|R> (motion leg, one part): a fat capsule from the hip (inside the body) out to
    the elbow and down to the foot on the ground, and four toes fanned out round `aim` (degrees from +X toward the
    front), each ending in a round flat toe pad. Build the +X side, inside `for s in p.sides()`"""
    u = p.part("Leg" + tag + ("L" if s > 0 else "R"), parent="Body", motion="leg", pivot=hip)
    u.ball = 0.01
    v = sculpt(p, u)
    v.cap(hip, elbow, r0, r1, pal)
    v.cap(elbow, (foot[0], foot[1], 0.1), r1, 0.9 * r1, pal)
    v.ell((foot[0], foot[1], 0.07), (1.1 * r1, 1.1 * r1, 0.07), pal)
    for k in range(4):
        a = math.radians(aim - spread / 2 + spread * k / 3)
        tip = (foot[0] + toe * math.cos(a), foot[1] - toe * math.sin(a), 0.045)
        v.cap((foot[0], foot[1], 0.05), tip, 0.05, 0.045, pal)
        v.cyl(tip, pad_r, 0.07, pad)                                                          # the round toe pad
    return v


def ant_legs(p, v, hips, out, up, r0, r1, pal="leg", tip="tip"):
    """six legs: hips = [(x, y, z)] front, middle, back on the +X side. The front and back legs are the parts LegF /
    LegH (motion leg), the middle one is sculpted onto the Body v (the scuttler rule, as s12.scuttler_legs); the knee
    sits out / up from the hip, the pointed foot a little further out, on the ground"""
    for s in p.sides():
        for k, (x, y, z) in enumerate(hips):
            dy = (k - 1) * 0.2                                                  # the front leg reaches forward, the back one back
            knee, foot = (x + out, y + dy, z + up), (x + 1.3 * out, y + 1.8 * dy, 0.7 * r1)
            if k == 1:
                w = v
            else:
                u = p.part("Leg" + ("F" if k == 0 else "H") + ("L" if s > 0 else "R"), parent="Body", motion="leg",
                           pivot=(x, y, z))
                u.ball = 0.01
                w = sculpt(p, u)
            w.cap((x, y, z), knee, r0, r1, pal)
            w.cap(knee, foot, r1, 0.7 * r1, pal)
            w.paint(s_ell(foot, 1.6 * r1), tip, only=pal)


def flower(v, c, r, pal="petal", heart="heart", tilt=(0, 0, 0)):
    """a five-petal blossom of radius r centred at c, facing up (turned by tilt), with a round heart"""
    with v.pet.at(c, tilt):
        for k in range(5):
            a = math.radians(90 + 72 * k)
            v.ell((0.55 * r * math.cos(a), 0.55 * r * math.sin(a), 0), (0.5 * r, 0.5 * r, 0.3 * r), pal)
        v.ell((0, 0, 0.08 * r), (0.32 * r, 0.32 * r, 0.3 * r), heart)


def leaf(v, c, size, rot, pal="leaf"):
    """a flat pointed leaf: an ellipsoid long along its own y, thin along z, turned by rot"""
    v.ell(c, (0.45 * size, size, 0.16 * size), pal, rot=rot)


def tail_stars(pts, q):
    """the Celestial constellation along a tail seen from the side: star dots at pts (design (y, z) points on the
    tail's centre line) joined by lines, as marks.constellation stars in cells. Returns (stars, centre y, centre z)"""
    ys, zs = [y for y, _ in pts], [z for _, z in pts]
    y0, z1 = min(ys), max(zs)
    stars = [(int(round((y - y0) / q)), int(round((z1 - z) / q))) for y, z in pts]
    cy = y0 + (max(c for c, _ in stars) + min(c for c, _ in stars)) / 2 * q
    cz = z1 - (max(r for _, r in stars) + min(r for _, r in stars)) / 2 * q
    return stars, cy, cz


# ------------------------------------------------------------------------------------------------ Legendary

@species
def SapdropGecko():
    """An electric-blue gecko with a cream belly: a long low body on four short splayed legs whose toes end in round
    cream pads, a wide flat head with huge bulging eyes and a wide smile, darker blue spots on its back, and a fat
    tail that rises behind it into a big glowing drop of amber sap, round below and pointed on top, with a tiny green
    leaf caught inside (the Legendary outline prop)."""
    A = SPEC["SapdropGecko"][5]
    p = chunk_pet("SapdropGecko", grow=1.0, P2=(22, 100, 186), pad=(255, 228, 176), mouth=(16, 40, 92),
                  nose=(14, 56, 116), leaf=(60, 170, 60), blush=(255, 150, 190))
    v = torso(p, (0, 0.26, 0.56), (0.5, 0.6, 0.3), belly="S", rnd=0.26)
    v.stamp(SPOTS, 0, 0.3, pal={"s": "P2"}, side="top")
    for s in p.sides():
        splay_leg(p, s, "F", (0.34, -0.14, 0.5), (0.66, -0.2, 0.42), (0.76, -0.32, 0.0), 0.15, 0.13, aim=55)
        splay_leg(p, s, "H", (0.34, 0.64, 0.5), (0.66, 0.7, 0.42), (0.76, 0.82, 0.0), 0.15, 0.13, aim=-15)
    h = head(p, (0, -0.7, 0.82), (0.62, 0.46, 0.36), rnd=0.26, cheeks=1, pivot=(0, -0.42, 0.66))
    for s in p.sides():
        h.ell((0.34, -0.94, 1.14), (0.26, 0.26, 0.25), "P")                                 # the bulging eye mounds
    face(p, 0.34, 1.14, EYE_L, blush="blush")
    h.stamp(["n....n"], 0, 0.86, pal={"n": "nose"})
    h.stamp(["m............m", ".mmmmmmmmmmmm."], 0, 0.62, pal={"m": "mouth"})               # the wide smile
    h.stamp(["..ss....ss..", "..ss....ss..", "............", ".....ss.....", ".....ss....."], 0, -0.5,
            pal={"s": "P2"}, side="top")
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.8, 0.56)), studs="ts")
    chain(t, [(0, 0.76, 0.54), (0, 1.12, 0.6), (0, 1.4, 0.8), (0, 1.56, 1.06), (0, 1.6, 1.32)],
          [0.28, 0.27, 0.23, 0.18, 0.12], "P")                                                # the fat tail rises
    t.stamp(["ss....", "ss..ss", "....ss", "......", ".ss...", ".ss..."], 0, 1.16, pal={"s": "P2"}, side="top")
    G = glow(p, "Tail", A)
    G.cap((0, 1.62, 1.56), (0, 1.58, 2.08), 0.3, 0.02, "A")                                   # the drop of amber sap
    G.stamp(LEAF, 1.62, 1.56, pal={"L": "leaf"}, into=t, side="left")                         # with a leaf caught inside
    G.stamp(LEAF, 1.62, 1.56, pal={"L": "leaf"}, into=t, side="right", mirror=True)
    return p


# ------------------------------------------------------------------------------------------------ Mythic

@species
def DewdropCapybara():
    """A calm tan capybara: a fat barrel body on four stumpy legs, a big square head with a deep blunt muzzle, calm
    half-closed eyes and small round ears; a crown of leaves on its head holds a big glowing dewdrop like a ball
    balanced there (the Mythic crown), a patch of moss on its back grows three small glowing mushrooms, and two tiny
    birds, one blue and one yellow, ride on its shoulders."""
    A = SPEC["DewdropCapybara"][5]
    p = chunk_pet("DewdropCapybara", grow=1.0, P2=(176, 132, 86), muz=(160, 118, 76), nose=(62, 42, 34),
                  mouth=(96, 60, 46), lid=(184, 142, 94), foot=(126, 90, 62), inner=(150, 106, 72), moss=(112, 178, 72),
                  moss2=(80, 148, 58), leaf=(96, 196, 84), leaf2=(56, 150, 66), stalk=(250, 240, 214),
                  bird=(110, 176, 250), bird2=(255, 214, 96), beak=(255, 150, 60))
    v = torso(p, (0, 0.22, 0.9), (0.62, 0.72, 0.5), belly="S", rnd=0.34)
    legs(p, x=0.38, yf=-0.22, yh=0.64, top=0.5, r=0.2, foot="foot", foot_h=0.12, knee=False)
    v.paint(s_ell((0, 0.42, 1.42), (0.5, 0.5, 0.14)), "moss")                                # the moss patch on its back
    for x, y in ((0.26, 0.3), (-0.3, 0.56), (0.1, 0.72), (-0.12, 0.2)):
        v.ell((x, y, 1.42), (0.1, 0.1, 0.07), "moss2")
    MG = glow(p, "Body", MUSH)
    for x, y, ht in ((0.28, 0.62, 0.18), (-0.22, 0.44, 0.24), (0.02, 0.82, 0.14)):          # three glowing mushrooms
        v.cyl((x, y, 1.4 + ht / 2), 0.05, ht, "stalk")
        MG.ell((x, y, 1.42 + ht), (0.12, 0.12, 0.07), "A")
    for (x, y), pal in (((0.26, -0.06), "bird"), ((-0.24, 0.06), "bird2")):                  # two tiny birds ride it
        v.ell((x, y, 1.5), (0.12, 0.15, 0.11), pal)
        v.ell((x, y - 0.08, 1.64), (0.09, 0.09, 0.09), pal)
        v.box((x, y - 0.18, 1.63), (0.03, 0.04, 0.025), "beak")
        v.box((x, y + 0.16, 1.54), (0.05, 0.06, 0.03), pal, rot=(-25, 0, 0))                  # the tail
        for dx in (-0.05, 0.05):
            v.box((x + dx, y - 0.15, 1.67), (0.02, 0.02, 0.02), "eye")
    h = head(p, (0, -0.8, 1.44), (0.52, 0.48, 0.44), rnd=0.22, cheeks=1, pivot=(0, -0.5, 1.2))
    h.box((0, -1.32, 1.24), (0.44, 0.2, 0.28), "muz", rnd=0.12, stud=True)                    # the deep square muzzle
    face(p, 0.3, 1.66, EYE_CALM, pal={"L": "lid"})
    h.stamp(["nn....nn", "nn....nn"], 0, 1.42, pal={"n": "nose"})
    h.stamp(["m......m", ".mmmmmm."], 0, 1.12, pal={"m": "mouth"})
    for s in p.sides():
        e = sculpt(p, p.part(side_name(s, "Ear"), parent="Head", motion="twitch", pivot=(0.36, -0.5, 1.86)))
        e.ell((0.38, -0.5, 1.96), (0.12, 0.08, 0.11), "P")
        e.paint(s_ell((0.38, -0.58, 1.96), (0.07, 0.03, 0.07)), "inner")
    C = (0, -0.84, 1.9)                                                                        # the leaf crown
    for k in range(9):
        with p.at(C, (0, 0, 40 * k)):
            leaf(h, (0.24, 0, 0.12), 0.16, (0, 28, 90), "leaf" if k % 2 else "leaf2")
    glow(p, "Head", A).ell((C[0], C[1], C[2] + 0.3), 0.26, "A")                               # the dewdrop in it
    return p


# ------------------------------------------------------------------------------------------------ Sacred

@species
def FruitbeakToucan():
    """A round blue-black toucan: a white bib up to its cheeks, lime skin round its big eyes, a huge orange beak as
    large as its body with green stripes, folded wings with a blue sheen, a square tail with orange-red undertail
    feathers, blue feet, and the thin gold halo of the Sacred pets."""
    p = chunk_pet("FruitbeakToucan", grow=1.0, P2=(56, 66, 120), bib=(252, 250, 240), B2=(236, 132, 28),
                  leg=(92, 132, 230), under=(240, 92, 50), mouth=(120, 60, 20))
    v = torso(p, (0, 0.12, 0.96), (0.56, 0.54, 0.46), motion="hover")
    v.paint(s_box((0, -0.46, 1.1), (0.44, 0.3, 0.3), rnd=0.12), "bib")                       # the white bib
    for s in p.sides():
        bird_leg(p, s, 0.28, 0.08, 0.56, 0.16, "leg", "leg")
    h = head(p, (0, -0.2, 1.78), (0.54, 0.5, 0.44))
    h.paint(s_box((0, -0.68, 1.52), (0.48, 0.16, 0.2), rnd=0.08), "bib")                     # white throat and cheeks
    for s in p.sides():
        h.paint(s_box((0.3, -0.7, 1.9), (0.2, 0.1, 0.2), rnd=0.06), "A")                     # lime skin round the eye
    face(p, 0.3, 1.9, EYE, blush=None)
    h.box((0, -1.24, 1.7), (0.2, 0.27, 0.58), "S", rnd=0.08, rot=(90, 0, 0), taper=(0.5, 0.4))   # the huge beak
    h.box((0, -1.8, 1.6), (0.08, 0.07, 0.1), "S", rnd=0.03)                                    # its hooked tip
    h.paint(s_fn((-1, -2.2, 0), (1, -0.6, 1.6), lambda X, Y, Z: Z < 1.58 + 0.08 * (Y + 0.66)), "B2", only="S")
    for y in (-0.82, -1.14, -1.46):
        h.paint(s_box((0, y, 1.64), (0.3, 0.06, 0.4)), "A", only=["S", "B2"])                # green stripes
    for s in p.sides():
        nm = side_name(s)
        w = sculpt(p, p.part(nm, motion="flap", pivot=(0.56, -0.16, 1.18)), studs="ts")
        folded_wing(p, w, glow(p, nm, (255, 255, 255)), (-0.12, 1.14), 0.56, [(a, L_, 0.16, [(1.0, "P2"), (0.84, "P")])
                    for a, L_ in ((-8, 1.0), (-30, 0.96), (-55, 0.82))], (0.22, 0.2, "P"))
    t = sculpt(p, p.part("Tail", motion="fan", pivot=(0, 0.62, 0.86)), studs="ts")
    for a in (-24, 24, 0):
        with p.at((0, 0.58, 0.86), (-18, 0, a)):
            t.box((0, 0.3, 0), (0.15, 0.34, 0.09), "P", rnd=0.05)                             # the square tail
    t.box((0, 0.68, 0.74), (0.2, 0.14, 0.09), "under", rnd=0.04)                              # orange-red undertail
    halo(p, (0, -0.22, 2.48), r=0.36)
    return p


# ------------------------------------------------------------------------------------------------ Divine

@species
def BlossomSloth():
    """The Divine sloth: a moss-green sloth with a cream face and dark eye patches, hanging upside down under its own
    floating branch by four long arms whose long cream claws hook over the bark. The branch carries leaves and pink
    blossoms. A gold halo floats over its head and a collar of glowing pink petals rings its neck (the Divine mark:
    the halo and a collar of light, marks.light_wings with petal tips)."""
    A = SPEC["BlossomSloth"][5]
    p = chunk_pet("BlossomSloth", grow=1.0, P2=(100, 166, 96), P3=(168, 220, 150), bark=BARK, bark2=BARK2,
                  leaf=(80, 172, 70), leaf2=(56, 140, 60), petal=A, heart=(255, 226, 120), claw=(250, 240, 220),
                  patch=(92, 110, 74), nose=(60, 44, 40), mouth=(90, 56, 60), pale=(255, 214, 232))
    v = sculpt(p, p.part("Body", motion="hover"), studs="ts")
    v.box((0, 0.3, 1.22), (0.46, 0.58, 0.36), "P", rnd=0.3, stud=True)                      # the body, back down
    v.paint(s_fn((-2, -2, 1.42), (2, 2, 3), lambda X, Y, Z: Z > 1.44), "P3")                  # the lighter belly, up
    for x, y in ((0.3, 0.1), (-0.28, 0.3), (0.2, 0.56), (-0.16, 0.74), (0.0, 0.3)):          # shaggy fur hanging down
        v.box((x, y, 0.86), (0.12, 0.11, 0.1), "P2", rnd=0.04, taper=(0.5, 0.5), rot=(180, 0, 0))
    for s in p.sides():                                                                       # four long arms up
        for y0, y1 in ((0.06, 0.0), (0.66, 0.74)):
            v.cap((0.34, y0, 1.38), (0.32, y1, 1.68), 0.15, 0.12, "P")
            v.cap((0.32, y1, 1.68), (0.22, y1, 1.92), 0.12, 0.11, "P")
            v.ell((0.22, y1, 1.94), (0.12, 0.12, 0.1), "P2")
            for dy in (-0.07, 0.0, 0.07):                                                     # long claws over the bark
                chain(v, [(0.24, y1 + dy, 2.0), (0.16, y1 + dy, 2.2), (0.04, y1 + dy, 2.24)], [0.04, 0.035, 0.03],
                      "claw")
    v.cap((0, -0.2, 2.08), (0, 1.36, 2.1), 0.13, 0.12, "bark")                                # the floating branch
    for y in (0.3, 0.9):
        v.paint(s_box((0, y, 2.09), (0.2, 0.03, 0.2)), "bark2")                               # bark rings
    v.cap((0, 1.1, 2.12), (0, 1.32, 2.44), 0.07, 0.05, "bark")                                # a twig up at the back
    for c, rot, pal in (((0.16, 0.2, 2.06), (0, 0, -70), "leaf"), ((-0.16, 0.5, 2.06), (0, 0, 70), "leaf2"),
                        ((0.16, 1.0, 2.06), (0, 0, -60), "leaf2"), ((-0.18, 1.24, 2.1), (0, 0, 60), "leaf"),
                        ((0.08, 1.4, 2.46), (0, -30, -20), "leaf")):
        leaf(v, c, 0.2, rot, pal)
    for c, r in (((0, 0.44, 2.26), 0.15), ((0, 0.86, 2.26), 0.13), ((0, 1.32, 2.5), 0.15), ((0, -0.12, 2.24), 0.12)):
        flower(v, c, r)                                                                       # pink blossoms on top
    h = head(p, (0, -0.52, 1.16), (0.42, 0.36, 0.36), rnd=0.26, cheeks=1, pivot=(0, -0.22, 1.2))
    v.ell((0, -0.2, 1.18), (0.36, 0.22, 0.3), "P")                                          # the neck joins head and body
    h.paint(s_box((0, -0.84, 1.14), (0.36, 0.1, 0.3), rnd=0.12), "S")                        # the cream face
    for sx in (1, -1):
        h.paint(s_box((sx * 0.2, -0.86, 1.22), (0.16, 0.08, 0.09), rot=(0, sx * 12, 0)), "patch")   # dark eye patches
    face(p, 0.2, 1.22, EYE, blush="blush")
    h.box((0, -0.9, 1.06), (0.07, 0.04, 0.045), "nose", rnd=0.02)
    h.stamp(["m....m", ".mmmm."], 0, 0.94, pal={"m": "mouth"})
    halo(p, (0, -0.52, 1.78), r=0.28)
    light_wings(p, (0.16, -0.18, 1.12), [((0.66, -0.18, 1.5), 0.12), ((0.74, -0.18, 1.1), 0.12),
                                         ((0.6, -0.18, 0.72), 0.11), ((0.3, -0.18, 0.56), 0.1)],
                A, spar="pale", r0=0.06, flat=(1.0, 0.4, 1.0), motion="breathe")
    return p


# ------------------------------------------------------------------------------------------------ Celestial

@species
def SunfurMonkey():
    """A golden monkey standing on two legs: thick gold fur with a paler tummy, a sky-blue face with a tiny pale nose,
    big round ears, long arms holding a yellow-green star-fruit in front of it, and a long tail that rises behind it and
    curls into a spiral; star dots joined by lines glow along the tail (the Celestial mark) and one star circles over
    its head."""
    A = SPEC["SunfurMonkey"][5]
    p = chunk_pet("SunfurMonkey", grow=1.0, P2=(226, 150, 40), cream=(255, 228, 160), nose=(206, 232, 255),
                  mouth=(30, 60, 130), inner=(255, 214, 150), fruit=(214, 236, 90), fruit2=(176, 210, 60),
                  eye=(18, 22, 50))
    q = p.pitch
    v = torso(p, (0, 0.1, 0.94), (0.46, 0.38, 0.44), belly="cream", rnd=0.3, fat=1)
    for s in p.sides():
        post_leg(p, s, "", 0.24, 0.12, 0.56, 0.19, "P", foot="P2", knee=False, ry=0.2, foot_h=0.15)
        nm = side_name(s, "Arm")
        a = sculpt(p, p.part(nm, motion="pound", pivot=(0.46, 0.04, 1.26)), studs="ts")
        a.cap((0.46, 0.04, 1.28), (0.42, -0.28, 0.98), 0.14, 0.13, "P")                       # long arms
        a.ell((0.3, -0.44, 0.94), (0.13, 0.13, 0.12), "P2")                                    # hands on the fruit
    star = poly([(0.26 * math.cos(math.radians(90 + 36 * k)) * (1 if k % 2 == 0 else 0.5),
                  0.94 + 0.26 * math.sin(math.radians(90 + 36 * k)) * (1 if k % 2 == 0 else 0.5)) for k in range(10)])
    (x0, z0), (x1, z1), fn = star
    v.add(s_fn((x0, -0.7, z0), (x1, -0.38, z1), lambda X, Y, Z: fn(X, Z) & (np.abs(Y + 0.54) <= 0.15)), "fruit")
    v.paint(s_fn((x0, -0.72, z0), (x1, -0.36, z1), lambda X, Y, Z: np.abs(Y + 0.54) > 0.1), "fruit2", only="fruit")
    h = head(p, (0, -0.02, 1.84), (0.52, 0.44, 0.44), rnd=0.3, cheeks=1)
    h.paint(s_box((0, -0.46, 1.8), (0.36, 0.1, 0.3), rnd=0.14), "S")                          # the sky-blue face
    face(p, 0.19, 1.88, EYE, blush="blush")
    h.box((0, -0.5, 1.72), (0.06, 0.04, 0.045), "nose", rnd=0.02)                             # tiny pale nose
    h.stamp(["m....m", ".mmmm."], 0, 1.6, pal={"m": "mouth"})
    for s in p.sides():
        e = sculpt(p, p.part(side_name(s, "Ear"), parent="Head", motion="twitch", pivot=(0.5, 0.0, 1.86)))
        e.cyl((0.6, 0.04, 1.9), 0.21, 0.1, "P", rot=(90, 0, 0))                               # big round ears
        e.paint(s_cyl((0.6, -0.02, 1.9), 0.13, 0.06, rot=(90, 0, 0)), "inner")
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.44, 0.76)), studs="ts")
    C, pts = (0.84, 1.78), [(0.44, 0.76), (0.8, 0.7), (1.08, 0.88), (1.2, 1.22)]
    for i in range(12):                                                                        # the spiral curl
        u = i / 11
        a = math.radians(-20 + 330 * u)
        R = 0.34 - 0.18 * u
        pts.append((C[0] + R * math.cos(a), C[1] + R * math.sin(a)))
    chain(t, [(0, y, z) for y, z in pts], [0.13] * 6 + [0.125, 0.12, 0.115, 0.11, 0.105, 0.1, 0.095, 0.09, 0.085, 0.08],
          "P")
    stars, cy, cz = tail_stars([pts[1], pts[3], pts[5], pts[8], pts[11]], q)
    constellation(t, glow(p, "Tail", A), stars, cy, cz, "sides")
    orbit_star(p, (0, -0.02, 2.66), 0.5, A, r=0.2)
    return p


# ------------------------------------------------------------------------------------------------ Secret

@species
def RunetailSquirrel():
    """The Secret of the World Tree: an orange-gold squirrel with a cream belly, cheeks and muzzle, tufted ears and two
    leaf-twig horns. Its tail is bigger than its body and curls up over its back: it burns like a green comet, with
    green fire licking off its outer edge and glowing runes down its flanks. In its teeth it holds an acorn that is a
    tiny world: a blue sea with green land under a brown cap."""
    A = SPEC["RunetailSquirrel"][5]
    RUNE = (255, 252, 214)
    p = chunk_pet("RunetailSquirrel", grow=1.0, P2=(222, 122, 36), comet=(84, 214, 130), comet2=(48, 160, 104),
                  twig=BARK, leaf=(110, 200, 80), inner=(255, 206, 170), nose=(150, 70, 60), tooth=(255, 255, 250),
                  sea=(60, 140, 230), land=(90, 196, 90), cap=(150, 100, 60), cap2=(120, 78, 46))
    v = torso(p, (0, 0.2, 0.96), (0.46, 0.56, 0.42), belly="S", rnd=0.28)
    for s in p.sides():
        v.ell((0.36, 0.5, 0.86), (0.2, 0.3, 0.3), "P")                                       # big haunches
        post_leg(p, s, "F", 0.28, -0.2, 0.7, 0.16, "P", foot="P2", foot_h=0.13)
        post_leg(p, s, "H", 0.32, 0.56, 0.6, 0.18, "P", foot="P2", foot_h=0.13, ry=0.22)
    h = head(p, (0, -0.62, 1.62), (0.5, 0.42, 0.42), rnd=0.26, cheeks=1, pivot=(0, -0.36, 1.34))
    for s in p.sides():
        h.paint(s_box((0.42, -0.92, 1.42), (0.18, 0.22, 0.16), rnd=0.06), "S", only="P")      # cream cheeks
    face(p, 0.27, 1.7, EYE, blush="blush")
    muzzle(h, (0, -1.08, 1.46), (0.2, 0.08, 0.13), "S", nose_w=0.5, mouth=False)
    F = sculpt(p, p.face("Head"))
    for x in (-0.05, 0.05):
        F.box((x, -1.17, 1.31), (0.04, 0.03, 0.05), "tooth")                                  # buck teeth on the acorn
    for s in p.sides():
        e = ear(p, s, (0.32, -0.36, 2.08), (0.12, 0.07, 0.18), "P", "inner", tilt=12, taper=0.35, motion="twitch")
        e.box((0.36, -0.36, 2.3), (0.06, 0.05, 0.08), "P2", taper=(0.4, 0.5), rot=(0, 14, 0))  # ear tuft
        chain(h, [(0.16, -0.66, 1.98), (0.22, -0.68, 2.24), (0.3, -0.66, 2.44)], [0.05, 0.045, 0.04], "twig")
        chain(h, [(0.22, -0.68, 2.2), (0.38, -0.74, 2.32)], [0.04, 0.035], "twig")            # leaf-twig horns
        leaf(h, (0.34, -0.66, 2.54), 0.13, (0, 20, 90), "leaf")
        leaf(h, (0.46, -0.78, 2.36), 0.11, (0, 70, 40), "leaf")
    AC = (0, -1.2, 1.1)                                                                        # the acorn world
    h.ell(AC, (0.2, 0.2, 0.22), "sea")
    for c, r in (((0.12, -1.34, 1.16), (0.1, 0.08, 0.09)), ((-0.1, -1.32, 1.0), (0.09, 0.1, 0.07)),
                 ((0.16, -1.12, 0.96), (0.08, 0.1, 0.08)), ((-0.16, -1.08, 1.18), (0.08, 0.1, 0.08))):
        h.paint(s_ell(c, r), "land", only="sea")
    h.ell((AC[0], AC[1], AC[2] + 0.2), (0.23, 0.23, 0.1), "cap", stud=True)
    h.paint(s_box((AC[0], AC[1], AC[2] + 0.14), (0.3, 0.3, 0.025)), "cap2", only="cap")
    h.cap((AC[0], AC[1], AC[2] + 0.28), (AC[0], AC[1] - 0.03, AC[2] + 0.36), 0.04, 0.035, "cap2")
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.72, 1.0)), studs="ts")
    spine = [(0.72, 0.98), (1.02, 1.12), (1.22, 1.46), (1.24, 1.86), (1.08, 2.22), (0.8, 2.44), (0.48, 2.46),
             (0.24, 2.32)]
    rad = [0.2, 0.28, 0.34, 0.37, 0.37, 0.34, 0.28, 0.2]
    chain(t, [(0, y, z) for y, z in spine], rad, "comet")
    t.paint(s_ell((0, 0.78, 1.0), (0.4, 0.3, 0.3)), "P", only="comet")                       # orange fur at its root
    t.paint(s_fn((-0.1, 0.5, 1.0), (0.1, 1.2, 2.3), lambda X, Y, Z: np.abs(X) < 0.08), "comet2", only="comet")
    G, R = glow(p, "Tail", A), glow(p, "Tail", RUNE, "2")
    for i in range(1, len(spine) - 1):                                                         # green fire off the edge
        (y0, z0), (y1, z1) = spine[i - 1], spine[i + 1]
        ty, tz = y1 - y0, z1 - z0
        n = math.hypot(ty, tz)
        ty, tz = ty / n, tz / n
        ny, nz = tz, -ty                                                                       # out of the curl
        y, z = spine[i]
        r = rad[i]
        G.cap((0, y + ny * 0.7 * r, z + nz * 0.7 * r), (0, y + ny * (r + 0.26) - ty * 0.18, z + nz * (r + 0.26) - tz * 0.18),
              0.13, 0.03, "A", flat=(0.7, 1, 1))
    G.ell((0, 0.2, 2.3), 0.2, "A")                                                            # the comet's head
    for k, (y, z) in enumerate(spine[2:6]):
        rows = RUNES[k % len(RUNES)]
        t.stamp(rows, y, z, pal={"G": "A"}, into=R, side="left")
        t.stamp(rows, y, z, pal={"G": "A"}, into=R, side="right", mirror=True)
    return p


# ------------------------------------------------------------------------------------------------ Eternal

@species
def LanternFirefly():
    """A round lime firefly hovering on buzzing wings: a big head with huge eyes and two dark feelers, dark slate wing
    cases closed over its back, six small dark legs tucked under it, and behind it a big glowing lantern of a tail,
    bigger than its head, with dark bands. A ring of pale-gold light with six beads circles it and never stops turning
    (the Eternal mark, marks.eternal_loop)."""
    A = SPEC["LanternFirefly"][5]
    p = chunk_pet("LanternFirefly", grow=1.0, S2=(30, 36, 46), wing=(226, 240, 232), leg=(44, 50, 60))
    v = torso(p, (0, 0.02, 1.1), (0.38, 0.36, 0.32), rnd=0.26, motion="hover")
    for s in p.sides():
        v.ell((0.2, 0.12, 1.3), (0.24, 0.46, 0.22), "S")                                       # the dark wing cases
        for y in (-0.16, 0.04, 0.24):                                                            # six little legs
            v.cap((0.22, y, 0.9), (0.32, y - 0.04, 0.7), 0.05, 0.045, "leg")
    v.paint(s_box((0, 0.12, 1.5), (0.025, 0.5, 0.12)), "S2", only="S")                          # the seam between them
    h = head(p, (0, -0.62, 1.18), (0.46, 0.4, 0.42), rnd=0.3, cheeks=1, pivot=(0, -0.32, 1.1))
    face(p, 0.24, 1.24, EYE, blush="blush")
    h.stamp(["m....m", ".mmmm."], 0, 1.02, pal={"m": "mouth"})
    for s in p.sides():
        chain(h, [(0.16, -0.78, 1.54), (0.24, -0.94, 1.84), (0.36, -1.02, 1.98)], [0.045, 0.04, 0.035], "S")
        h.ell((0.38, -1.04, 2.0), 0.075, "P")                                                   # feeler tips
        nm = side_name(s)
        w = sculpt(p, p.part(nm, motion="flap", pivot=(0.3, 0.06, 1.34)), studs="")
        w.ell((0.6, 0.24, 1.5), (0.34, 0.2, 0.04), "wing", rot=(0, -24, 28))                    # the buzzing wings
    t = sculpt(p, p.part("Tail", motion="sway", pivot=(0, 0.34, 1.06)), studs="ts")
    t.cap((0, 0.3, 1.06), (0, 0.46, 1.02), 0.26, 0.3, "S")                                      # the lantern's collar
    G = glow(p, "Tail", (206, 255, 110))
    G.ell((0, 0.84, 0.98), (0.48, 0.5, 0.48), "A")                                              # the lantern
    for y in (0.72, 0.98):
        move(G, t, s_box((0, y, 0.98), (0.6, 0.035, 0.6)), "S")                                 # its dark bands
    eternal_loop(p, (0, 0.13, 0.86), 1.36, A, kind="light")          # passes under the chin
    return p


# ------------------------------------------------------------------------------------------------ Cosmic

@species
def LeafsailAnt():
    """A red leafcutter ant: a big round head with huge eyes, feelers and little pincers, a small waist, a big round
    banded rear and six jointed legs. In its pincers it holds up a huge lime leaf like a sail, leaning back over its
    body and bigger than the ant; the middle of the leaf is a window to a starry sky (marks.space_window) and a brown
    seed-planet with a sprout and a pale-gold ring circles the leaf (marks.planets): the Cosmic mark."""
    A, L = SPEC["LeafsailAnt"][5], SPEC["LeafsailAnt"][4]
    p = chunk_pet("LeafsailAnt", grow=1.0, P2=(186, 44, 40), leg=(176, 42, 38), tip=(96, 26, 28), leaf=L,
                  stem=(110, 190, 70), pincer=(130, 32, 32))
    v = torso(p, (0, -0.04, 0.7), (0.3, 0.3, 0.26), rnd=0.2)                                     # the thorax
    v.ell((0, 0.26, 0.68), 0.15, "P")                                                           # the waist
    v.ell((0, 0.66, 0.8), (0.46, 0.5, 0.44), "P")                                               # the big round rear
    for y in (0.56, 0.8, 1.02):
        v.paint(s_box((0, y, 0.8), (0.6, 0.035, 0.6)), "P2", only="P")                           # its bands
    ant_legs(p, v, [(0.26, -0.22, 0.62), (0.28, -0.02, 0.6), (0.26, 0.18, 0.62)], 0.3, 0.16, 0.075, 0.065)
    h = head(p, (0, -0.66, 1.1), (0.46, 0.4, 0.42), rnd=0.3, cheeks=1, pivot=(0, -0.34, 0.9))
    face(p, 0.24, 1.18, EYE, blush="blush")
    for s in p.sides():
        chain(h, [(0.14, -0.98, 0.8), (0.12, -1.12, 0.76), (0.05, -1.16, 0.78)], [0.05, 0.045, 0.035], "pincer")
        chain(h, [(0.16, -0.86, 1.42), (0.22, -0.98, 1.66), (0.42, -1.1, 1.74)], [0.04, 0.035, 0.035], "P2")
        h.ell((0.46, -1.12, 1.74), 0.06, "P2")                                                  # feelers
    LC, TH = (0, -0.05, 2.45), 32                                                               # the leaf sail
    u = (math.cos(math.radians(TH)), math.sin(math.radians(TH)))
    h.ell(LC, (0.06, 0.95, 0.55), "leaf", rot=(TH, 0, 0))
    tip = (0, LC[1] + 0.95 * u[0], LC[2] + 0.95 * u[1])
    h.cap((0, tip[1] - 0.2 * u[0], tip[2] - 0.2 * u[1]), (0, tip[1] + 0.16 * u[0], tip[2] + 0.16 * u[1]), 0.2, 0.02,
          "leaf", flat=(0.3, 1, 1))                                                             # its pointed tip
    chain(h, [(0, -1.12, 0.8), (0, -1.15, 1.3), (0, -1.04, 1.74), (0, LC[1] - 0.95 * u[0], LC[2] - 0.95 * u[1]),
              (0, LC[1] - 0.72 * u[0], LC[2] - 0.72 * u[1])], [0.05, 0.05, 0.05, 0.045, 0.035], "stem")
    space_window(p, h, s_ell(LC, (0.2, 0.74, 0.4), rot=(TH, 0, 0)), only="leaf", side=("left", "right"), rim=A)
    pc = planets(p, LC, 1.2, [((176, 124, 64), A)], r=0.18, parent="Head")[0]
    P = sculpt(p, "Planet")                                                                     # the seed's sprout
    P.cap((pc[0], pc[1], pc[2] + 0.16), (pc[0], pc[1], pc[2] + 0.3), 0.03, 0.025, "stem")
    for sx in (1, -1):
        P.ell((pc[0] + sx * 0.07, pc[1], pc[2] + 0.32), (0.07, 0.035, 0.02), "leaf", rot=(0, -sx * 30, 0))
    return p


# ------------------------------------------------------------------------------------------------ Supreme

@species
def CrownQuetzal():
    """The Supreme quetzal: a round pearl-white bird with a small gold beak and gold feet, big eyes, an emerald crest
    swept back from its nape, emerald folded wings and two long emerald tail streamers, about three times its body's
    length, that curl into two spirals behind it. A gold crown and two halos sit on its head (marks.supreme_regalia) and
    thin rainbow lines run along the tips of its wing feathers (marks.rainbow_edges); the streamers stay emerald."""
    p = chunk_pet("CrownQuetzal", grow=1.0, S2=(22, 150, 96), leg=(255, 196, 80), beak=(255, 214, 96))
    v = torso(p, (0, 0.14, 1.0), (0.54, 0.5, 0.46), motion="hover", rnd=0.3)
    for s in p.sides():
        bird_leg(p, s, 0.26, 0.1, 0.56, 0.15, "leg", "leg")
    h = head(p, (0, -0.32, 1.76), (0.5, 0.46, 0.44), rnd=0.28, cheeks=1)
    face(p, 0.27, 1.84, EYE, blush="blush")
    h.cap((0, -0.76, 1.7), (0, -0.98, 1.6), 0.12, 0.04, "beak")                                   # the small gold beak
    for end in ((0, 0.52, 2.16), (0, 0.5, 2.36), (0, 0.36, 2.5)):                                # the emerald crest
        h.cap((0, 0.02, 1.98), end, 0.14, 0.05, "S", flat=(0.55, 1, 1))
    for s in p.sides():
        nm = side_name(s)
        w = sculpt(p, p.part(nm, motion="flap", pivot=(0.54, -0.06, 1.2)), studs="ts")
        folded_wing(p, w, glow(p, nm, (255, 255, 255)), (-0.06, 1.18), 0.54, [(a, L_, 0.16, [(1.0, "S2"), (0.84, "S")])
                    for a, L_ in ((-8, 1.0), (-30, 0.96), (-55, 0.82))], (0.22, 0.2, "S"))
    t = sculpt(p, p.part("Tail", motion="stream", pivot=(0, 0.62, 0.9)), studs="")
    for s in p.sides():
        with p.at((0, 0, 0), (0, 0, 7)):                                                        # fanned apart
            pts = [(0.1, 0.62, 0.92), (0.12, 0.92, 0.74)]
            for i in range(25):                                                                 # a streamer curls up
                a, R = math.radians(-90 + 560 * i / 24), 0.55 - 0.42 * i / 24
                pts.append((0.12, 1.32 + R * math.cos(a), 1.2 + R * math.sin(a)))
            chain(t, pts, [0.1, 0.1] + [0.1 - 0.05 * i / 24 for i in range(25)], "S", flat=(0.45, 1, 1))
    supreme_regalia(p, (0, -0.32, 2.2 + p.pitch), r=0.26)
    for nm in ("WingL", "WingR"):
        rainbow_edges(p, nm, only="S2")
    return p
