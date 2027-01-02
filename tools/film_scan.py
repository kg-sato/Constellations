"""film_scan (1 January 2027; the owner: "There z fighting in alot of the cutscene areas", "some parts have the shading and some dont", "the pets floating midair", "the user is literally
clipping into them"): measures a film as it stood while it played. tools/gates/film_scan.luau writes down where every part stood, this works out the rest from the real meshes.
    python tools/film_lab.py <worker> <case ...> scan=1          plays and films as ever, and leaves qa/lab/scan/<worker>_<dev>_<case>.txt
    python tools/studio_lock.py --side <you> -- python tools/film_scan.py meshes            reads the meshes that are new to it out of Studio (qa/lab/scan/mesh)
    python tools/film_scan.py report <case or part of a name ...> [z] [shade] [pets] [all]   no Studio. z = faces that lie in each other, shade = the kind of light on every part,
                                                                                  pets = feet, touching, living; none of them = all three. all = every line, not the worst
    python tools/film_scan.py table <out.txt> <pattern ...>                 one line a film: the worst of each, PASS or FAIL
    python tools/film_scan.py preview SetsMoon:5 SunScarab:16 [all]         the faces alone, of a set film or a boss's entrance as tools/film_preview.py plays it: no Studio
feet   the gap between its lowest point and the ground under it, while it stands (not carried, not in the air); at most 0.15 studs (a giant: a hundredth of its height)
touch  how deep the player's arms, legs, body and head stick in a pet: points on its real skin inside his boxes; at most 0.12 studs
alive  how many degrees head, ears, jaw, tail, wings, legs and trunk turn within a second and a half (the middle of all such times), and the trunk's rise in hundredths of its height"""
import base64, math, pathlib, re, sys, time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
ROOT = pathlib.Path(__file__).resolve().parents[1]
DIR = ROOT / "qa" / "lab" / "scan"
MESH = DIR / "mesh"
RECORD = (ROOT / "tools" / "gates" / "film_scan.luau").read_text(encoding="utf-8")
LP = "local p = game:GetService('Players').LocalPlayer "
READ = r"""
local A, E = game:GetService("AssetService"), game:GetService("EncodingService")
local out, t0 = {}, os.clock()
for _, id in { __IDS__ } do
	if os.clock() - t0 > 20 then break end
	local ok, em = pcall(function() return A:CreateEditableMeshAsync(Content.fromAssetId(id)) end)
	if not ok then
		table.insert(out, "<<" .. id .. "|no|" .. string.gsub(tostring(em), "[|<>]", " ") .. ">>")
		continue
	end
	local vs, fs = em:GetVertices(), em:GetFaces()
	local at, v, f, c = {}, buffer.create(#vs * 12), buffer.create(#fs * 6), buffer.create(#fs * 3)
	for i, q in vs do
		local w = em:GetPosition(q)
		at[q] = i - 1
		buffer.writef32(v, 12 * i - 12, w.X) buffer.writef32(v, 12 * i - 8, w.Y) buffer.writef32(v, 12 * i - 4, w.Z)
	end
	for i, q in fs do
		for k, x in em:GetFaceVertices(q) do buffer.writeu16(f, 6 * i - 8 + 2 * k, at[x]) end
		for k, x in em:GetFaceColors(q) do
			local w = x ~= 0 and em:GetColor(x) or Color3.new(1, 1, 1)
			buffer.writeu8(c, 3 * i - 4 + k, math.clamp(math.round(255 * (0.3 * w.R + 0.59 * w.G + 0.11 * w.B)), 0, 255))
		end
	end
	em:Destroy()
	table.insert(out, "<<" .. id .. "|" .. buffer.tostring(E:Base64Encode(v)) .. "|" .. buffer.tostring(E:Base64Encode(f)) .. "|" .. buffer.tostring(E:Base64Encode(c)) .. ">>")
end
_G.QAMesh = table.concat(out)
return "LEN=" .. #_G.QAMesh
"""


def fetch(name):
    """after a film: its text out of the player into a file"""
    import studio
    n = 0
    for _ in range(20):
        m = re.search(r"N=(\d+)", studio.run(LP + "task.wait(0.3) return 'N=' .. tostring(p:GetAttribute('QAScanN'))", "Client"))
        if m:
            n = int(m[1])
            break
    DIR.mkdir(parents=True, exist_ok=True)
    text = ""
    for i in range(1, n + 1):
        raw = studio.run(LP + f"return '<<' .. p.QAScan{i}.Value .. '>>'", "Client")
        m = re.search(r"<<(.*)>>", raw, re.S)
        if not m:
            return print("  scan", name, "NOT READ", i, n, len(raw), raw[:200], raw[-200:], flush=True)
        text += m[1]
    studio.run(LP + "p:SetAttribute('QAScanN', nil) return 1", "Client")
    (DIR / f"{name}.txt").write_text(text, encoding="utf-8")
    print("  scan", name, n, len(text), flush=True)


def meshes():
    import studio
    MESH.mkdir(parents=True, exist_ok=True)
    want = set()
    for f in DIR.glob("*.txt"):
        want |= {x.split("|")[4] for x in f.read_text(encoding="utf-8").splitlines() if x[:1] == "N"}
    todo = sorted(x for x in want if x.isdigit() and not (MESH / f"{x}.npz").exists() and not (MESH / f"{x}.no").exists())
    print(len(todo), "meshes to read")
    t0 = time.time()
    while todo and time.time() - t0 < 110:  # others wait for Studio too: call it again for the rest
        m = re.search(r"LEN=(\d+)", studio.run(READ.replace("__IDS__", ", ".join(todo[:12])), "Edit"))
        raw = "".join(re.search(r"<\((.*)\)>", studio.run(f"return '<(' .. string.sub(_G.QAMesh, {k + 1}, {k + 48000}) .. ')>'", "Edit"), re.S)[1] for k in range(0, int(m[1]), 48000))
        done = set()
        for m in re.finditer(r"<<(\d+)\|([^|>]*)\|([^|>]*)(?:\|([^>]*))?>>", raw):
            done.add(m[1])
            if m[2] == "no":
                (MESH / f"{m[1]}.no").write_text(m[3])
                continue
            v, f, c = (np.frombuffer(base64.b64decode(x), t) for x, t in ((m[2], "<f4"), (m[3], "<u2"), (m[4], "u1")))
            np.savez_compressed(MESH / f"{m[1]}.npz", v=v.reshape(-1, 3), f=f.reshape(-1, 3), c=c.reshape(-1, 3))
        todo = [x for x in todo if x not in done]
        if not done:
            raise SystemExit("nothing came back: " + raw[:300])
    studio.run("_G.QAMesh = nil return 1", "Edit")
    print("have", len(list(MESH.glob("*.npz"))), "not readable", len(list(MESH.glob("*.no"))), "still to read", len(todo))


# ---------------------------------------------------------------------------------------------------------------- reading a film

CUBE = np.array([[x, y, z] for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)])
CUBE_F = np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]])
_mesh, unread = {}, set()


def mesh(i):
    """(corners in a box of size 1, triangles, light per corner) of a mesh, or None"""
    if i not in _mesh:
        f = MESH / f"{i}.npz"
        if f.exists():
            d = np.load(f)
            lo, hi = d["v"].min(0), d["v"].max(0)
            _mesh[i] = ((d["v"] - (lo + hi) / 2) / np.maximum(hi - lo, 1e-6), d["f"].astype(int), d["c"])
        else:
            _mesh[i] = None
            if i and not (MESH / f"{i}.no").exists():
                unread.add(i)
    return _mesh[i]


def turn(rx, ry, rz):
    a, b, c, s, t, u = math.cos(rx), math.cos(ry), math.cos(rz), math.sin(rx), math.sin(ry), math.sin(rz)
    return np.array([[1, 0, 0], [0, a, -s], [0, s, a]]) @ np.array([[b, 0, t], [0, 1, 0], [-t, 0, b]]) @ np.array([[c, -u, 0], [u, c, 0], [0, 0, 1]])


class Part:
    def __init__(s, line):
        i, s.owner, s.path, s.kind, s.mesh, s.tex, s.mat, s.color, cast, size, t = line[1:].split("|")
        s.i, s.cast, s.size, s.t = int(i), cast == "1", np.array([float(x) for x in size.split(",")]), float(t)
        s.name = s.path.rsplit(".", 1)[-1]
        s.at, s.r, s.on, s.stamp = np.zeros(3), np.eye(3), False, 0

    def shape(s):
        """corners and triangles in its own space, studs"""
        m = mesh(s.mesh) if s.mesh.isdigit() else None
        return (m[0] * s.size, m[1]) if m else (CUBE * s.size, CUBE_F)

    def world(s):
        v, f = s.shape()
        return v @ s.r.T + s.at, f


def frames(path):
    """goes through a film: yields (t, shot, camera (place, turn, fov, aspect), {i: Part}, whether the set was looked at now)"""
    parts, now, full, n = {}, None, False, 0
    for line in path.read_text(encoding="utf-8").splitlines():
        k = line[:1]
        if k == "C":
            if now:
                yield *now, parts, full
            t, shot, cam, lens = line[1:].split("|")
            c, l = [float(x) for x in cam.split()], [float(x) for x in lens.split()]
            now, full = (float(t), shot, (np.array(c[:3]), turn(*c[3:]), l[0], l[1])), False
            n += 1
        elif k == "S":
            full = True
        elif k == "N":
            p = Part(line)
            parts[p.i] = p
        elif k == "M":
            i, *x = line[1:].split()
            p = parts[int(i)]
            p.at, p.r, p.on, p.stamp = np.array([float(a) for a in x[:3]]), turn(*map(float, x[3:])), True, n
        elif k == "X":
            i, t, *x = line[1:].split()
            p = parts[int(i)]
            p.t, p.size, p.on, p.stamp = float(t), np.array([float(a) for a in x]), True, n
        elif k == "D":
            parts[int(line[1:])].on = False
        elif k == "K":
            i, up = line[1:].split("|")
            parts[int(i)].up = [int(x) - 1 for x in up.split(",")]
        elif k == "B":
            i, at = line[1:].split("|")
            parts[int(i)].bones = np.array([[float(x) for x in b.split()] for b in at.split(",")])
    if now:
        yield *now, parts, full


def seen(cam, v):
    """points -> x and y in the picture (-1 .. 1) and how far off"""
    q = (v - cam[0]) @ cam[1]
    d = np.maximum(-q[:, 2], 1e-3)
    h = math.tan(math.radians(cam[2] / 2))
    return np.c_[q[:, 0] / d / h / cam[3], q[:, 1] / d / h], -q[:, 2]


# ---------------------------------------------------------------------------------------------------------------- faces that lie in each other

PAIR = re.compile(r"(.*(?:Wings|LunarShards|FeatherStarter|PrismFeathers))\.Wing([LR])")  # a pair of wings is recorded as it was drawn, not as it is folded: its lit parts lie .015 over it and more (measured 2027-01-01)
BODY = re.compile(r"(Upper|Lower)(Torso|Leg|Arm)$|^(Left|Right)(Foot|Hand)$|^Handle$|WingDisplays")  # the player's own body (his twins and mirror pictures in some films), and the hub's stands
NEAR = .012  # studs between two faces that the lens takes for one (from 30 studs on; nearer, a 2,500th of the way)


def zfight(path):
    found, was = {}, {}
    for t, shot, cam, parts, full in frames(path):
        if not full:
            continue
        for p in parts.values():  # where it stood half a second ago: what only passes through another's plane does not flicker
            p.old, was[p.i] = was.get(p.i, (p.at, p.r)), (p.at, p.r)
        picture([p for p in parts.values() if p.on and not (p.t > .5 or p.owner[0] in "AW" or p.mat == "ForceField" or BODY.search(p.name))], cam, parts, found, shot, t)
    return found


def picture(stands, cam, parts, found, shot, t):
    """the faces that the lens sees in one picture"""
    P, who, tri = [], [], []
    for p in stands:
        v, f = p.world()
        xy, far = seen(cam, v)
        a = xy[f]
        ok = (far[f] > .3).any(1) & (a.min(1) < 1).all(1) & (a.max(1) > -1).all(1)
        w = v[f[ok]]
        n = np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0])
        big = np.linalg.norm(n, axis=1)
        ok2 = (big > 2e-3) & (((cam[0] - w[:, 0]) * n).sum(1) > 0)
        if ok2.any():
            P.append(w[ok2]); who.append(np.full(ok2.sum(), p.i)); tri.append(n[ok2] / big[ok2, None])
    if not P:
        return
    w, who, n = np.concatenate(P), np.concatenate(who), np.concatenate(tri)
    d = ((w[:, 0] - cam[0]) * n).sum(1)  # (from the lens, so the numbers stay small)
    key = np.c_[np.round(n * 500), np.zeros(len(n))].astype(np.int64)
    here, first = {}, None
    for off in (0, 1):  # two rasters, so that no pair falls between two boxes
        key[:, 3] = np.floor(d / (2 * NEAR) + off / 2)
        code = key @ np.array([1, 1009, 1009 ** 2, 1009 ** 3 + 7])
        order = np.argsort(code, kind="stable")
        for g in np.split(order, np.flatnonzero(np.diff(code[order])) + 1):
            if len(g) > 1 and (who[g] != who[g[0]]).any():  # (a mesh's faces in itself: tools/art/unflicker.py)
                pairs(w, who, n, g, parts, here, shot, t, lens=cam[0], once=first if off else None)
        first = code if first is None else first
    for k, r in here.items():
        one, two = PAIR.match(k[0]), PAIR.match(k[1])
        if one and two and one.groups() == two.groups():
            continue
        if r["area"] > .05 and hidden(cam[0], np.array(r["spots"]), w):
            continue
        f = found.setdefault(k, {**r, "area": 0, "shots": {}})
        f["shots"].setdefault(shot, t)
        if r["area"] > f["area"]:
            f.update(area=r["area"], deep=r["deep"], normal=r["normal"])


def hidden(eye, spots, w):
    """whether something stands between the lens and every one of these places"""
    spots = spots[np.linspace(0, len(spots) - 1, min(len(spots), 9)).astype(int)]
    a, e1, e2 = w[:, 0], w[:, 1] - w[:, 0], w[:, 2] - w[:, 0]
    for s in spots:
        far = np.linalg.norm(s - eye)
        d = (s - eye) / far
        h = np.cross(d, e2)
        det = (e1 * h).sum(1)
        ok = np.abs(det) > 1e-9
        inv = 1 / np.where(ok, det, 1)
        q = eye - a
        u = (q * h).sum(1) * inv
        c = np.cross(q, e1)
        v, at = (d * c).sum(1) * inv, (e2 * c).sum(1) * inv
        if not (ok & (u > 0) & (v > 0) & (u + v < 1) & (at > .3) & (at < far - max(.05, far / 800))).any():
            return False
    return True


def lap(A, B):
    """the area that two triangles have in common and a place in it, for many pairs at once: (k, 3, 2) each"""
    turned = lambda T: np.where((((T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0])) < 0)[:, None, None], T[:, ::-1], T)  # noqa: E731
    P, B = turned(A), turned(B)
    for e in range(3):
        o, d = B[:, e], B[:, (e + 1) % 3] - B[:, e]
        s = d[:, None, 0] * (P[..., 1] - o[:, None, 1]) - d[:, None, 1] * (P[..., 0] - o[:, None, 0])
        N, z = np.roll(P, -1, 1), np.roll(s, -1, 1)
        cut = P + (N - P) * (s / np.where(s == z, 1, s - z))[..., None]
        Q = np.stack([P, cut], 2).reshape(len(P), -1, 2)
        on = np.stack([s >= 0, (s >= 0) != (z >= 0)], 2).reshape(len(P), -1)
        k = on.shape[1]
        at = np.maximum.accumulate(np.where(np.c_[on, on], np.arange(2 * k), -1), 1)[:, k:] % k  # a corner that is cut off falls on the last one before it
        P = np.where(on.any(1)[:, None, None], np.take_along_axis(Q, at[..., None], 1), 0)
    N = np.roll(P, -1, 1)
    return np.abs((P[..., 0] * N[..., 1] - P[..., 1] * N[..., 0]).sum(1)) / 2, P.mean(1)


def preview(module, tier, short):
    """the same for a set film that tools/film_preview.py can play without Studio: three pictures a shot, the models as they are on the disk"""
    import film_preview as V
    import creature_bones as C
    rows, files = V.play(module, tier, short)
    shape, found, shot, cam, here = {}, {}, None, None, {}
    for r in [*rows, ["SHOT"]]:
        if r[0] == "SHOT":
            if here:
                picture(list(here.values()), cam, here, found, f"shot {shot[1]}", float(shot[2]))
            if len(r) > 1:
                v = [float(x) for x in r[3].split()]
                shot, here = r, {}
                cam = (np.array(v[:3]), np.array(v[3:]).reshape(3, 3), math.degrees(2 * math.atan(12 / float(r[4]))), 16 / 9)
        elif r[0] == "PART" and r[1] in files:
            if r[1] not in shape:
                j, blob = C.read(pathlib.Path(files[r[1]]))
                for n in j["nodes"]:
                    if "mesh" in n:
                        vs, fs, k = [], [], 0
                        for q in j["meshes"][n["mesh"]]["primitives"]:
                            v = C.get(j, blob, q["attributes"]["POSITION"]) * (-1, 1, -1)
                            vs.append(v); fs.append(C.get(j, blob, q["indices"]).astype(int).reshape(-1, 3) + k)
                            k += len(v)
                        v = np.concatenate(vs)
                        shape[n["name"]] = v - (v.min(0) + v.max(0)) / 2, np.concatenate(fs)
            if r[1] not in shape:
                continue
            p = Part.__new__(Part)
            v = [float(x) for x in r[3].split()]
            p.i, p.path, p.name, p.at, p.r = len(here), r[1], r[1], np.array(v[:3]), np.array(v[3:]).reshape(3, 3)
            p.old, k = (p.at, p.r), np.array([float(x) for x in r[2].split()])
            p.world = lambda p=p, k=k: ((shape[p.name][0] * k) @ p.r.T + p.at, shape[p.name][1])
            here[p.i] = p
    return found


_own = {}


def own(i, size):
    """faces of one mesh that lie in each other: [(area, normal, place)] at this size"""
    if i not in _own:
        v, f, _ = mesh(i)
        w = (v * size)[f]
        n = np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0])
        big = np.linalg.norm(n, axis=1)
        ok = big > 2e-3
        w, n = w[ok], n[ok] / big[ok, None]
        d = (w[:, 0] * n).sum(1)
        found, who = {}, np.zeros(len(w), int)
        for off in (0, 1):
            code = np.c_[np.round(n * 500), np.floor(d / (2 * NEAR) + off / 2)].astype(np.int64) @ np.array([1, 1009, 1009 ** 2, 1009 ** 3 + 7])
            order = np.argsort(code, kind="stable")
            for g in np.split(order, np.flatnonzero(np.diff(code[order])) + 1):
                if len(g) > 1:
                    pairs(w, who, n, g, None, found, "", 0, True)
        _own[i] = found
    return _own[i]


def pairs(w, who, n, g, parts, found, shot, t, alone=False, lens=None, once=None):
    a = n[g[0]]
    x = np.cross(a, (0, 1, 0) if abs(a[1]) < .9 else (1, 0, 0))
    x /= np.linalg.norm(x)
    y = np.cross(a, x)
    q = np.stack([w[g] @ x, w[g] @ y], -1)  # (k, 3, 2)
    lo, hi = q.min(1), q.max(1)
    order = np.argsort(lo[:, 0])
    q, lo, hi, ids = q[order], lo[order], hi[order], who[g][order]
    end = np.searchsorted(lo[:, 0], hi[:, 0] - 1e-3)
    I = np.repeat(np.arange(len(q)), np.maximum(end - np.arange(len(q)) - 1, 0))
    if not len(I):
        return
    if len(I) > 4_000_000:  # shortcut: a plane with that many faces is looked at in part, take smaller boxes when it happens
        I = I[:4_000_000]
    start = np.concatenate([[0], np.cumsum(np.maximum(end - np.arange(len(q)) - 1, 0))])[:-1]
    J = np.arange(len(I)) - start[I] + I + 1
    ok = ((ids[I] != ids[J]) | alone) & (np.minimum(hi[I, 1], hi[J, 1]) - np.maximum(lo[I, 1], lo[J, 1]) > 1e-3) & (np.minimum(hi[I, 0], hi[J, 0]) - np.maximum(lo[I, 0], lo[J, 0]) > 1e-3)
    I, J = I[ok], J[ok]
    if once is not None:  # the first raster has had them
        k = once[g][order]
        I, J = I[k[I] != k[J]], J[k[I] != k[J]]
    if lens is not None and len(I):  # near the lens a depth picture tells far less than a hundredth of a stud
        at, far = (w[g][order][:, 0] @ a), np.linalg.norm(w[g][order].mean(1) - lens, axis=1)
        ok = np.abs(at[I] - at[J]) < np.minimum(NEAR, far[I] / 2500)
        I, J = I[ok], J[ok]
    for s in range(0, len(I), 200000):
        i, j = I[s:s + 200000], J[s:s + 200000]
        A, B = q[i], q[j]
        deep = np.full(len(i), 1e9)
        for T, U in ((A, B), (B, A)):
            for e in range(3):
                d = T[:, (e + 1) % 3] - T[:, e]
                m = np.stack([-d[:, 1], d[:, 0]], -1)
                m /= np.maximum(np.linalg.norm(m, axis=1), 1e-9)[:, None]
                pa, pb = (A * m[:, None]).sum(2), (B * m[:, None]).sum(2)
                deep = np.minimum(deep, np.minimum(pa.max(1), pb.max(1)) - np.maximum(pa.min(1), pb.min(1)))
        common, mid = lap(A, B)
        for k in np.flatnonzero(deep > .02):
            a_, b_ = ids[i[k]], ids[j[k]]
            if not alone and min(parts[a_].t, parts[b_].t) > .02:  # two see-through ones are drawn one over the other, in no depth picture: nothing flickers
                continue
            if not alone:
                spot, go = w[g][order][i[k]].mean(0), []
                for o in (parts[a_], parts[b_]):
                    go.append(float(a @ (spot - (o.old[1] @ (o.r.T @ (spot - o.at)) + o.old[0]))))
                if abs(go[0] - go[1]) > .02:
                    continue
            size = float(common[k]) if not alone else min(abs((T[k, 1, 0] - T[k, 0, 0]) * (T[k, 2, 1] - T[k, 0, 1]) - (T[k, 1, 1] - T[k, 0, 1]) * (T[k, 2, 0] - T[k, 0, 0])) / 2 for T in (A, B))
            key = tuple(np.round(w[g][order][i[k]].mean(0), 1)) if alone else tuple(sorted((parts[a_].path, parts[b_].path)))
            r = found.setdefault(key, {"area": 0, "shots": {}, "normal": " ".join(f"{x:.2f}" for x in a), "deep": 0, "at": None, "ids": (a_, b_), "spots": []})
            r["area"] = max(r["area"], size) if alone else r["area"] + size
            if not alone:
                r["spots"].append(mid[k, 0] * x + mid[k, 1] * y + float(w[g][order][i[k], 0] @ a) * a)
            r["deep"] = max(r["deep"], float(deep[k]))
            r["shots"].setdefault(shot, t)


# ---------------------------------------------------------------------------------------------------------------- the light on every part

def kind_of(p):
    """how a part gets its light: painted (soft light in its colours), flat, and what shines by itself"""
    if p.mat in ("Neon", "ForceField", "Glass"):
        return p.mat.lower()
    m = mesh(p.mesh) if p.mesh.isdigit() else None
    if p.tex in ("Decal", "SurfaceGui") and not m:
        return "picture"
    if m:
        c = m[2].astype(float)
        v = m[0][m[1]] * p.size
        area = np.linalg.norm(np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]), axis=1)
        g = (area * ((c.max(1) - c.min(1)) / np.maximum(c.max(1), 12) > .03)).sum() / max(area.sum(), 1e-9)
        return f"{'painted' if g > .12 else 'flat'}{'+picture' if p.tex else ''}"
    return "flat" + ("+picture" if p.tex else "") + "-part"


def shade(path):
    """{(kind, shadow): {part: the largest share of the picture it takes}}"""
    out = {}
    for t, shot, cam, parts, full in frames(path):
        if not full:
            continue
        for p in parts.values():
            if not p.on or p.t > .9 or p.owner[0] in "W":
                continue
            v = CUBE * p.size @ p.r.T + p.at
            xy, far = seen(cam, v)
            if (far < .3).all():
                continue
            a, b = np.clip(xy.min(0), -1, 1), np.clip(xy.max(0), -1, 1)
            share = float(np.prod(b - a) / 4) if (far > .3).all() else .05
            if share > .0005:
                r = out.setdefault((p.owner[0], kind_of(p), p.cast), {})
                n = re.sub(r"^RevealFilm\.", "", p.path)
                r[n] = max(r.get(n, 0), share)
    return out


# ---------------------------------------------------------------------------------------------------------------- pets

_cloud = {}


def cloud(p, step=.3):
    """points on a part's skin, its own space at its size now"""
    key = (p.mesh or p.kind, *np.round(p.size, 2))
    if key not in _cloud:
        v, f = p.shape()
        a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
        long = max(step, .02 * float(p.size.max()))
        out = [v]
        n = np.ceil(np.maximum(np.linalg.norm(b - a, axis=1), np.maximum(np.linalg.norm(c - a, axis=1), np.linalg.norm(c - b, axis=1))) / long).astype(int).clip(1, 24)
        for k in np.unique(n):
            if k > 1:
                w = np.array([(i, j) for i in range(k + 1) for j in range(k + 1 - i)]) / k
                q = n == k
                out.append((a[q][:, None] + (b - a)[q][:, None] * w[None, :, :1] + (c - a)[q][:, None] * w[None, :, 1:]).reshape(-1, 3))
        pts = np.concatenate(out)
        _, one = np.unique(np.round(pts / (long / 2)), axis=0, return_index=True)
        _cloud[key] = pts[one]
    return _cloud[key]


def ground(v, parts, top):
    """the height of the set under each of the points, looking down from `top` above them; nan = nothing"""
    best = np.full(len(v), np.nan)
    lo, hi = v.min(0), v.max(0)
    for p in parts:
        r = np.abs(p.r) @ (p.size / 2)
        if (p.at[[0, 2]] - r[[0, 2]] > hi[[0, 2]]).any() or (p.at[[0, 2]] + r[[0, 2]] < lo[[0, 2]]).any() or p.at[1] - r[1] > hi[1] + top or p.at[1] + r[1] < lo[1] - 12:
            continue
        w, f = p.world()
        w = w[f]
        keep = (w[:, :, 0].max(1) > lo[0]) & (w[:, :, 0].min(1) < hi[0]) & (w[:, :, 2].max(1) > lo[2]) & (w[:, :, 2].min(1) < hi[2])
        w = w[keep]
        if not len(w):
            continue
        a, b, c = w[:, 0], w[:, 1], w[:, 2]
        det = (b[:, 2] - c[:, 2]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 2] - c[:, 2])
        ok = np.abs(det) > 1e-7
        a, b, c, det = a[ok], b[ok], c[ok], det[ok]
        x, z = v[:, None, 0], v[:, None, 2]
        u = ((b[:, 2] - c[:, 2]) * (x - c[:, 0]) + (c[:, 0] - b[:, 0]) * (z - c[:, 2])) / det
        s = ((c[:, 2] - a[:, 2]) * (x - c[:, 0]) + (a[:, 0] - c[:, 0]) * (z - c[:, 2])) / det
        y = u * a[:, 1] + s * b[:, 1] + (1 - u - s) * c[:, 1]
        y = np.where((u >= -1e-4) & (s >= -1e-4) & (u + s <= 1.0001) & (y < v[:, None, 1] + top), y, np.nan)
        if y.size:
            best = np.fmax(best, np.nanmax(np.where(np.isnan(y), -1e9, y), axis=1))
    best[best < -1e8] = np.nan
    return best


SOLID = re.compile(r"Torso$|Head$|Arm$|Hand$|Leg$|Foot$")  # (Handle = what he wears: its box is mostly air, its skin is measured)
FEET = re.compile(r"^(Leg|Shin|Foot|Paw)")
SKIP = re.compile(r"Blob|Trail|Aura|Spark|Lid|^Net\d")  # (Net: the light that water throws on the stones of Rare)


def pets(path):
    """[per pet and shot]: the gap under its feet, how deep he is in it, how still it stands"""
    rows = {}
    for t, shot, cam, parts, full in frames(path):
        on = [p for p in parts.values() if p.on and p.t < .9]
        his = [p for p in on if p.owner == "A" and SOLID.search(p.name)]
        floor = [p for p in on if p.owner == "S" and p.mat != "ForceField" and not SKIP.search(p.name) and p.t < .6]
        wings = [p for p in on if p.owner == "W" and p.size.max() > .3]
        wings = [p for p in wings if hasattr(p, "bones")] or wings
        by = {}
        for p in on:
            if p.owner[0] in "PB" and not SKIP.search(p.name):
                by.setdefault((p.owner, p.path.rsplit(".", 1)[0]), []).append(p)
        for (who, model), own in by.items():
            pts = {p.i: cloud(p) @ p.r.T + p.at for p in own}
            body = np.concatenate(list(pts.values()))
            xy, far = seen(cam, body)
            if not ((np.abs(xy) < 1).all(1) & (far > .3)).any():
                continue
            high = float(np.ptp(body[:, 1]))
            row = rows.setdefault((who, shot), {"n": 0, "gap": [], "sink": [], "touch": 0, "where": "", "wing": 0, "winged": "", "t": t, "high": high, "pose": [], "base": [], "at": []})
            row["n"] += 1
            # its feet
            legs = [p for p in own if FEET.search(p.name)] or own
            foot = np.concatenate([pts[p.i] for p in legs])
            low = foot[foot[:, 1] < foot[:, 1].min() + .02 * high + .05]
            low = low[np.linspace(0, len(low) - 1, min(len(low), 24)).astype(int)]
            y = ground(low, floor if high < 20 else [p for p in floor if not re.match("Caps|Moss|Pebble|Tuft|Grass", p.name)], 1.2 + .1 * high)  # (a giant treads on pebbles and mushrooms)
            shown, far = seen(cam, low)  # (a giant's feet below the picture or behind its card are nobody's business)
            if not np.isnan(y).all() and (high < 20 or ((np.abs(shown[:, 0]) < 1) & (shown[:, 1] > -.4) & (far > 0)).any()):
                gap = low[:, 1] - y
                row["gap"].append(float(np.nanmin(gap)))
                row["at"].append(t)
                row["legs"] = sum(bool(FEET.search(p.name)) for p in own)
            # he in it
            for a in his:
                xy, far = seen(cam, a.at[None])
                if np.abs(xy).max() > 1.05 or far[0] < .3:  # (out of the picture)
                    continue
                half = a.size / 2 - .06
                for p in own:
                    q = (pts[p.i] - a.at) @ a.r
                    inside = (half - np.abs(q)).min(1)
                    k = int(inside.argmax())
                    if inside[k] > row["touch"]:
                        row["touch"], row["where"], row["t"] = float(inside[k]), f"{a.name} in {p.name}", t
            for a, deep in deepest(his + [p for p in on if p.owner == "A" and p.name == "Handle"], own, cam):
                if deep > row["touch"]:
                    row["touch"], row["where"], row["t"] = deep, f"{a.name} in {who}", t
            for a, deep in deepest(wings, own, cam):
                if deep > row["wing"]:
                    row["wing"], row["winged"] = deep, f"{a.name} @{t:.1f}"
            # alive: how far each of its members turns against what carries it, and the whole of it against the ground
            trunk = next((p for p in own if p.name == "Body"), own[0])
            row["pose"].append((t, {p.name: trunk.r.T @ p.r for p in own if p is not trunk}, trunk.r, trunk.at - own[0].at * 0))
            row["base"].append(float(trunk.at[1]))
    return rows


def skin(p):
    """points on a part's skin and where each looks, in the world"""
    key = ("skin", p.mesh or p.kind, *np.round(p.size, 2))
    if key not in _cloud:
        v, f = p.shape()
        w = v[f]
        n = np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0])
        big = np.linalg.norm(n, axis=1)
        w, n = w[big > 1e-6], n[big > 1e-6] / big[big > 1e-6, None]
        edge = np.linalg.norm(w - np.roll(w, 1, 1), axis=2).max(1)
        k, out, way = np.ceil(edge / max(.3, .012 * float(p.size.max()))).astype(int).clip(1, 30), [], []
        for m in np.unique(k):
            g = np.array([(i + 1 / 3, j + 1 / 3) for i in range(m) for j in range(m - i)] + [(i + 2 / 3, j + 2 / 3) for i in range(m) for j in range(m - i - 1)]) / m
            q = w[k == m]
            out.append((q[:, None, 0] + (q[:, 1] - q[:, 0])[:, None] * g[None, :, :1] + (q[:, 2] - q[:, 0])[:, None] * g[None, :, 1:]).reshape(-1, 3))
            way.append(np.repeat(n[k == m], len(g), 0))
        _cloud[key] = np.concatenate(out), np.concatenate(way)
    v, n = _cloud[key]
    return v @ p.r.T + p.at, n @ p.r.T


def limbs(p):
    """points along the bones of a folding wing, out to the fingers' tips"""
    leaf = set(range(len(p.up))) - set(p.up)
    out = []
    for i, u in enumerate(p.up):
        if u >= 0:
            a, b = p.bones[u], p.bones[i]
            out.append(a + (b - a) * np.linspace(0, 1, 2 + int(np.linalg.norm(b - a) / .3))[:, None])
            if i in leaf:  # (the last link has no bone at its end: as long as the one before it)
                out.append(b + (b - a) * np.linspace(.2, 1, 5)[:, None])
    return np.concatenate(out)


def deepest(his, own, cam):
    """how deep the skin of each of these parts of his lies under the skin of that creature, where the lens sees it: [(part, studs)]"""
    from scipy.spatial import cKDTree
    if not his:
        return []
    feet = [p.at[1] + p.size[1] / 2 for p in his if p.name.endswith("Foot")]
    V = [limbs(p) if hasattr(p, "bones") else skin(p)[0] for p in his]
    # (his coat hangs .2 under his own soles: of what he wears only what is over his ankles counts, his feet are measured themselves)
    V = [v[v[:, 1] > max(feet)] if p.name == "Handle" and feet else v for p, v in zip(his, V)]
    his, V = [p for p, v in zip(his, V) if len(v)], [v for v in V if len(v)]
    lo, hi = np.min([v.min(0) for v in V], 0), np.max([v.max(0) for v in V], 0)
    near = [p for p in own if (p.at - np.linalg.norm(p.size) / 2 < hi).all() and (p.at + np.linalg.norm(p.size) / 2 > lo).all()]
    if not near:
        return []
    got = [skin(p) for p in near]
    at, way = np.concatenate([g[0] for g in got]), np.concatenate([g[1] for g in got])
    most = np.concatenate([np.full(len(g[0]), p.size.min() / 2 + .02) for p, g in zip(near, got)])  # (nothing lies deeper in a piece than half its thickness)
    ok = ((at > lo - 1) & (at < hi + 1)).all(1)
    if not ok.any():
        return []
    tree, at, way, most, out = cKDTree(at[ok]), at[ok], way[ok], most[ok], []
    for p, v in zip(his, V):
        far, k = tree.query(v, distance_upper_bound=4)
        k[~np.isfinite(far)] = 0
        deep = -((v - at[k]) * way[k]).sum(1)
        xy, before = seen(cam, v)
        deep[~np.isfinite(far) | (deep > most[k]) | (deep < .7 * far) | (np.abs(xy) > 1).any(1) | (before < .3)] = 0  # (nearest is not beside it: it lies under that skin, not beyond an edge)
        out.append((p, float(deep.max(initial=0))))
    return out


def stands(r):
    """the gaps of the times it stands: for half a second and longer its feet keep their height over the ground, near it"""
    at, gap = np.array(r["at"]), np.array(r["gap"])
    out, i = [], 0
    while i < len(at):
        j = i
        while j + 1 < len(at) and at[j + 1] - at[j] < .25 and abs(gap[j + 1] - gap[i]) < max(.12, .012 * r["high"]):
            j += 1
        if at[j] - at[i] >= .45 and abs(gap[i]) < .22 * r["high"]:
            out.append((float(np.median(gap[i:j + 1])), at[j] - at[i], at[i]))
        i = j + 1
    return out


GROUPS = {"head": r"^(Head|Neck)", "ears": r"^(Ear|Crest|Horn)", "jaw": "^Jaw", "tail": "^(Tail|Fluke|Coil)", "wings": "^(Wing|Case|Fin|Blades|Arm)", "legs": "^(Leg|Shin)"}


def moves(r):
    """degrees each kind of member turns within a second and a half (the middle of all such windows), and the trunk with its rise in hundredths of its height"""
    P = r["pose"]
    sets = {k: [n for n in P[0][1] if re.search(g, n)] for k, g in GROUPS.items()} if P else {}
    def spread(rs):
        far = 0
        for a in rs[::3]:
            for b in rs[::3]:
                far = max(far, math.degrees(math.acos(np.clip((np.trace(a.T @ b) - 1) / 2, -1, 1))))
        return far
    out = {}
    for s in range(0, max(len(P) - 14, 0), 5):
        w = P[s:s + 15]
        if w[-1][0] - w[0][0] > 2.2:
            continue
        for k, names in sets.items():
            if names:
                out.setdefault(k, []).append(max(spread([x[1][n] for x in w if n in x[1]]) for n in names))
        out.setdefault("body", []).append(spread([x[2] for x in w]))
        out.setdefault("rise", []).append(100 * float(np.ptp([x[3][1] for x in w])) / max(r["high"], .1))
    return {k: float(np.median(v)) for k, v in out.items()}


# ---------------------------------------------------------------------------------------------------------------- the report

def tell(found, every):
    z = sorted(((k, r) for k, r in found.items() if r["area"] > .05), key=lambda x: -x[1]["area"])
    print(f"  ZFIGHT {len(z)} pairs" + (f" (and {len(found) - len(z)} under a twentieth of a square stud)" if len(found) > len(z) else ""))
    for (a, b), r in z[: None if every else 12]:
        print(f"    {a} <> {b if b != a else '(another one)'}  face {r['area']:.2f} deep {r['deep']:.2f} normal {r['normal']} {' '.join(f'{s}@{t:.1f}' for s, t in list(r['shots'].items())[:4])}")
    return len(z)


def row(f):
    """one film for the table: its worst pair of faces, its worst gap under a standing foot, the deepest that he and his wings get into a pet or a boss"""
    z = max(zfight(f).items(), key=lambda x: x[1]["area"], default=(None, {"area": 0}))
    gap, deep, wing = (0, ""), (0, ""), (0, "")
    for (who, shot), r in pets(f).items():
        for g in stands(r) if r.get("legs") else []:
            over = abs(g[0]) / max(1, r["high"] / 15)  # (a giant: a hundredth of its height)
            if g[0] > .1 * r["high"]:  # it flies or leaps
                continue
            if over > gap[0]:
                gap = (over, f"{who.split(':')[1]} {g[0]:+.2f} @{g[2]:.1f}")
        if r["touch"] > deep[0]:
            deep = (r["touch"], f"{r['where']} of {who.split(':')[1]} @{r['t']:.1f}")
        if r["wing"] > wing[0]:
            wing = (r["wing"], f"{r['winged']} in {who.split(':')[1]}")
    name = " <> ".join(x.split(".")[-1] for x in z[0]) + f" @{list(z[1]['shots'].values())[0]:.1f}" if z[0] else ""
    return f.stem, (z[1]["area"], name), gap, deep, wing, len(unread)


def table(names, out):
    from concurrent.futures import ProcessPoolExecutor
    films = [f for f in sorted(DIR.glob("*.txt")) if any(re.search(n, f.stem) for n in names)]
    lines, bad = ["PASS = no pair over 1 square stud, no standing foot over 0.15 studs off the ground or in it (a giant: a hundredth of its height; over a tenth of its height it flies or leaps), he and his wings no deeper than 0.15 studs in a pet or a boss", "",
                  f"{'film':56} {'':5} {'pair sq':>8} {'foot':>5} {'body':>5} {'wings':>5}   where"], 0
    with ProcessPoolExecutor(6) as ex:
        for stem, z, gap, deep, wing, more in ex.map(row, films):
            ok = z[0] <= 1 and gap[0] <= .15 and deep[0] <= .15 and wing[0] <= .15 and not more
            bad += not ok
            lines.append(f"{stem:56} {'PASS' if ok else 'FAIL'} {z[0]:8.2f} {gap[0]:5.2f} {deep[0]:5.2f} {wing[0]:5.2f}   " + "; ".join(x[1] for x, most in ((z, .3), (gap, .1), (deep, .1), (wing, .1)) if x[0] > most) + (f"  {more} MESHES NOT READ" if more else ""))
            print(lines[-1][:230], flush=True)
    lines.append(f"\n{len(films) - bad} of {len(films)} PASS")
    pathlib.Path(out).write_text("\n".join(lines), encoding="utf-8")
    print(lines[-1], out)


def report(names, what, every):
    bad = {"z": 0, "feet": 0, "touch": 0, "still": 0}
    for f in sorted(DIR.glob("*.txt")):
        if not any(n in f.stem for n in names):
            continue
        print(f"== {f.stem}")
        if "shade" in what:
            for (o, k, cast), r in sorted(shade(f).items(), key=lambda x: -sum(x[1].values())):
                top = sorted(r.items(), key=lambda x: -x[1])
                print(f"  {o} {k:16} {'shadow' if cast else '      '} {len(r):4} parts: " + ", ".join(f"{n} {100 * s:.0f}%" for n, s in top[: None if every else 9]))
        if "z" in what:
            bad["z"] += tell(zfight(f), every)
        if unread:
            print(f"  NOT TRUE YET: {len(unread)} meshes are not read and count as plain boxes, run `meshes` until nothing is left")
        if "pets" in what:
            for (who, shot), r in pets(f).items():
                most = max(.15, .01 * r["high"])
                still, live, notes = stands(r), moves(r), []
                off = [x for x in still if abs(x[0]) > most]
                if r.get("legs") and off:
                    g = max(off, key=lambda x: abs(x[0]))
                    notes.append(f"{'FLOATS' if g[0] > 0 else 'SINKS'} {g[0]:.2f} for {g[1]:.1f} s @{g[2]:.1f}")
                    bad["feet"] += 1
                if r["touch"] > .12:
                    notes.append(f"TOUCH {r['touch']:.2f} {r['where']} @{r['t']:.1f}")
                if r["wing"] > .12:
                    notes.append(f"WINGS {r['wing']:.2f} {r['winged']}")
                    bad["touch"] += 1
                if live and live.get("head", 99) < 4 and live["body"] < 2.5 and live.get("wings", 0) < 20:
                    notes.append("STIFF")
                    bad["still"] += 1
                if every or notes:
                    print(f"  {who:30} {shot:20} {r['n'] / 10:4.1f} s high {r['high']:5.1f}  stands {' '.join(f'{x[0]:.2f}/{x[1]:.1f}s' for x in still[:4]) or '-':24} {' '.join(f'{k} {v:.0f}' for k, v in live.items()):62} {'; '.join(notes)}")
    print("TOTAL", bad)
    return bad


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["meshes"]:
        meshes()
    elif a[:1] == ["report"]:
        flags = {"z", "shade", "pets", "all"}
        what = {x for x in a[1:] if x in flags - {"all"}} or flags
        report([x for x in a[1:] if x not in flags] or [""], what, "all" in a)
    elif a[:1] == ["table"]:  # table <out.txt> <part of a name, or a pattern ...>
        table(a[2:], a[1])
    elif a[:1] == ["preview"]:
        n = 0
        for x in a[1:]:
            if x != "all":
                module, tier, *more = x.split(":")
                print(f"== {module} {tier}")
                n += tell(preview(module, int(tier), bool(more)), "all" in a)
        print("TOTAL", n)
    else:
        print(__doc__)
