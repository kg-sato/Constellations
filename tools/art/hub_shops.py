"""hub_shops: the Wing Shop and Daily Gift lobby stations as mimetic stud props. Headless Blender 4.3 only.

  "<blender.exe>" -b --factory-startup -P tools/art/hub_shops.py -- [HubWingStand|HubGiftStand] [views]

Library and contract: hub_stations.py (H.prop, H.M, H.main; front = Blender -Y, 1 m = 1 stud, Blender (x, y, z) ->
Roblox (-x, z, y)). Writes assets/models/HubProps/<Name>.glb, merges assets/models/HubProps/hub_shops.json, and with
"views" renders qa/hub_props/<Name>_views.png. The owner rejected the awning stalls as top heavy, so each station is
shaped like what it sells and keeps its mass low and wide: a pair of mantling wings, a winged present on a cloud.
Both stand on one stage deck: origin = deck front centre on the floor, deck y -1.5..9.5, player tier top z 0.70.
No sign boards: the game floats the title above each station.
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hub_stations as H  # noqa: E402
from hub_stations import M, S, Vector  # noqa: E402

H.JSON_NAME = "hub_shops.json"
H.PAL.update({"sky": (125, 200, 255), "deep": (50, 95, 215), "cloud": (246, 249, 255), "cloudD": (196, 220, 255), "pinkB": (255, 150, 200),
              "pinkD": (232, 84, 160), "rug": (240, 100, 170), "mint": (120, 228, 188), "sun": (255, 222, 96)})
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
    p.m.blk((0.8, 0.1, 0.45), at=(9.85, 2.95, 2.8), rot=(-20, 0, 0), pal="deep")
    p.g.blk((0.6, 0.14, 0.3), at=(9.85, 2.95, 2.8), rot=(-20, 0, 0), pal="white")
    for k in range(3):
        p.m.blk((0.2, 0.2, 0.1), at=(9.55 + 0.3 * k, 3.35, 2.6), pal="white")
    H.bundle(p, 8.85, 3.45, 2.05, cols=("white", "sky", "deep"))
    # price tags: two tent cards on the top, one hanging on the front
    for x, pal in ((8.9, "white"), (9.85, "sky")):
        p.m.prism([(-0.28, 0), (0.28, 0), (0, 0.5)], 0.7, at=(x, 1.35, 2.06), pal=pal, axis="x")
    p.m.blk((0.55, 0.06, 0.7), at=(10.0, 0.74, 1.35), rot=(0, 10, 0), pal="white")
    p.m.cyl(0.1, 0.08, at=(10.0, 0.69, 1.55), rot=(90, 0, 0), pal="gold", sides=6)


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
    H.gem(p.g, (0, 7.36, 9.5), 0.45, 0.3)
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
    # floor inlays: a white feather on the rug, sky feathers pointing at the side plinths
    p.m.prism(feather_pts(2.4, 1.0), 0.07, at=(0, -0.3, 0.755), rot=(0, 0, 90), pal="white", axis="z")
    for s in p.sides():
        p.m.prism(feather_pts(2.6, 1.1), 0.07, at=(5.5, -0.4, 0.695), rot=(0, 0, 90), pal="sky", axis="z")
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
        for k, (ang, L) in enumerate(((62, 3.0), (36, 2.55), (10, 2.0))):
            feather(w, (3.9, 5.0), ang, L, 1.15, 0.5, "white", 6.05 + 0.08 * k, yaw=18)
    # 2026-12-29 (owner: "make small details ... higher quality"): the light under the lid was a bare slab as high as the gap. Now it lies just
    # over the rim, and what is in the present looks out of it: stars, coins and small presents (Flight/HubAmbience lets rays of light rise)
    p.g.prism([(2.0, 6.4), (7.6, 6.4), (7.6, 6.62), (2.0, 6.66)], 6.6, axis="x", pal="white")
    for x, y, z, r, yaw, tilt in ((-2.3, 2.5, 6.95, 0.52, 18, 14), (0.35, 2.35, 7.1, 0.62, -10, -8), (2.5, 2.7, 6.9, 0.48, -24, 12)):
        with p.pet.at((x, y, z), (tilt, yaw, yaw)):
            p.m.prism(S.star_pts(5, r, r * 0.45), 0.22, at=(0, 0, 0), pal="gold", axis="y")
    for x, y, z, yaw, pal, rib in ((-1.0, 3.3, 6.35, 24, "mint", "white"), (1.45, 3.45, 6.3, -16, "lilac", "sun"), (-2.75, 4.6, 6.2, -30, "sky", "white"), (2.8, 5.0, 6.2, 20, "sun", "pinkD")):
        present(p, x, y, z, 0.95, 0.95, 0.72, pal, rib, yaw=yaw, bow=False)
    for x, y, z, yaw in ((-1.75, 2.2, 6.72, 30), (1.3, 2.15, 6.74, -35), (-3.0, 3.4, 6.7, 60), (3.1, 3.7, 6.7, -50)):
        p.m.cyl(0.34, 0.12, at=(x, y, z), rot=(62, 0, yaw), pal="gold", sides=10)
    lid(p)
    # deck clutter, all under z 3.2: a pyramid of three presents left, two presents and a gold star right
    n0 = len(p.m.verts)
    present(p, -8.05, 2.7, 0.63, 1.4, 1.4, 1.45, "mint", "pinkD", bow=False)
    present(p, -6.5, 2.9, 0.64, 1.4, 1.4, 1.3, "lilac", "white", bow=False)
    present(p, -7.3, 2.8, 1.9, 1.1, 1.1, 0.85, "sun", "pinkD", yaw=12)
    present(p, 6.9, 2.6, 0.63, 1.7, 1.5, 1.3, "lilac", "white", yaw=-10)
    present(p, 7.7, 4.3, 0.64, 1.3, 1.3, 1.8, "mint", "pinkD", yaw=20)
    p.m.prism(S.star_pts(5, 0.95, 0.42), 0.4, at=(8.0, 1.75, TIER + 0.95 * 0.809 - 0.06), pal="gold", axis="y")
    # blank gift tag leaning back on the cushion: gold rim, eyelet, star stud
    with p.pet.at((4.75, 1.36, 0.62), (-18, 0, -10)):
        tag = [(-0.8, 0), (0.8, 0), (0.8, 1.7), (0.35, 2.25), (-0.35, 2.25), (-0.8, 1.7)]
        p.m.prism(tag, 0.3, at=(0, 0, 0), pal="white", axis="y", bev=0.06)
        p.m.prism([(u * 1.09, v * 1.06 - 0.05) for u, v in tag], 0.2, at=(0, 0, 0), pal="gold", axis="y")
        p.m.ring(0.13, 0.26, 0.36, at=(0, 0, 1.85), rot=(90, 0, 0), pal="gold", sides=8)
        p.m.prism(S.star_pts(5, 0.45, 0.2), 0.12, at=(0, -0.19, 0.95), pal="gold", axis="y")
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
# itself: five boughs, one per ShopConfig ladder and in the Sky Tree screen's order seen from the front, left to right
# (Pens: Space, Income in green | Wings: Training in cyan, the crown | Pets: Luck, Bag in violet), each ending in a
# fan of feather leaves over a fruit lamp. A glowing vine spirals up the trunk from a hand rune at hand height: the
# arrive scene lights it from the hand to the crown. Mass low and wide: eight roots flare over the deck and the
# canopy narrows upward (self-check). The side boughs are the objects WingL / WingR, so HubAmbience sways them.

H.PAL.update({"bark": (214, 150, 98), "barkD": (168, 108, 72), "pen": (92, 222, 112), "wingC": (88, 210, 255),
              "pet": (190, 120, 255),
              # v2 leaf canopies: a deep shade for the foot and a bright one for the dome of each group colour
              "penD": (46, 162, 82), "penL": (168, 250, 150), "wingCD": (38, 150, 232), "wingCL": (176, 238, 255),
              "petD": (134, 76, 216), "petL": (224, 182, 255)})
TY = 5.6  # the trunk's centre line (y); the deck runs y -1.5..9.0
TRUNK = ((0.62, 1.8, 0.0), (2.2, 1.48, 0.1), (4.0, 1.3, 0.18), (5.8, 1.14, 0.1), (7.6, 1.0, -0.04), (9.6, 0.82, -0.1))
# right-hand (+x) boughs, mirrored for the left: (start, mid, end) in x-z at the trunk's depth, fan angles round the
# outward direction, feather length
SIDE_BOUGHS = ((((0.6, 5.4), (3.1, 6.45), (5.3, 7.25)), (-68, -40, -12, 16, 44, 72), 2.5),
               (((0.4, 7.4), (1.85, 9.0), (3.05, 10.2)), (-58, -29, 0, 29, 58), 2.35))
CROWN = ((0.0, 9.0), (0.0, 11.0))  # the Training bough: straight up out of the trunk top


def seg(part, a, b, t0, t1, d, pal, y):
    """bark block from a to b (x, z) at depth y, as thick as the mean of t0 and t1"""
    a, b = Vector((a[0], y, a[1])), Vector((b[0], y, b[1]))
    v = b - a
    part.blk((v.length * 1.1, d, (t0 + t1) / 2), tuple((a + b) / 2), rot=(0, math.degrees(math.atan2(-v.z, v.x)), 0),
             pal=pal, bev=0.1)


def fan(p, part, end, out, angs, L, pals, y):
    """feather leaves round a bough end: a dark back row leaning back and a light front row between them leaning
    forward (each row turned about the line square to the bough, so the crown has depth; a third row of short white
    feathers read as white mittens on the first render and was dropped)"""
    mids = [(a + b) / 2 for a, b in zip(angs, angs[1:])]
    rows = ((pals[0], angs, lambda a: L + 0.35 - 0.25 * abs(a) / 70, 1.05, 0.36, 0.3, 0.031, 24),
            (pals[1], mids, lambda a: L - 0.3 * abs(a) / 70, 0.95, 0.34, -0.12, -0.029, -16))
    for pal, aa, length, w, th, dy, step, tilt in rows:
        with p.pet.at((end[0], y, end[1]), (0, -out, 0)), p.pet.at(rot=(0, 0, tilt)), p.pet.at(rot=(0, out, 0)):
            for k, a in enumerate(aa):
                feather(part, (0, 0), out + a, length(a), w, th, pal, dy + step * k)


def fruit(part, glow, at, pal):
    """fruit lamp hanging under a fan: a stem, a coloured cap, a glowing core, a coloured tip"""
    x, y, z = at
    part.cyl(0.09, 0.55, at=(x, y, z + 0.45), pal="barkD", sides=6)
    part.cyl(0.46, 0.24, at=(x, y, z + 0.1), pal=pal, sides=8, r2=0.3, bev=0.05)
    glow.cyl(0.38, 0.62, at=(x, y, z - 0.32), pal="white", sides=8)
    part.cyl(0.3, 0.2, at=(x, y, z - 0.72), pal=pal, sides=8, r2=0.42, bev=0.04)


def canopy(part, x, y, z, r, pals):
    """v2 (coordinator, from the owner's look at v1: the branches read bare from the plaza): a leaf canopy over a
    bough tip, three domed octagonal blobs (a big one over the tip, two smaller ones low on either side, each at its
    own depth so no faces meet), the deep shade on the foot, the group colour on the drum, the bright one on the dome"""
    dark, main, light = pals
    for dx, dz, rr, dy in ((0.0, 0.0, r, 0.0), (-0.78 * r, -0.36 * r, 0.66 * r, 0.14), (0.8 * r, -0.3 * r, 0.6 * r, -0.12)):
        h = 1.45 * rr
        bot = z + dz - 0.55 * rr
        part.cyl(rr * 0.78, 0.3 * h, at=(x + dx, y + dy, bot + 0.15 * h), pal=dark, sides=8, r2=rr, bev=0.1)
        part.cyl(rr, 0.45 * h, at=(x + dx, y + dy, bot + 0.475 * h), pal=main, sides=8, bev=0.12, start=22.5)
        part.cyl(rr, 0.36 * h, at=(x + dx, y + dy, bot + 0.82 * h), pal=light, sides=8, r2=rr * 0.6, bev=0.12)


def sapling(p, x, y, pal):
    """a little feather sapling in a stud pot at a front corner of the deck"""
    p.m.cyl(0.62, 0.55, at=(x, y, TIER + 0.24), pal="gold", sides=8, r2=0.72, bev=0.06)
    p.m.cyl(0.6, 0.06, at=(x, y, TIER + 0.5), pal="barkD", sides=8)
    p.m.cyl(0.13, 1.1, at=(x, y, TIER + 1.0), pal="bark", sides=6)
    for k, a in enumerate((58, 90, 122)):
        feather(p.m, (x, TIER + 1.4), a, 0.95 + 0.25 * (a == 90), 0.55, 0.22, pal, y - 0.05 + 0.03 * k)


@H.prop(12000, (18, 14.5, 10.5), 0.0, (255, 226, 140), zones=[((-2.0, -1.5, 0.8), (2.0, 3.5, 9.0))],
        yfront=-1.5, back=True, extra=("WingL", "WingR", "WingLGlow", "WingRGlow"), human=(0, 1.6, 0.7))
def HubSkyTree():
    p = M("HubSkyTree", extra=("WingL", "WingR", "WingLGlow", "WingRGlow"))
    deck(p, 9.0, "pen", 3.2, y1=9.0)
    # trunk: octagonal frustums leaning a little, each sunk 0.12 into the one below, every other one turned 22.5
    for i in range(len(TRUNK) - 1):
        (z0, r0, x0), (z1, r1, x1) = TRUNK[i], TRUNK[i + 1]
        z0 -= 0.12 if i else 0.0
        p.m.cyl(r0, z1 - z0, at=((x0 + x1) / 2, TY, (z0 + z1) / 2), pal="bark", sides=8, r2=r1, bev=0.08,
                start=22.5 * (i % 2))
    p.m.cyl(0.7, 0.5, at=(-0.1, TY, 9.75), pal="barkD", sides=8, r2=0.45)  # the cut top under the crown
    # roots flaring over the deck (none in front of the trunk: the walk-up stays clear)
    for a, r in ((-25, 4.3), (2, 5.6), (30, 5.0), (63, 3.3), (117, 3.3), (150, 5.0), (178, 5.6), (205, 4.3)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        p.m.spike((1.25 * c, TY + 1.25 * s, 1.55), (r * c, TY + r * s, 0.6), 1.25, 0.95, pal="bark" if a % 2 else "barkD")
    # the glowing vine: a spiral of glow studs from the hand rune to the crown (the arrive scene lights it bottom up)
    for k in range(4, 22): # (its first turn ran right across the rune and made a stop sign of it)
        z = 3.0 + 6.4 * k / 21
        u, (z0, r0, x0), (z1, r1, x1) = next(((z - a[0]) / (b[0] - a[0]), a, b) for a, b in zip(TRUNK, TRUNK[1:]) if a[0] <= z <= b[0])
        r, x = r0 + (r1 - r0) * u, x0 + (x1 - x0) * u
        th, arc = -90 + 34 * k, r * math.radians(34)  # each stud a ribbon piece along the helix, overlapping the next
        with p.pet.at((x + r * math.cos(math.radians(th)), TY + r * math.sin(math.radians(th)), z), (0, 0, th)), \
                p.pet.at(rot=(math.degrees(math.atan2(6.4 / 21, arc)), 0, 0)):
            p.g.blk((0.26, 1.08 * math.hypot(6.4 / 21, arc), 0.26), (0, 0, 0), pal="white")
        if k % 3 == 1: # a leaf of gold out of every third
            with p.pet.at((x + (r + 0.2) * math.cos(math.radians(th)), TY + (r + 0.2) * math.sin(math.radians(th)), z + 0.26), (0, 0, th)):
                p.m.blk((0.16, 0.34, 0.5), (0, 0, 0), rot=(24, 0, 0), pal="gold")
    # hand rune on the trunk's front face (1.29 in front of the centre line at z 3), both rings sunk into the bark
    p.g.ring(0.42, 0.7, 0.14, at=(0.14, TY - 1.33, 3.0), rot=(90, 0, 0), pal="white", sides=10)
    p.m.ring(0.66, 0.86, 0.12, at=(0.14, TY - 1.31, 3.0), rot=(90, 0, 0), pal="gold", sides=10)
    # and in it an arrow that points up: here a player grows
    p.g.prism([(0, 0.34), (0.3, 0.02), (0.12, 0.02), (0.12, -0.28), (-0.12, -0.28), (-0.12, 0.02), (-0.3, 0.02)], 0.14, at=(0.14, TY - 1.36, 3.0), pal="white", axis="y")
    # the crown (Training): straight up out of the trunk top, cyan feathers, the biggest fruit lamp
    seg(p.m, CROWN[0], CROWN[1], 0.84, 0.6, 0.85, "bark", TY)
    fan(p, p.m, CROWN[1], 90, (-75, -50, -25, 0, 25, 50, 75), 2.7, ("wingC", "sky"), TY + 0.032)
    canopy(p.m, CROWN[1][0], TY + 0.05, CROWN[1][1] + 0.5, 1.45, ("wingCD", "wingC", "wingCL"))
    fruit(p.m, p.g, (0.0, TY - 0.75, 9.9), "wingC")
    # the four side boughs: Luck and Bag (violet) on the right, Income and Space (green) on the left
    for s in p.sides():
        part, glow = p.x["WingR" if s > 0 else "WingL"], p.x["WingRGlow" if s > 0 else "WingLGlow"]
        pals = ("pet", "lilac") if s > 0 else ("pen", "mint")
        for i, ((a, b, c), angs, L) in enumerate(SIDE_BOUGHS):
            seg(part, a, b, 0.95, 0.75, 0.9, "bark", TY + 0.02)
            seg(part, b, c, 0.75, 0.55, 0.75, "bark", TY - 0.02)
            out = math.degrees(math.atan2(c[1] - b[1], c[0] - b[0]))
            fan(p, part, c, out, angs, L, pals, TY + 0.064 * i)  # the two fans of a side overlap: own depths
            canopy(part, c[0], TY + 0.1 + 0.07 * i, c[1] + 0.45, (1.35, 1.2)[i],
                   ("petD", "pet", "petL") if s > 0 else ("penD", "pen", "penL"))
            fruit(part, glow, (c[0] + 0.15, TY - 0.8, c[1] - 1.15), pals[0])
        sapling(p, 7.35, 0.9, "lilac" if s > 0 else "mint")
        puff(p, 7.25, 7.55, 1.3, 1.3, 0.612)  # cloud lumps in the back corners: the tree grows on a cloud island
    # floor inlay: a white feather on the rug pointing at the trunk
    p.m.prism(feather_pts(2.2, 0.95), 0.07, at=(0, -0.2, 0.755), rot=(0, 0, 90), pal="white", axis="z")
    # self-check: the canopy narrows upward (the owner rejected top-heavy stalls); the roots spread wider than the top
    allv = verts(p.m, p.g, *p.x.values())
    hi = max((abs(v.x) for v in allv if v.z > 10.0), default=0)
    lo = max((abs(v.x) for v in p.m.verts if 0.75 < v.z < 1.6), default=0)
    print("SHAPE HubSkyTree max |x| above z 10 = %.2f (rule <= 6.5); spread over the deck |x| = %.2f (rule > it)" % (hi, lo))
    assert hi <= 6.5 and lo > hi, (hi, lo)
    return p


if __name__ == "__main__":
    H.main(only=["HubWingStand", "HubGiftStand", "HubSkyTree"])
