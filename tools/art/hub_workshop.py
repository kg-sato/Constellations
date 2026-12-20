"""hub_workshop: the Wing Workshop station in front of every pet pen (owner-approved board v2-07,
qa/canvas/9-training/v2-07-station.html, drawn by tools/workshop_boards.py). Headless Blender 4.3 only.

  "<blender.exe>" -b --factory-startup -P tools/art/hub_workshop.py -- [views]

Uses hub_stations as the library (contract, checks, renders). Origin = the vent centre on the floor, -Y = the plaza;
the gate is on -X (keep floor pieces at x >= -5.5), the pen's corner at x 6.75, its front edge at y 9.2.
The station sign stands across the gate (WorldConfig.Train.Sign after its 36-stud shift: x -22.4, y 8.55), clear of the
wings; with 44-stud pens it would stand beside the forge (x 6.65, y 8.55), inside the +X wing.
Props.Workshop keeps the Star Climb's rig names, so TrainingClient's flap game runs on it unchanged:
  TrainTower          vent apron, the marble forge (plinth, kiln, cornice, chimney, crown), its marble wings, the crest
                      spokes, the forged gold arm, the gauge rack and the stand's gold post
  TrainTowerGlow      hearth fire, vent ring and light studs (the client colours it with the Tailwind level)
  TrainTowerFan       spins under the vent slats
  TrainTowerPrize     the feather in its gold star setting, 14 studs over the vent (spins, bobs, flashes)
  TrainTowerStar1Glow..Star5Glow   the crown's crest stars, lit one by one
  WingStand           Kind tint (hub_workshop.json "kinds"): the stand's plinth and the vent's lip in the pen colour;
                      Attachment WingMount ("mounts") on the stand's crossbar
  GaugeWingSize, GaugeTopSpeed, GaugeGlide   three quills in the rack, 12 pips each, a colour plate below each
13 parts; with the sign's 12 and TrainRoot a pen holds 26 station parts.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hub_stations as H  # noqa: E402
from hub_stations import M, S, Vector  # noqa: E402

H.JSON_NAME = "hub_workshop.json"
RIG = ("Fan", "Prize", "Star1Glow", "Star2Glow", "Star3Glow", "Star4Glow", "Star5Glow")
GAUGES = (("GaugeWingSize", "gSize"), ("GaugeTopSpeed", "gSpeed"), ("GaugeGlide", "gGlide"))
NAMES = ["TrainTower", "TrainTowerGlow"] + ["TrainTower" + s for s in RIG] + ["WingStand"] + [g for g, _ in GAUGES]
H.PAL.update({"well": (34, 42, 92), "tint": (245, 245, 250), "marb": (251, 248, 241), "marbD": (217, 208, 191),
              "feath": (236, 228, 212), "featD": (214, 205, 188), "hearth": (28, 20, 48), "ink": (42, 20, 96),
              "pip": (58, 42, 106), "rachis": (255, 248, 224), "gSize": (255, 192, 46), "gSpeed": (255, 106, 42),
              "gGlide": (63, 210, 255)})

OCT = 1 / math.cos(math.pi / 8)  # octagon across-flats -> circumradius
FY = 6.4  # forge centre (y): where the Star Climb mast stood (WorldConfig.Train.Rig - Spot)
PRIZE_Z = 14.0 - 1.4 * (1 - math.sin(math.radians(54))) / 2  # star bbox (top point R, bottom points 0.81 R) centred on 14
SX, SY = 5.2, 2.1  # wing stand centre
WING = dict(root=(2.6, 6.9, 6.95), yaw=25.0, A=55.0, L=4.78)  # per side: shoulder, sweep back, arm angle up, arm length


def rod(part, a, b, r, pal="gold", sides=6):
    a, b = Vector(a), Vector(b)
    d = b - a
    e = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler("XYZ")
    part.cyl(r, d.length, at=tuple((a + b) / 2), rot=tuple(math.degrees(x) for x in e), pal=pal, sides=sides)


def bar(part, a, b, w, pal="gold", bev=0.06):
    """square bar of width w from a to b in the y-z plane (x = a.x)"""
    a, b = Vector(a), Vector(b)
    d = b - a
    part.blk((w, w, d.length), tuple((a + b) / 2), rot=(math.degrees(math.atan2(-d.y, d.z)), 0, 0), pal=pal, bev=bev)


def oct_clip(poly, d):
    """clip a convex (x, y) polygon to the octagon with flats at distance d (flats facing 0, 45, ... deg)"""
    for k in range(8):
        nx, ny = math.cos(math.radians(45 * k)), math.sin(math.radians(45 * k))
        out = []
        for i in range(len(poly)):
            P, Q = poly[i], poly[(i + 1) % len(poly)]
            dp, dq = nx * P[0] + ny * P[1] - d, nx * Q[0] + ny * Q[1] - d
            if dp <= 0:
                out.append(P)
            if dp * dq < 0:
                t = dp / (dp - dq)
                out.append((P[0] + t * (Q[0] - P[0]), P[1] + t * (Q[1] - P[1])))
        poly = out
    return poly


def feather_pts(L, w):
    """feather outline along +u from the root: full width, then two voxel steps to the tip (hub_shops)"""
    s, h = min(0.42 * w, 0.22 * L), w / 2
    return [(0, -h), (L - 2 * s, -h), (L - 2 * s, -0.62 * h), (L - s, -0.62 * h), (L - s, -0.26 * h), (L, -0.26 * h),
            (L, 0.26 * h), (L - s, 0.26 * h), (L - s, 0.62 * h), (L - 2 * s, 0.62 * h), (L - 2 * s, h), (0, h)]


def qbez(p0, p1, p2, n):
    return [tuple((1 - t) ** 2 * p0[k] + 2 * t * (1 - t) * p1[k] + t * t * p2[k] for k in range(2))
            for t in (i / n for i in range(n + 1))]


def quill_pts(w, h):
    """the board's quill: from the base (0, 0) bulging left to the tip (-0.15 w, h), back bulging right"""
    left = qbez((0, 0), (-w, 0.45 * h), (-0.15 * w, h), 8)
    right = qbez((-0.15 * w, h), (0.95 * w, 0.55 * h), (0, 0), 8)
    return list(reversed(left[:-1] + right[:-1]))  # counter-clockwise seen from the front (-y)


def wing(p):
    """one marble wing on the +x side of the current frame (mirrored by p.sides): an arm rising A degrees from the
    shoulder, five primaries hanging from it (longest at the tip, splayed outward), gold coverts along its underside"""
    A, L = math.radians(WING["A"]), WING["L"]
    ca, sa = math.cos(A), math.sin(A)

    def plane(u, w):  # arm frame (u along the arm, w up from it) -> wing plane (x, z)
        return u * ca - w * sa, u * sa + w * ca

    with p.pet.at(WING["root"], (0, 0, WING["yaw"])):
        s = L
        arm = [(-0.04 * s, 0.13 * s), (0.5 * L, 0.17 * s), (0.98 * L, 0.1 * s), (1.06 * L, 0.02 * s),
               (0.94 * L, -0.07 * s), (0.5 * L, -0.13 * s), (-0.04 * s, -0.15 * s)]
        p.m.prism([(u, w) for u, w in reversed(arm)], 0.5, rot=(0, -WING["A"], 0), pal="marb", axis="y", bev=0.06)
        for i in range(4):  # coverts: gold scallops overlapping the primaries' roots
            x, z = plane(L * (0.1 + 0.22 * i), -0.1 * s)
            p.m.cyl(0.36, 0.6 + 0.03 * (i % 2), at=(x, 0, z), rot=(90, 0, 0), pal="gold", sides=6)
        for i in range(5):  # primaries: hang from the arm, splayed outward toward the tip
            q = i / 4
            x, z = plane(L * (0.22 + 0.7 * q), -0.02 * s)
            g = 8 + 22 * q  # degrees out from straight down
            p.m.prism(feather_pts(s * (0.34 + 0.36 * q), 0.19 * s), 0.24, at=(x, -0.12 + 0.055 * i, z),
                      rot=(0, 90 - g, 0), pal="featD" if i % 2 else "feath", axis="y", bev=0.04)


@H.prop(9000, (13.6, 18.2, 12.8), 0.0, (255, 222, 90), zones=[((-2.6, -2.6, 0.62), (2.6, 2.6, 12.4))], yfront=-3.8,
        back=True, human=(0, 0, 0.45), names=NAMES)
def Workshop():
    p = M("TrainTower", extra=RIG)
    fan, prize = p.x["Fan"], p.x["Prize"]
    stand = p.x["WingStand"] = p.pet.part("WingStand")
    p.kinds = {"WingStand": "tint"}

    # ---- 1. wind vent (as the Star Climb): dark well floor, gold sloped apron, lip in the pen colour, glow ring, slats
    p.m.cyl(3.5 * OCT, 0.16, at=(0, 0, 0.0), pal="well", sides=8)
    lo, li, gap = 3.8, 3.38, 0.05
    Lo, Li = 2 * lo * math.tan(math.pi / 8) - gap, 2 * li * math.tan(math.pi / 8) - gap
    for k in range(8):
        with p.pet.at((0, 0, 0), (0, 0, 45 * k)):
            p.m.blk((Lo, lo - li, 0.52), (0, -(lo + li) / 2, 0.16), pal="gold", bev=0.08,
                    front=(1, 0.2 / 0.52, -0.16), back=(Li / Lo, 1))
    stand.ring(3.2 * OCT, 3.46 * OCT, 0.5, at=(0, 0, 0.22), pal="tint", sides=8, a0=22.5)
    p.g.ring(3.0 * OCT, 3.22 * OCT, 0.24, at=(0, 0, 0.38), pal="white", sides=8, a0=22.5)
    for k in range(8):  # light studs on the lip corners
        a = math.radians(22.5 + 45 * k)
        p.g.cyl(0.13, 0.08, at=(3.33 * OCT * math.cos(a), 3.33 * OCT * math.sin(a), 0.48), pal="white", sides=8)
    for y in (-2.4, -1.2, 0.0, 1.2, 2.4):
        pts = oct_clip([(-4, y - 0.28), (4, y - 0.28), (4, y + 0.28), (-4, y + 0.28)], 3.3)
        p.m.prism(pts, 0.1, at=(0, 0, 0.4), pal="stone", axis="z")
    for k in range(10):  # light studs on the well floor, outside the fan
        a = math.radians(18 + 36 * k)
        p.g.cyl(0.13, 0.08, at=(2.8 * math.cos(a), 2.8 * math.sin(a), 0.1), pal="white", sides=6)
    # fan under the slats (z 0.13..0.32), shroud ring keeps its bbox centred on the origin
    fan.blk((0.9, 0.9, 0.2), (0, 0, 0.22), rot=(0, 0, 45), pal="gold", bev=0.0)
    fan.ring(2.5, 2.62, 0.12, at=(0, 0, 0.22), sides=20, pal="goldD")
    blade = [(0.3, -0.15), (2.3, -0.3), (2.55, -0.06), (2.5, 0.22), (0.3, 0.15)]
    for k in range(5):
        with p.pet.at((0, 0, 0.22), (0, 0, 72 * k)):
            fan.prism(blade, 0.06, rot=(12, 0, 0), pal="white", axis="z")
    # duct from the vent to the forge, a glow strip on it
    p.B((-0.75, 3.45, -0.06), (0.75, 4.35, 0.3), "goldD", bev=0.08)
    p.G((-0.22, 3.75, 0.26), (0.22, 4.2, 0.34))

    # ---- 2. the forge: gold-footed marble plinth, a marble kiln in four courses, hearth, keystone, gold cornice
    p.B((-4.8, 4.1, 0.0), (4.8, 8.7, 0.32), "gold", bev=0.1)
    p.B((-4.6, 4.3, 0.28), (4.6, 8.5, 0.98), "marbD", bev=0.1)
    p.B((-4.75, 4.15, 0.92), (4.75, 8.65, 1.2), "gold", bev=0.08)
    for sx in (-4.4, 4.4):  # light studs on the plinth's trim
        for sy in (4.5, 8.3):
            p.g.cyl(0.17, 0.1, at=(sx, sy, 1.23), pal="white", sides=8)
    for i, (z0, z1) in enumerate(((1.15, 2.72), (2.68, 4.22), (4.18, 5.72), (5.68, 6.9))):
        hw, y0, y1 = (3.2, 4.7, 8.1) if i % 2 == 0 else (3.15, 4.75, 8.05)
        p.B((-hw, y0, z0), (hw, y1, z1), "marb", bev=0.14)  # stepped chamfers read as masonry joints
    hw_, zs = 1.65, 2.95  # hearth: half width, springline (semicircle top at 4.6)
    arch_pts = [(-hw_, 1.16), (hw_, 1.16)] + [(hw_ * math.cos(math.pi * i / 10), zs + hw_ * math.sin(math.pi * i / 10))
                                              for i in range(11)]
    p.m.prism(arch_pts, 0.25, at=(0, 4.725, 0), pal="hearth", axis="y", bev=0.0)
    fire = [(-1.55, 1.18)]  # the fire: five tongues, the middle one tallest, tips leaning right
    for k, (fx, fh) in enumerate(((-1.2, 1.5), (-0.6, 2.1), (0.0, 2.55), (0.6, 2.05), (1.2, 1.45))):
        fire += [(fx - 0.22, 1.18 + 0.75 if k else 1.18 + 0.9), (fx - 0.12, 1.18 + fh * 0.6), (fx + 0.06, 1.18 + fh),
                 (fx + 0.16, 1.18 + fh * 0.62), (fx + 0.3, 1.18 + 0.8)]
    fire += [(1.55, 1.9), (1.55, 1.18)]
    p.g.prism(list(reversed(fire)), 0.07, at=(0, 4.555, 0), pal="white", axis="y")
    H.arch(p, zs, hw_, hw_, 0.32, 0.3, 8, "gold", dy=4.58, bev=0.06)
    for sx in (-1, 1):
        p.B((sx * 1.6 - 0.185 * (1 - sx), 4.435, 1.17), (sx * 1.6 + 0.185 * (1 + sx), 4.765, zs + 0.05), "gold", bev=0.06)
    p.B((-2.1, 4.38, 1.08), (2.1, 4.9, 1.3), "gold", bev=0.06)  # sill
    p.B((-0.6, 4.36, 4.42), (0.6, 4.8, 5.52), "gold", bev=0.1)  # keystone with a white feather
    p.m.prism(quill_pts(0.34, 0.85), 0.08, at=(0.05, 4.33, 4.55), rot=(0, 20, 0), pal="white", axis="y", bev=0.0)
    p.B((-3.55, 4.5, 6.7), (3.55, 8.3, 7.45), "gold", bev=0.12)  # cornice

    # ---- 3. marble wings from the kiln's shoulders (the station's silhouette)
    for _ in p.sides():
        wing(p)

    # ---- 4. chimney (7.4..13.4, tapering, two gold bands), crown, crest of five stars on gold spokes
    p.m.blk((2.5, 2.2, 6.0), (0, FY, 10.4), pal="marb", bev=0.15, top=(0.72, 0.727))
    for q in (0.25, 0.6):
        z, hx, hy = 7.4 + 6.0 * q, 1.25 - 0.35 * q, 1.1 - 0.3 * q
        p.B((-hx - 0.12, FY - hy - 0.12, z - 0.25), (hx + 0.12, FY + hy + 0.12, z + 0.25), "gold", bev=0.08)
    p.B((-1.35, 5.3, 13.35), (1.35, 7.5, 14.5), "gold", bev=0.25)
    p.m.cyl(0.45, 0.3, at=(0, FY, 14.6), pal="goldD", sides=8)
    for i, a in enumerate((160, 125, 90, 55, 20)):
        x, z = 2.5 * math.cos(math.radians(a)), 14.55 + 2.7 * math.sin(math.radians(a))
        y = FY + (0.05 if i % 2 else -0.05)
        p.m.cyl(0.52, 0.26, at=(x, y + 0.32, z), rot=(90, 0, 0), pal="gold", sides=10)
        rod(p.m, (0, FY, 14.6), (x, y + 0.3, z), 0.09)
        p.x["Star%dGlow" % (i + 1)].prism(S.star_pts(5, 0.75, 0.36), 0.4, at=(x, y, z), pal="white", axis="y")

    # ---- 5. the forged gold arm (gallows bracket in the y-z plane): mount plate on the chimney, a post up past the
    # crown, a straight top bar over the vent with a spear finial, a diagonal brace, a C-scroll and a ring in the
    # corners, and a two-link chain the feather hangs from (no hook)
    p.B((-0.55, 5.3, 11.3), (0.55, 5.62, 13.0), "gold", bev=0.06)
    for z in (11.55, 12.75):  # rivets
        p.m.cyl(0.11, 0.12, at=(0.33, 5.27, z), rot=(90, 0, 0), pal="goldD", sides=6)
        p.m.cyl(0.11, 0.12, at=(-0.33, 5.27, z), rot=(90, 0, 0), pal="goldD", sides=6)
    p.B((-0.18, 5.0, 11.4), (0.18, 5.36, 16.3), "gold", bev=0.06)  # post
    p.m.cyl(0.26, 0.24, at=(0, 5.18, 16.4), pal="goldD", sides=8)  # post knob
    p.B((-0.24, 4.94, 13.7), (0.24, 5.4, 14.1), "goldD", bev=0.05)  # strap at the crown
    TOP = 16.07  # top bar centre height
    p.B((-0.17, -0.55, TOP - 0.17), (0.17, 5.2, TOP + 0.17), "gold", bev=0.06)
    bar(p.m, (0, 5.15, 12.55), (0, 1.85, TOP), 0.28)  # diagonal brace
    p.m.ring(0.42, 0.58, 0.16, at=(0, 4.46, 15.36), rot=(0, 90, 0), sides=14, arc=300, a0=345, pal="gold")
    p.m.ring(0.2, 0.34, 0.14, at=(0, 2.89, TOP - 0.17 - 0.32), rot=(0, 90, 0), sides=10, pal="gold")
    p.B((-0.24, -0.62, TOP - 0.24), (0.24, -0.38, TOP + 0.24), "goldD", bev=0.05)  # finial collar
    p.m.spike((0, -0.58, TOP), (0, -1.3, TOP), 0.42, 0.42, pal="gold", sides=4)
    p.B((-0.25, -0.13, TOP - 0.23), (0.25, 0.13, TOP + 0.23), "goldD", bev=0.05)  # hanger collar
    top_prize = PRIZE_Z + 1.4
    p.m.ring(0.1, 0.2, 0.1, at=(0, 0, TOP - 0.17 - 0.18), rot=(0, 90, 0), sides=10, pal="gold")
    p.m.ring(0.1, 0.2, 0.1, at=(0, 0, top_prize + 0.235), rot=(90, 0, 0), sides=10, pal="gold")

    # ---- 6. the feather in its gold star setting: two crossed gold stars, dark inner stars, white feather kites
    kite = [(0.0, 0.85), (-0.52, 0.05), (0.0, -0.75), (0.52, 0.05)]
    t20 = math.radians(-20)
    kite = [(u * math.cos(t20) - v * math.sin(t20), u * math.sin(t20) + v * math.cos(t20)) for u, v in kite]
    for ax, bv, d in (("y", 0.04, 0.0), ("x", 0.05, 0.02)):  # unequal bevels / depths: no shared planes
        # the side star is thinner: its edge is the gold stripe seen across the front feather
        prize.prism(S.star_pts(5, 1.4, 0.68), 0.5 if ax == "y" else 0.4, at=(0, 0, PRIZE_Z), pal="gold", axis=ax, bev=bv)
        prize.prism(S.star_pts(5, 0.95, 0.46), 0.6 + d, at=(0, 0, PRIZE_Z), pal="ink", axis=ax, bev=0.03)
        prize.prism(kite if ax == "y" else [(-u, v) for u, v in reversed(kite)], 0.7 + d, at=(0, 0, PRIZE_Z + 0.05),
                    pal="white", axis=ax, bev=0.02)

    # ---- 7. the gauges: a gold rack left of the vent, three quills (12 pips each) over colour plates
    p.B((-5.48, 2.85, 0.0), (-2.62, 3.95, 1.0), "gold", bev=0.12)
    for i, (name, key) in enumerate(GAUGES):
        gp = p.x[name] = p.pet.part(name)
        x, y, lean = (-4.9, -4.02, -3.14)[i], (3.42, 3.3, 3.42)[i], (-3.0, 0.0, 3.0)[i]
        gp.blk((0.84, 0.08, 0.84), (x, 2.83, 0.5), pal=key, bev=0.0)
        w, h = 0.9, 4.3
        with p.pet.at((x, y, 0.85), (0, lean, 0)):
            gp.prism(quill_pts(w, h), 0.22, pal=key, axis="y", bev=0.03)
            shaft = qbez((0, -0.05), (-0.1 * w, 0.5 * h), (-0.15 * w * 0.97, 0.97 * h), 8)
            gp.prism([(u - 0.045, v) for u, v in shaft] + [(u + 0.045, v) for u, v in reversed(shaft)], 0.06,
                     at=(0, -0.12, 0), pal="rachis", axis="y")
            for k in range(12):
                q = 0.12 + 0.07 * k
                gp.cyl(0.11, 0.1, at=(-w * 0.1 * q * 1.5, -0.155, h * q), rot=(90, 0, 0), pal="pip", sides=6)

    # ---- 8. the wing stand right of the vent: plinth in the pen colour, gold slab, post, crossbar, the WingMount
    stand.cyl(1.25 * OCT, 1.0, at=(SX, SY, 0.5), pal="tint", sides=8, bev=0.08)
    p.m.cyl(1.32 * OCT, 0.36, at=(SX, SY, 1.15), pal="gold", sides=8, bev=0.06)
    p.B((SX - 0.22, SY - 0.22, 1.25), (SX + 0.22, SY + 0.22, 5.0), "gold", bev=0.06)
    p.B((SX - 1.0, SY - 0.18, 4.82), (SX + 1.0, SY + 0.18, 5.18), "gold", bev=0.06)
    for sx in (-1, 1):
        p.m.cyl(0.2, 0.44, at=(SX + sx * 1.0, SY, 5.0), pal="goldD", sides=8)
    p.m.cyl(0.2, 0.3, at=(SX, SY, 5.3), pal="goldD", sides=8)
    p.mounts = {"WingStand": {"WingMount": H.to_rbx((SX, SY - 0.25, 5.0))}}

    # report: rig object centres, the arm's clearance over the feather, extents per side
    for k in ("Fan", "Prize") + tuple("Star%dGlow" % i for i in range(1, 6)):
        vs = p.x[k].verts
        lo_ = [min(v[a] for v in vs) for a in range(3)]
        hi_ = [max(v[a] for v in vs) for a in range(3)]
        print("CENTRE %s %s" % (k, [round((lo_[a] + hi_[a]) / 2, 3) for a in range(3)]))
    print("PRIZE top %.3f, chain link bottom %.3f" % (top_prize, top_prize + 0.235 - 0.2))
    for nm in NAMES:
        part = p.m if nm == "TrainTower" else p.g if nm == "TrainTowerGlow" else p.x[nm[10:] if nm[10:] in p.x else nm]
        if part.verts:
            print("EXTENT %s x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f" % ((nm,) + tuple(
                f(v[a] for v in part.verts) for a in range(3) for f in (min, max))))
    return p


if __name__ == "__main__":
    H.main(only=["Workshop"])
