--!strict
-- Plots (S3): workspace.Plots.Plot_<i> (Model, Persistent; attributes OwnerUserId = 0, OwnerName = "", PlotIndex).
-- Base: Classic Stud slab raised RAISE above WorldConfig.PLOT_TOP_Y (top 2.4), so it never shares a plane with the hub
-- floor (top 2.0). Day 10, a pen: Pedestal_<k> at WorldConfig.PedestalPosition (+ RAISE) is an invisible data carrier
-- with Attachment PetSocket, the CONTRACTS section 5 attributes and Sign; PedestalVisual_<k> is the nest over it. The pets
-- walk round the middle (drawn by each client). Banner at WorldConfig.BannerPosition with the owner Sign; a
-- post-and-rail fence in the plot colour all round, with a gate gap in the front. Day 15: Flap Training by the gate: the
-- TrainRig pinwheel, the TrainRing dashes round the trainee's spot and the TrainSign; Day 17 moved all three out in front
-- of the pen onto the hub floor (WorldConfig.Train). Day 19: the sign is a station sign in the hub pavilions' language
-- (marble posts, gold caps, a framed board under a striped awning), the pinwheel has a halo and the ring a pad.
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
local GOLD = RGB(255, 205, 70)
local MARBLE = RGB(244, 242, 248) -- Hub.luau's Marble and Canvas: the training station belongs to the pavilions' family
local CANVAS = RGB(240, 240, 246)
local NEST = Vector3.new(3.6, 0.5, 3.6)
local STAR_OFF = RGB(52, 60, 96) -- a constellation star on the training mast before its Mega Gust (TrainingClient lights it)

-- Heights on the slab (slab top = topY): nest topY - 0.05 .. topY + 0.45, fence posts topY - 0.15 .. topY + 3.05, back rails
-- centred topY + 1.15 / 2.35, side rails topY + 1.23 / 2.43 (side rails stop 0.45 short of the corner posts' centre
-- line, so they never touch the back rails), banner board / trim / finials all at their own heights.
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
		-- off until WorldBillboards fills it: it shows pen signs on the local player's own plot only
		Util.Sign(ped, "LOCKED", "", 7, 3, 2.2, { Station = "Pedestal", PlotIndex = i, Slot = k }).Enabled = false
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
	-- of it collides (owner: "Too many small objects in the hub that you run into"). TrainRoot holds the owner's "+N / FLAP"
	-- sign over the forge's crest; TrainSignFace carries
	-- the station sign's SurfaceGui (filled by the owner's client) and the Upgrade prompt, built off (only the owner's
	-- client turns it on, and the server checks the plot again). The sign (Day 19, owner: "Make the sign for the training
	-- look better") stands 8 studs tall on two marble posts with gold caps: a board in the plot colour in a gold frame,
	-- under a striped canvas awning with a valance.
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
	-- the station sign, on the hub floor against the outside of the front fence, facing the plaza (the plot frame's
	-- front, local -Z). Heights over the floor: posts -0.05..8 behind the board with caps 7.975..8.425, the gold frame
	-- 2.7..7.1 (local Z -0.35..-0.05, 0.03 into the posts) and the board's face 0.1 proud of it, the awning's five stripes
	-- from the posts (7.78 up) down 16 degrees to 7.34 at local Z -1.32, 0.87 before the face, and a valance on that edge.
	local sw = TR.SignWidth
	local signFoot: CFrame = WC.PlotCFrame(i) * CFrame.new(TR.Sign.X, WC.PLOT_TOP_Y, TR.Sign.Z)
	for _, sx in { -1, 1 } do
		Part({ Name = "TrainSignPost", Size = Vector3.new(0.6, 8.05, 0.6), CFrame = signFoot * CFrame.new(sx * (sw / 2 - 0.9), 3.975, 0.22), Color = MARBLE, Shadow = true, Parent = m })
		Part({ Name = "TrainSignCap", Size = Vector3.new(0.9, 0.45, 0.9), CFrame = signFoot * CFrame.new(sx * (sw / 2 - 0.9), 8.2, 0.22), Color = GOLD, Parent = m })
	end
	Part({ Name = "TrainSignFrame", Size = Vector3.new(sw, 4.4, 0.3), CFrame = signFoot * CFrame.new(0, 4.9, -0.2), Color = GOLD, Shadow = true, Parent = m })
	-- the board: the plot colour a shade deeper, so the white outlined text (WorldBillboards) reads on the pale accents too
	local signFace = Part({ Name = "TrainSignFace", Size = Vector3.new(sw - 0.6, 3.8, 0.2), CFrame = signFoot * CFrame.new(0, 4.9, -0.35), Color = accent:Lerp(RGB(0, 0, 0), 0.18), Shadow = false, Parent = m })
	local stripes, aw = 5, sw + 0.3
	for k = 1, stripes do
		Part({ Name = "TrainAwning", Size = Vector3.new(aw / stripes, 0.16, 1.6), CFrame = signFoot * CFrame.new((k - (stripes + 1) / 2) * aw / stripes, 7.56, -0.55) * CFrame.Angles(math.rad(-16), 0, 0), Color = if k % 2 == 1 then accent else CANVAS, Material = Enum.Material.Fabric, Shadow = true, Parent = m })
	end
	Part({ Name = "TrainValance", Size = Vector3.new(aw, 0.36, 0.14), CFrame = signFoot * CFrame.new(0, 7.23, -1.28), Color = accent, Material = Enum.Material.Fabric, Parent = m })
	Util.SurfaceSign(signFace, "WING WORKSHOP", "", 80, { Station = "TrainBoard", PlotIndex = i }).MaxDistance = 110 -- read from the plaza
	local promptAt = Instance.new("Attachment")
	promptAt.Name = "PromptAt"
	promptAt.Position = Vector3.new(0, -3.5, 0) -- the press-E pill sits at the sign's foot, 1.4 over the floor
	promptAt.Parent = signFace
	local pr = Util.Prompt(promptAt, "TrainUpgrade", "Upgrade", "Wing Workshop", { PlotIndex = i })
	pr.Enabled, pr.MaxActivationDistance = false, TR.SignReach

	-- Banner (REF-007): two posts with gold finials, a board in the plot colour with a gold top trim, facing the hub;
	-- the owner Sign sits above it (S5 WorldBillboards fills it).
	local bp: Vector3 = WC.BannerPosition(i)
	local at = Vector3.new(bp.X, topY + 7, bp.Z)
	-- Day 5: the PlotBanner mesh (two posts with finials, a framed board under a stepped roof; its face panel is the
	-- PlotBannerTint object in the plot colour). An invisible "Banner" part at the board keeps the owner Sign
	-- (WorldBillboards finds it by that name); the sign sits over the roof (top 10.4).
	local sign = Util.Asset(ctx, "Props", "PlotBanner")
	if sign then
		local foot = Vector3.new(bp.X, topY - 0.05, bp.Z)
		sign:PivotTo(CFrame.lookAt(foot, foot + face))
		for _, d in sign:GetDescendants() do
			if d:IsA("BasePart") and d:GetAttribute("Kind") == "tint" then
				d.Color = accent
			end
		end
		sign.Name = "BannerVisual"
		sign.Parent = m
		local board = Part({ Name = "Banner", Size = Vector3.new(11, 2.8, 0.4), CFrame = CFrame.lookAt(at, at + face), Color = accent, Transparency = 1, Shadow = false, Parent = m })
		Util.Sign(board, "EMPTY PLOT", "Plot " .. i, 12, 3, 5.3, { PlotIndex = i })
		return m
	end
	for _, su in { -1, 1 } do
		local foot = CFrame.lookAt(at, at + face) * Vector3.new(su * 6.3, 0, 0)
		Cyl("BannerPost", Vector3.new(foot.X, topY - 0.15, foot.Z), 9.2, 1, WHITE, m, true)
		Ball("Finial", Vector3.new(foot.X, topY + 9.3, foot.Z), 1.6, GOLD, m)
	end
	local board = Part({ Name = "Banner", Size = Vector3.new(12.2, 4, 0.6), CFrame = CFrame.lookAt(at, at + face), Color = accent, Parent = m })
	Part({ Name = "BannerTrim", Size = Vector3.new(13, 0.7, 0.9), CFrame = CFrame.lookAt(at, at + face) * CFrame.new(0, 2.15, 0), Color = GOLD, Parent = m })
	-- 4.3 up: the whole 3-stud sign clears the gold trim (top 2.5 above the board centre), which hid the income line
	Util.Sign(board, "EMPTY PLOT", "Plot " .. i, 12, 3, 4.3, { PlotIndex = i })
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
