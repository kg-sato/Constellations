"""CometTadpole in the MIX look: calm ice on the great skull, a ring through its lip and the chain of the harpoon that never pulled it in"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.15
DARK = (10, 30, 92)
BARE = ("Head",)
SIZE = {"Head": .68, "Jaw": .80}                            # large cubes: with small ones the skull was a pile of thin slabs


def PAINT(part, at, way, colour):
    """calm ice: the crown pale, the face blue, no change of shade from step to step"""
    if part not in ("Head", "Jaw") or np.linalg.norm(np.array(colour, float) - DARK) < 60:
        return colour
    return (176, 224, 250) if part == "Head" and at[2] > CROWN[0] + .55 * min(abs(at[0]), .9) else (52, 128, 226)      # it runs down to a point between the eyes


CROWN = [0.0]


def before(b):
    from beasts import _ice as I
    b.game = 5.44                                           # its height in the game as in the carved twin: the builder measures it on pieces that are cut anew here
    f = b.heads[0]
    CROWN[0] = f.at((0, -1.0, .62))[2]
    way, at = X.unit(F.turn((f.tilt, 0, 0)) @ np.array((.55, -.82, .12))), f.at((1.02, -2.02, .56))
    for s, tag in ((1, "L"), (-1, "R")):                    # the plate of its eye is closed: here is how one looks into it
        b.pet.parts["Lid" + tag].way = way * (s, 1, 1), at * (s, 1, 1)
    for part in ("Head", "Jaw"):                            # its ice was thrown together facet by facet: on cubes that is a patchwork, so the shade follows the light only
        p = b.pet.parts[part]
        v = np.array([tuple(q) for q in p.verts])
        for i, (g, u) in enumerate(zip(p.faces, p.uvs)):
            if u and np.linalg.norm(np.array(p.cols[i], float) - DARK) > 40:
                n = X.unit(np.cross(v[g[1]] - v[g[0]], v[g[2]] - v[g[0]]))
                p.cols[i] = tuple(float(c) for c in np.ravel(I.step(np.array([.60 + .34 * n[2]]))))


A_ = np.array


def dress(b, M):
    f = b.heads[0]
    a = f.at((-.98, -.62, 1.34)) - np.array((.42, -.28, -1.0)) / 1.12 * .95       # the shaft of the harpoon: its chain is torn off
    b.put("Head", X.link(a, (.42, -.28, -1), (0, 1, 0), .34, .34, .05, "iron"),
          X.chain([a + (-.10, -.06, -.12), a + (-.42, -.10, -.42), a + (-.56, .0, -.86), a + (-.52, .10, -1.30)], .34, .22, .048, "iron", (1, 0, 0)), studs=False)
    brow = X.F.hull([(.08, -2.42, .82), (.12, -2.72, .64), (1.26, -2.20, 1.26), (1.98, -1.10, 1.60), (1.70, -1.80, .84), (.30, -2.52, .42), (.70, -1.3, 1.52), (1.5, -.6, 1.1)])
    brow = A_(brow[0]) * (1.06, 1.05, 1.0) + (0, -.04, .06), brow[1]
    skin = X.F.bare(f.h(*X.F.both(brow)))                   # the carved brow lies over the cubes as two cut pieces of ice
    b.put("Head", skin.paint(lambda c, n: np.where((n[:, 2] > .25)[:, None], np.array((226, 246, 255.0)), np.where((n[:, 2] < -.3)[:, None], np.array((36, 96, 204.0)), np.array((140, 206, 250.0))))), studs=False)
    B = M["Head"]
    z = f.at((0, 0, -.13))[2]
    y = min(B.face((x, 0, z + e), (0, -1, 0))[1] for x in (-.7, -.35, 0, .35, .7) for e in (0, .1))
    d, m = (24, 78, 184), (92, 176, 246)
    b.put("Head", X.beam((-.95, y - .02, z + .06), (.95, y - .02, z + .06), (0, -1, 0), (0, 0, 1), .16, .26, m), studs=False)      # a lip of ice from corner to corner
    for s in (1, -1):
        p = B.face(f.at((.30 * s, -2.6, .27)), (0, -1, 0))
        b.put("Head", X.hole(p, (.15 * s, -1, .1), .15, d, 24 * s), studs=False)
    q = M["Jaw"].face(f.j((np.array([(-.52, -2.9, -.70)]), []))[0][0][0], (0, -1, 0))      # the ring of a hook that it bit through
    b.put("Jaw", X.link(q + (0, -.02, .10), (0, -.2, 1), (1, -.8, 0), .50, .46, .06, "iron"), studs=False)
