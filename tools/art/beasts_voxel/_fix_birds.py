"""_fix_birds: what the audit of 30 December repaired on the 26 birds. Three things for all of them, then one function for each bird.
feathers   every feather of the kits (quill, plume, vane, lock) was a soft blunt board whose end faded into the sky. draw() lays it anew as a hard feather: two planes with a sharp quill, dark
           edges, a real point, its end in a colour of its own with a clean border. Claws that the kit made as locks become one round claw
coat       COAT[Id]: the trunk (or a neck) is no box of planks any more. Its shape comes from the smooth pieces under the steps, and pointed feathers walk over it in rounds, as the wolf's mane does
arm        small feathers lie over the bones of a wing, which were bars
It only touches _step.py when one of these birds is built; every other creature gets nothing from here."""
import re
import sys

import numpy as np

import _voxel as V

A = V.A
unit = V.unit
BIRDS = ("SkyChick GoldenRobin SunrisePeacock SherbetMacaw ThunderOwl LightningGriffin VoyagerAlbatross SeleneSwan DipperPelican StarlightPhoenix AshVulture HollyCardinal SnowPenguin UmbraRaven HeraldRooster "
         "HalcyonKingfisher ZeusEagle ClockworkCuckoo BygoneDodo MillenniumCrane FruitbeakToucan CoralFlamingo NectarHummingbird DawnFalcon SnowOwlKnight RadarBat").split()
ME = next((a for a in sys.argv if a in BIRDS), None)
MAIN = sys.modules["__main__"]
LIMB = r"(Leg|Shin|Talon|Foot)"
ALL, HAIR, OWN, COAT, LOOK, EXTRA = {}, {}, {}, {}, {}, {}


# ------------------------------------------------------------------------------------------------ one feather

def feather(line, wide, up, bands, light=1.0, high=.20, thick=.045, side=1, ridge=.34, notch=True, under=.86, full=.66, small=False, dark=.62, prof=None):
    """line = places from the root to the point, wide = half its width, up = the side it shows, bands = [(how far along it ends, colour)]: a border in its first third is a soft run, a later
    one is clean. side = to which side the quill lies (1, -1), full = where it begins to taper, small = for the many of a coat: fewer faces, dark = its light at the root -> [(corners, colours)]"""
    p0 = V.curve(line, 41)
    long = np.linalg.norm(np.diff(p0, axis=0), axis=1).sum()
    bands = [(t, A(c)) for t, c in bands]
    bands[-1] = 1.0, bands[-1][1]
    while len(bands) > 1 and np.abs(bands[0][1] - bands[1][1]).max() < 4:
        del bands[0]
    soft = bands[0][0] < .35 and len(bands) > 1
    cuts = [t for t, _ in bands[:-1]][soft:]
    #   how wide the half with the quill is and the broad half
    shape = lambda t: (np.interp(t, (0, .14, .40, full, full + (1 - full) * .55, 1), (.44, .74, .98, 1.0, .68, 0)), np.interp(t, (0, .14, .40, full, full + (1 - full) * .55, 1), (.44, .76, 1.0, .97, .64, 0)))      # noqa: E731
    if prof is not None:                                    # a streamer: thin, and a broad leaf at its end
        shape = lambda t: (np.interp(t, *prof), np.interp(t, *prof))                                            # noqa: E731
    ts = list(prof[0]) if prof is not None else [0, .30, full, full + (1 - full) * .55, 1] if small else [0, .14, .40, full, full + (1 - full) * .55, 1]
    ts = [t for t in ts if all(abs(t - c) > .045 for c in cuts)]
    cell = [(t, 1.0, k) for t in ts for k in (0,)] + [(c, 1.0, k) for c in cuts for k in (0, 1)]
    if notch:                                               # one place where its edge has parted, as with real ones
        cell += [(full - .13, 1.0, 0), (full - .115, .82, 0)]
    cell.sort(key=lambda q: (q[0], q[2]))
    T, cut = A([c[0] for c in cell]), A([c[2] for c in cell])
    w1, w2 = shape(T)
    if notch:
        w2 = w2 * np.where(T > full - .12, np.interp(T, (full - .115, full + .05), (.84, 1)), 1)
    w1, w2 = wide * w1[:, None], wide * w2[:, None]
    x = np.linspace(0, 1, 41)
    at = lambda t: np.stack([np.interp(t, x, c) for c in p0.T], 1)                                              # noqa: E731
    p, q = at(T), at(np.minimum(1, T + min(.10, .30 * wide / long) * (T > .05)))                                # the quill runs ahead: every border is an arrow
    n, s = V.frames(p + 1e-6 * np.arange(len(p))[:, None], up)[1:] if len(set(T)) == len(T) else (None, None)
    if n is None:
        u_ = sorted(set(T.tolist()))
        n_, s_ = V.frames(at(A(u_)), up)[1:]
        i_ = [u_.index(t) for t in T]
        n, s = n_[i_], s_[i_]
    s = s * side
    fat = np.minimum(1, 1.5 * w1[:, 0] / wide) * (T < 1)
    R = q + n * (high * wide * 2 * fat)[:, None] + s * (w1 * (1 - 2 * ridge))
    Lt, Rt = p + s * w1, p - s * w2
    Lb, Rb = Lt - n * (thick * fat)[:, None], Rt - n * (thick * fat)[:, None]
    B = q - n * (.55 * high * wide * 2 * fat + thick * fat)[:, None] + s * (w1 * (1 - 2 * ridge))                 # the side below has a quill too: a wing is seen from there as often

    def tone(t):
        if soft and t <= bands[1][0]:
            t0 = bands[0][0]
            c = bands[0][1] + (bands[1][1] - bands[0][1]) * np.clip((t - t0 * .4) / max(t0 * 1.6, .2), 0, 1)
        else:
            c = next(c for e, c in bands if t <= e + 1e-9)
        return c * np.interp(t, (0, .42, 1), (dark, 1.0, 1.06))
    out, m = [], len(T)
    strips = [(Lt, R, .78), (R, Rt, 1.04), (Rt, Rb, .50), (Lb, Lt, .46)] + ([(Rb, Lb, under * .8)] if small else [(Rb, B, under * 1.12), (B, Lb, under * .84)])
    for i in range(m - 1):
        if T[i + 1] - T[i] < 1e-6:
            continue
        c0, c1 = tone(T[i] + 1e-6), tone(T[i + 1] - 1e-6)
        for a, b, k in strips[:2] if small and i == 0 else strips:                                               # its root lies under the row above it
            f = [a[i], b[i], b[i + 1], a[i + 1]] if i < m - 2 else [a[i], b[i], p[-1]]
            out.append((A(f), A([c0, c0, c1, c1][:len(f)]) * k * light))
    mid_ = p[: m - 1].mean(0)
    v = sum(np.dot(f[0] - mid_, np.cross(f[1] - mid_, f[2] - mid_)) for f, _ in out)
    return out if v > 0 else [(f[::-1], g[::-1]) for f, g in out]


def three(tones, end=.72):
    """(root, middle, end) as bands"""
    return [(.25, tones[0]), (end, tones[1]), (1, tones[2])] if np.abs(A(tones[1]) - tones[2]).max() > 6 else [(.25, tones[0]), (1, tones[1])]


def claw(line, sizes, tone):
    line, r = A(line), [max(q) for q in sizes]
    q = V.tube(line, [(r[0] * k, r[0] * k * .92) for k in np.interp(np.linspace(0, 1, len(line)), (0, .35, .75, 1), (1.0, .98, .60, .16))], A(tone), up=(0, -.4, 1), n=8, m=7)
    return [(q["V"][list(f)], np.broadcast_to(q["C"][list(f)].mean(0), (len(f), 3))) for f in q["F"]]


# ------------------------------------------------------------------------------------------------ the feathers of the kits

def hook():
    """the helpers of the kits mark what they make, and the feathers are drawn after everything else is put"""
    import _birds
    import _blocks as K
    import _raptors

    def marked(was, name):
        def call(first, *a, **k):
            clay = getattr(first, "clay", first)
            clay = getattr(clay, "clay", clay)
            old = clay.__dict__.get("quilled")
            clay.__dict__["quilled"] = old or name
            try:
                return was(first, *a, **k)
            finally:
                clay.quilled = old
        return call
    for m, n in ((_birds, "quill"), (_raptors, "plume"), (K.Clay, "vane"), (K.Clay, "lock")):
        setattr(m, n, marked(getattr(m, n), n))
    was_form, was_put, was_funnel = MAIN.form, MAIN.put, V.funnel

    def funnel(rows, at, look, *a):
        """the skin round an eye had the middle of the colours near it, red by red and green by green: between a golden beak and a teal cheek that was green"""
        o = at(len(rows[0]) / 2, len(rows) / 2, 0)
        e = min(MAIN.EYES, key=lambda e: np.linalg.norm(np.abs(A(e["e"].o)) - np.abs(o)))
        c = MAIN.flat(e["coat"][0] if isinstance(e["coat"], list) else e["coat"])
        return was_funnel(rows, at, look, *a[:-1], lambda p: c)
    V.funnel = funnel

    def form(self, part, rings, tones, *a, **k):
        n = len(self.forms)
        was_form(self, part, rings, tones, *a, **k)
        for m in self.forms[n:]:
            m["quilled"] = self.__dict__.get("quilled")

    def put(self, b, grey=None):
        self.melt()
        mine = [m for m in self.forms if m.get("quilled") and len(m["rings"][0]) == 4 and not m["part"].endswith("Face") and LOOK.get(ME, {}).get("take", lambda m: True)(m)]
        mine += [m for m in self.forms if not m.get("quilled") and m.get("tube") and m["tube"]["n"] == 4 and (m.get("maker") == "streamer" or LOOK.get(ME, {}).get("tubes", lambda m: False)(m))]
        for m in self.forms:                                # blocks that the new plumage does without
            if not m.get("quilled") and LOOK.get(ME, {}).get("gone", lambda m: False)(m):
                m["kind"], m["wedge"], m["tube"] = "thin", True, None
        for m in mine:
            m["kind"], m["wedge"], m["maker"] = "thin", True, "feather"
        for m in self.forms:
            if m.get("quilled") and not m.get("wedge"):
                m["facet"] = True                           # its colours meet in a clean border too
        for q in self.all:                                  # nostrils stood off the beak like splinters
            if ME != "RadarBat" and q["part"] == "Head" and max(q["h"]) < .22 and max(MAIN.flat(q["tone"])) < 95:
                side = np.sign(q["c"][0])
                q["c"], q["h"] = q["c"] + A(-.035 * side, -.03 - .62 * max(q["h"]), 0), A(q["h"]) * (.80, .62, .80)
        bars = LOOK.get(ME, {}).get("bars")
        if bars:                                            # blocks of light that had stood between the old feathers
            self.all = [q for q in self.all if not re.match(bars, q["part"])]
        got = was_put(self, b, grey)
        o, look = sys.modules["__main__"], LOOK.get(ME, {})                       # the bird's own recipe with its tones
        gone = look.get("drop", lambda m: False)
        bald = MAIN.HOW.get("bald")                         # no feathers on trunk, neck and legs any more, only on wings, tail and crest (_bare.py)
        if bald:
            had, plucked = gone, re.compile(MAIN.HOW.get("plucked", "(Body|Neck|Leg|Shin|Talon|Foot)[A-Z]*"))
            gone = lambda m: had(m) or bool(plucked.fullmatch(m["part"])) and m["quilled"] != "lock"             # noqa: E731
        draw(self, b, [m for m in mine if not gone(m)], grey)
        if look.get("arm", True):
            arms(self, b, mine, grey, tones_(o, *look["arm_tones"]) if "arm_tones" in look else None, look["arm_way"](o) if "arm_way" in look else None)
        for q in COAT[ME](o) if ME in COAT and not bald else ():
            coat(self, b, grey, **q)
        EXTRA.get(ME, lambda *a: None)(o, self, b, grey)
        return got
    MAIN.form, MAIN.put = form, put


def draw(clay, b, forms, grey):
    look, rows, longest = LOOK.get(ME, {}), {}, {}
    for m in forms:
        longest[m["part"]] = max(longest.get(m["part"], 0), np.linalg.norm(m["rings"][-1].mean(0) - m["rings"][0].mean(0)))
    for i, m in enumerate(forms):
        part, t = m["part"], m.get("tube")
        tones = [q[0] if isinstance(q, list) else q for q in m["tones"]]
        if t:
            c, w, up = A([q.mean(0) for q in m["rings"]]), A([q[0] for q in t["sizes"]]), t["up"]              # a recipe may have moved its rings (a foot in the air)
        else:
            r = A(m["rings"])
            c, w, up = (r[:, 0] + r[:, 2]) / 2, np.linalg.norm(r[:, 0] - r[:, 2], axis=1) / 2, r[1, 1] - r[1, 3]
        if m["quilled"] == "lock" and re.match(LIMB, part):
            for q, k in claw(c, [(x,) for x in w], MAIN.flat(tones[0])):
                rows.setdefault((part, True), []).append((q, k.mean(0) if grey is None else A(grey) * .4, 0))
            continue
        long = np.linalg.norm(np.diff(c, axis=0), axis=1).sum()
        if long < .05 or w.max() < .01:
            continue
        gs = MAIN.grids(clay, part)
        inner = V.curve(c, 9)
        if gs and np.any([g.full(inner) for g in gs], 0).mean() > .72:
            continue
        more = min(.10 * long, .8 * w.max())                # a point takes a little of its length
        ends = np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1)) / (long + more)
        c = np.vstack([c, c[-1] + unit(c[-1] - c[-2]) * more])
        bands = []
        for t, tone in zip(ends, tones):
            tone = MAIN.flat(tone)
            if bands and np.abs(tone - bands[-1][1]).max() < 4:
                bands.pop()
            bands.append((min(t, .97), tone))
        big = w.max() / max(long, 1e-6)
        how = dict(high=.20 if big < .34 else .15, notch=long > 1.2 and big < .30 and long > .72 * longest[part], full=.66 if big < .34 else .60, small=long < .75 or part.startswith("Wing") and long < .72 * longest[part])
        if t and not m.get("quilled") or t and w.argmax() / (len(w) - 1) > .62:
            q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))] / (long + more)
            how.update(prof=(q, np.r_[w[:-1] / w.max(), max(w[-1] / w.max(), .5 if m.get("maker") == "streamer" else .16), 0]), notch=False, small=False)
        how.update(look.get("how", lambda m: {})(m))
        k = 1 + .05 * np.sin(i * 2.4)
        for q, f in feather(c, w.max() * look.get("wide", 1.0), up, bands, k, side=1 if c[:, 0].mean() >= 0 else -1, thick=min(.06, .22 * w.max()), **how):
            rows.setdefault((part, False), []).append((q, f if grey is None else A(grey) * f.mean() / 200, 0))
        lit = look.get("shine", lambda m: None)(m)
        if lit and grey is None:                            # (from, to, half its width): a line of light on the quill
            x = np.linspace(0, 1, 41)
            v = V.curve(c, 41)[[int(round(e * 40)) for e in np.linspace(*lit[:2], 5)]]
            d, n, s = V.frames(v, up)
            h = how.get("high", .2) * w.max() * 2
            sd = (1 if c[:, 0].mean() >= 0 else -1) * (1 - 2 * how.get("ridge", .34))
            for sg, k_ in ((1, .8), (-1, .72)) if len(lit) > 3 else ((1, .8),):                                 # 4: on both sides of a wing
                for q, f in feather(v + n * h * k_ * sg + s * sd * w.max() * .8, lit[2], A(up) * sg, [(1, A(255, 255, 255))], high=.3, thick=.05, notch=False, small=True):
                    rows.setdefault((part + "Glow", False), []).append((q, f, 0))
    for (part, round_), polys in rows.items():
        MAIN.write(b, part, polys, round_)


def place(b, part, line, wide, up, bands, grey=None, twin=True, shine=.0, light=1.0, **k):
    """one feather by hand, and its twin on the other side; shine = half the width of a line of light on its quill, in <part>Glow"""
    line, up = A(line), A(up)
    for flip in (False, True) if twin else (False,):
        m = (-1, 1, 1) if flip else (1, 1, 1)
        name = re.sub("L$", "R", part) if flip else part
        side = -1 if flip else 1
        fs = feather(line * m, wide, up * m, bands, light, side=side, **({"ridge": .5} if shine else {}), **k)
        MAIN.write(b, name, [(q, c if grey is None else A(grey) * c.mean() / 200, 0) for q, c in fs])
        if shine and grey is None:
            p = V.curve(line * m, 9)
            t, n, s = V.frames(p, up * m)
            over = p + n * (wide * 2 * k.get("high", .20) + .01)
            MAIN.write(b, name + "Glow", [(q, c, 0) for q, c in feather(over[1:8], shine, up * m, [(1, A(255, 255, 255))], high=.3, thick=.05, notch=False, small=True)])


def arms(clay, b, feathers_, grey, tones=None, way=None):
    """small feathers over the bones of a wing, on both sides, each pointing as the long feathers near it do"""
    for part in ("WingL", "WingR", "Wing2L", "Wing2R"):
        bone = [m for m in clay.forms if m["part"] == part and m.get("tube") and not m.get("quilled") and m["tube"]["n"] == 8 and len(m["rings"]) > 3]
        mine = []
        for m in feathers_:
            if m["part"] == part:
                t = m.get("tube")
                c = A(t["line"]) if t else (A(m["rings"])[:, 0] + A(m["rings"])[:, 2]) / 2
                mine.append((c[0], c[-1] - c[0], A(t["up"]) if t else A(m["rings"])[1, 1] - A(m["rings"])[1, 3]))
        if way:                                             # a wing of skin has no long feathers to go by
            k = A(-1 if part.endswith("R") else 1, 1, 1)
            mine = [(A(p) * k, A(d) * k, A(u) * k) for p, d, u in way]
        if not bone or not way and len(mine) < 6:
            continue
        m = max(bone, key=lambda q: max(max(e) for e in q["tube"]["sizes"]))
        if part == "WingL":
            WRIST[:] = [A(m["tube"]["line"][3])]
        far = np.quantile([np.linalg.norm(w) for _, w, _ in mine], .7)
        mine = [q for q in mine if np.linalg.norm(q[1]) >= far] or mine
        t = m["tube"]
        line = V.curve(np.c_[A(t["line"]), A([max(s) for s in t["sizes"]])], 41)
        rings = [A(q) for q in m["rings"]]
        deep = lambda x, u: np.interp(x * (len(rings) - 1), np.arange(len(rings)), [((q - q.mean(0)) @ u).max() for q in rings])      # noqa: E731    how thick the bone is on that side
        tone = tones or [MAIN.flat(q[0] if isinstance(q, list) else q) for q in m["tones"]][:1] * 3
        n, polys = max(6, int(np.linalg.norm(np.diff(line[:, :3], axis=0), axis=1).sum() / .44)), []
        for side in (1, -1):
            for i in range(n):
                p, r = line[int(round((.03 + .91 * (n - 1 - i) / (n - 1)) * 40))][[0, 1, 2]], np.interp((n - 1 - i) / (n - 1), np.linspace(0, 1, 41), line[:, 3])
                w = [1 / (.05 + np.linalg.norm(p - q[0]) ** 2) for q in mine]
                d = unit(sum(k * unit(q[1]) for k, q in zip(w, mine)))
                u = unit(sum(k * unit(q[2]) for k, q in zip(w, mine)))
                u = unit(u - d * (u @ d)) * side
                h, r = deep(.03 + .91 * (n - 1 - i) / (n - 1), u), np.clip(r, .10, .27)
                c = A([p - d * r * 1.25 + u * (h - r * .28), p + u * (h + r * .16) - d * r * .2, p + d * r * 1.6 + u * (h + r * .10), p + d * r * 3.1 + u * (h - r * .18)])
                for q, f in feather(c, .27 + r * .15, u, three(tone, .66), 1 + .05 * np.sin(i * 2.4), high=.20, side=1 if part.endswith("L") else -1, thick=.05, notch=False, small=True, full=.50):
                    polys.append((q, f if grey is None else A(grey) * f.mean() / 200, 0))
        k = max(4, n * 3 // 5)                              # the front edge: feathers that run along the bone
        for i in range(k):
            j = int(round((.04 + .86 * (k - 1 - i) / k) * 40))
            p, e, r = line[j, :3], unit(line[min(40, j + 3), :3] - line[max(0, j - 3), :3]), np.clip(line[j, 3], .10, .30)
            w = [1 / (.05 + np.linalg.norm(p - q[0]) ** 2) for q in mine]
            d = unit(sum(k_ * unit(q[1]) for k_, q in zip(w, mine)))
            d = unit(d - e * (d @ e))
            h = [deep(min(1, (j + o_) / 40), -d) for o_ in (0, 0, 5, 9)]
            c = A([p - d * (h[0] - r * .20) - e * r, p - d * (h[1] + r * .14), line[min(40, j + 5), :3] - d * (h[2] + r * .16), line[min(40, j + 9), :3] - d * (h[3] - r * .08)])
            for q, f in feather(c, r * .92 + .03, -d, three(tone, .66), 1 + .05 * np.sin(i * 2.4), high=.18, side=1 if part.endswith("L") else -1, thick=.05, notch=False, small=True, full=.50):
                polys.append((q, f if grey is None else A(grey) * f.mean() / 200, 0))
        MAIN.write(b, part, polys)


# ------------------------------------------------------------------------------------------------ the plumage of a trunk

class Skin:
    """the shape of a trunk as distances from a line: line = [(y, z)] from the throat to the rump, parts = whose thick pieces it follows. at(t, g, off): the place t of the way along
    (0 .. 1) in the direction g (0 = the breast, + to its left, 180 = the back)"""
    def __init__(self, clay, line, parts, fat=1.0, shape=None, soft=2, most=9.0, only=None):
        from mathutils import Vector
        from mathutils.bvhtree import BVHTree
        self.p = V.curve([q if len(q) == 3 else (0, *q) for q in line], 61)
        self.d = unit(np.gradient(self.p, axis=0))
        self.long = np.linalg.norm(np.diff(self.p, axis=0), axis=1).sum()
        round_ = lambda m: not m.get("quilled") and not m.get("wedge") and m["solid"] and len(m["rings"][0]) >= 8      # noqa: E731
        smooth = not any(m["part"] in parts and MAIN.kind(m) == "block" for m in clay.forms)                        # a creature without steps
        vs, fs = [], []
        for m in clay.forms:
            if m["part"] in parts and (m is only if only else MAIN.kind(m) == "block" or smooth and round_(m)):
                for q, *_ in clay.sides(dict(m, solid=True))[0]:
                    fs.append(tuple(range(len(vs), len(vs) + len(q))))
                    vs += [tuple(x) for x in q]
        tree = BVHTree.FromPolygons(vs, fs)
        self.t, self.g = np.linspace(0, 1, 25), np.linspace(-np.pi, np.pi, 37)
        r = np.full((25, 37), np.nan)
        for i, t in enumerate(self.t):
            for j, g in enumerate(self.g):
                c, o = self.axis(t), self.out(t, g)
                hit = tree.ray_cast(Vector(c + o * 5), Vector(-o), 4.98)[0]
                if hit is not None:
                    r[i, j] = np.clip((A(tuple(hit)) - c) @ o, .12, most)
        for j in range(37):                                 # where nothing was met it goes on as beside it
            ok = ~np.isnan(r[:, j])
            r[:, j] = np.interp(self.t, self.t[ok], r[ok, j]) if ok.any() else np.nanmedian(r)
        for _ in range(soft):
            q = np.pad(r[:, :-1], ((1, 1), (0, 0)), "edge")
            r2 = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
            r2 = (np.roll(r2, 1, 1) + 2 * r2 + np.roll(r2, -1, 1)) / 4
            r = np.c_[r2, r2[:, :1]]
        if shape is not None:
            r = r * A([[shape(t, g) for g in self.g] for t in self.t])
        self.r = r * fat

    def axis(self, t):
        i = np.clip(t, 0, 1) * 60
        return A([np.interp(i, np.arange(61), c) for c in self.p.T]) + (self.d[-1] * (t - 1) * self.long if t > 1 else self.d[0] * t * self.long if t < 0 else 0)

    def out(self, t, g):
        i = np.clip(t, 0, 1) * 60
        d = unit(A([np.interp(i, np.arange(61), c) for c in self.d.T]))
        x = unit(A(1, 0, 0) - d * d[0])
        return np.cross(d, x) * np.cos(g) + x * np.sin(g)

    def far(self, t, g):
        g = (g + np.pi) % (2 * np.pi) - np.pi
        i, j = np.clip(t, 0, 1) * 24, (g + np.pi) / (2 * np.pi) * 36
        a, c = min(int(i), 23), min(int(j), 35)
        u, v = i - a, j - c
        r = self.r
        return (r[a, c] * (1 - u) + r[a + 1, c] * u) * (1 - v) + (r[a, c + 1] * (1 - u) + r[a + 1, c + 1] * u) * v

    rump = False                                            # True = round and closed behind, else an open tube

    def at(self, t, g, off=0.0):
        k = max(.10, 1 - max(0, (t - .90) / .26) ** 2) ** .5 if self.rump else 1
        return self.axis(t) + self.out(t, g) * (self.far(t, g) + off) * k

    def where(self, q):
        """-> (t, g, how far from the line) of a place"""
        i = int(np.argmin(np.linalg.norm(self.p - q, axis=1)))
        t = i / 60
        w = q - self.p[i]
        return t, np.arctan2(w @ self.out(t, np.pi / 2), w @ self.out(t, 0)), np.linalg.norm(w - self.d[i] * (w @ self.d[i])), w @ self.d[i]


def tones_(o, *names):
    """the plain colours of tones of the recipe"""
    return [MAIN.flat(getattr(o, n) if isinstance(n, str) else n) if isinstance(n, str) or len(np.shape(n)) != 1 else A(n) for n in names]


def split(front, back, at=52):
    """tones by degrees from the breast: front on the breast, back on flanks and back"""
    return lambda g: front if g < at else back


def walk(t0, t1, k, wide, long, tones, lift=.10, to=(0, 180), **q):
    """k rounds from t1 (the lowest) up to t0"""
    return [dict(t=t, wide=wide, long=long, tones=tones, lift=lift, to=to, **q) for t in np.linspace(t1, t0, k)]


def coat(clay, b, grey, rounds, line=None, part="Body", parts=None, fat=1.0, shape=None, bare=(0, 1), under=None, seed=3, sheet=(0, 1), soft=2, sink=.10, gap=None, most=9.0):
    """rounds, the lowest first: dict(t = where its roots are (0 .. 1 along the line), n = how many would go all round, to = (from, to) degrees from the breast to each side, long, wide,
    tones = (root, middle, end) or a function of the degrees that gives them, lift = how far the points stand off, close = how much they draw together to the middle).
    bare = from where to where the steps under it go; under = the colour of the skin between the feathers; gap = function(t, degrees) -> True where nothing grows"""
    only = None
    if line == "thigh":                                     # the thick bone of a leg, from the hip down
        only = max((m for m in clay.forms if m["part"] == part and m.get("tube") and not m.get("quilled") and m["tube"]["n"] == 8), key=lambda m: max(max(q) for q in m["tube"]["sizes"]))
        line = [tuple(q) for q in only["tube"]["line"]]
        line = line if line[0][2] > line[-1][2] else line[::-1]
    if line is None:                                        # the middle of the hoops, from the throat to the rump
        m = max((m for m in clay.forms if m["part"] == part and not m.get("tube") and not m.get("quilled") and len(m["rings"][0]) >= 8), key=lambda m: len(m["rings"]))
        line = [tuple(q.mean(0)[1:]) for q in m["rings"]]
        line = (line if line[0][1] > line[-1][1] else line[::-1])[1:-1]
        necks = [m for m in clay.forms if m["part"] == part and m.get("tube") and not m.get("quilled") and m["tube"]["n"] == 8 and np.abs(A(m["tube"]["line"])[:, 0]).max() < .01 and A(m["tube"]["line"])[:, 2].max() > line[0][1] + .2]
        for m in necks[:1]:                                 # a neck of its own that goes on where the hoops end
            q = sorted((tuple(p[1:]) for p in m["tube"]["line"]), key=lambda p: -p[1])
            line = [p for p in q if p[1] > line[0][1] + .15] + line
    first = min(w["t"] for w in rounds)
    sheet = (min(first + .03, .9), sheet[1]) if sheet[0] == 0 else sheet
    bare = (max(bare[0], first + .01) if first > .05 else 0, bare[1]) if bare else bare
    s, r, polys, shine = Skin(clay, line, parts or [part], fat, shape, soft, most, only), np.random.default_rng(seed), [], []
    p = b.pet.parts[part]
    if bare:
        gone = set()
        for a, z in zip(clay.steps_.get(part, [])[::2], clay.steps_.get(part, [])[1::2]):
            for j in range(a, z):
                t, g, far, past = s.where(np.mean([tuple(p.verts[i]) for i in p.faces[j]], 0))
                if bare[0] - 1e-6 <= t <= bare[1] + 1e-6 and abs(past) < .30 and far < s.far(t, g) + .9:
                    gone.add(j)
        for w in ("faces", "cols", "uvs"):
            setattr(p, w, [q for j, q in enumerate(getattr(p, w)) if j not in gone])
    if under is not None:
        s.rump = part == "Body" and sheet[1] == 1
        g = np.linspace(-np.pi, np.pi, 19)[:-1]
        way = [*np.linspace(*sheet, 11), *((1.06, 1.12, 1.155) if s.rump else ())]
        q = V.sheet([[s.at(t, e, -sink) for e in g] for t in way], np.ones((len(way) * 18, 3)))
        tint = under if callable(under) else lambda t: under
        polys += [(q["V"][list(f)], A(tint(s.where(q["V"][list(f)].mean(0))[0])) * .8 if grey is None else A(grey) * .6, 0) for f in q["F"]]
    for k, w in enumerate(rounds):
        n, (lo, hi) = w.get("n") or int(round(2 * np.pi * np.mean([s.far(w["t"], e) for e in s.g]) / (1.5 * w["wide"]))), w.get("to", (0, 180))
        step = 360 / n
        for i in range(n):
            g = -180 + step * (i + .5 * (k % 2))
            if not lo - 1e-6 <= abs(g) <= hi + 1e-6 or gap and gap(w["t"], g):
                continue
            tones = w["tones"](abs(g)) if callable(w["tones"]) else w["tones"]
            long = w["long"] * r.uniform(.90, 1.12) / s.long
            g0, x = np.radians(g + r.normal() * step * .05), np.linspace(0, 1, 6)
            t0 = w["t"] + r.normal() * .008
            rise = -.05 + (w.get("lift", .10) * r.uniform(.8, 1.25) + .05) * x ** .8
            q = A([s.at(t0 + long * v, g0 * (1 - w.get("close", .06) * v), h) for v, h in zip(x, rise)])
            u = A([s.out(t0 + long * v, g0) for v in x])
            roll = np.radians(r.normal() * 5)
            m = u[3] * np.cos(roll) + np.cross(unit(q[-1] - q[0]), u[3]) * np.sin(roll)
            for f, c in feather(q, w["wide"] * r.uniform(.94, 1.08), m, three(tones, w.get("tip", .70)), r.uniform(.94, 1.06), high=w.get("high", .20), side=1 if g >= 0 else -1, thick=.05, notch=False,
                                small=True, full=w.get("full", .46)):
                polys.append((f, c if grey is None else A(grey) * c.mean() / 200, 0))
            if w.get("shine", lambda i, g: False)(i, g):    # a line of light on its quill
                q2 = q + np.outer(np.ones(6), m) * w["wide"] * .30
                shine += [(f, c, 0) for f, c in feather(A([q2[1] * .6 + q2[2] * .4, q2[3], q2[4], q2[5] * .5 + q2[4] * .5]), w["wide"] * .26, m, [(1, A(255, 255, 255))], high=.25, thick=.03, notch=False, small=True)]
    MAIN.write(b, part, polys)
    if shine and grey is None:
        MAIN.write(b, part + "Glow", shine)


# ------------------------------------------------------------------------------------------------ the birds

def body_feathers(m):
    return m["part"] == "Body"


def wide_of(m):
    return A([max(np.linalg.norm(r[0] - r[2]), np.linalg.norm(r[0] - r[1])) for r in m["rings"]]).max() / 2


def skin_way(root, elbow, wrist, tips, inner, edge):
    """how feathers lie on the arm of a wing of skin"""
    root, elbow, wrist = A(root), A(elbow), A(wrist)
    u = unit(np.cross(A(tips[1][-1]) - wrist, A(tips[-1][-1]) - wrist))
    return [(wrist, A(tips[2][-1]) - wrist, u), (elbow, A(inner[-1]) - elbow, u), (root, A(edge[-1]) - root, u)]


def broad(m):
    """a feather of the body or of the trousers, no scale of a shank and no claw"""
    r = A(m["rings"])
    return m["part"] == "Body" or bool(re.match("Leg|Talon", m["part"])) and m["quilled"] != "lock" and np.ptp(r, 1).max() > .44


def trousers(tones, long=.75, wide=.21, k=3, t=(.12, .58), parts=("LegL", "LegR"), lift=.13, **q):
    """the thighs get the same feathers as the trunk"""
    return [dict(part=p, line="thigh", bare=None, fat=1.03, soft=1, seed=11 + i, rounds=walk(*t, k, wide, long, tones, lift), **q) for i, p in enumerate(parts)]


def empty(b, part):
    p = b.pet.parts[part]
    sys.modules["_blocks"].empty(p)
    p.uvs = []


def cloth(b, part, line, wide, up, bands, grey=None):
    """a ribbon in one clean piece with a fold along its middle; the old ones turned about themselves and cut through their own back"""
    prof = [0, .10, .30, .86, 1], [.45, .80, 1, .92, 0]
    for q, c in feather(line, wide, up, bands, high=.12, thick=.04, ridge=.5, notch=False, prof=prof, dark=.90):
        MAIN.write(b, part, [(q, c if grey is None else A(grey) * c.mean() / 200, 0)])


def cuff(a, part, at, way, r, high, body, trim="gold", thick=.09):
    """a ring of metal drawn anew round a limb"""
    import _fine as X
    d, m, _ = X.tones(body)
    dt, mt, lt = X.tones(trim)
    h, t = high / 2, thick
    a.b.put(part, X.rings(*X.turned(A(at), unit(way), [(-h, r - .06), (-h, r + t * 1.4), (-h * .6, r + t * 1.4), (-h * .6, r + t), (h * .6, r + t), (h * .6, r + t * 1.4), (h, r + t * 1.4), (h, r - .06)],
                                       [dt, mt, lt, m, lt, mt, lt, d], 12), loop=True), studs=False)


def _robin(o):
    """the owner: "the feather tips hang loose beside the wing". They are the longest feathers of the wing now, gold with a line of light, their roots deep in it"""
    gold, red = tones_(o, "AMBER", "GILT", "BRIGHT"), tones_(o, "SHADY", "PLUME", "WARM")
    low = tones_(o, "SHADY", "PLUME", "GILT")
    lit = lambda i, g: abs(g) < 30                                                                              # noqa: E731
    return [dict(under=lambda t: gold[1] * .6, rounds=walk(.60, .88, 3, .27, 1.0, split(gold, low, 40), .14) + walk(.02, .48, 5, .25, 1.0, split(gold, red, 58), .12, shine=lambda i, g: abs(g) < 34 and i % 2))]


def _robin_blades(o, clay, b, grey):
    w = b.wing
    elbow, wrist, tip = (A(w[k]) for k in ("elbow", "wrist", "tip"))
    out = tip - wrist
    n = unit(np.cross(out, elbow - wrist))
    n = n if n[1] < 0 else -n
    dark, mid, light = tones_(o, "AMBER", "GILT", "BRIGHT")
    for turn_, big in ((-4, 1.05), (-19, .92), (-34, .80)):
        g = np.radians(turn_)
        d = unit(out * np.cos(g) + np.cross(n, out) * np.sin(g))
        far = np.linalg.norm(out)
        p = [wrist + d * far * f + n * h for f, h in ((.18, .10), (.55, .17), (.95, .12), (1.04 + 1.42 * big / far, .02))]
        place(b, "BladesL", p, .30 * big, n, [(.2, dark), (.70, mid), (1, light)], grey, shine=.055, full=.70)


COAT["GoldenRobin"], EXTRA["GoldenRobin"] = _robin, _robin_blades
LOOK["GoldenRobin"] = dict(drop=lambda m: m["part"] in ("Body", "BladesL", "BladesR"), bars="(Blades|Body).*Glow")


def _zeus(o):
    snow, blue = tones_(o, "DUSK", "MIST", "WHITE"), tones_(o, "NIGHT", "STORM", "SKY")
    return [dict(under=lambda t: snow[1] * .7 if t < .5 else blue[0] * .7, most=1.30, sheet=(.02, 1), rounds=walk(.93, .93, 1, .34, 1.05, blue, .14, to=(80, 180)) + walk(.58, .86, 3, .30, 1.10, blue, .14) + walk(.02, .44, 6, .26, 1.20, snow, .16))]


def _zeus_gold(o, clay, b, grey):
    """the owner: "the yellow feathers in the wings look flat". Golden feathers with a quill and an edge, a thin bolt of light on each, seated between the blue ones"""
    from beast_facets import turn
    dark, mid, light = tones_(o, "AMBER", "GILT", "BRIGHT")
    m = turn((0, 0, o.BACK))
    out, back, q = m @ A(1, 0, 0), m @ A(0, 1, 0), np.radians(o.LIFT)
    out = out * np.cos(q) + A(0, 0, 1) * np.sin(q)
    face, q = np.cross(out, back), np.radians(o.PITCH)
    down, face = back * np.cos(q) - face * np.sin(q), face * np.cos(q) + back * np.sin(q)
    for a, r0, long in ((50, .55, 4.15), (66, .50, 3.95), (82, .45, 3.70), (99, .40, 3.35)):
        d = out * np.cos(np.radians(a)) + down * np.sin(np.radians(a))
        w = WRIST[0]
        p = [w + d * (r0 + (long + .35 - r0) * f) - face * h for f, h in ((.06, .20), (.40, .30), (.80, .22), (1.0, .10))]
        place(b, "WingL", p, .27, -face, [(.2, dark), (.72, mid), (1, light)], grey, shine=.05, high=.24, full=.68)


WRIST = []
COAT["ZeusEagle"], EXTRA["ZeusEagle"] = _zeus, _zeus_gold
LOOK["ZeusEagle"] = dict(drop=lambda m: m["part"] in ("Body", "WingLGlow", "WingRGlow"))


def _chick(o):
    cream, gold = tones_(o, "TIP", "CREAM", "CREAM"), tones_(o, "SHADY", "PLUME", "WARM")
    return [dict(under=lambda t: gold[0] * .7, rounds=walk(1.0, 1.0, 1, .24, .60, split(cream, gold, 50), .08) + walk(.55, .88, 3, .24, .85, split(cream, gold, 50), .10) + walk(.0, .44, 4, .22, .85, split(cream, gold, 50), .10))]


COAT["SkyChick"] = _chick
LOOK["SkyChick"] = dict(drop=body_feathers)


def SkyChick(a):
    """the cord of its necklace lies over the feathers"""
    a.move("Body", (-.2, -1.6, 3.4), (.2, -.8, 4.2), size=1.17)


def _peacock(o):
    """the hood of the cobra is a hood of feathers, no board; the white body has feathers with golden ends"""
    snow, pearl = tones_(o, (0, 0, 0), "IVORY", "PEARL"), tones_(o, (0, 0, 0), "PEARL", "GILT")
    snow[0] = pearl[0] = A(176, 164, 204)
    teal, light = tones_(o, "DEEP", "SEA", "SKY"), tones_(o, "SEA", "SKY", "SKY")
    hood = lambda t, g: 1 + 1.25 * np.abs(np.sin(g)) ** 1.5 * np.interp(t, (.10, .24, .46, .70, .90), (0, .75, 1, .55, 0))      # noqa: E731
    line = [tuple(q[1:]) for q in o.NECK[::-1]]
    return [dict(under=lambda t: pearl[0], rounds=walk(.98, .98, 1, .25, .70, pearl, .08) + walk(.50, .84, 3, .25, .95, pearl, .10) + walk(.04, .38, 3, .24, .95, snow, .10)),
            dict(part="Neck", line=line, shape=hood, bare=None, soft=1, seed=5, rounds=walk(.06, .90, 9, .20, .92, lambda g: light if 62 < g < 104 else teal, .10, to=(44, 180), shine=lambda i, g: 66 < abs(g) < 100 and i % 3 == 0))]


COAT["SunrisePeacock"] = _peacock
LOOK["SunrisePeacock"] = dict(drop=body_feathers, bars="NeckGlow", gone=lambda m: m["part"] in ("WingL", "WingR") or m["part"].startswith(("Fin", "Tail")) and m.get("tube") and max(max(q) for q in m["tube"]["sizes"]) < .16,
                              tubes=lambda m: m["part"].startswith(("Fin", "Tail")) and max(max(q) for q in m["tube"]["sizes"]) > .7,
                              how=lambda m: dict(high=.07) if m["part"].startswith(("Fin", "Tail")) and m.get("tube") else {})


def _macaw(o):
    red, sun, sea = tones_(o, "WINE", "RED", "FLAME"), tones_(o, "AMBER", "AMBER", "SUN"), tones_(o, "NAVY", "BLUE", "BLUE")
    low = tones_(o, "WINE", "RED", "SUN")
    return [dict(under=lambda t: red[0] * .8, rounds=walk(.52, .88, 4, .27, 1.0, split(sea, low, 58), .12) + walk(.34, .44, 2, .26, .95, split(sun, red, 56), .12) + walk(.23, .24, 1, .25, .90, red, .12) + walk(.08, .14, 2, .21, .60, red, .05)),
            *trousers(low, wide=.24, k=2)]


def SherbetMacaw(a):
    """the collar lies over the feathers of the neck"""
    for n in ("Body", "BodyGlow"):
        a.move(n, (-1.6, -2.6, 3.7), (1.6, .8, 5.4), size=1.07, about=(0, -.84, 4.60), by=(0, 0, .03))


COAT["SherbetMacaw"] = _macaw
LOOK["SherbetMacaw"] = dict(drop=broad)


def _owl(o):
    cream, down = tones_(o, "SAND", "CREAM", "SAND"), tones_(o, "NIGHT", "DOWN", "AZURE")
    return [dict(under=lambda t: down[0], rounds=walk(.58, .88, 3, .34, 1.05, split(cream, down, 46), .12) + walk(.05, .46, 4, .31, 1.05, split(cream, down, 46), .12)),
            *trousers(down, .80, .24, 2, (.10, .52))]


def ThunderOwl(a):
    """its leg bands were one broad box round both legs"""
    for s, dy in ((1, -.18), (-1, .10)):
        n = "LegL" if s > 0 else "LegR"
        a.drop(n)
        cuff(a, n, (.84 * s, -.15 + dy * .75, .86), (0, .1, 1), .56, .30, "night")


COAT["ThunderOwl"] = _owl
LOOK["ThunderOwl"] = dict(drop=broad)


def _griffin(o):
    snow, blue = tones_(o, "MIST", "WHITE", "WHITE"), tones_(o, "DEEP", "ROYAL", "SKY")
    snow[0] = A(150, 164, 214)
    return [dict(line=[(-1.10, 3.75), (-.50, 3.50), (.40, 3.10), (1.2, 2.95)], bare=None, fat=1.05, most=1.35, seed=8, rounds=walk(.04, .46, 4, .28, 1.05, blue, .13, to=(40, 180))),
            dict(line=[(-1.90, 5.62), (-1.74, 5.00), (-1.52, 4.30), (-1.36, 3.60), (-1.10, 2.85)], bare=None, fat=1.04, most=1.25, rounds=walk(.70, .80, 2, .28, .90, blue, .10, to=(0, 110)) + walk(.0, .56, 6, .235, 1.15, snow, .16)),
            *trousers(blue, .80, .25, 3, (.06, .56), ("LegFL", "LegFR"))]


def LightningGriffin(a):
    """the bands on its legs were flared like skirts, the hind ones stood off like a board"""
    band = (18, 30, 96), (44, 78, 190), (90, 130, 230)
    for n, k, m in (("ShinFL", (1.12, -1.05, 1.62), (1.13, -1.04, .84)), ("ShinFR", (-1.12, -1.35, 1.62), (-1.13, -1.52, .84))):
        k, m = A(k), A(m)
        c = k + (m - k) * .75
        a.drop(n, c - (.35, .17, .5), c + (.35, .5, .5))
        cuff(a, n, c, k - m, .36, .44, band)
    for n, k, w in (("ShinHL", (1.00, 1.02, 1.66), (.98, 2.08, .98)), ("ShinHR", (-1.00, 1.18, 1.66), (-.98, 2.36, .98))):
        k, w = A(k), A(w)
        a.drop(n)
        cuff(a, n, k + (w - k) * .74, k - w, .43, .34, band)


COAT["LightningGriffin"] = _griffin
LOOK["LightningGriffin"] = dict(drop=broad, gone=lambda m: m["part"] == "Body" and bool(m.get("tube")) and np.abs(A(m["rings"][1])[:, 0].mean()) > .3)


def _vulture(o):
    ash, soot = tones_(o, "GREY", "PLUME", "PALE"), tones_(o, "COAL", "SOOT", "FIRE")
    return [dict(under=lambda t: soot[0], rounds=walk(.56, .88, 3, .28, 1.0, split(ash, soot, 38), .13) + walk(.06, .44, 4, .26, 1.0, split(ash, soot, 48), .13)), *trousers(soot, .80, .22, 3)]


COAT["AshVulture"] = _vulture
LOOK["AshVulture"] = dict(drop=broad)


def _cardinal(o):
    """its red had one tone: a bright breast, a wine back, frost on the ends below"""
    front, back, frost = tones_(o, "RED", "BRIGHT", "BRIGHT"), tones_(o, "WINE", "RED", "BRIGHT"), tones_(o, "WINE", "RED", "SKY")
    front[2] = A(255, 150, 116)
    return [dict(under=lambda t: back[0] * .8, rounds=walk(.66, .88, 2, .29, 1.0, split(front, frost, 46), .13) + walk(.26, .55, 3, .28, 1.05, split(front, back, 50), .13) + walk(.08, .16, 2, .22, .60, back, .06)), *trousers(frost, .75, .25, 2)]


def HollyCardinal(a):
    """the wreath lies over the feathers"""
    a.move("Body", (-2, -3, 3.9), (2, 1.5, 6), size=1.05)


COAT["HollyCardinal"] = _cardinal
LOOK["HollyCardinal"] = dict(drop=broad)


def _albatross(o):
    white, gold = tones_(o, "MIST", "WHITE", "WHITE"), tones_(o, "MIST", "WHITE", "GOLD")
    white[0] = gold[0] = A(120, 138, 196)
    return [dict(under=lambda t: white[0], rounds=walk(1.0, 1.0, 1, .26, .65, gold, .08) + walk(.62, .88, 3, .26, .95, gold, .11) + walk(.05, .52, 5, .24, .95, white, .11)), *trousers(gold, .60, .19, 2)]


def VoyagerAlbatross(a):
    """the shields on its flanks lie on the feathers"""
    for s in (1, -1):
        a.move("Body", (.4 if s > 0 else -3, -1.6, 2.6), (3 if s > 0 else -.4, .6, 4.9), by=(.10 * s, -.04, 0))


COAT["VoyagerAlbatross"] = _albatross
LOOK["VoyagerAlbatross"] = dict(drop=lambda m: broad(m) and np.ptp(A(m["rings"])[1], 0)[0] < 1.3, arm=False, take=lambda m: m["quilled"] == "lock" or np.ptp(m["rings"][-1], 0).max() < .74 * np.ptp(m["rings"][2], 0).max())


def _swan(o):
    snow, sea = tones_(o, "SILVER", "MIST", "WHITE"), tones_(o, "SILVER", "WHITE", "BLUE")
    snow[0] = sea[0] = A(118, 138, 212)
    line = [tuple(q[1:]) for q in o.LINE[::-1]]
    return [dict(bare=None, fat=1.02, rounds=walk(.62, .86, 2, .32, 1.15, sea, .12) + walk(.08, .46, 3, .30, 1.15, snow, .12)),
            dict(part="Neck", line=line[6:] + [(-1.30, 3.60)], bare=None, soft=1, seed=5, rounds=walk(.05, .84, 5, .20, .85, snow, .08)),
            dict(part="Neck2", line=line[:8], bare=None, soft=1, seed=6, rounds=walk(.04, .78, 5, .18, .80, snow, .07)), *trousers(sea, .65, .25, 2)]


def SeleneSwan(a):
    """the moon on her breast and the collar lie on the feathers"""
    a.move("BodyGlow", by=(0, -.17, -.03))
    a.move("Neck", size=1.09)


COAT["SeleneSwan"] = _swan
LOOK["SeleneSwan"] = dict(drop=lambda m: broad(m) or m["part"].startswith("Neck") and abs(A(m["rings"])[1, 1, 0]) < .3 and np.ptp(A(m["rings"])[2], 0)[0] > .5)


def _pelican(o):
    white, violet = tones_(o, "LILAC", "WHITE", "WHITE"), tones_(o, "NIGHT", "DUSK", "VIOLET")
    white[0] = A(150, 138, 206)
    return [dict(under=lambda t: white[0], rounds=walk(.56, .88, 3, .28, 1.0, white, .13) + walk(.08, .44, 4, .26, 1.0, split(white, violet, 104), .13)),
            dict(part="Neck", line=[(-1.10, 6.26), (-.60, 5.94), (-.34, 5.40), (-.44, 4.85), (-.56, 4.30), (-.56, 3.80)], soft=1, seed=5, sheet=(.03, 1), under=lambda t: white[0], rounds=walk(.60, .74, 2, .28, 1.0, violet, .30) + walk(.03, .50, 5, .20, .80, white, .08)),
            *trousers(white, .80, .24, 3)]


def DipperPelican(a):
    """the feathers had swallowed the belt of the bag"""
    a.move("Bag", (-1, -1, 2), (1, 1, 4.6), size=1.05)


COAT["DipperPelican"] = _pelican
LOOK["DipperPelican"] = dict(drop=lambda m: broad(m) or m["part"] == "Neck")


def _phoenix(o):
    """from the throat to the rump the fire burns hotter"""
    rose, coral, gold, back = tones_(o, "WINE", "PINK", "CORAL"), tones_(o, "PINK", "CORAL", "GOLD"), tones_(o, "CORAL", "GOLD", "PALE"), tones_(o, "WINE", "PINK", "BLUSH")
    low = tones_(o, "WINE", "PINK", "GOLD")
    return [dict(under=lambda t: back[0] * .8, rounds=walk(.66, .88, 2, .28, 1.0, split(gold, low, 50), .13) + walk(.30, .50, 2, .28, 1.0, split(coral, back, 50), .13) + walk(.03, .16, 2, .27, .95, split(rose, back, 50), .12)),
            dict(part="Neck", line=[(-1.02, 6.52), (-.78, 6.28), (-.50, 5.86), (-.42, 5.36), (-.52, 4.90), (-.60, 4.42)], bare=None, soft=1, seed=5, rounds=walk(.05, .56, 4, .21, .85, lambda g: rose, .12)),
            *trousers(low, .75, .25, 2)]


def _phoenix_ribbons(o, clay, b, grey):
    for tag in "LR":
        v = A([tuple(q) for q in b.pet.parts["Ribbon" + tag].verts])
        v = v[np.argsort(v[:, 1])]
        line = [q.mean(0) for q in np.array_split(v, 6)]
        empty(b, "Ribbon" + tag)
        cloth(b, "Ribbon" + tag, [line[0] - (line[1] - line[0]) * .5, *line, line[-1] + (line[-1] - line[-2]) * .5], .15, (0, .1, 1), list(zip((.3, .72, 1), tones_(o, "WINE", "PINK", "GOLD"))), grey)


EXTRA["StarlightPhoenix"] = _phoenix_ribbons
COAT["StarlightPhoenix"] = _phoenix
LOOK["StarlightPhoenix"] = dict(drop=lambda m: broad(m) or m["part"] in ("Neck", "WingLGlow", "WingRGlow"), shine=lambda m: (.46, .94, .055, 2) if m["part"] in ("WingL", "WingR") and len(m["rings"]) == 5 and
                                abs(MAIN.flat(m["tones"][-1])[2] - MAIN.flat(m["tones"][0])[2]) > 40 else None)


def _raven(o):
    """all of it was one dark: violet edges and a lighter breast give it its form"""
    front, back, low = tones_(o, "DARK", "SOFT", "EDGE"), tones_(o, "DARK", "PLUME", "DUSK"), tones_(o, "DARK", "SOFT", "FLAME")
    front[1] = low[1] = A(98, 80, 156)
    return [dict(under=lambda t: back[0], rounds=walk(.58, .88, 3, .30, 1.15, split(low, back, 60), .14) + walk(.05, .44, 4, .28, 1.15, split(front, back, 60), .14)), *trousers(low, .80, .22, 3)]


COAT["UmbraRaven"] = _raven
LOOK["UmbraRaven"] = dict(drop=lambda m: broad(m) and A(m["rings"])[-1, :, 2].mean() < A(m["rings"])[0, :, 2].mean(), bars="Wing[LR]Glow", arm_tones=("DARK", "SOFT", "EDGE"),
                          shine=lambda m: (.80, .97, .055) if m["part"] in ("WingL", "WingR") and MAIN.flat(m["tones"][-1])[2] > 200 else None)


def _rooster(o):
    gold, red, low = tones_(o, "AMBER", "HACKLE", "SUN"), tones_(o, "WINE", "COCK", "FLAME"), tones_(o, "WINE", "COCK", "HACKLE")
    return [dict(under=lambda t: gold[0] * .8 if t < .3 else red[0], rounds=walk(.52, .88, 4, .27, 1.0, split(red, low, 60), .13) + walk(.04, .34, 5, .20, 1.25, gold, .17)), *trousers(low, .75, .22, 3)]


COAT["HeraldRooster"] = _rooster
OWN["HeraldRooster"] = dict(smooth="Wing")
LOOK["HeraldRooster"] = dict(drop=lambda m: broad(m) or m["part"].startswith("Wing"), arm_tones=("WINE", "COCK", "HACKLE"), arm_way=lambda o: skin_way(o.ROOT, o.ELBOW, o.WRIST, o.TIPS, o.INNER, o.EDGE))

def _kingfisher(o):
    """it dives: blue above, copper below, foam round the throat; the wave that ran down its back in crumbs is a crest of feathers with foam on their ends"""
    blue, fire, foam, crest = tones_(o, "DEEP", "TEAL", "AQUA"), tones_(o, "FIRE", "FIRE", "PEACH"), tones_(o, "SURF", "FOAM", "FOAM"), tones_(o, "DEEP", "TEAL", "FOAM")
    fire[0] = A(190, 70, 34)
    line = [(-1.48, 2.88), (-1.14, 3.10), (-.66, 3.44), (-.06, 3.84), (.60, 4.22), (1.22, 4.50), (1.72, 4.68)]
    back = lambda g: fire if g < 84 else blue if g < 146 else crest                                             # noqa: E731
    return [dict(line=line, under=lambda t: blue[0], rounds=walk(.26, .86, 6, .29, 1.10, back, .13) + walk(.04, .14, 2, .25, .95, foam, .16)),
            dict(line=line, bare=None, seed=9, rounds=walk(.24, .74, 5, .27, 1.15, crest, .50, to=(158, 180), n=12)), *trousers(fire, .50, .18, 2)]


def _sash(o, clay, b, grey):
    foam, fire = MAIN.flat(o.FOAM), MAIN.flat(o.FIRE)
    empty(b, "Sash")
    for s in (1, -1):
        cloth(b, "Sash", [(.30 * s, -1.05, 2.30), (.95 * s, -.10, 2.22), (1.10 * s, 1.05, 2.62), (1.50 * s, 2.15, 2.75), (1.55 * s, 3.25, 3.25)], .25, (.35 * s, 0, 1), [(.78, foam), (1, fire)], grey)


EXTRA["HalcyonKingfisher"] = _sash
COAT["HalcyonKingfisher"] = _kingfisher
LOOK["HalcyonKingfisher"] = dict(drop=broad, arm_tones=("DEEP", "TEAL", "FOAM"), gone=lambda m: bool(m.get("tube")) and len(m["rings"]) in (4, 6) and
                                 (m["part"].startswith("Wing") or m["part"] == "Body" and abs(m["rings"][0].mean(0)[0]) < .01))


def _cuckoo(o):
    """the case of the clock wears plumage but for its open front"""
    teal = tones_(o, "DEEP", "TEAL", "AQUA")
    line = [(-.02, 6.25), (.02, 5.50), (.10, 4.45), (.12, 3.40), (.10, 2.70)]
    return [dict(line=line, bare=None, fat=1.02, rounds=walk(.02, .84, 7, .30, 1.10, teal, .09, to=(60, 180))), *trousers(teal, .85, .25, 3)]


COAT["ClockworkCuckoo"] = _cuckoo
LOOK["ClockworkCuckoo"] = dict(drop=broad)


def _dodo(o):
    slate, breast = tones_(o, "NIGHT", "SLATE", "PALE"), tones_(o, "BREAST", "BREAST", "HEM")
    breast[0] = A(150, 156, 190)
    line = [(-2.06, 5.52), (-1.66, 4.84), (-.90, 4.32), (.10, 4.16), (1.10, 4.26), (1.95, 4.44), (2.52, 4.55)]
    return [dict(line=line, under=lambda t: slate[0], rounds=walk(.04, .86, 7, .34, 1.35, split(breast, slate, 62), .14)), *trousers(slate, .90, .28, 3)]


def _dodo_ribs(o, clay, b, grey):
    """a sliver of its cheek stood before the eye; the ribs were planks beside the flank: round bones that lie on the feathers from the spine down to the breast"""
    s = Skin(clay, [(-2.06, 5.52), (-1.66, 4.84), (-.90, 4.32), (.10, 4.16), (1.10, 4.26), (1.95, 4.44), (2.52, 4.55)], ["Body"])
    f, p = b.head, b.pet.parts["Head"]
    q = A([(np.mean([tuple(p.verts[i]) for i in t], 0) - f.o) @ f.R / f.k for t in p.faces])
    steps = [j for a, z in zip(clay.steps_["Head"][::2], clay.steps_["Head"][1::2]) for j in range(a, z)]
    gone = {j for j in steps if q[j][1] < -.55 and abs(q[j][0]) > .28}
    for w in ("faces", "cols", "uvs"):
        setattr(p, w, [v for j, v in enumerate(getattr(p, w)) if j not in gone])
    bright, bone, old = tones_(o, "BRIGHT", "MASK", "OLD")
    for i, t in enumerate((.36, .48, .60, .72)):
        g = np.radians(np.linspace(176, 62 + 7 * i, 9))
        p = A([s.at(t + .05 * np.sin(np.pi * k) + .03 * k, e, .17 - .05 * k) for e, k in zip(g, np.linspace(0, 1, 9))])
        r = np.interp(np.linspace(0, 1, 9), (0, .2, .7, .93, 1), (.15, .17, .15, .13, .03))
        c = A([bright * 1.0] * 3 + [bone] * 4 + [old] * 2)
        for m in (A(1, 1, 1), A(-1, 1, 1)):
            q = V.tube(p * m, r, c, up=(0, 1, 0), n=8, m=17)
            MAIN.write(b, "Body", [(q["V"][list(f)], q["C"][list(f)] if grey is None else A(grey), 0) for f in q["F"]], True)


def BygoneDodo(a):
    """the ring by which it was once kept closes round its shank"""
    heel, foot = A(1.34, .62, 1.42), A(1.38, -.05, .40)
    a.drop("ShinL")
    cuff(a, "ShinL", heel * .56 + foot * .44, heel - foot, .40, .34, "bronze")


COAT["BygoneDodo"], EXTRA["BygoneDodo"] = _dodo, _dodo_ribs
LOOK["BygoneDodo"] = dict(drop=lambda m: broad(m) and np.abs(A(m["rings"])[:, :, 0].mean()) + np.ptp(A(m["rings"])[1], 0)[0] > .2,
                          gone=lambda m: m["part"] == "Body" and bool(m.get("tube")) and np.abs(A(m["rings"])[:, :, 0]).max() > .9, tubes=lambda m: m["part"] == "Tail" and wide_of(m) > .25)


def _crane(o):
    snow = tones_(o, "MIST", "WHITE", "PEARL")
    snow[0] = A(132, 142, 190)
    ink, night = tones_(o, "MIST", "WHITE", "BLACK"), tones_(o, "SOOT", "BLACK", "BLACK")
    ink[0], night[2] = snow[0], A(104, 98, 150)
    neck = [tuple(q[1:]) for q in o.NECK[::-1]] + [(-.42, 5.62)]
    return [dict(under=lambda t: snow[0], rounds=walk(.04, .60, 5, .24, 1.0, snow, .12) + walk(.74, .88, 2, .26, 1.0, ink, .12)),
            dict(part="Neck", line=neck, soft=1, seed=5, under=lambda t: snow[0], rounds=walk(.03, .82, 8, .19, .85, split(night, snow, 62), .08)), *trousers(snow, .85, .20, 3, (.10, .60))]


def MillenniumCrane(a):
    """rings, belt and bell lie on the feathers"""
    for s, n in ((1, "WingL"), (-1, "WingR")):
        for lo, hi in ((1.3, 2.4), (2.5, 3.6)):
            a.move(n, (min(lo * s, hi * s), -.2, 6), (max(lo * s, hi * s), 1.1, 9), size=1.30)
    a.move("Neck", (-1, -3, 6.7), (1, -1, 7.2), size=1.14)
    a.move("Neck", (-1, -3, 6), (1, -2, 6.8), by=(0, -.08, 0))
    a.move("Body", (-.6, -.6, 3.8), (.6, 1.0, 6.4), size=1.06)


COAT["MillenniumCrane"] = _crane
LOOK["MillenniumCrane"] = dict(drop=lambda m: broad(m) or m["part"] == "Neck", tubes=lambda m: m["part"] == "Tail" and wide_of(m) > .25, how=lambda m: dict(high=.09) if m["part"] == "Tail" else {})


def _toucan(o):
    night, cream, sun, red = tones_(o, "INK", "NIGHT", "BLUE"), tones_(o, "SUN", "CREAM", "CREAM"), tones_(o, "MANGO", "SUN", "SUN"), tones_(o, "RED", "RED", "MANGO")
    low = tones_(o, "INK", "NIGHT", "RED")
    return [dict(under=lambda t: night[0], rounds=walk(.70, .88, 2, .32, 1.15, split(red, low, 48), .13) + walk(.46, .58, 2, .31, 1.15, split(sun, night, 50), .13) + walk(.06, .32, 3, .29, 1.15, split(cream, night, 50), .13)),
            *trousers(low, .95, .28, 3)]


def FruitbeakToucan(a):
    """the cuffs on its shanks stood off like boards"""
    for s, n, dy in ((1, "ShinL", -.22), (-1, "ShinR", .24)):
        hock, foot = A(1.02 * s, .42 + dy, 1.05), A(1.02 * s, -.05 + dy, 0)
        a.drop(n)
        cuff(a, n, hock * .56 + foot * .44 + (0, 0, .10), hock - foot, .37, .32, ((150, 26, 42), (218, 54, 46), (242, 92, 66)))


COAT["FruitbeakToucan"] = _toucan
LOOK["FruitbeakToucan"] = dict(drop=broad, take=lambda m: not m["part"].endswith("Glow") and (m["quilled"] == "lock" or np.ptp(m["rings"][-1], 0).max() > .2 * np.ptp(m["rings"][2], 0).max()))


def _flamingo(o):
    rose, light, gilt = tones_(o, "DEEP", "ROSE", "BLUSH"), tones_(o, "ROSE", "BLUSH", "PEARL"), tones_(o, "DEEP", "ROSE", "GILT")
    cream = tones_(o, "CREAM", "CREAM", "PEARL")
    cream[0] = A(226, 140, 160)
    neck = [tuple(q[1:]) for q in o.NECK[::-1]]
    return [dict(under=lambda t: rose[0], rounds=walk(.62, .86, 3, .26, 1.0, gilt, .12) + walk(.05, .48, 4, .24, 1.0, split(light, rose, 48), .12)),
            dict(part="Neck2", line=neck[:7], soft=1, seed=6, under=lambda t: rose[0], rounds=walk(.03, .82, 6, .18, .80, split(cream, rose, 50), .07)),
            dict(part="Neck", line=neck[6:] + [(-.86, 5.60)], soft=1, seed=5, under=lambda t: rose[0], rounds=walk(.0, .82, 6, .20, .85, split(cream, rose, 50), .08)), *trousers(light, .85, .22, 3)]


def CoralFlamingo(a):
    """the golden rings lie on the feathers of the neck"""
    a.move("Neck", (-1, -3, 6.35), (1, 0, 7.4), size=1.14)
    a.move("Neck", (-.05, -1.9, 5.8), (.05, -1.2, 6.35), size=1.20)


COAT["CoralFlamingo"] = _flamingo
LOOK["CoralFlamingo"] = dict(drop=lambda m: broad(m) or m["part"].startswith("Neck"), tubes=lambda m: m["part"] == "Tail" and wide_of(m) > .25, how=lambda m: dict(high=.08) if m["part"] in ("Tail", "WingL", "WingR") else {})


def _hummingbird(o):
    violet, green, pearl, low = tones_(o, "PLUM", "VIOLET", "LILAC"), tones_(o, "FOREST", "EMERALD", "MINT"), tones_(o, "PEARL", "PEARL", "PEARL"), tones_(o, "FOREST", "EMERALD", "MINT")
    pearl[0] = A(150, 176, 206)
    return [dict(under=lambda t: green[0], rounds=walk(.68, .90, 3, .21, .85, split(pearl, low, 56), .10) + walk(.10, .54, 5, .24, .95, split(violet, green, 62), .11))]


def NectarHummingbird(a):
    """the belt lies on the feathers"""
    a.move("Body", (-.1, -.1, 4.0), (.1, .8, 4.8), size=1.06)


COAT["NectarHummingbird"] = _hummingbird
LOOK["NectarHummingbird"] = dict(drop=lambda m: broad(m) and A(m["rings"])[:, :, 2].min() > 2.2 and wide_of(m) > .2, take=lambda m: not m["part"].endswith("Glow") and not (m["part"].startswith("Wing") and wide_of(m) > .45))


def _falcon(o):
    coral, ivory, low = tones_(o, "DUSK", "CORAL", "FLAME"), tones_(o, (206, 160, 156), "IVORY", "IVORY"), tones_(o, "DUSK", "CORAL", "GOLD")
    return [dict(bare=None, fat=1.02, rounds=walk(.60, .88, 3, .34, 1.25, split(ivory, low, 40), .14) + walk(.14, .48, 3, .33, 1.25, split(ivory, coral, 42), .14)), *trousers(low, 1.0, .28, 3)]


def DawnFalcon(a):
    """hairs of gold were left in the air where the disc of the sun had stood"""
    p = a.parts["Head"]
    q = [A([tuple(p.verts[i]) for i in f]) for f in p.faces]
    small = lambda v: np.linalg.norm(sum(np.cross(v[i] - v[0], v[i + 1] - v[0]) for i in range(1, len(v) - 1))) / 2 < .004      # noqa: E731
    a.out("Head", [j for j, v in enumerate(q) if v[:, 2].mean() > 9.35 and small(v)])


COAT["DawnFalcon"] = _falcon
LOOK["DawnFalcon"] = dict(drop=lambda m: broad(m) and A(m["rings"])[0, :, 2].mean() < 6.05 or m["part"].startswith("Leg") and broad(m), arm=False)


def _snowy(o):
    snow, bar = tones_(o, "SHADY", "MIST", "WHITE"), tones_(o, "SHADY", "WHITE", "BAR")
    snow[0] = bar[0] = A(134, 150, 200)
    return [dict(under=lambda t: snow[0], rounds=walk(.56, .88, 3, .36, 1.20, split(snow, bar, 46), .13) + walk(.05, .44, 4, .34, 1.20, split(snow, bar, 100), .13)), *trousers(bar, .85, .26, 2, (.10, .52))]


def SnowOwlKnight(a):
    """the plates stood in the air before the wrists; the belts had sunk into the feathers"""
    for s, n in ((1, "WingL"), (-1, "WingR")):
        a.drop(n, (2.3 if s > 0 else -3.8, -2, 4.8), (3.8 if s > 0 else -2.3, -.9, 5.5))                     # its lower strips cut through the feathers
        a.move(n, (2.3 if s > 0 else -3.8, -2, 5.5), (3.8 if s > 0 else -2.3, -.9, 6.4), by=(0, .16, .04), about=(3.0 * s, -1.4, 5.8))
    a.move("Body", (-.4, .1, 2.4), (.4, .6, 3.0), size=1.07)
    a.move("Body", (-.4, -.4, 4.8), (.4, .2, 5.3), size=1.08)
    for s, n in ((1, "LegL"), (-1, "LegR")):
        a.move(n, by=(0, .10, 0))


COAT["SnowOwlKnight"] = _snowy
LOOK["SnowOwlKnight"] = dict(drop=broad)


def _bat(o):
    fur, ruff = tones_(o, "NIGHT", "FUR", "TOP"), tones_(o, "PALE", "RUFF", "WHITE")
    return [dict(line=[(-.72, 4.72), (-.52, 4.42), (-.12, 3.80), (.22, 3.10), (.62, 2.46), (.80, 1.98)], under=lambda t: fur[0], rounds=walk(.58, .86, 3, .22, .85, fur, .14) + walk(.02, .40, 5, .20, 1.15, ruff, .22)), *trousers(fur, .60, .19, 3)]


def _bat_dishes(o, clay, b, grey):
    """its ears are dishes: three clean rings of light round a spear that sends"""
    f = b.head
    look, high = f.R @ unit(A(.30, -.95, .10)), f.R @ A(.42, .16, .90)
    high = unit(high - look * (high @ look))
    side, mid, D = np.cross(high, look), f.at((1.02, -.02, 1.42)), o.DISH
    ring = lambda k, z: mid + (np.outer(D[:, 0] * k, side) + np.outer((D[:, 1] - .18) * k + .18, high)) * o.HEAD_K + look * z                      # noqa: E731
    ruff, pale = MAIN.flat(o.RUFF), MAIN.flat(o.PALE)
    for m, tag in ((A(1, 1, 1), "L"), (A(-1, 1, 1), "R")):
        def band(part, k0, k1, z, c):
            for i in range(len(D)):
                j = (i + 1) % len(D)
                q = A([ring(k0, z)[i], ring(k0, z)[j], ring(k1, z)[j], ring(k1, z)[i]]) * m                     # noqa: B023
                n = np.cross(q[1] - q[0], q[2] - q[0])
                MAIN.write(b, part, [(q if n @ (look * m) > 0 else q[::-1], c if grey is None else A(grey), 0)])                                   # noqa: B023
        for i, (k0, k1) in enumerate(((.82, .70), (.70, .60), (.60, .47), (.47, .37), (.37, .24), (.24, .0))):
            if i % 2:
                band("Ear%sGlow" % tag, k0, k1, .02 + .006 * i, A(255, 255, 255))
            else:
                band("Ear%s" % tag, k0, k1, .02 + .006 * i, ruff if i else pale)


EXTRA["RadarBat"] = _bat_dishes
COAT["RadarBat"] = _bat
OWN["RadarBat"] = dict(smooth="Wing|Ear")
LOOK["RadarBat"] = dict(gone=lambda m: bool(re.match("Ear[LR]", m["part"])) and not m.get("tube") and len(m["rings"]) == 2 and len(m["rings"][0]) == 11 and np.ptp(m["rings"][0], 0).max() < 2.95 or m["part"] == "Body" and bool(m.get("tube")) and len(m["rings"]) == 4 and abs(m["rings"][0].mean(0)[0]) < .01, drop=lambda m: broad(m) and m["part"] != "Tail", arm_tones=("NIGHT", "FUR", "TOP"), arm_way=lambda o: skin_way(o.ROOT, o.ELBOW, o.WRIST, o.TIPS, o.INNER, o.EDGE))


def _penguin(o):
    """sleek and dense: small feathers on the back, a white breast that stays smooth; the flippers wear rows like shingles"""
    coat_, wing = tones_(o, "NIGHT", "COAT", "TOP"), tones_(o, "NIGHT", "COAT", "TOP")
    fin = [(1.40, -.05, 4.5), (1.82, -.10, 4.45), (2.95, .02, 3.65), (3.55, -.42, 2.40), (3.55, -.95, .95)]
    ice = [MAIN.flat(t) for t in o.NAIL]
    got = [dict(bare=None, seed=4, rounds=walk(.10, .78, 7, .24, .95, coat_, .07, to=(66, 180)))]
    for i, s in enumerate((1, -1)):
        tone = lambda t: wing if t < .74 else [ice[0], ice[1], ice[2]]                                          # noqa: E731
        got.append(dict(part="WingL" if s > 0 else "WingR", line=[(x * s, y, z) for x, y, z in fin], bare=None, seed=7 + i, soft=1, fat=1.02,
                        rounds=[dict(t=t, wide=.21, long=.95, tones=tone(t), lift=.09) for t in np.linspace(.80, .20, 7)]))
    return got


def SnowPenguin(a):
    """the golden rims of its shoulder plates hung in the air in pieces: the ice on the shoulders is enough"""
    for s, n in ((1, "WingL"), (-1, "WingR")):
        a.drop(n, (1.9 if s > 0 else -2.4, -.5, 3.8), (2.4 if s > 0 else -1.9, .0, 5.0))


COAT["SnowPenguin"] = _penguin
LOOK["SnowPenguin"] = dict(drop=lambda m: m["part"].startswith("Wing"), arm=False)


def _mask(o, clay, b, grey):
    """the black mask of a cardinal round the root of its beak; only crumbs of it had been left"""
    f, p = b.head, b.pet.parts["Head"]
    black, red = MAIN.full(MAIN.flat(o.BLACK)), MAIN.full(MAIN.flat(o.RED))
    for a, z in zip(clay.steps_.get("Head", [])[::2], clay.steps_.get("Head", [])[1::2]):
        for j in range(a, z):
            q = (np.mean([tuple(p.verts[i]) for i in p.faces[j]], 0) - f.o) @ f.R / f.k
            c = np.reshape(p.cols[j], (-1, 3))
            inside = q[1] < -.34 + .30 * abs(q[2] - .02) and q[2] < .34
            if inside or c.max() < 90:
                k = np.clip(c.max(1) / 240, .25, 1.1)[:, None]
                p.cols[j] = (black if inside else red) * (k if inside else .8)


EXTRA["HollyCardinal"] = _mask
ALL.update({n: f for n, f in list(globals().items()) if n in BIRDS})

if ME and "asis" not in sys.argv and hasattr(MAIN, "rest"):
    hook()
