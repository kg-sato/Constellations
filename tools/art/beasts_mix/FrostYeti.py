"""FrostYeti in the MIX look: a jaw that opens as in the carved one, whole hands, forged shackles with a lock on both wrists with torn chains, iron bands on the horns; a coat of fewer,
clean locks"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "round", 1.0, 1.15
TILT = {"Head": 6, "Jaw": 36}
SLIM = {"lock": .92}
A = np.array
SKIN, PALE = (74, 102, 190), (118, 152, 228)
P, K = A((0, -1.42, 5.30)), 1.55
at = lambda *p: F.turn((6, 0, 0)) @ A(p, float) * K + P                                                          # noqa: E731
ARMS = {"L": ((2.85, .10, 3.60), (2.72, -.85, 2.22), (.05, -.25, -1)), "R": ((-3.05, -.35, 3.75), (-3.10, -2.05, 4.55), (.10, -.80, .62))}
iron = lambda col: col[0] > 1.25 * col[2] or max(col) - min(col) < 62 and max(col) < 215                         # noqa: E731
HORN = ((.46, .05, .42), (.98, .12, .52), (1.36, -.08, .92), (1.34, -.36, 1.50), (1.08, -.52, 1.92))
X.STEPS["lock"] = (0, .45)                                  # a block and a long smooth tip
LEAN = 3                                                    # the coat takes most of the triangles: everything small is lean, only the locks and the eyes are not
SIZE = {"Body": 1.2, "ArmL": 1.2, "ArmR": 1.2}


def richer(fn, lean):
    """fn as if the creature were at this step of saving"""
    def with_(*a, **k):
        was, X.LEAN[0] = X.LEAN[0], lean
        try:
            return fn(*a, **k)
        finally:
            X.LEAN[0] = was
    return with_


WHITE = [(0, (142, 166, 224)), (.30, (198, 216, 248)), (.70, (222, 236, 255)), (1, (246, 251, 255))]      # its coat stays white: a block shows the colour of its middle
_tuft = richer(X.tuft, 1)
X.tuft = lambda path, out, wide, high, shape, colours, *a, **k: _tuft(path, out, wide, high, shape, WHITE, *a, **k)
X.eyes = richer(X.eyes, 2)


def before(b):
    for tag in "LR":                                        # the old straps
        X.drop(b, "Fore" + tag, lambda mid, col: iron(col))
    X.drop(b, "Body", lambda mid, col: abs(mid[0]) > 1.30 and 2.5 < mid[2] < 4.2)                  # locks that lie behind the arms and under the belly
    for tag in "LR":
        X.drop(b, "Leg" + tag, lambda mid, col: mid[2] > 1.30)
    X.drop(b, "Head", lambda mid, col: col[2] > col[0] + 45 and abs(mid[0]) > .55 * K)                            # the old horns
    p = b.pet.parts["Head"]                                 # one calm blue for its face, a lighter one on the ridges
    p.cols = [(SKIN if c[2] < 205 else PALE) if u and c[2] > 120 else c for c, u in zip(p.cols, p.uvs)]


def dress(b, M):
    for tag, (elbow, wrist, down) in ARMS.items():
        e, w, down = A(elbow), A(wrist), X.unit(down)
        d = X.unit(w - e)
        c = w + d * .10
        b.put("Fore" + tag, X.shackle(c, d, .70, .46, "iron", (0, -1, 0) if tag == "L" else (0, -.3, 1)), studs=False)
        # fingers from the palm to the root of each claw
        part = b.pet.parts["Fore" + tag]
        v = A([tuple(q) for q in part.verts])
        palm = w + down * .62
        for g in X.groups_of(part.faces):
            i = sorted({j for k in g for j in part.faces[k]})
            col = np.mean([part.cols[k] for k in g], 0)
            if len(i) > 80 or np.ptp(v[i], 0).max() > 1.6 or col[2] - col[0] < 70 or col[0] > 180:
                continue
            q = v[i]
            far = np.linalg.norm(q - palm, axis=1)
            root = q[far < far.min() + .12].mean(0)
            if not .15 < np.linalg.norm(root - palm) < 1.8:
                continue
            t = X.unit(root - palm)
            up = X.unit(np.cross(t, (1.0, .1, 0)))
            b.put("Fore" + tag, X.beam(palm, root + t * .10, up, np.cross(t, up), .19, .34, SKIN), studs=False)
    d, m, l = X.tones("iron")
    for s in (1, -1):
        path = [at(x * s, y, z) for x, y, z in HORN]
        c = F.curve(path, 24)
        h = X.ringed_horn(path, .31 * K, (120, 120, 120), 6, .70)
        for i, q in enumerate(h.q):                         # deep blue at the root, white at the tip; the rings keep their shade
            t = np.argmin(np.linalg.norm(c - np.asarray(q).mean(0), axis=1)) / 24
            h.c[i] = np.clip(F.ramp([(0, (22, 74, 184)), (.35, (40, 124, 232)), (.65, (104, 192, 250)), (.85, (190, 232, 255)), (1, (246, 252, 255))], float(t)) * (.55 + .45 * np.mean(h.c[i]) / 120), 0, 255)
        b.put("Head", h, studs=False)
        for i, r in ((8, .31), (15, .26)):
            k = r * K
            rows, cols = X.turned(c[i], c[i + 1] - c[i - 1], [(-.13, k * .9), (-.13, k * 1.10), (-.09, k * 1.20), (-.03, k * 1.10), (.03, k * 1.10), (.09, k * 1.20), (.13, k * 1.10), (.13, k * .9)], [d, l, m, d, m, l, d, d], 8)
            b.put("Head", X.rings(rows, cols, loop=True), studs=False)
    o = F.curve([at(*q) for q in HORN], 24)[8]
    b.put("Head", X.chain([o + (.10, -.42, -.10), o + (.16, -.62, -.50), o + (.10, -.60, -.95), o + (.18, -.56, -1.30)], .36, .24, .05, "iron"), studs=False)
