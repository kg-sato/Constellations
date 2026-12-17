"""Section 6, Zodiac Nebula (Day 17, fat and cute; see tools/art/chunk.py): the four new pets TwinkleSeahorse,
DipperPelican, NovaCaterpillar, MeteorManta. Coral, white, orange and mint under violet and magenta nebula marks; the
glowing pieces are stars: a crown star, a pouch of stars, star-ball antennae and a meteor trail."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chunk import *          # noqa: F401,F403,E402
from winged import side_name, chain, folded_wing, bird_leg          # noqa: E402
from round import glow, s_slab, move          # noqa: E402

STAR = [".g.",
        "ggg",
        ".g."]
STAR5 = ["..s..",
         ".sss.",
         "sssss",
         ".sss.",
         ".s.s."]
SWIRL = [".mmm.",
         "m...m",
         "m.m.m",
         "m.mm.",
         ".m..."]


@species
def TwinkleSeahorse():
    """A fat coral seahorse standing upright in an S: a round belly with gold star freckles, a big head with a trumpet
    snout, a violet coronet of crown fins with one glowing star, violet back and side fins and a curled tail."""
    A = SPEC["TwinkleSeahorse"][5]
    p = chunk_pet("TwinkleSeahorse", grow=1.0, belly=(255, 200, 192), P2=(226, 92, 124), S2=(120, 66, 190), gold=A,
                  mouth=(120, 40, 70), eye=(40, 24, 50))
    v = sculpt(p, p.part("Body", motion="hover"), studs="ts")
    v.box((0, 0.1, 1.22), (0.44, 0.4, 0.46), "P", rnd=0.26, stud=True)
    v.ell((0, -0.12, 1.1), (0.4, 0.38, 0.4), "P")                                             # the belly bulges forward
    v.paint(s_fn((-1, -1, 0.6), (1, -0.24, 1.7), lambda X, Y, Z: Y < -0.28), "belly")
    for z in (0.94, 1.12, 1.3):                                                               # belly rings
        v.paint(s_box((0, -0.5, z), (0.5, 0.3, 0.02)), "P2", only="belly")
    for x, z in ((0.14, 1.32), (-0.16, 1.14), (0.1, 0.96)):                                   # star freckles
        v.stamp(STAR, x, z, pal={"g": "gold"})
    v.add(s_slab([(0.36, 0.96), (0.66, 1.02), (0.68, 1.46), (0.44, 1.62)], 0, 0.06), "S")      # back fin
    for z in (1.12, 1.28, 1.44):
        v.paint(s_box((0, 0.56, z), (0.1, 0.2, 0.02)), "S2", only="S")
    h = head(p, (0, -0.04, 1.98), (0.44, 0.4, 0.36), rnd=0.26, pivot=(0, 0.0, 1.66))
    face(p, 0.25, 2.04, EYE, blush="blush")
    h.cap((0, -0.4, 1.88), (0, -0.82, 1.84), 0.13, 0.12, "P")                                    # trumpet snout
    h.cyl((0, -0.86, 1.84), 0.15, 0.1, "P2", rot=(90, 0, 0))
    h.cut(s_cyl((0, -0.92, 1.84), 0.06, 0.08, rot=(90, 0, 0)))
    for x, y, hh in ((0, -0.06, 0.2), (0.22, 0.0, 0.14), (-0.22, 0.0, 0.14), (0.12, 0.2, 0.13), (-0.12, 0.2, 0.13)):
        h.box((x, y, 2.38 + hh / 2), (0.08, 0.08, hh / 2 + 0.04), "S", taper=(0.45, 0.45))      # coronet
    glow(p, "Head", A).box((0, -0.06, 2.62), (0.08, 0.05, 0.08), "A", rot=(0, 45, 0))           # its star
    for s in p.sides():
        nm = side_name(s, "Fin")
        f = sculpt(p, p.part(nm, motion="flap", pivot=(0.44, 0.12, 1.66)))
        f.ell((0.52, 0.16, 1.62), (0.06, 0.16, 0.14), "S")
        f.paint(s_box((0.52, 0.16, 1.62), (0.1, 0.02, 0.2)), "S2")
    t = sculpt(p, p.part("Tail", motion="wag", pivot=(0, 0.16, 0.82)))
    chain(t, [(0, 0.16, 0.84), (0, 0.26, 0.54), (0, 0.14, 0.28), (0, -0.1, 0.22), (0, -0.22, 0.38), (0, -0.12, 0.52)],
          [0.3, 0.24, 0.19, 0.15, 0.12, 0.1], "P")                                             # curled tail
    for k, (a, b) in enumerate(((0.16, 0.7), (0.24, 0.42))):
        t.paint(s_box((0, a, b), (0.4, 0.4, 0.02)), "P2")
    return p


@species
def DipperPelican():
    """A round white pelican with a long gold bill over a huge gold-orange pouch, as big as its body, open at the top and
    full of glowing stars like a ladle; folded wings and tail with violet tips, a crest tuft and webbed orange feet."""
    S_, A = SPEC["DipperPelican"][4], SPEC["DipperPelican"][5]
    STARC = (255, 240, 160)
    p = chunk_pet("DipperPelican", grow=1.0, P2=(236, 220, 234), V=A, bill=(255, 204, 100), B2=(230, 136, 44),
                  pouch=S_, pouch2=(236, 140, 50), inside=(170, 84, 40), foot=(255, 156, 60))
    v = torso(p, (0, 0.24, 0.9), (0.58, 0.58, 0.44), rnd=0.3, motion="hover")
    v.paint(s_box((0, -0.3, 0.7), (0.5, 0.3, 0.3), rnd=0.1), "P2")
    for s in p.sides():
        bird_leg(p, s, 0.3, 0.26, 0.52, 0.17, "foot", "foot")
    h = head(p, (0, -0.18, 1.74), (0.5, 0.44, 0.4), rnd=0.3)
    face(p, 0.3, 1.86, EYE, blush="blush")
    h.box((0, 0.14, 2.2), (0.1, 0.16, 0.08), "P", rnd=0.04)                                     # crest tuft
    h.box((0, 0.3, 2.26), (0.07, 0.1, 0.06), "P", rnd=0.03)
    po = (0, -1.04, 1.2)
    h.add(s_all(s_ell(po, (0.48, 0.56, 0.44)), s_fn((-1, -2, 0), (1, 0, 1.52), lambda X, Y, Z: Z <= 1.5)), "pouch")
    h.paint(s_fn((-1, -2, 0), (1, 0, 1.0), lambda X, Y, Z: Z < 0.96), "pouch2")                 # its full bottom
    h.cut(s_all(s_ell((0, -1.04, 1.3), (0.38, 0.46, 0.4)), s_fn((-1, -2, 1.3), (1, 0, 2), lambda X, Y, Z: Z > 1.3)))
    h.box((0, -1.06, 1.6), (0.16, 0.54, 0.07), "bill", rnd=0.04)                                 # the long bill
    h.box((0, -1.6, 1.54), (0.08, 0.06, 0.09), "B2", rnd=0.03)                                   # hook
    HG = glow(p, "Head", STARC)
    for x, y, z, r in ((0.27, -1.1, 1.56, 0.11), (-0.27, -0.94, 1.56, 0.11), (0.22, -0.76, 1.5, 0.09),
                       (-0.22, -1.32, 1.52, 0.09), (0.0, -1.42, 1.42, 0.07)):
        HG.box((x, y, z), (r, r, r), "A", rot=(0, 45, 0))                                       # stars in the pouch
    h.stamp_sides(STAR5, -1.04, 1.08, pal={"s": "A"}, into=HG)                                  # stars shining through
    for s in p.sides():
        nm = side_name(s)
        w = sculpt(p, p.part(nm, motion="flap", pivot=(0.56, -0.06, 1.14)), studs="ts")
        folded_wing(p, w, glow(p, nm, A), (0.0, 1.12), 0.56, [(a, L, 0.16, [(1.0, "V"), (0.74, pal)]) for a, L, pal in (
            (-6, 1.06, "P"), (-28, 1.0, "P2"), (-52, 0.84, "P"))], (0.22, 0.2, "P"))
    t = sculpt(p, p.part("Tail", motion="fan", pivot=(0, 0.74, 0.98)), studs="ts")
    for a, pal in ((-30, "P2"), (30, "P2"), (0, "P")):
        with p.at((0, 0.7, 0.98), (20, 0, a)):
            t.box((0, 0.24, 0), (0.15, 0.28, 0.08), pal, rnd=0.05)
            t.box((0, 0.54, 0), (0.13, 0.08, 0.08), "V", rnd=0.04)
    return p


@species
def NovaCaterpillar():
    """A chubby orange caterpillar of six round segments arched like an inchworm: magenta nebula swirls on its sides, a
    white star on every segment, a big head with two glowing star-ball antennae, nibbling a green leaf."""
    GL = (255, 150, 226)
    p = chunk_pet("NovaCaterpillar", grow=1.0, P2=(236, 124, 60), belly=(255, 206, 150), leaf=(110, 210, 90),
                  leaf2=(66, 156, 70), foot=(255, 190, 130), mouth=(120, 50, 40))
    v = sculpt(p, p.part("Body", motion="breathe"), studs="ts")
    segs = [((0, -0.28, 0.48), 0.46), ((0, 0.14, 0.78), 0.44), ((0, 0.54, 0.94), 0.42), ((0, 0.92, 0.74), 0.39)]
    for c, r in segs:
        v.box(c, (r, r * 0.86, r), "P", rnd=r * 0.6, stud=True)
    for (c, r), (c2, r2) in zip(segs, segs[1:]):                                              # creases between them
        m = tuple((a + b) / 2 for a, b in zip(c, c2))
        v.paint(s_box(m, (0.6, 0.03, 0.6)), "P2", only="P")
    v.paint(s_fn((-1, -1, 0), (1, 1.4, 0.34), lambda X, Y, Z: Z < 0.3), "belly")
    for c, r in segs:
        v.stamp_sides(SWIRL, c[1] + 0.15, c[2] - 0.08, pal={"m": "S"})
        v.stamp_sides(STAR5, c[1] - 0.16, c[2] + 0.12, pal={"s": "A"})
        v.stamp(STAR5, 0, c[1], pal={"s": "A"}, side="top")
    for x in (-0.24, 0.24):                                                                   # stubby prolegs
        v.box((x, -0.28, 0.06), (0.1, 0.1, 0.07), "foot", rnd=0.03)
    t = sculpt(p, p.part("Tail", motion="wag", pivot=(0, 1.04, 0.56)), studs="ts")
    t.box((0, 1.24, 0.4), (0.36, 0.32, 0.36), "P", rnd=0.22, stud=True)                        # the last segment
    t.paint(s_box((0, 1.24, 0.06), (0.5, 0.5, 0.06)), "belly")
    t.stamp_sides(SWIRL, 1.36, 0.36, pal={"m": "S"})
    t.stamp_sides(STAR5, 1.08, 0.52, pal={"s": "A"})
    t.stamp(STAR5, 0, 1.24, pal={"s": "A"}, side="top")
    for x in (-0.22, 0.22):
        t.box((x, 1.24, 0.04), (0.09, 0.1, 0.05), "foot", rnd=0.03)
    h = head(p, (0, -0.78, 0.84), (0.52, 0.42, 0.46), rnd=0.3, pivot=(0, -0.5, 0.7))
    face(p, 0.28, 0.94, EYE, blush="blush")
    h.stamp(["m...m", ".mmm."], 0, 0.66, pal={"m": "mouth"})
    L = s_ell((0, -1.27, 0.44), (0.3, 0.05, 0.26))
    h.add(L, "leaf")                                                                          # the leaf it nibbles
    h.cut(s_ell((0.18, -1.27, 0.68), (0.13, 0.2, 0.13)))                                      # its bite
    h.paint(s_box((0, -1.27, 0.4), (0.025, 0.1, 0.26)), "leaf2", only="leaf")
    h.box((0, -1.27, 0.12), (0.03, 0.03, 0.06), "leaf2")
    for s in p.sides():
        nm = side_name(s, "Ear")
        e = sculpt(p, p.part(nm, parent="Head", motion="twitch", pivot=(0.2, -0.8, 1.24)))
        e.cap((0.2, -0.8, 1.22), (0.34, -0.9, 1.6), 0.05, 0.045, "P2")                          # antenna
        glow(p, nm, GL).ell((0.36, -0.92, 1.7), (0.12, 0.12, 0.12), "A")                         # its star ball
    return p


@species
def MeteorManta():
    """A chubby mint manta ray: a flat diamond of wing fins round a fat body with a white belly and white star spots,
    two curled head horns, a happy face, and a whip tail that bursts into a red-orange meteor trail."""
    A = SPEC["MeteorManta"][5]
    p = chunk_pet("MeteorManta", grow=1.0, P2=(70, 196, 164), star=(255, 255, 255), mouth=(30, 90, 74), eye=(24, 44, 50))
    v = sculpt(p, p.part("Body", motion="swim"), studs="ts")
    v.box((0, 0.0, 0.92), (0.64, 0.7, 0.42), "P", rnd=0.26, stud=True)
    v.paint(s_fn((-2, -2, 0), (2, 2, 0.8), lambda X, Y, Z: Z < 0.72), "S")                      # white belly
    v.paint(s_box((0, 0.2, 1.34), (0.5, 0.5, 0.03), rnd=0.2), "P2", only="P")                  # darker back
    face(p, 0.3, 0.98, EYE, blush="blush", parent="Body")
    v.stamp(["m......m", ".mmmmmm."], 0, 0.74, pal={"m": "mouth"})
    v.stamp(["s.......", ".....s..", "........", "..s.....", ".......s", "....s..."], 0, 0.18, pal={"s": "star"},
            side="top")
    for s in p.sides():
        chain(v, [(0.52, -0.6, 1.0), (0.58, -0.92, 0.92), (0.5, -1.06, 0.76)], [0.13, 0.11, 0.09], "P2")   # head horn
        nm = side_name(s, "Fin")
        f = sculpt(p, p.part(nm, motion="flap", pivot=(0.58, 0.0, 0.94)), studs="ts")
        with p.at((0.52, 0.0, 0.94), (0, -14, 0)):
            fin = s_slab([(0, -0.58), (1.22, 0.06), (1.12, 0.26), (0, 0.64)], 0, 0.14, "z")
            f.add(fin, "P", stud=True)
            f.paint(s_fn((-1, -2, -1), (2, 2, 0), lambda X, Y, Z: Z < -0.02), "S")              # pale underside
        f.stamp(["s....", "...s.", ".s..."], s * 1.0, 0.04, pal={"s": "star"}, side="top", mirror=s < 0)
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.64, 0.94)))
    chain(t, [(0, 0.64, 0.94), (0, 0.92, 0.97), (0, 1.16, 1.02)], [0.13, 0.1, 0.08], "P")      # whip tail
    TG = glow(p, "Tail", A)
    chain(TG, [(0, 1.22, 1.03), (0, 1.46, 1.1), (0, 1.66, 1.18)], [0.1, 0.16, 0.18], "A")     # meteor trail
    for a, L in ((-34, 0.28), (0, 0.34), (34, 0.28)):                                         # flame tongues
        r = math.radians(a)
        TG.cap((0, 1.66, 1.18), (0.0, 1.66 + L * math.cos(r), 1.18 + L * math.sin(r)), 0.13, 0.05, "A")
    TG2 = glow(p, "Tail", (255, 226, 120), "2")
    move(TG, TG2, s_ell((0, 1.28, 1.04), 0.14), "A")                                           # the bright meteor head
    return p
