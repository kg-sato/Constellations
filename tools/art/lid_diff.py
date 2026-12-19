"""lid_diff (Day 21): proves an eyelid rebuild changed nothing but the lids. Plain Python, no Blender.

    python tools/art/lid_diff.py <old dir> <new dir> [Id ...]       (default: every <Id>.glb in the new dir)

Per pet, against the build in <old dir> (a git checkout of assets/models/SculptPets, or the folder itself before the
rebuild): every part that is not a lid must have the same node transform and the same bytes in each mesh attribute and
index buffer, and the same JSON entry; the pet's size and scale must be the same. Lids (kind "lid") are listed, not
compared. Exit code 1 when any pet differs."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audit_models import read_glb  # noqa: E402

SAME = ("height", "length", "width", "scale_from_design", "rarity")


def meshes(path):
    """node name -> (translation, rotation, scale, [bytes of every accessor of its mesh])"""
    doc, blob = read_glb(path)
    acc, views = doc["accessors"], doc["bufferViews"]

    def data(i):
        a = acc[i]
        v = views[a["bufferView"]]
        size = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]] * {5121: 1, 5123: 2, 5125: 4, 5126: 4}[a["componentType"]]
        start = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        return blob[start:start + size * a["count"]]
    out = {}
    for n in doc["nodes"]:
        if "mesh" not in n:
            continue
        bufs = []
        for p in doc["meshes"][n["mesh"]]["primitives"]:
            bufs += [(k, data(i)) for k, i in sorted(p["attributes"].items())]
            if "indices" in p:
                bufs.append(("indices", data(p["indices"])))
        out[n["name"]] = (n.get("translation"), n.get("rotation"), n.get("scale"), bufs)
    return out


def diff(old_dir, new_dir, pid):
    bad = []
    o, n = meshes(os.path.join(old_dir, pid + ".glb")), meshes(os.path.join(new_dir, pid + ".glb"))
    jo = json.load(open(os.path.join(old_dir, pid + ".json")))
    jn = json.load(open(os.path.join(new_dir, pid + ".json")))
    lids = [e["name"] for e in jn["parts"] if e["kind"] == "lid"]
    for k in SAME:
        if jo.get(k) != jn.get(k):
            bad.append("%s %s -> %s" % (k, jo.get(k), jn.get(k)))
    eo = {e["name"]: e for e in jo["parts"] if e["kind"] != "lid"}         # an old build may have lids too
    en = {e["name"]: e for e in jn["parts"] if e["kind"] != "lid"}
    if set(eo) != set(en):
        bad.append("parts differ: %s" % sorted(set(eo) ^ set(en)))
    for name in sorted(set(eo) & set(en)):
        if eo[name] != en[name]:
            bad.append("json %s" % name)
        if o.get(name) != n.get(name):
            bad.append("mesh %s" % name)
    extra = sorted(set(n) - set(o) - set(lids))
    if extra:
        bad.append("new nodes %s" % extra)
    print("%-18s %s  lids %s" % (pid, "SAME" if not bad else "DIFF " + "; ".join(bad), " ".join(lids) or "none"))
    return not bad


if __name__ == "__main__":
    old_dir, new_dir = sys.argv[1], sys.argv[2]
    ids = sys.argv[3:] or sorted(f[:-4] for f in os.listdir(new_dir) if f.endswith(".glb"))
    ok = sum(diff(old_dir, new_dir, i) for i in ids)
    print("LID DIFF %d of %d pets unchanged outside their lids" % (ok, len(ids)))
    sys.exit(ok != len(ids))
