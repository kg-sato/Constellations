"""AshVulture in the MIX look: rows of ash feathers with glowing hems, the stolen amulet as a cut ember on round links, with two claws of its prey beside it"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "round", 1.0, 1.1
TILT = {"Head": 10, "Jaw": 38}
BARE = ("Head",)
A = np.array
EMBER = (255, 90, 50)
ASH = ((112, 96, 100), (198, 188, 184), (240, 232, 224))
CHAR = ((40, 28, 36), (96, 76, 82), (150, 128, 128))
BONE = ((160, 128, 112), (216, 198, 176), (236, 222, 202))
BURNT = ((60, 28, 34), (112, 84, 86), (240, 92, 44))


def before(b):
    X.drop(b, "Body", lambda m, c: True)
    X.drop(b, "BodyGlow", lambda m, c: True)
    for tag in "LR":
        X.drop(b, "Leg" + tag, lambda m, c: m[2] > 1.25 and max(c) - min(c) < 40 and c[0] > 105)


def coat(b, B, rows, way, tones, long=.64, lean=.16):
    """rows of feathers from below, each one flat on the cubes"""
    for i, (z, n, gap) in enumerate(rows):
        for x in (np.arange(n) - (n - 1) / 2) * gap:
            y = [B.face((x + d, 0, z - e), way)[1] for d in (-.1, .1) for e in (.05, .28, .45)]
            y = min(y) if way[1] < 0 else max(y)
            b.put("Body", X.scale((x, y + way[1] * (.05 + .008 * i), z + .10), A((x * .4, 0, lean)) + way, (0, 0, -1), long, gap * .54, tones[i % len(tones)], .07), studs=False)


def dress(b, M):
    B = M["Body"]
    coat(b, B, ((2.98, 3, .50), (3.38, 4, .50), (3.78, 4, .50), (4.18, 3, .50)), (0, -1, 0), [BURNT, ASH])
    coat(b, B, ((3.02, 3, .54), (3.42, 4, .54), (3.84, 3, .54), (4.26, 3, .54)), (0, 1, 0), [BURNT, CHAR], .70, .45)
    for s, tag in ((1, "L"), (-1, "R")):                    # two rows round each thigh
        for z, tone in ((2.12, BURNT), (2.52, ASH)):
            L = M["Leg" + tag]
            lo, hi = L.box(z - .40, z + .04)
            for w in ((0, -1, 0), (s, 0, 0), (0, 1, 0)):
                w = A(w, float)
                side = np.cross((0, 0, 1.0), w)
                for k in (-.27, .27):
                    p = A(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, z)) + w * (abs(w @ (hi - lo)) / 2 + .05) + side * k
                    b.put("Leg" + tag, X.scale(p, w + (0, 0, .16), (0, 0, -1), .60, .30, tone, .07), studs=False)
    t = np.radians(10)                                      # brows of polished bone over the ragged cubes of its skull
    head = lambda q: A((0, -2.80, 5.45)) + 1.42 * np.stack([q[:, 0], q[:, 1] * np.cos(t) - q[:, 2] * np.sin(t), q[:, 1] * np.sin(t) + q[:, 2] * np.cos(t)], 1)       # noqa: E731
    pts = A([(.05, -.60, .42), (.09, -.98, .34), (.56, -.58, .54), (.74, .0, .70), (.62, -.34, .36), (.08, -.90, .24), (.30, -.04, .58)])
    for k, off, col in ((1.12, (0, 0, .04), BONE[0]), (.88, (.01, -.05, .10), BONE[1])):
        shape = F.hull(head(pts.mean(0) + (pts - pts.mean(0)) * k + A(off)))
        for q in F.both(shape):
            b.put("Head", X.refine(F.bare([q]).paint(lambda c, n, col=col: F.mix(A(col, float), A(BONE[2], float), np.clip(n[:, 2], 0, 1) * .5))), studs=False)
    ridge = A([(s * x, y, z) for s in (1, -1) for x, y, z in ((.10, -.90, .38), (.13, .10, .60), (.03, -.86, .52), (.04, .12, .78), (.06, .36, .52))])
    b.put("Head", X.refine(F.bare([F.hull(head(ridge))]).paint(lambda c, n: F.mix(A(BONE[0], float), A(BONE[1], float), np.clip(.4 + n[:, 2], 0, 1)))), studs=False)
    ruff = A([tuple(v) for v in b.pet.parts["Mane"].verts])  # the chain lies on the ruff

    def before_(x, z):
        near = ruff[(abs(ruff[:, 0] - x) < .32) & (abs(ruff[:, 2] - z) < .34)]
        return A((x, (near[:, 1].min() if len(near) else -2.0) - .07, z))
    at = before_(0, 4.02) + (0, -.08, -.34)
    set_, stone = X.jewel(at, (0, -1, .10), .29, EMBER, "gold", 8, long=1.25)
    b.put("Body", set_, X.link(at + (0, .02, .54), (0, 0, 1), (0, -1, 0), .32, .28, .055, "gold"), studs=False)
    b.put("BodyGlow", stone, studs=False)
    for s in (1, -1):
        line = [before_(x * s, z) for x, z in ((1.02, 4.92), (.84, 4.62), (.58, 4.40), (.30, 4.27))] + [at + (.06 * s, 0, .56)]
        b.put("Body", X.chain(line, .33, .22, .05, "gold"), X.stud(line[0], (.5 * s, -1, .1), .13, "gold", 8), studs=False)
        q = line[2] + (0, -.02, -.10)
        b.put("Body", X.claw([q, q + (0, -.03, -.24), q + (-.08 * s, .02, -.50)], .10, (252, 238, 212), (1, 0, 0)), studs=False)
