"""_bare_birds2: birds with a clean painted body, second group; feathers only on wings, tail and crest (see _bare.py)"""
import sys

import numpy as np

import _bare as B
import _birdkit as K
import _voxel as V
from _bare import A, mix, teeth, unit
from _voxel import turn

BARE, PAINT, HAIR, ALL = {}, {}, {}, {}
for _n in "BygoneDodo CoralFlamingo DawnFalcon SnowOwlKnight SeleneSwan HollyCardinal HalcyonKingfisher MillenniumCrane FruitbeakToucan RadarBat".split():
    BARE[_n] = {}
    HAIR[_n] = lambda done: dump(done) or {}
MAIN = sys.modules["__main__"]
PLUMED = ("AshVulture", "UmbraRaven", "ZeusEagle")            # these keep their plumage; only their legs are new
ME = next((a for a in sys.argv if a in (*BARE, *PLUMED)), None)
X_ = A(1, 0, 0)


def legs_grow():
    """the knob of a shank came out before the thigh, and the thigh ended thinner than the shank: here the thigh closes round it"""
    import _birds
    import _raptors
    was = _birds.shank

    def thigh(clay, L, s, hip, knee, size, coat, *a, **k):
        hip, knee, (d, w) = A(hip), A(knee), size
        e = knee - hip
        clay.tube(L, [hip - e * .34 + (-.12 * s, .10, 0), hip - e * .06, hip + e * .40, hip + e * .74, knee - e * .02, knee + e * .16], [(d * .62, w * .55), (d, w), (d, w * .98), (d * .78, w * .78), (d * .55, w * .57), (d * .40, w * .42)], (s, 0, 0), coat)

    def shank(clay, L, s, line, r, *a, **k):
        q, h, f = (A(p) for p in line)
        was(clay, L, s, (q + unit(h - q) * r * 1.1, h, f), r, *a, **k)

    def bird_leg(clay, tag, hip, knee, heel, foot_, cloth, skin, nails, s=1.0, long=1.02, w=.155, high=.32, count=7, spur=True, shank=.17, fall=.62, lift=0.0, bare=False):
        L, side = "Leg" + tag, 1 if tag[-1] == "L" else -1
        S = "Shin" + tag if clay.shins else L
        hip, knee, heel, at = (A(q) for q in (hip, knee, heel, (*foot_[:2], lift)))
        thigh(clay, L, side, hip + A(0, .04, .10) * s, knee, (.60 * s, .46 * s), cloth[0])
        bone(clay, S, side, (knee, heel, at + (0, .04, high * 1.2)), shank, skin[1])
        own = clay
        while hasattr(own, "clay"):
            own = own.clay
        if spur:
            d = A(0, 1, 0)
            B.put(own, S, B.claw([heel + d * shank * .8, heel + d * (shank + .16) + (0, 0, .02), heel + d * (shank + .30) + (0, 0, .14)], shank * .52, B.tone_of(nails), B.tone_of(skin[1])))
        B.put(own, S, B.bird_foot(at, np.eye(3), skin[1], nails, long, w, high))
    bone = shank
    _birds.thigh, _birds.shank, _raptors.bird_leg = thigh, shank, bird_leg


if ME:                                                      # only while one of these birds is built
    import _fix_birds as R
    if ME in BARE:
        R.LOOK[ME] = {**R.LOOK.get(ME, {}), "arm": False}   # no crumbs of feathers over the bones of the wing
    else:
        R.OWN[ME] = {**R.OWN.get(ME, {}), "smooth": "Leg|Shin"}                    # the steps tore holes into so thin a leg
    _listen = B.listen

    def listen():
        import _birds
        plumed = _birds.thigh
        _listen()
        legs_grow()
        if ME in PLUMED:
            _birds.thigh = plumed                           # with its rows of feathers
    B.listen = listen
    _finish = B.finish

    def finish(pid, parts, *a, **k):
        got = _finish(pid, parts, *a, **k)
        print("PARTS", {n: sum(len(f) - 2 for q in p for f in q["F"]) for n, p in sorted(got.items())}, flush=True)
        return got
    B.finish = finish


# ---- what they are made of

def pack(polys, skin=True):
    """[(corners, colours)] -> one piece"""
    n, F_ = 0, []
    for q, _ in polys:
        F_.append(tuple(range(n, n + len(q))))
        n += len(q)
    return dict(V=np.vstack([A(q) for q, _ in polys]), F=F_, C=np.clip(np.vstack([np.broadcast_to(A(c), (len(q), 3)) for q, c in polys]), 0, 255), U=np.zeros((n, 2)), smooth=False, skin=skin)


def quill(line, wide, up, bands, light=1.0, **k):
    """one feather: bands = [(how far along it ends, colour), ...]"""
    return pack(R.feather(A(line), wide, A(up), [(t, A(c)) for t, c in bands], light, **{**dict(notch=False), **k}))


def both(L, R_, got, more=()):
    """a part and its twin"""
    return {L: [*got, *more], R_: [B.flip(q) for q in (*got, *more)]}


def pipe(line, radii, tone=(255, 255, 255), m=7, n=8, flat=1.0, caps=(True, True), up=X_):
    """a neck, an arm: one closed form in few clean cuts"""
    p = V.curve(np.c_[A(line), np.interp(np.linspace(0, 1, len(line)), np.linspace(0, 1, len(radii)), radii)], m)
    d, a, s = V.frames(p[:, :3], up)
    g = 2 * np.pi * (np.arange(n) + .5) / n
    c = np.atleast_2d(A(tone))
    run = [A([np.interp(t, np.linspace(0, 1, len(c)), v) for v in c.T]) for t in np.linspace(0, 1, m)]
    return dict(B.loft([p[i, :3] + a[i] * (np.cos(g) * p[i, 3])[:, None] + s[i] * (np.sin(g) * p[i, 3] * flat)[:, None] for i in range(m)], run, caps), skin=True)


def hoop(at, way, r, high, tone, trim=None, n=8, up=X_, thick=.07):
    """a ring of metal round a pipe() with the same corners"""
    d = unit(A(way))
    a = unit(A(up) - d * (A(up) @ d))
    s, g, h = np.cross(d, a), 2 * np.pi * (np.arange(n) + .5) / n, high / 2
    ring = lambda q, e: A(at) + d * q + (a * np.cos(g)[:, None] + s * np.sin(g)[:, None]) * e                  # noqa: E731
    trim = A(tone) * 1.12 if trim is None else trim
    rows = ((-h, r - .04, trim * .8), (-h, r + thick, trim), (-h * .55, r + thick, trim), (-h * .55, r + thick * .62, tone), (h * .55, r + thick * .62, tone), (h * .55, r + thick, trim), (h, r + thick, trim), (h, r - .04, trim * .8))
    return dict(B.loft([ring(q, e) for q, e, _ in rows], [np.clip(c, 0, 255) for *_, c in rows], (False, False)), skin=False)


def worn(done, part):
    """what a part wears, without the animal"""
    return [q for q in done.get(part, []) if not q.get("skin")]


def bodies(pieces):
    """the loose bodies in a list of pieces: [(piece, its faces, lower corner, upper corner, mean colour)]"""
    import _fine as X
    out = []
    for k, q in enumerate(pieces):
        _, at = np.unique(q["V"].round(3), axis=0, return_inverse=True)
        for g in X.groups_of([[int(at.ravel()[i]) for i in f] for f in q["F"]]):
            i = [j for f in g for j in q["F"][f]]
            out.append((k, list(g), q["V"][i].min(0), q["V"][i].max(0), q["C"][i].mean(0)))
    return out


def without(pieces, test):
    """the pieces without the loose bodies that test(how many faces, lower corner, upper corner, mean colour) names; what is worn stays"""
    gone = {}
    for k, g, lo, hi, c in bodies(pieces):
        if pieces[k].get("skin") and test(len(g), lo, hi, c):
            gone.setdefault(k, set()).update(g)
    out = []
    for k, q in enumerate(pieces):
        keep = [f for j, f in enumerate(q["F"]) if j not in gone.get(k, ())]
        if keep:
            at = sorted({i for f in keep for i in f})
            new = dict(zip(at, range(len(at))))
            out.append({**q, "V": q["V"][at], "C": q["C"][at], "U": np.zeros((len(at), 2)), "F": [tuple(new[i] for i in f) for f in keep]})
            if "steps" in q:                                # what the painter knows of each face of its blocks
                on = np.array([j not in gone.get(k, ()) for j in range(len(q["F"]))])
                out[-1]["steps"] = {n: v[on] for n, v in q["steps"].items()}
    return out


def plate_(n, lo, hi, c):
    """the two slats of a brow, or the splinters of a nostril: where these were is kept in NOSE and cut anew by nose()"""
    if n <= 12 and c.max() < 95 and (hi - lo).max() < .6 and abs(lo[0] + hi[0]) > .1 and hi[1] < min(e["o"][1] for e in MAIN.eyes_of("Head")) - .15:
        NOSE.append(((lo + hi) / 2, (hi - lo) / 2))
        return True
    return n == 12 and .10 < hi[2] - lo[2] < .55 and hi[0] - lo[0] > .5 and abs(lo[0] + hi[0]) > .4


NOSE = []


def nose(s, tone, size=1.0):
    """the nostrils: a clean cut on each side of the beak"""
    for c, h in [max((q for q in NOSE if q[0][0] * s_ > 0), key=lambda q: q[1].prod(), default=None) for s_ in (1, -1)] if NOSE else ():
        a, b = max(h[1], .07) * 1.15 * size, max(h[2], .045) * size
        s.mark("Head", lambda q: np.where(np.sign(c[0]) * q[:, 0] > 0, b * (1 - np.hypot((q[:, 1] - c[1]) / a, (q[:, 2] - c[2]) / b)), -9), tone, near=.07)      # noqa: B023


def firm(pieces, test):
    """the loose bodies that test() names count as worn: the painter leaves them alone"""
    out, mine = [], {}
    for k, g, lo, hi, c in bodies(pieces):
        if pieces[k].get("skin") and test(len(g), lo, hi, c):
            mine.setdefault(k, set()).update(g)
    for k, q in enumerate(pieces):
        for skin in (True, False):
            keep = [f for j, f in enumerate(q["F"]) if (j in mine.get(k, ())) != skin]
            if keep:
                at = sorted({i for f in keep for i in f})
                new = dict(zip(at, range(len(at))))
                out.append({**q, "V": q["V"][at], "C": q["C"][at], "U": np.zeros((len(at), 2)), "F": [tuple(new[i] for i in f) for f in keep], "skin": q.get("skin") and skin})
                if "steps" in q:
                    on = np.array([(j in mine.get(k, ())) != skin for j in range(len(q["F"]))])
                    out[-1]["steps"] = {n: v[on] for n, v in q["steps"].items()}
    return out


def rewing(pieces, rows, small=(29, 54), order=2):
    """clean rows over the long feathers of a wing: the short ones, which cut through each other, go (small = how many faces these have); over every long one lies one of each row, on both
    sides, along the same line. rows = [(share of its length, how far it stands off, its width, bands), ...]"""
    long_, cut = [], {}
    for k, g, lo, hi, c in bodies(pieces):
        q = pieces[k]
        if not q.get("skin") or q["smooth"]:
            continue
        if len(g) in small:
            cut.setdefault(k, set()).update(g)
        elif len(g) in (49, 90, 102):
            P = q["V"][sorted({j for f in g for j in q["F"][f]})]
            m = P.mean(0)
            ax = np.linalg.svd(P - m, full_matrices=False)[2]
            x = (P - m) @ ax[0]
            ends = [len(np.unique(P[e].round(3), axis=0)) for e in (x < x.min() + .03 * np.ptp(x), x > x.max() - .03 * np.ptp(x))]
            d = ax[0] if ends[1] < ends[0] else -ax[0]
            x = (P - m) @ d
            long_.append([P[x < x.min() + .03 * np.ptp(x)].mean(0), P[x.argmax()], ax[2], np.ptp((P - m) @ ax[1]) / 2])
    out = []
    for k, q in enumerate(pieces):
        f_ = [f for j, f in enumerate(q["F"]) if j not in cut.get(k, ())]
        if f_:
            out.append({**q, "F": f_} if q["smooth"] else pack([(q["V"][list(f)], q["C"][list(f)]) for f in f_], q.get("skin")))
    long_.sort(key=lambda w: -w[0][order])
    n = long_[0][2]
    for i, w in enumerate(long_):
        n = w[2] = w[2] * (1 if w[2] @ n > 0 else -1)
    for i, (root, tip, n, wide, *_) in enumerate(long_):
        d = tip - root
        L = np.linalg.norm(d)
        d = d / L
        for share, lift, w, bands in rows:
            for s in (1, -1):
                o = n * s * (lift + .014 * (i % 2))
                out.append(quill([root - d * .16 + o * .55, root + d * L * share * .45 + o, root + d * L * share + o * .80], wide * w, n * s, bands, 1 + .025 * (-1) ** i, high=.13, small=True, full=.62))
    return out


def apart(a, names, by, mid=(0, 0)):
    """what hovers round its feet goes farther away from the middle"""
    for n in names:
        for ids, m, *_ in a.pieces(n) if n in a.parts else ():
            p, w = a.parts[n], A(m[0] - mid[0], m[1] - mid[1], 0)
            for i in {i for f in ids for i in p.faces[f]}:
                p.verts[i][:] = A(tuple(p.verts[i])) + unit(w) * by


def onto(a, part, lo, hi, out=(0, -1, 0), on=("Body",), gap=.03):
    """what is worn goes, with its lights, along `out` until it touches the skin"""
    import _fit
    from mathutils import Vector
    out = unit(A(out))
    ids = [(a.parts[n], sorted({i for j in a.pick(n, lo, hi) for i in a.parts[n].faces[j]})) for n in dict.fromkeys((part, part + "Glow")) if n in a.parts]
    assert any(i for _, i in ids), "nothing to lay on in " + part
    T, far = _fit.tree(a, list(on)), []
    for p, mine in ids:
        for i in mine:
            v = A(tuple(p.verts[i]))
            h = T.ray_cast(Vector(v + out * 2), Vector(-out), 4)[0]
            if h is not None:
                far.append((v - A(tuple(h))) @ out)
    by = -out * (min(far) - gap) if far else out * 0
    for p, mine in ids:
        for i in mine:
            p.verts[i] = Vector(A(tuple(p.verts[i])) + by)
    print("ONTO", part, by.round(3), flush=True)


def brow(tone, low=(.10, .20, .28), high=(.40, .50, .56), out=.10, back=.50, x=(-.50, 0, .52), light=1.0, rise=0.0):
    """one clean brow over each eye, from the root of the beak to the temple: it closes the slits that lay between the plates there. In the measures of the eye"""
    got, t = [], MAIN.flat(tone) if np.ndim(tone) > 1 else A(tone)
    for e in MAIN.eyes_of("Head"):
        rows = []
        for u, a, z, f in zip(x, low, high, (.80, 1.0, .75)):
            y = -.05 - out * f
            z = z + rise * (u - x[0]) / (x[-1] - x[0])
            rows.append(A([e["o"] + e["R"] @ A(q) * e["k"] for q in ((u, y + .03, a), (u, y, a + .05), (u, y + .05, z - .05), (u, y + .16, z), (u, back, z + .02), (u, back, a))]))
        got.append(dict(B.loft(rows, [t * light] * len(rows)), skin=True))
    return got


def around(line):
    """-> f(q): (how far along the line, in units; to its left; to its front) of places round a neck"""
    L = V.curve(A(line), 121)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]
    d = unit(np.gradient(L, axis=0))
    front = np.cross(d, X_)
    front = front * np.where(front[:, 1:2] < 0, 1, -1)

    def f(q):
        i = np.array([np.argmin(((L - p) ** 2).sum(1)) for p in q], int)
        w = q - L[i]
        return s[i] + (w * d[i]).sum(1), w[:, 0], (w * front[i]).sum(1)
    f.long = s[-1]
    return f


def backbone(line):
    """-> f(q): (how far along the line, to its left, towards the back) of places round a line that runs from the rump over the back up the neck"""
    L = V.curve(A(line), 161)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]
    d = unit(np.gradient(L, axis=0))
    back = np.cross(d, X_)

    def f(q):
        i = np.array([np.argmin(((L - p) ** 2).sum(1)) for p in q], int)
        w = q - L[i]
        return s[i] + (w * d[i]).sum(1), w[:, 0], (w * back[i]).sum(1)
    f.long = s[-1]
    return f


def lobes(y, step, high, phase=0.0):
    """a border in round scallops"""
    u = (y / step + phase) % 1
    return high * np.sqrt(np.clip(1 - (2 * u - 1) ** 2, 0, 1))


def holly(y, step, high, phase=0.0):
    """a border like the edge of a holly leaf: points with hollow curves between them"""
    u = (y / step + phase) % 1
    return high * (1 - np.sqrt(np.clip(1 - (2 * np.abs(u - .5)) ** 2, 0, 1)))


def plates(pieces, keep, flat=(0, 0, 1)):
    """the flat faces of a body -> [(middle, along its breadth, down it, half its breadth, half its height)] for those that keep(middle, way out) names"""
    out = []
    for q in pieces:
        if q.get("skin") and not q["smooth"]:
            for p, _ in B.facets(q):
                n = sum(np.cross(p[k] - p[0], p[k + 1] - p[0]) for k in range(1, len(p) - 1))
                m = p.mean(0)
                if np.linalg.norm(n) > .05 and len(p) == 4 and keep(m, unit(n)):
                    n = unit(n)
                    x = unit(np.cross(A(flat), n))
                    y = np.cross(n, x)
                    out.append((m, x, y, np.ptp((p - m) @ x) / 2, np.ptp((p - m) @ y) / 2))
    return out


def gems(places, wide=.62, high=.42, form=1.0):
    """one mark in the middle of each plate: a rhomb (form = 1) or, below 1, one with hollow sides"""
    M, X, Y, W, H = (A(v) for v in zip(*places))

    def f(q):
        d = q[:, None] - M[None]
        i = (d ** 2).sum(2).argmin(1)
        d = d[np.arange(len(q)), i]
        u, v = np.abs((d * X[i]).sum(1)) / (W[i] * wide), np.abs((d * Y[i]).sum(1)) / (H[i] * high)
        return (1 - (u ** form + v ** form)) * np.minimum(W[i] * wide, H[i] * high) * .7
    return f


def ramp(q, a, z):
    return np.clip((q - a) / (z - a), 0, 1)[:, None]


def side_angle(q, y0=0.0):
    return np.arctan2(q[:, 0], q[:, 1] - y0)


def dump(done):
    want = MAIN.HOW.get("dump")
    for k, g, lo, hi, c in sorted(bodies(done.get(want, [])), key=lambda r: -len(r[1])) if want else ():
        q = done[want][k]
        print("DUMP", len(g), "skin" if q.get("skin") else "gear", "round" if q["smooth"] else "flat", lo.round(2), hi.round(2), c.round(0), flush=True)


def RECIPE():
    """the recipe of the bird that is being built"""
    return next(m for m in (sys.modules["__main__"], *sys.modules.values()) if getattr(m, "PID", None) == ME)


# ------------------------------------------------------------------------------------------------ BygoneDodo
NAVY, BLUE, PALE, BONE = A(20, 34, 116), A(44, 104, 214), A(128, 182, 240), A(244, 236, 214)


def dodo_things(a):
    """the ring round its neck with the hourglass, the stone shells and the band on its leg are gone: the bones say it"""
    for n in ("Body", "BodyGlow", "Head", "ShinL"):
        a.drop(n)


def dodo_parts(done):
    dump(done)
    got = K.bald(done, "WingL WingR Tail Jaw HeadGlow BodyGlow", (0, .2, 4.2), dict(Head=lambda skin, n, lo, hi, c: n in (107, 90) or n == 66 and hi[2] > 6.5 or n == 10 and lo[1] < -3.3 and hi[2] < 6.2, Body=lambda skin, n, lo, hi, c: n in (268, 54)))
    # no feathers behind the jaw and no cheek that sticks out there, no slats over the eye, no splinters of a nostril
    head = without(got["Head"], lambda n, lo, hi, c: n == 66 and hi[2] < 6.1 or plate_(n, lo, hi, c))
    for q in head:
        if q.get("skin"):                                   # the cheek ends with the mask
            m = (q["V"][:, 1] > -2.45) & (np.abs(q["V"][:, 0]) > .55) & (q["V"][:, 2] < 6.35) & (q["V"][:, 2] > 5.3) & (q["C"][:, 0] > q["C"][:, 2])
            q["V"][m] = q["V"][m] * (1, 0, 1) + (0, -2.45, 0)
    got["Head"] = head + brow(BONE)
    return got


def dodo_plumes(s):
    """a fossil that walks: a beak like an axe, five blades of bone with amber in them for a crest, plates of bone in a seam of amber down its back, three ribs round each flank"""
    o = s.o
    b = K.Bird(s, "WingL WingR Tail Jaw HeadGlow BodyGlow Glass GlassGlow Crown CrownGlow", bone=(240, 206, 150), pale=(255, 240, 206), old=(164, 116, 72), horn=(236, 196, 138), worn=(176, 120, 78), hook=(84, 52, 52), rim=(112, 180, 255), white=(255, 252, 240), blue=(44, 104, 226), navy=(16, 38, 140), armour=(20, 34, 104),
               dark=(48, 32, 40), mouth=(130, 30, 56), tongue=(240, 90, 116))
    f, j = K.heads(o, (0, -.30, -.22), 24)
    b.beak("Head", f, [(-.34, .13, .32, .36), (-.76, .22, .355, .32), (-1.12, .22, .35, .275), (-1.42, .09, .295, .225), (-1.68, -.17, .22, .165), (-1.83, -.47, .14, .11), (-1.83, -.80, .045, .045)], ((.50, "horn"), (.72, "worn"), (1.1, "hook")), h=b.h * 1.0, hole=(-.94, .34))
    b.mouth(j, [(-.12, -.40, .17, .35), (-.62, -.38, .165, .29), (-1.00, -.33, .13, .21), (-1.34, -.27, .06, .09)], "horn", (-.28, -1.04, .19, -.22))
    for m in (1, -1):                                       # a saw of four teeth on each side
        for y, x in ((-.56, .275), (-.76, .25), (-.96, .225), (-1.16, .19)):
            b.cuboid("Head", f.o, f.R, A(x * m - .035, y - .045, -.215) * f.k, A(x * m + .035, y + .045, -.06) * f.k, "pale")
    b.tuft("Head", f, [((x, y, .40 - abs(x) * .25), (x * 1.5, .62, up), long) for x, y, long, up in ((0, -.02, .86, 1.0), (.24, .08, .78, .62), (-.24, .08, .78, .62), (.42, .18, .62, .24), (-.42, .18, .62, .24))], (.86, .80, .80, .68, .68), ("bone", "old", "old"), (0, 1, -.4), 0, glow="HeadGlow", ridge=.78)
    # its back: plates of bone that stand in a seam of amber
    ys = (-1.20, -.55, .15, .85, 1.55)
    b.seam("Body", "BodyGlow", [b.top(0, y) for y in (-1.45, -.70, .05, .80, 1.45, 2.05)], .40, high=1.4)
    b.horns("Body", [(0, y) for y in ys], (.95, 1.25, 1.35, 1.15, .85), .66, 40, tones=("old", "old*1.2", "bone", "bone*1.05", "pale"), collar=None, lean=12)
    for m in (1, -1):
        for i, y in enumerate((-.62, .12, .86)):
            q = []
            for a in (16, 44, 74, 102, 126 - 6 * i):
                g = np.radians(a)
                d = A(np.sin(g) * m, 0, np.cos(g))
                p = b.hit((0, y - (a / 150) ** 2 * .34, 4.25), d)
                q.append((p + d * .06, d))
            for k, ((a, da), (z, dz)) in enumerate(zip(q, q[1:])):
                b.bars("Body", [a, z], .22 - .03 * k, ("bone", "bone*1.03", "bone*1.06", "pale")[k], .10, da + dz, .10)
    # small wings, a hand of bone on each
    arm = [A(1.15, -.85, 5.00), A(1.75, -.45, 5.05), A(2.30, -.80, 5.45)]
    out = unit(A(.55, -.75, .35))
    row = []
    for i, (x, y, z, long) in enumerate(((.42, .30, 1.0, 1.35), (.66, .62, .52, 1.80), (.62, .92, .04, 1.95), (.42, 1.0, -.40, 1.75))):
        p, d = V.curve(arm, 21)[20 - 5 * i], unit(A(x, y, z))
        row.append((p, p + d * long, out))
    b.blades("WingL", row, .92, ("rim", "navy"), bands=((.80, 1.1, "white"),))
    b.arm("WingL", [arm[0] - (.2, 0, 0), arm[1], arm[2]], (.42, .38, .30), ("blue", "bone"), out)
    for x, y, z in ((.16, -.62, .34), (.46, -.46, .06), (.0, -.62, -.10)):
        d = unit(A(x, y, z))
        u = unit(A(0, 0, 1) - d * d[2])
        b.spike("WingL", arm[-1] + d * .05, np.stack([np.cross(u, d), u, d], 1), .92, .24, 26, ("bone", "bone", "pale"), None, .9)
    # the tail: five plumes that curl over at their ends
    for i, (x, y, z, long) in enumerate(((.62, .92, .32, 1.7), (-.62, .92, .32, 1.7), (.40, .74, .78, 2.0), (-.40, .74, .78, 2.0), (0, .62, 1.0, 2.2))):
        p, d = A(x * .55, 2.05 + .03 * i, 4.85 - abs(x) * .30), unit(A(x, y, z))
        b.plume("wing", "Tail", [p - d * .3, p + d * long * .45 + (0, -.10, .06), p + d * long * .86 + (0, .02, .12), p + d * long + (0, .42, -.02)], (x * .6, -1, .55), 1.04, ("rim", "navy"), bands=((.78, 1.1, "white"),))
    for i, x in enumerate((-.62, .62, 0)):
        p, d = A(x * .5, 2.1, 4.38 + .05 * (i == 2)), unit(A(x * .75, 1, -.14))
        b.plume("wing", "Tail", [p - d * .3, p + d * .8, p + d * 1.55], (0, .1, 1), .86, ("blue", "navy"))
    b.lay("WingL WingR")


HAIR["BygoneDodo"], ALL["BygoneDodo"] = dodo_parts, dodo_things


def dodo(s):
    """it lies in the layers of the earth, one over the other as in a cliff, with a seam of amber between them"""
    blue = lambda c: c[:, 2] > c[:, 0] + 25                                                                     # noqa: E731
    ivory, sand = A(250, 244, 226), A(200, 210, 232)
    s.ground("Body", lambda q, d: mix(sand, ivory, ramp(q[:, 2], 2.7, 4.2)))
    rise = lambda q: 1.55 * np.clip((-q[:, 1] - .55) / 1.5, 0, 1) ** 1.4 - .10 * q[:, 1]                              # noqa: E731
    wave = lambda y, k: teeth(y + k, .92, .24, .62) + teeth(y + k * 1.7, .57, .10, .3)                            # noqa: E731
    layer = lambda z, k: lambda q: q[:, 2] - z - rise(q) + wave(q[:, 1], k)                                     # noqa: E731
    s.mark("Body", layer(3.62, 0), PALE)
    s.mark("Body", layer(4.02, .4), BLUE)
    s.mark("Body", layer(4.66, .9), lambda q: mix(A(255, 196, 70), A(255, 226, 130), ramp(q[:, 1], -1, 2)))
    s.mark("Body", layer(4.86, .9), lambda q: mix(BLUE * .62, NAVY, ramp(q[:, 2], 4.7, 5.4)))
    for n in ("LegL", "LegR"):
        lo, hi = s.box(n)
        s.ground(n, lambda q, d: mix(BLUE, NAVY, ramp(q[:, 2], lo[2] + .8, hi[2] - .3)))                          # noqa: B023
        s.mark(n, lambda q: lo[2] + .62 + teeth(side_angle(q, (lo[1] + hi[1]) / 2 - .3), .78, .34) - q[:, 2], PALE)               # noqa: B023
        s.mark(n, lambda q: lo[2] + .34 + teeth(side_angle(q, (lo[1] + hi[1]) / 2 - .3), .78, .34) - q[:, 2], ivory)              # noqa: B023
    s.ground("Head", lambda q, d: mix(BLUE, NAVY, ramp(q[:, 2], 5.6, 7.0)), only=blue)
    nose(s, A(60, 40, 44))


PAINT["BygoneDodo"] = lambda s: (dodo(s), dodo_plumes(s))


# ------------------------------------------------------------------------------------------------ CoralFlamingo
def flamingo_parts(done):
    dump(done)
    o = RECIPE()
    line, thick = o.NECK, o.THICK
    ink = [255, 255, 255]
    got = K.bald(done, "WingL WingR WingLGlow WingRGlow Tail Jaw NeckGlow HeadGlow Pearls HeadFace", (0, .2, 5.3), dict(Head=lambda skin, n, lo, hi, c: n in (84, 24, 90, 66)))
    got["Neck"] = [pipe([(0, -.72, 5.45), (0, -1.02, 5.72), *line[:7]], [.62, .60, *thick[:7]], ink, 7)]
    got["Neck2"] = [pipe([line[5] * .5 + line[6] * .5, *line[6:], line[12] + (0, -.10, .12)], [thick[6] * .96, *thick[6:], .40], ink, 6), *worn(done, "Neck2")]
    got["Head"] = without(got["Head"], plate_) + brow((255, 136, 172), high=(.34, .42, .46))
    return got


HAIR["CoralFlamingo"] = flamingo_parts


def flamingo_things(a):
    """bands, medal, pearls and the rings on its stilts are gone"""
    for n in ("Neck", "NeckGlow", "ShinL", "ShinR"):
        a.drop(n)


def flamingo_plumes(s):
    """two shells for wings, seven broad ribs each with a bright edge, a second round of rose before them, a pearl where they open; antlers of living coral with light at their ends"""
    o = s.o
    b = K.Bird(s, "WingL WingR WingLGlow WingRGlow Tail Jaw NeckGlow HeadGlow Pearls HeadFace Crown CrownGlow", rim=(255, 188, 60), wine=(150, 12, 84), deep=(206, 24, 104), rose=(255, 96, 150), blush=(255, 176, 200), pearl=(255, 244, 236), ink=(64, 18, 66), ivory=(255, 236, 214), coral=(244, 78, 74), bright=(255, 150, 120),
               mouth=(140, 20, 74), tongue=(255, 110, 150), bone=(255, 252, 244))
    f, j = K.heads(o, (0, -.26, -.10), 20)
    h = b.h * 1.2
    for r, (angles, long, wide, off, tones, bands) in enumerate((((-22, 0, 22, 44, 66, 88, 110), 4.15, 1.66, 0, ("rim", "wine"), ((.60, .73, "rose"),)), ((-10, 14, 38, 62, 86, 104), 2.35, 1.30, .20, ("blush", "deep"), ()))):
        for i, g in enumerate(np.radians(angles)):
            d = unit(o.RIGHT * np.cos(g) + o.UP * np.sin(g) - o.OUT * .12)
            p = o.HAND + o.OUT * (off - .05 - .03 * i + .05 * (i % 2))
            tones = ("rim", ("wine", "deep")[i % 2]) if r == 0 else ("blush", ("deep", "rose")[i % 2])
            b.plume("card", "WingL", [p + d * .1, p + d * long * .55 + o.OUT * .05, p + d * long * (1 - .05 * abs(i - 3) * (r == 0))], o.OUT, wide, tones, inner=bands, h=h)
    R = np.stack([o.OUT, np.cross(o.UP, o.OUT), o.UP], 1)
    b.sheet("WingL", o.HAND + o.OUT * .34, R, [((-3, 1), K.circle(.62), "rose"), ((-3, 2), K.circle(.48), "pearl")], h)
    b.sheet("WingLGlow", o.HAND + o.OUT * .34, R, [((-3, 3), K.circle(.27, 14), "light")], h, "WingLGlow")
    b.arm("WingL", [o.ROOT - (.42, 0, .16), o.ROOT * .5 + o.HAND * .5 + (0, 0, .06), o.HAND + o.OUT * .1], (.40, .36, .30), ("rose", "blush"), (0, -1, .2))
    b.blades("Tail", K.spray((0, 1.70, 5.42), (0, 1, -.12), (1, 0, 0), (-44, -22, 0, 22, 44), (2.0, 2.6, 3.3, 2.6, 2.0)), .86, ("rim", "deep"), inner=((.56, .72, "blush"),), h=h)
    # the beak: a scimitar, its bent half black
    b.beak("Head", f, [(-.34, .06, .24, .29), (-.80, .12, .235, .26), (-1.20, .07, .21, .225), (-1.52, -.13, .175, .185), (-1.75, -.46, .13, .135), (-1.80, -.86, .045, .045)], ((.46, "ivory"), (.56, "blush"), (1.1, "ink")), h=b.h * .9)
    b.beak("Jaw", j, [(-.16, -.21, .11, .26), (-.72, -.18, .105, .215), (-1.10, -.22, .09, .17), (-1.38, -.38, .07, .11), (-1.52, -.62, .035, .045)], ((.52, "ivory"), (1.1, "ink")), h=b.h * .9)
    b.cuboid("Jaw", j.o, j.R, A(-.13, -.95, -.11) * j.k, A(.13, -.30, -.05) * j.k, "tongue")
    for m in (1, -1):
        for y in (-.62, -.90):
            b.cuboid("HeadFace", f.o, f.R, A(.205 * m - .035, y - .05, -.20) * f.k, A(.205 * m + .035, y + .05, -.04) * f.k, "bone")
    # the antlers: branches of coral, each a row of blocks that get thinner
    for m in (1, -1):
        at = lambda x, *q: A((x + .22 * max(0, x - .4)) * m, *q)                                                                          # noqa: E731, B023
        for line, wide, end in (([at(.26, -1.62, 9.92), at(.52, -1.50, 10.62), at(1.06, -1.52, 11.22), at(1.16, -1.62, 11.90), at(1.52, -1.86, 12.62)], (.20, .12), 1), ([at(.50, -1.50, 10.58), at(.36, -1.42, 11.24), at(.62, -1.50, 11.92)], (.15, .11), 1),
                                ([at(1.02, -1.50, 11.18), at(1.72, -1.40, 11.44), at(2.22, -1.62, 12.02)], (.15, .11), 1), ([at(1.20, -1.62, 11.95), at(.86, -1.74, 12.48)], .11, 1)):
            b.bars("Crown", line, wide, ("coral", "coral*1.08", "bright"), None, (0, 1, 0))
            d, w = unit(line[-1] - line[-2]), np.atleast_1d(wide)[-1]
            b.cuboid("CrownGlow", line[-1], np.stack([np.cross((0, 1.0, 0), d) / np.linalg.norm(np.cross((0, 1.0, 0), d)), unit(np.cross(d, np.cross((0, 1.0, 0), d))), d], 1), (-w * 1.12, -w * 1.12, -.02), (w * 1.12, w * 1.12, .24), "rim", b.lit("CrownGlow")[1])
    b.lay("WingL WingR")


ALL["CoralFlamingo"] = flamingo_things


def flamingo(s):
    """a mantle of coral red that hangs down in scallops like the edge of a shell, in three layers; a throat of pearl"""
    pearl, blush, rose, deep, wine = A(255, 240, 234), A(255, 168, 190), A(255, 106, 152), A(222, 34, 104), A(140, 14, 76)
    s.ground("Body", lambda q, d: mix(pearl, blush, ramp(q[:, 2], 4.45, 5.05)))
    top = lambda q: .62 * np.clip((-q[:, 1] - .7) / .9, 0, 1) ** 1.3 + .10 * q[:, 1]                                 # noqa: E731
    row = lambda z, k, w=.62, h=.26: lambda q: q[:, 2] - z - top(q) + lobes(q[:, 1], w, h, k)                      # noqa: E731
    s.mark("Body", row(5.02, 0), rose)
    s.mark("Body", row(5.36, .5), deep)
    s.mark("Body", row(5.72, 0), wine)
    f = around(s.o.NECK)
    s.ground("Neck2?", lambda q, d: mix(rose, rose * .4 + blush * .6, ramp(f(q)[0], 0, f.long)))

    def band(at, k, w=.50, h=.17):
        def g(q):
            u, x, y = f(q)
            return y - at + lobes(u, w, h, k)
        return g
    s.mark("Neck2?", band(.34, 0), pearl)

    def back(at, k):
        def g(q):
            u, x, y = f(q)
            return -y - at + lobes(u, .50, .15, k)
        return g
    s.mark("Neck2?", back(.14, .5), deep)
    s.mark("Neck2?", back(.36, 0), wine)
    s.ground("Head", lambda q, d: mix(rose, deep, ramp(q[:, 2], 9.1, 10.1)), only=lambda c: (c[:, 0] > 150) & (c[:, 2] > c[:, 1] + 18) & (c[:, 1] < 170))
    for n in ("LegL", "LegR"):
        lo, hi = s.box(n)
        g = lambda q: side_angle(q, (lo[1] + hi[1]) / 2)                                                           # noqa: E731, B023
        s.ground(n, lambda q, d: mix(rose, deep, ramp(q[:, 2], lo[2] + .6, hi[2] - .1)))                          # noqa: B023
        s.mark(n, lambda q: lo[2] + .78 + lobes(g(q), .785, .20) - q[:, 2], blush)                                # noqa: B023
        s.mark(n, lambda q: lo[2] + .50 + lobes(g(q), .785, .20, .5) - q[:, 2], pearl)                            # noqa: B023
    nose(s, A(66, 26, 62))


PAINT["CoralFlamingo"] = lambda s: (flamingo(s), flamingo_plumes(s))


# ------------------------------------------------------------------------------------------------ DawnFalcon
def falcon_things(a):
    """shoulder plates, greaves, the band and the star on its hood and the small sun on its breast were thin smooth things: what is left of them is built of blocks"""
    R.DawnFalcon(a)
    for n in ("Body", "BodyGlow", "Head", "HeadGlow", "LegL", "LegR", "LegLGlow", "LegRGlow"):
        if a.pieces(n):
            a.drop(n)


ALL["DawnFalcon"] = falcon_things


def falcon_parts(done):
    dump(done)
    got = K.bald(done, "WingL WingR WingLGlow WingRGlow Tail Jaw HeadGlow BodyGlow LegLGlow LegRGlow", (0, 0, 4.6), dict(Head=lambda skin, n, lo, hi, c: n == 84, Body=lambda skin, n, lo, hi, c: skin and hi[2] < 3.95 and n < 60))
    head = without(got["Head"], plate_)
    for q in head:                                          # the cheek lies in the shade of the hood
        if q.get("skin"):
            m = (q["C"].min(1) > 120) & (np.ptp(q["C"], 1) < 40)
            q["C"][m] = q["C"][m] * (.40, .27, .88)
    look = -next(e["R"][:, 1] for e in MAIN.eyes_of("Head") if e["o"][0] > 0)
    for q in done["HeadFace"]:                              # the dark of the eye lay in one plane with its frame
        q["V"] = q["V"] + look * .014 * np.stack([np.sign(q["V"][:, 0]), np.ones(len(q["V"])), np.ones(len(q["V"]))], 1)
    got["Head"] = head + brow((250, 186, 56), low=(.10, .20, .26), high=(.50, .56, .58), back=1.0)
    return got


def falcon_plumes(s):
    """the leaves of a gate: six stiff boards of enamel in frames of gold hang from a beam of gold, over them a row of short ones; the sun over its head is a disc of steps with twelve rays"""
    o = s.o
    b = K.Bird(s, "WingL WingR WingLGlow WingRGlow Tail Jaw HeadGlow BodyGlow LegLGlow LegRGlow Sun SunGlow", gold=(255, 176, 34), rim=(255, 176, 34), brass=(204, 118, 22), night=(46, 26, 140), violet=(104, 64, 226), coral=(255, 104, 62), pale=(255, 242, 216), horn=(82, 44, 132), dark=(40, 22, 70), mouth=(60, 24, 90), tongue=(246, 104, 120), armour=(204, 118, 22))
    f, j = K.heads(o)
    face = np.array([(0, 1, 0), (-1, 0, 0), (0, 0, 1)], float)
    h = b.h * 1.2
    fore = unit(A(.05, -1.0, 0))
    for i in range(6):
        t = (i + .5) / 6
        d, long = o.feather(t)
        p = o.at(t) + (0, .05 * (i % 2), -.05)
        b.plume("board", "WingL", [p, p + d * long * .5, p + d * long], fore, 1.18, ("rim", "night"), inner=((.56, .76, "coral"), (.88, 1.1, "pale")), h=h, thick=(1.6, 2.6, 3))
        for m in (1, -1):
            q = o.at(t) + fore * m * (.27 + .03 * (i % 2))
            b.plume("board", "WingL", [q, q + d * .9, q + d * 1.85], fore * m, 1.08, ("rim", "violet"), h=h)
    beam = [o.at(0) - (.2, 0, .02), o.at(.3), o.at(.62), o.at(1)]
    b.arm("WingL", beam, (.48, .46, .42, .34), ("gold", "brass"), (0, 0, 1), 1.0, .06)
    e = unit(A(1, .02, .74))
    b.spike("WingL", o.at(1) - e * .1, np.stack([np.cross((0, 1.0, 0), e), (0, 1.0, 0), e], 1) if np.linalg.det(np.stack([np.cross((0, 1.0, 0), e), (0, 1.0, 0), e], 1)) > 0 else np.stack([np.cross(e, (0, 1.0, 0)), (0, 1.0, 0), e], 1), 1.45, .62, 0, ("gold", "gold", "gold*1.1"), "brass")
    m_ = o.at(.46)
    b.hoop("WingL", m_, face, .60, .34, 7, "gold", h)
    b.sheet("WingLGlow", m_, face, [((-6, 6), K.circle(.38, 16), "light")], h, "WingLGlow")
    for i in (2, -2, 1, -1, 0):                             # the tail: five boards to the ground
        p = A(.32 * i, 1.32 - .05 * abs(i), 3.20 - .05 * abs(i))
        q = p + A(.30 * i, 1.30 - .12 * abs(i), -2.60 + .22 * abs(i))
        b.plume("board", "Tail", [p, (p + q) / 2, q], (0, .9, .45), .84, ("rim", "night"), inner=((.52, .74, "coral"), (.88, 1.1, "pale")), h=h)
    # the cloth before its legs, one board in the middle and one on each side
    y = b.hit((0, -.4, 3.95), (0, -1, 0))[1]
    b.plume("board", "Body", [(0, y - .06, 4.02), (0, y - .06, 2.9), (0, y + .02, 1.72)], (0, -1, .05), 1.06, ("rim", "night"), inner=((.50, .74, "coral"),), h=h)
    for m in (1, -1):
        b.plume("board", "Body", [(.92 * m, -.62, 3.92), (1.02 * m, -.76, 3.1), (1.12 * m, -.86, 2.36)], (.3 * m, -1, .1), .74, ("rim", "coral"), h=h)
    # the head: a chisel of a beak, a plate of gold with a streak of light on the brow
    b.beak("Head", f, [(-.40, .13, .33, .32), (-.78, .13, .315, .285), (-1.06, .06, .26, .22), (-1.28, -.08, .19, .165), (-1.40, -.29, .125, .115), (-1.35, -.58, .045, .045)], ((.50, "gold"), (1.1, "horn")), h=b.h * .9, hole=(-.80, .24))
    b.beak("Jaw", j, [(-.12, -.30, .13, .30), (-.56, -.29, .11, .245), (-.90, -.25, .09, .155), (-1.12, -.23, .05, .07)], ((1.1, "gold"),))
    b.cuboid("Jaw", j.o, j.R, A(-.16, -.90, -.21) * j.k, A(.16, -.28, -.13) * j.k, "mouth")
    b.cuboid("Jaw", j.o, j.R, A(-.10, -.84, -.16) * j.k, A(.10, -.32, -.09) * j.k, "tongue")
    b.cuboid("Head", f.o, f.R, A(-.20, -.76, .40) * f.k, A(.20, -.40, .78) * f.k, "gold*1.05")
    b.cuboid("Head", f.o, f.R, A(-.11, -.70, .70) * f.k, A(.11, -.44, .96) * f.k, "gold*1.1")
    b.cuboid("HeadGlow", f.o, f.R, A(-.075, -.80, .47) * f.k, A(.075, -.60, .73) * f.k, "gold", b.lit("HeadGlow")[1])
    # a sun of steps on its breast, the large one over its head
    c = A(0, min(b.hit((x, -.4, z), (0, -1, 0))[1] for x in (-.3, .3) for z in (4.8, 5.4)), 5.10)
    b.hoop("Body", c - (0, .02, 0), face, .74, .44, 2, "gold", b.h)
    b.sheet("BodyGlow", c - (0, .02, 0), face, [((-1, 1.6), K.circle(.50, 18), "light")], b.h, "BodyGlow")
    c, r = b.middle("SunGlow"), (b.was["SunGlow"][1] - b.was["SunGlow"][0])[0] / 2
    p = b.hoop("Sun", c, face, r * 1.24, r * .80, 1, "gold", b.h * 1.3)
    b.hoop("Sun", c, face, r * 1.06, r * .88, 2, "brass", b.h * 1.3)
    for i, g in enumerate(np.arange(12) * np.pi / 6):
        d, e = A(np.sin(g), np.cos(g)), A(np.cos(g), -np.sin(g))
        k = r * (1.42 if 5 <= i <= 7 else 2.05 if i % 3 == 0 else 1.74)                              # short ones below: it hovers over the hood
        p.ops.insert(0, ("outline", ((-p.h, p.h), A([d * r * 1.05 - e * r * .33, d * k - e * r * .02, d * k + e * r * .02, d * r * 1.05 + e * r * .33])), 0, 2.0, "gold*1.08", False))
    b.sheet("SunGlow", c, face, [((-1, 1), K.circle(r * .92), "light")], b.h * 1.3, "SunGlow")
    b.sheet("Sun", c, face, [((-2, 2), K.circle(r * .42, 16), "coral")], b.h * 1.3)
    b.lay("WingL WingR")


HAIR["DawnFalcon"] = falcon_parts


def falcon(s):
    """the sun goes up on its breast: rays from the golden disc to the flanks; a broad collar in rounds of enamel, a belt with a hem of points"""
    ivory, sand, coral, dusk = A(255, 246, 228), A(255, 214, 150), A(255, 116, 72), A(176, 40, 70)
    gold, blue, violet = A(255, 190, 44), A(58, 34, 150), A(108, 72, 220)
    mid = lambda q: np.interp(q[:, 2], (3.28, 4.48, 5.16, 5.84, 7.04), (1.04, .14, -.26, -.52, -.44))            # noqa: E731
    way = lambda q: np.arctan2(np.abs(q[:, 0]), -(q[:, 1] - mid(q)))                                          # noqa: E731   0 = the breast
    s.ground("Body", lambda q, d: mix(coral, dusk, ramp(q[:, 1] - mid(q) * .6 - .15 * (q[:, 2] - 5), -.2, 1.6)), size=.9, only=lambda c: (c[:, 2] > 60) & (c.min(1) > 40) & (c[:, 0] > c[:, 2] * .98))
    skin = lambda c: ~((c[:, 0] > c[:, 2] * 2.2) & (c[:, 1] > 90)) & (c[:, 0] > c[:, 2])                         # noqa: E731
    shield = lambda k: lambda q: 1.18 + k - way(q)                                                             # noqa: E731
    s.mark("Body", shield(.10), gold, near=.5, only=skin)
    s.mark("Body", shield(0), lambda q: mix(sand, ivory, ramp(q[:, 2], 3.0, 5.2)), near=.5, only=lambda c: (c[:, 0] > 90))

    def rays(q):
        x, z = q[:, 0], q[:, 2] - 5.10
        r, g = np.hypot(x, z), np.arctan2(x, z)
        u = (g / (2 * np.pi) * 12) % 1
        return np.minimum((.25 - np.abs(u - .5)) * r * .5236, np.minimum(1.10 - way(q), r - .3))
    s.mark("Body", rays, lambda q: mix(gold, coral, ramp(np.hypot(q[:, 0], q[:, 2] - 5.1), .5, 2.0)), near=.3, only=lambda c: (c[:, 0] > 150) & (c[:, 1] > 120))
    turn = lambda q: np.arctan2(q[:, 0], -(q[:, 1] - mid(q)))                                                 # noqa: E731
    collar = lambda z, k=0: lambda q: q[:, 2] - z + (teeth(turn(q) + np.pi, np.pi / 10, .34, .5) if k else 0)     # noqa: E731
    for z, k, c in ((6.42, 1, gold), (6.50, 1, blue), (6.62, 0, gold), (6.72, 0, coral), (6.94, 0, gold), (7.04, 0, violet)):
        s.mark("Body", collar(z, k), c, near=.17 if k else .9)
    n = A(0, np.sin(np.radians(22)), np.cos(np.radians(22)))
    level = lambda q: (q - A(0, .42, 3.86)) @ n                                                              # noqa: E731
    for w, c in ((.27, gold), (.19, blue)):
        s.mark("Body", lambda q: w - np.abs(level(q)), c, near=.6)                            # noqa: B023
    nose(s, A(48, 28, 84))
    for n_ in ("LegL", "LegR"):
        lo, hi = s.box(n_)
        orange = lambda c: (c[:, 1] < c[:, 0] * .62) & (c[:, 2] < c[:, 0])                                                            # noqa: E731
        s.ground(n_, lambda q, d: mix(coral, dusk, ramp(q[:, 2], 2.3, 3.6)), only=orange)


PAINT["DawnFalcon"] = lambda s: (falcon(s), falcon_plumes(s))


# ------------------------------------------------------------------------------------------------ SnowOwlKnight
BARE["HollyCardinal"] = dict(BARE["HollyCardinal"], cubes=dict(fine=2))      # the rim of frost along its mantle
BARE["SnowOwlKnight"] = dict(BARE["SnowOwlKnight"], smooth="(?!Head|Jaw|Snout).|Ear")          # the face is built in steps, so is the helmet round it


def owl_things(a):
    """its armour was of thin smooth plates with rivets: it is built anew of blocks"""
    for n in ("Body", "Head", "LegL", "LegR"):
        a.drop(n)


ALL["SnowOwlKnight"] = owl_things


OWL = []                                                     # the plates of its back and flanks: a bar in the middle of each


def owl_parts(done):
    dump(done)
    back = lambda m, n: n[1] > -.35 and 1.2 < m[2] < 5.0                                                      # noqa: E731
    OWL[:] = [p for p in plates(done["Body"], back) if p[3] > .20 and p[4] > .15]
    return K.bald(done, "WingL WingR Tail Plume HeadGlow", (0, 0, 3.4), dict(Head=lambda skin, n, lo, hi, c: skin and n == 76 and (hi - lo)[0] < .6))


def owl_plumes(s):
    """the last knight of the winter court: a breastplate of three stepped plates, a tabard, a red plume of five strong blades, wings of silver on its helmet; its own wings are white with one bar of night and ends of ice"""
    o = s.o
    b = K.Bird(s, "WingL WingR Tail Plume HeadGlow Flakes", rim=(255, 255, 255), snow=(248, 251, 255), ice=(196, 216, 252), navy=(26, 48, 146), frost=(120, 214, 250), sky=(140, 184, 252), steel=(60, 112, 226), deep=(34, 70, 172), silver=(226, 236, 252), red=(236, 34, 48), wine=(150, 10, 32), gold=(255, 184, 40), beak=(44, 60, 120), iron=(24, 30, 72))
    f, _ = K.heads(o)
    h = b.h * 1.2
    w, q = K.places(lambda H: H.wing((1.10, -.15, 4.75), 5.9, K.ONE, K.ONE, under=K.ONE, fold=.46, lift=24, pitch=76, sweep_=-34, size=0, seed=3, chord=1.30))
    b.wing("WingL", q, (6, 5), (1.34, 1.44, 1.40, 1.24), .54, tones=("rim", "ice"), over=("sky", "snow"), bands=((.60, .80, "navy"), (.80, 1.1, "frost")), h=b.h * 1.8)
    b.arm("WingL", [A(.95, -.15, 4.75), w["elbow"], w["wrist"], w["wrist"] * .5 + w["tip"] * .5], (.40, .36, .30, .18), ("snow", "steel"), q[len(q) // 2][2])
    _, t = K.places(lambda H: H.fan((0, 1.55, 2.15), (0, 1, -.42), 2.5, 5, K.ONE, 64, up=(0, .42, 1)))
    b.blades("Tail", t, 1.06, ("rim", "ice"), bands=((.56, .78, "navy"), (.78, 1.1, "frost")), h=b.h * 1.7)
    # the helmet: a comb with the plume, on each side a wing of three blades, a plate with a stone on the brow
    b.bars("Head", [f.at((0, y, z)) for y, z in ((-.60, .56), (-.34, .775), (.04, .835), (.46, .715), (.76, .36))], .15, "silver", .13, f.R @ A(0, 0, 1))
    b.tuft("Plume", f, [((0, -.26 + .21 * i, .82 - .024 * i * i), (0, .50 + .22 * i, 1.0 - .29 * i), .95 - .05 * abs(i - 2)) for i in range(5)], (.58, .62, .64, .62, .56), ("wine", "red"), (1, 0, 0), .06, h=b.h * 1.3)
    for m in (1, -1):
        for i in range(3):
            p, d = A(.86 * m, -.06 + .12 * i, .26), unit(A(.20 * m, .55 + .46 * i, 1 - .38 * i))
            b.plume("wing", "Head", [f.at(p - d * .06), f.at(p + d * .34), f.at(p + d * (.76 - .10 * i))], f.R @ A(m, -.12, .12), .54, ("silver", "ice"), h=h)
        b.cuboid("Head", f.at((.86 * m, .0, .28)), f.R, (-.14, -.24, -.24), (.14, .24, .24), "steel")
        b.cuboid("Head", f.at((.86 * m, .0, .28)), f.R @ turn(x=45), (-.21, -.11, -.11), (.21, .11, .11), "gold")
    b.cuboid("Head", f.at((0, -.78, .40)), f.R @ turn(x=20), (-.26, -.14, -.26), (.26, .16, .26), "steel*1.2")
    b.cuboid("Head", f.at((0, -.78, .40)), f.R @ turn(x=20), (-.17, -.22, -.17), (.17, .1, .17), "gold")
    b.cuboid("HeadGlow", f.at((0, -.78, .40)), f.R @ turn(x=20), (-.09, -.28, -.09), (.09, .1, .09), "gold", b.lit("HeadGlow")[1])
    b.beak("Head", f, [(-.56, -.02, .16, .17), (-.90, -.02, .17, .16), (-1.06, -.12, .135, .125), (-1.12, -.28, .085, .08), (-1.05, -.44, .035, .035)], ((.60, "beak"), (1.1, "iron")), h=b.h * .8)
    # the breastplate
    shield = lambda x, z: [(-x, z), (-x * .30, z), (-x * .30, z * .80), (x * .30, z * .80), (x * .30, z), (x, z), (x * 1.02, z * .10), (x * .74, -z * .52), (0, -z), (-x * .74, -z * .52), (-x * 1.02, z * .10)]                                      # noqa: E731

    def plate(x, z, wide, high, turn_, part="Body", stone=False, on="Body"):
        q = [b.hit((x + e, .0, z + g), (0, -1, 0), on) for e in (-wide * .5, 0, wide * .5) for g in (-high * .5, 0, high * .5)]
        y = min(p[1] for p in q if p is not None)
        T = turn(z=turn_) @ turn(x=-4) @ np.array([(0, 1, 0), (-1, 0, 0), (0, 0, 1)], float)
        c = A(x, y - .02, z)
        b.sheet(part, c, T, [((-2, 1), shield(wide, high), "silver"), ((-2, 2), [(u * .80, v * .84) for u, v in shield(wide, high)], "steel"), ((-2, 2.2), [(u * .46, v * .60) for u, v in shield(wide, high)], "deep")])
        if stone:
            b.cuboid(part, c, turn(z=turn_) @ turn(y=45), (-.21, -.30, -.21), (.21, 0, .21), "gold")
            b.cuboid(part, c, turn(z=turn_) @ turn(y=45), (-.11, -.36, -.11), (.11, 0, .11), "gold*1.25")
    plate(0, 3.98, 1.16, .86, 0, stone=True)
    y = min(b.hit((e, 0, z), (0, -1, 0))[1] for e in (-.3, .3) for z in (2.1, 2.6))                               # the tabard
    b.plume("board", "Body", [(0, y - .08, 2.66), (0, y - .10, 2.0), (0, y - .08, 1.30)], (0, -1, .04), .90, ("silver", "red"))
    b.cuboid("Body", (0, y - .10, 2.02), turn(y=45), (-.17, -.24, -.17), (.17, 0, .17), "silver")
    for m, n in ((1, "LegL"), (-1, "LegR")):
        plate(1.04 * m, .94, .33, .40, 0, n, on=n)
    # a shield on each wrist
    fore = unit(A(.35, -1, .22))
    u = unit(A(0, 0, 1) - fore * fore[2])
    T = np.stack([fore, np.cross(u, fore), u], 1)
    c = w["wrist"] + fore * .44
    b.sheet("WingL", c, T, [((-2, 1), K.circle(.62, 8), "silver"), ((-2, 2), K.circle(.48, 8), "steel")], h)
    b.cuboid("WingL", c, T @ turn(x=45), (-.1, -.17, -.17), (.34, .17, .17), "gold")
    for x, y, z, r in ((2.05, -.55, 6.75, .50), (-2.15, -.25, 6.45, .44), (-1.35, .9, 7.35, .40), (1.55, 1.0, 7.25, .40)):           # flakes of ice with six arms
        n = unit(A(x * .3, -1, .1))
        u = unit(A(0, 0, 1) - n * n[2])
        T = np.stack([n, np.cross(u, n), u], 1)
        p = b.block("Flakes", (x, y, z), T, b.h * 1.3)
        for g in np.radians((90, 30, 150)):
            e = A(np.cos(g), np.sin(g)) * r
            b.strokes(p, [[(*-e, .075), (0, 0, .11), (*e, .075)]], 1, 0, "frost")
        p.outline((-2 * p.h, 2 * p.h), K.circle(r * .36, 6), "snow")
    b.lay("WingL WingR")


HAIR["SnowOwlKnight"] = owl_parts


def owl(s):
    """a snowy owl: white, with rows of dark bars that get closer towards the back"""
    snow, ice, blue, navy = A(252, 254, 255), A(206, 222, 250), A(120, 158, 226), A(28, 44, 112)
    s.ground("Body|Leg.", lambda q, d: mix(ice, snow, ramp(q[:, 2], 1.0, 3.6)), size=1.1)
    s.mark("Body", gems(OWL), navy, near=.3)
    s.mark("Leg.", lambda q: .60 + .30 + teeth(np.arctan2(q[:, 0] - np.sign(q[:, 0]) * 1.04, -q[:, 1]) + 9, .785, .26, .5) - q[:, 2], blue, only=lambda c: c.min(1) > 120)




def owl_paint(s):
    owl(s)
    level = lambda z, y0, t: lambda q: (q - A(0, y0, z)) @ A(0, np.sin(np.radians(t)), np.cos(np.radians(t)))                              # noqa: E731
    for f_, w in ((level(2.74, .34, 16), .30), (level(5.04, -.16, 4), .26)):                                      # belt and gorget are painted on the blocks
        s.mark("Body", lambda q: w - np.abs(f_(q)), A(236, 242, 255), near=.3)                             # noqa: B023
        s.mark("Body", lambda q: w * .58 - np.abs(f_(q)), A(60, 112, 226), near=.3)                        # noqa: B023
    owl_plumes(s)


PAINT["SnowOwlKnight"] = owl_paint


# ------------------------------------------------------------------------------------------------ SeleneSwan
def swan_things(a):
    a.drop("Neck")                                           # her collar is drawn anew on the bare neck
    onto(a, "BodyGlow", (-9, -9, -9), (9, 9, 9), (0, -1, -.2))


ALL["SeleneSwan"] = swan_things
SWAN = dict(white=A(250, 252, 255), ice=A(204, 218, 250), blue=A(84, 122, 236), deep=A(44, 62, 160), night=A(30, 34, 92))


def swan_parts(done):
    dump(done)
    c, o = SWAN, RECIPE()
    rows = [(.58, .13, 1.0, [(.30, c["ice"]), (.76, c["white"]), (1, c["blue"])]), (.33, .23, 1.0, [(.30, c["ice"]), (1, c["white"])])]
    out = {n: rewing(done[n], rows) for n in ("WingL", "WingR", "FinL", "FinR")}
    L, T = [A(q) for q in o.LINE], o.THICK
    out["Neck"] = [pipe([(0, -1.05, 3.40), *L[:7]], [.80, *T[:7] * 1.08], (255, 255, 255), 7), *worn(done, "Neck")]
    out["Neck2"] = [pipe([L[5] * .5 + L[6] * .5, *L[6:], L[12] + (0, -.12, .10)], [T[6], *T[6:] * 1.08, .46], (255, 255, 255), 6), *worn(done, "Neck2")]
    gold = A(255, 196, 62)
    d3, d4 = unit(L[4] - L[2]), unit(L[5] - L[3])
    out["Neck"] += [hoop(L[3], d3, T[3] * 1.08, .20, gold), hoop(L[4] + d4 * .06, d4, T[4] * 1.08, .13, gold)]
    # a comb of night down its nape, one piece on each half of the neck
    t = unit(np.gradient(A(L), axis=0))
    back = -np.cross(t, X_)
    back = back * np.where(back[:, 1:2] > 0, 1, -1)
    edge = [L[i] + back[i] * T[i] * .92 for i in range(13)]
    tone = (c["night"], c["deep"], c["blue"], c["ice"])
    out["Neck"].append(B.crest(edge[6:0:-1], [back[i] for i in range(6, 0, -1)], (.74, .80, .74, .62, .44, .12), tone, .15, .66, .52))
    out["Neck2"].append(B.crest(edge[12:5:-1], [back[i] for i in range(12, 5, -1)], (.12, .46, .66, .78, .80, .80, .74), tone, .15, .66, .52))
    for n, q in (("Body", done["Body"]), ("Neck", out["Neck"][:1]), ("Neck2", out["Neck2"][:1])):
        SKY[n] = plates(q, lambda m, n: True)
    out["Head"] = without(done["Head"], plate_) + brow(c["deep"] * .8)
    return out


HAIR["SeleneSwan"] = swan_parts
SKY = {}


def swan(s):
    """white as the moon; over her back and up her nape lies the night with a few stars in it"""
    c = SWAN
    white, shade = c["white"], A(176, 192, 240)
    s.ground("Body|Neck2?|Leg.", lambda q, d: mix(shade, white, ramp(q[:, 2], 2.0, 4.0)), only=lambda k: k.min(1) > 110)
    f = backbone([(0, 2.4, 3.62), (0, 1.48, 3.37), (0, .84, 3.21), (0, .14, 3.14), (0, -.54, 3.25), (0, -1.06, 3.54), *[tuple(p) for p in s.o.LINE[1:]]])
    edge = lambda u: np.interp(u / f.long, (0, .25, .42, .55, .8, 1), (.02, .10, .14, .10, .08, .04))         # noqa: E731
    pale = lambda k: k.min(1) > 90                                                                          # noqa: E731

    def night(k):
        def g(q):
            u, x, b = f(q)
            return b - edge(u) + k
        return g
    s.mark("Body|Neck2?", night(.10), A(150, 180, 255), near=.4, only=pale)
    s.mark("Body|Neck2?", night(0), lambda q: mix(c["night"], c["deep"] * .4 + c["blue"] * .6, ramp(f(q)[0] / f.long, .15, .95)), near=.4, only=pale)

    for k, p in SKY.items():                                # a star in the middle of every second plate of the night
        u, x, b = f(A([q[0] for q in p]))
        p = [q for i, (q, v) in enumerate(zip(p, b - edge(u) > .16)) if v and i % 2]
        if p:
            s.mark(k, gems(p, .50, .50, .6), c["white"], near=.12, only=lambda k: k[:, 2] > k[:, 0] * 1.4)
    s.mark("Head", lambda q: np.where(q[:, 1] > -2.30, -9, np.maximum(q[:, 1] + 2.80, q[:, 2] - 7.95)), c["night"], near=.6, only=lambda k: k.max(1) > 95)
    nose(s, c["night"])


PAINT["SeleneSwan"] = swan


# ------------------------------------------------------------------------------------------------ HollyCardinal
def cardinal_things(a):
    a.move("Body", (-2, -3, 3.9), (2, 1.5, 6), size=.95)     # the wreath lies on the bare neck
    apart(a, ("Floes", "FloesGlow"), .95, (0, -.6))         # the ice round its feet keeps clear of its legs
    for n in ("LegL", "LegR"):                              # the silver greaves cut through its shanks and feet
        a.drop(n)


ALL["HollyCardinal"] = cardinal_things
FROST_ = A(150, 214, 255), A(236, 248, 255)


def cardinal_parts(done):
    dump(done)
    wine, red, bright = A(150, 14, 38), A(226, 36, 44), A(255, 92, 80)
    rows = [(.62, .13, 1.0, [(.30, wine * .7), (.74, red), (1, wine)]), (.35, .22, 1.0, [(.30, wine), (1, red * 1.04)])]
    out = {n: rewing(done[n], rows) for n in ("WingL", "WingR")}
    out["Head"] = without(done["Head"], plate_) + brow((216, 34, 44))
    out["Crest"] = [*done["Crest"], dict(pipe([(0, -1.66, 6.75), (0, -1.58, 7.30), (0, -1.36, 7.90)], (.13, .15, .12), (24, 100, 208), 4, 6), skin=False)]            # the slit between its panes of ice, where a red feather looked through
    return out


HAIR["HollyCardinal"] = cardinal_parts


def cardinal(s):
    """a mantle of dark wine with the edge of a holly leaf, a rim of frost along it; the breast glows"""
    wine, dark, red, bright = A(158, 14, 40), A(96, 6, 34), A(222, 24, 34), A(255, 62, 40)
    s.ground("Body|Leg.", lambda q, d: mix(red, bright, ramp(-q[:, 1] - .3 * (q[:, 2] - 4), .2, 1.6)), only=lambda c: c[:, 0] > c[:, 2] * 1.8)
    edge = lambda q: q[:, 1] + .42 * (q[:, 2] - 4.0)                                                          # noqa: E731
    mantle = lambda k: lambda q: edge(q) + .02 + k - 2 * np.clip(q[:, 2] - 4.75, 0, 1) * (k > 0) + holly(q[:, 2] - .42 * q[:, 1], .74, .62, .2)           # noqa: E731
    red_ = lambda c: c[:, 0] > c[:, 2] * 1.5                                                                 # noqa: E731
    s.mark("Body", mantle(.085), lambda q: mix(*FROST_, ramp(q[:, 2], 2.4, 4.6)), only=red_, near=.2)
    s.mark("Body", mantle(0), lambda q: mix(dark, wine, ramp(q[:, 2], 2.4, 5.0)), near=.22)
    for n in ("LegL", "LegR"):
        k, dz = s.o.LEGS[n[3:]]
        hip, knee = A(.62 * k, -.15, 3.0), A(.86 * k, -1.15, 2.65 + dz)
        d = unit(knee - hip)
        side = unit(np.cross(d, X_))
        g = lambda q: np.arctan2(q[:, 0] - hip[0], (q - hip) @ side) + 9                                     # noqa: E731, B023
        s.mark(n, lambda q: (q - hip) @ d - .92 + holly(g(q), .785, .26), lambda q: mix(*FROST_, ramp((q - hip) @ d, .7, 1.2)), only=red_, near=.24)      # noqa: B023
    nose(s, A(110, 40, 20))


PAINT["HollyCardinal"] = cardinal


# ------------------------------------------------------------------------------------------------ HalcyonKingfisher
KF = dict(deep=A(22, 70, 166), teal=A(28, 146, 216), aqua=A(110, 222, 246), foam=A(244, 252, 255), fire=A(252, 138, 52), ember=A(200, 74, 34))


SPANGLES = []


def kingfisher_things(a):
    """no loose rings before the spear, no scarf, no rivets: only the bird and its spear"""
    for n in ("Body", "Head", "LegL", "LegR"):
        a.drop(n)


def kingfisher_parts(done):
    dump(done)
    SPANGLES[:] = plates(done["Body"], lambda m, n: (m - (0, .1, 3.86)) @ (0, -.49, .87) > .42)
    got = K.bald(done, "WingL WingR Tail Jaw HeadGlow Rings Sash", (0, .2, 3.9), dict(Head=lambda skin, n, lo, hi, c: n in (87, 90, 54) or n == 66))
    got["Head"] = without(got["Head"], plate_) + brow((28, 104, 190), low=(.15, .25, .33), out=.07)
    return got


ALL["HalcyonKingfisher"] = kingfisher_things


def kingfisher_plumes(s):
    """a spear of steel in steps in a collar of gold; wings of deep water with foam along their edge"""
    k, o = KF, s.o
    b = K.Bird(s, "WingL WingR Tail Jaw HeadGlow Rings Sash", rim=k["aqua"], deep=k["deep"], teal=k["teal"], foam=k["foam"], gold=(255, 178, 36), brass=(204, 124, 24), steel=(214, 226, 246), edge=(120, 142, 196), dark=(74, 92, 152), fire=k["fire"], mouth=(24, 40, 100), tongue=(110, 222, 246))
    f, j = K.heads(o)
    w, q = K.places(lambda H: H.wing(o.ROOT, 5.8, K.ONE, K.ONE, under=K.ONE, **o.SWEEP))
    b.wing("WingL", q, (7, 6), (1.04, 1.12, 1.10, 1.0), .52, tones=("teal", "deep"), over=("rim", "teal"), bands=((.82, 1.1, "foam"),), h=b.h * 1.25)
    b.arm("WingL", [A(o.ROOT) - (.2, 0, .1), w["elbow"], w["wrist"], w["wrist"] * .5 + w["tip"] * .5], (.36, .32, .26, .16), ("teal", "foam"), q[len(q) // 2][2])
    way = unit(A(0, 1, .42))
    b.blades("Tail", K.spray((0, 1.75, 4.72), way, (1, 0, 0), (-40, -20, 0, 20, 40), (2.1, 2.5, 3.5, 2.5, 2.1)), .82, ("teal", "deep"), bands=((.82, 1.1, "foam"),), h=b.h * 1.2)
    b.tuft("Head", f, [((0, .02, .46), (0, 1, .74), 1.50), *[((x * m, .10 + .3 * x, .44 - .3 * x), (x * 1.0 * m, 1, .60 - .75 * x), long) for x, long in ((.28, 1.40), (.50, 1.15)) for m in (1, -1)]], .56, ("teal", "deep"), bands=((.78, 1.1, "foam"),), h=b.h * 1.1)
    # the spear: a ridge of dark steel on it, both halves meet in the point
    line = [(-.40, .13, .34, .36), (-.95, .13, .30, .33), (-1.60, .11, .24, .27), (-2.30, .07, .17, .20), (-3.00, .03, .10, .125), (-3.62, -.02, .04, .045)]
    b.beak("Head", f, line, ((.30, "edge"), (1.1, "steel")), h=b.h * 1.2, power=4)
    b.bars("Head", [f.at((0, y, z)) for y, z in ((-.60, .47), (-1.30, .42), (-2.0, .335), (-2.7, .215))], (.14, .09), "dark", (.075, .055), f.R @ A(0, 0, 1))
    b.beak("Jaw", j, [(-.18, -.31, .14, .32), (-.80, -.27, .125, .29), (-1.60, -.23, .10, .22), (-2.40, -.175, .07, .13), (-3.15, -.11, .035, .045)], ((.34, "edge"), (1.1, "steel*.92")), h=b.h * 1.2, power=4)
    # its collar
    for y0, y1, r, tone in ((-.98, -.54, .06, "gold"), (-1.05, -.94, .10, "brass"), (-.60, -.48, .10, "brass")):
        x, z0, z1 = .37 + r, -.22 - r, .47 + r
        for a, e in (((-x, y0, z1 - .09), (x, y1, z1)), ((-x, y0, z0), (-x + .09, y1, z1)), ((x - .09, y0, z0), (x, y1, z1))):
            b.cuboid("Head", f.o, f.R, A(a) * f.k, A(e) * f.k, tone)
    b.cuboid("HeadGlow", f.o, f.R, A(-.12, -.89, .5) * f.k, A(.12, -.65, .585) * f.k, "gold", b.lit("HeadGlow")[1])
    b.lay("WingL WingR")


HAIR["HalcyonKingfisher"] = kingfisher_parts


def kingfisher(s):
    """blue above, copper below; between them a line of breakers with foam on their crests, spangles on its back as the living bird has them"""
    k = KF
    ax, up, mid = A(0, .87, .49), A(0, -.49, .87), A(0, .1, 3.86)
    f = lambda q: ((q - mid) @ ax, (q - mid) @ up)                                                            # noqa: E731
    blue = lambda c: (c[:, 2] > c[:, 0])                                                                     # noqa: E731
    s.ground("Body|Leg.", lambda q, d: mix(k["ember"], k["fire"], ramp(f(q)[1], -1.1, .1)), only=lambda c: (c[:, 0] > 120) | (c[:, 2] > 150) | (c[:, 1] > 90))

    def crest(at):
        def g(q):
            x, h = f(q)
            u = (x / .66 + .15) % 1
            return h - at + .34 * np.where(u < .82, (u / .82) ** 2.4, (1 - u) / .18)
        return g
    s.mark("Body", crest(.10), k["foam"], near=.22)
    s.mark("Body", crest(.22), lambda q: mix(k["teal"], k["deep"], ramp(f(q)[1], .1, 1.1)), near=.22)
    way = lambda q: np.arctan2(q[:, 0], f(q)[1])                                                             # noqa: E731
    s.mark("Body", gems(SPANGLES, .36, .36), k["aqua"], near=.2, only=blue)
    s.mark("Body", lambda q: -1.12 - f(q)[0] + lobes(way(q), .628, .30), k["foam"], near=.26)
    nose(s, k["deep"])


PAINT["HalcyonKingfisher"] = lambda s: (kingfisher(s), kingfisher_plumes(s))


# ------------------------------------------------------------------------------------------------ MillenniumCrane
INK = dict(white=A(252, 253, 255), shade=A(186, 196, 232), ink=A(44, 38, 82), night=A(24, 20, 52), gold=A(250, 192, 70))


def crane_things(a):
    import _fit
    apart(a, ("Ring", "RingGlow"), .60)                      # its paper cranes flew through its legs
    for n in ("WingL", "WingR"):
        _fit.snug(a, n, most=1.5)
    a.out("Neck", [j for ids, m, lo, hi, _ in a.pieces("Neck") if len(ids) == 96 for j in ids])                     # its ring is drawn anew on the bare neck
    onto(a, "Neck", (-.3, -3, 6.1), (.3, -2, 6.9), (0, -1, 0), on=("Neck",), gap=-.03)       # its bell hangs on the ring


ALL["MillenniumCrane"] = crane_things


def crane_parts(done):
    dump(done)
    o = RECIPE()
    line = [A(q) for q in o.NECK]
    neck = pipe([(0, -.15, 5.30), *line, line[-1] + (0, -.10, .10)], [.86, .78, .62, *np.linspace(.53, .35, 8), .33], (255, 255, 255), 10)
    ring = hoop(line[3], line[4] - line[2], .56, .22, (250, 192, 70))
    return dict(Neck=[neck, ring, *worn(done, "Neck")], Head=without(done["Head"], plate_) + brow((250, 252, 255), high=(.36, .44, .50)))


HAIR["MillenniumCrane"] = crane_parts


def crane(s):
    """folded like paper: the ink on its neck and on its rump ends in sharp folds with a seam of gold"""
    c = INK
    pale = lambda k: k.min(1) > 90                                                                          # noqa: E731
    s.ground("Body|Neck|Leg.", lambda q, d: mix(c["shade"], c["white"], ramp(q[:, 2], 4.0, 5.6)), only=pale)
    f = around(s.o.NECK)
    fold = lambda u, k: teeth(u + 9, .80, .30, .5, k)                                                      # noqa: E731

    def stripe(at):
        def g(q):
            u, x, y = f(q)
            return y - at + fold(u, 0) * np.interp(u, (0, 1), (1.2, 1))
        return g
    s.mark("Neck", stripe(.20), c["gold"], near=.24)
    s.mark("Neck", stripe(.25), lambda q: mix(c["ink"], c["night"], ramp(q[:, 2], 6, 9)), near=.24)
    way = lambda q: np.arctan2(np.abs(q[:, 0]), q[:, 2] - 5.3)                                                # noqa: E731
    s.mark("Body", lambda q: 1.05 - way(q) + teeth(q[:, 1] + 9, .74, .52, .5), lambda q: mix(A(176, 190, 236), A(126, 142, 214), ramp(q[:, 2], 4.9, 6.3)), near=.24, only=pale)       # the first fold
    rump = lambda at: lambda q: q[:, 1] - .35 * (q[:, 2] - 5) - at + teeth(np.arctan2(q[:, 0], q[:, 2] - 5.1) + 9, .628, .62, .5)      # noqa: E731
    s.mark("Body", rump(1.10), c["gold"], near=.26, only=pale)
    s.mark("Body", rump(1.17), lambda q: mix(c["night"], c["ink"], ramp(q[:, 2], 4.4, 5.6)), near=.26, only=lambda k: k[:, 0] > 0)
    for n in ("LegL", "LegR"):
        lo, hi = s.box(n)
        g = lambda q: side_angle(q, (lo[1] + hi[1]) / 2) + 9                                                # noqa: E731, B023
        s.mark(n, lambda q: lo[2] + .46 + teeth(g(q), .785, .34, .5) - q[:, 2], c["gold"], near=.26)         # noqa: B023
        s.mark(n, lambda q: lo[2] + .39 + teeth(g(q), .785, .34, .5) - q[:, 2], c["ink"], near=.26)          # noqa: B023
    nose(s, c["night"])


PAINT["MillenniumCrane"] = crane


# ------------------------------------------------------------------------------------------------ FruitbeakToucan
def toucan_things(a):
    import _fit
    for s, n, dy in ((1, "ShinL", -.22), (-1, "ShinR", .24)):
        hock, foot = A(1.02 * s, .42 + dy, 1.05), A(1.02 * s, -.05 + dy, 0)
        a.drop(n)
        R.cuff(a, n, hock * .56 + foot * .44 + (0, 0, .10), hock - foot, .335, .32, ((150, 26, 42), (218, 54, 46), (242, 92, 66)))
    _fit.snug(a, "Body", most=1.5)


ALL["FruitbeakToucan"] = toucan_things


def toucan_parts(done):
    dump(done)
    return dict(Head=without(done["Head"], plate_) + brow((232, 104, 34)))


HAIR["FruitbeakToucan"] = toucan_parts


def toucan(s):
    """the bib of a toucan, cream with a seam of mango and one of red; the same two seams round each thigh and before its tail"""
    night, blue, ink = A(30, 40, 150), A(58, 84, 220), A(18, 18, 84)
    cream, sun, mango, red = A(255, 246, 214), A(255, 214, 80), A(250, 130, 34), A(220, 34, 44)
    dark = lambda c: c[:, 2] > c[:, 0] + 15                                                                 # noqa: E731
    s.ground("Body|Leg.", lambda q, d: mix(blue, ink, ramp(q[:, 1] + .35 * (q[:, 2] - 4), -.9, 1.7)), only=dark)
    mid = lambda q: np.interp(q[:, 2], (3.2, 4.06, 5.06, 6.08), (1.4, .2, -.72, -1.16))                          # noqa: E731
    way = lambda q: np.arctan2(np.abs(q[:, 0]), -(q[:, 1] - mid(q)))                                        # noqa: E731
    bib = lambda k: lambda q: np.minimum((1.05 + k - way(q)) * 1.1, q[:, 2] - 3.75 + k * 1.1 - .75 * way(q) ** 2)              # noqa: E731
    for k, c in ((.27, red), (.15, mango)):
        s.mark("Body", bib(k), c, near=.3, only=lambda c: c[:, 0] < 400)
    s.mark("Body", bib(0), lambda q: mix(sun, cream, ramp(q[:, 2], 3.7, 5.0)), near=.3)
    rump = lambda k: lambda q: q[:, 1] - .45 * (q[:, 2] - 3.3) - k                                          # noqa: E731
    for k, c in ((1.42, mango), (1.58, red)):               # and red under its tail, as the living bird has it
        s.mark("Body", rump(k), c, near=.6, only=lambda c: c[:, 0] < 400)
    for n in ("LegL", "LegR"):
        lo = s.box(n)[0][2]
        for k, c in ((.80, mango), (.62, red)):
            s.mark(n, lambda q: lo + k - q[:, 2], c, near=.6)                                               # noqa: B023
    s.mark("Head", lambda q: np.minimum(-1.62 - q[:, 1], np.minimum(7.05 - q[:, 2], np.abs(q[:, 0]) - .55)), lambda q: mix(red, mango, ramp(q[:, 2], 5.7, 6.6)), near=.5, only=dark)
    nose(s, A(60, 20, 30))


PAINT["FruitbeakToucan"] = toucan


# ------------------------------------------------------------------------------------------------ RadarBat


def bat_parts(done):
    dump(done)
    return dict(Head=without(done["Head"], lambda n, lo, hi, c: n == 12 and plate_(n, lo, hi, c)) + brow((132, 104, 230), high=(.32, .40, .44)))


HAIR["RadarBat"] = bat_parts


def bat(s):
    """what it calls runs over its own coat: rings that go out from the stone on its breast, pale near by and lost in the violet far away"""
    pale, lilac, fur, deep = A(238, 232, 255), A(178, 160, 246), A(112, 84, 224), A(58, 38, 140)
    p = A(0, -1.0, 3.62)
    far = lambda q: np.linalg.norm((q - p) * (1, .9, 1), axis=1)                                            # noqa: E731
    s.ground("Body|Leg.", lambda q, d: mix(fur, deep, ramp(far(q), .8, 3.2)), size=.7)
    s.mark("Body|Leg.", lambda q: .62 - far(q), pale, near=.26)
    for r, w, t in ((.88, .11, .10), (1.28, .10, .36), (1.68, .09, .62), (2.08, .08, .84)):
        s.mark("Body|Leg.", lambda q: w - np.abs(far(q) - r), mix(pale, lilac, t), near=.26)                 # noqa: B023


PAINT["RadarBat"] = bat
