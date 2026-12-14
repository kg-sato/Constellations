"""Coordinator only (starts and stops Play). Day 3 P3 pet probe on a client-local sky platform (300 studs up, removed
after): six section lineups beside the R15 avatar at 1.0x, Normal / Giant / Colossal on NebulaDragon and CosmicLion,
Golden / Rainbow / Cosmic on CloudSlime, AlienJelly and CosmicLion, a -Z check (face in front of the body) on every
template, and a motion check (a rig part moves against the Root over 0.4 s) on a live reveal pet. Captures +
report.json in qa/day3_pets/.
    python tools/pets_probe.py"""
import sys, time, os, json, pathlib, re
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio
OUT = pathlib.Path(__file__).resolve().parents[1] / "qa" / "day3_pets"
OUT.mkdir(parents=True, exist_ok=True)
LP = "local p = game:GetService('Players').LocalPlayer "
SCRUB = lambda s: re.sub(r"Players\.[^.\s\"]+\.", "Players.Player1.", s)
SETUP = LP + """
local f = workspace:FindFirstChild('QA_PetLineup') if f then f:Destroy() end
f = Instance.new('Folder') f.Name = 'QA_PetLineup' f.Parent = workspace
local pl = Instance.new('Part') pl.Name = 'Floor' pl.Anchored = true pl.Size = Vector3.new(160, 1, 40)
pl.CFrame = CFrame.new(0, 299.5, 300) pl.Color = Color3.fromRGB(104, 128, 176) pl.Material = Enum.Material.SmoothPlastic pl.Parent = f
p.Character:PivotTo(CFrame.new(-8, 303, 300))
local w = p.Character:FindFirstChild('ConstellationWings')
if w then for _, d in w:GetDescendants() do if d:IsA('BasePart') then d.LocalTransparencyModifier = 1 end end end
local cam = workspace.CurrentCamera
local conn
conn = game:GetService('RunService').RenderStepped:Connect(function()
	if not f.Parent then conn:Disconnect() cam.CameraType = Enum.CameraType.Custom return end
	local cp, lk = f:GetAttribute('CamPos'), f:GetAttribute('CamLook')
	if cp then cam.CameraType = Enum.CameraType.Scriptable cam.FieldOfView = 40 cam.CFrame = CFrame.lookAt(cp, lk) end
end)
return 1"""
# lay out `list` = {{id, scale, mut}} right of the avatar; camera on -Z. Day 6: each pet is turned 38 degrees, the 3/4
# view of the model sheets: a real quadruped seen head-on is a narrow sliver
LAY = LP + """
local RS = game:GetService('ReplicatedStorage')
local PVC = require(p.PlayerScripts:WaitForChild('PetVisualController'))
local f = workspace.QA_PetLineup
for _, c in f:GetChildren() do if c.Name ~= 'Floor' then c:Destroy() end end
local x, top = -5, 6
for _, e in __LIST__ do
	local m = PVC.BuildPetModel(e[1], e[2], e[3], e[3] == 'None')
	local _, size = m:GetBoundingBox()
	local yaw = math.rad(38)
	local span = math.abs(size.X * math.cos(yaw)) + math.abs(size.Z * math.sin(yaw)) -- width of the turned box
	x += span / 2
	m:PivotTo(CFrame.new(x, 300, 300) * CFrame.Angles(0, yaw, 0))
	m.Parent = f
	x += span / 2 + 1.5
	top = math.max(top, size.Y)
end
local cx = (x - 10) / 2
local w = math.max(x + 10, top * 2.4)
local d = w * 0.5 / math.tan(math.rad(20)) * 0.75
f:SetAttribute('CamPos', Vector3.new(cx + d * 0.18, 300 + top * 0.55 + d * 0.12, 300 - d))
f:SetAttribute('CamLook', Vector3.new(cx, 300 + top * 0.42, 300))
return string.format('laid %d x=%.1f top=%.1f', #f:GetChildren() - 1, x, top)"""
FACING = """local out = {}
for _, m in game:GetService('ReplicatedStorage').Assets.Pets:GetChildren() do
	local face = m:FindFirstChild('HeadFace', true) or m:FindFirstChild('BodyFace', true)
	local body = m:FindFirstChild('Body', true)
	if m:GetAttribute('Rig') ~= 'StudBlocky' then table.insert(out, m.Name .. '=NOT_STUD')
	elseif not face or not body then table.insert(out, m.Name .. '=noface')
	else table.insert(out, string.format('%s=%s', m.Name, if face.Position.Z < body.Position.Z then 'front-Z' else 'BACK')) end
end
table.sort(out) return table.concat(out, ' ')"""
MOTION = LP + """
local r = workspace.PetVisuals.Reveal
local best = 0
for _, m in r:GetDescendants() do
	if m:IsA('Model') and m:GetAttribute('SpeciesId') and m.PrimaryPart then
		local parts = {}
		for _, d in m:GetDescendants() do if d:IsA('BasePart') and d:GetAttribute('Motion') then parts[d] = m.PrimaryPart.CFrame:ToObjectSpace(d.CFrame) end end
		task.wait(0.4)
		for d, c0 in parts do
			local c1 = m.PrimaryPart.CFrame:ToObjectSpace(d.CFrame)
			best = math.max(best, (c1.Position - c0.Position).Magnitude + math.deg(math.acos(math.clamp(c0.LookVector:Dot(c1.LookVector), -1, 1))) / 10)
		end
		return string.format('%s moved %.3f', m.Name, best)
	end
end
return 'no reveal pet'"""
def shot(n):
    os.environ["STUDIO_SHOT"] = str(OUT / f"{n}.png")
    studio.call("screen_capture", {"capture_id": n})
def lay(lst):
    return studio.run(LAY.replace("__LIST__", "{" + ",".join("{'%s',%s,'%s'}" % e for e in lst) + "}"), "Client").splitlines()[-1]
SECTIONS = {
    1: ["SkyChick", "WindBunny", "CloudPuppy", "GoldenRobin"], 2: ["CloudSlime", "PrismFox", "SkyUnicorn", "RainbowPegasus"],
    3: ["SparkWolf", "ThunderOwl", "LightningGriffin", "StormDragon"], 4: ["OrbitDrone", "StarHamster", "MechaDog", "AstroCat"],
    5: ["AlienJelly", "MoonRabbit", "CraterGolem", "LunarWolf"], 6: ["GalaxyShark", "CosmicLion", "StarlightPhoenix", "NebulaDragon"],
}
rep = {"facing": studio.run(FACING).splitlines()[-1]}
print("facing", rep["facing"])
print("play", studio.call("start_stop_play", {"is_start": True})[-40:])
try:
    for _ in range(30):
        if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
            break
        time.sleep(2)
    time.sleep(2)
    studio.run(SETUP, "Client")
    time.sleep(1.5)
    for s, ids in SECTIONS.items():
        rep[f"s{s}"] = lay([(i, 1, "None") for i in ids])
        time.sleep(0.6)
        shot(f"lineup_s{s}")
        print(s, rep[f"s{s}"])
    for sp in ("NebulaDragon", "CosmicLion"):
        rep[f"size_{sp}"] = lay([(sp, 1, "None"), (sp, 1.75, "None"), (sp, 2.5, "None")])
        time.sleep(0.6)
        shot(f"size_{sp}")
    rep["tint"] = lay([(sp, 1, m) for sp in ("CloudSlime", "AlienJelly", "CosmicLion") for m in ("Golden", "Rainbow", "Cosmic")])
    time.sleep(0.8)
    shot("tint_golden_rainbow_cosmic")
    studio.run(LP + "workspace.QA_PetLineup:Destroy() workspace.CurrentCamera.CameraType = Enum.CameraType.Custom "
               "p.Character:PivotTo(CFrame.new(0, 8, -26)) local w = p.Character:FindFirstChild('ConstellationWings') "
               "if w then for _, d in w:GetDescendants() do if d:IsA('BasePart') then d.LocalTransparencyModifier = 0 end end end return 1", "Client")
    pl = {"FinalS": 2000, "ZoneId": 4, "RolledPets": [{"Uid": "", "SpeciesId": "StormDragon", "Rarity": "Mythic", "SizeTier": "Normal",
          "Scale": 1, "MutMod": "None", "IsNew": True}], "NewIndexIds": ["StormDragon"], "Breakthrough": None, "Rewards": {"Stardust": 1, "WingPower": 1}}
    studio.run(LP + "p:SetAttribute('QAReveal', '') p:SetAttribute('ActiveState', 'Landing') return 1", "Client")
    studio.run(LP + f"task.delay(0.3, function() p:SetAttribute('QAReveal', '{json.dumps(pl)}') end) return 1", "Client")
    time.sleep(6.5)
    rep["motion"] = studio.run(MOTION, "Client").splitlines()[-1]
    shot("motion_reveal")
    print("motion", rep["motion"])
    time.sleep(4)
    studio.run(LP + "p:SetAttribute('ActiveState', 'Hub') return 1", "Client")
    time.sleep(3)
    con = studio.call("get_console_output", {})
    lines = [SCRUB(x) for x in con.splitlines()]
    rep["errors"] = [x for x in lines if re.search(r"error|Error|Stack Begin|attempt to|failed", x) and "TeamCreate" not in x][-20:]
    print("errors", len(rep["errors"]), rep["errors"][:8])
finally:
    (OUT / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
