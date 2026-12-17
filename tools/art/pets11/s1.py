"""Section 1, Breeze Valley (Day 11, fat and cute; see tools/art/chunk.py). Day 17 wave 1 adds CloverLadybug,
BalloonPiglet, ZephyrDragonfly and SunrisePeacock (docs/DAY17_SECTIONS_PETS_DESIGN.md 2.2)."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chunk import *          # noqa: F401,F403,E402
from winged import side_name, folded_wing, finger, bird_leg          # noqa: E402
from round import glow, move, s_dome, turns          # noqa: E402


@species
def SkyChick():
    """Duckling shape: a big square head on a fat egg of a body, a wide flat beak, stub wings, two thick orange feet."""
    p = chunk_pet("SkyChick", beak=(255, 150, 40), foot=(255, 138, 30), P2=(255, 200, 52))
    v = torso(p, (0, 0.1, 0.78), (0.56, 0.6, 0.48), belly="S")
    for s in p.sides():
        L = post_leg(p, s, "", 0.27, 0.04, 0.34, 0.13, "foot", foot=None, knee=False, toes=False)
        L.box((0.27, -0.12, 0.07), (0.19, 0.24, 0.075), "foot", rnd=0.03)
        for dx in (-0.075, 0.075):
            L.cut(s_box((0.27 + dx, -0.34, 0.06), (0.035, 0.07, 0.07)))
    h = head(p, (0, -0.22, 1.66), (0.58, 0.52, 0.48))
    face(p, 0.34, 1.74, EYE, blush="blush")
    h.box((0, -0.8, 1.52), (0.28, 0.17, 0.1), "beak", rnd=0.05)                               # wide flat beak
    h.stamp(["mmmmmm"], 0, 1.5, pal={"m": "foot"})
    h.box((0, -0.18, 2.16), (0.12, 0.16, 0.1), "P2", rnd=0.05)                                # down tuft
    h.box((0, -0.06, 2.26), (0.08, 0.12, 0.07), "P2", rnd=0.04)
    for s in p.sides():
        w = sculpt(p, p.part("WingL" if s > 0 else "WingR", motion="flap", pivot=(0.56, -0.16, 1.02)))
        w.box((0.63, 0.1, 0.86), (0.08, 0.3, 0.24), "P2", rnd=0.06, stud=True)
        w.box((0.63, 0.42, 0.8), (0.075, 0.1, 0.14), "P2", rnd=0.05)
    t = sculpt(p, p.part("Tail", motion="wag", pivot=(0, 0.66, 1.06)))
    t.box((0, 0.74, 1.1), (0.2, 0.13, 0.13), "P2", rnd=0.06)
    t.box((0, 0.86, 1.2), (0.13, 0.09, 0.09), "P2", rnd=0.04)
    return p


@species
def CloudPuppy():
    """A fat samoyed puppy: block head as wide as the body, pale blue muzzle and paws, floppy ears, curled plume tail, the
    sky-blue cloud collar with its gem."""
    p = chunk_pet("CloudPuppy", S2=(150, 200, 246), inner=(255, 190, 200), pad=(196, 222, 250), M=(226, 238, 255))
    v = torso(p, (0, 0.18, 0.84), (0.56, 0.6, 0.46))
    for s in p.sides():
        post_leg(p, s, "F", 0.36, -0.14, 0.52, 0.22, foot="pad")
        post_leg(p, s, "H", 0.36, 0.52, 0.52, 0.22, foot="pad")
    for i in range(14):                                                                      # fluffy cloud collar
        a = 2 * 3.14159 * i / 14
        import math
        v.ell((0.5 * math.cos(a), -0.36, 1.0 + 0.36 * math.sin(a)), (0.15, 0.13, 0.15), "S2")
    p.glowp("Body", (120, 200, 255)).blk((0.17, 0.1, 0.17), (0, -0.56, 0.72), rot=(0, 45, 0), pal="A")
    h = head(p, (0, -0.56, 1.52), (0.6, 0.48, 0.48))
    face(p, 0.35, 1.64, blush="blush")
    muzzle(h, (0, -1.08, 1.34), (0.27, 0.15, 0.17), "M")
    for s in p.sides():
        e = sculpt(p, p.part("EarL" if s > 0 else "EarR", parent="Head", motion="flop", pivot=(0.46, -0.5, 1.92)))
        e.cap((0.38, -0.5, 1.92), (0.5, -0.5, 2.2), 0.24, 0.1, "P", flat=(1, 0.6, 1))
        e.paint(s_box((0.45, -0.66, 2.04), (0.09, 0.09, 0.13), rnd=0.03), "inner")
    t = sculpt(p, p.part("Tail", motion="wag", pivot=(0, 0.74, 1.1)))
    t.box((0, 0.9, 1.26), (0.2, 0.16, 0.24), "P", rnd=0.1, stud=True)
    t.box((0, 0.76, 1.5), (0.19, 0.2, 0.15), "S2", rnd=0.09)
    return p


# ------------------------------------------------------------------------------------------------ Day 17 wave 1

@species
def CloverLadybug():
    """A fat red ladybug: a half-dome shell split into two raised wing cases with black spots, a black head with a pale
    face, big eyes and ball antennae, six stubby legs under it, clear buzzing wings and a four-leaf clover on a stalk."""
    p = chunk_pet("CloverLadybug", grow=1.0, face=(255, 244, 232), glass=(206, 234, 255), vein=(150, 196, 236),
                  stalk=(64, 160, 50), A2=(80, 190, 50))
    q = p.pitch
    v = sculpt(p, p.part("Body", motion="hover"), studs="ts")
    v.box((0, 0.1, 0.5), (0.62, 0.68, 0.22), "S", rnd=0.16)                                  # dark underside
    for s in p.sides():
        with p.at((0.34, 0.1, 0.5), (6, 5, 0)):                                               # a wing case, its back raised
            v.add(s_dome((0, 0, 0.36), (0.4, 0.76, 0.56), 0.0), "P", stud=True)
    v.paint(s_box((0, 0.1, 1.2), (0.9 * q, 0.9, 0.6)), "S")                                   # the split down the middle
    v.cut(s_box((0, 0.86, 1.1), (0.1, 0.24, 0.5)))                                            # its V at the back
    for s in p.sides():
        for x, y, r in ((0.3, -0.3, 0.15), (0.48, 0.2, 0.16), (0.22, 0.56, 0.13)):          # spots on top
            v.paint(s_cyl((x, y, 1.2), r, 1.4), "S", only="P")
        for y, z in ((-0.2, 0.74), (0.38, 0.8)):                                              # and on the flanks
            v.paint(s_ell((0.76, y, z), (0.14, 0.15, 0.15)), "S", only="P")
        for y in (-0.36, 0.1, 0.52):                                                          # six stubby legs
            v.box((0.5, y, 0.2), (0.08, 0.08, 0.2), "S", rnd=0.03, rot=(0, -15, 0))
            v.box((0.56, y - 0.03, 0.05), (0.1, 0.12, 0.05), "S", rnd=0.02)
    h = head(p, (0, -0.78, 0.92), (0.58, 0.42, 0.48), "S", cheeks=0)
    h.paint(s_box((0, -1.2, 0.9), (0.5, 0.08, 0.4), rnd=0.14), "face")                        # pale face
    face(p, 0.28, 0.98, EYE, blush="blush")
    h.stamp(["m....m", ".mmmm."], 0, 0.68, pal={"m": "mouth"})
    for s in p.sides():                                                                       # ball antennae
        e = sculpt(p, p.part("EarL" if s > 0 else "EarR", parent="Head", motion="twitch", pivot=(0.22, -0.9, 1.34)))
        e.cap((0.22, -0.9, 1.32), (0.36, -1.04, 1.7), 0.05, 0.045, "S")
        e.ell((0.38, -1.06, 1.78), (0.1, 0.1, 0.1), "P")
    for s in p.sides():                                                                       # clear wings: fore and hind
        w = sculpt(p, p.part(side_name(s), motion="flap", pivot=(0.5, 0.28, 1.1)))
        for c, r, rot in (((1.0, 0.04, 1.24), (0.6, 0.26, 0.055), (0, -26, -22)),
                          ((0.92, 0.5, 1.1), (0.5, 0.22, 0.055), (0, -16, 20))):
            w.ell(c, r, "glass", rot=rot)
            w.paint(s_ell(c, (r[0] * 0.92, 0.035, 0.2), rot=rot), "vein")
    c = sculpt(p, p.part("Clover", motion="sway", pivot=(0, 0.3, 1.4)))
    c.cap((0, 0.3, 1.34), (0, 0.36, 1.92), 0.05, 0.045, "stalk")
    for k in range(4):                                                                        # four heart leaves
        with p.at((0, 0.36, 1.94), (0, 0, 45 + 90 * k)):
            c.ell((0.12, 0, 0.04), (0.13, 0.09, 0.05), "A", rot=(0, -40, 0))
            for dy in (-0.09, 0.09):
                c.ell((0.28, dy, 0.16), (0.15, 0.13, 0.05), "A", rot=(0, -40, 0))
            c.paint(s_box((0.2, 0, 0.1), (0.2, 0.025, 0.1), rot=(0, -40, 0)), "A2")
    return p


@species
def BalloonPiglet():
    """A round pink piglet lifted by three balloons whose strings are tied round its belly with a blue ribbon: a flat
    snout, floppy ears, tiny white feather wings, a curly tail and four dangling trotters."""
    p = chunk_pet("BalloonPiglet", grow=1.0, P2=(240, 128, 160), hoof=(190, 92, 116), nose=(214, 96, 128),
                  snout=(255, 200, 214), b2=(196, 168, 255), b3=(140, 230, 196), string=(250, 250, 255), mouth=(150, 56, 86),
                  inner=(255, 136, 170), A2=(50, 150, 230))
    q = p.pitch
    v = torso(p, (0, 0.14, 0.82), (0.56, 0.58, 0.46), rnd=0.3)
    for s in p.sides():
        for tag, y in (("F", -0.2), ("H", 0.48)):
            L = post_leg(p, s, tag, 0.32, y, 0.52, 0.15, foot="hoof", knee=False, toes=False, foot_h=0.14)
            L.cut(s_box((0.32, y - 0.17, 0.07), (0.02, 0.06, 0.08)))                         # cloven trotter
    v.add(s_box((0, 0.24, 0.84), (0.6, 0.08, 0.5), rnd=0.28), "A")                           # ribbon round the belly
    v.add(s_box((0, 0.24, 0.84), (0.62, 0.06, 0.52), rnd=0.3), "A", keep=True)
    for s in p.sides():                                                                       # its bow on the back
        v.box((0.13, 0.26, 1.38), (0.11, 0.06, 0.08), "A", rnd=0.03, rot=(0, 20, 0))
    v.box((0, 0.26, 1.36), (0.05, 0.07, 0.06), "A2", rnd=0.02)
    h = head(p, (0, -0.5, 1.48), (0.58, 0.46, 0.46))
    face(p, 0.33, 1.6, EYE, blush="blush")
    h.box((0, -1.0, 1.36), (0.26, 0.08, 0.17), "snout", rnd=0.06)                            # flat snout
    h.stamp(["nn..nn", "nn..nn"], 0, 1.36, pal={"n": "nose"})
    h.stamp(["m....m", ".mmmm."], 0, 1.12, pal={"m": "mouth"})
    for s in p.sides():                                                                       # floppy ears
        e = sculpt(p, p.part("EarL" if s > 0 else "EarR", parent="Head", motion="flop", pivot=(0.42, -0.5, 1.9)))
        e.box((0.46, -0.66, 2.0), (0.24, 0.08, 0.24), "P", taper=(0.3, 0.85), rot=(62, 24, 0))
        e.paint(s_box((0.46, -0.74, 1.98), (0.13, 0.04, 0.15), taper=(0.3, 1), rot=(62, 24, 0)), "inner")
    for s in p.sides():                                                                       # tiny feather wings
        w = sculpt(p, p.part(side_name(s), motion="flap", pivot=(0.5, 0.0, 1.2)))
        for a, L in ((58, 0.42), (34, 0.5), (12, 0.42)):
            lo, hi, fn = finger((0.5, 1.2), (0.5 + L * math.cos(math.radians(a)), 1.2 + L * math.sin(math.radians(a))), 0.09, 0.08)
            w.add(s_fn((lo[0], 0.0, lo[1]), (hi[0], 2.5 * q, hi[1]), lambda X, Y, Z, fn=fn: fn(X, Z)), "S")
    t = sculpt(p, p.part("Tail", motion="wag", pivot=(0, 0.72, 1.0)))
    pts = [(0, 0.7, 1.0), (0, 0.84, 1.04), (0, 0.94, 1.16), (0, 0.9, 1.3), (0, 0.78, 1.3), (0, 0.76, 1.18), (0, 0.86, 1.12)]
    for a, b in zip(pts, pts[1:]):
        t.cap(a, b, 0.055, 0.055, "P2")
    b = sculpt(p, p.part("Balloons", motion="sway", pivot=(0, 0.26, 1.38)))
    knot = (0, 0.26, 1.42)
    for c, pal in (((0.02, 0.34, 2.72), "A"), ((-0.46, 0.14, 2.42), "b2"), ((0.48, 0.44, 2.46), "b3")):
        bot = (c[0], c[1], c[2] - 0.38)
        b.cap(knot, (bot[0], bot[1], bot[2] - 0.05), 0.03, 0.03, "string")
        b.ell(c, (0.31, 0.3, 0.37), pal)
        b.box((bot[0], bot[1], bot[2] - 0.02), (0.06, 0.06, 0.05), pal, rnd=0.02)              # the balloon's knot
        b.paint(s_ell((c[0] - 0.12, c[1] - 0.26, c[2] + 0.14), (0.07, 0.09, 0.1)), "string")  # shine
    return p


@species
def ZephyrDragonfly():
    """A chubby emerald dragonfly: a big head with huge bubble eyes, four long glassy wings in an X with glowing gold
    veins, six stubby legs, and a bead tail that curls up over its back to a spinning pinwheel of wind (the Core part)."""
    A = SPEC["ZephyrDragonfly"][5]
    p = chunk_pet("ZephyrDragonfly", grow=1.0, P2=(30, 150, 120), belly=(170, 240, 210), leg=(24, 90, 76),
                  mouth=(20, 80, 60))
    v = sculpt(p, p.part("Body", motion="hover"), studs="ts")
    v.box((0, 0.06, 0.76), (0.46, 0.46, 0.4), "P", rnd=0.26, stud=True)                       # chubby thorax
    v.paint(s_fn((-1, -1, 0), (1, 1, 0.56), lambda X, Y, Z: Z < 0.56), "belly")
    for x in (-0.24, 0.24):                                                                   # two dark stripes on top
        v.paint(s_box((x, 0.06, 1.1), (0.05, 0.5, 0.1)), "P2")
    for s in p.sides():
        for y in (-0.24, 0.06, 0.34):                                                         # six stubby legs
            v.cap((0.3, y, 0.42), (0.36, y - 0.03, 0.1), 0.08, 0.07, "leg")
            v.box((0.38, y - 0.07, 0.05), (0.08, 0.1, 0.05), "leg", rnd=0.02)
    h = head(p, (0, -0.64, 1.0), (0.6, 0.44, 0.48), cheeks=1)
    for s in p.sides():
        h.ell((0.34, -0.72, 1.36), (0.32, 0.32, 0.32), "P2")                                 # bubble eyes
    face(p, 0.34, 1.38, EYE, blush="blush")
    h.stamp(["m......m", ".mmmmmm."], 0, 0.8, pal={"m": "mouth"})
    for s in p.sides():                                                                       # four wings in an X
        nm = side_name(s)
        w = sculpt(p, p.part(nm, motion="flap", pivot=(0.4, 0.06, 1.14)))
        WG = glow(p, nm, A)
        for root, tip in (((0.36, -0.02, 1.16), (1.52, -0.6, 1.58)), ((0.36, 0.2, 1.12), (1.46, 0.72, 0.84))):
            w.cap(root, tip, 0.14, 0.22, "S", flat=(1, 1, 0.24))
            d = [tip[i] - root[i] for i in range(3)]
            n = math.hypot(d[0], d[1])
            off = (-d[1] / n * 0.13, d[0] / n * 0.13) if d[1] < 0 else (d[1] / n * 0.13, -d[0] / n * 0.13)
            lead = [(root[0] + off[0], root[1] + off[1], root[2]), (tip[0] + off[0] * 1.3, tip[1] + off[1] * 1.3, tip[2])]
            move(w, WG, s_cap(lead[0], lead[1], 0.045, 0.045, flat=(1, 1, 3)), "A")           # glowing leading vein
            move(w, WG, s_cap(root, tip, 0.035, 0.035, flat=(1, 1, 3)), "A")                  # and the middle vein
            mid = [root[i] + d[i] * 0.84 for i in range(3)]
            move(w, WG, s_ell(mid, (0.1, 0.1, 0.2)), "A")                                      # the wing spot
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.5, 0.78)), studs="ts")
    TG = glow(p, "Tail", A)
    beads = [((0, 0.64, 0.74), 0.25), ((0, 0.92, 0.76), 0.23), ((0, 1.14, 0.9), 0.21), ((0, 1.26, 1.1), 0.19),
             ((0, 1.28, 1.32), 0.17), ((0, 1.22, 1.52), 0.15), ((0, 1.12, 1.68), 0.13)]
    for k, (c, r) in enumerate(beads):
        t.ell(c, (r, r, r), "P")
        if k:
            a = beads[k - 1][0]
            mid = tuple((a[i] + c[i]) / 2 for i in range(3))
            nrm = (0, c[1] - a[1], c[2] - a[2])
            ang = math.degrees(math.atan2(nrm[2], nrm[1]))
            TG.ell(mid, (r * 0.74, 0.055, r * 0.74), "A", rot=(ang, 0, 0))                     # a gold ring between beads
    t.box((0, 1.08, 1.82), (0.06, 0.06, 0.08), "P2")
    cw = sculpt(p, p.part("Core", parent="Tail", motion="spin", pivot=(0, 1.08, 1.92)))      # the wind pinwheel
    CG = glow(p, "Core", A)
    for k in range(4):
        with p.at((0, 1.08, 1.94), (0, 0, 90 * k)):
            cw.box((0.22, 0.0, 0.09), (0.2, 0.1, 0.04), "S", rot=(-24, -30, 0))
            cw.box((0.39, 0.1, 0.21), (0.09, 0.09, 0.04), "S", rot=(-24, -30, 0))
    CG.ell((0, 1.08, 1.96), (0.11, 0.11, 0.1), "A")
    turns(p, "Core")
    return p


@species
def SunrisePeacock():
    """The Secret of Breeze Valley: a round white peacock with a gold crest whose huge upright tail fan is a sunrise of
    gold feathers with glowing cyan eye-spots. The fan is two halves (FinL, FinR) on the fan motion, so it opens and
    closes; the right half sits a little behind the left one, so they slide past each other. The fan is cupped: its
    outer feathers curve forward round the bird."""
    A = SPEC["SunrisePeacock"][5]
    p = chunk_pet("SunrisePeacock", grow=1.0, pale=(255, 232, 160), deep=(255, 150, 44), spot=(24, 40, 96),
                  beak=(250, 190, 100), leg=(206, 180, 160), foot=(226, 150, 90), wing=(236, 234, 226))
    q = p.pitch
    v = torso(p, (0, 0.1, 0.86), (0.52, 0.5, 0.46), "S", rnd=0.3)
    v.box((0, 0.5, 0.96), (0.34, 0.14, 0.3), "S", rnd=0.12)                                   # rump under the fan
    v.box((0, -0.38, 1.24), (0.3, 0.1, 0.1), "P", rnd=0.04)                                   # gold collar
    for s in p.sides():
        bird_leg(p, s, 0.27, 0.04, 0.5, 0.15, "leg", "foot")
    h = head(p, (0, -0.2, 1.72), (0.54, 0.48, 0.44), "S")
    face(p, 0.31, 1.76, EYE, blush="blush")
    h.box((0, -0.74, 1.6), (0.12, 0.1, 0.09), "beak", rnd=0.03)
    for dx, ht in ((-0.2, 0.3), (-0.1, 0.38), (0, 0.42), (0.1, 0.38), (0.2, 0.3)):           # gold crest
        h.cap((dx * 0.4, -0.3, 2.1), (dx, -0.32, 2.1 + ht), 0.03, 0.03, "P")
        h.ell((dx, -0.32, 2.14 + ht), (0.07, 0.07, 0.07), "P")
    for s in p.sides():
        nm = side_name(s)
        w = sculpt(p, p.part(nm, motion="flap", pivot=(0.54, -0.1, 1.14)), studs="ts")
        folded_wing(p, w, glow(p, nm, A), (-0.1, 1.12), 0.54, [(a, L, 0.15, [(1.0, "pale"), (0.86, "wing")]) for a, L in (
            (-10, 0.72), (-32, 0.68), (-56, 0.56))], (0.2, 0.18, "S"))
    Oz, R, T, CUP = 0.92, 2.0, 2.5 * q, 0.34                                                  # hub height, radius, thickness, cup depth
    for s in p.sides():
        nm = side_name(s, "Fin")
        y0 = 0.7 if s > 0 else 0.7 + 3 * q

        def lay(fn2, y0=y0):
            """the 2D test fn2(X, Z) as a cupped layer of the fan, T thick"""
            def f3(X, Y, Z):
                yc = y0 - CUP * (X ** 2 + (Z - Oz) ** 2) / R ** 2
                return fn2(X, Z) & (X > -0.06) & (Y >= yc) & (Y < yc + T)
            return f3
        f = sculpt(p, p.part(nm, motion="fan", pivot=(0.04, y0, Oz)), studs="")
        FG = glow(p, nm, A)
        box_lo, box_hi = (-0.06, y0 - CUP - q, Oz - R), (R + 0.3, y0 + T + q, Oz + R + 0.3)
        for k in range(8):                                                                    # feathers from up to 105 deg
            a = math.radians(90 - 15 * k)
            sh = finger((0.0, Oz), ((R - 0.18) * math.cos(a), Oz + (R - 0.18) * math.sin(a)), 0.08, 0.2)
            f.add(s_fn((box_lo[0], box_lo[1], max(sh[0][1], 0.05)), box_hi, lay(sh[2])), "deep")
            r = 1.62
            e = (r * math.cos(a), y0 - CUP * r * r / R ** 2 + q, Oz + r * math.sin(a))
            move(f, FG, s_cyl(e, (0.16, 0.2), 0.5, rot=(90, 0, 0)), "A")                       # cyan eye-spot
            move(FG, f, s_cyl(e, (0.07, 0.09), 0.6, rot=(90, 0, 0)), "spot")                   # its dark centre
        sun = lambda X, Z: (X ** 2 + (Z - Oz) ** 2 < 1.3 ** 2) & (np.arctan2(X, Z - Oz) > -0.1) & (
            np.arctan2(X, Z - Oz) < math.radians(108))
        f.add(s_fn((box_lo[0], box_lo[1], Oz - 0.5), (1.4, box_hi[1], Oz + 1.4), lay(sun)), "P")   # the sun's body
        f.paint(s_fn((-1, -1, 0), (3, 3, 4), lambda X, Y, Z: (X ** 2 + (Z - Oz) ** 2) < 0.8 ** 2), "pale")
    return p
