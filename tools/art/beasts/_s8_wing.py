"""Wings of frost: bones of ice with thin cracked panes between them, dark at the bone and white at the torn edge. Use: from beasts import _s8_wing"""
import numpy as np

import beast_facets as F
from beasts import _ice as I

A = np.array


def wing(b, tag, s, root, elbow, wrist, tips, inner, r=.24, sag=.24, low=.0):
    """the wing of one side (s = 1 or -1), all places given for the L side. tips = the fingers [(middle, end), ...] from the front to the back,
    inner = [(middle, end), ...] of the two last edges, from the elbow and from the shoulder"""
    k, name = A((s, 1, 1)), "Wing" + tag
    b.part(name, "Body", "part", "flap", tuple(A(root) * k))
    turn_ = (lambda q: q) if s > 0 else F.flip
    lines = [[wrist, *t] for t in tips]
    pairs = list(zip(lines, lines[1:])) + [(lines[-1], [wrist, elbow, *inner[0]]), ([elbow, *inner[0]], [root, *inner[1]])]
    for i, (p, q) in enumerate(pairs):
        shape, grid, _ = F.web(p, q, sag=sag, billow=.10, rows=5, thick=.06)
        o, far = grid[0].mean(0) * k, np.linalg.norm(grid[-1] - grid[0].mean(0), axis=1).max()
        b.put(name, F.bare([turn_(shape)]).paint(lambda c, n: I.step(low + .95 * np.linalg.norm(c - o, axis=1) / far + .16 * (I.chance(c * 1.3) - .5))), studs=False)      # noqa: B023
    for a, z, w in ((root, elbow, r * 1.35), (elbow, wrist, r * 1.1)):                                               # the arm: two great crystals with a knee of ice
        a, z = A(a, float), A(z, float)
        b.solid(name, [turn_(F.loft([a, a * .6 + z * .4, z + (z - a) * .06], [w * 1.1, w, w * .8], 6, (0, 1, 0)))], I.tone(a * k, z * k, .5, .0, .45))
    b.solid(name, [turn_(F.blob(q, (r * f,) * 3)) for q, f in ((elbow, 1.25), (wrist, 1.15))], lambda c, n: I.step(.5 + .4 * n[:, 2] + .4 * (I.chance(n) - .5)))
    for ln in lines:
        c = F.curve(ln, 5)
        b.solid(name, [turn_(F.loft(c, [r * .62, r * .54, r * .46, r * .36, r * .26, r * .10], 5, (0, 1, 0)))], I.tone(c[0] * k, c[-1] * k, .4, .1, .9))
        I.grow(b, name, (c[4] * .5 + c[5] * .5) * k, (c[5] + (c[5] - c[4]) * .5) * k, r * .55, low=.5, kids=0)
    w = A(wrist, float)                                     # a cluster on the wrist
    I.grow(b, name, (w - (0, -.1, .1)) * k, (w + (-.05, -.55, 1.05)) * k, r * 1.1, low=.1, kids=2)
    e = A(elbow, float)
    I.grow(b, name, e * k, (e + (.25, .45, .75)) * k, r * .9, low=.1, kids=1)
