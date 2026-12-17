"""Section 11, Mount Olympus (Day 17 wave 2, fat and cute; see tools/art/chunk.py): AmbrosiaBee, HeraldRooster,
HalcyonKingfisher, HerculesBeetle, HopliteBoar, ZeusEagle, OracleDolphin, MarbleCerberus
(docs/DAY17_SECTIONS_PETS_DESIGN.md 2.2). White marble, gold and laurel on warm animals; the glowing pieces are nectar,
foam, light and lightning. Rarity marks of the top rarities come from marks.py; the laurel wreath is local (wreath)."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chunk import *          # noqa: F401,F403,E402
from walkers import legs, ear          # noqa: E402
from winged import side_name, folded_wing, feather_wing, bird_leg, chain, finger, plate, polar          # noqa: E402
from round import glow, s_slab, s_torus          # noqa: E402
from marks import halo, constellation, orbit_star          # noqa: E402

LAUREL = (255, 206, 70)          # gold laurel leaves
LAUREL2 = (222, 160, 40)         # their darker half
STAR = (255, 236, 160)           # constellation dots and the orbiting star
KEY = [r * 4 for r in ["GGGGGG.",          # a Greek key (meander) band, black on terracotta
                       ".....G.",
                       ".GGG.G.",
                       ".G...G.",
                       ".GGGGG."]]
WAVE = ["..GG......GG......",
        ".G..G....G..G....G",
        "G....G..G....G..G.",
        "......GG......GG.."]


def wreath(v, c, R, n=12, leaf=(0.12, 0.05, 0.065), band=0.04, tilt=(0, 0, 0), pal=("laurel", "laurel2")):
    """a laurel wreath lying level round c (turned by tilt): a thin band of radius R and n leaves along it in two rows,
    the upper row leaning out. The leaves alternate the two palette keys"""
    with v.pet.at(c, tilt):
        v.add(s_torus((0, 0, 0), R, band, band), pal[1])
        for k in range(n):
            a = 360.0 * k / n
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            v.ell((R * ca, R * sa, 0.03), leaf, pal[k % 2], rot=(25, 0, a + 90))
            v.ell(((R + 0.03) * ca, (R + 0.03) * sa, 0.1), leaf, pal[(k + 1) % 2], rot=(-35, 0, a + 90 + 180 / n))


# ------------------------------------------------------------------------------------------------ Epic

@species
def AmbrosiaBee():
    """A fat honey bee: a round body striped in yellow and dark brown, a fluffy cream collar, a big round head with ball
    antennae, small clear wings, a little stinger, and a tiny gold amphora held under it in its front legs. Glowing
    nectar wells up at the amphora's mouth and drips down its front (the Epic glow)."""
    NECTAR = (255, 226, 110)
    p = chunk_pet("AmbrosiaBee", grow=1.0, fuzz=SPEC["AmbrosiaBee"][5], glass=(236, 246, 255), vein=(200, 216, 236),
                  gold=(206, 136, 30), gold2=(255, 222, 130), mouth=(110, 56, 30), blush=(255, 150, 110))
    v = sculpt(p, p.part("Body", motion="hover"), studs="ts")
    v.box((0, 0.22, 1.3), (0.62, 0.62, 0.58), "P", rnd=0.42, stud=True)                     # the striped ball
    for y in (0.14, 0.52):
        v.paint(s_box((0, y, 1.3), (1, 0.09, 1)), "S")                                       # dark stripes
    v.cap((0, 0.78, 1.24), (0, 1.04, 1.08), 0.12, 0.04, "S")                                 # stinger
    v.box((0, -0.34, 1.32), (0.66, 0.14, 0.56), "fuzz", rnd=0.3)                             # the fluffy collar
    for k in range(10):
        a = math.radians(18 + 36 * k)
        v.ell((0.62 * math.cos(a), -0.36, 1.32 + 0.52 * math.sin(a)), (0.14, 0.12, 0.14), "fuzz")
    for s in p.sides():                                                                       # six legs: four hold the jar
        v.cap((0.26, -0.22, 0.86), (0.2, -0.12, 0.6), 0.075, 0.07, "S")
        v.cap((0.34, 0.1, 0.86), (0.26, 0.0, 0.56), 0.075, 0.07, "S")
        v.cap((0.36, 0.44, 0.9), (0.44, 0.62, 0.66), 0.075, 0.06, "S")                       # the hind pair tucked
    h = head(p, (0, -0.76, 1.42), (0.52, 0.4, 0.44), rnd=0.3, cheeks=1)
    face(p, 0.27, 1.48, EYE, blush="blush")
    h.stamp(["m....m", ".mmmm."], 0, 1.16, pal={"m": "mouth"})
    for s in p.sides():                                                                       # ball antennae
        e = sculpt(p, p.part("EarL" if s > 0 else "EarR", parent="Head", motion="twitch", pivot=(0.2, -0.84, 1.8)))
        e.cap((0.2, -0.84, 1.78), (0.36, -1.02, 2.2), 0.05, 0.045, "S")
        e.ell((0.4, -1.06, 2.28), (0.1, 0.1, 0.1), "S")
    for s in p.sides():                                                                       # small clear wings
        w = sculpt(p, p.part(side_name(s), motion="flap", pivot=(0.26, 0.1, 1.8)))
        for c, r, rot in (((0.56, 0.06, 2.06), (0.42, 0.2, 0.055), (0, -38, -20)),
                          ((0.5, 0.4, 1.96), (0.3, 0.16, 0.055), (0, -28, 22))):
            w.ell(c, r, "glass", rot=rot)
            w.paint(s_ell(c, (r[0] * 0.9, 0.03, 0.2), rot=rot), "vein")
    Y = -0.06                                                                                 # the amphora's axis
    a = sculpt(p, p.part("Amphora", motion="sway", pivot=(0, Y, 0.68)))
    a.cyl((0, Y, 0.04), 0.14, 0.08, "gold2")                                                  # foot
    a.cyl((0, Y, 0.14), 0.09, 0.14, "gold")
    a.ell((0, Y, 0.36), (0.27, 0.27, 0.22), "gold")                                           # belly, widest high up
    a.cyl((0, Y, 0.6), 0.09, 0.12, "gold")                                                    # neck
    a.cyl((0, Y, 0.68), 0.16, 0.05, "gold2")                                                  # flared lip
    a.paint(s_box((0, Y, 0.4), (0.4, 0.4, 0.035)), "fuzz")                                    # one cream band
    for s in p.sides():
        a.cap((0.08, Y, 0.62), (0.34, Y, 0.6), 0.045, 0.045, "gold2")                         # handles stand out
        a.cap((0.34, Y, 0.6), (0.27, Y, 0.42), 0.045, 0.045, "gold2")
    g = glow(p, "Amphora", NECTAR)
    g.ell((0, Y, 0.72), (0.12, 0.12, 0.045), "A")                                             # nectar at the mouth
    g.cap((0.05, -0.2, 0.68), (0.1, -0.34, 0.38), 0.05, 0.05, "A")                            # its drip
    g.ell((0.11, -0.34, 0.3), (0.085, 0.085, 0.095), "A")                                     # the drop
    return p


@species
def HeraldRooster():
    """A terracotta-red rooster: a tall gold comb, a red wattle, a gold cape of neck hackles, darker folded wings, a
    sweeping sickle plume of gold tail feathers, and little winged sandals: a strap round each ankle with white wings."""
    p = chunk_pet("HeraldRooster", grow=1.0, P2=(170, 56, 40), gold2=(236, 160, 40), beak=(255, 196, 70), B2=(222, 140, 40),
                  wattle=(206, 34, 46), leg=(240, 176, 70), sandal=(140, 86, 50), feather=SPEC["HeraldRooster"][5],
                  feather2=(214, 220, 232))
    q = p.pitch
    v = torso(p, (0, 0.12, 0.94), (0.58, 0.58, 0.44))
    v.paint(s_box((0, -0.22, 1.32), (0.7, 0.42, 0.14), rnd=0.06), "S")                       # the gold hackle cape
    for s in p.sides():
        for y, x in ((-0.44, 0.5), (-0.2, 0.62)):
            v.box((x, y, 1.14), (0.1, 0.11, 0.14), "S", taper=(0.7, 0.3), rot=(180, 0, 0))
    for x in (0.3, 0.0, -0.3):
        v.box((x, -0.6, 1.06), (0.12, 0.1, 0.16), "S", taper=(0.35, 0.7), rot=(180, 0, 0))
    for s in p.sides():
        L = bird_leg(p, s, 0.28, 0.06, 0.54, 0.15, "leg", "leg")
        L.paint(s_fn((-2, -2, -1), (2, 2, 0.05), lambda X, Y, Z: Z < 0.05), "sandal")         # the sandal's sole
        L.box((0.28, 0.06, 0.24), (0.15 + q, 0.15 + q, 0.04), "sandal", rnd=0.02)             # its ankle strap
        for a, ln in ((56, 0.34), (30, 0.42), (4, 0.34)):                                     # the ankle wing, spread out
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            L.cap((0.4, 0.12, 0.24), (0.4 + ln * ca, 0.2 + 0.25 * ln, 0.24 + ln * sa), 0.075, 0.055, "feather",
                  flat=(1, 0.55, 1))
        L.paint(s_box((0.4, 0.12, 0.24), (0.14, 0.3, 0.3)), "feather2", only="feather")       # grey root
    h = head(p, (0, -0.2, 1.74), (0.54, 0.5, 0.44))
    face(p, 0.31, 1.78, EYE, blush="blush")
    h.box((0, -0.76, 1.62), (0.14, 0.12, 0.1), "beak", rnd=0.04)                              # beak
    h.box((0, -0.9, 1.59), (0.08, 0.06, 0.07), "beak")
    h.paint(s_box((0, -0.86, 1.54), (0.16, 0.16, 0.02)), "B2", only="beak")
    for s in p.sides():
        h.ell((0.07, -0.72, 1.38), (0.08, 0.07, 0.13), "wattle")                              # the wattle
    for y, ht, r in ((-0.5, 0.3, 0.12), (-0.28, 0.48, 0.14), (-0.04, 0.5, 0.14), (0.18, 0.34, 0.12)):
        h.cap((0, y, 2.1), (0, y + 0.05, 2.1 + ht), r, r * 0.8, "S", flat=(1.0, 1, 1))         # the tall gold comb
    h.paint(s_box((0, -0.2, 2.18), (0.2, 0.6, 0.05)), "gold2", only="S")
    for s in p.sides():
        nm = side_name(s)
        w = sculpt(p, p.part(nm, motion="flap", pivot=(0.56, -0.1, 1.12)), studs="ts")
        folded_wing(p, w, glow(p, nm, (255, 255, 255)), (-0.08, 1.1), 0.56, [(a, L_, 0.16, [(1.0, "P2"), (0.6, pal)])
                    for a, L_, pal in ((-8, 0.98, "P"), (-30, 0.94, "P2"), (-55, 0.8, "P"))], (0.22, 0.2, "S"))
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.62, 1.1)), studs="ts")
    t.box((0, 0.72, 1.12), (0.24, 0.16, 0.2), "P2", rnd=0.08)                                 # tail coverts
    for a, k, pal in ((-20, 0.86, "gold2"), (20, 0.86, "gold2"), (0, 1.0, "S")):              # the sickle plume
        with p.at((0, 0.66, 1.12), (0, 0, a)):
            pts = [(0, 0.04, 0.06), (0, 0.3 * k, 0.6 * k), (0, 0.6 * k, 1.04 * k), (0, 0.92 * k, 1.2 * k),
                   (0, 1.12 * k, 1.04 * k), (0, 1.16 * k, 0.76 * k)]
            chain(t, pts, [0.17, 0.16, 0.15, 0.13, 0.1, 0.06], pal, flat=(0.5, 1, 1))
    return p


# ------------------------------------------------------------------------------------------------ Legendary

@species
def HalcyonKingfisher():
    """A fat turquoise kingfisher: an orange breast and cheeks, a white collar and throat, a black dagger beak half as
    long as its body, a spiky crest, folded wings with glowing wave marks, red feet, and (its Legendary outline prop) a
    short tail that rises into a curling sea wave with a glowing crest of foam: the calm sea of the halcyon days."""
    WAVE_RGB, FOAM = (150, 240, 255), (236, 252, 255)
    p = chunk_pet("HalcyonKingfisher", grow=1.0, P2=(16, 120, 176), cream=SPEC["HalcyonKingfisher"][5], beak=(44, 40, 52),
                  B2=(86, 80, 96), leg=(236, 84, 60), sea=(22, 90, 170), sea2=(60, 150, 214))
    v = torso(p, (0, 0.12, 0.98), (0.56, 0.56, 0.46), motion="hover")
    v.paint(s_box((0, -0.46, 0.9), (0.48, 0.3, 0.44), rnd=0.1), "S")                         # orange breast
    v.paint(s_fn((-2, -2, -1), (2, 2, 0.66), lambda X, Y, Z: Z < 0.66), "S")
    for s in p.sides():
        bird_leg(p, s, 0.26, 0.06, 0.56, 0.14, "leg", "leg")
    h = head(p, (0, -0.18, 1.82), (0.56, 0.5, 0.44))
    h.paint(s_box((0, -0.18, 2.2), (0.7, 0.6, 0.1)), "P2", only="P")                        # darker cap
    for s in p.sides():
        h.paint(s_box((0.5, -0.36, 1.56), (0.2, 0.3, 0.1)), "S", only="P")                  # orange cheek stripe
        h.paint(s_box((0.5, 0.1, 1.5), (0.2, 0.18, 0.16)), "cream", only="P")               # white neck patch
    h.paint(s_box((0, -0.66, 1.46), (0.32, 0.14, 0.1)), "cream")                             # white throat
    face(p, 0.32, 1.88, EYE_BOX, blush="blush")
    h.cap((0, -0.6, 1.68), (0, -1.56, 1.58), 0.17, 0.035, "beak", flat=(0.85, 1, 0.9))       # the dagger beak
    h.paint(s_box((0, -1.1, 1.58), (0.2, 0.5, 0.015)), "B2", only="beak")
    for a, b, r in (((0, -0.34, 2.2), (0, -0.24, 2.62), 0.12), ((0, -0.1, 2.2), (0, 0.14, 2.6), 0.13),
                    ((0, 0.12, 2.14), (0, 0.44, 2.44), 0.12), ((0, 0.28, 1.98), (0, 0.62, 2.12), 0.1),
                    ((0.14, -0.04, 2.18), (0.3, 0.2, 2.46), 0.09), ((-0.14, -0.04, 2.18), (-0.3, 0.2, 2.46), 0.09)):
        h.cap(a, b, r, 0.035, "P2")                                                          # the spiky crest
    for s in p.sides():
        nm = side_name(s)
        w = sculpt(p, p.part(nm, motion="flap", pivot=(0.56, -0.2, 1.18)), studs="ts")
        folded_wing(p, w, glow(p, nm, (255, 255, 255)), (-0.14, 1.14), 0.56, [(a, L_, 0.16, [(1.0, "P2"), (0.84, pal)])
                    for a, L_, pal in ((-8, 1.0, "P"), (-30, 0.96, "P2"), (-55, 0.82, "P"))], (0.22, 0.2, "P"))
    sculpt(p, "WingL").stamp(WAVE, 0.3, 1.16, pal={"G": "A"}, into=glow(p, "WingL", WAVE_RGB, "2"), side="left", grow=1.0)
    sculpt(p, "WingR").stamp(WAVE, 0.3, 1.16, pal={"G": "A"}, into=glow(p, "WingR", WAVE_RGB, "2"), mirror=True,
                             side="right", grow=1.0)
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.62, 0.98)), studs="ts")
    t.box((0, 0.84, 0.98), (0.2, 0.24, 0.1), "P2", rnd=0.04, taper=(0.8, 1))                  # the short tail
    cy, cz, ro, a0, a1, T = 1.32, 1.52, 0.56, -90.0, 175.0, 0.22                              # the curl of the wave

    def curl(X, Y, Z):
        r = np.sqrt((Y - cy) ** 2 + (Z - cz) ** 2)
        ang = np.degrees(np.arctan2(Z - cz, Y - cy))
        u = np.clip((ang - a0) / (a1 - a0), 0, 1)
        wid = 0.4 * (1 - 0.6 * u)
        return (np.abs(X) <= T * (1 - 0.35 * u)) & (ang >= a0) & (ang <= a1) & (r <= ro) & (r >= ro - wid)
    wave = s_fn((-T, cy - ro, cz - ro), (T, cy + ro, cz + ro), curl)
    t.add(wave, "sea", stud=True)
    t.add(s_box((0, 1.0, 1.1), (T * 0.95, 0.34, 0.14), rnd=0.08), "sea")                      # the swell to the tail
    t.paint(s_fn((-1, 0.6, 1.3), (1, 2.0, 2.3), lambda X, Y, Z: Z > 1.5), "sea2", only="sea")
    G = glow(p, "Tail", FOAM)
    crest = s_all(wave, s_fn((-1, 0, 1.55), (1, 1.3, 2.3), lambda X, Y, Z: Y < 1.2))
    G.add(crest, "A")                                                                         # the foam crest
    t.cut(crest)
    for c, r in (((0, 0.84, 1.66), 0.09), ((0, 0.9, 1.84), 0.07), ((0, 1.62, 1.98), 0.08)):   # spray, on the wave
        G.ell(c, r, "A")
    return p


# ------------------------------------------------------------------------------------------------ Mythic

@species
def HerculesBeetle():
    """An olive-gold Hercules beetle: a big black head with a cream face, from which the giant pincer grows (one long
    horn above curving down, one below curving up), a gold laurel crown round the upper horn's root (the Mythic mark),
    domed wing cases with a black seam, six black legs (the front and hind pairs move, the middle pair is sculpted on
    the body), and a broken marble column with a gold capital carried on its back."""
    p = chunk_pet("HerculesBeetle", grow=1.0, laurel=LAUREL, laurel2=LAUREL2, P2=(170, 158, 60),
                  marble=SPEC["HerculesBeetle"][5], flute=(226, 212, 180), capital=(255, 206, 70), mouth=(60, 36, 30))
    q = p.pitch
    v = sculpt(p, p.part("Body", motion="breathe"), studs="ts")
    v.box((0, 0.42, 0.86), (0.62, 0.68, 0.5), "P", rnd=0.36, stud=True)                     # the wing cases
    v.paint(s_box((0, 0.46, 1.4), (0.9 * q, 0.8, 0.3)), "S")                                  # their seam
    v.paint(s_fn((-2, -2, -1), (2, 2, 0.52), lambda X, Y, Z: Z < 0.52), "S")                  # dark underside
    for s in p.sides():
        v.paint(s_box((0.62, 0.42, 0.86), (0.04, 0.6, 0.2)), "P2", only="P")                 # a shade down the flank
        v.cap((0.36, 0.3, 0.5), (0.72, 0.3, 0.4), 0.1, 0.09, "S")                             # the middle legs
        v.box((0.72, 0.28, 0.21), (0.1, 0.12, 0.21), "S", rnd=0.04)
        for tag, y in (("F", -0.24), ("H", 0.86)):
            L = post_leg(p, s, tag, 0.66, y, 0.5, 0.1, "S", foot="S", knee=False, toes=False, foot_h=0.1)
            L.cap((0.36, y, 0.52), (0.66, y, 0.44), 0.1, 0.1, "S")                            # the femur out to the side
    with p.at((0, 0.72, 1.52), (0, 0, 8)):                                                    # the broken column on its back
        v.cyl((0, 0, 0), 0.22, 1.2, "marble", rot=(90, 0, 0))
        for k in range(8):
            a = math.radians(22.5 + 45 * k)
            v.paint(s_box((0.22 * math.cos(a), 0.0, 0.22 * math.sin(a)), (0.035, 0.6, 0.035)), "flute", only="marble")
        v.box((0, 0.6, 0), (0.28, 0.07, 0.28), "capital", rnd=0.03)                          # its gold capital, at the back
        v.box((0, 0.51, 0), (0.25, 0.035, 0.25), "capital", rnd=0.02)
        v.cut(s_all(s_cyl((0, -0.5, 0), 0.24, 0.4, rot=(90, 0, 0)),                           # the broken end, at the front
                    s_fn((-1, -1, -1), (1, 0, 1), lambda X, Y, Z: Y < -0.5 + 0.22 * X - 0.14 * Z + 0.06 * np.sign(np.sin(X * 40)))))
    h = head(p, (0, -0.46, 0.9), (0.52, 0.36, 0.44), "S", rnd=0.24, cheeks=0, pivot=(0, -0.2, 0.8))
    h.paint(s_box((0, -0.84, 0.9), (0.46, 0.08, 0.34), rnd=0.14), "P")                        # the olive-gold face
    face(p, 0.25, 0.96, EYE, blush="blush")
    h.stamp(["m....m", ".mmmm."], 0, 0.72, pal={"m": "mouth"})
    chain(h, [(0, -0.56, 1.24), (0, -0.96, 1.6), (0, -1.4, 1.68), (0, -1.68, 1.5), (0, -1.74, 1.26)],
          [0.2, 0.17, 0.13, 0.1, 0.05], "S", flat=(0.7, 1, 1))                               # the upper horn
    for y in (-1.0, -1.3):
        h.ell((0, y, 1.5), (0.06, 0.07, 0.06), "S")                                          # its teeth
    chain(h, [(0, -0.72, 0.56), (0, -1.14, 0.58), (0, -1.48, 0.76), (0, -1.6, 1.04)], [0.16, 0.13, 0.09, 0.05], "S",
          flat=(0.7, 1, 1))                                                                   # the lower horn
    wreath(h, (0, -0.48, 1.34), 0.42, tilt=(-8, 0, 0))                                         # the laurel crown
    return p


# ------------------------------------------------------------------------------------------------ Sacred

@species
def HopliteBoar():
    """A black boar banded in terracotta like a Greek vase (a meander key round its middle, rings on its legs, a
    terracotta band across the eyes), a terracotta snout, ivory tusks, a bronze Greek helmet with a nose guard and cheek
    plates, a tall arched azure crest (the mohawk), and the thin gold halo of the Sacred pets over it all."""
    p = chunk_pet("HopliteBoar", grow=1.0, A2=(36, 100, 210), tusk=(252, 244, 226), bronze=(232, 180, 84), bronze2=(170, 112, 46),
                  snout=(170, 120, 128), nose=(70, 30, 36), hoof=(24, 18, 22), mouth=(70, 20, 26), inner=(150, 70, 50),
                  blush=(240, 110, 90))
    v = torso(p, (0, 0.2, 0.88), (0.56, 0.64, 0.46))
    v.paint(s_box((0, 0.2, 0.88), (1, 1, 0.19)), "S")                                         # the terracotta band
    v.stamp_sides(KEY, 0.2, 0.88, pal={"G": "P"})                                             # with its black key
    v.paint(s_box((0, 0.2, 1.34), (0.3, 0.7, 0.03)), "S", only="P")                           # a thin line on the back
    for s, L, y in legs(p, x=0.35, yf=-0.18, yh=0.6, top=0.54, r=0.2, foot="hoof", foot_h=0.12):
        L.paint(s_box((s * 0.35, y, 0.22), (0.4, 0.4, 0.035)), "S", only="P")                # vase rings on the legs
    h = head(p, (0, -0.6, 1.5), (0.56, 0.46, 0.44))
    h.paint(s_box((0, -1.06, 1.56), (0.5, 0.07, 0.19)), "S", only="P")                       # the band across the eyes
    face(p, 0.3, 1.56, EYE, blush="blush")
    h.box((0, -1.14, 1.3), (0.27, 0.12, 0.16), "snout", rnd=0.06)                             # the snout
    h.stamp(["nn..nn", "nn..nn"], 0, 1.3, pal={"n": "nose"})
    h.stamp(["m......m", ".mmmmmm."], 0, 1.12, pal={"m": "mouth"})
    for s in p.sides():
        chain(h, [(0.2, -1.04, 1.14), (0.32, -1.16, 1.24), (0.34, -1.22, 1.42)], [0.07, 0.06, 0.03], "tusk")   # tusks
    h.box((0, -0.6, 1.98), (0.6, 0.5, 0.14), "bronze", rnd=0.12, stud=True)                   # the helmet's bowl
    h.box((0, -1.06, 1.84), (0.52, 0.06, 0.06), "bronze2", rnd=0.02)                          # its brow ridge
    h.box((0, -1.06, 1.66), (0.05, 0.05, 0.14), "bronze", rnd=0.02)                           # the nose guard
    for s in p.sides():
        ear(p, s, (0.66, -0.3, 1.98), (0.14, 0.08, 0.18), "P", "inner", tilt=48, taper=0.3, motion="twitch")
    h.box((0, -0.5, 2.16), (0.12, 0.42, 0.05), "bronze2", rnd=0.02)                           # the crest's holder
    crest = s_fn((-0.17, -1.1, 2.12), (0.17, 0.1, 2.7), lambda X, Y, Z: (np.abs(X) <= 0.17) & (Z >= 2.12) & (
        ((Y + 0.5) / 0.56) ** 2 + ((Z - 2.12) / 0.52) ** 2 <= 1))
    h.add(crest, "A")                                                                         # the azure crest
    for y in np.arange(-1.02, 0.1, 0.22):
        h.paint(s_all(crest, s_box((0, y, 2.4), (0.3, 0.055, 0.4))), "A2")                    # its brush strokes
    halo(p, (0, -0.5, 2.88), r=0.4)
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.82, 1.12)))
    t.cap((0, 0.82, 1.12), (0, 0.98, 0.9), 0.06, 0.05, "P")
    t.box((0, 1.0, 0.8), (0.09, 0.08, 0.12), "S", rnd=0.04)                                   # terracotta tuft
    return p


# ------------------------------------------------------------------------------------------------ Divine

@species
def ZeusEagle():
    """A storm-blue eagle: a white head with a proud brow and a hooked gold beak, broad wings spread wide and edged in
    light, a white fan tail, feathered legs on gold feet that grip a glowing gold lightning bolt, a collar of light
    rays round its neck and the gold halo (the Divine mark: halo + collar of light)."""
    LIGHT, RAYS, BOLT = (214, 236, 255), (255, 232, 150), SPEC["ZeusEagle"][5]
    p = chunk_pet("ZeusEagle", grow=1.0, P2=(40, 72, 160), P3=(130, 170, 245), beak=SPEC["ZeusEagle"][5], B2=(226, 160, 40),
                  talon=(255, 214, 90), claw=(50, 46, 60))
    v = torso(p, (0, 0.12, 0.98), (0.58, 0.56, 0.46), motion="hover")
    v.stamp(["c..c..c..c", ".c..c..c..", "c..c..c..c", ".c..c..c.."], 0, 0.86, pal={"c": "P3"})   # chest feathers
    for s in p.sides():
        L = bird_leg(p, s, 0.28, 0.04, 0.56, 0.18, "P", "talon")
        for dx in (-0.14, 0.0, 0.14):                                                         # talons curled over the bolt
            L.cap((0.28 + dx, -0.42, 0.14), (0.28 + dx, -0.5, 0.36), 0.05, 0.035, "claw")
    v.cap((0, 0.3, 1.36), (0, -0.1, 1.44), 0.3, 0.3, "S")                                     # white nape under the head
    BG = glow(p, "Body", RAYS)
    for k in range(12):                                                                       # the collar of light rays
        a = math.radians(30 * k + 15)
        d = (math.cos(a), math.sin(a))
        BG.cap((0.5 * d[0], -0.16 + 0.46 * d[1], 1.4), (0.86 * d[0], -0.16 + 0.8 * d[1], 1.26), 0.08, 0.035, "A")
    BB = glow(p, "Body", BOLT, "2")                                                           # the bolt in its talons
    pts = [(-0.92, -0.42, 0.5), (-0.36, -0.42, 0.28), (-0.2, -0.42, 0.42), (0.3, -0.42, 0.2), (0.46, -0.42, 0.34),
           (0.96, -0.42, 0.12)]
    chain(BB, pts, [0.11, 0.11, 0.11, 0.1, 0.09, 0.035], "A", flat=(1, 0.7, 1))
    h = head(p, (0, -0.2, 1.84), (0.56, 0.5, 0.44), "S")
    face(p, 0.32, 1.88, EYE_ANGRY, blush="blush")
    h.box((0, -0.78, 1.7), (0.18, 0.16, 0.13), "beak", rnd=0.05)                              # the hooked gold beak
    h.box((0, -0.96, 1.6), (0.1, 0.07, 0.15), "beak", rnd=0.03)
    h.paint(s_box((0, -0.86, 1.58), (0.2, 0.2, 0.02)), "B2", only="beak")
    for s in p.sides():
        nm = side_name(s)
        root = (0.5, 1.3)
        w = sculpt(p, p.part(nm, motion="flap", pivot=(0.5, 0.22, 1.3)), studs="ts")
        WG = glow(p, nm, LIGHT)
        feather_wing(p, w, root, 0.24, [(a, L_, 0.2, [(1.0, "A"), (0.86, "P"), (0.5, "P2")]) for a, L_ in (
            (68, 1.3), (50, 1.62), (32, 1.82), (14, 1.82), (-4, 1.6), (-22, 1.24))], glow=WG)
        w.add(plate(p, finger(root, polar(root, 40, 0.74), 0.28, 0.22), 0.24 - p.pitch, 8), "P2", stud=True)   # shoulder
        w.add(plate(p, finger(polar(root, 70, 0.2), polar(root, 24, 1.0), 0.08), 0.24 - 2 * p.pitch, 10), "P3")
    t = sculpt(p, p.part("Tail", motion="fan", pivot=(0, 0.62, 0.86)), studs="ts")
    for a in (-30, 30, -15, 15, 0):
        with p.at((0, 0.56, 0.86), (-20, 0, a)):
            t.box((0, 0.32, 0), (0.14, 0.36, 0.08), "S", rnd=0.05)                           # the white fan tail
    halo(p, (0, -0.24, 2.54), r=0.36)
    return p


# ------------------------------------------------------------------------------------------------ Celestial

@species
def OracleDolphin():
    """A pearl-rose dolphin caught mid-leap: its body bends in an arc from a nose held low to a tail curving down, with
    a pearl-white belly and beak, a laurel crown of gold on its head, a swept dorsal fin, flippers, flukes, star dots
    joined by lines glowing along its back (the Celestial mark) and one star orbiting over it."""
    GOLD_STAR = (255, 214, 90)
    p = chunk_pet("OracleDolphin", grow=1.0, laurel=LAUREL, laurel2=LAUREL2, P2=(206, 120, 160), fin=(236, 160, 186),
                  mouth=(160, 90, 120), blush=(255, 140, 160))
    v = sculpt(p, p.part("Body", motion="swim"), studs="ts")
    v.cap((0, -0.5, 1.5), (0, 0.04, 1.8), 0.54, 0.58, "P", flat=(0.9, 1, 1))                 # the body arches up...
    v.cap((0, 0.04, 1.8), (0, 0.56, 1.58), 0.58, 0.46, "P", flat=(0.9, 1, 1))                # ...and over
    v.paint(s_fn((-2, -2, 1.7), (2, 2, 3), lambda X, Y, Z: Z > 1.98 - 0.12 * Y ** 2), "P2")  # darker rose back
    v.paint(s_fn((-2, -2, -1), (2, 2, 1.5), lambda X, Y, Z: Z < 1.38 + 0.1 * Y), "S")        # pearl belly
    v.add(s_slab([(-0.14, 2.26), (0.3, 2.74), (0.42, 2.7), (0.42, 2.2)], 0, 0.075), "P2")   # the dorsal fin
    CG = glow(p, "Body", GOLD_STAR)
    constellation(v, CG, [(0, 7), (6, 1), (13, 4), (19, 0)], 0.04, 2.02, "sides", big=(1,))
    h = head(p, (0, -0.8, 1.36), (0.5, 0.44, 0.44), rnd=0.3, cheeks=1, pivot=(0, -0.5, 1.4))
    h.paint(s_fn((-2, -2, -1), (2, 2, 1.22), lambda X, Y, Z: Z < 1.2), "S")                   # pearl throat
    face(p, 0.28, 1.5, EYE, blush="blush")
    h.box((0, -1.32, 1.08), (0.22, 0.16, 0.1), "S", rnd=0.06)                                 # the beak, held low
    h.stamp(["m....m", ".mmmm."], 0, 1.24, pal={"m": "mouth"})
    wreath(h, (0, -0.8, 1.8), 0.46)                                                            # the laurel crown
    for s in p.sides():
        nm = side_name(s, "Fin")
        f = sculpt(p, p.part(nm, motion="flap", pivot=(0.42, -0.3, 1.24)))
        with p.at((0.42, -0.3, 1.24), (0, -40, -20)):
            f.add(s_slab([(-0.04, 0.12), (0.12, -0.1), (0.5, -0.18), (0.56, 0.06), (0.24, 0.2)], 0.0, 0.06, axis="z"), "fin")
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.56, 1.58)), studs="ts")
    t.cap((0, 0.56, 1.58), (0, 0.98, 1.16), 0.44, 0.26, "P", flat=(0.9, 1, 1))                # the tail stock curves down
    t.cap((0, 0.98, 1.16), (0, 1.16, 0.7), 0.26, 0.13, "P", flat=(0.9, 1, 1))
    t.paint(s_fn((-2, -2, 1.5), (2, 2, 3), lambda X, Y, Z: Z > 1.8 - 0.5 * (Y - 0.6)), "P2")
    for s in p.sides():                                                                       # the flukes, swept back
        with p.at((0, 1.16, 0.62), (40, 0, 0)):
            t.add(s_slab([(0.0, -0.06), (0.56, 0.14), (0.54, 0.34), (0.12, 0.22), (0.0, 0.2)], 0.0, 0.06, axis="z"), "fin")
    orbit_star(p, (0, 0.0, 3.0), 0.84, STAR, r=0.2)
    return p


# ------------------------------------------------------------------------------------------------ Secret

def pup_head(p, name, c, half, yaw, pivot, mane):
    """one of the Cerberus' three puppy heads, built in the +X frame (inside p.sides() for a side head): the part <name>
    on nod, a fat marble block with cheeks, a pale muzzle with a dark nose, floppy ears, a gold collar under it with
    one glowing gem on its front, and a mane of azure lightning spikes round the back (glow `mane`). Returns its sculpt"""
    h = sculpt(p, p.part(name, motion="nod", pivot=pivot), studs="ts")
    g = glow(p, name, mane)
    with p.at(c, (0, 0, yaw)):
        block(h, (0, 0, 0), half, "P", 0.24)
        h.box((0, -half[1] * 0.12, -0.34 * half[2]), (half[0] + p.pitch, half[1] * 0.7, half[2] * 0.48), "P", rnd=0.18, stud=True)
        h.box((0, -half[1] - 0.08, -0.17), (0.22, 0.12, 0.13), "muz", rnd=0.06)               # the muzzle
        h.box((0, -half[1] - 0.18, -0.08), (0.09, 0.04, 0.05), "nose", rnd=0.02)
        for sx in (1, -1):                                                                    # floppy ears
            h.box((sx * (half[0] + 0.06), 0.02, half[2] * 0.38), (0.09, 0.13, 0.22), "P", rnd=0.05, rot=(0, sx * -22, 0))
            h.paint(s_box((sx * (half[0] + 0.09), -0.06, half[2] * 0.3), (0.06, 0.07, 0.15), rot=(0, sx * -22, 0)), "inner")
        h.box((0, 0.06, -half[2] - 0.03), (half[0] * 0.86, half[1] * 0.78, 0.07), "gold", rnd=0.03)   # the gold collar
        g.box((0, -half[1] * 0.78 - 0.02, -half[2] - 0.03), (0.07, 0.05, 0.07), "A", rot=(0, 45, 0))  # its gem
        for ang in (-78, -46, -16, 16, 46, 78):                                               # the lightning mane
            d = np.array((math.sin(math.radians(ang)), 0.0, math.cos(math.radians(ang))))
            n_ = np.array((d[2], 0.0, -d[0]))
            b = np.array((0.0, half[1] * 0.5, 0.0)) + d * 0.3
            pts = [tuple(b), tuple(b + d * 0.2 + n_ * 0.07), tuple(b + d * 0.17 - n_ * 0.04), tuple(b + d * 0.4)]
            chain(g, pts, [0.08, 0.07, 0.06, 0.03], "A", flat=(1, 0.6, 1))
    return h


@species
def MarbleCerberus():
    """The Secret of Mount Olympus: a white marble puppy with three heads side by side, each on its own nod, each with a
    gold collar and one azure gem and a mane of glowing azure lightning; grey-blue veins in the marble, four sturdy legs
    and a tail shaped like a lightning bolt."""
    S_ = SPEC["MarbleCerberus"][4]
    p = chunk_pet("MarbleCerberus", grow=1.0, vein=(196, 206, 226), muz=(214, 216, 226), paw=(222, 218, 210),
                  gold=SPEC["MarbleCerberus"][5], nose=(70, 62, 84), inner=(236, 200, 204), mouth=(90, 70, 100),
                  tongue=(255, 130, 160))
    v = torso(p, (0, 0.28, 0.86), (0.64, 0.66, 0.46))
    for a, b in (((0.66, -0.2, 1.12), (0.66, 0.34, 0.66)), ((0.66, 0.4, 1.24), (0.66, 0.86, 0.9)),
                 ((-0.66, 0.0, 1.2), (-0.66, 0.6, 0.8)), ((0.2, 0.2, 1.34), (-0.3, 0.7, 1.34))):
        v.paint(s_cap(a, b, 0.035, 0.03), "vein")                                             # marble veins
    for s, L, y in legs(p, x=0.38, yf=-0.12, yh=0.66, top=0.54, r=0.21, foot="paw", foot_h=0.14):
        L.paint(s_cap((s * 0.56, y - 0.1, 0.36), (s * 0.56, y + 0.12, 0.16), 0.03, 0.03), "vein")
    for s in p.sides():
        v.cap((0.24, -0.12, 1.06), (0.7, -0.3, 1.22), 0.26, 0.22, "P")                       # side necks
    pup_head(p, "Head", (0, -0.62, 1.6), (0.42, 0.38, 0.38), 0, (0, -0.4, 1.3), S_)
    for s in p.sides():
        pup_head(p, side_name(s, "Head"), (0.95, -0.44, 1.48), (0.38, 0.35, 0.35), 12, (0.72, -0.26, 1.22), S_)
    for name, cx, z, w in (("Head", 0.0, 1.66, 0.42), ("HeadL", 0.95, 1.53, 0.38), ("HeadR", -0.95, 1.53, 0.38)):
        hs = sculpt(p, name)
        F = sculpt(p, p.face(name), ao=0.0, studs="")
        dx = 0.48 * w
        hs.stamp(EYE, cx - dx, z, {"w": "w"}, F, False)
        hs.stamp(EYE, cx + dx, z, {"w": "w"}, F, True)
        hs.stamp(["m..m..m", ".mm.mm."], cx, z - 0.4, pal={"m": "mouth"})
    sculpt(p, "HeadFace").box((0, -1.1, 1.24), (0.06, 0.03, 0.07), "tongue", rnd=0.02)        # the middle one's tongue
    t = sculpt(p, p.part("Tail", motion="wag", pivot=(0, 0.9, 1.12)))
    t.cap((0, 0.9, 1.1), (0, 1.06, 1.2), 0.11, 0.1, "P")
    chain(glow(p, "Tail", S_), [(0, 1.04, 1.18), (0, 1.3, 1.5), (0, 1.12, 1.56), (0, 1.36, 1.98)], [0.11, 0.1, 0.09, 0.03],
          "A", flat=(0.7, 1, 1))                                                              # the bolt-shaped tail
    return p
