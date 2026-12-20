"""crash_site: the hero crash site of the after-fall cutscene (plan 2026-12-19, storyboards v2-03..v2-06). Headless Blender.

  "<blender.exe>" -b --factory-startup -P tools/art/crash_site.py -- [norender]

A floating octagon island (stepped small-cube sculpt): a ground skin and a stepped rock underside, a stone curb round
the rim, a ring of marble temple columns (four standing with capitals, a lintel across two of them, two broken, fallen
drums and loose floor slabs), and the soft landing pile in the middle. The colours change per section: every part the
game tints has near-white vertex colours, so Part.Color sets it (Roblox multiplies the two when a MeshPart has no
TextureID). The pile's cover comes in four families (Leaves, Puffs, Grains, Stars), each in three colour groups, and
the small dressing (Tufts, Flowers, Boulders, Crystals, Lamps + LampGlow) is shown per section: the JSON "dressing"
table, keyed by ZonesConfig section Id, says which parts show and in which colours ("roles" maps each colour to parts).

Site frame (studs, the WakeSets frame at WorldConfig.WakeSpot): origin = the ground under the pile's centre, +X = the
camera's right (east, where the jars stand), -Z = the background (north), Y up. The model's Root goes at "Root".
Writes assets/models/Cutscene/CrashSite.* and the check renders qa/cutscene_art/crash_site_sections.png,
crash_site_pick.png (the pick shot from CamPick with the jars) and crash_site_top.png (the plan with the anchors).
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

import cutkit as K  # noqa: E402
import studlib as S  # noqa: E402
from sculpt import emit_all, s_box, s_cyl, s_ell, s_fn, sculpt  # noqa: E402

NAME = "CrashSite"
KS = 3.2            # studs per design unit (the lattice holds x, y +-22.4 studs and 32 studs of height)
G0 = 4.35           # design z of the ground: a lattice boundary of the terrain pitch, so the flat ground is at Y = 0
P_T, P_M = 0.15, 0.07          # pitches: terrain (0.48-stud cubes), marble and pile (0.22-stud cubes)
CX, CZ, A = 2.0, -1.0, 18.5    # island centre (X, Z) and octagon apothem, studs
CURB = 1.4                     # the stone curb's width at the rim

MARBLE = (243, 239, 230)
PAL = {"top": K.neutral(1.0), "top2": K.neutral(0.84), "rock": K.neutral(1.0), "rock2": K.neutral(0.8),
       "trim": K.neutral(1.0), "mound": K.neutral(1.0), "mound2": K.neutral(0.9), "bit": K.neutral(1.0),
       "bit2": K.neutral(0.86), "dress": K.neutral(1.0), "dress2": K.neutral(0.72), "glowW": K.neutral(1.0),
       "marble": MARBLE, "marbleD": (226, 220, 206), "marbleS": (206, 199, 184)}

# anchors (site studs): the ground under the pile, the landing, the three jar spots in an arc to the east (storyboard
# SITE_MAP: J1 north-east, J2 east, J3 south-east of the player), the pick-shot camera (PICK_CAM, 28 mm, set back
# so all three jars sit fully in frame) and the wide
ANCHORS = {"Root": (0, 0, 0), "PlayerLand": (0, 2.3, 0), "Jar1": (6.0, 0, -8.4), "Jar2": (10.2, 0, -3.0),
           "Jar3": (8.4, 0, 3.0), "CamPick": (0.6, 5.0, 13.0), "PickAim": (6.8, 1.2, -3.0), "CamWide": (0, 7.0, 26.0),
           "WideAim": (2.0, 3.0, -6.0)}
# columns: (angle step i of 8 from east toward the camera side, shaft top Y, broken); steps 2 (south, the camera
# side) and 5 (north-west) stay open as in the storyboard's site plan; a lintel joins 6 (north) and 7 (north-east)
COLUMNS = [(0, 7.5, True), (1, 8.2, False), (3, 5.5, True), (4, 10.4, False), (6, 10.0, False), (7, 10.0, False)]
RING = 14.8
DRUMS = [((16.6, 4.6), 30.0), ((-11.6, 5.4), -50.0)]
SLABS = [(-6.2, -5.0, 8), (-8.8, -1.6, -6), (-5.0, -8.2, 14), (-9.4, 3.2, 3), (-3.4, -11.4, -10), (0.6, -11.6, -4)]
CAPITAL = (-4.6, 12.0)
DRESS_AT = {
    "Tufts": [(-4.6, 6.8), (-9.6, -6.6), (14.4, -6.4), (-14.0, 4.2), (-1.0, -16.0), (-7.0, 12.8), (15.4, 1.8),
              (4.2, 14.6)],
    "Flowers": [(-6.2, 8.0), (-11.0, -8.6), (13.2, -8.4), (-13.6, 1.8), (-2.0, -13.4), (3.4, 12.8)],
    "Boulders": [(-13.4, -6.2), (17.2, -6.2), (-11.2, 7.6), (5.2, -16.4)],
    "Crystals": [(-10.6, -11.2), (15.6, -10.2), (-2.2, 14.6), (9.8, -14.6)],
    "Lamps": [(-5.6, -15.6), (8.0, -17.0)],
}
FAMILIES = ("Leaves", "Puffs", "Grains", "Stars")
DRESS = ("Tufts", "Flowers", "Boulders", "Crystals", "Lamps", "LampGlow")

# per section (ZonesConfig Id): Top / Trim from ZonesConfig.Colors (GroundTop, GroundTrim); cover, mound and rock
# from the storyboard's zone table (sections 1-6) and picked to match sections 7-12
SECTIONS = {
    1: dict(Name="Breeze Valley", Cover="Leaves", CoverColors=[(142, 224, 90), (242, 201, 76), (224, 135, 58)],
            Mound=(92, 174, 58), Top=(110, 210, 70), Rock=(160, 138, 110), Trim=(240, 240, 235),
            Show={"Tufts": (79, 174, 53), "Flowers": (255, 214, 70), "Boulders": (160, 138, 110)}),
    2: dict(Name="Rainbow Cloudlands", Cover="Puffs", CoverColors=[(255, 255, 255), (255, 209, 238), (201, 232, 255)],
            Mound=(251, 234, 246), Top=(242, 172, 220), Rock=(201, 143, 184), Trim=(255, 170, 225),
            Show={"Flowers": (255, 120, 210), "Crystals": (201, 232, 255), "Tufts": (217, 140, 196)}),
    3: dict(Name="Thunder Spire", Cover="Puffs", CoverColors=[(138, 147, 173), (170, 179, 204), (60, 220, 255)],
            Mound=(93, 101, 133), Top=(55, 60, 75), Rock=(38, 42, 54), Trim=(60, 220, 255),
            Show={"Boulders": (43, 47, 61), "Crystals": (60, 220, 255), "Lamps": MARBLE, "LampGlow": (60, 220, 255)},
            Neon=["Trim", "TrimBands", "Crystals", "Puffs3"]),
    4: dict(Name="Starlight Orbit", Cover="Stars", CoverColors=[(223, 232, 255), (255, 246, 176), (127, 180, 255)],
            Mound=(168, 196, 255), Top=(225, 230, 240), Rock=(125, 136, 168), Trim=(60, 160, 255),
            Show={"Crystals": (127, 180, 255), "Boulders": (125, 136, 168), "Lamps": MARBLE,
                  "LampGlow": (255, 246, 176)}, Neon=["Stars2", "Crystals"]),
    5: dict(Name="Lunar Crater", Cover="Grains", CoverColors=[(201, 204, 214), (228, 230, 238), (140, 200, 255)],
            Mound=(163, 167, 181), Top=(185, 188, 200), Rock=(111, 114, 128), Trim=(140, 200, 255),
            Show={"Boulders": (149, 153, 168), "Crystals": (140, 200, 255)}, Neon=["Grains3"]),
    6: dict(Name="Zodiac Nebula", Cover="Puffs", CoverColors=[(255, 122, 217), (255, 214, 244), (255, 200, 70)],
            Mound=(176, 108, 255), Top=(90, 50, 160), Rock=(48, 24, 90), Trim=(255, 200, 70),
            Show={"Crystals": (255, 122, 217), "Lamps": MARBLE, "LampGlow": (255, 200, 70)},
            Neon=["Crystals", "Puffs3"]),
    7: dict(Name="Mars Magma Core", Cover="Puffs", CoverColors=[(107, 90, 85), (138, 117, 112), (255, 140, 50)],
            Mound=(120, 72, 60), Top=(90, 45, 40), Rock=(60, 30, 26), Trim=(255, 140, 50),
            Show={"Boulders": (70, 36, 30), "Crystals": (255, 110, 40)}, Neon=["Trim", "TrimBands", "Crystals",
                                                                              "Puffs3"]),
    8: dict(Name="Saturnian Ice Rings", Cover="Puffs", CoverColors=[(255, 255, 255), (230, 246, 255), (191, 230, 255)],
            Mound=(225, 245, 255), Top=(200, 235, 255), Rock=(140, 170, 200), Trim=(255, 210, 90),
            Show={"Crystals": (168, 224, 255), "Boulders": (170, 200, 225)}),
    9: dict(Name="Cyber Mothership", Cover="Grains", CoverColors=[(160, 90, 255), (60, 220, 255), (90, 255, 150)],
            Mound=(70, 70, 100), Top=(40, 40, 60), Rock=(28, 28, 40), Trim=(160, 90, 255),
            Show={"Lamps": (90, 90, 120), "LampGlow": (90, 255, 150), "Crystals": (60, 220, 255)},
            Neon=["Trim", "TrimBands", "Grains1", "Grains2", "Grains3", "Crystals"]),
    10: dict(Name="Event Horizon", Cover="Puffs", CoverColors=[(42, 32, 64), (60, 46, 90), (255, 184, 64)],
             Mound=(50, 40, 80), Top=(24, 18, 40), Rock=(14, 10, 24), Trim=(255, 184, 64),
             Show={"Crystals": (150, 90, 255), "Lamps": (60, 46, 90), "LampGlow": (255, 184, 64)},
             Neon=["Trim", "TrimBands", "Puffs3", "Crystals"]),
    11: dict(Name="Mount Olympus", Cover="Leaves", CoverColors=[(111, 174, 58), (255, 208, 70), (255, 244, 224)],
             Mound=(250, 246, 236), Top=(244, 240, 230), Rock=(200, 190, 170), Trim=(255, 206, 70),
             Show={"Flowers": (255, 244, 224), "Tufts": (111, 174, 58), "Lamps": MARBLE, "LampGlow": (255, 206, 70)}),
    12: dict(Name="Astral Pantheon", Cover="Stars", CoverColors=[(255, 244, 200), (255, 214, 150), (200, 236, 236)],
             Mound=(220, 240, 240), Top=(200, 236, 236), Rock=(130, 160, 170), Trim=(255, 214, 150),
             Show={"Lamps": MARBLE, "LampGlow": (255, 214, 150), "Crystals": (200, 236, 236),
                   "Flowers": (255, 170, 140)}, Neon=["Stars1"]),
}
ROLES = {"Top": ["Top"], "Rock": ["Rock"], "Trim": ["Trim", "TrimBands"], "Marble": ["Marble", "Rubble"],
         "Mound": ["Mound"], "Cover": {f: [f + "1", f + "2", f + "3"] for f in FAMILIES}, "Dress": list(DRESS)}


def D(X, Y, Z):
    """site studs -> design units (design x = -X, y = Z, z = up)"""
    return (-X / KS, Z / KS, G0 + Y / KS)


def U(v):
    return v / KS


def site(x, y, z):
    """design arrays -> site studs (X, Y, Z)"""
    return -x * KS, (z - G0) * KS, y * KS


def octn(X, Z):
    u, v = np.abs(X - CX), np.abs(Z - CZ)
    return np.maximum(np.maximum(u, v), (u + v) / math.sqrt(2))


def hgt(X, Z):
    """ground height: flat (Y = 0) so the pile, jars and plinths all sit on one plane"""
    return np.zeros(np.shape(X))


def depth(X, Z):
    """the rock underside below the ground skin: deep in the middle, stepped terraces, a few hanging lumps"""
    o = np.clip(octn(X, Z) / A, 0, 1)
    d = 12.5 * (1 - o ** 1.7) ** 0.8 + 1.2 + 1.3 * np.sin(0.45 * X + 1.3) * np.cos(0.38 * Z - 0.7)
    for x0, z0, a in ((-4.0, -6.0, 3.5), (7.0, 3.0, 3.0), (2.0, 9.0, 2.5), (-9.0, 4.0, 2.0)):
        d += a * np.exp(-((X - x0) ** 2 + (Z - z0) ** 2) / 10.0)
    return 1.44 * np.ceil(np.maximum(d, 1.0) / 1.44)


def mound_tiers():
    """the pile's three stacked pillows (centre X, Y, Z; radii X, Y, Z), as the storyboard's stepped tiers"""
    return [((0.0, 0.15, 0.0), (5.4, 1.0, 4.3)), ((0.2, 0.95, -0.2), (4.1, 0.9, 3.3)),
            ((0.3, 1.6, -0.3), (2.7, 0.75, 2.2))]


def mound_top(X, Z):
    best = None
    for (cx, cy, cz), (rx, ry, rz) in mound_tiers():
        q = 1 - ((X - cx) / rx) ** 2 - ((Z - cz) / rz) ** 2
        if q > 0:
            y = cy + ry * math.sqrt(q)
            best = y if best is None else max(best, y)
    return best


def terrain(p):
    top = sculpt(p, p.part("Top", parent=None), pitch=P_T)
    lo, hi = (-6.8, -6.8, -1.0), (6.8, 6.8, G0 + 1.2 / KS)

    def f_top(x, y, z):
        X, Y, Z = site(x, y, z)
        h = hgt(X, Z)
        return (octn(X, Z) <= A - CURB) & (Y <= h) & (Y > h - 1.44)
    top.add(s_fn(lo, hi, f_top), "top")

    def f_patch(x, y, z):
        X, Y, Z = site(x, y, z)
        return np.sin(0.35 * X + 0.8) * np.sin(0.29 * Z - 0.4) + 0.5 * np.sin(0.8 * X - 0.6 * Z) > 0.55
    top.paint(s_fn(lo, hi, f_patch), "top2")
    trim = sculpt(p, p.part("Trim", parent=None), pitch=P_T)

    def f_curb(x, y, z):
        X, Y, Z = site(x, y, z)
        o = octn(X, Z)
        return (o > A - CURB) & (o <= A) & (Y > -1.44) & (Y <= 0.48)
    trim.add(s_fn(lo, hi, f_curb), "trim")
    rock = sculpt(p, p.part("Rock", parent=None), pitch=P_T)

    def f_rock(x, y, z):
        X, Y, Z = site(x, y, z)
        o = octn(X, Z)
        h = np.where(o > A - CURB, 0.0, hgt(X, Z))
        return (o <= A) & (Y <= h - 1.44) & (Y > -1.44 - depth(X, Z))
    rock.add(s_fn((-6.8, -6.8, -1.0), (6.8, 6.8, G0), f_rock), "rock")

    def f_strata(x, y, z):
        X, Y, Z = site(x, y, z)
        return np.floor((Y + 100.0) / 1.92 + 0.1 * np.sin(0.5 * X + 0.3 * Z)) % 2 == 1
    rock.paint(s_fn((-6.8, -6.8, -1.0), (6.8, 6.8, G0), f_strata), "rock2")


def column(m, tb, X, Z, h, broken, seed):
    """one Doric column: plinth sunk in the ground, a round base, a fluted shaft to h, a capital or a broken top"""
    m.box(D(X, -0.35, Z), (U(1.55), U(1.55), U(0.85)), "marbleD", rnd=U(0.12))
    m.cyl(D(X, 0.72, Z), U(1.32), U(0.44), "marbleD")
    m.cyl(D(X, (0.94 + h) / 2, Z), U(1.02), U(h - 0.94), "marble")
    for k in range(10):                                                          # flutes
        a = 2 * math.pi * k / 10 + seed
        gx, gz = X + 1.1 * math.cos(a), Z + 1.1 * math.sin(a)
        m.cut(s_cyl(D(gx, (0.94 + h) / 2 + 0.2, gz), U(0.2), U(h - 1.5)))
    if broken:
        def f_break(x, y, z):
            Xs, Ys, Zs = site(x, y, z)
            th = np.arctan2(Zs - Z, Xs - X)
            return Ys > h - 0.9 * (0.5 + 0.5 * np.sin(3 * th + seed)) - 0.35 * np.sin(7 * th + 2 * seed)
        m.cut(s_fn(D(X + 1.8, h - 2.0, Z - 1.8), D(X - 1.8, h + 0.6, Z + 1.8), f_break))
    else:
        m.cyl(D(X, h + 0.22, Z), U(1.04), U(0.44), "marbleD", r2=U(1.36))     # echinus
        m.box(D(X, h + 0.7, Z), (U(1.5), U(1.5), U(0.25)), "marbleD")        # abacus
    yb = h - 0.3 * (h - 0.94) - (0.6 if broken else 0.0)                      # the trim band, 30 % down the shaft
    band = s_fn(D(X + 1.4, yb - 0.25, Z - 1.4), D(X - 1.4, yb + 0.25, Z + 1.4),
                lambda x, y, z: ((site(x, y, z)[0] - X) ** 2 + (site(x, y, z)[2] - Z) ** 2 <= 1.2 ** 2)
                & (np.abs(site(x, y, z)[1] - yb) <= 0.22))
    m.cut(band)
    tb.add(band, "trim")


def ruins(p):
    m = sculpt(p, p.part("Marble", parent=None), pitch=P_M)
    tb = sculpt(p, p.part("TrimBands", parent=None), pitch=P_M)
    pos = {}
    for i, h, broken in COLUMNS:
        a = i * math.pi / 4
        X, Z = CX + RING * math.cos(a), CZ + RING * math.sin(a)
        pos[i] = (X, Z, h)
        column(m, tb, X, Z, h, broken, seed=0.7 * i)
    (x1, z1, h1), (x2, z2, _) = pos[6], pos[7]
    L = math.hypot(x2 - x1, z2 - z1) + 2.6                                       # the lintel across 6 and 7
    ux, uz = (x2 - x1) / (L - 2.6), (z2 - z1) / (L - 2.6)
    mx, mz = (x1 + x2) / 2, (z1 + z2) / 2

    def lintel(y0, y1, w):
        def fn(x, y, z):
            X, Y, Z = site(x, y, z)
            along, across = (X - mx) * ux + (Z - mz) * uz, -(X - mx) * uz + (Z - mz) * ux
            return (np.abs(along) <= L / 2) & (np.abs(across) <= w) & (Y > y0) & (Y <= y1)
        return s_fn(D(max(x1, x2) + 2, y0 - 0.3, min(z1, z2) - 2), D(min(x1, x2) - 2, y1 + 0.3, max(z1, z2) + 2), fn)
    m.add(lintel(h1 + 0.95, h1 + 2.05, 0.85), "marble")
    m.paint(lintel(h1 + 1.83, h1 + 2.05, 0.85), "marbleD")
    r = sculpt(p, p.part("Rubble", parent=None), pitch=P_M)
    for (X, Z), yw in DRUMS:                                                     # fallen shaft drums
        r.cyl(D(X, 0.86, Z), U(1.02), U(2.3), "marble", rot=(90, 0, yw))
        r.cut(s_cyl(D(X, 0.86, Z), U(0.2), U(2.6), rot=(90, 0, yw)))         # the dowel hole
    r.box(D(CAPITAL[0], 0.25, CAPITAL[1]), (U(1.45), U(1.45), U(0.42)), "marbleD", rot=(0, 9, 24))   # a capital
    for X, Z, yw in SLABS:                                                       # loose floor slabs
        r.box(D(X, 0.02, Z), (U(1.25), U(1.25), U(0.2)), "marbleS", rnd=U(0.05), rot=(0, 0, yw))
    return pos


def pile(p, rnd):
    mo = sculpt(p, p.part("Mound", parent=None), pitch=P_M)
    for (cx, cy, cz), (rx, ry, rz) in mound_tiers():
        mo.ell(D(cx, cy, cz), (U(rx), U(rz), U(ry)), "mound")
    mo.cut(s_box(D(0, -1.0, 0), (U(7), U(7), U(1.0))))
    mo.paint(s_ell(D(0.3, 2.3, -0.3), (U(1.8), U(1.5), U(0.5))), "mound2")
    # the cover bits: on the pillows and sprayed round them; each spot exists in every family
    spots = []
    while len(spots) < 38:
        a, rr = rnd.uniform(0, 2 * math.pi), math.sqrt(rnd.uniform(0, 1)) * 0.93
        X, Z = 5.4 * rr * math.cos(a), 4.3 * rr * math.sin(a)
        spots.append((X, mound_top(X, Z) - 0.06, Z, True))
    jars = [ANCHORS[j] for j in ("Jar1", "Jar2", "Jar3")]
    while len(spots) < 56:
        a, rr = rnd.uniform(0, 2 * math.pi), rnd.uniform(5.8, 8.4)
        X, Z = rr * math.cos(a), 0.85 * rr * math.sin(a)
        if min(math.hypot(X - j[0], Z - j[2]) for j in jars) > 2.4:
            spots.append((X, 0.02, Z, False))
    parts = {f + str(g + 1): p.part(f + str(g + 1), parent=None) for f in FAMILIES for g in range(3)}
    for i, (X, Y, Z, on) in enumerate(spots):
        g = str(i % 3 + 1)
        yaw, t1, t2 = rnd.uniform(0, 360), rnd.uniform(-22, 22), rnd.uniform(-22, 22)
        s = rnd.uniform(0.85, 1.2)
        pal = "bit" if i % 4 else "bit2"
        parts["Leaves" + g].blk((U(1.15 * s), U(0.64 * s), U(0.14)), D(X, Y + 0.05, Z), (t1, t2, yaw), pal,
                                bev=U(0.03))
        for k, (dx, dz, sz) in enumerate(((0, 0, 0.78), (0.42, 0.2, 0.6), (-0.3, 0.32, 0.52))):
            parts["Puffs" + g].blk((U(sz * s),) * 3, D(X + dx * s, Y + sz * s * 0.35, Z + dz * s), (t1, t2, yaw + 30 * k),
                                   pal, bev=U(0.12 * s))
        gs = 0.42 * s
        parts["Grains" + g].blk((U(gs),) * 3, D(X, Y + gs * 0.3, Z), (t1 * 2, t2 * 2, yaw), pal)
        star = []
        for k in range(8):
            rad = (0.62 if k % 2 == 0 else 0.22) * s
            star.append((U(rad) * math.cos(math.pi * k / 4), U(rad) * math.sin(math.pi * k / 4)))
        parts["Stars" + g].prism(star, U(0.16), D(X, Y + 0.08, Z), (t1, t2, yaw), pal, axis="z")
    return spots


def dressing(p, rnd):
    tufts, flowers = p.part("Tufts", parent=None), p.part("Flowers", parent=None)
    bould, crys = p.part("Boulders", parent=None), p.part("Crystals", parent=None)
    lamps, glow = p.part("Lamps", parent=None), p.part("LampGlow", parent=None, kind="glow", glow=(255, 236, 190))
    for X, Z in DRESS_AT["Tufts"]:
        for k in range(7):
            a, d = 2 * math.pi * k / 7 + rnd.uniform(0, 0.6), rnd.uniform(0.1, 0.45)
            bx, bz = X + d * math.cos(a), Z + d * math.sin(a)
            tip = (bx + 0.35 * math.cos(a), rnd.uniform(0.9, 1.5), bz + 0.35 * math.sin(a))
            tufts.spike(D(bx, -0.1, bz), D(*tip), U(0.26), pal="dress" if k % 2 else "dress2")
    for X, Z in DRESS_AT["Flowers"]:
        for k, (dx, dz) in enumerate(((0, 0), (0.6, 0.35), (-0.45, 0.5))):
            hgt_ = 0.9 + 0.25 * k
            fx, fz = X + dx, Z + dz
            flowers.blk((U(0.12), U(0.12), U(hgt_)), D(fx, hgt_ / 2 - 0.05, fz), pal="dress2")   # stem
            for q in range(4):
                a = q * 90 + 45 * k
                ox, oz = 0.24 * math.cos(math.radians(a)), 0.24 * math.sin(math.radians(a))
                flowers.blk((U(0.3), U(0.3), U(0.1)), D(fx + ox, hgt_ + 0.02 + 0.025 * q, fz + oz), (0, 0, a), "dress",
                            bev=U(0.03))
            flowers.blk((U(0.2), U(0.2), U(0.16)), D(fx, hgt_ + 0.17, fz), pal="dress2")
    for X, Z in DRESS_AT["Boulders"]:
        s = rnd.uniform(0.9, 1.3)
        for k, (dx, dz, w, h) in enumerate(((0, 0, 1.6, 1.2), (0.9, 0.5, 1.0, 0.8), (-0.6, 0.7, 0.8, 0.6))):
            bould.blk((U(w * s), U(w * s * 0.9), U(h * s)), D(X + dx * s, h * s / 2 - 0.15, Z + dz * s),
                      (rnd.uniform(-8, 8), rnd.uniform(-8, 8), rnd.uniform(0, 90)), "dress" if k else "dress2",
                      bev=U(0.18 * s))
    for X, Z in DRESS_AT["Crystals"]:
        for k, (dx, dz, h, lean) in enumerate(((0, 0, 2.2, 0), (0.45, 0.25, 1.4, 18), (-0.4, 0.3, 1.1, -22))):
            a = math.radians(rnd.uniform(0, 360))
            tip = (X + dx + h * math.sin(math.radians(lean)) * math.cos(a), h,
                   Z + dz + h * math.sin(math.radians(lean)) * math.sin(a))
            crys.spike(D(X + dx, -0.2, Z + dz), D(*tip), U(0.55 - 0.1 * k), pal="dress", sides=6)
    for X, Z in DRESS_AT["Lamps"]:
        lamps.blk((U(1.0), U(1.0), U(0.4)), D(X, 0.1, Z), pal="dress2", bev=U(0.06))
        lamps.cyl(U(0.3), U(2.2), D(X, 1.35, Z), pal="dress", sides=8)
        lamps.cyl(U(0.36), U(0.3), D(X, 2.55, Z), pal="dress2", sides=8, r2=U(0.62))
        glow.blk((U(0.62), U(0.62), U(0.62)), D(X, 3.0, Z), (0, 0, 45), "glowW", bev=U(0.16))


def check_layout(pos):
    """machine check of the dressing layout: inside the curb, off the pile, jars, columns and each other"""
    bad = []
    cols = [(x, z) for x, z, _ in pos.values()]
    jars = [(ANCHORS[j][0], ANCHORS[j][2]) for j in ("Jar1", "Jar2", "Jar3")]
    pts = [(k, x, z) for k, v in DRESS_AT.items() for x, z in v]
    for k, x, z in pts:
        if octn(np.array(x), np.array(z)) > A - CURB - 0.8:
            bad.append("%s %s past the curb" % (k, (x, z)))
        if (x / 6.2) ** 2 + (z / 5.1) ** 2 < 1:
            bad.append("%s %s on the pile" % (k, (x, z)))
        if min(math.hypot(x - a, z - b) for a, b in jars) < 3.0:
            bad.append("%s %s near a jar" % (k, (x, z)))
        if min(math.hypot(x - a, z - b) for a, b in cols) < 2.6:
            bad.append("%s %s on a column" % (k, (x, z)))
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            if math.hypot(pts[i][1] - pts[j][1], pts[i][2] - pts[j][2]) < 1.8:
                bad.append("%s and %s overlap" % (pts[i][:1], pts[j][:1]))
    rub = [(x, z) for x, z, _ in SLABS] + [xz for xz, _ in DRUMS] + [CAPITAL]
    for x, z in rub:
        if min(math.hypot(x - a, z - b) for a, b in cols) < 3.9:
            bad.append("rubble %s on a column" % ((x, z),))
        if min(math.hypot(x - a, z - b) for _, a, b in pts) < 2.2:
            bad.append("rubble %s on dressing" % ((x, z),))
        if min(math.hypot(x - a, z - b) for a, b in jars) < 3.0:
            bad.append("rubble %s near a jar" % ((x, z),))
    for j, (a, b) in zip(("Jar1", "Jar2", "Jar3"), jars):
        if min(math.hypot(a - x, b - z) for x, z in cols) < 4.0:
            bad.append("%s near a column" % j)
    print("LAYOUT:", "PASS" if not bad else "FAIL " + "; ".join(bad))
    return not bad


def build():
    p = K.Rig(NAME, KS, P_T, PAL)
    rnd = random.Random(19)
    terrain(p)
    pos = ruins(p)
    pile(p, rnd)
    dressing(p, rnd)
    return p, pos


def section_look(sec):
    """hide / tint / glow sets for a section, the way the game applies the dressing table"""
    d = SECTIONS[sec]
    hide = [f + str(g) for f in FAMILIES for g in (1, 2, 3) if f != d["Cover"]]
    hide += [n for n in DRESS if n not in d["Show"]]
    tints = {"Top": d["Top"], "Rock": d["Rock"], "Trim": d["Trim"], "TrimBands": d["Trim"], "Mound": d["Mound"]}
    for g in range(3):
        tints[d["Cover"] + str(g + 1)] = d["CoverColors"][g]
    tints.update({n: c for n, c in d["Show"].items()})
    glows = {n: tints.get(n, d["Show"].get(n)) for n in d.get("Neon", []) if n not in hide}
    if "LampGlow" in d["Show"]:
        glows["LampGlow"] = d["Show"]["LampGlow"]
    return hide, tints, glows


def render():
    os.makedirs(K.QA, exist_ok=True)
    secs = (1, 3, 5, 6)
    S.new_scene()
    S.lights()
    ok = True
    for i, sec in enumerate(secs):
        hide, tints, glows = section_look(sec)
        root, obs, data = K.load(NAME, hide=hide, tints=tints, glows=glows)
        ok &= K.scan("%s section %d" % (NAME, sec), obs)
        K.place(root, (i * 52.0, 0, 0), yaw=180)
        S.text("%d %s" % (sec, SECTIONS[sec]["Name"]), (i * 52.0, -24, -9), 2.6)
    K.ortho((78, 0, 12), 212, 3000, 900, elev=24)
    S.render_to(os.path.join(K.QA, "crash_site_sections.png"))
    print("ZFIGHT all sections:", "PASS" if ok else "FAIL")
    # the pick shot: from CamPick (28 mm) toward PickAim, with three jars on their spots and a 5-stud figure
    S.new_scene()
    S.lights()
    hide, tints, glows = section_look(1)
    root, obs, data = K.load(NAME, hide=hide, tints=tints, glows=glows)
    K.place(root, (0, 0, 0), yaw=180)

    def b(name):          # a model-space anchor (Roblox axes) -> Blender, with the root turned 180 degrees
        p = data["anchors"][name]
        return Vector((p[0], -p[2], p[1]))
    cam = b("CamPick")
    for j, col in (("Jar1", (190, 196, 204)), ("Jar2", (64, 156, 255)), ("Jar3", (255, 196, 40))):
        jr, jo, jd = K.load("WindJar", hide=(), glows={c: col for c in ("Crack1", "Crack2", "Crack3")})
        at = b(j)
        K.place(jr, tuple(at), yaw=math.degrees(math.atan2(cam.x - at.x, -(cam.y - at.y))))
    S.humanoid(tuple(b("PlayerLand")), 200)
    K.persp(tuple(cam), tuple(b("PickAim")), lens=18 / ((12 / 28) * 16 / 9), width=1600, height=900)
    S.render_to(os.path.join(K.QA, "crash_site_pick.png"))
    # the plan from above, anchors marked
    S.new_scene()
    S.lights()
    root, obs, data = K.load(NAME, hide=hide, tints=tints, glows=glows)
    K.place(root, (0, 0, 0), yaw=180)
    import bpy
    marks = {"PlayerLand": (255, 255, 255), "Jar1": (190, 196, 204), "Jar2": (64, 156, 255), "Jar3": (255, 196, 40),
             "CamPick": (20, 20, 20), "CamWide": (255, 40, 40)}
    for nm, c in marks.items():
        bpy.ops.mesh.primitive_cube_add(size=1.6, location=tuple(b(nm) + Vector((0, 0, 14))))
        bpy.context.object.data.materials.append(S.flat_mat(c, 1.0, "mark_" + nm))
    c = b("Root")
    K.ortho((c.x + 2, c.y + 1, 0), 56, 1400, 1400, elev=90)
    S.render_to(os.path.join(K.QA, "crash_site_top.png"))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    S.new_scene()
    p, pos = build()
    check_layout(pos)
    emit_all(p)
    p.finish()
    anchors = {k: p.rbx(D(*v)) for k, v in ANCHORS.items()}
    dress = {str(k): {kk: ([list(c) for c in vv] if kk == "CoverColors" else
                           {n: list(c) for n, c in vv.items()} if kk == "Show" else
                           list(vv) if isinstance(vv, tuple) else vv) for kk, vv in v.items()}
             for k, v in SECTIONS.items()}
    data = K.annotate(NAME, anchors=anchors, dressing=dress, roles=ROLES, marble=list(MARBLE),
                      note="Root sits at anchors.Root (the ground under the pile); PivotTo(WakeSpot). Apply "
                           "dressing[sectionId]: Top/Rock/Trim(+TrimBands)/Mound take those colours; of the cover "
                           "families only Cover shows (parts <Cover>1..3 in CoverColors[1..3]); of the Dress parts "
                           "only those in Show show, in those colours; parts in Neon use Material Neon. Marble and "
                           "Rubble keep the marble colour.")
    K.report(data)
    if "norender" not in argv:
        render()


if __name__ == "__main__":
    main()
