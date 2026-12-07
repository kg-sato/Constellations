--!strict
-- Plots (S3): workspace.Plots.Plot_<i> (Model, Persistent; attributes OwnerUserId = 0, OwnerName = "", PlotIndex).
-- Base: Classic Stud slab raised RAISE above WorldConfig.PLOT_TOP_Y (top 2.4) so where it overlaps the hub floor
-- edge (floor top 2.0) no two faces share a plane. Pedestal_<k> at WorldConfig.PedestalPosition (+ RAISE) with
-- Attachment PetSocket (top of the gold cap, facing the hub), the CONTRACTS section 5 attributes, Prompt and Sign.
-- Banner at WorldConfig.BannerPosition with the owner Sign; a low fence in the plot colour (front stays open).
local Util = require(script.Parent.Util)

type Ctx = Util.Ctx

local RGB = Color3.fromRGB
local Part, Cyl = Util.Part, Util.Cyl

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

-- Heights on the slab (slab top = topY): pedestal 2.25..4.85 with cap 4.7..5.0, back rail bottom topY - 0.1 /
-- top topY + 1.05, side rails topY - 0.2 .. topY + 0.9 (all different, so corner overlaps never share a plane).
local function buildPlot(ctx: Ctx, i: number): Model
	local WC = ctx.WorldConfig
	local plot = WC.Plots[i]
	local size: Vector3 = WC.PLOT_SIZE
	local half = size / 2
	local centre: Vector3 = plot.Center
	local fx: number = plot.FacingX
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
		local bottom = topY - 0.15
		local at = Vector3.new(p.X, bottom + PED_SIZE.Y / 2, p.Z)
		local ped = Part({ Name = "Pedestal_" .. k, Size = PED_SIZE, CFrame = CFrame.lookAt(at, at + Vector3.new(fx, 0, 0)), Color = WHITE, Solid = true, Parent = m })
		Cyl("Cap_" .. k, Vector3.new(p.X, bottom + PED_SIZE.Y - 0.15, p.Z), 0.3, 4.6, GOLD, m, false)
		local socket = Instance.new("Attachment")
		socket.Name = "PetSocket"
		socket.Position = Vector3.new(0, PED_SIZE.Y / 2 + 0.15, 0) -- cap top; upright, LookVector toward the hub
		socket.Parent = ped
		ped:SetAttribute("Unlocked", false)
		ped:SetAttribute("PetSpecies", "")
		ped:SetAttribute("PetScale", 1)
		ped:SetAttribute("PetMut", "None")
		ped:SetAttribute("PetRarity", "")
		ped:SetAttribute("IncomePerSec", 0)
		ped:SetAttribute("Pending", 0)
		ped:SetAttribute("Slot", k)
		ped:SetAttribute("PlotIndex", i)
		Util.Prompt(ped, "Pedestal", "Place Pet", "Pedestal " .. k, { PlotIndex = i, Slot = k })
		Util.Sign(ped, "LOCKED", "", 7, 2.2, 6.5, { Station = "Pedestal", PlotIndex = i, Slot = k })
	end

	-- Fence: back rail + two side rails, outer faces 0.2 inside the slab edge; front (toward the hub) left open.
	local railW = 1.2
	local inset = half.X - 0.2 - railW / 2
	local backBottom, backTop = topY - 0.1, topY + 1.05
	Part({
		Name = "Fence", Size = Vector3.new(railW, backTop - backBottom, size.Z - 0.8),
		CFrame = CFrame.new(centre.X - fx * inset, (backTop + backBottom) / 2, centre.Z), Color = accent, Solid = true, Parent = m,
	})
	local sideBottom, sideTop = topY - 0.2, topY + 0.9
	for _, sz in { -1, 1 } do
		Part({
			Name = "Fence", Size = Vector3.new(size.X - 0.8, sideTop - sideBottom, railW),
			CFrame = CFrame.new(centre.X, (sideTop + sideBottom) / 2, centre.Z + sz * (half.Z - 0.2 - railW / 2)), Color = accent, Solid = true, Parent = m,
		})
	end
	for _, sx in { -1, 1 } do
		for _, sz in { -1, 1 } do
			Cyl("FencePost", Vector3.new(centre.X + sx * (half.X - 0.8), topY - 0.15, centre.Z + sz * (half.Z - 0.8)), 2.6, 1.8, WHITE, m, true)
		end
	end

	-- Banner: two posts and a board facing the hub, owner name on the Sign above it (S5 fills OwnerName).
	local bp: Vector3 = WC.BannerPosition(i)
	for _, sz in { -1, 1 } do
		Cyl("BannerPost", Vector3.new(bp.X, topY - 0.15, bp.Z + sz * 6.3), 9.2, 1, WHITE, m, true)
	end
	local at = Vector3.new(bp.X, topY + 7, bp.Z)
	local board = Part({ Name = "Banner", Size = Vector3.new(12.2, 4, 0.6), CFrame = CFrame.lookAt(at, at + Vector3.new(fx, 0, 0)), Color = accent, Parent = m })
	Util.Sign(board, "EMPTY PLOT", "Plot " .. i, 12, 3, 3.8, { PlotIndex = i })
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
