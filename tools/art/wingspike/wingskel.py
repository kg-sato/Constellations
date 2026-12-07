"""WingSpike shared skeleton (throwaway spike, 2026-12-07): one wing layout for the stylized methods M1 StyFeathers and
M2 StyPlates, so the two compare fairly.

The left wing (WingL, Blender +X) is laid out in a 2D wing plane: u outward from the root, v up, w toward the back
(the dorsal side, the side seen from behind the character). to3d() bends that plane into the open idle pose: swept
back about 20 degrees (8 at the root to 30 at the tip) and leaning back above the shoulder.
Blender axes: front = -Y, up = +Z, 1 m = 1 stud, origin = the character's UpperTorso centre.
"""
import bisect, math

ROOT = (0.4, 0.6, 0.3)                                   # wing root just behind the upper back
# the silhouette is drawn first (vault lesson: big shapes before feathers): the bone is the leading edge, TRAIL the
# trailing edge; feather k runs from bone(s) to trail(s), so the rows fan from straight down (shoulder) to straight out
BONE = [(0.0, 0.0), (0.85, 1.35), (1.9, 2.75), (3.1, 3.85), (4.2, 4.4)]               # shoulder, elbow, wrist, hand (u, v)
TRAIL = [(0.1, -2.1), (1.5, -1.95), (2.9, -1.25), (4.1, -0.05), (5.05, 1.45), (5.7, 3.0), (5.95, 4.15), (5.75, 4.8)]


def keys(K, s):
    """piecewise-linear lookup in [(s, value)]"""
    if s <= K[0][0]:
        return K[0][1]
    for (s0, v0), (s1, v1) in zip(K, K[1:]):
        if s <= s1:
            return v0 + (v1 - v0) * (s - s0) / (s1 - s0)
    return K[-1][1]


def _dense(P, n=60):
    """Catmull-Rom through P, sampled densely, with cumulative arc length"""
    ext = [(2 * P[0][0] - P[1][0], 2 * P[0][1] - P[1][1])] + P + [(2 * P[-1][0] - P[-2][0], 2 * P[-1][1] - P[-2][1])]
    pts = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = ext[i:i + 4]
        for k in range(n):
            t = k / n
            pts.append(tuple(0.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                    + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in range(2)))
    pts.append(P[-1])
    cum = [0.0]
    for a, b in zip(pts, pts[1:]):
        cum.append(cum[-1] + math.dist(a, b))
    return pts, cum


class Curve:
    def __init__(self, P):
        self.pts, self.cum = _dense(P)
        self.len = self.cum[-1]

    def at(self, s):
        """point at arc-length fraction s"""
        d = max(0.0, min(1.0, s)) * self.len
        i = max(1, min(bisect.bisect_left(self.cum, d), len(self.cum) - 1))
        a, b, seg = self.pts[i - 1], self.pts[i], self.cum[i] - self.cum[i - 1]
        t = (d - self.cum[i - 1]) / seg if seg else 0.0
        return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


bone = Curve(BONE).at
trail = Curve(TRAIL).at


def flight(s):
    """(root, unit direction, length) of the full-length feather at bone fraction s"""
    r, q = bone(s), trail(s)
    L = math.dist(r, q)
    return r, ((q[0] - r[0]) / L, (q[1] - r[1]) / L), L


_A0, _B = math.radians(8.0), math.radians(22.0) / 6.0


def to3d(u, v, w):
    """wing plane (u out, v up, w dorsal) -> Blender xyz of the LEFT wing (+X)"""
    phi = _A0 + _B * u
    X = (math.sin(phi) - math.sin(_A0)) / _B
    Y = (math.cos(_A0) - math.cos(phi)) / _B
    return (ROOT[0] + X - math.sin(phi) * w,
            ROOT[1] + Y + math.cos(phi) * w + 0.14 * max(v, 0.0) + 0.06 * max(-v, 0.0),
            ROOT[2] + v)


def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def smooth(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


# palette (sRGB 0..255): warm white, cool lilac-grey shadow, gold tips (REF-034 / REF-035)
WHITE = (255, 251, 243)
LILAC = (178, 172, 206)
GOLD = (246, 194, 72)
GOLD_D = (206, 140, 44)


# ------------------------------------------------------------------------------------------------ Blender side
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))), "assets", "models", "WingSpike")


def lin(c):
    """sRGB 0..255 -> linear RGBA (glTF COLOR_0 is linear, as artlib.lin)"""
    return tuple((v / 255.0) ** 2.2 for v in c[:3]) + (1.0,)


def tris_of(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def make_pair(bm, mat, sharp_deg=50.0):
    """bmesh of the left wing -> objects WingL (+X) and WingR (its mirror), smooth with sharp edges above sharp_deg"""
    import bpy, bmesh
    from mathutils import Matrix
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obs = []
    for name, sx in (("WingL", 1), ("WingR", -1)):
        b = bm.copy()
        if sx < 0:
            bmesh.ops.transform(b, matrix=Matrix.Scale(-1, 4, (1, 0, 0)), verts=b.verts)
            bmesh.ops.reverse_faces(b, faces=b.faces)
        b.normal_update()
        for f in b.faces:
            f.smooth = True
        lim = math.radians(sharp_deg)
        for e in b.edges:
            e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0.0) > lim)
        me = bpy.data.meshes.new(name)
        b.to_mesh(me)
        b.free()
        if "Col" in me.color_attributes:
            me.color_attributes.active_color = me.color_attributes["Col"]
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        me.materials.append(mat)
        obs.append(ob)
    return obs


def export(obs, name, notes, texcoords=False, extra=None):
    """GLB (+Y up, modifiers applied, normals) + .blend + <name>.json (tris per part, size, pivot offset)"""
    import bpy
    from mathutils import Vector
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    glb = os.path.join(OUT, name + ".glb")
    kw = dict(filepath=glb, export_format="GLB", use_selection=True, export_yup=True, export_apply=True,
              export_normals=True, export_texcoords=texcoords, export_materials="EXPORT")
    try:
        bpy.ops.export_scene.gltf(export_vertex_color="ACTIVE", **kw)
    except TypeError:
        bpy.ops.export_scene.gltf(export_colors=True, **kw)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, name + ".blend"), compress=True)
    pts = [o.matrix_world @ v.co for o in obs for v in o.data.vertices]
    mn = Vector([min(p[a] for p in pts) for a in range(3)])
    mx = Vector([max(p[a] for p in pts) for a in range(3)])
    centres = {}
    for o in obs:
        ps = [v.co for v in o.data.vertices]
        centres[o.name] = [round((min(p[a] for p in ps) + max(p[a] for p in ps)) / 2, 4) for a in range(3)]
    info = {"name": name, "tris": {o.name: tris_of(o) for o in obs}, "trisTotal": sum(tris_of(o) for o in obs),
            "sizeStuds": [round(v, 3) for v in mx - mn], "pivotOffset": [round(v, 4) for v in (mn + mx) / 2],
            "partCentres": centres,
            "axes": "Blender: front -Y, up +Z, WingL = +X; geometry kept in character space (origin = UpperTorso "
                    "centre); pivotOffset = bbox centre of both wings from that origin",
            "notes": notes}
    info.update(extra or {})
    with open(os.path.join(OUT, name + ".json"), "w", encoding="utf-8") as f:
        json.dump(info, f, indent=2)
    print("BUILT", json.dumps(info))
    return info
