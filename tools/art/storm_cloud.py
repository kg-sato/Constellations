"""storm_cloud: the little storm cloud that holds a stolen pet in the after-fall cutscene (storyboards v3, 2026-12-20:
qa/canvas/10-motion-storyboards/v3-*; it replaces the v2 wind jar). Headless Blender.

  "<blender.exe>" -b --factory-startup -P tools/art/storm_cloud.py -- [norender]

The board's cloud (storyboard_v3.py R.scloud) in the pets' stepped small cubes: eight round puffs in front (the board's
PUFFS), four behind for depth, in UITheme.Looks.slab purples: Wall body, Edge underside, Tray tops, Row highlights,
a ZonesConfig sky-blue rim on the upper left of the top puffs. A hollow in the front (the board's window) shows the
backlit core; three small Wall lip puffs cover its bottom, so the pet inside sits in the cloud.
  StormCloud.glb  Body (the top centre puff, root) and Puff2..Puff15, each its own piece with its Joint at its centre:
                  the swipe blows them apart. Every cube belongs to one piece, so a piece flying off leaves no hole.
                  Core (glow, white): the lining at the back of the hollow; the game colours it with the pet's rarity
                  (faint at rest, bright under the hover).
Anchors (model space, origin = bottom centre): Socket (where the pet stands in the hollow), Core (the hollow's middle),
Mouth (the front of the hollow), Top. JSON "window": the hollow's opening in studs (width, height, seen height).
Writes assets/models/Cutscene/StormCloud.* and the check render qa/cutscene_art/storm_cloud.png.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

import cutkit as K  # noqa: E402
import studlib as S  # noqa: E402
from sculpt import emit_all, s_ell, s_fn, sculpt  # noqa: E402

NAME = "StormCloud"
KS = 0.5            # studs per design unit: 3.7 studs wide, 2.1 tall (the board's pick: a cloud about 0.3 of the frame)
PITCH = 0.18        # 0.09-stud cubes
Q = 4.0             # the board's cloud unit Q in design units (its PUFFS are in Q)
ZC = 0.56 * Q       # the board's cloud centre over the cloud's bottom

# UITheme.Looks.slab and ZonesConfig's Breeze Valley sky (the board's SLAB and SKYB)
PAL = {"edge": (42, 12, 102), "wall": (79, 33, 168), "tray": (140, 102, 230), "row": (212, 191, 255),
       "track": (53, 22, 138), "sky": (120, 190, 255)}
WHITE = [(236, 236, 236), (244, 244, 244), (250, 250, 250), (252, 252, 252)]
RARITY = {"Common": (190, 196, 204), "Uncommon": (92, 222, 92), "Rare": (64, 156, 255), "Epic": (176, 84, 255),
          "Legendary": (255, 196, 40), "Mythic": (255, 64, 140)}

# the board's puffs (x, y down, r in Q; drawn 0.72 r tall, 0.04 Q low) -> design centres and radii; front row at y 0
BOARD = [(0, -0.24, 0.4), (-0.62, 0.1, 0.3), (-0.36, -0.14, 0.36), (0.36, -0.12, 0.35), (0.64, 0.1, 0.28),
         (-0.32, 0.22, 0.34), (0.32, 0.22, 0.34), (0, 0.26, 0.36)]
PUFFS = [((px * Q, 0.0, ZC - (py + 0.04) * Q), (r * Q, 0.85 * r * Q, 0.72 * r * Q)) for px, py, r in BOARD]
PUFFS += [((-1.6, 1.4, 2.2), (1.5, 1.3, 1.1)), ((1.6, 1.4, 2.2), (1.5, 1.3, 1.1)),      # behind: round from the side
          ((0.0, 1.5, 2.9), (1.6, 1.3, 1.15)), ((0.0, 1.25, 1.5), (1.4, 1.1, 1.0))]
TOP = {0, 2, 3}                     # the board's top puffs (py <= -0.05): Row highlight and the sky rim
UPPER = {0, 1, 2, 3, 4, 8, 9, 10}   # lit Tray caps
# the window: the board's 0.575 Q x 0.41 Q opening 0.06 Q under the centre, made a hollow 1.8 deep
HOLLOW = ((0.0, -0.7, ZC - 0.06 * Q), (0.575 * Q, 1.8, 0.41 * Q))
CORE_Y = -0.45                      # hollow lining behind this is the Core glow, in front of it Track, the rim Edge
RIM_Y = -1.15
# the board's three Wall lips over the window's bottom: (x, z) and radii (x, z)
WY = ZC - 0.06 * Q
LIPS = [((-0.32 * Q, WY - 0.37 * Q), (0.26 * Q, 0.15 * Q)), ((0.32 * Q, WY - 0.37 * Q), (0.26 * Q, 0.15 * Q)),
        ((0.0, WY - 0.44 * Q), (0.3 * Q, 0.14 * Q))]
LIP_Y, LIP_RY = -1.05, 0.62


def inside(X, Y, Z, c, r, s=1.0):
    return ((X - c[0]) / (s * r[0])) ** 2 + ((Y - c[1]) / (s * r[1])) ** 2 + ((Z - c[2]) / (s * r[2])) ** 2 <= 1.0


def build():
    p = K.Rig(NAME, KS, PITCH, dict(PAL, white=WHITE))
    tmp = sculpt(p, p.part("Tmp", parent=None))
    for c, r in PUFFS:
        tmp.ell(c, r, "wall")
    # shading as the board: lit Tray caps, Row spots on the top puffs, the sky rim on their upper left, Edge under
    for k in sorted(UPPER):
        c, r = PUFFS[k]
        tmp.paint(s_ell((c[0] - 0.08 * r[0], c[1], c[2] + 0.45 * r[2]), (0.86 * r[0], 0.9 * r[1], 0.62 * r[2])), "tray")
    for k in sorted(TOP):
        c, r = PUFFS[k]
        tmp.paint(s_ell((c[0] - 0.3 * r[0], c[1] - 0.45 * r[1], c[2] + 0.55 * r[2]), (0.34 * r[0], 0.4 * r[1], 0.22 * r[2])),
                  "row")
        rim = (lambda c, r: lambda X, Y, Z: inside(X, Y, Z, c, r) & ~inside(
            X, Y, Z, (c[0] + 0.1 * r[0], c[1], c[2] - 0.12 * r[2]), r))(c, r)
        tmp.paint(s_fn((c[0] - r[0], c[1] - r[1], c[2] - r[2]), (c[0] + r[0], c[1] + r[1], c[2] + r[2]), rim), "sky")
    tmp.paint(s_fn((-5, -4, -1), (5, 4, 0.5), lambda X, Y, Z: Z < 0.42), "edge")

    lo = [tmp._lo(a) for a in range(3)]
    X, Y, Z = np.meshgrid(*[lo[a] + (np.arange(tmp.n[a]) + 0.5) * PITCH for a in range(3)], indexing="ij")
    # the hollow, its lining: Core glow at the back, Track toward the mouth, Edge on the rim
    hc, hr = HOLLOW
    tmp.g[inside(X, Y, Z, hc, hr)] = 0
    lining = (tmp.g > 0) & inside(X, Y, Z, hc, hr, 1.18)
    tmp.g[lining & (Y <= CORE_Y)] = tmp._k("track")
    tmp.g[lining & (Y <= RIM_Y)] = tmp._k("edge")
    core = lining & (Y > CORE_Y)
    tmp.g[core] = 0
    # the lips, in front of the pet's feet (after the hollow, so it does not eat them)
    before = tmp.g > 0
    for (x, z), (rx, rz) in LIPS:
        tmp.ell((x, LIP_Y, z), (rx, LIP_RY, rz), "wall", keep=True)
        tmp.paint(s_ell((x - 0.1 * rx, LIP_Y - 0.1, z + 0.5 * rz), (0.8 * rx, 0.7 * LIP_RY, 0.55 * rz)), "tray")
    lips = (tmp.g > 0) & ~before
    core &= ~lips
    tmp.g[(Z < 0.42) & lips] = tmp._k("edge")

    # every cube to its nearest puff (lips included): one piece each, nothing shared
    shapes = [(c, r) for c, r in PUFFS] + [((x, LIP_Y, z), (rx, LIP_RY, rz)) for (x, z), (rx, rz) in LIPS]
    d = np.stack([((X - c[0]) / r[0]) ** 2 + ((Y - c[1]) / r[1]) ** 2 + ((Z - c[2]) / r[2]) ** 2 for c, r in shapes])
    label = np.argmin(d, axis=0)
    occ = tmp.g > 0
    g, keys = tmp.g.copy(), list(tmp.keys)
    del p.parts["Tmp"], p.__dict__["_sculpts"]["Tmp"]
    p.order.remove("Tmp")
    for k, (c, r) in enumerate(shapes):
        m = occ & (label == k)
        name = "Body" if k == 0 else "Puff%d" % (k + 1)
        sc = sculpt(p, p.part(name, parent=None if k == 0 else "Body", motion="puff", pivot=c))
        sc.keys = list(keys)
        sc.g = np.where(m, g, 0).astype(np.int16)
    cs = sculpt(p, p.part("Core", parent="Body", kind="glow", glow=(255, 255, 255), pivot=hc), ao=0.0)
    cs.keys = [None, "white"]
    cs.g = np.where(core, 1, 0).astype(np.int16)
    return p


def render():
    os.makedirs(K.QA, exist_ok=True)
    S.new_scene()
    S.lights()
    track = np.array(PAL["track"], float)
    states = [("rest, Common", "Common", 0.25), ("rest, Epic", "Epic", 0.25), ("hover, Legendary", "Legendary", 1.0),
              ("hover, Mythic", "Mythic", 1.0)]
    x = 0.0
    for label, tier, g in states:
        light = np.array(RARITY[tier], float) * 0.55 + 255 * 0.45
        col = tuple(int(v) for v in track + (light - track) * (0.35 + 0.65 * g))
        root, obs, data = K.load(NAME, glows={"Core": col})
        K.place(root, (x, 0, 0.5), yaw=-15)
        S.text(label, (x, -2, -0.7), 0.3)
        x += 4.6
    root, obs, data = K.load(NAME, glows={"Core": (255, 220, 120)})
    centre = Vector((0, 0, 1.0))
    for o in obs:
        dv = o.location - centre
        dv = dv / max(dv.length, 1e-6)
        o.location += dv * 0.8
    K.place(root, (x + 0.5, 0, 0.5), yaw=-15)
    S.text("swipe: the puffs fly apart", (x + 0.5, -2, -0.7), 0.3)
    S.humanoid((-4.2, 0, 0), 0)
    K.ortho((9.6, 0, 1.6), 30, 3000, 700, elev=10)
    S.render_to(os.path.join(K.QA, "storm_cloud.png"))
    # the z-fight scan of one cloud at rest
    S.new_scene()
    root, obs, data = K.load(NAME)
    K.scan(NAME, obs)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    S.new_scene()
    p = build()
    emit_all(p)
    p.finish()
    hc, hr = HOLLOW
    lip_top = max(z + rz for (x, z), (rx, rz) in LIPS)
    data = K.annotate(NAME, palette={k: list(v) for k, v in PAL.items()}, rarity_colors=RARITY,
                      anchors={"Socket": p.rbx((0, -0.15, hc[2] - hr[2] + 0.02)), "Core": p.rbx(hc),
                               "Mouth": p.rbx((0, -1.4, hc[2])), "Top": p.rbx((0, 0.4, 4.2))},
                      window=[round(2 * hr[0] * KS, 3), round(2 * hr[2] * KS, 3), round((hc[2] + hr[2] - lip_top) * KS, 3)],
                      note="Body and Puff2..Puff15 (Puff13-15 are the lips over the hollow's bottom) each carry a Joint at "
                           "their centre: the swipe moves them out from the cloud's middle and fades them. Core is a glow "
                           "piece lining the back of the hollow: colour it with the pet's rarity (dim at rest, Neon bright "
                           "under the hover). Socket: the pet's feet in the hollow; window: its opening in studs (width, "
                           "height, height seen over the lips).")
    K.report(data)
    if "norender" not in argv:
        render()


if __name__ == "__main__":
    main()
