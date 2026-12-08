"""models (S4): one data-driven spec per Constellation mesh, built with artlib and exported as GLB + .blend.

Run headless (Blender 4.3.2 verified; 5.3 beta also allowed by COMMON.md):
  "<blender.exe>" -b --factory-startup -P tools/art/models.py -- StarRing Pedestal ...   (or: -- all)
Writes assets/models/<Folder>/<Name>.glb + .blend and merges assets/models/build_info.json
({name: {kind, folder, file, tris, sizeStuds [x, y, z] in Roblox axes, grounded, attachCFrame?}}).
Every model: front = Blender -Y (Roblox -Z after import), 1 Blender m = 1 stud, vertex colours only (artlib docstring).
"""
import json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artlib as A  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "models")
REG = {}


def spec(folder, kind, grounded, budget, refs):
    def deco(fn):
        REG[fn.__name__] = dict(folder=folder, kind=kind, grounded=grounded, budget=budget, refs=refs, build=fn)
        return fn
    return deco


def clamp01(t):
    return max(0.0, min(1.0, t))


def star_parity(c, n_pts, start_deg):
    """0/1 for the two halves of each star arm (lets facets alternate light/dark)."""
    ang = math.atan2(c.z, c.x) - math.radians(start_deg)
    return int(math.floor(ang / (math.pi / n_pts))) % 2


# ---------------------------------------------------------------- corridor props (mid-air, centre pivot, < 500 tris)

@spec("CorridorProps", "CorridorProp", False, 500, ["REF-052"])
def StarRing():
    # Gold celestial hoop: 10-stud inner opening (SpawnPlan.RING_RADIUS), opening axis = flight axis (Roblox Z).
    GOLD, RIM, INNER, STAR = (246, 204, 96), (214, 156, 54), (255, 232, 150), (255, 252, 236)

    def band(c, n):
        rl = math.hypot(c.x, c.z) or 1.0
        radial = (n.x * c.x + n.z * c.z) / rl
        if radial < -0.6:
            return INNER
        if radial > 0.6:
            return RIM
        return None

    # all-smooth 4-vert cross-section reads as a soft rounded band (the REF look) without spending more triangles
    A.ring_band(10.0, 12.4, 1.8, seg=32, color=GOLD, face_fn=band)
    for k in range(6):
        th = 30 + 60 * k
        r = math.radians(th)
        A.prism(A.star_pts(5, 1.06, 0.45, start=th), 2.2, loc=(11.2 * math.cos(r), 0, 11.2 * math.sin(r)),
                color=STAR, sharp=35)


BOLT = [(0, 0), (1.6, 0), (0.7, -2.6), (1.9, -2.6), (-0.6, -7.0), (0.1, -3.6), (-1.1, -3.6)]


@spec("CorridorProps", "CorridorProp", False, 500, ["REF-053"])
def StormCloud():
    # Chunky faceted thundercloud, radius ~11 (SpawnPlan.CLOUD_RADIUS), yellow + cyan bolts below.
    BOT, TOP = (40, 42, 96), (108, 110, 168)
    zmin, zmax = -4.6, 7.6

    def shade(c, n):
        return A.mix(BOT, TOP, clamp01((c.z - zmin) / (zmax - zmin) * 0.75 + max(0.0, n.z) * 0.3
                                       - max(0.0, -n.z) * 0.15))

    for loc, r in (((0, 0.2, 2.8), 5.6), ((-6.0, 0.8, 0.4), 4.5), ((6.2, 0.4, 0.0), 3.9), ((-2.4, -2.0, -0.8), 4.2),
                   ((2.6, 2.0, -0.2), 4.6)):
        A.ico((r, r * 0.95, r * 0.8), loc=loc, color=BOT, subdiv=2, smooth=False, face_fn=shade)
    for sc, loc, ang, col, rim in ((1.15, (1.0, -1.0, -2.4), -12, (255, 236, 96), (255, 250, 205)),
                                   (0.9, (-4.6, -0.6, -2.6), 10, (96, 226, 246), (210, 252, 255))):
        A.prism([(u * sc, v * sc) for u, v in BOLT], 1.3, loc=loc, rot=(0, ang, 0), color=col, side_color=rim,
                sharp=30)


# ---------------------------------------------------------------- P6 sculpted clouds (one fused metaball surface, no seams)

def meta_cloud(elems, tris, bot, top, floor=0.0, ceil=None, res=0.55, gamma=0.8):
    """elems: (x, y, z, radius, (sx, sy, sz)) metaball ellipsoids fused into one surface, base cut flat at `floor`
    (and the top at `ceil`, for an anvil), decimated to `tris`, smooth shaded with a bottom->top vertex gradient."""
    mb = A.bpy.data.metaballs.new("mb")
    mb.resolution = mb.render_resolution = res
    mb.threshold = 0.6
    ob = A.bpy.data.objects.new("mb", mb)
    A.bpy.context.scene.collection.objects.link(ob)
    for x, y, z, r, s in elems:
        el = mb.elements.new()
        el.type = "ELLIPSOID"
        el.co, el.radius = (x, y, z), r
        el.size_x, el.size_y, el.size_z = s
    A.bpy.context.view_layer.update()
    me = A.bpy.data.meshes.new_from_object(ob.evaluated_get(A.bpy.context.evaluated_depsgraph_get()))
    A.bpy.data.objects.remove(ob)
    bm = A.bmesh.new()
    bm.from_mesh(me)
    for z, no in ((floor, (0, 0, 1)), (ceil, (0, 0, -1))):
        if z is None:
            continue
        cut = A.bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z),
                                       plane_no=no, clear_inner=True)
        A.bmesh.ops.holes_fill(bm, edges=[e for e in cut["geom_cut"] if isinstance(e, A.bmesh.types.BMEdge)])
    tmp = A.bpy.data.objects.new("tmp", A.bpy.data.meshes.new("tmp"))
    bm.to_mesh(tmp.data)
    bm.free()
    A.bpy.context.scene.collection.objects.link(tmp)
    n0 = sum(len(p.vertices) - 2 for p in tmp.data.polygons)
    dec = tmp.modifiers.new("dec", "DECIMATE")
    dec.ratio = min(1.0, tris / max(1, n0) * 0.97)
    dec.use_collapse_triangulate = True
    A.bpy.context.view_layer.update()
    me2 = A.bpy.data.meshes.new_from_object(tmp.evaluated_get(A.bpy.context.evaluated_depsgraph_get()))
    A.bpy.data.objects.remove(tmp)
    bm = A.bmesh.new()
    bm.from_mesh(me2)
    zs = [v.co.z for v in bm.verts]
    z0, z1 = min(zs), max(zs)

    def grad(co, n):
        t = clamp01((co.z - z0) / max(0.01, z1 - z0)) ** gamma
        return A.mix(bot, top, clamp01(t + 0.12 * n.z))

    # 55 deg: the cut base rim / anvil rim stay crisp (bevelled read), the puffy body stays smooth
    A._obj(bm, top, smooth=True, sharp=55, vert_fn=grad)


CLOUD_BOT, CLOUD_TOP = (172, 184, 228), (255, 255, 255)


@spec("CorridorProps", "CorridorProp", False, 500, ["REF-157", "REF-162"])
def FlatCumulus():
    E = lambda x, y, z, r, s=(1, 1, 1): (x, y, z, r, s)
    meta_cloud([E(-6, 0, 1.5, 5, (1.3, 1, 0.8)), E(0.5, 0, 2, 6, (1.3, 1.1, 0.85)), E(7, 0.5, 1.5, 4.6, (1.2, 1, 0.8)),
                E(-2, 3, 1.5, 4.5), E(3, -3, 1.5, 4.5), E(-3.5, 0.5, 5, 4.6), E(2.5, -0.5, 6, 5.2), E(7, 0, 4.2, 3.4),
                E(-8.5, 0, 3.6, 3.2), E(0, 2.5, 4.5, 3.8)], 480, CLOUD_BOT, CLOUD_TOP, floor=0.4)


@spec("CorridorProps", "CorridorProp", False, 500, ["REF-157", "REF-162"])
def LayeredDeck():
    E = lambda x, y, z, r, s=(1, 1, 1): (x, y, z, r, s)
    low = [E(x, y, 1.2, 6.4, (1.4, 1.25, 0.55)) for x, y in ((-13, 0), (-6.5, 2), (0, -1), (6.5, 1.5), (13, 0),
                                                            (-3, -4.5), (4, 4.5))]
    up = [E(x, y, 3.8, 5.4, (1.3, 1.15, 0.62)) for x, y in ((-8, 0), (0.5, 0.5), (8.5, -0.5))]
    meta_cloud(low + up + [E(-2, 0, 6.2, 4.6, (1.2, 1, 0.75)), E(5, 0.5, 5.8, 4, (1.1, 1, 0.8)),
                           E(-10, 0.5, 4.8, 3.4, (1.1, 1, 0.8))], 490, CLOUD_BOT,
               CLOUD_TOP, floor=0.3)


@spec("CorridorProps", "CorridorProp", False, 500, ["REF-157", "REF-162"])
def WispyRibbon():
    E = lambda x, y, z, r, s=(1, 1, 1): (x, y, z, r, s)
    # a long streak: overlapping squashed ellipsoids along a gentle S curve, tapering at both ends
    pts = [E(-15 + 3 * i, 1.6 * math.sin(i * 0.55), 1.2 + 0.25 * math.sin(i * 0.8), 2.4 + 1.9 * math.sin(math.pi * i / 10),
             (1.6, 1.5, 0.6)) for i in range(11)]
    meta_cloud(pts + [E(-3, 0.5, 2.8, 3.2, (1.5, 1.2, 0.65)), E(4, -0.8, 2.6, 2.9, (1.5, 1.2, 0.65))], 420, CLOUD_BOT,
               CLOUD_TOP, floor=0.2, gamma=0.7)


@spec("CorridorProps", "CorridorProp", False, 500, ["REF-053", "REF-157"])
def StormAnvil():
    # cumulonimbus: bulky lumpy base cluster (REF-053 chunk), a wide column, then a flat-topped anvil spreading out
    E = lambda x, y, z, r, s=(1, 1, 1): (x, y, z, r, s)
    base = [E(-6, 0, 3, 7), E(0, 1, 3.5, 8), E(6.5, -1, 3, 7), E(-2, -4.5, 3, 6), E(3, 4.5, 3, 6), E(-9, 2, 2.5, 5)]
    mid = [E(-3, 0, 8.5, 7), E(3.5, 0, 9, 7), E(0, 0.5, 11, 7.2), E(-6.5, -1, 9.5, 5)]
    anvil = [E(x, y, 14, 6.2, (1.45, 1.25, 0.7)) for x, y in ((-8, 0), (0, 0.5), (8.5, -0.5), (0, 5), (1, -5))]
    meta_cloud(base + mid + anvil, 490, (74, 76, 116), (206, 208, 232), floor=0.6, ceil=16.8, gamma=0.85)


# ---------------------------------------------------------------- P7 corridor framing, clusters and landmarks

def zgrad(lo, hi, z0, z1):
    return lambda co, n: A.mix(lo, hi, clamp01((co.z - z0) / (z1 - z0)))


def arc_pts(r, a0, a1, n, y=0.0):
    return [(r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y, r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


@spec("CorridorProps", "CorridorProp", False, 2500, ["REF-057", "REF-058"])
def TieredIsle():
    # Z1 framing: a two-tier grass island with a waterfall cliff, a rocklet, a rope bridge and three trees
    GRASS, GRASS2, DIRT, STONE = (110, 200, 90), (150, 225, 110), (150, 104, 66), (120, 116, 124)
    for (x, y, z, r, d) in ((0, 0, 0, 13, 13), (17, 2, -7, 7, 8), (-13, -3, 5, 4.5, 6)):
        A.cone(r * 1.02, r, 1.8, loc=(x, y, z + 0.9), seg=10, color=GRASS, smooth=False,
               vert_fn=lambda co, n, z=z: GRASS2 if n.z > 0.5 else GRASS)
        A.cone(r * 0.18, r, d, loc=(x, y, z - d / 2), seg=10, color=DIRT, smooth=False,
               vert_fn=zgrad(STONE, DIRT, z - d, z - d * 0.3))
    A.box((3.2, 0.8, 15), loc=(5, -11.6, -6.2), color=(200, 236, 255), smooth=False,
          vert_fn=zgrad((120, 190, 245), (236, 250, 255), -13.7, 1.3))
    A.ico((3.2, 2.2, 1.6), loc=(5, -11.4, -14), subdiv=1, color=(236, 246, 255), smooth=True)
    A.tube([(11.5, 1, 0.5), (14, 1.5, -2.2), (16, 2, -6.2)], [0.45, 0.45, 0.45], sides=4, flat=0.25,
           ref=(0, 0, 1), color=(176, 120, 70), smooth=False)
    for (x, y, z, h) in ((-4, 3, 1.8, 6), (3, 5, 1.8, 5), (18, 3, -5.2, 4.5)):
        A.cone(0.35, 0.35, h * 0.4, loc=(x, y, z + h * 0.2), seg=5, color=(120, 80, 50), smooth=False)
        A.cone(h * 0.38, 0.0, h * 0.8, loc=(x, y, z + h * 0.75), seg=6, color=(70, 160, 80), smooth=False,
               vert_fn=zgrad((60, 140, 70), (130, 210, 110), z + h * 0.35, z + h * 1.15))


@spec("CorridorProps", "CorridorProp", False, 2500, ["REF-064", "REF-067"])
def CrystalPagoda():
    # Z2 framing: a pastel sky pagoda, four tiers, flared roofs, a crystal spire, crystals round the base
    TIERS = [(255, 200, 230), (200, 210, 255), (200, 255, 225), (255, 236, 190)]
    ROOF = [(240, 120, 200), (150, 140, 255), (110, 210, 200), (255, 170, 120)]
    z = 0.0
    for i in range(4):
        r = 8.0 - 1.6 * i
        h = 6.0 - 0.8 * i
        A.cone(r, r, h, loc=(0, 0, z + h / 2), seg=8, color=TIERS[i], smooth=False)
        A.cone(r + 3.2, r * 0.35, 2.6, loc=(0, 0, z + h + 1.0), seg=8, color=ROOF[i], smooth=False,
               vert_fn=zgrad(ROOF[i], A.mix(ROOF[i], (255, 255, 255), 0.5), z + h - 0.3, z + h + 2.3))
        z += h + 2.0
    A.cone(1.6, 0.0, 9, loc=(0, 0, z + 4.5), seg=6, color=(235, 245, 255), smooth=False,
           vert_fn=zgrad((180, 220, 255), (255, 255, 255), z, z + 9))
    for k in range(5):
        a = math.radians(72 * k + 20)
        A.cone(1.3, 0.0, 6 + (k % 2) * 3, loc=(7.5 * math.cos(a), 7.5 * math.sin(a), -2.0),
               rot=(math.cos(a) * -25, math.sin(a) * 25, 0), seg=5, color=TIERS[k % 4], smooth=False)
    A.cone(9.5, 3.0, 5.0, loc=(0, 0, -2.5), rot=(180, 0, 0), seg=8, color=(236, 220, 255), smooth=False)


@spec("CorridorProps", "CorridorProp", False, 2500, ["REF-065", "REF-066"])
def RainbowArch():
    # Z2 framing: a four-band rainbow arch over (or under) the whole tunnel (inner radius 101), cloud puffs at both feet
    BANDS = ((255, 110, 200), (255, 215, 80), (110, 230, 160), (100, 190, 255))
    for k, col in enumerate(BANDS):
        A.tube(arc_pts(122 - 7 * k, 0, 180, 18), [3.6] * 19, sides=6, flat=2.6, ref=(0, 1, 0), color=col, cap=False,
               smooth=True, sharp=80)
    for sx in (-1, 1):
        A.ico((17, 14, 10), loc=(sx * 111.5, 0, 3), subdiv=2, color=(255, 255, 255), smooth=True,
              vert_fn=zgrad((200, 212, 245), (255, 255, 255), -6, 10))


@spec("CorridorProps", "CorridorProp", False, 2500, ["REF-073", "REF-074"])
def TeslaCoil():
    # Z3 framing: a floating Tesla coil - basalt rock base, silver column wound with copper coils, toroid crown
    # (the game adds the neon orb on top and the arcing bolt between a pair)
    COPPER, COPPER2, DARK, SILVER = (225, 135, 70), (250, 185, 110), (40, 44, 62), (210, 216, 232)
    A.cone(5.0, 3.6, 5, loc=(0, 0, 2.5), seg=8, color=DARK, smooth=False,
           vert_fn=zgrad((30, 34, 50), (84, 90, 118), 0, 5))
    A.cone(5.0, 0.8, 7, loc=(0, 0, -3.5), rot=(180, 0, 0), seg=7, color=DARK, smooth=False)
    A.cone(1.5, 1.3, 22, loc=(0, 0, 16), seg=8, color=SILVER, smooth=False)
    for i in range(6):
        A.ring_band(1.4, 2.9, 1.3, seg=12, rot=(90, 0, 0), loc=(0, 0, 8 + 2.3 * i),
                    color=COPPER if i % 2 == 0 else COPPER2, smooth=False)
    A.ring_band(2.2, 5.6, 2.2, seg=16, rot=(90, 0, 0), loc=(0, 0, 27.5), color=SILVER, smooth=False)


@spec("CorridorProps", "CorridorProp", False, 2500, ["REF-071", "REF-073"])
def BasaltSpire():
    # Z3 framing / clusters: tilted faceted basalt columns of mixed heights with glowing cyan rune bands
    DARK, LIGHT, RUNE = (36, 40, 58), (84, 90, 118), (90, 230, 255)
    cols = ((0, 0, 3.2, 34, 4), (5.2, 1.5, 2.4, 24, -7), (-4.6, -1, 2.6, 27, 6), (2, -4.5, 2.0, 18, -4), (-2.5, 4.2, 1.8, 15, 9))
    for x, y, r, h, tilt in cols:
        def shade(co, n, h=h):
            t = co.z / h
            if abs(t - 0.62) < 0.05 or abs(t - 0.74) < 0.03:
                return RUNE
            return A.mix(DARK, LIGHT, clamp01(0.25 + 0.5 * t + 0.25 * n.z))
        A.cone(r, r * 0.82, h, loc=(x, y, h / 2), rot=(tilt * 0.6, tilt, 0), seg=6, color=DARK, smooth=False,
               vert_fn=shade)
        A.cone(r * 0.82, 0.0, r * 1.1, loc=(x + math.sin(math.radians(tilt)) * h * 0.5, y, h + r * 0.5),
               rot=(tilt * 0.6, tilt, 0), seg=6, color=LIGHT, smooth=False)
    A.cone(6.5, 0.0, 8, loc=(0, 0, -3.5), rot=(180, 0, 0), seg=6, color=DARK, smooth=False)


@spec("CorridorProps", "CorridorProp", False, 2500, ["REF-084", "REF-086"])
def TrussRing():
    # Z4 framing: an orbital station ring round the whole tunnel (radius 100, axis = flight axis), open top and bottom:
    # two truss arcs (4 rails + zig-zag struts), solar panels and beacon lights
    RAIL, STRUT, PANEL, LAMP = (200, 210, 230), (140, 150, 175), (60, 110, 220), (120, 240, 255)
    for a0, a1 in ((-55, 55), (125, 235)):
        for rr in (97.0, 103.0):
            for y in (-2.5, 2.5):
                A.tube(arc_pts(rr, a0, a1, 12, y), [0.9] * 13, sides=4, color=RAIL, cap=False, smooth=False)
        for i in range(12):
            p, q = arc_pts(97.0, a0, a1, 12, -2.5)[i], arc_pts(103.0, a0, a1, 12, 2.5)[i + 1]
            A.tube([p, q], [0.45, 0.45], sides=3, color=STRUT, cap=False, smooth=False)
            p, q = arc_pts(103.0, a0, a1, 12, -2.5)[i], arc_pts(97.0, a0, a1, 12, 2.5)[i + 1]
            A.tube([p, q], [0.45, 0.45], sides=3, color=STRUT, cap=False, smooth=False)
        for i in range(1, 6):
            a = math.radians(a0 + (a1 - a0) * i / 6)
            A.box((9, 0.4, 4.5), loc=(109 * math.cos(a), 0, 109 * math.sin(a)), rot=(0, -math.degrees(a), 0),
                  color=PANEL, smooth=False, vert_fn=lambda co, n: (90, 150, 255) if n.y < -0.5 else (40, 70, 160))
        for a in (a0, a1):
            r_ = math.radians(a)
            A.ico(1.8, loc=(100 * math.cos(r_), -3.5, 100 * math.sin(r_)), subdiv=1, color=LAMP, smooth=False)


@spec("CorridorProps", "CorridorProp", False, 2500, ["REF-090", "REF-096"])
def LunarAsteroid():
    # Z5 cluster (tinted rocklets elsewhere): three faceted moon rocks with a few glowing ice crystals
    import random
    rnd = random.Random(5)
    for (x, y, z, r) in ((0, 0, 0, 6), (7.5, 2, -2.5, 3.6), (-6, -1.5, 2, 3.0)):
        bm_r = (r * rnd.uniform(0.9, 1.15), r * rnd.uniform(0.8, 1.0), r * rnd.uniform(0.7, 0.9))
        A.ico(bm_r, loc=(x, y, z), subdiv=1, rot=(rnd.uniform(0, 60), rnd.uniform(0, 60), 0), smooth=False,
              color=(150, 152, 170), face_fn=lambda c, n: A.mix((92, 94, 116), (206, 208, 222), clamp01(0.5 + 0.5 * n.z)))
    for d, L in (((0.3, -0.4, 1), 5), ((-0.6, -0.5, 0.6), 4), ((0.8, 0.2, 0.7), 3.5)):
        v = A.Vector(d).normalized()
        A.cone(0.8, 0.0, L, loc=tuple(v * (5.2 + L / 2)), rot=along(v), seg=5, color=(140, 230, 255), smooth=False,
               vert_fn=lambda co, n: (200, 245, 255) if n.z > 0 else (120, 210, 250))


@spec("CorridorProps", "CorridorProp", False, 2500, ["REF-091", "REF-093"])
def MoonTempleArch():
    # Z5 framing: a broken moonstone temple arch - two fluted pillars (one snapped), a cracked lintel, glowing runes
    STONE, SHADE, RUNE = (214, 218, 236), (150, 156, 186), (110, 230, 255)
    def pillar(x, h, snap):
        A.box((5, 5, 1.6), loc=(x, 0, 0.8), color=SHADE, smooth=False)
        A.cone(1.9, 1.7, h, loc=(x, 0, 1.6 + h / 2), seg=8, color=STONE, smooth=False,
               vert_fn=lambda co, n, h=h: RUNE if abs(co.z - (1.6 + h * 0.55)) < 0.35 else A.mix(SHADE, STONE, clamp01(0.4 + n.z * 0.3 + co.z / 40)))
        if snap:
            A.cone(1.75, 1.75, 3.0, loc=(x + 1.2, -0.5, 1.6 + h + 1.2), rot=(14, -22, 0), seg=8, color=STONE, smooth=False)
        else:
            A.box((5.2, 5.2, 1.4), loc=(x, 0, 1.6 + h + 0.7), color=SHADE, smooth=False)
    pillar(-9, 26, False)
    pillar(9, 17, True)
    A.box((14, 4.6, 2.6), loc=(-3.5, 0, 31.2), rot=(0, -8, 0), color=STONE, smooth=False,
          vert_fn=lambda co, n: RUNE if abs(co.x + 3.5) < 4 and n.y < -0.5 and abs(co.z - 31.2) < 0.4 else (STONE if n.z > 0.3 else SHADE))
    A.cone(8, 2.5, 6, loc=(0, 0, -3), rot=(180, 0, 0), seg=7, color=(130, 134, 160), smooth=False)


@spec("CorridorProps", "CorridorProp", False, 2500, ["REF-097"])
def ArmillaryRing():
    # Z6 framing: golden armillary rings round the whole tunnel (radius ~95, axis = flight axis) with zodiac studs
    GOLD, DEEP, STUD = (255, 228, 130), (245, 196, 90), (255, 250, 232)  # pale: the game draws it Neon (deep gold went red)
    A.ring_band(92, 96, 2.4, seg=48, color=GOLD, smooth=False,
                vert_fn=lambda co, n: DEEP if abs(n.y) > 0.5 else GOLD)
    A.ring_band(99, 101, 1.4, seg=48, rot=(0, 0, 0), loc=(0, 3.2, 0), color=DEEP, smooth=False)
    for k in range(12):
        a = math.radians(30 * k + 15)
        A.gem2(A.star_pts(4, 2.4, 0.9), 0.8, 0.8, loc=(94 * math.cos(a), -1.6, 94 * math.sin(a)), color=STUD,
               smooth=False)


@spec("CorridorProps", "CorridorProp", False, 2500, ["REF-097", "REF-099"])
def RuinPillar():
    # Z6 cluster: floating celestial marble pillar ruin with gold bands, a snapped top and a fallen drum
    MARBLE, VEIN, GOLD = (240, 236, 250), (196, 186, 226), (250, 206, 90)
    A.box((6, 6, 1.8), loc=(0, 0, 0.9), color=GOLD, smooth=False)
    A.cone(2.2, 2.0, 18, loc=(0, 0, 10.8), seg=10, color=MARBLE, smooth=True, sharp=30,
           vert_fn=lambda co, n: A.mix(VEIN, MARBLE, clamp01(0.5 + 0.5 * math.sin(co.z * 0.9 + co.x * 2))))
    for z in (4.2, 15.5):
        A.cone(2.45, 2.45, 0.8, loc=(0, 0, z), seg=10, color=GOLD, smooth=False)
    A.cone(2.05, 2.05, 3.2, loc=(1.0, -0.6, 21.6), rot=(18, -12, 0), seg=10, color=MARBLE, smooth=False)
    A.cone(2.0, 2.0, 3.2, loc=(4.8, 1.5, 2.2), rot=(90, 0, 30), seg=10, color=VEIN, smooth=False)
    A.cone(5, 1.5, 4, loc=(0, 0, -2), rot=(180, 0, 0), seg=7, color=(120, 90, 170), smooth=False)


@spec("CorridorProps", "CorridorProp", False, 2500, ["REF-096", "REF-102"])
def CrystalComet():
    # Z6 cluster: a glowing crystal comet - faceted head, long tapering tail fading violet (head toward -Y = ahead)
    HEAD, TAIL0, TAIL1 = (236, 220, 255), (200, 140, 255), (90, 40, 170)
    A.gem2([(2.2 * math.cos(math.radians(60 * i)), 2.2 * math.sin(math.radians(60 * i))) for i in range(6)], 3.2, 1.2,
           color=HEAD, smooth=False, rot=(0, 0, 0))
    A.tube([(0, 1.0 + 3 * i, 0.15 * i * i) for i in range(9)], [2.0 - 0.24 * i for i in range(8)] + [0.0], sides=6,
           color=TAIL0, smooth=True, vert_fn=lambda co, n: A.mix(TAIL0, TAIL1, clamp01(co.y / 25)))


# ---------------------------------------------------------------- P6 zone hazard visuals (same hitbox, new look)

def along(d):
    """Euler degrees that turn +Z onto direction d."""
    return tuple(math.degrees(a) for a in A.Vector(d).normalized().to_track_quat("Z", "Y").to_euler())


@spec("CorridorProps", "CorridorProp", False, 500, ["REF-078"])
def BoltBranch():
    # thin branched lightning (game sets Neon + colour and blinks it); top of the trunk at the origin side
    def bolt(path, radii):
        A.tube(path, radii, sides=4, color=(255, 255, 255), smooth=False)
    bolt([(0, 0, 0), (1.2, 0, -3), (-0.6, 0.3, -5.5), (1.0, -0.2, -8.5), (-0.4, 0, -11), (0.6, 0.2, -14)],
         [0.42, 0.4, 0.36, 0.3, 0.22, 0.0])
    bolt([(-0.6, 0.3, -5.5), (-2.6, 0.6, -7), (-2.2, 0.4, -9), (-3.6, 0.8, -10.5)], [0.24, 0.19, 0.13, 0.0])
    bolt([(1.0, -0.2, -8.5), (2.8, -0.6, -10), (2.6, -0.4, -12)], [0.2, 0.14, 0.0])
    bolt([(1.2, 0, -3), (2.2, 1.5, -4.5), (3.4, 1.2, -6)], [0.2, 0.14, 0.0])


@spec("CorridorProps", "CorridorProp", False, 500, ["REF-076"])
def PlasmaMine():
    # Z4 orbital plasma mine: steel-blue core, 12 spikes glowing cyan at the tips, magenta equator band
    DARK, LIGHT, TIP, BAND = (34, 40, 80), (96, 108, 168), (130, 245, 255), (255, 90, 230)
    A.ellipsoid((3.2, 3.2, 3.2), seg=10, rings=7, color=DARK,
                vert_fn=lambda co, n: A.mix(DARK, LIGHT, clamp01(0.5 + 0.5 * co.z / 3.2)))
    phi = (1 + 5 ** 0.5) / 2
    dirs = [(0, s1, s2 * phi) for s1 in (-1, 1) for s2 in (-1, 1)] + [(s1, s2 * phi, 0) for s1 in (-1, 1) for s2 in
                                                                       (-1, 1)] + \
           [(s1 * phi, 0, s2) for s1 in (-1, 1) for s2 in (-1, 1)]
    for d in dirs:
        v = A.Vector(d).normalized()
        A.cone(0.72, 0.12, 2.6, loc=tuple(v * 4.0), rot=along(v), seg=5, color=LIGHT, smooth=False,
               vert_fn=lambda co, n, v=v: A.mix(LIGHT, TIP, clamp01((co.dot(v) - 3.0) / 2.2)))
    A.ring_band(3.3, 3.95, 0.7, seg=20, rot=(90, 0, 0), color=BAND, smooth=False)


@spec("CorridorProps", "CorridorProp", False, 500, ["REF-096"])
def CryoShard():
    # Z5 charged cryo-meteorite: faceted slate rock with jagged ice shards (game adds the amber warning glow)
    ROCK_D, ROCK_L, ICE_D, ICE_L = (54, 62, 98), (112, 122, 164), (110, 196, 245), (236, 250, 255)
    A.ico((4.0, 3.6, 3.4), subdiv=2, smooth=False, color=ROCK_D,
          face_fn=lambda c, n: A.mix(ROCK_D, ROCK_L, clamp01(0.5 + 0.5 * n.z)))
    for d, L in (((0.2, -0.3, 1), 9), ((0.9, -0.2, 0.5), 7.5), ((-0.8, -0.4, 0.6), 8), ((0.6, 0.6, -0.3), 6.5),
                 ((-0.7, 0.5, -0.2), 7), ((0.1, -1, -0.2), 6), ((-0.2, 0.9, 0.7), 6.5), ((0.4, -0.1, -1), 5.5)):
        v = A.Vector(d).normalized()
        A.cone(1.15, 0.0, L, loc=tuple(v * (2.4 + L / 2)), rot=along(v), seg=5, color=ICE_D, smooth=False,
               vert_fn=lambda co, n, v=v, L=L: A.mix(ICE_D, ICE_L, clamp01((co.dot(v) - 2.4) / L + 0.2 * n.z)))


@spec("CorridorProps", "CorridorProp", False, 500, ["REF-102"])
def VoidRift():
    # Z6 void vortex: five spiral arms funnelling back (+Y = away from the viewer) into a black core
    DEEP, EDGE, CORE = (52, 14, 104), (255, 112, 232), (10, 4, 22)
    for k in range(5):
        a0 = 2 * math.pi * k / 5
        path, radii = [], []
        for i in range(11):
            t = i / 10
            ang, r = a0 + t * 1.6 * math.pi, 1.8 + 8.6 * t
            path.append((r * math.cos(ang), 3.4 * (1 - t) ** 1.5, r * math.sin(ang)))
            radii.append(0.0 if i == 10 else 0.45 + 1.15 * math.sin(math.pi * min(1.0, t * 1.2)))
        A.tube(path, radii, sides=4, flat=0.35, ref=(0, 1, 0), color=DEEP,
               vert_fn=lambda co, n: A.mix(DEEP, EDGE, clamp01((math.hypot(co.x, co.z) - 1.8) / 8.6) ** 0.8))
    A.cone(2.4, 2.4, 0.4, loc=(0, 3.6, 0), rot=(90, 0, 0), seg=12, color=CORE)


@spec("CorridorProps", "CorridorProp", False, 500, ["REF-060"])
def Pickup_GoldenFeather():
    GOLD, RIM, QUILL = (250, 206, 44), (210, 140, 24), (255, 236, 120)
    curve = lambda v: 0.03 * (v + 3.8) ** 2  # banana curve of the shaft
    vane = [(0.15, -2.2), (0.75, -1.7), (1.1, -0.9), (1.2, -0.1), (0.62, 0.2), (1.15, 0.62), (1.15, 1.5), (0.68, 1.75),
            (1.0, 2.2), (0.75, 3.0), (0.35, 3.6), (0.0, 3.95), (-0.35, 3.4), (-0.7, 2.6), (-0.85, 1.7), (-0.45, 1.4),
            (-0.9, 1.0), (-0.95, 0.0), (-0.8, -1.0), (-0.45, -1.8), (-0.15, -2.2)]
    rot = (0, 26, 0)
    A.prism([(u + curve(v), v) for u, v in vane], 0.5, rot=rot, color=GOLD, side_color=RIM,
            bend=lambda u, v: 0.1 * u * u, sharp=40)
    vs = [-3.8 + 7.4 * i / 7 for i in range(8)]
    A.tube([(curve(v), 0.0, v) for v in vs], [0.36, 0.33, 0.3, 0.27, 0.23, 0.18, 0.12, 0.0], sides=6, color=QUILL,
           rot=rot)


RAIN = [(255, 150, 205), (255, 192, 140), (255, 236, 140), (156, 240, 172), (140, 220, 255), (192, 170, 255)]


def rainbow(c):
    h = (math.degrees(math.atan2(c.z, c.x)) % 360) / 60.0
    i = int(h) % 6
    return A.mix(RAIN[i], RAIN[(i + 1) % 6], h - int(h))


@spec("CorridorProps", "CorridorProp", False, 500, ["REF-068"])
def Pickup_PrismStar():
    WHITE = (255, 255, 255)

    def facet(c, n):
        col = rainbow(c)
        if abs(n.y) < 0.3:  # rim band: pale crystal edge
            return A.mix(col, WHITE, 0.7)
        if math.hypot(c.x, c.z) < 1.1:  # inner facets: bright core
            return A.mix(col, WHITE, 0.55)
        return A.mix(col, WHITE, 0.12 if star_parity(c, 5, 90) else 0.0)

    A.gem2(A.star_pts(5, 3.3, 1.72), 1.1, 1.1, rim=0.45, inner=0.42, lift=0.08, color=WHITE, smooth=False,
           face_fn=facet)


@spec("CorridorProps", "CorridorProp", False, 500, ["REF-076"])
def Pickup_SparkOrb():
    BASE1, BASE2, VEIN = (40, 128, 240), (112, 212, 255), (226, 250, 255)
    import random
    rng = random.Random(76)
    arcs = []
    for _ in range(9):
        n = A.Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized()
        m = n.orthogonal().normalized()
        m.rotate(A.Matrix.Rotation(rng.uniform(0, 6.28), 3, n))
        arcs.append((n, m))

    def orb(co, n):  # per-vertex: soft glowing veins blended into a blotchy electric-blue body
        p = co.normalized()
        blot = math.sin(3.1 * p.x + 1.3) * math.sin(2.7 * p.y + 0.4) * math.sin(3.3 * p.z + 2.1)
        col = A.mix(BASE1, BASE2, clamp01(0.45 + 0.9 * blot))
        s = 0.0
        for k, (a, m) in enumerate(arcs):  # zigzag great-circle arcs (wiggle along the arc reads as lightning)
            if p.dot(m) > 0.1:
                d = p.dot(a) + 0.07 * math.sin(17.0 * p.dot(m) + k)
                s = max(s, math.exp(-(d / 0.075) ** 2))
        return A.mix(col, VEIN, s)  # soft per-vertex veins (face-chain veins read as confetti at this density)

    A.ico(3.0, color=BASE1, subdiv=3, vert_fn=orb)
    small = [(0, 0), (0.45, 0), (0.2, -0.7), (0.55, -0.7), (-0.15, -1.8), (0.05, -0.95), (-0.3, -0.95)]
    for deg in (35, 145, 215, 325):
        d = (math.cos(math.radians(deg)), math.sin(math.radians(deg)))
        e = (-d[1], d[0])
        bx, bz = d[0] * 2.65, d[1] * 2.65
        A.prism([(bx + e[0] * u - d[0] * v, bz + e[1] * u - d[1] * v) for u, v in small], 0.6, color=VEIN,
                side_color=(120, 220, 255), sharp=30)


@spec("CorridorProps", "CorridorProp", False, 500, ["REF-084"])
def Pickup_SolarCell():
    BD, BM, BL = (112, 72, 34), (166, 112, 50), (206, 152, 74)
    AMB, BRI = (246, 140, 30), (255, 226, 110)
    tilt = -25
    rot = (0, tilt, 0)
    ax = A.Vector((math.sin(math.radians(tilt)), 0, math.cos(math.radians(tilt))))
    A.lathe([(0, -3.3), (1.2, -3.3), (1.4, -3.1), (1.4, -2.3), (1.15, -2.2), (1.0, -2.0)], seg=16, rot=rot,
            colors=[BD, BM, BL, BM, BD], sharp=40)
    A.lathe([(1.05, -2.15), (1.08, -0.7), (1.08, 0.7), (1.05, 2.05)], seg=16, rot=rot, color=AMB,
            vert_fn=lambda co, n: A.mix(AMB, BRI, clamp01(1.0 - abs(co.dot(ax)) / 2.1)))
    A.lathe([(1.0, 1.95), (1.15, 2.1), (1.4, 2.2), (1.4, 2.95), (1.2, 3.1), (0.62, 3.1), (0.6, 3.45), (0, 3.5)],
            seg=16, rot=rot, colors=[BD, BM, BL, BM, BD, BL, BM], sharp=40)


@spec("CorridorProps", "CorridorProp", False, 500, ["REF-092"])
def Pickup_Moonstone():
    LO, HI = (84, 112, 170), (244, 248, 255)
    n = 16
    path, radii = [], []
    for k in range(n + 1):
        th = math.radians(42 + 276 * k / n)
        path.append((0.5 + 2.7 * math.cos(th), 0.0, 2.7 * math.sin(th)))
        radii.append(1.3 * math.sin(math.pi * k / n) ** 1.1)

    def shade(co, nn):  # outer edge and top catch the light, inner curve darker (silver-blue chrome)
        out = (math.hypot(co.x - 0.5, co.z) - 2.7) / 1.3
        return A.mix(LO, HI, clamp01(0.3 + 0.25 * co.z / 3.6 + 0.5 * out))

    A.tube(path, radii, sides=8, color=LO, flat=0.8, ref=(0, 1, 0), vert_fn=shade)


@spec("CorridorProps", "CorridorProp", False, 500, ["REF-100"])
def Pickup_FallenStar():
    GL, GD, ML, MD, MC = (248, 208, 110), (196, 142, 56), (248, 104, 226), (178, 58, 156), (255, 172, 240)

    def gold(c, n):
        if abs(n.y) < 0.35:
            return GD
        return GL if star_parity(c, 5, 90) == 0 else GD

    def mag(c, n):
        if math.hypot(c.x, c.z) < 0.8:
            return MC
        return ML if star_parity(c, 5, 90) == 0 else MD

    # gold bevelled frame plate + magenta faceted gem sitting proud of it (crease where the bevels meet)
    A.gem2(A.star_pts(5, 3.35, 1.65), 0.3, 0.3, rim=0.4, color=GL, smooth=False, face_fn=gold)
    A.gem2(A.star_pts(5, 2.45, 1.2), 1.0, 1.0, rim=0.5, inner=0.4, lift=0.05, color=ML, smooth=False, face_fn=mag)


# ---------------------------------------------------------------- hub props (grounded, bottom-centre pivot, < 500 tris)

def chevron(scale):
    return [(u * scale, v * scale) for u, v in ((0, 1.0), (-2.4, -1.2), (-1.4, -1.2), (0, -0.2), (1.4, -1.2),
                                                 (2.4, -1.2))]


GOLD_P, GOLD_PD = (244, 192, 70), (196, 138, 40)


@spec("Props", "Prop", True, 500, ["REF-027", "REF-028"])
def LaunchPad():
    # 18-stud radius temple dais; chevrons point to the front (-Z in Roblox = up the sky lane).
    WHITE, TEAL, CENTRE = (242, 242, 238), (44, 204, 204), (214, 232, 240)
    prof = [(18.0, 0.0), (17.0, 1.3), (15.4, 1.3), (15.0, 1.1), (12.2, 1.1), (11.9, 1.2), (10.9, 1.2), (10.6, 1.1),
            (0, 1.1)]
    A.lathe(prof, seg=24, colors=[WHITE, GOLD_P, GOLD_PD, WHITE, TEAL, TEAL, TEAL, CENTRE], sharp=30)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        A.box((4.4, 2.2, 1.2), loc=(16.2 * math.cos(a), 16.2 * math.sin(a), 1.7), rot=(0, 0, 45 + 90 * k + 90),
              color=GOLD_P, sharp=30, face_fn=lambda c, n: GOLD_PD if n.z < 0.5 else None)
    for y in (4.0, -0.6, -5.2):
        A.prism(chevron(1.9), 0.26, loc=(0, y, 1.16), rot=(90, 0, 0), color=(90, 236, 226),
                side_color=(40, 180, 180), sharp=30)


@spec("Props", "Prop", True, 500, ["REF-031"])
def Pedestal():
    # ~4 studs wide, 2.5 tall; teal socket floor at Y 2.35 (PetSocket sits on it).
    WHITE, SHADE, TEAL = (244, 244, 240), (214, 218, 226), (70, 214, 208)
    prof = [(2.0, 0.0), (2.0, 0.35), (1.75, 0.5), (1.4, 0.56), (1.32, 0.72), (1.32, 1.0), (1.4, 1.06), (1.4, 1.22),
            (1.32, 1.28), (1.32, 2.0), (1.75, 2.3), (1.75, 2.5), (1.45, 2.5), (1.32, 2.35), (0, 2.35)]
    A.lathe(prof, seg=16, colors=[WHITE, GOLD_P, WHITE, SHADE, WHITE, GOLD_P, GOLD_P, GOLD_P, WHITE, GOLD_P, GOLD_P,
                                  GOLD_P, GOLD_PD, TEAL], sharp=35)


# ---------------------------------------------------------------- pets (grounded, bottom-centre pivot, < 1500 tris)
# Cartoon style of the bluebird anchor: chunky soft bodies, big glossy eyes (dark iris + white highlights).

IRIS, IRIS_LO, WHITE_HL = (30, 22, 24), (104, 70, 54), (255, 255, 255)


def facing(n):
    """Euler degrees that turn a part's local -Y (its front) onto direction n."""
    return tuple(math.degrees(a) for a in (-n).to_track_quat("Y", "Z").to_euler())


def on_ell(C, R, x, z, inset=0.05):
    """Front (-Y) surface point (pushed `inset` inward) and outward normal of ellipsoid C, R above (x, z)."""
    u, w = (x - C[0]) / R[0], (z - C[2]) / R[2]
    y = C[1] - R[1] * math.sqrt(max(0.0, 1 - u * u - w * w))
    n = A.Vector(((x - C[0]) / R[0] ** 2, (y - C[1]) / R[1] ** 2, (z - C[2]) / R[2] ** 2)).normalized()
    return A.Vector((x, y, z)) - n * inset, n


def eye(p, n, s=1.0, sclera=False):
    rot = facing(n)
    M = A.Euler(tuple(math.radians(a) for a in rot), "XYZ").to_matrix()
    if sclera:  # thin white rim around the iris (REF-104 eyes)
        A.ellipsoid((0.4 * s, 0.1 * s, 0.46 * s), loc=p + M @ A.Vector((0, 0.03 * s, 0)), rot=rot, color=(250, 250, 252),
                    seg=8, rings=4)
    A.ellipsoid((0.34 * s, 0.14 * s, 0.4 * s), loc=p, rot=rot, color=IRIS, seg=8, rings=6,
                vert_fn=lambda co, nn: A.mix(IRIS, IRIS_LO, clamp01(-(co.z - p.z) / (0.4 * s) - 0.15)))
    A.ellipsoid((0.11 * s, 0.06 * s, 0.11 * s), loc=p + M @ A.Vector((-0.1 * s, -0.115 * s, 0.14 * s)), rot=rot,
                color=WHITE_HL, seg=6, rings=4)
    A.ellipsoid((0.05 * s, 0.04 * s, 0.05 * s), loc=p + M @ A.Vector((0.11 * s, -0.105 * s, -0.14 * s)), rot=rot,
                color=WHITE_HL, seg=4, rings=3)


def eyes_on_ell(C, R, dx, z, s=1.0, sclera=False):
    for sx in (-1, 1):
        p, n = on_ell(C, R, C[0] + sx * dx, z)
        eye(p, n, s, sclera)


def eyes_flat(y_front, dx, z, s=1.0):
    for sx in (-1, 1):
        eye(A.Vector((sx * dx, y_front + 0.03, z)), A.Vector((0, -1, 0)), s)


def belly(C, R, top, base, fill, front=0.25):
    """face_fn: `fill` on the front-lower part of an ellipsoid (boundary rises toward the front centre)."""
    def fn(c, n):
        lim = C[2] - R[2] * 0.1 + top * max(0.0, -(c.y - C[1]) / R[1] - front)
        return fill if (c.z < lim and c.y < C[1] - R[1] * front) else base
    return fn


@spec("Pets", "Pet", True, 1500, ["REF-104", "REF-105"])
def SkyChick():
    YEL, YEL_D, BELLY, ORANGE, ORANGE_D = (255, 222, 52), (246, 196, 32), (246, 246, 250), (250, 136, 36), (214, 96, 24)
    C, R = (0.0, 0.0, 1.95), (1.6, 1.5, 1.85)
    A.ellipsoid(R, loc=C, color=YEL, seg=16, rings=12)
    A.ellipsoid((1.42, 1.2, 1.25), loc=(0, -0.35, 1.5), color=BELLY, seg=12, rings=8)  # belly: clean curved boundary
    eyes_on_ell(C, R, 0.62, 2.62, 1.0, sclera=True)
    p, n = on_ell(C, R, 0.0, 2.14, 0.12)
    A.cone(0.4, 0.04, 0.5, loc=p + n * 0.24, rot=(90, 0, 0), color=ORANGE, seg=8,
           face_fn=lambda c, nn: ORANGE_D if nn.z < -0.3 else None)
    for sx in (-1, 1):
        A.ellipsoid((0.22, 0.5, 0.74), loc=(sx * 1.5, 0.15, 1.85), rot=(0, -sx * 24, 0), color=YEL_D, seg=10, rings=6)
        A.ellipsoid((0.42, 0.52, 0.16), loc=(sx * 0.58, -0.42, 0.14), color=ORANGE, seg=8, rings=5)
    for b, h in ((-24, 0.42), (0, 0.5), (24, 0.42)):
        r = math.radians(b)
        A.ellipsoid((0.13, 0.11, h), loc=(math.sin(r) * h * 0.85, 0.05, 3.66 + math.cos(r) * h * 0.85), rot=(0, b, 0),
                    color=YEL_D, seg=8, rings=5)


def local(loc, rot, off):
    M = A.Euler(tuple(math.radians(a) for a in rot), "XYZ").to_matrix()
    return A.Vector(loc) + M @ A.Vector(off)


@spec("Pets", "Pet", True, 1500, ["REF-106", "REF-107"])
def WindBunny():
    MINT, MINT_D, WHITE, PINK, BLUSH = (146, 230, 196), (118, 206, 172), (246, 251, 248), (250, 186, 206), (255, 160, 184)
    A.ellipsoid((1.25, 1.15, 1.1), loc=(0, 0.2, 1.1), color=MINT, seg=12, rings=8)                 # body
    A.ellipsoid((0.85, 0.6, 0.8), loc=(0, -0.45, 1.0), color=WHITE, seg=8, rings=6)                 # belly
    A.box((2.5, 2.0, 2.05), loc=(0, -0.2, 2.95), color=MINT, bevel=0.6, bseg=2)                     # big head
    A.ellipsoid((0.7, 0.35, 0.45), loc=(0, -1.18, 2.55), color=WHITE, seg=8, rings=6)               # muzzle
    A.ellipsoid((0.2, 0.08, 0.35), loc=(0, -1.2, 3.05), color=WHITE, seg=6, rings=4)                # blaze
    A.ellipsoid((0.14, 0.09, 0.1), loc=(0, -1.5, 2.72), color=(236, 120, 156), seg=6, rings=3)     # nose
    eyes_flat(-1.2, 0.56, 3.05, 1.12)
    for sx in (-1, 1):
        A.ellipsoid((0.24, 0.05, 0.15), loc=(sx * 0.82, -1.2, 2.6), color=BLUSH, seg=6, rings=3)
        erot = (-8, sx * 32, 0)
        ec = (sx * 1.32, 0.05, 4.82)
        A.ellipsoid((0.58, 0.2, 1.3), loc=ec, rot=erot, color=MINT, seg=8, rings=6)                 # wide ear
        A.ellipsoid((0.36, 0.08, 1.0), loc=local(ec, erot, (0, -0.15, -0.05)), rot=erot, color=PINK, seg=6, rings=4)
        A.ellipsoid((0.3, 0.38, 0.22), loc=(sx * 0.45, -0.95, 0.2), color=WHITE, seg=6, rings=4)    # front paws
        A.ellipsoid((0.38, 0.6, 0.24), loc=(sx * 0.95, -0.25, 0.22), color=MINT_D, seg=8, rings=4)  # hind feet
    A.ico(0.5, loc=(0, 1.4, 0.85), color=WHITE, subdiv=2)                                           # tail puff


@spec("Pets", "Pet", True, 1500, ["REF-108", "REF-109"])
def CloudPuppy():
    WHITE, SHADE, BLUE, CY, CW, DARK = (246, 248, 252), (222, 228, 240), (132, 182, 242), (120, 212, 232), \
        (236, 250, 255), (52, 50, 66)
    A.box((2.1, 1.8, 1.8), loc=(0, -0.25, 3.0), color=WHITE, bevel=0.5, bseg=2)               # head
    A.ellipsoid((0.6, 0.34, 0.4), loc=(0, -1.12, 2.6), color=WHITE, seg=8, rings=5)            # muzzle
    A.ellipsoid((0.18, 0.11, 0.13), loc=(0, -1.43, 2.8), color=DARK, seg=6, rings=3)           # nose
    eyes_flat(-1.15, 0.52, 3.15, 0.95)
    A.box((1.6, 2.3, 1.45), loc=(0, 0.45, 1.45), color=WHITE, bevel=0.4, bseg=2)               # body
    for sx in (-1, 1):
        A.ellipsoid((0.3, 0.45, 0.95), loc=(sx * 1.16, -0.2, 2.95), rot=(0, -sx * 18, 0), color=BLUE, seg=8,
                    rings=6)
        for y in (-0.35, 1.2):
            A.box((0.5, 0.5, 0.85), loc=(sx * 0.5, y, 0.42), color=WHITE, bevel=0.12, bseg=1,
                  face_fn=lambda c, n: SHADE if n.z < -0.5 else None)
    for k in range(7):
        a = math.radians(-90 + 360 * k / 7)
        A.ellipsoid((0.46, 0.42, 0.4), loc=(1.0 * math.cos(a), -0.2 + 1.0 * math.sin(a), 2.08), color=CW, seg=8,
                    rings=5, vert_fn=lambda co, n: A.mix(CY, CW, clamp01((co.z - 1.8) / 0.5)))
    for loc, r in (((0, 1.8, 2.0), 0.44), ((0, 2.0, 2.55), 0.38)):
        A.ellipsoid((r, r, r), loc=loc, color=CW, seg=8, rings=5,
                    vert_fn=lambda co, n: A.mix(CY, CW, clamp01((co.z - 1.6) / 1.0)))


@spec("Pets", "Pet", True, 1500, ["REF-110", "REF-111"])
def GoldenRobin():
    GOLD, GOLD_D, CREAM, ORANGE, FL, FW = (250, 178, 40), (226, 142, 26), (252, 224, 164), (240, 112, 36), \
        (255, 206, 52), (255, 252, 226)
    C, R = (0.0, 0.0, 2.0), (1.45, 1.4, 1.85)
    A.ellipsoid(R, loc=C, color=GOLD, seg=14, rings=10)
    A.ellipsoid((1.25, 1.1, 1.3), loc=(0, -0.38, 1.55), color=CREAM, seg=10, rings=6)          # belly
    eyes_on_ell(C, R, 0.6, 2.72, 0.95)
    p, n = on_ell(C, R, 0.0, 2.24, 0.12)
    A.cone(0.32, 0.03, 0.55, loc=p + n * 0.26, rot=(90, 0, 0), color=ORANGE, seg=8)
    flame = [(0, 1.75), (0.2, 1.25), (0.44, 1.32), (0.4, 0.72), (0.52, 0.32), (0.32, 0.0), (-0.32, 0.0), (-0.52, 0.32),
             (-0.4, 0.72), (-0.44, 1.32), (-0.2, 1.25)]
    A.prism(flame, 0.5, loc=(0, 0.05, 3.6), color=FL, vert_fn=lambda co, nn: A.mix(FL, FW, clamp01((co.z - 3.9) / 1.2)))
    for sx in (-1, 1):
        A.ellipsoid((0.2, 0.66, 0.52), loc=(sx * 1.36, 0.1, 2.2), rot=(-14, 0, sx * 6), color=GOLD, seg=6, rings=4)
        for i, (th, L) in enumerate(((-10, 1.6), (-22, 1.55), (-34, 1.4), (-46, 1.2))):  # folded wing fan
            t = math.radians(th)
            root = A.Vector((sx * 1.4, -0.1 + 0.06 * i, 2.4 - 0.2 * i))
            d = A.Vector((sx * 0.1, math.cos(t), math.sin(t))).normalized()
            A.ellipsoid((0.12, L / 2, 0.36), loc=root + d * (L / 2), rot=(th, 0, sx * 6), color=GOLD_D if i % 2 else GOLD,
                        seg=6, rings=4)
        A.ellipsoid((0.36, 0.5, 0.15), loc=(sx * 0.5, -0.35, 0.14), color=ORANGE, seg=8, rings=5)
    for i, b in enumerate((-30, -10, 10, 30)):  # tail fan, up and back
        r = math.radians(b)
        A.ellipsoid((0.22, 0.1, 0.8), loc=(math.sin(r) * 0.6, 1.55, 1.75 + math.cos(r) * 0.6), rot=(-48, b, 0),
                    color=GOLD_D if i % 2 else GOLD, seg=6, rings=4)


# ---------------------------------------------------------------- wings (mid-air, centre pivot, < 2000 tris)

def rim_gold(ctr, rot, rad, base, gold):
    """vert_fn: gold along the upper outline of a flat ellipsoid (its local XZ silhouette), base colour elsewhere."""
    Mi = A.Euler(tuple(math.radians(a) for a in rot), "XYZ").to_matrix().inverted()

    def fn(co, n):
        l = Mi @ (co - ctr)
        if l.z < -0.3 * rad[2]:
            return base
        return A.mix(base, gold, clamp01(((l.x / rad[0]) ** 2 + (l.z / rad[2]) ** 2 - 0.72) / 0.25))
    return fn


@spec("Wings", "Wing", False, 2000, ["REF-034", "REF-035"])
def FeatherStarter():
    # Built around the UpperTorso centre at the origin (character faces -Y, so the back is +Y); warm white, gold tips.
    WARM, TIP = (252, 247, 232), (246, 198, 84)
    feathers = [  # (root x, root z, angle deg from +X toward +Z, length, width, layer)
        (3.5, 1.6, -30, 2.1, 0.42, 0), (3.2, 1.2, -46, 2.1, 0.42, 0), (2.85, 0.8, -60, 2.0, 0.42, 0),
        (2.45, 0.45, -72, 1.85, 0.42, 0), (2.0, 0.2, -82, 1.7, 0.4, 0),
        (1.55, 0.05, -88, 1.5, 0.4, 0), (1.15, 0.0, -94, 1.35, 0.38, 0), (0.75, 0.05, -100, 1.15, 0.36, 0),
        (0.38, 0.15, -105, 0.95, 0.34, 0),
        (1.0, 1.25, -40, 1.0, 0.45, 1), (1.8, 1.45, -45, 1.1, 0.45, 1), (2.6, 1.75, -50, 1.05, 0.45, 1),
    ]
    sweep = 15  # wings angle back in a shallow V seen from above
    for sx in (-1, 1):
        Z = A.Matrix.Rotation(math.radians(sx * sweep), 3, "Z")
        for rad, off, tilt in (((1.7, 0.16, 1.0), (1.85, 1.05), 18), ((0.95, 0.15, 0.55), (3.15, 1.95), 35)):
            ctr = Z @ A.Vector((sx * off[0], 0.0, off[1])) + A.Vector((0, 0.96, 0))  # wing body, then wrist arch
            rot = (0, -sx * tilt, sx * sweep)
            A.ellipsoid(rad, loc=ctr, rot=rot, color=WARM, seg=12 if tilt == 18 else 10, rings=8 if tilt == 18 else 6,
                        vert_fn=rim_gold(ctr, rot, rad, WARM, TIP))
        for x0, z0, ang, L, w, layer in feathers:
            a = math.radians(ang)
            d = Z @ A.Vector((sx * math.cos(a), 0.0, math.sin(a)))
            root = Z @ A.Vector((sx * x0, 0.0, z0)) + A.Vector((0, 0.8 + 0.17 * layer, 0))
            A.ellipsoid((w, 0.12, L / 2), loc=root + d * (L / 2), rot=(0, (90 - ang) * sx, sx * sweep), color=WARM,
                        seg=6, rings=5, vert_fn=lambda co, n, root=root, d=d, L=L: A.mix(
                            WARM, TIP, clamp01(((co - root).dot(d) / L - 0.45) / 0.4)))
    return {"attach_origin": (0.0, 0.0, 0.0)}


# ---------------------------------------------------------------- runner

def run(names):
    import jsonlock  # parallel batch builders share build_info.json
    info_path = os.path.join(OUT, "build_info.json")
    info = {}
    for name in names:
        sp = REG[name]
        A.begin()
        extra = sp["build"]() or {}
        ob, meta = A.finish(name, sp["grounded"])
        rel = "assets/models/%s/%s.glb" % (sp["folder"], name)
        glb = os.path.join(ROOT, rel)
        A.export(ob, glb, glb[:-4] + ".blend")
        sx, sy, sz = meta["size"]
        entry = dict(kind=sp["kind"], folder=sp["folder"], file=rel, tris=meta["tris"], budget=sp["budget"],
                     sizeStuds=[sx, sz, sy], grounded=sp["grounded"], refs=sp["refs"])
        if "attach_origin" in extra:
            # Model pivot (bbox centre) relative to the UpperTorso centre, Blender -> Roblox: (x, y, z) -> (-x, z, y).
            ox, oy, oz = [meta["offset"][i] - extra["attach_origin"][i] for i in range(3)]
            entry["attachCFrame"] = [round(-ox, 3), round(oz, 3), round(oy, 3)]
        info[name] = entry
        print("BUILT %s tris=%d budget=%d sizeStuds=%s%s" % (name, meta["tris"], sp["budget"], entry["sizeStuds"],
                                                            " attach=%s" % entry.get("attachCFrame", "")))
    os.makedirs(OUT, exist_ok=True)
    jsonlock.update(info_path, lambda d: {**d, **info}, {})


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    names = list(REG) if (not argv or argv == ["all"]) else argv
    bad = [n for n in names if n not in REG]
    if bad:
        print("UNKNOWN", bad, "known:", list(REG))
        sys.exit(1)
    run(names)
