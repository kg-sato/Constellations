"""Section 9, Cyber Mothership (Day 16, fat and cute; see tools/art/chunk.py): HoverBot, CyberAlien, LaserPanther,
SaucerSquid. White, violet and neon green; the glowing pieces are visors, lenses and laser stripes.
Day 17 (wave 1): NeonAxolotl, CircuitCobra, PhotonMantis, BeamCow, the game's first Sacred, Divine and Celestial pets;
their rarity marks come from marks.py."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chunk import *          # noqa: F401,F403,E402
from walkers import legs, ear          # noqa: E402
from winged import side_name          # noqa: E402
from round import EYE_L, glow, move, s_dome, s_torus, turns          # noqa: E402
from round import s_slab          # noqa: E402
from marks import halo, light_wings, constellation, orbit_star          # noqa: E402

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


# ------------------------------------------------------------------------------------------------ Day 17, wave 1

CIRCUIT = ["GG.....GG...",
           ".G......G...",
           ".GGGG...GGGG",
           "....G.......",
           "GGG.GGGG..GG",
           "..G....G..G.",
           "..GG...GGGG."]
HOOD_BACK = ["....GGG......GGG....",
             "...G...G....G...G...",
             "GGGG...GGGGGG...GGGG",
             "...G...G....G...G...",
             "....GGG......GGG...."]


def gill(e, g, a, b, n=2):
    """one feathery gill stalk from a (on the head) to b: a pink root, then a glowing stalk with n pairs of fronds
    swept out along it, a cube apart, and a glowing bulb on the tip"""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    u = d / np.linalg.norm(d)
    side = np.cross(u, (0.0, 1.0, 0.0))
    side /= np.linalg.norm(side)
    m = a + 0.3 * d
    e.cap(tuple(a), tuple(m), 0.085, 0.07, "gill")
    g.cap(tuple(m), tuple(b), 0.06, 0.05, "A")
    for k in range(n):
        c = a + (0.5 + 0.28 * k) * d
        for sg in (1, -1):
            g.cap(tuple(c), tuple(c + 0.16 * sg * side + 0.1 * u), 0.044, 0.044, "A")
    g.ell(tuple(b), 0.09, "A")


@species
def NeonAxolotl():
    """A fat pink axolotl with a wide smile: a broad flat head with big eyes far apart, three feathery gill stalks a
    side that glow neon green like antennae, a soft fin from its back to the end of its tail, pale and see-through,
    and four stumpy legs with white toes."""
    S_ = SPEC["NeonAxolotl"][4]
    p = chunk_pet("NeonAxolotl", grow=1.0, belly=(255, 204, 228), fin=(255, 222, 238), fin2=(255, 246, 251),
                  gill=(236, 104, 166), mouth=(150, 40, 96), blush=(255, 104, 156), toe=(255, 250, 252))
    v = torso(p, (0, 0.28, 0.74), (0.56, 0.6, 0.38), belly="belly", rnd=0.3, fat=1)
    for s in p.sides():
        for tag, y in (("F", -0.1), ("H", 0.62)):
            post_leg(p, s, tag, 0.44, y, 0.46, 0.15, foot="toe", knee=False, foot_h=0.1)
    v.add(s_slab([(-0.12, 1.06), (0.88, 1.06), (0.88, 1.2), (0.3, 1.27), (-0.02, 1.17)], 0, 0.05), "fin")   # back fin
    h = head(p, (0, -0.6, 1.2), (0.68, 0.5, 0.44), rnd=0.3, cheeks=1)
    face(p, 0.42, 1.3, EYE, blush="blush")
    h.stamp(["m..............m", ".m............m.", "..mmmmmmmmmmmm.."], 0, 1.04, pal={"m": "mouth"})   # the wide smile
    for s in p.sides():
        nm = "EarL" if s > 0 else "EarR"
        e = sculpt(p, p.part(nm, parent="Head", motion="twitch", pivot=(0.62, -0.38, 1.36)))
        G = glow(p, nm, S_)
        for a, b in (((0.54, -0.38, 1.56), (0.8, -0.22, 2.0)), ((0.66, -0.38, 1.34), (1.1, -0.24, 1.48)),
                     ((0.62, -0.38, 1.1), (1.0, -0.22, 0.92))):
            gill(e, G, a, b)
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.84, 0.74)), studs="ts")
    t.add(s_slab([(0.86, 1.06), (1.3, 1.14), (1.62, 1.02), (1.8, 0.8), (1.62, 0.56), (1.3, 0.44), (0.86, 0.5)], 0, 0.05),
          "fin")                                                                              # the see-through fin
    for y in (1.1, 1.3, 1.5):
        t.paint(s_box((0, y, 0.8), (0.1, 0.025, 0.4)), "fin2")                                # its soft rays
    t.cap((0, 0.84, 0.74), (0, 1.66, 0.8), 0.3, 0.09, "P", flat=(0.7, 1, 1))
    return p


@species
def CircuitCobra():
    """The first Sacred pet: a dark indigo cobra coiled on itself, green circuit lines running over its scales, a wide
    hood behind its head that is a violet hologram screen, glowing green ring eyes, a little forked tongue, a curled
    tail tip with a green light, and the green hologram ring (section 9's Sacred halo) floating over its head."""
    S_, A = SPEC["CircuitCobra"][4], SPEC["CircuitCobra"][5]
    p = chunk_pet("CircuitCobra", grow=1.0, P2=(76, 64, 146), tongue=(255, 110, 150), mouth=(150, 120, 230))
    q = p.pitch
    v = sculpt(p, p.part("Body", motion="breathe"), studs="ts")
    # the coil: one flat turn on the ground spiralling in, then three quarters of a turn stacked on it, ending at the
    # front where the neck rises
    N, pts, rad = 24, [], []
    for i in range(N + 1):
        t = i / N
        th = math.radians(270 - 630 * (1 - t))
        up = max(0.0, (t - 0.57) / 0.43)
        R = 0.66 - 0.3 * t
        pts.append((R * math.cos(th), R * math.sin(th), 0.27 + 0.48 * up))
        rad.append(0.28 - 0.07 * t)
    for k in range(N):
        v.cap(pts[k], pts[k + 1], rad[k], rad[k + 1], "P")
    v.cut(s_fn((-2, -2, -1), (2, 2, 0.03), lambda X, Y, Z: Z < 0.03))                         # sits flat
    v.cap(pts[-1], (0, -0.34, 1.56), 0.22, 0.2, "P")                                           # the neck
    for z in (0.94, 1.1, 1.26, 1.42):
        v.paint(s_box((0, -0.6, z), (0.15, 0.08, 0.05)), "P2")                                 # belly plates
    BG2 = glow(p, "Body", S_, "2")
    v.stamp_sides(CIRCUIT, 0.0, 0.5, pal={"G": "S"}, into=BG2)
    v.stamp(CIRCUIT, 0, 0.42, pal={"G": "S"}, into=BG2, side="back")
    v.stamp(CIRCUIT, 0, 0.4, pal={"G": "S"}, into=BG2, side="front")
    # the hood: a teardrop plate behind the head, its edges curving forward round it
    z0, z1, Wm, yh, th_ = 1.1, 2.46, 0.86, -0.04, 0.085

    def hw(Z):
        u = np.clip((Z - z0) / (z1 - z0), 0, 1)
        lo = 0.22 + (Wm - 0.22) * np.sin(0.5 * math.pi * np.minimum(u / 0.6, 1))
        return np.where(u <= 0.6, lo, Wm * np.sqrt(np.clip(1 - ((u - 0.6) / 0.4) ** 2, 0, 1)))

    def yc(X):
        return yh - 0.24 * (X / Wm) ** 2

    box_ = ((-Wm, yh - 0.24 - th_, z0), (Wm, yh + th_, z1))
    hood = s_fn(*box_, lambda X, Y, Z: (np.abs(X) <= hw(Z)) & (np.abs(Y - yc(X)) <= th_))
    v.add(hood, "P")
    screen = s_fn(*box_, lambda X, Y, Z: (np.abs(X) <= hw(Z) - 0.1) & (Y - yc(X) < -th_ + q) & (Z > z0 + 0.3)
                  & (Z < z1 - 0.1))
    move(v, glow(p, "Body", A), s_all(hood, screen), "A")                                      # the hologram screen
    BG = sculpt(p, "BodyGlow")
    for z in (1.66, 1.96, 2.22):                                                               # its scan lines
        move(BG, v, s_box((0, -0.3, z), (1, 0.3, 0.024)), "P2")
    v.stamp(HOOD_BACK, 0, 1.86, pal={"G": "S"}, into=BG2, side="back")                        # circuit spectacle mark
    h = head(p, (0, -0.5, 1.86), (0.48, 0.42, 0.31), rnd=0.2, cheeks=1, pivot=(0, -0.34, 1.58))
    face(p, 0.25, 1.92, RING, glow=S_)
    h.stamp(["m......m", ".mmmmmm."], 0, 1.7, pal={"m": "mouth"})
    F = sculpt(p, "HeadFace")
    F.box((0, -0.98, 1.66), (0.035, 0.08, 0.025), "tongue")                                    # forked tongue
    for s in p.sides():
        F.box((0.04, -1.08, 1.66), (0.025, 0.04, 0.025), "tongue")
    tp = [pts[0], (0.82, -0.28, 0.22), (0.78, -0.56, 0.3), (0.6, -0.76, 0.48)]
    t = sculpt(p, p.part("Tail", motion="wag", pivot=pts[0]))
    for k in range(3):
        t.cap(tp[k], tp[k + 1], 0.24 - 0.05 * k, 0.19 - 0.05 * k, "P")
    glow(p, "Tail", S_).ell(tp[-1], 0.1, "S")                                                  # the tail light
    halo(p, (0, -0.5, 2.62), r=0.34, style="holo", rgb=S_)
    return p


@species
def PhotonMantis():
    """The first Divine pet: a fat lime-and-chrome praying mantis. A triangle head on a long neck with big compound
    eyes and feelers, two raised arms that end in cyan laser blades, chrome bands round a round abdomen, four stumpy
    walking legs, wings of light over its back and a cyan hologram ring over its head."""
    S_, A = SPEC["PhotonMantis"][4], SPEC["PhotonMantis"][5]
    LIGHT = (196, 250, 255)
    p = chunk_pet("PhotonMantis", grow=1.0, P2=(116, 214, 76), steel=(150, 160, 186), mouth=(40, 96, 40))
    v = torso(p, (0, 0.22, 0.84), (0.44, 0.36, 0.36), belly="P2", rnd=0.28, fat=1)
    for c, half in (((0, 0.62, 0.9), (0.4, 0.3, 0.33)), ((0, 0.96, 0.98), (0.32, 0.24, 0.27)),
                    ((0, 1.2, 1.06), (0.2, 0.16, 0.18))):                                     # the abdomen tapers back
        v.box(c, half, "P", rnd=min(half) * 0.8, stud=True)
    v.paint(s_box((0, 0.8, 0.6), (0.36, 0.5, 0.08)), "P2", only="P")                          # pale underside
    for y in (0.48, 0.8, 1.06):
        v.paint(s_box((0, y, 0.9), (1, 0.045, 1)), "S", only=["P", "P2"])                     # chrome bands
    for s in p.sides():
        post_leg(p, s, "F", 0.32, 0.06, 0.56, 0.13, foot="S", knee=False, foot_h=0.12)
        post_leg(p, s, "H", 0.32, 0.64, 0.6, 0.13, foot="S", knee=False, foot_h=0.12)
    v.cap((0, -0.02, 1.0), (0, -0.26, 1.74), 0.22, 0.18, "P")                                 # the long neck
    v.box((0, -0.08, 1.24), (0.27, 0.26, 0.07), "S", rnd=0.06)                                # chrome collar
    H = p.part("Head", motion="nod", pivot=(0, -0.3, 1.7))
    h = sculpt(p, H, studs="ts")
    h.box((0, -0.4, 2.02), (0.14, 0.28, 0.4), "P", rnd=0.1, taper=(4.2, 1.0), stud=True)      # the triangle head
    for s in p.sides():
        h.box((0.46, -0.44, 2.26), (0.2, 0.24, 0.2), "P", rnd=0.12)                            # compound eye bulges
    face(p, 0.44, 2.26, EYE, blush="blush")
    h.box((0, -0.6, 1.66), (0.1, 0.08, 0.06), "S", rnd=0.03)                                   # chrome mouth
    h.stamp(["m..m", ".mm."], 0, 1.86, pal={"m": "mouth"})
    for s in p.sides():
        nm = "EarL" if s > 0 else "EarR"
        e = sculpt(p, p.part(nm, parent="Head", motion="twitch", pivot=(0.14, -0.5, 2.4)))
        e.cap((0.14, -0.5, 2.4), (0.26, -0.8, 2.62), 0.045, 0.04, "S")                        # feelers
        glow(p, nm, A).ell((0.28, -0.84, 2.66), 0.065, "A")
        a = sculpt(p, p.part(side_name(s, "Arm"), motion="snap", pivot=(0.22, -0.22, 1.36)))
        a.cap((0.22, -0.2, 1.36), (0.66, -0.58, 1.2), 0.14, 0.12, "P")                         # upper arm
        a.box((0.68, -0.62, 1.26), (0.14, 0.14, 0.08), "S", rnd=0.04)                          # chrome hilt
        AG = glow(p, side_name(s, "Arm"), A)
        AG.cap((0.7, -0.64, 1.3), (0.78, -0.8, 2.1), 0.1, 0.12, "A", flat=(0.5, 1, 1))         # the laser blade
        AG.cap((0.78, -0.8, 2.1), (0.7, -0.98, 2.26), 0.12, 0.06, "A", flat=(0.5, 1, 1))       # its hooked tip
    light_wings(p, (0.2, 0.3, 1.2), [((0.6, 1.1, 1.9), 0.15), ((0.76, 1.06, 1.56), 0.13),
                                     ((0.56, 1.24, 1.36), 0.11)], LIGHT)
    halo(p, (0, -0.4, 2.76), r=0.32, style="holo", rgb=A)
    return p


@species
def BeamCow():
    """The first Celestial pet: a white cow with black patches, a big pink muzzle, short horns, a gold bell on a red
    strap and an alien antenna headband. A mini flying saucer hovers over its back and holds it in a cone of green
    light, a star circles the saucer, and star dots joined by lines glow on its black patches."""
    S_, A = SPEC["BeamCow"][4], SPEC["BeamCow"][5]
    STAR = (255, 236, 160)
    p = chunk_pet("BeamCow", grow=1.0, pink=(255, 178, 192), nose=(206, 96, 128), horn=(255, 236, 196), hoof=(80, 72, 92),
                  gold=(255, 200, 60), strap=(206, 60, 70), metal=(204, 212, 232), dark=(112, 120, 150),
                  dome=(176, 255, 214), steel=(160, 166, 190), inner=(255, 190, 200))
    v = torso(p, (0, 0.2, 0.92), (0.56, 0.66, 0.46), rnd=0.22)
    v.paint(s_ell((0.6, 0.32, 0.98), (0.4, 0.52, 0.37)), "S")                                  # black patches
    v.paint(s_ell((-0.6, 0.0, 0.92), (0.4, 0.46, 0.33)), "S")
    v.paint(s_ell((-0.3, 0.68, 1.3), (0.3, 0.24, 0.2)), "S")
    CG = glow(p, "Body", STAR)
    constellation(v, CG, [(0, 6), (6, 0), (13, 0), (10, 5)], 0.27, 0.98, "left", lines=[(0, 1), (1, 2)], big=(1,))
    constellation(v, CG, [(0, 5), (5, 0), (11, 0)], 0.0, 0.92, "right", big=(2,))
    legs(p, x=0.34, yf=-0.2, yh=0.6, top=0.56, r=0.2, foot="hoof", foot_h=0.14)
    v.box((0, -0.4, 1.14), (0.44, 0.1, 0.07), "strap", rnd=0.03)                               # the bell's strap
    v.cyl((0, -0.56, 0.98), 0.13, 0.18, "gold", r2=0.08)                                       # the gold bell
    v.box((0, -0.56, 0.86), (0.05, 0.05, 0.03), "hoof")
    h = head(p, (0, -0.64, 1.62), (0.54, 0.42, 0.42), rnd=0.22, cheeks=1)
    h.paint(s_ell((-0.4, -0.7, 2.04), (0.3, 0.5, 0.14)), "S", only="P")                        # patch over one eye
    face(p, 0.32, 1.72, EYE, blush="blush")
    muzzle(h, (0, -1.1, 1.4), (0.38, 0.14, 0.2), "pink", nose=None, mouth=False)
    h.stamp(["nn......nn", "nn......nn"], 0, 1.48, pal={"n": "nose"})
    h.stamp(["m......m", ".mmmmmm."], 0, 1.3, pal={"m": "mouth"})
    h.box((0, -0.5, 2.06), (0.54, 0.08, 0.05), "steel", rnd=0.02)                              # the headband
    HG = glow(p, "Head", A)
    for s in p.sides():
        h.cap((0.32, -0.6, 2.0), (0.44, -0.6, 2.22), 0.08, 0.05, "horn")                       # short horns
        h.cap((0.2, -0.5, 2.08), (0.3, -0.58, 2.4), 0.045, 0.04, "steel")                     # antenna
        HG.ell((0.31, -0.59, 2.46), 0.09, "A")
        nm = "EarL" if s > 0 else "EarR"
        e = sculpt(p, p.part(nm, parent="Head", motion="twitch", pivot=(0.54, -0.5, 1.86)))
        e.box((0.7, -0.5, 1.84), (0.18, 0.07, 0.1), "P", rnd=0.05)
        e.paint(s_box((0.72, -0.58, 1.84), (0.12, 0.03, 0.06)), "inner")
    sculpt(p, "EarR").paint(s_box((-0.74, -0.5, 1.84), (0.16, 0.2, 0.2)), "S", only="P")       # the right ear is black
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.84, 1.24)))
    t.cap((0, 0.84, 1.24), (0, 1.0, 0.84), 0.06, 0.05, "P")
    t.box((0, 1.02, 0.74), (0.09, 0.08, 0.12), "S", rnd=0.04)                                 # tuft
    # the saucer: it turns on its own axis (motion orbit), the beam of light under it is round, so it may turn too
    Y = 0.46                                                                                  # its axis
    C = sculpt(p, p.part("Crown", motion="orbit", pivot=(0, Y, 2.42)))
    C.add(s_cyl((0, Y, 2.36), 0.3, 0.1, r2=0.5), "dark")
    C.add(s_cyl((0, Y, 2.47), 0.5, 0.12, r2=0.3), "metal")
    C.add(s_dome((0, Y, 2.58), (0.2, 0.2, 0.16), 2.52), "dome")
    CG2 = glow(p, "Crown", A)
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        CG2.box((0.48 * math.cos(a), Y + 0.48 * math.sin(a), 2.41), (0.05, 0.05, 0.04), "A", rot=(0, 0, 45))
    CG2.add(s_torus((0, Y, 1.52), 0.56, 0.045, 0.035), "A")                                   # where the beam lands
    for k in range(12):                                                                       # the cone of light
        a = math.radians(30 * k + 15)
        CG2.cap((0.18 * math.cos(a), Y + 0.18 * math.sin(a), 2.3), (0.56 * math.cos(a), Y + 0.56 * math.sin(a), 1.52),
                0.035, 0.035, "A")
    turns(p, "Crown")
    orbit_star(p, (0, Y, 2.7), 0.74, STAR, r=0.2)
    return p
