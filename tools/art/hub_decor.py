"""hub_decor (Day 5): ten small stud-blocky lobby decor props for the hub island. Headless Blender 4.3 only.

  "<blender.exe>" -b --factory-startup -P tools/art/hub_decor.py -- [Name ...] [views] [sheet]

No names = all ten. Writes assets/models/HubProps/<Name>.glb + .blend, merges assets/models/HubProps/hub_decor.json and
script-checks every GLB it wrote (object names and count, triangle cap, bbox inside the envelope, origin at the ground
centre of the footprint, outward normals per piece, no exactly coplanar overlapping faces, exact sizes where given).
"views" also renders qa/hub_props/<Name>_views.png (front, 3/4, 5-stud avatar, side, top, from the exported GLB) and
<Name>_34.png, and stitches qa/hub_props/sheet_decor.jpg from every 3/4 render present ("sheet" = stitch only).

Build: studlib Part primitives (blk / cyl / prism) in prop space, toned by face normal from the palette ramp (lit top,
base side, cool underside), StudUV v1 on broad faces exactly as studlib does for pets (studlib.face_uv, PITCH 0.42).
Octagon stud tops (oct_top) carry a centred square of whole studs in a flat border. Objects: <Name> (vertex colours),
<Name>Glow (white, Neon in game in the JSON glow_color), <Name>Tint (near-white 235..255, multiplied by a plot colour).
Contract: artlib docstring (front = Blender -Y, 1 m = 1 stud, Blender (x, y, z) -> Roblox (-x, z, y), COLOR_0
pre-encoded like voxlib.build). Origin = centre of the footprint on the ground (z = 0); every object sits at the origin.
Stacked pieces overlap by about 0.02 and never share a face plane (the coplanar check enforces it).
"""
import json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh, bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import studlib as S  # noqa: E402

# Day 5 (coordinator): full-size studs, one Roblox stud apart, like the station props beside them (hub_stations.py);
# the pets' 0.42 pitch made the lobby furniture's studs less than half the size of the shop's. face_uv reads the module
# global at call time, so studlib.py itself is unchanged.
S.PITCH = float(os.environ.get("HUB_DECOR_PITCH", "1.0"))

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "models", "HubProps")
QA = os.path.join(ROOT, "qa", "hub_props")
JSON = os.path.join(OUT, "hub_decor.json")
REG = {}
C8 = math.cos(math.pi / 8)

PAL = {"White": (250, 250, 255), "Stone": (232, 234, 242), "Gold": (255, 205, 70), "Blue": (70, 140, 255),
       "Shop": (120, 205, 255), "Teal": (110, 225, 235), "Leaf": (95, 205, 80), "Leaf2": (150, 228, 95),
       "Pink": (255, 125, 205), "Straw": (236, 204, 128), "Lamp": (255, 236, 150),
       "Tint": [(235, 235, 235), (238, 238, 240), (246, 246, 248), (255, 255, 255)]}


def prop(cap, env, glow=None, exact=None, centre_xy=True):
    """cap = triangle cap for all objects together; env = (X width, Z height, Y depth) envelope in studs"""
    def deco(fn):
        REG[fn.__name__] = dict(build=fn, cap=cap, env=env, glow=glow, exact=exact, centre_xy=centre_xy)
        return fn
    return deco


class Prop:
    def __init__(self, name):
        self.name = name
        self.pet = S.Pet(name, "prop", 1.0, PAL)

    def main(self):
        return self.pet.part(self.name)

    def glow(self, col):
        return self.pet.part(self.name + "Glow", kind="glow", glow=col)

    def tint(self):
        return self.pet.part(self.name + "Tint")


def oct_r(w):
    """octagon circumradius for a flat-to-flat width w (studlib.cyl default start: flats face +-X and +-Y)"""
    return w / 2 / C8


def octo(part, w, z0, z1, pal, x=0.0, y=0.0, w2=None, bottom=True, uvflat=True):
    part.cyl(oct_r(w), z1 - z0, at=(x, y, (z0 + z1) / 2), pal=pal, sides=8,
             r2=None if w2 is None else oct_r(w2), bottom=bottom, uvflat=uvflat)


def oct_top(part, w, z0, z1, pal, x=0.0, y=0.0, bottom=False):
    """octagon slab (flats on the axes) whose top is a centred square of whole StudUV studs inside a flat border: the
    square's corners sit on the diagonal edges, which are split there too (no T-junctions)"""
    h = w / 2
    t = h * math.tan(math.pi / 8)
    s = (h + t) / 2
    ring = [(h, -t), (h, t), (s, s), (t, h), (-t, h), (-s, s), (-h, t), (-h, -t), (-s, -s), (-t, -h), (t, -h), (s, -s)]
    hz = (z1 - z0) / 2
    bm = bmesh.new()
    top = {p: bm.verts.new((p[0], p[1], hz)) for p in ring}
    bot = [bm.verts.new((p[0], p[1], -hz)) for p in ring]
    sq = [(-s, -s), (s, -s), (s, s), (-s, s)]
    bm.faces.new([top[p] for p in sq])  # face 0: the studded square
    for a, b, c, d in (((-s, -s), (-t, -h), (t, -h), (s, -s)), ((s, -s), (h, -t), (h, t), (s, s)),
                       ((s, s), (t, h), (-t, h), (-s, s)), ((-s, s), (-h, t), (-h, -t), (-s, -s))):
        bm.faces.new([top[a], top[b], top[c], top[d]])
    n = len(ring)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[ring[j]], top[ring[i]]))
    if bottom:
        f = bm.faces.new(list(reversed(bot)))
        bmesh.ops.triangulate(bm, faces=[f], quad_method="BEAUTY", ngon_method="EAR_CLIP")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    f0 = len(part.faces)
    part._take(bm, pal, 0, False, S.T((x, y, (z0 + z1) / 2)), True)
    P = S.PITCH
    off = 0.0 if max(1, round(2 * s / P)) % 2 == 0 else 0.25
    part.uvs[f0] = [((part.verts[i].x - x) / (2 * P) + off, (part.verts[i].y - y) / (2 * P) + off)
                    for i in part.faces[f0]]


# ------------------------------------------------------------------------------------------------ props

@prop(300, (4.0, 2.5, 4.0), exact=(4.0, 2.5, 4.0))
def HubPedestal():
    """white marble octagon pedestal: stud plinth, stone step, gold band, marble drum, gold rim, studded top; a gold
    plate with a blue diamond gem on the front"""
    p = Prop("HubPedestal")
    m = p.main()
    octo(m, 4.0, 0.0, 0.34, "White", uvflat=False)
    octo(m, 3.7, 0.32, 0.58, "Stone", bottom=False)
    octo(m, 3.45, 0.56, 0.78, "Gold", bottom=False)
    octo(m, 3.1, 0.76, 1.96, "White", w2=3.0, bottom=False)
    octo(m, 3.65, 1.94, 2.18, "Gold", bottom=False)
    oct_top(m, 3.4, 2.16, 2.5, "White")
    m.blk((1.3, 0.16, 0.78), at=(0, -1.52 - 0.06, 1.34), pal="Gold", uvflat=True)
    m.blk((0.46, 0.16, 0.46), at=(0, -1.52 - 0.18, 1.34), rot=(0, 45, 0), pal="Blue", uvflat=True)
    return p


@prop(200, (3.6, 0.6, 3.6))
def PenNest():
    """Day 10, a pet's home in the pen: a low octagon straw rim, a pale inner step and a cushion; Tint = the cushion (the
    plot colour in game)"""
    p = Prop("PenNest")
    m, t = p.main(), p.tint()
    octo(m, 3.6, 0.0, 0.34, "Straw", uvflat=False)
    octo(m, 3.3, 0.32, 0.5, "Stone", bottom=False)
    octo(t, 2.7, 0.3, 0.56, "Tint", bottom=False)
    return p


@prop(2200, (44.0, 3.6, 44.0), centre_xy=False)
def PlotFence():
    """fence for a 44 x 44 plot, a 14 wide gate gap in the middle of the front (-Y): 15 bevelled white posts on stone plinths with stepped gold caps,
    a white base strip; Tint = two rails per run, a diamond ornament and two pickets per bay"""
    p = Prop("PlotFence")
    m, t = p.main(), p.tint()
    posts = [(x, 21.0) for x in (-21.0, -10.5, 0.0, 10.5, 21.0)] + \
            [(sx, y) for sx in (-21.0, 21.0) for y in (10.5, 0.0, -10.5, -21.0)] + [(-7.0, -21.0), (7.0, -21.0)]
    for x, y in posts:
        m.blk((1.6, 1.6, 0.5), at=(x, y, 0.25), pal="Stone")
        m.blk((1.2, 1.2, 2.6), at=(x, y, 0.45 + 1.3), pal="White", bev=0.12)
        m.blk((1.45, 1.45, 0.28), at=(x, y, 3.0 + 0.14), pal="Gold")
        m.blk((0.8, 0.8, 0.25), at=(x, y, 3.25 + 0.125), pal="Gold")
    m.blk((40.8, 0.9, 0.45), at=(0, 21.0, 0.125), pal="White")
    for sx in (-21.0, 21.0):
        m.blk((0.9, 41.7, 0.45), at=(sx, (20.4 - 21.3) / 2, 0.125), pal="White")
    for z in (1.2, 2.3):
        t.blk((42.0, 0.35, 0.45), at=(0, 21.0, z), pal="Tint")
        for sx in (-21.0, 21.0):
            t.blk((0.35, 41.75, 0.45), at=(sx, (20.75 - 21.0) / 2, z), pal="Tint")
    for sx in (-1, 1):  # the front, left and right of the gate
        m.blk((13.0, 0.9, 0.45), at=(sx * 13.9, -21.0, 0.135), pal="White")
        for z in (1.21, 2.31):
            t.blk((13.6, 0.35, 0.45), at=(sx * 13.8, -21.0, z), pal="Tint")
        t.blk((0.62, 0.3, 0.62), at=(sx * 14.0, -21.0, 1.75), rot=(0, 45, 0), pal="Tint", uvflat=True)
        for q in (-3.5, 3.5):
            t.blk((0.26, 0.26, 2.4), at=(sx * 14.0 + q, -21.0, 0.3 + 1.2), pal="Tint", uvflat=True)
    for i in range(4):  # bays: back run along X, side runs along Y
        c = -21.0 + 10.5 * (i + 0.5)
        t.blk((0.62, 0.3, 0.62), at=(c, 21.0, 1.75), rot=(0, 45, 0), pal="Tint", uvflat=True)
        for q in (-0.25, 0.25):
            t.blk((0.26, 0.26, 2.4), at=(c + q * 10.5, 21.0, 0.3 + 1.2), pal="Tint", uvflat=True)
        for sx in (-21.0, 21.0):
            t.blk((0.3, 0.62, 0.62), at=(sx, c, 1.75), rot=(45, 0, 0), pal="Tint", uvflat=True)
            for q in (-0.25, 0.25):
                t.blk((0.26, 0.26, 2.4), at=(sx, c + q * 10.5, 0.3 + 1.2), pal="Tint", uvflat=True)
    return p


@prop(600, (14.0, 10.5, 2.0))
def PlotBanner():
    """owner sign: two white octagon posts on stone feet with gold bands, a bevelled white board 12.2 x 4.0 centred at
    z 7 with a proud Tint face panel, gold trims, a stepped blue and gold roof and gold finials"""
    p = Prop("PlotBanner")
    m, t = p.main(), p.tint()
    for sx in (-6.3, 6.3):
        m.blk((1.4, 1.4, 0.55), at=(sx, 0, 0.225), pal="Stone")
        octo(m, 0.92, 0.45, 9.2, "White", x=sx, bottom=False)
        for z in (1.2, 4.2):
            octo(m, 1.12, z, z + 0.28, "Gold", x=sx)
        m.blk((0.9, 0.9, 0.3), at=(sx, 0, 9.45 + 0.15), pal="Gold")
        octo(m, 1.0, 9.7, 10.25, "Gold", x=sx, bottom=False)
        m.blk((0.44, 0.44, 0.2), at=(sx, 0, 10.2 + 0.1), pal="Gold", uvflat=True)
    m.blk((12.2, 0.6, 4.0), at=(0, 0, 7.0), pal="White", bev=0.14)
    t.blk((11.2, 0.2, 3.0), at=(0, -0.32, 7.0), pal="Tint", uvflat=True)
    m.blk((12.7, 0.8, 0.3), at=(0, 0, 4.98), pal="Gold")
    m.blk((13.2, 1.6, 0.4), at=(0, 0, 9.3), pal="Blue")
    m.blk((11.0, 1.2, 0.35), at=(0, 0, 9.48 + 0.175), pal="White")
    m.blk((7.0, 0.7, 0.3), at=(0, 0, 9.81 + 0.15), pal="Gold")
    return p


@prop(350, (2.2, 6.6, 2.2), glow=(255, 236, 150))
def LampPost():
    """studded white base, gold octagon plinth, slim white post with gold bands, gold tray, white cage pillars round a
    glowing lantern block, gold roof and point"""
    p = Prop("LampPost")
    m, g = p.main(), p.glow(PAL["Lamp"])
    m.blk((2.0, 2.0, 0.5), at=(0, 0, 0.15), pal="White", bev=0.08)
    octo(m, 1.3, 0.38, 0.72, "Gold", bottom=False)
    octo(m, 0.56, 0.7, 4.9, "White", bottom=False)
    for z in (2.0, 4.45):
        octo(m, 0.8, z, z + 0.22, "Gold")
    m.blk((1.45, 1.45, 0.25), at=(0, 0, 4.85 + 0.125), pal="Gold")
    for sx in (-0.6, 0.6):
        for sy in (-0.6, 0.6):
            m.blk((0.22, 0.22, 1.14), at=(sx, sy, 5.08 + 0.57), pal="White", uvflat=True)
    g.blk((1.0, 1.0, 1.1), at=(0, 0, 5.63), pal="Lamp")
    m.blk((1.55, 1.55, 0.25), at=(0, 0, 6.15 + 0.125), pal="Gold")
    m.spike((0, 0, 6.38), (0, 0, 6.5), 0.7, pal="Gold")
    return p


@prop(220, (2.6, 4.8, 2.6))
def RimPost():
    """chunky bevelled hub-blue post with a gold band on a two-step white / stone foot, gold cap slab and a faceted
    gold octagon point"""
    p = Prop("RimPost")
    m = p.main()
    m.blk((2.4, 2.4, 0.6), at=(0, 0, 0.2), pal="White", bev=0.1)
    m.blk((2.0, 2.0, 0.32), at=(0, 0, 0.48 + 0.16), pal="Stone")
    m.blk((1.5, 1.5, 3.04), at=(0, 0, 0.78 + 1.52), pal="Blue", bev=0.12)
    m.blk((1.7, 1.7, 0.26), at=(0, 0, 1.5), pal="Gold")
    m.blk((1.9, 1.9, 0.32), at=(0, 0, 3.78 + 0.16), pal="Gold")
    m.cyl(oct_r(1.75), 0.6, at=(0, 0, 4.08 + 0.3), pal="Gold", sides=8, r2=oct_r(0.6), bottom=False, uvflat=True)
    return p


@prop(300, (6.0, 2.8, 2.6))
def Hedge():
    """trimmed blocky hedge on a stone kerb: dark leaf body, light leaf top, three top clumps, pink and yellow flowers"""
    p = Prop("Hedge")
    m = p.main()
    m.blk((5.9, 2.5, 0.3), at=(0, 0, 0.05), pal="Stone")
    m.blk((5.6, 2.2, 1.4), at=(0, 0, 0.15 + 0.7), pal="Leaf", bev=0.15)
    m.blk((5.2, 1.95, 0.6), at=(0, 0, 1.5 + 0.3), pal="Leaf2", bev=0.15)
    clumps = ((-1.7, 1.4, 0.3), (0.15, 1.6, 0.4), (1.85, 1.2, 0.25))
    for x, w, h in clumps:
        m.blk((w, 1.3, h), at=(x, 0.05, 2.05 + h / 2), pal="Leaf2")
    for x, z, key in ((-2.2, 1.2, "Pink"), (-0.9, 0.7, "Gold"), (0.4, 1.35, "Pink"), (1.6, 0.8, "Gold"),
                      (2.5, 1.4, "Pink")):
        m.blk((0.36, 0.3, 0.36), at=(x, -1.1 - 0.06, z), pal=key, uvflat=True)
    for (x, w, h), key in zip(clumps, ("Pink", "Gold", "Pink")):
        m.blk((0.36, 0.36, 0.2), at=(x + w * 0.2, -0.2, 2.05 + h + 0.05), pal=key, uvflat=True)
    return p


@prop(420, (4.0, 3.2, 4.0))
def Planter():
    """white stud planter box on a gold plinth with a gold rim, leaf ground cover, leaf blocks and three blocky
    flowers (pink, yellow, blue petals in a plus with a gold centre)"""
    p = Prop("Planter")
    m = p.main()
    m.blk((3.9, 3.9, 0.4), at=(0, 0, 0.1), pal="Gold")
    m.blk((3.6, 3.6, 1.25), at=(0, 0, 0.27 + 0.625), pal="White", bev=0.1)
    m.blk((3.98, 3.98, 0.26), at=(0, 0, 1.46 + 0.13), pal="Gold")
    m.blk((3.3, 3.3, 0.3), at=(0, 0, 1.6 + 0.15), pal="Leaf")
    for x, y, s, a in ((-0.9, 0.8, 1.1, 30), (1.0, 0.9, 0.9, 15), (0.9, -1.0, 0.8, 40), (-1.0, -0.9, 0.7, 10)):
        m.blk((s, s, s * 0.8), at=(x, y, 1.85 + s * 0.4 - 0.05), rot=(0, 0, a), pal="Leaf2")
    for x, y, zt, key in ((-0.3, 0.2, 3.0, "Pink"), (0.95, 0.1, 2.75, "Lamp"), (-0.6, -1.05, 2.55, "Shop")):
        m.blk((0.22, 0.22, zt - 0.2 - 1.75), at=(x, y, (zt - 0.2 + 1.75) / 2), pal="Leaf", uvflat=True)
        m.blk((0.86, 0.3, 0.26), at=(x, y, zt - 0.2), pal=key, uvflat=True)
        m.blk((0.3, 0.86, 0.18), at=(x, y, zt - 0.21), pal=key, uvflat=True)
        m.blk((0.36, 0.36, 0.2), at=(x, y, zt - 0.04), pal="Gold", uvflat=True)
    return p


@prop(320, (6.0, 2.6, 2.4))
def Bench():
    """park bench: bevelled white side frames and back uprights, three blue seat slats and two back slats, gold caps"""
    p = Prop("Bench")
    m = p.main()
    for sx in (-2.6, 2.6):
        m.blk((0.5, 2.0, 1.15), at=(sx, 0, 0.525), pal="White", bev=0.08)
        m.blk((0.42, 0.36, 1.42), at=(sx, 0.8, 1.0 + 0.71), pal="White", uvflat=True)
        m.blk((0.7, 0.6, 0.15), at=(sx, 0.8, 2.4 + 0.075), pal="Gold", uvflat=True)
        m.blk((0.7, 0.6, 0.28), at=(sx, -0.72, 1.08 + 0.14), pal="Gold", uvflat=True)
    for y in (-0.72, -0.12, 0.42):
        m.blk((5.0, 0.5, 0.25), at=(0, y, 1.05 + 0.125), pal="Blue")
    for z in (1.6, 2.15):
        m.blk((5.0, 0.25, 0.45), at=(0, 0.85, z), pal="Blue")
    return p


@prop(260, (4.5, 13.0, 1.2), centre_xy=False)
def FlagPole():
    """white octagon pole on a gold stud base and white octagon step, gold collars, gold ball top; Tint = a
    swallow-tail pennant flying toward +X"""
    p = Prop("FlagPole")
    m, t = p.main(), p.tint()
    m.blk((1.2, 1.2, 0.45), at=(0, 0, 0.125), pal="Gold")
    octo(m, 0.8, 0.33, 0.7, "White", bottom=False)
    octo(m, 0.34, 0.68, 12.4, "White", bottom=False)
    for z in (9.9, 12.2):
        octo(m, 0.48, z, z + 0.18, "Gold")
    m.cyl(oct_r(0.62), 0.24, at=(0, 0, 12.36 + 0.12), pal="Gold", sides=8, r2=oct_r(0.74), bottom=True, uvflat=True)
    m.cyl(oct_r(0.74), 0.3, at=(0, 0, 12.6 + 0.15), pal="Gold", sides=8, r2=oct_r(0.34), bottom=False, uvflat=True)
    pts = [(0.1, 12.05), (3.85, 11.85), (2.95, 11.1), (3.85, 10.35), (0.1, 10.15)]
    t.prism(pts, 0.12, pal="Tint", axis="y", uvflat=True)
    return p


@prop(450, (5.0, 4.2, 4.5))
def Crates():
    """two stacked studded crates (white frame, blue and pink panel bands) and a teal barrel with gold hoops holding
    a bundle of feathers"""
    p = Prop("Crates")
    m = p.main()

    def crate(x, y, z0, s, rot, key):
        c = (x, y, z0 + s / 2)
        m.blk((s, s, s), at=c, rot=(0, 0, rot), pal="White", bev=0.12)
        k = s * 0.76
        m.blk((k, s + 0.08, k), at=c, rot=(0, 0, rot), pal=key)
        m.blk((s + 0.08, k, k - 0.08), at=c, rot=(0, 0, rot), pal=key)
    crate(-1.15, 0.6, -0.1, 2.4, 0, "Blue")
    crate(-1.05, 0.55, 2.26, 1.8, 18, "Pink")
    bx, by = 1.4, -0.75
    octo(m, 1.7, -0.1, 2.3, "Teal", x=bx, y=by, uvflat=False)
    for z in (0.35, 1.7):
        octo(m, 1.84, z, z + 0.24, "Gold", x=bx, y=by)
    octo(m, 1.5, 2.28, 2.42, "Gold", x=bx, y=by, bottom=False)
    quill = [(0, 0), (0.22, 0.5), (0.17, 1.45), (0, 1.75), (-0.17, 1.45), (-0.22, 0.5)]
    for dx, dy, tilt, yaw, key in ((0.0, 0.0, 6, 0, "White"), (0.3, 0.1, 22, -30, "Pink"),
                                   (-0.3, -0.05, 20, 20, "Teal"), (0.05, 0.3, 18, 80, "Lamp")):
        m.prism(quill, 0.1, at=(bx + dx, by + dy, 2.3), rot=(0, tilt, yaw), pal=key, axis="y", uvflat=True)
    return p


# ------------------------------------------------------------------------------------------------ build / export

def _mat():
    mat = bpy.data.materials.get("vc")
    if mat:
        return mat
    mat = bpy.data.materials.new("vc")
    mat.use_nodes = True
    nt = mat.node_tree
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    nt.links.new(vc.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    nt.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.5
    return mat


def islands(P):
    """face index lists of the connected pieces of a Part (each primitive has its own vertices)"""
    par = list(range(len(P.verts)))

    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    for f in P.faces:
        for i in f[1:]:
            par[find(i)] = find(f[0])
    out = {}
    for fi, f in enumerate(P.faces):
        out.setdefault(find(f[0]), []).append(fi)
    return list(out.values())


def bad_pieces(P):
    """pieces whose signed volume about their own centroid is not positive (faces pointing inward)"""
    bad = 0
    for isl in islands(P):
        vs = [P.verts[i] for fi in isl for i in P.faces[fi]]
        c = sum(vs, Vector()) / len(vs)
        vol = 0.0
        for fi in isl:
            q = [P.verts[i] - c for i in P.faces[fi]]
            for k in range(1, len(q) - 1):
                vol += q[0].dot(q[k].cross(q[k + 1])) / 6.0
        bad += vol <= 0
    return bad


def build(name):
    sp = REG[name]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    pr = sp["build"]()
    parts = [pr.pet.parts[n] for n in pr.pet.order if pr.pet.parts[n].faces]
    allv = [v for P in parts for v in P.verts]
    mn = Vector([min(v[a] for v in allv) for a in range(3)])
    mx = Vector([max(v[a] for v in allv) for a in range(3)])
    off = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, 0.0)) if sp["centre_xy"] else Vector()
    mat = _mat()
    obs, row = [], {"objects": [], "tris": 0, "tris_per_object": {}, "centres": {}, "stud": {}}
    bad = 0
    for P in parts:
        bad += bad_pieces(P)
        vs = [v - off for v in P.verts]
        me = bpy.data.meshes.new(P.name)
        me.from_pydata([tuple(v) for v in vs], [], P.faces)
        me.update()
        uvl = me.uv_layers.new(name="UVMap")
        for poly in me.polygons:
            poly.use_smooth = False
            for ci, li in enumerate(poly.loop_indices):
                uvl.data[li].uv = P.uvs[poly.index][ci]
        ca = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
        me.color_attributes.active_color = ca
        me.color_attributes.render_color_index = 0
        for poly in me.polygons:
            c = tuple(x / 255.0 for x in P.cols[poly.index]) + (1.0,)
            for li in poly.loop_indices:
                ca.data[li].color = c
        me.validate(clean_customdata=False)
        me.materials.append(mat)
        ob = bpy.data.objects.new(P.name, me)
        bpy.context.scene.collection.objects.link(ob)
        obs.append(ob)
        tris = sum(len(poly.vertices) - 2 for poly in me.polygons)
        a = Vector([min(v[k] for v in vs) for k in range(3)])
        b = Vector([max(v[k] for v in vs) for k in range(3)])
        row["objects"].append(P.name)
        row["tris"] += tris
        row["tris_per_object"][P.name] = tris
        row["centres"][P.name] = S.to_rbx((a + b) / 2)
        row["stud"][P.name] = any(tuple(uv) != S.ZERO for f in P.uvs for uv in f)
    mn, mx = mn - off, mx - off
    row["size"] = [round(mx.x - mn.x, 4), round(mx.z - mn.z, 4), round(mx.y - mn.y, 4)]
    row["bbox_min"] = [round(-mx.x, 4), round(mn.z, 4), round(mn.y, 4)]
    row["bbox_max"] = [round(-mn.x, 4), round(mx.z, 4), round(mx.y, 4)]
    row["glow_color"] = list(sp["glow"]) if any(n.endswith("Glow") for n in row["objects"]) else None
    row["origin"] = "centre of the footprint on the ground; Roblox front -Z"
    row["uv"] = "StudUV v1 (assets/textures/StudRelief.png) on objects with stud true"
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    kw = dict(filepath=os.path.join(OUT, name + ".glb"), export_format="GLB", use_selection=True, export_yup=True,
              export_apply=True, export_normals=True, export_texcoords=True, export_materials="EXPORT")
    try:
        bpy.ops.export_scene.gltf(export_vertex_color="ACTIVE", **kw)
    except TypeError:
        bpy.ops.export_scene.gltf(export_colors=True, **kw)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, name + ".blend"), compress=True)
    data = json.load(open(JSON, encoding="utf-8")) if os.path.exists(JSON) else {}
    data[name] = row
    data = {k: data[k] for k in [n for n in REG if n in data] + [n for n in data if n not in REG]}
    with open(JSON, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    print("BUILT %s tris %d %s size %s bad_pieces %d" % (name, row["tris"], row["tris_per_object"], row["size"], bad))
    return bad


# ------------------------------------------------------------------------------------------------ checks

def _load(name):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(OUT, name + ".glb"))
    return [o for o in bpy.data.objects if o not in before and o.type == "MESH"]


def _tri_overlap(a, b, shrink=0.01):
    """2D triangles (lists of 3 (u, v)) overlap with positive area (separating axis test on copies shrunk by `shrink`
    so shared edges and touching corners do not count)"""
    def sh(t):
        cx, cy = sum(p[0] for p in t) / 3, sum(p[1] for p in t) / 3
        out = []
        for x, y in t:
            dx, dy = x - cx, y - cy
            L = math.hypot(dx, dy)
            k = max(0.0, L - shrink) / L if L > 1e-9 else 0.0
            out.append((cx + dx * k, cy + dy * k))
        return out
    a, b = sh(a), sh(b)
    for t in (a, b):
        for i in range(3):
            x0, y0 = t[i]
            x1, y1 = t[(i + 1) % 3]
            nx, ny = y1 - y0, x0 - x1
            pa = [nx * x + ny * y for x, y in a]
            pb = [nx * x + ny * y for x, y in b]
            if max(pa) <= min(pb) + 1e-9 or max(pb) <= min(pa) + 1e-9:
                return False
    return True


def coplanar_overlaps(obs):
    """pairs of triangles (any objects) on the same plane (either facing) that overlap with positive area"""
    groups = {}
    for o in obs:
        M = o.matrix_world
        me = o.data
        me.calc_loop_triangles()
        for lt in me.loop_triangles:
            ps = [M @ me.vertices[i].co for i in lt.vertices]
            n = (ps[1] - ps[0]).cross(ps[2] - ps[0])
            if n.length < 1e-9:
                continue
            n.normalize()
            for k in range(3):  # canonical sign
                if abs(n[k]) > 1e-4:
                    if n[k] < 0:
                        n = -n
                    break
            d = n.dot(ps[0])
            key = (round(n.x, 3), round(n.y, 3), round(n.z, 3), round(d, 3))
            groups.setdefault(key, []).append((n, ps))
    hits, where = 0, []
    for key, tl in groups.items():
        if len(tl) < 2:
            continue
        n = tl[0][0]
        e1 = n.cross(Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))).normalized()
        e2 = n.cross(e1)
        t2 = [[(p.dot(e1), p.dot(e2)) for p in ps] for _, ps in tl]
        for i in range(len(t2)):
            for j in range(i + 1, len(t2)):
                if _tri_overlap(t2[i], t2[j]):
                    hits += 1
                    if len(where) < 6:
                        where.append([round(v, 2) for v in sum(tl[i][1], Vector()) / 3])
    return hits, where


def check(name):
    sp = REG[name]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obs = _load(name)
    bpy.context.view_layer.update()
    names = sorted(o.name for o in obs)
    allowed = {name, name + "Glow", name + "Tint"}
    tris = sum(len(p.vertices) - 2 for o in obs for p in o.data.polygons)
    pts = [o.matrix_world @ v.co for o in obs for v in o.data.vertices]
    mn = [min(p[a] for p in pts) for a in range(3)]
    mx = [max(p[a] for p in pts) for a in range(3)]
    size = (mx[0] - mn[0], mx[2] - mn[2], mx[1] - mn[1])
    env_ok = all(s <= e + 1e-3 for s, e in zip(size, sp["env"]))
    exact_ok = sp["exact"] is None or all(abs(s - e) <= 0.01 for s, e in zip(size, sp["exact"]))
    foot = [p for p in pts if p.z < mn[2] + 0.5]
    fc = [(min(p[a] for p in foot) + max(p[a] for p in foot)) / 2 for a in range(2)]
    origin_ok = -0.15 - 1e-4 <= mn[2] <= 0.02 and all(abs(c) <= 0.05 for c in fc)
    vol = {}
    for o in obs:
        M, v = o.matrix_world, 0.0
        for poly in o.data.polygons:
            vs = [M @ o.data.vertices[i].co for i in poly.vertices]
            for k in range(1, len(vs) - 1):
                v += vs[0].dot(vs[k].cross(vs[k + 1])) / 6.0
        vol[o.name] = round(v, 2)
    uv_ok = all(len(o.data.uv_layers) == 1 for o in obs)
    mats = {m.name for o in obs for m in o.data.materials}
    imgs = len(bpy.data.images)
    cop, where = coplanar_overlaps(obs)
    res = {"names": name in names and set(names) <= allowed, "count": len(obs) <= 3, "tris": tris <= sp["cap"],
           "envelope": env_ok, "exact": exact_ok, "origin": origin_ok, "normals": all(v > 0 for v in vol.values()),
           "coplanar": cop == 0, "uv_layer": uv_ok, "one_material_no_image": len(mats) == 1 and imgs == 0}
    ok = all(res.values())
    print("CHECK %s %s objects %s tris %d/%d size %s foot_centre %s minz %.3f vol %s coplanar %d %s failed %s" % (
        name, "PASS" if ok else "FAIL", names, tris, sp["cap"], [round(s, 3) for s in size],
        [round(c, 3) for c in fc], mn[2], vol, cop, where, [k for k, v in res.items() if not v]))
    return ok


# ------------------------------------------------------------------------------------------------ renders

PREVIEW_TINT = (255, 125, 205)  # a sample plot colour for the Tint objects in the QA renders


def tint_mat(attr, col):
    m = S.vc_mat(attr).copy()
    m.name = "tint"
    nt = m.node_tree
    gm = [n for n in nt.nodes if n.type == "GAMMA"][0]
    src = gm.inputs[0].links[0].from_socket
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MULTIPLY"
    mx.inputs[0].default_value = 1.0
    nt.links.new(src, mx.inputs[6])
    mx.inputs[7].default_value = tuple(c / 255 for c in col) + (1.0,)
    nt.links.new(mx.outputs[2], gm.inputs[0])
    return m


def _place(name, rot):
    obs = _load(name)
    root = bpy.data.objects.new("root", None)
    bpy.context.scene.collection.objects.link(root)
    glow = REG[name]["glow"]
    for o in obs:
        o.parent = root
        attr = o.data.color_attributes[0].name
        o.data.materials.clear()
        nm = o.name.split(".")[0]
        if nm.endswith("Glow"):
            o.data.materials.append(S.flat_mat(glow, 2.2, "glow"))
        elif nm.endswith("Tint"):
            o.data.materials.append(tint_mat(attr, PREVIEW_TINT))
        else:
            mt = S.vc_mat(attr)
            mt.use_backface_culling = True
            o.data.materials.append(mt)
    root.rotation_mode = "ZYX"
    root.rotation_euler = tuple(math.radians(a) for a in rot)
    return root, obs


def _ext(obs):
    bpy.context.view_layer.update()
    ps = [o.matrix_world @ v.co for o in obs for v in o.data.vertices]
    return min(p.x for p in ps), max(p.x for p in ps), min(p.z for p in ps), max(p.z for p in ps)


def views(name):
    """FRONT, 3/4 (yaw -38, tilted 20), 5-stud avatar, SIDE, TOP; then a lone 3/4 with the avatar for the sheet"""
    row = json.load(open(JSON, encoding="utf-8"))[name]
    for mode in ("views", "34"):
        S.new_scene()
        S.lights()
        rots = ((0, 0, 0), (20, 0, -38), (0, 0, -90), (90, 0, 0)) if mode == "views" else ((20, 0, -38),)
        labs = ("FRONT", "3/4", "SIDE", "TOP") if mode == "views" else (name,)
        copies = [_place(name, r) for r in rots]
        ext = [_ext(obs) for _, obs in copies]
        big = max(5.0, max(max(e[1] - e[0], e[3] - e[2]) for e in ext))
        gap, x, items = big * 0.12, 0.0, []
        zlo = min(e[2] for e in ext)
        for i, ((root, obs), e) in enumerate(zip(copies, ext)):
            root.location.x = x - e[0]
            items.append(S.text(labs[i], (x + (e[1] - e[0]) / 2, 0, zlo - big * 0.1), big * 0.045))
            x += e[1] - e[0] + gap
            if i == (1 if mode == "views" else 0):
                h = S.humanoid((x + 1.5, 0.0, zlo), 0)
                items += list(h.children)
                x += 3.0 + gap
        if mode == "views":
            title = "%s   %d tris   %s studs (Roblox x, y, z)   objects %s" % (
                name, row["tris"], " x ".join("%g" % v for v in row["size"]), ", ".join(row["objects"]))
            zhi = max(max(e[3] for e in ext), zlo + 5)
            items.append(S.text(title, (0, 0, zhi + big * 0.06), big * 0.05, align="LEFT"))
        bpy.context.view_layer.update()
        S.frame_camera([o for _, obs in copies for o in obs] + items, width_px=2000 if mode == "views" else 900,
                       pad=big * 0.06)
        bpy.context.scene.camera.data.clip_end = 2000
        bpy.context.scene.camera.location -= Vector(S.cam_axes()[0]) * 300
        os.makedirs(QA, exist_ok=True)
        S.render_to(os.path.join(QA, "%s_%s.png" % (name, mode)), sky=(mode == "views"))


def stitch():
    """qa/hub_props/sheet_decor.jpg: every <Name>_34.png, 5 per row, each centred in an equal tile"""
    import numpy as np
    ims = []
    for n in REG:
        path = os.path.join(QA, n + "_34.png")
        if os.path.exists(path):
            im = bpy.data.images.load(path)
            w, h = im.size
            a = np.empty(w * h * 4, np.float32)
            im.pixels.foreach_get(a)
            ims.append(a.reshape(h, w, 4))
            bpy.data.images.remove(im)
    if not ims:
        return
    tw, th = max(a.shape[1] for a in ims), max(a.shape[0] for a in ims)
    cols = 5
    rows = (len(ims) + cols - 1) // cols
    out = np.empty((rows * th, cols * tw, 4), np.float32)
    out[...] = 1.0
    for k, a in enumerate(ims):
        r, c = divmod(k, cols)
        h, w = a.shape[:2]
        y0 = (rows - 1 - r) * th + (th - h) // 2  # Blender rows run bottom to top
        x0 = c * tw + (tw - w) // 2
        out[y0:y0 + h, x0:x0 + w] = a
    o = bpy.data.images.new("sheet", out.shape[1], out.shape[0], alpha=False)
    o.pixels.foreach_set(out.ravel())
    o.filepath_raw = os.path.join(QA, "sheet_decor.jpg")
    o.file_format = "JPEG"
    o.save()


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    unknown = [a for a in args if a not in REG and a not in ("views", "sheet")]
    if unknown:
        raise SystemExit("unknown prop(s) %s; known: %s" % (unknown, list(REG)))
    names = [a for a in args if a in REG] or ([] if args == ["sheet"] else list(REG))
    results = {}
    for n in names:
        bad = build(n)
        ok = check(n)
        results[n] = "PASS" if ok and bad == 0 else "FAIL"
    if "views" in args:
        for n in names:
            views(n)
    if "views" in args or "sheet" in args:
        stitch()
    print("SUMMARY", results)
