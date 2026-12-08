"""Shared parts of the REALISTIC wing spike (real_m3.py alpha cards, real_m4.py baked shell). Throwaway spike code.

Runs inside headless Blender 4.3. Wing layout is built in a flat "wing plane": x = out from the shoulder, z = up,
h = layer height toward the dorsal side (the back camera). to_world() bends that plane into the idle pose for WingL
(Blender +X side; front of the character = -Y, origin = UpperTorso centre); WingR is the X mirror.
"""
import json, math, os, random
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
OUT = os.path.join(ROOT, "assets", "models", "WingSpike")
TEX = 1024

# ------------------------------------------------------------------------------------------------ pose

SHOULDER = (0.4, 0.6, 0.3)   # wing root just behind the upper back
T20 = math.tan(math.radians(20))


def to_world(x, h, z):
    """flat wing plane -> WingL world (x out, h dorsal, z up). Sheared ~20 deg back (outer part) and up-back (the part
    above the shoulder leans back; below it curls slightly away from the lower back), with a soft dorsal bulge."""
    xs = min(max(x / 5.6, 0.0), 1.0)
    cam = 0.22 * math.sin(math.pi * xs) - 0.25 * xs ** 3          # bulge, the hand curls a touch forward
    tilt = 0.082 * z + 0.282 * (math.sqrt(z * z + 0.64) - 0.8)    # ~20 deg back above the shoulder, ~11 deg below
    return (SHOULDER[0] + x, SHOULDER[1] + h + cam + tilt + T20 * x, SHOULDER[2] + z)


# ------------------------------------------------------------------------------------------------ feather texture

def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def hsh(n, s, seed):
    v = np.sin(n * 12.9898 + s * 78.233 + seed * 37.719) * 43758.5453
    return v - np.floor(v)


# kind profiles: b0/b1 vane start ramp, t0/tp tip roundness, wo/wi outer/inner vane width (fraction of half strip),
# bend rachis curve, em emargination (outer vane narrows past it), sp barb spacing px, k/q barb slope + curl,
# split clump-gap chance, rag ragged edge, gold amount and start/end along the feather, rend rachis end, rw rachis px
KINDS = {
    "P": dict(b0=0.05, b1=0.22, t0=0.52, tp=0.75, wo=0.50, wi=0.95, bend=0.10, em=(0.42, 0.62, 0.42), sp=9.0, k=1.2,
              q=0.35, split=0.45, rag=0.07, gold=0.95, g0=0.50, g1=0.90, rend=0.97, rw=3.6, base=0.35),
    "S": dict(b0=0.05, b1=0.20, t0=0.66, tp=0.55, wo=0.80, wi=0.95, bend=0.05, em=None, sp=9.0, k=1.0,
              q=0.35, split=0.45, rag=0.06, gold=0.55, g0=0.72, g1=1.02, rend=0.95, rw=4.0, base=0.35),
    "C": dict(b0=-0.04, b1=0.22, t0=0.42, tp=0.50, wo=0.86, wi=0.95, bend=0.03, em=None, sp=7.5, k=0.85,
              q=0.40, split=0.35, rag=0.05, gold=0.0, g0=0.8, g1=1.0, rend=0.72, rw=3.2, base=0.15),
    "c": dict(b0=-0.06, b1=0.20, t0=0.34, tp=0.50, wo=0.90, wi=0.95, bend=0.02, em=None, sp=6.5, k=0.75,
              q=0.40, split=0.30, rag=0.05, gold=0.0, g0=0.8, g1=1.0, rend=0.58, rw=2.8, base=0.10),
}
# atlas slots (x0, y0, x1, y1) in px, y up from the bottom of the image (UV v = y / TEX)
SLOTS = {"P1": ("P", (0, 0, 160, 1024), 1), "P2": ("P", (160, 0, 320, 1024), 2),
         "S1": ("S", (320, 0, 520, 1024), 3), "S2": ("S", (520, 0, 720, 1024), 4),
         "C1": ("C", (720, 400, 1024, 1024), 5), "C2": ("c", (720, 0, 1024, 400), 6)}
M0, M1 = 0.025, 0.975        # along-strip margins: the feather fills u 0..1 between them
AW = 0.94                    # across: a = +-1 at 94 % of the half strip

WARM = np.array([0.985, 0.958, 0.905])
COOL = np.array([0.70, 0.74, 0.86])
GOLD_A = np.array([0.99, 0.80, 0.40])
GOLD_B = np.array([0.86, 0.58, 0.17])
RACH = np.array([0.84, 0.80, 0.72])
BARB = 1.0                   # barb groove / jitter strength (0 = smooth plates; tools/art/wing_tiers.py sets it)
BOLT = 0.0                   # depth of zigzag bolt cuts on flight-feather tips (T3 Thunderbolt)


def half_width(kind, u, side):
    """vane half width in a-units at feather param u (0 base .. 1 tip); side < 0 = outer vane"""
    P = KINDS[kind]
    u = np.asarray(u, float)
    x = np.clip((u - P["t0"]) / (1 - P["t0"]), 0, 1)
    tip = np.where(u > 1, 0.0, np.clip(1 - x * x, 0, 1) ** P["tp"])
    env = smooth(P["b0"], P["b1"], u) * tip * (u >= -0.001)
    w = env * np.where(side < 0, P["wo"], P["wi"])
    if P["em"]:
        e0, e1, d = P["em"]
        w = w * np.where(side < 0, 1 - d * smooth(e0, e1, u), 1.0)
    if BOLT and kind in ("P", "S"):
        z = np.abs(((u * 6.0 + np.where(side < 0, 0.0, 0.5)) % 1.0) - 0.5) * 2    # 0 at a notch root, 1 at a tooth
        w = w * (1 - BOLT * (1 - z) * smooth(0.55, 0.75, u))
    return w


def paint(kind, W, H, seed, hp=False, data=False):
    """one feather, (H, W, 4) RGBA float sRGB, row 0 = quill end (bottom of the UV strip). hp=True (bake source for
    real_m4): opaque inside the feather outline, splits and ragged edges painted as dark cool gaps instead of alpha.
    data=True: (H, W, 6) channels for wing_tiers.py instead of colour: tip param along the barbs, distance from the
    rachis, distance across the vane (0 rachis .. 1 edge), tip weight of the kind, u along the feather, 1."""
    P = KINDS[kind]
    rr = (np.arange(H) + 0.5)[:, None]
    cc = (np.arange(W) + 0.5)[None, :]
    u = (rr / H - M0) / (M1 - M0)
    half = W / 2 * AW
    a = (cc - W / 2) / half
    ar = P["bend"] * u ** 2
    da = a - ar
    side = np.where(da < 0, -1.0, 1.0)
    w = half_width(kind, u, side)
    Hf = H * (M1 - M0)
    dpx = np.abs(da) * half
    y0 = u * Hf - P["k"] * dpx - P["q"] * dpx ** 2 / half      # where this barb leaves the rachis
    ph = y0 / P["sp"]
    n = np.floor(ph)
    f = ph - n
    cl = y0 / (P["sp"] * 4.0)                                  # barbs zip together in clumps of ~4
    cn = np.floor(cl)
    cf = cl - cn
    rc = hsh(cn, side, seed)
    rb = hsh(n, side + 3.0, seed)
    weff = w * (1 - P["rag"] * hsh(cn, side + 7.0, seed))
    rel = np.abs(da) / np.maximum(w, 1e-4)
    edge = (weff - np.abs(da)) * half
    alpha = np.clip(edge + 0.5, 0, 1) * smooth(0.0, 0.01, w)
    # V-shaped splits between clumps, opening toward the edge
    st = 0.30 + 0.45 * hsh(cn, side + 11.0, seed)
    gw = 0.03 + 0.16 * np.clip((rel - st) / (1 - st), 0, 1)
    gap = (rc < P["split"]) & (rel > st) & (cf < gw) & (u > P["b1"])
    alpha = np.where(gap, 0.0, alpha)
    # downy base: loose fluffy barbs
    groove = smooth(0.0, 0.3, f) * smooth(1.0, 0.7, f)
    fl = smooth(P["b1"] + 0.10, P["b1"] - 0.06, u)
    fluff = ((rb > 0.35) & (groove > 0.3)).astype(float)
    alpha = alpha * (1 - fl * (1 - fluff))
    # rachis
    rwp = P["rw"] * (1 - 0.75 * np.clip(u, 0, 1)) + 0.7
    rcore = np.clip(rwp - dpx + 0.5, 0, 1) * (u > -0.012) * smooth(P["rend"], P["rend"] - 0.12, u)
    alpha = np.maximum(alpha, rcore)
    if data:
        one = np.ones_like(u * a)
        return np.stack([np.clip(y0 / Hf, 0, 1) * one, np.clip(np.abs(da), 0, 1) * one, np.clip(rel, 0, 1) * one,
                         P["gold"] * one, np.clip(u, 0, 1) * one, one], axis=2)

    g = P["gold"] * smooth(P["g0"], P["g1"], y0 / Hf)[..., None]
    gc = GOLD_A + (GOLD_B - GOLD_A) * smooth(P["g1"] - 0.15, 1.05, y0 / Hf)[..., None]
    col = WARM + (gc - WARM) * g
    col = col + (COOL - col) * (BARB * 0.20 * (1 - groove))[..., None]                # barb grooves
    col = col * (1 - BARB * (0.035 - 0.07 * rb))[..., None]                          # per-barb jitter
    col = col * (1 - BARB * (0.03 - 0.05 * rc))[..., None]
    col = col + (COOL - col) * (P["base"] * smooth(0.26, 0.0, u))[..., None]         # cool at the covered base
    col = col + (COOL - col) * (0.30 * smooth(0.45, 1.0, rel) * (side > 0))[..., None]  # inner vane tucks under
    col = col + (COOL - col) * (0.38 * (1 - smooth(0.0, 5.0, edge)))[..., None]      # soft cool rim
    hl = np.clip(1 - dpx / (rwp * 0.45), 0, 1)
    col = col + (RACH - col) * (0.75 * rcore * (1 - 0.8 * hl))[..., None]
    col = col + (1.0 - col) * (0.5 * rcore * hl)[..., None]
    if hp:
        inside = np.clip((w - np.abs(da)) * half + 0.5, 0, 1) * smooth(0.0, 0.01, w)
        vis = np.where(u < P["b1"] + 0.1, inside, alpha)                 # keep the downy base solid
        col = col * (0.42 + 0.58 * vis)[..., None] + COOL * 0.18 * (1 - vis)[..., None]
        return np.concatenate([np.clip(col, 0, 1), np.maximum(inside, rcore)[..., None]], axis=2)
    col = np.where((alpha > 0)[..., None], col, WARM)
    return np.concatenate([np.clip(col, 0, 1), alpha[..., None]], axis=2)


def make_atlas(hp=False):
    img = np.zeros((TEX, TEX, 4))
    img[..., :3] = WARM
    for name, (kind, (x0, y0, x1, y1), seed) in SLOTS.items():
        img[y0:y1, x0:x1] = paint(kind, x1 - x0, y1 - y0, seed, hp)
    return img


def np_to_image(arr, name, path):
    import bpy
    h, w = arr.shape[:2]
    im = bpy.data.images.new(name, w, h, alpha=True)
    im.colorspace_settings.name = "sRGB"
    im.pixels.foreach_set(arr.astype(np.float32).ravel())
    im.filepath_raw = path
    im.file_format = "PNG"
    im.save()
    return im


# ------------------------------------------------------------------------------------------------ wing layout

ARM = [(0.0, 0.0), (0.9, 1.9), (2.0, 3.5), (2.9, 4.25)]     # shoulder, elbow, wrist, hand tip (leading-edge bone)
EC, ER = (0.3, 4.2), (5.3, 5.8)                              # trailing edge = this ellipse arc


def _seglens():
    return [math.dist(ARM[i], ARM[i + 1]) for i in range(len(ARM) - 1)]


def arm_at(u):
    """point and unit tangent (toward the hand) at fraction u of the arm length"""
    lens = _seglens()
    d = min(max(u, 0.0), 1.0) * sum(lens)
    for i, l in enumerate(lens):
        if d <= l or i == len(lens) - 1:
            t = min(1.0, d / l)
            a, b = ARM[i], ARM[i + 1]
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), ((b[0] - a[0]) / l, (b[1] - a[1]) / l)
        d -= l


def u_of(i):
    lens = _seglens()
    return sum(lens[:i]) / sum(lens)


def ell(deg):
    r = math.radians(deg)
    return (EC[0] + ER[0] * math.cos(r), EC[1] + ER[1] * math.sin(r))


def layout(nP=10, nS=10, nT=4, cov=(13, 12, 10, 10), jitter=0.0, seed=7):
    """feather list. Each feather: dict(row, slot, base(x,z), dir(x,z) unit, L, Wc, h0, roll, droop, k). Rows (bottom
    to top layer): flight, greater, median, lesser, marginal, alula. Higher h = nearer the dorsal (back) camera."""
    rnd = random.Random(seed)
    uE, uW = u_of(1), u_of(2)
    fl = []
    # (base u, tip angle) for every flight feather, outermost primary first
    for i in range(nP):
        t = i / (nP - 1)
        fl.append(("P", 1.0 - t * (1.0 - uW), 10.0 - t * 43.0))
    for i in range(nS):
        t = i / (nS - 1)
        fl.append(("S", uW - 0.03 - t * (uW - 0.03 - uE), -37.0 - t * 41.0))
    for i in range(nT):
        t = i / max(nT - 1, 1)
        fl.append(("T", uE - 0.05 - t * (uE - 0.05 - 0.10), -82.0 - t * 13.0))
    feathers, field = [], []
    N = len(fl)
    for k, (kind, u, ang) in enumerate(fl):
        b, tg = arm_at(u)
        tip = ell(ang + (rnd.uniform(-1.2, 1.2) * jitter))
        dx, dz = tip[0] - b[0], tip[1] - b[1]
        L = math.hypot(dx, dz) * (1 + rnd.uniform(-0.03, 0.03) * jitter)
        d = (dx / math.hypot(dx, dz), dz / math.hypot(dx, dz))
        slot = ("P1" if k % 2 else "P2") if kind == "P" else ("S1" if k % 2 else "S2")
        feathers.append(dict(row="flight", kind=kind, slot=slot, u=u, base=b, dir=d, L=L, h0=0.003 * k, roll=0.09,
                             droop=0.12, k=k))
        field.append((u, d, L))
    field.sort()

    def fld(u):
        us = [f[0] for f in field]
        if u <= us[0]:
            return field[0][1], field[0][2]
        if u >= us[-1]:
            return field[-1][1], field[-1][2]
        for i in range(len(us) - 1):
            if us[i] <= u <= us[i + 1]:
                t = (u - us[i]) / (us[i + 1] - us[i])
                d0, d1 = field[i][1], field[i + 1][1]
                dx, dz = d0[0] + (d1[0] - d0[0]) * t, d0[1] + (d1[1] - d0[1]) * t
                n = math.hypot(dx, dz)
                return (dx / n, dz / n), field[i][2] + (field[i + 1][2] - field[i][2]) * t

    # covert rows: (name, count, base offset toward the leading edge, tip as a fraction of the flight length, slot,
    # layer height, width scale)
    rows = [("greater", cov[0], 0.08, 0.46, "C1", 0.20, 1.00),
            ("median", cov[1], 0.24, 0.26, "C1", 0.28, 1.05),
            ("lesser", cov[2], 0.38, 0.15, "C2", 0.36, 1.05),
            ("marginal", cov[3], 0.50, 0.06, "C2", 0.44, 1.00)]
    for r, (name, n, off, frac, slot, h0, ws) in enumerate(rows):
        u0, u1 = 0.03 + 0.02 * r, 0.985
        for i in range(n):
            u = u0 + (i + 0.5 * (r % 2) + 0.25) / n * (u1 - u0)
            b, tg = arm_at(u)
            d, Lf = fld(u)
            d = _rot(d, rnd.uniform(-2.0, 2.0) * jitter)
            L = frac * Lf + off + 0.06
            base = (b[0] - d[0] * off, b[1] - d[1] * off)
            feathers.append(dict(row=name, kind=slot, slot=slot, u=u, base=base, dir=d, L=L, h0=h0, roll=0.10,
                                 droop=0.03, k=i, ws=ws))
    # alula: three small stiff feathers at the bend of the wing, pointing along the hand
    for i in range(3):
        b, tg = arm_at(u_of(2) - 0.02 + 0.03 * i)
        d = _rot(tg, -18 + 9 * i)
        feathers.append(dict(row="alula", kind="C1", slot="C1", u=u_of(2), base=(b[0] - 0.25 * tg[0] + 0.12 * tg[1],
                             b[1] - 0.25 * tg[1] - 0.12 * tg[0]), dir=d, L=0.95 + 0.18 * i, h0=0.52 + 0.01 * i,
                             roll=0.08, droop=0.02, k=i, ws=0.85))
    # scapulars: broad feathers from the shoulder that hide where the covert rows end against the body
    for i in range(3):
        b, tg = arm_at(0.02 + 0.07 * i)
        d, Lf = fld(0.05)
        d = _rot(d, 4 + 5 * i)
        feathers.append(dict(row="scapular", kind="C1", slot="C1", u=0.02 + 0.07 * i,
                             base=(b[0] - d[0] * 0.25 + 0.08, b[1] - d[1] * 0.25), dir=d, L=1.35 - 0.1 * i,
                             h0=0.60 - 0.02 * i, roll=0.08, droop=0.02, k=i, ws=0.72))
    return feathers


def _rot(d, deg):
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return (d[0] * c - d[1] * s, d[0] * s + d[1] * c)


def outer_normal(f):
    """unit perpendicular to the feather that points toward its outer neighbour (along the arm, toward the hand)"""
    d = f["dir"]
    n = (-d[1], d[0])
    _, tg = arm_at(f["u"])
    if n[0] * tg[0] + n[1] * tg[1] < 0:
        n = (-n[0], -n[1])
    return n


def slot_rect(slot):
    return SLOTS[slot][1]


def card_width(f):
    x0, y0, x1, y1 = slot_rect(f["slot"])
    return f["L"] * (x1 - x0) / (y1 - y0) * f.get("ws", 1.0)


def card_point(f, t, s, extra_h=0.0):
    """flat (x, h, z) of a card point: t 0..1 along the strip (quill -> tip), s -1..1 across (+1 = outer side)"""
    n = outer_normal(f)
    Wc = card_width(f)
    a = s * Wc / 2
    x = f["base"][0] + f["dir"][0] * t * f["L"] + n[0] * a
    z = f["base"][1] + f["dir"][1] * t * f["L"] + n[1] * a
    h = f["h0"] + f["roll"] * a - f["droop"] * t * t + extra_h
    return (x, h, z)


def card_uv(f, t, s):
    """texture-left (x0) is the narrow outer vane, so s = +1 (outer side) maps to x0"""
    x0, y0, x1, y1 = slot_rect(f["slot"])
    return ((x1 - (s + 1) / 2 * (x1 - x0)) / TEX, (y0 + t * (y1 - y0)) / TEX)


# ------------------------------------------------------------------------------------------------ Blender helpers

def reset():
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)


def mesh_object(name, verts, faces, uvs, smooth_shade=True):
    """verts list of xyz, faces list of index tuples, uvs list (per face) of per-corner uv tuples"""
    import bpy
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    uvl = me.uv_layers.new(name="UVMap")
    li = 0
    for fi, poly in enumerate(me.polygons):
        for j, loop in enumerate(poly.loop_indices):
            uvl.data[loop].uv = uvs[fi][j]
    me.update()
    for p in me.polygons:
        p.use_smooth = smooth_shade
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def mirror_copy(ob, name):
    """X-mirrored copy with winding flipped so the faces still point outward"""
    import bpy, bmesh
    me = ob.data.copy()
    me.name = name
    bm = bmesh.new()
    bm.from_mesh(me)
    for v in bm.verts:
        v.co.x = -v.co.x
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:], flip_multires=False)
    bm.to_mesh(me)
    bm.free()
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def tex_material(name, img, alpha_clip):
    import bpy
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = True
    m.use_backface_culling_shadow = True     # back-to-back duplicates must not shadow their twin (preview only)
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.75
    bsdf.inputs["Specular IOR Level"].default_value = 0.2
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = img
    tx.interpolation = "Linear"
    nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
    if alpha_clip:
        rd = nt.nodes.new("ShaderNodeMath")
        rd.operation = "ROUND"
        nt.links.new(tx.outputs["Alpha"], rd.inputs[0])
        nt.links.new(rd.outputs[0], bsdf.inputs["Alpha"])
        m.surface_render_method = "DITHERED"
    return m


def tris(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def bbox(obs):
    pts = [o.matrix_world @ v.co for o in obs for v in o.data.vertices]
    mn = [min(p[i] for p in pts) for i in range(3)]
    mx = [max(p[i] for p in pts) for i in range(3)]
    return mn, mx


def export(obs, name, alpha, tex_png, notes, extra=None):
    import bpy
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    glb = os.path.join(OUT, name + ".glb")
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_yup=True,
                              export_apply=True, export_normals=True, export_texcoords=True,
                              export_materials="EXPORT", export_image_format="AUTO")
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, name + ".blend"), compress=True)
    mn, mx = bbox(obs)
    info = dict(name=name, glb=glb, texture=tex_png,
                tris={o.name: tris(o) for o in obs}, total_tris=sum(tris(o) for o in obs),
                size=[round(mx[i] - mn[i], 3) for i in range(3)],
                pivot_offset=[round((mx[i] + mn[i]) / 2, 3) for i in range(3)],
                bbox_min=[round(v, 3) for v in mn], bbox_max=[round(v, 3) for v in mx],
                part_size={o.name: [round(v, 3) for v in (lambda b: [b[1][i] - b[0][i] for i in range(3)])(bbox([o]))]
                           for o in obs},
                part_pivot={o.name: [round(v, 3) for v in (lambda b: [(b[1][i] + b[0][i]) / 2 for i in range(3)])(bbox([o]))]
                            for o in obs},
                axes="Blender: +X = character's left (WingL), -Y = character front, +Z up; origin = UpperTorso centre; "
                     "GLB exported +Y up",
                alpha_needed=alpha, notes=notes)
    if extra:
        info.update(extra)
    with open(os.path.join(OUT, name + ".json"), "w") as fh:
        json.dump(info, fh, indent=2)
    print("EXPORTED", json.dumps({k: info[k] for k in ("tris", "total_tris", "size", "pivot_offset")}))
    return info


# ------------------------------------------------------------------------------------------------ previews

def proxy_dummy():
    """rough R15 blocks for scale (not exported)"""
    import bpy
    m = bpy.data.materials.new("dummy")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.05, 0.055, 0.075, 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.6
    obs = []
    for nm, loc, sc in (("UT", (0, 0, 0), (2.0, 1.0, 1.6)), ("LT", (0, 0, -1.0), (1.9, 0.95, 0.4)),
                        ("LL", (0.5, 0, -2.25), (0.95, 0.95, 2.0)), ("RL", (-0.5, 0, -2.25), (0.95, 0.95, 2.0)),
                        ("LA", (1.5, 0, -0.25), (0.95, 0.95, 2.0)), ("RA", (-1.5, 0, -0.25), (0.95, 0.95, 2.0))):
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
        o = bpy.context.active_object
        o.scale = sc
        o.name = "dummy_" + nm
        o.data.materials.append(m)
        obs.append(o)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.62, location=(0, 0, 1.45))
    o = bpy.context.active_object
    o.name = "dummy_Head"
    o.data.materials.append(m)
    obs.append(o)
    return obs


def render_views(prefix, targets, views=("back", "back34", "side", "front"), size=720, with_dummy=True):
    """Eevee previews on a mid-grey background; returns the list of PNG paths and writes <prefix>_sheet.png"""
    import bpy
    from mathutils import Vector
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = 48
    sc.render.resolution_x = sc.render.resolution_y = size
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    w = bpy.data.worlds.new("grey")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.215, 0.215, 0.215, 1)   # sRGB ~128 mid-grey (also the ambient light)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    dummy = proxy_dummy() if with_dummy else []
    # key from the upper back (lights the dorsal side the back camera sees), soft fill from the front
    for nm, e, dv in (("key", 2.0, (0.0, -0.8, -0.6)), ("fill", 0.8, (0.3, 0.8, -0.4)), ("top", 0.4, (0, 0, -1))):
        ld = bpy.data.lights.new(nm, "SUN")
        ld.energy = e
        ld.angle = math.radians(6)
        lo = bpy.data.objects.new(nm, ld)
        lo.rotation_euler = Vector(dv).normalized().to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(lo)
    mn, mx = bbox(targets + dummy)
    c = Vector([(mn[i] + mx[i]) / 2 for i in range(3)])
    ext = max(mx[i] - mn[i] for i in range(3))
    cd = bpy.data.cameras.new("cam")
    cd.type = "ORTHO"
    cd.ortho_scale = ext * 1.08
    cam = bpy.data.objects.new("cam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    dirs = {"back": (0, 1, 0.12), "back34": (0.75, 0.75, 0.35), "side": (1, 0.02, 0.08), "front": (0, -1, 0.12),
            "top": (0.0, 0.5, 1.0)}
    paths = []
    for v in views:
        d = Vector(dirs[v]).normalized()
        cam.location = c + d * 40
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        p = os.path.join(OUT, "%s_%s.png" % (prefix, v))
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        paths.append(p)
    for o in dummy:
        bpy.data.objects.remove(o, do_unlink=True)
    sheet(paths, os.path.join(OUT, prefix + "_sheet.png"))
    return paths


def sheet(paths, out):
    import bpy
    ims = []
    for p in paths:
        im = bpy.data.images.load(p)
        a = np.empty(im.size[0] * im.size[1] * 4, np.float32)
        im.pixels.foreach_get(a)
        ims.append(a.reshape(im.size[1], im.size[0], 4))
    h = max(i.shape[0] for i in ims)
    row = np.concatenate([np.pad(i, ((0, h - i.shape[0]), (0, 0), (0, 0))) for i in ims], axis=1)
    im = bpy.data.images.new("sheet", row.shape[1], row.shape[0], alpha=True)
    im.pixels.foreach_set(row.ravel())
    im.filepath_raw = out
    im.file_format = "PNG"
    im.save()
