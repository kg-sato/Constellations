"""Section 16, First Light (Day 18 wave 3, fat and cute; see tools/art/chunk.py): DaybreakSunfish, EarthdiverBeaver,
LoomSpider, NectarHummingbird, DawnFalcon, StarhopKangaroo, SunbaskIguana, RadiantLlama, SunScarab
(docs/DAY17_SECTIONS_PETS_DESIGN.md 2.2 and 1.9). The top of the ladder: a white-gold dawn where the first star is lit;
the glowing pieces are its light: a rim of morning light, a seedling, gold thread, wings of light, a sun disc and the
newborn sun the scarab rolls. The rarity marks of the top rarities come from marks.py; the scuttlers move only their
front and hind leg pairs (their middle legs are sculpted on the Body, docs/DAY17_SECTIONS_PETS_DESIGN.md section 3)."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chunk import *          # noqa: F401,F403,E402
from petkit import star_pts          # noqa: E402
from walkers import legs, ear          # noqa: E402
from winged import side_name, plate, finger, polar, bird_leg, chain          # noqa: E402
from round import glow, turns, s_torus, s_slab          # noqa: E402
from marks import (halo, light_wings, orbit_star, star_rows, constellation, eternal_loop, space_window, planets,  # noqa: E402
                   supreme_regalia, rainbow_edges, RAINBOW6)

DAWN = (255, 236, 186)           # morning light: the sunfish's rim and rays
WEB = (255, 214, 110)            # the spider's gold thread
SLEEPY = ["#####",               # a half-closed eye: its top row is the lash line under a lid painted over it
          "#WW##",
          "####w",
          ".###."]


def s_coin(c, R, T, e):
    """a coin standing on its edge, its axis along x: radius R, half thickness T, the edge rounded with radius e"""
    def fn(X, Y, Z):
        r = np.sqrt((Y - c[1]) ** 2 + (Z - c[2]) ** 2)
        d = np.maximum(np.abs(X - c[0]) - (T - e), 0)
        return (np.abs(X - c[0]) <= T) & (r <= R - e + np.sqrt(np.maximum(e * e - d * d, 0)))
    return s_fn((c[0] - T, c[1] - R, c[2] - R), (c[0] + T, c[1] + R, c[2] + R), fn)


def arc_band(c, r0, r1, a0, a1, w):
    """a band in the y-z plane round c, between radii r0 and r1 and angles a0 to a1 (degrees: 0 = back, 90 = up,
    180 = front, -90 = down), |x - c.x| <= w"""
    def fn(X, Y, Z):
        r = np.sqrt((Y - c[1]) ** 2 + (Z - c[2]) ** 2)
        a = np.degrees(np.arctan2(Z - c[2], Y - c[1]))
        return (np.abs(X - c[0]) <= w) & (r >= r0) & (r <= r1) & (a >= a0) & (a <= a1)
    return s_fn((c[0] - w, c[1] - r1, c[2] - r1), (c[0] + w, c[1] + r1, c[2] + r1), fn)


def jointed_leg(v, hip, knee, foot, r0, r1, pal="S", band=None):
    """a thick jointed insect / spider leg: up and out from the hip to the knee, then down to the foot; band = a palette
    key for a ring round the knee and the foot"""
    v.cap(hip, knee, r0, r1, pal)
    v.cap(knee, foot, r1, 0.75 * r1, pal)
    if band:
        v.paint(s_ell(knee, 1.45 * r1), band, only=pal)
        v.paint(s_ell(foot, 1.5 * r1), band, only=pal)


def star(p, part, c, r, rgb, n="", both=True, depth=None):
    """a glowing five-point star on <part>Glow<n>: a plate facing the front, and a second one facing the side when both
    (as in s12)"""
    G = p.glowp(part, rgb, n)
    for ax in (("y", "x") if both else ("y",)):
        G.prism(star_pts(5, r, 0.46 * r), depth or 0.4 * r, c, pal="A", axis=ax)


def swept_wing(p, w, root, y, feathers, n=3, step=2):
    """winged.feather_wing with a stronger sweep: fat feathers fanned out from root (x, z), each one cube behind the
    one over it, the plates set back `step` cubes at every stud outwards. feathers = [(angle over the horizon, length,
    radius, bands)], top one first; bands = [(part of the length, palette key)], longest first"""
    for i, (ang, L, r, bands) in reversed(list(enumerate(feathers))):
        for k, pal in bands:
            w.add(plate(p, finger(root, polar(root, ang, L * k - r), r), y + i * p.pitch, n, step), pal, stud=True)


# ------------------------------------------------------------------------------------------------ Legendary

@species
def DaybreakSunfish():
    """A silver-blue ocean sunfish round as a coin: a fat disc standing on edge with a sleepy face on its front edge
    (heavy lids, a slow smile), a white belly, small side fins, and at the back one tall fin up and one down over a
    scalloped rudder (the Tail, which sculls), all with periwinkle tips. Its Legendary theme part: a rim of morning
    light along the top and bottom of the disc with short rays, as if the sun were coming up behind it."""
    p = chunk_pet("DaybreakSunfish", grow=1.0, P2=(156, 184, 230), lid=(166, 192, 236), fin=(172, 198, 244),
                  mouth=(70, 84, 140), blush=(255, 170, 200))
    q = p.pitch
    O, R, T = (0, 0.04, 1.64), 0.98, 0.56
    v = sculpt(p, p.part("Body", motion="swim"), studs="ts")
    v.add(s_coin(O, R, T, 0.3), "P", stud=True)
    v.paint(s_fn((-1, -1.2, 0), (1, 1.2, O[2] - 0.4), lambda X, Y, Z: Z < O[2] - 0.42), "S")          # white belly
    v.paint(s_fn((-1, -1.2, O[2] + 0.5), (1, 1.2, 3), lambda X, Y, Z: Z > O[2] + 0.56), "P2")        # darker back
    ze = O[2] + 0.14
    for x in (-0.26, 0.26):
        v.stamp(["LLLLL", "LLLLL"], x, ze + 3 * q, pal={"L": "lid"})                                    # heavy lids
    face(p, 0.26, ze, SLEEPY, blush="blush", parent="Body")
    v.stamp(["m......m", ".mmmmmm."], 0, ze - 0.3, pal={"m": "mouth"})                                   # a slow smile
    for s in p.sides():
        nm = side_name(s, "Fin")
        f = sculpt(p, p.part(nm, motion="flap", pivot=(0.5, -0.32, O[2] - 0.14)))
        f.cap((0.44, -0.32, O[2] - 0.14), (0.8, -0.04, O[2] - 0.3), 0.15, 0.11, "fin", flat=(1, 1, 0.5))
        f.paint(s_ell((0.8, -0.04, O[2] - 0.3), 0.17), "A", only="fin")
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.42, O[2])), studs="ts")
    up = [(0.1, 0.78), (0.6, 0.6), (0.98, 1.32), (0.84, 1.56), (0.58, 1.5)]                           # (y, z over O)
    for sz in (1, -1):                                                                                 # fin up, fin down
        fin = s_slab([(y, O[2] + sz * z) for y, z in up], 0, 0.11)
        t.add(fin, "fin", stud=True)
        t.paint(s_all(fin, s_fn((-1, 0, -1), (1, 2, 4), lambda X, Y, Z, sz=sz: sz * (Z - O[2]) > 1.22)), "A")
    for a in (-34, -11, 11, 34):                                                                       # the rudder
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        t.ell((0, O[1] + (R - 0.02) * ca, O[2] + (R - 0.02) * sa), (0.17, 0.17, 0.15), "fin")
        t.paint(s_ell((0, O[1] + (R + 0.12) * ca, O[2] + (R + 0.12) * sa), 0.1), "A", only="fin")
    G = glow(p, "Body", DAWN)                                     # the rim of morning light, clear of the fins' roots
    for a0, a1 in ((84, 140), (-140, -84)):
        G.add(arc_band(O, R - 0.06, R + 0.06, a0, a1, 0.22), "A")
    for a in (96, 117, 137, -96, -117, -137):
        d = (math.cos(math.radians(a)), math.sin(math.radians(a)))
        G.cap((0, O[1] + R * d[0], O[2] + R * d[1]), (0, O[1] + (R + 0.27) * d[0], O[2] + (R + 0.27) * d[1]), 0.1, 0.03,
              "A", flat=(0.6, 1, 1))
    return p


# ------------------------------------------------------------------------------------------------ Mythic

@species
def EarthdiverBeaver():
    """The earth-diver of the creation stories: a fat brown beaver with a cream belly and muzzle, two big front teeth,
    small round ears, dark webbed feet, a crown of green sprouts on a twig circlet (the Mythic crown) and its flat
    paddle tail, scaled in a dark criss-cross, carrying a clump of the first earth with a glowing seedling in it."""
    A = SPEC["EarthdiverBeaver"][5]
    p = chunk_pet("EarthdiverBeaver", grow=1.0, D=(112, 72, 48), M=(238, 200, 156), nose=(60, 38, 34),
                  tooth=(255, 250, 236), tail=(96, 78, 74), tail2=(70, 56, 54), soil=(112, 76, 50),
                  twig=(130, 88, 52), leaf=(104, 200, 84), inner=(230, 164, 134), mouth=(90, 50, 40))
    torso(p, (0, 0.18, 0.86), (0.6, 0.64, 0.48), belly="S", rnd=0.32, fat=1)
    legs(p, x=0.36, yf=-0.22, yh=0.56, top=0.5, r=0.19, foot="D", foot_h=0.12, knee=False)
    h = head(p, (0, -0.66, 1.48), (0.54, 0.44, 0.44), rnd=0.28, cheeks=2, pivot=(0, -0.4, 1.22))
    face(p, 0.3, 1.64, EYE, blush="blush")
    muzzle(h, (0, -1.12, 1.32), (0.3, 0.12, 0.16), "M", nose="nose", nose_w=0.42, mouth=False)
    F = sculpt(p, p.face("Head"))
    for x in (-0.08, 0.08):
        F.box((x, -1.2, 1.06), (0.05, 0.05, 0.11), "tooth", rnd=0.02)                         # two big front teeth
    for s in p.sides():
        e = sculpt(p, p.part(side_name(s, "Ear"), parent="Head", motion="twitch", pivot=(0.46, -0.5, 1.84)))
        e.ell((0.48, -0.5, 1.92), (0.13, 0.09, 0.12), "P")
        e.paint(s_ell((0.48, -0.6, 1.91), (0.08, 0.05, 0.07)), "inner")
    c0, rc = (0, -0.66, 1.95), 0.3
    h.add(s_torus(c0, rc, 0.06, 0.05), "twig")                                                  # the twig circlet
    for k in range(5):                                                                          # five sprouts on it
        a = math.radians(90 + 72 * k)
        b = (rc * math.cos(a), c0[1] - rc * math.sin(a), 1.98)
        tp = (b[0], b[1], 2.16)
        h.cap(b, tp, 0.045, 0.035, "leaf")
        tx, ty = -math.sin(a), -math.cos(a)
        for sg in (1, -1):
            h.cap(tp, (tp[0] + sg * 0.15 * tx, tp[1] + sg * 0.15 * ty, tp[2] + 0.07), 0.065, 0.035, "leaf")
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.78, 0.58)), studs="ts")
    t.cap((0, 0.7, 0.62), (0, 1.0, 0.56), 0.24, 0.18, "P")                                     # its furred root
    with p.at((0, 0.94, 0.54), (10, 0, 0)):                                                     # the paddle, tilted up
        paddle = s_cyl((0, 0.48, 0), (0.4, 0.5), 0.18)
        t.add(paddle, "tail", stud=True)
        t.paint(s_all(paddle, s_fn((-1, -0.1, -1), (1, 1.1, 1), lambda X, Y, Z: (np.abs(((X + Y) / 0.16) % 1 - 0.5) < 0.18)
                                   | (np.abs(((X - Y) / 0.16) % 1 - 0.5) < 0.18))), "tail2")
        for c, r in (((0, 0.56, 0.16), (0.26, 0.24, 0.14)), ((0.14, 0.4, 0.13), (0.14, 0.13, 0.09)),
                     ((-0.13, 0.7, 0.12), (0.13, 0.12, 0.09))):
            t.ell(c, r, "soil")                                                                 # the clump of earth
    TG = glow(p, "Tail", A)                                                                     # its glowing seedling
    TG.cap((0, 1.44, 0.86), (0, 1.42, 1.24), 0.05, 0.04, "A")
    for sx in (1, -1):
        TG.cap((0, 1.42, 1.2), (sx * 0.2, 1.42, 1.32), 0.085, 0.035, "A", flat=(1, 0.5, 1))
    TG.ell((0, 1.42, 1.28), 0.06, "A")
    return p


# ------------------------------------------------------------------------------------------------ Sacred

@species
def LoomSpider():
    """A round dark-indigo spider weaving: a big striped abdomen, violet bands on its eight thick legs, big cute eyes
    (and two small ones over them) on a lighter mask, and the two front legs raised to hold the web it is weaving, a
    round web of glowing gold thread in front of it. The middle legs are sculpted on the Body; a thin gold halo floats
    over its head (the Sacred mark)."""
    p = chunk_pet("LoomSpider", grow=1.0, mask=(92, 80, 182), eye=(10, 8, 24), mouth=(20, 14, 44), blush=(200, 120, 230))
    v = sculpt(p, p.part("Body", motion="breathe"), studs="ts")
    v.box((0, -0.12, 0.84), (0.42, 0.36, 0.32), "P", rnd=0.2, stud=True)                       # the thorax
    v.box((0, 0.62, 1.14), (0.64, 0.64, 0.58), "P", rnd=0.42, stud=True)                       # the round abdomen
    for y in (0.36, 0.64, 0.92):
        v.paint(s_box((0, y, 1.14), (1, 0.065, 1)), "S", only="P")                             # violet bands
    hips = [(0.4, -0.34, 0.82), (0.4, -0.18, 0.82), (0.4, 0.0, 0.82), (0.38, 0.18, 0.84)]
    knees = [(0.76, -0.66, 1.04), (0.88, -0.4, 1.1), (0.92, 0.04, 1.1), (0.86, 0.46, 1.08)]
    feet = [(0.44, -1.2, 0.5), (1.06, -0.66, 0.06), (1.14, 0.08, 0.06), (1.02, 0.78, 0.06)]
    for s in p.sides():
        for k in range(4):
            if k in (0, 3):                                                                    # front and hind pairs move
                u = p.part("Leg" + ("F" if k == 0 else "H") + ("L" if s > 0 else "R"), parent="Body", motion="leg",
                           pivot=hips[k])
                u.ball = 0.01
                jointed_leg(sculpt(p, u), hips[k], knees[k], feet[k], 0.1, 0.09, "P", "S")
            else:
                jointed_leg(v, hips[k], knees[k], feet[k], 0.1, 0.09, "P", "S")
    h = head(p, (0, -0.74, 1.16), (0.46, 0.32, 0.38), rnd=0.24, cheeks=1, pivot=(0, -0.5, 0.96))
    h.paint(s_box((0, -1.06, 1.2), (0.4, 0.08, 0.22), rnd=0.06), "mask")
    face(p, 0.22, 1.18, EYE)
    face_on(p, "Head", ["###", "#W#", "###"], 0.1, 1.44, same=True)                             # two small eyes
    h.stamp(["m..m", ".mm."], 0, 0.95, pal={"m": "mouth"})
    W = glow(p, "Body", WEB)                                                                   # the web of gold thread
    Wc, Rw = (0, -1.22, 0.48), 0.42
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        W.cap(Wc, (Rw * math.cos(a), Wc[1], Wc[2] + Rw * math.sin(a)), 0.04, 0.04, "A")
    for rr in (0.21, Rw):
        for k in range(8):
            a0, a1 = math.radians(22.5 + 45 * k), math.radians(67.5 + 45 * k)
            W.cap((rr * math.cos(a0), Wc[1], Wc[2] + rr * math.sin(a0)), (rr * math.cos(a1), Wc[1], Wc[2] + rr * math.sin(a1)),
                  0.035, 0.035, "A")
    halo(p, (0, -0.74, 1.84), r=0.32)
    return p


# ------------------------------------------------------------------------------------------------ Divine

@species
def NectarHummingbird():
    """A fat emerald hummingbird hovering upright: a white front and belly, a violet throat, a long needle beak, a
    small forked tail with white tips, tiny feet tucked under it, and (the Divine mark) blurred wings of light fanned
    wide over its back with a thin gold halo over its head."""
    LIGHT = (214, 255, 242)
    p = chunk_pet("NectarHummingbird", grow=1.0, P2=(14, 146, 108), A2=(230, 160, 255), beak=(44, 40, 56),
                  feet=(70, 60, 74))
    v = sculpt(p, p.part("Body", motion="hover"), studs="ts")
    v.box((0, 0.16, 1.04), (0.48, 0.5, 0.46), "P", rnd=0.3, stud=True, rot=(-16, 0, 0))       # leaning back a little
    v.box((0, 0.1, 0.92), (0.52, 0.4, 0.3), "P", rnd=0.26, stud=True, rot=(-16, 0, 0))        # its fat belly
    v.paint(s_fn((-1, -1, 0), (1, 1, 1.6), lambda X, Y, Z: Y < 0.04 - 0.5 * (Z - 1.0)), "S")   # white front
    v.paint(s_box((0, -0.4, 1.36), (0.44, 0.16, 0.1)), "A", only="S")                          # violet throat, low
    for s in p.sides():
        v.box((0.14, -0.06, 0.56), (0.06, 0.09, 0.05), "feet", rnd=0.02)                       # tiny tucked feet
    h = head(p, (0, -0.22, 1.86), (0.48, 0.42, 0.4), rnd=0.28, cheeks=1)
    h.paint(s_box((0, -0.64, 1.56), (0.56, 0.14, 0.12)), "A")                                  # the violet throat
    h.paint(s_box((0, -0.66, 1.62), (0.3, 0.06, 0.03)), "A2", only="A")                        # its glitter
    face(p, 0.26, 1.92, EYE, blush="blush")
    h.cap((0, -0.6, 1.8), (0, -1.48, 1.76), 0.065, 0.03, "beak")                               # the needle beak
    t = sculpt(p, p.part("Tail", motion="fan", pivot=(0, 0.5, 0.7)), studs="ts")
    for x, ln in ((-0.2, 1.0), (0.0, 0.8), (0.2, 1.0)):                                        # forked: outer ones long
        e = (x, 0.92, 0.7 - 0.55 * ln)
        t.cap((x * 0.4, 0.5, 0.7), e, 0.12, 0.09, "P2", flat=(1, 0.5, 1))
        t.paint(s_ell(e, 0.11), "S", only="P2")
    light_wings(p, (0.36, 0.24, 1.46), [((1.16, 0.56, 2.5), 0.17), ((1.4, 0.62, 2.08), 0.16), ((1.36, 0.66, 1.66), 0.14),
                                        ((1.08, 0.62, 1.3), 0.12)], LIGHT, spar="P2", r0=0.11, flat=(1.0, 0.42, 1.0))
    halo(p, (0, -0.22, 2.56), r=0.32)
    return p


# ------------------------------------------------------------------------------------------------ Celestial

@species
def DawnFalcon():
    """A fat dawn falcon in flight: coral back and wings, a white breast with small coral bars, a white face with dark
    stripes under its eyes, a hooked grey beak with a yellow cere, white feathered legs on yellow feet, long pointed
    wings raised and swept back with a constellation joined by lines along each, a barred tail, a gold sun disc on its
    head (the sun of the falcon gods) and one star orbiting the disc (the Celestial mark)."""
    STAR, SUN = (255, 244, 200), SPEC["DawnFalcon"][5]
    p = chunk_pet("DawnFalcon", grow=1.0, P2=(224, 110, 82), stripe=(70, 48, 62), beak=(86, 90, 116), cere=(255, 214, 90),
                  leg=(255, 206, 84), talon=(44, 36, 48), gold=(255, 190, 64), bar=(240, 136, 104))
    q = p.pitch
    v = torso(p, (0, 0.12, 0.98), (0.56, 0.54, 0.46), belly="S", motion="hover")
    v.stamp(["b..b..b..b", "..........", ".b..b..b..", "..........", "b..b..b..b"], 0, 0.84, pal={"b": "bar"})
    for s in p.sides():
        bird_leg(p, s, 0.27, 0.04, 0.56, 0.16, "S", "leg", "talon")
    h = head(p, (0, -0.2, 1.82), (0.54, 0.48, 0.44), rnd=0.26, cheeks=1)
    h.paint(s_box((0, -0.62, 1.58), (0.66, 0.2, 0.24), rnd=0.06), "S", only="P")                # white cheeks, throat
    face(p, 0.3, 1.9, EYE_BOX)
    for x in (-0.3, 0.3):
        h.stamp(["sss"] * 5, x, 1.6, pal={"s": "stripe"})                                       # the dark eye stripes
    h.box((0, -0.78, 1.72), (0.16, 0.14, 0.12), "beak", rnd=0.05)
    h.box((0, -0.92, 1.6), (0.09, 0.07, 0.13), "beak", rnd=0.03)                                # the hooked tip
    h.paint(s_box((0, -0.74, 1.84), (0.2, 0.1, 0.04)), "cere", only="beak")
    D = (0, -0.22, 2.56)                                                                        # the sun disc
    h.box((0, D[1], 2.28), (0.1, 0.06, 0.06), "gold")
    h.cyl(D, 0.33, 0.14, "gold", rot=(90, 0, 0))
    glow(p, "Head", SUN).cyl(D, 0.23, 0.18, "A", rot=(90, 0, 0))
    root = (0.5, 1.3)
    for s in p.sides():
        nm = side_name(s)
        w = sculpt(p, p.part(nm, motion="flap", pivot=(0.5, 0.24, 1.3)), studs="ts")
        swept_wing(p, w, root, 0.24, [(a, L, 0.16, [(1.0, "P2"), (0.78, "P")]) for a, L in (
            (54, 1.36), (43, 1.6), (32, 1.7), (21, 1.46), (10, 1.1))])
        w.add(plate(p, finger(root, polar(root, 36, 0.74), 0.28, 0.22), 0.24 - q, 8, 2), "P", stud=True)   # shoulder
        rows = star_rows([(0, 12), (6, 6), (12, 6), (18, 0)], big=(2,))
        w.stamp(rows, s * 1.25, 1.94, {"G": "A"}, glow(p, nm, STAR), mirror=s < 0, side="front", grow=1.0)
    t = sculpt(p, p.part("Tail", motion="fan", pivot=(0, 0.62, 0.84)), studs="ts")
    for a in (-14, 14, 0):                                                                      # the barred tail
        with p.at((0, 0.58, 0.84), (-24, 0, a)):
            t.box((0, 0.36, 0), (0.13, 0.4, 0.07), "P", rnd=0.04)
            for yb in (0.24, 0.48):
                t.paint(s_box((0, yb, 0), (0.2, 0.04, 0.1)), "P2")
            t.paint(s_box((0, 0.72, 0), (0.2, 0.06, 0.1)), "S")
    orbit_star(p, D, 0.62, STAR, r=0.18, parent="Head")
    return p


# ------------------------------------------------------------------------------------------------ Eternal

@species
def StarhopKangaroo():
    """A fat mint kangaroo sitting up on its big hind feet: a cream belly and pouch with a joey looking out of it and
    holding a little star, tall ears and a thick tail with gold tips, short arms held in front and star dots on its
    flanks. The tail rests on the ground and its tip curls up; a ring of light loops round the tip and turns without
    end (the Eternal mark, on the Tail so it follows the tail's swish)."""
    A = SPEC["StarhopKangaroo"][5]
    STAR = (255, 236, 150)
    p = chunk_pet("StarhopKangaroo", grow=1.0, P2=(118, 206, 190), inner=(255, 186, 200), rim=(214, 194, 160),
                  foot=(126, 212, 196), mouth=(60, 96, 88))
    q = p.pitch
    v = torso(p, (0, 0.12, 0.92), (0.5, 0.46, 0.54), belly="S", rnd=0.3, fat=1)
    v.box((0, -0.36, 0.72), (0.34, 0.14, 0.24), "S", rnd=0.1)                                 # the pouch
    v.paint(s_box((0, -0.5, 0.95), (0.36, 0.08, 0.03)), "rim", only="S")                       # its rim
    v.box((0, -0.46, 1.06), (0.16, 0.13, 0.13), "P", rnd=0.06)                                 # the joey looking out
    for x in (-0.1, 0.1):
        v.box((x, -0.42, 1.24), (0.04, 0.03, 0.07), "P", rnd=0.01)                             # its ears
    v.box((0, -0.6, 1.01), (0.07, 0.03, 0.04), "S", rnd=0.01)                                  # its muzzle
    v.box((0.1, -0.6, 0.95), (0.04, 0.04, 0.03), "P", rnd=0.01)                                # its paw
    face_on(p, "Body", ["#W", "##"], 0.075, 1.1, same=True)
    star(p, "Body", (0.15, -0.63, 0.98), 0.09, STAR)                                           # the joey's star
    constellation(v, glow(p, "Body", STAR, "Dots"), [(0, 0), (6, 4), (12, 0), (5, 9)], 0.12, 1.16, side="sides",
                  lines=[])
    h = head(p, (0, -0.1, 1.8), (0.42, 0.38, 0.34), rnd=0.26, cheeks=1, pivot=(0, -0.02, 1.5))
    muzzle(h, (0, -0.52, 1.7), (0.24, 0.1, 0.14), "S", nose="nose")
    face(p, 0.24, 1.88, EYE, blush="blush")
    for s in p.sides():
        e = sculpt(p, p.part(side_name(s, "Ear"), parent="Head", motion="twitch", pivot=(0.2, -0.02, 2.08)))
        e.cap((0.2, -0.02, 2.06), (0.3, 0.06, 2.6), 0.11, 0.08, "P", flat=(1, 0.55, 1))
        e.paint(s_cap((0.2, -0.1, 2.12), (0.29, -0.04, 2.46), 0.06, 0.045), "inner", only="P")
        e.paint(s_ell((0.3, 0.06, 2.58), 0.13), "A", only="P")                                 # gold ear tips
        a = sculpt(p, p.part(side_name(s, "Arm"), motion="wave", pivot=(0.36, -0.22, 1.3)))
        a.cap((0.36, -0.22, 1.3), (0.31, -0.5, 1.14), 0.11, 0.09, "P")
        a.ell((0.31, -0.54, 1.12), (0.09, 0.08, 0.08), "P2")
        u = p.part(side_name(s, "Leg"), parent="Body", motion="leg", pivot=(0.36, 0.2, 0.6))
        u.ball = 0.01
        g = sculpt(p, u, studs="ts")
        g.ell((0.38, 0.2, 0.56), (0.2, 0.34, 0.32), "P", stud=True)                            # the big thigh
        g.cap((0.38, 0.3, 0.32), (0.36, 0.26, 0.12), 0.12, 0.1, "P")                           # the heel
        g.box((0.36, -0.06, 0.08), (0.14, 0.42, 0.08), "foot", rnd=0.04)                       # the long hind foot
        for dx in (-0.05, 0.05):
            g.cut(s_box((0.36 + dx, -0.5, 0.05), (0.5 * q, 1.2 * q, 0.03)))
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.5, 0.6)), studs="ts")
    chain(t, [(0, 0.46, 0.66), (0, 0.9, 0.3), (0, 1.3, 0.16), (0, 1.58, 0.22), (0, 1.7, 0.5), (0, 1.66, 0.84)],
          [0.24, 0.2, 0.16, 0.13, 0.11, 0.1], "P")
    t.paint(s_ell((0, 1.66, 0.84), 0.16), "A", only="P")                                       # its gold tip
    eternal_loop(p, (0, 1.68, 0.62), 0.34, A, kind="light", parent="Tail")
    return p


# ------------------------------------------------------------------------------------------------ Cosmic

@species
def SunbaskIguana():
    """A fat lime iguana basking: a pale belly, dark bands on its tail, a crest of orange spines on its head, back and
    tail, and a throat flap that is a little sun: an orange disc with a glowing heart and short rays. A patch of its
    back between the spines is a window to a starry sky framed in light, and two small planets circle over its back
    (the Cosmic mark)."""
    A = SPEC["SunbaskIguana"][5]
    p = chunk_pet("SunbaskIguana", grow=1.0, P2=(118, 196, 60), B=(226, 255, 170), D=(110, 180, 60),
                  sun=(255, 150, 40), mouth=(60, 90, 40), nose=(70, 110, 40))
    q = p.pitch
    v = torso(p, (0, 0.24, 0.64), (0.5, 0.66, 0.38), rnd=0.3, fat=1)
    v.paint(s_fn((-1, -1, 0), (1, 1.5, 0.4), lambda X, Y, Z: Z < 0.4), "B")                   # the pale belly
    legs(p, x=0.42, yf=-0.16, yh=0.62, top=0.42, r=0.16, foot="D", knee=False)
    h = head(p, (0, -0.72, 0.86), (0.4, 0.36, 0.3), rnd=0.2, cheeks=1, pivot=(0, -0.5, 0.66))
    face(p, 0.21, 0.96, EYE_BOX, blush="blush")
    h.stamp(["m.........m", ".mmmmmmmmm."], 0, 0.66, pal={"m": "mouth"})
    h.stamp(["n....n"], 0, 1.1, pal={"n": "nose"})

    def top(y, c=0.24, l=0.66, zt=1.02, r=0.3):                   # the height of the back's top at y
        d = max(abs(y - c) - (l - r), 0)
        return zt - (r - math.sqrt(max(r * r - d * d, 0)))
    for y in (-0.92, -0.76, -0.6):                                                             # spines on the head
        h.box((0, y, 1.2), (0.035, 0.06, 0.1), "S", taper=(0.3, 0.4))
    for y, hh in ((-0.36, 0.12), (-0.22, 0.13), (0.8, 0.1)):                                 # and on the back
        v.box((0, y, top(y) + hh * 0.5), (0.04, 0.07, hh), "S", taper=(0.25, 0.4))
    space_window(p, v, s_ell((0, 0.3, 1.02), (0.38, 0.42, 0.14)), only="P", side="top", rim=A, cell=4)
    dc = (0, -0.84, 0.4)                                                                       # the throat flap: a sun
    h.cyl(dc, 0.2, 0.12, "sun", rot=(0, 90, 0))
    G = glow(p, "Head", A)
    G.cyl(dc, 0.12, 0.16, "A", rot=(0, 90, 0))
    for a in (200, 235, 270, 305, 340):
        d = (math.cos(math.radians(a)), math.sin(math.radians(a)))
        G.cap((0, dc[1] + 0.18 * d[0], dc[2] + 0.18 * d[1]), (0, dc[1] + 0.3 * d[0], dc[2] + 0.3 * d[1]), 0.05, 0.02, "A",
              flat=(0.6, 1, 1))
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.8, 0.6)), studs="ts")
    chain(t, [(0, 0.78, 0.62), (0, 1.16, 0.44), (0, 1.5, 0.26), (0, 1.8, 0.14)], [0.24, 0.18, 0.12, 0.07], "P")
    for y in (1.0, 1.3, 1.58):
        t.paint(s_box((0, y, 0.4), (0.4, 0.05, 0.4)), "P2", only="P")                         # dark bands
    for y, z, hh in ((0.98, 0.77, 0.09), (1.22, 0.6, 0.07), (1.46, 0.43, 0.05)):
        t.box((0, y, z), (0.035, 0.05, hh), "S", taper=(0.3, 0.4))
    planets(p, (0, 0.3, 1.6), 0.55, [((255, 150, 60), (255, 246, 190)), ((120, 180, 255), None)], r=(0.2, 0.15))
    return p


# ------------------------------------------------------------------------------------------------ Supreme

@species
def RadiantLlama():
    """A pearl-white llama in a cloud of wool: a fluffy body and a long thick neck, a cream muzzle, tall ears with
    rainbow tassels, a pink collar with a gold bell, gold hooves and a pompom tail. A gold crown and two halos float
    over its head and thin rainbow lines run along its edges (the Supreme mark): the rims of its ears, a hoop over its
    back and a line round its fleece."""
    q = 0.055
    tass = {"t%d" % (k + 1): c for k, c in enumerate(RAINBOW6)}
    p = chunk_pet("RadiantLlama", grow=1.0, M=(246, 236, 222), nose=(150, 116, 128), inner=(255, 184, 214),
                  mouth=(150, 116, 128), slit=(150, 100, 30), **tass)
    v = torso(p, (0, 0.3, 1.06), (0.5, 0.64, 0.38), rnd=0.34, fat=1)
    for x, y, z, r in ((0, 0.0, 1.42, 0.26), (0, 0.4, 1.46, 0.28), (0, 0.8, 1.36, 0.24), (0.36, 0.02, 1.2, 0.24),
                       (0.38, 0.42, 1.24, 0.26), (0.36, 0.8, 1.16, 0.22), (0.4, 0.2, 0.86, 0.22), (0.4, 0.6, 0.86, 0.22)):
        for sx in ((1, -1) if x else (1,)):
            v.ell((sx * x, y, z), r, "P", stud=True)                                          # the cloud of wool
    legs(p, x=0.3, yf=-0.1, yh=0.7, top=0.74, r=0.14, foot="S", foot_h=0.12)
    H = p.part("Head", motion="nod", pivot=(0, -0.3, 1.3))
    h = sculpt(p, H, studs="ts")
    h.cap((0, -0.28, 1.3), (0, -0.52, 2.06), 0.28, 0.24, "P")                                  # the long thick neck
    block(h, (0, -0.58, 2.22), (0.36, 0.34, 0.3), "P", 0.2)
    h.box((0, -0.96, 2.04), (0.22, 0.12, 0.12), "M", rnd=0.07)                                 # the muzzle
    h.stamp(["n...n"], 0, 2.12, pal={"n": "nose"})
    h.stamp(["m.m", ".m."], 0, 1.99, pal={"m": "mouth"})
    face(p, 0.19, 2.33, EYE, blush="blush")
    h.paint(s_box((0, -0.42, 1.66), (0.4, 0.4, 0.035), rot=(17.5, 0, 0)), "A", only="P")      # the pink collar
    h.ell((0, -0.73, 1.55), (0.1, 0.1, 0.11), "S")                                             # the gold bell
    h.cyl((0, -0.73, 1.46), 0.11, 0.05, "S")
    h.paint(s_box((0, -0.84, 1.47), (0.03, 0.03, 0.04)), "slit", only="S")
    for s in p.sides():
        e = ear(p, s, (0.4, -0.5, 2.62), (0.07, 0.05, 0.18), "P", inner="inner", tilt=14, taper=0.45, motion="twitch")
        for k in range(6):                                                                     # the rainbow tassel
            e.cap((0.49, -0.5, 2.44 - 0.06 * k), (0.49, -0.5, 2.39 - 0.06 * k), 0.055, 0.055, "t%d" % (k + 1))
        rainbow_edges(p, e, only="P")
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.92, 1.24)))
    t.ell((0, 1.02, 1.2), (0.14, 0.12, 0.16), "P")
    rainbow_edges(p, v, s_box((0, 0.36, 1.0), (2, 0.03, 2)), edges=False)                     # a hoop over the back
    rainbow_edges(p, v, s_box((0, 0.3, 0.86), (2, 2, 0.03)), edges=False)                     # a line round the fleece
    supreme_regalia(p, (0, -0.58, 2.52 + q), r=0.26)
    return p


# ------------------------------------------------------------------------------------------------ Secret

@species
def SunScarab():
    """The Secret of First Light: a gold scarab rolling the first sun. A fat beetle with domed gold wing cases, a
    shining shield, a small head with a toothed rim (like rays), big eyes and clubbed antennae, and dark legs (the
    front and hind pairs move, the middle pair is sculpted on the Body). With its front legs it pushes a newborn sun
    twice its own height, a little to its right so its face shows: the part Core, a glowing ball with rays on its upper
    half that turns all the time (motion spin)."""
    SUN = (255, 238, 160)
    p = chunk_pet("SunScarab", grow=1.0, P2=(214, 148, 26), P3=(255, 230, 140), sun=(255, 172, 52), eye=(20, 14, 34),
                  mouth=(110, 60, 20), blush=(255, 150, 110))
    v = sculpt(p, p.part("Body", motion="breathe"), studs="ts")
    v.box((0, 0.6, 0.64), (0.54, 0.56, 0.38), "P", rnd=0.32, stud=True)                       # the domed wing cases
    v.paint(s_box((0, 0.62, 1.04), (0.035, 0.6, 0.2)), "P2")                                   # their seam
    v.paint(s_fn((-1, 0, -1), (1, 1.3, 0.4), lambda X, Y, Z: Z < 0.36), "P2", only="P")
    v.box((0, -0.04, 0.6), (0.46, 0.24, 0.3), "P", rnd=0.2, stud=True)                        # the shield
    v.paint(s_box((0, -0.04, 0.9), (0.36, 0.16, 0.03)), "P3", only="P")
    v.box((0, 0.3, 0.3), (0.38, 0.5, 0.12), "S", rnd=0.08)                                     # dark underside
    h = head(p, (0, -0.48, 0.54), (0.38, 0.22, 0.26), rnd=0.16, cheeks=0, pivot=(0, -0.26, 0.5))
    face(p, 0.18, 0.58, EYE, blush="blush")
    h.stamp(["m..m", ".mm."], 0, 0.37, pal={"m": "mouth"})
    for x in (-0.24, -0.08, 0.08, 0.24):                                                       # the toothed rim
        h.cap((x, -0.62, 0.76), (1.15 * x, -0.66, 0.92), 0.05, 0.03, "P2")
    for s in p.sides():
        e = sculpt(p, p.part(side_name(s, "Ear"), parent="Head", motion="twitch", pivot=(0.26, -0.6, 0.74)))
        e.cap((0.26, -0.6, 0.74), (0.4, -0.5, 1.0), 0.035, 0.03, "S")
        e.ell((0.44, -0.46, 1.06), (0.07, 0.06, 0.09), "S")                                    # the clubbed tip
    Cb, Rb = (-0.42, -1.667, 0.92), 0.92                                                       # the ball, right of centre
    hips = [(0.36, -0.12, 0.42), (0.42, 0.24, 0.4), (0.42, 0.74, 0.4)]
    knees = [None, (0.82, 0.22, 0.56), (0.8, 0.96, 0.54)]
    feet = [None, (0.96, 0.22, 0.05), (0.9, 1.18, 0.05)]
    for s in p.sides():
        for k in range(3):
            if k == 1:
                jointed_leg(v, hips[k], knees[k], feet[k], 0.085, 0.075)
                continue
            u = p.part("Leg" + ("F" if k == 0 else "H") + ("L" if s > 0 else "R"), parent="Body", motion="leg",
                       pivot=hips[k])
            u.ball = 0.01
            if k == 0:                                                     # the front legs reach the ball beside the face
                kn, ft = ((0.66, -0.55, 0.8), (0.36, -1.17, 0.9)) if s > 0 else ((0.68, -0.38, 0.68), (0.62, -0.82, 0.6))
            else:
                kn, ft = knees[k], feet[k]
            jointed_leg(sculpt(p, u), hips[k], kn, ft, 0.085, 0.075)
    C = sculpt(p, p.part("Core", motion="spin", pivot=Cb), studs="")
    C.ell(Cb, Rb, "sun")
    CG = glow(p, "Core", SUN)

    def swirl(X, Y, Z):
        dx, dy, dz = X - Cb[0], Y - Cb[1], Z - Cb[2]
        r = np.sqrt(dx * dx + dy * dy + dz * dz)
        az, el = np.arctan2(dy, dx), np.arcsin(np.clip(dz / np.maximum(r, 1e-6), -1, 1))
        return (r > Rb - 0.12) & (np.sin(4 * az + 5 * el) > -0.2)
    CG.add(s_all(s_ell(Cb, Rb), s_fn((Cb[0] - Rb, Cb[1] - Rb, Cb[2] - Rb), (Cb[0] + Rb, Cb[1] + Rb, Cb[2] + Rb), swirl)), "A")
    for el, n, off in ((35, 8, 0), (62, 6, 30), (90, 1, 0)):                                   # rays on the upper half
        for k in range(n):
            az, e_ = math.radians(off + 360.0 * k / n), math.radians(el)
            d = (math.cos(e_) * math.cos(az), math.cos(e_) * math.sin(az), math.sin(e_))
            CG.cap(tuple(Cb[i] + d[i] * (Rb - 0.05) for i in range(3)), tuple(Cb[i] + d[i] * (Rb + 0.3) for i in range(3)),
                   0.12, 0.03, "A")
    turns(p, "Core")
    return p
