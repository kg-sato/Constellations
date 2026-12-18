"""Section 13, Chrono Sanctum (Day 18, wave 3; fat and cute, see tools/art/chunk.py): ClockworkCuckoo, BygoneDodo,
PendulumAnkylo, DialTriceratops, SabreCub, MillenniumCrane, ParadoxPtero, EpochMammoth, RelicPlesio
(docs/DAY17_SECTIONS_PETS_DESIGN.md 2.2). Animals time forgot, in a dusk desert of brass, pale sand and verdigris
turquoise; the glowing pieces are sand, clock gems and star light. The rarity marks come from marks.py: this section is
the first to use the Eternal, Cosmic and Supreme helpers (eternal_loop, space_window + planets, supreme_regalia +
rainbow_edges). `spin` turns a part about the vertical axis only, so the hands that turn lie level (the mammoth's
tower); the hands on the triceratops' upright frill are sculpted on."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chunk import *          # noqa: F401,F403,E402
from walkers import legs, lock          # noqa: E402
from winged import side_name, chain, plate, finger, bird_leg, folded_wing, bat_wing          # noqa: E402
from round import glow, move, turns, s_slab, s_dome          # noqa: E402
from marks import (halo, orbit_star, star_rows, eternal_loop, space_window, planets, supreme_regalia,          # noqa: E402
                   rainbow_edges)

BRASS = (206, 150, 60)           # clock cases, pendulum rods, studs
BRASS2 = (150, 100, 44)          # their shaded half
SAND = (255, 214, 110)           # glowing sand
RING = [".GGGG.",                # a glowing ring round a dark eye (a face too dark for a plain eye)
        "GWW##G",
        "GWW##G",
        "G####G",
        "G####G",
        ".GGGG."]
CLOCK = ["..iiiii..",            # a small clock face: ivory, two gold hands at twelve and three
         ".iiigiii.",
         "iiiigiiii",
         "iiiigiiii",
         "iiiitgggi",
         "iiiiiiiii",
         "iiiiiiiii",
         ".iiiiiii.",
         "..iiiii.."]


# ------------------------------------------------------------------------------------------------ Eternal

@species
def MillenniumCrane():
    """A white crane on long dark legs: a thick S-curved neck with a black throat, a long pale-gold beak, a small gold
    crown, folded wings with black tips and a drooping black tail bustle. It stands inside a ribbon of glowing sand
    that loops round its legs without end (the Eternal mark)."""
    A = SPEC["MillenniumCrane"][5]
    p = chunk_pet("MillenniumCrane", grow=1.0, P2=(222, 228, 244), leg=(74, 72, 94), beak=(240, 200, 110),
                  beak2=(200, 150, 70))
    v = torso(p, (0, 0.12, 1.34), (0.42, 0.52, 0.34), rnd=0.3, fat=1)
    v.paint(s_fn((-2, -2, 0), (2, 2, 1.12), lambda X, Y, Z: Z < 1.1), "P2")                    # shaded underside
    for s in p.sides():
        L = bird_leg(p, s, 0.19, 0.12, 1.08, 0.085, "leg", "leg")
        L.ell((0.19, 0.12, 0.56), 0.115, "leg")                                               # the knee
    for s in p.sides():
        nm = side_name(s)
        w = sculpt(p, p.part(nm, motion="flap", pivot=(0.42, -0.1, 1.48)), studs="ts")
        folded_wing(p, w, glow(p, nm, (255, 255, 255)), (-0.12, 1.46), 0.42, [(a, L_, 0.15, [(1.0, "S"), (0.6, pal)])
                    for a, L_, pal in ((-8, 0.92, "P"), (-30, 0.86, "P2"), (-54, 0.7, "P"))], (0.2, 0.18, "P"))
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.58, 1.44)), studs="ts")
    for a, k in ((-26, 0.88), (26, 0.88), (0, 1.0)):                                          # the drooping bustle
        with p.at((0, 0.56, 1.46), (0, 0, a)):
            chain(t, [(0, 0, 0), (0, 0.3 * k, 0.16 * k), (0, 0.56 * k, 0.08 * k), (0, 0.7 * k, -0.2 * k)],
                  [0.15, 0.17, 0.15, 0.09], "S", flat=(0.6, 1, 1))
    t.paint(s_ell((0, 0.56, 1.46), 0.3), "P")                                                 # white at its root
    H = p.part("Head", motion="nod", pivot=(0, -0.3, 1.52))
    h = sculpt(p, H, studs="ts")
    chain(h, [(0, -0.28, 1.44), (0, -0.62, 1.84), (0, -0.5, 2.24), (0, -0.48, 2.54)], [0.23, 0.18, 0.17, 0.18], "P")
    h.paint(s_fn((-1, -2, 1.7), (1, 0, 2.5), lambda X, Y, Z: (Z > 1.74) & (Z < 2.42) & (Y < -0.52)), "S")   # black throat
    block(h, (0, -0.58, 2.74), (0.36, 0.38, 0.3), "P", 0.24)
    face(p, 0.21, 2.76, EYE, blush="blush")
    h.cap((0, -0.9, 2.66), (0, -1.52, 2.58), 0.11, 0.035, "beak", flat=(0.8, 1, 0.9))          # the long beak
    h.paint(s_box((0, -1.2, 2.55), (0.2, 0.4, 0.045)), "beak2", only="beak")
    h.box((0, -0.56, 3.07), (0.2, 0.2, 0.045), "A", rnd=0.02)                                 # the gold crown
    for x, y in ((0, -0.72), (0.15, -0.5), (-0.15, -0.5)):
        h.box((x, y, 3.17), (0.05, 0.05, 0.07), "A", taper=(0.4, 0.4))
    eternal_loop(p, (0, 0.12, 0.6), 1.0, A, kind="sand")
    return p


# ------------------------------------------------------------------------------------------------ Cosmic

@species
def ParadoxPtero():
    """An amber pterosaur chick: an ivory belly, a long toothless beak, a tall crest sweeping back from its head with
    a lime edge, and skin wings on amber arms and fingers whose skins are windows to a starry sky, framed in lime
    light. Two small planets circle under it, one of them ringed (the Cosmic mark)."""
    A = SPEC["ParadoxPtero"][5]
    p = chunk_pet("ParadoxPtero", grow=1.0, P2=(226, 118, 44), mem=(40, 30, 80), claw=(110, 70, 50),
                  beak=(250, 226, 170), beak2=(226, 190, 130))
    q = p.pitch
    v = torso(p, (0, 0.14, 1.0), (0.52, 0.54, 0.44), belly="S", motion="hover")
    for s in p.sides():
        bird_leg(p, s, 0.27, 0.1, 0.58, 0.16, "P", "P2", "claw")
    h = head(p, (0, -0.3, 1.82), (0.5, 0.44, 0.4))
    face(p, 0.3, 1.88, EYE, blush="blush")
    h.cap((0, -0.66, 1.72), (0, -1.5, 1.58), 0.2, 0.05, "beak", flat=(0.8, 1, 0.8))            # the long beak
    h.paint(s_fn((-1, -2, 1), (1, 0, 1.66), lambda X, Y, Z: Z < 1.62 - 0.1 * (Y + 0.7)), "beak2", only="beak")
    h.cap((0, -0.2, 2.1), (0, 0.66, 2.8), 0.22, 0.07, "P", flat=(0.45, 1, 1))                  # the tall crest
    h.paint(s_fn((-1, 0.3, 2.3), (1, 1.2, 3.2), lambda X, Y, Z: Y > 0.34), "A", only="P")                       # its lime tip
    for s in p.sides():
        nm = side_name(s)
        w = sculpt(p, p.part(nm, motion="flap", pivot=(0.48, 0.2, 1.3)), studs="ts")
        root, wrist = (0.48, 1.3), (1.0, 2.08)
        bat_wing(p, w, root, wrist, [(1.95, 2.3), (1.72, 1.2)], (0.48, 0.92), 0.22, [(9, "mem")], arm="P", bone="P2")
        w.add(plate(p, finger(wrist, (1.08, 2.34), 0.1, 0.05), 0.22 - 2 * q, 6), "S")           # the wrist claw
        space_window(p, w, only="mem", rim=A)
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.66, 0.96)))
    t.cap((0, 0.62, 0.96), (0, 1.0, 0.9), 0.16, 0.08, "P")
    t.box((0, 1.08, 0.9), (0.14, 0.1, 0.03), "P2", rnd=0.02)                                   # its little vane
    planets(p, (0, 0.14, 0.5), 1.05, [(A, (255, 244, 200)), ((255, 120, 170), None)], r=(0.26, 0.19))
    return p


# ------------------------------------------------------------------------------------------------ Supreme

@species
def EpochMammoth():
    """An obsidian-black woolly mammoth calf: a domed head with turquoise ring eyes and small ears held out, a thick
    trunk that curls up at its tip, gold tusks curled like clock hands, gold feet and a gold blanket on its back that
    carries a small black clock tower with a gold roof and four clock faces; two gold clock hands turn on the spire.
    A gold crown and two halos float over its head and thin rainbow lines run along its edges (the Supreme mark): the
    ear rims, the hem of its coat and the corners of the tower."""
    A = SPEC["EpochMammoth"][5]
    p = chunk_pet("EpochMammoth", grow=1.0, P2=(74, 62, 90), ivory=(250, 244, 226), eye=(8, 6, 14),
                  blush=(120, 90, 150), mouth=(120, 100, 140))
    q = p.pitch
    v = torso(p, (0, 0.26, 1.02), (0.64, 0.72, 0.52), rnd=0.26, fat=1)
    v.box((0, 0.26, 0.74), (0.7, 0.7, 0.16), "P")                                              # the coat's sharp hem
    v.box((0, 0.36, 1.57), (0.42, 0.42, 0.04), "S")                                            # gold blanket
    T0 = (0, 0.36)                                                                             # the tower's axis
    v.box((T0[0], T0[1], 1.96), (0.275, 0.275, 0.36), "P")                                     # the clock tower
    v.box((T0[0], T0[1], 2.35), (0.33, 0.33, 0.035), "S")                                      # its cornice
    v.box((T0[0], T0[1], 2.52), (0.3, 0.3, 0.14), "S", taper=(0.2, 0.2))                       # the roof
    for sd, a in (("front", T0[0]), ("back", T0[0]), ("left", T0[1]), ("right", T0[1])):
        v.stamp(CLOCK, a, 2.0, pal={"i": "ivory", "g": "S", "t": "A"}, side=sd)
    legs(p, x=0.4, yf=-0.2, yh=0.74, top=0.58, r=0.24, knee=False, foot="S", foot_h=0.14)
    h = head(p, (0, -0.72, 1.44), (0.56, 0.44, 0.5), rnd=0.26)
    h.box((0, -0.64, 1.96), (0.4, 0.34, 0.1), "P", rnd=0.08)                                   # the domed crown of the head
    face(p, 0.31, 1.56, RING, glow=A)
    chain(h, [(0, -1.08, 1.3), (0, -1.38, 0.94), (0, -1.5, 0.54), (0, -1.74, 0.4), (0, -1.92, 0.62)],
          [0.24, 0.2, 0.17, 0.15, 0.13], "P")                                                  # the trunk
    h.paint(s_ell((0, -1.92, 0.62), 0.16), "P2")
    for s in p.sides():
        chain(h, [(0.36, -1.04, 1.12), (0.58, -1.44, 0.86), (0.72, -1.8, 0.96), (0.68, -2.0, 1.26),
                  (0.52, -2.04, 1.5)], [0.12, 0.11, 0.095, 0.075, 0.05], "S")                  # the curled gold tusks
        h.box((0.74, -0.52, 1.64), (0.2, 0.055, 0.24), "P")                                    # small ears held out
        rainbow_edges(p, h, s_box((0.78, -0.52, 1.64), (0.2, 0.12, 0.3)))
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.96, 1.2)))
    t.cap((0, 0.96, 1.2), (0, 1.12, 0.84), 0.07, 0.06, "P")
    t.box((0, 1.14, 0.74), (0.09, 0.08, 0.1), "P2", rnd=0.04)
    rainbow_edges(p, v, s_box((0, 0.26, 0.6), (0.9, 0.9, 0.05)))                               # the hem
    rainbow_edges(p, v, s_box((T0[0], T0[1], 1.96), (0.32, 0.32, 0.33)), only="P")             # the tower's corners
    c = (T0[0], T0[1], 2.74)
    C = sculpt(p, p.part("Core", motion="spin", pivot=c))                                      # the hands on the spire
    C.cyl((c[0], c[1], 2.69), 0.05, 0.14, "S")
    C.box((c[0], c[1] - 0.2, c[2]), (0.045, 0.24, 0.03), "S")                                  # the long hand
    C.box((c[0] + 0.14, c[1], c[2]), (0.17, 0.045, 0.03), "S")                                 # the short hand
    C.box((c[0], c[1] - 0.44, c[2]), (0.09, 0.06, 0.03), "S", taper=(1, 1))
    glow(p, "Core", A).ell((c[0], c[1], c[2] + 0.07), 0.07, "A")
    turns(p, "Core")
    supreme_regalia(p, (0, -0.7, 2.06 + q), r=0.28)
    return p


# ------------------------------------------------------------------------------------------------ Legendary

@species
def ClockworkCuckoo():
    """A teal cuckoo with a cream breast, a gold beak and darker folded wings, wearing a wooden cuckoo-clock house on
    its back (the Legendary outline part): brown walls, a red gable roof and a glowing clock face on its back wall. Its
    tail is a brass pendulum, a rod reaching back and down to a round bob, that swings."""
    A = SPEC["ClockworkCuckoo"][5]
    p = chunk_pet("ClockworkCuckoo", grow=1.0, P2=(34, 150, 166), wood=(166, 108, 64), wood2=(118, 74, 48),
                  roof=(206, 84, 66), brass=BRASS, brass2=BRASS2, beak=(255, 196, 80), leg=(240, 170, 70))
    v = torso(p, (0, 0.1, 0.94), (0.56, 0.56, 0.44), belly="S")
    for s in p.sides():
        bird_leg(p, s, 0.28, 0.06, 0.54, 0.16, "leg", "leg")
    v.box((0, 0.72, 0.92), (0.2, 0.16, 0.08), "P2", rnd=0.04)                                  # a stub of tail feathers
    HY = 0.6                                                                                   # the clock house
    v.box((0, HY, 1.42), (0.42, 0.34, 0.04), "wood2")
    v.box((0, HY, 1.74), (0.36, 0.3, 0.3), "wood")
    v.box((0, HY, 2.22), (0.48, 0.4, 0.2), "roof", taper=(0.12, 1.0))                          # gable roof, ridge fore and aft
    v.paint(s_box((0, HY, 2.03), (0.6, 0.6, 0.03)), "S", only="roof")                          # cream eaves
    G = glow(p, "Body", A)
    v.stamp([r.replace("g", ".").replace("t", ".") for r in CLOCK], 0, 1.76, {"i": "A"}, G, side="back", grow=1.0)
    BF = sculpt(p, p.face("Body"), ao=0.0, studs="")
    BF.box((0, HY + 0.31, 1.86), (0.03, 0.03, 0.1), "wood2")                                   # the hands, on the glow
    BF.box((0.08, HY + 0.31, 1.76), (0.09, 0.03, 0.03), "wood2")
    for s in p.sides():
        v.box((0.37, HY, 1.74), (0.03, 0.1, 0.12), "wood2")                                    # a shuttered window
    h = head(p, (0, -0.24, 1.76), (0.56, 0.48, 0.44))
    h.paint(s_box((0, -0.7, 1.56), (0.4, 0.2, 0.16), rnd=0.08), "S")                           # cream cheeks and throat
    face(p, 0.31, 1.82, EYE_BOX, blush="blush")
    h.box((0, -0.8, 1.64), (0.15, 0.13, 0.1), "beak", rnd=0.04)
    h.box((0, -0.94, 1.6), (0.09, 0.06, 0.08), "beak")
    h.box((0, -0.3, 2.24), (0.13, 0.18, 0.06), "P2", rnd=0.04)                                 # a small crest
    for s in p.sides():
        nm = side_name(s)
        w = sculpt(p, p.part(nm, motion="flap", pivot=(0.56, -0.2, 1.14)), studs="ts")
        folded_wing(p, w, glow(p, nm, (255, 255, 255)), (-0.14, 1.1), 0.56, [(a, L_, 0.16, [(1.0, "S"), (0.84, pal)])
                    for a, L_, pal in ((-8, 0.9, "P2"), (-30, 0.86, "P"), (-55, 0.72, "P2"))], (0.22, 0.2, "P"))
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.86, 1.36)))                       # the pendulum
    t.cap((0, 0.86, 1.38), (0, 1.34, 0.76), 0.05, 0.05, "brass")
    t.ell((0, 1.4, 0.66), (0.21, 0.1, 0.21), "brass")
    t.paint(s_ell((0, 1.4, 0.66), (0.12, 0.2, 0.12)), "brass2")
    return p


# ------------------------------------------------------------------------------------------------ Mythic

@species
def BygoneDodo():
    """A round slate-blue dodo: a cream face and belly, a big pale beak with a bulbous hooked gold tip, tiny wings,
    yellow legs, a brass pocket watch hanging on a chain round its neck and a curly tail tuft of glowing sand. A small
    gold gear turns on its head like a crown (the Mythic mark)."""
    A = SPEC["BygoneDodo"][5]
    p = chunk_pet("BygoneDodo", grow=1.0, P2=(116, 138, 178), beak=(238, 226, 186), beak2=(232, 176, 84),
                  leg=(240, 190, 90), brass=BRASS, brass2=BRASS2, ivory=(255, 250, 236))
    v = torso(p, (0, 0.14, 1.0), (0.64, 0.64, 0.52), belly="S", rnd=0.36, fat=2)
    for s in p.sides():
        bird_leg(p, s, 0.3, 0.1, 0.52, 0.18, "leg", "leg")
        v.cap((0.4, -0.42, 1.46), (0.06, -0.56, 1.26), 0.04, 0.04, "brass")                    # the watch chain
    v.cyl((0, -0.56, 1.04), 0.22, 0.14, "brass", rot=(90, 0, 0))                               # the pocket watch
    v.cyl((0, -0.61, 1.04), 0.16, 0.1, "ivory", rot=(90, 0, 0))
    v.box((0, -0.56, 1.3), (0.06, 0.05, 0.05), "brass2")                                       # its crown stem
    v.stamp([".g..", ".g..", ".ggg"], 0.03, 1.07, {"g": "brass2"})
    h = head(p, (0, -0.36, 1.9), (0.5, 0.46, 0.42), rnd=0.26)
    h.paint(s_box((0, -0.84, 1.84), (0.38, 0.1, 0.3), rnd=0.1), "S")                           # cream face
    face(p, 0.28, 1.98, EYE, blush="blush")
    h.box((0, -0.98, 1.76), (0.2, 0.22, 0.16), "beak", rnd=0.07)                               # the big beak
    h.box((0, -1.24, 1.72), (0.22, 0.13, 0.2), "beak2", rnd=0.09)                              # its bulbous tip
    h.box((0, -1.3, 1.48), (0.1, 0.07, 0.07), "beak2", rnd=0.03)                               # the hook
    h.stamp(["n....n"], 0, 1.84, {"n": "brass2"})
    for s in p.sides():
        w = sculpt(p, p.part(side_name(s), motion="flap", pivot=(0.66, 0.0, 1.22)), studs="ts")
        w.box((0.74, 0.06, 1.12), (0.1, 0.22, 0.17), "P2", rnd=0.07)                           # tiny wings
        w.box((0.76, 0.26, 0.98), (0.08, 0.1, 0.09), "S", rnd=0.04)
    c = (0, -0.36, 2.42)
    C = sculpt(p, p.part("Crown", parent="Head", motion="spin", pivot=c), studs="")            # the gear crown
    C.cyl(c, 0.23, 0.1, "A")
    for k in range(8):
        a = math.radians(45 * k)
        C.box((c[0] + 0.26 * math.cos(a), c[1] + 0.26 * math.sin(a), c[2]), (0.07, 0.06, 0.05), "A", rot=(0, 0, 45 * k))
    C.cut(s_cyl(c, 0.1, 0.4))
    glow(p, "Crown", (64, 224, 200)).ell(c, (0.09, 0.09, 0.07), "A")                           # its jewel
    t = sculpt(p, p.part("Tail", motion="wag", pivot=(0, 0.74, 1.2)))
    t.ell((0, 0.82, 1.2), 0.17, "P2")
    chain(glow(p, "Tail", SAND), [(0, 0.9, 1.3), (0, 1.1, 1.46), (0, 1.14, 1.72), (0, 0.96, 1.88), (0, 0.78, 1.78)],
          [0.15, 0.14, 0.12, 0.1, 0.08], "A")                                                  # the curl of glowing sand
    turns(p, "Crown")
    return p


# ------------------------------------------------------------------------------------------------ Sacred

@species
def PendulumAnkylo():
    """A low, wide deep-teal ankylosaur: a darker armoured dome with rows of brass studs and ivory spikes along its
    rim, a small head with a lighter mask, a brass beak and two little horns, four stumpy legs, and a tail whose club
    is a brass pendulum bob with a turquoise jewel; a thin gold halo floats over its head (the Sacred mark)."""
    A = SPEC["PendulumAnkylo"][5]
    p = chunk_pet("PendulumAnkylo", grow=1.0, P2=(14, 82, 94), belly=(150, 206, 196), face=(56, 156, 164),
                  horn=(244, 232, 200), brass2=BRASS2, eye=(6, 18, 24), blush=(255, 150, 150))
    v = sculpt(p, p.part("Body", motion="breathe"), studs="ts")
    v.box((0, 0.2, 0.7), (0.64, 0.74, 0.3), "P", rnd=0.24, stud=True)
    v.paint(s_fn((-2, -2, 0), (2, 2, 0.54), lambda X, Y, Z: Z < 0.52), "belly")
    dc, dr = (0, 0.2, 0.86), (0.7, 0.8, 0.44)
    v.add(s_dome(dc, dr, 0.74), "P2", stud=True)                                               # the armoured dome
    for y in (-0.36, -0.04, 0.28, 0.6):
        for x in (-0.36, -0.12, 0.12, 0.36):                                                   # brass studs
            z = dc[2] + dr[2] * max(1 - (x / dr[0]) ** 4 - ((y - 0.12) / dr[1]) ** 4, 0) ** (1 / 2.3)
            v.box((x, 0.08 + y, z), (0.055, 0.055, 0.055), "S")
    for s in p.sides():
        for y in (-0.3, 0.04, 0.38, 0.72):                                                     # spikes along the rim
            v.box((0.76, y, 0.8), (0.07, 0.07, 0.12), "horn", taper=(0.3, 0.3), rot=(0, 90, 0))
    legs(p, x=0.42, yf=-0.24, yh=0.66, top=0.46, r=0.2, knee=False, foot="P2", foot_h=0.12)
    h = head(p, (0, -0.82, 0.8), (0.42, 0.32, 0.3), rnd=0.2, cheeks=1, pivot=(0, -0.54, 0.72))
    h.paint(s_box((0, -1.12, 0.86), (0.36, 0.1, 0.17), rnd=0.06), "face", only="P")            # lighter mask
    face(p, 0.22, 0.88, EYE, blush="blush")
    h.box((0, -1.17, 0.66), (0.2, 0.08, 0.09), "S", rnd=0.04)                                  # brass beak
    h.box((0, -0.78, 1.12), (0.34, 0.26, 0.04), "P2", rnd=0.03, stud=True)                     # head plate
    for s in p.sides():
        h.box((0.4, -0.6, 1.1), (0.08, 0.08, 0.1), "horn", taper=(0.4, 0.4), rot=(0, 35, 0))
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.92, 0.74)), studs="ts")
    t.cap((0, 0.9, 0.74), (0, 1.3, 0.7), 0.2, 0.13, "P")
    t.cap((0, 1.3, 0.7), (0, 1.56, 0.7), 0.07, 0.07, "S")                                      # the pendulum rod
    t.ell((0, 1.76, 0.7), (0.28, 0.22, 0.28), "S")                                             # and its bob
    t.paint(s_fn((-1, 1.4, 0.3), (1, 2.1, 1.1), lambda X, Y, Z: X * X + (Z - 0.7) ** 2 > 0.21 ** 2), "brass2", only="S")
    glow(p, "Tail", A).ell((0, 1.76, 0.7), (0.11, 0.26, 0.11), "A")
    halo(p, (0, -0.82, 1.46), r=0.28)
    return p


# ------------------------------------------------------------------------------------------------ Divine

@species
def DialTriceratops():
    """A mint triceratops calf: an ivory beak, a short nose horn and two long brow horns, and a round upright frill
    that is a clock face: an ivory dial in a mint rim with twelve glowing blue gems for the hours and two brass hands
    on both faces. Rays of light stand round the frill like a sun and a gold halo floats over its head (the Divine
    mark: halo + collar of light)."""
    A = SPEC["DialTriceratops"][5]
    LIGHT = (255, 244, 190)
    p = chunk_pet("DialTriceratops", grow=1.0, P2=(70, 196, 140), horn=(255, 250, 236), beak=(250, 238, 210),
                  brass=BRASS, mouth=(60, 130, 100))
    v = torso(p, (0, 0.3, 0.92), (0.58, 0.68, 0.46), belly="S")
    legs(p, x=0.36, yf=-0.14, yh=0.68, top=0.54, r=0.22, foot="P2", foot_h=0.14)
    h = head(p, (0, -0.74, 1.28), (0.5, 0.42, 0.42), rnd=0.24, pivot=(0, -0.4, 1.06))
    FX, FY, FZ, FR = 0.0, -0.24, 1.66, 0.8                                                     # the frill: centre, radius
    h.cyl((FX, FY, FZ), FR, 0.13, "P", rot=(90, 0, 0))
    h.cyl((FX, FY, FZ), FR - 0.13, 0.17, "S", rot=(90, 0, 0))                                  # the dial, a step proud
    h.box((FX, FY, FZ + 0.26), (0.045, 0.115, 0.26), "brass")                                  # the long hand, at twelve
    h.box((FX + 0.16, FY, FZ + 0.095), (0.045, 0.115, 0.19), "brass", rot=(0, 60, 0))          # the short hand, at two
    h.cyl((FX, FY, FZ), 0.08, 0.26, "brass", rot=(90, 0, 0))
    HG, RG = glow(p, "Head", A), glow(p, "Head", LIGHT, "2")
    for k in range(12):
        a = math.radians(30 * k)
        HG.box((FX + 0.57 * math.sin(a), FY, FZ + 0.57 * math.cos(a)), (0.055, 0.11, 0.055), "A")   # the hour gems
        b = math.radians(30 * k + 15)
        sx, cz = math.sin(b), math.cos(b)
        if FZ + FR * cz > 1.34 or abs(FR * sx) > 0.7:                                          # not inside the shoulders
            RG.cap((FX + (FR - 0.03) * sx, FY, FZ + (FR - 0.03) * cz), (FX + (FR + 0.22) * sx, FY, FZ + (FR + 0.22) * cz),
                   0.085, 0.035, "A", flat=(1, 0.7, 1))                                        # the rays of light
    face(p, 0.3, 1.36, EYE, blush="blush")
    h.box((0, -1.2, 1.12), (0.22, 0.1, 0.14), "beak", rnd=0.06)                                # the beak
    h.box((0, -1.28, 0.98), (0.1, 0.06, 0.07), "beak", rnd=0.03)
    h.stamp(["m......m", ".mmmmmm."], 0, 1.02, {"m": "mouth"})
    h.cap((0, -1.14, 1.34), (0, -1.3, 1.6), 0.1, 0.045, "horn")                                # nose horn
    for s in p.sides():
        h.cap((0.27, -1.06, 1.62), (0.36, -1.5, 1.98), 0.1, 0.04, "horn")                      # brow horns
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.94, 0.94)), studs="ts")
    t.cap((0, 0.9, 0.94), (0, 1.42, 0.74), 0.24, 0.1, "P")
    halo(p, (0, -0.78, 1.98), r=0.27)
    return p


# ------------------------------------------------------------------------------------------------ Celestial

HOUR = ["GGGGG",
        ".GGG.",
        "..G..",
        ".GGG.",
        "GGGGG"]


def hour_rows(marks, lines=None):
    """marks.star_rows with an hourglass (HOUR) drawn at every star instead of a dot"""
    rows = [list(r) for r in star_rows(marks, lines, big=range(len(marks)))]
    c0, r0 = min(x for x, _ in marks) - 2, min(y for _, y in marks) - 2
    for x, y in marks:
        for i, row in enumerate(HOUR):
            for j, ch in enumerate(row):
                rows[y - r0 - 2 + i][x - c0 - 2 + j] = ch
    return ["".join(r) for r in rows]


@species
def SabreCub():
    """A cream-gold sabre-tooth cub: an ivory muzzle, chest and paws, round ears, cheek ruffs, two long ivory fangs
    hanging past its chin, darker stripes on its back and a bobtail. Glowing turquoise hourglass marks joined by star
    lines cross its flanks, one more sits on its brow, and one star circles over its back (the Celestial mark)."""
    A = SPEC["SabreCub"][5]
    STAR = (255, 255, 236)
    p = chunk_pet("SabreCub", grow=1.0, D=(232, 168, 84), nose=(130, 74, 74), inner=(255, 190, 170),
                  tooth=(255, 252, 240), mouth=(130, 76, 64))
    v = torso(p, (0, 0.2, 0.86), (0.55, 0.6, 0.46), belly="S")
    for y in (-0.06, 0.24, 0.54):
        v.paint(s_box((0, y, 1.3), (0.36, 0.05, 0.12)), "D", only="P")                         # stripes on the back
    legs(p, foot="S", foot_h=0.16)
    G = glow(p, "Body", A)
    rows = hour_rows([(0, 8), (8, 0), (16, 8)])
    v.stamp(rows, 0.22, 0.86, {"G": "A"}, G, side="left", grow=1.0)
    v.stamp(rows, 0.22, 0.86, {"G": "A"}, G, mirror=True, side="right", grow=1.0)
    h = head(p, (0, -0.54, 1.54), (0.6, 0.46, 0.46))
    for s in p.sides():
        lock(h, (0.66, -0.5, 1.36), (0.2, 0.17, 0.19), 108, "S")                               # cheek ruff
        h.box((0.44, -0.5, 2.08), (0.18, 0.11, 0.17), "P", rnd=0.09)                           # round ears
        h.paint(s_box((0.44, -0.6, 2.07), (0.1, 0.06, 0.09), rnd=0.03), "inner")
    face(p, 0.34, 1.64, EYE, blush="blush")
    h.stamp(HOUR, 0, 1.88, {"G": "A"}, glow(p, "Head", A), grow=1.0)                           # the mark on its brow
    muzzle(h, (0, -1.08, 1.36), (0.28, 0.17, 0.15), "S")
    for s in p.sides():
        h.box((0.2, -1.17, 1.04), (0.065, 0.065, 0.2), "tooth", taper=(0.35, 0.35), rot=(180, 0, 0))   # the sabre fangs
    t = sculpt(p, p.part("Tail", motion="wag", pivot=(0, 0.76, 1.08)))
    t.ell((0, 0.9, 1.12), (0.17, 0.15, 0.17), "P")                                             # bobtail
    t.paint(s_ell((0, 0.98, 1.14), 0.12), "D")
    orbit_star(p, (0, 0.42, 1.98), 0.5, STAR, r=0.2)
    return p


# ------------------------------------------------------------------------------------------------ Secret

@species
def RelicPlesio():
    """The Secret of the sanctum: a turquoise plesiosaur swimming in the air on four golden flippers, with a long
    thick neck, a golden-sand belly and throat, two humps on its back and a short tail. Between the humps it carries
    a brass hourglass as tall as its neck (the part Core, which turns): the glowing sand in it falls upward, piled
    under the top of each bulb."""
    A = SPEC["RelicPlesio"][5]
    p = chunk_pet("RelicPlesio", grow=1.0, P2=(50, 188, 176), glass=(224, 246, 250), brass=BRASS, brass2=BRASS2,
                  mouth=(30, 130, 126))
    v = sculpt(p, p.part("Body", motion="swim"), studs="ts")
    v.box((0, 0.2, 1.1), (0.6, 0.76, 0.46), "P", rnd=0.32, stud=True)
    v.ell((0, -0.42, 1.5), (0.4, 0.3, 0.3), "P")                                               # the two humps
    v.ell((0, 0.86, 1.46), (0.36, 0.28, 0.26), "P")
    v.paint(s_fn((-2, -2, 0), (2, 2, 0.94), lambda X, Y, Z: Z < 0.92), "S")                    # golden-sand belly
    for y in (-0.42, 0.86):
        v.paint(s_ell((0, y, 1.78), (0.2, 0.16, 0.14)), "P2")                                  # darker hump tops
    HX, HY, Z0 = 0.0, 0.22, 1.6                                                                # the hourglass's axis, foot
    v.box((HX, HY, Z0 - 0.04), (0.36, 0.32, 0.05), "brass", rnd=0.03)                          # its saddle
    H = p.part("Head", motion="nod", pivot=(0, -0.5, 1.36))
    h = sculpt(p, H, studs="ts")
    neck = [(0, -0.46, 1.3), (0, -0.92, 1.66), (0, -1.06, 2.14), (0, -1.0, 2.56)]
    chain(h, neck, [0.28, 0.23, 0.2, 0.2], "P")                                                # the long thick neck
    for a, b in zip(neck, neck[1:]):
        h.paint(s_cap((a[0], a[1] - 0.16, a[2]), (b[0], b[1] - 0.16, b[2]), 0.16, 0.14), "S", only="P")   # throat
    block(h, (0, -1.12, 2.8), (0.4, 0.42, 0.3), "P", 0.24)
    face(p, 0.24, 2.86, EYE, blush="blush")
    h.box((0, -1.56, 2.68), (0.26, 0.1, 0.13), "S", rnd=0.06)                                  # the snout
    h.stamp(["m......m", ".mmmmmm."], 0, 2.64, {"m": "mouth"})
    for s in p.sides():
        for nm, piv, k in ((side_name(s, "Fin"), (0.54, -0.22, 0.92), 1.0), (side_name(s, "Fin2"), (0.52, 0.7, 0.92), 0.8)):
            f = sculpt(p, p.part(nm, motion="flap", pivot=piv))                                # four flippers
            with p.at(piv, (0, 28, 0)):
                f.add(s_slab([(-0.06 * k, -0.16 * k), (0.3 * k, -0.26 * k), (0.78 * k, -0.04 * k), (0.72 * k, 0.2 * k),
                              (0.2 * k, 0.28 * k), (-0.06 * k, 0.18 * k)], 0, 0.09, "z"), "S")
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.94, 1.08)), studs="ts")
    chain(t, [(0, 0.9, 1.08), (0, 1.36, 1.0), (0, 1.72, 1.04)], [0.3, 0.19, 0.09], "P")
    t.paint(s_fn((-1, 0.8, 0), (1, 2, 0.98), lambda X, Y, Z: Z < 0.94), "S", only="P")
    c = (HX, HY, Z0)
    C = sculpt(p, p.part("Core", motion="spin", pivot=c), studs="")                            # the hourglass
    G = glow(p, "Core", SAND)
    for z in (Z0 + 0.05, Z0 + 1.15):
        C.cyl((HX, HY, z), 0.3, 0.09, "brass")                                                 # its two plates
    for k in range(4):
        a = math.radians(45 + 90 * k)
        C.cyl((HX + 0.25 * math.cos(a), HY + 0.25 * math.sin(a), Z0 + 0.6), 0.045, 1.02, "brass2")   # the posts
    C.cyl((HX, HY, Z0 + 0.35), 0.21, 0.52, "glass", r2=0.055)                                  # lower bulb
    C.cyl((HX, HY, Z0 + 0.85), 0.055, 0.52, "glass", r2=0.21)                                  # upper bulb

    def sand(X, Y, Z):                                                                         # under the top of each bulb
        r2 = (X - HX) ** 2 + (Y - HY) ** 2
        return (r2 < 0.22 ** 2) & (((Z > Z0 + 0.86) & (Z < Z0 + 1.11)) | ((Z > Z0 + 0.42) & (Z < Z0 + 0.72)))
    move(C, G, s_fn((HX - 0.3, HY - 0.3, Z0), (HX + 0.3, HY + 0.3, Z0 + 1.2), sand), "A")
    turns(p, "Core")
    return p
