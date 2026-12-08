"""RealBaked (spike M4): high-detail feather wing baked onto a low-poly shell. Throwaway spike.

blender -b --factory-startup -P tools/art/wingspike/real_m4.py [-- noprev]

1. High poly (no limit): a denser version of the real_common layout, every feather its own curved mesh (vane outline,
   cupped vanes, raised rachis, droop, roll) textured with the opaque bake-source atlas (splits painted as dark gaps).
2. Low poly: the wing footprint is rasterised, traced and simplified (feather-tip notches kept), filled with a coarse
   constrained Delaunay mesh, and lifted onto the top / bottom of the feather stack by ray casts: a closed two-sided
   shell, no alpha.
3. Cycles bakes DIFFUSE (colour x direct + indirect light from a soft sky-over-ground world, so the layering gives
   AO-like shadows) from the high poly onto the shell: one 1024 colour map, dorsal side big, ventral side small.
All of it is built in the flat wing plane, then bent into the pose with real_common.to_world().
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import real_common as R

NAME = "RealBaked"
RES = 0.02                     # footprint raster, studs per pixel
X0, Z0, NX, NZ = -1.2, -2.6, 400, 480
DEVICE = "CPU"               # tools/art/wing_tiers.py switches to GPU when Cycles finds one


# ------------------------------------------------------------------------------------------------ high poly

def hp_feather(f, verts, faces, uvs, nu=36, na=12):
    """one feather mesh following the painted outline exactly"""
    kind = R.SLOTS[f["slot"]][0]
    P = R.KINDS[kind]
    Wc = R.card_width(f)
    b = len(verts)
    rows = []
    for i in range(nu + 1):
        u = -0.02 + 1.02 * (i / nu) ** 0.9
        ar = P["bend"] * u * u
        wo = float(R.half_width(kind, u, -1.0))
        wi = float(R.half_width(kind, u, 1.0))
        wo, wi = max(wo, 0.012), max(wi, 0.012)            # keep the quill end a thin strip
        row = []
        for j in range(na + 1):
            a = ar - wo + (wo + wi) * j / na
            t = R.M0 + u * (R.M1 - R.M0)
            s = -R.AW * a
            da = (a - ar) * R.AW * Wc / 2                    # studs from the rachis
            extra = -0.9 * da * da / max(Wc, 0.1) + 0.010 * math.exp(-(da / 0.015) ** 2)   # cupped vane, raised rachis
            row.append((R.card_point(f, t, s, extra), R.card_uv(f, t, s)))
        rows.append(row)
    for row in rows:
        for p, _ in row:
            verts.append(p)
    n, d = R.outer_normal(f), f["dir"]
    up = n[1] * d[0] - n[0] * d[1] > 0
    for i in range(nu):
        for j in range(na):
            q = [b + i * (na + 1) + j, b + i * (na + 1) + j + 1, b + (i + 1) * (na + 1) + j + 1, b + (i + 1) * (na + 1) + j]
            tq = [rows[i][j][1], rows[i][j + 1][1], rows[i + 1][j + 1][1], rows[i + 1][j][1]]
            # j grows with a = toward the inner vane = -s; flip so faces point to +h (dorsal)
            if up:
                q, tq = q[::-1], tq[::-1]
            faces.append(q)
            uvs.append(tq)


# ------------------------------------------------------------------------------------------------ footprint

def footprint(feathers):
    xs = X0 + (np.arange(NX) + 0.5) * RES
    zs = Z0 + (np.arange(NZ) + 0.5) * RES
    X, Z = np.meshgrid(xs, zs)              # [iz, ix]
    m = np.zeros(X.shape, bool)
    for f in feathers:
        kind = R.SLOTS[f["slot"]][0]
        P = R.KINDS[kind]
        n, d = R.outer_normal(f), f["dir"]
        px, pz = X - f["base"][0], Z - f["base"][1]
        t = (px * d[0] + pz * d[1]) / f["L"]
        s = (px * n[0] + pz * n[1]) / (R.card_width(f) / 2)
        u = (t - R.M0) / (R.M1 - R.M0)
        a = -s / R.AW
        da = a - P["bend"] * u * u
        ok = (u >= -0.02) & (u <= 1.0)
        wo = R.half_width(kind, u, -1.0)
        wi = R.half_width(kind, u, 1.0)
        m |= ok & (da >= -np.maximum(wo, 0.012)) & (da <= np.maximum(wi, 0.012))
    return m


def morph(m, r, grow):
    out = m.copy()
    for dz in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dz * dz > r * r:
                continue
            sh = np.roll(np.roll(m, dz, 0), dx, 1)
            out = (out | sh) if grow else (out & sh)
    return out


def trace(m):
    """Moore-neighbour trace of the outer boundary; returns [(iz, ix)]"""
    m = np.pad(m, 1)
    ys, xs = np.nonzero(m)
    k = np.lexsort((xs, ys))[0]
    s = (int(ys[k]), int(xs[k]))
    dirs = [(0, -1), (-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1)]
    out, p, bd, first = [s], s, 0, None
    for _ in range(200000):
        for j in range(1, 9):
            dd = (bd + j) % 8
            q = (p[0] + dirs[dd][0], p[1] + dirs[dd][1])
            if m[q]:
                pv = (bd + j - 1) % 8
                bp = (p[0] + dirs[pv][0], p[1] + dirs[pv][1])
                break
        else:
            break
        if first is None:
            first = q
        elif p == s and q == first:
            break
        p = q
        bd = dirs.index((bp[0] - q[0], bp[1] - q[1]))
        out.append(p)
    if out[-1] == s:
        out.pop()
    return [(y - 1, x - 1) for y, x in out]


def rdp(pts, eps):
    pts = np.asarray(pts, float)
    keep = np.zeros(len(pts), bool)
    keep[0] = keep[-1] = True
    st = [(0, len(pts) - 1)]
    while st:
        i, j = st.pop()
        if j <= i + 1:
            continue
        a, b = pts[i], pts[j]
        ab = b - a
        L = np.hypot(*ab)
        seg = pts[i + 1:j]
        if L < 1e-9:
            dist = np.hypot(*(seg - a).T)
        else:
            dist = np.abs(ab[0] * (seg[:, 1] - a[1]) - ab[1] * (seg[:, 0] - a[0])) / L
        k = int(np.argmax(dist))
        if dist[k] > eps:
            keep[i + 1 + k] = True
            st += [(i, i + 1 + k), (i + 1 + k, j)]
    return pts[keep]


def outline(m, eps):
    tr = trace(m)
    P = np.array([(X0 + (x + 0.5) * RES, Z0 + (y + 0.5) * RES) for y, x in tr])
    # split the closed loop at its two farthest points so RDP keeps both ends
    far = int(np.argmax(np.hypot(*(P - P[0]).T)))
    A = rdp(P[:far + 1], eps)
    B = rdp(np.vstack([P[far:], P[:1]]), eps)
    return np.vstack([A[:-1], B[:-1]])


# ------------------------------------------------------------------------------------------------ shell

def shell(feathers, hp_obj, eps=0.026, step=0.42):
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from mathutils.geometry import delaunay_2d_cdt
    m = footprint(feathers)
    m = morph(morph(m, 4, True), 4, False)          # close slits under ~0.16 studs, keep real notches
    poly = outline(m, eps)
    inner = morph(m, 9, False)                       # interior points stay ~0.18 studs off the edge
    pts = []
    zs = np.arange(Z0 + step / 2, Z0 + NZ * RES, step * 0.866)
    for r, z in enumerate(zs):
        for x in np.arange(X0 + (step / 2 if r % 2 else 0.0), X0 + NX * RES, step):
            ix, iz = int((x - X0) / RES), int((z - Z0) / RES)
            if 0 <= ix < NX and 0 <= iz < NZ and inner[iz, ix]:
                pts.append((x, z))
    nb = len(poly)
    vco = [Vector((float(x), float(z))) for x, z in poly] + [Vector(p) for p in pts]
    res = delaunay_2d_cdt(vco, [], [list(range(nb))], 1, 1e-6)
    V2, tri = res[0], res[2]
    bnd = set()
    for i, ov in enumerate(res[3]):
        if any(o < nb for o in ov):
            bnd.add(i)
    dg = bpy.context.evaluated_depsgraph_get()
    bvh = BVHTree.FromObject(hp_obj, dg)
    top, bot = [], []
    for i, v in enumerate(V2):
        ht = bvh.ray_cast(Vector((v.x, 5.0, v.y)), Vector((0, -1, 0)))[0]
        hb = bvh.ray_cast(Vector((v.x, -5.0, v.y)), Vector((0, 1, 0)))[0]
        if ht is None or hb is None or i in bnd:
            near = bvh.find_nearest(Vector((v.x, 0.25, v.y)))[0]
            mid = near.y if near is not None else 0.2
            ht_y = hb_y = mid
            if ht is not None and hb is not None:
                ht_y = hb_y = (ht.y + hb.y) / 2
        else:
            ht_y, hb_y = ht.y + 0.012, hb.y - 0.012
        top.append(ht_y)
        bot.append(hb_y)
    # one pass of neighbour smoothing on the interior so single covert tips do not spike the surface
    nbrs = [set() for _ in V2]
    for f in tri:
        for a in f:
            nbrs[a].update(b for b in f if b != a)
    top2, bot2 = list(top), list(bot)
    for i in range(len(V2)):
        if i in bnd or not nbrs[i]:
            continue
        top2[i] = 0.5 * top[i] + 0.5 * max(sum(top[j] for j in nbrs[i]) / len(nbrs[i]), top[i] - 0.03)
        bot2[i] = 0.5 * bot[i] + 0.5 * min(sum(bot[j] for j in nbrs[i]) / len(nbrs[i]), bot[i] + 0.03)
    # UV: planar from the wing plane, rotated to the angle that packs the footprint biggest; dorsal island takes
    # u 0.01-0.69, ventral (rarely seen) u 0.71-0.99
    P2 = np.array([(v.x, v.y) for v in V2])
    best = None
    for deg in range(0, 180, 2):
        c, s_ = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        Q = np.c_[P2[:, 0] * c - P2[:, 1] * s_, P2[:, 0] * s_ + P2[:, 1] * c]
        rng = Q.max(0) - Q.min(0)
        sc = min(0.68 / rng[0], 0.98 / rng[1])
        if best is None or sc > best[0]:
            best = (sc, Q, rng)
    sF, Q, rng = best
    Q = Q - Q.min(0)
    sB = min(0.28 / rng[0], 0.98 / rng[1])
    verts, faces, uvs = [], [], []
    for i, v in enumerate(V2):
        verts.append((v.x, top2[i], v.y))
    for i, v in enumerate(V2):
        verts.append((v.x, bot2[i], v.y))
    nV = len(V2)

    def uvF(i):
        return (0.01 + Q[i, 0] * sF, 0.01 + Q[i, 1] * sF)

    def uvB(i):
        return (0.71 + Q[i, 0] * sB, 0.01 + Q[i, 1] * sB)
    for f in tri:
        a, b, c = f
        # orient so the front sheet faces +Y (dorsal): (b-a)x(c-a) . +Y > 0  <=>  z/x cross sign
        cr = (V2[b].y - V2[a].y) * (V2[c].x - V2[a].x) - (V2[b].x - V2[a].x) * (V2[c].y - V2[a].y)
        if cr < 0:
            b, c = c, b
        faces.append((a, b, c))
        uvs.append([uvF(a), uvF(b), uvF(c)])
        faces.append((nV + a, nV + c, nV + b))
        uvs.append([uvB(a), uvB(c), uvB(b)])
    info = dict(outline_pts=nb, interior_pts=len(pts), tris_per_side=len(tri), uv_front_scale=round(sF, 4),
                uv_back_scale=round(sB, 4), n_front_verts=nV)
    return verts, faces, uvs, info


# ------------------------------------------------------------------------------------------------ bake

def sky_world():
    import bpy
    w = bpy.data.worlds.new("sky")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    mth = nt.nodes.new("ShaderNodeMath")
    mth.operation = "MULTIPLY_ADD"
    mth.inputs[1].default_value = 0.28
    mth.inputs[2].default_value = 1.02
    nt.links.new(tc.outputs["Generated"], sp.inputs[0])
    nt.links.new(sp.outputs["Z"], mth.inputs[0])
    nt.links.new(mth.outputs[0], bg.inputs["Strength"])
    bg.inputs["Color"].default_value = (1, 1, 1, 1)
    return w


def bake(hp, low, img, nfront, kind="DIFFUSE", samples=96):
    """cage = the shell with its front sheet pushed +0.35 Y and its back sheet -0.35 Y, so every bake ray runs straight
    through the wing plane (no grazing rays at the pinched rim)"""
    import bpy
    cage = bpy.data.objects.new("Cage", low.data.copy())
    bpy.context.scene.collection.objects.link(cage)
    for v in cage.data.vertices:
        v.co.y += 0.35 if v.index < nfront else -0.35
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = DEVICE
    sc.cycles.samples = samples
    sc.cycles.use_denoising = False
    sc.render.bake.use_selected_to_active = True
    sc.render.bake.cage_extrusion = 0.3
    sc.render.bake.max_ray_distance = 0.0
    sc.render.bake.margin = 12
    sc.render.bake.use_clear = False
    sc.render.bake.target = "IMAGE_TEXTURES"
    for attr in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_shadow",
                 "visible_volume_scatter"):
        setattr(low, attr, False)                    # the shell must not shadow the feathers it is baked from
    nt = low.active_material.node_tree
    tx = [n for n in nt.nodes if n.type == "TEX_IMAGE"][0]
    nt.nodes.active = tx
    bpy.ops.object.select_all(action="DESELECT")
    hp.select_set(True)
    low.select_set(True)
    bpy.context.view_layer.objects.active = low
    extra = dict(pass_filter={"DIRECT", "INDIRECT", "COLOR"}) if kind == "DIFFUSE" else {}
    bpy.ops.object.bake(type=kind, use_selected_to_active=True, **extra,
                        use_cage=True, cage_object=cage.name, margin=12, use_clear=False)
    bpy.data.objects.remove(cage, do_unlink=True)
    for attr in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_shadow",
                 "visible_volume_scatter"):
        setattr(low, attr, True)


def main():
    import bpy
    R.reset()
    os.makedirs(R.OUT, exist_ok=True)
    # high poly
    hp_png = os.path.join(R.OUT, NAME + "_hp_atlas.png")
    hp_img = R.np_to_image(R.make_atlas(hp=True), NAME + "_hp_atlas", hp_png)
    feathers = R.layout(nP=11, nS=13, nT=4, cov=(20, 19, 16, 16), jitter=1.0, seed=11)
    verts, faces, uvs = [], [], []
    for f in feathers:
        hp_feather(f, verts, faces, uvs)
    hp = R.mesh_object("HighPoly", verts, faces, uvs)
    hm = bpy.data.materials.new("hp")
    hm.use_nodes = True
    nt = hm.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    df = nt.nodes.new("ShaderNodeBsdfDiffuse")
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = hp_img
    nt.links.new(tx.outputs["Color"], df.inputs["Color"])
    nt.links.new(df.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    hp.data.materials.append(hm)
    # low poly shell in the flat plane
    sv, sf, su, sinfo = shell(feathers, hp)
    low = R.mesh_object("WingL", sv, sf, su)
    img = bpy.data.images.new(NAME + "_tex", R.TEX, R.TEX, alpha=False)
    img.colorspace_settings.name = "sRGB"
    img.pixels.foreach_set(np.tile(np.array([0.93, 0.9, 0.85, 1.0], np.float32), R.TEX * R.TEX))
    mat = R.tex_material(NAME + "_mat", img, alpha_clip=False)
    low.data.materials.append(mat)
    sky_world()
    bake(hp, low, img, sinfo["n_front_verts"])
    # brighten so open feathers keep their painted white (the bake keeps the relative AO); 97th percentile -> 0.98
    a = np.empty(R.TEX * R.TEX * 4, np.float32)
    img.pixels.foreach_get(a)
    a = a.reshape(R.TEX, R.TEX, 4)
    used = np.abs(a[..., :3] - np.array([0.93, 0.9, 0.85])).sum(-1) > 0.01
    front = np.zeros(used.shape, bool)
    front[:, :int(0.70 * R.TEX)] = True
    lum = a[..., :3].max(-1)
    k = 0.98 / max(float(np.percentile(lum[used & front], 97)), 1e-3)
    kb = 0.95 / max(float(np.percentile(lum[used & ~front], 97)), 1e-3)
    a[front, :3] = np.clip(a[front, :3] * k, 0, 1)
    # ventral side: same gain idea, then lift the shadows so the underside reads as white feathers in shade
    a[~front, :3] = 1 - (1 - np.clip(a[~front, :3] * kb, 0, 1)) * 0.55
    a[..., 3] = 1
    png = os.path.join(R.OUT, NAME + "_tex.png")
    img.pixels.foreach_set(a.ravel())
    img.filepath_raw = png
    img.file_format = "PNG"
    img.save()
    print("BAKE gain %.3f ventral %.3f" % (k, kb))
    # pose: flat plane -> character space
    for ob in (low, hp):
        for v in ob.data.vertices:
            v.co = R.to_world(v.co.x, v.co.y, v.co.z)
        ob.data.update()
    wr = R.mirror_copy(low, "WingR")
    hp.hide_render = True
    hp.hide_set(True)
    notes = ("M4 baked shell: high poly = %d individually modelled feathers per wing (%d tris, cupped vanes, raised "
             "rachis, droop, roll, painted barbs/splits) in the same anatomical rows as RealCards but denser. Low poly "
             "= traced + simplified footprint with feather-tip notches, constrained-Delaunay fill (%d outline + %d "
             "interior points), lifted onto the top and bottom of the feather stack by ray casts (closed two-sided "
             "shell, zero thickness at the rim). Cycles DIFFUSE bake (colour x direct+indirect from a sky-over-ground "
             "world, so layer overlaps give AO) from high to low, cage 0.3; dorsal side gets ~%.0f px/stud, ventral "
             "~%.0f px/stud. Colour map only, no alpha."
             % (len(feathers), R.tris(hp), sinfo["outline_pts"], sinfo["interior_pts"], sinfo["uv_front_scale"] * 1024,
                sinfo["uv_back_scale"] * 1024))
    info = R.export([low, wr], NAME, False, png, notes, extra=dict(highpoly_feathers=len(feathers),
                    highpoly_tris=R.tris(hp), shell=sinfo, bake_gain=round(k, 3)))
    if "noprev" not in sys.argv:
        R.render_views(NAME, [low, wr])
        R.render_views(NAME + "_nodummy", [low, wr], views=("back", "back34"), with_dummy=False)
        R.render_views(NAME + "_close", [low], views=("back", "back34"), with_dummy=False, size=1024)
        hp.hide_render = False
        hp.hide_set(False)
        low.hide_render = wr.hide_render = True
        hpm = R.tex_material("hp_view", R.np_to_image(R.make_atlas(), "cards_view", os.path.join(R.OUT, "_tmp_atlas.png")), True)
        hp.data.materials[0] = hpm
        R.render_views(NAME + "_highpoly", [hp], views=("back",), with_dummy=False)
        os.remove(os.path.join(R.OUT, "_tmp_atlas.png"))
    return info


if __name__ == "__main__":
    main()
