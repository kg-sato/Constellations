--!strict
-- WorldConfig (FROZEN CONTRACT, Wave 0): exact hub, plot and station coordinates.
-- docs/Constellation_V1_Tech_Spec.md section 1B + master prompt 3.5. Y values are the TOP of the hub floor (+2).

local WorldConfig = {}

WorldConfig.MAX_PLAYERS = 8

WorldConfig.Hub = {
	FloorCenter = Vector3.new(0, 0, -10), -- x -100..100, z -110..90: the launch edge stays at z -110
	FloorSize = Vector3.new(200, 4, 200), -- top at Y = +2
	TopY = 2,
	Spawn = CFrame.lookAt(Vector3.new(0, 2, -26), Vector3.new(0, 2, -100)), -- 49 studs from the pad, faces it
	LaunchPad = Vector3.new(0, 2, -75),
	LaunchPadRadius = 18, -- LaunchRequest valid only within this distance (studs, horizontal)
	WingShop = Vector3.new(28, 2, -26),
	DailyChest = Vector3.new(0, 2, 3),
	WalkSpeed = 28, -- studs/s in the hub (the engine default 16 felt slow: owner, Day 9); flight speed is FlightConfig's
	StationRadius = 14, -- HubAction proximity checks (BuyWing at WingShop, ClaimChest at DailyChest, Train at the own TrainSpot)
}

-- 8 square plots in a U round the pad (Day 9): 1-4 west and east of it, 5-8 in a row to the south, nearest first, so the
-- first players in a server get the closest plots. Every centre follows PLOT_SIZE: to grow the plots raise PLOT_SIZE
-- (44 to 46 fits this floor; past that raise FloorSize too, gate0 checks both). Slab centre Y = 1.
WorldConfig.PLOT_SIZE = Vector3.new(44, 2, 44)
WorldConfig.PLOT_TOP_Y = 2
WorldConfig.PEDESTALS_PER_PLOT = 10
WorldConfig.Plots = {} :: { { Index: number, Center: Vector3, Facing: Vector3 } }
do
	local size, gap = WorldConfig.PLOT_SIZE.X, 2
	local frontX, northZ = 44, -80 -- front edge of the west / east plots; north edge of plots 1 and 2
	local colX, z1 = frontX + size / 2, northZ + size / 2
	local z2 = z1 + size + gap
	local rowZ = northZ + 2 * size + gap + 6 + size / 2 -- 6: the south lane
	local inX, outX = 1 + size / 2, 1 + size + gap + size / 2
	local east, north = Vector3.new(1, 0, 0), Vector3.new(0, 0, -1)
	for i, p in {
		{ -colX, z1, east }, { colX, z1, -east }, { -colX, z2, east }, { colX, z2, -east },
		{ -inX, rowZ, north }, { inX, rowZ, north }, { -outX, rowZ, north }, { outX, rowZ, north },
	} :: { { any } } do
		WorldConfig.Plots[i] = { Index = i, Center = Vector3.new(p[1], 1, p[2]), Facing = p[3] }
	end
end

-- Plot-local frame at Y 0: X = across the front, -Z = toward the open front, +Z = toward the back fence.
function WorldConfig.PlotCFrame(plotIndex: number): CFrame
	local plot = WorldConfig.Plots[plotIndex]
	local c = Vector3.new(plot.Center.X, 0, plot.Center.Z)
	return CFrame.lookAt(c, c + plot.Facing)
end

-- Day 10: the plot is a pen. The pets that used to stand on pedestals walk around in it (PetVisualController), and each
-- slot is a nest along the side fences: U across and V back from the plot centre, in unlock order, back to front. The
-- names stay "Pedestal" (saved data, remotes and attributes). Bay = the widest pet a slot is planned for (all equal now).
WorldConfig.PedestalLayout = {} :: { { U: number, V: number, Bay: number, K: number } }
for row = 0, 4 do
	for _, u in { -15.5, 15.5 } do
		table.insert(WorldConfig.PedestalLayout, { U = u, V = 14.5 - 7.25 * row, Bay = 12, K = 1 })
	end
end
-- the walk zone in plot-local studs (5 studs clear of the banner at the back), the gap in the front fence, a nest's width
-- and the longest side a pen pet is drawn at
WorldConfig.Pen = { HalfX = 11.5, FrontZ = -17.5, BackZ = 12, Gate = 14, Nest = 3.6, Fit = 13 }
for _, slot in WorldConfig.PedestalLayout do -- authored for 44-stud plots
	local k = WorldConfig.PLOT_SIZE.X / 44
	slot.U, slot.V, slot.Bay = slot.U * k, slot.V * k, slot.Bay * k
end

-- Day 15 (second pass): Flap Training is Snipe for Baddies' training dummy in our theme, inside the player's own pen.
-- Plot-local studs, see PlotCFrame. Rig = foot of the training pinwheel's pedestal, just inside the front fence left of
-- the gate. Spot = where the trainee stands; a dashed white ring of radius Ring round it starts training when its owner
-- steps in (clear of the gate path and the nests, gate0 checks it). Hub = the pinwheel's hub height over the slab.
-- Day 16 (owner: "remake the training setup to look like it"): Snipe's shot, low over the right shoulder. Turn = degrees
-- the trainee stands turned left of the pinwheel, so it sits at their front right like Snipe's dummy before its
-- shooter. Cam = the camera from the spot (plot axes): behind and right of the trainee at shoulder height; Look = the
-- plot-local point it looks at. The camera-side wing hides while training (TrainingClient), which is what kept the old
-- low camera from working: avatars here stand 7-8 studs tall with their wings. Sign = foot of the upgrade sign on the
-- front fence left of the pinwheel, facing into the pen, SignWidth wide.
WorldConfig.Train = {
	Rig = Vector3.new(-11, 0, -18.35),
	Spot = Vector3.new(-10.25, 0, -12), -- -12.8 put plots 4 and 8 under two station radii apart (gate0)
	Turn = 30,
	Ring = 3.2,
	Hub = 4.7,
	Cam = Vector3.new(8.5, 6.5, 4.5),
	Look = Vector3.new(-11.5, 3.8, -17),
	Sign = Vector3.new(-17.9, 0, -20.3),
	SignWidth = 5,
}

-- where the player of this plot trains: on the pen floor, facing the pinwheel
function WorldConfig.TrainSpot(plotIndex: number): CFrame
	local pcf = WorldConfig.PlotCFrame(plotIndex)
	local at = pcf * (WorldConfig.Train.Spot + Vector3.new(0, WorldConfig.PLOT_TOP_Y, 0))
	local rig = pcf * (WorldConfig.Train.Rig + Vector3.new(0, WorldConfig.PLOT_TOP_Y, 0))
	return CFrame.lookAt(at, Vector3.new(rig.X, at.Y, rig.Z)) * CFrame.Angles(0, math.rad(WorldConfig.Train.Turn), 0)
end

-- the foot of this plot's training pinwheel, turned to face its trainee
function WorldConfig.TrainRig(plotIndex: number): CFrame
	local pcf = WorldConfig.PlotCFrame(plotIndex)
	local rig = pcf * (WorldConfig.Train.Rig + Vector3.new(0, WorldConfig.PLOT_TOP_Y, 0))
	local at = pcf * (WorldConfig.Train.Spot + Vector3.new(0, WorldConfig.PLOT_TOP_Y, 0))
	return CFrame.lookAt(rig, Vector3.new(at.X, rig.Y, at.Z))
end

-- the training camera of this plot and the point it looks at
function WorldConfig.TrainShot(plotIndex: number): (Vector3, Vector3)
	local pcf = WorldConfig.PlotCFrame(plotIndex)
	local T = WorldConfig.Train
	return pcf * (T.Spot + T.Cam + Vector3.new(0, WorldConfig.PLOT_TOP_Y, 0)), pcf * (T.Look + Vector3.new(0, WorldConfig.PLOT_TOP_Y, 0))
end

function WorldConfig.PedestalPosition(plotIndex: number, slot: number): Vector3
	local p = WorldConfig.PedestalLayout[slot]
	return WorldConfig.PlotCFrame(plotIndex) * Vector3.new(p.U, WorldConfig.PLOT_TOP_Y, p.V)
end

-- Owner banner sign position (back edge of the plot, facing the front).
function WorldConfig.BannerPosition(plotIndex: number): Vector3
	return WorldConfig.PlotCFrame(plotIndex) * Vector3.new(0, WorldConfig.PLOT_TOP_Y, WorldConfig.PLOT_SIZE.X / 2 - 4)
end

-- Day 10: where the player of this plot wakes up after a flight (Pets/WakeSets), far behind the hub and turned away from it
-- and from the corridor; one spot a plot, so two players never share one.
function WorldConfig.WakeSpot(plotIndex: number): CFrame
	return CFrame.new((plotIndex - 4.5) * 400, 700, 2600) * CFrame.Angles(0, math.pi, 0)
end

-- Return-to-hub point after a landing (in front of the launch pad, facing it).
WorldConfig.ReturnPoint = CFrame.lookAt(Vector3.new(0, 5, -50), Vector3.new(0, 5, -75))

return WorldConfig
