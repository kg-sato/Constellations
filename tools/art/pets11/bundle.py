"""The pets of a Robux bundle, never rolled (owner, 2026-12-23: "make a exclusive bundle on release that only has a limited amount of a
certain pet"): AngelCapybara, the limited pet of the Release Bundle.

Its light is baked like the clouds of CloudCover (tools/art/ui_block_clouds.py): a warm light from above gives every mass a pale head
that runs down into a shaded foot, in clumps of fur (cloud_light), and every feather a soft seam on the one under it (quill)."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chunk import *          # noqa: F401,F403,E402
from walkers import legs          # noqa: E402
from winged import side_name, finger, plate          # noqa: E402

STEPS = (0.82, 0.6, 0.34, 0.14)          # where a mass changes tone, from its head down
TONES = ("^^", "^", "", "_", "__")


def shades(p, key, head, base, foot):
    """palette key `key` in five tones from the pale head of a mass to its shaded foot; each tone is lit by direction like every ramp"""
    for i, n in enumerate(TONES):
        c = S.mix(head, base, i / 2) if i < 2 else S.mix(base, foot, (i - 2) / 2)
        p.pal[key + n] = [S.mix(c, foot, 0.8), S.mix(c, foot, 0.45), c, S.mix(c, head, 0.75 if i < 3 else 0.45)]


def cloud_light(v, keys, z0, z1, fur=1.6):
    """the clouds' light on the solid part v between the heights z0 and z1: its cubes take the tones of TONES from the head down. The
    edges between two tones step up and down by `fur` cubes in clumps three cubes wide, so they read as fur and not as stripes"""
    q, n = v.s, v.n
    x, y, z = np.meshgrid(*(np.arange(k) for k in n), indexing="ij", sparse=True)
    clump = np.sin((x // 3) * 12.9898 + (y // 3) * 78.233) * 43758.5453
    t = ((z + 0.5) * q + v._lo(2) + (np.floor((clump - np.floor(clump)) * 3) - 1) * fur * q - z0) / (z1 - z0)
    tone = sum((t < s).astype(np.int8) for s in STEPS)
    for key in keys:
        if key in v.keys:
            m = v.g == v.keys.index(key)
            for i, nm in enumerate(TONES):
                if nm:
                    v.g[m & (tone == i)] = v._k(key + nm)


def quiet_top(p, v):
    """the top layer of a shin looks up in the tone of its sides: the leg stands on it, and its pale head showed as a dashed line
    along the seam"""
    top = np.nonzero(v.g.any(axis=(0, 1)))[0].max()
    lay = v.g[:, :, top]
    for i in np.unique(lay[lay > 0]):
        key = v.keys[i]
        dark, lo, base, _ = p.pal[key]
        p.pal[key + "="] = [dark, lo, base, base]
        lay[lay == i] = v._k(key + "=")


def quill(p, w, a, tip, r, y, n, bands):
    """one fat feather from a to its tip. bands = [(part of the length, key, seam key)], longest first; the lowest cube of every band is
    its seam, the soft shadow on the feather under it"""
    for k, pal, seam in bands:
        lo, hi, fn = finger(a, (a[0] + (tip[0] - a[0]) * k, a[1] + (tip[1] - a[1]) * k), r * 0.86, r)
        w.add(plate(p, (lo, hi, fn), y, n, 0), seam)
        w.add(plate(p, (lo, hi, lambda X, Z, fn=fn: fn(X, Z) & fn(X, Z - 1.05 * p.pitch)), y, n, 0), pal)


def bird(p, c):
    """the little bird with its feet at c, inside the head: Bird, BirdWingL and BirdWingR. They are hidden parts like the eyelids (kind
    "lid"): the game shows them only while the bird visits, and lifts them out (PetLife.BirdAt; its seat is 0.86 over c), so at rest nothing
    of them can ever show. Meshed at once, so that they leave no shadow on the head"""
    x, y, z = c
    q = 0.045

    def hidden(name):
        return sculpt(p, p.part(name, parent="Head", kind="lid"), q, "")
    b = hidden("Bird")
    b.box((x, y, z + 0.13), (0.14, 0.16, 0.13), "B", rnd=0.09)
    b.box((x, y - 0.13, z + 0.29), (0.125, 0.12, 0.115), "B", rnd=0.07)
    b.paint(s_box((x, y - 0.18, z + 0.08), (0.1, 0.12, 0.12), rnd=0.04), "Bw")
    b.box((x, y + 0.22, z + 0.17), (0.07, 0.1, 0.03), "Bd", rot=(24, 0, 0))
    b.stamp(["#...#", "#...#"], x, z + 0.32, pal={"#": "eye"})
    b.box((x, y - 0.27, z + 0.265), (0.04, 0.05, 0.03), "beak")
    wings = []
    for s in p.sides():
        w = hidden("BirdWing" + ("L" if s > 0 else "R"))
        w.box((0.165, y + 0.03, z + 0.15), (0.03, 0.13, 0.08), "Bd", rnd=0.03)
        wings.append(w)
    for v in (b, *wings):
        p.__dict__["_sculpts"].pop(v.part.name)._mesh(None)
        v.part.offs = [(0, 0, 0)] * len(v.part.verts)          # studlib.finish: an eyelid's cubes are pushed out, these are not


@species
def AngelCapybara():
    """A fat, sleepy capybara: a low barrel of warm brown fur, a deep square snout, half-closed eyes, small round ears; white wings that
    run out into gold, a laurel wreath and a turning halo of small gold blocks. A little blue bird (hidden parts) comes to sit on
    its head."""
    p = chunk_pet("AngelCapybara", grow=1.0, foot=(98, 62, 50), nose=(92, 56, 44), nostril=(44, 26, 26), mouth=(96, 56, 44),
                  lid=(196, 138, 92), blush=(240, 150, 116), inner=(156, 96, 78),
                  F=[(150, 166, 212), (190, 204, 238), (238, 243, 253), (255, 255, 255)], seam=[(146, 162, 210), (164, 180, 222), (186, 200, 238), (208, 220, 248)],
                  pale=[(206, 156, 74), (236, 190, 96), (255, 232, 160), (255, 248, 214)], paleseam=[(196, 140, 60), (216, 158, 74), (238, 188, 98), (250, 214, 140)],
                  G=[(150, 92, 20), (206, 138, 32), (255, 200, 66), (255, 236, 146)], G2=[(176, 112, 28), (232, 168, 52), (255, 220, 108), (255, 244, 180)], goldseam=[(150, 90, 20), (186, 118, 26), (218, 148, 36), (240, 186, 70)],
                  B=[(38, 92, 176), (58, 126, 212), (92, 172, 250), (150, 210, 255)], Bd=[(30, 70, 150), (40, 92, 182), (58, 126, 222), (96, 164, 246)],
                  Bw=[(168, 190, 226), (206, 222, 246), (246, 250, 255), (255, 255, 255)], beak=(255, 166, 50))
    shades(p, "P", (236, 190, 142), (180, 122, 78), (112, 68, 50))
    shades(p, "C", (218, 168, 122), (146, 92, 62), (92, 56, 44))                                 # the darker back
    shades(p, "S", (255, 244, 220), (255, 232, 194), (238, 196, 152))                            # chest and belly
    shades(p, "M", (246, 212, 170), (212, 160, 114), (160, 108, 78))                             # the snout

    # the barrel: chest, belly and the high round rump, on short legs
    v = torso(p, (0, 0.2, 0.84), (0.68, 0.76, 0.5), belly="S", rnd=0.22, fat=1)
    v.box((0, 0.7, 0.92), (0.62, 0.4, 0.5), "P", rnd=0.24, stud=True)
    v.paint(s_box((0, 0.5, 1.42), (0.46, 0.8, 0.24), rnd=0.1), "C")
    legs(p, x=0.43, yf=-0.26, yh=0.72, top=0.46, r=0.23, foot="foot", foot_h=0.12)
    for leg in list(p.__dict__["_sculpts"].values())[1:]:
        cloud_light(leg, ("P",), -0.1, 0.9, 1)
        if leg.part.name.startswith("Shin"):
            quiet_top(p, leg)

    # the head: broad and flat on top, a deep square snout
    h = head(p, (0, -0.74, 1.42), (0.56, 0.48, 0.48), rnd=0.18, cheeks=1, pivot=(0, -0.44, 1.14))
    h.box((0, -0.78, 1.92), (0.38, 0.38, 0.1), "P", rnd=0.08)                                 # a tuft that fills the wreath, the bird's seat
    h.paint(s_box((0, -0.6, 1.9), (0.36, 0.7, 0.14), rnd=0.06), "C")
    h.box((0, -1.28, 1.22), (0.44, 0.27, 0.33), "M", rnd=0.12, stud=True)
    F = sculpt(p, p.face("Head"), ao=0.0, studs="")
    h.stamp(["LLLLL", "LLL##", "#W###", "#####", ".###."], -0.36, 1.74, {"L": "lid"}, F)       # half closed, the lid lower outside
    h.stamp(["LLLLL", "##LLL", "#W###", "#####", ".###."], 0.36, 1.74, {"L": "lid"}, F)
    h.stamp([".nnnnnnnn.", "nNNnnnnNNn", "nNNnnnnNNn", ".nnnnnnnn."], 0, 1.42, pal={"n": "nose", "N": "nostril"})
    h.stamp(["m........m", "mm......mm", ".mmmmmmmm."], 0, 1.06, pal={"m": "mouth"})
    for s in p.sides():
        h.stamp(["bbb", "bbb"], s * 0.5, 1.44, pal={"b": "blush"})
        e = sculpt(p, p.part(side_name(s, "Ear"), parent="Head", motion="twitch", pivot=(0.45, -0.38, 1.84)))
        e.ell((0.46, -0.38, 1.94), (0.15, 0.1, 0.16), "P^")
        e.paint(s_ell((0.46, -0.48, 1.94), (0.08, 0.05, 0.09)), "inner")

    # the laurel wreath: two branches from the nape to the brow, a pair of fat upright leaves at every step, worn like a crown, on a
    # gold band that closes the gaps between them
    c, R = (0, -0.78, 1.96), 0.4
    h.add(s_fn((c[0] - 0.5, c[1] - 0.5, 1.84), (c[0] + 0.5, c[1] + 0.5, 2.05), lambda X, Y, Z: abs(np.hypot(X - c[0], Y - c[1]) - R) < 0.05), "goldseam", keep=True)
    H = p.parts["Head"]
    leaf = [(-0.21, 0.0), (-0.09, -0.08), (0.05, -0.085), (0.15, -0.025), (0.15, 0.025), (0.05, 0.085), (-0.09, 0.08)]     # the tip first
    for s in p.sides():
        for k in range(5):
            a = 70 - 35 * k                                                                   # 90 = the nape, -90 = the brow
            for up, out, tip, pal in ((0.0, 0.07, 14, "G"), (0.12, 0.05, -34, "G2")):
                x, y = (R + out) * math.cos(math.radians(a)), (R + out) * math.sin(math.radians(a))
                H.prism(leaf, 0.07, (c[0] + x, c[1] + y, c[2] + up), (tip, -16, a), pal, axis="x", taper=0.7, uvflat=True)

    # the wings: long feathers that run from white into gold, short white ones over them, a fat white arm on top. Every layer lies in
    # front of the hinge (back), so a folded wing lies on the flank and never in it
    q, back = p.pitch, 0.36
    root, elbow, wrist = (0.68, 1.16), (0.82, 1.7), (1.14, 2.08)
    long = ((wrist, (1.4, 2.42)), (wrist, (1.72, 2.24)), (wrist, (1.88, 1.94)), ((1.04, 1.95), (1.9, 1.6)), ((0.96, 1.84), (1.76, 1.28)),
            ((0.88, 1.66), (1.5, 1.02)), ((0.8, 1.42), (1.18, 0.84)))
    short = ((wrist, (1.52, 2.0)), ((1.04, 1.95), (1.48, 1.74)), ((0.96, 1.82), (1.36, 1.48)), ((0.88, 1.62), (1.16, 1.24)), ((0.8, 1.38), (0.96, 1.06)))
    for s in p.sides():
        v.ell((0.62, back - 4 * q, 1.16), (0.24, 0.26, 0.22), "F")                           # the down round the shoulder
        w = sculpt(p, p.part(side_name(s), motion="flap", pivot=(root[0], back, root[1])), studs="ts")
        for i, (a, tip) in reversed(list(enumerate(long))):
            quill(p, w, a, tip, 0.17, back - (6 - i // 2) * q, 3, [(1.0, "G", "goldseam"), (0.76, "pale", "paleseam"), (0.58, "F", "seam")])
        for i, (a, tip) in reversed(list(enumerate(short))):
            quill(p, w, a, tip, 0.15, back - (7 - i // 3) * q, 3, [(1.0, "F", "seam")])
        for a, b, ra, rb in ((root, elbow, 0.2, 0.18), (elbow, wrist, 0.18, 0.17)):
            w.add(plate(p, finger(a, b, ra, rb), back - 8 * q, 7, 0), "F")
        # meshed at once: the kit leaves out the faces that lie inside the down at rest, and the folding wing turned those holes out
        p.__dict__["_sculpts"].pop(w.part.name)._mesh(None)

    # the halo: twelve small gold blocks in a ring, every other one glowing; they float and turn over the head
    hc, hr = (0, -0.76, 2.56), 0.46
    H = p.part("Halo", parent="Head", motion="spin", pivot=hc)
    HG = p.glowp("Halo", (255, 224, 120))
    for k in range(12):
        a = 30.0 * k
        at = (hc[0] + hr * math.cos(math.radians(a)), hc[1] + hr * math.sin(math.radians(a)), hc[2])
        (HG if k % 2 else H).blk((0.15, 0.17, 0.11), at, (0, 0, a), "G", uvflat=True)

    cloud_light(v, ("P", "C", "S"), 0.34, 1.42)
    cloud_light(h, ("P", "C"), 0.89, 1.9)
    cloud_light(h, ("M",), 0.86, 1.56, 0)
    bird(p, (0, -0.78, 1.16))          # 0.86 under its seat in the wreath
    return p
