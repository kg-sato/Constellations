"""artlib (S4): small bmesh builder library for Constellation's smooth low-poly meshes. Blender headless only
(4.3+, run with -b --factory-startup). Imported by tools/art/models.py.

Conventions (docs/CONTRACTS.md section 9, project CLAUDE.md section 2):
* Units: 1 Blender metre = 1 glTF unit = 1 Roblox stud (Open Cloud GLB import; the Pixel Depth pets were built in studs
  the same way and matched in game).
* Axes: build with the model's FRONT facing Blender -Y (Blender's Front view). The glTF exporter (+Y up) writes that
  front as glTF +Z (the glTF front) and Roblox's importer turns the glTF front to Roblox -Z (LookVector). Evidence:
  Pixel Depth built pets facing Blender +Y and had to FLIP them 180 degrees in game (src/PetVoxels.luau, "the meshes
  look +Z"). Blender (x, y, z) -> Roblox (-x, z, y).
* Colour: one flat sRGB colour per part (optional gradient / per-face function) written as a linear face-corner colour
  attribute "Col" -> glTF COLOR_0. The Roblox importer keeps vertex colours and multiplies them with MeshPart.Color, so
  the game sets Color white + SmoothPlastic (PetVisualController.prepAsset). One material "vc", no textures, no UVs,
  no PBR maps.
* Pivot: grounded models bottom-centre at the origin; mid-air models bounding-box centre at the origin (finish()).
"""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix, Euler

PARTS = []


def lin(c):
    """sRGB 0..255 -> linear RGBA (glTF COLOR_0 is linear)."""
    return tuple((max(0.0, min(255.0, float(v))) / 255.0) ** 2.2 for v in c[:3]) + (1.0,)


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def begin():
    """Empty scene for one model."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    PARTS.clear()


def _xf(bm, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    m = (Matrix.Translation(Vector(loc)) @ Euler(tuple(math.radians(a) for a in rot), "XYZ").to_matrix().to_4x4()
         @ Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0)))
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)


def _obj(bm, color, smooth=True, sharp=None, grad=None, face_fn=None, face_colors=None, vert_fn=None):
    """bmesh -> linked object painted with `color` (sRGB). sharp: degrees; edges sharper than that split normals.
    grad(co) -> brightness multiplier per vertex; face_fn(center, normal) -> sRGB or None; face_colors: list per face;
    vert_fn(co, face_normal) -> sRGB or None per face corner (smooth gradients)."""
    bm.normal_update()
    for f in bm.faces:
        f.smooth = smooth
    if smooth and sharp is not None:
        lim = math.radians(sharp)
        for e in bm.edges:
            if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > lim:
                e.smooth = False
    me = bpy.data.meshes.new("part")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("part", me)
    bpy.context.scene.collection.objects.link(ob)
    ca = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    me.color_attributes.active_color = ca
    base = lin(color)
    for poly in me.polygons:
        c = base
        if face_colors is not None and poly.index < len(face_colors) and face_colors[poly.index] is not None:
            c = lin(face_colors[poly.index])
        if face_fn is not None:
            fc = face_fn(Vector(poly.center), Vector(poly.normal))
            if fc is not None:
                c = lin(fc)
        for li in poly.loop_indices:
            cc = c
            if vert_fn is not None:
                vc = vert_fn(me.vertices[me.loops[li].vertex_index].co, Vector(poly.normal))
                if vc is not None:
                    cc = lin(vc)
            if grad is not None:
                k = grad(me.vertices[me.loops[li].vertex_index].co)
                cc = (c[0] * k, c[1] * k, c[2] * k, 1.0)
            ca.data[li].color = cc
    PARTS.append(ob)
    return ob


# primitives ------------------------------------------------------------------------------------------------------

def ellipsoid(r, loc=(0, 0, 0), rot=(0, 0, 0), color=(255, 255, 255), seg=12, rings=8, **kw):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    _xf(bm, loc, rot, r)
    return _obj(bm, color, **kw)


def ico(r, loc=(0, 0, 0), rot=(0, 0, 0), color=(255, 255, 255), subdiv=1, **kw):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    _xf(bm, loc, rot, r if isinstance(r, (tuple, list)) else (r, r, r))
    return _obj(bm, color, **kw)


def box(size, loc=(0, 0, 0), rot=(0, 0, 0), color=(255, 255, 255), bevel=0.0, bseg=1, **kw):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    _xf(bm, scale=size)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.verts) + list(bm.edges), offset=bevel, segments=bseg, affect="EDGES",
                        profile=0.5, clamp_overlap=True)
    _xf(bm, loc, rot)
    return _obj(bm, color, **kw)


def cone(r1, r2, depth, loc=(0, 0, 0), rot=(0, 0, 0), color=(255, 255, 255), seg=12, cap=True, **kw):
    """Frustum along Z, centred."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=seg, radius1=r1, radius2=r2, depth=depth)
    _xf(bm, loc, rot)
    return _obj(bm, color, **kw)


def lathe(profile, seg=16, loc=(0, 0, 0), rot=(0, 0, 0), colors=None, color=(255, 255, 255), **kw):
    """Revolve a profile [(r, z), ...] (bottom to top) around Z. r = 0 makes a pole. colors: one sRGB per profile
    segment (len(profile) - 1)."""
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        if r < 1e-6:
            rings.append([bm.verts.new((0.0, 0.0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z))
                          for i in range(seg)])
    fcols = []
    for k, (a, b) in enumerate(zip(rings, rings[1:])):
        col = colors[k] if colors else None
        if len(a) == 1 and len(b) == 1:
            continue
        for i in range(seg):
            j = (i + 1) % seg
            if len(a) == 1:
                bm.faces.new((a[0], b[j], b[i]))
            elif len(b) == 1:
                bm.faces.new((a[i], a[j], b[0]))
            else:
                bm.faces.new((a[i], a[j], b[j], b[i]))
            fcols.append(col)
    # Winding is outward when the profile runs counter-clockwise in (r, z): out along the bottom, up the side, in
    # along the top. Closed profiles (poles at both ends) are re-checked; open ones keep the construction order.
    if profile[0][0] < 1e-6 and profile[-1][0] < 1e-6:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _xf(bm, loc, rot)
    return _obj(bm, color, face_colors=fcols if colors else None, **kw)


def prism(points, depth, loc=(0, 0, 0), rot=(0, 0, 0), color=(255, 255, 255), side_color=None, bend=None, **kw):
    """Polygon [(u, v), ...] in the XZ plane (front-facing), extruded `depth` along Y (front cap at -Y).
    bend(u, v) -> y offset curves the slab. side_color paints the rim."""
    bm = bmesh.new()
    n = len(points)
    off = (lambda u, v: bend(u, v)) if bend else (lambda u, v: 0.0)
    front = [bm.verts.new((u, -depth / 2 + off(u, v), v)) for u, v in points]
    back = [bm.verts.new((u, depth / 2 + off(u, v), v)) for u, v in points]
    bm.faces.new(front)
    bm.faces.new(list(reversed(back)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((front[i], back[i], back[j], front[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ngons = [f for f in bm.faces if len(f.verts) > 4]
    if ngons:  # concave outlines (stars, feathers): ear-clip so the export never folds them
        bmesh.ops.triangulate(bm, faces=ngons, quad_method="BEAUTY", ngon_method="EAR_CLIP")
    bm.normal_update()
    fcols = [side_color if (side_color and abs(f.normal.y) < 0.5) else None for f in bm.faces]
    _xf(bm, loc, rot)
    return _obj(bm, color, face_colors=fcols, **kw)


def gem(points, front, back, loc=(0, 0, 0), rot=(0, 0, 0), color=(255, 255, 255), **kw):
    """Bipyramid gem: outline [(u, v)] in the XZ plane, apex `front` studs toward -Y and `back` toward +Y."""
    bm = bmesh.new()
    ring = [bm.verts.new((u, 0.0, v)) for u, v in points]
    a = bm.verts.new((0.0, -front, 0.0))
    b = bm.verts.new((0.0, back, 0.0))
    n = len(ring)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((ring[i], ring[j], a))
        bm.faces.new((ring[j], ring[i], b))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _xf(bm, loc, rot)
    return _obj(bm, color, **kw)


def gem2(points, front, back, rim=0.0, inner=0.0, lift=0.0, loc=(0, 0, 0), rot=(0, 0, 0), color=(255, 255, 255),
         **kw):
    """Faceted star/gem: outline [(u, v)] in the XZ plane, apex `front` studs in front of the front rim (toward -Y) and
    `back` behind. rim > 0 adds a side band of that depth; inner > 0 adds a second facet ring at that outline scale,
    raised by `lift` x apex height above the flat facet (convex look, two-tone facets)."""
    bm = bmesh.new()
    half = rim / 2.0
    n = len(points)
    fr = [bm.verts.new((u, -half, v)) for u, v in points]
    bk = [bm.verts.new((u, half, v)) for u, v in points] if rim > 0 else fr

    def cone(ring, apex_y):
        base_y = ring[0].co.y
        a = bm.verts.new((0.0, apex_y, 0.0))
        if inner > 0:
            iy = base_y + (apex_y - base_y) * ((1.0 - inner) + lift)
            ir = [bm.verts.new((p.co.x * inner, iy, p.co.z * inner)) for p in ring]
            for i in range(n):
                j = (i + 1) % n
                bm.faces.new((ring[i], ring[j], ir[j], ir[i]))
                bm.faces.new((ir[i], ir[j], a))
        else:
            for i in range(n):
                bm.faces.new((ring[i], ring[(i + 1) % n], a))

    cone(fr, -half - front)
    cone(bk, half + back)
    if rim > 0:
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((fr[i], bk[i], bk[j], fr[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _xf(bm, loc, rot)
    return _obj(bm, color, **kw)


def tube(path, radii, sides=8, color=(255, 255, 255), cap=True, flat=1.0, ref=None, loc=(0, 0, 0), rot=(0, 0, 0), **kw):
    """Sweep a circle along path [(x, y, z)] with per-point radii (0 closes the end into a point). The cross-section
    axes are side = tangent x ref and nrm = side x tangent; `flat` scales the nrm axis (ref (0, 1, 0) for a path in
    the XZ plane makes nrm the depth axis, so flat < 1 gives a slab-like crescent). ref defaults to +Z (X when the
    tangent is vertical)."""
    bm = bmesh.new()
    pts = [Vector(p) for p in path]
    rings = []
    up = Vector((0, 0, 1))
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        rv = Vector(ref) if ref is not None else (up if abs(t.dot(up)) < 0.95 else Vector((1, 0, 0)))
        side = t.cross(rv).normalized()
        nrm = side.cross(t).normalized()
        r = radii[i]
        if r < 1e-6:
            rings.append([bm.verts.new(p)])
        else:
            rings.append([bm.verts.new(p + side * (math.cos(2 * math.pi * k / sides) * r)
                                       + nrm * (math.sin(2 * math.pi * k / sides) * r * flat)) for k in range(sides)])
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            if len(a) == 1 and len(b) > 1:
                bm.faces.new((a[0], b[j], b[k]))
            elif len(b) == 1 and len(a) > 1:
                bm.faces.new((a[k], a[j], b[0]))
            elif len(a) > 1:
                bm.faces.new((a[k], a[j], b[j], b[k]))
    if cap:
        for ring in (rings[0], rings[-1]):
            if len(ring) > 2:
                bm.faces.new(ring)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _xf(bm, loc, rot)
    return _obj(bm, color, **kw)


def ring_band(r_in, r_out, depth, seg=24, loc=(0, 0, 0), rot=(0, 0, 0), color=(255, 255, 255), **kw):
    """Flat ring (rectangular cross-section) in the XZ plane, axis along Y."""
    prof = [(r_in, -depth / 2), (r_out, -depth / 2), (r_out, depth / 2), (r_in, depth / 2)]
    bm = bmesh.new()
    rings = [[bm.verts.new((r * math.cos(2 * math.pi * i / seg), y, r * math.sin(2 * math.pi * i / seg)))
              for i in range(seg)] for r, y in prof]
    for k in range(4):
        a, b = rings[k], rings[(k + 1) % 4]
        for i in range(seg):
            j = (i + 1) % seg
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _xf(bm, loc, rot)
    return _obj(bm, color, **kw)


def star_pts(n, R, r, start=90.0):
    """Star outline (2n points) in the (u, v) plane, first point at `start` degrees."""
    return [((R if i % 2 == 0 else r) * math.cos(math.radians(start) + i * math.pi / n),
             (R if i % 2 == 0 else r) * math.sin(math.radians(start) + i * math.pi / n)) for i in range(2 * n)]


def mirror_x(fn):
    """Call fn(s) for s = -1 and +1 (left / right copies)."""
    fn(-1)
    fn(1)


# finishing -------------------------------------------------------------------------------------------------------

def tris_of(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def finish(name, grounded):
    """Join all parts into one mesh object `name` with the vertex-colour material and the pivot rule applied.
    Returns (object, info) where info = tris, size (Blender x, y, z), and the offset that was removed."""
    objs = list(PARTS)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = name
    ob.data.name = name
    ob.data.color_attributes.active_color = ob.data.color_attributes["Col"]
    mat = bpy.data.materials.new("vc")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    nt.links.new(vc.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.45
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    xs = [v.co for v in ob.data.vertices]
    mn = Vector((min(p.x for p in xs), min(p.y for p in xs), min(p.z for p in xs)))
    mx = Vector((max(p.x for p in xs), max(p.y for p in xs), max(p.z for p in xs)))
    off = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z if grounded else (mn.z + mx.z) / 2))
    ob.data.transform(Matrix.Translation(-off))
    ob.data.update()
    PARTS.clear()
    return ob, {"tris": tris_of(ob), "size": [round(v, 3) for v in (mx - mn)], "offset": [round(v, 4) for v in off]}


def export(ob, glb_path, blend_path=None):
    os.makedirs(os.path.dirname(glb_path), exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    kw = dict(filepath=glb_path, export_format="GLB", use_selection=True, export_yup=True, export_apply=True,
              export_normals=True, export_texcoords=False, export_materials="EXPORT")
    try:
        bpy.ops.export_scene.gltf(export_vertex_color="ACTIVE", **kw)
    except TypeError:
        bpy.ops.export_scene.gltf(export_colors=True, **kw)
    if blend_path:
        bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)
