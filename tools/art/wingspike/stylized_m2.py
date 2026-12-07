"""WingSpike M2 "Tier plates + painted texture" -> assets/models/WingSpike/StyPlates.glb (throwaway spike, 2026-12-07).

Per wing three curved plates (coverts on top, secondaries, primaries at the bottom), each one continuous sheet that
runs along the leading edge (the shared bone curve in wingskel.py) and hangs toward the trailing edge, so a plate
cannot open gaps. Each plate's trailing edge is scalloped, one rounded lobe per feather, and its top surface is a
shingle sawtooth (each feather rises toward its outer edge and drops into the next) with a cambered bulge; the
underside is a flat skin joined at the root, with a rim strip along the scallops. UVs: u = position along the span
(world units along the bone, one feather per 1/N), v = root -> tip inside the plate's band of the atlas. One painted
1024 px texture (numpy, opaque) draws the feather separation lines in the valleys, rachis lines, the root-to-tip
gradient, the tucked-edge shade and gold primary tips, so the paint lines up with the scallops by construction.

  blender -b --factory-startup -P tools/art/wingspike/stylized_m2.py
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import wingskel as W

COLS = (0.0, 0.25, 0.5, 0.75)   # columns per feather (phase p across the feather; 0 = the valley / notch)
PLATES = [   # n feathers, s range, length = flight length x L(s) + add, start along the feather, dorsal w, top rows
    dict(name="primaries", n=11, s=(0.0, 1.0), L=lambda s: 1.0, start=0.0, w=0.0, rows=(0, 0.5, 1), notch=0.15,
         band=0, gold=True),
    dict(name="secondaries", n=9, s=(0.04, 0.95), L=lambda s: W.keys([(0, 0.56), (1, 0.46)], s), start=0.0, w=0.18,
         rows=(0, 0.5, 1), notch=0.2, band=1, gold=False),
    dict(name="coverts", n=8, s=(0.0, 0.92), L=lambda s: 0.2, add=0.8, start=-0.3, w=0.36, rows=(0, 0.3, 0.65, 1),
         notch=0.28, band=2, gold=False),
]
ROLL = 0.11     # shingle sawtooth height across one feather, grows with t
BULGE = 0.06    # camber of the top skin
THICK = 0.07    # plate thickness at the trailing edge
BEND = 0.05
PAD = 0.012     # atlas band padding (v)
TEX = 1024
SAW = {0.0: -0.5, 0.25: -0.15, 0.5: 0.2, 0.75: 0.5}


def plate_grid(pl):
    """columns of one plate: list of (s, p, feather index)"""
    n, (s0, s1) = pl["n"], pl["s"]
    cols = [(s0 + (s1 - s0) * (k + p) / n, p, k) for k in range(n) for p in COLS]
    return cols + [(s1, 1.0, n - 1)]


def point(pl, s, p, t):
    """(u, v, w) of the top skin and the v of the atlas"""
    b, d, L = W.flight(s)
    a = (-d[1], d[0])
    L = L * pl["L"](s) + pl.get("add", 0.0)
    r0 = (b[0] + d[0] * pl["start"], b[1] + d[1] * pl["start"])
    sc = 1.0 - pl["notch"] * (1.0 - math.sqrt(max(0.0, 1.0 - (2 * p - 1) ** 2)))   # rounded lobe, notch at p = 0 / 1
    tl = L * sc * t
    u, v = r0[0] + d[0] * tl + a[0] * BEND * L * t * t, r0[1] + d[1] * tl + a[1] * BEND * L * t * t
    saw = SAW.get(p, -0.5)
    w = pl["w"] + ROLL * saw * t + BULGE * math.sin(math.pi * t)
    if pl["name"] == "coverts":
        w -= 0.12 * max(0.0, 1.0 - t / 0.3)          # rolled-down leading edge
    return u, v, w


def uv(pl, s, t):
    s0, s1 = pl["s"]
    b0, b1 = pl["band"] / 3.0 + PAD, (pl["band"] + 1) / 3.0 - PAD
    return ((s - s0) / (s1 - s0), b0 + (b1 - b0) * t)


def sm(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def paint():
    """RGB float array [v rows bottom-up, u] in sRGB 0..1"""
    xs = (np.arange(TEX) + 0.5) / TEX
    U, V = np.meshgrid(xs, xs)
    img = np.zeros((TEX, TEX, 3))
    white, lilac, line = np.array(W.WHITE) / 255, np.array(W.LILAC) / 255, np.array((150, 140, 188)) / 255
    gold, goldd = np.array(W.GOLD) / 255, np.array(W.GOLD_D) / 255

    def mixc(c, target, k):
        return c * (1 - k[..., None]) + target * k[..., None]
    for pl in PLATES:
        b = pl["band"]
        v0, v1 = b / 3.0 + PAD, (b + 1) / 3.0 - PAD
        tt = np.clip((V - v0) / (v1 - v0), 0, 1)
        f = U * pl["n"]
        p = f - np.floor(f)
        edge = np.minimum(p, 1 - p)
        shade = (0.2 if pl["name"] == "coverts" else 0.55) * (1 - sm(0.08, 0.55, tt))
        shade = shade + 0.32 * (1 - sm(0.0, 0.32, p))                            # tucked (proximal) side
        c = mixc(np.broadcast_to(white, (TEX, TEX, 3)).copy(), lilac, np.clip(shade, 0, 0.85))
        c = mixc(c, np.ones(3), 0.55 * sm(0.5, 0.85, p) * (1 - sm(0.9, 0.99, p)))  # lit outer side
        rach = (1 - sm(0.004, 0.012 * (1.2 - 0.7 * tt), np.abs(p - 0.5))) * sm(0.06, 0.16, tt) * (1 - sm(0.86, 0.95, tt))
        c = mixc(c, lilac, 0.55 * rach)
        if pl["gold"]:
            c = mixc(c, gold, sm(0.8, 0.86, tt))
        c = mixc(c, goldd if pl["gold"] else line, 0.75 * sm(0.95, 0.985, tt))  # lobe outline
        c = mixc(c, line, 0.9 * (1 - sm(0.012, 0.03, edge)) * sm(0.05, 0.25, tt))  # separation line in the valley
        m = (V >= b / 3.0) & (V < (b + 1) / 3.0)
        img[m] = c[m]
    return np.clip(img, 0, 1)


def build():
    import bpy, bmesh
    bpy.ops.wm.read_factory_settings(use_empty=True)
    os.makedirs(W.OUT, exist_ok=True)
    png = os.path.join(W.OUT, "StyPlates_tex.png")
    im = bpy.data.images.new("StyPlates_tex", TEX, TEX, alpha=False)
    px = np.concatenate([paint(), np.ones((TEX, TEX, 1))], axis=2)
    im.pixels.foreach_set(px.astype(np.float32).ravel())
    im.filepath_raw = png
    im.file_format = "PNG"
    im.save()

    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    face_uv = []

    def face(vs, uvs):
        f = bm.faces.new(vs)
        face_uv.append((f, uvs))

    for pl in PLATES:
        cols = plate_grid(pl)
        rows = pl["rows"]
        top, top_uv, bot, bot_uv = [], [], [], []
        for s, p, k in cols:
            colv, coluv = [], []
            for t in rows:
                colv.append(bm.verts.new(W.to3d(*point(pl, s, p, t))))
                coluv.append(uv(pl, s, t))
            top.append(colv)
            top_uv.append(coluv)
            u_, v_, w_ = point(pl, s, p, 1.0)
            bot.append(bm.verts.new(W.to3d(u_, v_, w_ - THICK)))
            bot_uv.append(uv(pl, s, 0.985))
        for i in range(len(cols) - 1):
            for j in range(len(rows) - 1):     # top skin
                face((top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]),
                     (top_uv[i][j], top_uv[i + 1][j], top_uv[i + 1][j + 1], top_uv[i][j + 1]))
            face((top[i][0], bot[i], bot[i + 1], top[i + 1][0]),
                 (top_uv[i][0], bot_uv[i], bot_uv[i + 1], top_uv[i + 1][0]))   # underside, joined at the root
            face((top[i][-1], top[i + 1][-1], bot[i + 1], bot[i]),
                 (top_uv[i][-1], top_uv[i + 1][-1], bot_uv[i + 1], bot_uv[i]))  # rim along the scallops
        for i in (0, len(cols) - 1):           # end caps
            face(tuple(top[i]) + (bot[i],), tuple(top_uv[i]) + (bot_uv[i],))
    for f, uvs in face_uv:
        for lp, q in zip(f.loops, uvs):
            lp[uvl].uv = q
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])

    mat = bpy.data.materials.new("StyPlates_tex")
    mat.use_nodes = True
    nt = mat.node_tree
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = im
    nt.links.new(tex.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    nt.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.5
    obs = W.make_pair(bm, mat)
    bm.free()
    return W.export(obs, "StyPlates", [
        "M2 tier plates: per wing 3 continuous curved plates (primaries 11, secondaries 9, coverts 8 lobes) along the "
        "shared bone curve (wingskel.py); scalloped trailing edges (one rounded lobe per feather), shingle sawtooth + "
        "camber on the top skin, flat underside joined at the root, rim strip along the scallops",
        "UV u = position along the span (world units along the bone, feather k = [k/N, (k+1)/N]), v = root->tip "
        "inside the plate's third of the atlas; texture StyPlates_tex.png (1024 px, opaque) painted with numpy: "
        "valley separation lines, rachis, root shade, tucked-edge shade, gold primary tips, lobe outline",
        "texture embedded in the GLB and saved separately; no vertex colours"], texcoords=True,
        extra={"texture": "StyPlates_tex.png"})


if __name__ == "__main__":
    build()
