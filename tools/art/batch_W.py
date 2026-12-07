"""batch_W (S4 Wave 2, batch W): section gates, eggs, hub props and the SparkOrb rebuild, on the Wave 1 pipeline.

  "<blender.exe>" -b --factory-startup -P tools/art/batch_W.py -- ArchGate_1 Egg_1 Shrine ...

Same conventions as models.py / artlib.py: 1 Blender m = 1 stud, front = Blender -Y (Roblox -Z), vertex colours only,
SmoothPlastic cartoon colour blocking. Gates (Assets.CorridorProps.ArchGate_<z>, kind "Gate") are mid-air with the
opening centre at the origin: the world builder pivots the bbox centre onto the corridor centre line and fits the
largest side (always the width here) to 190 studs, so every gate keeps its bbox centred on the opening (balanced top
and bottom ornaments; check the BBOX line) and an inside >= 144 x 84. The approach side (what a flying player sees
first) is Blender +Y because the gate's LookVector points along the flight direction; both faces are dressed.
Pickup_SparkOrb here replaces the Wave 1 spec of the same name (raised zig-zag ridge veins instead of painted ones).
Budgets follow the batch brief (gates/props 2500, eggs 1500, pickups 500); audit them with tools/art/ext_W.py.
"""
import math, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import models as M  # noqa: E402

A = M.A
bmesh = A.bmesh
V = A.Vector
clamp01 = M.clamp01

GOLD, GOLD_D, GOLD_L = (246, 196, 70), (204, 146, 44), (255, 228, 128)
WHITE = (248, 248, 250)


# ------------------------------------------------------------------------------------------------- shape helpers

def squircle(a, b_top, n_top=4.0, b_bot=None, n_bot=None, N=48, zc=0.0):
    """Closed CCW outline in (u, v): superellipse with its own top / bottom half-height and exponent."""
    b_bot = b_top if b_bot is None else b_bot
    n_bot = n_top if n_bot is None else n_bot
    pts = []
    for i in range(N):
        t = 2 * math.pi * i / N
        c, s = math.cos(t), math.sin(t)
        b, n = (b_top, n_top) if s >= 0 else (b_bot, n_bot)
        pts.append((a * math.copysign(abs(c) ** (2 / n), c), zc + b * math.copysign(abs(s) ** (2 / n), s)))
    return pts


def offset_poly(pts, d):
    """Mitered outward offset of a closed CCW outline; d is a number or d(i, u, v)."""
    n = len(pts)
    out = []
    for i in range(n):
        p0, p1, p2 = V((*pts[i - 1], 0)), V((*pts[i], 0)), V((*pts[(i + 1) % n], 0))
        e0, e1 = (p1 - p0).normalized(), (p2 - p1).normalized()
        n0, n1 = V((e0.y, -e0.x, 0)), V((e1.y, -e1.x, 0))
        m = (n0 + n1).normalized()
        k = max(0.35, m.dot(n1))
        dd = d(i, pts[i][0], pts[i][1]) if callable(d) else d
        out.append((pts[i][0] + m.x * dd / k, pts[i][1] + m.y * dd / k))
    return out


def banded_ring(loops, depth, colors=None, color=WHITE, y=0.0, wall_in=None, wall_out=None, **kw):
    """Flat frame between closed outlines loops[0] (inner) .. loops[-1] (outer), all CCW with the same point count, in
    the XZ plane, `depth` along Y centred on y. Front and back faces of band k get colors[k]; inner / outer walls get
    wall_in / wall_out (default: the colour of the nearest band)."""
    bm = bmesh.new()
    h = depth / 2
    n = len(loops[0])
    F = [[bm.verts.new((u, y - h, v)) for u, v in lp] for lp in loops]
    B = [[bm.verts.new((u, y + h, v)) for u, v in lp] for lp in loops]
    fc = []
    cols = colors or [color] * (len(loops) - 1)
    for k in range(len(loops) - 1):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((F[k][i], F[k + 1][i], F[k + 1][j], F[k][j]))
            fc.append(cols[k])
            bm.faces.new((B[k][i], B[k][j], B[k + 1][j], B[k + 1][i]))
            fc.append(cols[k])
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((F[0][i], F[0][j], B[0][j], B[0][i]))
        fc.append(wall_in or cols[0])
        bm.faces.new((F[-1][i], B[-1][i], B[-1][j], F[-1][j]))
        fc.append(wall_out or cols[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return A._obj(bm, color, face_colors=fc, **kw)


def frame_ring(inner, outer, depth, color=WHITE, y=0.0, **kw):
    return banded_ring([inner, outer], depth, color=color, y=y, **kw)


def loop_tube(path, r, sides=6, color=WHITE, flat=1.0, phase=0.0, **kw):
    """Closed sweep along a loop in the XZ plane (cross-section: radial x depth)."""
    bm = bmesh.new()
    pts = [V(p) for p in path]
    n = len(pts)
    Y = V((0, 1, 0))
    rings = []
    for i, p in enumerate(pts):
        t = (pts[(i + 1) % n] - pts[i - 1]).normalized()
        side = t.cross(Y).normalized()
        nrm = side.cross(t).normalized()
        rings.append([bm.verts.new(p + side * (math.cos(phase + 2 * math.pi * k / sides) * r)
                                   + nrm * (math.sin(phase + 2 * math.pi * k / sides) * r * flat))
                      for k in range(sides)])
    for i in range(n):
        a, b = rings[i], rings[(i + 1) % n]
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return A._obj(bm, color, **kw)


def xz(pts, y=0.0):
    return [(u, y, v) for u, v in pts]


def band_poly(center, width):
    """Closed polygon of a constant-width band around an open polyline [(u, v)] (for bolts, arcs and straps)."""
    P = [V((u, v, 0)) for u, v in center]
    left, right = [], []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        nrm = V((-t.y, t.x, 0))
        w = width(i) if callable(width) else width
        left.append((p + nrm * w).to_tuple()[:2])
        right.append((p - nrm * w).to_tuple()[:2])
    return left + list(reversed(right))


def zigzag(a, b, n, amp, rng=None, phase=1):
    """Zig-zag polyline from a to b (u, v) with n segments, alternating perpendicular offsets of `amp`."""
    a, b = V((*a, 0)), V((*b, 0))
    d = b - a
    nrm = V((-d.y, d.x, 0)).normalized()
    out = []
    for i in range(n + 1):
        t = i / n
        off = 0.0 if i in (0, n) else amp * (phase if i % 2 else -phase) * (rng.uniform(0.7, 1.2) if rng else 1.0)
        p = a + d * t + nrm * off
        out.append((p.x, p.y))
    return out


def arc_pts(r, a0, a1, n, cx=0.0, cz=0.0):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def star_gem(R, loc, depth=0.0, color=GOLD, dark=GOLD_D, n=5, ratio=0.48, rim=None, rot=(0, 0, 0), start=90.0):
    """Faceted gold star (two-tone facets, rim band) standing in the XZ plane."""
    rim = R * 0.22 if rim is None else rim
    pts = A.star_pts(n, R, R * ratio, start=start)
    ctr = V(loc)

    def facet(c, nn):
        if abs(nn.y) < 0.35:
            return dark
        local = c - ctr
        return color if M.star_parity(local, n, start) == 0 else A.mix(color, dark, 0.55)
    return A.gem2(pts, depth or R * 0.32, depth or R * 0.32, rim=rim, loc=loc, rot=rot, color=color, smooth=False,
                  face_fn=facet)


def sparkle(R, loc, color=WHITE, rot=(0, 0, 0)):
    """Small 4-point sparkle star (16 tris)."""
    return A.gem(A.star_pts(4, R, R * 0.32, start=90), R * 0.25, R * 0.25, loc=loc, rot=rot, color=color, smooth=False)


def bolt_prism(pts, depth, loc=(0, 0, 0), rot=(0, 0, 0), color=(110, 236, 255), core=(240, 252, 255), **kw):
    """Lightning bolt slab: cyan rim, white-hot faces."""
    return A.prism(pts, depth, loc=loc, rot=rot, color=core, side_color=color, sharp=30, **kw)


def outward(bm, centre):
    """Open strips (ridges): flip every face whose normal points back toward `centre`."""
    bm.normal_update()
    for f in bm.faces:
        if f.normal.dot(f.calc_center_median() - centre) < 0:
            f.normal_flip()
    bm.normal_update()


def bbox_report(tag):
    """Print the bbox of the parts built so far (gate balance check: opening centre must be the bbox centre)."""
    xs = [v.co for ob in A.PARTS for v in ob.data.vertices]
    mn = [min(p[i] for p in xs) for i in range(3)]
    mx = [max(p[i] for p in xs) for i in range(3)]
    tris = sum(A.tris_of(ob) for ob in A.PARTS)
    print("BBOX %s x %.1f..%.1f  y %.1f..%.1f  z %.1f..%.1f  centre-z %.2f  width %.1f  tris %d" % (
        tag, mn[0], mx[0], mn[1], mx[1], mn[2], mx[2], (mn[2] + mx[2]) / 2, mx[0] - mn[0], tris))


# ------------------------------------------------------------------------------------------------- gates (2500)
# Opening rule: inside >= 144 x 84 around the origin (flight window 130 x 70 after the world builder's fit to 190).

@M.spec("CorridorProps", "Gate", False, 2500, ["REF-059"])
def ArchGate_1():
    # Breeze Valley: wooden-and-gold torii sky arch, windmill on both faces, posts rooted on floating grass islands.
    WOOD, WOOD_D, WOOD_L = (176, 108, 58), (132, 78, 40), (206, 140, 80)
    GREEN, GREEN_D, DIRT, DIRT_D = (120, 230, 70), (84, 186, 52), (150, 100, 62), (112, 72, 44)
    SAIL, SAIL_S = (252, 250, 240), (226, 234, 226)

    def wood(c, n):
        return WOOD_D if abs(n.z) < 0.5 and abs(n.y) < 0.5 else (WOOD_L if n.z > 0.5 else None)

    for sx in (-1, 1):
        x = sx * 80
        A.box((16, 14, 128), loc=(x + sx * 2, 0, -1), color=WOOD, bevel=1.6, bseg=1, sharp=40, face_fn=wood)
        for z in (-40, 30):
            A.box((19, 17, 3.6), loc=(x + sx * 2, 0, z), color=GOLD, bevel=0.8, bseg=1, sharp=40,
                  face_fn=lambda c, n: GOLD_D if n.z < -0.5 else (GOLD_L if n.z > 0.5 else None))
        # floating grass island under each post (S1 sky islands)
        A.lathe([(0, -93), (5.0, -88), (10.0, -80), (14.0, -71), (16.4, -67), (17.0, -65), (16.6, -62.6),
                 (0, -62.6)], seg=10, loc=(x + sx * 2, 0, 0), colors=[DIRT_D, DIRT_D, DIRT, DIRT, GREEN_D, GREEN, GREEN],
                sharp=45)
        for k in range(3):  # grass tufts
            a = math.radians(60 + 120 * k + sx * 20)
            A.cone(2.2, 0.0, 4.4, loc=(x + sx * 2 + 13 * math.cos(a), 13 * math.sin(a), -61.0), color=GREEN, seg=5,
                   smooth=False)
    # lower sill closes the frame; grass strip on top
    A.box((152, 9, 9), loc=(0, 0, -51), color=WOOD, bevel=1.0, bseg=1, sharp=40, face_fn=wood)
    A.box((150, 9.6, 1.8), loc=(0, 0, -46.2), color=GREEN, bevel=0.6, bseg=1, sharp=40,
          face_fn=lambda c, n: GREEN_D if n.z < 0.5 else None)
    # tie beam (nuki), plaque, then the upswept double top beam
    A.box((176, 9, 8), loc=(0, 0, 48), color=WOOD, bevel=1.0, bseg=1, sharp=40, face_fn=wood)
    A.box((16, 7, 9), loc=(0, 0, 56), color=GOLD, bevel=0.8, bseg=1, sharp=40,
          face_fn=lambda c, n: GOLD_D if abs(n.z) < 0.5 and abs(n.y) < 0.5 else None)
    up = lambda u: 7.0 * (abs(u) / 96.0) ** 3.2
    xs = [-92 + 184 * i / 20 for i in range(21)]
    lower = [(u, 60 + up(u)) for u in xs]
    A.prism(lower + [(u, 66.5 + up(u)) for u in reversed(xs)], 13, color=WOOD, side_color=WOOD_D, sharp=40)
    xs2 = [-98 + 196 * i / 20 for i in range(21)]
    A.prism([(u, 66 + up(u) * 1.15) for u in xs2] + [(u, 75 + up(u) * 1.25) for u in reversed(xs2)], 15,
            color=GREEN, side_color=GREEN_D, sharp=40,
            face_fn=lambda c, n: GREEN_D if n.z < -0.5 else None)
    ue = up(95.5)
    for sx in (-1, 1):  # gold end caps on the top beam
        A.box((5, 16, 11.5), loc=(sx * 95.5, 0, (66 + ue * 1.15 + 75 + ue * 1.25) / 2), rot=(0, sx * -8, 0),
              color=GOLD, bevel=0.8,
              bseg=1, sharp=40, face_fn=lambda c, n: GOLD_D if n.z < -0.5 else None)
    # windmill crest above the top beam: mast + hub, blades on both faces (approach side +Y first)
    HZ = 70.0
    for sy in (1, -1):
        hy = sy * 7.5
        A.lathe([(0, 0), (2.6, 0), (2.6, 3.4), (5.2, 3.4), (5.2, 5.6), (4.0, 7.0), (1.4, 8.2), (0, 8.4)], seg=10,
                loc=(0, hy, HZ), rot=(-90 * sy, 0, 0), colors=[WOOD_D, WOOD_D, GOLD_D, GOLD, GOLD, GOLD_L, GOLD_L],
                sharp=40)
        for k in range(4):
            ang = 45 + 90 * k
            r = math.radians(ang)
            d = V((math.cos(r), 0, math.sin(r)))
            e = V((-math.sin(r), 0, math.cos(r)))
            A.box((26, 1.8, 2.0), loc=V((0, sy * 12.4, HZ)) + d * 16, rot=(0, -ang, 0), color=WOOD_D, sharp=40)
            sail = [(5.5, 0.8), (28.0, 0.8), (28.0, 8.0), (8.0, 6.6)]
            pts = []
            for u, v in sail:
                p = d * u + e * v
                pts.append((p.x, p.z + HZ))
            A.prism(pts, 1.0, loc=(0, sy * 13.3, 0), color=SAIL, side_color=SAIL_S, sharp=40,
                    face_fn=lambda c, n: SAIL_S if abs(n.y) < 0.5 else None)
    bbox_report("ArchGate_1")


RAIN6 = [(255, 110, 150), (255, 170, 90), (255, 232, 96), (120, 222, 130), (100, 190, 255), (172, 140, 255)]


@M.spec("CorridorProps", "Gate", False, 2500, ["REF-067"])
def ArchGate_2():
    # Rainbow Cloudlands: crystal-railed rainbow portal, crystal clusters on top, candy clouds below.
    CRY, CRY_D = (226, 244, 255), (176, 214, 248)
    N = 32
    a0, b0, nn = 82.0, 49.0, 4.5
    loops = [squircle(a0 + 2.3 * k, b0 + 2.3 * k, nn, N=N) for k in range(7)]
    banded_ring(loops, 10, colors=RAIN6, wall_in=RAIN6[0], wall_out=RAIN6[-1], sharp=40)

    def crystal(c, n, base=CRY, k=0.3):  # iridescent facets: pale crystal tinted by facet direction
        h = (math.degrees(math.atan2(n.z + c.z * 0.004, n.x + 0.0001)) % 360) / 60.0
        i = int(h) % 6
        tint = A.mix(RAIN6[i], RAIN6[(i + 1) % 6], h - int(h))
        return A.mix(base, tint, k if n.y < 0 else k + 0.12)

    for r_off, rr in ((0.5, 4.4), (14.3, 4.4)):  # diamond-section crystal rails on both edges of the rainbow
        path = xz(squircle(a0 + r_off, b0 + r_off, nn, N=N))
        loop_tube(path, rr, sides=4, phase=0.0, color=CRY, smooth=False, face_fn=crystal)

    def shard(loc, h, w, tilt, tint):
        base = A.mix(CRY, tint, 0.45)
        A.lathe([(0, 0), (w, h * 0.12), (w * 0.92, h * 0.72), (0, h)], seg=6, loc=loc, rot=(0, tilt, 0), color=base,
                smooth=False, face_fn=lambda c, n: crystal(c, n, base, 0.2))
    # crystal crest along the top: corner clusters, inner pairs and a big faceted keystone
    for sx in (-1, 1):
        for k, (x0, dy, h, w, t) in enumerate(((64, 0, 28, 6.5, 8), (54, 2, 19, 5.0, 30), (73, -2, 17, 4.6, -20),
                                               (61, -4, 12, 4, 18), (30, 0, 15, 4.4, 12), (22, 2, 10, 3.4, 34))):
            shard((sx * x0, dy, 52 if x0 > 40 else 58), h * 1.5, w * 1.3, sx * -t, RAIN6[(k + (0 if sx < 0 else 3)) % 6])
    A.gem2([(0, 24), (14, 7), (11, -14), (0, -20), (-11, -14), (-14, 7)], 8.0, 8.0, rim=6.0, inner=0.5,
           lift=0.1, loc=(0, 0, 70), color=CRY, smooth=False, face_fn=lambda c, n: crystal(c, n, CRY, 0.35))

    def puff_cluster(cx, cz, s, col=WHITE, low=(255, 214, 236)):
        for dx, dz, r in ((0, 0, 9), (-9, -2, 7), (9, -1.5, 7.5), (-4, 5.5, 6.5), (5, 5, 6)):
            A.ellipsoid((r * s, r * s * 0.9, r * s * 0.85), loc=(cx + dx * s, 0, cz + dz * s), color=col, seg=8,
                        rings=5, vert_fn=lambda co, nn, cz=cz: A.mix(low, col, clamp01((co.z - cz + 6 * s) / (14 * s))))
    for sx in (-1, 1):
        puff_cluster(sx * 66, -76, 2.0)
    bbox_report("ArchGate_2")


@M.spec("CorridorProps", "Gate", False, 2500, ["REF-075"])
def ArchGate_3():
    # Thunder Spire: twin copper Tesla towers, gold coil stacks, cyan lightning across the top, dark storm-metal rail.
    COP, COP_D, COP_L = (206, 118, 64), (150, 78, 40), (238, 160, 100)
    SLATE, SLATE_D, CY, CY_W = (64, 70, 92), (40, 44, 62), (60, 220, 255), (226, 250, 255)
    for sx in (-1, 1):
        x = sx * 84
        A.lathe([(0, -84), (15, -84), (16.5, -81), (16.5, -75), (13.5, -73), (13.5, -69), (10.5, -67), (10.5, -64),
                 (8.0, -62.5)], seg=8, loc=(x, 0, 0),
                colors=[SLATE_D, SLATE, CY, SLATE, SLATE, GOLD_D, GOLD, GOLD_L], sharp=40)
        A.lathe([(8.0, -63), (6.8, -30), (6.2, 50)], seg=10, loc=(x, 0, 0), color=COP, sharp=60,
                vert_fn=lambda co, nn: A.mix(COP_D, COP_L, clamp01((co.z + 66) / 90)))
        coil = []
        for k in range(7):  # stacked coil rings
            z = 20 + k * 4.2
            coil += [(6.0, z), (9.6, z + 0.6), (9.6, z + 2.6), (6.0, z + 3.2)]
        cols = []
        for k in range(7):
            cols += [GOLD_D, GOLD if k % 2 == 0 else GOLD_L, GOLD_D, COP_D]
        A.lathe(coil, seg=12, loc=(x, 0, 0), colors=cols[:len(coil) - 1], sharp=50)
        A.lathe([(6.4, 48.0), (7.8, 50.5), (8.4, 56), (7, 61), (4, 64), (0, 65)], seg=12, loc=(x, 0, 0),
                colors=[COP_D, COP, COP_L, COP_L, (255, 214, 170)], sharp=70)  # copper dome
        for k in range(4):  # little sparks off the dome
            a = math.radians(30 + 90 * k)
            bolt_prism([(0, 0), (1.6, 0), (0.6, -2.6), (2.0, -2.6), (-0.8, -7.0), (0.0, -3.6), (-1.2, -3.6)], 1.2,
                       loc=(x + 9 * math.cos(a), 0, 57 + 9 * math.sin(a)), rot=(0, -math.degrees(a) - 90, 0))
    # main arc: thick zig-zag lightning from dome to dome, plus a thinner partner bolt
    rng = random.Random(75)
    top = [(-80, 62), (-58, 72), (-46, 66), (-24, 79), (-10, 72), (6, 84), (22, 73), (40, 80), (56, 68), (80, 62)]
    bolt_prism(band_poly(top, lambda i: 4.4 if 0 < i < len(top) - 1 else 2.4), 5.0, color=(30, 170, 235),
               core=(96, 228, 255))
    low = [(-78, 58), (-60, 61), (-40, 55), (-18, 62), (0, 56), (18, 63), (38, 56), (60, 61), (78, 58)]
    bolt_prism(band_poly(low, 2.0), 3.4, loc=(0, 2.0, 0), color=(30, 170, 235), core=(170, 242, 255))
    # bottom conductor rail: dark storm metal with a cyan glow strip on both faces
    A.box((158, 12, 9), loc=(0, 0, -52), color=SLATE, bevel=1.2, bseg=1, sharp=40,
          face_fn=lambda c, n: SLATE_D if n.z < -0.5 else None)
    for sy in (-1, 1):
        A.box((140, 1.2, 2.6), loc=(0, sy * 6.2, -51), color=CY, sharp=40)
    for sx in (-1, 1):  # bolts hanging under the plinths (balance + storm read)
        bolt_prism([(u * 1.15, v * 1.15) for u, v in M.BOLT], 2.6, loc=(sx * 84, 0, -82), color=CY, core=CY_W)
    del rng
    bbox_report("ArchGate_3")


@M.spec("CorridorProps", "Gate", False, 2500, ["REF-083"])
def ArchGate_4():
    # Starlight Orbit: white sci-fi hex portal, cyan glow lining and light slits, four thruster pods on the diagonals.
    WH, WH_S, PANEL, CY, CY_W, DARK = (242, 246, 252), (204, 214, 230), (176, 194, 220), (70, 220, 255), \
        (210, 250, 255), (44, 56, 84)
    inner = [(84, -18), (84, 18), (66, 48), (-66, 48), (-84, 18), (-84, -18), (-66, -48), (66, -48)]
    lin = offset_poly(inner, 3.0)
    mid = offset_poly(inner, 11.5)
    out = offset_poly(inner, 15.0)
    frame_ring(inner, lin, 9, color=CY, sharp=40,
               vert_fn=lambda co, nn: A.mix(CY, CY_W, 0.55) if abs(co.y) < 2 else None)
    frame_ring(lin, mid, 15, color=WH, sharp=40, face_fn=lambda c, n: WH_S if (abs(n.y) < 0.5) else None)
    frame_ring(mid, out, 9, color=PANEL, sharp=40, face_fn=lambda c, n: WH_S if abs(n.y) < 0.5 else None)
    # glowing slits on every diagonal and on the top / bottom edges, both faces
    for i in range(8):
        p, q = V((*lin[i], 0)), V((*lin[(i + 1) % 8], 0))
        P, Q = V((*mid[i], 0)), V((*mid[(i + 1) % 8], 0))
        a, b = (p + P) / 2, (q + Q) / 2
        L = (b - a).length
        if L < 30:
            continue
        d = (b - a).normalized()
        nrm = V((d.y, -d.x, 0))
        seg = [a + d * (L * 0.16), b - d * (L * 0.16)]
        poly = [(s + nrm * w).to_tuple()[:2] for s, w in ((seg[0], 1.7), (seg[1], 1.7))] + \
               [(s - nrm * w).to_tuple()[:2] for s, w in ((seg[1], 1.7), (seg[0], 1.7))]
        for sy in (-1, 1):
            A.prism(poly, 1.2, loc=(0, sy * 7.6, 0), color=CY, side_color=(40, 170, 220), sharp=30)
    # thruster pods on the four diagonals, nacelles along the flight axis, nozzles both ends
    for sx in (-1, 1):
        for sz in (-1, 1):
            i0 = {(1, 1): 1, (-1, 1): 3, (-1, -1): 5, (1, -1): 7}[(sx, sz)]
            a, b = V((*out[i0], 0)), V((*out[(i0 + 1) % 8], 0))
            m = (a + b) / 2
            d = (b - a).normalized()
            nrm = V((d.y, -d.x, 0))
            c = m + nrm * 5.0
            A.lathe([(0, -19), (5.2, -19), (7.2, -16.5), (7.8, -12), (7.8, -3), (8.2, -2), (8.2, 2), (7.8, 3),
                     (7.8, 12), (7.2, 16.5), (5.2, 19), (0, 19)], seg=12, loc=(c.x, 0, c.y), rot=(90, 0, 0),
                    colors=[DARK, CY, WH, WH, CY, CY, CY, WH, WH, CY, DARK], sharp=40)
            A.box((12, 12, 7), loc=(m.x - nrm.x * 0.5, 0, m.y - nrm.y * 0.5),
                  rot=(0, -math.degrees(math.atan2(d.y, d.x)), 0), color=PANEL, sharp=40)
    # sensor fins top and bottom (balanced)
    for sz in (-1, 1):
        A.prism([(-14, 0), (14, 0), (7, 8), (-7, 8)], 7, loc=(0, 0, sz * (out[2][1] - 0.5)),
                rot=(0 if sz > 0 else 180, 0, 0), color=WH, side_color=WH_S, sharp=30)
        A.box((12, 4.6, 1.2), loc=(0, 0, sz * (out[2][1] + 7.6)), color=CY, sharp=40)
    bbox_report("ArchGate_4")


@M.spec("CorridorProps", "Gate", False, 2500, ["REF-091"])
def ArchGate_5():
    # Lunar Crater: silver portal ring with a glowing lining, a big glowing crescent-moon crest on top flanked by gold
    # stars, and floating cratered moon rocks underneath (balance the crest so the bbox stays centred on the opening).
    LO, HI, RIM, GLOW, GLOW_W = (126, 146, 190), (246, 250, 255), (96, 112, 160), (170, 210, 255), (236, 246, 255)
    MOON, MOON_D, ROCK, ROCK_D, CR = (255, 240, 170), (226, 186, 90), (196, 200, 222), (150, 156, 186), (132, 138, 172)
    N = 40
    inner = squircle(82, 48, 4.0, N=N)
    lining = offset_poly(inner, 3.0)
    band = offset_poly(inner, 9.5)
    rim = offset_poly(inner, 12.5)

    def chrome(co, nn):  # light top-outer, cooler toward the inside and bottom
        r = math.hypot(co.x / 92, co.z / 58)
        return A.mix(LO, HI, clamp01(0.45 + 0.4 * co.z / 60 + 0.8 * (r - 0.95)))
    frame_ring(inner, lining, 11, color=GLOW, sharp=40, vert_fn=lambda co, nn: GLOW_W if abs(co.y) < 1 else None)
    frame_ring(lining, band, 18, color=HI, sharp=40, vert_fn=chrome)
    frame_ring(band, rim, 13, color=RIM, sharp=40)
    top = rim[N // 4][1]
    # crescent moon crest: outer circle minus an offset inner circle, horns up and to the right
    cz = top + 15
    R1, R2, off = 23.0, 18.8, V((8.0, 6.0, 0))
    outer_arc, inner_arc = [], []
    d = off.length
    xa = (d * d + R1 * R1 - R2 * R2) / (2 * d)  # horn tips: where the two circles cross
    ha = math.atan2(math.sqrt(max(0.0, R1 * R1 - xa * xa)), xa)
    base = math.atan2(off.y, off.x)
    for k in range(25):
        t = base + ha + (2 * math.pi - 2 * ha) * k / 24
        outer_arc.append((R1 * math.cos(t), R1 * math.sin(t)))
    p0, p1 = V((*outer_arc[0], 0)), V((*outer_arc[-1], 0))
    tA = math.atan2(p0.y - off.y, p0.x - off.x)
    tB = math.atan2(p1.y - off.y, p1.x - off.x)
    cw = 2 * math.pi - (tA - tB) % (2 * math.pi)  # back from horn B to horn A the short way, inside the outer disc
    for k in range(1, 18):
        t = tB - cw * k / 18
        inner_arc.append((off.x + R2 * math.cos(t), off.y + R2 * math.sin(t)))
    moon = outer_arc + inner_arc
    A.prism(moon, 12, loc=(0, 0, cz), color=MOON, side_color=MOON_D, sharp=40,
            vert_fn=lambda co, nn: A.mix(MOON_D, MOON, clamp01(0.55 + (co.z - cz) / 40 - co.x / 60))
            if abs(nn.y) > 0.5 else None)
    # gold stars along the upper arc on both sides of the moon, sparkles between
    for ang, R in ((30, 10), (50, 12.5), (70, 10.5), (110, 10.5), (130, 12.5), (150, 10)):
        i = int(round(ang / 360 * N)) % N
        u, v = rim[i]
        nn = V((u / 94, v / 60, 0)).normalized()
        star_gem(R, (u + nn.x * (R * 0.45), 0, v + nn.y * (R * 0.45)), rot=(0, (ang - 90) * 0.25, 0))
    for ang, dd in ((40, 15), (60, 17), (120, 17), (140, 15)):
        i = int(round(ang / 360 * N)) % N
        u, v = rim[i]
        nn = V((u / 94, v / 60, 0)).normalized()
        sparkle(4.8, (u + nn.x * dd, 0, v + nn.y * dd), color=(255, 240, 170))
    # floating moon rocks under the ring (cratered, flat-shaded)
    bot = rim[3 * N // 4][1]
    for x, dz, r, rot in ((0, -24, 16, (20, 10, 30)), (-34, -14, 12, (0, 40, 10)), (34, -15, 12.5, (30, 0, 60))):
        c = V((x, 0, bot + dz))
        A.ico((r, r * 0.85, r * 0.8), loc=c, rot=rot, color=ROCK, subdiv=1, smooth=False,
              face_fn=lambda cc, nn: ROCK_D if nn.z < -0.3 else (ROCK if nn.z < 0.4 else (214, 218, 236)))
        for sy in (-1, 1):
            A.ellipsoid((r * 0.28, 0.6, r * 0.24), loc=c + V((r * 0.15, sy * r * 0.72, r * 0.05)), color=CR, seg=8,
                        rings=4)
    bbox_report("ArchGate_5")


@M.spec("CorridorProps", "Gate", False, 2500, ["REF-099"])
def ArchGate_6():
    # Zodiac Nebula: white-gold arch with a magenta starry band, white pillars with nebula panels, big gold star on top.
    MAG, MAG_D, NEB, IVORY, IVORY_S = (238, 70, 200), (150, 40, 150), (96, 44, 150), (250, 246, 236), (222, 214, 200)
    N = 40
    inner = squircle(82, 54, 3.2, b_bot=46, n_bot=8.0, N=N)
    gi = offset_poly(inner, 2.4)
    m1 = offset_poly(inner, 8.0)
    m2 = offset_poly(inner, 13.6)
    go = offset_poly(inner, 16.0)

    def nebula(co, nn):  # magenta to deep violet, lighter toward the outside
        r = math.hypot(co.x / 100, co.z / 70)
        w = 0.5 + 0.5 * math.sin(co.x * 0.09 + co.z * 0.05)
        return A.mix(A.mix(NEB, MAG_D, w), MAG, clamp01((r - 0.82) * 3.0))
    frame_ring(inner, gi, 12, color=GOLD, sharp=40, face_fn=lambda c, n: GOLD_D if abs(n.y) < 0.5 else None)
    banded_ring([gi, m1, m2], 9, colors=[MAG, MAG], sharp=40, vert_fn=nebula)
    frame_ring(m2, go, 12, color=IVORY, sharp=40, face_fn=lambda c, n: GOLD if abs(n.y) < 0.5 else None)
    # white pillars with gold capitals / bases and a nebula inset panel on both faces
    for sx in (-1, 1):
        x = sx * 91
        A.box((14, 17, 86), loc=(x, 0, -18), color=IVORY, bevel=1.2, bseg=1, sharp=40,
              face_fn=lambda c, n: IVORY_S if abs(n.x) > 0.5 else None)
        for z, h, w in ((27, 5, 17.5), (-62, 6, 17.5), (-67.5, 5, 19)):
            A.box((w, w + 1, h), loc=(x, 0, z), color=GOLD, bevel=0.9, bseg=1, sharp=40,
                  face_fn=lambda c, n: GOLD_D if n.z < -0.5 else (GOLD_L if n.z > 0.5 else None))
        for sy in (-1, 1):
            A.box((9, 1.2, 62), loc=(x, sy * 8.6, -18), color=MAG, sharp=40, vert_fn=nebula)
            sparkle(2.4, (x - 1.5, sy * 9.6, 0), rot=(0, 0, 0))
            sparkle(1.8, (x + 2.0, sy * 9.6, -26))
            sparkle(2.1, (x - 1.0, sy * 9.6, -40))
    # white sparkles across the starry band (both faces)
    for k, ang in enumerate((25, 50, 75, 100, 128, 155, 200, 340)):
        i = int(round(ang / 360 * N)) % N
        u, v = (gi[i][0] + m2[i][0]) / 2, (gi[i][1] + m2[i][1]) / 2
        for sy in (-1, 1):
            sparkle(4.6 if k % 2 else 3.4, (u, sy * 5.0, v))
    # crown: big gold star on a small gold mount; pendant star under the sill balances it
    top = go[N // 4][1]
    A.lathe([(0, 0), (9, 0), (7, 3), (3, 6)], seg=8, loc=(0, 0, top - 1.5), color=GOLD, sharp=40)
    star_gem(17, (0, 0, top + 15), color=(255, 214, 72), dark=GOLD_D)
    bot = go[3 * N // 4][1]
    A.lathe([(3, -4), (7, -1.5), (9, 0), (0, 0)], seg=8, loc=(0, 0, bot + 1.0), color=GOLD, sharp=40)
    A.box((2.2, 2.2, 12), loc=(0, 0, bot - 8), color=GOLD_D, sharp=40)
    star_gem(13, (0, 0, bot - 23), color=(255, 214, 72), dark=GOLD_D, start=-90)
    bbox_report("ArchGate_6")


# ------------------------------------------------------------------------------------------------- eggs (1500)
# Grounded, bottom-centre pivot, ~6 studs tall (world builder fits the largest side to 4): height stays the largest side.

EGG_H, EGG_R = 6.0, 2.25


def egg_profile(n=14, H=EGG_H, R=EGG_R, k=0.13):
    prof = [(0.0, 0.0)]
    for i in range(1, n):
        ph = math.pi * i / n
        prof.append((R * math.sin(ph) * (1 + k * math.cos(ph)), H * (1 - math.cos(ph)) / 2))
    prof.append((0.0, H))
    return prof


def egg_r(z, H=EGG_H, R=EGG_R, k=0.13):
    """Egg radius at height z (inverse of the profile parameter)."""
    ph = math.acos(max(-1.0, min(1.0, 1 - 2 * z / H)))
    return R * math.sin(ph) * (1 + k * math.cos(ph))


def egg_surface(z, ang, lift=0.0):
    r = egg_r(z) + lift
    return V((r * math.cos(ang), r * math.sin(ang), z))


def egg_normal_rot(z, ang):
    """Euler degrees turning a part's local -Y onto the egg's outward normal at (z, ang)."""
    dz = 0.02
    dr = (egg_r(z + dz) - egg_r(z - dz)) / (2 * dz)
    n = V((math.cos(ang), math.sin(ang), -dr)).normalized()
    return M.facing(n), n


def egg_body(vert_fn=None, colors=None, color=WHITE, n=14, seg=18):
    return A.lathe(egg_profile(n), seg=seg, colors=colors, color=color, vert_fn=vert_fn)


def grad_z(lo, hi, z0=0.0, z1=EGG_H):
    return lambda co, nn: A.mix(lo, hi, clamp01((co.z - z0) / (z1 - z0)))


FRONT = -math.pi / 2  # egg angle facing Blender -Y (the model front)


@M.spec("Eggs", "Egg", True, 1500, ["REF-059", "REF-061"])
def Egg_1():
    # Breeze Valley: cream-to-mint egg, grass-green zig-zag crown around the base, leaf spots, tiny white wings.
    CREAM, MINT, GREEN, GREEN_D = (252, 250, 236), (196, 240, 188), (120, 222, 70), (84, 180, 52)
    egg_body(vert_fn=grad_z(CREAM, MINT, 1.0, 6.0))
    for k in range(12):  # grass crown: alternating tall / short blades hugging the lower egg
        ang = 2 * math.pi * k / 12
        h = 1.5 if k % 2 == 0 else 1.1
        rot, nn = egg_normal_rot(0.9, ang)
        p = egg_surface(0.9, ang, 0.1)
        tri = [(-0.62, 0), (0.62, 0), (0.0, h)]
        A.prism(tri, 0.28, loc=p, rot=rot, color=GREEN, side_color=GREEN_D, sharp=30)
    A.lathe([(egg_r(0.35) + 0.08, 0.35), (egg_r(1.0) + 0.1, 1.0)], seg=18, color=GREEN)  # band under the blades
    for z, ang, s in ((3.4, FRONT + 0.5, 0.55), (4.6, FRONT - 0.6, 0.42), (2.6, FRONT - 1.3, 0.45),
                      (3.9, FRONT + 2.2, 0.5), (2.8, FRONT + 3.3, 0.5), (4.9, FRONT + 1.4, 0.36)):
        rot, nn = egg_normal_rot(z, ang)
        A.ellipsoid((s, 0.08, s * 0.75), loc=egg_surface(z, ang, -0.02), rot=rot, color=(150, 226, 110), seg=8,
                    rings=4)
    for sx in (-1, 1):  # little white wings (sky egg), kept inside the egg's height
        for i, (dz, L, tilt) in enumerate(((0.0, 1.1, 30), (-0.42, 0.95, 48), (-0.8, 0.75, 64))):
            t = math.radians(tilt)
            root = V((sx * (EGG_R - 0.25), 0.55, 3.7 + dz))
            d = V((sx * math.cos(t), 0.25, math.sin(t))).normalized()
            A.ellipsoid((L / 2, 0.14, 0.3), loc=root + d * (L / 2), rot=(0, -sx * tilt, -sx * 14), color=WHITE, seg=8,
                        rings=4, vert_fn=lambda co, nn, root=root, d=d, L=L: A.mix(
                            WHITE, (214, 238, 252), clamp01(((co - root).dot(d) / L - 0.5) / 0.5)))


@M.spec("Eggs", "Egg", True, 1500, ["REF-067", "REF-069"])
def Egg_2():
    # Rainbow Cloudlands: white egg with crisp rainbow stripes across the middle, candy-cloud puffs around the base.
    prof = egg_profile(16)
    # stripes = profile segments 5..10 (bottom white, rainbow middle, white top)
    cols = [WHITE] * 4 + [(255, 150, 190), (255, 192, 120), (255, 238, 120), (150, 232, 160), (130, 200, 255),
                          (196, 168, 255)] + [WHITE] * 6
    A.lathe(prof, seg=20, colors=cols[:len(prof) - 1], sharp=80)
    for k in range(7):
        ang = 2 * math.pi * k / 7 + 0.3
        r = 0.72 if k % 2 else 0.86
        p = egg_surface(0.75, ang, 0.1)
        A.ico((r, r, r * 0.85), loc=p, color=WHITE, subdiv=2, smooth=True,
              vert_fn=lambda co, nn: A.mix((255, 206, 232), WHITE, clamp01(co.z / 1.4)))
    sparkle(0.6, egg_surface(4.9, FRONT + 0.55, 0.12), color=(255, 236, 120), rot=(0, 0, 0))


@M.spec("Eggs", "Egg", True, 1500, ["REF-075", "REF-076"])
def Egg_3():
    # Thunder Spire: storm-slate egg, raised cyan lightning band around the waist, gold bolt emblem on the front.
    SL, SL_L, CY, CY_W = (52, 58, 84), (98, 110, 150), (60, 220, 255), (220, 250, 255)
    egg_body(vert_fn=grad_z(SL, SL_L, 0.0, 6.0))
    n = 18
    path = []
    for i in range(n):
        ang = 2 * math.pi * i / n
        z = 2.9 + (0.42 if i % 2 else -0.42)
        path.append(egg_surface(z, ang, 0.02).to_tuple())
    # closed zig-zag ridge: loop_tube works in XZ; build the band directly instead
    bm = bmesh.new()
    rows = []
    for i, p in enumerate(path):
        P = V(p)
        out = V((P.x, P.y, 0)).normalized()
        rows.append([bm.verts.new(P + V((0, 0, 0.17))), bm.verts.new(P + out * 0.2),
                     bm.verts.new(P - V((0, 0, 0.17)))])
    for i in range(n):
        a, b = rows[i], rows[(i + 1) % n]
        bm.faces.new((a[0], a[1], b[1], b[0]))
        bm.faces.new((a[1], a[2], b[2], b[1]))
    outward(bm, V((0, 0, 2.9)))
    A._obj(bm, CY, sharp=60, vert_fn=lambda co, nn: CY_W if math.hypot(co.x, co.y) > egg_r(co.z) + 0.12 else None)
    rot, nn = egg_normal_rot(4.3, FRONT)
    p = egg_surface(4.3, FRONT, 0.0)
    bolt = [(0, 0.9), (0.5, 0.9), (0.15, 0.1), (0.55, 0.1), (-0.35, -1.1), (-0.05, -0.2), (-0.45, -0.2)]
    A.prism([(u * 1.1, v * 1.1) for u, v in bolt], 0.3, loc=p - nn * 0.05, rot=rot, color=(255, 222, 70),
            side_color=(214, 150, 30), sharp=30)
    for ang, z in ((FRONT + 1.6, 1.7), (FRONT + 3.2, 4.4), (FRONT - 1.7, 1.9)):
        rot, nn = egg_normal_rot(z, ang)
        A.prism([(u * 0.6, v * 0.6) for u, v in bolt], 0.22, loc=egg_surface(z, ang, -0.03), rot=rot, color=CY_W,
                side_color=CY, sharp=30)


@M.spec("Eggs", "Egg", True, 1500, ["REF-083", "REF-082"])
def Egg_4():
    # Starlight Orbit: white sci-fi egg with a blue cap and panel seam, tilted cyan orbit ring, tiny stars.
    WH, CAP, CAP_D, CY, CY_D = (244, 248, 252), (70, 160, 255), (40, 110, 220), (90, 224, 255), (40, 160, 230)
    prof = egg_profile(16)
    cols = [CAP_D, CAP_D] + [WH] * 8 + [CY, WH, WH, CAP, CAP, CAP]
    A.lathe(prof, seg=20, colors=cols[:len(prof) - 1], sharp=80)
    A.ring_band(EGG_R + 0.12, EGG_R + 0.62, 0.24, seg=28, loc=(0, 0, 2.75), rot=(90 - 16, 0, 12), color=CY,
                vert_fn=lambda co, nn: A.mix(CY_D, CY, clamp01(0.5 + 0.5 * nn.z)))
    for z, ang in ((4.7, FRONT + 0.6), (1.6, FRONT - 0.9), (3.9, FRONT + 2.6)):
        rot, nn = egg_normal_rot(z, ang)
        sparkle(0.45, egg_surface(z, ang, 0.02), color=(255, 236, 140), rot=rot)


@M.spec("Eggs", "Egg", True, 1500, ["REF-091", "REF-093"])
def Egg_5():
    # Lunar Crater: pale silver-blue moon egg with crater dimples and a glowing crescent emblem.
    LO, HI, CR, CR_RIM, MOON = (150, 162, 196), (236, 240, 252), (128, 138, 172), (206, 212, 232), (255, 236, 150)
    egg_body(vert_fn=grad_z(LO, HI, 0.0, 5.8))
    for z, ang, s in ((1.6, FRONT + 0.7, 0.62), (2.3, FRONT - 0.9, 0.45), (4.9, FRONT - 0.5, 0.4),
                      (3.0, FRONT + 1.9, 0.58), (4.3, FRONT + 2.8, 0.45), (1.9, FRONT + 3.6, 0.55),
                      (3.6, FRONT - 2.2, 0.5)):
        rot, nn = egg_normal_rot(z, ang)
        p = egg_surface(z, ang, 0.0)
        A.ellipsoid((s * 1.12, 0.1, s * 1.0), loc=p + nn * 0.02, rot=rot, color=CR_RIM, seg=10, rings=4)
        A.ellipsoid((s * 0.8, 0.1, s * 0.72), loc=p + nn * 0.045, rot=rot, color=CR, seg=8, rings=4)
    rot, nn = egg_normal_rot(3.6, FRONT)
    outer = arc_pts(1.2, 60, 300, 12)
    inner = arc_pts(0.95, 285, 75, 12, cx=0.45)
    A.prism(outer + inner, 0.3, loc=egg_surface(3.6, FRONT, -0.02), rot=rot, color=MOON, side_color=(232, 196, 90),
            sharp=40)


@M.spec("Eggs", "Egg", True, 1500, ["REF-099", "REF-101"])
def Egg_6():
    # Zodiac Nebula: magenta-to-violet nebula egg, gold waist band, white star speckles, gold star on the front.
    MAG, PUR, NEB = (255, 96, 214), (88, 48, 160), (150, 60, 190)
    prof = egg_profile(16)

    def neb(co, nn):
        t = clamp01(co.z / 6.0)
        w = 0.5 + 0.5 * math.sin(3.0 * math.atan2(co.y, co.x) + co.z * 1.3)
        return A.mix(A.mix(PUR, NEB, w * 0.6), MAG, t ** 1.2)
    A.lathe(prof, seg=20, color=MAG, vert_fn=neb, sharp=80)
    A.lathe([(egg_r(2.05) + 0.12, 2.05), (egg_r(2.25) + 0.16, 2.25), (egg_r(2.75) + 0.16, 2.75),
             (egg_r(2.95) + 0.12, 2.95)], seg=20, colors=[GOLD_D, GOLD, GOLD_D], sharp=40)
    rot, nn = egg_normal_rot(4.1, FRONT)
    star_gem(0.85, egg_surface(4.1, FRONT, 0.12), depth=0.22, rim=0.18, rot=rot)
    for z, ang, s in ((5.0, FRONT + 0.9, 0.36), (3.6, FRONT - 1.0, 0.42), (1.4, FRONT + 0.4, 0.38),
                      (4.4, FRONT + 2.3, 0.46), (1.7, FRONT + 2.9, 0.4), (3.4, FRONT + 3.9, 0.44),
                      (5.2, FRONT - 2.0, 0.34)):
        rot, nn = egg_normal_rot(z, ang)
        sparkle(s, egg_surface(z, ang, 0.03), rot=rot)


# ------------------------------------------------------------------------------------------------- hub props (2500)

@M.spec("Props", "Prop", True, 2500, ["REF-029"])
def Shrine():
    # Training Shrine: octagonal sky-stone dais with inlaid gold rings, teal obelisk, twin gold energy swirls, crystal.
    ST, ST_S, TEAL, TEAL_D, TEAL_L, CRY = (238, 240, 246), (204, 210, 224), (60, 206, 200), (34, 150, 160), \
        (150, 240, 232), (190, 250, 255)
    A.lathe([(0, 0), (6.2, 0), (6.2, 0.9), (5.9, 1.05), (5.4, 1.05), (5.4, 1.75), (5.0, 1.9), (4.4, 1.9),
             (3.7, 1.9), (3.1, 1.9), (2.4, 1.9), (1.8, 1.9), (0, 1.9)], seg=8,
            colors=[ST_S, ST, GOLD, GOLD_D, ST, GOLD, GOLD, TEAL_D, GOLD, TEAL_D, GOLD_L, TEAL], sharp=30)
    # obelisk: hexagonal, tapered, gold collars
    A.lathe([(1.75, 1.85), (1.75, 2.6), (1.35, 2.75), (1.05, 8.4), (1.4, 8.6), (1.4, 9.1), (0.9, 9.4), (0, 9.5)],
            seg=6, colors=[GOLD, GOLD_D, TEAL, GOLD_D, GOLD, GOLD_D, GOLD], sharp=30,
            vert_fn=lambda co, nn: A.mix(TEAL_D, TEAL_L, clamp01((co.z - 2.6) / 6.0)) if 2.7 < co.z < 8.45 else None)
    # floating crystal above the obelisk
    A.lathe([(0, 10.2), (1.3, 11.6), (1.15, 12.6), (0, 14.0)], seg=6, color=CRY, smooth=False,
            face_fn=lambda c, n: A.mix(TEAL_L, CRY, 0.5 + 0.5 * math.sin(math.atan2(n.y, n.x) * 3)))
    # two counter-wound gold energy swirls rising around the obelisk
    for k, col in enumerate((GOLD, GOLD_L)):
        path, radii = [], []
        n = 34
        for i in range(n + 1):
            t = i / n
            ang = 2 * math.pi * (1.5 * t) + math.pi * k
            r = 3.6 - 1.4 * t
            path.append((r * math.cos(ang), r * math.sin(ang), 2.3 + 7.2 * t))
            radii.append(0.42 * math.sin(math.pi * min(1.0, t * 1.1 + 0.05)) + 0.06)
        A.tube(path, radii, sides=5, color=col, cap=True,
               vert_fn=lambda co, nn, col=col: A.mix(col, (255, 250, 220), clamp01((co.z - 6) / 4)))
    # four gold orbs on short posts at the dais corners
    for k in range(4):
        a = math.radians(45 + 90 * k)
        x, y = 4.7 * math.cos(a), 4.7 * math.sin(a)
        A.lathe([(0, 1.85), (0.45, 1.85), (0.38, 2.6), (0.55, 2.75), (0, 2.8)], seg=6, loc=(x, y, 0), color=ST,
                sharp=30)
        A.ico(0.72, loc=(x, y, 3.4), color=GOLD, subdiv=1,
              vert_fn=lambda co, nn: A.mix(GOLD_D, GOLD_L, clamp01(0.5 + 0.6 * nn.z)))


@M.spec("Props", "Prop", True, 2500, ["REF-030"])
def WingShopArch():
    # Wing Shop: sky-stone arch (blue pillars, gold keystone) on a white platform, three display stands with wings.
    SKY, SKY_D, SKY_L, ST, ST_S = (150, 204, 244), (104, 164, 222), (196, 228, 252), (244, 246, 250), (210, 216, 228)
    A.box((25, 17, 0.5), loc=(0, 1.0, 0.25), color=GOLD, bevel=0.15, bseg=1, sharp=40,
          face_fn=lambda c, n: GOLD_D if n.z < 0.5 else None)
    A.box((24, 16, 0.5), loc=(0, 1.0, 0.7), color=ST, bevel=0.15, bseg=1, sharp=40,
          face_fn=lambda c, n: ST_S if n.z < 0.5 else None)
    AY = -5.0  # arch line near the front edge
    for sx in (-1, 1):
        x = sx * 8.2
        A.box((4.2, 4.2, 1.4), loc=(x, AY, 1.6), color=GOLD, bevel=0.2, bseg=1, sharp=40,
              face_fn=lambda c, n: GOLD_D if n.z < 0.5 else None)                                   # plinth
        A.box((3.0, 3.0, 10.6), loc=(x, AY, 7.5), color=SKY, bevel=0.25, bseg=1, sharp=40,
              face_fn=lambda c, n: SKY_D if abs(n.x) > 0.5 else None)                                # pillar
        A.box((0.9, 0.24, 8.2), loc=(x, AY - 1.55, 7.4), color=GOLD, sharp=40)                        # gold inlay
        A.box((0.9, 0.24, 8.2), loc=(x, AY + 1.55, 7.4), color=GOLD, sharp=40)
        A.box((4.2, 4.0, 1.2), loc=(x, AY, 13.0), color=GOLD, bevel=0.2, bseg=1, sharp=40,
              face_fn=lambda c, n: GOLD_D if n.z < -0.5 else None)                                   # capital
    # arch band (blue) with a gold inner rim, centred on z 13.4
    outer = arc_pts(10.1, 0, 180, 18, cz=13.3)
    inner = arc_pts(6.6, 180, 0, 18, cz=13.3)
    A.prism(outer + inner, 2.6, loc=(0, AY, 0), color=SKY, side_color=SKY_D, sharp=40,
            vert_fn=lambda co, nn: A.mix(SKY, SKY_L, clamp01((co.z - 14) / 9)) if abs(nn.y) > 0.5 else None)
    A.prism(arc_pts(7.1, 0, 180, 18, cz=13.3) + arc_pts(6.2, 180, 0, 18, cz=13.3), 3.2, loc=(0, AY, 0), color=GOLD,
            side_color=GOLD_D, sharp=40)
    A.gem2([(0, 3.0), (2.9, 0.9), (1.8, -2.4), (-1.8, -2.4), (-2.9, 0.9)], 1.1, 1.1, rim=2.4, inner=0.55, lift=0.1,
           loc=(0, AY, 23.2), color=GOLD, smooth=False,
           face_fn=lambda c, n: GOLD_D if abs(n.y) < 0.35 else (GOLD_L if n.z > 0.2 else None))     # keystone
    # three display stands behind the arch with floating wing pairs (starter white-gold, pastel, electric)
    for k, (base, tip) in enumerate((((252, 248, 236), (246, 198, 84)), ((255, 214, 236), (176, 160, 255)),
                                     ((200, 240, 255), (60, 200, 255)))):
        x = (k - 1) * 6.0
        y = 3.6
        A.lathe([(0, 0.95), (2.1, 0.95), (2.1, 1.3), (1.6, 1.5), (1.35, 2.7), (1.9, 2.9), (1.9, 3.25), (0, 3.25)],
                seg=10, loc=(x, y, 0), colors=[GOLD, GOLD_D, ST, ST, GOLD, GOLD, (90, 230, 220)], sharp=40)
        for sx in (-1, 1):
            for i, (ang, L, w) in enumerate(((24, 3.1, 0.66), (0, 2.7, 0.6), (-24, 2.2, 0.52))):
                t = math.radians(ang)
                root = V((x + sx * 0.4, y + 0.2, 5.4 - 0.4 * i))
                d = V((sx * math.cos(t), 0.0, math.sin(t)))
                A.ellipsoid((L / 2, 0.16, w), loc=root + d * (L / 2), rot=(0, -sx * ang, 0), color=base, seg=8,
                            rings=4, vert_fn=lambda co, nn, root=root, d=d, L=L, base=base, tip=tip: A.mix(
                                base, tip, clamp01(((co - root).dot(d) / L - 0.45) / 0.45)))


@M.spec("Props", "Prop", True, 2500, ["REF-054"])
def DailyChest():
    # Sky-gold treasure chest: light-blue body and domed lid, chunky gold frame, gold padlock on the front (-Y).
    BLUE, BLUE_D, BLUE_L, KEY = (120, 196, 246), (78, 150, 218), (186, 228, 255), (70, 44, 24)
    W, D, H = 5.2, 3.6, 2.5
    z0 = 0.35
    A.box((W - 0.2, D - 0.2, H), loc=(0, 0, z0 + H / 2), color=BLUE, sharp=40,
          vert_fn=lambda co, nn: A.mix(BLUE_D, BLUE, clamp01((co.z - z0) / H)) if abs(nn.z) < 0.5 else None)
    lid_r = D / 2
    lid = [(lid_r * math.cos(math.radians(a)), lid_r * math.sin(math.radians(a))) for a in range(0, 181, 15)]
    A.prism(lid, W - 0.2, loc=(0, 0, z0 + H), rot=(0, 0, 90), color=BLUE, sharp=40,
            vert_fn=lambda co, nn: A.mix(BLUE, BLUE_L, clamp01((co.z - z0 - H) / lid_r)))
    gold = lambda c, n: GOLD_D if n.z < -0.5 else (GOLD_L if n.z > 0.6 else None)
    A.box((W + 0.5, D + 0.5, 0.5), loc=(0, 0, z0 + 0.15), color=GOLD, bevel=0.12, bseg=1, sharp=40, face_fn=gold)
    A.box((W + 0.42, D + 0.42, 0.42), loc=(0, 0, z0 + H - 0.1), color=GOLD, bevel=0.1, bseg=1, sharp=40, face_fn=gold)
    for sx in (-1, 1):
        for sy in (-1, 1):  # corner posts
            A.box((0.6, 0.6, H), loc=(sx * (W / 2 - 0.15), sy * (D / 2 - 0.15), z0 + H / 2), color=GOLD, sharp=40,
                  face_fn=gold)
            A.box((0.8, 0.8, 0.3), loc=(sx * (W / 2 - 0.25), sy * (D / 2 - 0.25), 0.15), color=GOLD_D, sharp=40)
        cap = [((lid_r + 0.16) * math.cos(math.radians(a)), (lid_r + 0.16) * math.sin(math.radians(a)))
               for a in range(0, 181, 15)]
        A.prism(cap, 0.55, loc=(sx * (W / 2 - 0.1), 0, z0 + H), rot=(0, 0, 90), color=GOLD, sharp=40, face_fn=gold)
        A.prism(cap, 0.42, loc=(sx * 1.05, 0, z0 + H - 0.02), rot=(0, 0, 90), color=GOLD, sharp=40, face_fn=gold)
        A.box((0.42, D + 0.12, H), loc=(sx * 1.05, 0, z0 + H / 2), color=GOLD, sharp=40, face_fn=gold)
    # padlock straddling the lid seam
    ly = -(D / 2 + 0.28)
    A.tube([(-0.32, ly, 3.05), (-0.32, ly, 3.4), (-0.15, ly, 3.62), (0.15, ly, 3.62), (0.32, ly, 3.4),
            (0.32, ly, 3.05)], [0.1] * 6, sides=6, color=(210, 214, 224))
    A.box((1.2, 0.5, 1.15), loc=(0, ly, 2.6), color=GOLD, bevel=0.14, bseg=1, sharp=40,
          face_fn=lambda c, n: GOLD_L if n.y < -0.5 else GOLD_D)
    A.prism([(0, 0.22), (0.13, 0.12), (0.07, -0.05), (0.11, -0.32), (-0.11, -0.32), (-0.07, -0.05), (-0.13, 0.12)],
            0.08, loc=(0, ly - 0.25, 2.62), color=KEY, sharp=30)


# ------------------------------------------------------------------------------------------------- SparkOrb (500)

@M.spec("CorridorProps", "CorridorProp", False, 500, ["REF-076"])
def Pickup_SparkOrb():
    # Rebuild (Wave 1 NEEDS_MESH_POLISH): electric-blue orb with RAISED zig-zag lightning ridges radiating from four
    # glowing nodes, plus three small outward spark bolts. Ridge = triangular prism hugging the surface (4 tris/step);
    # each vein steps 0.25 rad along a great circle with alternating +-0.11 rad side offsets (sharp ~40 degree kinks).
    BASE1, BASE2, CORE, VEIN, VEIN_E = (34, 116, 236), (104, 204, 255), (214, 246, 255), (240, 252, 255),         (120, 226, 255)
    R = 2.8
    rng = random.Random(76)
    nodes = [V(n).normalized() for n in ((0.0, -1.0, 0.15), (0.0, 1.0, -0.2), (-0.95, 0.1, 0.6), (0.9, 0.15, -0.55))]

    def body(co, n):
        p = co.normalized()
        blot = math.sin(3.1 * p.x + 1.3) * math.sin(2.7 * p.y + 0.4) * math.sin(3.3 * p.z + 2.1)
        col = A.mix(BASE1, BASE2, clamp01(0.5 + 0.9 * blot))
        glow = max(p.dot(nd) for nd in nodes)  # bright plasma core around each vein node
        return A.mix(col, CORE, clamp01((glow - 0.8) / 0.2))
    A.ellipsoid((R, R, R), color=BASE1, seg=12, rings=8, vert_fn=body)

    def ridge(points, w0=0.15, h0=0.17):
        bm = bmesh.new()
        rows = []
        n = len(points)
        for i, p in enumerate(points):
            nrm = p.normalized()
            t = (points[min(i + 1, n - 1)] - points[max(i - 1, 0)]).normalized()
            side = t.cross(nrm).normalized()
            f = 1.0 - (i / (n - 1)) ** 1.6 * 0.8
            base = nrm * (R - 0.05)
            rows.append([bm.verts.new(base + side * w0 * f), bm.verts.new(nrm * (R + h0 * f)),
                         bm.verts.new(base - side * w0 * f)])
        for a, b in zip(rows, rows[1:]):
            bm.faces.new((a[0], b[0], b[1], a[1]))
            bm.faces.new((a[1], b[1], b[2], a[2]))
        outward(bm, V((0, 0, 0)))
        return A._obj(bm, VEIN, smooth=False, vert_fn=lambda co, nn: VEIN if co.length > R + 0.05 else VEIN_E)

    for node in nodes:
        base_dir = node.orthogonal().normalized()
        for k in range(3):
            d = base_dir.copy()
            d.rotate(A.Matrix.Rotation(2 * math.pi * k / 3 + rng.uniform(-0.35, 0.35), 3, node))
            axis = node.cross(d).normalized()  # great circle from the node along d
            pts = [node * R]
            for s in range(1, 6):
                q = A.Matrix.Rotation(0.25 * s, 3, axis) @ node
                side = (0.11 if s % 2 else -0.11) * rng.uniform(0.8, 1.2)
                q = A.Matrix.Rotation(side, 3, q.cross(axis).normalized()) @ q if s < 5 else q
                pts.append(q.normalized() * R)
            ridge(pts)
    small = [(0, 0), (0.5, 0), (0.22, -0.8), (0.62, -0.8), (-0.16, -2.0), (0.06, -1.05), (-0.32, -1.05)]
    for deg in (40, 160, 280):
        a = math.radians(deg)
        dd = (math.cos(a), math.sin(a))
        e = (-dd[1], dd[0])
        bx, bz = dd[0] * 2.7, dd[1] * 2.7
        A.prism([(bx + e[0] * u - dd[0] * v, bz + e[1] * u - dd[1] * v) for u, v in small], 0.55, color=VEIN,
                side_color=VEIN_E, sharp=30)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:]
    M.run(argv)
