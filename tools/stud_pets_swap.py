"""Coordinator only, Edit mode (Day 3 P3): upload the stud-blocky pets (tools/art/stud_pets.py output in
assets/models/StudPets), insert each into the open place and build ReplicatedStorage.Assets.Pets.<Id> as an articulated
rig for PetVisualController. The Day 2 generate_mesh pets leave Assets.Pets for ServerStorage.QA_Keep.Day2Pets (never
used again; kept only for rollback).

  python tools/stud_pets_swap.py [Id ...]        (no ids = all 24)   add --no-upload to reuse the last logged asset id
  python tools/stud_pets_swap.py --sculpt [Id ...]   Day 6: the voxel-sculpted pets (tools/art/sculpt_pets.py output in
                                                     assets/models/SculptPets, same contract). Without --sculpt the Day 4
                                                     pets go back in (rollback: add --no-upload). Since 2026-12-27 it takes
                                                     the shaded models of assets/models/PetsLit: run tools/art/petlight.py first

Template: an invisible 1x1x1 Root at the origin (= bottom centre, front -Z) and one MeshPart per JSON part at
CFrame.new(bbox_center_roblox) (the GLB import centres each MeshPart on its box). Attributes per part: Kind (part / face /
glow), Motion (breathe, nod, flap, swish, ... see PetVisualController.motionCF), JointParent; a "Joint" Attachment marks
pivot_roblox so the hinge follows Model:ScaleTo. Glows are Neon in glow_color; parts and faces keep their vertex colours.
Day 21: eyelids are Kind lid (LidL / LidR, more pairs LidL2 / LidR2 on a pet with more heads), Motion follow,
JointParent the part their eye sits on, the Joint at the middle of their top edge; Transparency 1 at rest (open eyes).
Day 4: body parts (Kind part) also carry the shared stud tile (assets/textures/StudRelief.png, STUD below) through the
meshes' StudUV v1 layer, as the MeshPart's TextureID: the tile multiplies the vertex colours. (Measured in Studio: a
SurfaceAppearance drops the vertex colours, so it is not used. A TextureID hides Part.Color, which the mutation tints
use, so PetVisualController clears the TextureID of a mutated pet's tinted parts.)"""
import json, pathlib, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCULPT = "--sculpt" in sys.argv
DIRNAME = "SculptPets" if SCULPT else "StudPets"
DIR = ROOT / "assets" / "models" / DIRNAME
LIT = ROOT / "assets" / "models" / "PetsLit"  # 2026-12-27: the sculpted pets with light and shade in their colours (tools/art/petlight.py)
STUD = "rbxassetid://85038186601744"  # assets/textures/StudRelief.png (tools/section_sky_upload.py; assets/uploads.json)
IDS = sorted(p.stem for p in DIR.glob("*.json"))

STAGE = r"""
local RS = game:GetService("ReplicatedStorage")
local SS = game:GetService("ServerStorage")
local HttpService = game:GetService("HttpService")
local m = SS.AssetInbox:FindFirstChild("__NAME__")
assert(m, "insert missing")
local keep = SS:FindFirstChild("QA_Keep") or Instance.new("Folder")
keep.Name = "QA_Keep"
keep.Parent = SS
local day2 = keep:FindFirstChild("Day2Pets") or Instance.new("Folder")
day2.Name = "Day2Pets"
day2.Parent = keep
local pets = RS.Assets.Pets
local cur = pets:FindFirstChild("__ID__")
if cur then
	if cur:GetAttribute("Rig") ~= "StudBlocky" and not day2:FindFirstChild("__ID__") then
		cur.Parent = day2
	else
		cur:Destroy()
	end
end
local info = HttpService:JSONDecode(__INFO__)
local out = Instance.new("Model")
out.Name = "__ID__"
local root = Instance.new("Part")
root.Name = "Root"
root.Size = Vector3.new(1, 1, 1)
root.Transparency = 1
root.Anchored = true
root.CanCollide, root.CanQuery, root.CanTouch, root.CastShadow = false, false, false, false
root.CFrame = CFrame.new()
root.Parent = out
out.PrimaryPart = root
local rep = {}
for _, p in info.parts do
	local part = m:FindFirstChild(p.name, true)
	assert(part and part:IsA("MeshPart"), "no MeshPart " .. p.name)
	local c, pv = p.bbox_center_roblox, p.pivot_roblox
	part.CFrame = CFrame.new(c[1], c[2], c[3])
	part.Anchored = true
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
	part.CastShadow = p.kind == "part"
	part.Material = Enum.Material.SmoothPlastic
	part.Color = Color3.new(1, 1, 1)
	if p.kind == "glow" and p.glow_color then
		local g = p.glow_color
		part.Color = Color3.fromRGB(g[1], g[2], g[3])
		part.Material = Enum.Material.Neon
	end
	for _, c in part:GetChildren() do
		if c:IsA("SurfaceAppearance") then
			c:Destroy()
		end
	end
	-- Day 21 eyelids (kind "lid", LidL / LidR): skin with the head's stud tile, so a closed lid matches the head; hidden at
	-- rest (open eyes). Only the game's blink shows them.
	part.TextureID = if p.kind == "part" or p.kind == "lid" then "__STUD__" else ""
	part.Transparency = if p.kind == "lid" then 1 else 0
	part:SetAttribute("Kind", p.kind)
	part:SetAttribute("Motion", p.motion)
	if p.parent then
		part:SetAttribute("JointParent", p.parent)
	end
	for _, a in part:GetChildren() do
		if a:IsA("Attachment") then
			a:Destroy()
		end
	end
	local a = Instance.new("Attachment")
	a.Name = "Joint"
	a.Parent = part
	a.WorldPosition = Vector3.new(pv[1], pv[2], pv[3])
	part.Parent = out
	table.insert(rep, string.format("%s %.1fx%.1fx%.1f", p.name, part.Size.X, part.Size.Y, part.Size.Z))
end
out:SetAttribute("Rig", "StudBlocky")
if info.seat_y then -- Day 6: where a rider stands on this pet (tools/art/pet_seats.py), studs over the Root at scale 1
	out:SetAttribute("SeatY", info.seat_y)
end
out:SetAttribute("AssetId", "__AID__")
out.Parent = pets
-- the same shapes in greys, for the rare colours (tools/art/petlight.py, PetVisualController.applyMutation)
local greys = RS.Assets:FindFirstChild("PetsGrey") or Instance.new("Folder")
greys.Name = "PetsGrey"
greys.Parent = RS.Assets
if greys:FindFirstChild("__ID__") then
	greys["__ID__"]:Destroy()
end
local grey = Instance.new("Folder")
grey.Name = "__ID__"
for _, p in info.parts do
	local part = m:FindFirstChild("Grey_" .. p.name, true)
	if part then
		part:ClearAllChildren()
		part.Name = p.name
		part.Anchored = true
		part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
		part.Parent = grey
	end
end
if #grey:GetChildren() > 0 then
	grey.Parent = greys
end
m:Destroy()
local _, size = out:GetBoundingBox()
return string.format("OK %d parts, box %.1fx%.1fx%.1f: %s", #rep, size.X, size.Y, size.Z, table.concat(rep, " | "))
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
        glb = (LIT if SCULPT else DIR) / f"{tid}.glb"
        info = json.loads((DIR / f"{tid}.json").read_text(encoding="utf-8"))
        aid = last_id(glb) if "--no-upload" in args else None
        if not aid:
            res = subprocess.run([sys.executable, str(ROOT / "tools" / "oc_upload.py"), str(glb.relative_to(ROOT)),
                                  "--name", f"Constellation_{'SculptPet' if SCULPT else 'StudPet'}_{tid}", "--desc",
                                  "Constellation stud-blocky pet"],
                                 capture_output=True, text=True, cwd=ROOT)
            line = [s for s in res.stdout.splitlines() if s.startswith("{")]
            if res.returncode or not line:
                print("UPLOAD FAILED", tid, res.stdout[-300:], res.stderr[-300:])
                continue
            aid = json.loads(line[-1])["assetId"]
        name = f"StudPet_{tid}"
        studio.run(f'local o = game:GetService("ServerStorage").AssetInbox:FindFirstChild("{name}") if o then o:Destroy() end return "x"')
        out = studio.call("insert_asset", {"assetId": str(aid), "assetName": name, "assetType": "Model",
                                           "parentPath": "game.ServerStorage.AssetInbox"})
        print("insert", tid, aid, "->", str(out)[-160:])
        time.sleep(1)
        slim = {"parts": info["parts"], "seat_y": info.get("seat_y")}
        code = (STAGE.replace("__NAME__", name).replace("__ID__", tid).replace("__AID__", str(aid)).replace("__STUD__", STUD)
                .replace("__INFO__", studio.lstr(json.dumps(slim))))
        print("stage", tid, "->", studio.run(code)[-500:])


if __name__ == "__main__":
    main()
