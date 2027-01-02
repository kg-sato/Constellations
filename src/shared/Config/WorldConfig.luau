--!strict
-- WorldConfig (FROZEN CONTRACT, Wave 0): exact hub, plot and station coordinates.
-- docs/Constellation_V1_Tech_Spec.md section 1B + master prompt 3.5. Y values are the TOP of the hub floor (+2).

local WorldConfig = {}

WorldConfig.MAX_PLAYERS = 8

WorldConfig.Hub = {
	-- Day 19 (second pass): x -153.6..153.6, z -110..78.3. The launch edge stays at z -110; the rest follows the pen ring
	-- (PenRing below): the outer corners of the two end pens and of the two back pens stand 0.3 inside the rim, so no
	-- player gets behind the ring. gate0 checks that every pen is on the floor.
	-- Day 20 (owner on the canvas: "move everything closer together"): 36-stud pens on a tighter ring, so the floor
	-- shrinks to x -123.6..123.6, z -110..48.5 and the spawn comes 9 studs nearer the pad.
	FloorCenter = Vector3.new(0, 0, -30.74),
	FloorSize = Vector3.new(247.2, 4, 158.52), -- top at Y = +2
	TopY = 2,
	Spawn = CFrame.lookAt(Vector3.new(0, 2, -35), Vector3.new(0, 2, -100)), -- 40 studs from the pad, faces it
	LaunchPad = Vector3.new(0, 2, -75),
	LaunchPadRadius = 18, -- LaunchRequest valid only within this distance (studs, horizontal)
	-- Day 19 (owner: "remake the original island layout so it matches more with throw food for animals, where there isnt
	-- anything blocking you from instantly playing the game and the shop and wing are accessible in 3 seconds near the
	-- playing section"; second pass, owner on the review canvas: "Make the layout so the pens are all facing the launch
	-- pad and the shop and gift are on the side of the launch facing them"): the hub is a theatre. The launch pad is the
	-- stage under Gate_1, the eight pens are the audience on a half ring round it (PenRing), and the two stations are the
	-- stage's wings: the Wing Shop east of the pad and the Daily Chest west of it, level with it, turned StationTurn
	-- degrees from due south toward the middle so they face the pens and the spawn. A station point is on its stand's
	-- centre line, 1.5 studs behind the stand's front edge (the footprints: Hub.luau STAND, GIFT, TREE, FROST). They stay
	-- out of the launch lane (|X| < 20) and 10 studs or more from the end pens' walks to the pad, the
	-- pad's wings and the north rim (docs/HUB_SPATIAL_BLUEPRINT.md; tools/hub_layout_check.py checks all of it).
	WingShop = Vector3.new(42, 2, -87), -- Day 20: 2.5 north, 10 clear of the end pens' walks on the tighter ring
	-- Owner, 2026-12-24 ("swap places with the physical location of it with the daily gift"): the event's stand, Boreas' sleigh
	-- (docs/FROSTFALL.md), is the one beside the pad and the Daily Chest stands flush outside of it, on one row, 0.2 between them.
	-- 10.1 are left to the pad's wing, to Gate_1's west column and to pen 7's walk, so moving either 0.25 any way breaks a rule. The
	-- server has the sleigh in the world only while the season runs (EventServer)
	FrostStall = Vector3.new(-35.8, 2, -87.8),
	DailyChest = Vector3.new(-50.28, 2, -85.25),
	-- Day 23 (owner: "Make another hut similar to the wing upgrades thats basically a skill tree to upgrade there"): the
	-- Sky Tree, where luck is bought, stands flush beside the Wing Shop on its row (same StationTurn, 0.25
	-- east of it, 4.25 set back), its own footprint 9 to each side (Hub.luau TREE). It is the only spot inside the 3 s
	-- reach that keeps every gap at 10 or more or flush: its back corner meets Gate_1's east column plinth (0.28) and its
	-- back stays 10.2 off the north rim, so moving it 0.25 any way breaks a rule (tools/hub_layout_check.py).
	SkyTree = Vector3.new(62.68, 2, -87.67),
	-- 2026-12-25: the pet airship's pier (Hub.luau PIER) on the open lawn of the north-east corner, its back corner flush with the north
	-- rim: the ship lies in the open air beyond the balustrade and takes no floor. For section 10 and later, so it need not be in the
	-- first view or 3 s away
	Airship = Vector3.new(101.5, 2, -101.46),
	-- 2027-01-02 (owner: "add a physical leaderboard to incite competition on the main map"): the boards of the week (Hub.luau buildLeaderboard) stand in the
	-- open air beyond the balustrade, over the Wing Shop, turned like it. It is the only place in the first view from the spawn that has room for three
	-- of them; they take no floor. From the spawn the shop's name hangs before the lowest rows of the right board, from the pad all is free
	Leaderboard = Vector3.new(48, 2, -119),
	StationTurn = 10,
	WalkSpeed = 28, -- studs/s in the hub (the engine default 16 felt slow: owner, Day 9); flight speed is FlightConfig's
	StationRadius = 14, -- HubAction proximity checks (BuyWing at WingShop, ClaimChest at DailyChest, Train at the own TrainSpot)
}

-- A station's frame on the floor: the origin is its point at the floor top, its front (LookVector, local -Z) points at
-- the players. Hub.luau builds the stand in it, Flight/HubAmbience hangs its effects and the wings for sale in it and
-- HubServer's TeleportTo drops the player in front of it.
function WorldConfig.StationCFrame(name: string): CFrame
	local hub = WorldConfig.Hub
	local p: Vector3 = (hub :: any)[name]
	local base = Vector3.new(p.X, hub.TopY, p.Z)
	local a = math.rad(hub.StationTurn)
	return CFrame.lookAt(base, base + Vector3.new(-math.sign(p.X) * math.sin(a), 0, math.cos(a)))
end

-- 8 square plots (Day 19, second pass, owner: "Make the layout so the pens are all facing the launch pad"): the pens
-- stand on a half ring round the launch pad, south of it, each turned to face the pad: centres PenRing.Radius from the
-- pad's centre, one every PenRing.Pitch degrees, four on each side of the line from the pad through the spawn. Odd =
-- west, even = east, nearest that line first, so the first players in a server get the pens nearest the spawn. At this
-- pitch the front corners of neighbouring pens stand 0.3 apart: the ring is closed, the only way into a pen is its
-- gate. Every pen's gate is 88 studs from the pad's rim (3.1 s at WalkSpeed). Every centre follows PLOT_SIZE: to grow
-- the pens raise Radius or Pitch and Hub.FloorSize with them (gate0 checks all three). Slab centre Y = 1.
WorldConfig.PLOT_SIZE = Vector3.new(36, 2, 36) -- Day 20: 44 -> 36, so the ring could close in from 128 to 102.66
WorldConfig.PLOT_TOP_Y = 2
WorldConfig.PEDESTALS_PER_PLOT = 10
WorldConfig.PenRing = { Radius = 102.66, Pitch = 24.2 }
WorldConfig.Plots = {} :: { { Index: number, Center: Vector3, Facing: Vector3 } }
do
	local pad, ring = WorldConfig.Hub.LaunchPad, WorldConfig.PenRing
	for k = 0, 3 do
		for j, side in { -1, 1 } do
			local a = math.rad(side * (k + 0.5) * ring.Pitch) -- from due south of the pad, east positive
			local out = Vector3.new(math.sin(a), 0, math.cos(a))
			local c = pad + out * ring.Radius
			WorldConfig.Plots[2 * k + j] = { Index = 2 * k + j, Center = Vector3.new(c.X, 1, c.Z), Facing = -out }
		end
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
-- the walk zone in plot-local studs (5 studs clear of the banner at the back), the gap in the front fence and a nest's width
WorldConfig.Pen = { HalfX = 11.5, FrontZ = -17.5, BackZ = 12, Gate = 14, Nest = 3.6 }
for _, slot in WorldConfig.PedestalLayout do -- authored for 44-stud plots
	local k = WorldConfig.PLOT_SIZE.X / 44
	slot.U, slot.V, slot.Bay = slot.U * k, slot.V * k, slot.Bay * k
end
do -- the walk zone and the gate follow the pen's size too (Nest is a pet size and stays)
	local k, pen = WorldConfig.PLOT_SIZE.X / 44, WorldConfig.Pen
	pen.HalfX, pen.FrontZ, pen.BackZ, pen.Gate = pen.HalfX * k, pen.FrontZ * k, pen.BackZ * k, pen.Gate * k
end

-- Owner, 2026-12-24 ("make sure both the trainer and pen have upgraded models when leveled up too"): the looks of a pen's fence
-- (Assets.Props; tools/art/hub_decor.py and hub_pens.py), all of one size and with the same openings. WorldBuilder/Plots stands
-- them in every pen and Flight/PenStations shows the last one whose At the pen's level reaches (plot attribute PenLevel, 0 to 8: a new fence at
-- the odd levels, a new ground with what stands on it at the even ones, which PenStations has)
WorldConfig.PenLooks = {
	{ Look = "PlotFence", At = 0 },
	{ Look = "PlotFence2", At = 1 },
	{ Look = "PlotFence3", At = 3 },
	{ Look = "PlotFence4", At = 5 },
	{ Look = "PlotFence5", At = 7 },
}

-- Day 19 (owner on the review canvas: "Has to be something related to flying but still creative and intuitive"): Flap
-- Training happens in front of the pen. Plot-local studs, see PlotCFrame (the slab's front edge is at Z = -PLOT_SIZE.X / 2
-- = -22 as authored). Owner, 2026-12-26 ("the teleporter doesnt look great and isnt creative enough"): the station is a gate
-- of wind, a whirl between two great wings that grow with the owner's upgrades (tools/art/hub_portal.py;
-- WorldBuilder/Plots stands all of Stages on Rig and Flight/PenStations shows one). The trainee
-- faces the plaza and is drawn back against a string of wind across the ring like an arrow, then flies into the training: Spot
-- (its rim, radius Ring, starts training when the pen's owner steps in) is 1.4 studs behind the ring's middle, so his wings
-- open behind the gate's (every tier at its largest Wing Size was measured). Cam = the camera from the spot (plot axes): out in
-- the plaza, near enough to straight in front that the whole trainee shows in the gate at every look; Look = the plot-local
-- point it looks at, on the floor (the height is the shown look's Aim). Stages: the station's looks, the one shown is the last
-- whose At the owner's Workshop levels reach (all three stats, each counted to the cap of the equipped tier, 0-36, as the effects count them); Bar = the height
-- the string crosses the ring at (inside its Ring attributes); Aim = the height the camera looks at, so that no look is cut
-- off at the top.
WorldConfig.Train = {
	Rig = Vector3.new(-11.75, 0, -33.05),
	Spot = Vector3.new(-11.75, 0, -31.65),
	Ring = 3.2,
	Cam = Vector3.new(8, 6, -21),
	Look = Vector3.new(-20, 0, -37.75),
	Stages = {
		{ Look = "Workshop", At = 0, Bar = 6.9, Aim = 4.5 },
		{ Look = "WorkshopQuarter", At = 9, Bar = 7.3, Aim = 5.25 },
		{ Look = "WorkshopHalfway", At = 18, Bar = 7.7, Aim = 6 },
		{ Look = "WorkshopThreeQuarter", At = 27, Bar = 8.2, Aim = 6.5 },
		{ Look = "WorkshopMaxed", At = 36, Bar = 8.7, Aim = 7 },
	},
}

do -- authored against a 44-stud pen's front edge (z -22): keep every piece the same distance in front of the fence
	local dz, tr = 22 - WorldConfig.PLOT_SIZE.X / 2, WorldConfig.Train
	for _, key in { "Rig", "Spot", "Look" } do
		tr[key] += Vector3.new(0, 0, dz)
	end
end

-- The pen's own sign (owner, 2026-12-26: "have like have a sign on the pen like normal, and it upgrades it while the training section
-- is seperate"): it sells the next level of the pen. It stands before the front fence beside the way in, on the side away from the
-- training, turned Turn degrees toward the way in. Reach = its prompt's: from inside the pen too, and it ends before the training ring
WorldConfig.PenSign = { At = Vector3.new(9.8, 0, -19.8), Turn = 14, Reach = 14 }
function WorldConfig.PenSignAt(plotIndex: number): CFrame -- its foot, turned as it stands: its front is -Z
	return WorldConfig.PlotCFrame(plotIndex) * CFrame.new(WorldConfig.PenSign.At + Vector3.new(0, WorldConfig.PLOT_TOP_Y, 0)) * CFrame.Angles(0, math.rad(WorldConfig.PenSign.Turn), 0)
end

-- where the player of this plot trains: behind the gate's string, facing it and the plaza
function WorldConfig.TrainSpot(plotIndex: number): CFrame
	local pcf = WorldConfig.PlotCFrame(plotIndex)
	local at = pcf * (WorldConfig.Train.Spot + Vector3.new(0, WorldConfig.PLOT_TOP_Y, 0))
	local rig = pcf * (WorldConfig.Train.Rig + Vector3.new(0, WorldConfig.PLOT_TOP_Y, 0))
	return CFrame.lookAt(at, Vector3.new(rig.X, at.Y, rig.Z))
end

-- is `pos` at this plot's station, where the upgrade beat may start? (It stands the avatar in front of it and puts it back.)
-- XZ within the station radius of the spot, 5 % stricter like the client's station checks.
function WorldConfig.AtTrainStation(plotIndex: number, pos: Vector3): boolean
	local d = pos - WorldConfig.TrainSpot(plotIndex).Position
	return Vector3.new(d.X, 0, d.Z).Magnitude <= WorldConfig.Hub.StationRadius * 0.95
end

-- the middle of this plot's Workshop on the floor, turned to face its trainee
function WorldConfig.TrainRig(plotIndex: number): CFrame
	local pcf = WorldConfig.PlotCFrame(plotIndex)
	local rig = pcf * (WorldConfig.Train.Rig + Vector3.new(0, WorldConfig.PLOT_TOP_Y, 0))
	local at = pcf * (WorldConfig.Train.Spot + Vector3.new(0, WorldConfig.PLOT_TOP_Y, 0))
	return CFrame.lookAt(rig, Vector3.new(at.X, rig.Y, at.Z))
end

-- the training camera of this plot and the point it looks at, while the station shows look `stage` of Train.Stages
function WorldConfig.TrainShot(plotIndex: number, stage: number): (Vector3, Vector3)
	local pcf = WorldConfig.PlotCFrame(plotIndex)
	local T = WorldConfig.Train
	return pcf * (T.Spot + T.Cam + Vector3.new(0, WorldConfig.PLOT_TOP_Y, 0)), pcf * (T.Look + Vector3.new(0, WorldConfig.PLOT_TOP_Y + T.Stages[stage].Aim, 0))
end

function WorldConfig.PedestalPosition(plotIndex: number, slot: number): Vector3
	local p = WorldConfig.PedestalLayout[slot]
	return WorldConfig.PlotCFrame(plotIndex) * Vector3.new(p.U, WorldConfig.PLOT_TOP_Y, p.V)
end

-- Under the owner's floating face, name and $/s (back edge of the plot).
function WorldConfig.BannerPosition(plotIndex: number): Vector3
	return WorldConfig.PlotCFrame(plotIndex) * Vector3.new(0, WorldConfig.PLOT_TOP_Y, WorldConfig.PLOT_SIZE.X / 2 - 4)
end

-- Return-to-hub point after a landing (in front of the launch pad, facing it).
WorldConfig.ReturnPoint = CFrame.lookAt(Vector3.new(0, 5, -50), Vector3.new(0, 5, -75))

return WorldConfig
