--!strict
-- WorldConfig (FROZEN CONTRACT, Wave 0): exact hub, plot and station coordinates.
-- docs/Constellation_V1_Tech_Spec.md section 1B + master prompt 3.5. Y values are the TOP of the hub floor (+2).

local WorldConfig = {}

WorldConfig.MAX_PLAYERS = 8

WorldConfig.Hub = {
	FloorCenter = Vector3.new(0, 0, 0),
	FloorSize = Vector3.new(220, 4, 220), -- top at Y = +2
	TopY = 2,
	Spawn = CFrame.lookAt(Vector3.new(0, 2, 20), Vector3.new(0, 2, -100)), -- faces -Z down the runway
	LaunchPad = Vector3.new(0, 2, -75),
	LaunchPadRadius = 18, -- LaunchRequest valid only within this distance (studs, horizontal)
	Shrine = Vector3.new(-35, 2, -25), -- Training Shrine
	WingShop = Vector3.new(35, 2, -25),
	DailyChest = Vector3.new(0, 2, 45),
	StationRadius = 14, -- HubAction station-proximity checks (BuyWing at WingShop, Train at Shrine, ClaimChest at DailyChest)
	EggStands = { -- one Stardust egg stand per zone, on the left/right of the runway (ShopConfig.Eggs)
		Vector3.new(-30, 2, -60), Vector3.new(-30, 2, -45), Vector3.new(-30, 2, -30),
		Vector3.new(30, 2, -60), Vector3.new(30, 2, -45), Vector3.new(30, 2, -30),
	},
}

-- 8 plots: 44 x 2 x 44 Classic Stud slabs, Plot_1..4 at X = -85, Plot_5..8 at X = +85, Z = -55, -3, +49, +101.
-- Slab centre Y = 1 (top at Y = 2, flush with the hub floor top). Each faces inward toward X = 0.
WorldConfig.PLOT_SIZE = Vector3.new(44, 2, 44)
WorldConfig.PLOT_TOP_Y = 2
WorldConfig.PEDESTALS_PER_PLOT = 10
WorldConfig.Plots = {} :: { { Index: number, Center: Vector3, FacingX: number } }
do
	local zs = { -55, -3, 49, 101 }
	for i = 1, 8 do
		local left = i <= 4
		local z = zs[((i - 1) % 4) + 1]
		WorldConfig.Plots[i] = { Index = i, Center = Vector3.new(if left then -85 else 85, 1, z), FacingX = if left then 1 else -1 }
	end
end

-- Pedestal sockets: 2 rows of 5 on the plot slab top, local to the plot centre (X toward the hub = +FacingX).
function WorldConfig.PedestalPosition(plotIndex: number, slot: number): Vector3
	local plot = WorldConfig.Plots[plotIndex]
	local row = if slot <= 5 then 0 else 1 -- row 0 nearer the hub
	local col = (slot - 1) % 5 -- 0..4 along Z
	local x = plot.Center.X + plot.FacingX * (8 - row * 14)
	local z = plot.Center.Z + (col - 2) * 8
	return Vector3.new(x, WorldConfig.PLOT_TOP_Y, z)
end

-- Owner banner sign position (back edge of the plot, facing the hub).
function WorldConfig.BannerPosition(plotIndex: number): Vector3
	local plot = WorldConfig.Plots[plotIndex]
	return Vector3.new(plot.Center.X - plot.FacingX * 18, WorldConfig.PLOT_TOP_Y, plot.Center.Z)
end

-- Where a player stands when teleported home (front edge of the plot).
function WorldConfig.PlotSpawn(plotIndex: number): CFrame
	local plot = WorldConfig.Plots[plotIndex]
	local p = Vector3.new(plot.Center.X + plot.FacingX * 18, WorldConfig.PLOT_TOP_Y + 3, plot.Center.Z)
	return CFrame.lookAt(p, Vector3.new(plot.Center.X, p.Y, plot.Center.Z))
end

-- Return-to-hub point after a landing (in front of the launch pad, facing it).
WorldConfig.ReturnPoint = CFrame.lookAt(Vector3.new(0, 5, -50), Vector3.new(0, 5, -75))

return WorldConfig
