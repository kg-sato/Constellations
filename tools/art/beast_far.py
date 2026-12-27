"""The far twin of every creature: all its parts in one mesh of 1,500 triangles at most in the same colours, the same in greys for the rare
colours, and its glowing parts as a second small mesh. PetVisualController shows it where the parts can no longer be told apart.
    python tools/art/turn.py tools/art/beast_far.py <Id ...|all> [again] [look=<png>]
Reads assets/models/Beasts/<Id>.glb, writes assets/models/Beasts/far/<Id>.glb (meshes Far, Grey_Far, FarGlow) and .json (their places and
sizes as in the JSON of the creature, the glow's colour, the hash of the model it was made from). Skips what is up to date.
look = a picture: every creature, its far twin and that twin's greys side by side."""
import glob
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import relight as R  # noqa: E402

DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets", "models", "Beasts")
OUT = os.path.join(DIR, "far")
MOST, GLOW = 1500, 220                      # triangles


def surfaces(path, kinds):
    """-> {body: [(corners of each triangle, colours, greys)], glow: ...}, in the file's own space"""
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
            c = R.get(j, blob, at["COLOR_0"])[:, :3] if "COLOR_0" in at else np.ones((len(v), 3))
            if "Grey_" + name in meshes:
                g = R.get(j, blob, meshes["Grey_" + name][i]["attributes"]["COLOR_0"])[:, :3]
            else:                           # an eye or a mouth keeps its light and dark
                g = np.repeat(c @ np.array([[.3], [.59], [.11]]), 3, 1)
            out["glow" if kind == "glow" else "body"].append((v[f], c[f], g[f]))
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


def small(tris, cols, greys, most, high):
    """one welded mesh, its smallest pieces gone, brought down to `most` triangles -> corners, colours, greys of each triangle"""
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
    on = keep[piece]
    f = f[on]
    me = bpy.data.meshes.new("far")
    me.from_pydata(v.tolist(), [], f.tolist())
    ob = bpy.data.objects.new("far", me)
    bpy.context.scene.collection.objects.link(ob)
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
    ob.to_mesh_clear()
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    return out


def make(pid):
    path = os.path.join(DIR, pid + ".glb")
    d = json.load(open(os.path.join(DIR, pid + ".json"), encoding="utf-8"))
    s = surfaces(path, {p["name"]: p["kind"] for p in d["parts"]})
    j = {"asset": {"version": "2.0", "generator": "beast_far"}, "scene": 0, "scenes": [{"nodes": []}], "nodes": [], "meshes": [], "accessors": [], "bufferViews": [], "buffers": [],
         "materials": [{"name": "vc", "pbrMetallicRoughness": {"metallicFactor": 0, "roughnessFactor": .5}}]}
    blob, info = bytearray(), {"made_from": hashlib.sha256(open(path, "rb").read()).hexdigest()[:16], "meshes": {}}

    def add(name, p, c):
        n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
        long = np.linalg.norm(n, axis=1)
        p, c, n = p[long > 1e-12], c[long > 1e-12], n[long > 1e-12] / long[long > 1e-12, None]
        v = p.reshape(-1, 3)
        lo, hi = v.min(0), v.max(0)
        mid = (lo + hi) / 2
        at = {"POSITION": R.put(j, blob, v - mid, 5126, "VEC3", 34962), "NORMAL": R.put(j, blob, np.repeat(n, 3, 0), 5126, "VEC3", 34962),
              "COLOR_0": R.put(j, blob, np.clip(c.reshape(-1, 3), 0, 1), 5126, "VEC3", 34962)}
        j["meshes"].append({"name": name, "primitives": [{"attributes": at, "indices": R.put(j, blob, np.arange(len(v)).reshape(-1, 1), 5125, "SCALAR", 34963), "material": 0}]})
        j["nodes"].append({"mesh": len(j["meshes"]) - 1, "name": name, "translation": mid.tolist()})
        j["scenes"][0]["nodes"].append(len(j["nodes"]) - 1)
        info["meshes"][name] = {"center": [round(float(x), 4) for x in (-mid[0], mid[1], -mid[2])], "size": [round(float(x), 4) for x in hi - lo], "tris": len(p)}
    p, c, g = small(*(np.concatenate(x) for x in zip(*s["body"])), MOST, d["height"])
    add("Far", p, c)
    add("Grey_Far", p, g)
    if s["glow"]:
        p, _, _ = small(*(np.concatenate(x) for x in zip(*s["glow"])), GLOW, d["height"])
        add("FarGlow", p, np.ones_like(p))
        size = {}
        for q in d["parts"]:
            if q["kind"] == "glow":
                size[tuple(q["glow_color"])] = size.get(tuple(q["glow_color"]), 0) + q["bbox_size_roblox"][1] * max(q["bbox_size_roblox"][0], q["bbox_size_roblox"][2])
        info["glow_color"] = max(size, key=size.get)
    j["buffers"] = [{"byteLength": len(blob)}]
    os.makedirs(OUT, exist_ok=True)
    R.write(os.path.join(OUT, pid + ".glb"), j, blob)
    json.dump(info, open(os.path.join(OUT, pid + ".json"), "w"), indent=1)
    print("FAR", pid, d["tris"], "->", *(f"{n} {m['tris']}" for n, m in info["meshes"].items()), flush=True)


def fresh(pid):
    f = os.path.join(OUT, pid + ".json")
    return os.path.exists(f) and json.load(open(f))["made_from"] == hashlib.sha256(open(os.path.join(DIR, pid + ".glb"), "rb").read()).hexdigest()[:16]


def look(ids, png):
    import beast_facets as F
    F.stage()
    for r, pid in enumerate(ids):
        root, _, d = F.load(pid)
        root.location = Vector((0, r * 14, 0))
        info = json.load(open(os.path.join(OUT, pid + ".json")))
        for i, grey in enumerate((False, True)):
            was = set(bpy.data.objects)
            bpy.ops.import_scene.gltf(filepath=os.path.join(OUT, pid + ".glb"))
            for o in [o for o in bpy.data.objects if o not in was]:
                name = o.name.split(".")[0]
                if name == ("Far" if grey else "Grey_Far"):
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
    ids = [x for x in a if x not in ("again", "all") and not x.startswith("look=")]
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
