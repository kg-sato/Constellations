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
	-- Day 19 (owner: "remake the original island layout so it matches more with throw food for animals, where there isnt
	-- anything blocking you from instantly playing the game and the shop and wing are accessible in 3 seconds near the
	-- playing section"): both stations are open market pavilions (Hub.luau) flanking the runway between the spawn and the
	-- pad, the Wing Shop east and the Daily Chest west, each facing the runway. A station point is the foot of its
	-- pavilion's front centre; the pavilion runs 1.5 studs toward the runway and 8 away from it (its back flush on the
	-- frontage walk) and 10.5 to each side along Z. They stay out of the launch lane (|X| < 20), out of every pen's straight
	-- walk to the middle (Z -72.5..-62.5 and -28..-18) and 10 studs or more from every other walk
	-- (docs/HUB_SPATIAL_BLUEPRINT.md; tools/hub_layout_check.py checks all of it). A flight lands between them (ReturnPoint).
	WingShop = Vector3.new(22.5, 2, -50),
	DailyChest = Vector3.new(-22.5, 2, -50),
	WalkSpeed = 28, -- studs/s in the hub (the engine default 16 felt slow: owner, Day 9); flight speed is FlightConfig's
	StationRadius = 14, -- HubAction proximity checks (BuyWing at WingShop, ClaimChest at DailyChest, Train at the own TrainSpot)
}

-- 8 square plots (Day 17, owner: "Move the two plots at the back"): two columns of four along the west and east edges,
-- every pen opening onto the plaza, so the middle of the hub stays open from the launch gate to the back court. Odd =
-- west, even = east, nearest the spawn first (rows z -23, -67.5, 21.5, 66), so the first players in a server get the
-- closest plots. The front row starts at z -89.5, clear of Gate_1's column feet (they reach z -92.5); the back row ends
-- at z 88, inside the floor. Every centre follows PLOT_SIZE, but four 44-stud plots already fill a column: to grow them
-- raise FloorSize too (gate0 checks both). Slab centre Y = 1.
WorldConfig.PLOT_SIZE = Vector3.new(44, 2, 44)
WorldConfig.PLOT_TOP_Y = 2
WorldConfig.PEDESTALS_PER_PLOT = 10
WorldConfig.Plots = {} :: { { Index: number, Center: Vector3, Facing: Vector3 } }
do
	local size, gap = WorldConfig.PLOT_SIZE.X, 0.5
	local frontX, northZ = 50, -89.5 -- front edge of every plot (the plaza is 100 wide); north edge of the front row
	local colX = frontX + size / 2
	local east = Vector3.new(1, 0, 0)
	for i, row in { 1, 0, 2, 3 } do -- row 0 is the front (north) row
		local z = northZ + size / 2 + row * (size + gap)
		WorldConfig.Plots[2 * i - 1] = { Index = 2 * i - 1, Center = Vector3.new(-colX, 1, z), Facing = east }
		WorldConfig.Plots[2 * i] = { Index = 2 * i, Center = Vector3.new(colX, 1, z), Facing = -east }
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

-- Day 15 (second pass): Flap Training is Snipe for Baddies' training dummy in our theme.
-- Plot-local studs, see PlotCFrame (the slab's front edge is at Z = -PLOT_SIZE.X / 2 = -22). Day 17 (owner: "Training
-- should be infront of the pen not inside of it"): the station stands on the hub floor in front of the pen, left of
-- the gate as seen from inside, between the pen and the frontage walk (Hub.luau, 14.5 studs out). Rig = foot of the
-- training pinwheel's pedestal, just outside the front fence. Spot = where the trainee stands, farther out, facing the
-- pinwheel and the pen behind it; a dashed white ring of radius Ring round it starts training when its owner steps in
-- (clear of the gate path, the walk and the neighbour plots). Hub = the pinwheel's hub height over the floor.
-- Day 16 (owner: "remake the training setup to look like it"): Snipe's shot, low over the right shoulder. Turn = degrees
-- the trainee stands turned left of the pinwheel, so it sits at their front right like Snipe's dummy before its
-- shooter. Cam = the camera from the spot (plot axes): behind and right of the trainee at shoulder height; Look = the
-- plot-local point it looks at. The camera-side wing hides while training (TrainingClient), which is what kept the old
-- low camera from working: avatars here stand 7-8 studs tall with their wings. Day 17: the Day 16 shot turned round
-- (the trainee faces +Z now), 0.4 lower with the floor. Sign = foot of the upgrade sign against the outside of the
-- front fence beyond the pinwheel, facing the plaza, SignWidth wide.
WorldConfig.Train = {
	Rig = Vector3.new(-10.5, 0, -24.8),
	Spot = Vector3.new(-11.25, 0, -31.2),
	Turn = 30,
	Ring = 3.2,
	Hub = 4.7,
	Cam = Vector3.new(-8.5, 6.1, -4.5),
	Look = Vector3.new(-10, 3.4, -26.2),
	Sign = Vector3.new(-17.9, 0, -22.65),
	SignWidth = 5,
}

-- where the player of this plot trains: on the hub floor in front of the pen, facing the pinwheel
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
