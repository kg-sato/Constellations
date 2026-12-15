--!strict
-- Plots (S3): workspace.Plots.Plot_<i> (Model, Persistent; attributes OwnerUserId = 0, OwnerName = "", PlotIndex).
-- Base: Classic Stud slab raised RAISE above WorldConfig.PLOT_TOP_Y (top 2.4), so it never shares a plane with the hub
-- floor (top 2.0). Day 10, a pen: Pedestal_<k> at WorldConfig.PedestalPosition (+ RAISE) is an invisible data carrier
-- with Attachment PetSocket, the CONTRACTS section 5 attributes and Sign; PedestalVisual_<k> is the nest over it. The pets
-- walk round the middle (drawn by each client). Banner at WorldConfig.BannerPosition with the owner Sign; a
-- post-and-rail fence in the plot colour all round, with a gate gap in the front. Day 15: TrainPad / TrainRoot on the walk
-- before the gate and the TrainBoard on the front fence (Flap Training).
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

	-- Day 15: Flap Training in front of the gate. TrainPad marks the spot on the walk (a neon disc in the plot colour on a
	-- white rim: tops 2.28 and 2.23, over the walk's 2.16, under the slab's 2.4); TrainRoot holds the Train prompt and the
	-- owner's sign. The upgrade board is the plot banner at 0.6 scale standing just inside the front fence beside the
	-- gate (its panel clears the fence top), with the text painted on its panel (TrainBoard, a SurfaceGui) and the Upgrade
	-- prompt over the fence at its foot. Prompts and the pad sign are built off: only the owner's client turns them on
	-- (TrainingClient, WorldBillboards), and the server checks the player's own plot again.
	local spot: CFrame = WC.TrainSpot(i)
	Cyl("TrainPadRim", spot.Position + Vector3.new(0, 0.05, 0), 0.18, 5.8, WHITE, m, false)
	Cyl("TrainPad", spot.Position + Vector3.new(0, 0.08, 0), 0.2, 5, accent, m, false, Enum.Material.Neon)
	local trainRoot = Util.Anchor("TrainRoot", spot.Position + Vector3.new(0, 2.5, 0), m)
	local padSign = Util.Sign(trainRoot, "FLAP TRAINING", "", 8, 2.4, 4.5, { Station = "Train", PlotIndex = i })
	padSign.Enabled, padSign.MaxDistance = false, 120 -- the far plots are 93 studs from the return point
	local b: Vector3 = WC.Train.Board
	local k = WC.Train.BoardWidth / 14 -- PlotBanner is 14 studs wide; its panel is 11.2 x 3 x 0.2 at (0, 7, -0.32)
	local boardFoot: CFrame = pcf * CFrame.new(b.X, topY - 0.05 + b.Y, b.Z)
	local boardVisual = Util.Asset(ctx, "Props", "PlotBanner")
	if boardVisual then
		boardVisual:ScaleTo(boardVisual:GetScale() * k)
		boardVisual:PivotTo(boardFoot)
		for _, d in boardVisual:GetDescendants() do
			if d:IsA("BasePart") then
				d.CanCollide = false
				if d:GetAttribute("Kind") == "tint" then
					d.Color = accent
				end
			end
		end
		boardVisual.Name = "TrainBoardVisual"
		boardVisual.Parent = m
	end
	-- the panel face, 0.06 proud of the mesh panel; a plain plank in the plot colour when the banner asset is missing
	local board = Part({ Name = "TrainBoard", Size = Vector3.new(11.2 * k * 0.96, 3 * k * 0.92, 0.05), CFrame = boardFoot * CFrame.new(0, 7 * k, -0.42 * k - 0.06), Color = accent, Transparency = if boardVisual then 1 else 0, Shadow = false, Parent = m })
	Util.SurfaceSign(board, "FLAP TRAINING", "", 60, { Station = "TrainBoard", PlotIndex = i })
	local foot = Instance.new("Attachment")
	foot.Name = "PromptAt"
	foot.Position = Vector3.new(0, -3, -1) -- over the fence in front of the board: the press-E pill sits under the panel
	foot.Parent = board
	for _, pr in { Util.Prompt(trainRoot, "Train", "Train", "Flap Training", { PlotIndex = i }), Util.Prompt(foot, "TrainUpgrade", "Upgrade", "Flap Training", { PlotIndex = i }) } do
		pr.Enabled, pr.MaxActivationDistance = false, 10 -- the board's pill: from the walk, 1.5 studs past the fence
	end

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
