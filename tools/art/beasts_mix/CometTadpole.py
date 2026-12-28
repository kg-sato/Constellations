"""CometTadpole in the MIX look: calm ice on the great skull, a ring through its lip and the chain of the harpoon that never pulled it in"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.15
DARK = (10, 30, 92)


def before(b):
    from beasts import _ice as I
    b.game = 5.44                                           # its height in the game as in the carved twin: the builder measures it on pieces that are cut anew here
    f = b.heads[0]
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


def dress(b, M):
    f = b.heads[0]
    a = f.at((-.98, -.62, 1.34)) - np.array((.42, -.28, -1.0)) / 1.12 * .95       # the shaft of the harpoon: its chain is torn off
    b.put("Head", X.link(a, (.42, -.28, -1), (0, 1, 0), .34, .34, .05, "iron"),
          X.chain([a + (-.10, -.06, -.12), a + (-.42, -.10, -.42), a + (-.56, .0, -.86), a + (-.52, .10, -1.30)], .34, .22, .048, "iron", (1, 0, 0)), studs=False)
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
