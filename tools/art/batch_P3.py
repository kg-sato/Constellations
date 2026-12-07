"""batch_P3 (S4 Wave 2): Section 6 Zodiac Nebula pets and the six buyable wing tiers, built with artlib + models.

  "<blender.exe>" -b --factory-startup -P tools/art/batch_P3.py -- GalaxyShark FeatherStarter ...

Pets: GalaxyShark (Epic), CosmicLion (Legendary), StarlightPhoenix (Mythic), NebulaDragon (Secret): grounded,
bottom-centre pivot, < 1,500 tris, Zodiac Nebula palette (deep purple, magenta, gold) with more craft per rarity.
Wings: FeatherStarter (tier 1, OVERRIDES the Wave 1 spec in models.py: layered feather rows replace the flat oval),
PrismFeathers, ThunderWings, AeroJets, LunarShards, GalaxyWings: mid-air, < 2,000 tris, built around the UpperTorso
centre at the origin (character faces Blender -Y, so the back is +Y) and returning attach_origin like Wave 1.
Conventions (front = Blender -Y, 1 m = 1 stud, vertex colours only) are in artlib's docstring.
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh  # noqa: E402
import models as M  # noqa: E402

A = M.A
V = A.Vector
clamp01 = M.clamp01


# ---------------------------------------------------------------- shared helpers

def h01(c):
    """Deterministic 0..1 hash of a point (star speckle placement)."""
    v = math.sin(c[0] * 12.9898 + c[1] * 78.233 + c[2] * 37.719) * 43758.5453
    return v - math.floor(v)


def blob(r, loc=(0, 0, 0), rot=(0, 0, 0), deform=None, color=(255, 255, 255), seg=12, rings=8, **kw):
    """UV sphere scaled by r, with deform(unit co) -> unit co applied before scaling (eggs, tapered bodies)."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    if deform:
        for v in bm.verts:
            v.co = V(deform(V(v.co)))
    A._xf(bm, scale=r)
    A._xf(bm, loc, rot)
    return A._obj(bm, color, **kw)


def sparkle(p, n, s=0.12, color=(255, 255, 255)):
    """Tiny star gem lying on a surface point p with normal n: 4-point diamond (8 tris), 8-point star (16) if s >= 0.14."""
    pts = [(0, s * 1.6), (s * 0.55, 0), (0, -s * 1.6), (-s * 0.55, 0)]
    pts = [(0, s * 1.6), (s * 0.45, s * 0.45), (s * 1.6, 0), (s * 0.45, -s * 0.45), (0, -s * 1.6), (-s * 0.45, -s * 0.45),
           (-s * 1.6, 0), (-s * 0.45, s * 0.45)] if s >= 0.14 else pts
    A.gem(pts, s * 0.5, 0.02, loc=V(p) + V(n) * 0.02, rot=M.facing(V(n)), color=color, smooth=False)


def ell_point(C, R, d):
    """Surface point + normal of ellipsoid C, R in unit direction d (pre-normalised)."""
    d = V(d).normalized()
    k = 1.0 / math.sqrt((d.x / R[0]) ** 2 + (d.y / R[1]) ** 2 + (d.z / R[2]) ** 2)
    p = V(C) + d * k
    n = V(((p.x - C[0]) / R[0] ** 2, (p.y - C[1]) / R[1] ** 2, (p.z - C[2]) / R[2] ** 2)).normalized()
    return p, n


def ramp(cols, t):
    t = clamp01(t) * (len(cols) - 1)
    i = min(int(t), len(cols) - 2)
    return A.mix(cols[i], cols[i + 1], t - i)


def feather(sx, root, ang, L, w, y, shape, colA, colB, t0=0.45, depth=0.16, sweep=0.0, rim=None, lift=0.0, cols=None):
    """One flat feather blade for the RIGHT-wing layout mirrored by sx. root (x, z) and ang (degrees from +X toward +Z)
    are right-wing values; shape = [(u, v)] with u in -0.5..0.5 (x width) and v in 0..1 (x length). Colour runs colA ->
    colB from t0 to the tip; rim darkens the side band. lift pushes the tip toward +Y (cupped rows)."""
    a = math.radians(ang)
    d = (math.cos(a), math.sin(a))
    e = (-d[1], d[0])
    pts = [(root[0] + d[0] * v * L + e[0] * u * w, root[1] + d[1] * v * L + e[1] * u * w) for u, v in shape]
    if sx < 0:
        pts = [(-x, z) for x, z in reversed(pts)]
    Z = A.Matrix.Rotation(math.radians(sx * sweep), 3, "Z")
    r3 = Z @ V((sx * root[0], 0.0, root[1])) + V((0, y, 0))
    d3 = Z @ V((sx * d[0], 0.0, d[1]))

    def fn(co, n):
        t = clamp01((co - r3).dot(d3) / L)
        c = ramp(cols, t) if cols else A.mix(colA, colB, clamp01((t - t0) / max(1e-3, 1.0 - t0)))
        if rim and abs(n.y) < 0.5:
            c = A.mix(c, rim, 0.55)
        return c
    rx, rz = sx * root[0], root[1]
    bend = (lambda u, v: lift * ((u - rx) ** 2 + (v - rz) ** 2) / (L * L)) if lift else None
    A.prism(pts, depth, loc=(0, y, 0), rot=(0, 0, sx * sweep), color=colA, vert_fn=fn, sharp=40, bend=bend)


def eye_cheap(C, R, dx, z, s=1.0):
    """models.eye with lighter highlights (108 vs 132 tris per eye) for tri-tight pets."""
    for sx in (-1, 1):
        p, n = M.on_ell(C, R, C[0] + sx * dx, z)
        rot = M.facing(n)
        Mx = A.Euler(tuple(math.radians(a) for a in rot), "XYZ").to_matrix()
        A.ellipsoid((0.34 * s, 0.14 * s, 0.4 * s), loc=p, rot=rot, color=M.IRIS, seg=8, rings=6,
                    vert_fn=lambda co, nn, p=p: A.mix(M.IRIS, M.IRIS_LO, clamp01(-(co.z - p.z) / (0.4 * s) - 0.15)))
        A.ellipsoid((0.11 * s, 0.06 * s, 0.11 * s), loc=p + Mx @ V((-0.1 * s, -0.115 * s, 0.14 * s)), rot=rot,
                    color=M.WHITE_HL, seg=5, rings=3)
        A.ellipsoid((0.05 * s, 0.04 * s, 0.05 * s), loc=p + Mx @ V((0.11 * s, -0.105 * s, -0.14 * s)), rot=rot,
                    color=M.WHITE_HL, seg=4, rings=2)


def decal(outline, surf, color=(255, 255, 255), off=0.05, thick=0.3, rings=(0.66, 0.33), **kw):
    """Patch hugging a front-facing surface: outline [(u, v)] in the XZ plane (star-shaped from its centroid),
    surf(u, v) -> y of the surface. Front = triangle fan with inner rings `off` proud of the surface (so the patch bends
    with it instead of cutting a chord through it), back = flat cap `thick` inside."""
    bm = bmesh.new()
    n = len(outline)
    cu, cv = sum(u for u, _ in outline) / n, sum(v for _, v in outline) / n

    def P(u, v, d):
        return bm.verts.new((u, surf(u, v) - d, v))
    rs = [[P(cu + (u - cu) * k, cv + (v - cv) * k, off) for u, v in outline] for k in (1.0,) + tuple(rings)]
    c = P(cu, cv, off)
    back = [P(u, v, -thick) for u, v in outline]
    for a, b in zip(rs, rs[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((rs[-1][i], rs[-1][j], c))
        bm.faces.new((rs[0][j], rs[0][i], back[i], back[j]))
    cap = bm.faces.new(list(reversed(back)))
    bmesh.ops.triangulate(bm, faces=[cap], quad_method="BEAUTY", ngon_method="EAR_CLIP")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return A._obj(bm, color, **kw)


ROUND = [(-0.5, 0.0), (0.5, 0.0), (0.55, 0.5), (0.45, 0.8), (0.2, 0.96), (-0.15, 1.0), (-0.42, 0.86), (-0.55, 0.55)]
BLADE = [(-0.5, 0.0), (0.5, 0.0), (0.5, 0.55), (0.12, 1.0), (-0.5, 0.62)]


def arm_point(path, t):
    """Point along a polyline path [(x, z)] at fraction t of its length, plus the unit tangent."""
    seglen = [math.dist(a, b) for a, b in zip(path, path[1:])]
    s = t * sum(seglen)
    for i, ((a, b), l) in enumerate(zip(zip(path, path[1:]), seglen)):
        if s <= l or i == len(seglen) - 1:
            k = min(1.0, s / l)
            return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k), ((b[0] - a[0]) / l, (b[1] - a[1]) / l)
        s -= l


def lerp(a, b, t):
    return a + (b - a) * t


def feather_row(sx, path, n, t_rng, ang_rng, L_rng, w, y, shape, colA, colB, sweep, **kw):
    for i in range(n):
        t = lerp(t_rng[0], t_rng[1], i / max(1, n - 1))
        (x, z), _ = arm_point(path, t)
        feather(sx, (x, z), lerp(ang_rng[0], ang_rng[1], t), lerp(L_rng[0], L_rng[1], t), w, y, shape, colA, colB,
                sweep=sweep, **kw)


def arm_tube(sx, path, radii, y, sweep, color, sides=8, vert_fn=None, flat=1.0):
    Z = A.Matrix.Rotation(math.radians(sx * sweep), 3, "Z")
    pts = [Z @ V((sx * x, 0.0, z)) + V((0, y, 0)) for x, z in path]
    A.tube([tuple(p) for p in pts], radii, sides=sides, color=color, vert_fn=vert_fn, flat=flat, ref=(0, 1, 0))


POINT = [(-0.5, 0.0), (0.5, 0.0), (0.52, 0.5), (0.3, 0.82), (0.0, 1.0), (-0.3, 0.82), (-0.52, 0.5)]
CRYSTAL = [(-0.32, 0.0), (0.32, 0.0), (0.5, 0.34), (0.08, 1.0), (-0.5, 0.5)]
BROAD = [(-0.36, 0.0), (0.36, 0.0), (0.5, 0.5), (0.12, 1.0), (-0.5, 0.66)]


def shard(sx, root, ang, L, w, y, cols, sweep=0.0, thick=0.2, rim=0.1, inner=0.0, lift=0.0, shape=CRYSTAL,
          edge=None, face=None, facet=0.0):
    """Faceted crystal blade (artlib.gem2) for the RIGHT-wing layout mirrored by sx: root (x, z), ang degrees from +X
    toward +Z, colour ramp `cols` from root to tip; edge paints the side band (gold trim)."""
    a = math.radians(ang)
    d, e = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    pts = [(root[0] + d[0] * v * L + e[0] * u * w, root[1] + d[1] * v * L + e[1] * u * w) for u, v in shape]
    if sx < 0:
        pts = [(-x, z) for x, z in pts]
    cx, cz = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    Z = A.Matrix.Rotation(math.radians(sx * sweep), 3, "Z")
    ctr = Z @ V((cx, 0.0, cz)) + V((0, y, 0))
    r3 = Z @ V((sx * root[0], 0.0, root[1])) + V((0, y, 0))
    d3 = Z @ V((sx * d[0], 0.0, d[1]))

    def fn(co, n):
        if edge and abs(n.y) < 0.35:
            return edge
        c = ramp(cols, (co - r3).dot(d3) / L)
        if facet:  # crisp two-tone crystal facets: faces turned outward / up catch the light
            c = A.mix(c, (255, 255, 255), facet) if n.x * sx + n.z > 0.1 else A.mix(c, (0, 0, 0), facet * 0.6)
        return face(co, n, c) if face else c
    A.gem2([(x - cx, z - cz) for x, z in pts], thick / 2, thick / 2, rim=rim, inner=inner, lift=lift, loc=ctr,
           rot=(0, 0, sx * sweep), color=cols[0], smooth=False, vert_fn=fn)


# ---------------------------------------------------------------- wings (mid-air, centre pivot, < 2000 tris)

@M.spec("Wings", "Wing", False, 2000, ["REF-034", "REF-035"])
def FeatherStarter():
    # Tier 1 (overrides models.FeatherStarter): three overlapping feather rows with scalloped round tips hang from a
    # rounded arm; warm white with gold tips (WingsConfig Primary / Secondary). Short coverts sit on top (+Y, the side
    # players see from the follow camera), long gold-tipped primaries underneath.
    WARM, CREAM, TIP, TIP_D = (255, 250, 235), (250, 236, 206), (255, 205, 80), (232, 168, 52)
    sweep = 14
    arm = [(0.45, -0.1), (1.25, 1.05), (2.2, 2.05), (3.05, 2.65), (3.6, 2.85)]
    for sx in (-1, 1):
        feather_row(sx, arm, 7, (0.15, 1.0), (-100, -48), (1.9, 2.6), 0.68, 0.7, ROUND, WARM, TIP, sweep, t0=0.5,
                    rim=TIP_D, lift=0.25)
        feather_row(sx, arm, 6, (0.08, 0.9), (-102, -58), (1.4, 1.8), 0.72, 0.86, ROUND, WARM, TIP, sweep, t0=0.62,
                    rim=CREAM, lift=0.15)
        feather_row(sx, arm, 6, (0.04, 0.85), (-104, -68), (0.8, 1.0), 0.76, 1.02, ROUND, WARM, CREAM, sweep,
                    t0=0.3, rim=CREAM)
        arm_tube(sx, arm, [0.26, 0.3, 0.28, 0.24, 0.0], 1.0, sweep, WARM,
                 vert_fn=lambda co, n: TIP if n.z > 0.55 else WARM)
    return {"attach_origin": (0.0, 0.0, 0.0)}



def clasp(w, h, color, trim, gem=None, y=0.62, z=0.2):
    """Centre back clasp joining both wings (tier 2+): bevelled plate with a trim band and an optional gem."""
    A.box((w, 0.36, h), loc=(0, y, z), color=color, bevel=0.12, bseg=1, sharp=35,
          face_fn=lambda c, n: trim if abs(n.y) < 0.6 else None)
    if gem:
        A.gem2(A.star_pts(4, 0.3, 0.17, start=90), 0.16, 0.02, rim=0.08, loc=(0, y + 0.22, z), rot=(0, 0, 180),
               color=gem, smooth=False)


PASTEL = [(255, 150, 206), (255, 176, 120), (255, 226, 100), (130, 228, 168), (116, 196, 255), (178, 146, 255)]


@M.spec("Wings", "Wing", False, 2000, ["REF-037", "REF-038"])
def PrismFeathers():
    # Tier 2: five layered rows of pointed pastel-rainbow feathers (pink coverts on top, then peach, yellow, mint,
    # blue, lavender primaries underneath), each with a pale prism sheen at the tip; white clasp with a lilac gem.
    # Bigger, taller and one row richer than tier 1.
    WHITE = (250, 250, 255)
    sweep = 14
    arm = [(0.5, -0.05), (1.35, 1.25), (2.35, 2.4), (3.3, 3.15), (3.95, 3.45)]
    rows = [  # n, t range, angle range, length range, width, layer y, root colour, tip colour
        (7, (0.14, 1.0), (-100, -40), (2.1, 3.0), 0.64, 0.62, PASTEL[5], PASTEL[4]),
        (7, (0.1, 0.96), (-102, -46), (1.65, 2.35), 0.66, 0.75, PASTEL[4], PASTEL[3]),
        (6, (0.07, 0.9), (-104, -52), (1.2, 1.7), 0.68, 0.88, PASTEL[3], PASTEL[2]),
        (6, (0.05, 0.86), (-105, -58), (0.85, 1.15), 0.7, 1.01, PASTEL[2], PASTEL[1]),
        (6, (0.03, 0.82), (-106, -64), (0.55, 0.75), 0.74, 1.14, PASTEL[0], PASTEL[0]),
    ]
    for sx in (-1, 1):
        for n, tr, ar, lr, w, y, col, tip in rows:
            feather_row(sx, arm, n, tr, ar, lr, w, y, POINT, col, tip, sweep,
                        cols=[col, col, A.mix(tip, (255, 255, 255), 0.35)], rim=A.mix(col, (255, 255, 255), 0.5),
                        lift=0.18)
        arm_tube(sx, arm, [0.18, 0.22, 0.2, 0.16, 0.0], 1.16, sweep, WHITE,
                 vert_fn=lambda co, n: A.mix(PASTEL[0], WHITE, 0.45 if n.z > 0.3 else 0.1))
    clasp(1.1, 0.9, WHITE, (210, 214, 236), gem=PASTEL[5], y=0.7)
    return {"attach_origin": (0.0, 0.0, 0.0)}


BOLT2 = [(0, 0), (1.6, 0), (0.7, -2.6), (1.9, -2.6), (-0.6, -7.0), (0.1, -3.6), (-1.1, -3.6)]


@M.spec("Wings", "Wing", False, 2000, ["REF-040", "REF-041"])
def ThunderWings():
    # Tier 3: starburst of jagged faceted electric shards (deep blue -> cyan -> white tips) in two layers, two
    # yellow-white lightning bolts per wing, navy harness clasp with a cyan gem.
    DEEP, BLUE, CYAN, ICE = (30, 90, 220), (60, 170, 255), (90, 230, 255), (220, 248, 255)
    sweep = 16
    root = (0.55, 0.45)
    back = [(-56, 2.6), (-32, 3.5), (-8, 4.4), (14, 5.1), (34, 5.3), (52, 4.6), (68, 3.4)]
    front = [(-44, 1.9), (-20, 2.7), (4, 3.3), (25, 3.9), (44, 3.8), (62, 2.8)]
    for sx in (-1, 1):
        for i, (ang, L) in enumerate(back):
            shard(sx, (root[0] + 0.1 * i, root[1] + 0.06 * i), ang, L, 0.92, 0.7, [DEEP, BLUE, CYAN, (170, 245, 255)],
                  sweep, thick=0.26, rim=0.1, inner=0.5, lift=0.1, facet=0.16)
        for i, (ang, L) in enumerate(front):
            shard(sx, (root[0] + 0.15 + 0.08 * i, root[1] + 0.1 + 0.05 * i), ang, L, 0.74, 1.0,
                  [DEEP, BLUE, CYAN, ICE], sweep, thick=0.22, rim=0.08, facet=0.16)
        Z = A.Matrix.Rotation(math.radians(sx * sweep), 3, "Z")
        for (bx, bz), sc, ang in (((3.4, 3.9), 0.42, -42), ((4.4, 0.6), 0.33, -74)):
            c = Z @ V((sx * bx, 0.0, bz)) + V((0, 1.16, 0))
            A.prism([(sx * u * sc, v * sc) for u, v in BOLT2], 0.18, loc=c, rot=(0, -sx * ang, sx * sweep),
                    color=(240, 252, 255), side_color=(40, 150, 255), sharp=30)
    clasp(1.2, 1.0, (40, 70, 150), (90, 230, 255), gem=(120, 240, 255))
    return {"attach_origin": (0.0, 0.0, 0.0)}


@M.spec("Wings", "Wing", False, 2000, ["REF-043", "REF-044"])
def AeroJets():
    # Tier 4: sci-fi jet wings. Per side three swept white blades (up, out, down) with cyan glow inlays that show on
    # both faces, a hexagonal thruster pod with a glowing cyan core and a downward nozzle glow; white back plate.
    WHITE, GREY, FRAME, CYAN, GLOW = (245, 248, 255), (196, 206, 224), (84, 100, 132), (60, 210, 255), (200, 248, 255)
    sweep = 12
    blades = [  # outline (right wing x, z), glow inlays (thicker than the blade so they show on both faces), y
        ([(1.0, 0.5), (2.2, 0.25), (6.3, 2.75), (6.0, 3.7), (4.6, 3.55), (1.3, 1.8)],
         [[(1.5, 1.5), (4.6, 3.25), (5.8, 3.35), (5.75, 3.55), (4.55, 3.45), (1.4, 1.7)],
          [(2.4, 0.45), (6.0, 2.65), (6.05, 2.85), (2.3, 0.65)]], 0.95),
        ([(1.8, -0.35), (5.6, 0.55), (6.0, 1.15), (5.0, 1.5), (1.8, 0.9)],
         [[(2.2, 0.72), (4.9, 1.3), (5.6, 1.1), (5.65, 1.25), (4.95, 1.45), (2.2, 0.9)]], 1.12),
        ([(1.3, -0.7), (2.1, -0.35), (5.0, -1.75), (4.8, -2.5), (3.9, -2.35), (1.35, -1.6)],
         [[(1.5, -1.45), (3.9, -2.2), (4.6, -2.3), (4.55, -2.15), (3.95, -2.05), (1.55, -1.3)]], 1.0),
    ]
    for sx in (-1, 1):
        Z = A.Matrix.Rotation(math.radians(sx * sweep), 3, "Z")
        m = lambda pts: [(sx * x, z) for x, z in (pts if sx > 0 else reversed(pts))]
        for outline, inlays, y in blades:  # bevelled armour plate: gem2 rim band + low faceted plateau
            pts = m(outline)
            cx, cz = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
            A.gem2([(x - cx, z - cz) for x, z in pts], 0.12, 0.12, rim=0.3, inner=0.8, lift=0.6,
                   loc=Z @ V((cx, 0.0, cz)) + V((0, y, 0)), rot=(0, 0, sx * sweep), color=WHITE, smooth=False,
                   vert_fn=lambda co, n: GREY if abs(n.y) < 0.5 else (WHITE if abs(n.y) > 0.97 else (232, 238, 250)))
            for inlay in inlays:
                A.prism(m(inlay), 0.5, loc=(0, y, 0), rot=(0, 0, sx * sweep), color=CYAN, side_color=GLOW, sharp=30)
        A.prism(m([(1.2, -1.25), (3.9, -1.75), (4.7, 0.35), (5.0, 2.3), (1.6, 1.7)]), 0.16, loc=(0, 0.84, 0),
                rot=(0, 0, sx * sweep), color=(150, 164, 192), side_color=FRAME, sharp=30)             # inner web
        A.prism(m([(0.85, -0.95), (1.8, -0.8), (2.0, 1.45), (1.4, 1.95), (0.85, 1.4)]), 0.6, loc=(0, 0.88, 0),
                rot=(0, 0, sx * sweep), color=WHITE, side_color=GREY, sharp=30)                   # shoulder block
        A.prism(m([(1.2, -0.6), (1.42, -0.55), (1.62, 1.2), (1.42, 1.38)]), 0.68, loc=(0, 0.88, 0),
                rot=(0, 0, sx * sweep), color=CYAN, side_color=GLOW, sharp=30)
        pod = Z @ V((sx * 1.35, 0.0, 0.45)) + V((0, 1.15, 0))
        A.lathe([(0, -0.4), (1.0, -0.4), (1.1, -0.05), (1.0, 0.34), (0.72, 0.34), (0.62, 0.52), (0, 0.52)], seg=6,
                loc=pod, rot=(-90, 0, sx * sweep + 30), colors=[FRAME, WHITE, WHITE, GREY, CYAN, GLOW], sharp=30)
        A.lathe([(0, 0.0), (0.5, 0.0), (0.36, 0.5), (0, 0.5)], seg=6, loc=pod + V((0, 0.0, -0.95)),
                rot=(180, 0, 30), colors=[FRAME, CYAN, GLOW], sharp=30)                  # nozzle glow
    A.box((1.7, 0.42, 1.5), loc=(0, 0.72, 0.4), color=WHITE, bevel=0.14, bseg=1, sharp=35,
          face_fn=lambda c, n: GREY if abs(n.y) < 0.6 else None)
    A.prism([(-0.45, 0.25), (0.45, 0.25), (0.6, 0.55), (-0.6, 0.55)], 0.5, loc=(0, 0.72, 0.4), color=CYAN, sharp=30)
    A.prism([(-0.45, -0.35), (0.45, -0.35), (0.35, -0.1), (-0.35, -0.1)], 0.5, loc=(0, 0.72, 0.4), color=CYAN,
            sharp=30)
    return {"attach_origin": (0.0, 0.0, 0.0)}


@M.spec("Wings", "Wing", False, 2000, ["REF-046", "REF-047"])
def LunarShards():
    # Tier 5: silver angular frame per side, a fan of floating ice-blue crystal shards (gaps between frame and
    # shards), a glowing crescent moon at each wingtip and a tilted moonstone orbit ring around each wing.
    SIL, SIL_L, SIL_D = (176, 186, 210), (240, 244, 255), (112, 120, 150)
    ICE1, ICE2, ICE3, WHITE = (104, 146, 250), (156, 196, 255), (204, 226, 255), (246, 250, 255)
    sweep = 14
    frame = [(0.55, 0.3), (1.7, 1.8), (2.9, 3.2), (3.9, 3.8)]
    big = [(-102, 2.1), (-80, 2.9), (-57, 3.5), (-34, 3.9), (-11, 3.7), (12, 3.0), (34, 2.1)]
    for sx in (-1, 1):
        Z = A.Matrix.Rotation(math.radians(sx * sweep), 3, "Z")
        W = lambda x, z, y=0.95: Z @ V((sx * x, 0.0, z)) + V((0, y, 0))
        A.tube([tuple(W(x, z)) for x, z in frame], [0.28, 0.26, 0.22, 0.0], sides=4, color=SIL,
               vert_fn=lambda co, n: SIL_L if n.z > 0.35 else (SIL_D if n.z < -0.35 else SIL))
        for i, (ang, L) in enumerate(big):  # roots on an arc under the frame, gap = floating look
            (x, z), _ = arm_point(frame, 0.08 + 0.72 * i / (len(big) - 1))
            a = math.radians(ang)
            shard(sx, (x + 0.45 * math.cos(a), z + 0.45 * math.sin(a)), ang, L, 0.86, 0.82 + 0.08 * (i % 2),
                  [ICE1, ICE2, ICE3, WHITE], sweep, thick=0.26, rim=0.1, inner=0.5, lift=0.1, facet=0.12)
            if i < len(big) - 1:  # small floating chip in each gap, out past the tips
                a2 = math.radians(ang + 11.5)
                (x2, z2), _ = arm_point(frame, 0.08 + 0.72 * (i + 0.5) / (len(big) - 1))
                d2 = 0.45 + L * 0.72
                shard(sx, (x2 + d2 * math.cos(a2), z2 + d2 * math.sin(a2)), ang + 11.5, 0.9, 0.42, 0.9,
                      [ICE2, ICE3, WHITE], sweep, thick=0.16, rim=0.0, facet=0.12)
        path, radii = [], []
        for k in range(13):  # crescent moon wingtip
            th = math.radians(60 + 250 * k / 12)
            path.append(tuple(W(4.6 + 1.0 * math.cos(th), 4.35 + 1.0 * math.sin(th), 1.0)))
            radii.append(0.44 * math.sin(math.pi * k / 12) ** 1.1)
        A.tube(path, radii, sides=6, color=ICE3, flat=0.7, ref=tuple(Z @ V((0, 1, 0))),
               vert_fn=lambda co, n: A.mix(ICE2, WHITE, clamp01(0.4 + 0.6 * n.z)))
        A.ring_band(2.3, 2.48, 0.12, seg=28, loc=W(3.25, 1.45, 0.95), rot=(40, 0, sx * sweep), color=ICE3,
                    vert_fn=lambda co, n: A.mix(SIL, WHITE, clamp01(0.5 + 0.5 * n.z)))
    clasp(1.0, 0.9, SIL, SIL_D, gem=ICE2)
    return {"attach_origin": (0.0, 0.0, 0.0)}


@M.spec("Wings", "Wing", False, 2000, ["REF-049", "REF-050"])
def GalaxyWings():
    # Tier 6: the grandest pair. Ornate gold filigree arm with top and bottom curls per side; a big upper fan and a
    # smaller lower fan of faceted galaxy crystals (deep purple -> magenta -> pink-white) with gold trim edges and
    # white stars on both faces; gold clasp with a magenta star gem.
    GOLD, GOLD_L, GOLD_D = (255, 200, 70), (255, 236, 150), (214, 146, 36)
    G1, G2, G3, G4 = (70, 20, 150), (128, 40, 208), (196, 66, 222), (255, 150, 240)
    sweep = 14
    gold_fn = lambda co, n: GOLD_L if n.z > 0.45 else (GOLD_D if n.z < -0.45 else GOLD)
    spine = [(0.5, 0.15), (1.05, 1.05), (1.5, 2.0), (2.05, 2.75), (2.75, 3.15)]
    upper = [(76, 3.2), (55, 4.2), (34, 4.8), (13, 4.8), (-8, 3.9)]
    lower = [(-22, 2.7), (-42, 3.0), (-62, 2.8), (-82, 2.2)]
    for sx in (-1, 1):
        Z = A.Matrix.Rotation(math.radians(sx * sweep), 3, "Z")
        W = lambda x, z, y=1.0: tuple(Z @ V((sx * x, 0.0, z)) + V((0, y, 0)))
        for i, (ang, L) in enumerate(upper):
            (x, z), _ = arm_point(spine, 0.25 + 0.75 * i / (len(upper) - 1))
            shard(sx, (x, z), ang, L, 1.85, 0.8 + 0.08 * (i % 2), [G1, G2, G3, G4], sweep, thick=0.28, rim=0.12,
                  inner=0.5, lift=0.1, edge=GOLD, facet=0.1, shape=BROAD)
        for i, (ang, L) in enumerate(lower):
            shard(sx, (0.75 + 0.22 * i, 0.05 - 0.12 * i), ang, L, 1.4, 0.84 + 0.08 * (i % 2), [G1, G2, G3, G4],
                  sweep, thick=0.26, rim=0.1, inner=0.5, lift=0.1, edge=GOLD, facet=0.1, shape=BROAD)
        A.tube([W(x, z) for x, z in spine] + [W(3.2, 2.95), W(3.15, 2.55), W(2.85, 2.5)],
               [0.38, 0.35, 0.31, 0.27, 0.22, 0.18, 0.13, 0.0], sides=6, color=GOLD, vert_fn=gold_fn)  # top curl
        A.tube([W(0.6, 0.0), W(1.05, -0.8), W(1.7, -1.35), W(2.25, -1.3), W(2.35, -0.95), W(2.05, -0.8)],
               [0.3, 0.26, 0.21, 0.16, 0.11, 0.0], sides=6, color=GOLD, vert_fn=gold_fn)            # bottom curl
        A.tube([W(1.5, 2.0), W(1.15, 2.7), W(1.35, 3.25), W(1.7, 3.2)], [0.13, 0.11, 0.08, 0.0], sides=5,
               color=GOLD, vert_fn=gold_fn)                                                        # filigree
        for i in range(8):
            ang, L = upper[i % 5] if i < 5 else lower[i - 5]
            a = math.radians(ang)
            (x, z), _ = arm_point(spine, 0.25 + 0.75 * (i % 5) / 4) if i < 5 else ((0.75 + 0.22 * (i - 5),
                                                                                     0.05 - 0.12 * (i - 5)), None)
            f = 0.55 + 0.2 * h01((i, 2, 9))
            px, pz = x + math.cos(a) * L * f, z + math.sin(a) * L * f
            for side in (-1, 1):
                sparkle(W(px, pz, 0.86 + 0.07 * (i % 2) + side * 0.16), Z @ V((0, side, 0)), 0.13 if i % 3 else 0.17,
                        (255, 255, 255) if i % 3 else GOLD_L)
    clasp(1.2, 1.0, GOLD, GOLD_D, gem=G3)
    return {"attach_origin": (0.0, 0.0, 0.0)}

# ---------------------------------------------------------------- pets (grounded, bottom-centre pivot, < 1500 tris)

@M.spec("Pets", "Pet", True, 1500, ["REF-144", "REF-145"])
def GalaxyShark():
    # Epic: chubby starry purple sky-shark, big grin with white teeth, neon-pink glowing fins (PetsConfig colours).
    PUR, PUR_D, PUR_L, BELLY = (110, 60, 200), (72, 36, 150), (140, 92, 226), (170, 140, 238)
    PINK, GLOW, MOUTH, TOOTH = (255, 90, 220), (255, 206, 246), (96, 24, 70), (255, 255, 255)
    C, R = (0.0, -0.1, 2.0), (1.8, 2.3, 1.7)

    def egg(p):  # rear tapers into the tail stalk and lifts a little
        b = max(0.0, p.y)
        f = 1.0 - 0.45 * b ** 1.6
        return (p.x * f, p.y, p.z * f + 0.15 * b * b)

    def body_col(co, n):
        rel = (co.z - C[2]) / R[2]
        c = A.mix(PUR_D, PUR_L, clamp01(0.5 + 0.6 * rel))
        if rel < -0.25 and co.y < C[1] + 0.8:  # lighter lavender jaw / belly
            c = A.mix(c, BELLY, clamp01((-0.25 - rel) * 2.4))
        return c
    blob(R, loc=C, deform=egg, color=PUR, seg=16, rings=12, vert_fn=body_col)
    A.tube([(0, 1.5, 2.22), (0, 2.3, 2.45), (0, 2.95, 2.62)], [0.72, 0.46, 0.3], sides=8, color=PUR,
           vert_fn=lambda co, n: A.mix(PUR_D, PUR_L, clamp01(0.5 + n.z * 0.5)))

    def fin(path, radii, flat, ref, t0, axis):
        """Tapered blade fin (flattened tube); pink -> glowing tip along `axis` from path[0]."""
        L = (V(path[-1]) - V(path[0])).length
        A.tube(path, radii, sides=6, flat=flat, ref=ref, color=PINK,
               vert_fn=lambda co, n: A.mix(PINK, GLOW, clamp01(((co - V(path[0])).length / L - t0) / (1 - t0))))
    fin([(0, 2.85, 2.65), (0, 3.25, 3.25), (0, 3.65, 3.85), (0, 3.95, 4.25)], [0.5, 0.42, 0.24, 0.0], 0.32,
        (1, 0, 0), 0.35, None)                                                         # tail, upper lobe
    fin([(0, 2.85, 2.55), (0, 3.2, 2.05), (0, 3.45, 1.6)], [0.42, 0.26, 0.0], 0.32, (1, 0, 0), 0.3, None)
    fin([(0, -0.55, 3.4), (0, -0.25, 4.15), (0, 0.15, 4.75), (0, 0.55, 5.15)], [0.85, 0.58, 0.3, 0.0], 0.3,
        (1, 0, 0), 0.3, None)                                                          # dorsal
    for sx in (-1, 1):
        fin([(sx * 1.35, -0.85, 1.5), (sx * 2.2, -0.55, 1.05), (sx * 3.05, -0.2, 0.62)], [0.6, 0.42, 0.0], 0.42,
            (0, 0.6, 1), 0.3, None)                                                    # pectoral
        fin([(sx * 0.7, 0.5, 0.75), (sx * 0.98, 0.8, 0.3), (sx * 1.15, 1.05, 0.0)], [0.34, 0.2, 0.0], 0.45,
            (0, 1, 0), 0.2, None)                                                      # pelvic
    # face: eyes high on the front corners, wide grin with white teeth wrapped onto the body front
    M.eyes_on_ell(C, R, 0.95, 2.62, 1.22, sclera=True)

    def ys(u, v):
        q = 1 - (u / R[0]) ** 2 - ((v - C[2]) / R[2]) ** 2
        return C[1] - R[1] * math.sqrt(max(0.0, q))
    mz = 1.62
    yc = ys(0.0, mz)
    mouth = []
    for i in range(9):  # crescent: flat-ish top edge, deep curved bottom
        u = -1.25 + 2.5 * i / 8
        mouth.append((u, mz + 0.26 - 0.1 * (u / 1.25) ** 2))
    for i in range(8, -1, -1):
        u = -1.25 + 2.5 * i / 8
        mouth.append((u, mz + 0.2 - 0.72 * (1 - (u / 1.25) ** 2)))
    A.prism(mouth, 0.3, loc=(0, yc + 0.06, 0), color=MOUTH, bend=lambda u, v: ys(u, v) - yc, smooth=False)
    teeth = []
    for i in range(9):
        u = -1.1 + 2.2 * i / 8
        teeth.append((u, mz + 0.24 - 0.1 * (u / 1.25) ** 2))
    for i in range(16, -1, -1):
        u = -1.1 + 2.2 * i / 16
        top = mz + 0.24 - 0.1 * (u / 1.25) ** 2
        teeth.append((u, top - (0.36 * (1 - 0.3 * abs(u)) if i % 2 else 0.06)))
    A.prism(teeth, 0.3, loc=(0, yc + 0.0, 0), color=TOOTH, bend=lambda u, v: ys(u, v) - yc, smooth=False)
    low = []
    for i in range(7):
        u = -0.75 + 1.5 * i / 6
        low.append((u, mz + 0.2 - 0.72 * (1 - (u / 1.25) ** 2) + 0.03))
    for i in range(12, -1, -1):
        u = -0.75 + 1.5 * i / 12
        b = mz + 0.2 - 0.72 * (1 - (u / 1.25) ** 2)
        low.append((u, b + (0.24 if i % 2 else 0.0)))
    A.prism(low, 0.3, loc=(0, yc - 0.02, 0), color=TOOTH, bend=lambda u, v: ys(u, v) - yc, smooth=False)
    # star speckles over the back and sides
    k = 0
    for i in range(40):
        th, ph = 2 * math.pi * h01((i, 1, 3)), math.acos(1 - 2 * h01((i, 7, 2)))
        d = V((math.sin(ph) * math.cos(th), math.sin(ph) * math.sin(th), math.cos(ph)))
        if d.z < -0.1 or (d.y < -0.45 and d.z < 0.55) or d.y > 0.85:
            continue  # skip belly, face and the tail stalk
        p, n = ell_point(C, R, d)
        sparkle(p, n, 0.1 + 0.06 * h01((i, 5, 5)), (255, 255, 255) if k % 3 else (255, 170, 240))
        k += 1
        if k >= 20:
            break


@M.spec("Pets", "Pet", True, 1500, ["REF-146", "REF-147"])
def CosmicLion():
    # Legendary: golden Leo cub inside a huge faceted galaxy mane (two layered 9-lobe crystal rings with nebula facets
    # and stars), gold Leo star on the brow, star-gem tail tuft.
    GOLD, GOLD_D, CREAM, NOSE = (255, 195, 60), (226, 150, 40), (255, 232, 170), (150, 70, 80)
    M1, M2, M3, MAG, LAV = (72, 36, 150), (112, 56, 196), (150, 86, 226), (236, 110, 226), (196, 150, 246)
    STAR, STAR_D = (255, 236, 130), (246, 176, 50)

    def nebula(c, n):
        h = h01(c)
        if h < 0.08:
            return LAV
        if h < 0.17:
            return MAG
        return (M1, M2, M3)[int(h * 7) % 3]

    # body + legs
    CB, RB = (0.0, 0.55, 1.62), (1.05, 1.5, 0.95)
    A.ellipsoid(RB, loc=CB, color=GOLD, seg=10, rings=7, vert_fn=lambda co, n: A.mix(GOLD_D, GOLD, clamp01(
        0.5 + (co.z - CB[2]) / RB[2] * 0.6)))
    A.ellipsoid((0.8, 0.5, 0.7), loc=(0, -0.55, 1.45), color=CREAM, seg=8, rings=4)          # chest
    for sx in (-1, 1):
        for y, r in ((-0.45, 0.4), (1.45, 0.44)):
            A.tube([(sx * 0.62, y, 1.45), (sx * 0.64, y, 0.32)], [r, r * 0.92], sides=8, color=GOLD, cap=False,
                   vert_fn=lambda co, n: A.mix(GOLD_D, GOLD, clamp01(co.z / 1.2)))
            A.ellipsoid((0.46, 0.55, 0.3), loc=(sx * 0.64, y - 0.1, 0.3), color=GOLD, seg=8, rings=4,
                        face_fn=lambda c, n: CREAM if n.z < -0.2 or c.y < -0.62 else None)
        A.ellipsoid((0.5, 0.75, 0.6), loc=(sx * 0.62, 1.4, 1.5), color=GOLD, seg=6, rings=4)  # haunch
    # tail with star tuft
    A.tube([(0, 1.95, 1.85), (0, 2.45, 2.15), (0, 2.75, 2.75), (0, 2.7, 3.35)], [0.17, 0.15, 0.13, 0.11], sides=6,
           color=GOLD, cap=False)
    A.gem2(A.star_pts(5, 0.62, 0.3), 0.22, 0.22, rim=0.16, loc=(0, 2.7, 3.75), rot=(0, 0, 90), color=STAR,
           smooth=False, face_fn=lambda c, n: STAR if M.star_parity(A.Vector((c.y - 2.7, 0, c.z - 3.75)), 5, 90) == 0
           else STAR_D)
    # mane: back layer (dark, 9 rounded lobes, deep dome behind) + front layer (offset 20 deg), faceted
    MC = (0.0, -0.55, 3.25)
    A.gem2(A.star_pts(9, 2.45, 2.1, start=90), 0.25, 1.75, rim=0.95, inner=0.55, lift=0.2, loc=(0, MC[1] + 0.2, MC[2]),
           color=M1,
           smooth=False, face_fn=nebula)
    A.gem2(A.star_pts(9, 2.1, 1.78, start=110), 0.3, 0.2, rim=0.0, inner=0.0, loc=(0, MC[1] - 0.5, MC[2]), color=M2,
           smooth=False, face_fn=nebula)
    # head
    CH, RH = (0.0, -1.0, 3.2), (1.22, 1.0, 1.08)
    A.ellipsoid(RH, loc=CH, color=GOLD, seg=12, rings=8, vert_fn=lambda co, n: A.mix(GOLD_D, GOLD, clamp01(
        0.65 + (co.z - CH[2]) / RH[2] * 0.5)))
    for sx in (-1, 1):
        A.ellipsoid((0.42, 0.22, 0.4), loc=(sx * 0.78, -0.95, 4.24), rot=(0, sx * 18, 0), color=GOLD, seg=6, rings=4)
        A.ellipsoid((0.22, 0.08, 0.2), loc=(sx * 0.77, -1.16, 4.2), rot=(0, sx * 18, 0), color=(222, 128, 104),
                    seg=6, rings=3)
    A.ellipsoid((0.74, 0.32, 0.42), loc=(0, -1.82, 2.72), color=CREAM, seg=8, rings=5)                # muzzle
    A.gem([(0, -0.16), (0.24, 0.1), (-0.24, 0.1)], 0.12, 0.05, loc=(0, -2.14, 3.0), color=NOSE, smooth=False)
    A.tube([(-0.26, -2.1, 2.7), (-0.13, -2.15, 2.6), (0, -2.16, 2.7), (0.13, -2.15, 2.6), (0.26, -2.1, 2.7)],
           [0.04] * 5, sides=4, color=NOSE)                                                       # cat smile
    eye_cheap(CH, RH, 0.5, 3.42, 1.05)
    p, n = M.on_ell(CH, RH, 0.0, 3.98, 0.02)
    A.gem2(A.star_pts(5, 0.3, 0.13), 0.1, 0.02, loc=p, rot=M.facing(n), color=STAR, smooth=False)  # Leo brow star
    for i in range(8):  # sparkles on the front mane lobes
        a = math.radians(90 + 45 * i + 22)
        rr = 1.7 + 0.25 * h01((i, 3, 1))
        sparkle((math.cos(a) * rr, MC[1] - 0.68, MC[2] + math.sin(a) * rr), (0, -1, 0), 0.12,
                (255, 255, 255) if i % 3 else (255, 200, 250))


@M.spec("Pets", "Pet", True, 1500, ["REF-148", "REF-149"])
def StarlightPhoenix():
    # Mythic: magenta firebird with a gold V bib, gold flame crest, raised fan wings (three feather rows running
    # magenta -> orange -> gold) and three long starlight tail streamers with star tips.
    MAG, MAG_D, ORA, GOLD, PALE = (255, 70, 190), (214, 44, 160), (255, 132, 70), (255, 205, 70), (255, 242, 176)
    GOLD_D = (230, 150, 40)
    C, R = (0.0, 0.0, 1.9), (1.3, 1.2, 1.5)
    A.ellipsoid(R, loc=C, color=MAG, seg=12, rings=8, vert_fn=lambda co, n: A.mix(MAG_D, MAG, clamp01(
        0.55 + (co.z - C[2]) / R[2] * 0.5)))
    z0 = C[2]

    def ys(u, v):
        return C[1] - R[1] * math.sqrt(max(0.0, 1 - (u / R[0]) ** 2 - ((v - C[2]) / R[2]) ** 2))
    bib = [(-0.9, 0.15), (-0.45, 0.32), (0, 0.25), (0.45, 0.32), (0.9, 0.15), (0.6, -0.18), (0.74, -0.32),
           (0.36, -0.62), (0.46, -0.74), (0, -0.98)]
    bib += [(-u, v) for u, v in reversed(bib[5:9])]
    bib = [(u, z0 + v) for u, v in bib]
    decal(bib, ys, GOLD, off=0.06, sharp=40, vert_fn=lambda co, n: A.mix(GOLD, PALE, clamp01((co.z - z0) / 0.6 + 0.4))
          if abs(n.y) > 0.3 or n.z > 0.5 else GOLD_D)
    eye_cheap(C, R, 0.55, z0 + 0.66, 1.02)
    p, n = M.on_ell(C, R, 0.0, z0 + 0.22, 0.1)
    A.cone(0.34, 0.03, 0.62, loc=p + n * 0.26, rot=(104, 0, 0), color=GOLD, seg=8,
           face_fn=lambda c, nn: GOLD_D if nn.z < -0.3 else None)
    # flame crest
    flame = [(0, 1.0), (0.2, 0.55), (0.34, 0.24), (0.2, 0.0), (-0.2, 0.0), (-0.34, 0.24), (-0.2, 0.55)]
    top = C[2] + R[2]
    for ang, h in ((0, 1.9), (-24, 1.35), (24, 1.35), (-46, 0.8), (46, 0.8)):
        A.prism([(u * 0.9, v * h) for u, v in flame], 0.26, loc=(math.sin(math.radians(ang)) * 0.3, 0.1,
                                                                 top - 0.35 + math.cos(math.radians(ang)) * 0.05),
                rot=(-12, ang, 0), color=GOLD, sharp=40,
                vert_fn=lambda co, nn, h=h: A.mix(GOLD, PALE, clamp01((co.z - top) / h)))
    # wings: raised fans from a short arm; back row long gold-tipped blades, front row short magenta coverts
    arm = [(1.0, z0 + 0.45), (1.75, z0 + 0.95), (2.35, z0 + 1.45)]
    for sx in (-1, 1):
        feather_row(sx, arm, 6, (0.0, 1.0), (-28, 72), (1.7, 2.5), 0.62, 0.42, BLADE, MAG, GOLD, 18,
                    cols=[MAG, MAG, ORA, GOLD], rim=GOLD_D)
        feather_row(sx, arm, 5, (0.0, 0.9), (-34, 56), (1.15, 1.6), 0.64, 0.28, BLADE, MAG, ORA, 18,
                    cols=[MAG, MAG, ORA, GOLD])
        Zs = A.Matrix.Rotation(math.radians(sx * 18), 3, "Z")
        A.ellipsoid((1.05, 0.26, 0.55), loc=Zs @ V((sx * 1.72, 0.16, z0 + 0.9)), rot=(0, -sx * 36, sx * 18), color=MAG,
                    seg=8, rings=6, vert_fn=lambda co, n: A.mix(MAG_D, MAG, clamp01(0.5 + n.z * 0.6)))  # wing base
        A.ellipsoid((0.38, 0.48, 0.15), loc=(sx * 0.45, -0.3, 0.15), color=GOLD, seg=8, rings=4)   # feet
        A.tube([(sx * 0.45, -0.1, 0.25), (sx * 0.5, 0.0, 0.62)], [0.12, 0.14], sides=4, color=GOLD_D, cap=False)
    # tail streamers (vertical ribbons) with star tips
    for sx, dz, ln in ((0, 0.0, 1.0), (-1, -0.25, 0.85), (1, -0.25, 0.85)):
        pts = [(sx * 0.25, 0.9, 1.0), (sx * 0.55, 1.75, 0.65 + dz), (sx * 0.85, 2.6 * ln + 0.3, 0.6 + dz),
               (sx * 1.05, 3.3 * ln + 0.2, 0.95 + dz), (sx * 1.1, 3.6 * ln + 0.15, 1.45 + dz)]
        L0 = V(pts[0])
        A.tube(pts, [0.32, 0.3, 0.24, 0.15, 0.0], sides=4, flat=0.35, ref=(1, 0, 0), color=MAG,
               vert_fn=lambda co, n, L0=L0: ramp([MAG, ORA, GOLD, PALE], (co - L0).length / 3.4))
        sparkle(pts[-1], (0, 1, 0), 0.16, PALE)
    for i, (x, z) in enumerate(((1.6, z0 + 2.3), (2.6, z0 + 2.0))):  # starlight on the wings
        for sx in (-1, 1):
            sparkle((sx * x, 0.05, z), (0, -1, 0), 0.11, (255, 255, 255))


@M.spec("Pets", "Pet", True, 1500, ["REF-150", "REF-151"])
def NebulaDragon():
    # Secret: chibi purple celestial dragon, gold armour belly plates, glowing gold-white eyes, gold horns and crown,
    # bat wings with nebula membranes and gold constellation lines + stars (both faces), spiked tail with a gold spade.
    PUR, PUR_L, PUR_D, MAG = (100, 50, 180), (142, 84, 218), (66, 30, 136), (255, 110, 240)
    GOLD, GOLD_D, GLOW, WHITE = (255, 200, 70), (220, 150, 40), (255, 236, 150), (255, 255, 250)
    shade = lambda C, R: (lambda co, n: A.mix(PUR_D, PUR_L, clamp01(0.5 + (co.z - C[2]) / R[2] * 0.55)))
    # body, belly plates, legs, arms
    CB, RB = (0.0, 0.2, 1.75), (1.15, 1.0, 1.3)
    A.ellipsoid(RB, loc=CB, color=PUR, seg=10, rings=7, vert_fn=shade(CB, RB))

    def ysb(u, v):
        return CB[1] - RB[1] * math.sqrt(max(0.0, 1 - (u / RB[0]) ** 2 - ((v - CB[2]) / RB[2]) ** 2))
    for i, (zc, w, hgt) in enumerate(((2.42, 0.72, 0.27), (1.88, 0.68, 0.25), (1.38, 0.52, 0.22))):
        plate = [(-w, zc + hgt * 0.55), (-w * 0.5, zc + hgt), (w * 0.5, zc + hgt), (w, zc + hgt * 0.55),
                 (w * 0.8, zc - hgt), (0.0, zc - hgt * (1.6 if i == 2 else 1.15)), (-w * 0.8, zc - hgt)]
        decal(plate, ysb, GOLD if i % 2 == 0 else (250, 186, 60), off=0.05, thick=0.25, rings=(0.5,), sharp=40,
              vert_fn=lambda co, n: GOLD_D if abs(n.y) < 0.45 else None)
    for sx in (-1, 1):
        A.ellipsoid((0.56, 0.66, 0.62), loc=(sx * 0.78, 0.3, 0.78), color=PUR, seg=6, rings=4, vert_fn=shade(
            (0, 0, 0.78), (1, 1, 0.62)))                                                            # thigh
        A.ellipsoid((0.42, 0.58, 0.22), loc=(sx * 0.74, -0.2, 0.22), color=PUR_L, seg=6, rings=4,
                    face_fn=lambda c, n: GOLD if c.y < -0.55 else None)                             # foot + claws
        A.tube([(sx * 0.95, -0.45, 2.45), (sx * 1.05, -0.78, 2.05), (sx * 0.8, -0.98, 1.85)], [0.24, 0.2, 0.16],
               sides=6, color=PUR_L, cap=False)                                                     # arm
        A.ellipsoid((0.24, 0.22, 0.2), loc=(sx * 0.74, -1.04, 1.8), color=GOLD, seg=6, rings=4)     # claw hand
    # tail: curls back and to the right, gold spikes, spade tip
    tail = [(0.0, 1.0, 0.85), (0.35, 1.8, 0.55), (0.95, 2.45, 0.6), (1.45, 2.8, 1.0), (1.7, 2.9, 1.55)]
    A.tube(tail, [0.42, 0.34, 0.25, 0.17, 0.1], sides=6, color=PUR, cap=False, vert_fn=shade((0, 0, 0.8), (1, 1, 0.6)))
    for k in (1, 2, 3):
        x, y, z = tail[k]
        A.cone(0.13, 0.0, 0.42, loc=(x, y, z + 0.32 - 0.05 * k), color=GOLD, seg=5)
    A.gem([(0, 0.55), (0.32, 0.12), (0.12, -0.12), (0, 0.0), (-0.12, -0.12), (-0.32, 0.12)], 0.12, 0.12,
          loc=(1.72, 2.9, 1.72), rot=(0, 0, 70), color=GOLD, smooth=False)
    # head
    CH, RH = (0.0, -0.35, 3.55), (1.2, 1.05, 1.0)
    A.ellipsoid(RH, loc=CH, color=PUR, seg=10, rings=7, vert_fn=shade(CH, RH))
    A.ellipsoid((0.78, 0.55, 0.48), loc=(0, -1.15, 3.2), color=PUR_L, seg=8, rings=4)              # snout
    for sx in (-1, 1):
        A.ellipsoid((0.07, 0.04, 0.05), loc=(sx * 0.24, -1.68, 3.36), color=PUR_D, seg=4, rings=2)  # nostrils
        A.tube([(sx * 0.4, -1.52, 3.1), (sx * 0.2, -1.63, 3.0), (0.0, -1.66, 2.98)], [0.045] * 3, sides=3,
               color=PUR_D, cap=False)                                                              # smile
        p, n = M.on_ell(CH, RH, sx * 0.5, 3.72, 0.06)
        rot = M.facing(n)
        A.ellipsoid((0.34, 0.12, 0.36), loc=p, rot=rot, color=GOLD, seg=8, rings=4)                 # glowing eye
        A.ellipsoid((0.26, 0.1, 0.29), loc=p + n * 0.05, rot=rot, color=WHITE, seg=6, rings=3,
                    vert_fn=lambda co, nn: A.mix(WHITE, GLOW, clamp01(0.5 - (co.z - 3.72) * 2)))
        A.tube([(sx * 0.68, -0.15, 4.25), (sx * 0.95, 0.15, 4.8), (sx * 0.98, 0.6, 5.15), (sx * 0.85, 1.05, 5.3)],
               [0.24, 0.17, 0.1, 0.0], sides=6, color=GOLD, vert_fn=lambda co, nn: A.mix(GOLD_D, GLOW, clamp01(
                   (co.z - 4.3) / 1.0)))                                                            # horns
    crown = [(-0.42, 0.0), (0.42, 0.0), (0.5, 0.5), (0.24, 0.26), (0.0, 0.62), (-0.24, 0.26), (-0.5, 0.5)]
    A.prism(crown, 0.22, loc=(0, -0.55, 4.4), rot=(-14, 0, 0), color=GOLD, sharp=30,
            vert_fn=lambda co, nn: GOLD_D if abs(nn.y) < 0.5 else A.mix(GOLD, GLOW, clamp01((co.z - 4.5) / 0.6)))
    A.gem([(0, 0.13), (0.1, 0), (0, -0.13), (-0.1, 0)], 0.08, 0.02, loc=(0, -0.7, 4.56), rot=(-14, 0, 0), color=MAG,
          smooth=False)
    for z, y in ((4.42, 0.45), (3.95, 0.82), (3.15, 1.12)):                                       # back spines
        A.cone(0.16, 0.0, 0.45, loc=(0, y + 0.12, z + 0.08), rot=(-58, 0, 0), color=GOLD, seg=5)
    # bat wings: nebula membrane, gold bones, gold constellation (visible on both faces)
    big = lambda x, z: (0.55 + (x - 0.55) * 1.08, 2.9 + (z - 2.9) * 1.38)  # REF wings tower over the horns
    memb = [big(x, z) for x, z in ((0.55, 3.15), (1.6, 4.35), (2.25, 4.95), (3.95, 4.5), (3.55, 3.55), (3.05, 3.75),
                                   (3.0, 2.6), (2.4, 3.05), (1.95, 2.1), (1.4, 2.65), (0.6, 2.4))]
    wrist, tips = big(2.25, 4.95), [big(3.95, 4.5), big(3.0, 2.6), big(1.95, 2.1)]
    stars = [big(x, z) for x, z in ((1.2, 3.25), (1.95, 3.8), (2.75, 3.55), (3.2, 4.15), (2.35, 2.95))]
    sweep, wy = 26, 0.95

    def neb(co, n):
        t = 0.5 + 0.5 * math.sin(1.9 * abs(co.x) + 0.7) * math.sin(1.6 * co.z + 0.3)
        return A.mix(PUR_D, MAG, clamp01(t * 0.7 - 0.2)) if abs(n.y) > 0.4 else GOLD_D
    for sx in (-1, 1):
        Z = A.Matrix.Rotation(math.radians(sx * sweep), 3, "Z")
        W = lambda x, z, dy=0.0: Z @ V((sx * x, 0.0, z)) + V((0, wy + dy, 0))
        pts = [(sx * x, z) for x, z in memb]
        A.prism(pts if sx > 0 else list(reversed(pts)), 0.14, loc=(0, wy, 0), rot=(0, 0, sx * sweep), color=PUR_D,
                vert_fn=neb, sharp=40)
        A.tube([tuple(W(0.4, 3.0)), tuple(W(*big(1.6, 4.4))), tuple(W(*wrist))], [0.15, 0.12, 0.1], sides=5,
               color=GOLD)
        for tx, tz in tips:
            A.tube([tuple(W(*wrist)), tuple(W(tx, tz))], [0.1, 0.03], sides=4, color=GOLD)
        for a, b in zip(stars, stars[1:]):
            A.tube([tuple(W(*a)), tuple(W(*b))], [0.1, 0.1], sides=4, color=GLOW, cap=False)
        for i, (x, z) in enumerate(stars):
            for side in (-1, 1):
                sparkle(W(x, z, side * 0.08), Z @ V((0, side, 0)), 0.11 if i % 2 else 0.135, WHITE)
    for ob in A.PARTS:  # Secret tier reads bigger than the Legendary / Mythic pets beside it
        ob.data.transform(A.Matrix.Scale(1.12, 4))

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:]
    M.run(argv)
