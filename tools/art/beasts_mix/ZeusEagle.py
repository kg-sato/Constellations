"""ZeusEagle in the MIX look: the aegis as a plate of night-blue steel with a golden rim, a set stone and two wings of golden scales, a laurel of forged leaves, a cloud of blocks. The lily of light
in its talons stays as it is"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "round", 1.0, 1.0
A = np.array
LIGHT = (255, 232, 96)
LEAN, COUNT = 3, 36
SIZE, BARE = {"Head": .56}, ("Head",)
PUFFS = ((0, .75, 1.45, .98), (.98, .50, 1.22, .76), (-.98, .70, 1.15, .82), (.62, 1.70, 1.32, .78), (-.58, 1.82, 1.42, .72), (1.72, .95, 1.02, .52), (-1.78, 1.05, .98, .56), (.10, -.12, 1.02, .58), (1.30, 1.65, 1.02, .46), (-1.32, .10, .88, .46))
STEEL = ((22, 32, 104), (44, 78, 190), (255, 214, 104))
gold = lambda mid, col: col[0] > 150 and col[0] - col[2] > 80                                                   # noqa: E731


def tips(b, part, blue, far, end):
    """the outer half of every feather in a lighter tone, its tip in the lightest"""
    p = b.pet.parts[part]
    v = A([tuple(q) for q in p.verts])
    for g in X.groups_of(p.faces):
        if p.uvs[g[0]]:
            continue
        ids = sorted({j for i in g for j in p.faces[i]})
        w = v[ids]
        if np.ptp(w, 0).max() < .45 or len(ids) > 16 or not blue(np.mean([p.cols[i] for i in g], 0)):
            continue
        c = w.mean(0)
        ax = np.linalg.svd(w - c)[2][0]
        s = (w - c) @ ax
        lo, hi = s.min(), s.max()
        wide = [np.ptp(w[near], 0).max() for near in (s < lo + .12 * (hi - lo), s > hi - .12 * (hi - lo))]
        for i in g:
            u = ((v[list(p.faces[i])].mean(0) - c) @ ax - lo) / (hi - lo)
            u = 1 - u if wide[0] < wide[1] else u
            if u > .5:
                p.cols[i] = tuple(end if u > .86 else F.mix(A(p.cols[i], float), far, .62))


def before(b):
    p = b.pet.parts["Cloud"]                                # its round puffs become blocks like the clouds of the game
    p.verts, p.faces, p.cols, p.uvs = [], [], [], []
    for n in ("WingL", "WingR", "Tail"):
        tips(b, n, lambda c: c[2] > 90 and c[2] > c[0] * 1.35, A((120, 168, 255.0)), A((236, 244, 255.0)))
    for q in b.pet.parts.values():                          # pure white would lose its edges in the light of the game
        if q.kind == "part":
            q.cols = [tuple(A(c) * (.90, .92, .97)) if min(c) > 222 else c for c in q.cols]
    X.drop(b, "Body", lambda mid, col: abs(mid[0]) < .80 and mid[1] < -1.0 and mid[2] < 4.25 and min(col) > 150)      # the lowest locks of the ruff hung over the aegis
    f = b.heads[0]
    X.drop(b, "Head", lambda mid, col: col[0] - col[2] > 45 and mid[1] > f.at((0, -.44, 0))[1] and mid[2] > f.at((0, 0, .20))[2])
    X.drop(b, "Body", lambda mid, col: abs(mid[0]) < 1.0 and mid[1] < -1.25 and 2.3 < mid[2] < 4.2 and (gold(mid, col) or col[2] > 170 and col[0] < 110 and mid[1] < -1.6))
    X.drop(b, "BodyGlow", lambda mid, col: True)


def dress(b, M):
    B = M["Body"]
    y = min(B.face((x, 0, z), (0, -1, 0))[1] for x in (-.3, 0, .3) for z in (2.9, 3.3, 3.7)) - .16
    out = X.unit((0, -1, -.18))
    at = lambda x, z, o=0: A((x, y - (3.9 - z) * -.18 - o + abs(x) * .28, z))                                   # noqa: E731
    for s in (1, -1):
        for i in (2, 1, 0):
            b.put("Body", X.scale(at((.42 + .26 * i) * s, 3.98 - .06 * i), out + A(((.25 + .2 * i) * s, 0, 0)), (.42 * s, 0, -1), .80 - .12 * i, .17, "gold", .07), studs=False)
    b.put("Body", X.plate(at(0, 4.02, .05), out, (0, 0, -1), .56, 1.12, STEEL, .11, .22, rivets=True, ridge=False), studs=False)
    set_, stone = X.jewel(at(0, 3.46, .16), out, .24, LIGHT, "gold", 8, long=1.25)
    b.put("Body", set_, studs=False)
    b.put("BodyGlow", stone, studs=False)
    f, H = b.heads[0], M["Head"]
    for s in (1, -1):                                       # the laurel: leaves in pairs from the temple to the nape
        for i, (y_, z) in enumerate(((-.16, .40), (.06, .42), (.28, .43), (.50, .42))):
            for e in (1, -1):
                o = X.unit((s, .08 * i, .12))
                q = H.face(f.at((.2 * s, y_, z)), o)
                b.put("Head", X.scale(q + o * .03 + (0, 0, .03 * e), o + A((0, 0, .25 * e)), (0, -.80, .60 * e), .46, .125, "gold", .07), studs=False)
    for i, (x, y_, z, r) in enumerate(PUFFS):
        t = np.radians((8, -14, 12, -6, 16, -10, 6, 10, -12, 14)[i])
        u, w = A((np.cos(t), np.sin(t), 0)), A((-np.sin(t), np.cos(t), 0))
        ro = lambda h, k: X.square(A((x, y_, z + h * r)), u, w, r * .92 * k, r * .88 * k, r * .22 * k)             # noqa: E731, B023
        b.put("Cloud", X.rings([ro(-.72, .74), ro(-.50, 1), ro(.42, 1), ro(.68, .76)], [(96, 116, 196), (186, 206, 246), (228, 240, 255)]), studs=False)
