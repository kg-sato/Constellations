"""PiscesTwins in the MIX look: both heads are built as heads (the twin's parts carry a head's name while the cubes are made), sails in clean panels with rays,
keeled scales, and under each collar a pearl in the colour of the other fish"""
import importlib.util
import json
import os

import numpy as np
from mathutils import Vector

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.0
LEAN = 3
TILT = {"Head": 6, "Jaw": 30, "HeadT": -6, "JawT": 18}
NAMES = {"TwinHead": "HeadT", "TwinHeadFace": "HeadTFace", "TwinHeadGlow": "HeadTGlow", "TwinJaw": "JawT", "TwinJawFace": "JawTFace"}
A = np.array
BACK = {new: old for old, new in NAMES.items()}


def rename(b, names):
    parts = b.pet.parts
    for old, new in names.items():
        p = parts.pop(old)
        p.name, parts[new] = new, p
        b.pet.order[b.pet.order.index(old)] = new
        for q in parts.values():
            if q.parent == old:
                q.parent = new


def sail(roots, tips, r, skin, bone, sag=.26, dots=None, over=1.12):
    """a fin like a folding screen: two panels between each pair of rays, the outer one light, a bright hem; same arguments as _gear.sail"""
    R, T = A(roots, float), A(tips, float)
    n = X.unit(sum(np.cross(T[i] - R[i], R[i + 1] - R[i]) for i in range(len(R) - 1)) + 1e-9)
    q, c = [], []
    ramp = lambda t: F.ramp(skin, float(t))                                                                      # noqa: E731
    for i in range(len(R) - 1):
        m = (T[i] + T[i + 1]) / 2 + ((R[i] + R[i + 1]) / 2 - (T[i] + T[i + 1]) / 2) * sag
        a, z = R[i] + (T[i] - R[i]) * .55, R[i + 1] + (T[i + 1] - R[i + 1]) * .55
        k = (a + z) / 2
        for line, t in (((R[i], a, k, z, R[i + 1]), .38), ((a, T[i], m, k), .70), ((k, m, T[i + 1], z), .82)):
            up, lo = [p + n * r * .32 for p in line], [p - n * r * .32 for p in line]
            for j in range(len(line)):
                e = (j + 1) % len(line)
                if j + 1 < len(line) or len(line) == 5:
                    q.append(A([lo[j], lo[e], up[e], up[j]]))
                    c.append(ramp(1))
            q += [A(up), A(lo[::-1])]
            c += [ramp(t), ramp(t) * .92]
    skin_ = F.Skin([x.view(X.Kept) for x in q], [np.clip(x, 0, 255) for x in c])
    rays = []
    for p, e in zip(R, T):
        d = X.unit(e - p)
        s = X.unit(np.cross(d, n))
        rays.append(X.rings([X.ring_of(4, p + (e - p) * t, s, n, r * w) for t, w in ((-.04, 1.25), (.5, .95), (1.0, .60), (over, .06))], [F.ramp(bone, .25), F.ramp(bone, .6), F.ramp(bone, 1)]))
    return X.join(skin_, *rays)


def light(f):
    """a function of _gear whose pieces stay as they are: no bevels"""
    def make(*a, **k):
        s = f(*a, **k)
        return F.Skin([np.asarray(q).view(X.Kept) for q in s.q], s.c)
    return make


def again(b, pid, **gear):
    """builds the creature once more with other pieces of _gear (sail=..., fin=...): with the first ones there is no room for a good head"""
    import _gear as G
    from beasts import _gear as twin
    was = [(m, k, getattr(m, k)) for m in {G, twin} for k in gear]
    for m, k, f in was:
        setattr(m, k, gear[k] or light(f))
    spec = importlib.util.spec_from_file_location("carved", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "beasts", pid + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    new, pet = mod.build(), b.pet
    pet.parts.clear()                                       # the same lists as before: the step counts in them
    pet.parts.update(new.pet.parts)
    pet.order[:] = new.pet.order
    b.__dict__.update({k: v for k, v in new.__dict__.items() if k not in ("pet", "game")})
    for p in pet.parts.values():
        p.pet = pet
        if p.kind == "part" and p.pivot is None and p.verts:
            w = A([tuple(q) for q in p.verts])
            p.pivot = Vector((w.min(0) + w.max(0)) / 2)
    for m, k, f in was:
        setattr(m, k, f)


def before(b):
    again(b, "PiscesTwins", sail=sail, scales=None, fin=None)
    rename(b, NAMES)
    X.drop(b, "CordGlow", lambda m, c: abs(m[0]) < .3 and abs(m[2] - 3.95) < .3 and m[1] < 0)


def dress(b, M):
    rename(b, BACK)
    b.game = json.load(open(os.path.join(F.ROOT, "assets", "models", "Beasts", "PiscesTwins.json")))["game_height"]      # the builder measures it from its pieces
    for part, at, stone in (("Body", (1.40, -1.62, 5.45), (255, 122, 150)), ("Twin", (-1.45, -2.02, 2.30), (48, 214, 200))):
        p = M[part].face(at, (0, 0, -1))
        b.put(part, X.link(p + (0, -.02, -.06), (0, 0, 1), (0, -1, 0), .34, .30, .055, "gold"), studs=False)
        b.put(part, *X.jewel(p + (0, -.06, -.46), (0, -1, 0), .20, stone, "gold", 8, long=1.15), studs=False)
    n = 24                                                  # the cord: one rope of light, twisted, through both collars
    ro = []
    for i in range(n):
        o = A((np.sin(2 * np.pi * i / n), 0, np.cos(2 * np.pi * i / n)))
        ro.append(X.ring_of(4, A((0, -1.55, 3.95)) + o * 2.30, o, A((0, 1.0, 0)), .155, .155, turn=i * .5))
    b.put("CordGlow", X.rings(ro, [(255, 222, 104)], loop=True), studs=False)
    for name in ("Head", "HeadT"):                          # nostrils for the one whose front the step took for a nose
        B = M[name]
        g = B.snout
        if not g or g["nosed"]:
            lo, hi = B.box(-9, 9, lambda p: p[:, 1] < B.lo[1] + 5 * B.h)
            lo, hi = (A((g["x0"], g["y0"], g["z0"])), A((g["x1"], 0, g["z1"]))) if g else (lo, hi)
            w, t = hi[0] - lo[0], hi[2] - lo[2]
            for e in (-1, 1):
                b.put(BACK.get(name, name), X.seat(X.hole(((lo[0] + hi[0]) / 2 + e * .25 * w, lo[1], hi[2] - .36 * t), (0, -1, 0), min(.10 * w, .12 * t), (88, 236, 222), 22 * e), B), studs=False)
