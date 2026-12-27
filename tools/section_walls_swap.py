"""Coordinator only, Edit mode (Day 4): upload the section wall meshes (tools/art/section_walls.py output in
assets/models/SectionWalls + section_walls.json) and the walls round the gates (tools/art/gate_walls.py output in
assets/models/GateWalls + gate_walls.json), insert each into the open place and build
ReplicatedStorage.Assets.CorridorProps.<Name> for Corridor.luau (buildWalls), the same way tools/sky_props_swap.py
installs the corridor props.

  python tools/section_walls_swap.py [Name ...]     (no names = all)   add --no-upload to reuse the last logged id

Template: no Root part; WorldPivot at the origin = the wall's bounding-box centre (a gate wall's: the gate's middle); the detailed front faces -Z. The main
mesh keeps its vertex colours (Color white, SmoothPlastic); <Name>Glow is Neon in glow_color."""
import json, pathlib, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
INFO, HOME = {}, {}
for folder, file in (("SectionWalls", "section_walls.json"), ("GateWalls", "gate_walls.json")):
    d = ROOT / "assets" / "models" / folder
    if (d / file).exists():
        new = json.loads((d / file).read_text(encoding="utf-8"))
        INFO.update(new)
        HOME.update(dict.fromkeys(new, d))
IDS = sorted(INFO)

STAGE = r"""
local RS = game:GetService("ReplicatedStorage")
local HttpService = game:GetService("HttpService")
local m = game:GetService("ServerStorage").AssetInbox:FindFirstChild("__NAME__")
assert(m, "insert missing")
local folder = RS.Assets.CorridorProps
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
	part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = false, false, false, false
	part.Material = Enum.Material.SmoothPlastic
	part.Color = Color3.new(1, 1, 1)
	if string.sub(name, -4) == "Glow" and info.glow_color then
		local g = info.glow_color
		part.Color = Color3.fromRGB(g[1], g[2], g[3])
		part.Material = Enum.Material.Neon
	end
	part.Parent = out
	table.insert(rep, string.format("%s %.1fx%.1fx%.1f", name, part.Size.X, part.Size.Y, part.Size.Z))
end
out.WorldPivot = if info.at then CFrame.new(-info.at[1], -info.at[2], -info.at[3]) else CFrame.new()
local tris = info.tris
if type(tris) == "table" then
	tris = 0
	for _, n in info.tris do
		tris += n
	end
end
out:SetAttribute("Tris", tris)
out:SetAttribute("AssetId", "__AID__")
out:SetAttribute("Vox", true)
out.Parent = folder
m:Destroy()
local cf, size = out:GetBoundingBox()
return string.format("OK %d parts, box %.1fx%.1fx%.1f at %.2f,%.2f,%.2f: %s", #rep, size.X, size.Y, size.Z, cf.X, cf.Y, cf.Z, table.concat(rep, " | "))
"""

def last_id(glb):
    log = json.loads((ROOT / "assets" / "uploads.json").read_text(encoding="utf-8"))
    hits = [e for e in log if pathlib.Path(e.get("file", "")).name == glb.name and glb.parent.name in e.get("file", "")]
    return hits[-1]["assetId"] if hits else None


def main():
    args = sys.argv[1:]
    ids = [a for a in args if a in IDS] or IDS
    print(studio.run('local f = game:GetService("ServerStorage"):FindFirstChild("AssetInbox") or Instance.new("Folder") '
                     'f.Name = "AssetInbox" f.Parent = game:GetService("ServerStorage") return "inbox ok"'))
    for tid in ids:
        glb = HOME[tid] / f"{tid}.glb"
        info = INFO[tid]
        aid = last_id(glb) if "--no-upload" in args else None
        if not aid:
            res = subprocess.run([sys.executable, str(ROOT / "tools" / "oc_upload.py"), str(glb.relative_to(ROOT)),
                                  "--name", f"Constellation_SectionWall_{tid}", "--desc", "Constellation stud-voxel section wall"],
                                 capture_output=True, text=True, cwd=ROOT)
            line = [s for s in res.stdout.splitlines() if s.startswith("{")]
            if res.returncode or not line:
                print("UPLOAD FAILED", tid, res.stdout[-300:], res.stderr[-300:])
                continue
            aid = json.loads(line[-1])["assetId"]
        name = f"SectionWall_{tid}"
        studio.run(f'local o = game:GetService("ServerStorage").AssetInbox:FindFirstChild("{name}") if o then o:Destroy() end return "x"')
        out = studio.call("insert_asset", {"assetId": str(aid), "assetName": name, "assetType": "Model",
                                           "parentPath": "game.ServerStorage.AssetInbox"})
        if '"status":"error"' in str(out):  # a fresh upload can still be processing: wait once and retry
            time.sleep(12)
            out = studio.call("insert_asset", {"assetId": str(aid), "assetName": name, "assetType": "Model",
                                               "parentPath": "game.ServerStorage.AssetInbox"})
        print("insert", tid, aid, "->", str(out)[-160:])
        time.sleep(1)
        slim = info
        code = (STAGE.replace("__NAME__", name).replace("__ID__", tid).replace("__AID__", str(aid))
                .replace("__INFO__", studio.lstr(json.dumps(slim))))
        print("stage", tid, "->", studio.run(code)[-500:])


if __name__ == "__main__":
    main()
