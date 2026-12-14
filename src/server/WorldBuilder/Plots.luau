--!strict
-- Plots (S3): workspace.Plots.Plot_<i> (Model, Persistent; attributes OwnerUserId = 0, OwnerName = "", PlotIndex).
-- Base: Classic Stud slab raised RAISE above WorldConfig.PLOT_TOP_Y (top 2.4), so it never shares a plane with the hub
-- floor (top 2.0). Pedestal_<k> at WorldConfig.PedestalPosition (+ RAISE) with
-- Attachment PetSocket (pedestal top, facing the front), the CONTRACTS section 5 attributes and Sign, the S4
-- pedestal mesh (or a gold cap) and a neon glow ring. Banner at WorldConfig.BannerPosition with the owner Sign; a
-- post-and-rail fence in the plot colour (front stays open).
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
local PED_SIZE = Vector3.new(4, 2.6, 4)

-- Heights on the slab (slab top = topY): pedestal topY - 0.15 .. topY + 2.45 (cap 2.3 .. 2.6 or the S4 mesh
-- topY - 0.05 .. topY + 2.45), glow ring topY - 0.08 .. topY + 0.12, fence posts topY - 0.15 .. topY + 3.05, back rails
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
		local scale: number = slot.K
		local bottom = topY - 0.15
		local at = Vector3.new(p.X, bottom + PED_SIZE.Y * scale / 2, p.Z)
		local ped = Part({ Name = "Pedestal_" .. k, Size = PED_SIZE * scale, CFrame = CFrame.lookAt(at, at + face), Color = WHITE, Solid = true, Parent = m })
		-- REF-031: S4 pedestal mesh (4 x 2.5 x 4, white and gold) when inserted; the Part stays as the invisible
		-- collider that carries the attributes, socket, prompt and sign (its top = the mesh top).
		local visual = Util.Asset(ctx, "Props", "HubPedestal") or Util.Asset(ctx, "Props", "Pedestal") -- Day 5: the stud-brick pedestal first
		local socketY = PED_SIZE.Y * scale / 2 + 0.15 -- gold cap top
		if visual then
			socketY = PED_SIZE.Y * scale / 2 -- mesh top = Part top
			visual:ScaleTo(visual:GetScale() * scale)
			local foot = Vector3.new(p.X, topY - 0.05, p.Z)
			visual:PivotTo(CFrame.lookAt(foot, foot + face))
			visual.Name = "PedestalVisual_" .. k
			visual.Parent = m
			ped.Transparency = 1
			ped.CastShadow = false
		else
			Cyl("Cap_" .. k, Vector3.new(p.X, bottom + PED_SIZE.Y * scale - 0.15, p.Z), 0.3, 4.6 * scale, GOLD, m, false)
		end
		-- soft glow ring under each pedestal (Neon disc in the plot colour, 1.1 wider than the pedestal each side)
		Cyl("GlowRing_" .. k, Vector3.new(p.X, topY - 0.08, p.Z), 0.2, 6.2 * scale, accent, m, false, Enum.Material.Neon).Transparency = 0.3
		local socket = Instance.new("Attachment")
		socket.Name = "PetSocket"
		socket.Position = Vector3.new(0, socketY, 0) -- upright, LookVector toward the open front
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
		-- off until WorldBillboards fills it: it shows pedestal signs on the local player's own plot only
		Util.Sign(ped, "LOCKED", "", 7, 3, 6.5, { Station = "Pedestal", PlotIndex = i, Slot = k }).Enabled = false
	end

	-- Fence, 1 stud inside the slab edge along the back and both sides; the front stays open. Day 5: one U-shaped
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
	-- three invisible walls carry the collision: back, then the sides (they stop short of the back wall)
	local wallH = 4
	local function wall(u: number, v: number, wide: number, deep: number, lift: number)
		Part({ Name = "FenceWall", Size = Vector3.new(wide, wallH, deep), CFrame = pcf * CFrame.new(u, topY + wallH / 2 + lift, v), Color = WHITE, Transparency = 1, Solid = true, Shadow = false, Parent = m })
	end
	wall(0, edge, 2 * edge + 1, 1, 0)
	wall(-edge, -0.55, 1, 2 * edge - 1.1, 0.02)
	wall(edge, -0.55, 1, 2 * edge - 1.1, 0.02)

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
	return parts, meshes, string.format("%d plots x %d pedestals, slab top %.1f", count, ctx.WorldConfig.PEDESTALS_PER_PLOT, ctx.WorldConfig.PLOT_TOP_Y + Plots.RAISE)
end

return Plots
