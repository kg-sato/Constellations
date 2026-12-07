"""audit_models (S4): triangle budgets and mesh hygiene of every GLB, read straight from the glTF accessors (no Blender).

  python tools/art/audit_models.py [file.glb ...]      (default: every assets/models/**/*.glb)

Writes assets/models/audit_tris.json and prints one line per model; problems print as FAIL lines:
over budget, missing COLOR_0 (the vertex-colour route), PBR maps (normal / metallic-roughness / occlusion textures are
banned by the project rules), non-triangle primitives, or a pivot that breaks the grounded / mid-air rule.
"""
import glob, json, os, struct, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODELS = os.path.join(ROOT, "assets", "models")
BUDGET = {"Pets": 1500, "Wings": 2000, "Gates": 2500, "CorridorProps": 500, "Props": 500, "Eggs": 500}
GROUNDED = {"Pets", "Props", "Eggs", "Gates"}
TOL = 0.02


def read_glb(path):
    with open(path, "rb") as f:
        data = f.read()
    magic, _, length = struct.unpack_from("<III", data, 0)
    if magic != 0x46546C67:
        raise ValueError("not a GLB: %s" % path)
    off, doc, binc = 12, None, b""
    while off < length:
        clen, ctype = struct.unpack_from("<II", data, off)
        chunk = data[off + 8:off + 8 + clen]
        if ctype == 0x4E4F534A:
            doc = json.loads(chunk.decode("utf-8"))
        elif ctype == 0x004E4942:
            binc = chunk
        off += 8 + clen
    return doc, binc


def stats(path):
    doc, _ = read_glb(path)
    acc = doc.get("accessors", [])
    tris = verts = 0
    bad_mode = False
    has_col = has_uv = True
    mn, mx = [1e9] * 3, [-1e9] * 3
    for mesh in doc.get("meshes", []):
        for p in mesh.get("primitives", []):
            if p.get("mode", 4) != 4:
                bad_mode = True
            a = p.get("attributes", {})
            pos = acc[a["POSITION"]]
            verts += pos["count"]
            tris += (acc[p["indices"]]["count"] if "indices" in p else pos["count"]) // 3
            has_col = has_col and "COLOR_0" in a
            has_uv = has_uv and "TEXCOORD_0" in a
            for i in range(3):
                mn[i] = min(mn[i], pos.get("min", [0, 0, 0])[i])
                mx[i] = max(mx[i], pos.get("max", [0, 0, 0])[i])
    # node transforms: the exporter leaves the joined object at the origin; anything else would shift the bbox
    moved = any(n.get("translation") or n.get("rotation") or n.get("scale") for n in doc.get("nodes", []))
    pbr = []
    for m in doc.get("materials", []):
        for key in ("normalTexture", "occlusionTexture"):
            if key in m:
                pbr.append(key)
        if "metallicRoughnessTexture" in m.get("pbrMetallicRoughness", {}):
            pbr.append("metallicRoughnessTexture")
    return dict(tris=tris, verts=verts, materials=len(doc.get("materials", [])), images=len(doc.get("images", [])),
                color=has_col, uv=has_uv, pbrMaps=pbr, badMode=bad_mode, nodeTransform=bool(moved),
                min=[round(v, 3) for v in mn], max=[round(v, 3) for v in mx],
                size=[round(mx[i] - mn[i], 3) for i in range(3)])


def audit(paths):
    rows, fails = [], 0
    for p in paths:
        folder = os.path.basename(os.path.dirname(p))
        name = os.path.splitext(os.path.basename(p))[0]
        s = stats(p)
        budget = BUDGET.get(folder)
        why = []
        if budget and s["tris"] >= budget:
            why.append("tris %d >= budget %d" % (s["tris"], budget))
        if not s["color"]:
            why.append("no COLOR_0")
        if s["pbrMaps"]:
            why.append("PBR maps %s" % s["pbrMaps"])
        if s["badMode"]:
            why.append("non-triangle primitive")
        if s["nodeTransform"]:
            why.append("node transform (pivot not baked)")
        mn, mx = s["min"], s["max"]
        cx, cy, cz = [(mn[i] + mx[i]) / 2 for i in range(3)]  # glTF axes, +Y up
        if folder in GROUNDED:
            if abs(mn[1]) > TOL or abs(cx) > TOL or abs(cz) > TOL:
                why.append("pivot not bottom-centre (minY %.3f, cx %.3f, cz %.3f)" % (mn[1], cx, cz))
        elif max(abs(cx), abs(cy), abs(cz)) > TOL:
            why.append("pivot not geometric centre (%.3f, %.3f, %.3f)" % (cx, cy, cz))
        status = "FAIL" if why else "OK"
        fails += bool(why)
        rel = os.path.relpath(p, ROOT).replace("\\", "/")
        rows.append(dict(name=name, folder=folder, file=rel, tris=s["tris"], budget=budget, status=status, why=why,
                         verts=s["verts"], materials=s["materials"], images=s["images"], color=s["color"],
                         sizeStuds=[s["size"][0], s["size"][1], s["size"][2]]))
        print("%-4s %-22s tris=%5d budget=%s size(studs x,y,z)=%s%s" % (
            status, name, s["tris"], budget, rows[-1]["sizeStuds"], ("  <- " + "; ".join(why)) if why else ""))
    return rows, fails


if __name__ == "__main__":
    paths = sys.argv[1:] or sorted(glob.glob(os.path.join(MODELS, "*", "*.glb")))
    paths = [os.path.abspath(p) for p in paths]
    rows, fails = audit(paths)
    out = os.path.join(MODELS, "audit_tris.json")
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import jsonlock  # parallel batch builders share audit_tris.json

    def merge(d):
        old = {r["name"]: r for r in d.get("models", [])} if sys.argv[1:] else {}
        for r in rows:
            old[r["name"]] = r
        return {"generated": time.strftime("%Y-%m-%d %H:%M"), "budgets": BUDGET,
                "models": sorted(old.values(), key=lambda r: (r["folder"], r["name"]))}
    jsonlock.update(out, merge, {})
    print("%d model(s), %d FAIL -> %s" % (len(rows), fails, os.path.relpath(out, ROOT)))
    sys.exit(1 if fails else 0)
