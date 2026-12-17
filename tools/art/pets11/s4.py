"""Section 4, Starlight Orbit (Day 17 wave 1, fat and cute; see tools/art/chunk.py): RadarBat, CometTadpole,
PlanetOtter, VoyagerAlbatross. Space-probe hardware on soft animals: dishes, planets, solar panels; the glowing pieces
are cyan signal lights and a comet spark."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chunk import *          # noqa: F401,F403,E402
from winged import bat_wing, bird_leg, side_name          # noqa: E402
from round import glow, s_torus, turns          # noqa: E402

FOIL = ["hh...g..hh..",
        ".h..gg...h.g",
        "...g..hh..g.",
        "gg...h...g..",
        ".g..hh.gg..h",
        "...g...g..hh"]


def dish(v, c, rot, r, depth, pal, feed=None, glow_=None, gpal="A"):
    """a radar dish at c facing along its own +z after rot: a cone frustum r wide at the rim with a bowl cut into it,
    and a feed rod with a knob in the middle (feed = its palette key; glow_ = the sculpt that takes a glowing knob)"""
    with v.pet.at(c, rot):
        v.add(s_cyl((0, 0, 0), r * 0.36, depth, r2=r), pal)
        v.cut(s_cyl((0, 0, depth * 0.45), r * 0.2, depth * 0.8, r2=r * 0.84))
        if feed:
            v.cap((0, 0, -depth * 0.2), (0, 0, depth * 1.6), 0.04, 0.035, feed)
            (glow_ or v).ell((0, 0, depth * 1.75), 0.07, gpal if glow_ else feed)


# ------------------------------------------------------------------------------------------------ bat

@species
def RadarBat():
    """A lavender bat with two huge white radar-dish ears, short wings, a tiny antenna with a cyan light and a happy
    fanged smile."""
    A = SPEC["RadarBat"][5]
    p = chunk_pet("RadarBat", grow=1.0, D=(126, 106, 218), belly=(216, 208, 255), mem=(150, 128, 238), foot=(112, 92, 194),
                  nose=(96, 70, 150), steel=(150, 156, 190))
    v = torso(p, (0, 0.1, 0.8), (0.52, 0.48, 0.42), belly="belly", motion="hover")
    for s in p.sides():
        L = post_leg(p, s, "", 0.24, 0.08, 0.4, 0.13, "D", knee=False, toes=False)
        L.box((0.24, -0.02, 0.06), (0.15, 0.2, 0.06), "foot", rnd=0.03)
        for dx in (-0.06, 0.06):
            L.cut(s_box((0.24 + dx, -0.22, 0.05), (0.025, 0.06, 0.07)))
    h = head(p, (0, -0.16, 1.62), (0.6, 0.5, 0.46))
    face(p, 0.33, 1.66, EYE, blush="blush")
    h.box((0, -0.68, 1.54), (0.12, 0.05, 0.07), "nose", rnd=0.03)                             # pug nose
    h.stamp(["m........m", ".mmmmmmmm.", "..t....t.."], 0, 1.38, pal={"m": "mouth", "t": "tooth"})   # fanged smile
    G = glow(p, "Head", A)
    h.cap((0, -0.04, 2.02), (0, -0.02, 2.34), 0.04, 0.035, "steel")                          # tiny antenna
    G.ell((0, -0.02, 2.41), 0.08, "A")
    for s in p.sides():
        e = sculpt(p, p.part(side_name(s, "Ear"), parent="Head", motion="twitch", pivot=(0.4, -0.2, 2.0)))
        e.cap((0.36, -0.18, 1.98), (0.58, -0.3, 2.44), 0.08, 0.07, "S")                        # stalk
        dish(e, (0.64, -0.34, 2.56), (70, 0, 30), 0.5, 0.22, "S", feed="D")                      # the dish
    for s in p.sides():
        nm = side_name(s)
        w = sculpt(p, p.part(nm, motion="flap", pivot=(0.5, 0.12, 1.0)), studs="ts")
        bat_wing(p, w, (0.5, 1.0), (0.86, 1.36), [(1.3, 1.42), (1.42, 1.06), (1.14, 0.74)], (0.5, 0.74), 0.12,
                 [(9, "mem")], arm="P", bone="D", r=(0.11, 0.065))
    return p


# ------------------------------------------------------------------------------------------------ tadpole

@species
def CometTadpole():
    """An ice-blue tadpole that is nearly all round head: big eyes, a white chin and one wiggling tail with a pale fin
    that ends in a glowing yellow comet spark."""
    A = SPEC["CometTadpole"][5]
    p = chunk_pet("CometTadpole", grow=1.0, D=(92, 184, 240), fin=(206, 244, 255), spark=(255, 248, 196))
    v = sculpt(p, p.part("Body", motion="swim"), studs="ts")
    v.ell((0, 0, 0.8), (0.76, 0.72, 0.68), "P")                                                # the round head
    v.ell((0, -0.08, 0.58), (0.8, 0.6, 0.42), "P")                                            # fat cheeks
    v.paint(s_fn((-1, -1, 0), (1, 1, 0.56), lambda X, Y, Z: Z < 0.5), "S")                     # white chin and belly
    v.paint(s_ell((0, 0.2, 1.48), (0.5, 0.5, 0.14)), "D", only="P")                   # darker crown
    face(p, 0.36, 0.94, EYE, blush="blush", parent="Body")
    v.stamp(["m....m", ".mmmm."], 0, 0.66, pal={"m": "mouth"})
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.56, 0.86)))
    pts = [(0, 0.5, 0.86), (0, 0.92, 0.98), (0, 1.3, 0.86), (0, 1.62, 1.0)]
    rads = [0.24, 0.2, 0.15, 0.11]
    for i in range(3):                                                                        # the fin, then the tail in it
        t.cap(pts[i], pts[i + 1], rads[i] * 1.75, rads[i + 1] * 1.75, "fin", flat=(0.3, 1, 1))
    for i in range(3):
        t.cap(pts[i], pts[i + 1], rads[i], rads[i + 1], "P", flat=(0.6, 1, 1))
    t.paint(s_ell((0, 1.56, 0.98), 0.24), "spark", only="P")                                  # it heats toward the tip
    TG = p.glowp("Tail", A)                                                                   # the comet spark
    for ax in ("x", "y"):
        TG.prism(star_pts(5, 0.27, 0.13), 0.12, (0, 1.76, 1.0), pal="A", axis=ax)
    return p


# ------------------------------------------------------------------------------------------------ otter

@species
def PlanetOtter():
    """A steel-blue sea otter with a cream face and chest, drifting belly-up in zero gravity: hind paws up, a flat tail,
    and a small cyan ringed planet hugged on its tummy that turns slowly."""
    A = SPEC["PlanetOtter"][5]
    p = chunk_pet("PlanetOtter", grow=1.0, D=(44, 94, 140), nose=(40, 34, 48), gold=(255, 214, 120), pl2=(20, 160, 206),
                  pl3=(170, 246, 255), inner=(206, 160, 150))
    v = torso(p, (0, 0.12, 0.64), (0.62, 0.86, 0.4), motion="hover")                         # lying on its back
    v.paint(s_fn((-0.6, -0.7, 0.8), (0.6, 0.9, 1.2), lambda X, Y, Z: (Z > 0.82) & (np.abs(X) < 0.52)), "S", only="P")   # cream tummy on top
    for s in p.sides():                                                                       # hind paws up in the air
        v.box((0.34, 0.8, 1.02), (0.16, 0.13, 0.22), "D", rnd=0.06)
        for dx in (-0.06, 0.06):
            v.cut(s_box((0.34 + dx, 0.8, 1.26), (0.025, 0.2, 0.06)))
    t = sculpt(p, p.part("Tail", motion="wag", pivot=(0, 0.9, 0.62)))
    t.box((0, 1.24, 0.7), (0.22, 0.36, 0.09), "D", rnd=0.06, rot=(-14, 0, 0))                # flat rudder tail
    h = head(p, (0, -0.86, 1.04), (0.56, 0.44, 0.42), pivot=(0, -0.56, 0.82))
    h.paint(s_box((0, -1.3, 0.92), (0.44, 0.2, 0.28), rnd=0.08), "S", only="P")               # cream face
    face(p, 0.3, 1.12, EYE, blush="blush")
    muzzle(h, (0, -1.34, 0.9), (0.25, 0.1, 0.13), "S", nose="nose", nose_w=0.5)
    h.stamp(["d......d", "........", "d......d"], 0, 0.9, pal={"d": "D"})                     # whisker dots
    for s in p.sides():
        h.box((0.5, -0.76, 1.38), (0.11, 0.08, 0.1), "P", rnd=0.04)                          # small round ears
        h.paint(s_box((0.5, -0.84, 1.38), (0.05, 0.03, 0.05)), "inner")
        a = sculpt(p, p.part(side_name(s, "Arm"), motion="pound", pivot=(0.5, -0.3, 0.96)))
        a.cap((0.52, -0.3, 0.98), (0.34, 0.1, 1.2), 0.13, 0.1, "P")                            # arms round the planet
        a.ell((0.3, 0.14, 1.24), 0.11, "D")                                                   # paw on the planet
        a.paint(s_ell((0.44, -0.14, 1.08), (0.2, 0.2, 0.2)), "S", only="P")                  # cream armpit fur
    c = (0, 0.26, 1.4)
    r = sculpt(p, p.part("Ring", motion="spin", pivot=c))
    r.ell(c, 0.36, "A")                                                                        # the planet
    for z, w, pal in ((1.5, 0.035, "pl2"), (1.3, 0.03, "pl2"), (1.64, 0.03, "pl3")):         # its level bands
        r.paint(s_box((0, c[1], z), (0.5, 0.5, w)), pal)
    r.add(s_torus(c, 0.56, 0.07, 0.045), "gold")                                            # its ring
    RG = glow(p, "Ring", A)
    for k in range(4):
        ang = math.radians(45 + 90 * k)
        RG.box((0.56 * math.cos(ang), c[1] + 0.56 * math.sin(ang), c[2]), (0.06, 0.06, 0.06), "A", rot=(0, 0, 45))
    turns(p, "Ring")
    return p


# ------------------------------------------------------------------------------------------------ albatross

@species
def VoyagerAlbatross():
    """The Secret of Starlight Orbit: an albatross wrapped in gold foil like a space probe. White head and wing arms,
    very long straight solar-panel wings with glowing cells, a dish antenna for a crest, a golden record on its chest and
    a long sensor-boom tail."""
    A = SPEC["VoyagerAlbatross"][5]
    p = chunk_pet("VoyagerAlbatross", grow=1.0, G2=(214, 150, 40), G3=(255, 234, 150), panel=(34, 62, 150), frame=(200, 208, 226),
                  steel=(140, 150, 178), beak=(255, 210, 164), beak2=(226, 150, 110), foot=(236, 196, 206), disc=(176, 112, 44))
    v = torso(p, (0, 0.14, 0.94), (0.58, 0.66, 0.46), motion="hover")
    v.stamp_sides(FOIL, 0.14, 0.94, pal={"g": "G2", "h": "G3"})                               # crinkled foil
    v.stamp(FOIL, 0, 0.14, pal={"g": "G2", "h": "G3"}, side="top")
    v.cyl((0, -0.56, 0.9), 0.24, 0.06, "disc", rot=(90, 0, 0))                                # the golden record
    v.cyl((0, -0.6, 0.9), 0.08, 0.06, "G3", rot=(90, 0, 0))
    for s in p.sides():
        bird_leg(p, s, 0.28, 0.1, 0.52, 0.13, "foot", "foot")
    h = head(p, (0, -0.4, 1.78), (0.56, 0.48, 0.44), "S")
    face(p, 0.32, 1.82, EYE, blush="blush")
    h.box((0, -1.0, 1.66), (0.17, 0.18, 0.12), "beak", rnd=0.05)                              # hooked beak
    h.box((0, -1.2, 1.6), (0.12, 0.06, 0.12), "beak2", rnd=0.03)
    h.paint(s_box((0, -1.04, 1.62), (0.2, 0.2, 0.02)), "beak2", only="beak")
    HG = glow(p, "Head", A)
    h.cyl((0, -0.36, 2.3), 0.07, 0.2, "steel")                                                # the dish crest
    dish(h, (0, -0.4, 2.46), (25, 0, 0), 0.46, 0.18, "S", feed="G2", glow_=HG)
    for s in p.sides():
        nm = side_name(s)
        w = sculpt(p, p.part(nm, motion="flap", pivot=(0.56, 0.0, 1.32)), studs="ts")
        WG = glow(p, nm, A)
        w.cap((0.48, -0.06, 1.3), (2.5, -0.06, 1.42), 0.12, 0.09, "S")                         # the white wing arm
        with p.at((0, 0.3, 1.38), (15, 0, 0)):
            w.box((1.56, 0, 0), (0.92, 0.4, 0.06), "panel", rnd=0.02, stud=True)             # the solar panel
            for k in range(6):                                                                # silver frame lines
                w.paint(s_box((0.64 + 0.368 * k, 0, 0), (0.03, 0.5, 0.1)), "frame")
            w.paint(s_box((1.56, 0, 0), (1.0, 0.03, 0.1)), "frame")
            for k in range(5):                                                                # the glowing cells
                for y in (-0.2, 0.2):
                    WG.box((0.824 + 0.368 * k, y, 0.04), (0.1, 0.1, 0.03), "A")
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.74, 1.02)))
    t.box((0, 0.9, 1.0), (0.26, 0.2, 0.08), "S", rnd=0.04, taper=(0.7, 1))                    # short white tail
    t.cap((0, 0.8, 1.02), (0, 2.3, 1.18), 0.06, 0.055, "steel")                               # the sensor boom
    t.box((0, 2.34, 1.18), (0.1, 0.1, 0.1), "frame", rnd=0.02)
    glow(p, "Tail", A).ell((0, 2.48, 1.18), 0.07, "A")
    return p
