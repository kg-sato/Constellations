"""hub_shops: the Wing Shop and Daily Gift lobby stations as mimetic stud props. Headless Blender 4.3 only.

  "<blender.exe>" -b --factory-startup -P tools/art/hub_shops.py -- [HubWingStand|HubGiftStand] [views]

Library and contract: hub_stations.py (H.prop, H.M, H.main; front = Blender -Y, 1 m = 1 stud, Blender (x, y, z) ->
Roblox (-x, z, y)). Writes assets/models/HubProps/<Name>.glb, merges assets/models/HubProps/hub_shops.json, and with
"views" renders qa/hub_props/<Name>_views.png. The owner rejected the awning stalls as top heavy, so each station is
shaped like what it sells and keeps its mass low and wide: a pair of mantling wings, a winged present on a cloud.
Both stand on one stage deck: origin = deck front centre on the floor, deck y -1.5..9.5, player tier top z 0.70.
No sign boards: the game floats the title above each station.
After it, always the soft light (without it the stands are flat, as three of them were from 2026-12-29 on):
  "<blender.exe>" -b --factory-startup -P tools/art/relight.py -- assets/models/HubProps/<Name>.glb grow=1.45  (the Sky Tree, all small blocks: 1.15; with less the gift's large sides go dark)
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hub_stations as H  # noqa: E402
from hub_stations import M, S, Vector  # noqa: E402

H.JSON_NAME = "hub_shops.json"
H.PAL.update({"sky": (125, 200, 255), "deep": (50, 95, 215), "cloud": (246, 249, 255), "cloudD": (196, 220, 255), "pinkB": (255, 150, 200),
              "pinkD": (232, 84, 160), "rug": (240, 100, 170), "mint": (120, 228, 188), "sun": (255, 222, 96), "blush": (255, 214, 240), "tagF": (150, 112, 240)})
OCT = 1 / math.cos(math.pi / 8)  # octagon across-flats -> circumradius
TIER = 0.70  # top of the player tier on both decks


# ------------------------------------------------------------------------------------------------ shared pieces

def outline(hw, y0, y1, c):
    """deck footprint with chamfered front corners"""
    return [(-hw + c, y0), (hw - c, y0), (hw, y0 + c), (hw, y1), (-hw, y1), (-hw, y0 + c)]


def deck(p, hw, rug, ry1, y1=9.5):
    """stage deck: gold base, stone lower step (top 0.35), white player tier (top 0.70), 4-wide rug toward the hero;
    y1 = the deck's back edge (the Sky Tree's footprint is 0.5 shallower than the other stands')"""
    p.m.prism(outline(hw, -1.5, y1, 1.4), 0.32, at=(0, 0, 0.06), pal="gold", axis="z", bev=0.08)  # -0.10..0.22
    p.m.prism(outline(hw - 0.12, -1.38, y1 - 0.12, 1.3), 0.25, at=(0, 0, 0.225), pal="stone", axis="z", bev=0.08)
    p.m.prism(outline(hw - 0.7, -0.8, y1 - 0.55, 1.0), 0.42, at=(0, 0, TIER - 0.21), pal="white", axis="z", bev=0.1)
    p.B((-2.0, -0.62, 0.64), (2.0, ry1, 0.745), rug, bev=0.0)
    p.B((-2.26, -0.72, 0.63), (2.26, -0.55, 0.775), "gold", bev=0.0, uvflat=True)
    for s in p.sides():
        p.B((1.96, -0.6, 0.62), (2.22, ry1 - 0.04, 0.765), "gold", bev=0.0, uvflat=True)


def feather_pts(L, w):
    """feather outline along +u from the root: full width, then two voxel steps to the tip"""
    s, h = min(0.42 * w, 0.22 * L), w / 2
    return [(0, -h), (L - 2 * s, -h), (L - 2 * s, -0.62 * h), (L - s, -0.62 * h), (L - s, -0.26 * h), (L, -0.26 * h),
            (L, 0.26 * h), (L - s, 0.26 * h), (L - s, 0.62 * h), (L - 2 * s, 0.62 * h), (L - 2 * s, h), (0, h)]


def feather(part, root, ang, L, w, t, pal, y, roll=0.0, yaw=0.0):
    """one feather with a stepped (voxel) tip, from root (x, z) at depth y, pointing `ang` degrees up from +x"""
    part.prism(feather_pts(L, w), t, at=(root[0], y, root[1]), rot=(roll, -ang, yaw), pal=pal, axis="y")


def loop(part, n, a, b, thick, depth, pal):
    """closed elliptical band (a bow loop) in the x-z plane of the current frame, n bevelled segments"""
    for i in range(n):
        t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        p0 = Vector((a * math.cos(t0), 0, b * math.sin(t0)))
        p1 = Vector((a * math.cos(t1), 0, b * math.sin(t1)))
        d = p1 - p0
        part.blk((d.length * 1.15, depth + 0.05 * (i % 2), thick), tuple((p0 + p1) / 2),
                 rot=(0, math.degrees(math.atan2(-d.z, d.x)), 0), pal=pal, bev=0.08)


def present(p, x, y, z0, sx, sy, sz, body, rib, yaw=0.0, bow=True):
    """small toy present standing at (x, y) with its base at z0: ribbon cross and a two-loop mini bow"""
    with p.pet.at((x, y, z0), (0, 0, yaw)):
        p.B((-sx / 2, -sy / 2, 0), (sx / 2, sy / 2, sz), body, bev=0.08)
        p.B((-0.16, -sy / 2 - 0.05, 0.02), (0.16, sy / 2 + 0.05, sz + 0.05), rib, bev=0.0)
        p.B((-sx / 2 - 0.05, -0.16, 0.03), (sx / 2 + 0.05, 0.16, sz + 0.06), rib, bev=0.0)
        if bow:
            for s in p.sides():
                p.m.blk((0.42, 0.3, 0.26), at=(0.3, 0, sz + 0.16), rot=(0, -28, 0), pal=rib)


def puff(p, x, y, r, top, bot):
    """rounded cloud blob: flared foot, 12-sided drum, domed top"""
    h = top - bot
    p.m.cyl(r * 0.8, 0.3 * h, at=(x, y, bot + 0.15 * h), pal="cloudD", sides=12, r2=r, bev=0.1)  # blue-shaded foot
    p.m.cyl(r, 0.45 * h, at=(x, y, bot + 0.475 * h), pal="cloud", sides=12, bev=0.12)
    p.m.cyl(r, 0.36 * h, at=(x, y, top - 0.18 * h), pal="cloud", sides=12, r2=r * 0.62, bev=0.12)


WING = [(0.06, -0.24), (0.06, 0.26), (0.34, 0.42), (0.98, 0.50), (0.94, 0.30), (0.78, 0.27), (0.80, 0.08), (0.60, 0.05), (0.60, -0.12), (0.36, -0.14)]


def wing_mark(p, part, k, pal, deep=0.08, axis="y", y=0.0):
    """the little picture of the shop's cards, notes and screens: a pair of wings, 2 k wide, lying in the frame's x-z plane (axis z: in its x-y plane)"""
    for s in p.sides():
        part.prism([(u * k, v * k) for u, v in WING], deep, at=(0, y, 0) if axis == "y" else (0, 0, y), pal=pal, axis=axis, uvflat=True)


def arrow(part, at, k, pal, deep=0.09):
    """a fat arrow on the floor that points into the stand: go here"""
    part.prism([(-0.36 * k, -k), (0.36 * k, -k), (0.36 * k, 0.05 * k), (0.86 * k, 0.05 * k), (0, k), (-0.86 * k, 0.05 * k), (-0.36 * k, 0.05 * k)], deep, at=at, pal=pal, axis="z", uvflat=True)


def verts(*parts):
    return [v for q in parts for v in q.verts]


# ------------------------------------------------------------------------------------------------ 1. wing roost

EDGE = ((1.3, 9.0), (2.8, 7.75), (6.5, 6.9), (8.55, 5.1))  # cubic Bezier of the gold leading edge (x, z), +x wing


def bez(t):
    a, b, c, d = (Vector((x, 0, z)) for x, z in EDGE)
    u = 1 - t
    return a * u ** 3 + b * 3 * u * u * t + c * 3 * u * t * t + d * t ** 3


def tangent(t):
    d = bez(min(1, t + 0.01)) - bez(max(0, t - 0.01))
    return d.normalized()


def wrap(x):
    """the outer wing (x > 7.4, clear of the for-sale zone) curls forward around the plinths: (dy, yaw degrees)"""
    s = max(0.0, min(1.0, (x - 7.4) / 2.6))
    return -2.0 * s * s, math.degrees(math.atan(-4.0 * s / 2.6))


def wing(p):
    """+x wing, mantling: gold leading edge from the crest arching out and down, three rows of hanging feathers
    (white coverts in front, sky secondaries, deep-blue primaries behind) that grow long toward the tip so the middle
    stays an open arch; the outer end curls forward and its primaries rest on the deck near x 10"""
    n = 10
    Q = [bez(i / n) for i in range(n + 1)]
    Q = [Vector((q.x, 8.1 + wrap(q.x)[0], q.z)) for q in Q]
    for i in range(n):
        d = Q[i + 1] - Q[i]
        h = math.hypot(d.x, d.y)
        p.m.blk((d.length * 1.12, 0.95 + 0.06 * (i % 2), 0.42), tuple((Q[i] + Q[i + 1]) / 2),
                rot=(0, math.degrees(math.atan2(-d.z, h)), math.degrees(math.atan2(d.y, d.x))), pal="gold", bev=0.1)
    p.m.cyl(0.4, 1.1, at=tuple(Q[-1]), rot=(90, 0, wrap(Q[-1].x)[1]), pal="gold", sides=8, bev=0.08)  # wrist
    p.m.cyl(0.6, 1.0, at=(1.75, 8.1, 8.55), rot=(90, 0, 0), pal="white", sides=8, bev=0.1)  # shoulder puff
    # rows: (pal, count, length at the shoulder, extra length at the tip, width, thickness, depth y, roll)
    rows = (("deep", 11, 2.6, 3.4, 1.1, 0.45, 8.85, 14.0),
            ("sky", 12, 1.85, 2.5, 1.0, 0.42, 8.36, 16.0),
            ("white", 13, 1.1, 2.0, 0.9, 0.4, 7.88, 18.0))
    for r, (pal, cnt, L0, dL, w, t, y0, roll) in enumerate(rows):
        for i in range(cnt):
            tt = 0.03 + 0.97 * i / (cnt - 1)
            e, tg = bez(tt), tangent(tt)
            root = e + Vector((tg.z, 0, -tg.x)) * (0.08 + 0.05 * r)  # just inside the edge, under the gold
            ang = -98 + 33 * tt + 1.5 * r  # fans out toward the tip; rows never share a root plane
            reach = (root.z - 0.66) / math.sin(math.radians(-ang))  # tip on the deck tier (sunk 0.04)
            L = min(L0 + dL * tt ** 1.3, reach)
            if tt > (0.85 if pal == "deep" else 0.9 if pal == "sky" else 2):  # the outer foot rests on the deck
                L = reach
            dy, yaw = wrap(root.x)
            feather(p.m, (root.x, root.z), ang, L, w, t, pal, y0 + dy + 0.04 * (i % 3), roll=roll, yaw=yaw)


def plinth(p, x, y):
    """octagonal stud display plinth, gold cap top at z 2.30 exactly (a wing for sale floats 3 studs above it)"""
    p.m.cyl(1.55 * OCT, 0.3, at=(x, y, 0.78), pal="gold", sides=8, bev=0.08)  # 0.63..0.93
    p.m.cyl(1.2 * OCT, 1.2, at=(x, y, 1.48), pal="white", sides=8, bev=0.08)  # 0.88..2.08
    p.m.cyl(1.27 * OCT, 0.3, at=(x, y, 1.35), pal="sky", sides=8, bev=0.06)
    p.g.cyl(1.23 * OCT, 0.12, at=(x, y, 1.86), sides=8, pal="white")
    p.m.cyl(1.35 * OCT, 0.3, at=(x, y, 2.15), pal="gold", sides=8, bev=0.06)  # 2.00..2.30


def crate(p, x, y, z0, k=1.0, pal="sky", band="white", yaw=0.0):
    with p.pet.at((x, y, z0), (0, 0, yaw)):
        p.B((-0.5 * k, -0.5 * k, 0), (0.5 * k, 0.5 * k, k), pal, bev=0.08)
        p.B((-0.53 * k, -0.53 * k, 0.4 * k), (0.53 * k, 0.53 * k, 0.6 * k), band, bev=0.0, uvflat=True)


def end_counter(p):
    """+x front counter: deep-blue kick, white body with sky panels, gold trim, till, bundle and price tags"""
    p.B((8.35, 0.95, 0.3), (10.65, 4.05, 1.0), "deep", bev=0.08)
    p.B((8.2, 0.8, 0.95), (10.8, 4.2, 1.85), "white", bev=0.12)
    p.B((8.55, 0.74, 1.08), (10.45, 0.84, 1.66), "sky", bev=0.0)
    p.B((10.76, 1.15, 1.08), (10.86, 3.85, 1.66), "sky", bev=0.0)
    p.B((8.14, 1.15, 1.08), (8.24, 3.85, 1.66), "sky", bev=0.0)
    p.B((8.15, 0.75, 1.73), (10.85, 4.25, 1.83), "gold", bev=0.0, uvflat=True)
    p.B((8.1, 0.7, 1.8), (10.9, 4.3, 2.1), "white", bev=0.1)
    # gold till with a tilted display and three keys
    p.B((9.3, 2.7, 2.03), (10.4, 3.7, 2.6), "gold", bev=0.08)
    p.m.blk((1.06, 0.1, 0.72), at=(9.85, 2.95, 2.9), rot=(-20, 0, 0), pal="deep")
    p.g.blk((0.88, 0.14, 0.54), at=(9.85, 2.95, 2.9), rot=(-20, 0, 0), pal="white")
    with p.pet.at((9.85, 2.95, 2.9), (-20, 0, 0)):  # the wings he looks at, on the screen
        wing_mark(p, p.m, 0.38, "deep", 0.05, y=-0.085)
    for k in range(3):
        p.m.blk((0.2, 0.2, 0.1), at=(9.55 + 0.3 * k, 3.35, 2.6), pal="white")
    H.bundle(p, 8.85, 3.45, 2.05, cols=("white", "sky", "deep"))
    # price tags: two tent cards on the top, one hanging on the front
    for x, pal, ink in ((8.85, "white", "deep"), (10.0, "deep", "sun")):
        p.m.prism([(-0.32, 0), (0.32, 0), (0, 0.72)], 0.98, at=(x, 1.35, 2.06), pal=pal, axis="x")
        with p.pet.at((x, 1.35 - 0.16, 2.06 + 0.35), (-math.degrees(math.atan2(0.32, 0.72)), 0, 0)):
            wing_mark(p, p.m, 0.38, ink, 0.07, y=-0.02)
    with p.pet.at((9.95, 0.70, 1.33), (0, 7, 0)):
        p.m.blk((0.98, 0.07, 0.66), pal="white")
        p.m.cyl(0.09, 0.08, at=(0, -0.05, 0.24), rot=(90, 0, 0), pal="gold", sides=6)
        wing_mark(p, p.m, 0.36, "deep", 0.05, y=-0.05)


@H.prop(12000, (22, 10.6, 11), 0.0, (80, 235, 255),
        zones=[((-7.6, 3.9, 2.35), (7.6, 7.1, 8.4)), ((-7.5, -1.5, 0.8), (7.5, 3.6, 9.0))],
        yfront=-1.5, back=True, extra=("WingL", "WingR"), human=(0, 0.5, 0.7))
def HubWingStand():
    p = M("HubWingStand", extra=("WingL", "WingR"))
    deck(p, 11.0, "deep", 4.0)
    # three display plinths
    plinth(p, 0.0, 5.5)
    for s in p.sides():
        plinth(p, 5.5, 5.5)
    # hero: crest keystone with gem, a lamp pendant under it, and the two mantling wings
    ks = [(-1.25, 8.6), (1.25, 8.6), (1.85, 9.9), (1.4, 10.4), (-1.4, 10.4), (-1.85, 9.9)]
    p.m.prism(ks, 1.3, at=(0, 8.1, 0), pal="gold", axis="y", bev=0.12)
    p.m.prism([(-0.85, 8.85), (0.85, 8.85), (1.3, 9.85), (1.0, 10.15), (-1.0, 10.15), (-1.3, 9.85)], 1.42,
              at=(0, 8.1, 0), pal="white", axis="y", bev=0.08)
    H.gem(p.g, (0, 7.36, 9.5), 0.3, 0.3)
    for y in (7.38, 8.82):  # the shop's sign: a pair of golden wings on either side of the gem
        with p.pet.at((0, y, 9.5)):
            wing_mark(p, p.m, 1.0, "gold", 0.16)
    p.m.prism([(-0.7, 8.7), (0.7, 8.7), (0.45, 7.6), (0, 7.2), (-0.45, 7.6)], 0.7, at=(0, 8.1, 0), pal="gold",
              axis="y", bev=0.08)
    H.gem(p.g, (0, 7.72, 8.0), 0.3, 0.2)
    p.m.cyl(0.34, 0.2, at=(0, 8.1, 7.12), pal="gold", sides=8)  # lantern hanging from the pendant
    p.g.cyl(0.3, 0.6, at=(0, 8.1, 6.75), pal="white", sides=8)
    p.m.cyl(0.32, 0.12, at=(0, 8.1, 6.44), pal="gold", sides=8)
    for s in p.sides():  # Day 20: each mantling wing its own object, so it breathes in game (HubAmbience)
        m0, p.m = p.m, p.x["WingR" if s > 0 else "WingL"]
        wing(p)
        p.m = m0
    # floor inlays: a white arrow on the rug, blue ones before the side plinths (the pale feathers there read as nothing)
    arrow(p.m, (0, 1.0, 0.755), 1.15, "white")
    for s in p.sides():
        arrow(p.m, (5.5, 1.1, 0.70), 1.15, "shop")
        arrow(p.m, (5.5, 1.1, 0.69), 1.38, "deep")
    # back counter closing the foot of the arch: crates and feather bundles on it
    p.B((-6.75, 7.3, 0.62), (6.75, 8.45, 0.98), "deep", bev=0.08)
    p.B((-6.9, 7.15, 0.93), (6.9, 8.6, 1.75), "white", bev=0.12)
    p.B((-1.9, 7.09, 1.08), (1.9, 7.19, 1.6), "sky", bev=0.0)
    p.B((-7.0, 7.05, 1.64), (7.0, 8.7, 1.74), "gold", bev=0.0, uvflat=True)
    p.B((-7.05, 7.0, 1.7), (7.05, 8.75, 2.0), "white", bev=0.1)
    for s in p.sides():
        p.B((2.3, 7.09, 1.08), (6.4, 7.19, 1.6), "sky", bev=0.0)
        crate(p, 4.5, 7.9, 1.95)
        crate(p, 3.3, 7.95, 1.96, k=0.8, pal="white", band="sky", yaw=-12)
        crate(p, 4.5, 7.9, 2.88, k=0.7, pal="deep", band="white", yaw=20)
        H.bundle(p, 2.1, 7.8, 2.0, cols=("white", "sky", "deep"))
        end_counter(p)
    hi = max((abs(v.x) for v in verts(p.m, p.g, p.x["WingL"], p.x["WingR"]) if v.z > 8.0), default=0)
    print("SHAPE HubWingStand max |x| above z 8 = %.2f (rule <= 4)" % hi)
    assert hi <= 4.0, hi
    return p


# ------------------------------------------------------------------------------------------------ 2. sky gift

LID_AT, LID_ROT = (0, 8.4, 6.85), (-12, 0, 0)  # lid hinge line (back bottom edge) and its forward-opening tilt


def lid(p):
    """the bobbing lid (its own object): pink with gold ribbon cross, white stripes and a big gold bow"""
    L = p.x["Lid"]
    with p.pet.at(LID_AT, LID_ROT):
        p.B((-4.2, -7.2, 0.0), (4.2, 0.0, 1.3), "pinkB", bev=0.15, part=L)
        p.B((-0.55, -7.32, 0.06), (0.55, 0.12, 1.42), "gold", bev=0.06, part=L)
        p.B((-4.32, -4.15, 0.08), (4.32, -3.05, 1.44), "gold", bev=0.06, part=L)
        p.B((-0.6, -4.12, 1.35), (0.6, -3.08, 2.2), "gold", bev=0.1, part=L)  # knot
        for s in p.sides():
            for x in (1.45, 2.45, 3.45):
                p.B((x - 0.2, -7.25, 0.25), (x + 0.2, -7.15, 1.05), "white", bev=0.0, part=L)
                p.B((x - 0.2, -0.05, 0.25), (x + 0.2, 0.05, 1.05), "white", bev=0.0, part=L)
            for y in (-6.3, -5.2, -2.0, -0.95):
                p.B((4.15, y - 0.2, 0.25), (4.25, y + 0.2, 1.05), "white", bev=0.0, part=L)
            with p.pet.at((1.35, -3.6, 1.85), (0, -15, 0)):
                loop(L, 10, 1.05, 0.6, 0.44, 0.8, "gold")
            L.prism([(-0.3, 0), (0.3, 0), (0.32, -1.9), (0, -1.6), (-0.28, -1.9)], 0.22, at=(0.3, -3.9, 1.36),
                    rot=(0, 0, 25), pal="gold", axis="z")
    return L


@H.prop(12000, (19, 10.6, 11), 0.0, (255, 214, 110), zones=[((-7.5, -1.5, 0.8), (7.5, 1.0, 9.0))],
        yfront=-1.5, back=True, extra=("Lid", "WingL", "WingR"), human=(0, -0.3, 0.7))
def HubGiftStand():
    p = M("HubGiftStand", extra=("Lid", "WingL", "WingR"))
    deck(p, 9.5, "rug", 1.6)
    # cloud cushion, wider than the box
    for x, y, r, top, bot in ((-3.3, 3.75, 2.55, 1.76, 0.615), (3.4, 3.8, 2.6, 1.88, 0.625),
                              (0.0, 2.6, 1.55, 1.66, 0.655), (-3.0, 6.7, 2.2, 1.93, 0.605),
                              (3.1, 6.75, 2.15, 1.82, 0.648)):
        puff(p, x, y, r, top, bot)
    puff(p, -6.7, 7.6, 1.3, 1.3, 0.612)  # small cloud lumps in the back corners of the deck
    puff(p, 6.8, 7.5, 1.25, 1.24, 0.632)
    # the present: pink body, gold ribbon cross (proud 0.12), white stripe panels, stud corner posts
    p.B((-3.8, 1.6, 1.6), (3.8, 8.0, 6.45), "pinkB", bev=0.15)
    p.B((-0.55, 1.48, 1.62), (0.55, 8.12, 6.57), "gold", bev=0.06)
    p.B((-3.92, 4.25, 1.64), (3.92, 5.35, 6.59), "gold", bev=0.06)
    p.B((-3.9, 1.5, 3.55), (3.9, 8.1, 4.45), "gold", bev=0.06)
    for y in (1.42, 8.18):  # star gems on the ribbon crosses
        p.g.prism(S.star_pts(5, 0.55, 0.24), 0.14, at=(0, y, 4.0), axis="y", pal="white")
    for s in p.sides():
        for x in (1.25, 2.15, 3.05):
            for z0, z1 in ((1.95, 3.35), (4.65, 6.1)):
                p.B((x - 0.21, 1.55, z0), (x + 0.21, 1.63, z1), "white", bev=0.0)
                p.B((x - 0.21, 7.97, z0), (x + 0.21, 8.05, z1), "white", bev=0.0)
        for y in (2.5, 3.4, 6.2, 7.1):
            for z0, z1 in ((1.95, 3.35), (4.65, 6.1)):
                p.B((3.77, y - 0.21, z0), (3.85, y + 0.21, z1), "white", bev=0.0)
        for y in (1.6, 8.0):
            p.B((3.5, y - 0.3, 1.55), (4.1, y + 0.3, 6.5), "pinkD", bev=0.08)
            p.m.cyl(0.2, 0.14, at=(3.8, y, 6.53), pal="gold", sides=8)
        p.g.prism(S.star_pts(5, 0.42, 0.18), 0.16, at=(3.8, 1.6, 6.95), axis="y", pal="white")  # star gems on the front posts
        # stubby side wing: shoulder puff and three white feathers swept back (Day 20: its own object, it flutters)
        w = p.x["WingR" if s > 0 else "WingL"]
        w.cyl(0.6, 0.6, at=(3.95, 6.2, 5.0), rot=(0, 90, 0), pal="pinkD", sides=8, bev=0.1)
        # three layers: long lilac feathers behind, pink-white ones over them, short white ones in front (they were three flat white boards)
        for row, (pal, n, L0, w_, a0, da, y0) in enumerate((("lilac", 5, 3.35, 0.92, 74, 19, 6.42), ("blush", 4, 2.55, 0.86, 68, 20, 6.02), ("white", 4, 1.7, 0.78, 62, 21, 5.62))):
            for i in range(n):
                feather(w, (3.9, 5.0), a0 - da * i, L0 * (1 - 0.09 * i), w_, 0.3, pal, y0 + 0.05 * i, yaw=18, roll=-4)
    # 2026-12-29 (owner: "make small details ... higher quality"): the light under the lid was a bare slab as high as the gap. Now it lies just
    # over the rim, and what is in the present looks out of it: stars, coins and small presents (Flight/HubAmbience lets rays of light rise)
    # (its flat yellow top was all one saw: since 2026-12-30 a hill of gold lies in it, coins and stars all over it, the light is what HubAmbience lets rise out of it)
    p.g.prism([(2.0, 6.36), (7.6, 6.36), (7.6, 6.5), (2.0, 6.5)], 6.6, axis="x", pal="white")
    p.B((-3.58, 1.82, 6.31), (3.58, 7.78, 6.55), "goldD", bev=0.08, uvflat=True)
    for r, z0, z1, pal in ((3.0, 6.33, 6.66, "goldD"), (2.3, 6.53, 6.86, "sun"), (1.4, 6.8, 7.06, "gold")):
        p.m.cyl(r, z1 - z0, at=(0, 4.7, (z0 + z1) / 2), pal=pal, sides=10, r2=r * 0.86)
    for i in range(30):  # coins, laid over the hill in a spiral, every one tilted its own way
        t, u = 2.4 * i, (i + 0.5) / 30
        r = 3.05 * u ** 0.55
        x, y, z = r * 1.02 * math.cos(t), 4.6 + 0.82 * r * math.sin(t), 7.13 - 0.16 * r - 0.012 * r * r
        with p.pet.at((x, y, z), ((38 if y < 4.6 else -22) + 12 * math.sin(3.1 * i), 14 * math.cos(2.3 * i), 0)):
            p.m.cyl(0.40, 0.12, pal=("gold", "sun", "gold", "goldD")[i % 4], sides=9)
            if i % 3 == 0 and y < 4.6:
                p.m.prism(S.star_pts(5, 0.2, 0.09), 0.06, at=(0, 0, 0.08), pal="goldD", axis="z", uvflat=True)
    for i, (x, y) in enumerate(((-3.1, 2.3), (-2.5, 2.05), (3.05, 2.25), (2.35, 2.0), (-3.15, 3.2), (3.15, 3.3), (-3.1, 6.6), (3.1, 6.5), (-2.6, 7.3), (2.6, 7.3), (0.9, 2.0), (-1.0, 2.0), (-3.2, 5.4), (3.2, 5.5))):  # and into the corners
        with p.pet.at((x, y, 6.63 + 0.021 * (i % 4)), (10 * math.sin(2.1 * i), 12 * math.cos(1.7 * i), 0)):
            p.m.cyl(0.42, 0.13, pal=("sun", "gold")[i % 2], sides=9)
    for x, y, z, r, yaw, tilt in ((-2.3, 2.4, 6.98, 0.55, 18, 14), (0.35, 2.3, 7.12, 0.64, -10, -8), (2.5, 2.5, 6.95, 0.52, -24, 12), (-0.95, 3.1, 7.3, 0.44, 24, 4), (1.55, 3.2, 7.28, 0.4, -30, 10)):
        with p.pet.at((x, y, z), (tilt, yaw, yaw)):
            p.m.prism(S.star_pts(5, r, r * 0.45), 0.24, at=(0, 0, 0), pal="sun", axis="y", bev=0.04)
            p.m.prism(S.star_pts(5, r * 0.62, r * 0.28), 0.30, at=(0, 0, 0), pal="gold", axis="y")
    for x, y, z, yaw, pal, rib in ((-1.55, 3.7, 6.44, 24, "mint", "white"), (0.55, 3.75, 6.75, -16, "lilac", "sun"), (-2.75, 4.6, 6.26, -30, "sky", "white"), (2.6, 4.4, 6.27, 20, "rug", "white")):
        present(p, x, y, z, 0.95, 0.95, 0.72, pal, rib, yaw=yaw, bow=False)
    lid(p)
    # deck clutter, all under z 3.2: a pyramid of three presents left, two presents and a gold star right
    n0 = len(p.m.verts)
    present(p, -8.05, 2.7, 0.63, 1.4, 1.4, 1.45, "mint", "pinkD", bow=False)
    present(p, -6.5, 2.9, 0.64, 1.4, 1.4, 1.3, "lilac", "white", bow=False)
    present(p, -7.3, 2.8, 1.9, 1.1, 1.1, 0.85, "sun", "pinkD", yaw=12)
    present(p, 6.9, 2.6, 0.63, 1.7, 1.5, 1.3, "lilac", "white", yaw=-10)
    present(p, 7.7, 4.3, 0.64, 1.3, 1.3, 1.8, "mint", "pinkD", yaw=20)
    p.m.prism(S.star_pts(5, 0.95, 0.42), 0.4, at=(8.0, 1.75, TIER + 0.95 * 0.809 - 0.06), pal="gold", axis="y")
    # gift tag leaning back on the cushion: gold rim, eyelet, on its lilac face a big star with a small moon beside it
    with p.pet.at((4.75, 1.36, 0.62), (-18, 0, -10)):
        tag = [(-0.8, 0), (0.8, 0), (0.8, 1.7), (0.35, 2.25), (-0.35, 2.25), (-0.8, 1.7)]
        p.m.prism(tag, 0.3, at=(0, 0, 0), pal="white", axis="y", bev=0.06)
        p.m.prism([(u * 1.09, v * 1.06 - 0.05) for u, v in tag], 0.2, at=(0, 0, 0), pal="gold", axis="y")
        p.m.ring(0.13, 0.26, 0.36, at=(0, 0, 1.85), rot=(90, 0, 0), pal="gold", sides=8)
        p.m.prism([(u * 0.86, 0.1 + v * 0.7) for u, v in tag], 0.06, at=(0, -0.158, 0), pal="tagF", axis="y", uvflat=True)
        p.m.prism(S.star_pts(5, 0.58, 0.27), 0.15, at=(-0.06, -0.21, 0.82), pal="sun", axis="y")
        moon = [(0.26 * math.cos(math.radians(a)), 0.26 * math.sin(math.radians(a))) for a in range(94, 351, 32)] + [(0.10 + 0.2 * math.cos(math.radians(a)), 0.09 + 0.2 * math.sin(math.radians(a))) for a in range(295, 140, -36)]
        p.m.prism(moon, 0.1, at=(0.42, -0.222, 1.42), pal="white", axis="y", uvflat=True)
    # self-checks: low clutter, and no body / glow vertex reaches the lid (the game bobs it)
    top = max(v.z for v in p.m.verts[n0:])
    print("SHAPE HubGiftStand deck clutter top z = %.2f (rule < 3.2)" % top)
    assert top < 3.2, top
    W = (S.T(LID_AT) @ S.R(LID_ROT)).inverted()
    gap = min((-(W @ v).z for v in verts(p.m, p.g) if abs((W @ v).x) < 4.45 and -7.45 < (W @ v).y < 0.25),
              default=9.0)
    lv = p.x["Lid"].verts
    lo = [min(v[a] for v in lv) for a in range(3)]
    hi_ = [max(v[a] for v in lv) for a in range(3)]
    print("SHAPE HubGiftStand lid clearance over body/glow = %.3f; Lid bbox %s..%s centre %s" % (
        gap, [round(c, 3) for c in lo], [round(c, 3) for c in hi_], [round((a + b) / 2, 3) for a, b in zip(lo, hi_)]))
    assert gap > 0.15, gap
    return p


# ------------------------------------------------------------------------------------------------ 3. sky tree
# Day 23 (owner: "Make another hut similar to the wing upgrades thats basically a skill tree to upgrade there"): the
# Sky Tree, a feathered world tree on the same stage deck, where every upgrade ladder is bought. It is the skill tree
# itself: five boughs, one per ShopConfig ladder and in the Sky Tree screen's order seen from the front, left to right.
# Since 2026-12-30 it is the tree of that screen (tools/art/tree_wood.py): thick bark in two browns, boughs that curl at their
# ends, soft blocks of leaves with blossoms along them in the screen's five colours (Space teal, Income green | Training blue |
# Luck violet, Bag pink); before, flat feather fans stood behind plain domes. A green vine with lit buds winds up the trunk from
# the hand rune to the crown. Mass low and wide: eight roots flare over the deck and the
# canopy narrows upward (self-check). The side boughs are the objects WingL / WingR, so HubAmbience sways them.

H.PAL.update({"bark": (190, 122, 78), "barkM": (160, 98, 62), "barkD": (132, 78, 52), "pen": (92, 222, 112), "wingC": (88, 210, 255),
              "pet": (190, 120, 255), "vine": (92, 176, 70),
              # the leaves of the five boughs: the shade below, the colour, the light on top
              "penD": (52, 140, 60), "penM": (92, 190, 74), "penL": (150, 226, 96), "spaceD": (28, 132, 138), "spaceM": (56, 184, 180), "spaceL": (130, 232, 214),
              "wingCD": (44, 110, 214), "wingCM": (84, 158, 246), "wingCL": (150, 208, 255), "petD": (112, 66, 196), "petM": (156, 104, 236), "petL": (206, 168, 255),
              "bagD": (206, 74, 140), "bagM": (246, 122, 178), "bagL": (255, 182, 216)})
TY = 5.6  # the trunk's centre line (y); the deck runs y -1.5..9.0
TRUNK = ((0.62, 1.8, 0.0), (2.2, 1.48, 0.1), (4.0, 1.3, 0.18), (5.8, 1.14, 0.1), (7.6, 1.0, -0.04), (9.6, 0.82, -0.1))
# the boughs in x-z (and how far they come forward) at the trunk's depth; the side ones for +x, mirrored for the left. Cine/TreeFilm's light runs out along
# the low one: (0.6, 5.4), (3.1, 6.45), (5.3, 7.25). leaves = (place along the bough, 0 to 1, up from it, forward, size)
LOW = ((0.5, 5.2), (1.8, 5.75, -.2), (3.3, 6.4, -.4), (5.1, 6.9, -.4), (6.3, 7.5, -.2), (6.4, 8.4), (5.5, 8.7))
HIGH = {1: ((0.35, 7.2), (1.3, 8.4, -.1), (2.6, 9.5, -.3), (3.7, 10.7, -.2), (3.9, 12.0), (3.0, 12.7)), -1: ((0.35, 7.2), (1.2, 8.7, -.1), (2.2, 10.2, -.3), (3.5, 10.9, -.3), (4.6, 10.3, -.2), (4.5, 9.3))}
CROWN = ((0.0, 9.0), (-0.45, 10.3, -.2), (0.25, 11.6, -.3), (0.1, 12.6, -.2), (-0.75, 13.0))
LOW_LEAVES = ((.42, .5, .2, .82), (.58, -.45, -.5, .66), (.70, .75, .1, .98), (.86, .15, -.45, .94), (1.0, .3, .1, .92))
HIGH_LEAVES = ((.34, .35, .3, .66), (.50, .7, -.1, .86), (.66, -.1, -.55, .82), (.82, .6, .1, 1.0), (1.0, .1, -.1, .98))
CROWN_LEAVES = ((.42, 0, .55, .80), (.60, .2, -.6, .94), (.80, .25, .25, 1.12), (1.0, .2, -.1, 1.0))


def limb(part, pts, r0, r1, y, n=7):
    """a bough: a soft line through pts (x, z[, dy]) as thick blocks of bark, r0 thick where it begins and r1 at its tip, light and dark in turn"""
    P = [Vector((q[0], y + (q[2] if len(q) > 2 else 0), q[1])) for q in pts]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    way = []
    for i in range(1, len(P) - 2):  # Catmull-Rom
        a, b, c, d = P[i - 1:i + 3]
        way += [.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3) for u in (k / n for k in range(n))]
    way.append(P[-2])
    step = max(1, round(len(way) / 11))
    way = way[::step] + ([way[-1]] if (len(way) - 1) % step else [])
    for i, (a, b) in enumerate(zip(way, way[1:])):
        v, u = b - a, (i + .5) / (len(way) - 1)
        r = r0 + (r1 - r0) * u
        part.blk((v.length + .55 * r, 1.0 * r, r * (1.06 if i % 2 else 1)), tuple((a + b) / 2), rot=(9 * math.sin(2.1 * i), math.degrees(math.atan2(-v.z, math.hypot(v.x, v.y))), math.degrees(math.atan2(v.y, v.x))),
                 pal="barkM" if i % 2 else "bark", bev=.16 * r)
    return way


def leaves(part, spots, pals, blossom, seed):
    """leaf clumps of soft blocks round the spots (x, y, z, r): a dark one below, the group's colour on it, a light one on top, turned a little against each
    other, and small blossoms on their fronts"""
    dark, main, light = pals
    for k, (x, y, z, r) in enumerate(spots):
        h = lambda q: math.sin(12.9 * (k + 1) + 7.7 * q + seed) % 1.0  # noqa: E731, B023
        for q, (dx, dy, dz, s, pal) in enumerate(((0, 0, 0, 1.0, main), (-.62, -.10, -.34, .74, dark), (.60, .14, -.22, .70, main), (.10, -.06, .50, .70, light), (.18, -.52, -.14, .62, light if k % 2 else main))):
            w = 1.5 * r * s
            part.blk((w, w * (.92 + .16 * h(q)), w * .80), (x + dx * r * (1 if k % 2 else -1), y + dy * r, z + dz * r), rot=(16 * h(q) - 8, 14 * h(q + 5) - 7, 50 * h(q + 9) - 25), pal=pal, bev=.2 * w)
        for q in range(3):  # petals would not be seen: small cubes
            a = 2 * math.pi * (h(q + 20) + q / 3)
            part.blk((.26, .3, .26), (x + .46 * r * math.cos(a), y - .74 * r + .021 * (q + 1), z + .1 * r + .36 * r * math.sin(a)), rot=(0, 45 * (q % 2), 0), pal=blossom, bev=0)


def fruit(part, glow, at, pal):
    """fruit lamp hanging under a fan: a stem, a coloured cap, a glowing core, a coloured tip"""
    x, y, z = at
    part.cyl(0.09, 0.55, at=(x, y, z + 0.45), pal="barkD", sides=6)
    part.cyl(0.46, 0.24, at=(x, y, z + 0.1), pal=pal, sides=8, r2=0.3, bev=0.05)
    glow.cyl(0.38, 0.62, at=(x, y, z - 0.32), pal="white", sides=8)
    part.cyl(0.3, 0.2, at=(x, y, z - 0.72), pal=pal, sides=8, r2=0.42, bev=0.04)


def sapling(p, x, y, pal):
    """a little feather sapling in a stud pot at a front corner of the deck"""
    p.m.cyl(0.62, 0.55, at=(x, y, TIER + 0.24), pal="gold", sides=8, r2=0.72, bev=0.06)
    p.m.cyl(0.6, 0.06, at=(x, y, TIER + 0.5), pal="barkD", sides=8)
    p.m.cyl(0.13, 1.1, at=(x, y, TIER + 1.0), pal="bark", sides=6)
    for k, a in enumerate((58, 90, 122)):
        feather(p.m, (x, TIER + 1.4), a, 0.95 + 0.25 * (a == 90), 0.55, 0.22, pal, y - 0.05 + 0.03 * k)


@H.prop(13500, (18, 14.5, 10.5), 0.0, (255, 226, 140), zones=[((-2.0, -1.5, 0.8), (2.0, 3.5, 9.0))],
        yfront=-1.5, back=True, extra=("WingL", "WingR", "WingLGlow", "WingRGlow"), human=(0, 1.6, 0.7))
def HubSkyTree():
    p = M("HubSkyTree", extra=("WingL", "WingR", "WingLGlow", "WingRGlow"))
    deck(p, 9.0, "pen", 3.2, y1=9.0)
    # trunk: octagonal frustums leaning a little, each sunk 0.12 into the one below, every other one turned 22.5
    for i in range(len(TRUNK) - 1):
        (z0, r0, x0), (z1, r1, x1) = TRUNK[i], TRUNK[i + 1]
        z0 -= 0.12 if i else 0.0
        p.m.cyl(r0, z1 - z0, at=((x0 + x1) / 2, TY, (z0 + z1) / 2), pal="barkM" if i % 2 else "bark", sides=8, r2=r1, bev=0.08,
                start=22.5 * (i % 2))
    p.m.cyl(0.7, 0.5, at=(-0.1, TY, 9.75), pal="barkD", sides=8, r2=0.45)  # the cut top under the crown
    # roots flaring over the deck (none in front of the trunk: the walk-up stays clear)
    for a, r in ((-25, 4.3), (2, 5.6), (30, 5.0), (63, 3.3), (117, 3.3), (150, 5.0), (178, 5.6), (205, 4.3)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        # two bent pieces: out of the trunk over a knee, then down into the ground
        k = (0.56 * r * c, TY + 0.56 * r * s, 1.28)
        for (b, e, w0, w1) in (((0.9 * c, TY + 0.9 * s, 2.2), k, 1.05, .82), (k, (r * c, TY + r * s, 0.52), .82, .34)):
            b, e = Vector(b), Vector(e)
            p.m.cyl(w0 * .62, (e - b).length + .3, at=tuple((b + e) / 2), rot=tuple(math.degrees(q) for q in Vector((0, 0, 1)).rotation_difference(e - b).to_euler()), pal="barkM" if a % 2 else "bark", sides=6, r2=w1 * .62)
    # the vine: a green one that winds up from beside the hand rune into the crown, leaves on it, and buds of light (it was a strip of flat white that ended in the air)
    def on_bark(k, out=0.0):
        z = 1.5 + 8.1 * k / 30
        u, (z0, r0, x0), (z1, r1, x1) = next(((z - a[0]) / (b[0] - a[0]), a, b) for a, b in zip(TRUNK, TRUNK[1:]) if a[0] <= z <= b[0])
        r, th = r0 + (r1 - r0) * u + out, math.radians(-38 + 27 * k)
        return Vector((x0 + (x1 - x0) * u + r * math.cos(th), TY + r * math.sin(th), z)), math.degrees(th)
    for k in range(30):
        (a, ta), (b, tb) = on_bark(k), on_bark(k + 1)
        v = b - a
        p.m.blk((v.length * 1.25, .2, .24), tuple((a + b) / 2), rot=(0, math.degrees(math.atan2(-v.z, math.hypot(v.x, v.y))), math.degrees(math.atan2(v.y, v.x))), pal="vine", bev=0)
        if k % 2 and k != 9:
            q, th = on_bark(k + .5, .16)
            with p.pet.at(tuple(q), (0, 0, th + 90)):
                if k % 4 == 1:
                    p.g.blk((.26, .26, .26), (0, 0, .08), rot=(0, 45, 0), pal="white")
                    p.m.blk((.38, .14, .38), (0, .1, .08), rot=(0, 45, 0), pal="penL", bev=0)
                else:
                    for s in (-1, 1):
                        p.m.blk((.44, .1, .26), (.2 * s, .015 * s, .16), rot=(0, -28 * s, 0), pal="penL" if s > 0 else "penM", bev=0)
    # hand rune on the trunk's front face (1.29 in front of the centre line at z 3), both rings sunk into the bark
    p.g.ring(0.42, 0.7, 0.14, at=(0.14, TY - 1.33, 3.0), rot=(90, 0, 0), pal="white", sides=10)
    p.m.ring(0.66, 0.86, 0.12, at=(0.14, TY - 1.31, 3.0), rot=(90, 0, 0), pal="gold", sides=10)
    # and in it an arrow that points up: here a player grows
    p.g.prism([(0, 0.34), (0.3, 0.02), (0.12, 0.02), (0.12, -0.28), (-0.12, -0.28), (-0.12, 0.02), (-0.3, 0.02)], 0.14, at=(0.14, TY - 1.36, 3.0), pal="white", axis="y")
    def bough(part, pts, r0, r1, spots, pals, blossom, seed, s=1, y=TY):
        way = limb(part, [(s * q[0], *q[1:]) for q in pts], r0, r1, y)
        out = []
        for u, up, fore, r in spots:
            k = min(int(u * (len(way) - 1)), len(way) - 2)
            q = way[k].lerp(way[k + 1], u * (len(way) - 1) - k)
            out.append((q.x, q.y + fore, q.z + up, 1.16 * r))
        leaves(part, out, pals, blossom, seed)
        return way
    # the crown (Training): blue, the biggest fruit lamp
    bough(p.m, CROWN, 1.5, .6, CROWN_LEAVES, ("wingCD", "wingCM", "wingCL"), "white", 1)
    fruit(p.m, p.g, (0.0, TY - 1.5, 9.75), "wingC")
    # the four side boughs: Luck (violet) and Bag (pink) on the right, Income (green) and Space (teal) on the left
    for s in p.sides():
        part, glow, e = p.x["WingR" if s > 0 else "WingL"], p.x["WingRGlow" if s > 0 else "WingLGlow"], 1 if s > 0 else -1
        for i, (pts, r0, spots, name) in enumerate(((LOW, 1.35, LOW_LEAVES, "bag" if s > 0 else "space"), (HIGH[e], 1.15, HIGH_LEAVES, "pet" if s > 0 else "pen"))):
            way = bough(part, pts, r0, .42, spots, (name + "D", name + "M", name + "L"), "white" if s > 0 else "sun", 3 + 2 * i + e, y=TY + 0.06 * i)
            q = way[round((.62, .56)[i] * (len(way) - 1))]
            fruit(part, glow, (q.x, q.y - .55, q.z - 1.35), "pet" if s > 0 else "pen")
        sapling(p, 7.35, 0.9, "lilac" if s > 0 else "mint")
        puff(p, 7.25, 7.55, 1.3, 1.3, 0.612)  # cloud lumps in the back corners: the tree grows on a cloud island
    # floor inlay: a white arrow on the rug pointing at the trunk
    arrow(p.m, (0, 1.0, 0.755), 1.05, "white")
    # self-check: the canopy narrows upward (the owner rejected top-heavy stalls); the roots spread wider than the top
    allv = verts(p.m, p.g, *p.x.values())
    hi = max((abs(v.x) for v in allv if v.z > 10.0), default=0)
    lo = max((abs(v.x) for v in p.m.verts if 0.75 < v.z < 1.6), default=0)
    print("SHAPE HubSkyTree max |x| above z 10 = %.2f (rule <= 6.5); spread over the deck |x| = %.2f (rule > it)" % (hi, lo))
    assert hi <= 6.5 and lo > hi, (hi, lo)
    return p


if __name__ == "__main__":
    H.main(only=["HubWingStand", "HubGiftStand", "HubSkyTree"])
