"""Coordinator only, Edit mode (Day 5): upload the stud-blocky lobby props (tools/art/hub_stations.py and hub_decor.py
output in assets/models/HubProps + hub_stations.json / hub_decor.json), insert each into the open place and build
ReplicatedStorage.Assets.Props.<Name> for WorldBuilder Hub.luau / Plots.luau (Util.Asset).

  python tools/hub_props_swap.py [Name ...] [--upload-only | --no-upload]     (no names = every prop in the two JSONs)

Template: no Root part; WorldPivot at the origin = the centre of the prop's footprint on the ground, front = -Z; each
object's MeshPart at CFrame.new(centres[name]) (the GLB import centres each MeshPart on its own box). Per MeshPart the
attribute Kind: main (vertex colours, the stud tile as TextureID when the JSON says stud), glow (Neon in glow_color) or
tint (white, no texture: the builder tints it through MeshPart.Color, which a TextureID would hide) or glass (a see-through
shell: the JSON's "glass" gives its colour and transparency, tools/art/frost_props.py). The main object's
attribute Collide is true when its CollisionFidelity was set here (COLLIDE below), so the builder may turn CanCollide on
instead of adding collider parts (every part counts against the 2,500 world budget)."""
import json, pathlib, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
DIR = ROOT / "assets" / "models" / "HubProps"
STUD = "rbxassetid://85038186601744"  # assets/textures/StudRelief.png (assets/uploads.json)
INFO = {}
for f in sorted(DIR.glob("hub_*.json")):  # hub_stations, hub_decor, hub_surround and every later prop script's own file
    INFO.update(json.loads(f.read_text(encoding="utf-8")))
IDS = sorted(INFO)
COLLIDE = {"HubWingShop": "PreciseConvexDecomposition", "HubShrine": "PreciseConvexDecomposition", "HubChest": "PreciseConvexDecomposition",
           "StarStatue": "PreciseConvexDecomposition", "PadPylon": "PreciseConvexDecomposition",
           "HubSurround": "Box", "RimPost": "Box", "Hedge": "Box", "Planter": "Box", "Bench": "Box", "Crates": "Box", "LampPost": "Box"}

STAGE = r"""
local RS = game:GetService("ReplicatedStorage")
local HttpService = game:GetService("HttpService")
local m = game:GetService("ServerStorage").AssetInbox:FindFirstChild("__NAME__")
assert(m, "insert missing")
local folder = RS.Assets.Props
local cur = folder:FindFirstChild("__ID__")
if cur then
	cur:Destroy()
end
local info = HttpService:JSONDecode(__INFO__)
local out = Instance.new("Model")
out.Name = "__ID__"
local rep = {}
for name, c in info.centres do
	local part = m:FindFirstChild(name, true)
	assert(part and part:IsA("MeshPart"), "no MeshPart " .. name)
	part.CFrame = CFrame.new(c[1], c[2], c[3])
	part.Anchored = true
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
	part.Material = Enum.Material.SmoothPlastic
	part.Color = Color3.new(1, 1, 1)
	for _, ch in part:GetChildren() do
		if ch:IsA("SurfaceAppearance") then
			ch:Destroy()
		end
	end
	local kind = if string.sub(name, -4) == "Glow" then "glow" elseif string.sub(name, -4) == "Tint" then "tint" else "main"
	kind = if info.kinds and info.kinds[name] then info.kinds[name] else kind -- a prop script may name the kind (hub_workshop: WingStand is tint)
	for aname, pos in (if info.mounts and info.mounts[name] then info.mounts[name] else {}) do -- Attachments in prop space
		local att = Instance.new("Attachment")
		att.Name = aname
		att.Position = Vector3.new(pos[1] - c[1], pos[2] - c[2], pos[3] - c[3])
		att.Parent = part
	end
	part.TextureID = if kind == "main" and info.stud and info.stud[name] then "__STUD__" else ""
	part.CastShadow = kind == "main"
	if kind == "glow" and info.glow_color then
		local g = info.glow_color
		part.Color = Color3.fromRGB(g[1], g[2], g[3])
		part.Material = Enum.Material.Neon
	elseif kind == "glass" then
		local g = info.glass[name]
		part.Color, part.Transparency = Color3.fromRGB(g[1], g[2], g[3]), g[4]
	end
	part:SetAttribute("Kind", kind)
	local note = ""
	if kind == "main" and "__COLLIDE__" ~= "" then
		local ok = pcall(function()
			part.CollisionFidelity = Enum.CollisionFidelity["__COLLIDE__"]
		end)
		part:SetAttribute("Collide", ok)
		note = " collide=" .. tostring(ok) .. ":" .. part.CollisionFidelity.Name
	end
	part.Parent = out
	table.insert(rep, string.format("%s %.1fx%.1fx%.1f%s", name, part.Size.X, part.Size.Y, part.Size.Z, note))
end
if info.places then -- many copies of a few kinds (HubSurroundTrees): { object, x, y, z, yaw in degrees, size }
	local kinds = {}
	for n in info.centres do
		kinds[n] = out:FindFirstChild(n)
	end
	for _, p in info.places do
		local c, s, t = info.centres[p[1]], p[6], kinds[p[1]]:Clone()
		t.Size *= s
		t.CFrame = CFrame.new(p[2], p[3], p[4]) * CFrame.Angles(0, math.rad(p[5]), 0) * CFrame.new(c[1] * s, c[2] * s, c[3] * s)
		t.Parent = out
	end
	for _, t in kinds do
		t:Destroy()
	end
end
out.WorldPivot = CFrame.new()
out:SetAttribute("Tris", info.tris)
out:SetAttribute("AssetId", "__AID__")
out:SetAttribute("HubProp", true)
out.Parent = folder
m:Destroy()
local cf, size = out:GetBoundingBox()
return string.format("OK %d parts, box %.1fx%.1fx%.1f at %.2f,%.2f,%.2f: %s", #rep, size.X, size.Y, size.Z, cf.X, cf.Y, cf.Z, table.concat(rep, " | "))
"""


def last_id(glb):
    log = json.loads((ROOT / "assets" / "uploads.json").read_text(encoding="utf-8"))
    hits = [e for e in log if pathlib.Path(e.get("file", "")).name == glb.name and "HubProps" in e.get("file", "")]
    return hits[-1]["assetId"] if hits else None


def upload(tid):
    glb = DIR / f"{tid}.glb"
    res = subprocess.run([sys.executable, str(ROOT / "tools" / "oc_upload.py"), str(glb.relative_to(ROOT)),
                          "--name", f"Constellation_HubProp_{tid}", "--desc", "Constellation stud-blocky lobby prop"],
                         capture_output=True, text=True, cwd=ROOT)
    line = [s for s in res.stdout.splitlines() if s.startswith("{")]
    if res.returncode or not line:
        print("UPLOAD FAILED", tid, res.stdout[-300:], res.stderr[-300:], flush=True)
        return None
    return json.loads(line[-1])["assetId"]


def main():
    args = sys.argv[1:]
    ids = [a for a in args if a in IDS] or IDS
    aids = {}
    for tid in ids:
        aid = last_id(DIR / f"{tid}.glb") if "--no-upload" in args else None
        aids[tid] = aid or upload(tid)
        print("asset", tid, aids[tid], flush=True)
    if "--upload-only" in args:
        return
    print(studio.run('local f = game:GetService("ServerStorage"):FindFirstChild("AssetInbox") or Instance.new("Folder") '
                     'f.Name = "AssetInbox" f.Parent = game:GetService("ServerStorage") return "inbox ok"'))
    for tid in ids:
        aid = aids.get(tid)
        if not aid:
            continue
        name = f"HubProp_{tid}"
        studio.run(f'local o = game:GetService("ServerStorage").AssetInbox:FindFirstChild("{name}") if o then o:Destroy() end return "x"')
        out = studio.call("insert_asset", {"assetId": str(aid), "assetName": name, "assetType": "Model",
                                           "parentPath": "game.ServerStorage.AssetInbox"})
        if '"status":"error"' in str(out):  # a fresh upload can still be processing: wait once and retry
            time.sleep(12)
            out = studio.call("insert_asset", {"assetId": str(aid), "assetName": name, "assetType": "Model",
                                               "parentPath": "game.ServerStorage.AssetInbox"})
        print("insert", tid, aid, "->", str(out)[-120:], flush=True)
        time.sleep(1)
        code = (STAGE.replace("__NAME__", name).replace("__ID__", tid).replace("__AID__", str(aid)).replace("__STUD__", STUD)
                .replace("__COLLIDE__", COLLIDE.get(tid, "")).replace("__INFO__", studio.lstr(json.dumps(INFO[tid]))))
        print("stage", tid, "->", studio.run(code)[-420:], flush=True)


if __name__ == "__main__":
    main()
