--!strict
-- Plots (S3): workspace.Plots.Plot_<i> (Model, Persistent; attributes OwnerUserId = 0, OwnerName = "", PlotIndex).
-- Base: Classic Stud slab raised RAISE above WorldConfig.PLOT_TOP_Y (top 2.4), so it never shares a plane with the hub
-- floor (top 2.0). Day 10, a pen: Pedestal_<k> at WorldConfig.PedestalPosition (+ RAISE) is an invisible data carrier
-- with Attachment PetSocket, the CONTRACTS section 5 attributes and Sign; PedestalVisual_<k> is the nest over it. The pets
-- walk round the middle (drawn by each client). Banner at WorldConfig.BannerPosition with the owner Sign; a
-- post-and-rail fence in the plot colour all round, with a gate gap in the front. Day 15: Flap Training by the gate: the
-- TrainRig pinwheel, the TrainRing dashes round the trainee's spot and the TrainSign; Day 17 moved all three out in front
-- of the pen onto the hub floor (WorldConfig.Train).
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
local NEST = Vector3.new(3.6, 0.5, 3.6)
local STRAW = RGB(236, 204, 128)

-- Heights on the slab (slab top = topY): nest topY - 0.05 .. topY + 0.45, fence posts topY - 0.15 .. topY + 3.05, back rails
-- centred topY + 1.15 / 2.35, side rails topY + 1.23 / 2.43 (side rails stop 0.45 short of the corner posts' centre
-- line, so they never touch the back rails), banner board / trim / finials all at their own heights.
local function buildPlot(ctx: Ctx, i: number): Model
	local WC = ctx.WorldConfig
	local plot = WC.Plots[i]
	local size: Vector3 = WC.PLOT_SIZE
	local half = size / 2
	local centre: Vector3 = plot.Center
	local pcf: CFrame = WC.PlotCFrame(i) -- plot-local: -Z = the open front
	local face: Vector3 = plot.Facing
	local topY: number = WC.PLOT_TOP_Y + Plots.RAISE
	local accent = ACCENTS[(i - 1) % #ACCENTS + 1]

	local m = Util.Model("Plot_" .. i)
	m:SetAttribute("OwnerUserId", 0)
	m:SetAttribute("OwnerName", "")
	m:SetAttribute("PlotIndex", i)
	Util.Stream(m, Enum.ModelStreamingMode.Persistent)

	local base = Part({ Name = "Base", Size = size, CFrame = CFrame.new(centre.X, topY - half.Y, centre.Z), Color = BASE, Solid = true, Shadow = false, Parent = m })
	Util.Studs(ctx, base, "StudTile", 4)
	m.PrimaryPart = base

	for k = 1, WC.PEDESTALS_PER_PLOT do
		local p: Vector3 = WC.PedestalPosition(i, k)
		local slot = WC.PedestalLayout[k]
		local at = Vector3.new(p.X, topY - 0.05 + NEST.Y / 2, p.Z)
		local ped = Part({ Name = "Pedestal_" .. k, Size = NEST, CFrame = CFrame.lookAt(at, at + face), Color = WHITE, Transparency = 1, Shadow = false, Parent = m })
		local visual = Util.Asset(ctx, "Props", "PenNest")
		if visual then
			local foot = Vector3.new(p.X, topY - 0.05, p.Z)
			visual:PivotTo(CFrame.lookAt(foot, foot + face))
			for _, d in visual:GetDescendants() do
				if d:IsA("BasePart") then
					d.CanCollide = false
					if d:GetAttribute("Kind") == "tint" then
						d.Color = accent
					end
				end
			end
			visual.Name = "PedestalVisual_" .. k
			visual.Parent = m
		else
			Cyl("PedestalVisual_" .. k, Vector3.new(p.X, topY - 0.05, p.Z), 0.3, NEST.X, STRAW, m, false)
		end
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

	-- Day 15, second pass: Snipe for Baddies' training dummy in our theme. Day 17 (owner: "Training should be infront of
	-- the pen not inside of it"): the training pinwheel stands on a stepped pedestal on the hub floor just outside the
	-- front fence left of the gate (seen from inside), turned to its trainee (WorldConfig.TrainRig); a dashed white ring
	-- farther out marks the trainee's spot (the owner steps in to train, TrainingClient), so the shot looks over the
	-- pinwheel into the own pen; the upgrade sign stands against the outside of the front fence beyond the pinwheel, facing
	-- the plaza. None of it collides (owner: "Too many small objects in the hub that you run into"). TrainHead (hub, four
	-- paper-pinwheel blades, cap) is spun and coloured by every client from the plot's TrainLevel attribute (HubServer).
	-- TrainRoot holds the owner's "+N / FLAP" sign over the pinwheel; TrainSignFace carries the sign's SurfaceGui (filled
	-- by the owner's client) and the Upgrade prompt, built off (only the owner's client turns it on, and the server checks
	-- the plot again).
	local TR = WC.Train
	local rigFoot: CFrame = WC.TrainRig(i) -- on the hub floor (PLOT_TOP_Y is the floor top)
	local rig = Util.Model("TrainRig", m)
	Part({ Name = "TrainRigBase", Size = Vector3.new(3.6, 0.65, 3.6), CFrame = rigFoot * CFrame.new(0, 0.275, 0), Color = WHITE, Shadow = true, Parent = rig })
	Part({ Name = "TrainRigStep", Size = Vector3.new(2.6, 0.5, 2.6), CFrame = rigFoot * CFrame.new(0, 0.8, 0), Color = accent, Shadow = true, Parent = rig })
	local poleTop = TR.Hub + 0.35
	Part({ Name = "TrainRigPole", Shape = Enum.PartType.Cylinder, Size = Vector3.new(poleTop - 1, 0.85, 0.85), CFrame = rigFoot * CFrame.new(0, 1 + (poleTop - 1) / 2, 0.15) * Util.UPRIGHT, Color = WHITE, Shadow = true, Parent = rig })
	Part({ Name = "TrainRigAxle", Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.7, 0.45, 0.45), CFrame = rigFoot * CFrame.new(0, TR.Hub, -0.2) * CFrame.Angles(0, math.pi / 2, 0), Color = GOLD, Parent = rig })
	-- head frame: the hub, the spin axis along its Z (toward the trainee is -Z)
	local headCF: CFrame = rigFoot * CFrame.new(0, TR.Hub, -0.62)
	local head = Util.Model("TrainHead", rig)
	local L = 2.3 -- Day 16: a wheel 6.5 studs across, a third of the height of Snipe's shoulder shot like its dummy
	local bladeAt = CFrame.fromMatrix(Vector3.new(L / 2, L / 2, 0), Vector3.new(0, 0, -1), Vector3.new(0, 1, 0), Vector3.new(1, 0, 0))
	for k = 0, 3 do -- a paper pinwheel: four right triangles, each with one tip on the hub and its right angle outside
		local blade = Util.Wedge({ Name = "TrainBlade", Size = Vector3.new(0.25, L, L), CFrame = headCF * CFrame.Angles(0, 0, k * math.pi / 2) * bladeAt, Color = if k % 2 == 0 then accent else WHITE, Shadow = true, Parent = head })
		blade:SetAttribute("Blade", k % 2 + 1)
	end
	Part({ Name = "TrainHub", Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.4, 0.9, 0.9), CFrame = headCF * CFrame.Angles(0, math.pi / 2, 0), Color = GOLD, Parent = head })
	Ball("TrainCap", (headCF * CFrame.new(0, 0, -0.26)).Position, 0.55, WHITE, head)
	head.WorldPivot = headCF
	-- the ring: twelve neon dashes round the spot, lifted clear of the floor (2.02..2.14, under the walks' 2.16)
	local spot: CFrame = WC.TrainSpot(i)
	local ring = Util.Model("TrainRing", m)
	local centre = Vector3.new(spot.X, WC.PLOT_TOP_Y + 0.08, spot.Z)
	for k = 0, 11 do
		local a = k * math.pi / 6
		local at = centre + Vector3.new(math.cos(a), 0, math.sin(a)) * TR.Ring
		Part({ Name = "TrainRingDash", Size = Vector3.new(0.5, 0.12, 1.05), CFrame = CFrame.lookAt(at, at + Vector3.new(-math.sin(a), 0, math.cos(a))), Color = WHITE, Material = Enum.Material.Neon, Shadow = false, Parent = ring })
	end
	-- the owner's "+N / FLAP" sign over the pinwheel
	local trainRoot = Util.Anchor("TrainRoot", (rigFoot * CFrame.new(0, TR.Hub + L * 1.42 + 1, 0)).Position, m) -- the sign clears the top blade
	local padSign = Util.Sign(trainRoot, "+1 / FLAP", "", 4.6, 1.3, 0, { Station = "Train", PlotIndex = i })
	padSign.Enabled, padSign.MaxDistance = false, 150 -- Day 17: the back plots' pinwheels are 137 studs from the return point
	-- the upgrade sign: Day 16, Snipe's fence sign: a thick frame and stubby legs in the plot colour round a pale blue face.
	-- Day 17: on the hub floor against the outside of the front fence, facing the plaza (the plot frame's front)
	local sw = TR.SignWidth
	local signFoot: CFrame = WC.PlotCFrame(i) * CFrame.new(TR.Sign.X, WC.PLOT_TOP_Y, TR.Sign.Z)
	for _, sx in { -1, 1 } do
		Part({ Name = "TrainSignLeg", Size = Vector3.new(0.8, 1.2, 0.5), CFrame = signFoot * CFrame.new(sx * (sw / 2 - 0.4), 0.6, 0), Color = accent, Shadow = true, Parent = m })
	end
	Part({ Name = "TrainSignBack", Size = Vector3.new(sw, 3.6, 0.5), CFrame = signFoot * CFrame.new(0, 3, 0), Color = accent, Shadow = true, Parent = m })
	-- Snipe's pale blue face; the text is white with a dark outline (WorldBillboards)
	local signFace = Part({ Name = "TrainSignFace", Size = Vector3.new(sw - 1, 2.6, 0.06), CFrame = signFoot * CFrame.new(0, 3, -0.29), Color = RGB(196, 214, 240), Shadow = false, Parent = m })
	Util.SurfaceSign(signFace, "FLAP TRAINING", "", 80, { Station = "TrainBoard", PlotIndex = i })
	local promptAt = Instance.new("Attachment")
	promptAt.Name = "PromptAt"
	promptAt.Position = Vector3.new(0, -1.6, 0) -- the press-E pill sits at the sign's foot
	promptAt.Parent = signFace
	local pr = Util.Prompt(promptAt, "TrainUpgrade", "Upgrade", "Flap Training", { PlotIndex = i })
	pr.Enabled, pr.MaxActivationDistance = false, 9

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
