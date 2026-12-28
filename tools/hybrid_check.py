"""Compares the hybrid creatures (assets/models/BeastsHybrid) with their carved twins (assets/models/Beasts), without Blender.
    python tools/hybrid_check.py [mix] [Id ...]        no Ids = every creature of PetsConfig
mix = the creatures in the MIX look (assets/models/BeastsMix, docs/MIX_LOOK.md): parts for the eyes may be new, 15,950 triangles at most, and no piece hangs in the air.
Same: parts with parent, kind, motion and hinge, effect places, seat, scale, height, grey twins in the .glb. An eyelid's hinge may move with
its eye. One line for each one that differs or is missing, then the triangles of both sets. Exit code 1 when one is wrong."""
import json
import pathlib
import re
import struct
import sys

import numpy as np

ROOT, MIX = pathlib.Path(__file__).resolve().parents[1], "mix" in sys.argv[1:]
A, B = (ROOT / "assets" / "models" / d for d in ("Beasts", "BeastsMix" if MIX else "BeastsHybrid"))
MOST = {"Common": 10000, "Uncommon": 10000, "Rare": 11000, "Epic": 14000, "Legendary": 15000, "Mythic": 16000}


def new(name):
    """parts that only the MIX look has"""
    return re.match(r"Eye[LR]|Head\w*(Face|Glow)$", name) is not None


def loose(path, skip):
    """pieces of a model that touch nothing: [(part, its middle)], measured by the boxes of the pieces"""
    raw = path.read_bytes()
    n = struct.unpack("<I", raw[12:16])[0]
    j, blob = json.loads(raw[20:20 + n]), raw[28 + n:]

    def get(i, kind, wide):
        a = j["accessors"][i]
        v = j["bufferViews"][a["bufferView"]]
        return np.frombuffer(blob, kind, a["count"] * wide, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, wide)
    names, boxes = [], []
    for d in j["nodes"]:
        if "mesh" not in d or d["name"].startswith("Grey_") or j["meshes"][d["mesh"]]["name"] in skip:
            continue
        for q in j["meshes"][d["mesh"]]["primitives"]:
            v = get(q["attributes"]["POSITION"], "<f4", 3) + np.array(d.get("translation", (0, 0, 0)))
            a = j["accessors"][q["indices"]]
            f = get(q["indices"], {5123: "<u2", 5125: "<u4"}[a["componentType"]], 1).reshape(-1, 3).astype(int)
            _, at = np.unique(np.round(v, 3), axis=0, return_inverse=True)
            f, own = at.reshape(-1)[f], np.arange(at.max() + 1)
            while True:                                     # corners that hang together get the same number
                low = own[f].min(1)
                was = own.copy()
                for k in range(3):
                    np.minimum.at(own, f[:, k], low)
                if (own == was).all():
                    break
            group = own[at.reshape(-1)]
            for g in np.unique(group):
                w = v[group == g]
                names.append(d["name"])
                boxes.append((w.min(0), w.max(0)))
    lo, hi = (np.array([b[i] for b in boxes]) for i in (0, 1))
    gap = .012 * np.ptp(np.vstack([lo, hi]), axis=0).max()
    return [(names[i], np.round((lo[i] + hi[i]) / 2, 2).tolist()) for i in range(len(names)) if ((lo <= hi[i] + gap) & (hi >= lo[i] - gap)).all(1).sum() < 2]


def far(a, b):
    return max(abs(x - y) for x, y in zip(a, b)) if a and b else 0 if a == b else 9


def meshes(path):
    raw = path.read_bytes()
    n = struct.unpack("<I", raw[12:16])[0]
    return {m["name"] for m in json.loads(raw[20:20 + n])["meshes"]}


def compare(pid):
    if not (B / f"{pid}.json").exists():
        return ["not built yet"], None
    a, b = (json.loads((d / f"{pid}.json").read_text()) for d in (A, B))
    bad = [k for k in ("rarity", "emit_on", "seat_y", "seat_ahead", "game_height", "front", "origin") if a.get(k) != b.get(k)]
    bad += [k for k in ("height", "length", "scale_from_design") if abs(a[k] - b[k]) > 2e-3]
    pa, pb = ({p["name"]: p for p in d["parts"]} for d in (a, b))
    if MIX:
        pb = {n: p for n, p in pb.items() if n in pa or not new(n)}
        skip = {p["name"] for p in b["parts"] if p["kind"] in ("glow", "lid")}
        fly = {n for n, _ in loose(A / f"{pid}.glb", skip)}     # what flies beside its carved twin may fly here too
        bad += ["loose %s at %s" % q for q in loose(B / f"{pid}.glb", skip | fly)]
    if list(pa) != list(pb):
        bad.append("parts " + " ".join(sorted(set(pa) ^ set(pb))))
    for n in set(pa) & set(pb):
        bad += [f"{n}.{k}" for k in ("parent", "kind", "motion") if pa[n].get(k) != pb[n].get(k)]
        d = far(pa[n]["pivot_roblox"], pb[n]["pivot_roblox"])
        if d > (.15 if pa[n]["kind"] == "lid" else 2e-3):
            bad.append("%s hinge %.3f" % (n, d))
    bad += ["place " + n for n in set(a["emit"]) | set(b["emit"]) if far(a["emit"].get(n), b["emit"].get(n)) > 2e-3]
    if {n for n in meshes(A / f"{pid}.glb") ^ meshes(B / f"{pid}.glb") if not (MIX and new(n.replace("Grey_", "")))}:
        bad.append("meshes")
    if b["tris"] > (15950 if MIX else MOST.get(b["rarity"], 20000)):
        bad.append("%d triangles" % b["tris"])
    return bad, (a["tris"], b["tris"])


def main():
    ids = [a for a in sys.argv[1:] if a != "mix"] or re.findall(r'\{ Id = "(\w+)", Name = ', (ROOT / "src/shared/Config/PetsConfig.luau").read_text(encoding="utf-8"))
    wrong, tris = 0, []
    for pid in ids:
        bad, t = compare(pid)
        tris += [t] if t else []
        if bad:
            wrong += 1
            print(pid, "|", "; ".join(bad[:8]), "..." if len(bad) > 8 else "")
    if tris:
        a, b = (sum(t[i] for t in tris) for i in (0, 1))
        print("%d of %d built, %d wrong | carved %d triangles, average %d | these %d, average %d (%.2f times)" % (len(tris), len(ids), wrong, a, a / len(tris), b, b / len(tris), b / a))
    sys.exit(bool(wrong))


if __name__ == "__main__":
    main()
