"""Section 10, Event Horizon (Day 17 wave 2, fat and cute; see tools/art/chunk.py): LureAngler, GravitonHippo,
VortexOctopus, SingularitySerpent, UmbraRaven, QuasarPangolin, SpiralNautilus, VoidKitsune. Burnt orange, moon grey,
violet, pale gold and blue-black at the rim of a black hole; the glowing pieces are its light: a lure star, a gravity
ring, a black hole's ring, ultraviolet flames and white-gold scale edges. The Sacred, Divine and Celestial marks come
from marks.py."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chunk import *          # noqa: F401,F403,E402
from walkers import legs, ear          # noqa: E402
from winged import side_name, chain, plate, finger, polar, bird_leg, feather_wing          # noqa: E402
from round import glow, move, turns, s_torus, s_slab, s_dome          # noqa: E402
from marks import halo, light_wings, constellation, orbit_star          # noqa: E402

RING = [".GGGG.",
        "GWW##G",
        "GWW##G",
        "G####G",
        "G####G",
        ".GGGG."]
STAR = [".G.",
        "GGG",
        ".G."]
FLAME = ["..G..",
         ".GGG.",
         ".GGG.",
         "GG.GG"]


def hoop(a, b, t0, r0, r1, w):
    """a band round the segment a-b at t0 (0..1 of its length): the cells between r0 and r1 from its axis, w half wide
    along it (a ring round a tail)"""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    u, m = d / np.linalg.norm(d), a + d * t0
    R = r1 + w

    def fn(X, Y, Z):
        px, py, pz = X - m[0], Y - m[1], Z - m[2]
        al = px * u[0] + py * u[1] + pz * u[2]
        rr = np.sqrt(np.maximum(px * px + py * py + pz * pz - al * al, 0))
        return (np.abs(al) <= w) & (rr >= r0) & (rr <= r1)
    return s_fn(tuple(m - R), tuple(m + R), fn)


def crumble(p, g, root, y, i, ang, L, n=3, h0=0.085):
    """loose cubes drifting off the tip of feather i of feather_wing (angle ang, length L): n cubes past the tip, each
    smaller and turned further, a little off the line, each still touching the one before (nothing floats free). They
    go into the sculpt g, in the feather's own plate frame (i cubes behind the top feather, one cube back per stud out)"""
    q = p.pitch
    d, h = L - 0.03, h0
    for k in range(n):
        x, z = polar(root, ang, d)
        off = 0.045 if k % 2 == 0 else -0.045
        a = math.radians(ang)
        x, z = x - off * math.sin(a), z + off * math.cos(a)
        yy = y + i * q + math.floor(x / (4 * q) + 1e-6) * q + 1.5 * q
        g.box((x, yy, z), (h, h, h), "A", rot=(0, 25 * (k + 1), 0))
        hn = h * 0.78
        d += h + hn - 0.6 * q
        h = hn


# ------------------------------------------------------------------------------------------------ Epic

@species
def LureAngler():
    """A round burnt-orange anglerfish swimming in the air: one fat ball of a fish with big eyes high on its face, a
    huge underbite whose jaw juts out past the lip with a row of pointed teeth standing up, a plum mouth, a lure rod
    arching from its brow over the mouth with a tiny glowing gold star on the end, fan fins and a short fan tail."""
    A = SPEC["LureAngler"][5]
    p = chunk_pet("LureAngler", grow=1.0, P2=(204, 94, 42), belly=(255, 198, 150), fin=(255, 172, 112),
                  tooth=(255, 250, 236), rod=(170, 78, 40), mouth=(60, 34, 60))
    v = sculpt(p, p.part("Body", motion="swim"), studs="ts")
    v.box((0, 0.02, 1.16), (0.74, 0.7, 0.62), "P", rnd=0.46, stud=True)                     # the round fish
    v.box((0, 0.72, 1.18), (0.46, 0.3, 0.42), "P", rnd=0.2, stud=True)                      # narrowing to the tail
    v.cut(s_box((0, -0.5, 0.64), (1, 0.44, 0.28)))                                           # the jaw takes the lower front
    v.paint(s_fn((-2, -2, 0), (2, 2, 0.9), lambda X, Y, Z: Z < 0.9), "belly")
    v.paint(s_fn((-2, -2, 1.56), (2, 2, 2.2), lambda X, Y, Z: Z > 1.6), "P2")                 # darker back
    v.stamp(["S.....S...", "..........", "....S....S", "S.........", "......S..."], 0, 0.4, pal={"S": "S"}, side="top")
    face(p, 0.38, 1.4, EYE, blush="blush", parent="Body")
    v.paint(s_box((0, -0.68, 0.96), (0.62, 0.08, 0.05)), "S")                                # the open mouth over the jaw
    j = sculpt(p, p.part("Jaw", motion="snap", pivot=(0, -0.06, 0.78)), studs="ts")
    j.box((0, -0.5, 0.68), (0.74, 0.46, 0.24), "P", rnd=0.18, stud=True)                     # the underbite juts out
    j.paint(s_fn((-2, -2, 0), (2, 2, 0.62), lambda X, Y, Z: Z < 0.6), "belly")
    j.paint(s_box((0, -0.84, 0.92), (0.6, 0.14, 0.04)), "S")                                  # inside of the lower lip
    F = sculpt(p, p.face("Jaw"))
    for x, hh in ((-0.5, 0.12), (-0.17, 0.09), (0.17, 0.09), (0.5, 0.12)):                  # big teeth standing up
        F.box((x, -0.85, 0.92 + hh), (0.075, 0.06, hh), "tooth", taper=(0.3, 0.3))
    BF = sculpt(p, p.face("Body"))
    for x in (-0.34, 0.0, 0.34):                                                              # little upper teeth
        BF.box((x, -0.71, 0.97), (0.05, 0.04, 0.06), "tooth", taper=(0.3, 0.3), rot=(180, 0, 0))
    L = sculpt(p, p.part("Lure", motion="sway", pivot=(0, -0.12, 1.7)))
    chain(L, [(0, -0.12, 1.66), (0, -0.2, 2.12), (0, -0.5, 2.36), (0, -0.88, 2.32), (0, -1.12, 2.08)],
          [0.08, 0.07, 0.06, 0.055, 0.05], "rod")                                             # the rod arches forward
    sc = (0, -1.14, 1.88)
    G = p.glowp("Lure", A)
    for ax in ("y", "x"):                                                                     # the tiny gold star
        G.prism(star_pts(5, 0.2, 0.09), 0.1, sc, pal="A", axis=ax)
    for s in p.sides():
        nm = side_name(s, "Fin")
        f = sculpt(p, p.part(nm, motion="flap", pivot=(0.72, 0.14, 0.98)))
        with p.at((0.72, 0.14, 0.98), (0, 0, -26)):
            fan = s_slab([(-0.04, 0.1), (0.18, -0.14), (0.5, -0.22), (0.64, 0.02), (0.5, 0.24), (0.18, 0.22)], 0.0, 0.06)
            f.add(fan, "fin")
            for k in (0.3, 0.5):
                f.paint(s_all(fan, s_box((0.06, k, 0), (0.2, 0.035, 0.4))), "S")
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.96, 1.18)), studs="ts")
    t.box((0, 1.04, 1.18), (0.22, 0.12, 0.24), "P", rnd=0.08)
    up = s_slab([(1.0, 1.14), (1.0, 1.32), (1.46, 1.74), (1.64, 1.62), (1.5, 1.22)], 0, 0.07)
    dn = s_slab([(1.0, 1.04), (1.0, 1.22), (1.5, 1.14), (1.64, 0.74), (1.46, 0.62)], 0, 0.07)
    t.add(up, "fin").add(dn, "fin")
    t.paint(s_fn((-1, 1.4, -1), (1, 2, 3), lambda X, Y, Z: Y > 1.44), "P2", only="fin")       # darker fin edge
    return p


@species
def GravitonHippo():
    """A moon-grey hippo calf, a fat barrel on four stumpy legs: a wide head with a huge round muzzle, a pink mouth
    with two little teeth, nostrils on top, tiny round ears and a stub tail. It is so heavy that a glowing gold ring
    circles its belly, carrying two small cratered moons round it."""
    A = SPEC["GravitonHippo"][5]
    p = chunk_pet("GravitonHippo", grow=1.0, P2=(146, 156, 190), belly=(208, 214, 232), nose=(90, 84, 116),
                  tooth=(255, 255, 255), inner=(255, 170, 196), moon=(244, 246, 255), pit=(168, 174, 200),
                  mouth=(196, 96, 132))
    v = torso(p, (0, 0.22, 0.92), (0.6, 0.68, 0.48), belly="belly", rnd=0.32, fat=1)
    legs(p, x=0.36, yf=-0.2, yh=0.62, top=0.52, r=0.2, foot="P2", foot_h=0.12, knee=False)
    h = head(p, (0, -0.66, 1.52), (0.56, 0.44, 0.46), rnd=0.28, cheeks=1, pivot=(0, -0.4, 1.24))
    face(p, 0.3, 1.74, EYE, blush="blush")
    h.box((0, -1.1, 1.28), (0.5, 0.26, 0.26), "P", rnd=0.18, stud=True)                     # the big muzzle
    h.paint(s_fn((-1, -2, 0.9), (1, -0.8, 1.16), lambda X, Y, Z: Z < 1.13), "S")              # the pink mouth
    h.stamp(["mmmmmmmmmmmmmm"], 0, 1.16, pal={"m": "mouth"})
    F = sculpt(p, p.face("Head"))
    for x in (-0.28, 0.28):
        F.box((x, -1.38, 1.1), (0.05, 0.04, 0.06), "tooth", taper=(0.5, 0.5))                 # two little teeth
    for s in p.sides():
        h.box((0.22, -1.2, 1.54), (0.07, 0.06, 0.04), "nose", rnd=0.02)                       # nostrils on top
        e = sculpt(p, p.part(side_name(s, "Ear"), parent="Head", motion="twitch", pivot=(0.42, -0.5, 1.92)))
        e.box((0.44, -0.5, 2.02), (0.1, 0.07, 0.09), "P", rnd=0.04)
        e.paint(s_box((0.44, -0.58, 2.02), (0.06, 0.03, 0.06)), "inner")
    t = sculpt(p, p.part("Tail", motion="wag", pivot=(0, 0.88, 1.2)))
    t.cap((0, 0.88, 1.2), (0, 1.0, 1.08), 0.07, 0.05, "P")
    t.box((0, 1.02, 1.02), (0.06, 0.045, 0.07), "P2")
    C = (0, 0.22, 0.76)
    r = sculpt(p, p.part("Ring", motion="spin", pivot=C))
    RG = glow(p, "Ring", A)
    RG.add(s_torus(C, 1.0, 0.055, 0.045), "A")                                                # the gravity ring
    for a in (25, 205):                                                                       # two small moons on it
        m = (math.cos(math.radians(a)), C[1] + math.sin(math.radians(a)), C[2])
        r.ell(m, 0.2, "moon")
        RG.cut(s_ell(m, 0.21))
        for d in ((0.07, 0.08), (-0.08, -0.03), (0.02, -0.1)):
            r.paint(s_ell((m[0] + d[0], m[1], m[2] + d[1]), (0.055, 0.4, 0.055)), "pit")        # craters
    turns(p, "Ring")
    return p


# ------------------------------------------------------------------------------------------------ Legendary

@species
def VortexOctopus():
    """A violet octopus with a big round head and a happy face. Its eight arms lie flat round it and curl out in one
    spiral disc like a galaxy, lighter towards the tips, pink underneath, with glowing pale-gold star dots on top."""
    A = SPEC["VortexOctopus"][5]
    p = chunk_pet("VortexOctopus", grow=1.0, P2=(96, 54, 196), P3=(166, 128, 250), mouth=(70, 30, 110),
                  blush=(255, 140, 220))
    v = sculpt(p, p.part("Body", motion="hover"), studs="ts")
    v.box((0, 0.04, 1.34), (0.7, 0.66, 0.7), "P", rnd=0.5, stud=True)                       # the big round head
    v.box((0, 0.04, 0.6), (0.5, 0.46, 0.14), "P2", rnd=0.1)                                   # where the arms start
    face(p, 0.32, 1.22, EYE, blush="blush", parent="Body")
    v.stamp(["m....m", ".mmmm."], 0, 0.96, pal={"m": "mouth"})
    BG = glow(p, "Body", A)
    for x, y in ((0.24, 0.22), (-0.28, 0.0), (0.02, 0.36)):                                  # star dots on the head
        v.stamp(STAR, x, y, pal={"G": "A"}, into=BG, side="top")
    for k in range(8):
        a0 = 22.5 + 45 * k
        pts, rads = [], []
        for i in range(10):
            t = min(i / 8, 1.0)
            r = 0.34 + 0.98 * t - (0.06 if i == 9 else 0)
            a = math.radians(a0 + 125 * t + (24 if i == 9 else 0))
            pts.append((r * math.cos(a), 0.04 + r * math.sin(a), 0.4 + (0.12 if i == 9 else 0.04 if i == 8 else 0)))
            rads.append(max(0.19 - 0.11 * t, 0.07))
        nm = "Tentacle%d" % (k + 1)
        T = sculpt(p, p.part(nm, motion="wave", pivot=pts[0]), studs="ts")
        chain(T, pts, rads, "P", flat=(1, 1, 0.82))
        T.paint(s_fn((-2, -2, -1), (2, 2, 3), lambda X, Y, Z: X * X + (Y - 0.04) ** 2 > 0.8 ** 2), "P3")   # lighter outside
        T.paint(s_fn((-2, -2, -1), (2, 2, 0.37), lambda X, Y, Z: Z < 0.36), "S")             # pink underneath
        TG = glow(p, nm, A)
        for i in (4, 7):
            T.stamp(STAR, pts[i][0], pts[i][1], pal={"G": "A"}, into=TG, side="top")
    return p


# ------------------------------------------------------------------------------------------------ Mythic

@species
def SingularitySerpent():
    """A pale gold serpent coiled one and a half times round a small black hole, a ball of black with a tilted
    ultraviolet ring of light: darker gold bands down its body, a wide head with glowing ultraviolet ring eyes, a
    wide smile, a dark crown with ultraviolet points (the Mythic mark) and a tail that trails off behind."""
    A = SPEC["SingularitySerpent"][5]
    p = chunk_pet("SingularitySerpent", grow=1.0, P2=(232, 182, 80), void=(14, 10, 24), tongue=(255, 110, 150),
                  mouth=(130, 80, 40))
    v = sculpt(p, p.part("Body", motion="hover"), studs="ts")
    O = (0, 0.12, 1.02)
    v.ell(O, 0.5, "void")                                                                      # the black hole
    N, pts = 30, []
    for i in range(N + 1):                                                                    # 1.5 turns, back to front
        t = i / N
        th = math.radians(90 + 540 * t)
        pts.append((0.62 * math.cos(th), O[1] + 0.62 * math.sin(th), 0.66 + 0.74 * t))
    for k in range(N):
        v.cap(pts[k], pts[k + 1], 0.2, 0.2, "P")
    v.cap(pts[-1], (0, -0.56, 1.88), 0.2, 0.18, "P")                                          # the neck
    for k in range(1, N, 3):
        v.paint(hoop(pts[k], pts[k + 1], 0.5, 0.12, 0.3, 0.035), "P2", only="P")              # darker bands
    G = glow(p, "Body", A)
    with p.at(O, (16, 0, 0)):
        G.add(s_torus((0, 0, 0), 0.86, 0.075, 0.045), "A")                                       # the black hole's ring
    G.g[v.g > 0] = 0                                                                           # the coil covers it
    h = head(p, (0, -0.74, 2.08), (0.44, 0.42, 0.28), rnd=0.2, cheeks=1, pivot=(0, -0.58, 1.86))
    face(p, 0.24, 2.14, RING, glow=A)
    h.stamp(["m......m", ".mmmmmm."], 0, 1.94, pal={"m": "mouth"})
    h.box((0, -0.66, 2.38), (0.3, 0.22, 0.04), "void", rnd=0.02)                                # the crown's band
    HG = sculpt(p, "HeadGlow")
    for x, hh in ((0, 0.13), (0.2, 0.09), (-0.2, 0.09)):                                       # its ultraviolet points
        HG.box((x, -0.7, 2.42 + hh), (0.06, 0.06, hh), "A", taper=(0.3, 0.3))
    tp = [pts[0], (0, 1.06, 0.52), (0, 1.4, 0.46), (0, 1.68, 0.6), (0, 1.82, 0.88)]
    tr = [0.2, 0.17, 0.14, 0.1, 0.07]
    names = ["Tail", "Tail2", "Tail3"]
    for i, nm in enumerate(names):
        t = sculpt(p, p.part(nm, parent="Body" if i == 0 else names[i - 1], motion="swish", pivot=tp[i]), studs="ts")
        last = len(tp) - 1 if nm == "Tail3" else i + 1
        for k in range(i, last):
            t.cap(tp[k], tp[k + 1], tr[k], tr[k + 1], "P")
        t.paint(hoop(tp[i], tp[i + 1], 0.5, 0.05, 0.3, 0.035), "P2", only="P")
    glow(p, "Tail3", A).ell(tp[-1], 0.08, "A")                                                 # glowing tail tip
    return p


# ------------------------------------------------------------------------------------------------ Sacred

@species
def UmbraRaven():
    """A fat blue-black raven chick flying with its wings raised: an ultraviolet sheen on its crown and wings, big gold
    ring eyes, a thick dark beak with a lighter ridge, feathered legs and a fan tail. Its wing tips crumble into loose
    glowing cubes that drift off, and a thin gold halo floats over its head (the Sacred mark)."""
    S_, A = SPEC["UmbraRaven"][4], SPEC["UmbraRaven"][5]
    p = chunk_pet("UmbraRaven", grow=1.0, P2=(58, 50, 94), beak=(62, 58, 82), beak2=(104, 100, 130), leg=(74, 66, 98),
                  talon=(22, 18, 34), blush=(150, 104, 230), eye=(10, 8, 18))
    v = torso(p, (0, 0.12, 0.94), (0.58, 0.56, 0.46), motion="hover")
    v.paint(s_box((0, -0.5, 0.86), (0.42, 0.3, 0.4), rnd=0.14), "P2")                          # the chest
    for s in p.sides():
        bird_leg(p, s, 0.3, 0.06, 0.56, 0.18, "P", "leg", "talon")
    h = head(p, (0, -0.22, 1.84), (0.56, 0.48, 0.42), rnd=0.26, cheeks=0)
    h.paint(s_fn((-1, -2, 2.02), (1, 1, 3), lambda X, Y, Z: Z > 2.06), "S", only="P")         # ultraviolet sheen
    face(p, 0.36, 1.96, RING, glow=A)
    h.box((0, -0.8, 1.72), (0.22, 0.18, 0.17), "beak", rnd=0.06)                               # the thick beak
    h.box((0, -0.98, 1.66), (0.16, 0.12, 0.13), "beak", rnd=0.05)
    h.box((0, -1.1, 1.58), (0.1, 0.07, 0.09), "beak", rnd=0.03)
    h.paint(s_box((0, -0.9, 1.86), (0.08, 0.32, 0.06)), "beak2", only="beak")                  # its ridge
    for s in p.sides():
        nm = side_name(s)
        root = (0.5, 1.22)
        w = sculpt(p, p.part(nm, motion="flap", pivot=(0.5, 0.2, 1.22)), studs="ts")
        WG = glow(p, nm, S_)
        feathers = [(a, L, 0.17, [(1.0, "S"), (0.64, "P")]) for a, L in (
            (56, 1.2), (36, 1.32), (16, 1.24), (-4, 1.02), (-24, 0.78))]
        feather_wing(p, w, root, 0.28, feathers)
        for i, (a, L, _, _) in enumerate(feathers):
            crumble(p, WG, root, 0.28, i, a, L)
        w.add(plate(p, finger(root, polar(root, 46, 0.66), 0.3, 0.24), 0.28 - p.pitch, 8), "P2", stud=True)
        w.add(plate(p, finger(root, polar(root, 46, 0.32), 0.22, 0.18), 0.28 - 2 * p.pitch, 10), "P", stud=True)
    t = sculpt(p, p.part("Tail", motion="fan", pivot=(0, 0.62, 0.78)), studs="ts")
    for a in (-28, 28, 0):
        with p.at((0, 0.58, 0.78), (-10, 0, a)):
            t.box((0, 0.24, 0), (0.15, 0.3, 0.09), "P", rnd=0.05)
            t.paint(s_box((0, 0.46, 0), (0.2, 0.1, 0.12)), "S")
    halo(p, (0, -0.22, 2.5), r=0.36)
    return p


# ------------------------------------------------------------------------------------------------ Divine

@species
def QuasarPangolin():
    """A cobalt pangolin under rows of overlapping scale plates whose back edges glow white-gold, a small pale-blue face
    with a pointed snout and big eyes, four stumpy clawed legs and a thick plated tail curled up over its back with a
    beam of light shining from its tip. Small wings of light and a gold halo (the Divine mark)."""
    A = SPEC["QuasarPangolin"][5]
    LIGHT = (214, 232, 255)
    p = chunk_pet("QuasarPangolin", grow=1.0, P2=(40, 56, 156), nose=(40, 40, 84), claw=(236, 240, 255),
                  mouth=(60, 70, 140))
    q = p.pitch
    v = torso(p, (0, 0.2, 0.8), (0.5, 0.6, 0.38), "S", fat=0, rnd=0.26)                       # pale skin under the coat
    sc, sr, y0, row = (0, 0.22, 0.88), (0.66, 0.82, 0.62), -0.62, 0.34

    def coat(X, Y, Z, d=0.0):
        f = (Y - y0) / row
        k = 0.88 + 0.15 * (f - np.floor(f))                                                    # each row stands out at its back
        return (((X - sc[0]) / (sr[0] * k - d)) ** 2 + ((Y - sc[1]) / (sr[1] - d)) ** 2
                + ((Z - sc[2]) / (sr[2] * k - d)) ** 2 <= 1) & (Z >= 0.62)

    def tile(X, Y, Z):
        """(place along the row 0..1, place across the plate -1..1): plates 0.52 wide round the coat, every other row
        set over by half a plate"""
        n = np.floor((Y - y0) / row)
        u = (Y - y0) / row - n
        c = np.arctan2(X, Z - sc[2]) * 0.62 + 0.26 * (n % 2)
        return u, (c % 0.52) / 0.26 - 1
    box_ = ((-0.8, -0.7, 0.6), (0.8, 1.1, 1.6))
    v.add(s_fn(*box_, coat), "P", stud=True)
    v.paint(s_fn(*box_, lambda X, Y, Z: coat(X, Y, Z) & (np.abs(tile(X, Y, Z)[1]) > 0.9)), "P2", only="P")   # plate seams
    v.paint(s_box((0, 0.22, 0.65), (1, 1, 0.035)), "P2", only="P")                             # dark hem

    def rim(X, Y, Z):
        u, w = tile(X, Y, Z)
        return coat(X, Y, Z) & ~coat(X, Y, Z, 1.6 * q) & (u > 0.7 + 0.24 * w * w) & (np.abs(w) < 0.9) & (Z > 0.74)
    move(v, glow(p, "Body", A), s_fn(*box_, rim), "A")                                         # glowing scale tips
    legs(p, x=0.34, yf=-0.2, yh=0.6, top=0.5, r=0.17, foot="S", foot_h=0.12, knee=False)
    h = head(p, (0, -0.7, 1.0), (0.42, 0.36, 0.34), "S", rnd=0.24, cheeks=1, pivot=(0, -0.42, 0.88))
    face(p, 0.24, 1.04, EYE, blush="blush")
    h.cap((0, -1.0, 0.92), (0, -1.28, 0.86), 0.18, 0.12, "S")                                  # pointed snout
    h.box((0, -1.38, 0.88), (0.08, 0.05, 0.06), "nose", rnd=0.03)
    h.stamp(["m..m", ".mm."], 0, 0.78, pal={"m": "mouth"})
    h.box((0, -0.62, 1.34), (0.34, 0.3, 0.06), "P", rnd=0.05, stud=True)                      # scale cap on the head
    glow(p, "Head", A).box((0, -0.9, 1.34), (0.26, 0.03, 0.05), "A")
    tp = [(0, 0.94, 0.92), (0, 1.28, 0.9), (0, 1.5, 1.1), (0, 1.56, 1.42), (0, 1.48, 1.66)]
    tr = [0.3, 0.27, 0.23, 0.19, 0.15]
    t = sculpt(p, p.part("Tail", motion="wag", pivot=tp[0]), studs="ts")
    chain(t, tp, tr, "P")
    TG = glow(p, "Tail", A)
    for k in range(len(tp) - 1):
        r = (tr[k] + tr[k + 1]) / 2
        move(t, TG, hoop(tp[k], tp[k + 1], 0.8, r - 1.2 * q, r + 0.1, 0.025), "A")            # glowing plate edges
    TG.cap(tp[-1], (0, 1.46, 2.22), 0.05, 0.1, "A")                                            # the quasar beam
    light_wings(p, (0.28, 0.2, 1.3), [((0.64, 0.6, 1.84), 0.13), ((0.8, 0.62, 1.52), 0.11), ((0.6, 0.78, 1.38), 0.09)],
                LIGHT, spar="P2")
    halo(p, (0, -0.64, 1.66), r=0.3)
    return p


# ------------------------------------------------------------------------------------------------ Celestial

@species
def SpiralNautilus():
    """A nautilus swimming in the air: a big round pearl shell banded with orange stripes, its seam spiralling in to a
    glowing spiral galaxy on each side, star dots joined by lines on the shell (the Celestial mark), a pearl face with
    big eyes under a striped hood in the shell's mouth, short tentacles under its chin and one star circling over it."""
    STAR_ = (255, 236, 160)
    A = SPEC["SpiralNautilus"][5]
    p = chunk_pet("SpiralNautilus", grow=1.0, P2=(222, 120, 70), hood=(206, 104, 66), tent=(255, 214, 196),
                  seam=(176, 82, 52), mouth=(150, 70, 60))
    v = sculpt(p, p.part("Body", motion="swim"), studs="ts")
    O, R = (0, 0.32, 1.32), 0.92
    v.add(s_ell(O, (0.58, R, R)), "S", stud=True)                                              # the pearl shell
    for s in (1, -1):
        v.cut(s_ell((s * 0.62, O[1], O[2]), (0.12, 0.22, 0.22)))                               # the hollow at its middle
    v.cut(s_ell((0, -0.44, 0.84), (0.5, 0.44, 0.44)))                                          # its mouth, for the face

    def polar_yz(Y, Z):
        return np.sqrt((Y - O[1]) ** 2 + (Z - O[2]) ** 2), np.arctan2(Z - O[2], Y - O[1])
    ap = math.atan2(-0.5, -0.8)                                                                # toward the shell's mouth

    def stripes(X, Y, Z):
        rr, ph = polar_yz(Y, Z)
        far = np.abs((ph - ap + math.pi) % (2 * math.pi) - math.pi) > math.radians(55)
        return far & (np.sin(9 * ph + 4 * rr) > -0.15) & (rr > 0.34)
    v.paint(s_fn((-1, -1, 0), (1, 1.4, 2.4), stripes), "P", only="S")                          # orange stripes

    def seam(X, Y, Z):
        rr, ph = polar_yz(Y, Z)
        u = (rr - 0.12) / 0.26 - ph / (2 * math.pi)
        return (np.abs(u - np.round(u)) < 0.1) & (rr < 0.86) & (rr > 0.2) & (np.abs(X) > 0.3)
    v.paint(s_fn((-1, -1, 0), (1, 1.4, 2.4), seam), "seam")                                    # the spiral seam
    G = glow(p, "Body", A)

    def galaxy(X, Y, Z):
        rr, ph = polar_yz(Y, Z)
        u = 2 * ph / (2 * math.pi) - rr / 0.16
        return (rr < 0.3) & ((np.abs(u - np.round(u)) < 0.18) | (rr < 0.07)) & (np.abs(X) > 0.38)
    move(v, G, s_fn((-1, -1, 0), (1, 1.4, 2.4), galaxy), "A")                                  # the spiral galaxy
    constellation(v, G, [(0, 5), (5, 0), (11, 0), (14, 3)], 0.42, 1.84, "sides", big=(1,))
    h = head(p, (0, -0.6, 0.9), (0.44, 0.34, 0.34), "S", rnd=0.24, cheeks=1, pivot=(0, -0.3, 0.9))
    face(p, 0.24, 0.96, EYE, blush="blush")
    h.stamp(["m..m", ".mm."], 0, 0.72, pal={"m": "mouth"})
    h.box((0, -0.52, 1.26), (0.4, 0.34, 0.09), "hood", rnd=0.06, stud=True)                   # the hood
    for x in (-0.24, 0.0, 0.24):
        h.paint(s_box((x, -0.6, 1.3), (0.05, 0.4, 0.2)), "S", only="hood")
    xs = (-0.3, -0.18, -0.06, 0.06, 0.18, 0.3)
    for k, x in enumerate(xs):
        nm = "Tentacle%d" % (k + 1)
        a = (x, -0.72 + 0.12 * abs(x), 0.64)
        T = sculpt(p, p.part(nm, parent="Head", motion="wave", pivot=a))
        chain(T, [a, (1.25 * x, -0.8 + 0.1 * abs(x), 0.4), (1.35 * x, -0.92 + 0.1 * abs(x), 0.32)], [0.075, 0.065, 0.055], "tent")
        T.paint(s_ell((1.35 * x, -0.92 + 0.1 * abs(x), 0.32), 0.07), "P")
    orbit_star(p, (0, O[1], 2.42), 0.56, STAR_, r=0.18)
    return p


# ------------------------------------------------------------------------------------------------ Secret

@species
def VoidKitsune():
    """The Secret of the event horizon: a white fox with nine fat tails spread in a fan behind it, each tail ending in
    an ultraviolet flame with a gold star in it, ultraviolet socks, ear tips and a flame mark on its brow, and a small
    black orb with a turning gold ring floating in front of the fan."""
    S_, A = SPEC["VoidKitsune"][4], SPEC["VoidKitsune"][5]
    p = chunk_pet("VoidKitsune", grow=1.0, P2=(224, 216, 246), inner=(255, 186, 220), nose=(70, 44, 110),
                  mouth=(110, 70, 160), orb=(18, 14, 30))
    v = torso(p, (0, 0.2, 0.96), (0.46, 0.62, 0.38), belly="P2", rnd=0.26, fat=1)
    legs(p, x=0.3, yf=-0.22, yh=0.62, top=0.62, r=0.17, foot="S", foot_h=0.13)
    h = head(p, (0, -0.64, 1.58), (0.52, 0.42, 0.4), rnd=0.26, cheeks=1, pivot=(0, -0.38, 1.32))
    face(p, 0.32, 1.68, EYE, blush="blush")
    h.box((0, -1.12, 1.4), (0.2, 0.16, 0.14), "P2", rnd=0.07, taper=(0.8, 1.0))               # fox snout
    h.box((0, -1.28, 1.5), (0.08, 0.05, 0.05), "nose", rnd=0.02)
    h.stamp(["m..m", ".mm."], 0, 1.3, pal={"m": "mouth"})
    h.stamp(FLAME, 0, 1.92, pal={"G": "S"}, into=glow(p, "Head", S_), grow=1)                  # flame mark on the brow
    for s in p.sides():
        e = ear(p, s, (0.32, -0.58, 2.08), (0.17, 0.1, 0.28), "P", "inner", tilt=12, taper=0.3, motion="twitch")
        e.paint(s_box((0.36, -0.58, 2.3), (0.22, 0.16, 0.08), rot=(0, 12, 0)), "S")            # ultraviolet ear tips
    root = (0, 0.84, 1.1)
    for nm, angs in (("TailR", (-80, -60, -40)), ("Tail", (-20, 0, 20)), ("TailL", (40, 60, 80))):
        t = sculpt(p, p.part(nm, motion="swish", pivot=root), studs="ts")
        TG, TS = glow(p, nm, S_), glow(p, nm, A, "2")
        for a in angs:
            sx, cz = math.sin(math.radians(a)), math.cos(math.radians(a))
            dy = 0.08 * (round(a / 20) % 2)                                                    # every other tail a step back
            p1 = (0.1 * sx, root[1] + 0.22, root[2] + 0.18)
            p2 = (0.66 * sx, root[1] + 0.36 + dy, root[2] + 0.18 + 0.66 * cz)
            p3 = (1.18 * sx, root[1] + 0.42 + dy, root[2] + 0.18 + 1.18 * cz)
            tip = (1.5 * sx, root[1] + 0.44 + dy, root[2] + 0.18 + 1.5 * cz)
            chain(t, [root, p1, p2, p3], [0.13, 0.14, 0.17, 0.14], "P")
            move(t, TG, s_ell(p3, 0.17), "S")                                                  # the flame tip
            TG.cap(p3, tip, 0.14, 0.04, "S")
            sc = (1.26 * sx, root[1] + 0.42 + dy, root[2] + 0.18 + 1.26 * cz)
            move(TG, TS, s_box(sc, (0.07, 0.3, 0.07), rot=(0, 45 - a, 0)), "A")              # a star in the flame
    c = (0, 0.7, 2.62)
    C = sculpt(p, p.part("Core", motion="spin", pivot=c))
    C.ell(c, 0.15, "orb")                                                                      # the black orb
    glow(p, "Core", A).add(s_torus(c, 0.28, 0.04, 0.03), "A")                                 # its gold ring
    turns(p, "Core")
    return p
