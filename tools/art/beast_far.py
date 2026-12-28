"""The far twin of every creature: all its parts in one mesh of 2,500 triangles at most in the same colours, the same in greys for the rare
colours, and its glowing parts as a second small mesh. PetVisualController shows it where the parts can no longer be told apart. Inside lie a few bones: its
legs, its wings, its tail, so that it walks and flies out there, too (PetVisualController swing).
    python tools/art/turn.py tools/art/beast_far.py <Id ...|all> [again] [look=<png>] [from=<folder>]
One that folds its wings on the ground gets a second set with closed wings (FarShut, Grey_FarShut, FarShutGlow).
Reads <folder>/<Id>.glb (the look in the game, or the one after from=), writes <folder>/far/<Id>.glb (meshes Far, Grey_Far, FarGlow) and .json (their places and
sizes as in the JSON of the creature, the glow's colour, the hash of the model it was made from). Skips what is up to date.
look = a picture: every creature, its far twin and that twin's greys side by side."""
import glob
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(1, os.path.dirname(sys.path[0]))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import creature_bones as B  # noqa: E402
import relight as R  # noqa: E402

DIR = str(B.look())
OUT = os.path.join(DIR, "far")
MOST, GLOW = 2500, 300                      # triangles
MOVES = re.compile(r"^(Leg[FHMN]?[LR]|Wing[LR]|Tail)$")                # what gets a bone


def surfaces(path, kinds, bone, move=None):
    """bone = part -> its bone's number, move = what closes its wings -> {body: [(corners of each triangle, colours, greys, bones)], glow: ...}, in the file's own space"""
    j, blob = R.read(path)
    place = {j["meshes"][n["mesh"]]["name"]: np.array(n.get("translation", (0, 0, 0))) for n in j["nodes"] if "mesh" in n}
    meshes = {m["name"]: m["primitives"] for m in j["meshes"]}
    out = {"body": [], "glow": []}
    for name, prims in meshes.items():
        kind = kinds.get(name)
        if kind not in ("part", "face", "glow"):
            continue
        for i, q in enumerate(prims):
            at, f = q["attributes"], R.get(j, blob, q["indices"]).astype(int).reshape(-1, 3)
            v = R.get(j, blob, at["POSITION"]) + place[name]
            if move:
                v = move(name, v * (-1, 1, -1)) * (-1, 1, -1)
            c = R.get(j, blob, at["COLOR_0"])[:, :3] if "COLOR_0" in at else np.ones((len(v), 3))
            if "Grey_" + name in meshes:
                g = R.get(j, blob, meshes["Grey_" + name][i]["attributes"]["COLOR_0"])[:, :3]
            else:                           # an eye or a mouth keeps its light and dark
                g = np.repeat(c @ np.array([[.3], [.59], [.11]]), 3, 1)
            out["glow" if kind == "glow" else "body"].append((v[f], c[f], g[f], np.full(len(f), bone[name])))
    return out


def islands(f, n):
    """which piece each triangle belongs to"""
    up = np.arange(n)

    def top(i):
        while up[i] != i:
            up[i] = up[up[i]]
            i = up[i]
        return i
    for a, b, c in f:
        a, b, c = top(a), top(b), top(c)
        up[b] = up[a] = up[c] = min(a, b, c)
    return np.array([top(i) for i in f[:, 0]])


SPOTS = np.array([(1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4), (2, 2, 1), (1, 2, 2), (2, 1, 2)], float)
SPOTS /= SPOTS.sum(1, keepdims=True)


def small(tris, cols, greys, own, most, high, skin_deep=0):
    """one welded mesh, its smallest pieces gone, brought down to `most` triangles -> corners, colours, greys and bones of each triangle. skin_deep = first drawn anew as
    one closed skin of so fine a grain: the layers of the blocky look meet without sharing corners, and brought down as they are they tear"""
    skin, tint = BVHTree.FromPolygons([Vector(p) for p in tris.reshape(-1, 3)], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(tris))]), (cols.mean(1), greys.mean(1))
    key, f = np.unique(np.round(tris.reshape(-1, 3) / (high * 4e-4)).astype(int), axis=0, return_inverse=True)
    v, f = key * high * 4e-4, f.reshape(-1, 3)
    good = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])
    f = f[good]
    piece = islands(f, len(v))
    ids, piece = np.unique(piece, return_inverse=True)
    lo, hi = np.full((len(ids), 3), 9e9), np.full((len(ids), 3), -9e9)
    for k in range(3):
        np.minimum.at(lo, piece, v[f[:, k]])
        np.maximum.at(hi, piece, v[f[:, k]])
    big = np.sort(hi - lo, 1)
    worth = big[:, 2] * big[:, 1]           # how much of the picture it can cover
    keep = np.zeros(len(ids), bool)
    keep[np.argsort(-worth)[:most // 25]] = True
    keep &= big[:, 2] > high * .03
    if not keep.any():
        keep[np.argmax(worth)] = True
    on = keep[piece] | (skin_deep > 0)      # (each layer is a piece of its own there)
    f = f[on]
    me = bpy.data.meshes.new("far")
    me.from_pydata(v.tolist(), [], f.tolist())
    ob = bpy.data.objects.new("far", me)
    bpy.context.scene.collection.objects.link(ob)
    if skin_deep:
        m = ob.modifiers.new("r", "REMESH")
        m.mode, m.voxel_size = "VOXEL", skin_deep
        new = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        new.calc_loop_triangles()
        nv, nf = np.array([x.co for x in new.vertices]), np.array([t.vertices for t in new.loop_triangles])
        ob.to_mesh_clear()
        ob.modifiers.clear()
        near = BVHTree.FromPolygons(nv.tolist(), nf.tolist())
        lost = f[[near.find_nearest(Vector(q))[3] > 1.5 * skin_deep for q in v[f].mean(1)]]     # what is open somewhere, like a tube without ends, does not come through: it stays as it was
        f, v = np.r_[nf, lost + len(nv)], np.r_[nv, v]
        ob.data = me = bpy.data.meshes.new("far")
        me.from_pydata(v.tolist(), [], f.tolist())
    if len(f) > most:
        m = ob.modifiers.new("d", "DECIMATE")
        m.ratio, m.use_collapse_triangulate = most / len(f), True
    done = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    done.calc_loop_triangles()
    p = np.array([x.co for x in done.vertices])[np.array([t.vertices for t in done.loop_triangles])]
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    eye = np.einsum("sk,tkc->tsc", SPOTS, p) + n[:, None] * high * .02      # from just outside: what one sees there of the creature, not what lies under it
    hit = np.array([skin.find_nearest(Vector(q))[2] for q in eye.reshape(-1, 3)]).reshape(len(p), -1)
    out = [p] + [np.repeat(c[hit].mean(1)[:, None], 3, 1) for c in tint]     # one colour a facet, as the creature has it
    if skin_deep:                           # large facets over small layers: one of the colours there, a mixture of them looks dirty
        got = [c[hit] for c in tint]
        best = np.linalg.norm(got[0] - np.median(got[0], 1, keepdims=True), axis=2).argmin(1)
        out = [p] + [np.repeat(c[np.arange(len(p)), best][:, None], 3, 1) for c in got]
    out.append(own[[skin.find_nearest(Vector(q))[2] for q in p.reshape(-1, 3)]])
    ob.to_mesh_clear()
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    return out


def folds(pid):
    """how its wings close, as WingFolds has it today: another fold needs another twin"""
    row = [x for x in open(B.ROOT / "src/client/Pets/WingFolds.luau", encoding="utf-8") if x.startswith("\t%s = " % pid)]
    return hashlib.sha256(row[0].encode()).hexdigest()[:16] if row else None


def make(pid):
    path = os.path.join(DIR, pid + ".glb")
    d = json.load(open(os.path.join(DIR, pid + ".json"), encoding="utf-8"))
    kinds, parts = {p["name"]: p["kind"] for p in d["parts"]}, {p["name"]: p for p in d["parts"]}
    size = {}
    for q in d["parts"]:
        if q["kind"] == "glow":
            size[tuple(q["glow_color"])] = size.get(tuple(q["glow_color"]), 0) + q["bbox_size_roblox"][1] * max(q["bbox_size_roblox"][0], q["bbox_size_roblox"][2])
    lamp = max(size, key=size.get) if size else None
    for q in d["parts"]:                    # the twin has one light: what shines in another colour (dark eyes beside a halo) is painted on
        if q["kind"] == "glow" and tuple(q["glow_color"]) != lamp:
            kinds[q["name"]] = "face"
    if d.get("uv", "").startswith("mottle"):    # the black frames of drawn eyes grow to patches on so few triangles: only the light of the eyes goes along
        kinds = {n: k for n, k in kinds.items() if not (k == "face" and re.match("Eye[LR]", n) and n + "Glow" in kinds)}
    bones = ["Body"] + [p["name"] for p in d["parts"] if MOVES.match(p["name"])]
    bone = {}
    for n in parts:
        up = n
        while up and up not in bones:
            up = parts[up]["parent"]
        bone[n] = bones.index(up) if up else 0
    j = {"asset": {"version": "2.0", "generator": "beast_far"}, "scene": 0, "scenes": [{"nodes": []}], "nodes": [], "meshes": [], "accessors": [], "bufferViews": [], "buffers": [], "skins": [],
         "materials": [{"name": "vc", "pbrMetallicRoughness": {"metallicFactor": 0, "roughnessFactor": .5}}]}
    blob, info = bytearray(), {"made_from": hashlib.sha256(open(path, "rb").read()).hexdigest()[:16], "folds": folds(pid), "meshes": {}, "bones": {b: parts[b]["pivot_roblox"] for b in bones}}

    mottled = d.get("uv", "").startswith("mottle")      # the shared picture lies on it as on the creature (beasts_voxel/_finish.py save): without it the twin is lighter

    def add(name, p, c, own):
        n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
        long = np.linalg.norm(n, axis=1)
        p, c, own, n = p[long > 1e-12], c[long > 1e-12], own.reshape(-1, 3)[long > 1e-12], n[long > 1e-12] / long[long > 1e-12, None]
        v = p.reshape(-1, 3)
        lo, hi = v.min(0), v.max(0)
        mid = (lo + hi) / 2
        at = {"POSITION": R.put(j, blob, v - mid, 5126, "VEC3", 34962), "NORMAL": R.put(j, blob, np.repeat(n, 3, 0), 5126, "VEC3", 34962),
              "COLOR_0": R.put(j, blob, np.clip(c.reshape(-1, 3), 0, 1), 5126, "VEC3", 34962),
              "JOINTS_0": R.put(j, blob, np.c_[own.reshape(-1, 1), np.zeros((len(v), 3))], 5121, "VEC4", 34962), "WEIGHTS_0": R.put(j, blob, np.tile((1., 0, 0, 0), (len(v), 1)), 5126, "VEC4", 34962)}
        if mottled and not name.endswith("Glow"):
            uv, ax = np.zeros((len(p), 3, 2)), np.abs(n).argmax(1)              # the file's x, y, z are the creature's x, up, back to front
            for i, (u, w, turn) in enumerate(((2, 1, (-1, -1)), (0, 2, (1, 1)), (0, 1, (1, -1)))):
                uv[ax == i] = p[ax == i][:, :, [u, w]] * turn / (.9 * d["height"]) + ((0, 0), (.74, .42), (.37, .21))[i]
            at["TEXCOORD_0"] = R.put(j, blob, uv.reshape(-1, 2), 5126, "VEC2", 34962)
        inv = np.tile(np.eye(4), (len(bones), 1, 1))
        inv[:, :3, 3] = mid - pivot
        j["skins"].append({"name": "A_" + name, "joints": joints, "inverseBindMatrices": B.put(j, blob, inv.transpose(0, 2, 1).ravel(), 5126, "MAT4")})
        j["meshes"].append({"name": name, "primitives": [{"attributes": at, "indices": R.put(j, blob, np.arange(len(v)).reshape(-1, 1), 5125, "SCALAR", 34963), "material": 0}]})
        j["nodes"].append({"mesh": len(j["meshes"]) - 1, "name": name, "translation": mid.tolist(), "skin": len(j["skins"]) - 1})
        arm.append(len(j["nodes"]) - 1)
        info["meshes"][name] = {"center": [round(float(x), 4) for x in (-mid[0], mid[1], -mid[2])], "size": [round(float(x), 4) for x in hi - lo], "tris": len(p)}
    for name, move in (("Far", None), ("FarShut", B.closed(pid, B.look()))):
        if name == "FarShut" and not move:
            continue
        pivot = np.array([parts[b]["pivot_roblox"] for b in bones], float) * (-1, 1, -1)
        joints, arm = list(range(len(j["nodes"]), len(j["nodes"]) + len(bones))), [len(j["nodes"])]
        j["nodes"] += [{"name": f"{name}_{b if i else 0}", "translation": (pivot[i] - pivot[0] * (i > 0)).tolist(), **({"children": joints[1:]} if not i and joints[1:] else {})} for i, b in enumerate(bones)]
        s = surfaces(path, kinds, bone, move)
        p, c, g, own = small(*(np.concatenate(x) for x in zip(*s["body"])), MOST, d["height"], d["height"] / 90 if mottled else 0)
        add(name, p, c, own)
        add("Grey_" + name, p, g, own)
        if s["glow"]:
            p, _, _, own = small(*(np.concatenate(x) for x in zip(*s["glow"])), GLOW, d["height"])
            add(name + "Glow", p, np.ones_like(p), own)
        j["nodes"].append({"name": "A_" + name, "children": arm})      # Roblox wants a skin's meshes and its first joint under one node
        j["scenes"][0]["nodes"].append(len(j["nodes"]) - 1)
    if s["glow"]:
        info["glow_color"] = lamp
    j["buffers"] = [{"byteLength": len(blob)}]
    os.makedirs(OUT, exist_ok=True)
    R.write(os.path.join(OUT, pid + ".glb"), j, blob)
    json.dump(info, open(os.path.join(OUT, pid + ".json"), "w"), indent=1)
    print("FAR", pid, d["tris"], "->", *(f"{n} {m['tris']}" for n, m in info["meshes"].items()), flush=True)


def fresh(pid):
    f = os.path.join(OUT, pid + ".json")
    if not os.path.exists(f):
        return False
    d = json.load(open(f))
    return d["made_from"] == hashlib.sha256(open(os.path.join(DIR, pid + ".glb"), "rb").read()).hexdigest()[:16] and d.get("folds") == folds(pid) and "bones" in d


def look(ids, png):
    import beast_facets as F
    F.stage()
    F.OUT = DIR
    for r, pid in enumerate(ids):
        root, _, d = F.load(pid)
        root.location = Vector((0, r * 14, 0))
        info = json.load(open(os.path.join(OUT, pid + ".json")))
        for i, grey in enumerate((False, True)):
            was = set(bpy.data.objects)
            bpy.ops.import_scene.gltf(filepath=os.path.join(OUT, pid + ".glb"))
            new = [o for o in bpy.data.objects if o not in was]
            for o in new:                       # off its bones
                at, o.parent = o.matrix_world.copy(), None
                o.matrix_world = at
                o.modifiers.clear()
            for o in new:
                name = o.name.split(".")[0]
                if o.type != "MESH" or "Far" not in name or "Shut" in name or name == ("Far" if grey else "Grey_Far"):
                    bpy.data.objects.remove(o)
                    continue
                o.location += Vector((13 * (i + 1), r * 14, 0))
                o.data.materials.clear()
                o.data.materials.append(F.S.flat_mat(info["glow_color"], 1.5, "glow") if name == "FarGlow" else F.S.vc_mat(o.data.color_attributes[0].name))
    n = len(ids)
    F.camera((13, (n - 1) * 7, 3), 24 + 6 * n, 24, 8, 1500, 300 + 170 * n)
    F.save(F.shoot(), png)


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    png = next((x[5:] for x in a if x.startswith("look=")), None)
    ids = [x for x in a if x not in ("again", "all") and not x.startswith(("look=", "from="))]
    if "all" in a:
        ids = sorted(os.path.basename(f)[:-4] for f in glob.glob(os.path.join(DIR, "*.glb")))
    if not ids:
        sys.exit(__doc__)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    for pid in ids:
        if "again" in a or not fresh(pid):
            make(pid)
    if png:
        look(ids, png)


if __name__ == "__main__":
    main()
