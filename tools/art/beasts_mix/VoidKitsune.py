"""VoidKitsune in the MIX look: a golden flame plate with a stone on the brow of the mask, a nose of its own, a cast bell on its golden rope, violet strokes on the brow, dark cuffs above the paws"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.05
LEAN, SIZE = 3, {"Head": .60, "LegFR": 1.06}
TILT = {"Head": 13, "Jaw": 38}
A = np.array
LIGHT = (170, 110, 255)
gold = lambda mid, col: col[0] > 140 and col[0] - col[2] > 70                                                   # noqa: E731


def cubed(b, part, which, least=.5):
    """hard pieces that are flesh or armour of the creature itself become cubes like the rest of it. which = by colour, least = smaller pieces stay"""
    p = b.pet.parts[part]
    v = A([tuple(q) for q in p.verts])
    for g in X.groups_of(p.faces):
        w = v[sorted({j for i in g for j in p.faces[i]})]
        if np.ptp(w, 0).max() > least and which(np.mean([p.cols[i] for i in g], 0)):
            for i in g:
                p.uvs[i] = True


def tips(b, part, blue, far, end):
    """the outer half of every lock in a lighter tone, its tip in the lightest"""
    p = b.pet.parts[part]
    v = A([tuple(q) for q in p.verts])
    for g in X.groups_of(p.faces):
        if p.uvs[g[0]]:
            continue
        ids = sorted({j for i in g for j in p.faces[i]})
        w = v[ids]
        if np.ptp(w, 0).max() < .45 or len(ids) > 26 or not blue(np.mean([p.cols[i] for i in g], 0)):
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
    for n in b.pet.order:
        if n.startswith("Tail") and b.pet.parts[n].kind == "part":      # white at the root, violet towards the flames
            tips(b, n, lambda c: min(c) > 130, A((150, 92, 244.0)), A((122, 62, 226.0)))
    cubed(b, "Head", lambda c: c[2] > 185, 1.2)           # the mask of porcelain is its face: cubes
    cubed(b, "Jaw", lambda c: min(c) > 100, .8)
    h = b.pet.parts["Head"]
    h.sign = [False] * len(h.faces)
    h.cols = [(222, 220, 248) if u and (c[0] < 80 and c[1] < 60 or c[2] < 120) and np.mean([h.verts[j][1] for j in f]) < -2.3 else c for c, u, f in zip(h.cols, h.uvs, h.faces)]
    for n in b.pet.order:                                   # pure white would lose its edges in the light of the game
        q = b.pet.parts[n]
        if q.kind == "part":
            q.cols = [tuple(A(c) * (.90, .90, .97)) if min(c) > 222 else c for c in q.cols]
    p = b.pet.parts["Body"]
    p.sign = [False] * len(p.faces)
    b.light = b.pet.parts["BodyGlow"].glow
    X.drop(b, "BodyGlow", lambda mid, col: True)            # three strokes of foxfire on the flank: set into the cubes again below
    t = np.radians(13)
    tip = A(((1, 0, 0), (0, np.cos(t), -np.sin(t)), (0, np.sin(t), np.cos(t)))) @ A((0, -1.80, .06)) * 1.46 + (0, -2.42, 5.98)
    b.put("Head", X.rings([X.ring_of(4, tip + (0, y, 0), A((1.0, 0, 0)), A((0, 0, 1.0)), .07) for y in (-.03, .2)], [(58, 34, 100)]), studs=False)      # the step sees that a nose of its own will come
    X.drop(b, "Bell", lambda mid, col: abs(mid[0]) < .45)


def dress(b, M):
    p = A(tuple(b.pet.parts["Bell"].pivot))
    at = p + (0, -.16, -.08)
    cup, clap = X.bell(at, .42)
    b.put("Bell", cup, clap, studs=False)
    t = np.radians(13)
    R = A(((1, 0, 0), (0, np.cos(t), -np.sin(t)), (0, np.sin(t), np.cos(t))))
    H = M["Head"]
    o, dn = R @ X.unit((0, -.72, .70)), R @ X.unit((0, -.70, -.72))
    at_ = R @ A((0, -.40, .60)) * 1.46 + (0, -2.42, 5.98)   # the brow of the mask
    p = at_ + o * (max(H.face(at_ + dn * e, o) @ o for e in (-.35, -.1, .15, .35)) - at_ @ o)
    b.put("Head", X.plate(p - dn * .48 + o * .02, o, dn, .27, .86, "gold", .08, .34, ridge=False, rivets=False), X.scale(p - dn * .50 + (.30, 0, 0) - o * .02, o + A((.3, 0, 0)), dn * -1 + (.55, 0, 0), .62, .13, "gold", .06),
          X.scale(p - dn * .50 - (.30, 0, 0) - o * .02, o - A((.3, 0, 0)), dn * -1 - A((.55, 0, 0)), .62, .13, "gold", .06), studs=False)
    set_, stone = X.jewel(p - dn * .06 + o * .10, o, .15, LIGHT, "gold", 8, up=-dn, long=1.5)
    b.put("Head", set_, studs=False)
    b.put("HeadGlow", stone, studs=False)
    X.nose(b, H, "Head", (58, 34, 100))
    PORCELAIN = ((150, 140, 204), (222, 218, 244), (240, 238, 255))
    PAINT = ((84, 40, 170), (124, 66, 230), (180, 130, 255))
    for s in (1, -1):                                       # the brows of the mask sweep from the stone to the temples, a violet stroke under each
        o_ = R @ X.unit((.30 * s, -.68, .68))
        d_ = X.unit(A((s, 0, 0)) - dn * .30)
        for e, long, wide, tone in ((-.36, 1.02, .19, PORCELAIN), (.02, 1.06, .20, PORCELAIN), (-.17, .92, .055, PAINT), (.24, .84, .055, PAINT)):
            q = p + A((.27 * s, 0, 0)) + dn * e
            q = q + o_ * (max(H.face(q + d_ * g * long, o_) @ o_ for g in (.1, .4, .7)) - q @ o_)
            b.put("Head", X.scale(q + o_ * (.02 if tone is PORCELAIN else .05), o_, d_, long, wide, tone, .09), studs=False)
    for s in (1, -1):
        for y, z, k in ((-.12, 3.76, 1.0), (.36, 3.74, .84), (.82, 3.74, .68)):
            f = M["Body"].face((0, y, z), (s, 0, 0))
            b.put("BodyGlow", X.beam((f[0], y - .10 * k, z - .34 * k), (f[0], y + .14 * k, z + .32 * k), (s, 0, 0), (0, 1, 0), .07, .16 * k, b.light), studs=False)
    for tag in ("FR", "HL", "HR"):
        lo, hi = M["Shin" + tag].box(.80, 1.10)
        b.put("Shin" + tag, X.cuff((lo[0], lo[1], .80), (hi[0], hi[1], 1.08), "night", "gold", .07, .05, stitches=False, buckle=False), studs=False)
