"""_fix_made: insects, golems, machines and slimes after the audit of all 141 (30 December). They wear their skeleton outside and are not made of fur, so none of them has steps (docs/VOXEL_LOOK.md, 8d).
Two things stood in the way of that on every one of them, and are put right here for this group only (the last lines):
    their eyes lay in two boxes that were set before the head, so that every head looked like a cube         -> eye(): a low almond frame that grows out of the head, one brow that runs to a point
    every knee, stone and shoulder was a sharp box: the builder takes the broken edges off all blocks        -> add(): a block keeps its cut edges, as one closed piece
ALL, HAIR, OWN as _step.py wants them."""
import re
import sys

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import _blocks as K
import _fine as X
import _fit
import _voxel as V_

A = np.array
st = sys.modules["__main__"]                                # _step.py; later the creature's own file has that name
MINE = ("CloverLadybug CloudSlime CoilSnail OrbitDrone LunaMoth CraterGolem NovaCaterpillar HoverBot CyberAlien PhotonMantis AmbrosiaBee HerculesBeetle ScorpioScorpion LanternFirefly LeafsailAnt "
        "LoomSpider SunScarab BlizzardTitan").split()
OWN = {n: dict(smooth=".|Ear", wide=1, crisp=1) for n in MINE}
ALL, HAIR = {}, {}
for _n in ("LanternFirefly", "PhotonMantis", "SunScarab"):      # their glass and their feathers run from one colour into the next
    OWN[_n]["crisp"] = 0
OWN["OrbitDrone"].update(great=1, eye=1.2)
OWN["HoverBot"].update(eye=1)
OWN["CloverLadybug"].update(rim=.024)                       # broad white rims looked like a pair of glasses
FLARE = dict(out=1.22, back=.34)                            # the frame of an eye: how much wider it gets towards the head, how deep it goes


def eye(e, coat, brow, lid, dark, fall=5, slant=0, s=1.0, almond=True):
    """stands for eye_blocks() of _step.py"""
    s *= st.HOW.get("eye", 1)
    if st.HOW.get("fierce"):
        slant, fall = min(slant, -14), min(fall, -16)
    st.EYES.append(dict(e=e, coat=coat, brow=brow, lid=lid, dark=dark, fall=fall, slant=slant, s=s, pit=(.10, st.HOW.get("rim", .040))))        # the last: how broad the flat edge round it is
    if brow:                                                # low at the nose, high at the temple, thick in its middle
        t = np.tan(np.radians(-fall))
        at = lambda x, y, z: e.at(A((x + .05, y, .285 + (x + .10) * t + z)) * s)                                  # noqa: E731
        e.clay.tube(e.part, [at(-.40, -.02, -.01), at(-.24, -.11, -.01), at(.08, -.11, .0), at(.34, -.05, .02), at(.56, .08, .07)], [(q * s * e.k, w * s * e.k) for q, w in ((.055, .055), (.085, .075), (.080, .070), (.055, .050), (.012, .012))],
                    e.R @ A((0, 0, 1.0)), brow, twin=e.twin)


def buried(parts, places, look, most):
    """stands for buried() of _step.py: here nothing of the head may stand before the eye, not a fifth of it as there; it comes out until all of it is seen"""
    v, f = [], []
    for n, p in parts.items():
        if p.kind != "lid" and p.faces and n.startswith("Head"):
            f += [tuple(i + len(v) for i in q) for q in p.faces]
            v += [tuple(q) for q in p.verts]
    if not f:
        return 0.0
    tree, deep = BVHTree.FromPolygons(v, f), []
    for q in places:
        hit = tree.ray_cast(Vector(q + look * most), Vector(-look), most)
        deep.append(0.0 if hit[0] is None else most - hit[3])
    deep = [d for d in deep if d < .22 / .55 * most]        # a horn, a crown: they are where they are
    far = max(deep, default=0.0)
    return far + .012 if far > .01 else 0.0


def halves(q, d):
    """a polygon cut where d (a number for each corner) changes its sign -> the piece above 0, the piece below"""
    up, low = [], []
    for i in range(len(q)):
        j = (i + 1) % len(q)
        (low if d[i] < 0 else up).append(q[i])
        if d[i] * d[j] < 0:
            m = q[i] + (q[j] - q[i]) * d[i] / (d[i] - d[j])
            up.append(m), low.append(m)
    return A(up).reshape(-1, 3), A(low).reshape(-1, 3)


def clear(parts, e, rim, at, look, deep):
    """stands for clear() of _step.py: the skin of a smooth head is a few large faces, so the hollow is cut out of them; there a face went or stayed as a whole, and its corners stood before the eye"""
    _clear({n: p for n, p in parts.items() if p.kind != "part"}, e, rim, at, look, deep)
    o = at(0, 0, 0)
    x, z = at(1, 0, 0) - o, at(0, 1, 0) - o
    c = rim.mean(0)
    for n, p in parts.items():
        if p.kind != "part" or not n.startswith(e["part"]):
            continue
        F, C, U = [], [], []
        for f, col, uv in zip(p.faces, p.cols, p.uvs):
            q = A([tuple(p.verts[i]) for i in f]) - o
            q = np.c_[q @ x / (x @ x), q @ z / (z @ z), q @ look / e["k"]]                                      # across, down, before
            if (q[:, :2].min(0) > rim.max(0)).any() or (q[:, :2].max(0) < rim.min(0)).any() or q[:, 2].max() < -deep - .02 or q[:, 2].min() > .03:
                F.append(f), C.append(col), U.append(uv)
                continue
            left, out = q, []
            for a, b in zip(rim, np.roll(rim, -1, 0)):
                left, rest = halves(left, ((b - a)[0] * (left[:, 1] - a[1]) - (b - a)[1] * (left[:, 0] - a[0])) * np.sign(np.cross(b - a, c - a)))
                out.append(rest)
                if len(left) < 3:
                    break
            if len(left) > 2:                               # over the hollow: what lies behind its floor and what stands far before it stays, also of a face that slants through it
                left, rest = halves(left, left[:, 2] + deep + .02)
                out.append(rest)
            if len(left) > 2:
                left, rest = halves(left, .03 - left[:, 2])
                out.append(rest)
            if len(left) < 3:
                F.append(f), C.append(col), U.append(uv)
                continue
            out = [w for w in out if len(w) > 2]
            tone = np.reshape(col, (-1, 3)).mean(0)
            for w in out:
                k = len(p.verts)
                p.verts += [Vector(o + x * r[0] + z * r[1] + look * r[2] * e["k"]) for r in w]
                for i in range(1, len(w) - 1):
                    F.append((k, k + i, k + i + 1)), C.append(np.tile(tone, (3, 1))), U.append(uv[:1] * 3 if uv else uv)
        p.faces, p.cols, p.uvs = F, C, U


def _flat(c):
    while isinstance(c, list):
        c = c[0]
    return st.flat(c)


def softly(clay, name, was, *a, **k):
    """stands for softly() of _step.py: the dark line of a mouth was a broad black band on a smooth face; half as wide, in the deep tone of the coat"""
    if name == "lipline":
        if st.ARGS[0] == "NovaCaterpillar":                 # its teeth are its mouth: the line hung in the air below the lip
            return None
        a = (*a[:2], [(p * .55, q * .55) for p, q in a[2]], a[3], [tuple(_flat(st.EYES[0]["coat"]) * .60 if st.EYES else c) for c in a[4]], *a[5:])
    return _softly(clay, name, was, *a, **k)


def coat_at(place):
    """the tone that the eye at this place was given for its frame"""
    return _flat(min(st.EYES, key=lambda q: min(np.linalg.norm(q["e"].o * (s, 1, 1) - place) for s in (1, -1)))["coat"])


def funnel(rows, at, look, deep, wide, back, top, skin):
    """stands for funnel() of _voxel.py: the same hollow, but what holds it slants back into the head on all sides"""
    low, rim = V_.pit(rows)
    mid = rim.mean(0)
    n = np.roll(rim, -1, 0) - rim
    n = np.stack([n[:, 1], -n[:, 0]], 1) / np.hypot(*n.T)[:, None]
    n = n + np.roll(n, 1, 0)
    ring = rim + n / (n ** 2).sum(1, keepdims=True) * 2 * wide
    foot, deep_ = mid + (ring - mid) * FLARE["out"], back - FLARE["back"]
    out, m, c = [], len(rim), coat_at(at(*mid, 0))
    for j in range(m):
        i = (j + 1) % m
        way = (low[j] + low[i]) / 2 - (rim[j] + rim[i]) / 2
        up = -way[1] / np.hypot(*way)
        out += [([at(*rim[j], top), at(*rim[i], top), at(*low[i], -deep), at(*low[j], -deep)], c * (1.04 if up > .35 else .50 if up < -.35 else .70), 0),
                ([at(*ring[j], top), at(*ring[i], top), at(*rim[i], top), at(*rim[j], top)], c * 1.10, 0),
                ([at(*foot[j], deep_), at(*foot[i], deep_), at(*ring[i], top), at(*ring[j], top)], c * (.80 if up > .35 else 1.04 if up < -.35 else .93), 0)]
    out.append(([at(*p, -deep - .004) for p in low], c * .5, 0))
    q = A(out[-1][0])
    return [(p[::-1], *k) for p, *k in out] if np.cross(q[1] - q[0], q[2] - q[1]) @ look < 0 else out


_add, _clear, _softly = K.Clay.add, getattr(st, "clear", None), getattr(st, "softly", None)


def add(self, part, c, h, rot=(0, 0, 0), tone=None, twin=False, bev=.022, R=None, shift=(0, 0, 0), ghost=False):
    """a block that is large enough to show them keeps its cut edges"""
    h = A(h, float)
    if ghost or min(h) < .07 or any(shift) or re.search(r"(Glow|Face)\d*$", part):
        return _add(self, part, c, h, rot, tone, twin, bev, R, shift, ghost)
    R, c = K.turn(rot) if R is None else A(R, float), A(c, float)
    a = int(np.argmax(h))
    u, w = [i for i in range(3) if i != a]
    b = float(np.clip(bev, .20 * min(h), .42 * min(h)))
    rings = [X.square(c + R[:, a] * t, R[:, u], R[:, w], h[u] - q, h[w] - q, max(b - q * .4, .01)) for t, q in ((-h[a], b), (b - h[a], 0), (h[a] - b, 0), (h[a], b))]
    self.form(part, rings, tone, twin=twin, k=len(self.all) + len(self.forms))


def locks(a, part, rounds, seed=5, short=None):
    """hair in hard wedges, laid as _manes.py lays it for the wolf, round after round on an oval, each over the roots of the next. A round = (middle, across, up, half width, half height, angles in degrees
    from `up`, the way it grows, length, half a lock's width, how far it stands off, how far its tip turns out, colours from root to tip); short(angle) = its share of the length"""
    r = np.random.default_rng(seed)
    for c, x, u, rx, ru, angles, way, long, wide, lift, flick, tones in rounds:
        c, x, u, way, t = A(c, float), X.unit(x), X.unit(u), X.unit(way), np.linspace(0, 1, 5)[:, None]
        for g in angles:
            q = np.radians(g + r.normal() * 3)
            o = X.unit(x * np.sin(q) / rx + u * np.cos(q) / ru)
            big = r.choice((.80, 1.0, 1.0, 1.20)) * r.uniform(.93, 1.07) * (short(g) if short else 1)
            side = np.cross(way, o)
            p = c + x * np.sin(q) * rx + u * np.cos(q) * ru - o * .08 + (way + side * r.normal() * .10) * long * big * t + o * (lift * np.sin(np.pi * np.clip(t * .8, 0, 1)) + flick * t ** 2)
            b = V_.blade(p, wide * (.7 + .3 * big), np.tile(o, (5, 1)), A(tones, float) * r.uniform(.93, 1.07), .11, .28 if r.random() < .7 else .72, .20, r.uniform(.35, 1) * (1 if r.random() < .75 else -1), (1.0, .76, .44), (.74, 1.0, 1.06))
            a.into(part, [([b["V"][f[k]] for k in j], b["C"][[f[k] for k in j]], [(0.0, 0.0)] * 3) for f in b["F"] for j in ([(0, 1, 2), (0, 2, 3)] if len(f) == 4 else [(0, 1, 2)])])


# snug() of _fit.py took a plate on a shin, the craters on two shoulders and the vents of two guns for rings; the cuff of the slime has the measure of its arm already
_fit.KEEP.update(HerculesBeetle=("ShinHL", "ShinHR"), CraterGolem=("ArmL", "ArmR"), HoverBot=("ForeL", "ForeR"), CloudSlime=("ArmL",))
# from the roots to the points; they are laid as they are, without the colouring of _step.py
CREAM, STRAW = ((147, 99, 66), (226, 167, 120), (255, 235, 190)), ((132, 138, 104), (214, 220, 168), (252, 252, 214))
FROST, LION = ((72, 84, 132), (153, 171, 208), (255, 255, 255)), ((104, 44, 34), (190, 92, 46), (250, 172, 88))
ROUND = lambda n, half=180, turn=0.0: [turn + half * (2 * (i + .5) / n - 1) for i in range(n)]                   # noqa: E731


def AmbrosiaBee(a):
    """a ruff in three rounds; the shield stood before its breast"""
    x, y = (1, 0, 0), (0, 1, 0)
    root, low, high = CREAM
    locks(a, "Body", [((0, -.06, 5.16), x, y, 1.26, 1.06, ROUND(19), (0, .03, -1), 1.25, .27, .16, .06, (root, low, low)), ((0, -.10, 5.50), x, y, 1.16, 1.00, ROUND(18, 180, 10), (0, .04, -1), 1.10, .26, .18, .12, (root, low, high)),
                      ((0, -.18, 5.82), x, y, .86, .80, ROUND(15), (0, .05, -1), .92, .24, .24, .20, (low, high, high))])
    for n, s in (("ArmL", 1), ("ArmR", -1)):                # the plates lie on the ruff, not in it
        a.move(n, (.8 if s > 0 else -2, -1, 4.95), (2 if s > 0 else -.8, .8, 6.2), by=(.20 * s, -.02, .10))
    for n in ("ArmL", "ArmLGlow"):
        a.move(n, (.9, -2.6, 3.2), (3.2, -1.62, 5.9), by=(.62, .10, -.25), size=.74, about=(1.82, -1.86, 4.55))


def LunaMoth(a):
    """her ruff in three rounds"""
    x, y = (1, 0, 0), (0, 1, 0)
    root, low, high = STRAW
    locks(a, "Body", [((0, .04, 5.04), x, y, 1.0, .88, ROUND(17), (0, .03, -1), 1.20, .23, .15, .10, (root, low, low)), ((0, -.06, 5.36), x, y, .92, .82, ROUND(17, 180, 11), (0, .04, -1), 1.08, .22, .19, .15, (root, low, high)),
                      ((0, -.18, 5.66), x, y, .70, .64, ROUND(15), (0, .05, -1), .92, .20, .22, .20, (low, high, high))])


def BlizzardTitan(a):
    """a beard that a storm would have: three falls of ice from cheek to cheek, dark at the roots, white at the points. The old one was a thin grey fringe"""
    x, y = (1, 0, 0), (0, -1, 0)
    root, low, high = FROST
    locks(a, "Jaw", [((0, -1.05, 6.98), x, y, .92, .98, ROUND(11, 92), (0, -.08, -1), 2.15, .30, .16, .10, (root, low, low)), ((0, -1.05, 7.06), x, y, .98, 1.12, ROUND(10, 88, 5), (0, -.10, -1), 1.75, .28, .20, .14, (root, low, high)),
                     ((0, -1.05, 7.12), x, y, .96, 1.20, ROUND(8, 78), (0, -.12, -1), 1.15, .25, .22, .18, (low, high, high))], short=lambda g: 1 - .55 * (abs(g) / 92) ** 1.4)


def HerculesBeetle(a):
    """the skin of the lion has its mane: before, it was a smooth orange hump with a few leaves"""
    lean, x = K.turn((-13, 0, 0)), (1, 0, 0)                # its body leans back about this place (LEAN, ABOUT in its own file)
    at, u = (lambda y, z: lean @ (A((0, y, z)) - (0, .8, 2.0)) + (0, .8, 2.0)), lean @ A((0, 0, 1.0))                # noqa: E731
    way = lambda up: lean @ A((0, 1.0, up))                                                                      # noqa: E731
    root, low, high = LION
    locks(a, "Mane", [(at(-.20, 2.55), x, u, 1.62, 1.22, ROUND(13, 100), way(-.10), 1.45, .30, .20, .04, (root, low, low)), (at(-.60, 2.62), x, u, 1.62, 1.24, ROUND(15, 112), way(-.08), 1.45, .29, .24, .08, (root, low, high)),
                      (at(-1.0, 2.74), x, u, 1.48, 1.18, ROUND(15, 122), way(-.04), 1.35, .27, .28, .14, (root, low, high)), (at(-1.32, 2.94), x, u, 1.18, 1.02, ROUND(14, 135), way(0), 1.15, .25, .30, .30, (low, high, high)),
                      (at(-1.52, 3.14), x, u, .92, .82, ROUND(13, 145), way(.05), .80, .21, .26, .48, (low, high, high))])


def CloudSlime(a):
    """its clouds were grey as stones"""
    for n in ("Crown", "PuffL", "PuffR"):
        a.parts[n].cols = [np.minimum(A(c, float) * 1.16, 246) for c in a.parts[n].cols]


def LanternFirefly(a):
    """the shield stood before its breast and its lantern"""
    for n in ("ForeL", "ForeLGlow"):
        a.move(n, (1.2, -3, 2.8), (4, -1.45, 7), by=(.62, .10, -.05), size=.80, about=(2.45, -1.80, 5.05))


def LoomSpider(a):
    """the crown covered the lower half of the web; _hover.py had taken the light of the two small eyes on the forehead along with it (moved by `by`, 9/10 of its size): they get it back"""
    V = np.vstack([A([tuple(a.parts[n].verts[i]) for f in a.parts[n].faces for i in f]) for n in ("Crown", "CrownGlow")])
    o, by = (V.min(0) + V.max(0)) / 2, A((0, -.28, .34))
    a.b.part("HeadGlow", "Head", "glow", "glow", (0, 0, 0), a.parts["CrownGlow"].glow)
    a.into("HeadGlow", [([(A(v) - o) / .9 + o - by for v in q], c, u) for q, c, u in a.out("CrownGlow", a.pick("CrownGlow", (-9, -9, 0), (9, 9, 6.6)))])
    a.lift("Crown", (0, -.10, -.18), size=.80)


ALL.update({n: f for n, f in list(globals().items()) if n in MINE and callable(f)})
if getattr(st, "ARGS", None) and st.ARGS[0] in MINE:
    st.eye_blocks, st.buried, st.clear, st.softly, V_.funnel, K.Clay.add = eye, buried, clear, softly, funnel, add
