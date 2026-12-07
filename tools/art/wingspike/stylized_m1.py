"""WingSpike M1 "Sculpted feathers" -> assets/models/WingSpike/StyFeathers.glb (throwaway spike, 2026-12-07).

Every feather is its own smooth lofted mesh (tent cross-section with a flat underside: soft centre ridge = rachis,
gentle cross-curve, slight roll so each feather lies on its neighbour like a shingle, lengthwise curl toward the back,
slight in-plane bend toward the wing tip). Feathers are placed from the shared wing skeleton (wingskel.py) in three
overlapping rows hung under a smooth leading-edge arm (refs A / E both have one): coverts (short, rounded, on top),
secondaries (medium) and primaries (long, fanned at the tip, bottom layer). Widths are solved from the neighbour
spacing so rows never open gaps. Vertex colours: warm white, lilac-grey toward roots, edges and underside, gold
primary tips.

  blender -b --factory-startup -P tools/art/wingspike/stylized_m1.py
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wingskel as W

# row: feather count, s range on the bone, length = full flight length x L(s) + add, start offset along the feather
# (- = above the bone), dorsal layer w, (t, half-width factor) stations (factor 0 = a point)
ROWS = [
    dict(name="primaries", n=13, s=(0.0, 1.0), L=lambda s: 1.0, start=0.0, w=0.0,
         st=[(0, 0.5), (0.3, 0.85), (0.6, 1.0), (0.8, 0.92), (0.91, 0.68), (0.97, 0.36), (1, 0)], gold=True),
    dict(name="secondaries", n=9, s=(0.04, 0.95), L=lambda s: W.keys([(0, 0.56), (1, 0.46)], s),
         start=0.0, w=0.16, st=[(0, 0.55), (0.5, 0.95), (0.82, 0.85), (0.95, 0.5), (1, 0)], gold=False),
    dict(name="coverts", n=8, s=(0.06, 0.9), L=lambda s: 0.2, add=0.6,
         start=0.0, w=0.32, st=[(0, 0.6), (0.45, 1.0), (0.75, 0.9), (0.92, 0.58), (1, 0)], gold=False),
]
ARM = dict(n=10, w=0.44, rp=[(0, 0.42), (0.12, 0.36), (0.45, 0.42), (0.8, 0.3), (1, 0.14)], rd=[(0, 0.3), (0.12, 0.24), (0.45, 0.26), (1, 0.1)])
STAGGER = 0.028   # proximal feather sits this much above the next one in its row
ROLL = 0.3        # distal edge raised, proximal edge lowered (shingle stacking)
CROSS = 0.08      # edges dropped relative to the centre
CURL = 0.04       # lengthwise curl toward the back, x length
BEND = 0.05       # in-plane bend toward the wing tip, x length
OVERLAP = 1.22    # width / neighbour spacing


def centre(P0, d, a, L, t):
    return (P0[0] + d[0] * L * t + a[0] * BEND * L * t * t, P0[1] + d[1] * L * t + a[1] * BEND * L * t * t)


def layout(row):
    """feathers of one row: [root, direction, across, length, half-width]"""
    n, (s0, s1) = row["n"], row["s"]
    fs = []
    for k in range(n):
        s = s0 + (s1 - s0) * k / (n - 1)
        b, d, L = W.flight(s)
        a = (-d[1], d[0])                       # across, toward the next feather (larger s)
        L = L * row["L"](s) + row.get("add", 0.0)
        fs.append([(b[0] + d[0] * row["start"], b[1] + d[1] * row["start"]), d, a, L, 0.0])
    # half-width: cover OVERLAP x the larger neighbour gap at every station up to t = 0.82
    for k, f in enumerate(fs):
        need = 0.0
        for t, fac in row["st"]:
            if fac <= 0 or t > 0.82:
                continue
            c = centre(*f[:4], t)
            gaps = [math.dist(c, centre(*fs[j][:4], t)) for j in (k - 1, k + 1) if 0 <= j < n]
            need = max(need, OVERLAP * 0.5 * max(gaps) / fac)
        f[4] = max(0.25, min(0.8, need))
    return fs


def colour(gold, kind, t):
    """sRGB for one feather vertex: kind in under (proximal edge, tucked under the neighbour) / over (distal edge, lying
    on the next feather) / top (rachis ridge) / point. The dark tucked edge beside the bright lying edge draws the
    separation line; the root shade starts where the row above ends."""
    shade = (1 - W.smooth(0.15, 0.62, t)) * 0.5 + {"under": 0.5, "over": 0.0, "top": 0.04, "point": 0.1}[kind]
    c = W.mix(W.WHITE, W.LILAC, min(shade, 0.85))
    if gold:
        c = W.mix(c, W.GOLD_D if kind == "under" else W.GOLD, W.smooth(0.8, 0.9, t))
    return c


def build():
    import bpy, bmesh
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bm = bmesh.new()
    col = bm.loops.layers.float_color.new("Col")
    vcol = {}

    def vert(u, v, w, c):
        q = bm.verts.new(W.to3d(u, v, w))
        vcol[q] = c
        return q

    def loft(rings, cap_root):
        """rings: lists of 1 (a point) or m verts in loop order"""
        for r0, r1 in zip(rings, rings[1:]):
            if len(r0) > 1 and len(r1) > 1:
                m = len(r0)
                for j in range(m):
                    bm.faces.new((r0[j], r0[(j + 1) % m], r1[(j + 1) % m], r1[j]))
            else:
                ring, p = (r0, r1[0]) if len(r1) == 1 else (r1, r0[0])
                for j in range(len(ring)):
                    bm.faces.new((ring[j], ring[(j + 1) % len(ring)], p))
        if cap_root and len(rings[0]) > 1:
            bm.faces.new(rings[0])

    for row in ROWS:
        for k, (P0, d, a, L, hw) in enumerate(layout(row)):
            rings = []
            for t, fac in row["st"]:
                c = centre(P0, d, a, L, t)
                w = row["w"] - k * STAGGER + CURL * L * t * t
                if fac <= 0:
                    rings.append([vert(c[0], c[1], w, colour(row["gold"], "point", t))])
                    continue
                h = hw * fac
                # tent section: left edge, ridge (rachis), right edge; the underside is the flat left-right face
                rings.append([vert(c[0] - a[0] * h, c[1] - a[1] * h, w - (ROLL + CROSS) * h, colour(row["gold"], "under", t)),
                              vert(c[0], c[1], w + 0.05 * (1 - 0.5 * t), colour(row["gold"], "top", t)),
                              vert(c[0] + a[0] * h, c[1] + a[1] * h, w + (ROLL - CROSS) * h, colour(row["gold"], "over", t))])
            loft(rings, True)

    # leading-edge arm: an elliptic tube along the bone, flattened into the wing plane, pointed at both ends
    rings = []
    n = ARM["n"]
    for i in range(-1, n + 1):
        s = min(1.0, max(0.0, i / (n - 1)))
        b0, b1 = W.bone(max(0.0, s - 0.01)), W.bone(min(1.0, s + 0.01))
        tg = (b1[0] - b0[0], b1[1] - b0[1])
        tl = math.hypot(*tg)
        tg = (tg[0] / tl, tg[1] / tl)
        up = (-tg[1], tg[0])                    # in-plane, away from the feathers
        b = W.bone(s)
        if i in (-1, n):                        # end points beyond the bone ends
            e = -0.34 if i < 0 else 0.3
            rings.append([vert(b[0] + tg[0] * e, b[1] + tg[1] * e, ARM["w"], W.WHITE)])
            continue
        rp, rd = W.keys(ARM["rp"], s), W.keys(ARM["rd"], s)
        ring = []
        for j in range(6):
            th = 2 * math.pi * j / 6
            cu, sw = math.cos(th), math.sin(th)
            c = W.mix(W.WHITE, W.LILAC, max(0.0, -sw) * 0.55 + max(0.0, -cu) * 0.2)
            ring.append(vert(b[0] + up[0] * rp * cu, b[1] + up[1] * rp * cu, ARM["w"] + rd * sw, c))
        rings.append(ring)
    loft(rings, False)

    for f in bm.faces:
        for lp in f.loops:
            lp[col] = W.lin(vcol[lp.vert])
    mat = bpy.data.materials.new("StyFeathers_vc")
    mat.use_nodes = True
    nt = mat.node_tree
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    nt.links.new(vc.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    nt.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.5
    obs = W.make_pair(bm, mat)
    bm.free()
    return W.export(obs, "StyFeathers", [
        "M1 sculpted feathers: each feather a separate smooth lofted mesh (tent section = soft rachis ridge, "
        "cross-curve, shingle roll, lengthwise curl) placed from the shared skeleton in wingskel.py "
        "(leading edge = bone curve, trailing edge = TRAIL curve; feather k runs bone(s) -> trail(s))",
        "rows: %s, plus a smooth leading-edge arm tube" % ", ".join("%s %d" % (r["name"], r["n"]) for r in ROWS),
        "vertex colours COLOR_0 written linear (glTF spec, like artlib); voxlib pre-encodes 1/2.2 for Roblox, apply the "
        "same if the in-game colours look too dark",
        "smooth shading, edges sharper than 50 degrees split (feather rims)"])


if __name__ == "__main__":
    build()
