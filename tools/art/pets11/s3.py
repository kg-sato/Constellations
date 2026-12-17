"""Section 3, Thunder Spire (Day 17 wave 1, fat and cute; see tools/art/chunk.py): StaticHedgehog, CoilSnail,
TempestRhino, TeslaEel. Storm blue, copper and navy; the glowing pieces are cyan sparks, coils and storm light."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chunk import *          # noqa: F401,F403,E402
from walkers import ear          # noqa: E402
from winged import chain, side_name          # noqa: E402
from round import glow, s_slab          # noqa: E402


def fib_dirs(n):
    """n directions spread evenly over the sphere (a Fibonacci lattice)"""
    g = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        r = math.sqrt(1 - z * z)
        yield (r * math.cos(g * i), r * math.sin(g * i), z)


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


def above(a, b, off):
    """the cells above the line a-b (in the y-z plane) by more than off: a dark back along a segment"""
    k = (b[2] - a[2]) / (b[1] - a[1])
    return s_fn((-2, min(a[1], b[1]) - 1, -1), (2, max(a[1], b[1]) + 1, 4), lambda X, Y, Z: Z > a[2] + (Y - a[1]) * k + off)


# ------------------------------------------------------------------------------------------------ hedgehog

@species
def StaticHedgehog():
    """A cream hedgehog under a ball of dark quills that all stand on end with yellow sparking tips; small round ears,
    a pink nose on a short snout and four stumpy legs."""
    p = chunk_pet("StaticHedgehog", pitch=0.06, grow=1.0, foot=(222, 186, 146), nose=(255, 120, 150), inner=(255, 176, 186),
                  M=(255, 244, 222))
    v = torso(p, (0, 0.16, 0.72), (0.58, 0.6, 0.42))
    for s in p.sides():
        for tag, y in (("F", -0.18), ("H", 0.54)):
            post_leg(p, s, tag, 0.34, y, 0.4, 0.19, foot="foot", knee=False, foot_h=0.13)
    c = (0, 0.26, 1.24)                                                                       # the quill ball
    v.ell(c, (0.72, 0.72, 0.6), "S")
    for d in fib_dirs(34):
        if d[2] < -0.3 or d[1] < -0.42:                                                       # not over the face or legs
            continue
        n = np.array(d) + (0, 0, 0.55)                                                        # they stand up
        n = n / np.linalg.norm(n)
        a, b = np.array(c) + n * 0.45, np.array(c) + n * 1.16
        v.cap(tuple(a), tuple(b), 0.17, 0.045, "S")
        v.paint(s_ell(tuple(b - n * 0.1), 0.15), "A", only="S")                               # sparking tip
    h = head(p, (0, -0.5, 1.26), (0.56, 0.44, 0.42))
    h.paint(s_box((0, -0.2, 1.66), (0.7, 0.36, 0.1)), "S", only="P")                         # dark cap under the quills
    for x, k in ((-0.36, 0.8), (-0.12, 1.0), (0.12, 1.0), (0.36, 0.8)):                       # fringe of quills
        a = (x * 0.8, -0.4, 1.58)
        b = (x * 1.3, -0.64, 1.62 + 0.6 * k)
        h.cap(a, b, 0.15, 0.045, "S")
        h.paint(s_ell((b[0], b[1] + 0.04, b[2] - 0.08), 0.14), "A", only="S")
    for s in p.sides():                                                                        # small round ears
        h.box((0.48, -0.66, 1.62), (0.12, 0.07, 0.12), "P", rnd=0.05)
        h.paint(s_box((0.48, -0.74, 1.62), (0.06, 0.03, 0.06)), "inner")
    face(p, 0.3, 1.3, EYE, blush="blush")
    muzzle(h, (0, -1.02, 1.08), (0.22, 0.14, 0.13), "M", nose="nose", nose_w=0.55)
    return p


# ------------------------------------------------------------------------------------------------ snail

@species
def CoilSnail():
    """A peach snail with eye stalks, gliding on a long foot, carrying a copper tesla coil for a shell: a stacked cone of
    rings with a glowing cyan ball on top."""
    A = SPEC["CoilSnail"][5]
    p = chunk_pet("CoilSnail", grow=1.0, C2=(132, 76, 46), C3=(226, 156, 96), sole=(255, 226, 180), nose=(214, 120, 96))
    v = sculpt(p, p.part("Body", motion="squish"), studs="ts")
    v.box((0, 0.06, 0.27), (0.5, 0.96, 0.27), "P", rnd=0.2, stud=True)                       # the foot
    v.paint(s_box((0, 0.06, 0.03), (0.6, 1.1, 0.06)), "sole")
    y0 = 0.32
    v.cyl((0, y0, 1.16), 0.5, 1.3, "C2", r2=0.16)                                             # core of the coil
    for i in range(5):                                                                        # its rings
        r = 0.62 - 0.085 * i
        v.cyl((0, y0, 0.62 + 0.25 * i), r, 0.17, "S" if i % 2 == 0 else "C3", r2=r * 0.94, stud=i == 0)
    v.cyl((0, y0, 1.86), 0.07, 0.22, "C2")                                                    # rod
    v.cyl((0, y0, 1.9), 0.17, 0.06, "C3")                                                     # collar under the ball
    glow(p, "Body", A).ell((0, y0, 2.1), 0.22, "A")                                           # the glowing ball
    h = head(p, (0, -0.74, 1.02), (0.54, 0.44, 0.46), rnd=0.28)
    h.box((0, -0.62, 0.52), (0.4, 0.3, 0.18), "P", rnd=0.1)                                   # neck down to the foot
    face(p, 0.29, 1.06, EYE, blush="blush")
    h.stamp(["m....m", ".mmmm."], 0, 0.8, pal={"m": "mouth"})
    for s in p.sides():                                                                       # eye stalks
        e = sculpt(p, p.part(side_name(s, "Ear"), parent="Head", motion="twitch", pivot=(0.24, -0.68, 1.42)))
        e.cap((0.24, -0.68, 1.4), (0.36, -0.8, 1.84), 0.08, 0.065, "P")
        e.ell((0.38, -0.82, 1.94), 0.15, "P")
        e.paint(s_ell((0.4, -0.96, 1.96), 0.08), "nose")
    t = sculpt(p, p.part("Tail", motion="wag", pivot=(0, 0.96, 0.24)))
    t.cap((0, 0.96, 0.24), (0, 1.42, 0.12), 0.22, 0.08, "P", flat=(1, 1, 0.9))
    t.paint(s_box((0, 1.2, 0.03), (0.4, 0.4, 0.06)), "sole")
    return p


# ------------------------------------------------------------------------------------------------ rhino

@species
def TempestRhino():
    """A storm-blue rhino calf: armour folds, a pale wide snout under a tall metal lightning rod for a horn that crackles
    cyan, and a storm cloud for a saddle, pale on top and dark underneath, that rains on its flanks."""
    A = SPEC["TempestRhino"][5]
    p = chunk_pet("TempestRhino", grow=1.0, D=(76, 96, 148), hoof=(56, 64, 100), rod=(214, 220, 236), rod2=(120, 130, 162),
                  cloud=(178, 186, 214), cloud2=(70, 74, 102), inner=(172, 150, 204), nose=(54, 62, 96), M=(160, 178, 220))
    v = torso(p, (0, 0.22, 0.84), (0.64, 0.7, 0.48), belly="S")
    for y in (-0.22, 0.62):                                                                   # armour folds
        v.paint(s_box((0, y, 1.0), (0.8, 0.04, 0.6)), "D", only="P")
    for s in p.sides():
        for tag, y in (("F", -0.22), ("H", 0.66)):
            post_leg(p, s, tag, 0.4, y, 0.5, 0.25, foot="hoof", knee=False, foot_h=0.14)
    h = head(p, (0, -0.7, 1.34), (0.6, 0.5, 0.46))
    face(p, 0.36, 1.44, EYE, blush="blush")
    muzzle(h, (0, -1.28, 1.08), (0.4, 0.2, 0.24), "M", nose="nose", nose_w=0.5)
    h.box((0, -1.3, 1.46), (0.2, 0.16, 0.16), "D", rnd=0.05, taper=(0.5, 0.5))                 # stubby horn on the snout
    y = -1.3
    h.cyl((0, y, 2.0), 0.075, 1.0, "rod")                                                     # the lightning rod
    for z in (1.68, 1.96, 2.24):
        h.cyl((0, y, z), 0.13, 0.06, "rod2")
    h.cap((0, y, 2.5), (0, y, 2.8), 0.07, 0.02, "rod")
    HG = glow(p, "Head", A)
    HG.ell((0, y, 2.5), 0.12, "A")
    chain(HG, [(0.06, y, 2.4), (0.22, y, 2.48), (0.16, y, 2.58), (0.34, y, 2.7)], [0.045, 0.045, 0.045, 0.04], "A")   # crackle
    chain(HG, [(-0.06, y, 2.3), (-0.2, y, 2.34), (-0.15, y, 2.44), (-0.3, y, 2.5)], [0.045, 0.045, 0.045, 0.04], "A")
    for s in p.sides():
        ear(p, s, (0.46, -0.42, 1.86), (0.14, 0.09, 0.2), "P", "inner", tilt=20, taper=0.4, motion="twitch")
    cl = sculpt(p, p.part("Cloud", motion="float", pivot=(0, 0.24, 1.36)), studs="ts")
    cl.box((0, 0.24, 1.42), (0.52, 0.58, 0.14), "cloud2", rnd=0.1)                            # the storm cloud saddle
    for x, y_, z, r in ((0.38, -0.06, 1.6, 0.28), (-0.38, -0.06, 1.6, 0.28), (0, 0.16, 1.78, 0.36), (0.36, 0.52, 1.6, 0.27),
                        (-0.36, 0.52, 1.6, 0.27), (0, 0.62, 1.68, 0.26), (0, -0.2, 1.64, 0.24)):
        cl.ell((x, y_, z), r, "cloud")
    for s in p.sides():
        for y_ in (0.0, 0.48):
            cl.ell((0.62, y_, 1.34), (0.2, 0.24, 0.2), "cloud")                               # puffs over the flanks
    cl.paint(s_fn((-1.2, -1, 0.9), (1.2, 1.4, 1.48), lambda X, Y, Z: Z < 1.44), "cloud2")    # dark underneath
    CG = glow(p, "Cloud", A)
    for s in p.sides():
        for y_, z in ((-0.08, 1.06), (0.08, 0.96), (0.4, 1.0), (0.56, 1.08)):                   # rain down the flanks
            CG.box((0.7, y_, z + 0.08), (0.028, 0.028, 0.08), "A")
            CG.box((0.7, y_, z - 0.12), (0.028, 0.028, 0.05), "A")
    t = sculpt(p, p.part("Tail", motion="wag", pivot=(0, 0.9, 1.02)))
    t.box((0, 0.98, 0.9), (0.07, 0.07, 0.14), "P")
    t.box((0, 1.0, 0.72), (0.1, 0.08, 0.08), "D", rnd=0.03)
    return p


# ------------------------------------------------------------------------------------------------ eel

@species
def TeslaEel():
    """The Secret of Thunder Spire: a fat yellow eel with a navy back, swimming in the air on a chained tail. A fin crest
    runs its whole length, cyan spots glow down its flanks, whisker barbels hang from its smile, three electric rings
    circle its body and a storm-cloud collar sits round its neck."""
    A = SPEC["TeslaEel"][5]
    p = chunk_pet("TeslaEel", pitch=0.06, grow=1.0, cloud=(150, 158, 188), cloud2=(84, 90, 122), belly=(255, 246, 190), D=(30, 36, 86))
    pts = [(0, -0.86, 1.26), (0, -0.08, 0.98), (0, 0.7, 0.86), (0, 1.42, 1.18), (0, 2.04, 1.62)]
    rad = [0.58, 0.54, 0.46, 0.35, 0.22]
    crest = [(0.04, 0.2), (0.2, 0.18), (0.18, 0.15), (0.15, 0.1)]
    names = ["Body", "Tail", "Tail2", "Tail3"]
    for i, nm in enumerate(names):
        a, b = pts[i], pts[i + 1]
        if nm == "Body":
            v = sculpt(p, p.part("Body", motion="swim"), studs="ts")
        else:
            v = sculpt(p, p.part(nm, parent=names[i - 1], motion="swish", pivot=a), studs="ts")
        v.cap(a, b, rad[i], rad[i + 1], "P")
        v.paint(s_fn((-1, a[1] - 0.6, -1), (1, b[1] + 0.6, 0.9), lambda X, Y, Z: Z < 0.9), "belly", only="P")   # pale belly
        v.paint(above(a, b, 0.16), "S", only="P")                                             # navy back
        fa, fb = crest[i]
        v.add(s_slab([(a[1], a[2] + rad[i] * 0.6), (b[1], b[2] + rad[i + 1] * 0.6), (b[1] - 0.04, b[2] + rad[i + 1] + fb),
                      (a[1] + 0.12, a[2] + rad[i] + fa)], 0, 0.06), "S")                       # the fin crest
        G = glow(p, nm, A)
        for t0 in (0.3, 0.75):                                                                # cyan spots down the flank
            m = [a[k] + (b[k] - a[k]) * t0 for k in range(3)]
            r = rad[i] + (rad[i + 1] - rad[i]) * t0
            for s in (1, -1):
                G.ell((s * r * 0.92, m[1], m[2] - 0.06), 0.08, "A")
        if i < 3:                                                                             # the three electric rings
            r = rad[i] + (rad[i + 1] - rad[i]) * 0.55
            G.add(hoop(a, b, 0.55, r - 0.12, r + 0.1, 0.055), "A")
        if nm == "Tail3":                                                                     # paddle tail fin
            y, z = b[1], b[2]
            fin = s_slab([(y - 0.12, z - 0.26), (y + 0.36, z - 0.4), (y + 0.5, z + 0.06), (y + 0.3, z + 0.46), (y - 0.1, z + 0.28)],
                         0, 0.07)
            v.add(fin, "S")
            G.add(s_all(fin, s_fn((-1, y + 0.3, -1), (1, y + 1, 4), lambda X, Y, Z: Y > y + 0.34)), "A")
        if nm == "Tail2":                                                                     # small belly fin
            v.add(s_slab([(a[1] + 0.1, a[2] - rad[i] * 0.6), (b[1] - 0.1, b[2] - rad[i + 1] * 0.6),
                          (b[1] - 0.2, b[2] - rad[i + 1] - 0.12), (a[1] + 0.2, a[2] - rad[i] - 0.12)], 0, 0.06), "S")
    v = sculpt(p, "Body")
    BG = sculpt(p, "BodyGlow")
    for k in range(10):                                                                       # storm-cloud collar
        ang = math.radians(36 * k + 18)
        v.ell((0.68 * math.sin(ang), -0.76, 1.26 + 0.66 * math.cos(ang)), (0.27, 0.26, 0.27), "cloud")
    v.paint(s_fn((-2, -1.2, -1), (2, -0.4, 1.3), lambda X, Y, Z: Z < 1.0), "cloud2", only="cloud")   # dark underneath
    for ang in (60, -60, 160):                                                                # sparks in the cloud
        r_ = math.radians(ang)
        BG.box((0.92 * math.sin(r_), -0.8, 1.26 + 0.92 * math.cos(r_)), (0.055, 0.055, 0.055), "A", rot=(0, ang + 45, 0))
    h = head(p, (0, -1.4, 1.32), (0.62, 0.52, 0.5), rnd=0.3, pivot=(0, -0.94, 1.22))
    h.paint(s_fn((-1, -2.2, 1.6), (1, -0.7, 2.0), lambda X, Y, Z: Z > 1.64), "S", only="P")    # navy cap
    h.paint(s_fn((-1, -2.2, 0.7), (1, -0.7, 1.0), lambda X, Y, Z: Z < 0.96), "belly", only="P")
    face(p, 0.35, 1.36, EYE, blush="blush")
    h.stamp(["m..........m", ".mmmmmmmmmm."], 0, 1.04, pal={"m": "mouth"})
    h.stamp(["n....n"], 0, 1.18, pal={"n": "D"})
    HG = glow(p, "Head", A)
    for s in p.sides():                                                                       # whisker barbels
        chain(h, [(0.44, -1.86, 1.06), (0.72, -1.94, 1.0), (0.9, -1.9, 0.9)], [0.055, 0.045, 0.04], "D")
        HG.ell((0.93, -1.9, 0.87), 0.065, "A")
    for s in p.sides():                                                                       # pectoral fins
        nm = side_name(s, "Fin")
        f = sculpt(p, p.part(nm, motion="flap", pivot=(0.5, -0.44, 0.96)))
        with p.at((0.5, -0.44, 0.96), (0, 20, 0)):
            f.add(s_slab([(-0.06, -0.16), (0.36, -0.06), (0.5, 0.2), (0.3, 0.3), (-0.06, 0.18)], 0, 0.06, "z"), "S")
    return p
