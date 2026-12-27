"""Coordinator only, Edit mode (Day 3 P4): upload the wing tiers (made by tools/art/wild_wings.py and the
motif_*.py beside it, in assets/models/VoxelWings), insert each into the open place and build ReplicatedStorage.Assets.Wings.<Id> as the
Inner / Outer rig that HubServer.AttachWing joins and Flight/WingMotion drives. The Day 2 templates move once to
ServerStorage.QA_Keep.Day2Wings.

  python tools/voxel_wings_swap.py [Id ...]        (no ids = all sixteen)   add --no-upload to reuse the last logged asset id

Template: a Root part at the origin (= the wing attach point, AttachCFrame = attach_torso on the template) and one
MeshPart per JSON part at Root * CFrame.new(bbox_center_torso) (the GLB import centres each MeshPart on its box).
Attributes per part: Kind (segment / glow / extra), Pivot (Vector3, Root space joint), JointParent (glow -> its segment,
Outer -> its Inner), Layer (Top / Mid / Bottom), Seg (Inner / Outer), Side (-1 left, +1 right); what turns (a fan, a ring)
has Spin (rad/s) and SpinAxis (Vector3, Root space, through Pivot) and sits on the segment in its JointParent;
Tip on a Top Outer (Vector3, from the part's centre, as a share of its size) is the wing's widest point: the tip trails start there;
the bones of tools/art/wing_bones.py (it is run first, so they are never older than the model) go from the import's RootPart into their own piece,
and the piece gets Feathers (string: a row a feather, see plumesOf in Flight/WingMotion); the last line says how far any bone is off its place;
jets (JSON "jets": bone, place, size) = the game's blocky flame on a bone of a folding pair, a "Thrust" that Flight/WingMotion lights;
"Mount" is the one extra that stands still: the plate on the back that carries the four shoulders, welded to the Root;
A folding pair (tools/art/fold_wings.py, "rig": "Fold" in its JSON) comes from VoxelWings itself, not from boned: one skinned mesh a side (Seg "Outer", so that
what looks for a tip finds one), its skeleton as the template's attribute Skeleton for Flight/WingRig; the pair it replaces waits in ServerStorage.QA_Keep.BeforeFold.
thrusters get a "Thrust" ParticleEmitter on an attachment at the nozzle aimed along exhaust_dir_torso, in the thruster
glow's colour (T4 cyan, T9 green); T2, T3 and T6 to T12 get an "Aura" sparkle emitter on their outer glow (T2 along its blades; T7 rising embers, T8 frost,
T9 quick green / violet sparks). Segments and
extras keep their vertex colours (Color white); glows are Neon in glow_color. KeepLook keeps PetVisualController off them."""
import json, pathlib, subprocess, sys, time
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parent / "art")]
import studio  # noqa: E402
import wing_bones  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
DIR = ROOT / "assets" / "models" / "VoxelWings"
# Day 4: segments and extras carry the shared stud tile (assets/textures/StudRelief.png) through the meshes' StudUV v1
# layer, as the MeshPart's TextureID (the tile multiplies the vertex colours; see tools/beasts_install.py)
STUD = "rbxassetid://85038186601744"
FLAME = "rbxassetid://81835533184883"             # vfx_flame_fb (src/shared/UI/UIAssetIds.luau): a lick of blocks, 4 x 4 pictures
IDS = ["FeatherStarter", "PrismFeathers", "ThunderWings", "AeroJets", "LunarShards", "GalaxyWings", "MagmaWings",
       "SaturnWings", "CyberWings", "HorizonWings", "OlympianWings", "AstralWings", "ChronoWings", "CanopyWings",
       "TideWings", "FirstLightWings"]

STAGE = r"""
local RS = game:GetService("ReplicatedStorage")
local SS = game:GetService("ServerStorage")
local HttpService = game:GetService("HttpService")
local m = SS.AssetInbox:FindFirstChild("__NAME__")
assert(m, "insert missing")
local keep = SS:FindFirstChild("QA_Keep")
if not keep then
	keep = Instance.new("Folder")
	keep.Name = "QA_Keep"
	keep.Parent = SS
end
local day2 = keep:FindFirstChild("Day2Wings")
if not day2 then
	day2 = Instance.new("Folder")
	day2.Name = "Day2Wings"
	day2.Parent = keep
end
local wings = RS.Assets.Wings
local cur = wings:FindFirstChild("__ID__")
if cur then
	if __FOLD__ and cur:GetAttribute("Skeleton") == nil then
		local kept = keep:FindFirstChild("BeforeFold") or Instance.new("Folder")
		kept.Name, kept.Parent = "BeforeFold", keep
		cur.Parent = kept
	elseif cur:GetAttribute("Rig") ~= "InnerOuter" and not day2:FindFirstChild("__ID__") then
		cur.Parent = day2
	else
		cur:Destroy()
	end
end
local info = HttpService:JSONDecode(__INFO__)
local out = Instance.new("Model")
if info.skeleton then
	out:SetAttribute("Skeleton", HttpService:JSONEncode(info.skeleton))
end
out.Name = "__ID__"
local root = Instance.new("Part")
root.Name = "Root"
root.Size = Vector3.new(0.2, 0.2, 0.2)
root.Transparency = 1
root.Anchored = true
root.CanCollide, root.CanQuery, root.CanTouch, root.CastShadow = false, false, false, false
root.CFrame = CFrame.new()
root.Parent = out
out.PrimaryPart = root
local rep = {}
-- each piece's still bone, which carries its chains, and its place in the piece as imported; then the import's own joints go
local chains = {}
for _, b in m:GetDescendants() do
	if b:IsA("Bone") and string.find(b.Name, "_0_1$") then
		local part = m:FindFirstChild(string.sub(b.Name, 1, -5), true)
		assert(part and part:IsA("MeshPart"), "no piece for " .. b.Name)
		chains[part] = { b, part.CFrame:ToObjectSpace(b.WorldCFrame) }
	end
end
for _, j in m:GetDescendants() do
	if j:IsA("JointInstance") or j:IsA("WeldConstraint") then
		j:Destroy()
	end
end
for _, p in info.parts do
	local part = m:FindFirstChild(p.name, true)
	assert(part and part:IsA("MeshPart"), "no MeshPart " .. p.name)
	local c, pv = p.bbox_center_torso, p.pivot_torso
	part.CFrame = CFrame.new(c[1], c[2], c[3])
	part.Anchored = true
	local chain = chains[part]
	if chain then
		chain[1].Parent = part
		chain[1].CFrame = chain[2]
		part:SetAttribute("Feathers", if p.feathers ~= "" then p.feathers else nil)
	end
	part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = false, false, false, false
	part.Material = Enum.Material.SmoothPlastic
	part.Color = Color3.new(1, 1, 1)
	if p.kind == "glow" and p.glow_color then
		local g = p.glow_color
		part.Color = if p.vertex_colors then Color3.new(1, 1, 1) else Color3.fromRGB(g[1], g[2], g[3])
		part.Material = Enum.Material[p.material or "Neon"] -- see-through classes (wild_wings LOOKS): glass, light panes
		part.Transparency = p.transparency or 0
		part.Reflectance = p.reflectance or 0
	end
	for _, c in part:GetChildren() do
		if c:IsA("SurfaceAppearance") then
			c:Destroy()
		end
	end
	part.TextureID = if p.kind ~= "glow" then "__STUD__" else ""
	part:SetAttribute("Kind", p.kind)
	part:SetAttribute("Pivot", Vector3.new(pv[1], pv[2], pv[3]))
	if p.parent then
		part:SetAttribute("JointParent", p.parent)
	end
	if p.layer then
		part:SetAttribute("Layer", p.layer)
	end
	part:SetAttribute("Side", if p.side == "R" then 1 else -1)
	if p.seg or string.find(p.name, "Outer") then
		part:SetAttribute("Seg", "Outer")
	elseif string.find(p.name, "Inner") then
		part:SetAttribute("Seg", "Inner")
	end
	if p.tip_torso then
		local t = p.tip_torso
		part:SetAttribute("Tip", Vector3.new(t[1] - c[1], t[2] - c[2], t[3] - c[3]) / part.Size)
	end
	if p.spin_axis_torso and p.kind == "extra" then
		local x = p.spin_axis_torso
		part:SetAttribute("Spin", p.spin or 0.8)
		part:SetAttribute("SpinAxis", Vector3.new(x[1], x[2], x[3]).Unit)
	end
	if p.exhaust_dir_torso and p.kind == "extra" then
		-- nozzle = the thruster's glow centre (falls back to the part's lower end), flame along the exhaust direction
		local nozzle = Vector3.new(0, -part.Size.Y / 2, 0)
		local hot = Color3.fromRGB(56, 226, 255)
		for _, q in info.parts do
			if q.parent == p.name and q.kind == "glow" then
				local gc = q.bbox_center_torso
				nozzle = Vector3.new(gc[1] - c[1], gc[2] - c[2], gc[3] - c[3])
				if q.glow_color then
					hot = Color3.fromRGB(q.glow_color[1], q.glow_color[2], q.glow_color[3])
				end
			end
		end
		local d = p.exhaust_dir_torso
		local a = Instance.new("Attachment")
		a.Name = "Nozzle"
		a.CFrame = CFrame.lookAt(nozzle, nozzle + Vector3.new(d[1], d[2], d[3]))
		a.Parent = part
		local e = Instance.new("ParticleEmitter")
		e.Name = "Thrust"
		e.Texture = "rbxasset://textures/particles/fire_main.dds"
		e.Color = ColorSequence.new(Color3.new(1, 1, 1):Lerp(hot, 0.25), hot)
		e.LightEmission = 1
		e.Rate = 60
		e.Lifetime = NumberRange.new(0.22, 0.35)
		e.Speed = NumberRange.new(9)
		e.EmissionDirection = Enum.NormalId.Front
		e.SpreadAngle = Vector2.new(8, 8)
		e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.3, 0.55), NumberSequenceKeypoint.new(1, 0) })
		e.Transparency = NumberSequence.new(0.15)
		e.Enabled = false
		e.Parent = a
	end
	for _, j in if p.kind == "segment" then info.jets or {} else {} do -- a folding pair's jets: the game's blocky flame, from a point on a bone along it
		local on = assert(part:FindFirstChild(p.name .. "_" .. j.bone, true), "no bone for the jet " .. j.bone)
		local a = Instance.new("Attachment")
		a.Name = "Nozzle"
		a.Position = Vector3.new(j.at[1] * (if p.side == "R" then 1 else -1), j.at[2], j.at[3])
		a.Parent = on
		local e = Instance.new("ParticleEmitter")
		e.Name = "Thrust"
		e.Texture = "__FLAME__"
		e.FlipbookLayout, e.FlipbookMode = Enum.ParticleFlipbookLayout.Grid4x4, Enum.ParticleFlipbookMode.Loop
		e.Orientation, e.EmissionDirection = Enum.ParticleOrientation.VelocityParallel, Enum.NormalId.Top
		local g = info.glow
		local hot = Color3.fromRGB(g[1], g[2], g[3])
		e.Color = ColorSequence.new(Color3.new(1, 1, 1):Lerp(hot, 0.3), hot)
		e.LightEmission = 0.6
		e.Rate = 60
		e.Lifetime = NumberRange.new(0.18, 0.3)
		e.Speed = NumberRange.new(9)
		e.SpreadAngle = Vector2.new(5, 5)
		e.LockedToPart = true
		e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.7 * j.size), NumberSequenceKeypoint.new(0.3, j.size), NumberSequenceKeypoint.new(1, 0.2 * j.size) })
		e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(0.6, 0.3), NumberSequenceKeypoint.new(1, 1) })
		e.Enabled = false
		e.Parent = a
	end
	-- the tier's ambient particles off the outer glow blocks (DAY3 P4): T2 prism shimmer, T3 a spark now and then, T6 drifting
	-- star sparkles, T7 rising embers, T8 falling frost, T9 quick circuit sparks, T10 pink and violet; built-in sparkle
	-- texture, nothing to upload
	local aura = ({
		PrismFeathers = { Color3.fromRGB(255, 170, 230), Color3.fromRGB(150, 220, 255), 6, 0.6, 1.0, 0.4, 1.2, 0.28, 0 },
		ThunderWings = { Color3.fromRGB(235, 255, 255), Color3.fromRGB(60, 230, 255), 1.5, 0.25, 0.5, 0.4, 1.2, 0.3, 0 },
		GalaxyWings = { Color3.fromRGB(255, 225, 130), Color3.fromRGB(200, 120, 255), 5, 1.2, 2.0, 0.2, 0.6, 0.32, 0.5 },
		MagmaWings = { Color3.fromRGB(255, 220, 120), Color3.fromRGB(255, 90, 20), 8, 0.6, 1.1, 1, 3, 0.3, 3 },
		SaturnWings = { Color3.fromRGB(240, 255, 255), Color3.fromRGB(90, 220, 255), 6, 1.0, 1.6, 0.2, 0.8, 0.3, -0.4 },
		CyberWings = { Color3.fromRGB(150, 255, 190), Color3.fromRGB(170, 100, 255), 7, 0.3, 0.6, 2, 5, 0.25, 0 },
		HorizonWings = { Color3.fromRGB(255, 160, 250), Color3.fromRGB(150, 90, 255), 6, 0.8, 1.4, 0.3, 1, 0.3, 0 },
		OlympianWings = { Color3.fromRGB(255, 255, 240), Color3.fromRGB(255, 210, 80), 6, 1.0, 1.6, 0.2, 0.8, 0.3, -0.3 },
		AstralWings = { Color3.fromRGB(255, 255, 255), Color3.fromRGB(120, 230, 225), 6, 1.0, 1.6, 0.2, 0.6, 0.3, 0 },
		ChronoWings = { Color3.fromRGB(255, 226, 160), Color3.fromRGB(240, 150, 50), 6, 0.8, 1.4, 0.2, 0.6, 0.25, -1.5 }, -- falling sand
		CanopyWings = { Color3.fromRGB(205, 240, 100), Color3.fromRGB(255, 214, 110), 6, 1.2, 2.0, 0.2, 0.6, 0.3, 0.4 },
		TideWings = { Color3.fromRGB(190, 255, 245), Color3.fromRGB(255, 240, 206), 6, 1.0, 1.6, 0.2, 0.6, 0.3, 0.6 },
		FirstLightWings = { Color3.fromRGB(255, 240, 200), Color3.fromRGB(255, 140, 120), 4, 1.0, 1.6, 0.2, 0.8, 0.3, -0.2 },
	})["__ID__"]
	-- T2 shimmers along its blades: its only light is the small stone at the wrist
	local on = if "__ID__" == "PrismFeathers" then string.find(p.name, "^TopOuter%a$") else p.kind == "glow" and string.find(p.name, "Outer%a*Glow$")
	local spots = {}
	if info.skeleton and aura and p.kind == "segment" then -- a folding pair: from the last bone of every finger, wherever it is
		on = true
		for _, b in info.skeleton.Bones do
			if b.Ch == "Fan" and b.Link == b.Links then
				table.insert(spots, part:FindFirstChild(p.name .. "_" .. b.Name, true))
			end
		end
	elseif aura and on and not string.find(p.name, "Bottom") then
		table.insert(spots, part)
	end
	for _, spot in spots do
		local e = Instance.new("ParticleEmitter")
		e.Name = "Aura"
		e.Texture = "rbxasset://textures/particles/sparkles_main.dds"
		e.Color = ColorSequence.new(aura[1], aura[2])
		e.LightEmission = 1
		e.Rate = aura[3] / #spots
		e.Lifetime = NumberRange.new(aura[4], aura[5])
		e.Speed = NumberRange.new(aura[6], aura[7])
		e.SpreadAngle = Vector2.new(180, 180)
		e.Acceleration = Vector3.new(0, aura[9], 0)
		e.RotSpeed = NumberRange.new(-90, 90)
		e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, aura[8]), NumberSequenceKeypoint.new(1, 0) })
		e.Parent = spot
	end
	part.Parent = out
	table.insert(rep, string.format("%s %.1fx%.1fx%.1f", p.name, part.Size.X, part.Size.Y, part.Size.Z))
end
local far, turned, count = 0, 0, 0
for _, q in info.bones do -- { name, piece, place, X axis }
	local b = out[q[2]]:FindFirstChild(q[1], true)
	assert(b and b:IsA("Bone"), "no bone " .. q[1])
	count += 1
	far = math.max(far, (b.WorldPosition - Vector3.new(q[3][1], q[3][2], q[3][3])).Magnitude)
	turned = math.max(turned, math.deg(math.acos(math.clamp(b.WorldCFrame.RightVector:Dot(Vector3.new(q[4][1], q[4][2], q[4][3])), -1, 1))))
end
local a = info.attach_torso
out:SetAttribute("AttachCFrame", CFrame.new(a[1], a[2], a[3]))
out:SetAttribute("KeepLook", true)
out:SetAttribute("Rig", if info.skeleton then "Fold" else "InnerOuter")
out:SetAttribute("AssetId", "__AID__")
out.Parent = wings
m:Destroy()
return "OK " .. #rep .. " parts: " .. table.concat(rep, " | ") .. string.format("; %d bones, at most %.3f studs and %.1f degrees off", count, far, turned)
"""


def last_id(glb):
    log = json.loads((ROOT / "assets" / "uploads.json").read_text(encoding="utf-8"))
    hits = [e for e in log if ROOT / e.get("file", "") == glb]
    return hits[-1]["assetId"] if hits else None


def main():
    args = sys.argv[1:]
    ids = [a for a in args if a in IDS] or IDS
    print(studio.run('local f = game:GetService("ServerStorage"):FindFirstChild("AssetInbox") or Instance.new("Folder") '
                     'f.Name = "AssetInbox" f.Parent = game:GetService("ServerStorage") return "inbox ok"'))
    for tid in ids:
        fold = json.loads((DIR / f"{tid}.json").read_text(encoding="utf-8")).get("rig") == "Fold"
        if not fold:
            subprocess.run([sys.executable, wing_bones.__file__, tid], check=True)
        glb = (DIR if fold else wing_bones.OUT) / f"{tid}.glb"
        info = json.loads(glb.with_suffix(".json").read_text(encoding="utf-8"))
        aid = last_id(glb) if "--no-upload" in args else None
        if not aid:
            res = subprocess.run([sys.executable, str(ROOT / "tools" / "oc_upload.py"), str(glb.relative_to(ROOT)),
                                  "--name", f"Constellation_VoxelWing_{tid}", "--desc", "Constellation stepped-voxel wing tier"],
                                 capture_output=True, text=True, cwd=ROOT)
            line = [s for s in res.stdout.splitlines() if s.startswith("{")]
            if res.returncode or not line:
                print("UPLOAD FAILED", tid, res.stdout[-300:], res.stderr[-300:])
                continue
            aid = json.loads(line[-1])["assetId"]
        name = f"VoxelWing_{tid}"
        studio.run(f'local o = game:GetService("ServerStorage").AssetInbox:FindFirstChild("{name}") if o then o:Destroy() end return "x"')
        out = studio.call("insert_asset", {"assetId": str(aid), "assetName": name, "assetType": "Model",
                                           "parentPath": "game.ServerStorage.AssetInbox"})
        print("insert", tid, aid, "->", str(out)[-160:])
        time.sleep(1)
        if fold:                                    # where every bone has to be, from the file itself
            _, rest = wing_bones.read(glb)
            info["bones"] = [dict(name=n, piece=n.split("_")[0], head=m[:3, 3].round(4).tolist(), lift_axis=m[:3, 0].round(5).tolist()) for n, m in rest.items()]
        slim = {"attach_torso": info["attach_torso"], "parts": [dict(p, feathers="" if fold else wing_bones.rows(info, p["name"])) for p in info["parts"]], "skeleton": info.get("skeleton"), "jets": info.get("jets"), "glow": next((p["glow_color"] for p in info["parts"] if p.get("glow_color")), None),
                "bones": [(b["name"], b["piece"], b["head"], b["lift_axis"]) for b in info["bones"]]}
        code = (STAGE.replace("__FOLD__", "true" if fold else "false").replace("__NAME__", name).replace("__ID__", tid).replace("__STUD__", STUD).replace("__FLAME__", FLAME).replace("__AID__", str(aid))
                .replace("__INFO__", studio.lstr(json.dumps(slim))))
        print("stage", tid, "->", studio.run(code)[-500:])


if __name__ == "__main__":
    main()
