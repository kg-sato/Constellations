"""film_bits (2026-12-29): the pieces that fly about in the films (FX.Chunks and FX.Stream in Cine/Sets.luau): three broken blocks of the game, each 1 stud across,
in place of plain cubes: studs on them, a corner or an edge broken out in steps, the break darker than the outside. They are nearly white: Part.Color gives them the
colour of what they come from, Part.Size their size.
    python tools/art/turn.py tools/art/film_bits.py [views]         -> assets/models/FilmSets/SetBits.glb (tools/film_sets_swap.py Bits)"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import film_kit as F  # noqa: E402
import setkit as T  # noqa: E402

F.C.update(Skin=[(170, 166, 194), (212, 210, 226), (234, 233, 241), (255, 255, 255)], Break=[(112, 106, 146), (142, 136, 172), (158, 152, 184), (182, 178, 204)])
S = .125                                                                 # eight cubes to a stud


def bit(name, high, studs, breaks):
    """a block 1 x `high` x 1 with round studs on its top at `studs` (x, z); breaks = steps that are missing: (middle, half sizes)"""
    m = F.Set(name, grow=1)
    g = m.cubes(S, (-.5, 0, -.5), (.5, 1, .5))
    g.put("Skin", g.Y < high)
    for x, z in studs:
        u, v = np.abs(g.X - x), np.abs(g.Z - z)
        g.put("Skin", (g.Y > high) & (g.Y < high + S) & (np.maximum(u, v) < .25) & (u + v < .36))
    gone = np.any([(np.abs(g.X - c[0]) < h[0]) & (np.abs(g.Y - c[1]) < h[1]) & (np.abs(g.Z - c[2]) < h[2]) for c, h in breaks], 0)
    near = np.zeros(g.n, bool)
    for ax in range(3):
        for way in (1, -1):
            near |= np.roll(np.pad(gone, 1), way, ax)[1:-1, 1:-1, 1:-1]
    g.put("Break", near & g.solid)
    g.cut(gone)
    return m


@T.model
def FilmBit1():
    """a cube with one stud, a corner broken off in two steps"""
    return bit("FilmBit1", .875, [(0, 0)], [((.5, .875, .5), (.26, .38, .26)), ((.5, .875, .5), (.51, .13, .13)), ((-.5, .0, .5), (.13, .26, .26))])


@T.model
def FilmBit2():
    """a flat piece with two studs, one end of it broken"""
    return bit("FilmBit2", .625, [(-.25, 0), (.25, -.125)], [((.5, .0, .5), (.13, 1, .38)), ((.375, .0, .5), (.26, 1, .13)), ((-.5, .5, -.5), (.26, .26, .13))])


@T.model
def FilmBit3():
    """a splinter: more break than block"""
    return bit("FilmBit3", .875, [(-.25, -.25)], [((.5, .875, 0), (.38, .26, 1)), ((.5, .875, .5), (.63, .51, .26)), ((.5, .5, .5), (.26, .63, .51)), ((-.5, .0, .5), (.26, .38, .13))])


if __name__ == "__main__":
    T.run("Bits")
