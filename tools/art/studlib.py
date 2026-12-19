"""studlib (Day 3 P3): stud-blocky pet builder for Constellation. Headless Blender 4.3 only; used by tools/art/stud_pets.py.

Conventions (artlib docstring): 1 Blender metre = 1 stud, model FRONT faces Blender -Y, Blender (x, y, z) -> Roblox
(-x, z, y). One material "vc", colours in a face-corner colour attribute "Col" (glTF COLOR_0), no image texture.

StudUV v1: one UV layer (glTF TEXCOORD_0) for the shared tiling stud texture assets/textures/StudRelief.png
(2 x 2 studs per UV unit, stud centres at UV 0.25 / 0.75, UV (0, 0) = flat). Per face, in the primitive's own local
space (before the pet frame): basis from the longest edge, a centred grid of whole studs at pitch PITCH; faces too small
for one stud, triangles, glow / face parts, uvflat faces and faces under geometric stud plugs get UV (0, 0).

Colour encoding: COLOR_0 carries the sRGB numbers themselves (c / 255), the same pre-encoding voxlib.build uses because
Roblox reads COLOR_0 as sRGB. The renders undo it with a gamma 2.2 node so the sheets show the in-game colour.

A Pet is a set of named Parts (one mesh object each, exported as separate GLB nodes). Every primitive is built in the
current frame (pet.at(...) context: translate / rotate / mirror), then its faces get a tone from the palette ramp by the
face normal: lit top, base side, cool underside (baked flat colour blocking, no texture). Studs are small 6-sided plugs
on block faces. finish() moves the pet bottom-centre to the origin, scales it to the blueprint size, puts each object's
origin on its joint pivot and writes <Id>.glb + <Id>.json (contract in stud_pets.py).
"""
import bpy, bmesh, json, math, os
from contextlib import contextmanager
from mathutils import Vector, Matrix, Euler

PITCH = 0.42      # StudUV pitch in design units (same as the geometric studs)
ZERO = (0.0, 0.0)
PRE_ENCODE = True  # COLOR_0 = sRGB numbers (voxlib.build); False would write linear per the glTF spec
LID_PROUD = 0.025  # Day 21: studs a closed eyelid (kind "lid", sculpt._lid) stands in front of the eye


def clampc(c, lo=12, hi=250):
    return tuple(int(round(max(lo, min(hi, v)))) for v in c[:3])


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def ramp(b):
    """[dark, lo, base, hi]: warm hue-shifted highlight, cooler shadows (voxlib.ramp idea, capped below pure white)"""
    b = tuple(float(v) for v in b[:3])
    hi = clampc(((b[0] + 10) * 1.08 + 14, (b[1] + 6) * 1.08 + 14, (b[2] - 6) * 1.08 + 14))
    base = clampc(b, hi=244)
    lo = clampc(((b[0] - 8) * 0.85, (b[1] - 4) * 0.87, (b[2] + 12) * 0.9))
    dark = clampc(((b[0] - 14) * 0.72, (b[1] - 8) * 0.74, (b[2] + 18) * 0.8))
    return [dark, lo, base, hi]


def tone(r, n, lift=0):
    """face colour from a ramp by its world normal: up = hi, chamfer = between, side = base, down = lo / dark"""
    dark, lo, base, hi = r
    if lift:
        top = clampc(mix(hi, (255, 255, 255), 0.25))
        return top if n.z > 0.5 else hi
    if n.z > 0.62:
        return hi
    if n.z > 0.22:
        return clampc(mix(base, hi, 0.6))
    if n.z < -0.72:
        return dark
    if n.z < -0.3:
        return lo
    if n.y > 0.75:  # faces looking back: a touch cooler
        return clampc(mix(base, lo, 0.3))
    return base


def face_uv(f, flat):
    """StudUV v1 corner UVs {vert: (u, v)} of a bmesh face in its own local space"""
    vs = list(f.verts)
    if flat or len(vs) < 4:
        return {v: ZERO for v in vs}
    n = f.normal
    e1 = max(((vs[(i + 1) % len(vs)].co - vs[i].co) for i in range(len(vs))), key=lambda e: e.length)
    if e1.length < 1e-6 or n.length < 0.5:
        return {v: ZERO for v in vs}
    e1 = e1.normalized()
    e2 = n.cross(e1).normalized()
    a = [v.co.dot(e1) for v in vs]
    b = [v.co.dot(e2) for v in vs]
    w, h = max(a) - min(a), max(b) - min(b)
    if w < 0.8 * PITCH or h < 0.8 * PITCH:
        return {v: ZERO for v in vs}
    ca, cb = (max(a) + min(a)) / 2, (max(b) + min(b)) / 2
    oa = 0.0 if max(1, round(w / PITCH)) % 2 == 0 else 0.25
    ob = 0.0 if max(1, round(h / PITCH)) % 2 == 0 else 0.25
    return {v: ((ai - ca) / (2 * PITCH) + oa, (bi - cb) / (2 * PITCH) + ob) for v, ai, bi in zip(vs, a, b)}


DIRS = {"f": (1, -1), "b": (1, 1), "t": (2, 1), "d": (2, -1), "r": (0, 1), "l": (0, -1)}


def _flat_face(f, uvflat):
    """uvflat: True = every face flat; a string of f/b/t/d/l/r = faces whose local normal points that way"""
    if uvflat is True:
        return True
    if not uvflat:
        return False
    return any(f.normal[DIRS[c][0]] * DIRS[c][1] > 0.7 for c in uvflat)


def R(rot):
    return Euler(tuple(math.radians(a) for a in rot), "XYZ").to_matrix().to_4x4()


def T(v):
    return Matrix.Translation(Vector(v))


def to_rbx(v):
    return [round(-v[0], 4), round(v[2], 4), round(v[1], 4)]


class Part:
    def __init__(self, pet, name, parent, kind, motion, pivot, glow):
        self.pet, self.name, self.parent, self.kind, self.motion = pet, name, parent, kind, motion
        self.pivot = pivot  # Vector in design space or None (bbox centre)
        self.glow = glow    # sRGB of a glow part
        self.verts, self.faces, self.cols, self.uvs = [], [], [], []

    # ---------------------------------------------------------------- core
    def _take(self, bm, pal, lift=0, flat=False, local=Matrix.Identity(4), uvflat=False):
        bm.normal_update()
        nouv = self.kind in ("glow", "face")
        uvm = {f: face_uv(f, nouv or _flat_face(f, uvflat)) for f in bm.faces}
        M = self.pet.M @ local
        bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
        if M.to_3x3().determinant() < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bm.normal_update()
        r = self.pet.ramp(pal)
        base = len(self.verts)
        idx = {}
        for v in bm.verts:
            idx[v] = len(self.verts)
            self.verts.append(v.co.copy())
        for f in bm.faces:
            self.faces.append([idx[v] for v in f.verts])
            self.uvs.append([uvm[f][v] for v in f.verts])
            if self.kind == "glow":
                self.cols.append((255, 255, 255))
            elif flat:
                self.cols.append(r[2])
            else:
                self.cols.append(tone(r, f.normal, lift))
        bm.free()
        return base

    # ---------------------------------------------------------------- primitives
    def blk(self, size, at=(0, 0, 0), rot=(0, 0, 0), pal="P", bev=0.0, top=(1, 1), bot=(1, 1), front=None,
            back=None, shift=(0, 0), lift=0, flat=False, uvflat=False):
        """bevelled box, size (x, y, z) centred at `at`. top / bot scale the +z / -z face (x, y); front / back
        = (sx, sz[, dz]) scale the -y / +y face about its centre and drop it by dz; shift moves the top face (x, y).
        Returns a handle (corner points in world space before the bevel) for studs()."""
        sx, sy, sz = size

        def corner(ix, iy, iz):
            x, y, z = ix * sx / 2, iy * sy / 2, iz * sz / 2
            if iz > 0:
                x, y = x * top[0] + shift[0], y * top[1] + shift[1]
            else:
                x, y = x * bot[0], y * bot[1]
            f = front if iy < 0 else back
            if f:
                x, z = x * f[0], z * f[1] + (f[2] if len(f) > 2 else 0.0)
            return Vector((x, y, z))

        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co = corner(1 if v.co.x > 0 else -1, 1 if v.co.y > 0 else -1, 1 if v.co.z > 0 else -1)
        if bev >= 0.05 and min(size) >= 0.3:  # smaller chamfers do not read and cost 32 tris a block
            bmesh.ops.bevel(bm, geom=list(bm.verts) + list(bm.edges), offset=bev, segments=1, affect="EDGES",
                            profile=0.5, clamp_overlap=True)
        local = T(at) @ R(rot)
        W = self.pet.M @ local
        h = {"c": {(ix, iy, iz): W @ corner(ix, iy, iz) for ix in (-1, 1) for iy in (-1, 1) for iz in (-1, 1)},
             "pal": pal, "W": W, "part": self, "f0": len(self.faces)}
        self._take(bm, pal, lift, flat, local, uvflat)
        h["f1"] = len(self.faces)
        return h

    def prism(self, pts, depth, at=(0, 0, 0), rot=(0, 0, 0), pal="P", axis="y", taper=1.0, off=(0, 0), bev=0.0,
              lift=0, flat=False, uvflat=False):
        """polygon pts [(u, v)] extruded `depth` along `axis` (centred). axis y: (u, v) = (x, z); axis x: (y, z);
        axis z: (x, y). The +axis cap is scaled by taper about the polygon centroid and moved by off (u, v)."""
        cu = sum(p[0] for p in pts) / len(pts)
        cv = sum(p[1] for p in pts) / len(pts)

        def P(u, v, w):
            if axis == "y":
                return (u, w, v)
            if axis == "x":
                return (w, u, v)
            return (u, v, w)

        bm = bmesh.new()
        a = [bm.verts.new(P(u, v, -depth / 2)) for u, v in pts]
        b = [bm.verts.new(P(cu + (u - cu) * taper + off[0], cv + (v - cv) * taper + off[1], depth / 2)) for u, v in pts]
        n = len(pts)
        if bev > 0 or taper < 0.02:
            bm.faces.new(a)
            bm.faces.new(list(reversed(b)))
        else:  # concave outlines (bolts, membranes, darts): tessellate the caps so no quad folds
            from mathutils.geometry import tessellate_polygon
            for tri in tessellate_polygon([[Vector((u, v, 0)) for u, v in pts]]):
                bm.faces.new([a[i] for i in tri])
                bm.faces.new([b[i] for i in reversed(tri)])
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
        if taper < 0.02:
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if bev > 0:
            bmesh.ops.bevel(bm, geom=list(bm.verts) + list(bm.edges), offset=bev, segments=1, affect="EDGES",
                            profile=0.5, clamp_overlap=True)
        ngons = [f for f in bm.faces if len(f.verts) > 4]
        if ngons:
            bmesh.ops.triangulate(bm, faces=ngons, quad_method="BEAUTY", ngon_method="EAR_CLIP")
        self._take(bm, pal, lift, flat, T(at) @ R(rot), uvflat)

    def cyl(self, r1, h, at=(0, 0, 0), rot=(0, 0, 0), pal="P", sides=8, r2=None, bev=0.0, bottom=True, lift=0,
            flat=False, start=None, uvflat=False):
        """prism / frustum along local z, centred; r2 = top radius"""
        r2 = r1 if r2 is None else r2
        a0 = math.pi / sides if start is None else math.radians(start)
        bm = bmesh.new()
        lo = [bm.verts.new((r1 * math.cos(a0 + 2 * math.pi * i / sides), r1 * math.sin(a0 + 2 * math.pi * i / sides),
                            -h / 2)) for i in range(sides)]
        hi = [bm.verts.new((r2 * math.cos(a0 + 2 * math.pi * i / sides), r2 * math.sin(a0 + 2 * math.pi * i / sides),
                            h / 2)) for i in range(sides)]
        for i in range(sides):
            j = (i + 1) % sides
            bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
        if r2 > 1e-4:
            bm.faces.new(hi)
        else:
            bmesh.ops.remove_doubles(bm, verts=hi, dist=1e-4)
        if bottom:
            bm.faces.new(list(reversed(lo)))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if bev > 0:
            bmesh.ops.bevel(bm, geom=list(bm.verts) + list(bm.edges), offset=bev, segments=1, affect="EDGES",
                            profile=0.5, clamp_overlap=True)
        ngons = [f for f in bm.faces if len(f.verts) > 4]
        if ngons:
            bmesh.ops.triangulate(bm, faces=ngons, quad_method="BEAUTY", ngon_method="EAR_CLIP")
        self._take(bm, pal, lift, flat, T(at) @ R(rot), uvflat)

    def ring(self, r_in, r_out, depth, at=(0, 0, 0), rot=(0, 0, 0), pal="P", sides=12, arc=360.0, a0=0.0,
             flat=False, uvflat=True):
        """flat polygonal ring (or arc) in the local XY plane, thickness along z"""
        bm = bmesh.new()
        full = arc >= 359.9
        n = sides if full else sides + 1
        rings = []
        for r, z in ((r_in, -depth / 2), (r_out, -depth / 2), (r_out, depth / 2), (r_in, depth / 2)):
            rings.append([bm.verts.new((r * math.cos(math.radians(a0 + arc * i / sides)),
                                        r * math.sin(math.radians(a0 + arc * i / sides)), z)) for i in range(n)])
        segs = sides
        for k in range(4):
            A, B = rings[k], rings[(k + 1) % 4]
            for i in range(segs):
                j = (i + 1) % n
                bm.faces.new((A[i], A[j], B[j], B[i]))
        if not full:
            bm.faces.new([rings[k][0] for k in range(4)])
            bm.faces.new([rings[k][n - 1] for k in range(4)])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        self._take(bm, pal, 0, flat, T(at) @ R(rot), uvflat)

    def spike(self, base, tip, w, d=None, pal="P", sides=4, flat=False, roll=0.0):
        """pyramid from a base (centre, width w, depth d) to a tip point (horns, teeth, crystal spires)"""
        d = w if d is None else d
        base, tip = Vector(base), Vector(tip)
        ax = tip - base
        L = ax.length
        q = Vector((0, 0, 1)).rotation_difference(ax.normalized())
        bm = bmesh.new()
        ring = []
        for i in range(sides):
            a = math.radians(roll) + math.pi / sides + 2 * math.pi * i / sides
            ring.append(bm.verts.new((w / 2 * math.cos(a) * math.sqrt(2), d / 2 * math.sin(a) * math.sqrt(2), 0.0)))
        apex = bm.verts.new((0, 0, L))
        for i in range(sides):
            bm.faces.new((ring[i], ring[(i + 1) % sides], apex))
        bm.faces.new(list(reversed(ring)))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        self._take(bm, pal, 0, flat, T(base) @ q.to_matrix().to_4x4(), True)

    def _flatten(self, h, n):
        """UV (0, 0) on the faces of block h that face along world normal n (they carry geometric stud plugs)"""
        P = h["part"]
        for fi in range(h["f0"], h["f1"]):
            vs = [P.verts[i] for i in P.faces[fi]]
            fn = Vector()
            for i in range(len(vs)):
                a, b = vs[i], vs[(i + 1) % len(vs)]
                fn += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
            if fn.length > 1e-9 and fn.normalized().dot(n) > 0.9:
                P.uvs[fi] = [ZERO] * len(vs)

    # ---------------------------------------------------------------- studs
    FACES = {"top": ((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)),
             "back": ((-1, 1, -1), (1, 1, -1), (1, 1, 1), (-1, 1, 1)),
             "front": ((1, -1, -1), (-1, -1, -1), (-1, -1, 1), (1, -1, 1)),
             "right": ((1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)),
             "left": ((-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1)),
             "bottom": ((-1, 1, -1), (1, 1, -1), (1, -1, -1), (-1, -1, -1))}

    def studs(self, h, face="top", pitch=0.44, margin=0.26, r=0.105, ht=0.07, pal=None, sides=6, grid=None,
              skip=None):
        """tidy grid of raised 6-sided studs on a blk face (world space; ignores the current frame)"""
        c = [h["c"][k] for k in self.FACES[face]]
        lu, lv = (c[1] - c[0]).length, (c[3] - c[0]).length
        if grid:
            nu, nv = grid
        else:
            nu = max(1, int((lu - 2 * margin) / pitch + 1e-6) + 1)
            nv = max(1, int((lv - 2 * margin) / pitch + 1e-6) + 1)
        n = (c[1] - c[0]).cross(c[3] - c[0]).normalized()
        cen = sum((v for v in h["c"].values()), Vector()) / 8
        fc = sum(c, Vector()) / 4
        if n.dot(fc - cen) < 0:
            n = -n
        q = Vector((0, 0, 1)).rotation_difference(n).to_matrix().to_4x4()
        self._flatten(h, n)
        su = (nu - 1) * pitch / lu if nu > 1 else 0.0
        sv = (nv - 1) * pitch / lv if nv > 1 else 0.0
        saved = self.pet.M
        self.pet.M = Matrix.Identity(4)
        try:
            for i in range(nu):
                for j in range(nv):
                    if skip and skip(i, j, nu, nv):
                        continue
                    u = 0.5 + (i / (nu - 1) - 0.5) * su if nu > 1 else 0.5
                    v = 0.5 + (j / (nv - 1) - 0.5) * sv if nv > 1 else 0.5
                    p = (c[0] * (1 - u) + c[1] * u) * (1 - v) + (c[3] * (1 - u) + c[2] * u) * v
                    p = p + n * (ht / 2 - 0.012)
                    bm = bmesh.new()
                    lo = [bm.verts.new((r * math.cos(2 * math.pi * k / sides), r * math.sin(2 * math.pi * k / sides),
                                        -ht / 2)) for k in range(sides)]
                    hi = [bm.verts.new((r * 0.88 * math.cos(2 * math.pi * k / sides),
                                        r * 0.88 * math.sin(2 * math.pi * k / sides), ht / 2)) for k in range(sides)]
                    for k in range(sides):
                        kk = (k + 1) % sides
                        bm.faces.new((lo[k], lo[kk], hi[kk], hi[k]))
                    bm.faces.new(hi)
                    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
                    # recalc may flip an open shell: force the cap outward
                    for f in bm.faces:
                        f.normal_update()
                    cap = [f for f in bm.faces if len(f.verts) == sides][0]
                    if cap.normal.z < 0:
                        bmesh.ops.reverse_faces(bm, faces=bm.faces)
                    self._take(bm, pal or h["pal"], 1, False, T(p) @ q, True)
        finally:
            self.pet.M = saved


class Pet:
    def __init__(self, pid, rarity, target, pal):
        self.id, self.rarity, self.target = pid, rarity, target
        self.M = Matrix.Identity(4)
        self.parts = {}
        self.order = []
        base = {"eye": (30, 36, 72), "iris": (64, 92, 176), "shine": (255, 255, 255), "tooth": (246, 246, 238),
                "mouth": (70, 34, 52), "white": (240, 242, 248), "navy": (34, 40, 80), "gold": (255, 200, 60),
                "pink": (255, 140, 170), "cheek": (255, 150, 170), "claw": (246, 244, 236)}
        base.update(pal)
        self.pal = base
        self._ramps = {}

    def ramp(self, key):
        if key not in self._ramps:
            c = self.pal[key] if isinstance(key, str) else key
            self._ramps[key] = [clampc(t, hi=255) for t in c] if (isinstance(c, list)) else (
                [c, c, c, c] if key == "shine" else ramp(c))
        return self._ramps[key]

    def part(self, name, parent="Body", kind="part", motion=None, pivot=None, glow=None):
        if name in self.parts:
            return self.parts[name]
        if name == "Body":
            parent = None
        pv = (self.M @ Vector(pivot)) if pivot is not None else None
        p = Part(self, name, parent, kind, motion, pv, glow)
        self.parts[name] = p
        self.order.append(name)
        return p

    def face(self, parent):
        """<parent>Face: eyes, shine, teeth (not tinted by mutations); pivot = the parent's pivot"""
        return self.sub(parent + "Face", parent, "face")

    def sub(self, name, parent, kind, glow=None):
        if name in self.parts:
            return self.parts[name]
        pv = self.parts[parent].pivot
        saved = self.M
        self.M = Matrix.Identity(4)
        try:
            return self.part(name, parent=parent, kind=kind, pivot=None if pv is None else tuple(pv), glow=glow)
        finally:
            self.M = saved

    def glowp(self, parent, color, n=""):
        """<parent>Glow[n]: neon piece, white vertex colour, its colour goes to the JSON"""
        return self.sub(parent + "Glow" + n, parent, "glow", color)

    @contextmanager
    def at(self, loc=(0, 0, 0), rot=(0, 0, 0), mir=False, scale=None):
        old = self.M
        S = Matrix.Diagonal((-1 if mir else 1, 1, 1, 1))
        if scale:
            S = S @ Matrix.Diagonal((scale, scale, scale, 1))
        self.M = old @ T(loc) @ R(rot) @ S
        try:
            yield
        finally:
            self.M = old

    def sides(self):
        """yield s = -1, +1 with the frame mirrored for s = -1 (build the +X side once)"""
        for s in (1, -1):
            with self.at(mir=(s < 0)):
                yield s

    def family(self, root):
        """root part and every part whose parent chain reaches it"""
        out = []
        for n in self.parts:
            q = n
            while q is not None and q != root:
                q = self.parts[q].parent
            if q == root:
                out.append(n)
        return out

    def warp(self, fn, names=None):
        """re-pose: map every vertex and joint pivot (design space) of the named parts (default all) through fn"""
        for n, P in self.parts.items():
            if names is not None and n not in names:
                continue
            P.verts = [fn(v.copy()) for v in P.verts]
            if P.pivot is not None:
                P.pivot = fn(Vector(P.pivot))

    def flatten_front(self, name, z0=-1e9, z1=1e9, ny=-0.7):
        """StudUV: UV (0, 0) on the faces of part `name` that look forward (-Y) between design heights z0..z1
        (the front of a head where the eyes sit)"""
        P = self.parts[name]
        for fi, f in enumerate(P.faces):
            vs = [P.verts[i] for i in f]
            fn = Vector()
            for i in range(len(vs)):
                a, b = vs[i], vs[(i + 1) % len(vs)]
                fn += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
            zc = sum(v.z for v in vs) / len(vs)
            if fn.length > 1e-9 and fn.normalized().y < ny and z0 <= zc <= z1:
                P.uvs[fi] = [ZERO] * len(vs)

    # ---------------------------------------------------------------- face helpers
    def eyes(self, parent, x, z, y, w=0.34, h=0.44, top=(1, 1), shift=(0, 0), roll=0.0, yaw=0.0, glow=None,
             pupil=True, shine=0.36, iris=True, depth=0.12):
        """pair of rectangular eyes on a front plane at y (recess surface): dark block, iris stripe, white shine in
        the upper outer corner. glow = sRGB makes the eye block a <parent>Glow piece (with a dark slit pupil)."""
        F = self.face(parent)
        for s in self.sides():
            with self.at((x, y, z), (0, roll, yaw)):
                if glow:
                    G = self.glowp(parent, glow)
                    G.blk((w, depth, h), (0, 0, 0), pal="eye", top=top, shift=shift)
                    if pupil:
                        F.blk((w * 0.24, depth, h * 0.62), (-w * 0.12, -0.02, -h * 0.06), pal="eye", flat=True)
                else:
                    F.blk((w, depth, h), (0, 0, 0), pal="eye", top=top, shift=shift, flat=True)
                    if iris:
                        F.blk((w * 0.42, depth, h * 0.42), (-w * 0.16, -0.018, -h * 0.22), pal="iris", flat=True)
                if shine:
                    sw = w * shine
                    F.blk((sw, depth, sw), (s * (w / 2 - sw / 2 - w * 0.1), -0.036, h / 2 - sw / 2 - h * 0.1), pal="shine",
                          flat=True)

    def teeth(self, part, x0, x1, n, y, z, h, down=True, depth=0.1, pal="tooth", gap=0.0):
        """row of white wedge teeth along x at the plane y, roots at z (pointing down when down)"""
        w = (x1 - x0) / n
        for i in range(n):
            cx = x0 + w * (i + 0.5)
            tw = w - gap
            pts = [(-tw / 2, 0), (tw / 2, 0), (0, -h if down else h)]
            if not down:
                pts = [pts[1], pts[0], pts[2]]
            part.prism(pts, depth, (cx, y, z), pal=pal, axis="y", flat=False)

    # ---------------------------------------------------------------- finish / export
    def finish(self, out_dir):
        parts = [self.parts[n] for n in self.order if self.parts[n].faces]
        allv = [v for p in parts if p.kind != "lid" for v in p.verts]   # a lid stands proud of an eye: not the pet's size
        mn = Vector((min(v.x for v in allv), min(v.y for v in allv), min(v.z for v in allv)))
        mx = Vector((max(v.x for v in allv), max(v.y for v in allv), max(v.z for v in allv)))
        off = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
        k = self.target / max(mx.z - mn.z, mx.y - mn.y)

        def xf(v):
            return (v - off) * k

        mat = bpy.data.materials.get("vc") or self._material()
        geo = {}
        for p in parts:
            vs = [xf(v) for v in p.verts]
            if p.kind == "lid":                      # out along the eye's faces (sculpt._lid), in studs
                vs = [w + Vector(o) * LID_PROUD for w, o in zip(vs, p.offs)]
            pmn = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
            pmx = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
            geo[p.name] = (vs, pmn, pmx)

        def pivot(name):
            p = self.parts[name]
            if p.pivot is not None:
                return xf(p.pivot)
            if p.kind == "lid":                      # the middle of its top edge: a blink scales it down from there
                _, a, b = geo[name]
                return Vector(((a.x + b.x) / 2, (a.y + b.y) / 2, b.z))
            if p.kind in ("face", "glow") and p.parent in geo:
                return pivot(p.parent)
            _, a, b = geo[name]
            return (a + b) / 2

        objs, info = [], []
        for p in parts:
            vs, pmn, pmx = geo[p.name]
            piv = pivot(p.name)
            me = bpy.data.meshes.new(p.name)
            me.from_pydata([tuple(v - piv) for v in vs], [], p.faces)
            me.update()
            for poly in me.polygons:
                poly.use_smooth = False
            uvl = me.uv_layers.new(name="UVMap")
            for poly in me.polygons:
                for ci, li in enumerate(poly.loop_indices):
                    uvl.data[li].uv = p.uvs[poly.index][ci]
            ca = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
            me.color_attributes.active_color = ca
            me.color_attributes.render_color_index = 0
            for poly in me.polygons:
                c = p.cols[poly.index]
                v = tuple(x / 255.0 for x in c) if PRE_ENCODE else tuple((x / 255.0) ** 2.2 for x in c)
                for li in poly.loop_indices:
                    ca.data[li].color = v + (1.0,)
            me.validate(clean_customdata=False)
            me.materials.append(mat)
            ob = bpy.data.objects.new(p.name, me)
            ob.location = piv
            bpy.context.scene.collection.objects.link(ob)
            objs.append(ob)
            tris = sum(len(poly.vertices) - 2 for poly in me.polygons)
            e = {"name": p.name, "parent": p.parent, "kind": p.kind, "pivot_roblox": to_rbx(piv),
                 "bbox_center_roblox": to_rbx((pmn + pmx) / 2),
                 "bbox_size_roblox": [round(pmx.x - pmn.x, 4), round(pmx.z - pmn.z, 4), round(pmx.y - pmn.y, 4)],
                 "tris": tris, "motion": p.motion or ("glow" if p.kind == "glow" else "follow" if p.kind in ("face", "lid")
                                                     else "none")}
            if p.kind == "glow":
                e["glow_color"] = list(p.glow)
            info.append(e)
        H, L, Wd = (mx.z - mn.z) * k, (mx.y - mn.y) * k, (mx.x - mn.x) * k
        data = {"id": self.id, "rarity": self.rarity, "height": round(H, 3), "length": round(L, 3),
                "width": round(Wd, 3), "tris": sum(e["tris"] for e in info), "front": "-Z (Roblox LookVector)",
                "origin": "bottom centre", "color0": "sRGB numbers (pre-encoded like voxlib); glow parts white",
                "scale_from_design": round(k, 4), "uv": "StudUV v1", "parts": info}
        os.makedirs(out_dir, exist_ok=True)
        glb = os.path.join(out_dir, self.id + ".glb")
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        kw = dict(filepath=glb, export_format="GLB", use_selection=True, export_yup=True, export_apply=True,
                  export_normals=True, export_texcoords=True, export_materials="EXPORT")
        try:
            bpy.ops.export_scene.gltf(export_vertex_color="ACTIVE", **kw)
        except TypeError:
            bpy.ops.export_scene.gltf(export_colors=True, **kw)
        with open(os.path.join(out_dir, self.id + ".json"), "w") as f:
            json.dump(data, f, indent=1)
        return data

    def _material(self):
        mat = bpy.data.materials.new("vc")
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        vc = nt.nodes.new("ShaderNodeVertexColor")
        vc.layer_name = "Col"
        nt.links.new(vc.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.5
        return mat


# ------------------------------------------------------------------------------------------------ warps

def zstretch(z0, z1, dz):
    """warp fn: lengthen the band z0..z1 by dz (legs), lift everything above it; below z0 (feet) unchanged"""
    k = (z1 - z0 + dz) / (z1 - z0)

    def f(v):
        if v.z > z1:
            v.z += dz
        elif v.z > z0:
            v.z = z0 + (v.z - z0) * k
        return v
    return f


def ystretch(y0, y1, dy):
    """warp fn: lengthen the band y0..y1 by dy and push everything behind it (+Y) back by dy"""
    k = (y1 - y0 + dy) / (y1 - y0)

    def f(v):
        if v.y > y1:
            v.y += dy
        elif v.y > y0:
            v.y = y0 + (v.y - y0) * k
        return v
    return f


def shift(d):
    d = Vector(d)
    return lambda v: v + d


# ------------------------------------------------------------------------------------------------ shapes

def bolt_pts(w=1.0, h=1.0):
    """lightning bolt outline (concave), about w x h, centred"""
    p = [(0.10, 0.50), (0.42, 0.50), (0.12, 0.06), (0.34, 0.06), (-0.22, -0.50), (-0.02, -0.08), (-0.26, -0.08)]
    return [(x * w, y * h) for x, y in p]


def star_pts(n, R_, r, start=90.0):
    return [((R_ if i % 2 == 0 else r) * math.cos(math.radians(start) + i * math.pi / n),
             (R_ if i % 2 == 0 else r) * math.sin(math.radians(start) + i * math.pi / n)) for i in range(2 * n)]


def crescent_pts(R_, r, off, n=10):
    """crescent: outer arc radius R_, inner arc radius r shifted by off (u) - points up/down tips"""
    out = [(R_ * math.cos(math.radians(a)), R_ * math.sin(math.radians(a))) for a in
           [90 + 180 * i / n for i in range(n + 1)]]
    inn = []
    for i in range(n + 1):
        a = math.radians(270 - 180 * i / n)
        x, y = off + r * math.cos(a), r * math.sin(a)
        if x < -1e-3 + min(px for px, _ in out):
            x = min(px for px, _ in out)
        inn.append((x, y))
    # keep the inner arc inside the outer one
    return out + inn[1:-1]


# ------------------------------------------------------------------------------------------------ renders

SKY_TOP, SKY_BOT = (146, 198, 246), (222, 238, 252)
FLOOR = (226, 233, 243)
ELEV = 10.0  # camera elevation (degrees) of every sheet


def lin(c):
    return tuple((max(0, min(255, v)) / 255.0) ** 2.2 for v in c[:3]) + (1.0,)


def new_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()
    sc = bpy.context.scene
    try:
        sc.render.engine = "BLENDER_EEVEE_NEXT"      # Blender 4.2 - 4.x
    except TypeError:
        sc.render.engine = "BLENDER_EEVEE"           # Blender 5.x renamed it back
    sc.eevee.taa_render_samples = 32
    if os.environ.get("PET_RENDER") == "CYCLES":     # no GPU (Linux CI): Cycles on the CPU
        sc.render.engine = "CYCLES"
        sc.cycles.device = "CPU"
        sc.cycles.samples = int(os.environ.get("PET_SAMPLES", "24"))
        sc.cycles.use_denoising = False
    sc.view_settings.view_transform = "Standard"
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.82, 0.86, 0.95, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.55
    return sc


def lights():
    for nm, e, dv in (("key", 2.6, (0.45, 0.75, -0.9)), ("fill", 0.6, (-0.6, -0.5, -0.5)),
                      ("rim", 0.7, (0.0, -1.0, -0.3))):
        ld = bpy.data.lights.new(nm, "SUN")
        ld.energy = e
        ld.angle = math.radians(8)
        lo = bpy.data.objects.new(nm, ld)
        lo.rotation_euler = Vector(dv).normalized().to_track_quat("-Z", "Y").to_euler()
        bpy.context.scene.collection.objects.link(lo)


_mats = {}
STUD_TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets",
                        "textures", "StudRelief.png")


def vc_mat(attr):
    key = ("vc", attr)
    if key not in _mats:
        m = bpy.data.materials.new("vcr_" + attr)
        m.use_nodes = True
        nt = m.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        vc = nt.nodes.new("ShaderNodeVertexColor")
        vc.layer_name = attr
        out = vc.outputs["Color"]
        if os.path.exists(STUD_TEX):  # QA only: vertex colour x stud tile through the UVs (not exported)
            im = bpy.data.images.load(STUD_TEX, check_existing=True)
            im.colorspace_settings.name = "Non-Color"
            tx = nt.nodes.new("ShaderNodeTexImage")
            tx.image = im
            uvn = nt.nodes.new("ShaderNodeUVMap")
            uvn.uv_map = "UVMap"
            nt.links.new(uvn.outputs[0], tx.inputs[0])
            mx = nt.nodes.new("ShaderNodeMix")
            mx.data_type = "RGBA"
            mx.blend_type = "MULTIPLY"
            mx.inputs[0].default_value = 1.0
            nt.links.new(out, mx.inputs[6])
            nt.links.new(tx.outputs["Color"], mx.inputs[7])
            out = mx.outputs[2]
        if PRE_ENCODE:
            gm = nt.nodes.new("ShaderNodeGamma")
            gm.inputs[1].default_value = 2.2
            nt.links.new(out, gm.inputs[0])
            out = gm.outputs[0]
        nt.links.new(out, bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.5
        _mats[key] = m
    return _mats[key]


def flat_mat(c, emit=0.0, name=None):
    key = ("flat", tuple(c), emit)
    if key not in _mats:
        m = bpy.data.materials.new(name or "flat")
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = lin(c)
        b.inputs["Roughness"].default_value = 0.55
        if emit:
            b.inputs["Emission Color"].default_value = lin(c)
            b.inputs["Emission Strength"].default_value = emit
        _mats[key] = m
    return _mats[key]


def import_pet(out_dir, pid, sil=False):
    """import <pid>.glb under an empty; glow parts get an emissive material with their JSON colour"""
    with open(os.path.join(out_dir, pid + ".json")) as f:
        data = json.load(f)
    glow = {p["name"]: p.get("glow_color") for p in data["parts"]}
    lids = {p["name"] for p in data["parts"] if p.get("kind") == "lid"}   # eyelids: hidden, as in game (open eyes)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(out_dir, pid + ".glb"))
    obs = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(pid + "_root", None)
    bpy.context.scene.collection.objects.link(root)
    for o in obs:
        if o.parent is None:
            o.parent = root
        if o.type != "MESH":
            continue
        nm = o.name.split(".")[0]
        if nm in lids:
            o.hide_render = o.hide_viewport = True
            continue
        o.data.materials.clear()
        if sil:
            o.data.materials.append(flat_mat((0, 0, 0), 0.0, "sil"))
        elif glow.get(nm):
            o.data.materials.append(flat_mat(glow[nm], 2.2, "glow"))
        else:
            attr = o.data.color_attributes[0].name if len(o.data.color_attributes) else "Col"
            o.data.materials.append(vc_mat(attr))
    return root, [o for o in obs if o.type == "MESH" and o.name.split(".")[0] not in lids], data


def humanoid(loc=(0, 0, 0), rot=0.0):
    """plain blocky R15-height proxy, 5 studs tall"""
    root = bpy.data.objects.new("human", None)
    bpy.context.scene.collection.objects.link(root)
    body, limb, head = (196, 200, 210), (150, 158, 176), (232, 214, 190)
    for nm, c, sz, col in (("LL", (0.5, 0, 1.0), (0.95, 1.0, 2.0), limb), ("RL", (-0.5, 0, 1.0), (0.95, 1.0, 2.0), limb),
                           ("T", (0, 0, 2.9), (2.0, 1.0, 1.8), body), ("LA", (1.47, 0, 2.9), (0.92, 1.0, 1.8), body),
                           ("RA", (-1.47, 0, 2.9), (0.92, 1.0, 1.8), body), ("H", (0, 0, 4.42), (1.16, 1.16, 1.16), head)):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=sz, verts=bm.verts)
        bmesh.ops.bevel(bm, geom=list(bm.verts) + list(bm.edges), offset=0.04, segments=1, affect="EDGES")
        me = bpy.data.meshes.new("h_" + nm)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(flat_mat(col))
        o = bpy.data.objects.new("h_" + nm, me)
        o.location = c
        o.parent = root
        bpy.context.scene.collection.objects.link(o)
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(rot))
    return root


def text(body, loc, size=0.5, col=(40, 52, 90), align="CENTER"):
    cu = bpy.data.curves.new("t", "FONT")
    cu.body = body
    cu.size = size
    cu.align_x = align
    o = bpy.data.objects.new("txt", cu)
    o.location = loc
    o.rotation_euler = (math.radians(90 - ELEV), 0, 0)
    o.data.materials.append(flat_mat(col, 1.0, "txt"))
    bpy.context.scene.collection.objects.link(o)
    return o


def ground(x0, x1, y0, y1, z=0.0):
    bm = bmesh.new()
    for p in ((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)):
        bm.verts.new(p)
    bm.faces.new(bm.verts)
    me = bpy.data.meshes.new("ground")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(flat_mat(FLOOR))
    o = bpy.data.objects.new("ground", me)
    bpy.context.scene.collection.objects.link(o)
    return o


def cam_axes():
    e = math.radians(ELEV)
    f = Vector((0, math.cos(e), -math.sin(e)))
    u = Vector((0, math.sin(e), math.cos(e)))
    return f, u


def frame_camera(objs, px_per_stud=None, width_px=None, pad=0.6, extra=()):
    """orthographic camera from the front (-Y), ELEV degrees down, fitted to the objects' projected bounds"""
    bpy.context.view_layer.update()
    f, u = cam_axes()
    xs, vs = [], []
    for o in objs:
        if o.type == "MESH":
            M = o.matrix_world
            for v in o.data.vertices:
                p = M @ v.co
                xs.append(p.x)
                vs.append(p.dot(u))
        elif o.type == "FONT":
            p = o.matrix_world.translation
            xs.append(p.x)
            vs.append(p.dot(u))
            vs.append(p.dot(u) - o.data.size * 0.4)
    for p in extra:
        xs.append(p[0])
        vs.append(Vector(p).dot(u))
    x0, x1, v0, v1 = min(xs) - pad, max(xs) + pad, min(vs) - pad, max(vs) + pad
    W, H = x1 - x0, v1 - v0
    sc = bpy.context.scene
    if width_px:
        sc.render.resolution_x = int(width_px)
        sc.render.resolution_y = int(width_px * H / W)
    else:
        sc.render.resolution_x = int(W * px_per_stud)
        sc.render.resolution_y = int(H * px_per_stud)
    cd = bpy.data.cameras.new("cam")
    cd.type = "ORTHO"
    cd.sensor_fit = "HORIZONTAL"
    cd.ortho_scale = W
    cd.clip_end = 500
    cam = bpy.data.objects.new("cam", cd)
    sc.collection.objects.link(cam)
    c = Vector(((x0 + x1) / 2, 0, 0)) + u * ((v0 + v1) / 2) - f * 120
    cam.location = c
    cam.rotation_euler = f.to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    return cam


def render_to(path, sky=True, fmt="PNG"):
    """render; composite the transparent film over a light-sky gradient (or white)"""
    import numpy as np
    sc = bpy.context.scene
    tmp = path + ".tmp.png"
    sc.render.filepath = tmp
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(tmp)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)
    t = np.linspace(0, 1, h)[:, None, None]  # row 0 = bottom
    top, bot = np.array(SKY_TOP) / 255.0, np.array(SKY_BOT) / 255.0
    bg = (bot * (1 - t) + top * t) if sky else np.ones((h, 1, 3))
    bg = np.broadcast_to(bg, (h, w, 3))
    rgb = a[..., :3] * a[..., 3:4] + bg * (1 - a[..., 3:4])
    out = np.concatenate([rgb, np.ones((h, w, 1))], 2).astype(np.float32)
    o = bpy.data.images.new("out", w, h, alpha=False)
    o.pixels.foreach_set(out.ravel())
    o.filepath_raw = path
    o.file_format = fmt
    o.save()
    bpy.data.images.remove(im)
    bpy.data.images.remove(o)
    os.remove(tmp)


def radius_xy(objs):
    bpy.context.view_layer.update()
    r = 0.0
    for o in objs:
        M = o.matrix_world
        for v in o.data.vertices:
            p = M @ v.co
            r = max(r, math.hypot(p.x, p.y))
    return r


def views_sheet(out_dir, pid, path):
    """front / 3/4 / side / back of one pet in one orthographic shot, the 5-stud proxy beside the 3/4 copy"""
    new_scene()
    lights()
    copies = []
    for yaw in (0, -38, -90, 180):
        root, obs, data = import_pet(out_dir, pid)
        root.rotation_euler = (0, 0, math.radians(yaw))
        copies.append((root, obs))
    Rr = max(radius_xy(copies[0][1]), 1.2)
    gap = 0.9
    x = 0.0
    xs = []
    for i, (root, obs) in enumerate(copies):
        if i:
            x += Rr * 2 + gap
        if i == 2:
            x += 2.6
        xs.append(x)
        root.location = (x, 0, 0)
    hum = humanoid((xs[1] + Rr + 1.4, 0.4, 0), 0)
    labels = ["FRONT", "3/4", "SIDE", "BACK"]
    tx = [text(l, (xs[i], -Rr - 0.8, 0.05), 0.42) for i, l in enumerate(labels)]
    H = data["height"]
    title = "%s   %s   h %.2f  len %.2f  w %.2f   %d tris" % (pid, data["rarity"], data["height"], data["length"],
                                                              data["width"], data["tris"])
    tt = text(title, (xs[0] - Rr, 0, max(H, 5.0) + 0.7), 0.5, align="LEFT")
    ground(xs[0] - Rr - 2, xs[-1] + Rr + 2, -Rr - 1.6, Rr + 2.2)
    objs = [o for _, obs in copies for o in obs] + list(hum.children) + tx + [tt]
    frame_camera(objs, width_px=2600, extra=[(xs[0] - Rr - 0.5, -Rr - 1.4, 0), (xs[-1] + Rr + 0.5, -Rr - 1.4, 0)])
    render_to(path)
