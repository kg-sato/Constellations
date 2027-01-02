"""unflicker (1 January 2027; the owner: "There z fighting in alot of the cutscene areas"): where two faces of a model lie in one plane, look the same way and cover each other, the picture
card draws now the one, now the other. The larger of the two sinks under the smaller by a hair, and that is all that changes: the same parts, names, colours, sizes.
    python tools/art/unflicker.py <model.glb ...> [look]        in place; look = only say what there is. No Blender needed
A film's pack (its .json has "models") is looked at model by model, all parts of one together, since they stand like that in the game, a prop of the sections or of the hub as one model; any other file part by part.
The builders call mend() after their export, tools/world_light.py before its upload."""
import json
import os
import re
import struct
import sys

import numpy as np

NEAR, SINK = .012, .03      # studs: nearer than this is one plane; so far under it goes (a thin thing: a twelfth of its thickness)
KIND = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}


def read(path):
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20:20 + n]), bytearray(b[28 + n:])


def write(path, j, blob):
    text = json.dumps(j, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    with open(path, "wb") as w:
        w.write(b"glTF" + struct.pack("<II", 2, 28 + len(text) + len(blob)) + struct.pack("<I", len(text)) + b"JSON" + text + struct.pack("<I", len(blob)) + b"BIN\0" + blob)


def over(q):
    """pairs of triangles (k, 3, 2) of one plane that cover each other by more than two hundredths of a stud"""
    lo, hi = q.min(1), q.max(1)
    order = np.argsort(lo[:, 0])
    q, lo, hi = q[order], lo[order], hi[order]
    n = np.maximum(np.searchsorted(lo[:, 0], hi[:, 0] - 1e-3) - np.arange(len(q)) - 1, 0)
    first = np.concatenate([[0], np.cumsum(n)])
    out = []
    for a in range(0, len(q), 400):     # in pieces, a great floor has thousands of faces
        b = min(a + 400, len(q))
        I = np.repeat(np.arange(a, b), n[a:b])
        if not len(I):
            continue
        J = np.arange(len(I)) - (first[I] - first[a]) + I + 1
        ok = (np.minimum(hi[I, 1], hi[J, 1]) - np.maximum(lo[I, 1], lo[J, 1]) > 1e-3) & (np.minimum(hi[I, 0], hi[J, 0]) - np.maximum(lo[I, 0], lo[J, 0]) > 1e-3)
        I, J = I[ok], J[ok]
        A, B, deep = q[I], q[J], np.full(len(I), 1e9)
        for T in (A, B):
            for e in range(3):
                d = T[:, (e + 1) % 3] - T[:, e]
                m = np.stack([-d[:, 1], d[:, 0]], -1)
                m /= np.maximum(np.linalg.norm(m, axis=1), 1e-9)[:, None]
                pa, pb = (A * m[:, None]).sum(2), (B * m[:, None]).sum(2)
                deep = np.minimum(deep, np.minimum(pa.max(1), pb.max(1)) - np.maximum(pa.min(1), pb.min(1)))
        k = deep > .02
        out.append(np.stack([order[I[k]], order[J[k]]], 1))
    return np.concatenate(out) if out else np.zeros((0, 2), int)


def planes(w, near):
    """(k, 3, 3) -> groups of triangles that lie in one plane and look the same way"""
    c = np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0])
    size = np.linalg.norm(c, axis=1)
    ok = np.flatnonzero(size > 4e-4)
    n = c[ok] / size[ok, None]
    d = (w[ok, 0] * n).sum(1)
    for off in (0, .5):                 # two rasters, so that no pair falls between two boxes
        code = np.c_[np.round(n * 500), np.floor(d / (2 * near) + off)].astype(np.int64) @ np.array([1, 1009, 1009 ** 2, 1009 ** 3 + 7])
        order = np.argsort(code, kind="stable")
        for g in np.split(order, np.flatnonzero(np.diff(code[order])) + 1):
            if len(g) > 1:
                yield ok[g], n[g[0]], size[ok[g]] / 2


def faces(w, ids):
    """triangles of one plane that share an edge belong to one face -> its number for each"""
    key = np.round(w[ids] * 200).astype(np.int64)
    edge, root = {}, list(range(len(ids)))

    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i
    for i, t in enumerate(map(lambda x: [tuple(p) for p in x], key.tolist())):
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            o = edge.pop((b, a), None)  # its neighbour runs the other way along it
            if o is None:
                edge[(a, b)] = i
            else:
                root[find(o)] = find(i)
    return np.array([find(i) for i in range(len(ids))])


def work(parts):
    """parts = [[corners, triangles, place]]; moves the corners. -> how many pairs there were"""
    w = np.concatenate([(v + at)[f] for v, f, at in parts])
    own = np.concatenate([np.full(len(f), i) for i, (_, f, _) in enumerate(parts)])
    row = np.concatenate([np.arange(len(f)) for _, f, _ in parts])
    sink, much, met = {}, 0, set()
    thin = [np.ptp(v, axis=0) for v, _, _ in parts]
    hair = [min(SINK, float(t[t > 1e-3].min(initial=9)) / 12) for t in thin]
    for ids, n, size in planes(w, NEAR * min(hair) / SINK):
        x = np.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0))
        x /= np.linalg.norm(x)
        pair = over(np.stack([w[ids] @ x, w[ids] @ np.cross(n, x)], -1))
        if not len(pair):
            continue
        much += len(pair)
        face = faces(w, ids)
        same = face[pair[:, 0]] == face[pair[:, 1]]
        for i, j in pair[same]:         # one that lies in its own face stands for itself
            face[j if size[j] <= size[i] else i] = len(ids) + (j if size[j] <= size[i] else i)
        area, near = {}, {}
        for i, a in zip(face.tolist(), size.tolist()):
            area[i] = area.get(i, 0) + a
        for i, j in face[pair].tolist():
            if i != j:
                near.setdefault(i, set()).add(j)
                near.setdefault(j, set()).add(i)
        level = {}      # 0 = the smallest, it stays where it is; the larger, the deeper
        for i in sorted(near, key=lambda q: area[q]):
            had = {level[j] for j in near[i] if j in level}
            level[i] = next(k for k in range(len(had) + 1) if k not in had)
        for k, i in enumerate(face.tolist()):
            if level.get(i) and ids[k] not in met:
                met.add(ids[k])
                sink[ids[k]] = -n * hair[own[ids[k]]] * level[i]
    done = set()
    for t, by in sink.items():
        v, f, _ = parts[own[t]]
        for c in f[row[t]]:
            if (own[t], c) not in done:
                done.add((own[t], c))
                v[c] += by
    return much


def pieces(j, blob):
    return [bytes(blob[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]]) for v in j["bufferViews"]]


def join(j, views):
    out = bytearray()
    for v, b in zip(j["bufferViews"], views):
        v["byteOffset"], v["byteLength"] = len(out), len(b)
        out += b + b"\0" * (-len(b) % 4)
    j["buffers"][0]["byteLength"] = len(out)
    return out


def rows(x, view):
    wide = np.dtype(KIND[x["componentType"]]).itemsize * {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[x["type"]]
    return view[x.pop("byteOffset", 0):][:x["count"] * wide], wide


def loose(j, blob, names):
    """every triangle with corners of its own: two that share a corner could not sink by themselves"""
    views, old, j["accessors"], j["bufferViews"], new = pieces(j, blob), j["accessors"], [], [], []
    free = {d["mesh"] for d in j["nodes"] if d.get("name") in names}
    for at, m in enumerate(j["meshes"]):
        for q in m["primitives"]:
            i = dict(old[q["indices"]])
            f = np.frombuffer(rows(i, views[i["bufferView"]])[0], KIND[i["componentType"]]).astype(int)
            f, flat = (f, np.arange(len(f))) if at in free else (np.arange(old[q["attributes"]["POSITION"]]["count"]), f)
            for k, a in [*q["attributes"].items(), ("", q["indices"])]:
                x = dict(old[a], count=len(f if k else flat), bufferView=len(new))
                if k:
                    b, wide = rows(dict(old[a]), views[old[a]["bufferView"]])
                    new.append(np.frombuffer(b, "u1").reshape(-1, wide)[f].tobytes())
                    q["attributes"][k] = len(j["accessors"])
                else:
                    x["componentType"], q["indices"] = 5125, len(j["accessors"])
                    new.append(flat.astype("<u4").tobytes())
                x.pop("byteOffset", 0)
                j["accessors"].append(x)
                j["bufferViews"].append({"buffer": 0, "target": 34962 if k else 34963})
    return join(j, new)


def pin(j, blob, boxes):
    """two triangles too small to be seen in the far corners of a part's old box, if the sinking made it smaller: the game stretches a mesh to the size its part has, so the face came up again"""
    views, pinned = pieces(j, blob), 0
    for d in j["nodes"]:
        if "mesh" not in d or d["name"] not in boxes:
            continue
        lo, hi = (np.array(x, float) for x in boxes[d["name"]])
        prims = j["meshes"][d["mesh"]]["primitives"]
        a = [j["accessors"][q["attributes"]["POSITION"]] for q in prims]
        if max(np.abs(np.min([x["min"] for x in a], 0) - lo).max(), np.abs(np.max([x["max"] for x in a], 0) - hi).max()) < 5e-4:
            continue
        q, e = prims[0], np.minimum(hi - lo, .004)
        for k, i in [*q["attributes"].items(), ("", q["indices"])]:
            x = j["accessors"][i]
            (v, wide), n = rows(x, views[x["bufferView"]]), x["count"]
            if k == "POSITION":
                v += np.array([lo, lo + e * (1, 0, 0), lo + e * (0, 1, 1), hi, hi - e * (1, 0, 0), hi - e * (0, 1, 1)], "<f4").tobytes()
                x["min"], x["max"] = np.minimum(x["min"], np.float32(lo)).tolist(), np.maximum(x["max"], np.float32(hi)).tolist()
            elif k:
                v += v[:wide] * 6
            else:
                of = j["accessors"][q["attributes"]["POSITION"]]["count"] - 6
                v += np.arange(of, of + 6).astype(KIND[x["componentType"]]).tobytes()
            x["count"] = n + 6
            views[x["bufferView"]] = v
        pinned += 1
    return join(j, views), pinned


def mend(path, only_look=False, free=()):
    j, blob = read(path)
    if free:
        blob = loose(j, blob, free)
    old = {d["name"]: [np.min([j["accessors"][q["attributes"]["POSITION"]]["min"] for q in j["meshes"][d["mesh"]]["primitives"]], 0),
                       np.max([j["accessors"][q["attributes"]["POSITION"]]["max"] for q in j["meshes"][d["mesh"]]["primitives"]], 0)] for d in j["nodes"] if "mesh" in d}
    spots, gone = {}, 0
    for d in j["nodes"]:
        if "mesh" not in d:
            continue
        for q in j["meshes"][d["mesh"]]["primitives"]:
            a = j["accessors"][q["attributes"]["POSITION"]]
            i = j["accessors"][q["indices"]]
            va, vi = j["bufferViews"][a["bufferView"]], j["bufferViews"][i["bufferView"]]
            assert va.get("byteStride", 12) == 12
            v = np.frombuffer(blob, "<f4", a["count"] * 3, va.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, 3).astype(float)
            f = np.frombuffer(blob, KIND[i["componentType"]], i["count"], vi.get("byteOffset", 0) + i.get("byteOffset", 0)).reshape(-1, 3).astype(int)
            f = f.copy()                # a triangle that is there twice: the second one goes (its corners fall together)
            twice = np.sort(np.unique(np.round(v * 1000).astype(np.int64), axis=0, return_inverse=True)[1].reshape(-1)[f], axis=1)
            first = np.unique(twice, axis=0, return_index=True)[1]
            more = np.setdiff1d(np.arange(len(f)), first)
            n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
            twin = first[np.unique(twice, axis=0, return_inverse=True)[1].reshape(-1)[more]]
            more = more[(n[more] * n[twin]).sum(1) > 0]       # (two that look away from each other are a leaf's two sides)
            if len(more) and not only_look:
                f[more] = f[more][:, :1]
                at = vi.get("byteOffset", 0) + i.get("byteOffset", 0)
                blob[at:at + f.size * np.dtype(KIND[i["componentType"]]).itemsize] = f.astype(KIND[i["componentType"]]).tobytes()
                gone += len(more)
            spots.setdefault(d["name"], []).append([v.copy(), f, np.array(d.get("translation", (0., 0, 0))), a, va])
    side = os.path.splitext(path)[0] + ".json"
    info = json.load(open(side, encoding="utf-8")) if os.path.exists(side) else {}
    groups = [[p for n in m["parts"] if not re.search("_(At|Mk)__", n) for p in spots.get(n, [])] for m in info["models"].values()] if "models" in info else [[p for s in spots.values() for p in s]] if re.search("Props|HubSoft", os.path.basename(os.path.dirname(os.path.abspath(path)))) and not re.search("SkyTreeWings|WorkshopGround|Flyers|Film[.]", path) else list(spots.values())
    first, last, stuck = 0, 0, set()
    for g in groups:
        if not g:
            continue
        for turn in range(6):
            got = work([p[:3] for p in g])
            first += got if turn == 0 else 0
            if not got or only_look:
                break
        last += got
        if got:
            stuck |= {n for n, s in spots.items() if any(p is q for p in s for q in g)}
    if last * 10 > first and not only_look and not free:    # (it costs corners: not for a handful)
        return mend(path, free=stuck)
    if (first or gone) and not only_look:
        for v, _, _, a, va in (p for s in spots.values() for p in s):
            at = va.get("byteOffset", 0) + a.get("byteOffset", 0)
            blob[at:at + len(v) * 12] = v.astype("<f4").tobytes()
            a["min"], a["max"] = v.astype("<f4").min(0).tolist(), v.astype("<f4").max(0).tolist()
        write(path, j, pin(j, blob, old)[0])
    print(f"unflicker {os.path.basename(path)}: {first} pairs of faces in one plane" + ("" if only_look else f", {last} left"), flush=True)
    return first, last


if __name__ == "__main__":
    for p in (a for a in sys.argv[1:] if a != "look"):
        mend(p, "look" in sys.argv)
