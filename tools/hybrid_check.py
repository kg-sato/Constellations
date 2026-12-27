"""Compares the hybrid creatures (assets/models/BeastsHybrid) with their carved twins (assets/models/Beasts), without Blender.
    python tools/hybrid_check.py [Id ...]        no Ids = every creature of PetsConfig
Same: parts with parent, kind, motion and hinge, effect places, seat, scale, height, grey twins in the .glb. An eyelid's hinge may move with
its eye. One line for each one that differs or is missing, then the triangles of both sets. Exit code 1 when one is wrong."""
import json
import pathlib
import re
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
A, B = (ROOT / "assets" / "models" / d for d in ("Beasts", "BeastsHybrid"))
MOST = {"Common": 10000, "Uncommon": 10000, "Rare": 11000, "Epic": 14000, "Legendary": 15000, "Mythic": 16000}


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
    if list(pa) != list(pb):
        bad.append("parts " + " ".join(sorted(set(pa) ^ set(pb))))
    for n in set(pa) & set(pb):
        bad += [f"{n}.{k}" for k in ("parent", "kind", "motion") if pa[n].get(k) != pb[n].get(k)]
        d = far(pa[n]["pivot_roblox"], pb[n]["pivot_roblox"])
        if d > (.15 if pa[n]["kind"] == "lid" else 2e-3):
            bad.append("%s hinge %.3f" % (n, d))
    bad += ["place " + n for n in set(a["emit"]) | set(b["emit"]) if far(a["emit"].get(n), b["emit"].get(n)) > 2e-3]
    if meshes(A / f"{pid}.glb") != meshes(B / f"{pid}.glb"):
        bad.append("meshes")
    if b["tris"] > MOST.get(b["rarity"], 20000):
        bad.append("%d triangles" % b["tris"])
    return bad, (a["tris"], b["tris"])


def main():
    ids = sys.argv[1:] or re.findall(r'\{ Id = "(\w+)", Name = ', (ROOT / "src/shared/Config/PetsConfig.luau").read_text(encoding="utf-8"))
    wrong, tris = 0, []
    for pid in ids:
        bad, t = compare(pid)
        tris += [t] if t else []
        if bad:
            wrong += 1
            print(pid, "|", "; ".join(bad[:8]), "..." if len(bad) > 8 else "")
    if tris:
        a, b = (sum(t[i] for t in tris) for i in (0, 1))
        print("%d of %d built, %d wrong | carved %d triangles, average %d | hybrid %d, average %d (%.2f times)" % (len(tris), len(ids), wrong, a, a / len(tris), b, b / len(tris), b / a))
    sys.exit(bool(wrong))


if __name__ == "__main__":
    main()
