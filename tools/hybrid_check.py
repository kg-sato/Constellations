"""Compares the hybrid creatures (assets/models/BeastsHybrid) with their carved twins (assets/models/Beasts), without Blender.
    python tools/hybrid_check.py [mix] [Id ...]        no Ids = every creature of PetsConfig
mix = the creatures in the MIX look (assets/models/BeastsMix, docs/MIX_LOOK.md): parts for the eyes may be new, 15,950 triangles at most, no piece hangs in
the air, every eyelid has a real eye, no part is empty, no faces of two parts share a plane (they would flicker).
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
FLICKER = .05                                               # square studs of two parts in one plane that a creature may have
MOST = {"Common": 10000, "Uncommon": 10000, "Rare": 11000, "Epic": 14000, "Legendary": 15000, "Mythic": 16000}


def new(name):
    """parts that only the MIX look has"""
    return re.match(r"Eye[LR]|Lid[LR]\d|(Head|Ear)\w*(Face|Glow)$", name) is not None


def solid(path, skip):
    """[(part, corners, triangles), ...] of a model as it stands"""
    raw = path.read_bytes()
    n = struct.unpack("<I", raw[12:16])[0]
    j, blob = json.loads(raw[20:20 + n]), raw[28 + n:]

    def get(i, kind, wide):
        a = j["accessors"][i]
        v = j["bufferViews"][a["bufferView"]]
        return np.frombuffer(blob, kind, a["count"] * wide, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, wide)
    for d in j["nodes"]:
        if "mesh" not in d or d["name"].startswith("Grey_") or j["meshes"][d["mesh"]]["name"] in skip:
            continue
        for q in j["meshes"][d["mesh"]]["primitives"]:
            v = get(q["attributes"]["POSITION"], "<f4", 3) + np.array(d.get("translation", (0, 0, 0)))
            a = j["accessors"][q["indices"]]
            yield d["name"], v, get(q["indices"], {5123: "<u2", 5125: "<u4"}[a["componentType"]], 1).reshape(-1, 3).astype(int)


def shared(a, b):
    """the area that two triangles of one plane have in common, both as three places (x, y) that run the same way round"""
    out = [tuple(p) for p in a]
    for i in range(3):
        p, q = b[i], b[(i + 1) % 3]
        side = [(q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]) for r in out]
        new = []
        for k, r in enumerate(out):
            s, t, u = out[(k + 1) % len(out)], side[k], side[(k + 1) % len(out)]
            if t >= 0:
                new.append(r)
            if t * u < 0:
                new.append((r[0] + (s[0] - r[0]) * t / (t - u), r[1] + (s[1] - r[1]) * t / (t - u)))
        out = new
        if len(out) < 3:
            return 0
    return abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(out, out[1:] + out[:1]))) / 2


def flicker(path, skip, k, near=.004):
    """faces of two parts that lie in one plane, look the same way and cover each other: {(part, part): square studs}. k = studs of the game to one of the file"""
    tri, own, names = [], [], []
    for name, v, f in solid(path, skip):
        names.append(name)
        tri.append(v[f] * k)
        own += [len(names) - 1] * len(f)
    tri, own = np.concatenate(tri), np.array(own)
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    size = np.linalg.norm(n, axis=1)
    ok = size > 1e-4
    tri, own, n = tri[ok], own[ok], n[ok] / size[ok, None]
    d = (n * tri[:, 0]).sum(1)
    plane, got = {}, {}
    for i, key in enumerate(map(tuple, np.round(n, 2) + 0.0)):
        plane.setdefault(key, []).append(i)
    for ids in plane.values():
        ids = np.array(ids)
        ids = ids[np.argsort(d[ids])]
        ax = int(np.argmax(np.abs(n[ids[0]])))
        u, w = [a for a in range(3) if a != ax]
        flat = tri[ids][:, :, [u, w]]
        if (flat[0, 1, 0] - flat[0, 0, 0]) * (flat[0, 2, 1] - flat[0, 0, 1]) - (flat[0, 1, 1] - flat[0, 0, 1]) * (flat[0, 2, 0] - flat[0, 0, 0]) < 0:
            flat = flat[:, ::-1]
        lo, hi, far = flat.min(1), flat.max(1), d[ids]
        for i in range(len(ids)):
            e = np.searchsorted(far, far[i] + near)
            js = np.arange(i + 1, e)
            js = js[(own[ids[js]] != own[ids[i]]) & (lo[js] < hi[i]).all(1) & (hi[js] > lo[i]).all(1)]
            for j in js:
                s = shared(flat[i], flat[j])
                if s > 1e-4:
                    pair = tuple(sorted((names[own[ids[i]]], names[own[ids[j]]])))
                    got[pair] = got.get(pair, 0) + s
    return got


def loose(path, skip):
    """pieces of a model that touch nothing: [(part, its middle)], measured by the boxes of the pieces"""
    names, boxes = [], []
    for name, v, f in solid(path, skip):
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
            names.append(name)
            boxes.append((w.min(0), w.max(0)))
    lo, hi = (np.array([b[i] for b in boxes]) for i in (0, 1))
    gap = .012 * np.ptp(np.vstack([lo, hi]), axis=0).max()
    return [(names[i], np.round((lo[i] + hi[i]) / 2, 2).tolist()) for i in range(len(names)) if ((lo <= hi[i] + gap) & (hi >= lo[i] - gap)).all(1).sum() < 2]


def touch(p, q):
    return all(abs(a - b) < (c + d) / 2 + .05 for a, b, c, d in zip(p["bbox_center_roblox"], q["bbox_center_roblox"], p["bbox_size_roblox"], q["bbox_size_roblox"]))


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
    bad = [k for k in ("rarity", "emit_on", "seat_y", "seat_ahead", "game_height", "front", "origin") if a.get(k) != b.get(k) and k not in b.get("own", ())]
    bad += [k for k in ("height", "length", "scale_from_design") if k not in b.get("own", ()) and abs(a[k] - b[k]) > 2e-3]
    pa, pb = ({p["name"]: p for p in d["parts"]} for d in (a, b))
    if MIX:
        real = lambda n: all(pb.get(q, {}).get("tris") for q in ("Eye" + n[3:], "Eye" + n[3:] + "Glow"))           # noqa: E731
        for n in pa:                                        # every eyelid of the carved twin has an eye behind it now; two halves that touch are the lid of one eye
            two = "Lid" + {"L": "R", "R": "L"}.get(n[3:4], "") + n[4:]
            if re.match("Lid[LR]", n) and pa[n]["kind"] == "lid" and not real(n) and not (two in pa and touch(pa[n], pa[two]) and real(two)):
                bad.append("no real eye for " + n)
        pb = {n: p for n, p in pb.items() if n in pa or not new(n)}
        skip = {p["name"] for p in b["parts"] if p["kind"] in ("glow", "lid")}
        fly = {n for n, _ in loose(A / f"{pid}.glb", skip)} | (set() if "seat_y" in b.get("own", ()) else set(b.get("own", ())))      # what flies beside its carved twin may fly here too, and what hovers here (_hover.py); a creature that stands otherwise lists its joints there
        fly |= {p["name"] for p in b["parts"] if p.get("motion") == "reign"}      # what hovers over a head touches nothing, also on a creature that lists its joints as its own
        bad += ["loose %s at %s" % q for q in loose(B / f"{pid}.glb", skip | fly)]
        bad += ["%s is empty" % n for n in pa if pa[n]["tris"] and n in pb and not pb[n]["tris"]]
        k = b["game_height"] / b["height"]
        one = {p: s for p, s in flicker(B / f"{pid}.glb", {p["name"] for p in b["parts"] if p["kind"] == "lid"}, k).items() if s > FLICKER * (3 if p[1] == p[0] + "Glow" else 1)}          # a light in its setting: the walls between them are not to be seen
        bad += ["%s and %s in one plane, %.2f square studs" % (*p, s) for p, s in sorted(one.items(), key=lambda q: -q[1])[:4]]
    pa, pb = ({n: p for n, p in d.items() if n not in b.get("own", ())} for d in (pa, pb))      # what only this look has, and the lights that went over to it
    if list(pa) != list(pb):
        bad.append("parts " + " ".join(sorted(set(pa) ^ set(pb))))
    for n in set(pa) & set(pb):
        bad += [f"{n}.{k}" for k in ("parent", "kind", "motion") if pa[n].get(k) != pb[n].get(k)]
        lid, (x, y, z), high = n[:4] in ("LidL", "LidR") and pa[n]["kind"] == "lid", pb[n]["bbox_center_roblox"], pb[n]["bbox_size_roblox"][1] / 2
        d = far(pa[n]["pivot_roblox"], pb[n]["pivot_roblox"])
        if lid and MIX:                                     # a blink scales the lid from its hinge: that is the middle of its own upper edge (of the lower half of a lid: its lower edge)
            d = min(far([x, y + e * high, z], pb[n]["pivot_roblox"]) for e in ((1, -1) if touch(pb[n], pb[n[:3] + ("R" if n[3] == "L" else "L") + n[4:]]) else (1,)))
        if d > ((.08 if MIX else .15) if lid else 2e-3):
            bad.append("%s hinge %.3f" % (n, d))
    bad += ["place " + n for n in set(a["emit"]) | set(b["emit"]) if "emit" not in b.get("own", ()) and far(a["emit"].get(n), b["emit"].get(n)) > 2e-3]
    if {n for n in meshes(A / f"{pid}.glb") ^ meshes(B / f"{pid}.glb") if not (MIX and new(n.replace("Grey_", ""))) and n.replace("Grey_", "") not in b.get("own", ())}:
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
