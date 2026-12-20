"""hub_stations: five stud-blocky hero props for the hub island (lobby). Headless Blender 4.3 only.

  "<blender.exe>" -b --factory-startup -P tools/art/hub_stations.py -- [Name ...] [views]

No names = all five (HubWingShop, HubShrine, HubChest, PadPylon, StarStatue). Writes assets/models/HubProps/<Name>.glb
+ .blend, merges assets/models/HubProps/hub_stations.json and script-checks every GLB it wrote. "views" also renders
qa/hub_props/<Name>_views.png (front, 3/4, side, top of the exported GLB, a 5-stud avatar for scale) and
qa/hub_props/sheet_stations.jpg (every prop's 3/4 view at true scale on one sheet).

Build: studlib primitives (bevelled blocks, prisms, cylinders, spikes) in final studs, coloured by studlib.tone from a
palette ramp (lit top, base side, cooler back, dark underside) and given the StudUV v1 layer by studlib.face_uv at a
stud pitch of PITCH studs (pets use 0.42 design units at pet scale; props are 1:1 so the stud is one Roblox stud).
Contract: artlib docstring (front = Blender -Y, 1 m = 1 stud, Blender (x, y, z) -> Roblox (-x, z, y), COLOR_0
pre-encoded sRGB). Origin = the station point on the ground (z = 0 is the floor). Objects: <Name> (vertex colours,
StudUV) and <Name>Glow (white, flat UV, Neon in game in its JSON glow_color). Every object keeps its origin at the prop
origin; JSON centres = each object's own bbox centre in Roblox axes (the swap script places MeshParts there).

Join rule: pieces that meet are sunk into each other so no two faces are exactly coplanar and overlapping (the check
fails on any such pair; it is what z-fights in Roblox).
"""
import json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh, bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import studlib as S  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "models", "HubProps")
QA = os.path.join(ROOT, "qa", "hub_props")
PITCH = 1.0
S.PITCH = PITCH  # face_uv reads the module global at call time (library file left untouched)

PAL = {"white": (250, 250, 255), "stone": (232, 234, 242), "gold": (255, 205, 70), "hub": (70, 140, 255),
       "shop": (120, 205, 255), "arch": (160, 210, 245), "teal": (110, 225, 235), "holo": (80, 235, 255),
       "pink": (255, 125, 205), "tealD": (60, 180, 200), "goldD": (230, 160, 40), "wood": (240, 160, 80),
       "woodD": (200, 118, 58), "stoneD": (196, 202, 222), "navy": (60, 96, 200), "lilac": (190, 160, 255)}

# name: build fn, tri cap, envelope (x width, z height, y depth), declared bbox y-centre, glow colour, clear zones
REG = {}
# Day 19: other prop scripts reuse this file as a library (import hub_stations as H, register props with H.prop, call
# H.main(only=[...])); each sets H.JSON_NAME to its own file in assets/models/HubProps so two scripts never write one JSON
JSON_NAME = "hub_stations.json"


def prop(cap, env, ymid, glow, zones=(), sym=False, yfront=None, back=False, extra=(), human=None, names=None):
    """yfront: the origin is the station point, checked as the bbox front edge (y) instead of the bbox y-centre;
    back: the views sheet adds a back three-quarter view; extra: suffixes of more objects than <Name> and <Name>Glow
    (each its own MeshPart in game, so the client can move or recolour it: M(name, extra) makes them, p.x[suffix]);
    human: where the 5-stud avatar stands in the views (prop space); names: the exact object names, for a prop whose
    objects keep another prop's names (the Workshop keeps the TrainTower rig names)"""
    def deco(fn):
        REG[fn.__name__] = dict(build=fn, cap=cap, env=env, ymid=ymid, glow=glow, zones=zones, sym=sym,
                                yfront=yfront, back=back, extra=tuple(extra), human=human, names=names)
        return fn
    return deco


class M:
    """one prop: a studlib Pet used only as a primitive builder (no scaling); main + glow parts"""
    def __init__(self, name, extra=()):
        self.pet = S.Pet(name, "prop", 1.0, PAL)
        self.m = self.pet.part(name)
        self.g = self.pet.part(name + "Glow", kind="glow")
        # more objects, by suffix: one that ends in Glow is a glow piece (white, flat UV, Neon in game)
        self.x = {s: self.pet.part(name + s, kind="glow" if s.endswith("Glow") else "part") for s in extra}

    def B(self, lo, hi, pal, bev=0.1, part=None, **kw):
        """bevelled box from two corners"""
        lo, hi = Vector(lo), Vector(hi)
        return (part or self.m).blk(tuple(hi - lo), tuple((lo + hi) / 2), pal=pal, bev=bev, **kw)

    def G(self, lo, hi, **kw):
        return self.B(lo, hi, "white", bev=0.0, part=self.g, **kw)

    def sides(self):
        return self.pet.sides()


# ------------------------------------------------------------------------------------------------ shared pieces

def platform(p):
    """stepped stud platform x -13..13, y -3.5..9.5, top z 0.5, a front step to y -4.5"""
    p.B((-13, -3.5, -0.1), (13, 9.5, 0.28), "gold", bev=0.12)
    p.B((-12.6, -3.15, 0.2), (12.6, 9.15, 0.5), "white", bev=0.1)
    p.B((-6, -4.5, -0.08), (6, -3.3, 0.24), "white", bev=0.08)
    p.B((-6.3, -4.2, -0.06), (6.3, -3.25, 0.12), "gold", bev=0.0, uvflat=True)


def feather_fan(p, root, n, L0, dL, a0, da, w=0.75, t=0.6, keys=("gold", "white"), y=0.0, part=None):
    """spread blocky wing on the +x side of the current frame: n feather blocks from `root`, the top one
    (angle a0 degrees up) longest; colours keys[0] for the top feather, keys[1] for the rest"""
    for i in range(n):
        L, a = L0 - dL * i, math.radians(a0 - da * i)
        d = Vector((math.cos(a), 0, math.sin(a)))
        c = Vector(root) + d * (L / 2) + Vector((0, y + 0.05 * i, 0))  # staggered: no shared face planes
        (part or p.m).blk((L, t, w), tuple(c), rot=(0, -math.degrees(a), 0), pal=keys[0] if i == 0 else keys[1],
                          bev=0.1 if min(L, t, w) >= 0.3 else 0.0)


def gem(part, at, r, depth, sides=6, rot=(90, 0, 0)):
    part.cyl(r, depth, at=at, rot=rot, pal="white", sides=sides, start=90)


# ------------------------------------------------------------------------------------------------ 1. wing shop

def ell(a, b, t):
    return Vector((a * math.cos(t), 0, b * math.sin(t)))


def arch(p, zc, a, b, thick, depth, n, pal, dy=0.0, bev=0.12):
    """segmented elliptical arch over the opening: n straight blocks on the mid ellipse (a, b) + thick / 2"""
    am, bm = a + thick / 2, b + thick / 2
    for i in range(n):
        t0, t1 = math.pi * i / n, math.pi * (i + 1) / n
        p0, p1 = ell(am, bm, t0), ell(am, bm, t1)
        d = p1 - p0
        c = (p0 + p1) / 2 + Vector((0, dy, zc))
        ang = math.degrees(math.atan2(-d.z, d.x))
        p.m.blk((d.length * 1.12, depth + 0.06 * (i % 2), thick), tuple(c), rot=(0, ang, 0), pal=pal, bev=bev)


def bundle(p, x, y, z, cols=("white", "pink", "shop")):
    """feather bundle: a little gold cup with three feather spikes fanning up"""
    p.m.cyl(0.42, 0.45, at=(x, y, z + 0.2), pal="goldD", sides=6, r2=0.5)
    for k, (dx, c) in enumerate(zip((-0.35, 0.0, 0.35), cols)):
        p.m.spike((x + dx * 0.3, y, z + 0.35), (x + dx * 1.6, y - 0.15, z + 1.55 + 0.2 * (k == 1)), 0.32, 0.18,
                  pal=c, sides=4)


@prop(5000, (26, 22, 14.5), 2.5, (80, 235, 255), zones=[((-6, -3.5, 0.56), (6, 3, 9))], yfront=-4.5, back=True)
def HubWingShop():
    p = M("HubWingShop")
    platform(p)
    p.B((-2.2, -4.3, 0.36), (2.2, 6.0, 0.54), "pink", bev=0.06)  # carpet runner, 0.04 proud of the platform
    p.B((-2.6, -4.35, 0.3), (2.6, 6.2, 0.47), "gold", bev=0.0, uvflat=True)
    for s in p.sides():
        x = 9.5
        p.B((x - 1.9, -1.9, 0.4), (x + 1.9, 1.9, 1.95), "gold", bev=0.15)
        p.B((x - 2.1, -2.1, 0.3), (x + 2.1, 2.1, 0.72), "goldD", bev=0.1)
        p.B((x - 1.5, -1.6, 1.9), (x + 1.5, 1.6, 11.1), "arch", bev=0.15)
        p.B((x - 0.55, -1.72, 3.0), (x + 0.55, -1.45, 9.6), "gold", bev=0.0, uvflat=True)  # front inlay
        p.B((x - 1.72, -0.55, 3.0), (x - 1.45, 0.55, 9.6), "gold", bev=0.0, uvflat=True)  # inner inlay
        p.B((x - 1.9, -1.9, 10.9), (x + 1.9, 1.9, 11.65), "gold", bev=0.12)
        p.B((x - 1.7, -1.7, 11.55), (x + 1.7, 1.7, 12.2), "goldD", bev=0.1)
        # lantern on the pillar's outer face
        p.B((x + 1.45, -0.15, 8.75), (x + 2.75, 0.15, 9.05), "gold", bev=0.0)
        p.B((x + 2.35, -0.5, 8.35), (x + 3.15, 0.3, 8.6), "gold", bev=0.0)
        p.G((x + 2.43, -0.42, 7.35), (x + 3.07, 0.22, 8.4))
        p.B((x + 2.35, -0.5, 7.15), (x + 3.15, 0.3, 7.4), "gold", bev=0.0)
        # bunting cord to the centre and its flags
        c0, c1 = Vector((x - 1.2, -1.6, 10.55)), Vector((0.2, -1.6, 9.95))
        d = c1 - c0
        p.m.blk((d.length + 0.1, 0.14, 0.14), tuple((c0 + c1) / 2), rot=(0, math.degrees(math.atan2(-d.z, d.x)), 0),
                pal="goldD")
        for k, fx in enumerate((7.2, 5.6, 4.0, 2.4, 0.8)):
            fz = c0.z + d.z * (fx - c0.x) / d.x
            p.m.prism([(-0.45, 0.0), (0.45, 0.0), (0.0, -0.85)], 0.12, at=(fx, -1.6, fz - 0.02),
                      pal=("pink", "gold", "shop")[k % 3])
        # crate stack and feather basket at the side front
        p.B((10.4, -3.0, 0.42), (12.4, -1.0, 2.4), "wood", bev=0.12)
        p.B((10.3, -3.1, 1.2), (12.5, -0.9, 1.55), "gold", bev=0.0, uvflat=True)
        p.B((10.8, -2.6, 2.35), (12.1, -1.3, 3.55), "woodD", bev=0.1)
        p.m.cyl(0.85, 1.0, at=(11.6, 3.2, 0.9), pal="pink", sides=8, r2=1.0, bev=0.06)
        p.m.cyl(1.02, 0.18, at=(11.6, 3.2, 1.38), pal="gold", sides=8)
        bundle(p, 11.6, 3.2, 1.2, ("white", "shop", "white"))
        # awning support post
        p.B((12.0, 1.75, 0.4), (12.48, 2.25, 10.4), "gold", bev=0.0)
    p.B((-0.3, -1.75, 9.7), (0.3, -1.45, 10.2), "gold", bev=0.0)  # bunting centre knot
    arch(p, 12.0, 8.0, 4.2, 2.2, 3.0, 7, "arch")
    arch(p, 12.0, 7.25, 3.5, 0.75, 3.3, 7, "gold", bev=0.0)
    p.B((-1.6, -1.9, 16.3), (1.6, 1.9, 19.3), "gold", bev=0.18)  # keystone
    p.B((-1.25, -2.0, 16.8), (1.25, -1.8, 18.8), "goldD", bev=0.0, uvflat=True)
    # crest: gem in a gold ring between two spread wings
    p.m.cyl(1.25, 0.7, at=(0, -0.2, 20.15), rot=(90, 0, 0), pal="gold", sides=8, start=90)
    gem(p.g, (0, -0.25, 20.15), 0.85, 1.0)
    for s in p.sides():
        feather_fan(p, (1.0, 0, 19.0), 4, 5.0, 0.85, 26, 15, w=0.8, t=0.7)
    # awning: alternating ribbed stripes sloping up to the back wall, scalloped valance
    ang = math.degrees(math.atan2(2.0, 7.7))
    n, W = 9, 25.4 / 9
    for i in range(n):
        xc = -12.7 + W * (i + 0.5)
        blue = i % 2 == 0
        p.m.blk((W + (0.1 if blue else 0.0), 8.05 if blue else 7.95, 0.45 if blue else 0.33), (xc, 5.5, 11.3),
                rot=(ang, 0, 0), pal="shop" if blue else "white", bev=0.08 if blue else 0.0)
        p.m.blk((W - 0.3, 0.22, 0.75), (xc, 1.65, 9.95), pal="shop" if blue else "white", bev=0.0)
        p.m.prism([(-W / 2 + 0.15, 0.0), (W / 2 - 0.15, 0.0), (0.0, -0.55)], 0.18, at=(xc, 1.65, 9.6),
                  pal="shop" if blue else "white")
    p.B((-12.8, 1.4, 10.2), (12.8, 1.9, 10.5), "gold", bev=0.0, uvflat=True)
    # back wall, cornice, shelves, feather bundles and wing emblems
    p.B((-12.2, 7.6, 0.4), (12.2, 9.3, 11.9), "white", bev=0.15)
    p.B((-12.35, 7.45, 0.3), (12.35, 9.4, 1.4), "hub", bev=0.1)
    p.B((-12.4, 7.35, 11.7), (12.4, 9.45, 12.4), "gold", bev=0.1)
    for z in (3.6, 6.6):
        p.B((-11.4, 6.75, z), (11.4, 7.7, z + 0.35), "goldD", bev=0.0)
        for k, x in enumerate((-10.2, -8.2, -6.2, 6.2, 8.2, 10.2)):
            bundle(p, x, 7.2, z + 0.3, (("white", "pink", "shop"), ("shop", "white", "pink"))[k % 2])
    for x in (-7.5, 0.0, 7.5):
        p.m.cyl(0.55, 0.4, at=(x, 7.45, 9.0), rot=(90, 0, 0), pal="gold", sides=8, start=90)
        for s in (1, -1):
            pts = [(0.4, -0.3), (2.3, 0.2), (2.1, 0.8), (1.4, 0.75), (0.5, 0.45)]
            p.m.prism([(x + s * u, v) for u, v in (pts if s > 0 else reversed(pts))], 0.28, at=(0, 7.5, 9.0),
                      pal="white" if x else "pink")
    # outside of the back wall (faces the plots behind the shop; wall back face y 9.3, relief at most 0.5 proud)
    p.B((-12.3, 9.2, 0.35), (12.3, 9.62, 1.5), "hub", bev=0.08)  # base band carried round
    p.B((-12.3, 9.25, 11.6), (12.3, 9.68, 12.35), "gold", bev=0.08)  # cornice carried round
    for s in p.sides():
        p.B((10.5, 9.2, 1.45), (12.1, 9.72, 11.55), "arch", bev=0.1)  # corner pilaster
        p.B((10.35, 9.22, 1.42), (12.25, 9.76, 2.05), "gold", bev=0.0)
        p.B((10.3, 9.24, 10.85), (12.3, 9.78, 11.65), "gold", bev=0.08)
        # wall sconce lantern
        p.B((8.05, 9.2, 9.02), (8.35, 9.78, 9.25), "gold", bev=0.0)
        p.B((7.85, 9.22, 8.7), (8.55, 9.8, 9.0), "gold", bev=0.0)
        p.G((7.92, 9.25, 7.75), (8.48, 9.74, 8.75))
        p.B((7.85, 9.22, 7.5), (8.55, 9.8, 7.8), "gold", bev=0.0)
        # spread wing of the emblem: gold and hub-blue feathers fanning from the medallion
        feather_fan(p, (1.4, 0, 6.6), 4, 5.3, 0.7, 40, 22, w=0.95, t=0.36, y=9.385, keys=("gold", "hub"))
    p.m.cyl(1.9, 0.42, at=(0, 9.4, 6.6), rot=(90, 0, 0), pal="gold", sides=8, start=90, bev=0.06)
    p.m.cyl(1.15, 0.5, at=(0, 9.45, 6.6), rot=(90, 0, 0), pal="hub", sides=8, start=90)
    p.m.prism([(-1.3, 0.0), (1.3, 0.0), (0.0, -1.75)], 0.38, at=(0, 9.39, 4.95), pal="gold")
    # display plinths (flat empty tops at z 2.3: the game floats wings above them)
    for x in (-5.5, 0.0, 5.5):
        p.m.cyl(1.7, 0.45, at=(x, 5.5, 0.6), pal="gold", sides=8)
        p.m.cyl(1.35, 1.25, at=(x, 5.5, 1.35), pal="white", sides=8)
        p.m.cyl(1.55, 0.18, at=(x, 5.5, 1.62), pal="gold", sides=8)
        p.m.cyl(1.5, 0.6, at=(x, 5.5, 2.0), pal="shop", sides=8, bev=0.06)
    return p


# ------------------------------------------------------------------------------------------------ 2. shrine

@prop(5000, (26, 17.5, 14), 2.5, (80, 235, 255), zones=[((-6, -3.5, 1.21), (6, 7, 11.5))])
def HubShrine():
    p = M("HubShrine")
    platform(p)
    for s in p.sides():
        for y in (0.0, 7.0):
            x = 9.5
            p.B((x - 1.9, y - 1.9, 0.35), (x + 1.9, y + 1.9, 1.85), "gold", bev=0.15)
            p.B((x - 1.2, y - 1.2, 1.8), (x + 1.2, y + 1.2, 11.5), "stoneD", bev=0.0, uvflat=True)
            for cx in (-1, 1):
                for cy in (-1, 1):
                    p.B((x + cx * 0.62 - 0.44, y + cy * 0.62 - 0.44, 1.75),
                        (x + cx * 0.62 + 0.44, y + cy * 0.62 + 0.44, 11.45), "white", bev=0.08, uvflat=True)
            p.B((x - 1.6, y - 1.6, 1.72), (x + 1.6, y + 1.6, 2.35), "white", bev=0.08)
            p.B((x - 1.9, y - 1.9, 11.3), (x + 1.9, y + 1.9, 12.25), "gold", bev=0.12)
            p.B((x - 1.62, y - 1.62, 6.3), (x + 1.62, y + 1.62, 6.85), "gold", bev=0.0)  # mid band
    # roof: gold trim, white fascia, stepped teal tile tiers, gold ridge, white tier, gold socket (top 17.2)
    yc = 3.5
    p.B((-12.6, yc - 5.6, 11.95), (12.6, yc + 5.6, 12.3), "gold", bev=0.0)
    p.B((-12.85, yc - 5.85, 12.2), (12.85, yc + 5.85, 13.1), "white", bev=0.12)
    for k, (hx, hy, z0) in enumerate(((12.5, 5.55, 13.0), (11.3, 4.85, 13.6), (10.0, 4.15, 14.2), (8.5, 3.45, 14.8))):
        p.B((-hx, yc - hy, z0), (hx, yc + hy, z0 + 0.7), "teal" if k % 2 == 0 else "tealD", bev=0.1)
    p.B((-7.0, yc - 2.95, 15.4), (7.0, yc + 2.95, 15.8), "gold", bev=0.08)
    p.B((-6.1, yc - 2.55, 15.7), (6.1, yc + 2.55, 16.5), "white", bev=0.12)
    p.B((-2.1, yc - 2.1, 16.4), (2.1, yc + 2.1, 17.2), "gold", bev=0.1)
    for s in p.sides():
        for y in (yc - 5.0, yc + 5.0):
            p.m.spike((12.0, y, 13.6), (12.9, y + (0.5 if y > yc else -0.5), 15.4), 0.7, 0.7, pal="gold")
        p.m.spike((6.6, yc - 2.2, 16.4), (7.2, yc - 2.7, 17.4), 0.45, 0.45, pal="gold")
        p.m.spike((6.6, yc + 2.2, 16.4), (7.2, yc + 2.7, 17.4), 0.45, 0.45, pal="gold")
    # frieze under the front and back fascia: alternating gold and teal dentils
    for k in range(13):
        x = -11.4 + 1.9 * k
        for y in (yc - 5.7, yc + 5.7):
            p.B((x - 0.45, y - 0.25, 11.6), (x + 0.45, y + 0.25, 12.1), "gold" if k % 2 == 0 else "teal", bev=0.0)
    # training dais with the rune ring
    p.m.cyl(3.75, 0.4, at=(0, yc, 0.5), pal="gold", sides=16)
    p.m.cyl(3.5, 0.35, at=(0, yc, 0.775), pal="stone", sides=16)
    p.m.cyl(2.2, 0.1, at=(0, yc, 0.95), pal="teal", sides=16)
    for k in range(8):
        p.g.ring(2.5, 3.15, 0.12, at=(0, yc, 0.94), a0=45 * k + 6, arc=33, sides=3, pal="white")
    p.g.cyl(0.6, 0.12, at=(0, yc, 1.0), pal="white", sides=4)
    for s in p.sides():
        # glyph tablets on the sides, between the pillars, facing front
        x = 11.4
        p.B((x - 1.4, 2.6, 0.35), (x + 1.4, 4.4, 0.95), "gold", bev=0.1)
        p.B((x - 1.1, 3.1, 0.9), (x + 1.1, 3.9, 4.9), "stone", bev=0.12)
        p.B((x - 0.75, 3.15, 4.85), (x + 0.75, 3.85, 5.5), "stone", bev=0.1)
        p.B((x - 1.2, 3.0, 4.6), (x + 1.2, 4.0, 4.95), "gold", bev=0.0)
        for gx, gz, gw, gh in ((-0.45, 3.7, 0.35, 0.7), (0.3, 3.9, 0.55, 0.3), (0.1, 2.6, 0.3, 0.75),
                               (-0.35, 1.8, 0.6, 0.3), (0.45, 1.6, 0.3, 0.3)):
            p.G((x + gx - gw / 2, 3.02, gz - gh / 2), (x + gx + gw / 2, 3.2, gz + gh / 2))
        # braziers at the front corners of the walk-in zone
        bx, by = 7.4, -2.75
        p.B((bx - 0.7, by - 0.7, 0.35), (bx + 0.7, by + 0.7, 1.9), "stone", bev=0.1)
        p.B((bx - 0.82, by - 0.82, 0.3), (bx + 0.82, by + 0.82, 0.7), "gold", bev=0.08)
        p.m.cyl(0.8, 0.85, at=(bx, by, 2.25), pal="gold", sides=8, r2=1.3, bev=0.05)
        p.g.blk((1.35, 1.35, 0.8), (bx, by, 2.85), rot=(0, 0, 45), pal="white")
        p.g.blk((0.95, 0.95, 0.8), (bx, by, 3.5), pal="white")
        p.g.blk((0.55, 0.55, 0.7), (bx, by, 4.1), rot=(0, 0, 45), pal="white")
    # banners hung between the back pillars
    p.B((-8.2, 7.35, 11.55), (8.2, 7.65, 11.85), "gold", bev=0.0)
    for k, x in enumerate((-4.5, 0.0, 4.5)):
        key = "teal" if k != 1 else "pink"
        p.B((x - 1.1, 7.4, 7.6), (x + 1.1, 7.62, 11.6), key, bev=0.0)
        p.m.prism([(-1.1, 0.0), (1.1, 0.0), (0.0, -1.0)], 0.18, at=(x, 7.51, 7.62), pal=key)
        p.B((x - 1.25, 7.38, 11.2), (x + 1.25, 7.66, 11.5), "gold", bev=0.0)
        p.m.cyl(0.42, 0.28, at=(x, 7.36, 9.6), rot=(90, 0, 0), pal="white", sides=8, start=90)
    return p


# ------------------------------------------------------------------------------------------------ 3. daily chest

@prop(2500, (10, 7.5, 10), 0.0, (255, 214, 110))
def HubChest():
    p = M("HubChest")
    oct_ = 1 / math.cos(math.pi / 8)  # across-flats -> circumradius
    p.m.cyl(5.0 * oct_, 0.3, at=(0, 0, 0.05), pal="gold", sides=8)
    p.m.cyl(4.8 * oct_, 0.42, at=(0, 0, 0.36), pal="white", sides=8, bev=0.06)
    p.m.cyl(3.95 * oct_, 0.2, at=(0, 0, 0.6), pal="gold", sides=8)
    p.m.cyl(3.75 * oct_, 0.36, at=(0, 0, 0.82), pal="white", sides=8, bev=0.06)
    # body
    p.B((-3.3, -2.3, 0.95), (3.3, 2.3, 4.0), "shop", bev=0.12)
    p.B((-3.45, -2.45, 0.9), (3.45, 2.45, 1.35), "gold", bev=0.08)
    for s in p.sides():
        p.B((1.3, -2.45, 1.3), (2.1, 2.45, 4.05), "gold", bev=0.08)
        for y in (-2.3, 2.3):
            p.B((3.0, y - 0.38, 0.97), (3.6, y + 0.38, 4.1), "gold", bev=0.08)
        for z in (1.9, 3.3):
            p.m.cyl(0.14, 0.12, at=(1.7, -2.5, z), rot=(90, 0, 0), pal="goldD", sides=6)
    # glowing seam inside the open lid
    p.G((-2.95, -2.05, 3.9), (2.95, 2.05, 4.4))
    # lid, opened 10 degrees about the back hinge
    with p.pet.at((0, 2.35, 4.05), (-10, 0, 0)):
        p.B((-3.4, -4.75, 0.0), (3.4, 0.05, 0.95), "hub", bev=0.1)  # stepped barrel lid
        p.B((-3.25, -4.3, 0.9), (3.25, -0.4, 1.55), "hub", bev=0.12)
        p.B((-3.1, -3.65, 1.5), (3.1, -1.05, 2.0), "hub", bev=0.1)
        p.B((-3.5, -4.85, -0.05), (3.5, 0.15, 0.35), "gold", bev=0.06)
        for s in p.sides():
            p.B((1.25, -4.9, -0.08), (2.15, 0.2, 1.05), "gold", bev=0.06)
            p.B((1.25, -4.4, 0.98), (2.15, -0.3, 1.65), "gold", bev=0.06)
            p.B((1.25, -3.75, 1.58), (2.15, -0.95, 2.1), "gold", bev=0.06)
            p.B((3.2, -4.9, -0.08), (3.65, 0.2, 1.1), "gold", bev=0.0)
            p.B((3.15, -4.4, 0.98), (3.4, -0.3, 1.45), "gold", bev=0.0)
        p.B((-0.7, -4.95, -0.4), (0.7, -4.6, 0.6), "gold", bev=0.0)
    # gem lock
    p.B((-0.75, -2.55, 2.55), (0.75, -2.2, 3.95), "gold", bev=0.1)
    gem(p.g, (0, -2.65, 3.25), 0.45, 0.3)
    # corner posts with gem tops
    for s in p.sides():
        for y in (-3.25, 3.25):
            p.B((3.25 - 0.35, y - 0.35, 0.45), (3.25 + 0.35, y + 0.35, 1.85), "stone", bev=0.08)
            p.B((3.25 - 0.45, y - 0.45, 1.75), (3.25 + 0.45, y + 0.45, 2.05), "gold", bev=0.0)
            p.g.blk((0.5, 0.5, 0.5), (3.25, y, 2.38), rot=(45, 35.26, 0), pal="white")
    # coins and stars on the steps
    for x, y, z in ((-3.4, -4.1, 0.58), (-2.9, -4.4, 0.57), (2.6, -4.3, 0.58), (-4.3, -1.0, 0.58), (4.2, 1.6, 0.58)):
        p.m.cyl(0.38, 0.1, at=(x, y, z), pal="gold", sides=8)
    p.m.cyl(0.38, 0.1, at=(-3.15, -4.2, 0.68), rot=(12, 0, 0), pal="gold", sides=8)
    for x, y in ((3.5, -3.9), (-4.0, 2.3)):
        p.m.prism(S.star_pts(5, 0.55, 0.24), 0.14, at=(x, y, 0.6), pal="gold", axis="z")
    return p


# ------------------------------------------------------------------------------------------------ 4. pad pylon

def scaled(pts, k, about):
    return [(about[0] + (u - about[0]) * k, about[1] + (v - about[1]) * k) for u, v in pts]


@prop(900, (6, 17, 8), 0.0, (80, 235, 255), sym=True)
def PadPylon():
    p = M("PadPylon")
    p.B((-2, -2, 0.1), (2, 2, 1.6), "gold", bev=0.15)
    p.B((-2.2, -2.2, 0.0), (2.2, 2.2, 0.45), "goldD", bev=0.1)
    p.B((-0.95, -2.6, 1.45), (0.95, 2.6, 2.05), "goldD", bev=0.1)
    blade = [(3.1, 1.5), (3.1, 14.9), (2.4, 16.5), (1.2, 15.2), (-0.6, 12.4), (-2.3, 9.0), (-3.5, 5.6), (-3.4, 2.8),
             (-2.2, 1.5)]
    p.m.prism(blade, 1.2, at=(0, 0, 0), pal="white", axis="x", uvflat=True)
    for k, key, d, x in ((0.74, "hub", 0.3, 0.68), (0.48, "shop", 0.24, 0.92)):
        for s in (1, -1):
            p.m.prism(scaled(blade, k, (1.6, 5.2)), d, at=(s * x, 0, 0), pal=key, axis="x")
    glow = [(2.95, 1.75), (3.6, 1.75), (3.6, 15.0), (2.4, 16.95), (2.95, 14.95)]
    p.g.prism(glow, 1.4, at=(0, 0, 0), pal="white", axis="x")
    p.G((-0.6, -2.1, 0.55), (0.6, -1.92, 1.15))
    p.G((-0.6, 1.92, 0.55), (0.6, 2.1, 1.15))
    return p


# ------------------------------------------------------------------------------------------------ 5. star statue

@prop(1200, (6, 11, 6), 0.0, (255, 220, 110))
def StarStatue():
    p = M("StarStatue")
    p.B((-2.2, -2.2, -0.05), (2.2, 2.2, 0.45), "gold", bev=0.1)
    p.B((-1.9, -1.9, 0.4), (1.9, 1.9, 2.6), "stone", bev=0.12)
    p.B((-2.15, -2.15, 2.55), (2.15, 2.15, 3.0), "gold", bev=0.1)
    p.B((-1.0, -2.08, 0.95), (1.0, -1.8, 2.15), "gold", bev=0.0)
    p.B((-0.8, -2.15, 1.1), (0.8, -1.95, 2.0), "hub", bev=0.0, uvflat=True)
    p.B((-0.35, -2.22, 1.3), (0.35, -2.1, 1.8), "shop", bev=0.0)
    p.B((-0.7, -0.7, 2.95), (0.7, 0.7, 3.35), "goldD", bev=0.08)
    p.B((-0.45, -0.45, 3.3), (0.45, 0.45, 5.4), "gold", bev=0.08)
    p.m.prism(S.star_pts(5, 2.7, 1.2), 1.1, at=(0, 0, 6.9), pal="gold", axis="y")
    p.g.prism(S.star_pts(5, 1.25, 0.55), 1.4, at=(0, 0, 6.9), pal="white", axis="y")
    for s in p.sides():
        feather_fan(p, (1.5, 0, 7.3), 4, 1.7, 0.25, 45, 20, w=0.8, t=0.4, y=0.82, keys=("white", "white"))
    return p


# ------------------------------------------------------------------------------------------------ export

def material():
    mat = bpy.data.materials.new("vc")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    nt.links.new(vc.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.5
    return mat


def to_rbx(v):
    return [round(-v[0], 4), round(v[2], 4), round(v[1], 4)]


def build(name):
    sp = REG[name]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    p = sp["build"]()
    mat = material()
    obs, centres, stud = [], {}, {}
    for part in [p.m, p.g] + list(p.x.values()):
        if not part.faces:
            continue
        me = bpy.data.meshes.new(part.name)
        me.from_pydata([tuple(v) for v in part.verts], [], part.faces)
        me.update()
        uvl = me.uv_layers.new(name="UVMap")
        for poly in me.polygons:
            poly.use_smooth = False
            for ci, li in enumerate(poly.loop_indices):
                uvl.data[li].uv = part.uvs[poly.index][ci]
        ca = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
        me.color_attributes.active_color = ca
        me.color_attributes.render_color_index = 0
        for poly in me.polygons:
            c = tuple(x / 255.0 for x in part.cols[poly.index]) + (1.0,)
            for li in poly.loop_indices:
                ca.data[li].color = c
        me.validate(clean_customdata=False)
        me.materials.append(mat)
        ob = bpy.data.objects.new(part.name, me)
        bpy.context.scene.collection.objects.link(ob)
        obs.append(ob)
        ps = [v.co for v in me.vertices]
        c = [(min(q[a] for q in ps) + max(q[a] for q in ps)) / 2 for a in range(3)]
        centres[part.name] = to_rbx(c)
        stud[part.name] = part.kind != "glow" and any(uv != S.ZERO for f in part.uvs for uv in f)
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    glb = os.path.join(OUT, name + ".glb")
    kw = dict(filepath=glb, export_format="GLB", use_selection=True, export_yup=True, export_apply=True,
              export_normals=True, export_texcoords=True, export_materials="EXPORT")
    try:
        bpy.ops.export_scene.gltf(export_vertex_color="ACTIVE", **kw)
    except TypeError:
        bpy.ops.export_scene.gltf(export_colors=True, **kw)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, name + ".blend"), compress=True)
    ps = [v.co for o in obs for v in o.data.vertices]
    mn = [min(q[a] for q in ps) for a in range(3)]
    mx = [max(q[a] for q in ps) for a in range(3)]
    tris = {o.name: sum(len(f.vertices) - 2 for f in o.data.polygons) for o in obs}
    row = {"tris": sum(tris.values()), "tris_per_object": tris,
           "size": [round(mx[0] - mn[0], 3), round(mx[2] - mn[2], 3), round(mx[1] - mn[1], 3)],
           "objects": [o.name for o in obs], "centres": centres,
           "glow_color": list(sp["glow"]) if any(q.faces for q in [p.g] + [v for k, v in p.x.items() if k.endswith("Glow")]) else None,
           "bbox_min": [round(-mx[0], 3), round(mn[2], 3), round(mn[1], 3)],
           "bbox_max": [round(-mn[0], 3), round(mx[2], 3), round(mx[1], 3)],
           "stud": stud, "stud_pitch": PITCH, "uv": "StudUV v1", "origin": "station point on the ground",
           "front": "-Z (Roblox LookVector)", "color0": "sRGB numbers (pre-encoded like voxlib); glow white"}
    for k in ("kinds", "mounts"):  # set on the prop by its build: {object: Kind} and {object: {Attachment: Roblox xyz}}
        if getattr(p, k, None):
            row[k] = getattr(p, k)
    jp = os.path.join(OUT, JSON_NAME)
    data = json.load(open(jp, encoding="utf-8")) if os.path.exists(jp) else {}
    data[name] = row
    data = {k: data[k] for k in [n for n in REG if n in data] + [n for n in data if n not in REG]}
    with open(jp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    print("BUILT %s tris %s size %s" % (name, tris, row["size"]))
    return row


# ------------------------------------------------------------------------------------------------ checks

def _load(name):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(OUT, name + ".glb"))
    return [o for o in bpy.data.objects if o not in before and o.type == "MESH"]


def _tris(obs):
    out = []
    for o in obs:
        M_ = o.matrix_world
        vs = [M_ @ v.co for v in o.data.vertices]
        for poly in o.data.polygons:
            pts = [vs[i] for i in poly.vertices]
            for k in range(1, len(pts) - 1):
                out.append((o.name, (pts[0], pts[k], pts[k + 1])))
    return out


def _clip(subj, clip):
    """convex polygon intersection (Sutherland-Hodgman), both CCW in 2D"""
    out = subj
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp, out = out, []
        if not inp:
            break
        side = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])  # noqa: E731
        for j in range(len(inp)):
            p, q = inp[j], inp[(j + 1) % len(inp)]
            sp, sq = side(p), side(q)
            if sp >= 0:
                out.append(p)
            if (sp >= 0) != (sq >= 0):
                t = sp / (sp - sq)
                out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


def _area(poly):
    return sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
               for i in range(len(poly))) / 2 if len(poly) > 2 else 0.0


def coplanar_overlaps(tris):
    """pairs of triangles (any object) in one plane, either facing, whose areas overlap"""
    groups = {}
    for name, t in tris:
        n = (t[1] - t[0]).cross(t[2] - t[0])
        if n.length < 1e-9:
            continue
        n.normalize()
        k = max(range(3), key=lambda a: abs(n[a]))
        nc = n * (1 if n[k] > 0 else -1)
        key = (round(nc.x, 3), round(nc.y, 3), round(nc.z, 3), round(nc.dot(t[0]), 3))
        groups.setdefault(key, []).append((name, t, nc))
    hits = []
    for key, items in groups.items():
        if len(items) < 2:
            continue
        nc = items[0][2]
        e1 = (Vector((1, 0, 0)) if abs(nc.x) < 0.9 else Vector((0, 1, 0))).cross(nc).normalized()
        e2 = nc.cross(e1)
        polys = []
        for name, t, _ in items:
            q = [(p.dot(e1), p.dot(e2)) for p in t]
            if _area(q) < 0:
                q.reverse()
            polys.append((name, q, (min(a for a, _ in q), max(a for a, _ in q), min(b for _, b in q),
                                    max(b for _, b in q))))
        for i in range(len(polys)):
            for j in range(i + 1, len(polys)):
                bi, bj = polys[i][2], polys[j][2]
                if bi[1] <= bj[0] + 1e-4 or bj[1] <= bi[0] + 1e-4 or bi[3] <= bj[2] + 1e-4 or bj[3] <= bi[2] + 1e-4:
                    continue
                a = _area(_clip(polys[i][1], polys[j][1]))
                if a > 1e-3:
                    ca = [round(sum(c) / 3, 2) for c in zip(*items[i][1])]
                    cb = [round(sum(c) / 3, 2) for c in zip(*items[j][1])]
                    hits.append((key, polys[i][0], polys[j][0], round(a, 3), ca, cb))
    return hits


def check(name):
    sp = REG[name]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obs = _load(name)
    bpy.context.view_layer.update()
    res = {}
    names = sorted(o.name for o in obs)
    if sp.get("names"):
        res["names"] = set(names) == set(sp["names"]) and len(obs) == len(sp["names"])
    else:
        allowed = {name, name + "Glow", name + "Tint"} | {name + s for s in sp.get("extra", ())}
        res["names"] = name in names and set(names) <= allowed and len(obs) <= len(allowed)
    tris = _tris(obs)
    res["tri_cap"] = len(tris) <= sp["cap"]
    pts = [o.matrix_world @ v.co for o in obs for v in o.data.vertices]
    mn = [min(p[a] for p in pts) for a in range(3)]
    mx = [max(p[a] for p in pts) for a in range(3)]
    W, H, D = sp["env"]
    res["envelope"] = mx[0] - mn[0] <= W + 1e-3 and mx[2] - mn[2] <= H + 1e-3 and mx[1] - mn[1] <= D + 1e-3
    yok = abs(mn[1] - sp["yfront"]) <= 0.05 if sp["yfront"] is not None else abs((mn[1] + mx[1]) / 2 - sp["ymid"]) <= 0.1
    res["origin"] = abs((mn[0] + mx[0]) / 2) <= 0.1 and yok and -0.15 <= mn[2] <= 0.05
    vols = {}
    for o in obs:
        vols[o.name] = round(sum(t[0].dot(t[1].cross(t[2])) / 6.0 for _, t in _tris([o])), 1)
    res["normals"] = all(v > 0 for v in vols.values())
    hits = coplanar_overlaps(tris)
    res["coplanar"] = not hits
    zone_hits = []
    for lo, hi in sp["zones"]:
        for nm, t in tris:
            a = [min(p[k] for p in t) for k in range(3)]
            b = [max(p[k] for p in t) for k in range(3)]
            if all(a[k] < hi[k] - 1e-3 and b[k] > lo[k] + 1e-3 for k in range(3)):
                zone_hits.append((nm, [round(v, 2) for v in a], [round(v, 2) for v in b]))
    if name == "HubShrine":  # socket: nothing above z 17.5 within radius 4.5 of the roof centre (0, 3.5)
        for nm, t in tris:
            for p in t:
                if p.z > 17.5 + 1e-3 and math.hypot(p.x, p.y - 3.5) < 4.5:
                    zone_hits.append((nm, "socket", [round(p.x, 2), round(p.y, 2), round(p.z, 2)]))
                    break
    res["clear_zones"] = not zone_hits
    uvok = True
    for o in obs:
        uv = o.data.uv_layers[0].data if o.data.uv_layers else []
        flat = lambda d: abs(d.uv[0]) < 1e-6 and (abs(d.uv[1]) < 1e-6 or abs(d.uv[1] - 1) < 1e-6)  # noqa: E731
        if o.name.endswith("Glow"):
            uvok &= all(flat(d) for d in uv)
        elif not o.name.endswith(("WingL", "WingR")):  # Day 20: a split-off wing may be all flat-UV feathers
            uvok &= any(not flat(d) for d in uv)
    res["stud_uv"] = uvok
    res["one_material_no_images"] = len({m.name for o in obs for m in o.data.materials if m}) <= 1 and not bpy.data.images
    if sp["sym"]:
        ok = True
        sets = {o.name: {(round(p.x, 3) + 0.0, round(p.y, 3), round(p.z, 3)) for p in
                         (o.matrix_world @ v.co for v in o.data.vertices)} for o in obs}
        for nm, vs in sets.items():  # Day 20: a ...WingL object mirrors its ...WingR twin (each wing moves on its own)
            twin = sets.get(nm.replace("WingL", "Wing#").replace("WingR", "WingL").replace("Wing#", "WingR"), vs)
            ok &= all((round(-x, 3) + 0.0, y, z) in twin for x, y, z in vs)
        res["mirror_x"] = ok
    allok = all(res.values())
    print("CHECK %s %s objects %s tris %d bbox %s..%s volumes %s %s" % (
        name, "PASS" if allok else "FAIL", names, len(tris), [round(v, 2) for v in mn], [round(v, 2) for v in mx], vols,
        {k: ("ok" if v else "FAIL") for k, v in res.items()}))
    seen = set()
    for h in hits:
        if h[0] not in seen:
            seen.add(h[0])
            print("  COPLANAR", h)
    for h in zone_hits[:15]:
        print("  ZONE", h)
    return allok, res


# ------------------------------------------------------------------------------------------------ renders

def _copy(name, rot, human_at=None):
    obs = _load(name)
    root = bpy.data.objects.new("root", None)
    bpy.context.scene.collection.objects.link(root)
    glow = REG[name]["glow"]
    for o in obs:
        o.parent = root
        o.data.materials.clear()
        if o.name.split(".")[0].endswith("Glow"):
            o.data.materials.append(S.flat_mat(glow, 2.2, "glow"))
        else:
            m = S.vc_mat(o.data.color_attributes[0].name)
            m.use_backface_culling = True
            o.data.materials.append(m)
    extra = []
    if human_at is not None:
        h = S.humanoid(human_at, 0)
        h.parent = root
        extra = list(h.children)
    root.rotation_mode = "ZYX"
    root.rotation_euler = tuple(math.radians(a) for a in rot)
    return root, obs + extra


HUMAN = {"HubWingShop": (0, 0, 0.5), "HubShrine": (0, 3.5, 1.0), "HubChest": (6.8, -1.5, 0), "PadPylon": (4.6, 0, 0),
         "StarStatue": (4.3, 1.5, 0)}


def _layout(copies, labels, title):
    bpy.context.view_layer.update()
    ext = []
    for root, obs in copies:
        ps = [o.matrix_world @ v.co for o in obs for v in o.data.vertices]
        ext.append((min(p.x for p in ps), max(p.x for p in ps), min(p.z for p in ps), max(p.z for p in ps)))
    big = max(max(e[1] - e[0], e[3] - e[2]) for e in ext)
    gap, x, txt = big * 0.12, 0.0, []
    zlo = min(e[2] for e in ext)
    for (root, obs), e, lab in zip(copies, ext, labels):
        root.location.x = x - e[0]
        txt.append(S.text(lab, (x + (e[1] - e[0]) / 2, 0, zlo - big * 0.1), big * 0.045))
        x += e[1] - e[0] + gap
    bpy.context.view_layer.update()
    zhi = max(e[3] for e in ext)
    txt.append(S.text(title, (0, 0, zhi + big * 0.06), big * 0.05, align="LEFT"))
    S.frame_camera([o for _, obs in copies for o in obs] + txt, width_px=2400, pad=big * 0.06)
    bpy.context.scene.camera.data.clip_end = 2000
    bpy.context.scene.camera.location -= Vector(S.cam_axes()[0]) * 300


def views(name):
    S.new_scene()
    S.lights()
    hp = REG[name].get("human") or HUMAN.get(name, (0, 0, 0))
    rots = [(0, 0, 0), (20, 0, -38), (0, 0, -90), (90, 0, 0)] + ([(20, 0, 142)] if REG[name]["back"] else [])
    copies = [_copy(name, rot, hp if i < 2 else None) for i, rot in enumerate(rots)]
    with open(os.path.join(OUT, JSON_NAME), encoding="utf-8") as f:
        row = json.load(f)[name]
    title = "%s   %d tris   %s studs (Roblox x, y, z)   avatar 5 studs" % (name, row["tris"], " x ".join(
        "%g" % v for v in row["size"]))
    _layout(copies, ("FRONT", "3/4", "SIDE", "TOP", "BACK 3/4"), title)
    os.makedirs(QA, exist_ok=True)
    S.render_to(os.path.join(QA, name + "_views.png"))


def sheet():
    S.new_scene()
    S.lights()
    names = [n for n in REG if os.path.exists(os.path.join(OUT, n + ".glb"))]
    copies = [_copy(n, (20, 0, -38), REG[n].get("human") or HUMAN.get(n, (0, 0, 0))) for n in names]
    _layout(copies, names, "Hub stations, 3/4 views at true scale (avatar 5 studs)")
    os.makedirs(QA, exist_ok=True)
    S.render_to(os.path.join(QA, "sheet_%s.jpg" % JSON_NAME[4:-5]), fmt="JPEG")


def main(only=None):
    """only: the props of the calling script (another script that registered its own props here); with it the shared
    sheet is drawn on "sheet" alone, not on "views" """
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    known = list(only) if only else list(REG)
    unknown = [a for a in args if a not in known and a not in ("views", "sheet")]
    if unknown:
        raise SystemExit("unknown prop(s) %s; known: %s" % (unknown, known))
    names = [a for a in args if a in known] or known
    os.makedirs(OUT, exist_ok=True)
    for n in names:
        build(n)
    results = {n: check(n)[0] for n in names}
    if "views" in args:
        for n in names:
            views(n)
    if "sheet" in args or ("views" in args and not only):
        sheet()
    print("SUMMARY", {n: "PASS" if ok else "FAIL" for n, ok in results.items()})


if __name__ == "__main__":
    main()
