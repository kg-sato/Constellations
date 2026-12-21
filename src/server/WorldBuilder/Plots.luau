--!strict
-- Plots (S3): workspace.Plots.Plot_<i> (Model, Persistent; attributes OwnerUserId = 0, OwnerName = "", PlotIndex).
-- Base: Classic Stud slab raised RAISE above WorldConfig.PLOT_TOP_Y (top 2.4), so it never shares a plane with the hub
-- floor (top 2.0). Day 10, a pen: Pedestal_<k> at WorldConfig.PedestalPosition (+ RAISE) is an invisible data carrier
-- with Attachment PetSocket, the CONTRACTS section 5 attributes and Sign; PedestalVisual_<k> is the nest over it. The pets
-- walk round the middle (drawn by each client). Banner is an invisible part that carries the owner's floating face, name
-- and $/s; a post-and-rail fence in the plot colour all round, with a gate gap in the front. The Workshop (TrainRig)
-- stands in front of the pen on the hub floor (WorldConfig.Train). No signs, boards or plot numbers anywhere (owner,
-- 2026-12-21, after asking more than three times).
local Util = require(script.Parent.Util)

type Ctx = Util.Ctx

local RGB = Color3.fromRGB
local Part, Cyl, Ball = Util.Part, Util.Cyl, Util.Ball

local Plots = {}
Plots.RAISE = 0.4

local ACCENTS = {
	RGB(255, 95, 95), RGB(255, 165, 60), RGB(255, 215, 60), RGB(120, 220, 90),
	RGB(70, 190, 255), RGB(125, 125, 255), RGB(200, 110, 255), RGB(255, 120, 200),
}
local BASE = RGB(140, 222, 96)
local WHITE = RGB(248, 248, 255)
local NEST = Vector3.new(3.6, 0.5, 3.6)
local STAR_OFF = RGB(52, 60, 96) -- a constellation star on the training mast before its Mega Gust (TrainingClient lights it)

-- Heights on the slab (slab top = topY): nest topY - 0.05 .. topY + 0.45, fence posts topY - 0.15 .. topY + 3.05, back rails
-- centred topY + 1.15 / 2.35, side rails topY + 1.23 / 2.43 (side rails stop 0.45 short of the corner posts' centre
-- line, so they never touch the back rails).
local function buildPlot(ctx: Ctx, i: number): Model
	local WC = ctx.WorldConfig
	local plot = WC.Plots[i]
	local size: Vector3 = WC.PLOT_SIZE
	local half = size / 2
	local pcf: CFrame = WC.PlotCFrame(i) -- plot-local: -Z = the open front
	local face: Vector3 = plot.Facing
	local topY: number = WC.PLOT_TOP_Y + Plots.RAISE
	local accent = ACCENTS[(i - 1) % #ACCENTS + 1]

	local m = Util.Model("Plot_" .. i)
	m:SetAttribute("OwnerUserId", 0)
	m:SetAttribute("OwnerName", "")
	m:SetAttribute("PlotIndex", i)
	Util.Stream(m, Enum.ModelStreamingMode.Persistent)

	local base = Part({ Name = "Base", Size = size, CFrame = pcf * CFrame.new(0, topY - half.Y, 0), Color = BASE, Solid = true, Shadow = false, Parent = m }) -- turned with the pen
	Util.Studs(ctx, base, "StudTile", 4)
	m.PrimaryPart = base

	for k = 1, WC.PEDESTALS_PER_PLOT do
		local p: Vector3 = WC.PedestalPosition(i, k)
		local slot = WC.PedestalLayout[k]
		local at = Vector3.new(p.X, topY - 0.05 + NEST.Y / 2, p.Z)
		local ped = Part({ Name = "Pedestal_" .. k, Size = NEST, CFrame = CFrame.lookAt(at, at + face), Color = WHITE, Transparency = 1, Shadow = false, Parent = m })
		-- Day 20 (owner: "Remove the pads under pets, pets roam freely inside the pen"): no nest prop; the invisible part
		-- keeps the space's attributes, socket and sign
		local socket = Instance.new("Attachment")
		socket.Name = "PetSocket"
		socket.Position = Vector3.new(0, NEST.Y / 2, 0) -- the nest's top, upright, LookVector toward the open front
		socket.Parent = ped
		ped:SetAttribute("Unlocked", false)
		ped:SetAttribute("PetSpecies", "")
		ped:SetAttribute("PetScale", 1)
		ped:SetAttribute("PetSize", "Normal")
		ped:SetAttribute("Bay", slot.Bay)
		ped:SetAttribute("PetMut", "None")
		ped:SetAttribute("PetRarity", "")
		ped:SetAttribute("IncomePerSec", 0)
		ped:SetAttribute("Pending", 0)
		ped:SetAttribute("Slot", k)
		ped:SetAttribute("PlotIndex", i)
		-- the pet's floating name and $/s: off until WorldBillboards fills it
		Util.Sign(ped, "", "", 7, 3, 2.2, { Station = "Pedestal", PlotIndex = i, Slot = k }).Enabled = false
	end

	-- Fence, 1 stud inside the slab edge, with the gate gap in the front. Day 5: one
	-- PlotFence mesh per plot, built for 44 studs (its rails and pickets are the PlotFenceTint object in the plot colour).
	local inset = 1
	local edge = half.X - inset
	local fence = Util.Asset(ctx, "Props", "PlotFence")
	if fence then
		fence:ScaleTo(fence:GetScale() * size.X / 44)
		fence:PivotTo(pcf * CFrame.new(0, topY - 0.05, 0))
		for _, d in fence:GetDescendants() do
			if d:IsA("BasePart") and d:GetAttribute("Kind") == "tint" then
				d.Color = accent
			end
		end
		fence.Name = "Fence"
		fence.Parent = m
	end
	-- invisible walls carry the collision: back, the sides (they stop short of the back wall), the front left and right of
	-- the gate
	local wallH = 4
	local function wall(u: number, v: number, wide: number, deep: number, lift: number)
		Part({ Name = "FenceWall", Size = Vector3.new(wide, wallH, deep), CFrame = pcf * CFrame.new(u, topY + wallH / 2 + lift, v), Color = WHITE, Transparency = 1, Solid = true, Shadow = false, Parent = m })
	end
	wall(0, edge, 2 * edge + 1, 1, 0)
	wall(-edge, -0.55, 1, 2 * edge - 1.1, 0.02)
	wall(edge, -0.55, 1, 2 * edge - 1.1, 0.02)
	local run = edge - WC.Pen.Gate / 2 -- one front run, post to post
	for _, sx in { -1, 1 } do
		wall(sx * (edge - run / 2 - 0.45), -edge, run - 0.9, 1, 0.04)
	end

	-- Day 19 (owner on the review canvas: "Has to be something related to flying but still creative and intuitive, models
	-- have to be high quality too"): flap training happens in front of the pen, left of the gate (WorldConfig.Train).
	-- Wing Workshop (board v2-07, owner OK 2026-12-19): the station is one sculpted prop on the hub floor
	-- (tools/art/hub_workshop.py -> Props.Workshop): origin = the centre of the wind vent the trainee stands on, front (-Z)
	-- toward the plaza, the marble forge 6.4 behind it, its forged gold arm holding the feather (TrainTowerPrize) 14 studs
	-- over the vent. Its objects keep the Star Climb's names: every client spins the fan and the feather and lights the five
	-- crest stars, which start dark (TrainingClient's rig table). The WingStand (Kind tint: its plinth and the vent's lip)
	-- takes the plot colour; the quills GaugeWingSize, GaugeTopSpeed and GaugeGlide stand in a rack left of the vent. None
	-- of it collides (owner: "Too many small objects in the hub that you run into"). TrainRoot holds the owner's floating
	-- "+N / FLAP" (TFA-19's "+137M XP / rep") over the forge's crest. The Upgrade prompt hangs on the station itself
	-- (TrainPrompt), built off: only the owner's client turns it on, and the server checks the plot again.
	local TR = WC.Train
	local rig = Util.Asset(ctx, "Props", "Workshop")
	if rig then
		rig.Name = "TrainRig"
		rig:PivotTo(pcf * CFrame.new(TR.Spot.X, WC.PLOT_TOP_Y, TR.Spot.Z)) -- PLOT_TOP_Y is the hub floor's top
		for _, d in rig:GetChildren() do
			if d:IsA("BasePart") and d:GetAttribute("Kind") == "tint" then
				d.Color = accent
			elseif d:IsA("BasePart") and string.match(d.Name, "Star%dGlow$") then
				d.Material, d.Color = Enum.Material.SmoothPlastic, STAR_OFF
			end
		end
		rig.Parent = m -- shortcut: the WingStand's WingMount stays empty; plan Task 6 hangs the owner's equipped wing on it
	end
	-- the owner's "+N / FLAP" sign over the forge's crest
	local trainRoot = Util.Anchor("TrainRoot", pcf * Vector3.new(TR.Rig.X, WC.PLOT_TOP_Y + 20, TR.Rig.Z), m)
	local padSign = Util.Sign(trainRoot, "+1 / FLAP", "", 9, 2.2, 0, { Station = "Train", PlotIndex = i })
	padSign.Enabled, padSign.MaxDistance = false, 150 -- the farthest pens' stations are 110 studs from the return point
	local promptAt = Util.Anchor("TrainPrompt", pcf * (TR.Upgrade + Vector3.new(0, WC.PLOT_TOP_Y, 0)), m)
	local pr = Util.Prompt(promptAt, "TrainUpgrade", "Upgrade", "Workshop", { PlotIndex = i })
	pr.Enabled, pr.MaxActivationDistance = false, TR.UpgradeReach

	-- the owner's floating face, name and $/s over the back of the pen (TFA-19, TFA-21); a free plot shows nothing
	local board = Part({ Name = "Banner", Size = Vector3.one, CFrame = CFrame.new(WC.BannerPosition(i) + Vector3.new(0, 12, 0)), Color = accent, Transparency = 1, Shadow = false, Parent = m })
	local owner = Util.Sign(board, "", "", 18, 12, 0, { PlotIndex = i })
	owner.Enabled, owner.MaxDistance = false, 220 -- readable from the plaza, like TFA-21's
	return m
end

-- One flush per plot: built outside the DataModel, parented into workspace.Plots, then task.wait().
function Plots.Build(ctx: Ctx): (number, number, string)
	Util.Clear(workspace, "Plots")
	local folder = Util.Folder("Plots", workspace)
	local parts, meshes = 0, 0
	local count = #ctx.WorldConfig.Plots
	for i = 1, count do
		local m = buildPlot(ctx, i)
		m.Parent = folder
		local p, mp = Util.Count(m)
		parts += p
		meshes += mp
		task.wait()
	end
	return parts, meshes, string.format("%d plots x %d pen spaces, slab top %.1f", count, ctx.WorldConfig.PEDESTALS_PER_PLOT, ctx.WorldConfig.PLOT_TOP_Y + Plots.RAISE)
end

return Plots
