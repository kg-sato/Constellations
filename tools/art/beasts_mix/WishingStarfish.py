"""WishingStarfish in the MIX look: one great eye in its breast that can look and blink, flesh of cubes that steps back under the gold plates, a chain with the wishes
that people have hung on it"""
import numpy as np
from mathutils import Vector

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", -.545, .98                     # it stands alone in the middle: its upper lid is level, the brow of gold over it looks grim
SIZE, BARE = {"Head": 1}, ("Head",)                         # its Head is the fifth arm
A = np.array
EYE_AT = A((0, -1.02, 4.37))


def pull(b, part, by):
    """the flesh steps back in front, so that no cube looks through a plate"""
    p = b.pet.parts[part]
    v, n = A([tuple(q) for q in p.verts]), np.zeros((len(p.verts), 3))
    on = [f for f, u in zip(p.faces, p.uvs) if u]
    for f in on:
        n[list(f)] += np.cross(v[f[1]] - v[f[0]], v[f[2]] - v[f[0]])
    for i in {j for f in on for j in f}:
        d = X.unit(n[i])
        if d[1] < -.15:
            p.verts[i] = Vector(v[i] - d * by)


def away(b, name):
    """takes the small lights of a part off until the cubes are done: they lie on the armour, and the flesh would grow out to them"""
    p = b.pet.parts[name]
    v = A([tuple(q) for q in p.verts])
    gone = {i for g in X.groups_of(p.faces) for i in g if np.ptp(v[sorted({j for k in g for j in p.faces[k]})], 0).max() < .9}
    b.kept[name] = F.Skin([v[list(p.faces[i])] for i in sorted(gone)], [A(p.cols[i], float) for i in sorted(gone)])
    for k in ("faces", "cols", "uvs"):
        setattr(p, k, [q for i, q in enumerate(getattr(p, k)) if i not in gone])


def before(b):
    parts = b.pet.parts
    left, right = parts["LidL"], parts["LidR"]              # both halves become one lid, so that the step makes one eye; the R half comes back in dress()
    v = A([tuple(q) for q in left.verts])
    left.pivot, n = None, len(left.verts)                   # None = the hinge of the blink is the middle of the new lid's own upper edge
    left.verts += [Vector(q) for q in right.verts]
    left.faces += [tuple(i + n for i in f) for f in right.faces]
    left.cols += list(right.cols)
    left.uvs += list(right.uvs)
    left.way = A((0, -1.0, 0)), np.mean([tuple(q) for q in left.verts], 0)
    right.kind = "later"
    X.drop(b, "BodyFace", lambda mid, col: True)
    X.drop(b, "Body", lambda mid, col: abs(mid[0]) < .1 and abs(mid[2] - EYE_AT[2]) < .14 and mid[1] < -.6)     # the old setting
    X.shift(b, "Body", lambda mid, col: mid[1] < -1.12 and 4.8 < mid[2] < 5.3 and abs(mid[0]) < .9, (0, -.16, .46))      # its brow stands clear of the eye
    for q in {j for f, u in zip(parts["Body"].faces, parts["Body"].uvs) if u for j in f}:       # the flesh lies under the shell on its back
        if parts["Body"].verts[q].y > .5:
            parts["Body"].verts[q].y -= .32
    for q in {j for f, u in zip(parts["Head"].faces, parts["Head"].uvs) if u for j in f}:       # ... and the fifth arm ends inside its cap
        v = parts["Head"].verts[q]
        if v.z < 6.4 and v.y > .4:
            v.y -= .45
        t = min(max((v.z - 7.0) / 1.4, 0), 1) ** 2
        v.y, v.z = v.y + .52 * t, v.z - .30 * t
    b.kept = {}
    for n in ("ArmL", "ForeL", "ArmR", "ForeR", "LegL", "LegR", "ShinL", "ShinR", "Head"):
        pull(b, n, .20)
        away(b, n + "Glow")
        X.drop(b, n, lambda mid, col: col[2] > col[0] + 15 and col[0] > 190 and int(abs(mid[2]) * 10) % 2)     # half of its feet behind


def dress(b, M):
    parts = b.pet.parts
    parts["LidR"].kind = "lid"
    for n, k in b.kept.items():
        b.put(n, k, studs=False)
    for n in ("EyeL", "EyeLGlow"):
        p = parts[n]
        c = Vector(p.pivot)
        p.verts = [Vector((c.x + (q.x - c.x) * 1.32, q.y + .006 * (n == "EyeLGlow"), c.z + (q.z - c.z) * 1.32)) for q in p.verts]
    line = F.curve([(-1.42, -.98, 6.50), (-.78, -1.42, 5.98), (0, -1.66, 5.78), (.78, -1.42, 5.98), (1.42, -.98, 6.50)], 12)
    b.put("Body", X.chain(line, .34, .22, .045, "gold"), studs=False)
    for i, r in ((2, .24), (4, .28), (8, .28), (10, .24)):             # the wishes
        p = line[i] + (0, -.10, -.10 - r)
        b.put("Body", F.bare([F.gem(p, (0, -1, .05), 5, r, r * .48, .10)]).paint(lambda c, n: F.mix((255, 206, 92), (255, 250, 214), np.clip(.4 + n[:, 2], 0, 1))), studs=False)
    for v in parts["ArmR"].verts:                           # no face of the raised arm shares a plane with the fifth one
        v.x, v.y, v.z = v.x - .003, v.y + .026, v.z + .010
