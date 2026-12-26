"""motif_lunar (2026-12-23, the owner of References/B_Hub_Wings_Props/REF-046: "The far left design for Lunar crystal looks soo good, try
to actually make that"): Lunar Crystal as that picture draws it, traced point by point: a bent arm of cut silver and a fan of ice shards
that hang free round it. Points and colours are read off the picture (its pixels, the mirror line at x 221). Since 2026-12-25 (the owner: "Make sure all of
the wing models are up to standerds too") every shard is cut twice, round a light core, its rim is a cool light blue, the ice stays as pale as it was, and small
crystals grow at its root and on the arm. Nothing is fused: every shard is a body of its own and bends on its own bone.

blender.exe -b --factory-startup -P tools/art/motif_lunar.py -- LunarShards [norender] [quick] [draft]

Same contract, tools and checks as wild_wings.py, which builds it; its shards may float (`floats`), the picture's do.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wild_wings as ww  # noqa: E402
from wild_wings import *  # noqa: E402,F403
from motif_wings import own, pair  # noqa: E402  (its apart() also checks that no two shards touch)

K = 0.0465                                          # studs to one of the picture's pixels
EDGE = (158, 212, 232)                              # dimmer than the picture's: the hub's sun makes it white
RIM = (84, 94, 110)                                 # the dark line round the silver
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))                                # noqa: E731
P = lambda p: ((221 - p[0]) * K, (225.2 - p[1]) * K)                                         # noqa: E731

# name: outline and raised face (corner for corner, from the outer tip on), the face's colours in its corners, the bevels' from corner to
# corner, and the colours inside the face. The first shard's inner end is behind the arm.
SHARDS = {
    "1": ([(49.4, 68.4), (94.4, 79.6), (146.0, 138.0), (159.0, 163.0), (150.0, 167.2), (69.0, 115.4)],
          [(62.0, 78.0), (91.6, 88.6), (138.0, 140.0), (150.0, 158.0), (144.0, 157.0), (75.0, 109.0)],
          "ecfefe c8f2fa 82b2da 7ba9d2 8ab5d7 dbf8fc", "b2eafb>a9e6fb cafbff>8cc2e6 7fb2dc>6d9ac6 6d9ac6>6488b4 7297c3>8bbde2 c8f7ff>c2f7ff",
          "82,101,cafafd 95,101,b4e5fb 95,114,9dd3ee 108,114,adddf4 108,127,a9d6f1 121,127,a0cdeb 130,144,92c3e6"),
    "2": ([(46.6, 152.4), (83.0, 146.4), (136.0, 164.4), (146.0, 176.6), (131.0, 187.0), (71.6, 181.0)],
          [(58.0, 156.4), (84.0, 152.4), (134.4, 169.0), (141.0, 175.4), (130.0, 181.0), (75.0, 174.4)],
          "b5ebfd c3f1fa d0f2fa e7fbfc d4f9fe ccfafd", "d9fdfd>cbf6fc bdf4f9>84b8dd 89b4d4>7799bc 7294b7>85add1 7ba5cf>709fc9 6797bd>87bbe0",
          "74,163,c1f6ff 85,163,b5eefb 96,163,b2edfc 107,174,9fd8f2 118,174,a6dcf5 126,175,c4f0fa"),
    "3": ([(83.0, 213.6), (103.0, 195.0), (144.4, 192.6), (153.6, 199.4), (145.0, 212.0), (110.6, 226.4)],
          [(88.0, 212.4), (105.0, 199.0), (143.0, 197.0), (147.6, 200.0), (142.4, 208.0), (110.6, 220.0)],
          "e7fcfd dafbfd 84b6db 75a6cf 88b5d7 cdf5fc", "c0e5eb>a3ddf3 d5fbfe>8fc1e6 73a5c6>8cb7d9 6488aa>6689a9 769ec1>89b7d8 acd2e5>c3e9f2",
          "103,205,e4fcfe 111,205,b8ecfb 119,205,a2d9f5 127,205,96c9ea 135,205,81b1d9 111,213,c9f7fd 119,213,b3e7f8"),
    "4": ([(124.6, 262.4), (133.4, 239.0), (160.4, 216.0), (173.0, 214.6), (173.2, 227.0), (152.4, 257.6)],
          [(128.4, 259.6), (138.0, 240.0), (162.4, 219.0), (169.0, 218.4), (168.6, 227.0), (149.6, 254.0)],
          "e7fdfd afe2f4 bae7f5 8dbfdf 92c3e4 bde3ef", "d1f4f6>d6f8fa beeff6>b7e7f5 bae5f6>a9d2f0 688fb6>6b92b9 698fb3>7ea9cc 789fc0>83adc6",
          "161,227,8fc2e5 153,235,ace1f9 145,243,b0e5f9 153,243,bae8f6 145,251,d3f7fb"),
    "5": ([(177.0, 298.6), (169.6, 275.0), (177.6, 246.0), (187.6, 232.0), (195.0, 242.4), (195.0, 277.6)],
          [(178.6, 290.0), (173.0, 274.0), (181.0, 246.4), (187.2, 238.4), (191.0, 244.4), (191.0, 276.4)],
          "d4f7f9 c4eef7 a5d5ee 9ccfea 93c6e7 aed6e6", "cdf9fa>cff6fb caf3f9>bae8f5 cdf9ff>c0ebfc 75a0c3>7da8ca 78a2ca>80a8cc 76a1c4>78a8bf",
          "184,252,8fc4e8 182,260,9acfef 182,268,addef6 182,276,c4f1fb"),
    "a": ([(41.0, 118.6), (57.6, 117.0), (74.0, 127.4), (79.0, 136.6), (72.4, 139.0), (50.0, 132.4)],
          [(44.4, 120.4), (56.8, 119.6), (71.0, 128.0), (74.4, 134.4), (70.4, 136.0), (51.6, 128.0)],
          "c3ecf5 c9f6fa a7d2e7 a2d1e8 9bccea baecfd", "daf3f8>cceff3 c1e1ec>96bfd5 86b0c9>739ebe 7aa5c5>7eabcc 759dc0>739ebe 79a5be>b7d7e4", "59,126,a8def4"),
    "b": ([(61.0, 198.4), (69.0, 191.0), (85.0, 190.0), (89.6, 193.6), (85.0, 199.0), (70.4, 202.6)],
          [(64.0, 198.0), (70.4, 193.0), (84.0, 192.4), (86.4, 193.8), (83.6, 196.6), (70.4, 200.0)],
          "bee9f6 b6eaf8 addff4 a5d5ef a9d7f0 b5e2f2", "cef3fb>d9fcfe cdf8ff>a5cfdf a5cfdf>799dbd 86a8c4>7797b0 92b1c5>83a7bf 83a8c3>8fb5ca", ""),
    "c": ([(96.0, 255.4), (100.0, 244.0), (112.0, 235.6), (117.6, 235.4), (116.4, 243.0), (106.0, 253.6)],
          [(98.0, 253.6), (102.4, 244.8), (112.4, 238.0), (115.0, 237.8), (114.2, 242.4), (104.8, 251.2)],
          "c1e5ef b4e2f2 a9d4e9 a2c9e3 8cb5d1 b8e2f3", "d9f4fb>d4f7fb c7f3ff>cbf1ff a7cce6>9dc1db 84a2bc>97b0c4 7ea0bb>7b9eba 8ca8c0>8ea9ba", ""),
}
# the arm (its lower faces darker and greyer than the picture's, the hub's sky brightens them): its upper edge A, the inner line of the bright band B, the ridge R, its lower edge L, at the tip, the wrist's two ends, the shoulder and the point
A = [(115.4, 89.4), (183.4, 155.0), (180.6, 189.0), (211.4, 218.0), (211.6, 250.0)]
B = [(118.4, 95.6), (178.6, 155.6), (172.4, 191.7), (206.0, 220.7)]
R = [(118.4, 111.4), (164.0, 165.0), (168.6, 193.0), (202.0, 222.6), (209.8, 250.0)]
L = [None, (152.4, 165.6), (159.6, 196.0), (194.4, 226.4), (207.6, 251.0)]
PIVOT["LunarShards"] = dict(Top=(P((202.9, 222.2)), P((169.5, 179.0))), Bottom=(P((203.6, 228.0)), P((178.0, 238.0))))
ww.LOW["LunarShards"], ww.STOP["LunarShards"] = (0, 1, 6), (50, 12)


def paint(W, seg, vs, fs, cs, cls=False):
    """a closed piece whose faces carry the picture's colours: cs = one colour a face, or {corner: colour}"""
    g = seg if isinstance(seg, Geo) else W.geo(seg, cls)
    k0, b = len(g.f), len(g.v)
    W.put(seg, vs, fs, WHITE, cls=cls)
    for k, c in enumerate(cs):
        g.c[k0 + k] = [c[i - b] if isinstance(c, dict) else c for i in g.f[k0 + k]]


def grown(poly, r):
    """a convex outline moved out by r on every side (in for r < 0)"""
    s, n, out = 1 if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) > 0 else -1, len(poly), []
    for i, p in enumerate(poly):
        u, v = ((Vector(poly[(i + k) % n]) - Vector(poly[(i + k - 1) % n])).normalized() for k in (0, 1))
        a, c = Vector((u.y, -u.x)) * s, Vector((v.y, -v.x)) * s
        m = (a + c).normalized()
        out.append(tuple(Vector(p) + m * r / max(m.dot(a), 0.45)))
    return out


ICE, CORE = (118, 184, 230), (214, 249, 255)
# how much of the cool blue is in a shard, and how light its core is: only a breath apart, it stays the pale milky ice the owner picked
TONE = {"1": (0.0, 1.0), "2": (0.16, 0.9), "3": (0.02, 1.0), "4": (0.16, 0.9), "5": (0.04, 1.0), "a": (0.24, 0.8), "b": (0.12, 0.8), "c": (0.24, 0.8)}


def shard(W, seg, name, d, h, e):
    """one cut stone, the same on both sides: e its half rim, h the half height of the picture's face. That face is a crown of facets up to a table round a
    light core; thin light along its edge and in the core, and two small crystals at its inner end"""
    o, f, corner, bevel, inner = SHARDS[name]
    corner, bevel = [rgb(c) for c in corner.split()], [[rgb(c) for c in b.split(">")] for b in bevel.split()]
    seen = [(Vector(P((float(x), float(y)))), rgb(c)) for x, y, c in (q.split(",") for q in inner.split())]
    n, o, f, (deep, light) = 6, [Vector(P(p)) for p in o], [Vector(P(p)) for p in f], TONE[name]
    seen += list(zip(f, corner))
    small = name in "abc"
    p0, p1 = f[0].lerp(f[1], 0.5).lerp(f[0], 0.6), f[3]                                        # its long way: from the outer tip in
    spine = [p0.lerp(p1, 0.3), p0.lerp(p1, 0.68)]
    near = lambda p: min((spine[0].lerp(spine[1], i / 12) for i in range(13)), key=lambda q: (q - p).length)     # noqa: E731
    k_, up = (0.5, 0.05) if small else (0.46, 0.11)
    g = [p.lerp(near(p), k_) for p in f]                                                       # the table
    mid = spine[0].lerp(spine[1], 0.5)

    def tone(p, k=0.0):
        """the picture's colour there, with the shard's own share of the cool blue"""
        ws = [(1 / ((p - q).length ** 2 + 0.01), c) for q, c in seen]
        c = [sum(w * c[i] for w, c in ws) / sum(w for w, _ in ws) for i in range(3)]
        return mixc(c, ICE, min(deep + k, 1))
    vs, fs, cs = [], [], []
    for k in (1, -1):
        vs += [(*p, d + k * e) for p in o] + [(*p, d + k * h) for p in f] + [(*p, d + k * (h + up)) for p in g] + [(*mid, d + k * (h + up + 0.03))]
    m = len(vs) // 2
    for k in (0, m):
        for i in range(n):
            j = (i + 1) % n
            A, B = k + i, k + j
            rim = [mixc(c, ICE, 0.5 + deep) for c in bevel[i]]
            cut = (0.0, 0.3, 0.08, 0.4, 0.16, 0.04)[i]                                          # each facet of the crown takes the light another way
            quad, tri = [(A, B, n + B, n + A), (n + A, n + B, 2 * n + B, 2 * n + A)], (2 * n + A, 2 * n + B, k + 3 * n)
            for q in (*quad, tri):
                fs.append(q[::-1] if k else q)
            cs.append({A: rim[0], n + A: mixc(rim[0], WHITE, 0.12), B: rim[1], n + B: mixc(rim[1], WHITE, 0.12)})
            cs.append({n + A: tone(f[i], cut + 0.18), n + B: tone(f[j], cut + 0.18), 2 * n + A: mixc(tone(g[i], cut), WHITE, 0.12), 2 * n + B: mixc(tone(g[j], cut), WHITE, 0.12)})
            cs.append({2 * n + A: mixc(tone(g[i], 0.05), CORE, 0.4 * light), 2 * n + B: mixc(tone(g[j], 0.05), CORE, 0.4 * light), k + 3 * n: mixc(tone(mid), CORE, light)})
    for i in range(n):
        j = (i + 1) % n
        fs.append((j, i, m + i, m + j))
        cs.append(mixc(mixc(bevel[i][0], bevel[i][1], 0.5), ICE, 0.6))
    paint(W, seg, vs, fs, cs)
    w = 0.015 if small else 0.024
    a, b = grown([tuple(p) for p in f], w), grown([tuple(p) for p in f], -w)
    for k in (1, -1):
        lo, hi = d + k * (h - 0.05), d + k * (h + 0.02)
        ring = [(*p, z) for q, z in ((a, lo), (a, hi), (b, hi), (b, lo)) for p in q]
        W.put(seg, ring, [(n * s + i, n * s + (i + 1) % n, n * ((s + 1) % 4) + (i + 1) % n, n * ((s + 1) % 4) + i) for s in range(4) for i in range(n)], WHITE, cls=True)
    if not small:                                       # the core: a sliver of light through the stone, seen on both tables
        u = (p1 - p0).normalized()
        v, L = Vector((-u.y, u.x)), (p1 - p0).length
        W.plate(seg, [mid - u * 0.2 * L, mid + v * 0.085, mid + u * 0.17 * L, mid - v * 0.085], d - h - up - 0.045, d + h + up + 0.045, WHITE, 0, cls=True)
        for q, z, long_ in ((o[2], 0.05, 0.86), (o[4], -0.04, 0.7)):                            # at its inner end, out to either side
            side = (q - o[3].lerp(o[0], (q - o[3]).dot(o[0] - o[3]) / (o[0] - o[3]).length_squared)).normalized()
            root = q.lerp(o[3], 0.45) - side * 0.12
            bud(W, seg, (*root, d + z), (*(root + (side * 0.8 - u * 0.75).normalized() * long_), d + z), 0.16, deep)


def bud(W, seg, a, b, r, deep):
    """a small crystal from a to b, cooler at its foot"""
    a, b = v3(a), v3(b)
    W.gem(seg, a, b, r, lambda p: pair(mixc(ICE, mixc((212, 246, 255), ICE, deep), smooth(0.1, 0.9, (Vector(p) - a).length / (b - a).length)), 0.8, 0.12, (90, 160, 225)), 6, 0.12, 0.62, 0.9, ramp=True)


def silver(pts, d, faces, rim, flip=True):
    """a solid of the picture's silver facets, the same behind: pts = {name: (its place, its height over the middle)}; faces = [(names, colours)];
    rim = the names round its edge. Gives points, faces and colours"""
    ns = list(pts)
    vs = [(*P(p), d + h) for p, h in pts.values()] + [(*P(p), d - h) for p, h in pts.values()]
    m, fs, cs = len(ns), [], []
    for q, c in faces:
        i, c = [ns.index(x) for x in q.split()], [rgb(x) for x in c.split()]
        for k in (0, m):
            fs.append(tuple(k + x for x in (i if not k else i[::-1])))
            cs.append({k + x: y for x, y in zip(i, c)})
    r = [ns.index(x) for x in rim.split()]
    for i, j in zip(r, r[1:] + r[:1]):
        fs.append((j, i, m + i, m + j))
        cs.append(RIM)
    return vs, fs, cs


E, RIDGE = 0.1, (0.1, 0.5, 0.46, 0.42, 0.1)
BLADE = dict(A0=(A[0], E), A1=(A[1], E), A2=(A[2], E), B0=(B[0], 0.17), B1=(B[1], 0.27), B2=(B[2], 0.27), R0=(R[0], E), R1=(R[1], RIDGE[1]), R2=(R[2], RIDGE[2]), L1=(L[1], E), L2=(L[2], E))
FOREARM = dict(A2=(A[2], E), A3=(A[3], E), B2=(B[2], 0.27), B3=(B[3], 0.25), R2=(R[2], RIDGE[2]), R3=(R[3], RIDGE[3]), L2=(L[2], E), L3=(L[3], E))


def point_back(W, g, s, top, low):
    """the arm's lower point, still, on the back: the arm turns in it"""
    if not s:
        return
    S = PIVOT["LunarShards"]["Top"][0]
    y = lambda p, d: top.z + (P(p)[0] - S[0]) * 0.14 + d                                      # noqa: E731
    a, b, r, l = ((*P(q[3]), h) for q, h in ((A, E), (B, 0.25), (R, RIDGE[3]), (L, E)))
    a4, r4, l4 = ((*P(q[4]), h) for q, h in ((A, 0.06), (R, 0.12), (L, 0.06)))
    pts = [a, b, r, l, l4, r4, a4]
    at_ = [A[3], B[3], R[3], L[3], L[4], R[4], A[4]]
    vs = [(p[0], p[1], y(q, p[2])) for p, q in zip(pts, at_)] + [(p[0], p[1], -0.2) for p in pts]
    n = len(pts)
    fs = [(0, 1, 2, 5, 6), (2, 3, 4, 5), tuple(range(2 * n - 1, n - 1, -1))] + [(j, i, n + i, n + j) for i, j in zip(range(n), [*range(1, n), 0])]
    cs = [dict(zip((0, 1, 2, 5, 6), map(rgb, "8b98a6 99a7b4 a9b7c4 747f91 5f697c".split()))), dict(zip((2, 3, 4, 5), map(rgb, "636466 464749 56585a 656669".split())))]
    paint(W, g, vs, fs, cs + [RIM] * (n + 1))


@ww.tier("LunarShards", tint=(64, 84, 182), floats=True, extras=ww.mount(point_back, one=True), glow={(ly, "Outer"): EDGE for ly in ("Top", "Bottom")})
def lunar(W):
    S, J = PIVOT["LunarShards"][W.layer]
    if W.layer == "Bottom":
        lathe(W, "Inner", (*S, 0.2), [(0.1, -0.2), (0.2, -0.1), (0.2, 0.0), (0.1, 0.06)], (rgb("8390a0"), rgb("b2bcc8")), 8, sm=False, ramp=True)
        for name, d, h, e in (("4", 0.16, 0.24, 0.09), ("5", 0.18, 0.22, 0.09), ("c", 0.18, 0.13, 0.05)):
            own(W, name, lambda: shard(W, "Outer", name, d, h, e))
        return
    for name, d, h, e in (("1", -0.12, 0.32, 0.12), ("2", 0.12, 0.28, 0.1), ("3", 0.16, 0.25, 0.09), ("a", 0.1, 0.14, 0.05), ("b", 0.16, 0.12, 0.05)):
        own(W, name, lambda: shard(W, "Outer", name, d, h, e))
    for a, b, r in (((164.0, 180.0, 0.34), (134.0, 176.0, 0.88), 0.27), ((161.0, 171.0, 0.34), (148.0, 163.0, 0.62), 0.14), ((163.0, 188.0, 0.34), (148.5, 194.5, 0.7), 0.18)):    # crystals on the arm, over the ends of the shards
        bud(W, "Outer", (*P(a), a[2]), (*P(b), b[2]), r, 0.3)
    for a, b, r in (((170.0, 196.5, 0.36), (158.5, 200.0, 0.74), 0.18), ((183.0, 210.0, 0.34), (179.5, 220.5, 0.6), 0.13)):
        bud(W, "Inner", (*P(a), a[2]), (*P(b), b[2]), r, 0.3)
    paint(W, "Outer", *silver(BLADE, 0.2, [
        ("A0 A1 B1 B0", "dfe7ee f9fdff fdfdfd eef7fe"), ("A0 B0 R0", "a1a6a9 9fa4a9 91979c"), ("B0 B1 R1 R0", "999fa5 d8d8d9 bdc1c5 9b9fa5"), ("R0 R1 L1", "57585a 696b6d 55575a"),
        ("B1 A1 R1", "d6e0ea dae7f0 c4d0dc"), ("A1 A2 R1", "dae7f0 b2bcc8 c4d0dc"), ("A2 B2 R1", "969ca2 a5aab0 9fa6ac"), ("B2 R2 R1", "a5aab0 a2a8ad 9fa6ac"), ("L1 R1 R2 L2", "757779 6d6f70 7a7c7e 818385"),
        ], "A0 A1 A2 B2 R2 L2 L1 R0"))
    paint(W, "Inner", *silver(FOREARM, 0.2, [
        ("B2 A2 A3 B3", "e6f0f6 c4d2de 98a4b2 cedde4"), ("R2 B2 B3 R3", "949a9f c1c6ca b7c0c3 c2cace"), ("L2 R2 R3 L3", "515255 6f7173 6b6d6f 404244")], "A2 A3 B3 R3 L3 L2 R2 B2"))
    tone = (rgb("788895"), rgb("bac6d2"))
    lathe(W, "Inner", (*J, 0.2), [(0.16, -0.24), (0.46, -0.08), (0.46, 0.08), (0.16, 0.24)], tone, 12, sm=False, ramp=True)       # hidden in the wrist
    W.tube("Inner", [(*J, 0.2), (*P((170.5, 194.0)), 0.2)], 0.3, tone, 0.2, 4, sm=False, ramp=True)
    lathe(W, "Inner", (*S, 0.2), [(0.14, -0.2), (0.33, -0.07), (0.33, 0.07), (0.14, 0.14)], tone, 10, sm=False, ramp=True)


if __name__ == "__main__":
    ww.main()
