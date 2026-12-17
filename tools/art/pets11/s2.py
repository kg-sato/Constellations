"""Section 2, Rainbow Cloudlands (Day 17 wave 1, fat and cute; see tools/art/chunk.py): GumdropFrog, SherbetMacaw,
KaleidoChameleon, SpectrumGlider. Candy and sherbet pastels; the glowing pieces are prism crystals, stained glass and
ribbons of light."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chunk import *          # noqa: F401,F403,E402
from walkers import legs          # noqa: E402
from winged import side_name, folded_wing, bird_leg          # noqa: E402
from round import EYE_L, glow, s_slab, s_torus, turns          # noqa: E402

SUGAR = ["AA.....AA..",
         "AA.....AA..",
         "...........",
         "....AA....A",
         "....AA....A",
         "AA.........",
         "AA.....AA..",
         ".......AA.."]


def prism(g, c, w, h, lean=(0, 0), pal="S"):
    """a four-sided prism crystal standing on c, half width w, height h, leaning by (deg about x, deg about y)"""
    with g.pet.at(c, (lean[0], lean[1], 45)):
        g.add(s_box((0, 0, h / 2), (w, w, h / 2), taper=(0.2, 0.2)), pal)


@species
def GumdropFrog():
    """A mint jelly frog crouched on big flat back feet: eyes on top of its head, a smile as wide as its body, a pink
    belly and lemon sugar spots."""
    p = chunk_pet("GumdropFrog", grow=1.0, P2=(92, 206, 156), mouth=(36, 96, 72), tongue=(255, 120, 150))
    q = p.pitch
    v = torso(p, (0, 0.2, 0.6), (0.62, 0.6, 0.42), belly="S", rnd=0.34, fat=1)
    for s in p.sides():
        v.box((0.54, 0.4, 0.46), (0.24, 0.4, 0.34), "P", rnd=0.2, stud=True)                  # haunch
        post_leg(p, s, "F", 0.34, -0.32, 0.36, 0.15, foot="P2", knee=False)
        L = post_leg(p, s, "H", 0.58, 0.44, 0.2, 0.16, knee=False, toes=False)
        L.box((0.6, 0.12, 0.09), (0.22, 0.48, 0.09), "P2", rnd=0.04)                          # big flat back foot
        for dx in (-0.09, 0.09):
            L.cut(s_box((0.6 + dx, -0.38, 0.06), (0.028, 0.08, 0.08)))
    v.stamp(SUGAR, 0, 0.36, pal={"A": "A"}, side="top")
    v.stamp_sides(SUGAR, 0.3, 0.62, pal={"A": "A"})
    h = head(p, (0, -0.3, 1.16), (0.68, 0.5, 0.42), cheeks=1)
    h.paint(s_box((0, -0.5, 0.84), (0.6, 0.4, 0.1)), "S")                                     # pink chin
    for s in p.sides():
        h.box((0.38, -0.5, 1.74), (0.25, 0.25, 0.25), "P", rnd=0.13)                          # eye turret on top
    face(p, 0.38, 1.8, EYE, blush="blush")
    h.stamp(["m......................m",
             ".mmmmmmmmmmmmmmmmmmmmmm.",
             "........tttttt.........."], 0, 1.06, pal={"m": "mouth", "t": "tongue"})        # a smile as wide as the body
    h.stamp(["n....n"], 0, 1.3, pal={"n": "mouth"})
    h.stamp(SUGAR[:5], 0, -0.1, pal={"A": "A"}, side="top")
    return p


@species
def SherbetMacaw():
    """A scarlet macaw: a white face patch, a big hooked ivory beak, an ice-cream-scoop crest, wings banded red, yellow
    and blue with glowing blue tips, and three tail feathers longer than its body."""
    A = SPEC["SherbetMacaw"][5]
    p = chunk_pet("SherbetMacaw", grow=1.0, face=(255, 250, 244), beak=(250, 238, 214), B2=(56, 46, 58), leg=(96, 90, 104),
                  foot=(70, 64, 80), blue=(40, 140, 230), scoop=(255, 176, 204), swirl=(255, 226, 150), drip=(255, 150, 186),
                  sprinkle=(120, 220, 255))
    q = p.pitch
    v = torso(p, (0, 0.1, 0.94), (0.58, 0.56, 0.44), motion="hover")
    for s in p.sides():
        bird_leg(p, s, 0.28, 0.06, 0.56, 0.18, "leg", "foot")
    h = head(p, (0, -0.16, 1.76), (0.6, 0.52, 0.46))
    for s in p.sides():
        h.paint(s_box((0.32, -0.66, 1.78), (0.24, 0.14, 0.24), rnd=0.1), "face")              # white face patch
    face(p, 0.32, 1.82, EYE_BOX, blush="blush")
    h.box((0, -0.8, 1.62), (0.2, 0.18, 0.17), "beak", rnd=0.07)                               # big hooked beak
    h.cap((0, -0.92, 1.66), (0, -1.06, 1.38), 0.13, 0.06, "beak")
    h.box((0, -0.78, 1.4), (0.15, 0.12, 0.08), "B2", rnd=0.04)                                # dark lower beak
    h.ell((0, -0.2, 2.46), (0.34, 0.32, 0.27), "scoop")                                       # the ice-cream scoop
    h.paint(s_box((0, -0.2, 2.56), (0.4, 0.4, 0.05)), "swirl", only="scoop")
    for a in range(0, 360, 45):                                                               # its drippy rim
        r, long_ = math.radians(a), a % 90 == 0
        h.box((0.33 * math.cos(r), -0.2 + 0.31 * math.sin(r), 2.3 - 0.05 * long_), (0.08, 0.08, 0.07 + 0.05 * long_),
              "drip", rnd=0.03)
    for x, y in ((-0.16, -0.3), (0.14, -0.24), (0.02, 0.06), (-0.2, 0.1), (0.2, 0.08)):       # sprinkles
        h.paint(s_box((x, y - 0.2, 2.7), (0.03, 0.05, 0.3)), "sprinkle", only=["scoop", "swirl"])
    for s in p.sides():
        nm = side_name(s)
        w = sculpt(p, p.part(nm, motion="flap", pivot=(0.58, -0.2, 1.16)), studs="ts")
        folded_wing(p, w, glow(p, nm, A), (-0.14, 1.12), 0.58, [(a, L, 0.16, [(1.0, "A"), (0.84, "blue"), (0.52, "S"), (0.3, "blue")])
                                                                for a, L in ((-8, 1.06), (-30, 1.0), (-55, 0.84))],
                    (0.26, 0.2, "P"))
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.6, 0.9)), studs="ts")
    TG = glow(p, "Tail", A)
    for yaw, L, pal in ((-14, 1.2, "blue"), (14, 1.2, "blue"), (0, 1.42, "P")):              # three long tail feathers
        with p.at((0, 0.56, 0.9), (-20, 0, yaw)):
            t.cap((0, 0.0, 0), (0, L, 0), 0.17, 0.12, pal, flat=(1, 1, 0.42))
            if pal == "P":
                t.paint(s_box((0, L - 0.2, 0), (0.2, 0.22, 0.1)), "blue")
            TG.cap((0, L - 0.06, 0), (0, L + 0.04, 0), 0.08, 0.06, "A", flat=(1, 1, 0.42))
    return p


@species
def KaleidoChameleon():
    """A lime chameleon banded in cyan and yellow: a head casque, turret eyes (the right one always looks the other
    way), glowing prism crystals down its back, stumpy gripping legs and a tail curled in a tight spiral."""
    S_, A = SPEC["KaleidoChameleon"][4], SPEC["KaleidoChameleon"][5]
    p = chunk_pet("KaleidoChameleon", grow=1.0, P2=(80, 176, 76), belly=(214, 250, 176), mouth=(40, 96, 40))
    q = p.pitch
    v = torso(p, (0, 0.2, 0.88), (0.5, 0.64, 0.48), belly="belly", rnd=0.3)
    for y, pal in ((-0.24, "S"), (0.06, "A"), (0.36, "S"), (0.64, "A")):                     # bands
        v.paint(s_box((0, y, 0.98), (0.8, 0.07, 0.6)), pal, only="P")
    for s in p.sides():
        for tag, y in (("F", -0.2), ("H", 0.6)):
            post_leg(p, s, tag, 0.36, y, 0.52, 0.16, foot="P2", knee=False)
    G1, G2 = glow(p, "Body", S_), glow(p, "Body", A, "2")
    for k, (y, ht) in enumerate(((-0.34, 0.24), (-0.08, 0.32), (0.2, 0.36), (0.46, 0.3), (0.7, 0.22))):
        prism(G1 if k % 2 == 0 else G2, (0, y, 1.28), 0.12, ht + 0.08, lean=(-12, 0), pal="S" if k % 2 == 0 else "A")
    h = head(p, (0, -0.76, 1.22), (0.54, 0.46, 0.46), cheeks=1)
    h.add(s_slab([(-1.0, 1.6), (-0.3, 1.6), (-0.1, 2.2), (-0.42, 2.16), (-0.9, 1.8)], 0, 0.24), "P")    # head casque
    h.box((0, -0.5, 1.66), (0.3, 0.4, 0.14), "P", rnd=0.12)
    h.paint(s_fn((-1, -2, 1.9), (1, 0.5, 3), lambda X, Y, Z: Z > 1.92 + 0.3 * (Y + 0.4)), "A", only="P")
    for s in p.sides():
        h.ell((0.6, -0.92, 1.44), (0.25, 0.25, 0.25), "P2")                                  # turret eyes
    F = sculpt(p, p.face("Head"), ao=0.0, studs="")
    h.stamp(EYE, 0.62, 1.46, into=F)                                                          # the left eye looks ahead
    h.stamp(EYE, -0.94, 1.48, into=F, side="right", mirror=True)                              # the right one looks out
    h.stamp(["m..........m", ".mmmmmmmmmm."], 0, 1.04, pal={"m": "mouth"})
    for x in (-0.34, 0.34):
        h.stamp(["bbbb", "bbbb"], x, 1.18, pal={"b": "blush"})
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.8, 0.9)), studs="ts")
    C, n = (1.2, 0.68), 30
    th0, th1, r0, r1 = math.radians(141), math.radians(141 - 410), 0.46, 0.1
    pts = [(0, C[0] + (r0 + (r1 - r0) * i / n) * math.cos(th0 + (th1 - th0) * i / n),
            C[1] + (r0 + (r1 - r0) * i / n) * math.sin(th0 + (th1 - th0) * i / n)) for i in range(n + 1)]
    for i in range(n):
        rad = 0.16 - 0.08 * i / n
        t.cap(pts[i], pts[i + 1], rad, rad - 0.08 / n, "S" if i % 6 == 3 else "A" if i % 6 == 0 else "P")
    return p


@species
def SpectrumGlider():
    """The Secret of the Cloudlands: a lilac sugar glider with a dark back stripe and huge eyes. Its glide membranes
    (WingL, WingR) are stained-glass panes from pink to cyan in dark leading, it trails a ribbon tail of light and a small
    star halo turns over its head."""
    S_, A = SPEC["SpectrumGlider"][4], SPEC["SpectrumGlider"][5]
    VIO = (150, 140, 255)
    p = chunk_pet("SpectrumGlider", grow=1.0, stripe=(80, 60, 130), C=(248, 242, 255), lead=(58, 44, 100), V=VIO,
                  inner=(255, 170, 210), nose=(240, 110, 170), paw=(232, 222, 255), gold=(255, 226, 120))
    q = p.pitch
    v = torso(p, (0, 0.16, 0.86), (0.52, 0.56, 0.42), belly="C", rnd=0.3)
    v.paint(s_box((0, 0.16, 1.3), (0.1, 0.8, 0.12)), "stripe")                                 # dark back stripe
    legs(p, x=0.32, yf=-0.16, yh=0.5, top=0.5, r=0.16, foot="paw")
    h = head(p, (0, -0.5, 1.6), (0.62, 0.5, 0.5), rnd=0.32, cheeks=1)
    h.paint(s_box((0, -0.26, 2.1), (0.09, 0.62, 0.08)), "stripe")
    face(p, 0.34, 1.64, EYE_L, blush="blush")
    h.box((0, -1.02, 1.42), (0.08, 0.04, 0.05), "nose", rnd=0.02)
    h.stamp(["m..m..m", ".mm.mm."], 0, 1.3, pal={"m": "mouth"})
    for s in p.sides():                                                                       # round ears
        e = sculpt(p, p.part("EarL" if s > 0 else "EarR", parent="Head", motion="twitch", pivot=(0.46, -0.4, 2.0)))
        e.ell((0.5, -0.4, 2.18), (0.22, 0.09, 0.22), "P")
        e.paint(s_ell((0.5, -0.5, 2.18), (0.14, 0.06, 0.14)), "inner")
    x0, x1, y0, y1, z0, dz = 0.44, 1.24, 0.0, 0.8, 0.96, 1.19                                 # the membrane, 50 deg up
    panes = ((0.71, "S", S_, ""), (0.98, "V", VIO, "2"), (9, "A", A, "3"))
    for s in p.sides():
        nm = side_name(s)
        w = sculpt(p, p.part(nm, motion="flap", pivot=(0.5, 0.2, z0)))

        def mem(X, Y, Z, k=0):
            edge = x1 - 0.12 * np.sin(np.pi * np.clip((Y - y0) / (y1 - y0), 0, 1))
            return (X >= x0) & (X <= edge - k) & (Y >= y0 + k) & (Y <= y1 - k) & (np.abs(Z - z0 - (X - x0) * dz) <= 1.6 * q)
        box = ((x0, y0, z0 - 0.15), (x1 + 0.1, y1, z0 + 1.5))
        w.add(s_fn(*box, mem), "P")                                                           # furry rim
        w.add(s_fn(*box, lambda X, Y, Z: mem(X, Y, Z, 1.6 * q)), "lead")
        for xm, key, rgb, n in reversed(panes):
            w.paint(s_fn(*box, lambda X, Y, Z, xm=xm: mem(X, Y, Z, 1.6 * q) & (X < xm)), key, only=["lead", "S", "V", "A"])
        w.paint(s_fn(*box, lambda X, Y, Z: mem(X, Y, Z, 1.6 * q) & (((X - x0) % 0.18 < 0.9 * q) | ((Y - y0) % 0.27 < 1.2 * q))),
                "lead")                                                                       # the leading
        for xm, key, rgb, n in panes:                                                         # the glass glows
            g = glow(p, nm, rgb, n)
            sl, m = w._raster(s_fn(*box, mem))
            sub = w.g[sl]
            m = m & (sub == w._k(key))
            g.g[sl][m] = g._k(key)
            sub[m] = 0
        for y in (y0 - 0.02, y1 + 0.02):                                                      # paws at its corners
            w.ell((x1 - 0.04, y, z0 + (x1 - x0) * dz), (0.11, 0.1, 0.09), "paw")
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.7, 1.0)))
    t.box((0, 0.82, 1.04), (0.17, 0.16, 0.15), "P", rnd=0.07)                                  # fluffy root
    TG, TG2 = glow(p, "Tail", S_), glow(p, "Tail", A, "2")

    def ribbon(Y0, Y1):
        def fn(X, Y, Z):
            u = (Y - 0.9) / 1.1
            zc = 1.04 + 0.42 * u + 0.12 * np.sin(2 * np.pi * u * 1.4)
            return (Y >= Y0) & (Y < Y1) & (np.abs(X) <= 2 * q) & (np.abs(Z - zc) <= 0.17 - 0.07 * u)
        return s_fn((-0.1, Y0, 0.8), (0.1, Y1, 1.8), fn)
    TG.add(ribbon(0.9, 1.45), "S")                                                            # a ribbon of light
    TG2.add(ribbon(1.45, 2.0), "A")
    c = (0, -0.5, 2.5)
    hl = sculpt(p, p.part("Halo", parent="Head", motion="spin", pivot=c))
    hl.add(s_torus(c, 0.34, 0.045, 0.04), "gold")
    HG = glow(p, "Halo", (255, 255, 255))
    for k in range(5):                                                                        # five little stars
        a = math.radians(90 + 72 * k)
        with p.at((0.34 * math.cos(a), -0.5 + 0.34 * math.sin(a), 2.5), (0, 0, 0)):
            HG.box((0, 0, 0), (0.07, 0.025, 0.07), "C", rot=(0, 45, 0))
            HG.box((0, 0, 0), (0.1, 0.02, 0.03), "C")
            HG.box((0, 0, 0), (0.03, 0.02, 0.1), "C")
    turns(p, "Halo")
    return p
