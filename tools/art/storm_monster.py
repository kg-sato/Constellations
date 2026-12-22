"""storm_monster: the storm monster of the after-fall cutscene (owner's villain v7, 2026-12-21:
qa/canvas/1-rescue-loop/v7-villain-storm-monster.jpg; storyboard qa/canvas/10-motion-storyboards/v4-01-fall-storm-monster.html).
It replaces Aeolus. Headless Blender.

  "<blender.exe>" -b --factory-startup -P tools/art/storm_monster.py -- [norender]

The v7 concept's shapes (tools/art/concepts_v4.py monster(), same puffs, same random rim) in the pets' stepped small
cubes: an indigo puff-ball cloud with darker puffs behind and lit caps on top, two yellow lightning horns, angry yellow
eyes (high outside, low inside) with a black rim and red pupils, a wide toothy grin with a purple glow inside, and two
segmented dark arms raised to big puffy fists. Design units are the concept's studs x 0.8 (so the model fits the
sculpt lattice), KS = 2 studs per unit: the body is about 13 studs tall, 16 wide; horns to 16.6 studs.

Parts (parent): Body (root) > Horns (glow), EyeInk, Eyes (glow), Pupils (glow), MouthInk, MouthIn (glow), TeethTop, Jaw,
Smile (hidden at rest), ArmL > FistL, ArmR > FistR. L/R are the monster's own (L = its left = -X in Roblox).
The rest pose is v7's: mouth open, fists raised. The game (CutsceneArt.StormMonster) opens and shuts the eyes (scale
Eyes/EyeInk/Pupils in height about their Joint), the mouth (MouthInk/MouthIn/TeethTop in height about their Joint at the
mouth's top edge, Jaw rides the bottom edge; Smile, the closed grin, shows below 0.1) and turns the arms about the
shoulders. MouthIn's colour is the glow inside the mouth (the game sets it).
Anchors (model space, origin = bottom centre): Core (the body's middle), Face (between the eyes), Mouth (the open
mouth's middle, in front), Top, FistL, FistR.
Writes assets/models/Cutscene/StormMonster.* and the check renders qa/cutscene_art/storm_monster.png (front, 3/4 and
mouth shut beside a 5-stud figure) and storm_monster_face.png.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import cutkit as K  # noqa: E402
import studlib as S  # noqa: E402
from sculpt import emit_all, s_ell, s_fn, sculpt  # noqa: E402

NAME = "StormMonster"
U, ZUP = 0.8, 3.2   # concept studs -> design units (x 0.8, lifted so the body's bottom sits on z = 0)
KS = 2.0            # studs per design unit
PITCH = 0.175       # body, arms, fists: 0.35-stud cubes
FINE = 0.08         # eyes, mouth, teeth, horns: 0.16-stud cubes so the edges read

# the concept's colours (v7), the board's dark ink
PAL = {"body": (64, 34, 140), "deep": (34, 16, 84), "top": (112, 72, 206), "ink": (14, 5, 36)}
WHITE = [(236, 236, 236), (244, 244, 244), (250, 250, 250), (252, 252, 252)]
YELLOW, RED, HORN, MOUTH = (255, 214, 40), (226, 24, 24), (255, 220, 40), (120, 40, 230)


def P(x, y, z):
    """a concept point (studs, front -y) -> design units"""
    return (U * x, U * y, U * z + ZUP)


def in_poly(px, pz, poly):
    """even-odd point in polygon test on arrays (x, z plane)"""
    inside = np.zeros(np.shape(px), bool)
    n = len(poly)
    for i in range(n):
        (x1, z1), (x2, z2) = poly[i], poly[(i + 1) % n]
        if z1 == z2:
            continue
        cross = ((z1 > pz) != (z2 > pz)) & (px < (x2 - x1) * (pz - z1) / (z2 - z1) + x1)
        inside ^= cross
    return inside


def slab(poly, at, y0, y1):
    """a flat polygon (concept x, z offsets around concept point `at`) extruded between concept depths y0..y1"""
    pts = [(U * (at[0] + x), U * (at[2] + z) + ZUP) for x, z in poly]
    lo = (min(p[0] for p in pts) - 0.05, U * min(y0, y1), min(p[1] for p in pts) - 0.05)
    hi = (max(p[0] for p in pts) + 0.05, U * max(y0, y1), max(p[1] for p in pts) + 0.05)
    return s_fn(lo, hi, lambda X, Y, Z: in_poly(X, Z, pts) & (Y >= lo[1]) & (Y <= hi[1]))


BALLS = []          # every body ball (design centre, radii): the face plates hug the front they make


def front(X, Z):
    """design y of the body's front surface over (X, Z) (the most forward ball), +inf where no ball is"""
    f = np.full(np.shape(X), np.inf)
    for (cx, cy, cz), (rx, ry, rz) in BALLS:
        q = 1 - ((X - cx) / rx) ** 2 - ((Z - cz) / rz) ** 2
        f = np.where(q > 0, np.minimum(f, cy - ry * np.sqrt(np.clip(q, 0, None))), f)
    return np.where(np.isfinite(f), f, 0.0)


def skin(inside, lo, hi, proud, deep):
    """the cells over the body's front inside (X, Z) test `inside`, from `deep` behind the surface to `proud` in front
    of it (design units): a plate that follows the body's curve"""
    def fn(X, Y, Z):
        f = front(X, Z)
        return inside(X, Z) & (Y >= f - proud) & (Y <= f + deep)
    return s_fn((lo[0], -3.2, lo[1]), (hi[0], 0.5, hi[1]), fn)


def poly_skin(poly, at, proud, deep):
    pts = [(U * (at[0] + x), U * (at[2] + z) + ZUP) for x, z in poly]
    lo = (min(p[0] for p in pts) - 0.05, min(p[1] for p in pts) - 0.05)
    hi = (max(p[0] for p in pts) + 0.05, max(p[1] for p in pts) + 0.05)
    return skin(lambda X, Z: in_poly(X, Z, pts), lo, hi, proud, deep)


def flat_skin(poly, at, proud, deep):
    """a flat plate (a tooth): the body's front at the polygon's middle, `proud` in front of it, `deep` behind"""
    cx, _, cz = P(at[0], 0, at[2])
    f = float(front(np.array([cx]), np.array([cz]))[0])
    return slab(poly, at, (f - proud) / U, (f + deep) / U)


def oval_skin(c, rx, rz, proud, deep):
    cx, _, cz = P(*c)
    ax, az = U * rx, U * rz
    return skin(lambda X, Z: ((X - cx) / ax) ** 2 + ((Z - cz) / az) ** 2 <= 1, (cx - ax, cz - az), (cx + ax, cz + az),
                proud, deep)


def line_skin(pts, w, proud, deep):
    """a thick line through concept (x, z) points, w design units wide each side"""
    q = [(U * x, U * z + ZUP) for x, z in pts]

    def inside(X, Z):
        d = np.full(np.shape(X), 1e9)
        for (ax, az), (bx, bz) in zip(q, q[1:]):
            vx, vz = bx - ax, bz - az
            t = np.clip(((X - ax) * vx + (Z - az) * vz) / (vx * vx + vz * vz), 0, 1)
            d = np.minimum(d, np.hypot(X - ax - t * vx, Z - az - t * vz))
        return d <= w
    return skin(inside, (min(p[0] for p in q) - w, min(p[1] for p in q) - w),
                (max(p[0] for p in q) + w, max(p[1] for p in q) + w), proud, deep)


def ball(sc, c, r, sq, key, body=False):
    sc.ell(P(*c), (U * r, U * r, U * r * sq), key)
    if body:
        BALLS.append((P(*c), (U * r, U * r, U * r * sq)))


# v7's body puffs (x, y, z, r), drawn as balls squashed 0.92 in height, a darker copy of each a little behind and
# below, a lit cap on the upper ones, and 26 small puffs round the rim (the concept's random.seed(4))
PUFFS = [(-3.2, 0, -.2, 1.7), (-2.3, .1, 1.5, 1.8), (-.7, .2, 2.5, 1.9), (1.2, .2, 2.4, 1.85), (2.6, .1, 1.3, 1.75),
         (3.3, 0, -.3, 1.6), (-1.8, -.1, -1.7, 1.8), (.2, 0, -2.1, 1.9), (2.0, -.1, -1.6, 1.75), (0, 0, 0, 2.8)]
EYE = [(-.95, .1), (1.05, .85), (1.15, -.1), (.55, -.6), (-.2, -.55)]      # the eye at +x; the other is its mirror
HORN_PTS = [(0, 0), (.5, 1.6), (1.15, 1.35), (1.5, 3.4), (2.3, .9), (1.55, 1.0), (1.35, -.2)]
MOUTH_C = (0, -2.75, -.75)
INK = [(-2.3, .35), (0, -.1), (2.3, .35), (1.9, -1.35), (0, -1.9), (-1.9, -1.35)]
INSIDE = [(-1.6, -.1), (1.6, -.1), (1.2, -1.2), (0, -1.5), (-1.2, -1.2)]
TOOTH_UP, TOOTH_LOW = [(-.3, .1), (0, -.75), (.3, .1)], [(-.26, -.1), (0, .6), (.26, -.1)]
SHOULDER = (3.5, -.3, -1.3)   # concept point of the +x shoulder (the monster's left)
FIST = (6.1, -1.3, 1.9)
MOUTH_TOP = -.6               # concept z the mouth shuts to (its top edge's middle)
JAW_Z = -2.3


def build():
    p = K.Rig(NAME, KS, PITCH, dict(PAL, white=WHITE, tooth=WHITE))
    random.seed(4)
    b = sculpt(p, p.part("Body", parent=None, motion="bob", pivot=P(0, 0, 0)))
    for x, y, z, r in PUFFS:
        ball(b, (x * 1.02, y + .5, z - .35), r * 1.02, .92, "deep", True)
    for x, y, z, r in PUFFS:
        ball(b, (x, y, z), r, .92, "body", True)
    for x, y, z, r in PUFFS:
        if z > .9:
            ball(b, (x * .98, y + .1, z + .32), r * .86, .9, "top", True)
    for i in range(26):
        a = random.uniform(0, math.tau)
        y = random.uniform(.2, 1)
        r = random.uniform(.35, .75)
        ball(b, (4.3 * math.cos(a), y, 3.2 * math.sin(a)), r, .9, "body" if i % 2 else "deep", True)

    # lightning horns: two zigzag bolts standing out of the top puffs, glowing yellow
    hn = sculpt(p, p.part("Horns", parent="Body", kind="glow", glow=HORN, pivot=P(0, -.3, 3.0)), pitch=FINE, ao=0.0)
    for s in (1, -1):
        hn.add(slab([(s * x, z) for x, z in HORN_PTS], (s * 1.7, 0, 3.0), -.575, -.025), "white")

    # eyes: a black rim, the yellow eye a little proud of it, a red pupil on top; one pivot between them
    eye_c = P(0, -2.8, .7)
    ink = sculpt(p, p.part("EyeInk", parent="Body", kind="face", pivot=eye_c), pitch=FINE)
    ey = sculpt(p, p.part("Eyes", parent="Body", kind="glow", glow=YELLOW, pivot=eye_c), pitch=FINE, ao=0.0)
    pu = sculpt(p, p.part("Pupils", parent="Body", kind="glow", glow=RED, pivot=eye_c), pitch=FINE, ao=0.0)
    for s in (1, -1):
        ink.add(poly_skin([(s * x * 1.16, z * 1.2) for x, z in EYE], (s * 1.35, 0, .75), 0.1, 0.3), "ink")
        ey.add(poly_skin([(s * x, z) for x, z in EYE], (s * 1.35, 0, .75), 0.15, 0.25), "white")
        pu.add(oval_skin((s * 1.2, 0, .62), .3, .42, 0.23, 0.1), "white")

    # the mouth: black rim, purple glow inside, seven top teeth, five bottom teeth on the jaw; the shut grin (hidden)
    top = P(0, -2.8, MOUTH_TOP)
    mi = sculpt(p, p.part("MouthInk", parent="Body", kind="face", pivot=top), pitch=FINE)
    mi.add(poly_skin(INK, MOUTH_C, 0.1, 0.3), "ink")
    mo = sculpt(p, p.part("MouthIn", parent="Body", kind="glow", glow=MOUTH, pivot=top), pitch=FINE, ao=0.0)
    mo.add(poly_skin(INSIDE, MOUTH_C, 0.13, 0.25), "white")
    tt = sculpt(p, p.part("TeethTop", parent="Body", kind="face", motion="teeth", pivot=top), pitch=FINE)
    jw = sculpt(p, p.part("Jaw", parent="Body", kind="face", motion="jaw", pivot=P(0, -2.9, JAW_Z)), pitch=FINE)
    for i in range(7):
        x = -1.9 + i * 1.9 / 3
        y = .22 - .3 * (1 - abs(x) / 2)
        tt.add(flat_skin(TOOTH_UP, (x, 0, MOUTH_C[2] + y), 0.28, 0.12), "tooth")
        if 0 < i < 6:
            low = -1.55 + .2 * abs(x)
            jw.add(flat_skin(TOOTH_LOW, (x, 0, MOUTH_C[2] + low), 0.28, 0.12), "tooth")
    # the board's shut grin: seven points zigzagging across the mouth (R.boss, mouth 0); its own lattice, as it never
    # shows with the open mouth's pieces
    sm = sculpt(p, p.part("Smile", parent="Body", kind="face", pivot=top), pitch=FINE * 1.07)
    sm.add(line_skin([(-1.45 + 0.483 * i, -1.03 - 0.31 * (i % 2)) for i in range(7)], 0.1, 0.12, 0.3), "ink")
    # one cell, one piece: the eye and mouth pieces share a lattice, so the higher one keeps a shared cell
    for lo_, hi_ in ((ink, ey), (ink, pu), (ey, pu), (mi, mo), (mi, tt), (mi, jw), (mo, tt), (mo, jw)):
        lo_.g[hi_.g > 0] = 0

    # arms: four dark balls from the shoulder up to a fist of five puffs (raised, as v7)
    for s, side in ((1, "L"), (-1, "R")):
        sh = (s * SHOULDER[0], SHOULDER[1], SHOULDER[2])
        am = sculpt(p, p.part("Arm" + side, parent="Body", motion="arm", pivot=P(*sh)))
        for k in range(4):
            ball(am, (s * (4.0 + k * .5), -.4 - .2 * k, -.8 + .55 * k), .72, 1.0, "deep")
        ball(am, (s * 3.55, -.3, -1.25), .7, 1.0, "deep")
        fc = (s * FIST[0], FIST[1], FIST[2])
        fs = sculpt(p, p.part("Fist" + side, parent="Arm" + side, motion="fist", pivot=P(*fc)))
        for dx, dy, dz, r in [(0, 0, 0, 1.0), (.75, .1, .1, .8), (-.7, .1, 0, .8), (.1, -.2, .7, .8), (0, 0, -.6, .8)]:
            ball(fs, (s * (6.1 + dx * .8), -1.3 + dy, 1.9 + dz), r, 1.0, "body")
        fs.paint(s_ell(P(s * 6.1, -1.4, 2.75), (U * 1.3, U * 1.3, U * .7)), "top")
    return p


HIDDEN = ["Smile"]
FACE_PARTS = ["EyeInk", "Eyes", "Pupils"]
MOUTH_PARTS = ["MouthInk", "MouthIn", "TeethTop", "Jaw"]


def render():
    os.makedirs(K.QA, exist_ok=True)
    S.new_scene()
    S.lights()
    root, obs, data = K.load(NAME, hide=HIDDEN)
    K.place(root, (0, 0, 0), yaw=0)
    root, obs, data = K.load(NAME, hide=HIDDEN)
    K.place(root, (30, 0, 0), yaw=-35)
    root, obs, data = K.load(NAME, hide=MOUTH_PARTS)
    K.place(root, (60, 0, 0), yaw=0)
    for x, label in ((0, "front (v7)"), (30, "3/4"), (60, "mouth shut (Smile)")):
        S.text(label, (x, -8, -1.5), 1.4)
    S.humanoid((-15, -4, 0), 0)
    K.persp((24, -150, 9), (24, 0, 8), lens=50, width=3000, height=900)
    S.render_to(os.path.join(K.QA, "storm_monster.png"))
    S.new_scene()
    S.lights()
    root, obs, data = K.load(NAME, hide=HIDDEN)
    K.place(root, (0, 0, 0), yaw=0)
    S.humanoid((-9, -6, 0), 0)
    K.persp((-2.5, -48, 4.5), (-1, 0, 7.5), lens=36, width=1600, height=900)
    S.render_to(os.path.join(K.QA, "storm_monster_face.png"))
    S.new_scene()
    root, obs, data = K.load(NAME)
    K.scan(NAME, obs)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    S.new_scene()
    p = build()
    emit_all(p)
    p.finish()
    fl, fr = P(FIST[0], FIST[1], FIST[2]), P(-FIST[0], FIST[1], FIST[2])
    data = K.annotate(NAME, hidden=HIDDEN, palette={k: list(v) for k, v in PAL.items()},
                      anchors={"Core": p.rbx(P(0, 0, 0)), "Face": p.rbx(P(0, -3.0, .7)), "Mouth": p.rbx(P(0, -3.1, -1.4)),
                               "Top": p.rbx(P(0, 0, 4.3)), "FistL": p.rbx(fl), "FistR": p.rbx(fr)},
                      mouth={"top": p.rbx(P(0, -2.8, MOUTH_TOP)), "jaw": p.rbx(P(0, -2.9, JAW_Z))},
                      note="rest = v7 (mouth open, fists raised). Eyes, EyeInk, Pupils share a Joint between the eyes: "
                           "scale their height about it to open or shut the eyes. MouthInk, MouthIn, TeethTop have their "
                           "Joint on the mouth's top edge: scale their height about it to open the mouth; Jaw (bottom "
                           "teeth, Joint at their roots) rides up as the mouth shuts; Smile (hidden) is the shut grin. "
                           "ArmL/ArmR turn about the shoulder Joint, FistL/FistR follow. MouthIn and the Horns/Eyes/Pupils "
                           "are glow pieces: Part.Color is their colour.")
    K.report(data)
    if "norender" not in argv:
        render()


if __name__ == "__main__":
    main()
