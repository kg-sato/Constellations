"""hub_board (owner, 2027-01-02: "add a physical leaderboard to incite competition on the main map"): HubLeaderboard, the frame of the three boards beyond
the balustrade, over the Wing Shop: stone posts on a bank of block clouds, arches one sees through, gold and sky blue, small stone wings at its head. The
writing is the client's (UI/LeaderBoards) on the invisible plates that Hub.luau's buildLeaderboard hangs in it: BAYS and HEAD here are its PANELS.

  blender -b --factory-startup -t 4 -P tools/art/hub_board.py -- [make] [views]

make = assets/models/HubProps/HubLeaderboard.glb and its row in hub_ground.json, by hub_ground.py's own make() (tools/hub_props_swap.py HubLeaderboard puts it into
the place); views = qa/tmp/p2/board/art. In the game's axes, in studs: its front is -Z, Y 0 = the foot of the clouds, 6 under the lawn."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import hub_ground as G  # noqa: E402
import hub_pens as P  # noqa: E402
import softkit as K  # noqa: E402
from softkit import Model, plate  # noqa: E402

LAWN = 6.0
POSTS, W = (-24.3, -8.1, 8.1, 24.3), 1.7                            # the middles of the posts, and how wide they are
FOOT, TOP = LAWN + 6.6, LAWN + 34.6                                     # the boards' lower and upper edge
NAVY = ((30, 52, 122), (40, 70, 150))


def block(m, x0, x1, y0, y1, z0, z1, tone, r=.14, paint="wall"):
    m.add(P.cbox((x1 - x0, y1 - y0, z1 - z0), r), paint, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), tone=tone)


def post(m, x, seed):
    g = np.random.default_rng(seed)
    y, i = 2.0, 0
    while y < TOP - .1:                                             # courses, by turns a little wider: no two share a plane
        h = min(float(g.uniform(2.3, 2.9)), TOP - y)
        h = TOP - y if TOP - y - h < 1 else h
        e = .0 if i % 2 else .07
        block(m, x - W / 2 - e, x + W / 2 + e, y, y + h, -.62 - e, 2.7 + e, G.WALL[g.integers(3)])
        y, i = y + h, i + 1
    for a, b, e, tone in ((FOOT - 1.73, FOOT - 1.0, .32, G.GOLD), (TOP - .5, TOP + .25, .3, G.GOLD)):
        block(m, x - W / 2 - e, x + W / 2 + e, a, b, -.62 - e, 2.7 + e, tone, .12)
    block(m, x - .36, x + .36, FOOT + .3, TOP - 1.6, -.84, -.3, G.BLUE, .1)                           # a sky-blue inlay down its front


def arch(m, x0, x1, i):
    c, h = (x0 + x1) / 2, (x1 - x0) / 2 + .2
    r, spring, rise = h - 1.5, LAWN + .2, 4.5
    bow = [(r * math.cos(t), spring + rise * math.sin(t)) for t in np.linspace(math.pi, 0, 11)]
    o = [(-h, 1), (-r, 1)] + bow + [(r, 1), (h, 1), (h, FOOT - .9), (-h, FOOT - .9)]
    m.add(plate(o, 2.3 - .08 * (i % 2), .14, 1, 30), "wall", (c, 0, 1.05), tone=((158, 167, 208), (192, 199, 227)))
    ring = [((r + .55) * math.cos(t), spring + (rise + .45) * math.sin(t)) for t in np.linspace(0, math.pi, 11)] + [((r - .08) * math.cos(t), spring + (rise - .08) * math.sin(t)) for t in np.linspace(math.pi, 0, 11)]
    m.add(plate(ring, .5, .1, 1, 30), "cap", (c, 0, -.2), tone=G.CAP)


def HubLeaderboard():
    m = Model("HubLeaderboard")
    out = POSTS[-1] + W / 2
    for i, x in enumerate(POSTS):
        post(m, x, 7 + i)
    for i, (a, b) in enumerate(zip(POSTS, POSTS[1:])):
        arch(m, a + W / 2, b - W / 2, i)
    block(m, -out + .2, out - .2, FOOT - .4, TOP + .1, .62, 1.5, NAVY, .1)                            # the back of the boards, and the wall they lean on
    for i, (a, b) in enumerate(zip(POSTS, POSTS[1:])):
        for k in range(6):
            y0 = FOOT - .3 + (TOP - FOOT + .3) * k / 6
            for j, (u, v) in enumerate(((a, a + 16.2 * (.38 if k % 2 else .62)), (a + 16.2 * (.38 if k % 2 else .62), b))):
                block(m, u, v, y0, y0 + (TOP - FOOT + .3) / 6, 1.4, 2.28 + .05 * ((i + j + k) % 3), G.WALL[(i + k + 2 * j) % 3], .14)
    for a, b in zip(POSTS, POSTS[1:]):                              # a thin gold edge round each board
        a, b = a + W / 2 - .1, b - W / 2 + .1
        for u, v, y0, y1 in ((a, a + .42, FOOT, TOP), (b - .42, b, FOOT, TOP), (a, b, TOP - .36, TOP + .1)):
            block(m, u, v, y0, y1, -.02 if v - u < 1 else -.06, .8, G.GOLD, .1)
    block(m, -out - .25, out + .25, FOOT - 1.25, FOOT - .12, -.42, 2.52, G.WALL[1], .16)              # the sill, with a thin gold lip
    block(m, -out + .1, out - .1, FOOT - .32, FOOT + .02, -.56, .9, G.GOLD, .1)
    block(m, -out - .5, out + .5, TOP + .06, TOP + 1.15, -.98, 2.94, G.CAP, .2)                       # the beam over them
    block(m, -out - .2, out + .2, TOP + 1.05, TOP + 1.5, -.72, 2.68, G.GOLD, .12)
    y = TOP + 1.4                                                   # the head: a stepped gable with the blue plate for their heading
    for w, a, b, e in ((17.6, y, y + 1.5, .0), (15.7, y - .03, y + 3.0, .06), (13.9, y - .06, y + 5.25, .12)):
        block(m, -w, w, a, b, -.34 - e, 2.3 + e, G.WALL[0], .18)
        block(m, -w - .16, w + .16, b - .12, b + .34, -.5 - e, 2.46 + e, G.GOLD, .11)
    block(m, -13.1, 13.1, y + .32, y + 4.95, -.72, .2, G.GOLD, .16)
    block(m, -12.75, 12.75, y + .62, y + 4.65, -.8, .1, G.BLUE, .1)
    stone = dict(great=("s1", "s2"), mid="s2", arm="s3", n=(6, 4), deep=.13, tilt=7, lean=24, fine=3, edge=.016)
    for s in (-1, 1):
        for q, paint in K.wing(8.6, **stone):
            q = q.at((15.9, y + .9, .7))
            m.add(q if s > 0 else q.mirror(), "wall", tone={"s1": G.WALL[0], "s2": G.CAP, "s3": G.GOLD}[paint])
        block(m, s * 24.3 - 1.0, s * 24.3 + 1.0, TOP + 1.3, TOP + 2.5, -.05, 1.95, G.GOLD, .3)          # a gold block on the outer posts
    rows, g = [], np.random.default_rng(3)
    for i in range(17):                                             # the clouds it rises from
        x = -24 + 3 * i
        rows.append((x, 2.2 + .5 * math.sin(2.1 * i), g.uniform(-1.3, -.4), (5.2, 3.6, 4.4)))
        if i % 2:
            rows.append((x + .8, 3.9 + .5 * math.cos(1.7 * i), g.uniform(1.6, 2.8), (4.6, 3.6, 3.8)))
        elif 1 < i < 15:
            rows.append((x - .5, 4.7 + .4 * math.sin(i), g.uniform(-.9, -.3), (3.4, 2.5, 3.0)))
    for s in (-1, 1):
        rows += [(s * 25.4, 4.4, .8, (4.2, 3.8, 4.2))]
    P.puffs(m, 11, rows, 1.5, 5.5)
    return m


G.MADE = {"HubLeaderboard": HubLeaderboard}


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    if "make" in args:
        G.make("HubLeaderboard")
        rows = [(i, it["s"].v, np.array([(q[0], q[k], q[k + 1]) for q in it["s"].f for k in range(1, len(q) - 1)])) for i, it in enumerate(HubLeaderboard().items)]
        bad = P.flicker(rows)
        print("FLICKER", len(bad), "faces in one plane", bad[:6])
    if "views" in args:
        K.scene()
        h = P.Hub()
        h.put(os.path.join(G.OUT, "HubLeaderboard.glb"), (0, 0, 0))
        K.studio(front=-1, sky=(.12, .52, .93), sun=P.SHINE, air=0)
        out = os.path.join(K.ROOT, "qa", "tmp", "p2", "board", "art")
        for name, eye, at, fov in (("front", (0, 20, -75), (0, 25, 0), 44), ("side", (52, 30, -48), (0, 25, 0), 50), ("back", (-30, 34, 60), (0, 24, 0), 50), ("head", (8, 44, -22), (4, 46, 0), 60)):
            K.shoot(os.path.join(out, name + ".jpg"), eye, at, fov, (1400, 900))


if __name__ == "__main__":
    main()
