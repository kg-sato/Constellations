"""DaybreakSunfish in the MIX look: a mask of large cubes with three rays of cast gold on its brow and enamel plates on the cheeks, windows of morning light in its flanks, clouds of blocks"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "round", 1.0, 1.05
TILT, BARE, SIZE = {"Head": 0}, ("Head",), {"Head": .46, "Body": .80}
A = np.array
LIGHT, ROSE = (255, 224, 128), ((176, 52, 96), (255, 126, 150), (255, 214, 190))
NIGHT = ((40, 30, 112), (84, 66, 200), (150, 140, 250))


def puff(c, q):
    """a cloud of blocks"""
    box = lambda x, y, z, a, b_, h: F.hull([(c[0] + (x + i * a) * q, c[1] + (y + j * b_) * q, c[2] + (z + k * h) * q) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)])        # noqa: E731
    return F.bare([box(0, 0, 0, .72, .60, .30), box(-.78, .08, -.09, .46, .42, .19), box(.80, -.06, -.07, .50, .44, .21), box(.16, .06, .38, .44, .38, .20)]).paint(lambda p, n: F.mix((255, 176, 192), (255, 250, 252), np.clip(.70 + .6 * n[:, 2], 0, 1)))


def before(b):
    p = b.pet.parts["Body"]                                 # the rings of light were painted: on cubes they become crumbs
    mid = A([np.mean([tuple(p.verts[j]) for j in f], 0) for f in p.faces])
    plain = [i for i, (u, t) in enumerate(zip(p.uvs, p.sign)) if u and not t]
    for i, t in enumerate(p.sign):
        if t:
            p.cols[i] = p.cols[plain[int(np.argmin(np.linalg.norm(mid[plain] - mid[i], axis=1)))]]
    p.sign = [False] * len(p.sign)
    b.sky = []
    q = b.pet.parts["Clouds"]
    for g in X.groups_of(q.faces):
        w = A([tuple(q.verts[j]) for j in {j for i in g for j in q.faces[i]}])
        b.sky.append(((w.min(0) + w.max(0)) / 2, np.ptp(w[:, 0]) / 2.5))
    X.drop(b, "Clouds", lambda mid, col: True)
    X.drop(b, "BodyGlow", lambda mid, col: mid[1] > 1.75)    # the stars of its night side lay on a round body


def dress(b, M):
    for c, q in b.sky:
        b.put("Clouds", puff(c, q), studs=False)
    for s in (1, -1):
        for x, z, r in ((.62, 7.35, .24), (.78, 6.60, .36), (.95, 5.75, .26), (.95, 4.95, .34), (.78, 4.20, .24), (.62, 3.50, .30)):
            b.put("BodyGlow", F.bare([F.gem(M["Body"].face((x * s, 0, z), (0, 1, 0)) + (0, .05, 0), (0, 1, 0), 4, r, r * .30, .09)]), studs=False)
    B = M["Head"]
    for x, z, long, w in ((0, 6.55, 1.25, .34), (.62, 6.45, .95, .27), (-.62, 6.45, .95, .27)):      # three rays over the brow
        p = B.face((x, 0, z), (0, -1, 0))
        t = X.unit((x * .55, .10, 1))
        b.put("Head", X.scale(p + (0, -.05, 0), (x * .1, -1, .25), t, long, w, "gold", .10), studs=False)
    set_, stone = X.jewel(B.face((0, 0, 6.52), (0, -1, 0)) + (0, -.13, 0), (0, -1, .1), .22, LIGHT, "gold", 8, long=1.25)
    b.put("Head", set_, studs=False)
    b.put("HeadGlow", stone, studs=False)
    for s in (1, -1):
        p = B.face((1.12 * s, 0, 4.95), (0, -1, 0))         # enamel on the cheeks
        b.put("Head", X.plate(p + (.10 * s, -.10, .34), (.45 * s, -1, 0), (-.16 * s, 0, -1), .26, .78, ROSE, .08, .25), studs=False)
        for y, z, r in ((1.62, 6.85, .27), (1.95, 5.75, .36), (1.62, 4.55, .27), (.78, 7.35, .20), (.78, 3.85, .20)):         # windows in the flank
            p = M["Body"].face((0, y, z), (s, 0, 0))
            frame, light = X.panel(p, (s, 0, 0), r, LIGHT, NIGHT, "gold", int(z * 10), long=1.15)
            b.put("Body", frame, studs=False)
            b.put("BodyGlow", light, studs=False)
