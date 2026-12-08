"""wing_tiers (Day 2 P3): the six buyable wing tiers as baked shells with painted 1024 colour maps.

"C:/Users/kgsat/Documents/Scheduler/build/tools/blender-4.3.2-windows-x64/blender.exe" -b --factory-startup -P tools/art/wing_tiers.py -- [Id ...] [noprev]

Per tier, the wing spike's baked-shell pipeline (tools/art/wingspike/real_m4.py, spike 8, docs/Wing_Reference_Brief.md):
1. High poly: every feather its own curved mesh, in the tier's shape (bolt-cut tips, blunt armour plates, narrow shards).
2. Low poly: the traced footprint as a closed two-sided shell, under 2,000 tris a pair.
3. Cycles bakes onto the shell: DIFFUSE of a neutral grey atlas (sky light, so the overlapping rows give AO) and three
   EMIT data passes (tip param / rachis distance / vane edge; kind tip weight / u / coverage; wing-plane position).
4. numpy paints the tier colours from those passes: AO deepened with a gamma, tips in the tier's saturated secondary,
   veins / trim / gold ribs / nebula where the tier has them, alpha 0 where no feather lies under the shell.
5. Writes assets/models/WingTiers/<Id>.glb, <Id>_tex.png, <Id>.json and Eevee previews (<Id>_sheet.png).
"""
import copy, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "wingspike"))
import numpy as np
import real_common as R
import real_m4 as M

R.OUT = os.path.join(R.ROOT, "assets", "models", "WingTiers")
TEX = R.TEX
BASE_KINDS = copy.deepcopy(R.KINDS)
NEUTRAL = dict(WARM=np.array([0.96, 0.96, 0.96]), COOL=np.array([0.70, 0.70, 0.70]), RACH=np.array([0.86, 0.86, 0.86]))


def c(r, g, b):
    return np.array([r, g, b], np.float32)


def sm(e0, e1, x):
    return R.smooth(e0, e1, x)


def lerp(a, b, t):
    t = np.asarray(t, np.float32)
    if t.ndim == 2:
        t = t[..., None]
    return a + (b - a) * t


def shade(base, S, sh):
    """base colour lit by the baked shading S (0..1): shadows lean to the tier's shadow tint"""
    return base * lerp(sh, c(1, 1, 1), S)


def hsv(h, s, v):
    k = lambda n: (n + h * 6.0) % 6.0
    f = lambda n: v - v * s * np.clip(np.minimum(k(n), 4.0 - k(n)), 0, 1)
    return np.stack([f(5.0), f(3.0), f(1.0)], axis=-1)


def vnoise(x, y, seed):
    xi, yi = np.floor(x), np.floor(y)
    u, v = sm(0, 1, x - xi), sm(0, 1, y - yi)
    h = lambda a, b: R.hsh(a, b, seed)
    return (h(xi, yi) * (1 - u) + h(xi + 1, yi) * u) * (1 - v) + (h(xi, yi + 1) * (1 - u) + h(xi + 1, yi + 1) * u) * v


def fbm(x, y, seed, oct=4):
    s, a, n = 0.0, 0.5, 0.0
    for o in range(oct):
        s = s + a * vnoise(x * 2 ** o, y * 2 ** o, seed + o)
        n += a
        a *= 0.5
    return s / n


# ------------------------------------------------------------------------------------------------ tier paints
# d: uu tip param along the barbs, ad distance from the rachis (a-units), rel 0 rachis .. 1 vane edge, kw tip weight
# (primaries 0.95, secondaries 0.55, coverts 0), ur u along the feather, X / Z wing-plane studs, S shading 0..1

def p_starter(d):
    tip = np.where(d["kw"] > 0.9, 1.0, np.where(d["kw"] > 0.5, 0.8, 0.0)) * sm(0.64, 0.92, d["uu"])   # rich gold tips
    gold = lerp(c(1.0, 0.78, 0.24), c(0.90, 0.44, 0.04), sm(0.80, 1.0, d["uu"]))
    base = lerp(c(0.995, 0.97, 0.925), gold, tip)
    return shade(base, d["S"], c(0.46, 0.46, 0.74)), None


def p_prism(d):
    t = np.clip((d["X"] - 0.2) / 5.4 + 0.12 * d["uu"], 0, 1)
    base = np.where((t < 0.5)[..., None], lerp(c(1.0, 0.74, 0.89), c(0.83, 0.77, 1.0), t * 2),
                    lerp(c(0.83, 0.77, 1.0), c(0.64, 0.87, 1.0), t * 2 - 1))
    base = lerp(base, c(1, 1, 1), 0.35 * (1 - sm(0.0, 0.35, d["rel"])))            # opal sheen along each shaft
    tip = np.maximum(d["kw"], 0.45) * sm(0.6, 0.92, d["uu"])
    rainbow = hsv((0.93 + 0.55 * t + 0.25 * d["uu"]) % 1.0, 0.62, 1.0)
    base = lerp(base, rainbow, tip)
    return shade(base, d["S"], c(0.62, 0.50, 0.86)), 1 - 0.4 * tip                  # see-through rainbow tips


def p_thunder(d):
    base = lerp(c(0.07, 0.11, 0.34), c(0.20, 0.38, 0.93), 0.3 + 0.7 * sm(0.05, 0.85, d["ur"]))
    base = lerp(base, c(0.30, 0.70, 1.0), 0.30 * (1 - sm(0.0, 0.28, d["ad"])))       # glow around the veins
    tip = np.maximum(d["kw"], 0.4) * sm(0.62, 0.9, d["uu"])
    base = lerp(base, c(0.70, 0.95, 1.0), tip)
    rgb = shade(base, d["S"], c(0.20, 0.22, 0.52))
    vein = (1 - sm(0.025, 0.09, d["ad"])) * sm(0.04, 0.15, d["ur"]) * sm(1.0, 0.86, d["ur"])
    return lerp(rgb, c(0.40, 1.0, 1.0), 0.95 * vein), None


def p_aero(d):
    base = lerp(c(0.36, 0.42, 0.54), c(0.95, 0.965, 0.99), sm(0.1, 0.5, d["kw"]))   # white flight plates, slate coverts
    base = lerp(base, c(1, 1, 1), 0.25 * (1 - sm(0.0, 0.18, d["ad"])))              # raised ridge along each plate
    base = base * (1 - 0.35 * (1 - sm(0.0, 0.012, np.abs(d["ur"] - 0.42))))[..., None]   # panel seam
    rgb = shade(base, d["S"], c(0.40, 0.45, 0.62))
    trim = sm(0.80, 0.92, d["rel"]) * sm(0.15, 0.3, d["ur"])
    return lerp(rgb, c(0.22, 0.90, 1.0), trim), None


def p_lunar(d):
    base = lerp(c(0.56, 0.69, 1.0), c(0.84, 0.78, 1.0), 0.6 * sm(0.3, 0.9, d["ur"]))
    base = base * (0.95 + 0.08 * (np.floor(d["ur"] * 6) % 2))[..., None]            # crystal facets
    base = lerp(base, c(1, 1, 1), 0.25 * sm(0.5, 1.0, d["rel"]))                    # bright facet edge
    base = lerp(base, c(0.92, 1.0, 1.0), 0.55 * (1 - sm(0.0, 0.22, d["ad"])))       # glowing core
    tip = np.maximum(d["kw"], 0.5) * sm(0.65, 0.95, d["uu"])
    base = lerp(base, c(0.36, 0.48, 1.0), 0.85 * tip)
    rgb = shade(base, d["S"], c(0.40, 0.46, 0.82))
    return lerp(rgb, c(0.86, 0.98, 1.0), 0.6 * sm(0.72, 0.98, d["rel"])), None      # glowing shard edges along the gaps


def p_galaxy(d):
    X, Z = d["X"], d["Z"]
    n = fbm(X * 0.55, Z * 0.55, 3)
    n2 = fbm(X * 1.3 + 7, Z * 1.3, 9)
    neb = np.where((n < 0.5)[..., None], lerp(c(0.12, 0.05, 0.30), c(0.46, 0.16, 0.80), sm(0.25, 0.5, n)),
                   lerp(c(0.46, 0.16, 0.80), c(0.95, 0.38, 0.84), sm(0.5, 0.72, n)))
    neb = lerp(neb, c(0.25, 0.42, 1.0), 0.55 * sm(0.55, 0.75, n2))
    cell = 0.22
    cx, cz = np.floor(X / cell), np.floor(Z / cell)
    r = R.hsh(cx, cz, 5)
    sx, sz = (cx + 0.2 + 0.6 * R.hsh(cx, cz, 6)) * cell, (cz + 0.2 + 0.6 * R.hsh(cx, cz, 7)) * cell
    star = (r < 0.12) * sm(0.03 + 0.02 * (r < 0.03), 0.0, np.hypot(X - sx, Z - sz))
    rgb = neb * (0.62 + 0.38 * d["S"])[..., None]
    rgb = lerp(rgb, c(1, 1, 1), star)
    frame = np.maximum((1 - sm(0.05, 0.11, d["ad"])) * sm(0.03, 0.1, d["ur"]), sm(0.80, 0.92, d["rel"]))
    gold = shade(lerp(c(1.0, 0.84, 0.38), c(0.86, 0.55, 0.13), d["uu"]), d["S"], c(0.55, 0.36, 0.30))
    return lerp(rgb, gold, frame), None


PLATE = {k: dict(t0=0.80, tp=0.30, split=0.0, rag=0.0, em=None) for k in "PSCc"}
SHARD = {k: dict(t0=0.18, tp=1.0, split=0.0, rag=0.0, em=None, wo=BASE_KINDS[k]["wo"] * 0.62,
                 wi=BASE_KINDS[k]["wi"] * 0.62) for k in "PSCc"}
TIERS = {
    "FeatherStarter": dict(paint=p_starter, gamma=1.5),
    "PrismFeathers": dict(paint=p_prism, gamma=1.35),
    "ThunderWings": dict(paint=p_thunder, gamma=1.7, bolt=0.9, kinds={"P": dict(tp=1.5), "S": dict(tp=1.4)}),
    "AeroJets": dict(paint=p_aero, gamma=1.4, barb=0.0, kinds=PLATE),
    "LunarShards": dict(paint=p_lunar, gamma=1.5, barb=0.25, kinds=SHARD),
    "GalaxyWings": dict(paint=p_galaxy, gamma=1.4),
}


# ------------------------------------------------------------------------------------------------ Blender side

def use_gpu():
    import bpy
    try:
        pr = bpy.context.preferences.addons["cycles"].preferences
        for t in ("OPTIX", "CUDA"):
            try:
                pr.compute_device_type = t
                pr.get_devices()
            except Exception:
                continue
            if any(dv.type == t for dv in pr.devices):
                for dv in pr.devices:
                    dv.use = dv.type == t
                return "GPU"
    except Exception:
        pass
    return "CPU"


def data_image(name):
    import bpy
    im = bpy.data.images.new(name, TEX, TEX, alpha=True, float_buffer=True)
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(np.zeros(TEX * TEX * 4, np.float32))
    return im


def emit_material(name, img=None):
    """emission of a data image (Non-Color), or of the flat wing-plane position when img is None"""
    import bpy
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    em = nt.nodes.new("ShaderNodeEmission")
    if img is not None:
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = img
        tx.interpolation = "Closest"
        nt.links.new(tx.outputs["Color"], em.inputs["Color"])
    else:
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        ma = nt.nodes.new("ShaderNodeVectorMath")
        ma.operation = "MULTIPLY_ADD"
        ma.inputs[1].default_value = (1 / 8.0, 0.0, 1 / 9.6)
        ma.inputs[2].default_value = (1.2 / 8.0, 0.0, 2.6 / 9.6)
        nt.links.new(geo.outputs["Position"], ma.inputs[0])
        nt.links.new(ma.outputs[0], em.inputs["Color"])
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def pixels(img):
    a = np.empty(TEX * TEX * 4, np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(TEX, TEX, 4)


def dilate(arr, mask, n=10):
    """spread values of mask pixels into the rest, n pixels deep (cutout edges keep a sensible colour for mips)"""
    arr, m = arr.copy(), mask.copy()
    for _ in range(n):
        acc, cnt = np.zeros_like(arr), np.zeros(m.shape, np.float32)
        for sh in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            mm = np.roll(m, sh, (0, 1))
            acc += np.roll(arr, sh, (0, 1)) * mm[..., None]
            cnt += mm
        new = ~m & (cnt > 0)
        arr[new] = acc[new] / cnt[new][:, None]
        m = m | new
    return arr


def build(tid, cfg, prev):
    import bpy
    R.reset()
    os.makedirs(R.OUT, exist_ok=True)
    M.DEVICE = use_gpu()
    R.KINDS = copy.deepcopy(BASE_KINDS)
    for k, o in cfg.get("kinds", {}).items():
        R.KINDS[k].update(o)
    R.BARB, R.BOLT = cfg.get("barb", 1.0), cfg.get("bolt", 0.0)
    for k, v in NEUTRAL.items():
        setattr(R, k, v)
    R.GOLD_A = R.GOLD_B = NEUTRAL["WARM"]
    # high poly with the neutral grey atlas (shading bake) and the data atlases (EMIT bakes)
    grey = R.np_to_image(R.make_atlas(hp=True), tid + "_grey", os.path.join(R.OUT, "_grey.png"))
    dat = np.zeros((TEX, TEX, 6), np.float32)
    for name, (kind, (x0, y0, x1, y1), seed) in R.SLOTS.items():
        dat[y0:y1, x0:x1] = R.paint(kind, x1 - x0, y1 - y0, seed, data=True)
    srcA, srcB = data_image("srcA"), data_image("srcB")
    srcA.pixels.foreach_set(np.concatenate([dat[..., :3], np.ones((TEX, TEX, 1))], 2).astype(np.float32).ravel())
    srcB.pixels.foreach_set(np.concatenate([dat[..., 3:6], np.ones((TEX, TEX, 1))], 2).astype(np.float32).ravel())
    feathers = R.layout(nP=11, nS=13, nT=4, cov=(20, 19, 16, 16), jitter=1.0, seed=11)
    verts, faces, uvs = [], [], []
    for f in feathers:
        M.hp_feather(f, verts, faces, uvs, nu=72 if R.BOLT else 36)
    hp = R.mesh_object("HighPoly", verts, faces, uvs)
    hm = bpy.data.materials.new("hp")
    hm.use_nodes = True
    nt = hm.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    df = nt.nodes.new("ShaderNodeBsdfDiffuse")
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = grey
    nt.links.new(tx.outputs["Color"], df.inputs["Color"])
    nt.links.new(df.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    hp.data.materials.append(hm)
    # shell + bakes
    sv, sf, su, sinfo = M.shell(feathers, hp)
    low = R.mesh_object("WingL", sv, sf, su)
    shade_img = bpy.data.images.new(tid + "_shade", TEX, TEX, alpha=False)
    shade_img.colorspace_settings.name = "sRGB"
    shade_img.pixels.foreach_set(np.tile(np.array([0.93, 0.9, 0.85, 1.0], np.float32), TEX * TEX))
    mat = R.tex_material(tid + "_mat", shade_img, alpha_clip=True)
    low.data.materials.append(mat)
    ltx = [n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE"][0]
    M.sky_world()
    M.bake(hp, low, shade_img, sinfo["n_front_verts"])
    outs = {}
    for key, m in (("A", emit_material("emA", srcA)), ("B", emit_material("emB", srcB)), ("P", emit_material("emP"))):
        hp.data.materials[0] = m
        outs[key] = data_image("bake" + key)
        ltx.image = outs[key]
        M.bake(hp, low, outs[key], sinfo["n_front_verts"], kind="EMIT", samples=16)
    hp.data.materials[0] = hm
    # paint
    sh, A, B, P = pixels(shade_img), pixels(outs["A"]), pixels(outs["B"]), pixels(outs["P"])
    cov = B[..., 2]
    hit = cov > 0.5
    A, B, P = (dilate(x, hit) for x in (A, B, P))
    front = np.zeros(hit.shape, bool)
    front[:, :int(0.70 * TEX)] = True
    lum = sh[..., :3].max(-1)
    k = 0.98 / max(float(np.percentile(lum[hit & front], 97)), 1e-3)
    kb = 0.95 / max(float(np.percentile(lum[hit & ~front], 97)), 1e-3) if (hit & ~front).any() else k
    S = np.clip(lum * np.where(front, k, kb), 0, 1) ** cfg["gamma"]
    S = np.where(front, S, 1 - (1 - S) * 0.55)                    # the rarely seen underside stays lighter
    S = dilate(S[..., None], hit)[..., 0]
    d = dict(uu=A[..., 0], ad=A[..., 1], rel=A[..., 2], kw=B[..., 0], ur=B[..., 1],
             X=P[..., 0] * 8.0 - 1.2, Z=P[..., 2] * 9.6 - 2.6, S=S)
    rgb, am = cfg["paint"](d)
    alpha = sm(0.35, 0.65, cov) * (1.0 if am is None else am)
    out = np.concatenate([np.clip(rgb, 0, 1), alpha[..., None]], 2)
    png = os.path.join(R.OUT, tid + "_tex.png")
    final = R.np_to_image(out, tid + "_tex", png)
    ltx.image = final
    for im in (shade_img, srcA, srcB, *outs.values()):
        bpy.data.images.remove(im)
    os.remove(os.path.join(R.OUT, "_grey.png"))
    # pose, mirror, export
    for ob in (low, hp):
        for v in ob.data.vertices:
            v.co = R.to_world(v.co.x, v.co.y, v.co.z)
        ob.data.update()
    wr = R.mirror_copy(low, "WingR")
    hp.hide_render = True
    hp.hide_set(True)
    notes = ("%s: baked shell (real_m4 pipeline) from %d modelled feathers (%d tris); shell %d tris a side; Cycles "
             "DIFFUSE shading + 3 EMIT data passes painted in numpy; alpha where no feather lies under the shell."
             % (tid, len(feathers), R.tris(hp), sinfo["tris_per_side"]))
    info = R.export([low, wr], tid, True, png, notes, extra=dict(tier=tid, shell=sinfo, bake_gain=round(k, 3),
                    device=M.DEVICE, coverage=round(float(hit[front].mean()), 3)))
    if prev:
        R.render_views(tid, [low, wr], views=("back", "back34", "front"))
    return info


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ids = [a for a in argv if a in TIERS] or list(TIERS)
    for tid in ids:
        info = build(tid, TIERS[tid], "noprev" not in argv)
        print("TIER", tid, info["total_tris"], info["tris"])


if __name__ == "__main__":
    main()
