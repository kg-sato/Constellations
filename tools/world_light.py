"""world_light (owner, 2026-12-23: "I really liked that look of the clouds, for other parts pf the game, even if its not clouds, is
there a way to implement a similar look?"): puts the clouds' soft light (tools/art/relight.py) into models the game already has.
    python tools/world_light.py bake <path or glob under assets/models ...> [grow=2.5] [least=1800] [apart=1] [asis]     bakes the .glb files and uploads them; needs no Studio
                     (asis = no light: a model with its light in a picture, or one that stays as it is; only its faces that flicker are parted, unflicker.py)
    python tools/studio_lock.py <you> -- python tools/world_light.py put        Edit mode: the new meshes take the place of the old
put finds the template by its name and every copy by the mesh it shows, in the whole place: nothing is built again, nothing moves,
sizes, tints and textures stay. What is baked and what is in: assets/models/light.json."""
import concurrent.futures as cf, hashlib, json, pathlib, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
MODELS = ROOT / "assets" / "models"
LOG = MODELS / "light.json"
BLENDER = r"C:\Users\kgsat\Documents\Scheduler\build\tools\blender-4.3.2-windows-x64\blender.exe"
FOLDER = {"SectionWalls": "CorridorProps", "CorridorProps": "CorridorProps", "Vox/corridor": "CorridorProps", "Vox": "Props", "HubProps": "Props", "HubSoft": "Props", "WindTunnel": "WindTunnel",
          "FilmSets": "FilmSets", "Cutscene": "Cutscene", "RevealWorlds": "RevealWorlds"}
PUT = r"""
local rows = game:GetService("HttpService"):JSONDecode(__ROWS__)
local take, out = {}, {}
for _, r in rows do
	local ok, got = pcall(function() return game:GetObjects("rbxassetid://" .. r.id) end)
	local set = game.ReplicatedStorage.Assets[r.folder]
	local old = set:FindFirstChild(r.name) or set -- a film's set pieces come in one file and are templates of their own
	if not (ok and got[1]) then
		table.insert(out, "MISSING " .. r.name .. " " .. tostring(got))
		continue
	end
	local function meshes(m) local t = {} for _, p in m:GetDescendants() do if p:IsA("MeshPart") then table.insert(t, p) end end return t end
	local new, was, bad, gone = meshes(got[1]), meshes(old), nil, 0
	local pairs_ = {}
	for _, q in new do
		local mine
		for _, p in was do if p.Name == q.Name or (#new == 1 and #was == 1) then mine = p end end
		if not mine then gone += 1 -- a model that the game does not use any more
		elseif (mine.MeshSize - q.MeshSize).Magnitude > 0.02 * mine.MeshSize.Magnitude then bad = q.Name .. " has another size " .. tostring(q.MeshSize) .. " not " .. tostring(mine.MeshSize)
		else table.insert(pairs_, { mine.MeshId, q }) end
	end
	if gone > 0.5 * #new then bad = "only " .. #new - gone .. " of its " .. #new .. " parts are in the game" end
	if bad then
		table.insert(out, "REFUSED " .. r.name .. " " .. bad)
	else
		for _, x in pairs_ do take[x[1]] = { x[2], r.name } end
		if old ~= set then old:SetAttribute("AssetId", r.id) end
		table.insert(out, "ok " .. r.name)
	end
end
local n, tris = {}, 0
for _, root in { workspace, game.ReplicatedStorage, game.ServerStorage, game.StarterPlayer, game.ReplicatedFirst } do
	for _, p in root:GetDescendants() do
		local x = p:IsA("MeshPart") and take[p.MeshId]
		if x and p ~= x[1] then
			local tex, fid = p.TextureID, p.RenderFidelity
			if x[1].CollisionFidelity ~= p.CollisionFidelity then x[1].CollisionFidelity = p.CollisionFidelity end
			local size, cf = p.Size, p.CFrame
			p:ApplyMesh(x[1])
			p.TextureID, p.RenderFidelity, p.Size, p.CFrame = tex, fid, size, cf
			n[x[2]] = (n[x[2]] or 0) + 1
		end
	end
end
for k, c in n do table.insert(out, k .. " x" .. c) end
return "PUT " .. table.concat(out, " | ")"""


def rows():
    return json.loads(LOG.read_text(encoding="utf-8")) if LOG.exists() else {}


def save(d):
    LOG.write_text(json.dumps(d, indent=1, sort_keys=True), encoding="utf-8")


def bake(args):
    asis, args = "asis" in args, [a for a in args if a != "asis"]
    how = [a for a in args if "=" in a]    # for relight.py
    files = sorted({f for a in args if "=" not in a for f in MODELS.glob(a if a.endswith(".glb") else a + ".glb")})
    assert files, args
    heavy = sorted(files, key=lambda f: -f.stat().st_size)
    lots = [heavy[i::4] for i in range(4) if heavy[i::4]]

    def blend(lot):
        r = subprocess.run([BLENDER, "-b", "--factory-startup", "-t", "2", "-P", str(ROOT / "tools/art/relight.py"), "--", *map(str, lot), *how], capture_output=True, text=True)
        return [x for x in r.stdout.splitlines() if x.startswith("lit") or "Error" in x]
    with cf.ThreadPoolExecutor(4) as ex:
        for got in ex.map(blend, [] if asis else lots):
            print("\n".join(got), flush=True)
    with cf.ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda f: subprocess.run([sys.executable, str(ROOT / "tools/art/unflicker.py"), str(f)], check=True), files))
    done = rows()

    def up(f):
        key, sha = f.relative_to(MODELS).as_posix()[:-4], hashlib.sha1(f.read_bytes()).hexdigest()
        if done.get(key, {}).get("sha") == sha:
            return key, None
        r = subprocess.run([sys.executable, str(ROOT / "tools/oc_upload.py"), str(f), "--name", "Constellation " + f.stem], capture_output=True, text=True, cwd=ROOT)
        line = [x for x in r.stdout.splitlines() if x.startswith("{")]
        return key, {"sha": sha, "id": json.loads(line[-1])["assetId"], "in": False} if line else (r.stdout + r.stderr)[-200:]
    with cf.ThreadPoolExecutor(5) as ex:
        for key, r in ex.map(up, files):
            if isinstance(r, dict):
                done = {**rows(), key: r}
                save(done)
            elif r:
                print("UPLOAD FAILED", key, r)
    print("uploaded, not in yet:", sum(not v["in"] for v in rows().values()))


def put():
    if studio.playing():
        raise SystemExit("Studio is in Play mode: try again in Edit mode")
    todo = [k for k, v in rows().items() if not v["in"]]
    t0 = time.time()
    for i in range(0, len(todo), 12):
        if time.time() - t0 > 75:
            print("more to do: call put again")    # others wait for Studio too
            break
        lot = todo[i:i + 12]
        r = [{"name": k.rsplit("/", 1)[1], "folder": FOLDER[k.rsplit("/", 1)[0]], "id": rows()[k]["id"]} for k in lot]
        out = studio.run(PUT.replace("__ROWS__", studio.lstr(json.dumps(r))), "Edit")
        print(out[-1500:], flush=True)
        d = rows()
        for k in lot:
            d[k]["in"] = f"ok {k.rsplit('/', 1)[1]}" in out
        save(d)
        inst = MODELS / "Vox" / "corridor" / "installed.json"    # vox_install.py goes by this list
        j = json.loads(inst.read_text(encoding="utf-8"))
        j.update({k.rsplit("/", 1)[1]: {"sha": d[k]["sha"], "assetId": d[k]["id"]} for k in lot if k.startswith("Vox/corridor/") and d[k]["in"]})
        inst.write_text(json.dumps(j, indent=1), encoding="utf-8")
    print("not in yet:", [k for k, v in rows().items() if not v["in"]])


if __name__ == "__main__":
    bake(sys.argv[2:]) if sys.argv[1:2] == ["bake"] else put() if sys.argv[1:] == ["put"] else print(__doc__)
