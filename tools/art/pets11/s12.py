"""Section 12, Astral Pantheon (Day 17, wave 2; fat and cute, see tools/art/chunk.py): PiscesTwins, StarclawCrab,
ScorpioScorpion, TaurusBull, PolarisBear, CapricornSeagoat, AriesRam, ZenithGiraffe. The zodiac and the pole star:
white, teal and rose-gold light; the glowing pieces are star dots, constellation lines and star tips. The rarity marks
of the top rarities come from marks.py; the scuttlers move only their front and hind leg pairs (their middle legs are
sculpted on the Body, docs/DAY17_SECTIONS_PETS_DESIGN.md section 3, wave 2)."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chunk import *          # noqa: F401,F403,E402
from petkit import star_pts          # noqa: E402
from walkers import legs, ear, lock          # noqa: E402
from winged import side_name, chain          # noqa: E402
from round import glow, move, s_torus, s_slab, s_dome, turns          # noqa: E402
from marks import halo, light_wings, constellation, orbit_star, star_rows          # noqa: E402

BLANKET = [".G.......G...",
           "GGG.....GGG..",
           ".G...G...G...",
           "....GGG......",
           ".....G.....G.",
           "..........GGG",
           "...........G."]


def star(p, part, c, r, rgb, n="", both=True, depth=None):
    """a glowing n-point star on <part>Glow<n>: a plate facing the front, and a second one facing the side when both"""
    G = p.glowp(part, rgb, n)
    for ax in (("y", "x") if both else ("y",)):
        G.prism(star_pts(5, r, 0.46 * r), depth or 0.4 * r, c, pal="A", axis=ax)


def bold_constellation(v, into, stars, a, b, side="left", lines=None, big=(), grow=1.6):
    """marks.constellation drawn `grow` times larger, so its one-cell lines survive a bumpy fleece or a far camera"""
    rows = star_rows(stars, lines, big)
    for sd, mir in ((("left", False), ("right", True)) if side == "sides" else ((side, False),)):
        v.stamp(rows, a, b, {"G": "A"}, into, mirror=mir, side=sd, grow=grow)


def star_ring(p, name, parent, c, R, n, r, ring_rgb, star_rgb, base="ring", w=0.04):
    """a level ring of n upright stars round the vertical axis through c (part <name>, motion spin): a thin solid ring in
    palette key `base`, a glowing inner edge in ring_rgb and the stars in star_rgb, each facing out from the axis"""
    C = sculpt(p, p.part(name, parent=parent, motion="spin", pivot=c))
    C.add(s_torus(c, R, w, 0.9 * w), base)
    glow(p, name, ring_rgb).add(s_torus((c[0], c[1], c[2] + 0.005), R - 1.6 * w, 0.65 * w, 0.75 * w), "A")
    G = p.glowp(name, star_rgb, "2")
    for k in range(n):
        a = 2 * math.pi * k / n + math.pi / 2
        G.prism(star_pts(5, r, 0.46 * r), 0.35 * r, (c[0] + R * math.cos(a), c[1] + R * math.sin(a), c[2] + 0.04 + r),
                pal="A", axis="y", rot=(0, 0, math.degrees(a) - 90))
    turns(p, name)


def scuttle_leg(v, hip, knee, foot, r0, r1, pal="P", tip="S"):
    """one jointed crab / scorpion leg from the hip out to the knee and down to a pointed foot on the ground"""
    v.cap(hip, knee, r0, r1, pal)
    v.cap(knee, foot, r1, 0.7 * r1, pal)
    v.paint(s_ell(foot, 1.6 * r1), tip, only=pal)


def scuttler_legs(p, v, hips, out, up, r0, r1, pal="P", tip="S"):
    """four legs a side: hips = [(x, y, z)] front to back on the +X side; the first and last are the parts LegF / LegH
    (motion leg, one part each), the middle ones are sculpted onto the Body v. out / up = how far the knee sits out and
    up from the hip; the foot is out a little further, on the ground"""
    for s in p.sides():
        for k, (x, y, z) in enumerate(hips):
            dy = (k - (len(hips) - 1) / 2) * 0.12                     # front legs reach forward, hind legs back
            knee = (x + out, y + dy, z + up)
            foot = (x + 1.3 * out, y + 1.8 * dy, r1 * 0.7)
            if k in (0, len(hips) - 1):
                tag = "F" if k == 0 else "H"
                u = p.part("Leg" + tag + ("L" if s > 0 else "R"), parent="Body", motion="leg", pivot=(x, y, z))
                u.ball = 0.01
                scuttle_leg(sculpt(p, u), (x, y, z), knee, foot, r0, r1, pal, tip)
            else:
                scuttle_leg(v, (x, y, z), knee, foot, r0, r1, pal, tip)


# ------------------------------------------------------------------------------------------------ Epic

@species
def PiscesTwins():
    """Two fish circling each other nose to tail: an aqua fish (the Body) with a forked tail and a pink twin (the part
    Twin, motion orbit) that swims round it the other way, tied to it by a ribbon of pale-gold light that meets in a
    glowing star knot under the aqua fish."""
    S_, A = SPEC["PiscesTwins"][4], SPEC["PiscesTwins"][5]
    p = chunk_pet("PiscesTwins", grow=1.0, P2=(206, 250, 244), fin=(196, 248, 240), S2=(255, 226, 232),
                  fin2=(255, 206, 218), mouth=(60, 110, 120), mouth2=(170, 70, 100))
    v = sculpt(p, p.part("Body", motion="swim"), studs="ts")
    v.box((0, -0.1, 1.2), (0.4, 0.48, 0.4), "P", rnd=0.24, stud=True)                         # the aqua fish
    v.box((0, 0.34, 1.2), (0.3, 0.24, 0.3), "P", rnd=0.18)                                     # it tapers back
    v.box((0, 0.56, 1.2), (0.18, 0.14, 0.2), "P", rnd=0.08)                                    # tail stalk
    v.paint(s_box((0, 0.0, 0.9), (0.5, 0.8, 0.14)), "P2")                                     # pale belly
    v.add(s_slab([(-0.24, 1.5), (0.3, 1.5), (0.36, 1.56), (0.0, 1.8), (-0.2, 1.62)], 0, 0.05), "fin")   # back fin
    face(p, 0.2, 1.27, EYE, blush="blush", parent="Body")
    v.stamp([".mm.", "m..m", ".mm."], 0, 1.03, pal={"m": "mouth"})
    for s in p.sides():
        f = sculpt(p, p.part(side_name(s, "Fin"), motion="flap", pivot=(0.34, -0.08, 1.04)))
        with p.at((0.34, -0.08, 1.04), (0, 0, -30)):
            f.add(s_slab([(-0.06, 0.06), (0.14, -0.1), (0.36, -0.2), (0.4, 0.0), (0.24, 0.12)], 0.06, 0.05), "fin")
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.62, 1.2)))
    for tip in ((0, 0.98, 1.5), (0, 0.98, 0.9)):                                               # the forked tail
        t.cap((0, 0.64, 1.2), tip, 0.1, 0.13, "fin", flat=(0.45, 1, 1))
    t.box((0, 0.68, 1.2), (0.14, 0.08, 0.12), "P", rnd=0.04)
    # the pink twin circles the vertical axis through the aqua fish's middle (Y0), swimming the other way round
    Y0, X2, Z2 = 0.2, 1.24, 1.34
    w = sculpt(p, p.part("Twin", motion="orbit", pivot=(0, Y0, 1.2)), studs="ts")
    w.box((X2, Y0 + 0.14, Z2), (0.34, 0.44, 0.36), "S", rnd=0.22, stud=True)
    w.box((X2, Y0 - 0.26, Z2), (0.26, 0.22, 0.27), "S", rnd=0.16)
    w.box((X2, Y0 - 0.48, Z2), (0.16, 0.13, 0.18), "S", rnd=0.08)
    w.paint(s_box((X2, Y0, Z2 - 0.3), (0.45, 0.8, 0.12)), "S2")
    w.add(s_slab([(Y0 + 0.24, Z2 + 0.28), (Y0 - 0.28, Z2 + 0.28), (Y0 - 0.32, Z2 + 0.34), (Y0 + 0.0, Z2 + 0.56),
                   (Y0 + 0.2, Z2 + 0.4)], X2, 0.05), "fin2")
    for tip in ((X2, Y0 - 0.84, Z2 + 0.26), (X2, Y0 - 0.84, Z2 - 0.26)):
        w.cap((X2, Y0 - 0.54, Z2), tip, 0.09, 0.12, "fin2", flat=(0.45, 1, 1))
    for s in (1, -1):                                                                          # side fins
        w.add(s_slab([(Y0 + 0.24, Z2 - 0.12), (Y0 - 0.06, Z2 - 0.3), (Y0 + 0.12, Z2 - 0.36)], X2 + s * 0.36, 0.03), "fin2")
    WF = sculpt(p, p.face("Twin"), ao=0.0, studs="")
    for dx in (-0.18, 0.18):                                                                   # its face looks back
        w.stamp(EYE, X2 + dx, Z2 + 0.06, pal={"w": "w"}, into=WF, side="back")
    w.stamp([".mm.", "m..m", ".mm."], X2, Z2 - 0.18, pal={"m": "mouth2"}, side="back")
    for dx in (-0.32, 0.32):
        w.stamp(["bbbb", "bbbb"], X2 + dx, Z2 - 0.14, pal={"b": "blush"}, side="back")
    # the ribbon of light: from each tail to a star knot under the aqua fish, on the axis the twin turns about
    K = (0, Y0, 0.66)
    WG = glow(p, "Twin", A)
    chain(WG, [(X2, Y0 - 0.48, Z2 - 0.1), (X2 - 0.12, Y0 - 0.46, 0.9), (0.8, Y0 - 0.26, 0.7), (0.34, Y0 - 0.04, 0.64),
               K], [0.05, 0.05, 0.05, 0.05, 0.05], "A")
    BG = glow(p, "Body", A)
    chain(BG, [(0, 0.58, 1.02), (0, 0.5, 0.8), (0, Y0 + 0.1, 0.66), K], [0.05, 0.05, 0.05, 0.05], "A")
    BG.ell(K, 0.07, "A")
    star(p, "Body", (0, Y0, K[2] - 0.02), 0.16, A, "2")
    return p


@species
def StarclawCrab():
    """A coral-red crab, the Crab sign: a wide flat shell with a cream underside and the Cancer stars joined by lines
    on top, big eyes on two stalks, two big claws raised high with glowing cyan tips and four legs a side."""
    S_, A = SPEC["StarclawCrab"][4], SPEC["StarclawCrab"][5]
    p = chunk_pet("StarclawCrab", grow=1.0, P2=(232, 86, 70), mouth=(130, 36, 40), blush=(255, 176, 168))
    v = sculpt(p, p.part("Body", motion="breathe"), studs="ts")
    v.box((0, 0.08, 0.62), (0.78, 0.54, 0.24), "P", rnd=0.24, stud=True)                      # the wide flat shell
    v.add(s_dome((0, 0.08, 0.82), (0.66, 0.46, 0.14), 0.6), "P", stud=True)
    v.box((0, 0.08, 0.42), (0.62, 0.44, 0.1), "S", rnd=0.06)                                   # cream underside
    v.paint(s_box((0, 0.08, 0.5), (0.9, 0.7, 0.04)), "P2", only="P")                          # rim line
    CG = glow(p, "Body", A)
    bold_constellation(v, CG, [(6, 0), (6, 5), (1, 10), (11, 10)], 0, 0.14, "top", lines=[(0, 1), (1, 2), (1, 3)],
                       big=(1,), grow=1.4)
    v.stamp(["m......m", ".mmmmmm."], 0, 0.6, pal={"m": "mouth"})
    for x in (-0.42, 0.42):
        v.stamp(["bbbb", "bbbb"], x, 0.66, pal={"b": "blush"})
    scuttler_legs(p, v, [(0.62, -0.2, 0.52), (0.68, 0.04, 0.52), (0.68, 0.28, 0.52), (0.62, 0.5, 0.52)], 0.3, 0.14,
                  0.1, 0.085)
    for s in p.sides():
        nm = side_name(s, "Ear")                                                               # eye stalks
        e = sculpt(p, p.part(nm, motion="twitch", pivot=(0.24, -0.3, 0.9)))
        e.cap((0.24, -0.3, 0.86), (0.27, -0.36, 1.12), 0.065, 0.06, "P")
        e.box((0.28, -0.4, 1.26), (0.17, 0.13, 0.17), "S", rnd=0.08)
        nm = side_name(s, "Arm")                                                               # the big raised claws
        a = sculpt(p, p.part(nm, motion="snap", pivot=(0.6, -0.32, 0.62)), studs="ts")
        a.cap((0.6, -0.32, 0.62), (0.84, -0.54, 0.86), 0.12, 0.11, "P")
        a.box((0.92, -0.6, 1.1), (0.23, 0.17, 0.27), "P", rnd=0.14, stud=True)
        a.box((0.82, -0.62, 1.48), (0.08, 0.1, 0.15), "P", rnd=0.05)                          # inner finger
        a.box((1.02, -0.62, 1.5), (0.1, 0.12, 0.18), "P", rnd=0.06)                           # outer finger
        move(a, glow(p, nm, A), s_box((0.92, -0.6, 1.62), (0.3, 0.2, 0.1)), "A")             # glowing tips
    face_on(p, "EarL", EYE, 0.28, 1.26, same=True)
    face_on(p, "EarR", EYE, 0.28, 1.26, same=True)
    return p


# ------------------------------------------------------------------------------------------------ Legendary

@species
def ScorpioScorpion():
    """An indigo scorpion with cute round eyes, navy bands, two pincers held low in front, four legs a side and a tail
    of round beads arched high over its back that ends in one glowing red star."""
    S_, A = SPEC["ScorpioScorpion"][4], SPEC["ScorpioScorpion"][5]
    p = chunk_pet("ScorpioScorpion", grow=1.0, P2=(130, 112, 236), mouth=(30, 24, 70), sting=(255, 180, 170))
    v = sculpt(p, p.part("Body", motion="breathe"), studs="ts")
    v.box((0, 0.04, 0.58), (0.46, 0.52, 0.24), "P", rnd=0.22, stud=True)
    v.box((0, 0.04, 0.38), (0.36, 0.42, 0.1), "S", rnd=0.06)                                   # navy underside
    for y in (-0.16, 0.12, 0.38):
        v.paint(s_box((0, y, 0.8), (0.6, 0.03, 0.3)), "S", only="P")                          # segment bands
    scuttler_legs(p, v, [(0.38, -0.26, 0.46), (0.42, -0.04, 0.46), (0.42, 0.18, 0.46), (0.38, 0.4, 0.46)], 0.28, 0.12,
                  0.085, 0.075, tip="S")
    h = head(p, (0, -0.58, 0.72), (0.44, 0.3, 0.3), rnd=0.22, cheeks=1, pivot=(0, -0.4, 0.6))
    face(p, 0.24, 0.78, EYE, blush="blush")
    h.stamp(["m....m", ".mmmm."], 0, 0.56, pal={"m": "mouth"})
    for s in p.sides():
        nm = side_name(s, "Arm")                                                               # pincers held low
        a = sculpt(p, p.part(nm, motion="snap", pivot=(0.4, -0.44, 0.5)), studs="ts")
        a.cap((0.4, -0.44, 0.5), (0.64, -0.7, 0.48), 0.1, 0.1, "P")
        a.box((0.68, -0.96, 0.5), (0.17, 0.2, 0.14), "P", rnd=0.1, stud=True)
        a.cap((0.6, -1.1, 0.52), (0.56, -1.32, 0.54), 0.07, 0.05, "P")                        # the two fingers
        a.cap((0.78, -1.1, 0.5), (0.7, -1.34, 0.5), 0.08, 0.05, "P")
        a.paint(s_box((0.64, -1.3, 0.52), (0.2, 0.08, 0.1)), "S")
    pts = [(0, 0.5, 0.7), (0, 0.74, 0.9), (0, 0.84, 1.2), (0, 0.78, 1.5), (0, 0.6, 1.74), (0, 0.36, 1.88),
           (0, 0.12, 1.9)]
    rad = [0.2, 0.19, 0.18, 0.165, 0.15, 0.135, 0.12]
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.5, 0.7)), studs="ts")
    for c, r in zip(pts, rad):                                                                 # the bead tail
        t.ell(c, r, "P")
    for c, r in zip(pts[1::2], rad[1::2]):
        t.paint(s_ell(c, r * 1.1), "P2", only="P")
    t.cap((0, 0.06, 1.88), (0, -0.08, 1.74), 0.06, 0.03, "sting")                            # the stinger
    TG = glow(p, "Tail", A)
    TG.ell((0, -0.06, 2.02), 0.08, "A")
    star(p, "Tail", (0, -0.06, 2.02), 0.24, A, depth=0.08)
    return p


# ------------------------------------------------------------------------------------------------ Mythic

@species
def TaurusBull():
    """A white bull calf, the Bull sign: wide gold horns, a gold nose ring, a midnight-blue blanket with a gold hem and
    little stars on its back, navy hooves, and the Mythic crown: seven stars on a gold ring over its shoulder hump."""
    S_, A = SPEC["TaurusBull"][4], SPEC["TaurusBull"][5]
    STAR = (255, 244, 196)
    p = chunk_pet("TaurusBull", grow=1.0, pink=(255, 200, 208), nose=(214, 120, 140), hoof=(52, 62, 120),
                  inner=(255, 204, 212), P2=(226, 230, 244), gold=(255, 206, 80))
    v = torso(p, (0, 0.22, 0.96), (0.58, 0.66, 0.46), belly="P2")
    v.box((0, -0.02, 1.5), (0.48, 0.36, 0.24), "P", rnd=0.2, stud=True)                      # shoulder hump
    v.paint(s_box((0, 0.56, 1.34), (0.8, 0.36, 0.36)), "A")                                   # the blanket: gold hem
    v.paint(s_box((0, 0.56, 1.4), (0.8, 0.3, 0.34)), "S")
    BG = glow(p, "Body", STAR)
    v.stamp_sides(BLANKET, 0.56, 1.24, pal={"G": "S"}, into=BG)
    v.stamp(BLANKET, 0, 0.56, pal={"G": "S"}, into=BG, side="top")
    legs(p, x=0.34, yf=-0.2, yh=0.64, top=0.58, r=0.21, foot="hoof", toes=False, foot_h=0.15)
    h = head(p, (0, -0.8, 1.56), (0.56, 0.44, 0.44), rnd=0.24)
    face(p, 0.32, 1.66, EYE, blush="blush")
    muzzle(h, (0, -1.26, 1.36), (0.4, 0.14, 0.2), "pink", nose=None, mouth=False)
    h.stamp(["nn......nn", "nn......nn"], 0, 1.44, pal={"n": "nose"})
    h.stamp(["m....m", ".mmmm."], 0, 1.26, pal={"m": "mouth"})
    with p.at((0, -1.42, 1.22), (90, 0, 0)):                                                  # the gold nose ring
        h.add(s_torus((0, 0, 0), 0.12, 0.04, 0.045), "gold")
    h.box((0, -0.72, 2.02), (0.2, 0.16, 0.08), "P", rnd=0.06)                                 # tuft between the horns
    for s in p.sides():
        chain(h, [(0.36, -0.7, 1.9), (0.66, -0.68, 1.96), (0.9, -0.7, 2.12), (0.98, -0.76, 2.34)],
              [0.12, 0.105, 0.085, 0.055], "gold")                                            # wide gold horns
        ear(p, s, (0.7, -0.66, 1.62), (0.12, 0.07, 0.18), "P", "inner", tilt=80, taper=0.5, motion="twitch")
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.86, 1.22)))
    t.cap((0, 0.86, 1.22), (0, 1.02, 0.86), 0.06, 0.05, "P")
    t.box((0, 1.04, 0.76), (0.09, 0.08, 0.12), "S", rnd=0.04)                                 # navy tuft
    star_ring(p, "Crown", "Body", (0, 0.12, 1.94), 0.36, 7, 0.11, STAR, STAR, base="gold")   # the crown of seven stars
    return p


# ------------------------------------------------------------------------------------------------ Sacred

@species
def PolarisBear():
    """A midnight-navy bear cub walking upright like a teddy bear: sky-blue muzzle, ear insides and paws, the Little
    Dipper's seven stars shining along its back and its long curling tail, the tip star (Polaris) the brightest, and a
    thin gold halo over its head."""
    S_, A = SPEC["PolarisBear"][4], SPEC["PolarisBear"][5]
    p = chunk_pet("PolarisBear", grow=1.0, P2=(60, 82, 170), eye=(10, 10, 22), nose=(22, 28, 66), mouth=(22, 28, 66),
                  face=(70, 96, 186))
    v = torso(p, (0, 0.12, 0.98), (0.5, 0.4, 0.48), belly="P2", rnd=0.3, fat=1)
    for s in p.sides():
        post_leg(p, s, "", 0.27, 0.1, 0.58, 0.21, "P", foot="S", knee=False, ry=0.23, foot_h=0.16)
        nm = side_name(s, "Arm")
        a = sculpt(p, p.part(nm, motion="pound", pivot=(0.5, 0.02, 1.3)), studs="ts")
        a.cap((0.5, 0.02, 1.32), (0.64, -0.1, 0.9), 0.17, 0.16, "P")
        a.ell((0.66, -0.12, 0.8), (0.17, 0.17, 0.16), "S")                                    # sky-blue paw
    BG = glow(p, "Body", A)
    for c in ((-0.26, 0.55, 1.34), (0.24, 0.55, 1.28), (0.28, 0.56, 0.98), (-0.22, 0.56, 1.02)):   # the Dipper's bowl
        star(p, "Body", c, 0.11, A, depth=0.05)
        BG.ell(c, 0.05, "A")
    h = head(p, (0, -0.06, 1.92), (0.56, 0.46, 0.46), rnd=0.3, cheeks=1)
    h.paint(s_box((0, -0.5, 1.98), (0.46, 0.1, 0.22), rnd=0.08), "face")                    # lighter mask round the eyes
    face(p, 0.3, 1.98, EYE, blush="blush")
    muzzle(h, (0, -0.56, 1.74), (0.22, 0.1, 0.14), "S", nose="nose")
    for s in p.sides():
        e = sculpt(p, p.part(side_name(s, "Ear"), parent="Head", motion="twitch", pivot=(0.4, -0.06, 2.26)))
        e.ell((0.44, -0.06, 2.36), (0.17, 0.1, 0.16), "P")
        e.paint(s_ell((0.44, -0.16, 2.34), (0.1, 0.05, 0.1)), "S")
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.48, 0.78)))
    pts = [(0, 0.48, 0.78), (0, 0.8, 0.64), (0, 1.1, 0.76), (0, 1.28, 1.06), (0, 1.32, 1.4)]
    chain(t, pts, [0.16, 0.14, 0.12, 0.1, 0.09], "P")
    TG = glow(p, "Tail", A)
    for c, r in ((pts[1], 0.14), (pts[2], 0.12)):                                             # two stars on the tail
        move(t, TG, s_ell((c[0], c[1], c[2] + r), 0.07), "A")
        star(p, "Tail", (c[0], c[1], c[2] + r + 0.03), 0.12, A, depth=0.05)
    POLE = (255, 255, 236)
    glow(p, "Tail", POLE, "2").ell((0, 1.32, 1.56), 0.1, "A")
    star(p, "Tail", (0, 1.32, 1.6), 0.24, POLE, "2", depth=0.09)                             # Polaris, the brightest
    halo(p, (0, -0.06, 2.72), r=0.36)
    return p


# ------------------------------------------------------------------------------------------------ Divine

@species
def CapricornSeagoat():
    """The sea-goat: a goat with a white fleece front, violet horns curving back, floppy ears and a beard, two front
    legs that paddle, and a teal body that ends in a coiled fish tail with a pale fluke; fins of light on its shoulders
    and a gold halo."""
    S_, A = SPEC["CapricornSeagoat"][4], SPEC["CapricornSeagoat"][5]
    LIGHT = (196, 170, 255)
    p = chunk_pet("CapricornSeagoat", grow=1.0, P2=(30, 160, 146), S2=(214, 226, 228), M=(236, 228, 236),
                  hoof=(96, 66, 150), fin=(170, 244, 230), nose=(120, 96, 120), inner=(255, 206, 220))
    v = sculpt(p, p.part("Body", motion="swim"), studs="ts")
    v.box((0, 0.32, 1.18), (0.44, 0.42, 0.38), "P", rnd=0.26, stud=True)                      # the teal body
    v.box((0, -0.2, 1.36), (0.5, 0.3, 0.38), "S", rnd=0.3, stud=True)                        # the white fleece front
    for x, z in ((0, 1.72), (0.3, 1.64), (0.46, 1.4), (0.46, 1.14)):                          # its curly edge
        for sx in ((1, -1) if x else (1,)):
            v.ell((sx * x, 0.1, z), 0.14, "S")
    for s in p.sides():
        nm = side_name(s, "Arm")                                                               # front legs that paddle
        a = sculpt(p, p.part(nm, motion="wave", pivot=(0.28, -0.3, 1.06)))
        a.cap((0.28, -0.3, 1.06), (0.32, -0.5, 0.68), 0.16, 0.15, "S")
        a.box((0.32, -0.54, 0.56), (0.15, 0.15, 0.09), "hoof", rnd=0.05)
    h = head(p, (0, -0.5, 1.92), (0.44, 0.38, 0.38), pal="S", rnd=0.24)
    face(p, 0.25, 1.98, EYE, blush="blush")
    muzzle(h, (0, -0.9, 1.76), (0.24, 0.1, 0.14), "M", nose="nose", nose_w=0.4)
    h.box((0, -0.8, 1.48), (0.1, 0.08, 0.16), "S2", rnd=0.03, taper=(0.4, 0.8), rot=(180, 0, 0))   # beard
    for s in p.sides():
        chain(h, [(0.18, -0.52, 2.24), (0.26, -0.4, 2.46), (0.3, -0.18, 2.56), (0.32, 0.04, 2.5)],
              [0.09, 0.08, 0.065, 0.045], "A")                                                # violet horns
        ear(p, s, (0.54, -0.46, 1.98), (0.09, 0.06, 0.18), "S", "inner", tilt=104, taper=0.5, motion="twitch")
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.62, 1.1)), studs="ts")
    pts, rad = [], []
    for i in range(15):                                                                        # the coiled fish tail
        u = i / 14
        a = math.radians(-34 + 400 * u)
        R = 0.5 - 0.36 * u
        pts.append((0, 0.9 + R * math.sin(a), 0.66 + R * math.cos(a)))
        rad.append(0.27 - 0.16 * u)
    chain(t, pts, rad, "P")
    for c, r in zip(pts[2::3], rad[2::3]):
        t.paint(s_ell(c, 0.7 * r), "P2", only="P")                                             # darker scale bands
    e0 = pts[-1]
    for s in p.sides():                                                                        # the fluke, two lobes
        t.cap(e0, (0.3, e0[1] + 0.06, e0[2] + 0.08), 0.07, 0.12, "fin", flat=(1, 1, 0.4))
    light_wings(p, (0.38, 0.0, 1.52), [((0.8, 0.36, 2.02), 0.15), ((0.98, 0.44, 1.7), 0.13), ((0.84, 0.62, 1.46), 0.11)],
                LIGHT, flat=(1.0, 1.0, 0.5))
    halo(p, (0, -0.52, 2.76), r=0.3)
    return p


# ------------------------------------------------------------------------------------------------ Celestial

@species
def AriesRam():
    """The Ram sign: a ram lamb with a ball of golden fleece for a body, a cream face and legs, rose spiral horns, the
    Aries stars joined by lines across its fleece and one star circling over its back."""
    S_, A = SPEC["AriesRam"][4], SPEC["AriesRam"][5]
    STAR = (255, 255, 240)
    p = chunk_pet("AriesRam", grow=1.0, F2=(240, 180, 48), hoof=(120, 70, 84), A2=(222, 78, 98), nose=(170, 104, 110),
                  S2=(242, 222, 192), inner=(255, 186, 192))
    c0, rr = (0, 0.2, 1.04), (0.62, 0.66, 0.5)
    v = torso(p, c0, (0.58, 0.62, 0.46), rnd=0.4, fat=1)
    k = 0
    for el in (-20, 15, 45, 75):                                                               # fleece puffs
        n = {-20: 10, 15: 10, 45: 8, 75: 4}[el]
        for i in range(n):
            az = math.radians(360 * i / n + 18 * (el > 0))
            e = math.radians(el)
            c = (c0[0] + rr[0] * math.cos(e) * math.cos(az), c0[1] + rr[1] * math.cos(e) * math.sin(az),
                 c0[2] + rr[2] * math.sin(e))
            v.ell(c, 0.19, "P" if k % 3 else "F2")
            k += 1
    v.ell((0, 0.2, 1.62), 0.2, "P")
    legs(p, x=0.3, yf=-0.14, yh=0.56, top=0.62, r=0.18, pal="S", foot="hoof", toes=False, foot_h=0.12)
    CG = glow(p, "Body", STAR)
    bold_constellation(v, CG, [(0, 5), (5, 0), (11, 0), (15, 4)], 0.2, 1.12, "sides", big=(1,), grow=1.6)
    h = head(p, (0, -0.76, 1.5), (0.44, 0.38, 0.4), pal="S", rnd=0.24, cheeks=1)
    face(p, 0.26, 1.52, EYE, blush="blush")
    muzzle(h, (0, -1.16, 1.3), (0.26, 0.1, 0.15), "S2", nose_w=0.5)
    h.ell((0, -0.7, 1.9), (0.34, 0.28, 0.14), "P")                                            # fleece cap
    for x in (-0.18, 0.0, 0.18):
        h.ell((x, -0.92, 1.92), 0.11, "P")
    for s in p.sides():
        pts, rad = [], []
        for i in range(12):                                                                    # a rose spiral horn
            u = i / 11
            a = math.radians(-20 + 330 * u)
            R = 0.34 - 0.2 * u
            pts.append((0.46 + 0.32 * u, -0.6 + R * math.sin(a), 1.6 + R * math.cos(a)))
            rad.append(0.12 - 0.065 * u)
        chain(h, pts, rad, "A")
        for c, r in zip(pts[1::2], rad[1::2]):
            h.paint(s_ell(c, 1.05 * r), "A2", only="A")
        ear(p, s, (0.58, -0.62, 1.32), (0.1, 0.06, 0.15), "S", "inner", tilt=118, taper=0.5, motion="twitch")
    t = sculpt(p, p.part("Tail", motion="wag", pivot=(0, 0.84, 1.2)))
    t.ell((0, 0.92, 1.16), (0.16, 0.13, 0.18), "P")
    orbit_star(p, (0, 0.42, 2.0), 0.5, STAR, r=0.2)
    return p


# ------------------------------------------------------------------------------------------------ Secret

@species
def ZenithGiraffe():
    """The Secret of the pantheon: a peach-orange giraffe calf whose neck is twice as tall as its body. Its spots are
    glowing white stars joined into constellations up its neck and over its flanks, its two short horns end in stars,
    and a ring of stars turns round its head."""
    S_, A = SPEC["ZenithGiraffe"][4], SPEC["ZenithGiraffe"][5]
    STAR = (255, 255, 255)
    p = chunk_pet("ZenithGiraffe", grow=1.0, C=(255, 230, 204), hoof=(110, 72, 64), M=(255, 222, 190),
                  nose=(150, 90, 70), inner=(255, 200, 180), mane=(206, 110, 66), horn=(255, 206, 160), gem=(200, 244, 255))
    v = torso(p, (0, 0.22, 1.02), (0.44, 0.56, 0.38), belly="C")
    legs(p, x=0.28, yf=-0.14, yh=0.6, top=0.74, r=0.16, foot="hoof", toes=False, foot_h=0.14)
    BG = glow(p, "Body", STAR)
    constellation(v, BG, [(0, 0), (6, 4), (12, 0), (16, 4)], 0.24, 1.08, "sides", big=(1,))
    H = p.part("Head", motion="nod", pivot=(0, -0.26, 1.3))
    h = sculpt(p, H, studs="ts")
    h.cap((0, -0.24, 1.16), (0, -0.38, 2.0), 0.26, 0.23, "P")                                 # the long neck
    h.cap((0, -0.38, 2.0), (0, -0.48, 2.64), 0.23, 0.21, "P")
    for z in (1.5, 1.74, 1.98, 2.22, 2.46):                                                    # short mane
        u = (z - 1.16) / 1.48
        h.box((0, -0.24 - 0.24 * u + 0.26 - 0.05 * u - 0.02, z), (0.05, 0.06, 0.1), "mane", rnd=0.02)
    block(h, (0, -0.62, 2.92), (0.42, 0.42, 0.34), "P", 0.24)
    h.box((0, -0.64, 2.74), (0.46, 0.36, 0.16), "P", rnd=0.14, stud=True)                    # cheeks
    face(p, 0.24, 3.0, EYE, blush="blush")
    muzzle(h, (0, -1.1, 2.7), (0.24, 0.12, 0.12), "M", nose_w=0.5)
    HG = glow(p, "Head", STAR)
    constellation(h, HG, [(0, 0), (0, 6), (4, 10), (4, 17)], -0.38, 2.0, "sides", big=(2,))
    for s in p.sides():
        h.cap((0.16, -0.56, 3.2), (0.18, -0.56, 3.5), 0.065, 0.055, "horn")                  # ossicones
        star(p, "Head", (0.18, -0.56, 3.62), 0.13, A, "2", depth=0.05)
        glow(p, "Head", A, "2").ell((0.18, -0.56, 3.58), 0.065, "A")
        ear(p, s, (0.56, -0.52, 3.06), (0.1, 0.06, 0.17), "P", "inner", tilt=72, taper=0.4, motion="twitch")
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.78, 1.2)))
    t.cap((0, 0.78, 1.2), (0, 0.9, 0.82), 0.05, 0.045, "P")
    t.box((0, 0.92, 0.72), (0.08, 0.07, 0.11), "mane", rnd=0.04)
    star_ring(p, "Crown", "Head", (0, -0.62, 3.4), 0.5, 7, 0.11, A, STAR, base="gem", w=0.028)   # the ring of stars
    return p
