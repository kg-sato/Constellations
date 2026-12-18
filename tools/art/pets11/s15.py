"""Section 15, Starsea Lagoon (Day 18, wave 3; fat and cute, see tools/art/chunk.py): BubblePuffer, TidepoolPlatypus,
DeepjawCroc, LanceSwordfish, CoralFlamingo, WishingStarfish, HarlequinShrimp, SunrayLionfish, SirenManatee. The warm
glowing lagoon the first stars were born in: aqua water, coral, pearl sand, pearls and gold; the glowing pieces are
pearls, tide lines, bubbles and light. The rarity marks of the top rarities come from marks.py; the scuttler moves only
its front and hind leg pairs (its middle legs are sculpted on the Body, docs/DAY17_SECTIONS_PETS_DESIGN.md section 3)."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chunk import *          # noqa: F401,F403,E402
from petkit import star_pts          # noqa: E402
from winged import side_name, chain          # noqa: E402
from round import glow, move, s_torus, s_slab          # noqa: E402
from marks import halo, light_wings, constellation, orbit_star, star_rows          # noqa: E402
from marks import eternal_loop, space_window, planets, supreme_regalia, rainbow_edges          # noqa: E402

PEARL = (255, 248, 238)          # a glowing pearl
CORAL = (255, 116, 104)          # branching coral (the section's accent)
CORAL2 = (255, 190, 168)         # its pale tips
TIDE = ["GG.......GG.......",    # two glowing tide lines, two cells thick
        "GGG.....GGGG.....G",
        "..GG...GG..GG...GG",
        "...GGGGG....GGGGG.",
        "....GGG......GGG.."]


def coral_sprig(v, base, tip, r, pal="coral", tips="coral2", twigs=2, spread=0.12):
    """a branching coral stem from base to tip (radius r at the base), with `twigs` side branches leaning out in the
    plane of x (or y when the stem leans in x) and pale round tips"""
    v.cap(base, tip, r, 0.7 * r, pal)
    v.ell(tip, 0.75 * r, tips)
    for k in range(twigs):
        t = 0.45 + 0.25 * k
        m = tuple(base[i] + (tip[i] - base[i]) * t for i in range(3))
        sx = 1 if k % 2 == 0 else -1
        lean = (spread * sx, 0, 0) if abs(tip[0] - base[0]) < 0.06 else (0, spread * sx, 0)
        e = (m[0] + lean[0], m[1] + lean[1], m[2] + 0.55 * abs(tip[2] - base[2]) * (1 - t) + 0.06)
        v.cap(m, e, 0.65 * r, 0.5 * r, pal)
        v.ell(e, 0.55 * r, tips)


def scuttle_leg(v, hip, knee, foot, r0, r1, pal="P", tip="S"):
    """one jointed shrimp leg from the hip out to the knee and down to a pointed foot on the ground (as s12.py)"""
    v.cap(hip, knee, r0, r1, pal)
    v.cap(knee, foot, r1, 0.7 * r1, pal)
    v.paint(s_ell(foot, 1.6 * r1), tip, only=pal)


def scuttler_legs(p, v, hips, out, up, r0, r1, pal="P", tip="S"):
    """legs a side: hips = [(x, y, z)] front to back on the +X side; the first and last are the parts LegF / LegH
    (motion leg), the middle ones are sculpted onto the Body v (as s12.py)"""
    for s in p.sides():
        for k, (x, y, z) in enumerate(hips):
            dy = (k - (len(hips) - 1) / 2) * 0.12                     # front legs reach forward, hind legs back
            knee = (x + out, y + dy, z + up)
            foot = (x + 1.3 * out, y + 1.8 * dy, r1 * 0.7)
            if k in (0, len(hips) - 1):
                tag = "F" if k == 0 else "H"
                u = p.part("Leg" + tag + ("L" if s > 0 else "R"), parent="Body", motion="leg", pivot=(x, y, z))
                u.ball = 0.01
                scuttle_leg(sculpt(p, u), (x, y, z), knee, foot, r0, r1, pal, tip)
            else:
                scuttle_leg(v, (x, y, z), knee, foot, r0, r1, pal, tip)


# ------------------------------------------------------------------------------------------------ Legendary

@species
def BubblePuffer():
    """An aqua pufferfish blown up round as a ball, a pearl-white belly, short thick spikes all over with violet tips,
    big eyes over a little puckered mouth, tiny fins and a fan tail; it rides in a bubble (the Legendary mark): two
    pale hoops round it, the side one open in front of its face, with a white shine and three small bubbles."""
    S_, A = SPEC["BubblePuffer"][4], SPEC["BubblePuffer"][5]
    p = chunk_pet("BubblePuffer", grow=1.0, P2=(70, 190, 186), fin=(176, 246, 238), bubble=(206, 244, 250),
                  mouth=(60, 110, 130), blush=(255, 160, 196))
    v = sculpt(p, p.part("Body", motion="hover"), studs="ts")
    O = (0, 0.0, 1.18)
    v.box(O, (0.64, 0.6, 0.6), "P", rnd=0.5, stud=True)                                       # blown up round
    v.paint(s_fn((-2, -2, -1), (2, 2, O[2] - 0.12), lambda X, Y, Z: Z < O[2] - 0.14), "S")   # pale belly
    for x, y in ((0.28, 0.3), (-0.3, 0.18), (0.0, 0.46), (0.42, -0.06), (-0.44, 0.0)):
        v.paint(s_ell((x, y, O[2] + 0.62), (0.08, 0.08, 0.3)), "P2", only="P")                 # spots on its back
    for el, n, a0 in ((-55, 6, 0), (-22, 10, 18), (12, 10, 0), (44, 8, 22), (72, 4, 45), (90, 1, 0)):
        for i in range(n):
            az = math.radians(a0 + 360.0 * i / n)
            e = math.radians(el)
            d = (math.cos(e) * math.cos(az), math.cos(e) * math.sin(az), math.sin(e))
            front = d[1] < -0.6 and -0.5 < d[2] < 0.62                                         # the face stays clear
            fin = abs(d[0]) > 0.8 and -0.45 < d[2] < 0.3 and d[1] > -0.4                       # so do the fins
            back = d[1] > 0.75 and abs(d[2]) < 0.45                                            # and the tail root
            if front or fin or back:
                continue
            base = tuple(O[k] + 0.5 * d[k] for k in range(3))
            tip = tuple(O[k] + 0.9 * d[k] for k in range(3))
            v.cap(base, tip, 0.09, 0.03, "P" if d[2] > -0.2 else "S")
            v.paint(s_ell(tip, 0.1), "A")                                                       # violet spike tips
    face(p, 0.27, O[2] + 0.12, EYE, blush="blush", parent="Body")
    v.stamp([".mm.", "m..m", "m..m", ".mm."], 0, O[2] - 0.2, pal={"m": "mouth"})               # puckered mouth
    for s in p.sides():
        f = sculpt(p, p.part(side_name(s, "Fin"), motion="flap", pivot=(0.6, 0.04, O[2] - 0.08)))
        with p.at((0.6, 0.04, O[2] - 0.08), (0, 0, -28)):
            fan = s_slab([(-0.08, 0.08), (0.1, -0.08), (0.3, -0.14), (0.36, 0.04), (0.22, 0.16)], 0.04, 0.045)
            f.add(fan, "fin")
            f.paint(s_all(fan, s_box((0, 0.3, 0), (0.3, 0.08, 0.4))), "A")
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.58, O[2])))
    t.box((0, 0.66, O[2]), (0.1, 0.1, 0.12), "P", rnd=0.04)
    fan = s_slab([(0.66, O[2] - 0.08), (0.66, O[2] + 0.08), (0.92, O[2] + 0.3), (0.98, O[2] + 0.1), (0.98, O[2] - 0.1),
                  (0.92, O[2] - 0.3)], 0, 0.05)
    t.add(fan, "fin")
    t.paint(s_all(fan, s_fn((-1, 0.86, 0), (1, 2, 3), lambda X, Y, Z: Y > 0.88)), "A")
    # the bubble it rides in: a hoop facing the front and a side hoop open where the face looks out
    BG = glow(p, "Body", (255, 255, 255))
    R, w, yc = 1.12, 0.045, 0.06
    with p.at((0, yc, O[2]), (90, 0, 0)):
        v.add(s_torus((0, 0, 0), R, w, w), "bubble")
    with p.at((0, yc, O[2]), (0, 90, 0)):
        v.add(s_all(s_torus((0, 0, 0), R, w, w), s_fn((-2, -2, -2), (2, 2, 2), lambda X, Y, Z: Y > -0.55)), "bubble")
    for a in range(112, 158, 3):                                                               # the shine, upper left
        c = (R * math.cos(math.radians(a)), yc, O[2] + R * math.sin(math.radians(a)))
        move(v, BG, s_ell(c, 0.07), "A")
    for c, r in (((0.9, yc, O[2] - 0.72), 0.1), ((1.02, yc, O[2] - 0.5), 0.07), ((0.02, 0.62, O[2] + 1.16), 0.08)):
        v.ell(c, r, "bubble")                                                                  # small bubbles on it
        move(v, BG, s_ell((c[0] - 0.3 * r, c[1] - 0.6 * r, c[2] + 0.4 * r), 0.45 * r), "A")
    return p


# ------------------------------------------------------------------------------------------------ Mythic

@species
def TidepoolPlatypus():
    """A teal-blue platypus with a pale underside, a wide orange duck bill, orange webbed feet and a flat paddle tail
    that holds a glowing pearl near its tip; glowing pale-gold tide lines run along its flanks and it wears a small
    crown of branching coral round a pearl (the Mythic mark)."""
    S_, A = SPEC["TidepoolPlatypus"][4], SPEC["TidepoolPlatypus"][5]
    p = chunk_pet("TidepoolPlatypus", grow=1.0, P2=(150, 206, 230), P3=(44, 116, 160), bill2=(226, 136, 46),
                  coral=CORAL, coral2=CORAL2, pearl=PEARL, nose=(120, 66, 30), mouth=(140, 74, 36),
                  claw=(255, 236, 210))
    v = torso(p, (0, 0.1, 0.74), (0.56, 0.62, 0.42), belly="P2", rnd=0.3, fat=1)
    for s in p.sides():
        for tag, y in (("F", -0.3), ("H", 0.46)):
            L = post_leg(p, s, tag, 0.42, y, 0.42, 0.16, knee=False, toes=False)
            L.box((0.44, y - 0.1, 0.055), (0.22, 0.27, 0.055), "S", rnd=0.03)                 # the webbed foot
            for dx in (-0.12, 0.0, 0.12):
                L.box((0.44 + dx, y - 0.38, 0.04), (0.035, 0.035, 0.04), "claw")
    v.stamp_sides(TIDE, 0.12, 0.84, pal={"G": "A"}, into=glow(p, "Body", A))                  # the glowing tide lines
    h = head(p, (0, -0.76, 1.02), (0.5, 0.4, 0.37), rnd=0.26, cheeks=1, pivot=(0, -0.5, 0.92))
    face(p, 0.27, 1.12, EYE, blush="blush")
    h.box((0, -1.4, 0.86), (0.36, 0.28, 0.1), "S", rnd=0.09)                                  # the wide duck bill
    h.paint(s_box((0, -1.4, 0.79), (0.42, 0.34, 0.04)), "bill2", only="S")                     # its lower edge
    h.stamp(["nn.....nn", "nn.....nn"], 0, -1.56, pal={"n": "nose"}, side="top")             # nostrils
    h.box((0, -0.8, 1.42), (0.3, 0.2, 0.05), "coral", rnd=0.02)                               # the coral crown
    for x, lean in ((0.0, 0), (0.2, 20), (-0.2, -20)):
        hh = 0.3 if x == 0 else 0.22
        base = (x, -0.8, 1.42)
        tip = (x + hh * math.sin(math.radians(lean)), -0.8, 1.42 + hh * math.cos(math.radians(lean)))
        coral_sprig(h, base, tip, 0.06, twigs=2 if x == 0 else 1, spread=0.09)
    glow(p, "Head", PEARL).ell((0, -1.02, 1.48), 0.08, "A")                                   # a pearl at its front
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.66, 0.66)), studs="ts")
    t.box((0, 0.84, 0.62), (0.26, 0.16, 0.14), "P", rnd=0.07)
    t.box((0, 1.12, 0.54), (0.36, 0.3, 0.09), "P", rnd=0.08, stud=True)                       # the flat paddle tail
    t.paint(s_box((0, 1.12, 0.45), (0.4, 0.34, 0.03)), "P2")
    t.box((0, 1.4, 0.62), (0.2, 0.05, 0.08), "P", rnd=0.03)                                   # its tip turns up
    glow(p, "Tail", PEARL).ell((0, 1.26, 0.74), 0.12, "A")                                    # the pearl it holds
    return p


# ------------------------------------------------------------------------------------------------ Sacred

@species
def DeepjawCroc():
    """A chubby dark-emerald crocodile with a pale belly: a long toothy snout with a snapping jaw, big eyes under knobbly
    brows, four splayed stumpy legs, a thick ridged tail that curls to one side, two rows of glowing cyan dots down its
    back and tail, and a thin gold halo (the Sacred mark)."""
    S_, A = SPEC["DeepjawCroc"][4], SPEC["DeepjawCroc"][5]
    p = chunk_pet("DeepjawCroc", grow=1.0, P2=(12, 76, 56), tooth=(255, 255, 248), gum=(170, 70, 84),
                  claw=(230, 236, 200), nose=(8, 48, 36), mouth=(10, 56, 40), blush=(90, 170, 120))
    v = torso(p, (0, 0.14, 0.66), (0.56, 0.66, 0.38), belly="S", rnd=0.28, fat=1)
    BG = glow(p, "Body", A)
    for y in (-0.36, -0.12, 0.12, 0.36, 0.6):                                                  # two rows of scutes
        for x in (-0.2, 0.2):
            v.box((x, y, 1.06), (0.09, 0.08, 0.06), "P2", rnd=0.03)
            BG.box((x, y, 1.12), (0.045, 0.045, 0.03), "A")                                    # cyan glowing dots
    for s in p.sides():
        for tag, y in (("F", -0.3), ("H", 0.52)):
            L = post_leg(p, s, tag, 0.48, y, 0.4, 0.16, foot="P2", knee=False, toes=False, foot_h=0.12)
            for dx in (-0.1, 0.0, 0.1):
                L.box((0.48 + dx, y - 0.22, 0.04), (0.035, 0.04, 0.04), "claw")
    h = head(p, (0, -0.8, 0.86), (0.46, 0.38, 0.34), rnd=0.24, cheeks=1, pivot=(0, -0.52, 0.72))
    for s in (1, -1):
        h.box((s * 0.25, -0.74, 1.2), (0.15, 0.16, 0.1), "P", rnd=0.08)                       # knobbly brows
    face(p, 0.26, 0.98, EYE, blush="blush")
    h.box((0, -1.5, 0.72), (0.3, 0.38, 0.14), "P", rnd=0.1)                                   # the long snout
    h.box((0, -1.82, 0.86), (0.13, 0.07, 0.04), "P2", rnd=0.02)                               # nostril bump
    h.stamp(["n..n"], 0, -1.84, pal={"n": "nose"}, side="top")
    F = sculpt(p, p.face("Head"))
    for y in (-1.78, -1.6, -1.42, -1.24):                                                      # upper teeth, both sides
        for x in (-0.29, 0.29):
            F.box((x, y, 0.55), (0.035, 0.04, 0.05), "tooth", taper=(0.3, 0.3), rot=(180, 0, 0))
    j = sculpt(p, p.part("Jaw", parent="Head", motion="snap", pivot=(0, -1.12, 0.56)))
    j.box((0, -1.5, 0.5), (0.26, 0.36, 0.07), "S", rnd=0.04)                                  # the lower jaw
    j.paint(s_box((0, -1.5, 0.56), (0.24, 0.34, 0.02)), "gum")
    JF = sculpt(p, p.face("Jaw"))
    for y in (-1.69, -1.51, -1.33):
        for x in (-0.24, 0.24):
            JF.box((x, y, 0.6), (0.03, 0.035, 0.045), "tooth", taper=(0.3, 0.3))
    tp = [(0, 0.74, 0.66), (0, 1.06, 0.54), (0.14, 1.38, 0.44), (0.42, 1.6, 0.36), (0.74, 1.68, 0.3)]
    tr = [0.3, 0.25, 0.2, 0.15, 0.1]
    t = sculpt(p, p.part("Tail", motion="swish", pivot=tp[0]), studs="ts")
    chain(t, tp, tr, "P")
    t.paint(s_fn((-2, -1, -1), (2, 3, 0.4), lambda X, Y, Z: Z < 0.38 - 0.1 * (Y - 0.7)), "S")   # pale underside
    TG = glow(p, "Tail", A)
    for k in range(len(tp) - 1):                                                              # the ridges, with dots
        for u in (0.25, 0.75):
            c = tuple(tp[k][i] + (tp[k + 1][i] - tp[k][i]) * u for i in range(3))
            r = tr[k] + (tr[k + 1] - tr[k]) * u
            for dx in ((-0.1, 0.1) if k < 2 else (0.0,)):
                t.box((c[0] + dx, c[1], c[2] + r + 0.02), (0.06, 0.06, 0.06), "P2", taper=(0.4, 0.6))
                if u == 0.25:
                    TG.box((c[0] + dx, c[1], c[2] + r + 0.1), (0.035, 0.035, 0.025), "A")
    halo(p, (0, -0.76, 1.66), r=0.3)
    return p


# ------------------------------------------------------------------------------------------------ Divine

@species
def LanceSwordfish():
    """A cobalt swordfish with a silver belly: a sword bill as long as its body, a tall sail fin that glows pale gold
    between dark rays, a crescent tail, big eyes, pectoral fins of light and a gold halo (the Divine mark)."""
    S_, A = SPEC["LanceSwordfish"][4], SPEC["LanceSwordfish"][5]
    LIGHT = (255, 246, 206)
    p = chunk_pet("LanceSwordfish", grow=1.0, P2=(36, 70, 190), bill=(48, 64, 140), mouth=(30, 50, 120),
                  blush=(160, 190, 255))
    v = sculpt(p, p.part("Body", motion="swim"), studs="ts")
    v.box((0, 0.1, 1.08), (0.46, 0.64, 0.48), "P", rnd=0.36, stud=True)                       # the fat torpedo
    v.box((0, 0.78, 1.08), (0.28, 0.2, 0.3), "P", rnd=0.16)
    v.box((0, 1.02, 1.08), (0.14, 0.1, 0.16), "P", rnd=0.06)                                  # tail stalk
    v.paint(s_fn((-2, -2, -1), (2, 2, 0.98), lambda X, Y, Z: Z < 0.96), "S")                   # silver belly
    sail = s_slab([(-0.16, 1.48), (0.56, 1.48), (0.6, 1.68), (0.36, 2.3), (0.06, 2.5), (-0.12, 2.42)], 0, 0.06)
    v.add(sail, "P2")
    rays = s_fn((-1, -1, 0), (1, 1, 3), lambda X, Y, Z: np.abs(((Y + 0.1) / 0.17) - np.round((Y + 0.1) / 0.17)) < 0.2)
    move(v, glow(p, "Body", A), s_all(sail, s_fn((-1, -1, 1.62), (1, 1, 3),
                                                 lambda X, Y, Z: (Z > 1.62) & ~rays[2](X, Y, Z))), "A")
    h = head(p, (0, -0.7, 1.06), (0.44, 0.34, 0.42), rnd=0.3, cheeks=1, pivot=(0, -0.4, 1.0))
    h.paint(s_fn((-2, -2, -1), (2, 2, 0.98), lambda X, Y, Z: Z < 0.96), "S")
    face(p, 0.25, 1.16, EYE, blush="blush")
    h.stamp(["m....m", ".mmmm."], 0, 0.86, pal={"m": "mouth"})
    h.cap((0, -1.0, 1.02), (0, -2.3, 1.06), 0.12, 0.04, "bill")                               # the sword bill
    light_wings(p, (0.4, -0.12, 0.94), [((0.98, 0.28, 0.6), 0.12), ((1.0, 0.06, 0.84), 0.1), ((0.8, 0.46, 0.5), 0.09)],
                LIGHT, flat=(1.0, 1.0, 0.45))
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 1.04, 1.08)))
    t.box((0, 1.12, 1.08), (0.12, 0.08, 0.14), "P", rnd=0.04)
    t.cap((0, 1.12, 1.14), (0, 1.5, 1.76), 0.12, 0.07, "P", flat=(0.45, 1, 1))                # the crescent tail
    t.cap((0, 1.12, 1.02), (0, 1.5, 0.42), 0.12, 0.07, "P", flat=(0.45, 1, 1))
    halo(p, (0, -0.72, 1.86), r=0.28)
    return p


# ------------------------------------------------------------------------------------------------ Celestial

@species
def CoralFlamingo():
    """A round pink flamingo high on two long legs with webbed feet, a thick S neck, a pale beak bent down to a black tip,
    a crest and a tail of branching coral, folded wings with star dots joined by lines (the Celestial mark) and one star
    circling over its back."""
    S_, A = SPEC["CoralFlamingo"][4], SPEC["CoralFlamingo"][5]
    STAR = (255, 240, 190)
    p = chunk_pet("CoralFlamingo", grow=1.0, P2=(236, 96, 132), leg=(244, 112, 146), tip=(40, 30, 44),
                  coral=CORAL, coral2=CORAL2, mouth=(150, 60, 80), blush=(255, 96, 130))
    v = torso(p, (0, 0.12, 1.32), (0.48, 0.56, 0.4), rnd=0.34, fat=1)
    for s in p.sides():
        L = post_leg(p, s, "", 0.2, 0.12, 1.0, 0.11, "leg", knee=False, toes=False)
        L.ell((0.2, 0.12, 0.5), 0.13, "leg")                                                    # the knobbly joint
        L.box((0.2, -0.04, 0.05), (0.15, 0.22, 0.05), "leg", rnd=0.03)                          # webbed foot
        L.cut(s_box((0.2, -0.27, 0.05), (0.025, 0.06, 0.08)))
    for s in p.sides():
        nm = side_name(s)
        w = sculpt(p, p.part(nm, motion="flap", pivot=(0.48, -0.16, 1.5)), studs="ts")
        w.ell((0.5, 0.16, 1.34), (0.14, 0.46, 0.32), "P")                                      # the folded wing
        w.cap((0.5, 0.36, 1.4), (0.46, 0.8, 1.26), 0.16, 0.06, "P2")                           # flight feathers
        rows = star_rows([(0, 4), (5, 0), (10, 3), (14, 0)], big=(1,))
        w.stamp(rows, 0.14, 1.36, {"G": "A"}, glow(p, nm, A), mirror=s < 0, side="left" if s > 0 else "right",
                grow=1.0)
    H = p.part("Head", motion="nod", pivot=(0, -0.3, 1.58))
    h = sculpt(p, H, studs="ts")
    chain(h, [(0, -0.32, 1.52), (0, -0.56, 1.84), (0, -0.5, 2.16), (0, -0.3, 2.42), (0, -0.36, 2.7)],
          [0.18, 0.165, 0.155, 0.155, 0.17], "P")                                             # the thick S neck
    block(h, (0, -0.46, 2.92), (0.34, 0.33, 0.3), "P", 0.22)
    face(p, 0.19, 2.98, EYE, blush="blush")
    h.cap((0, -0.78, 2.86), (0, -1.06, 2.8), 0.12, 0.1, "S")                                  # the bent beak
    h.cap((0, -1.06, 2.8), (0, -1.1, 2.56), 0.1, 0.06, "S")
    h.paint(s_box((0, -1.08, 2.6), (0.2, 0.2, 0.1)), "tip", only="S")
    for x, lean in ((0.0, -10), (0.16, 22), (-0.16, -22)):                                     # the coral crest
        base = (x, -0.42, 3.18)
        tip = (x + 0.26 * math.sin(math.radians(lean)), -0.36, 3.18 + 0.28 * math.cos(math.radians(lean)))
        coral_sprig(h, base, tip, 0.06, twigs=1, spread=0.08)
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.62, 1.48)))
    for base, tip in (((0, 0.62, 1.46), (0, 0.98, 1.92)), ((0.14, 0.62, 1.4), (0.3, 0.96, 1.7)),
                      ((-0.14, 0.62, 1.4), (-0.3, 0.96, 1.7))):
        coral_sprig(t, base, tip, 0.07, twigs=2, spread=0.1)                                   # the coral tail
    orbit_star(p, (0, 0.24, 2.14), 0.46, STAR, r=0.18)
    return p


# ------------------------------------------------------------------------------------------------ Eternal

@species
def WishingStarfish():
    """A chubby pale-gold starfish standing up on two of its five round arms: white arm tips, a happy face in the
    middle with big eyes and a wide open smile, glowing cyan dots down every arm and two upper arms that wave. A ribbon
    of water runs round its feet and never stops turning (the Eternal mark); its trick is a cartwheel."""
    S_, A = SPEC["WishingStarfish"][4], SPEC["WishingStarfish"][5]
    p = chunk_pet("WishingStarfish", grow=1.0, mouth=(150, 70, 60), tongue=(255, 130, 140), blush=(255, 160, 130))
    Zc, La, ra, rb = 0.92, 0.92, 0.32, 0.2

    def arm(w, th, G):
        d = (math.sin(math.radians(th)), 0.0, math.cos(math.radians(th)))
        tip = (La * d[0], 0.0, Zc + La * d[2])
        w.cap((0.2 * d[0], 0.0, Zc + 0.2 * d[2]), tip, ra, rb, "P", flat=(1, 0.78, 1))
        w.paint(s_ell(tip, rb + 0.07), "S", only="P")                                          # the white tip
        for t in (0.46, 0.72):                                                                   # cyan dots
            r = ra + (rb - ra) * t
            move(w, G, s_ell((La * t * d[0], -0.78 * r, Zc + La * t * d[2]), 0.075), "A")

    v = sculpt(p, p.part("Body", motion="squish"), studs="ts")
    v.ell((0, 0, Zc), (0.54, 0.34, 0.52), "P")                                                  # the round middle
    DG = glow(p, "Body", A)
    for th in (0, 144, -144):
        arm(v, th, DG)
    v.cut(s_box((0, 0, -0.5), (3, 3, 0.5)))                                                     # flat soles
    for s in p.sides():
        nm = side_name(s, "Arm")
        d = (math.sin(math.radians(72)), 0.0, math.cos(math.radians(72)))
        a = sculpt(p, p.part(nm, motion="wave", pivot=(0.3 * d[0], 0, Zc + 0.3 * d[2])), studs="ts")
        arm(a, 72, glow(p, nm, A))
    face(p, 0.22, Zc + 0.1, EYE, blush="blush", parent="Body")
    v.stamp(["mmmmmmmm", "mttttttm", ".mttttm.", "..mmmm.."], 0, Zc - 0.17, pal={"m": "mouth", "t": "tongue"})
    eternal_loop(p, (0, 0, 0.26), 1.0, (96, 226, 246), kind="water", bits=(220, 255, 248), rise=0.1, h=0.07)
    return p


# ------------------------------------------------------------------------------------------------ Cosmic

@species
def HarlequinShrimp():
    """A lime mantis shrimp, long and fat with darker bands: big eyes on two stalks, two round orange clubs held up in
    front like boxing gloves, three orange legs a side and a fanned tail. A patch of starry sky sits in its back and two
    pearl planets circle over it (the Cosmic mark)."""
    S_, A = SPEC["HarlequinShrimp"][4], SPEC["HarlequinShrimp"][5]
    p = chunk_pet("HarlequinShrimp", grow=1.0, P2=(104, 196, 70), club2=(255, 196, 120), mouth=(50, 96, 36),
                  blush=(255, 160, 120))
    v = sculpt(p, p.part("Body", motion="breathe"), studs="ts")
    v.box((0, 0.1, 0.62), (0.44, 0.72, 0.3), "P", rnd=0.26, stud=True)                         # the long fat body
    for y in (-0.22, 0.06, 0.34, 0.62):
        v.paint(s_box((0, y, 0.9), (0.6, 0.035, 0.34)), "P2", only="P")                       # segment bands
    scuttler_legs(p, v, [(0.36, -0.3, 0.46), (0.4, 0.02, 0.46), (0.36, 0.34, 0.46)], 0.28, 0.08, 0.075, 0.065,
                  pal="S", tip="club2")
    h = head(p, (0, -0.74, 0.7), (0.4, 0.3, 0.28), rnd=0.22, cheeks=1, pivot=(0, -0.5, 0.6))
    h.stamp(["m....m", ".mmmm."], 0, 0.6, pal={"m": "mouth"})
    for x in (-0.27, 0.27):
        h.stamp(["bbb", "bbb"], x, 0.7, pal={"b": "blush"})
    for s in p.sides():
        nm = side_name(s, "Ear")                                                               # the eye stalks
        e = sculpt(p, p.part(nm, parent="Head", motion="twitch", pivot=(0.16, -0.8, 0.94)))
        e.cap((0.16, -0.8, 0.92), (0.2, -0.86, 1.18), 0.06, 0.055, "P")
        e.box((0.22, -0.9, 1.32), (0.15, 0.12, 0.15), "P", rnd=0.07)
        nm = side_name(s, "Arm")                                                               # the round clubs
        a = sculpt(p, p.part(nm, motion="snap", pivot=(0.26, -0.84, 0.46)), studs="ts")
        a.cap((0.26, -0.84, 0.46), (0.3, -1.06, 0.62), 0.09, 0.08, "S")
        a.ell((0.3, -1.14, 0.74), 0.17, "S")
        a.paint(s_ell((0.3, -1.3, 0.78), 0.1), "club2", only="S")
        move(a, glow(p, nm, A), s_ell((0.3, -1.32, 0.8), 0.05), "A")                           # a white shine
    face_on(p, "EarL", EYE, 0.22, 1.32, same=True)
    face_on(p, "EarR", EYE, 0.22, 1.32, same=True)
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.8, 0.6)), studs="ts")
    t.box((0, 0.92, 0.58), (0.26, 0.16, 0.2), "P", rnd=0.1)
    for ang in (-52, -26, 0, 26, 52):                                                          # the fanned tail
        d = (math.sin(math.radians(ang)), math.cos(math.radians(ang)))
        b = (0.52 * d[0], 1.02 + 0.5 * d[1], 0.5)
        t.cap((0.1 * d[0], 1.02, 0.54), b, 0.12, 0.1, "P", flat=(1, 1, 0.4))
        t.paint(s_ell(b, 0.13), "S", only="P")
    space_window(p, "Body", s_ell((0, 0.2, 0.92), (0.3, 0.46, 0.16)), side="top", rim=(200, 255, 140))
    planets(p, (0, 0.2, 1.7), 0.72, [((250, 246, 238), (255, 255, 255)), ((255, 214, 226), None)], r=(0.16, 0.12))
    return p


# ------------------------------------------------------------------------------------------------ Supreme

@species
def SunrayLionfish():
    """A round pearl lionfish with gold stripes, big eyes and a little smile: a fan of long coral-tipped spines rises
    from its back, two wide fans of fin rays spread at its sides and it has a
    fan tail; a gold crown and two halos over its head and rainbow lines on its fin rays (the Supreme mark). No belly
    spines: under a floater they read as legs."""
    S_, A = SPEC["SunrayLionfish"][4], SPEC["SunrayLionfish"][5]
    p = chunk_pet("SunrayLionfish", grow=1.0, mouth=(170, 90, 70), blush=(255, 170, 160))
    v = sculpt(p, p.part("Body", motion="swim"), studs="ts")
    v.box((0, 0.1, 1.16), (0.4, 0.56, 0.5), "P", rnd=0.38, stud=True)                         # the round body
    v.box((0, 0.68, 1.16), (0.16, 0.14, 0.2), "P", rnd=0.08)                                   # tail stalk
    for y in (-0.18, 0.12, 0.42):
        v.paint(s_box((0, y, 1.16), (0.6, 0.05, 0.7)), "S", only="P")                         # gold stripes
    for k in range(7):                                                                          # the spines on its back
        lean = math.radians(6 + 9 * k)
        L = 0.92 - 0.05 * k
        base = (0, -0.16 + 0.11 * k, 1.56)
        tip = (0, base[1] + L * math.sin(lean), 1.56 + L * math.cos(lean))
        v.cap(base, tip, 0.06, 0.035, "P")
        v.ell(tip, 0.07, "A")
    h = head(p, (0, -0.6, 1.2), (0.4, 0.3, 0.4), rnd=0.3, cheeks=1, pivot=(0, -0.35, 1.12))
    face(p, 0.23, 1.28, EYE, blush="blush")
    h.stamp(["m....m", ".mmmm."], 0, 1.02, pal={"m": "mouth"})
    for s in p.sides():                                                                         # the fans at its sides
        nm = side_name(s, "Fin")
        f = sculpt(p, p.part(nm, motion="flap", pivot=(0.38, -0.05, 1.0)))
        for k in range(6):
            a = math.radians(8 + 21 * k)
            L = 1.0 - 0.07 * k
            tip = (0.38 + L * math.cos(a) * 0.9, -0.05 + L * math.sin(a) * 0.9, 1.0 - 0.36 * L)
            f.cap((0.38, -0.05, 1.0), tip, 0.06, 0.035, "P")
            f.ell(tip, 0.065, "A")
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.78, 1.16)))
    t.add(s_slab([(0.8, 1.1), (0.8, 1.22), (1.22, 1.56), (1.34, 1.3), (1.34, 1.02), (1.22, 0.76)], 0, 0.04), "P")
    for ang in (-42, -14, 14, 42):                                                              # tail rays
        b = (0, 0.82 + 0.52 * math.cos(math.radians(ang)), 1.16 + 0.52 * math.sin(math.radians(ang)))
        t.cap((0, 0.82, 1.16), b, 0.05, 0.035, "P")
        t.ell(b, 0.06, "A")
    top = supreme_regalia(p, (0, -0.6, 1.66), r=0.26)
    for nm in ("FinL", "FinR", "Tail"):
        rainbow_edges(p, nm, only="P")
    return p


# ------------------------------------------------------------------------------------------------ Secret

@species
def SirenManatee():
    """The Secret of the lagoon: a pale aqua manatee dressed as a mermaid. It floats upright with a broad whiskered muzzle
    and big eyes, a crown of pink and pearl shells, a pearl necklace with a glowing pendant, flippers at its sides, and a
    tail that curls behind it into a round paddle trailing a long pink veil. Its set piece: an open gold-rimmed clam
    in its lap holding the great glowing pearl the first stars were born in."""
    S_, A = SPEC["SirenManatee"][4], SPEC["SirenManatee"][5]
    p = chunk_pet("SirenManatee", grow=1.0, P2=(226, 250, 255), P3=(150, 206, 226), veil=(255, 206, 222),
                  shell=(255, 214, 226), pearl=(255, 250, 240), gold=(255, 214, 110), clam=(250, 236, 226),
                  clam2=(236, 196, 200), nose=(90, 130, 150), mouth=(90, 120, 140), whisk=(120, 160, 176))
    v = sculpt(p, p.part("Body", motion="hover"), studs="ts")
    v.box((0, 0.06, 1.06), (0.62, 0.54, 0.6), "P", rnd=0.44, stud=True)                       # the round body
    v.box((0, 0.08, 0.62), (0.56, 0.5, 0.26), "P", rnd=0.24)                                  # a full round bottom
    v.paint(s_box((0, -0.5, 0.96), (0.44, 0.2, 0.56), rnd=0.14), "P2")                        # pale belly
    for k in range(15):                                                                         # the pearl necklace
        a = math.radians(-90 + 360.0 * k / 15)
        v.ell((0.5 * math.cos(a), 0.06 + 0.43 * math.sin(a), 1.5), 0.065, "pearl")
    NG = glow(p, "Body", PEARL)
    NG.ell((0, -0.44, 1.4), 0.09, "A")                                                         # its glowing pendant
    h = head(p, (0, -0.04, 2.06), (0.54, 0.46, 0.42), rnd=0.3, cheeks=1, pivot=(0, 0.0, 1.7))
    face(p, 0.28, 2.16, EYE, blush="blush")
    h.box((0, -0.54, 1.88), (0.34, 0.14, 0.2), "P2", rnd=0.1)                                  # the broad muzzle
    h.stamp(["n....n"], 0, 2.0, pal={"n": "nose"})
    h.stamp(["w.w....w.w", "..........", ".w......w."], 0, 1.86, pal={"w": "whisk"})
    h.stamp(["m....m", ".mmmm."], 0, 1.74, pal={"m": "mouth"})
    h.box((0, -0.06, 2.5), (0.42, 0.34, 0.04), "gold", rnd=0.02)                              # the shell crown
    SC = glow(p, "Head", PEARL, "2")
    for x, sz in ((0.0, 0.22), (0.26, 0.15), (-0.26, 0.15)):
        fan = s_fn((x - sz, -0.4, 2.5), (x + sz, -0.26, 2.5 + sz), lambda X, Y, Z, x=x, sz=sz: (
            (X - x) ** 2 + (Z - 2.52) ** 2 <= sz * sz) & (Z >= 2.52) & (np.abs(Y + 0.33) <= 0.05))
        h.add(fan, "shell")
        for k in range(5):                                                                     # its ribs
            a = math.radians(18 + 36 * k)
            h.paint(s_cap((x, -0.38, 2.53), (x + sz * math.cos(a), -0.38, 2.53 + sz * math.sin(a)), 0.02, 0.02), "clam2",
                    only="shell")
        SC.ell((x, -0.34, 2.53), 0.04, "A")
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.4, 0.62)), studs="ts")
    tp = [(0, 0.4, 0.6), (0, 0.8, 0.46), (0, 1.14, 0.5), (0, 1.36, 0.74)]
    chain(t, tp, [0.4, 0.3, 0.22, 0.16], "P")
    with p.at((0, 1.5, 0.92), (-35, 0, 0)):
        t.cyl((0, 0, 0), 0.38, 0.1, "P")                                                       # the round paddle
    VG = glow(p, "Tail", S_)
    for s in (1, -1):                                                                           # the long pink veil
        for k, (dy, dz) in enumerate(((0.5, -0.32), (0.66, 0.0), (0.56, 0.32))):
            a = (s * 0.18, 1.5, 0.92 + 0.6 * dz)
            b = (s * 0.42, 1.5 + dy, 0.92 + dz - 0.2)
            t.cap(a, b, 0.09, 0.05, "veil", flat=(0.35, 1, 1))
            move(t, VG, s_ell(b, 0.08), "A")
    for s in p.sides():
        f = sculpt(p, p.part(side_name(s, "Fin"), motion="flap", pivot=(0.56, -0.1, 1.36)))
        f.cap((0.56, -0.1, 1.36), (0.5, -0.5, 1.06), 0.13, 0.11, "P", flat=(0.6, 1, 1))       # flippers on the clam
    c = (0, -0.74, 0.98)
    v.add(s_fn((-0.46, -1.2, 0.82), (0.46, -0.3, 1.0), lambda X, Y, Z: (X ** 2 / 0.44 ** 2 + (Y - c[1]) ** 2 / 0.4 ** 2
                                                                        <= 1) & (Z >= 0.84 + 0.4 * ((Y - c[1]) ** 2 + X ** 2 * 0.3))), "clam")
    v.add(s_torus((0, c[1], 0.98), 0.4, 0.035, 0.035), "gold")                                # the gold rim
    v.add(s_fn((-0.46, -0.62, 0.98), (0.46, -0.44, 1.32), lambda X, Y, Z: (X ** 2 / 0.44 ** 2 + (Z - 0.98) ** 2 / 0.32 ** 2
                                                                         <= 1) & (Z >= 0.98) & (np.abs(Y + 0.5) <= 0.05)), "clam")
    for k in range(5):                                                                          # the upper valve's ribs
        a = math.radians(22 + 34 * k)
        v.paint(s_cap((0, -0.5, 1.0), (0.42 * math.cos(a), -0.5, 1.0 + 0.3 * math.sin(a)), 0.025, 0.025), "clam2",
                only="clam")
    glow(p, "Body", PEARL, "2").ell((0, -0.78, 1.14), 0.2, "A")                                # the great pearl
    return p
