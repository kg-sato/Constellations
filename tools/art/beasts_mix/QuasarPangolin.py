"""QuasarPangolin in the MIX look: every scale of its coat is a forged blade with a rim, a groove and a ridge, laid on the cubes, scales on the bridge of its snout too; a necklace of set star stones
between golden beads"""
import numpy as np

import _fine as X

PUPIL, FIERCE, EYE = "slit", 1.0, 1.05
LEAN, SIZE = 2, {"ArmL": .93}
TILT = {"Head": 13, "Jaw": 37}
A = np.array
LIGHT = (96, 220, 255)
SKY = A((156, 206, 255.0))      # the light rim of a carved scale
BLADE = ((34, 44, 128), (66, 98, 226), (170, 208, 255))
DEEPER = ((22, 28, 96), (46, 66, 178), (150, 198, 255))       # every second row, so that the rows can be told apart
T_ = np.radians(13)
WAYS = {"Body": (0, .80, -.45), "Leg": (0, -.2, -1), "Shin": (0, -.2, -1), "Arm": (.3, .1, -1), "Fore": (0, -.8, -.6), "Head": (0, np.cos(T_), np.sin(T_) + .28), "Tail": None}
flat = lambda col, c: np.abs(A(col, float) - c).max() < 46                                                       # noqa: E731


def coat(b):
    """takes the carved scales off and remembers where each one lay: [(part, middle, way out, way down, length, half its width, height of its dome), ...]"""
    got = []
    for name in list(b.pet.order):
        kind = next((k for k in WAYS if name.startswith(k)), None)
        p = b.pet.parts[name]
        if kind is None or p.kind != "part":
            continue
        v = A([tuple(q) for q in p.verts])
        skin = v[sorted({j for f, u in zip(p.faces, p.uvs) if u for j in f})]
        gone, seats = set(), []
        groups = [g for g in X.groups_of(p.faces) if not p.uvs[g[0]]]
        for g in groups:                                    # the light rim below each scale tells where it lies
            if flat(np.median([p.cols[i] for i in g], 0), SKY):
                w = v[sorted({j for i in g for j in p.faces[i]})]
                c = w.mean(0)
                ax = np.linalg.svd(w - c)[2]
                core = skin[np.linalg.norm(skin - c, axis=1) < 1.3]
                core = core.mean(0) if len(core) else skin.mean(0)
                n = ax[2] * (1 if ax[2] @ (c - core) > 0 else -1)
                way = A(WAYS[kind], float) * (1 if c[0] > 0 or kind != "Arm" else A((-1, 1, 1))) if WAYS[kind] else tail(c)
                d = X.unit(way - n * (way @ n))
                s = np.cross(d, n)
                got.append((name, c, n, d, np.ptp(w @ d), np.ptp(w @ s) / 2, ((w - c) @ n).max()))
                seats.append(c)
                gone |= set(g)
        for g in groups:
            w = v[sorted({j for i in g for j in p.faces[i]})]
            if g[0] not in gone and seats and min(np.linalg.norm(w.mean(0) - c) for c in seats) < .30 and np.mean([p.cols[i][2] - p.cols[i][0] for i in g]) > 60:
                gone |= set(g)
        p.faces, p.cols, p.uvs, p.sign = ([x for i, x in enumerate(k) if i not in gone] for k in (p.faces, p.cols, p.uvs, list(getattr(p, "sign", [False] * len(p.faces)))))
    return got


LINE = A([(0, 1.75, 3.00), (.05, 2.75, 2.00), (.35, 3.75, 1.25), (1.05, 4.65, 1.02), (1.95, 5.05, 1.55), (2.45, 4.85, 2.75), (2.45, 4.45, 3.85)])


def tail(c):
    i = int(np.argmin(np.linalg.norm((LINE[1:] + LINE[:-1]) / 2 - c, axis=1)))
    return X.unit(LINE[i + 1] - LINE[i])


def before(b):
    b.coat = coat(b)
    X.drop(b, "Pearls", lambda mid, col: True)
    X.drop(b, "PearlsGlow", lambda mid, col: True)


def dress(b, M):
    print("DBG scales", len(b.coat))
    for name, c, n, d, long, wide, high in b.coat:          # over the light of the coat and over the highest cube below it
        s = np.cross(d, n)
        near = [c + d * e * long + s * x * wide for e in (-.4, 0, .35) for x in (-.6, 0, .6)]
        up = [M[name].face(q - n * .15, n) for q in near]
        up = [(q - c) @ n for q, p in zip(up, near) if np.linalg.norm(q - p) < .6]
        c = c + n * max([high - .02] + [min(q + .02, .42) for q in up])
        b.put(name, X.scale(c - d * long * .5, n + d * .10, d, long * 1.02, wide, BLADE if int(np.floor(c @ d * 1.6)) % 2 else DEEPER, .10 + .05 * wide), studs=False)
    for i, a in enumerate(np.radians(np.linspace(-150, 150, 13))):      # the places of the old pearls
        q = np.cos(a) * .5 + .5
        o = X.unit((np.sin(a), -np.cos(a) * .9 - .15, -.12))
        p = A((np.sin(a) * (.98 + .14 * q), -1.72 - .62 * q + .25 * (1 - q), 4.92 - .98 * q ** 1.6 + .38 * (1 - q)))
        r = .15 + .13 * q ** 2
        if i % 3 == 0:
            set_, stone = X.jewel(p, o, r, LIGHT, "gold", 8)
            b.put("Pearls", set_, studs=False)
            b.put("PearlsGlow", stone, studs=False)
        else:
            dk, m, l = X.tones("gold")
            b.put("Pearls", X.rings([X.ring_of(7, p + A((0, 0, 1)) * h * r, A((1.0, 0, 0)), A((0, 1.0, 0)), r * k) for h, k in ((-1, .45), (-.55, .98), (.55, .98), (1, .45))], [dk, m, l]), studs=False)
