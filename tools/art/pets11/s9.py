"""Section 9, Cyber Mothership (Day 16, fat and cute; see tools/art/chunk.py): HoverBot, CyberAlien, LaserPanther,
SaucerSquid. White, violet and neon green; the glowing pieces are visors, lenses and laser stripes."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chunk import *          # noqa: F401,F403,E402
from walkers import legs, ear          # noqa: E402
from winged import side_name          # noqa: E402
from round import EYE_L, glow, move, s_dome, s_torus, turns          # noqa: E402

RING = [".GGGG.",
        "GWW##G",
        "GWW##G",
        "G####G",
        "G####G",
        ".GGGG."]
CHEVRONS = ["..G....G....G..",
            ".G....G....G...",
            "G....G....G....",
            ".G....G....G...",
            "..G....G....G.."]


def band(a, b, t0, w=0.035, r=0.3):
    """a thin slice across the segment a-b at t0 (0..1) of its length: a ring round a tail"""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    u, m = d / np.linalg.norm(d), a + d * t0
    return s_fn(tuple(m - r), tuple(m + r), lambda X, Y, Z: np.abs((X - m[0]) * u[0] + (Y - m[1]) * u[1] + (Z - m[2]) * u[2]) <= w)


@species
def HoverBot():
    """A round white robot ball: a wide dark visor with two big glowing green eyes, violet headphone ears, a violet
    stripe round its middle, an antenna with a violet light and a hover ring spinning under it."""
    S_, A = SPEC["HoverBot"][4], SPEC["HoverBot"][5]
    p = chunk_pet("HoverBot", grow=1.0, visor=(22, 30, 44), steel=(176, 186, 210), panel=(206, 214, 232))
    v = torso(p, (0, 0, 1.3), (0.82, 0.78, 0.78), rnd=0.44, fat=0, motion="hover")
    v.paint(s_box((0, 0, 0.92), (1, 1, 0.045)), "A")                                          # violet stripe
    v.box((0, -0.66, 1.42), (0.66, 0.16, 0.32), "visor", rnd=0.14)                             # the visor
    face_on(p, "Body", [".GGG.", "GWWGG", "GWWGG", "GGGGG", ".GGG."], 0.3, 1.46, glow=S_, same=True)
    BG = glow(p, "Body", S_)
    v.stamp(["G....G", ".GGGG."], 0, 1.22, pal={"G": "S"}, into=BG, grow=1)                  # smile on the visor
    v.box((0, 0, 2.12), (0.05, 0.05, 0.14), "steel")                                          # antenna
    glow(p, "Body", A, "2").ell((0, 0, 2.34), (0.12, 0.12, 0.12), "A")
    BG.box((0, 0, 0.44), (0.24, 0.24, 0.06), "S", rnd=0.04)                                   # jet under the ball
    for s in p.sides():
        nm = "EarL" if s > 0 else "EarR"
        e = sculpt(p, p.part(nm, motion="twitch", pivot=(0.8, 0, 1.5)))
        e.cyl((0.84, 0, 1.5), 0.3, 0.14, "A", rot=(0, 90, 0))                                 # headphone disc
        e.cyl((0.94, 0, 1.5), 0.16, 0.08, "panel", rot=(0, 90, 0))
    r = sculpt(p, p.part("Ring", motion="spin", pivot=(0, 0, 0.56)))
    r.add(s_torus((0, 0, 0.56), 0.78, 0.12, 0.08), "steel")                                   # hover ring
    RG = glow(p, "Ring", S_)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        RG.box((0.78 * math.cos(a), 0.78 * math.sin(a), 0.56), (0.1, 0.1, 0.1), "S", rot=(0, 0, 45))
    turns(p, "Ring")
    return p


@species
def CyberAlien():
    """A little green alien in a violet space suit: a huge head with big shiny black eyes, a violet visor band with a
    mint lens, antennae with glowing balls, boots, small arms and a glowing star badge."""
    S_, A = SPEC["CyberAlien"][4], SPEC["CyberAlien"][5]
    p = chunk_pet("CyberAlien", grow=1.0, boot=(36, 24, 78), S2=(104, 82, 186), P2=(92, 206, 112))
    v = torso(p, (0, 0.06, 0.84), (0.44, 0.38, 0.42), "S", fat=1)
    v.box((0, 0.06, 1.22), (0.32, 0.3, 0.08), "S2", rnd=0.04)                                 # collar
    v.box((0, 0.06, 0.56), (0.48, 0.42, 0.05), "S2", rnd=0.03)                                # belt
    v.stamp(["..G..", ".GGG.", "GGGGG", ".GGG.", "..G.."], 0, 0.88, pal={"G": "A"}, into=glow(p, "Body", A))
    for s in p.sides():
        post_leg(p, s, "", 0.2, 0.08, 0.5, 0.15, "S", foot="boot", knee=False, toes=False, foot_h=0.16)
        nm = side_name(s, "Arm")
        a = sculpt(p, p.part(nm, motion="wave", pivot=(0.44, 0.06, 1.08)))
        a.cap((0.46, 0.06, 1.06), (0.6, -0.04, 0.72), 0.11, 0.1, "S")
        a.ell((0.62, -0.06, 0.64), (0.12, 0.12, 0.12), "P")                                   # green hand
    h = head(p, (0, -0.1, 1.84), (0.78, 0.62, 0.56), rnd=0.36)
    face(p, 0.38, 1.8, EYE_L, blush="blush")
    h.stamp(["m....m", ".mmmm."], 0, 1.44, pal={"m": "mouth"})
    h.paint(s_box((0, -0.1, 2.24), (0.95, 0.8, 0.065)), "S")                                   # visor band
    glow(p, "Head", A).box((0, -0.74, 2.24), (0.3, 0.06, 0.06), "A")                          # its lens
    for s in p.sides():
        nm = "EarL" if s > 0 else "EarR"
        e = sculpt(p, p.part(nm, parent="Head", motion="twitch", pivot=(0.3, -0.06, 2.34)))
        e.cap((0.3, -0.06, 2.3), (0.5, 0.0, 2.84), 0.055, 0.045, "S")                         # antenna
        glow(p, nm, A).ell((0.52, 0.0, 2.92), (0.12, 0.12, 0.12), "A")
    return p


@species
def LaserPanther():
    """A dark panther cub with neon laser stripes: violet chevrons on its flanks, a green line down its spine, green ring
    eyes, a violet mark on its brow and a huge curling tail ringed in violet and green with a glowing tip."""
    S_, A = SPEC["LaserPanther"][4], SPEC["LaserPanther"][5]
    p = chunk_pet("LaserPanther", grow=1.06, P2=(54, 54, 84), nose=(150, 90, 200), inner=(90, 60, 140), tooth=(255, 255, 255))
    q = p.pitch
    v = torso(p, (0, 0.24, 0.9), (0.5, 0.7, 0.42), belly="P2")
    legs(p, x=0.32, yf=-0.2, yh=0.66, top=0.58, r=0.17, pal="P", foot="P2", foot_h=0.14)
    v.stamp_sides(CHEVRONS, 0.3, 0.98, pal={"G": "S"}, into=glow(p, "Body", S_))
    v.stamp(["GG"] * 16, 0, 0.3, pal={"G": "A"}, into=glow(p, "Body", A, "2"), side="top")  # spine line
    h = head(p, (0, -0.66, 1.5), (0.6, 0.46, 0.42))
    face(p, 0.34, 1.58, RING, glow=A)
    h.box((0, -1.1, 1.32), (0.25, 0.12, 0.13), "P2", rnd=0.06)                                # muzzle
    h.box((0, -1.22, 1.42), (0.08, 0.05, 0.05), "nose", rnd=0.02)
    h.stamp(["m..m..m", ".mm.mm."], 0, 1.26, pal={"m": "mouth"})
    h.stamp(["G...G", ".G.G.", "..G.."], 0, 1.84, pal={"G": "S"}, into=glow(p, "Head", S_, "2"), grow=1)   # brow mark
    F = sculpt(p, "HeadFace")
    for s in p.sides():
        F.box((0.15, -1.22, 1.19), (0.8 * q, 0.8 * q, 1.2 * q), "tooth", taper=(0.4, 0.4), rot=(180, 0, 0))   # small fang
        ear(p, s, (0.42, -0.6, 1.98), (0.17, 0.1, 0.2), "P", "inner", tilt=14, taper=0.3, motion="twitch")
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.86, 1.1)))
    pts = [(0, 0.86, 1.08), (0, 1.16, 1.02), (0, 1.46, 1.14), (0, 1.66, 1.42), (0, 1.74, 1.74), (0, 1.88, 1.98)]
    for a, b in zip(pts, pts[1:]):
        t.cap(a, b, 0.15, 0.14, "P")
    TG, TG2 = glow(p, "Tail", S_), glow(p, "Tail", A, "2")
    for k, (a, b) in enumerate(zip(pts[1:], pts[2:])):
        move(t, TG if k % 2 == 0 else TG2, band(a, b, 0.5), "S" if k % 2 == 0 else "A")       # neon rings
    TG2.ell(pts[-1], (0.18, 0.18, 0.18), "A")                                                 # glowing tip
    return p


@species
def SaucerSquid():
    """The Secret of the mothership: a violet squid wearing a flying saucer as a cap: a silver disc with green rim lights
    and a glass dome that spins, a cute face on the mantle, two fins and six tentacles with glowing green tips."""
    S_, A = SPEC["SaucerSquid"][4], SPEC["SaucerSquid"][5]
    p = chunk_pet("SaucerSquid", grow=1.0, P2=(66, 50, 140), metal=(204, 212, 232), dark=(120, 128, 156),
                  dome=(176, 255, 226), mouth=(40, 24, 80))
    v = sculpt(p, p.part("Body", motion="squish"), studs="ts")
    v.add(s_dome((0, 0, 1.24), (0.62, 0.58, 0.58), 0.66), "P", stud=True)                    # the mantle
    v.box((0, 0, 0.72), (0.52, 0.48, 0.08), "P2", rnd=0.04)                                   # its rim
    face(p, 0.28, 1.12, EYE, blush="blush", parent="Body")
    v.stamp([".mm.", "m..m", ".mm."], 0, 0.86, pal={"m": "mouth"})
    for s in p.sides():
        nm = side_name(s, "Fin")
        f = sculpt(p, p.part(nm, motion="flap", pivot=(0.56, 0.1, 1.44)))
        f.box((0.76, 0.1, 1.42), (0.22, 0.24, 0.06), "P2", rnd=0.05, rot=(0, -25, 0))
    c = sculpt(p, p.part("Crown", motion="spin", pivot=(0, 0, 1.86)))
    c.add(s_cyl((0, 0, 1.8), 0.86, 0.1, r2=1.08), "dark")                                    # saucer underside
    c.add(s_cyl((0, 0, 1.92), 1.08, 0.14, r2=0.76), "metal")                                  # saucer top
    c.add(s_dome((0, 0, 2.06), (0.38, 0.38, 0.3), 1.98), "dome")                             # glass dome
    CG = glow(p, "Crown", S_)
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        CG.box((1.02 * math.cos(a), 1.02 * math.sin(a), 1.86), (0.08, 0.08, 0.06), "S", rot=(0, 0, 45))
    for k in range(6):
        a = math.radians(30 + 60 * k)
        cs, sn = math.cos(a), math.sin(a)
        nm = "Tentacle%d" % (k + 1)
        t = sculpt(p, p.part(nm, motion="wave", pivot=(0.4 * cs, 0.38 * sn, 0.74)))
        k0, k1, k2, k3 = ((r * cs, r * sn, z) for r, z in ((0.4, 0.74), (0.5, 0.4), (0.72, 0.15), (0.94, 0.24)))
        t.cap(k0, k1, 0.15, 0.13, "P")                                                        # the tentacle curls out
        t.cap(k1, k2, 0.13, 0.11, "P")
        glow(p, nm, S_).cap(k2, k3, 0.11, 0.09, "S")                                          # glowing tip
    turns(p, "Crown")
    return p
