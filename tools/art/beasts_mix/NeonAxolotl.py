"""NeonAxolotl in the MIX look: square rings of neon that go right round body, legs and tail, the laboratory's iron cuffs with a lamp, a collar with a tag, a calm pink hide with a dark back"""
import numpy as np
from mathutils import Vector

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "round", 1.0, 1.05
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
LIGHT = (120, 255, 170)
ROSE, PALE, PLUM, NIGHT = (240, 84, 168), (255, 186, 218), (162, 32, 130), (66, 22, 98)
PLACE, LOOK = (.62, -.80, .18), (-.46, .87, -.14)
LEGS = {"FL": ((.96, -1.40, 2.34), (1.86, -1.24, 1.62)), "FR": ((-.96, -1.40, 2.34), (-1.86, -.80, 1.54)), "HL": ((.80, 1.70, 1.84), (1.74, 1.16, 1.52)), "HR": ((-.80, 1.70, 1.84), (-1.74, 1.66, 1.50))}
tail = F.curve([(0, 2.35, 1.82), (.05, 3.30, 1.78), (.30, 4.25, 1.92), (.78, 5.15, 2.42), (1.05, 5.75, 3.20), (.90, 6.00, 4.05)], 12)
IRON = ((60, 66, 96), (142, 152, 186), (226, 234, 250))


def flat(b, part, colours):
    p, c = b.pet.parts[part], A(colours, float)
    p.cols = [tuple(c[np.argmin(np.linalg.norm(c - q, axis=1))]) if u else q for q, u in zip(p.cols, p.uvs)]
    p.sign = [False] * len(p.faces)


def frame(B, c, d, half):
    """the box of the cubes round a line through c along d -> (turn, lower corner, upper corner)"""
    c, d = A(c, float), X.unit(d)
    x = X.unit(np.cross(d, (0, 0, 1.0))) if abs(d[2]) < .9 else A((1.0, 0, 0))
    R = np.stack([x, np.cross(d, x), d], 1)
    q = (B.back(B.lo + (np.argwhere(B.solid) + .5) * B.h) - c) @ R
    q = q[np.abs(q[:, 2]) < half + B.h * .45]
    return R, q.min(0) - B.h * .5, q.max(0) + B.h * .5


def hoop(B, c, d, half, out=.07):
    """a square ring of light round a limb"""
    R, lo, hi = frame(B, c, d, half)
    m, h = (lo + hi) / 2, (hi - lo) / 2
    row = lambda z, g: X.square(A((m[0], m[1], z)), A((1.0, 0, 0)), A((0, 1.0, 0)), h[0] + g, h[1] + g, .22 * min(h[:2]))      # noqa: E731
    s = X.rings([row(-half, -.08), row(-half, out), row(half, out), row(half, -.08)], [LIGHT], loop=True)
    return F.Skin([(np.asarray(q) @ R.T + A(c, float)).view(X.Kept) for q in s.q], s.c)


def before(b):
    f = b.heads[0]
    for s, tag in ((1, "L"), (-1, "R")):                    # how one looks into the eyes
        k = A((s, 1, 1))
        b.pet.parts["Lid" + tag].way = X.unit(-(F.turn((f.tilt, 0, 0)) @ (A(LOOK) * k))), f.at(A(PLACE) * k)
    for n in ("BodyGlow", "NeonFL", "NeonFR", "NeonHL", "NeonHR", "TailGlow", "Tail2Glow"):
        p = b.pet.parts[n]
        p.verts, p.faces, p.cols, p.uvs, p.seen, p.sign = [], [], [], [], {}, []
    flat(b, "Head", [ROSE, NIGHT, (150, 20, 96)])
    flat(b, "Body", [ROSE, PALE, NIGHT])
    flat(b, "Neck", [ROSE, NIGHT])
    for n in ("Tail", "Tail2"):
        flat(b, n, [ROSE, PLUM, NIGHT])
    for tag in LEGS:
        flat(b, "Leg" + tag, [ROSE])
        flat(b, "Shin" + tag, [ROSE, PLUM])
        X.drop(b, "Shin" + tag, lambda mid, col: mid[2] > .72)
    X.drop(b, "Neck", lambda mid, col: mid[2] > 2.45 or abs(mid[0]) < .5)
    X.drop(b, "NeckGlow", lambda mid, col: True)


def dress(b, M):
    f = b.heads[0]
    for s in (1, -1):                                       # a dark ridge of bone over each eye
        a, z = f.at((.32 * s, -.92, .34)), f.at((1.04 * s, -.30, .52))
        n = X.unit(-(F.turn((f.tilt, 0, 0)) @ (A(LOOK) * A((s, 1, 1)))))
        w = X.unit(z - a)
        n = X.unit(n - w * (n @ w))
        u = np.cross(w, n)
        b.put("Head", X.beam(a, z, n, u if u[2] > 0 else -u, .22, .30, NIGHT), studs=False)
    B = M["Body"]
    for y, w in ((-1.18, .075), (-.52, .085), (.18, .08), (.90, .075), (1.60, .065)):
        b.put("BodyGlow", hoop(B, (0, y, 2.2), (0, 1, .18), w, .05), studs=False)
    for tag, (hip, knee) in LEGS.items():
        h, k = A(hip), A(knee)
        for t, w in ((.86, .06),):
            b.put("Neon" + tag, hoop(M["Leg" + tag], h + (k - h) * t, k - h, w, .045), studs=False)
    for i, w in ((2, .065), (4, .06), (7, .055), (9, .05)):
        n = "Tail" if i < 6 else "Tail2"
        b.put(n + "Glow", hoop(M[n], tail[i], tail[i + 1] - tail[i - 1], w, .05), studs=False)
    for tag in ("FL", "FR"):
        lo, hi = M["Shin" + tag].box(.92, 1.24)
        b.put("Shin" + tag, X.cuff((lo[0], lo[1], .90), (hi[0], hi[1], 1.26), IRON, "silver", .08, .05, stitches=False, buckle=False), studs=False)
        set_, stone = X.jewel(((lo[0] + hi[0]) / 2, lo[1] - .10, 1.08), (0, -1, 0), .13, LIGHT, "iron", 8)
        b.put("Shin" + tag, set_, stone, studs=False)
    c, d = A((0, -2.06, 2.90)), A((0, -.86, .50))
    R, lo, hi = frame(M["Neck"], c, d, .18)
    s = X.cuff((lo[0], lo[1], -.18), (hi[0], hi[1], .18), IRON, "silver", .08, .06, stitches=False, buckle=False, front=(0, -1, 0))
    b.put("Neck", F.Skin([(np.asarray(q) @ R.T + c).view(X.Kept) for q in s.q], s.c), studs=False)
    low = A((0, -2.30, 2.18))                               # its tag with a lamp
    frame_, lamp = X.panel(low + (0, -.10, -.22), (0, -1, -.25), .20, LIGHT, IRON, "silver", 4)
    b.put("Neck", X.link(low + (0, -.02, .06), (0, 0, 1), (0, -1, 0), .30, .24, .045, "iron"), frame_, studs=False)
    b.put("NeckGlow", lamp, studs=False)
    for names, by in ((("Body",), (.007, .015, .015)), (("Tail2",), (.020, .018, .026)), (("LegHL", "LegHR"), (.010, .012, .032))):      # no two parts keep a face in one plane
        for n in names:
            for v in b.pet.parts[n].verts:
                v += Vector(by)
    for v in b.pet.parts["Tail"].verts:                     # no face of it shares a plane with its neighbour
        v[:] = v[0], v[1] + .012, v[2]
