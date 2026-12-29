"""LunarWolf in the voxel look, the example for a creature that is made from its version B file (docs/VOXEL_KIT.md): a lean wolf with a deep chest, a storm of silver leaves round its neck,
the night on its back, a brush that ends in the night. Its things (crescent, cloth, greaves, shackles) come from the version B file.
    python tools/art/turn.py tools/art/beasts_voxel/LunarWolf.py [bare]        writes assets/models/BeastsVoxel/LunarWolf.glb, .json; bare = without its things, to qa/beasts/voxel/tmp"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import Animal, path, tube  # noqa: E402

SILVER, WHITE, MID, NIGHT = (196, 190, 214), (238, 232, 238), (140, 126, 184), (86, 66, 150)
TONES = dict(coat=SILVER, pale=WHITE, under=MID, sock=(78, 58, 134), ear=(104, 92, 194), root=(116, 104, 166), night=NIGHT, nose=(46, 36, 100), tongue=(236, 92, 142), mouth=(140, 40, 92), throat=(66, 18, 56), lip=(34, 26, 70))
LEGS = {"FL": ((.84, -1.38, 3.12), (1.00, -1.18, 1.92), (1.02, -1.70, .84), (1.05, -2.08)), "FR": ((-.84, -1.38, 3.12), (-1.00, -.74, 1.90), (-1.02, -.92, .84), (-1.05, -1.14)),
        "HL": ((.72, 1.68, 3.20), (.96, 1.18, 1.92), (.92, 2.34, 1.16), (.96, 2.14)), "HR": ((-.72, 1.68, 3.20), (-.96, .92, 1.92), (-.92, 1.86, 1.12), (-.96, 1.60))}
FAR, NEAR, FACE = [(98, 86, 152), (140, 128, 186), (178, 170, 208)], [(112, 98, 162), (164, 154, 200), (208, 200, 224)], [(142, 130, 184), (196, 190, 216), (238, 232, 240)]


def build(bare=False):
    a = Animal("LunarWolf", TONES, sink=(3.2, 1.2))
    b = a.trunk([(-2.50, .70, 2.6, 4.2), (-2.1, .98, 2.25, 4.45), (-1.3, 1.05, 2.20, 4.52), (-.4, .98, 2.45, 4.42), (.4, .84, 2.80, 4.30), (1.1, .84, 2.90, 4.30), (1.7, .92, 2.80, 4.30), (2.2, .86, 2.90, 4.22), (2.5, .68, 3.1, 4.0)],
                ((.55, -.6, 3.2), (.62, .95, .80)), ((.52, 1.7, 3.6), (.62, .7, .62)), (-1.2, .0, .30, 4.62), (.9, .6, 2.65))
    for i, y in enumerate((-.60, -.05, .50, 1.05, 1.60)):   # the night lies on its back, its edge is torn
        b.paint((-9, 9), (y, y + .56), (3.86 - .26 * (i % 2), 9), "night")
    a.legs(LEGS, w=.88, size=.95, claw=(236, 194, 98))
    a.neck((0, -1.7, 3.6), (0, -2.7, 4.2), (.85, .8, .8), (.72, .7, .7), tone="root")
    h = a.head("dog", (0, -2.92, 4.12), 1.16, light=(255, 226, 112), nape=-.22)
    a.lean = (h, .8)
    s = h.h                                                 # one step. The brow of bone (docs/VOXEL_LOOK.md, 8c): two heavy slabs far out over the eye, round the temple; the cheekbone
    for x, y, z0, z1 in ((.80, -1.32, .54, .70), (.70, -1.20, .71, .83)):
        h.box((.4 * s, x), (y + 1.4 * s, -.5), (z0, z1), 0, both=True), h.box((.4 * s, x - 1.4 * s), (y, -.5), (z0, z1), 0, both=True)
    h.box((.4 * s, .28), (-1.26, -.5), (.45, .55), 0, both=True), h.box((.76, .97), (-.92, -.1), (.54, .76), 0, both=True), h.box((.62, .98), (-.72, -.2), (-.16, .0), 0, both=True)
    a.ear(h, "L", (.58, -.06, .80), "point", 1.0, (-24, 16, 14)), a.ear(h, "R", (.58, -.06, .80), "point", 1.0, (-24, 16, 14))
    mass = [(-3.42, 4.10, .84, .88, .84), (-3.22, 4.10, 1.08, 1.12, 1.08), (-2.80, 4.05, 1.26, 1.28, 1.24), (-2.2, 3.92, 1.28, 1.24, 1.24), (-1.6, 3.78, 1.22, 1.08, 1.14), (-1.0, 3.64, 1.12, .96, 1.02), (-.3, 3.55, 1.0, .90, .94), (.7, 3.5, .9, .8, .8)]
    a.rounds("Mane", mass, [(-1.62, 11, 126, 1.35, .33, .02, FAR), (-2.06, 13, 166, 1.55, .35, .02, FAR), (-2.52, 14, 180, 1.55, .35, .03, NEAR), (-2.94, 15, 180, 1.50, .33, .03, NEAR), (-3.28, 16, 180, 1.20, .27, .04, FACE)], 3,
             ((-3.36, -3.1, -2.5, -1.6, -.6), TONES["root"]), (-2.0, 3.6, 1.56), .20)
    line = [(0, 2.10, 3.56), (.10, 3.00, 3.74), (.42, 3.85, 3.46), (.80, 4.60, 3.40), (1.00, 5.05, 3.56)]
    a.add("Tail", tube(line, [.24, .36, .40, .30, .12], [SILVER, MID, MID, NIGHT, NIGHT], n=8, m=9))
    a.tuft("Tail", path(line), ((-.05, 7, 1.10, .40, NEAR), (.45, 7, 1.20, .46, NEAR), (1.0, 7, 1.15, .44, [NEAR[0], NEAR[1], MID]), (1.55, 6, 1.15, .36, [MID, (104, 92, 194), NIGHT]), (2.1, 5, 1.15, .24, [(104, 92, 194), NIGHT, (48, 38, 116)])), NEAR, .25)
    if not bare:
        a.things(move={"Body": lambda v: v * (1, .62, 1) + (0, .02, 0)})                                       # the cloth ends before the thigh
    return a


if __name__ == "__main__":
    bare = "bare" in sys.argv
    build(bare).save(whole=not bare)
