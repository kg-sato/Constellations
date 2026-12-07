"""batch_P1 (S4 Wave 2): Section 2 (Rainbow Cloudlands) and Section 3 (Thunder Spire) pets, built with artlib through the
models.py runner (same conventions: front = Blender -Y, 1 m = 1 stud, vertex colours only, bottom-centre pivot).

  "<blender.exe>" -b --factory-startup -P tools/art/batch_P1.py -- CloudSlime PrismFox ...

Palettes: Section 2 = pastel pink / sky blue / rainbow (ZonesConfig accent 255,120,210); Section 3 = electric blue / navy
with cyan + yellow bolts (accent 60,220,255). Rarity reads in the craft: Common plain, Uncommon + one feature, Rare +
crest/horn and full mane, Epic + glowing lightning wings, Legendary + layered rainbow wings and gold trim, Mythic + horns,
membrane wings, belly plates, spikes and a bolt aura.
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import models as M  # noqa: E402
import artlib as A  # noqa: E402

V = A.Vector
clamp01 = M.clamp01


def eye_c(p, n, s, iris, lo, sclera=None, hl=True, wide=1.0):
    """models.eye with colours: iris fades to `lo` at the bottom; optional sclera rim colour; white highlights."""
    rot = M.facing(n)
    R = A.Euler(tuple(math.radians(a) for a in rot), "XYZ").to_matrix()
    if sclera:
        A.ellipsoid((0.4 * s * wide, 0.1 * s, 0.46 * s), loc=p + R @ V((0, 0.03 * s, 0)), rot=rot, color=sclera, seg=8,
                    rings=4)
    A.ellipsoid((0.34 * s * wide, 0.14 * s, 0.4 * s), loc=p, rot=rot, color=iris, seg=8, rings=6,
                vert_fn=lambda co, nn: A.mix(iris, lo, clamp01(-(co.z - p.z) / (0.4 * s) - 0.15)))
    if hl:
        A.ellipsoid((0.11 * s, 0.06 * s, 0.11 * s), loc=p + R @ V((-0.1 * s, -0.115 * s, 0.14 * s)), rot=rot,
                    color=M.WHITE_HL, seg=6, rings=4)
        A.ellipsoid((0.05 * s, 0.04 * s, 0.05 * s), loc=p + R @ V((0.11 * s, -0.105 * s, -0.14 * s)), rot=rot,
                    color=M.WHITE_HL, seg=4, rings=3)


def brow(x, y, z, sx, color, w=0.5, tilt=18, t=0.16, depth=0.16):
    """Angry brow slab in front of a face at (x, y, z): the inner end (toward x = 0) dips by `tilt` degrees."""
    pts = [(-w / 2, -t / 2), (w / 2, -t / 2), (w / 2, t / 2), (-w / 2, t / 2)]
    A.prism(pts, depth, loc=(x, y, z), rot=(0, -sx * tilt, 0), color=color, sharp=30)


def bolt(scale, loc, rot, color, rim=None, depth=0.2):
    """models.BOLT lightning bolt (7 units tall, top at v = 0), scaled and centred on its middle."""
    pts = [((u - 0.4) * scale, (v + 3.5) * scale) for u, v in M.BOLT]
    A.prism(pts, depth, loc=loc, rot=rot, color=color, side_color=rim, sharp=30)


def puff_ring(n, rad, z, r, lo, hi, y0=0.0, seg=8, rings=5, squash=0.8):
    """Ring of cloud puffs (vertical white -> `lo` gradient on each puff)."""
    for k in range(n):
        a = 2 * math.pi * k / n + 0.3
        A.ellipsoid((r, r, r * squash), loc=(rad * math.cos(a), y0 + rad * math.sin(a), z), color=hi, seg=seg,
                    rings=rings, vert_fn=lambda co, nn: A.mix(lo, hi, clamp01((co.z - (z - r * squash)) / (1.6 * r))))


def leg(x, y, h, w, color, foot=None, foot_h=0.3, bevel=0.1, d=None, top=None, foot_bevel=None):
    """Box leg standing on the ground (top at `top` or h); optional sock/hoof box `foot_h` tall, a bit wider."""
    d = d or w
    top = top or h
    z0 = foot_h if foot else 0.0
    A.box((w, d, top - z0 + 0.05), loc=(x, y, (top + z0 - 0.05) / 2), color=color, bevel=bevel, bseg=1, sharp=35)
    if foot:
        fb = min(bevel, foot_h * 0.3) if foot_bevel is None else foot_bevel
        A.box((w + 0.06, d + 0.06, foot_h), loc=(x, y, foot_h / 2), color=foot, bevel=fb, bseg=1, sharp=35)


# ---------------------------------------------------------------- Section 2: Rainbow Cloudlands

PINK, SKY, CLOUD_W, CLOUD_B = (255, 170, 220), (150, 210, 255), (246, 251, 255), (176, 214, 246)


@M.spec("Pets", "Pet", True, 1500, ["REF-112", "REF-113"])
def CloudSlime():
    # Common: glossy pink -> sky-blue jelly cube with star eyes, sitting in a cloud ring.
    zb, zt = 1.0, 3.7
    A.box((3.0, 2.7, zt - zb), loc=(0, 0, (zb + zt) / 2), color=PINK, bevel=0.5, bseg=2,
          vert_fn=lambda co, nn: A.mix(SKY, PINK, clamp01((co.z - zb - 0.3) / (zt - zb - 0.6))))
    for loc, r in (((-0.72, -1.36, 3.08), (0.36, 0.035, 0.09)), ((-0.24, -1.36, 3.2), (0.1, 0.035, 0.07))):
        A.ellipsoid(r, loc=loc, rot=(0, -14, 0), color=(255, 255, 255), seg=6, rings=3)  # gloss streaks
    yf = -1.35
    for sx in (-1, 1):
        p = V((sx * 0.72, yf - 0.02, 2.35))
        A.ellipsoid((0.36, 0.1, 0.4), loc=p, color=(52, 30, 70), seg=8, rings=5,
                    vert_fn=lambda co, nn, p=p: A.mix((52, 30, 70), (150, 92, 180), clamp01(-(co.z - p.z) / 0.4 - 0.1)))
        A.prism(A.star_pts(5, 0.17, 0.075), 0.06, loc=(p.x - 0.02, yf - 0.11, p.z + 0.04), color=(255, 255, 255))
        A.ellipsoid((0.05, 0.03, 0.05), loc=(p.x + 0.15, yf - 0.1, p.z - 0.2), color=(255, 255, 255), seg=4, rings=3)
        A.ellipsoid((0.24, 0.04, 0.13), loc=(sx * 1.05, yf - 0.01, 1.95), color=(255, 150, 196), seg=6, rings=3)
    smile = [(-0.2, 0, 2.08), (-0.1, 0, 1.98), (0.0, 0, 1.95), (0.1, 0, 1.98), (0.2, 0, 2.08)]
    A.tube([(x, yf - 0.04, z) for x, _, z in smile], [0.045] * 5, sides=4, color=(60, 34, 70))
    puff_ring(8, 1.85, 0.75, 0.82, CLOUD_B, CLOUD_W, seg=10, rings=6)
    A.ellipsoid((1.7, 1.6, 0.55), loc=(0, 0, 0.55), color=CLOUD_B, seg=10, rings=4)  # closes the cloud's middle


def tri_gem(pts, front, back, base, rot, color, smooth=False, **kw):
    """Faceted bipyramid from an outline given relative to `base` (in the part's rotated XZ plane): the apexes sit on
    the outline's centroid, so ears / spikes / feathers read as chunky low-poly solids from every side."""
    cu = sum(p[0] for p in pts) / len(pts)
    cv = sum(p[1] for p in pts) / len(pts)
    A.gem([(u - cu, v - cv) for u, v in pts], front, back, loc=M.local(base, rot, (cu, 0, cv)), rot=rot, color=color,
          smooth=smooth, **kw)


VIVID = [(255, 96, 186), (255, 160, 70), (255, 226, 70), (96, 226, 128), (80, 196, 255), (160, 116, 255)]


def crystal_face(c, n, white=0.08, shift=0.0):
    """Saturated rainbow facets by facet direction (crystal tails, horns): flat shading keeps each facet one hue."""
    h = ((math.degrees(math.atan2(n.x, n.z + 0.6 * n.y)) + shift) % 360) / 60.0
    i = int(h) % 6
    return A.mix(A.mix(VIVID[i], VIVID[(i + 1) % 6], h - int(h)), (255, 255, 255), white + 0.25 * max(0.0, n.z))


CORAL, CORAL_D, CYAN, CYAN_L = (255, 128, 100), (236, 104, 82), (90, 230, 240), (176, 246, 250)


@M.spec("Pets", "Pet", True, 1500, ["REF-114", "REF-115"])
def PrismFox():
    # Uncommon: blocky coral fox, cyan cheeks / chest / socks / ear tips, rainbow crystal tail.
    hc = V((0, -0.6, 3.55))
    A.box((2.35, 1.75, 1.5), loc=hc, color=CORAL, bevel=0.28, bseg=1, sharp=35)                     # head
    cheek = [(-0.95, 0.12), (-0.55, 0.02), (0.0, -0.02), (0.55, 0.02), (0.95, 0.12), (1.5, -0.12), (1.08, -0.3),
             (1.3, -0.52), (0.62, -0.6), (0.0, -0.78), (-0.62, -0.6), (-1.3, -0.52), (-1.08, -0.3), (-1.5, -0.12)]
    A.prism([(u * 1.08, v) for u, v in cheek], 1.35, loc=(0, hc.y - 0.12, hc.z - 0.5), color=CYAN,
            side_color=(70, 206, 220), sharp=30)
    A.box((0.82, 0.55, 0.5), loc=(0, hc.y - 1.02, hc.z - 0.36), color=CYAN_L, bevel=0.14, bseg=1, sharp=35,
          face_fn=lambda c, n: CORAL if n.z > 0.5 else None)                                    # snout
    A.ellipsoid((0.17, 0.1, 0.12), loc=(0, hc.y - 1.31, hc.z - 0.2), color=(44, 32, 44), seg=6, rings=4)
    for sx in (-1, 1):
        eye_c(V((sx * 0.56, hc.y - 0.9, hc.z + 0.1)), V((sx * 0.18, -1, 0)).normalized(), 0.95, (50, 34, 88),
              (130, 104, 214), sclera=(250, 250, 252))
        er = (-6, sx * 16, 0)
        ec = (sx * 0.68, hc.y + 0.12, hc.z + 0.62)
        tri_gem([(-0.58, 0.0), (0.58, 0.0), (0.06, 1.32)], 0.24, 0.3, ec, er, CORAL)           # ear (faceted)
        tri_gem([(-0.4, 0.1), (0.44, 0.1), (0.06, 1.05)], 0.38, 0.05, ec, er, CYAN)            # inner ear
    A.box((1.5, 2.2, 1.3), loc=(0, 0.45, 1.85), color=CORAL, bevel=0.24, bseg=1, sharp=35)          # body
    ruff = [(-0.58, 0.45), (0.58, 0.45), (0.52, -0.15), (0.3, -0.02), (0.2, -0.62), (0.0, -0.3), (-0.2, -0.62),
            (-0.3, -0.02), (-0.52, -0.15)]
    A.prism(ruff, 0.55, loc=(0, -0.62, 2.25), color=CYAN, side_color=(70, 206, 220), sharp=30)
    for sx in (-1, 1):
        for y in (-0.38, 1.25):
            leg(sx * 0.45, y, 1.3, 0.5, CORAL, foot=CYAN, foot_h=0.42, bevel=0.1)
    A.lathe([(0, 0), (0.36, 0.3), (0.72, 1.1), (0.78, 1.75), (0.66, 2.45), (0.36, 3.0), (0, 3.3)], seg=6,
            loc=(0, 1.5, 2.0), rot=(-46, 0, 30), color=(255, 255, 255), smooth=False, face_fn=crystal_face)  # tail


PONY_W, PONY_S, LAV, PINK_E = (252, 252, 255), (226, 228, 240), (198, 178, 240), (255, 182, 214)
GOLD_H, GOLD_HL = (255, 204, 52), (255, 238, 150)


def lock(path, r0, r1, color, sides=5, flat=0.6):
    """Tapered hair lock / feather ribbon along `path` (radius r0 -> r1), slightly flattened."""
    n = len(path)
    A.tube(path, [r0 + (r1 - r0) * i / (n - 1) for i in range(n)], sides=sides, color=color, flat=flat)


def pony(head_c, body_c, hoof, eye_iris, eye_lo):
    """Shared chunky pony: rounded head + snout + neck + body + 4 legs with hooves + eyes + nostrils + ears."""
    hx, hy, hz = head_c
    A.box((2.1, 1.85, 1.9), loc=head_c, color=PONY_W, bevel=0.55, bseg=2)                        # head
    A.ellipsoid((0.9, 0.66, 0.64), loc=(0, hy - 0.82, hz - 0.6), color=PONY_W, seg=8, rings=6,
                vert_fn=lambda co, n: A.mix(PONY_W, PONY_S, clamp01((hz - 0.75 - co.z) / 0.4)))    # snout
    A.ellipsoid((0.78, 0.78, 0.95), loc=(0, hy + 0.4, hz - 1.1), color=PONY_W, seg=6, rings=4)   # neck
    A.box((1.85, 2.5, 1.6), loc=body_c, color=PONY_W, bevel=0.6, bseg=2)                         # body
    for sx in (-1, 1):
        A.ellipsoid((0.08, 0.05, 0.06), loc=(sx * 0.32, hy - 1.46, hz - 0.52), color=(214, 170, 190), seg=4,
                    rings=3)                                                                     # nostril
        eye_c(V((sx * 0.66, hy - 0.88, hz + 0.14)), V((sx * 0.35, -1, 0.05)).normalized(), 0.9, eye_iris, eye_lo)
        er = (-8, sx * 18, 0)
        ec = (sx * 0.64, hy + 0.15, hz + 0.78)
        tri_gem([(-0.3, 0.0), (0.3, 0.0), (0.04, 0.78)], 0.18, 0.2, ec, er, PONY_W)
        tri_gem([(-0.18, 0.08), (0.2, 0.08), (0.04, 0.6)], 0.24, 0.04, ec, er, PINK_E)
        for y in (body_c[1] - 0.8, body_c[1] + 0.85):
            leg(sx * 0.5, y, 0, 0.64, PONY_W, foot=hoof, foot_h=0.36, bevel=0.15, top=body_c[2] - 0.3,
                foot_bevel=0.0)


@M.spec("Pets", "Pet", True, 1500, ["REF-116", "REF-117"])
def SkyUnicorn():
    # Rare: white chunky pony, gold spiral horn, pastel rainbow mane + tail, lavender hooves.
    hc = (0.0, -0.95, 3.85)
    pony(hc, (0.0, 0.45, 1.85), LAV, (64, 36, 84), (168, 112, 186))
    prof = []
    for i in range(8):  # spiral-ridged horn: alternating fat / thin rings
        prof.append((0.3 * (1 - i / 8.0) * (1.0 if i % 2 == 0 else 0.78), 0.2 * i))
    prof.append((0.0, 1.72))
    A.lathe(prof, seg=6, loc=(0, hc[1] - 0.38, hc[2] + 0.84), rot=(22, 0, 0),
            colors=[GOLD_H if i % 2 == 0 else GOLD_HL for i in range(len(prof) - 1)])
    for sx in (-1, 1):  # mane: 3 nested locks per side, inner pink -> outer lilac
        for k, col in enumerate((M.RAIN[0], M.RAIN[2], M.RAIN[5])):
            o = 0.17 * k
            lock([(sx * (0.25 + o * 0.6), hc[1] + 0.05 + o, hc[2] + 0.78), (sx * (1.02 + o), hc[1] + 0.25 + o, hc[2] + 0.45),
                  (sx * (1.15 + o * 0.8), hc[1] + 0.45 + o, hc[2] - 0.4), (sx * (1.0 + o * 0.5), hc[1] + 0.7 + o, hc[2] - 1.25)],
                 0.36, 0.05, col, flat=0.75)
    for k, col in enumerate((M.RAIN[0], M.RAIN[4])):  # forelock curling beside the horn
        sx = -1 if k == 0 else 1
        lock([(sx * 0.12, hc[1] - 0.05, hc[2] + 1.02), (sx * 0.5, hc[1] - 0.55, hc[2] + 1.0), (sx * 0.7, hc[1] - 0.8, hc[2] + 0.6)],
             0.24, 0.04, col, flat=0.75)
    for k, col in enumerate((M.RAIN[0], M.RAIN[3], M.RAIN[4])):  # tail: three nested flowing curls
        o = 0.2 * k
        lock([(0, 1.35, 2.3 - o * 0.2), (0, 2.2 + o * 0.5, 2.75 - o * 0.6), (0, 2.65 + o, 2.35 - o), (0, 2.7 + o, 1.6 - o),
              (0, 2.4 + o * 0.6, 0.9 - o * 0.3)], 0.42, 0.05, col, sides=6, flat=0.8)


def feather_wing(sx, shoulder, arm, n, a0, a1, L0, L1, w, colors, sweep=14.0, cover=None, arm_r=(0.2, 0.1),
                 arm_color=(255, 255, 255), back=0.0, edge=None, smooth=False, thick=0.09):
    """Fan wing on side sx: a tube `arm` (points in the unswept wing frame, relative to the shoulder) and n leaf feathers
    rooted along it from the tip (k = 0: angle a0, length L0) to the base (angle a1, length L1); angles in degrees from
    +X (outward) toward +Z (up). cover = (scale, tint) adds a shorter covert row in front. edge(k) -> outline or None.
    The whole wing is swept back by `sweep` degrees about Z. Feathers are faceted bipyramids (tri_gem)."""
    S = V(shoulder)
    Rz = A.Matrix.Rotation(math.radians(sx * sweep), 3, "Z")
    pts = [S + Rz @ V((sx * x, y, z)) for x, y, z in arm]
    lock(pts, arm_r[0], arm_r[1], arm_color, sides=5, flat=0.8)

    def along(t):  # point on the arm polyline, t = 0 shoulder .. 1 tip
        f = t * (len(arm) - 1)
        i = min(int(f), len(arm) - 2)
        a, b = V(arm[i]), V(arm[i + 1])
        return a + (b - a) * (f - i)

    rows = [(1.0, None, 0.0)] + ([(cover[0], cover[1], -0.12)] if cover else [])
    for scale, tint, dy in rows:
        for k in range(n):
            f = k / max(1, n - 1)
            ang = math.radians(a0 + (a1 - a0) * f)
            L = (L0 + (L1 - L0) * f) * scale
            root = along(1.0 - 0.82 * f)
            b = math.degrees(math.atan2(math.cos(ang), math.sin(ang)))
            col = colors[k % len(colors)]
            if tint:
                col = A.mix(col, (255, 255, 255), tint)
            out = (edge(k) if edge else None) or [(-w * 0.4, 0.0), (w * 0.4, 0.0), (w * 0.5, 0.68 * L), (0.0, L),
                                                  (-w * 0.5, 0.68 * L)]
            base = S + Rz @ V((sx * root.x, root.y + dy - 0.02 * k + back * f, root.z))
            tri_gem([(sx * u, v) for u, v in out], thick, thick, base, (0, sx * b, sx * sweep), col, smooth=smooth)


GOLD_P1 = (255, 204, 64)


@M.spec("Pets", "Pet", True, 1500, ["REF-118", "REF-119"])
def RainbowPegasus():
    # Legendary: white pony with layered pastel-rainbow feather wings, gold hooves + forehead star, rainbow mane/tail.
    hc = (0.0, -1.0, 3.85)
    pony(hc, (0.0, 0.4, 1.85), GOLD_P1, (60, 40, 96), (150, 120, 220))
    A.prism(A.star_pts(5, 0.3, 0.13), 0.14, loc=(0, hc[1] - 0.95, hc[2] + 0.55), rot=(-12, 0, 0), color=GOLD_P1,
            side_color=(226, 158, 40), sharp=30)                                                # forehead star
    wing_cols = [A.mix(c, (255, 255, 255), 0.18) for c in VIVID]
    for sx in (-1, 1):
        feather_wing(sx, (0.62 * sx, 0.15, 2.6), [(0, 0, 0), (0.8, 0.05, 0.85), (1.6, 0.12, 1.4), (2.35, 0.18, 1.8)],
                     6, 50, -38, 2.2, 1.35, 0.9, wing_cols, cover=(0.55, 0.32), smooth=True, thick=0.12)
    for k, col in enumerate((M.RAIN[0], M.RAIN[2], M.RAIN[4])):  # forelock tuft between the ears
        x = (k - 1) * 0.22
        lock([(x, hc[1] + 0.25, hc[2] + 0.8), (x * 1.3, hc[1] - 0.2, hc[2] + 1.18), (x * 1.6, hc[1] - 0.62, hc[2] + 0.98)],
             0.2, 0.04, col, flat=0.8)
    for k, col in enumerate((M.RAIN[1], M.RAIN[4])):  # short mane down the back of the neck
        z = hc[2] + 0.55 - 0.6 * k
        lock([(0, hc[1] + 0.6, z), (0, hc[1] + 1.05 + 0.08 * k, z - 0.2), (0, hc[1] + 1.15 + 0.1 * k, z - 0.62)],
             0.24, 0.04, col, flat=0.6)
    for k, col in enumerate((M.RAIN[0], M.RAIN[4])):  # flowing tail
        o = 0.28 * k
        lock([(0, 1.3, 2.3 - o * 0.2), (0, 2.15 + o * 0.5, 2.6 - o * 0.6), (0, 2.6 + o, 2.2 - o), (0, 2.65 + o, 1.5 - o),
              (0, 2.35 + o * 0.6, 0.85 - o * 0.3)], 0.4, 0.05, col, sides=5, flat=0.8)



# ---------------------------------------------------------------- Section 3: Thunder Spire

E_BLUE, E_BLUE_D, E_BLUE_L, FROST, BOLT_Y, BOLT_YD, NAVY = (60, 150, 255), (40, 112, 222), (120, 192, 255),     (200, 230, 255), (255, 230, 40), (230, 170, 20), (24, 30, 62)
CYAN_G, CYAN_W = (60, 230, 255), (214, 252, 255)


def spike(root, d, L, r, color, seg=4, **kw):
    """Faceted cone spike from `root` along direction d (length L, base radius r)."""
    d = V(d).normalized()
    rot = tuple(math.degrees(a) for a in d.to_track_quat("Z", "Y").to_euler())
    A.cone(r, 0.0, L, loc=V(root) + d * (L / 2), rot=rot, color=color, seg=seg, smooth=False, **kw)


def glow_eye(p, n, s, outer, core, lo=None):
    """Glowing eye: `outer` disc fading to `lo` at the bottom, bright `core`, white glint."""
    eye_c(p, n, s, outer, lo or outer, hl=False)
    rot = M.facing(n)
    R = A.Euler(tuple(math.radians(a) for a in rot), "XYZ").to_matrix()
    A.ellipsoid((0.17 * s, 0.08 * s, 0.2 * s), loc=p + R @ V((0, -0.1 * s, 0)), rot=rot, color=core, seg=6, rings=4)
    A.ellipsoid((0.07 * s, 0.04 * s, 0.07 * s), loc=p + R @ V((-0.08 * s, -0.16 * s, 0.1 * s)), rot=rot,
                color=(255, 255, 255), seg=4, rings=3)


@M.spec("Pets", "Pet", True, 1500, ["REF-120", "REF-121"])
def SparkWolf():
    # Uncommon: boxy electric-blue wolf pup, spiky ruff, angry glowing eyes, yellow bolt markings.
    hc = V((0, -0.7, 3.45))
    A.box((2.1, 1.65, 1.6), loc=hc, color=E_BLUE, bevel=0.22, bseg=1, sharp=35)                    # head
    A.box((0.98, 0.8, 0.62), loc=(0, hc.y - 0.98, hc.z - 0.42), color=E_BLUE_L, bevel=0.16, bseg=1, sharp=35,
          face_fn=lambda c, n: E_BLUE if n.z > 0.5 else None)                                    # muzzle
    A.ellipsoid((0.22, 0.12, 0.14), loc=(0, hc.y - 1.4, hc.z - 0.18), color=NAVY, seg=6, rings=4)   # nose
    for sx in (-1, 1):
        glow_eye(V((sx * 0.52, hc.y - 0.84, hc.z + 0.12)), V((sx * 0.2, -1, 0)).normalized(), 0.82, (255, 214, 56),
                 CYAN_W, (255, 160, 24))
        brow(sx * 0.52, hc.y - 0.93, hc.z + 0.4, sx, E_BLUE_D, w=0.66, tilt=22, t=0.2, depth=0.14)
        er = (-4, sx * 14, 0)
        ec = (sx * 0.62, hc.y + 0.2, hc.z + 0.62)
        tri_gem([(-0.5, 0.0), (0.5, 0.0), (0.08, 1.15)], 0.24, 0.28, ec, er, E_BLUE)                 # ear
        tri_gem([(-0.3, 0.1), (0.34, 0.1), (0.06, 0.85)], 0.36, 0.04, ec, er, (120, 206, 255))        # inner ear
        bolt(0.1, (sx * 0.84, hc.y - 0.86, hc.z - 0.42), (0, sx * -14, 0), BOLT_Y, rim=BOLT_YD, depth=0.1)
        bolt(0.17, (sx * 0.81, 0.75, 1.85), (0, -20, sx * 90), BOLT_Y, rim=BOLT_YD, depth=0.1)     # haunch bolt
        for th in (-40, -12, 15, 42):  # ruff spikes framing the face
            a = math.radians(th)
            spike((sx * 0.85 * math.cos(a), hc.y - 0.1, hc.z + 0.62 * math.sin(a)),
                  (sx * math.cos(a), 0.2, math.sin(a)), 0.9, 0.32, E_BLUE)
        spike((sx * 0.28, hc.y - 0.1, hc.z + 0.7), (sx * 0.3, 0.35, 1.0), 0.6, 0.24, E_BLUE)           # crown tuft
    for th in (-70, -90, -110):  # chin ruff
        a = math.radians(th)
        spike((0.5 * math.cos(a), hc.y - 0.35, hc.z - 0.6), (math.cos(a), -0.35, math.sin(a)), 0.62, 0.24, E_BLUE_L)
    for k in range(3):  # spiky mane down the back of the neck
        spike((0, hc.y + 0.75 + 0.3 * k, hc.z + 0.55 - 0.45 * k), (0, 0.8, 0.6), 0.8 - 0.1 * k, 0.28, E_BLUE)
    A.box((1.6, 2.4, 1.35), loc=(0, 0.45, 1.8), color=E_BLUE, bevel=0.22, bseg=1, sharp=35)          # body
    for x in (-0.3, 0.0, 0.3):  # chest ruff
        spike((x, -0.6, 2.35 - abs(x) * 0.4), (x * 0.6, -0.5, -1.0), 0.75, 0.24, E_BLUE_L)
    for sx in (-1, 1):
        for y in (-0.35, 1.25):
            leg(sx * 0.48, y, 0, 0.56, E_BLUE, foot=E_BLUE_L, foot_h=0.36, bevel=0.1, top=1.3)
    A.tube([(0, 1.45, 2.15), (0, 2.0, 2.6), (0, 2.35, 3.25), (0, 2.45, 3.85)], [0.42, 0.4, 0.3, 0.0], sides=5,
           color=E_BLUE, smooth=False, vert_fn=lambda co, n: A.mix(E_BLUE, FROST, clamp01((co.z - 3.2) / 0.6)))
    for k, (sy, sz) in enumerate(((2.05, 2.6), (2.35, 3.15))):  # tail tufts
        for sx in (-1, 1):
            spike((sx * 0.2, sy, sz), (sx * 0.9, 0.6, 0.35), 0.55, 0.2, E_BLUE)
    for sx in (-1, 1):
        bolt(0.09, (sx * 0.33, 2.15, 2.95), (0, -30, sx * 90), BOLT_Y, rim=BOLT_YD, depth=0.08)     # tail bolt


OWL_N, OWL_W1, OWL_W2, OWL_C, GOLD_O, GOLD_OD = (40, 60, 130), (72, 112, 196), (96, 144, 222), (110, 160, 236),     (255, 200, 60), (226, 156, 36)


def zap(path, r0, r1, sides=4):
    """Glowing lightning stroke (cyan rim, white-hot front faces)."""
    lock(path, r0, r1, CYAN_G, sides=sides, flat=1.0)
    ob = A.PARTS[-1]
    ca = ob.data.color_attributes["Col"]
    hot = A.lin(A.mix(CYAN_G, CYAN_W, 0.55))
    for poly in ob.data.polygons:  # front-facing faces glow white-hot
        if poly.normal.y < -0.5:
            for li in poly.loop_indices:
                ca.data[li].color = hot


@M.spec("Pets", "Pet", True, 1500, ["REF-122", "REF-123"])
def ThunderOwl():
    # Rare: boxy navy owl, gold facial discs, big cyan eyes, crackling cyan lightning brows, spread wings, gold feet.
    A.box((2.3, 2.0, 1.95), loc=(0, 0.05, 1.6), color=OWL_N, bevel=0.3, bseg=1, sharp=35)          # body
    A.box((2.75, 2.25, 1.75), loc=(0, -0.05, 3.32), color=OWL_N, bevel=0.32, bseg=1, sharp=35)     # head
    yf = -1.18
    for sx in (-1, 1):
        A.cone(0.74, 0.74, 0.2, loc=(sx * 0.64, yf, 3.3), rot=(90, 0, 22.5), color=GOLD_O, seg=8, smooth=False,
               face_fn=lambda c, n: GOLD_OD if abs(n.y) < 0.5 else None)                      # facial disc
        p = V((sx * 0.62, yf - 0.12, 3.3))
        eye_c(p, V((0, -1, 0)), 1.22, CYAN_G, (40, 150, 230), sclera=None, hl=False)
        A.ellipsoid((0.2, 0.06, 0.24), loc=(p.x + sx * 0.03, p.y - 0.15, p.z - 0.02), color=(16, 22, 48), seg=8,
                    rings=4)                                                                 # pupil
        A.ellipsoid((0.11, 0.04, 0.11), loc=(p.x - 0.12, p.y - 0.2, p.z + 0.18), color=(255, 255, 255), seg=6,
                    rings=3)
        A.ellipsoid((0.05, 0.03, 0.05), loc=(p.x + 0.13, p.y - 0.19, p.z - 0.2), color=(255, 255, 255), seg=4,
                    rings=3)
        zap([(sx * 0.22, yf - 0.1, 3.82), (sx * 0.72, yf - 0.06, 4.08), (sx * 0.6, yf - 0.02, 4.4),
             (sx * 1.08, yf + 0.02, 4.7), (sx * 0.98, yf + 0.06, 4.98), (sx * 1.42, yf + 0.1, 5.32)], 0.2, 0.05)
        zap([(sx * 0.72, yf - 0.06, 4.08), (sx * 1.2, yf - 0.03, 4.18), (sx * 1.38, yf, 4.5)], 0.14, 0.04)
        zap([(sx * 1.08, yf + 0.02, 4.7), (sx * 1.52, yf + 0.04, 4.74)], 0.12, 0.03)
        feather_wing(sx, (sx * 1.1, 0.15, 2.6), [(0, 0, 0), (0.55, 0.05, 0.35), (1.15, 0.1, 0.6)], 6, 42, -66, 1.7,
                     1.05, 0.85, [OWL_W1, OWL_W2], cover=(0.5, -0.25), sweep=10, arm_r=(0.3, 0.16),
                     arm_color=OWL_N, thick=0.07, smooth=False)
        A.box((0.62, 0.55, 0.42), loc=(sx * 0.55, -0.3, 0.21), color=GOLD_O, bevel=0.1, bseg=1, sharp=35)  # foot
        for dx in (-0.2, 0.0, 0.2):
            spike((sx * 0.55 + dx, -0.5, 0.12), (dx * 0.6, -1, -0.1), 0.42, 0.11, GOLD_O)        # talons
    spike((0, yf - 0.05, 3.05), (0, -0.55, -1), 0.62, 0.26, GOLD_O)                               # beak
    mark = [(-0.24, 0.1), (-0.12, 0.1), (0.0, -0.02), (0.12, 0.1), (0.24, 0.1), (0.0, -0.18)]
    for z, xs in ((2.2, (-0.55, 0.0, 0.55)), (1.75, (-0.55, 0.0, 0.55)), (1.3, (-0.28, 0.28))):
        for x in xs:
            A.prism(mark, 0.08, loc=(x, -0.98, z), color=OWL_C, sharp=30)                      # chest scallops
    for k, b in enumerate((-24, 0, 24)):  # stubby tail fan
        tri_gem([(-0.24, 0.0), (0.24, 0.0), (0.0, 0.9)], 0.08, 0.08, (math.sin(math.radians(b)) * 0.3, 1.05, 1.0),
                (-120, b, 0), OWL_W1 if k != 1 else OWL_W2)


GRIF_B, GRIF_BD, GRIF_W, GRIF_TUFT = (70, 150, 255), (44, 110, 220), (246, 249, 255), (32, 72, 176)


def blade_wing(sx, shoulder, outline, rot, depth, base, tip, r_glow=0.6, inner=None):
    """Flat wing blade: outline [(u out, v up)] from the root (0, 0), prism of `depth`, colour `base` near the root
    glowing to `tip` beyond r_glow of its reach; inner = (scale, colour) adds a smaller front layer."""
    reach = max(math.hypot(u, v) for u, v in outline)
    R = A.Euler(tuple(math.radians(a) for a in rot), "XYZ").to_matrix()
    S = V(shoulder)

    def glow(co, n):
        l = R.inverted() @ (co - S)
        return A.mix(base, tip, clamp01((math.hypot(l.x, l.z) / reach - r_glow) / (1.0 - r_glow)))

    A.prism([(sx * u, v) for u, v in outline], depth, loc=S, rot=rot, color=base, vert_fn=glow, smooth=False)
    if inner:
        sc, col = inner
        A.prism([(sx * u * sc, v * sc) for u, v in outline], depth, loc=S + R @ V((0, -depth * 0.8, 0)), rot=rot,
                color=col, smooth=False)


@M.spec("Pets", "Pet", True, 1500, ["REF-124", "REF-125"])
def LightningGriffin():
    # Epic: azure eagle-lion, white bib, hooked gold beak, crest, raised wings with glowing cyan lightning edges,
    # gold talons in front, lion paws and tufted tail behind.
    hc = V((0, -1.05, 3.85))
    A.box((1.8, 2.8, 1.5), loc=(0, 0.45, 1.95), color=GRIF_B, bevel=0.3, bseg=1, sharp=35)          # body
    A.box((1.75, 1.6, 1.55), loc=hc, color=GRIF_B, bevel=0.3, bseg=1, sharp=35)                   # head
    A.box((1.4, 1.2, 1.1), loc=(0, -0.45, 3.0), color=GRIF_B, bevel=0.2, bseg=1, sharp=35)          # neck
    bib = [(-0.82, 0.3), (0.82, 0.3), (0.95, -0.35), (0.6, -1.0), (0.0, -1.55), (-0.6, -1.0), (-0.95, -0.35)]
    A.prism(bib, 1.1, loc=(0, hc.y - 0.15, hc.z - 0.75), color=GRIF_W, side_color=(222, 230, 246), sharp=30)
    beak = [(0.25, 0.28), (-0.35, 0.26), (-0.78, 0.05), (-0.9, -0.3), (-0.72, -0.48), (-0.62, -0.22),
            (-0.32, -0.3), (0.2, -0.25)]
    tri_gem(beak, 0.36, 0.36, (0, hc.y - 0.78, hc.z - 0.22), (0, 0, 90), GOLD_O,
            face_fn=lambda c, n: GOLD_OD if n.z < -0.4 else None)                               # hooked beak
    for sx in (-1, 1):
        p = V((sx * 0.5, hc.y - 0.82, hc.z + 0.22))
        eye_c(p, V((sx * 0.3, -1, 0)).normalized(), 0.78, CYAN_G, (30, 150, 226), hl=False)
        A.ellipsoid((0.13, 0.05, 0.16), loc=(p.x + sx * 0.02, p.y - 0.1, p.z - 0.02), color=(14, 22, 46), seg=6,
                    rings=4)
        A.ellipsoid((0.06, 0.03, 0.06), loc=(p.x - 0.07, p.y - 0.13, p.z + 0.1), color=(255, 255, 255), seg=4,
                    rings=3)
        brow(sx * 0.5, hc.y - 0.88, hc.z + 0.5, sx, GRIF_BD, w=0.62, tilt=24, t=0.2, depth=0.16)
        spike((sx * 0.55, hc.y + 0.55, hc.z + 0.55), (sx * 0.5, 0.8, 0.75), 0.85, 0.24, GRIF_B)    # side crest
        blade_wing(sx, (sx * 0.65, 0.05, 2.6),
                   [(0.0, 0.0), (0.3, 0.9), (0.95, 1.95), (1.85, 2.85), (1.45, 2.3), (1.95, 2.2), (1.25, 1.6),
                    (1.7, 1.45), (0.95, 0.95), (1.3, 0.75), (0.6, 0.35), (0.5, 0.0)],
                   (0, sx * 6, sx * 20), 0.22, GRIF_B, (120, 246, 255), r_glow=0.42, inner=(0.6, GRIF_BD))
        A.box((0.5, 0.5, 1.35), loc=(sx * 0.5, -0.6, 0.85), color=GRIF_B, bevel=0.1, bseg=1, sharp=35)  # fore leg
        A.box((0.6, 0.62, 0.34), loc=(sx * 0.5, -0.66, 0.17), color=GOLD_O, bevel=0.08, bseg=1, sharp=35)
        for dx in (-0.18, 0.0, 0.18):
            spike((sx * 0.5 + dx, -0.92, 0.1), (dx * 0.5, -1, -0.15), 0.38, 0.1, GOLD_O)           # talons
        leg(sx * 0.52, 1.35, 0, 0.58, GRIF_B, foot=(110, 180, 255), foot_h=0.32, bevel=0.1, top=1.4,
            foot_bevel=0.06)                                                                      # hind leg
    spike((0, hc.y + 0.6, hc.z + 0.7), (0, 0.6, 1.0), 1.0, 0.28, GRIF_B)                            # crest
    lock([(0, 1.7, 2.2), (0, 2.25, 2.0), (0, 2.6, 2.3), (0, 2.75, 2.85)], 0.17, 0.12, GRIF_B, sides=5, flat=1.0)
    for d in ((0, 0.2, 1), (0.6, 0.3, 0.7), (-0.6, 0.3, 0.7), (0, 0.9, 0.5)):                       # tail tuft
        spike((0, 2.75, 2.8), d, 0.6, 0.2, GRIF_TUFT)


DRG_C, DRG_CD, DRG_CL, SILVER, SILVER_D, SILVER_L = (60, 220, 240), (36, 168, 214), (150, 240, 255),     (190, 198, 216), (140, 150, 176), (232, 238, 248)
BOLT_M = (255, 240, 80)


@M.spec("Pets", "Pet", True, 1500, ["REF-126", "REF-127"])
def StormDragon():
    # Mythic: chunky cyan dragon, big swept silver horns + forehead horn, silver jaw / belly plates / claws / spines,
    # membrane wings with lightning veins, spade tail wrapped in a yellow-bolt aura.
    hc = V((0, -0.8, 3.75))
    A.box((2.15, 2.3, 1.95), loc=(0, 0.35, 1.75), color=DRG_C, bevel=0.42, bseg=1, sharp=35)        # body
    for k, (w, z) in enumerate(((1.08, 2.32), (1.22, 1.88), (1.16, 1.44), (0.96, 1.02))):          # belly plates
        A.box((w, 0.2, 0.38), loc=(0, -0.82 + 0.02 * k, z), rot=(-6, 0, 0), color=SILVER, sharp=30,
              face_fn=lambda c, n: SILVER_D if n.z < -0.5 else (SILVER_L if n.z > 0.5 else None))
    A.box((2.2, 1.85, 1.75), loc=hc, color=DRG_C, bevel=0.36, bseg=1, sharp=35)                    # head
    A.box((1.35, 1.0, 0.72), loc=(0, hc.y - 1.05, hc.z - 0.38), color=DRG_C, bevel=0.2, bseg=1, sharp=35)  # snout
    A.box((1.3, 1.05, 0.34), loc=(0, hc.y - 0.98, hc.z - 0.86), color=SILVER, sharp=30,
          face_fn=lambda c, n: SILVER_D if n.z < -0.5 else None)                               # silver jaw
    for sx in (-1, 1):
        A.ellipsoid((0.09, 0.05, 0.06), loc=(sx * 0.28, hc.y - 1.56, hc.z - 0.22), color=(20, 70, 90), seg=4, rings=3)
        p = V((sx * 0.55, hc.y - 0.95, hc.z + 0.18))
        eye_c(p, V((sx * 0.25, -1, 0)).normalized(), 1.0, (70, 226, 230), (24, 140, 170), hl=False)
        A.ellipsoid((0.1, 0.05, 0.15), loc=(p.x + sx * 0.05, p.y - 0.12, p.z - 0.03), color=(12, 30, 40), seg=6,
                    rings=4)
        A.ellipsoid((0.07, 0.03, 0.07), loc=(p.x - 0.1, p.y - 0.16, p.z + 0.12), color=(255, 255, 255), seg=4,
                    rings=3)
        brow(sx * 0.56, hc.y - 0.99, hc.z + 0.52, sx, DRG_CD, w=0.74, tilt=24, t=0.22, depth=0.16)
        hp = [(sx * 0.62, hc.y + 0.1, hc.z + 0.62), (sx * 0.92, hc.y + 0.55, hc.z + 1.2),
              (sx * 1.02, hc.y + 1.15, hc.z + 1.58), (sx * 0.95, hc.y + 1.85, hc.z + 1.66)]
        A.tube(hp, [0.4, 0.3, 0.18, 0.0], sides=6, color=SILVER, smooth=False,
               vert_fn=lambda co, n: A.mix(SILVER_D, SILVER, clamp01((co.z - hc.z - 0.6) / 1.0)))      # big horn
        for k in range(2):                                                                        # cheek frills
            spike((sx * 1.0, hc.y + 0.1 + 0.35 * k, hc.z - 0.2 + 0.25 * k), (sx * 1.0, 0.7, 0.25), 0.62, 0.2,
                  SILVER)
        # bat wing: glowing membrane, dark leading-edge bone, two lightning veins
        S = V((sx * 0.85, 0.35, 2.6))
        rot = (0, sx * 8, sx * 30)
        R = A.Euler(tuple(math.radians(a) for a in rot), "XYZ").to_matrix()
        wing = [(0.0, 0.0), (0.15, 0.95), (0.75, 1.85), (1.95, 2.45), (1.5, 1.75), (1.9, 1.2), (1.22, 1.02),
                (1.42, 0.42), (0.75, 0.45), (0.6, 0.0)]
        blade_wing(sx, S, wing, rot, 0.14, (70, 190, 236), DRG_CL, r_glow=0.3)
        bone = [S + R @ V((sx * u, -0.08, v)) for u, v in ((0.0, 0.0), (0.15, 0.95), (0.75, 1.85), (1.95, 2.45))]
        lock(bone, 0.16, 0.05, DRG_CD, sides=5, flat=1.0)
        for tip in ((1.5, 1.75), (1.22, 1.02)):
            zap([S + R @ V((sx * u, -0.1, v)) for u, v in ((0.35, 0.5), (0.7, 0.75), (0.75, 1.05), (tip[0] * 0.95,
                                                                                                  tip[1] * 0.97))],
                0.05, 0.02)
        for y in (-0.3, 1.05):                                                                    # stubby legs
            A.box((0.72, 0.8, 1.0), loc=(sx * 0.62, y, 0.5), color=DRG_C, bevel=0.14, bseg=1, sharp=35)
        for dx in (-0.2, 0.0, 0.2):
            spike((sx * 0.62 + dx, -0.68, 0.1), (dx * 0.4, -1, -0.1), 0.3, 0.1, SILVER)            # claws
    spike((0, hc.y - 0.5, hc.z + 0.82), (0, -0.25, 1), 0.78, 0.22, SILVER)                         # forehead horn
    for k in range(5):                                                                            # spine ridge
        spike((0, -0.2 + 0.42 * k, 2.68 - 0.05 * k if k else hc.z + 0.75), (0, 0.45, 1), 0.6 - 0.04 * k, 0.2, SILVER)
    tail = [(0, 1.3, 1.25), (0, 2.0, 0.85), (0.45, 2.75, 0.85), (0.95, 3.2, 1.3), (1.2, 3.35, 1.95)]
    A.tube(tail, [0.55, 0.45, 0.32, 0.2, 0.1], sides=6, color=DRG_C, smooth=False)
    for i in (1, 2, 3):                                                                           # tail spines
        spike(V(tail[i]) + V((0, 0, 0.4 - 0.08 * i)), (0, 0.2, 1), 0.42 - 0.06 * i, 0.15, SILVER)
    tri_gem([(-0.4, 0.0), (0.0, -0.32), (0.4, 0.0), (0.0, 0.7)], 0.12, 0.12, tail[-1], (0, 25, 0), DRG_CL)  # spade
    tip = V(tail[-1])
    for loc, rot, sc in ((tip + V((0.65, 0.0, 0.35)), (0, -35, 0), 0.13), (tip + V((-0.45, 0.1, 0.7)), (0, 25, 0), 0.11),
                         (tip + V((0.3, -0.15, -0.55)), (0, 70, 0), 0.1)):                          # bolt aura
        bolt(sc, loc, rot, BOLT_M, rim=(236, 186, 30), depth=0.14)
    for sx in (-1, 1):  # sparks crackling off the wing tips
        bolt(0.1, (sx * 2.75, 1.5, 4.7), (0, sx * 30, 0), BOLT_M, rim=(236, 186, 30), depth=0.12)
    zap([tip + V((0.6, 0.0, -0.2)), tip + V((0.85, 0.05, 0.05)), tip + V((0.75, 0.05, 0.3)), tip + V((1.0, 0.1, 0.5))],
        0.05, 0.02)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:]
    M.run(argv)
