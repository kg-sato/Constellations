"""hub_pad: the hub launch pad (HubLaunchPad), a stud-brick hero prop built on the hub_stations pipeline.

  "<blender.exe>" -b --factory-startup -P tools/art/hub_pad.py -- [views]

Writes assets/models/HubProps/HubLaunchPad.glb (+ .blend, hub_pad.json), runs the hub_stations checks and with
"views" renders qa/hub_props/HubLaunchPad_views.png.
Frame: origin = pad centre on the floor, -Y = the approach side, +Y = the launch direction. Walkable tops the game's
colliders match: outer ring r 14-18 at z 0.70, middle ring r 10-14 at z 1.10, deck r < 10 at z 1.40 (inlays at most
0.12 proud, round = 32 sides). Objects: HubLaunchPad (stone, gold, blue), HubLaunchPadCoreGlow (star gem in the deck
centre, tinted by launch power in game), HubLaunchPadTrimGlow (16 dashes per level + the wing leading edges).
Every horizontal face has its own height (or no overlap) so nothing is coplanar: that is what z-fights in Roblox.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hub_stations as H  # noqa: E402
from hub_stations import M, S  # noqa: E402

H.JSON_NAME = "hub_pad.json"
H.PAL.update({"grout": (112, 124, 170), "deep": (40, 78, 196), "sky": (150, 215, 255)})
EXTRA = ("CoreGlow", "TrimGlow", "WingL", "WingR", "WingLGlow", "WingRGlow")  # Day 20: each wing its own object, so it flaps in game
YMID = -1.295  # bbox y-centre: tongue front -21.5, kick band 32-gon top vertex 19 * sin(84.375) = 18.91
SEG = 11.25    # one side of the 32-gon
FOOT_A = 22.5  # wing foot angle (a tile centre; the gold strip and middle-ring star line up with it)


def around(p, angs, fn):
    """fn(a) in the frame at each angle: the right half (cos > 0) is built once and mirrored, angles on the y axis
    once, so the mirror check holds exactly"""
    for _s in p.sides():
        for a in angs:
            if math.cos(math.radians(a)) > 1e-6:
                fn(a)
    for a in angs:
        if abs(math.cos(math.radians(a))) <= 1e-6:
            fn(a)


def radial(p, a):
    """frame turned to angle a: local x = outward, local y = tangential (counter-clockwise)"""
    return p.pet.at((0, 0, 0), (0, 0, a))


def wedge(part, r0, r1, a, z0, z1, pal, gap=0.07, bev=0.04):
    """one 32-gon wedge tile centred on angle a, its sides pulled in by gap / 2 (grout)"""
    pts = []
    for r, sg in ((r0, -1), (r0, 1), (r1, 1), (r1, -1)):
        t = math.radians(a) + sg * (math.radians(SEG / 2) - gap / 2 / r)
        pts.append((r * math.cos(t), r * math.sin(t)))
    part.prism(pts, z1 - z0, at=(0, 0, (z0 + z1) / 2), pal=pal, axis="z", bev=bev)


def chevron(W, H_, T, e=0.0):
    """chevron outline pointing +y, tip at (0, 0); e grows it outward by e on every edge (the gold border)"""
    k = e * math.hypot(W, H_) / W
    Wg, Hg, Tg = W + e, H_ * (W + e) / W, T + 2 * k
    return [(0, k), (Wg, k - Hg), (Wg, k - Hg - Tg), (0, k - Tg), (-Wg, k - Hg - Tg), (-Wg, k - Hg)]


def chevron_inlay(p, y, W, H_, T, e, z, blue="hub"):
    """gold-edged blue chevron with its tip at (0, y); z = the surface it sits on"""
    p.m.prism([(u, v + y) for u, v in chevron(W, H_, T, e)], 0.13, at=(0, 0, z + 0.0), pal="gold", axis="z")
    p.m.prism([(u, v + y) for u, v in chevron(W, H_, T)], 0.13, at=(0, 0, z + 0.03), pal=blue, axis="z")


# ------------------------------------------------------------------------------------------------ the wing

# leading edge (the gold arm) in the wing plane: u = along the pad tangent (+ = toward +Y), v = up; it rises from the
# foot, bows forward and hooks back at the wrist, where the long primaries fan up to the wing tip
ARM = [(-1.0, -0.5), (-0.8, 3.2), (-0.2, 6.6), (0.9, 9.3), (2.4, 10.9)]
# feather rows: palette, x centre (+ = away from the pad), tilt about the chord, thickness, width,
# [(arm fraction of the root, angle from straight up toward +u, length)]: a fan from nearly flat at the root to
# steep at the wrist; outer row longest, inner row the short coverts
ROWS = [
    ("white", 0.33, 3.0, 0.5, 1.9, [(0.12, 92, 3.6), (0.30, 82, 5.6), (0.48, 68, 7.0), (0.66, 52, 7.4),
                                     (0.80, 37, 6.3), (0.93, 22, 4.0)]),
    ("hub", 0.0, 0.0, 0.5, 1.75, [(0.21, 87, 3.5), (0.39, 75, 4.6), (0.57, 60, 5.0), (0.73, 45, 4.8),
                                  (0.87, 30, 3.5)]),
    ("sky", -0.32, -3.0, 0.45, 1.6, [(0.26, 84, 2.4), (0.46, 68, 3.0), (0.64, 52, 3.2), (0.82, 36, 2.8)]),
]


def arm_at(s):
    """point at arc-length fraction s of ARM, plus the unit back normal (+u side) there"""
    segs = [(ARM[i], ARM[i + 1]) for i in range(len(ARM) - 1)]
    lens = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in segs]
    d = s * sum(lens)
    for (a, b), L in zip(segs, lens):
        if d <= L or (a, b) == segs[-1]:
            t = d / L
            du, dv = (b[0] - a[0]) / L, (b[1] - a[1]) / L
            return (a[0] + du * L * t, a[1] + dv * L * t), (dv, -du)
        d -= L


def bar(part, p, a, b, w, t, pal, bev=0.12, ext=0.25, off=0.0):
    """block from a to b in the wing plane (x = thickness t, width w across), its centre line moved by off to the
    front (-) or back (+)"""
    du, dv = b[0] - a[0], b[1] - a[1]
    L = math.hypot(du, dv)
    with p.pet.at((0, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2), (-math.degrees(math.atan2(du, dv)), 0, 0)):
        part.blk((t, w, L + 2 * ext), at=(0, off, 0), pal=pal, bev=bev)


def feather(p, root, tip, x, t, w, pal):
    """one feather brick from root to tip with a two-step tip cut on its lower edge; local +y = lower edge"""
    du, dv = tip[0] - root[0], tip[1] - root[1]
    L = math.hypot(du, dv)
    with p.pet.at((x, root[0], root[1]), (-math.degrees(math.atan2(du, dv)), 0, 0)):
        Lm = L - 0.95
        p.m.blk((t, w, Lm + 0.5), at=(0, 0, (Lm - 0.5) / 2), pal=pal, bev=0.1)
        p.m.blk((t - 0.08, w * 0.66, 0.65), at=(0, -w * 0.12, Lm + 0.225), pal=pal, bev=0.06)
        p.m.blk((t - 0.16, w * 0.34, 0.5), at=(0, -w * 0.2, L - 0.25), pal=pal, bev=0.0)


def wing(p):
    """right wing in the foot frame (x = outward, y = tangent, z = up), leaning 14 degrees outward"""
    tg = p.x["TrimGlow"]
    with p.pet.at((19.45, 0, 1.5), (0, 14, 25)):
        for pal, xc, tilt, t, w, fs in ROWS:
            with p.pet.at((0, 0, 0), (0, tilt, 0)):
                for i, (s, phi, L) in enumerate(fs):
                    (u, v), n = arm_at(s)
                    u, v = u + 0.35 * n[0], v + 0.35 * n[1]
                    tip = (u + L * math.sin(math.radians(phi)), v + L * math.cos(math.radians(phi)))
                    feather(p, (u, v), tip, xc + 0.035 * i, t, w, pal)
        for i in range(len(ARM) - 1):
            a, b = ARM[i], ARM[i + 1]
            bar(p.m, p, a, b, 0.8, 1.5 if i % 2 == 0 else 1.42, "gold")
            # the glow strip runs along the front face of the arm, 0.17 proud
            bar(tg, p, a, b, 0.2, 0.52 if i % 2 == 0 else 0.48, "white", bev=0.0, ext=0.15, off=-0.47)
        for u, v in ARM[1:-1]:
            p.m.cyl(0.5, 1.64, at=(0, u, v), rot=(0, 90, 0), pal="goldD", sides=8)
        a, b = ARM[-2], ARM[-1]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        p.m.spike((0, b[0] - 0.1 * d[0], b[1] - 0.1 * d[1]), (0, b[0] + 1.3 * d[0], b[1] + 1.3 * d[1]), 1.3, 0.7,
                  pal="gold", sides=4)


def foot(p):
    """gold stud foot hugging the skirt (in the foot frame), with a blue star plate on its outer face"""
    p.B((18.15, -2.75, 0.05), (20.75, 2.75, 0.5), "goldD", bev=0.1)
    h = p.B((18.35, -2.55, 0.38), (20.55, 2.55, 1.2), "gold", bev=0.12)
    p.m.studs(h, "top", pitch=0.7, r=0.2, ht=0.12, skip=lambda i, j, nu, nv: 0 < j < nv - 1)
    p.B((18.75, -1.6, 1.1), (20.15, 1.6, 1.62), "goldD", bev=0.1)
    p.B((20.5, -1.3, 0.48), (20.66, 1.3, 1.08), "hub", bev=0.0)
    p.m.prism(S.star_pts(5, 0.42, 0.18), 0.12, at=(20.68, 0, 0.78), pal="gold", axis="x")


# ------------------------------------------------------------------------------------------------ the pad

@H.prop(16000, (49, 15.6, 41), YMID, (80, 235, 255), zones=[((-13, -13, 1.6), (13, 13, 40))], sym=True, back=True,
        extra=EXTRA, human=(0, 0, 1.4))
def HubLaunchPad():
    p = M("HubLaunchPad", extra=EXTRA)
    tg, core = p.x["TrimGlow"], p.x["CoreGlow"]
    tiles = [SEG * k for k in range(32)]
    corners = [SEG / 2 + SEG * k for k in range(32)]
    dashes = [SEG + 2 * SEG * k for k in range(16)]

    def under_tongue(a, r, lim):
        return math.sin(math.radians(a)) < 0 and abs(r * math.cos(math.radians(a))) < lim

    # 1. foundation skirt: dark-gold kick band, pale stone wall, blue panels between gold corner blocks
    p.m.cyl(19.0, 0.24, at=(0, 0, 0.12), pal="goldD", sides=32, r2=18.6)
    p.m.cyl(17.95, 0.47, at=(0, 0, 0.335), pal="stone", sides=32)

    def corner(a):
        if not under_tongue(a, 18.0, 6.9):
            with radial(p, a):
                p.B((17.72, -0.3, 0.16), (18.3, 0.3, 0.66), "gold", bev=0.08)

    def panel(a):
        if not under_tongue(a, 18.0, 6.0) and abs(a - FOOT_A) > 1 and abs(a - (180 - FOOT_A)) > 1:
            with radial(p, a):
                p.B((17.83, -1.38, 0.27), (18.05, 1.38, 0.53), "hub", bev=0.0)
    around(p, corners, corner)
    around(p, tiles, panel)

    # 3a. outer ring (top 0.70): two rows of checker stone wedges on dark grout, gold rivets on the grout lines
    p.m.cyl(17.9, 0.11, at=(0, 0, 0.575), pal="grout", sides=32)

    def outer_tile(a):
        k = round(a / SEG) % 32
        wedge(p.m, 14.06, 15.97, a, 0.58, 0.70, ("stone", "stoneD")[k % 2])
        wedge(p.m, 16.03, 17.98, a, 0.58, 0.70, ("stoneD", "stone")[k % 2])
    around(p, tiles, outer_tile)

    def rivet(a):
        with radial(p, a):
            p.m.cyl(0.22, 0.17, at=(16.0, 0, 0.72), pal="gold", sides=6)
    around(p, corners, rivet)

    # 3b. middle ring (top 1.10): deep blue, thin gold edge lines, eight gold stars
    p.m.cyl(14.0, 0.6, at=(0, 0, 0.8), pal="deep", sides=32)
    p.m.ring(13.72, 13.94, 0.1, at=(0, 0, 1.09), pal="gold", sides=32, a0=SEG / 2)
    p.m.ring(10.06, 10.28, 0.1, at=(0, 0, 1.09), pal="gold", sides=32, a0=SEG / 2)

    def mid_star(a):
        with radial(p, a):
            p.m.prism(S.star_pts(5, 0.8, 0.34, start=0), 0.14, at=(12.0, 0, 1.10), pal="gold", axis="z")
    around(p, [22.5 + 45 * k for k in range(8)], mid_star)

    # 3c. deck (top 1.40): pale tiles round a compass medallion, three gold-edged chevrons toward +Y
    p.m.cyl(10.0, 0.48, at=(0, 0, 1.09), pal="stone", sides=32)
    p.m.cyl(9.92, 0.1, at=(0, 0, 1.305), pal="grout", sides=32)

    def deck_tile(a):
        k = round(a / SEG) % 32
        wedge(p.m, 5.9, 9.97, a, 1.30, 1.40, ("white", "stone")[k % 2])  # one row: a sunburst round the medallion
    around(p, tiles, deck_tile)
    p.m.cyl(5.62, 0.12, at=(0, 0, 1.34), pal="white", sides=32)
    p.m.ring(5.55, 5.88, 0.08, at=(0, 0, 1.40), pal="gold", sides=32, a0=SEG / 2)
    p.m.ring(4.35, 4.52, 0.07, at=(0, 0, 1.395), pal="gold", sides=32, a0=SEG / 2)
    p.m.ring(2.5, 2.9, 0.13, at=(0, 0, 1.405), pal="gold", sides=32, a0=SEG / 2)

    def long_point(a):
        with radial(p, a):
            p.m.prism([(2.7, 0), (3.35, 1.05), (5.15, 0), (3.35, -1.05)], 0.14, at=(0, 0, 1.39), pal="gold",
                      axis="z", bev=0.04)
            p.m.prism([(2.85, 0), (3.45, 0.34), (5.0, 0), (3.45, -0.34)], 0.08, at=(0, 0, 1.45), pal="goldD", axis="z")

    def short_point(a):
        with radial(p, a):
            p.m.prism([(2.75, 0), (3.2, 0.78), (4.1, 0), (3.2, -0.78)], 0.13, at=(0, 0, 1.38), pal="hub", axis="z",
                      bev=0.04)
            p.m.prism([(2.9, 0), (3.3, 0.26), (3.95, 0), (3.3, -0.26)], 0.07, at=(0, 0, 1.445), pal="sky", axis="z")
    around(p, [0, 90, 180, 270], long_point)
    around(p, [45, 135, 225, 315], short_point)
    for y in (7.3, 8.35, 9.4):
        chevron_inlay(p, y, 2.4, 1.0, 0.6, 0.14, 1.405)

    # 4. CoreGlow: faceted 8-point star gem flush in the deck centre (top 1.56)
    core.prism(S.star_pts(8, 2.42, 1.3, start=90), 0.29, at=(0, 0, 1.415), pal="white", axis="z", taper=0.6)

    # 2. approach tongue on -Y: two steps (tops 0.35, 0.70), gold nosings and side curbs, blue chevrons
    p.B((-6.05, -21.5, 0.0), (6.05, -21.25, 0.17), "goldD", bev=0.0)
    p.B((-5.97, -21.44, 0.04), (5.97, -19.6, 0.35), "stone", bev=0.08)
    rim = [(18 * math.cos(math.radians(a)), 18 * math.sin(math.radians(a))) for a in corners]
    back = sorted([q for q in rim if q[1] < 0 and abs(q[0]) < 6], key=lambda q: -q[0])
    (x0, y0), (x1, y1) = min(((q, r) for q, r in zip(rim, rim[1:] + rim[:1]) if q[0] < 6 <= r[0] and q[1] < 0),
                             key=lambda qr: qr[0][1])
    yc = y0 + (y1 - y0) * (6 - x0) / (x1 - x0)
    step2 = [(-6, -19.75), (6, -19.75), (6, yc)] + back + [(-6, yc)]
    p.m.prism(step2, 0.67, at=(0, 0, 0.365), pal="stone", axis="z")
    p.B((-5.75, -21.48, 0.28), (5.75, -21.3, 0.40), "gold", bev=0.0, uvflat=True)
    p.B((-5.75, -19.8, 0.62), (5.75, -19.6, 0.76), "gold", bev=0.0, uvflat=True)
    chevron_inlay(p, -20.08, 3.4, 0.6, 0.42, 0.12, 0.35)
    chevron_inlay(p, -18.3, 3.4, 0.6, 0.42, 0.12, 0.70)
    for _s in p.sides():
        c1 = p.B((5.8, -21.47, 0.01), (6.5, -19.55, 0.46), "gold", bev=0.08)
        c2 = p.B((5.78, -19.62, 0.02), (6.52, -17.3, 0.80), "gold", bev=0.08)
        p.m.studs(c1, "top", pitch=0.62, r=0.17, ht=0.1, grid=(1, 3))
        p.m.studs(c2, "top", pitch=0.62, r=0.17, ht=0.1, grid=(1, 4))

    # 5. TrimGlow: 16 dashes just inside the outer edge of each level (0.35 wide, 0.05 proud)
    def dash(a):
        with radial(p, a):
            tg.blk((0.35, 1.8, 0.15), at=(17.5, 0, 0.675), pal="white")
            tg.blk((0.35, 1.5, 0.15), at=(13.45, 0, 1.075), pal="white")
            tg.blk((0.35, 1.2, 0.14), at=(9.55, 0, 1.38), pal="white")
    around(p, dashes, dash)

    # 6. launch wings on gold stud feet, tied to the deck by a gold strip toward the middle-ring star
    for _s in p.sides():
        with radial(p, FOOT_A):
            p.B((14.12, -0.28, 0.62), (18.0, 0.28, 0.77), "gold", bev=0.0, uvflat=True)
            foot(p)
            # Day 20 (owner on the canvas: "the models themselves should have a animation"): the wing and its glow strip
            # go to their own objects; HubAmbience flaps them about the foot
            m0, tg0, side = p.m, p.x["TrimGlow"], "WingR" if _s > 0 else "WingL"
            p.m, p.x["TrimGlow"] = p.x[side], p.x[side + "Glow"]
            wing(p)
            p.m, p.x["TrimGlow"] = m0, tg0
    return p


if __name__ == "__main__":
    H.main(only=["HubLaunchPad"])
