"""The models of the Magma Core Wings' film, "The one blow" (docs/SET_FILMS.md "7 Magma Core", src/client/Cine/SetsForge.luau): the forge hall over its
lake of lava, the anvil as long as a street, the stone smith behind it with his arm and his hammer, the chain with its hook and the piece of ore. How to
build it: setkit.py. The forge on the mountain, which the film left on 2026-12-28, is in git (ac225fbd).

The anvil's face is y 0. He comes at +Z, the smith stands at -Z and is built looking toward -Z: the film turns him round."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import setkit as T  # noqa: E402
from wing_sets_tomb import along, brick, shell  # noqa: E402

T.MODELS.clear()                                                        # the tomb's own models stay in their pack
S, P = T.S, T.paint
W = S.WARM
P("wall", (150, 54, 34), (62, 48, 70), W)                               # the lava lights every stone from below
P("wall2", (176, 72, 40), (92, 70, 92), W)
P("coal", (88, 34, 34), (44, 36, 54), W)
P("lava", (226, 66, 18), (255, 158, 48), W)
P("lava2", (240, 104, 24), (255, 206, 92), W)
P("gold", (176, 88, 28), (255, 204, 92), W)
P("iron", (72, 44, 58), (134, 116, 140), W)
P("steel", (140, 84, 84), (188, 160, 164), W)
P("skin", (136, 72, 66), (168, 146, 168), W)                            # the smith
P("skin2", (108, 58, 62), (138, 116, 144), W)
P("beard", (176, 112, 92), (240, 216, 204), W)
P("apron", (96, 36, 30), (160, 82, 50), W)
P("socket", (34, 16, 28), (52, 28, 42), W)


# ------------------------------------------------------------------------------------------------ the hall

@T.model
def ForgeHall():
    r = np.random.default_rng(7)
    m = T.Set("ForgeHall", grow=1.2, reach=40)
    for i in range(6):                                                  # the lake of lava, and the crust that swims on it
        for j in range(10):
            x, z = -45 + 18 * i, 72 - 18 * j
            m.add(brick((18, 4, 18), .02), "lava2" if (i * 7 + j * 5) % 3 == 0 else "lava", at=(x, -28, z), part="Lava")
            if r.random() < .62:
                m.add(brick((r.uniform(7, 13), 2.2, r.uniform(7, 13)), .3), "coal", at=(x + r.uniform(-3, 3), -25.8, z + r.uniform(-3, 3)), rot=(0, r.uniform(0, 90), 0))
    for s in (-1, 1):
        for j in range(6):                                              # the long walls: piers with gold round them
            z = 60 - 30 * j
            m.add(brick((10, 112, 10), .12, (.84, .9)), "wall2", at=(s * 47, 28, z))
            m.add(brick((13, 8, 13), .2), "iron", at=(s * 46.4, -23, z))
            for y in (12, 58):
                m.add(brick((11.4, 4.4, 11.4), .22), "gold", at=(s * 46.8, y, z))
        y = -30
        for k, h in enumerate((17, 16, 18, 15, 17, 16, 15)):
            for j in range(7):
                z = 66 - 28 * j + (14 if k % 2 else 0)
                m.add(brick((9, h - .3, 27.7), .1), "wall" if (j + k) % 3 else "coal", at=(s * (55 + r.uniform(-1.1, 1.1)), y + h / 2, z))
            y += h
        for z in (45, -15, -45):                                        # lava falls between the piers: its spout is a gold mouth
            m.add(brick((6, 7, 12), .24), "gold", at=(s * 49.4, 47, z))
            m.add(brick((3.4, 74, 8), .3), "lava2", at=(s * 47.8, 9.4, z), part="Lava")
    for i in range(7):                                                  # behind the smith: the furnace, an arch as high as he is
        for k in range(7):
            x, y = -48 + 16 * i, -22 + 16 * k
            if math.hypot(x, max(y - 22, 0)) > 30:
                m.add(brick((15.8, 15.7, 10), .1), "wall" if (i + k) % 3 else "coal", at=(x, y, -100 + r.uniform(-.7, .7)))
    for k in range(11):
        a = math.radians(18 * k)
        m.add(brick((9.6, 11, 13), .18, (1.14, 1)), "gold" if k % 2 else "iron", at=(33 * math.cos(a), 22 + 33 * math.sin(a), -96), rot=(0, 0, 18 * k - 90))
    for s in (-1, 1):
        m.add(brick((10, 48, 13), .14), "iron", at=(s * 33, -3, -96))
        m.add(brick((11.6, 5, 14.6), .22), "gold", at=(s * 33, 2, -96))
    for i in range(5):
        for k in range(6):
            m.add(brick((14, 15, 6), .04), "lava2" if (i + 2 * k) % 3 == 0 else "lava", at=(-28 + 14 * i, -20 + 15 * k, -109), part="Lava")
    for i in range(7):                                                  # behind the lens of the wide pictures: where he comes in
        for k in range(7):
            m.add(brick((15.8, 15.7, 10), .1), "wall" if (i * 2 + k) % 3 else "coal", at=(-48 + 16 * i, -22 + 16 * k, 83 + r.uniform(-.7, .7)))
    for s in (-1, 1):
        m.add(brick((12, 7, 6), .24), "gold", at=(s * 22, 47, 77.4))
        m.add(brick((8, 74, 3.4), .3), "lava2", at=(s * 22, 9.4, 78.6), part="Lava")
    for j in range(7):                                                  # beams under the dark; the chain hangs from the one over the anvil's end
        m.add(brick((104, 8, 7), .16), "iron", at=(0, 80, 60 - 26 * j), part="Roof")
    for i in range(6):
        for j in range(6):
            m.add(brick((18.8, 7, 31), .1), "coal", at=(-47.5 + 19 * i, 88 + r.uniform(-1, 1), 72 - 31.4 * j), part="Roof")
    return m


@T.model
def ForgeAnvil():
    """its face at y 0, 32 wide, from z -56 to 32; then the horn, its point at z 60. It stands in the lava"""
    m = T.Set("ForgeAnvil", grow=1.5)
    for k in range(4):                                                  # the face in four plates, a gold strip between two
        m.add(brick((32, 9, 21.6), .08), "steel", at=(0, -4.5, 21 - 22 * k))
        if k:
            m.add(brick((32.6, 8.6, 1.6), .2), "gold", at=(0, -4.44, 32 - 22 * k))
    m.add(S.loft([[(x * w, y * h - h, z) for x, y in ((-1, -.55), (-.6, -1), (.6, -1), (1, -.55), (1, .84), (.88, 1), (-.88, 1), (-1, .84))]
                  for z, w, h in ((60, 1.4, 1), (57, 4.2, 2.3), (50, 9, 3.6), (42, 13, 4.6), (32.4, 15.6, 5.2))], 40), "steel")
    m.add(brick((33.6, 5, 90), .16), "iron", at=(0, -10.6, -12))
    m.add(brick((34.4, 2.4, 91), .2), "gold", at=(0, -14, -12))
    m.add(brick((20, 14, 66), .12, (1.3, 1.14)), "iron", at=(0, -20, -12))
    return m


@T.model
def ForgeChain():
    """a chain that hangs from far above; its 0 is where his soles stand in the hook"""
    m = T.Set("ForgeChain", grow=1, least=0)
    m.add(S.tube([(2.3, 4.4, 0), (2.5, 2.2, 0), (2.4, .3, 0), (1.6, -.9, 0), (0, -1.2, 0), (-1.5, -.9, 0), (-2.4, .4, 0)], [.5, .56, .6, .62, .62, .5, .24], n=8), "gold", up=(0, 1, 0))
    m.add(brick((3, .5, 2.2), .3), "iron", at=(0, -.3, 0))
    m.add(brick((1.7, 1.7, 1.7), .3), "gold", at=(2.3, 5.2, 0))
    for k in range(26):
        y, ring = 8 + 4.1 * k, []
        for i in range(10):
            a = 2 * math.pi * i / 10
            u, v = 1.15 * math.cos(a), 1.6 * math.sin(a) + (1.05 if math.sin(a) > 0 else -1.05)
            ring.append((2.3 + u, y + v, 0) if k % 2 else (2.3, y + v, u))
        m.add(S.tube(ring, .42, n=6, closed=True), "iron" if k % 2 else "gold")
    return m


@T.model
def ForgeOre():
    """a lump of black stone with fire in it, 3.4 wide"""
    m = T.Set("ForgeOre", grow=1.4, least=300)
    for p, s, a in (((0, .75, .1), (2.6, 1.6, 2.3), 12), ((-1.1, .5, -.5), (1.4, 1.1, 1.5), 40), ((1.1, .55, .5), (1.5, 1.2, 1.4), -24), ((.2, 1.5, .5), (1.5, 1.1, 1.2), 60)):
        m.add(brick(s, .28, (.8, .8)), "coal", at=p, rot=(0, a, 6))
    for p, s, a in (((-.5, 1.75, -.35), (1.1, 1.9, 1), 14), ((.75, 1.35, -.65), (.9, 1.5, .9), -26), ((-1.35, 1.05, .45), (.8, 1.2, .8), 30), ((.15, .7, -1.15), (1.3, .7, .6), 0)):
        m.add(brick(s, .3, (.6, .6)), "glow", at=p, rot=(0, a, -a), part="GlowOre")
    return m


# ------------------------------------------------------------------------------------------------ the smith

SHOULDER, UPPER, FORE = (21, 27, 0), 18, 19                             # the film knows these three numbers too


@T.model
def ForgeSmith():
    """from the hips up, 60 high over the anvil's face, 60 from shoulder to shoulder. A furnace burns in his chest. The right arm is ForgeArm"""
    m = T.Set("ForgeSmith", grow=1.4, reach=20)
    m.add(brick((30, 26, 20), .14, (1.1, 1)), "apron", at=(0, -14, 0))
    m.add(brick((34, 6, 23), .22), "gold", at=(0, -1.4, 0))
    m.add(brick((9, 8.4, 3), .24), "iron", at=(0, -1.4, -11.6))
    m.add(S.ball((41, 44, 26), n=14, m=9, power=3), "skin", at=(0, 17, 1))
    for row, (y, w) in enumerate(((3.6, 9.2), (8.6, 10.4))):            # his belly in plates
        for s in (-1, 1):
            m.add(brick((w, 4.7, 4), .28), "skin2" if row else "skin", at=(s * (w / 2 + .3), y, -12.2 - .4 * row), rot=(4, s * -8, 0))
    m.add(S.lathe([(7.2, -2), (9.8, -2), (10.4, -.6), (10.4, 1.2), (9.2, 2.4), (7.4, 2.4), (6.6, .8)], n=12), "gold", at=(0, 20.6, -12.6), rot=(-90, 0, 0))
    m.add(S.lathe([(0, -1.6), (7.4, -1.6), (7.4, .6), (4, 1.5), (0, 1.8)], n=12), "glow", at=(0, 20.6, -12.4), rot=(-90, 0, 0), part="GlowFire")
    for x in (-4.2, 0, 4.2):
        m.add(brick((1.7, 16.4 - abs(x) * .7, 1.8), .3), "iron", at=(x, 20.6, -14.8))
    for s in (-1, 1):
        m.add(brick((11, 14, 6), .26, (.9, .8)), "skin", at=(s * 14.6, 23, -10), rot=(6, s * -22, s * 5))
        m.add(S.ball((19, 18, 20), n=10, m=7, power=2.8), "skin", at=(s * 21, 28, 0))
        m.add(brick((20, 5.4, 21), .26, (.8, .84)), "iron", at=(s * 22, 36, 0), rot=(0, 0, s * -14))
        m.add(brick((22, 2.8, 23), .26), "gold", at=(s * 22.6, 33, 0), rot=(0, 0, s * -14))
        m.add(brick((4, 4, 4), .3), "gold", at=(s * 21.4, 39.4, 0), rot=(0, 0, s * -14))
    m.add(brick((25, 6, 20), .24, (.8, .9)), "gold", at=(0, 37.4, -1))
    # his left arm lies on the anvil
    m.add(along((-24, 26, 0), (-31, 9, -9), (12.6, 12.6), (.86, .86), more=5, bevel=.26), "skin")
    m.add(S.ball((13, 13, 13), n=8, m=6, power=2.8), "skin2", at=(-31, 8.4, -9))
    m.add(along((-31, 8, -9), (-17, 5.4, -24), (12, 12), (.84, .84), more=3, bevel=.26), "skin")
    m.add(along((-28, 7.4, -12.4), (-21.4, 6.2, -19.4), (14.6, 14.6), bevel=.22), "gold")
    m.add(brick((12, 10.4, 11), .26), "skin2", at=(-14, 5.2, -27.4), rot=(0, 44, 0))
    for k in range(4):
        m.add(brick((3, 8.6, 5), .3), "skin", at=(-15.6 + 2.7 * k, 4.6, -33.4 + 1.6 * abs(k - 1.4) * .5), rot=(0, 20, 0))
    # his head: a cap of iron, a heavy brow, a beard of stone
    m.add(S.ball((21, 23, 20), n=12, m=8, power=3.2), "skin", at=(0, 50, -3))
    m.add(S.ball((23.4, 13, 22.4), n=12, m=6, power=2.8), "iron", at=(0, 60, -2.4))
    m.add(brick((24.6, 4, 23.8), .24), "gold", at=(0, 57.4, -2.8))
    m.add(brick((5, 13, 24), .26, (.7, .8)), "gold", at=(0, 62.6, -2.4))
    for s in (-1, 1):
        m.add(brick((9.6, 3.8, 5.4), .26), "beard", at=(s * 5.6, 54.4, -12.6), rot=(0, s * -8, s * 11))            # the brow, drawn down to the nose
        m.add(brick((7, 4.6, 2.4), .28), "socket", at=(s * 5.4, 50.8, -12.3), rot=(0, s * -8, 0))
        m.add(brick((5.2, 2.7, 1.8), .32), "glow", at=(s * 5.4, 50.7, -13.4), rot=(0, s * -8, s * 8), part="GlowEye")
        m.add(brick((4.4, 10, 9), .26), "gold", at=(s * 11.4, 49.4, -2.4))
        m.add(along((s * 1.4, 44.4, -14.4), (s * 10.4, 40.4, -12.4), (4.8, 4.8), (.6, .6), more=1.4, bevel=.3), "beard")
    m.add(brick((5, 7.6, 5), .28, (.7, .7)), "skin2", at=(0, 48.4, -14.4))
    for row, (y, n, w, z) in enumerate(((40.6, 5, 4.7, -11.6), (35.2, 4, 4.7, -13.2), (30.4, 3, 4.6, -14.4))):
        for k in range(n):
            x = (k - (n - 1) / 2) * w
            m.add(brick((w - .25, 7.4, 5.6), .26, (1, 1)), "beard", at=(x, y - .1 * abs(x), z + .16 * abs(x)), rot=(-6, 0, 0))
    m.add(brick((8, 2.6, 7), .28), "gold", at=(0, 29, -14.8))
    return m


@T.model
def ForgeArm():
    """his right arm in two pieces, each from its joint down along -Y: Upper 18 long, Fore 19 to the middle of the fist"""
    m = T.Set("ForgeArm", loose=True, grow=1.4, least=300)
    m.add(brick((12.6, UPPER + 5, 12.6), .26, (1.14, 1.14)), "skin", at=(0, -UPPER / 2, 0), part="Upper")
    m.add(brick((14.8, 4, 14.8), .24), "gold", at=(0, -UPPER * .45, 0), part="Upper")
    m.add(S.ball((13.4, 13.4, 13.4), n=8, m=6, power=2.8), "skin2", part="Fore")
    m.add(brick((11, FORE, 11), .26, (1.16, 1.16)), "skin", at=(0, -FORE / 2, 0), part="Fore")
    m.add(brick((14.4, 9, 14.4), .22), "gold", at=(0, -FORE * .52, 0), part="Fore")
    m.add(brick((12.4, 11, 12.4), .26), "skin2", at=(0, -FORE - .4, 0), part="Fore")
    return m


@T.model
def ForgeHammer():
    """its 0 is where the fist holds it; the handle goes up +Y, the head lies along Z round (0, 23, 0), 21 long: it strikes with -Z"""
    m = T.Set("ForgeHammer", grow=1.5, least=600)
    m.add(brick((4.6, 36, 4.6), .26), "apron", at=(0, 6, 0))
    m.add(brick((6, 3.4, 6), .24), "gold", at=(0, -11.6, 0))
    m.add(brick((6.4, 3.4, 6.4), .24), "gold", at=(0, 13.4, 0))
    m.add(brick((14, 14, 13), .16), "iron", at=(0, 23, 0))
    for s in (-1, 1):
        m.add(brick((16, 16, 3), .2), "gold", at=(0, 23, s * 5.4))
        m.add(brick((15, 15, 4.6), .2), "steel", at=(0, 23, s * 8.4))
        m.add(brick((1.6, 6, 6), .3), "glow", at=(s * 7, 23, 0), rot=(45, 0, 0), part="GlowGem")
    m.add(brick((6, 3, 6), .26), "gold", at=(0, 31, 0))
    return m


if __name__ == "__main__":
    T.run("Forge")
