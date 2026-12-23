"""Edit mode: upload the training's models (tools/art/wind_tunnel.py output in assets/models/WindTunnel) and build
ReplicatedStorage.Assets.WindTunnel.<Model>, which src/client/Flight/WindTunnel.luau clones. Run it in the queue:

  python tools/studio_lock.py <name> -- python tools/wind_tunnel_swap.py   [--no-upload = the last logged asset id] [--clean]

Each model's WorldPivot is its own origin, named in wind_tunnel.py. <Model>_Glow is Neon; <Model>_Tint is near white, the game colours it: both
start in the colours of the JSON. A gate carries the attribute Open: the width and height of its opening, or its radius if it is round.
Models that are in the place but no longer in the pack stay until --clean: the live code may still clone them."""
import json, pathlib, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
GLB = ROOT / "assets" / "models" / "WindTunnel" / "WindTunnel.glb"

STAGE = r"""
local assets = game:GetService("ReplicatedStorage").Assets
local box = game:GetService("ServerStorage").AssetInbox:FindFirstChild("WindTunnel")
assert(box, "insert missing")
local info = game:GetService("HttpService"):JSONDecode(__INFO__)
local folder = Instance.new("Folder")
folder.Name = "WindTunnel"
local rep = {}
for _, p in info.parts do
	local part = box:FindFirstChild(p.name, true)
	assert(part and part:IsA("MeshPart"), "no MeshPart " .. p.name)
	local s, c = p.bbox_size_roblox, p.bbox_center_roblox
	assert((part.Size - Vector3.new(s[1], s[2], s[3])).Magnitude < 0.05 + 0.01 * part.Size.Magnitude, "size of " .. p.name .. ": " .. tostring(part.Size))
	local id = p.name:match("^[^_]+")
	local model = folder:FindFirstChild(id)
	if not model then
		model = Instance.new("Model")
		model.Name = id
		model:SetAttribute("AssetId", "__AID__")
		model.Parent = folder
		table.insert(rep, id)
	end
	part.CFrame = CFrame.new(c[1], c[2], c[3])
	part.Anchored = true
	part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = false, false, false, false
	part.RenderFidelity = Enum.RenderFidelity.Precise
	part.Material = if p.kind == "glow" then Enum.Material.Neon else Enum.Material.SmoothPlastic
	local rgb = info.colors[p.name]
	part.Color = if rgb then Color3.fromRGB(rgb[1], rgb[2], rgb[3]) else Color3.new(1, 1, 1)
	part.TextureID = ""
	for _, ch in part:GetChildren() do
		if ch:IsA("SurfaceAppearance") or ch:IsA("Attachment") then ch:Destroy() end
	end
	part.Parent = model
	model:SetAttribute("Tris", (model:GetAttribute("Tris") or 0) + p.tris)
end
for _, model in folder:GetChildren() do
	model.WorldPivot = CFrame.new()
end
for name, o in info.open do
	folder[name]:SetAttribute("Open", if type(o) == "table" then Vector2.new(o[1], o[2]) else o)
end
local old = assets:FindFirstChild("WindTunnel")
if old then
	if not __CLEAN__ then
		for _, m in old:GetChildren() do
			if not folder:FindFirstChild(m.Name) then m.Parent = folder end
		end
	end
	old:Destroy()
end
folder.Parent = assets
box:Destroy()
return "OK " .. #rep .. " of " .. #folder:GetChildren() .. " models: " .. table.concat(rep, " ")
"""


def upload():
    res = subprocess.run([sys.executable, str(ROOT / "tools" / "oc_upload.py"), str(GLB.relative_to(ROOT)), "--name", "Constellation_WindTunnel",
                          "--desc", "Constellation training: valley of cloud, coin, three gates, padlock, storm cloud"], capture_output=True, text=True, cwd=ROOT)
    line = [s for s in res.stdout.splitlines() if s.startswith("{")]
    if res.returncode or not line:
        raise SystemExit("UPLOAD FAILED " + res.stdout[-300:] + res.stderr[-300:])
    return json.loads(line[-1])["assetId"]


def last_id():
    log = json.loads((ROOT / "assets" / "uploads.json").read_text(encoding="utf-8"))
    return [e["assetId"] for e in log if pathlib.Path(e.get("file", "")).name == GLB.name][-1]


def main():
    if studio.playing():
        raise SystemExit("Studio is in Play: someone is testing. Try again later.")
    info = json.loads(GLB.with_suffix(".json").read_text(encoding="utf-8"))
    aid = last_id() if "--no-upload" in sys.argv else upload()
    studio.run('local s = game:GetService("ServerStorage") local f = s:FindFirstChild("AssetInbox") or Instance.new("Folder") f.Name = "AssetInbox" f.Parent = s '
               'local o = f:FindFirstChild("WindTunnel") if o then o:Destroy() end return "inbox ok"')
    for _ in range(5):  # a fresh upload can still be processing
        out = studio.call("insert_asset", {"assetId": str(aid), "assetName": "WindTunnel", "assetType": "Model", "parentPath": "game.ServerStorage.AssetInbox"})
        if '"status":"error"' not in str(out):
            break
        time.sleep(12)
    print("insert", aid, "->", str(out)[-160:])
    time.sleep(1)
    out = studio.run(STAGE.replace("__AID__", str(aid)).replace("__INFO__", studio.lstr(json.dumps(info))).replace("__CLEAN__", str("--clean" in sys.argv).lower()))
    print(out[-600:])
    if f"OK {len({p['name'].split('_')[0] for p in info['parts']})} of" not in out:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
