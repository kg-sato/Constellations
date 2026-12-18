"""hub_train: the flight-training station "Star Climb" in front of every pet pen. Headless Blender 4.3 only.

  "<blender.exe>" -b --factory-startup -P tools/art/hub_train.py -- [views]

Uses hub_stations as the library (contract, checks, renders). Origin = the vent centre on the floor, -Y = the plaza.
Objects: TrainTower (pad, foot, crescent mast, crest), TrainTowerGlow, TrainTowerFan (spins about z), TrainTowerPrize
(spins and bobs), TrainTowerTint (owner colour), TrainTowerStar1Glow..Star5Glow (lit one by one).
The mast is a swept chamfered beam along a curve whose tangent angle eases from 16 deg back to -72.6 deg (forward),
one sweep per colour band; bands stop 0.03 short of each band joint so no two band faces overlap, and a gold
collar covers each joint.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh  # noqa: E402
import hub_stations as H  # noqa: E402
from hub_stations import M, S, Vector  # noqa: E402
from mathutils import Matrix  # noqa: E402

H.JSON_NAME = "hub_train.json"
EXTRA = ("Fan", "Prize", "Tint", "Star1Glow", "Star2Glow", "Star3Glow", "Star4Glow", "Star5Glow")
BANDS = ("bGreen", "bPink", "bCyan", "bIndigo", "bSilver", "bViolet")
H.PAL.update({"bGreen": (120, 230, 70), "bPink": (255, 120, 210), "bCyan": (60, 220, 255), "bIndigo": (74, 99, 224),
              "bSilver": (207, 212, 230), "bViolet": (160, 90, 245), "well": (34, 42, 92), "tint": (245, 245, 250),
              "pale": (255, 246, 210)})

OCT = 1 / math.cos(math.pi / 8)  # octagon across-flats -> circumradius
FY = 6.4  # mast foot centre (y)
# mast curve: start (y, z), tangent angle phi(u) = PHI0 + (PHI1 - PHI0) * u ** PEXP from +z toward +y, length LEN
Y0, Z0, PHI0, PHI1, PEXP, LEN = FY, 0.9, 16.0, -72.6, 1.7, 16.6
NS = 1200
_DS = LEN / NS
_YZ = [(Y0, Z0)]
for _i in range(NS):
    _f = math.radians(PHI0 + (PHI1 - PHI0) * ((_i + 0.5) / NS) ** PEXP)
    _YZ.append((_YZ[-1][0] + math.sin(_f) * _DS, _YZ[-1][1] + math.cos(_f) * _DS))


def phi(s):
    return math.radians(PHI0 + (PHI1 - PHI0) * min(1.0, max(0.0, s / LEN)) ** PEXP)


def cur(s):
    """centre (y, z) at arc length s; straight past either end"""
    if s <= 0:
        f = phi(0)
        return Y0 + math.sin(f) * s, Z0 + math.cos(f) * s
    if s >= LEN:
        f, (y, z) = phi(LEN), _YZ[-1]
        return y + math.sin(f) * (s - LEN), z + math.cos(f) * (s - LEN)
    i = min(NS - 1, int(s / _DS))
    f, (y, z) = math.radians(PHI0 + (PHI1 - PHI0) * ((i + 0.5) / NS) ** PEXP), _YZ[i]
    return y + math.sin(f) * (s - i * _DS), z + math.cos(f) * (s - i * _DS)


def thick(s):  # across the curve (y-z plane): heavy at the foot, slim at the tip
    return 1.75 - 0.75 * min(1.0, max(0.0, s / LEN))


def wid(s):  # across x
    return 1.6 - 0.6 * min(1.0, max(0.0, s / LEN))


def frame(s):
    """centre, tangent, outer normal (back / top side) as Vectors"""
    y, z = cur(s)
    f = phi(s)
    return Vector((0, y, z)), Vector((0, math.sin(f), math.cos(f))), Vector((0, math.cos(f), -math.sin(f)))


def s_at_z(z):
    return min((abs(cur(i * 0.01)[1] - z), i * 0.01) for i in range(int(LEN * 100)))[1]


def sweep(part, s0, s1, n, pal, ch=0.15):
    """chamfered-square beam swept along the curve from s0 to s1 in n steps (one closed solid)"""
    bm = bmesh.new()
    rings = []
    for j in range(n + 1):
        s = s0 + (s1 - s0) * j / n
        c, _, nr = frame(s)
        a, b = wid(s) / 2, thick(s) / 2
        sec = [(a, b - ch), (a - ch, b), (-a + ch, b), (-a, b - ch), (-a, -b + ch), (-a + ch, -b), (a - ch, -b),
               (a, -b + ch)]
        rings.append([bm.verts.new((x, c.y + nr.y * v, c.z + nr.z * v)) for x, v in sec])
    for j in range(n):
        for k in range(8):
            kk = (k + 1) % 8
            bm.faces.new((rings[j][k], rings[j][kk], rings[j + 1][kk], rings[j + 1][k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[n])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method="BEAUTY",
                          ngon_method="EAR_CLIP")
    part._take(bm, pal, 0, False, Matrix.Identity(4), False)


def rod(part, a, b, r, pal="gold", sides=6):
    a, b = Vector(a), Vector(b)
    d = b - a
    e = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler("XYZ")
    part.cyl(r, d.length, at=tuple((a + b) / 2), rot=tuple(math.degrees(x) for x in e), pal=pal, sides=sides)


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


STARS = ((-3.4, 5.6, 13.4), (-1.8, 6.4, 15.6), (0.0, 6.9, 16.9), (1.8, 6.4, 15.6), (3.4, 5.6, 13.4))
PRIZE_Z = 14.0 - 1.4 * (1 - math.sin(math.radians(54))) / 2  # star bbox (top point R, bottom points 0.81 R) centred on 14


@H.prop(9000, (8.8, 17.8, 12.7), 0.0, (255, 222, 90), zones=[((-2.6, -2.6, 0.62), (2.6, 2.6, 12.5))], yfront=-3.8,
        back=True, extra=EXTRA, human=(0, 0, 0.45))
def TrainTower():
    p = M("TrainTower", extra=EXTRA)
    fan, prize, tint = p.x["Fan"], p.x["Prize"], p.x["Tint"]

    # ---- 1. wind vent: dark well floor, gold sloped apron (8 segments), tint lip, glow ring, five slats
    p.m.cyl(3.5 * OCT, 0.16, at=(0, 0, 0.0), pal="well", sides=8)
    lo, li, gap = 3.8, 3.38, 0.05
    Lo, Li = 2 * lo * math.tan(math.pi / 8) - gap, 2 * li * math.tan(math.pi / 8) - gap
    for k in range(8):
        with p.pet.at((0, 0, 0), (0, 0, 45 * k)):
            # outer face -0.1..0.1, top slopes up to 0.42 at the inner edge; inner face shortened for the mitre
            p.m.blk((Lo, lo - li, 0.52), (0, -(lo + li) / 2, 0.16), pal="gold", bev=0.08,
                    front=(1, 0.2 / 0.52, -0.16), back=(Li / Lo, 1))
    tint.ring(3.2 * OCT, 3.46 * OCT, 0.5, at=(0, 0, 0.22), pal="tint", sides=8, a0=22.5)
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

    # ---- 2. fan under the slats (z 0.13..0.32), shroud ring keeps its bbox centred on the origin
    fan.blk((0.9, 0.9, 0.2), (0, 0, 0.22), rot=(0, 0, 45), pal="gold", bev=0.0)
    fan.ring(2.5, 2.62, 0.12, at=(0, 0, 0.22), sides=20, pal="goldD")
    blade = [(0.3, -0.15), (2.3, -0.3), (2.55, -0.06), (2.5, 0.22), (0.3, 0.15)]
    for k in range(5):
        with p.pet.at((0, 0, 0.22), (0, 0, 72 * k)):
            fan.prism(blade, 0.06, rot=(12, 0, 0), pal="white", axis="z")

    # ---- 4. mast foot (stepped gold, corner posts with light studs), duct to the vent
    p.B((-1.7, FY - 1.7, 0.0), (1.7, FY + 1.7, 0.62), "gold", bev=0.12)
    for s in p.sides():
        for sy in (-1, 1):
            cy = FY + sy * 1.5
            p.B((1.14, cy - 0.36, 0.02), (1.86, cy + 0.36, 0.78), "goldD", bev=0.1)
            p.g.cyl(0.17, 0.1, at=(1.5, cy, 0.8), pal="white", sides=8)
    p.B((-1.3, FY - 1.3, 0.56), (1.3, FY + 1.3, 1.0), "gold", bev=0.1)
    p.B((-1.0, FY - 1.0, 0.95), (1.0, FY + 1.0, 1.25), "goldD", bev=0.08)
    p.g.prism(S.star_pts(5, 0.22, 0.1), 0.1, at=(0, FY - 1.32, 0.78), pal="white", axis="y")
    p.B((-0.75, 3.45, -0.06), (0.75, FY - 1.6, 0.3), "goldD", bev=0.08)
    p.G((-0.22, 3.75, 0.26), (0.22, FY - 1.65, 0.34))

    # ---- mast: six bands (two segment lengths each), gold collar + forward height peg at each joint
    g, bl = 0.03, LEN / 6
    for b in range(6):
        s0 = 0.0 if b == 0 else b * bl + g
        sweep(p.m, s0, (b + 1) * bl - g, 6, BANDS[b])
    for b in range(1, 7):
        s = b * bl
        c, t, nr = frame(s)
        ang = -math.degrees(phi(s))
        p.m.blk((wid(s) + 0.18, thick(s) + 0.18, 0.3), tuple(c), rot=(ang, 0, 0), pal="gold", bev=0.06)
        if b < 6:
            d = (-nr + Vector((0, -1, 0))).normalized()
            base = c - nr * (thick(s) / 2)
            rod(p.m, base, base + d * 0.75, 0.13)
            p.g.blk((0.24, 0.24, 0.24), tuple(base + d * 0.8), rot=(ang, 0, 0), pal="white")
    # arm + J hook in the y-z plane (reads from the side; edge-on from the front so it does not cover the prize)
    c, t, nr = frame(LEN)
    ang = -math.degrees(phi(LEN))
    p.m.blk((0.78, 0.72, 1.75), tuple(c + t * 0.8), rot=(ang, 0, 0), pal="gold", bev=0.1)
    # ring local angle a -> world (y, z) = (sin a, -cos a): the arc runs from front-up (-120) down to back (+90)
    p.m.ring(0.21, 0.42, 0.28, at=(0, 0.25, 15.78), rot=(0, 90, 0), sides=14, arc=210, a0=-120, pal="gold")

    # ---- 7. tint pennants on both sides of the mast (z 9..10.6)
    sp = s_at_z(9.8)
    yc = cur(sp)[0]
    for s in p.sides():
        with p.pet.at((0.45, yc, 9.8), (0, -18, 0)):  # swept up like a wing
            tint.prism([(0.0, -0.8), (2.3, -0.25), (2.3, 0.3), (0.0, 0.8)], 0.16, pal="tint", axis="y", bev=0.03)

    # ---- 6. constellation crest: rods from a boss on the mast's upper back to five sockets, neighbour lines
    sr = s_at_z(12.0)
    c, t, nr = frame(sr)
    root = c + nr * (thick(sr) / 2)
    e = Vector((0, 0, 1)).rotation_difference(nr).to_euler("XYZ")
    p.m.cyl(0.4, 0.45, at=tuple(root), rot=tuple(math.degrees(x) for x in e), pal="goldD", sides=8)
    socks = []
    for i, (x, y, z) in enumerate(STARS):
        sk = Vector((x, y + 0.32, z))
        socks.append(sk)
        p.m.cyl(0.52, 0.3, at=tuple(sk), rot=(90, 0, 0), pal="gold", sides=10)
        rod(p.m, root + nr * 0.1, sk + Vector((0, 0.05, 0)), 0.09)
        p.x["Star%dGlow" % (i + 1)].prism(S.star_pts(5, 0.75, 0.36), 0.4, at=(x, y, z), pal="white", axis="y")
    for a, b in zip(socks, socks[1:]):
        rod(p.m, a, b, 0.12)

    # ---- 5. prize star: two crossed chunky gold stars + pale face plates, bbox centred on (0, 0, 14)
    # pale diamond face plates: 4-sided caps keep one broad stud face (a star cap is triangulated)
    for ax, bv in (("y", 0.04), ("x", 0.05)):  # unequal bevels: the two concave bottom chamfers sit at other heights
        prize.prism(S.star_pts(5, 1.4, 0.68), 0.5, at=(0, 0, PRIZE_Z), pal="gold", axis=ax, bev=bv)
        prize.prism([(0, 0.64), (0.64, 0), (0, -0.64), (-0.64, 0)], 0.62, at=(0, 0, PRIZE_Z), pal="pale", axis=ax,
                    bev=0.03)

    # report: object centres and band heights (column side z range)
    for k in ("Fan", "Prize") + tuple("Star%dGlow" % i for i in range(1, 6)):
        vs = p.x[k].verts
        lo_ = [min(v[a] for v in vs) for a in range(3)]
        hi_ = [max(v[a] for v in vs) for a in range(3)]
        print("CENTRE %s %s" % (k, [round((lo_[a] + hi_[a]) / 2, 3) for a in range(3)]))
    for b in range(6):
        ends = (max(0.0, b * bl - g), (b + 1) * bl + g)  # collar to collar
        inner = [(frame(s)[0] - frame(s)[2] * (thick(s) / 2)).z for s in ends]
        print("BAND %d %s column-side z %.2f..%.2f (centreline z %.2f..%.2f)" % (
            b + 1, BANDS[b], inner[0], inner[1], cur(ends[0])[1], cur(ends[1])[1]))
    return p


if __name__ == "__main__":
    H.main(only=["TrainTower"])
