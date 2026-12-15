"""The four-legged family (Day 11, fat and cute; see tools/art/chunk.py): PrismFox, SkyUnicorn, SparkWolf, MechaDog, AstroCat,
LunarWolf, CosmicLion. Colours, marks, part names and motions are those of the Day 6 builders in tools/art/pets5/."""
import math

from chunk import *          # noqa: F401,F403

BOLT = ["...GGG",
        "..GGG.",
        ".GGG..",
        "GGGGGG",
        "..GGG.",
        ".GGG..",
        ".GG...",
        "GG...."]
STAR = ["..g..",
        ".ggg.",
        "ggggg",
        ".ggg.",
        "..g.."]


def glow(p, parent, col):
    """helper: the sculpt of <parent>Glow"""
    return sculpt(p, p.glowp(parent, col), studs="")


def legs(p, x=0.35, yf=-0.16, yh=0.52, top=0.52, r=0.22, **kw):
    """helper: the four post legs; returns (side, foot sculpt, y) of each so a species can add its bands"""
    out = []
    for s in p.sides():
        for tag, y in (("F", yf), ("H", yh)):
            out.append((s, post_leg(p, s, tag, x, y, top, r, **kw), y))
    return out


def ear(p, s, c, half, pal="P", inner=None, tilt=10, taper=0.2, motion=None):
    """helper: a thick triangular ear with a coloured inside; its own part when motion is given, else part of the head"""
    if motion:
        e = sculpt(p, p.part("EarL" if s > 0 else "EarR", parent="Head", motion=motion, pivot=(c[0], c[1], c[2] - half[2] * 0.8)))
    else:
        e = sculpt(p, "Head")
    e.box(c, half, pal, taper=(taper, 0.85), rot=(0, tilt, 0))
    if inner:
        e.paint(s_box((c[0], c[1] - half[1], c[2] - half[2] * 0.15), (half[0] * 0.56, half[1] * 0.45, half[2] * 0.62),
                      taper=(taper, 1), rot=(0, tilt, 0)), inner)
    return e


def lock(v, c, half, deg, pal, taper=0.3):
    """helper: a fat pointed tuft of fur in the x-z plane; half = (width, thickness, length), deg = where it points
    (0 = up, 90 = the pet's left, 180 = down)"""
    v.box(c, half, pal, taper=(taper, 0.5), rot=(0, deg, 0))


def jaw(p, c, half, pal, pivot, out=0.0):
    """helper: the Jaw part, a chin block right under the muzzle, with a tongue on JawFace (out = how far it hangs out).
    The kit drops every face that lies two cubes deep in another part, so both sides of the closed mouth would be open
    holes once the jaw snaps: two thin red plates close them."""
    q = p.pitch
    j = sculpt(p, p.part("Jaw", parent="Head", motion="snap", pivot=pivot))
    j.box(c, half, pal)
    lo = [math.ceil((c[i] - half[i]) / q - 0.5) * q for i in range(3)]                        # the block in whole cubes
    hi = [math.floor((c[i] + half[i]) / q + 0.5) * q for i in range(3)]
    y, top = (lo[1] + hi[1]) / 2, hi[2]
    size = (hi[0] - lo[0] - 0.01, hi[1] - lo[1] - 0.01, 0.03)
    j.part.blk(size, (0, y, top - 0.019), pal="mouth")
    p.parts["Head"].blk(size, (0, y, top + 0.019), pal="mouth")
    F = p.face("Jaw")
    F.blk((0.2, hi[1] - lo[1] + out - 0.1, 0.06), (0, y - out / 2 - 0.02, top + 0.02), pal="tongue")
    if out:
        F.blk((0.2, 0.06, 0.2), (0, lo[1] - out + 0.06, top - 0.05), pal="tongue")


@species
def PrismFox():
    """Big crystal-tipped ears, white cheeks and chest, dark socks, and a tail as large as the body that ends in a crystal."""
    p = chunk_pet("PrismFox", grow=1.15, C=(255, 247, 238), sock=(84, 48, 56), inner=(255, 206, 186))
    A = SPEC["PrismFox"][4]
    v = torso(p, (0, 0.16, 0.84), (0.55, 0.58, 0.46), belly="C")
    v.ell((0, -0.4, 0.94), (0.36, 0.2, 0.28), "C")                                            # chest fluff
    legs(p, foot="sock", foot_h=0.22)
    G = glow(p, "Body", A)
    for y, h in ((0.12, 0.13), (0.4, 0.1)):                                                  # back crystals
        G.box((0, y, 1.3 + h), (0.1, 0.1, h + 0.04), "S", taper=(0.4, 0.4))
    h = head(p, (0, -0.54, 1.52), (0.6, 0.46, 0.46))
    for s in p.sides():
        lock(h, (0.66, -0.58, 1.34), (0.2, 0.17, 0.19), 108, "C")                             # cheek ruff
        lock(h, (0.5, -0.6, 1.12), (0.16, 0.16, 0.15), 140, "C")
        h.paint(s_box((0.46, -0.9, 1.26), (0.36, 0.5, 0.2), rnd=0.06), "C", only="P")           # white cheeks
    h.paint(s_box((0, -0.9, 1.16), (0.3, 0.5, 0.12)), "C", only="P")                           # white chin
    face(p, 0.35, 1.62, blush="blush")
    muzzle(h, (0, -1.08, 1.34), (0.24, 0.17, 0.15), "C")
    for s in p.sides():
        ear(p, s, (0.38, -0.44, 2.2), (0.3, 0.12, 0.38), "P", "inner", tilt=13, taper=0.2, motion="twitch")
        glow(p, "EarL" if s > 0 else "EarR", A).box((0.48, -0.44, 2.58), (0.11, 0.12, 0.16), "S", taper=(0.35, 0.5))   # crystal tip
    t = sculpt(p, p.part("Tail", motion="wag", pivot=(0, 0.72, 1.0)), studs="ts")
    t.box((0, 0.88, 1.0), (0.2, 0.22, 0.2), "P", rnd=0.08)
    t.box((0, 1.14, 1.16), (0.35, 0.3, 0.3), "P", rnd=0.18, stud=True)                        # plume
    t.box((0, 1.27, 1.5), (0.44, 0.36, 0.38), "P", rnd=0.22, stud=True)
    t.box((0, 1.24, 1.86), (0.38, 0.32, 0.28), "C", rnd=0.2, stud=True)                       # white tip
    TG = glow(p, "Tail", A)
    TG.box((0, 1.22, 2.3), (0.17, 0.17, 0.28), "S", taper=(0.3, 0.3))                         # prism crystal
    for x, y in ((0.24, 1.14), (-0.24, 1.3)):
        TG.box((x, y, 2.14), (0.11, 0.11, 0.17), "S", taper=(0.4, 0.4))
    return p


@species
def SkyUnicorn():
    """A round pony: thick short neck, soft pink muzzle, a fat gold horn, a cloud mane and tail in three pastels."""
    p = chunk_pet("SkyUnicorn", grow=1.08, sky=(160, 210, 255), lav=(206, 180, 255), gold=(255, 206, 60), gold2=(255, 232, 140),
                  M=(255, 206, 226), nostril=(206, 120, 160))
    v = torso(p, (0, 0.2, 0.9), (0.54, 0.6, 0.46), belly="M")
    v.paint(s_box((0, 0.24, 1.3), (0.8, 0.3, 0.36)), "gold")                                  # saddle blanket, gold hem
    v.paint(s_box((0, 0.24, 1.34), (0.8, 0.25, 0.34)), "S")
    for s, L, y in legs(p, x=0.35, yf=-0.16, yh=0.54, top=0.58, r=0.22, foot="gold", toes=False, foot_h=0.16):
        L.paint(s_box((s * 0.35, y, 0.2), (0.3, 0.3, 0.05)), "sky", only="P")                 # pastel fetlock band
    h = head(p, (0, -0.56, 1.72), (0.56, 0.46, 0.46), rnd=0.2)
    h.box((0, -0.3, 1.34), (0.38, 0.3, 0.3), "P", rnd=0.12)                                   # short thick neck
    face(p, 0.33, 1.84, blush="blush")
    h.box((0, -1.02, 1.68), (0.17, 0.14, 0.2), "P", rnd=0.06)                                 # bridge of the long face
    h.box((0, -1.12, 1.46), (0.28, 0.2, 0.19), "M", rnd=0.09)                                 # soft muzzle
    h.stamp(["n..n"], 0, 1.58, pal={"n": "nostril"})
    h.stamp(["m......m", ".mmmmmm."], 0, 1.42, pal={"m": "nostril"})
    for s in p.sides():
        ear(p, s, (0.4, -0.44, 2.24), (0.18, 0.11, 0.22), "P", "S", tilt=12, taper=0.35)
    for i in range(6):                                                                       # horn: stacked steps
        r = 0.16 - 0.02 * i
        h.cyl((0, -0.76 - 0.035 * i, 2.2 + 0.11 * i), r, 0.115, "gold" if i % 2 == 0 else "gold2")
    m = sculpt(p, p.part("Mane", parent="Head", motion="sway", pivot=(0, -0.3, 2.1)), studs="ts")
    m.box((0, -0.4, 2.24), (0.21, 0.24, 0.13), "S", rnd=0.08)                                 # crest
    m.box((0.1, -0.98, 2.12), (0.17, 0.11, 0.13), "S", rnd=0.06)                              # forelock
    m.box((0, -0.04, 2.1), (0.27, 0.18, 0.24), "S", rnd=0.1, stud=True)
    m.box((0, 0.04, 1.74), (0.3, 0.18, 0.22), "sky", rnd=0.1, stud=True)
    m.box((0, 0.1, 1.48), (0.26, 0.17, 0.18), "lav", rnd=0.1)
    m.box((0.5, -0.24, 1.86), (0.13, 0.19, 0.24), "S", rnd=0.07)                              # lock over the left side
    m.box((0.52, -0.2, 1.54), (0.12, 0.16, 0.18), "sky", rnd=0.07)
    m.box((0.52, -0.2, 1.37), (0.1, 0.12, 0.1), "lav", rnd=0.05)
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.78, 1.16)), studs="ts")
    t.box((0, 0.9, 1.18), (0.18, 0.18, 0.17), "S", rnd=0.08)
    t.box((0, 1.1, 1.06), (0.26, 0.2, 0.24), "S", rnd=0.12, stud=True)
    t.box((0, 1.18, 0.74), (0.25, 0.2, 0.2), "sky", rnd=0.1, stud=True)
    t.box((0, 1.24, 0.46), (0.2, 0.17, 0.17), "lav", rnd=0.08)
    return p


@species
def SparkWolf():
    """Blue wolf cub: pale mask and chest ruff, a spiky electric tuft, bolts on the forehead, flanks and tail, tongue out."""
    A = SPEC["SparkWolf"][5]
    p = chunk_pet("SparkWolf", grow=1.15, D=(34, 92, 196), tongue=(255, 120, 150))
    v = torso(p, (0, 0.18, 0.84), (0.55, 0.6, 0.46), belly="S")
    v.paint(s_box((0, 0.2, 1.3), (0.4, 0.7, 0.12), rnd=0.06), "D", only="P")                  # dark saddle
    legs(p, foot="S", foot_h=0.16)
    v.box((0, -0.46, 0.96), (0.4, 0.12, 0.2), "S", rnd=0.08)                                  # chest ruff
    for x, z in ((0.28, 0.84), (0, 0.76), (-0.28, 0.84)):
        lock(v, (x, -0.46, z), (0.17, 0.13, 0.18), 180, "S")
    v.stamp_sides(BOLT, 0.3, 0.92, pal={"G": "A"}, into=glow(p, "Body", A))
    h = head(p, (0, -0.52, 1.54), (0.6, 0.46, 0.46))
    for s in p.sides():
        lock(h, (0.66, -0.48, 1.4), (0.23, 0.17, 0.2), 105, "S")                              # cheek ruff
        lock(h, (0.5, -0.5, 1.12), (0.18, 0.16, 0.17), 140, "S")
        h.paint(s_box((0.32, -0.96, 1.24), (0.36, 0.3, 0.24), rnd=0.04), "S", only="P")        # pale mask
        h.paint(s_box((0.32, -0.98, 1.88), (0.11, 0.1, 0.055)), "S", only="P")                # brow spots
        ear(p, s, (0.4, -0.42, 2.16), (0.24, 0.12, 0.3), "P", "D", tilt=7, taper=0.14)
    face(p, 0.34, 1.64)
    h.stamp(BOLT, 0, 1.82, pal={"G": "A"}, into=glow(p, "Head", A))                           # forehead bolt
    muzzle(h, (0, -1.1, 1.36), (0.25, 0.2, 0.12), "S")
    h.paint(s_box((0, -0.3, 1.9), (0.14, 0.4, 0.4)), "D", only="P")                           # stripe down the neck
    for y, z, w in ((-0.66, 2.06, 0.2), (-0.56, 2.18, 0.15), (-0.44, 2.3, 0.1)):               # electric quiff
        h.box((0, y, z), (w, 0.16, 0.09), "D", rnd=0.02)
    jaw(p, (0, -1.08, 1.17), (0.19, 0.17, 0.07), "S", (0, -0.92, 1.2), out=0.1)
    t = sculpt(p, p.part("Tail", motion="wag", pivot=(0, 0.74, 1.06)), studs="ts")
    t.box((0, 0.9, 1.08), (0.2, 0.22, 0.19), "P", rnd=0.08)
    t.box((0, 1.16, 1.26), (0.3, 0.28, 0.3), "P", rnd=0.14, stud=True)
    t.box((0, 1.28, 1.6), (0.27, 0.25, 0.2), "D", rnd=0.12, stud=True)
    t.box((0, 1.22, 1.82), (0.16, 0.16, 0.12), "D", rnd=0.06)
    t.stamp_sides([".GG", "GG.", "GGG", ".GG", "GG."], 1.16, 1.24, pal={"G": "A"}, into=glow(p, "Tail", A))
    return p


@species
def MechaDog():
    """Robot dog from hard boxes: white shells, cobalt frame, a dark visor screen with two bright eyes, bolts, antenna ears."""
    A = SPEC["MechaDog"][5]
    p = chunk_pet("MechaDog", grow=1.08, titan=(64, 72, 98), chrome=(176, 188, 210), visor=(24, 30, 56))
    v = torso(p, (0, 0.18, 0.86), (0.5, 0.56, 0.42), "S", rnd=0.08, fat=0)                     # cobalt frame
    for y in (-0.2, 0.52):                                                                   # white front and rear shell
        v.box((0, y, 0.88), (0.56, 0.24, 0.44), "P", rnd=0.07, stud=True)
    for s in p.sides():
        v.box((0.2, 0.16, 1.28), (0.09, 0.11, 0.1), "titan", rnd=0.02)                         # dorsal vents
    G = glow(p, "Body", A)
    G.box((0, 0.16, 1.28), (0.06, 0.08, 0.07), "A")
    v.box((0, -0.46, 0.84), (0.22, 0.08, 0.22), "titan", rnd=0.04)                             # chest core
    G.box((0, -0.54, 0.84), (0.12, 0.05, 0.12), "A", rot=(0, 45, 0))
    for s, L, y in legs(p, x=0.35, yf=-0.18, yh=0.52, top=0.5, r=0.22, foot="titan", foot_h=0.15):
        L.paint(s_box((s * 0.35, y, 0.22), (0.4, 0.4, 0.05)), "S", only="P")                   # cobalt ankle ring
    h = head(p, (0, -0.52, 1.6), (0.6, 0.46, 0.46), rnd=0.09, cheeks=0)
    h.paint(s_box((0, -0.52, 1.1), (1, 1, 0.14)), "S")                                        # cobalt lower jaw
    h.paint(s_box((0, -0.52, 2.06), (0.14, 1, 0.1)), "S")                                     # crest stripe
    h.box((0, -0.98, 1.7), (0.52, 0.06, 0.22), "visor", rnd=0.05)                             # visor screen
    face(p, 0.27, 1.71, [".GGG.", "GWWGG", "GWWGG", "GGGGG", "GGGGG", ".GGG."], glow=A)
    h.box((0, -1.1, 1.34), (0.28, 0.18, 0.15), "P", rnd=0.04)                                 # box muzzle
    h.box((0, -1.26, 1.44), (0.13, 0.06, 0.07), "visor", rnd=0.02)
    h.stamp(["t....t", ".tttt."], 0, 1.28, pal={"t": "titan"})                                # smile
    h.box((0, -1.08, 1.16), (0.22, 0.14, 0.06), "S", rnd=0.02)                                # chin
    for s in p.sides():
        h.cyl((0.63, -0.46, 1.56), 0.18, 0.12, "titan", rot=(0, 90, 0))                        # cheek bolt
        h.cyl((0.69, -0.46, 1.56), 0.1, 0.1, "chrome", rot=(0, 90, 0))
        nm = "EarL" if s > 0 else "EarR"
        e = sculpt(p, p.part(nm, parent="Head", motion="radar", pivot=(0.42, -0.42, 2.02)))
        e.box((0.385, -0.42, 2.06), (0.16, 0.09, 0.05), "titan")
        e.box((0.385, -0.42, 2.17), (0.22, 0.12, 0.0825), "S")                                # stepped, pointed ear fin
        e.box((0.44, -0.42, 2.335), (0.165, 0.12, 0.0825), "S")
        e.paint(s_box((0.415, -0.54, 2.2), (0.11, 0.06, 0.11)), "titan")
        glow(p, nm, A).box((0.495, -0.42, 2.5), (0.11, 0.12, 0.0825), "A")
    t = sculpt(p, p.part("Tail", motion="wag", pivot=(0, 0.74, 1.12)))
    t.box((0, 0.82, 1.14), (0.14, 0.1, 0.14), "titan", rnd=0.02)
    t.box((0, 0.94, 1.28), (0.12, 0.1, 0.12), "S", rnd=0.02)
    t.box((0, 1.04, 1.44), (0.14, 0.11, 0.08), "chrome", rnd=0.02)
    glow(p, "Tail", A).box((0, 1.08, 1.68), (0.1, 0.09, 0.2), "A", taper=(0.7, 0.7))
    return p


@species
def AstroCat():
    """Indigo tuxedo cat: wide head, huge ears, cyan ring eyes, gold collar and tiara, a thick halo, holo fins and a tail that
    curls up to a big star."""
    A = SPEC["AstroCat"][5]
    p = chunk_pet("AstroCat", grow=1.08, fur=(92, 80, 156), gold=(255, 200, 70), pink=(255, 150, 190),
                  inner=(240, 160, 205))
    v = torso(p, (0, 0.18, 0.84), (0.54, 0.58, 0.46), "fur", belly="S", motion="hover")
    G = glow(p, "Body", A)
    legs(p, pal="fur", foot="S", foot_h=0.2)
    v.box((0, -0.34, 1.16), (0.6, 0.14, 0.1), "gold", rnd=0.03)                              # collar
    G.box((0, -0.5, 1.02), (0.11, 0.07, 0.11), "A", rot=(0, 45, 0))                           # collar gem
    v.stamp_sides(STAR, 0.38, 0.69, pal={"g": "gold"})                                       # star marks
    v.stamp_sides([".g.", "ggg", ".g."], 0.02, 0.84, pal={"g": "gold"})
    h = head(p, (0, -0.5, 1.6), (0.66, 0.46, 0.46), "fur")
    h.paint(s_box((0, -0.96, 1.86), (0.1, 0.3, 0.26), rnd=0.03), "S")                         # blaze
    h.paint(s_box((0, -0.96, 1.26), (0.36, 0.2, 0.2), rnd=0.06), "S")                         # white chin
    face(p, 0.38, 1.66, [".GGGG.",
                         "GWW##G",
                         "GWW##G",
                         "G####G",
                         "G####G",
                         ".GGGG."], glow=A)
    h.box((0, -0.98, 1.42), (0.25, 0.13, 0.13), "S", rnd=0.06)                                # short muzzle
    h.box((0, -1.1, 1.5), (0.08, 0.06, 0.055), "pink")
    h.stamp(["m..m..m", ".mm.mm."], 0, 1.37, pal={"m": "mouth"})
    h.box((0, -0.92, 1.98), (0.34, 0.1, 0.055), "gold")                                       # tiara
    h.box((0, -0.96, 2.06), (0.12, 0.08, 0.08), "gold", rnd=0.02)
    HG = glow(p, "Head", A)
    HG.box((0, -1.04, 2.05), (0.07, 0.05, 0.07), "A", rot=(0, 45, 0))
    for s in p.sides():
        e = ear(p, s, (0.46, -0.44, 2.2), (0.24, 0.11, 0.28), "fur", "inner", tilt=12)
        tip = s_box((0.52, -0.44, 2.46), (0.3, 0.2, 0.09))
        e.cut(tip)
        HG.add(s_all(tip, s_box((0.46, -0.44, 2.2), (0.24, 0.11, 0.28), taper=(0.2, 0.85), rot=(0, 12, 0))), "A")
    R = sculpt(p, p.part("Ring", parent="Head", motion="orbit", pivot=(0, -0.44, 2.72)))
    R.cyl((0, -0.44, 2.72), 0.54, 0.14, "gold")                                               # halo: gold outside, neon inside
    R.cut(s_cyl((0, -0.44, 2.72), 0.44, 0.5))
    RG = glow(p, "Ring", A)
    RG.cyl((0, -0.44, 2.72), 0.44, 0.12, "A")
    RG.cut(s_cyl((0, -0.44, 2.72), 0.37, 0.5))
    for s in p.sides():
        nm = "WingL" if s > 0 else "WingR"
        w = sculpt(p, p.part(nm, motion="hover_fin", pivot=(0.56, -0.06, 1.12)))
        wg = glow(p, nm, A)
        root = (0.58, -0.06, 1.12)
        for tip, r in (((0.92, 0.28, 1.56), 0.14), ((0.96, 0.38, 1.32), 0.13), ((0.88, 0.36, 1.08), 0.11)):
            wg.cap(root, tip, 0.14, r, "A", flat=(0.8, 1, 1))                                 # holo fin, three lobes
        for gold in (s_cap(root, (0.94, 0.1, 1.66), 0.12, 0.1), s_ell(root, (0.15, 0.17, 0.17))):      # leading edge, hinge
            w.add(gold, "gold")
            wg.cut(gold)
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.74, 1.06)))
    pts = [(0, 0.74, 1.04), (0, 1.04, 1.06), (0, 1.26, 1.3), (0, 1.3, 1.6), (0, 1.16, 1.82)]
    for a, b in zip(pts, pts[1:]):
        t.cap(a, b, 0.16, 0.15, "fur")
    t.paint(s_ell(pts[-1], (0.3, 0.26, 0.24)), "S")
    t.paint(s_box((0, 1.26, 1.5), (0.3, 0.3, 0.07)), "gold")
    Ts = p.glowp("Tail", A)
    for ax in ("y", "x"):
        Ts.prism(star_pts(5, 0.33, 0.16), 0.17, (0, 1.12, 2.13), pal="A", axis=ax)
    return p


@species
def LunarWolf():
    """Pale moon wolf: thick golden crescent horns with a glowing inner edge, a deep mane, violet armour with gold trim, two plumes."""
    A = SPEC["LunarWolf"][5]
    p = chunk_pet("LunarWolf", grow=1.06, gold=(255, 206, 84), D=(146, 150, 196), pale=(244, 246, 255), mist=(206, 196, 255),
                  tongue=(255, 130, 160))
    v = torso(p, (0, 0.2, 0.88), (0.56, 0.62, 0.48), belly="pale")
    v.box((0, 0.36, 1.34), (0.4, 0.34, 0.07), "S", rnd=0.04, stud=True)                        # saddle plate
    v.paint(s_box((0, 0.36, 1.3), (1, 0.38, 0.06)), "gold", only="P")
    for s, L, y in legs(p, x=0.36, yf=-0.16, yh=0.56, top=0.54, r=0.23, foot="pale", foot_h=0.16):
        L.paint(s_box((s * 0.36, y, 0.22), (0.4, 0.4, 0.05)), "gold", only="P")                 # gold bands
    v.box((0, -0.1, 1.02), (0.62, 0.2, 0.44), "D", rnd=0.08)                                    # dark back of the mane
    v.box((0, -0.35, 1.06), (0.69, 0.2, 0.4), "pale", rnd=0.16)                                # mane with a fringe of points
    for s in p.sides():
        for y in (-0.46, -0.25):
            v.box((0.6, y, 0.6), (0.11, 0.125, 0.17), "pale", taper=(0.7, 0.3), rot=(180, 0, 0))
    for x, z in ((0.4, 0.6), (0.14, 0.52), (-0.14, 0.52), (-0.4, 0.6)):
        v.box((x, -0.5, z), (0.15, 0.12, 0.2), "pale", taper=(0.35, 0.7), rot=(180, 0, 0))
    v.box((0, -0.5, 0.88), (0.44, 0.13, 0.26), "pale", rnd=0.08)
    v.stamp(["..GG", ".GG.", "GG..", "GG..", ".GG.", "..GG"], 0, 0.84, pal={"G": "A"}, into=glow(p, "Body", A))
    h = head(p, (0, -0.56, 1.66), (0.6, 0.47, 0.47))
    h.paint(s_box((0, -0.56, 2.1), (0.19, 1, 0.22), rnd=0.05), "D", only="P")                 # dark crown stripe
    for s in p.sides():
        lock(h, (0.66, -0.52, 1.5), (0.25, 0.17, 0.22), 102, "pale")                          # cheek ruff
        lock(h, (0.52, -0.54, 1.2), (0.18, 0.16, 0.17), 138, "pale")
        h.paint(s_box((0.34, -0.98, 1.36), (0.34, 0.3, 0.24), rnd=0.04), "pale", only="P")
        ear(p, s, (0.34, -0.66, 2.28), (0.22, 0.12, 0.28), "P", "S", tilt=5, taper=0.28)
    face(p, 0.35, 1.77)
    h.stamp(["GG.", ".GG", ".GG", "GG."], 0, 1.98, pal={"G": "A"}, into=glow(p, "Head", A))    # moon mark
    muzzle(h, (0, -1.14, 1.5), (0.26, 0.2, 0.13), "pale", nose_w=0.36)
    jaw(p, (0, -1.1, 1.3), (0.2, 0.17, 0.07), "pale", (0, -0.94, 1.34))
    C = p.part("Crescent", parent="Head", motion="glow_pulse", pivot=(0, -0.2, 2.0))

    def cres(R0, r, d, th, top):
        return s_fn((-R0, -0.2 - th, 2.24 - R0), (R0, -0.2 + th, 2.24 + R0), lambda X, Y, Z: (
            X * X + (Z - 2.24) ** 2 <= R0 * R0) & (X * X + (Z - 2.24 - d) ** 2 >= r * r) & (abs(Y + 0.2) <= th) & (Z < top))
    sculpt(p, C).add(cres(0.86, 0.54, 0.4, 0.16, 2.92), "gold")
    glow(p, "Crescent", A).add(cres(0.64, 0.54, 0.2, 0.21, 2.74), "A")
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.78, 1.14)), studs="ts")
    TG = glow(p, "Tail", (210, 200, 255))
    t.box((0, 0.92, 1.08), (0.22, 0.2, 0.18), "P", rnd=0.08)
    for s in p.sides():
        t.cap((0.1, 0.98, 1.1), (0.32, 1.26, 1.3), 0.18, 0.3, "P")
        tip = s_cap((0.32, 1.26, 1.36), (0.46, 1.4, 2.0), 0.3, 0.08)                            # plume
        t.add(tip, "P")
        t.paint(s_fn((0, 0, 1), (2, 3, 3), lambda X, Y, Z: (Z > 1.56) & (Z < 1.66)), "gold")
        t.paint(s_fn((0, 0, 1), (2, 3, 3), lambda X, Y, Z: Z > 1.66), "mist")
        TG.add(s_all(tip, s_box((0.5, 1.4, 2.1), (0.5, 0.5, 0.25))), "A")                      # moon-mist tip
    return p


@species
def CosmicLion():
    """Round gold lion in a huge purple star mane with glowing tips, a small crown, flank stars and a star on the tail tuft."""
    A = SPEC["CosmicLion"][5]
    p = chunk_pet("CosmicLion", grow=1.1, cream=(255, 234, 180), S2=(160, 100, 232), D=(222, 148, 36), crown=(255, 224, 110),
                  tongue=(255, 120, 150), nose=(104, 48, 62))
    v = torso(p, (0, 0.23, 0.88), (0.56, 0.64, 0.48), belly="cream")
    v.box((0, 0.44, 1.36), (0.38, 0.32, 0.06), "S", rnd=0.04, stud=True)                       # saddle plate
    for s, L, y in legs(p, x=0.35, yf=-0.18, yh=0.58, top=0.54, r=0.23, foot="cream", foot_h=0.16):
        L.paint(s_box((s * 0.35, y, 0.22), (0.4, 0.4, 0.05)), "D", only="P")
    G = glow(p, "Body", A)
    v.stamp_sides(["..G..", ".GGG.", "GGGGG", ".GGG.", "..G.."], 0.5, 1.0, pal={"G": "A"}, into=G)
    v.stamp_sides([".G.", "GGG", ".G."], 0.74, 0.72, pal={"G": "A"}, into=G)
    h = head(p, (0, -0.76, 1.58), (0.6, 0.46, 0.48))
    face(p, 0.35, 1.7, blush="blush")
    muzzle(h, (0, -1.3, 1.4), (0.3, 0.18, 0.17), "cream", nose_w=0.45)
    for s in p.sides():
        h.box((0.5, -0.74, 2.14), (0.19, 0.12, 0.19), "P", rnd=0.1)                           # round ears
        h.paint(s_box((0.5, -0.86, 2.13), (0.1, 0.06, 0.1), rnd=0.03), "cream")
        sculpt(p, "HeadFace").box((0.25, -1.43, 1.2), (0.03, 0.03, 0.04), "tooth")              # small fangs
    jaw(p, (0, -1.26, 1.15), (0.22, 0.17, 0.07), "cream", (0, -1.1, 1.2))
    h.box((0, -0.86, 2.1), (0.27, 0.22, 0.08), "crown", rnd=0.02)                             # crown
    for x, y, z in ((0.2, -1.0, 2.2), (-0.2, -1.0, 2.2), (0, -1.0, 2.25), (0.2, -0.72, 2.2), (-0.2, -0.72, 2.2)):
        h.box((x, y, z), (0.08, 0.08, 0.1), "crown")
    glow(p, "Head", A).box((0, -1.08, 2.14), (0.08, 0.05, 0.08), "A", rot=(0, 45, 0))
    m = sculpt(p, p.part("Mane", parent="Head", motion="ruffle", pivot=(0, -0.3, 1.4)), studs="ts")
    MG = glow(p, "Mane", A)
    Z0 = 1.56
    for y, th, R1, pal, a0, tips in ((0.04, 0.15, 0.62, "S", 0, 0), (-0.2, 0.17, 0.76, "S2", 15, 1), (-0.47, 0.17, 0.7, "S", 0, 0)):
        m.box((0, y, Z0), (R1 + 0.02, th, R1), pal, rnd=0.3, stud=True)                         # three wreaths of wide locks
        for i in range(12):
            a = math.radians(30 * i + a0)
            c = (R1 * math.sin(a), y, Z0 + R1 * math.cos(a))
            shape = s_box(c, (0.23, th, 0.3), taper=(0.3, 0.5), rot=(0, 30 * i + a0, 0))
            m.add(shape, pal)
            if tips:
                MG.add(s_all(shape, s_fn((-2, -2, -1), (2, 2, 4), lambda X, Y, Z: X * X + (Z - Z0) ** 2 > 0.94 ** 2)), "A")
    t = sculpt(p, p.part("Tail", motion="swish", pivot=(0, 0.84, 1.12)))
    pts = [(0, 0.84, 1.1), (0, 1.14, 1.06), (0, 1.4, 1.22), (0, 1.44, 1.46)]
    for a, b in zip(pts, pts[1:]):
        t.cap(a, b, 0.15, 0.14, "P")
    t.box((0, 1.46, 1.68), (0.27, 0.25, 0.24), "S", rnd=0.14)
    Ts = p.glowp("Tail", A)
    for ax in ("y", "x"):
        Ts.prism(star_pts(5, 0.3, 0.14), 0.17, (0, 1.46, 2.04), pal="A", axis=ax)
    return p
