"""batch_R (S4 polish round): rebuilds of the nine top pets for a harsh 8.5+ self-grade. Each builder started as a
copy of its batch_P1 / P2 / P3 spec and was then reworked; the shared shape helpers are imported from those batches
(read-only), so this file only holds the new specs. Same conventions as models.py: front = Blender -Y, 1 m = 1 stud,
vertex colours only, grounded bottom-centre pivot, < 1,500 tris per pet.

  "<blender.exe>" -b --factory-startup -P tools/art/batch_R.py -- StarHamster AstroCat ...

Polish goals: top rarities read as clearly more impressive than commons at 160 px (bigger wings / manes / horns /
crests, stronger colour blocking, gold rim accents) in the same chunky glossy cartoon style. StarHamster and AstroCat
drop the opaque open-front helmet shell (a single opaque MeshPart cannot be glass): they wear a readable solid space
kit instead (chunky collar ring, comm headset pods, antenna / orbit ring).
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import models as M  # noqa: E402
import batch_P1 as P1  # noqa: E402  (helpers only; its specs are overridden below)
import batch_P2 as P2  # noqa: E402
import batch_P3 as P3  # noqa: E402

A = M.A
V = A.Vector
cl = M.clamp01
GOLD_P1 = P1.GOLD_P1


def rmat(rot):
    return A.Euler(tuple(math.radians(a) for a in rot), "XYZ").to_matrix()


# ------------------------------------------------------------------------------------------------ Section 3

@M.spec("Pets", "Pet", True, 1500, ["REF-126", "REF-127"])
def StormDragon():
    # Mythic: chunky cyan dragon, big swept-back silver horns + forehead horn, silver jaw / belly plates / claws /
    # spines, angry brows, big storm wings (deep-blue membrane glowing cyan at the edge, silver bone, white-hot
    # lightning veins, yellow sparks), yellow bolt marks on the haunches, spade tail wrapped in a yellow-bolt aura.
    DRG_C, DRG_CD, DRG_CL = P1.DRG_C, P1.DRG_CD, P1.DRG_CL
    SILVER, SILVER_D, SILVER_L, BOLT_M = P1.SILVER, P1.SILVER_D, P1.SILVER_L, P1.BOLT_M
    MEMB = (40, 112, 222)
    hc = V((0, -0.8, 3.75))
    A.box((2.15, 2.3, 1.95), loc=(0, 0.35, 1.75), color=DRG_C, bevel=0.42, bseg=1, sharp=35,
          vert_fn=lambda co, n: A.mix(DRG_CD, DRG_C, cl(co.z / 1.6)))                            # body
    for k, (w, z) in enumerate(((1.1, 2.32), (1.24, 1.88), (1.18, 1.44), (0.98, 1.02))):          # belly plates
        A.box((w, 0.2, 0.38), loc=(0, -0.82 + 0.02 * k, z), rot=(-6, 0, 0), color=SILVER, sharp=30,
              face_fn=lambda c, n: SILVER_D if n.z < -0.5 else (SILVER_L if n.z > 0.5 else None))
    A.box((2.2, 1.85, 1.75), loc=hc, color=DRG_C, bevel=0.36, bseg=1, sharp=35)                    # head
    A.box((1.35, 1.0, 0.72), loc=(0, hc.y - 1.05, hc.z - 0.38), color=DRG_C, bevel=0.2, bseg=1, sharp=35)  # snout
    A.box((1.3, 1.05, 0.34), loc=(0, hc.y - 0.98, hc.z - 0.86), color=SILVER, sharp=30,
          face_fn=lambda c, n: SILVER_D if n.z < -0.5 else None)                               # silver jaw
    for sx in (-1, 1):
        A.ellipsoid((0.09, 0.05, 0.06), loc=(sx * 0.28, hc.y - 1.56, hc.z - 0.22), color=(20, 70, 90), seg=4, rings=3)
        p = V((sx * 0.55, hc.y - 0.95, hc.z + 0.18))
        P1.eye_c(p, V((sx * 0.25, -1, 0)).normalized(), 1.14, (90, 236, 240), (24, 140, 170), hl=False)
        A.ellipsoid((0.12, 0.05, 0.17), loc=(p.x + sx * 0.05, p.y - 0.13, p.z - 0.03), color=(12, 30, 40), seg=6,
                    rings=4)
        A.ellipsoid((0.08, 0.03, 0.08), loc=(p.x - 0.11, p.y - 0.18, p.z + 0.13), color=(255, 255, 255), seg=4,
                    rings=3)
        P1.brow(sx * 0.56, hc.y - 0.99, hc.z + 0.52, sx, DRG_CD, w=0.76, tilt=24, t=0.24, depth=0.18)
        hp = [(sx * 0.62, hc.y + 0.1, hc.z + 0.62), (sx * 0.98, hc.y + 0.5, hc.z + 1.3),
              (sx * 1.12, hc.y + 1.2, hc.z + 1.72), (sx * 1.02, hc.y + 2.05, hc.z + 1.9)]
        A.tube(hp, [0.46, 0.34, 0.2, 0.0], sides=6, color=SILVER, smooth=False,
               vert_fn=lambda co, n: A.mix(SILVER_D, SILVER_L, cl((co.z - hc.z - 0.6) / 1.2)))   # big horn
        for k in range(2):                                                                        # cheek frills
            P1.spike((sx * 1.0, hc.y + 0.1 + 0.35 * k, hc.z - 0.2 + 0.25 * k), (sx * 1.0, 0.7, 0.25), 0.7, 0.22,
                     SILVER)
        # storm wing: deep-blue membrane glowing cyan toward the edge, silver bone, white-hot lightning veins
        S = V((sx * 0.85, 0.4, 2.7))
        rot = (0, sx * 8, sx * 24)
        R = A.Euler(tuple(math.radians(a) for a in rot), "XYZ").to_matrix()
        k = 1.34
        wing = [(u * k, v * k) for u, v in ((0.0, 0.0), (0.15, 0.95), (0.75, 1.85), (1.95, 2.45), (1.5, 1.75),
                                            (1.9, 1.2), (1.22, 1.02), (1.42, 0.42), (0.75, 0.45), (0.6, 0.0))]
        P1.blade_wing(sx, S, wing, rot, 0.16, MEMB, (120, 236, 255), r_glow=0.45)
        bone = [S + R @ V((sx * u * k, -0.09, v * k)) for u, v in ((0.0, 0.0), (0.15, 0.95), (0.75, 1.85), (1.95, 2.45))]
        P1.lock(bone, 0.2, 0.06, SILVER, sides=5, flat=1.0)
        for tip in ((1.5, 1.75), (1.22, 1.02)):
            P1.zap([S + R @ V((sx * u * k, -0.11, v * k)) for u, v in ((0.35, 0.5), (0.7, 0.75), (0.75, 1.05),
                                                                       (tip[0] * 0.95, tip[1] * 0.97))], 0.06, 0.02)
        P1.bolt(0.15, (sx * 1.1, 0.95, 1.55), (0, -14, sx * 90), BOLT_M, rim=(236, 186, 30), depth=0.1)  # haunch bolt
        for y in (-0.3, 1.05):                                                                    # stubby legs
            A.box((0.74, 0.82, 1.0), loc=(sx * 0.62, y, 0.5), color=DRG_C, bevel=0.14, bseg=1, sharp=35,
                  vert_fn=lambda co, n: A.mix(DRG_CD, DRG_C, cl(co.z / 1.0)))
        for dx in (-0.2, 0.0, 0.2):
            P1.spike((sx * 0.62 + dx, -0.7, 0.1), (dx * 0.4, -1, -0.1), 0.34, 0.11, SILVER)          # claws
    P1.spike((0, hc.y - 0.5, hc.z + 0.82), (0, -0.25, 1), 0.85, 0.24, SILVER)                        # forehead horn
    for k in range(5):                                                                            # spine ridge
        P1.spike((0, -0.2 + 0.42 * k, 2.68 - 0.05 * k if k else hc.z + 0.75), (0, 0.45, 1), 0.66 - 0.04 * k, 0.22,
                 SILVER)
    tail = [(0, 1.3, 1.25), (0, 2.0, 0.85), (0.45, 2.75, 0.85), (0.95, 3.2, 1.3), (1.2, 3.35, 1.95)]
    A.tube(tail, [0.55, 0.45, 0.32, 0.2, 0.1], sides=6, color=DRG_C, smooth=False)
    for i in (1, 2, 3):                                                                           # tail spines
        P1.spike(V(tail[i]) + V((0, 0, 0.4 - 0.08 * i)), (0, 0.2, 1), 0.42 - 0.06 * i, 0.15, SILVER)
    P1.tri_gem([(-0.45, 0.0), (0.0, -0.34), (0.45, 0.0), (0.0, 0.78)], 0.13, 0.13, tail[-1], (0, 25, 0), DRG_CL)
    tip = V(tail[-1])
    for loc, rot, sc in ((tip + V((0.65, 0.0, 0.35)), (0, -35, 0), 0.13), (tip + V((-0.45, 0.1, 0.7)), (0, 25, 0), 0.11),
                         (tip + V((0.3, -0.15, -0.55)), (0, 70, 0), 0.1)):                          # bolt aura
        P1.bolt(sc, loc, rot, BOLT_M, rim=(236, 186, 30), depth=0.14)
    for sx in (-1, 1):  # sparks crackling off the wing tips
        P1.bolt(0.11, (sx * 3.3, 1.55, 5.45), (0, sx * 30, 0), BOLT_M, rim=(236, 186, 30), depth=0.12)
    P1.zap([tip + V((0.6, 0.0, -0.2)), tip + V((0.85, 0.05, 0.05)), tip + V((0.75, 0.05, 0.3)), tip + V((1.0, 0.1, 0.5))],
           0.05, 0.02)



# ------------------------------------------------------------------------------------------------ Section 4

@M.spec("Pets", "Pet", True, 1500, ["REF-130", "REF-131"])
def StarHamster():
    # Rare: chubby hamster in a solid space kit: chunky gold collar seal, white headset band with glowing cyan comm
    # pods, antenna with a gold star, gold chest star, cyan-flame jetpack. No fake glass bubble.
    OR, OR_D, CREAM, PINK, PINK_D, BLUSH = (255, 160, 70), (232, 124, 44), (255, 240, 215), (255, 176, 186), \
        (232, 112, 132), (255, 140, 160)
    GOLD, GOLD_L, GOLD_D = (240, 186, 56), (255, 230, 130), (204, 140, 34)
    WHITE, WHITE_D, CY, CYB, GREY = (246, 248, 252), (206, 214, 232), (60, 220, 255), (200, 250, 255), (150, 156, 172)
    fur = lambda z0, z1: (lambda co, n: A.mix(OR_D, OR, cl((co.z - z0) / (z1 - z0))))
    A.ellipsoid((1.42, 1.28, 1.45), loc=(0, 0.1, 1.45), color=OR, seg=10, rings=6, vert_fn=fur(0.2, 1.8))
    A.ellipsoid((1.0, 0.82, 1.02), loc=(0, -0.42, 1.28), color=CREAM, seg=8, rings=5)        # belly
    Ch, Rh = (0, -0.12, 3.22), (1.2, 1.05, 1.0)
    A.ellipsoid(Rh, loc=Ch, color=OR, seg=12, rings=7, vert_fn=fur(2.4, 3.6))
    M_C, M_R = (0, -0.72, 2.98), (0.9, 0.52, 0.56)
    A.ellipsoid(M_R, loc=M_C, color=CREAM, seg=8, rings=5)                                     # cheeks + muzzle
    for sx in (-1, 1):
        p, n = M.on_ell(Ch, Rh, sx * 0.44, 3.45)
        P2.eye_c(p, n, 0.78)
        p, n = M.on_ell(M_C, M_R, sx * 0.6, 3.02, -0.01)
        A.ellipsoid((0.2, 0.04, 0.13), loc=p, rot=M.facing(n), color=BLUSH, seg=6, rings=3)
        ec, er = (sx * 0.72, -0.12, 4.0), (0, sx * 22, 0)
        A.ellipsoid((0.36, 0.18, 0.34), loc=ec, rot=er, color=OR, seg=6, rings=4)
        A.ellipsoid((0.22, 0.06, 0.2), loc=M.local(ec, er, (0, -0.14, -0.02)), rot=er, color=PINK, seg=6, rings=3)
        A.ellipsoid((0.3, 0.3, 0.36), loc=(sx * 0.56, -1.08, 1.62), rot=(30, 0, sx * 30), color=OR, seg=6, rings=4)
        A.ellipsoid((0.36, 0.48, 0.15), loc=(sx * 0.58, -0.42, 0.14), color=PINK, seg=6, rings=4)  # feet
    p, n = M.on_ell(M_C, M_R, 0.0, 3.2, -0.02)
    A.ellipsoid((0.13, 0.08, 0.09), loc=p, rot=M.facing(n), color=PINK_D, seg=6, rings=3)
    # space kit: chunky gold collar seal (white inner band), headset arch, glowing comm pods, antenna + star
    A.ring_band(1.08, 1.58, 0.36, seg=12, loc=(0, -0.08, 2.17), rot=(90, 0, 0), color=GOLD,
                face_fn=lambda c, n: GOLD_L if n.z > 0.5 else (GOLD_D if n.z < -0.5 else None))
    A.tube([(-0.2, -1.22, 3.0), (-0.1, -1.25, 2.92), (0.0, -1.25, 2.98), (0.1, -1.25, 2.92), (0.2, -1.22, 3.0)],
           [0.035] * 5, sides=3, color=PINK_D)                                                   # w smile
    by = 0.3
    ky = math.sqrt(max(0.0, 1 - ((by - Ch[1]) / Rh[1]) ** 2))
    band = [(1.06 * Rh[0] * ky * math.cos(math.radians(a)), by, Ch[2] + 1.06 * Rh[2] * ky * math.sin(math.radians(a)))
            for a in range(0, 181, 20)]
    A.tube(band, [0.15] * len(band), sides=4, color=WHITE, flat=0.7, ref=(0, 1, 0),
           face_fn=lambda c, n: CY if abs(n.y) > 0.7 else None)
    for sx in (-1, 1):
        pc = V((sx * (1.06 * Rh[0] * ky + 0.02), by, Ch[2] - 0.05))
        A.cone(0.46, 0.4, 0.34, loc=pc, rot=(0, 90, 0), color=WHITE, seg=8,
               face_fn=lambda c, n: WHITE_D if abs(n.x) < 0.5 else None)                       # pod shell
        A.cone(0.3, 0.26, 0.2, loc=pc + V((sx * 0.22, 0, 0)), rot=(0, 90, 0), color=CY, seg=8,
               face_fn=lambda c, n: CYB if abs(n.x) > 0.5 else None)                           # glow lens
    d = V((-0.3, 0.12, 1.0)).normalized()
    b = V((-(1.06 * Rh[0] * ky + 0.1), by, Ch[2] + 0.3))
    A.tube([tuple(b), tuple(b + d * 1.25)], [0.07, 0.05], sides=5, color=GREY, cap=False)          # antenna
    A.gem2(A.star_pts(5, 0.36, 0.16), 0.1, 0.1, rim=0.12, loc=tuple(b + d * 1.55), color=GOLD_L, smooth=False,
           face_fn=lambda c, n: GOLD if abs(n.y) < 0.4 else None)
    A.gem2(A.star_pts(5, 0.3, 0.13), 0.08, 0.02, loc=(0, -1.25, 0.98), rot=(-14, 0, 0), color=GOLD_L, smooth=False,
           face_fn=lambda c, n: GOLD if M.star_parity(A.Vector((c.x, 0, c.z - 0.98)), 5, 90) else None)  # chest star
    # jetpack: white canister, gold bands, twin cyan flames
    A.box((1.1, 0.62, 1.15), loc=(0, 1.55, 1.95), color=WHITE, bevel=0.2, bseg=1, sharp=40)
    for z in (2.32, 1.6):
        A.box((1.14, 0.66, 0.14), loc=(0, 1.55, z), color=GOLD, sharp=40)
    for sx in (-1, 1):
        A.cone(0.18, 0.24, 0.22, loc=(sx * 0.3, 1.6, 1.28), color=GREY, seg=6, cap=False)
        A.cone(0.03, 0.22, 0.55, loc=(sx * 0.3, 1.6, 0.92), color=CY, seg=6,
               vert_fn=lambda co, n: A.mix(CY, CYB, cl((co.z - 0.7) / 0.45)))


@M.spec("Pets", "Pet", True, 1500, ["REF-134", "REF-135"])
def AstroCat():
    # Mythic: big-headed galaxy cat (navy-violet fur with nebula flecks and star sparkles) in a white space suit with
    # navy straps, chunky white + gold collar seal, wide tilted gold orbit ring with a gold planet and a cyan moon,
    # gold badge, jetpack with cyan flames, glowing cyan jet boots and a gold star on the tail tip.
    SUIT, SUIT_D, NAVY, NAVY_L = (248, 248, 255), (206, 210, 232), (36, 46, 112), (70, 84, 160)
    CAT, CAT_L, CAT_D = (100, 84, 184), (150, 136, 214), (40, 36, 104)
    GOLD, GOLD_L, GOLD_D, CY, CYB, TEAL = (240, 190, 70), (255, 232, 140), (206, 146, 40), (90, 240, 255),         (215, 253, 255), (84, 214, 206)
    A.ellipsoid((0.92, 1.45, 0.9), loc=(0, 0.5, 1.95), color=SUIT, seg=10, rings=6,
                vert_fn=lambda co, n: A.mix(SUIT_D, SUIT, cl((co.z - 1.2) / 1.2)))
    A.ellipsoid((0.86, 0.85, 0.92), loc=(0, -0.62, 2.08), color=SUIT, seg=8, rings=5,
                vert_fn=lambda co, n: A.mix(SUIT_D, SUIT, cl((co.z - 1.3) / 1.2)))                 # chest
    A.ellipsoid((0.95, 0.14, 0.93), loc=(0, 1.15, 1.97), color=NAVY, seg=10, rings=4)              # waist strap
    A.gem2(A.star_pts(5, 0.3, 0.13), 0.1, 0.03, loc=(0, -1.47, 1.85), rot=(-8, 0, 0), color=GOLD_L, smooth=False,
           face_fn=lambda c, n: GOLD if M.star_parity(A.Vector((c.x, 0, c.z - 1.85)), 5, 90) else None)  # badge
    for sx in (-1, 1):
        for y in (-0.5, 1.45):
            x = sx * 0.52
            A.tube([(x, y, 1.6), (x, y, 0.62)], [0.28, 0.27], sides=6, color=SUIT, cap=False)
            A.cone(0.31, 0.31, 0.14, loc=(x, y, 0.74), color=NAVY, seg=6, cap=False)
            A.cone(0.33, 0.33, 0.34, loc=(x, y, 0.48), color=SUIT, seg=6, cap=False)
            A.cone(0.24, 0.37, 0.24, loc=(x, y, 0.2), color=CY, seg=6,
                   vert_fn=lambda co, n: A.mix((40, 214, 255), CYB, cl((co.z - 0.08) / 0.24)))     # glow pad
    A.box((0.86, 0.52, 0.8), loc=(0, 1.1, 2.95), color=SUIT, bevel=0.14, bseg=1, sharp=40)          # jetpack
    A.box((0.9, 0.56, 0.14), loc=(0, 1.1, 3.28), color=GOLD, sharp=40)
    for sx in (-1, 1):
        A.cone(0.03, 0.17, 0.5, loc=(sx * 0.24, 1.2, 2.3), color=CY, seg=5,
               vert_fn=lambda co, n: A.mix(CY, CYB, cl((co.z - 2.1) / 0.4)))                      # jet flame
    tail = [(0, 1.85, 2.15), (0.2, 2.35, 2.55), (0.55, 2.6, 3.2), (0.85, 2.45, 3.85), (1.0, 2.15, 4.15)]
    A.tube(tail, [0.24, 0.23, 0.21, 0.2, 0.19], sides=6, color=NAVY, cap=False)
    A.gem2(A.star_pts(5, 0.42, 0.19), 0.12, 0.12, rim=0.14, loc=(1.05, 2.05, 4.42), rot=(0, 0, 90), color=GOLD_L,
           smooth=False, face_fn=lambda c, n: GOLD if abs(n.x) < 0.4 else None)                      # tail star
    # head: big chibi galaxy cat
    Ch, Rh = (0, -0.98, 3.5), (1.1, 0.94, 0.96)

    A.ellipsoid(Rh, loc=Ch, color=CAT, seg=12, rings=8, vert_fn=lambda co, n: A.mix(A.mix(CAT_D, CAT, cl(
        0.5 + (co.z - Ch[2]) / Rh[2] * 0.7)), (150, 84, 196), 0.35 * cl((co.y - Ch[1]) / Rh[1])))   # nebula back
    A.ellipsoid((0.5, 0.26, 0.3), loc=(0, -1.8, 3.12), color=CAT_L, seg=8, rings=4)                # muzzle
    A.ellipsoid((0.1, 0.06, 0.07), loc=(0, -2.05, 3.27), color=(236, 140, 190), seg=4, rings=3)    # nose
    for sx in (-1, 1):
        p, n = M.on_ell(Ch, Rh, sx * 0.45, 3.58)
        P2.eye_c(p, n, 0.92, iris=(22, 34, 56), lo=TEAL, roll=-sx * 8)
        P2.wedge_ear((sx * 0.58, -0.95, 4.1), 0.4, 0.78, 0.42, (0, sx * 16, sx * 20), CAT, inner=(236, 150, 214))
    for d, s in (((0.5, 0.7, 0.55), 0.13), ((-0.65, 0.5, 0.6), 0.11), ((0.1, 0.8, 0.8), 0.1), ((-0.35, -0.3, 0.9), 0.09),
                 ((0.75, -0.15, 0.6), 0.09), ((-0.9, 0.2, 0.1), 0.1), ((0.85, 0.45, -0.1), 0.1), ((0.0, 0.95, 0.2), 0.12)):
        p, n = P3.ell_point(Ch, Rh, d)
        P3.sparkle(p, n, s, (255, 255, 255))                                                      # star sparkles
    # collar seal + orbit ring (Mythic crest)
    A.ring_band(0.74, 1.12, 0.34, seg=12, loc=(0, -0.9, 2.6), rot=(90, 0, 0), color=SUIT,
                face_fn=lambda c, n: GOLD if n.z > 0.5 else (NAVY_L if n.z < -0.5 else None))
    ring_rot = (90 + 30, 0, -12)
    RC = V((0, -0.9, 3.5))
    A.ring_band(1.62, 1.86, 0.18, seg=14, loc=tuple(RC), rot=ring_rot, color=GOLD,
                face_fn=lambda c, n: GOLD_L if n.z > 0.3 else (GOLD_D if n.z < -0.3 else None))
    Rr = rmat(ring_rot)
    for th, r, col, hi in ((28, 0.26, GOLD, GOLD_L), (200, 0.2, CY, CYB)):
        t = math.radians(th)
        A.ellipsoid((r, r, r), loc=tuple(RC + Rr @ V((1.74 * math.cos(t), 0, 1.74 * math.sin(t)))), color=col, seg=8,
                    rings=4, vert_fn=lambda co, n, col=col, hi=hi, z=0: A.mix(col, hi, cl(n.z)))


# ------------------------------------------------------------------------------------------------ Section 2

@M.spec("Pets", "Pet", True, 1500, ["REF-118", "REF-119"])
def RainbowPegasus():
    # Legendary: white chunky pony with big raised wings (white covert row over a long pastel-rainbow primary fan),
    # full rainbow forelock + flowing neck mane + long rainbow tail, gold hooves, gold forehead star.
    W, WS = P1.PONY_W, P1.PONY_S
    hc = (0.0, -1.0, 3.85)
    hx, hy, hz = hc
    body_c = (0.0, 0.4, 1.85)
    A.box((2.1, 1.85, 1.9), loc=hc, color=W, bevel=0.55, bseg=2)                                # head
    A.ellipsoid((0.9, 0.66, 0.64), loc=(0, hy - 0.82, hz - 0.6), color=W, seg=8, rings=5,
                vert_fn=lambda co, n: A.mix(W, WS, cl((hz - 0.75 - co.z) / 0.4)))                 # snout
    A.ellipsoid((0.78, 0.78, 0.95), loc=(0, hy + 0.4, hz - 1.1), color=W, seg=6, rings=4)       # neck
    A.box((1.85, 2.5, 1.6), loc=body_c, color=W, bevel=0.6, bseg=2)                              # body
    for sx in (-1, 1):
        A.ellipsoid((0.08, 0.05, 0.06), loc=(sx * 0.32, hy - 1.46, hz - 0.52), color=(214, 170, 190), seg=4,
                    rings=3)                                                                     # nostril
        p, n = V((sx * 0.66, hy - 0.88, hz + 0.14)), V((sx * 0.35, -1, 0.05)).normalized()
        P1.eye_c(p, n, 0.92, (60, 40, 96), (150, 120, 220), hl=False)
        R = P2.rmat(M.facing(n))
        A.ellipsoid((0.11, 0.06, 0.11), loc=p + R @ V((-0.1, -0.12, 0.14)), rot=M.facing(n), color=M.WHITE_HL, seg=5,
                    rings=3)
        A.ellipsoid((0.05, 0.04, 0.05), loc=p + R @ V((0.1, -0.11, -0.13)), rot=M.facing(n), color=M.WHITE_HL, seg=4,
                    rings=2)
        er = (-8, sx * 18, 0)
        ec = (sx * 0.64, hy + 0.15, hz + 0.78)
        P1.tri_gem([(-0.3, 0.0), (0.3, 0.0), (0.04, 0.78)], 0.18, 0.2, ec, er, W)
        P1.tri_gem([(-0.18, 0.08), (0.2, 0.08), (0.04, 0.6)], 0.24, 0.04, ec, er, P1.PINK_E)
        for y in (body_c[1] - 0.8, body_c[1] + 0.85):                                             # round legs
            A.tube([(sx * 0.5, y, body_c[2] - 0.3), (sx * 0.5, y, 0.34)], [0.33, 0.3], sides=8, color=W, cap=False,
                   vert_fn=lambda co, n: A.mix(WS, W, cl(co.z / 1.0)))
            A.cone(0.36, 0.32, 0.38, loc=(sx * 0.5, y, 0.19), color=GOLD_P1, seg=8,
                   face_fn=lambda c, n: (255, 236, 150) if n.z > 0.5 else None)                   # gold hoof
    A.prism(A.star_pts(5, 0.34, 0.15), 0.14, loc=(0, hy - 0.95, hz + 0.55), rot=(-12, 0, 0), color=GOLD_P1,
            side_color=(226, 158, 40), sharp=30)                                                # forehead star
    # wings (REF-118): raised white arm, long flat rounded primaries stacked in rainbow tiers (pink at the tip down to
    # violet at the shoulder), a shorter white covert tier in front
    LEAF = [(-0.45, 0.0), (0.45, 0.0), (0.55, 0.62), (0.05, 1.0), (-0.5, 0.6)]
    arm = [(0.5, 2.75), (1.35, 3.45), (2.2, 4.1), (2.8, 4.6)]
    tiers = [A.mix(c, (255, 255, 255), 0.1) for c in P1.VIVID]
    for sx in (-1, 1):
        P3.arm_tube(sx, arm, [0.3, 0.24, 0.18, 0.12], 0.12, 16, W, sides=6)
        for i, col in enumerate(tiers):
            t = 1.0 - 0.17 * i
            (x, z), _ = P3.arm_point(arm, t)
            P3.feather(sx, (x, z), 55 - 13 * i, 1.9 + 0.18 * i, 0.7, 0.3 + 0.03 * i, LEAF, col, col, depth=0.15,
                       sweep=16, rim=A.mix(col, (90, 70, 120), 0.35))
        for i in range(4):
            t = 0.92 - 0.24 * i
            (x, z), _ = P3.arm_point(arm, t)
            col = A.mix(tiers[i], (255, 255, 255), 0.72)
            P3.feather(sx, (x, z), 46 - 17 * i, 1.0 + 0.05 * i, 0.62, 0.08, LEAF, col, W, depth=0.14, sweep=16,
                       rim=WS)
    for k, col in enumerate((M.RAIN[0], M.RAIN[2], M.RAIN[4])):  # forelock tuft between the ears
        x = (k - 1) * 0.24
        P1.lock([(x, hy + 0.25, hz + 0.8), (x * 1.3, hy - 0.2, hz + 1.2), (x * 1.7, hy - 0.66, hz + 0.98)],
                0.22, 0.04, col, flat=0.8)
    for k, col in enumerate((M.RAIN[0], M.RAIN[2], M.RAIN[4], M.RAIN[5])):  # flowing neck mane
        z = hz + 0.62 - 0.45 * k
        P1.lock([(0, hy + 0.55 + 0.1 * k, z), (0.12, hy + 1.05 + 0.12 * k, z - 0.15), (0.22, hy + 1.25 + 0.12 * k, z - 0.6)],
                0.27, 0.05, col, flat=0.6)
    for k, col in enumerate((M.RAIN[0], M.RAIN[2], M.RAIN[4])):  # long flowing tail
        o = 0.24 * k
        P1.lock([(0, 1.5, 2.35 - o * 0.2), (0, 2.25 + o * 0.5, 2.65 - o * 0.6), (0, 2.75 + o, 2.2 - o),
                 (0, 2.8 + o, 1.4 - o), (0, 2.45 + o * 0.6, 0.6 - o * 0.3)], 0.44, 0.05, col, sides=4, flat=0.8)



# ------------------------------------------------------------------------------------------------ Section 6

def scallop_ball(C, R, lobes, amp, rings, colfn=None, rot=(0, 0, 0), jit=0.0, seed=1, vert_fn=None):
    """Faceted ball with its poles on the Y axis (front/back) whose XZ outline is scalloped into `lobes` lobes
    (radius x (1 + amp * lobe(theta))): a lion mane / cloud puff that reads round from the side and star-lobed from the
    front. colfn(center, normal) -> sRGB per face. Returns the surface function (theta deg, phi deg from the front
    pole) -> point for placing sparkles on it."""
    seg = lobes * 2
    bm = P3.bmesh.new()
    P3.bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    rm = rmat(rot)

    def k(th):
        return 1.0 + amp * math.cos(lobes * th)

    def surf(th_deg, ph_deg):
        th, ph = math.radians(th_deg), math.radians(ph_deg)
        kk = k(th)
        return V(C) + rm @ V((math.sin(ph) * math.cos(th) * R[0] * kk, -math.cos(ph) * R[1],
                              math.sin(ph) * math.sin(th) * R[2] * kk))
    rng = P2.random.Random(seed)
    for v in bm.verts:
        x, y, z = v.co  # sphere poles on Z: map Z -> -Y (front pole), XY plane -> XZ plane
        th = math.atan2(y, x)
        kk = k(th) * (1.0 + rng.uniform(-jit, jit))
        v.co = V(C) + rm @ V((x * R[0] * kk, -z * R[1], y * R[2] * kk))
    P3.bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    A._obj(bm, (255, 255, 255), smooth=False, face_fn=colfn, vert_fn=vert_fn)
    return surf


@M.spec("Pets", "Pet", True, 1500, ["REF-146", "REF-147"])
def CosmicLion():
    # Legendary: golden Leo cub framed by a huge faceted galaxy mane (a scalloped 9-lobe nebula ball that stays round
    # from the side, plus a layered front ring), star sparkles, gold Leo brow star, star-gem tail tuft.
    GOLD, GOLD_D, CREAM, NOSE = (255, 195, 60), (226, 150, 40), (255, 232, 170), (150, 70, 80)
    M1, M2, M3, MAG, LAV = (54, 24, 120), (88, 40, 172), (124, 62, 206), (226, 86, 214), (176, 120, 246)
    STAR, STAR_D = (255, 236, 130), (246, 176, 50)

    def nebula(c, n, light=0.0):
        h = P3.h01(c)
        if h < 0.08:
            col = LAV
        elif h < 0.26:
            col = MAG
        else:
            col = (M1, M2, M3)[int(h * 7) % 3]
        return A.mix(col, (255, 255, 255), light * max(0.0, -n.y) * 0.25)

    # body + legs
    CB, RB = (0.0, 0.55, 1.62), (1.05, 1.5, 0.95)
    A.ellipsoid(RB, loc=CB, color=GOLD, seg=10, rings=7, vert_fn=lambda co, n: A.mix(GOLD_D, GOLD, cl(
        0.5 + (co.z - CB[2]) / RB[2] * 0.6)))
    for sx in (-1, 1):
        for y, r in ((-0.45, 0.4), (1.45, 0.44)):
            A.tube([(sx * 0.62, y, 1.45), (sx * 0.64, y, 0.32)], [r, r * 0.92], sides=8, color=GOLD, cap=False,
                   vert_fn=lambda co, n: A.mix(GOLD_D, GOLD, cl(co.z / 1.2)))
            A.ellipsoid((0.46, 0.55, 0.3), loc=(sx * 0.64, y - 0.1, 0.3), color=GOLD, seg=6, rings=4,
                        face_fn=lambda c, n: CREAM if n.z < -0.2 or c.y < -0.62 else None)
        A.ellipsoid((0.5, 0.75, 0.6), loc=(sx * 0.62, 1.4, 1.5), color=GOLD, seg=6, rings=4)  # haunch
    # tail with star tuft
    A.tube([(0, 1.95, 1.85), (0, 2.45, 2.15), (0, 2.75, 2.75), (0, 2.7, 3.35)], [0.17, 0.15, 0.13, 0.11], sides=6,
           color=GOLD, cap=False)
    A.gem2(A.star_pts(5, 0.66, 0.3), 0.24, 0.24, rim=0.16, loc=(0, 2.7, 3.8), rot=(0, 0, 90), color=STAR,
           smooth=False, face_fn=lambda c, n: STAR if M.star_parity(A.Vector((c.y - 2.7, 0, c.z - 3.8)), 5, 90) == 0
           else STAR_D)
    # mane: scalloped nebula ball behind the head + a layered front ring offset by half a lobe
    MC, MR = (0.0, 0.2, 3.3), (2.15, 1.45, 2.05)

    def neb_v(co, n):  # smooth nebula field: violet base, magenta clouds, lilac glow toward the lobe tips
        f = math.sin(1.7 * co.x + 0.4) * math.sin(1.9 * co.z + 1.1) * math.cos(1.3 * co.y + 0.6)
        base = A.mix(M1, M3, cl(0.5 + 0.5 * math.sin(2.3 * co.z - 1.4 * co.x + 2.0 * co.y)))
        col = A.mix(base, MAG, cl((f - 0.2) / 0.5))
        r = math.hypot(co.x - MC[0], co.z - MC[2]) / MR[0]
        return A.mix(col, LAV, cl((r - 0.95) / 0.3) * 0.6)
    surf = scallop_ball(MC, MR, 9, 0.24, 7, jit=0.06, seed=146, vert_fn=neb_v)
    A.gem2(A.star_pts(9, 2.05, 1.72, start=110), 0.32, 0.2, rim=0.0, inner=0.0, loc=(0, -1.08, 3.3), color=M2,
           smooth=False, face_fn=nebula)
    # head
    CH, RH = (0.0, -1.0, 3.2), (1.22, 1.0, 1.08)
    A.ellipsoid(RH, loc=CH, color=GOLD, seg=12, rings=8, vert_fn=lambda co, n: A.mix(GOLD_D, GOLD, cl(
        0.65 + (co.z - CH[2]) / RH[2] * 0.5)))
    for sx in (-1, 1):
        A.ellipsoid((0.44, 0.24, 0.42), loc=(sx * 0.74, -1.25, 4.08), rot=(0, sx * 18, 0), color=GOLD, seg=6, rings=4)
        A.ellipsoid((0.24, 0.08, 0.22), loc=(sx * 0.72, -1.47, 4.05), rot=(0, sx * 18, 0), color=(222, 128, 104),
                    seg=6, rings=3)
    A.ellipsoid((0.74, 0.32, 0.42), loc=(0, -1.82, 2.72), color=CREAM, seg=8, rings=5)                # muzzle
    A.gem([(0, -0.16), (0.24, 0.1), (-0.24, 0.1)], 0.12, 0.05, loc=(0, -2.14, 3.0), color=NOSE, smooth=False)
    A.tube([(-0.26, -2.1, 2.7), (-0.13, -2.15, 2.6), (0, -2.16, 2.7), (0.13, -2.15, 2.6), (0.26, -2.1, 2.7)],
           [0.04] * 5, sides=4, color=NOSE)                                                       # cat smile
    P3.eye_cheap(CH, RH, 0.5, 3.42, 1.05)
    p, n = M.on_ell(CH, RH, 0.0, 3.98, 0.02)
    A.gem2(A.star_pts(5, 0.32, 0.14), 0.1, 0.02, loc=p, rot=M.facing(n), color=STAR, smooth=False)  # Leo brow star
    for i in range(9):  # sparkles on the lobe tips
        th = 20 + 40 * i + 20
        sparkle_at = V(MC) + (surf(th, 40 + 12 * (i % 2)) - V(MC)) * 0.94
        P3.sparkle(sparkle_at, (sparkle_at - V(MC)).normalized(), 0.13 if i % 3 else 0.15,
                   (255, 255, 255) if i % 3 else (255, 210, 250))
    for th, ph in ((15, 110), (95, 125), (160, 100), (230, 120), (300, 140)):  # star specks on the back of the mane
        q = V(MC) + (surf(th, ph) - V(MC)) * 0.94  # facets are chords: sit the speck just inside the lobe
        P3.sparkle(q, (q - V(MC)).normalized(), 0.12, (255, 255, 255))



# ------------------------------------------------------------------------------------------------ Section 5

@M.spec("Pets", "Pet", True, 1500, ["REF-140", "REF-141"])
def CraterGolem():
    # Legendary: floating moon-rock giant held together by glowing crystal light: broad cratered body with a big
    # glowing hex chest gem and cyan crack veins, cratered head with glowing eyes and a crystal crown, crystal
    # shoulder clusters, big floating rock fists at the sides, hover crystal under the hips, orbiting shards.
    G_L, G_D, FLOOR = (200, 206, 226), (80, 86, 122), (58, 62, 92)
    CR, CR_L, CR_W = (54, 150, 255), (130, 226, 255), (230, 252, 255)

    def shade(z0, z1):
        return lambda co, n: A.mix(G_D, G_L, cl((co.z - z0) / (z1 - z0) + 0.15 * n.z))

    def crater(p, n, r):
        A.lathe([(1.25 * r, -0.05), (1.05 * r, 0.06), (0.86 * r, 0.0), (0, -0.08)], seg=8, loc=p, rot=P2.track(n),
                colors=[G_L, G_D, FLOOR], smooth=False)

    def vein(pts, r=0.07):  # glowing crack: cyan rim, white-hot core faces toward the viewer
        A.tube(pts, [r] * len(pts), sides=3, color=CR_L, smooth=False,
               vert_fn=lambda co, n: CR_W if n.y < -0.5 else CR_L)

    # hover crystal + hips
    P2.crystal((0, 0.05, 1.0), (0, 0, -1), 0.95, 0.24, CR, CR_L)
    P2.rock((0.95, 0.72, 0.5), (0, 0.1, 1.25), 13, jit=0.07, seg=8, rings=5, vert_fn=shade(0.8, 1.8))
    # torso: broad boulder, chest gem in a dark socket, glowing cracks
    TC, TR = (0, 0.05, 2.62), (1.62, 1.0, 1.0)
    P2.rock(TR, TC, 12, jit=0.05, seg=10, rings=6, vert_fn=shade(1.7, 3.6))
    hexo = [(0.66 * math.cos(math.radians(90 + 60 * i)), 0.66 * math.sin(math.radians(90 + 60 * i))) for i in range(6)]
    A.prism([(u * 1.3, v * 1.3) for u, v in hexo], 0.12, loc=(0, -0.86, 2.6), color=FLOOR, smooth=False)  # socket
    A.gem2(hexo, 0.3, 0.05, rim=0.14, inner=0.5, lift=0.06, loc=(0, -1.0, 2.6), color=CR, smooth=False,
           face_fn=lambda c, n: CR_W if math.hypot(c.x, c.z - 2.6) < 0.3 else (CR_L if n.x * 0.6 + n.z > 0 else CR))
    for sx in (-1, 1):
        vein([(sx * 0.72, -0.86, 2.82), (sx * 0.95, -0.78, 3.05), (sx * 1.1, -0.68, 2.95), (sx * 1.32, -0.48, 3.2)])
        vein([(sx * 0.66, -0.86, 2.35), (sx * 0.92, -0.76, 2.2), (sx * 1.0, -0.72, 1.98)], 0.06)
    # head
    Ch, Rh = (0, -0.05, 4.42), (1.12, 1.0, 1.0)
    P2.rock(Rh, Ch, 11, jit=0.05, seg=10, rings=7, vert_fn=shade(3.5, 5.4))
    for sx in (-1, 1):  # glowing eyes in dark sockets
        p, n = M.on_ell(Ch, Rh, sx * 0.4, 4.3, -0.02)
        A.ellipsoid((0.34, 0.08, 0.3), loc=p, rot=M.facing(n), color=FLOOR, seg=8, rings=3)
        A.ellipsoid((0.25, 0.1, 0.22), loc=p + n * 0.05, rot=M.facing(n), color=CR_L, seg=8, rings=4,
                    vert_fn=lambda co, nn, p=p: A.mix(CR_W, CR_L, cl((co - p).length / 0.22)))
        A.prism([(-0.3, -0.06), (0.3, -0.06), (0.3, 0.06), (-0.3, 0.12)], 0.2, loc=(sx * 0.42, p.y + 0.02, 4.68),
                rot=(0, -sx * 16, 0), color=G_D, sharp=30)                                         # stone brow
    for x, z, r in ((-0.5, 4.95, 0.27), (0.58, 4.88, 0.2), (0.82, 4.0, 0.17)):
        p, n = M.on_ell(Ch, Rh, x, z, 0.03)
        crater(p, n, r)
    for d, r in (((-0.35, 0.75, 0.45), 0.3), ((0.5, 0.8, -0.1), 0.22)):  # back craters
        d = V(d).normalized()
        crater(V(Ch) + V((d.x * Rh[0], d.y * Rh[1], d.z * Rh[2])) * 0.97, d, r)
    for b, d, L, r in (((0.25, 0.1, 5.25), (0.3, 0.05, 1.0), 1.05, 0.2), ((-0.2, 0.25, 5.3), (-0.4, 0.2, 1.0), 0.8, 0.16),
                       ((0.0, -0.3, 5.3), (0.05, -0.35, 1.0), 0.6, 0.13)):
        P2.crystal(b, d, L, r, CR, CR_L)                                                          # crown
    for sx in (-1, 1):
        P2.rock((0.7, 0.62, 0.56), (sx * 1.78, 0.05, 3.25), 14 + sx, jit=0.07, seg=8, rings=5, vert_fn=shade(2.7, 3.8))
        for off, d, L, r in (((0.0, 0.0), (0.3, 0.0, 1.0), 1.3, 0.24), ((0.3, -0.25), (0.8, -0.3, 0.65), 0.95, 0.18),
                             ((-0.25, 0.28), (0.05, 0.5, 0.9), 0.8, 0.16)):
            P2.crystal((sx * (1.86 + off[0]), 0.05 + off[1], 3.6), (sx * d[0], d[1], d[2]), L, r, CR, CR_L)
        fx = sx * 2.45                                                                             # floating fist
        P2.rock((0.8, 0.86, 0.76), (fx, -0.3, 1.95), 20 + sx, jit=0.1, seg=6, rings=4, rot=(0, 0, 30),
                vert_fn=shade(1.2, 2.7))
        P2.rock((0.7, 0.26, 0.24), (fx, -1.0, 2.18), 30 + sx, jit=0.12, seg=6, rings=4,
                vert_fn=shade(1.7, 2.4))                                                              # knuckle ridge
        P2.rock((0.22, 0.26, 0.2), (fx - sx * 0.66, -0.75, 1.78), 40 + sx, jit=0.1, seg=4, rings=4,
                vert_fn=shade(1.4, 2.2))                                                              # thumb
        vein([(fx - sx * 0.1, -0.95, 2.55), (fx + sx * 0.2, -0.9, 2.3), (fx, -1.0, 2.05)], 0.05)
    P2.rock((0.22, 0.22, 0.19), (-1.65, 0.7, 5.3), 51, jit=0.15, seg=5, rings=4, vert_fn=shade(5.1, 5.6))  # orbiters
    P2.crystal((1.6, 0.75, 5.15), (0.3, 0.1, 1.0), 0.65, 0.15, CR, CR_L)
    P2.crystal((0.3, 1.35, 3.6), (-0.2, 0.3, 1.0), 0.6, 0.14, CR, CR_L)



@M.spec("Pets", "Pet", True, 1500, ["REF-142", "REF-143"])
def LunarWolf():
    # Mythic: sitting faceted moon wolf, silver top fading to deep indigo legs / paws / tail tip, big white spiky chest
    # ruff with a gold crescent pendant, fierce glowing eyes, tall ears with indigo lining, a big fluffy tail curled to
    # the front, and a thick gold crescent halo with sparkles.
    SIL, SIL_D, IND, IND_D, WH = (200, 208, 246), (120, 122, 206), (74, 62, 166), (46, 36, 118), (248, 250, 255)
    GOLD, GOLD_W, GOLD_D, NOSE = (255, 218, 96), (255, 250, 222), (220, 160, 50), (30, 28, 48)
    kw = dict(smooth=False)
    fade = lambda z0, z1: (lambda co, n: A.mix(IND, SIL, cl((co.z - z0) / (z1 - z0))))
    A.ellipsoid((0.94, 0.9, 1.24), loc=(0, 0.2, 1.66), color=SIL, seg=10, rings=7, vert_fn=fade(0.6, 2.8), **kw)  # torso
    for sx in (-1, 1):
        A.ellipsoid((0.68, 0.94, 0.72), loc=(sx * 0.72, 0.45, 0.74), rot=(0, 0, sx * 8), color=SIL, seg=8, rings=6,
                    vert_fn=fade(0.0, 1.5), **kw)                                                    # haunch
        x = sx * 0.42
        A.tube([(x, -0.42, 1.55), (x, -0.62, 0.8), (x, -0.68, 0.3)], [0.34, 0.31, 0.28], sides=5, color=SIL,
               vert_fn=fade(0.3, 1.5), **kw)                                                         # front leg
        A.ellipsoid((0.33, 0.42, 0.21), loc=(x, -0.84, 0.18), color=IND_D, seg=8, rings=4, **kw)
        A.ellipsoid((0.32, 0.52, 0.21), loc=(sx * 0.98, 0.0, 0.18), color=IND_D, seg=8, rings=4, **kw)  # hind paw
    ruff = [(-0.96, 2.95), (0.96, 2.95), (0.9, 2.3), (0.64, 2.46), (0.58, 1.86), (0.3, 2.06), (0.0, 1.42),
            (-0.3, 2.06), (-0.58, 1.86), (-0.64, 2.46), (-0.9, 2.3)]
    A.prism(ruff, 0.46, loc=(0, -0.86, 0), color=WH, side_color=(206, 212, 246), bend=lambda u, v: 0.4 * u * u, **kw)
    P2.crescent((0, -1.17, 1.98), 0.2, 120, 400, 0.085, n=8, sides=4, color=GOLD,
                vert_fn=lambda co, n: A.mix(GOLD_D, GOLD_W, cl((co.z - 1.85) / 0.35)))           # gold pendant
    # head
    Ch, Rh = (0, -0.34, 3.48), (1.1, 0.98, 0.94)
    A.ellipsoid(Rh, loc=Ch, color=SIL, seg=10, rings=7, vert_fn=lambda co, n: A.mix(SIL_D, SIL, cl((co.z - 2.9) / 1.0)),
                **kw)
    A.cone(0.5, 0.22, 0.88, loc=(0, -1.32, 3.08), rot=(90, 0, 0), color=(232, 236, 254), seg=6, **kw)    # snout
    A.ellipsoid((0.2, 0.14, 0.14), loc=(0, -1.78, 3.19), color=NOSE, seg=6, rings=4)
    for sx in (-1, 1):
        tuft = [(0, 0.38), (0.78, 0.0), (0.42, -0.08), (0.86, -0.46), (0.3, -0.34), (0, -0.36)]
        A.prism([(sx * u, v) for u, v in tuft], 0.32, loc=(sx * 0.86, -0.38, 3.1), rot=(0, 0, sx * 30), color=SIL,
                side_color=SIL_D, **kw)                                                              # cheek ruff
        p, n = M.on_ell(Ch, Rh, sx * 0.45, 3.6)
        Rl = P2.rmat(M.facing(n)) @ A.Matrix.Rotation(math.radians(-sx * 20), 3, "Y")
        A.ellipsoid((0.37, 0.05, 0.22), loc=p + Rl @ V((0, 0, 0.07)), rot=P2.deg(Rl), color=IND, seg=8, rings=3)  # lid
        P2.glow_eye(p + n * 0.03, n, 0.31, 0.14, -sx * 20, edge=(96, 176, 255))
        P2.wedge_ear((sx * 0.58, -0.24, 4.14), 0.44, 1.2, 0.54, (0, sx * 14, sx * 14), SIL, inner=IND)
    p, n = M.on_ell(Ch, Rh, 0.0, 4.06, -0.05)
    P2.diamond(p, n, 0.22, color=GOLD)                                                                # star mark
    # big fluffy tail curling round the left side to the front, indigo tip
    tail = [(-0.4, 1.0, 0.55), (-1.05, 1.25, 0.7), (-1.55, 0.85, 1.0), (-1.75, 0.15, 1.35), (-1.55, -0.55, 1.6),
            (-1.15, -0.95, 1.7)]
    tip = V(tail[-1])
    A.tube(tail, [0.32, 0.5, 0.6, 0.58, 0.44, 0.0], sides=6, color=SIL,
           vert_fn=lambda co, n: A.mix(IND, A.mix(SIL_D, SIL, cl((co.z - 0.6) / 1.2)), cl(((co - tip).length - 0.55) / 0.6)),
           **kw)
    # thick gold crescent halo behind the head + sparkles
    hc = (0.15, 0.62, 4.85)
    P2.crescent(hc, 1.3, 58, 332, 0.4, n=16, sides=6, flat=0.85, color=GOLD,
                vert_fn=lambda co, n: A.mix(GOLD_D, GOLD_W, cl((math.hypot(co.x - hc[0], co.z - hc[2]) - 1.05) / 0.5)))
    for p, s in (((1.7, 0.55, 5.6), 0.22), ((1.6, 0.55, 4.2), 0.15), ((-1.55, 0.55, 5.9), 0.15), ((-1.85, 0.4, 3.4), 0.13)):
        P2.diamond(p, (0, -1, 0), s, color=GOLD_W)



@M.spec("Pets", "Pet", True, 1500, ["REF-148", "REF-149"])
def StarlightPhoenix():
    # Mythic: magenta firebird, gold V bib, three tall curling gold flame plumes on the crown, big raised wings
    # (magenta coverts, orange secondaries, long magenta -> orange -> gold primaries with gold edges), gold feet with
    # flame tufts, three long starlight tail streamers with star tips.
    MAG, MAG_D, ORA, GOLD, PALE = (255, 70, 190), (206, 40, 156), (255, 132, 70), (255, 205, 70), (255, 242, 176)
    GOLD_D = (230, 150, 40)
    C, R = (0.0, 0.0, 1.9), (1.3, 1.2, 1.5)
    A.ellipsoid(R, loc=C, color=MAG, seg=12, rings=8, vert_fn=lambda co, n: A.mix(MAG_D, MAG, cl(
        0.55 + (co.z - C[2]) / R[2] * 0.5)))
    z0 = C[2]

    def ys(u, v):
        return C[1] - R[1] * math.sqrt(max(0.0, 1 - (u / R[0]) ** 2 - ((v - C[2]) / R[2]) ** 2))
    bib = [(-0.9, 0.15), (-0.45, 0.32), (0, 0.25), (0.45, 0.32), (0.9, 0.15), (0.6, -0.18), (0.74, -0.32),
           (0.36, -0.62), (0.46, -0.74), (0, -0.98)]
    bib += [(-u, v) for u, v in reversed(bib[5:9])]
    bib = [(u, z0 + v) for u, v in bib]
    P3.decal(bib, ys, GOLD, off=0.06, sharp=40, vert_fn=lambda co, n: A.mix(GOLD, PALE, cl((co.z - z0) / 0.6 + 0.4))
             if abs(n.y) > 0.3 or n.z > 0.5 else GOLD_D)
    P3.eye_cheap(C, R, 0.55, z0 + 0.66, 1.02)
    p, n = M.on_ell(C, R, 0.0, z0 + 0.22, 0.1)
    A.cone(0.34, 0.03, 0.62, loc=p + n * 0.26, rot=(104, 0, 0), color=GOLD, seg=8,
           face_fn=lambda c, nn: GOLD_D if nn.z < -0.3 else None)
    # crown: three tall flame plumes curling back (REF-148) + two short side licks
    top = C[2] + R[2]
    for x, h, lean, r0 in ((0.0, 2.3, 0.0, 0.5), (-0.5, 1.7, -0.9, 0.42), (0.5, 1.7, 0.9, 0.42)):
        b = V((x * 0.8, 0.1 + 0.15 * abs(x), top - 0.45 - 0.25 * abs(x)))
        pts = [b, b + V((lean * 0.15, 0.05, h * 0.4)), b + V((lean * 0.45, 0.35, h * 0.75)),
               b + V((lean * 0.75, 0.8, h * 0.95)), b + V((lean * 0.9, 1.2, h * 0.92))]
        A.tube([tuple(q) for q in pts], [r0 * 0.7, r0, r0 * 0.85, r0 * 0.45, 0.0], sides=6, flat=0.4, ref=(0, 1, 0),
               color=GOLD, vert_fn=lambda co, nn, b=b, h=h: P3.ramp([ORA, GOLD, GOLD, PALE], (co.z - b.z) / h))
    # wings: raised fans from a short arm; long gold-edged primaries, orange secondaries, magenta coverts
    arm = [(0.95, z0 + 0.4), (1.75, z0 + 1.0), (2.45, z0 + 1.65)]
    for sx in (-1, 1):
        P3.feather_row(sx, arm, 6, (0.0, 1.0), (-30, 74), (1.9, 2.9), 0.66, 0.44, P3.BLADE, MAG, GOLD, 18,
                       cols=[MAG, MAG, ORA, GOLD, PALE], rim=GOLD_D)
        P3.feather_row(sx, arm, 5, (0.0, 0.92), (-36, 60), (1.25, 1.75), 0.66, 0.3, P3.BLADE, MAG, ORA, 18,
                       cols=[MAG, MAG, ORA])
        A.tube([tuple(A.Matrix.Rotation(math.radians(sx * 18), 3, "Z") @ V((sx * x, 0.22, z))) for x, z in arm],
               [0.3, 0.24, 0.14], sides=6, color=MAG, cap=False)                                  # wing arm
        A.ellipsoid((0.38, 0.48, 0.15), loc=(sx * 0.45, -0.3, 0.15), color=GOLD, seg=8, rings=4)   # feet
        A.tube([(sx * 0.45, -0.1, 0.25), (sx * 0.5, 0.0, 0.62)], [0.12, 0.14], sides=4, color=GOLD_D, cap=False)
        for k, a in enumerate((-35, 0)):  # flame tufts at the ankles
            P3.feather(sx, (0.42 + 0.12 * k, 0.55), 180 + a + 25, 0.7, 0.32, -0.05 - 0.05 * k, P3.POINT, GOLD, PALE,
                       t0=0.2, depth=0.14)
    # tail streamers (vertical ribbons) with star tips
    for sx, dz, ln in ((0, 0.0, 1.0), (-1, -0.25, 0.85), (1, -0.25, 0.85)):
        pts = [(sx * 0.25, 0.9, 1.0), (sx * 0.55, 1.75, 0.65 + dz), (sx * 0.85, 2.6 * ln + 0.3, 0.6 + dz),
               (sx * 1.05, 3.3 * ln + 0.2, 0.95 + dz), (sx * 1.1, 3.6 * ln + 0.15, 1.45 + dz)]
        L0 = V(pts[0])
        A.tube(pts, [0.32, 0.3, 0.24, 0.15, 0.0], sides=4, flat=0.35, ref=(1, 0, 0), color=MAG,
               vert_fn=lambda co, n, L0=L0: P3.ramp([MAG, ORA, GOLD, PALE], (co - L0).length / 3.4))
        P3.sparkle(pts[-1], (0, 1, 0), 0.13, PALE)



@M.spec("Pets", "Pet", True, 1500, ["REF-150", "REF-151"])
def NebulaDragon():
    # Secret: chibi celestial dragon built for power: faceted purple body, big layered gold chest armour, glowing
    # gold-white eyes under stern brow ridges, thick gold horns sweeping back, tall gold crown with a magenta gem, gold
    # cheek spikes, tall bat wings with nebula membranes (violet -> magenta -> blue), gold bones and constellation
    # lines + stars, spiked tail with a gold spade. Scaled 1.12x so the Secret tier reads biggest.
    PUR, PUR_L, PUR_D, MAG, BLU = (104, 52, 190), (146, 88, 222), (62, 28, 132), (255, 104, 236), (90, 120, 255)
    GOLD, GOLD_D, GLOW, WHITE = (255, 200, 70), (220, 150, 40), (255, 236, 150), (255, 255, 250)
    shade = lambda C, R: (lambda co, n: A.mix(PUR_D, PUR_L, cl(0.5 + (co.z - C[2]) / R[2] * 0.55)))
    # body, belly armour, legs, arms
    CB, RB = (0.0, 0.2, 1.75), (1.18, 1.02, 1.3)
    A.ellipsoid(RB, loc=CB, color=PUR, seg=10, rings=7, vert_fn=shade(CB, RB), smooth=False)

    def ysb(u, v):
        return CB[1] - RB[1] * math.sqrt(max(0.0, 1 - (u / RB[0]) ** 2 - ((v - CB[2]) / RB[2]) ** 2))
    for i, (zc, w, hgt) in enumerate(((2.5, 0.86, 0.3), (1.92, 0.8, 0.29), (1.38, 0.62, 0.26))):
        plate = [(-w, zc + hgt * 0.55), (-w * 0.5, zc + hgt), (w * 0.5, zc + hgt), (w, zc + hgt * 0.55),
                 (w * 0.8, zc - hgt), (0.0, zc - hgt * (1.6 if i == 2 else 1.2)), (-w * 0.8, zc - hgt)]
        P3.decal(plate, ysb, GOLD if i % 2 == 0 else (250, 186, 60), off=0.06, thick=0.25, rings=(0.5,), sharp=40,
                 vert_fn=lambda co, n: GOLD_D if abs(n.y) < 0.45 else None)
    for sx in (-1, 1):
        A.ellipsoid((0.58, 0.68, 0.64), loc=(sx * 0.8, 0.3, 0.8), color=PUR, seg=6, rings=4, smooth=False,
                    vert_fn=shade((0, 0, 0.8), (1, 1, 0.62)))                                       # thigh
        A.ellipsoid((0.42, 0.58, 0.22), loc=(sx * 0.76, -0.2, 0.22), color=PUR_L, seg=6, rings=4,
                    face_fn=lambda c, n: GOLD if c.y < -0.55 else None)                             # foot + claws
        A.tube([(sx * 0.98, -0.45, 2.45), (sx * 1.08, -0.8, 2.05), (sx * 0.82, -1.0, 1.85)], [0.25, 0.21, 0.17],
               sides=6, color=PUR_L, cap=False)                                                     # arm
        A.ellipsoid((0.25, 0.23, 0.21), loc=(sx * 0.76, -1.06, 1.8), color=GOLD, seg=6, rings=3)    # claw hand
    # tail: curls back and to the right, gold spikes, spade tip
    tail = [(0.0, 1.0, 0.85), (0.35, 1.8, 0.55), (0.95, 2.45, 0.6), (1.45, 2.8, 1.0), (1.7, 2.9, 1.55)]
    A.tube(tail, [0.44, 0.35, 0.26, 0.17, 0.1], sides=6, color=PUR, cap=False, smooth=False,
           vert_fn=shade((0, 0, 0.8), (1, 1, 0.6)))
    for k in (1, 2, 3):
        x, y, z = tail[k]
        A.cone(0.14, 0.0, 0.46, loc=(x, y, z + 0.34 - 0.05 * k), color=GOLD, seg=5)
    A.gem([(0, 0.62), (0.36, 0.12), (0.12, -0.12), (0, 0.0), (-0.12, -0.12), (-0.36, 0.12)], 0.13, 0.13,
          loc=(1.72, 2.9, 1.74), rot=(0, 0, 70), color=GOLD, smooth=False)
    # head
    CH, RH = (0.0, -0.35, 3.58), (1.22, 1.06, 1.0)
    A.ellipsoid(RH, loc=CH, color=PUR, seg=10, rings=7, vert_fn=shade(CH, RH), smooth=False)
    A.ellipsoid((0.8, 0.62, 0.5), loc=(0, -1.2, 3.2), color=PUR_L, seg=8, rings=4, smooth=False)  # snout
    for sx in (-1, 1):
        A.ellipsoid((0.07, 0.04, 0.05), loc=(sx * 0.25, -1.79, 3.38), color=PUR_D, seg=4, rings=2)  # nostrils
        A.tube([(sx * 0.42, -1.6, 3.08), (sx * 0.2, -1.71, 2.98), (0.0, -1.74, 2.96)], [0.045] * 3, sides=3,
               color=PUR_D, cap=False)                                                              # smile
        p, n = M.on_ell(CH, RH, sx * 0.52, 3.76, 0.06)
        rot = M.facing(n)
        A.ellipsoid((0.41, 0.12, 0.41), loc=p, rot=rot, color=GOLD, seg=8, rings=4)                 # glowing eye
        A.ellipsoid((0.32, 0.1, 0.33), loc=p + n * 0.05, rot=rot, color=WHITE, seg=6, rings=3,
                    vert_fn=lambda co, nn: A.mix(WHITE, GLOW, cl(0.5 - (co.z - 3.74) * 2)))
        P1.brow(sx * 0.54, p.y - 0.04, 4.2, sx, PUR_D, w=0.74, tilt=13, t=0.18, depth=0.22)        # stern brow ridge
        A.tube([(sx * 0.7, -0.2, 4.2), (sx * 1.15, 0.0, 4.8), (sx * 1.32, 0.38, 5.35), (sx * 1.22, 0.85, 5.72)],
               [0.32, 0.22, 0.13, 0.0], sides=6, color=GOLD, vert_fn=lambda co, nn: A.mix(GOLD_D, GLOW, cl(
                   (co.z - 4.3) / 1.1)))                                                            # big horns
        for k in range(2):                                                                         # cheek spikes
            P1.spike((sx * 1.05, -0.45 + 0.4 * k, 3.25 + 0.18 * k), (sx * 1.0, 0.55, 0.2 + 0.15 * k), 0.62 - 0.1 * k,
                     0.17, GOLD)
    crown = [(-0.5, 0.0), (0.5, 0.0), (0.6, 0.6), (0.28, 0.3), (0.0, 0.78), (-0.28, 0.3), (-0.6, 0.6)]
    A.prism(crown, 0.24, loc=(0, -0.6, 4.42), rot=(-14, 0, 0), color=GOLD, sharp=30,
            vert_fn=lambda co, nn: GOLD_D if abs(nn.y) < 0.5 else A.mix(GOLD, GLOW, cl((co.z - 4.5) / 0.7)))
    A.gem([(0, 0.15), (0.12, 0), (0, -0.15), (-0.12, 0)], 0.1, 0.02, loc=(0, -0.76, 4.58), rot=(-14, 0, 0), color=MAG,
          smooth=False)
    for z, y in ((4.42, 0.48), (3.95, 0.85), (3.15, 1.14)):                                       # back spines
        A.cone(0.17, 0.0, 0.5, loc=(0, y + 0.12, z + 0.08), rot=(-58, 0, 0), color=GOLD, seg=5)
    # bat wings: nebula membrane, gold bones, gold constellation (visible on both faces)
    big = lambda x, z: (0.55 + (x - 0.55) * 1.08, 2.9 + (z - 2.9) * 1.38)  # REF wings tower over the horns
    memb = [big(x, z) for x, z in ((0.55, 3.15), (1.6, 4.35), (2.25, 4.95), (3.95, 4.5), (3.55, 3.55), (3.05, 3.75),
                                   (3.0, 2.6), (2.4, 3.05), (1.95, 2.1), (1.4, 2.65), (0.6, 2.4))]
    wrist, tips = big(2.25, 4.95), [big(3.95, 4.5), big(3.0, 2.6), big(1.95, 2.1)]
    stars = [big(x, z) for x, z in ((1.2, 3.25), (1.95, 3.8), (2.75, 3.55), (3.2, 4.15), (2.35, 2.95))]
    sweep, wy = 26, 0.95

    def neb(co, n):
        if abs(n.y) < 0.4:
            return GOLD_D
        t = 0.5 + 0.5 * math.sin(1.9 * abs(co.x) + 0.7) * math.sin(1.6 * co.z + 0.3)
        u = 0.5 + 0.5 * math.sin(1.3 * co.z - 2.1 * abs(co.x) + 1.0)
        return A.mix(A.mix(PUR_D, BLU, cl(u * 0.8 - 0.25)), MAG, cl(t * 0.8 - 0.25))
    for sx in (-1, 1):
        Z = A.Matrix.Rotation(math.radians(sx * sweep), 3, "Z")
        W = lambda x, z, dy=0.0: Z @ V((sx * x, 0.0, z)) + V((0, wy + dy, 0))
        pts = [(sx * x, z) for x, z in memb]
        A.prism(pts if sx > 0 else list(reversed(pts)), 0.14, loc=(0, wy, 0), rot=(0, 0, sx * sweep), color=PUR_D,
                vert_fn=neb, sharp=40)
        A.tube([tuple(W(0.4, 3.0)), tuple(W(*big(1.6, 4.4))), tuple(W(*wrist))], [0.18, 0.14, 0.11], sides=5,
               color=GOLD)
        for tx, tz in tips:
            A.tube([tuple(W(*wrist)), tuple(W(tx, tz))], [0.11, 0.03], sides=4, color=GOLD)
        for a, b in zip(stars, stars[1:]):
            A.tube([tuple(W(*a)), tuple(W(*b))], [0.1, 0.1], sides=4, color=GLOW, cap=False)
        for i, (x, z) in enumerate(stars):
            sparkle_sides = (-1, 1) if i % 2 == 0 else (-1,)  # front face gets every star, back face every other
            for side in sparkle_sides:
                P3.sparkle(W(x, z, side * 0.08), Z @ V((0, side, 0)), 0.13, WHITE)
    for ob in A.PARTS:  # Secret tier reads bigger than the Legendary / Mythic pets beside it
        ob.data.transform(A.Matrix.Scale(1.12, 4))


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:]
    M.run(argv)
