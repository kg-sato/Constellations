"""SpectrumGlider, version B: a sky serpent with the wings of a manta. It hovers with its neck drawn up like a cobra; three bands of light run along its broad skins, the lobes of a manta
curl forward beside its jaws, a crown of fins stands round its head and two whip tails trail behind. Finely cut are only its things: silver collars on the neck, silver cuffs on the
wings, the stone on its breast, the star on its brow, and the seven shards of light that float before it.
    python tools/art/turn.py tools/art/beasts_form/B/SpectrumGlider.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _raptors as W  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "SpectrumGlider", "slit", 1.0, 1.05, 4.6, .06
FACE = 6.6
CLOSE = [("Body", 6.4, 6, 20), ("Body", 7.0, 10, 80), ("WingL", 9.0, 30, 20), ("TailL2", 6.0, 20, 120)]
POSE = {"WingL": (0, -26, 0), "WingR": (0, 26, 0), "Neck": (6, 0, 12), "Head": (6, 0, 14), "Jaw": (-10, 0, 0), "TailL": (0, 0, 12), "TailL2": (0, 0, 12), "TailR": (0, 0, 8), "TailR2": (0, 0, 8)}
SHADE = .75
VIO = K.fur((192, 162, 255), (132, 94, 238), (86, 56, 186), (50, 34, 124))
HOTS = K.fur((255, 190, 230), (255, 112, 200), (212, 50, 158), (130, 24, 114))
MILK = K.fur((255, 253, 255), (232, 222, 255), (186, 164, 246), (130, 104, 206))
HIDE, TOP, INDIGO, NIGHT, ROSE, HOT, PALE, LILAC = VIO(), VIO(.6), VIO(-.5), VIO(-1.0), HOTS(), HOTS(-.6), MILK(), MILK(-.6)
BONE = ((255, 254, 255), (240, 232, 255), (194, 180, 236))
PIT, GUM = ((46, 34, 100), (28, 20, 72), (18, 12, 48)), ((184, 44, 140), (156, 30, 116), (108, 18, 84))
CYAN_L, VIOLET_L, PINK_L = (110, 232, 255), (176, 140, 255), (255, 120, 206)
SILVER = ((112, 100, 186), (200, 192, 244), (255, 252, 255))
P, HEAD_K, TILT = A((0, -2.70, 7.50)), 1.38, 10
LOOK, EYES = X.unit((.56, -.82, .10)), A((.42, -.74, .22))
TRUNK = [(-1.94, 4.70, .68, .66), (-1.50, 4.34, .94, .82), (-.80, 3.95, 1.04, .82), (.10, 3.65, .92, .72), (1.00, 3.30, .74, .58), (1.80, 2.95, .58, .46), (2.44, 2.62, .40, .34)]
NECK = F.curve([(0, -1.55, 4.50), (0, -2.35, 5.15), (0, -2.55, 5.95), (0, -2.30, 6.70), (0, -2.55, 7.35)], 8)
THICK = A((.76, .76, .72, .66, .60, .56, .54, .52, .52))
WHIP = F.curve([(.12, 2.15, 2.72), (.42, 3.05, 2.05), (1.00, 4.00, 1.25), (1.70, 5.00, .72), (2.30, 6.05, .82), (2.40, 6.95, 1.50), (2.05, 7.50, 2.35)], 14)
WHIP[:, 0] = np.maximum(WHIP[:, 0], .37)                    # side by side where they begin, or their faces would share a plane
# the wing: chords from its front edge to its back edge, from the body to the tip
FRONT = F.curve([(.35, -1.55, 4.70), (1.85, -1.60, 5.90), (3.30, -1.10, 7.05), (4.70, -.25, 7.95), (5.95, .85, 8.60), (6.95, 2.10, 9.10), (7.45, 3.40, 9.70)], 24)
BACK = F.curve([(.30, 2.25, 2.75), (1.80, 2.65, 2.60), (3.35, 2.60, 3.05), (4.80, 2.70, 4.15), (6.05, 3.00, 5.70), (7.00, 3.45, 7.45), (7.52, 3.95, 9.05)], 24)


def chord(u, v):
    """a place on the wing: u from the body (0) to the tip (1), v from the front edge (0) to the back edge (1)"""
    p, q = (A([np.interp(u * 24, range(25), m[:, k]) for k in range(3)]) for m in (FRONT, BACK))
    return p * (1 - v) + q * v + A((0, 0, np.sin(np.pi * v ** .75) * .34 * (1 - .7 * u)))


def thick(u, v):
    """half the thickness of the skin: strong at the front edge near the body, a blade at the back and at the tip"""
    return .035 + .27 * (1 - u) ** 1.2 * np.sin(np.pi * min(1, .10 + .9 * v ** .7)) + .05 * (1 - v) * (1 - u)


def prepare(b, clay):
    W.start(b, clay, P, HEAD_K, TILT, (0, -.28, -.20), 24, EYES, LOOK, .35, .195, NIGHT[1], keep=("Halo", "HaloGlow", "HaloGlow2", "HaloGlow3"))


def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, HIDE, "snout", long=1.08)
    K.cheeks(f, HIDE, "snout")
    K.lips(f, TOP, "snout", GUM, long=1.08)
    f.add((0, -1.00, -.150), (.21, .64, .02), tone=GUM, bev=0)
    clay.tube("Head", [f.at(p) for p in ((0, -.10, .66), (0, -.66, .49), (0, -1.24, .32), (0, -1.72, .24))], [(.12 * HEAD_K, .05), (.16 * HEAD_K, .07), (.10 * HEAD_K, .06), (.03 * HEAD_K, .02)], f.R @ A((0, -.2, 1)), LILAC, n=4)      # a pale ridge down the snout
    f.add((.080, -1.800, .11), (.034, .03, .032), (0, 0, 0), PIT, twin=True, bev=0)
    W.eye(clay, f, EYES, LOOK, HIDE, NIGHT, PIT, None, .94)
    K.brow(f, TOP, ((.08, -1.08, .32), (.24, -.88, .43), (.56, -.50, .58), (.94, .10, .76)), .135, .085)
    # the two lobes of a manta, curled forward beside its jaws, wide and low enough to leave the mouth free (30 December)
    clay.tube("Head", [f.at(p) for p in F.curve([(.50, -.02, -.10), (1.06, -.36, -.30), (1.34, -.84, -.42), (1.30, -1.34, -.30)], 5)], [(w * HEAD_K, w * HEAD_K * .55) for w in (.24, .23, .21, .17, .12, .02)], f.R @ A((.4, 0, 1)), [INDIGO, HIDE, HIDE, ROSE, ROSE], twin=True)
    W.teeth(clay, f, "HeadFace", [(.15, -1.70, -.07), (.24, -1.46, -.09), (.30, -1.06, -.15), (.39, -.64, -.21)], 6, BONE, .062, .46)
    K.jaw(j, HIDE, "snout", long=1.08)
    j.add((0, -.92, -.228), (.18, .54, .02), tone=GUM, bev=0)
    j.add((0, -.76, -.180), (.125, .42, .035), (-3, 0, 0), (CYAN_L,) * 3, part="JawGlow", bev=0)
    j.add((0, -1.30, -.172), (.085, .15, .028), (6, 0, 0), (CYAN_L,) * 3, part="JawGlow", bev=0)
    W.teeth(clay, j, "JawFace", [(.10, -1.54, -.21), (.15, -1.34, -.22), (.20, -1.00, -.235), (.26, -.54, -.235)], 5, BONE, .056, .30, 1)
    W.spike(clay, "Jaw", [j.at(p) for p in ((.22, -.70, -.40), (.34, -.55, -.66), (.38, -.22, -.90))], .10 * HEAD_K, (HOT, ROSE), j.R @ A((1.0, 0, 0)), None, True)
    # the crown: seven fins with bright skins between them
    rays = []
    for i, a in enumerate((0, 36, 74, 112)):
        g = np.radians(a)
        d, long = A((np.sin(g), 0, np.cos(g))), (1.95, 1.65, 1.40, 1.05)[i]
        r = A((0, .18, .08)) + d * (.30, .30, .34, .38)[i]
        q = [r, r + d * long * .55 + (0, .22, 0), r + d * long + (0, .95, .10)]
        rays.append([f.at(p) for p in (*q, q[2] + (q[2] - q[1]) * .30)])
        W.spike(clay, "Crown", rays[-1], .15, (NIGHT, INDIGO, LILAC), f.R @ A((0, -1.0, .2)), (1, .86, .56, .12), i > 0)
    for a, z in zip(rays, rays[1:]):
        up = f.R @ A((0, -1.0, .2))
        W.skin(clay, "Crown", a, z, up, (INDIGO, HIDE, HOT, ROSE), ((0, .86), (.5, .66), (1, .86)), .035, .05)
        o, n = W.on_skin(a, z, .50, .5, up, .05)
        d = X.unit(W.on_skin(a, z, .60, .5, up, .05)[0] - o)
        clay.tube("CrownGlow", [o - d * .24, o, o + d * .24], [(.02, .08), (.09, .08), (.02, .08)], n, (PINK_L,) * 3, twin=True, n=4)


def body(b, clay):
    W.trunk(clay, TRUNK, (NIGHT, INDIGO, HIDE, HIDE, PALE, PALE))
    clay.tube("Body", [(.30, -1.72, 4.94), (.68, -1.14, 4.62), (.78, -.30, 4.10)], [(.26, .18), (.44, .30), (.20, .12)], (.5, 0, 1), HIDE, twin=True)          # where the wings grow out
    W.spine(clay, "Neck", [A((0, -1.10, 4.20)), *NECK], [.74, *THICK], HIDE, INDIGO, PALE, -1, 1.0, None, 0, LILAC)
    # a crest of fins down neck and back
    fin = lambda part, p, q, k: clay.tube(part, [p, p * .5 + q * .5 + (0, -.05 * k, .08 * k), q], [(.30 * k, .06), (.24 * k, .05), (.02, .02)], W.SIDE, [HOT, ROSE], n=4)        # noqa: E731
    for i in (1, 3, 5, 7):
        up = -np.cross(X.unit(NECK[i + 1] - NECK[i - 1]), W.SIDE) * -1
        fin("Neck", NECK[i] + up * THICK[i] * .8, NECK[i] + up * (THICK[i] + .78) - X.unit(NECK[i + 1] - NECK[i - 1]) * .42, .95)
    for i, (y, z, rx, rz) in enumerate(TRUNK[1:]):
        k = (1.25, 1.4, 1.3, 1.1, .85, .6)[i]
        fin("Body", A((0, y + .10, z + rz * .80)), A((0, y + .10 + .62 * k, z + rz + .72 * k)), k)
    # two whip tails with rings of light, a blade at each end
    r = np.linspace(.36, .09, 15)
    clay.tube("TailL", [WHIP[0] - (0, .4, -.2), *WHIP[:8]], [(q, q) for q in (.33, *r[:8])], (0, 0, 1), HIDE, twin=True)
    clay.tube("TailL2", WHIP[7:], [(q * 1.03, q * 1.03) for q in r[7:]], (0, 0, 1), [HIDE] * 3 + [INDIGO] * 4, twin=True)
    clay.add("TailL2", WHIP[7], (r[7] * .92,) * 3, (0, 0, 20), HIDE, twin=True, bev=.07)
    for i in (2, 4, 6, 9, 11, 13):
        t = X.unit(WHIP[min(i + 1, 14)] - WHIP[i - 1])
        clay.tube("TailL" if i < 7 else "TailL2Glow", [WHIP[i] - t * .09, WHIP[i] + t * .09], [(r[i] * 1.22, r[i] * 1.22)] * 2, (0, 0, 1), PALE if i < 7 else (PINK_L,) * 3, twin=True)
    e, t = WHIP[14], X.unit(WHIP[14] - WHIP[13])
    u = X.unit(np.cross(t, (1.0, 0, 0)))
    for s in (1, -1):
        clay.tube("TailL2", [e - t * .20, e + t * .16 + u * .36 * s, e + t * .74 + u * .28 * s], [(.08, .06), (.17, .06), (.02, .02)], (1, 0, 0), [HOT, ROSE], twin=True, n=4)
    clay.tube("TailL2", [e - t * .10, e + t * .34, e + t * .98], [(.09, .07), (.15, .07), (.02, .02)], (1, 0, 0), [ROSE, PALE], twin=True, n=4)


RAYS = ((.30, (2.35, 3.55, 2.35)), (.52, (4.45, 4.40, 3.05)), (.72, (6.10, 4.75, 4.70)), (.89, (7.25, 4.75, 6.85)))          # a ray of the wing: where it leaves the front edge, where it ends
TIP = (7.62, 4.35, 10.45)
EDGE = ((0, .92), (.25, .79), (.5, .735), (.75, .79), (1, .92))                      # the edge of the skins is hollow between two rays, their ends stand out of it


def rays():
    """the lines from the front edge to the back edge, from the body to the tip"""
    front = lambda u: A([np.interp(u * 24, range(25), FRONT[:, k]) for k in range(3)])                         # noqa: E731
    out = [[front(0), front(0) * .5 + A((.55, 2.5, 2.70)) * .5 + (0, 0, .30), A((.55, 2.5, 2.70))]]
    for u, e in RAYS:
        a, e = front(u), A(e, float)
        out.append([a, a * .5 + e * .5 + (0, .10, .42), e])
    return [*out, [front(.93), front(.93) * .5 + A(TIP) * .5, A(TIP, float)]]


def sheet(one, two, t, u, billow=.07):
    """the place on the skin of W.skin() between two rays, exactly as it lays it, and the way it looks there"""
    along = lambda line, q: A([np.interp(q, np.linspace(0, 1, len(line)), A(line, float)[:, i]) for i in range(3)])       # noqa: E731
    p, q = along(one, t), along(two, t)
    n = X.unit(np.cross(q - p, along(one, .9) + along(two, .9) - along(one, 0) - along(two, 0)))
    n = n if n[2] > 0 else -n
    return p + (q - p) * u + n * billow * np.linalg.norm(q - p) * np.sin(np.pi * u) * np.sin(np.pi * min(t, .8)), n


def wings(clay):
    """the wings are built as its crown is (the owner, 30 December: "Wings could look better"): a strong front edge, rays that leave it one behind the other, clean skins between them with a hollow edge;
    the three bands of light run through all of them side by side, each parallel to that edge"""
    up, R = (0, 0, 1), rays()
    for a, z in zip(R, R[1:]):
        W.skin(clay, "WingL", a, z, up, (INDIGO, HIDE, HOT, ROSE), EDGE, .05, .07)
    for k, q in enumerate(R[1:-1]):
        d = X.unit(q[2] - q[1])
        W.spike(clay, "WingL", [q[0], q[1], q[2], q[2] + d * .30], .155 - .015 * k, (NIGHT, INDIGO, LILAC), up, (1, .86, .52, .08), True)
    bone = [A((.10, -1.35, 4.45)), *[A([np.interp(u * 24, range(25), FRONT[:, k]) for k in range(3)]) for u in np.linspace(.04, .94, 9)], A(TIP) - (.02, .30, .22), A(TIP) + (.05, .25, .55)]
    clay.tube("WingL", bone, [(q, q) for q in (.34, .36, .33, .30, .27, .25, .22, .19, .17, .14, .10, .02)], up, [NIGHT] * 8 + [INDIGO, LILAC, PALE], twin=True)
    for k, (v, wide, glow) in enumerate(((.46, .050, CYAN_L), (.65, .040, VIOLET_L), (.81, .032, PINK_L))):
        rings = []
        for i, (a, z) in enumerate(zip(R, R[1:])):
            for u in (.0, .25, .5, .75) if i < len(R) - 2 else (.0, .25, .5, .75, 1):
                reach = np.interp(u, *zip(*EDGE))
                share = (i + u) / (len(R) - 1)
                w = wide * np.interp(share, (0, .12, .8, 1), (.25, 1, .9, .3))
                (q0, n), (q1, _) = sheet(a, z, (v - w) * reach, u), sheet(a, z, (v + w) * reach, u)
                rings.append([q0 + n * .14, q1 + n * .14, q1 - n * .14, q0 - n * .14])
        clay.form("WingLGlow" + ("", "2", "3")[k], rings, (glow,) * 3, twin=True)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    wings(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .040)
    band = [A(SILVER[i], float) for i in (0, 2, 1, 2, 0, 0)]
    rims = ((0, -.05), (0, .10), (.28, .06), (.72, .06), (1, .10), (1, -.05))
    for i in (4, 5):                                        # silver collars on the neck
        d = X.unit(NECK[i + 1] - NECK[i - 1])
        put("Neck", K.sleeve(NECK[i] - d * .12, NECK[i] + d * .12, W.SIDE, THICK[i] + .01, THICK[i] + .01, band, rims, .5))
    y = clay.hit("Body", (0, 0, 4.50), (0, -1, 0))[1]       # the stone on its breast, the star on its brow
    ring, stone = X.jewel((0, y - .08, 4.50), (0, -1, -.30), .34, CYAN_L, "silver", 8, long=1.2)
    put("Body", ring)
    put("BodyGlow", stone)
    b.solid("HeadGlow", W.cut(f, F.gem((0, -.50, .64), (0, -.40, .9), 4, .24, .09, .10)), CYAN_L)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
