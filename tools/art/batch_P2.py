"""batch_P2 (S4 Wave 2): Section 4 Starlight Orbit + Section 5 Lunar Crater pets.

  "<blender.exe>" -b --factory-startup -P tools/art/batch_P2.py -- OrbitDrone StarHamster ...

Same conventions as models.py (front = Blender -Y, 1 m = 1 stud, vertex colours only, grounded bottom-centre pivot).
Section 4 palette family: white / cyan / cobalt (ZonesConfig Accent 70,200,255, Trim 60,160,255).
Section 5 palette family: silver / lavender / pale blue (Accent 170,210,255, Trim 140,200,255).
Rarity craft ladder: Uncommon plain shapes -> Rare one prop (helmet + jetpack, extra frills) -> Epic glow parts +
panels / gold mark -> Legendary crystals + orbiting shards -> Mythic helmet or halo + glow + gold accents.
Glass helmets: Roblox draws one opaque MeshPart, so a closed bubble would hide the face; the helmets are open-front
shells (visor up) with a thick coloured rim, which keeps the face readable from front, 3/4 and side.
"""
import math, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import models as M  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, Euler, Matrix  # noqa: E402

A = M.A
cl = M.clamp01


def rmat(rot):
    return Euler(tuple(math.radians(a) for a in rot), "XYZ").to_matrix()


def deg(R):
    return tuple(math.degrees(a) for a in R.to_euler("XYZ"))


def track(d):
    """Euler degrees turning local +Z onto direction d."""
    return tuple(math.degrees(a) for a in Vector(d).normalized().to_track_quat("Z", "Y").to_euler())


# ------------------------------------------------------------------------------------------------ shared shapes

def eye_c(p, n, s=1.0, iris=M.IRIS, lo=M.IRIS_LO, shape=(0.34, 0.14, 0.4), seg=8, rings=5, pupil=None, roll=0.0):
    """Glossy cartoon eye (models.eye with a colour, size, roll and optional slit pupil)."""
    R = rmat(M.facing(n)) @ Matrix.Rotation(math.radians(roll), 3, "Y")
    rot = deg(R)
    hz = shape[2] * s
    up = R @ Vector((0, 0, 1))
    A.ellipsoid((shape[0] * s, shape[1] * s, hz), loc=p, rot=rot, color=iris, seg=seg, rings=rings,
                vert_fn=lambda co, nn: A.mix(iris, lo, cl(-(co - p).dot(up) / hz - 0.15)))
    k = shape[2] / 0.4
    if pupil:
        A.ellipsoid((0.08 * s * k, 0.05 * s, 0.28 * s * k), loc=p + R @ Vector((0, -0.11 * s, 0)), rot=rot,
                    color=pupil, seg=4, rings=3)
    A.ellipsoid((0.11 * s * k, 0.06 * s, 0.11 * s * k), loc=p + R @ Vector((-0.1 * s * k, -0.125 * s, 0.14 * s * k)),
                rot=rot, color=M.WHITE_HL, seg=6, rings=3)
    A.ellipsoid((0.05 * s * k, 0.04 * s, 0.05 * s * k), loc=p + R @ Vector((0.11 * s * k, -0.115 * s, -0.14 * s * k)),
                rot=rot, color=M.WHITE_HL, seg=4, rings=3)


def arc(cx, cz, rad, a0, a1, n, sz=1.0):
    return [(cx + rad * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cz + rad * sz * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def line_on(xz, yfn, r, color, sides=4, radii=None, **kw):
    """Glowing stroke (smile / closed eye) laid over a surface: yfn(x, z) -> point."""
    path = [tuple(yfn(x, z)) for x, z in xz]
    A.tube(path, radii or [r] * len(path), sides=sides, color=color, ref=(0, 1, 0), flat=0.7, **kw)


def ell_surf(C, R, lift):
    return lambda x, z: M.on_ell(C, R, x, z, -lift)[0]


def _sq(th, p):
    return (abs(math.cos(th)) ** p + abs(math.sin(th)) ** p) ** (-1.0 / p)


def pad(C, R, color, p=3.2, seg=16, rings=6, back=False, **kw):
    """Rounded-square disc (superellipse outline) facing -Y (or +Y with back=True); R = (width, depth, height) half
    sizes. The pole points out of the face so the outline stays smooth."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    s = 1.0 if back else -1.0  # local pole axis -> world -Y (front) or +Y (back); x flips with it to stay a rotation
    for v in bm.verts:
        f = _sq(math.atan2(v.co.y, v.co.x), p)
        x, y, z = v.co.x * f, v.co.y * f, v.co.z
        v.co = Vector((C[0] - s * x * R[0], C[1] + s * z * R[1], C[2] + y * R[2]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return A._obj(bm, color, **kw)


def pad_surf(C, R, p=3.2, lift=0.03):
    def f(x, z):
        u, w = (x - C[0]) / R[0], (z - C[2]) / R[2]
        rho = math.hypot(u, w) / _sq(math.atan2(w, u), p)
        return Vector((x, C[1] - R[1] * math.sqrt(max(0.0, 1 - rho * rho)) - lift, z))
    return f


def crescent(center, rad, a0, a1, rmax, n=12, sides=6, flat=0.6, color=(255, 220, 90), project=None, **kw):
    """Moon crescent stroke in the XZ plane (pointed ends); project(x, z) -> point lays it on a surface."""
    path, radii = [], []
    for k in range(n + 1):
        th = math.radians(a0 + (a1 - a0) * k / n)
        x, z = center[0] + rad * math.cos(th), center[2] + rad * math.sin(th)
        path.append(tuple(project(x, z)) if project else (x, center[1], z))
        radii.append(rmax * math.sin(math.pi * k / n) ** 1.1)
    A.tube(path, radii, sides=sides, color=color, flat=flat, ref=(0, 1, 0), **kw)


def rock(R, loc, seed, jit=0.07, seg=10, rings=7, rot=(0, 0, 0), color=(160, 160, 175), **kw):
    """Faceted low-poly rock: a UV sphere with seeded radial jitter, flat shaded."""
    rng = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    for v in bm.verts:
        v.co *= 1.0 + rng.uniform(-jit, jit)
    A._xf(bm, loc, rot, R)
    return A._obj(bm, color, smooth=False, **kw)


def crystal(base, d, L, r, lo, hi, tip=(230, 252, 255), seg=6):
    """Hexagonal pointed crystal from `base` along d, glowing toward the tip."""
    d = Vector(d).normalized()
    b = Vector(base)
    A.lathe([(0, 0), (r, 0.1 * L), (r * 0.92, 0.7 * L), (0, L)], seg=seg, loc=b, rot=track(d), color=lo, smooth=False,
            vert_fn=lambda co, nn: A.mix(A.mix(lo, hi, cl((co - b).dot(d) / L * 1.4)), tip,
                                         cl(((co - b).dot(d) / L - 0.75) / 0.25)))


def shell(center, Ro, t, win_deg, outer, inner, rim, seg=14, steps=5, cut=None, glint=None):
    """Open-front helmet: spherical shell of thickness t around `center` with a round window of half-angle win_deg
    facing -Y. cut = (point, normal): faces on the negative side are removed (the cut hides inside a collar).
    outer/inner: co -> sRGB; rim: sRGB of the window lip. Two-sided on purpose (Roblox culls back faces)."""
    c = Vector(center)
    bm = bmesh.new()
    Ri = Ro - t
    phmax = math.radians(180.0 - win_deg)
    phis = [phmax * k / steps for k in range(steps + 1)]

    def ring(r, ph):
        if ph < 1e-6:
            return [bm.verts.new(c + Vector((0, r, 0)))]
        return [bm.verts.new(c + Vector((r * math.sin(ph) * math.cos(2 * math.pi * i / seg), r * math.cos(ph),
                                         r * math.sin(ph) * math.sin(2 * math.pi * i / seg)))) for i in range(seg)]

    def join(a, b):
        for i in range(seg):
            j = (i + 1) % seg
            if len(a) == 1:
                bm.faces.new((a[0], b[j], b[i]))
            else:
                bm.faces.new((a[i], a[j], b[j], b[i]))

    outs = [ring(Ro, p) for p in phis]
    ins = [ring(Ri, p) for p in phis]
    for rs in (outs, ins):
        for a, b in zip(rs, rs[1:]):
            join(a, b)
    join(outs[-1], ins[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if cut:
        P, N = Vector(cut[0]), Vector(cut[1]).normalized()
        dead = [f for f in bm.faces if (f.calc_center_median() - P).dot(N) < 0]
        bmesh.ops.delete(bm, geom=dead, context="FACES")

    def vf(co, n):
        rd = (co - c).normalized()
        if abs(n.dot(rd)) < 0.5:
            return rim
        if (co - c).length > Ro - t * 0.5:
            col = outer(co)
            if glint:
                col = A.mix(col, (255, 255, 255), glint((co - c) / Ro))
            return col
        return inner(co)
    return A._obj(bm, (255, 255, 255), vert_fn=vf)


def glint_stroke(c, R, d0, d1, rmax, n=6, color=(255, 255, 255)):
    """White glass highlight: a pointed stroke lying on a sphere (centre c, radius R) from direction d0 to d1."""
    c, d0, d1 = Vector(c), Vector(d0).normalized(), Vector(d1).normalized()
    path = [tuple(c + d0.slerp(d1, k / n) * (R + rmax * 0.15)) for k in range(n + 1)]
    radii = [rmax * math.sin(math.pi * k / n) ** 0.8 for k in range(n + 1)]
    A.tube(path, radii, sides=4, color=color, ref=tuple(d0.slerp(d1, 0.5)), flat=0.35)


def blob(R, loc, bottom=0.0, top=0.0, seg=12, rings=8, color=(255, 255, 255), **kw):
    """Ellipsoid widened below its centre (bottom) and narrowed above it (top): pear bodies, jowly heads."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    for v in bm.verts:
        z = v.co.z
        k = 1.0 + bottom * -z if z < 0 else 1.0 - top * z
        v.co = Vector((v.co.x * k, v.co.y * k, z))
    A._xf(bm, loc, (0, 0, 0), R)
    return A._obj(bm, color, **kw)


def glow_eye(p, n, w, h, roll, core=(250, 254, 255), edge=(110, 170, 255)):
    """Glowing almond eye: white-blue core fading to a blue rim, slanted by roll, with a small highlight."""
    R = rmat(M.facing(n)) @ Matrix.Rotation(math.radians(roll), 3, "Y")
    A.ellipsoid((w, 0.1, h), loc=p, rot=deg(R), color=edge, seg=10, rings=5,
                vert_fn=lambda co, nn: A.mix(core, edge, cl(((co - p).length - 0.1) / (max(w, h) - 0.1))))
    A.ellipsoid((0.06, 0.04, 0.06), loc=p + R @ Vector((-0.3 * w, -0.1, 0.35 * h)), rot=deg(R), color=(255, 255, 255),
                seg=4, rings=3)


def diamond(p, n, s, color=(255, 255, 255)):
    """Tiny 4-point sparkle star (8 tris) facing n."""
    A.gem([(0, s), (0.32 * s, 0), (0, -s), (-0.32 * s, 0)], 0.12 * s, 0.05 * s, loc=p, rot=M.facing(Vector(n)),
          color=color, smooth=False)


def wedge_ear(base, w, h, d, rot, color, inner=None, inset=0.62):
    """Tapered 3D ear: front triangle (2w wide, h tall) with the back pulled into one point near the base, so it is
    thick at the root and thin at the tip. Optional inner lining triangle on the front."""
    R = rmat(rot)
    b = Vector(base)
    bm = bmesh.new()
    f1, f2, f3 = (bm.verts.new(b + R @ Vector(v)) for v in ((-w, -d / 2, 0), (w, -d / 2, 0), (0.1 * w, -d / 4, h)))
    bk = bm.verts.new(b + R @ Vector((0, d / 2, 0.25 * h)))
    for f in ((f1, f2, f3), (f1, bk, f2), (f2, bk, f3), (f3, bk, f1)):
        bm.faces.new(f)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    A._obj(bm, color, smooth=False)
    if inner:
        s = inset
        bm = bmesh.new()
        pts = [b + R @ Vector(v) for v in ((-w * s, -d / 2 - 0.02, 0.1 * h), (w * s, -d / 2 - 0.02, 0.1 * h),
                                           (0.1 * w, -d / 4 - 0.02, h * (0.1 + 0.9 * s)))]
        tri = [bm.verts.new(p) for p in pts]
        back = [bm.verts.new(p + R @ Vector((0, 0.06, 0))) for p in pts]
        bm.faces.new(tri)
        bm.faces.new(list(reversed(back)))
        for i in range(3):
            j = (i + 1) % 3
            bm.faces.new((tri[i], back[i], back[j], tri[j]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        A._obj(bm, inner, smooth=False)


# ------------------------------------------------------------------------------------------------ Section 4

@M.spec("Pets", "Pet", True, 1500, ["REF-128", "REF-129"])
def OrbitDrone():
    # Uncommon: plain white ball robot, rounded dark visor with a cyan happy face, antenna, two hover pods.
    WHITE, WSH, CY, CYB, DARK, DARK2 = (245, 248, 255), (206, 214, 232), (60, 230, 255), (190, 250, 255), \
        (24, 30, 48), (48, 60, 94)
    GREY, GREY_D = (150, 160, 180), (108, 116, 136)
    C, R = (0.0, 0.0, 2.0), (1.6, 1.55, 1.6)
    A.ellipsoid(R, loc=C, color=WHITE, seg=14, rings=10, vert_fn=lambda co, n: A.mix(WSH, WHITE, cl((co.z - 0.6) / 2.2)))
    A.ellipsoid((0.95, 0.95, 0.4), loc=(0, 0, 0.42), color=GREY, seg=10, rings=5,
                vert_fn=lambda co, n: A.mix(GREY_D, GREY, cl((co.z - 0.1) / 0.5)))           # grey hover base
    pad((0, -1.12, 2.06), (1.3, 0.5, 1.06), (212, 220, 238))                                  # visor bezel
    SC, SR = (0, -1.24, 2.06), (1.14, 0.46, 0.9)
    pad(SC, SR, DARK, vert_fn=lambda co, n: A.mix(DARK, DARK2, cl((co.z - 1.9) / 1.0)))      # dark screen
    surf = pad_surf(SC, SR, lift=0.035)
    for sx in (-1, 1):
        line_on(arc(sx * 0.44, 2.2, 0.23, 12, 168, 6), surf, 0.075, CY)                       # closed happy eyes
    line_on(arc(0, 1.98, 0.25, 205, 335, 6), surf, 0.068, CY)                                  # smile
    A.cone(0.2, 0.12, 0.2, loc=(0, 0, 3.6), color=GREY, seg=6)
    A.tube([(0, 0, 3.6), (0, 0, 4.25)], [0.055, 0.055], sides=5, color=GREY)
    A.ellipsoid((0.19, 0.19, 0.19), loc=(0, 0, 4.36), color=CY, seg=8, rings=5,
                vert_fn=lambda co, n: A.mix(CY, CYB, cl((co.z - 4.3) / 0.2)))                 # antenna bulb
    for sx in (-1, 1):
        x = sx * 2.05
        A.cone(0.38, 0.38, 0.95, loc=(x, 0.05, 2.0), rot=(90, 0, 0), color=WHITE, seg=10)     # hover pod
        A.cone(0.41, 0.41, 0.16, loc=(x, -0.2, 2.0), rot=(90, 0, 0), color=CY, seg=10)        # cyan band
        A.ellipsoid((0.26, 0.07, 0.26), loc=(x, -0.43, 2.0), color=CY, seg=8, rings=4,
                    vert_fn=lambda co, n, x=x: A.mix(CYB, CY, cl(math.hypot(co.x - x, co.z - 2.0) / 0.26)))
        A.cone(0.38, 0.26, 0.18, loc=(x, 0.6, 2.0), rot=(-90, 0, 0), color=GREY, seg=10)      # rear cap
    A.box((1.1, 0.5, 0.8), loc=(0, 1.38, 2.2), rot=(-14, 0, 0), color=GREY, bevel=0.14, bseg=1, sharp=40)  # back hatch
    A.box((0.7, 0.08, 0.12), loc=(0, 1.66, 2.27), rot=(-14, 0, 0), color=CY)


@M.spec("Pets", "Pet", True, 1500, ["REF-130", "REF-131"])
def StarHamster():
    # Rare: chubby hamster in an open-visor glass helmet with gold rim + collar, little cyan-flame jetpack.
    OR, CREAM, PINK, PINK_D, BLUSH = (255, 160, 70), (255, 240, 215), (255, 176, 186), (232, 112, 132), \
        (255, 140, 160)
    GOLD, GOLD_L, GLASS, GLASS_T, GLASS_IN = (236, 182, 60), (255, 228, 128), (118, 196, 244), (206, 238, 255), \
        (96, 160, 214)
    WHITE, CY, CYB, GREY = (246, 248, 252), (60, 220, 255), (200, 250, 255), (150, 156, 172)
    A.ellipsoid((1.42, 1.28, 1.45), loc=(0, 0.1, 1.45), color=OR, seg=10, rings=6)
    A.ellipsoid((1.0, 0.82, 1.02), loc=(0, -0.42, 1.28), color=CREAM, seg=8, rings=5)        # belly
    Ch, Rh = (0, -0.12, 3.22), (1.2, 1.05, 1.0)
    A.ellipsoid(Rh, loc=Ch, color=OR, seg=12, rings=7)
    M_C, M_R = (0, -0.72, 2.98), (0.9, 0.52, 0.56)
    A.ellipsoid(M_R, loc=M_C, color=CREAM, seg=8, rings=5)                                     # cheeks + muzzle
    for sx in (-1, 1):
        p, n = M.on_ell(Ch, Rh, sx * 0.44, 3.45)
        eye_c(p, n, 0.74)
        p, n = M.on_ell(M_C, M_R, sx * 0.6, 3.02, -0.01)
        A.ellipsoid((0.2, 0.04, 0.13), loc=p, rot=M.facing(n), color=BLUSH, seg=6, rings=3)
        ec, er = (sx * 0.78, -0.02, 4.02), (0, sx * 22, 0)
        A.ellipsoid((0.34, 0.16, 0.32), loc=ec, rot=er, color=OR, seg=6, rings=4)
        A.ellipsoid((0.2, 0.06, 0.19), loc=M.local(ec, er, (0, -0.13, -0.02)), rot=er, color=PINK, seg=6, rings=3)
        A.ellipsoid((0.28, 0.32, 0.38), loc=(sx * 0.72, -0.92, 2.0), rot=(20, 0, sx * 25), color=OR, seg=6, rings=4)
        A.ellipsoid((0.36, 0.48, 0.15), loc=(sx * 0.58, -0.42, 0.14), color=PINK, seg=6, rings=4)  # feet
    p, n = M.on_ell(M_C, M_R, 0.0, 3.2, -0.02)
    A.ellipsoid((0.13, 0.08, 0.09), loc=p, rot=M.facing(n), color=PINK_D, seg=6, rings=3)
    # helmet: open-front glass shell with a thick gold lip, gold collar ring at the neck
    shell((0, -0.1, 3.3), 1.62, 0.16, 74, outer=lambda co: A.mix(GLASS, GLASS_T, cl((co.z - 2.6) / 2.0)),
          inner=lambda co: GLASS_IN, rim=GOLD, seg=14, steps=4, cut=((0, 0, 2.34), (0, 0, 1)))
    glint_stroke((0, -0.1, 3.3), 1.62, (-0.86, -0.05, 0.5), (-0.38, 0.1, 0.92), 0.14)
    glint_stroke((0, -0.1, 3.3), 1.62, (0.8, 0.3, 0.52), (0.6, 0.35, 0.72), 0.09)
    d = Vector((0.34, 0.2, 0.92)).normalized()  # helmet antenna with a gold star tip (the "Star" in Star Hamster)
    b = Vector((0, -0.1, 3.3)) + d * 1.5
    A.tube([tuple(b), tuple(b + d * 0.62)], [0.06, 0.05], sides=5, color=GREY, cap=False)
    A.prism(A.star_pts(5, 0.3, 0.14), 0.16, loc=tuple(b + d * 0.82), color=GOLD_L, side_color=GOLD)
    A.ring_band(1.18, 1.62, 0.3, seg=12, loc=(0, -0.1, 2.38), rot=(90, 0, 0), color=GOLD,
                face_fn=lambda c, n: GOLD_L if n.z > 0.5 else None)
    # jetpack
    A.box((1.0, 0.55, 1.05), loc=(0, 1.55, 1.85), color=WHITE, bevel=0.18, bseg=1, sharp=40)
    A.box((1.04, 0.59, 0.16), loc=(0, 1.55, 2.08), color=GOLD, sharp=40)
    for sx in (-1, 1):
        A.cone(0.18, 0.24, 0.22, loc=(sx * 0.27, 1.6, 1.22), color=GREY, seg=6, cap=False)
        A.cone(0.03, 0.2, 0.45, loc=(sx * 0.27, 1.6, 0.9), color=CY, seg=6,
               vert_fn=lambda co, n: A.mix(CY, CYB, cl((co.z - 0.7) / 0.4)))


@M.spec("Pets", "Pet", True, 1500, ["REF-132", "REF-133"])
def MechaDog():
    # Epic: faceted white + cobalt robo-pup, big chibi head, dark visor with cyan eyes, thruster ears with glow,
    # cyan joint + back lights.
    WHITE, COB, COB_D, DARK, CY, CYB, FOOT = (245, 248, 255), (40, 90, 220), (28, 62, 170), (22, 28, 46), \
        (60, 230, 255), (205, 252, 255), (74, 80, 100)
    kw = dict(smooth=False)
    A.box((2.5, 2.1, 2.05), loc=(0, -0.6, 3.15), color=WHITE, bevel=0.36, bseg=1, **kw)                 # head
    A.box((1.05, 2.16, 0.3), loc=(0, -0.6, 4.15), color=COB, bevel=0.1, bseg=1, **kw)                  # helmet stripe
    for sx in (-1, 1):
        A.box((0.16, 1.4, 0.8), loc=(sx * 1.23, -0.68, 2.6), color=COB, **kw)                         # cheek plates
    A.box((1.95, 0.26, 1.08), loc=(0, -1.62, 3.42), color=DARK, bevel=0.15, bseg=1, **kw,
          vert_fn=lambda co, n: A.mix(DARK, (46, 58, 94), cl((co.z - 3.0) / 1.0)))                   # visor
    A.box((2.2, 0.2, 1.3), loc=(0, -1.55, 3.42), color=COB, bevel=0.12, bseg=1, **kw)                 # visor frame
    for sx in (-1, 1):
        line_on(arc(sx * 0.46, 3.34, 0.24, 15, 165, 6), lambda x, z: (x, -1.77, z), 0.075, CY)       # ^ ^ eyes
    A.box((1.3, 0.7, 0.72), loc=(0, -1.8, 2.55), color=WHITE, bevel=0.17, bseg=1, **kw)                # snout
    A.box((0.5, 0.22, 0.3), loc=(0, -2.16, 2.76), color=DARK, bevel=0.08, bseg=1, **kw)                # nose
    A.box((1.2, 0.2, 0.8), loc=(0, 0.46, 3.25), color=COB, **kw)                                       # back vent
    A.box((0.7, 0.06, 0.1), loc=(0, 0.57, 3.42), color=CY, **kw)
    A.box((0.7, 0.06, 0.1), loc=(0, 0.57, 3.12), color=CY, **kw)
    # thruster ears
    for sx in (-1, 1):
        d = Vector((sx * 0.62, 0.2, 0.76)).normalized()
        b = Vector((sx * 0.9, -0.45, 4.0))
        A.cone(0.36, 0.3, 1.3, loc=b + d * 0.65, rot=track(d), color=COB, seg=6, **kw)
        A.cone(0.38, 0.38, 0.26, loc=b + d * 1.2, rot=track(d), color=WHITE, seg=6, **kw)
        A.cone(0.27, 0.05, 0.62, loc=b + d * 1.64, rot=track(d), color=CY, seg=6, cap=False,
               vert_fn=lambda co, n, b=b, d=d: A.mix(CYB, CY, cl(((co - b).dot(d) - 1.35) / 0.6)))
        A.box((0.08, 0.14, 0.7), loc=b + d * 0.6 + Vector((sx * 0.31, -0.17, 0)), rot=track(d), color=CY, **kw)
    # body
    A.box((1.6, 2.4, 1.25), loc=(0, 0.75, 1.55), color=COB, bevel=0.28, bseg=1, **kw)
    A.box((1.25, 1.5, 0.32), loc=(0, 1.05, 2.22), color=WHITE, bevel=0.1, bseg=1, **kw)                # back saddle
    A.box((0.18, 1.1, 0.08), loc=(0, 1.05, 2.4), color=CY, **kw)                                       # back light
    A.box((1.1, 0.2, 0.8), loc=(0, -0.45, 1.5), color=WHITE, bevel=0.08, bseg=1, **kw)                 # chest plate
    for sx in (-1, 1):
        for y in (-0.1, 1.55):
            A.box((0.64, 0.64, 0.7), loc=(sx * 0.6, y, 0.62), color=WHITE, bevel=0.1, bseg=1, **kw)
            A.box((0.74, 0.88, 0.3), loc=(sx * 0.6, y - 0.08, 0.15), color=FOOT, **kw)
            A.box((0.74, 0.78, 0.5), loc=(sx * 0.62, y, 1.12), color=COB_D, bevel=0.1, bseg=1, **kw)
        A.cone(0.27, 0.27, 0.1, loc=(sx * 0.97, 1.55, 1.16), rot=(0, 90, 0), color=CY, seg=8, **kw)  # hip light
        A.cone(0.16, 0.16, 0.12, loc=(sx * 0.99, 1.55, 1.16), rot=(0, 90, 0), color=CYB, seg=8, **kw)
    A.box((0.3, 0.3, 1.15), loc=(0, 2.15, 2.4), rot=(-38, 0, 0), color=COB, bevel=0.06, bseg=1, **kw)  # tail
    A.box((0.34, 0.34, 0.3), loc=(0, 2.55, 2.9), rot=(-38, 0, 0), color=WHITE, **kw)


@M.spec("Pets", "Pet", True, 1500, ["REF-134", "REF-135"])
def AstroCat():
    # Mythic: slate-purple cat in an open-visor starry navy helmet with a silver lip, white suit with navy straps,
    # gold badge + jetpack cap, glowing cyan jet boots.
    SUIT, SUIT_D, NAVY, CAT, CAT_L, CAT_D = (248, 248, 255), (210, 214, 234), (36, 46, 112), (120, 110, 176), \
        (172, 164, 216), (86, 76, 136)
    GOLD, GOLD_L, CY, CYB, TEAL = (240, 190, 70), (255, 232, 140), (90, 240, 255), (215, 253, 255), (84, 214, 206)
    A.ellipsoid((0.92, 1.45, 0.9), loc=(0, 0.5, 1.95), color=SUIT, seg=10, rings=6,
                vert_fn=lambda co, n: A.mix(SUIT_D, SUIT, cl((co.z - 1.2) / 1.2)))
    A.ellipsoid((0.86, 0.85, 0.92), loc=(0, -0.62, 2.08), color=SUIT, seg=8, rings=5,
                vert_fn=lambda co, n: A.mix(SUIT_D, SUIT, cl((co.z - 1.3) / 1.2)))                 # chest
    A.ellipsoid((0.94, 0.14, 0.92), loc=(0, 1.15, 1.97), color=NAVY, seg=10, rings=4)              # waist strap
    A.prism(A.star_pts(5, 0.26, 0.11), 0.1, loc=(0, -1.45, 1.85), color=GOLD, side_color=GOLD_L)   # chest badge
    for sx in (-1, 1):
        for y in (-0.5, 1.45):
            x = sx * 0.52
            A.tube([(x, y, 1.6), (x, y, 0.62)], [0.28, 0.27], sides=6, color=SUIT, cap=False)
            A.cone(0.31, 0.31, 0.14, loc=(x, y, 0.74), color=NAVY, seg=6, cap=False)
            A.cone(0.33, 0.33, 0.34, loc=(x, y, 0.48), color=SUIT, seg=6, cap=False)
            A.cone(0.24, 0.37, 0.24, loc=(x, y, 0.2), color=CY, seg=6,
                   vert_fn=lambda co, n: A.mix((40, 214, 255), CYB, cl((co.z - 0.08) / 0.24)))     # glow pad
    A.box((0.78, 0.5, 0.72), loc=(0, 1.05, 2.95), color=SUIT, sharp=40)                            # jetpack
    A.ellipsoid((0.36, 0.24, 0.14), loc=(0, 1.05, 3.33), color=GOLD, seg=6, rings=3)
    tail = [(0, 1.85, 2.15), (0, 2.35, 2.55), (0, 2.6, 3.25), (0, 2.45, 3.95), (0, 2.12, 4.28)]
    A.tube(tail, [0.24, 0.23, 0.21, 0.2, 0.19], sides=6, color=NAVY, cap=False)
    A.ellipsoid((0.23, 0.23, 0.23), loc=(0, 2.06, 4.32), color=SUIT, seg=6, rings=3)               # tail tip
    # head
    Ch, Rh = (0, -0.92, 3.35), (0.86, 0.74, 0.76)
    A.ellipsoid(Rh, loc=Ch, color=CAT, seg=10, rings=7, vert_fn=lambda co, n: A.mix(CAT_D, CAT, cl((co.z - 2.7) / 0.9)))
    A.ellipsoid((0.4, 0.22, 0.24), loc=(0, -1.55, 3.08), color=CAT_L, seg=6, rings=4)              # muzzle
    A.ellipsoid((0.09, 0.06, 0.06), loc=(0, -1.76, 3.2), color=(70, 40, 90), seg=4, rings=3)       # nose
    for sx in (-1, 1):
        p, n = M.on_ell(Ch, Rh, sx * 0.36, 3.45)
        eye_c(p, n, 0.74, iris=TEAL, lo=(176, 252, 244), pupil=(24, 30, 50), roll=-sx * 8)
        wedge_ear((sx * 0.46, -0.9, 3.8), 0.3, 0.56, 0.34, (0, sx * 18, sx * 18), CAT, inner=(200, 154, 214))
    # helmet: open-front starry navy shell, silver lip, navy neck ring
    HC = Vector((0, -0.92, 3.42))
    Ro = 1.25
    shell(HC, Ro, 0.14, 70, outer=lambda co: A.mix((38, 44, 110), (96, 104, 184), cl((co.z - 2.6) / 2.0)),
          inner=lambda co: (22, 24, 66), rim=(226, 232, 248), seg=12, steps=4, cut=((0, 0, 2.5), (0, 0, 1)))
    glint_stroke(HC, Ro, (-0.86, -0.05, 0.5), (-0.38, 0.1, 0.92), 0.11)
    A.ring_band(0.66, 1.0, 0.3, seg=12, loc=(0, -0.92, 2.52), rot=(90, 0, 0), color=NAVY,
                face_fn=lambda c, n: (70, 84, 160) if n.z > 0.5 else None)
    rng = random.Random(134)
    placed = 0
    while placed < 3:  # stars on the outer glass, only on the visible shell
        d = Vector((rng.uniform(-1, 1), rng.uniform(-0.25, 1), rng.uniform(-0.2, 1))).normalized()
        p = HC + d * (Ro + 0.01)
        if p.z < 2.75 or d.y < -0.25:
            continue
        diamond(p, -d, rng.uniform(0.08, 0.12))
        placed += 1
    # gold orbit ring around the helmet (Mythic crest), tilted front-down, with a little moon bead
    ring_rot = (90 + 24, 0, 0)
    A.ring_band(1.5, 1.64, 0.08, seg=14, loc=tuple(HC), rot=ring_rot, color=GOLD,
                face_fn=lambda c, n: GOLD_L if n.z > 0.3 else None)
    th = math.radians(35)
    A.ellipsoid((0.15, 0.15, 0.15), loc=tuple(HC + rmat(ring_rot) @ Vector((1.57 * math.cos(th), 0, 1.57 * math.sin(th)))),
                color=GOLD_L, seg=6, rings=3)


# ------------------------------------------------------------------------------------------------ Section 5

@M.spec("Pets", "Pet", True, 1500, ["REF-136", "REF-137"])
def AlienJelly():
    # Rare: faceted lime-to-cyan jelly dome, three glossy eyes, eight square ribbon tentacles + four inner frills.
    LIME, CY = (140, 255, 80), (60, 230, 255)
    prof = [(0, 2.75), (1.4, 2.6), (1.95, 2.85), (2.05, 3.3), (1.92, 3.85), (1.55, 4.38), (0.95, 4.75), (0, 4.9)]
    A.lathe(prof, seg=12, color=LIME, smooth=False, vert_fn=lambda co, n: A.mix(CY, LIME, cl((co.z - 2.7) / 1.6)))

    def surf(x, z):  # front point + outward normal of the dome (surface of revolution)
        for (r0, z0), (r1, z1) in zip(prof[2:], prof[3:]):
            if z0 <= z <= z1:
                t = (z - z0) / (z1 - z0)
                r = r0 + (r1 - r0) * t
                dr = (r1 - r0) / (z1 - z0)
                y = -math.sqrt(max(0.0, r * r - x * x))
                n = Vector((x / r, y / r, -dr)).normalized()
                return Vector((x, y, z)) - n * 0.06, n
        raise ValueError(z)

    for x, z in ((0.0, 4.12), (-0.7, 3.56), (0.7, 3.56)):
        p, n = surf(x, z)
        eye_c(p, n, 0.92, seg=10, rings=6)
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        rad = Vector((math.cos(a), math.sin(a), 0))
        L = 2.5 + 0.2 * (-math.sin(a)) + (0.15 if k % 2 else -0.1)
        pts = []
        for i in range(6):
            t = i / 5
            rr = 1.22 + 0.16 * math.sin(t * math.pi * 1.2 + k) + 0.2 * t * t
            pts.append((rr * math.cos(a), rr * math.sin(a), 2.8 - t * L))
        A.tube(pts, [0.25, 0.23, 0.21, 0.19, 0.17, 0.15], sides=4, color=CY, smooth=False, ref=tuple(rad),
               vert_fn=lambda co, n: A.mix(LIME, CY, cl((co.z - 0.5) / 2.0)))
    for k in range(4):  # inner frills, shorter and paler
        a = math.radians(45 + 90 * k)
        rad = Vector((math.cos(a), math.sin(a), 0))
        pts = [(0.55 * math.cos(a) * (1 + 0.3 * t), 0.55 * math.sin(a) * (1 + 0.3 * t), 2.8 - t * 1.6)
               for t in (0.0, 0.33, 0.66, 1.0)]
        A.tube(pts, [0.2, 0.18, 0.15, 0.12], sides=4, color=(170, 250, 220), smooth=False, ref=tuple(rad),
               vert_fn=lambda co, n: A.mix((200, 255, 160), (150, 245, 255), cl((co.z - 1.3) / 1.4)))


@M.spec("Pets", "Pet", True, 1500, ["REF-138", "REF-139"])
def MoonRabbit():
    # Epic: pearly silver-blue rabbit with full cheeks, lavender ear lining with glowing tips, gold crescent mark and
    # two gold sparkles.
    SIL, SH, LAV, LAV_L, GOLD, GOLD_L = (236, 240, 255), (146, 162, 236), (150, 160, 248), (196, 204, 255), \
        (255, 214, 80), (255, 244, 186)
    EYE, EYE_LO, NOSE = (40, 26, 84), (120, 96, 196), (176, 150, 240)

    def pearl(z0, z1):
        return lambda co, n: A.mix(SH, SIL, cl((co.z - z0) / (z1 - z0) - 0.25 * max(0.0, co.y) / 1.2))

    blob((1.14, 1.14, 1.12), (0, 0.3, 1.1), bottom=0.14, top=0.04, seg=12, rings=8, color=SIL,
         vert_fn=pearl(0.0, 1.9))                                                                     # pear body
    Ch, Rh = (0, -0.2, 2.76), (1.26, 1.1, 1.12)
    blob(Rh, Ch, bottom=0.16, top=0.06, seg=14, rings=10, color=SIL, vert_fn=pearl(1.6, 3.4))       # jowly head
    for sx in (-1, 1):
        p, n = M.on_ell(Ch, Rh, sx * 0.5, 2.92)
        eye_c(p, n, 0.95, iris=EYE, lo=EYE_LO)
        er = (6, sx * 12, sx * -6)
        ec = (sx * 0.5, 0.05, 4.62)
        A.ellipsoid((0.42, 0.2, 1.3), loc=ec, rot=er, color=SIL, seg=8, rings=6, smooth=False,
                    vert_fn=lambda co, n: A.mix(SIL, LAV_L, cl((co.z - 5.0) / 0.8)))
        A.ellipsoid((0.27, 0.08, 1.0), loc=M.local(ec, er, (0, -0.15, -0.06)), rot=er, color=LAV, seg=6, rings=5,
                    smooth=False, vert_fn=lambda co, n: A.mix(LAV, (220, 226, 255), cl((co.z - 5.0) / 0.7)))
        A.ellipsoid((0.3, 0.42, 0.34), loc=(sx * 0.42, -0.78, 0.32), color=SIL, seg=8, rings=5,
                    vert_fn=pearl(0.0, 0.7))                                                          # front paws
        A.ellipsoid((0.42, 0.72, 0.28), loc=(sx * 0.9, 0.12, 0.26), color=SIL, seg=8, rings=5,
                    vert_fn=pearl(0.0, 0.5))                                                          # hind feet
    p, n = M.on_ell(Ch, Rh, 0.0, 2.6, -0.06)
    A.ellipsoid((0.12, 0.07, 0.09), loc=p, rot=M.facing(n), color=NOSE, seg=6, rings=3)
    crescent((0, 0, 3.5), 0.3, 110, 380, 0.12, n=10, sides=5, color=GOLD, project=ell_surf(Ch, Rh, 0.0),
             vert_fn=lambda co, n: A.mix(GOLD, GOLD_L, cl((co.z - 3.43) / 0.35)))
    A.ico(0.42, loc=(0, 1.5, 0.95), color=SIL, subdiv=1)                                             # tail puff
    mc = (1.42, -0.1, 4.25)  # floating gold moon + sparkles (Epic craft)
    crescent(mc, 0.36, 100, 370, 0.15, n=9, sides=5, flat=0.7, color=GOLD,
             vert_fn=lambda co, n: A.mix(GOLD, GOLD_L, cl((co.z - mc[2]) / 0.4 + 0.3)))
    diamond((1.15, -0.1, 4.95), (0, -1, 0), 0.16, color=GOLD_L)
    diamond((-1.3, -0.1, 4.55), (0, -1, 0), 0.13, color=GOLD_L)


@M.spec("Pets", "Pet", True, 1500, ["REF-140", "REF-141"])
def CraterGolem():
    # Legendary: floating moon-rock giant held together by glowing blue crystals; cratered head, chest gem,
    # crystal shoulders, crystal crown, big rock fists and orbiting crystal shards.
    G, G_L, G_D, FLOOR = (164, 164, 180), (198, 200, 214), (112, 112, 132), (88, 88, 108)
    CR, CR_L, CR_W = (60, 160, 255), (140, 230, 255), (228, 252, 255)

    def shade(z0, z1):
        return lambda co, n: A.mix(G_D, G_L, cl((co.z - z0) / (z1 - z0)))

    def crater(p, n, r):
        A.lathe([(1.25 * r, -0.05), (1.05 * r, 0.05), (0.88 * r, 0.0), (0, -0.08)], seg=8, loc=p, rot=track(n),
                colors=[G_L, G_D, FLOOR], smooth=False)

    Ch, Rh = (0, -0.05, 4.6), (1.22, 1.1, 1.08)
    rock(Rh, Ch, 11, jit=0.05, seg=10, rings=7, vert_fn=shade(3.6, 5.5))
    for sx in (-1, 1):  # glowing eyes in dark sockets
        p, n = M.on_ell(Ch, Rh, sx * 0.4, 4.45, -0.02)
        A.ellipsoid((0.33, 0.07, 0.31), loc=p, rot=M.facing(n), color=(62, 66, 90), seg=8, rings=3)
        A.ellipsoid((0.24, 0.1, 0.23), loc=p + n * 0.04, rot=M.facing(n), color=CR_L, seg=8, rings=4,
                    vert_fn=lambda co, nn, p=p: A.mix(CR_W, CR_L, cl((co - p).length / 0.22)))
    for x, z, r in ((-0.5, 5.08, 0.28), (0.52, 5.0, 0.22), (0.86, 4.15, 0.18)):
        p, n = M.on_ell(Ch, Rh, x, z, 0.03)
        crater(p, n, r)
    for d, r in (((-0.35, 0.75, 0.45), 0.3),):  # back crater
        d = Vector(d).normalized()
        crater(Vector(Ch) + Vector((d.x * Rh[0], d.y * Rh[1], d.z * Rh[2])) * 0.97, d, r)
    crystal((0.25, 0.1, 5.4), (0.25, 0.05, 1.0), 0.75, 0.15, CR, CR_L)                             # crown
    crystal((-0.12, 0.2, 5.45), (-0.35, 0.15, 1.0), 0.55, 0.12, CR, CR_L)
    # torso + chest gem
    rock((1.42, 0.92, 0.88), (0, 0.05, 2.72), 12, jit=0.06, seg=10, rings=6, vert_fn=shade(1.8, 3.7))
    hexo = [(0.6 * math.cos(math.radians(90 + 60 * i)), 0.6 * math.sin(math.radians(90 + 60 * i))) for i in range(6)]
    A.prism([(u * 1.28, v * 1.28) for u, v in hexo], 0.1, loc=(0, -0.8, 2.72), color=G_D, smooth=False)  # socket
    A.gem2(hexo, 0.22, 0.05, rim=0.12, inner=0.48, lift=0.06, loc=(0, -0.95, 2.72), color=CR, smooth=False,
           face_fn=lambda c, n: CR_W if math.hypot(c.x, c.z - 2.72) < 0.28 else (CR_L if n.x * 0.6 + n.z > 0 else CR))
    rock((0.8, 0.62, 0.42), (0, 0.1, 1.52), 13, jit=0.07, seg=8, rings=5, vert_fn=shade(1.1, 2.0))  # pelvis chunk
    for sx in (-1, 1):
        rock((0.66, 0.58, 0.5), (sx * 1.74, 0.05, 3.3), 14 + sx, jit=0.07, seg=8, rings=5, vert_fn=shade(2.8, 3.8))
        for off, d, L, r in (((0.0, 0.0), (0.25, 0.0, 1.0), 1.05, 0.19), ((0.28, -0.22), (0.75, -0.25, 0.7), 0.78, 0.15),
                             ((-0.2, 0.25), (0.05, 0.45, 0.9), 0.66, 0.13)):
            crystal((sx * (1.82 + off[0]), 0.05 + off[1], 3.6), (sx * d[0], d[1], d[2]), L, r, CR, CR_L)
        fx = sx * 2.1
        rock((0.74, 0.8, 0.68), (fx, -0.25, 1.0), 20 + sx, jit=0.08, seg=8, rings=6, vert_fn=shade(0.35, 1.7))  # fist
        for i in (-1, 1):  # knuckles across the front face
            rock((0.3, 0.24, 0.24), (fx + i * 0.26, -0.92, 1.12), 30 + sx * 3 + i, jit=0.1, seg=5, rings=4,
                 vert_fn=shade(0.8, 1.4))
        rock((0.22, 0.28, 0.24), (fx - sx * 0.62, -0.7, 1.18), 40 + sx, jit=0.1, seg=5, rings=4, color=G)  # thumb
    rock((0.22, 0.22, 0.19), (-1.55, 0.7, 5.35), 51, jit=0.15, seg=5, rings=4, vert_fn=shade(5.1, 5.6))   # orbiters
    crystal((1.45, 0.75, 5.3), (0.3, 0.1, 1.0), 0.6, 0.14, CR, CR_L)
    crystal((0.3, 1.35, 3.7), (-0.2, 0.3, 1.0), 0.55, 0.13, CR, CR_L)


@M.spec("Pets", "Pet", True, 1500, ["REF-142", "REF-143"])
def LunarWolf():
    # Mythic: sitting faceted silver-indigo wolf with a big chibi head, white chest ruff, glowing slanted eyes, gold
    # star mark and a big gold crescent halo with sparkles.
    SIL, SIL_D, IND, WH = (206, 210, 240), (122, 120, 196), (72, 62, 152), (242, 244, 255)
    GOLD, GOLD_W, EYE, NOSE = (255, 226, 112), (255, 250, 222), (214, 240, 255), (30, 28, 48)
    kw = dict(smooth=False)
    A.ellipsoid((0.92, 0.88, 1.22), loc=(0, 0.2, 1.66), color=SIL, seg=10, rings=7,
                vert_fn=lambda co, n: A.mix(SIL_D, SIL, cl((co.z - 0.5) / 1.6)), **kw)              # torso
    for sx in (-1, 1):
        A.ellipsoid((0.66, 0.92, 0.7), loc=(sx * 0.7, 0.45, 0.74), rot=(0, 0, sx * 8), color=SIL, seg=8, rings=6,
                    vert_fn=lambda co, n: A.mix(SIL_D, SIL, cl((co.z - 0.1) / 1.2)), **kw)          # haunch
        x = sx * 0.42
        A.tube([(x, -0.42, 1.55), (x, -0.62, 0.8), (x, -0.68, 0.3)], [0.33, 0.3, 0.27], sides=5, color=SIL,
               vert_fn=lambda co, n: A.mix(IND, SIL, cl((co.z - 0.4) / 0.5)), **kw)                 # front leg
        A.ellipsoid((0.31, 0.4, 0.2), loc=(x, -0.82, 0.18), color=IND, seg=8, rings=4, **kw)
        A.ellipsoid((0.3, 0.5, 0.2), loc=(sx * 0.95, 0.0, 0.18), color=IND, seg=8, rings=4, **kw)    # hind paw
    ruff = [(-0.82, 2.85), (0.82, 2.85), (0.74, 2.3), (0.54, 2.42), (0.47, 1.96), (0.23, 2.08), (0.0, 1.6),
            (-0.23, 2.08), (-0.47, 1.96), (-0.54, 2.42), (-0.74, 2.3)]
    A.prism(ruff, 0.42, loc=(0, -0.84, 0), color=WH, side_color=(214, 220, 248), bend=lambda u, v: 0.42 * u * u, **kw)
    # head
    Ch, Rh = (0, -0.34, 3.45), (1.08, 0.96, 0.92)
    A.ellipsoid(Rh, loc=Ch, color=SIL, seg=10, rings=7, vert_fn=lambda co, n: A.mix(SIL_D, SIL, cl((co.z - 2.7) / 1.1)),
                **kw)
    A.cone(0.48, 0.22, 0.85, loc=(0, -1.3, 3.06), rot=(90, 0, 0), color=(228, 232, 252), seg=6, **kw)    # snout
    A.ellipsoid((0.19, 0.13, 0.13), loc=(0, -1.74, 3.17), color=NOSE, seg=6, rings=4)
    for sx in (-1, 1):
        tuft = [(0, 0.34), (0.62, -0.02), (0.34, -0.07), (0.7, -0.4), (0, -0.3)]
        A.prism([(sx * u, v) for u, v in tuft], 0.3, loc=(sx * 0.86, -0.4, 3.1), rot=(0, 0, sx * 30), color=SIL,
                side_color=SIL_D, **kw)
        p, n = M.on_ell(Ch, Rh, sx * 0.44, 3.56)
        Rl = rmat(M.facing(n)) @ Matrix.Rotation(math.radians(-sx * 20), 3, "Y")
        A.ellipsoid((0.35, 0.05, 0.21), loc=p + Rl @ Vector((0, 0, 0.06)), rot=deg(Rl), color=IND, seg=8, rings=3)  # lid
        glow_eye(p + n * 0.03, n, 0.3, 0.135, -sx * 20)
        wedge_ear((sx * 0.56, -0.22, 4.12), 0.4, 1.0, 0.5, (0, sx * 14, sx * 16), SIL, inner=IND)
    p, n = M.on_ell(Ch, Rh, 0.0, 4.02, -0.05)
    diamond(p, n, 0.16, color=GOLD)                                                                   # star mark
    # tail with indigo tip
    tail = [(0.35, 1.0, 0.6), (0.95, 1.45, 0.75), (1.45, 1.35, 1.25), (1.65, 0.95, 1.9), (1.6, 0.62, 2.45)]
    tip = Vector(tail[-1])
    A.tube(tail, [0.3, 0.45, 0.5, 0.42, 0.0], sides=6, color=SIL,
           vert_fn=lambda co, n: A.mix(IND, SIL, cl(((co - tip).length - 0.6) / 0.5)), **kw)
    # crescent halo behind the head + sparkles
    hc = (0.15, 0.6, 4.8)
    crescent(hc, 1.2, 60, 330, 0.3, n=14, sides=6, flat=0.55, color=GOLD,
             vert_fn=lambda co, n: A.mix(GOLD, GOLD_W, cl((math.hypot(co.x - hc[0], co.z - hc[2]) - 1.12) / 0.25)))
    for p, s in (((1.6, 0.55, 5.5), 0.2), ((1.45, 0.55, 4.25), 0.14), ((-1.45, 0.55, 5.8), 0.13)):
        diamond(p, (0, -1, 0), s, color=GOLD_W)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:]
    M.run(argv)
