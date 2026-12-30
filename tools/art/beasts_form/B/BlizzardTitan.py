"""BlizzardTitan, version B: a glacier that got up and brought the storm along. Cliffs of ribs with a burning heart between them, arms of great blocks held together by light, open hands
with the storm in the palms, a beard and brows of ice; below the hips it is only a whirl of snow. Finely cut are its things: the silver ring on its chains, crystals, crown, belt,
guards, the firs on its shoulders.
    python tools/art/turn.py tools/art/beasts_form/B/BlizzardTitan.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _brutes as B  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "BlizzardTitan", "round", 1.0, 1.0, 5.4, .09
FACE = 5.0
CLOSE = [("ForeR", 5.4, 6, 20), ("Body", 6.4, 2, 0), ("Body", 7.4, 14, 150), ("StormC", 5.4, 14, 35), ("ArmL", 5.0, 14, 50)]
POSE = {"ArmL": (-20, 0, 0), "ForeL": (-14, 0, 0), "ArmR": (18, 0, 0), "Head": (8, 0, 20), "Jaw": (10, 0, 0), "StormA": (0, 0, 30), "StormB": (0, 0, -30)}
SHADE = .75
BERG = K.fur((202, 226, 244), (88, 116, 160), (64, 82, 122), (47, 55, 84))                      # deep glacier blue in the game's light: the older ice was as pale as the sky behind it
ICE, BLUE = BERG(.02), BERG(-.55)
SNOW = K.fur((255, 255, 255), (222, 238, 250), (170, 198, 226), (120, 148, 188))()               # only on edges, shoulders and peaks
FACE_ICE = K.fur((232, 244, 252), (140, 166, 198), (96, 118, 154), (64, 82, 122))()
HAND = K.fur((156, 135, 216), (100, 82, 141), (67, 55, 99), (47, 38, 70))                       # the hands of the storm, violet as the light in their palms
RIM = BERG(.75)
edged = lambda tone: [tone, RIM] * 4                                                                             # noqa: E731      a stone with light on its cut edges
NIGHT = ((74, 100, 188), (46, 64, 148), (28, 34, 96))
DARK = ((44, 52, 122), (30, 34, 92), (18, 20, 60))
PIT = ((26, 24, 70), (18, 16, 52), (12, 10, 34))
LOCK = (((178, 212, 246), (128, 174, 230), (74, 112, 188)), ((236, 246, 255), (206, 228, 252), (140, 170, 222)), ((255, 255, 255), (240, 248, 255), (186, 206, 240)))
SHARD = [(0, (34, 46, 122)), (.25, (48, 88, 176)), (.50, (92, 148, 214)), (.76, (188, 220, 248)), (1, (252, 254, 255))]
SILVER = [(0, (62, 70, 120)), (.5, (142, 158, 206)), (1, (232, 240, 255))]
WHIRL = [(0, (67, 60, 112)), (.35, (96, 104, 166)), (.68, (160, 182, 222)), (1, (242, 249, 255))]
GLOW = (176, 104, 255)
HEART = A((0, -.80, 5.20))
ARMS = {"L": ((3.95, -.35, 6.10), (4.28, -1.02, 7.72), (.10, -.12, 1), (-.25, -1, .1)), "R": ((-3.98, -.45, 5.72), (-4.45, -1.35, 7.10), (-.16, -.25, 1), (.30, -1, -.1))}
STORM = (("StormA", 3.42, 2.30, 2.05, 1.45, 8, .50, 0, 120), ("StormB", 2.45, 1.40, 1.45, .98, 7, .44, .5, 130), ("StormC", 1.50, .45, .98, .55, 5, .40, .2, 145), ("StormD", .34, .16, .66, 2.25, 8, .40, .9, 110))


def prepare(b, clay):
    B.shed(b, ("CoreGlow", "BodyGlow", "ArmLGlow", "ArmRGlow", "ForeLGlow", "ForeRGlow"), ("Body", "Arm", "Fore", "Storm"))
    X.drop(b, "BodyGlow", lambda mid, col: 1.0 < abs(mid[0]) < 2.0 and mid[1] < -.8)        # the old cracks
    for n in ("StormA", "StormB", "StormC", "StormD"):
        K.empty(b.pet.parts[n])
    B.face(b, clay, (0, -1.02, 7.62), 1.34, 0, (0, .10, -.20), 0, (.37, -.76, .16), (.30, -.95, .04), DARK[1], .30, .18)


# ------------------------------------------------------------------------------------------------ the creature

def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, FACE_ICE, rows=B.APE["skull"])
    K.cheeks(f, FACE_ICE, rows=B.APE["cheek"])
    K.jaw(j, BLUE, rows=B.APE["jaw"], wide=.96)
    B.eyes(b, clay, FACE_ICE, None, DARK, PIT, None, -16, -14, .84)
    B.tube(f, [(0, -.84, .28), (0, -1.02, .06), (0, -1.00, -.10)], [(.10, .06), (.17, .12), (.14, .07)], (0, -1, .1), SNOW)
    # brows and moustache of frost, one long lock each side; the beard is laid by tools/art/beasts_voxel/_fix_made.py
    B.tube(f, [(.04, -.94, .30), (.28, -.90, .42), (.62, -.66, .54), (.96, -.24, .74)], [(.09, .07), (.17, .12), (.14, .10), (.03, .03)], (.1, -.6, 1), [LOCK[1], LOCK[1], LOCK[2]], twin=True)
    B.tube(f, [(.05, -1.02, -.14), (.32, -.98, -.20), (.60, -.82, -.38), (.76, -.66, -.74)], [(.10, .08), (.15, .11), (.12, .09), (.03, .03)], (.2, -1, .3), [LOCK[1], LOCK[1], LOCK[2]], twin=True)

    clay.tube("HeadGlow", [f.at((0, .30, -.66)), f.at((0, .36, -.24))], [(.50, .42), (.56, .48)], (0, -1, 0), (GLOW,) * 3)     # light instead of a neck


def sculpt(b, clay):
    head(b, clay)
    # hips, belly, the two cliffs of ribs, the back, a collar over the heart
    clay.tube("Body", [(0, .15, 3.22), (0, .15, 3.46), (0, .14, 3.80), (0, .14, 4.02)], [(.80, .60), (1.12, .86), (1.10, .84), (.78, .58)], (0, -1, 0), BLUE)
    clay.tube("Body", [(0, -.92, 3.80), (0, -1.06, 4.00), (0, -1.06, 4.26), (0, -.92, 4.44)], [(.42, .26), (.62, .44), (.60, .44), (.40, .26)], (0, -1, 0), [edged(ICE)] * 3)
    clay.tube("Body", [(.86, -.20, 3.84), (.92, -.28, 4.04), (.98, -.28, 4.32), (.98, -.18, 4.50)], [(.32, .38), (.46, .58), (.46, .58), (.34, .40)], (0, -1, 0), [edged(ICE)] * 3, twin=True)
    clay.tube("Body", [(1.24, -.24, 4.36), (1.40, -.42, 4.88), (1.50, -.48, 5.80), (1.48, -.36, 6.50), (1.26, -.10, 7.02)], [(.50, .46), (.80, .86), (.92, 1.00), (.86, .90), (.52, .52)], (0, -1, 0), [edged(BLUE), edged(ICE), edged(ICE), SNOW], twin=True)
    clay.tube("Body", [(0, .84, 4.38), (0, .98, 5.00), (0, 1.02, 6.20), (0, .70, 7.10)], [(1.05, .30), (1.72, .52), (1.90, .62), (1.20, .44)], (0, 1, 0), [edged(BLUE), edged(BLUE), SNOW])
    clay.tube("Body", [(-1.0, -.50, 6.86), (-.46, -.98, 6.74), (.46, -.98, 6.74), (1.0, -.50, 6.86)], [(.18, .16), (.30, .28), (.30, .28), (.18, .16)], (0, -.3, 1), SNOW)
    B.vein(clay, "Body", "BodyGlow", [(1.02, 0, 6.12), (1.36, 0, 5.92), (1.24, 0, 5.56), (1.62, 0, 5.30), (1.52, 0, 4.98)], .060, (GLOW,) * 3, twin=True)
    B.vein(clay, "Body", "BodyGlow", [(1.36, 0, 5.92), (1.74, 0, 6.00), (1.94, 0, 6.24)], .050, (GLOW,) * 3, twin=True)
    for tag, (e, w, down, palm) in ARMS.items():
        x = 1 if tag == "L" else -1
        e, w, sh = A(e), A(w), A((2.62 * x, .10, 6.62))
        o = A((3.05 * x, .12, 6.72))
        clay.tube("Arm" + tag, [o + (-.08 * x, 0, -.84), o + (0, 0, -.46), o + (.02 * x, 0, .36), o + (-.04 * x, 0, .82)], [(.62, .62), (1.04, 1.04), (1.06, 1.06), (.62, .62)], (0, -1, 0), [edged(BLUE), edged(ICE), SNOW])                         # snow lies on the shoulders
        m, u = e * .72 + sh * .28 + (0, 0, -.08), X.unit(e - sh)
        clay.tube("Arm" + tag, [m - u * .52, m - u * .20, m + u * .20, m + u * .44], [(.36, .36), (.52, .52), (.52, .52), (.34, .34)], (0, -1, .2), BLUE)
        d, n = X.unit(w - e), np.linalg.norm(w - e)
        clay.tube("Fore" + tag, [e + d * n * .16, e + d * n * .38, e + d * n * .78, e + d * n * 1.0], [(.42, .42), (.78, .74), (.86, .82), (.64, .60)], palm, [edged(BLUE), edged(ICE), edged(ICE)])
        h = B.hand(clay, "Fore" + tag, w + d * .22, down, palm, x, 1.60, 4, .38, 1.18, (HAND(.40), HAND(), HAND(-.45)), None)
        b.__dict__.setdefault("hands", []).append(("Fore" + tag, h))
    # the whirl: long bands of snow that turn as they fall, each one closed piece, from violet to white
    for name, z0, z1, r0, r1, count, wide, a0, sweep in STORM:
        for i in range(count):
            u = np.linspace(0, 1, 7)
            a = a0 + 2 * np.pi * i / count + np.radians(sweep) * u
            r = r0 + (r1 - r0) * u + .16 * np.sin(u * np.pi) + .30 * u ** 4 * (name != "StormD")
            path = np.c_[np.sin(a) * r, -np.cos(a) * r, z0 + (z1 - z0) * u + .10 * np.sin(u * 5)]
            rings = []
            for k in range(7):
                d = X.unit(path[min(k + 1, 6)] - path[max(k - 1, 0)])
                o = A((np.sin(a[k]), -np.cos(a[k]), .2 if name != "StormD" else 1.6))
                o = X.unit(o - d * (o @ d))
                s, w = np.cross(d, o), wide * (.45, .92, 1.0, .95, .80, .52, .08)[k]
                rings.append([path[k] + s * w * p + o * g for p, g in ((-1, -.06), (1, -.06), (.72, .17), (-.72, .17))])
            tone = [tuple(F.ramp(WHIRL, min(1, .04 + .18 * k + .08 * (i % 2) + e)) for e in (.12, 0, -.14)) for k in range(6)]
            clay.form(name, rings, tone, k=i)
    for i in range(7):                                      # blocks that broke off and go round him
        a, r = 2 * np.pi * i / 7, (.36, .20, .28)[i % 3]
        clay.add("Blocks", (np.sin(a) * 2.45, -np.cos(a) * 2.45, 3.15 + .55 * np.sin(2.3 * i)), (r, r * .9, r * .8), (25 * i, 14 * i, 40 * i), FACE_ICE, bev=.30 * r)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    from beasts import _gear as G, _ice as I
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    f, y = b.head, A((0, -1.0, 0))
    K.spark(b, b.eye, b.look, .038)                         # crystals, belt, guards and firs are the carved ones
    deep, edge = ((34, 46, 122), (48, 88, 176), (92, 148, 214)), ((92, 148, 214), (188, 220, 248), (236, 246, 255))
    for k, (part, h) in enumerate(b.hands):                 # the storm burns in its palms
        frame, light = X.panel(h.at((0, .40, .20)), h.R[:, 2], .36, GLOW, deep, edge, 3 + k, up=h.R[:, 1])
        put(part, frame)
        put(part + "Glow", light)
    # ---- the crown: shards that grew, a band of silver before them
    for x, yy, lean, long, r in ((0, -.22, 0, 1.70, .30), (.36, -.12, .22, 1.35, .26), (.62, .10, .44, 1.0, .23), (.24, .30, .10, 1.45, .25), (.56, .36, .40, .80, .20)):
        for s in ((1, -1) if x else (1,)):
            p = f.at((x * s * .86, yy, .50))
            q = p + A((lean * s, .18, 1.0)) * long
            b.solid("Head", [I.shard(p, q, r)], lambda c, n, p=p, q=q: F.ramp(SHARD, np.clip((c - p) @ (q - p) / ((q - p) @ (q - p)) + .22 * (I.chance(n) - .5), 0, 1)))        # noqa: B023
    put("Head", G.place(G.brow(.92, SILVER, SHARD, light=GLOW, bend=.5), f.at((0, -.74, .64)), (0, -1, .25)))
    # ---- the ring that keeps the storm in, on four chains
    o = HEART + (0, -.80, 0)
    rows, cols = X.turned(o, y, [(-.12, .86), (-.12, 1.05), (-.02, 1.16), (.09, 1.05), (.12, .95), (.06, .86)], [X.tones("silver")[k] for k in (0, 1, 2, 1, 1, 0)], 12)
    put("Core", X.rings(rows, cols, loop=True))
    X.LEAN[0] = 2
    for a in np.radians((45, 135, 225, 315)):
        d = A((np.sin(a), 0, np.cos(a)))
        z = clay.hit("Body", HEART + d * 1.95, y)
        put("Core", X.stud(o + d * 1.0 + y * .06, y, .17, "silver", 8), X.chain([o + d * 1.12, (o + d * 1.12) * .5 + z * .5 + (0, -.05, -.06), z + (0, -.06, 0)], .42, .29, .065, "silver"))
        put("Body", X.stud(z, y, .20, "silver", 8))
    X.LEAN[0] = 0
    for a in np.radians((0, 90, 180, 270)):
        d = A((np.sin(a), 0, np.cos(a)))
        put("Core", X.claw([o + d * 1.02 + y * .05, o + d * 1.30 + y * .10, o + d * 1.62 + y * .02], .13, (206, 218, 244)))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
