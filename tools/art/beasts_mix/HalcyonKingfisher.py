"""HalcyonKingfisher in the MIX look: a golden socket with rivets and a set stone that holds the spear, copper scales on its breast, a golden band on each shank"""
import numpy as np

import _fine as X

PUPIL, FIERCE, EYE = "round", 1.0, .95
A = np.array
LIGHT = (150, 242, 255)
LEAN, COUNT = 3, 36
FEATHER = ((14, 60, 140), (28, 150, 214), (140, 226, 250))
FOAM = A((236, 248, 255.0))
COPPER = ((150, 58, 30), (240, 124, 52), (255, 196, 122))
gold = lambda mid, col: col[0] > 150 and col[1] > 110 and col[0] - col[2] > 80                                  # noqa: E731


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
                p.cols[i] = tuple(end if u > .86 else X.F.mix(A(p.cols[i], float), far, .74))


def before(b):
    for n in ("WingL", "WingR", "Tail", "Head"):
        tips(b, n, lambda c: c[2] > 120 and c[2] > c[0] * 1.5, A((178, 238, 252.0)), FOAM)
    X.drop(b, "Body", lambda mid, col: col[0] > 170 and col[2] < 130)      # the small copper mail: larger scales take its place
    f = b.heads[0]
    p = f.at((0, -.78, .46))
    X.drop(b, "Head", lambda mid, col: np.linalg.norm(mid - p) < .30 and gold(mid, col))
    X.drop(b, "HeadGlow", lambda mid, col: np.linalg.norm(mid - p) < .35)


def dress(b, M):
    f = b.heads[0]
    t = np.radians(22)
    R = A(((1, 0, 0), (0, np.cos(t), -np.sin(t)), (0, np.sin(t), np.cos(t))))
    set_, stone = X.jewel(f.at((0, -.80, .49)), R @ A((0, -.40, .90)), .17, LIGHT, "gold", 8, up=R @ A((0, 1, .3)), long=1.35)
    b.put("Head", set_, studs=False)
    b.put("HeadGlow", stone, studs=False)
    for s in (1, -1):                                       # rivets where the socket holds the blade
        for y, z in ((-.50, .17), (-.50, -.02), (-.86, .06)):
            b.put("Head", X.stud(f.at((.395 * s if y > -.8 else .372 * s, y, z)), R @ A((s, -.05, .25)), .06, "gold"), studs=False)
    for i, (y, x) in enumerate(((-.10, 0), (-.34, .26), (-.34, -.26))):       # three feathers of steel on the flat of its crown
        o, d = R @ X.unit((x * .5, -.12, 1)), R @ A((x * .8, 1, 0))
        q = f.at((x, y, .55))
        q = q + o * (max(M["Head"].face(q + d * e, o) @ o for e in (.1, .5)) - q @ o)
        b.put("Head", X.scale(q - o * .01 - d * .12, o - d * -.12, d, .86, .24, FEATHER, .07), studs=False)
    B = M["Body"]
    for y, z, xs in ((.62, 3.50, (-.32, .32)), (.14, 3.18, (-.44, 0, .44)), (-.36, 2.84, (-.44, 0, .44)), (-.84, 2.56, (-.26, .26))):      # copper scales below, the front ones on top
        for x in xs:
            o = X.unit((x * .5, -.30, -1))
            q = B.face((x, y, z + .4), o)
            b.put("Body", X.scale(q + (0, -.10, .02), o - A((0, .14, 0)), (0, 1, .42), .82, .27, COPPER, .09), studs=False)
    for s, tag in ((1, "L"), (-1, "R")):                    # a golden band round each shank
        k, z = A((.56 * s, .85, 3.20)), A((.58 * s, 1.57, 2.80))
        w = X.unit(z - k)
        d, m, l = X.tones("gold")
        b.put("Leg" + tag, X.rings(*X.turned(k * .45 + z * .55, w, [(-.10, .16), (-.10, .25), (-.03, .29), (.03, .29), (.10, .25), (.10, .16)], [d, m, l, m, d, d], 8), loop=True), studs=False)
