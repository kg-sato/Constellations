"""storm_blocks (owner, 2026-12-22: "Remake the model for the main cloud / villain, it looks too round and not blocky, making it look
low effort"): the storm villain of the fall film, his open hand, and the little storm clouds that hold the pets, all built of
soft-edged blocks fused into closed skins (blockkit). The face is v7's, the owner's pick: yellow bolt horns, angry yellow eyes with
red pupils, a mouth full of teeth with a violet glow, raised fists.
    blender -b --factory-startup -t 4 -P tools/art/storm_blocks.py -- [StormGiant] [StormHand] [StormCloud] [PickThrone]
writes assets/models/Cutscene/<Name>.glb + .json for `python tools/cutscene_swap.py <Name>`. Parts, joints and anchors are what
CutsceneArt moves. Blender studs: front -Y, up +Z; his left is +X."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

from blockkit import Heap, export, shards  # noqa: E402
import studlib as S  # noqa: E402

INK = ((14, 6, 40), (30, 14, 74))
IVORY = ((206, 198, 240), (255, 252, 255))
WHITE = (255, 255, 255)
YELLOW, RED, MOUTH = (255, 206, 30), (236, 28, 28), (150, 60, 255)


def G(x, y, z):
    """a point of the concept picture (front -y) -> Blender studs, where CutsceneArt poses him"""
    return Vector((1.6 * x, 1.6 * y - .225, 1.6 * z + 6.75))


def mix(a, b, k):
    k = min(max(k, 0), 1)
    return tuple(a[i] * (1 - k) + b[i] * k for i in range(3))


def storm(z0, z1):
    """the storm's colours: a block's foot and head, lighter the higher it lies between z0 and z1"""
    def f(c, a, b):
        k = (c[2] - z0) / (z1 - z0)
        return mix((34, 16, 96), (68, 40, 166), k), mix((92, 58, 204), (158, 124, 255), k)
    return f


def white(h):
    """a neon part: the game gives it its colour"""
    v, f, c, n = h.mesh(one=False)
    return v, f, np.full((len(v), 3), 255.0), n


def both(h, x, y, z, size, rot=(0, 0, 0), **k):
    """a block and its mirror image"""
    h.add((x, y, z), size, rot, **k)
    h.add((-x, y, z), size, (rot[0], -rot[1], -rot[2]), **k)


def giant():
    T = storm(0, 13)
    deep = lambda c, a, b: tuple(tuple(.62 * v for v in q) for q in T(c, a, b))         # noqa: E731  the hollows round the face
    b = Heap(T, bevel=.17)
    b.add((0, .9, 6.6), (11.2, 7.4, 8.6), (0, 0, 0))                                    # the body
    for x, y, z, s, r in ((-2.5, .5, 11.0, (5.4, 5.6, 4.2), (3, -5, 6)), (2.6, .3, 11.3, (5.2, 5.8, 4.4), (-3, 6, -5)), (.2, 1.4, 12.4, (4.4, 4.4, 3.2), (4, 2, 14)),
                          (-5.3, .7, 9.3, (3.8, 5.0, 4.0), (2, -9, 8)), (5.5, .8, 9.5, (3.8, 5.0, 4.0), (-2, 8, -9)), (-6.6, 1.0, 6.4, (3.6, 5.2, 4.6), (0, 4, 7)),
                          (6.7, 1.1, 6.3, (3.6, 5.2, 4.6), (0, -5, -8)), (-5.6, .8, 3.4, (4.2, 5.0, 3.8), (3, 8, 5)), (5.6, .9, 3.3, (4.2, 5.0, 3.8), (2, -8, -6)),
                          (-2.7, 1.2, 1.7, (4.8, 5.2, 3.4), (-4, 3, 7)), (2.8, 1.3, 1.6, (4.8, 5.2, 3.4), (-3, -4, -6)), (0, 1.9, .9, (4.0, 4.4, 2.6), (0, 0, 4)),
                          (-3.0, 4.4, 8.6, (5.6, 3.6, 5.2), (5, 3, 9)), (3.0, 4.5, 8.2, (5.4, 3.6, 5.4), (-4, -4, -8)), (.2, 4.9, 4.9, (5.8, 3.4, 5.0), (3, 0, 5)),
                          (-5.0, 3.6, 5.4, (3.6, 3.6, 4.0), (0, 6, 16)), (5.1, 3.7, 5.2, (3.6, 3.6, 4.0), (0, -6, -16)), (0, 4.2, 11.4, (4.4, 3.4, 3.6), (8, 0, -7))):
        b.add((x, y, z), s, r)
    for x, y, z, s, r in ((-4.6, -1.2, 11.6, 2.4, 12), (4.8, -1.3, 11.8, 2.2, -14), (-7.4, -1.0, 8.0, 2.3, 16), (7.5, -.9, 8.1, 2.4, -12), (-7.4, -.9, 4.6, 2.0, 9),
                          (7.4, -.8, 4.4, 2.1, -18), (-1.0, -.6, 14.2, 2.0, 20), (1.7, 1.2, 14.2, 1.7, -9), (-4.4, -1.6, 1.4, 2.3, 13), (4.5, -1.5, 1.3, 2.4, -11),
                          (-6.6, 3.2, 8.8, 2.4, 22), (6.7, 3.3, 8.6, 2.3, -20), (-2.2, 5.9, 6.6, 2.4, 11), (2.4, 6.0, 6.4, 2.2, -15), (-.4, 5.6, 9.8, 2.5, 6)):
        b.add((x, y, z), (s * 1.1, s, s), (6, -5, r))
    # the billows round him: a cloud's outline from the front, from the side and from above
    r = np.random.default_rng(12)
    for i in range(17):
        a = (i + .5) / 17 * 2 * np.pi + r.uniform(-.08, .08)
        cx, cz = np.cos(a), np.sin(a)
        x, z = 8.4 * np.sign(cx) * abs(cx) ** .5, 6.9 + 6.6 * np.sign(cz) * abs(cz) ** .5   # square-shouldered: a round one looked soft
        s = r.uniform(3.9, 4.9) * (1.1 if z < 6 else 1)
        y = r.uniform(1.7, 3.1)
        b.add((x, y, z), (s * 1.1, s, s), (r.uniform(-7, 7), r.uniform(-8, 8), r.uniform(-16, 16)))
        for j in range(3):
            t = a + (j - 1) * .55
            q = s * r.uniform(.42, .58)
            b.add((x + np.cos(t) * s * .5, y + (j - 1) * s * .34 * (-1) ** i, z + np.sin(t) * s * .5), (q * 1.1, q, q), (r.uniform(-9, 9), r.uniform(-9, 9), r.uniform(-20, 20)))
    # the face: a heavy brow over sunken eyes, cheeks, a lip; the hollows between them are dark
    b.add((0, -2.5, 7.9), (8.8, 1.4, 3.4), tone=deep)
    both(b, 2.55, -3.5, 9.75, (5.4, 2.6, 1.9), (10, -21, -3))
    b.add((0, -3.3, 9.2), (2.0, 2.3, 2.0), (14, 0, 0))
    b.add((0, -3.35, 7.35), (1.5, 1.7, 1.7), (-8, 0, 0))
    both(b, 5.0, -2.5, 7.4, (1.9, 2.4, 3.2), (0, -5, -14))
    both(b, 3.1, -3.15, 6.45, (3.7, 1.8, 1.25), (-10, 9, -5))
    b.cut((0, -3.4, 4.0), (7.4, 4.6, 3.8), tone=INK, bevel=.3)                          # the mouth
    b.add((0, -3.3, 6.05), (7.9, 2.0, 1.1), (-6, 0, 0))
    eye_c, mtop = Vector((0, -3.3, 8.0)), Vector((0, -3.6, 5.6))
    ink = Heap(bevel=.12)
    both(ink, 2.65, -3.25, 7.95, (3.7, .5, 2.6), (0, -7, 0), tone=INK)
    eyes = Heap((WHITE, WHITE), bevel=.16)
    both(eyes, 2.65, -3.5, 7.95, (3.0, .6, 1.9), (0, -7, 0))
    pup = Heap((WHITE, WHITE), bevel=.14)
    both(pup, 2.05, -3.78, 7.8, (.82, .5, 1.36), (0, -7, 0))
    glow = Heap((WHITE, WHITE), bevel=.1)
    glow.add((0, -1.25, 3.9), (6.9, .5, 3.3))
    up, jaw = Heap(IVORY, bevel=.09), Heap(T, bevel=.17)
    for x, w, h in ((-3.05, 1.25, 2.3), (-1.75, 1.05, 1.45), (-.58, 1.0, 1.25), (.58, 1.0, 1.25), (1.75, 1.05, 1.45), (3.05, 1.25, 2.3)):
        up.add((x, -3.85, 5.7 - h / 2), (w, .95, h), (180, 0, 0), taper=(.3, .4))
    # the jaw: a chin that juts out under the mouth, its teeth stand up before the upper ones
    jaw.add((0, -4.1, 1.35), (7.6, 3.0, 2.1), (6, 0, 0))
    both(jaw, 3.75, -3.7, 1.75, (2.0, 3.1, 2.6), (4, -6, -8))
    jaw.add((0, -4.9, .55), (4.6, 2.2, 1.7), (12, 0, 0))
    low = Heap(IVORY, bevel=.09)
    for x, w, h in ((-3.7, 1.15, 1.9), (-2.4, 1.0, 1.35), (-1.16, 1.0, 1.15), (0, .95, 1.05), (1.16, 1.0, 1.15), (2.4, 1.0, 1.35), (3.7, 1.15, 1.9)):
        low.add((x, -4.5 if abs(x) > 3 else -4.7, 1.8 + (h + .35) / 2), (w, .95, h + .35), taper=(.3, .4))
    horn = Heap((WHITE, WHITE), bevel=.16)                                              # bolts: three blocks in a zigzag, the last a spike
    for s in (1, -1):
        horn.add((s * 3.5, -.2, 13.2), (1.9, 1.5, 3.4), (0, s * 14, 0), taper=(.86, 1))
        horn.add((s * 4.75, -.2, 14.7), (3.0, 1.4, 1.5), (0, s * 12, 0))
        horn.add((s * 5.75, -.2, 17.0), (2.1, 1.3, 4.6), (0, s * 13, 0), taper=(.12, .4))
    parts = [{"name": "Body", "mesh": b.mesh(), "motion": "bob", "pivot": G(0, 0, 0)},
             {"name": "Horns", "mesh": white(horn), "parent": "Body", "kind": "glow", "glow": YELLOW, "pivot": G(0, -.3, 3.0)},
             {"name": "EyeInk", "mesh": ink.mesh(one=False), "parent": "Body", "kind": "face", "pivot": eye_c},
             {"name": "Eyes", "mesh": white(eyes), "parent": "Body", "kind": "glow", "glow": YELLOW, "pivot": eye_c},
             {"name": "Pupils", "mesh": white(pup), "parent": "Body", "kind": "glow", "glow": RED, "pivot": eye_c},
             {"name": "MouthIn", "mesh": white(glow), "parent": "Body", "kind": "glow", "glow": MOUTH, "pivot": mtop},
             {"name": "TeethTop", "mesh": up.mesh(one=False), "parent": "Body", "kind": "face", "motion": "teeth", "pivot": mtop},
             {"name": "Jaw", "mesh": jaw.mesh(), "parent": "Body", "motion": "jaw", "pivot": Vector((0, -4.1, 2.4))},
             {"name": "TeethLow", "mesh": low.mesh(one=False), "parent": "Jaw", "kind": "face", "motion": "jaw", "pivot": Vector((0, -4.9, 2.4))}]
    for s, side in ((1, "L"), (-1, "R")):
        sh, wr = G(s * 3.5, -.3, -1.3), G(s * 6.1, -1.3, 1.9)
        lit = lambda c, a, b: tuple(mix(v, w, .4) for v, w in zip(T(c, a, b), ((104, 72, 218), (190, 164, 255))))      # noqa: E731  they stand out from the body
        arm = Heap(lit, bevel=.17)
        arm.add((s * 7.0, -.8, 4.9), (3.4, 2.8, 2.6), (0, s * -24, s * -6))
        arm.add((s * 8.7, -1.3, 6.0), (2.7, 2.5, 2.7), (0, s * -48, s * -10))
        arm.add((s * 9.6, -1.9, 7.5), (3.2, 3.0, 1.7), (4, s * -8, s * -14))
        fist = Heap(lit, bevel=.17)
        fist.add((s * 9.8, -2.1, 9.6), (3.9, 3.0, 3.5), (0, s * 4, s * -8))
        for i in range(4):                                                              # the fingers, folded over the front
            fist.add((s * (8.35 + .96 * i), -3.75 + .13 * abs(i - 1.5), 10.05 - .1 * abs(i - 1.2)), (1.0, 1.5, 2.3), (6, 0, s * -8))
        fist.add((s * 8.5, -4.15, 8.35), (2.9, 1.3, 1.15), (0, s * 14, s * -4))         # the thumb across them
        for i in range(3):
            fist.add((s * (8.8 + 1.15 * i), -1.9, 11.35 - .1 * i), (1.3, 2.2, 1.1), (0, 6 * (i - 1), s * -6))
        parts += [{"name": "Arm" + side, "mesh": arm.mesh(), "parent": "Body", "motion": "arm", "pivot": sh},
                  {"name": "Fist" + side, "mesh": fist.mesh(), "parent": "Arm" + side, "motion": "fist", "pivot": wr}]
    at = {"Core": G(0, 0, 0), "Face": Vector((0, -5.0, 8.0)), "Mouth": Vector((0, -5.2, 4.2)), "Top": G(0, 0, 4.3),
          "FistL": G(6.1, -1.3, 1.9), "FistR": G(-6.1, -1.3, 1.9)}
    export("StormGiant", parts, anchors={k: S.to_rbx(v) for k, v in at.items()}, jaw_travel=1.75)
    return parts


def palm(T):
    p = Heap(T, bevel=.17)
    p.add((0, .1, 3.0), (6.6, 2.9, 4.2), (0, 0, 0))                                     # the palm, its pads, the knuckles behind
    p.add((0, .2, .9), (4.6, 2.7, 2.6))
    for x, z, w, h in ((-1.75, 1.75, 2.6, 2.5), (1.9, 2.0, 2.9, 2.9), (0, 4.35, 6.0, 1.3)):
        p.add((x, -1.35, z), (w, 1.0, h), (3, 0, 0))
    for i, x in enumerate((-2.6, -.88, .86, 2.6)):
        p.add((x, .75, 4.7), (1.7, 2.2, 1.7), (-10, 0, 3 * (i - 1.5)))
    for x, y, z, s, r in ((-3.3, .5, 2.6, 1.9, 9), (3.3, .5, 1.6, 1.7, -8), (-1.6, 1.6, 2.6, 2.3, 12), (1.5, 1.7, 2.2, 2.5, -9), (0, 1.8, .4, 2.0, 5)):
        p.add((x, y, z), (s, s, s * 1.1), (0, 5, r))
    return p


def hand():
    """his open hand: the wrist at 0, fingers up, the palm to the front, the arm hanging down. PalmTorn and TornRim: the same palm with
    a hole burst through it and the light in its edge (the hero flies through it, Pets/FallFights); hidden until then"""
    T = storm(-6, 11)
    p = palm(T)
    torn, rim, at = palm(T), Heap((WHITE, WHITE), bevel=0), Vector((0, 0, 3.0))
    for a, w in ((0, 2.9), (31, 2.5), (62, 2.8)):
        torn.cut(at, (w, 9, w), (0, a, 0), tone=INK, bevel=.1)
    for i in range(9):                                                                  # splinters of light that stand in the hole's edge
        a = np.radians(40 * i + 8)
        rim.add(at + Vector((1.72 * np.sin(a), -.1, 1.72 * np.cos(a))), (.95, 2.7, .55 + .25 * (i % 3)), (0, float(np.degrees(a)), 6 * (i % 3 - 1)))
    parts = [{"name": "Palm", "mesh": p.mesh(), "pivot": (0, 0, 0)}, {"name": "PalmTorn", "mesh": torn.mesh(), "pivot": (0, 0, 0)},
             {"name": "TornRim", "mesh": white(rim), "kind": "glow", "glow": (150, 130, 162), "pivot": (0, 0, 0)}]
    a = Heap(T, bevel=.17)                                                              # the arm: billows, a cuff at the wrist
    a.add((0, .1, -.9), (5.2, 4.2, 1.9), (0, 0, 6))
    r = np.random.default_rng(5)
    for k in range(9):
        z = -2.6 - 1.95 * k
        w = 3.5 + .16 * k
        a.add((r.uniform(-.2, .2), .1 + r.uniform(-.2, .2), z), (w * r.uniform(.94, 1.1), w * r.uniform(.9, 1.02), 2.7), (r.uniform(-5, 5), r.uniform(-5, 5), r.uniform(-14, 14)))
        for j in range(2):
            t = k * 2.4 + j * np.pi + r.uniform(-.4, .4)
            q = w * r.uniform(.42, .56)
            a.add((np.cos(t) * w * .48, np.sin(t) * w * .46, z + r.uniform(-.5, .5)), (q, q, q), (r.uniform(-8, 8), r.uniform(-8, 8), r.uniform(-25, 25)))
    parts.append({"name": "Arm", "mesh": a.mesh(), "parent": "Palm", "pivot": (0, 0, 0)})

    def finger(at, lean, spans, w):
        """two boxes and a tip along a line that leans sideways, with a joint block between them -> (first part, second part, joint)"""
        d = Vector((np.sin(np.radians(lean)), 0, np.cos(np.radians(lean))))
        at = Vector(at)
        A, B = Heap(T, bevel=.17), Heap(T, bevel=.17)
        l0, l1 = spans
        A.add(at + d * (l0 * .5), (w, w * .98, l0 * 1.12), (0, lean, 0))
        A.add(at + d * (l0 * .52) + Vector((0, -.5 * w, 0)), (w * .8, .34 * w, l0 * .7), (0, lean, 0))
        J = at + d * l0
        B.add(J + d * .1, (w * 1.1, w * 1.1, w * .82), (0, lean, 0))
        B.add(J + d * (l1 * .5), (w * .93, w * .9, l1 * 1.0), (0, lean, 0))
        B.add(J + d * (l1 * .55) + Vector((0, -.46 * w, 0)), (w * .72, .32 * w, l1 * .6), (0, lean, 0))
        B.add(J + d * (l1 * 1.0), (w * .8, w * .78, w * .5), (0, lean, 0), taper=(.8, .8))
        return A.mesh(), B.mesh(), J
    for i, (x, l0, l1, lean) in enumerate(((-2.62, 2.3, 1.9, -7), (-.88, 2.75, 2.3, -2), (.86, 2.65, 2.2, 2), (2.58, 2.35, 1.9, 7)), 1):
        A, B, J = finger((x, .05, 5.0), lean, (l0, l1), 1.62)
        parts += [{"name": "F%dA" % i, "mesh": A, "parent": "Palm", "pivot": (x, .1, 5.0)},
                  {"name": "F%dB" % i, "mesh": B, "parent": "F%dA" % i, "pivot": tuple(J)}]
    A, B, J = finger((3.0, -.45, 2.0), 42, (2.7, 2.1), 1.8)
    parts += [{"name": "TA", "mesh": A, "parent": "Palm", "pivot": (2.7, -.3, 1.8)}, {"name": "TB", "mesh": B, "parent": "TA", "pivot": tuple(J)}]
    export("StormHand", parts, anchors={"Grip": S.to_rbx(Vector((0, -2.6, 5.2))), "Tip": S.to_rbx(Vector((0, 0, 10.0)))})
    return parts


def cloud():
    """the storm cloud that holds a pet: a room open to the front in a heap of blocks, paler ones round its mouth. Body and
    Puff2..14 are the pieces it flies apart into; they fit together without a gap or an overlap"""
    def T(c, a, b):                                             # greys: StormClouds.luau gives the violet or a rarity's colour
        k = (c[2] + .4) / 3.4
        return mix((104,) * 3, (140,) * 3, k), mix((186,) * 3, (246,) * 3, k)
    pale = lambda c, a, b: tuple(mix(v, w, .42) for v, w in zip(T(c, a, b), ((196,) * 3, (255,) * 3)))     # noqa: E731
    bev = .15
    #        middle            size              turn          the billows that grow out of it: (x, y, z, size, turn)
    lumps = [((-.1, .02, 2.32), (1.72, 1.5, 1.0), (2, -3, 3), ((-.54, .12, 2.78, .7, 8), (.36, -.06, 2.82, .56, -7), (.1, .62, 2.6, .78, 5))),
             ((1.0, .05, 1.98), (1.04, 1.4, 1.1), (-2, 6, -4), ((1.36, -.08, 2.34, .58, -9), (1.02, .6, 2.36, .7, 7))),
             ((-1.08, .05, 1.9), (1.06, 1.4, 1.14), (2, -6, 4), ((-1.44, .02, 2.2, .6, 9), (-1.02, .62, 2.3, .68, -7))),
             ((1.34, 0, 1.08), (.98, 1.36, 1.2), (2, 3, -3), ((1.72, .08, 1.3, .54, 7), (1.5, .6, .8, .74, 6))),
             ((-1.34, 0, 1.0), (.98, 1.36, 1.16), (-2, -4, 3), ((-1.72, .04, 1.14, .56, -8), (-1.5, .6, .74, .74, -6))),
             ((1.0, .06, .36), (1.14, 1.32, .72), (2, -2, 2), ((1.46, -.1, .34, .52, 8), (.94, .66, .36, .7, -8))),
             ((-1.02, .06, .36), (1.14, 1.32, .72), (-2, 3, -3), ((-1.48, -.08, .32, .5, -8), (-.96, .66, .34, .7, 8))),
             ((.38, .14, .27), (.86, 1.2, .54), (0, 2, -2), ()),
             ((-.4, .15, .27), (.86, 1.2, .54), (0, -2, 2), ()),
             ((.62, .86, 1.32), (1.3, .9, 1.62), (3, 2, -5), ((.94, 1.26, 1.72, .74, 9), (.4, 1.26, .92, .8, -7))),
             ((-.64, .85, 1.28), (1.32, .9, 1.58), (-3, -3, 5), ((-.98, 1.24, 1.64, .76, -9), (-.38, 1.28, .82, .76, 8))),
             ((.66, -.84, .36), (.76, .62, .64), (3, 3, -5), ((1.08, -.74, .3, .42, 9),)),
             ((0, -.94, .3), (.74, .6, .54), (-3, -2, 3), ()),
             ((-.68, -.86, .38), (.78, .62, .68), (3, -4, 6), ((-1.1, -.76, .3, .42, -9),))]
    room, w, h = Vector((0, 0, 1.2)), 1.78, 1.36
    heaps = []
    for i, (at, size, rot, small) in enumerate(lumps):
        q = Heap(T, bevel=bev)
        q.add(at, size, rot, tone=pale if i > 10 else None)
        for x, y, z, s, r in small:
            q.add((x, y, z), (s * 1.1, s, s), (4, -4, r), tone=pale if i > 10 else None)
        if i < 11:                                              # the room, its corners cut
            deep = 1.6
            q.cut(room + Vector((0, .1 - deep / 2, 0)), (w, deep, h), tone=((78,) * 3, (112,) * 3), bevel=.26)
        heaps.append(q)
    order = [11, 12, 13] + list(range(11))                      # the lumps before the mouth stay whole
    made = dict(zip(order, shards([heaps[i] for i in order])))
    core = Heap((WHITE, WHITE), bevel=.04)
    core.add((0, .12, 1.2), (w * .98, .05, h * .98))
    parts = []
    for i, (at, *_) in enumerate(lumps):
        parts.append({"name": "Puff%d" % (i + 1) if i else "Body", "mesh": made[i], "pivot": at, **({"parent": "Body"} if i else {})})
    parts.append({"name": "Core", "mesh": white(core), "parent": "Body", "kind": "glow", "pivot": (0, .04, 1.2)})
    at = {"Socket": Vector((0, -.16, .62)), "Core": Vector((0, .04, 1.2)), "Mouth": Vector((0, -.8, 1.2)), "Top": Vector((0, 0, 2.95))}
    export("StormCloud", parts, anchors={k: S.to_rbx(v) for k, v in at.items()}, window=[round(w, 3), round(h, 3)])
    return parts


def throne():
    """where a pet stands in the pick (Pets/PickStage): a bank of storm cloud, its top at z 0, and the storm torn open behind it: two thin strips of
    cloud that rise out of it round the light, looser the higher they go, and do not meet. Greys, paler toward the light: the game gives the storm's colour. About 20 wide, 15 over the bank"""
    ring, mid = 7.9, Vector((0, 5.4, 7.2))

    def T(c, a, b):                                             # paler the nearer to the light in the middle, darker below
        near = 1 - min(max(((Vector((c[0], 0, c[2])) - Vector((0, 0, mid.z))).length - 6.0) / 5.0, 0), 1)
        k = min(max((c[2] + 8) / 22, 0), 1)
        return mix(mix((58,) * 3, (96,) * 3, k), (150,) * 3, .55 * near), mix(mix((112,) * 3, (178,) * 3, k), (246,) * 3, .6 * near)
    r = np.random.default_rng(31)
    parts = []
    bank = Heap(T, bevel=.15)
    bank.add((0, .4, -1.5), (11.6, 9.2, 3.0), (0, 0, 2))                                 # it stands on this one; its top is even
    for x, y, z, w, d, h, t in ((-7.4, .6, -2.5, 5.4, 7.4, 3.8, 8), (7.5, .4, -2.7, 5.2, 7.6, 3.7, -7), (-4.2, -4.4, -3.1, 6.4, 4.6, 3.6, -9), (3.0, -4.9, -3.4, 7.0, 4.8, 3.7, 6),
                                (-9.6, -2.2, -4.7, 5.0, 5.6, 4.2, 14), (9.4, -2.6, -4.9, 5.2, 5.4, 4.3, -12), (-.6, -7.0, -5.3, 7.6, 4.6, 3.9, 4), (-6.6, -6.4, -6.2, 6.0, 5.0, 4.2, -13),
                                (6.4, -7.0, -6.5, 6.4, 5.0, 4.3, 11), (0, 1.0, -5.4, 17.6, 10.4, 6.4, 0), (-8.0, 4.6, -4.2, 6.4, 6.0, 6.2, 9), (8.2, 4.6, -4.4, 6.2, 6.0, 6.0, -8)):
        bank.add((.8 * x, y, z), (.86 * w, d, h), (r.uniform(-4, 4), r.uniform(-4, 4), t))
    for x, y, z, s0, t in ((-2.2, -4.4, -1.5, 2.3, 12), (5.4, -3.9, -1.3, 2.5, -14), (-6.6, -3.2, -.9, 2.7, 9), (8.6, -.6, -.6, 2.4, 17), (-9.2, 1.2, -.4, 2.6, -11), (1.8, -7.6, -3.6, 2.6, -8),
                           (9.6, -5.6, -4.2, 2.6, 8), (-10.4, -4.6, -4.2, 2.4, -16)):
        bank.add((.82 * x, y, z), (s0 * 1.15, s0, s0), (r.uniform(-6, 6), r.uniform(-6, 6), t))
    parts.append({"name": "Bank", "mesh": bank.mesh(), "pivot": (0, 0, 0)})
    for side, name in ((-1, "ArcL"), (1, "ArcR")):
        q = Heap(T, bevel=.15)
        n = 11
        for i in range(n):                                                                  # a torn strip of cloud, thinner and looser the higher it goes
            u = i / (n - 1)
            a = np.radians(-46 + 92 * u)
            e = Vector((side * np.cos(a), 0, np.sin(a)))
            w = 2.7 - 1.5 * u + r.uniform(-.3, .3)
            at = mid + e * (ring + .3 + (.55 if i % 2 else -.1)) + Vector((0, r.uniform(-.8, .8), 0))
            q.add(at, (w * 1.15, w * .95, w), (r.uniform(-10, 10), r.uniform(-14, 14), r.uniform(-16, 16)))
            if i < 9:
                b = w * r.uniform(.5, .72)
                q.add(at + e * w * .5 * (1 if i % 3 else -1) + Vector((0, r.uniform(-.7, .9), r.uniform(-.5, .5))), (b * 1.1, b, b), (r.uniform(-12, 12), r.uniform(-12, 12), r.uniform(-24, 24)))
        for a, out, w in ((53, .4, .95), (59, -.2, .7), (64, .7, .5), (38, 2.0, .6), (12, 2.4, .7), (-14, 2.6, .8), (70, .1, .34)):    # what the wind has torn off already
            t = np.radians(a)
            q.add(mid + Vector((side * np.cos(t), 0, np.sin(t))) * (ring + out) + Vector((0, r.uniform(-.8, .8), 0)), (w * 1.1, w, w), (r.uniform(-20, 20), r.uniform(-20, 20), r.uniform(-30, 30)))
        parts.append({"name": name, "mesh": q.mesh(one=False), "parent": "Bank", "pivot": (side * 6.5, 5.4, 0)})
    export("PickThrone", parts, anchors={"Light": S.to_rbx(mid)})
    return parts


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    make = {"StormGiant": giant, "StormHand": hand, "StormCloud": cloud, "PickThrone": throne}
    for n in [a for a in args if a in make] or list(make):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        make[n]()


if __name__ == "__main__":
    main()
