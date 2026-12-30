"""The owner's grading page: one pet at a time, turnable, with a grade and a note (private artifact; the grades come back with db_list).
    python tools/grade_page/export.py [Id ...]      the models of assets/models/BeastsVoxel -> qa/grade_page/m/<Id>.json-free binary (gzip), qa/grade_page/pets.json; no Ids = all
A file: 4 numbers u32 (corners, places in the index, 0, 0), 4 f32 (scale, height, half width, 0), then 16 bytes a corner (place 3 x i16, normal 3 x i8 (0 = a light), a spare, colour 3 x u8,
a spare, picture place 2 x u16... ) and the index as u32. Axes as in Roblox: the front looks along -z."""
import concurrent.futures as cf
import glob
import gzip
import json
import os
import pathlib
import re
import struct
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
M, OUT = ROOT / "assets/models/BeastsVoxel", ROOT / "qa/grade_page"
TYPE = {5126: ("<f4", 4), 5125: ("<u4", 4), 5123: ("<u2", 2), 5121: ("u1", 1)}
WIDE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def read(path):
    raw = path.read_bytes()
    n = struct.unpack("<I", raw[12:16])[0]
    j, b = json.loads(raw[20:20 + n]), raw[28 + n:]

    def get(i):
        a = j["accessors"][i]
        v = j["bufferViews"][a["bufferView"]]
        t, k = TYPE[a["componentType"]][0], WIDE[a["type"]]
        return np.frombuffer(b, t, a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
    for node in j["nodes"]:
        if "mesh" in node:
            p = j["meshes"][node["mesh"]]["primitives"][0]
            t = p["attributes"]
            yield node["name"], get(t["POSITION"]) + np.array(node.get("translation", (0, 0, 0))), get(t["NORMAL"]), get(t["COLOR_0"]).astype(float), get(t["TEXCOORD_0"]), get(p["indices"]).ravel()


def export(pid):
    info = json.loads((M / (pid + ".json")).read_text())
    kinds = {p["name"]: p for p in info["parts"]}
    P, N, C, U, I, n = [], [], [], [], [], 0
    for name, p, q, c, u, i in read(M / (pid + ".glb")):
        k = kinds.get(name)
        if name.startswith("Grey_") or not k or k["kind"] == "lid":
            continue
        c = c[:, :3] if c.max() > 1.01 else c[:, :3] * 255
        if k["kind"] == "glow":
            c, q = np.tile(k.get("glow_color", (255, 255, 255)), (len(p), 1)), np.zeros_like(q)
        P.append(p), N.append(q), C.append(c), U.append(u), I.append(i.astype(np.int64) + n)
        n += len(p)
    P, N, C, U, I = np.vstack(P), np.vstack(N), np.vstack(C), np.vstack(U), np.concatenate(I)
    P, N = P * (-1, 1, -1), N * (-1, 1, -1)
    P[:, 1] -= P[:, 1].min()
    mid = (P.min(0) + P.max(0)) / 2 * (1, 0, 1)
    P -= mid
    s = np.abs(P).max()
    rows = np.zeros(len(P), dtype=[("p", "<i2", 3), ("a", "<i2"), ("n", "i1", 3), ("b", "i1"), ("c", "u1", 3), ("d", "u1")])
    uv = np.zeros((len(P), 2), "<f4")
    rows["p"], rows["n"], rows["c"], uv[:] = np.round(P / s * 32767), np.round(N * 127), np.clip(np.round(C), 0, 255), U
    head = struct.pack("<4I4f", len(P), len(I), 0, 0, s, P[:, 1].max(), np.hypot(P[:, 0], P[:, 2]).max(), 0)
    data = gzip.compress(head + rows.tobytes() + uv.tobytes() + I.astype("<u4").tobytes(), 9, mtime=0)
    (OUT / "m" / (pid + ".bin")).write_bytes(data)
    return pid, int(os.path.getmtime(M / (pid + ".glb"))), len(data)


def main():
    (OUT / "m").mkdir(parents=True, exist_ok=True)
    s = open(glob.glob(str(ROOT / "src/**/PetsConfig.luau"), recursive=True)[0], encoding="utf8").read()
    colour = {n: [int(v) for v in c.split(",")] for n, c in re.findall(r"\n\t(\w+) = \{ (?:Tier|Like)[^\n]*?Color = rgb\(([\d, ]+)\)", s)}
    pets = re.findall(r'\{\s*Id\s*=\s*"(\w+)",\s*Name\s*=\s*"([^"]+)",\s*Rarity\s*=\s*"(\w+)",\s*Section\s*=\s*(\d+)', s[s.index("PetsConfig.List = {"):])
    ids = [a for a in sys.argv[1:]] or [p[0] for p in pets]
    with cf.ProcessPoolExecutor(6) as pool:
        done = {i: (t, n) for i, t, n in pool.map(export, ids)}
    old = {p["id"]: p for p in json.loads((OUT / "pets.json").read_text())} if (OUT / "pets.json").exists() else {}
    rows = [dict(id=i, name=n, rarity=r, colour="rgb(%d %d %d)" % tuple(colour[r]), made=done[i][0] if i in done else old[i]["made"], bytes=done[i][1] if i in done else old[i]["bytes"]) for i, n, r, _ in pets]
    (OUT / "pets.json").write_text("[\n" + ",\n".join(json.dumps(r) for r in rows) + "\n]\n")
    print(len(done), "written,", round(sum(r["bytes"] for r in rows) / 1e6, 1), "MB in all, largest", max(rows, key=lambda r: r["bytes"])["id"], max(r["bytes"] for r in rows))


if __name__ == "__main__":
    main()
