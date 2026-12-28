"""The map's quality check (owner, 2026-12-25: "the areas around the cutscenes / detail of the map and quality checking of them is much
higher"). Three parts, each prints PASS or FAIL lines:
    python tools/map_check.py views <tag>       the pictures of tools/coverage_probe.py <tag>: does scenery fill the view, and how much of
        it is one flat colour, black, or glowing? (offline)
    python tools/map_check.py meshes [glob ...] the hub's, the sections' and the gates' models: faces that lie in one plane and cover each
        other (they flicker), and loose crumbs that touch nothing (offline)
    python tools/map_check.py mend <glob ...>   lifts the smaller of two such faces 0.04 studs off the other, in the .glb itself (offline;
        then upload it with the model's own swap tool)
    python tools/studio_lock.py main -- python tools/map_check.py place      Edit: flickering part faces, and decoration that hangs in the
        air over the hub's floor or sinks into it
The limits come from sections 1 and 11, which looked right on 2026-12-25 while 9 and 10 did not."""
import collections, glob, json, multiprocessing, pathlib, sys  # noqa: E401
import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools" / "art")]
LIMITS = dict(scenery=(">", 80), flat=("<", 20), black=("<", 5), glow=("<", 20))  # % of the view, mean of a section's two views
B = 16  # px: the square that is called flat, black or glowing


def view(scene, mask):
    a = np.asarray(Image.open(scene).convert("RGB").resize((1280, 720)), float)
    m = np.asarray(Image.open(mask).convert("L").resize((1280, 720))) > 0
    sq = lambda x: x.reshape(720 // B, B, 1280 // B, B).swapaxes(1, 2).reshape(720 // B, 1280 // B, -1)  # noqa: E731
    light, top = sq(a @ [.299, .587, .114]), a.max(-1)
    there = sq(m.astype(float)).mean(-1) > .5
    glow = sq(((top > 245) & (top - a.min(-1) > 110)).astype(float)).mean(-1)
    return dict(scenery=m.mean() * 100, flat=(there & (light.std(-1) < 1.5)).mean() * 100, black=(there & (light.mean(-1) < 14)).mean() * 100, glow=glow.mean() * 100)


def views(tag):
    bad = 0
    for d in sorted((ROOT / "qa" / "day4_coverage").glob(tag + "_*")):
        for z in range(1, 17):
            v = [view(d / f"z{z}_{k}_scene.png", d / f"z{z}_{k}_mask.png") for k in "ab" if (d / f"z{z}_{k}_mask.png").exists()]
            if v:
                n = {k: sum(x[k] for x in v) / len(v) for k in LIMITS}
                out = [k for k, (op, lim) in LIMITS.items() if (n[k] < lim if op == ">" else n[k] > lim)]
                bad += bool(out)
                print("FAIL" if out else "PASS", d.name, "section", z, "  ".join(f"{k} {n[k]:.0f}%" for k in LIMITS), "<- " + ", ".join(out) if out else "")
    return bad


def triangles(path, only=None):
    """every triangle of a .glb in the model's own space, n x 3 x 3; only = the number of one of its nodes"""
    from audit_models import read_glb
    doc, binc = read_glb(path)[:2]
    kind = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}

    def acc(i):
        a = doc["accessors"][i]
        v = doc["bufferViews"][a["bufferView"]]
        w = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        t = kind[a["componentType"]]
        at, step = v.get("byteOffset", 0) + a.get("byteOffset", 0), v.get("byteStride") or w * t().itemsize
        raw = np.frombuffer(binc, np.uint8, count=step * (a["count"] - 1) + w * t().itemsize, offset=at)
        idx = np.arange(a["count"])[:, None] * step + np.arange(w * t().itemsize)
        return raw[idx].copy().view(t).reshape(a["count"], w)
    out = []
    for i, node in enumerate(doc.get("nodes", [])):
        if "mesh" not in node or only not in (None, i):
            continue
        for p in doc["meshes"][node["mesh"]]["primitives"]:
            pos = acc(p["attributes"]["POSITION"]).astype(float) * node.get("scale", [1, 1, 1]) + node.get("translation", [0, 0, 0])
            out.append(pos[acc(p["indices"]).ravel().astype(int)].reshape(-1, 3, 3))
    return np.concatenate(out)


def flicker(t, eps=0.01, cell=None):
    """square studs covered twice by faces that look the same way in one plane"""
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    area = np.linalg.norm(n, axis=1)
    t, n = t[area > 1e-4], n[area > 1e-4] / area[area > 1e-4][:, None]
    key = np.c_[np.round(n * 200), np.round((n * t[:, 0]).sum(1) / eps)].astype(int)
    groups = collections.defaultdict(list)
    for i, k in enumerate(map(tuple, key)):
        groups[k].append(i)
    cell = cell or max(np.ptp(t.reshape(-1, 3), axis=0).max() / 400, 0.05)
    twice = 0
    for k, ids in groups.items():
        if len(ids) < 2:
            continue
        ax = np.argsort(-np.abs(n[ids[0]]))[1:]  # look along the plane's main axis
        seen = collections.Counter()
        for i in ids:
            p = t[i][:, ax] / cell
            lo, hi = np.floor(p.min(0)).astype(int), np.ceil(p.max(0)).astype(int)
            if (hi - lo).prod() > 4e6:
                continue
            g = np.stack(np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5, indexing="ij"), -1).reshape(-1, 2)
            s = [(p[(j + 1) % 3] - p[j])[0] * (g - p[j])[:, 1] - (p[(j + 1) % 3] - p[j])[1] * (g - p[j])[:, 0] for j in range(3)]
            inside = (np.minimum.reduce(s) > 1e-6) | (np.maximum.reduce(s) < -1e-6)
            seen.update(map(tuple, (g[inside] - .5).astype(int)))
        twice += sum(1 for c in seen.values() if c > 1)
    return twice * cell * cell


def crumbs(t):
    """pieces (by shared corners) whose box touches no other piece's box"""
    v, ids = np.unique(np.round(t.reshape(-1, 3), 3), axis=0, return_inverse=True)
    up = np.arange(len(v))

    def root(i):
        while up[i] != i:
            up[i] = up[up[i]]
            i = up[i]
        return i
    for a, b, c in ids.reshape(-1, 3):
        ra = root(a)
        up[root(b)] = ra
        up[root(c)] = ra
    lab = np.array([root(i) for i in range(len(v))])
    boxes = np.array([(*v[lab == r].min(0), *v[lab == r].max(0)) for r in np.unique(lab)])
    if len(boxes) < 2 or len(boxes) > 6000:
        return 0, len(boxes)
    lone = 0
    for i, b in enumerate(boxes):
        hit = (boxes[:, :3] <= b[3:] + .05).all(1) & (boxes[:, 3:] >= b[:3] - .05).all(1)
        lone += hit.sum() == 1
    return lone, len(boxes)


def mend(f):
    """moves every patch of faces that lies on a larger one in the same plane outward, in place in the file"""
    import json, struct  # noqa: E401
    data = bytearray(pathlib.Path(f).read_bytes())
    n_json = struct.unpack_from("<I", data, 12)[0]
    doc, base = json.loads(data[20:20 + n_json]), 20 + n_json + 8
    moved = 0
    for node in doc.get("nodes", []):
        for p in doc["meshes"][node["mesh"]]["primitives"] if "mesh" in node else []:
            def view(i, t, w):
                a = doc["accessors"][i]
                v = doc["bufferViews"][a["bufferView"]]
                assert not v.get("byteStride") or v["byteStride"] == w * np.dtype(t).itemsize
                return np.frombuffer(data, t, a["count"] * w, base + v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, w)
            pos = view(p["attributes"]["POSITION"], np.float32, 3)
            tri = view(p["indices"], {5123: np.uint16, 5125: np.uint32}[doc["accessors"][p["indices"]]["componentType"]], 1).reshape(-1, 3).astype(int)
            t = pos[tri].astype(float)
            n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
            area = np.linalg.norm(n, axis=1)
            unit = n / np.maximum(area, 1e-9)[:, None]
            planes = collections.defaultdict(list)
            for i in np.nonzero(area > 1e-4)[0]:
                planes[(*np.round(unit[i] * 200).astype(int), int(np.round((unit[i] * t[i, 0]).sum() / .01)))].append(i)
            for ids in planes.values():
                if len(ids) < 2 or flicker(t[ids], cell=.05) < .05:
                    continue
                patches = []  # triangles that share an edge
                for i in ids:
                    mine, rest = {i}, []
                    for q in patches:
                        if any(len(set(tri[i]) & set(tri[j])) > 1 for j in q):
                            mine |= q
                        else:
                            rest.append(q)
                    patches = rest + [mine]
                patches.sort(key=lambda q: -area[list(q)].sum())
                down = [list(patches[0])]  # layers of patches that do not cover each other
                for q in map(list, patches[1:]):
                    k = 0
                    while k < len(down) and flicker(t[down[k] + q], cell=.05) - flicker(t[down[k]], cell=.05) - flicker(t[q], cell=.05) > .01:
                        k += 1
                    if k == len(down):
                        down.append([])
                    down[k] += q
                    if k:
                        pos[np.unique(tri[q])] += (unit[ids[0]] * .04 * k / np.array(node.get("scale", [1, 1, 1]))).astype(np.float32)
                        moved += 1
            a = doc["accessors"][p["attributes"]["POSITION"]]
            a["min"], a["max"] = pos.min(0).tolist(), pos.max(0).tolist()
    head = json.dumps(doc, separators=(",", ":")).encode()
    head += b" " * (-len(head) % 4)
    body = bytes(data[20 + n_json:])
    pathlib.Path(f).write_bytes(struct.pack("<4sII", b"glTF", 2, 20 + len(head) + len(body)) + struct.pack("<I4s", len(head), b"JSON") + head + body)
    print(pathlib.Path(f).stem, moved, "patches lifted;", mesh(f)[1])


def mesh(f):
    t = triangles(f)
    size = np.ptp(t.reshape(-1, 3), axis=0).max()
    side = pathlib.Path(f).with_suffix(".json")
    info = json.loads(side.read_text(encoding="utf-8")) if side.exists() else {}
    if isinstance(info, dict) and (info.get("apart") or "models" in info):  # a film pack (setkit), or loose parts that all stand on one origin and never stand there together: each alone
        from audit_models import read_glb
        z = max(flicker(p) for p in (triangles(f, i) for i in range(len(read_glb(f)[0]["nodes"]))) if len(p))
    else:
        z = flicker(t)
    lone, n = crumbs(t)
    fail = z > max(0.5, size * size * 1e-5) * 4
    return fail, f"{'FAIL' if fail else 'PASS'} {pathlib.Path(f).stem} {len(t)} triangles, {n} pieces, {lone} touch nothing, {z:.1f} square studs lie double"


def meshes(globs):
    files = [f for g in globs or ["HubProps/*.glb", "SectionWalls/*.glb", "GateWalls/*.glb", "CorridorProps/*.glb"] for f in sorted(glob.glob(str(ROOT / "assets" / "models" / g)))]
    bad = 0
    with multiprocessing.Pool(4) as pool:
        for fail, line in pool.imap(mesh, files):
            bad += fail
            print(line, flush=True)
    return bad


HANG = """
local floor = workspace:FindFirstChild('Hub', true)
if not floor then return 'HANG no hub' end
local o, n = {}, 0
local params = RaycastParams.new()
for _, m in floor:GetDescendants() do
	if m:IsA('Model') and m.Parent:IsA('Model') and not m:FindFirstAncestorOfClass('Tool') then
		local cf, size = m:GetBoundingBox()
		local foot = cf.Position.Y - size.Y / 2
		if size.Magnitude > 1 and math.abs(cf.UpVector.Y) > 0.99 and foot > 2.6 and foot < 12 then
			params.FilterDescendantsInstances = { m }
			local hit = false
			for _, k in { Vector3.zero, Vector3.new(0.3, 0, 0.3), Vector3.new(-0.3, 0, 0.3), Vector3.new(0.3, 0, -0.3), Vector3.new(-0.3, 0, -0.3) } do
				local r = workspace:Raycast(Vector3.new(cf.X + size.X * k.X, foot + 0.3, cf.Z + size.Z * k.Z), Vector3.new(0, -0.8, 0), params)
				hit = hit or r ~= nil
			end
			if not hit then n += 1 if #o < 30 then table.insert(o, string.format('%s (foot at %.1f)', m:GetFullName():sub(11), foot)) end end
		end
	end
end
return 'HANG n=' .. n .. '\\n' .. table.concat(o, '\\n')"""


def place():
    import studio
    z = studio.run((ROOT / "tools" / "gates" / "zfight_scan.luau").read_text(encoding="utf-8"), "Edit")
    h = studio.run(HANG, "Edit")
    print(z[-3000:], "\n", h[-3000:])
    return "ZFIGHT n=0" not in z


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["views"]:
        sys.exit(views(a[1]) > 0)
    elif a[:1] == ["meshes"]:
        sys.exit(bool(meshes(a[1:]) > 0))
    elif a[:1] == ["mend"]:
        for g in a[1:]:
            for f in glob.glob(str(ROOT / "assets" / "models" / g)):
                mend(f)
        sys.exit()
    elif a[:1] == ["place"]:
        sys.exit(place())
    sys.exit(__doc__)
