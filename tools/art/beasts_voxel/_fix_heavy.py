"""_fix_heavy: the hoofed and the heavy animals of the audit of 30 December (list: qa/detail/audit/found_heavy.md). Their trunks were boxes or rows of upright planks, because every hoop of the
recipe became a layer of its own. Here trunk, neck and legs are carved anew as the goat, the moose and the mammoth of the owner's video are (docs/VOXEL_LOOK.md, 5 to 11): chest, waist
and hips with one long calm face each, a shoulder and a thigh that are plates of their own, legs of three turned boxes, a hoof that is one smooth wedge.
    SHAPE = {Id: {part: function -> [Block, ...]}}      in the units of the recipe; everything the creature wears is seated on them by _step.py as before
    LEGS  = {Id: dict}                                  how the legs that the recipe asks _hoofs.py for are carved
_step.py is patched only while one of these creatures is built: the other files import this one too."""
import re
import sys

import numpy as np

from _voxel import A, Block, along, blade, curve, drop, sheet, tube, turn, unit

ST = sys.modules["__main__"]
WHITE = {"SkyUnicorn", "RainbowPegasus", "TaurusBull", "AuroraStag", "RadiantLlama", "BeamCow"}               # white animals came out a dull grey
PID = (getattr(ST, "ARGS", None) or [""])[0]
ALL, HAIR, OWN, SHAPE, LEGS, TONES, GONE = {}, {}, {}, {}, {}, {}, {}
CLAY = [None]
SMOOTH_HEADS = ("SkyUnicorn RainbowPegasus AriesRam BalloonPiglet DustArmadillo TempestRhino GlacierOx HopliteBoar RadiantLlama "
                "FrostMammoth KrampusRam TaurusBull DuneCamel AuroraStag BeamCow ZenithGiraffe EpochMammoth").split()             # brow and muzzle in large cut planes: a slanting head crumbled into small steps
OWN.update({p: dict(smooth="Head|Jaw|Ear", crisp=1) for p in SMOOTH_HEADS})
OWN["DustArmadillo"]["smooth"] += "|Body|Tail"
OWN["BalloonPiglet"]["smooth"] += "|Balloon"
SMOOTH_EYES = {"GravitonHippo", "LavaTortoise", "CapricornSeagoat", *SMOOTH_HEADS} - {"BeamCow"}         # her lens of gold is the mount of the eye                             # the mounts of the eyes stay as smooth as the head: in steps they were stacks of planks
KEEP = dict(BeamCow=("LegHL", "LegHR", "ShinHL", "ShinHR"), GravitonHippo=("ShinFL", "ShinFR", "ShinHL", "ShinHR"), LavaTortoise=("ShinFL", "ShinFR", "ShinHL", "ShinHR"),
            TempestRhino=("ShinFL", "ShinFR", "ShinHL", "ShinHR"), RainbowPegasus=("ShinFL", "ShinFR", "ShinHL", "ShinHR"), GlacierOx=("ShinFL", "ShinFR", "ShinHL", "ShinHR"))                         # rings that keep their shape: on legs of metal, on smooth legs, or already laid on the carved skin by strap()
ROCK = dict(LavaTortoise="Body|Head|Jaw")
CARVED = {}                                                 # {part: function -> [Block, ...]} of the legs, filled while the recipe asks for them


def step(k=1.0):
    return ST.STEP[0] * k


# ------------------------------------------------------------------------------------------------ the shapes

def trunk(wide, low, high, rc=3.0, k=1.0, tread=3, o=(0, 0, 0), tone="coat"):
    """wide, low, high = [(y, value), ...], each with corners of its own: a flank stays one plane while the line of the back falls in steps; tread = how many steps long each stretch is"""
    at = lambda q, y: float(np.interp(y, *zip(*q)))                                                             # noqa: E731
    h, y0, y1 = step(k), wide[0][0], wide[-1][0]
    n = max(2, round((y1 - y0) / (tread * h)))
    rows, e = [], np.linspace(y0, y1, n + 1)
    for a, z in zip(e, e[1:]):
        m = (a + z) / 2
        q = [round(at(p, m) / h) * h + .01 * h for p in (wide, low, high)]
        rows += [(a, *q), (z - 1e-4, *q)]
    return Block(o, None, h, sym=True).slab(rows, rc * h, tone)


def limb(a, z, rows, plates=(), k=.72, before=0.0, rc=1.6, groove=None, side=(1, 0, 0)):
    """a box turned from a to z. rows = (from, to, inside, outside, front, back): each stretch of the way keeps its size; plates = (from, to, how far out, front, back), flat plates on its
    outer side; groove = (from, to, half width): the long groove down its front"""
    a, z = A(a), A(z)
    s, d = 1 if a[0] + z[0] >= 0 else -1, unit(z - a)
    a = a - d * before
    long, h = np.linalg.norm(z - a), step(k)
    b = Block(a, along(a, z, side), h)
    out = lambda i, o: (-i, o) if s > 0 else (-o, i)                                                            # noqa: E731
    b.slab([(t * long, *out(i, o), -f, c) for t0, t1, i, o, f, c in rows for t in (t0, t1 - .001)], rc * h)
    for t0, t1, o, f, c, *r in plates:
        b.plate((0, o * s), (t0 * long, t1 * long), (-f, c), (r[0] if r else 2.2) * h)
    if groove:
        t0, t1, w = groove
        f = max(q[4] for q in rows if q[0] < t1 and q[1] > t0)
        b.box((-w, w), (t0 * long, t1 * long), (-9, -f + 1.05 * h), 0, cut=True)
    return b


def neck(a, z, low, high, k=.95, rc=2.6, rows=5, before=.2, tone="coat"):
    """a turned box from the withers (a) to the back of the head (z); low, high = (half width, front, back) at its two ends; it narrows in `rows` calm stretches"""
    a, z = A(a), A(z)
    d = unit(z - a)
    a = a - d * before
    long, h = np.linalg.norm(z - a), step(k)
    b = Block(a, along(a, z), h, sym=True)
    low, high, q = A(low), A(high), []
    for i in range(rows):
        w, f, c = low + (high - low) * i / (rows - 1)
        q += [(i / rows * long, -w, w, -f if d[2] < 0 else -c, c if d[2] < 0 else f), ((i + .82) / rows * long, -w, w, -f if d[2] < 0 else -c, c if d[2] < 0 else f)]
    return b.slab(q, rc * h, tone)


def fore(tag, hip, knee, hock, foot, r, size, o):
    """a foreleg: shoulder blade and upper arm in one box with two plates, forearm with its knee, the pastern over the hoof. o = the settings of the creature"""
    (a, d), rk, rc = r
    a, d, rk, rc = a * o.get("a", 1), d * o.get("d", 1), rk * o.get("rk", 1), rc * o.get("rc", 1)
    h, k, c = A(hip), A(knee), A(hock)
    top = A(k[0], h[1] + o.get("back", .10) * d, h[2] + o.get("up", .85) * d)                                 # seen from the front it stands upright
    out = o["out"] - abs(top[0])                            # how far the shoulder plate reaches, measured from the middle of the creature
    e = step(.72)
    if o.get("calm"):                                       # one box with one long face
        up = limb(top, k, [(0, .60, a, out, d * .80, d * .76), (.60, 1.08, 1.12 * rk, max(1.2 * rk, .5 * out), 1.25 * rk, 1.30 * rk)], rc=1.2)
        return up, shin(k, c, foot, rk, rc, size, o, .20)
    up = limb(top, k, [(0, .10, a * .8, out - (1 if o.get("lames") else 3) * e, d * .66, d * .60), (.10, .60, a, out - e, d * .86, d * .82), (.60, 1.08, 1.12 * rk, max(1.2 * rk, .5 * (out - e)), 1.25 * rk, 1.30 * rk)],
              [(.0, .62, out, d * .72, d * .68) if o.get("lames") else (.05, .34, out - e, d * .62, d * .60), (.30, .62, out, d * .80, d * .74), (.66, .96, max(1.2 * rk, .5 * (out - e)) + e, 1.0 * rk, 1.0 * rk)], rc=2.0)
    return up, shin(k, c, foot, rk, rc, size, o, .20)


def shin(k, c, foot, rk, rc, size, o, before):
    """from the knee to the hoof; it turns at the fetlock when the leg is lifted"""
    w, l, t = size
    z0 = foot[2] if len(foot) > 2 else 0
    top = A(foot[0], foot[1] + .12 * l, z0 + t * .80)
    e = step(.70)
    g = o.get("groove", 0) and step(.42)
    fx, fy = min(1.40 * rc, w * .5 * o.get("hoof", 1) * .90), min(1.40 * rc, l * .5 * o.get("hoof", 1) * .80)
    one = unit(c - k) @ unit(top - c) > .94
    if one:
        q = [(0, .34, 1.06 * rk, 1.10 * rk, 1.12 * rk, 1.10 * rk), (.34, .80, 1.10 * rc, 1.16 * rc, 1.16 * rc, 1.16 * rc), (.80, 1.06, fx, fx, fy, fy)]
        return [limb(k, top, q, [(.06, .28, 1.10 * rk + e, .8 * rk, .8 * rk)], .70, before, 1.3, (.40, .78, g) if g else None)]
    q = [(0, .42, 1.06 * rk, 1.10 * rk, 1.12 * rk, 1.10 * rk), (.42, 1.10, 1.12 * rc, 1.18 * rc, 1.18 * rc, 1.18 * rc)]
    return [limb(k, c, q, [(.06, .34, 1.10 * rk + e, .8 * rk, .8 * rk)], .70, before, 1.3, (.48, 1.0, g) if g else None),
            limb(c, top, [(0, 1.08, fx, fx, fy, fy)], (), .70, .16, 1.3)]


def hind(tag, hip, knee, hock, foot, r, size, o):
    """a hind leg that turns at the stifle: the thigh a large plate, the shank back to the hock, the straight bone down to the hoof"""
    (a, d), rk, rc = r
    a, d, rk, rc = a * o.get("ha", 1), d * o.get("hd", 1), rk * o.get("rk", 1), rc * o.get("rc", 1)
    h, k, c = A(hip), A(knee), A(hock)
    top = A(k[0], h[1] + .10 * d, h[2] + o.get("hup", .66) * d)
    out, e = o["hout"] - abs(top[0]), step(.72)
    up = limb(top, k, [(0, .08, a * .8, out - 3 * e, d * .62, d * .66), (.08, .66, a, out - e, d * .84, d * .92), (.66, 1.12, 1.2 * rk, max(1.3 * rk, .6 * (out - e)), 1.36 * rk, 1.5 * rk)],
              [(.05, .70, out, d * .76, d * .82), (.76, 1.04, max(1.3 * rk, .6 * (out - e)) + e, 1.05 * rk, 1.1 * rk)], rc=2.2)
    w, l, t = size
    z0 = foot[2] if len(foot) > 2 else 0
    fet = A(foot[0], foot[1] + .16 * l, z0 + t * .80)
    low = [limb(k, c, [(0, .40, 1.1 * rk, 1.18 * rk, 1.2 * rk, 1.26 * rk), (.40, .76, 1.0 * rk, 1.06 * rk, 1.0 * rk, 1.08 * rk), (.76, 1.14, 1.2 * rc, 1.26 * rc, 1.2 * rc, 1.3 * rc)], [(.10, .62, 1.18 * rk + e, .85 * rk, .85 * rk)], .70, .22, 1.5),
           cannon(c, fet, rc, o, size)]
    return up, low


def cannon(c, fet, rc, o, size):
    g = o.get("groove", 0) and step(.42)
    fx, fy = (min(1.40 * rc, q * .5 * o.get("hoof", 1) * k) for q, k in zip(size, (.90, .80)))
    return limb(c, fet, [(0, .26, 1.18 * rc, 1.24 * rc, 1.18 * rc, 1.44 * rc), (.26, .76, 1.06 * rc, 1.12 * rc, 1.08 * rc, 1.12 * rc), (.76, 1.06, fx, fx, fy, fy)], (), .70, .30, 1.3, (.30, .74, g) if g else None)


def horse_hind(tag, hip, mid, hock, foot, r, size, o):
    """as hind(), but thigh and shank are one part and the lower leg turns at the hock"""
    (a, d), rk, rc = r
    a, d, rk, rc = a * o.get("ha", 1), d * o.get("hd", 1), rk * o.get("rk", 1), rc * o.get("rc", 1)
    h, m, k = A(hip), A(mid), A(hock)
    top = A(m[0], h[1] + .10 * d, h[2] + o.get("hup", .62) * d)
    out, e = o["hout"] - abs(top[0]), step(.72)
    mw = min(1.35 * rk, out - 2.4 * e)
    up = [limb(top, m, [(0, .08, a * .8, out - 3 * e, d * .62, d * .66), (.08, .72, a, out - e, d * .84, d * .92), (.72, 1.14, 1.3 * rk, mw, 1.5 * rk, 1.7 * rk)], [(.05, .74, out, d * .76, d * .82)], rc=2.2),
          limb(m, k, [(0, .44, 1.2 * rk, mw, 1.36 * rk, 1.42 * rk), (.44, .78, 1.02 * rk, 1.08 * rk, 1.1 * rk, 1.1 * rk), (.78, 1.08, .92 * rk, .96 * rk, .96 * rk, 1.0 * rk)], [(.06, .52, mw + e, .95 * rk, .95 * rk)], .70, .26, 1.5)]
    w, l, t = size
    fet = A(foot[0], foot[1] + .16 * l, t * .80)
    return up, [cannon(k, fet, rc, o, (2 * w, 2 * l))]


def horse_fore(tag, hip, mid, knee, foot, r, size, o):
    """shoulder, elbow, forearm to the knee; the lower leg turns at the knee"""
    (a, d), rk, rc = r
    a, d, rk, rc = a * o.get("a", 1), d * o.get("d", 1), rk * o.get("rk", 1), rc * o.get("rc", 1)
    h, m, k = A(hip), A(mid), A(knee)
    top = A(m[0], h[1] + o.get("back", .10) * d, h[2] + o.get("up", .85) * d)
    out, e = o["out"] - abs(top[0]), step(.72)
    f = min(1.28 * rk, out - 2.4 * e)
    up = [limb(top, m, [(0, .10, a * .8, out - 3 * e, d * .66, d * .60), (.10, .80, a, out - e, d * .86, d * .82), (.80, 1.10, 1.2 * rk, f, 1.4 * rk, 1.4 * rk)], [(.05, .78, out, d * .76, d * .70)], rc=2.0),
          limb(m, k, [(0, .50, 1.16 * rk, f, 1.28 * rk, 1.28 * rk), (.50, 1.06, 1.0 * rk, min(f, 1.06 * rk), 1.06 * rk, 1.06 * rk)], [(.0, .62, f + e, .9 * rk, .9 * rk)], .70, .24, 1.4)]
    w, l, t = size
    top2 = A(foot[0], foot[1] + .14 * l, t * .80)
    g = o.get("groove", 0) and step(.42)
    if o.get("calm"):
        up = [limb(top, m, [(0, 1.10, a, out, d * .80, d * .76)], rc=1.2), limb(m, k, [(0, 1.06, 1.06 * rk, f, 1.14 * rk, 1.14 * rk)], (), .70, .24, 1.2)]
    low = limb(k, top2, [(0, .22, 1.08 * rk, 1.12 * rk, 1.16 * rk, 1.10 * rk), (.22, .74, 1.10 * rc, 1.16 * rc, 1.16 * rc, 1.16 * rc), (.74, 1.06, min(1.40 * rc, w * .9), min(1.40 * rc, w * .9), min(1.40 * rc, l * .8), min(1.40 * rc, l * .8))], (), .70, .16, 1.3, (.28, .72, g) if g else None)
    return up, [low]


def post(tag, hip, knee, foot, r, o):
    """the leg of an elephant or a rhino: a broad upper leg with its plate, a straight column, a round foot with its nails (pad). -> its two parts"""
    s = 1 if tag[1] == "L" else -1
    h, k, f = A(hip), A(knee), A(foot[0], foot[1], o.get("lift", 0) if len(foot) < 3 else foot[2])
    side = o["out"] if tag[0] == "F" else o["hout"]
    r = r * o.get("r", 1.0)
    out, e = side - abs(k[0]), step(.72)
    top = A(k[0], h[1] + .10 * r, h[2] + r * o.get("up", 1.0))
    up = limb(top, k, [(0, .12, r * .9, out - 3 * e, r * 1.0, r * .95), (.12, .70, r * 1.05, out - e, r * 1.30, r * 1.25), (.70, 1.14, r * .98, min(r * 1.05, out - 2 * e), r * 1.10, r * 1.08)], [(.06, .66, out, r * 1.12, r * 1.08), (.74, 1.06, min(r * 1.05, out - 2 * e) + e, r * .84, r * .84)], rc=2.6)
    w, l, t = r * 2.36, r * 2.56, o.get("sole", .46)
    low = limb(k, f + A(0, 0, t * .7), [(0, .30, r * .92, r * .98, r * 1.02, r * 1.0), (.30, .80, r * .86, r * .92, r * .94, r * .92), (.80, 1.06, r * .98, r * 1.04, r * 1.04, r * 1.02)], (), .72, r * .30, 2.4)
    foot_ = pad(f[0], f[1], w, l, t, o.get("toes", 3), 4 * s, nail="nail")
    for q in (foot_, *foot_.nails):
        q.o[2] = f[2]
    return [up], [low, foot_, *foot_.nails]


# ------------------------------------------------------------------------------------------------ hair and horns: hard wedges in layers, as the wolf's and the lion's (_manes.py)

def own():
    """the recipe that is being built"""
    return sys.modules["__main__"]


def add(a, part, *pieces):
    """pieces of _voxel.py into a part, before the creature is brought to its size"""
    faces = []
    for q in pieces:
        V, C = A(q["V"]), A(q["C"])
        for f in q["F"]:
            for i in range(1, len(f) - 1):
                t = [f[0], f[i], f[i + 1]]
                faces.append(([tuple(v) for v in V[t]], C[t], [(ST.ROUND * bool(q.get("smooth")), 0.0)] * 3))
    a.into(part, faces)


class Hair:
    """locks of one creature; seed = its own chance"""
    def __init__(self, seed, light=1.0):
        self.r, self.got, self.light = np.random.default_rng(seed), [], light

    def lock(self, p, u, wide, tones, light=1.0, high=.20, thick=.12):
        """p = the way of its middle, u = where it looks, tones = its colours from root to tip"""
        r = self.r
        p, u = A(p), A(u)
        u = np.tile(unit(u), (len(p), 1)) if u.ndim == 1 else unit(u)
        n = u[len(u) // 2]
        light = light * self.light * r.uniform(.93, 1.08) * (.88 + .12 * n[2])
        pale = np.clip((A(tones)[-1].mean() - 160) / 60, 0, 1)  # the grooves of white hair stay light
        self.got.append(blade(p, wide, u, np.clip(A(tones) * light, 0, 255), thick, .28 if r.random() < .7 else .72, high, r.uniform(.35, 1) * (1 if r.random() < .75 else -1), (1.0, .74 + .12 * pale, .42 + .22 * pale), (.74 + .10 * pale, 1.0, 1.05)))

    def crest(self, line, n, tall, back, wide, tones, rows=(0, -.24, .24), lean=1.0):
        """it stands on a ridge and streams back. line = the ridge from its front to its back; tall, back = (front, middle, end): how high its locks stand and how far they reach back"""
        r, t, L = self.r, np.linspace(0, 1, 6), curve(A(line), 41)
        for i in range(n):
            q = i / max(n - 1, 1)
            for x in rows if len(rows) == 1 else rows[:1] if i % 2 == 0 else rows[1:]:
                k = int(q * 40)
                o, d = L[k], unit(L[min(40, k + 2)] - L[max(0, k - 2)])
                up = unit(np.cross((1.0, 0, 0), d))
                up = up if up[2] > 0 else -up
                h, b = (np.interp(q, (0, .45, 1), w) * r.uniform(.90, 1.12) * (1 if x == 0 else .86) for w in (tall, back))
                p = o - up * .10 + A(x * .7, 0, 0) + np.outer(b * t ** 1.45, d) + np.outer(h * np.sin(np.pi / 2 * t ** .85), up) + np.outer(t, A(x * lean + r.normal() * .05, 0, 0))
                u = np.cross(np.tile((1.0, 0, 0), (6, 1)), np.gradient(p, axis=0))
                u = np.where((u @ up)[:, None] < 0, -u, u) + A(x * 3.0, 0, 0)
                self.lock(p, u, wide * r.uniform(.92, 1.10) * (1 if x == 0 else .9), tones, 1.03 if x == 0 else .95, .20, .13)

    def fall(self, line, radii, side, rounds, tones, drop_=(0, .35, -1.0)):
        """a mane that parts on the crest of a neck and falls down one side. line = the middle of the neck from the withers to the poll, radii = (half width, half depth to the crest) along it;
        rounds = [(from, to, how many, how far down it starts, length, half width of a lock, how far it stands off)], in shares of the line"""
        r, L = self.r, curve(A(line), 41)
        R = [np.interp(np.arange(41), np.linspace(0, 40, len(radii)), [q[k] for q in radii]) for k in (0, 1)]
        for j, (t0, t1, n, a0, long, wide, off) in enumerate(rounds):
            for i in range(n):
                k = int(np.clip((t0 + (t1 - t0) * (i + .5 * (j % 2)) / max(n - 1, 1)) * 40, 0, 40))
                d = unit(L[min(40, k + 2)] - L[max(0, k - 2)])
                back = unit(A(0, d[2], -d[1]))
                back = back if back[1] > 0 else -back
                w, c = R[0][k] + off, R[1][k] + off
                at = lambda g: L[k] + back * c * np.cos(np.radians(g)) + A(side * w * np.sin(np.radians(g)), 0, 0)              # noqa: E731, B023
                S, way = long * r.choice((.80, 1, 1, 1.18)) * r.uniform(.92, 1.08), unit(A(side * r.uniform(.0, .10), drop_[1] + r.normal() * .06, drop_[2]))
                p = [at(a0 - 10), at(a0 + 26), at(a0 + 58), at(a0 + 84)]
                p += [p[-1] + way * S * q + A(side * .06 * np.sin(3 * q), 0, 0) for q in (.32, .66, 1.0)]
                u = [back + A(side * .2, 0, 0), back + A(side * .6, 0, 0), back * .5 + A(side, 0, 0)] + [A(side, 0, .12)] * 4
                self.lock(p, u, wide * r.uniform(.9, 1.12), tones, 1.0 - .07 * (len(rounds) - 1 - j) / max(len(rounds) - 1, 1), .20, .13)

    def skirt(self, y, z, rx, ry, n, long, wide, tones, out=.16, power=2.6, bare=None, flow=(0, 0), top=.10, tilt=0.0, half=180):
        """a round of locks that hang down from an oval (its middle y, its height z, half its width, half its length); bare(angle, y) = where there are none, 0 degrees = the front; flow = where their tips go
        besides down; tilt = how much higher it lies behind than in front"""
        r = self.r
        for i in range(n):
            g = np.radians(-half + 2 * half * (i + .5) / n) + r.normal() * .06
            sn, cs = np.sin(g), np.cos(g)
            if bare and bare((np.degrees(g) + 180) % 360 - 180, y - ry * np.sign(cs) * abs(cs) ** (2 / power)):
                continue
            q = A(rx * np.sign(sn) * abs(sn) ** (2 / power), y - ry * np.sign(cs) * abs(cs) ** (2 / power), z - tilt * cs)
            d = unit(A(np.sign(sn) * abs(sn) ** (2 - 2 / power) / rx, -np.sign(cs) * abs(cs) ** (2 - 2 / power) / ry, 0))
            S = long * r.choice((.82, 1, 1, 1.16)) * r.uniform(.92, 1.08)
            o = out * r.uniform(.5, 1.5)
            p = [q - d * .10 + A(0, 0, top), q + d * (o * .7) - A(0, 0, .16 * S), q + d * o - A(0, 0, .42 * S), q + d * o * .9 - A(0, 0, .72 * S), q + d * o * .45 - A(0, 0, S)]
            f = np.linspace(0, 1, 5)[:, None] ** 1.5 * A(flow[0] * np.sign(sn), flow[1], 0) * S
            roll = np.radians(r.normal() * 9)
            u = unit(d * np.cos(roll) + np.cross(A(0, 0, -1.0), d) * np.sin(roll))
            self.lock(A(p) + f, [u + A(0, 0, .5), u, u, u, u], wide * r.uniform(.88, 1.14), tones, 1.0, .20, .13)

    def pelt(self, a, z, r0, r1, rows, n, long, wide, tones, fall=.6, bare=None, lift=.14):
        """fur on a limb from a to z: rows = shares of its length where a round of locks begins; fall = how much they hang down instead of lying along the limb"""
        r, a, z = self.r, A(a), A(z)
        d = unit(z - a)
        x = unit(np.cross(d, (0, 1.0, 0)) if abs(d[1]) < .9 else np.cross(d, (1.0, 0, 0)))
        y = np.cross(d, x)
        for j, q in enumerate(rows):
            R = r0 + (r1 - r0) * q
            for i in range(n):
                g = 2 * np.pi * (i + .5 * (j % 2)) / n + r.normal() * .08
                o = x * np.cos(g) + y * np.sin(g)
                if bare and bare(o):
                    continue
                S = long * r.choice((.84, 1, 1, 1.16)) * r.uniform(.92, 1.08)
                way = unit(d * (1 - fall) + A(0, .06, -1) * fall)
                c = a + (z - a) * q
                t = np.linspace(0, 1, 5)[:, None]
                p = c + o * (R * .86 + lift * np.sin(np.pi * np.clip(t * .9, 0, 1)) + .04) + way * S * t
                self.lock(p, o + A(0, 0, .15), wide * r.uniform(.9, 1.12), tones, 1.0, .20, .12)

    def tuft(self, root, way, up, n, long, wide, tones, spread=.5, bend=.3):
        """a few locks out of one place: a forelock, a beard. way = where they go, up = which side they show, bend = how far they fall towards -up at their tips"""
        way, up = unit(way), unit(up)
        side, r = np.cross(way, up), self.r
        for i in range(n):
            q = 0 if n == 1 else -1 + 2 * i / (n - 1)
            S = long * (1 - .28 * abs(q)) * r.uniform(.9, 1.1)
            t = np.linspace(0, 1, 5)[:, None]
            p = A(root) + side * q * wide * n * .42 * (1 + 0 * t) + side * q * spread * S * t ** 1.3 + way * S * t + up * (.10 * np.sin(np.pi * t) - bend * t ** 2) * S
            self.lock(p, up + side * q * .5, wide * r.uniform(.9, 1.1), tones, 1.0, .20, .10)

    def brush(self, line, core, rounds, tone, flat=1.0, full=(1.0, 1.0, 1.0)):
        """full = how much longer, further out and broader than told its locks are. A tail of wedges in rounds along its line. core = half widths of the body under it; rounds = [(share of the line, how many, length, how far they stand out, half width, tones)]"""
        r, L = self.r, curve(A(line), 41)
        self.got.append(tube([tuple(q) for q in L[::8]], core, [A(tone)] * 6, n=8, m=11))
        for at, n, *q, tones in rounds:
            long, out, wide = A(q) * full
            c = int(at * 40)
            way = unit(L[min(40, c + 6)] - L[min(c, 34)])
            side = unit(np.cross(way, (0, 0, 1.0))) if abs(way[2]) < .95 else A(1.0, 0, 0)
            top = np.cross(side, way)
            for i in range(n):
                g = 2 * np.pi * i / n + at * 9
                d, S = side * np.cos(g) * flat + top * np.sin(g), long * r.uniform(.86, 1.14)
                f = np.linspace(0, 1, 5)
                run = [L[c] + (L[min(40, c + int(16 * v))] - L[c]) * .7 + way * S * v * .55 for v in f]
                p = A(run) + d * (.05 + out * (.62 * np.sin(np.pi * np.clip(f * .8, 0, 1)) ** .8 + .75 * f ** 1.6))[:, None]
                self.lock(p, d, wide * r.uniform(.9, 1.1), tones, 1.0, .20, .08)


def hooves(x, y, w, l, h, tone, z=0.0, yaw=0.0):
    """the two halves of a cloven hoof as pieces for add()"""
    out, R = [], turn(z=yaw)
    for s in (1, -1):
        a, c = w * .485, .16
        ring = lambda q, long, back, u: [R @ A(s * (w * .515) * q + a * q * i, back + l * long * j, u) + A(x, y, z) for i, j in ((-1, -1 + c), (-1 + c, -1), (1 - c, -1), (1, -1 + c), (1, 1 - c * .5), (1 - c * .5, 1), (-1 + c * .5, 1), (-1, 1 - c * .5))]        # noqa: E731, B023
        q = sheet([ring(1.0, 1.0, 0, 0), ring(1.0, .985, .010, h * .16), ring(.86, .80, .13 * l, h * .96), ring(.70, .62, .15 * l, h)], [[A(tone) * k] * 8 for k in (.80, .92, 1.08, 1.12)], False)
        out.append(q)
    return out


def crumb(a, part, at):
    """a light whose drawing went over to a hovering part keeps a surface, inside the body"""
    q = A(at) + A([(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]) * .03
    a.into(part, [([tuple(q[i]) for i in f], np.tile(A(a.parts[part].glow if a.parts[part].glow is not None else (255, 255, 255)), (3, 1)), [(0.0, 0.0)] * 3) for f in ((0, 1, 2), (0, 3, 1), (0, 2, 3), (1, 3, 2))])


def feathers(h, c, r, n, long, wide, tones, half=130, flare=.22):
    """the long hair behind a fetlock that falls over the hoof: h = its Hair, c = the fetlock, half = how far round it reaches from behind"""
    c = A(c)
    for i in range(n):
        g = np.radians(-half + 2 * half * i / (n - 1))
        d, S = A(np.sin(g), np.cos(g), 0), long * h.r.uniform(.86, 1.12) * (.84 + .16 * np.cos(g))
        p = [c + d * r * .8 + A(0, 0, .10), c + d * (r + .10) - A(0, 0, .30 * S), c + d * (r + .10 + flare * .55) - A(0, 0, .66 * S), c + d * (r + .06 + flare) - A(0, 0, S)]
        h.lock(p, [d + A(0, 0, .5), d, d, d], wide * h.r.uniform(.9, 1.1), tones, 1.0, .20, .07)


def seat(a, part, lo, hi, out, on=None, gap=.015, level=.85, turn_=True, slope=False):
    """slope = it leans as the skin under it does (or by this much, outwards on its way down); else it stands across `out`. What is worn (all hard pieces of a part with their middle in the box, with their lights) comes to lie on the skin of the parts `on`: it is made parallel to the skin (turn_) and moved
    along `out` until its back touches"""
    import _fit
    from mathutils import Vector
    ids = {n: a.pick(n, lo, hi) for n in (part, part + "Glow", part + "Face") if n in a.parts}
    assert ids.get(part), "nothing to seat in " + part
    V = _fit.verts(a, part, ids[part])
    out = unit(out)
    x = unit(np.cross(out, (0, 0, 1.0) if abs(out[2]) < .9 else (0, 1.0, 0)))
    y, c = np.cross(out, x), (V.min(0) + V.max(0)) / 2
    q = V - c
    S, T, W = q @ x, q @ y, q @ out
    tree = _fit.tree(a, on or [part])
    hit = []
    for u in np.linspace(.12, .88, 9) * np.ptp(S) + S.min():
        for v in np.linspace(.12, .88, 9) * np.ptp(T) + T.min():
            h = tree.ray_cast(Vector(c + x * u + y * v + out * 1.5), Vector(-out), 3.2)[0]
            if h is not None:
                hit.append((u, v, (A(tuple(h)) - c) @ out))
    assert len(hit) > 8, "%s hangs beside its creature: %d" % (part, len(hit))
    hit, lean = A(hit), np.zeros(3)
    if slope is not True:
        lean[2] = slope
    else:
        near = hit[hit[:, 2] > hit[:, 2].max() - .6]
        lean = np.linalg.lstsq(np.stack([np.ones(len(near)), near[:, 0], near[:, 1]], 1), near[:, 2], rcond=None)[0]
        lean[1:] = np.clip(lean[1:], -.6, .6)
    base = np.quantile(hit[:, 2] - lean[1] * hit[:, 0] - lean[2] * hit[:, 1], level)
    big = [i for g in a.pieces(part) if len(g[0]) >= 80 and set(g[0]) <= set(ids[part]) for i in g[0]] or ids[part]
    q = _fit.verts(a, part, big) - c
    k = np.linalg.lstsq(np.stack([np.ones(len(q)), q @ x, q @ y], 1), q @ out, rcond=None)[0] if turn_ else np.zeros(3)
    low = (W - k[1] * S - k[2] * T).min()
    for n, g in ids.items():
        p = a.parts[n]
        for i in sorted({i for j in g for i in p.faces[j]}):
            w = A(tuple(p.verts[i])) - c
            p.verts[i] = Vector(c + w + out * (base + gap - low + (lean[1] - k[1]) * (w @ x) + (lean[2] - k[2]) * (w @ y)))


def plug(a, tone):
    """the two halves of the lip leave a small hole between them in the middle of a smooth muzzle: found from the front, closed with a peg"""
    import _fit
    from mathutils import Vector
    t, zs = _fit.tree(a, ["Head"]), np.arange(.8, 6, .03)
    y = A([(lambda q: 9.0 if q is None else q.y)(t.ray_cast(Vector((.06, -20, z)), Vector((0, 1, 0)), 40)[0]) for z in zs])
    deep = A([y[i] - max(y[max(0, i - 6):i].min(initial=9), y[i + 1:i + 7].min(initial=9)) for i in range(len(y))])       # how far it lies behind what is close above and below
    k = int(deep.argmax())
    assert deep[k] > .08, "no hole in this muzzle"
    lo = hi = k
    while deep[lo - 1] > .5 * deep[k]:
        lo -= 1
    while deep[hi + 1] > .5 * deep[k]:
        hi += 1
    front = max(y[lo - 6:lo].min(), y[hi + 1:hi + 7].min())
    r = (zs[hi] - zs[lo]) / 2 + .07
    add(a, "Head", tube([(0, front + .30, (zs[lo] + zs[hi]) / 2), (0, front + .01, (zs[lo] + zs[hi]) / 2)], [r, r], [ST.full(ST.flat(tone))] * 2, up=(0, 0, 1), n=8, m=2))


def pad(x, y, w, l, h, toes=2, yaw=0.0, k=.72, nail=None):
    """a broad foot: a base, a step on it, toes of two layers that are parted down to the ground"""
    b = Block((x, y, 0), turn(z=yaw), step(k))
    b.box((-w * .5, w * .5), (-l * .20, l * .5), (0, h * .80), step(k)).box((-w * .40, w * .40), (-l * .12, l * .42), (h * .7, h), step(k))
    e, nails = w / toes, []
    for i in range(toes):
        c = -w * .5 + e * (i + .5)
        out = .10 * l * (abs(c) / (w * .5)) ** 2
        b.box((c - e * .43, c + e * .43), (-l * .50 + out, 0), (0, h * .62)).box((c - e * .43, c + e * .43), (-l * .38 + out, 0), (0, h * .80))
        if nail:                                            # two layers of a pale nail before every toe, a small block of its own
            y0 = -l * .50 + out
            q = Block(b.at((c, y0, 0)), b.R, step(.36))
            q.box((-e * .34, e * .34), (-step(.50), step(.8)), (0, h * .56), .02, nail).box((-e * .26, e * .26), (-step(.86), step(.4)), (0, h * .42), .02, nail)
            nails.append(q)
    b.toes = [b.at((-w * .5 + e * (i + .5), -l * .50 + .10 * l * (abs(-w * .5 + e * (i + .5)) / (w * .5)) ** 2, 0)) for i in range(toes)]
    b.nails = nails
    return b


def claws(a, tag, long, wide, high, colour, bend=.30):
    """one smooth claw before every toe of a pad()"""
    b = next(q for q in CARVED["Shin" + tag]() if hasattr(q, "toes"))
    d = b.R @ A(0, -1, 0)
    add(a, "Shin" + tag, *[drop(p - d * .10 + A(0, 0, high), p + d * long + A(0, 0, .02), wide, wide, (0, 0, 1), colour, bend, 6, 8, 1.12) for p in b.toes])


def cuff(a, tag, share, wide, cols, old=None, thick=.06, rim=.05, studs=0):
    """a ring round the lower leg as it was carved, across its bone; old = the box of the recipe's own that it replaces"""
    part = "Shin" + tag
    if old is not False:
        for n in (part, part + "Glow"):
            if n in a.parts:
                a.out(n, [j for g in a.pieces(n) for j in g[0]] if old is None else a.pick(n, *old))
    i = next((k for k, q in enumerate(CARVED[part]()) if hasattr(q, "toes")), 0) - 1
    b = CARVED[part]()[i]
    L = [q for q in b.ops if q[0] == "slab"][0][1]
    y = L[0, 0] + (L[-1, 0] - L[0, 0]) * share
    g = ST.grids(CLAY[0], part)[i]
    q, at = strap(g.corners(), b.at((0, y, 0)), b.R[:, 1], wide, cols, thick, rim)
    a.b.put(part, q, studs=False)
    import _fine as X
    for i in range(studs):
        p, out = at(b.R @ A(np.sin(2 * np.pi * (i + .5) / studs), 0, np.cos(2 * np.pi * (i + .5) / studs)))
        a.b.put(part, X.stud(p, out, .07, "gold", 5), studs=False)
    return at


def horn(line, r0, r1, colours, ribs=0, m=24, n=10, up=(0, 0, 1), bend=1.2, depth=.10):
    """a horn round its line, from r0 at its root to a point r1; ribs = how many rings of growth it has"""
    P, t = curve(A(line), m), np.linspace(0, 1, m)
    colours = [ST.full(q) for q in colours]
    r = r1 + (r0 - r1) * (1 - t ** bend)
    c = np.stack([np.interp(t, np.linspace(0, 1, len(colours)), q) for q in A(colours).T], 1)
    if ribs:                                                # each ring swells and falls back to the next, up to four fifths of the way
        f = (t * ribs) % 1
        r, c = r * (1 + depth * (1 - f) * (t < .82)), c * (1.06 - .22 * (f > .72) * (t < .82))[:, None]
    return tube([tuple(q) for q in P], list(r), list(np.clip(c, 0, 255)), up=up, n=n, m=m)


def ropes(line, r0, r1, at, w, colour, bend=1.2, turns=3, m=24):
    """turns of rope round horn(line, r0, r1) at these shares of it, tight on it"""
    P, t = curve(A(line), m), np.linspace(0, 1, m)
    d, out = unit(np.gradient(P, axis=0)), []
    for q in at:
        for i in range(turns):
            s = q + (i - (turns - 1) / 2) * w * 1.75 / np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
            c, n = A([np.interp(s, t, P[:, k]) for k in range(3)]), unit(A([np.interp(s, t, d[:, k]) for k in range(3)]))
            r = r1 + (r0 - r1) * (1 - s ** bend) + w * .45
            x = unit(np.cross(n, (0, 0, 1.0)))
            y = np.cross(n, x)
            g = np.linspace(0, 2 * np.pi, 13)
            out.append(tube([tuple(c + (x * np.cos(e) + y * np.sin(e)) * r) for e in g], [w] * 13, [A(colour) * (1.0 if i % 2 else .86)] * 13, up=n, n=6, m=13))
    return out


def thread(line, r0, r1, side, a=.10, z=.80, w=.05, bend=1.2, m=24, colour=(255, 255, 255)):
    """a line of light on that side of horn(line, r0, r1)"""
    P, t = curve(A(line), m), np.linspace(0, 1, m)
    d = unit(np.gradient(P, axis=0))
    n = unit(A(side) - d * (d @ A(side))[:, None])
    r = r1 + (r0 - r1) * (1 - t ** bend)
    q = (P + n * (r * 1.02)[:, None])[(t >= a) & (t <= z)]
    k = len(q)
    return tube([tuple(p) for p in q], [w * min(1, .25 + 2.2 * min(i, k - 1 - i) / k * 2) for i in range(k)], [A(colour)] * k, up=side, n=6, m=k)


def strap(pts, o, way, wide, cols, thick=.06, rim=.05, gap=.015):
    """a strap round the places pts (part names: the skin that was carved here) where a cut at o across `way` meets them; it touches the skin all round. cols = (cloth, rim, light of the rim).
    -> (skin for b.put, at(direction) = (a place on it, the way out))"""
    import _fine as X
    from _fit import hull2
    if isinstance(pts, str):
        pts = np.vstack([g.corners() for n in pts.split() for g in ST.grids(CLAY[0], n)])
    w, o = unit(way), A(o)
    x = unit(np.cross(w, (1.0, 0, 0) if abs(w[0]) < .8 else (0, 1.0, 0)))
    y = np.cross(w, x)
    q = pts - o
    q = q[np.abs(q @ w) < wide / 2 + .02] @ np.stack([x, y], 1)
    t = np.arange(12) * np.pi / 6
    ring = lambda g: hull2((q[:, None] + (gap + g) * np.stack([np.cos(t), np.sin(t)], 1)[None]).reshape(-1, 2))                       # noqa: E731
    base = ring(0)
    c = (base.min(0) + base.max(0)) / 2
    keep = [base[0]]                                        # corners that nearly touch become one
    for p in base[1:]:
        if np.linalg.norm(p - keep[-1]) > .045 * np.ptp(base):
            keep.append(p)
    base = A(keep)
    e = np.roll(base, -1, 0) - base
    n = np.stack([e[:, 1], -e[:, 0]], 1) / np.linalg.norm(e, axis=1)[:, None]
    lost = max(0.0, max(((q - p) @ m).max() for p, m in zip(base, n)))                                           # what the lost corners cut off comes back all round
    m = unit(n + np.roll(n, 1, 0))
    m = m / np.maximum((m * n).sum(1), .5)[:, None]
    row = lambda t_, g: [o + x * p[0] + y * p[1] + w * t_ * wide / 2 for p in base + m * (g + lost)]              # noqa: E731
    k = 1 - 2 * rim / wide * 1.4
    prof = ((-1, -.05), (-1, thick + rim), (-k, thick + rim), (-k, thick), (k, thick), (k, thick + rim), (1, thick + rim), (1, -.05))

    def at(d):
        g = A((A(d) @ x, A(d) @ y))
        g = g / np.linalg.norm(g)
        far = min((n_ @ (p - c)) / (n_ @ g) for p, n_ in zip(base, n) if n_ @ g > 1e-6) + thick + lost
        return o + x * (c + g * far)[0] + y * (c + g * far)[1], x * g[0] + y * g[1]
    return X.rings([row(*q_) for q_ in prof], [cols[1], cols[2], cols[1], cols[0], cols[1], cols[2], cols[1], cols[1]], loop=True), at


def box_of(a, part, ids):
    p = a.parts[part]
    V = A([tuple(p.verts[i]) for j in ids for i in p.faces[j]])
    return V.min(0), V.max(0)


def constellation(a, name, x, at, pts, links, size=.19, line=.034, gold=(240, 178, 58), light=None, off="BodyGlow", box=None, parent="Body"):
    """the sign of a constellation was laid over the steps of a flank and broke there: it hovers beside it, one flat drawing at the distance x from the middle. at = (y, z) of its middle,
    pts = (y, z, how large) of its stars, links = which of them a line joins; box = where the old one lay in the part `off`"""
    from _kit import star
    s = 1 if x > 0 else -1
    if box:
        a.out(off, a.pick(off, *box))
    a.make(name, parent, "float")
    if name + "Glow" not in a.parts:
        a.b.part(name + "Glow", name, "glow", "glow", (0, 0, 0), light or a.parts[off].glow)
    P = [A(x, at[0] + y, at[1] + z) for y, z, _ in pts]
    c = light or a.parts[off].glow
    add(a, name + "Glow", *[star(p + A(s * .05, 0, 0), (s, 0, 0), (0, 0, 1), size * k, .055, c, 4, .34) for p, (_, _, k) in zip(P, pts)],
        *[tube([P[i], (P[i] + P[j]) / 2, P[j]], [line] * 3, [A(c)] * 3, up=(1, 0, 0), n=4, m=2) for i, j in links])
    add(a, name, *[star(p - A(s * .04, 0, 0), (s, 0, 0), (0, 0, 1), size * k * 1.32, .05, gold, 4, .40) for p, (_, _, k) in zip(P, pts)])


# ------------------------------------------------------------------------------------------------ into _step.py

def _grid(self, part, b, runs):
    """a Block that answers as a Grid of _step.py does. What it is coloured with: the skin of the recipe that lies nearest; a tone named in TONES is laid as it is"""
    full, lo, names = b.cells()
    g = object.__new__(ST.Grid)
    g.solid, g.lo, g.h, g.R, g.o = full > 0, lo * b.k, b.h * b.k, b.R, b.o.copy()
    g.own, g.even, g.runs = np.full(full.shape, -1), False, []
    g.fake = [(i, dict(part=part, rings=[A([(0, 0, -90), (1, 0, -90), (1, 1, -90)]), A([(0, 0, -91), (1, 0, -91), (1, 1, -91)])], tones=[TONES[n]], solid=True, k=0)) for i, n in enumerate(names) if n in TONES]
    g.full_ = full
    return g


def _patch():
    if ST.HOW.get("bald") and not ST.HOW.get("carved"):     # the clean forms of the recipe under the paint of _bare.py, not the trunk and legs of steps
        for d in (SHAPE, LEGS):
            d.pop(PID, None)
    import _fit
    import _hoofs as H
    _fit.KEEP[PID] = (*_fit.KEEP.get(PID, ()), *KEEP.get(PID, ()))
    was = ST.grids

    def grids(self, part):
        old = was(self, part)
        fn = CARVED.get(part) or SHAPE.get(PID, {}).get(part)
        CLAY[0] = self
        if not fn or not old:
            return old
        store = self.__dict__.setdefault("carved_", {})
        if part not in store:
            store[part] = [_grid(self, part, b, ()) for b in fn()]
        runs = [r for g in old for r in g.runs]
        for g in store[part]:
            if len(g.runs) != len(runs) + len(g.fake):
                g.runs = runs + [dict(m=m) for _, m in g.fake]
                for j, (i, _) in enumerate(g.fake):
                    g.own[g.full_ == i] = len(runs) + j
        return store[part]
    ST.grids = grids
    full, eye_blocks = ST.full, ST.eye_blocks

    def smooth_eyes(e, *a, **k):
        n = len(ST.EYES_OF(e.clay).forms)
        eye_blocks(e, *a, **k)
        for m in ST.EYES_OF(e.clay).forms[n:]:
            m["kind"], m["facet"] = "thin", True
    if PID in SMOOTH_EYES:
        ST.eye_blocks = smooth_eyes

    def full_(c):
        got = full(c)
        c = A(c)
        if PID in WHITE and c.ndim == 1 and c[2] >= c[0] and c.max() > 205 and np.ptp(c) < .20 * c.max():
            return c * min(1, 236 / c.max())
        return got
    ST.full = full_
    flat = ST.flat

    def flat_(tone):
        """the steps of a white coat were a dull lilac beside the head"""
        c = A(flat(tone))
        return c * .45 + A(250, 251, 255) * .55 if PID in WHITE and np.ptp(c) < .25 * c.max() else c
    ST.flat = flat_
    if OWN.get(PID, {}).get("plain", 1):                    # the small bars of a cat's cheek crumble on a slanting head
        ST.features = lambda q, e: None

    def legs(name, makers):
        old = getattr(H, name)

        def call(clay, tag, *a, **k):
            o = LEGS.get(PID)
            n = len(clay.forms)
            got = old(clay, tag, *a, **k)
            if o is not None:
                hip, mid, low, foot, r, _, _, _, size = a[:9]
                o = {**o, **o.get(tag[0], {})}
                up, down = makers[tag[0] == "H"](tag, hip, mid, low, foot, r, size or (1.3 * r[2], 1.3 * r[2], .34), o)
                if "pad" in o:
                    w, l, h, n = o["pad"]
                    down.append(pad(foot[0], foot[1], w, l, h, n, o.get("yaw", 4) * (1 if tag[1] == "L" else -1)))
                if "paint" in o:
                    o["paint"](tag, up if isinstance(up, list) else [up], down)
                CARVED["Leg" + tag] = lambda: up if isinstance(up, list) else [up]
                CARVED["Shin" + tag] = lambda: down
                for m in clay.forms[n:]:                    # the small muscles lie in the plates now
                    if m["part"] in ("Leg" + tag, "Shin" + tag) and ST.kind(m) != "block" and not m.get("hoof") and not m.get("soft"):
                        m["kind"] = "gone"
            return got
        setattr(H, name, call)
    import _heavy as V
    pillar = V.pillar

    def column(clay, tag, hip, knee, foot, r, tones, nail, *a, **k):
        o = LEGS.get(PID)
        n, m = len(clay.all), len(clay.forms)
        got = pillar(clay, tag, hip, knee, foot, r, tones, nail, *a, **k)
        if o is not None:
            TONES["nail"] = nail
            up, down = post(tag, hip, knee, (*foot[:2], k.get("lift", 0)), r, o)
            CARVED["Leg" + tag], CARVED["Shin" + tag] = lambda: up, lambda: down
            del clay.all[n:]
            for q in clay.forms[m:]:
                if ST.kind(q) != "block":
                    q["kind"] = "gone"
        return got
    V.pillar = column
    trotter = V.trotter

    def runner(clay, tag, hip, knee, hock, foot, r, tones, hoof_, size=1.0):
        o, m = LEGS.get(PID), len(clay.forms)
        trotter(clay, tag, hip, knee, hock, foot, r, tones, hoof_, size)
        if o is not None:
            o = {**o, **o.get(tag[0], {})}
            w, l, t = .92 * size, 1.10 * size, .54 * size
            up, down = (fore if tag[0] == "F" else hind)(tag, hip, knee, hock, foot, r, (w, l, t), o)
            CARVED["Leg" + tag], CARVED["Shin" + tag] = lambda: [up], lambda: down
            for q in clay.forms[m:]:
                if ST.kind(q) != "block":
                    q["kind"] = "gone"
            H.cloven(clay, "Shin" + tag, foot[0], foot[1], w, l, t, hoof_, foot[2])
    V.trotter = runner
    legs("leg", (fore, hind))
    legs("horseleg", (horse_fore, horse_hind))

    band = H.band

    def on_skin(clay, parts, *a, **k):
        """a strap lies round the carved skin, not round the hoops of the recipe under it"""
        done = {p for p in parts if CARVED.get(p) or p in SHAPE.get(PID, {})}
        if done:
            def places(o, way, wide, cols, thick=.07, rim=.05, near=2.6, lean=False):
                pts = [g.corners() for p in done for g in ST.grids(clay, p)]
                pts += [a * (1 - t) + z * t for m in clay.forms if m["part"] in set(parts) - done and m["solid"] and ST.kind(m) == "block" for a, z in zip(m["rings"], m["rings"][1:]) for t in np.linspace(0, 1, 13)]
                pts = np.vstack(pts)
                return strap(pts[np.linalg.norm(pts - A(o), axis=1) < near + .4], o, way, wide, cols, thick, rim if not lean else .012)
            return places(*a, **k)
        return band(clay, parts, *a, **k)
    H.band = on_skin
    put = ST.put

    def put_(self, b, grey=None):
        """hair and horns that are laid by hand here take the place of the recipe's"""
        for m in self.forms:                                # wedges of rock had been cut into splinters like hair
            if re.fullmatch(ROCK.get(PID, "-"), m["part"]) and m.get("maker") == "lock":
                m["maker"], m["facet"] = "rock", True
                c = m["rings"][-1].mean(0)
                m["rings"][-1] = c + (m["rings"][-1] - c) * .30
        for part, who, *test in GONE.get(PID, ()):
            for m in self.forms:
                if re.fullmatch(part, m["part"]) and re.fullmatch(who, str(m.get("maker"))) and (not test or test[0](np.vstack(m["rings"]))):
                    m["kind"], m["lion"] = "gone", True
            if who == "add":                                # single blocks of the recipe
                self.all = [q for q in self.all if not (re.fullmatch(part, q["part"]) and (not test or test[0](q["c"])))]
        return put(self, b, grey)
    ST.put = put_

    boxed, draw_in = ST.BM.boxed, ST.K.draw_in

    def extent(b):
        V = np.vstack([A([tuple(p.verts[i]) for f in p.faces for i in f]) for p in b.pet.parts.values() if p.kind != "lid" and p.faces])
        return V.min(0), V.max(0)

    def boxed_(b, low, top):
        """the outermost corner of a horn was pulled out to the side of the box and stood there as a thorn. The width is free, and what is too short _finish.py stretches softly"""
        lo, hi = extent(b)
        boxed(b, np.maximum(lo, A((-99, low[1], low[2]))), np.minimum(hi, A((99, top[1], top[2]))))

    def draw_in_(b, low, top, keep=.8):
        lo, hi = extent(b)
        draw_in(b, A((min(lo[0], low[0]), *low[1:])), A((max(hi[0], top[0]), *top[1:])), keep)
    ST.BM.boxed, ST.K.draw_in = boxed_, draw_in_

    def hoof(clay, part, x, y, w, l, h, tone, z=0.0, parts=1):
        """one smooth wedge, wider below, its front leaning; a cloven one of two"""
        h = h * LEGS.get(PID, {}).get("hoof_high", 1.0)
        n = len(clay.forms)
        for s in ((0,) if parts == 1 else (1, -1)):
            a, c = (w, .30) if parts == 1 else (w * .485, .16)
            ring = lambda q, long, back, u: [(x + s * (w * .515) * q + a * q * i, y + back + l * long * j, z + u) for i, j in ((-1, -1 + c), (-1 + c, -1), (1 - c, -1), (1, -1 + c), (1, 1 - c * .5), (1 - c * .5, 1), (-1 + c * .5, 1), (-1, 1 - c * .5))]        # noqa: E731, B023
            clay.form(part, [ring(1.0, 1.0, 0, 0), ring(1.0, .985, .010, h * .16), ring(.86, .80, .13 * l, h * .96), ring(.70, .62, .15 * l, h * 1.0)], tone)
        for m in clay.forms[n:]:
            m["kind"], m["facet"], m["hoof"], m["thick"] = "thin", True, True, w
    k = LEGS.get(PID, {}).get("hoof", 1.0)
    H.whole = lambda clay, part, x, y, w, l, h, tone: hoof(clay, part, x, y, w * k, l * k, h, tone)
    H.cloven = lambda clay, part, x, y, w, l, h, tone, z=0: hoof(clay, part, x, y, w * .5 * k, l * .5 * k, h, tone, z, 2)


# ------------------------------------------------------------------------------------------------ the creatures

LEGS["TaurusBull"] = dict(out=1.68, hout=1.42, a=1.0, d=1.16, up=.94, back=.42, rk=1.06, rc=1.12, hoof=1.06, hoof_high=1.25, hd=1.0, hup=.86)
GONE["TaurusBull"] = [("Body", "flame"), ("Head", "ringhorn"), ("Tail", ".*"), ("HornGlow", ".*")]


def _taurus_body():
    return [trunk([(-2.40, .74), (-2.16, 1.02), (-1.90, 1.30), (-1.70, 1.42), (.05, 1.42), (.18, 1.10), (.60, 1.04), (1.10, 1.04), (1.36, 1.14), (2.10, 1.14), (2.40, .90)],
                  [(-2.40, 2.42), (-2.05, 2.02), (-1.50, 1.82), (-.20, 1.82), (.50, 2.10), (1.20, 2.26), (2.00, 2.30), (2.40, 2.62)],
                  [(-2.40, 4.10), (-2.00, 4.62), (-1.50, 4.94), (-.70, 4.94), (.10, 4.54), (.62, 4.10), (1.10, 3.92), (1.50, 3.98), (2.05, 3.94), (2.40, 3.62)], 4.2)]


def taurus_bull(a):
    o, f = own(), a.b.head
    night, sky, pale = A(20, 30, 104), A(40, 66, 190), A(120, 168, 255)
    glow = []
    for s in (1, -1):                                       # the lyre: one round sweep; it had been wider than its box and was pressed to a kink there
        path = [f.at(A(p) * (s, 1, 1)) for p in o.LYRE]
        r = .38 * o.HEAD_K, .05 * o.HEAD_K
        add(a, "Head", horn(path, *r, [(206, 128, 34), (238, 176, 48), (255, 206, 78), (255, 232, 150), (255, 252, 236)], 9, 28, 10, (0, 1, 0)))
        glow.append(thread(path, *r, (0, -1, 0), .16, .78, .055))
    add(a, "HornGlow", *glow)
    h = Hair(5)                                             # a crest of night from the poll over the hump
    h.crest([(0, -2.05, 4.66), (0, -1.50, 4.92), (0, -.70, 4.92), (0, .05, 4.56), (0, .60, 4.10), (0, 1.10, 3.94)], 15, (.72, .98, .42), (1.0, 1.2, .8), .26, (night, sky, pale), (0, -.30, .30))
    add(a, "Body", *h.got)
    h = Hair(6)                                             # the tail: a whip with a tassel
    line = [(0, 2.20, 3.52), (.04, 2.82, 3.56), (.22, 3.30, 3.02), (.40, 3.60, 2.30), (.50, 3.80, 1.90), (.56, 3.92, 1.62)]
    h.brush(line, [.20, .16, .14, .13, .12, .06], [(.62, 7, .80, .20, .15, (night, sky, sky)), (.76, 7, .92, .22, .16, (night, sky, pale)), (.90, 6, .80, .14, .15, (sky, pale, pale))], sky)
    add(a, "Tail", *h.got)
    a.b.put("Body", strap("Body", (0, .32, 3.3), (0, 1, 0), .26, ((255, 200, 62), (226, 150, 36), (255, 232, 138)))[0], studs=False)          # the seam between moonlight and night
    for s, n in ((1, "SignL"), (-1, "SignR")):              # the stars of Taurus broke on the steps of flank and thigh
        constellation(a, n, s * 1.80, (1.42, 3.22), [(-.42, -.10, 1.9), (-.72, -.40, 1.0), (-1.02, -.56, 1.1), (-.74, .20, 1.0), (-1.46, -.70, 1.1), (.62, .62, 1.4), (.80, -.06, 1.2), (1.20, -.40, 1.0)],
                      [(0, 1), (1, 2), (0, 3), (2, 4), (0, 6), (3, 5), (6, 7)], .17, box=((0 if s > 0 else -9, -.15, 0), (9 if s > 0 else 0, 9, 9)))


    for s, t in ((1, "L"), (-1, "R")):                      # knee plates and shields stood off the skin
        k = o.LEGS["F" + t][1]
        seat(a, "ShinF" + t, (-9, -9, k[2] - .5), (9, k[1] - .2, k[2] + .5), (0, -1, 0), ["ShinF" + t])
        seat(a, "Body", (.9 if s > 0 else -9, -1.9, 2.6), (9 if s > 0 else -.9, -.6, 4.4), (s, 0, 0), ["LegF" + t])
    seat(a, "Body", (-.8, -9, 1.8), (.8, -2.1, 3.7), (0, -1, 0), ["Body"])


ALL["TaurusBull"] = taurus_bull
SHAPE["TaurusBull"] = dict(Body=_taurus_body)

# ---- SkyUnicorn
LEGS["SkyUnicorn"] = dict(calm=1, out=1.28, hout=1.22, d=1.12, up=.72, back=.26, rk=1.10, rc=1.18, hoof=1.0, hoof_high=1.05, hup=.62)
GONE["SkyUnicorn"] = [("Mane", ".*"), ("Tail", ".*"), ("Shin..", "strands")]


def _unicorn_body():
    return [trunk([(-2.10, .86), (-1.72, .86), (-1.71, 1.06), (-.50, 1.06), (-.40, .92), (.80, .92), (.90, .98), (1.95, .98), (2.20, .74)],
                  [(-2.10, 2.22), (-1.72, 2.22), (-1.71, 2.00), (-1.20, 1.94), (-.40, 1.98), (.40, 2.26), (1.00, 2.40), (1.90, 2.46), (2.20, 2.72)],
                  [(-2.10, 3.36), (-1.70, 3.56), (-1.10, 3.74), (-.50, 3.70), (.30, 3.70), (.90, 3.84), (1.60, 3.94), (2.00, 3.84), (2.20, 3.52)], 3.2)]


def sky_unicorn(a):
    o = own()
    wine, rose, pale = A(140, 14, 108), A(244, 50, 168), A(255, 206, 242)
    h = Hair(3)                                             # the flame on the neck: a standing crest over locks that fall to both sides
    neck_ = [(0, -.95, 3.20), (0, -1.60, 3.72), (0, -2.30, 4.14), (0, -3.15, 4.36)]
    for s in (1, -1):
        h.fall(neck_, [(.74, .80), (.68, .76), (.56, .66), (.44, .56)], s, [(.96, .06, 9, 4, .62, .20, .03), (.98, .10, 8, 0, .34, .19, .12)], (wine, rose, rose * .5 + pale * .5), (0, .75, -1))
    h.crest([(0, -3.22, 4.86), (0, -2.60, 4.90), (0, -1.90, 4.64), (0, -1.15, 4.06), (0, -.55, 3.76)], 17, (.95, 1.22, .62), (1.0, 1.25, 1.15), .215, (wine, rose, pale, pale), (0, -.17, .17), .9)
    add(a, "Mane", *h.got)
    h = Hair(4)
    line = [(0, 1.95, 3.45), (0, 2.60, 4.06), (0, 3.30, 3.92), (0, 3.78, 3.16), (0, 4.02, 2.30)]
    mid = rose * .55 + pale * .45
    h.brush(line, [.20, .34, .38, .34, .22, .08], [(.02, 7, 1.15, .30, .22, (wine, rose, rose)), (.16, 9, 1.35, .42, .235, (wine, rose, rose)), (.32, 9, 1.45, .48, .24, (wine, rose, pale)), (.50, 9, 1.45, .46, .235, (rose, mid, pale)),
                                                   (.68, 8, 1.35, .36, .22, (rose, mid, pale)), (.84, 6, 1.10, .20, .20, (mid, pale, pale))], wine, full=(1.35, 1.35, 1.35))
    add(a, "Tail", *h.got)
    for tag, (_, _, _, foot) in o.LEGS.items():
        h = Hair(20 + len(tag) + ord(tag[0]) + ord(tag[1]))
        feathers(h, (foot[0], foot[1] + .22, .86), .27, 9, .72, .135, (wine, rose, pale))
        add(a, "Shin" + tag, *h.got)
    for s, t in ((1, "L"), (-1, "R")):
        seat(a, "LegF" + t, (-9, -9, 0), (9, 9, 9), (s, 0, 0))
        a.drop("LegH" + t, *min(((lo - .01, hi + .01) for _, _, lo, hi, _ in a.pieces("LegH" + t)), key=lambda q: np.ptp(q, 0)[2]))          # the small star was cut in half by the rump
    a.drop("Body", (-.3, .6, 2.8), (.3, 1.6, 3.4))          # the girth lay under the thighs: it comes to the waist
    a.b.put("Body", strap("Body", (0, .28, 3.0), (0, 1, 0), .40, (o.WINE[1], o.METAL[1], o.METAL[2]))[0], studs=False)
    seat(a, "Body", (-.8, -9, 2.2), (.8, -1.9, 3.7), (0, -1, 0), ["Body"])


ALL["SkyUnicorn"] = sky_unicorn
SHAPE["SkyUnicorn"] = dict(Body=_unicorn_body, Neck=lambda: [neck((0, -1.00, 3.12), (0, -3.20, 4.42), (.80, .98, .74), (.46, .62, .50), before=.30)])

# ---- RainbowPegasus
LEGS["RainbowPegasus"] = dict(calm=1, out=1.30, hout=1.24, d=1.12, up=.74, back=.26, rk=1.10, rc=1.18, hoof=1.0, hoof_high=1.05, hup=.62)
GONE["RainbowPegasus"] = [("Mane", ".*"), ("Tail", ".*")]


def _pegasus_body():
    return [trunk([(-2.14, .88), (-1.74, .88), (-1.73, 1.10), (-.50, 1.10), (-.40, .94), (.80, .94), (.90, 1.0), (1.95, 1.0), (2.20, .76)],
                  [(-2.14, 2.46), (-1.74, 2.46), (-1.73, 2.20), (-1.20, 2.12), (-.40, 2.14), (.40, 2.38), (1.00, 2.50), (1.90, 2.54), (2.20, 2.80)],
                  [(-2.14, 3.80), (-1.70, 4.02), (-1.10, 4.10), (-.50, 3.98), (.30, 3.88), (.90, 3.98), (1.60, 4.04), (2.00, 3.94), (2.20, 3.62)], 3.2)]


def rainbow_pegasus(a):
    deep, violet, pink, cream = A(92, 34, 168), A(168, 84, 244), A(255, 116, 200), A(255, 214, 160)
    line = [(0, -1.00, 3.55), (0, -1.62, 4.30), (0, -2.08, 5.10), (0, -2.38, 5.85), (0, -2.72, 6.45)]
    size = [(.84, .98), (.74, .88), (.62, .76), (.52, .66), (.46, .60)]
    h = Hair(8)                                             # the mane parts on the crest and falls in three layers, long on its left side
    h.fall(line, size, 1, [(.96, .04, 10, 6, 1.35, .23, .07), (.98, .10, 10, 2, 1.20, .23, .13), (1.0, .20, 8, 0, .74, .21, .22)], (deep, violet, pink, cream))
    h.fall(line, size, -1, [(.96, .04, 9, 6, .95, .22, .07), (.98, .12, 8, 0, .55, .21, .13)], (deep, violet, violet, pink))
    f = a.b.head
    import _fit
    from mathutils import Vector
    skin, y0 = _fit.tree(a, ["Head", "Neck"]), f.at((0, .10, .5))[1]
    top = [skin.ray_cast(Vector((0, y, 12)), Vector((0, 0, -1)), 12)[0] for y in np.linspace(y0, -1.75, 8)]             # over the poll and down the neck
    h.crest([(0, p.y, p.z - .05) for p in top] + [(0, -1.45, 5.50), (0, -.98, 4.75), (0, -.45, 4.15)], 22, (.40, .50, .30), (.70, .85, .75), .20, (deep, violet, pink), (0, -.13, .13), .8)
    add(a, "Mane", *h.got)
    h = Hair(9)
    line = [(0, 1.95, 3.52), (0, 2.66, 4.00), (0, 3.34, 3.56), (0, 3.66, 2.56), (0, 3.80, 1.55)]
    h.brush(line, [.20, .34, .40, .36, .24, .08], [(.02, 7, 1.15, .30, .22, (deep, violet, violet)), (.16, 9, 1.35, .42, .235, (deep, violet, violet)), (.32, 9, 1.45, .48, .24, (deep, violet, pink)), (.50, 9, 1.45, .46, .235, (violet, pink, pink)),
                                                   (.68, 8, 1.35, .36, .22, (violet, pink, cream)), (.84, 6, 1.10, .20, .20, (pink, cream, cream))], deep, full=(1.35, 1.40, 1.35))
    add(a, "Tail", *h.got)
    c = A(0, -2.86, 8.36)                                   # a ring of light in a hoop of gold, leaning so that one sees it is a ring
    R, t = turn(x=24), np.linspace(0, 2 * np.pi, 25)
    a.out("Halo", range(len(a.parts["Halo"].faces)))
    a.out("HaloGlow", range(len(a.parts["HaloGlow"].faces)))
    ring = lambda r, z: [tuple(c + R @ A(r * np.sin(q), -r * np.cos(q), z)) for q in t]                         # noqa: E731
    add(a, "HaloGlow", tube(ring(.74, 0), [.075] * 25, [A(255, 170, 222)] * 25, up=R @ A(0, 0, 1), n=6, m=25))
    add(a, "Halo", tube(ring(.88, 0), [.05] * 25, [A(246, 190, 60)] * 25, up=R @ A(0, 0, 1), n=6, m=25))
    from _kit import star
    for i in range(6):
        g = np.pi * i / 3
        d = R @ A(np.sin(g), -np.cos(g), 0)
        add(a, "Halo", star(c + d * .98, R @ A(0, 0, 1), d, .20, .07, (255, 206, 84), 4, .36))
    a.lift("Halo", motion="reign")


ALL["RainbowPegasus"] = rainbow_pegasus
SHAPE["RainbowPegasus"] = dict(Body=_pegasus_body, Neck=lambda: [neck((0, -1.05, 3.42), (0, -2.12, 5.02), (.86, 1.02, .90), (.68, .84, .74), rows=3, before=.30), neck((0, -1.96, 4.70), (0, -2.76, 6.50), (.64, .76, .68), (.48, .58, .56), rows=4, before=.10)])

# ---- DuneCamel
LEGS["DuneCamel"] = dict(lames=1, pad=(1.36, 1.66, .50, 2), out=1.86, hout=1.72, d=.98, up=.70, back=.24, rk=.98, rc=1.02, hup=.60, groove=0)
GONE["DuneCamel"] = [("Shin..", "lock")]


def _camel_body():
    return [trunk([(-2.55, .86), (-2.30, 1.16), (-2.05, 1.46), (-.60, 1.50), (-.36, 1.42), (.90, 1.42), (1.15, 1.46), (2.10, 1.46), (2.40, 1.10)],
                  [(-2.55, 2.96), (-2.20, 2.66), (-1.60, 2.50), (-.50, 2.50), (.50, 2.80), (1.20, 2.96), (2.00, 3.00), (2.40, 3.26)],
                  [(-2.55, 4.60), (-2.20, 4.82), (-1.50, 4.86), (0, 4.72), (.60, 4.70), (1.20, 4.80), (2.00, 4.74), (2.40, 4.40)], 3.8)]


def dune_camel(a):
    o = own()
    plug(a, o.SAND)
    for tag, (_, _, _, foot) in o.LEGS.items():             # two clean claws a foot
        claws(a, tag, .34, .17, .24, (236, 214, 180))
        cuff(a, tag, .52, .42, (o.LEATHER, o.BRONZE[1], o.BRONZE[2]), ((-9, -9, .8), (9, 9, 1.45)), .07, .05, 6)
        if tag[0] == "F":
            seat(a, "Shin" + tag, (-9, -9, 1.5), (9, 9, 9), (0, -1, 0))
    for t, s in (("L", 1), ("R", -1)):
        for n in ("LegF", "LegH"):
            seat(a, n + t, (-9, -9, 0), (9, 9, 9), (s, 0, 0))


ALL["DuneCamel"] = dune_camel
SHAPE["DuneCamel"] = dict(Body=_camel_body, Neck=lambda: [neck((0, -2.10, 3.86), (0, -3.72, 4.02), (1.06, 1.06, .98), (.96, .98, .92), rows=3, before=.2), neck((0, -3.40, 3.90), (0, -4.62, 5.78), (.92, .92, .86), (.78, .78, .74), rows=4, before=.35)])

# ---- TempestRhino
LEGS["TempestRhino"] = dict(out=1.86, hout=1.78, r=1.02, up=1.15, sole=.42)
GONE["TempestRhino"] = [("Cloud", "add"), ("BodyGlow", ".*")]


def _rhino_body():
    b = trunk([(-2.90, .84), (-2.50, 1.02), (-2.24, 1.34), (-2.05, 1.52), (2.05, 1.52), (2.30, 1.22), (2.50, .92)],
              [(-2.90, 2.36), (-2.40, 2.00), (-1.60, 1.84), (.40, 1.78), (1.60, 1.88), (2.10, 2.06), (2.50, 2.40)],
              [(-2.90, 3.74), (-2.50, 4.00), (-1.90, 4.26), (-1.10, 4.42), (-.30, 4.34), (.50, 4.08), (1.30, 4.04), (2.00, 3.94), (2.50, 3.44)], 4.4)
    h = step()                                              # the hide of a rhino: two great shields with a fold before, between and behind them
    for y0, y1, w, z0, z1 in ((-1.98, -.52, 1.62, 2.10, 4.52), (.58, 2.02, 1.62, 2.16, 4.14)):
        b.slab([(y0, w, z0, z1), (y1, w, z0, z1)], 5.0 * h)
    return [b]


def puffs(boxes, h=.26, top=(250, 252, 255), low=(150, 166, 220), power=2.7):
    """a cloud of the game: round heaps in clear steps, white above, the colour of the storm below. boxes = [(middle, half sizes)]"""
    b = Block((0, 0, 0), None, h)
    for c, r in boxes:
        b.egg(c, r, power=power)
    z0 = min(c[2] - np.max(r) * .8 for c, r in boxes)
    z1 = max(c[2] + A(r)[2] for c, r in boxes)
    return b.piece(lambda t, V, N: A(low) + (A(top) - A(low)) * np.clip((V[:, 2:] - z0) / (z1 - z0) * 1.5 - .05 + .25 * N[:, 2:], 0, 1))


def tempest_rhino(a):
    o = own()
    add(a, "Cloud", puffs([((0, -1.05, 5.12), (.92, .92, .74)), ((.92, -.72, 4.98), (.72, .74, .54)), ((-.92, -.72, 4.98), (.72, .74, .54)), ((0, .10, 5.20), (.98, .84, .66)), ((.86, .42, 4.92), (.66, .66, .44)),
                           ((-.86, .42, 4.92), (.66, .66, .44)), ((0, 1.02, 4.98), (.80, .68, .50)), ((1.36, -.20, 4.80), (.50, .56, .36)), ((-1.36, -.20, 4.80), (.50, .56, .36)), ((0, 1.62, 4.82), (.50, .44, .32))]))
    for y in (-.46, .52):                                   # light runs in the two folds of its hide
        a.b.put("BodyGlow", strap("Body", (0, y, 3.1), (0, 1, 0), .10, (o.LIGHT,) * 3, .0, .012, -.03)[0], studs=False)
    for t, s in (("L", 1), ("R", -1)):
        for n in ("LegF", "LegH"):
            seat(a, n + t, (-9, -9, 0), (9, 9, 9), (s, 0, 0))


ALL["TempestRhino"] = tempest_rhino
SHAPE["TempestRhino"] = dict(Body=_rhino_body)

# ---- GlacierOx
LEGS["GlacierOx"] = dict(out=1.38, hout=1.32, d=1.0, up=.8, back=.3, rk=1.05, rc=1.05, hoof=1.0, hoof_high=1.05)
GONE["GlacierOx"] = [("Body", "strands"), ("Tail", ".*"), ("Jaw", "lock"), ("Head", "lock"), ("Head", "None", lambda V: np.abs(V[:, 0]).max() > 2.6)]


def _ox_body():
    return [trunk([(-2.34, 1.10), (-1.98, 1.10), (-1.80, 1.36), (.30, 1.36), (.60, 1.24), (2.20, 1.20), (2.65, .86)],
                  [(-2.34, 2.24), (-1.98, 2.24), (-1.80, 1.98), (-.60, 1.90), (.60, 2.02), (1.60, 2.06), (2.65, 2.34)],
                  [(-2.34, 4.06), (-1.98, 4.06), (-1.80, 4.28), (-1.10, 4.46), (-.30, 4.44), (.40, 4.16), (1.20, 3.80), (2.20, 3.68), (2.65, 3.30)], 4.2)]


def glacier_ox(a):
    o, f = own(), a.b.head
    earth, rust, sand = A(74, 30, 18), A(168, 74, 36), A(226, 148, 92)
    ice, frost = A(150, 196, 236), A(236, 248, 255)
    h = Hair(12)                                            # the coat hangs in four rounds from the back to the hocks; the lowest is stiff with frost
    front = lambda g, y: abs(g) < 26                           # noqa: E731
    h.skirt(.20, 2.62, 1.42, 2.36, 36, 1.60, .27, (earth, rust * .8, ice, frost), .10)
    h.skirt(.18, 3.10, 1.50, 2.42, 36, 1.55, .28, (earth, rust * .9, rust, ice * .4 + sand * .6), .14)
    h.skirt(.14, 3.58, 1.48, 2.36, 34, 1.45, .28, (earth, rust, sand), .17, bare=front)
    h.skirt(.06, 4.02, 1.30, 2.16, 30, 1.20, .27, (rust * .7, rust, sand), .19, bare=front)
    h.skirt(-.10, 4.40, .98, 1.72, 24, .85, .25, (rust * .8, rust, sand), .17, bare=front)
    add(a, "Body", *h.got)
    for g in a.pieces("Body"):                              # the belt hung stiff before the breast: a collar behind the head, the bell at the throat
        if np.ptp(A((g[2], g[3])), 0)[0] > 2.5 and np.ptp(A((g[2], g[3])), 0)[2] > 2.2 and g[4][0] > 1.5 * g[4][2]:
            a.out("Body", g[0])
            break
    a.move("Body", (-.6, -3.6, .5), (.6, -2.3, 1.9), (0, .34, .26), size=.94)
    a.b.put("Body", strap("Body", (0, -2.18, 3.1), (0, -1, .04), .26, (o.NAVY, o.METAL[1], o.METAL[2]), .06, .04)[0], studs=False)
    h = Hair(13)
    h.brush([(0, 2.40, 3.15), (0, 2.86, 3.10), (0, 3.10, 2.62), (0, 3.16, 2.05), (0, 3.18, 1.62)], [.16, .20, .20, .18, .14, .06],
            [(.05, 6, .90, .20, .18, (earth, rust, rust)), (.30, 7, 1.0, .26, .19, (earth, rust, sand)), (.58, 7, .95, .24, .18, (rust, sand, ice))], rust)
    add(a, "Tail", *h.got)
    h = Hair(14)                                            # the curtain over the brow, short enough to leave the eyes free; the beard
    up = f.R @ A(0, -.35, 1.0)
    for x, long, w in ((0, .98, .20), (-.20, .92, .19), (.20, .92, .19), (-.42, .66, .18), (.42, .66, .18), (-.11, .74, .17), (.11, .74, .17)):
        q = [(x * .8, .20, .64), (x * .95, -.06, .80), (x * 1.10, -.12 - .34 * long, .80), (x * 1.16, -.12 - .60 * long, .66), (x * 1.18, -.12 - .82 * long, .46)]
        h.lock([f.at(p) for p in q], up, w * o.HEAD_K * .86, (rust * .7, rust, sand), 1.0, .22, .12)
    add(a, "Head", *h.got)
    h, j = Hair(15), a.b.jaw
    h.tuft(j.at((0, -.86, -.46)), (0, .10, -1), (0, -1, 0), 5, 1.05, .15, (rust * .7, rust, ice, frost), .10, -.05)
    add(a, "Jaw", *h.got)
    a.out("Head", [i for g in a.pieces("Head") for i in g[0] if len(g[0]) == 44])                                # ropes and ribbons of the old horns
    ribbon = [g for g in a.pieces("Head") if len(g[0]) == 92]
    a.out("Head", [i for g in ribbon for i in g[0]])
    blue = [(24, 84, 196), (44, 132, 232), (104, 190, 252), (186, 234, 255), (244, 253, 255)]
    for s in (1, -1):                                       # the horns: one sweep of glacier ice in rings, as thick at the root as before
        path = [f.at(A(p) * (s, 1, 1)) for p in ((.36, .10, .42), (1.05, .22, .62), (1.80, -.02, .72), (2.36, -.62, 1.10), (2.40, -1.26, 1.86))]
        r = .37 * o.HEAD_K, .03 * o.HEAD_K
        add(a, "Head", horn(path, *r, blue, 6, 26, 8, (0, 1, 0), 1.35, .16), *ropes(path, *r, (.27, .60), .062, (206, 172, 124), 1.35))
    plug(a, o.CREAM)
    for n in ("ShinFL", "ShinFR"):                          # the iron cuffs had the width of the hooves
        a.out(n, [i for g in a.pieces(n) if min(g[3][:2] - g[2][:2]) > .7 and .55 < g[1][2] < 1.4 for i in g[0]])
        seat(a, n, (-9, -9, .4), (9, 9, 1.4), (0, -1, 0), gap=.06)
        cuff(a, n[4:], .66, .26, ((124, 136, 168), (204, 214, 240), (240, 246, 255)), False, .05, .04)


ALL["GlacierOx"] = glacier_ox
SHAPE["GlacierOx"] = dict(Body=_ox_body)

# ---- AuroraStag
LEGS["AuroraStag"] = dict(out=1.56, hout=1.46, d=1.02, up=.80, back=.34, rk=.80, rc=.98, hoof=1.06, hoof_high=1.15, hup=.62)
GONE["AuroraStag"] = [("Neck", "mane|lock|strands"), ("Tail", ".*"), ("Head", "lock")]


def _stag_body():
    return [trunk([(-2.42, .72), (-2.15, 1.08), (-1.88, 1.36), (-.62, 1.36), (-.36, 1.18), (1.00, 1.14), (1.30, 1.24), (2.30, 1.24), (2.70, .86)],
                  [(-2.42, 3.42), (-1.90, 2.94), (-1.20, 2.74), (-.40, 2.82), (.60, 3.14), (1.40, 3.30), (2.30, 3.40), (2.70, 3.72)],
                  [(-2.42, 5.08), (-1.80, 5.40), (-1.10, 5.44), (-.30, 5.20), (.60, 5.10), (1.40, 5.06), (2.10, 5.06), (2.70, 4.74)], 3.6)]


def aurora_stag(a):
    white, mist, blue, deep = A(248, 251, 255), A(196, 216, 255), A(104, 142, 246), A(58, 70, 196)
    h = Hair(21)                                            # the ruff: seven rounds of hard locks from the jaw to the breast, white above, blue as evening below
    for y, z, rx, ry, n, long, wide, tones in ((-2.16, 4.66, 1.34, 1.02, 17, 1.50, .26, (deep, blue, blue)), (-2.24, 5.06, 1.28, 1.02, 17, 1.55, .26, (deep, blue, mist)), (-2.36, 5.48, 1.18, 1.02, 16, 1.55, .25, (deep, blue, mist)),
                                               (-2.46, 5.92, 1.06, .98, 15, 1.50, .24, (blue, mist, white)), (-2.58, 6.36, .94, .92, 14, 1.40, .23, (blue, mist, white)), (-2.72, 6.78, .82, .84, 13, 1.25, .21, (blue, white, white)),
                                               (-2.84, 7.16, .72, .78, 12, 1.00, .19, (mist, white, white))):
        h.skirt(y, z, rx, ry, n, long, wide, tones, .20, 2.3, tilt=-.16)
    add(a, "Neck", *h.got)
    h = Hair(22)
    h.brush([(0, 2.40, 4.66), (0, 2.84, 4.66), (0, 3.16, 4.30), (0, 3.30, 3.84), (0, 3.36, 3.46)], [.18, .24, .24, .20, .14, .06],
            [(.02, 6, .80, .24, .20, (blue, mist, white)), (.26, 7, .92, .28, .21, (blue, mist, white)), (.54, 7, .88, .24, .19, (mist, white, white))], mist)
    add(a, "Tail", *h.got)
    for n in ("Body", "BodyGlow"):                          # the star of the breast lies in the ruff again
        a.move(n, (-.6, -4.4, 3.4), (.6, -3.4, 4.4), (0, .34, .10))


ALL["AuroraStag"] = aurora_stag
SHAPE["AuroraStag"] = dict(Body=_stag_body, Neck=lambda: [neck((0, -1.62, 4.60), (0, -2.52, 6.10), (1.00, 1.10, .96), (.78, .86, .80), rows=3, before=.3), neck((0, -2.42, 5.80), (0, -3.02, 7.50), (.74, .80, .76), (.60, .66, .62), rows=3, before=.2)])

# ---- BeamCow
LEGS["BeamCow"] = dict(lames=1, out=1.70, d=1.12, up=.80, back=.32, rk=1.04, rc=1.08, hoof=1.0, hoof_high=1.05)
GONE["BeamCow"] = [("Body", "strands")]


def _cow_body():
    return [trunk([(-2.66, .78), (-2.38, 1.12), (-2.10, 1.38), (-.42, 1.38), (-.24, 1.28), (.60, 1.20)],
                  [(-2.66, 2.62), (-2.10, 2.22), (-1.20, 2.10), (-.30, 2.16), (.60, 2.22)],
                  [(-2.66, 4.28), (-2.10, 4.78), (-1.30, 4.94), (-.40, 4.66), (.60, 4.40)], 4.0)]


def beam_cow(a):
    plug(a, own().GREY)
    ink, night, lilac = A(30, 28, 78), A(66, 62, 150), A(150, 142, 232)
    h = Hair(31)
    h.crest([(0, -2.40, 4.66), (0, -1.90, 4.92), (0, -1.20, 4.92), (0, -.55, 4.66)], 11, (.66, .86, .50), (.80, .95, .70), .23, (ink, night, lilac), (0, -.24, .24))
    add(a, "Body", *h.got)
    bell = a.out("Ring", a.pick("Ring", (-.5, -4, .5), (.5, -2.5, 1.45)))                                       # the bell hung from the great ring; it is hers: it hangs from a collar at her throat
    V = np.vstack([q for q, *_ in bell])
    c, by = (V.min(0) + V.max(0)) / 2, A(0, -2.92, 2.14)
    a.into("Body", [([tuple((A(v) - c) * .92 + by) for v in q], *k) for q, *k in bell])
    a.b.put("Body", strap("Body", (0, -2.36, 3.45), (0, -.97, .24), .26, ((66, 62, 140), (246, 184, 60), (255, 230, 136)), .07, .05)[0], studs=False)
    for t in "LR":                                          # the gold rings of the forelegs were half in the skin
        a.out("ShinF" + t, [i for g in a.pieces("ShinF" + t) if len(g[0]) == 64 for i in g[0]])
        a.b.put("ShinF" + t, strap("ShinF" + t, own().LEGS["F" + t][2] * A(1, 1, 1) + (0, -.02, -.22), (0, -.12 if t == "L" else .02, 1), .24, ((246, 184, 60), (168, 98, 26), (255, 230, 136)), .05, .03)[0], studs=False)
    # the ring of the beam stood round her neck and hid face, breast and forelegs: it lies in the air over her back, under the saucers that draw it
    a.lift("Ring", (0, 3.0, 2.15), (-68, 0, 0), .60, "spin")
    for t, s in (("L", 1), ("R", -1)):
        seat(a, "LegF" + t, (-9, -9, 0), (9, 9, 9), (s, 0, 0))


ALL["BeamCow"] = beam_cow
SHAPE["BeamCow"] = dict(Body=_cow_body)

# ---- HopliteBoar
LEGS["HopliteBoar"] = dict(lames=1, out=2.08, hout=1.44, a=.92, d=1.0, up=.92, back=.30, rk=1.0, rc=1.05, hoof=1.0, hoof_high=1.0)
GONE["HopliteBoar"] = [("Body", "spine|strands"), ("Leg..", "fringe"), ("Tail", "lock")]


def _boar_body():
    return [trunk([(-2.30, .92), (-2.06, 1.26), (-1.82, 1.60), (-.10, 1.60), (.22, 1.34), (.60, 1.22), (1.90, 1.18), (2.44, .82)],
                  [(-2.30, 2.50), (-1.80, 2.10), (-1.00, 1.94), (.30, 2.00), (1.20, 2.10), (2.44, 2.42)],
                  [(-2.30, 3.92), (-1.90, 4.40), (-1.40, 4.72), (-.60, 4.78), (.00, 4.48), (.60, 4.08), (1.40, 3.72), (2.00, 3.52), (2.44, 3.16)], 4.2)]


def hoplite_boar(a):
    o = own()
    night, hide, copper = A(38, 28, 40), A(104, 80, 98), A(236, 150, 92)
    h = Hair(41)                                            # the bristles: a broad ridge of hard blades from the helmet to the rump, copper at their points
    h.crest([(0, -1.35, 4.70), (0, -.70, 4.78), (0, .10, 4.42), (0, .90, 3.90), (0, 1.70, 3.58), (0, 2.25, 3.28)], 19, (.70, .92, .50), (1.0, 1.15, .80), .20, (night, hide, copper), (0, -.52, -.27, .27, .52), 1.25)
    h.skirt(1.30, 3.16, 1.20, 1.10, 13, .95, .24, (night, hide, hide * 1.25), .12, half=112, bare=lambda g, y: abs(g) < 40)
    add(a, "Body", *h.got)
    h = Hair(47)
    h.brush([(.10, 2.98, 3.70), (.11, 3.00, 3.95), (.11, 3.01, 4.15), (.11, 3.02, 4.35), (.10, 3.03, 4.55)], [.10, .14, .14, .12, .08, .03],
            [(.0, 7, .80, .22, .15, (A(24, 62, 170), A(52, 120, 244), A(232, 240, 255))), (.25, 6, .84, .16, .14, (A(24, 62, 170), A(74, 148, 255), A(255, 255, 255)))], (44, 112, 240))
    add(a, "Tail", *h.got)
    for g in sorted(a.pieces("Body"), key=lambda g: -len(g[0]))[:2]:                                             # both belts, tight on the slimmer trunk
        assert np.ptp((g[2][0], g[3][0])) > 2.4
        a.out("Body", g[0])
    a.b.put("Body", strap("Body", (0, .44, 3.0), (0, 1, 0), .34, (o.PLATE[1], o.PLATE[0], o.PLATE[2]), .07, .05)[0], strap("Body", (0, -.32, 3.2), (0, 1, 0), .24, ((126, 60, 52), (74, 36, 38), (150, 80, 66)), .05, .03)[0], studs=False)
    a.out("Body", [i for g in a.pieces("Body") if abs(g[1][0]) > 1.1 and g[1][1] > .78 and 1.5 < g[1][2] < 3.0 and len(g[0]) < 50 for i in g[0]])      # strips of the skirt that lay under the thigh
    seat(a, "Body", (-9, -2.2, 1.8), (-1.6, -.2, 4.4), (-1, 0, 0), ["LegFR", "Body"], gap=-.12, level=.62, turn_=False)
    for t in "LR":
        cuff(a, "H" + t, .60, .30, (o.PLATE[1], o.PLATE[0], o.PLATE[2]), None, .06, .05)
        seat(a, "ShinF" + t, (-9, -9, 0), (9, 9, 9), (0, -1, 0))
        for q in a.parts["Ear" + t].verts:                  # the ears were buried in the shoulders: they stand out behind the cheeks of the helmet
            q[0], q[1], q[2] = q[0] + (.10 if t == "L" else -.10), q[1] - 1.02, q[2] - .20
    for s in (1, -1):                                       # the cheek guards lie on the broader head
        a.move("Head", (.7 if s > 0 else -1.4, -3.1, 2.2), (1.4 if s > 0 else -.7, -.8, 4.2), (.15 * s, -.10, 0))
    a.lift("Shield", (-.30, 0, 0))                          # the trunk is slimmer: the shield comes along, the spears of light keep behind the plume
    for s, n in ((1, "SpearsL"), (-1, "SpearsR")):
        a.lift(n, (-.35 * s, .95, .10))


ALL["HopliteBoar"] = hoplite_boar
SHAPE["HopliteBoar"] = dict(Body=_boar_body)

# ---- AriesRam
LEGS["AriesRam"] = dict(out=1.36, hout=1.30, d=1.0, up=.70, back=.26, rk=.96, rc=1.02, hoof=1.0, hoof_high=1.10)
GONE["AriesRam"] = [("Head", "add", lambda c: c[2] > 6.0 and abs(c[0]) < .9), ("Body", "add"), ("Tail", "add"), ("Leg..", "add"), ("Jaw", "add")]
GOLDEN = [A(255, 226, 88), A(255, 214, 66), A(255, 234, 118), A(252, 206, 60)]


def _ram_body():
    TONES["wool"] = ((226, 158, 34), (214, 142, 30), (180, 110, 22))
    return [trunk([(-1.75, .84), (-1.40, 1.02), (1.40, 1.02), (1.75, .80)], [(-1.75, 2.74), (-1.30, 2.46), (1.30, 2.50), (1.75, 2.74)], [(-1.75, 4.20), (-1.20, 4.40), (.60, 4.30), (1.75, 3.90)], 3.6, tone="wool"),
            neck((0, -1.10, 3.80), (0, -2.02, 5.30), (.82, .86, .80), (.60, .64, .62), rows=3, before=.2)]


def curls(places):
    """wool: round heaps with cut edges, each rolled a little to one side, dark amber where it goes down between its neighbours. places = [(middle, where it looks, radius)]"""
    out = []
    for i, (c, o, r) in enumerate(places):
        o = unit(A(o))
        x = unit(np.cross(o, (0, 1.0, .01)))
        y, tone, g = np.cross(o, x), GOLDEN[i % 4], np.radians(np.arange(8) * 45 + 22.5 + 17 * (i % 3))
        roll = x * np.cos(i * 2.4) + y * np.sin(i * 2.4)
        ring = lambda q, z, side: [A(c) + (o * z + roll * side) * r + (x * np.cos(t) + y * np.sin(t)) * q * r for t in g]             # noqa: E731, B023
        out.append(sheet([ring(*q) for q in ((.90, -.55, 0), (1.0, .02, 0), (.88, .34, .04), (.60, .58, .10), (.26, .68, .15))],
                         [[ST.full(tone * A(k))] * 8 for k in ((.62, .40, .16), (.80, .58, .28), (.97, .88, .70), (1.0, 1.0, 1.0), (1.0, 1.05, 1.35))], False))
    return out


def coat(c, half, gap, sizes, free, p=2.6):
    """places for curls() in rows round a barrel: c, half = its middle and half sizes, gap = from curl to curl, free(point, direction) = what stays bare"""
    c, half, got = A(c), A(half), []
    t = np.linspace(-1, 1, 400)
    rho = np.clip(1 - np.abs(t) ** p, 0, 1) ** (1 / p)
    s = np.r_[0, np.cumsum(np.hypot(np.diff(t) * half[1], np.diff(rho) * (half[0] + half[2]) / 2))]
    n = round(s[-1] / (gap * .88))
    for j in range(n + 1):
        y, r = np.interp(s[-1] * j / n, s, t), np.interp(s[-1] * j / n, s, rho)
        g = np.linspace(0, 2 * np.pi, 361)
        e = np.stack([np.sign(np.sin(g)) * np.abs(np.sin(g)) ** (2 / p) * half[0] * r, np.sign(np.cos(g)) * np.abs(np.cos(g)) ** (2 / p) * half[2] * r], 1)
        w = np.r_[0, np.cumsum(np.linalg.norm(np.diff(e, axis=0), axis=1))]
        m = max(1, round(w[-1] / gap))
        for i in range(m):
            q = ((i + .5 * (j % 2)) / m * w[-1]) % max(w[-1], 1e-9)
            v = A(np.interp(q, w, e[:, 0]), y * half[1], np.interp(q, w, e[:, 1]))
            o = unit(np.sign(v) * np.abs(v / half) ** (p - 1) / half)
            if not free(c + v, o):
                got.append((c + v, o, sizes[(min(i, m - i) + j) % len(sizes)]))
    return got


def aries_ram(a):
    o, f, r = own(), a.b.head, np.random.default_rng(7)
    body = coat((0, -.04, 3.42), (1.28, 1.98, 1.14), .70, (.56, .44, .50), lambda q, d: d[2] < -.86 or abs(q[0]) < .5 and q[2] > 4.0 and q[1] < -1.2, 2.3)
    body += [(A(x * s, y, z), A(x * s * 1.2, dy, dz), q) for x, y, z, dy, dz, q in ((0, -.96, 4.98, .8, .7, .42), (.60, -1.16, 4.72, .3, .5, .42), (.66, -1.62, 4.86, -.1, .1, .36), (.44, -2.22, 4.02, -1, .1, .40)) for s in ((1, -1) if x else (1,))]
    wool = curls(body)
    add(a, "Body", *wool)
    for tag, (h, k, *_) in o.LEGS.items():                  # breeches of wool on shoulder and thigh
        s, h, k = 1 if tag[1] == "L" else -1, A(h), A(k)
        x = LEGS["AriesRam"]["out" if tag[0] == "F" else "hout"]
        add(a, "Leg" + tag, *curls([(A(s * x, h[1] + dy, h[2] + dz), (s, dy * .5, dz * .4), q) for dy, dz, q in ((-.36, .30, .50), (.40, .26, .52), (.02, -.32, .50))]))
    add(a, "Tail", *curls([(A(s * .16, y, z), (s, .5, 0), q) for y, z, q in ((2.34, 3.44, .36), (2.70, 3.10, .32), (2.84, 2.70, .26)) for s in (1, -1)] + [(A(0, 2.60, 3.42), (0, .7, .8), .32), (A(0, 2.94, 2.94), (0, 1, 0), .28)]))
    hub = f.at(o.spiral()[2] + o.spiral()[1] * .46)
    add(a, "Jaw", *curls([(a.b.jaw.at(p), a.b.jaw.R @ A(d), q * o.HEAD_K) for p, d, q in (((0, -.92, -.56), (0, -.5, -1), .19), ((.17, -.66, -.52), (.6, 0, -1), .17), ((-.17, -.66, -.52), (-.6, 0, -1), .17))]))
    add(a, "Head", *curls([(f.at(p), f.R @ A(d), q * o.HEAD_K) for p, d, q in (((0, -.20, .50), (0, -.5, 1), .20), ((0, .22, .52), (0, .3, 1), .22))]))
    a.out("HornGlow", [i for g in a.pieces("HornGlow") if len(g[0]) >= 16 and np.linalg.norm(A((abs(g[1][0]), *g[1][1:])) - hub) < .45 for i in g[0]])
    for s in (1, -1):                                       # one clean star in the middle of each horn instead of two that cut through each other
        from _kit import star
        w = unit(f.R @ (own().spiral()[1] * A(s, 1, 1)))
        add(a, "HornGlow", star(hub * A(s, 1, 1) + w * .16, w, unit(f.R @ A(0, 0, 1)), .62, .16, o.LIGHT, 8, .42))
    ring = next(g for g in a.pieces("Body") if np.ptp((g[2][0], g[3][0])) > 1.4 and g[1][2] > 3.6)              # the old collar
    a.out("Body", ring[0])
    pts = np.vstack([*[q["V"] for q in wool], *[g.corners() for g in ST.grids(CLAY[0], "Body")]])
    pts = pts[np.linalg.norm(pts - A(0, -1.62, 4.55), axis=1) < 1.75]
    a.b.put("Body", strap(pts, (0, -1.74, 4.46), (0, -.50, .87), .30, (o.ROSE[1], o.METAL[1], o.METAL[2]), .05, .05)[0], studs=False)
    for t in o.LEGS:
        cuff(a, t, .72 if t[0] == "F" else .60, .30, (o.ROSE[1], o.METAL[1], o.METAL[2]), ((-9, -9, .5), (9, 9, 1.25)), .06, .05, 4)
        if t[0] == "F":
            seat(a, "Shin" + t, (-9, -9, 1.3), (9, 9, 9), (0, -1, 0))
    crumb(a, "BodyGlow", (0, .5, 3.4))
    a.move("Star", (.4, 2.3, 3.6), (1.4, 3.2, 4.4), (-.52, -.22, -.30))      # one tuft of the circling stars came out alone behind the slimmer fleece
    for s, n in ((1, "SignL"), (-1, "SignR")):
        constellation(a, n, s * 1.92, (.62, 3.66), [(-1.14, -.28, 1.3), (-.72, .18, 1.6), (.45, .44, 1.3), (1.30, -.10, 1.1)], [(0, 1), (1, 2), (2, 3)], .22, .04, box=((0 if s > 0 else -9, -9, 0), (9 if s > 0 else 0, 9, 9)))


ALL["AriesRam"] = aries_ram
SHAPE["AriesRam"] = dict(Body=_ram_body)

# ---- ZenithGiraffe
LEGS["ZenithGiraffe"] = dict(out=2.02, hout=1.84, a=.80, d=.92, up=.80, back=.30, rk=.84, rc=.86, hoof=.96, hoof_high=1.10, hup=.62)
GONE["ZenithGiraffe"] = [("Head", "lock"), ("Neck", "lock"), ("Body", "strands"), ("Tail", ".*")]


def _spots(b, rows, tone="rust"):
    """the patches of a giraffe: rectangles of russet in rows on its two sides; rows = [(y from, y to, z from, z to)]"""
    for y0, y1, z0, z1 in rows:
        b.paint((.35, 9), (y0, y1), (z0, z1), tone, both=True)
    return b


def _giraffe_body():
    TONES["rust"] = own().RUST
    b = trunk([(-2.25, .98), (-1.95, 1.32), (-1.70, 1.52), (-.10, 1.52), (.20, 1.38), (1.00, 1.32), (2.00, 1.32), (2.35, .98)],
              [(-2.25, 2.94), (-1.60, 2.48), (-.80, 2.32), (.20, 2.42), (1.00, 2.46), (2.35, 2.82)],
              [(-2.25, 4.72), (-1.70, 5.06), (-1.00, 5.08), (-.20, 4.74), (.80, 4.48), (1.60, 4.42), (2.35, 4.02)], 4.0)
    return [_spots(b, ((-.62, -.10, 3.92, 4.46), (.08, .62, 3.56, 4.22), (-.52, .00, 2.96, 3.62), (.82, 1.40, 3.80, 4.30), (.76, 1.20, 2.90, 3.46), (1.60, 2.14, 3.40, 4.00)))]


def _giraffe_neck():
    out = []
    for a, z, low, high, cut_ in (((0, -.92, 4.30), (0, -1.96, 6.30), (1.10, 1.16, 1.12), (.98, 1.04, 1.00), .5), ((0, -1.96, 6.00), (0, -1.34, 8.60), (.94, 1.00, .98), (.82, .88, .86), 0), ((0, -1.34, 8.30), (0, -1.76, 10.60), (.80, .86, .84), (.68, .74, .72), .5)):
        b = neck(a, z, [q * .87 for q in low], [q * .87 for q in high], rows=3, before=.30, rc=2.2)      # slimmer than the tower: its corners came through eaves and windows
        L = np.linalg.norm(A(z) - A(a))
        for i in range(int(L / .80) + 1):
            for sgn in (-1, 1):
                y0 = .80 * i + (.40 if sgn > 0 else 0)
                b.paint((.36, 9), (y0, y0 + .44), sorted((sgn * .10, sgn * .56)), "rust", both=True)
            b.paint((-.20, .20), (.80 * i + .16, .80 * i + .56), (-9, 9), "rust")
        out.append(b)
    return out


def _giraffe_leg(tag, up, down):
    s = 1 if tag[1] == "L" else -1
    for y0, y1, z0, z1 in ((.10, .56, -.62, -.10), (.34, .86, .12, .66), (.80, 1.22, -.60, -.02), (1.22, 1.66, .16, .60)):
        up[0].paint((.1 * s, 9 * s), (y0, y1), (z0, z1), "rust")


LEGS["ZenithGiraffe"]["paint"] = _giraffe_leg


def zenith_giraffe(a):
    o = own()
    white, mist, cyan = A(250, 252, 255), A(196, 218, 250), A(128, 220, 246)
    axis = lambda z: np.interp(z, (3.9, 5.1, 6.6, 8.1, 9.5, 10.6), (-.9, -1.8, -2.05, -1.38, -1.05, -1.75))     # noqa: E731
    roofs = sorted((g for g in a.pieces("Neck") if len(g[0]) == 96), key=lambda g: g[1][2])
    for g, k in zip([(q[2], q[3], q[1]) for q in roofs], (.50, .54, .56, .58, .62)):                             # the roofs hid neck, breast and legs: eaves as wide as a collar
        lo, hi, mid = g
        a.move("Neck", mid - .02, mid + .02, size=(k, k, .92), about=(0, axis(mid[2]), mid[2]))
    a.out("NeckGlow", [i for g in a.pieces("NeckGlow") if np.hypot(g[1][0], g[1][1] - axis(g[1][2])) > 1.45 or g[4].min() > 300 for i in g[0]])
    h = Hair(61)                                            # the mane of cloud: a crest down the back of the neck
    f = a.b.head
    line = [f.at((0, .20, .58)), f.at((0, .52, .26)), (0, -.46, 10.30), (0, -.42, 9.60), (0, -.50, 8.30), (0, -.98, 6.80), (0, -.86, 5.70), (0, -.10, 4.90)]
    h.crest(line, 29, (.62, .80, .72), (.80, .95, .95), .25, (mist * .86, white, cyan), (0, -.20, .20), .9)
    add(a, "Neck", *h.got)
    h = Hair(62)
    h.brush([(0, 1.96, 4.00), (.10, 2.62, 4.40), (.30, 3.14, 4.10), (.48, 3.44, 3.30), (.62, 3.70, 2.60)], [.24, .36, .44, .40, .26, .08],
            [(.02, 7, 1.20, .30, .25, (A(236, 160, 100), A(255, 214, 170), white)), (.18, 9, 1.45, .44, .27, (mist, white, white)), (.36, 9, 1.55, .50, .27, (mist, white, cyan)), (.56, 9, 1.50, .44, .26, (mist, white, cyan)), (.76, 7, 1.30, .30, .24, (white, cyan, cyan))], mist)
    add(a, "Tail", *h.got)
    for t in o.LEGS:
        cuff(a, t, .60, .36, (o.NAVY[1], o.METAL[1], o.METAL[2]), ((-9, -9, .9), (9, 9, 1.95)), .07, .05)


ALL["ZenithGiraffe"] = zenith_giraffe
SHAPE["ZenithGiraffe"] = dict(Body=_giraffe_body, Neck=_giraffe_neck)

# ---- EpochMammoth
LEGS["EpochMammoth"] = dict(out=1.62, hout=1.44, r=.98, up=.25, sole=.44)
GONE["EpochMammoth"] = [("Body", "pelt|strands|fringe"), ("Leg..", "fringe"), ("Tail", ".*"), ("Jaw", "fringe"), ("Head", "pelt")]


def _mammoth(a, coat, tail, cloth, cap, tones, seed):
    """the coat of a mammoth: rounds of hard locks from the hump to the hocks. coat = the rounds for Hair.skirt (y, height, half width, half length, how many, how long, tones, under the cloth?),
    cloth = (from, to) along the body, cap = the ridge of the skull"""
    h, o = Hair(seed), own()
    for y, z, rx, ry, n, long, t, under in coat:
        h.skirt(y, z, rx, ry, n, long, .30, t, .13, bare=(lambda g, q: cloth[0] - .12 < q < cloth[1] + .12) if under else None)
    add(a, "Body", *h.got)
    for tag, (p, k, f, r, *_) in o.LEGS.items():            # what hangs over the knees swings with the legs
        h, s = Hair(seed + ord(tag[0]) + ord(tag[1])), 1 if tag[1] == "L" else -1
        h.skirt(k[1] * .7 + p[1] * .3, k[2] + .40, r * 1.12, r * 1.26, 13, .98, .27, tones, .10, bare=lambda g, q: g * s < -35)
        h.skirt(k[1] * .4 + p[1] * .6, k[2] + 1.02, r * 1.16, r * 1.30, 13, .98, .27, tones, .12, bare=lambda g, q: g * s < -35)
        V = [q["V"] + A(k[0], 0, 0) for q in h.got]
        for q, v in zip(h.got, V):
            q["V"] = v
        add(a, "Leg" + tag, *h.got)
    h = Hair(seed + 3)
    h.brush(*tail)
    add(a, "Tail", *h.got)
    f = a.b.head
    h = Hair(seed + 4)
    for x, t, n in ((0, 1.0, 7), (.26, .92, 7), (-.26, .92, 7), (.50, .80, 6), (-.50, .80, 6)):                 # the cap: it lies back from the brow over crown and nape
        line = [f.at((x, y, z - .34 * x * x)) for y, z in cap]
        h.crest(line, n, (.16, .26, .20), (.95 * t, 1.15 * t, .95 * t), .27, tones, (0,), .0)
    add(a, "Head", *h.got)
    h = Hair(seed + 5)
    h.tuft(f.at((0, -.72, -.60)), (0, .10, -1), (0, -1, 0), 5, 1.15, .22, tones, .06, -.04)
    for s in (1, -1):
        h.tuft(f.at((.30 * s, -.30, -.60)), (.04 * s, .16, -1), (s, -.2, 0), 4, 1.15, .22, tones, .05, -.04)
    add(a, "Jaw", *h.got)


def _epoch_body():
    return [trunk([(-2.56, .84), (-2.10, 1.02), (-1.70, 1.18), (-1.20, 1.40), (.95, 1.46), (1.90, 1.32), (2.55, 1.00), (2.96, .70)], [(-2.56, 3.44), (-1.80, 2.98), (0, 2.76), (1.90, 2.70), (2.96, 3.04)],
                  [(-2.56, 5.44), (-1.90, 5.92), (-1.20, 6.10), (-.30, 5.80), (.80, 5.36), (1.80, 4.96), (2.50, 4.50), (2.96, 4.06)], 5.0)]


def epoch_mammoth(a):
    root, wool, soft, amber = A(34, 24, 56), A(84, 62, 120), A(124, 98, 164), A(246, 172, 78)
    tip, mid = (root, wool, amber * .8 + wool * .2, amber), (root, wool, soft)
    a.out("Body", [i for g in a.pieces("Body") if g[4].max() < 40 for i in g[0]])                              # a dark band that lay between the locks like a hole
    _mammoth(a, ((.25, 3.12, 1.50, 2.66, 38, 1.42, tip, False), (.22, 3.74, 1.58, 2.70, 38, 1.35, mid, False), (.18, 4.34, 1.56, 2.58, 36, 1.30, mid, True), (.10, 4.92, 1.44, 2.34, 32, 1.20, mid, True), (-.05, 5.44, 1.16, 1.95, 26, 1.0, mid, True)),
             ([(0, 2.72, 4.10), (0, 3.22, 4.02), (0, 3.52, 3.62), (0, 3.66, 3.10), (0, 3.70, 2.62)], [.24, .26, .22, .18, .14, .06], [(.10, 7, 1.0, .20, .20, mid), (.38, 8, 1.1, .24, .20, tip), (.66, 7, 1.0, .20, .19, tip)], wool),
             (-.76, 1.87), ((-.34, .96), (.0, 1.04), (.34, .90), (.62, .56)), mid, 71)
    for t, s in (("L", 1), ("R", -1)):                      # the smooth ears lay over the plates of the shoulders
        for q in a.parts["Ear" + t].verts:
            q[0], q[2] = q[0] - .20 * s, q[2] + .16
    for t in "LR":                                          # the greaves lie on the shins
        k = own().LEGS["F" + t]
        seat(a, "ShinF" + t, (-9, -9, k[4] + 1.0), (9, 9, k[4] + 3.0), (0, -1, 0), turn_=False, level=.42)
    for n in ("BannerL", "BannerR"):                        # the banners stood in its back on the foot of their poles
        a.drop(n, (-9, 2, 4.2), (9, 3, 4.6))
        a.pole(n, 5.02)
        a.lift(n, (.12 if n[-1] == "L" else -.12, .40, -.10), motion="reign")


ALL["EpochMammoth"] = epoch_mammoth
SHAPE["EpochMammoth"] = dict(Body=_epoch_body)

# ---- FrostMammoth
LEGS["FrostMammoth"] = dict(out=1.38, hout=1.26, r=.98, up=.25, sole=.42)
GONE["FrostMammoth"] = [("Body", "pelt|strands|fringe|lock"), ("Leg..", "fringe"), ("Tail", ".*"), ("Jaw", "fringe"), ("Head", "pelt")]


def _frost_body():
    return [trunk([(-2.30, .76), (-1.90, .92), (-1.50, 1.04), (-1.00, 1.28), (.95, 1.34), (1.70, 1.18), (2.36, .78)], [(-2.30, 3.04), (-1.70, 2.64), (0, 2.46), (1.70, 2.40), (2.36, 2.74)],
                  [(-2.30, 5.30), (-1.70, 5.60), (-.90, 5.60), (0, 5.28), (.90, 4.84), (1.70, 4.40), (2.36, 3.88)], 5.0)]


def frost_mammoth(a):
    dusk, mist, cream, snow = A(112, 112, 184), A(190, 184, 224), A(248, 238, 226), A(255, 254, 250)
    low, high = (dusk, mist, cream, snow), (mist * .9, cream, snow)
    _mammoth(a, ((.20, 2.72, 1.48, 2.40, 36, 1.22, low, False), (.16, 3.28, 1.56, 2.42, 36, 1.25, low, False), (.12, 3.84, 1.54, 2.28, 34, 1.22, high, True), (.04, 4.40, 1.42, 2.04, 30, 1.12, high, True), (-.10, 4.92, 1.14, 1.70, 24, .95, high, True)),
             ([(0, 2.34, 3.72), (0, 2.86, 3.66), (0, 3.14, 3.26), (0, 3.26, 2.76), (0, 3.30, 2.30)], [.24, .25, .22, .18, .14, .06], [(.10, 7, .95, .20, .19, high), (.38, 8, 1.05, .24, .20, low), (.66, 7, .95, .20, .18, low)], mist),
             (.05, 1.62), ((-.30, 1.06), (.0, 1.12), (.34, .98), (.62, .62)), high, 81)
    h = Hair(88)
    h.crest([(0, -1.62, 5.60), (0, -1.10, 5.66), (0, -.55, 5.52), (0, -.05, 5.28)], 7, (.34, .46, .30), (.80, .90, .60), .25, high, (0, -.28, .28), .9)
    add(a, "Body", *h.got)
    o = own()
    for t in o.LEGS:                                        # the anklets were made for thinner legs
        at = cuff(a, t, .56, .38, (o.ROYAL[1], o.METAL[1], o.METAL[2]), None, .07, .06)
        if t[0] == "F":
            p, out = at((0, -1, 0))
            a.b.put("Shin" + t, own().K.stone(p + out * .06, out, .19, o.LIGHT, o.METAL), studs=False)


ALL["FrostMammoth"] = frost_mammoth
SHAPE["FrostMammoth"] = dict(Body=_frost_body)

# ---- RadiantLlama
LEGS["RadiantLlama"] = dict(out=1.62, hout=1.54, a=.80, d=.92, up=.80, back=.34, rk=.86, rc=1.02, hoof=1.0, hoof_high=1.10, hup=.62)
GONE["RadiantLlama"] = [("Mane", ".*"), ("Tail", ".*"), ("Body", "strands"), ("Body", "add"), ("Shin..", "add"), ("Head", "lock"), ("Jaw", "lock", lambda V: V[:, 2].min() < 9.0)]


def _llama_body():
    return [trunk([(-2.16, .74), (-1.92, 1.06), (-1.66, 1.30), (-.52, 1.30), (-.32, 1.14), (1.00, 1.08), (1.30, 1.18), (2.12, 1.18), (2.54, .80)],
                  [(-2.16, 4.70), (-1.60, 4.12), (-1.00, 3.94), (.00, 4.02), (1.00, 4.24), (2.54, 4.52)], [(-2.16, 6.24), (-1.70, 6.50), (-1.00, 6.42), (-.20, 6.08), (.80, 5.96), (1.50, 6.02), (2.12, 5.96), (2.54, 5.50)], 3.6)]


def radiant_llama(a):
    o = own()
    wine, rose, blush, cream = A(186, 30, 128), A(255, 86, 168), A(255, 176, 212), A(255, 244, 246)
    h = Hair(91)                                            # the mane streams back in the wind, laid along the lines of the carved one
    from _blocks import F
    root = F.curve([(0, -2.30, 10.05), (0, -1.95, 9.45), (0, -1.75, 8.60), (0, -1.70, 7.60), (0, -1.45, 6.80), (0, -1.05, 6.30)], 40)
    h.got.append(tube([(0, -2.35, 10.15), (0, -1.94, 9.55), (0, -1.76, 8.65), (0, -1.70, 7.65), (0, -1.40, 6.75), (0, -.95, 6.25)], [.26, .46, .54, .54, .50, .20], [wine] * 6, n=8, m=11))
    for angle, count, long, wide in ((118, 8, 2.1, .27), (84, 10, 3.0, .29), (50, 10, 3.7, .30), (20, 10, 4.3, .30)):
        for i in range(count):
            u, g = (i + (.5 if angle in (118, 50) else .2)) / count, np.radians(angle)
            q = unit(A(np.sin(g), np.cos(g), .12))
            far = long * np.interp(u, (0, .35, 1), (.86, 1, .62)) * h.r.uniform(.88, 1.10)
            for s in (1, -1):
                w = q * A(s, 1, 1)
                p = o.stream(A(root[int(u * 39)]) + w * A(1, .9, 0) * np.interp(u, (0, .3, .8, 1), (.34, .50, .50, .34)), w, far, float(np.interp(u, (0, 1), (.42, -.10))), .45 * (-1) ** i)
                h.lock(p, w + A(0, 0, .25), wide * h.r.uniform(.9, 1.12), (wine, rose, blush, cream), 1.0, .22, .13)
    add(a, "Mane", *h.got)
    h = Hair(92)
    h.brush([(0, 2.30, 5.30), (0, 3.10, 5.40), (0, 3.95, 6.05), (0, 4.45, 7.20), (0, 4.70, 8.50)], [.26, .46, .60, .58, .42, .14],
            [(.02, 7, 1.5, .30, .27, (wine, rose, rose)), (.16, 9, 1.8, .46, .30, (wine, rose, rose)), (.32, 9, 1.9, .54, .30, (wine, rose, blush)), (.50, 9, 1.9, .50, .30, (rose, blush, cream)), (.68, 8, 1.7, .40, .28, (rose, blush, cream)), (.84, 6, 1.4, .24, .25, (blush, cream, cream))], wine, full=(1.55, 1.90, 1.70))
    add(a, "Tail", *h.got)
    lilac = A(196, 170, 232)
    h = Hair(93)
    h.skirt(-1.90, 6.72, .94, .94, 16, .95, .25, (lilac, blush, cream), .16)
    add(a, "Body", *h.got, puffs([((0, .55, 6.02), (.82, .84, .30)), ((.64, .26, 5.96), (.42, .50, .24)), ((-.64, .26, 5.96), (.42, .50, .24)), ((.50, .98, 5.96), (.44, .40, .22)), ((-.50, .98, 5.96), (.44, .40, .22))], .13, (255, 250, 254), (240, 176, 216)))
    f, j = a.b.head, a.b.jaw
    h = Hair(94)                                            # a crest between the ears, the beard
    h.crest([f.at((0, -.20, .56)), f.at((0, .10, .58)), f.at((0, .40, .46))], 5, (.70, .95, .80), (.55, .75, .80), .20, (wine, rose, blush, cream), (0, -.20, .20), .7)
    add(a, "Head", *h.got)
    h = Hair(95)
    h.tuft(j.at((0, -.92, -.34)), (0, .02, -1), (0, -1, 0), 5, 1.25, .17, (rose, blush, cream), .06, -.05)
    add(a, "Jaw", *h.got)
    for t, (_, _, _, foot) in o.LEGS.items():               # the clouds it walks on
        x, y = foot[0], foot[1]
        z = a.b.low
        add(a, "Shin" + t, puffs([((x + dx, y + dy, z + .28), r) for dx, dy, r in ((0, .06, (.62, .70, .28)), (.10, -.62, (.44, .36, .24)), (-.58, -.06, (.34, .46, .22)), (.60, .06, (.34, .46, .24)), (-.08, .72, (.42, .32, .22)))], .13, (255, 250, 254), (240, 176, 216)))
    for t in o.LEGS:                                        # the cuffs hung round the legs like hoops
        n = "Shin" + t
        a.out(n, [i for g in a.pieces(n) if .85 < g[1][2] < 2.2 and min(g[3][:2] - g[2][:2]) > .8 for i in g[0]])
        if t[0] == "F":
            seat(a, n, (-9, -9, .6), (9, 9, 1.8), (0, -1, 0), gap=.10)
        cuff(a, t, .72 if t[0] == "F" else .62, .32, ((86, 50, 176), (255, 200, 62), (255, 232, 138)), False, .06, .05)
    for t, s in (("L", 1), ("R", -1)):
        for n in ("LegF", "LegH"):
            seat(a, n + t, (.9 if s > 0 else -9, -9, 4.1) if n == "LegF" else (-9, -9, 4.1), (9 if s > 0 else -.9, 9, 9) if n == "LegF" else (9, 9, 9), (s, 0, 0))
        seat(a, "LegF" + t, (-9, -9, 2.8), (9, 9, 4.0), (0, -1, 0))
    seat(a, "Body", (-.9, -9, 4.0), (.9, -2.2, 6.8), (0, -1, 0), ["Body"], turn_=False)


ALL["RadiantLlama"] = radiant_llama
SHAPE["RadiantLlama"] = dict(Body=_llama_body, Neck=lambda: [neck((0, -1.24, 5.70), (0, -2.18, 7.20), (.84, .92, .88), (.66, .70, .70), rows=3, before=.25), neck((0, -2.20, 7.00), (0, -2.58, 9.85), (.62, .66, .66), (.50, .54, .54), rows=4, before=.1)])

# ---- KrampusRam
GONE["KrampusRam"] = [("Body|Arm.|Fore.|Leg.|Shin.", "pelt"), ("Jaw", "lock"), ("Mane", ".*"), ("Tail", "strands"), ("Head", "None", lambda V: np.abs(V[:, 0]).max() > 1.6)]


def _krampus_shin(s):
    def make():
        y = -.36 if s > 0 else .30
        k, w, f = A(.92 * s, -.42 + y * .7, 1.72), A(.90 * s, .42 + y, .98), A(.96 * s, .06 + y, .34)
        return [limb(k, w, [(0, .5, .40, .42, .42, .44), (.5, 1.12, .32, .34, .34, .36)], [(.06, .56, .50, .32, .34)], .74, .20, 1.6), limb(w, f, [(0, .34, .33, .35, .33, .40), (.34, 1.05, .30, .32, .32, .32)], (), .74, .16, 1.4)]
    return make


def krampus_ram(a):
    o, f = own(), a.b.head
    ice, white = A(150, 178, 226), A(248, 252, 255)
    frost, night, coat, top = (ice, white, white), A(44, 32, 70), A(98, 78, 136), A(150, 126, 190)
    h = Hair(101)                                           # a thick collar of white fur over the shoulders, a hem of it at the back
    h.skirt(.10, 4.82, 1.86, 1.34, 30, .92, .27, frost, .16)
    h.skirt(.04, 5.14, 1.66, 1.20, 27, .88, .26, frost, .18)
    h.skirt(-.06, 5.40, 1.34, 1.02, 22, .74, .24, frost, .18)
    h.skirt(.20, 2.10, 1.50, 1.62, 26, .62, .22, frost, .12, bare=lambda g, y: abs(g) < 104)
    add(a, "Body", *h.got)
    for tag, (s_, e, w, *_) in o.ARMS.items():
        s = 1 if tag == "L" else -1
        s_, e, w = A(s_), A(e), A(w)
        h = Hair(102 + s)
        h.pelt(s_ + A(0, 0, .30), e, .66, .50, (.10, .32, .54, .74), 11, .84, .21, (night, coat, top), .45)
        add(a, "Arm" + tag, *h.got)
        h = Hair(105 + s)
        h.pelt(e, w, .50, .44, (-.10, .10), 10, .50, .17, (night, coat, top), .25 if s > 0 else .40)
        add(a, "Fore" + tag, *h.got)
    for tag, x, y in (("L", 1, -.36), ("R", -1, .30)):
        p, k = A(.62 * x, .34, 2.35), A(.92 * x, -.42 + y * .7, 1.72)
        h = Hair(108 + x)
        h.pelt(p + A(.06 * x, 0, .16), k + A(0, 0, -.10), .66, .52, (.08, .40, .72), 12, .82, .22, (night, coat, top), .75)
        add(a, "Leg" + tag, *h.got)
        h = Hair(111 + x)
        feathers(h, (.96 * x, .10 + y, .66), .30, 13, .52, .14, frost, 170, .16)
        add(a, "Shin" + tag, *h.got, *hooves(.96 * x, -.02 + y, .54, .56, .46, (74, 66, 112), 0, 6 * x))
    h = Hair(114)                                           # the beard, the mane down the nape, the tail
    j = a.b.jaw
    h.tuft(j.at((0, -1.02, -.36)), (0, .16, -1), (0, -1, 0), 7, 1.75, .17, frost, .03, -.06)
    h.tuft(j.at((0, -1.26, -.34)), (0, .10, -1), (0, -1, 0), 5, 1.45, .16, frost, .03, -.04)
    add(a, "Jaw", *h.got)
    h = Hair(115)
    h.crest([f.at(p) for p in ((0, -.34, .62), (0, -.02, .74), (0, .34, .66), (0, .66, .36))], 11, (.34, .52, .44), (.75, 1.0, 1.05), .20, (night, coat, top), (0, -.18, .18, -.36, .36), .8)
    add(a, "Mane", *h.got)
    h = Hair(116)
    h.brush([(0, .86, 2.46), (0, 1.16, 2.16), (0, 1.36, 1.80), (0, 1.50, 1.44), (0, 1.58, 1.16)], [.18, .20, .18, .15, .12, .05], [(.05, 7, .80, .20, .16, (night, coat, top)), (.40, 7, .85, .22, .16, (night, coat, top))], coat)
    add(a, "Tail", *h.got)
    u = np.linspace(0, 1, 14)                               # the horns: the same two coils, round and ringed
    phi, q = np.radians(-38 + 440 * u), 1.02 - .62 * u
    path = f.at((.30, -.16, .46)) + np.c_[.02 + 1.44 * u ** 1.15, .62 + np.sin(phi) * q, -.78 + np.cos(phi) * q]
    for s in (1, -1):
        add(a, "Head", horn(path * A(s, 1, 1), .45, .04, [(112, 72, 66), (150, 104, 84), (196, 150, 112), (236, 204, 156), (255, 244, 220)], 13, 40, 9, (1, 0, 0), 1.5, .13))
    for tag, (_, e, w, *_) in o.ARMS.items():               # the cuffs were half in the skin of the forearm
        e, w = A(e), A(w)
        n = "Fore" + tag
        a.out(n, [i for g in a.pieces(n) if len(g[0]) == 96 for i in g[0]])
        c, d = e + (w - e) * .74, unit(w - e)
        pts = np.vstack([g.corners() for g in ST.grids(CLAY[0], n)])
        a.b.put(n, strap(pts[np.linalg.norm(pts - c, axis=1) < .95], c, d, .40, ((132, 74, 46), (246, 184, 60), (255, 230, 136)), .06, .05)[0], studs=False)
    belt = next(g for g in a.pieces("Body") if len(g[0]) == 168)                                                # the coat had swallowed pieces of the belt
    a.out("Body", belt[0])
    gold, leather = (246, 184, 60), (132, 74, 46)
    a.b.put("Body", strap("Body", (0, .3, 2.64), (0, .16, 1), .42, (leather, gold, (255, 230, 136)), .08, .06)[0], studs=False)
    seat(a, "Body", (-.35, -1.2, 2.2), (.35, -.3, 2.9), (0, -1, 0), ["Body"], gap=.14)


ALL["KrampusRam"] = krampus_ram
SHAPE["KrampusRam"] = dict(ShinL=_krampus_shin(1), ShinR=_krampus_shin(-1))

# ---- BalloonPiglet
LEGS["BalloonPiglet"] = dict(calm=1, lames=1, out=1.62, hout=1.38, a=.92, d=1.0, up=.92, back=.24, rk=.98, rc=1.05, hoof=1.0, hoof_high=1.0)


def _piglet_body():
    return [trunk([(-2.52, 1.06), (-2.04, 1.06), (-2.03, 1.30), (-.36, 1.30), (-.26, 1.14), (1.30, 1.08), (1.90, 1.02), (2.36, .70)], [(-2.52, 1.86), (-1.00, 1.80), (.20, 1.80), (1.20, 1.86), (2.36, 2.22)],
                  [(-2.52, 3.80), (-2.00, 4.16), (-1.20, 4.34), (-.40, 4.18), (.40, 3.84), (1.30, 3.54), (2.00, 3.38), (2.36, 3.06)], 2.2)]


def balloon_piglet(a):
    o = own()
    brown, gold, light = (100, 48, 64), (236, 176, 60), (255, 226, 130)
    for _ in range(2):                                      # both belts of the harness and the cuffs, tight on the slimmer body
        a.out("Body", next(g for g in a.pieces("Body") if np.ptp((g[2][0], g[3][0])) > 1.9)[0])
    a.b.put("Body", *[strap("Body", (0, y, 2.8), (0, 1, 0), .24, (brown, gold, light), .05, .04)[0] for y in (.32, 1.18)], studs=False)
    for t, s in (("L", 1), ("R", -1)):
        for n in ("LegF", "LegH"):
            seat(a, n + t, (-9, -9, 0), (9, 9, 9), (s, 0, 0))
        seat(a, "Body", (.9 if s > 0 else -9, -.2, 2.4), (9 if s > 0 else -.9, 1.7, 3.6), (s, 0, 0), ["Body"], turn_=False)
    for t in o.LEGS:
        cuff(a, t, .62 if t[0] == "F" else .50, .30, (brown, gold, light), None, .06, .05)
    f = a.b.head
    seat(a, "Head", f.at((0, -.42, .70)) - A(.7, .75, .75), f.at((0, -.42, .70)) + A(.7, .75, .75), f.R @ unit(A(0, -.62, 1.0)), turn_=False)        # the stone on the brow was half in the skin


ALL["BalloonPiglet"] = balloon_piglet
SHAPE["BalloonPiglet"] = dict(Body=_piglet_body)

# ---- GravitonHippo
SHAPE["GravitonHippo"] = {}


def graviton_hippo(a):
    """the plates of the temple stood beside its legs"""
    for t, s in (("L", 1), ("R", -1)):
        for n in ("LegF", "LegH"):
            seat(a, n + t, (-9, -9, 0), (9, 9, 9), (s, 0, 0), slope=True, level=.62)


ALL["GravitonHippo"] = graviton_hippo

# ---- CapricornSeagoat
SHAPE["CapricornSeagoat"] = {}


def capricorn_seagoat(a):
    """its mane of breakers was a row of white boards: now waves of hard locks, sea below and foam at their crests"""
    f = a.b.head
    a.out("Mane", range(len(a.parts["Mane"].faces)))
    a.out("Body", [i for g in a.pieces("Body") if g[1][1] > .6 and g[1][2] > 2.2 and len(g[0]) > 9 for i in g[0]])
    deep, aqua, foam = A(0, 92, 124), A(60, 206, 200), A(246, 254, 255)
    h = Hair(121)
    line = [f.at((0, .06, .52)), f.at((0, .42, .34)), f.at((0, .62, -.10)), (0, .30, 5.10), (0, .55, 4.30), (0, .80, 3.40), (0, 1.12, 2.55)]
    h.crest(line, 23, (.62, .86, .60), (1.05, 1.20, 1.0), .25, (deep, aqua, foam, foam), (0, -.24, .24), 1.3)
    h.crest(line[1:6], 15, (.34, .46, .34), (1.05, 1.25, 1.0), .25, (deep, aqua, foam), (0, -.46, .46), 1.5)
    add(a, "Mane", *h.got)


ALL["CapricornSeagoat"] = capricorn_seagoat

# ---- DustArmadillo
SHAPE["DustArmadillo"] = {}


def dust_armadillo(a):
    """a crater hung off the end of its shell, the plates stood beside the legs"""
    for n in ("Body", "BodyGlow"):
        a.out(n, a.pick(n, (-.7, 1.7, 4.0), (.7, 3.4, 6.0)))
    for t, s in (("L", 1), ("R", -1)):
        a.move("LegH" + t, (-9, -9, 0), (9, 9, 9), (0, .04, -.14))      # clear of the shell
        for n in ("LegF" + t, "LegH" + t):                  # the leg under them runs outwards like a tent
            seat(a, n, (-9, -9, 0), (9, 9, 9), (s, 0, 0), slope=.20, level=.80, gap=.0 if n[3] == "F" else .12)
        seat(a, "ShinF" + t, (-9, -9, .5), (9, 9, 9), (0, -1, 0))


ALL["DustArmadillo"] = dust_armadillo

# ---- LavaTortoise
SHAPE["LavaTortoise"] = {}


if PID in SHAPE:
    _patch()
if PID == "QuasarPangolin":
    import _fit as _f
    _f.KEEP[PID] = (*_f.KEEP.get(PID, ()), "ForeL", "ForeR")            # the gold rings on its claws were torn


def quasar_pangolin(a):
    """corners of the skull came through the scales of the brow as splinters"""
    f, p = a.b.head, a.parts["Head"]
    low = set()
    for i, g in enumerate(p.faces):
        c = np.mean(np.reshape(p.cols[i], (-1, 3)), 0)
        if c[0] > c[2] + 20:                                # skin, not armour
            low |= {k for k in g if (lambda q: abs(q[0]) < .42 and q[1] < .3 and q[2] > .42)((A(tuple(p.verts[k])) - f.o) @ f.R / f.k)}
    for k in low:
        p.verts[k] = type(p.verts[k])(A(tuple(p.verts[k])) - f.R @ A(0, -.05, .16) * f.k)


ALL["QuasarPangolin"] = quasar_pangolin
