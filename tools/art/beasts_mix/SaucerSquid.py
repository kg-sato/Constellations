"""SaucerSquid in the MIX look: arms of cubes that get smaller towards the blade, a scale of armour on every third one, lamps inside; one great eye that looks, between two heavy lids;
a saucer in clean steps"""
import numpy as np

import _fine as X
import beast_facets as F

COUNT = 30
A = np.array
_refine = X.refine


def refine(skin, unit_=1.0, most=90):
    """only the large pieces get lit edges: the triangles go into the new gear"""
    was, X.LEAN[0] = X.LEAN[0], max(X.LEAN[0], 3)
    try:
        return _refine(skin, unit_, most)
    finally:
        X.LEAN[0] = was


X.refine = refine
LIGHT = (60, 255, 160)
HIDE, DEEP, NIGHT = (92, 68, 196), (52, 36, 124), (16, 12, 44)
WHITE, VIOLET = ((120, 122, 176), (222, 226, 248), (255, 255, 255)), ((48, 32, 120), (116, 86, 226), (184, 160, 255))
SHELL = (214, 220, 246)
EYE_AT, LOOK = A((0, -1.62, 5.52)), X.unit((0, -1.0, -.06))
LAMPS = ((62, 6.30, .15), (86, 5.86, .20), (108, 5.98, .16), (78, 5.24, .13))
ARMS = ((80, ((.80, 3.92, 0), (1.90, 2.90, .10), (3.15, 2.70, .20), (3.95, 3.70, .10), (3.90, 4.95, -.20)), .50),
        (-76, ((.80, 3.92, 0), (1.85, 2.70, -.10), (3.05, 2.05, -.25), (3.95, 2.60, -.15), (4.15, 3.75, .15)), .50),
        (48, ((.86, 3.90, 0), (2.05, 3.05, .15), (2.95, 1.70, .10), (3.55, .75, -.20), (4.35, .80, -.45)), .46),
        (-46, ((.86, 3.90, 0), (2.10, 3.20, -.15), (3.15, 2.10, -.10), (3.70, 1.05, .20), (4.45, .95, .45)), .46),
        (14, ((.66, 3.66, .10), (1.25, 2.60, .30), (1.60, 1.50, .38), (1.95, .72, .42), (2.60, .46, .56)), .38),
        (-14, ((.66, 3.66, -.10), (1.15, 2.50, -.25), (1.40, 1.35, -.34), (1.75, .56, -.38), (2.40, .36, -.60)), .38),
        (138, ((.86, 3.90, 0), (1.80, 2.80, .20), (2.50, 1.50, .30), (3.20, .75, .10), (3.95, 1.05, -.25)), .44),
        (-138, ((.86, 3.90, 0), (1.80, 2.95, -.20), (2.65, 1.85, -.30), (3.45, 1.25, -.10), (4.15, 1.65, .25)), .44))


def great_eye(b, *a):
    """stands in for the two eyes of other heads: one iris with a star, a slit and points of light. It slides to look like every eye"""
    o, n = EYE_AT + LOOK * .36, LOOK
    r = A((1.0, 0, 0))
    u = np.cross(n, r)
    u = u if u[2] > 0 else -u
    b.part("EyeL", "Body", "face", None, tuple(o))
    b.part("EyeLGlow", "EyeL", "glow", None, tuple(o), LIGHT)
    disc = lambda k, z, m=16, ky=None: X.ring_of(m, o + n * z, r, u, k, ky or k)                                  # noqa: E731
    b.put("EyeLGlow", X.rings([disc(.80, -.10), disc(.80, .06), disc(.72, .12)], [LIGHT]), studs=False)
    b.put("EyeL", X.rings([disc(.80, -.12), disc(.94, -.12), disc(.94, .04), disc(.86, .14), disc(.77, .13), disc(.77, .0)], [NIGHT, (30, 24, 76), (58, 46, 130), NIGHT, NIGHT, NIGHT], loop=True), studs=False)
    star = [[o + n * z + (r * np.cos(t) + u * np.sin(t)) * k for t, k in ((np.pi * i / 10, .62 if i % 2 else .40) for i in range(20))] for z in (.08, .165)]
    b.put("EyeL", X.rings(star, [F.mix(A(LIGHT, float), A(NIGHT, float), .45)]), studs=False)
    b.put("EyeL", X.rings([disc(.15, .10, 8, .60), disc(.15, .20, 8, .60), disc(.09, .24, 8, .48)], [NIGHT]), studs=False)
    for x, y, k in ((.30, .36, .15), (-.30, -.36, .07)):
        b.put("EyeL", X.rings([X.ring_of(6, o + r * x + u * y + n * z, r, u, k) for z in (.12, .27)], [X.WHITE]), studs=False)
    d, m, l = X.tones(VIOLET)
    top, low = [], []                                       # two heavy lids, the upper one hangs low in the middle like a frown
    for x in np.linspace(-1.0, 1.0, 7):
        e = np.sqrt(max(1.12 ** 2 - x * x, 0))
        p = EYE_AT + r * x
        top.append([p + u * a_ + n * z for a_, z in ((e, .10), (e + .04, .52), (e * .9, .66), (min(.34 + .34 * abs(x), e - .06), .64), (min(.32 + .34 * abs(x), e - .08), .30))])
        low.append([p - u * a_ + n * z for a_, z in ((e, .10), (e + .02, .46), (e * .92, .56), (min(.66 + .10 * abs(x), e - .05), .54), (min(.68 + .10 * abs(x), e - .03), .30))])
    for rows, cols in ((top, [d, m, l, d, d]), (low, [d, m, l, d, d])):
        s = X.rings(rows, [m])
        k = len(rows[0])
        s.c = [cols[i % k] for i in range(len(s.q) - 2)] + [m, m]
        b.put("Body", s, studs=False)
    ring = X.ring_of(14, EYE_AT + LOOK * .22, r, u, 1.06)
    return [("Body", ring, EYE_AT + LOOK * .22, LOOK)]


def before(b):
    X.eyes = great_eye
    parts = b.pet.parts
    near = lambda mid: np.linalg.norm(mid - EYE_AT - LOOK * .4) < .75                                             # noqa: E731
    X.drop(b, "BodyGlow", lambda mid, col: near(mid) or mid[2] > 5.0)                                             # the old eye, the old lamps
    X.drop(b, "BodyFace", lambda mid, col: near(mid))
    X.drop(b, "Body", lambda mid, col: max(col) < 125 and abs(mid[0]) > .9 and mid[2] > 4.9)
    p = parts["Body"]
    p.cols = [HIDE if u else c for c, u in zip(p.cols, p.uvs)]
    p = parts["Crown"]                                      # the top of the saucer comes back in steps
    on = [i for i, u in enumerate(p.uvs) if not u]
    for k in ("faces", "cols", "uvs"):
        setattr(p, k, [getattr(p, k)[i] for i in on])
    p.sign = [False] * len(on)
    c = A((0, .14, 0))
    disc = lambda z, r: X.ring_of(16, c + (0, 0, z), A((1.0, 0, 0)), A((0, 1.0, 0)), r)                           # noqa: E731
    s = A(SHELL, float)
    b.put("Crown", X.rings([disc(7.24, 3.20), disc(7.42, 3.12), disc(7.44, 2.76), disc(7.58, 2.72), disc(7.62, 2.64), disc(7.62, 2.18), disc(7.80, 2.14), disc(7.84, 2.06), disc(7.84, 1.66), disc(7.96, 1.62)],
                           [s, s, X.lighter(s, -.10), X.lighter(s, .6), s, X.lighter(s, -.10), X.lighter(s, .6), s, X.lighter(s, -.10)]), studs=False)
    for i, (angle, pts, r) in enumerate(ARMS):
        name = "Tentacle%d" % (i + 1)
        a = np.radians(angle)
        d, t = A((np.sin(a), -np.cos(a), 0)), A((np.cos(a), np.sin(a), 0))
        line = F.curve([d * o + t * q + (0, 0, z) for o, z, q in pts], 11)
        end = line[-1]
        way = X.unit(end - line[-2])
        keep = lambda mid, col: (mid - end) @ way > -.22    # only the blade and its socket stay                  # noqa: E731, B023
        X.drop(b, name, lambda mid, col: not keep(mid, col))
        X.drop(b, name + "Glow", lambda mid, col: not keep(mid, col))
        p = parts[name]
        on = [j for j, u in enumerate(p.uvs) if not u]
        for k in ("faces", "cols", "uvs"):
            setattr(p, k, [getattr(p, k)[j] for j in on])
        p.sign = [False] * len(on)
        rad = np.interp(np.linspace(0, 1, 12), [0, .12, .6, 1], [r * 1.02, r, r * .62, r * .36])
        for j in range(11):
            o, z = line[j], line[j + 1]
            w = X.unit(z - o)
            out = np.cross(w, t)
            out = out if out @ (A((0, 0, 1.0)) + d * .4) > 0 or j else -out
            if j:
                out = out if out @ was > 0 else -out
            was = out
            q = rad[j]
            col = F.mix(A(HIDE, float), A(DEEP, float), min(1, j / 9))
            col = X.lighter(col, .10 * (j % 2))
            sq = lambda e, k: [e + t * x * q * k + out * y * q * k for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]                  # noqa: E731, B023
            ln = z - o
            b.put(name, X.rings([sq(o - ln * .10, .84), sq(o + ln * .06, 1), sq(z - ln * .10, 1), sq(z + ln * .06, .84)], [X.lighter(col, .22), col, X.lighter(col, .10)]), studs=False)
            if j in (1, 4, 7) and not (j == 4 and abs(angle) > 90):
                b.put(name, X.scale(o - ln * .15 + out * (q + .03), out + w * -.10, w, q * 2.1 + .10, q * .92, WHITE if j != 4 else VIOLET, .08), studs=False)
            if j in (0, 2, 4, 6):
                m = (o + z) / 2 - out * q
                b.put(name + "Glow", X.rings([X.ring_of(6, m - out * e, t, w, q * k) for e, k in ((-.04, .50), (.05, .50), (.09, .34))], [LIGHT]), studs=False)


def dress(b, M):
    B = M["Body"]
    for s in (1, -1):
        for a, z, q in LAMPS:                               # lamps in a bow from the brow to the back
            a = np.radians(a)
            o = A((s, 0, 0)) if np.sin(a) > .75 else A((0, -np.cos(a), 0)) / abs(np.cos(a))
            p = B.face((np.sin(a) * 1.4 * s, -np.cos(a) * 1.4 + .05, z), o)
            x = np.cross(o, (0, 0, 1.0))
            b.put("Body", X.rings([X.ring_of(6, p + o * e, x, A((0, 0, 1.0)), (q + .11) * k) for e, k in ((-.06, 1), (.05, .86))], [NIGHT]), studs=False)
            b.put("BodyGlow", X.stud(p + o * .05, o, q, (LIGHT, LIGHT, LIGHT), 6, .5), studs=False)
