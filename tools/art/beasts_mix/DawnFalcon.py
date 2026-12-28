"""DawnFalcon in the MIX look: every leaf of its gate is a gold frame with a slab of enamel in it, a breast of ivory scales under the collar, the ivory of its body in cubes, a star with eight points in the disc of the sun"""
import sys

import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "round", 1.0, 1.05
TILT, BARE, SIZE = {"Head": 4}, ("Head",), {"Head": .5, "Body": .8}
A = np.array
IVORY, CORAL = ((206, 160, 160), (250, 236, 226), (255, 255, 252)), ((186, 62, 84), (255, 136, 98), (255, 204, 160))


def enamel(root, tip, side, half, bands, trim=(255, 190, 52), thick=.06, rim=.20, end="round", bow=(0, 0, 0)):
    """takes the place of D.slat, the feathers of enamel of First Light: a frame of gold, cut as one plate, and a thicker slab in bands in it, on both sides"""
    a, d = A(root, float), A(tip, float) - A(root, float)
    s = X.unit(A(side, float) - X.unit(d) * (A(side, float) @ X.unit(d)))
    n = np.cross(X.unit(d), s)
    form = {"round": ((0, 1), (.86, .98), (1, .46)), "point": ((0, 1), (.80, .98), (1, .06)), "flat": ((0, 1), (1, 1))}[end]
    wide = lambda t: np.interp(t, (0, 1), half) * np.interp(t, *zip(*form))                                     # noqa: E731
    at = lambda t, w, h: a + d * t + s * w + n * h + A(bow, float) * np.sin(np.pi * t)                          # noqa: E731
    line = [(t, 1) for t, _ in form] + [(t, -1) for t, _ in form[::-1]]
    gold = A(trim if np.isscalar(trim[0]) else F.ramp(trim, .55), float)                                       # one colour or a ramp
    f = X.rings([[at(t, e * wide(t), h) for t, e in line] for h in (-thick * .75, thick * .75)], [gold])
    f.c = [X.lighter(gold, .30) if abs(F.normal(q) @ n) < .3 else c for q, c in zip(f.q, f.c)]
    k = .88 if end == "point" else 1                        # the last band has to show before the point begins
    stops = [.03, *[t * k for t, _ in bands[:-1]], {"round": .93, "point": .975, "flat": .97}[end]]
    return X.join(f, X.rings([[at(t, w * wide(t) * (1 - rim * 1.5), h * thick * 1.5) for w, h in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for t in stops], [c for _, c in bands]))


_part = F.Beast.part


def part(self, *a, **k):
    D = sys.modules.get("beasts._s16_dawn")                 # the builder has read it by now; the first build of the step (with the old tools) keeps the old feathers
    if D and F.horn is X.horn:
        D.slat = enamel
    return _part(self, *a, **k)


F.Beast.part = part


def before(b):
    p = b.pet.parts["Body"]
    p.sign = [False] * len(p.faces)                         # the white of its breast is painted on the cubes, not laid over them
    X.drop(b, "Body", lambda mid, col: 3.2 < mid[2] < 6.3 and abs(mid[0]) < 1.5 and (min(col) > 165 and mid[1] < -.4 and mid[2] > 3.9 or mid[1] > .6 and col[0] > 150 and col[2] > 70))      # the old down
    X.drop(b, "Body", lambda mid, col: mid[1] < -.5 and mid[2] > 5.4 and np.hypot(mid[0] / 1.08, (mid[2] - 6.9) / .86) < 1.58)      # the inner rows of its collar sank into the cubes
    X.drop(b, "Sun", lambda mid, col: abs(mid[1] - b.pet.parts["Sun"].pivot[1]) > .1)      # the star with four points looked like a cross


def dress(b, M):
    B = M["Body"]
    for z, count, gap in ((3.95, 3, .52), (4.35, 4, .50), (4.75, 5, .48), (5.15, 4, .50), (5.75, 3, .50), (6.12, 4, .46), (6.50, 3, .46), (6.85, 2, .46)):
        for x in (np.arange(count) - (count - 1) / 2) * gap:
            y = min(B.face((x + dx, 0, z - dz), (0, -1, 0))[1] for dx in (-.12, .12) for dz in (.05, .35, .55))
            b.put("Body", X.scale((x, y - .05, z + .06), X.unit((x * .5, -1, 0)) + (0, 0, .16), (0, 0, -1), .72, gap * .54, IVORY if z not in (4.35, 6.12) else CORAL, .08), studs=False)
    for z, count in ((4.45, 3), (4.98, 4), (5.51, 3), (6.04, 4)):      # coverts down its back
        for x in (np.arange(count) - (count - 1) / 2) * .56:
            y = max(B.face((x + dx, 0, z - dz), (0, 1, 0))[1] for dx in (-.12, .12) for dz in (.05, .4, .7))
            b.put("Body", X.scale((x, y + .05, z + .08), (x * .3, 1, .16), (0, 0, -1), .86, .31, CORAL, .09), studs=False)
    p = b.pet.parts["Sun"]
    c = A(tuple(p.pivot))
    b.put("Sun", F.bare([F.gem(c + (0, .27 * s, 0), (0, s, 0), 8, .74, .36, .10) for s in (1, -1)]).paint(lambda q, n: F.mix((226, 96, 74), (255, 190, 130), np.clip(.5 + .5 * n[:, 2], 0, 1))), studs=False)
