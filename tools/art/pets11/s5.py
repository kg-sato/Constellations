"""Section 5, Lunar Crater (Day 17, fat and cute; see tools/art/chunk.py): the four new pets DustArmadillo, SlumberKoala,
LunaMoth, SeleneSwan. Sand, lilac, pale green and moon white; the glowing pieces are moonlight: a cyan moon gem, a gold
crescent, moon eye-spots and a ring of tide water."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chunk import *          # noqa: F401,F403,E402
from walkers import ear          # noqa: E402
from winged import side_name, chain, plate, poly, bird_leg          # noqa: E402
from round import glow, s_moon, s_torus, move, turns          # noqa: E402

CRATER = [".rrr.",
          "rdddr",
          "rdddr",
          ".rrr."]
# half-closed eyes: the upper lid comes down over the top of the eye
EYE_SLEEPY = ["LLLLL",
              "LLLLL",
              "#WW##",
              "#WW##",
              "####w",
              ".###."]
MOON_SPOT = ["..GGGG",
             ".GGG..",
             "GGG...",
             "GGG...",
             "GGG...",
             ".GGG..",
             "..GGGG"]
CROWN = ["G..G..G",
         "GG.G.GG",
         "GGGGGGG",
         "GGGGGGG"]


def band(a, b, t0, w, r):
    """a thin slice across the segment a-b at t0 (0..1) of its length: a ring round a tail"""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    u, m = d / np.linalg.norm(d), a + d * t0
    return s_fn(tuple(m - r), tuple(m + r),
                lambda X, Y, Z: np.abs((X - m[0]) * u[0] + (Y - m[1]) * u[1] + (Z - m[2]) * u[2]) <= w)


@species
def DustArmadillo():
    """A sand-pale armadillo under a high banded shell of cratered moon rock, ready to roll into a ball: a head shield
    with a small cyan moon gem, a pointed snout, long upright ears, short clawed legs and a banded cone tail."""
    A = SPEC["DustArmadillo"][5]
    p = chunk_pet("DustArmadillo", grow=1.0, B=(250, 230, 208), P2=(206, 170, 140), S2=(108, 92, 114), rim=(186, 170, 188),
                  pit=(112, 96, 118), inner=(255, 178, 182), nose=(110, 72, 76), claw=(250, 240, 222))
    q = p.pitch
    v = torso(p, (0, 0.14, 0.8), (0.5, 0.6, 0.36), belly="B", fat=0)
    sc, sr = (0, 0.14, 0.92), (0.74, 0.84, 0.8)
    v.add(s_all(s_ell(sc, sr), s_fn((-2, -2, 0.66), (2, 2, 3), lambda X, Y, Z: Z >= 0.66)), "S", stud=True)   # the shell
    inner = s_ell(sc, tuple(x - 1.6 * q for x in sr))
    for y0 in (-0.42, -0.14, 0.14, 0.42, 0.7):                                                 # five bands
        sl = s_fn((-1, y0 - q, 0.68), (1, y0 + q, 1.8), lambda X, Y, Z, y0=y0: np.abs(Y - y0) <= q)
        v.paint(sl, "S2", only="S")
        v.cut(s_all(sl, s_fn((-1, -2, 0.68), (1, 2, 1.8), lambda X, Y, Z: ~inner[2](X, Y, Z))))
    v.paint(s_box((0, 0.14, 0.7), (1, 1, 0.04)), "S2", only="S")                              # dark hem
    for y, z in ((-0.28, 1.08), (0.3, 1.24), (0.56, 0.92), (-0.02, 0.86)):                   # craters
        v.stamp_sides(CRATER, y, z, pal={"r": "rim", "d": "pit"})
    for x, y in ((0.22, 0.0), (-0.26, 0.3), (0.1, 0.56), (-0.12, -0.3)):
        v.stamp(CRATER, x, y, pal={"r": "rim", "d": "pit"}, side="top")
    for s in p.sides():
        for tag, y in (("F", -0.24), ("H", 0.5)):
            L = post_leg(p, s, tag, 0.34, y, 0.54, 0.16, "P", foot="P2", knee=False, toes=False, foot_h=0.12)
            for dx in (-0.09, 0.09):
                L.box((0.34 + dx, y - 0.21, 0.04), (q, q, 0.04), "claw")
    h = head(p, (0, -0.74, 1.12), (0.52, 0.42, 0.4), pivot=(0, -0.46, 0.94))
    h.box((0, -0.64, 1.54), (0.42, 0.36, 0.07), "S", rnd=0.05, stud=True)                      # head shield
    h.paint(s_box((0, -0.64, 1.5), (0.5, 0.5, 0.025)), "S2", only="S")
    face(p, 0.28, 1.16, EYE, blush="blush")
    h.cap((0, -1.08, 0.96), (0, -1.36, 0.9), 0.2, 0.13, "P")                                    # pointed snout
    h.box((0, -1.47, 0.92), (0.09, 0.05, 0.07), "nose", rnd=0.03)
    h.stamp(["m...m", ".mmm."], 0, 0.8, pal={"m": "mouth"})
    glow(p, "Head", A).box((0, -1.0, 1.54), (0.07, 0.05, 0.07), "A", rot=(0, 45, 0))           # the moon gem
    for s in p.sides():
        ear(p, s, (0.3, -0.46, 1.86), (0.15, 0.09, 0.32), "P", "inner", tilt=16, taper=0.5, motion="twitch")
    t = sculpt(p, p.part("Tail", motion="wag", pivot=(0, 0.82, 0.74)), studs="")
    a, b = (0, 0.84, 0.74), (0, 1.34, 0.3)
    t.cap(a, b, 0.2, 0.07, "S")
    for k in (0.28, 0.56, 0.8):
        t.paint(band(a, b, k, 0.03, 0.3), "S2")
    return p


@species
def SlumberKoala():
    """A round lilac-grey koala sitting half asleep: heavy eyelids, a big black nose, huge round ears with white fluff,
    and a glowing gold crescent moon hugged to its tummy like a pillow."""
    A = SPEC["SlumberKoala"][5]
    p = chunk_pet("SlumberKoala", grow=1.0, P2=(146, 130, 186), lid=(156, 140, 196), nose=(36, 30, 44),
                  fluff=(255, 255, 255), pad=(120, 104, 150))
    v = torso(p, (0, 0.14, 0.64), (0.6, 0.5, 0.56), belly="S", rnd=0.32, fat=1)
    for s in p.sides():
        L = post_leg(p, s, "H", 0.4, 0.12, 0.32, 0.18, "P", knee=False, toes=False)
        L.box((0.42, -0.14, 0.1), (0.2, 0.3, 0.1), "P", rnd=0.05)                             # flat hind foot, forward
        L.paint(s_box((0.42, -0.36, 0.1), (0.14, 0.08, 0.12)), "pad")
        f = sculpt(p, p.part(side_name(s, "LegF"), motion="leg", pivot=(0.56, -0.26, 1.04)))
        f.part.ball = 0.01
        f.box((0.58, -0.36, 0.88), (0.17, 0.2, 0.24), "P", rnd=0.08)                           # arm round the moon
        f.box((0.46, -0.62, 0.64), (0.15, 0.14, 0.13), "P", rnd=0.06)
        f.box((0.34, -0.74, 0.62), (0.11, 0.08, 0.1), "P2", rnd=0.04)                          # paw
    glow(p, "Body", A).add(s_moon((0, -0.6, 0.76), 0.58, 0.45, 0.22, 0.08), "A")                # the crescent pillow
    h = head(p, (0, -0.08, 1.7), (0.64, 0.5, 0.46), rnd=0.3, cheeks=1)
    face(p, 0.37, 1.74, EYE_SLEEPY, pal={"L": "lid"})
    h.box((0, -0.62, 1.52), (0.16, 0.08, 0.2), "nose", rnd=0.08)                                 # big koala nose
    h.stamp(["m..m", ".mm."], 0, 1.27, pal={"m": "mouth"})
    for s in (1, -1):
        h.stamp(["bbbb", "bbbb"], s * 0.42, 1.48, pal={"b": "blush"})
    for s in p.sides():
        e = sculpt(p, p.part(side_name(s, "Ear"), parent="Head", motion="flop", pivot=(0.6, -0.06, 1.98)), studs="ts")
        e.cyl((0.74, -0.04, 2.12), 0.38, 0.2, "P", rot=(90, 0, 0), stud=True)                    # big round ear
        e.paint(s_cyl((0.74, -0.2, 2.12), 0.25, 0.12, rot=(90, 0, 0)), "fluff")
        for a in (-40, 0, 40, 80):                                                             # white fringe
            r = math.radians(a)
            e.ell((0.74 + 0.36 * math.cos(r), -0.06, 2.12 + 0.36 * math.sin(r)), (0.12, 0.1, 0.12), "fluff")
    return p


@species
def LunaMoth():
    """A fluffy cream luna moth: a round furry body and head with big eyes and feathered antennae, four pale green wings
    with pink edges and glowing moon eye-spots, the hind pair ending in two long trailing tails."""
    MOON = (255, 236, 150)
    p = chunk_pet("LunaMoth", grow=1.0, P2=(156, 220, 140), vein=(166, 226, 150), S2=(240, 228, 196), ant=(226, 196, 130),
                  eye=(40, 30, 54), leg=(220, 200, 160))
    q = p.pitch
    v = torso(p, (0, 0.24, 1.14), (0.42, 0.46, 0.4), "S", rnd=0.28, fat=1, motion="hover")
    v.box((0, 0.76, 0.98), (0.3, 0.3, 0.3), "S", rnd=0.16)                                    # abdomen
    for y in (0.66, 0.86):
        v.paint(s_box((0, y, 0.98), (0.5, 0.03, 0.5)), "S2", only="S")
    for i in range(10):                                                                       # fluffy collar
        a = 2 * math.pi * i / 10
        v.ell((0.42 * math.cos(a), -0.14, 1.22 + 0.32 * math.sin(a)), (0.14, 0.12, 0.14), "S")
    for y in (-0.06, 0.16, 0.38):                                                             # six little legs
        for x in (-0.22, 0.22):
            v.box((x, y, 0.7), (0.05, 0.05, 0.1), "leg")
    h = head(p, (0, -0.36, 1.62), (0.5, 0.42, 0.42), "S", rnd=0.3)
    face(p, 0.28, 1.6, EYE, blush="blush")
    h.stamp(["m..m", ".mm."], 0, 1.36, pal={"m": "mouth"})
    for s in p.sides():                                                                       # feathered antennae
        e = sculpt(p, p.part(side_name(s, "Ear"), parent="Head", motion="twitch", pivot=(0.18, -0.5, 1.98)))
        a0, a1 = np.array((0.18, -0.5, 1.98)), np.array((0.5, -0.62, 2.56))
        e.cap(tuple(a0), tuple(a1), 0.05, 0.045, "ant")
        u = (a1 - a0) / np.linalg.norm(a1 - a0)
        n = np.array((u[2], 0, -u[0]))                                                         # across the stalk
        for k, L in ((0.3, 0.16), (0.52, 0.18), (0.74, 0.14), (0.92, 0.09)):
            m = a0 + (a1 - a0) * k
            for sg in (1, -1):
                e.cap(tuple(m), tuple(m + sg * n * L + u * L * 0.7), 0.04, 0.035, "ant")
    for s in p.sides():
        for nm, y, pts, spot in (
                ("Wing", 0.16, [(0.26, 1.16), (0.4, 1.6), (0.9, 2.28), (1.42, 2.52), (1.66, 2.3), (1.5, 1.66), (0.96, 1.08)],
                 (1.06, 1.86)),
                ("Fin", 0.34, [(0.26, 1.14), (0.86, 1.04), (1.34, 0.96), (1.46, 0.7), (1.1, 0.44), (0.56, 0.6), (0.26, 0.86)],
                 (0.92, 0.8))):
            wn = side_name(s, nm)
            w = sculpt(p, p.part(wn, motion="flap", pivot=(0.34, y, 1.16)), studs="ts")
            cx, cz = sum(a for a, _ in pts) / len(pts), sum(b for _, b in pts) / len(pts)
            w.add(plate(p, poly(pts), y, 3), "A", stud=True)                                   # pink edge
            w.add(plate(p, poly([(cx + (a - cx) * 0.84, cz + (b - cz) * 0.84) for a, b in pts]), y, 3), "P", stud=True)
            for k in (0.5, 0.8):                                                              # two veins
                tip = pts[3]
                w.paint(plate(p, poly([(0.3, 1.13), (0.3 + (tip[0] - 0.3) * k, 1.13 + (tip[1] - 1.13) * k),
                                       (0.3 + (tip[0] - 0.3) * k + q * 1.5, 1.13 + (tip[1] - 1.13) * k)]), y, 3), "vein",
                        only="P")
            w.stamp(MOON_SPOT, s * spot[0], spot[1], pal={"G": "A"}, into=glow(p, wn, MOON), mirror=s < 0)
            if nm == "Fin":                                                                   # the long trailing tail
                chain(w, [(1.04, y + 0.1, 0.58), (0.9, y + 0.46, 0.3), (0.7, y + 0.86, 0.16), (0.6, y + 1.16, 0.2)],
                      [0.1, 0.08, 0.08, 0.13], "P", flat=(1, 1, 0.7))
                w.paint(s_ell((0.6, y + 1.14, 0.2), 0.2), "A")
    return p


@species
def SeleneSwan():
    """The Secret of the lunar crater: a white swan with a thick S-curved neck, a gold crown mark glowing on its brow and
    raised wings of moonlit blue feathers that meet in a crescent over its back. It sits low in a turning ring of tide
    water, its dark feet paddling under the surface."""
    A = SPEC["SeleneSwan"][5]
    LIGHT, FOAM = (196, 222, 255), (230, 250, 255)
    p = chunk_pet("SeleneSwan", grow=1.0, P2=(226, 232, 246), S2=(112, 152, 238), beak=(255, 150, 60), foot=(54, 52, 70),
                  water=(64, 140, 226), water2=(120, 196, 250), eye=(30, 34, 60))
    z0 = -0.24                                                                                # everything sits this much lower
    v = torso(p, (0, 0.3, 0.98 + z0), (0.6, 0.72, 0.44), rnd=0.3, fat=1, motion="hover")
    v.paint(s_box((0, 0.3, 0.66 + z0), (0.8, 0.9, 0.14)), "P2")                                # shaded underside
    for s in p.sides():
        bird_leg(p, s, 0.28, 0.34, 0.58 + z0, 0.14, "foot", "foot")
    H = p.part("Head", motion="nod", pivot=(0, -0.3, 1.22 + z0))
    h = sculpt(p, H, studs="ts")
    chain(h, [(0, -0.28, 1.1 + z0), (0, -0.7, 1.46 + z0), (0, -0.66, 1.88 + z0), (0, -0.28, 2.18 + z0),
              (0, -0.3, 2.52 + z0), (0, -0.48, 2.72 + z0)], [0.3, 0.23, 0.22, 0.22, 0.23, 0.24], "P")   # the S-curved neck
    block(h, (0, -0.62, 2.9 + z0), (0.4, 0.42, 0.34), "P", rnd=0.24)
    face(p, 0.25, 2.9 + z0, EYE, blush="blush")
    h.box((0, -1.1, 2.76 + z0), (0.14, 0.14, 0.09), "beak", rnd=0.04)
    h.stamp(CROWN, 0, 3.13 + z0, pal={"G": "A"}, into=glow(p, "Head", A), grow=1.2)            # gold crown mark
    C1, R1, C2, R2 = (0, 2.0 + z0), 1.4, (0, 2.45 + z0), 1.0

    def cres(X, Z):
        out = (X - C1[0]) ** 2 + (Z - C1[1]) ** 2 <= R1 * R1
        for k in range(9):                                                                    # scalloped feather tips
            a = math.radians(-56 + 15 * k)
            fx, fz = C1[0] + R1 * math.cos(a), C1[1] + R1 * math.sin(a)
            out = out | ((X - fx) ** 2 + (Z - fz) ** 2 <= 0.16 ** 2)
        return out & ((X - C2[0]) ** 2 + (Z - C2[1]) ** 2 > R2 * R2) & (Z >= 1.3 + z0) & (X >= 0.14)
    shape = ((0.14, 1.3 + z0), (1.6, 3.5 + z0), cres)
    for s in p.sides():
        nm = side_name(s)
        w = sculpt(p, p.part(nm, motion="flap", pivot=(0.44, 0.36, 1.4 + z0)), studs="ts")
        w.add(plate(p, shape, 0.3, 4), "S", stud=True)
        w.paint(plate(p, (shape[0], shape[1], lambda X, Z: cres(X, Z) & ((X - C2[0]) ** 2 + (Z - C2[1]) ** 2 <= 1.08 ** 2)),
                      0.3, 4), "P")                                                          # white inner edge
        for k in range(8):                                                                    # feather lines
            a = math.radians(-48 + 15 * k)
            w.paint(plate(p, poly([(C1[0] + 1.12 * math.cos(a), C1[1] + 1.12 * math.sin(a)),
                                   (C1[0] + 1.6 * math.cos(a), C1[1] + 1.6 * math.sin(a)),
                                   (C1[0] + 1.6 * math.cos(a + 0.04), C1[1] + 1.6 * math.sin(a + 0.04))]), 0.3, 4),
                    "S2", only="S")
        move(w, glow(p, nm, LIGHT), plate(p, (shape[0], shape[1],
                                              lambda X, Z: cres(X, Z) & ((X - C1[0]) ** 2 + (Z - C1[1]) ** 2 > R1 ** 2)),
                                          0.3, 1), "A")                                   # moonlit feather tips
    t = sculpt(p, p.part("Tail", motion="wag", pivot=(0, 0.96, 1.12 + z0)), studs="ts")
    t.box((0, 1.08, 1.24 + z0), (0.28, 0.2, 0.18), "P", rnd=0.08, rot=(-28, 0, 0))
    t.box((0, 1.26, 1.44 + z0), (0.16, 0.12, 0.12), "P", rnd=0.05, rot=(-40, 0, 0))
    rz = 0.36                                                                                 # the water line
    r = sculpt(p, p.part("Ring", motion="spin", pivot=(0, 0.3, rz)))
    r.add(s_torus((0, 0.3, rz), 1.04, 0.2, 0.11), "water")                                      # the ring of tide water
    r.paint(s_torus((0, 0.3, rz + 0.08), 1.04, 0.22, 0.04), "water2")
    RG = glow(p, "Ring", FOAM)
    for k in range(10):
        a = math.radians(18 + 36 * k)
        cx, cy = 1.04 * math.cos(a), 0.3 + 1.04 * math.sin(a)
        r.box((cx, cy, rz + 0.14), (0.13, 0.13, 0.07), "water2", rot=(0, 0, math.degrees(a)), rnd=0.03)  # wave crest
        RG.box((cx, cy, rz + 0.22), (0.07, 0.07, 0.04), "A", rot=(0, 0, 45))                    # its foam
    turns(p, "Ring")
    return p
