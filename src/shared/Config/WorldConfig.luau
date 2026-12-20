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
	-- centre line, 1.5 studs behind the stand's front edge (the stand is 22 wide and runs 9.5 back from the point,
	-- Hub.luau). They stay out of the launch lane (|X| < 20) and 10 studs or more from the end pens' walks to the pad, the
	-- pad's wings and the north rim (docs/HUB_SPATIAL_BLUEPRINT.md; tools/hub_layout_check.py checks all of it).
	WingShop = Vector3.new(42, 2, -87), -- Day 20: 2.5 north, 10 clear of the end pens' walks on the tighter ring
	DailyChest = Vector3.new(-42, 2, -87),
	-- Day 23 (owner: "Make another hut similar to the wing upgrades thats basically a skill tree to upgrade there"): the
	-- Sky Tree, where every upgrade ladder is bought, stands flush beside the Wing Shop on its row (same StationTurn, 0.25
	-- east of it, 4.25 set back), its own footprint 9 to each side (Hub.luau TREE). It is the only spot inside the 3 s
	-- reach that keeps every gap at 10 or more or flush: its back corner meets Gate_1's east column plinth (0.28) and its
	-- back stays 10.2 off the north rim, so moving it 0.25 any way breaks a rule (tools/hub_layout_check.py).
	SkyTree = Vector3.new(62.68, 2, -87.67),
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
-- the walk zone in plot-local studs (5 studs clear of the banner at the back), the gap in the front fence, a nest's width
-- and the longest side a pen pet is drawn at
WorldConfig.Pen = { HalfX = 11.5, FrontZ = -17.5, BackZ = 12, Gate = 14, Nest = 3.6, Fit = 13 }
for _, slot in WorldConfig.PedestalLayout do -- authored for 44-stud plots
	local k = WorldConfig.PLOT_SIZE.X / 44
	slot.U, slot.V, slot.Bay = slot.U * k, slot.V * k, slot.Bay * k
end
do -- the walk zone and the gate follow the pen's size too (Nest and Fit are pet sizes and stay)
	local k, pen = WorldConfig.PLOT_SIZE.X / 44, WorldConfig.Pen
	pen.HalfX, pen.FrontZ, pen.BackZ, pen.Gate = pen.HalfX * k, pen.FrontZ * k, pen.BackZ * k, pen.Gate * k
end

-- Day 19 (owner on the review canvas: "Has to be something related to flying but still creative and intuitive"): Flap
-- Training is the Star Climb. Plot-local studs, see PlotCFrame (the slab's front edge is at Z = -PLOT_SIZE.X / 2 = -22).
-- The station (Props.Workshop, WorldBuilder/Plots) stands on the hub floor in front of the pen, left of the gate as
-- seen from inside: a wind vent the trainee stands on (Spot; its rim, radius Ring, starts training when the pen's owner
-- steps in) and, 6.4 studs behind it toward the pen, a forge (Rig = its foot) whose forged gold arm holds the glowing
-- feather 14 studs up. Every flap lifts the trainee in the vent's updraft, Climb studs at a full gauge, where
-- their wings reach the star (a Mega Gust). Turn = degrees the trainee stands turned from facing the mast: 150, their
-- back to the pen and a little toward the camera, so it sees their face and both wings. Cam = the camera from the spot
-- (plot axes): 20 studs out in the plaza on the gate's side, where the mast's crescent, its six bands and the crest all
-- show beside the trainee; Look = the plot-local point it looks at: to the right of the vent, so the trainee and the
-- star over them stand in the left third of the screen, clear of the training screen's counter in the top middle.
-- Sign = foot of the upgrade sign against the outside of the front fence beyond the mast, facing the plaza, SignWidth wide.
-- SignReach = how far the sign's Upgrade prompt (the Wing Workshop's door) reaches: its MaxActivationDistance.
WorldConfig.Train = {
	Rig = Vector3.new(-11.25, 0, -24.8),
	Spot = Vector3.new(-11.25, 0, -31.2),
	Turn = 150,
	Ring = 3.2,
	Climb = 5.5,
	Cam = Vector3.new(13, 6, -15),
	Look = Vector3.new(-16.65, 8.4, -35.9),
	Sign = Vector3.new(-17.9, 0, -22.65),
	SignWidth = 5,
	SignReach = 9,
}

do -- authored against a 44-stud pen's front edge (z -22): keep every piece the same distance in front of the fence
	local dz, tr = 22 - WorldConfig.PLOT_SIZE.X / 2, WorldConfig.Train
	tr.Rig, tr.Spot, tr.Look, tr.Sign = tr.Rig + Vector3.new(0, 0, dz), tr.Spot + Vector3.new(0, 0, dz), tr.Look + Vector3.new(0, 0, dz), tr.Sign + Vector3.new(0, 0, dz)
	if dz > 0 then -- a smaller pen has no room for the sign beside the mast: it moves across the gate, midway to the post
		tr.Sign = Vector3.new((WorldConfig.Pen.Gate / 2 + WorldConfig.PLOT_SIZE.X / 2 - 1.4) / 2, tr.Sign.Y, tr.Sign.Z)
	end
end

-- where the player of this plot trains: on the vent in front of the pen, their back to the mast (Train.Turn)
function WorldConfig.TrainSpot(plotIndex: number): CFrame
	local pcf = WorldConfig.PlotCFrame(plotIndex)
	local at = pcf * (WorldConfig.Train.Spot + Vector3.new(0, WorldConfig.PLOT_TOP_Y, 0))
	local rig = pcf * (WorldConfig.Train.Rig + Vector3.new(0, WorldConfig.PLOT_TOP_Y, 0))
	return CFrame.lookAt(at, Vector3.new(rig.X, at.Y, rig.Z)) * CFrame.Angles(0, math.rad(WorldConfig.Train.Turn), 0)
end

-- the press-E pill of this plot's station sign: WorldBuilder/Plots hangs the Upgrade prompt there (PromptAt, 1.4 over the
-- floor and 0.35 in front of the sign's foot)
function WorldConfig.TrainSignPrompt(plotIndex: number): Vector3
	return WorldConfig.PlotCFrame(plotIndex) * (WorldConfig.Train.Sign + Vector3.new(0, WorldConfig.PLOT_TOP_Y + 1.4, -0.35))
end

-- Wing Workshop: is `pos` at this plot's station, where the upgrade beat and the window's live card may start? (Both
-- stand the avatar on the vent and put it back.) On the vent (XZ within the station radius, 5 % stricter like the
-- client's station checks) or anywhere the sign's prompt reaches, +1 stud for a step taken while the window opens: the
-- Day-20 pens put the sign across the gate, 24 studs from the vent.
function WorldConfig.AtTrainStation(plotIndex: number, pos: Vector3): boolean
	local function flat(a: Vector3): number
		return Vector3.new(pos.X - a.X, 0, pos.Z - a.Z).Magnitude
	end
	return flat(WorldConfig.TrainSpot(plotIndex).Position) <= WorldConfig.Hub.StationRadius * 0.95
		or flat(WorldConfig.TrainSignPrompt(plotIndex)) <= WorldConfig.Train.SignReach + 1
end

-- the foot of this plot's training mast, turned to face its trainee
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
