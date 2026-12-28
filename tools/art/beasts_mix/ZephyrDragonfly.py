"""ZephyrDragonfly in the MIX look: a tail of square rings with light in their seams, a stone set in gold on its chest, cuffs above the claws"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, .84
LEAN, COUNT = 3, 36
A = np.array
SCALE, TOP, DEEP, LIGHT = (28, 190, 148), (104, 244, 190), (8, 76, 92), (255, 240, 112)
PATH = F.curve([(0, 1.2, 3.35), (.05, 2.4, 2.62), (.35, 3.8, 1.95), (.95, 5.2, 1.70), (1.45, 6.25, 2.35), (1.50, 6.30, 3.65)], 13)      # as in the builder
THICK = (.46, .50, .48, .46, .44, .42, .40, .38, .35, .33, .31, .28, .26, .22)
PARTS = ("Tail", "Tail2", "Tail3")
LIMB = {"FL": (A((1.10, -1.15, 2.30)), A((.98, -1.95, 1.95))), "FR": (A((1.14, -.95, 2.25)), A((1.05, -1.60, 1.70))), "HL": (A((1.02, -.02, 2.02)), A((.92, -.10, 1.10))), "HR": (A((1.02, .20, 2.05)), A((.92, .35, 1.15)))}      # knee and wrist


def before(b):
    X.LEAN[0] = 0                                           # only the wings and horns of the builder are lean, not the face and the gear
    X.drop(b, "BodyGlow", lambda mid, col: True)
    for tag in LIMB:
        X.drop(b, "Shin" + tag, lambda mid, col: col[2] < 130 and col[0] > 180)
    for n in PARTS:                                         # single rings do not hang together: as cubes most of them were lost
        p = b.pet.parts[n]
        keep = [i for i, u in enumerate(p.uvs) if not u]
        for k in ("faces", "cols", "uvs", "sign"):
            setattr(p, k, [getattr(p, k)[i] for i in keep])


def wrap(a, z, t, long, r, *k, **how):
    """a cuff for a limb that runs askew from a to z: t = where, as a share of the way, long = half its height, r = half its width"""
    a, z = A(a, float), A(z, float)
    u = X.unit(a - z)
    x = X.unit(A((1.0, 0, 0)) - u * u[0])
    R, c = np.stack([x, np.cross(u, x), u], 1), a + (z - a) * t
    s = X.cuff((-r, -r, -long), (r, r, long), *k, **how)
    return F.Skin([(np.asarray(q) @ R.T + c).view(X.Kept) for q in s.q], s.c)


def dress(b, M):
    for q in b.pet.parts["Neck"].verts:                     # its sides may not lie in the planes of the head's
        q.x *= 1.03
    H = M["Head"]
    s = H.snout
    X.drop(b, "HeadFace", lambda mid, col: min(col) > 140 and H.into(mid)[2] > s["z0"] + .35 * (s["z1"] - s["z0"]))      # a tooth that had moved up to the brow
    for tag, (k, w) in LIMB.items():
        m = A((1 if tag[1] == "L" else -1, 1, 1))
        b.put("Shin" + tag, wrap(k * m, w * m, .66, .11, .30, ((10, 60, 74), (16, 104, 108), (120, 220, 200)), "gold", .06, .045, stitches=False, buckle=False, rivets=False), studs=False)
    p = M["Body"].face((0, 0, 2.98), (0, -1, 0))
    set_, stone = X.jewel(p + (0, -.16, .02), (0, -1, -.15), .26, LIGHT, "gold", 8, long=1.25)
    b.put("Body", set_, studs=False)
    b.put("BodyGlow", stone, studs=False)
    for i in range(13):
        p, q = PATH[i], PATH[i + 1]
        d = q - p
        t = X.unit(d)
        x = X.unit(A((1.0, 0, 0)) - t * t[0])
        y = np.cross(t, x)
        r, m = THICK[i], F.mix(SCALE, DEEP, .42 * (i % 2))
        ro = lambda a, k: X.square(p + d * a, x, y, r * k, r * k, r * .22)                                       # noqa: E731, B023
        s = X.rings([ro(.02, .86), ro(.10, 1.04), ro(.62, 1.04), ro(.72, .86)], [X.lighter(m, .24), m, X.lighter(m, -.2)])
        s.c = [F.mix(c, TOP, max(0, F.normal(g)[2]) * .55) for g, c in zip(s.q, s.c)]
        b.put(PARTS[0 if i < 5 else 1 if i < 9 else 2], s, studs=False)
